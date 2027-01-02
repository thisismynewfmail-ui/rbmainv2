"""Rail Rivals -- four frontier lines, two rival companies, one gold race.

Each area is a complete railroad of its own: two tracks from the west end
to the east end that cross in the middle (see rails.py), with the starting
yards, the depots, the brake levers, the coal and the terminus on each.
"""
from __future__ import annotations

from typing import Any, Dict

from ... import solo
from ..kit import build_world
from . import (bayou, dustbowl, firemountain, goldspike, gusher, highland, lantern, longhorn, nightmarket,
               pelican, redcentre, redrock, sidewinder, silverpine, thunder, union, zigzag)

AREAS = [
    ("dustbowl", dustbowl, "Dustbowl Gulch"),
    ("silverpine", silverpine, "Silverpine Pass"),
    ("redrock", redrock, "Redrock Mesa"),
    ("lantern", lantern, "Lantern Deep"),
    # the lines built since, each with a twist of its own (rail_twists.py)
    ("goldspike", goldspike, "Golden Spike Summit"),
    ("union", union, "Union Terminal"),
    ("thunder", thunder, "Thunder Junction"),
    ("sidewinder", sidewinder, "Sidewinder Dunes"),
    ("gusher", gusher, "Gusher Flats"),
    ("pelican", pelican, "Pelican Wharf"),
    ("longhorn", longhorn, "Longhorn Stockyards"),
    # the eight built after it (each with a client script of its own,
    # static/js/worlds/rail_rivals/<id>.js)
    ("zigzag", zigzag, "Cloud Tea Zigzag"),
    ("redcentre", redcentre, "Red Centre"),
    ("bayou", bayou, "Bayou Fifolet"),
    ("firemountain", firemountain, "Fire Mountain"),
    ("nightmarket", nightmarket, "Neon Night Market"),
    ("highland", highland, "Glenmorrow Viaduct"),
] + solo.more("rail_rivals", __name__)     # ... and the maps that bring files of their own


def build() -> Dict[str, Any]:
    return build_world("Rail Rivals", "payload_race", AREAS)
