"""Prop Panic -- places full of things, and some of the things are people.

Every area is a building and its grounds, furnished from one catalogue of
props (catalogue.py): each prop that is placed is also a disguise the
hiders can take, and the area's ``extra["props"]`` carries the drawings so
the client can put a hider inside one.  ``extra["decor"]`` is every placed
prop, which is what a hunter's wrong guess hits.

The first twelve places are listed here.  Every place built since is a
module of its own beside them that nothing here names: its card
(app/models/world_areas/prop_panic/<place>.py) says what it is called, and
the ORDER beside the card puts it in the rotation, on the web and here alike.
"""
from __future__ import annotations

import importlib
from typing import Any, Dict, List, Tuple

from .....models import world_areas
from ..kit import build_world
from . import academy, chef, curio, farm, firehouse, grandma, lanes, megamart, museum, orbital, theatre, toyshop

AREAS = [
    ("grandma", grandma, "Grandma's Cottage"),
    ("toyshop", toyshop, "Tinker's Toy Emporium"),
    ("megamart", megamart, "MegaMart"),
    ("museum", museum, "The Museum After Dark"),
    ("academy", academy, "Hollowmere Academy"),
    ("chef", chef, "Le Grand Chef"),
    ("firehouse", firehouse, "Fire Station No. 9"),
    ("orbital", orbital, "The Starlight Orbital"),
    ("lanes", lanes, "Lucky Strike Lanes"),
    ("curio", curio, "Tock & Sons Curiosities"),
    ("theatre", theatre, "The Theatre Royal"),
    ("farm", farm, "The Big Red Barn"),
]


def newer() -> List[Tuple[str, Any, str]]:
    """The places built since, as AREAS lists the others.  Each module is
    found by its name, and only now that the map is being built, so one that
    is half written is nobody's trouble but its own."""
    return [(area_id, importlib.import_module("%s.%s" % (__name__, area_id)), name)
            for area_id, name in world_areas.names("prop_panic")]


def build() -> Dict[str, Any]:
    return build_world("Prop Panic", "prop_hunt", AREAS + newer())
