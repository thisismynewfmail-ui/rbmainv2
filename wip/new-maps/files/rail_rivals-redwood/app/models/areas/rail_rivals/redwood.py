"""Redwood Giants -- what the web side knows about it (the place is
app/game/maps/events/rail_rivals/redwood.py, its rules
app/game/worlds/area_rules/rail_rivals/redwood.py, its script
static/js/worlds/rail_rivals/redwood.js).

A logging railway through trees so big that the lines run through them --
and the crews can bring one down across the other company's track.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

AREA: Dict[str, Any] = {
    "name": "Redwood Giants",
    "blurb": "A logging railway through trees so big that the lines run THROUGH them, on a morning of gold "
             "shafts and mist. The two tracks cross inside Old Hush, a hollow tree the size of a cathedral, and "
             "stride over Fern Canyon on curving timber trestles; there are root caverns under it all and rope "
             "walks strung through the giants high above. Along each line stand marked trees with a saw already "
             "in the notch: hold E and send one down across THEIR track -- TIMBER! -- or knock the wedge out of "
             "the one they are sawing beside yours.",
}

TWIST: Dict[str, Any] = {
    "kind": "timber",
    "line": "marked trees stand beside both lines: saw through the ones by THEIR track and drop them across it, "
            "buck up whatever lands on ours, knock the wedge out of any tree they are sawing by our line",
    "mind": "mind the falling timber",
    "says": "the crews saw marked trees down across each other's track",
    "place": "a logging railway in a forest of giant redwoods, the two lines crossing inside a hollow tree called "
             "Old Hush",
}

BADGES: List[Tuple[Any, ...]] = [
    ("rr_timber", "Timber!", "rr_timbers", [1, 5, 15, 40, 100],
     ["Greenhorn", "Faller", "High Climber", "Bull of the Woods", "Legend of the Tall Timber"],
     "Sawed a marked tree down at Redwood Giants so that it landed across the other company's track in front "
     "of their cart.", "em_rr_timber", "trees dropped"),
    ("rr_bucker", "Buck It Up", "rr_bucked", [1, 5, 15, 40, 100],
     ["Splinter", "Swamper", "Bucker", "Crosscut King", "The Beaver"],
     "Cleared the way at Redwood Giants: bucked up a tree lying across your company's track, or knocked the "
     "wedge out of one before it could come down on it.", "em_rr_bucker", "tracks kept clear"),
]

SPEECH: List[Tuple[str, str, int, str]] = [
    ("rr_timber_down", "Timber!", 40,
     "Redwood Giants: a sawed tree comes down across a company's track in front of its cart."),
    ("rr_timber_saw", "Sawing a marked tree", 25,
     "Redwood Giants: somebody has started sawing a marked tree beside the other company's track."),
    ("rr_timber_bucked", "Log bucked up", 30,
     "Redwood Giants: a company saws up the tree lying across its own track and rolls the pieces off."),
    ("rr_timber_wedged", "Wedge knocked out", 30,
     "Redwood Giants: a defender knocks the wedge out of a half-sawn tree and it goes down harmlessly in "
     "the ferns."),
]


def describe(kind: str, event: Dict[str, Any], name: str, team: str) -> Optional[Tuple[str, str]]:
    """How one of its events reads from one bot's side."""
    by = str(event.get("by") or "somebody")
    me = bool(event.get("by")) and by == name
    mine = bool(team) and str(event.get("by_team") or "") == team
    cart = bool(team) and str(event.get("team") or "") == team
    what = str(event.get("what") or "")
    where = " near %s" % what if what else ""
    company = str(event.get("company") or "the other company")
    if kind == "rr_timber_down":
        if me:
            return ("You sawed a giant's little brother down right across %s's track%s: their cart is stuck "
                    "behind it until they buck it up." % (company, where), "actor")
        if cart:
            return ("%s dropped a tree across YOUR track%s. Hold E at the log to buck it up, the more of you the "
                    "faster." % (by, where), "victim")
        if mine:
            return ("%s dropped a tree across the other company's track%s." % (by, where), "ally")
        return ("A tree came down across a track%s." % where, "neutral")
    if kind == "rr_timber_saw":
        if me:
            return ("You are on the crosscut, sawing a marked tree beside %s's track%s." % (company, where), "actor")
        if cart:
            return ("%s is sawing a marked tree beside YOUR track%s. Get them off the saw, or hold E at the wedge "
                    "to send it down into the ferns." % (by, where), "victim")
        if mine:
            return ("%s is sawing a tree onto the other line%s; two on a saw go twice as fast." % (by, where), "ally")
        return ("Somebody is sawing a marked tree%s." % where, "neutral")
    if kind == "rr_timber_bucked":
        if me:
            return ("You bucked up the log on your own track%s: the cart can roll." % where, "actor")
        if cart:
            return ("%s bucked up the log on your track%s: push!" % (by, where), "ally")
        return ("%s has sawed the log off its track%s." % (company, where), "victim")
    if kind == "rr_timber_wedged":
        if me:
            return ("You knocked the wedge out of the tree they were sawing%s: it went down harmlessly in the "
                    "ferns." % where, "actor")
        if cart:
            return ("%s knocked the wedge out%s and their tree fell in the ferns instead of on your track."
                    % (by, where), "ally")
        return ("%s knocked the wedge out of the tree you were sawing%s; it fell in the ferns." % (by, where),
                "victim")
    return None


CANNED: Dict[Tuple[str, str], List[str]] = {
    ("rr_timber_down", "actor"): ["TIMBERRR", "enjoy the log lol", "tree on their track", "right on the rails"],
    ("rr_timber_down", "victim"): ["TREE ON OUR TRACK", "buck it up!!", "saws out", "on the log everyone"],
    ("rr_timber_down", "ally"): ["TIMBER", "nice drop", "theyre stuck, push", "lol the log"],
    ("rr_timber_down", "neutral"): ["timber!!", "heads up", "tree down"],
    ("rr_timber_saw", "actor"): ["on the saw", "need a partner on this saw", "sawing"],
    ("rr_timber_saw", "victim"): ["theyre sawing!!", "get the wedge", "someone stop that saw", "wedge!!"],
    ("rr_timber_saw", "ally"): ["on my way to the saw", "keep sawing", "two on the saw"],
    ("rr_timber_saw", "neutral"): ["saw going", "somebodys sawing"],
    ("rr_timber_bucked", "actor"): ["log's off", "bucked it", "clear, push"],
    ("rr_timber_bucked", "ally"): ["ty", "nice sawing", "go go", "were rolling"],
    ("rr_timber_bucked", "victim"): ["they cleared it", "drop another", "ugh that was fast"],
    ("rr_timber_wedged", "actor"): ["wedge is out", "into the ferns lol", "not today"],
    ("rr_timber_wedged", "ally"): ["nice save", "wedged it", "ferns got it"],
    ("rr_timber_wedged", "victim"): ["they knocked the wedge out", "guard the saw next time", "ferns..."],
}
