"""Prop Panic -- four places full of things, and some of the things are
people.

Every area is a building and its grounds, furnished from one catalogue of
props (catalogue.py): each prop that is placed is also a disguise the
hiders can take, and the area's ``extra["props"]`` carries the drawings so
the client can put a hider inside one.  ``extra["decor"]`` is every placed
prop, which is what a hunter's wrong guess hits.
"""
from __future__ import annotations

from typing import Any, Dict

from ... import solo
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
] + solo.more("prop_panic", __name__)     # ... and the maps that bring files of their own


def build() -> Dict[str, Any]:
    return build_world("Prop Panic", "prop_hunt", AREAS)
