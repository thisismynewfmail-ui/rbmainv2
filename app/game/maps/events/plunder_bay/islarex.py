"""Isla Rex: a lost world in the steam of a jungle afternoon.  Black basalt
cliffs close the island off to the north, and out of the middle of them
pours a waterfall -- in front of a cave whose mouth is ringed with bones.
That is the Rex's lair.  Its river runs down the valley from the plunge
pool, forks round the Altar of Teeth -- a stepped mesa of old stone with
great fangs at its corners and the idol on its crown, a log bridge to it
from either bank -- joins again and runs out to the sea under the Fossil
Arch, where the bones of something even bigger are set in the rock.

On either wing the same: a fern hill under the cliffs, a kapok tree with a
lookout platform up in its branches, a naturalist's camp (tents, specimen
crates, a cage something got out of), a nest of giant eggs in a ring of
boulders, the horned skull of a triceratops in the meadow, a bamboo grove
on the shore; palms and a wrecked dinghy on the south beach.  Pterosaurs
wheel over the cliffs, sauropods browse beyond them, a volcano smokes on
the horizon, raptors dart through the ferns and the eggs are hatching.

Layout (north is -z; the Scarlet Corsairs' ship off the west shore, the
Azure Buccaneers' off the east)::

    z -124   [the Rex's lair]  behind the falls -- cliffs all along the north
    z -100   cliff foot: talus, fern hills, the kapok lookouts
    z  -84   ~~ the plunge pool ~~ the river runs south
    z  -38   ~~~~~~~~~ the river forks round ~~~~~~~~~
   SCARLET   camp   bridge==( THE ALTAR OF TEETH: the idol )==bridge   camp   BLUE
    QUEEN    nest           ~~~~~~~ joins again ~~~~~~~            nest  MARLIN
    z   60   horned skull     [THE FOSSIL ARCH over the river]   horned skull
    z   92   beach ~~~~~~~~~~~~~~~~~~~~ the bay ~~~~~~~~~~~~~~~~~~~~~ beach

The halves are mirror images.

The twist is the T-Rex (``extra["twist"] = "rex"``,
app/game/worlds/plunder_twists.py): it comes out through the falls and
hunts -- carriers first -- along its trail (``rex`` marks: the den, the
pool, the river, both banks), breaking off it to run down whoever is
close in the open.  The lookouts, the arch's top and the altar's crown are
too high for it to bite.
"""
from __future__ import annotations

import math
import random

from ..calamity_coast.town import skirt
from ..kit import ArenaArea, backdrop, rect, slab
from .common import (CANVAS, IRON, PLANK, ROPE, SAND, SAND_WET, SEA_TOP, SEABED, SHIP_X, SHORE_X, TIMBER,
                     Isle, galleon)
from .wilds import (Keep, boulder, centre, channel, clumps, crate, fern, lamp, lumps, mound, plank_bridge, sign,
                    stairs, stones, tiers)

HALF = (170.0, 120.0)
SKY = {"top": "#3a86c4", "horizon": "#e8efb4", "sun": [0.42, 0.62, 0.45], "clouds": 0.62, "tint": "#fff2cc"}
AMBIENT = "#b6c6a0"
GROUND = "#4f9a3a"
FOG = 620.0

TURF = "#4f9a3a"
TURF2 = "#5aa642"
TURF3 = "#67b24c"
EARTH = "#8a5a36"
TRAIL = "#c09060"
MUD = "#6a4a30"
BASALT = ("#4a4844", "#56524c", "#3e3c3a", "#5e5a52")
MOSS = "#3f7a2e"
FERN = "#4aa03a"
FERN_DARK = "#2e7a2a"
BONE = "#e8dfc4"
BONE_DARK = "#c8bc98"
EGG = "#e4e6c4"
EGG_SPOT = "#7a9a5a"
RIVER = "#2a8a84"
RIVERBED = "#8a8262"
STONE = "#9a907a"
STONE2 = "#b0a68e"
STONE3 = "#c2b89e"
TOOTH = "#f2ecda"
BAMBOO = "#9ab84a"
BAMBOO_BAND = "#6a8a2a"
ORCHID = "#e85aa8"
LILY = "#f4f0a0"

NORTH = -100.0                  # the cliff foot
SOUTH = 92.0                    # the south beach's waterline
CLIFF_H = 27.0
LAIR = (-15.0, 15.0, -124.0, -100.0)
MOUTH_TOP = 20.0
POOL = (-18.0, 18.0, -98.0, -84.0)
RIVER_RECTS = [POOL, (-7.0, 7.0, -84.0, -42.0), (-30.0, 30.0, -42.0, -34.0), (-30.0, -20.0, -34.0, 24.0),
               (20.0, 30.0, -34.0, 24.0), (-30.0, 30.0, 24.0, 32.0), (-7.0, 7.0, 32.0, SOUTH)]
BED = -2.0
MESA = (-20.0, 20.0, -34.0, 24.0)
MESA_INSETS = [(0, 0, 0, 0), (4, 4, 4, 4), (8, 8, 8, 8), (12, 12, 13, 13)]
ALTAR = (0.0, 8.0, -5.0)
ARCH = (-16.0, 16.0, 60.0, 72.0)
ARCH_TOP = 8.0
BRIDGE_Z = (-9.0, -1.0)
# the east wing (the west is its mirror)
HILL = (44.0, 70.0, -92.0, -66.0)
KAPOK = (84.0, -76.0)
DECK = (76.0, 92.0, -84.0, -68.0)
DECK_Y = 14.0
CAMP = (74.0, 104.0, -46.0, -20.0)
NEST = (62.0, 22.0)
SKULL = (92.0, 34.0)
GROVE = (98.0, 108.0, -72.0, -52.0)
MOUNDS = ((50.0, -24.0, 12.0, 10.0), (58.0, 52.0, 10.0, 12.0), (96.0, 62.0, 9.0, 9.0),
          (40.0, 62.0, 7.0, 8.0))
WALLOW = (80.0, 94.0, 4.0, 18.0)          # the Rex's mud wallow, sunk in the meadow
WALLOW_BED = -1.2


def _m(r):
    x0, x1, z0, z1 = r
    return (-x1, -x0, z0, z1)


# ================================================================ the land
def _land(isle: Isle) -> None:
    b = isle.b
    hx, hz = HALF
    m = b.margin
    west = (-hx - m, -SHORE_X, -hz - m, hz + m)
    east = (SHORE_X, hx + m, -hz - m, hz + m)
    south = (-SHORE_X, SHORE_X, SOUTH, hz + m)
    isle.land(TURF, holes=[west, east, south, WALLOW, _m(WALLOW)] + RIVER_RECTS, soil="#5a4030")
    for area in (west, east, south):
        slab(b, area, SEABED, 3.0, SAND_WET, studs=True)
    for k, top in enumerate((-1.0, -2.0)):
        colour = SAND if k == 0 else SAND_WET
        for sgn in (-1.0, 1.0):
            xa, xb = sorted((sgn * (SHORE_X + 3.0 * k), sgn * (SHORE_X + 3.0 * (k + 1))))
            b.box([(xa + xb) / 2.0, (SEABED + top) / 2.0, (NORTH + SOUTH + 6.0) / 2.0],
                  [xb - xa, top - SEABED, SOUTH + 6.0 - NORTH], colour, studs=True)
        za, zb = SOUTH + 3.0 * k, SOUTH + 3.0 * (k + 1)
        for xa, xb in ((-SHORE_X, -7.0), (7.0, SHORE_X)):
            b.box([(xa + xb) / 2.0, (SEABED + top) / 2.0, (za + zb) / 2.0], [xb - xa, top - SEABED, zb - za],
                  colour, studs=True)
    # where the river runs out, its bed carries on down into the bay
    b.box([0.0, (SEABED + BED) / 2.0, SOUTH + 3.0], [14.0, BED - SEABED, 6.0], SAND_WET, studs=True)
    for area in ((-hx, -SHORE_X, -hz, hz), (SHORE_X, hx, -hz, hz), (-SHORE_X, SHORE_X, SOUTH, hz)):
        isle.water(area, SEABED, colour="#2a8a9a", alpha=0.6)
    for x0, x1, z0, z1 in ((-hx - m - 300.0, -hx - m, -hz - m - 300.0, hz + m + 300.0),
                           (hx + m, hx + m + 300.0, -hz - m - 300.0, hz + m + 300.0),
                           (-hx - m, hx + m, hz + m, hz + m + 300.0)):
        b.box([(x0 + x1) / 2.0, (SEABED - 6.0 + SEA_TOP) / 2.0, (z0 + z1) / 2.0],
              [x1 - x0, SEA_TOP - SEABED + 6.0, z1 - z0], "#2a6a8a", material="glass", alpha=0.6,
              collide=False)
    # the river: its bed, and the water over it; the wallows' mud
    channel(isle, RIVER_RECTS, BED, RIVERBED, RIVER, alpha=0.62)
    channel(isle, [WALLOW, _m(WALLOW)], WALLOW_BED, MUD, RIVER, top=WALLOW_BED)
    # stepping stones where the river joins again below the altar
    stones(isle, [(-24.0, 28.0), (-14.0, 27.0), (-4.0, 28.5), (6.0, 27.5), (15.0, 28.5), (24.0, 27.0)],
           -0.4, "#7a786a", size=3.4)
    # ground covers: the beaches, the trails, the cave floor
    s = isle.s
    keep = [grow(MESA, 1.0), ARCH] + list(RIVER_RECTS)
    for r in (HILL, DECK, CAMP, GROVE, (KAPOK[0] - 4.0, KAPOK[0] + 4.0, KAPOK[1] - 4.0, KAPOK[1] + 4.0),
              WALLOW, (34.0, 40.0, BRIDGE_Z[0], BRIDGE_Z[1]), (80.0, 88.0, -68.0, -52.0), (8.0, 16.0, 50.0, 60.0)):
        keep += [r, _m(r)]
    for x, z, w, d in MOUNDS:
        r = (x - w / 2.0, x + w / 2.0, z - d / 2.0, z + d / 2.0)
        keep += [r, _m(r)]
    for sx in (-1.0, 1.0):
        keep.append((sx * NEST[0] - 11.0, sx * NEST[0] + 11.0, NEST[1] - 11.0, NEST[1] + 11.0))
        keep.append((sx * SKULL[0] - 8.0, sx * SKULL[0] + 8.0, SKULL[1] - 7.0, SKULL[1] + 7.0))
    for r in keep:
        s.reserve(r)
    s.lay(rect(LAIR[0], LAIR[1], LAIR[2], LAIR[3]), 0.1, "#262220")
    for x0, x1, z0, z1 in ((-SHORE_X, -100.0, NORTH, SOUTH), (100.0, SHORE_X, NORTH, SOUTH),
                           (-100.0, -7.0, 74.0, SOUTH), (7.0, 100.0, 74.0, SOUTH)):
        s.lay(rect(x0, x1, z0, z1), 0.1, SAND)
    # mud round the pool and down the banks, moss under the cliffs, red
    # earth trodden bare round the camps
    s.lay(rect(-26.0, 26.0, NORTH, -84.0), 0.06, MUD)
    for sgn in (-1.0, 1.0):
        for x0, x1, z0, z1, colour in ((7.0, 12.0, -84.0, -46.0, MUD), (30.0, 36.0, -46.0, 30.0, "#5a7a34"),
                                       (20.0, 100.0, -100.0, -94.0, MOSS), (70.0, 108.0, -50.0, -16.0, EARTH),
                                       (78.0, 96.0, 2.0, 20.0, MUD)):
            xa, xb = sorted((sgn * x0, sgn * x1))
            s.lay(rect(xa, xb, z0, z1), 0.06, colour)
    for sgn in (-1.0, 1.0):
        def X(x: float, sgn: float = sgn) -> float:
            return sgn * x
        # from the pier to the bridge, from the bridge to the lookout and
        # down to the beach: packed red earth
        isle.trail([(X(99.5), -15.0), (X(64.0), -15.0), (X(64.0), -5.0), (X(41.0), -5.0)], colour=TRAIL)
        isle.trail([(X(64.0), -18.0), (X(64.0), -50.0), (X(84.0), -50.0)], colour=TRAIL, width=4.0)
        isle.trail([(X(64.0), -2.0), (X(64.0), 9.0), (X(48.0), 9.0), (X(48.0), 40.0), (X(30.0), 48.0)],
                   colour=TRAIL, width=4.0)


def grow(r, by):
    return (r[0] - by, r[1] + by, r[2] - by, r[3] + by)


# =============================================================== the edges
def _edges(isle: Isle) -> None:
    b = isle.b
    hx, hz = HALF
    rng = isle.rng
    m = b.margin
    for sgn in (-1.0, 1.0):
        a0, a1 = sorted((sgn * LAIR[1], sgn * SHORE_X))
        isle.cliffs("x", a0, a1, -hz - m, NORTH, CLIFF_H, BASALT, green=MOSS, recess=0.0, step=13.0)
        a0, a1 = sorted((sgn * SHORE_X, sgn * (hx + m)))
        isle.cliffs("x", a0, a1, -hz - m, NORTH, CLIFF_H + 2.0, BASALT, base=SEABED, green=MOSS, step=14.5,
                    recess=0.0)
        b.box([sgn * (hx + m / 2.0), (SEABED + 6.0) / 2.0, (NORTH + hz + m) / 2.0],
              [m, 6.0 - SEABED, hz + m - NORTH], BASALT[2])
    b.box([0.0, (SEABED + 6.0) / 2.0, hz + m / 2.0], [2 * hx, 6.0 - SEABED, m], BASALT[2])
    for k in range(18):
        z = NORTH + (k + 0.5) * (hz + m - NORTH) / 18.0
        for sgn in (-1.0, 1.0):
            b.box([sgn * (hx + m / 2.0) + rng.uniform(-1.0, 1.0), 6.0 + 1.0 + (k % 3) * 0.4, z],
                  [m - 2.0 - (k % 2) * 0.6, 2.0 + (k % 3) * 0.8, (hz + m - NORTH) / 18.0 - 2.0],
                  MOSS if k % 3 == 0 else BASALT[k % 4])
    for k in range(18):
        x = -hx + (k + 0.5) * 2 * hx / 18.0
        b.box([x, 6.0 + 1.0 + (k % 3) * 0.4, hz + m / 2.0 + rng.uniform(-1.0, 1.0)],
              [2 * hx / 18.0 - 2.0, 2.0 + (k % 3) * 0.8, m - 2.0 - (k % 2) * 0.6],
              MOSS if k % 3 == 1 else BASALT[k % 4])
    skirt(b, hx, hz, "#2a5a5a", top=SEABED - 3.05)
    backdrop(b, "hills", 12.0, rng, sides=("z-",), colours=["#3a6a3a", "#2e5a32", "#46784a"], depth=170.0)
    # the volcano far off on the horizon, smoking, jungle up its flanks
    b.cone([120.0, 40.0, -470.0], [210.0, 120.0, 210.0], "#6a7470", collide=False)
    b.cone([120.0, 6.0, -470.0], [250.0, 40.0, 250.0], "#4a6a4a", collide=False)
    b.cone([120.0, 96.0, -470.0], [64.0, 16.0, 64.0], "#5a605c", collide=False)
    b.rig("islarex_volcano", 120.0, 104.0, -470.0, h=110.0)


# ============================================================ the Rex's lair
def _lair(isle: Isle) -> None:
    """The cave in the cliff face behind the falls: its walls are the
    cliffs either side, a back wall and a roof of basalt; inside, the bones
    of what it has eaten, a pirate who got too close still holding his
    chest, the hoard it sleeps on, glowing fungus up the walls."""
    b = isle.b
    x0, x1, z0, z1 = LAIR
    b.box([0.0, CLIFF_H / 2.0, (-HALF[1] - b.margin + z0) / 2.0], [x1 - x0, CLIFF_H, z0 - (-HALF[1] - b.margin)],
          BASALT[2])
    b.box([0.0, (MOUTH_TOP + CLIFF_H) / 2.0, (z0 + z1) / 2.0], [x1 - x0, CLIFF_H - MOUTH_TOP, z1 - z0], BASALT[0])
    b.box([0.0, CLIFF_H + 1.5, (z0 + z1) / 2.0 - 2.0], [x1 - x0 - 4.0, 3.0, z1 - z0 - 6.0], MOSS, collide=False)
    # the fangs round the mouth: stalactites hanging from the lintel (out
    # of reach) and stalagmites standing at its sides (solid)
    for k in range(7):
        x = -12.0 + k * 4.0
        h = 3.0 + (k % 3) * 1.4
        b.cone([x, MOUTH_TOP - h / 2.0, z1 - 1.2], [2.0, h, 2.0], TOOTH, collide=False, r=[math.pi, 0.0, 0.0])
    for x in (-12.6, 12.6):
        b.cone([x, 3.0, z1 - 1.6], [3.4, 6.0, 3.4], TOOTH)
        b.cyl([x, 0.5, z1 - 1.6], [3.8, 1.0, 3.8], BONE_DARK)
    # inside: the den -- a ring of bones, the hoard, a pirate's last stand
    for k in range(10):
        a = k * math.tau / 10.0
        x, z = math.sin(a) * 8.0, -113.0 + math.cos(a) * 6.5
        b.box([x, 0.6, z], [0.8, 1.0, 3.6], BONE, r=[0.0, a + 0.4, 0.0], collide=False)
    for side in (-1.0, 1.0):
        # a great rib cage, the ribs arching up off the floor
        for k in range(5):
            z = -118.0 + k * 1.8
            b.box([side * 10.6, 3.0, z], [0.6, 6.0, 0.6], BONE, collide=False, r=[0.0, 0.0, side * 0.35])
        b.box([side * 9.4, 0.5, -114.4], [1.2, 1.0, 9.6], BONE_DARK)
    # the skull of something it ate, horns and all
    b.box([-4.5, 1.2, -120.0], [4.0, 2.4, 3.0], BONE)
    b.box([-4.5, 2.6, -121.8], [5.0, 3.0, 0.6], BONE_DARK)
    for e in (-1.2, 1.2):
        b.cone([-4.5 + e, 3.0, -118.0], [0.6, 2.4, 0.6], TOOTH, collide=False, r=[math.pi / 2.0, 0.0, 0.0])
    # the pirate who got too close, still holding his chest
    b.box([5.0, 0.5, -119.0], [3.2, 1.0, 2.2], "#7a4a26")
    b.box([5.0, 1.15, -119.0], [3.26, 0.3, 2.26], "#d8b040", material="metal", collide=False)
    b.sphere([7.2, 0.7, -118.6], [1.3, 1.2, 1.3], BONE)
    b.box([7.4, 1.25, -118.5], [2.0, 0.3, 2.2], "#2a2a32")
    b.box([6.8, 0.25, -117.0], [0.4, 0.4, 2.8], BONE, collide=False)
    # glowing fungus up the walls (fixed to them)
    for k, (x, y, z) in enumerate(((-14.6, 7.0, -110.0), (-14.6, 9.4, -116.0), (14.6, 8.0, -108.0),
                                   (14.6, 10.6, -117.0), (-8.0, 7.0, LAIR[2] + 0.4), (6.0, 9.0, LAIR[2] + 0.4))):
        if abs(z - LAIR[2] - 0.4) < 0.1:
            b.box([x, y, z + 0.4], [1.6, 0.5, 0.8], "#7af0b8", material="neon", collide=False)
            b.box([x + 0.9, y - 1.0, z + 0.3], [1.0, 0.4, 0.6], "#9affc8", material="neon", collide=False)
        else:
            nx = 0.4 if x < 0 else -0.4
            b.box([x + nx, y, z], [0.8, 0.5, 1.6], "#7af0b8", material="neon", collide=False)
            b.box([x + nx * 0.75, y - 1.0, z + 0.9], [0.6, 0.4, 1.0], "#9affc8", material="neon", collide=False)
    # the cave is lined dark: soot-black walls, roof and back
    gloom = "#1a1614"
    for sx in (-1.0, 1.0):
        b.box([sx * 14.8, MOUTH_TOP / 2.0, (z0 + z1) / 2.0 - 0.5], [0.4, MOUTH_TOP, z1 - z0 - 1.0], gloom)
    b.box([0.0, MOUTH_TOP / 2.0, z0 + 0.2], [29.2, MOUTH_TOP, 0.4], gloom)
    b.box([0.0, MOUTH_TOP - 0.2, (z0 + z1) / 2.0 - 0.5], [29.2, 0.4, z1 - z0 - 1.0], gloom, collide=False)
    isle.loot(-3.0, 0.1, -112.0, "gem", "the Rex's hoard")
    isle.loot(3.0, 0.1, -114.0, "gem", "the Rex's hoard")
    isle.dig(0.0, None, -108.0, "the Rex's den")
    # the falls over the mouth, the spray off the pool
    b.rig("pb_falls", 0.0, CLIFF_H + 0.2, NORTH + 0.2, yaw=0.0, w=24.0, drop=CLIFF_H + 1.0)
    b.rig("islarex_vines", 0.0, CLIFF_H, NORTH, w=96.0, n=14, seed=2.0)
    b.landmark(0.0, -112.0, "the Rex's lair")
    b.landmark(0.0, -90.0, "the plunge pool")


# ============================================================ the cliff foot
def _talus(isle: Isle) -> None:
    """Fallen basalt at the cliff foot, moss on it, ferns between."""
    rng = isle.rng
    spots = [(24.0, -95.0, 5.0), (34.0, -96.0, 6.0), (78.0, -96.0, 5.5), (98.0, -95.0, 6.0),
             (108.0, -90.0, 4.0), (40.0, -60.0, 3.2), (74.0, -58.0, 3.0), (36.0, -78.0, 3.6)]
    for sgn in (-1.0, 1.0):
        for k, (x, z, size) in enumerate(spots):
            boulder(isle, sgn * x, z, size, BASALT, moss=MOSS, seed=k)
        for k in range(8):
            x, z = sgn * rng.uniform(24.0, 108.0), rng.uniform(-90.0, -56.0)
            if isle.clear(x, z, 3.0):
                fern(isle, x, z, colour=(FERN, FERN_DARK)[k % 2], size=rng.uniform(0.9, 1.5))


# ======================================================== the altar of teeth
def _mesa(isle: Isle) -> None:
    """The Altar of Teeth: a stepped mesa of pale old stone in the fork of
    the river, ferns grown over its ledges, a great fang standing at each
    corner of its crown, steam rising out of its cracks; the idol's altar
    on top.  Log bridges to it from either bank."""
    b = isle.b
    x0, x1, z0, z1 = MESA
    rs = tiers(isle, MESA, (2.0, 4.0, 6.0, ALTAR[1]), (STONE, STONE2, STONE, STONE3), insets=MESA_INSETS)
    # moss along the ledges, ferns on them
    for k, r in enumerate(rs[:-1]):
        top = (2.0, 4.0, 6.0)[k]
        nxt = rs[k + 1]
        for zz in (r[2] + 0.9, r[3] - 0.9):
            b.box([(r[0] + r[1]) / 2.0, top + 0.06, zz], [r[1] - r[0] - 1.6, 0.12, 1.2], MOSS, collide=False)
        for sgn in (-1.0, 1.0):
            fern(isle, sgn * (nxt[1] + (r[1] - nxt[1]) / 2.0), (nxt[2] + nxt[3]) / 2.0 + 6.0 * (k - 1), top,
                 colour=FERN_DARK, size=0.6)
    # the fangs: huge teeth at the crown's corners and the ledges' corners
    t4 = rs[-1]
    for sx in (-1.0, 1.0):
        for zz in (t4[2] + 1.6, t4[3] - 1.6):
            x = sx * (t4[1] - 1.6)
            b.cyl([x, ALTAR[1] + 1.0, zz], [2.6, 2.0, 2.6], BONE_DARK)
            b.cone([x, ALTAR[1] + 2.0 + 3.5, zz], [2.4, 7.0, 2.4], TOOTH)
        t2 = rs[1]
        for zz in (t2[2] + 1.4, t2[3] - 1.4):
            x = sx * (t2[1] - 1.4)
            b.cone([x, 4.0 + 2.2, zz], [2.0, 4.4, 2.0], TOOTH)
    # broad stairs up the east and west faces, from the bridges to the crown
    for sgn in (-1.0, 1.0):
        for k, (a, c) in enumerate(((20.0, 16.0), (16.0, 12.0), (12.0, 8.0))):
            stairs(isle, "x", sgn * a, sgn * c, BRIDGE_Z[0], BRIDGE_Z[1], 2.0 + 2.0 * k, 4.0 + 2.0 * k,
                   (STONE3, STONE2, STONE3)[k], rise=1.0)
        # a stone Rex head either side of the bottom of the stair, jaws wide
        for zz in (BRIDGE_Z[0] - 3.2, BRIDGE_Z[1] + 3.2):
            hx = sgn * 18.0
            b.box([hx, 2.0 + 1.5, zz], [3.6, 3.0, 3.4], STONE)
            b.box([hx + sgn * 0.6, 2.0 + 3.6, zz], [4.4, 1.2, 3.6], STONE2)
            b.box([hx + sgn * 0.6, 2.0 + 4.9, zz], [4.6, 1.4, 3.8], STONE)
            for e in (-1.2, 1.2):
                b.cone([hx + sgn * 2.4, 2.0 + 4.2, zz + e], [0.6, 1.0, 0.6], TOOTH, collide=False,
                       r=[math.pi, 0.0, 0.0])
                b.box([hx + sgn * 0.4, 2.0 + 5.2, zz + e * 0.9], [0.8, 0.5, 0.6], "#ff8a2a", material="neon",
                      collide=False)
        # vines down the faces of the tiers
        for k, r in enumerate(rs[1:]):
            for zz in (r[2] + 3.0, r[3] - 3.0):
                b.box([sgn * (r[1] + 0.06), (2.0 + 2.0 * k) + 1.0, zz], [0.12, 1.8, 0.9], MOSS, collide=False)
    # braziers burning at the crown's corners, inside the fangs
    for sx in (-1.0, 1.0):
        for zz in (t4[2] + 4.6, t4[3] - 4.6):
            bx = sx * (t4[1] - 4.0)
            b.cyl([bx, ALTAR[1] + 0.9, zz], [1.0, 1.8, 1.0], IRON, material="metal")
            b.cyl([bx, ALTAR[1] + 2.0, zz], [2.0, 0.4, 2.0], IRON, material="metal")
            b.cone([bx, ALTAR[1] + 2.9, zz], [1.4, 1.6, 1.4], "#ff9a2a", material="neon")
    # the altar and its idol, the steam vents round it
    isle.idol(ALTAR[0], ALTAR[1], ALTAR[2], colour=STONE2)
    for sx in (-1.0, 1.0):
        b.box([sx * 5.4, ALTAR[1] + 0.05, ALTAR[2] + 6.0], [1.6, 0.1, 0.6], "#2a2420", collide=False)
        b.rig("islarex_steam", sx * 5.4, ALTAR[1] + 0.1, ALTAR[2] + 6.0, rate=0.6, h=9.0, seed=sx * 3.0)
    for k, (x, z, kind) in enumerate(((10.0, -26.0, "gem"), (-10.0, -26.0, "gem"), (10.0, 16.0, "bar"),
                                      (-10.0, 16.0, "bar"), (14.0, -5.0, "any"), (-14.0, -5.0, "any"))):
        isle.loot(x, None, z, kind, "the Altar of Teeth")
    # the log bridges: plank decks on beams, rope rails; steps up to them
    for sgn in (-1.0, 1.0):
        a0, a1 = sorted((sgn * 34.0, sgn * 20.0))
        plank_bridge(isle, "x", a0, a1, sum(BRIDGE_Z) / 2.0, 2.0, BRIDGE_Z[1] - BRIDGE_Z[0], BED)
        stairs(isle, "x", sgn * 40.0, sgn * 34.0, BRIDGE_Z[0], BRIDGE_Z[1], 0.0, 2.0, STONE, rise=1.0)
        # the fallen giant each one is lashed to, under the planks
        b.cyl([sgn * 27.0, 0.1, sum(BRIDGE_Z) / 2.0], [3.0, 13.0, 3.0], "#6a4a2c", collide=False,
              r=[0.0, 0.0, math.pi / 2.0])
    b.landmark(0.0, -5.0, "the Altar of Teeth")


# ============================================================ the fossil arch
def _arch(isle: Isle) -> None:
    """The Fossil Arch over the river where it runs out to the sea: two
    piers of banded rock, a span stepped out over the water on corbels, the
    skeleton of something vast set in its face; stairs up both piers from
    the north, its top a lookout too high for the Rex."""
    b = isle.b
    x0, x1, z0, z1 = ARCH
    bands = ("#a8805a", "#c89a6a", "#8a6a4a", "#b88e60")
    for sgn in (-1.0, 1.0):
        px0, px1 = sorted((sgn * 7.0, sgn * 16.0))
        for k in range(4):
            y0, y1 = k * 2.0, (k + 1) * 2.0
            b.box([(px0 + px1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0], [px1 - px0, y1 - y0, z1 - z0],
                  bands[k % 4])
        stairs(isle, "z", 50.0, z0, min(sgn * 8.0, sgn * 15.0), max(sgn * 8.0, sgn * 15.0), 0.0, ARCH_TOP,
               "#9a7a56", rise=2.0)
        # the corbels the span steps out on
        cx0, cx1 = sorted((sgn * 5.0, sgn * 7.0))
        b.box([(cx0 + cx1) / 2.0, 4.0, (z0 + z1) / 2.0], [cx1 - cx0, 2.0, z1 - z0 - 1.0], bands[1])
        # rocks along the top's edges (a parapet with gaps), ferns, grass
        for k, xx in enumerate((3.0, 9.0, 14.0)):
            for zz, d in ((60.9, 1.8), (71.1, 1.8)):
                h = 1.0 + ((k + int(zz)) % 3) * 0.3
                b.box([sgn * xx, ARCH_TOP + h / 2.0, zz], [3.6 - (k % 2) * 0.8, h, d], bands[(k + 2) % 4])
        b.box([sgn * 6.0, ARCH_TOP + 0.05, 66.0], [4.0, 0.1, 3.0], "#6a9a3a", collide=False)
        fern(isle, sgn * 10.5, 64.0, ARCH_TOP, colour=FERN_DARK, size=0.7)
    for k, (y0, y1) in enumerate(((5.0, 6.5), (6.5, ARCH_TOP))):
        b.box([0.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0], [14.0, y1 - y0, z1 - z0], bands[(k + 1) % 4])
    # the skeleton in the north face: a long spine, ribs hanging, the skull
    face = z0 - 0.08
    for k in range(13):
        x = -13.0 + k * 2.1
        y = 6.6 if abs(x) < 7.0 else 5.4 + (abs(x) - 7.0) * -0.25 + 1.2
        b.box([x, y, face], [1.5, 0.9, 0.12], BONE, collide=False)
        if 2 <= k <= 10 and abs(x) > 6.8:
            b.box([x, y - 1.6, face], [0.4, 2.4, 0.12], BONE_DARK, collide=False)
        elif 2 <= k <= 10:
            b.box([x, y - 0.95, face], [0.4, 0.9, 0.12], BONE_DARK, collide=False)
    b.box([-15.2, 5.3, face], [1.4, 1.8, 0.12], BONE, collide=False)
    b.box([-15.2, 4.2, face], [1.0, 0.5, 0.12], BONE_DARK, collide=False)
    b.box([15.0, 5.6, face], [1.2, 0.5, 0.12], BONE_DARK, collide=False)
    # and a smaller one in the south face, a Rex of old, mid-stride
    face2 = z1 + 0.08
    for k in range(6):
        b.box([-15.2 + k * 1.1, 3.4 + k * 0.15, face2], [0.9, 0.7, 0.12], BONE, collide=False)
    b.box([-8.6, 4.6, face2], [2.4, 1.5, 0.12], BONE, collide=False)
    b.box([-14.4, 1.8, face2], [0.5, 2.4, 0.12], BONE_DARK, collide=False)
    b.box([-11.8, 1.8, face2], [0.5, 2.4, 0.12], BONE_DARK, collide=False)
    # its top: a cairn and the naturalist's flag
    b.box([11.0, ARCH_TOP + 0.8, 66.0], [1.8, 1.6, 1.8], "#7a786a")
    isle.flag(-11.0, 69.0, ARCH_TOP, "#e8dcbc", h=9.0, skull=False)
    isle.loot(0.0, ARCH_TOP, 66.0, "bar", "the top of the Fossil Arch")
    isle.dig(0.0, None, 46.0, "the river bed")
    b.landmark(0.0, 66.0, "the Fossil Arch")


# ================================================================ the wings
def _hill(isle: Isle, sgn: float) -> None:
    """A fern hill under the cliffs: three ledges of turf, boulders and
    tree ferns on them, a cycad on top."""
    b = isle.b
    r = HILL if sgn > 0 else _m(HILL)
    rs = tiers(isle, r, (2.0, 3.5, 5.0), (TURF2, TURF3, TURF2), inset=4.0)
    top = rs[-1]
    cx, cz = centre(top)
    _cycad(isle, cx, cz, 5.0, 6.0)
    boulder(isle, cx + sgn * 5.0, cz - 3.0, 3.0, BASALT, y=5.0, moss=MOSS, seed=2)
    _treefern(isle, r[0] + 3.0, r[3] - 3.0, 2.0, 9.0)
    _treefern(isle, r[1] - 3.0, r[2] + 3.0, 2.0, 8.0)
    isle.loot(cx - sgn * 4.0, 5.0, cz + 2.0, "any", "the fern hill")
    isle.dig(cx - sgn * 3.0, 5.0, cz - 4.0, "the top of the fern hill")
    b.landmark(cx, cz, "the west fern hill" if sgn < 0 else "the east fern hill")


def _kapok(isle: Isle, sgn: float) -> None:
    """The kapok: a giant of a tree, buttress roots like walls, lianas
    hanging off it; a lookout platform built round its trunk up in the
    branches, on corner stilts, a stair up to it from the trail."""
    b = isle.b
    x, z = sgn * KAPOK[0], KAPOK[1]
    b.cyl([x, 22.0, z], [6.0, 44.0, 6.0], "#7a5a3a")
    for k in range(4):
        a = k * math.pi / 2.0 + math.pi / 4.0
        bx, bz = x + math.sin(a) * 4.2, z + math.cos(a) * 4.2
        b.box([bx, 1.2, bz], [1.2 if k % 2 else 3.4, 2.4, 3.4 if k % 2 else 1.2], "#6a4a2e")
    for k in range(6):
        a = k * math.tau / 6.0
        b.sphere([x + math.sin(a) * 9.0, 38.0 + (k % 2) * 3.0, z + math.cos(a) * 9.0], [16.0, 7.0, 16.0],
                 ("#2e7a2a", "#3a8a34", "#46963c")[k % 3], collide=False)
    b.sphere([x, 45.0, z], [20.0, 8.0, 20.0], "#3a8a34", collide=False)
    # the platform round the trunk
    x0, x1 = sorted((sgn * DECK[0], sgn * DECK[1]))
    z0, z1 = DECK[2], DECK[3]
    slab(b, (x0, x1, z0, z1), DECK_Y, 0.6, PLANK, studs=True)
    for cx in (x0 + 0.7, x1 - 0.7):
        for cz in (z0 + 0.7, z1 - 0.7):
            b.cyl([cx, (DECK_Y - 0.6) / 2.0, cz], [1.2, DECK_Y - 0.6, 1.2], TIMBER)
    sx0, sx1 = sorted((sgn * 80.0, sgn * 88.0))
    for xa, xb in ((x0, sx0), (sx1, x1)):
        b.box([(xa + xb) / 2.0, DECK_Y + 0.6, z1 - 0.2], [xb - xa, 1.2, 0.4], TIMBER)
    b.box([(x0 + x1) / 2.0, DECK_Y + 0.6, z0 + 0.2], [x1 - x0, 1.2, 0.4], TIMBER)
    for xx in (x0 + 0.2, x1 - 0.2):
        b.box([xx, DECK_Y + 0.6, (z0 + z1) / 2.0], [0.4, 1.2, z1 - z0 - 0.8], TIMBER)
    stairs(isle, "z", -52.0, z1, sx0, sx1, 0.0, DECK_Y, TIMBER, rise=2.0)
    # a spyglass on a tripod, a lantern, a hammock between trunk and post
    b.box([x + sgn * 5.0, DECK_Y + 1.0, z - 5.0], [0.4, 2.0, 0.4], IRON, material="metal")
    b.box([x + sgn * 5.0, DECK_Y + 2.2, z - 5.0], [0.4, 0.4, 2.2], "#c8a040", material="metal", collide=False)
    lamp(isle, x - sgn * 6.4, z - 6.4, DECK_Y, h=2.6)
    b.box([x + sgn * 4.0, DECK_Y + 0.3, z + 5.4], [3.2, 0.6, 1.2], "#c8b488")
    b.rig("islarex_vines", x, 34.0, z, w=14.0, n=5, seed=sgn * 4.0, ring=1)
    isle.loot(x - sgn * 4.0, DECK_Y, z + 5.0, "gem", "the kapok lookout")
    b.landmark(x, z, "the west lookout" if sgn < 0 else "the east lookout")


def _camp(isle: Isle, sgn: float) -> None:
    """The naturalist's camp: a low plank floor, two striped tents, a big
    iron cage with its door torn off, specimen crates, the table with the
    microscope and the jars, the campfire and its spit, a flag, a sign."""
    b = isle.b
    x0, x1 = sorted((sgn * CAMP[0], sgn * CAMP[1]))
    z0, z1 = CAMP[2], CAMP[3]
    slab(b, (x0, x1, z0, z1), 1.0, 1.0, PLANK, studs=True)
    y = 1.0

    def X(u: float) -> float:
        return sgn * u
    stripe = "#c8302a" if sgn < 0 else "#2a6ab8"
    # the tents: canvas walls, a stepped ridge, a dark door, guy pegs
    for tx in (80.0, 97.0):
        cx, cz = X(tx), -39.0
        b.box([cx, y + 2.0, cz], [7.0, 4.0, 6.0], CANVAS)
        for k, (w, h) in enumerate(((7.6, 1.0), (5.4, 1.0), (3.2, 1.0), (1.2, 0.8))):
            b.box([cx, y + 4.0 + k + h / 2.0, cz], [w, h, 6.4], CANVAS if k % 2 == 0 else stripe)
        b.box([cx, y + 1.6, cz + 3.06], [2.4, 3.2, 0.12], "#3a2a1a", collide=False)
        b.box([cx, y + 4.1, cz + 3.08], [7.0, 0.3, 0.12], stripe, collide=False)
    # the cage: iron bars on a frame, the door torn off and lying in front
    cx, cz = X(96.0), -27.0
    for k in range(9):
        u = -4.0 + k * 1.0
        b.box([cx + u, y + 4.0, cz - 4.0], [0.3, 8.0, 0.3], IRON, material="metal")
        b.box([cx + u if sgn > 0 else cx - u, y + 4.0, cz + 4.0], [0.3, 8.0, 0.3], IRON, material="metal") \
            if abs(u) > 1.6 else None
    for k in range(7):
        w = -3.0 + k * 1.0
        b.box([cx - 4.0, y + 4.0, cz + w], [0.3, 8.0, 0.3], IRON, material="metal")
        b.box([cx + 4.0, y + 4.0, cz + w], [0.3, 8.0, 0.3], IRON, material="metal")
    b.box([cx, y + 8.2, cz], [8.6, 0.4, 8.6], IRON, material="metal")
    b.box([cx + sgn * 1.0, y + 0.2, cz + 6.2], [3.4, 0.4, 0.5], IRON, material="metal")
    b.rig("islarex_cage", cx + 1.6, y, cz + 4.0, h=8.0, seed=sgn)
    b.box([cx - 1.0, y + 0.3, cz - 1.0], [2.6, 0.6, 0.8], BONE)
    b.box([cx + 1.4, y + 0.25, cz + 0.6], [0.6, 0.5, 2.4], BONE_DARK)
    isle.loot(cx, y, cz, "bar", "the broken cage")
    # specimen crates, the table, the jars, the microscope
    for k, (u, v) in enumerate(((76.0, -24.0), (79.0, -24.4), (76.6, -27.2))):
        crate(isle, X(u), v, 2.6 - (k % 2) * 0.4, y=y)
    crate(isle, X(77.4), -25.0, 1.8, y=y + 2.6)
    tx, tz = X(86.0), -30.0
    b.box([tx, y + 1.5, tz], [6.0, 0.3, 3.0], "#8a5a34")
    for ex in (-2.6, 2.6):
        for ez in (-1.2, 1.2):
            b.box([tx + ex, y + 0.7, tz + ez], [0.3, 1.4, 0.3], "#6a4428")
    b.cyl([tx - 1.6, y + 2.25, tz], [0.9, 1.2, 0.9], "#bfe8ff", material="glass", alpha=0.6, collide=False)
    b.sphere([tx - 1.6, y + 2.1, tz], [0.5, 0.5, 0.5], EGG_SPOT, collide=False)
    b.box([tx + 1.2, y + 1.85, tz], [0.8, 0.4, 0.8], "#3a3a40", material="metal", collide=False)
    b.box([tx + 1.2, y + 2.6, tz], [0.3, 1.2, 0.3], "#c8a040", material="metal", collide=False)
    b.box([tx + 0.2, y + 1.68, tz + 0.6], [1.6, 0.06, 1.0], "#f0e4c0", collide=False)
    isle.loot(tx, y + 1.65, tz - 0.6, "any", "the naturalist's table")
    # the campfire and its spit
    isle.campfire(X(90.0), -26.5, y)
    b.rig("rr_smoke", X(90.0), y + 1.6, -26.5, wind=[0.3, 0.6], rate=0.3, h=10.0, size=0.9, colour="#c8c0b8")
    # a flag and the sign
    isle.flag(X(102.0), -44.0, y, stripe, h=10.0, skull=False)
    sign(isle, X(80.0), -21.4, "DO NOT FEED THE REX", face="z+", y=y)
    lamp(isle, X(103.0), -22.0, y, h=4.0)
    b.landmark(X(88.0), -33.0, "the west camp" if sgn < 0 else "the east camp")


def _nest(isle: Isle, sgn: float) -> None:
    """A nest of giant eggs in a ring of boulders, the straw trodden flat,
    one egg cracking open now and then."""
    b = isle.b
    cx, cz = sgn * NEST[0], NEST[1]
    b.cyl([cx, 0.04, cz], [15.0, 0.08, 15.0], "#c8a458", collide=False)
    for k in range(11):
        a = k * math.tau / 12.0 + (0.0 if sgn > 0 else math.pi)
        if abs(math.sin(a) * sgn + 1.0) < 0.3:
            continue                                  # the way in, towards the river
        boulder(isle, cx + math.sin(a) * 9.0, cz + math.cos(a) * 9.0, 2.8, BASALT, y=0.0, seed=k)
    for k, (dx, dz) in enumerate(((0.0, 0.0), (2.6, 1.8), (-2.4, 2.0), (1.6, -2.6), (-2.2, -2.2))):
        h = 3.8 - (k % 2) * 0.5
        b.sphere([cx + dx, h / 2.0, cz + dz], [2.8, h, 2.8], EGG)
        b.sphere([cx + dx + 0.6, h * 0.66, cz + dz + 1.1], [0.7, 0.7, 0.4], EGG_SPOT, collide=False)
    b.rig("islarex_hatch", cx - sgn * 4.4, 0.08, cz - 0.4, seed=sgn * 7.0)
    isle.loot(cx - sgn * 5.0, None, cz + 3.2, "gem", "the nest of giant eggs")
    isle.dig(cx + sgn * 4.0, None, cz + 4.0, "the nest of giant eggs")
    b.landmark(cx, cz, "the west nest" if sgn < 0 else "the east nest")


def _skull(isle: Isle, sgn: float) -> None:
    """The horned skull of a triceratops half sunk in the meadow: the frill
    a wall to hide behind, the brow horns jutting, the beak."""
    b = isle.b
    cx, cz = sgn * SKULL[0], SKULL[1]
    b.box([cx, 4.0, cz - 3.0], [12.0, 8.0, 1.8], BONE_DARK)
    for k in range(5):
        b.cone([cx - 4.8 + k * 2.4, 8.8, cz - 3.0], [1.4, 1.6, 1.4], BONE, collide=False)
    b.box([cx, 2.0, cz + 1.0], [6.0, 4.0, 6.2], BONE)
    b.box([cx, 1.4, cz + 5.0], [3.6, 2.8, 2.0], BONE)
    b.box([cx, 0.9, cz + 6.5], [2.2, 1.8, 1.0], BONE_DARK)
    for e in (-1.7, 1.7):
        b.box([cx + e, 2.6, cz + 2.3], [1.2, 1.0, 0.1], "#3a2a20", collide=False)
        b.cone([cx + e, 4.6, cz + 2.4], [1.4, 3.2, 1.4], TOOTH)
    b.cone([cx, 3.4, cz + 5.4], [1.0, 1.2, 1.0], TOOTH)
    isle.loot(cx - sgn * 2.0, None, cz - 5.6, "any", "behind the horned skull")
    isle.dig(cx + sgn * 6.0, None, cz + 6.0, "the horned skull")
    b.landmark(cx, cz, "the west horned skull" if sgn < 0 else "the east horned skull")


def _grove(isle: Isle, sgn: float) -> None:
    """A stand of bamboo on the shore: tall banded stalks, solid."""
    b = isle.b
    rng = isle.rng
    x0, x1 = sorted((sgn * GROVE[0], sgn * GROVE[1]))
    for k in range(18):
        x = x0 + 1.0 + (k % 6) * (x1 - x0 - 2.0) / 5.0 + rng.uniform(-0.5, 0.5)
        z = GROVE[2] + 1.6 + (k // 6) * 7.6 + rng.uniform(-0.8, 0.8)
        h = rng.uniform(12.0, 19.0)
        b.cyl([x, h / 2.0, z], [0.9, h, 0.9], BAMBOO)
        for j in range(1, int(h // 3.0)):
            b.cyl([x, j * 3.0, z], [1.0, 0.24, 1.0], BAMBOO_BAND, collide=False)
        b.sphere([x, h + 0.6, z], [3.0, 1.6, 3.0], "#7aa83a", collide=False)
    isle.loot((x0 + x1) / 2.0, None, GROVE[2] - 3.0, "any", "the bamboo grove")
    isle.dig((x0 + x1) / 2.0, None, GROVE[3] + 4.0, "the bamboo grove")


def _cycad(isle: Isle, x: float, z: float, y: float, h: float) -> None:
    b = isle.b
    b.cyl([x, y + h / 2.0, z], [1.6, h, 1.6], "#6a5a3a")
    for k in range(3):
        b.cyl([x, y + 1.2 + k * 1.6, z], [1.8, 0.4, 1.8], "#5a4a2e", collide=False)
    for k in range(8):
        a = k * math.tau / 8.0
        b.box([x + math.sin(a) * 2.2, y + h + 0.4, z + math.cos(a) * 2.2], [0.5, 0.3, 4.4], "#3a8a34",
              collide=False, r=[0.35, a, 0.0])


def _treefern(isle: Isle, x: float, z: float, y: float, h: float) -> None:
    b = isle.b
    b.cyl([x, y + h / 2.0, z], [1.2, h, 1.2], "#4a3a26")
    for k in range(7):
        a = k * math.tau / 7.0 + 0.3
        b.box([x + math.sin(a) * 2.8, y + h - 0.2, z + math.cos(a) * 2.8], [0.6, 0.2, 5.6], FERN,
              collide=False, r=[-0.4, a, 0.0])


def _half(isle: Isle, sgn: float) -> None:
    b = isle.b
    rng = isle.rng

    def X(x: float) -> float:
        return sgn * x
    _hill(isle, sgn)
    _kapok(isle, sgn)
    _camp(isle, sgn)
    _nest(isle, sgn)
    _skull(isle, sgn)
    _grove(isle, sgn)
    for x, z, w, d in MOUNDS:
        mound(isle, X(x), z, [(w, d, 1.0), (w - 3.0, d - 3.0, 1.0)], (TURF2, TURF3), y=0.0)
        if w >= 10.0:
            _cycad(isle, X(x), z, 2.0, 4.5)
    for x, z, h in ((32.0, -52.0, 8.0), (70.0, -52.0, 9.0), (86.0, -4.0, 8.0), (102.0, -8.0, 9.5),
                    (76.0, 68.0, 8.0), (36.0, 22.0, 7.5), (104.0, 44.0, 8.5)):
        if isle.clear(X(x), z, 2.0):
            _treefern(isle, X(x), z, isle.top(X(x), z), h)
    for x, z in ((106.0, -32.0), (106.0, 4.0), (107.0, 24.0), (106.0, 52.0), (104.0, 74.0), (30.0, 86.0),
                 (50.0, 87.0), (78.0, 86.0), (96.0, 80.0)):
        px, pz = X(x + rng.uniform(-1.0, 1.0)), z + rng.uniform(-1.0, 1.0)
        if isle.clear(px, pz, 2.0):
            isle.palm(px, pz, h=rng.uniform(11.0, 15.0))
    for k in range(10):
        x, z = X(rng.uniform(34.0, 100.0)), rng.uniform(-50.0, 70.0)
        if isle.clear(x, z, 3.0) and abs(isle.top(x, z, 3.0)) < 0.2:
            fern(isle, x, z, colour=(FERN, FERN_DARK, "#5ab048")[k % 3], size=rng.uniform(0.8, 1.4))
    # orchids and lilies by the river
    for k, (x, z) in enumerate(((34.0, -30.0), (33.0, 12.0), (12.0, 40.0), (11.0, 54.0), (34.0, -44.0))):
        y = isle.top(X(x), z)
        b.cyl([X(x), y + 0.6, z], [0.3, 1.2, 0.3], "#3a7a2a")
        b.sphere([X(x), y + 1.4, z], [1.0, 0.7, 1.0], ORCHID if k % 2 else LILY, collide=False)
    # the wrecked dinghy on the beach
    dx, dz = X(70.0), 84.0
    y = isle.top(dx, dz)
    b.box([dx, y + 0.6, dz], [3.4, 1.2, 8.0], "#7a5030")
    b.box([dx, y + 1.25, dz], [2.6, 0.1, 7.0], "#5a3a20", collide=False)
    b.box([dx + sgn * 0.6, y + 1.45, dz + 2.0], [0.3, 0.3, 4.4], TIMBER, collide=False)
    # giant footprints in the mud, down from the falls
    for k, (x, z, a) in enumerate(((12.0, -70.0, 0.1), (13.0, -52.0, -0.05), (36.0, -44.0, 0.5),
                                   (44.0, -28.0, 0.2), (46.0, -10.0, 0.0), (44.0, 12.0, -0.2))):
        _footprint(isle, X(x), z, sgn * a)
    # X's and loot round the wing
    isle.dig(X(84.0), None, 84.0, "the south beach")
    isle.dig(X(54.0), None, -36.0, "the meadow")
    isle.loot(X(106.0), None, -12.0, "any", "the shore")
    isle.loot(X(44.0), None, 84.0, "any", "the south beach")
    isle.loot(X(60.0), 2.0, 52.0, "any", "the meadow mound")
    isle.loot(X(36.0), None, -56.0, "any", "the cliff foot")
    isle.flag(X(108.0), -40.0, None, "#c8302a" if sgn < 0 else "#2a6ab8", h=11.0)


def _footprint(isle: Isle, x: float, z: float, a: float) -> None:
    b = isle.b
    y = isle.top(x, z) + 0.05
    c, s = math.cos(a), math.sin(a)
    b.box([x, y, z], [2.6, 0.08, 2.6], MUD, collide=False, r=[0.0, a, 0.0])
    for k, ang in enumerate((-0.45, 0.0, 0.45)):
        u, v = math.sin(ang) * 2.6, math.cos(ang) * 2.6
        b.box([x + u * c + v * s, y, z - u * s + v * c], [0.9, 0.08, 2.6], MUD, collide=False,
              r=[0.0, a + ang, 0.0])


# ================================================================== rigs
def _life(isle: Isle) -> None:
    b = isle.b
    for sgn in (-1.0, 1.0):
        b.rig("islarex_ptero", sgn * 60.0, 44.0, -96.0, r=30.0, n=3, seed=sgn * 2.0)
        b.rig("islarex_brachio", sgn * 66.0, 0.0, -164.0, n=2, seed=sgn * 5.0, hat=1 if sgn > 0 else 0)
        b.rig("islarex_stego", sgn * 58.0, CLIFF_H + 0.2, -112.0, w=30.0, seed=sgn * 3.0)
        b.rig("islarex_raptors", sgn * 60.0, 0.0, -38.0, r=16.0, n=3, seed=sgn * 4.0)
        b.rig("islarex_compys", sgn * 62.0, 0.1, 80.0, r=14.0, n=6, seed=sgn * 6.0)
        b.rig("islarex_butterflies", sgn * 34.0, 2.0, -20.0, r=8.0, n=5, seed=sgn * 1.5)
        b.rig("islarex_butterflies", sgn * 52.0, 2.0, 30.0, r=10.0, n=4, seed=sgn * 2.5)
        b.rig("islarex_ripples", sgn * 46.0, 0.12, -10.0, r=1.4, seed=sgn)
        b.rig("islarex_ferns", sgn * 40.0, 0.0, -24.0, points=[[sgn * 40.0, 0.0, -24.0], [sgn * 72.0, 0.0, -10.0],
                                                             [sgn * 36.0, 0.0, 34.0], [sgn * 80.0, 0.0, 48.0],
                                                             [sgn * 98.0, 0.0, 14.0], [sgn * 58.0, 0.0, -48.0]],
              seed=sgn * 9.0)
        b.rig("islarex_steam", sgn * 38.0, 0.1, -36.0, rate=0.5, h=8.0, seed=sgn * 11.0)
        b.rig("pb_parrots", sgn * 84.0, 30.0, -60.0, r=14.0, n=4, seed=sgn * 3.0)
        b.rig("rr_surf", sgn * (SHORE_X + 6.5), SEA_TOP + 0.3, -40.0, w=80.0, yaw=sgn * math.pi / 2.0)
        b.rig("rr_surf", sgn * (SHORE_X + 6.5), SEA_TOP + 0.3, 60.0, w=50.0, yaw=sgn * math.pi / 2.0)
        b.rig("pb_crabs", sgn * 30.0, 0.1, 88.0, q=(sgn * 96.0, 0.1, 88.0), n=4, seed=sgn * 3.0)
    b.rig("islarex_dragonflies", 0.0, 1.5, -60.0, r=6.0, n=4, seed=1.0)
    b.rig("islarex_dragonflies", 0.0, 1.5, 0.0, r=24.0, n=5, seed=4.0)
    b.rig("islarex_leaves", 0.0, SEA_TOP + 0.05, -84.0,
          path=[[0.0, SEA_TOP + 0.05, -84.0], [0.0, SEA_TOP + 0.05, -38.0], [25.0, SEA_TOP + 0.05, -38.0],
                [25.0, SEA_TOP + 0.05, 28.0], [0.0, SEA_TOP + 0.05, 28.0], [0.0, SEA_TOP + 0.05, 96.0]], n=10)
    b.rig("rr_surf", 0.0, SEA_TOP + 0.3, SOUTH + 6.5, w=2 * SHORE_X - 10.0, yaw=0.0)
    b.rig("rr_gulls", 0.0, 40.0, 100.0, r=40.0, n=4, seed=6)
    b.rig("pb_dolphins", 0.0, SEA_TOP, 140.0, r=30.0, n=3, seed=3.0)
    b.rig("rr_weather", 0.0, 0.0, 0.0, weather="mist", wind=[0.3, 0.2])


# ============================================================ the Rex's trail
TRAIL_C = [(0.0, -112.0), (0.0, -91.0), (0.0, -62.0), (0.0, -38.0), (0.0, 28.0), (0.0, 46.0)]
TRAIL_E = [(25.0, -38.0), (42.0, -44.0), (60.0, -58.0), (76.0, -8.0), (50.0, 8.0), (44.0, 40.0),
           (78.0, 48.0), (62.0, 74.0), (32.0, 78.0), (25.0, 28.0)]
LINKS_C = [(0, 1), (1, 2), (2, 3), (4, 5)]
LINKS_E = [(0, 1), (1, 2), (1, 3), (3, 4), (4, 5), (5, 6), (3, 6), (6, 7), (7, 8), (5, 9), (8, 5)]


def _trail(isle: Isle) -> None:
    """The Rex's trail (``rex`` marks): the den, the pool, down the river,
    out along both banks and round both wings.  Node 0 is the den."""
    b = isle.b
    nodes = list(TRAIL_C)
    base_e = len(nodes)
    nodes += TRAIL_E
    base_w = len(nodes)
    nodes += [(-x, z) for x, z in TRAIL_E]
    links = list(LINKS_C) + [(3, base_e), (3, base_w), (4, base_e + 9), (4, base_w + 9)]
    for a, c in LINKS_E:
        links.append((base_e + a, base_e + c))
        links.append((base_w + a, base_w + c))
    to = {i: [] for i in range(len(nodes))}
    for a, c in links:
        to[a].append(c)
        to[c].append(a)
    for i, (x, z) in enumerate(nodes):
        b.mark("rex", x, isle.top(x, z, 8.0), z, i=i, to=sorted(to[i]))


def _wallow(isle: Isle, sgn: float) -> None:
    """The Rex's mud wallow: a sunken patch of churned mud in the meadow,
    the bones of its last meals sticking out of it, footprints all round."""
    b = isle.b
    x0, x1 = sorted((sgn * WALLOW[0], sgn * WALLOW[1]))
    z0, z1 = WALLOW[2], WALLOW[3]
    cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    for k, (dx, dz, w, d) in enumerate(((-3.0, -2.0, 4.4, 0.9), (2.4, 3.0, 0.9, 3.6), (3.6, -3.6, 3.0, 0.8))):
        b.box([cx + sgn * dx, WALLOW_BED + 0.45, cz + dz], [w, 0.9, d], BONE if k % 2 else BONE_DARK)
    b.box([cx - sgn * 4.0, WALLOW_BED + 0.8, cz + 4.0], [2.6, 1.6, 2.2], BONE)
    b.box([cx - sgn * 4.0, WALLOW_BED + 0.9, cz + 5.16], [1.8, 0.5, 0.12], "#2a2018", collide=False)
    b.rig("islarex_ripples", cx + sgn * 1.0, WALLOW_BED + 0.05, cz - 1.0, r=2.2, seed=sgn * 2.0)
    b.rig("islarex_dragonflies", cx, WALLOW_BED + 2.4, cz, r=6.0, n=2, seed=sgn * 3.0)
    isle.loot(cx + sgn * 4.6, WALLOW_BED, cz + 3.4, "any", "the Rex's wallow")
    for x, z, a in ((x0 - 2.0, z0 + 2.0, 0.6), (x1 + 2.0, z1 - 1.0, -0.4), (cx, z1 + 2.4, 0.1)):
        _footprint(isle, x, z, a)
    b.landmark(cx, cz, "the west wallow" if sgn < 0 else "the east wallow")


def _wilds(isle: Isle) -> None:
    """The meadows are never left flat: low lumps of turf over the wings,
    dunes on the beach, solid clumps of jungle -- all kept off the paths,
    the marks and (the jungle) the Rex's trail."""
    b = isle.b
    feats = [HILL, DECK, (80.0, 88.0, -68.0, -50.0), CAMP, (52.0, 72.0, 12.0, 32.0), (83.0, 101.0, 26.0, 42.0),
             GROVE, WALLOW, (0.0, 38.0, -100.0, 92.0), (0.0, 30.0, -100.0, -86.0), (32.0, 42.0, -12.0, 2.0),
             (94.0, 112.0, -22.0, 22.0), (100.0, 112.0, -100.0, 92.0)]
    for x, z, w, d in MOUNDS:
        feats.append((x - w / 2.0, x + w / 2.0, z - d / 2.0, z + d / 2.0))
    keep = Keep(feats, margin=1.5)
    for r in isle.trails:
        keep.add(r, 1.0)
    for kind in ("dig", "loot", "rex", "idol"):
        for m in b.points.get(kind) or []:
            x, z = m["p"][0] - b.ox, m["p"][2] - b.oz
            keep.add((x - 3.0, x + 3.0, z - 3.0, z + 3.0), 0.5)
    lumps(isle, (34.0, 100.0, -60.0, 72.0), 6, keep, (TURF2, TURF3, "#72bc54"), size=(14.0, 22.0),
          rise=(1.0, 1.3), steps=3)
    lumps(isle, (34.0, 100.0, -60.0, 72.0), 20, keep, (TURF2, TURF3), size=(6.0, 12.0), rise=(0.7, 1.2))
    lumps(isle, (20.0, 100.0, 76.0, 91.0), 7, keep, ("#f0dca8", SAND), size=(5.0, 9.0), rise=(0.5, 0.8), steps=1)
    # the jungle keeps off the Rex's trail
    nodes = {m["i"]: (m["p"][0] - b.ox, m["p"][2] - b.oz) for m in b.points.get("rex") or []}
    for m in b.points.get("rex") or []:
        a = nodes[m["i"]]
        for j in m.get("to") or []:
            c = nodes[j]
            n = max(1, int(math.hypot(c[0] - a[0], c[1] - a[1]) / 3.0))
            for k in range(n + 1):
                x, z = a[0] + (c[0] - a[0]) * k / n, a[1] + (c[1] - a[1]) * k / n
                keep.add((x - 4.4, x + 4.4, z - 4.4, z + 4.4), 0.0)
    clumps(isle, (34.0, 104.0, -64.0, 72.0), 26, keep, ("#2e7a2a", "#3a8a34", "#46963c"), size=(2.4, 4.6))


# ================================================================== meta
def _meta(isle: Isle) -> None:
    b = isle.b
    for x, z, name in ((0.0, -40.0, "the river"), (-SHIP_X, 0.0, "the Scarlet Queen"),
                       (SHIP_X, 0.0, "the Blue Marlin"), (0.0, 84.0, "the south beach")):
        b.landmark(x, z, name)
    b.camera(0.0, 46.0, 112.0, 0.0, 10.0, -30.0)
    b.camera(-104.0, 30.0, 58.0, -10.0, 8.0, -30.0)
    b.camera(40.0, 22.0, -44.0, 0.0, 14.0, -100.0)
    b.camera(-30.0, 10.0, 16.0, 0.0, 8.0, -5.0)
    b.extra.update({"twist": "rex", "water": SEA_TOP, "rex_every": [46.0, 62.0], "rex_for": 40.0, "warn": 6.0,
                    "accent": "#9ad04a", "twist_line": "the T-Rex is out of its lair"})


def build(b: ArenaArea) -> None:
    rng = random.Random(0x7E3)
    isle = Isle(b, rng)
    _land(isle)
    _edges(isle)
    _lair(isle)
    _talus(isle)
    _mesa(isle)
    _arch(isle)
    _half(isle, -1.0)
    _half(isle, 1.0)
    _wallow(isle, -1.0)
    _wallow(isle, 1.0)
    _life(isle)
    _trail(isle)
    _wilds(isle)
    galleon(isle, "red", 0.0)
    galleon(isle, "blue", 0.0)
    _meta(isle)
