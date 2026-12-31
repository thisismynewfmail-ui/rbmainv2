"""Rail Rivals -- two rival companies, one gold race, a railroad for every
round of it.

Each area is a complete railroad of its own: two tracks from the west end
to the east end that cross in the middle (see rails.py), with the starting
yards, the depots, the brake levers, the coal and the terminus on each.

The first seventeen are listed here.  Every line built since is a module of
its own beside them that nothing here names: its card
(app/models/world_areas/rail_rivals/<line>.py) says what it is called, and
the ORDER beside the card puts it in the rotation, on the web and here alike.
"""
from __future__ import annotations

import importlib
from typing import Any, Dict, List, Tuple

from .....models import world_areas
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
]


def newer() -> List[Tuple[str, Any, str]]:
    """The lines built since, as AREAS lists the others.  Each module is
    found by its name, and only now that the map is being built, so one that
    is half written is nobody's trouble but its own."""
    return [(area_id, importlib.import_module("%s.%s" % (__name__, area_id)), name)
            for area_id, name in world_areas.names("rail_rivals")]


def build() -> Dict[str, Any]:
    return build_world("Rail Rivals", "payload_race", AREAS + newer())
