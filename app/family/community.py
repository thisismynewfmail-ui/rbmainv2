"""The community, counted: the live numbers on the parents' landing pages
(templates/family/landing.html and landing_m.html, both tellings).

Every number is read from the database, at most a minute old, and counts
people, not accounts made to fill the place:

  * a nooger is a real player account -- never a bot (``users.is_bot``) and
    never one of the test tools' throwaway ``test_`` accounts
  * "online right now" is real players seen in the last few minutes
  * families, kids with a parent's dashboard, the friend requests a parent
    decided and the messages Safe Chat stopped come from the family tables

A parent deciding whether to trust a children's site with their kid is the
last person a padded number should be shown to, so nothing here is rounded
up, estimated or seeded; a number that is zero is simply left out.
"""
from __future__ import annotations

import time
from typing import Any, Dict, List

from .. import db

CACHE_SECONDS = 60.0
_REAL = "is_bot=0 AND username_lower NOT LIKE 'test\\_%' ESCAPE '\\'"

# The hero's one-line version shows a part only from these values up: one
# family is true, but it is not a reason to trust anybody yet.
LINE_MIN = {"online": 3, "noogers": 10, "families": 3}


def _count(sql: str, params: tuple = ()) -> int:
    try:
        return int(db.scalar(sql, params, 0) or 0)
    except Exception:          # a table a fresh install does not have yet
        return 0


def _snapshot() -> Dict[str, int]:
    from ..models import users, worlds
    now = int(time.time())
    return {
        "noogers": _count("SELECT COUNT(*) FROM users WHERE " + _REAL),
        "online": _count("SELECT COUNT(*) FROM users WHERE " + _REAL + " AND last_seen>?",
                         (now - int(users.ONLINE_WINDOW),)),
        "new_week": _count("SELECT COUNT(*) FROM users WHERE " + _REAL + " AND created_at>?",
                           (now - 7 * 86400,)),
        "families": _count("SELECT COUNT(*) FROM family_parents WHERE is_disabled=0"),
        "kids": _count("SELECT COUNT(*) FROM family_children"),
        "stopped": _count("SELECT COUNT(*) FROM family_alerts WHERE kind IN ('blocked_in','blocked_out')"),
        "approvals": _count("SELECT COUNT(*) FROM family_approvals WHERE status<>'waiting'"),
        "rounds": _count("SELECT COALESCE(SUM(g.rounds),0) FROM game_stats g"
                         " JOIN users u ON u.id=g.user_id WHERE u.is_bot=0"),
        "worlds": len(worlds.all_worlds()),
        "at": now,
    }


def snapshot() -> Dict[str, int]:
    return dict(db.cached("family.community", CACHE_SECONDS, _snapshot))


def _fmt(n: int) -> str:
    return "{:,}".format(int(n))


def for_landing(brand: str = "") -> Dict[str, Any]:
    """What the landing pages show: up to six tiles (the biggest reasons to
    trust the place first, a zero never shown) and the hero's one-liner."""
    s = snapshot()
    brand = brand or "the site"
    catalogue = [
        ("noogers", "noogers", "kids and players with an account", "users"),
        ("online", "online right now", "a live count, a minute old at most", "pulse"),
        ("families", "families", "parents who set up a family account", "home"),
        ("kids", "kids with a parent watching", "friends, chat and time limits in a parent's hands", "shield-check"),
        ("stopped", "unsafe messages stopped", "by Safe Chat, before a child ever saw them", "lock"),
        ("approvals", "friend requests a parent decided", "nobody becomes a friend without that OK", "check"),
        ("rounds", "rounds played", "and counting", "sparkle"),
        ("worlds", "worlds to explore", "from zombie survival to obstacle races", "globe"),
    ]
    tiles: List[Dict[str, Any]] = []
    for key, label, sub, icon in catalogue:
        value = int(s.get(key) or 0)
        if value <= 0:
            continue
        if key == "noogers" and s.get("new_week"):
            sub = "%s joined this week" % _fmt(s["new_week"])
        tiles.append({"key": key, "value": value, "text": _fmt(value), "label": label,
                      "sub": sub, "icon": icon, "live": key == "online"})
    tiles = tiles[:6]
    line = [{"key": k, "value": int(s.get(k) or 0), "text": _fmt(s.get(k) or 0),
             "label": {"online": "online now", "noogers": "noogers", "families": "families"}[k]}
            for k in ("online", "noogers", "families") if int(s.get(k) or 0) >= LINE_MIN[k]]
    return {"tiles": tiles, "line": line, "at": s["at"], "brand": brand}
