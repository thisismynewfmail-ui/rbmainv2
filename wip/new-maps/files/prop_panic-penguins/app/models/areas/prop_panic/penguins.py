"""Penguin Station Zero (Prop Panic): what the web side knows about it.

The place is built by app/game/maps/events/prop_panic/penguins.py, its twist
(the huddle, the feeding bell, the fish) runs in
app/game/worlds/area_rules/prop_panic/penguins.py, and everything that moves
in it is drawn by static/js/worlds/prop_panic/penguins.js.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

AREA = {
    "name": "Penguin Station Zero",
    "blurb": "An Antarctic base in blizzard season: candy-coloured pods on stilts, tube corridors and "
             "roof walks, a jungle under glass, an explorers' hut from 1911, a plane nose-down over a "
             "crevasse and something very big frozen under the South Pole. The neighbours are "
             "penguins, and nosy: keep still too long and they gather round to look.",
}

TWIST = {
    "kind": "huddle",
    "mind": "mind the penguins",
    "says": "real penguins huddle round any hider who has kept still too long, quickest of all when "
            "the feeding bell goes",
    "line": "The feeding bell! Every penguin on the station is out looking: see what they gather round.",
    "hide": "The feeding bell! Every penguin is out looking for something to stare at -- keep moving, or "
            "taunt to scare them off.",
    "place": "an Antarctic research station overrun by penguins",
}

DISGUISES = 42                 # the kinds it brings (cat.extend in the place's own module)

BADGES: List[Tuple[Any, ...]] = [
    ("pp_follow_flock", "Follow the Flock", "pp_huddle", [1, 5, 15, 40, 100],
     ["Chick", "Waddler", "Rockhopper", "Emperor", "Colony Leader"],
     "At Penguin Station Zero, found a hider the penguins had huddled round.", "em_pp_huddle",
     "huddles broken up"),
    ("pp_nothing_to_see", "Nothing to See Here", "pp_shoo", [1, 10, 40, 120, 300],
     ["Shh", "Go Away", "Shoo!", "Penguin Proof", "Invisible to Birds"],
     "At Penguin Station Zero, shook off penguins that had come over to look at you.", "em_pp_shoo",
     "penguins shaken off"),
]

SPEECH: List[Tuple[str, str, int, str]] = [
    ("pp_huddle", "Huddled", 35,
     "Penguin Station Zero: three penguins or more gather round a hider."),
    ("pp_wrong_penguin", "Wrong penguin", 40,
     "Penguin Station Zero: a seeker pops a real penguin by mistake."),
    ("pp_fish", "Fish", 20,
     "Penguin Station Zero: a seeker throws a fish and the penguins run to it."),
]


def describe(kind: str, event: Dict[str, Any], name: str, team: str) -> Optional[Tuple[str, str]]:
    """How one of its events reads from one bot's side."""
    by = str(event.get("by") or "somebody")
    me, mine = by == name, bool(team) and str(event.get("by_team") or "") == team
    where = str(event.get("what") or "") or "here"
    if kind == "pp_huddle":
        if me:
            return ("The penguins have huddled round you near %s and everybody can see. Move, or taunt "
                    "to scare them off." % where, "victim")
        if mine:
            return ("The penguins have huddled round your teammate %s." % by, "victim")
        return ("The penguins are huddled round something near %s -- that is a hider!" % where, "ally")
    if kind == "pp_wrong_penguin":
        who = str(event.get("who") or "a penguin")
        if me:
            return ("You popped %s. %s is a real penguin." % (who, who), "actor")
        if mine:
            return ("%s just popped %s, who is a real penguin." % (by, who), "ally")
        return ("A seeker (%s) popped %s, an actual penguin, near %s." % (by, who, where), "neutral")
    if kind == "pp_fish":
        if me:
            return ("You threw a fish near %s: watch who the penguins find there." % where, "actor")
        if mine:
            return ("%s threw a fish near %s: the penguins are off to look." % (by, where), "ally")
        return ("A seeker threw a fish near %s and every penguin about is running that way." % where, "victim")
    return None


CANNED: Dict[Tuple[str, str], List[str]] = {
    ("pp_huddle", "victim"): ["shoo", "go AWAY", "not now gerald", "stop looking at me"],
    ("pp_huddle", "ally"): ["follow the penguins", "theyve got one", "huddle!", "check the crate they like"],
    ("pp_wrong_penguin", "actor"): ["sorry gerald", "that was a real one", "oops penguin", "my bad birb"],
    ("pp_wrong_penguin", "ally"): ["thats a REAL penguin", "poor gerald", "dont pop the staff"],
    ("pp_wrong_penguin", "neutral"): ["lol they popped gerald", "justice for doris", "wasnt me"],
    ("pp_fish", "actor"): ["fetch", "go on, find them", "dinner!", "fish out"],
    ("pp_fish", "ally"): ["nice throw", "watch the penguins", "fish away"],
    ("pp_fish", "victim"): ["they threw a fish", "oh no fish", "not the fish"],
}
