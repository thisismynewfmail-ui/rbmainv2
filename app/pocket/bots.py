"""The platform's synthetic players, having a go.

On the desktop worlds the bots (app/bots) are the company: somebody to play
against at four in the morning.  A pocket world is played alone, so all they
owe it is what can be seen from outside -- a few of them "playing" at any
moment, and scores on the boards that a person can chase and beat.

So nothing is simulated.  Every few seconds a handful of bots that are online
and not in a desktop round sit down at a world, usually on its live map; each
"plays" for a minute or three, as many goes as it feels like; and each go
books a score made from the map's own star goals and the bot's own skill.
What they do goes through the same tables and the same heartbeat as
everybody's, so a board does not know the difference (an administrator's
dashboard does).

It is kept small on purpose.  At most MOST of them play at once, and never
more than a tenth of those online; the ticker (play.py) asks the director for
a few names at a time, which costs the same with a hundred thousand bots as
with fifty; what they write is batched on that same background thread and
held to ROWS_A_MINUTE.  ``BLOCKHAVEN_BOTS=0`` and the Bots Zone's own switches
turn it off with the rest, ``config.POCKET_BOTS`` on its own.
"""
from __future__ import annotations

import hashlib
import math
import random
import threading
import traceback
from typing import Any, Dict, List, Optional

from .. import config, db
from ..models import pocket_worlds
from . import scores, store

#: Playing at once: at most this many, and this share of the bots online.
MOST = 40
SHARE = 0.10
#: How often a few more sit down, and how many at a time.
START_EVERY = 6.0
START_AT_ONCE = 3
#: Finished goes are written together, this often; past the budget they are
#: let go, which nobody will ever miss.
WRITE_EVERY = 10.0
ROWS_A_MINUTE = 200
ROWS_A_GO = 6              # a best, a day, a record; and, once a sitting, a visit

_rng = random.Random()
_lock = threading.Lock()
_sittings: Dict[int, Dict[str, Any]] = {}        # bot -> what it is playing
_done: List[Dict[str, Any]] = []                 # goes finished and not written yet
_clock = {"start": 0.0, "write": 0.0, "minute": 0.0, "rows": 0.0}
_on = False


def start() -> None:
    """Let them play (main.py calls this once the bot director is running)."""
    global _on
    _on = True
    from . import play
    play.wake()


def running() -> bool:
    """Is there anything here for the ticker to come back for?"""
    if not (_on and config.POCKET_BOTS):
        return False
    from ..bots import director as bot_director
    return bot_director.running() is not None


def _director():
    """The bot director, when it is up and its settings let bots play."""
    if not running():
        return None
    from ..bots import config as bot_config
    from ..bots import director as bot_director
    director = bot_director.running()
    ready = director is not None and director.loaded and director.enabled()
    return director if ready and bot_config.get("worlds.enabled") else None


def world_of(uid: int) -> Optional[str]:
    with _lock:
        sitting = _sittings.get(uid)
        return sitting["world"] if sitting else None


def tick(now: float) -> Dict[str, List[Dict[str, Any]]]:
    """Goes end, more begin; who is playing now, world by world, as a
    heartbeat lists players.  Never raises: this is decoration, and the
    ticker has children's play time to look after."""
    try:
        director = _director()
        if director is None:
            with _lock:
                _sittings.clear()
        else:
            _end_goes(director, now)
            if now - _clock["start"] >= START_EVERY:
                _clock["start"] = now
                _sit_down(director, now)
        if _done and now - _clock["write"] >= WRITE_EVERY:
            _clock["write"] = now
            _write(now)
    except Exception:
        traceback.print_exc()
    out: Dict[str, List[Dict[str, Any]]] = {}
    with _lock:
        for uid, s in _sittings.items():
            out.setdefault(s["world"], []).append(
                {"user_id": uid, "name": s["name"], "team": "", "score": 0, "kills": 0, "bot": True, "map": s["map"]})
    return out


# ------------------------------------------------------------------- playing
def _sit_down(director, now: float) -> None:
    """A few more bots find something to play, while there is room."""
    worlds = [w for w in pocket_worlds.defs() if w["maps"]]
    room = min(MOST, math.ceil(director.online * SHARE)) - len(_sittings)
    if not worlds or room <= 0:
        return
    picked = [(uid, skill) for uid, skill in director.idle_sample(min(room, START_AT_ONCE))
              if uid not in _sittings]
    if not picked:
        return
    names = {int(r["id"]): r["username"] for r in db.query(
        "SELECT id, username FROM users WHERE id IN (%s)" % ",".join("?" * len(picked)),
        [uid for uid, _skill in picked])}
    day = store.day_of(now)
    for uid, skill in picked:
        if uid not in names:
            continue
        world = _rng.choices(worlds, [_fashion(w["id"], day) for w in worlds])[0]
        sitting = {"name": names[uid], "world": world["id"], "skill": skill, "goes": 0,
                   "more": _rng.choice((1, 1, 2, 2, 3, 4))}
        _next_go(sitting, now)
        with _lock:
            _sittings[uid] = sitting


def _fashion(world_id: str, day: str) -> float:
    """How much of a crowd a world draws on a given day: every world has its
    days, as they do, rather than all thirteen being equally busy for ever."""
    return 0.4 + hashlib.sha256(("%s:%s" % (world_id, day)).encode()).digest()[0] / 128.0


def _next_go(sitting: Dict[str, Any], now: float) -> None:
    """The live map, mostly; now and then one it has its heart set on."""
    live = pocket_worlds.live(sitting["world"], now)
    maps = pocket_worlds.get(sitting["world"])["maps"]
    sitting["map"] = live["map"] if _rng.random() < 0.75 else _rng.choice(maps)["id"]
    sitting["began"] = now
    sitting["ends"] = now + _rng.uniform(55, 185)


def _end_goes(director, now: float) -> None:
    with _lock:
        sittings = list(_sittings.items())
    for uid, sitting in sittings:
        # called away mid-run, to bed or to a desktop round: that go never was
        away = not director.bot_online(uid) or bool(director.bot_world(uid))
        if not away and now < sitting["ends"]:
            continue
        if not away:
            _finish_go(uid, sitting, now)
            if sitting["goes"] < sitting["more"]:
                _next_go(sitting, now + _rng.uniform(4, 15))
                continue
        with _lock:
            _sittings.pop(uid, None)


def _finish_go(uid: int, sitting: Dict[str, Any], now: float) -> None:
    spec = pocket_worlds.map_of(sitting["world"], sitting["map"])
    sitting["goes"] += 1
    if spec is None:
        return
    score = score_for(spec, _knack(uid, sitting["world"], sitting["skill"]), _rng)
    _done.append({"uid": uid, "world": sitting["world"], "map": spec["id"], "at": int(now),
                  "day": store.day_of(sitting["began"]), "score": score,
                  "stars": pocket_worlds.stars_for(spec, score),
                  "playtime": int(now - sitting["began"]), "visit": sitting["goes"] == 1})


def _knack(uid: int, world_id: str, skill: float) -> float:
    """How good a bot is at one world, 0 to 1: its own skill, and a talent
    for some games over others that is always the same."""
    talent = random.Random("%d:%s" % (uid, world_id)).random()
    return max(0.0, min(1.0, 0.75 * skill + 0.25 * talent))


def score_for(spec: Dict[str, Any], knack: float, rng: random.Random) -> int:
    """What somebody this good might score on a map.

    The map's goals say what a score is worth, so they are the ruler: a
    middling player lands between the first star and the second, a good one
    reaches the third on a good day, and nobody goes far past it -- the top
    of a board has to be somewhere a person can get to."""
    one, two, three = (list(spec["stars"]) + [0, 0, 0])[:3]
    form = max(0.0, min(1.2, 0.9 * knack + rng.gauss(0.12, 0.2)))
    rungs = [(0.0, one * 0.2), (0.3, one), (0.62, two), (0.95, three), (1.2, three * 1.25)]
    for (low, worst), (high, best) in zip(rungs, rungs[1:]):
        if form <= high:
            score = worst + (best - worst) * (form - low) / (high - low)
            break
    unit = 5 if one >= 200 else 1           # points come in fives in a game that counts in hundreds
    return max(unit, int(score // unit) * unit)


# ------------------------------------------------------------------- writing
def _write(now: float) -> None:
    """Book the goes that have ended, as many as the minute has room for."""
    from ..bots import social
    if now - _clock["minute"] >= 60.0:
        _clock["minute"], _clock["rows"] = now, 0.0
    room = int((ROWS_A_MINUTE - _clock["rows"]) // ROWS_A_GO)
    goes, _done[:] = _done[:max(0, room)], []
    if not goes:
        return
    _clock["rows"] += len(goes) * ROWS_A_GO
    scores.book(goes)
    social.write_sessions([{"uid": g["uid"], "world": g["world"], "rounds": 1, "wins": 1 if g["stars"] else 0,
                            "playtime": g["playtime"], "score": g["score"], "at": g["at"],
                            "visit": g["visit"]} for g in goes])
