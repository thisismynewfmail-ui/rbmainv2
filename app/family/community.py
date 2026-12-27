"""The community, counted: the live numbers on the parents' landing pages
(templates/family/landing.html and landing_m.html, both tellings).

Every number is read from the database (and, for bots online, from the
running bot director), at most a minute old.  What counts:

  * a nooger is a player account; the test tools' throwaway ``test_``
    accounts never count
  * the bot population counts towards the players, who is online right now
    and the rounds played while ``config.FAMILY_COMMUNITY_BOTS`` is on (the
    default; BLOCKHAVEN_COMMUNITY_BOTS=0 counts people only); "joined this
    week" counts a bot from the day the Bots Zone made it
  * families, kids with a parent's dashboard, the friend requests a parent
    decided and the messages Safe Chat stopped come from the family tables,
    so they are people either way

  * the maps are every area of every open world, counted one by one (a
    world with no separate areas is one map), the worlds beneath them.  The
    phones' own worlds and their maps are counted beside these rather than
    among them (``pocket_worlds``, ``pocket_maps``), so a page can say which
    are which; who is online and the rounds played count on either.

Nothing is rounded up or estimated, and a number that is zero is simply
left out.
"""
from __future__ import annotations

import time
from typing import Any, Dict, List

from .. import config, db

CACHE_SECONDS = 60.0
_NOT_TEST = "username_lower NOT LIKE 'test\\_%' ESCAPE '\\'"


def counts_bots() -> bool:
    return bool(getattr(config, "FAMILY_COMMUNITY_BOTS", True))


def _players(bots: bool) -> str:
    """The WHERE clause for the accounts that count as players."""
    return _NOT_TEST if bots else "is_bot=0 AND " + _NOT_TEST


# The hero's one-line version shows a part only from these values up: two
# people online is true, but it is not a reason to trust anybody yet.
LINE_MIN = {"online": 3, "noogers": 10}


def _count(sql: str, params: tuple = ()) -> int:
    try:
        return int(db.scalar(sql, params, 0) or 0)
    except Exception:          # a table a fresh install does not have yet
        return 0


def _bots_online() -> int:
    """Bots online right now.  Their presence lives in the director's memory
    (app/models/users.py ``_bots``), not in ``last_seen``."""
    try:
        from ..bots import director
        running = director.running()
        if running is None or not running.loaded:
            return 0
        return int(running.stats().get("online") or 0)
    except Exception:
        return 0


def _joined_week(now: int, players: str) -> int:
    """Players who joined in the last seven days -- a bot counting from when
    the Bots Zone made it, not the join date its profile shows (see
    app/social/feed.py ``joined_since``)."""
    try:
        from ..social import feed
        return feed.joined_since(now - 7 * 86400, players)
    except Exception:
        return 0


def _snapshot(bots: bool) -> Dict[str, Any]:
    from ..models import pocket_worlds, users, worlds
    now = int(time.time())
    players = _players(bots)
    online = _count("SELECT COUNT(*) FROM users WHERE is_bot=0 AND " + _NOT_TEST + " AND last_seen>?",
                    (now - int(users.ONLINE_WINDOW),))
    if bots:
        online += _bots_online()
    rounds_sql = ("SELECT COALESCE(SUM(g.rounds),0) FROM game_stats g JOIN users u ON u.id=g.user_id"
                  " WHERE u.username_lower NOT LIKE 'test\\_%' ESCAPE '\\'")
    if not bots:
        rounds_sql += " AND u.is_bot=0"
    return {
        "noogers": _count("SELECT COUNT(*) FROM users WHERE " + players),
        "online": online,
        "new_week": _joined_week(now, players),
        "families": _count("SELECT COUNT(*) FROM family_parents WHERE is_disabled=0"),
        "kids": _count("SELECT COUNT(*) FROM family_children"),
        "stopped": _count("SELECT COUNT(*) FROM family_alerts WHERE kind IN ('blocked_in','blocked_out')"),
        "approvals": _count("SELECT COUNT(*) FROM family_approvals WHERE status<>'waiting'"),
        "rounds": _count(rounds_sql),
        "worlds": len(worlds.all_worlds()),
        "maps": total_maps(),
        "pocket_worlds": len(pocket_worlds.defs()),
        "pocket_maps": pocket_worlds.map_count(),
        "bots_counted": bots,
        "at": now,
    }


def map_count(world: Dict[str, Any]) -> int:
    """How many maps a world plays: every one of its areas (a world that
    opened with one place and no areas counts as one)."""
    return max(1, len(world.get("areas") or []))


def total_maps() -> int:
    """Every map of every open world, counted one by one."""
    from ..models import worlds
    return sum(map_count(w) for w in worlds.all_worlds())


def snapshot() -> Dict[str, Any]:
    bots = counts_bots()
    return dict(db.cached("family.community.%s" % ("bots" if bots else "people"),
                          CACHE_SECONDS, lambda: _snapshot(bots)))


def _fmt(n: int) -> str:
    return "{:,}".format(int(n))


def for_landing(brand: str = "") -> Dict[str, Any]:
    """What the landing pages show, under the hero and again in the
    community band: noogers, online right now, rounds played and the maps
    there are to play -- a zero never shown -- and the hero's one-liner."""
    s = snapshot()
    brand = brand or "the site"
    # how many play, who is on right now, how much they have played, and
    # every map there is to play in (each world's maps counted one by one,
    # the worlds beneath); the other counts stay in snapshot()
    catalogue = [
        ("noogers", "noogers", "players with an account", "users"),
        ("online", "online right now", "a live count, a minute old at most", "pulse"),
        ("rounds", "rounds played", "and counting", "sparkle"),
        ("maps", "maps to explore", "", "globe"),
    ]
    tiles: List[Dict[str, Any]] = []
    for key, label, sub, icon in catalogue:
        value = int(s.get(key) or 0)
        if value <= 0:
            continue
        if key == "noogers" and s.get("new_week"):
            sub = "%s joined this week" % _fmt(s["new_week"])
        if key == "maps":
            n = int(s.get("worlds") or 0)
            sub = "across %s world%s" % (_fmt(n), "" if n == 1 else "s")
        tiles.append({"key": key, "value": value, "text": _fmt(value), "label": label,
                      "sub": sub, "icon": icon, "live": key == "online"})
    line = [{"key": k, "value": int(s.get(k) or 0), "text": _fmt(s.get(k) or 0),
             "label": {"online": "online now", "noogers": "noogers"}[k]}
            for k in ("online", "noogers") if int(s.get(k) or 0) >= LINE_MIN[k]]
    return {"tiles": tiles, "line": line, "at": s["at"], "brand": brand,
            "maps": int(s.get("maps") or 0), "worlds": int(s.get("worlds") or 0),
            "pocket_maps": int(s.get("pocket_maps") or 0), "pocket_worlds": int(s.get("pocket_worlds") or 0),
            "bots_counted": bool(s.get("bots_counted"))}
