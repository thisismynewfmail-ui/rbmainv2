"""Prize Studio 5 -- Saturday night, 1974: the home of the loudest game show
on television, with its giant Wheel, and of everybody else's shows too.

Plan (north is -z; the ground floor, 0, over the cable ducts, -13, and
under the upper floor, 16)::

    z -132 +------- behind the scenery, plywood and props --------+----------------------+
           |  THE MOON   |  CASTLE BADSET   |  THE JUNGLE         |  THE PRIZE WAREHOUSE |
    z  -76 |  (its crater goes down to the ducts)                 |  (racks, caravans,   |
           |  the camera aisle -- THE WORKS (a donkey turns the   |   forty toasters,    |
    z  -50 +-----------+  Wheel) -- a walkway over --+------------+   a mountain of gifts)
           | BAKE OR   |  the stage: the WHEEL, the  |  the canteen (extras in costume) --
           | BREAK!    |  turntable, doors 1 2 3     +--+-- the servery --+   (over it: the
    z    2 +-----------+  the studio floor, the band |st|                 |   control gallery,
           | WEATHER   |  the audience, rising to    |ar|  STAGE TWO: a   |   make-up, three
           | CORNER    |  the bar; the seekers' booth|s |  very small     |   dressing rooms)
    z   52 +-----------+  under it ------------------+  |  city           |
           | THE NOISE |  the foyer (the Golden      |  +---------+-------+
           | ROOM      |  Toaster bar over it)       |  | COMPUTER| PUPPET|   (the sun deck
    z   84 +-----------+-----------------------------+--+---------+-------+    over them)
    backlot:  the forecourt, the queue, the plaza (-3.2) with the 5 fountain,
    goats, boot,  the prize car on its turntable; the car park; transmitter hill
    custard, foam

Over the west wing: rehearsals, the costume store and the Green Room.  The
lighting catwalks (28) cross over Stage One.  The cable ducts run round
under all of it and come up in the moon's crater, behind the stage, in the
warehouse, in the car park and through a grotto in the plaza.

The twist is the Wheel (app/game/worlds/area_rules/prop_panic/gameshow.py):
it is spun, and what it lands on happens to every hider in the building.

The plan of the walls and the tools they are drawn with are in
gameshow_plan.py, the rooms in gameshow_rooms.py, the grounds in
gameshow_grounds.py, and the things that belong here to hide as in
gameshow_props.py.
"""
from __future__ import annotations

import math
import random
from typing import List

from ..kit import ArenaArea, backdrop, carve, flight, ground, plate, rect, slab
from . import catalogue as cat
from . import gameshow_props  # noqa: F401  (brings the place's own things to be)
from . import gameshow_grounds as out
from . import gameshow_meta as meta
from . import gameshow_rooms as rooms
from . import gameshow_sets as sets
from . import gameshow_upstairs as upstairs
from .gameshow_plan import (
    AUBERGINE, BROWN, C0, C1, C2, CHROME, CREAM, CRATER, CUSTARD, D1, DARK, DOCK, DUCTS, EW, F, FN, FOYER, FOYER_VOID,
    FS, GOLD, HALF, HALL, HX, HZ, JUNGLE_POOL, MAGENTA, MEZZ, MOAT, ORANGE, P, PLAZA, PLAZA_Y, PURPLE, RT, SE, STAGE_ONE, STEEL,
    SUNDECK, SUNSET, SW, T, TANGERINE, TEAL, TOP1, TOP2, UB, UC, WALLS, WE, WELLS, XE, XW, YELLOW, ZD, ZN, ZS, coat, disjoint, grown,
    plan, tunnel_walls)
from .grounds import rail, rig, wall_with

# Saturday evening: a sky the colour of the studio's own stripes
SKY = {"top": "#b480dc", "horizon": "#ffc27a", "sun": [-0.55, 0.62, 0.5], "clouds": 0.42, "tint": "#ffdcb0"}
AMBIENT = "#ffe4c4"
GROUND = "#8a84a0"
FOG = 1000.0


# ================================================================ the shell
def _ground(b: ArenaArea) -> None:
    """The ground, cut away for the ducts, the plaza, the custard, the moat
    and the jungle's pool; the ducts' floors, walls and lids; the stairs
    down to them."""
    holes = [grown(r, 1.0) for r in DUCTS]
    ground(b, GROUND, soil="#6a5a72", material="", holes=holes + [PLAZA, CUSTARD, MOAT, JUNGLE_POOL])
    lid = "#574f74"
    for r in disjoint(holes):
        plate(b, carve(r, WELLS + [PLAZA]), 0.0, -UC, lid)
    plate(b, disjoint(DUCTS), UB, 1.0, "#4a4468", studs=True)
    tunnel_walls(b, DUCTS, UB, UC, 1.0, "#6a628c", low=[(PLAZA, PLAZA_Y - 0.8)])


def _duct_stairs(b: ArenaArea) -> None:
    grey, edge = "#8a84a8", YELLOW
    # behind the stage, in the warehouse, in the car park
    flight(b, "x", -26.0, -50.0, -56.0, ZD, UB, F, grey, fill=UB, rise=1.5, lights=edge)
    flight(b, "z", -84.0, -108.0, 90.0, 100.0, UB, F, grey, fill=UB, rise=1.5, lights=edge)
    flight(b, "z", 88.0, 112.0, 90.0, 100.0, UB, 0.0, grey, fill=UB, rise=1.5, lights=edge)
    # up to the plaza
    flight(b, "z", 78.0, 101.0, 26.0, 34.0, UB, PLAZA_Y, grey, fill=UB, rise=1.5, lights=edge)
    slab(b, rect(26.0, 34.0, 101.0, 104.0), PLAZA_Y, PLAZA_Y - UB, grey)
    rail(b, "x", -56.25, -50.0, -29.5, F, ORANGE, h=3.2, t=0.5, posts=GOLD)
    rail(b, "z", -29.75, -56.0, ZD, F, ORANGE, h=3.2, t=0.5)
    for x in (89.75, 100.25):
        rail(b, "z", x, -108.0, -87.5, F, ORANGE, h=3.2, t=0.5, posts=GOLD)
    rail(b, "x", -87.75, 90.0, 100.0, F, ORANGE, h=3.2, t=0.5)
    # the moon crater: a square spiral of ledges round a pillar of rock
    x0, x1, z0, z1 = CRATER
    rock = ("#a29cb8", "#948eac", "#8680a0")
    w, drop = 6.0, -UB / 4.0
    core = rect(x0 + w, x1 - w, z0 + w, z1 - w)
    slab(b, core, -0.8, -0.8 - UB, "#7c7696")
    corners = [rect(x1 - w, x1, z1 - w, z1), rect(x0, x0 + w, z1 - w, z1), rect(x0, x0 + w, z0, z0 + w), rect(x1 - w, x1, z0, z0 + w)]
    legs = [("x", x1 - w, x0 + w, z1 - w, z1), ("z", z1 - w, z0 + w, x0, x0 + w), ("x", x0 + w, x1 - w, z0, z0 + w),
            ("z", z0 + w, z1 - w, x1 - w, x1)]
    y = 0.0
    for k, (axis, near, far, lo, hi) in enumerate(legs):
        slab(b, corners[k], y, 1.4 if k < 3 else y - UB, rock[k % 3], studs=True)
        flight(b, axis, near, far, lo, hi, y, y - drop, rock[(k + 1) % 3], fill=(y - drop - 1.4) if k < 2 else UB, rise=1.2)
        y -= drop


def _walls(b: ArenaArea) -> None:
    for w in WALLS:
        wall_with(b, w["axis"], w["at"], w["t"], w["lo"], w["hi"], w["y0"], w["y1"], w["colour"], w["doors"], w["wins"],
                  frame=w["frame"], out=w["out"] or 1, glass_colour="#ffd9a0" if w["out"] else "#bfe4ff")
        if w["y0"] <= 0.0:                                # a sill in every ground-floor doorway
            for a, c, bottom, _ in w["doors"]:
                if bottom <= F:
                    h = w["t"] / 2.0
                    area = rect(w["at"] - h, w["at"] + h, a, c) if w["axis"] == "z" else rect(a, c, w["at"] - h, w["at"] + h)
                    slab(b, area, F, F, BROWN)


def _decks(b: ArenaArea) -> None:
    """The floor upstairs (open over the foyer's stairs), the roofs."""
    t = D1 - C0
    slab(b, rect(XW, WE, ZS, 2.0), D1, t, CREAM)
    slab(b, rect(XW, WE, 3.0, RT), D1, t, CREAM)
    slab(b, rect(XW, WE, FN, FS), D1, t, CREAM)
    plate(b, carve(FOYER, FOYER_VOID), D1, t, CREAM)
    slab(b, rect(EW, XE, -36.0, 56.0), D1, t, CREAM)
    slab(b, MEZZ, D1, t, STEEL, studs=True)
    slab(b, rect(EW, XE, 57.0, FS), D1, t, CREAM)
    # the roofs of the wings, of Stage One and of the dock
    t = TOP1 - C1
    roof = "#9a86b8"
    for area in (rect(XW, WE, ZS, 2.0), rect(XW, WE, 3.0, RT), rect(XW, WE, FN, FS), FOYER, rect(EW, 98.0, -36.0, 8.0),
                 rect(EW, 98.0, 9.0, 56.0), HALL, rect(108.0, XE, -36.0, -4.0), rect(108.0, XE, -3.0, 26.0),
                 rect(108.0, XE, 27.0, 56.0), rect(EW, XE, ZN, -37.0)):
        slab(b, area, TOP1, t, roof, studs=True)
    slab(b, STAGE_ONE, TOP2, TOP2 - C2, "#7a5cae", studs=True)
    slab(b, DOCK, TOP2, TOP2 - C2, "#8468b4", studs=True)


def build(b: ArenaArea) -> None:
    rng = random.Random(1974)
    plan()
    _ground(b)
    _duct_stairs(b)
    _walls(b)
    _decks(b)
    rooms.furnish(b, rng)
    sets.furnish(b, rng)
    upstairs.furnish(b, rng)
    out.furnish(b, rng)
    # every chasing bulb and every screen in the place, drawn by one rig each
    rig(b, "gs_bulbs", 0.0, 0.0, 0.0, runs=b.extra.pop("bulbs"))
    rig(b, "gs_screens", 0.0, 0.0, 0.0, list=b.extra.pop("screens"))
    meta.mark(b)
    cat.finish(b, "film_cans")
