"""Xochi Gardens: what the website and the bots' chat know about it.

The place is app/game/maps/events/plunder_bay/xochi.py, its twist (the
drift) app/game/worlds/area_rules/plunder_bay/xochi.py, its moving scenery,
arrival scene and picture static/js/worlds/plunder_bay/xochi.js.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

AREA: Dict[str, Any] = {
    "name": "Xochi Gardens",
    "blurb": "Flower gardens afloat on a lake in a volcano's lap: canals and painted boats, a temple "
             "dripping with marigolds that the canal runs right through, a market, a ballcourt, an "
             "aqueduct with its great wheels -- and down in the turquoise halls below, an axolotl as "
             "big as a hill, asleep. When the conch sounds it turns over, the gardens come loose, and "
             "each slides off to whichever crew has the most hands aboard.",
}

TWIST: Dict[str, str] = {
    "kind": "drift",
    "line": "The gardens are casting off -- get aboard one and steer it home to our side!",
    "mind": "mind which way your garden drifts",
    "says": "a conch sounds and the floating gardens slide away, treasure and all, to whichever crew has "
            "the most hands aboard",
    "place": "flower gardens afloat on the canals of a lake among volcanoes, on a brilliant morning",
}

BADGES: List[Tuple[Any, ...]] = [
    ("pb_gardener", "Garden Thief", "pb_gardens", [1, 5, 15, 40, 100],
     ["Weeder", "Poler", "Garden Thief", "Harbour Master", "Lord of the Lake"],
     "Rode one of Xochi Gardens' floating gardens home to your own crew's mooring.",
     "em_pb_gardener", "gardens brought home"),
]

SPEECH: List[Tuple[str, str, int, str]] = [
    ("pb_garden_home", "A garden comes home", 35,
     "A crew steered one of the floating gardens to its own side's mooring."),
]


def describe(kind: str, event: Dict[str, Any], name: str, team: str) -> Optional[Tuple[str, str]]:
    """How a garden tying up reads from one bot's side."""
    if kind != "pb_garden_home":
        return None
    by = str(event.get("by") or "")
    what = str(event.get("what") or "a garden")
    if by and by == name:
        return ("You brought %s home to your crew's mooring." % what, "actor")
    if bool(team) and event.get("team") == team:
        return ("%s brought %s home to our side." % (by or "The crew", what), "ally")
    return ("%s took %s off to their side." % (by or "The other crew", what), "enemy")


CANNED: Dict[Tuple[str, str], List[str]] = {
    ("pb_garden_home", "actor"): ["parked it", "my garden now", "flowers for the captain", "docked", "yarr, delivery"],
    ("pb_garden_home", "ally"): ["nice steering", "our garden now", "good poling", "yarr"],
    ("pb_garden_home", "enemy"): ["they stole a garden", "get it back", "hop on the next one", "lol our garden"],
}
