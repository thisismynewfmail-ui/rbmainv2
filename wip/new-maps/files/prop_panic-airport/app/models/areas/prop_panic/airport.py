"""Jetway Terminal (Prop Panic): what the web side knows about it -- a
jet-age airport on a wet violet evening, home of Marmalade Air ("Spread your
wings").

The place itself is app/game/maps/events/prop_panic/airport.py, its rules
app/game/worlds/area_rules/prop_panic/airport.py and its moving scenery, its
arrival scene and the client half of the security sweep
static/js/worlds/prop_panic/airport.js.
"""
from __future__ import annotations

from typing import Any, Dict, List, Tuple

AREA = {
    "name": "Jetway Terminal",
    "blurb": "A jet-age airport under great white shells of concrete, a jumbo's nose at the "
             "lounge window and the rain coming down violet over the runway: the check-in hall and "
             "its flapping board, duty free, the noodle bar, the crew academy, a whole jumbo to "
             "board from its cargo hold to the piano upstairs, the baggage hall and its belts "
             "underneath, a neon tunnel, the control tower, the hangar -- and Gate 13 1/2. When "
             "security sweeps the terminal, a tall green X-ray goes through every wall in it, and "
             "only something made of metal looks like what it says it is.",
}

TWIST = {
    "kind": "xray",
    "mind": "be made of metal when the X-ray comes",
    "says": "a tall green X-ray sweeps the terminal end to end and shows up every hider that is not "
            "disguised as something metal",
    "line": "Security sweep! The X-ray shows up anything that is not metal -- watch behind the curtain!",
    "hide": "Security sweep! Be something metal before the green curtain reaches you, or get behind lead.",
    "place": "a jet-age airport on a rainy evening",
}

DISGUISES = 38

BADGES: List[Tuple[Any, ...]] = [
    ("pp_nothing_to_declare", "Nothing to Declare", "pp_xray", [1, 5, 15, 40, 100],
     ["Passenger", "Officer", "Inspector", "Head of Security", "The Whole Checkpoint"],
     "At Jetway Terminal, found a hider the X-ray had shown up.", "em_pp_xray", "X-ray finds"),
    ("pp_heavy_metal", "Heavy Metal", "pp_xray_metal", [1, 5, 20, 60, 150],
     ["Belt Buckle", "Pocket Full of Keys", "Golf Bag", "Filing Cabinet", "Whole Aeroplane"],
     "At Jetway Terminal, let the X-ray go straight through you by being made of metal.", "em_pp_metal",
     "sweeps got through"),
]

SPEECH: List[Tuple[str, str, int, str]] = [
    ("pp_xray_caught", "Shown up by the X-ray", 32,
     "Jetway Terminal: the X-ray passes a hider that is not made of metal and shows everybody the "
     "person inside."),
    ("pp_xray_beep", "The arch beeps", 22,
     "Jetway Terminal: something made of metal walked through security's arch by itself, and it beeped."),
]


def describe(kind: str, event: Dict[str, Any], name: str, team: str) -> Any:
    """How it reads from one bot's side: (text, "actor" | "ally" | "victim" |
    "neutral")."""
    by = str(event.get("by") or "somebody")
    where = str(event.get("what") or "the terminal")
    mine = bool(team) and str(event.get("by_team") or "") == team
    if kind == "pp_xray_caught":
        if by == name:
            return ("The X-ray went through you and everybody can see your bones. Move!", "victim")
        if mine:
            return ("The X-ray caught your teammate %s near %s." % (by, where), "victim")
        return ("The X-ray shows a person near %s -- that is a hider!" % where, "ally")
    if by == name:
        return ("You are made of metal and you set off the arch at security.", "actor")
    if mine:
        return ("The arch at security beeped at your teammate %s." % by, "victim")
    return ("The arch at security beeped: something metal just walked through it by itself.", "ally")


CANNED: Dict[Tuple[str, str], List[str]] = {
    ("pp_xray_caught", "victim"): ["my bones", "not the x ray", "should have been a trolley", "seen"],
    ("pp_xray_caught", "ally"): ["bones over there", "saw a skeleton", "x ray got one", "thats not a suitcase"],
    ("pp_xray_beep", "actor"): ["beep", "its my belt", "oops the arch"],
    ("pp_xray_beep", "victim"): ["who beeped", "mind the arch"],
    ("pp_xray_beep", "ally"): ["the arch beeped", "somebody at security", "beep beep, got you"],
}
