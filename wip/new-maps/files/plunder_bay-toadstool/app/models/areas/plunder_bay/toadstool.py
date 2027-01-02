"""Toadstool Atoll: what the website and the bots' chat know about it.

The place is app/game/maps/events/plunder_bay/toadstool.py, its twist (the
spore bloom) app/game/worlds/area_rules/plunder_bay/toadstool.py, its moving
scenery, arrival and picture static/js/worlds/plunder_bay/toadstool.js.
"""
from __future__ import annotations

from typing import Any, Dict, List, Tuple

AREA: Dict[str, Any] = {
    "name": "Toadstool Atoll",
    "blurb": "Violet dusk over a luminous sea, and an atoll of toadstools as big as cathedrals: bracket-fungus "
             "stairs round the stalks, silk bridges from cap to cap, a tavern on three floors of a hollow "
             "one, houses on the backs of giant snails, glowing tunnels of white threads underneath -- and in "
             "the middle of the lagoon the Queen, with the idol under her veil. Then the whole island "
             "breathes out: gravity lets go, and pirates leap the treetops with their loot.",
}

TWIST: Dict[str, Any] = {
    "kind": "spores",
    "line": "Spore bloom! Everybody's light as thistledown -- get up on the caps, there's jewels on them!",
    "mind": "mind the spores",
    "says": "the giant toadstools breathe out and the whole crew goes light as thistledown",
    "place": "an atoll of mushrooms as big as cathedrals, at violet dusk",
}

BADGES: List[Tuple[Any, ...]] = [
    ("pb_thistledown", "Thistledown", "pb_spores", [1, 5, 15, 40, 100],
     ["Button", "Sporeling", "Cap Hopper", "Treetop Corsair", "Thistledown"],
     "Took treasure off a cap top, or out of the air, while Toadstool Atoll's spores had everybody floating.",
     "em_pb_spores", "bloom hauls"),
]
