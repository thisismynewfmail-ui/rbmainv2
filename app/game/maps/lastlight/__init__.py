"""Last Light -- one server, four places to make a stand, and the bunker.

Each area is a complete, walled-in map of its own, built at the origin by
its module and placed far from the others, so no two are ever in sight of
each other (they are on a grid 2400 units apart; nothing draws past 1400).
The first four are listed here; the places added since are in places.py, and
the newest are known by their cards (app/models/world_areas/last_light/).  Only one
is played at a time: a round is fought in one until everybody is dead; a
place gets three rounds, and after the third wipe there the server shuffles
to another.  The holdout bunker, where people wait
for the next wave, sits on its own at the centre.

The parts of every area live in one list, and each area records the run of
it that is its own (``parts: [start, end]``) so the world can send a client
just the bunker and the area being played.
"""
from __future__ import annotations

import importlib
import traceback
from typing import Any, Dict, List

from ....models import world_areas
from ..builder import MapBuilder
from . import camp, docks, hospital, lobby, town
from .kit import KILL_Y, Area

SPACING = 2400.0

# id, module, name, offset, ground colour, fog distance
AREAS = [
    ("town", town, "Harrow Main Street", (-SPACING, 0.0), "#4f6b3a", 760.0),
    ("hospital", hospital, "St. Agnes Medical", (SPACING, 0.0), "#3f4a3a", 660.0),
    ("docks", docks, "Blackwater Docks", (0.0, -SPACING), "#3a4248", 560.0),
    ("camp", camp, "Cedar Pines Camp", (0.0, SPACING), "#4f6b34", 740.0),
]


AREA_IDS = [entry[0] for entry in AREAS]
_LOADED = []


def all_areas() -> List[tuple]:
    """Every area: the first four, and the places added since (places.py),
    each on its own slot of the grid round them.  Those are imported on
    first use rather than with this package -- every kit in the game
    imports this package's kit, and the newer places use those kits.

    The newest come last, in the order of their cards.  Their entries have
    no module, no ground colour and no fog: a place brings those itself, and
    is only imported when it is built."""
    if not _LOADED:
        from .places import ORDER, SLOTS
        for index, (area_id, name, ground_colour, fog) in enumerate(ORDER):
            module = importlib.import_module("%s.%s" % (__name__, area_id))
            sx, sz = SLOTS[index]
            AREAS.append((area_id, module, name, (sx * SPACING, sz * SPACING), ground_colour,
                          fog))
        for index, (area_id, name) in enumerate(world_areas.names("last_light"), len(ORDER)):
            sx, sz = SLOTS[index]
            AREAS.append((area_id, None, name, (sx * SPACING, sz * SPACING), None, None))
        AREA_IDS[:] = [entry[0] for entry in AREAS]
        _LOADED.append(True)
    return AREAS


def _build_newer(root: MapBuilder, area_id: str, name: str, ox: float,
                 oz: float) -> List[Dict[str, Any]]:
    """One of the newest places: its module imported by name, now, with its
    own ``GROUND`` colour and ``FOG`` distance beside its HALF, SKY and
    AMBIENT.  One that will not import, or will not build, is left out with
    its reason printed -- a round is never dealt to it, and the rest of the
    county is still there to be fought over."""
    before = len(root.parts)
    try:
        module = importlib.import_module("%s.%s" % (__name__, area_id))
        area = Area(root, area_id, name, ox, oz, module.HALF, module.SKY, module.AMBIENT,
                    getattr(module, "GROUND", "#4f6b3a"), fog=getattr(module, "FOG", 640.0))
        module.build(area)
        return [area.finish()]
    except Exception:
        print("[game] last_light: %s could not be built, and is left out" % area_id)
        traceback.print_exc()
        del root.parts[before:]
        return []


def build() -> Dict[str, Any]:
    root = MapBuilder("Last Light", sky=lobby.SKY, ambient=lobby.AMBIENT,
                      fog=420.0, ground="#3a3f46")
    hold = Area(root, "lobby", "The Holdout", 0.0, 0.0, lobby.HALF, lobby.SKY,
                lobby.AMBIENT, "#3a3f46", fog=420.0)
    lobby.build(hold)
    holdout = hold.finish()
    # the bunker is a hall and a range, not a square: its region is exactly
    # the rooms, so nothing samples (or probes) the rock round them
    holdout["rect"] = [lobby.HALL[0] - 2.0, lobby.RANGE[1] + 2.0,
                       lobby.HALL[2] - 2.0, lobby.HALL[3] + 2.0]

    areas: List[Dict[str, Any]] = []
    for area_id, module, name, (ox, oz), ground, fog in all_areas():
        if module is None:
            areas += _build_newer(root, area_id, name, ox, oz)
            continue
        area = Area(root, area_id, name, ox, oz, module.HALF, module.SKY,
                    module.AMBIENT, ground, fog=fog)
        module.build(area)
        areas.append(area.finish())

    for point in holdout["safe"]:
        root.spawn("survivors", point["p"][0], point["p"][1], point["p"][2],
                   point["yaw"])
    root.marker("mode", "survival")
    root.marker("lobby", holdout)
    root.marker("areas", areas)
    root.marker("nav_regions", [holdout["rect"]] + [a["rect"] for a in areas])
    root.kill_y = KILL_Y
    return root.to_dict()


def area_payload(map_data: Dict[str, Any], area_id: str) -> Dict[str, Any]:
    """The map one client needs while ``area_id`` is being played: the
    bunker's parts and that area's, and that area's sky."""
    markers = map_data["markers"]
    holdout = markers["lobby"]
    area = next((a for a in markers["areas"] if a["id"] == area_id),
                markers["areas"][0])
    parts = map_data["parts"]
    chosen = parts[holdout["parts"][0]:holdout["parts"][1]] + \
        parts[area["parts"][0]:area["parts"][1]]
    payload = {
        "name": "Last Light - %s" % area["name"],
        "parts": chosen,
        "spawns": map_data["spawns"],
        "markers": {"mode": "survival", "area": area["id"],
                    "area_name": area["name"], "lobby_rect": holdout["rect"],
                    "area_rect": area["rect"], "lure": area.get("lure"),
                    "centre": area.get("centre"), "extra": area.get("extra") or {},
                    "cameras": area.get("cameras") or []},
        "sky": area["sky"],
        "ambient": area["ambient"],
        "fog": area["fog"],
        "ground": area["ground"],
        "kill_y": map_data["kill_y"],
    }
    # a place with a set piece of its own: what there is to work, and the
    # solids it switches on and off
    if (area.get("points") or {}).get("station"):
        payload["markers"]["stations"] = area["points"]["station"]
    if area.get("dynamic"):
        payload["markers"]["dynamic"] = area["dynamic"]
    return payload
