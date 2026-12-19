"""The Big Red Barn -- a prairie farmstead at harvest time with a storm
coming: the big red barn (cow and horse stalls under the hayloft, the
threshing floor, the loft stacked with hay in tiers, its hoists), the silo,
the farmhouse (parlour and kitchen, two bedrooms upstairs, the porch, the
storm cellar out back), the chicken coop on its stilts, the pigsty, the
windmill and its tank, the duck pond and its jetty, the tractor shed, the
grain store (the seekers' pen), the cornfield maze with a crop circle in
it, the pumpkin patch and the orchard.

Plan (north is -z)::

    z -120  orchard           grain store (pen)
    z  -84  ......... +------ the barn ------+  silo
    z  -34            +-----------------------+         tractor shed
    z    0  farmhouse        the yard (well, pump, washing line)    cornfield
    z   48  (porch)   coop  pigsty          pond                    (maze,
    z   64  pumpkin patch    windmill                                crop circle)
    z  120  the lane to the road

The twist is the twister (the rules' ``twister``): a tornado crosses the
farm along one of the tracks below and throws any hider in the open.
"""
from __future__ import annotations

import math
import random
from typing import List

from ..kit import ArenaArea, carve, flight, ground, rect, sign_decal, slab, wall_sign
from . import catalogue as cat
from . import furniture as fx
from .catalogue import B, C, M, S, place, stamp
from .grounds import Spots, rail, rig, skirt_ring, stepped_roof, wall_with, water
from .rooms import covering, pen_door, tiled

HALF = (120.0, 120.0)
SKY = {"top": "#3a4648", "horizon": "#9aa888", "sun": [0.4, 0.35, -0.6], "clouds": 0.85, "tint": "#d0dcb8"}
AMBIENT = "#a8b0a0"
GROUND = "#6a8a3a"
FOG = 900.0

RED = "#a8282a"
WHITE = "#f0ece0"
WOOD = "#6a4a2a"
WOOD_DARK = "#4a3020"
HAY = "#d8b860"
STONE = "#8a8478"
TIN = "#9aa0a8"

T, P = 1.2, 0.6
BARN = rect(-40.0, 40.0, -84.0, -34.0)
BF, LOFT, EAVES = 0.6, 14.0, 26.0
HOUSE = rect(-104.0, -60.0, 2.0, 40.0)
HF, HU, HT = 2.0, 14.0, 25.0
CELLAR = rect(-52.0, -36.0, 8.0, 26.0)
CELLAR_Y = -7.0
CELLAR_WELL = rect(-50.0, -44.0, 16.0, 26.0)
POND = rect(36.0, 72.0, 54.0, 84.0)
STORE = rect(60.0, 92.0, -100.0, -80.0)
SHED = rect(56.0, 100.0, -30.0, 0.0)
COOP = rect(-14.0, 2.0, 8.0, 20.0)
COOP_F = 3.0
SILO = (52.0, -64.0)
MILL = (-22.0, 64.0)
TRACKS = [
    [(-118.0, 0.0, 100.0), (-40.0, 0.0, 86.0), (20.0, 0.0, 96.0), (118.0, 0.0, 70.0)],
    [(-118.0, 0.0, -40.0), (-50.0, 0.0, -2.0), (0.0, 0.0, 30.0), (60.0, 0.0, 46.0), (118.0, 0.0, 110.0)],
    [(30.0, 0.0, 118.0), (44.0, 0.0, 40.0), (50.0, 0.0, -20.0), (110.0, 0.0, -118.0)],
]


def tree(h: float = 14.0, leaf: str = "#4a7a3a", fruit: str = "") -> List[cat.Part]:
    parts = [C(0.0, 0.0, 0.0, 1.4, h * 0.6, 1.4, "#5a4030"), S(0.0, h * 0.45, 0.0, 8.0, 6.4, 8.0, leaf),
             S(1.4, h * 0.65, 0.8, 5.6, 4.6, 5.6, leaf)]
    if fruit:
        for k in range(5):
            a = k * math.tau / 5.0
            parts.append(S(math.cos(a) * 3.6, h * 0.5 + (k % 2), math.sin(a) * 3.6, 0.7, 0.7, 0.7, fruit))
    return parts


def fence(b: ArenaArea, axis: str, at: float, lo: float, hi: float, colour: str = "#c8b8a0", y: float = 0.0) -> None:
    """A post-and-rail fence: posts every 6, two rails (solid: you go over)."""
    n = max(1, int((hi - lo) // 6.0))
    for k in range(n + 1):
        u = lo + (hi - lo) * k / n
        if axis == "x":
            b.box([u, y + 1.6, at], [0.6, 3.2, 0.6], WOOD_DARK)
        else:
            b.box([at, y + 1.6, u], [0.6, 3.2, 0.6], WOOD_DARK)
    for h in (1.2, 2.5):
        if axis == "x":
            b.box([(lo + hi) / 2.0, y + h, at], [hi - lo, 0.3, 0.3], colour)
        else:
            b.box([at, y + h, (lo + hi) / 2.0], [0.3, 0.3, hi - lo], colour)


# ================================================================ the ground
def _ground(b: ArenaArea, rng: random.Random) -> None:
    ground(b, GROUND, soil="#4a3a28", material="grass", holes=[POND, CELLAR])
    water(b, POND, -2.4, -0.5, "#4a6a5a", "#3a3020")
    hx, hz, m = HALF[0], HALF[1], b.margin
    # the prairie beyond: wheat to the horizon behind a last fence line
    for sx in (-1.0, 1.0):
        b.box([sx * (hx + m / 2.0), 1.5, 0.0], [m, 3.0, 2 * hz + 2 * m], "#c8a850")
    for sz in (-1.0, 1.0):
        b.box([0.0, 1.5, sz * (hz + m / 2.0)], [2 * hx, 3.0, m], "#c8a850")
    skirt_ring(b, "#b89a48")
    # the lane in from the road, the yard's dirt
    tiled(b, rect(-22.0, -10.0, 26.0, 120.0), 0.0, "#8a7050", "ea_earth", 12.0)
    for piece in carve(rect(-56.0, 30.0, -30.0, 26.0), [CELLAR_WELL]):
        tiled(b, piece, 0.0, "#8a7050", "ea_earth", 12.0)


# ================================================================ the barn
def _barn(b: ArenaArea) -> None:
    """The barn: walls, the loft, stalls, the threshing floor, hay in tiers,
    the gambrel roof, the hoists; the silo beside it."""
    x0, x1, z0, z1 = BARN
    ix0, ix1, iz0, iz1 = x0 + T, x1 - T, z0 + T, z1 - T
    slab(b, rect(ix0, ix1, iz0, iz1), BF, BF, "#7a6a50")
    tiled(b, rect(ix0, ix1, iz0, iz1), BF, "#8a7050", "planks", 10.0)
    for x, out in ((x0 + T / 2.0, -1), (x1 - T / 2.0, 1)):
        wall_with(b, "z", x, T, z0, z1, 0.0, EAVES, RED, [(-50.0, -44.0, BF, BF + 9.0), (-76.0, -70.0, LOFT, LOFT + 8.0)],
                  [(-66.0, -60.0, 6.0, 10.0), (-42.0, -38.0, 18.0, 22.0)], frame=WHITE, out=out)
    wall_with(b, "x", z1 - T / 2.0, T, ix0, ix1, 0.0, EAVES, RED, [(-10.0, 10.0, BF, BF + 16.0)],
              [(-30.0, -24.0, 6.0, 10.0), (24.0, 30.0, 6.0, 10.0), (-3.0, 3.0, 20.0, 24.0)], frame=WHITE, out=1)
    wall_with(b, "x", z0 + T / 2.0, T, ix0, ix1, 0.0, EAVES, RED, [(-8.0, 8.0, BF, BF + 12.0)],
              [(-30.0, -24.0, 18.0, 22.0), (24.0, 30.0, 18.0, 22.0)], frame=WHITE, out=-1)
    # the barn-door crosses, white on red, on the big doors' frames
    for a, c in ((-14.0, -10.0), (10.0, 14.0)):
        b.box([(a + c) / 2.0, BF + 8.0, z1 + 0.2], [c - a, 16.0, 0.4], WHITE)
    # the loft, its front rail, the stairs up
    for piece in carve(rect(ix0, ix1, iz0, -62.0), [rect(-36.0, -30.0, -62.6, -62.0), rect(30.0, 36.0, -62.6, -62.0)]):
        slab(b, piece, LOFT, 0.6, "#6a5038")
        tiled(b, piece, LOFT, "#c8a858", "straw", 10.0)
    for x in (-36.0, 30.0):
        flight(b, "z", -44.0, -62.0, x, x + 6.0, BF, LOFT, WOOD, fill=BF, rise=1.2)
    for a, c in ((ix0, -36.0), (-30.0, 30.0), (36.0, ix1)):
        rail(b, "x", -62.25, a, c, LOFT, WOOD, h=3.0, t=0.5)
    # the ceiling and the gambrel roof, the hoist beams, the cupola
    slab(b, rect(ix0, ix1, iz0, iz1), EAVES, 0.6, "#5a4030")
    top = stepped_roof(b, rect(x0 - 1.5, x1 + 1.5, z0 - 1.5, z1 + 1.5), EAVES, "#5a5a62", tiers_n=6, rise=2.2)
    b.box([0.0, top + 2.0, (z0 + z1) / 2.0], [5.0, 4.0, 5.0], WHITE)
    b.add("cone", [0.0, top + 5.5, (z0 + z1) / 2.0], [6.0, 3.0, 6.0], "#5a5a62")
    for sx in (-1.0, 1.0):
        b.box([sx * (x1 + 2.0), LOFT + 9.4, -73.0], [4.0, 0.8, 0.8], WOOD_DARK)
    # stalls under the loft: low partitions, mangers along the north wall
    for x in (-30.0, -20.0, -10.0, 10.0, 20.0, 30.0):
        b.box([x, BF + 2.5, iz0 + 5.0], [0.4, 5.0, 10.0], WOOD)
    for a, c in ((-38.0, -10.0), (10.0, 38.0)):
        b.box([(a + c) / 2.0, BF + 1.2, iz0 + 1.0], [c - a, 2.4, 2.0], WOOD_DARK)
        b.box([(a + c) / 2.0, BF + 2.5, iz0 + 1.0], [c - a - 0.4, 0.2, 1.6], HAY)
    # the threshing floor: the hay wagon, barrels, the workbench, the
    # milking corner; things to be
    stamp(b, [B(0.0, 2.6, 0.0, 8.0, 0.6, 14.0, WOOD), B(-3.8, 3.2, 0.0, 0.4, 2.0, 14.0, WOOD),
              B(3.8, 3.2, 0.0, 0.4, 2.0, 14.0, WOOD), B(0.0, 3.2, 0.0, 7.2, 2.6, 13.0, HAY),
              B(0.0, 2.0, -8.4, 0.4, 0.4, 3.0, WOOD_DARK)]
          + [M("disc", sx * 4.15, 0.0, dz, 2.6, 2.6, 0.3, WOOD_DARK, turn=1) for sx in (-1.0, 1.0) for dz in (-5.0, 5.0)],
          -14.0, -48.0, BF)
    stamp(b, fx.table(10.0, 3.6, top=WOOD, legs=WOOD_DARK), 24.0, iz1 - 2.2, BF)
    for x, z, key, y in ((-30.0, -40.0, "wine_barrel", BF), (-26.0, -40.0, "milk_churn", BF), (24.0, iz1 - 2.2, "toolbox", BF + 3.0),
                         (20.0, iz1 - 2.2, "lantern", BF + 3.0), (8.0, -44.0, "seed_sack", BF), (10.0, -42.0, "seed_sack", BF),
                         (-4.0, -56.0, "hay_bale", BF), (-24.0, -58.0, "milk_pail", BF), (-22.0, -56.0, "butter_churn", BF),
                         (16.0, -56.0, "step_ladder", BF), (4.0, -38.0, "wheelbarrow", BF), (-34.0, -52.0, "hay_bale", BF),
                         (-15.0, -76.0, "milk_pail", BF), (25.0, -76.0, "hay_bale", BF)):
        place(b, key, x, z, y)
    # the loft: hay stacked in tiers (steps up to the rafters), loose bales
    for cx, cz in ((-24.0, -74.0), (22.0, -72.0)):
        for k, (w, d) in enumerate(((20.0, 12.0), (14.0, 8.0), (8.0, 4.0))):
            b.box([cx + k * 1.0, LOFT + 1.0 + k * 2.0, cz - k * 0.5], [w, 2.0, d], ("#d8b860", "#c8a850", "#e0c070")[k])
    for x, z, key in ((-6.0, -78.0, "hay_bale"), (4.0, -70.0, "hay_bale"), (-36.0, -66.0, "seed_sack"),
                      (34.0, -66.0, "lantern"), (0.0, -64.0, "hay_bale"), (10.0, -80.0, "chicken"),
                      (-12.0, -66.0, "washtub")):
        place(b, key, x, z, LOFT)
    # the silo
    sx, sz = SILO
    b.cyl([sx, 22.0, sz], [14.0, 44.0, 14.0], "#c8c4bc", material="metal")
    b.sphere([sx, 44.0, sz], [14.0, 8.0, 14.0], TIN, collide=False, material="metal")
    for k in range(6):
        b.cyl([sx, 4.0 + k * 7.0, sz], [14.3, 0.4, 14.3], "#8a8a8a", material="metal")
    for k in range(20):
        b.box([sx - 7.4, 1.0 + k * 2.0, sz], [0.6, 0.2, 2.0], "#4a4a4a")


# ================================================================ the farmhouse
def _house(b: ArenaArea) -> None:
    x0, x1, z0, z1 = HOUSE
    ix0, ix1, iz0, iz1 = x0 + T, x1 - T, z0 + T, z1 - T
    slab(b, rect(x0, x1, z0, z1), HF, HF, STONE)
    tiled(b, rect(ix0, ix1, iz0, iz1), HF, "#8a6a48", "planks", 8.0)
    gw = [(8.0, 14.0, HF + 3.0, HF + 8.0), (26.0, 32.0, HF + 3.0, HF + 8.0)]
    uw = [(8.0, 14.0, HU + 2.5, HU + 7.0), (26.0, 32.0, HU + 2.5, HU + 7.0)]
    wall_with(b, "z", x0 + T / 2.0, T, z0, z1, HF, HT, WHITE, (), gw + uw, frame="#4a6a8a", out=-1)
    wall_with(b, "z", x1 - T / 2.0, T, z0, z1, HF, HT, WHITE, [(26.0, 32.0, HF, HF + 9.0)], [gw[0]] + uw,
              frame="#4a6a8a", out=1)
    wall_with(b, "x", z1 - T / 2.0, T, ix0, ix1, HF, HT, WHITE, [(-90.0, -84.0, HF, HF + 9.0)],
              [(-100.0, -94.0, HF + 3.0, HF + 8.0), (-76.0, -66.0, HF + 3.0, HF + 8.0),
               (-100.0, -94.0, HU + 2.5, HU + 7.0), (-88.0, -84.0, HU + 2.5, HU + 7.0), (-72.0, -66.0, HU + 2.5, HU + 7.0)],
              frame="#4a6a8a", out=1)
    wall_with(b, "x", z0 + T / 2.0, T, ix0, ix1, HF, HT, WHITE, (),
              [(-100.0, -92.0, HF + 3.0, HF + 8.0), (-96.0, -90.0, HU + 2.5, HU + 7.0), (-70.0, -64.0, HU + 2.5, HU + 7.0)],
              frame="#4a6a8a", out=-1)
    wall_with(b, "z", -82.0, P, iz0, iz1, HF, HU - 0.6, "#e8dcc0", [(18.0, 24.0, HF, HF + 9.0)], (), frame=WOOD)
    wall_with(b, "z", -82.0, P, iz0, iz1, HU, HT, "#e0d0d8", [(18.0, 24.0, HU, HU + 9.0)], (), frame=WOOD)
    well = rect(-78.0, -64.0, iz0, iz0 + 6.0)
    for piece in carve(rect(ix0, ix1, iz0, iz1), [well]):
        slab(b, piece, HU, 0.6, "#6a5038")
        tiled(b, piece, HU, "#9a7a58", "planks", 8.0)
    flight(b, "x", well[0], well[1], well[2], well[3], HF, HU, WOOD, fill=HF, rise=1.2)
    rail(b, "x", well[3] + 0.25, well[0] - 0.5, well[1], HU, WOOD, h=3.0, t=0.5)
    rail(b, "z", well[0] - 0.25, well[2], well[3], HU, WOOD, h=3.0, t=0.5)
    slab(b, rect(ix0, ix1, iz0, iz1), HT, 0.6, "#5a4a3a")
    stepped_roof(b, rect(x0 - 1.5, x1 + 1.5, z0 - 1.5, z1 + 1.5), HT, "#4a4a52", tiers_n=5, rise=2.0)
    b.box([-96.0, HT + 6.0, 10.0], [3.0, 12.0, 3.0], "#8a4a3a")
    # the porch: its floor, posts, roof; steps down; the rocking chair
    slab(b, rect(x0, x1, z1, z1 + 8.0), HF, HF, "#8a7a68")
    tiled(b, rect(x0, x1, z1, z1 + 8.0), HF, "#9a8a70", "planks", 8.0)
    for x in (-102.0, -90.0, -78.0, -62.0):
        b.box([x, (HF + 12.0) / 2.0, z1 + 7.4], [0.8, 12.0 - HF, 0.8], WHITE)
    b.box([(x0 + x1) / 2.0, 12.3, z1 + 4.0], [x1 - x0, 0.6, 8.0], "#4a4a52")
    flight(b, "z", z1 + 12.0, z1 + 8.0, -88.0, -80.0, 0.0, HF, STONE, fill=0.0)
    flight(b, "x", x1 + 4.0, x1, 26.0, 32.0, 0.0, HF, STONE, fill=0.0)
    for x, key in ((-70.0, "rocking_chair"), (-98.0, "watering_can"), (-66.0, "yarn_basket")):
        place(b, key, x, z1 + 3.5, HF)
    # the parlour, the kitchen; upstairs the bedrooms
    y = HF
    stamp(b, fx.fireplace(8.0, 7.0), ix0 + 1.2, 20.0, y, 1)
    stamp(b, fx.sofa("#6a3a2a", 9.0, 3.6), -92.0, iz1 - 2.0, y, 2)
    for x, z, key in ((-98.0, 28.0, "armchair"), (-88.0, 12.0, "rocking_chair"), (-94.0, 20.0, "side_table"),
                      (-86.0, 30.0, "floor_lamp"), (-100.0, 6.0, "grandfather_clock"), (-84.0, 6.0, "radio"),
                      (-90.0, 24.0, "yarn_basket"), (-96.0, 34.0, "log_basket")):
        place(b, key, x, z, y)
    stamp(b, fx.stove(6.0, 3.6), ix1 - 1.8, 16.0, y, 3)
    stamp(b, fx.counter(10.0, 3.6, body=WHITE, top=WOOD, doors="#6a8a6a"), -72.0, iz1 - 1.8, y, 2)
    stamp(b, fx.table(8.0, 5.0, top=WOOD, legs=WOOD_DARK), -70.0, 22.0, y)
    for x, z, key, yy in ((-72.0, 22.0, "pie", y + 3.0), (-68.0, 22.0, "milk_pail", y + 3.0), (-74.0, 18.0, "dining_chair", y),
                          (-66.0, 26.0, "dining_chair", y), (-64.0, 12.0, "butter_churn", y), (-78.0, 32.0, "cookie_jar", y + 3.2),
                          (-70.0, 34.0, "apple_basket", y), (-64.0, 34.0, "washtub", y)):
        place(b, key, x, z, yy)
    u = HU
    stamp(b, fx.bed("#c84a4a", 7.0, 10.0, sheet=WHITE, frame=WOOD_DARK), -96.0, 28.0, u, 2)
    stamp(b, fx.bed("#4a6aa8", 8.0, 10.0, sheet=WHITE, frame=WOOD_DARK), -70.0, 28.0, u, 2)
    stamp(b, fx.wardrobe(WOOD, 6.0, 9.0, 2.4), -74.0, iz0 + 1.2 + 6.4, u)
    for x, z, key in ((-100.0, 10.0, "teddy_bear"), (-90.0, 12.0, "rocking_horse"), (-88.0, 34.0, "hatbox"),
                      (-64.0, 18.0, "laundry_basket"), (-86.0, 20.0, "toy_drum"), (-66.0, 36.0, "yarn_basket")):
        place(b, key, x, z, u)
    # the storm cellar out back: the hatch and its stairs, shelves of jars
    cx0, cx1, cz0, cz1 = CELLAR
    slab(b, CELLAR, CELLAR_Y, 1.0, "#5a4a3a")
    for piece in carve(CELLAR, [CELLAR_WELL]):
        slab(b, piece, 0.0, 0.6, "#5a4a3a")
    for x0w, x1w, z0w, z1w in ((cx0, cx0 + 0.4, cz0, cz1), (cx1 - 0.4, cx1, cz0, cz1), (cx0 + 0.4, cx1 - 0.4, cz0, cz0 + 0.4)):
        b.box([(x0w + x1w) / 2.0, (CELLAR_Y - 0.6) / 2.0, (z0w + z1w) / 2.0], [x1w - x0w, -0.6 - CELLAR_Y, z1w - z0w], "#7a6a58")
    flight(b, "z", CELLAR_WELL[3], CELLAR_WELL[2], CELLAR_WELL[0], CELLAR_WELL[1], 0.0, CELLAR_Y, STONE, fill=CELLAR_Y)
    rail(b, "z", CELLAR_WELL[0] - 0.25, CELLAR_WELL[2], CELLAR_WELL[3], 0.0, WOOD, h=2.6, t=0.5)
    rail(b, "z", CELLAR_WELL[1] + 0.25, CELLAR_WELL[2], CELLAR_WELL[3], 0.0, WOOD, h=2.6, t=0.5)
    rail(b, "x", CELLAR_WELL[2] - 0.25, CELLAR_WELL[0] - 0.5, CELLAR_WELL[1] + 0.5, 0.0, WOOD, h=2.6, t=0.5)
    for x in (CELLAR_WELL[0] - 3.4, CELLAR_WELL[1] + 3.4):
        b.box([x, 0.1, 21.0], [2.8, 0.2, 8.0], "#6a4a2a")
    stamp(b, fx.shelf_unit(10.0, 3, d=2.0, colour=WOOD, metal=False), -42.0, cz0 + 1.4, CELLAR_Y)
    for k, key in enumerate(("potion_bottle", "cookie_jar", "toad_jar")):
        place(b, key, -45.0 + k * 3.0, cz0 + 1.4, CELLAR_Y + fx.shelf_tops(3)[1 + k % 2])
    for x, z, key in ((-40.0, 18.0, "wine_barrel"), (-38.0, 22.0, "lantern"), (-48.0, 12.0, "apple_basket")):
        place(b, key, x, z, CELLAR_Y)


# ================================================================ the yard and the farm
def _farm(b: ArenaArea, rng: random.Random) -> None:
    """The coop, the pigsty, the windmill, the pond, the tractor shed, the
    grain store's shell, the well and the pump, fences, the cornfield, the
    pumpkin patch, the orchard."""
    # the chicken coop on its stilts, its ramp, nest boxes
    x0, x1, z0, z1 = COOP
    for x in (x0 + 0.5, x1 - 0.5):
        for z in (z0 + 0.5, z1 - 0.5):
            b.box([x, (COOP_F - 0.6) / 2.0, z], [0.8, COOP_F - 0.6, 0.8], WOOD_DARK)
    slab(b, COOP, COOP_F, 0.6, WOOD)
    tiled(b, rect(x0 + 0.6, x1 - 0.6, z0 + 0.6, z1 - 0.6), COOP_F, "#c8a858", "straw", 8.0)
    wall_with(b, "x", z1 - 0.3, P, x0, x1, COOP_F, 10.0, RED, [(-9.0, -3.0, COOP_F, COOP_F + 6.0)], [(-12.0, -10.0, 6.0, 8.0)],
              frame=WHITE, out=1)
    wall_with(b, "x", z0 + 0.3, P, x0, x1, COOP_F, 10.0, RED, (), [(-4.0, 0.0, 6.0, 8.0)], frame=WHITE, out=-1)
    for x in (x0 + 0.3, x1 - 0.3):
        wall_with(b, "z", x, P, z0 + P, z1 - P, COOP_F, 10.0, RED, (), (), frame=WHITE)
    slab(b, rect(x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 1.0), 10.6, 0.6, "#5a5a62")
    flight(b, "z", z1 + 5.0, z1, -9.0, -3.0, 0.0, COOP_F, WOOD, fill=0.0, rise=1.0)
    for k in range(4):
        b.box([x0 + 2.5 + k * 3.4, COOP_F + 1.0, z0 + 1.6], [3.0, 2.0, 2.0], WOOD)
        b.box([x0 + 2.5 + k * 3.4, COOP_F + 2.05, z0 + 1.6], [2.6, 0.1, 1.6], HAY, collide=False)
    for x, z in ((-10.0, 14.0), (-2.0, 16.0)):
        place(b, "chicken", x, z, COOP_F)
    # the pigsty: a fence, mud, the pigs' shelter
    fence(b, "x", 10.0, 12.0, 34.0)
    fence(b, "x", 30.0, 12.0, 34.0)
    fence(b, "z", 12.0, 10.0, 30.0)
    fence(b, "z", 34.0, 10.0, 30.0)
    slab(b, rect(14.0, 32.0, 16.0, 28.0), 0.12, 0.12, "#5a4030")
    b.box([24.0, 3.5, 12.5], [12.0, 7.0, 0.6], WOOD)
    b.box([24.0, 7.3, 14.0], [12.0, 0.6, 3.6], "#5a5a62")
    place(b, "veg_crate", 30.0, 12.6 + 1.0, 0.0)
    # the windmill: legs, braces, the platform, the tank, the trough
    mx, mz = MILL
    for dx in (-3.0, 3.0):
        for dz in (-3.0, 3.0):
            b.box([mx + dx, 14.0, mz + dz], [0.6, 28.0, 0.6], "#8a8a8a")
    for k in range(4):
        b.box([mx, 5.0 + k * 6.0, mz - 3.0], [6.6, 0.3, 0.3], "#8a8a8a")
        b.box([mx, 5.0 + k * 6.0, mz + 3.0], [6.6, 0.3, 0.3], "#8a8a8a")
    slab(b, rect(mx - 3.6, mx + 3.6, mz - 3.6, mz + 3.6), 28.6, 0.6, WOOD)
    for k in range(13):
        b.box([mx - 3.0, 1.0 + k * 2.0, mz + 3.5], [1.6, 0.2, 0.4], "#6a6a6a")
    b.cyl([mx + 10.0, 7.0, mz], [7.0, 5.0, 7.0], "#8a6a4a")
    for dx in (-2.5, 2.5):
        for dz in (-2.5, 2.5):
            b.box([mx + 10.0 + dx, 2.25, mz + dz], [0.6, 4.5, 0.6], WOOD_DARK)
    b.box([mx + 2.0, 0.8, mz + 7.0], [10.0, 1.6, 2.4], "#7a7a80", material="metal")
    b.box([mx + 2.0, 1.55, mz + 7.0], [9.4, 0.1, 1.8], "#5a8aa8", collide=False)
    # the pond's jetty and boat
    slab(b, rect(50.0, 54.0, 70.0, 86.0), 0.6, 0.3, WOOD)
    for z in (72.0, 78.0):
        for x in (50.4, 53.6):
            b.box([x, -1.0, z], [0.6, 3.2, 0.6], WOOD_DARK)
    stamp(b, [B(0.0, 0.0, 0.0, 3.2, 1.0, 8.0, "#8a5a3a"), B(0.0, 1.0, 0.0, 2.6, 0.2, 7.0, "#6a4a2a")], 46.0, 74.0, -0.5)
    # the tractor shed (open to the south), the tractor, the plough
    x0, x1, z0, z1 = SHED
    slab(b, SHED, 0.4, 0.4, "#9a9488")
    wall_with(b, "x", z0 + 0.3, P, x0, x1, 0.4, 12.0, "#8a6a4a", (), [(70.0, 86.0, 6.0, 9.0)], frame=WHITE)
    for x in (x0 + 0.3, x1 - 0.3):
        wall_with(b, "z", x, P, z0 + P, z1, 0.4, 12.0, "#8a6a4a", (), (), frame=WHITE)
    for x in (70.0, 86.0):
        b.box([x, 6.2, z1 - 0.4], [0.8, 11.6, 0.8], WOOD_DARK)
    b.box([(x0 + x1) / 2.0, 12.3, (z0 + z1) / 2.0], [x1 - x0 + 2.0, 0.6, z1 - z0 + 2.0], "#7a7a80", material="metal")
    stamp(b, [B(0.0, 2.0, 0.6, 4.0, 3.0, 8.0, RED), B(0.0, 5.0, -2.0, 3.6, 3.4, 3.4, RED), C(0.0, 5.0, 3.6, 0.5, 3.4, 0.5, "#2a2a2a"),
              B(0.0, 8.4, -2.0, 4.2, 0.3, 4.0, "#2a2a2a"), M("disc", -2.35, 0.0, -2.4, 5.4, 5.4, 0.7, "#2a2a2a", turn=1),
              M("disc", 2.35, 0.0, -2.4, 5.4, 5.4, 0.7, "#2a2a2a", turn=1), M("disc", -2.2, 0.0, 3.6, 2.8, 2.8, 0.5, "#2a2a2a", turn=1),
              M("disc", 2.2, 0.0, 3.6, 2.8, 2.8, 0.5, "#2a2a2a", turn=1)], 66.0, -14.0, 0.4)
    stamp(b, [B(0.0, 0.0, 0.0, 6.0, 1.0, 1.0, "#5a5a62")] + [B(-2.4 + k * 1.6, 0.0, 1.0, 0.3, 1.6, 1.4, "#8a8a92") for k in range(4)],
          84.0, -20.0, 0.4)
    for x, z, key in ((92.0, -26.0, "fuel_can"), (96.0, -26.0, "spare_tyre"), (94.0, -10.0, "toolbox"),
                      (78.0, -26.0, "seed_sack"), (60.0, -26.0, "watering_can"), (96.0, -4.0, "wheelbarrow")):
        place(b, key, x, z, 0.4)
    # the grain store (the pen's walls; its door is the pen's)
    x0, x1, z0, z1 = STORE
    slab(b, rect(x0 + T, x1 - T, z0 + T, z1 - T), BF, BF, "#8a8478")
    wall_with(b, "x", z1 - 0.6, T, x0, x1, 0.0, 12.0, "#8a4a3a", [(73.0, 79.0, BF, BF + 9.0)], [(64.0, 68.0, 5.0, 8.0)],
              frame=WHITE, out=1)
    wall_with(b, "x", z0 + 0.6, T, x0, x1, 0.0, 12.0, "#8a4a3a", (), (), frame=WHITE)
    for x in (x0 + 0.6, x1 - 0.6):
        wall_with(b, "z", x, T, z0 + T, z1 - T, 0.0, 12.0, "#8a4a3a", (), (), frame=WHITE)
    slab(b, rect(x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 1.0), 12.8, 0.8, "#5a5a62")
    wall_sign(b, 76.0, 11.0, z1 + 0.35, 9.0, 1.4, sign_decal("GRAIN STORE", "#8a4a3a", WHITE, 6.4), "z+", "#8a4a3a")
    for x in (63.0, 89.0):
        for z in (-97.0, -84.0):
            b.box([x, BF + 1.5, z], [3.0, 3.0, 3.0], "#c8b890")
    # the well and the pump in the yard, the washing line's posts, the truck
    stamp(b, [C(0.0, 0.0, 0.0, 6.0, 3.0, 6.0, STONE), C(0.0, 3.0, 0.0, 5.0, 0.2, 5.0, "#2a3a4a"),
              B(-2.6, 3.0, 0.0, 0.5, 4.6, 0.5, WOOD), B(2.6, 3.0, 0.0, 0.5, 4.6, 0.5, WOOD),
              B(0.0, 7.6, 0.0, 7.0, 0.4, 4.0, "#5a5a62")], -30.0, -8.0, 0.0)
    stamp(b, [B(0.0, 0.0, 0.0, 1.2, 4.4, 1.2, "#3a5a8a"), B(0.0, 3.4, 0.9, 0.4, 0.4, 1.2, "#3a5a8a"),
              B(0.0, 0.0, 2.2, 3.0, 1.2, 2.0, WOOD)], 4.0, -14.0, 0.0)
    for x in (-50.0, -34.0):
        b.box([x, 4.5, 58.0], [0.5, 9.0, 0.5], WOOD_DARK)
    stamp(b, [B(0.0, 1.6, 0.0, 5.0, 2.6, 11.0, "#4a6a8a"), B(0.0, 4.2, -2.4, 4.6, 2.8, 4.0, "#4a6a8a"),
              B(0.0, 4.6, -0.38, 4.2, 2.0, 0.1, "#9ab8d8"), B(0.0, 4.2, 3.0, 4.8, 0.6, 5.0, "#3a4a5a")]
          + [M("disc", sx * 2.65, 0.0, dz, 3.0, 3.0, 0.4, "#1a1a1a", turn=1) for sx in (-1.0, 1.0) for dz in (-3.6, 3.6)],
          -40.0, 4.0, 0.0, 1)
    # fences: along the lane, round the pasture east of the barn
    fence(b, "z", -24.0, 30.0, 110.0)
    fence(b, "z", -8.0, 30.0, 110.0)
    fence(b, "x", -30.0, 44.0, 110.0, "#c8b8a0")
    # the cornfield maze: rows of corn taller than a jump, paths, the circle
    circle = (90.0, 64.0, 14.0)
    for k, x in enumerate(range(62, 119, 7)):
        cuts = sorted([40.0, 76.0] + [24.0 + ((k * 37) % 70)])
        z = 14.0
        for cut in cuts + [118.0]:
            a, c = z, min(cut, 118.0)
            pieces = [(a, c)]
            if abs(x - circle[0]) < circle[2]:
                half = math.sqrt(max(0.0, circle[2] ** 2 - (x - circle[0]) ** 2))
                pieces = [(p0, min(p1, circle[1] - half)) for p0, p1 in pieces] + \
                         [(max(p0, circle[1] + half), p1) for p0, p1 in pieces]
            for p0, p1 in pieces:
                if p1 - p0 > 2.0:
                    hh = 9.6 + (k % 3) * 0.6
                    b.box([float(x), hh / 2.0, (p0 + p1) / 2.0], [2.2, hh, p1 - p0], ("#5a8a3a", "#4a7a32", "#6a9a3a")[k % 3])
                    b.box([float(x), hh + 0.3, (p0 + p1) / 2.0], [1.4, 0.6, p1 - p0 - 0.6], "#d8c050")
            z = c + 5.0
    b.cyl([circle[0], 0.06, circle[1]], [circle[2] * 1.8, 0.12, circle[2] * 1.8], "#c8b060", collide=False)
    for x, z, key in ((65.0, 30.0, "scarecrow"), (101.0, 80.0, "scarecrow"), (77.0, 100.0, "pumpkin"),
                      (89.0, 20.0, "seed_sack"), (113.0, 50.0, "hay_bale"), (71.0, 58.0, "watering_can")):
        place(b, key, x, z, 0.0)
    # the pumpkin patch and its scarecrow, the orchard
    for k in range(14):
        x, z = -108.0 + (k % 7) * 6.0, 70.0 + (k // 7) * 14.0 + (k % 2) * 3.0
        place(b, "pumpkin", x, z, 0.0)
        b.box([x + 2.2, 0.06, z], [3.0, 0.12, 0.5], "#4a7a2a", collide=False)
    for x, z, key in ((-86.0, 104.0, "scarecrow"), (-74.0, 96.0, "hay_bale"), (-100.0, 108.0, "wheelbarrow"),
                      (-78.0, 76.0, "apple_basket"), (-64.0, 90.0, "watermelon")):
        place(b, key, x, z, 0.0)
    for x in (-110.0, -94.0, -78.0):
        for z in (-110.0, -90.0, -70.0, -50.0):
            stamp(b, tree(13.0 + (x + z) % 3, "#4a7a3a", "#c8282a"), x, z, 0.0)
    for x, z, key in ((-102.0, -100.0, "apple_basket"), (-86.0, -80.0, "step_ladder"), (-70.0, -60.0, "apple_basket"),
                      (-102.0, -60.0, "beehive"), (-90.0, -40.0, "wheelbarrow")):
        place(b, key, x, z, 0.0)
    for x, z in ((-60.0, 70.0), (20.0, 100.0), (-50.0, -20.0), (110.0, -60.0), (34.0, -100.0)):
        stamp(b, tree(15.0, "#3a6a3a"), x, z, 0.0)
    # a mailbox by the lane's gate, a sign
    stamp(b, [B(0.0, 0.0, 0.0, 0.4, 3.6, 0.4, WOOD_DARK), B(0.0, 3.6, 0.0, 1.2, 1.0, 2.0, RED)], -26.0, 112.0, 0.0)
    wall_sign(b, -16.0, 6.0, 114.0, 10.0, 2.0, sign_decal("BIG RED BARN FARM", RED, WHITE, 5.0), "z+", RED)
    for x in (-21.0, -11.0):
        b.box([x, 3.0, 114.0], [0.6, 6.0, 0.6], WOOD_DARK)


def _more(b: ArenaArea, rng: random.Random) -> None:
    """More of the farm: the cow paddock's fence, a haystack, the kitchen
    garden, a windbreak, troughs and barrels, bales by the barn doors."""
    fence(b, "x", 66.0, -64.0, -28.0)
    fence(b, "x", 100.0, -64.0, -28.0)
    fence(b, "z", -64.0, 66.0, 100.0)
    fence(b, "z", -28.0, 66.0, 100.0)
    b.box([-44.0, 0.9, 96.0], [8.0, 1.8, 2.4], "#7a7a80", material="metal")
    for w, y0, h in ((14.0, 0.0, 3.0), (10.0, 3.0, 3.0), (6.0, 6.0, 2.6)):
        b.box([30.0, y0 + h / 2.0, 100.0], [w, h, w * 0.8], HAY)
    for k in range(3):
        stamp(b, fx.raised_bed(10.0, 4.0), -96.0 + k * 13.0, -8.0, 0.0)
    for x in range(-116, 0, 12):
        stamp(b, [C(0.0, 0.0, 0.0, 1.2, 9.0, 1.2, "#5a4030"), S(0.0, 7.0, 0.0, 6.0, 9.0, 6.0, "#3a5a32")], float(x), -116.0, 0.0)
    b.box([BARN[1] + 3.0, 0.9, -60.0], [2.4, 1.8, 8.0], "#7a7a80", material="metal")
    stamp(b, fx.bench(6.0, wood=WOOD, iron=WOOD_DARK), -24.0, BARN[3] + 2.0, 0.0, 2)
    for x, z, key in ((14.0, -31.0, "hay_bale"), (17.5, -31.0, "hay_bale"), (-16.0, -31.0, "hay_bale"), (-44.0, -50.0, "wine_barrel"),
                      (44.0, -40.0, "milk_churn"), (46.0, -46.0, "milk_churn"), (-46.0, -66.0, "seed_sack"), (24.0, 34.0, "veg_crate"),
                      (-12.0, -24.0, "chicken"), (-26.0, 32.0, "chicken"), (2.0, 34.0, "watering_can"), (-60.0, -4.0, "garden_gnome"),
                      (-70.0, -8.0, "watering_can"), (-84.0, -14.0, "veg_crate"), (40.0, 60.0, "basket"),
                      (12.0, -20.0, "spare_tyre"), (-36.0, 44.0, "laundry_basket"), (36.0, 104.0, "hay_bale"), (24.0, 96.0, "seed_sack")):
        place(b, key, x, z, 0.0)


# ================================================================ moving things
def _rigs(b: ArenaArea) -> None:
    rig(b, "pp_weather", 0.0, 0.0, 0.0, weather="drizzle", wind=[0.8, 0.3])
    rig(b, "pp_clouds", 0.0, 0.0, 0.0, n=9, span=700.0, h=150.0, colour="#4a5450", a=0.6, speed=9.0)
    rig(b, "pp_birds", 80.0, 30.0, 60.0, bird="crow", n=6, r=30.0, speed=0.5)
    rig(b, "pp_birds", -80.0, 40.0, -70.0, bird="crow", n=4, r=24.0, speed=0.6)
    rig(b, "pp_smoke", -96.0, HT + 12.0, 10.0, colour="#a8a8a8", n=4, rise=2.0, size=2.0, a=0.3)
    rig(b, "farm_windmill", MILL[0], 31.0, MILL[1] + 3.8)
    rig(b, "farm_lightning", 0.0, 0.0, 0.0)
    rig(b, "farm_cows", 0.0, BF, 0.0, cows_xz=[[-35.0, -75.0, 0.0], [-25.0, -75.0, 0.2], [-15.0, -75.0, -0.1]])
    rig(b, "farm_cows", 0.0, 0.0, 0.0, cows_xz=[[-40.0, 80.0, 1.2], [-48.0, 92.0, 2.4], [-56.0, 74.0, -0.6]])
    rig(b, "farm_horses", 0.0, BF, 0.0, horses_xz=[[15.0, -75.0, 0.0], [25.0, -75.0, 0.1], [35.0, -75.0, -0.1]])
    rig(b, "farm_pigs", 23.0, 0.12, 22.0, n=4)
    for x, z, n in ((-6.0, 26.0, 5), (-20.0, -20.0, 4), (-60.0, 56.0, 3)):
        rig(b, "farm_chickens", x, 0.0, z, n=n)
    rig(b, "farm_chickens", -6.0, COOP_F, 14.0, n=3, roost=1)
    rig(b, "farm_ducks", 54.0, -0.5, 66.0, n=5)
    rig(b, "farm_tractor", 0.0, 0.0, 0.0, route_path=[(56.0, 0.0, 10.0), (116.0, 0.0, 10.0), (116.0, 0.0, 116.0),
                                                        (56.0, 0.0, 116.0), (56.0, 0.0, 10.0)])
    rig(b, "farm_scarecrow", 90.0, 0.0, 64.0)
    for x, z in ((12.0, 10.0), (-24.0, 60.0), (-8.0, 90.0), (34.0, 30.0)):
        rig(b, "farm_crows", x, 3.0, z, n=3)
    rig(b, "farm_laundry", -42.0, 8.4, 58.0, span=16.0)
    rig(b, "farm_grandma", -74.0, HF, 44.0)
    rig(b, "farm_dog", -40.0, 0.0, 30.0)
    rig(b, "farm_weathervane", 0.0, 42.0, -59.0)
    rig(b, "farm_weathervane", -82.0, HT + 12.0, 21.0)
    for sx in (-1.0, 1.0):
        rig(b, "farm_hoist", sx * 43.5, LOFT + 9.0, -73.0)
    rig(b, "farm_kittens", 30.0, LOFT + 6.0, -74.0)
    rig(b, "farm_slippers", -44.0, CELLAR_Y, 12.0)
    rig(b, "farm_ufo", 90.0, 0.0, 64.0)
    rig(b, "farm_swing", 0.0, EAVES - 0.6, -70.0)
    rig(b, "farm_farmer", -12.0, BF, -58.0, job="pitch", yaw=math.pi)
    rig(b, "farm_farmer", -4.0, 0.0, 30.0, job="feed", yaw=0.4)
    # the apple picker under the orchard's corner tree (at -78, -90), facing it
    rig(b, "farm_farmer", -75.0, 0.0, -91.6, job="pick", yaw=-1.08)


# ================================================================ the pen
def _pen(b: ArenaArea) -> None:
    pen_door(b, "x", STORE[3] - 0.6, 73.0, 79.0, BF, BF + 9.0, T, "#6a4a2a", decal="panels")


# ================================================================ the meta
def _meta(b: ArenaArea) -> None:
    spots = Spots(b)
    for x, y, z in ((-20.0, 0.0, 0.0), (0.0, BF, -46.0), (-90.0, HF, 16.0), (-70.0, HU, 20.0), (20.0, 0.0, 40.0),
                    (-40.0, 0.0, 70.0), (80.0, 0.4, -14.0), (-90.0, 0.0, -60.0), (90.0, 0.0, 64.0), (-16.0, 0.0, 100.0),
                    (-4.0, LOFT, -68.0), (40.0, 0.0, 96.0)):
        b.team_spawn("props", x, y + 0.6, z, yaw=math.pi)
    for x in (68.0, 73.0, 79.0, 84.0):
        for z in (-93.0, -88.5):
            b.team_spawn("hunters", x, BF + 0.6, z, yaw=0.0)
    b.mark("pen", 76.0, BF + 0.6, -90.0, r=12.0)
    hides = [
        # the barn: the stalls, the threshing floor, the loft
        (BF, -34.0, -70.0), (BF, -5.0, -70.0), (BF, 5.0, -70.0), (BF, 34.0, -70.0), (BF, -26.0, -46.0),
        (BF, 26.0, -46.0), (BF, 0.0, -40.0), (BF, -36.0, -38.0), (BF, 36.0, -40.0), (LOFT, -34.0, -78.0),
        (LOFT, -4.0, -74.0), (LOFT, 34.0, -78.0), (LOFT, 8.0, -66.0), (LOFT + 2.0, -24.0, -74.0), (LOFT + 4.0, 23.0, -73.0),
        # the farmhouse, the cellar
        (HF, -98.0, 14.0), (HF, -88.0, 34.0), (HF, -76.0, 26.0), (HF, -64.0, 8.0), (HU, -98.0, 12.0), (HU, -88.0, 24.0),
        (HU, -66.0, 10.0), (HF, -96.0, 44.0), (HF, -64.0, 46.0), (CELLAR_Y, -40.0, 14.0),
        (CELLAR_Y, -48.0, 20.0),
        # the coop, the sty, the shed, the store's lee, the pond
        (COOP_F, -6.0, 12.0), (0.0, 22.0, 24.0), (0.4, 62.0, -24.0), (0.4, 76.0, -24.0), (0.4, 94.0, -18.0),
        (0.4, 90.0, -4.0), (0.0, 32.0, 46.0), (0.0, 78.0, 66.0), (0.6, 52.0, 82.0),
        # the yard, the fields
        (0.0, -34.0, -2.0), (0.0, 0.0, -20.0), (0.0, -50.0, 40.0), (0.0, -20.0, 70.0), (0.0, -10.0, 40.0),
        (0.0, 65.5, 22.0), (0.0, 79.5, 50.0), (0.0, 84.0, 64.0), (0.0, 107.5, 34.0), (0.0, 30.0, 70.0),
        (0.0, -96.0, 80.0), (0.0, -80.0, 100.0), (0.0, -110.0, 110.0), (0.0, -100.0, -80.0), (0.0, -84.0, -100.0),
        (0.0, -70.0, -76.0), (0.0, 60.0, -50.0), (0.0, 100.0, -50.0), (0.0, 104.0, -110.0), (0.0, 30.0, -110.0),
        (0.0, -40.0, -110.0), (0.0, 44.0, 112.0),
    ]
    for level, x, z in hides:
        spots.mark("hide", level, x, z)
    searches = [
        (BF, 0.0, -48.0, "the barn"), (LOFT, 0.0, -70.0, "the hayloft"), (BF, -30.0, -72.0, "the cow stalls"),
        (HF, -90.0, 22.0, "the parlour"), (HF, -70.0, 26.0, "the kitchen"), (HU, -80.0, 30.0, "upstairs"),
        (CELLAR_Y, -44.0, 16.0, "the storm cellar"), (COOP_F, -6.0, 14.0, "the chicken coop"), (0.0, 23.0, 34.0, "the pigsty"),
        (0.4, 78.0, -16.0, "the tractor shed"), (0.0, -20.0, 0.0, "the yard"), (0.0, 89.0, 46.0, "the cornfield"),
        (0.0, 90.0, 64.0, "the crop circle"), (0.0, -88.0, 90.0, "the pumpkin patch"), (0.0, -94.0, -80.0, "the orchard"),
        (0.0, 56.0, 50.0, "the pond"), (0.0, -16.0, 64.0, "the windmill"),
    ]
    for level, x, z, name in searches:
        spots.mark("search", level, x, z, name=name)
        b.landmark(x, z, name)
    b.camera(-10.0, 30.0, 40.0, 0.0, 10.0, -50.0)
    b.camera(60.0, 26.0, 110.0, 90.0, 4.0, 60.0)
    b.camera(-40.0, 14.0, 70.0, -82.0, 8.0, 30.0)
    b.extra.update({"accent": "#a8282a", "twist": "twister", "pen_key": "pen", "round_seconds": 250.0,
                    "twister_tracks": [[b.at(*pt) for pt in track] for track in TRACKS]})
    if spots.dropped:
        b.extra["dropped_spots"] = [list(d) for d in spots.dropped]


def build(b: ArenaArea) -> None:
    rng = random.Random(1939)
    _ground(b, rng)
    _barn(b)
    _house(b)
    _farm(b, rng)
    _more(b, rng)
    _pen(b)
    _rigs(b)
    _meta(b)
    cat.finish(b, "hay_bale")
