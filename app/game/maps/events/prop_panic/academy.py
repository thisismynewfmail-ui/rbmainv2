"""Hollowmere Academy -- a school of wizardry in a grey castle on a crag over
a misty loch, at night, under a moon the size of a cartwheel.

Layout (north is -z; the loch is to the south)::

    z -165 ======= the north cliff: the standing stones, pines, the herb beds ======
    z -112     +-- POTIONS (library over) --+--- THE GREAT HALL ---+-- KITCHENS --+ GREAT
               |   (cauldrons, shelves)     | (four house tables,  | (transfig.   | TOWER
    OWLERY ==  |                            |  floating candles,   |  over)       | trophies,
    bridge ==  |  the chess lawn west       |  the high table)     |              | divination,
    (pinnacle) +-- CHARMS (dormitory over) -+- ENTRANCE HALL -----+-- COMMON ----+ astronomy
               |  BELL TOWER (detention:    |  (grand staircase,  | (study over) | greenhouses
               |  the seekers' pen)         |   the gallery)      |              |
    z  -34     +----------------------------+------ doors --------+--------------+
               the front terrace: rose garden, fountain, topiary, the grumbling willow
    z   22  ============ the crag's face: the grand stairs down to the grounds ============
               the broom pitch (stands, hoops)   the old oak mound   the groundskeeper's
                                                                      hut, pumpkin patch
    z  118  ============ the shore: the boathouse and its jetty, the loch ==============

The crag is 8 high; the castle's ground floor is at 9 and its upper floor at
24, with the great hall and the entrance hall open through both.  The seekers
wait in the bell tower's detention hall (the ``pen`` portcullis onto the
terrace).  The twist is the transfiguration (the rules' ``transfig``): the
bell tolls and every hider becomes the same thing.
"""
from __future__ import annotations

import math
import random
from typing import List, Sequence, Tuple

from ..kit import (ArenaArea, Surfaces, backdrop, carve, crenels, flight, ground, letters,
                   perimeter, plate, rect, sign_decal, slab, wall_sign)
from . import catalogue as cat
from . import furniture as fx
from .catalogue import B, C, K, R, S, place, stamp
from .grounds import (Layer, Spots, battlements, boulder, cone_roof, flowers, rail, rig, scatter,
                      skirt_ring, stepped_roof)
from .rooms import (DECAL_TILE, PAINT, covering, door_holes, grow, openings, paint, pen_door,
                    tiled, trim, window)

HALF = (190.0, 165.0)
SKY = {"top": "#0d0a24", "horizon": "#4a3a72", "sun": [-0.35, 0.5, 0.6], "clouds": 0.25,
       "tint": "#c8b8ff"}
AMBIENT = "#6e6898"
GROUND = "#3e6238"
FOG = 640.0

# ---------------------------------------------------------------- palette
STONE = "#a6a2ae"
STONE_DARK = "#76727f"
STONE_LIGHT = "#c6c2cc"
ROCK = "#6c6878"
ROCK_DARK = "#585466"
TURF = "#3e6238"
SLATE = "#3a4262"
PATH = "#b8ae98"
GRAVEL = "#9a9284"
GOLD = "#d8b048"
VIOLET = "#5a3a8a"
OAK = "#6a4428"
OAK_DARK = "#4a2e1a"
PARCH = "#e8dcb8"
TRIM = "#d8d2dc"
WATER = "#4a7ab4"
IRONWORK = "#2a2a32"
RAVEN, EMBER, THORN, HOLLOW = "#2a4a9a", "#b8342a", "#3a7a3a", "#d8a830"
HOUSES = [RAVEN, EMBER, THORN, HOLLOW]

# ---------------------------------------------------------------- the plan
BASE = 8.0                     # the crag's rock top; its turf is a hair over
TURF_TOP = 8.2
T, P = 1.4, 0.6
F1, C1 = 9.0, 23.0
F2, C2 = 24.0, 37.4
WALL_TOP = 38.4
ROOF = WALL_TOP + 1.0
X0, X1, Z0, Z1 = -66.0, 66.0, -112.0, -34.0
IX0, IX1, IZ0, IZ1 = X0 + T, X1 - T, Z0 + T, Z1 - T
ZM = -62.0                     # front rooms | back rooms
XL, XR = -40.0, 40.0           # the great hall's side walls
XA, XB = -16.0, 16.0           # the entrance hall's side walls
GALLERY_Z = -52.0              # the gallery over the entrance hall's north end
STAIR_BOTTOM = -38.0
HALL = rect(XL + P / 2.0, XR - P / 2.0, IZ0, ZM - P / 2.0)
ENTRY = rect(XA + P / 2.0, XB - P / 2.0, ZM + P / 2.0, IZ1)
STAIRS = [(XA + P / 2.0, XA + P / 2.0 + 6.0), (XB - P / 2.0 - 6.0, XB - P / 2.0)]
GD = F1 + 11.0                 # a ground-floor door's head
UD = F2 + 11.0
SIDE_DOOR = (-61.0, -53.0)     # the entrance hall's doors left and right (under the gallery)
# the great tower (trophies, divination, astronomy) and the bell tower (the pen)
GT = rect(X1, 92.0, Z0, -86.0)
GT_IN = rect(X1, GT[1] - T, GT[2] + T, GT[3] - T)
F3 = 39.0                      # the great tower's open deck
FL1 = (69.0, 83.0, GT_IN[2], GT_IN[2] + 6.0)     # x0, x1, z0, z1
FL2 = (69.0, 83.0, GT_IN[3] - 6.0, GT_IN[3])
BT = rect(-92.0, X0, -60.0, Z1)
PEN_DOOR = (-84.0, -74.0)
CRAG = rect(-150.0, 150.0, -HALF[1], 22.0)
PINNACLE = rect(-180.0, -160.0, -118.0, -86.0)
OWLERY = rect(-177.0, -163.0, -110.0, -94.0)
BRIDGE = rect(-160.0, -150.0, -106.0, -98.0)
LOCH = rect(-HALF[0], HALF[0], 118.0, HALF[1])       # inside the walls: they stand on the shore
LOCH_BED = -3.0
WATER_Y = -0.6
ROSES = rect(-146.0, -104.0, -20.0, 12.0)
WILLOW = rect(60.0, 100.0, -20.0, 14.0)
HUMMOCKS = [(156.0, 184.0, -150.0, -120.0), (154.0, 186.0, -100.0, -70.0),
            (158.0, 184.0, -40.0, -14.0), (156.0, 186.0, 22.0, 50.0), (150.0, 186.0, 76.0, 104.0)]


def _w(b, axis: str, at: float, t: float, lo: float, hi: float, y0: float, y1: float, colour: str,
       doors: Sequence[Tuple[float, float, float, float]] = (),
       windows: Sequence[Tuple[float, float, float, float]] = (), frame: str = TRIM,
       out: int = 1, glass: bool = True, trims: bool = True) -> None:
    """A wall with doorways (start, end, bottom, top) and glazed, framed
    windows (start, end, sill, top)."""
    openings(b, axis, at, t, lo, hi, y0, y1, colour, list(doors) + list(windows))
    for a, c, sill, top in windows:
        if glass:
            if axis == "z":
                b.box([at, (sill + top) / 2.0, (a + c) / 2.0], [t * 0.3, top - sill, c - a],
                      "#9ab8d8", material="glass", alpha=0.42)
            else:
                b.box([(a + c) / 2.0, (sill + top) / 2.0, at], [c - a, top - sill, t * 0.3],
                      "#9ab8d8", material="glass", alpha=0.42)
        if frame:
            window(b, axis, at, t, a, c, sill, top, frame, out=out)
    if trims and frame:
        for a, c, bottom, top in doors:
            if top < y1 - 0.8:
                trim(b, axis, at, t, a, c, max(y0, bottom), top, frame)


def _flat(b: ArenaArea, x: float, y: float, z: float, w: float, h: float, colour: str,
          decal: str, facing: str, depth: float = 0.2) -> None:
    """Something flat hung on a wall -- a banner, a board -- printed on the
    side that faces ``facing``, its back on the wall at (x, z)."""
    turn = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}[facing]
    out = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}[facing]
    b.box([x + out[0] * depth / 2.0, y, z + out[1] * depth / 2.0], [w, h, depth], colour,
          r=[0.0, turn, 0.0], decal=decal)


# ================================================================ furniture
def house_table(length: float) -> List[cat.Part]:
    """A long house table along z with its two benches."""
    parts = fx.table(4.0, length, top=OAK, legs=OAK_DARK)
    for sx in (-1, 1):
        parts += [B(sx * 3.3, 1.5, 0.0, 1.8, 0.3, length - 1.0, OAK_DARK),
                  B(sx * 3.3, 0.0, -length / 2.0 + 1.5, 0.4, 1.5, 0.4, OAK_DARK),
                  B(sx * 3.3, 0.0, length / 2.0 - 1.5, 0.4, 1.5, 0.4, OAK_DARK),
                  B(sx * 3.3, 0.0, 0.0, 0.4, 1.5, 0.4, OAK_DARK)]
    return parts


def throne(colour: str = VIOLET) -> List[cat.Part]:
    return [B(0.0, 0.0, 0.0, 2.6, 1.8, 2.4, OAK_DARK),
            R(0.0, 1.8, 0.2, 2.2, 0.4, 2.0, colour),
            B(0.0, 1.8, -1.0, 2.6, 5.0, 0.4, OAK_DARK),
            B(0.0, 2.4, -0.76, 2.0, 3.6, 0.08, colour),
            B(-1.2, 1.8, 0.1, 0.3, 1.4, 2.2, OAK), B(1.2, 1.8, 0.1, 0.3, 1.4, 2.2, OAK),
            S(-1.0, 6.8, -1.0, 0.6, 0.6, 0.6, GOLD), S(1.0, 6.8, -1.0, 0.6, 0.6, 0.6, GOLD)]


def four_poster(colour: str) -> List[cat.Part]:
    """A four-poster bed, its head against the wall behind it (-z)."""
    parts = fx.bed(colour, 7.0, 10.0, frame=OAK_DARK)
    for sx in (-1, 1):
        for sz in (-1, 1):
            parts.append(B(sx * 3.55, 0.0, sz * 4.7, 0.5, 9.0, 0.5, OAK_DARK))
    parts += [B(0.0, 9.0, 0.0, 7.6, 0.5, 9.9, OAK_DARK),
              B(0.0, 6.2, -4.85, 6.6, 2.8, 0.12, colour),
              B(-3.55, 5.2, 0.0, 0.12, 3.8, 8.9, colour), B(3.55, 5.2, 0.0, 0.12, 3.8, 8.9, colour)]
    return parts


def desk(w: float = 6.0, d: float = 2.8, colour: str = OAK) -> List[cat.Part]:
    """A school desk on a closed front, a lip round its top."""
    return [B(0.0, 0.0, 0.0, w, 2.6, d, colour),
            B(0.0, 2.6, 0.0, w + 0.2, 0.3, d + 0.2, OAK_DARK),
            B(0.0, 0.4, d / 2.0 + 0.02, w - 0.8, 1.6, 0.04, OAK_DARK)]


def chalkboard(w: float = 12.0, h: float = 6.0) -> List[cat.Part]:
    """A board on the wall behind it (its back at z = 0), and its ledge."""
    return [B(0.0, 3.0, 0.2, w + 0.6, h + 0.6, 0.4, OAK_DARK),
            B(0.0, 3.3, 0.42, w, h, 0.04, "#2a3a2e"),
            B(0.0, 2.8, 0.5, w, 0.2, 0.6, OAK_DARK)]


def lectern() -> List[cat.Part]:
    return [C(0.0, 0.0, 0.0, 1.6, 0.3, 1.6, OAK_DARK), C(0.0, 0.3, 0.0, 0.5, 3.4, 0.5, OAK),
            B(0.0, 3.7, 0.0, 2.6, 0.4, 2.0, OAK_DARK), B(0.0, 4.1, 0.2, 2.2, 0.16, 1.6, PARCH)]


def round_table(r: float = 3.6, colour: str = "#5a3a6a", cloth: str = "#8a5aa8") -> List[cat.Part]:
    return [C(0.0, 0.0, 0.0, 1.6, 0.3, 1.6, OAK_DARK), C(0.0, 0.3, 0.0, 0.6, 2.4, 0.6, OAK_DARK),
            C(0.0, 2.7, 0.0, r, 0.3, r, colour), C(0.0, 3.0, 0.0, r - 0.4, 0.04, r - 0.4, cloth)]


def workbench(w: float = 10.0, d: float = 3.6) -> List[cat.Part]:
    """A potions bench: a heavy top on stone legs, a shelf under it."""
    return [B(0.0, 2.7, 0.0, w, 0.5, d, "#4a4048"),
            B(-w / 2.0 + 0.8, 0.0, 0.0, 1.0, 2.7, d - 0.4, STONE_DARK),
            B(w / 2.0 - 0.8, 0.0, 0.0, 1.0, 2.7, d - 0.4, STONE_DARK),
            B(0.0, 0.8, 0.0, w - 2.6, 0.3, d - 0.6, OAK_DARK)]


def hearth(w: float = 12.0) -> List[cat.Part]:
    """The kitchens' great hearth, its back to the wall behind it."""
    return [B(-w / 2.0 + 1.0, 0.0, 0.0, 2.0, 9.0, 3.0, STONE_DARK, dec="bricks"),
            B(w / 2.0 - 1.0, 0.0, 0.0, 2.0, 9.0, 3.0, STONE_DARK, dec="bricks"),
            B(0.0, 6.0, 0.0, w - 4.0, 3.0, 3.0, STONE_DARK, dec="bricks"),
            B(0.0, 0.0, -0.8, w - 4.0, 6.0, 1.4, "#2a201c"),
            B(0.0, 9.0, 0.2, w + 0.8, 0.6, 3.6, OAK_DARK),
            B(0.0, 0.0, 0.2, w - 4.0, 0.4, 1.4, "#3a3434"),
            B(-1.0, 0.4, 0.2, 1.8, 0.5, 0.7, OAK), B(0.8, 0.4, 0.3, 1.6, 0.5, 0.6, OAK_DARK),
            K(0.0, 0.9, 0.2, 2.0, 2.2, 1.0, "#ff8a2a", m="neon", ghost=True),
            K(0.5, 0.9, 0.1, 1.2, 1.5, 0.7, "#ffd23a", m="neon", ghost=True),
            B(0.0, 4.4, 0.4, w - 4.4, 0.2, 0.2, "#3a3a3a", m="metal")]


def statue(colour: str = STONE_LIGHT, h: float = 7.0) -> List[cat.Part]:
    """A robed wizard in stone on a plinth, his staff beside him."""
    return [B(0.0, 0.0, 0.0, 3.6, 1.6, 3.6, STONE_DARK),
            B(0.0, 1.6, 0.0, 2.6, h * 0.55, 2.0, colour),
            B(0.0, 1.6 + h * 0.55, 0.0, 2.0, h * 0.18, 1.6, colour),
            S(0.0, 1.6 + h * 0.73, 0.0, 1.4, 1.5, 1.4, colour),
            K(0.0, 1.6 + h * 0.73 + 1.2, 0.0, 1.6, 2.0, 1.6, colour),
            B(-0.4, 1.6 + h * 0.4, 0.95, 0.9, h * 0.3, 0.3, "#d8d4dc"),
            C(1.5, 1.6, 0.0, 0.3, h * 0.95, 0.3, colour),
            S(1.5, 1.6 + h * 0.95, 0.0, 0.7, 0.7, 0.7, "#b8a8ff", m="neon")]


def topiary_owl(colour: str = "#2e5e2a") -> List[cat.Part]:
    return [B(0.0, 0.0, 0.0, 2.6, 1.4, 2.6, "#8a7a6a"),
            S(0.0, 1.4, 0.0, 2.8, 3.0, 2.6, colour),
            S(0.0, 4.0, 0.1, 2.2, 2.0, 2.0, colour),
            K(-0.6, 5.6, 0.0, 0.6, 0.9, 0.6, colour), K(0.6, 5.6, 0.0, 0.6, 0.9, 0.6, colour)]


def double_case(w: float, h: float, seed: int) -> List[cat.Part]:
    """A free-standing bookcase, books on both faces (its spine along x)."""
    front = fx.bookcase(w, h, 1.8, colour=OAK_DARK, seed=seed)
    out = [dict(p) for p in front]
    for part in fx.bookcase(w, h, 1.8, colour=OAK_DARK, seed=seed + 5):
        q = dict(part)
        q["p"] = [-part["p"][0], part["p"][1], -part["p"][2] - 1.8]
        out.append(q)
    return out


def pawn(colour: str, h: float = 3.8, crown: bool = False) -> List[cat.Part]:
    """A chess piece too big to be anything but a chess piece."""
    parts = [C(0.0, 0.0, 0.0, 1.7, 0.4, 1.7, colour), C(0.0, 0.4, 0.0, 1.0, h - 1.4, 1.0, colour),
             S(0.0, h - 1.1, 0.0, 1.3, 1.1, 1.3, colour)]
    parts.append(K(0.0, h - 0.3, 0.0, 0.6, 0.8, 0.6, GOLD if crown else colour))
    return parts


# ================================================================ terrain
def _loch(b: ArenaArea) -> None:
    """The loch along the south: a bed three under the shore, a shelf to
    climb out by, the water a hair under the grass."""
    x0, x1, z0, z1 = LOCH
    slab(b, rect(x0, x1, z0 + 5.0, z1), LOCH_BED, 4.0, "#4a6a74")
    slab(b, rect(x0, x1, z0, z0 + 5.0), -1.5, 5.5, "#5a5048")
    b.box([0.0, WATER_Y - 0.05, (z0 + 5.0 + z1) / 2.0], [x1 - x0, 0.1, z1 - z0 - 5.0], WATER,
          material="glass", alpha=0.86, collide=False)
    b.box([0.0, -1.5 + 0.45, z0 + 2.5], [x1 - x0, 0.1, 5.0], WATER, material="glass",
          alpha=0.55, collide=False)


def _crag(b: ArenaArea, s: Surfaces, top: Layer, rng: random.Random) -> None:
    """The crag the castle stands on, the owlery's pinnacle across the gully,
    the bridge between them and the stairs down to the grounds."""
    s.lay(CRAG, BASE, ROCK)
    s.lay(PINNACLE, BASE, ROCK)
    for lo, hi, near in ((-12.0, 12.0, 38.0), (-100.0, -90.0, 34.0), (104.0, 114.0, 34.0)):
        flight(b, "z", near, CRAG[3], lo, hi, 0.0, TURF_TOP, STONE, fill=0.0)
    flight(b, "x", 166.0, CRAG[1], -62.0, -54.0, 0.0, TURF_TOP, STONE, fill=0.0)
    slab(b, BRIDGE, TURF_TOP, 1.4, STONE)
    for z in (BRIDGE[2] + 0.25, BRIDGE[3] - 0.25):
        rail(b, "x", z, BRIDGE[0], BRIDGE[1], TURF_TOP, STONE_DARK, h=3.0, t=0.5)
    # strata and buttresses of rock on the faces: tall, so not a way up
    for x in range(-140, 141, 18):
        if -16.0 < x < 16.0 or -104.0 < x < -86.0 or 100.0 < x < 118.0:
            continue
        h = rng.uniform(4.6, 7.6)
        b.box([x + rng.uniform(-2.0, 2.0), h / 2.0, CRAG[3] + 1.0], [rng.uniform(5.0, 9.0), h, 2.0],
              ROCK_DARK)
    for z in range(-150, 12, 20):
        h = rng.uniform(4.6, 7.4)
        if not (-66.0 < z < -50.0):
            b.box([CRAG[1] + 1.0, h / 2.0, z + rng.uniform(-2.0, 2.0)], [2.0, h, rng.uniform(5, 9)],
                  ROCK_DARK)
        if not (-110.0 < z < -94.0):
            b.box([CRAG[0] - 1.0, h / 2.0, z + rng.uniform(-2.0, 2.0)], [2.0, h, rng.uniform(5, 9)],
                  ROCK_DARK)
    for r in (rect(X0 - 2.0, X1 + 2.0, Z0 - 2.0, Z1 + 2.0), GT, BT, rect(-12.0, -8.0, -33.0, -27.0),
              rect(8.0, 12.0, -33.0, -27.0)):
        top.reserve(r)


# ================================================================ the castle
def _shell(b: ArenaArea) -> None:
    gs, gt = F1 + 3.0, F1 + 11.0
    us, ut = F2 + 3.0, F2 + 10.5
    tall_s, tall_t = F1 + 5.0, C2 - 4.0
    south_d = [(-7.0, 7.0, 0.0, F1 + 12.0)]
    south_w = [(-58.0, -50.0, gs, gt), (-40.0, -32.0, gs, gt), (-26.0, -20.0, gs, gt),
               (20.0, 26.0, gs, gt), (32.0, 40.0, gs, gt), (50.0, 58.0, gs, gt),
               (-58.0, -50.0, us, ut), (-40.0, -32.0, us, ut), (-26.0, -20.0, us, ut),
               (20.0, 26.0, us, ut), (32.0, 40.0, us, ut), (50.0, 58.0, us, ut),
               (-4.5, 4.5, F1 + 19.5, C2 - 2.0)]
    north_w = [(-58.0, -48.0, us, ut), (-32.0, -24.0, tall_s, tall_t),
               (-14.0, -6.0, tall_s, tall_t), (6.0, 14.0, tall_s, tall_t),
               (24.0, 32.0, tall_s, tall_t), (48.0, 58.0, gs, gt)]
    west_d = [(-96.0, -88.0, 0.0, GD)]
    west_w = [(-108.0, -100.0, F1 + 4.0, F1 + 10.0), (-72.0, -64.0, us, ut)]
    east_d = [(-104.0, -96.0, 0.0, GD), (-104.0, -96.0, F2, UD), (-60.0, -52.0, 0.0, GD)]
    east_w = [(-80.0, -70.0, gs, gt), (-80.0, -70.0, us, ut), (-60.0, -54.0, us, ut),
              (-44.0, -36.0, us, ut)]
    _w(b, "z", X0 + T / 2.0, T, Z0, Z1, BASE, WALL_TOP, STONE, west_d, west_w, out=-1)
    _w(b, "z", X1 - T / 2.0, T, Z0, Z1, BASE, WALL_TOP, STONE, east_d, east_w, out=1)
    _w(b, "x", Z0 + T / 2.0, T, IX0, IX1, BASE, WALL_TOP, STONE, (), north_w, out=-1)
    _w(b, "x", Z1 - T / 2.0, T, IX0, IX1, BASE, WALL_TOP, STONE, south_d, south_w, out=1)
    # the string course at the upper floor, and the plinth, where the walls
    # are outside walls
    for y, h, colour in ((F2 + 0.5, 1.0, STONE_LIGHT), (BASE + 1.6, 1.6, STONE_DARK)):
        slab(b, rect(X0 - 0.3, X1 + 0.3, Z1, Z1 + 0.3), y, h, colour)
        slab(b, rect(X0 - 0.3, X1, Z0 - 0.3, Z0), y, h, colour)
        slab(b, rect(X0 - 0.3, X0, Z0, BT[2]), y, h, colour)
        slab(b, rect(X1, X1 + 0.3, GT[3], Z1), y, h, colour)
    # the doorsteps through the outer walls
    slab(b, rect(-7.0, 7.0, IZ1, Z1), F1, 1.0, STONE_LIGHT)
    slab(b, rect(X0, IX0, -96.0, -88.0), F1, 1.0, STONE_LIGHT)
    slab(b, rect(IX1, X1, -60.0, -52.0), F1, 1.0, STONE_LIGHT)
    slab(b, rect(IX1, X1, -104.0, -96.0), F1, 1.0, STONE_LIGHT)
    slab(b, rect(IX1, X1, -104.0, -96.0), F2, 1.0, STONE_LIGHT)
    # the floors: ground, the upper floor round the open halls, the ceiling
    slab(b, rect(IX0, IX1, IZ0, IZ1), F1, F1 - BASE, "#8a8490")
    for r in (rect(IX0, XL - P / 2.0, IZ0, ZM - P / 2.0), rect(XR + P / 2.0, IX1, IZ0, ZM - P / 2.0),
              rect(IX0, XA - P / 2.0, ZM + P / 2.0, IZ1), rect(XB + P / 2.0, IX1, ZM + P / 2.0, IZ1),
              rect(XA + P / 2.0, XB - P / 2.0, ZM + P / 2.0, GALLERY_Z)):
        slab(b, r, F2, F2 - C1, "#e4dcd0")
    slab(b, rect(IX0, IX1, IZ0, IZ1), WALL_TOP, WALL_TOP - C2, "#3a3450")
    # the roof: a cap over the walls, battlements, the great hall's slates,
    # a spire over the entrance hall, slates over the front wings
    plate(b, carve(rect(X0 - 0.6, X1 + 0.6, Z0 - 0.6, Z1 + 0.6),
                   [rect(X1, X1 + 0.6, GT[2] - 0.6, GT[3]), rect(X0 - 0.6, X0, BT[2], BT[3] + 0.6)]),
          ROOF, 1.0, STONE_DARK)
    battlements(b, rect(X0 - 0.6, X1 + 0.6, Z0 - 0.6, Z1 + 0.6), ROOF, STONE, every=7.5, size=3.6,
                height=2.6, thickness=1.4, sides=("z-", "z+"))
    crenels(b, "z", X0 - 0.6 + 0.7, Z0 + 0.8, Z1 - 0.8, ROOF, STONE, 7.5, 3.6, 2.6, 1.4,
            gaps=[(BT[2] - 1.0, BT[3] + 1.0)])
    crenels(b, "z", X1 + 0.6 - 0.7, Z0 + 0.8, Z1 - 0.8, ROOF, STONE, 7.5, 3.6, 2.6, 1.4,
            gaps=[(GT[2] - 1.0, GT[3] + 1.0)])
    stepped_roof(b, rect(XL - 1.0, XR + 1.0, Z0 + 2.0, ZM + 2.0), ROOF, SLATE, tiers_n=6, rise=2.2)
    stepped_roof(b, rect(-10.0, 10.0, -50.0, -38.0), ROOF, SLATE, tiers_n=3, rise=1.8,
                 spire=SLATE, spire_h=12.0)
    for x in (-50.0, 50.0):
        stepped_roof(b, rect(x - 12.0, x + 12.0, -58.0, -38.0), ROOF, SLATE, tiers_n=4, rise=2.0)
    b.box([52.0, ROOF + 3.0, -107.0], [4.0, 6.0, 3.0], STONE_DARK, decal="bricks")
    _buttresses(b)


def _buttresses(b: ArenaArea) -> None:
    """Piers up the outside walls between the windows, the porch over the
    doors, turrets on the roof's corners."""
    h = WALL_TOP - 3.0
    for x in (-62.0, -45.0, -29.0, -13.0, 13.0, 29.0, 45.0, 62.0):
        b.box([x, (BASE + h) / 2.0, Z1 + 0.8], [2.4, h - BASE, 1.6], STONE_DARK)
        b.box([x, h + 0.6, Z1 + 0.5], [2.0, 1.2, 1.0], STONE_DARK)
    for z in (-110.0, -98.0, -84.0, -66.0):
        b.box([X0 - 0.8, (BASE + h) / 2.0, z], [1.6, h - BASE, 2.4], STONE_DARK)
    for z in (-68.0, -48.0):
        b.box([X1 + 0.8, (BASE + h) / 2.0, z], [1.6, h - BASE, 2.4], STONE_DARK)
    for x in (-44.0, -20.0, 0.0, 20.0, 44.0):
        b.box([x, (BASE + h) / 2.0, Z0 - 0.8], [2.4, h - BASE, 1.6], STONE_DARK)
    # the porch: two pillars and a stepped gable over the doors
    for x in (-10.0, 10.0):
        b.box([x, BASE + 0.4, -30.0], [3.2, 0.8, 3.2], STONE_LIGHT)
        b.cyl([x, BASE + 0.8 + 6.6, -30.0], [2.2, 13.2, 2.2], STONE_LIGHT)
    slab(b, rect(-12.0, 12.0, Z1, -28.0), BASE + 15.0, 1.0, STONE)
    b.box([0.0, BASE + 17.0, -28.2], [24.0, 4.0, 0.4], STONE_LIGHT)
    slab(b, rect(-12.6, 12.6, Z1, -27.6), BASE + 19.6, 0.6, SLATE)
    letters(b, 0.0, BASE + 17.0, -28.0, "HOLLOWMERE", 2.4, STONE_LIGHT, "#4a3a6a")
    # turrets on the roof's corners, their witch's-hat roofs
    for x, z in ((-62.5, -108.5), (62.5, -37.5), (-62.5, -66.0)):
        b.cyl([x, ROOF + 6.0, z], [5.6, 12.0, 5.6], STONE)
        b.cyl([x, ROOF + 12.4, z], [6.6, 0.8, 6.6], STONE_DARK)
        cone_roof(b, x, z, ROOF + 12.8, 7.6, 13.0, SLATE, GOLD)


def _partitions(b: ArenaArea) -> None:
    inner = "#c8c0b4"
    zf = [(-58.0, -50.0, 0.0, GD), (-58.0, -50.0, F2, UD), (-6.0, 6.0, 0.0, GD),
          (50.0, 58.0, 0.0, GD), (50.0, 58.0, F2, UD)]
    looks = [(-14.0, -7.0, F2 + 3.2, F2 + 9.6), (7.0, 14.0, F2 + 3.2, F2 + 9.6)]
    _w(b, "x", ZM, P, IX0, IX1, F1, C2, inner, zf, looks, glass=False)
    side_d = [(-92.0, -84.0, 0.0, GD)]
    side_w = [(-104.0, -96.0, F2 + 3.0, F2 + 10.0), (-80.0, -72.0, F2 + 3.0, F2 + 10.0)]
    _w(b, "z", XL, P, IZ0, ZM - P / 2.0, F1, C2, inner, side_d, side_w)
    _w(b, "z", XR, P, IZ0, ZM - P / 2.0, F1, C2, inner, side_d, side_w)
    hall_d = [(SIDE_DOOR[0], SIDE_DOOR[1], 0.0, GD), (SIDE_DOOR[0], SIDE_DOOR[1], F2, UD)]
    _w(b, "z", XA, P, ZM + P / 2.0, IZ1, F1, C2, inner, hall_d)
    _w(b, "z", XB, P, ZM + P / 2.0, IZ1, F1, C2, inner, hall_d)
    rail(b, "x", GALLERY_Z - 0.25, STAIRS[0][1], STAIRS[1][0], F2, OAK_DARK, h=3.2, t=0.5,
         posts=OAK, every=4.0)


def _towers(b: ArenaArea) -> None:
    """The great tower (north-east) and the bell tower (south-west)."""
    x0, x1, z0, z1 = GT
    top = F3 + 4.0
    _w(b, "x", z0 + T / 2.0, T, x0, x1, BASE, top, STONE, (),
       [(74.0, 80.0, F1 + 4.0, F1 + 10.0), (74.0, 80.0, F2 + 3.0, F2 + 10.0)], out=-1)
    _w(b, "x", z1 - T / 2.0, T, x0, x1, BASE, top, STONE, (),
       [(74.0, 80.0, F1 + 4.0, F1 + 10.0), (74.0, 80.0, F2 + 3.0, F2 + 10.0)], out=1)
    _w(b, "z", x1 - T / 2.0, T, z0 + T, z1 - T, BASE, top, STONE, (),
       [(-100.0, -94.0, F1 + 4.0, F1 + 10.0), (-100.0, -94.0, F2 + 3.0, F2 + 10.0)], out=1)
    b.box([x0 + T / 2.0, (ROOF + top) / 2.0, (z0 + z1) / 2.0], [T, top - ROOF, z1 - z0 - 2 * T],
          STONE)
    gi = GT_IN
    whole = rect(gi[0], gi[1], gi[2], gi[3])
    plate(b, [whole], F1, F1 - BASE, "#8a8490")
    plate(b, carve(whole, [rect(FL1[0], FL1[1], FL1[2], FL1[3])]), F2, F2 - C1, "#4a3a5a")
    plate(b, carve(whole, [rect(FL2[0], FL2[1], FL2[2], FL2[3])]), F3, F3 - C2 - 0.2, STONE_DARK,
          studs=True)
    flight(b, "x", FL1[0], FL1[1], FL1[2], FL1[3], F1, F2, STONE_DARK, fill=F1 - 0.3)
    flight(b, "x", FL2[1], FL2[0], FL2[2], FL2[3], F2, F3, STONE_DARK, fill=F2 - 0.3)
    rail(b, "x", FL1[3] + 0.25, FL1[0], FL1[1], F2, OAK_DARK, h=3.2, t=0.5)
    rail(b, "x", FL2[2] - 0.25, FL2[0], FL2[1], F3, STONE, h=3.2, t=0.5)
    battlements(b, rect(x0, x1, z0, z1), top, STONE, every=6.0, size=3.0, height=2.4,
                thickness=1.4)
    # the stair turret on the deck's corner, the tallest thing on the crag
    b.cyl([86.0, F3 + 11.0, -106.0], [7.0, 22.0, 7.0], STONE)
    b.cyl([86.0, F3 + 22.4, -106.0], [8.2, 0.8, 8.2], STONE_DARK)
    cone_roof(b, 86.0, -106.0, F3 + 22.8, 9.0, 16.0, SLATE, GOLD)
    # the bell tower: the detention hall (the pen) and the belfry over it
    bx0, bx1, bz0, bz1 = BT
    btop = 52.0
    _w(b, "z", bx0 + T / 2.0, T, bz0, bz1, BASE, btop, STONE, (),
       [(-52.0, -44.0, F1 + 5.0, F1 + 10.0), (bz0 + 6.0, bz1 - 6.0, 34.0, 46.0)], out=-1,
       glass=False)
    _w(b, "x", bz0 + T / 2.0, T, bx0 + T, bx1, BASE, btop, STONE, (),
       [(bx0 + 6.0, bx1 - 6.0, 34.0, 46.0)], out=-1, glass=False)
    _w(b, "x", bz1 - T / 2.0, T, bx0 + T, bx1, BASE, btop, STONE,
       [(PEN_DOOR[0], PEN_DOOR[1], 0.0, F1 + 10.0)], [(bx0 + 6.0, bx1 - 6.0, 34.0, 46.0)], out=1,
       glass=False, trims=False)
    b.box([bx1 - T / 2.0, (ROOF + btop) / 2.0, (bz0 + bz1) / 2.0],
          [T, btop - ROOF, bz1 - bz0 - 2 * T], STONE)
    inner = rect(bx0 + T, bx1, bz0 + T, bz1 - T)
    plate(b, [inner], F1, F1 - BASE, "#6a6670")
    slab(b, rect(PEN_DOOR[0], PEN_DOOR[1], bz1 - T, bz1), F1, 1.0, STONE_LIGHT)
    plate(b, [inner], F2, 1.0, "#5a5462")
    pen_door(b, "x", bz1 - T / 2.0, PEN_DOOR[0], PEN_DOOR[1], F1, F1 + 10.0, 0.6, "#4a4450",
             decal="netting")
    stepped_roof(b, rect(bx0 - 0.6, bx1 + 0.6, bz0 - 0.6, bz1 + 0.6), btop, SLATE, tiers_n=4,
                 rise=2.0, spire=SLATE, spire_h=16.0)
    wall_sign(b, (PEN_DOOR[0] + PEN_DOOR[1]) / 2.0, F1 + 11.6, bz1 + 0.4, 9.0, 1.8,
              sign_decal("DETENTION", "#3a2a4a", GOLD, 5.0), "z+", "#3a2a4a")


def _stairs(b: ArenaArea) -> None:
    for x0, x1 in STAIRS:
        flight(b, "z", STAIR_BOTTOM, GALLERY_Z, x0, x1, F1, F2, "#7a7280", fill=F1 - 0.3)
    for x in (STAIRS[0][1] + 0.5, STAIRS[1][0] - 0.5):
        b.box([x, F1 + 2.0, STAIR_BOTTOM + 0.5], [0.8, 4.0, 0.8], OAK_DARK)
        b.sphere([x, F1 + 4.4, STAIR_BOTTOM + 0.5], [1.0, 1.0, 1.0], GOLD, material="metal")


def _paint(b: ArenaArea) -> None:
    gs, gt = F1 + 3.0, F1 + 11.0
    us, ut = F2 + 3.0, F2 + 10.5

    def dh(doors, y0):
        return door_holes(list(doors), y0)

    side = SIDE_DOOR
    zf_g = dh([(-58.0, -50.0, GD), (-6.0, 6.0, GD), (50.0, 58.0, GD)], F1)
    zf_u = dh([(-58.0, -50.0, UD), (50.0, 58.0, UD)], F2)
    rooms = [
        # name, inner rect, y0, y1, walls, floor, decal, holes (x-, x+, z-, z+)
        ("potions", rect(IX0, XL - P / 2.0, IZ0, ZM - P / 2.0), F1, C1, "#5a6258", "#4a4a52",
         "bricks",
         [[(-108.0, -100.0, F1 + 4.0, F1 + 10.0)] + dh([(-96.0, -88.0, GD)], F1),
          dh([(-92.0, -84.0, GD)], F1), [], dh([(-58.0, -50.0, GD)], F1)]),
        ("kitchens", rect(XR + P / 2.0, IX1, IZ0, ZM - P / 2.0), F1, C1, "#d8c8a8", "#8a6a4a",
         "tiles",
         [dh([(-92.0, -84.0, GD)], F1),
          [(-80.0, -70.0, gs, gt)] + dh([(-104.0, -96.0, GD)], F1),
          [(48.0, 58.0, gs, gt)], dh([(50.0, 58.0, GD)], F1)]),
        ("charms", rect(IX0, XA - P / 2.0, ZM + P / 2.0, IZ1), F1, C1, "#d8c8e8", "#7a5a3a",
         "planks",
         [[], dh([(side[0], side[1], GD)], F1), zf_g,
          [(-58.0, -50.0, gs, gt), (-40.0, -32.0, gs, gt), (-26.0, -20.0, gs, gt)]]),
        ("common", rect(XB + P / 2.0, IX1, ZM + P / 2.0, IZ1), F1, C1, "#8a2a34", "#6a4428",
         "planks",
         [dh([(side[0], side[1], GD)], F1), dh([(-60.0, -52.0, GD)], F1),
          zf_g, [(20.0, 26.0, gs, gt), (32.0, 40.0, gs, gt), (50.0, 58.0, gs, gt)]]),
        ("library", rect(IX0, XL - P / 2.0, IZ0, ZM - P / 2.0), F2, C2, "#3a4a3e", "#5a3a24",
         "planks",
         [[(-72.0, -64.0, us, ut)],
          [(-104.0, -96.0, F2 + 3.0, F2 + 10.0), (-80.0, -72.0, F2 + 3.0, F2 + 10.0)],
          [(-58.0, -48.0, us, ut)], dh([(-58.0, -50.0, UD)], F2)]),
        ("transfig", rect(XR + P / 2.0, IX1, IZ0, ZM - P / 2.0), F2, C2, "#c8d8c8", "#7a5a3a",
         "planks",
         [[(-104.0, -96.0, F2 + 3.0, F2 + 10.0), (-80.0, -72.0, F2 + 3.0, F2 + 10.0)],
          [(-80.0, -70.0, us, ut)] + dh([(-104.0, -96.0, UD)], F2),
          [], dh([(50.0, 58.0, UD)], F2)]),
        ("dorm", rect(IX0, XA - P / 2.0, ZM + P / 2.0, IZ1), F2, C2, "#a83a3a", "#5a3a5a", "",
         [[], dh([(side[0], side[1], UD)], F2), zf_u,
          [(-58.0, -50.0, us, ut), (-40.0, -32.0, us, ut), (-26.0, -20.0, us, ut)]]),
        ("study", rect(XB + P / 2.0, IX1, ZM + P / 2.0, IZ1), F2, C2, "#3a2a5a", "#4a2e1a",
         "planks",
         [dh([(side[0], side[1], UD)], F2), [(-60.0, -54.0, us, ut), (-44.0, -36.0, us, ut)],
          zf_u, [(20.0, 26.0, us, ut), (32.0, 40.0, us, ut), (50.0, 58.0, us, ut)]]),
    ]
    for name, inner, y0, y1, colour, floor, decal, holes in rooms:
        x0, x1, z0, z1 = inner
        paint(b, "z", x0, 1, z0, z1, y0, y1, colour, holes[0])
        paint(b, "z", x1, -1, z0, z1, y0, y1, colour, holes[1])
        paint(b, "x", z0, 1, x0 + PAINT, x1 - PAINT, y0, y1, colour, holes[2])
        paint(b, "x", z1, -1, x0 + PAINT, x1 - PAINT, y0, y1, colour, holes[3])
        if decal:
            tiled(b, inner, y0, floor, decal, DECAL_TILE.get(decal, 8.0))
        else:
            covering(b, inner, y0, floor)
    # the two open halls, painted the full height of both floors
    hx0, hx1, hz0, hz1 = HALL
    side_holes = dh([(-92.0, -84.0, GD)], F1) + [(-104.0, -96.0, F2 + 3.0, F2 + 10.0),
                                                  (-80.0, -72.0, F2 + 3.0, F2 + 10.0)]
    looks = [(-14.0, -7.0, F2 + 3.2, F2 + 9.6), (7.0, 14.0, F2 + 3.2, F2 + 9.6)]
    paint(b, "z", hx0, 1, hz0, hz1, F1, C2, "#bcb4c8", side_holes)
    paint(b, "z", hx1, -1, hz0, hz1, F1, C2, "#bcb4c8", side_holes)
    paint(b, "x", hz0, 1, hx0 + PAINT, hx1 - PAINT, F1, C2, "#bcb4c8",
          [(-32.0, -24.0, F1 + 5.0, C2 - 4.0), (-14.0, -6.0, F1 + 5.0, C2 - 4.0),
           (6.0, 14.0, F1 + 5.0, C2 - 4.0), (24.0, 32.0, F1 + 5.0, C2 - 4.0)])
    paint(b, "x", hz1, -1, hx0 + PAINT, hx1 - PAINT, F1, C2, "#bcb4c8",
          dh([(-6.0, 6.0, GD)], F1) + looks)
    for piece in carve(HALL, [rect(-30.0, 30.0, hz0, -102.0)]):
        tiled(b, piece, F1, "#9a94a4", "tiles", 8.0)
    ex0, ex1, ez0, ez1 = ENTRY
    hall_side = dh([(side[0], side[1], GD), (side[0], side[1], UD)], F1)
    paint(b, "z", ex0, 1, ez0, ez1, F1, C2, "#c8c0d0", hall_side)
    paint(b, "z", ex1, -1, ez0, ez1, F1, C2, "#c8c0d0", hall_side)
    paint(b, "x", ez0, 1, ex0 + PAINT, ex1 - PAINT, F1, C2, "#c8c0d0", dh([(-6.0, 6.0, GD)], F1) + looks)
    paint(b, "x", ez1, -1, ex0 + PAINT, ex1 - PAINT, F1, C2, "#c8c0d0",
          dh([(-7.0, 7.0, F1 + 12.0)], F1) + [(-4.5, 4.5, F1 + 19.5, C2 - 2.0)])
    cut = [grow(rect(x0, x1, GALLERY_Z, STAIR_BOTTOM), 0.1) for x0, x1 in STAIRS]
    for piece in carve(ENTRY, cut):
        tiled(b, piece, F1, "#b0a8b8", "harlequin", 8.0)
    covering(b, rect(XA + P / 2.0, XB - P / 2.0, ZM + P / 2.0, GALLERY_Z), F2, "#6a2a4a")


def _lights(b: ArenaArea) -> None:
    for x, z in ((-52.0, -100.0), (-52.0, -74.0), (52.0, -100.0), (52.0, -74.0),
                 (-50.0, -48.0), (-26.0, -48.0), (30.0, -48.0), (54.0, -48.0)):
        stamp(b, fx.pendant(2.6, shade="#5a4a6a", lamp="#ffd890"), x, z, C1)
        stamp(b, fx.pendant(2.6, shade="#5a4a6a", lamp="#ffd890"), x, z, C2)
    stamp(b, fx.pendant(2.6, shade="#5a4a6a", lamp="#ffd890"), 86.0, -97.0, C1)
    for x in (-5.0, 5.0):
        stamp(b, fx.pendant(9.0, shade="#5a4a6a", lamp="#ffd890"), x, -45.0, C2)
    # the great hall's ceiling, enchanted to show the night sky
    sky = b.box([0.0, C2 - 0.06, (HALL[2] + HALL[3]) / 2.0],
                [HALL[1] - HALL[0] - 0.2, 0.08, HALL[3] - HALL[2] - 0.2], "#0d0a24", collide=False,
                decal="starfield")
    sky["dw"] = 1


# ================================================================ the rooms
def _great_hall(b: ArenaArea) -> None:
    y = F1
    hx0, hx1, hz0, hz1 = HALL
    # the dais and the high table, the headmaster's throne behind it
    slab(b, rect(-30.0, 30.0, hz0, -102.0), y + 1.6, 1.6, OAK)
    covering(b, rect(-30.0, 30.0, hz0, -102.0), y + 1.6, "#5a2a4a")
    dy = y + 1.6
    stamp(b, fx.table(36.0, 4.0, top=OAK, legs=OAK_DARK, cloth="#e8dcc0"), 0.0, -105.6, dy)
    stamp(b, throne(GOLD), 0.0, -109.0, dy)
    for x in (-14.0, -7.0, 7.0, 14.0):
        stamp(b, throne(VIOLET), x, -109.0, dy)
    for x, k in ((-15.0, "goblet"), (-11.0, "roast"), (-4.0, "goblet"), (3.6, "candelabra"),
                 (10.0, "pie"), (15.5, "goblet")):
        place(b, k, x, -105.6, dy + fx.TABLE_TOP)
    stamp(b, lectern(), 0.0, -100.2, y)
    place(b, "owl_perch", -34.0, -100.0, y)
    place(b, "owl_perch", 34.0, -100.0, y)
    # the four house tables, laid for the feast
    feast = ["goblet", "roast", "candelabra", "pie", "jack_o_lantern", "goblet", "spellbooks",
             "pie", "potion_bottle", "goblet"]
    k = 0
    for n, tx in enumerate((-27.0, -9.0, 9.0, 27.0)):
        stamp(b, house_table(34.0), tx, -83.0, y)
        for z in (-97.0, -91.0, -85.0, -79.0, -73.0, -68.0):
            k += 1
            place(b, feast[k % len(feast)], tx + (0.8 if k % 2 else -0.8), z, y + fx.TABLE_TOP,
                  k % 4)
    # the house banners on the north wall, between the tall windows
    for x, colour, decal in ((-36.0, RAVEN, "banner_blue"), (-19.0, EMBER, "banner_red"),
                             (19.0, THORN, "banner_blue"), (36.0, HOLLOW, "banner_red")):
        _flat(b, x, y + 18.0, hz0 + PAINT, 4.6, 12.0, colour, decal, "z+")
    _flat(b, 0.0, y + 22.0, hz0 + PAINT, 7.0, 8.0, GOLD, "sigil", "z+")
    # fireplaces on the side walls, armour and candelabras between
    for x, q, sgn in ((hx0 + PAINT + 1.2, 1, 1.0), (hx1 - PAINT - 1.2, 3, -1.0)):
        stamp(b, fx.fireplace(9.0, 8.0, 2.4), x, -100.0, y, q)
        place(b, "log_basket", x + sgn * 2.4, -94.0, y, q)
        place(b, "armour", x + sgn * 0.6, -70.0, y, q)
        place(b, "candelabra", x + sgn * 0.8, -77.0, y, q)
    for x in (-36.0, 36.0):
        place(b, "jack_o_lantern", x, -64.8, y)
    for x in (-18.0, 18.0):
        place(b, "pumpkin", x, -64.6, y)
    # the house points hourglasses either side of the doors
    for x, colour in ((-22.0, RAVEN), (-14.0, EMBER), (14.0, THORN), (22.0, HOLLOW)):
        b.box([x, y + 0.8, hz1 - 1.6], [3.4, 1.6, 2.4], STONE_DARK)
        b.box([x, y + 1.6 + 4.2, hz1 - 1.6], [3.0, 8.4, 2.0], "#d8ecff", material="glass", alpha=0.25)
        b.box([x, y + 1.6 + 8.4 + 0.3, hz1 - 1.6], [3.4, 0.6, 2.4], GOLD, material="metal")


def _entrance(b: ArenaArea) -> None:
    y = F1
    ex0, ex1, ez0, ez1 = ENTRY
    for x, z, q in ((-7.6, -40.0, 1), (7.6, -40.0, 3), (-8.0, -57.0, 1), (8.0, -57.0, 3)):
        place(b, "armour", x, z, y, q)
    stamp(b, statue(STONE_LIGHT, 7.0), 0.0, -46.0, y)
    stamp(b, fx.rug(8.0, 5.0, "#5a2a4a", "", GOLD), 0.0, -39.6, y)
    for x in (-4.0, 4.0):
        place(b, "candelabra", x, -59.6, y)
    for z in (-46.0, -40.0):
        stamp(b, fx.painting(3.6, 4.6, "portrait"), ex0 + PAINT, z, y + 17.0, 1)
        stamp(b, fx.painting(3.6, 4.6, "portrait"), ex1 - PAINT, z, y + 17.0, 3)
    # on the gallery
    place(b, "hat_stand", -6.0, -59.6, F2)
    place(b, "globe", 6.0, -59.6, F2)
    stamp(b, fx.bench(5.0, wood=OAK, iron=OAK_DARK), 0.0, -60.2, F2, 0)


def _potions(b: ArenaArea) -> None:
    y = F1
    for z in (-100.0, -88.0, -76.0):
        stamp(b, workbench(10.0, 3.6), -52.0, z, y)
        place(b, "cauldron", -58.0, z + 3.8, y)
        place(b, "cauldron", -46.0, z + 3.8, y)
        place(b, "alembic", -53.5, z, y + 3.2)
        place(b, "toad_jar", -49.0, z + 0.4, y + 3.2)
    tops = [y + t for t in fx.shelf_tops(3)]
    stamp(b, fx.shelf_unit(16.0, 3, d=2.4, colour=OAK_DARK, metal=False), -52.0, IZ0 + 1.4, y)
    stock = ["potion_rack", "toad_jar", "potion_bottle", "spellbooks", "hourglass"]
    for i, dx in enumerate((-5.0, 0.0, 5.0)):
        for level in (1, 2, 3):
            place(b, stock[(i + level) % len(stock)], -52.0 + dx, IZ0 + 1.6, tops[level])
    stamp(b, fx.shelf_unit(10.0, 2, d=2.4, colour=OAK_DARK, metal=False), IX0 + PAINT + 1.3,
          -78.0, y, 1)
    stops = [y + t for t in fx.shelf_tops(2)]
    place(b, "potion_rack", IX0 + PAINT + 1.5, -80.0, stops[1], 1)
    place(b, "potion_bottle", IX0 + PAINT + 1.5, -75.6, stops[1], 1)
    place(b, "toad_jar", IX0 + PAINT + 1.5, -77.0, stops[2], 1)
    stamp(b, desk(6.0, 3.0, OAK_DARK), -44.4, -66.0, y, 2)
    place(b, "inkwell", -43.0, -66.0, y + 2.9)
    place(b, "crystal_ball", -46.0, -66.0, y + 2.9)
    place(b, "potion_bottle", -60.0, -64.8, y)
    place(b, "cauldron", -62.0, -70.0, y)
    stamp(b, chalkboard(10.0, 5.0), XL - P / 2.0 - PAINT, -104.0, y, 3)
    place(b, "log_basket", -62.6, -106.0, y, 1)


def _kitchens(b: ArenaArea) -> None:
    y = F1
    stamp(b, hearth(12.0), 52.0, IZ0 + PAINT + 1.5, y)
    place(b, "cauldron", 52.0, IZ0 + 5.4, y)
    for z in (-94.0, -80.0):
        stamp(b, fx.table(14.0, 4.6, top="#a07a52", legs=OAK_DARK), 52.0, z, y)
        place(b, "roast", 48.0, z, y + fx.TABLE_TOP)
        place(b, "pie", 52.4, z - 0.8, y + fx.TABLE_TOP)
        place(b, "pie", 55.6, z + 0.9, y + fx.TABLE_TOP, 1)
        place(b, "goblet", 57.4, z - 1.0, y + fx.TABLE_TOP)
    stamp(b, fx.counter(16.0, d=3.6, body="#d8c8a8", top="#6a5a4a", doors="#a08a6a"),
          IX1 - PAINT - 1.9, -76.0, y, 3)
    top = y + fx.COUNTER_TOP
    for z, k in ((-82.0, "teapot"), (-78.0, "pie"), (-74.0, "cookie_jar"), (-70.0, "goblet")):
        place(b, k, IX1 - PAINT - 1.8, z, top, 3)
    for z in (-108.0, -104.0):
        b.box([42.6, y + 1.4, z], [2.4, 2.8, 2.4], "#8a6a4a", decal="crate_logo")
    place(b, "flour_sack", 42.6, -99.8, y)
    place(b, "flour_sack", 62.4, -66.0, y, 3)
    place(b, "log_basket", 44.0, -66.0, y, 1)
    place(b, "potted_plant", 62.6, -88.0, y)


def _charms(b: ArenaArea) -> None:
    y = F1
    # tiered rows of desks rising to the back (the west)
    slab(b, rect(IX0 + PAINT, -52.0, -54.0, IZ1 - PAINT - 0.8), y + 3.2, 3.2, OAK_DARK)
    slab(b, rect(-52.0, -44.0, -54.0, IZ1 - PAINT - 0.8), y + 1.6, 1.6, OAK_DARK)
    for x, h in ((-57.0, 3.2), (-48.0, 1.6), (-38.0, 0.0)):
        for z in (-49.0, -41.0):
            stamp(b, desk(6.0, 2.6), x, z, y + h, 1)
    for x, z, k, h in ((-57.0, -49.0, "inkwell", 3.2), (-48.0, -41.0, "spellbooks", 1.6),
                       (-38.0, -49.0, "inkwell", 0.0), (-38.0, -41.0, "spellbooks", 0.0),
                       (-57.0, -41.0, "hourglass", 3.2)):
        place(b, k, x, z, y + h + 2.9)
    # the professor's desk on a stack of books (he is not tall)
    stamp(b, desk(7.0, 3.0, "#5a3a24"), -25.0, -44.0, y, 3)
    for i in range(3):
        b.box([-21.8, y + 0.45 + i * 0.9, -44.0], [2.6 - i * 0.3, 0.9, 2.4 - i * 0.2],
              ["#7a2a2a", "#2a4a6a", "#2a6a3a"][i])
    place(b, "crystal_ball", -25.0, -42.6, y + 2.9)
    place(b, "spellbooks", -25.0, -46.0, y + 2.9)
    stamp(b, chalkboard(12.0, 6.0), XA - P / 2.0 - PAINT, -43.0, y, 3)
    place(b, "pouffe", -30.0, -38.4, y)
    place(b, "pouffe", -30.0, -58.4, y)
    place(b, "potted_plant", -19.0, -37.6, y)
    place(b, "potted_plant", -62.4, -59.4, y)
    place(b, "hat_stand", -44.0, -59.6, y)


def _common(b: ArenaArea) -> None:
    y = F1
    stamp(b, fx.fireplace(10.0, 8.0, 2.4), IX1 - PAINT - 1.2, -44.0, y, 3)
    stamp(b, fx.rug(14.0, 12.0, "#8a2a34", "paisley", GOLD), 50.0, -46.0, y)
    for x, z, q in ((52.0, -38.6, 2), (52.0, -53.4, 0), (43.6, -46.0, 1)):
        place(b, "armchair", x, z, y, q)
    stamp(b, fx.sofa("#a83a3a", 9.0), 33.0, -46.0, y, 1)
    stamp(b, fx.table(3.6, 5.0, h=1.8, top=OAK), 38.6, -46.0, y)
    place(b, "teacups", 38.6, -45.0, y + 1.8)
    place(b, "footstool", 57.0, -46.0, y)
    # the chess table in the corner, its pieces playing themselves
    stamp(b, fx.table(5.0, 5.0, top="#2a2a2a", legs=OAK_DARK), 24.0, -40.0, y)
    board = b.box([24.0, y + fx.TABLE_TOP + 0.03, -40.0], [4.0, 0.06, 4.0], "#f4f0e8",
                  collide=False, decal="harlequin")
    board["dw"] = 1
    for x, q in ((20.4, 1), (27.6, 3)):
        place(b, "dining_chair", x, -40.0, y, q)
    for x, seed in ((31.0, 21), (40.0, 27)):
        stamp(b, fx.bookcase(7.0, 10.0, 2.0, colour=OAK_DARK, seed=seed), x,
              ZM + P / 2.0 + PAINT + 1.0, y)
    place(b, "school_trunk", 31.0, -37.4, y)
    place(b, "floor_lamp", IX1 - PAINT - 1.0, -37.4, y)
    place(b, "yarn_basket", 46.0, -59.4, y)
    place(b, "owl_cage", 47.0, -37.4, y)
    _flat(b, 45.0, y + 9.0, IZ1 - PAINT, 5.0, 7.0, EMBER, "banner_red", "z-")


def _library(b: ArenaArea) -> None:
    y = F2
    for z in (-104.0, -92.0, -80.0):
        stamp(b, fx.bookcase(10.0, 11.0, 2.0, colour=OAK_DARK, seed=int(-z)), IX0 + PAINT + 1.1, z,
              y, 1)
    for z in (-97.0, -85.0):
        stamp(b, double_case(8.0, 8.0, int(-z) + 3), -50.0, z, y)
    stamp(b, fx.table(5.0, 10.0, top="#5a3a24", legs=OAK_DARK), -47.0, -69.0, y)
    for z, k in ((-72.0, "spellbooks"), (-69.0, "inkwell"), (-66.0, "candelabra")):
        place(b, k, -47.0, z, y + fx.TABLE_TOP)
    for z in (-72.0, -66.0):
        place(b, "dining_chair", -51.2, z, y, 1)
    place(b, "globe", -58.0, -67.0, y)
    place(b, "armchair", -61.2, -72.0, y, 1)
    place(b, "floor_lamp", -62.8, -65.0, y)
    place(b, "spellbooks", -42.4, -108.6, y)
    place(b, "hourglass", -42.4, -66.0, y)
    # the restricted section: an iron gate across the north end
    for x in (-57.0, -47.0):
        b.box([x, y + 4.5, -102.0], [0.6, 9.0, 0.6], IRONWORK, material="metal")
    b.box([-52.0, y + 9.2, -102.0], [10.6, 0.4, 0.6], IRONWORK, material="metal")
    place(b, "crystal_ball", -58.0, -108.2, y)
    place(b, "toad_jar", -44.0, -106.0, y)
    wall_sign(b, -52.0, y + 10.8, -101.4, 8.0, 1.4, sign_decal("RESTRICTED", "#3a1a1a", GOLD, 5.6),
              "z+", "#3a1a1a")


def _transfig(b: ArenaArea) -> None:
    y = F2
    for z in (-96.0, -84.0, -74.0):
        for x in (48.0, 57.0):
            stamp(b, desk(6.0, 2.8), x, z, y, 3)
    for x, z, k in ((48.0, -97.6, "teacups"), (57.0, -94.6, "owl_cage"), (48.0, -84.0, "toad_jar"),
                    (57.0, -85.4, "teapot"), (48.0, -72.6, "goblet"), (57.0, -74.0, "spellbooks")):
        place(b, k, x, z, y + 2.9)
    for x in (51.6, 60.6):
        for z in (-96.0, -84.0, -74.0):
            place(b, "dining_chair", x, z, y, 3)
    stamp(b, chalkboard(12.0, 6.0), XR + P / 2.0 + PAINT, -88.0, y, 1)
    stamp(b, desk(6.0, 3.0, "#5a3a24"), 44.4, -66.0, y, 2)
    place(b, "inkwell", 43.0, -66.0, y + 2.9)
    place(b, "teacups", 46.0, -66.0, y + 2.9)
    place(b, "owl_cage", 62.4, -108.6, y)
    place(b, "potted_plant", 42.8, -108.6, y)
    place(b, "school_trunk", 62.4, -68.0, y, 1)


def _dorm(b: ArenaArea) -> None:
    y = F2
    for i, x in enumerate((-44.0, -31.0)):
        stamp(b, four_poster(HOUSES[i]), x, -55.6, y)
        place(b, "school_trunk", x, -48.8, y)
    for i, x in enumerate((-58.0, -45.0, -32.0)):
        stamp(b, four_poster(HOUSES[(i + 2) % 4]), x, -41.6, y, 2)
    place(b, "lantern", -37.6, -59.8, y)
    place(b, "owl_cage", -24.0, -40.0, y)
    place(b, "broomstick", -25.0, -37.2, y)
    place(b, "hat_stand", -19.4, -37.4, y)
    place(b, "laundry_basket", -20.4, -49.0, y)
    place(b, "pouffe", -26.0, -47.0, y)
    place(b, "spellbooks", -38.4, -46.0, y)


def _study(b: ArenaArea) -> None:
    y = F2
    stamp(b, desk(10.0, 4.0, "#4a2e1a"), 46.0, -49.0, y, 3)
    stamp(b, throne(VIOLET), 50.6, -49.0, y, 3)
    for z, k in ((-52.0, "inkwell"), (-49.0, "crystal_ball"), (-46.0, "spellbooks")):
        place(b, k, 46.0, z, y + 2.9)
    # the firebird's perch, the scrying basin, the pointed hat
    b.cyl([28.0, y + 3.0, -58.0], [0.5, 6.0, 0.5], GOLD, material="metal")
    b.box([28.0, y + 6.1, -58.0], [2.6, 0.24, 0.5], GOLD, material="metal")
    stamp(b, [C(0.0, 0.0, 0.0, 1.6, 2.4, 1.6, STONE_LIGHT), C(0.0, 2.4, 0.0, 3.6, 0.8, 3.6, STONE_LIGHT),
              C(0.0, 3.2, 0.0, 3.0, 0.04, 3.0, "#c8e8ff", m="neon")], 36.0, -40.0, y)
    stamp(b, fx.bookcase(7.0, 11.0, 2.0, colour=OAK_DARK, seed=17), IX1 - PAINT - 1.1, -49.0, y, 3)
    place(b, "hat_stand", 58.0, -38.0, y)
    place(b, "telescope", 24.0, -40.0, y, 2)
    place(b, "globe", 20.0, -38.0, y)
    place(b, "candelabra", 40.0, -59.6, y)
    place(b, "hourglass", 62.0, -59.6, y)
    for z in (-48.0, -40.0):
        stamp(b, fx.painting(3.6, 4.6, "portrait"), XB + P / 2.0 + PAINT, z, y + 5.0, 1)
    stamp(b, fx.rug(12.0, 10.0, "#3a2a5a", "paisley", GOLD), 40.0, -49.0, y)


def _great_tower(b: ArenaArea) -> None:
    # the trophy room
    y = F1
    for x in (75.0, 83.0):
        stamp(b, fx.display_case(5.0, 3.0), x, -97.0, y)
        place(b, "goblet", x, -97.0, y + 3.26)
    place(b, "ball_chest", 88.0, -96.0, y, 3)
    place(b, "broomstick", 89.4, -90.0, y)
    place(b, "armour", 69.4, -89.4, y, 1)
    for x in (70.0, 86.0):
        b.box([x, y + 9.0, GT_IN[3] - 0.35], [3.0, 3.6, 0.7], GOLD, material="metal")
    # divination: a round table, pouffes, crystal balls in a scented gloom
    y = F2
    stamp(b, round_table(3.6), 76.0, -99.0, y)
    place(b, "crystal_ball", 76.0, -99.0, y + 3.04)
    place(b, "pouffe", 72.4, -99.0, y)
    place(b, "pouffe", 79.6, -99.0, y)
    place(b, "teacups", 68.4, -95.0, y)
    place(b, "candelabra", 89.4, -96.0, y)
    # the astronomy deck: telescopes at the parapet
    y = F3
    for x, z, q in ((76.0, -102.0, 0), (87.6, -99.0, 3), (68.6, -98.0, 1)):
        place(b, "telescope", x, z, y, q)
    place(b, "hourglass", 70.0, -108.4, y)


def _pen(b: ArenaArea) -> None:
    y = F1
    bz0 = BT[2]
    for z in (-56.0, -50.0):
        stamp(b, desk(6.0, 2.6, "#5a4a3a"), -84.0, z, y)
    wall_sign(b, -77.0, y + 6.5, bz0 + T + 0.36, 11.0, 4.0,
              sign_decal("I MUST NOT HIDE", "#2a3a2e", "#e8e8e0", 2.6), "z+", "#2a3a2e")
    place(b, "hourglass", -69.6, -56.0, y, hide=False)
    place(b, "lantern", -89.6, -57.4, y, hide=False)


# ================================================================ outside
def _owlery(b: ArenaArea, top: Layer) -> None:
    x0, x1, z0, z1 = OWLERY
    h = 30.0
    _w(b, "z", x0 + 0.6, 1.2, z0, z1, BASE, h, STONE, (), [(-106.0, -98.0, 16.0, 22.0)], out=-1,
       glass=False)
    _w(b, "z", x1 - 0.6, 1.2, z0, z1, BASE, h, STONE, [(-106.0, -98.0, 0.0, 19.0)],
       [(-106.0, -98.0, 22.0, 27.0)], out=1, glass=False)
    _w(b, "x", z0 + 0.6, 1.2, x0 + 1.2, x1 - 1.2, BASE, h, STONE, (),
       [(-173.0, -167.0, 16.0, 24.0)], out=-1, glass=False)
    _w(b, "x", z1 - 0.6, 1.2, x0 + 1.2, x1 - 1.2, BASE, h, STONE, (),
       [(-173.0, -167.0, 16.0, 24.0)], out=1, glass=False)
    inner = rect(x0 + 1.2, x1 - 1.2, z0 + 1.2, z1 - 1.2)
    slab(b, inner, 9.0, 1.0, "#8a7a60")
    covering(b, inner, 9.0, "#c8b070")
    slab(b, rect(x1 - 1.2, x1, -106.0, -98.0), 9.0, 1.0, "#8a7a60")
    slab(b, rect(x0 - 0.6, x1 + 0.6, z0 - 0.6, z1 + 0.6), h + 1.0, 1.0, STONE_DARK)
    cone_roof(b, (x0 + x1) / 2.0, (z0 + z1) / 2.0, h + 1.0, 17.0, 16.0, SLATE, GOLD)
    for x, z in ((x0 - 0.8, z0 - 0.8), (x1 + 0.8, z0 - 0.8), (x0 - 0.8, z1 + 0.8), (x1 + 0.8, z1 + 0.8)):
        b.box([x, (TURF_TOP + 26.0) / 2.0, z], [1.6, 26.0 - TURF_TOP, 1.6], STONE_DARK)
    # perches out of the loft's windows, an owl or two sitting on them
    for x, z, sx, sz in ((x0 - 1.4, -102.0, 2.8, 1.0), ((x0 + x1) / 2.0, z0 - 1.4, 1.0, 2.8),
                         ((x0 + x1) / 2.0, z1 + 1.4, 1.0, 2.8)):
        b.box([x, 15.6, z], [sx, 0.4, sz], OAK_DARK)
        b.sphere([x, 16.5, z], [1.0, 1.4, 1.0], "#f4f0e8" if sx > 2 else "#8a6a4a")
    for z in (-108.0, -102.0, -96.0):
        b.box([x0 + 1.6, 14.0, z], [0.8, 0.3, 3.0], OAK_DARK)
    for x in (-174.0, -168.0):
        b.box([x, 14.0, z0 + 1.6], [3.0, 0.3, 0.8], OAK_DARK)
    for x, z, k in ((-174.0, -107.0, "owl_perch"), (-166.0, -107.4, "owl_cage"),
                    (-174.0, -97.0, "owl_perch"), (-170.0, -102.0, "lantern")):
        place(b, k, x, z, 9.0)
    top.reserve(OWLERY)


def _terrace(b: ArenaArea, top: Layer, rng: random.Random) -> None:
    """The crag's front: the paved way to the doors, the fountain, the rose
    garden up its steps, topiary owls, the grumbling willow."""
    y = TURF_TOP
    # the fountain: a basin you can stand in, the founder's orb on its pillar
    top.reserve(rect(-10.0, 10.0, -12.0, 8.0))
    b.cyl([0.0, BASE + 1.0, -2.0], [20.0, 2.0, 20.0], STONE_LIGHT)
    b.cyl([0.0, BASE + 2.03, -2.0], [17.4, 0.06, 17.4], "#3a6a9a", material="glass", alpha=0.75,
          collide=False)
    b.cyl([0.0, BASE + 2.0 + 3.0, -2.0], [3.0, 6.0, 3.0], STONE_LIGHT)
    b.sphere([0.0, BASE + 8.0 + 0.9, -2.0], [2.4, 2.0, 2.4], "#b8a8ff", material="neon")
    # the paved ways
    for r in (rect(-9.0, 9.0, Z1, 22.0), rect(PEN_DOOR[0], PEN_DOOR[1], Z1, -30.0),
              rect(-100.0, 100.0, -30.0, -24.0), rect(-100.0, -90.0, -24.0, 22.0),
              rect(104.0, 114.0, -30.0, 22.0), rect(100.0, 104.0, -30.0, -24.0)):
        top.lay(r, BASE + 0.3, PATH, studs=True)
    # the rose garden, raised two up behind a stair from the west path
    top.reserve(rect(-104.0, -100.0, -12.0, -4.0))
    flight(b, "x", -100.0, -104.0, -12.0, -4.0, BASE + 0.3, BASE + 2.2, STONE, fill=BASE)
    top.lay(ROSES, BASE + 2.2, "#4a7240", studs=True, material="grass")
    for x in (-138.0, -126.0, -114.0):
        for z in (-12.0, 4.0):
            stamp(b, fx.raised_bed(8.0, 3.0, plants="#c83a5a", wood=STONE_DARK), x, z, BASE + 2.2)
    stamp(b, statue("#b8b4c0", 6.0), -120.0, -4.0, BASE + 2.2)
    stamp(b, fx.bench(6.0, wood=OAK, iron="#3a3a42"), -128.0, 9.2, BASE + 2.2, 2)
    # the east lawn: the grumbling willow in its ring of stones
    top.lay(WILLOW, BASE + 1.0, "#44683c", studs=True, material="grass")
    for k in range(10):
        a = k * math.pi / 5.0
        b.box([80.0 + math.cos(a) * 9.0, BASE + 1.0 + 0.8, -3.0 + math.sin(a) * 9.0],
              [2.4, 1.6, 2.4], STONE_DARK)
    b.cyl([80.0, BASE + 1.0 + 6.0, -3.0], [3.4, 12.0, 3.4], "#4a3a28")
    b.sphere([80.0, BASE + 1.0 + 12.5, -3.0], [6.0, 4.0, 6.0], "#3e5a2e", collide=False)
    # topiary owls along the way to the doors, lamps, benches
    for x in (-14.0, 14.0):
        for z in (-20.0, 10.0):
            stamp(b, topiary_owl(), x, z, y)
    for x in (-50.0, -30.0, 30.0, 50.0):
        stamp(b, fx.lamp_stand(10.0, colour=IRONWORK), x, -20.0, y)
        stamp(b, fx.lamp_stand(10.0, colour=IRONWORK), x, 16.0, y)
    for x in (-40.0, 40.0):
        stamp(b, fx.bench(6.0, wood=OAK, iron="#3a3a42"), x, 4.0, y, 0)
        stamp(b, fx.bench(6.0, wood=OAK, iron="#3a3a42"), x, -12.0, y, 2)
    for x, z, k, q in ((-22.0, 4.0, "garden_gnome", 0), (22.0, 4.0, "lantern", 0),
                       (-56.0, -8.0, "urn", 0), (56.0, -8.0, "urn", 0), (-70.0, 12.0, "statuette", 0),
                       (70.0, 17.0, "birdbath", 0), (-140.0, 17.0, "flower_pot", 0),
                       (128.0, 12.0, "wheelbarrow", 1), (-30.0, -16.0, "jack_o_lantern", 0),
                       (30.0, -16.0, "jack_o_lantern", 0), (120.0, -14.0, "lantern", 0),
                       (-80.0, 16.0, "log_basket", 0), (-76.0, -20.0, "urn", 0)):
        place(b, k, x, z, y, q)
    for x, z in ((-108.0, -16.0), (-132.0, -16.0)):
        place(b, "flower_pot", x, z, BASE + 2.2)
    place(b, "watering_can", -110.0, 9.0, BASE + 2.2, 1)
    for x, z in scatter(rng, rect(122.0, 146.0, -26.0, 18.0), 4, gap=10.0):
        b.tree(x, z, y, 1.1, leaf_c="#2e5232")
    flowers(b, rng, rect(-60.0, -18.0, 6.0, 18.0), y, 26)
    flowers(b, rng, rect(18.0, 56.0, 6.0, 18.0), y, 26)


def _chess(b: ArenaArea, top: Layer) -> None:
    """The wizard's chess lawn west of the castle: a board of turf and
    flagstones with pieces the size of a person."""
    cell = 4.8
    x0, z0 = -142.4, -82.4
    for i in range(8):
        for j in range(8):
            r = rect(x0 + i * cell, x0 + (i + 1) * cell, z0 + j * cell, z0 + (j + 1) * cell)
            top.lay(r, BASE + 0.4, "#e8e0cc" if (i + j) % 2 else "#2e4a2a", studs=True)
    top.lay(rect(x0 - 2.0, x0 + 8 * cell + 2.0, z0 - 2.0, z0 + 8 * cell + 2.0), BASE + 0.3,
            STONE_DARK, studs=True)
    yb = BASE + 0.4
    for i, k in enumerate(("chess_rook", "chess_knight", "", "", "", "", "chess_knight",
                           "chess_rook")):
        x = x0 + (i + 0.5) * cell
        for z, colour, q in ((z0 + 0.5 * cell, "#f2ecdc", 0), (z0 + 7.5 * cell, "#2a2a32", 2)):
            if k:
                place(b, k, x, z, yb, q)
            else:
                stamp(b, pawn(colour, 4.8 if i in (3, 4) else 4.0, crown=i in (3, 4)), x, z, yb)
    for i in (1, 2, 5, 6):
        x = x0 + (i + 0.5) * cell
        for z, colour in ((z0 + 1.5 * cell, "#f2ecdc"), (z0 + 6.5 * cell, "#2a2a32")):
            stamp(b, pawn(colour, 2.8), x, z, yb)


def _greenhouses(b: ArenaArea, top: Layer) -> None:
    """Two glasshouses on the crag east of the castle: glass you can see
    through and not walk through, the plants inside."""
    for gx0, gx1, gz0, gz1 in ((98.0, 144.0, -82.0, -62.0), (98.0, 144.0, -54.0, -34.0)):
        top.reserve(rect(gx0, gx1, gz0, gz1))
        slab(b, rect(gx0, gx1, gz0, gz1), BASE + 0.8, 0.8, STONE_DARK)
        h = BASE + 0.8 + 11.0
        glass = "#bfe0d0"
        openings(b, "z", gx0 + 0.3, 0.6, gz0, gz1, BASE + 0.8, h, glass,
                 [(gz0 + 6.0, gz1 - 6.0, BASE, BASE + 10.0)], material="glass", alpha=0.35)
        openings(b, "z", gx1 - 0.3, 0.6, gz0, gz1, BASE + 0.8, h, glass, (), material="glass",
                 alpha=0.35)
        for z in (gz0 + 0.3, gz1 - 0.3):
            openings(b, "x", z, 0.6, gx0 + 0.6, gx1 - 0.6, BASE + 0.8, h, glass, (),
                     material="glass", alpha=0.35)
            for x in range(int(gx0) + 6, int(gx1) - 2, 8):
                b.box([float(x), (BASE + 0.8 + h) / 2.0, z], [0.4, h - BASE - 0.8, 0.8], "#e8ece8")
        b.box([(gx0 + gx1) / 2.0, h + 0.2, (gz0 + gz1) / 2.0], [gx1 - gx0, 0.4, gz1 - gz0], glass,
              material="glass", alpha=0.35, collide=False)
        stepped_roof(b, rect(gx0, gx1, gz0, gz1), h + 0.4, glass, tiers_n=3, rise=1.4)
        y = BASE + 0.8
        cz = (gz0 + gz1) / 2.0
        stamp(b, fx.table(30.0, 3.4, top="#8a6a4a", legs=OAK_DARK, h=2.8), 124.0, cz, y)
        kinds = ["mandrake_pot", "flower_pot", "venus_trap", "mandrake_pot", "potted_plant",
                 "flower_pot"]
        for i, x in enumerate(range(112, 138, 5)):
            place(b, kinds[(i + int(gz0)) % 6], float(x), cz, y + 2.8)
        for x in (104.0, 140.0):
            place(b, "venus_trap", x, gz0 + 2.4, y)
            place(b, "potted_plant", x, gz1 - 2.4, y)
        place(b, "watering_can", 108.0, cz + 4.4, y, 1)
        place(b, "wheelbarrow", 136.0, gz0 + 3.0, y, 1)


def _north(b: ArenaArea, top: Layer, rng: random.Random) -> None:
    """Behind the castle: the standing stones on the cliff top, pines, the
    herb beds, the founders' benches."""
    y = TURF_TOP
    cx, cz = 0.0, -140.0
    top.lay(rect(-18.0, 18.0, -158.0, -122.0), BASE + 0.8, "#4a6e40", studs=True, material="grass")
    for k in range(9):
        a = k * math.pi * 2.0 / 9.0
        h = 7.0 + (k % 3) * 1.4
        b.box([cx + math.sin(a) * 13.0, BASE + 0.8 + h / 2.0, cz + math.cos(a) * 13.0],
              [2.6, h, 2.0], "#8a8698")
    b.box([cx, BASE + 0.8 + 1.0, cz], [4.0, 2.0, 2.6], "#7a7688")
    place(b, "lantern", cx + 1.0, cz + 6.0, BASE + 0.8)
    for x, z in scatter(rng, rect(-140.0, 140.0, -160.0, -118.0), 22, keep_out=[
            rect(-22.0, 22.0, -162.0, -118.0), rect(78.0, 142.0, -134.0, -122.0)], gap=12.0):
        b.pine(x, z, y, rng.uniform(0.9, 1.3))
    for x in range(84, 140, 12):
        stamp(b, fx.raised_bed(9.0, 3.4, plants="#5a8a3a", wood=OAK_DARK), float(x), -128.0, y)
    for x, z, k in ((-40.0, -128.0, "log_basket"), (40.0, -130.0, "lantern"),
                    (110.0, -120.0, "flower_pot"), (-100.0, -126.0, "garden_gnome"),
                    (96.0, -136.0, "watering_can"), (-60.0, -150.0, "urn")):
        place(b, k, x, z, y)
    for x in (-30.0, 30.0):
        stamp(b, fx.bench(6.0, wood=OAK, iron="#3a3a42"), x, -120.0, y, 0)
    for x, z in ((-130.0, -30.0), (130.0, -100.0), (-98.0, -20.0)):
        boulder(b, x, z, y, 4.0, "#7a7688", seed=int(x))


def _bridge_way(b: ArenaArea, top: Layer) -> None:
    top.lay(rect(-150.0, -74.0, -106.0, -98.0), BASE + 0.3, PATH, studs=True)
    top.lay(rect(-74.0, X0, -106.0, -88.0), BASE + 0.3, PATH, studs=True)
    for x in (-130.0, -100.0):
        stamp(b, fx.lamp_stand(9.0, colour=IRONWORK), x, -109.0, TURF_TOP)


def _pitch(b: ArenaArea, s: Surfaces) -> None:
    """The broom pitch on the grounds south-west: the pitch, three hoops at
    each end, two stands of benches and the commentator's box."""
    s.lay(rect(-176.0, -74.0, 50.0, 100.0), 0.25, "#4e7e3e", studs=True, material="grass")
    for x in (-171.0, -79.0):
        for z, h in ((66.0, 14.0), (75.0, 19.0), (84.0, 14.0)):
            b.cyl([x, 0.25 + h / 2.0, z], [0.8, h, 0.8], "#c8c0b0", material="metal")
            b.add("torus", [x, 0.25 + h + 2.4, z], [4.8, 0.6, 4.8], GOLD, r=[1.5708, 0.0, 0.0],
                  collide=False, material="metal")
    for i, (x0, x1) in enumerate(((-170.0, -134.0), (-118.0, -82.0))):
        s.reserve(rect(x0 - 4.0, x0, 102.0, 111.0))
        for k, h in enumerate((6.0, 4.0, 2.0)):
            s.lay(rect(x0, x1, 102.0 + (2 - k) * 3.0, 111.0 if k == 0 else 102.0 + (3 - k) * 3.0), h,
                  OAK if k % 2 else "#7a5a3a", studs=True)
        flight(b, "x", x0 - 4.0, x0, 102.0, 111.0, 0.0, 6.0, STONE, fill=0.0)
        b.box([(x0 + x1) / 2.0, 7.0, 111.3], [x1 - x0, 14.0, 0.6], "#7a5a3a")
        for j, x in enumerate(range(int(x0) + 5, int(x1) - 2, 9)):
            _flat(b, float(x), 10.6, 111.0, 3.0, 4.0, HOUSES[(j + i) % 4],
                  "banner_red" if (j + i) % 2 else "banner_blue", "z-", 0.2)
    for dx in (-3.0, 3.0):
        for dz in (-3.0, 3.0):
            b.box([-126.0 + dx, 6.0, 44.0 + dz], [0.8, 12.0, 0.8], OAK_DARK)
    slab(b, rect(-130.0, -122.0, 40.0, 48.0), 12.6, 0.6, OAK)
    b.box([-126.0, 15.0, 40.3], [8.0, 4.8, 0.6], OAK)
    for x in (-129.7, -122.3):
        b.box([x, 15.0, 44.3], [0.6, 4.8, 7.4], OAK)
    slab(b, rect(-131.0, -121.0, 39.0, 49.0), 18.0, 0.6, EMBER)
    for x, z, k in ((-160.0, 54.0, "broomstick"), (-156.0, 54.0, "broomstick"),
                    (-90.0, 54.0, "ball_chest"), (-126.0, 54.0, "ball_chest")):
        place(b, k, x, z, 0.25)
    place(b, "broomstick", -178.0, 104.0, 0.0)
    place(b, "lantern", -78.0, 104.0, 0.0)


def _hut(b: ArenaArea, s: Surfaces, rng: random.Random) -> None:
    """The groundskeeper's stone hut, his pumpkins and his woodpile."""
    hx0, hx1, hz0, hz1 = 104.0, 122.0, 50.0, 66.0
    s.reserve(rect(hx0, hx1, hz0, hz1))
    _w(b, "z", hx0 + 0.6, 1.2, hz0, hz1, 0.0, 10.0, "#8a7a6a", (), [(54.0, 60.0, 3.0, 7.0)],
       out=-1, frame=OAK)
    _w(b, "z", hx1 - 0.6, 1.2, hz0, hz1, 0.0, 10.0, "#8a7a6a", (), (), out=1)
    _w(b, "x", hz0 + 0.6, 1.2, hx0 + 1.2, hx1 - 1.2, 0.0, 10.0, "#8a7a6a", (), (), out=-1)
    _w(b, "x", hz1 - 0.6, 1.2, hx0 + 1.2, hx1 - 1.2, 0.0, 10.0, "#8a7a6a",
       [(109.0, 117.0, 0.0, 8.0)], (), out=1, frame=OAK)
    slab(b, rect(hx0 + 1.2, hx1 - 1.2, hz0 + 1.2, hz1 - 1.2), 0.4, 0.4, "#7a6a5a")
    slab(b, rect(hx0 - 1.0, hx1 + 1.0, hz0 - 1.0, hz1 + 1.0), 11.0, 1.0, "#6a4a2a")
    cone_roof(b, (hx0 + hx1) / 2.0, (hz0 + hz1) / 2.0, 11.0, 24.0, 9.0, "#7a5a3a")
    b.box([hx1 - 2.0, 9.0, hz0 + 3.0], [2.6, 18.0, 2.6], "#7a6a5a")
    stamp(b, fx.fireplace(6.0, 6.0, 2.0), hx1 - 1.2 - 1.0, 58.0, 0.4, 3)
    stamp(b, fx.table(5.0, 4.0, top=OAK, legs=OAK_DARK), 110.0, 56.0, 0.4)
    place(b, "teapot", 110.0, 56.0, 0.4 + fx.TABLE_TOP)
    place(b, "armchair", 108.0, 61.4, 0.4, 2)
    place(b, "log_basket", 106.6, 52.6, 0.4, 1)
    # the pumpkin patch: giant ones, a scarecrow
    s.lay(rect(92.0, 138.0, 74.0, 104.0), 0.3, "#5a4a2a")
    keep = [rect(94.0, 104.0, 81.0, 91.0), rect(119.0, 129.0, 89.0, 99.0), rect(112.0, 120.0, 84.0, 92.0)]
    for i, (x, z) in enumerate(scatter(rng, rect(96.0, 134.0, 78.0, 100.0), 9, keep_out=keep,
                                       gap=7.0)):
        place(b, "pumpkin" if i % 3 else "jack_o_lantern", x, z, 0.3, i % 4)
    for x, z in ((99.0, 86.0), (124.0, 94.0)):
        b.sphere([x, 0.3 + 2.6, z], [6.0, 5.2, 6.0], "#e8822a")
        b.cyl([x, 0.3 + 5.4, z], [0.6, 1.0, 0.6], "#4a6a2a")
    b.box([116.0, 0.3 + 4.0, 88.0], [0.5, 8.0, 0.5], OAK_DARK)
    b.box([116.0, 6.3, 88.0], [5.0, 0.4, 0.4], OAK_DARK)
    b.box([116.0, 5.4, 88.0], [2.0, 2.4, 1.0], "#8a5a2a")
    b.sphere([116.0, 7.6, 88.0], [1.4, 1.4, 1.4], "#d8c080")
    b.cone([116.0, 8.9, 88.0], [2.4, 1.6, 2.4], "#5a3a24", collide=False)
    for k in range(5):
        b.box([128.0, 0.7 + k * 1.4, 60.0], [8.0 - k * 1.4, 1.4, 4.0], "#8a5a3a", decal="planks")
    for x, z, k in ((96.0, 69.0, "wheelbarrow"), (132.0, 70.0, "watering_can"),
                    (100.0, 54.0, "lantern"), (138.0, 52.0, "log_basket")):
        place(b, k, x, z, 0.0)


def _boathouse(b: ArenaArea, s: Surfaces) -> None:
    """The boathouse on the shore and its jetty out over the loch."""
    bx0, bx1, bz0, bz1 = -16.0, 16.0, 98.0, 116.0
    s.reserve(rect(bx0, bx1, bz0, bz1))
    slab(b, rect(bx0, bx1, bz0, bz1), 1.0, 1.0, "#7a5a3a")
    _w(b, "z", bx0 + 0.5, 1.0, bz0, bz1, 1.0, 11.0, "#6a4a2e", (), [(104.0, 110.0, 4.0, 8.0)],
       out=-1, frame=OAK_DARK)
    _w(b, "z", bx1 - 0.5, 1.0, bz0, bz1, 1.0, 11.0, "#6a4a2e", (), [(104.0, 110.0, 4.0, 8.0)],
       out=1, frame=OAK_DARK)
    _w(b, "x", bz0 + 0.5, 1.0, bx0 + 1.0, bx1 - 1.0, 1.0, 11.0, "#6a4a2e",
       [(-4.0, 4.0, 0.0, 9.0)], (), out=-1, frame=OAK_DARK)
    slab(b, rect(bx0 - 1.0, bx1 + 1.0, bz0 - 1.0, bz1 + 0.5), 12.0, 1.0, "#5a3a24")
    stepped_roof(b, rect(bx0 - 1.0, bx1 + 1.0, bz0 - 1.0, bz1 + 0.5), 12.0, "#4a3a5a",
                 tiers_n=4, rise=1.4)
    slab(b, rect(-4.0, 4.0, bz1, 150.0), 1.0, 0.6, "#8a6a44")
    for z in range(int(bz1) + 4, 151, 8):
        for x in (-3.6, 3.6):
            b.box([x, (LOCH_BED + 0.4) / 2.0, float(z)], [0.6, 0.4 - LOCH_BED, 0.6], "#5a3a24")
    slab(b, rect(-14.0, -4.0, 132.0, 138.0), 1.0, 0.6, "#8a6a44")
    for x, z, k in ((-12.0, 102.0, "oars"), (12.0, 102.0, "oars"), (-12.0, 112.0, "log_basket"),
                    (10.0, 112.0, "lantern"), (0.0, 146.0, "lantern"), (-10.0, 135.0, "oars"),
                    (1.0, 124.0, "school_trunk")):
        place(b, k, x, z, 1.0)


def _lowland(b: ArenaArea, s: Surfaces, rng: random.Random) -> None:
    """The grounds between the crag and the shore: the path down to the
    boathouse, the founders' mound and its old oak, rocks, the beach."""
    s.lay(rect(-6.0, 6.0, 38.0, 98.0), 0.3, GRAVEL)
    s.lay(rect(-HALF[0], HALF[0], 112.0, 118.0), 0.2, "#a89a84")
    mound = rect(26.0, 64.0, 54.0, 88.0)
    s.lay(rect(34.0, 56.0, 62.0, 80.0), 6.0, "#4e7444", studs=True, material="grass")
    s.lay(rect(30.0, 60.0, 58.0, 84.0), 4.0, "#466a3e", studs=True, material="grass")
    s.lay(mound, 2.0, "#3e6238", studs=True, material="grass")
    b.tree(45.0, 71.0, 6.0, 1.7, leaf_c="#2e5a2e")
    place(b, "lantern", 50.0, 76.0, 6.0)
    stamp(b, fx.bench(6.0, wood=OAK, iron="#3a3a42"), 40.0, 66.0, 6.0, 0)
    s.lay(rect(-52.0, -30.0, 62.0, 86.0), 3.6, "#466a3e", studs=True, material="grass")
    s.lay(rect(-60.0, -22.0, 56.0, 92.0), 1.8, "#3e6238", studs=True, material="grass")
    place(b, "statuette", -41.0, 74.0, 3.6)
    for x, z in scatter(rng, rect(-64.0, 90.0, 40.0, 110.0), 14, keep_out=[
            rect(-10.0, 10.0, 36.0, 118.0), mound, rect(-62.0, -20.0, 54.0, 94.0),
            rect(84.0, 140.0, 40.0, 106.0), rect(-20.0, 20.0, 96.0, 118.0),
            rect(-64.0, -56.0, 36.0, 44.0), rect(56.0, 64.0, 36.0, 44.0)], gap=10.0):
        boulder(b, x, z, 0.0, rng.uniform(2.6, 4.2), "#7a7688", seed=int(x * 3 + z))
    for x, z in ((-44.0, 46.0), (70.0, 104.0), (-68.0, 104.0), (24.0, 104.0)):
        b.tree(x, z, 0.0, 1.2, leaf_c="#2e5232")
    # the hedged walk down to the boathouse, lamps along it
    for x in (-7.6, 7.6):
        for z0, z1 in ((40.0, 60.0), (70.0, 94.0)):
            b.box([x, 1.2, (z0 + z1) / 2.0], [1.6, 2.4, z1 - z0], "#2e5e2a")
        for z in (50.0, 82.0):
            stamp(b, fx.lamp_stand(9.0, colour=IRONWORK), x * 1.4, z, 0.0)
    # the lily pool, raised in its stone rim
    b.cyl([-20.0, 0.7, 46.0], [14.0, 1.4, 14.0], STONE_LIGHT)
    b.cyl([-20.0, 1.43, 46.0], [12.4, 0.06, 12.4], "#3a7a6a", material="glass", alpha=0.8,
          collide=False)
    for dx, dz in ((-3.0, 1.0), (2.0, -2.0), (1.0, 3.0), (-1.0, -3.4)):
        b.cyl([-20.0 + dx, 1.48, 46.0 + dz], [1.8, 0.04, 1.8], "#4a9a4a", collide=False)
    b.sphere([-23.0, 1.72, 47.0], [0.6, 0.5, 0.5], "#f4b8c8", collide=False)
    for x in (-60.0, 60.0):
        stamp(b, fx.lamp_stand(10.0, colour=IRONWORK), x, 40.0, 0.0)
    for x, z, k in ((-20.0, 60.0, "lantern"), (14.0, 70.0, "log_basket"), (70.0, 48.0, "urn"),
                    (-66.0, 48.0, "garden_gnome"), (-19.0, 106.0, "oars")):
        place(b, k, x, z, 0.0)


def _woods(b: ArenaArea, s: Surfaces, rng: random.Random) -> None:
    """The whispering wood east of the crag: pines on hummocks, toadstools,
    a ring of stones in a clearing."""
    for x0, x1, z0, z1 in HUMMOCKS:
        s.lay(rect(x0 + 6.0, x1 - 6.0, z0 + 6.0, z1 - 6.0), 3.8, "#2e4e2a", studs=True,
              material="grass")
        s.lay(rect(x0, x1, z0, z1), 2.0, "#34552e", studs=True, material="grass")

    def height(x: float, z: float) -> float:
        for x0, x1, z0, z1 in HUMMOCKS:
            if x0 + 6.0 <= x <= x1 - 6.0 and z0 + 6.0 <= z <= z1 - 6.0:
                return 3.8
            if x0 <= x <= x1 and z0 <= z <= z1:
                return 2.0
        return 0.0

    def edge(x: float, z: float) -> bool:
        return any(abs(x - e) < 2.0 or abs(z - f) < 2.0
                   for x0, x1, z0, z1 in HUMMOCKS for e in (x0, x1, x0 + 6.0, x1 - 6.0)
                   for f in (z0, z1, z0 + 6.0, z1 - 6.0)
                   if x0 - 2.0 <= x <= x1 + 2.0 and z0 - 2.0 <= z <= z1 + 2.0)

    for x, z in scatter(rng, rect(152.0, 188.0, -160.0, 108.0), 40, keep_out=[
            rect(150.0, 168.0, -66.0, -50.0), rect(160.0, 182.0, -12.0, 12.0)], gap=7.0):
        if edge(x, z):
            continue
        b.pine(x, z, height(x, z), rng.uniform(1.0, 1.5))
    for k in range(7):
        a = k * math.pi * 2.0 / 7.0
        boulder(b, 171.0 + math.cos(a) * 9.0, math.sin(a) * 9.0, 0.0, 2.6, "#6a6878", seed=k)
    for x, z in ((166.0, -4.0), (177.0, 6.0), (162.0, 60.0), (168.0, -110.0)):
        y = height(x, z)
        b.cyl([x, y + 0.6, z], [0.4, 1.2, 0.4], "#e8e0d0")
        b.sphere([x, y + 1.4, z], [1.6, 0.8, 1.6], "#c83a3a")
    for x, z, k in ((171.0, 0.0, "lantern"), (164.0, 62.0, "log_basket"), (180.0, -60.0, "lantern"),
                    (162.0, -140.0, "toad_jar")):
        place(b, k, x, z, height(x, z))


def _banks(b: ArenaArea, s: Surfaces) -> None:
    """No flat field: banks along the crag's foot, a knoll on the shore, a
    rocky outcrop by the boathouse, dry-stone walls between the fields."""
    for x0, x1, z0, z1, h in ((-150.0, -106.0, 24.0, 38.0, 1.6), (-84.0, -20.0, 24.0, 34.0, 1.2),
                              (20.0, 100.0, 24.0, 34.0, 1.4)):
        s.lay(rect(x0, x1, z0, z1), h, "#44683c", studs=True, material="grass")
    s.lay(rect(126.0, 144.0, 28.0, 38.0), 3.6, "#4e7444", studs=True, material="grass")
    s.lay(rect(120.0, 150.0, 24.0, 42.0), 2.0, "#44683c", studs=True, material="grass")
    s.lay(rect(80.0, 94.0, 101.0, 109.0), 3.2, "#4e7444", studs=True, material="grass")
    s.lay(rect(76.0, 98.0, 98.0, 112.0), 1.6, "#44683c", studs=True, material="grass")
    s.lay(rect(-40.0, -26.0, 101.0, 109.0), 3.6, "#7a7688", studs=True)
    s.lay(rect(-44.0, -22.0, 98.0, 112.0), 1.8, "#8a8698", studs=True)
    for axis, at, lo, hi in (("z", -70.0, 50.0, 72.0), ("z", -70.0, 80.0, 100.0),
                             ("x", 46.0, 12.0, 22.0), ("x", 46.0, 68.0, 84.0)):
        rail(b, axis, at, lo, hi, 0.0, "#7a7688", h=1.4, t=1.2)
    b.tree(135.0, 33.0, 3.6, 1.2, leaf_c="#2e5a2e")
    b.tree(87.0, 105.0, 3.2, 1.0, leaf_c="#2e5232")


def _dressing(b: ArenaArea) -> None:
    """More of the things a hider can be, room by room."""
    for x, z, k, y in (
            # the great hall's dais, the entrance hall and its gallery
            (-25.0, -108.4, "candelabra", F1 + 1.6), (25.0, -108.4, "hourglass", F1 + 1.6),
            (-27.0, -104.0, "spellbooks", F1 + 1.6), (27.0, -104.0, "lantern", F1 + 1.6),
            (-13.4, -36.6, "potted_plant", F1), (13.4, -36.6, "potted_plant", F1),
            (-12.0, -60.4, "spellbooks", F2), (12.0, -60.4, "lantern", F2),
            # potions, kitchens
            (-50.0, -100.0, "toad_jar", F1 + 1.1), (-50.0, -88.0, "toad_jar", F1 + 1.1),
            (-50.0, -76.0, "toad_jar", F1 + 1.1), (-44.0, -104.0, "cauldron", F1),
            (61.0, -87.0, "cauldron", F1), (45.8, -93.6, "goblet", F1 + fx.TABLE_TOP),
            (46.0, -80.4, "teapot", F1 + fx.TABLE_TOP),
            # charms, the common room
            (-48.0, -49.0, "spellbooks", F1 + 1.6 + 2.9), (-62.0, -38.6, "lantern", F1 + 3.2),
            (-46.0, -37.4, "spellbooks", F1 + 1.6), (38.6, -47.4, "pie", F1 + 1.8),
            (17.6, -36.6, "potted_plant", F1), (58.4, -37.4, "log_basket", F1),
            # the library, transfiguration, the dormitory, the study
            (-42.4, -100.0, "spellbooks", F2), (-42.4, -80.0, "candelabra", F2),
            (-56.0, -64.4, "owl_cage", F2), (-52.0, -108.4, "potion_bottle", F2),
            (62.6, -92.0, "potted_plant", F2), (-50.8, -59.8, "lantern", F2),
            (-62.8, -59.8, "broomstick", F2), (-62.4, -48.0, "owl_cage", F2),
            (62.4, -42.0, "spellbooks", F2), (20.0, -46.0, "owl_perch", F2),
            # the great tower, the owlery
            (89.4, -102.0, "broomstick", F1), (80.0, -89.4, "school_trunk", F1),
            (88.6, -101.6, "teacups", F2), (72.0, -104.0, "lantern", F3),
            (-174.6, -102.0, "owl_cage", 9.0), (-166.0, -96.6, "owl_perch", 9.0),
            # the terrace and the grounds
            (-10.6, 18.0, "lantern", TURF_TOP), (10.6, 18.0, "lantern", TURF_TOP),
            (-62.0, 16.0, "urn", TURF_TOP), (62.0, 16.0, "urn", TURF_TOP),
            (64.0, -17.0, "statuette", BASE + 1.0), (-106.0, 9.0, "flower_pot", BASE + 2.2),
            (96.0, 62.0, "pumpkin", 0.0), (-6.0, 96.6, "lantern", 0.0), (6.0, 96.6, "lantern", 0.0),
            (134.6, 62.0, "log_basket", 0.0), (-160.0, 96.0, "ball_chest", 0.25),
            (-90.0, 96.0, "broomstick", 0.25), (-28.0, 90.0, "lantern", 1.8),
            (170.0, -85.0, "log_basket", 3.8), (171.0, 36.0, "mandrake_pot", 3.8),
            (135.0, 30.0, "pumpkin", 3.6), (-33.0, 103.0, "lantern", 3.6),
            (88.0, 102.0, "jack_o_lantern", 3.2), (-130.0, 30.0, "flower_pot", 1.6)):
        place(b, k, x, z, y)


def _edges(b: ArenaArea, rng: random.Random) -> None:
    perimeter(b, 30.0, ROCK_DARK, cap="#4e4a5c", rng=rng, ragged=4.0)
    skirt_ring(b, "#2a3a34")
    backdrop(b, "peaks", -4.0, rng, colours=["#2e2a44", "#3a3654", "#262238"], depth=90.0)


# ================================================================ moving things
def _rigs(b: ArenaArea) -> None:
    # the sky, the weather and the loch
    rig(b, "pp_moon", -260.0, 230.0, 420.0, s=110.0, colour="#f4f0dc", halo="#c8c0ff")
    rig(b, "pp_clouds", 0.0, 0.0, 0.0, n=12, span=700.0, h=170.0, colour="#5a5280", a=0.55,
        speed=2.5)
    rig(b, "pp_weather", 0.0, 0.0, 0.0, weather="mist+fireflies", wind=[0.4, 0.2])
    rig(b, "academy_serpent", 60.0, WATER_Y, 146.0)
    rig(b, "academy_moonpath", -6.0, WATER_Y + 0.03, 142.0, toward=[-260.0, 280.0])
    rig(b, "academy_boats", 0.0, WATER_Y, 128.0, spots_xz=[[-9.0, 126.0], [10.0, 140.0],
                                                           [-18.0, 146.0]])
    # the great hall's candles and the hourglasses, the entrance's portraits
    rig(b, "academy_candles", 0.0, C2 - 6.0, -84.0,
        area_rect=[HALL[0] + 3.0, HALL[1] - 3.0, HALL[2] + 3.0, HALL[3] - 3.0], n=70)
    rig(b, "academy_candles", 0.0, C2 - 3.0, -45.0, area_rect=[-8.0, 8.0, -50.0, -40.0], n=14)
    for x, colour, team in ((-22.0, RAVEN, "blue"), (-14.0, EMBER, "red"), (14.0, THORN, ""),
                            (22.0, HOLLOW, "")):
        rig(b, "academy_hourglass", x, F1 + 1.6, HALL[3] - 1.6, colour=colour, team=team)
    for x, z, yaw, who, yy in ((ENTRY[0] + PAINT + 0.5, -46.0, math.pi / 2.0, 0, F1 + 19.6),
                               (ENTRY[0] + PAINT + 0.5, -40.0, math.pi / 2.0, 1, F1 + 19.6),
                               (ENTRY[1] - PAINT - 0.5, -46.0, -math.pi / 2.0, 2, F1 + 19.6),
                               (ENTRY[1] - PAINT - 0.5, -40.0, -math.pi / 2.0, 3, F1 + 19.6),
                               (XB + P / 2.0 + PAINT + 0.5, -48.0, math.pi / 2.0, 4, F2 + 7.6),
                               (XB + P / 2.0 + PAINT + 0.5, -40.0, math.pi / 2.0, 5, F2 + 7.6)):
        rig(b, "academy_portrait", x, yy, z, yaw=yaw, who=who)
    rig(b, "academy_ghost", 0.0, F1 + 4.0, -84.0,
        route_path=[(-30.0, F1 + 4.0, -70.0), (30.0, F1 + 6.0, -96.0), (32.0, F1 + 4.0, -70.0),
                    (-30.0, F1 + 7.0, -100.0)])
    rig(b, "academy_ghost", 0.0, F2 + 3.0, -45.0,
        route_path=[(-50.0, F2 + 3.0, -45.0), (-8.0, F2 + 2.0, -57.0), (48.0, F2 + 3.0, -46.0)],
        tint="#c8f0ff")
    # the library's flying books, the potions' brews, the kitchens' brushes,
    # the charms room's feathers, the study's firebird, the chess set
    rig(b, "academy_books", -58.0, F2 + 8.0, -84.0, r=4.6, n=12)
    for x, z in ((-58.0, -96.2), (-46.0, -96.2), (-58.0, -84.2), (-46.0, -84.2), (-58.0, -72.2),
                 (-46.0, -72.2), (52.0, IZ0 + 5.4)):
        rig(b, "academy_cauldron", x, F1 + 1.8, z, brew="#6ae07a" if x < 0 else "#e8a83a")
    rig(b, "academy_brushes", 52.0, F1, -87.0)
    rig(b, "academy_feathers", -40.0, F1 + 6.0, -45.0)
    rig(b, "academy_firebird", 28.0, F2 + 6.22, -58.0)
    rig(b, "academy_chess", 24.0, F1 + fx.TABLE_TOP + 0.06, -40.0)
    # the towers: the bell, the orrery, bats; owls on their rounds
    rig(b, "academy_bell", (BT[0] + BT[1]) / 2.0, 44.0, (BT[2] + BT[3]) / 2.0)
    rig(b, "academy_orrery", 78.0, F3, -94.0)
    rig(b, "pp_birds", (BT[0] + BT[1]) / 2.0, 66.0, (BT[2] + BT[3]) / 2.0, bird="bat", n=7, r=18.0,
        speed=0.9)
    rig(b, "pp_birds", 79.0, 52.0, -99.0, bird="bat", n=5, r=14.0, speed=1.1)
    owl_routes = [
        [(-170.0, 26.0, -102.0), (-120.0, 34.0, -70.0), (-40.0, 46.0, -120.0), (-140.0, 30.0, -140.0)],
        [(-170.0, 26.0, -102.0), (-60.0, 30.0, 0.0), (60.0, 40.0, 20.0), (-100.0, 28.0, -40.0)],
        [(-170.0, 22.0, -102.0), (-170.0, 40.0, -40.0), (-120.0, 30.0, 60.0), (-180.0, 30.0, 0.0)],
        [(60.0, 44.0, -120.0), (140.0, 30.0, -60.0), (100.0, 36.0, 40.0), (40.0, 50.0, -40.0)],
        [(-20.0, 24.0, 80.0), (60.0, 30.0, 60.0), (120.0, 26.0, 90.0), (0.0, 34.0, 120.0)],
    ]
    for i, path in enumerate(owl_routes):
        rig(b, "academy_owl", path[0][0], path[0][1], path[0][2], route_path=path, seed=i)
    rig(b, "academy_brooms", -125.0, 16.0, 75.0, rx=40.0, rz=20.0, n=4)
    rig(b, "academy_willow", 80.0, BASE + 1.0 + 12.0, -3.0)
    rig(b, "academy_wisps", 170.0, 3.0, 0.0, spread=60.0, n=9)
    rig(b, "academy_wisps", 168.0, 4.0, -110.0, spread=40.0, n=6)
    rig(b, "academy_stones", 0.0, BASE + 0.8, -140.0, r=13.0)
    # chimney smoke, flags and the windows' glow
    rig(b, "pp_smoke", 120.0, 18.0, 53.0, colour="#c8c4d0", n=9, rise=2.6, size=2.6)
    rig(b, "pp_smoke", 52.0, ROOF + 6.0, -107.0, colour="#c8c4d0", n=8, rise=2.4)
    b.cyl([79.0, F3 + 7.0, -99.0], [0.5, 14.0, 0.5], IRONWORK, material="metal")
    rig(b, "pp_flag", 79.0, F3 + 12.0, -99.0, w=6.0, h=3.6, colours=[RAVEN, RAVEN, GOLD], yaw=1.2)
    for x, colours in ((-50.0, [EMBER, EMBER, GOLD]), (50.0, [THORN, THORN, GOLD])):
        b.cyl([x, ROOF + 8.0 + 5.0, -48.0], [0.4, 10.0, 0.4], IRONWORK, collide=False,
              material="metal")
        rig(b, "pp_flag", x, ROOF + 8.0 + 8.4, -48.0, w=6.0, h=3.6, colours=colours, yaw=1.2)
    for x, z, w, h in ((-54.0, Z1 + 0.9, 8.0, 8.0), (-36.0, Z1 + 0.9, 8.0, 8.0),
                       (36.0, Z1 + 0.9, 8.0, 8.0), (54.0, Z1 + 0.9, 8.0, 8.0)):
        rig(b, "pp_glow", x, F1 + 7.0, z, size=[w + 0.6, h + 0.6, 0.1], colour="#ffcf7a", flicker=1)


# ================================================================ the meta
def _meta(b: ArenaArea) -> None:
    spots = Spots(b)
    for x, z in ((-20.0, -20.0), (20.0, -20.0), (-30.0, 0.0), (30.0, 0.0), (-46.0, 10.0),
                 (46.0, 10.0), (-20.0, 16.0), (20.0, 16.0), (-60.0, -4.0), (60.0, -24.0),
                 (-76.0, 4.0), (109.0, -12.0), (-26.0, -8.0), (26.0, -8.0), (-44.0, -20.0),
                 (44.0, -20.0)):
        b.team_spawn("props", x, None, z, yaw=math.pi)
    for x in (-87.0, -82.0, -77.0, -72.0):
        for z in (-43.0, -38.5):
            b.team_spawn("hunters", x, F1, z, yaw=0.0)
    for x in (-74.0, -70.0):
        b.team_spawn("hunters", x, F1, -50.0, yaw=0.0)
    b.mark("pen", -79.0, F1, -44.0, r=12.0)
    hides = [
        # the great hall
        (F1, -34.0, -88.0), (F1, -18.0, -90.0), (F1, 0.0, -76.0), (F1, 18.0, -96.0),
        (F1, 34.0, -84.0), (F1, -34.0, -66.0), (F1 + 1.6, -22.0, -104.0), (F1 + 1.6, 22.0, -104.0),
        # entrance, gallery, charms, common
        (F1, -11.0, -46.0), (F1, 11.0, -58.0), (F2, -4.0, -56.0), (F1, -30.0, -52.0),
        (F1 + 3.2, -62.0, -44.0), (F1, -36.0, -58.0), (F1, 22.0, -54.0), (F1, 58.0, -38.0),
        (F1, 36.0, -38.0),
        # potions, kitchens
        (F1, -62.0, -94.0), (F1, -44.0, -80.0), (F1, -56.0, -68.0), (F1, 46.0, -104.0),
        (F1, 58.0, -70.0), (F1, 46.0, -68.0),
        # upstairs: library, transfiguration, dormitory, study
        (F2, -58.0, -98.0), (F2, -44.0, -91.0), (F2, -56.0, -67.0), (F2, -50.0, -107.0),
        (F2, 52.0, -90.0), (F2, 62.0, -80.0), (F2, 44.0, -78.0), (F2, -51.0, -48.0),
        (F2, -38.0, -36.6), (F2, -22.0, -54.0), (F2, 30.0, -50.0), (F2, 58.0, -44.0),
        (F2, 22.0, -46.0),
        # the great tower, the owlery
        (F1, 77.0, -91.0), (F2, 84.0, -97.0), (F3, 74.0, -100.0), (9.0, -170.0, -105.0),
        # outside on the crag
        (TURF_TOP, -24.0, 9.0), (TURF_TOP, 36.0, -4.0), (BASE + 2.2, -130.0, -4.0),
        (BASE + 1.0, 70.0, 6.0), (BASE + 0.4, -128.0, -60.0), (BASE + 0.4, -110.0, -46.0),
        (BASE + 0.8, 112.0, -76.0), (BASE + 0.8, 130.0, -40.0), (TURF_TOP, 120.0, -100.0),
        (TURF_TOP, -48.0, -132.0), (BASE + 0.8, 8.0, -148.0), (TURF_TOP, 134.0, 2.0),
        # the grounds
        (0.25, -150.0, 80.0), (0.25, -100.0, 66.0), (4.0, -150.0, 106.5), (0.3, 110.0, 82.0),
        (0.4, 113.0, 59.0), (6.0, 48.0, 70.0), (3.6, -33.0, 105.0), (1.0, 0.0, 106.0),
        (1.0, 0.0, 140.0), (0.0, 72.0, 96.0), (0.0, 176.0, -58.0), (3.8, 170.0, 36.0),
        (0.0, 168.0, 0.0), (0.0, -170.0, 0.0), (0.0, -156.0, -60.0),
    ]
    for level, x, z in hides:
        spots.mark("hide", level, x, z)
    searches = [
        (F1, 0.0, -84.0, "the great hall"), (F1, 0.0, -42.0, "the entrance hall"),
        (F1, -52.0, -82.0, "the potions classroom"), (F1, 52.0, -87.0, "the kitchens"),
        (F1, -32.0, -50.0, "the charms classroom"), (F1, 40.0, -54.0, "the common room"),
        (F2, -54.0, -78.0, "the library"), (F2, 52.0, -80.0, "the transfiguration classroom"),
        (F2, -40.0, -48.0, "the dormitory"), (F2, 38.0, -54.0, "the headmaster's study"),
        (F2, 0.0, -57.0, "the gallery"),
        (F1, 79.0, -94.0, "the trophy room"), (F2, 84.0, -99.0, "the divination room"),
        (F3, 79.0, -99.0, "the astronomy tower"), (9.0, -170.0, -101.0, "the owlery"),
        (TURF_TOP, 0.0, 14.0, "the front terrace"), (BASE + 2.2, -122.0, 4.0, "the rose garden"),
        (BASE + 0.4, -124.0, -62.0, "the chess lawn"), (BASE + 0.8, 120.0, -72.0, "the greenhouses"),
        (BASE + 0.8, 0.0, -134.0, "the standing stones"), (0.25, -125.0, 75.0, "the broom pitch"),
        (0.0, 100.0, 70.0, "the groundskeeper's hut"), (0.3, 112.0, 98.0, "the pumpkin patch"),
        (1.0, 0.0, 108.0, "the boathouse"), (3.8, 171.0, -27.0, "the whispering wood"),
        (6.0, 45.0, 66.0, "the old oak"),
    ]
    for level, x, z, name in searches:
        spots.mark("search", level, x, z, name=name)
        b.landmark(x, z, name)
    b.landmark(-79.0, -46.0, "detention")
    b.camera(0.0, 70.0, 150.0, 0.0, 14.0, -40.0)
    b.camera(-30.0, F1 + 16.0, -66.0, 8.0, F1 + 4.0, -96.0)
    b.camera(170.0, 60.0, -150.0, 40.0, 10.0, -60.0)
    b.extra.update({"accent": "#b48aff", "twist": "transfig", "pen_key": "pen",
                    "round_seconds": 260.0})
    if spots.dropped:
        b.extra["dropped_spots"] = [list(d) for d in spots.dropped]


def build(b: ArenaArea) -> None:
    rng = random.Random(1123)
    ground(b, GROUND, soil="#3a3028", material="grass", holes=[LOCH])
    s = Surfaces(b)
    for r in (rect(-12.0, 12.0, 22.0, 38.0), rect(-100.0, -90.0, 22.0, 34.0),
              rect(104.0, 114.0, 22.0, 34.0), rect(CRAG[1], 166.0, -62.0, -54.0)):
        s.reserve(r)
    _edges(b, rng)
    _loch(b)
    top = Layer(b, BASE)
    _crag(b, s, top, rng)
    _shell(b)
    _partitions(b)
    _towers(b)
    _stairs(b)
    _paint(b)
    _lights(b)
    _great_hall(b)
    _entrance(b)
    _potions(b)
    _kitchens(b)
    _charms(b)
    _common(b)
    _library(b)
    _transfig(b)
    _dorm(b)
    _study(b)
    _great_tower(b)
    _pen(b)
    _owlery(b, top)
    _terrace(b, top, rng)
    _chess(b, top)
    _greenhouses(b, top)
    _bridge_way(b, top)
    _north(b, top, rng)
    top.lay(CRAG, TURF_TOP, TURF, studs=True, material="grass")
    top.lay(PINNACLE, TURF_TOP, TURF, studs=True, material="grass")
    _pitch(b, s)
    _hut(b, s, rng)
    _boathouse(b, s)
    _lowland(b, s, rng)
    _woods(b, s, rng)
    _banks(b, s)
    _dressing(b)
    _rigs(b)
    _meta(b)
    cat.finish(b, "spellbooks")
