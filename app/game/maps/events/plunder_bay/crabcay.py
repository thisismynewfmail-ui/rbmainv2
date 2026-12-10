"""Crab Cay: a coral cay at the golden hour, the sun going down over the
bay, the sand pink, the sea turquoise -- and every red crab in the world
living on it.  Behind, a plateau of rainforest in three ledges, honeycombed
with crab burrows and spiked with limestone pinnacles, the rangers' post on
top; across the middle the Crab Road from pier to pier, with crab fences
along it, crab bridges over it and signs telling everybody to give way;
south of it the Crab King's Shell -- a spiral shell as big as a house on a
coral platform, the idol inside it -- and the beach, its tide pools and its
limestone shelf full of blowholes.

On either wing the same: a crab-watchers' boardwalk on stilts down from the
plateau with a lookout over the road, the crabbers' village of stilt huts
(pots stacked, nets drying, the boiling pot), a midden of old shells,
outcrops of white limestone and pandanus trees.

Layout (north is -z; the Scarlet Corsairs' ship off the west shore, the
Azure Buccaneers' off the east)::

    z -104   ====== limestone cliffs ======
    z  -84   [the plateau: rainforest, burrows, pinnacles, the rangers' post]
    z  -62   ---- the plateau's foot ---- boardwalks down either side
    z  -17   ===================== THE CRAB ROAD =====================
   SCARLET   midden   village          ( THE CRAB KING'S SHELL )       village  midden   BLUE
    QUEEN    boardwalk                                                         boardwalk MARLIN
    z   60   tide pools     the blowhole shelf         the blowhole shelf    tide pools
    z   92   beach ~~~~~~~~~~~~~~~~~~~~~~~~~ the bay ~~~~~~~~~~~~~~~~~~~~~~~~~ beach

The halves are mirror images.

The twist is the crab tide (``extra["twist"] = "crabs"``,
app/game/worlds/plunder_twists.py): the migration pours off the plateau and
sweeps the island to the sea, a band of crabs across the whole of it --
nipping and slowing anybody on the ground, snatching what they carry and
carrying anything loose off towards the sea.  Anything a step up is out of
their way (``perch`` marks: the boardwalks, the porches, the rocks, the
shell's platform).
"""
from __future__ import annotations

import math
import random

from ..calamity_coast.town import skirt
from ..kit import ArenaArea, backdrop, building, rect, slab
from .common import (IRON, PLANK, ROPE, SAND_WET, SEA_TOP, SEABED, SHIP_X, SHORE_X, TIMBER, Isle, galleon)
from .wilds import (Keep, boulder, bush, channel, clumps, crate, fern, lamp, lumps, mound, sign, stairs,
                    stilt_hut, tiers)

HALF = (170.0, 120.0)
SKY = {"top": "#4a5aa0", "horizon": "#ffb070", "sun": [-0.8, 0.2, 0.35], "clouds": 0.5, "tint": "#ffe0c0"}
AMBIENT = "#dcbca4"
GROUND = "#74aa48"
FOG = 660.0

TURF = "#74aa48"
TURF2 = "#80b452"
TURF3 = "#8cbe5c"
SAND = "#f2dcc4"
SAND2 = "#ead0b4"
LIME = ("#d8d0bc", "#c8bea8", "#e2dac8", "#b8ae98")
CORAL = "#e89a8a"
CORAL2 = "#f0b4a0"
ROAD = "#e8dcc8"
FENCE = "#f4f0e8"
RED = "#d8301e"
ORANGE = "#ff6a2a"
SHELL = "#f4e8d0"
SHELL_BAND = "#e8884a"
SHELL_PINK = "#f8c8b0"
RANGER = "#4a6a3a"
JUNGLE = ("#2e7a2a", "#3a8a34", "#46963c")
HUT = "#b88a5a"
THATCH = "#c8a85a"
WATER = "#2aa8b8"

NORTH = -104.0
SOUTH = 92.0
ROAD_Z = (-22.0, -12.0)
P1 = (-100.0, 100.0, NORTH, -62.0)              # the plateau's ledges
P2 = (-88.0, 88.0, NORTH, -72.0)
P3 = [(-74.0, -40.0, NORTH, -84.0), (40.0, 74.0, NORTH, -84.0), (-14.0, 14.0, NORTH, -82.0)]
PLAT1 = (-22.0, 22.0, 20.0, 52.0)               # the shell's coral platform
PLAT2 = (-17.0, 17.0, 24.0, 48.0)
PLAT_Y = (1.5, 3.0)
SHELL_ROOM = (-9.0, 9.0, 27.0, 45.0)
SHELL_H = 9.0
# the east wing (the west is its mirror)
WALK_N = (58.0, 64.0, -62.0, -30.0)             # the boardwalk, north of the road
LOOK = (64.0, 78.0, -50.0, -36.0)
WALK_S = (58.0, 64.0, -6.0, 40.0)               # and south of it
WALK_E = (64.0, 74.0, 34.0, 40.0)
WALK_Y = 2.0
HUTS = (((84.0, 96.0, 4.0, 14.0), "x-"), ((88.0, 100.0, 46.0, 56.0), "z-"), ((74.0, 84.0, 46.0, 56.0), "z-"))
HUT_Y = 3.0
TIDE = [(18.0, 32.0, 64.0, 74.0), (78.0, 90.0, 58.0, 68.0)]
SHELF = (36.0, 56.0, 78.0, 90.0)
SHELF_Y = 1.6
MIDDEN = (86.0, -4.0)
ROCKS = ((46.0, -44.0, 8.0, 7.0), (98.0, -44.0, 7.0, 9.0), (46.0, 12.0, 9.0, 8.0), (102.0, 24.0, 7.0, 8.0),
         (40.0, 62.0, 8.0, 7.0))


def _m(r):
    x0, x1, z0, z1 = r
    return (-x1, -x0, z0, z1)


def _both(r):
    return [r, _m(r)]


# ================================================================ the land
def _land(isle: Isle) -> None:
    b = isle.b
    hx, hz = HALF
    m = b.margin
    west = (-hx - m, -SHORE_X, -hz - m, hz + m)
    east = (SHORE_X, hx + m, -hz - m, hz + m)
    south = (-SHORE_X, SHORE_X, SOUTH, hz + m)
    pools = TIDE + [_m(r) for r in TIDE]
    isle.land(TURF, holes=[west, east, south] + pools, soil="#6a5040")
    for area in (west, east, south):
        slab(b, area, SEABED, 3.0, SAND_WET, studs=True)
    for k, top in enumerate((-1.0, -2.0)):
        colour = SAND if k == 0 else SAND_WET
        for sgn in (-1.0, 1.0):
            xa, xb = sorted((sgn * (SHORE_X + 3.0 * k), sgn * (SHORE_X + 3.0 * (k + 1))))
            b.box([(xa + xb) / 2.0, (SEABED + top) / 2.0, (NORTH + SOUTH + 6.0) / 2.0],
                  [xb - xa, top - SEABED, SOUTH + 6.0 - NORTH], colour, studs=True)
        za, zb = SOUTH + 3.0 * k, SOUTH + 3.0 * (k + 1)
        b.box([0.0, (SEABED + top) / 2.0, (za + zb) / 2.0], [2 * SHORE_X, top - SEABED, zb - za], colour,
              studs=True)
    for area in ((-hx, -SHORE_X, -hz, hz), (SHORE_X, hx, -hz, hz), (-SHORE_X, SHORE_X, SOUTH, hz)):
        isle.water(area, SEABED, colour=WATER, alpha=0.58)
    for x0, x1, z0, z1 in ((-hx - m - 300.0, -hx - m, -hz - m - 300.0, hz + m + 300.0),
                           (hx + m, hx + m + 300.0, -hz - m - 300.0, hz + m + 300.0),
                           (-hx - m, hx + m, hz + m, hz + m + 300.0)):
        b.box([(x0 + x1) / 2.0, (SEABED - 6.0 + SEA_TOP) / 2.0, (z0 + z1) / 2.0],
              [x1 - x0, SEA_TOP - SEABED + 6.0, z1 - z0], "#2a7aa0", material="glass", alpha=0.6,
              collide=False)
    # the tide pools: a sandy bed a little under the sea's level, water over it
    channel(isle, pools, -1.6, "#c8b090", WATER, alpha=0.55)
    # ground covers: the road, the beaches, sand round the pools
    s = isle.s
    keep = [P1, PLAT1, (-8.0, 8.0, 12.0, 20.0)] + pools
    for r in (WALK_N, LOOK, WALK_S, WALK_E, SHELF, (56.0, 66.0, -30.0, -24.0), (56.0, 66.0, -10.0, -4.0)):
        keep += _both(r)
    for r, door in HUTS:
        keep += _both((r[0] - 6.0, r[1] + 6.0, r[2] - 6.0, r[3] + 6.0))
    for x, z, w, d in ROCKS:
        keep += _both((x - w / 2.0, x + w / 2.0, z - d / 2.0, z + d / 2.0))
    keep += _both((MIDDEN[0] - 6.0, MIDDEN[0] + 6.0, MIDDEN[1] - 5.0, MIDDEN[1] + 5.0))
    for r in keep:
        s.reserve(r)
    s.lay(rect(-SHORE_X, SHORE_X, ROAD_Z[0], ROAD_Z[1]), 0.08, ROAD)
    for x0, x1, z0, z1 in ((-SHORE_X, -102.0, P1[3], SOUTH), (102.0, SHORE_X, P1[3], SOUTH),
                           (-102.0, 102.0, 58.0, SOUTH)):
        s.lay(rect(x0, x1, z0, z1), 0.1, SAND)
    for sgn in (-1.0, 1.0):
        for x0, x1, z0, z1, colour in ((14.0, 36.0, 60.0, 78.0, SAND2), (74.0, 94.0, 54.0, 72.0, SAND2),
                                       (66.0, 106.0, 0.0, 20.0, "#c8a878")):
            xa, xb = sorted((sgn * x0, sgn * x1))
            s.lay(rect(xa, xb, z0, z1), 0.06, colour)
        def X(x: float, sgn: float = sgn) -> float:
            return sgn * x
        isle.trail([(X(22.0), -10.0), (X(22.0), 14.0)], colour=ROAD, width=5.0)
        isle.trail([(X(30.0), -12.0), (X(30.0), -6.0), (X(52.0), -6.0)], colour=ROAD, width=4.0)
        isle.trail([(X(68.0), -6.0), (X(68.0), 28.0)], colour="#d8c4a8", width=4.0)


# =============================================================== the edges
def _edges(isle: Isle) -> None:
    b = isle.b
    hx, hz = HALF
    rng = isle.rng
    m = b.margin
    isle.cliffs("x", -SHORE_X, SHORE_X, -hz - m, NORTH, 22.0, LIME, green="#4a8a3a", recess=0.0, step=14.0)
    for sgn in (-1.0, 1.0):
        a0, a1 = sorted((sgn * SHORE_X, sgn * (hx + m)))
        isle.cliffs("x", a0, a1, -hz - m, NORTH, 30.0, LIME, base=SEABED, green="#4a8a3a", step=14.5,
                    recess=0.0)
        b.box([sgn * (hx + m / 2.0), (SEABED + 6.0) / 2.0, (NORTH + hz + m) / 2.0],
              [m, 6.0 - SEABED, hz + m - NORTH], LIME[3])
    b.box([0.0, (SEABED + 6.0) / 2.0, hz + m / 2.0], [2 * hx, 6.0 - SEABED, m], LIME[3])
    for k in range(18):
        z = NORTH + (k + 0.5) * (hz + m - NORTH) / 18.0
        for sgn in (-1.0, 1.0):
            b.box([sgn * (hx + m / 2.0) + rng.uniform(-1.0, 1.0), 6.0 + 1.0 + (k % 3) * 0.4, z],
                  [m - 2.0 - (k % 2) * 0.6, 2.0 + (k % 3) * 0.8, (hz + m - NORTH) / 18.0 - 2.0],
                  (CORAL, LIME[0], CORAL2)[k % 3])
    for k in range(18):
        x = -hx + (k + 0.5) * 2 * hx / 18.0
        b.box([x, 6.0 + 1.0 + (k % 3) * 0.4, hz + m / 2.0 + rng.uniform(-1.0, 1.0)],
              [2 * hx / 18.0 - 2.0, 2.0 + (k % 3) * 0.8, m - 2.0 - (k % 2) * 0.6],
              (LIME[1], CORAL, LIME[0])[k % 3])
    skirt(b, hx, hz, "#2a6a7a", top=SEABED - 3.05)
    backdrop(b, "hills", 14.0, rng, sides=("z-",), colours=["#3a6a3a", "#2e5a32", "#4a7a4a"], depth=160.0)


# ============================================================ the plateau
def _plateau(isle: Isle) -> None:
    """The rainforest plateau: three ledges of jungle floor, stairs down
    its face, burrows everywhere, limestone pinnacles, the rangers' post on
    the top ledge with its flag and its bell."""
    b = isle.b
    rng = isle.rng
    tiers(isle, P1, (2.0,), (TURF2,))
    tiers(isle, P2, (4.0,), (TURF3,), base=2.0)
    for r in P3:
        tiers(isle, r, (6.0,), ("#8cc462",), base=4.0)
    for sgn in (-1.0, 1.0):
        # stairs down the face, and up the ledges
        stairs(isle, "z", -56.0, P1[3], sgn * 18.0 - 4.0, sgn * 18.0 + 4.0, 0.0, 2.0, LIME[1], rise=1.0)
        stairs(isle, "z", -66.0, P2[3], sgn * 48.0 - 4.0, sgn * 48.0 + 4.0, 2.0, 4.0, LIME[1], rise=1.0)
        stairs(isle, "z", -80.0, P3[1][3], sgn * 57.0 - 4.0, sgn * 57.0 + 4.0, 4.0, 6.0, LIME[1], rise=1.0)
        stairs(isle, "x", sgn * 92.0, sgn * 88.0, -82.0, -76.0, 2.0, 4.0, LIME[1], rise=1.0)
        # limestone pinnacles: stacks of white rock tapering up
        for k, (x, z, w, h, y) in enumerate(((80.0, -90.0, 3.0, 14.0, 4.0), (32.0, -88.0, 2.6, 11.0, 4.0),
                                             (68.0, -64.5, 2.2, 7.0, 2.0), (94.0, -66.0, 2.4, 9.0, 2.0),
                                             (24.0, -78.0, 2.8, 10.0, 4.0))):
            X = sgn * x
            for j in range(4):
                ww = w * (1.0 - j * 0.2)
                hh = h / 4.0
                b.box([X + (j % 2) * 0.2 * sgn, y + hh * j + hh / 2.0, z], [ww, hh, ww * 0.9], LIME[(j + k) % 4])
        # burrows on the ledges: dark mouths in the turf
        for k, (x, z, y) in enumerate(((30.0, -66.0, 2.0), (52.0, -76.0, 4.0), (86.0, -70.0, 2.0),
                                       (64.0, -90.0, 6.0), (20.0, -92.0, 4.0), (84.0, -96.0, 4.0))):
            b.cyl([sgn * x, y + 0.03, z], [2.4, 0.06, 1.8], "#2a1a12", collide=False)
            b.cyl([sgn * x, y + 0.02, z], [3.4, 0.04, 2.6], "#8a6a4a", collide=False)
        # jungle on the ledges
        for k, (x, z, y, sz) in enumerate(((40.0, -68.0, 2.0, 3.6), (92.0, -78.0, 4.0, 4.2), (60.0, -98.0, 6.0, 4.0),
                                           (28.0, -86.0, 4.0, 3.4), (76.0, -76.0, 4.0, 3.0))):
            bush(isle, sgn * x, z, sz, JUNGLE, y=y)
        isle.palm(sgn * 84.0, -64.0, y=2.0, h=13.0)
        isle.palm(sgn * 36.0, -96.0, y=4.0, h=15.0)
        # the rainforest: tall trees on buttress roots, a high canopy
        for k, (x, z, y, h) in enumerate(((26.0, -100.0, 4.0, 18.0), (46.0, -78.0, 4.0, 16.0), (66.0, -96.0, 6.0, 17.0),
                                          (90.0, -96.0, 4.0, 15.0), (72.0, -70.0, 2.0, 14.0), (96.0, -72.0, 2.0, 15.0),
                                          (14.0, -70.0, 2.0, 14.0), (40.0, -94.0, 4.0, 16.0))):
            _tree(isle, sgn * x, z, y, h, k)
        isle.loot(sgn * 57.0, 6.0, -96.0, "any", "the top of the plateau")
        isle.dig(sgn * 76.0, 4.0, -82.0, "the plateau")
        b.mark("perch", sgn * 30.0, 2.0, -70.0)
        b.mark("perch", sgn * 80.0, 2.0, -68.0)
    # the rangers' post on the top ledge: a hut, the flag, the bell
    building(b, rect(-8.0, 8.0, -94.0, -86.0), 6.0, 7.0, "#e8e0cc", t=0.6, roof_colour=RANGER, roof_t=0.5,
             floor_colour=PLANK, doors={"z+": [(-2.0, 2.0, 11.4)]}, lights="#ffd890", studs_roof=False)
    b.box([0.0, 6.0 + 7.0 + 0.8, -90.0], [18.0, 0.6, 10.0], RANGER)
    sign(isle, 4.5, -83.5, "CRAB RANGERS", face="z+", y=6.0, board=RANGER, ink=FENCE, w=6.0, h=2.0, post_h=3.4)
    isle.flag(11.0, -92.0, 6.0, RED, h=11.0, skull=False)
    b.cyl([-11.0, 6.0 + 3.0, -90.0], [0.6, 6.0, 0.6], TIMBER)
    b.box([-11.0, 6.0 + 6.2, -90.0], [3.0, 0.4, 1.2], TIMBER)
    b.cone([-11.0, 6.0 + 5.3, -90.0], [1.8, 1.6, 1.8], "#c8a040", material="metal", collide=False)
    isle.loot(-4.0, 6.0, -84.0, "gem", "the rangers' post")
    b.landmark(0.0, -95.0, "the rangers' post")
    b.landmark(0.0, -76.0, "the plateau")


def _tree(isle: Isle, x: float, z: float, y: float, h: float, k: int) -> None:
    """A rainforest tree: a pale trunk on buttress roots, a crown of leaves
    in two layers high overhead, a liana or two hanging."""
    b = isle.b
    b.cyl([x, y + h / 2.0, z], [2.0, h, 2.0], ("#a89a7a", "#9a8a6a", "#b0a282")[k % 3])
    for j in range(4):
        a = j * math.pi / 2.0 + 0.4 + k
        b.box([x + math.sin(a) * 1.5, y + 0.7, z + math.cos(a) * 1.5], [0.6 if j % 2 else 2.2, 1.4,
                                                                         2.2 if j % 2 else 0.6], "#8a7a5a")
    for j in range(3):
        a = j * math.tau / 3.0 + k
        b.sphere([x + math.sin(a) * 3.4, y + h + 0.6, z + math.cos(a) * 3.4], [8.0, 3.6, 8.0], JUNGLE[(j + k) % 3],
                 collide=False)
    b.sphere([x, y + h + 2.4, z], [9.0, 4.0, 9.0], JUNGLE[(k + 1) % 3], collide=False)
    b.box([x + 1.6, y + h - 5.4, z], [0.24, 10.0, 0.24], "#3a7a2e", collide=False)


# ============================================================ the crab road
def _road(isle: Isle) -> None:
    """The Crab Road: crab fences along both sides with gaps to cross at,
    crab bridges arching over it, the signs."""
    b = isle.b
    z0, z1 = ROAD_Z
    for zz in (z0 - 0.6, z1 + 0.6):
        x = -96.0
        while x < 96.0:
            xa, xb = x, min(96.0, x + 10.0)
            if not (abs((xa + xb) / 2.0) < 6.0):
                b.box([(xa + xb) / 2.0, 0.5, zz], [xb - xa, 1.0, 0.5], FENCE)
                b.box([(xa + xb) / 2.0, 1.06, zz], [xb - xa, 0.12, 0.6], RED, collide=False)
            x += 14.0
    for sgn in (-1.0, 1.0):
        # the crab bridges: posts either side, a mesh deck arching overhead
        for x in (sgn * 30.0, sgn * 76.0):
            for zz in (z0 - 1.4, z1 + 1.4):
                b.cyl([x - 1.6, 4.5, zz], [0.7, 9.0, 0.7], FENCE)
                b.cyl([x + 1.6, 4.5, zz], [0.7, 9.0, 0.7], FENCE)
            b.box([x, 8.6, (z0 + z1) / 2.0], [3.9, 0.3, z1 - z0 + 3.5], "#7a8a7a", collide=False, decal="netting")
            b.box([x, 9.2, (z0 + z1) / 2.0], [0.3, 1.0, z1 - z0 + 3.5], FENCE, collide=False)
            b.box([x, 8.2, z1 + 1.8], [3.0, 0.9, 0.15], RED, collide=False)
        sign(isle, sgn * 104.0, z0 - 3.0, "CRAB CROSSING", face="z+", board="#f4d040", ink="#1a1a1a", w=5.0, h=2.4)
        sign(isle, sgn * 50.0, z1 + 3.4, "GIVE WAY TO CRABS", face="z+", board=FENCE, ink=RED, w=5.4, h=2.2)
        # a rangers' barrier, striped, swung up
        b.box([sgn * 96.0, 1.2, z1 + 1.6], [0.8, 2.4, 0.8], FENCE)
        b.box([sgn * 96.0, 4.2, z1 + 1.6], [0.4, 4.0, 0.4], RED, collide=False)
        b.box([sgn * 96.0, 5.4, z1 + 1.6], [0.42, 0.8, 0.42], FENCE, collide=False)
    b.landmark(0.0, -17.0, "the Crab Road")


# ======================================================== the crab king's shell
def _shell(isle: Isle) -> None:
    """The Crab King's Shell: a spiral shell as big as a house lying on a
    coral platform, its mouth to the road; inside, pearl lamps and the
    idol's altar.  Stairs up the platform, coral heads round it, and the
    spire of the shell winding up into the sunset."""
    b = isle.b
    tiers(isle, PLAT1, (PLAT_Y[0],), (CORAL,))
    tiers(isle, PLAT2, (PLAT_Y[1],), (CORAL2,), base=PLAT_Y[0])
    stairs(isle, "z", 14.0, PLAT1[2], -6.0, 6.0, 0.0, PLAT_Y[0], CORAL, rise=0.75)
    stairs(isle, "z", PLAT1[2] + 1.0, PLAT2[2], -6.0, 6.0, PLAT_Y[0], PLAT_Y[1], CORAL2, rise=0.75)
    x0, x1, z0, z1 = SHELL_ROOM
    y = PLAT_Y[1]
    building(b, SHELL_ROOM, y, SHELL_H, SHELL, t=0.8, roof_colour=SHELL_PINK, roof_t=0.6, floor_colour="#f8e8d8",
             doors={"z-": [(-3.4, 3.4, y + 7.0)]}, lights="#ffe8f0", studs_roof=False)
    # the bands round the shell, the lip of its mouth
    for k in range(3):
        yy = y + 2.0 + k * 2.6
        for sx in (-1.0, 1.0):
            b.box([sx * (x1 + 0.06), yy, (z0 + z1) / 2.0], [0.12, 0.8, z1 - z0], SHELL_BAND, collide=False)
        b.box([0.0, yy, z1 + 0.06], [x1 - x0, 0.8, 0.12], SHELL_BAND, collide=False)
    for sx in (-1.0, 1.0):
        b.box([sx * 5.6, y + 4.0, z0 - 0.06], [4.4, 8.0, 0.12], SHELL_PINK, collide=False)
    b.box([0.0, y + 8.4, z0 - 0.06], [6.8, 1.0, 0.12], SHELL_PINK, collide=False)
    # the spire: whorls winding up off the roof, smaller each turn
    top = y + SHELL_H + 0.6
    for k in range(9):
        a = k * 1.25
        r = 6.6 - k * 0.66
        off = 2.4 - k * 0.22
        cx, cz = math.sin(a) * off, 36.0 + math.cos(a) * off
        b.cyl([cx, top + k * 2.0 + 1.025, cz], [r * 1.6, 2.05, r * 1.6], SHELL_PINK)
        b.cyl([cx, top + k * 2.0 + 1.0, cz], [r * 2.0, 2.3, r * 2.0], SHELL if k % 2 == 0 else SHELL_BAND,
              collide=False, r=[0.18 * math.cos(a), 0.0, 0.18 * math.sin(a)])
    b.cone([0.2, top + 18.0 + 1.6, 36.0], [2.4, 3.2, 2.4], SHELL_PINK)
    # ribs down the shell's flanks, the lip round its mouth
    for sx in (-1.0, 1.0):
        for k in range(4):
            zz = z0 + 3.0 + k * 4.0
            b.box([sx * (x1 + 0.25), y + 4.5, zz], [0.5, 8.6, 0.8], SHELL_PINK)
    for sx in (-1.0, 1.0):
        b.box([sx * 4.1, y + 3.6, z0 - 0.4], [1.4, 7.2, 0.8], CORAL2)
        b.box([sx * 2.9, y + 7.7, z0 - 0.4], [1.0, 1.0, 0.8], CORAL2)
    b.box([0.0, y + 8.7, z0 - 0.4], [9.6, 1.0, 0.8], CORAL2)
    # inside: pearl lamps on the walls, the idol on its altar
    for sx in (-1.0, 1.0):
        for zz in (31.0, 41.0):
            b.box([sx * (x1 - 0.8 - 0.25), y + 4.2, zz], [0.5, 1.0, 1.0], "#fff0f8", material="neon", collide=False)
    isle.idol(0.0, y + 0.4, 38.5, colour=CORAL2)
    isle.loot(-5.4, y + 0.4, 31.0, "gem", "inside the Crab King's Shell")
    isle.loot(5.4, y + 0.4, 31.0, "bar", "inside the Crab King's Shell")
    # coral heads and anemones round the platform
    for sx in (-1.0, 1.0):
        for k, (x, z) in enumerate(((19.0, 25.0), (19.5, 46.0), (13.0, 50.5))):
            b.sphere([sx * x, PLAT_Y[0] + 0.9, z], [2.4, 1.8, 2.4], (CORAL, "#c86a9a", ORANGE)[k])
        b.mark("perch", sx * 15.0, PLAT_Y[1], 34.0)
        isle.loot(sx * 19.0, PLAT_Y[0], 36.0, "any", "the Crab King's platform")
    b.rig("crabcay_king", 0.0, PLAT_Y[1], 46.6, w=20.0)
    b.landmark(0.0, 36.0, "the Crab King's Shell")


# ================================================================ the south
def _beach(isle: Isle) -> None:
    """The beach: tide pools with anemones, the limestone shelf with its
    blowholes, palms and the boats drawn up."""
    b = isle.b
    rng = isle.rng
    for sgn in (-1.0, 1.0):
        x0, x1 = sorted((sgn * SHELF[0], sgn * SHELF[1]))
        tiers(isle, (x0, x1, SHELF[2], SHELF[3]), (SHELF_Y,), (LIME[0],))
        for k, (dx, dz) in enumerate(((4.0, 3.0), (12.0, 7.0), (16.0, 2.5))):
            x = sgn * (SHELF[0] + dx)
            b.cyl([x, SHELF_Y + 0.03, SHELF[2] + dz], [1.8, 0.06, 1.8], "#2a3a3a", collide=False)
            b.rig("crabcay_blowhole", x, SHELF_Y + 0.05, SHELF[2] + dz, h=12.0 + k * 3.0, seed=sgn * 3.0 + k)
        b.mark("perch", sgn * 46.0, SHELF_Y, 84.0)
        isle.loot(sgn * 52.0, SHELF_Y, 86.5, "any", "the blowhole shelf")
        for k, r in enumerate(TIDE):
            rr = r if sgn > 0 else _m(r)
            cx, cz = (rr[0] + rr[1]) / 2.0, (rr[2] + rr[3]) / 2.0
            for j in range(6):
                a = j * math.tau / 6.0 + 0.3
                boulder(isle, cx + math.sin(a) * ((rr[1] - rr[0]) / 2.0 + 2.2),
                        cz + math.cos(a) * ((rr[3] - rr[2]) / 2.0 + 2.2), 1.8, (LIME[1], LIME[3]), seed=j)
            b.rig("crabcay_tidepool", cx, -1.55, cz, w=rr[1] - rr[0] - 2.0, d=rr[3] - rr[2] - 2.0, seed=sgn + k)
            isle.loot(cx, -1.6, cz, "gem", "the tide pool")
        for x, z in ((24.0, 88.0), (64.0, 86.0), (96.0, 84.0), (106.0, 40.0), (106.0, 70.0), (106.0, -40.0)):
            px, pz = sgn * (x + rng.uniform(-1.0, 1.0)), z + rng.uniform(-1.0, 1.0)
            if isle.clear(px, pz, 2.0):
                isle.palm(px, pz, h=rng.uniform(11.0, 15.0))
        # a crab boat drawn up on the sand, its sail furled
        bx, bz = sgn * 74.0, 84.0
        yb = isle.top(bx, bz)
        b.box([bx, yb + 0.8, bz], [3.6, 1.6, 9.0], "#c8502a")
        b.box([bx, yb + 1.65, bz], [2.8, 0.1, 8.0], PLANK, collide=False)
        b.cyl([bx, yb + 5.0, bz], [0.4, 6.8, 0.4], TIMBER)
        b.box([bx, yb + 7.6, bz + 1.0], [0.6, 0.6, 3.6], "#f4ecd8", collide=False)
        isle.dig(sgn * 88.0, None, 76.0, "the beach")
        isle.dig(sgn * 30.0, None, 84.0, "the beach")


# ================================================================ the wings
def _boardwalk(isle: Isle, sgn: float) -> None:
    """The crab-watchers' boardwalk: planks on stilts down from the
    plateau's foot to the road, a lookout jutting out over the meadow; and
    on again south of the road to the village."""
    b = isle.b

    def M(r):
        return r if sgn > 0 else _m(r)
    for r in (WALK_N, LOOK, WALK_S, WALK_E):
        rr = M(r)
        slab(b, rr, WALK_Y, 0.4, PLANK, studs=True)
        n = max(2, int((rr[3] - rr[2]) // 7.0)), max(2, int((rr[1] - rr[0]) // 7.0))
        for i in range(n[1]):
            for j in range(n[0]):
                px = rr[0] + 0.5 + i * (rr[1] - rr[0] - 1.0) / max(1, n[1] - 1)
                pz = rr[2] + 0.5 + j * (rr[3] - rr[2] - 1.0) / max(1, n[0] - 1)
                b.cyl([px, (WALK_Y - 0.4) / 2.0, pz], [0.6, WALK_Y - 0.4, 0.6], TIMBER)
    # steps down to the road, up from it again
    x0, x1 = sorted((sgn * WALK_N[0], sgn * WALK_N[1]))
    stairs(isle, "z", -26.0, WALK_N[3], x0, x1, 0.0, WALK_Y, TIMBER, rise=0.7)
    stairs(isle, "z", -10.0, WALK_S[2], x0, x1, 0.0, WALK_Y, TIMBER, rise=0.7)
    # the lookout's rail, benches, a spyglass, the sign
    lx0, lx1 = sorted((sgn * LOOK[0], sgn * LOOK[1]))
    far = lx1 if sgn > 0 else lx0
    b.box([far - sgn * 0.2, WALK_Y + 0.6, (LOOK[2] + LOOK[3]) / 2.0], [0.4, 1.2, LOOK[3] - LOOK[2]], TIMBER)
    for zz in (LOOK[2] + 0.2, LOOK[3] - 0.2):
        b.box([(lx0 + lx1) / 2.0 + sgn * 1.0, WALK_Y + 0.6, zz], [lx1 - lx0 - 2.0, 1.2, 0.4], TIMBER)
    b.box([sgn * 70.0, WALK_Y + 0.4, -38.4], [4.0, 0.8, 1.2], "#8a6a44")
    b.box([sgn * 74.0, WALK_Y + 1.0, -46.0], [0.4, 2.0, 0.4], IRON, material="metal")
    b.box([sgn * 74.0, WALK_Y + 2.2, -46.0], [0.4, 0.4, 2.0], "#c8a040", material="metal")
    sign(isle, sgn * 66.0, -48.6, "RED CRAB LOOKOUT", face="z+", y=WALK_Y, board=RANGER, ink=FENCE, w=5.4,
         h=2.0, post_h=3.6)
    b.mark("perch", sgn * 71.0, WALK_Y, -43.0)
    b.mark("perch", sgn * 61.0, WALK_Y, 20.0)
    isle.loot(sgn * 76.0, WALK_Y, -40.0, "any", "the crab lookout")
    b.landmark(sgn * 71.0, -43.0, "the west lookout" if sgn < 0 else "the east lookout")


def _village(isle: Isle, sgn: float) -> None:
    """The crabbers' village: stilt huts, crab pots stacked on the
    porches, nets drying on frames, the boiling pot over its fire."""
    b = isle.b
    for k, (r, door) in enumerate(HUTS):
        rr = r if sgn > 0 else _m(r)
        d = door if sgn > 0 or door[0] == "z" else ("x+" if door == "x-" else "x-")
        porch = stilt_hut(isle, rr, HUT_Y, d, HUT, THATCH, height=6.5, porch=4.0, stair_w=3.6)
        px, pz = (porch[0] + porch[1]) / 2.0, (porch[2] + porch[3]) / 2.0
        b.mark("perch", px, HUT_Y, pz)
        # crab pots stacked on the porch (wicker cages)
        cx = porch[1] - 1.6 if sgn > 0 else porch[0] + 1.6
        if d in ("z+", "z-"):
            cx = porch[1] - 1.6
        for j in range(2):
            b.box([cx, HUT_Y + 0.6 + j * 1.2, pz], [1.6, 1.2, 1.6], "#c8a060", decal="wicker")
        isle.loot(px, HUT_Y, pz, "gem" if k == 0 else "any", "a crabber's porch")
    # the boiling pot and its fire, the net frames
    x, z = sgn * 80.0, 26.0
    y = isle.top(x, z)
    isle.campfire(x, z, y)
    b.cyl([x, y + 2.0, z], [3.0, 2.2, 3.0], IRON, material="metal")
    b.rig("crabcay_pot", x, y + 3.15, z, seed=sgn)
    for zz in (32.0, 38.0):
        fx = sgn * 94.0
        b.cyl([fx - 4.0, 3.0, zz], [0.5, 6.0, 0.5], TIMBER)
        b.cyl([fx + 4.0, 3.0, zz], [0.5, 6.0, 0.5], TIMBER)
        b.box([fx, 5.9, zz], [8.5, 0.3, 0.3], TIMBER)
        b.rig("crabcay_net", fx, 5.75, zz, w=7.6, h=4.0, seed=zz + sgn)
    for k in range(4):
        crate(isle, sgn * (68.0 + k * 2.8), 50.0 + (k % 2) * 2.6, 2.2)
    lamp(isle, sgn * 72.0, 22.0, h=4.6)
    lamp(isle, sgn * 100.0, 30.0, h=4.6)
    isle.dig(sgn * 72.0, None, 32.0, "the crabbers' village")
    b.landmark(sgn * 88.0, 30.0, "the west village" if sgn < 0 else "the east village")


def _midden(isle: Isle, sgn: float) -> None:
    """A midden of old crab shells, red and orange, a step up off the
    ground, with a weathered sign stuck in it."""
    b = isle.b
    x, z = sgn * MIDDEN[0], MIDDEN[1]
    top = mound(isle, x, z, [(12.0, 9.0, 1.0), (8.0, 6.0, 1.0)], ("#d8603a", "#e87a4a"), y=0.0)
    for k in range(9):
        a = k * 0.7
        b.box([x + math.sin(a) * 3.0, top + 0.15, z + math.cos(a * 1.3) * 2.0], [1.0, 0.3, 0.8],
              (RED, ORANGE, "#f0a070")[k % 3], collide=False, r=[0.0, a, 0.0])
    b.mark("perch", x, top, z)
    isle.loot(x - sgn * 2.0, top, z + 1.0, "any", "the shell midden")


def _rocks(isle: Isle, sgn: float) -> None:
    b = isle.b
    for k, (x, z, w, d) in enumerate(ROCKS):
        X = sgn * x
        rs = tiers(isle, (X - w / 2.0, X + w / 2.0, z - d / 2.0, z + d / 2.0), (1.8, 3.4), LIME[k % 2:k % 2 + 3],
                   inset=1.8)
        top = rs[-1]
        b.mark("perch", (top[0] + top[1]) / 2.0, 3.4, (top[2] + top[3]) / 2.0)
        if k % 2 == 0:
            isle.loot((top[0] + top[1]) / 2.0, 3.4, (top[2] + top[3]) / 2.0 + 0.8, "bar", "a limestone outcrop")


def _pandanus(isle: Isle, x: float, z: float, h: float = 9.0) -> None:
    """A pandanus: a leaning trunk on a tent of stilt roots, a spiky crown."""
    b = isle.b
    y = isle.top(x, z)
    b.cyl([x, y + h / 2.0, z], [1.1, h, 1.1], "#8a6a4a")
    for k in range(4):
        a = k * math.pi / 2.0 + 0.4
        b.cyl([x + math.sin(a) * 1.2, y + 1.0, z + math.cos(a) * 1.2], [0.4, 2.0, 0.4], "#7a5a3a")
    for k in range(9):
        a = k * math.tau / 9.0
        b.box([x + math.sin(a) * 1.8, y + h + 0.3, z + math.cos(a) * 1.8], [0.4, 0.2, 4.0], "#4a8a3a",
              collide=False, r=[0.6, a, 0.0])
    b.sphere([x + 0.5, y + h - 0.6, z], [0.9, 1.1, 0.9], "#e8803a", collide=False)


def _half(isle: Isle, sgn: float) -> None:
    rng = isle.rng
    _boardwalk(isle, sgn)
    _village(isle, sgn)
    _midden(isle, sgn)
    _rocks(isle, sgn)
    for x, z in ((40.0, -30.0), (88.0, -36.0), (34.0, 30.0), (104.0, 6.0), (52.0, 50.0)):
        if isle.clear(sgn * x, z, 2.0):
            _pandanus(isle, sgn * x, z, rng.uniform(8.0, 10.5))
    isle.dig(sgn * 100.0, None, -36.0, "the shore")
    isle.dig(sgn * 40.0, None, 34.0, "the meadow")
    isle.loot(sgn * 106.0, None, 12.0, "any", "the shore")
    isle.loot(sgn * 30.0, None, -40.0, "any", "the plateau's foot")
    isle.flag(sgn * 108.0, -30.0, None, RED if sgn < 0 else "#2a6ab8", h=11.0)


def _wilds(isle: Isle) -> None:
    """Lumps of turf and dunes of sand all over, clumps of jungle, kept off
    the paths, the marks and the buildings."""
    b = isle.b
    feats = [P1, (0.0, 24.0, 10.0, 54.0), (0.0, 112.0, ROAD_Z[0] - 3.0, ROAD_Z[1] + 3.0), WALK_N, LOOK, WALK_S,
             WALK_E, SHELF, (56.0, 66.0, -30.0, -4.0), (94.0, 112.0, -22.0, 22.0), (100.0, 112.0, -70.0, 92.0)]
    feats += TIDE
    for r, door in HUTS:
        feats.append((r[0] - 6.0, r[1] + 6.0, r[2] - 6.0, r[3] + 6.0))
    for x, z, w, d in ROCKS:
        feats.append((x - w / 2.0, x + w / 2.0, z - d / 2.0, z + d / 2.0))
    feats += [(MIDDEN[0] - 6.0, MIDDEN[0] + 6.0, MIDDEN[1] - 5.0, MIDDEN[1] + 5.0), (72.0, 100.0, 20.0, 42.0)]
    keep = Keep(feats, margin=1.5)
    for r in isle.trails:
        keep.add(r, 1.0)
    for kind in ("dig", "loot", "perch", "idol"):
        for m in b.points.get(kind) or []:
            x, z = m["p"][0] - b.ox, m["p"][2] - b.oz
            keep.add((x - 3.0, x + 3.0, z - 3.0, z + 3.0), 0.5)
    lumps(isle, (24.0, 100.0, -60.0, 56.0), 8, keep, (TURF2, TURF3, "#98c870"), size=(12.0, 20.0),
          rise=(0.6, 0.9), steps=3)
    lumps(isle, (24.0, 100.0, -60.0, 56.0), 24, keep, (TURF2, TURF3), size=(5.0, 10.0), rise=(0.6, 1.0))
    lumps(isle, (8.0, 100.0, 58.0, 91.0), 14, keep, (SAND2, SAND), size=(5.0, 11.0), rise=(0.5, 0.8), steps=2)
    # burrow mounds: little heaps of sand with a dark hole in the top
    rng = isle.rng
    for _ in range(26):
        for _try in range(20):
            x, z = rng.uniform(12.0, 104.0), rng.uniform(-58.0, 88.0)
            r = (x - 1.6, x + 1.6, z - 1.6, z + 1.6)
            if not keep.free(r) or not keep.free((-r[1], -r[0], r[2], r[3])):
                continue
            for sx in (-1.0, 1.0):
                y = isle.top(sx * x, z, 1.0)
                b.box([sx * x, y + 0.35, z], [3.0, 0.7, 2.6], "#e0c098")
                b.box([sx * x, y + 0.75, z], [1.6, 0.1, 1.4], "#d0b088")
                b.cyl([sx * x, y + 0.82, z], [0.9, 0.04, 0.8], "#2a1a12", collide=False)
                keep.add((sx * x - 1.6, sx * x + 1.6, z - 1.6, z + 1.6), 0.6)
            break
    clumps(isle, (24.0, 104.0, -60.0, 56.0), 26, keep, JUNGLE, size=(2.2, 3.8))
    # coral heads washed up along the beach
    for _ in range(10):
        for _try in range(20):
            x, z = rng.uniform(10.0, 104.0), rng.uniform(62.0, 90.0)
            rr = (x - 2.0, x + 2.0, z - 2.0, z + 2.0)
            if not keep.free(rr) or not keep.free((-rr[1], -rr[0], rr[2], rr[3])):
                continue
            col = rng.choice((CORAL, "#c86a9a", ORANGE, "#e8d8b0"))
            size = rng.uniform(1.8, 3.0)
            for sx in (-1.0, 1.0):
                y = isle.top(sx * x, z, 1.0)
                b.sphere([sx * x, y + size * 0.4, z], [size, size * 0.8, size], col)
                keep.add((sx * x - 2.0, sx * x + 2.0, z - 2.0, z + 2.0), 0.5)
            break


# ================================================================ life
def _life(isle: Isle) -> None:
    b = isle.b
    for sgn in (-1.0, 1.0):
        for k, (x, z, r) in enumerate(((44.0, -2.0, 10.0), (84.0, 40.0, 8.0), (30.0, 70.0, 8.0), (60.0, -54.0, 9.0),
                                       (96.0, 60.0, 7.0))):
            b.rig("crabcay_crabs", sgn * x, isle.top(sgn * x, z), z, r=r, n=7, seed=sgn * 3.0 + k)
        b.rig("crabcay_hermits", sgn * 60.0, 0.1, 80.0, w=40.0, n=5, seed=sgn * 2.0)
        b.rig("crabcay_robber", sgn * 104.0, isle.top(sgn * 106.0, 40.0), 40.0, h=10.0, seed=sgn)
        b.rig("crabcay_boobies", sgn * 96.0, 6.0, 32.0, seed=sgn * 4.0)
        b.rig("crabcay_frigates", sgn * 70.0, 46.0, -20.0, r=36.0, n=3, seed=sgn * 5.0)
        b.rig("crabcay_lanterns", sgn * 58.0, WALK_Y + 4.0, -61.5, q=(sgn * 58.0, WALK_Y + 4.0, -31.0), n=10)
        b.rig("rr_surf", sgn * (SHORE_X + 6.5), SEA_TOP + 0.3, -40.0, w=80.0, yaw=sgn * math.pi / 2.0)
        b.rig("rr_surf", sgn * (SHORE_X + 6.5), SEA_TOP + 0.3, 60.0, w=50.0, yaw=sgn * math.pi / 2.0)
        b.rig("pb_parrots", sgn * 60.0, 26.0, -86.0, r=16.0, n=3, seed=sgn * 3.0)
        b.rig("crabcay_ranger", sgn * 60.0, 0.08, ROAD_Z[0] + 5.0, w=60.0, seed=sgn)
    b.rig("crabcay_sun", -260.0, 40.0, 60.0, r=34.0)
    b.rig("crabcay_turtle", 40.0, SEA_TOP, 120.0, r=26.0, seed=1.0)
    b.rig("rr_surf", 0.0, SEA_TOP + 0.3, SOUTH + 6.5, w=2 * SHORE_X - 10.0, yaw=0.0)
    b.rig("rr_gulls", 0.0, 40.0, 100.0, r=40.0, n=4, seed=6)
    b.rig("pb_dolphins", 0.0, SEA_TOP, 140.0, r=30.0, n=3, seed=5.0)
    b.rig("pb_glow", 0.0, SEA_TOP + 0.05, 100.0, w=200.0, d=20.0, n=40, seed=2.0)


# ================================================================== meta
def _meta(isle: Isle) -> None:
    b = isle.b
    for x, z, name in ((-SHIP_X, 0.0, "the Scarlet Queen"), (SHIP_X, 0.0, "the Blue Marlin"),
                       (0.0, 80.0, "the beach")):
        b.landmark(x, z, name)
    b.camera(0.0, 46.0, 116.0, 0.0, 8.0, -20.0)
    b.camera(-104.0, 30.0, 60.0, -10.0, 6.0, -20.0)
    b.camera(52.0, 20.0, -44.0, 0.0, 10.0, 30.0)
    b.camera(-24.0, 10.0, 4.0, 0.0, 8.0, 36.0)
    b.extra.update({"twist": "crabs", "water": SEA_TOP, "crabs_every": [44.0, 58.0], "crabs_for": 34.0,
                    "warn": 6.0, "crab_z": [P1[3] - 4.0, SOUTH], "crab_x": [-SHORE_X, SHORE_X], "crab_top": 1.3,
                    "accent": "#ff6a3a", "twist_line": "the crab tide is coming down off the plateau"})


def build(b: ArenaArea) -> None:
    rng = random.Random(0xC4AB)
    isle = Isle(b, rng)
    _land(isle)
    _edges(isle)
    _plateau(isle)
    _road(isle)
    _shell(isle)
    _beach(isle)
    _half(isle, -1.0)
    _half(isle, 1.0)
    _life(isle)
    _wilds(isle)
    galleon(isle, "red", 0.0)
    galleon(isle, "blue", 0.0)
    _meta(isle)
