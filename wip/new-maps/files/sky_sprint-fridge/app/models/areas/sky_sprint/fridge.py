"""Fridge Magnet Mountain: what the website and the bots' chat know of it
(the course: app/game/maps/events/sky_sprint/fridge.py)."""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

AREA = {"name": "Fridge Magnet Mountain",
        "blurb": "A kitchen the size of a mountain range at breakfast, and the biggest fridge in the world to "
                 "climb. Hop the biscuits across the coffee, stand on the toast and wait for the ding, cross the "
                 "letters while they are blue, let the magnets throw you up the door, run a crayon rainbow, slide "
                 "down the shopping list -- and when somebody enormous opens the fridge to look for a snack, get "
                 "on the shelf. Red pushes, blue holds. Until the poles flip."}

TWIST = {
    "kind": "polarity",
    "line": "Polarity flip! Red holds and blue kicks -- trust the wrong colour!",
    "mind": "trust the red ones now",
    "says": "the poles flip and every magnet on the fridge means the opposite of its colour",
    "place": "a giant's kitchen at breakfast time, up the front of a fridge as big as a mountain and in among the "
             "eggs, the cheese and the frozen peas",
}

BADGES: List[Tuple[Any, ...]] = [
    ("ss_fridge_toast", "Best Thing Since Sliced Bread", "ss_fridge_toast", [1, 10, 40, 120],
     ["Lightly Done", "Golden", "Well Done", "Burnt to a Crisp"],
     "Were fired across the kitchen by the toaster on Fridge Magnet Mountain.", "em_ss_fridge_toast", "launches"),
    ("ss_fridge_raid", "Midnight Snacker", "ss_fridge_raid", [1, 5, 20, 60],
     ["Peckish", "Snacker", "Fridge Raider", "Top Shelf"],
     "Rode the shelf into the fridge before the door shut.", "em_ss_fridge_raid", "raids"),
]

SPEECH: List[Tuple[str, str, int, str]] = [
    ("ss_fridge_swat", "Swatted by the fridge door", 30,
     "The door of the giant fridge swung round and swept a racer off."),
]


def describe(kind: str, event: Dict[str, Any], name: str, team: str) -> Optional[Tuple[str, str]]:
    """How one of its events reads from one bot's side."""
    if kind != "ss_fridge_swat":
        return None
    by = str(event.get("by") or "somebody")
    if by == name:
        return ("The fridge door swept you off your feet.", "actor")
    ours = bool(team) and event.get("team") == team
    return ("The fridge door swatted %s." % by, "ally" if ours else "enemy")


CANNED: Dict[Tuple[str, str], List[str]] = {
    ("ss_fridge_swat", "actor"): ["WHO OPENED THAT", "the DOOR", "close the fridge!!", "nooo", "ow"],
    ("ss_fridge_swat", "ally"): ["the door got them", "mind the door", "oof"],
    ("ss_fridge_swat", "enemy"): ["lol the door", "swatted", "rip", "thanks, door"],
}
