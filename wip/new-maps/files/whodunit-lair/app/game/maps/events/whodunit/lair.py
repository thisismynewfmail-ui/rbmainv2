"""Doctor Morrow's Volcano -- a housewarming in a hollow volcano, 1966.

Every spy, henchman and heiress in the world has been invited to see the new
lair.  It is five floors of white leather, walnut and stainless steel, hung
round a rocket in the throat of the mountain, over a turquoise grotto -- and
the floor is mostly trapdoors.

Layout (north is -z; the sea and the sunset are to the south, +z)::

    z -68 +==================== the mountain ===================+
          | THE SHARK    |  THE CONTROL CENTRE   |  THE PLANT    |   1st floor (0)
          | WALK (the    |  (tiers from 0 up to  |  (lava, the   |
          | tank)        |  14, the big screen)  |  turbine)     |
    z -34 +--------------+---- the ring ---------+---------------+
          | THE LASER LAB|  o                 o  |               |
          |              |     THE LAUNCH PAD    |  THE CANTEEN  |
    z  -6 +--------------+     (the rocket, the  |               |
          | THE LOCKERS  |  o   moat round it) o |               |
    z  18 +--------------+---- the ring ---------+---------------+
          | THE ORANGE   |     RECEPTION         |  THE TEAL     |
          | STAIRS       |                       |  STAIRS       |
    z  46 +==============+=== the south face ====+===============+
             the landing (0), the palm terrace (14), the Doctor's and the
             cat's balconies (29) with the monorail station between them
    z  68    THE BEACH, the cove, two very large heads

    2nd floor (14)  the LOUNGE over the lab (its pit, the tank for a wall),
                    the CONFERENCE HALL over the canteen (two floors high),
                    the ARMOURY over the plant, the TWIST CLUB over reception
    3rd floor (29)  PHASE TWO and the DOCTOR'S BEDROOM over the lounge, the
                    SPA over the tank (its pool has a glass floor), the ORGAN
                    LOFT over the control centre, the CAT'S BEDROOM (bigger)
                    over the armoury, the STOLEN WONDERS over the club
    the lip (43)    the CASINO, the crater garden, the helipad, the radar
    under it all    the GROTTO (-15): the pool the trapdoors empty into, the
                    submarine, the boardwalk, the cave mouth onto the beach

The ways up and down: two stairs four floors tall (orange west, teal east),
the tiers of the control centre, the station's stairs on the south face, the
cliff steps down to the beach, the secret stair behind the lounge fire, and
fourteen trapdoors, which only go down.
"""
from __future__ import annotations

import math
import random
from typing import Dict, List, Sequence, Tuple

from ..kit import ArenaArea, carve, letters, rect, sign_decal, slab
from ..prop_panic import furniture as fx
from ..prop_panic.catalogue import B, C, K, M, R, stamp
from ..prop_panic.catalogue import S as O
from ..prop_panic.rooms import covering, interior
from .common import Walls, ceiling, clear_spot, rail, rail_gaps, rig, room, stair

Rect = Tuple[float, float, float, float]

HALF = (88.0, 92.0)
SKY = {"top": "#6d72c6", "horizon": "#ffac78", "sun": [-0.50, 0.40, 0.78], "clouds": 0.5,
       "tint": "#ffdcb8"}
AMBIENT = "#ffe2cc"
GROUND = "#1f8fa4"
FOG = 800.0

# ------------------------------------------------------------------ palette
WHITE = "#f6f2ea"          # white leather, white concrete
CREAM = "#efe0c4"
TEAL = "#12a39c"
TEAL_DARK = "#0b6e70"
AQUA = "#7fe4dc"
ORANGE = "#f57c1f"
ORANGE_DARK = "#c4551a"
CORAL = "#ff5a3c"          # lava, and whatever it lights
LAVA = "#ff7a2a"
YELLOW = "#ffc52e"
STEEL = "#c3ccd4"
STEEL_DARK = "#6f7a86"
GUNMETAL = "#3b4350"
WALNUT = "#8c5a34"
WALNUT_DARK = "#5f3a22"
BLACK = "#23252c"
SHAG = "#fbf7ee"
GLASS = "#9fe0e4"
WARM = "#ffe6ae"
SAND = "#f2d79c"
PINK = "#ff8fb0"
LEAF = "#3fa650"
LEAF_DARK = "#2b8044"
ROCKS = ["#6a424c", "#74494f", "#5e3b48", "#7d5152", "#663f4e"]
ROCK = ROCKS[0]
ROCK_DARK = "#4c303d"

# ------------------------------------------------------------------- levels
BED, SEA, GF = -19.4, -17.0, -15.0      # the pool's floor, its water, the dry rock
L1, L2, L3, L4 = 0.0, 14.0, 29.0, 43.0
SL = 0.8                                # a floor's thickness (the first floor: 1.6)
C0, C1, C2, C3 = L1 - 1.6, L2 - SL, L3 - SL, L4 - SL
X0, X1, Z0, Z1 = -66.0, 66.0, -68.0, 46.0          # the faces that shut the lair in
P = 0.8                                 # an inside wall
H = P / 2.0
XW, XE, ZN, ZS, ZH = -30.0, 30.0, -34.0, 26.0, 18.0
FACE = Z1 + 1.2                         # the outside of the south face
HOLE = (-22.0, 22.0, -26.0, 18.0)       # the throat of the volcano
RX, RZ = 0.0, -4.0                      # the rocket
WELL_W = (-58.0, -38.0, ZH + H, 26.8)   # the stairs' wells, all the way up
WELL_E = (38.0, 58.0, ZH + H, 26.8)
SECRET = (-76.0, -69.0, -32.4, 0.0)     # the secret stair, in the west rock
SECRET_IN = (-69.0, X0, -32.4, -26.8)   # behind the lounge fire, and behind
SECRET_OUT = (-69.0, X0, -6.8, -1.0)    # the sun in the bedroom
PIT = (-58.0, -38.0, -18.0, 0.0)        # the lounge's pit, 2.4 down
PIT_Y = L2 - 2.4
SPA = (-60.0, -36.0, -62.0, -44.0)      # the spa's pool, glass under it
SPA_Y = L3 - 1.6
TUBE = 3.2                              # half of a drop tube, inside

# the trapdoors: key -> (x, z, floor, room it belongs to)
HATCHES: Dict[str, Tuple[float, float, float, str]] = {
    "con1": (36.0, -24.0, L2, "con"), "con2": (61.0, -2.0, L2, "con"), "con3": (50.0, 11.5, L2, "con"),
    "lou1": (-38.0, -27.0, L2, "lou"), "lou2": (-52.0, 11.0, L2, "lou"),
    "cas1": (-11.0, 13.0, L4, "cas"), "cas2": (11.0, 13.0, L4, "cas"),
    "gan1": (-17.5, -4.0, L2, "gan"), "gan2": (17.5, -4.0, L2, "gan"),
    "ctl1": (-9.0, -61.5, L1, "ctl"), "ctl2": (9.0, -61.5, L1, "ctl"),
    "lab1": (-59.0, -13.0, L1, "lab"), "cnt1": (60.0, -20.0, L1, "cnt"), "rec1": (0.0, 36.0, L1, "rec"),
}
TUBED = ("con1", "con2", "con3", "lou1", "lou2")


def _hatch(key: str, half: float = 3.0) -> Rect:
    x, z, _, _ = HATCHES[key]
    return (x - half, x + half, z - half, z + half)


def _hatches_at(level: float, half: float = 3.0) -> List[Rect]:
    return [_hatch(k, half) for k, v in HATCHES.items() if v[2] == level]


def _mid(a: float, c: float) -> float:
    return (a + c) / 2.0


def _box(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, colour: str,
         **kw):
    """A box by its six faces."""
    return b.box([_mid(x0, x1), _mid(y0, y1), _mid(z0, z1)], [x1 - x0, y1 - y0, z1 - z0], colour, **kw)


# ================================================================ the walls
def _walls() -> Walls:
    w = Walls(STEEL, WHITE)
    w.trim_from_door = True
    w.proud = 0.1
    door = lambda a, c, y, h=9.0: (a, c, y, y + h, "door")                 # noqa: E731
    gap = lambda a, c, y0, y1: (a, c, y0, y1, "open")                      # noqa: E731
    win = lambda a, c, y0, y1: (a, c, y0, y1, "win")                       # noqa: E731
    # ---- the ring's west and east walls, all the way back and front
    west = [door(-20.0, -13.6, L1), door(4.0, 10.4, L1), door(19.2, 25.6, L1, 10.0), door(32.0, 38.4, L1),
            door(-61.2, -54.8, L1), gap(-52.0, -38.0, 2.0, 26.0),
            gap(-14.0, -4.0, L2, L2 + 10.0), door(5.0, 11.4, L2), door(19.2, 25.6, L2, 10.0),
            door(32.0, 38.4, L2), gap(-21.6, -16.4, 22.4, C2),
            door(-24.0, -17.6, L3), door(4.0, 10.4, L3), door(19.2, 25.6, L3, 10.0), door(32.0, 38.4, L3),
            door(-47.0, -40.6, L3)]
    east = [door(-14.0, -7.6, L1), door(6.0, 12.4, L1), door(19.2, 25.6, L1, 10.0), door(32.0, 38.4, L1),
            door(-61.2, -54.8, L1),
            gap(-14.0, -4.0, L2, L2 + 10.0), door(5.0, 11.4, L2), door(19.2, 25.6, L2, 10.0),
            door(32.0, 38.4, L2), gap(-21.6, -16.4, 22.4, C2), door(-40.8, -35.0, L2),
            win(-20.0, 4.0, L3 + 2.6, L3 + 11.0), door(19.2, 25.6, L3, 10.0), door(32.0, 38.4, L3),
            door(-47.0, -40.6, L3)]
    w.add("z", XW, Z0, Z1, L1, C3, WHITE, west, t=P)
    w.add("z", XE, Z0, Z1, L1, C3, WHITE, east, t=P)
    # ---- the north wall: the tank's windows, the control centre's tunnel
    # and its arches onto the ring, the organ loft's
    w.add("x", ZN, X0, XW - H, L1, C3, WHITE,
          [door(-51.2, -44.8, L1), gap(-64.0, -53.0, 1.6, 11.6), gap(-43.0, -32.0, 1.6, 11.6),
           gap(-63.0, -33.0, L2 + 1.6, L2 + 12.6), door(-51.2, -44.8, L3)], t=P)
    w.add("x", ZN, XW + H, XE - H, L1, C3, WHITE,
          [gap(-4.5, 4.5, L1, L1 + 9.0), gap(-27.0, -10.0, L2, L2 + 11.5), gap(-8.0, 8.0, L2, L2 + 11.5),
           gap(10.0, 27.0, L2, L2 + 11.5), gap(-13.0, 13.0, L3, L3 + 11.0)], t=P)
    w.add("x", ZN, XE + H, X1, L1, C3, WHITE,
          [door(44.0, 50.4, L1), door(44.0, 50.4, L2), door(59.2, 65.2, L3)], t=P)
    # ---- the organ loft's back wall
    w.add("x", -52.4, XW + H, XE - H, L3, C3, WHITE, t=P)
    # ---- the south wall of the ring: three arches into each hall
    arches = []
    for y in (L1, L2, L3):
        arches += [gap(-20.0, -12.0, y, y + 10.5), gap(-4.0, 4.0, y, y + 10.5), gap(12.0, 20.0, y, y + 10.5)]
    w.add("x", ZS, XW + H, XE - H, L1, C3, WHITE, arches, t=P)
    # ---- the stair halls' north walls
    w.add("x", ZH, X0, XW - H, L1, C3, WHITE,
          [door(-37.0, -31.0, L1), door(-37.0, -31.0, L2), gap(-63.6, -58.4, 22.4, C2), door(-37.0, -31.0, L3)],
          t=P)
    w.add("x", ZH, XE + H, X1, L1, C3, WHITE,
          [door(31.0, 37.0, L1), door(31.0, 37.0, L2), gap(58.4, 63.6, 22.4, C2), door(59.2, 65.2, L3)], t=P)
    # ---- the south face: doors onto each terrace, and all the glass it
    # can carry
    face = [door(-44.0, -37.6, L1), door(37.6, 44.0, L1), door(-16.0, -9.6, L1), door(9.6, 16.0, L1),
            win(-6.0, 6.0, L1 + 2.0, L1 + 11.0), win(-28.0, -19.0, L1 + 2.0, L1 + 11.0),
            win(19.0, 28.0, L1 + 2.0, L1 + 11.0),
            door(-44.0, -37.6, L2), door(37.6, 44.0, L2), door(-10.0, -3.6, L2), door(3.6, 10.0, L2),
            win(-28.0, -13.0, L2 + 2.0, L2 + 12.0), win(13.0, 28.0, L2 + 2.0, L2 + 12.0),
            gap(-63.4, -58.6, 22.4, C2), gap(58.6, 63.4, 22.4, C2),
            door(-44.0, -37.6, L3), door(37.6, 44.0, L3), door(-29.0, -23.0, L3),
            win(-19.0, -7.0, L3 + 2.0, L3 + 11.0), win(-5.0, 7.0, L3 + 2.0, L3 + 11.0),
            win(9.0, 21.0, L3 + 2.0, L3 + 11.0)]
    for y in (L1, L2, L3):
        face += [win(-50.0, -46.0, y + 2.6, y + 10.0), win(46.0, 50.0, y + 2.6, y + 10.0)]
    w.add("x", Z1 + 0.6, X0, X1, L1, C3, WHITE, face, t=1.2, out=1)
    # ---- partitions: the lab from the lockers (under the pit it stops
    # short), Phase Two from the bedroom
    for lo, hi, top, holes in ((X0, PIT[0] - 0.4, C1, []), (PIT[0] - 0.4, PIT[1] + 0.4, PIT_Y - SL, [door(-50.0, -43.6, L1)]),
                               (PIT[1] + 0.4, XW - H, C1, [])):
        w.add("x", -6.0, lo, hi, L1, top, WHITE, holes, t=P)
    w.add("x", -8.0, X0, XW - H, L3, C3, WHITE, [door(-44.0, -37.6, L3)], t=P)
    return w


# ============================================================== the mountain
def _shell(b: ArenaArea, rng: random.Random) -> None:
    """The rock the lair is cut into: solid to the edge of the place, a rim
    of crags round the lip, open to the south."""
    def crag(x0: float, x1: float, z0: float, z1: float) -> None:
        c = rng.choice(ROCKS)
        _box(b, x0, x1, BED - 2.0, C0, z0, z1, rng.choice(ROCKS))
        # the middle course, with the secret stair cut out of it: the shaft
        # all the way up, its doors only as high as doors are
        cut = [SECRET, SECRET_IN, SECRET_OUT] if x1 == X0 else []
        for piece in carve((x0, x1, z0, z1), cut):
            _box(b, piece[0], piece[1], C0, C3, piece[2], piece[3], c)
        for door, y in ((SECRET_IN, L2), (SECRET_OUT, L3)) if cut else ():
            a, e = max(z0, door[2]), min(z1, door[3])
            if e - a > 0.01:
                if y == L3:
                    _box(b, door[0], door[1], C0, L3 - 1.2, a, e, c)
                _box(b, door[0], door[1], y + 9.0, C3, a, e, c)
        _box(b, x0, x1, C3, L4 + rng.uniform(12.0, 19.0), z0, z1, rng.choice(ROCKS), studs=True)

    edges = [-92.0, -79.0, -68.0, -55.0, -41.0, -28.0, -14.0, 1.0, 15.0, 30.0, FACE]
    for z0, z1 in zip(edges, edges[1:]):
        crag(-88.0, X0, z0, z1)
        crag(X1, 88.0, z0, z1)
    xs = [X0, -52.0, -38.0, -23.0, -8.0, 7.0, 22.0, 36.0, 51.0, X1]
    for x0, x1 in zip(xs, xs[1:]):
        crag(x0, x1, -92.0, Z0)
    # the secret stair's shaft has a lid and a floor of the same rock
    # ---- the arms of the cove: three rows of ledges either side, each a
    # leap below the last towards the sea, their outer row a wall.  The
    # monorail's tunnel runs through the first of them.
    rows = [(52.0, 62.0), (62.0, 73.0), (73.0, 88.0)]
    steps = [(FACE, 56.0, (54.0, 57.0, 60.0)), (56.0, 66.0, (40.0, 54.5, 58.0)), (66.0, 76.0, (26.0, 37.5, 54.0)),
             (76.0, 83.0, (12.0, 23.5, 50.0)), (83.0, 92.0, (36.0, 40.0, 47.0))]
    bend = (52.0, 65.6, FACE, 61.4)
    for sx in (-1.0, 1.0):
        for z0, z1, tops in steps:
            for (a, c), top in zip(rows, tops):
                colour = rng.choice(ROCKS)
                hole = sx, a, c
                box = (a, c, z0, z1)
                if a < bend[1] and z0 < bend[3]:
                    _side(b, sx, box, BED - 2.0, 22.0, rng.choice(ROCKS))
                    for q in carve(box, [bend]):
                        _side(b, sx, q, 22.0, 29.0, colour)
                    _side(b, sx, box, 29.0, top, rng.choice(ROCKS), studs=True)
                else:
                    _side(b, sx, box, BED - 2.0, top, colour, studs=True)


def _side(b: ArenaArea, sx: float, area: Rect, y0: float, y1: float, colour: str, **kw):
    """A box drawn for the east side, on whichever side ``sx`` says."""
    x0, x1, z0, z1 = area
    lo, hi = (x0, x1) if sx > 0 else (-x1, -x0)
    return _box(b, lo, hi, y0, y1, z0, z1, colour, **kw)


def _slopes(b: ArenaArea, rng: random.Random) -> None:
    """The outside of the volcano, for whoever sees it from the air: courses
    of blocks from the crags down to the jungle and the sea."""
    greens = ["#3f9a4c", "#4fae55", "#2f8446", "#5cb85a", "#3a8f58"]
    courses = [(-22.0, 0.0, 150.0, 1.0), (-2.0, 16.0, 136.0, 0.8), (12.0, 31.0, 122.0, 0.35), (26.0, 45.0, 108.0, 0.1),
               (40.0, 54.0, 97.0, 0.0)]
    for k, (y0, y1, reach, green) in enumerate(courses):
        inner = 84.0
        for side in ("x-", "x+", "z-"):
            span = reach
            u = -span + 2.0
            end = 90.0 if side[0] == "x" else span
            while u < end:
                w = rng.uniform(13.0, 21.0)
                m = u + w / 2.0
                far = min(reach, reach * 1.42 - abs(m)) + rng.uniform(-4.0, 3.0)
                top = y1 + rng.uniform(-3.5, 2.0)
                if side[0] == "x" and m > 44.0:
                    top = min(top, 46.0 - (m - 44.0) * 0.3)
                if far > inner + 4.0 and top > y0 + 3.0:
                    c = rng.choice(greens) if rng.random() < green else rng.choice(ROCKS)
                    sign = -1.0 if side.endswith("-") else 1.0
                    at = sign * (inner + far) / 2.0
                    size = far - inner
                    low = y0 - rng.uniform(0.0, 3.0)
                    if side[0] == "x":
                        b.box([at, _mid(low, top), m], [size, top - low, w], c, collide=False, studs=True)
                    else:
                        b.box([m, _mid(low, top), at], [w, top - low, size], c, collide=False, studs=True)
                u += w


# ================================================================== the sea
def _sea(b: ArenaArea) -> None:
    pool = (X0 - 1.3, X1 + 1.3, Z0 - 1.3, 92.0)          # (its edges lost in the rock)
    for x0, x1, z0, z1 in carve((-1300.0, 1300.0, -1300.0, 1300.0), [pool]):
        _box(b, x0, x1, SEA - 0.4, SEA, z0, z1, "#2a9fc6", collide=False)
    # the bottom, under the pool, the cave and the cove
    _box(b, X0, X1, BED - 2.0, BED, Z0, FACE, "#3fd0c4")
    _box(b, -52.0, 52.0, BED - 2.0, BED, FACE, 92.0, "#58d8c4")
    # the water: one clear sheet, the grotto's and the cove's
    for area in ((X0, X1, Z0, FACE), (-52.0, 52.0, FACE, 92.0)):
        _box(b, area[0], area[1], SEA - 0.1, SEA, area[2], area[3], "#28d6cf", collide=False, material="glass", alpha=0.42)
    # nobody swims out of the cove: a line of buoys, and a wall no one sees
    _box(b, -52.0, 52.0, BED, 18.0, 91.0, 91.6, "#ffffff", alpha=0.02)


# ================================================================ the floors
def _floors(b: ArenaArea) -> None:
    wells = [WELL_W, WELL_E]
    tubes = [_hatch(k, TUBE) for k in TUBED]
    # ---- the first floor: rock underneath, whatever each room lays on top
    for piece in carve((X0, X1, Z0, Z1), [HOLE] + wells + tubes + _hatches_at(L1)):
        slab(b, piece, L1, 1.6, ROCK_DARK)
    # the launch pad and its two bridges, on the blast duct
    for q in PAD:
        slab(b, q, L1, 1.6, STEEL_DARK)
    for z0, z1 in ((HOLE[2], RZ - 11.0), (RZ + 11.0, HOLE[3])):
        slab(b, (-3.5, 3.5, z0, z1), L1, 1.6, STEEL_DARK)
    # ---- the second
    ring = (XW + H, XE - H, ZN + H, ZS - H)
    west, east = (X0, XW - H, ZN + H, ZH - H), (XE + H, X1, ZN + H, ZH - H)
    hall_w, hall_e = (X0, XW - H, ZH + H, Z1), (XE + H, X1, ZH + H, Z1)
    south = (XW + H, XE - H, ZS + H, Z1)
    ne = (XE + H, X1, Z0, ZN - H)
    for area, holes, colour in ((ring, [HOLE], STEEL_DARK), (west, [PIT, _hatch("lou1"), _hatch("lou2")], WALNUT_DARK),
                                (east, [_hatch(k) for k in ("con1", "con2", "con3")], WALNUT_DARK),
                                (hall_w, [WELL_W], ORANGE_DARK), (hall_e, [WELL_E], TEAL_DARK),
                                (south, [], WALNUT_DARK), (ne, [], STEEL_DARK)):
        for piece in carve(area, holes):
            slab(b, piece, L2, SL, colour)
    # the lounge's pit: its floor and the box it hangs in
    slab(b, (PIT[0] - 0.4, PIT[1] + 0.4, PIT[2] - 0.4, PIT[3] + 0.4), PIT_Y, SL, WALNUT_DARK)
    for x0, x1, z0, z1 in ((PIT[0] - 0.4, PIT[0], PIT[2] - 0.4, PIT[3] + 0.4), (PIT[1], PIT[1] + 0.4, PIT[2] - 0.4, PIT[3] + 0.4),
                           (PIT[0], PIT[1], PIT[2] - 0.4, PIT[2]), (PIT[0], PIT[1], PIT[3], PIT[3] + 0.4)):
        _box(b, x0, x1, PIT_Y, C1, z0, z1, WALNUT_DARK)
    # the service ring round the rocket and its two gantries
    for q in carve((-13.0, 13.0, RZ - 13.0, RZ + 13.0), [(-7.7, 7.7, RZ - 7.7, RZ + 7.7)]):
        slab(b, q, L2, SL, STEEL_DARK)
    for sx, key in ((-1.0, "gan1"), (1.0, "gan2")):
        lo, hi = (HOLE[0], -13.0) if sx < 0 else (13.0, HOLE[1])
        for q in carve((lo, hi, RZ - 3.5, RZ + 3.5), [_hatch(key)]):
            slab(b, q, L2, SL, STEEL_DARK)
    # ---- the third
    north = (XW + H, XE - H, Z0, ZN - H)
    nw = (X0, XW - H, Z0, ZN - H)
    for area, holes, colour in ((ring, [HOLE], STEEL_DARK), (west, [], WALNUT_DARK), (north, [], WALNUT_DARK),
                                (nw, [SPA], WHITE), (ne, [], WALNUT_DARK), (hall_w, [WELL_W], ORANGE_DARK),
                                (hall_e, [WELL_E], TEAL_DARK), (south, [], WALNUT_DARK),
                                ((58.8, X1, ZN + H, ZH - H), [], STEEL_DARK)):
        for piece in carve(area, holes):
            slab(b, piece, L3, SL, colour)
    for z0, z1 in ((HOLE[2], RZ - 7.4), (RZ + 7.4, HOLE[3])):
        slab(b, (-3.5, 3.5, z0, z1), L3, SL, STEEL_DARK)
    # the spa's pool: a glass floor, and the shark under it
    _box(b, SPA[0] - 0.4, SPA[1] + 0.4, SPA_Y - 0.4, SPA_Y, SPA[2] - 0.4, SPA[3] + 0.4, AQUA, material="glass", alpha=0.35)
    for x0, x1, z0, z1 in ((SPA[0] - 0.4, SPA[0], SPA[2] - 0.4, SPA[3] + 0.4), (SPA[1], SPA[1] + 0.4, SPA[2] - 0.4, SPA[3] + 0.4),
                           (SPA[0], SPA[1], SPA[2] - 0.4, SPA[2]), (SPA[0], SPA[1], SPA[3], SPA[3] + 0.4)):
        _box(b, x0, x1, SPA_Y, C2, z0, z1, WHITE)
    # ---- the lip of the crater, and the casino out over the south face
    for piece in carve((X0, X1, Z0, FACE), [HOLE] + wells):
        slab(b, piece, L4, SL, "#d8c8b0")
    slab(b, (-46.0, 46.0, FACE, 52.0), L4, SL, WHITE)
    # the high rollers' balconies, out over the crater
    for key in ("cas1", "cas2"):
        x = HATCHES[key][0]
        for q in carve((x - 5.0, x + 5.0, 8.0, HOLE[3]), [_hatch(key)]):
            slab(b, q, L4, SL, WHITE)
    # ---- the terraces on the south face
    slab(b, (-52.0, 52.0, FACE, 68.0), L1, 1.6, "#d8c8b0")
    slab(b, (-52.0, 52.0, FACE, 62.0), L2, 1.2, WHITE)
    slab(b, (-52.0, -22.0, FACE, 59.0), L3, SL, WHITE)
    slab(b, (22.0, 52.0, FACE, 59.0), L3, SL, WHITE)
    slab(b, (-12.0, 12.0, FACE, 55.0), STATION, 0.6, WHITE)


STATION = 23.2                          # the monorail platform
PAD = [(-11.0, 11.0, RZ - 6.5, RZ + 6.5), (-9.0, 9.0, RZ - 9.0, RZ - 6.5), (-9.0, 9.0, RZ + 6.5, RZ + 9.0),
       (-6.5, 6.5, RZ - 11.0, RZ - 9.0), (-6.5, 6.5, RZ + 9.0, RZ + 11.0)]


# ================================================================ the stairs
def _flight(b: ArenaArea, axis: str, foot: float, head: float, lo: float, hi: float, y0: float, y1: float,
            colour: str, nose: str = "", rise: float = 1.3, thick: float = 1.9, base: float = None,
            sink: float = 0.0) -> int:
    """A flight from ``foot`` up to ``head`` along ``axis``, its treads
    ``thick`` (or solid down to ``base``), a strip along every nosing.  The
    first treads go ``sink`` into the floor (over a well they fill it).
    Returns how many steps it took."""
    steps = max(1, int(math.ceil((y1 - y0) / rise - 1e-6)))
    dy, run = (y1 - y0) / steps, (head - foot) / steps
    for i in range(steps):
        a, c = sorted((foot + run * i, foot + run * (i + 1)))
        top = y0 + dy * (i + 1)
        low = base if base is not None else max(top - thick, y0 - sink)
        front = foot + run * i
        if axis == "x":
            _box(b, a, c, low, top, lo, hi, colour)
        else:
            _box(b, lo, hi, low, top, a, c, colour)
        if nose:
            n0, n1 = sorted((front - (0.04 if run > 0 else -0.04), front + (0.3 if run > 0 else -0.3)))
            if axis == "x":
                _box(b, n0, n1, top - 0.14, top + 0.04, lo + 0.02, hi - 0.02, nose, collide=False)
            else:
                _box(b, lo + 0.02, hi - 0.02, top - 0.14, top + 0.04, n0, n1, nose, collide=False)
    return steps


def _banister(b: ArenaArea, axis: str, at: float, foot: float, head: float, y0: float, y1: float, colour: str,
              cap: str = STEEL, rise: float = 1.3, first: int = 1, t: float = 0.4) -> None:
    """A banister up the side of a :func:`_flight`, a panel on every step."""
    steps = max(1, int(math.ceil((y1 - y0) / rise - 1e-6)))
    dy, run = (y1 - y0) / steps, (head - foot) / steps
    for i in range(first, steps):
        a, c = sorted((foot + run * i, foot + run * (i + 1)))
        top = y0 + dy * (i + 1)
        if axis == "x":
            _box(b, a, c, top, top + 3.0, at - t / 2, at + t / 2, colour)
            _box(b, a, c, top + 3.0, top + 3.2, at - t / 2, at + t / 2, cap, material="metal")
        else:
            _box(b, at - t / 2, at + t / 2, top, top + 3.0, a, c, colour)
            _box(b, at - t / 2, at + t / 2, top + 3.0, top + 3.2, a, c, cap, material="metal")


STORIES = [(GF, L1), (L1, L2), (L2, L3), (L3, L4)]


def _stairs(b: ArenaArea) -> None:
    # ---- the two great stairs: four flights each, one over the other
    for sx, well, tread, nose, panel in ((-1.0, WELL_W, ORANGE, WHITE, WHITE), (1.0, WELL_E, TEAL, WHITE, WHITE)):
        foot, head = 38.0 * sx, 58.0 * sx
        for y0, y1 in STORIES:
            _flight(b, "x", foot, head, well[2], well[3] - 0.4, y0, y1, tread, nose, base=BED if y0 == GF else None,
                    sink=(1.6 if y0 == L1 else SL) - 0.02)
            _banister(b, "x", well[3] - 0.2, foot, head, y0, y1, panel)
            stair(b, (sx * 35.0, y0, 22.6), (sx * 61.0, y1, 22.6))
        for y in (L1, L2, L3, L4):
            rail(b, "x", well[3] + 0.3, well[0], well[1], y, panel, cap=STEEL)
        # the lip: its rails all round, nothing over it but the sky
        lo, hi = sorted((sx * 38.0, sx * 37.4))
        rail(b, "z", _mid(lo, hi), well[2], well[3] + 0.6, L4, WHITE, cap=STEEL)
        rail(b, "x", ZH + 0.1, well[0], well[1], L4, WHITE, cap=STEEL)
    # ---- the secret stair, from the back of the fire to behind the
    # bedroom's portrait
    x0, x1, z0, z1 = SECRET
    slab(b, (x0, X0, z0, -26.8), L2, L2 - C0, WALNUT_DARK)
    _flight(b, "z", -26.8, -8.6, x0, x1, L2, L3, WALNUT, ORANGE, base=C0)
    slab(b, (x0, x1, -8.6, z1), L3, L3 - C0, WALNUT_DARK)
    slab(b, SECRET_OUT, L3, 1.2, WALNUT_DARK)
    # ---- the station: up from the palm terrace, up again to the balcony
    _flight(b, "x", -28.0, -12.0, FACE + 0.4, FACE + 6.8, L2, STATION, WHITE, ORANGE)
    _flight(b, "x", 12.0, 22.0, FACE + 0.4, FACE + 6.8, STATION, L3, WHITE, ORANGE)
    # ---- down the outside: the casino to the Doctor's balcony, the palm
    # terrace to the landing, the landing to the beach
    _flight(b, "x", -44.0, -24.0, 52.0, 58.4, L3, L4, WHITE, ORANGE)
    _flight(b, "x", 42.0, 22.0, 62.0, 68.0, L1, L2, WHITE, ORANGE)
    _flight(b, "x", -38.0, -18.0, 68.0, 75.0, GF, L1, "#d8c8b0", ORANGE, base=BED)
    slab(b, (-24.0, -16.0, 52.0, 58.4), L4, SL, WHITE)
    slab(b, (14.0, 22.0, 62.0, 68.0), L2, 1.2, WHITE)
    _box(b, -18.0, -10.0, BED, L1, 68.0, 75.0, "#d8c8b0")


# ============================================================ small fittings
def _glass_rail(b: ArenaArea, axis: str, at: float, lo: float, hi: float, y: float,
                gaps: Sequence[Tuple[float, float]] = (), cap: str = ORANGE, tall: float = 3.0) -> None:
    """The lair's rail: clear panels in steel posts under a bright cap, along
    ``axis`` at ``at`` from ``lo`` to ``hi``, with ``gaps`` left open."""
    cursor = lo
    for g0, g1 in list(sorted(gaps)) + [(hi, hi)]:
        a, c = cursor, min(g0, hi)
        cursor = max(cursor, g1)
        if c - a < 0.3:
            continue
        n = max(1, int(round((c - a) / 6.0)))
        if axis == "x":
            _box(b, a, c, y, y + tall, at - 0.15, at + 0.15, GLASS, material="glass", alpha=0.28)
            _box(b, a, c, y + tall, y + tall + 0.24, at - 0.2, at + 0.2, cap)
        else:
            _box(b, at - 0.15, at + 0.15, y, y + tall, a, c, GLASS, material="glass", alpha=0.28)
            _box(b, at - 0.2, at + 0.2, y + tall, y + tall + 0.24, a, c, cap)
        for k in range(n + 1):
            u = a + 0.14 + (c - a - 0.28) * k / n
            if axis == "x":
                _box(b, u - 0.14, u + 0.14, y, y + tall - 0.01, at - 0.19, at + 0.19, STEEL, material="metal")
            else:
                _box(b, at - 0.19, at + 0.19, y, y + tall - 0.01, u - 0.14, u + 0.14, STEEL, material="metal")


def _disc_rows(r: float) -> List[Tuple[float, float, float]]:
    """A disc of radius ``r`` as three pairs of rows of blocks: (half width,
    from, to), the way a round thing is built of bricks."""
    return [(r * 0.93, 0.0, r * 0.37), (r * 0.76, r * 0.37, r * 0.65), (r * 0.4, r * 0.65, r * 0.9)]


# ================================================================ the rocket
def _rocket(b: ArenaArea) -> None:
    """MORROW I, on its pad in the throat of the volcano: white, orange and
    check, the nose of it a cat (whose idea was that).  Its cabin is a room:
    the third floor's gantries run through it."""
    x, z = RX, RZ
    # the blast duct under the pad, down to the grotto's floor
    _box(b, x - 5.0, x + 5.0, BED, L1 - 1.6, z - 5.0, z + 5.0, STEEL_DARK)
    for y in (-15.6, -9.4, -3.4):
        _box(b, x - 5.3, x + 5.3, y, y + 1.4, z - 5.3, z + 5.3, ORANGE)
    for sx in (-1, 1):
        for sz in (-1, 1):
            _box(b, x + sx * 5.0 - 0.7, x + sx * 5.0 + 0.7, BED, L1 - 1.6, z + sz * 5.0 - 0.7, z + sz * 5.0 + 0.7, GUNMETAL)
    # the engine bells
    b.cone([x, 5.2, z], [8.0, 5.4, 8.0], GUNMETAL, material="metal")
    b.cyl([x, 2.56, z], [6.4, 0.12, 6.4], CORAL, material="neon")
    b.cyl([x, 1.2, z], [5.0, 2.4, 5.0], STEEL_DARK, material="metal")
    # the fins, stepped out along the diagonals onto the pad
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            for k, (d, y0, y1) in enumerate(((4.9, 7.5, 24.0), (6.3, 4.8, 19.0), (7.6, 2.2, 12.6), (8.6, 0.0, 7.6))):
                w = 0.75 if k < 3 else 0.9
                _box(b, x + sx * d - w, x + sx * d + w, y0, y1, z + sz * d - w, z + sz * d + w,
                     (ORANGE, ORANGE, WHITE, ORANGE)[k])
    # the hull below the cabin
    b.cyl([x, 9.4, z], [12.6, 3.2, 12.6], STEEL, material="metal")
    b.cyl([x, 19.6, z], [15.0, 17.2, 15.0], WHITE)
    for y, c in ((11.4, ORANGE), (26.6, ORANGE), (27.8, TEAL)):
        b.cyl([x, y, z], [15.24, 0.8, 15.24], c)
    b.cyl([x, 13.6, z], [15.16, 2.4, 15.16], WHITE, decal="lair_check")["dw"] = 1
    for k, ch in enumerate("MORROW"):
        for face, sz in ((0.0, 1.0), (math.pi, -1.0)):
            b.box([x, 25.0 - k * 1.75, z + sz * 7.48], [1.5, 1.7, 0.16], WHITE, r=[0.0, face, 0.0], collide=False,
                  decal=sign_decal(ch, WHITE, ORANGE, 0.78))
    # the cabin: a round room, its floor flush with the gantries
    for hw, a, c in _disc_rows(7.4):
        for lo, hi in ((z + a, z + c), (z - c, z - a)):
            _box(b, x - hw, x + hw, C2, L3, lo, hi, STEEL_DARK)
            _box(b, x - hw, x + hw, L3 + 10.6, L3 + 11.4, lo, hi, WHITE)
    b.cyl([x, C2 + 0.36, z], [14.9, 0.7, 14.9], STEEL, material="metal")
    for sx in (-1.0, 1.0):
        _side(b, sx, (6.7, 7.24, z - 0.9, z + 0.9), L3, L3 + 10.6, WHITE)
        _side(b, sx, (5.5, 6.7, z - 3.1, z + 3.1), L3, L3 + 10.6, WHITE)
        for sz in (-1.0, 1.0):
            z0, z1 = sorted((z + sz * 3.1, z + sz * 4.8))
            _side(b, sx, (3.4, 5.6, z0, z1), L3, L3 + 10.6, WHITE)
            z0, z1 = sorted((z + sz * 4.8, z + sz * 6.7))
            _side(b, sx, (2.9, 3.5, z0, z1), L3, L3 + 10.6, ORANGE)
    for sz in (-1.0, 1.0):
        z0, z1 = sorted((z + sz * 4.8, z + sz * 6.7))
        _box(b, x - 2.9, x + 2.9, L3 + 9.0, L3 + 10.6, z0, z1, ORANGE)
    for k in range(24):
        a = 2.0 * math.pi * k / 24.0
        if abs(math.sin(a)) < 0.42:
            continue
        c = WHITE if k % 3 else ORANGE
        b.box([x + math.sin(a) * 7.36, L3 + 5.3, z + math.cos(a) * 7.36], [1.98, 10.6, 0.24], c, r=[0.0, a, 0.0], collide=False)
    # the nose: a dome, and what somebody has made of it
    top = L3 + 11.4
    b.cyl([x, top + 1.0, z], [15.0, 2.0, 15.0], WHITE)
    b.cyl([x, top + 0.5, z], [15.2, 0.7, 15.2], TEAL)
    base = top + 2.0                                 # 42.4
    b.add("hemi", [x, base + 6.6, z], [15.0, 13.2, 15.0], WHITE, collide=False)
    for k, (w, d, h) in enumerate(((12.8, 5.4, 4.7), (5.4, 12.8, 4.8), (9.2, 9.2, 6.3), (10.6, 4.4, 8.2), (4.4, 10.6, 8.3), (6.0, 6.0, 10.6))):
        b.box([x, base + h / 2.0 + k * 0.03, z], [w, h, d], WHITE)       # (what a body meets, inside the dome)
    for sx in (-1.0, 1.0):
        b.cone([x + sx * 4.3, base + 12.2, z], [4.4, 5.6, 3.4], WHITE, collide=False)
        b.cone([x + sx * 4.3, base + 11.9, z + 0.7], [2.8, 4.0, 2.6], PINK, collide=False)
    return


def _lamps(b: ArenaArea) -> None:
    """The four lava lamps: sixty feet of glass each, from the pool to over
    the lip, and nobody has ever found the switch."""
    for x, z in LAMPS:
        b.cyl([x, (BED - 12.6) / 2.0, z], [7.0, -12.6 - BED, 7.0], STEEL, material="metal")
        b.cyl([x, -12.0, z], [6.2, 1.2, 6.2], ORANGE)
        b.cyl([x, (-11.4 + L4 + 4.0) / 2.0, z], [5.0, L4 + 15.4, 5.0], "#ffb468", material="glass", alpha=0.26)
        b.cyl([x, (-11.4 + L4 + 4.0) / 2.0, z], [3.6, L4 + 15.2, 3.6], "#ff9440", material="neon", alpha=0.3, collide=False)
        for y in (L1, L2, L3, L4):
            b.cyl([x, y - 0.4, z], [5.7, 1.5, 5.7], STEEL, material="metal")
        b.cyl([x, L4 + 4.7, z], [5.7, 1.4, 5.7], STEEL, material="metal")
        b.cone([x, L4 + 6.6, z], [5.2, 2.6, 5.2], STEEL, material="metal")
        b.sphere([x, L4 + 8.0, z], [1.1, 1.1, 1.1], CORAL, material="neon", collide=False)


LAMPS = [(-19.2, -23.2), (19.2, -23.2), (-19.2, 15.2), (19.2, 15.2)]


def _silo(b: ArenaArea) -> None:
    """The throat of the volcano: the rails round it on every floor, the
    gantries', the high rollers' balconies, the diving boards."""
    x0, x1, z0, z1 = HOLE
    bridge = (-3.5, 3.5)
    boards = {"x-": [(8.4, 11.6)], "x+": [(8.4, 11.6)]}
    for y, cap in ((L1, ORANGE), (L2, TEAL), (L3, CORAL), (L4, YELLOW)):
        ns = [bridge] if y in (L1, L3) else []
        south = [(-16.0, -6.0), (6.0, 16.0)] if y == L4 else ns
        we = [(RZ - 3.5, RZ + 3.5)] if y == L2 else []
        _glass_rail(b, "x", z0 - 0.2, x0 - 0.4, x1 + 0.4, y, ns, cap)
        _glass_rail(b, "x", z1 + 0.2, x0 - 0.4, x1 + 0.4, y, south, cap)
        for at, side in ((x0 - 0.2, "x-"), (x1 + 0.2, "x+")):
            _glass_rail(b, "z", at, z0, z1, y, we + (boards[side] if y == L1 else []), cap)
        # the edge of the floor, lit
        for q in ((x0 - 0.42, x1 + 0.42, z0 - 0.42, z0), (x0 - 0.42, x1 + 0.42, z1, z1 + 0.42)):
            _box(b, q[0], q[1], y - 0.62, y - 0.26, q[2] + (0.4 if q[2] < 0 else -0.06), q[3] + (0.06 if q[2] < 0 else -0.4), WARM,
                 material="neon", collide=False)
        for q in ((x0, x0 + 0.06), (x1 - 0.06, x1)):
            _box(b, q[0], q[1], y - 0.62, y - 0.26, z0 + 0.1, z1 - 0.1, WARM, material="neon", collide=False)
    # the bridges' and gantries' rails
    for y, spans in ((L1, ((z0, RZ - 11.0), (RZ + 11.0, z1))), (L3, ((z0, RZ - 7.4), (RZ + 7.4, z1)))):
        for lo, hi in spans:
            for x in (-3.3, 3.3):
                _glass_rail(b, "z", x, lo, hi, y, cap=ORANGE if y == L1 else CORAL)
    for lo, hi in ((x0, -13.0), (13.0, x1)):
        for z in (RZ - 3.3, RZ + 3.3):
            _glass_rail(b, "x", z, lo, hi, L2, cap=TEAL)
    # the service ring's outside
    for z in (RZ - 12.8, RZ + 12.8):
        _glass_rail(b, "x", z, -13.0, 13.0, L2, cap=TEAL)
    for x in (-12.8, 12.8):
        _glass_rail(b, "z", x, RZ - 12.6, RZ + 12.6, L2, [(RZ - 3.5, RZ + 3.5)], cap=TEAL)
    # and a bumper round the hull inside it
    for q in ((-7.7, 7.7, RZ - 8.0, RZ - 7.7), (-7.7, 7.7, RZ + 7.7, RZ + 8.0), (-8.0, -7.7, RZ - 8.0, RZ + 8.0),
              (7.7, 8.0, RZ - 8.0, RZ + 8.0)):
        _box(b, q[0], q[1], L2, L2 + 0.9, q[2], q[3], ORANGE)
    # the high rollers' balconies: a rail on the three sides over nothing
    for key in ("cas1", "cas2"):
        x = HATCHES[key][0]
        _glass_rail(b, "x", 8.2, x - 5.0, x + 5.0, L4, cap=YELLOW)
        for at in (x - 4.8, x + 4.8):
            _glass_rail(b, "z", at, 8.4, z1, L4, cap=YELLOW)
        for at in (x - 4.4, x + 4.4):
            for k in range(3):
                b.box([at, L4 - SL - 0.9 - k * 1.5, z1 - 1.2 - k * -0.0], [0.7, 1.5, 7.0 - k * 2.2], WHITE)
    # the diving boards on the first floor (staff only)
    for sx in (-1.0, 1.0):
        _side(b, sx, (16.4, 22.0, 8.8, 11.2), L1 - 0.4, L1, WHITE)
        _side(b, sx, (16.4, 17.4, 8.9, 11.1), L1, L1 + 0.05, CORAL, collide=False)


# ======================================================== floors and paint
def _lay(b: ArenaArea, area: Rect, y: float, colour: str, decal: str = "", size: float = 8.0,
         holes: Sequence[Rect] = ()) -> None:
    """A floor covering over ``area`` round ``holes``, its pattern printed
    in squares of about ``size``."""
    for x0, x1, z0, z1 in (carve(area, list(holes)) if holes else [area]):
        nx = max(1, int(math.ceil((x1 - x0) / size - 0.35))) if decal else 1
        nz = max(1, int(math.ceil((z1 - z0) / size - 0.35))) if decal else 1
        for i in range(nx):
            for j in range(nz):
                covering(b, (x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx,
                             z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz), y, colour, decal)


def _band(b: ArenaArea, axis: str, face: float, out: int, lo: float, hi: float, y0: float, y1: float, decal: str,
          skip: Sequence[Tuple[float, float]] = (), colour: str = WHITE) -> None:
    """A painted band along a wall (over the wall's own coat), broken at the
    doors ``skip`` gives."""
    cursor = lo
    for a, c in list(sorted(skip)) + [(hi, hi)]:
        if a - cursor > 0.4:
            u, w = _mid(cursor, a), a - cursor
            if axis == "z":
                part = b.box([face + out * 0.045, _mid(y0, y1), u], [0.09, y1 - y0, w], colour, collide=False, decal=decal)
            else:
                part = b.box([u, _mid(y0, y1), face + out * 0.045], [w, y1 - y0, 0.09], colour, collide=False, decal=decal)
            part["dw"] = 1
        cursor = max(cursor, c)


W_IN, E_IN = XW - H, XE + H             # the wings' faces of the ring's walls
RING = (XW + H, XE - H, ZN + H, ZS - H)
HALL_W, HALL_E = (X0, W_IN, ZH + H, Z1), (E_IN, X1, ZH + H, Z1)
SOUTH = (XW + H, XE - H, ZS + H, Z1)
NORTH = (XW + H, XE - H, Z0, ZN - H)
TANK = (X0, W_IN, Z0, ZN - H)
NE = (E_IN, X1, Z0, ZN - H)
LAB, LOCKERS = (X0, W_IN, ZN + H, -6.0 - H), (X0, W_IN, -6.0 + H, ZH - H)
CANTEEN = (E_IN, X1, ZN + H, ZH - H)
LOUNGE = (X0, W_IN, ZN + H, ZH - H)
PHASE2, BEDROOM = (X0, W_IN, ZN + H, -8.0 - H), (X0, W_IN, -8.0 + H, ZH - H)
LOFT = (XW + H, XE - H, -52.0, ZN - H)

# each room: name, faces, floor, ceiling, wall paint, floor (colour, print,
# size), ceiling paint
ROOMS: Dict[str, Tuple] = {
    "control": ("the control centre", NORTH, L1, C2, "#27405e", None, "#1d2f47"),
    "lab": ("the laser lab", LAB, L1, C1, "#d6f1ea", ("#e9f7f4", "lair_hex", 9.0), WHITE),
    "lockers": ("the lockers", LOCKERS, L1, C1, "#ffbe7a", ("#e6e2da", "lair_checkb", 10.0), WHITE),
    "canteen": ("the canteen", CANTEEN, L1, C1, "#ffd772", ("#f4e6cc", "lair_checko", 10.0), WHITE),
    "plant": ("the plant", NE, L1, C1, "#8f4a3e", ("#59616c", "lair_plate", 8.0), "#5b3a3c"),
    "reception": ("reception", SOUTH, L1, C1, WHITE, ("#f3ece0", "lair_terrazzo", 9.0), WHITE),
    "orange1": ("the orange stairs", HALL_W, L1, C1, "#ffe2bf", ("#f3ece0", "lair_terrazzo", 9.0), WHITE),
    "teal1": ("the teal stairs", HALL_E, L1, C1, "#cfeee9", ("#f3ece0", "lair_terrazzo", 9.0), WHITE),
    "lounge": ("the lounge", LOUNGE, L2, C2, "#b9763f", ("#fbf7ee", "lair_shag", 9.0), WHITE),
    "conference": ("the conference hall", CANTEEN, L2, C3, "#1d6f74", ("#39414f", "lair_grid", 9.0), "#e9e2d4"),
    "armoury": ("the armoury", NE, L2, C2, "#4a6391", ("#c9d2da", "lair_hex", 9.0), WHITE),
    "club": ("the Twist Club", SOUTH, L2, C2, "#a23b86", ("#3a2748", "lair_dots", 9.0), "#2f1f3c"),
    "orange2": ("the orange stairs", HALL_W, L2, C2, "#ffe2bf", ("#c98a54", "lair_parquet", 9.0), WHITE),
    "teal2": ("the teal stairs", HALL_E, L2, C2, "#cfeee9", ("#c98a54", "lair_parquet", 9.0), WHITE),
    "phase2": ("Phase Two", PHASE2, L3, C3, "#2f6fc4", ("#e6e2da", "lair_plan", 9.0), WHITE),
    "bedroom": ("the Doctor's bedroom", BEDROOM, L3, C3, "#8e2f4f", ("#fbf7ee", "lair_shag", 9.0), "#f7dccb"),
    "spa": ("the spa", TANK, L3, C3, "#bff0ea", ("#e8fbf8", "lair_aqua", 8.0), WHITE),
    "loft": ("the organ loft", LOFT, L3, C3, "#5a3a78", ("#e6e2da", "lair_checkb", 10.0), "#3b2752"),
    "cat": ("the cat's bedroom", NE, L3, C3, "#ffb7cb", ("#fff4f2", "lair_paws", 9.0), WHITE),
    "wonders": ("the stolen wonders", SOUTH, L3, C3, "#f4eee2", ("#c98a54", "lair_parquet", 9.0), WHITE),
    "orange3": ("the orange stairs", HALL_W, L3, C3, "#ffe2bf", ("#c98a54", "lair_parquet", 9.0), WHITE),
    "teal3": ("the teal stairs", HALL_E, L3, C3, "#cfeee9", ("#c98a54", "lair_parquet", 9.0), WHITE),
}


def _grown(area: Rect, by: float) -> Rect:
    return (area[0] - by, area[1] + by, area[2] - by, area[3] + by)


def _holes_in(level: float) -> List[Rect]:
    """What a floor covering on ``level`` leaves open: the stairs' wells,
    the trapdoors with their frames, the drop tubes, the pit and the pool."""
    out = [_grown(WELL_W, 0.4), _grown(WELL_E, 0.4)] + [_hatch(k, 3.5) for k, v in HATCHES.items() if v[2] == level]
    if level == L1:
        out += [_hatch(k, TUBE + 0.45) for k in TUBED]
    if level == L2:
        out.append(_grown(PIT, 0.02))
    if level == L3:
        out.append(_grown(SPA, 0.02))
    return out


def _paint(b: ArenaArea, w: Walls) -> None:
    for key, (_, inner, y0, y1, colour, floor, roof) in ROOMS.items():
        holes = w.holes_for(inner, y0, y1)
        if key in ("lab", "lockers"):          # (the pit hangs down over the wall between them)
            holes["z+" if key == "lab" else "z-"].append((PIT[0] - 0.4, PIT[1] + 0.4, PIT_Y - SL, y1 + 1.0))
        if key in ("lounge", "bedroom"):       # (the two ends of the secret stair)
            hole = SECRET_IN if key == "lounge" else SECRET_OUT
            holes["x-"].append((hole[2], hole[3], y0 - 1.0, y0 + 9.0))
        interior(b, inner, y0, y1, colour, holes)
        if floor:
            _lay(b, inner, y0, floor[0], floor[1], floor[2], _holes_in(y0))
        above = [_grown(WELL_W, 0.3), _grown(WELL_E, 0.3)] if key[:-1] in ("orange", "teal") else []
        if key == "conference":
            above = []
        if key in ("lab", "lockers"):
            above = [_grown(PIT, 0.4)] + [_hatch(k, 3.0) for k in ("lou1", "lou2")]
        if key == "canteen":
            above = [_hatch(k, 3.0) for k in ("con1", "con2", "con3")]
        for q in (carve(inner, above) if above else [inner]):
            ceiling(b, q, y1, roof)
    # the sills of the doors and arches: a strip of steel in each
    for wall in w.walls:
        for a, c, bottom, top, kind in wall["holes"]:
            if kind == "win" or bottom not in (L1, L2, L3) or c - a < 4.0:
                continue
            h = wall["t"] / 2.0
            box = (wall["at"] - h, wall["at"] + h, a, c) if wall["axis"] == "z" else (a, c, wall["at"] - h, wall["at"] + h)
            covering(b, box, bottom, STEEL_DARK)
    # the underside of the lounge's pit, in the lab and the lockers
    ceiling(b, (PIT[0] - 0.4, PIT[1] + 0.4, PIT[2] - 0.4, -6.0 - H), PIT_Y - SL, WHITE)
    ceiling(b, (PIT[0] - 0.4, PIT[1] + 0.4, -6.0 + H, PIT[3] + 0.4), PIT_Y - SL, WHITE)
    # ---- the ring, floor by floor, each its own colours
    for y, y1, tone, band, floor in ((L1, C1, "#fbe3c0", "lair_band1", "#8f99a4"), (L2, C2, "#dff3ee", "lair_band2", "#9aa6b0"),
                                     (L3, C3, "#ffe0d2", "lair_band3", "#a7a3a8")):
        holes = w.holes_for(RING, y, y1)
        interior(b, RING, y, y1, tone, holes)
        _lay(b, RING, y, floor, "lair_plate", 8.0, [_grown(HOLE, 0.42)])
        for q in carve(RING, [_grown(HOLE, 0.44)]):
            ceiling(b, q, y1, WHITE)
        for side, axis, face, out, lo, hi in (("x-", "z", RING[0] + 0.05, 1, RING[2] + 0.1, RING[3] - 0.1),
                                              ("x+", "z", RING[1] - 0.05, -1, RING[2] + 0.1, RING[3] - 0.1),
                                              ("z-", "x", RING[2] + 0.05, 1, RING[0] + 0.1, RING[1] - 0.1),
                                              ("z+", "x", RING[3] - 0.05, -1, RING[0] + 0.1, RING[1] - 0.1)):
            skip = [(h[0], h[1]) for h in holes[side] if h[2] < y + 6.0 and h[3] > y + 3.0]
            _band(b, axis, face, out, lo, hi, y + 3.0, y + 5.6, band, skip)
    # the pad, the bridges, the gantries, the service ring: chequer plate
    for q in PAD:
        _lay(b, q, L1, "#9aa6b0", "lair_plate", 8.0)
    for q in ((-3.1, 3.1, HOLE[2], RZ - 11.0), (-3.1, 3.1, RZ + 11.0, HOLE[3])):
        _lay(b, q, L1, "#9aa6b0", "lair_plate", 6.0)
    for q in ((-3.1, 3.1, HOLE[2], RZ - 7.4), (-3.1, 3.1, RZ + 7.4, HOLE[3])):
        _lay(b, q, L3, "#9aa6b0", "lair_plate", 6.0)
    for q in carve((-12.6, 12.6, RZ - 12.6, RZ + 12.6), [(-8.0, 8.0, RZ - 8.0, RZ + 8.0)]):
        _lay(b, q, L2, "#9aa6b0", "lair_plate", 7.0)
    for key, lo, hi in (("gan1", HOLE[0], -12.6), ("gan2", 12.6, HOLE[1])):
        for q in carve((lo, hi, RZ - 3.1, RZ + 3.1), [_hatch(key, 3.1)]):
            _lay(b, q, L2, "#9aa6b0")


# ============================================================ the trapdoors
def _traps(b: ArenaArea) -> None:
    """The fourteen trapdoors: each a square of floor that comes and goes,
    in a striped frame with a lamp at every corner, and the glass drop tubes
    the second floor's fall through on their way to the grotto."""
    for key, (x, z, y, group) in HATCHES.items():
        with b.detached() as parts:
            part = b.box([x, y + 0.04 - 0.3, z], [6.0, 0.6, 6.0], YELLOW, decal="lair_hatch")
            part["dw"] = 1
        b.dynamic(key, parts, on=True, group=group)
        slim = group == "gan"
        for x0, x1, z0, z1 in ((x - 3.5, x + 3.5, z - 3.5, z - 3.0), (x - 3.5, x + 3.5, z + 3.0, z + 3.5),
                               (x - 3.5, x - 3.0, z - 3.0, z + 3.0), (x + 3.0, x + 3.5, z - 3.0, z + 3.0)):
            if slim:
                z0, z1 = max(z0, z - 3.12), min(z1, z + 3.12)
                if z1 - z0 < 0.2:
                    continue
            _box(b, x0, x1, y, y + 0.06, z0, z1, BLACK, collide=False)
        for sx in (-1, 1):
            for sz in (-1, 1):
                at = [x + sx * 3.25, y + 0.1, z + sz * (2.8 if slim else 3.25)]
                b.box(at, [0.42, 0.14, 0.42], CORAL, material="neon", collide=False)
        b.mark("hatch", x, y, z, key=key, room=group)
        # its other end, in the roof of the grotto: a steel lip
        if y != L4 and group != "gan":
            r = TUBE if key in TUBED else 3.0
            for x0, x1, z0, z1 in ((x - r - 0.5, x + r + 0.5, z - r - 0.5, z - r), (x - r - 0.5, x + r + 0.5, z + r, z + r + 0.5),
                                   (x - r - 0.5, x - r, z - r, z + r), (x + r, x + r + 0.5, z - r, z + r)):
                _box(b, x0, x1, C0 - 1.6, C0, z0, z1, STEEL, material="metal")
            _box(b, x - r - 0.56, x + r + 0.56, C0 - 1.5, C0 - 1.0, z - r - 0.56, z - r - 0.5, CORAL, material="neon", collide=False)
            _box(b, x - r - 0.56, x + r + 0.56, C0 - 1.5, C0 - 1.0, z + r + 0.5, z + r + 0.56, CORAL, material="neon", collide=False)
    for key in TUBED:
        x, z = HATCHES[key][0], HATCHES[key][1]
        r, t = TUBE, 0.4
        for x0, x1, z0, z1 in ((x - r - t, x + r + t, z - r - t, z - r), (x - r - t, x + r + t, z + r, z + r + t),
                               (x - r - t, x - r, z - r, z + r), (x + r, x + r + t, z - r, z + r)):
            _box(b, x0, x1, L1, L1 + 0.9, z0, z1, STEEL, material="metal")
            _box(b, x0, x1, L1 + 0.9, C1 - 0.9, z0, z1, AQUA, material="glass", alpha=0.24)
            _box(b, x0, x1, C1 - 0.9, C1, z0, z1, STEEL, material="metal")
        for sx in (-1, 1):
            for sz in (-1, 1):
                b.box([x + sx * (r + 0.3), _mid(L1, C1), z + sz * (r + 0.3)], [0.44, C1 - L1 - 0.02, 0.44], STEEL, material="metal")
        for turn, dx, dz in ((0.0, 0.0, 1.0), (math.pi, 0.0, -1.0), (math.pi / 2, 1.0, 0.0), (-math.pi / 2, -1.0, 0.0)):
            b.box([x + dx * (r + t + 0.03), L1 + 9.4, z + dz * (r + t + 0.03)], [4.6, 1.5, 0.08], WHITE, r=[0.0, turn, 0.0],
                  collide=False, decal=sign_decal("MIND THE GUESTS", ORANGE, WHITE, 3.0))


# ============================================================== the grotto
BERTH = (0.0, -44.0)                    # the submarine
LANDS = 4.6                             # half of the water a trapdoor needs


def _grotto(b: ArenaArea, rng: random.Random) -> None:
    """Under it all: the pool the trapdoors empty into, the boardwalk round
    it, the submarine at its pier, the shore and the mouth of the cave."""
    # ---- the shore: dry rock and sand from the stairs to the beach, two
    # steps down into the water all along it, a channel up the middle
    sand, wet, wetter = "#f0d8a2", "#dcc08a", "#b6c9a0"
    for sx in (-1.0, 1.0):
        # in the cave, and out on the beach
        for area in ((15.0, 66.0, 30.0, FACE), (15.0, 52.0, FACE, 76.0)):
            _side(b, sx, area, BED, GF, sand)
        for area in ((24.5, 38.0, 17.0, 30.0),):
            _side(b, sx, area, BED, GF, ROCKS[3])
        # the steps: along the channel, along the pool, along the sea
        for k, (d0, d1, y, c) in enumerate(((0.0, 3.0, -16.4, wet), (3.0, 6.0, -17.9, wetter))):
            _side(b, sx, (15.0 - d1, 15.0 - d0, 30.0 - (24.0 - 30.0) * 0.0 - d1, 76.0 + d1), BED, y, c)
            _side(b, sx, (15.0 - d0, 24.5, 30.0 - d1, 30.0 - d0), BED, y, c)
            _side(b, sx, (38.0, 66.0, 30.0 - d1, 30.0 - d0), BED, y, c)
            _side(b, sx, (15.0 - d0, 52.0, 76.0 + d0, 76.0 + d1), BED, y, c)
    # ---- the boardwalk: a U round the pool from one stair to the other,
    # the submarine's pier across the top of it
    walks = [(-31.0, -24.5, -36.0, 17.0), (24.5, 31.0, -36.0, 17.0), (-24.5, 24.5, -36.5, -30.5)]
    for x0, x1, z0, z1 in walks:
        _box(b, x0, x1, GF - 0.6, GF, z0, z1, WALNUT)
        along = "z" if z1 - z0 > x1 - x0 else "x"
        lo, hi = (z0, z1) if along == "z" else (x0, x1)
        n = int((hi - lo) // 8.0)
        for k in range(n + 1):
            u = lo + 1.0 + (hi - lo - 2.0) * k / n
            for at in ((x0 + 0.6, x1 - 0.6) if along == "z" else (z0 + 0.6, z1 - 0.6)):
                px, pz = (at, u) if along == "z" else (u, at)
                b.cyl([px, (BED + GF - 0.6) / 2.0, pz], [0.9, GF - 0.6 - BED, 0.9], WALNUT_DARK)
                b.cyl([px, GF + 0.35, pz], [0.8, 0.7, 0.8], WALNUT_DARK)
        _lay(b, (x0, x1, z0, z1), GF, "#c08a58", "lair_deck", 6.5)
    # ---- the jury's raft: a red carpet, a table, three marks out of ten
    _box(b, -7.0, 7.0, GF - 0.8, GF - 0.2, 19.4, 25.4, WALNUT)
    _lay(b, (-6.7, 6.7, 19.7, 25.1), GF - 0.2, "#d8322e")
    for x in (-6.2, 6.2):
        for z in (20.2, 24.6):
            b.cyl([x, (BED + GF - 0.8) / 2.0, z], [1.0, GF - 0.8 - BED, 1.0], WALNUT_DARK)
    _box(b, -5.0, 5.0, GF - 0.2, GF + 2.6, 20.4, 21.6, WHITE)
    b.box([0.0, GF + 1.3, 20.36], [9.4, 1.7, 0.1], WHITE, r=[0.0, math.pi, 0.0], collide=False,
          decal=sign_decal("THE JURY", TEAL_DARK, YELLOW, 5.0))
    # ---- rock: pillars from the floor to the roof, boulders in the water,
    # crystals on both, stone teeth overhead -- never where a guest lands
    keep = [(v[0], v[1]) for v in HATCHES.values()]

    def clear(x: float, z: float, r: float) -> bool:
        if any(abs(x - hx) < LANDS + r and abs(z - hz) < LANDS + r for hx, hz in keep):
            return False
        if any(q[0] - r - 1.0 < x < q[1] + r + 1.0 and q[2] - r - 1.0 < z < q[3] + r + 1.0 for q in walks):
            return False
        return not (abs(x) < 24.0 + r and -52.0 - r < z < 30.0)

    for x, z, s in ((-47.0, -44.0, 7.0), (47.0, -46.0, 7.0), (-46.0, -4.0, 6.0), (45.0, -12.0, 5.4), (-26.0, -57.0, 5.0),
                    (27.0, -58.0, 5.4), (-54.0, 38.0, 6.4), (55.0, 38.0, 6.4), (-26.0, 60.0, 5.6), (27.0, 60.0, 5.6)):
        y = BED if z < 28.0 else GF
        _box(b, x - s / 2, x + s / 2, y, C0, z - s / 2, z + s / 2, rng.choice(ROCKS))
        for k in range(3):
            w = s + 2.6 - k * 0.8
            h = (1.6, 3.4, 5.4)[k]
            dx, dz = rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5)
            _box(b, x - w / 2 + dx, x + w / 2 + dx, y, y + h * 0.8 + k * 0.01, z - w / 2 + dz, z + w / 2 + dz, rng.choice(ROCKS))
            _box(b, x - w / 2 - dx, x + w / 2 - dx, C0 - (3.6 - k * 1.1) - 0.01 * k, C0, z - w / 2 - dz, z + w / 2 - dz, rng.choice(ROCKS))
        for k in range(3):
            a = rng.uniform(0.0, 6.28)
            cx, cz = x + math.sin(a) * (s / 2 + 1.3), z + math.cos(a) * (s / 2 + 1.3)
            c = rng.choice(["#6ff2ea", "#ff8fd0", "#9affc8", "#b8a0ff"])
            b.add("gem", [cx, y + 3.0 + k * 0.3, cz], [1.5, 3.4 + k * 0.6, 1.5], c, material="neon", collide=False)
    made = 0
    while made < 26:
        x, z = rng.uniform(X0 + 3.0, X1 - 3.0), rng.uniform(Z0 + 3.0, 26.0)
        r = rng.uniform(1.6, 3.4)
        if not clear(x, z, r):
            continue
        made += 1
        h = rng.uniform(1.0, 4.6)
        _box(b, x - r, x + r, BED, BED + h, z - r * 0.8, z + r * 0.8, rng.choice(ROCKS))
        if h > 2.6:
            _box(b, x - r * 0.6, x + r * 0.7, BED + h, BED + h + 0.9, z - r * 0.5, z + r * 0.5, "#4fae7a")
    for k in range(64):
        x, z = rng.uniform(X0 + 2.0, X1 - 2.0), rng.uniform(Z0 + 2.0, FACE)
        if HOLE[0] - 2.0 < x < HOLE[1] + 2.0 and HOLE[2] - 2.0 < z < HOLE[3] + 2.0:
            continue
        if any(abs(x - hx) < 5.4 and abs(z - hz) < 5.4 for hx, hz in keep):
            continue
        if any(q[0] - 2.0 < x < q[1] + 2.0 and q[2] - 2.0 < z < q[3] + 2.0 for q in (WELL_W, WELL_E)):
            continue
        if 14.0 < z < 32.0 and 24.0 < abs(x) < 62.0:
            continue
        w, h = rng.uniform(1.6, 3.6), rng.uniform(1.8, 4.6)
        _box(b, x - w / 2, x + w / 2, C0 - h * 0.5, C0, z - w / 2, z + w / 2, rng.choice(ROCKS))
        _box(b, x - w * 0.28, x + w * 0.28, C0 - h, C0 - h * 0.5, z - w * 0.28, z + w * 0.28, rng.choice(ROCKS))
    # the cave's walls, broken up: ledges at their foot, buttresses
    for sx in (-1.0, 1.0):
        z = Z0
        while z < 26.0:
            w, d = rng.uniform(6.0, 11.0), rng.uniform(0.8, 3.0)
            if all(abs(sx * (66.0 - d / 2) - hx) > LANDS + d / 2 or abs(z + w / 2 - hz) > LANDS + w / 2 for hx, hz in keep):
                _side(b, sx, (66.0 - d, 66.0, z, z + w), BED, C0 - rng.uniform(0.3, 6.0), rng.choice(ROCKS))
            z += w + rng.uniform(0.0, 4.0)
    x = X0 + 3.0
    while x < X1 - 6.0:
        w, d = rng.uniform(6.0, 11.0), rng.uniform(0.6, 2.4)
        _box(b, x, min(x + w, X1 - 3.0), BED, C0 - rng.uniform(0.3, 6.0), Z0, Z0 + d, rng.choice(ROCKS))
        x += w + rng.uniform(0.0, 4.0)
    # ---- the mouth of the cave: a fringe of rock under the landing's edge
    x = -52.0
    while x < 52.0:
        w = rng.uniform(4.0, 8.0)
        x1 = min(52.0, x + w)
        h = 1.4 + 4.2 * abs(_mid(x, x1)) / 52.0 + rng.uniform(-0.6, 0.9)
        _box(b, x, x1, L1 - 1.6 - h, L1 - 1.6, 65.4 + rng.uniform(-0.8, 0.8), 67.8, rng.choice(ROCKS))
        x = x1


# ==================================================== the furniture of 1966
# (parts in a local frame, stood by catalogue.stamp: front to +z)
def _tulip_table(d: float, h: float = 3.0, top: str = WHITE) -> List[dict]:
    return [C(0.0, 0.0, 0.0, d * 0.5, 0.25, d * 0.5, WHITE), C(0.0, 0.25, 0.0, 0.6, h - 0.5, 0.6, WHITE),
            C(0.0, h - 0.25, 0.0, d, 0.25, d, top)]


def _tulip_chair(c: str = ORANGE) -> List[dict]:
    return [C(0.0, 0.0, 0.0, 1.6, 0.2, 1.6, WHITE), C(0.0, 0.2, 0.0, 0.45, 1.1, 0.45, WHITE),
            R(0.0, 1.3, 0.0, 2.0, 0.6, 2.0, WHITE), R(0.0, 1.62, 0.1, 1.7, 0.36, 1.6, c, ghost=True),
            R(0.0, 1.6, -0.85, 2.0, 2.3, 0.42, WHITE), R(0.0, 2.1, -0.6, 1.5, 1.5, 0.2, c, ghost=True)]


def _egg_chair(shell: str = WHITE, seat: str = ORANGE) -> List[dict]:
    return [C(0.0, 0.0, 0.0, 2.4, 0.2, 2.4, STEEL, m="metal"), C(0.0, 0.2, 0.0, 0.5, 1.0, 0.5, STEEL, m="metal"),
            M("egg", 0.0, 0.9, -0.2, 4.0, 5.2, 3.4, shell), R(0.0, 1.5, 0.75, 2.7, 1.0, 2.0, seat),
            R(0.0, 2.3, 0.55, 2.6, 2.7, 1.3, seat)]


def _high_chair(c: str = ORANGE, tall: float = 5.4) -> List[dict]:
    """A chair for the conference table: high in the back, on one steel leg."""
    return [C(0.0, 0.0, 0.0, 1.9, 0.18, 1.9, STEEL, m="metal"), C(0.0, 0.18, 0.0, 0.4, 1.2, 0.4, STEEL, m="metal"),
            R(0.0, 1.35, 0.0, 2.3, 0.55, 2.2, c), R(0.0, 1.8, -0.95, 2.3, tall - 1.8, 0.5, c),
            B(-1.2, 1.9, 0.0, 0.25, 0.9, 1.7, STEEL, m="metal"), B(1.2, 1.9, 0.0, 0.25, 0.9, 1.7, STEEL, m="metal")]


def _low_sofa(w: float, c: str = WHITE, back: bool = True) -> List[dict]:
    out = [B(0.0, 0.0, 0.0, w - 0.6, 0.35, 2.2, STEEL, m="metal"), R(0.0, 0.35, 0.0, w, 1.1, 3.0, c)]
    if back:
        out.append(R(0.0, 1.3, -1.2, w, 1.5, 0.7, c))
    n = max(1, int(w // 3.0))
    for k in range(1, n):
        out.append(B(-w / 2 + w * k / n, 1.42, 0.3, 0.08, 0.05, 2.2, "#d8d0c4", ghost=True))
    return out


def _lounger(c: str = WHITE) -> List[dict]:
    return [R(0.0, 0.8, 0.7, 2.4, 0.4, 4.6, c), R(0.0, 1.1, -1.7, 2.4, 1.9, 0.5, c),
            B(-1.0, 0.0, 0.4, 0.2, 0.8, 4.4, STEEL, m="metal"), B(1.0, 0.0, 0.4, 0.2, 0.8, 4.4, STEEL, m="metal")]


def _parasol(decal: str = "lair_brolly1", h: float = 9.0, d: float = 8.0) -> List[dict]:
    return [C(0.0, 0.0, 0.0, 1.6, 0.4, 1.6, STEEL, m="metal"), C(0.0, 0.4, 0.0, 0.3, h - 0.6, 0.3, STEEL, m="metal"),
            K(0.0, h - 1.6, 0.0, d, 2.2, d, WHITE, dec=decal, wrap=True, ghost=True)]


def _stool(c: str = ORANGE, h: float = 2.6) -> List[dict]:
    return [C(0.0, 0.0, 0.0, 1.3, 0.15, 1.3, STEEL, m="metal"), C(0.0, 0.15, 0.0, 0.3, h - 0.55, 0.3, STEEL, m="metal"),
            C(0.0, h - 0.4, 0.0, 1.7, 0.4, 1.7, c)]


def _console(w: float, body: str = WHITE, screens: int = 2, accent: str = ORANGE) -> List[dict]:
    """A bank of dials to sit at: whoever minds it is on the -z side."""
    out = [B(0.0, 0.0, 0.0, w, 2.6, 2.0, body), B(0.0, 0.3, 1.02, w - 0.4, 1.9, 0.06, accent, ghost=True),
           B(0.0, 2.6, -0.25, w - 0.2, 0.1, 1.4, BLACK, dec="lair_buttons", wrap=True)]
    for k in range(screens):
        u = (k + 0.5) * w / screens - w / 2.0
        out += [R(u, 2.6, 0.72, 2.0, 1.7, 0.5, body), B(u, 2.85, 0.45, 1.6, 1.2, 0.06, "#143038", dec="lair_scope%d" % (1 + k % 2), turn=2, ghost=True)]
    return out


def _tape_bank(n: int, c: str = "#dfe6ea") -> List[dict]:
    """``n`` cabinets of computer, reels and lights, backs to -z."""
    out = []
    for k in range(n):
        u = (k - (n - 1) / 2.0) * 3.2
        out += [B(u, 0.0, 0.0, 3.1, 8.4, 2.2, c), B(u, 0.8, 1.12, 2.8, 7.2, 0.06, BLACK, dec="lair_tape", ghost=True)]
    return out


def _case(w: float = 4.0, d: float = 3.0, h: float = 3.0, glass: float = 3.2, base: str = WHITE) -> List[dict]:
    """A plinth with a glass box on it: what is inside stands at ``h``."""
    return [B(0.0, 0.0, 0.0, w, h - 0.2, d, base), B(0.0, h - 0.2, 0.0, w + 0.2, 0.2, d + 0.2, STEEL, m="metal"),
            B(0.0, h, 0.0, w - 0.3, glass, d - 0.3, "#cdf2f4", m="glass", a=0.16)]


def _leafy(b: ArenaArea, x: float, z: float, y: float, s: float = 1.0, n: int = 6, c: str = LEAF, seed: float = 0.0) -> None:
    """A rubber plant's worth of big leaves, leaning out of whatever they
    grow in at ``y``."""
    for k in range(n):
        a = seed + k * 2.4
        lean = 0.35 + 0.3 * ((k * 7) % 3)
        h = s * (2.6 + 0.5 * ((k * 5) % 3))
        px, pz = x + math.sin(a) * math.sin(lean) * h * 0.5, z + math.cos(a) * math.sin(lean) * h * 0.5
        b.add("leaf", [px, y + math.cos(lean) * h * 0.5, pz], [1.7 * s, h, 0.5 * s], c if k % 2 else LEAF_DARK,
              r=[lean, a, 0.0], collide=False)


def _planter(b: ArenaArea, x: float, z: float, y: float, w: float = 3.0, d: float = 3.0, h: float = 1.8,
             c: str = WHITE, s: float = 1.2, n: int = 6) -> None:
    """A white tub of something tropical."""
    b.box([x, y + h / 2.0, z], [w, h, d], c)
    b.box([x, y + h + 0.03, z], [w - 0.4, 0.06, d - 0.4], "#5a3a2a", collide=False)
    if max(w, d) > 4.5:
        for k in range(int(max(w, d) // 2.6)):
            u = -max(w, d) / 2.0 + 1.3 + k * 2.6
            _leafy(b, x + (u if w > d else 0.0), z + (u if d >= w else 0.0), y + h, s, n, seed=k * 1.1 + x)
    else:
        _leafy(b, x, z, y + h, s, n, seed=x + z)


def _palm(b: ArenaArea, x: float, z: float, y: float, h: float = 14.0, lean: float = 0.0, seed: int = 0) -> None:
    """A palm: a ringed trunk leaning a little (static, solid), its crown a
    rig that moves in the wind."""
    n = max(4, int(h // 2.2))
    for k in range(n):
        u = (k + 0.5) / n
        w = 1.5 - 0.6 * u
        dx = math.sin(lean) * h * 0.22 * u * u
        dz = math.cos(lean) * h * 0.22 * u * u
        b.cyl([x + dx, y + h * u, z + dz], [w, h / n + 0.1, w], "#b98a5c" if k % 2 else "#a4764a")
    dx, dz = math.sin(lean) * h * 0.22, math.cos(lean) * h * 0.22
    rig(b, "lair_palm", x + dx, y + h, z + dz, seed=seed or int(abs(x * 7 + z * 3)), s=round(0.85 + h * 0.022, 2))


def _disc_light(b: ArenaArea, x: float, roof: float, z: float, d: float = 3.0, glow: str = WARM) -> None:
    """A round light flush with a ceiling whose underside is ``roof``."""
    b.cyl([x, roof - 0.17, z], [d + 0.6, 0.3, d + 0.6], STEEL, material="metal", collide=False)
    b.cyl([x, roof - 0.4, z], [d, 0.2, d], glow, material="neon", collide=False)


def _globe(b: ArenaArea, x: float, roof: float, z: float, drop: float = 3.0, d: float = 1.8, glow: str = WARM) -> None:
    """A globe lamp on a rod."""
    b.cyl([x, roof - drop / 2.0, z], [0.16, drop, 0.16], STEEL, material="metal", collide=False)
    b.cyl([x, roof - 0.1, z], [1.0, 0.2, 1.0], STEEL, material="metal", collide=False)
    b.sphere([x, roof - drop - d * 0.42, z], [d, d, d], glow, material="neon", collide=False)


def _arc_lamp(b: ArenaArea, x: float, z: float, y: float, dx: float, dz: float, h: float = 9.0) -> None:
    """The arc lamp of every flat in 1966: a marble foot, a bow of steel, a
    shade hanging over somebody's chair ``(dx, dz)`` away."""
    b.box([x, y + 0.4, z], [1.8, 0.8, 1.8], "#e9e2d8")
    pts = [(0.0, 0.8), (0.02, h * 0.62), (0.2, h * 0.9), (0.55, h), (0.88, h * 0.92), (1.0, h * 0.8)]
    for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
        ax, ay, az = x + dx * u0, y + v0, z + dz * u0
        cx, cy, cz = x + dx * u1, y + v1, z + dz * u1
        run = math.hypot(cx - ax, cz - az)
        size = math.hypot(run, cy - ay)
        b.cyl([_mid(ax, cx), _mid(ay, cy), _mid(az, cz)], [0.18, size + 0.1, 0.18], STEEL,
              r=[math.atan2(run, cy - ay), math.atan2(dx, dz), 0.0], material="metal", collide=False)
    b.add("hemi", [x + dx, y + h * 0.8 - 0.35, z + dz], [2.6, 1.3, 2.6], STEEL, material="metal", collide=False)
    b.cyl([x + dx, y + h * 0.8 - 1.02, z + dz], [2.0, 0.12, 2.0], WARM, material="neon", alpha=0.95, collide=False)


def _pic(b: ArenaArea, face: str, at: float, u: float, y: float, w: float, h: float, decal: str,
         frame: str = STEEL) -> None:
    """A picture (or a sign) on a wall: ``face`` "x-" is the wall at x =
    ``at`` that looks +x, and so on."""
    out = {"x-": (1.0, 0.0), "x+": (-1.0, 0.0), "z-": (0.0, 1.0), "z+": (0.0, -1.0)}[face]
    turn = {"z-": 0.0, "z+": math.pi, "x-": math.pi / 2.0, "x+": -math.pi / 2.0}[face]
    for d, size, c, dec in ((0.065, (w + 0.4, h + 0.4, 0.05), frame, ""), (0.08, (w, h, 0.06), WHITE, decal)):
        at3 = [at + out[0] * d, y, u] if face[0] == "x" else [u, y, at + out[1] * d]
        b.box(at3, list(size), c, collide=False, decal=dec, r=[0.0, turn, 0.0])


def _sign(b: ArenaArea, face: str, at: float, u: float, y: float, w: float, h: float, text: str,
          ground: str = WHITE, ink: str = TEAL_DARK, frame: str = STEEL) -> None:
    _pic(b, face, at, u, y, w, h, sign_decal(text, ground, ink, w / h), frame)


def _banner(b: ArenaArea, face: str, at: float, u: float, y: float, h: float, text: str, ground: str = WHITE,
            ink: str = TEAL_DARK) -> None:
    """A line on a wall in letters about ``h`` high, on one board (over two
    lines, if it is long).  Every different sign costs a cell of the
    client's atlas, so there are no more of them than earn it."""
    words, lines = text.split(" "), 1 if len(text) <= 14 else 2
    longest = len(text)
    if lines == 2:
        longest = min(max(len(" ".join(words[:k])), len(" ".join(words[k:]))) for k in range(1, len(words)))
    wide, tall = (longest + 1.6) * h * 0.72, h * (1.25 if lines == 1 else 2.2)
    _pic(b, face, at, u, y, wide, tall, sign_decal(text, ground, ink, wide / tall), frame=ground)


def _hung_sign(b: ArenaArea, axis: str, x: float, roof: float, z: float, w: float, h: float, drop: float, text: str,
               ground: str = ORANGE, ink: str = WHITE) -> None:
    """A sign hung from a ceiling, read from both sides; ``axis`` is the way
    it runs."""
    turn = 0.0 if axis == "x" else math.pi / 2.0
    y = roof - drop - h / 2.0
    b.box([x, y, z], [w, h, 0.3], ground, r=[0.0, turn, 0.0], collide=False)
    for s in (-1.0, 1.0):
        d = 0.17 * s
        b.box([x + (d if axis == "z" else 0.0), y, z + (d if axis == "x" else 0.0)], [w - 0.3, h - 0.3, 0.06], ground,
              r=[0.0, turn + (0.0 if s > 0 else math.pi), 0.0], collide=False, decal=sign_decal(text, ground, ink, w / h))
        u = s * (w / 2.0 - 0.6)
        b.cyl([x + (u if axis == "x" else 0.0), roof - drop / 2.0, z + (u if axis == "z" else 0.0)], [0.12, drop, 0.12], STEEL,
              material="metal", collide=False)


def _supergraphic(b: ArenaArea, face: str, at: float, u: float, y: float, n: int, size: float = 11.0) -> None:
    """The floor's number, as big as the wall takes."""
    _pic(b, face, at, u, y, size, size, "lair_num%d" % n, frame=WHITE)


# ======================================================= the control centre
TIER_A, TIER_B = L2 / 3.0, L2 * 2.0 / 3.0
LANES = ((-22.0, -15.0), (15.0, 22.0))


def _control(b: ArenaArea) -> None:
    """Rows of consoles stepping down from the ring to the biggest screen in
    the hemisphere, the way through to the launch pad under the back rows."""
    deep, face = "#31527c", "#24405f"
    x0, x1 = NORTH[0], NORTH[1]
    sides = [(x0, -22.0), (-15.0, -4.9), (4.9, 15.0), (22.0, x1)]
    for a, c in sides:
        _box(b, a, c, L1, TIER_A, -55.0, -48.0, deep)
        _lay(b, (a, c, -55.0, -48.0), TIER_A, "#31405a", "lair_grid", 8.0)
        _box(b, a, c, L1, TIER_B, -48.0, -41.0, deep)
    _box(b, -4.9, 4.9, TIER_B - 0.6, TIER_B, -48.0, -41.0, deep)
    for a, c in ((x0, -22.0), (-15.0, 15.0), (22.0, x1)):
        _lay(b, (a, c, -48.0, -41.0), TIER_B, "#31405a", "lair_grid", 8.0)
    for a, c in ((x0, -4.9), (4.9, x1)):
        _box(b, a, c, L1, L2, -41.0, ZN - H, deep)
    _box(b, -4.9, 4.9, L1 + 9.0, L2, -41.0, ZN - H, deep)
    _lay(b, (x0, x1, -41.0, ZN - H), L2, "#31405a", "lair_grid", 8.0)
    _lay(b, (x0, x1, Z0, -55.0), L1, "#31405a", "lair_grid", 9.0, _holes_in(L1))
    _lay(b, (-4.9, 4.9, -55.0, ZN - H), L1, "#59616c", "lair_plate", 7.0)
    # the aisles: twelve steps, level with each row as they pass it
    for a, c in LANES:
        _flight(b, "z", -62.0, -41.0, a, c, L1, L2, ORANGE, WHITE, base=L1)
    # light strips along the front of each row, and in the tunnel
    for a, c in sides:
        for y, z in ((TIER_A, -55.0), (TIER_B, -48.0)):
            _box(b, a + 0.3, c - 0.3, y - 0.9, y - 0.5, z - 0.05, z, AQUA, material="neon", collide=False)
    for sx in (-1.0, 1.0):
        for z in (-46.0, -39.0):
            _side(b, sx, (4.85, 4.9, z - 1.6, z + 1.6), 6.2, 6.8, ORANGE, material="neon", collide=False)
    # ---- the screen, its frame, the countdown beside it
    _box(b, -21.6, 21.6, 3.0, 26.4, Z0 + 0.05, Z0 + 0.9, GUNMETAL)
    _box(b, -20.6, 20.6, 4.0, 25.4, Z0 + 0.9, Z0 + 1.0, "#0e1c26", collide=False)
    for a, c, y0, y1 in ((-21.6, 21.6, 25.4, 26.4), (-21.6, 21.6, 3.0, 4.0), (-21.6, -20.6, 4.0, 25.4), (20.6, 21.6, 4.0, 25.4)):
        _box(b, a, c, y0, y1, Z0 + 0.9, Z0 + 1.4, STEEL, material="metal")
    for a, c, text in ((-29.2, -22.4, "WORLD DOMINATION TIME"), (22.4, 29.2, "LAUNCH IN")):
        _box(b, a, c, 14.0, 23.0, Z0 + 0.05, Z0 + 0.8, GUNMETAL)
        _box(b, a + 0.5, c - 0.5, 14.5, 20.0, Z0 + 0.8, Z0 + 0.88, "#160a0c", collide=False)
        b.box([_mid(a, c), 21.5, Z0 + 0.86], [c - a - 0.8, 2.2, 0.1], GUNMETAL, collide=False,
              decal=sign_decal(text, GUNMETAL, YELLOW, 2.8))
    rig(b, "lair_screen", 0.0, 14.7, Z0 + 1.1, w=40.0, h=20.4)
    rig(b, "lair_countdown", 25.8, 17.2, Z0 + 1.0)
    rig(b, "lair_worldtime", -25.8, 17.2, Z0 + 1.0)
    _banner(b, "z-", Z0, 0.0, 1.7, 1.5, "STAND ON THE MARK. THE DOCTOR WILL SEE YOU NOW.", TEAL_DARK, WHITE)
    b.box([0.0, 0.06, -60.0], [9.0, 0.04, 9.0], WHITE, collide=False, decal="lair_crest")["dw"] = 1
    # ---- the consoles, a chair at each, and who sits in them
    crew = []
    for x in (-8.6, 8.6):
        stamp(b, _console(6.4, WHITE, 2, ORANGE), x, -53.4, TIER_A, 2)
        for dx in (-1.6, 1.6):
            stamp(b, _tulip_chair(ORANGE), x + dx, -50.7, TIER_A, 2)
            crew.append((x + dx, TIER_A, -50.7))
    for x in (-7.6, 0.0, 7.6):
        stamp(b, _console(7.0, WHITE, 2, TEAL), x, -46.4, TIER_B, 2)
        for dx in (-1.7, 1.7):
            if abs(x + dx) < 11.0:
                stamp(b, _tulip_chair(TEAL), x + dx, -43.7, TIER_B, 2)
                crew.append((x + dx, TIER_B, -43.7))
    for k, (x, y, z) in enumerate(crew):
        if k % 5 != 3:
            rig(b, "lair_crew", x, y, z, math.pi, seed=k, seat=1.6, top=2.7, act=("type", "type", "phone", "write", "type")[k % 5])
    for sx in (-1.0, 1.0):
        for y, z in ((TIER_A, -49.4), (TIER_B, -42.4)):
            stamp(b, _tape_bank(2), sx * 26.0, z, y, 2)
    # the master console, at the back where it can see everybody
    stamp(b, _console(8.0, WHITE, 3, CORAL), 0.0, -39.6, L2, 2)
    stamp(b, _console(5.0, WHITE, 1, YELLOW), -7.6, -39.2, L2, 2)
    stamp(b, _console(5.0, WHITE, 1, YELLOW), 7.6, -39.2, L2, 2)
    b.box([-7.6, L2 + 4.9, -39.2], [4.4, 1.0, 0.2], YELLOW, r=[0.0, 0.0, 0.0], decal=sign_decal("TRAPDOORS", YELLOW, BLACK, 4.4))
    b.box([7.6, L2 + 4.9, -39.2], [4.4, 1.0, 0.2], WHITE, r=[0.0, 0.0, 0.0], decal=sign_decal("LIGHTS", WHITE, "#d8322e", 4.4))
    b.cyl([7.6, L2 + 2.85, -39.6], [1.5, 0.3, 1.5], YELLOW)
    b.cyl([7.6, L2 + 3.15, -39.6], [1.0, 0.4, 1.0], "#e8261e")
    for x, w in ((-12.6, 4.6), (12.6, 4.6), (-26.0, 7.0), (26.0, 7.0)):
        _glass_rail(b, "x", -40.8, x - w / 2, x + w / 2, L2, cap=TEAL)
    for x in (-27.0, 27.0):
        _glass_rail(b, "x", -47.8, x - 2.4, x + 2.4, TIER_B, cap=TEAL)
        _glass_rail(b, "x", -54.8, x - 2.4, x + 2.4, TIER_A, cap=TEAL)
    b.mark("console", -7.6, L2, -37.4, room="ctl")
    b.mark("lights", 7.6, L2, -37.4)
    # overhead: the lights of a room that never sees the sun
    for x in (-18.0, 0.0, 18.0):
        for z in (-60.0, -46.0):
            _disc_light(b, x, C2, z, 4.0, "#bfeaff")


# ============================================================ the shark walk
TANK_TOP = 26.4


def _tank(b: ArenaArea, rng: random.Random) -> None:
    """A glass passage across the bottom of the aquarium: from the laser lab
    round a corner to the control centre, with the shark over it."""
    x0, x1, z0, z1 = TANK
    deep = "#0f7f9e"
    interior(b, TANK, L1, TANK_TOP, deep, {"x-": [], "z-": [], "z+": [(-51.8, -44.2, -1.0, 10.0), (-64.0, -53.0, 1.6, 11.6),
             (-43.0, -32.0, 1.6, 11.6), (-63.0, -33.0, L2 + 1.6, L2 + 12.6)], "x+": [(-61.8, -54.2, -1.0, 10.0), (-52.0, -38.0, 2.0, 26.0)]})
    passage = [(-51.6, -44.4, -61.6, z1), (-44.4, x1, -61.6, -54.4)]
    _lay(b, (x0, x1, z0, z1), L1, SAND, "lair_sand", 9.0, [(-51.9, -44.1, -61.9, z1), (-44.2, x1, -61.9, -54.1)])
    for q in passage:
        _lay(b, q, L1, "#59616c", "lair_plate", 7.2)
    tint = "#58d4e6"
    top = 9.6
    # the glass: walls in panes between steel ribs, a glass roof
    runs = [("z", -51.8, -61.6, z1), ("z", -44.2, -54.4, z1), ("x", -61.8, -52.0, x1), ("x", -54.2, -44.4 + 0.4, x1)]
    for axis, at, lo, hi in runs:
        if axis == "z":
            _box(b, at - 0.2, at + 0.2, L1 + 0.6, top, lo, hi, tint, material="glass", alpha=0.2)
            _box(b, at - 0.3, at + 0.3, L1, L1 + 0.6, lo, hi, STEEL, material="metal")
        else:
            _box(b, lo, hi, L1 + 0.6, top, at - 0.2, at + 0.2, tint, material="glass", alpha=0.2)
            _box(b, lo, hi, L1, L1 + 0.6, at - 0.3, at + 0.3, STEEL, material="metal")
        inside = 1 if at in (-51.8, -61.8) else -1
        # a strip of blue light along the foot of it
        if axis == "z":
            _box(b, at + inside * 0.3, at + inside * 0.36, L1 + 0.12, L1 + 0.42, lo + 0.4, hi - 0.4, AQUA, material="neon", collide=False)
        else:
            _box(b, lo + 0.4, hi - 0.4, L1 + 0.12, L1 + 0.42, at + inside * 0.3, at + inside * 0.36, AQUA, material="neon", collide=False)
    _box(b, -52.0, -44.0, top, top + 0.4, -62.0, z1, tint, material="glass", alpha=0.18)
    _box(b, -44.0, x1, top, top + 0.4, -62.0, -54.0, tint, material="glass", alpha=0.18)
    for z in (-36.4, -41.6, -46.8, -52.0):
        for x in (-51.8, -44.2):
            _box(b, x - 0.28, x + 0.28, L1 + 0.6, top - 0.02, z - 0.28, z + 0.28, WHITE)
        _box(b, -52.1, -43.9, top - 0.02, top + 0.5, z - 0.28, z + 0.28, WHITE)
    for x in (-42.0, -36.6, -31.4):
        for z in (-61.8, -54.2):
            _box(b, x - 0.28, x + 0.28, L1 + 0.6, top - 0.02, z - 0.28, z + 0.28, WHITE)
        _box(b, x - 0.28, x + 0.28, top - 0.02, top + 0.5, -62.1, -53.9, WHITE)
    # ---- the windows into it: the lab's, the lounge's, the control centre's
    def pane(axis: str, at: float, lo: float, hi: float, y0: float, y1: float, bars: int, rows: int = 1) -> None:
        if axis == "x":
            _box(b, lo, hi, y0, y1, at - 0.15, at + 0.15, tint, material="glass", alpha=0.2)
        else:
            _box(b, at - 0.15, at + 0.15, y0, y1, lo, hi, tint, material="glass", alpha=0.2)
        for k in range(bars + 1):
            u = lo + (hi - lo) * k / bars
            u = min(hi - 0.25, max(lo + 0.25, u))
            if axis == "x":
                _box(b, u - 0.25, u + 0.25, y0, y1, at - 0.46, at + 0.46, STEEL, material="metal")
            else:
                _box(b, at - 0.46, at + 0.46, y0, y1, u - 0.25, u + 0.25, STEEL, material="metal")
        for k in range(rows + 1):
            y = y0 + (y1 - y0) * k / rows
            y = min(y1 - 0.25, max(y0 + 0.25, y))
            if axis == "x":
                _box(b, lo, hi, y - 0.25, y + 0.25, at - 0.44, at + 0.44, STEEL, material="metal")
            else:
                _box(b, at - 0.44, at + 0.44, y - 0.25, y + 0.25, lo, hi, STEEL, material="metal")
    pane("x", ZN, -64.0, -53.0, 1.6, 11.6, 2)
    pane("x", ZN, -43.0, -32.0, 1.6, 11.6, 2)
    pane("x", ZN, -63.0, -33.0, L2 + 1.6, L2 + 12.6, 4)
    pane("z", XW, -52.0, -38.0, 2.0, 26.0, 2, 3)
    # ---- the sea bed: rocks, coral in every colour, a chest, and somebody's
    # car (it was sold to them as amphibious)
    for x, z, r, h in ((-62.0, -64.0, 3.0, 5.0), (-58.0, -65.5, 2.4, 3.0), (-63.0, -40.0, 2.6, 6.4), (-60.0, -37.0, 2.0, 2.6),
                       (-33.0, -66.0, 2.2, 3.6), (-40.0, -65.6, 2.0, 2.2), (-33.0, -36.6, 1.8, 3.0), (-57.0, -52.0, 2.4, 2.2)):
        c = rng.choice(["#7d6a8e", "#6a6f92", "#8a6f86"])
        h += abs(x) * 0.007
        _box(b, x - r, x + r, L1, h * 0.6, z - r * 0.9, z + r * 0.9, c)
        _box(b, x - r * 0.62, x + r * 0.7, h * 0.6, h, z - r * 0.6, z + r * 0.5, c)
    for k in range(34):
        x, z = rng.uniform(x0 + 1.4, x1 - 1.4), rng.uniform(z0 + 1.4, z1 - 1.4)
        if (-53.4 < x < -42.6 and z > -63.4) or (x > -53.4 and -63.4 < z < -52.6) or (-42.6 < x and -51.0 < z < -40.0):
            continue
        c = rng.choice([CORAL, PINK, YELLOW, ORANGE, "#c86ae0", AQUA])
        kind = k % 3
        h = rng.uniform(1.6, 4.2)
        if kind == 0:
            for j in range(3):
                dx, dz = (-0.6, 0.0, 0.6)[j], (0.3, -0.4, 0.2)[j]
                b.box([x + dx, h * (0.5 - 0.1 * j), z + dz], [0.45, h * (1.0 - 0.2 * j), 0.45], c, collide=False)
        elif kind == 1:
            b.add("tree", [x, h / 2.0, z], [2.0, h, 2.0], c, collide=False)
        else:
            b.sphere([x, h * 0.3, z], [2.2, h * 0.8, 2.0], c, collide=False)
    x, z = -37.4, -45.4
    _box(b, x - 2.4, x + 2.4, 0.9, 2.3, z - 5.0, z + 5.0, "#e9eef2")
    _box(b, x - 2.0, x + 2.0, 2.3, 3.7, z - 2.4, z + 1.8, "#bfe9f2", material="glass", alpha=0.6)
    _box(b, x - 2.1, x + 2.1, 3.7, 4.0, z - 2.0, z + 1.4, "#e9eef2")
    for sx in (-1.0, 1.0):
        for dz in (-3.2, 3.2):
            b.box([x + sx * 2.2, 0.95, z + dz], [0.8, 1.9, 1.9], BLACK)
        b.box([x + sx * 1.5, 1.9, z + 5.03], [0.8, 0.5, 0.1], WARM, material="neon", collide=False)
    b.box([x, 1.3, z - 5.03], [2.0, 0.6, 0.08], WHITE, r=[0.0, math.pi, 0.0], collide=False, decal=sign_decal("GLUB 008", WHITE, BLACK, 3.2))
    _box(b, -57.0, -54.4, 0.0, 1.4, -45.0, -43.0, WALNUT)
    _box(b, -57.1, -54.3, 1.4, 2.0, -45.1, -43.6, WALNUT_DARK)
    b.sphere([-55.7, 1.5, -43.9], [2.0, 1.0, 1.4], YELLOW, material="metal", collide=False)
    # the water, its skin just under the spa
    _box(b, x0 + 0.05, x1 - 0.05, TANK_TOP, TANK_TOP + 0.1, z0 + 0.05, z1 - 0.05, "#5fe0ea", material="glass", alpha=0.4, collide=False)
    rig(b, "lair_shark", -48.0, 17.0, -51.0, rx=12.6, rz=11.6, seed=1)
    rig(b, "lair_shark", -48.0, 21.4, -51.0, rx=9.0, rz=12.4, seed=5, back=1, s=0.8)
    rig(b, "lair_fish", -58.0, 5.0, -48.0, rx=4.6, rz=9.0, n=9, seed=3)
    rig(b, "lair_fish", -37.0, 7.6, -44.0, rx=4.6, rz=6.0, n=8, seed=8, c="#ffc52e")
    rig(b, "lair_bubbles", -62.0, 5.2, -64.0, h=20.0, seed=2)
    rig(b, "lair_bubbles", -37.4, 4.2, -45.4, h=21.0, seed=6)
    rig(b, "lair_kelp", -48.0, 0.0, -51.0, pts=[(-64.4, 0.0, -56.0), (-60.0, 0.0, -58.0), (-55.6, 0.0, -36.4), (-64.0, 0.0, -46.0),
                                               (-41.0, 0.0, -36.2), (-31.6, 0.0, -40.4), (-41.6, 0.0, -52.0), (-46.0, 0.0, -66.0)], seed=4)
    _hung_sign(b, "x", -48.0, top, z1 - 1.4, 6.0, 1.2, 0.2, "PLEASE DO NOT TAP. THEY TAP BACK.", TEAL_DARK, WHITE)


# ============================================================= the laser lab
def _lab(b: ArenaArea) -> None:
    """Where the big laser is cutting the housewarming cake, very slowly and
    into exactly equal slices."""
    # ---- the bench of the laser: a steel table, the cake on it, the gun
    x, z = -58.6, -25.0
    _box(b, x - 2.6, x + 2.6, L1, 2.6, z - 5.4, z + 5.4, STEEL_DARK)
    _box(b, x - 3.0, x + 3.0, 2.6, 3.0, z - 5.8, z + 5.8, YELLOW, material="metal")
    for k, (d, h, c) in enumerate(((4.4, 1.4, "#ffd9e2"), (3.2, 1.3, WHITE), (2.0, 1.2, "#ffd9e2"))):
        b.cyl([x, 3.0 + 1.35 * k + h / 2.0, z], [d, h, d], c)
        b.cyl([x, 3.0 + 1.35 * k + h - 0.02, z], [d + 0.12, 0.22, d + 0.12], CORAL if k % 2 else PINK)
    rig(b, "lair_laser", x, 7.0, z, table=3.0, reach=4.4)
    for sx in (-1.0, 1.0):
        _side(b, 1.0, (x + sx * 5.0 - 0.5, x + sx * 5.0 + 0.5, z - 0.5, z + 0.5), L1, 12.2, GUNMETAL)
    _box(b, x - 5.5, x + 5.5, 12.2, C1, z - 0.8, z + 0.8, GUNMETAL)
    _sign(b, "x-", X0, -25.0, 9.4, 11.0, 2.4, "KINDLY DO NOT MONOLOGUE WHILE THE BEAM IS ON", YELLOW, BLACK)
    # ---- the coils, and what jumps between them
    for z2 in (-31.6, -17.6):
        b.cyl([-63.6, 0.6, z2], [3.2, 1.2, 3.2], GUNMETAL)
        for k in range(6):
            b.cyl([-63.6, 1.6 + k * 0.9, z2], [1.5, 0.86, 1.5], ORANGE if k % 2 else "#d8893a", material="metal")
        b.sphere([-63.6, 7.7, z2], [3.0, 2.6, 3.0], STEEL, material="metal")
    rig(b, "lair_arc", -63.6, 7.9, -31.6, q=(-63.6, 7.9, -17.6))
    # ---- chemistry: a bench along the lockers' wall, coloured glass, a
    # still that never stops
    _box(b, -43.0, -31.4, L1, 3.0, -9.4, -6.6, WHITE)
    _box(b, -43.2, -31.2, 3.0, 3.3, -9.6, -6.6, TEAL)
    for k, c in enumerate((CORAL, "#7be04a", AQUA, PINK, YELLOW)):
        u = -41.6 + k * 2.2
        b.add("cone" if k % 2 else "teardrop", [u, 3.3 + 0.8, -8.0], [1.3, 1.6, 1.3], c, material="glass", alpha=0.8, collide=False)
        b.cyl([u, 5.0, -8.0], [0.4, 0.7, 0.4], "#e8fbff", material="glass", alpha=0.7, collide=False)
    rig(b, "lair_still", -36.4, 3.3, -7.6)
    _pic(b, "z+", -6.4, -37.0, 8.6, 9.0, 4.0, "lair_formula")
    # jars nobody labels, on shelves by the ring door
    for y in (3.6, 6.4, 9.2):
        _box(b, -33.0, -30.45, y - 0.2, y, -12.2, -6.8 - 3.0, WALNUT)
        for k in range(1):
            b.cyl([-31.8, y + 0.8, -11.0], [1.4, 1.6, 1.4], ("#7be04a", CORAL, AQUA)[int(y) % 3], material="neon", alpha=0.85, collide=False)
    # the control desk for the beam, with somebody at it
    stamp(b, _console(6.0, WHITE, 2, CORAL), -52.0, -18.6, L1, 1)
    rig(b, "lair_npc", -54.0 + 0.4, L1, -18.6, math.pi / 2.0, act="stand", look="scientist", hold="clipboard", seed=5)
    stamp(b, _tape_bank(3), -56.0, -7.6, L1, 2)
    for x2, z2 in ((-60.0, -28.0), (-40.0, -20.0), (-36.0, -12.0), (-60.0, -8.0)):
        _disc_light(b, x2, C1, z2, 3.4, "#e6fbff")


# =============================================================== the lockers
def _lockers(b: ArenaArea) -> None:
    """Where a guest in a dinner jacket becomes henchman number forty-one."""
    def bank(x0: float, x1: float, z0: float, z1: float, q: int) -> None:
        along = "z" if z1 - z0 > x1 - x0 else "x"
        lo, hi = (z0, z1) if along == "z" else (x0, x1)
        n = max(1, int(round((hi - lo) / 4.0)))
        _box(b, x0, x1, L1, 0.5, z0, z1, GUNMETAL)
        for k in range(n):
            a, c = lo + (hi - lo) * k / n, lo + (hi - lo) * (k + 1) / n
            box = (x0, x1, a, c) if along == "z" else (a, c, z0, z1)
            _box(b, box[0], box[1], 0.5, 8.5, box[2], box[3], (ORANGE, TEAL)[k % 2])
            face = {0: (_mid(box[0], box[1]), box[3] + 0.04, 0.0), 1: (box[1] + 0.04, _mid(box[2], box[3]), math.pi / 2),
                    2: (_mid(box[0], box[1]), box[2] - 0.04, math.pi), 3: (box[0] - 0.04, _mid(box[2], box[3]), -math.pi / 2)}[q]
            b.box([face[0], 4.5, face[1]], [c - a - 0.1, 7.8, 0.08], WHITE, r=[0.0, face[2], 0.0], collide=False,
                  decal="lair_locker%d" % (1 + k % 2))
    bank(X0, X0 + 2.2, -5.2, 17.2, 1)
    bank(-63.6, -51.6, -5.6, -3.4, 0)
    bank(-46.4, -38.4, 15.4, 17.6, 2)
    stamp(b, fx.bench(9.0, WALNUT, STEEL_DARK), -60.6, 6.0, L1, 1)
    stamp(b, fx.bench(8.0, WALNUT, STEEL_DARK), -42.4, 11.2, L1, 0)
    # basins and a mirror along the lab's wall, by the door
    for x in (-40.6, -37.0, -33.4):
        _box(b, x - 1.3, x + 1.3, 2.4, 3.2, -5.6, -3.4, WHITE)
        _box(b, x - 0.4, x + 0.4, L1, 2.4, -5.4, -4.4, WHITE)
        b.cyl([x, 3.22, -4.4], [1.6, 0.08, 1.4], AQUA, collide=False)
        b.box([x, 4.0, -5.4], [0.2, 0.8, 0.5], STEEL, material="metal", collide=False)
    _pic(b, "z-", -5.6, -37.0, 6.8, 10.0, 3.6, "lair_mirror")
    _sign(b, "z-", -5.6, -37.0, 10.4, 10.0, 1.6, "WASH OFF ANY FALSE MOUSTACHES", TEAL_DARK, WHITE)
    _hung_sign(b, "x", -57.0, C1, 1.0, 9.0, 1.6, 1.2, "JUMPSUITS: ONE SIZE", ORANGE, WHITE)
    rig(b, "lair_jumpsuits", -50.0, 12.2, 5.4, pts=[(-61.0, 12.0, 0.6), (-39.0, 12.0, 0.6), (-39.0, 12.0, 11.0), (-61.0, 12.0, 11.0)])
    for a, c, z in ((-61.0, -39.0, 0.6), (-61.0, -39.0, 11.0)):
        _box(b, a - 0.15, c + 0.15, 12.0, 12.25, z - 0.15, z + 0.15, STEEL, material="metal", collide=False)
        for x in (a + 1.0, _mid(a, c), c - 1.0):
            _box(b, x - 0.1, x + 0.1, 12.25, C1, z - 0.1, z + 0.1, STEEL, material="metal", collide=False)
    for x in (-61.0, -39.0):
        _box(b, x - 0.15, x + 0.15, 12.0, 12.25, 0.75, 10.85, STEEL, material="metal", collide=False)
    # the laundry basket of used disguises
    b.cyl([-34.0, 1.3, 14.6], [3.4, 2.6, 3.4], WHITE)
    for k, c in enumerate((CORAL, BLACK, YELLOW, TEAL)):
        b.box([-34.6 + k * 0.4, 2.72 + (k % 2) * 0.12, 14.2 + (k % 3) * 0.4], [1.2, 0.3, 1.0], c)
    _sign(b, "z+", 17.6, -34.6 - 8.0, 10.6, 7.0, 1.4, "USED DISGUISES: DO NOT WEAR HOME", WHITE, ORANGE_DARK)
    rig(b, "lair_npc", -56.4, L1, 3.0, math.pi / 2.0, act="stand", look="engineer", seed=9)
    for x, z in ((-60.0, 14.6), (-44.0, 3.0), (-34.0, 8.0), (-60.0, 2.6)):
        _disc_light(b, x, C1 if not (PIT[0] < x < PIT[1] and z < 0) else PIT_Y - SL, z, 3.4)


# =============================================================== the canteen
def _canteen(b: ArenaArea) -> None:
    """Forty henchmen, one cook, and guests dropping in (through the glass
    tubes, from the conference hall upstairs)."""
    def bench(x0: float, x1: float, z: float) -> None:
        _box(b, x0, x1, 1.1, 1.5, z - 0.7, z + 0.7, ORANGE)
        for x in (x0 + 1.0, x1 - 1.0):
            _box(b, x - 0.3, x + 0.3, L1, 1.1, z - 0.5, z + 0.5, STEEL, material="metal")
    sat = []
    for z in (-20.5, -2.5):
        _box(b, 40.5, 53.5, 2.7, 3.0, z - 1.8, z + 1.8, WHITE)
        _box(b, 40.4, 53.6, 2.55, 2.7, z - 1.9, z + 1.9, TEAL)
        for x in (42.5, 51.5):
            b.cyl([x, 1.35, z], [0.7, 2.4, 0.7], STEEL, material="metal")
            b.cyl([x, 0.1, z], [2.4, 0.2, 2.4], STEEL, material="metal")
        bench(40.5, 53.5, z - 3.9)
        bench(40.5, 53.5, z + 3.9)
        for k, x in enumerate((42.0, 45.0, 48.6, 51.8)):
            for sz in (-1.0, 1.0):
                c = (ORANGE, YELLOW, TEAL)[(k + int(sz)) % 3]
                _box(b, x - 0.9, x + 0.9, 3.0, 3.1, z + sz * 1.0 - 0.6, z + sz * 1.0 + 0.6, c, collide=False)
                b.cyl([x - 0.3, 3.2, z + sz * 1.0], [0.9, 0.16, 0.9], "#f8f4ea", collide=False)
                b.cyl([x + 0.6, 3.35, z + sz * 0.8], [0.34, 0.5, 0.34], CORAL, collide=False)
                if (k * 3 + int(sz)) % 4 != 1:
                    sat.append((x, z + sz * 3.7, math.pi if sz > 0 else 0.0, k))
    for x, z, yaw, k in sat:
        rig(b, "lair_diner", x, L1, z, yaw, seed=k * 5 + int(z), seat=1.5, top=3.0)
    # ---- the kitchen: a counter with the trays going along it, the range,
    # a pot big enough for all of them
    _box(b, 57.0, X1, L1, 3.0, 5.4, 7.8, WHITE)
    _box(b, 56.9, X1, 3.0, 3.3, 5.2, 8.0, STEEL, material="metal")
    _box(b, 56.94, 57.0, 0.6, 2.6, 5.6, 7.6, ORANGE, collide=False)
    _box(b, 57.4, X1 - 0.3, 0.5, 2.4, 5.34, 5.4, ORANGE, collide=False)
    rig(b, "lair_trays", 61.5, 3.3, 6.6, w=8.4)
    _box(b, 57.0, X1, L1, 3.2, 15.2, ZH - H, STEEL, material="metal")
    _box(b, 57.0, X1, 3.2, 3.35, 15.1, ZH - H, BLACK)
    b.cyl([60.0, 4.5, 16.3], [2.4, 2.3, 2.4], STEEL_DARK, material="metal")
    b.cyl([64.0, 4.3, 16.3], [2.0, 1.9, 2.0], ORANGE)
    _box(b, 57.4, X1, 8.4, 9.6, 14.8, ZH - H, STEEL, material="metal")
    _box(b, 60.6, 63.0, 9.6, C1, 15.4, ZH - H, STEEL, material="metal")
    rig(b, "lair_npc", 60.0, L1, 13.0, 0.0, act="stir", look="chef", top=3.4, seed=3)
    rig(b, "wd_smoke", 60.0, 5.6, 16.3, n=5, rise=4.0, spread=0.5, size=0.8)
    _pic(b, "x+", X1, -9.4, 7.4, 6.4, 6.4, "lair_menu", WALNUT)
    # ---- the henchmen of the month
    _banner(b, "z-", ZN + H, 58.6, 11.0, 1.1, "HENCHMAN OF THE MONTH", ORANGE, WHITE)
    for k in range(3):                       # (March, April, May)
        _pic(b, "z-", ZN + H, 54.4 + k * 4.2, 6.6, 3.2, 3.8, "lair_catframe", YELLOW)
    # ---- the suggestion box, and where you stand to use it
    x, z = 64.6, HATCHES["cnt1"][1]
    _box(b, x - 0.5, x + 0.5, L1, 3.0, z - 0.6, z + 0.6, WALNUT)
    _box(b, x - 0.9, x + 0.9, 3.0, 4.8, z - 1.1, z + 1.1, CORAL)
    _box(b, x - 0.6, x + 0.6, 4.8, 4.86, z - 0.7, z + 0.7, BLACK, collide=False)
    _banner(b, "x+", X1, z, 7.8, 1.2, "SUGGESTIONS: PLEASE STAND ON THE SQUARE", CORAL, WHITE)
    b.mark("suggest", HATCHES["cnt1"][0], L1, z)
    # the coffee urn and a rack of trays by the door
    _box(b, X0 * 0.0 + 30.45, 33.2, L1, 3.0, 13.4, 17.4, WHITE)
    _box(b, 30.45, 33.4, 3.0, 3.25, 13.3, 17.4, TEAL)
    b.cyl([31.9, 4.6, 16.0], [1.8, 2.7, 1.8], STEEL, material="metal")
    b.cyl([31.9, 4.0, 14.2], [0.5, 1.4, 0.5], CORAL)
    for x, z in ((36.0, -14.0), (47.0, -11.0), (47.0, 3.4), (58.0, -10.0), (36.0, 2.0), (47.0, -28.0), (61.5, 10.6)):
        _disc_light(b, x, C1, z, 3.4)
    for z in (-31.0, -5.0):
        _planter(b, 32.2, z, L1, 2.6, 2.6, 2.0, ORANGE if z < -10 else WHITE)


# ================================================================= the plant
def _plant(b: ArenaArea) -> None:
    """The volcano pays the electricity bill: lava behind glass, a turbine,
    a wheel twice your height."""
    x0, x1, z0, z1 = NE
    # ---- the vat: a wall of lava behind glass, all along the north side
    _box(b, 34.0, 62.0, L1, C1 - 0.6, z0, z0 + 1.4, "#c8321e")
    _box(b, 34.6, 61.4, 0.8, C1 - 1.2, z0 + 1.4, z0 + 1.5, LAVA, material="neon", collide=False)
    _box(b, 34.0, 62.0, 0.6, C1 - 1.0, z0 + 4.2, z0 + 4.5, "#ffb070", material="glass", alpha=0.18)
    for a, c, y0, y1 in ((33.0, 63.0, L1, 0.6), (33.0, 63.0, C1 - 1.0, C1 - 0.02)):
        _box(b, a, c, y0, y1, z0 + 1.4, z0 + 4.8, GUNMETAL)
    for x in (33.5, 43.2, 52.8, 62.5):
        _box(b, x - 0.5, x + 0.5, 0.6, C1 - 1.0, z0 + 1.4, z0 + 4.8, GUNMETAL)
    rig(b, "lair_lava", 48.0, 0.8, z0 + 2.6, w=26.4, h=10.6)
    _banner(b, "z-", z0 + 4.7, 48.0, C1 - 0.6, 0.9, "GEOTHERMAL. IT WAS HERE ANYWAY.", YELLOW, BLACK)
    # ---- the turbine: a drum on a plinth, its flywheel turning at the end
    x, z = 50.0, -51.0
    _box(b, x - 8.0, x + 7.4, L1, 1.8, z - 3.4, z + 3.4, YELLOW)
    _box(b, x - 7.0, x + 6.4, 1.8, 7.6, z - 2.9, z + 2.9, TEAL_DARK)
    b.cyl([x - 0.3, 5.0, z], [7.4, 13.2, 7.4], TEAL, r=[0.0, 0.0, math.pi / 2.0], material="metal", collide=False)
    for dx in (-5.0, -0.3, 4.4):
        b.cyl([x + dx, 5.0, z], [7.9, 0.7, 7.9], ORANGE, r=[0.0, 0.0, math.pi / 2.0], collide=False)
    b.box([x - 0.3, 8.9, z], [3.0, 1.0, 2.0], STEEL, material="metal")
    b.cyl([x - 0.3, 11.2, z], [2.0, 4.1, 2.0], STEEL, material="metal")
    rig(b, "lair_flywheel", x - 9.6, 5.0, z, r=4.3)
    _box(b, x - 9.9, x - 8.0, 4.5, 5.5, z - 0.5, z + 0.5, GUNMETAL)
    for q in ((x - 11.4, x - 11.1, z - 5.0, z + 5.0), (x - 11.1, x - 8.2, z - 5.3, z - 5.0), (x - 11.1, x - 8.2, z + 5.0, z + 5.3)):
        axis = "z" if q[1] - q[0] < 1.0 else "x"
        _glass_rail(b, axis, _mid(q[0], q[1]) if axis == "z" else _mid(q[2], q[3]), q[2] if axis == "z" else q[0], q[3] if axis == "z" else q[1],
                    L1, cap=YELLOW)
    # ---- the gallery along the mountain: up five, and down again
    _box(b, 60.4, x1, L1, 5.2, -60.0, -48.0, "#7a4038")
    _lay(b, (60.4, x1, -60.0, -48.0), 5.2, "#59616c", "lair_plate", 6.0)
    _flight(b, "z", -39.6, -48.0, 60.4, x1, L1, 5.2, STEEL_DARK, YELLOW, base=L1)
    _glass_rail(b, "z", 60.6, -60.0, -48.0, 5.2, cap=YELLOW)
    _glass_rail(b, "x", -59.8, 60.8, x1, 5.2, cap=YELLOW)
    for k, z2 in enumerate((-57.0, -53.6, -50.2)):
        _pic(b, "x+", x1, z2, 10.4, 2.8, 2.8, "lair_gauge", YELLOW)
        rig(b, "lair_valve", x1 - 0.5, 7.6, z2, -math.pi / 2.0, seed=k, r=1.0)
    rig(b, "lair_npc", 63.4, 5.2, -53.6, math.pi / 2.0, act="stand", look="engineer", hold="wrench", seed=2)
    # ---- the board: how it is going
    for k in range(3):
        _pic(b, "x-", x0, -51.5 + k * 3.6, 6.4, 3.0, 3.0, "lair_gauge", YELLOW)
    stamp(b, _console(7.0, WHITE, 2, ORANGE), 33.0, -45.0, L1, 1)
    rig(b, "lair_npc", 35.0, L1, -45.0, -math.pi / 2.0, act="work", style="type", look="engineer", top=2.8, seed=6)
    _sign(b, "x-", x0, -47.9, 10.6, 10.4, 2.2, "DAYS SINCE THE LAST ERUPTION: 0", WHITE, "#d8322e")
    # pipes, overhead and down the walls, each its own colour
    for k, (c, z2) in enumerate(((ORANGE, -36.4), (TEAL, -38.4), (YELLOW, -40.4))):
        b.cyl([_mid(x0, x1), 11.8 - k * 0.1, z2], [1.2, x1 - x0, 1.2], c, r=[0.0, 0.0, math.pi / 2.0], collide=False)
        b.cyl([x1 - 1.0, 5.9, z2 - 0.0], [1.2, 11.8, 1.2], c) if k == 0 else None
    for x2 in (33.0, 40.0, 56.0):
        for z2 in (-36.4, -38.4, -40.4):
            _box(b, x2 - 0.15, x2 + 0.15, 12.2, C1, z2 - 0.15, z2 + 0.15, STEEL, material="metal", collide=False)
    rig(b, "wd_smoke", 49.7, 13.0, -51.0, n=4, rise=0.4, spread=1.6, size=1.2)
    for x2, z2 in ((38.0, -58.0), (57.0, -58.0), (38.0, -43.6), (52.0, -43.6)):
        _disc_light(b, x2, C1, z2, 3.0, "#ffd08a")


# ================================================================ reception
def _reception(b: ArenaArea) -> None:
    """Where the guests are welcomed, coats taken, and one of them, now and
    then, is not."""
    # ---- the desk, in front of the big window
    _box(b, -7.0, 7.0, L1, 3.2, 41.4, 43.4, WHITE)
    _box(b, -7.3, 7.3, 3.2, 3.5, 41.2, 43.6, WALNUT)
    for sx in (-1.0, 1.0):
        _side(b, sx, (7.0, 9.0, 40.0, 42.4), L1, 3.2, WHITE)
        _side(b, sx, (7.0, 9.2, 39.8, 42.6), 3.2, 3.5, WALNUT)
    b.box([0.0, 1.7, 41.34], [12.0, 2.0, 0.1], TEAL, r=[0.0, math.pi, 0.0], collide=False,
          decal=sign_decal("DOCTOR MORROW: AT HOME", TEAL, WHITE, 6.0))
    rig(b, "lair_npc", -3.0, L1, 44.6, math.pi, act="wave", look="usher", seed=1)
    rig(b, "lair_npc", 3.4, L1, 44.6, math.pi, act="work", style="write", look="usher", top=3.5, seed=4)
    for x, c in ((-5.4, CORAL), (0.4, YELLOW), (5.6, PINK)):
        b.cyl([x, 3.9, 42.4], [0.7, 0.8, 0.7], WHITE, collide=False)
        b.sphere([x, 4.7, 42.4], [1.3, 1.1, 1.3], c, collide=False)
    # ---- the cloakroom: thirty-one coats, all the same
    _box(b, -29.4, -18.0, 6.6, 6.8, 44.2, 44.5, STEEL, material="metal")
    for x in (-29.2, -23.6, -18.2):
        b.cyl([x, 3.35, 44.35], [0.3, 6.7, 0.3], STEEL, material="metal")
    for k in range(9):
        x = -28.4 + k * 1.2
        b.box([x, 4.4, 44.35], [0.5, 4.2, 2.0], "#cdb48a" if k % 4 else "#c2a67a")
        b.box([x, 3.9, 44.35], [0.56, 0.3, 2.06], "#8c6a42", collide=False)
    _banner(b, "z+", Z1, -23.6, 11.9, 1.0, "TAKE ONLY YOUR OWN DISGUISE", WHITE, TEAL_DARK)
    for k in range(6):
        b.cyl([-28.0 + k * 1.9, 6.88, 44.35], [1.7, 0.16, 1.7], "#4a4038")
        b.cyl([-28.0 + k * 1.9, 7.26, 44.35], [1.0, 0.6, 1.0], "#4a4038")
    # ---- the housewarming presents (one of them is ticking)
    _box(b, 18.6, 28.6, L1, 2.6, 42.0, 45.0, WALNUT)
    _box(b, 18.4, 28.8, 2.6, 2.9, 41.8, 45.2, WHITE)
    for k, (x, z, w, h, c, r) in enumerate(((20.2, 43.6, 2.0, 1.8, CORAL, YELLOW), (22.8, 43.2, 1.6, 1.2, TEAL, WHITE), (24.8, 43.9, 2.2, 2.6, YELLOW, ORANGE),
                                          (27.2, 43.2, 1.6, 1.6, PINK, TEAL), (20.6, 43.5, 1.2, 1.0, "#8a5ad8", YELLOW))):
        y = 2.9 if k < 4 else 4.7
        _box(b, x - w / 2, x + w / 2, y, y + h, z - w / 2, z + w / 2, c)
        _box(b, x - 0.16, x + 0.16, y - 0.01, y + h + 0.04, z - w / 2 - 0.04, z + w / 2 + 0.04, r, collide=False)
        _box(b, x - w / 2 - 0.04, x + w / 2 + 0.04, y - 0.01, y + h + 0.05, z - 0.16, z + 0.16, r, collide=False)
    rig(b, "lair_gift", 24.8, 5.5, 43.9)
    _banner(b, "z+", Z1, 23.6, 11.9, 1.0, "PRESENTS (NO MORE CLOCKS)", WHITE, CORAL)
    # ---- the scanner everybody walks through on the way to the rocket, and
    # somewhere to wait
    for x in (-6.0, 6.0):
        _box(b, x - 0.7, x + 0.7, L1, 9.4, 28.4, 30.0, WHITE)
        _box(b, x - 0.76, x + 0.76, 1.0, 8.4, 28.9, 29.5, AQUA, material="neon")
    _box(b, -6.7, 6.7, 9.4, 11.0, 28.4, 30.0, WHITE)
    b.box([0.0, 10.2, 30.06], [11.0, 1.2, 0.1], TEAL_DARK, collide=False, decal=sign_decal("WEAPONS BACK IN HOLSTERS PLEASE", TEAL_DARK, WHITE, 9.0))
    rig(b, "lair_scanner", 0.0, 0.0, 29.2, w=10.4, h=9.2)
    for sx in (-1.0, 1.0):
        stamp(b, _low_sofa(7.0, ORANGE if sx < 0 else TEAL), sx * 16.4, 34.0, L1, 1 if sx < 0 else 3)
        stamp(b, _tulip_table(3.4, 2.0), sx * 20.6, 34.0, L1)
        _planter(b, sx * 16.6, 29.0, L1, 3.0, 3.0, 2.0, WHITE)
        _supergraphic(b, "z-", ZS + H, sx * 24.6, 6.6, 1, 8.4)
    for x, z in ((-14.0, 36.0), (14.0, 36.0), (0.0, 33.0), (-24.0, 30.0), (24.0, 30.0), (-24.0, 41.0), (24.0, 41.0)):
        _globe(b, x, C1, z, 2.4, 1.9)


# ========================================================= the stair halls
def _halls(b: ArenaArea) -> None:
    """Orange to the west, teal to the east, each floor's number on the wall
    as big as it will go, and something odd on every landing."""
    for y, n in ((L1, 1), (L2, 2), (L3, 3)):
        for sx, face in ((-1.0, "x-"), (1.0, "x+")):
            _supergraphic(b, face, X0 if sx < 0 else X1, 36.6, y + 6.4, n)
            for x, z in ((34.0, 34.0), (46.0, 34.0), (58.0, 40.0), (34.0, 43.0)):
                _globe(b, sx * x, (C1, C2, C3)[n - 1], z, 2.2, 1.8)
            _planter(b, sx * 63.4, 29.4, y, 3.0, 3.0, 2.0, (ORANGE, TEAL)[sx > 0])
    # ---- first floor west: six passports while you wait
    x, z = -54.0, 42.4
    _box(b, x - 4.0, x + 4.0, L1, 8.6, z + 2.6, z + 3.2, TEAL)
    _box(b, x - 4.0, x - 3.5, L1, 8.6, z - 2.0, z + 2.6, TEAL)
    _box(b, x + 3.5, x + 4.0, L1, 8.6, z - 2.0, z + 2.6, TEAL)
    _box(b, x - 4.2, x + 4.2, 8.6, 9.6, z - 2.2, z + 3.2, ORANGE)
    b.box([x, 9.1, z - 2.24], [8.0, 0.9, 0.08], ORANGE, r=[0.0, math.pi, 0.0], collide=False,
          decal=sign_decal("PASSPORTS: 6 POSES, 6 NAMES", ORANGE, WHITE, 8.0))
    b.cyl([x + 1.4, 0.9, z + 0.6], [1.6, 1.8, 1.6], CORAL)
    _box(b, x - 2.4, x - 0.2, 4.2, 6.2, z + 2.4, z + 2.6, BLACK)
    rig(b, "lair_flash", x - 1.3, 6.8, z + 2.3)
    # ---- first floor east: a machine for whoever forgot to come disguised
    x = 54.0
    _box(b, x - 3.4, x + 3.4, L1, 8.4, 43.2, Z1, CORAL)
    b.box([x, 4.6, 43.14], [6.2, 7.0, 0.1], WHITE, r=[0.0, math.pi, 0.0], collide=False, decal="lair_vending")
    _box(b, 46.4, 49.4, L1, 3.2, 43.4, Z1, STEEL, material="metal")
    # ---- second floor west: a corner to read other people's letters in
    y = L2
    stamp(b, fx.bookcase(9.0, 9.6, 2.2, WALNUT, seed=6), -53.0, Z1 - 1.2, y, 2)
    stamp(b, _egg_chair(WHITE, ORANGE), -57.0, 36.4, y, 1)
    stamp(b, _egg_chair(WHITE, TEAL), -47.6, 36.4, y, 3)
    stamp(b, _tulip_table(3.4, 2.2), -52.3, 36.4, y)
    b.cyl([-52.3, y + 2.35, 36.4], [1.6, 0.3, 1.6], CORAL, collide=False)
    _arc_lamp(b, -60.4, 40.4, y, 7.0, -3.4, 9.6)
    rig(b, "lair_npc", -47.9, y + 0.6, 36.4, -math.pi / 2.0, act="read", hold="newspaper", look="gent", seat=1.7, seed=7)
    # ---- second floor east: slides of the last holiday, or the next one
    _box(b, 47.0, 60.0, y + 3.6, y + 11.6, Z1 - 0.3, Z1 - 0.02, WHITE)
    _box(b, 46.6, 60.4, y + 11.6, y + 12.2, Z1 - 0.8, Z1 - 0.02, GUNMETAL)
    rig(b, "lair_slides", 53.5, y + 7.6, Z1 - 0.34, math.pi, w=12.4, h=7.4)
    _box(b, 52.2, 54.8, y, y + 3.0, 32.0, 34.0, WALNUT)
    _box(b, 52.6, 54.4, y + 3.0, y + 4.2, 32.2, 33.8, GUNMETAL)
    b.cyl([53.5, y + 3.6, 34.2], [0.8, 0.7, 0.8], STEEL, r=[math.pi / 2.0, 0.0, 0.0], material="metal", collide=False)
    for x in (49.4, 57.6):
        stamp(b, _tulip_chair(ORANGE), x, 33.4, y, 0)
        stamp(b, _tulip_chair(TEAL), x, 37.0, y, 0)
    # ---- third floor west: the moustaches, framed
    y = L3
    _banner(b, "z+", Z1, -57.0, y + 11.2, 1.1, "MOUSTACHES I HAVE BEEN", WHITE, ORANGE_DARK)
    _pic(b, "z+", Z1, -57.0, y + 6.0, 13.0, 6.8, "lair_tashes", YELLOW)
    stamp(b, _low_sofa(8.0, CORAL), -57.0, 37.0, y, 0)
    # ---- third floor east: practice for the cat's visitors
    for k in range(3):
        _pic(b, "z+", Z1, 54.0 + k * 4.6, y + 7.4, 3.6, 4.6, "lair_catframe", (CORAL, TEAL, YELLOW)[k])
    _banner(b, "z+", Z1, 58.6, y + 11.0, 1.1, "QUEUE HERE TO ADORE", WHITE, TEAL_DARK)
    for k in range(4):
        b.cyl([48.0 + k * 4.4, y + 1.7, 38.0], [0.5, 3.4, 0.5], YELLOW, material="metal")
        b.sphere([48.0 + k * 4.4, y + 3.6, 38.0], [0.8, 0.8, 0.8], YELLOW, material="metal", collide=False)
        if k < 3:
            _box(b, 48.2 + k * 4.4, 52.2 + k * 4.4, y + 2.6, y + 3.0, 37.9, 38.1, "#c8261e")


# ================================================================ the lounge
def _lounge(b: ArenaArea) -> None:
    """The room you are kept waiting in: a pit full of white leather, a fire
    hanging in the middle of it, a shark for a wall, a train on the
    ceiling, and the Doctor's own chair."""
    x0, x1, z0, z1 = PIT
    y, low = L2, PIT_Y
    _lay(b, PIT, low, "#fbf7ee", "lair_shag", 9.0)
    # ---- the pit's sofa: all the way round but for the two ways down
    seat, back = "#fdf9f0", ORANGE
    for q in ((x0, x1, z0, z0 + 2.8), (x0, x1, z1 - 2.8, z1), (x0, x0 + 2.8, z0 + 2.8, -12.4), (x0, x0 + 2.8, -5.6, z1 - 2.8),
              (x1 - 2.8, x1, z0 + 2.8, -12.4), (x1 - 2.8, x1, -5.6, z1 - 2.8)):
        _box(b, q[0], q[1], low, low + 1.3, q[2], q[3], seat)
    for q in ((x0, x1, z0, z0 + 0.7), (x0, x1, z1 - 0.7, z1), (x0, x0 + 0.7, z0 + 0.7, -12.4), (x0, x0 + 0.7, -5.6, z1 - 0.7),
              (x1 - 0.7, x1, z0 + 0.7, -12.4), (x1 - 0.7, x1, -5.6, z1 - 0.7)):
        _box(b, q[0], q[1], low + 1.3, low + 2.34, q[2], q[3], back)
    for sx, a, c in ((-1, x0, x0 + 2.4), (1, x1 - 2.4, x1)):
        _box(b, a, c, low, low + 1.2, -12.2, -5.8, WALNUT)
    for k, (x, z) in enumerate(((-55.0, -16.0), (-50.4, -16.2), (-45.0, -16.0), (-41.0, -15.0), (-55.6, -2.2), (-51.0, -1.8), (-44.0, -2.0),
                               (-40.6, -3.0))):
        c = (CORAL, TEAL, YELLOW, PINK)[k % 4]
        b.box([x, low + 1.9, z], [1.7, 1.2, 0.6], c)
    # ---- the fire: a steel cone hung over a round hearth
    fx0, fz0 = _mid(x0, x1), _mid(z0, z1)
    b.cyl([fx0, low + 0.5, fz0], [6.2, 1.0, 6.2], "#4a4550")
    b.cyl([fx0, low + 1.05, fz0], [4.6, 0.14, 4.6], CORAL, material="neon")
    b.cone([fx0, low + 7.4, fz0], [6.4, 4.4, 6.4], STEEL, material="metal", collide=False)
    b.cyl([fx0, (low + 9.0 + C2) / 2.0, fz0], [1.5, C2 - low - 9.0, 1.5], STEEL, material="metal")
    rig(b, "lair_fire", fx0, low + 1.1, fz0, s=1.5)
    # ---- the Doctor's chair, its back to the shark, and what is on it
    cx, cz = -48.0, -24.6
    b.cyl([cx, y + 0.35, cz], [9.0, 0.7, 9.0], WALNUT)
    b.cyl([cx, y + 0.72, cz], [8.4, 0.08, 8.4], "#fdf9f0", collide=False)
    stamp(b, [C(0.0, 0.0, 0.0, 2.6, 0.25, 2.6, STEEL, m="metal"), C(0.0, 0.25, 0.0, 0.6, 0.9, 0.6, STEEL, m="metal"),
              R(0.0, 1.15, 0.0, 4.4, 1.0, 3.8, BLACK), R(0.0, 1.9, -1.7, 4.6, 4.6, 0.9, BLACK), R(-2.3, 1.7, 0.0, 0.8, 1.3, 3.6, BLACK),
              R(2.3, 1.7, 0.0, 0.8, 1.3, 3.6, BLACK), R(-2.0, 4.4, -1.4, 0.9, 2.0, 1.4, BLACK), R(2.0, 4.4, -1.4, 0.9, 2.0, 1.4, BLACK)], cx, cz, y + 0.7)
    rig(b, "lair_cat", cx, y + 2.85, cz + 0.2, 0.0, pose="sit", seed=1)
    stamp(b, _tulip_table(2.4, 3.0, CORAL), cx + 5.2, cz + 0.6, y)
    _box(b, cx + 4.5, cx + 5.9, y + 3.0, y + 3.3, cz + 0.0, cz + 1.2, BLACK)
    b.cyl([cx + 5.2, y + 3.4, cz + 0.6], [0.8, 0.2, 0.8], "#e8261e", collide=False)
    b.mark("console", cx + 5.4, y, cz + 3.4, room="lou")
    # ---- the hearth in the west wall: the fire in it is not hot, and there
    # is a stair behind it
    a, c = SECRET_IN[2], SECRET_IN[3]
    for q in ((X0 - 0.02, X0 + 1.6, a - 1.2 + 0.0, a), (X0 - 0.02, X0 + 1.6, c, c + 2.0)):
        _box(b, q[0], q[1], y, y + 9.0, max(q[2], LOUNGE[2]), q[3], "#efe6d8")
    _box(b, X0 - 0.02, X0 + 2.0, y + 9.0, C2, LOUNGE[2], c + 2.0, "#efe6d8")
    _box(b, X0 + 0.06, X0 + 2.4, y + 8.4, y + 9.0, a, c + 2.4, WALNUT)
    rig(b, "lair_hearth", X0 + 0.4, y, _mid(a, c), math.pi / 2.0, w=c - a)
    _pic(b, "x-", X0 + 2.0, -29.6, y + 11.0, 5.4, 3.2, "lair_catframe", YELLOW)
    # ---- the south end: a white piano, the hi-fi wall, a bar cart
    px, pz = -61.0, 2.6
    _box(b, px - 2.6, px + 2.6, y + 2.4, y + 3.6, pz - 3.4, pz + 3.0, WHITE)
    _box(b, px - 2.6, px + 2.6, y + 2.2, y + 2.9, pz + 3.0, pz + 4.2, WHITE)
    _box(b, px - 2.4, px + 2.4, y + 2.9, y + 3.0, pz + 3.1, pz + 4.1, BLACK, collide=False)
    b.box([px - 2.4, y + 5.4, pz - 0.4], [0.2, 4.4, 6.2], WHITE, r=[0.0, 0.0, 0.42], collide=False)
    for dx, dz in ((-2.0, -2.8), (2.0, -2.8), (0.0, 3.4)):
        b.cyl([px + dx, y + 1.15, pz + dz], [0.5, 2.3, 0.5], STEEL, material="metal")
    rig(b, "lair_npc", px, y, pz + 6.0, math.pi, act="play", thing="piano", look="musician", seat=1.5, bench=2.6, top=2.9, seed=4)
    _box(b, -47.0, -38.2, y, y + 3.2, ZH - H - 2.4, ZH - H, WALNUT)
    _box(b, -47.2, -38.0, y + 3.2, y + 3.4, ZH - H - 2.6, ZH - H, WALNUT_DARK)
    b.cyl([-44.6, y + 3.5, 16.2], [1.9, 0.2, 1.9], BLACK, collide=False)
    rig(b, "lair_record", -44.6, y + 3.62, 16.2)
    for x in (-46.4, -39.0):
        _box(b, x - 0.9, x + 0.9, y + 3.4, y + 7.6, ZH - H - 1.6, ZH - H - 0.05, WALNUT_DARK)
        for k in range(2):
            b.cyl([x, y + 4.5 + k * 1.9, ZH - H - 1.64], [1.3, 0.1, 1.3], "#d8cdb8", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    _pic(b, "z+", ZH - H, -42.7, y + 9.0, 9.0, 4.6, "lair_sunburst", WALNUT)
    _pic(b, "z+", ZH - H, -52.6, y + 7.6, 6.0, 6.0, "lair_circle", STEEL)
    _pic(b, "x+", W_IN, 0.0, y + 7.0, 6.4, 6.4, "lair_circle", STEEL)
    _arc_lamp(b, -35.0, 14.4, y, -6.0, -2.4, 9.8)
    stamp(b, _egg_chair(WHITE, CORAL), -41.4, 11.6, y, 2)
    stamp(b, _egg_chair(WHITE, YELLOW), -35.6, -1.4, y, 3)
    for x, z in ((-63.6, -22.0), (-32.6, 15.6)):
        _planter(b, x, z, y, 2.8, 2.8, 2.0, WHITE)
    for x, z in ((-34.0, -30.0), (-40.0, -23.6), (-56.4, -23.6), (-34.4, -10.0), (-48.0, 6.4), (-56.0, 14.0)):
        _disc_light(b, x, C2, z, 3.0)


# ======================================================== the conference hall
TABLE = (43.4, 50.6, -25.0, 5.0)


def _conference(b: ArenaArea) -> None:
    """Two floors high: the long table, a ring of light the size of a tennis
    court, the map of what is already the Doctor's, and a chair to each side
    that nobody chooses twice."""
    y = L2
    x0, x1, z0, z1 = TABLE
    xm = _mid(x0, x1)
    # ---- the table: white, corners cut, a light down the middle
    for q in ((x0, x1, z0 + 2.0, z1 - 2.0), (x0 + 1.6, x1 - 1.6, z0, z0 + 2.0), (x0 + 1.6, x1 - 1.6, z1 - 2.0, z1)):
        _box(b, q[0], q[1], y + 2.7, y + 3.1, q[2], q[3], WHITE)
    _box(b, xm - 0.5, xm + 0.5, y + 3.1, y + 3.16, z0 + 1.6, z1 - 1.6, AQUA, material="neon", collide=False)
    for z in (z0 + 5.0, _mid(z0, z1), z1 - 5.0):
        _box(b, xm - 1.4, xm + 1.4, y, y + 0.3, z - 1.4, z + 1.4, STEEL, material="metal")
        _box(b, xm - 0.7, xm + 0.7, y + 0.3, y + 2.7, z - 0.7, z + 0.7, STEEL, material="metal")
    _lay(b, (x0 - 5.4, x1 + 5.4, z0 - 6.0, z1 + 1.0), y + 0.04, CORAL, "lair_rug", 9.5, [_hatch("con1", 3.5)])
    # ---- the chairs, and the heads of department (Six has a chair of its own)
    seat = 0
    for k in range(7):
        z = z0 + 3.0 + k * 4.0
        for sx in (-1.0, 1.0):
            seat += 1
            if seat == 6:
                continue
            x = xm + sx * 5.9
            stamp(b, _high_chair(ORANGE if seat % 2 else "#e8502a"), x, z, y, 3 if sx > 0 else 1)
            b.box([xm + sx * 2.9, y + 3.14, z], [0.9, 0.04, 1.2], WHITE if seat % 2 else YELLOW, collide=False)
            if seat in (1, 3, 4, 7, 9, 10, 12, 13):
                rig(b, "lair_chief", x, y, z, -math.pi / 2.0 if sx > 0 else math.pi / 2.0, seed=seat, seat=1.9, top=3.1)
    rig(b, "lair_ejector", xm + 5.9, y, z0 + 3.0 + 2 * 4.0, -math.pi / 2.0, seat=1.9, top=3.1)
    # ---- the head of it: a white chair, the cat over it, the button
    stamp(b, _high_chair(WHITE, 7.4), xm, z0 - 3.4, y, 0)
    _box(b, xm - 1.2, xm + 1.2, y + 3.1, y + 3.4, z0 + 0.4, z0 + 1.4, BLACK)
    b.cyl([xm, y + 3.5, z0 + 0.9], [0.8, 0.2, 0.8], "#e8261e", collide=False)
    b.mark("console", xm - 3.6, y, z0 - 2.6, room="con")
    _sign(b, "z-", ZN + H, 39.0, y + 11.4, 11.0, 2.0, "THERE ARE NO BAD IDEAS, ONLY BAD HENCHMEN", TEAL_DARK, WHITE)
    # ---- the ring of light over the table, hung from the ceiling
    for q in ((xm - 6.0, xm + 6.0, z0 + 1.0, z0 + 3.0), (xm - 6.0, xm + 6.0, z1 - 3.0, z1 - 1.0), (xm - 9.0, xm - 7.0, z0 + 6.0, z1 - 6.0),
              (xm + 7.0, xm + 9.0, z0 + 6.0, z1 - 6.0)):
        _box(b, q[0], q[1], y + 13.0, y + 13.5, q[2], q[3], GUNMETAL, collide=False)
        _box(b, q[0] + 0.3, q[1] - 0.3, y + 12.8, y + 13.0, q[2] + 0.3, q[3] - 0.3, "#fff4d8", material="neon", collide=False)
    for sx in (-1.0, 1.0):
        for sz, z in ((-1.0, z0 + 4.0), (1.0, z1 - 4.0)):
            b.box([xm + sx * 7.0, y + 13.24, z], [2.0, 0.48, 5.4], GUNMETAL, r=[0.0, sx * sz * -0.86, 0.0], collide=False)
            b.box([xm + sx * 7.0, y + 12.9, z], [1.4, 0.2, 4.8], "#fff4d8", r=[0.0, sx * sz * -0.86, 0.0], material="neon", collide=False)
            b.cyl([xm + sx * 5.6, _mid(y + 13.5, C3), z - sz * 2.2], [0.2, C3 - y - 13.5, 0.2], STEEL, material="metal", collide=False)
    # ---- the map: the world, what is his already, what is Thursday's
    _box(b, 31.6, 57.8, y + 13.4, y + 26.6, ZN + H + 0.02, ZN + H + 0.5, GUNMETAL, collide=False)
    b.box([44.7, y + 20.0, ZN + H + 0.56], [25.4, 12.4, 0.12], "#0e2f3a", collide=False, decal="lair_world")
    rig(b, "lair_map", 44.7, y + 20.0, ZN + H + 0.66, w=25.4, h=12.4)
    # ---- the south wall: the Doctor, painted, looking at whoever moves
    _pic(b, "z+", ZH - H, 46.0, y + 19.4, 13.0, 14.0, "lair_doctor", YELLOW)
    rig(b, "lair_eyes", 46.0, y + 21.64, ZH - H - 0.16, math.pi)
    # ribs up the walls, leaning in like a bunker's
    for z in (-26.0, -16.0, 6.0, 14.0):
        b.box([X1 - 1.0, y + 22.2, z], [0.8, 10.4, 1.4], "#17585c", r=[0.0, 0.0, 0.2], collide=False)
    for x, z in ((35.0, 0.0), (35.0, 14.0), (57.0, 14.0), (56.0, -24.0)):
        _disc_light(b, x, C3, z, 4.0)
    # ---- the cat's walk: along the east wall a floor up, the train under it
    lo, hi = CANTEEN[2], CANTEEN[3]
    _lay(b, (58.8, X1, lo, hi), L3, "#a7a3a8", "lair_plate", 7.0)
    _glass_rail(b, "z", 59.0, lo, hi, L3, cap=PINK)
    _banner(b, "x+", X1, -8.0, L3 + 8.4, 1.4, "THE CAT WALK", PINK, WHITE)
    for z in (-24.0, -10.0, 4.0):
        _box(b, 58.8, X1, L3 - SL - 0.7, L3 - SL, z - 0.4, z + 0.4, STEEL_DARK)
    _planter(b, 33.0, 15.0, y, 3.4, 3.4, 2.4, ORANGE, 1.5, 8)
    _planter(b, 63.4, 14.6, y, 3.4, 3.4, 2.4, ORANGE, 1.5, 8)


# =============================================================== the armoury
def _armoury(b: ArenaArea) -> None:
    """Everything a gentleman might leave in a cloakroom, loaded."""
    y = L2
    # ---- the cases, three and three, and what is in them
    spots = [(38.6, -46.6), (49.4, -46.6), (38.6, -55.0), (49.4, -55.0)]
    names = ["PEN. DO NOT CLICK", "BOWLER: MIND THE BRIM", "SHOE. IT IS FOR YOU-HOO", "TOOTHPASTE, STRONG"]
    for k, (x, z) in enumerate(spots):
        stamp(b, _case(4.4, 3.4, 2.8, 3.4, WHITE), x, z, y)
        b.box([x, y + 1.6, z + 1.74], [4.0, 1.0, 0.08], WHITE, collide=False, decal=sign_decal(names[k], TEAL_DARK, WHITE, 4.0))
        b.box([x, y + 1.6, z - 1.74], [4.0, 1.0, 0.08], WHITE, r=[0.0, math.pi, 0.0], collide=False, decal=sign_decal(names[k], TEAL_DARK, WHITE, 4.0))
        _box(b, x - 1.8, x + 1.8, y + 2.86, y + 2.9, z - 1.3, z + 1.3, AQUA, material="neon", collide=False)
        rig(b, "lair_gadget", x, y + 4.3, z, what=("pen", "bowler", "shoe", "paste")[k], seed=k)
        _disc_light(b, x, C2, z, 2.2, "#e8fbff")
    # ---- umbrellas along the wall, each with a trigger
    x0_ = NE[0]
    _box(b, x0_, x0_ + 0.5, y + 3.0, y + 3.4, -64.0, -46.0, WALNUT)
    _box(b, x0_, x0_ + 0.5, y + 7.0, y + 7.4, -64.0, -46.0, WALNUT)
    for k in range(9):
        z = -63.0 + k * 2.0
        c = (BLACK, CORAL, TEAL)[k % 3]
        b.cyl([x0_ + 0.8, y + 5.2, z], [0.6, 5.6, 0.6], c, collide=False)
        b.cone([x0_ + 0.8, y + 8.4, z], [0.3, 0.9, 0.3], STEEL, material="metal", collide=False)
        b.box([x0_ + 0.95, y + 2.3, z], [0.7, 0.3, 0.3], WALNUT, collide=False)
        b.box([x0_ + 0.8, y + 2.6, z], [0.2, 0.7, 0.2], WALNUT, collide=False)
    # ---- the range: a counter, three lanes, the targets coming and going
    _box(b, 57.6, X1, y, y + 3.0, -44.6, -43.2, WHITE)
    _box(b, 57.4, X1, y + 3.0, y + 3.3, -44.8, -43.0, ORANGE)
    _box(b, 57.2, 57.6, y, y + 8.0, -67.9, -43.2, "#d8e4ec")
    for x in (60.4, 63.2):
        _box(b, x - 0.1, x + 0.1, y, y + 5.4, -46.6, -44.6, STEEL, material="metal")
    _box(b, 57.6, X1, y, y + 10.0, Z0 + 0.05, Z0 + 1.2, "#8a5a3c")
    _lay(b, (57.6, X1, Z0 + 1.2, -44.8), y + 0.04, "#7b8a96", "lair_plate", 8.0)
    rig(b, "lair_targets", 61.8, y, -56.0, near=7.0, far=-9.4, lanes=[-2.8, 0.0, 2.8])
    # ---- the jet pack, and who has drawn the short straw
    x, z = 38.0, -62.6
    b.cyl([x, y + 0.3, z], [7.6, 0.6, 7.6], YELLOW)
    b.cyl([x, y + 0.63, z], [6.4, 0.08, 6.4], BLACK, collide=False)
    rig(b, "lair_jetpack", x, y + 0.7, z, h=5.6)
    _sign(b, "z-", Z0, 38.0, y + 10.6, 9.0, 1.7, "JET PACK. MIND YOUR HEAD", YELLOW, BLACK)
    for x2 in (47.0, 52.0):
        _pic(b, "z-", Z0, x2, y + 6.4, 4.0, 5.0, "lair_target", STEEL)
    for x2, z2 in ((36.0, -38.0), (47.0, -40.0), (58.0, -38.6)):
        _disc_light(b, x2, C2, z2, 3.4)
    _planter(b, 63.8, -36.6, y, 3.0, 3.0, 2.0, TEAL)


# ============================================================ the Twist Club
def _club(b: ArenaArea) -> None:
    """Sixteen floor tiles that light up, a band by the window, a barman, and
    the only room in the lair with nothing under the floor."""
    y = L2
    _box(b, -9.6, 9.6, y, y + 0.5, 29.4, 42.4, BLACK)
    for q in ((-9.8, 9.8, 29.2, 29.4), (-9.8, 9.8, 42.4, 42.6), (-9.8, -9.6, 29.4, 42.4), (9.6, 9.8, 29.4, 42.4)):
        _box(b, q[0], q[1], y, y + 0.54, q[2], q[3], STEEL, material="metal")
    rig(b, "lair_floor", 0.0, y + 0.5, 35.9, w=19.0, d=12.8, nx=9, nz=6)
    rig(b, "lair_mirrorball", 0.0, C2 - 3.0, 35.9)
    b.cyl([0.0, C2 - 0.9, 35.9], [0.2, 1.9, 0.2], STEEL, material="metal", collide=False)
    for k, (x, z) in enumerate(((-6.0, 32.4), (-1.6, 39.4), (3.6, 33.0), (6.6, 38.6), (-5.6, 38.0))):
        rig(b, "lair_dancer", x, y + 0.5, z, k * 1.3, seed=k)
    # ---- the band
    _box(b, -28.6, -13.0, y, y + 1.2, 41.0, Z1 - 0.05, "#5a2f6e")
    _box(b, -28.6, -13.0, y + 0.9, y + 1.24, 40.9, 41.0, YELLOW, material="neon", collide=False)
    _flight(b, "z", 38.6, 41.0, -16.4, -13.0, y, y + 1.2, "#5a2f6e", "", rise=0.7, base=y)
    for x, thing, hat in ((-26.4, "bass", 1), (-22.8, "trumpet", 2), (-15.8, "sax", 3)):
        rig(b, "lair_npc", x, y + 1.2, 43.4, math.pi, act="play", thing=thing, look="musician", seed=hat)
    b.cyl([-19.4, y + 2.3, 43.2], [2.2, 2.2, 2.2], CORAL)
    b.cyl([-19.4, y + 3.42, 43.2], [2.24, 0.08, 2.24], WHITE, collide=False)
    b.cyl([-20.9, y + 2.0, 42.9], [1.3, 1.6, 1.3], CORAL)
    rig(b, "lair_npc", -19.4, y + 1.2, 44.9, math.pi, act="play", thing="drum", look="musician", top=2.3, seed=9)
    _banner(b, "z+", Z1, -21.0, y + 12.4, 0.9, "THE FALLING GUESTS", YELLOW, BLACK)
    # ---- the bar
    _box(b, 14.0, 27.0, y, y + 3.4, 40.6, 42.2, WALNUT)
    _box(b, 13.8, 27.2, y + 3.4, y + 3.7, 40.3, 42.4, WHITE)
    for k in range(4):
        b.box([15.7 + k * 3.2, y + 1.7, 40.56], [2.6, 2.6, 0.08], WHITE, r=[0.0, math.pi, 0.0], collide=False, decal="lair_circle")
        stamp(b, _stool((ORANGE, TEAL)[k % 2]), 15.8 + k * 3.1, 38.8, y)
    rig(b, "lair_npc", 18.0, y, 43.8, math.pi, act="shake", look="barman", top=3.7, seed=2)
    _box(b, 28.2, 29.55, y, y + 8.4, 38.9, Z1 - 0.05, WALNUT_DARK)
    b.box([28.14, y + 5.0, 42.4], [6.6, 6.2, 0.08], WHITE, r=[0.0, -math.pi / 2.0, 0.0], collide=False, decal="lair_bottles")
    # ---- round the floor: little tables, bubble lamps
    for x, z in ((-13.6, 30.0), (13.8, 30.4), (-14.0, 36.6), (14.4, 35.6)):
        stamp(b, _tulip_table(3.0, 2.8, WHITE), x, z, y)
        b.sphere([x, y + 3.3, z], [0.9, 0.9, 0.9], PINK, material="neon", collide=False)
    for sx in (-1.0, 1.0):
        stamp(b, _low_sofa(4.6, "#ff5fa2"), sx * 24.8, 28.4, y, 0)
        _supergraphic(b, "z-", ZS + H, sx * 25.0, y + 8.2, 2, 6.4)
    for k, (x, z) in enumerate(((-24.0, 31.0), (24.0, 31.0), (-24.0, 38.0), (22.0, 38.0), (-14.0, 44.4), (0.0, 28.0))):
        _globe(b, x, C2, z, 2.6 + (k % 3) * 0.7, 2.0, (PINK, YELLOW, AQUA)[k % 3])


# ============================================================== Phase Two
def _phase_two(b: ArenaArea) -> None:
    """Where the next one is being planned.  The lair is only Phase One."""
    y = L3
    # ---- the model: this volcano, on a table, with a table in it
    x, z = -56.0, -21.0
    _box(b, x - 6.6, x + 6.6, y, y + 2.6, z - 5.6, z + 5.6, WALNUT)
    _box(b, x - 7.0, x + 7.0, y + 2.6, y + 3.0, z - 6.0, z + 6.0, "#58c8d8")
    for k, (w, h) in enumerate(((10.0, 0.9), (8.2, 1.0), (6.6, 1.0), (5.2, 1.0))):
        top = y + 3.0 + 0.95 * (k + 1)
        for q in carve((x - w / 2, x + w / 2, z - w * 0.44, z + w * 0.44), [(x - 1.5, x + 1.5, z - 1.5, z + 1.5)]):
            _box(b, q[0], q[1], top - h, top, q[2], q[3], (LEAF, "#7d5152", "#74494f", "#8c5a5a")[k])
    _box(b, x - 1.5, x + 1.5, y + 3.0, y + 3.3, z - 1.5, z + 1.5, AQUA, material="neon", collide=False)
    rig(b, "lair_model", x, y + 3.3, z)
    for k in range(3):
        _box(b, x - 1.9 + k * 1.3, x - 1.0 + k * 1.3, y + 6.0 - k * 0.95 - 0.12, y + 6.06 - k * 0.95 + 0.0, z + 2.3 + k * 0.62, z + 2.9 + k * 0.7, WHITE, collide=False)
    _glass_rail(b, "x", z + 7.4, x - 7.4, x + 7.4, y, cap=TEAL, tall=2.6)
    _sign(b, "x-", X0, -21.0, y + 10.4, 11.0, 1.8, "PHASE ONE: HOUSEWARMING", TEAL, WHITE)
    # ---- the plans on the wall: other people's houses, improved
    for k, dec in enumerate(("lair_plan1", "lair_plan2", "lair_plan3")):
        u = -62.6 + 0.0 if k == 0 else (-55.6 if k == 1 else -37.4)
        _pic(b, "z-", ZN + H, u, y + 7.0, 6.6, 7.0, dec, WHITE)
    # ---- drawing tables, stools, rolled plans in a bin
    for x2, z2 in ((-40.0, -12.2), (-34.0, -28.6)):
        _box(b, x2 - 3.0, x2 + 3.0, y + 2.8, y + 3.1, z2 - 1.8, z2 + 1.8, WHITE)
        for dx in (-2.6, 2.6):
            _box(b, x2 + dx - 0.2, x2 + dx + 0.2, y, y + 2.8, z2 - 1.4, z2 + 1.4, STEEL, material="metal")
        _box(b, x2 - 2.4, x2 + 1.6, y + 3.1, y + 3.14, z2 - 1.3, z2 + 1.2, "#2f6fc4", collide=False)
        stamp(b, _stool(ORANGE, 2.4), x2, z2 + 2.9, y)
    rig(b, "lair_npc", -34.0, y, -31.6, 0.0, act="work", style="write", look="scientist", top=3.1, seed=3)
    b.cyl([-37.6, y + 1.2, -9.8], [2.0, 2.4, 2.0], WHITE)
    for k in range(4):
        b.cyl([-38.0 + (k % 2) * 0.7, y + 2.7, -10.1 + (k // 2) * 0.6], [0.4, 2.6, 0.4], "#e8eefa" if k % 2 else "#2f6fc4", collide=False)
    # ---- overhead: what will fly there, on strings
    rig(b, "lair_mobile", -46.0, C3, -21.0)
    for x2, z2 in ((-38.0, -21.0), (-61.0, -30.0), (-61.0, -11.0), (-46.0, -30.6)):
        _disc_light(b, x2, C3, z2, 3.2)
    _pic(b, "z+", -8.0 - H, -57.0, y + 7.0, 9.0, 5.0, "lair_moonbase", STEEL)


# ======================================================= the Doctor's bedroom
def _bedroom(b: ArenaArea) -> None:
    """A round bed, a sunset that never sets, forty identical polo necks."""
    y = L3
    x, z = -55.0, 6.6
    # ---- the sun: a great lamp behind the bed, and beside it the way out
    b.cyl([X0 + 0.16, y + 6.6, 7.4], [12.0, 0.2, 12.0], YELLOW, r=[0.0, 0.0, math.pi / 2.0], material="neon", collide=False)
    b.cyl([X0 + 0.12, y + 6.6, 7.4], [12.9, 0.16, 12.9], WALNUT_DARK, r=[0.0, 0.0, math.pi / 2.0], collide=False)
    rig(b, "lair_sun", X0 + 0.34, y + 6.6, 7.4, math.pi / 2.0, r=6.0)
    # ---- the bed: round, on a round step, under a round mirror
    for hw, a, c in _disc_rows(8.4):
        for lo, hi in ((z + a, z + c), (z - c, z - a)):
            _box(b, x - hw, x + hw, y, y + 0.8, lo, hi, WALNUT)
            covering(b, (x - hw + 0.3, x + hw - 0.3, lo, hi), y + 0.8, "#fdf9f0")
    b.cyl([x, y + 1.6, z], [10.6, 1.6, 10.6], CORAL)
    b.cyl([x, y + 2.6, z], [10.2, 0.6, 10.2], "#fdf4ee")
    b.cyl([x + 1.2, y + 2.97, z], [7.6, 0.14, 8.4], ORANGE)
    for dz in (-1.9, 1.9):
        _box(b, x - 4.0, x - 2.2, y + 2.9, y + 3.6, z + dz - 1.4, z + dz + 1.4, WHITE)
    _box(b, x - 5.9, x - 5.3, y + 0.8, y + 5.0, z - 3.6, z + 3.6, WALNUT)
    b.cyl([x, C3 - 0.15, z], [12.0, 0.26, 12.0], STEEL, material="metal", collide=False)
    b.cyl([x, C3 - 0.34, z], [10.8, 0.12, 10.8], "#cfeef6", material="metal", collide=False)
    b.cyl([x, C3 - 0.42, z], [2.0, 0.1, 2.0], WARM, material="neon", collide=False)
    # ---- the wardrobe: one polo neck, forty times
    _box(b, -52.0, -40.0, y, y + 9.4, ZH - H - 2.6, ZH - H, WALNUT)
    for k in range(9):
        b.box([-51.0 + k * 1.25, y + 5.0, ZH - H - 2.66], [1.0, 5.4, 0.1], BLACK if k != 6 else CORAL, collide=False)
        b.box([-51.0 + k * 1.25, y + 7.9, ZH - H - 2.66], [0.5, 0.5, 0.1], BLACK if k != 6 else CORAL, collide=False)
    _box(b, -52.1, -39.9, y + 8.2, y + 8.4, ZH - H - 2.8, ZH - H - 2.6, STEEL, material="metal")
    # ---- a dressing table with a spare eye patch, a television, a rug
    _box(b, -35.6, W_IN, y, y + 2.8, -5.8, 0.4, WHITE)
    _pic(b, "x+", W_IN, -2.8, y + 6.0, 5.4, 4.4, "lair_mirror", YELLOW)
    b.cyl([-32.4, y + 2.9, -4.6], [0.9, 0.2, 0.9], BLACK, collide=False)
    for dz in (-3.4, 1.8):
        b.cyl([-32.0, y + 3.5, -2.4 + dz * 0.8], [0.7, 1.4, 0.7], (AQUA, PINK)[dz > 0], collide=False)
    stamp(b, _tulip_chair("#8e2f4f"), -37.4, -2.6, y, 1)
    b.box([-42.0, y + 1.6, 5.4], [2.0, 3.2, 3.6], WHITE)
    b.box([-42.0, y + 4.6, 5.4], [2.4, 2.8, 3.8], ORANGE)
    b.box([-43.24, y + 4.6, 5.4], [3.0, 2.0, 0.08], WHITE, r=[0.0, -math.pi / 2.0, 0.0], collide=False, decal="lair_testcard")
    b.cyl([-42.0, y + 6.5, 5.4], [0.1, 1.0, 0.1], STEEL, material="metal", collide=False)
    _pic(b, "z-", -8.0 + H, -56.0, y + 7.6, 6.0, 7.0, "lair_doctor", YELLOW)
    for k in range(3):
        _pic(b, "x+", W_IN, 12.4 + k * 2.0 - 0.6, y + 7.4 - (k % 2) * 0.9, 1.6, 2.0, "lair_catframe", YELLOW)
    for x2, z2 in ((-37.0, 12.0), (-64.0, 16.0)):
        _globe(b, x2, C3, z2, 3.0, 2.2, "#ffc89a")
    _planter(b, -63.4, 14.4, y, 2.8, 2.8, 2.0, WHITE)
    # what hangs over the way to the secret stair: a curtain of beads
    rig(b, "lair_beads", X0 - 0.4, y + 8.9, _mid(SECRET_OUT[2], SECRET_OUT[3]), math.pi / 2.0, w=SECRET_OUT[3] - SECRET_OUT[2], h=8.7)
    # the shaft itself: a lamp at each end, somebody's initials
    x0, x1, z0, z1 = SECRET
    for yy, zz in ((L2 + 9.0, -30.0), (L2 + 14.0, -19.0), (L3 + 9.0, -4.4)):
        _box(b, x0, x0 + 0.12, yy - 0.6, yy + 0.6, zz - 1.2, zz + 1.2, WARM, material="neon", collide=False)
    b.box([x0 + 0.06, L2 + 6.4, -21.0], [6.0, 2.4, 0.1], ROCK, r=[0.0, math.pi / 2.0, 0.0], collide=False,
          decal=sign_decal("NOT A SECRET STAIR", ROCK, "#ffd9b0", 2.5))
    b.landmarks.append({"p": b.at(-72.5, L2, -18.0), "name": "the secret stair"})


# ==================================================================== the spa
def _spa(b: ArenaArea) -> None:
    """A pool with a glass bottom, and what swims under the glass."""
    y = L3
    x0, x1, z0, z1 = SPA
    _box(b, x0, x1, y - 0.36, y - 0.26, z0, z1, "#5fe0ea", material="glass", alpha=0.35, collide=False)
    for q in ((x0 - 0.9, x1 + 0.9, z0 - 0.9, z0 - 0.02), (x0 - 0.9, x1 + 0.9, z1 + 0.02, z1 + 0.9), (x0 - 0.9, x0 - 0.02, z0, z1), (x1 + 0.02, x1 + 0.9, z0, z1)):
        _box(b, q[0], q[1], y, y + 0.07, q[2], q[3], TEAL, collide=False)
    for q in ((x0, x0 + 0.05, z0 + 0.2, z1 - 0.2), (x1 - 0.05, x1, z0 + 0.2, z1 - 0.2)):
        _box(b, q[0], q[1], y - 1.3, y - 0.9, q[2], q[3], WHITE, material="neon", collide=False)
    rig(b, "lair_pool", _mid(x0, x1), y - 0.24, _mid(z0, z1), w=x1 - x0, d=z1 - z0)
    for k, (x, z, q) in enumerate(((-62.8, -60.0, 1), (-62.8, -54.0, 1), (-62.8, -48.0, 1), (-54.0, -65.4, 0), (-46.0, -65.4, 0))):
        stamp(b, _lounger((WHITE, ORANGE)[k % 2]), x, z, y, q)
        if k in (1, 4):
            rig(b, "lair_npc", x, y, z, q * math.pi / 2.0, act="sit", look="none", seat=1.2, hold="coupe", seed=k)
    # the cabinet of steam, a gong, a tub of towels, the cat's own diving board
    _box(b, -35.4, W_IN, y, y + 7.6, -67.6, -60.0, WALNUT)
    _box(b, -35.6, W_IN, y + 7.6, y + 8.0, -67.7, -59.8, WALNUT_DARK)
    b.box([-35.46, y + 4.0, -63.8], [4.4, 6.6, 0.1], WHITE, r=[0.0, -math.pi / 2.0, 0.0], collide=False, decal="lair_sauna")
    rig(b, "wd_smoke", -33.0, y + 8.0, -63.8, n=5, rise=4.0, spread=0.9, size=1.0)
    b.cyl([-32.6, y + 5.0, -53.0], [5.0, 0.3, 5.0], YELLOW, r=[0.0, 0.0, math.pi / 2.0], material="metal", collide=False)
    _box(b, -33.0, -32.2, y, y + 8.4, -56.2, -55.6, WALNUT_DARK)
    _box(b, -33.0, -32.2, y, y + 8.4, -50.4, -49.8, WALNUT_DARK)
    _box(b, -33.2, -32.0, y + 8.4, y + 9.0, -56.6, -49.4, WALNUT_DARK)
    _box(b, -49.0, -47.0, y + 0.07, y + 0.4, -43.98, -41.4, WHITE)
    _box(b, -48.8, -47.2, y + 0.4, y + 0.6, -46.6, -41.6, CORAL)
    _hung_sign(b, "x", -48.0, C3, -40.4, 10.0, 1.6, 2.0, "THE GLASS IS QUITE THICK", TEAL, WHITE)
    for k in range(4):
        b.box([-64.4, y + 0.5 + k * 0.42, -39.0], [2.2, 0.4, 2.8], (WHITE, ORANGE, WHITE, TEAL)[k])
    _planter(b, -63.6, -65.4, y, 3.4, 3.4, 2.2, WHITE, 1.6, 8)
    _planter(b, -37.0, -65.6, y, 3.0, 3.0, 2.2, WHITE, 1.4, 7)
    _planter(b, -33.0, -36.8, y, 3.0, 3.0, 2.2, ORANGE, 1.4, 7)
    _pic(b, "x-", X0, -54.0, y + 9.4, 12.0, 4.6, "lair_swimmers", WHITE)
    for x, z in ((-55.0, -58.0), (-41.0, -58.0), (-55.0, -48.0), (-41.0, -48.0), (-48.0, -38.0)):
        _globe(b, x, C3, z, 2.8, 2.0, "#dffcff")


# ============================================================ the organ loft
def _loft(b: ArenaArea) -> None:
    """Every volcano has one.  The pipes let the rocket's steam out, which is
    why the launch is always late: the Doctor will not stop in the middle."""
    y = L3
    zb = LOFT[2]
    _box(b, -12.0, 12.0, y, y + 0.7, zb + 0.05, -45.0, "#40305c")
    _box(b, -10.6, 10.6, y + 0.7, y + 1.4, zb + 0.05, -46.4, "#4b386c")
    for q, yy in (((-12.0, 12.0, -45.04, -45.0), y + 0.35), ((-10.6, 10.6, -46.44, -46.4), y + 1.05)):
        _box(b, q[0], q[1], yy - 0.1, yy + 0.1, q[2] + 0.04, q[3] + 0.06, ORANGE, material="neon", collide=False)
    y1 = y + 1.4
    # ---- the pipes: a stave of steel, tallest in the middle
    for k in range(-9, 10):
        a = abs(k)
        h = 10.2 - a * 0.62 + (0.5 if k % 2 else 0.0)
        base = y1 if a <= 5 else (y + 0.7 if a <= 6 else y)
        x = k * 1.86
        b.cyl([x, base + h / 2.0 + 0.4, zb + 1.2], [1.4, h, 1.4], STEEL if k % 3 else YELLOW, material="metal")
        b.cone([x, base + 0.5, zb + 1.2], [1.5, 1.0, 1.5], GUNMETAL, material="metal", collide=False)
        b.box([x, base + 2.2, zb + 1.86], [0.7, 0.5, 0.1], BLACK, collide=False)
    # ---- the console: three manuals, curved like a dashboard
    _box(b, -3.6, 3.6, y1, y1 + 3.0, zb + 2.6, zb + 4.2, WHITE)
    _box(b, -3.8, 3.8, y1 + 3.0, y1 + 5.2, zb + 2.6, zb + 3.3, WHITE)
    for k in range(3):
        _box(b, -2.9, 2.9, y1 + 2.4 + k * 0.5, y1 + 2.6 + k * 0.5, zb + 4.2 - k * 0.0, zb + 5.0 - k * 0.28, "#fdfaf0")
    b.box([0.0, y1 + 4.3, zb + 3.34], [6.8, 1.5, 0.1], BLACK, collide=False, decal="lair_buttons")
    for sx in (-1.0, 1.0):
        _side(b, sx, (3.9, 6.6, zb + 2.6, zb + 4.6), y1, y1 + 3.4, WHITE)
        b.box([sx * 5.2, y1 + 3.45, zb + 3.6], [2.5, 0.1, 1.8], BLACK, collide=False, decal="lair_buttons")["dw"] = 1
    rig(b, "lair_organist", 0.0, y1, zb + 6.8, math.pi, seat=1.6, top=2.9)
    rig(b, "lair_pipes", 0.0, y1 + 10.4, zb + 1.2, n=9, gap=1.86)
    # ---- somewhere to sit and be played at
    for sx in (-1.0, 1.0):
        for z in (-42.0, -38.0):
            stamp(b, _low_sofa(6.0, ("#ff5a3c", "#8a5ad8")[z > -40.0]), sx * 20.4, z, y, 2)
        _planter(b, sx * 27.4, -50.0, y, 3.2, 3.2, 2.2, YELLOW, 1.5, 8)
        _pic(b, "x-" if sx < 0 else "x+", sx * 29.6, -37.4, y + 7.6, 4.4, 5.4, "lair_catframe", YELLOW)
        _pic(b, "z-", zb, sx * 23.6, y + 7.6, 6.4, 6.4, "lair_sunburst", YELLOW)
    _banner(b, "z+", ZN - H, 0.0, y + 12.1, 1.0, "NO REQUESTS", YELLOW, BLACK)
    for x, z in ((-20.0, -46.0), (20.0, -46.0), (-20.0, -37.0), (20.0, -37.0), (0.0, -38.4)):
        _globe(b, x, C3, z, 2.6, 2.0, "#ffb3d9")


# ======================================================== the cat's bedroom
def _cats_room(b: ArenaArea) -> None:
    """Bigger than the Doctor's.  Everything in it is.  There is not one
    trapdoor in the floor: a notice says why."""
    y = L3
    x0, x1, z0, z1 = NE
    # ---- the four-poster, on two steps, under the family crest
    x, z = 47.0, -59.0
    _box(b, x - 9.6, x + 9.6, y, y + 0.9, z0 + 0.05, z + 8.4, WHITE)
    _box(b, x - 8.4, x + 8.4, y + 0.9, y + 1.8, z0 + 0.05, z + 7.2, PINK)
    _box(b, x - 6.4, x + 6.4, y + 1.8, y + 3.2, z0 + 0.6, z + 5.4, "#c2486e")
    b.add("rbox", [x, y + 3.9, z - 1.4], [12.6, 1.6, 13.0], "#fff6f4")
    for sx in (-1.0, 1.0):
        for zz in (z0 + 1.0, z + 5.0):
            b.cyl([x + sx * 6.6, y + 6.2, zz], [0.8, 8.8, 0.8], YELLOW, material="metal")
        b.add("rbox", [x + sx * 3.0, y + 5.1, z0 + 2.6], [5.0, 1.6, 2.6], (CORAL, TEAL)[sx > 0])
    _box(b, x - 7.2, x + 7.2, y + 10.6, y + 11.2, z0 + 0.4, z + 5.8, "#c2486e")
    for k in range(7):
        for zz in (z + 5.84,):
            b.add("ribbon", [x - 6.0 + k * 2.0, y + 9.9, zz], [1.9, 1.6, 0.3], (YELLOW, PINK)[k % 2], collide=False)
    _pic(b, "z-", z0, x, y + 8.0, 5.0, 5.0, "lair_crest", YELLOW)
    rig(b, "lair_cat", x, y + 4.7, z - 0.6, 0.4, pose="sleep", seed=2, s=1.25)
    # ---- the tower: posts wound in rope, a floor on each, up to the light
    tx, tz = 60.6, -62.4
    for k, (dx, dz, h) in enumerate(((0.0, 6.4, 3.4), (2.2, 0.8, 6.6), (-2.2, -1.4, 9.0))):
        b.cyl([tx + dx, y + h / 2.0, tz + dz], [2.0, h, 2.0], "#e0c08a")
        for j in range(int(h // 0.9)):
            b.cyl([tx + dx, y + 0.5 + j * 0.9, tz + dz], [2.12, 0.3, 2.12], "#c49a5c", collide=False)
        _box(b, tx + dx - 2.3, tx + dx + 2.3, y + h, y + h + 0.5, tz + dz - 2.3, tz + dz + 2.3, (PINK, AQUA, YELLOW)[k])
    rig(b, "lair_dangle", tx + 2.2, y + 6.4, tz + 0.8 + 1.9)
    # ---- toys: a ball of wool as big as a guest, a clockwork mouse on its
    # rounds, a bowl, a fountain that gives milk
    b.sphere([57.0, y + 2.7, -43.4], [5.6, 5.4, 5.6], CORAL)
    for k in range(4):
        b.add("torus", [57.0, y + 2.7, -43.4], [5.9, 0.9, 5.9], "#ff8a6a", r=[0.5 + k * 0.7, k * 0.9, 0.3], collide=False)
    rig(b, "lair_mouse", 40.0, y, -42.6, pts=[(34.0, y, -49.6), (34.0, y, -38.0), (52.0, y, -37.4), (52.4, y, -47.0), (38.0, y, -48.8)])
    b.cyl([35.4, y + 0.6, -57.4], [6.0, 1.2, 6.0], WHITE)
    b.cyl([35.4, y + 1.22, -57.4], [5.2, 0.1, 5.2], "#fffdf6", collide=False)
    b.cyl([35.4, y + 2.4, -57.4], [1.0, 2.6, 1.0], WHITE)
    b.add("bowl", [35.4, y + 4.2, -57.4], [3.4, 1.4, 3.4], WHITE, collide=False)
    rig(b, "lair_milk", 35.4, y + 4.9, -57.4)
    _box(b, x1 - 2.6, x1, y, y + 3.0, -50.0, -40.0, WHITE)
    for k in range(4):
        b.add("bowl", [x1 - 1.3, y + 3.5, -48.8 + k * 2.4], [1.7, 0.9, 1.7], (CORAL, TEAL, YELLOW, PINK)[k], collide=False)
    _banner(b, "x+", x1, -45.0, y + 6.0, 1.0, "BREAKFASTS 1 TO 4", WHITE, "#c2486e")
    _banner(b, "x+", x1, -45.0, y + 10.4, 1.5, "NO TRAPDOORS IN HERE. BY ORDER.", "#c2486e", WHITE)
    for k in range(3):
        _pic(b, "x-", x0, -64.4 + k * 5.0, y + 7.6, 3.8, 4.8, "lair_catframe", (YELLOW, STEEL, YELLOW)[k])
    _pic(b, "z+", z1, 40.0, y + 7.4, 9.0, 5.6, "lair_mice", WHITE)
    b.box([54.0, y + 0.9, z1 - 0.06], [1.2, 1.8, 0.12], WALNUT, collide=False)      # (the mouse's front door)
    b.sphere([54.4, y + 0.9, z1 - 0.14], [0.14, 0.14, 0.14], YELLOW, collide=False)
    for x2, z2 in ((37.0, -44.0), (47.0, -44.0), (61.0, -38.0), (37.0, -64.0)):
        _globe(b, x2, C3, z2, 2.4, 2.2, "#ffd9e6")


# ======================================================== the stolen wonders
def _wonders(b: ArenaArea) -> None:
    """The shrink ray's collection.  They will all be put back, says the
    notice, when somebody notices."""
    y = L3
    spots = [(-21.0, 30.6), (-9.0, 41.4), (9.0, 41.4), (21.0, 30.6), (-21.0, 41.0), (21.0, 41.0)]
    text = ["PARIS (ON LOAN)", "THE SPHINX'S NOSE", "ONE OF THE MANY", "PISA. IT CAME LIKE THAT", "HENGE, SOME OF", "THE BIG CLOCK"]
    for (x, z), t in zip(spots, text):
        stamp(b, _case(5.0, 5.0, 2.8, 6.4, WHITE), x, z, y)
        for turn, dx, dz in ((0.0, 0.0, 2.54), (math.pi, 0.0, -2.54), (math.pi / 2.0, 2.54, 0.0), (-math.pi / 2.0, -2.54, 0.0)):
            b.box([x + dx, y + 1.7, z + dz], [4.4, 1.0, 0.08], WHITE, r=[0.0, turn, 0.0], collide=False, decal=sign_decal(t, WHITE, "#7a2a3a", 4.4))
        _box(b, x - 2.1, x + 2.1, y + 2.86, y + 2.9, z - 2.1, z + 2.1, WARM, material="neon", collide=False)
        _disc_light(b, x, C3, z, 2.4)
    y0 = y + 2.9
    # an iron tower
    x, z = spots[0]
    for k, (w, h) in enumerate(((2.6, 1.0), (1.8, 1.2), (1.1, 1.5), (0.6, 1.6))):
        base = y0 + (0.0, 1.0, 2.2, 3.7)[k]
        for sx in (-1, 1):
            for sz in (-1, 1):
                b.box([x + sx * w * 0.42, base + h / 2.0, z + sz * w * 0.42], [0.3, h, 0.3], "#9a6a4a", collide=False)
        b.box([x, base + h, z], [w * 0.95, 0.16, w * 0.95], "#b07c56", collide=False)
    b.box([x, y0 + 5.6, z], [0.14, 0.7, 0.14], "#9a6a4a", collide=False)
    # a nose
    x, z = spots[1]
    b.box([x, y0 + 1.2, z], [2.4, 2.4, 1.8], "#d8b478", collide=False)
    b.box([x, y0 + 2.8, z - 0.2], [1.6, 0.9, 1.3], "#e2c088", collide=False)
    for sx in (-1, 1):
        b.box([x + sx * 0.7, y0 + 0.5, z + 0.92], [0.6, 0.6, 0.06], "#8a6a3c", collide=False)
    # a face off an island
    x, z = spots[2]
    b.box([x, y0 + 1.9, z], [1.9, 3.8, 1.7], "#8a8f86", collide=False)
    b.box([x, y0 + 3.0, z + 0.9], [2.1, 0.5, 0.5], "#9aa096", collide=False)
    b.box([x, y0 + 2.1, z + 1.0], [0.6, 1.5, 0.6], "#9aa096", collide=False)
    b.box([x, y0 + 0.9, z + 0.9], [1.2, 0.3, 0.3], "#767b72", collide=False)
    # a tower that leans
    x, z = spots[3]
    for k in range(6):
        b.cyl([x - 0.5 + k * 0.2, y0 + 0.4 + k * 0.78, z], [1.9, 0.62, 1.9], "#f4eee0", collide=False)
        b.cyl([x - 0.42 + k * 0.2, y0 + 0.76 + k * 0.78, z], [2.2, 0.16, 2.2], "#d8cdb4", collide=False)
    # three of the stones
    x, z = spots[4]
    for dx in (-1.2, 1.2):
        b.box([x + dx, y0 + 1.3, z], [0.8, 2.6, 0.8], "#9aa0a0", collide=False)
    b.box([x, y0 + 2.9, z], [3.6, 0.6, 0.9], "#aab0ae", collide=False)
    # a clock
    x, z = spots[5]
    b.box([x, y0 + 1.9, z], [1.3, 3.8, 1.3], "#d8b070", collide=False)
    b.box([x, y0 + 4.2, z], [1.6, 1.0, 1.6], "#e6c890", collide=False)
    b.cone([x, y0 + 5.4, z], [1.6, 1.4, 1.6], "#5a7a6a", collide=False)
    for turn, dx, dz in ((0.0, 0.0, 0.83), (math.pi, 0.0, -0.83)):
        b.box([x + dx, y0 + 4.2, z + dz], [1.1, 0.9, 0.05], WHITE, r=[0.0, turn, 0.0], collide=False, decal="clockface")
    # ---- the ray that did it, in the middle of the room, still warm
    b.cyl([0.0, y + 0.3, 33.6], [5.0, 0.6, 5.0], GUNMETAL)
    b.cyl([0.0, y + 1.8, 33.6], [1.2, 2.6, 1.2], STEEL, material="metal")
    b.cyl([0.0, y + 0.64, 33.6], [4.0, 0.08, 4.0], AQUA, material="neon", collide=False)
    rig(b, "lair_shrinkray", 0.0, y + 3.4, 33.6)
    _hung_sign(b, "x", 0.0, C3, 30.0, 15.0, 1.9, 1.4, "THE STOLEN WONDERS. PLEASE DO NOT PUT BACK", "#7a2a3a", WHITE)
    for sx in (-1.0, 1.0):
        stamp(b, _low_sofa(6.0, CORAL), sx * 9.8, 34.6, y, 1 if sx > 0 else 3)
        _supergraphic(b, "z-", ZS + H, sx * 24.8, y + 7.6, 3, 6.4)


# ============================================================ the south face
def _terraces(b: ArenaArea) -> None:
    """The outside of the lair: three terraces and a railway station on the
    cliff, in the sunset, and stairs between them all."""
    def edge(x0: float, x1: float, z: float, top: float, thick: float, glow: str = WARM) -> None:
        _box(b, x0, x1, top - thick - 0.02, top - thick + 0.34, z, z + 0.12, glow, material="neon", alpha=0.97, collide=False)
    # ---- the landing (0): paving, the fountain, the Doctor's car
    _lay(b, (-52.0, 52.0, FACE, 68.0), L1, "#e8d6b4", "lair_paving", 10.4)
    _lay(b, (-18.0, -10.0, 68.0, 75.0), L1, "#e8d6b4", "lair_paving", 8.0)
    _glass_rail(b, "x", 67.8, -52.0, 52.0, L1, [(-18.0, -10.0)], cap=ORANGE)
    _glass_rail(b, "x", 74.8, -18.0, -10.0, L1, cap=ORANGE)
    _glass_rail(b, "z", -10.2, 68.0, 75.0, L1, cap=ORANGE)
    _banister(b, "x", 74.8, -38.0, -18.0, GF, L1, WHITE)
    ceiling(b, (-52.0, 52.0, FACE, 62.0), L2 - 1.2, WHITE)
    x, z = 0.0, 57.6
    for hw, a, c in _disc_rows(6.0):
        for lo, hi in ((z + a, z + c), (z - c, z - a)):
            _box(b, x - hw, x + hw, L1, 1.5, lo, hi, WHITE)
    for hw, a, c in _disc_rows(5.0):
        for lo, hi in ((z + a, z + c), (z - c, z - a)):
            covering(b, (x - hw, x + hw, lo, hi), 1.5, "#4fd6e2")
    b.cyl([x, 2.1, z], [2.6, 1.2, 2.6], WHITE)
    _statue_cat(b, x, 2.7, z)
    rig(b, "lair_fountain", x, 6.0, z)
    for sx in (-1.0, 1.0):
        for z2 in (50.0, 65.6):
            _planter(b, sx * 47.4, z2, L1, 5.4, 3.0, 2.2, WHITE, 1.5, 6)
        for x2 in (20.0, 32.0):
            b.cyl([sx * x2, 6.4, 61.2], [1.5, 12.8, 1.5], WHITE)
            b.add("flare", [sx * x2, 11.4, 61.2], [4.2, 2.8, 4.2], WHITE, collide=False)
        # torches of lava, on steel
        for x2 in (12.0, 26.0):
            b.cyl([sx * x2, 2.6, 66.4], [0.5, 5.2, 0.5], GUNMETAL, material="metal")
            b.add("bowl", [sx * x2, 5.6, 66.4], [2.0, 1.0, 2.0], GUNMETAL, material="metal")
            rig(b, "lair_torch", sx * x2, 6.0, 66.4, seed=int(x2 + sx))
    _car(b, 31.0, 54.6)
    _lay(b, (-3.0, 3.0, FACE, 51.0), L1 + 0.04, "#d8322e")
    for k, x2 in enumerate((-34.0, -30.4, -32.2)):
        _box(b, x2 - 1.6, x2 + 1.6, 0.0 if k < 2 else 2.4, 2.4 if k < 2 else 4.8, 50.4, 53.2, WALNUT)
        b.box([x2, (1.2 if k < 2 else 3.6), 53.24], [2.6, 1.6, 0.08], WHITE, collide=False, decal=sign_decal("BUBBLY", "#e9d9a8", "#5a3a22", 1.6))
    # ---- the palm terrace (14)
    _lay(b, (-52.0, 52.0, FACE, 62.0), L2, "#c08a58", "lair_deck", 9.0)
    _lay(b, (14.0, 22.0, 62.0, 68.0), L2, "#c08a58", "lair_deck", 8.0)
    edge(-52.0, 14.0, 62.0, L2, 1.2)
    edge(22.0, 52.0, 62.0, L2, 1.2)
    edge(-52.0, 52.0, 68.0, L1, 1.6, ORANGE)
    _glass_rail(b, "x", 61.8, -52.0, 52.0, L2, [(14.0, 22.0)], cap=TEAL)
    _glass_rail(b, "x", 67.8, 14.0, 22.0, L2, cap=TEAL)
    _glass_rail(b, "z", 14.2, 62.0, 67.6, L2, cap=TEAL)
    _banister(b, "x", 67.8, 42.0, 22.0, L1, L2, WHITE)
    for x2 in (-49.0, -36.0, -23.0, -9.0, 6.0, 30.0, 47.0):
        _planter(b, x2, 60.2, L2, 4.0, 2.6, 1.6, WHITE, 1.0, 5)
        _palm(b, x2, 60.2, L2 + 1.6, 14.0 + (abs(int(x2)) * 7) % 5, lean=0.4 if x2 < 0 else -0.4)
    # a pool of flamingos, knee deep
    px0, px1, pz0, pz1 = -48.0, -32.0, 51.0, 57.4
    for q in ((px0, px1, pz0, pz0 + 0.8), (px0, px1, pz1 - 0.8, pz1), (px0, px0 + 0.8, pz0 + 0.8, pz1 - 0.8), (px1 - 0.8, px1, pz0 + 0.8, pz1 - 0.8)):
        _box(b, q[0], q[1], L2, L2 + 0.9, q[2], q[3], WHITE)
    _lay(b, (px0 + 0.8, px1 - 0.8, pz0 + 0.8, pz1 - 0.8), L2 + 0.04, "#7fe4dc", "lair_aqua", 7.0)
    _box(b, px0 + 0.8, px1 - 0.8, L2 + 0.5, L2 + 0.56, pz0 + 0.8, pz1 - 0.8, "#58dce6", material="glass", alpha=0.45, collide=False)
    rig(b, "lair_flamingos", _mid(px0, px1), L2 + 0.1, _mid(pz0, pz1), pts=[(-45.0, L2 + 0.1, 53.0), (-41.0, L2 + 0.1, 55.2), (-36.0, L2 + 0.1, 53.4)])
    for k, x2 in enumerate((33.0, 39.6, 46.2)):
        stamp(b, _lounger((WHITE, ORANGE, TEAL)[k]), x2, 54.6, L2, 0)
        if k != 1:
            stamp(b, _parasol("lair_brolly%d" % (1 + k % 2), 8.6, 7.0), x2 + 2.6, 51.2, L2)
    rig(b, "lair_npc", 39.6, L2, 54.6, 0.0, act="sit", look="lady", seat=1.2, hold="coupe", seed=6)
    # ---- the balconies (29): the Doctor's to the west, the cat's to the east
    for x0, x1, cap, side in ((-52.0, -22.0, CORAL, 1), (22.0, 52.0, PINK, -1)):
        _lay(b, (x0, x1, FACE, 59.0), L3, "#f3ece0", "lair_terrazzo", 9.0)
        ceiling(b, (x0, x1, FACE, 59.0), L3 - SL, WHITE)
        edge(x0, x1, 59.0, L3, SL, (ORANGE, PINK)[side < 0])
        _glass_rail(b, "x", 58.8, x0, x1, L3, cap=cap)
        at = x1 - 0.2 if side > 0 else x0 + 0.2
        _glass_rail(b, "z", at, FACE, 58.6, L3, [] if side > 0 else [(FACE + 0.0, FACE + 6.9)], cap=cap)
    _banister(b, "x", 58.2, -44.0, -24.0, L3, L4, WHITE)
    stamp(b, _egg_chair(WHITE, "#8e2f4f"), -30.0, 55.4, L3, 0)
    stamp(b, _tulip_table(2.8, 2.4), -33.8, 55.6, L3)
    _box(b, 40.6, 48.6, L3, L3 + 1.2, 52.6, 57.0, PINK)
    b.add("rbox", [44.6, L3 + 1.6, 54.8], [7.6, 0.9, 4.0], "#fff6f4")
    b.cyl([31.0, L3 + 2.0, 55.4], [1.8, 4.0, 1.8], "#e0c08a")
    b.box([31.0, L3 + 4.2, 55.4], [4.4, 0.4, 4.4], PINK)
    _planter(b, -49.6, 56.6, L3, 3.0, 3.0, 2.0, WHITE)
    _planter(b, 50.0, 50.6, L3, 3.0, 3.0, 2.0, WHITE)
    # ---- the station (23): a platform between them, a roof like a gull
    _lay(b, (-12.0, 12.0, FACE, 54.0), STATION, "#f3ece0", "lair_terrazzo", 8.0)
    _box(b, -12.0, 12.0, STATION, STATION + 0.05, 54.0, 55.0, YELLOW, collide=False)
    edge(-12.0, 12.0, 55.0, STATION, 0.6, ORANGE)
    ceiling(b, (-12.0, 12.0, FACE, 55.0), STATION - 0.6, WHITE)
    _banister(b, "x", FACE + 6.6, -28.0, -12.0, L2, STATION, WHITE)
    _banister(b, "x", FACE + 6.6, 12.0, 22.0, STATION, L3, WHITE)
    for sx in (-1.0, 1.0):
        b.cyl([sx * 8.6, STATION + 5.4, 49.0], [0.9, 10.8, 0.9], ORANGE)
        b.box([sx * 6.8, STATION + 11.4, 50.8], [14.4, 0.5, 9.6], WHITE, r=[0.0, 0.0, sx * 0.16], collide=False)
        b.box([sx * 6.8, STATION + 11.1, 50.8], [13.6, 0.12, 8.8], ORANGE, r=[0.0, 0.0, sx * 0.16], collide=False)
    _pic(b, "z-", FACE, 0.0, STATION + 3.6, 11.0, 2.2, sign_decal("MORROW CENTRAL", TEAL, WHITE, 5.0), WHITE)
    stamp(b, fx.bench(7.0, ORANGE, STEEL_DARK), -6.0, 48.4, STATION, 0)
    rig(b, "lair_passenger", 5.0, STATION, 51.6, 0.0, seed=2)
    b.box([10.0, STATION + 3.4, FACE + 0.05], [2.6, 3.6, 0.1], WHITE, collide=False, decal="lair_routes")
    # ---- the front of the lip: whose house it is
    _box(b, -14.0, 46.0, L4 - 3.0, L4 - SL, 51.3, 52.0, WHITE, collide=False)
    letters(b, 15.0, L4 - 1.9, 52.0, "DOCTOR MORROW", 1.9, WHITE, ORANGE, "z+", 0.2)
    _box(b, -14.0, 46.0, L4 - 3.1, L4 - 3.0, 51.2, 52.1, ORANGE, material="neon", collide=False)
    # ---- the monorail's beam, hung under it all
    _beam(b)


def _statue_cat(b: ArenaArea, x: float, y: float, z: float, c: str = "#f4efe6", s: float = 1.0) -> None:
    """The cat, sitting, in marble (boxes, like the cat)."""
    for p, size in (((0.0, 1.2, 0.0), (1.7, 2.4, 1.9)), ((0.0, 0.48, 0.4), (2.1, 1.0, 2.2)), ((0.0, 3.1, 0.35), (1.7, 1.5, 1.5)),
                    ((0.0, 2.8, 1.2), (0.8, 0.6, 0.4)), ((-0.55, 4.05, 0.3), (0.5, 0.6, 0.4)), ((0.55, 4.05, 0.3), (0.5, 0.6, 0.4)),
                    ((-0.5, 0.7, 1.1), (0.5, 1.4, 0.5)), ((0.5, 0.7, 1.1), (0.5, 1.4, 0.5)), ((1.3, 0.3, -0.6), (0.5, 0.5, 2.0))):
        b.box([x + p[0] * s, y + p[1] * s, z + p[2] * s], [v * s for v in size], c)


def _car(b: ArenaArea, x: float, z: float) -> None:
    """The Doctor's runabout: white, low, more buttons than seats."""
    for x0, x1, y0, y1, z0, z1, c in ((-6.4, 6.4, 0.9, 2.5, -2.6, 2.6, WHITE), (-2.6, 2.4, 2.5, 2.9, -2.3, 2.3, CORAL),
                                      (-2.6, -1.9, 2.9, 4.0, -2.2, 2.2, CORAL)):
        _box(b, x + x0, x + x1, y0, y1, z + z0, z + z1, c)
    _box(b, x + 2.2, x + 2.5, 2.5, 4.1, z - 2.2, z + 2.2, GLASS, material="glass", alpha=0.45)
    for sx in (-4.2, 4.2):
        for sz in (-2.7, 2.7):
            b.cyl([x + sx, 1.1, z + sz], [2.2, 0.7, 2.2], BLACK, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
            b.cyl([x + sx, 1.1, z + sz + (0.38 if sz > 0 else -0.38)], [1.2, 0.1, 1.2], STEEL, r=[math.pi / 2.0, 0.0, 0.0], material="metal", collide=False)
    for sz in (-1.7, 1.7):
        b.cyl([x + 6.44, 1.8, z + sz], [0.9, 0.12, 0.9], WARM, r=[0.0, 0.0, math.pi / 2.0], material="neon", collide=False)
    b.box([x + 6.44, 1.2, z], [2.4, 0.5, 0.08], YELLOW, r=[0.0, math.pi / 2.0, 0.0], collide=False, decal=sign_decal("PURR 1", YELLOW, BLACK, 4.4))


RAIL_Y = C2 - 0.42                      # the monorail's beam, centre
RAIL_X, RAIL_N, RAIL_S, RAIL_R = 61.0, -19.0, 57.0, 9.0


def _beam(b: ArenaArea) -> None:
    """The track the train hangs from: straight runs and four bends, its
    brackets, and what holds it up over the throat."""
    c, w = ORANGE, 1.0
    r = RAIL_R
    for x0, x1, z in ((-RAIL_X + r, RAIL_X - r, RAIL_N), (-RAIL_X + r, RAIL_X - r, RAIL_S)):
        for a, e in (((x0, XW - H), (XW + H, XE - H), (XE + H, x1)) if z == RAIL_N else ((x0, x1),)):
            _box(b, a, e, RAIL_Y - 0.4, RAIL_Y + 0.4, z - w / 2, z + w / 2, c, collide=False)
    for x in (-RAIL_X, RAIL_X):
        for a, e in ((RAIL_N + r, ZH - H), (ZH + H, Z1), (FACE, RAIL_S - r)):
            _box(b, x - w / 2, x + w / 2, RAIL_Y - 0.4, RAIL_Y + 0.4, a, e, c, collide=False)
    for cx, cz, a0 in ((-RAIL_X + r, RAIL_N + r, math.pi), (RAIL_X - r, RAIL_N + r, math.pi / 2.0),
                       (RAIL_X - r, RAIL_S - r, 0.0), (-RAIL_X + r, RAIL_S - r, -math.pi / 2.0)):
        n = 6
        for k in range(n):
            a = a0 + (k + 0.5) * (math.pi / 2.0) / n
            b.box([cx + math.sin(a) * r, RAIL_Y, cz + math.cos(a) * r], [w, 0.78, r * math.pi / 2.0 / n + 0.35], c,
                  r=[0.0, a + math.pi / 2.0, 0.0], collide=False)
    # over the gap between the balconies: a gantry from the station roof
    for x in (-21.6, 21.6):
        _box(b, x - 0.4, x + 0.4, RAIL_Y + 0.4, RAIL_Y + 1.2, 55.0, 57.6, STEEL_DARK, collide=False)
    _box(b, -22.0, 22.0, RAIL_Y + 0.4, RAIL_Y + 1.0, 56.6, 57.4, STEEL_DARK, collide=False)
    _box(b, HOLE[0], HOLE[1], RAIL_Y + 0.4 + 0.02, RAIL_Y + 0.42 + 0.02, RAIL_N - 0.7, RAIL_N + 0.7, STEEL_DARK, collide=False)
    for z in (-6.0, 6.0):
        for x in (-RAIL_X, RAIL_X):
            _box(b, x - 1.0, x + 1.0, RAIL_Y + 0.3, C2, z - 0.4, z + 0.4, STEEL_DARK, collide=False)
    # (no guest gets into the tunnels: a pane nobody notices in each)
    for x in (-RAIL_X, RAIL_X):
        _box(b, x - 2.4, x + 2.4, 22.4, RAIL_Y - 0.5, Z1 + 0.5, Z1 + 0.7, "#ffffff", alpha=0.02)
    for sx in (-1.0, 1.0):
        _side(b, sx, (51.7, 51.9, FACE, 61.4), 22.0, L3 - SL, "#ffffff", alpha=0.02)
        # the tunnel's mouth, striped
        _side(b, sx, (51.4, 52.0, 53.6, 54.4), 21.6, C2, YELLOW)
        _side(b, sx, (51.4, 52.0, 59.4, 60.2), 21.6, C2, YELLOW)
    rig(b, "lair_monorail", 0.0, RAIL_Y, 19.0, rx=RAIL_X, rn=RAIL_N - 19.0, rs=RAIL_S - 19.0, r=r)


# ================================================================== the beach
def _beach(b: ArenaArea) -> None:
    """The cove: sand, parasols, the guests' launch, two very large heads."""
    sand = "#f2dcab"
    for sx in (-1.0, 1.0):
        q = (15.0, 52.0, FACE, 76.0)
        area = q if sx > 0 else (-q[1], -q[0], q[2], q[3])
        holes = [(-38.0, -10.0, 68.0, 76.0)] if sx < 0 else []
        _lay(b, area, GF, sand, "lair_sand", 9.4, holes)
        area = (15.0, 66.0, 30.0, FACE) if sx > 0 else (-66.0, -15.0, 30.0, FACE)
        _lay(b, area, GF, sand, "lair_sand", 9.6)
    for k, (x, z, q) in enumerate(((-46.0, 71.0, 0), (-41.6, 64.6, 0), (24.0, 71.6, 0), (33.6, 71.6, 0), (43.0, 71.0, 0))):
        stamp(b, _lounger((ORANGE, TEAL, WHITE)[k % 3]), x, z, GF, q)
        if k != 1:
            stamp(b, _parasol("lair_brolly%d" % (1 + k % 2), 9.0, 8.0), x + 2.8, z - 1.0, GF)
    rig(b, "lair_npc", 33.6, GF, 71.6, 0.0, act="read", look="gent", seat=1.2, hold="newspaper", seed=8)
    for x, z, h, lean in ((-49.6, 70.0, 17.0, 1.0), (-20.6, 77.0 - 3.0, 15.0, 0.3), (18.6, 73.6, 16.0, -0.5), (48.6, 73.0, 18.0, -1.0), (38.4, 74.6, 13.0, 0.2)):
        if not (-38.0 < x < -9.0 and z > 67.0):
            _palm(b, x, z, GF, h, lean)
    # a sandcastle (it is this house), a surfboard, a chair for the lifeguard
    x, z = 28.6, 66.0
    for k, (w, h) in enumerate(((5.0, 1.0), (3.8, 1.0), (2.6, 1.0))):
        _box(b, x - w / 2, x + w / 2, GF + k * 1.0, GF + k * 1.0 + h, z - w * 0.4, z + w * 0.4, "#e8c98a")
    b.add("cone", [x, GF + 3.7, z], [0.7, 1.4, 0.7], WHITE, collide=False)
    b.box([x + 1.6, GF + 2.7, z], [0.08, 1.4, 0.08], WALNUT, collide=False)
    b.box([x + 1.95, GF + 3.1, z], [0.7, 0.5, 0.06], CORAL, collide=False)
    _box(b, 46.0, 49.6, GF, GF + 5.0, 62.4, 66.0, WHITE)
    _box(b, 46.0, 49.6, GF + 5.0, GF + 8.4, 62.4, 63.0, CORAL)
    _flight(b, "z", 71.0 - 0.6, 66.0, 46.4, 49.2, GF, GF + 5.0, WHITE, CORAL, base=GF)
    b.box([47.8, GF + 6.9, 63.04], [3.2, 1.4, 0.08], WHITE, collide=False, decal=sign_decal("SHARK ON DUTY", WHITE, CORAL, 2.3))
    for k, (x, c) in enumerate(((-51.2, TEAL), (-51.2, CORAL))):
        b.box([x + 0.4, GF + 4.0, 57.0 + k * 3.0], [0.4, 8.0, 2.2], c)
        b.box([x + 0.62, GF + 4.0, 57.0 + k * 3.0], [0.06, 7.0, 0.4], WHITE, collide=False)
    _sign(b, "x-", -52.0, 51.6, GF + 5.6, 5.0, 2.4, "NO SWIMMING PAST THE HEADS", WHITE, "#d8322e")
    # ---- the launch the guests came in, at a jetty across the channel
    _box(b, 9.0, 24.0, GF - 0.6, GF, 80.6, 84.6, WALNUT)
    _lay(b, (9.0, 24.0, 80.6, 84.6), GF, "#c08a58", "lair_deck", 7.0)
    for x in (10.0, 16.5, 23.0):
        for z in (81.2, 84.0):
            b.cyl([x, (BED + GF - 0.6) / 2.0, z], [0.9, GF - 0.6 - BED, 0.9], WALNUT_DARK)
    _box(b, 9.02, 15.0, BED, GF - 0.01, 79.0, 80.6, "#dcc08a")
    _box(b, 0.4, 5.6, BED, SEA + 1.2, 74.0, 87.0, WHITE)
    rig(b, "lair_launch", 3.0, SEA, 80.6, 0.0)
    # ---- the plank bridge over the channel, inside the cave
    _box(b, -16.0, 16.0, GF - 0.02, GF + 0.5, 47.6, 52.8, WALNUT)
    _lay(b, (-16.0, 16.0, 47.6, 52.8), GF + 0.5, "#c08a58", "lair_deck", 8.0)
    for x in (-6.0, 6.0):
        for z in (48.2, 52.2):
            b.cyl([x, (BED + GF) / 2.0 - 0.01, z], [0.9, GF - BED - 0.04, 0.9], WALNUT_DARK)
    for k in range(11):
        x = -50.0 + k * 10.0
        rig(b, "lair_buoy", x, SEA, 89.4, seed=k)


def _heads(b: ArenaArea) -> None:
    """At the mouth of the cove, out of the living rock: the Doctor on the
    west side, and on the east, larger, the cat."""
    stone, dark = "#a77c78", "#6a4650"
    # ---- the Doctor: bald, a monocle, a polo neck
    x0, x1, z = -74.0, -52.0, 82.4
    xm = _mid(x0, x1)
    _box(b, x0 - 1.6, x1 + 0.6, 8.0, 17.0, z - 1.0, 91.0, dark)
    _box(b, x0, x1 + 0.2, 17.0, 43.0, z, 91.2, stone)
    _box(b, x0 + 2.0, x1 - 1.8, 43.0, 47.0, z + 0.8, 90.0, stone)
    _box(b, x0 + 5.0, x1 - 5.0, 47.0, 49.6, z + 2.0, 88.6, stone)
    _box(b, x0 + 2.0, x1 - 2.0, 35.6, 38.4, z - 2.0, z, stone)
    _box(b, xm - 1.8, xm + 1.8, 26.0, 36.0, z - 3.0, z, "#b58a84")
    _box(b, xm - 2.8, xm + 2.8, 25.0, 28.0, z - 3.6, z, "#b58a84")
    for sx in (-1.0, 1.0):
        _box(b, xm + sx * 5.6 - 2.6, xm + sx * 5.6 + 2.6, 31.0, 35.2, z - 0.3, z, "#33222c")
        b.box([xm + sx * 5.6 + 0.6, 33.0, z - 0.4], [1.8, 1.8, 0.3], WARM, material="neon")
        _box(b, xm + sx * 11.0 - 1.0, xm + sx * 11.0 + 1.0, 28.0, 35.0, z + 2.0, z + 6.0, stone)
    b.add("torus", [xm + 5.6, 33.0, z - 1.3], [9.4, 3.0, 9.4], YELLOW, r=[math.pi / 2.0, 0.0, 0.0], material="metal", collide=False)
    _box(b, xm - 5.0, xm + 5.0, 21.0, 22.2, z - 0.4, z, "#33222c")
    _box(b, xm - 4.4, xm + 4.4, 18.0, 20.6, z - 1.4, z, "#b58a84")
    # ---- the cat: everything rather larger
    x0, x1 = 52.0, 78.0
    xm = _mid(x0, x1)
    fur, pale = "#b8918c", "#cfaaa2"
    _box(b, x0 - 0.6, x1 + 2.0, 6.0, 15.0, z - 1.4, 91.0, dark)
    _box(b, x0 - 0.2, x1, 15.0, 46.0, z - 0.6, 91.3, fur)
    _box(b, x0 + 2.0, x1 - 2.0, 46.0, 50.0, z + 0.6, 90.2, fur)
    for sx in (-1.0, 1.0):
        for k, w in enumerate((7.0, 5.0, 2.8)):
            u = xm + sx * (8.6 + k * 0.7)
            _box(b, u - w / 2, u + w / 2, 50.0 + k * 3.4, 53.4 + k * 3.4, z + 1.6, z + 5.2, fur)
        u = xm + sx * 8.2
        _box(b, u - 1.6, u + 1.6, 50.4, 54.6, z + 1.2, z + 1.6, PINK)
        # eyes nearly shut, and lit
        u = xm + sx * 6.2
        _box(b, u - 4.0, u + 4.0, 34.0, 38.6, z - 1.0, z - 0.6, "#33222c")
        _box(b, u - 3.4, u + 3.4, 34.4, 36.0, z - 1.16, z - 1.0, AQUA, material="neon")
        _box(b, u - 4.2, u + 4.2, 36.2, 39.0, z - 1.6, z - 0.6, pale)
        _box(b, xm + sx * 3.4 - 3.4, xm + sx * 3.4 + 3.4, 22.0, 29.0, z - 3.0, z - 0.6, pale)
        for k in range(3):
            b.cyl([xm + sx * 12.0, 27.6 - k * 2.0, z - 3.2], [0.4, 13.0, 0.4], STEEL, r=[0.0, 0.0, math.pi / 2.0 + sx * (0.16 - k * 0.14)],
                  material="metal", collide=False)
    _box(b, xm - 1.8, xm + 1.8, 28.4, 31.0, z - 3.8, z - 0.6, PINK)
    _box(b, xm - 2.6, xm + 2.6, 18.6, 21.6, z - 2.2, z - 0.6, pale)
    b.cyl([xm, 14.4, z - 1.8], [3.0, 1.2, 3.0], YELLOW, r=[math.pi / 2.0, 0.0, 0.0], material="metal", collide=False)


# ================================================================== the lip
def _lily(b: ArenaArea, x: float, z: float, y: float, h: float, d: float, under: str = ORANGE) -> None:
    """A canopy like a lily pad: a stalk, a white disc, a ring of light."""
    b.cyl([x, y + h / 2.0, z], [1.3, h, 1.3], WHITE)
    b.add("flare", [x, y + h - 1.5, z], [4.6, 3.0, 4.6], WHITE, collide=False)
    b.cyl([x, y + h + 0.3, z], [d, 0.6, d], WHITE)
    b.cyl([x, y + h - 0.04, z], [d - 0.8, 0.1, d - 0.8], under, collide=False)
    b.add("torus", [x, y + h - 0.12, z], [(d - 1.8) * 1.0, 1.2, (d - 1.8) * 1.0], WARM, material="neon", collide=False)


def _casino(b: ArenaArea) -> None:
    """On the rim, in the sunset, with the rocket's ears for a view: the
    guests arrive here, and the house never loses (it is his house)."""
    y = L4
    carpet = (-29.0, 29.0, 28.4, 45.0)
    _lay(b, (-46.0, 46.0, 46.0 + 1.2, 52.0), y, "#c08a58", "lair_deck", 8.6)
    for q in carve((X0, X1, HOLE[3], FACE), [_grown(WELL_W, 0.9), _grown(WELL_E, 0.9), (HOLE[0] - 0.42, HOLE[1] + 0.42, HOLE[3], HOLE[3] + 0.42), carpet]):
        _lay(b, q, y, "#e8d6b4", "lair_paving", 10.0)
    _lay(b, carpet, y, "#d8322e", "lair_circles", 8.4)
    _lay(b, (-24.0, -16.0, 52.0, 58.4), y, "#c08a58", "lair_deck", 7.0)
    for key in ("cas1", "cas2"):
        x = HATCHES[key][0]
        for q in carve((x - 4.6, x + 4.6, 8.4, HOLE[3]), [_hatch(key, 3.5)]):
            _lay(b, q, y, "#d8322e")
    _glass_rail(b, "x", 51.8, -46.0, 46.0, y, [(-24.0, -16.0)], cap=YELLOW)
    _glass_rail(b, "x", 58.2, -24.0, -16.0, y, cap=YELLOW)
    _glass_rail(b, "z", -16.2, 52.0, 58.0, y, cap=YELLOW)
    for sx in (-1.0, 1.0):
        _glass_rail(b, "z", sx * 45.8, FACE + 0.1, 51.6, y, cap=YELLOW)
    # ---- the canopies
    _lily(b, 0.0, 41.0, y, 10.6, 17.0, CORAL)
    _lily(b, -21.0, 34.4, y, 9.4, 13.0, TEAL)
    _lily(b, 21.0, 34.4, y, 9.4, 13.0, TEAL)
    _lily(b, 38.6, 40.0, y, 10.2, 14.0, ORANGE)
    # ---- the roulette table: the wheel at one end, the cloth, the croupier
    _box(b, -7.6, 7.6, y + 2.7, y + 3.1, 34.0, 38.4, WALNUT)
    _box(b, -7.0, 2.4, y + 3.1, y + 3.16, 34.4, 38.0, "#1f8a50", collide=False)
    b.box([-2.3, y + 3.19, 36.2], [8.8, 0.04, 3.2], "#1f8a50", collide=False, decal="lair_cloth")["dw"] = 1
    for x in (-5.4, 5.4):
        _box(b, x - 0.8, x + 0.8, y, y + 2.7, 35.4, 37.0, WALNUT_DARK)
    b.cyl([4.9, y + 3.3, 36.2], [4.0, 0.4, 4.0], WALNUT_DARK)
    rig(b, "lair_roulette", 4.9, y + 3.5, 36.2)
    rig(b, "lair_croupier", -1.6, y, 39.8, math.pi, seed=1, top=3.1)
    for k, x in enumerate((-6.0, -3.0, 0.6, 3.4)):
        stamp(b, _stool((CORAL, TEAL)[k % 2], 2.4), x, 32.4, y)
        if k in (0, 2):
            rig(b, "lair_gambler", x, y, 32.4, 0.0, seed=k, seat=2.4, top=3.1)
    # ---- cards, either side
    for sx in (-1.0, 1.0):
        x = sx * 21.0
        for hw, a, c in ((5.0, 0.0, 1.8), (3.8, 1.8, 3.2), (2.2, 3.2, 4.0)):
            _box(b, x - hw, x + hw, y + 2.6, y + 3.0, 33.4 - 4.4 + 0.0 + a + 0.0 + 1.0, 33.4 - 4.4 + c + 1.0, "#1f8a50")
        _box(b, x - 0.9, x + 0.9, y, y + 2.6, 30.4, 32.0, WALNUT_DARK)
        for k in range(4):
            b.box([x - 2.4 + k * 1.6, y + 3.03, 31.6 + (k % 2) * 0.4], [0.7, 0.04, 1.0], WHITE, collide=False, decal="card_ace")["dw"] = 1
            b.cyl([x - 3.2 + k * 2.1, y + 3.12, 30.7], [0.5, 0.24, 0.5], (CORAL, YELLOW, TEAL, WHITE)[k], collide=False)
        rig(b, "lair_croupier", x, y, 29.0, 0.0, seed=3 + int(sx), top=3.0)
    # ---- the one-armed bandits
    for k in range(5):
        x = -44.0 + k * 3.2
        if x > -29.4:
            break
        _box(b, x - 1.3, x + 1.3, y, y + 6.2, 42.0, 44.4, (CORAL, YELLOW, TEAL, ORANGE, PINK)[k])
        b.box([x, y + 6.7, 43.2], [2.2, 1.0, 1.8], WHITE)
        b.box([x, y + 4.3, 41.96], [2.0, 1.4, 0.1], WHITE, r=[0.0, math.pi, 0.0], collide=False)
        _box(b, x - 1.0, x + 1.0, y + 2.4, y + 2.8, 41.0, 42.0, STEEL, material="metal")
    rig(b, "lair_bandits", -39.2, y + 4.3, 41.9, math.pi, n=5, gap=3.2)
    # ---- the bar: no barman, a machine that shakes
    x = 38.6
    _box(b, x - 6.0, x + 6.0, y, y + 3.3, 35.4, 37.0, WHITE)
    _box(b, x - 6.2, x + 6.2, y + 3.3, y + 3.6, 35.2, 37.2, WALNUT)
    _box(b, x + 4.4, x + 6.0, y, y + 3.3, 37.0, 43.0, WHITE)
    _box(b, x + 4.2, x + 6.2, y + 3.3, y + 3.6, 37.2, 43.2, WALNUT)
    _box(b, x - 6.0, x + 6.0, y + 0.5, y + 0.9, 35.3, 35.4, ORANGE, material="neon", collide=False)
    rig(b, "lair_robot", x - 1.0, y, 40.0, math.pi, top=3.6)
    for k in range(4):
        stamp(b, _stool((ORANGE, TEAL)[k % 2]), x - 4.6 + k * 3.0, 33.6, y)
    b.box([x + 5.2, y + 4.4, 40.2], [1.4, 1.6, 4.4], WHITE, decal="lair_bottles")["dw"] = 1
    # ---- the pit boss's desk, over the two balconies: the red button
    _box(b, -1.8, 1.8, y, y + 3.0, 19.0, 20.4, WALNUT)
    _box(b, -2.0, 2.0, y + 3.0, y + 3.2, 18.9, 20.6, WHITE)
    b.cyl([0.0, y + 3.3, 19.8], [0.8, 0.2, 0.8], "#e8261e", collide=False)
    b.box([0.0, y + 1.7, 20.44], [3.2, 1.6, 0.08], WHITE, collide=False, decal=sign_decal("HIGH ROLLERS", "#d8322e", WHITE, 3.1))
    b.mark("console", 0.0, y, 22.6, room="cas")
    for key in ("cas1", "cas2"):
        x = HATCHES[key][0]
        b.box([x, y + 2.0, 8.0], [5.0, 1.6, 0.1], WHITE, r=[0.0, math.pi, 0.0], collide=False, decal=sign_decal("HIGH ROLLERS", "#d8322e", WHITE, 3.1))
    # ---- palms in the corners, telescopes at the rail, the welcome
    for x, z in ((-44.0, 50.0 - 0.6), (44.0, 49.4), (-34.0, 49.6), (12.0, 49.8), (30.0, 49.6), (-9.0, 49.8)):
        _planter(b, x, z, y, 3.4, 3.0, 1.8, WHITE, 1.0, 5)
        _palm(b, x, z, y + 1.8, 12.6 + (int(abs(x)) * 5) % 4, lean=0.2 * (1 if x < 0 else -1))
    for x in (-28.0, 21.0):
        b.cyl([x, y + 1.9, 50.4], [0.6, 3.8, 0.6], STEEL, material="metal")
        b.cyl([x, y + 4.4, 50.7], [0.9, 2.6, 0.9], YELLOW, r=[math.pi / 2.0 - 0.1, 0.0, 0.0], material="metal", collide=False)
    rig(b, "lair_strings", 0.0, y + 11.6, 49.6, pts=[(-44.0, y + 11.6, 49.4), (-34.0, y + 12.4, 49.6), (-9.0, y + 11.8, 49.8), (12.0, y + 12.6, 49.8),
                                                    (30.0, y + 11.6, 49.6), (44.0, y + 12.2, 49.4)])
    letters(b, 0.0, y + 12.4, 45.6, "WELCOME", 2.4, WHITE, ORANGE, "z-", 0.3)
    _box(b, -8.0, 8.0, y + 11.2, y + 13.7, 45.62, 45.9, ORANGE)
    # presents that would not go in the lift, champagne in a very big bucket
    b.add("bowl", [-34.0, y + 1.6, 33.6], [6.0, 3.2, 6.0], STEEL, material="metal", collide=False)
    b.cyl([-34.0, y + 1.3, 33.6], [5.0, 2.6, 5.0], STEEL, material="metal")
    for k in range(5):
        a = k * 1.256
        b.cyl([-34.0 + math.sin(a) * 1.4, y + 3.6, 33.6 + math.cos(a) * 1.4], [0.8, 2.6, 0.8], "#2f7a44", r=[0.18, a, 0.0], collide=False)
    b.sphere([-34.0, y + 2.9, 33.6], [4.4, 1.2, 4.4], "#dff6fa", material="glass", alpha=0.7, collide=False)


def _garden(b: ArenaArea, rng: random.Random) -> None:
    """The crater garden: a lawn under the crags, hibiscus, a hammock, one
    small private raincloud -- and a second, much smaller volcano."""
    y = L4
    lawn = (X0, HOLE[0] - 0.42, -44.0, HOLE[3])
    path = [(-31.0, HOLE[0] - 0.42, -44.0, HOLE[3]), (X0, -31.0, -12.0, -5.0)]
    for q in carve(lawn, path):
        part = _box(b, q[0], q[1], y, y + 0.14, q[2], q[3], "#4fae4a", studs=True, material="grass")
        part["col"] = 1
    _lay(b, path[0], y, "#e8d6b4", "lair_paving", 9.0)
    _lay(b, path[1], y, "#e8d6b4", "lair_paving", 7.0)
    # ---- the cat's volcano
    x, z = -51.0, -29.0
    tiers = [(8.4, 1.5, "#7d5152"), (7.0, 1.6, "#74494f"), (5.6, 1.7, "#7d5152"), (4.2, 1.8, "#663f4e")]
    base = y + 0.14
    for k, (r, h, c) in enumerate(tiers):
        for hw, a, e in _disc_rows(r):
            for lo, hi in ((z + a, z + e), (z - e, z - a)):
                for q in carve((x - hw, x + hw, lo, hi), [(x - 2.0, x + 2.0, z - 2.0, z + 2.0)] if k else []):
                    _box(b, q[0], q[1], base, base + h, q[2], q[3], c, studs=k < 3)
        base += h
    b.cyl([x, base - 0.5, z], [4.0, 0.3, 4.0], CORAL, material="neon")
    _box(b, x - 2.6, x + 2.6, y + 3.3, y + 3.5, z + 4.4, z + 6.2, WHITE)
    _box(b, x - 0.8, x + 0.8, y + 0.2, y + 2.1, z + 7.76, z + 7.9, WALNUT)
    b.box([x, y + 2.55, z + 7.96], [4.4, 0.9, 0.1], WHITE, collide=False, decal=sign_decal("CAT ONLY", WHITE, "#c2486e", 4.8))
    rig(b, "lair_catvolcano", x, base, z)
    rig(b, "lair_cat", x - 1.2, y + 3.5, z + 5.3, 0.3, pose="sit", seed=7, s=0.6)
    # ---- the weather machine's one success
    rig(b, "lair_raincloud", -42.0, y + 0.14, 8.0, h=10.6)
    for k in range(9):
        a = k * 0.7
        px, pz = -42.0 + math.sin(a) * 3.4, 8.0 + math.cos(a) * 2.8
        b.cyl([px, y + 0.7, pz], [0.2, 1.2, 0.2], LEAF, collide=False)
        b.add("flower", [px, y + 1.5, pz], [1.3, 1.3, 0.3], (CORAL, YELLOW, PINK)[k % 3], r=[-0.9, a, 0.0], collide=False)
    # ---- palms and a hammock between two of them, beds of hibiscus
    _palm(b, -60.0, 0.6, y + 0.14, 14.0, 0.8)
    _palm(b, -48.6, 0.6, y + 0.14, 13.0, -0.6)
    rig(b, "lair_hammock", -54.3, y + 4.2, 0.7, w=10.4)
    for x2, z2, h in ((-61.4, 12.6, 16.0), (-37.0, -39.0, 14.0), (-62.0, -40.0, 15.0), (-34.6, 14.4, 12.0), (-62.6, -17.0, 13.0)):
        _palm(b, x2, z2, y + 0.14, h, rng.uniform(-3.0, 3.0))
    for x2, z2, w, d in ((-58.0, 15.4, 9.0, 3.0), (-36.0, -17.4, 6.0, 3.4), (-38.4, -2.4 - 0.8, 8.0, 2.4), (-63.0, -28.0, 3.0, 9.0)):
        _box(b, x2 - w / 2, x2 + w / 2, y + 0.14, y + 1.1, z2 - d / 2, z2 + d / 2, WHITE)
        _box(b, x2 - w / 2 + 0.3, x2 + w / 2 - 0.3, y + 1.1, y + 1.2, z2 - d / 2 + 0.3, z2 + d / 2 - 0.3, "#5a3a2a", collide=False)
        n = int(max(w, d) // 1.5)
        for k in range(n):
            u = -max(w, d) / 2.0 + 0.9 + k * 1.5
            px, pz = (x2 + u, z2 + (0.5 if k % 2 else -0.4)) if w > d else (x2 + (0.5 if k % 2 else -0.4), z2 + u)
            b.sphere([px, y + 1.7, pz], [1.6, 1.4, 1.6], LEAF if k % 2 else LEAF_DARK, collide=False)
            b.add("flower", [px, y + 2.5, pz], [1.1, 1.1, 0.3], (CORAL, PINK, YELLOW)[k % 3], r=[-1.0, k * 1.3, 0.0], collide=False)
    # a putting green, one hole, a flag; the ball has gone down the volcano
    b.cyl([-38.0, y + 0.17, -30.0], [9.0, 0.1, 9.0], "#7ed069", collide=False)
    b.cyl([-38.0, y + 3.0, -30.0], [0.2, 5.8, 0.2], WHITE)
    b.box([-37.0, y + 5.2, -30.0], [1.8, 1.2, 0.08], CORAL, collide=False)


def _helipad(b: ArenaArea) -> None:
    """The east of the lip: a pad with an M on it, a hut, and a helicopter
    that has never quite dared to land."""
    y = L4
    area = (HOLE[1] + 0.42, X1, -44.0, HOLE[3])
    pad = (32.0, 60.0, -30.0, -2.0)
    for q in carve(area, [pad]):
        _lay(b, q, y, "#b9c0c8", "lair_plate", 9.0)
    _box(b, pad[0], pad[1], y, y + 1.0, pad[2], pad[3], "#59616c")
    _box(b, pad[0] - 1.2, pad[1] + 1.2, y, y + 0.5, pad[2] - 1.2, pad[3] + 1.2, YELLOW)
    b.box([46.0, y + 1.02, -16.0], [27.4, 0.05, 27.4], "#59616c", collide=False, decal="lair_helipad")["dw"] = 1
    for k in range(8):
        a = k * math.pi / 4.0
        b.box([46.0 + math.sin(a) * 13.0, y + 1.12, -16.0 + math.cos(a) * 13.0], [0.8, 0.24, 0.8], CORAL, material="neon", collide=False)
    rig(b, "lair_heli", 46.0, y + 1.0, -16.0, h=15.0)
    _palm(b, 62.6, 12.0, y, 15.0, -1.2)
    # the hut, a windsock, drums of something, a ladder nobody has needed
    _box(b, 28.0, 38.0, y, y + 8.4, 9.0, 16.0, WHITE)
    _box(b, 27.4, 38.6, y + 8.4, y + 9.0, 8.4, 16.6, ORANGE)
    b.box([33.0, y + 4.2, 8.96], [8.0, 6.6, 0.1], WHITE, r=[0.0, math.pi, 0.0], collide=False, decal="lair_hut")
    b.cyl([42.0, y + 5.0, 14.0], [0.4, 10.0, 0.4], STEEL, material="metal")
    rig(b, "lair_windsock", 42.0, y + 9.8, 14.0)
    for x, z, c in ((61.6, -36.0, CORAL), (64.0, -37.0, TEAL), (62.8, -34.4, YELLOW)):
        b.cyl([x, y + 1.5, z], [2.2, 3.0, 2.2], c, material="metal")
        for dy in (0.9, 2.1):
            b.cyl([x, y + dy, z], [2.34, 0.18, 2.34], STEEL, material="metal", collide=False)
    rig(b, "lair_npc", 27.4, y, -17.0, math.pi / 2.0, act="wave", look="engineer", seed=4)
    _box(b, 60.0, X1, y, y + 2.4, -43.8, -41.4, WALNUT)
    _box(b, 60.4, 62.8, y + 2.4, y + 4.4, -43.6, -41.6, WALNUT_DARK)


def _radar(b: ArenaArea) -> None:
    """The north of the lip: the radar, on top of everything, and the best
    view of the sunset that nobody is meant to have."""
    y = L4
    area = (X0, X1, Z0, -44.0)
    for q in carve(area, [(-22.0, 22.0, -62.0, -47.0)]):
        _lay(b, q, y, "#b9c0c8", "lair_plate", 10.0)
    _lay(b, (HOLE[0] - 0.42, HOLE[1] + 0.42, -44.0, HOLE[2] - 0.42), y, "#e8d6b4", "lair_paving", 9.0)
    # ---- the deck, seven up, a stair at each end
    top = y + 7.0
    _box(b, -12.0, 12.0, y, top, -62.0, -47.0, "#dfe6ea")
    _lay(b, (-12.0, 12.0, -62.0, -47.0), top, "#c08a58", "lair_deck", 7.6)
    _flight(b, "x", -22.0, -12.0, -58.0, -51.0, y, top, WHITE, ORANGE, base=y)
    _flight(b, "x", 22.0, 12.0, -58.0, -51.0, y, top, WHITE, ORANGE, base=y)
    for q in ((-22.0, -12.0, -62.0, -58.0), (-22.0, -12.0, -51.0, -47.0), (12.0, 22.0, -62.0, -58.0), (12.0, 22.0, -51.0, -47.0)):
        _box(b, q[0], q[1], y, y + 2.0, q[2], q[3], WHITE)
        for k in range(4):
            _leafy(b, q[0] + 1.4 + k * 2.4, _mid(q[2], q[3]), y + 2.0, 1.4, 5, seed=k * 1.7 + q[2])
    _glass_rail(b, "x", -47.2, -12.0, 12.0, top, cap=ORANGE)
    _glass_rail(b, "x", -61.8, -12.0, 12.0, top, cap=ORANGE)
    for x in (-11.8, 11.8):
        for lo, hi in ((-61.6, -58.0), (-51.0, -47.4)):
            _glass_rail(b, "z", x, lo, hi, top, cap=ORANGE)
    b.cyl([0.0, top + 3.0, -56.4], [3.4, 6.0, 3.4], STEEL, material="metal")
    b.cyl([0.0, top + 0.5, -56.4], [5.0, 1.0, 5.0], ORANGE)
    rig(b, "lair_radar", 0.0, top + 6.0, -56.4)
    for k, x in enumerate((-9.6, 9.6)):
        _box(b, x - 1.6, x + 1.6, top, top + 2.6, -61.0, -59.4, WHITE)
        b.box([x, top + 2.66, -60.2], [3.0, 0.1, 1.4], BLACK, collide=False, decal="lair_buttons")["dw"] = 1
    b.cyl([-6.0, top + 1.9, -48.6], [0.6, 3.8, 0.6], STEEL, material="metal")
    b.cyl([-6.0, top + 4.4, -48.3], [0.9, 2.6, 0.9], YELLOW, r=[math.pi / 2.0 - 0.1, 0.0, 0.0], material="metal", collide=False)
    # ---- the weather machine: a dome, a coil, a dial that says FROGS
    x, z = -44.0, -56.0
    b.cyl([x, y + 1.2, z], [13.0, 2.4, 13.0], WHITE)
    b.add("hemi", [x, y + 5.0, z], [11.0, 5.4, 11.0], TEAL, material="metal", collide=False)
    b.box([x, y + 4.6, z], [7.4, 4.4, 7.4], TEAL)
    for k in range(4):
        b.add("torus", [x, y + 8.2 + k * 1.3, z], [3.6 - k * 0.5, 1.6, 3.6 - k * 0.5], ORANGE, material="metal", collide=False)
    b.cyl([x, y + 10.0, z], [0.7, 5.0, 0.7], STEEL, material="metal")
    b.sphere([x, y + 13.2, z], [2.0, 2.0, 2.0], YELLOW, material="metal", collide=False)
    rig(b, "lair_weather", x, y + 13.2, z)
    b.box([x + 0.0, y + 1.3, z + 6.54], [4.4, 2.0, 0.1], WHITE, collide=False, decal="lair_dial")
    _box(b, x - 2.4, x + 2.4, y, y + 2.3, z + 6.2, z + 6.5, WHITE)
    # ---- masts and dishes on the other side
    x = 46.0
    _box(b, x - 8.0, x + 8.0, y, y + 6.4, -65.0, -57.0, "#dfe6ea")
    _box(b, x - 8.4, x + 8.4, y + 6.4, y + 7.0, -65.4, -56.6, ORANGE)
    b.box([x, y + 3.4, -56.95], [12.0, 3.6, 0.1], WHITE, collide=False, decal=sign_decal("RADIO MORROW: GOOD EVENING, WORLD", TEAL_DARK, YELLOW, 3.4))
    for dx in (-5.0, 5.0):
        b.cyl([x + dx, y + 12.0, -61.0], [0.5, 10.0, 0.5], CORAL, material="metal")
        for k in range(3):
            b.box([x + dx, y + 13.2 + k * 1.6, -61.0], [3.4 - k, 0.24, 0.24], WHITE, collide=False)
        b.sphere([x + dx, y + 17.2, -61.0], [0.8, 0.8, 0.8], CORAL, material="neon", collide=False)


# ============================================================= the submarine
def _submarine(b: ArenaArea) -> None:
    """The Guppy, at her pier.  What a guest bumps into is here; what they
    see bobs (the rig is a skin round it)."""
    x, z = BERTH
    _box(b, x - 14.0, x + 14.0, BED + 0.4, GF + 1.1, z - 2.6, z + 2.6, TEAL)
    _box(b, x - 2.8, x + 3.6, GF + 1.1, GF + 5.4, z - 1.4, z + 1.4, TEAL)
    rig(b, "lair_sub", x, SEA + 0.4, z, len=32.0)
    # the gangplank from the pier, and what is waiting to go aboard
    _box(b, x - 9.0, x - 4.4, GF - 0.3, GF + 0.3, -41.4, -36.4, WALNUT)
    for k, (cx, cz, c) in enumerate(((14.6, -34.6, WALNUT), (17.4, -34.8, CORAL), (15.8, -32.2, TEAL))):
        _box(b, cx - 1.2, cx + 1.2, GF, GF + 2.2, cz - 1.0, cz + 1.0, c)
    _box(b, 14.6, 17.0, GF + 2.2, GF + 4.0, -35.6, -33.8, YELLOW)
    b.box([15.8, GF + 3.1, -33.76], [2.2, 1.5, 0.08], YELLOW, collide=False, decal=sign_decal("THIS SIDE DOWN", YELLOW, BLACK, 1.5))
    rig(b, "lair_npc", 8.6, GF, -33.4, math.pi, act="stand", look="aquanaut", hold="clipboard", seed=3)
    for sx in (-1.0, 1.0):
        for px, pz in ((27.8, -33.4), (27.8, -8.0), (27.8, 12.0)):
            b.cyl([sx * (px + 2.4), GF + 3.4, pz], [0.34, 6.8, 0.34], STEEL_DARK, material="metal")
            b.box([sx * (px + 2.4), GF + 7.0, pz], [1.2, 0.3, 1.2], STEEL_DARK, material="metal", collide=False)
            b.sphere([sx * (px + 2.4), GF + 6.3, pz], [1.2, 1.3, 1.2], AQUA, material="neon", collide=False)
    # rings of light on the bottom, under every trapdoor: aim for the middle
    for k, (hx, hz, _, _) in enumerate(HATCHES.values()):
        b.cyl([hx, BED + 0.03, hz], [7.6, 0.06, 7.6], CORAL, collide=False)
        b.cyl([hx, BED + 0.05, hz], [5.4, 0.06, 5.4], WHITE, collide=False)
        b.cyl([hx, BED + 0.07, hz], [2.8, 0.06, 2.8], CORAL, collide=False)
    # what makes the water glitter, the drips, the light off it overhead
    rig(b, "lair_glitter", 0.0, SEA, -10.0, w=124.0, d=112.0)
    rig(b, "lair_jury", 0.0, GF - 0.2, 23.4, math.pi)
    rig(b, "wd_birds", 0.0, C0 - 4.0, 8.0, n=6, r=24.0, colour="#33222c", bats=1)


# ============================================================= what it is all for
def _life(b: ArenaArea) -> None:
    """The things that belong to no one room: the rocket's breath, the lava
    lamps' blobs, the patrol in step, the sea and who is on it, the ash."""
    rig(b, "lair_rocket", RX, L1, RZ, top=L4, eyes=L3 + 19.4)
    rig(b, "lair_lamps", 0.0, 10.0, RZ, pts=[(x, 0.0, z) for x, z in LAMPS], lo=-10.6, hi=L4 + 3.4)
    m = 26.0
    rig(b, "lair_patrol", 0.0, L3, RZ, n=5, speed=7.0,
        pts=[(-m, L3, -30.2), (m, L3, -30.2), (m, L3, 22.2), (-m, L3, 22.2)])
    rig(b, "lair_patrol", 0.0, L1, RZ, n=4, speed=-6.0, pts=[(-m, L1, -30.0), (m, L1, -30.0), (m, L1, 22.0), (-m, L1, 22.0)])
    rig(b, "lair_sea", 0.0, SEA, 180.0)
    rig(b, "lair_skiers", 0.0, SEA, 150.0)
    rig(b, "wd_birds", 0.0, 34.0, 84.0, n=9, r=34.0, colour="#f6f6f2")
    rig(b, "lair_plume", -30.0, 62.0, -84.0, seed=1)
    rig(b, "lair_plume", 52.0, 60.0, -80.0, seed=4)
    rig(b, "wd_weather", 0.0, 0.0, 0.0, weather="embers", inside=[[X0, X1, Z0, FACE, -40.0, C3 - 0.1]])


# ================================================================= the marks
def _marks(b: ArenaArea) -> None:
    # the guests arrive on the lip, between the casino and the crater, the
    # rocket's ears in front of them and the sunset behind
    for i in range(11):
        b.team_spawn("start", -21.0 + i * 4.2, L4, 26.4, yaw=math.pi)
        if abs(i - 5) in (2, 3, 4):              # (the pit boss's desk is in the middle)
            b.team_spawn("start", -21.0 + i * 4.2, L4, 22.4, yaw=math.pi)

    def spot(name: str, x: float, y: float, z: float, clues: Sequence[Tuple[float, float]] = ()) -> None:
        room(b, name, x, y, z, clues, snap=True)

    # ---- under it all
    spot("the grotto", -27.8, GF, -12.0, [(27.8, 4.0), (-27.8, 6.0)])
    spot("the submarine pier", 0.0, GF, -33.4, [(-19.0, -33.4), (21.0, -33.4)])
    spot("the west shore", -42.0, GF, 38.0, [(-60.0, 34.0), (-31.0, 24.0)])
    spot("the east shore", 42.0, GF, 38.0, [(60.0, 34.0), (31.0, 24.0)])
    spot("the beach", 38.0, GF, 67.0, [(20.0, 70.0), (44.0, 58.0)])
    spot("the foot of the cliff steps", -44.0, GF, 68.0, [(-24.0, 64.0), (-46.0, 58.0)])
    spot("the back of the cave", 0.0, BED, -56.0, [(-36.0, -52.0), (36.0, -52.0)])
    # ---- the first floor
    spot("the launch pad", 0.0, L1, 5.0, [(-25.8, -14.0), (25.8, 6.0), (0.0, -13.4)])
    spot("the control centre", 0.0, L1, -59.0, [(-25.0, -65.0), (25.0, -65.0)])
    spot("the shark walk", -48.0, L1, -48.0, [(-38.0, -58.0)])
    spot("the laser lab", -46.0, L1, -14.0, [(-63.0, -10.0), (-52.4, -30.6), (-34.0, -17.0)])
    spot("the lockers", -47.0, L1, 6.6, [(-60.0, 11.0), (-34.0, 1.6)])
    spot("the canteen", 47.0, L1, -11.4, [(36.0, 8.0), (60.0, -30.0), (56.0, 11.6)])
    spot("the plant", 44.0, L1, -40.0, [(36.0, -60.0), (56.0, -43.0)])
    b.mark("clue", 63.4, 5.2, -57.6)
    spot("reception", 0.0, L1, 31.6, [(-26.0, 36.0), (13.0, 44.0)])
    spot("the orange stairs, first floor", -46.0, L1, 36.0, [(-60.0, 33.0)])
    spot("the teal stairs, first floor", 46.0, L1, 36.0, [(60.0, 33.0)])
    spot("the landing", 12.0, L1, 57.0, [(-42.0, 57.0), (42.0, 59.0), (-14.0, 71.0)])
    # ---- the second
    spot("the gantries", -26.0, L2, -4.0, [(26.0, -26.0), (0.0, 7.0), (-10.4, -13.0)])
    spot("the back row of the control centre", 0.0, L2, -36.4, [(-24.0, -36.4), (24.0, -36.4)])
    spot("the lounge", -34.0, L2, 3.4, [(-62.0, -23.0), (-60.0, 12.4), (-43.0, 6.0)])
    b.mark("roam", -43.4, PIT_Y, -9.0)
    b.mark("clue", -52.6, PIT_Y, -9.0)
    spot("the conference hall", 36.0, L2, 6.0, [(56.0, -30.0), (62.0, 9.0), (36.0, -12.0)])
    spot("the armoury", 47.6, L2, -50.8, [(33.4, -58.0), (54.4, -39.0), (47.0, -62.0)])
    spot("the Twist Club", 0.0, L2, 28.0, [(-26.0, 36.0), (25.0, 34.0)])
    b.mark("clue", 0.0, L2 + 0.5, 36.0)
    spot("the orange stairs, second floor", -44.0, L2, 32.0, [(-60.0, 32.0)])
    spot("the teal stairs, second floor", 44.0, L2, 32.0, [(60.0, 31.0)])
    spot("the palm terrace", 18.0, L2, 56.0, [(-20.0, 58.6), (28.0, 50.6), (-50.0, 60.0)])
    spot("the monorail station", 0.0, STATION, 51.4, [(6.0, 52.0)])
    # ---- the third
    spot("the top gallery", 26.0, L3, 4.0, [(-26.0, -8.0), (0.0, -30.0), (12.0, 22.0)])
    spot("the rocket", 0.0, L3, RZ, [])
    b.mark("clue", 0.0, L3, 12.0)
    spot("Phase Two", -42.0, L3, -20.0, [(-62.8, -28.8), (-49.0, -11.4)])
    spot("the Doctor's bedroom", -40.0, L3, 0.6, [(-62.6, -3.4), (-36.0, 14.6)])
    spot("the spa", -48.0, L3, -39.2, [(-34.0, -42.0), (-57.4, -65.0), (-62.6, -44.0)])
    b.mark("clue", -48.0, SPA_Y, -53.0)
    spot("the organ loft", 0.0, L3, -39.6, [(-26.0, -45.0), (26.0, -40.0)])
    spot("the cat's bedroom", 44.0, L3, -43.0, [(34.0, -50.6), (60.0, -50.0), (63.0, -37.0)])
    spot("the cat walk", 62.4, L3, -8.0, [(62.4, 12.0)])
    spot("the stolen wonders", 0.0, L3, 28.4, [(-14.0, 36.0), (15.0, 36.6)])
    spot("the orange stairs, third floor", -44.0, L3, 32.0, [(-62.0, 42.0)])
    spot("the teal stairs, third floor", 44.0, L3, 32.0, [(62.0, 42.0)])
    spot("the Doctor's balcony", -26.0, L3, 50.0, [(-47.0, 50.0)])
    spot("the cat's balcony", 36.0, L3, 50.4, [(28.0, 56.0)])
    # ---- the lip
    spot("the casino", 11.4, L4, 34.0, [(-26.0, 48.0), (26.0, 48.0), (-12.0, 34.0)])
    spot("the bar", 30.6, L4, 40.0, [(41.0, 31.0)])
    spot("the crater garden", -27.0, L4, -16.0, [(-58.0, -8.6), (-46.0, -40.0), (-34.6, 4.0)])
    spot("the helipad", 29.0, L4, -8.0, [(63.4, -8.0), (46.0, 4.6), (30.0, -40.0)])
    spot("the radar", 0.0, L4, -45.4 + 13.0, [(-32.0, -62.0), (30.0, -50.0), (62.0, -50.0)])
    spot("the radar deck", 0.0, L4 + 7.0, -51.4, [(7.0, -58.0)])
    # clues left where a guest has to stand on a trapdoor to have one
    for key in ("con1", "con3", "lou2", "rec1", "ctl1", "gan2", "cas2", "lab1"):
        x, z, y, _ = HATCHES[key]
        b.mark("clue", x, y, z)
    # ---- the ways between floors that are not the two great stairs
    for sx in (-1.0, 1.0):
        stair(b, (sx * 18.5, L1, -64.4), (sx * 18.5, L2, -38.2))
        stair(b, (sx * 24.0, L4, -54.5), (sx * 10.0, L4 + 7.0, -54.5))
    stair(b, (-72.5, L2, -29.0), (-72.5, L3, -6.4))
    stair(b, (-30.0, L2, 50.8), (-10.0, STATION, 50.8))
    stair(b, (10.0, STATION, 50.8), (24.2, L3, 50.8))
    stair(b, (-46.4, L3, 55.2), (-20.0, L4, 55.2))
    stair(b, (44.2, L1, 65.0), (18.0, L2, 65.0))
    stair(b, (-40.4, GF, 71.5), (-14.0, L1, 71.5))
    stair(b, (63.2, L1, -37.4), (63.2, 5.2, -50.2))
    # ---- the shots a spectator sees
    b.camera(-30.0, 60.0, 46.0, 4.0, 40.0, -6.0)
    b.camera(34.0, 12.0, 118.0, -4.0, 22.0, 40.0)
    b.camera(-26.0, -8.0, 24.0, 6.0, -9.0, -20.0)
    b.camera(27.0, 21.0, -31.0, -8.0, 24.0, 6.0)


def build(b: ArenaArea) -> None:
    rng = random.Random(1966)
    _shell(b, rng)
    _slopes(b, rng)
    _sea(b)
    walls = _walls()
    walls.build(b)
    _floors(b)
    _paint(b, walls)
    _traps(b)
    _grotto(b, rng)
    _control(b)
    _tank(b, rng)
    _lab(b)
    _lockers(b)
    _canteen(b)
    _plant(b)
    _reception(b)
    _halls(b)
    _lounge(b)
    _conference(b)
    _armoury(b)
    _club(b)
    _phase_two(b)
    _bedroom(b)
    _spa(b)
    _loft(b)
    _cats_room(b)
    _wonders(b)
    _terraces(b)
    _beach(b)
    _heads(b)
    _casino(b)
    _garden(b, rng)
    _helipad(b)
    _radar(b)
    _submarine(b)
    _stairs(b)
    _rocket(b)
    _lamps(b)
    _silo(b)
    _life(b)
    _marks(b)
    b.extra.update({"accent": ORANGE, "twist": "trapdoors", "round_seconds": 190.0,
                    # where every trapdoor is, for the lamps round it and the bots
                    "hatches": [{"key": k, "p": b.at(v[0], v[2], v[1]), "room": v[3]} for k, v in HATCHES.items()]})
