"""Doctor Morrow's Volcano: what the web side, the badges and the bots' chat
know of it."""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

AREA: Dict[str, Any] = {
    "name": "Doctor Morrow's Volcano",
    "blurb": "A supervillain's housewarming in a hollow volcano, 1966: a rocket with a cat's face in the throat of "
             "it, a shark for a wall, a monorail on the ceiling, a casino on the crater's lip -- and fourteen "
             "trapdoors over the grotto.",
}

TWIST: Dict[str, Any] = {
    "kind": "trapdoors",
    "says": "the floors open under the guests and drop them in a grotto",
    "place": "a villain's lair in a hollow volcano, in 1966, on the night of the housewarming",
}

BADGES: List[Tuple[Any, ...]] = [
    ("wd_lair", "Mind the Floor", "wd_trapdoors", [1, 3, 10, 25],
     ["Agent", "Double Agent", "Agent 008", "Doctor Morrow's Own Headache"],
     "Caught the murderer while the trapdoors were opening.", "em_wd_lair", "trapdoor catches"),
    ("wd_lair_dive", "Perfect Ten", "wd_lair_splash", [1, 10, 50, 200],
     ["Damp", "Soaked", "High Diver", "Perfect Ten"],
     "Fell into Doctor Morrow's grotto, and was given marks for it.", "em_wd_lair_dive", "splashes"),
]

SPEECH: List[Tuple[str, str, int, str]] = [
    ("wd_lair_drop", "Through the floor", 40, "Doctor Morrow's Volcano: a trapdoor has opened under somebody."),
    ("wd_lair_button", "A red button", 40, "Doctor Morrow's Volcano: somebody has pressed the button that opens a room's trapdoors."),
]


def describe(kind: str, event: Dict[str, Any], name: str, team: str) -> Optional[Tuple[str, str]]:
    who = str(event.get("by") or "somebody")
    where = str(event.get("where") or "the floor")
    if kind == "wd_lair_drop":
        if who == name:
            return ("A trapdoor opened under you in %s and you fell in the grotto." % where, "victim")
        return ("A trapdoor opened under %s in %s." % (who, where), "neutral")
    if kind == "wd_lair_button":
        if who == name:
            return ("You pressed the red button and opened the trapdoors in %s." % where, "actor")
        return ("Somebody pressed a red button and the floor of %s is opening." % where, "neutral")
    return None


CANNED: Dict[Tuple[str, str], List[str]] = {
    ("wd_lair_drop", "victim"): ["AAAAAA", "ok who pressed that", "im wet now", "the jury gave me a 4", "not again"],
    ("wd_lair_drop", "neutral"): ["lol bye", "mind the stripes", "and then there was one less", "they just fell out of the room",
                                  "stay off the stripes!!"],
    ("wd_lair_button", "actor"): ["it said do not touch", "oops", "bye", "worth it"],
    ("wd_lair_button", "neutral"): ["who pressed it", "get off the stripes!", "somebody is at the button"],
}
