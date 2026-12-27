"""Live runs: who is playing what, and what a finished run is worth.

A pocket world has no game host.  The game runs in the phone, and the phone
says three things to the server (static/js/pocket/app.js):

    start    a run begins.  The family's rules are asked, a desktop round on
             the same account is left, and the phone gets a signed token for
             this run of this map by this player, with today's dice.
    beat     every eight seconds: still here, and playing or in a menu.
    finish   the score, with the token back.

Everything else the platform expects of a world is made from those here.

**Presence.**  A small ticker -- one thread, started by the first player and
gone with the last -- looks round every couple of seconds and reports each
world to ``app/game/registry.py`` in the very words a game host uses, so
"playing now" on a profile, the counts on the world pages and the totals need
to know nothing about pocket worlds.  A phone that goes quiet is gone in
twenty seconds.

**Play time.**  The same reports go to ``app/family/activity.py``, so a
child's day is metered, warned about and ended by the code that does it for
the desktop worlds; what it has to say waits in a mailbox for the phone's next
beat.  Only playing counts.  Somebody reading the title screen, choosing a map
or paused is ``idle`` in the report: still sitting there, spending nothing.
A tablet can have two windows open side by side, and their beats do not say
which is which: as long as one of them is being played, the clock runs.

**Trust.**  A phone can claim any score it likes, so a claim is held against
what the server saw for itself: a token it signed, for this player, world and
map, never handed in before, and no more points than the world's own honest
rate allows in the time since the start.  A run that does not add up is still
a run -- it is counted, it keeps its save -- but it earns no stars, no place
and no badges, and nobody is told off for it: the likeliest cause is a clock
or a bug, and the player is a child.
"""
from __future__ import annotations

import atexit
import secrets
import threading
import time
import traceback
from typing import Any, Dict, List, Optional, Tuple

from .. import config, db, security
from ..family import activity as family_activity
from ..family import guard as family_guard
from ..game import registry as game_registry
from ..models import badges, pocket_worlds, worlds
from . import bots, scores, stats, store

#: How long a run's token can be handed in: a long run, or one that finished
#: in a tunnel and waited in the phone for a signal.
RUN_TTL = 3 * 3600
#: The ticker's step, and how often it writes play time down and tidies up.
TICK = 2.0
FLUSH_EVERY = 30.0
SWEEP_EVERY = 60.0
#: Beats come every 8 seconds.  One vouches for FRESH seconds of play, so a
#: phone put to sleep mid-run stops counting; after QUIET seconds without one
#: its player has gone.
FRESH = 12.0
QUIET = 20.0
#: One window's beats are never closer together than this (the 8 seconds, less
#: what a slow line may take off them).
APART = 7.0
#: Between two runs -- the results, the next map -- friends still see "Playing
#: ..." for this long.  Longer than that is a title screen left open.
LINGER = 60.0
#: Mail nobody comes for is thrown away: it was about a moment that has passed.
MAIL_KEEPS = 90.0
#: A world everybody has left goes on being reported, empty, for this long:
#: the family's rules wait a few seconds before they call a session over.
FAREWELL = 6.0
#: How much longer than the server's own clock a run may claim to have taken.
#: (A start that was slow to answer begins the run before its token exists: on
#: a bad line, by the best part of a minute.)
SLACK = 60.0

ELSEWHERE = "You started playing on another phone or tablet."
_ON_A_PHONE = "You started playing on your phone or tablet."


class Refused(Exception):
    """Something a player may not do just now; the text is shown as it is."""

    def __init__(self, message: str, status: int = 400):
        super().__init__(message)
        self.status = status


def _place(world_id: Any, map_id: Any) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """The world and the map a phone names, or a refusal."""
    world = pocket_worlds.get(str(world_id or ""))
    spec = pocket_worlds.map_of(world, str(map_id or "")) if world else None
    if spec is None:
        raise Refused("There is no such world.", 404)
    return world, spec


# =============================================================== who is here
class Seat:
    """One account playing one pocket world on one phone."""

    __slots__ = ("uid", "name", "world", "map", "phone", "run", "state", "heard", "counted",
                 "last_play", "played", "unbooked", "visited")

    def __init__(self, uid: int, name: str, world: str, map_id: str, phone: str, now: float):
        self.uid, self.name, self.world, self.map, self.phone = uid, name, world, map_id, phone
        self.run = ""                   # the nonce of the run in progress
        self.state = "menu"
        self.heard = self.counted = self.last_play = now
        self.played = 0.0               # seconds of play since they sat down
        self.unbooked = 0.0             # ...and how much of it is not written yet
        self.visited = False            # the visit has been counted

    def playing(self, now: float) -> bool:
        return self.state == "playing" and now - self.heard <= FRESH

    def about(self, now: float) -> bool:
        """In the world as far as anybody else is concerned?"""
        return self.playing(now) or now - self.last_play <= LINGER

    def count(self, now: float) -> None:
        """Add the play since the last look, as far as the last beat vouches."""
        if self.state == "playing":
            until = min(now, self.heard + FRESH)
            if until > self.counted:
                self.played += until - self.counted
                self.unbooked += until - self.counted
                self.last_play = until
        self.counted = max(self.counted, now)

    def hear(self, now: float, state: str, map_id: str) -> None:
        """A beat (or a start, or a finish) came in."""
        self.count(now)
        self.heard, self.state, self.map = now, state, map_id
        if state == "playing":
            self.last_play = now

    def rest(self, now: float, map_id: str) -> None:
        """A beat from a menu.  One that comes hard on the heels of a beat
        from the middle of a run is another window's, a title screen left open
        beside the game, and does not stop the clock on it."""
        if self.state != "playing" or now - self.heard >= APART:
            self.hear(now, "menu", map_id)


_lock = threading.RLock()
_seats: Dict[int, Seat] = {}                        # one per account, whoever holds it
_mail: Dict[Tuple[int, str], Dict[str, Any]] = {}   # (account, phone) -> what to tell it
_spent: Dict[str, float] = {}                       # runs handed in: nonce -> when to forget
_owed: Dict[Tuple[int, str], int] = {}              # play time to write: (uid, world) -> seconds
_visits: List[Tuple[str, int, int]] = []            # visits to write: (world, uid, seconds)
_told: Dict[str, Tuple[int, float]] = {}            # worlds being reported: (people, last not empty)
_peaks: Dict[str, int] = {}                         # each world's record crowd since we started
_ticker: Optional[threading.Thread] = None
_did: Dict[str, Any] = {"flush": 0.0, "sweep": 0.0, "day": ""}     # the ticker's chores, last done


def world_of(uid: int) -> Optional[str]:
    """The pocket world somebody -- a bot included -- is playing right now."""
    with _lock:
        seat = _seats.get(int(uid or 0))
        if seat is not None and seat.about(time.time()):
            return seat.world
    return bots.world_of(int(uid or 0))


def _held_elsewhere(uid: int, phone: str, now: float) -> bool:
    """Is this account being played on *another* phone?  (A title screen left
    open on one holds nothing.)"""
    with _lock:
        seat = _seats.get(uid)
        return seat is not None and seat.phone != phone and now - seat.heard <= QUIET and seat.about(now)


def _sit(user: Dict[str, Any], world_id: str, map_id: str, phone: str) -> Seat:
    """Put a player in a world, playing.  One live session per account, the
    rule ``/api/game/join`` keeps on the desktop: somebody who was not already
    sitting here on this phone is taken out of whatever they were in."""
    uid, now = int(user["id"]), time.time()
    with _lock:
        seat = _seats.get(uid)
        settled = seat is not None and seat.phone == phone and now - seat.heard <= QUIET
    if not settled and _held_elsewhere(uid, phone, now):
        drop_user(uid, ELSEWHERE)
    with _lock:
        seat = _seats.get(uid)
        stays = settled and seat is not None and seat.world == world_id
        if not stays:
            if seat is not None:
                _stand(seat, now)
            seat = _seats[uid] = Seat(uid, str(user["username"]), world_id, map_id, phone, now)
        seat.hear(now, "playing", map_id)
    if not settled and game_registry.all_backends():
        threading.Thread(target=_leave_the_desktop, args=(uid, phone), daemon=True, name="pocket-takeover").start()
    if not stays:
        db.audit(uid, "game.join", world_id)
    wake()
    return seat


def _leave_the_desktop(uid: int, phone: str) -> None:
    """Pull a player who has just sat down here out of any desktop round.

    Every game host is asked, one after another, which takes as long as the
    slowest of them likes; so it happens on a thread of its own.  A phone
    waits a little over a second for its start and then begins without it: no
    ghosts to race, and a score that may never count.  (Only when somebody
    sits down, not on every run: one who holds a seat here cannot be in a
    desktop round as well -- joining one would have taken it away.)"""
    for world_id in game_registry.all_backends():
        with _lock:
            seat = _seats.get(uid)
        if seat is None or seat.phone != phone:
            return                          # back at the computer already: that round is the one to keep
        game_registry.control(world_id, {"action": "drop", "user_id": uid, "reason": _ON_A_PHONE}, timeout=1.5)


def _stand(seat: Seat, now: float) -> None:
    """Somebody has left (the lock is held)."""
    seat.count(now)
    _settle(seat)
    if _seats.get(seat.uid) is seat:
        del _seats[seat.uid]


def _settle(seat: Seat) -> None:
    """Move what a seat has run up into the ledger (the lock is held)."""
    whole = int(seat.unbooked)
    if whole:
        seat.unbooked -= whole
        key = (seat.uid, seat.world)
        _owed[key] = _owed.get(key, 0) + whole
    if not seat.visited and seat.played >= config.VISIT_THRESHOLD_SECONDS:
        seat.visited = True
        _visits.append((seat.world, seat.uid, int(seat.played)))


def drop_user(uid: int, reason: str = "") -> int:
    """End an account's pocket session from outside -- it has started playing
    somewhere else, or a parent has signed it out -- and have its phone say
    why.  How many sessions that was: one or none.  (A phone lying about with
    a title screen on it is not a session, and is left in peace.)"""
    now = time.time()
    with _lock:
        seat = _seats.get(int(uid or 0))
        if seat is None:
            return 0
        playing = seat.about(now)
        _stand(seat, now)
        if playing:
            _post(seat, now, kick=reason or "You were signed out of this game.")
    return 1 if playing else 0


# ------------------------------------------------------------------ the mail
def _post(seat: Seat, now: float, kick: str = "", notice: str = "") -> None:
    """Leave something for a phone to hear with its next beat (lock held)."""
    box = _mail.setdefault((seat.uid, seat.phone), {"kick": "", "notices": []})
    box["at"] = now
    if kick:
        box["kick"] = kick
    if notice:
        box["notices"].append(notice)


def _collect(uid: int, phone: str) -> Dict[str, Any]:
    with _lock:
        box = _mail.pop((uid, phone), None)
    if box is None or time.time() - box["at"] > MAIL_KEEPS:
        return {"kick": "", "notices": []}
    return box


# =================================================================== the runs
def _daily(world_id: str, map_id: str, day: str) -> int:
    """The day's dice for a map, the same in everybody's hands until midnight
    UTC (a 32-bit seed, which is what the engine's PK.rng takes).

    A phone sometimes has to work it out for itself -- for the title's
    demonstration, or a run begun while the server was slow to answer -- so
    this is the phone's own sum: PK.hash (static/js/pocket/core.js) of the
    world, the map and the date as App.today writes it, without the noughts."""
    year, month, date = (int(part) for part in day.split("-"))
    total = 2166136261
    for letter in "%s%s%d-%d-%d" % (world_id, map_id, year, month, date):
        total = (total ^ ord(letter)) * 16777619 & 0xFFFFFFFF
    total = (total ^ total >> 13) * 0x5BD1E995 & 0xFFFFFFFF
    return total ^ total >> 15


def begin(user: Dict[str, Any], world_id: str, map_id: str, phone: str = "") -> Dict[str, Any]:
    """A run is starting.  ``phone`` tells one signed-in browser of an account
    from another.  What the phone gets: ``run`` (the token to hand in with the
    score), ``seed`` (this run's own dice) and ``daily`` (everybody's today),
    ``live``, ``ghosts``, and ``cast`` when there is a crowd it has not seen."""
    world, spec = _place(world_id, map_id)
    uid = int(user["id"])
    refused = family_guard.check_join(uid, world["id"])
    if refused:
        raise Refused(refused, 403)
    # "Again" is one tap away and some runs last five seconds
    if not db.rate_limit("pocket.start:%d" % uid, 150, 300):
        raise Refused("That is a lot of starts. Take a breath and try again.", 429)
    seat, now = _sit(user, world["id"], spec["id"], phone), time.time()
    nonce, day = secrets.token_urlsafe(12), store.day_of(now)
    with _lock:
        seat.run = nonce
        if (uid, phone) in _mail:
            _mail[(uid, phone)]["kick"] = ""        # whatever it was about, they are playing now
    # (the start is rounded down: the honest-score sum must not lose a
    # hundredth of a second of the run to the way it is written)
    out = {"run": security.sign({"pk": 1, "uid": uid, "world": world["id"], "map": spec["id"],
                                 "at": int(now * 100) / 100.0, "day": day, "nonce": nonce}, RUN_TTL),
           "seed": secrets.randbits(32), "daily": _daily(world["id"], spec["id"], day),
           "live": pocket_worlds.live(world["id"]), "ghosts": scores.ghosts(uid, world["id"], spec["id"])}
    people = deal(uid, phone, only_new=True)
    if people:
        out["cast"] = people
    return out


_dealt: Dict[Tuple[int, str], float] = {}


def deal(uid: int, phone: str, only_new: bool = False) -> Optional[List[Dict[str, Any]]]:
    """The crowd for a player's game (``scores.cast``).  Ten avatars are most
    of what an answer would weigh, so a run's start only carries them when
    they have changed since this phone was last dealt some (``only_new``)."""
    dealt_at, people = scores.crowd(uid)
    with _lock:
        seen = _dealt.get((uid, phone)) == dealt_at
        if len(_dealt) > 5000:
            _dealt.clear()
        _dealt[(uid, phone)] = dealt_at
    return None if seen and only_new else people


def beat(user: Dict[str, Any], world_id: str, map_id: str, state: str, phone: str = "") -> Dict[str, Any]:
    """The phone is still there.  Answers with the time, the live map, and
    anything there is to say: ``notices`` (lines to show in passing) and
    ``kick`` (why the game is over for now)."""
    world, spec = _place(world_id, map_id)
    uid, now = int(user["id"]), time.time()
    box = _collect(uid, phone)
    kick = box["kick"]
    if not kick and state == "playing":
        kick = _still_playing(user, world["id"], spec["id"], phone, now)
    elif state != "playing":
        with _lock:
            seat = _seats.get(uid)
            # (another world's title screen says nothing about this one: if
            # they have moved on, the seat falls quiet by itself)
            if seat is not None and seat.phone == phone and seat.world == world["id"]:
                seat.rest(now, spec["id"])
    out = {"now": round(now, 3), "live": pocket_worlds.live(world["id"], now), "notices": box["notices"]}
    if kick:
        out["kick"] = kick
    return out


def _still_playing(user: Dict[str, Any], world_id: str, map_id: str, phone: str, now: float) -> str:
    """A beat from the middle of a run; why it cannot go on, or "".  A run
    whose start never reached the server (a lost connection, a restart) takes
    its seat here instead, past the same rules."""
    uid = int(user["id"])
    if _held_elsewhere(uid, phone, now):
        return ELSEWHERE
    with _lock:
        seat = _seats.get(uid)
        ours = seat is not None and seat.phone == phone
        if ours and seat.world == world_id:
            seat.hear(now, "playing", map_id)
            return ""
        beside = ours and seat.playing(now)
    refused = family_guard.check_join(uid, world_id)
    if refused:
        return refused
    if not beside:                          # (else two windows would trade the seat all day)
        _sit(user, world_id, map_id, phone)
    return ""


# ============================================================ a finished run
def _open_token(raw: Any, uid: int, world_id: str, map_id: str) -> Optional[Dict[str, Any]]:
    """The run a token was signed for, if it is this one."""
    run = security.unsign(raw) if isinstance(raw, str) and raw else None
    if not run or run.get("pk") != 1 or run.get("uid") != uid \
            or run.get("world") != world_id or run.get("map") != map_id:
        return None
    return run


def _spend(nonce: str) -> bool:
    """Take a run's token out of circulation; False if it already was."""
    with _lock:
        if nonce in _spent:
            return False
        _spent[nonce] = time.time() + RUN_TTL
        return True


def _seconds(body: Dict[str, Any]) -> Optional[float]:
    """How long a phone says its run took, if what it says can be a time."""
    seconds = body.get("seconds", 0)
    real = isinstance(seconds, (int, float)) and not isinstance(seconds, bool)
    return float(seconds) if real and 0 <= seconds <= RUN_TTL + SLACK else None


def _ended(run: Dict[str, Any], body: Dict[str, Any], now: float) -> float:
    """When a run that has waited in the phone for a signal was over, at the
    earliest (what it took does not count the time it was paused)."""
    return min(now, float(run["at"]) + (_seconds(body) or 0.0))


def _judge(run: Dict[str, Any], body: Dict[str, Any], world: Dict[str, Any], ended: float) -> Tuple[int, bool]:
    """(the score a phone claims, whether it can be true)."""
    score, seconds = body.get("score"), _seconds(body)
    if isinstance(score, bool) or not isinstance(score, int) or score < 0:
        return 0, False
    since = max(0.0, ended - float(run["at"]))
    if seconds is None or seconds > since + SLACK:
        return score, False
    return score, score <= world["score_rate"] * max(5.0, since) + world["score_burst"]


def finish(user: Dict[str, Any], body: Dict[str, Any], phone: str = "") -> Dict[str, Any]:
    """A run is over: book it, and say what it was worth.  ``body`` is what
    the phone sends (App.send in static/js/pocket/app.js).  The answer is what
    its results screen reads: ``rank`` (scores.standing), ``badges`` just
    earned as ``{title, body, color}``, ``progress`` on the map, and
    ``ranked`` -- False for a run that could not stand (see _judge) or that
    had been handed in before.  That one books nothing twice; but the map's
    Golden Nooger may turn up while the ending plays, after the score has
    gone, and then the phone hands the same run in again with it on."""
    world, spec = _place(body.get("world"), body.get("map"))
    uid, now, late = int(user["id"]), time.time(), bool(body.get("late"))
    run = _open_token(body.get("run"), uid, world["id"], spec["id"])
    ended = _ended(run, body, now) if run and late else now
    # The save is the player's own and rides along with the score: it is kept
    # whatever becomes of the run, or they would lose what they did in it.
    # (Not with a run that has waited in the phone: a save that did comes by
    # itself, once the page has seen that no other device has saved since.)
    if not late:
        _keep_save(uid, world["id"], body.get("save"))
    if run is None:
        raise Refused("That run cannot be counted any more.", 409)
    score, ranked = _judge(run, body, world, ended)
    earned: List[Dict[str, Any]] = []
    if not late:
        _put_down(uid, phone, run["nonce"], now)
    if _spend(run["nonce"]):
        try:
            earned = _book(uid, world, spec, run, body, score, ranked, ended)
        except Exception:
            with _lock:                     # it was not booked: the phone may try again
                _spent.pop(run["nonce"], None)
            raise
    else:
        if ranked and body.get("secret") is True and scores.keep_secret(uid, world["id"], spec["id"], int(ended)):
            earned = badges.record_many(uid, stats.shared(uid, False))
        ranked = False
    progress = scores.progress_of(uid, world)["maps"].get(spec["id"]) \
        or {"best": 0, "stars": 0, "plays": 0, "secret": 0}
    return {"ranked": ranked, "progress": progress, "rank": scores.standing(uid, world["id"], spec["id"]),
            "badges": [_medal(event) for event in earned]}


def _medal(event: Dict[str, Any]) -> Dict[str, str]:
    """A badge as the results screen shows it.  (What the site's own toast
    says of a first one -- where to wear it -- is a mouthful on a phone.)"""
    return {"title": event["title"], "color": event["color"],
            "body": "%s \u2022 %s" % (event["tier_label"], event["rank"]) if event["first"] else event["body"]}


def _keep_save(uid: int, world_id: str, data: Any) -> None:
    if data is None:
        return
    try:
        store.write_save(uid, world_id, data)
    except store.SaveError:
        pass                                # the last good one stays


def _put_down(uid: int, phone: str, nonce: str, now: float) -> None:
    """The run is over, so its player is in a menu now -- unless "Again" was
    quicker than this news of the last one."""
    with _lock:
        seat = _seats.get(uid)
        if seat is not None and seat.phone == phone and seat.run == nonce:
            seat.hear(now, "menu", seat.map)


def _book(uid: int, world: Dict[str, Any], spec: Dict[str, Any], run: Dict[str, Any], body: Dict[str, Any],
          score: int, ranked: bool, ended: float) -> List[Dict[str, Any]]:
    """Write a run down everywhere it counts; the badges it earned."""
    kept = score if ranked else 0
    # a run belongs to the day it began on: that day's dice made it
    scores.book([{"uid": uid, "world": world["id"], "map": spec["id"], "day": run["day"], "at": int(ended),
                  "score": kept, "stars": pocket_worlds.stars_for(spec, kept),
                  "secret": ranked and body.get("secret") is True,
                  "trace": scores.clean_trace(body.get("trace"))}])
    won = ranked and body.get("won") is True
    worlds.add_game_stats(uid, world["id"], rounds=1, wins=1 if won else 0, score=kept)
    if not ranked:
        # Nobody is told off, but it is worth a line in the administrator's
        # log: one is a prank, a string of them is a world whose honest rate
        # (score_rate in its module) has been set too low.
        db.audit(uid, "pocket.unranked", "%s/%s" % (world["id"], spec["id"]),
                 {"score": str(body.get("score"))[:20], "after": int(ended - float(run["at"]))})
        return []
    return badges.record_many(uid, stats.from_run(uid, world["id"], body.get("stats"))
                              + stats.shared(uid, _was_live(world["id"], spec["id"], float(run["at"]), ended)))


def _was_live(world_id: str, map_id: str, began: float, ended: float) -> bool:
    """Was this a run on the live map?  It may have turned over half way:
    live when the run began or live when it was over will do."""
    return any((pocket_worlds.live(world_id, at) or {}).get("map") == map_id for at in (began, ended))


# ================================================================ the ticker
def wake() -> None:
    """Make sure somebody is looking round."""
    global _ticker
    with _lock:
        if _ticker is None or not _ticker.is_alive():
            _ticker = threading.Thread(target=_run, daemon=True, name="pocket-ticker")
            _ticker.start()


def _run() -> None:
    global _ticker
    while True:
        time.sleep(TICK)
        try:
            busy = tick()
        except Exception:
            traceback.print_exc()
            busy = True
        finally:
            db.release()
        with _lock:
            if not busy and not _seats:
                _ticker = None
                return


def tick() -> bool:
    """One look round: let go of the phones that have gone quiet, tell the
    registry and the family's rules who is playing, write down what has been
    played.  False once there is nobody left to do it for."""
    now = time.time()
    rooms: Dict[str, List[Seat]] = {}
    with _lock:
        for seat in list(_seats.values()):
            seat.count(now)
            if now - seat.heard > QUIET:
                _stand(seat, now)
            else:
                rooms.setdefault(seat.world, []).append(seat)
    crowd = bots.tick(now)
    for world_id in sorted(set(rooms) | set(crowd) | set(_told)):
        _report(world_id, rooms.get(world_id, []), crowd.get(world_id, []), now)
    if now - _did["flush"] >= FLUSH_EVERY or not rooms:
        flush()
    if now - _did["sweep"] >= SWEEP_EVERY:
        _sweep(now)
    return bool(rooms or _told or bots.running())


def _sweep(now: float) -> None:
    """Forget what no longer matters: tokens too old to be handed in anyway,
    mail nobody came for and, once a day, the boards of days gone by."""
    _did["sweep"] = now
    with _lock:
        for nonce in [n for n, until in _spent.items() if until < now]:
            del _spent[nonce]
        for key in [k for k, box in _mail.items() if now - box["at"] > MAIL_KEEPS]:
            del _mail[key]
    if _did["day"] != store.day_of(now):
        _did["day"] = store.day_of(now)
        store.sweep(now)


def _report(world_id: str, seats: List[Seat], crowd: List[Dict[str, Any]], now: float) -> None:
    """One world, told the way its game host would tell it if it had one."""
    everybody = [{"user_id": s.uid, "name": s.name, "team": "", "score": 0, "kills": 0, "bot": False,
                  "map": s.map, "idle": not s.playing(now), "about": s.about(now)} for s in seats]
    # The family's rules hear of every phone that is there; everybody else is
    # only told of the ones that are playing, or were a moment ago.
    family = family_activity.on_heartbeat(world_id, {"instances": [{"id": 1, "players": everybody}]})
    here = [p for p in everybody if p["about"]] + crowd
    game_registry.heartbeat(world_id, _payload(world_id, here, now))
    _note(world_id, len(here), sum(1 for p in here if not p["bot"]), now)
    for message in (family or {}).get("notice") or []:
        _deliver(int(message["uid"]), now, notice=str(message["text"]))
    for message in (family or {}).get("kick") or []:
        _deliver(int(message["uid"]), now, kick=str(message["reason"]))


def _payload(world_id: str, players: List[Dict[str, Any]], now: float) -> Dict[str, Any]:
    live = pocket_worlds.live(world_id, now) or {}
    count, synthetic = len(players), sum(1 for p in players if p["bot"])
    return {"world": world_id, "players": count, "uptime": 0, "tick_ms": 0, "instances": [{
        "id": 1, "players": players, "count": count, "bots": synthetic, "max": count, "round": 1,
        "phase": "live", "summary": live.get("name", ""), "state": {"area": live.get("map", "")}}]
        if players else []}


def _note(world_id: str, count: int, people: int, now: float) -> None:
    """What a heartbeat leaves behind: the world's record crowd, and a line
    on the console when people come and go."""
    before, last = _told.get(world_id, (0, now))
    if count or now - last < FAREWELL:
        _told[world_id] = (people, now if count else last)
    else:
        _told.pop(world_id, None)
    if count > _peaks.get(world_id, 0):
        _peaks[world_id] = count
        worlds.note_peak(world_id, count)
    if people != before:
        from .. import console
        world = pocket_worlds.get(world_id)
        console.note("%s: %d player%s (%+d)" % (world["name"] if world else world_id, people,
                                                "" if people == 1 else "s", people - before))


def _deliver(uid: int, now: float, kick: str = "", notice: str = "") -> None:
    """Post what the family's rules have to say; a kick ends the session here
    and now, so nothing more is counted while the phone has yet to hear."""
    with _lock:
        seat = _seats.get(uid)
        if seat is None:
            return
        _post(seat, now, kick=kick, notice=notice)
        if kick:
            _stand(seat, now)


def flush() -> None:
    """Write down the play time and the visits run up so far.  (Whether they
    are online is written by the beats themselves: every one is a request,
    and app/webapp.py keeps ``last_seen`` for those.)"""
    with _lock:
        _did["flush"] = time.time()
        for seat in _seats.values():
            _settle(seat)
        owed, visits = dict(_owed), list(_visits)
        _owed.clear()
        _visits.clear()
    if owed:
        try:
            # from the account, so one deleted while it was playing is passed over
            with db.transaction() as conn:
                conn.executemany(
                    "INSERT INTO game_stats(user_id, world_id, playtime) SELECT id, ?, ? FROM users"
                    " WHERE id=? ON CONFLICT(user_id, world_id) DO UPDATE SET"
                    " playtime=playtime+excluded.playtime",
                    [(world_id, seconds, uid) for (uid, world_id), seconds in owed.items()])
        except Exception:
            with _lock:                     # back in the ledger for the next try
                for key, seconds in owed.items():
                    _owed[key] = _owed.get(key, 0) + seconds
            raise
    for world_id, uid, seconds in visits:
        worlds.record_visit(world_id, uid, seconds)


def _last_flush() -> None:
    try:
        flush()
    except Exception:
        pass                                # going down anyway


atexit.register(_last_flush)
