"""Hulltown (Plunder Bay): a pirate city built entirely out of wrecked ships.

The place is app/game/maps/events/plunder_bay/hulltown.py, its rules -- the
Black Spot -- app/game/worlds/area_rules/plunder_bay/hulltown.py, its moving
scenery static/js/worlds/plunder_bay/hulltown.js.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

AREA: Dict[str, Any] = {
    "name": "Hulltown",
    "blurb": "A pirate city built entirely out of wrecked ships, at the blue hour with the rain just gone: "
             "hulls for houses, masts for bridges, a thousand lanterns. Drink on the ceiling of the "
             "Upside-Down Tavern, haggle in the Rope Market, climb past forty figureheads to the Court of "
             "Pirates and its stained-glass stern -- and walk the Plank back down through every deck to "
             "the Bilges. Then the harbour bell tolls, and somebody has just been handed the Black Spot: "
             "pass it on before it takes you.",
}

TWIST: Dict[str, str] = {
    "kind": "blackspot",
    "line": "The Black Spot is out! If you've got it, touch somebody else before the time runs out -- "
            "if you haven't, keep your distance!",
    "mind": "mind who touches you",
    "says": "a pirate in Hulltown is handed the Black Spot and has twenty seconds to pass it on",
    "place": "a pirate city stacked out of a hundred wrecked ships, at the blue hour after rain",
}

BADGES: List[Tuple[Any, ...]] = [
    ("pb_spot", "The Black Spot", "pb_spots", [1, 5, 15, 40, 100],
     ["Marked", "Shifty Hands", "Hot Potato", "Spot Remover", "Nobody's Fault"],
     "Passed the Black Spot on to another pirate in Hulltown before the time ran out.",
     "em_pb_spot", "spots passed on"),
]

SPEECH: List[Tuple[str, str, int, str]] = [
    ("pb_spot_dragged", "The Black Spot is served", 40,
     "In Hulltown the Black Spot's time ran out: the skeleton hands came up through the floor and took "
     "whoever was holding it, and left a purse of gold behind."),
]


def describe(kind: str, event: Dict[str, Any], name: str, team: str) -> Optional[Tuple[str, str]]:
    """How the Spot being served reads from one bot's side."""
    if kind != "pb_spot_dragged":
        return None
    who = str(event.get("by") or "somebody")
    if who == name:
        return ("The Black Spot took you -- skeleton hands dragged you down through the floor.", "actor")
    if team and event.get("by_team") == team:
        return ("The Black Spot took %s, one of ours." % who, "ally")
    return ("The Black Spot took %s, one of theirs, and left a purse of gold." % who, "enemy")


CANNED: Dict[Tuple[str, str], List[str]] = {
    ("pb_spot_dragged", "actor"): ["noooo", "who gave me that", "not fair", "I had it for ONE second"],
    ("pb_spot_dragged", "ally"): ["oh no", "he didn't pass it", "lol rip", "there goes another one"],
    ("pb_spot_dragged", "enemy"): ["GET THE GOLD", "ha ha", "should've passed it", "free gold"],
}
