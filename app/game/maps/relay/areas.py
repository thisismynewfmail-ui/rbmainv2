"""Blackout Relay's rotation, in the order the world page lists it.

Each entry is a module of this package (``build(area)`` and its ``HALF``,
``SKY``, ``AMBIENT``, ``GROUND`` and ``FOG``) and the map's name.  The web
side's list of the same maps (names, blurbs, thumbnails) is the world's
registry entry in app/models/worlds.py; tools/relaytests.py holds the two to
each other.

ORDER is the rotation's first maps and stays as it is.  A newer map is not
listed here: it brings a card (app/models/world_areas/blackout_relay/<map>.py)
and is in the rotation when that package's ORDER names it, for the web and the
game alike.  ``rotation()`` is all of them.
"""
from __future__ import annotations

from typing import Any, Dict, List, Tuple

from ....models import world_areas

WORLD = "blackout_relay"

ORDER = [
    ("substation", "Substation Nine"),
    ("thimble", "Thimble Acre"),
    ("orrery", "The Orrery"),
    ("saltglass", "Saltglass Flats"),
    ("drawdown", "Drawdown"),
    ("lantern", "Lantern Terraces"),
    ("meteora", "Meteora"),
    ("circuit", "Circuit City"),
    ("snowglobe", "Snowglobe Hollow"),
    ("bigear", "Big Ear Array"),
    ("polder", "Polderhaven"),
    ("leviathan", "Leviathan Quarry"),
    ("stacks", "The Grand Stacks"),
    ("steamworks", "Steamworks Caldera"),
    ("saddleback", "Saddleback Observatory"),
    ("stepwells", "Patang Stepwells"),
    ("shellback", "Shellback"),
    ("corniche", "Corniche Grand Prix"),
    ("lavande", "Sainte-Lavande"),
    ("claylegion", "The Clay Legion"),
    ("tomorrow", "The Tomorrow Fair"),
    ("canopy", "Kapok Canopy"),
    ("breakers", "Breaker's Beach"),
]


def rotation() -> List[Tuple[str, str]]:
    """(id, name) of every map after Ironvale: the first ones, then the newer
    ones by their cards."""
    return [(a, n) for a, n in ORDER] + world_areas.names(WORLD)


def cards() -> Dict[str, Dict[str, Any]]:
    """The newer maps' registry entries, by id."""
    return {entry["id"]: entry for entry in world_areas.entries(WORLD)}
