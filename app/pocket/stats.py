"""What a run may add to a player's badges.

Each world counts what its own badges watch (``BADGES`` in its module,
app/models/pocket_worlds/) and its game sends the counts with the score as
``[stat, amount, mode]`` (ctx.stat in static/js/pocket/app.js).  They arrive
from a phone, so they are held to what they are for: only stats this world's
badges watch, and no more of anything than one run could plausibly hold.

The five badges every pocket world shares watch stats of the server's own
(``pk_*``), counted from what has been booked and never taken from a phone.
"""
from __future__ import annotations

from typing import Any, Dict, List, Tuple

from .. import db
from ..models import badges, pocket_worlds
from . import scores

Change = Tuple[str, int, str]            # (stat, amount, "add" or "max")

#: Entries read from one run; a game that sends more has lost count.
ENTRIES = 200


def from_run(uid: int, world_id: str, raw: Any) -> List[Change]:
    """The badge stats one run of a world earned its player."""
    limits, marks = _rules(world_id)
    counts: Dict[str, Tuple[int, str]] = {}
    marked: Dict[str, List[str]] = {}
    for stat, amount, mode in _entries(raw):
        prefix = next((p for p in marks if stat.startswith(p) and _plain(stat[len(p):])), None)
        if prefix is not None:
            marked.setdefault(prefix, []).append(stat)
        elif stat in limits:
            most, own = limits[stat]
            mode = "max" if "max" in (mode, own) else "add"
            before = counts.get(stat, (0, mode))[0]
            counts[stat] = (int(min(most, max(before, amount) if mode == "max" else before + amount)), mode)
    changes = [(stat, amount, mode) for stat, (amount, mode) in counts.items() if amount > 0]
    for prefix, stats in marked.items():
        changes += _new_marks(uid, prefix, stats, marks[prefix])
    return changes


def _entries(raw: Any) -> List[Tuple[str, float, str]]:
    """The entries of a run's ``stats`` that are the right shape."""
    out = []
    for entry in (raw if isinstance(raw, list) else [])[:ENTRIES]:
        if not isinstance(entry, list) or not entry or not isinstance(entry[0], str):
            continue
        amount = entry[1] if len(entry) > 1 else 1
        if isinstance(amount, (int, float)) and not isinstance(amount, bool) and amount > 0:
            out.append((entry[0], amount, "max" if entry[2:3] == ["max"] else "add"))
    return out


def _rules(world_id: str) -> Tuple[Dict[str, Tuple[int, str]], Dict[str, int]]:
    """``({stat: (the most one run may add, mode)}, {mark prefix: how many
    marks there can be})`` for a world, from its badges in the catalogue (a
    world whose badges did not add up has none there, and counts nothing).

    A count may go as far as its badge's third rank, or a fifth of the way to
    the last: a marvellous run, never a career.  A record is whatever it is,
    short of nonsense.  A DERIVED stat is counted from marks -- "mw_map_dusk",
    one for each map won -- and there are only as many marks as its badge's
    last rank asks for."""
    limits: Dict[str, Tuple[int, str]] = {}
    tops: Dict[str, int] = {}
    for badge in badges.BADGES_LIST:
        if badge["game"] != world_id:
            continue
        stat, steps, mode = badge["stat"], badge["thresholds"], badge["mode"]
        most = steps[-1] * 10 if mode == "max" else max(steps[min(2, len(steps) - 1)], steps[-1] // 5)
        limits[stat] = max(limits.get(stat, (0, mode)), (most, mode))
        tops[stat] = max(tops.get(stat, 0), steps[-1])
    marks: Dict[str, int] = {}
    for total, prefix in (getattr(pocket_worlds.module_of(world_id), "DERIVED", None) or {}).items():
        if limits.pop(total, None):         # worked out from the marks, never sent
            marks[prefix] = tops[total]
    return limits, marks


def _plain(text: str) -> bool:
    """Is this the kind of short name a mark ends in (a map's id, a fish's)?"""
    return 0 < len(text) <= 32 and text.isascii() and text.replace("_", "").isalnum()


def _new_marks(uid: int, prefix: str, stats: List[str], room: int) -> List[Change]:
    """The marks among ``stats`` this player does not have yet, while there
    is anything left for them to count towards."""
    held = {row["stat"] for row in db.query(
        "SELECT stat FROM badge_stats WHERE user_id=? AND substr(stat, 1, ?)=? AND value>0",
        (int(uid), len(prefix), prefix))}
    new = [stat for stat in dict.fromkeys(stats) if stat not in held]
    return [(stat, 1, "max") for stat in new[:max(0, room - len(held))]]


def shared(uid: int, on_live_map: bool) -> List[Change]:
    """The stats behind the badges every pocket world shares (the "pocket"
    ones in app/models/badges.py): stars, maps with all three, Golden Noogers
    and worlds, as the scores stand now, and one more run on a live map."""
    sums = scores.tally(uid)
    changes = [("pk_stars", sums["stars"], "max"), ("pk_maps3", sums["maps3"], "max"),
               ("pk_secrets", sums["secrets"], "max"), ("pk_worlds", sums["worlds"], "max"),
               ("pk_live", 1 if on_live_map else 0, "add")]
    return [change for change in changes if change[1] > 0]
