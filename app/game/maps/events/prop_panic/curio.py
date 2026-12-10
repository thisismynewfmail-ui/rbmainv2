"""Tock & Sons Curiosities -- a Victorian clockmaker's and curiosity shop on
a foggy London street at night: the shop floor of glass cases and
grandfather clocks, the showroom, the workshop and the stockroom; upstairs
the Tocks' parlour, study, bedroom, clock gallery and kitchen; an attic
behind the great clock face of the tower; a cellar vault of oddities. Over
the cobbled street, the Crooked Spoon; a garden square to the west, the
stable yard behind.

Plan (north is -z)::

    z -110  the stable yard (a well, the coal, the cab horse's stable)
    z  -60  +---- workshop ----+---- stockroom ----+
            |  (cellar under)  |                    |  first floor: clock gallery,
    z  -30  +---- the shop floor ------+ showroom --+  kitchen; parlour, study,
            |  counter, cases, clocks  |  clocks    |  bedroom; the attic above
    z   24  +--- bay windows, the door, the tower --+
    z   30  the street (cobbles, gas lamps, a hansom cab)
    z   74  the Crooked Spoon; terraces; the garden square to the west

The twist is the cuckoo clocks (the rules' ``cuckoo``): every so often
they all strike the hour, and each cuckoo points out the nearest hider
within reach of its clock.
"""
from __future__ import annotations

import math
import random
from typing import List, Sequence, Tuple

from ..kit import ArenaArea, carve, flight, ground, letters, plate, rect, sign_decal, slab, wall_sign
from . import catalogue as cat
from . import furniture as fx
from .catalogue import B, C, K, M, R, S, place, stamp
from .grounds import Spots, flat, rail, rig, skirt_ring, stepped_roof, wall_with
from .rooms import PAINT, covering, paint, pen_door, tiled

HALF = (120.0, 110.0)
SKY = {"top": "#141824", "horizon": "#4a4c58", "sun": [0.3, 0.4, -0.8], "clouds": 0.6, "tint": "#c8c0a8"}
AMBIENT = "#9c9cac"
GROUND = "#4a4a50"
FOG = 900.0

# ---------------------------------------------------------------- palette
BRICK = "#7a3a2a"
SOOT = "#3a3434"
STONE = "#b8b0a0"
WOOD = "#5a3a24"
WOOD_DARK = "#3a2416"
BRASS = "#c8a048"
GREEN = "#2a4a3a"
OXBLOOD = "#6a1a1a"
CREAM = "#e8e0c8"
GAS = "#ffd890"

# ---------------------------------------------------------------- the plan
T, P = 1.2, 0.6
X0, X1, Z0, Z1 = -70.0, 50.0, -60.0, 24.0
IX0, IX1, IZ0, IZ1 = X0 + T, X1 - T, Z0 + T, Z1 - T
F1, C1, F2, C2, F3 = 1.6, 15.0, 15.6, 28.0, 28.6
PAVE = 0.4
STREET = (30.0, 74.0)
SQUARE = rect(-118.0, -74.0, -40.0, 100.0)
SQUARE_Y = 0.8
CELLAR = rect(-50.0, -24.0, -50.0, -32.0)
CELLAR_Y = -6.4
PUB = rect(10.0, 80.0, 80.0, 108.8)
PUB_F = 1.2
TOWER = rect(-24.0, -8.0, 14.0, Z1)
TOWER_TOP = 58.0
SHOP_DOOR = (-20.0, -12.0)
# the shop's cuckoo clocks (x, y, z, facing): the twist's clocks
CLOCKS = [(IX0 + PAINT, F1 + 8.0, -12.0, "x+"), (-40.0, F1 + 9.0, -30.0 + P / 2.0 + PAINT, "z+"),
          (IX1 - PAINT, F1 + 8.0, 4.0, "x-"), (-46.0, F1 + 9.0, IZ0 + PAINT, "z+"),
          (IX0 + PAINT, F2 + 8.0, 6.0, "x+"), (0.0, F2 + 8.0, -10.0 + P / 2.0 + PAINT, "z+"),
          (30.0, F2 + 8.0, IZ0 + PAINT, "z+"), (PUB[1] - T - PAINT, PUB_F + 8.0, 94.0, "x-")]
STAIRS = [("z", -28.0, 12.0, IX1 - PAINT - 6.0, IX1 - PAINT, F1, F2),
          ("z", -56.0, -20.0, IX0 + PAINT, IX0 + PAINT + 6.0, F2, F3),
          ("x", -26.0, -44.0, -38.0, -32.3, F1, CELLAR_Y)]


def clock_case(h: float = 9.0, face: str = CREAM, wood: str = WOOD) -> List[cat.Part]:
    """A grandfather clock (facing +z): a hood, a face, a trunk, a door."""
    return [B(0.0, 0.0, 0.0, 2.6, 0.8, 1.8, wood), B(0.0, 0.8, 0.0, 2.0, h - 3.6, 1.4, wood),
            B(0.0, h - 2.8, 0.0, 2.6, 2.4, 1.8, wood), B(0.0, h - 0.4, 0.0, 2.8, 0.4, 2.0, wood),
            C(0.0, h - 2.4, 0.95, 1.8, 1.8, 0.1, face), B(0.0, 1.8, 0.75, 1.2, h - 6.0, 0.06, "#c8a048")]


def cuckoo_clock() -> List[cat.Part]:
    """A cuckoo clock (facing +z) to hang on a wall: a little house with a
    pitched roof, the bird's door, a face; pine-cone weights below."""
    return [B(0.0, 0.0, 0.0, 2.8, 3.0, 1.2, WOOD), B(-0.8, 3.0, 0.0, 1.8, 0.5, 1.4, WOOD_DARK),
            B(0.8, 3.0, 0.0, 1.8, 0.5, 1.4, WOOD_DARK), B(0.0, 3.3, 0.0, 1.0, 0.5, 1.4, WOOD_DARK),
            C(0.0, 0.8, 0.62, 1.6, 1.6, 0.06, CREAM), B(0.0, 2.3, 0.62, 0.8, 0.6, 0.06, WOOD_DARK),
            B(-0.5, -2.6, 0.2, 0.3, 2.6, 0.3, BRASS), B(0.5, -2.0, 0.2, 0.3, 2.0, 0.3, BRASS)]


def case_display(w: float, h: float = 3.2) -> List[cat.Part]:
    """A shop's glass counter case: a mahogany base, glass on top."""
    return [B(0.0, 0.0, 0.0, w, h, 2.6, OXBLOOD), B(0.0, h, 0.0, w, 0.1, 2.6, "#cfe8ff", m="glass", a=0.4),
            B(0.0, h + 0.1, 1.2, w, 1.8, 0.1, "#cfe8ff", m="glass", a=0.35), B(0.0, h + 1.9, 0.0, w, 0.15, 2.6, BRASS, m="metal")]


def lamp_post(h: float = 11.0) -> List[cat.Part]:
    return [C(0.0, 0.0, 0.0, 1.2, 1.0, 1.2, SOOT), C(0.0, 1.0, 0.0, 0.5, h - 1.0, 0.5, SOOT),
            B(0.0, h, 0.0, 1.6, 0.3, 1.6, SOOT), B(0.0, h + 0.3, 0.0, 1.2, 1.6, 1.2, GAS, m="neon"),
            K(0.0, h + 1.9, 0.0, 1.8, 1.0, 1.8, SOOT)]


# ================================================================ the ground
def _ground(b: ArenaArea, rng: random.Random) -> None:
    """Cobbles; the street and its pavements; the garden square up its
    steps; the yard; the cellar dug under the workshop; terraces round the
    edge, their windows lit, chimneys smoking."""
    ground(b, GROUND, soil="#3a3430", material="", holes=[CELLAR])
    b.box([0.0, 0.03, (STREET[0] + STREET[1]) / 2.0], [2 * HALF[0], 0.06, STREET[1] - STREET[0]], "#3a3a40",
          collide=False, decal="bricks")
    slab(b, rect(-HALF[0], HALF[0], Z1, STREET[0]), PAVE, PAVE, STONE)
    slab(b, rect(-HALF[0], HALF[0], STREET[1], STREET[1] + 6.0), PAVE, PAVE, STONE)
    slab(b, SQUARE, SQUARE_Y, SQUARE_Y, "#5a6a4a")
    slab(b, CELLAR, CELLAR_Y, 2.0, "#4a4038")
    cx0, cx1, cz0, cz1 = CELLAR
    for a, c, d0, d1 in ((cx0, cx1, cz0, cz0 + 0.3), (cx0, cx1, cz1 - 0.3, cz1), (cx0, cx0 + 0.3, cz0 + 0.3, cz1 - 0.3),
                         (cx1 - 0.3, cx1, cz0 + 0.3, cz1 - 0.3)):
        slab(b, rect(a, c, d0, d1), -5.8, 0.6, "#3a3430")
    # the edge: terraced houses as thick as the margin, lit windows, chimneys
    hx, hz, m = HALF[0], HALF[1], b.margin
    for sx in (-1.0, 1.0):
        b.box([sx * (hx + m / 2.0), 22.0, 0.0], [m, 44.0, 2 * hz + 2 * m], BRICK)
    b.box([0.0, 22.0, -hz - m / 2.0], [2 * hx, 44.0, m], BRICK)
    b.box([0.0, 22.0, hz + m / 2.0], [2 * hx, 44.0, m], SOOT)
    for k in range(18):
        x = -hx + 6.0 + k * 13.0
        for y in (10.0, 20.0, 30.0):
            lit = rng.random() < 0.45
            for z, facing in ((-hz, "z+"), (hz, "z-")):
                flat(b, x, y, z, 4.0, 5.0, "#ffd890" if lit and (k + int(y)) % 3 else "#2a2a3a", "", facing,
                     depth=0.1, collide=False)
    for k in range(16):
        z = -hz + 8.0 + k * 13.5
        for y in (12.0, 24.0):
            for x, facing in ((-hx, "x+"), (hx, "x-")):
                if z > 24.0 and z < 80.0 and y < 14.0:
                    continue
                flat(b, x, y, z, 4.0, 5.0, "#ffd890" if rng.random() < 0.4 else "#2a2a3a", "", facing,
                     depth=0.1, collide=False)
    for k in range(10):
        x = -hx + 10.0 + k * 24.0
        for z in (-hz - 6.0, hz + 6.0):
            b.box([x, 47.0, z], [4.0, 6.0, 3.0], BRICK)
            for j in range(3):
                b.cyl([x - 1.2 + j * 1.2, 50.6, z], [0.8, 1.2, 0.8], "#a85a3a")
    skirt_ring(b, "#3a3a40")


# ================================================================ the shop
def _shell(b: ArenaArea) -> None:
    """The shop's walls (bay windows on the street, the door, the tower
    over it), the floors, the roof, the stairs."""
    f1w, f2w = (F1 + 3.0, F1 + 11.0), (F2 + 2.4, F2 + 9.0)
    south_d = [(SHOP_DOOR[0], SHOP_DOOR[1], 0.0, F1 + 10.0), (30.0, 36.0, 0.0, F1 + 10.0)]
    south_w = [(-62.0, -30.0, f1w[0], f1w[1]), (-6.0, 24.0, f1w[0], f1w[1]), (40.0, 46.0, f1w[0], f1w[1]),
               (-62.0, -48.0, f2w[0], f2w[1]), (-42.0, -28.0, f2w[0], f2w[1]), (-4.0, 10.0, f2w[0], f2w[1]),
               (24.0, 40.0, f2w[0], f2w[1]), (-56.0, -50.0, F3 + 2.0, F3 + 6.0), (30.0, 36.0, F3 + 2.0, F3 + 6.0)]
    north_d = [(20.0, 26.0, 0.0, F1 + 9.0), (-40.0, -34.0, 0.0, F1 + 9.0)]
    north_w = [(-62.0, -54.0, f1w[0], f1w[1]), (0.0, 12.0, f1w[0], f1w[1]), (36.0, 44.0, f1w[0], f1w[1]),
               (-60.0, -50.0, f2w[0], f2w[1]), (-30.0, -18.0, f2w[0], f2w[1]), (20.0, 32.0, f2w[0], f2w[1]),
               (-20.0, -10.0, F3 + 2.0, F3 + 6.0), (20.0, 28.0, F3 + 2.0, F3 + 6.0)]
    west_w = [(-50.0, -40.0, f1w[0], f1w[1]), (0.0, 12.0, f1w[0], f1w[1]), (-24.0, -14.0, f2w[0], f2w[1]),
              (4.0, 14.0, f2w[0], f2w[1])]
    west_d = [(-20.0, -14.0, 0.0, F1 + 9.0)]
    east_w = [(-50.0, -40.0, f1w[0], f1w[1]), (-10.0, 0.0, f1w[0], f1w[1]), (-24.0, -14.0, f2w[0], f2w[1]),
              (4.0, 14.0, f2w[0], f2w[1])]
    top = F3 + 8.0
    wall_with(b, "x", Z1 - T / 2.0, T, IX0, IX1, 0.0, top, BRICK, south_d, south_w, frame=CREAM, out=1)
    wall_with(b, "x", Z0 + T / 2.0, T, IX0, IX1, 0.0, top, BRICK, north_d, north_w, frame=CREAM, out=-1)
    wall_with(b, "z", X0 + T / 2.0, T, Z0, Z1, 0.0, top, BRICK, west_d, west_w, frame=CREAM, out=-1)
    wall_with(b, "z", X1 - T / 2.0, T, Z0, Z1, 0.0, top, BRICK, (), east_w, frame=CREAM, out=1)
    # the shopfront: a green fascia with the name, gilt letters; doorsteps
    b.box([-21.0, F1 + 12.4, Z1 + 0.35], [92.0, 2.6, 0.7], GREEN)
    letters(b, -21.0, F1 + 12.4, Z1 + 0.7, "TOCK & SONS  CURIOSITIES", 1.8, GREEN, BRASS)
    for a, c in (SHOP_DOOR, (30.0, 36.0)):
        slab(b, rect(a - 1.0, c + 1.0, Z1, Z1 + 3.0), PAVE + 0.6, 0.6, STONE)
    slab(b, rect(-41.0, -33.0, Z0 - 3.0, Z0), 0.8, 0.8, STONE)
    slab(b, rect(19.0, 27.0, Z0 - 3.0, Z0), 0.8, 0.8, STONE)
    slab(b, rect(X0 - 3.0, X0, -21.0, -13.0), 0.8, 0.8, STONE)
    # floors: the ground floor (the cellar's stair well), the first, the attic
    inner = rect(IX0, IX1, IZ0, IZ1)
    plate(b, carve(inner, [rect(-44.0, -26.0, -38.0, -32.0)]), F1, F1, "#5a4030")
    plate(b, carve(inner, [rect(IX1 - PAINT - 6.0, IX1, -28.0, 12.0)]), F2, F2 - C1, "#6a4a34")
    plate(b, carve(inner, [rect(IX0, IX0 + PAINT + 6.0, -56.0, -20.0)]), F3, F3 - C2, "#5a4a3a")
    # the roof in steps, chimneys, the tower with its great clock
    stepped_roof(b, rect(X0 - 1.0, X1 + 1.0, Z0 - 1.0, Z1 + 1.0), top, "#3a3a44", tiers_n=6, rise=2.4, inset=0.0)
    for x, z in ((-60.0, -50.0), (40.0, -50.0), (-60.0, 14.0)):
        b.box([x, top + 9.2, z], [4.0, 18.0, 3.0], BRICK)
        for j in range(2):
            b.cyl([x - 0.8 + j * 1.6, top + 18.6, z], [0.9, 1.2, 0.9], "#a85a3a")
    x0, x1, z0, z1 = TOWER
    b.box([(x0 + x1) / 2.0, (top + 0.2 + TOWER_TOP) / 2.0, (z0 + z1) / 2.0], [x1 - x0, TOWER_TOP - top - 0.2, z1 - z0],
          BRICK)
    b.box([(x0 + x1) / 2.0, TOWER_TOP + 0.6, (z0 + z1) / 2.0], [x1 - x0 + 1.6, 1.2, z1 - z0 + 1.6], STONE)
    b.add("cone", [(x0 + x1) / 2.0, TOWER_TOP + 6.2, (z0 + z1) / 2.0], [12.0, 10.0, 8.0], GREEN)
    b.cyl([(x0 + x1) / 2.0, 46.0, z1 + 0.15], [12.0, 0.3, 12.0], CREAM, r=[math.pi / 2.0, 0.0, 0.0])
    b.add("torus", [(x0 + x1) / 2.0, 46.0, z1 + 0.3], [13.0, 1.2, 13.0], BRASS, r=[math.pi / 2.0, 0.0, 0.0],
          collide=False, material="metal")
    for k in range(12):
        a = k * math.tau / 12.0
        b.box([(x0 + x1) / 2.0 + math.sin(a) * 4.8, 46.0 + math.cos(a) * 4.8, z1 + 0.25], [0.5, 0.9, 0.5], SOOT,
              collide=False)
    # the stairs: up from the shop floor, up to the attic, down to the cellar
    for s in STAIRS:
        axis, near, far, lo, hi, y0, y1 = s
        flight(b, axis, near, far, lo, hi, y0, y1, WOOD_DARK, fill=min(y0, y1) if y1 > y0 else CELLAR_Y, rise=1.6)
    rail(b, "z", IX1 - PAINT - 6.3, -28.0, 12.0, F2, BRASS, h=3.0, t=0.4)
    rail(b, "z", IX0 + PAINT + 6.3, -56.0, -20.0, F3, BRASS, h=3.0, t=0.4)
    rail(b, "x", -38.25, -44.4, -26.0, F1, BRASS, h=3.0, t=0.4)
    rail(b, "x", -31.75, -44.4, -26.0, F1, BRASS, h=3.0, t=0.4)
    rail(b, "z", -44.25, -38.0, -32.0, F1, BRASS, h=3.0, t=0.4)


# ================================================================ inside walls
def _inside(b: ArenaArea) -> None:
    """The partitions on both floors, wood-panelled; floorboards; the
    cuckoo clocks on their walls."""
    panel = "#6a4a30"
    wall_with(b, "x", -30.0, P, IX0, IX1, F1, C1, panel, [(-30.0, -24.0, F1, F1 + 9.0), (20.0, 28.0, F1, F1 + 9.0)],
              (), frame=BRASS)
    wall_with(b, "z", 10.0, P, -29.7, IZ1, F1, C1, panel, [(-10.0, 6.0, F1, F1 + 11.0)], (), frame=BRASS)
    wall_with(b, "z", -20.0, P, IZ0, -30.3, F1, C1, panel, [(-50.0, -44.0, F1, F1 + 9.0)], (), frame=BRASS)
    wall_with(b, "x", -10.0, P, IX0, 41.6, F2, C2, "#3a5a4a", [(-50.0, -44.0, F2, F2 + 9.0), (0.0, 6.0, F2, F2 + 9.0),
                                                              (30.0, 36.0, F2, F2 + 9.0)], (), frame=BRASS)
    for x in (-20.0, 20.0):
        wall_with(b, "z", x, P, -9.7, IZ1, F2, C2, "#3a5a4a", [(0.0, 6.0, F2, F2 + 9.0)], (), frame=BRASS)
    wall_with(b, "z", -10.0, P, IZ0, -10.3, F2, C2, "#3a5a4a", [(-30.0, -24.0, F2, F2 + 9.0)], (), frame=BRASS)
    rail(b, "z", 41.85, -28.0, 12.0, F2 + 0.04, BRASS, h=3.0, t=0.4)
    wells = {F1: [rect(-44.0, -26.0, -38.0, -32.0)], F2: [rect(IX1 - PAINT - 6.0, IX1, -28.0, 12.0)],
             F3: [rect(IX0, IX0 + PAINT + 6.0, -56.0, -20.0)]}
    for y, col in ((F1, "#6a4a34"), (F2, "#7a5a3a"), (F3, "#6a5a48")):
        for a, c in ((IX0, -20.0), (-20.0, 10.0), (10.0, IX1)):
            for piece in carve(rect(a, c, IZ0, IZ1), [rect(w[0] - 0.05, w[1] + 0.05, w[2] - 0.05, w[3] + 0.05)
                                                      for w in wells[y]]):
                covering(b, piece, y, col, "planks")
    for x, y, z, facing in CLOCKS:
        q = {"z+": 0, "x+": 1, "z-": 2, "x-": 3}[facing]
        stamp(b, cuckoo_clock(), x + {"x+": 0.6, "x-": -0.6}.get(facing, 0.0), z + {"z+": 0.6, "z-": -0.6}.get(facing, 0.0),
              y, q)


# ================================================================ the shop
def _shop_floor(b: ArenaArea) -> None:
    """The shop floor: the counter and the till, glass cases of curios,
    grandfather clocks along the back wall, shelves of oddities; the
    showroom: clocks in ranks, the orrery, music boxes."""
    y = F1
    stamp(b, case_display(16.0), -52.0, -14.0, y)
    stamp(b, case_display(8.0), -63.0, -4.0, y, 1)
    for x, z in ((-46.0, 8.0), (-30.0, 8.0), (-2.0, -6.0)):
        stamp(b, case_display(10.0), x, z, y)
    for x in (-64.0, -58.0, -52.0, -14.0, -8.0):
        stamp(b, clock_case(9.0 + (x % 3)), x, -29.7 + PAINT + 1.0, y)
    stamp(b, fx.shelf_unit(10.0, 3, d=2.4, colour=WOOD_DARK, metal=False), -40.0, -29.7 + 1.3, y, 0)
    stamp(b, fx.shelf_unit(10.0, 3, d=2.4, colour=WOOD_DARK, metal=False), 2.0, -29.7 + 1.3, y, 0)
    for k, (x, z, key, yy) in enumerate((
            (-56.0, -14.0, "cash_register", y + 3.3), (-48.0, -14.0, "carriage_clock", y + 3.3),
            (-46.0, 8.0, "music_box", y + 3.3), (-30.0, 8.0, "ship_bottle", y + 3.3),
            (-2.0, -6.0, "mantel_clock", y + 3.3), (-63.0, -4.0, "crystal_ball", y + 3.3),
            (-42.0, -29.7 + 1.3, "hourglass", y + fx.shelf_tops(3)[1]), (-37.0, -29.7 + 1.3, "inkwell", y + fx.shelf_tops(3)[1]),
            (0.0, -29.7 + 1.3, "teapot", y + fx.shelf_tops(3)[1]), (5.0, -29.7 + 1.3, "statuette", y + fx.shelf_tops(3)[2]),
            (-66.0, 16.0, "armour", y), (-58.0, 18.0, "globe", y), (-36.0, 18.0, "birdcage", y),
            (-22.0, -6.0, "grandfather_clock", y), (-60.0, 2.0, "umbrella_stand", y), (4.0, 16.0, "marble_bust", y),
            (-8.0, 12.0, "phrenology_head", y), (-26.0, -20.0, "treasure_chest", y), (-50.0, -24.0, "gramophone", y),
            (-4.0, 20.0, "hat_stand", y))):
        place(b, key, x, z, yy)
    # the showroom
    for z in (-24.0, -10.0, 4.0):
        for x in (16.0, 22.0, 28.0, 34.0):
            if (x, z) in ((28.0, -10.0), (34.0, 4.0)):
                continue
            stamp(b, clock_case(10.0, wood=("#5a3a24", "#7a4a2a", "#3a2416")[int(x) % 3]), x, z, y, 2 if z < 0 else 0)
    stamp(b, fx.table(8.0, 4.0, top=WOOD, legs=WOOD_DARK), 30.0, 16.0, y)
    stamp(b, [C(0.0, 0.0, 0.0, 1.4, 0.3, 1.4, BRASS, m="metal"), C(0.0, 0.3, 0.0, 0.3, 2.0, 0.3, BRASS, m="metal")],
          30.0, 16.0, y + 3.0)
    for x, z, key, yy in ((26.0, 16.0, "music_box", y + 3.0), (34.0, 16.0, "carriage_clock", y + 3.0),
                          (14.0, 20.0, "rocking_horse", y), (40.0, -4.0, "mantel_clock", y), (18.0, 10.0, "footstool", y),
                          (40.0, 18.0, "telescope", y)):
        place(b, key, x, z, yy)


def _back(b: ArenaArea) -> None:
    """The workshop (benches of clock parts, a lathe, the cellar stair),
    the stockroom (crates, shelves, the back door), the cellar vault."""
    y = F1
    for x in (-64.0, -54.0):
        stamp(b, fx.table(8.0, 3.6, top=WOOD, legs=WOOD_DARK), x, IZ0 + 2.2, y)
    stamp(b, fx.table(10.0, 3.6, top=WOOD, legs=WOOD_DARK), -30.0, -50.0, y, 1)
    stamp(b, [B(0.0, 0.0, 0.0, 6.0, 3.0, 2.4, "#3a3a40", m="metal"), C(-2.0, 3.0, 0.0, 1.2, 1.2, 1.2, "#5a5a62", m="metal"),
              B(1.0, 3.0, 0.0, 2.6, 0.6, 0.8, "#5a5a62", m="metal")], -62.0, -40.0, y, 1)
    for x, z, key, yy in ((-64.0, IZ0 + 2.2, "mantel_clock", y + 3.0), (-54.0, IZ0 + 2.2, "inkwell", y + 3.0),
                          (-30.0, -52.0, "carriage_clock", y + 3.0), (-30.0, -47.0, "typewriter", y + 3.0),
                          (-48.0, -36.0, "toolbox", y), (-26.0, -56.0, "lantern", y), (-60.0, -32.0, "fuel_can", y)):
        place(b, key, x, z, yy)
    # the stockroom
    for x in (0.0, 14.0, 34.0):
        stamp(b, fx.shelf_unit(10.0, 3, d=2.4, colour="#8a7a60", metal=False), x, IZ0 + 1.25, y, 0)
    for x, z, key in ((-14.0, -52.0, "box_pallet"), (-12.0, -40.0, "wine_crate"), (6.0, -40.0, "treasure_chest"),
                      (40.0, -40.0, "box_pallet"), (24.0, -46.0, "school_trunk"), (-4.0, -34.0, "hatbox")):
        place(b, key, x, z, y)
    for x in (2.0, 16.0):
        place(b, "mantel_clock", x, IZ0 + 1.25, y + fx.shelf_tops(3)[1])
    # the cellar's oddities
    cy = CELLAR_Y
    for x, z, key in ((-48.0, -48.0, "mummy_case"), (-42.0, -48.0, "diving_helmet"), (-34.0, -48.0, "treasure_chest"),
                      (-28.0, -46.0, "amphora"), (-48.0, -40.0, "candelabra"), (-28.0, -38.0, "canopic_jar")):
        place(b, key, x, z, cy)
    b.box([-38.0, cy + 1.0, -44.0], [8.0, 2.0, 3.0], "#2a1e16")
    b.box([-38.0, cy + 2.2, -44.0], [8.4, 0.4, 3.4], "#3a2a1e")


def _upstairs(b: ArenaArea) -> None:
    """The Tocks' rooms: the parlour (the fire, the piano), the study (the
    desk, the telescope at the bay window), the bedroom; the clock gallery
    and the kitchen behind; the attic under the roof."""
    y = F2
    stamp(b, fx.fireplace(8.0, 7.0), IX0 + 1.2, -4.0, y, 1)
    stamp(b, fx.sofa(OXBLOOD, 9.0, 3.6), -44.0, 18.0, y, 2)
    stamp(b, [B(0.0, 0.0, 0.0, 6.0, 3.4, 3.0, "#1a1410"), B(0.0, 3.4, -0.6, 6.0, 2.4, 1.8, "#1a1410"),
              B(0.0, 3.0, 1.0, 5.4, 0.2, 1.0, "#f4f0e8")], -30.0, -6.0, y, 0)
    for x, z, key in ((-56.0, 6.0, "armchair"), (-56.0, -4.0, "rocking_chair"), (-48.0, 8.0, "side_table"),
                      (-36.0, 10.0, "floor_lamp"), (-24.0, 18.0, "birdcage"), (-62.0, 18.0, "grandfather_clock"),
                      (-40.0, 0.0, "footstool"), (-26.0, 0.0, "gramophone")):
        place(b, key, x, z, y)
    place(b, "teapot", -48.0, 8.0, y + 2.6)
    # the study
    stamp(b, fx.table(9.0, 4.6, top=WOOD, legs=WOOD_DARK), 0.0, 2.0, y)
    for x in (-14.0, 14.0):
        stamp(b, fx.bookcase(8.0, 9.0, 2.0, colour=WOOD_DARK, seed=int(x) + 40), x, -9.4 + 1.0, y, 0)
    for x, z, key, yy in ((-2.0, 2.0, "inkwell", y + 3.0), (2.0, 2.0, "typewriter", y + 3.0), (4.0, 20.0, "telescope", y),
                          (-12.0, 16.0, "globe", y), (12.0, 16.0, "ship_bottle", y), (-6.0, 10.0, "dining_chair", y),
                          (16.0, 6.0, "book_stack", y)):
        place(b, key, x, z, yy)
    # the bedroom
    stamp(b, fx.bed("#5a2a3a", 8.0, 11.0, sheet="#f4f0e8", frame=WOOD_DARK), 30.0, 16.0, y, 2)
    stamp(b, fx.wardrobe(WOOD, 6.0, 9.0, 2.4), 24.0, -8.4 + 1.2, y, 0)
    for x, z, key in ((36.0, 4.0, "hatbox"), (24.0, 6.0, "rocking_chair"), (38.0, -6.0, "umbrella_stand")):
        place(b, key, x, z, y)
    # the clock gallery: clock faces on the walls, plinths of clocks
    for k in range(6):
        flat(b, -60.0 + k * 9.0, y + 7.0, IZ0 + 0.0, 3.0, 3.0, "#d8c8a0", "clockface", "z+", depth=0.15)
    for x in (-52.0, -40.0, -28.0):
        stamp(b, fx.plinth(3.0, 3.0, WOOD), x, -34.0, y)
    for x, key in ((-52.0, "carriage_clock"), (-40.0, "mantel_clock"), (-28.0, "music_box")):
        place(b, key, x, -34.0, y + 3.2)
    for x, z, key in ((-56.0, -20.0, "grandfather_clock"), (-20.0, -50.0, "grandfather_clock"), (-30.0, -20.0, "hourglass")):
        place(b, key, x, z, y)
    # the kitchen
    stamp(b, fx.stove(6.0, 3.6), 10.0, IZ0 + 1.8, y)
    stamp(b, fx.counter(12.0, 3.6, body=CREAM, top=WOOD, doors=GREEN), 22.0, IZ0 + 1.8, y)
    stamp(b, fx.table(12.0, 5.0, top=WOOD, legs=WOOD_DARK), 20.0, -30.0, y)
    stamp(b, fx.shelf_unit(8.0, 3, d=2.0, colour=WOOD, metal=False), 44.0, -40.0, y, 3)
    for x, z, key, yy in ((16.0, -30.0, "teapot", y + 3.0), (22.0, -30.0, "pie", y + 3.0), (26.0, -30.0, "cookie_jar", y + 3.0),
                          (2.0, -50.0, "pedal_bin", y), (40.0, -22.0, "flour_sack", y), (12.0, -20.0, "milk_churn", y)):
        place(b, key, x, z, yy)
    # the attic
    ya = F3
    for x, z, key in ((-56.0, 10.0, "school_trunk"), (-40.0, -10.0, "rocking_horse"), (-20.0, 4.0, "hat_stand"),
                      (0.0, -30.0, "treasure_chest"), (20.0, 10.0, "teddy_bear"), (36.0, -20.0, "birdcage"),
                      (-50.0, -44.0, "hatbox"), (28.0, -50.0, "school_trunk"), (-10.0, 14.0, "jack_in_box"),
                      (10.0, -44.0, "toy_soldier"), (40.0, 6.0, "gramophone")):
        place(b, key, x, z, ya)
    b.box([-16.0, ya + 3.7, IZ1 - 0.2], [10.0, 7.4, 0.3], "#d8c8a0")


# ================================================================ outside
def _street(b: ArenaArea, rng: random.Random) -> None:
    """The street: gas lamps, the hansom cab and its horse, a pillar box, a
    cabman's shelter, a chestnut seller's brazier."""
    for x in range(-110, 120, 22):
        stamp(b, lamp_post(), float(x), STREET[0] - 3.0, PAVE)
        stamp(b, lamp_post(), float(x) + 11.0, STREET[1] + 3.0, PAVE)
    cx, cz = -44.0, 54.0
    stamp(b, [B(0.0, 1.6, 0.0, 4.4, 4.0, 5.0, "#1a1a1a"), B(0.0, 5.6, -0.4, 4.6, 0.6, 5.6, "#1a1a1a"),
              B(0.0, 2.4, 2.5, 3.6, 1.6, 0.1, "#9ad0f0", m="glass", a=0.5),
              M("disc", -2.6, 0.0, -0.5, 3.4, 3.4, 0.4, "#5a2a1a", turn=1), M("disc", 2.6, 0.0, -0.5, 3.4, 3.4, 0.4, "#5a2a1a", turn=1),
              B(-1.2, 1.4, 5.0, 0.3, 0.3, 6.0, "#3a2a1a"), B(1.2, 1.4, 5.0, 0.3, 0.3, 6.0, "#3a2a1a"),
              B(0.0, 7.0, -2.0, 1.6, 0.6, 1.4, "#1a1a1a")], cx, cz, 0.0, 1)
    stamp(b, [B(0.0, 2.6, 0.0, 2.0, 2.4, 5.0, "#4a3a2a"), B(0.0, 4.0, 3.0, 1.2, 1.6, 1.6, "#4a3a2a"),
              B(-0.6, 0.0, -1.8, 0.5, 2.6, 0.5, "#3a2a1a"), B(0.6, 0.0, -1.8, 0.5, 2.6, 0.5, "#3a2a1a"),
              B(-0.6, 0.0, 1.8, 0.5, 2.6, 0.5, "#3a2a1a"), B(0.6, 0.0, 1.8, 0.5, 2.6, 0.5, "#3a2a1a")], cx + 10.0, cz, 0.0, 1)
    b.cyl([10.0, PAVE + 2.4, STREET[0] - 3.0], [1.6, 4.8, 1.6], "#c8241e")
    b.sphere([10.0, PAVE + 4.8, STREET[0] - 3.0], [1.7, 1.0, 1.7], "#c8241e")
    stamp(b, [B(0.0, 0.0, 0.0, 10.0, 6.4, 6.0, GREEN), B(0.0, 6.4, 0.0, 11.0, 0.8, 7.0, SOOT),
              B(0.0, 2.6, 3.01, 6.0, 2.0, 0.1, "#ffd890", m="neon")], 64.0, 52.0, 0.0)
    stamp(b, [B(0.0, 0.0, 0.0, 4.0, 2.6, 2.4, "#3a2a1a"), C(0.0, 2.6, 0.0, 1.8, 0.8, 1.8, "#1a1a1a"),
              M("disc", -1.6, 0.0, 0.0, 1.6, 1.6, 0.3, "#3a2a1a", turn=1)], 30.0, STREET[0] + 4.0, 0.0)
    for x, z, key in ((-80.0, 34.0, "lantern"), (90.0, 70.0, "milk_churn"), (-10.0, 70.0, "umbrella_stand"),
                      (44.0, 36.0, "flour_sack"), (-60.0, 70.0, "wine_barrel"), (100.0, 34.0, "pedal_bin")):
        place(b, key, x, z, 0.0)


def _pub(b: ArenaArea) -> None:
    """The Crooked Spoon over the street: the bar, the barrels, settles, a
    fire, a dartboard, a cuckoo clock (of course)."""
    x0, x1, z0, z1 = PUB
    f, c = PUB_F, 14.0
    wall_with(b, "x", z0 + T / 2.0, T, x0, x1, 0.0, c, "#5a2a1a", [(40.0, 46.0, 0.0, f + 9.0)],
              [(16.0, 34.0, f + 3.0, f + 9.0), (52.0, 72.0, f + 3.0, f + 9.0)], frame=CREAM, out=-1)
    wall_with(b, "x", z1 - T / 2.0, T, x0, x1, 0.0, c, "#5a2a1a", (), (), frame=CREAM, out=1)
    for x, out in ((x0 + T / 2.0, -1), (x1 - T / 2.0, 1)):
        wall_with(b, "z", x, T, z0 + T, z1 - T, 0.0, c, "#5a2a1a", (), (), frame=CREAM, out=out)
    inner = rect(x0 + T, x1 - T, z0 + T, z1 - T)
    slab(b, inner, f, f, "#3a2a1e")
    covering(b, inner, f, "#5a3a24", "planks")
    slab(b, rect(x0, x1, z0, z1), c + 1.0, 1.0, SOOT)
    slab(b, rect(40.0, 46.0, z0 - 2.0, z0), PAVE + 0.6, 0.6, STONE)
    b.box([43.0, f + 12.0, z0 - 0.4], [22.0, 2.4, 0.6], "#1a1a1a")
    letters(b, 43.0, f + 12.0, z0 - 0.7, "THE CROOKED SPOON", 1.6, "#1a1a1a", BRASS, facing="z-")
    stamp(b, fx.counter(30.0, 3.0, body=WOOD, top=BRASS, doors=OXBLOOD), 45.0, z1 - T - 6.0, f, 2)
    stamp(b, fx.shelf_unit(26.0, 2, d=2.0, colour=WOOD_DARK, metal=False), 45.0, z1 - T - 1.0, f, 2)
    stamp(b, fx.fireplace(8.0, 7.0), x0 + T + 1.2, 94.0, f, 1)
    for x, z in ((26.0, 90.0), (60.0, 90.0)):
        stamp(b, fx.table(6.0, 4.0, top=WOOD, legs=WOOD_DARK), x, z, f)
    b.cyl([x1 - T - 0.2, f + 7.0, 86.0], [2.4, 0.3, 2.4], "#2a5a2a", r=[0.0, 0.0, math.pi / 2.0])
    for x, z, key, yy in ((26.0, 90.0, "goblet", f + 3.0), (60.0, 90.0, "wine_bottle", f + 3.0),
                          (36.0, 100.8, "wine_bottle", f + 3.2), (52.0, 100.8, "goblet", f + 3.2),
                          (16.0, 84.0, "wine_barrel", f), (74.0, 102.0, "wine_barrel", f), (70.0, 86.0, "bar_stool", f),
                          (34.0, 96.0, "bar_stool", f), (20.0, 104.0, "log_basket", f), (64.0, 96.0, "bar_stool", f)):
        place(b, key, x, z, yy)


def _square(b: ArenaArea, rng: random.Random) -> None:
    """The garden square: railings, plane trees, benches, a drinking
    fountain, old Mr Tock in bronze on his plinth."""
    x0, x1, z0, z1 = SQUARE
    y = SQUARE_Y
    for a, c, z in ((x0, -100.0, z1 - 0.3), (-92.0, x1, z1 - 0.3), (x0, x1, z0 + 0.3)):
        b.box([(a + c) / 2.0, y + 1.6, z], [c - a, 3.2, 0.3], SOOT, material="metal")
    for a, c in ((z0, 20.0), (34.0, z1)):
        b.box([x1 - 0.3, y + 1.6, (a + c) / 2.0], [0.3, 3.2, c - a], SOOT, material="metal")
    for k in range(6):
        tx, tz = x0 + 8.0 + (k % 2) * 28.0, z0 + 14.0 + (k // 2) * 44.0
        b.cyl([tx, y + 6.0, tz], [1.6, 12.0, 1.6], "#5a4a3a")
        b.sphere([tx, y + 14.0, tz], [10.0, 8.0, 10.0], "#3a5a3a")
        b.sphere([tx + 2.0, y + 17.0, tz - 1.0], [7.0, 6.0, 7.0], "#4a6a4a")
    stamp(b, [B(0.0, 0.0, 0.0, 5.0, 4.0, 5.0, STONE), B(0.0, 4.0, 0.0, 5.6, 0.6, 5.6, STONE),
              B(0.0, 4.6, 0.0, 2.2, 5.0, 1.6, "#5a6a5a", m="metal"), S(0.0, 9.6, 0.0, 1.6, 1.8, 1.6, "#5a6a5a", m="metal"),
              C(0.0, 11.2, 0.0, 1.8, 1.4, 1.8, "#4a5a4a", m="metal"), B(0.9, 7.0, 0.8, 0.4, 2.0, 0.4, "#5a6a5a", m="metal")],
          -96.0, 30.0, y)
    stamp(b, [C(0.0, 0.0, 0.0, 3.0, 3.0, 3.0, STONE), C(0.0, 3.0, 0.0, 3.6, 0.4, 3.6, STONE)], -96.0, -20.0, y)
    for z in (-6.0, 60.0, 84.0):
        stamp(b, fx.bench(7.0, wood="#2a4a3a", iron=SOOT), -80.0, z, y, 3)
    for x, z, key in ((-106.0, 48.0, "garden_gnome"), (-84.0, -30.0, "watering_can"), (-110.0, 90.0, "lantern"),
                      (-90.0, 70.0, "birdbath"), (-112.0, -10.0, "flower_pot"), (-100.0, 8.0, "umbrella_stand")):
        place(b, key, x, z, y)


def _yard(b: ArenaArea) -> None:
    """The stable yard behind the shop: the stable and the cab horse's
    stall, a well, the coal bunker, a handcart, washing on a line."""
    x0, x1, z0, z1 = -64.0, -32.0, -100.0, -74.0
    for a, c, z in ((x0, x1, z0 + 0.3),):
        b.box([(a + c) / 2.0, 5.0, z], [c - a, 10.0, 0.6], BRICK)
    for x in (x0 + 0.3, x1 - 0.3):
        b.box([x, 5.0, (z0 + z1) / 2.0], [0.6, 10.0, z1 - z0 - 1.2], BRICK)
    slab(b, rect(x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 1.0), 11.0, 1.0, SOOT)
    stamp(b, [C(0.0, 0.0, 0.0, 6.0, 2.4, 6.0, STONE), B(-2.4, 2.4, 0.0, 0.4, 5.0, 0.4, WOOD),
              B(2.4, 2.4, 0.0, 0.4, 5.0, 0.4, WOOD), B(0.0, 7.4, 0.0, 6.4, 0.6, 3.0, SOOT)], 0.0, -86.0, 0.0)
    b.box([30.0, 2.0, -100.0], [12.0, 4.0, 8.0], "#2a2a2a")
    for x in (12.0, 48.0):
        b.box([x, 5.0, -74.0], [0.4, 10.0, 0.4], WOOD)
    b.box([30.0, 9.6, -74.0], [36.0, 0.1, 0.1], CREAM)
    for k, x in enumerate((20.0, 30.0, 40.0)):
        b.box([x, 8.0, -74.0], [3.0, 3.2, 0.1], ("#e8e0d0", "#a8c8e0", "#e8c0c0")[k], collide=False)
    for x, z, key in ((-48.0, -90.0, "milk_churn"), (16.0, -90.0, "wine_barrel"), (40.0, -80.0, "wheelbarrow"),
                      (-20.0, -96.0, "box_pallet"), (24.0, -66.0, "pedal_bin"), (-70.0 + 6.0, -66.0, "lantern")):
        place(b, key, x, z, 0.0)


# ================================================================ more of it
def chandelier(drop: float = 3.0) -> List[cat.Part]:
    """A brass gasolier hung from the ceiling (drawn with the ceiling at 0)."""
    parts = [C(0.0, -drop, 0.0, 0.2, drop, 0.2, BRASS, m="metal", ghost=True),
             C(0.0, -drop - 0.4, 0.0, 3.6, 0.4, 3.6, BRASS, m="metal", ghost=True)]
    for k in range(5):
        a = k * math.tau / 5.0
        parts.append(S(math.cos(a) * 1.8, -drop - 0.2, math.sin(a) * 1.8, 0.8, 0.9, 0.8, GAS, m="neon", ghost=True))
    return parts


def _more(b: ArenaArea, rng: random.Random) -> None:
    """Every surface full: shelves of curios, gasoliers, rugs and pictures,
    a stuffed bear and a penny-farthing, the attic's junk and cobwebs, the
    street's other shops painted along the edge."""
    for x, z in ((-50.0, 4.0), (-26.0, 4.0), (30.0, 0.0)):
        stamp(b, chandelier(3.0), x, z, C1)
    for x, z in ((-44.0, 6.0), (0.0, 6.0), (30.0, 6.0), (-40.0, -34.0), (20.0, -34.0)):
        stamp(b, chandelier(2.6), x, z, C2)
    for x0, x1, z0, z1, y, dec in ((-50.0, -30.0, -4.0, 16.0, F1, "paisley"), (16.0, 44.0, 8.0, 20.0, F1, "paisley"),
                                   (-58.0, -34.0, -2.0, 14.0, F2, "paisley"), (-12.0, 12.0, -6.0, 12.0, F2, "paisley")):
        covering(b, rect(x0, x1, z0, z1), y + 0.04, "#8a2a2a", dec)
    for k, (x, y, z, facing) in enumerate(((IX0, F1 + 9.0, 4.0, "x+"), (IX0, F1 + 9.0, -25.0, "x+"),
                                           (IX1, F2 + 8.0, -20.0, "x-"), (-60.0, F2 + 8.0, IZ1, "z-"),
                                           (-30.0, F2 + 8.0, IZ1, "z-"), (IX0, F2 + 8.0, -30.0, "x+"))):
        flat(b, x, y, z, 4.0, 5.0, "#3a2a1a", "portrait", facing, depth=0.15)
    # shelves of curios along the walls of the shop and the gallery
    for x, z, q, y in ((IX0 + 1.3, 16.0, 1, F1), (9.7 - 1.3, 16.0, 3, F1), (9.7 - 1.3, -22.0, 3, F1),
                       (IX0 + 1.3, -30.0, 1, F2), (-10.3 - 1.3, -50.0, 3, F2)):
        stamp(b, fx.shelf_unit(8.0, 3, d=2.4, colour=WOOD_DARK, metal=False), x, z, y, q)
        keys = rng.sample(["teapot", "carriage_clock", "music_box", "ship_bottle", "hourglass", "inkwell",
                           "crystal_ball", "goblet", "canopic_jar", "statuette", "mantel_clock", "potion_bottle"], 3)
        for k, key in enumerate(keys):
            place(b, key, x, z - 2.0 + k * 2.0, y + fx.shelf_tops(3)[k + 1])
    # a stuffed bear by the door, a penny-farthing, a ship's wheel
    stamp(b, [B(0.0, 0.0, 0.0, 3.0, 0.6, 3.0, WOOD_DARK), B(0.0, 0.6, 0.0, 2.8, 5.0, 2.2, "#5a3a24"),
              B(0.0, 5.6, 0.2, 2.0, 2.0, 2.0, "#5a3a24"), B(0.0, 6.0, 1.2, 1.0, 0.8, 0.6, "#4a2a14"),
              B(-1.8, 3.6, 0.6, 1.0, 2.6, 1.0, "#5a3a24"), B(1.8, 3.6, 0.6, 1.0, 2.6, 1.0, "#5a3a24"),
              B(-0.6, 7.6, 0.2, 0.6, 0.6, 0.4, "#5a3a24"), B(0.6, 7.6, 0.2, 0.6, 0.6, 0.4, "#5a3a24")], -26.0, 18.0, F1, 2)
    stamp(b, [M("disc", 0.0, 0.0, -1.0, 6.0, 6.0, 0.3, SOOT, turn=1), M("disc", 0.0, 0.0, 2.6, 1.8, 1.8, 0.3, SOOT, turn=1),
              B(0.0, 5.6, 0.0, 0.3, 0.3, 3.6, SOOT), B(0.0, 6.0, -0.4, 1.4, 0.3, 0.8, "#3a2a1a")], 44.0, -16.0, F1)
    b.cyl([IX1 - 0.25, F1 + 8.0, -14.0], [5.0, 0.5, 5.0], WOOD, r=[0.0, 0.0, math.pi / 2.0])
    # the attic's junk and cobwebs
    for x, z, w, h, d in ((-60.0, -10.0, 4.0, 3.0, 3.0), (-30.0, 16.0, 6.0, 2.0, 4.0), (12.0, -50.0, 3.0, 4.0, 3.0),
                          (30.0, 14.0, 5.0, 2.4, 3.0), (44.0, -40.0, 3.0, 3.0, 3.0)):
        b.box([x, F3 + h / 2.0, z], [w, h, d], rng.choice(("#6a4a2a", "#8a7a60", "#4a3a2a")))
    for x, z, key in ((-44.0, 16.0, "armchair"), (-4.0, -20.0, "rocking_chair"), (24.0, -2.0, "floor_lamp"),
                      (-60.0, -30.0, "umbrella_stand"), (4.0, 18.0, "birdcage"), (34.0, 16.0, "globe"),
                      (-24.0, -50.0, "candelabra"), (16.0, -30.0, "owl_cage"), (-36.0, 4.0, "spinning_top")):
        place(b, key, x, z, F3)
    for x, z, facing in ((IX0, IZ0 + 3.0, "x+"), (IX1, IZ0 + 3.0, "x-"), (IX0, IZ1 - 3.0, "x+"), (IX1, IZ1 - 3.0, "x-")):
        flat(b, x, F3 + 5.4, z, 5.0, 4.0, "#d8d8d8", "cobweb", facing, depth=0.1, collide=False)
    # the attic's ceiling, its trusses (posts and beams), bare bulbs; the
    # cistern on its platform, tea chests stacked, furniture under sheets
    ceil = F3 + 7.4
    slab(b, rect(IX0, IX1, IZ0, IZ1), F3 + 8.0, 0.6, "#4a3a2e")
    for x in (-48.0, -28.0, -8.0, 12.0, 32.0):
        b.box([x, ceil - 0.6, (IZ0 + IZ1) / 2.0], [1.0, 1.2, IZ1 - IZ0 - 1.0], "#5a4030")
        for z in (-38.0, -8.0):
            b.box([x, F3 + (ceil - 1.2 - F3) / 2.0, z], [1.0, ceil - 1.2 - F3, 1.0], "#5a4030")
        b.cyl([x + 1.2, ceil - 0.6, -23.0], [0.12, 1.2, 0.12], SOOT, collide=False)
        b.sphere([x + 1.2, ceil - 1.5, -23.0], [0.6, 0.6, 0.6], GAS, collide=False, material="neon")
    slab(b, rect(37.0, 47.0, -15.0, -5.0), F3 + 1.2, 1.2, "#5a4030")
    b.cyl([42.0, F3 + 1.2 + 2.4, -10.0], [8.0, 4.8, 8.0], "#6a6a70", material="metal")
    b.cyl([42.0, F3 + 3.6, -10.0], [8.3, 0.4, 8.3], "#4a4a50", material="metal")
    for x, z, w, d, h in ((-22.0, -30.0, 5.0, 5.0, 3.0), (-17.0, -28.0, 4.0, 4.0, 2.4), (24.0, -38.0, 4.6, 4.0, 3.2)):
        b.box([x, F3 + h / 2.0, z], [w, h, d], "#8a6a40")
        b.box([x, F3 + h / 2.0, z + d / 2.0 + 0.02], [w * 0.6, 0.5, 0.06], "#c8b890", collide=False)
    sheet = "#dcd8cc"
    stamp(b, [B(0.0, 0.0, 0.0, 3.0, 6.0, 2.2, sheet), B(0.0, 0.0, 1.2, 3.4, 0.6, 0.2, sheet)], -36.0, -48.0, F3)
    stamp(b, [B(0.0, 0.0, 0.0, 6.0, 3.4, 3.0, sheet), B(0.0, 3.4, -0.6, 5.6, 1.6, 1.6, sheet)], 2.0, -50.0, F3, 0)
    stamp(b, [B(0.0, 0.0, 0.0, 3.6, 2.0, 3.4, sheet), B(0.0, 2.0, -1.2, 3.6, 2.2, 1.0, sheet),
              B(-1.5, 2.0, 0.2, 0.6, 0.8, 3.0, sheet), B(1.5, 2.0, 0.2, 0.6, 0.8, 3.0, sheet)], -18.0, 14.0, F3, 2)
    # the street's other shops, painted along the edge walls
    for k, (name, x) in enumerate((("BAKER", -96.0), ("APOTHECARY", -60.0), ("PAWNBROKER", 24.0), ("TOBACCONIST", 70.0),
                                   ("BOOKBINDER", 100.0))):
        wall_sign(b, x, 13.0, HALF[1] - 0.35, 16.0, 2.2, sign_decal(name, ("#2a4a3a", "#5a2a1a", "#1a2a4a")[k % 3],
                                                                    BRASS, 6.0), "z-", "#2a2a2a")
        flat(b, x, 5.0, HALF[1], 12.0, 8.0, "#2a2a3a", "", "z-", depth=0.2)
        flat(b, x, 5.0, HALF[1] - 0.2, 10.0, 6.0, "#ffd890", "", "z-", depth=0.05, collide=False)
    for x, z, key in ((-110.0, 70.0, "milk_churn"), (110.0, 70.0, "wine_barrel"), (-20.0, 36.0, "lantern"),
                      (60.0, 66.0, "flour_sack"), (84.0, 36.0, "pumpkin"), (-90.0, 70.0, "wheelbarrow")):
        place(b, key, x, z, 0.0)


# ================================================================ moving things
def _rigs(b: ArenaArea) -> None:
    rig(b, "pp_weather", 0.0, 0.0, 0.0, weather="mist+drizzle", wind=[0.4, 0.2])
    rig(b, "pp_moon", 260.0, 170.0, -380.0, s=30.0, colour="#e8e4d0", halo="#a8a8c0")
    rig(b, "pp_birds", -20.0, 70.0, -20.0, bird="crow", n=5, r=40.0, speed=0.4)
    for x, z in ((-60.0, -50.0), (40.0, -50.0), (-60.0, 14.0)):
        rig(b, "pp_smoke", x, F3 + 8.0 + 19.4, z, colour="#9a9a9a", n=5, rise=2.4, size=2.2, a=0.3)
    for k in (0, 3, 6, 9):
        rig(b, "pp_smoke", -HALF[0] + 10.0 + k * 24.0, 52.0, -HALF[1] - 6.0, colour="#8a8a8a", n=3, rise=2.0,
            size=2.0, a=0.25)
    rig(b, "curio_cuckoos", 0.0, F1, 0.0, clocks_xz=[[x, z, {"x+": 1, "z+": 0, "x-": 3, "z-": 2}[f], y]
                                                    for x, y, z, f in CLOCKS])
    x0, x1, z0, z1 = TOWER
    rig(b, "curio_tower", (x0 + x1) / 2.0, 46.0, z1 + 0.5)
    rig(b, "curio_pendulums", 0.0, F1, 0.0,
        clocks_xz=[[x, -29.7 + PAINT + 1.0 + 0.95, 0.0] for x in (-64.0, -58.0, -52.0, -14.0, -8.0)]
        + [[x, z + (0.95 if z >= 0 else -0.95), 0.0 if z >= 0 else math.pi] for z in (-24.0, -10.0, 4.0)
           for x in (16.0, 22.0, 28.0, 34.0) if (x, z) not in ((28.0, -10.0), (34.0, 4.0))])
    rig(b, "curio_tock", -30.0, F1, -47.0, yaw=-math.pi / 2.0)
    rig(b, "curio_shoppers", 0.0, F1, 0.0, route_path=[(-40.0, F1, 16.0), (-16.0, F1, 16.0), (-16.0, F1, -18.0),
                                                       (-40.0, F1, -22.0), (-40.0, F1, 16.0)], n=2)
    rig(b, "curio_orrery", 30.0, F1 + 5.3, 16.0)
    rig(b, "curio_pub", 45.0, PUB_F, 98.0, singers_xz=[[26.0, 87.0, 0.0], [60.0, 87.0, 0.0], [57.0, 93.0, math.pi]])
    rig(b, "curio_cab", -44.0, 0.0, 54.0)
    rig(b, "curio_street", 0.0, PAVE, 0.0, beat_path=[(-100.0, PAVE, 27.0), (100.0, PAVE, 27.0)],
        boy_p=(-6.0, PAVE, 27.5), brazier_p=(30.0, 2.6, STREET[0] + 4.0))
    rig(b, "curio_lamps", 0.0, PAVE, 0.0, lamps_xz=[[float(x), STREET[0] - 3.0] for x in range(-110, 120, 22)]
        + [[float(x) + 11.0, STREET[1] + 3.0] for x in range(-110, 120, 22)])
    rig(b, "curio_horse", -48.0, 0.0, -86.0)
    rig(b, "curio_automaton", 36.0, F3, -36.0)
    rig(b, "curio_raven", (x0 + x1) / 2.0, TOWER_TOP + 1.2, (z0 + z1) / 2.0)
    rig(b, "curio_cat", -52.0, F1 + 3.3 + 2.0, -14.0)
    rig(b, "curio_ballerina", -46.0, F1 + 3.3 + 1.0, 8.0)
    rig(b, "curio_ghost", -20.0, F3, 0.0)


# ================================================================ the pen
def _pen(b: ArenaArea) -> None:
    """The stable is the seekers' pen: its front onto the yard, the door
    (the pen's door), the name over it; hay at the back."""
    wall_with(b, "x", -74.3, P, -63.4, -32.6, 0.0, 10.0, BRICK, [(-52.0, -44.0, 0.0, 8.0)],
              [(-60.0, -56.0, 3.0, 6.0), (-40.0, -36.0, 3.0, 6.0)], frame=CREAM, out=1)
    pen_door(b, "x", -74.3, -52.0, -44.0, 0.0, 8.0, P, "#5a3a24", decal="panels")
    wall_sign(b, -48.0, 9.0, -74.0 + 0.35, 10.0, 1.4, sign_decal("STABLE", "#5a3a24", CREAM, 6.0), "z+", "#5a3a24")
    for x in (-62.0, -34.0):
        b.box([x, 1.0, -98.0], [2.4, 2.0, 2.4], "#c8a860")


# ================================================================ the meta
def _meta(b: ArenaArea) -> None:
    spots = Spots(b)
    for x, y, z in ((-36.0, F1, 0.0), (24.0, F1, 10.0), (-40.0, F1, -44.0), (10.0, F1, -46.0), (-44.0, F2, 4.0),
                    (0.0, F2, 12.0), (-40.0, F2, -30.0), (24.0, F2, -46.0), (-20.0, F3, -20.0), (-60.0, 0.0, 50.0),
                    (20.0, 0.0, 50.0), (80.0, 0.0, 40.0), (-96.0, SQUARE_Y, 60.0), (40.0, PUB_F, 92.0),
                    (0.0, 0.0, -96.0), (80.0, 0.0, -40.0)):
        b.team_spawn("props", x, y + 0.6, z, yaw=math.pi)
    for x in (-58.0, -52.0, -46.0, -40.0):
        for z in (-94.0, -87.0, -80.0):
            b.team_spawn("hunters", x, 0.6, z, yaw=0.0)
    b.mark("pen", -48.0, 0.6, -87.0, r=14.0)
    hides = [
        # the shop floor, the showroom, the back rooms, the cellar
        (F1, -60.0, 10.0), (F1, -40.0, 0.0), (F1, -16.0, 14.0), (F1, -24.0, -26.0), (F1, -62.0, -24.0),
        (F1, 2.0, 8.0), (F1, 19.0, -17.0), (F1, 31.0, -3.0), (F1, 44.0, 10.0), (F1, 25.0, 4.0),
        (F1, -60.0, -50.0), (F1, -40.0, -54.0), (F1, -24.0, -40.0), (F1, -10.0, -46.0), (F1, 20.0, -50.0),
        (F1, 44.0, -50.0), (F1, 30.0, -36.0), (CELLAR_Y, -46.0, -44.0), (CELLAR_Y, -30.0, -44.0),
        # upstairs, the attic
        (F2, -60.0, 12.0), (F2, -36.0, -4.0), (F2, -10.0, 16.0), (F2, 10.0, -4.0), (F2, 30.0, 4.0),
        (F2, 40.0, 16.0), (F2, -60.0, -40.0), (F2, -40.0, -50.0), (F2, -24.0, -26.0), (F2, 4.0, -40.0),
        (F2, 30.0, -50.0), (F2, 40.0, -30.0), (F3, -50.0, 0.0), (F3, -30.0, -36.0), (F3, 0.0, 10.0),
        (F3, 20.0, -20.0), (F3, 40.0, -46.0), (F3, -6.0, -50.0),
        # the street, the pub, the square, the yard
        (0.0, -100.0, 50.0), (0.0, -60.0, 40.0), (0.0, 0.0, 64.0), (0.0, 50.0, 44.0), (0.0, 104.0, 60.0),
        (PAVE, -30.0, 27.0), (PAVE, 76.0, 77.0), (PUB_F, 20.0, 96.0), (PUB_F, 50.0, 88.0), (PUB_F, 70.0, 98.0),
        (SQUARE_Y, -110.0, 0.0), (SQUARE_Y, -84.0, 40.0), (SQUARE_Y, -110.0, 70.0), (SQUARE_Y, -84.0, -30.0),
        (0.0, -20.0, -80.0), (0.0, 20.0, -96.0), (0.0, 60.0, -80.0), (0.0, 100.0, -60.0), (0.0, 90.0, 0.0),
        (0.0, 100.0, -100.0), (0.0, -100.0, -80.0),
    ]
    for level, x, z in hides:
        spots.mark("hide", level, x, z)
    searches = [
        (F1, -30.0, 0.0, "the shop floor"), (F1, 30.0, -2.0, "the showroom"), (F1, -44.0, -46.0, "the workshop"),
        (F1, 14.0, -44.0, "the stockroom"), (CELLAR_Y, -40.0, -40.0, "the cellar"), (F2, -44.0, 0.0, "the parlour"),
        (F2, 0.0, 10.0, "the study"), (F2, 30.0, 0.0, "the bedroom"), (F2, -40.0, -30.0, "the clock gallery"),
        (F2, 24.0, -40.0, "the kitchen"), (F3, -20.0, -10.0, "the attic"), (0.0, 0.0, 52.0, "the street"),
        (PUB_F, 45.0, 90.0, "the Crooked Spoon"), (SQUARE_Y, -96.0, 10.0, "the square"), (0.0, 10.0, -84.0, "the yard"),
        (0.0, -48.0, -70.0, "the stable"),
    ]
    for level, x, z, name in searches:
        spots.mark("search", level, x, z, name=name)
        b.landmark(x, z, name)
    b.camera(-30.0, F1 + 10.0, 20.0, -30.0, F1 + 3.0, -20.0)
    b.camera(-60.0, 24.0, 70.0, -16.0, 20.0, 20.0)
    b.camera(-50.0, F2 + 8.0, 18.0, -30.0, F2 + 2.0, -6.0)
    b.extra.update({"accent": "#c8a048", "twist": "cuckoo", "pen_key": "pen", "round_seconds": 250.0,
                    "cuckoo_clocks": [b.at(x, y + 2.3, z) for x, y, z, f in CLOCKS]})
    if spots.dropped:
        b.extra["dropped_spots"] = [list(d) for d in spots.dropped]


def build(b: ArenaArea) -> None:
    rng = random.Random(1888)
    _ground(b, rng)
    _shell(b)
    _inside(b)
    _shop_floor(b)
    _back(b)
    _upstairs(b)
    _street(b, rng)
    _pub(b)
    _square(b, rng)
    _yard(b)
    _pen(b)
    _more(b, rng)
    _rigs(b)
    _meta(b)
    cat.finish(b, "mantel_clock")
