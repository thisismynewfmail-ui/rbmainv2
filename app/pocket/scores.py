"""Scores, boards and the crowd: everything one player learns of another.

A map has three boards -- a player's friends, everybody's today and
everybody's ever -- and a finished run is told its place on the first and the
last.  The ghosts that run alongside, and the cast (the other players' looks a
game fills its streets with), come from here too, because the same question
has to be asked of all of them: *may this player be shown that one?*

Three kinds of account are never shown to somebody they do not know:

* **Child accounts** (app/family) are left off every list a stranger can
  read, here as on the rest of the site.  Their friends see them, and they
  see themselves; everybody else gets a board, a place on it, ghosts and a
  crowd worked out as if they were not there, so nothing is even missing.
* **Banned** accounts, and the test tools' ``test_`` ones.

Stars are always worked out from a score and the map's own goals, never taken
from the phone.
"""
from __future__ import annotations

import random
import threading
import time
from typing import Any, Dict, Iterable, List, Optional, Set, Tuple

from .. import db
from ..family import children
from ..models import avatars, catalog, pocket_worlds, users
from ..social import friends
from . import store

#: How many rows a board has.
TOP = 50
SCOPES = ("friends", "today", "all")

#: A trace is drawn by somebody else's phone, so it is held to plain
#: characters (nothing that means anything to a page) and to a length.
TRACE_MAX = 6000
_TRACE_OK = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
                      " \"!#$%()*+,-./:;=?@[]^_{|}~")


def clean_trace(raw: Any) -> str:
    """A run's trace as it may be kept, or "" -- never a repaired one: half a
    trace would draw a ghost that walks through walls."""
    text = raw if isinstance(raw, str) else ""
    return text if len(text) <= TRACE_MAX and _TRACE_OK.issuperset(text) else ""


# ----------------------------------------------------------------- booking
def book(runs: Iterable[Dict[str, Any]]) -> None:
    """Write finished runs down, all of them in one transaction.

    A run is ``{uid, world, map, day, at, score, stars, secret, trace}``.  One
    that may not stand on a board (app/pocket/play.py) comes with a score of
    0: it counts as a go and nothing more.  Rows are written *from* the
    account, so a player deleted a moment ago is passed over rather than
    failing everybody else's runs."""
    with db.transaction() as conn:
        for run in runs:
            conn.execute(
                "INSERT INTO pocket_bests(user_id, world_id, map_id, best, stars, plays, secret,"
                " first_at, best_at, last_at)"
                " SELECT id, ?, ?, ?, ?, 1, ?, ?, ?, ? FROM users WHERE id=?"
                " ON CONFLICT(user_id, world_id, map_id) DO UPDATE SET plays=plays+1,"
                " best_at=CASE WHEN excluded.best>best THEN excluded.best_at ELSE best_at END,"
                " best=MAX(best, excluded.best), stars=MAX(stars, excluded.stars),"
                " secret=MAX(secret, excluded.secret), last_at=MAX(last_at, excluded.last_at)",
                (run["world"], run["map"], run["score"], run["stars"], 1 if run.get("secret") else 0,
                 run["at"], run["at"], run["at"], run["uid"]))
            if run["score"] > 0:
                conn.execute(
                    "INSERT INTO pocket_days(day, user_id, world_id, map_id, best, trace)"
                    " SELECT ?, id, ?, ?, ?, ? FROM users WHERE id=?"
                    " ON CONFLICT(day, user_id, world_id, map_id) DO UPDATE SET"
                    " best=excluded.best, trace=excluded.trace WHERE excluded.best>pocket_days.best",
                    (run["day"], run["world"], run["map"], run["score"], run.get("trace") or "",
                     run["uid"]))


def keep_secret(uid: int, world_id: str, map_id: str, at: int) -> bool:
    """A map's Golden Nooger, found after the run's score had gone; True if
    this player did not have it.  (There may be no row for the map yet: the
    run itself can still be on its way into the book.)"""
    return db.execute(
        "INSERT INTO pocket_bests(user_id, world_id, map_id, secret, first_at, last_at)"
        " SELECT id, ?, ?, 1, ?, ? FROM users WHERE id=?"
        " ON CONFLICT(user_id, world_id, map_id) DO UPDATE SET secret=1 WHERE secret=0",
        (world_id, map_id, int(at), int(at), int(uid))).rowcount > 0


# ---------------------------------------------------------------- progress
def _shape(world: Optional[Dict[str, Any]], row: Any) -> Dict[str, int]:
    """One map's record.  A map whose goals have been made easier since gives
    the stars its old best is worth now; none is ever taken back."""
    earned = pocket_worlds.stars_for(pocket_worlds.map_of(world or {}, row["map_id"]), row["best"])
    return {"best": int(row["best"]), "stars": max(int(row["stars"]), earned),
            "plays": int(row["plays"]), "secret": int(row["secret"])}


def progress_of(user_id: int, world: Dict[str, Any]) -> Dict[str, Any]:
    """A player's record in one world, map by map: what the game's title, map
    picker and pause screen read (``{"maps": {map_id: {...}}}``)."""
    rows = db.query("SELECT map_id, best, stars, plays, secret FROM pocket_bests"
                    " WHERE user_id=? AND world_id=?", (int(user_id), world["id"]))
    return {"maps": {row["map_id"]: _shape(world, row) for row in rows}}


def totals_of(user_id: int) -> Dict[str, Dict[str, int]]:
    """A player's stars in every world they have played, for the world cards:
    ``{world_id: {stars, maps3, secrets, played, plays}}`` (a world of n maps
    has 3n stars and n secrets to find)."""
    out: Dict[str, Dict[str, int]] = {}
    for row in db.query("SELECT world_id, map_id, best, stars, plays, secret FROM pocket_bests"
                        " WHERE user_id=?", (int(user_id),)):
        one = _shape(pocket_worlds.get(row["world_id"]), row)
        sums = out.setdefault(row["world_id"], {"stars": 0, "maps3": 0, "secrets": 0,
                                                "played": 0, "plays": 0})
        sums["stars"] += one["stars"]
        sums["maps3"] += 1 if one["stars"] >= 3 else 0
        sums["secrets"] += 1 if one["secret"] else 0
        sums["played"] += 1
        sums["plays"] += one["plays"]
    return out


def tally(user_id: int) -> Dict[str, int]:
    """The same, across every pocket world: what the shared badges count."""
    worlds = totals_of(user_id)
    out = {key: sum(w[key] for w in worlds.values()) for key in ("stars", "maps3", "secrets", "plays")}
    out["worlds"] = len(worlds)
    return out


# ------------------------------------------------------------ who sees whom
def _ids(uids: Iterable[int]) -> str:
    """Account ids for an ``IN (...)``: our own integers, never anybody's text."""
    return ",".join(str(int(uid)) for uid in uids) or "0"


def _circle(viewer: int) -> List[int]:
    """The viewer and their friends."""
    return [int(viewer)] + [int(uid) for uid in friends.friend_ids(int(viewer))]


def _off_the_record() -> frozenset:
    """Banned accounts and the test tools' own, a minute old at most.  (So a
    fresh ban may be counted among a map's players for a minute more; its name
    is gone at once: see :func:`_names`.)"""
    return db.cached("pocket.unseen", 60.0, lambda: frozenset(int(row["id"]) for row in db.query(
        "SELECT id FROM users WHERE is_banned=1 OR username_lower LIKE 'test\\_%' ESCAPE '\\'")))


def hidden_from(viewer: int) -> Set[int]:
    """The accounts a viewer (0: nobody signed in) may not be shown on a
    pocket world's page."""
    return _hidden_from(int(viewer), _circle(viewer))


def _hidden_from(viewer: int, circle: Iterable[int]) -> Set[int]:
    """Whom this viewer may not be shown among strangers; see the top of the
    file.  Always a short list, and asked of memory: a board is read the
    moment a run ends, on a server that may hold a hundred thousand scores."""
    return (_off_the_record() | (children.directory.ids() - set(circle))) - {int(viewer)}


# ------------------------------------------------------------------ boards
def _table(scope: str, world_id: str, map_id: str) -> Tuple[str, List[Any]]:
    """What a scope's board is read from, as far as its map."""
    if scope == "today":
        return ("pocket_days b WHERE b.day=? AND b.world_id=? AND b.map_id=? AND b.best>0",
                [store.day_of(), world_id, map_id])
    return "pocket_bests b WHERE b.world_id=? AND b.map_id=? AND b.best>0", [world_id, map_id]


def _who(scope: str, viewer: int, circle: List[int]) -> str:
    """...and the accounts that may be on it, as this viewer sees it."""
    hidden = _hidden_from(viewer, circle)
    if scope == "friends":
        return " AND b.user_id IN (%s)" % _ids(uid for uid in circle if uid not in hidden)
    return " AND b.user_id NOT IN (%s)" % _ids(hidden)


def board(viewer: int, world_id: str, map_id: str, scope: str = "friends") -> Dict[str, Any]:
    """One of a map's boards as ``viewer`` may see it: the top fifty, equal
    scores sharing a place and the next one following on, and the viewer's own
    row wherever it is (``me``, None without a score)."""
    if scope not in SCOPES:
        scope = "friends"
    viewer, circle = int(viewer), _circle(viewer)
    table, params = _table(scope, world_id, map_id)
    source = table + _who(scope, viewer, circle)
    top = db.query("SELECT b.user_id, b.best FROM %s ORDER BY b.best DESC, %sb.rowid LIMIT %d"
                   % (source, "" if scope == "today" else "b.best_at, ", TOP), params)
    count = int(db.scalar("SELECT COUNT(*) FROM " + source, params))
    names = _names([row["user_id"] for row in top] + [viewer])
    spec, known = pocket_worlds.map_of(world_id, map_id), set(circle)
    rows: List[Dict[str, Any]] = []
    place, last = 0, None
    for row in top:
        uid = int(row["user_id"])
        if uid not in names:
            continue
        if row["best"] != last:
            place, last = place + 1, row["best"]
        rows.append({"place": place, "name": names[uid], "score": int(row["best"]), "me": uid == viewer,
                     "friend": uid in known and uid != viewer, "stars": pocket_worlds.stars_for(spec, row["best"])})
    me = next((r for r in rows if r["me"]), None)
    if me is None and count > len(rows):
        mine = int(db.scalar("SELECT b.best FROM %s AND b.user_id=%d" % (table, viewer), params))
        if mine:                            # below the fold
            me = {"place": _place_of(mine, source, params), "name": names.get(viewer, "?"), "score": mine,
                  "me": True, "friend": False, "stars": pocket_worlds.stars_for(spec, mine)}
    return {"scope": scope, "rows": rows, "me": me, "of": count}


def _names(uids: Iterable[int]) -> Dict[int, str]:
    """The names to show for some accounts: none for one that has been
    deleted, or banned, however lately."""
    return {int(row["id"]): row["username"] for row in db.query(
        "SELECT id, username FROM users WHERE is_banned=0 AND id IN (%s)" % _ids(uids))}


def _place_of(score: int, source: str, params: List[Any]) -> int:
    """Where a score stands: one more than the different scores above it."""
    return 1 + int(db.scalar("SELECT COUNT(DISTINCT b.best) FROM %s AND b.best>?" % source, params + [score]))


def standing(user_id: int, world_id: str, map_id: str) -> Dict[str, Any]:
    """Where a player's best on a map puts them, for the results screen:
    ``friends`` -- ``{place, of, mine, next: {name, score} or None}``, next
    being the friend to catch -- and ``world`` -- ``{place, of}``."""
    user_id, circle = int(user_id), _circle(user_id)
    table, params = _table("all", world_id, map_id)
    close = db.query("SELECT b.user_id, b.best FROM %s%s ORDER BY b.best"
                     % (table, _who("friends", user_id, circle)), params)
    mine = next((int(row["best"]) for row in close if int(row["user_id"]) == user_id), 0)
    above = [row for row in close if int(row["best"]) > mine]
    waiting = 0 if mine else 1             # somebody with no score yet stands last
    everybody = table + _who("all", user_id, circle)
    names = _names(row["user_id"] for row in above)
    ahead = next(({"name": names[int(row["user_id"])], "score": int(row["best"])}
                  for row in above if int(row["user_id"]) in names), None)
    return {
        "friends": {"place": len({int(row["best"]) for row in above}) + 1, "of": len(close) + waiting,
                    "mine": mine, "next": ahead},
        "world": {"place": _place_of(mine, everybody, params),
                  "of": int(db.scalar("SELECT COUNT(*) FROM " + everybody, params)) + waiting},
    }


# ------------------------------------------------------------------ ghosts
def ghosts(user_id: int, world_id: str, map_id: str) -> List[Dict[str, Any]]:
    """Up to three of today's runs to race against, nearest first: a friend
    just above this player's best, anybody just above it, and today's leader.
    ``[{name, score, trace, friend, avatar}]``; only runs that kept a trace."""
    user_id, circle = int(user_id), _circle(user_id)
    mine = int(db.scalar("SELECT best FROM pocket_bests WHERE user_id=? AND world_id=? AND map_id=?",
                         (user_id, world_id, map_id)))
    table, params = _table("today", world_id, map_id)
    above = " AND b.best>%d ORDER BY b.best LIMIT 1" % mine
    found: Dict[int, Dict[str, Any]] = {}
    for scope, which in (("friends", above), ("today", above), ("today", " ORDER BY b.best DESC LIMIT 1")):
        row = db.query_one("SELECT b.user_id, b.best, b.trace FROM %s AND b.trace<>''%s AND b.user_id NOT IN (%s)%s"
                           % (table, _who(scope, user_id, circle), _ids([user_id, *found]), which), params)
        if row is not None:
            found[int(row["user_id"])] = {"score": int(row["best"]), "trace": row["trace"]}
    names = _names(found)
    return [dict(ghost, name=names[uid], friend=uid in circle, avatar=look_of(uid, names[uid]))
            for uid, ghost in found.items() if uid in names]


# ---------------------------------------------------------------- the cast
#: A look is rebuilt this often, and a player's crowd dealt again: often
#: enough to notice a new hat, seldom enough to cost nothing.
LOOK_KEEPS = 300.0
CAST_KEEPS = 240.0
_looks: Dict[int, Tuple[float, Dict[str, Any]]] = {}
_casts: Dict[Tuple[int, int], Tuple[float, List[Dict[str, Any]]]] = {}
_cache_lock = threading.Lock()


def look_of(uid: int, name: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """Somebody as the games draw them: their avatar without the weapons on
    its hotbar (nobody in a pocket world carries any).  None for an account
    that has been deleted since somebody made a list with it on."""
    now = time.time()
    with _cache_lock:
        hit = _looks.get(int(uid))
        if hit and now - hit[0] < LOOK_KEEPS:
            return hit[1]
    if db.query_one("SELECT 1 FROM users WHERE id=?", (int(uid),)) is None:
        return None
    look = dict(avatars.descriptor(int(uid), name), hotbar=[])
    with _cache_lock:
        if len(_looks) > 2000:
            _looks.clear()
        _looks[int(uid)] = (now, look)
    return look


def cast(user_id: int, n: int = 10) -> List[Dict[str, Any]]:
    """Other players' looks, for the people a game puts on its pavements:
    ``[{name, avatar, friend}]``, always ``n`` of them.  Friends first, then
    whoever has been about lately, then bots that are online, and on a server
    too quiet for that, people made up on the spot."""
    return crowd(user_id, n)[1]


def crowd(user_id: int, n: int = 10) -> Tuple[float, List[Dict[str, Any]]]:
    """The same with when it was dealt, so a phone that has this very crowd
    need not be sent it again."""
    key, now = (int(user_id), int(n)), time.time()
    with _cache_lock:
        hit = _casts.get(key)
        if hit and now - hit[0] < CAST_KEEPS:
            return hit
    people = _friends_for(key[0], n)
    for source in (_recent_for, _bots_for):
        if len(people) < n:
            people += source(key[0], {p[0] for p in people} | {key[0]}, n - len(people))
    dressed = [{"name": name, "avatar": look_of(uid, name), "friend": friend} for uid, name, friend in people]
    dressed = [person for person in dressed if person["avatar"]]
    dealt = (now, dressed + _invented(key[0], n - len(dressed)))
    with _cache_lock:
        if len(_casts) > 1000:
            _casts.clear()
        _casts[key] = dealt
    return dealt


def _friends_for(user_id: int, n: int) -> List[Tuple[int, str, bool]]:
    return [(int(f["id"]), f["username"], True) for f in friends.list_friends(user_id, n)
            if not f["is_banned"]]


def _recent_for(user_id: int, have: set, n: int) -> List[Tuple[int, str, bool]]:
    """People who have been on in the last week, the same for everybody but
    for who is asking.  Somebody who keeps when they are online to their
    friends does not turn up in a stranger's crowd: it would say just that."""
    recent = db.cached("pocket.recent", 60.0, lambda: db.rows_to_dicts(db.query(
        "SELECT id, username, privacy FROM users WHERE is_bot=0 AND last_seen>? AND id NOT IN (%s)"
        " ORDER BY last_seen DESC LIMIT 60" % _ids(_hidden_from(0, [])), (int(time.time()) - 7 * 86400,))))
    picked = [(int(r["id"]), r["username"], False) for r in recent
              if int(r["id"]) not in have and users.can_view(r, "online", user_id)]
    return picked[:n]


def _bots_for(_user_id: int, have: set, n: int) -> List[Tuple[int, str, bool]]:
    from ..bots import director as bot_director
    director = bot_director.running()
    ids = [uid for uid in (director.online_sample(n * 3) if director else []) if uid not in have][:n]
    if not ids:
        return []
    return [(int(r["id"]), r["username"], False) for r in db.query(
        "SELECT id, username FROM users WHERE id IN (%s)" % _ids(ids))]


#: Nobody's username -- those have no spaces -- so nobody can be mistaken for
#: one of these.
_MADE_UP = ["Major Biscuit", "Aunt Pixel", "Sir Clunk", "Dot Matrix", "Captain Spoon", "Barry Cube",
            "Lady Turnip", "Uncle Stud", "Professor Beans", "Mittens Magee", "Old Brickbeard",
            "Penny Whistle", "Doctor Wobble", "Granny Rocket", "Tin Can Tim", "Marge Barge"]
_SKINS = ["#f5cd30", "#f5cd30", "#f3cf9b", "#f0b47b", "#cc8e69", "#7c503a", "#40292a"]
_TOPS = ["#c4281c", "#0d69ac", "#4b974b", "#d3592b", "#a75fd1", "#008f9c", "#f2f3f3"]
_LEGS = ["#1b2a35", "#0b3b7a", "#a4bd47", "#7c503a", "#6d6e6c", "#27462d"]


def _invented(seed: int, n: int) -> List[Dict[str, Any]]:
    """People made up for a player with nobody else to show, dressed out of
    the real catalogue; the same people every time they look."""
    rng = random.Random(seed * 7919 + 11)
    return [{"name": name, "avatar": _dress(rng, name, i), "friend": False}
            for i, name in enumerate(rng.sample(_MADE_UP, min(max(0, n), len(_MADE_UP))))]


def _dress(rng: random.Random, name: str, index: int) -> Dict[str, Any]:
    """A whole avatar descriptor for somebody who has no account."""
    skin, legs = rng.choice(_SKINS), rng.choice(_LEGS)
    worn = {"face": 1.0, "shirt": 0.9, "pants": 0.9, "hair": 0.7, "hat": 0.55, "back": 0.25}
    items = {slot: {"inv_id": 0, "item_id": rng.choice(catalog.by_slot(slot))["id"]}
             for slot, chance in worn.items() if rng.random() < chance}
    look = avatars.expand({
        "user_id": 0, "username": name, "body_type": rng.choice(catalog.BODY_TYPES),
        "colors": {"head": skin, "torso": rng.choice(_TOPS), "hips": legs, "left_arm": skin,
                   "right_arm": skin, "left_leg": legs, "right_leg": legs},
        "items": items, "hotbar": [], "badge": None, "pet": None, "updated_at": index + 1})
    look["hotbar"] = []
    return look
