"""The rules a map brings with it: its twist, its obstacles, its creatures.

A world's own twists and obstacles are written into the world's modules.  A
map built since brings what it adds in a module here, named after it --
``app/game/worlds/area_rules/<world>/<map>.py`` (see app/models/areas/ for
the rest of its files) -- which registers itself with its world as it is
imported::

    Rail Rivals    @rail_twists.register          class Elephant(Twist): kind = "elephant"
    Prop Panic     @prop_twists.register          class Penguins(Twist): kind = "huddle"
    Whodunit       @whodunit_twists.register      class Golem(Twist): kind = "golem"
    Sky Sprint     @sky_machines.register         class Shuttle(Machine): kind = "shuttle"
    Plunder Bay    @plunder_twists.register       class Bubbles(Twist): kind = "bubbles"
                   (and plunder_twists.creature(...) for what walks its island)

A world calls :func:`load` once its own registries exist.  A map without a
module here simply has no rules of its own.
"""
from __future__ import annotations

import importlib
from typing import Any, List

from ....models import areas
from ...maps import solo


def load(world_id: str) -> List[Any]:
    """Import the rules of every map of ``world_id`` that has some (only the
    maps being built, when BLOCKHAVEN_ONLY_AREAS names some), and return the
    modules."""
    out = []
    for area_id in areas.ORDER.get(world_id, []):
        name = "%s.%s.%s" % (__name__, world_id, area_id)
        if not solo.skip(area_id) and areas.exists(name):
            out.append(importlib.import_module(name))
    return out
