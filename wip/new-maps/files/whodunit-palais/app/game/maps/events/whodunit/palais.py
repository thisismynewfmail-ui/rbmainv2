"""The Palais des Illusions -- the great exhibition of 1900, at night: a
palace of mirrors lit by three thousand electric lamps, on a hillside above
the river.

In here every mirror is one: it shows the room, and whoever is in it.  In the
Hexagon's glass a ball is going on that is nowhere else.

Layout (north is -z; the river is to the south, +z)::

    y 10   z -108  the COURT OF SCENERY: flats and wagons      the GLASSBLOWERS
           z -52 +=================+======================+===================+
     RUE         |  THE MIRROR     |  THE CRYSTAL STAIRS  | [the stage]       |
     DES         |  MAZE           +----\\------------/---+  THE THEATRE      | the
     NATIONS     |  (glass over    | lane \\  THE    / lane|  (film, and the   | FOUNTAIN
     (four       |  it: the GLASS  |=door  > HEXAGON <  door=  Fairy's veils) | GARDEN
     pavilions   |  FLOOR)         | lane /        \\ lane|                   |
     down a      +-----------------+----/------------\\---+-------------------+
     hill)       |  POSTER GALLERY | PEACOCK | THE      | THE | THE WINTER    |
                 |  THE PHONOGRAPH | STAIR   | FOYER    | CAFE| GARDEN (under |
           z  36 |  SALON          |         |          |     | glass)        |
    y 10  ....   +======= the PARVIS and its basin, stairs either side =======+
    y 5                            \\ the cascade /
    y 0    z  52                    the GROTTO behind the falling water
           z  72          THE QUAY: lamps, stalls, the MOVING PAVEMENT
    y -5   z  92          the river, and the other bank

Upstairs (24): the Glass Floor over the maze, the Gallery of Fat and Thin,
the Rose Room (a window that is a kaleidoscope), the director's office, the
galleries round the Winter Garden, the dressing rooms, and four balconies
into the Hexagon.  The roof (37): the balloon's deck, the walk round the dome,
the Camera Obscura (the Hexagon's floor, live, on a table).  Underneath (-6):
the Machine Hall with its dynamos, the grotto (0) and a tiled passage under
the street.

The lanes behind the Hexagon's slanting mirrors are the stagehands': dark, and
the glass is only a mirror from the front.  The way into them is through a
looking-glass -- any with a violet lamp over it has no glass at all.

The twist: the lamps flare, the glass sings, and for a while phantoms walk out
of the mirrors -- the image of guests who are really here, their names over
their heads.  A phantom has no shadow and no reflection.
"""
from __future__ import annotations

import math
import random
from typing import List, Sequence, Tuple

from ..kit import ArenaArea, Surfaces, carve, flight, ground, letters, plate, rect, sign_decal, slab
from ..prop_panic import furniture as fx
from ..prop_panic.catalogue import B, BLACK, C, S, WHITE, place, stamp
from ..prop_panic.furniture import TABLE_TOP
from ..prop_panic.rooms import covering, openings, skirt, tiled
from .common import Walls, ceiling, clear_spot, hang, paint_room, rail, rig, room, stair, wall_pic

HALF = (106.0, 104.0)
SKY = {"top": "#0c1236", "horizon": "#4a3a68", "sun": [-0.35, 0.62, 0.5], "clouds": 0.45, "tint": "#ffd8b0"}
AMBIENT = "#8478a4"
GROUND = "#4a4a5c"
FOG = 760.0

# ------------------------------------------------------------------ palette
CREAM = "#f2e4c4"          # the palace's plaster
CREAM_DARK = "#d8c49a"
GOLD = "#e8b83a"
GOLD_DARK = "#a87c1e"
ABSINTHE = "#7ac84a"       # the green of the domes, the ironwork, the drink
ABSINTHE_DARK = "#2f7a4a"
VIOLET = "#7a4ac8"
VIOLET_DARK = "#3a2468"
TEAL = "#1f8a8a"
TEAL_DARK = "#12565e"
ROSE = "#e87aa0"
CRIMSON = "#a81e34"
CRIMSON_DARK = "#64101e"
INK = "#1a1628"
NIGHT = "#241e44"
WOOD = "#8a5a34"
WOOD_DARK = "#4a2c1a"
IRON = "#2a3a3a"
IRON_GREEN = "#1f4a3c"
MARBLE = "#efe9e0"
COBBLE = "#5a5a70"
STONE = "#b8aa92"
STONE_DARK = "#8a7c68"
BRASS = "#d8a83c"
COPPER = "#c8683a"
LAMP = "#fff0b8"           # the electric lamps
WHITE_LAMP = "#f4f8ff"
GLASS = "#a8e0e8"
PURPLE_LAMP = "#c07aff"    # over a looking-glass that is a door

# ----------------------------------------------------------------- levels
T, P = 1.2, 0.6
H = T / 2.0
Q, G, U, TOP = 0.0, 10.0, 24.0, 37.0       # the quay, the ground floor, upstairs, the roof
MID = 5.0                                  # the terraces between the quay and the street
UNDER = -6.0                               # the Machine Hall
GR = -1.6                                  # the grotto, two steps down from the quay
C0, C1, C2 = G - 1.2, U - 0.6, TOP - 0.6   # the undersides of those floors
STAGE = G + 2.8
DOOR = 9.0
X0, X1, Z0, Z1 = -74.0, 74.0, -52.0, 36.0
IX0, IX1, IZ0, IZ1 = X0 + T, X1 - T, Z0 + T, Z1 - T
XW, XE = -36.0, 36.0                       # the wings' inner walls
ZN, ZS = -38.0, 10.0                       # the Hexagon's block
XV = 20.3                                  # the foyer's side walls
HW, HE = XW + H, XE - H                    # inside the middle block
WW, WE = XW - H, XE + H                    # inside the wings

# the Hexagon: its middle, and how far its flat sides are from it
CZ, AP = -14.0, 22.0
RAD = AP / math.cos(math.pi / 6.0)
CUT = 22.6                                 # the two side corners are cut off square, for doors
GLASS_TOP = 30.4
TURN = 2.0 * math.pi
HAIR = 0.002                               # a turn nobody can see (tools/mapcheck.py leaves turned parts be)
CORR = (-18.0, -10.0)                      # the corridors out of those doors

# the stairs: the well (x0, x1, z0, z1) of each
SECRET = (21.5, 39.1, -37.4, -31.9)        # the north-east lane down to the Machine Hall
SECRET_HOLE = (21.5, 32.5, -37.4, -31.9)
PEACOCK = (-26.6, -20.9, 15.0, 30.0)       # up from the foyer's side to F2 (toward -z)
PEACOCK_HOLE = (-26.6, -20.9, 15.0, 24.4)
DOWN = (-26.6, -20.9, 16.4, 27.4)          # and under it, down to the grotto (toward +z)
DOWN_HOLE = (-26.6, -20.9, 16.4, 26.2)
GARDEN = (43.0, 61.0, 10.0, 16.0)          # the Winter Garden's iron stair
ROOF_W = (-72.8, -67.0, -24.2, -8.0)       # the Glass Floor up to the balloon
ROOF_W_HOLE = (-72.8, -67.0, -24.2, -13.0)
ROOF_E = (50.0, 66.2, -50.8, -45.0)        # the dressing rooms up to the roof
ROOF_E_HOLE = (55.0, 66.2, -50.8, -45.0)

# underneath
MACH = (-44.0, 44.0, -46.0, 16.0)          # the Machine Hall's hole in the hill
MIN = (-43.0, 43.0, -45.0, 15.0)           # and inside its walls
PASSAGE = (-6.0, 6.0, 16.0, 27.0)          # up to the grotto
GROTTO = (-27.0, 27.0, 27.0, 52.0)
GROTTO_LIP = 50.4                          # where the quay begins
TUNNEL = (-91.5, -44.0, 0.5, 9.5)          # under the street
PHONO = (-47.2, G + 9.6, 23.6)              # the mouth of the great phonograph's horn
METRO = (-91.5, -84.0, 9.5, 24.0)          # and its stairs
METRO_OPEN = 13.0                          # open to the sky south of here
RIVER_Z = 92.0
# the Moving Pavement: each deck (x0, x1, z0, z1), its height, how fast it goes
DECKS = [(-94.0, 94.0, 76.4, 81.6, 1.0, 3.2), (-94.0, 94.0, 81.6, 87.4, 1.9, 6.4)]
COURT_Z = -84.0                            # the houses behind the court

# the maze: five lanes by seven, on the ground floor of the west wing
MX0, MX1, MZ0, MZ1 = IX0, WW, IZ0, -2.0
COLS, ROWS = 5, 7
PX = (MX1 - MX0) / COLS
XL = [MX0 + PX * i for i in range(COLS + 1)]                    # the lines the walls stand on
ZL = [MZ0 + (-17.5 - MZ0) * j / 5.0 for j in range(6)] + [-10.5, MZ1]
MAZE_H = 9.8


def slant(z: float) -> float:
    """How far from the middle the Hexagon's slanting glass is at ``z``."""
    return RAD - abs(z - CZ) / math.sqrt(3.0)


def _wrect(b: ArenaArea, r: Sequence[float], y0: float = -99.0, y1: float = 99.0) -> List[float]:
    x0, x1, z0, z1 = r[:4]
    return [round(x0 + b.ox, 2), round(x1 + b.ox, 2), round(z0 + b.oz, 2), round(z1 + b.oz, 2), y0, y1]


def _snap(b: ArenaArea, x: float, y: float, z: float) -> Tuple[float, float, float]:
    cx, cz = clear_spot(b, x, y, z)
    return cx, y, cz


# ================================================================ the walls
def _walls() -> Walls:
    w = Walls(GOLD, GOLD_DARK)
    w.proud = 0.12
    w.trim_from_door = True

    def door(a, c, y, h=DOOR):
        return (a, c, y, y + h, "door")

    def way(a, c, y, h=8.6):                 # a looking-glass with no glass in it (its frame: _mirrors)
        return (a, c, y, y + h, "open")

    def win(a, c, y0, y1):
        return (a, c, y0, y1, "win")

    # ---- the front: three doors, the rose window over them, tall windows
    # along the wings (the Winter Garden's go all the way up)
    front = [door(-14.4, -8.4, G, 10.0), door(-4.2, 4.2, G, 11.4), door(8.4, 14.4, G, 10.0),
             (-5.6, 5.6, U + 0.9, U + 12.1, "open"),
             win(-32.0, -29.0, G + 2.5, G + 10.5), win(29.0, 32.0, G + 2.5, G + 10.5),
             win(-17.6, -12.4, U + 2.5, U + 9.5), win(12.4, 17.6, U + 2.5, U + 9.5),
             win(-33.0, -28.0, U + 2.5, U + 9.5), win(28.0, 33.0, U + 2.5, U + 9.5)]
    for x in (-70.0, -57.4, -44.8):
        front += [win(x, x + 5.6, G + 2.5, G + 11.0), win(x, x + 5.6, U + 2.5, U + 10.0)]
    for x in (39.0, 47.0, 56.2, 64.8):
        front.append(win(x, x + 6.2, G + 1.6, TOP - 2.4))
    # (on the parvis it stands on the hill; its ends come down to the quay)
    for lo, hi, base in ((IX0, -50.0, Q), (-50.0, 53.6, G), (53.6, IX1, Q)):
        w.add("x", Z1 - H, lo, hi, base, TOP, CREAM, [q for q in front if lo <= q[0] < hi], t=T, floor=G, out=1)
    # ---- the back: the court's door, the stage door, high windows
    back = [door(-4.0, 4.0, G, 10.0), door(66.9, 72.1, G)]
    for x in (-23.0, -12.0, 7.0, 18.0):
        back.append(win(x, x + 5.0, U + 2.0, U + 10.0))
    back.append(door(XL[1] + 0.8, XL[2] - 0.8, G))          # out of the maze, into the court
    for x in (-70.0, -57.4, -44.8):
        back.append(win(x, x + 5.6, U + 2.5, U + 10.0))
    back.append(win(39.0, 45.0, U + 2.5, U + 10.0))
    w.add("x", Z0 + H, IX0, IX1, G, TOP, CREAM, back, t=T, floor=G, out=-1)
    # ---- the sides
    west = [door(2.0, 8.0, G), win(16.0, 21.0, G + 2.5, G + 11.0), win(26.0, 31.0, G + 2.5, G + 11.0),
            win(3.0, 8.0, U + 2.5, U + 10.0), win(14.0, 19.0, U + 2.5, U + 10.0), win(26.0, 31.0, U + 2.5, U + 10.0),
            win(-46.0, -41.0, U + 2.5, U + 10.0), win(-36.0, -31.0, U + 2.5, U + 10.0)]
    for lo, hi, base in ((Z0, 10.0, G), (10.0, Z1, Q)):
        w.add("z", X0 + H, lo, hi, base, TOP, CREAM, [q for q in west if lo <= q[0] < hi], t=T, floor=G, out=-1)
    east = [door(-12.6, -6.6, G), door(9.0, 16.0, G, 10.0), win(-42.0, -36.0, U + 2.5, U + 10.0),
            win(-2.6, 5.4, G + 1.6, TOP - 2.4), win(19.0, 25.0, G + 1.6, TOP - 2.4), win(27.0, 33.0, G + 1.6, TOP - 2.4)]
    for lo, hi, base in ((Z0, 17.0, G), (17.0, Z1, Q)):
        w.add("z", X1 - H, lo, hi, base, TOP, CREAM, [q for q in east if lo <= q[0] < hi], t=T, floor=G, out=1)
    # ---- the wings' inner walls: the corridors from the Hexagon through
    # them on both floors, the salon's, the garden's, the stage's, the way
    # out of the maze that is not there
    w.add("z", XW, IZ0, IZ1, G, TOP, CREAM,
          [door(-17.4, -10.6, G), way(-36.9, -31.3, G), door(20.0, 26.0, G), door(-17.4, -10.6, U), door(11.0, 16.6, U)],
          t=T)
    w.add("z", XE, IZ0, IZ1, G, TOP, CREAM,
          [door(-17.4, -10.6, G), door(20.0, 26.0, G), door(-50.4, -45.2, G), door(-17.4, -10.6, U), door(20.0, 26.0, U),
           door(-50.4, -45.2, U)], t=T)
    # ---- the Hexagon's block: the hall's own doors, the lanes', the
    # balconies' openings upstairs
    w.add("x", ZN, HW, HE, G, TOP, CREAM,
          [door(-4.2, 4.2, G, 11.4), way(-19.2, -13.6, G), way(13.6, 19.2, G), (-8.0, 8.0, U, U + 9.0, "open"),
           way(-33.0, -27.4, U), way(27.4, 33.0, U)], t=T)
    w.add("x", ZS, HW, HE, G, TOP, CREAM,
          [door(-4.2, 4.2, G, 11.4), way(-19.2, -13.6, G), way(13.6, 19.2, G), way(-33.4, -27.8, G), way(26.0, 31.6, G),
           (-8.0, 8.0, U, U + 9.0, "open"), way(-34.0, -28.4, U), way(26.0, 31.6, U)], t=T)
    for y0, y1 in ((G, C1), (U, C2)):
        for z in (CORR[0] - P / 2.0, CORR[1] + P / 2.0):
            w.add("x", z, HW, -CUT, y0, y1, NIGHT, [way(-31.6, -26.0, y0)], t=P)
            w.add("x", z, CUT, HE, y0, y1, NIGHT, [way(26.0, 31.6, y0)], t=P)
    # ---- the front rooms' partitions, the wings'
    w.add("z", -XV, ZS + H, IZ1, G, C1, CREAM, [door(29.2, 34.4, G)], t=P)
    w.add("z", XV, ZS + H, IZ1, G, C1, CREAM, [door(20.0, 26.0, G)], t=P)
    w.add("z", -XV, ZS + H, IZ1, U, C2, CREAM, [door(11.0, 16.4, U)], t=P)
    w.add("z", XV, ZS + H, IZ1, U, C2, CREAM, [door(20.0, 26.0, U)], t=P)
    w.add("x", -1.7, IX0, WW, G, C1, CREAM, [door(XL[1] + 0.8, XL[2] - 0.8, G)], t=P)
    w.add("x", 12.3, IX0, WW, G, C1, CREAM, [door(-58.0, -52.0, G)], t=P)
    w.add("x", -1.7, IX0, WW, U, C2, CREAM, [door(-58.0, -52.0, U)], t=P)
    w.add("x", -4.7, WE, IX1, G, TOP, CREAM, [door(61.0, 67.0, G), door(37.3, 42.5, U)], t=P)
    w.add("x", -32.7, WE, IX1, U, C2, CREAM, [door(37.2, 42.4, U)], t=P)
    # the proscenium
    w.add("x", -38.0, WE, IX1, G, C1, CRIMSON_DARK,
          [(WE, 42.0, G, G + DOOR, "open"), (67.0, IX1, G, G + DOOR, "open"), (43.4, 65.4, STAGE, C1 - 1.4, "open")], t=T)
    return w


# ======================================================= floors and stairs
def _strips(side: int, end: int, y0: float, y1: float, colour: str, out: float, step: float = 1.0, **kw):
    """The floor (or the roof) of the corner behind one of the Hexagon's
    slanting mirrors, cut back to the glass in strips a unit deep: ``side``
    -1 west or 1 east, ``end`` -1 north or 1 south, reaching ``out`` past
    the glass's own line."""
    rects = []
    za, zb = (ZN + H, CORR[0] - P) if end < 0 else (CORR[1] + P, ZS - H)
    n = int(round((zb - za) / step))
    for i in range(n):
        a, c = za + (zb - za) * i / n, za + (zb - za) * (i + 1) / n
        x = max(slant(a), slant(c)) - out
        lo, hi = (x, HE) if side > 0 else (HW, -x)
        rects.append((lo, hi, a, c))
    # neighbours of one width are one piece
    merged = []
    for r in rects:
        if merged and abs(merged[-1][0] - r[0]) < 1e-6 and abs(merged[-1][1] - r[1]) < 1e-6:
            merged[-1] = (r[0], r[1], merged[-1][2], r[3])
        else:
            merged.append(r)
    return merged


def _steps(b: ArenaArea, axis: str, near: float, far: float, lo: float, hi: float, y_near: float, y_far: float,
           colour: str, rise: float = 1.5, thick: float = 1.4, nosing: str = "", **kw) -> None:
    """A flight with nothing under it: each tread a slab ``thick`` deep, the
    way kit.flight lays them (the last flush with ``far``)."""
    n = max(1, int(math.ceil(abs(y_far - y_near) / rise - 1e-6)))
    dy, run = (y_far - y_near) / n, (far - near) / n
    for i in range(n):
        top = y_near + dy * (i + 1)
        m, d = near + run * (i + 0.5), abs(run)
        if axis == "x":
            b.box([m, top - thick / 2.0, (lo + hi) / 2.0], [d, thick, hi - lo], colour, **kw)
        else:
            b.box([(lo + hi) / 2.0, top - thick / 2.0, m], [hi - lo, thick, d], colour, **kw)
        if nosing:
            edge, sign = near + run * i, 1.0 if run > 0 else -1.0
            if axis == "x":
                b.box([edge + sign * 0.12, top - 0.22, (lo + hi) / 2.0], [0.4, 0.3, hi - lo - 0.8], nosing,
                      material="neon", collide=False)
            else:
                b.box([(lo + hi) / 2.0, top - 0.22, edge + sign * 0.12], [hi - lo - 0.8, 0.3, 0.4], nosing,
                      material="neon", collide=False)


def _banister(b: ArenaArea, axis: str, at: float, near: float, far: float, y_near: float, y_far: float,
              colour: str, cap: str, rise: float = 1.5, first: int = 1, h: float = 3.0, t: float = 0.4,
              under: float = 0.0) -> None:
    """A rail up the side of a flight: a panel on every step from ``first``."""
    n = max(1, int(math.ceil(abs(y_far - y_near) / rise - 1e-6)))
    dy, run = (y_far - y_near) / n, (far - near) / n
    for i in range(first, n):
        top = y_near + dy * (i + 1)
        m, d = near + run * (i + 0.5), abs(run)
        size = [d, h + under, t] if axis == "x" else [t, h + under, d]
        p = [m, top + (h - under) / 2.0, at] if axis == "x" else [at, top + (h - under) / 2.0, m]
        b.box(p, size, colour)
        size = [d, 0.24, t] if axis == "x" else [t, 0.24, d]
        p = [m, top + h + 0.12, at] if axis == "x" else [at, top + h + 0.12, m]
        b.box(p, size, cap, material="metal")


def _hill(b: ArenaArea) -> None:
    """The hillside: the quay at 0, a terrace half way, the street and the
    courts at 10, what is dug out under them."""
    m = b.margin
    hx, hz = HALF[0] + m, HALF[1] + m
    river = rect(-hx, hx, RIVER_Z, hz)
    ground(b, GROUND, soil="#4a4038", material="", studs=True,
           holes=[rect(*MACH), rect(*TUNNEL), rect(*METRO), rect(PASSAGE[0], PASSAGE[1], 16.0, GROTTO[2]), rect(*GROTTO[:3], GROTTO_LIP), rect(*DOWN[:3], GROTTO[2]), river])
    # ---- under the palace
    slab(b, rect(*MACH), UNDER, 2.0, "#5a5048")
    slab(b, rect(*TUNNEL), UNDER, 2.0, "#5a5048")
    slab(b, rect(*METRO), UNDER, 2.0, "#5a5048")
    slab(b, rect(PASSAGE[0], PASSAGE[1], 16.0, GROTTO[2]), UNDER, 2.0, "#5a5048")
    slab(b, rect(*GROTTO[:3], GROTTO_LIP), GR, 2.0, "#5a5048")
    slab(b, rect(*DOWN[:3], GROTTO[2]), GR, 2.0, "#5a5048")
    slab(b, rect(GROTTO[0], GROTTO[1], GROTTO_LIP - 1.5, GROTTO_LIP), GR / 2.0, -GR / 2.0, "#46467a", studs=True)
    slab(b, river, -8.0, 2.0, "#3a4458")
    # ---- the podium: solid down to the quay but for the rooms dug in it
    feet = [rect(X0, X1, Z0, 10.0), rect(IX0, X1, 10.0, 17.0), rect(IX0, IX1, 17.0, IZ1), rect(-50.0, 53.6, IZ1, Z1), rect(-50.0, 50.0, Z1, 52.0)]
    dug = [rect(*MACH), rect(*PASSAGE), rect(*GROTTO), rect(*DOWN)]
    tun = rect(X0, TUNNEL[1], TUNNEL[2], TUNNEL[3])
    for foot in feet:
        plate(b, carve(foot, dug + [tun]), G, G, STONE_DARK)
    slab(b, tun, G, G - 4.0, STONE_DARK)
    # over the rooms: the floor itself, its wells left open
    laid = [rect(*SECRET_HOLE), rect(*DOWN_HOLE)]
    for area, c in ((rect(*MACH), WOOD_DARK), (rect(*PASSAGE), WOOD_DARK), (rect(*GROTTO), STONE_DARK),
                    (rect(*DOWN), WOOD_DARK)):
        plate(b, carve(area, laid), G, G - C0, c)
        laid.append(area)
    # ---- the street and the courts at the top of the hill, the terraces
    # below them, the steps between
    top = [rect(-hx, hx, -hz, Z0), rect(-hx, X0, Z0, 14.0), rect(X1, hx, Z0, 20.0), rect(-hx, -83.0, 14.0, 22.0),
           rect(X1, 78.0, 20.0, 28.0), rect(92.0, hx, 20.0, 28.0)]
    for area in top:
        for piece in carve(area, [rect(*TUNNEL), rect(*METRO)]):
            slab(b, piece, G, G, STONE_DARK)
    slab(b, rect(TUNNEL[0], X0, TUNNEL[2], TUNNEL[3]), G, G - 4.0, STONE_DARK)
    slab(b, rect(METRO[0], METRO[1], METRO[2], METRO_OPEN), G, G - 4.0, STONE_DARK)
    mid = [rect(-hx, X0, 22.0, 38.0), rect(X1, hx, 28.0, 46.0)]
    for area in mid:
        for piece in carve(area, [rect(*METRO)]):
            slab(b, piece, MID, MID, STONE)
    flight(b, "z", 22.0, 14.0, -83.0, X0, MID, G, STONE, fill=Q, rise=1.3)
    flight(b, "z", 46.0, 38.0, -98.0, X0, Q, MID, STONE, fill=Q, rise=1.3)
    slab(b, rect(-hx, -98.0, 38.0, 46.0), MID, MID, STONE)
    flight(b, "z", 28.0, 20.0, 78.0, 92.0, MID, G, STONE, fill=Q, rise=1.3)
    flight(b, "z", 54.0, 46.0, X1, 96.0, Q, MID, STONE, fill=Q, rise=1.3)
    slab(b, rect(96.0, hx, 46.0, 54.0), MID, MID, STONE)
    # ---- down off the parvis to the quay, a wide flight either side
    for lo, hi in ((-45.0, -32.0), (32.0, 45.0)):
        flight(b, "z", 68.0, 52.0, lo, hi, Q, G, MARBLE, fill=Q, rise=1.3)
    # the river's edge: steps down to the water either end
    for near, far in ((-64.0, -52.0), (64.0, 52.0)):
        flight(b, "x", far, near, RIVER_Z, RIVER_Z + 7.0, -8.0, Q, STONE, fill=-8.0, rise=1.4)


def _floors(b: ArenaArea) -> None:
    """Everything inside above the ground floor, and the roof."""
    oak = "#6a4a30"
    # ---- upstairs: over the front rooms, the Hexagon's corners and its
    # corridors, the crystal stairs' landings and the bridge between them
    front = rect(HW, HE, ZS + H, IZ1)
    plate(b, carve(front, [rect(*PEACOCK_HOLE)]), U, U - C1, oak)
    for side in (-1, 1):
        for end in (-1, 1):
            plate(b, _strips(side, end, 0, 0, oak, -0.55), U, U - C1, oak)
        lo, hi = (CUT, HE) if side > 0 else (HW, -CUT)
        slab(b, rect(lo, hi, CORR[0] - P, CORR[1] + P), U, U - C1, oak)
    north = rect(HW, HE, IZ0, ZN - H)
    plate(b, carve(north, [rect(-26.0, 26.0, IZ0, -45.4)]), U, U - C1, "#8ab8d8")
    # ---- the west wing: the Glass Floor on its iron, the long gallery
    west = rect(IX0, WW, IZ0, -2.0)
    pit = _glass_floor()
    plate(b, carve(west, [pit]), U, U - C1, IRON)
    slab(b, rect(IX0, WW, -1.4 - 0.6, IZ1), U, U - C1, oak)
    # ---- the east wing: over the stage, the way along the house, the box
    # at the back of it, the Winter Garden's galleries
    slab(b, rect(WE, IX1, IZ0, -32.4), U, U - C1, oak)
    slab(b, rect(WE, 42.8, -32.4, -14.4), U, U - C1, oak)
    slab(b, rect(WE, IX1, -14.4, -5.0), U, U - C1, oak)
    slab(b, rect(WE, 43.0, -4.4, IZ1), U, U - C1, IRON_GREEN)
    slab(b, rect(43.0, IX1, -4.4, 2.4), U, U - C1, IRON_GREEN)
    # ---- the roof
    zinc = "#5a5478"
    plate(b, carve(rect(IX0, WW, IZ0, IZ1), [rect(*ROOF_W_HOLE)]), TOP, TOP - C2, zinc, studs=True)
    slab(b, north, TOP, TOP - C2, zinc, studs=True)
    slab(b, front, TOP, TOP - C2, zinc, studs=True)
    for side in (-1, 1):
        for end in (-1, 1):
            plate(b, _strips(side, end, 0, 0, zinc, -0.55), TOP, TOP - C2, zinc, studs=True)
        lo, hi = (CUT, HE) if side > 0 else (HW, -CUT)
        slab(b, rect(lo, hi, CORR[0] - P, CORR[1] + P), TOP, TOP - C2, zinc, studs=True)
    plate(b, carve(rect(WE, IX1, IZ0, -5.0), [rect(*ROOF_E_HOLE)]), TOP, TOP - C2, zinc, studs=True)


def _glass_floor() -> Tuple[float, float, float, float]:
    """The middle of the room over the maze: glass, over its inner lanes."""
    return rect(XL[1], XL[4], ZL[1], ZL[6])


def _stairs(b: ArenaArea) -> None:
    # ---- the crystal stairs: ice-blue glass, a light in every step
    for sx in (-1.0, 1.0):
        flight(b, "x", sx * 8.0, sx * 26.0, IZ0, -45.4, G, U, "#8ad0f0", fill=G, rise=1.4)
        n = 10
        for i in range(n):
            x = sx * (8.0 + 1.8 * i)
            top = G + 1.4 * (i + 1)
            b.box([x - sx * 0.05, top - 0.7, (IZ0 - 45.4) / 2.0], [0.12, 0.9, 5.0], "#e8fbff", material="neon",
                  collide=False)
            b.box([x + sx * 0.9, top + 0.02, (IZ0 - 45.4) / 2.0], [1.3, 0.05, 4.6], "#c8f0ff", collide=False)
        _banister(b, "x", -45.15, sx * 8.0, sx * 26.0, G, U, "#5a9ac8", WHITE_LAMP, rise=1.4, first=1, t=0.36)
    rail(b, "x", -45.15, -26.0, 26.0, U, "#5a9ac8", cap="#e8fbff", t=0.4)
    # ---- the lane's own stair, down to the Machine Hall
    x0, x1, z0, z1 = SECRET
    flight(b, "x", x1, x0, z0, z1, UNDER, G, "#6a5a48", fill=UNDER, rise=1.5)
    hx0, hx1 = SECRET_HOLE[0], SECRET_HOLE[1]
    rail(b, "x", z1 + 0.3, hx0, hx1 + 0.4, G, WOOD_DARK, cap=BRASS, t=0.4)
    rail(b, "z", hx1 + 0.2, z0, z1 + 0.1, G, WOOD_DARK, cap=BRASS, t=0.4)
    _banister(b, "x", z1 - 0.26, x1, x0, UNDER, G, IRON, BRASS, rise=1.5, first=1)
    # ---- the peacock stair, and under it the one down to the grotto
    x0, x1, z0, z1 = PEACOCK
    _steps(b, "z", z1, z0, x0, x1, G, U, TEAL, rise=1.4, nosing=GOLD)
    _banister(b, "z", x0 + 0.26, z1, z0, G, U, TEAL_DARK, GOLD, rise=1.4, under=1.0)
    rail(b, "z", x0 - 0.2, z0 + 1.6, PEACOCK_HOLE[3] + 0.4, U, TEAL_DARK, cap=GOLD, t=0.4)
    rail(b, "x", PEACOCK_HOLE[3] + 0.2, x0, x1, U, TEAL_DARK, cap=GOLD, t=0.4)
    x0, x1, z0, z1 = DOWN
    flight(b, "z", z1, z0, x0, x1, GR, G, STONE, fill=GR, rise=1.45)
    rail(b, "z", x0 - 0.2, z0 + 1.6, DOWN_HOLE[3] + 0.4, G, TEAL_DARK, cap=GOLD, t=0.4)
    rail(b, "x", DOWN_HOLE[3] + 0.2, x0, x1, G, TEAL_DARK, cap=GOLD, t=0.4)
    # ---- the Winter Garden's iron stair up to its gallery
    x0, x1, z0, z1 = GARDEN
    _steps(b, "x", x1, x0, z0, z1, G, U, IRON_GREEN, rise=1.4, nosing="#d8ff9a")
    for z in (z0 + 0.26, z1 - 0.26):
        _banister(b, "x", z, x1, x0, G, U, ABSINTHE_DARK, GOLD, rise=1.4, under=1.0)
    # ---- up to the roof: from the Glass Floor, from the dressing rooms
    x0, x1, z0, z1 = ROOF_W
    flight(b, "z", z1, z0, x0, x1, U, TOP, "#6a6488", fill=U, rise=1.45)
    _banister(b, "z", x1 - 0.26, z1, z0, U, TOP, IRON, BRASS, rise=1.45)
    hx0, hx1, hz0, hz1 = ROOF_W_HOLE
    rail(b, "z", hx1 + 0.2, hz0 + 1.8, hz1 + 0.4, TOP, IRON, cap=BRASS, t=0.4)
    rail(b, "x", hz1 + 0.2, hx0, hx1, TOP, IRON, cap=BRASS, t=0.4)
    x0, x1, z0, z1 = ROOF_E
    flight(b, "x", x0, x1, z0, z1, U, TOP, "#8a6a7a", fill=U, rise=1.45)
    _banister(b, "x", z1 - 0.26, x0, x1, U, TOP, IRON, BRASS, rise=1.45)
    hx0, hx1, hz0, hz1 = ROOF_E_HOLE
    rail(b, "x", hz1 + 0.2, hx0 - 0.4, hx1 - 1.8, TOP, IRON, cap=BRASS, t=0.4)
    rail(b, "z", hx0 - 0.2, hz0, hz1, TOP, IRON, cap=BRASS, t=0.4)
    # ---- under the street: down from the metro-green arch, and up out of
    # the Machine Hall into the grotto
    x0, x1, z0, z1 = METRO
    flight(b, "z", z0 + 1.0, z1, x0, x1, UNDER, MID, STONE, fill=UNDER, rise=1.4)
    flight(b, "z", 17.4, 26.4, PASSAGE[0] + 0.8, PASSAGE[1] - 0.8, UNDER, GR, STONE, fill=UNDER, rise=1.3)
    slab(b, rect(PASSAGE[0] + 0.8, PASSAGE[1] - 0.8, 26.4, GROTTO[2]), GR, GR - UNDER, STONE)


# ================================================================ the glass
class Glasses:
    """Every mirror of the place, room by room, for the script (which draws
    them: static/js/worlds/whodunit/palais.js) -- [x, y, z of the middle, the
    way it looks, w, h, its sort, whose image, a seed] each -- with the marks
    where a phantom can step out of one."""

    SORTS = {"true": 0, "waves": 1, "stout": 2, "thin": 3, "under": 4, "pinched": 5, "rose": 6, "film": 7,
             "table": 8, "wet": 9, "river": 10}
    WHOSE = {"": 0, "nobody": 1, "late": 2, "other": 3}

    def __init__(self, b: ArenaArea, w: Walls) -> None:
        self.b = b
        self.rooms = {}
        self.walls = []
        for q in w.walls:
            for y0, y1 in ((G, C1), (U, TOP)):
                if q["y0"] > y0 + 1.0 or q["y1"] < y1 - 1.0:
                    continue
                gaps = sorted((h[0], h[1]) for h in q["holes"] if y0 - 0.1 < h[2] < y1 and h[3] > y0 + 4.0)
                at, t, cur = q["at"], q["t"] / 2.0 - 0.05, q["lo"]
                for a, c in gaps + [(q["hi"], q["hi"])]:
                    if a - cur > 0.5:
                        self.walls.append((cur, a, at - t, at + t, y0, y1) if q["axis"] == "x" else (at - t, at + t, cur, a, y0, y1))
                    cur = max(cur, c)

    def hang(self, group: str, x: float, y: float, z: float, yaw, w: float, h: float, sort: str = "true",
             whose: str = "", seed: int = 0) -> None:
        self.rooms.setdefault(group, []).append(
            [round(x + self.b.ox, 3), round(y, 3), round(z + self.b.oz, 3), yaw if yaw == "up" else round(yaw, 4),
             round(w, 3), round(h, 3), self.SORTS[sort], self.WHOSE[whose], seed])

    def face(self, group: str, side: str, at: float, u: float, y0: float, y1: float, w: float, **kw) -> None:
        """One flat on a wall: ``side`` the wall it hangs on ("x-" looks +x),
        its face at ``at``, centred ``u`` along it."""
        d = 0.05
        yaw = {"x-": math.pi / 2.0, "x+": -math.pi / 2.0, "z-": 0.0, "z+": math.pi}[side]
        x, z = {"x-": (at + d, u), "x+": (at - d, u), "z-": (u, at + d), "z+": (u, at - d)}[side]
        self.hang(group, x, (y0 + y1) / 2.0, z, yaw, w, y1 - y0, **kw)

    def room(self, group: str, eyes: Sequence, show: Sequence, **kw) -> None:
        """The rig that draws a room's glass: ``eyes`` where it can be seen
        from, ``show`` what it can show ([x0, x1, z0, z1, y0, y1] each)."""
        b, panes = self.b, self.rooms.get(group, [])
        fix = lambda rs: [_wrect(b, r, r[4], r[5]) for r in rs]            # noqa: E731
        # the walls of the house that could stand between an eye in there and
        # a pane: nothing is drawn for a mirror round a corner
        near = [(r[0], r[1], r[2], r[3]) for r in eyes] + [(p[0] - b.ox - 1, p[0] - b.ox + 1, p[2] - b.oz - 1, p[2] - b.oz + 1) for p in panes]
        ext = (min(r[0] for r in near), max(r[1] for r in near), min(r[2] for r in near), max(r[3] for r in near))
        ys = (min(r[4] for r in eyes), max(r[5] for r in eyes))
        walls = [r for r in list(kw.get("walls") or []) + self.walls
                 if r[0] < ext[1] and r[1] > ext[0] and r[2] < ext[3] and r[3] > ext[2] and r[4] < ys[1] and r[5] > ys[0]]
        if kw.pop("open", False):
            walls = []
        kw["walls"] = [_wrect(b, r, r[4], r[5]) for r in walls]
        if kw.get("feed"):
            f = dict(kw["feed"])
            f["eye"], f["at"] = b.at(*f["eye"]), b.at(*f["at"])
            kw["feed"] = f
        b.rig("palais_glass", 0.0, 0.0, 0.0, g=group, panes=panes, eyes=fix(eyes), show=fix(show), **kw)

    def step_out(self, x: float, y: float, z: float, yaw: float) -> None:
        """Where a phantom walks out of a mirror: the glass, and the way."""
        self.b.mark("glass", x + math.sin(yaw) * 2.6, y, z + math.cos(yaw) * 2.6, yaw=round(yaw, 3))


def _frame(b: ArenaArea, side: str, at: float, u: float, y0: float, y1: float, w: float, colour: str = GOLD,
           t: float = 0.5, proud: float = 0.24, crest: bool = True, metal: bool = True, lamp: str = "") -> None:
    """A gilt frame round a mirror (or a looking-glass) on a wall's face:
    four bars standing ``proud``, a crest with a lamp in it."""
    m = "metal" if metal else ""
    out = 1.0 if side.endswith("-") else -1.0
    along_x = side[0] == "z"

    def bar(cu, cy, lu, ly, d=proud, c=colour, mat=m, **kw):
        off = at + out * d / 2.0
        if along_x:
            b.box([cu, cy, off], [lu, ly, d], c, material=mat, **kw)
        else:
            b.box([off, cy, cu], [d, ly, lu], c, material=mat, **kw)

    bar(u - w / 2.0 - t / 2.0, (y0 + y1) / 2.0, t, y1 - y0)
    bar(u + w / 2.0 + t / 2.0, (y0 + y1) / 2.0, t, y1 - y0)
    bar(u, y1 + t / 2.0, w + 2 * t, t)
    if crest:
        bar(u, y1 + t + 0.35, w * 0.5, 0.7, proud * 0.9)
        bar(u, y1 + t + 0.95, w * 0.22, 0.5, proud * 0.8)
        if lamp:
            bar(u, y1 + t + 0.4, 0.8, 0.8, proud * 1.7, lamp, "neon", collide=False)


def _looking_glass(b: ArenaArea, g: Glasses, group: str, axis: str, at: float, t: float, a: float, c: float,
                   y: float, front: int, h: float = 8.6) -> None:
    """A mirror with no glass in it, filling a doorway in a wall ``t`` thick:
    its face is on the ``front`` side (+1 or -1), a violet lamp over it; from
    behind it is a hole you can see out of."""
    mid, face = (a + c) / 2.0, at + front * t / 2.0
    side = {("x", 1): "z-", ("x", -1): "z+", ("z", 1): "x-", ("z", -1): "x+"}[(axis, front)]
    g.face(group, side, face, mid, y + 0.02, y + h, c - a)
    _frame(b, side, face, mid, y, y + h, c - a, GOLD, lamp=PURPLE_LAMP)
    back = {"z-": "z+", "z+": "z-", "x-": "x+", "x+": "x-"}[side]
    _frame(b, back, at - front * t / 2.0, mid, y, y + h, c - a, WOOD_DARK, t=0.4, proud=0.12, crest=False, metal=False)


# =============================================================== the Hexagon
def _hexagon(b: ArenaArea, g: Glasses) -> None:
    """The Hall of Illusions: six walls of mirror twenty units high, the
    drums in its corners that turn to change the scene, the dome."""
    half = RAD / 2.0                       # half a flat side
    # ---- the two flat walls, north and south: a liner out to the glass,
    # the doors through it, the balconies over them
    for sz in (-1.0, 1.0):
        a = CZ + sz * AP                   # the glass's own plane
        wall_z = (ZN + H) if sz < 0 else (ZS - H)
        mid, deep = (a + wall_z) / 2.0, abs(wall_z - a)
        for lo, hi, y0, y1 in ((-half, -4.2, G, U - 0.6), (4.2, half, G, U - 0.6), (-4.2, 4.2, G + 11.4, U - 0.6),
                               (-half, -8.0, U, TOP), (8.0, half, U, TOP), (-8.0, 8.0, U + 9.0, TOP)):
            b.box([(lo + hi) / 2.0, (y0 + y1) / 2.0, mid], [hi - lo, y1 - y0, deep], CREAM)
        b.box([0.0, U - 0.3, mid], [2 * half, 0.6, deep], CREAM)
        side = "z-" if sz < 0 else "z+"
        for sx in (-1.0, 1.0):
            # a mirror either side of the door, and one over each beside the
            # balcony, in the same plane
            g.face("hall", side, a, sx * (4.9 + half - 1.5) / 2.0 + sx * 0.1, G + 0.9, C1 - 0.8, half - 1.5 - 4.9 + 0.2)
            g.face("hall", side, a, sx * (8.6 + half - 1.5) / 2.0 + sx * 0.1, U + 0.5, GLASS_TOP, half - 1.5 - 8.6 + 0.2)
            b.box([sx * (half + 4.5) / 2.0, G + 0.45, a - sz * 0.35], [half - 4.5, 0.9, 0.7], GOLD_DARK, material="metal")
            b.box([sx * 4.55, G + 5.7, a - sz * 0.25], [0.7, 11.4, 0.5], GOLD, material="metal")
            g.step_out(sx * 8.6, G, a, 0.0 if sz < 0 else math.pi)
        b.box([0.0, G + 11.9, a - sz * 0.25], [9.8, 1.0, 0.5], GOLD, material="metal")
        b.box([0.0, C1 - 0.3, a - sz * 0.3], [2 * half - 2.0, 0.6, 0.6], GOLD, material="metal")
        # the balcony over the door
        slab(b, rect(-8.6, 8.6, *sorted((a - sz * 3.0, a))), U, 0.6, CREAM_DARK)
        rail(b, "x", a - sz * 2.8, -8.6, 8.6, U, GOLD_DARK, cap=GOLD, t=0.4)
        for sx in (-1.0, 1.0):
            rail(b, "z", sx * 8.4, *sorted((a - sz * 2.6, a - sz * 0.02)), U, GOLD_DARK, cap=GOLD, t=0.4)
        b.box([0.0, C1 - 0.4, a - sz * 1.5], [15.0, 0.8, 2.6], GOLD_DARK, collide=False)
        for k in range(8):
            b.box([-7.0 + k * 2.0, C1 - 1.0, a - sz * 2.6], [0.5, 0.5, 0.5], LAMP, material="neon", collide=False)
        # the cornice over the glass, and what is above it
        b.box([0.0, GLASS_TOP + 0.6, a - sz * 0.6], [2 * half - 2.4, 1.2, 1.2], GOLD, material="metal", collide=False)
    # ---- the four slanting walls: glass you see through from behind.  The
    # wall a body meets is a flight of thin unseen steps along it
    long = 2 * half - (RAD - CUT) * 2.0                 # from the corner drum to the side door
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            yaw = math.atan2(-sx * math.cos(math.pi / 6.0), -sz * 0.5)
            zc = (CZ + sz * AP + CZ + sz * (RAD - CUT) * math.sqrt(3.0)) / 2.0
            xc = sx * slant(zc)
            nx, nz = math.sin(yaw), math.cos(yaw)       # into the hall
            rx, rz = math.cos(yaw), -math.sin(yaw)      # along the glass
            g.hang("hall", xc, (G + 0.9 + GLASS_TOP) / 2.0, zc, yaw, long - 1.0, GLASS_TOP - G - 0.9)
            for k in (-0.26, 0.26):
                g.step_out(xc + rx * long * k, G, zc + rz * long * k, yaw)
            turn = [0.0, yaw, 0.0]
            for y, h, d, c in ((G + 0.45, 0.9, 0.9, GOLD_DARK), (C1 - 0.3, 0.5, 0.5, GOLD), (GLASS_TOP + 0.6, 1.2, 1.4, GOLD)):
                b.box([xc + nx * 0.1, y, zc + nz * 0.1], [long + 0.6, h, d], c, r=turn, material="metal", collide=False)
            b.box([xc - nx * 0.5, (GLASS_TOP + 1.2 + TOP) / 2.0, zc - nz * 0.5], [long + 1.4, TOP - GLASS_TOP - 1.2, 0.8],
                  CREAM, r=turn, collide=False)
            for k in (-0.5, -0.1667, 0.1667, 0.5):
                b.box([xc + rx * (long - 0.4) * k, (G + GLASS_TOP) / 2.0, zc + rz * (long - 0.4) * k],
                      [0.5, GLASS_TOP - G, 0.5], GOLD, r=turn, material="metal", collide=False)
            n = 11
            z0, z1 = CZ + sz * AP, CZ + sz * (RAD - CUT) * math.sqrt(3.0)
            for i in range(n):
                a, c = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n
                xa, xb = slant(a), slant(c)
                lo, hi = min(xa, xb) - 0.1, max(xa, xb) + 0.35
                b.box([sx * (lo + hi) / 2.0, (G + TOP) / 2.0, (a + c) / 2.0], [hi - lo, TOP - G, abs(c - a)], "#ffffff",
                      alpha=0.0)
    # ---- the side doors, and the balconies over them
    for sx in (-1.0, 1.0):
        x = sx * CUT
        for y0, y1 in ((G + 11.0, C1), (U + 9.6, C2)):
            b.box([x + sx * 0.3, (y0 + y1) / 2.0, CZ], [0.6, y1 - y0, CORR[1] - CORR[0]], CREAM)
        for z in (CORR[0] + 0.35, CORR[1] - 0.35):
            b.box([x - sx * 0.2, G + 5.5, z], [0.4, 11.0, 0.7], GOLD, material="metal")
        b.box([x - sx * 0.2, G + 11.5, CZ], [0.4, 1.0, 9.4], GOLD, material="metal")
        rail(b, "z", x + sx * 0.3, CORR[0], CORR[1], U, GOLD_DARK, cap=GOLD, t=0.4)
        b.box([x - sx * 0.25, GLASS_TOP + 0.6, CZ], [0.5, 1.2, 9.0], GOLD, material="metal", collide=False)
    # ---- the corner drums' plinths (the drums turn: the script's), solid
    # as far up as anybody can reach
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            x, z = sx * (half - 0.9), CZ + sz * (AP - 1.6)
            b.cyl([x, G + 0.6, z], [5.4, 1.2, 5.4], GOLD_DARK, material="metal")
            b.cyl([x, G + 11.2, z], [4.4, 20.0, 4.4], "#ffffff", alpha=0.0)
            b.cyl([x, GLASS_TOP + 1.0, z], [5.2, 1.6, 5.2], GOLD, material="metal", collide=False)
    # ---- the floor: a sun of sixty rays in marble and brass
    b.cyl([0.0, G + 0.03, CZ], [43.0, 0.06, 43.0], "#3a2a6a", collide=False)
    for k in range(24):
        a = k * math.pi / 12.0
        ln = 19.6 if k % 2 == 0 else 14.0
        b.box([math.sin(a) * ln / 2.0, G + 0.075 + (k % 2) * 0.012, CZ + math.cos(a) * ln / 2.0], [1.5 if k % 2 == 0 else 1.0, 0.05, ln],
              GOLD if k % 2 == 0 else MARBLE, r=[0.0, a, 0.0], collide=False)
    b.cyl([0.0, G + 0.12, CZ], [12.0, 0.08, 12.0], MARBLE, collide=False)
    b.cyl([0.0, G + 0.17, CZ], [10.6, 0.06, 10.6], TEAL, collide=False)
    for k in range(12):
        a = k * math.pi / 6.0
        b.box([math.sin(a) * 3.0, G + 0.215 + (k % 2) * 0.012, CZ + math.cos(a) * 3.0], [1.1, 0.05, 4.4], GOLD if k % 2 else CREAM,
              r=[0.0, a, 0.0], collide=False)
    b.cyl([0.0, G + 0.27, CZ], [3.0, 0.08, 3.0], CRIMSON, collide=False)
    _dome(b)


def _dome(b: ArenaArea) -> None:
    """The dome: a drum of six sides on the roof, ribs, coloured glass
    between them, a lantern with a star on it.  Nobody gets on to the glass."""
    tiers = [(0.0, 23.6, 4.0), (4.0, 23.4, 6.4), (10.4, 20.2, 5.6), (16.0, 14.2, 4.0), (20.0, 7.0, 1.6)]
    hues = (ABSINTHE, VIOLET, GOLD, TEAL)
    for k in range(6):
        yaw = k * math.pi / 3.0 + HAIR
        nx, nz = math.sin(yaw), math.cos(yaw)
        # the drum, gilt, a band of lamps round it
        b.box([nx * (AP + 0.6), TOP + 2.0, CZ + nz * (AP + 0.6)], [RAD + 0.7, 4.0, 1.2], CREAM, r=[0.0, yaw, 0.0], collide=False)
        b.box([nx * (AP + 0.6), TOP + 4.2, CZ + nz * (AP + 0.6)], [RAD + 1.0, 0.5, 1.8], GOLD, r=[0.0, yaw, 0.0], material="metal",
              collide=False)
        rx, rz = math.cos(yaw), -math.sin(yaw)
        for i in range(9):
            u = (i - 4) * RAD / 9.0
            b.box([nx * (AP + 1.35) + rx * u, TOP + 2.6, CZ + nz * (AP + 1.35) + rz * u], [0.8, 0.8, 0.5], LAMP,
                  r=[0.0, yaw, 0.0], material="neon", collide=False)
        # the glass, three leaning panes to a side, and the ribs between
        for i in range(1, 4):
            y, r, h = tiers[i]
            r2 = tiers[i + 1][1]
            lean = math.atan2(r - r2, h)
            ln = math.hypot(h, r - r2)
            cr, cy = (r + r2) / 2.0, TOP + y + h / 2.0
            wide = (r + r2) / 2.0 * 2.0 / math.sqrt(3.0)
            b.box([nx * cr, cy, CZ + nz * cr], [wide, ln, 0.24], hues[(k + i) % 4], r=[-lean, yaw, 0.0], material="glass",
                  alpha=0.42, collide=False)
            b.box([nx * r, TOP + y + 0.1, CZ + nz * r], [r * 2.0 / math.sqrt(3.0) + 0.3, 0.5, 0.6], GOLD, r=[0.0, yaw, 0.0],
                  material="metal", collide=False)
            a = yaw + math.pi / 6.0
            k1, k2 = r * 2.0 / math.sqrt(3.0), r2 * 2.0 / math.sqrt(3.0)
            lean2, ln2 = math.atan2(k1 - k2, h), math.hypot(h, k1 - k2)
            kr = (k1 + k2) / 2.0
            b.box([math.sin(a) * kr, cy, CZ + math.cos(a) * kr], [0.8, ln2 + 0.3, 0.8], GOLD, r=[-lean2, a, 0.0], material="metal",
                  collide=False)
    b.cyl([0.0, TOP + 21.2, CZ], [16.0, 1.4, 16.0], GOLD, material="metal", collide=False)
    b.cyl([0.0, TOP + 23.6, CZ], [6.0, 3.6, 6.0], "#fff4c8", material="neon", collide=False)
    b.cone([0.0, TOP + 27.0, CZ], [8.0, 3.6, 8.0], ABSINTHE_DARK, collide=False)
    b.cyl([0.0, TOP + 30.4, CZ], [0.6, 4.0, 0.6], GOLD, material="metal", collide=False)
    # the drum's own wall, cut to the slant in steps: 12 high, unseen
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            n = 11
            z0, z1 = CZ + sz * (AP + 1.2), CZ
            for i in range(n):
                a, c = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n
                x = max(slant(a), slant(c)) + 1.2
                b.box([sx * (x - 0.8), TOP + 6.0, (a + c) / 2.0], [1.6, 12.0, abs(c - a)], "#ffffff", alpha=0.0)
    for sz in (-1.0, 1.0):
        b.box([0.0, TOP + 6.0, CZ + sz * (AP + 0.6)], [RAD, 11.9, 1.1], "#ffffff", alpha=0.0)


# ===================================================== the middle of the house
def _bulbs(b: ArenaArea, axis: str, at: float, lo: float, hi: float, y: float, step: float = 1.6, size: float = 0.45,
           colour: str = LAMP) -> None:
    """A row of electric lamps along a wall or a beam, half sunk in it."""
    n = max(1, int((hi - lo) / step))
    for k in range(n):
        u = lo + (hi - lo) * (k + 0.5) / n
        p = [u, y, at] if axis == "x" else [at, y, u]
        b.box(p, [size, size, size], colour, material="neon", collide=False)


def _globe_lamp(b: ArenaArea, x: float, y: float, z: float, h: float = 6.0, metal: str = GOLD, globes: int = 3,
                colour: str = LAMP) -> None:
    """A lily of a lamp: a stem on a foot, its flowers globes of light."""
    b.cyl([x, y + 0.25, z], [1.8, 0.5, 1.8], metal, material="metal")
    b.cyl([x, y + h / 2.0 + 0.25, z], [0.36, h - 0.5, 0.36], metal, material="metal")
    b.box([x, y + h + 0.05, z], [2.4 if globes > 1 else 0.6, 0.3, 0.3], metal, material="metal", collide=False)
    if globes == 3:
        b.box([x, y + h + 0.4, z], [0.24, 0.5, 0.24], metal, material="metal", collide=False)
    for k in range(globes):
        dx = (k - (globes - 1) / 2.0) * 1.1
        b.sphere([x + dx, y + h + 0.75 + (0.35 if globes == 3 and k == 1 else 0.0), z], [1.0, 1.15, 1.0], colour, material="neon",
                 collide=False)


def _arch(b: ArenaArea, side: str, at: float, u: float, y: float, r: float, colour: str = GOLD, w: float = 0.6, d: float = 0.4,
          n: int = 9, lamp: str = "", flat: float = 1.0) -> None:
    """Half a ring of blocks on a wall's face, its springing at ``y``: the
    whiplash arch over every door of the place (lamps in it, if asked)."""
    out = 1.0 if side.endswith("-") else -1.0
    base = {"z-": 0.0, "z+": math.pi, "x-": math.pi / 2.0, "x+": -math.pi / 2.0}[side]
    for k in range(n):
        a = math.pi * (k + 0.5) / n
        du, dy = math.cos(a) * r, math.sin(a) * r * flat
        ln = math.pi * r / n * 1.12
        off = at + out * d / 2.0
        p = [u + du, y + dy, off] if side[0] == "z" else [off, y + dy, u + du]
        tilt = math.atan2(math.cos(a) * flat, -math.sin(a)) - math.pi / 2.0
        sign = 1.0 if side in ("z-", "x+") else -1.0
        b.box(p, [w, ln, d], colour, r=[0.0, base, sign * (tilt + math.pi / 2.0)], material="metal", collide=False)
        if lamp:
            q = [u + du, y + dy, at + out * (d + 0.1)] if side[0] == "z" else [at + out * (d + 0.1), y + dy, u + du]
            b.box(q, [0.4, 0.4, 0.4], lamp, r=[0.0, HAIR, 0.0], material="neon", collide=False)


def _coffers(b: ArenaArea, area: Tuple[float, float, float, float], y: float, colour: str, nx: int, nz: int, beam: str = GOLD_DARK,
             decal: str = "pal_coffer", deep: float = 0.5, holes: Sequence = (), metal: bool = True, solid: bool = False) -> None:
    """A ceiling in panels: beams both ways under the slab whose underside is
    ``y``, a painted panel in each square (none over ``holes``, the stairs')."""
    x0, x1, z0, z1 = area
    dx, dz = (x1 - x0) / nx, (z1 - z0) / nz
    clear = lambda r: not any(h[0] < r[1] - 0.05 and h[1] > r[0] + 0.05 and h[2] < r[3] - 0.05 and h[3] > r[2] + 0.05 for h in holes)  # noqa: E731
    for i in range(nx):
        for j in range(nz):
            cell = rect(x0 + dx * i, x0 + dx * (i + 1), z0 + dz * j, z0 + dz * (j + 1))
            for piece in (carve(cell, list(holes)) if holes else [cell]):
                ceiling(b, piece, y, colour, decal if piece[1] - piece[0] > 2.0 and piece[3] - piece[2] > 2.0 else "")
    m = "metal" if metal else ""
    for i in range(1, nx):
        for j in range(nz):
            x, a, c = x0 + dx * i, z0 + dz * j, z0 + dz * (j + 1)
            if clear((x - 0.3, x + 0.3, a, c)):
                b.box([x, y - deep / 2.0, (a + c) / 2.0], [0.5, deep, c - a], beam, material=m, collide=solid)
    for j in range(1, nz):
        for i in range(nx):
            z, a, c = z0 + dz * j, x0 + dx * i, x0 + dx * (i + 1)
            if clear((a, c, z - 0.3, z + 0.3)):
                b.box([(a + c) / 2.0, y - deep / 2.0 + 0.04, z], [c - a - 0.5, deep - 0.08, 0.5], beam, material=m, collide=solid)


def _finish(b: ArenaArea, g: Glasses, w: Walls, inner: Tuple[float, float, float, float], y0: float, y1: float, panel: str, colour: str,
            sides: Sequence[str] = ("x-", "x+", "z-", "z+"), wide: float = 6.4, foot: float = 0.0, head: float = 1.2, post: str = CREAM_DARK,
            cap: str = GOLD, skip: Sequence = (), cornice: str = GOLD, bulbs: str = "", gaps: Sequence = ()) -> None:
    """The walls of a room between whatever hangs on them already -- doors,
    windows, glasses, pictures (``skip``: side, from, to): painted panels
    with pilasters between, and a cornice over them (but for ``gaps``, where
    a stair goes up past it)."""
    x0, x1, z0, z1 = inner
    holes = w.holes_for(inner, y0, y1)
    for side in sides:
        axis, at, lo, hi = {"x-": ("z", x0, z0, z1), "x+": ("z", x1, z0, z1), "z-": ("x", z0, x0, x1), "z+": ("x", z1, x0, x1)}[side]
        out = 1.0 if side.endswith("-") else -1.0
        yaw = {"x-": math.pi / 2.0, "x+": -math.pi / 2.0, "z-": 0.0, "z+": math.pi}[side]

        def put(u, y, ln, h, d, c, **kw):
            off = at + out * d / 2.0
            b.box([off, y, u] if axis == "z" else [u, y, off], [d, h, ln] if axis == "z" else [ln, h, d], c, collide=False, **kw)

        taken = [(h[0] - 0.6, h[1] + 0.6) if h[2] > y0 else (h[0] - 0.15, h[1] + 0.15)
                 for h in holes[side] if h[3] > y0 + foot + 1.5 and h[2] < y1 - head - 0.5]
        for panes in g.rooms.values():
            for q in panes:
                if q[3] == "up" or abs(math.sin(q[3] - yaw)) > 0.05 or math.cos(q[3] - yaw) < 0.0:
                    continue
                px, pz = q[0] - b.ox, q[2] - b.oz
                if abs((px if axis == "z" else pz) - at) > 0.4 or q[1] - q[5] / 2.0 > y1 - 1.0 or q[1] + q[5] / 2.0 < y0 + 1.0:
                    continue
                u = pz if axis == "z" else px
                taken.append((u - q[4] / 2.0 - 0.7, u + q[4] / 2.0 + 0.7))
        taken += [(a, c) for s_, a, c in skip if s_ == side]
        free, cur = [], lo + 0.1
        for a, c in sorted(t for t in taken if t[1] > lo and t[0] < hi) + [(hi - 0.1, hi)]:
            if a - cur > 0.9:
                free.append((cur, min(a, hi - 0.1)))
            cur = max(cur, c)
        ya, yb = y0 + foot, y1 - head
        for a, c in free:
            ln = c - a
            n = max(1, int(round(ln / wide))) if ln >= 3.0 else 0
            posts = [a + 0.45] if ln < 2.2 else ([a + 0.45, c - 0.45] + [a + ln * k / n for k in range(1, n)] if n else [a + 0.45, c - 0.45])
            if post:
                for u in posts:
                    put(u, (ya + yb) / 2.0, 0.8, yb - ya, 0.17, post)
                    put(u, yb - 0.45, 1.1, 0.9, 0.32, cap, material="metal")
                    put(u, ya + 0.5, 1.0, 1.0, 0.28, cap, material="metal")
            for k in range(n):
                ua, uc = a + ln * k / n + (0.95 if k == 0 else 0.5), a + ln * (k + 1) / n - (0.95 if k == n - 1 else 0.5)
                if uc - ua > 1.2 and panel:
                    face = [at + out * 0.085, (ya + yb) / 2.0, (ua + uc) / 2.0] if axis == "z" else [(ua + uc) / 2.0, (ya + yb) / 2.0, at + out * 0.085]
                    b.box(face, [uc - ua, yb - ya - 0.5, 0.06], colour, r=[0.0, yaw, 0.0], collide=False, decal=panel)
        if cornice:
            over = [(h[0], h[1], h[2], h[3]) for h in holes[side]] + [(a, c, y0 - 1.0, y1 + 1.0) for s_, a, c in gaps if s_ == side]
            e0, e1 = (lo, hi) if axis == "z" else (lo + 0.42, hi - 0.42)
            openings(b, axis, at + out * 0.2, 0.4, e0, e1, y1 - 0.72, y1 - 0.02, cornice, over, material="metal", collide=False)
            openings(b, axis, at + out * 0.13, 0.26, e0, e1, y1 - 1.2, y1 - 0.74, post or cornice, over, collide=False)
            if bulbs:
                _bulbs(b, axis, at + out * 0.42, lo + 1.0, hi - 1.0, y1 - 0.4, 2.0, 0.36, bulbs)


def _dado(b: ArenaArea, w: Walls, inner: Tuple[float, float, float, float], y: float, h: float, colour: str, cap: str = GOLD,
          sides: Sequence[str] = ("x-", "x+", "z-", "z+")) -> None:
    """Panelling round the foot of a room's walls, open at its doors."""
    x0, x1, z0, z1 = inner
    holes = w.holes_for(inner, y, y + h + 0.4)
    for side in sides:
        axis, at, lo, hi = {"x-": ("z", x0, z0, z1), "x+": ("z", x1, z0, z1), "z-": ("x", z0, x0, x1), "z+": ("x", z1, x0, x1)}[side]
        out = 1.0 if side.endswith("-") else -1.0
        lo, hi = (lo, hi) if axis == "z" else (lo + 0.2, hi - 0.2)
        openings(b, axis, at + out * 0.09, 0.08, lo, hi, y, y + h, colour, holes[side], collide=False)
        openings(b, axis, at + out * 0.09, 0.08, lo, hi, y + h, y + h + 0.3, cap, holes[side], material="metal", collide=False)


def _lanes(b: ArenaArea, g: Glasses, w: Walls) -> None:
    """The stagehands' lanes behind the Hexagon's glass, on both floors:
    bare boards and dark paint, the drums' gears, what gets left there --
    and the corridors between them, hung with looking-glasses."""
    for sx in (-1.0, 1.0):
        x0, x1 = (CUT, HE) if sx > 0 else (HW, -CUT)
        for y0, y1 in ((G, C1), (U, C2)):
            inner = rect(x0, x1, *CORR)
            paint_room(b, w, inner, y0, y1, VIOLET_DARK, sides=("z-", "z+") + (("x+",) if sx > 0 else ("x-",)),
                       floor=CRIMSON)
            for z in (CORR[0] + 0.12, CORR[1] - 0.12):
                b.box([(x0 + x1) / 2.0, y0 + 0.21, z], [x1 - x0, 0.42, 0.14], GOLD_DARK, collide=False)
            for z, front in ((CORR[0] - P / 2.0, 1), (CORR[1] + P / 2.0, -1)):
                _looking_glass(b, g, "corridors", "x", z, P, *((26.0, 31.6) if sx > 0 else (-31.6, -26.0)), y0, front)
            for k in range(3):
                x = sx * (24.6 + k * 4.9)
                b.box([x, y1 - 0.2, CZ], [2.4, 0.4, 2.4], GOLD, material="metal", collide=False)
                b.box([x, y1 - 0.55, CZ], [1.6, 0.4, 1.6], LAMP, material="neon", collide=False)
        for sz in (-1.0, 1.0):
            za, zb = (ZN + H, CORR[0] - P) if sz < 0 else (CORR[1] + P, ZS - H)
            for y0, y1 in ((G, C1), (U, C2)):
                # boards, cut back from the glass, and a beam of cold light
                hole = [rect(*SECRET_HOLE)] if (sx > 0 and sz < 0 and y0 == G) else []
                n = 6
                for i in range(n):
                    a, c = za + (zb - za) * i / n, za + (zb - za) * (i + 1) / n
                    x = max(slant(a), slant(c)) + 1.0
                    for piece in carve(rect(*sorted((sx * x, sx * (HE - 0.02))), a, c), [(h[0] - 0.05, h[1] + 0.65, h[2], h[3] + 0.65) for h in hole]):
                        tiled(b, piece, y0, "#5a4256", "planks", 9.0)
                bx = sx * 33.0
                for z in (za + 3.0, zb - 3.0):
                    b.box([bx, y1 - 0.25, z], [0.8, 0.5, 3.0], IRON, collide=False)
                    b.box([bx, y1 - 0.6, z], [0.4, 0.3, 2.6], "#9a7aff", material="neon", collide=False)
            # the great gear that turns this corner's drum, on its shaft
            if not (sx > 0 and sz < 0):
                b.cyl([sx * 21.0, G + 1.0, CZ + sz * 14.5], [4.0, 2.0, 4.0], IRON, material="metal")
                b.cyl([sx * 21.0, G + 2.3, CZ + sz * 14.5], [3.0, 0.6, 3.0], BRASS, material="metal")
            stamp(b, [B(0.0, 0.0, 0.0, 1.8, 1.8, 1.8, WOOD), B(0.1, 1.8, 0.0, 1.4, 1.2, 1.4, WOOD_DARK)],
                  sx * 34.0, CZ + sz * 6.6 + (0.0 if sz < 0 else 0.4), G)
            place(b, "stage_lantern", sx * 33.6, CZ + sz * 21.0, U, 0, hide=False)
    # what is painted on the back walls, and the stools to sit on and watch
    for x, z, y in ((-24.0, -22.0, G), (24.6, -21.8, G), (-23.8, -5.6, U), (25.0, -6.4, U)):
        stamp(b, [C(0.0, 0.0, 0.0, 1.5, 1.7, 1.5, WOOD), C(0.0, 1.7, 0.0, 1.7, 0.2, 1.7, CRIMSON)], x, z, y)


def _crystal(b: ArenaArea, g: Glasses, w: Walls) -> None:
    """The crystal stairs: the hall north of the Hexagon."""
    inner = rect(HW, HE, IZ0, ZN - H)
    paint_room(b, w, inner, G, C1, "#a8d8ee", floor="")
    paint_room(b, w, inner, U, C2, "#bfe4f4")
    for piece in carve(inner, [rect(-26.0, -8.0, IZ0, -45.4), rect(8.0, 26.0, IZ0, -45.4)]):
        tiled(b, piece, G, "#d8ecf4", "pal_ice", 6.0)
    for lo, hi in ((HW, -26.0), (26.0, HE)):
        tiled(b, rect(lo, hi, IZ0, ZN - H), U, "#d8ecf4", "pal_ice", 6.0)
    tiled(b, rect(-26.0, 26.0, -45.0, ZN - H), U, "#d8ecf4", "pal_ice", 6.0)
    # tall mirrors between the ways on the hall's own wall, and at each end
    for u in (-24.2, 24.2):
        g.face("crystal", "z+", ZN - H, u, G + 1.0, G + 10.0, 5.4)
        _frame(b, "z+", ZN - H, u, G + 1.0, G + 10.0, 5.4, "#e8f8ff")
        g.step_out(u, G, ZN - H, math.pi)
    for sx in (-1.0, 1.0):
        g.face("crystal", "x+" if sx > 0 else "x-", sx * 35.4, -42.0, G + 1.0, G + 10.0, 5.0)
        _frame(b, "x+" if sx > 0 else "x-", sx * 35.4, -42.0, G + 1.0, G + 10.0, 5.0, "#e8f8ff")
    # the lanes' looking-glasses down here and on the landings
    for a, c in ((-19.2, -13.6), (13.6, 19.2)):
        _looking_glass(b, g, "crystal", "x", ZN, T, a, c, G, -1)
    for a, c in ((-33.0, -27.4), (27.4, 33.0)):
        _looking_glass(b, g, "crystal", "x", ZN, T, a, c, U, -1)
    # columns of ice down the sides of the way in, a lamp in each
    for x in (-6.4, 6.4):
        b.box([x, G + 0.6, -46.0], [2.0, 1.2, 2.0], "#5a9ac8")
        b.box([x, G + 6.8, -46.0], [1.2, 11.2, 1.2], "#bff0ff", material="glass", alpha=0.75)
        b.box([x, G + 6.8, -46.0], [0.5, 11.0, 0.5], WHITE_LAMP, material="neon", collide=False)
        b.box([x, U - 1.1, -46.0], [1.8, 0.8, 1.8], "#5a9ac8")
    for x in (-32.6, 32.6):
        _globe_lamp(b, x, U, -40.4, 6.0, "#7ab8d8", 3, WHITE_LAMP)
        stamp(b, fx.bench(5.0, "#bfe4f4", "#5a9ac8"), x, IZ0 + 1.2, U, 0)
    for x in (-10.0, 0.0, 10.0):
        b.box([x, C1 - 0.25, -42.0], [3.0, 0.5, 1.2], "#5a9ac8", collide=False)
        b.box([x, C1 - 0.6, -42.0], [2.4, 0.3, 0.8], WHITE_LAMP, material="neon", collide=False)


def _foyer(b: ArenaArea, g: Glasses, w: Walls) -> None:
    """The Foyer of the Peacocks: two tails of glass either side of the way
    into the Hexagon, ticket kiosks, the lamps like lilies."""
    inner = rect(-XV + P / 2.0, XV - P / 2.0, ZS + H, IZ1)
    paint_room(b, w, inner, G, C1, TEAL, floor=MARBLE, decal="pal_lilies")
    x0, x1, z0, z1 = inner
    for z in (z0 + 0.25, z1 - 0.25):
        b.box([0.0, C1 - 0.9, z], [x1 - x0, 1.1, 0.4], GOLD, material="metal", collide=False)
        _bulbs(b, "x", z + (0.2 if z < 20 else -0.2), x0 + 1.0, x1 - 1.0, C1 - 1.0)
    for x in (x0 + 0.25, x1 - 0.25):
        b.box([x, C1 - 0.9, (z0 + z1) / 2.0], [0.4, 1.1, z1 - z0 - 1.0], GOLD, material="metal", collide=False)
        _bulbs(b, "z", x + (0.2 if x < 0 else -0.2), z0 + 1.0, z1 - 1.0, C1 - 1.0)
    # ---- the peacocks: tails fanned over the two looking-glasses, an eye of
    # glass at the end of every feather
    for sx in (-1.0, 1.0):
        x = sx * 16.4
        for k in range(9):
            a = (k - 4) * 0.33
            for ring, (r0, r1, c) in enumerate(((2.0, 6.6, ABSINTHE_DARK), (6.4, 9.0, ABSINTHE))):
                if x + math.sin(a) * r1 > x1 - 0.4 or x + math.sin(a) * r1 < x0 + 0.4:
                    continue
                m = (r0 + r1) / 2.0
                b.box([x + math.sin(a) * m, G + 11.2 + math.cos(a) * m * 0.62 - 2.6, z0 + 0.14 + ring * 0.05 + (k % 2) * 0.03],
                      [0.9 + ring * 0.5, (r1 - r0) * 0.8, 0.12], c, r=[0.0, 0.0, -a], collide=False)
            px, py = x + math.sin(a) * 9.0, G + 11.2 + math.cos(a) * 9.0 * 0.62 - 2.6
            if x0 + 0.8 < px < x1 - 0.8:
                b.cyl([px, py, z0 + 0.24], [1.7, 0.2, 1.7], GOLD, r=[math.pi / 2.0, 0.0, 0.0], material="metal", collide=False)
                b.cyl([px, py, z0 + 0.32], [1.15, 0.2, 1.15], "#2ad0c0", r=[math.pi / 2.0, 0.0, 0.0], material="neon", collide=False)
                b.cyl([px, py, z0 + 0.40], [0.55, 0.2, 0.55], "#2a2ac8", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        a, c = (13.6, 19.2) if sx > 0 else (-19.2, -13.6)
        _looking_glass(b, g, "foyer", "x", ZS, T, a, c, G, 1)
        # and a true mirror between it and the door
        g.face("foyer", "z-", ZS + H, sx * 9.0, G + 1.0, G + 9.4, 6.0)
        _frame(b, "z-", ZS + H, sx * 9.0, G + 1.0, G + 9.4, 6.0)
        g.step_out(sx * 9.0, G, ZS + H, 0.0)
        # the kiosks, with their little domes
        kx = sx * 10.6
        stamp(b, [B(0.0, 0.0, 0.0, 4.4, 3.4, 4.4, TEAL_DARK), B(0.0, 3.4, 0.0, 5.0, 0.3, 5.0, GOLD, m="metal"),
                  B(-1.9, 3.7, -1.9, 0.4, 3.6, 0.4, GOLD, m="metal"), B(1.9, 3.7, -1.9, 0.4, 3.6, 0.4, GOLD, m="metal"),
                  B(-1.9, 3.7, 1.9, 0.4, 3.6, 0.4, GOLD, m="metal"), B(1.9, 3.7, 1.9, 0.4, 3.6, 0.4, GOLD, m="metal"),
                  B(0.0, 7.3, 0.0, 5.2, 0.5, 5.2, TEAL_DARK), S(0.0, 7.2, 0.0, 4.6, 3.6, 4.6, ABSINTHE),
                  C(0.0, 10.6, 0.0, 0.3, 1.4, 0.3, GOLD, m="metal")], kx, 25.0, G)
        for z in (14.6, 31.0):
            _globe_lamp(b, sx * 18.2, G, z if sx > 0 or z < 20 else 27.0, 7.0)
    # a round sofa under the crown of lamps, and what stands on it: a peacock
    # (clockwork: the script's)
    b.cyl([0.0, G + 0.8, 23.0], [7.0, 1.6, 7.0], CRIMSON)
    b.cyl([0.0, G + 2.4, 23.0], [3.4, 1.6, 3.4], CRIMSON_DARK)
    b.cyl([0.0, G + 3.7, 23.0], [2.0, 1.0, 2.0], GOLD, material="metal")
    letters(b, 0.0, G + 12.75, ZS + H + 0.05, "ILLUSIONS", 1.4, TEAL_DARK, GOLD, "z+", depth=0.2)


def _palm(b: ArenaArea, x: float, y: float, z: float, h: float = 9.0, s: float = 1.0, colour: str = "#3aa04a",
          trunk: str = "#8a6a3a") -> None:
    """A palm: a ringed trunk, long leaves that arch over and down."""
    n = max(1, int(h / 1.6))
    for k in range(n):
        b.box([x, y + h * (k + 0.5) / n, z], [(1.0 - 0.3 * k / n) * s, h / n - 0.04, (1.0 - 0.3 * k / n) * s],
              trunk if k % 2 else WOOD_DARK)
    top = y + h
    for k in range(8):
        a = k * math.pi / 4.0 + 0.2
        for r, dy, ln, tilt in ((1.3, 0.5, 2.8, -0.35), (3.4, 0.3, 2.4, 0.45), (5.0, -0.9, 2.0, 1.0)):
            b.box([x + math.sin(a) * r * s, top + dy * s, z + math.cos(a) * r * s], [1.0 * s, 0.14, ln * s],
                  colour if k % 2 else "#2f8a3a", r=[tilt, a, 0.0], collide=False)


def _side_rooms(b: ArenaArea, g: Glasses, w: Walls) -> None:
    """Either side of the foyer: the peacock stair, the Cafe of Mirrors;
    upstairs the boudoir and the director's office."""
    # ---- the peacock stair
    inner = rect(HW, -XV - P / 2.0, ZS + H, IZ1)
    paint_room(b, w, inner, G, C1, "#2f9a8a", floor="#c8a86a", decal="opera_parquet", floor_skip=[(DOWN_HOLE[0] - 0.45, DOWN_HOLE[1] + 0.6, DOWN_HOLE[2] - 0.02, DOWN_HOLE[3] + 0.45)])
    paint_room(b, w, inner, U, C2, ROSE, floor="#c8a86a", decal="opera_parquet",
               floor_skip=[(PEACOCK_HOLE[0] - 0.45, PEACOCK_HOLE[1] + 0.6, PEACOCK_HOLE[2] - 0.02, PEACOCK_HOLE[3] + 0.45)])
    _looking_glass(b, g, "stair", "x", ZS, T, -33.4, -27.8, G, 1)
    _looking_glass(b, g, "stair", "x", ZS, T, -34.0, -28.4, U, 1)
    _globe_lamp(b, -34.0, G, 13.4, 7.0)
    _globe_lamp(b, -28.6, G, 33.0, 7.0)
    place(b, "potted_plant", -34.2, 33.4, G, 0, hide=False)
    stamp(b, fx.bench(5.0, CRIMSON, GOLD_DARK), -34.6, 29.4, G, 1)
    # upstairs, the boudoir at the head of it: the mirror that is late
    g.face("boudoir", "z+", IZ1, -23.6, U + 0.8, U + 9.0, 5.0, whose="late")
    _frame(b, "z+", IZ1, -23.6, U + 0.8, U + 9.0, 5.0, "#f0c8d0")
    g.step_out(-23.6, U, IZ1, math.pi)
    stamp(b, fx.sofa(ROSE, 6.4, 3.0), -33.6, 27.0, U, 1)
    place(b, "footstool", -29.8, 27.0, U, 0, hide=False)
    place(b, "side_table", -34.0, 31.6, U, 0, hide=False)
    place(b, "rose_vase", -34.0, 31.6, U + 2.6, 0, hide=False)
    _globe_lamp(b, -28.0, U, 32.8, 6.0, GOLD, 1, "#ffd0e0")
    # ---- the Cafe of Mirrors: the zinc bar, its shelves on a glass, tables
    inner = rect(XV + P / 2.0, HE, ZS + H, IZ1)
    paint_room(b, w, inner, G, C1, "#c84a3a", floor=MARBLE, decal="harlequin")
    _looking_glass(b, g, "cafe", "x", ZS, T, 26.0, 31.6, G, 1)
    b.box([28.6, G + 1.7, 32.0], [9.0, 3.4, 1.8], WOOD_DARK)
    b.box([28.6, G + 3.5, 32.0], [9.4, 0.3, 2.2], "#c8d0d8", material="metal")
    for k in range(4):
        b.box([25.2 + k * 2.3, G + 1.8, 31.05], [1.8, 2.4, 0.1], CRIMSON, collide=False)
        place(b, "bar_stool", 25.4 + k * 2.2, 29.4, G, 0, hide=False)
    g.face("cafe", "z+", IZ1, 22.6 + 1.4, G + 4.4, G + 11.0, 5.6)
    b.box([24.0, G + 4.1, IZ1 - 0.45], [6.0, 0.24, 0.9], WOOD_DARK)
    for k in range(7):
        b.cyl([21.6 + k * 0.8, G + 4.22 + 0.7, IZ1 - 0.45], [0.42, 1.4, 0.42], (ABSINTHE, CRIMSON, "#3a6ac8", GOLD)[k % 4],
              material="glass", alpha=0.85, collide=False)
    for x, z in ((22.9, 14.6), (33.4, 28.4)):
        stamp(b, [C(0.0, 0.0, 0.0, 1.6, 0.2, 1.6, IRON), C(0.0, 0.2, 0.0, 0.4, TABLE_TOP - 0.2, 0.4, IRON, m="metal"),
                  C(0.0, TABLE_TOP, 0.0, 3.0, 0.2, 3.0, MARBLE)], x, z, G)
    for x, z, q in ((22.9, 17.2, 2), (22.9, 12.0, 0), (30.8, 27.6, 1)):
        place(b, "bistro_chair", x, z, G, q, hide=False)
    letters(b, 28.0, G + 11.4, ZS + H + 0.05, "CAFE DES GLACES", 1.0, "#64201a", GOLD, "z+", depth=0.16)
    # ---- the director's office, over it
    paint_room(b, w, inner, U, C2, "#2a4a3a", floor="#c8a86a", decal="opera_parquet")
    _looking_glass(b, g, "office", "x", ZS, T, 26.0, 31.6, U, 1)
    stamp(b, fx.table(7.4, 3.4, WOOD, WOOD_DARK), 28.4, 26.6, U)
    b.box([28.4, U + TABLE_TOP + 0.03, 26.6], [3.0, 0.06, 2.0], "#3a7a4a", collide=False)
    place(b, "armchair", 28.4, 29.8, U, 2, hide=False)
    place(b, "typewriter", 30.6, 26.6, U + TABLE_TOP, 2, hide=False)
    place(b, "mantel_clock", 26.0, 26.6, U + TABLE_TOP, 2, hide=False)
    stamp(b, fx.bookcase(6.0, 8.6, 1.8, WOOD_DARK, seed=1900), 23.8, ZS + H + 0.9, U, 0)
    stamp(b, [B(0.0, 0.0, 0.0, 3.0, 4.4, 2.6, "#3a3a44", m="metal"), C(0.0, 2.2, 1.34, 1.0, 0.12, 1.0, BRASS, m="metal")],
          34.0, 33.2, U, 3)
    place(b, "globe", 34.2, 14.0, U, 0, hide=False)
    wall_pic(b, "x+", HE, 15.8, U + 6.4, 1.1, 1.5, "pal_stamp", CREAM, GOLD_DARK)      # (no bigger than a stamp)
    # the board with the maze on it (its lines, and a lamp for everybody
    # lost in there: the script's)
    b.box([XV + P / 2.0 + 0.07, U + 6.2, 16.4], [0.14, 5.4, 6.9], INK, collide=False)
    _frame(b, "x-", XV + P / 2.0, 16.4, U + 3.5, U + 8.9, 6.9, GOLD_DARK, t=0.4, crest=False)


def _rose_room(b: ArenaArea, g: Glasses, w: Walls) -> None:
    """The Rose Room: the front's round window is a kaleidoscope of the
    river and everything over it; lit tiles underfoot."""
    inner = rect(-XV + P / 2.0, XV - P / 2.0, ZS + H, IZ1)
    paint_room(b, w, inner, U, C2, "#3a2468")
    x0, x1, z0, z1 = inner
    hues = ("#ff4a7a", "#ffb03a", "#f8f04a", "#4ae07a", "#3ac8f0", "#6a5aff", "#d84af0")
    n, m = 10, 6
    for i in range(n):
        for j in range(m):
            a, c = x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * j / m
            d = int(math.hypot((i - 4.5) * 1.0, (j - 5.5) * 1.0) * 1.3 + 0.5)
            slab_c = hues[d % len(hues)]
            b.box([a + (x1 - x0) / n / 2.0, U + 0.03, c + (z1 - z0) / m / 2.0], [(x1 - x0) / n - 0.16, 0.06, (z1 - z0) / m - 0.16],
                  slab_c, collide=False)
    covering(b, inner, U - 0.012, INK)
    # the window itself: a ring of brass, rays, the lens in the middle
    g.hang("lens", 0.0, U + 6.5, IZ1 - 0.1, math.pi, 10.8, 10.8, "rose")
    b.box([0.0, U + 6.5, Z1 - H], [11.2, 11.2, 0.2], "#4a2ac8", material="glass", alpha=0.5)
    for k in range(20):
        a = k * math.pi / 10.0
        b.box([math.sin(a) * 5.7, U + 6.5 + math.cos(a) * 5.7, IZ1 - 0.2], [1.9, 0.7, 0.6], GOLD, r=[0.0, 0.0, -a], material="metal",
              collide=False)
        b.box([math.sin(a) * 5.9, U + 6.5 + math.cos(a) * 5.9, Z1 + 0.25], [2.0, 0.9, 0.7], GOLD, r=[0.0, 0.0, -a], material="metal",
              collide=False)
    # two mirrors face each other down the room: it goes on for ever
    for sx in (-1.0, 1.0):
        side, at = ("x+", x1) if sx > 0 else ("x-", x0)
        g.face("rose", side, at, 30.6, U + 0.8, U + 10.0, 7.2)
        _frame(b, side, at, 30.6, U + 0.8, U + 10.0, 7.2)
        g.step_out(at, U, 30.6, -math.pi / 2.0 if sx > 0 else math.pi / 2.0)
    for x, z in ((-8.0, 24.0), (8.0, 24.0), (0.0, 18.0)):
        # the hand kaleidoscopes on their stands
        b.cyl([x, U + 0.3, z], [2.2, 0.6, 2.2], GOLD_DARK, material="metal")
        b.cyl([x, U + 2.0, z], [0.5, 2.8, 0.5], GOLD, material="metal")
        b.box([x, U + 3.9, z], [1.1, 1.1, 3.6], CRIMSON if x else TEAL)
        b.box([x, U + 3.9, z + 1.85], [1.3, 1.3, 0.2], GOLD, material="metal")
        b.box([x, U + 3.9, z - 1.85], [1.3, 1.3, 0.2], GOLD, material="metal")


# ================================================================ the maze
def _maze_plan() -> Tuple[dict, dict]:
    """What stands on every line of the maze between two cells: "m" a mirror
    both sides, "c" clear glass, "" nothing.  A way through every cell and no
    dead ends -- each is opened into its neighbour -- so there are always two
    ways out of anywhere; dealt from a seed, the same for ever."""
    rng = random.Random(1911)
    cells = [(i, j) for i in range(COLS) for j in range(ROWS)]
    shut = {}
    for i, j in cells:
        if i + 1 < COLS:
            shut[(i, j, i + 1, j)] = True
        if j + 1 < ROWS:
            shut[(i, j, i, j + 1)] = True

    def edge(p, q):
        return (*p, *q) if (*p, *q) in shut else (*q, *p)

    def near(p):
        i, j = p
        return [q for q in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)) if 0 <= q[0] < COLS and 0 <= q[1] < ROWS]

    seen, stack = {(2, 3)}, [(2, 3)]
    while stack:
        p = stack[-1]
        ways = [q for q in near(p) if q not in seen]
        if not ways:
            stack.pop()
            continue
        q = rng.choice(ways)
        shut[edge(p, q)] = False
        seen.add(q)
        stack.append(q)
    for p in cells:                                   # no dead ends
        walls = [q for q in near(p) if shut[edge(p, q)]]
        if len(near(p)) - len(walls) < 2 and walls:
            shut[edge(p, rng.choice(walls))] = False
    kinds = {e: "" if not on else ("c" if rng.random() < 0.26 else "m") for e, on in shut.items()}
    across = {(e[0], e[1]): k for e, k in kinds.items() if e[2] != e[0]}      # between (i, j) and (i + 1, j)
    down = {(e[0], e[1]): k for e, k in kinds.items() if e[3] != e[1]}        # between (i, j) and (i, j + 1)
    # the heart of it is a room of its own, two cells long
    down[(2, 2)] = ""
    return across, down


def _maze(b: ArenaArea, g: Glasses, w: Walls) -> None:
    """The Mirror Maze: lanes seven wide between walls of glass, a lamp on
    every post.  Follow the green ones and you are out."""
    room_ = rect(MX0, MX1, MZ0, MZ1)
    paint_room(b, w, room_, G, C1, NIGHT, ceil="#3a3068", ceil_skip=[_glass_floor()])
    across, down = _maze_plan()
    y0, y1 = G + 0.22, G + MAZE_H - 0.3
    opaque = []

    def wall_(axis, at, lo, hi, kind):
        m, ln = (lo + hi) / 2.0, hi - lo
        size = lambda t, h: [t, h, ln] if axis == "z" else [ln, h, t]        # noqa: E731
        p = lambda y: [at, y, m] if axis == "z" else [m, y, at]              # noqa: E731
        b.box(p(G + 0.11), size(0.5, 0.22), GOLD, material="metal")
        b.box(p(G + MAZE_H - 0.15), size(0.5, 0.3), GOLD, material="metal")
        if kind == "m":
            b.box(p((y0 + y1) / 2.0), size(0.24, y1 - y0), "#6a7a9a")
            if axis == "z":
                g.hang("maze", at + 0.15, (y0 + y1) / 2.0, m, math.pi / 2.0, ln, y1 - y0)
                g.hang("maze", at - 0.15, (y0 + y1) / 2.0, m, -math.pi / 2.0, ln, y1 - y0)
                opaque.append((at - 0.1, at + 0.1, lo, hi, G, C1))
            else:
                g.hang("maze", m, (y0 + y1) / 2.0, at + 0.15, 0.0, ln, y1 - y0)
                g.hang("maze", m, (y0 + y1) / 2.0, at - 0.15, math.pi, ln, y1 - y0)
                opaque.append((lo, hi, at - 0.1, at + 0.1, G, C1))
        else:
            b.box(p((y0 + y1) / 2.0), size(0.16, y1 - y0), "#bfe8f4", material="glass", alpha=0.16)

    for (i, j), kind in sorted(across.items()):
        if kind:
            wall_("z", XL[i + 1], ZL[j] + 0.3, ZL[j + 1] - 0.3, kind)
    for (i, j), kind in sorted(down.items()):
        if kind:
            wall_("x", ZL[j + 1], XL[i] + 0.3, XL[i + 1] - 0.3, kind)
    # ---- the room's own walls are glass too, but at the ways out
    ways = {("x+", 5), ("x+", 2), ("z-", 1), ("z+", 1)}
    for j in range(ROWS):
        for side, at in (("x-", MX0), ("x+", MX1)):
            if (side, j) not in ways:
                g.face("maze", side, at + (0.1 if side == "x-" else -0.1), (ZL[j] + ZL[j + 1]) / 2.0, y0, y1, ZL[j + 1] - ZL[j] - 0.6)
    for i in range(COLS):
        for side, at in (("z-", MZ0), ("z+", MZ1)):
            if (side, i) not in ways:
                g.face("maze", side, at + (0.1 if side == "z-" else -0.1), (XL[i] + XL[i + 1]) / 2.0, y0, y1, XL[i + 1] - XL[i] - 0.6)
    _looking_glass(b, g, "maze", "z", XW, T, -36.9, -31.3, G, -1)
    # ---- posts, a globe on each: green along the way from the east door to
    # the south one, white everywhere else
    green = {(4, 6), (3, 6), (2, 6), (1, 6), (4, 5)}
    for i in range(COLS + 1):
        for j in range(ROWS + 1):
            x, z = XL[i], ZL[j]
            x += 0.3 if i == 0 else (-0.3 if i == COLS else 0.0)
            z += 0.3 if j == 0 else (-0.3 if j == ROWS else 0.0)
            b.box([x, G + MAZE_H / 2.0, z], [0.6, MAZE_H, 0.6], GOLD, material="metal")
            lit = "#8aff6a" if (i, j) in green else WHITE_LAMP
            b.sphere([x, G + MAZE_H + 0.55, z], [1.2, 1.2, 1.2], lit, material="neon", collide=False)
    # ---- the floor: a star in each cell, a line of light round it
    for i in range(COLS):
        for j in range(ROWS):
            x0, x1, z0, z1 = XL[i], XL[i + 1], ZL[j], ZL[j + 1]
            covering(b, rect(x0, x1, z0, z1), G, "#2a2050" if (i + j) % 2 else "#4a2a78", "")
            b.box([(x0 + x1) / 2.0, G + 0.06, (z0 + z1) / 2.0], [x1 - x0 - 1.6, 0.04, z1 - z0 - 1.6],
                  "#c8b8ff" if (i + j) % 2 else "#ffd8f0", collide=False, decal="pal_star")["dw"] = 1
    # the heart: the mirror you are not in, a moustache left on another
    hx = (XL[2] + XL[3]) / 2.0
    g.rooms["maze"] = [q for q in g.rooms["maze"]
                       if not (abs(q[0] - b.ox - hx) < 0.1 and abs(q[2] - b.oz - (ZL[4] - 0.15)) < 0.1)]
    if down.get((2, 3)) != "m":
        wall_("x", ZL[4], XL[2] + 0.3, XL[3] - 0.3, "m")
        g.rooms["maze"] = [q for q in g.rooms["maze"]
                           if not (abs(q[0] - b.ox - hx) < 0.1 and abs(q[2] - b.oz - (ZL[4] - 0.15)) < 0.1)]
    g.hang("maze", hx, (y0 + y1) / 2.0, ZL[4] - 0.15, math.pi, PX - 0.6, y1 - y0, whose="nobody")
    # (on the glass at your right hand as you look for yourself: just the
    # height for anybody who stands up to it)
    b.add("mustache", [XL[3] - 0.18, G + 4.74, (ZL[3] + ZL[4]) / 2.0], [0.86, 0.34, 0.05], "#1a1216", r=[0.0, -math.pi / 2.0 + HAIR, 0.0], collide=False)
    b.cyl([hx, G + 0.4, ZL[3]], [3.4, 0.8, 3.4], GOLD_DARK, material="metal")
    b.cyl([hx, G + 0.85, ZL[3]], [2.8, 0.1, 2.8], "#8aff6a", material="neon")
    b.cyl([hx, G + 2.2, ZL[3]], [0.4, 2.6, 0.4], GOLD, material="metal")
    b.sphere([hx, G + 4.0, ZL[3]], [1.6, 1.6, 1.6], "#c8ffb0", material="neon")
    for i, j, yaw in ((0, 0, 0.0), (4, 0, 0.0), (0, 3, math.pi / 2.0), (4, 3, -math.pi / 2.0), (2, 6, math.pi)):
        x, z = (XL[i] + XL[i + 1]) / 2.0, (ZL[j] + ZL[j + 1]) / 2.0
        b.mark("glass", x, G, z, yaw=round(yaw, 3))
    # ---- overhead, the Glass Floor on its iron: a beam over every line
    fx0, fx1, fz0, fz1 = _glass_floor()
    for i in range(1, COLS):
        b.box([XL[i], C1 - 0.45, (fz0 + fz1) / 2.0], [0.7, 0.9, fz1 - fz0], IRON, material="metal")
    for j in range(1, ROWS):
        for i in range(1, COLS - 1):
            b.box([(XL[i] + XL[i + 1]) / 2.0, C1 - 0.4, ZL[j]], [XL[i + 1] - XL[i] - 0.7, 0.8, 0.7], IRON, material="metal")
    for i in range(1, COLS - 1):
        for j in range(1, ROWS - 1):
            slab(b, rect(XL[i], XL[i + 1], ZL[j], ZL[j + 1]), U, U - C1, "#a8ecf8" if (i + j) % 2 else "#c8d8ff", material="glass",
                 alpha=0.34)
    room_box = [MX0 - 1.0, MX1 + 14.0, MZ0 - 6.0, MZ1 + 10.0, G - 2.0, U + 6.0]
    g.room("maze", [[MX0, MX1 + 14.0, MZ0 - 6.0, MZ1 + 9.0, G, C1 + 0.4]], [room_box], walls=opaque, dark="#1a1638")


def _posters(b: ArenaArea, g: Glasses, w: Walls) -> None:
    """The Gallery of Posters: the walls dance (the script's legs), a
    column of bills, the way out to the street."""
    inner = rect(IX0, WW, -1.4, 12.0)
    paint_room(b, w, inner, G, C1, "#e8c060", floor="#e8dcc0", decal="harlequin")
    _dado(b, w, inner, G, 3.2, CRIMSON_DARK)
    # the bills: (wall, along it, picture)
    for side, at, u, pic in (("z+", 12.0, -67.0, "pal_cancan"), ("z+", 12.0, -45.4, "pal_wheel"), ("z-", -1.4, -70.0, "pal_electra"),
                             ("z-", -1.4, -53.0, "pal_cancan"), ("z-", -1.4, -45.0, "pal_verte"), ("x+", WW, 5.4, "pal_balloon")):
        wall_pic(b, side, at, u, G + 8.0, 5.8, 7.6, pic, CREAM, GOLD)
        # a hood of lamps over each
        if side[0] == "z":
            s = 1.0 if side == "z-" else -1.0
            b.box([u, G + 12.3, at + s * 0.4], [6.6, 0.4, 0.8], GOLD_DARK, material="metal", collide=False)
            _bulbs(b, "x", at + s * 0.6, u - 2.8, u + 2.8, G + 12.05, 0.8, 0.36)
    # the bill-poster's column, his ladder and his paste
    b.cyl([-61.0, G + 0.5, 5.4], [5.0, 1.0, 5.0], ABSINTHE_DARK)
    b.cyl([-61.0, G + 4.4, 5.4], [4.0, 6.8, 4.0], CREAM, decal="pal_bills")["dw"] = 1
    b.cyl([-61.0, G + 8.2, 5.4], [5.4, 0.8, 5.4], ABSINTHE_DARK)
    b.cone([-61.0, G + 9.6, 5.4], [5.0, 2.0, 5.0], ABSINTHE)
    b.sphere([-61.0, G + 10.9, 5.4], [0.8, 0.8, 0.8], GOLD, material="metal")
    place(b, "step_ladder", -48.0, 9.6, G, 0, hide=False)
    place(b, "paint_can", -50.6, 10.0, G, 0, hide=False)
    for x in (-52.0, -41.0):
        stamp(b, fx.bench(6.0, CRIMSON, GOLD_DARK), x, 5.6, G, 0)
    for x in (-66.0, -54.0, -42.0):
        b.box([x, C1 - 0.2, 5.4], [3.0, 0.4, 3.0], GOLD, material="metal", collide=False)
        b.box([x, C1 - 0.6, 5.4], [2.2, 0.5, 2.2], LAMP, material="neon", collide=False)
    place(b, "potted_plant", -71.4, 10.6, G, 0, hide=False)
    place(b, "potted_plant", -71.4, 0.0, G, 0, hide=False)


def _horn(b: ArenaArea, x: float, y: float, z: float, yaw: float, s: float, colour: str, stem: float = 0.0, up: float = 0.35) -> None:
    """A phonograph's horn, a great brass flower: its mouth (at x, y, z,
    ``s`` across) looks ``yaw`` and ``up`` a little.  ``stem`` grows it on a
    stalk from the floor, that far down."""
    d = (math.sin(yaw) * math.cos(up), math.sin(up), math.cos(yaw) * math.cos(up))
    turn = [-(math.pi / 2.0 + up), yaw, 0.0]
    long = s * 1.12

    def on(k):
        return [x + d[0] * k, y + d[1] * k, z + d[2] * k]

    b.add("bell", on(-long / 2.0), [s, long, s], colour, r=turn, material="metal", collide=False)
    b.add("disc", on(0.05), [s * 0.99, s * 0.99, 0.1], colour, r=[-up, yaw, 0.0], decal="pal_horn", collide=False)
    b.add("torus", on(0.0), [s * 1.1, s * 0.5, s * 1.1], colour, r=turn, material="metal", collide=False)
    if stem:
        q = on(-long)
        b.sphere(q, [s * 0.26, s * 0.26, s * 0.26], colour, r=[0.0, HAIR, 0.0], material="metal", collide=False)
        foot = y - stem
        b.cyl([q[0], (q[1] + foot) / 2.0, q[2]], [0.34, q[1] - foot, 0.34], ABSINTHE_DARK, material="metal")
        for k, a in ((0.45, 0.7), (0.7, -0.9)):
            b.add("leaf", [q[0] + math.sin(yaw + a) * 0.7, foot + (q[1] - foot) * k, q[2] + math.cos(yaw + a) * 0.7], [0.9, 2.0, 0.2], ABSINTHE,
                  r=[0.9, yaw + a, 0.0], collide=False)


def _salon(b: ArenaArea, g: Glasses, w: Walls) -> None:
    """The Phonograph Salon: a garden of horns.  The great machine in the
    middle turns a cylinder as big as a barrel; the listening booths."""
    inner = rect(IX0, WW, 12.6, IZ1)
    paint_room(b, w, inner, G, C1, CRIMSON, floor=CRIMSON_DARK, decal="opera_parquet")
    b.box([-54.6, G + 0.05, 23.6], [22.0, 0.06, 14.0], "#7a1630", collide=False)
    b.box([-54.6, G + 0.09, 23.6], [20.6, 0.06, 12.6], "#c85a3a", collide=False)
    # ---- the great phonograph: its case, the works, the horn (the script
    # turns the cylinder and sings)
    b.box([-54.6, G + 0.8, 23.6], [9.0, 1.6, 6.4], WOOD_DARK)
    b.box([-54.6, G + 2.5, 23.6], [8.0, 1.8, 5.4], WOOD)
    b.box([-54.6, G + 3.5, 23.6], [8.4, 0.24, 5.8], BRASS, material="metal")
    for x in (-57.6, -51.6):
        b.box([x, G + 4.7, 23.6], [0.8, 2.2, 1.6], BRASS, material="metal")
    _horn(b, *PHONO, math.pi / 2.0, 6.8, GOLD, up=0.42)
    b.cyl([-55.0, G + 5.2, 21.8], [0.4, 3.4, 0.4], BRASS, material="metal")
    b.box([-55.0, G + 6.9, 22.7], [0.5, 0.4, 2.2], BRASS, material="metal")
    # ---- the horns along the walls: a hedge of brass flowers
    rng = random.Random(78)
    hues = (GOLD, COPPER, ROSE, ABSINTHE, "#6aa8e8", GOLD)
    for x in (-70.4, -66.6, -62.0, -47.6, -43.4, -39.4):
        h = rng.uniform(5.0, 8.4)
        s = rng.uniform(2.6, 3.7)
        _horn(b, x, G + h, 13.9 + s * 1.05, 0.0, s, hues[int(abs(x)) % 6], stem=h)
        b.cyl([x, G + 0.4, 13.9], [2.0, 0.8, 2.0], WOOD_DARK)
    for z in (17.4, 23.6, 29.8):
        h = rng.uniform(4.8, 7.6)
        s = rng.uniform(2.6, 3.6)
        _horn(b, IX0 + 1.4 + s * 1.05, G + h, z, math.pi / 2.0, s, hues[int(z) % 6], stem=h)
        b.cyl([IX0 + 1.4, G + 0.4, z], [2.0, 0.8, 2.0], WOOD_DARK)
    # ---- the listening booths by the windows, a little machine in each
    for x in (-67.2, -54.6, -42.0):
        stamp(b, fx.table(4.0, 2.6, WOOD, WOOD_DARK), x, 32.6, G)
        place(b, "gramophone", x, 32.6, G + TABLE_TOP, 2, hide=False)
        place(b, "dining_chair", x - 3.0, 32.6, G, 1, hide=False)
    for x in (-61.0, -48.2):
        b.box([x, G + 4.0, 33.6], [0.5, 8.0, 2.4], WOOD_DARK)
        b.box([x, G + 8.2, 33.6], [0.7, 0.4, 2.4], GOLD, material="metal")
    g.face("salon", "x+", WW, 31.4, G + 1.0, G + 10.0, 5.6)
    _frame(b, "x+", WW, 31.4, G + 1.0, G + 10.0, 5.6)
    g.step_out(WW, G, 31.4, -math.pi / 2.0)
    for x in (-66.0, -43.2):
        hang(b, fx.pendant(2.6, CRIMSON, LAMP), x, C1, 23.6)
    letters(b, -54.6, G + 11.8, 12.6 + 0.05, "MAISON ECHO", 1.3, CRIMSON_DARK, GOLD, "z+", depth=0.18)


def _glass_room(b: ArenaArea, g: Glasses, w: Walls) -> None:
    """The Glass Floor: a room of crystal over the maze.  You can see who
    is lost down there; they can see your feet."""
    inner = rect(IX0, WW, IZ0, -2.0)
    pit = _glass_floor()
    paint_room(b, w, inner, U, C2, "#9ad8e8")
    for piece in carve(inner, [pit]):
        tiled(b, piece, U, "#e8f4f8", "pal_ice", 7.2)
    x0, x1, z0, z1 = pit
    for z in (z0, z1):
        b.box([(x0 + x1) / 2.0, U + 0.04, z], [x1 - x0, 0.08, 0.7], IRON, collide=False)
    for x in (x0, x1):
        b.box([x, U + 0.05, (z0 + z1) / 2.0], [0.7, 0.1, z1 - z0], IRON, collide=False)
    # ---- the glass menagerie, on plinths round the edge
    ice, blue = "#d8f8ff", "#8ad8ff"

    def beast(parts, x, z, q=0):
        stamp(b, [B(0.0, 0.0, 0.0, 4.2, 1.8, 4.2, "#4a6a9a"), B(0.0, 1.8, 0.0, 4.6, 0.3, 4.6, WHITE_LAMP)], x, z, U)
        stamp(b, [dict(p, m="glass", a=0.72) for p in parts], x, z, U + 2.1, q)

    giraffe = [B(sx * 0.6, 0.0, sz * 0.9, 0.4, 2.4, 0.4, ice) for sx in (-1, 1) for sz in (-1, 1)] + [
        B(0.0, 2.4, 0.0, 1.7, 1.4, 2.6, blue), B(0.0, 3.4, 1.1, 0.7, 3.4, 0.7, ice), B(0.0, 6.6, 1.5, 0.8, 0.8, 1.6, blue)]
    bear = [B(sx * 0.7, 0.0, sz * 1.0, 0.8, 1.2, 0.8, ice) for sx in (-1, 1) for sz in (-1, 1)] + [
        B(0.0, 1.2, 0.0, 2.4, 1.8, 3.2, blue), B(0.0, 2.0, 1.9, 1.4, 1.2, 1.4, ice), B(0.0, 2.1, 2.8, 0.7, 0.6, 0.5, blue)]
    horse = [B(sx * 0.6, 0.0, sz * 1.0, 0.4, 1.9, 0.4, ice) for sx in (-1, 1) for sz in (-1, 1)] + [
        B(0.0, 1.9, 0.0, 1.5, 1.3, 2.8, blue), B(0.0, 2.8, 1.3, 0.7, 1.8, 0.8, ice), B(0.0, 4.2, 1.8, 0.8, 0.8, 1.5, blue),
        B(0.0, 5.0, 2.1, 0.2, 1.6, 0.2, "#fff0a8")]
    owl = [B(0.0, 0.0, 0.0, 1.8, 2.8, 1.4, blue), B(-1.1, 0.4, 0.0, 0.4, 2.0, 1.2, ice), B(1.1, 0.4, 0.0, 0.4, 2.0, 1.2, ice)]      # (its head turns: the script's)
    for parts, x, z, q in ((giraffe, -40.0, -47.4, 3), (bear, -54.6, -47.4, 0), (horse, -69.0, -47.4, 1), (owl, -39.6, -5.4, 2),
                           (bear, -39.8, -27.0, 3), (horse, -69.0, -33.0, 1)):
        beast(parts, x, z, q)
    # crystal trees at the corners of the glass, lights in the boughs
    for x, z in ((x0 - 1.6, z1 + 2.6), (x1 + 1.8, z0 + 4.0), (x0 - 1.6, z0 + 2.0)):
        b.box([x, U + 0.4, z], [2.4, 0.8, 2.4], "#4a6a9a")
        b.box([x, U + 4.4, z], [0.6, 7.2, 0.6], ice, material="glass", alpha=0.8)
        for k in range(8):
            a, h = k * math.pi / 4.0 + 0.1, 4.0 + (k % 4) * 1.2
            b.box([x + math.sin(a) * 1.0, U + h + 0.6, z + math.cos(a) * 1.0], [0.24, 0.24, 2.2], ice, r=[-0.6, a, 0.0],
                  material="glass", alpha=0.8, collide=False)
            b.box([x + math.sin(a) * 1.9, U + h + 1.3, z + math.cos(a) * 1.9], [0.44, 0.7, 0.44], (WHITE_LAMP, "#a8e8ff", "#ffd8f8")[k % 3],
                  r=[0.0, a, 0.0], material="neon", collide=False)
    for x, z in ((-62.0, -20.0), (-47.4, -34.0)):
        b.box([x, C2 - 0.2, z], [3.0, 0.4, 3.0], "#8ab8d8", collide=False)
        b.box([x, C2 - 0.6, z], [2.2, 0.5, 2.2], WHITE_LAMP, material="neon", collide=False)


def _fat_and_thin(b: ArenaArea, g: Glasses, w: Walls) -> None:
    """The Gallery of Fat and Thin: every glass here tells lies.  In one
    alcove you are somebody else."""
    inner = rect(IX0, WW, -1.4, IZ1)
    paint_room(b, w, inner, U, C2, ABSINTHE, floor="#f2f0e4", decal="harlequin")
    x0, x1, z0, z1 = inner
    # the crooked glasses along the walls: (side, at, along, sort, frame)
    crooked = (("z-", z0, -68.6, "stout", CRIMSON), ("z-", z0, -47.0, "thin", VIOLET), ("z-", z0, -40.6, "waves", TEAL),
               ("x+", x1, 5.0, "under", GOLD), ("x+", x1, 21.4, "pinched", CRIMSON), ("x+", x1, 29.4, "stout", TEAL),
               ("x-", x0, 11.0, "waves", CRIMSON), ("x-", x0, 22.6, "thin", TEAL), ("z+", z1, -61.0, "pinched", VIOLET),
               ("z+", z1, -48.2, "under", CRIMSON))
    for side, at, u, sort, c in crooked:
        g.face("lies", side, at, u, U + 0.8, U + 9.4, 4.8, sort=sort)
        _frame(b, side, at, u, U + 0.8, U + 9.4, 4.8, c, t=0.7, metal=False)
        if sort in ("stout", "waves"):
            yaw = {"x-": math.pi / 2.0, "x+": -math.pi / 2.0, "z-": 0.0, "z+": math.pi}[side]
            g.step_out(at if side[0] == "x" else u, U, u if side[0] == "x" else at, yaw)
    # ---- the island in the middle: four glasses back to back on a step,
    # one that is true, one that shows you as somebody else
    cx, cz = -55.0, 15.6
    b.box([cx, U + 0.25, cz], [8.6, 0.5, 8.6], GOLD_DARK, material="metal")
    b.box([cx, U + 5.2, cz], [6.4, 9.4, 6.4], CRIMSON_DARK)
    b.box([cx, U + 10.1, cz], [7.4, 0.5, 7.4], GOLD, material="metal")
    b.cone([cx, U + 11.2, cz], [5.0, 1.8, 5.0], CRIMSON, collide=False)
    for side, at, u, sort, whose in (("z-", cz + 3.2, cx, "true", "other"), ("z+", cz - 3.2, cx, "stout", ""),
                                     ("x-", cx + 3.2, cz, "true", "late"), ("x+", cx - 3.2, cz, "thin", "")):
        g.face("lies", side, at, u, U + 0.9, U + 9.4, 5.2, sort=sort, whose=whose)
        _frame(b, side, at, u, U + 0.9, U + 9.4, 5.2, GOLD, crest=False)
    # ---- the laughing man in his glass case (the script winds him up)
    b.box([-41.0, U + 1.4, 12.8], [4.4, 2.8, 4.0], CRIMSON)
    for dx in (-2.0, 2.0):
        for dz in (-1.8, 1.8):
            b.box([-41.0 + dx, U + 5.4, 12.8 + dz], [0.3, 5.2, 0.3], GOLD, material="metal")
    b.box([-41.0, U + 5.4, 12.8], [3.9, 5.2, 3.5], "#d8f0f8", material="glass", alpha=0.18)
    b.box([-41.0, U + 8.3, 12.8], [4.8, 0.6, 4.4], CRIMSON)
    b.box([-41.0, U + 1.5, 14.85], [3.6, 1.2, 0.1], CREAM, collide=False, decal=sign_decal("RIRE GARANTI", CREAM, CRIMSON, 3.0))
    for x, z in ((-68.0, 4.6), (-45.6, 26.6), (-66.0, 28.6)):
        stamp(b, [C(0.0, 0.0, 0.0, 3.6, 1.6, 3.6, (CRIMSON, TEAL, VIOLET)[int(abs(x)) % 3]), C(0.0, 1.6, 0.0, 3.8, 0.2, 3.8, GOLD, m="metal")], x, z, U)
    for x in (-64.0, -46.0):
        for z in (6.6, 24.6):
            hang(b, fx.pendant(2.4, CRIMSON if x < -50 else TEAL, LAMP), x, C2, z)


# ============================================================== the theatre
def _theatre(b: ArenaArea, g: Glasses, w: Walls) -> None:
    """The Theatre of the Fairy Electricity: the boards, the silk that dances
    in coloured light, and behind it the moving pictures -- which are of the
    house, this minute."""
    hall = rect(WE, IX1, -38.0 + H, -5.0)
    paint_room(b, w, hall, G, C1, "#34205e", floor="#5a1a34", sides=("x-", "x+", "z+"))
    upper = rect(WE, IX1, -32.4, -5.0)
    paint_room(b, w, upper, U - 0.6, C2, "#34205e")
    for i in range(3):
        for j in range(2):
            ceiling(b, rect(WE + (IX1 - WE) * i / 3.0, WE + (IX1 - WE) * (i + 1) / 3.0, -32.4 + 13.7 * j, -32.4 + 13.7 * (j + 1)), C2, "#1c1444", "pal_stars")
    x0, x1, z0, z1 = hall
    _dado(b, w, hall, G, 3.2, CRIMSON_DARK, sides=("x-", "x+", "z+"))
    # ---- the boards and the wings either side of them
    slab(b, rect(42.4, 66.4, IZ0, -36.6), STAGE, STAGE - G, WOOD_DARK)
    tiled(b, rect(42.4, 66.4, IZ0, -36.6), STAGE, "#a8744a", "planks", 9.0)
    for lo, hi in ((WE, 42.4), (66.4, IX1)):
        tiled(b, rect(lo, hi, IZ0, -38.0 - H), G, "#6a5270", "planks", 9.0)
        b.box([(lo + hi) / 2.0, C1 - 0.2, -45.0], [0.6, 0.4, 6.0], "#9a7aff", material="neon", collide=False)
    # steps up to the boards from the wings and from the house
    for near, far in ((38.8, 42.4), (70.0, 66.4)):
        flight(b, "x", near, far, -44.6, -39.2, G, STAGE, WOOD, fill=G, rise=1.4)
    for lo in (43.6, 59.6):
        flight(b, "z", -33.0, -36.6, lo, lo + 5.6, G, STAGE, WOOD, fill=G, rise=1.4)
    ceiling(b, rect(WE, IX1, IZ0, -38.0 - H), C1, "#241a3a")
    # the back wall's cloth: the picture on it is live
    b.box([54.4, STAGE + 5.0, IZ0 + 0.1], [15.4, 9.4, 0.16], "#e8e0d0", collide=False)
    b.box([54.4, STAGE + 5.0, IZ0 + 0.05], [17.0, 10.8, 0.08], INK, collide=False)
    g.hang("film", 54.4, STAGE + 5.0, IZ0 + 0.24, 0.0, 14.6, 8.6, "film")
    # ---- the proscenium: gold, a mask over it, shells along the front
    for x in (43.0, 65.8):
        b.box([x, (STAGE + C1 - 1.4) / 2.0, -38.0 + H + 0.3], [1.2, C1 - 1.4 - STAGE, 0.6], GOLD, material="metal")
    b.box([54.4, C1 - 0.7, -38.0 + H + 0.3], [24.4, 1.4, 0.6], GOLD, material="metal")
    _bulbs(b, "x", -38.0 + H + 0.66, 43.6, 65.2, C1 - 0.7, 1.35)
    b.box([54.4, C1 - 2.4, -38.0], [22.0, 2.4, 0.5], CRIMSON, collide=False)
    for k in range(10):
        b.box([45.0 + k * 2.1, C1 - 3.8, -38.0], [0.8, 0.5, 0.52], GOLD, material="metal", collide=False)
    for k in range(9):
        b.box([45.6 + k * 2.2, STAGE + 0.35, -37.0], [1.3, 0.7, 0.5], GOLD, material="metal")
        b.box([45.6 + k * 2.2, STAGE + 0.3, -37.3], [0.9, 0.4, 0.2], LAMP, material="neon", collide=False)
    # ---- the seats: four rows, an aisle up the middle and one each side
    for k, z in enumerate((-29.6, -26.4, -23.2, -20.0)):
        y = G + 0.45 * k
        if k:
            slab(b, rect(42.4, 66.4, z - 1.6, z + 1.6), y, y - G, "#5a1a34")
        for lo, hi in ((43.2, 51.4), (57.4, 65.6)):
            b.box([(lo + hi) / 2.0, y + 0.75, z], [hi - lo, 1.5, 1.5], CRIMSON)
            b.box([(lo + hi) / 2.0, y + 1.8, z + 0.95], [hi - lo, 3.6, 0.4], CRIMSON_DARK)
            b.box([(lo + hi) / 2.0, y + 3.7, z + 0.95], [hi - lo, 0.2, 0.44], GOLD, material="metal")
            for j in range(1, 4):
                b.box([lo + (hi - lo) * j / 4.0, y + 1.7, z + 0.05], [0.24, 0.5, 1.3], WOOD_DARK)
    # ---- the pianist's upright, by the steps
    b.box([40.0, G + 2.2, -34.6], [4.6, 4.4, 1.6], WOOD_DARK)
    b.box([40.0, G + 2.7, -33.5], [4.4, 0.3, 0.9], WHITE)
    b.box([40.0, G + 0.9, -30.9], [2.2, 1.8, 1.4], INK)
    # ---- the way along the side upstairs, and the box at the back: the
    # projector on its stand looks over the rail
    rail(b, "z", 42.6, -32.4, -14.4, U, CRIMSON_DARK, cap=GOLD, t=0.4)
    rail(b, "x", -14.2, 42.4, IX1, U, CRIMSON_DARK, cap=GOLD, t=0.4)
    paint_room(b, w, rect(WE, IX1, -14.0, -5.0), U, C2, "#4a2a6a", floor="#7a2440", sides=())
    tiled(b, rect(WE, 42.4, -32.4, -14.0), U, "#7a2440", "planks", 9.0)
    ceiling(b, rect(WE, 42.8, -32.4, -14.4), C1, CREAM_DARK)
    ceiling(b, rect(WE, IX1, -14.4, -5.0), C1, CREAM_DARK)
    for x in (39.0, 48.0, 57.0, 66.0):
        b.box([x, C1 - 0.2, -9.4], [1.8, 0.4, 1.8], GOLD, material="metal", collide=False)
        b.box([x, C1 - 0.5, -9.4], [1.2, 0.3, 1.2], LAMP, material="neon", collide=False)
    b.box([54.4, U + 1.6, -11.0], [2.4, 3.2, 3.0], IRON, material="metal")
    b.box([54.4, U + 4.1, -11.2], [1.8, 1.8, 3.2], BLACK, material="metal")
    b.cyl([54.4, U + 4.3, -13.1], [0.8, 0.9, 0.8], BRASS, r=[math.pi / 2.0, 0.0, 0.0], material="metal", collide=False)
    b.box([54.4, U + 6.6, -10.4], [1.2, 0.3, 1.2], IRON, material="metal")
    b.box([54.4, U + 5.7, -10.4], [0.4, 1.6, 0.4], IRON, material="metal", collide=False)
    for x in (47.0, 62.0):
        place(b, "dining_chair", x, -8.6, U, 2, hide=False)
    stamp(b, fx.shelf_unit(8.0, 3, 1.8, WOOD_DARK, metal=False), 66.0, -6.0, U, 2)
    for k, top in enumerate(fx.shelf_tops(3)[1:]):
        for j in range(4):
            b.cyl([63.0 + j * 2.0, U + top + 0.2, -6.0], [1.5, 0.4, 1.5], ("#9aa0a8", BRASS)[(j + k) % 2], material="metal", collide=False)
    letters(b, 54.4, G + 12.0, -5.0 - 0.05, "SORTIE", 1.1, CRIMSON_DARK, LAMP, "z-", depth=0.16)
    # the film's own eye: over the stage, looking at the house
    g.room("film", [[WE, IX1, -38.0, -5.0, G, C2], [WE, IX1, IZ0, -38.0, G, C1], [XE - 14.0, XE + 1.0, -18.0, -10.0, G, C2]],
           [[WE - 1.0, IX1 + 1.0, IZ0 - 1.0, -3.0, G - 1.0, TOP]], dark="#120c24",
           feed={"eye": [54.4, STAGE + 7.0, -40.6], "at": [54.4, G + 4.6, -12.0], "fov": 58.0, "aspect": 1.7, "share": 0.45})


# ========================================================= the Winter Garden
def _winter_garden(b: ArenaArea, g: Glasses, w: Walls) -> None:
    """The Winter Garden: palms under a roof of glass, a silver swan on a
    river of glass rods, an iron gallery round two sides."""
    inner = rect(WE, IX1, -4.4, IZ1)
    paint_room(b, w, inner, G, TOP, "#e8f8dc", floor="#d8c8a0", decal="pal_lilies", sides=("x-", "z-"))
    x0, x1, z0, z1 = inner
    for lo, hi, a, c in ((WE, 43.0, z0, z1), (43.0, x1, z0, 2.4)):
        ceiling(b, rect(lo, hi, a, c), C1, "#c8e8b8")
    for piece, y in ((rect(WE, 42.6, z0, z1), U), (rect(42.6, x1, z0, 2.0), U)):
        tiled(b, piece, y, "#7aa86a", "pal_grille", 6.0)
    gx0, gx1, gz0, gz1 = GARDEN
    rail(b, "z", 42.8, 2.4, gz0 - 0.2, U, ABSINTHE_DARK, cap=GOLD, t=0.4)
    rail(b, "z", 42.8, gz1 + 0.2, z1, U, ABSINTHE_DARK, cap=GOLD, t=0.4)
    rail(b, "x", 2.2, 43.0, x1, U, ABSINTHE_DARK, cap=GOLD, t=0.4)
    # iron columns under the galleries' edge, whiplash brackets on them
    for x, z in ((42.5, 4.6), (42.5, 21.6), (42.5, 31.0), (52.4, 1.9), (69.8, 1.9)):
        b.cyl([x, (G + C1) / 2.0, z], [0.8, C1 - G, 0.8], IRON_GREEN, material="metal")
        b.box([x, C1 - 0.5, z], [1.8, 1.0, 1.8], GOLD, material="metal")
        b.box([x, G + 0.4, z], [1.6, 0.8, 1.6], IRON_GREEN, material="metal")
    # ---- the beds: kerbs of tile, palms and great flowers
    leaf = ("#3aa04a", "#2f8a3a", "#5ab84a", "#7ac84a")
    rng = random.Random(1851)

    def bed(x0_, x1_, z0_, z1_, tall=()):
        slab(b, rect(x0_, x1_, z0_, z1_), G + 1.4, 1.4, TEAL)
        b.box([(x0_ + x1_) / 2.0, G + 1.46, (z0_ + z1_) / 2.0], [x1_ - x0_ - 0.8, 0.12, z1_ - z0_ - 0.8], "#4a3424", collide=False)
        for x, z, h in tall:
            _palm(b, x, G + 1.4, z, h, 1.0)
        for _ in range(int((x1_ - x0_) * (z1_ - z0_) / 3.0)):
            x, z = rng.uniform(x0_ + 0.9, x1_ - 0.9), rng.uniform(z0_ + 0.9, z1_ - 0.9)
            h = rng.uniform(0.8, 2.2)
            b.box([x, G + 1.5 + h / 2.0, z], [0.3, h, 0.3], "#2f7a3a", collide=False, r=[0.0, 0.3, 0.0])
            for k in range(2):
                a = rng.uniform(0.0, 6.28)
                b.box([x + math.sin(a) * 0.5, G + 1.5 + h * 0.55, z + math.cos(a) * 0.5], [0.5, 0.1, 1.3], rng.choice(leaf),
                      r=[-0.5, a, 0.0], collide=False)
            if rng.random() < 0.6:
                b.box([x, G + 1.5 + h + 0.25, z], [0.7, 0.5, 0.7], rng.choice((ROSE, "#ffb03a", VIOLET, WHITE, "#ff5a5a")), r=[0.0, rng.uniform(0, 1.5), 0.0],
                      collide=False)

    bed(45.0, 60.0, 4.2, 8.6, [(48.0, 6.4, 13.0), (56.4, 6.4, 9.0)])
    bed(64.6, 71.0, -2.6, 1.4 + 1.6, [(68.0, 0.2, 8.4)])
    bed(45.0, 52.0, 19.0, 24.6, [(48.6, 21.8, 15.0)])
    bed(45.0, 53.0, 29.6, 34.0, [(49.0, 31.8, 11.0)])
    bed(65.6, 72.4, 21.0, 34.0, [(69.0, 24.4, 16.0), (69.4, 30.8, 10.0)])
    # ---- the swan's river: glass rods in a bed of silver leaves (the swan
    # and the rods turn: the script's)
    slab(b, rect(54.4, 63.4, 19.4, 33.4), G + 0.9, 0.9, TEAL)
    b.box([58.9, G + 0.95, 26.4], [8.0, 0.1, 13.0], "#1a4a6a", collide=False)
    b.box([58.9, G + 1.15, 26.4], [7.8, 0.4, 12.8], "#8ae0ff", material="glass", alpha=0.5, collide=False)
    for k in range(14):
        a = k * TURN / 14.0 + 0.1
        b.box([58.9 + math.sin(a) * 4.0, G + 1.2, 26.4 + math.cos(a) * 6.4], [0.8, 0.6, 1.4], "#c8d0d8", r=[0.0, a, 0.0], material="metal",
              collide=False)
    for x, z, q in ((39.4, 31.6, 1), (64.4, 12.8, 3), (39.4, 15.0, 1)):
        stamp(b, fx.bench(5.0, WOOD, IRON_GREEN), x, z, G, q)
    stamp(b, fx.bench(5.0, WOOD, IRON_GREEN), 38.2, 7.0, U, 1)
    place(b, "birdcage", 70.8, 6.0, G, 0, hide=False)
    place(b, "potted_plant", 38.0, 33.0, U, 0, hide=False)
    place(b, "potted_plant", 71.4, -3.0, U, 0, hide=False)
    place(b, "watering_can", 62.6, 5.0, G, 1, hide=False)
    # ---- the roof: a vault of glass on iron ribs, in five leaning planes
    prof = [(IX1, TOP), (66.4, TOP + 5.4), (58.6, TOP + 7.8), (50.8, TOP + 7.8), (43.0, TOP + 5.4), (WE, TOP)]
    for k in range(5):
        (xa, ya), (xb, yb) = prof[k], prof[k + 1]
        ln, tilt = math.hypot(xb - xa, yb - ya), math.atan2(yb - ya, xb - xa)
        mx, my = (xa + xb) / 2.0, (ya + yb) / 2.0
        b.box([mx, my, (z0 + z1) / 2.0 + 0.2], [ln, 0.2, z1 - z0 + 1.6], ("#a8f0d0", "#c8f8b0", "#e8ffd0")[k % 3], r=[0.0, 0.0, tilt],
              material="glass", alpha=0.3, collide=False)
        for i in range(8):
            z = z0 + 0.2 + (z1 - z0 - 0.4) * i / 7.0
            b.box([mx, my, z], [ln + 0.3, 0.6, 0.5], IRON_GREEN, r=[0.0, 0.0, tilt], material="metal", collide=False)
        b.box([xb, yb + 0.1, (z0 + z1) / 2.0], [0.6, 0.6, z1 - z0 + 1.0], GOLD, r=[0.0, 0.0, HAIR], material="metal", collide=False)
    for z in (z0 + 0.1, z1 - 0.1):
        for k in range(5):
            x = WE + 3.0 + (IX1 - WE - 6.0) * k / 4.0
            h = 4.4 if k in (0, 4) else (6.8 if k in (1, 3) else 7.6)
            b.box([x, TOP + h / 2.0, z], [0.5, h, 0.4], IRON_GREEN, r=[0.0, 0.001, 0.0], material="metal", collide=False)
    # nobody walks off the roof on to it
    rail(b, "x", -5.3, WE, IX1, TOP, IRON, cap=BRASS, t=0.4)
    b.box([(WE + IX1) / 2.0, TOP + 8.0, -5.2], [IX1 - WE, 9.0, 0.4], "#ffffff", alpha=0.0)
    b.box([XE, TOP + 6.0, 15.0], [1.2, 12.0, 39.0], "#ffffff", alpha=0.0)


# ======================================================== the dressing rooms
def _loges(b: ArenaArea, g: Glasses, w: Walls) -> None:
    """The dressing rooms over the stage: bulbs round every glass, a rail of
    petticoats, fans, the stair to the roof."""
    inner = rect(WE, IX1, IZ0, -33.0)
    paint_room(b, w, inner, U, C2, "#f2b8c8", floor="#b87a6a", decal="planks")
    x0, x1, z0, z1 = inner
    b.box([(x0 + x1) / 2.0, U + 1.6, z1 - 0.1], [x1 - x0 - 12.0, 3.2, 0.12], ROSE, collide=False)
    # three tables along the south wall, their glasses ringed with bulbs
    for k, x in enumerate((48.0, 56.0, 64.0)):
        b.box([x, U + 1.5, z1 - 1.3], [6.4, 3.0, 2.2], CREAM)
        b.box([x, U + 3.1, z1 - 1.3], [6.8, 0.2, 2.6], ROSE)
        g.face("loges", "z+", z1, x, U + 3.8, U + 8.8, 5.2, whose="late" if k == 1 else "")
        for j in range(6):
            b.box([x - 2.9, U + 4.0 + j * 0.95, z1 - 0.2], [0.5, 0.5, 0.4], LAMP, material="neon", collide=False)
            b.box([x + 2.9, U + 4.0 + j * 0.95, z1 - 0.2], [0.5, 0.5, 0.4], LAMP, material="neon", collide=False)
        for j in range(6):
            b.box([x - 2.4 + j * 0.96, U + 9.2, z1 - 0.2], [0.5, 0.5, 0.4], LAMP, material="neon", collide=False)
        place(b, "pouffe", x, z1 - 4.2, U, 0, hide=False)
        place(b, ("makeup_case", "bouquet", "feather_fan")[k], x + 1.8, z1 - 1.3, U + 3.2, 2, hide=False)
    # a tall glass at the end, true
    g.face("loges", "x+", x1, -38.4 - 1.0, U + 0.8, U + 9.0, 5.0)
    _frame(b, "x+", x1, -39.4, U + 0.8, U + 9.0, 5.0, "#f6d8a0")
    g.step_out(x1, U, -39.4, -math.pi / 2.0)
    # the petticoats on their rail, the forms, the trunk
    for x in (40.0, 48.6):
        b.cyl([x, U + 3.4, -46.0], [0.3, 6.8, 0.3], BRASS, material="metal")
    b.box([44.3, U + 6.7, -46.0], [8.6, 0.24, 0.24], BRASS, material="metal")
    for k in range(8):
        c = (CRIMSON, "#ffffff", VIOLET, "#ffffff", TEAL, "#ffffff", GOLD, "#ffffff")[k]
        b.box([40.9 + k * 0.98, U + 4.9, -46.0], [0.7, 3.2, 1.8], c)
        b.box([40.9 + k * 0.98, U + 2.9, -46.0], [0.8, 0.9, 2.4], ("#ffffff", CRIMSON)[k % 2])
    for x, z in ((38.4, -49.0), (38.4, -36.4)):
        place(b, "dress_form", x, z, U, 1, hide=False)
    place(b, "school_trunk", 70.4, -35.0, U, 3, hide=False)
    place(b, "hatbox", 70.4, -35.0, U + 1.9, 0, hide=False)
    for x in (43.0, 56.0, 68.0):
        b.box([x, C2 - 0.2, -40.4], [2.6, 0.4, 2.6], GOLD, material="metal", collide=False)
        b.box([x, C2 - 0.6, -40.4], [1.8, 0.5, 1.8], LAMP, material="neon", collide=False)


# ================================================================ underneath
def _machines(b: ArenaArea, g: Glasses) -> None:
    """The Machine Hall: two dynamos taller than a house, the switchboard,
    the steam engine that turns them, jars of violet light in the racks."""
    y, c = UNDER, C0
    x0, x1, z0, z1 = MIN
    mx0, mx1, mz0, mz1 = MACH
    # ---- the walls, brick, with the ways through them
    brick = "#a8543a"
    for axis, at, lo, hi, holes in (("x", mz0 + 0.5, mx0, mx1, []), ("x", mz1 - 0.5, mx0, mx1, [(-5.2, 5.2, y + 11.0)]),
                                    ("z", mx0 + 0.5, z0, z1, [(1.0, 9.0, 4.0)]), ("z", mx1 - 0.5, z0, z1, [])):
        cur = lo
        for a, d, head in holes + [(hi, hi, c)]:
            for ya, yb, p, q in ((y, c, cur, a), (min(head, c), c, a, d)):
                if q - p > 0.01 and yb - ya > 0.01:
                    if axis == "x":
                        b.box([(p + q) / 2.0, (ya + yb) / 2.0, at], [q - p, yb - ya, 1.0], brick)
                    else:
                        b.box([at, (ya + yb) / 2.0, (p + q) / 2.0], [1.0, yb - ya, q - p], brick)
            cur = d
    n = 8
    for k in range(n):
        x = x0 + (x1 - x0) * (k + 0.5) / n
        for z, s in ((z0, 1.0), (z1, -1.0)):
            if s < 0 and abs(x) < 9.0:
                continue
            b.box([x, y + 7.4, z + s * 0.3], [1.4, 14.8, 0.6], "#7a3a2a")
    for piece in carve(rect(x0, x1, z0, z1), [rect(SECRET[0], SECRET[1], SECRET[2], SECRET[3]), rect(-22.0, -10.0, -24.0, -4.0),
                                             rect(10.0, 22.0, -24.0, -4.0)]):
        tiled(b, piece, y, "#e8dcc0", "harlequin", 7.2)
    # ---- iron columns under the hall above, brass at the neck
    for x, z in ((-30.0, -36.0), (-30.0, -14.0), (30.0, -14.0), (0.0, -36.0), (-30.0, 12.0), (30.0, 12.0), (0.0, -2.0), (16.0, 8.0), (-16.0, 8.0)):
        b.cyl([x, (y + c) / 2.0, z], [1.8, c - y, 1.8], IRON_GREEN, material="metal")
        b.box([x, y + 0.6, z], [3.0, 1.2, 3.0], IRON_GREEN, material="metal")
        b.box([x, c - 0.6, z], [3.4, 1.2, 3.4], BRASS, material="metal")
    # ---- the dynamos: a pit's bed, two pedestals, the ring of the field
    # magnets (the armature and the great wheel turn: the script's)
    for sx in (-1.0, 1.0):
        x = sx * 16.0
        b.box([x, y + 0.7, -14.0], [12.0, 1.4, 20.0], "#3a4a5a")
        b.box([x, y + 1.6, -14.0], [11.0, 0.4, 19.0], BRASS, material="metal")
        for z in (-21.6, -6.4):
            b.box([x, y + 4.4, z], [3.4, 5.2, 2.0], IRON_GREEN, material="metal")
            b.box([x, y + 7.4, z], [2.4, 0.9, 2.4], BRASS, material="metal")
        for k in range(8):
            a = k * math.pi / 4.0
            b.box([x + math.sin(a) * 4.3, y + 6.6 + math.cos(a) * 4.3, -17.4], [2.6, 1.8, 3.6], CRIMSON if k % 2 else "#c86a3a", r=[0.0, 0.0, -a],
                  collide=False)
        b.box([x, y + 6.0, -17.4], [8.6, 8.4, 3.2], "#ffffff", alpha=0.0)
        b.box([x, y + 6.6, -9.8], [1.4, 11.6, 11.6], "#ffffff", alpha=0.0)
        for z in (-3.0, -25.0):
            rail(b, "x", z, x - 6.4, x + 6.4, y, BRASS, height=2.6, cap=BRASS, t=0.3)
    # ---- the switchboard on its step at the north end, all marble and brass
    slab(b, rect(-13.0, 13.0, z0, z0 + 7.0), y + 1.6, 1.6, WOOD_DARK)
    tiled(b, rect(-13.0, 13.0, z0, z0 + 7.0), y + 1.6, "#8a6a4a", "planks", 9.0)
    b.box([0.0, y + 0.4, z0 + 7.6], [26.0, 0.8, 1.2], WOOD_DARK)
    b.box([0.0, y + 6.6, z0 + 0.8], [24.0, 8.6, 0.4], MARBLE)
    b.box([0.0, y + 11.2, z0 + 0.8], [25.0, 0.7, 0.8], BRASS, material="metal")
    for k in range(10):
        x = -10.8 + k * 2.4
        b.cyl([x, y + 9.4, z0 + 1.05], [1.7, 0.2, 1.7], BRASS, r=[math.pi / 2.0, 0.0, 0.0], material="metal", collide=False)
        b.cyl([x, y + 9.4, z0 + 1.1], [1.4, 0.2, 1.4], "#fff8e0", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        b.box([x, y + 7.2, z0 + 1.1], [0.5, 1.4, 0.3], COPPER, material="metal", collide=False)
        b.box([x, y + 5.4, z0 + 1.05], [0.7, 0.4, 0.2], ("#ff5a4a", "#4aff7a", "#ffd23a")[k % 3], material="neon", collide=False)
    b.box([0.0, y + 3.0, z0 + 1.5], [22.0, 2.8, 1.4], WOOD)
    # ---- the steam engine along the east side: bed, cylinder, boiler
    b.box([33.0, y + 0.8, -6.0], [7.0, 1.6, 22.0], "#3a4a5a")
    b.cyl([33.0, y + 3.8, 1.0], [4.4, 7.0, 4.4], CRIMSON, r=[math.pi / 2.0, 0.0, 0.0], material="metal", collide=False)
    b.box([33.0, y + 3.6, 1.0], [3.8, 4.4, 7.0], "#ffffff", alpha=0.0)
    for z in (-2.8, 4.8):
        b.cyl([33.0, y + 3.8, z], [5.0, 0.6, 5.0], BRASS, r=[math.pi / 2.0, 0.0, 0.0], material="metal", collide=False)
    b.box([33.0, y + 2.6, -11.0], [2.4, 2.0, 3.0], IRON_GREEN, material="metal")
    b.cyl([38.6, y + 4.6, 9.6], [6.4, 9.2, 6.4], "#7a4a3a")
    for h in (1.6, 4.6, 7.6):
        b.cyl([38.6, y + h, 9.6], [6.7, 0.4, 6.7], BRASS, material="metal")
    b.cyl([38.6, (y + 9.2 + c) / 2.0, 9.6], [2.0, c - y - 9.2, 2.0], IRON, material="metal")
    b.box([35.6, y + 2.2, 9.6], [0.5, 2.0, 2.0], "#ff8a2a", material="neon")
    # ---- the accumulators: racks of jars down the west side
    for z in (-38.0, -30.0, -22.0, -14.0):
        stamp(b, fx.shelf_unit(6.4, 3, 2.6, WOOD_DARK, metal=False), x0 + 1.5, z, y, 1)
        for lev in fx.shelf_tops(3)[1:]:
            for j in range(4):
                b.box([x0 + 1.5, y + lev + 0.75, z - 2.3 + j * 1.55], [1.3, 1.5, 1.1], "#c8a8ff" if (j + int(lev)) % 3 else "#8ae8ff", material="neon",
                      collide=False)
    # ---- pipes along the ceiling, lamps in cages, a duckboard, tools
    for x, col in ((-37.0, COPPER), (-35.6, BRASS), (37.0, COPPER)):
        b.cyl([x, c - 1.4, (z0 + z1) / 2.0], [0.9, z1 - z0, 0.9], col, r=[math.pi / 2.0, 0.0, 0.0], material="metal", collide=False)
    for x in (-24.0, 0.0, 24.0):
        for z in (-28.0, -14.0 if x else -20.0, 4.0):
            b.box([x, c - 0.25, z], [3.0, 0.5, 3.0], IRON, material="metal", collide=False)
            b.box([x, c - 0.75, z], [2.0, 0.6, 2.0], "#ffe8b0", material="neon", collide=False)
    place(b, "toolbox", -9.0, -5.0, y, 0, hide=False)
    stamp(b, fx.table(6.0, 3.0, WOOD, IRON), -24.0, 11.0, y)
    place(b, "alembic", -24.0, 11.0, y + TABLE_TOP, 0, hide=False)
    for x, z in ((26.0, -42.0), (28.6, -42.4), (27.0, -39.8)):
        b.cyl([x, y + 1.3, z], [2.4, 2.6, 2.4], WOOD)
    letters(b, 0.0, c - 1.3, z0 + 0.62, "FORCE ET LUMIERE", 1.3, "#7a3a2a", GOLD, "z+", depth=0.16)


def _grotto(b: ArenaArea, g: Glasses) -> None:
    """The grotto: rock and dripping glass behind the falling water, the
    Fairy Electricity on her stone, pools that glow."""
    rng = random.Random(7)
    x0, x1, z0, z1 = GROTTO
    rock = ("#4a4a7a", "#3e3e6c", "#58588c", "#46467a")
    # ---- the rock: a wall of boulders round the sides, cut for the ways in
    for side in (-1.0, 1.0):
        z = z0 + 0.4
        while z < z1 - 1.0:
            d = rng.uniform(3.0, 4.6)
            w_ = rng.uniform(2.6, 5.0) if not (z < 35.0) else rng.uniform(1.2, 1.8)
            h = rng.uniform(4.6, 7.4)
            zz = min(z1 - d / 2.0, z + d / 2.0)
            b.box([side * (x1 - w_ / 2.0), (GR + h) / 2.0, zz], [w_, h - GR, d - 0.06], rock[int(z) % 4], studs=True)
            b.box([side * (x1 - w_ * 0.36), (h + C0) / 2.0, zz], [w_ * 0.72, C0 - h, d - 0.4], rock[(int(z) + 1) % 4])
            z += d
    for x in [v for v in range(-25, 27, 4) if abs(v) > 7 and not (-28 < v < -19)]:
        w_, h = 3.9, rng.uniform(5.0, 7.6)
        b.box([float(x), (GR + h) / 2.0, z0 + 1.0], [w_, h - GR, 2.0], rock[x % 4], studs=True)
        b.box([float(x), (h + C0) / 2.0, z0 + 0.7], [w_, C0 - h, 1.4], rock[(x + 1) % 4])
    # the mouth: rock either side of it, and over it the lip the water leaves
    for side in (-1.0, 1.0):
        x = 9.4
        while x < x1:
            w_ = min(rng.uniform(3.0, 4.6), x1 - x)
            h = rng.uniform(6.0, 8.0)
            b.box([side * (x + w_ / 2.0), (GR + h) / 2.0, z1 - 1.2], [w_ - 0.05, h - GR, 2.4], rock[int(x) % 4], studs=True)
            b.box([side * (x + w_ / 2.0), (h + C0) / 2.0, z1 - 1.0], [w_ - 0.05, C0 - h, 2.0], rock[int(x + 1) % 4])
            x += w_
    # ---- the floor: flags of slate, the pools with their glow
    for piece in carve(rect(x0, x1, z0, GROTTO_LIP - 1.5), [rect(-20.0, -9.0, 36.0, 48.0), rect(9.0, 20.0, 36.0, 48.0)]):
        tiled(b, piece, GR, "#6a6a9a", "sp_stone", 8.0)
    for side, c in ((-1.0, "#4af0ff"), (1.0, "#c06aff")):
        px = side * 14.5
        slab(b, rect(px - 5.5, px + 5.5, 36.0, 48.0), GR + 0.14, 0.14, "#1a2a5a")
        for lo, hi, a, d in ((px - 5.5, px + 5.5, 36.0, 36.8), (px - 5.5, px + 5.5, 47.2, 48.0), (px - 5.5, px - 4.7, 36.8, 47.2), (px + 4.7, px + 5.5, 36.8, 47.2)):
            slab(b, rect(lo, hi, a, d), GR + 1.0, 0.86, rock[2])
        b.box([px, GR + 0.62, 42.0], [9.4, 0.1, 10.4], c, material="glass", alpha=0.62, collide=False)
        for k in range(4):
            lx, lz = px + rng.uniform(-3.6, 3.6), 42.0 + rng.uniform(-4.0, 4.0)
            b.cyl([lx, GR + 0.72, lz], [1.8, 0.1, 1.8], "#3ac86a", collide=False, alpha=0.98)
            b.box([lx, GR + 1.0, lz], [0.7, 0.5, 0.7], "#ffd8f8", material="neon", r=[0.0, 0.7, 0.0], collide=False)
        # columns of glass in the water, lit from below
        for lx, lz, h in ((px - 2.6, 38.6, 3.4), (px + 2.8, 44.8, 4.8), (px - 1.6, 45.6, 2.6)):
            b.box([lx, GR + 0.14 + h / 2.0, lz], [0.9, h, 0.9], c, material="glass", alpha=0.7, r=[0.0, 0.6, 0.0], collide=False)
            b.box([lx, GR + 0.14 + h / 2.0, lz], [0.4, h - 0.2, 0.4], WHITE_LAMP, material="neon", r=[0.0, 0.6, 0.0], collide=False)
    # ---- the Fairy, on a stone in the middle of the way (her star, her
    # sparks: the script's)
    b.cyl([0.0, GR + 0.6, 37.0], [6.6, 1.2, 6.6], rock[2])
    b.cyl([0.0, GR + 1.5, 37.0], [4.4, 0.8, 4.4], GOLD, material="metal")
    # ---- the roof of it: rock, at every height but a low one
    nx, nz = 11, 5
    for i in range(nx):
        for j in range(nz):
            lo, hi = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx
            a, c = z0 + 1.6 + (z1 - z0 - 4.0) * j / nz, z0 + 1.6 + (z1 - z0 - 4.0) * (j + 1) / nz
            if lo < DOWN[1] + 0.2 and a < DOWN[3] + 2.0:
                continue
            h = 0.3 + ((i * 7 + j * 5) % 6) * 0.17
            b.box([(lo + hi) / 2.0, C0 - h / 2.0, (a + c) / 2.0], [hi - lo, h, c - a], rock[(i * 3 + j) % 4], collide=False)
    # ---- stalactites with a light in the tip
    for _ in range(26):
        x, z = rng.uniform(x0 + 4.0, x1 - 4.0), rng.uniform(z0 + 3.0, z1 - 4.0)
        if abs(x) < 3.5 and abs(z - 37.0) < 3.5:
            continue
        h = rng.uniform(1.0, 2.6)
        b.cone([x, C0 - h / 2.0, z], [1.3, h, 1.3], rock[_ % 4], r=[math.pi, 0.0, 0.0], collide=False)
        b.sphere([x, C0 - h - 0.05, z], [0.4, 0.5, 0.4], ("#7af0ff", "#ff8af0", "#a8ff8a", "#ffe08a")[_ % 4], r=[0.0, HAIR, 0.0], material="neon", collide=False)
    # an alcove on the east side: a glass, a bottle, a green light over them
    stamp(b, [C(0.0, 0.0, 0.0, 2.4, 0.3, 2.4, IRON), C(0.0, 0.3, 0.0, 0.4, TABLE_TOP - 0.3, 0.4, IRON, m="metal"),
              C(0.0, TABLE_TOP, 0.0, 3.0, 0.2, 3.0, MARBLE)], 21.4, 31.6, GR)
    b.cyl([21.0, GR + TABLE_TOP + 1.1, 31.4], [0.7, 1.8, 0.7], "#5ae04a", material="glass", alpha=0.85)
    b.cyl([22.0, GR + TABLE_TOP + 0.6, 32.0], [0.5, 0.8, 0.5], "#c8ffb0", material="glass", alpha=0.7, collide=False)
    place(b, "bistro_chair", 21.4, 34.6, GR, 2, hide=False)


def _tunnel(b: ArenaArea) -> None:
    """The tiled passage under the street, from the green iron arch to the
    Machine Hall."""
    x0, x1, z0, z1 = TUNNEL
    y = UNDER
    tile, band = "#f4f0e4", ABSINTHE_DARK
    for z, s in ((z0 + 0.36, 1.0), (z1 - 0.36, -1.0)):
        lo = x0 if s > 0 else METRO[1]
        for a, c, col, d in ((y, y + 1.0, band, 0.7), (y + 1.0, y + 9.0, tile, 0.6), (y + 9.0, 4.0, band, 0.7)):
            b.box([(lo + x1) / 2.0, (a + c) / 2.0, z], [x1 - lo, c - a, d], col)
        n = int((x1 - lo) / 8.0)
        for k in range(n):
            u0, u1 = lo + (x1 - lo) * k / n, lo + (x1 - lo) * (k + 1) / n
            b.box([(u0 + u1) / 2.0, y + 5.0, z + s * 0.32], [u1 - u0, 8.0, 0.06], tile, r=[0.0, 0.0 if s > 0 else math.pi, 0.0], collide=False, decal="pal_w_tile")
        for k in range(5):
            u = lo + 8.0 + k * 8.2
            if u > x1 - 4.0:
                break
            wall_pic(b, "z-" if s > 0 else "z+", z + s * 0.3, u, y + 5.2, 4.4, 5.0, ("pal_electra", "pal_verte", "pal_wheel", "pal_cancan", "pal_balloon")[(k + (s > 0)) % 5],
                     CREAM, BRASS)
    b.box([x0 + 0.3, (y + 4.0) / 2.0, (z0 + z1) / 2.0], [0.6, 4.0 - y, z1 - z0 - 1.4], tile)
    tiled(b, rect(x0 + 0.6, x1, z0 + 0.65, z1 - 0.65), y, "#c8b8a0", "harlequin", 7.6)
    ceiling(b, rect(x0 + 0.6, x1, z0 + 0.65, z1 - 0.65), 4.0, tile)
    for k in range(6):
        x = x0 + 6.0 + k * 8.0
        b.box([x, 3.8, (z0 + z1) / 2.0], [3.4, 0.4, 1.4], IRON, material="metal", collide=False)
        b.box([x, 3.5, (z0 + z1) / 2.0], [2.8, 0.3, 1.0], LAMP, material="neon", collide=False)
    # the stairs' own walls, and the arch over their head: two stalks of iron
    # and the lamps that grow on them
    mx0, mx1, mz0, mz1 = METRO
    for x in (mx0 + 0.3, mx1 - 0.3):
        b.box([x, (y + MID) / 2.0, (mz0 + mz1) / 2.0], [0.6, MID - y, mz1 - mz0], tile)
        b.box([x, MID + 1.5, (22.0 + mz1) / 2.0], [0.6, 3.0, mz1 - 22.0], IRON_GREEN, material="metal")
    for x in (mx0 + 0.3, mx1 - 0.3):
        b.box([x, (MID + G) / 2.0, (METRO_OPEN + 22.0) / 2.0], [0.6, G - MID, 22.0 - METRO_OPEN], tile)
        rail(b, "z", x, METRO_OPEN - 0.3, 22.0, G, IRON_GREEN, cap=ABSINTHE, t=0.4)
    rail(b, "x", METRO_OPEN - 0.5, mx0 + 0.5, mx1 - 0.5, G, IRON_GREEN, cap=ABSINTHE, t=0.4)
    for x, s in ((mx0 - 0.4, 1.0), (mx1 + 0.4, -1.0)):
        b.cyl([x, MID + 5.0, mz1 + 0.6], [0.7, 10.0, 0.7], IRON_GREEN, material="metal")
        b.box([x + s * 0.6, MID + 10.4, mz1 + 0.6], [1.8, 0.6, 0.6], IRON_GREEN, r=[0.0, 0.0, s * 0.6], material="metal", collide=False)
        b.sphere([x + s * 1.4, MID + 11.0, mz1 + 0.6], [1.5, 1.9, 1.5], "#ff9a3a", r=[0.0, HAIR, 0.0], material="neon", collide=False)
    b.box([(mx0 + mx1) / 2.0, MID + 8.6, mz1 + 0.6], [mx1 - mx0 + 0.2, 1.8, 0.5], ABSINTHE_DARK)
    letters(b, (mx0 + mx1) / 2.0, MID + 8.6, mz1 + 0.85, "MACHINES", 0.9, ABSINTHE_DARK, "#ffe8a0", "z+", depth=0.1)
# ============================================================ what it is hung with
def _dress(b: ArenaArea, g: Glasses, w: Walls) -> None:
    """Every room's walls and ceiling, once the doors, the glasses and the
    pictures are where they are: panels, pilasters, cornices, coffers -- each
    room its own."""
    front = (ZS + H, IZ1)
    # ---- the foyer and its stair: lilies on teal
    foyer = rect(-XV + P / 2.0, XV - P / 2.0, *front)
    _finish(b, g, w, foyer, G, C1, "pal_w_lily", TEAL, sides=("x-", "x+", "z+"), head=1.5, cornice="", post="#0e4a52")
    _coffers(b, foyer, C1, "#7ac8b4", 6, 4, solid=True)
    stair_ = rect(HW, -XV - P / 2.0, *front)
    _finish(b, g, w, stair_, G, C1, "pal_w_lily", TEAL, post="#0e4a52", skip=[("x+", 14.4, 31.0)])
    _coffers(b, stair_, C1, "#7ac8b4", 3, 4, holes=[PEACOCK_HOLE])
    # ---- over them the boudoir, the Rose Room, the office; under that the cafe
    _finish(b, g, w, stair_, U, C2, "pal_w_rose", ROSE, post="#fff0f0", skip=[("x+", 14.4, 25.0)])
    _coffers(b, stair_, C2, "#f6c8d4", 3, 4)
    _finish(b, g, w, foyer, U, C2, "pal_w_night", VIOLET_DARK, post="#4a2a8a", skip=[("z+", -9.6, 9.6)])
    _coffers(b, foyer, C2, "#2a1a5a", 6, 4, decal="pal_stars")
    cafe = rect(XV + P / 2.0, HE, *front)
    _finish(b, g, w, cafe, G, C1, "pal_w_cafe", "#c84a3a", post="#7a2418", skip=[("z-", 20.0, 36.0), ("z+", 20.0, 27.4)])
    _coffers(b, cafe, C1, "#f2b878", 3, 4)
    _finish(b, g, w, cafe, U, C2, "pal_w_wood", WOOD, post="#4a2c1a", skip=[("x-", 12.4, 20.4), ("x+", 14.6, 17.0), ("z-", 20.6, 27.0)])
    _coffers(b, cafe, C2, "#a87a4a", 3, 4, beam=WOOD_DARK, metal=False)
    # ---- the crystal stairs
    ice = rect(HW, HE, IZ0, ZN - H)
    frost = dict(post="#e8f8ff", cap="#5a9ac8", cornice="#5a9ac8")
    _finish(b, g, w, ice, G, C1, "pal_w_frost", "#9ed2ea", skip=[("z-", -26.4, -7.6), ("z-", 7.6, 26.4)],
            gaps=[("z-", -27.0, -13.0), ("z-", 13.0, 27.0)], **frost)
    _finish(b, g, w, ice, U, C2, "pal_w_frost", "#9ed2ea", **frost)
    for lo, hi, n in ((HW, -26.0, 1), (-26.0, 26.0, 7), (26.0, HE, 1)):
        _coffers(b, rect(lo, hi, IZ0 if n == 1 else -45.4, ZN - H), C1, "#c8ecfa", n, 2 if n == 1 else 1, beam="#5a9ac8", decal="pal_ice")
    _coffers(b, ice, C2, "#c8ecfa", 9, 2, beam="#5a9ac8", decal="pal_ice")
    # organ pipes of light up the flank of each flight, a pipe to a step
    for sx in (-1.0, 1.0):
        for i in range(10):
            x, h = sx * (8.9 + 1.8 * i), 1.4 * (i + 1)
            b.box([x, G + h / 2.0, -45.33], [1.3, h - 0.3, 0.12], "#3a7ab0", collide=False)
            b.box([x, G + h / 2.0, -45.27], [0.5, max(0.5, h - 1.0), 0.16], ("#e8fbff", "#a8e8ff", "#c8c0ff")[i % 3], material="neon", collide=False)
    # ---- the corridors out of the Hexagon
    for sx in (-1.0, 1.0):
        x0, x1 = (CUT, HE) if sx > 0 else (HW, -CUT)
        for y0, y1 in ((G, C1), (U, C2)):
            _finish(b, g, w, rect(x0, x1, *CORR), y0, y1, "pal_w_night", VIOLET_DARK, sides=("z-", "z+"), post="", wide=4.0)
            _coffers(b, rect(x0, x1, *CORR), y1, "#6a4ab0", 3, 2)
    # ---- the west wing
    posters = rect(IX0, WW, -1.4, 12.0)
    _finish(b, g, w, posters, G, C1, "", CREAM, foot=3.5, post="#b87a2a", skip=[("z+", -70.4, -63.6), ("z+", -48.8, -42.0), ("z-", -73.0, -66.6), ("z-", -56.4, -41.6),
                                                                                ("x+", 1.8, 9.0)])
    _coffers(b, posters, C1, "#f2d890", 6, 2)
    salon = rect(IX0, WW, 12.6, IZ1)
    _finish(b, g, w, salon, G, C1, "pal_w_damask", CRIMSON, post="#5a0c1c")
    _coffers(b, salon, C1, "#e8b888", 6, 4)
    over = rect(IX0, WW, IZ0, -2.0)
    _finish(b, g, w, over, U, C2, "pal_w_frost", "#9ed2ea", skip=[("x-", -25.0, -7.4)], gaps=[("x-", -25.0, -7.4)], **frost)
    _coffers(b, over, C2, "#a8dcf4", 6, 8, beam="#4a6a9a", decal="pal_ice", holes=[ROOF_W_HOLE])
    lies = rect(IX0, WW, -1.4, IZ1)
    _finish(b, g, w, lies, U, C2, "pal_w_circus", ABSINTHE, post=CRIMSON, cornice=CRIMSON)
    _coffers(b, lies, C2, "#f2e088", 5, 5, beam=CRIMSON, metal=False)
    # ---- the theatre: velvet, above the panelling and again over that
    hall = rect(WE, IX1, -38.0 + H, -5.0)
    _finish(b, g, w, hall, G, C1, "pal_w_velvet", VIOLET_DARK, sides=("x-", "x+", "z+"), foot=3.5, post="#64101e")
    _finish(b, g, w, rect(WE, IX1, -32.4, -5.0), U, C2, "pal_w_velvet", VIOLET_DARK, post="#64101e")
    wings = rect(WE, IX1, IZ0, -38.0 - H)
    paint_room(b, w, wings, G, C1, "#3a2858")
    # ---- the winter garden, the dressing rooms
    garden = rect(WE, IX1, -4.4, IZ1)
    green = dict(post="#2f7a4a", cap=GOLD, cornice="#2f7a4a")
    _finish(b, g, w, garden, G, C1, "pal_w_trellis", "#e8f8dc", sides=("x-", "z-"), **green)
    _finish(b, g, w, garden, U, C2, "pal_w_trellis", "#e8f8dc", sides=("x-", "z-"), **green)
    loges = rect(WE, IX1, IZ0, -33.0)
    _finish(b, g, w, loges, U, C2, "pal_w_rose", "#f2b8c8", post="#fff0f0", skip=[("z-", 49.0, 67.0), ("z+", 44.0, 67.6)], gaps=[("z-", 49.0, 67.0)])
    _coffers(b, loges, C2, "#f6c8d4", 6, 3, holes=[ROOF_E_HOLE])
    # ---- the Hexagon above its glass: a fan in every panel, ribs between
    for sx, sz in ((-1.0, -1.0), (1.0, -1.0), (-1.0, 1.0), (1.0, 1.0)):
        yaw = math.atan2(-sx * math.cos(math.pi / 6.0), -sz * 0.5)
        zc = (CZ + sz * AP + CZ + sz * (RAD - CUT) * math.sqrt(3.0)) / 2.0
        long = RAD - (RAD - CUT) * 2.0
        nx, nz, rx, rz = math.sin(yaw), math.cos(yaw), math.cos(yaw), -math.sin(yaw)
        xc = sx * slant(zc)
        for k in range(3):
            u = (k - 1) * long / 3.0
            b.box([xc + rx * u - nx * 0.06, GLASS_TOP + 3.9, zc + rz * u - nz * 0.06], [long / 3.0 - 0.7, 5.0, 0.16], CREAM, r=[0.0, yaw, 0.0], collide=False, decal="pal_w_fan")
        b.box([xc + nx * 0.1, TOP - 0.6, zc + nz * 0.1], [long + 1.0, 0.6, 0.7], GOLD, r=[0.0, yaw, 0.0], material="metal", collide=False)
    for sz in (-1.0, 1.0):
        a = CZ + sz * AP
        for k in range(3):
            b.box([(k - 1) * 7.6, GLASS_TOP + 3.9, a - sz * 0.05], [6.9, 5.0, 0.1], CREAM, r=[0.0, 0.0 if sz < 0 else math.pi, 0.0], collide=False, decal="pal_w_fan")
        b.box([0.0, TOP - 0.6, a - sz * 0.3], [RAD - 2.0, 0.6, 0.6], GOLD, material="metal")
    # ---- out of doors: a garland in plaster under every upper window, a shell
    # between the storeys
    for q in w.walls:
        if q["t"] != T or q["axis"] + "%g" % q["at"] not in ("x%g" % (Z1 - H), "x%g" % (Z0 + H), "z%g" % (X0 + H), "z%g" % (X1 - H)):
            continue
        out = 1.0 if q["at"] > 0.0 else -1.0
        face = q["at"] + out * (H + 0.05)
        yaw = (0.0 if out > 0 else math.pi) if q["axis"] == "x" else out * math.pi / 2.0
        for lo, hi, bottom, top, kind in q["holes"]:
            if kind == "win" and U + 1.9 < bottom < U + 3.0:
                u, y = (lo + hi) / 2.0, bottom - 1.75
                b.box([u, y, face] if q["axis"] == "x" else [face, y, u], [hi - lo + 0.6, 2.5, 0.1], CREAM_DARK, r=[0.0, yaw, 0.0], collide=False, decal="pal_garland")
    # ---- the Machine Hall's bricks, its girders
    x0, x1, z0, z1 = MIN
    n, mid = 8, UNDER + 7.4
    step = (x1 - x0) / n
    for k in range(n):
        # (between the buttresses, which stand in the middle of each bay)
        for a, c in ((x0 + step * k, x0 + step * (k + 0.5) - 0.7), (x0 + step * (k + 0.5) + 0.7, x0 + step * (k + 1))):
            for z, yaw in ((z0 + 0.04, 0.0), (z1 - 0.04, math.pi)):
                if yaw and -10.0 < (a + c) / 2.0 < 10.0:
                    continue
                for y0, y1 in ((UNDER, mid), (mid, C0)):
                    b.box([(a + c) / 2.0, (y0 + y1) / 2.0, z], [c - a, y1 - y0, 0.08], "#a8543a", r=[0.0, yaw, 0.0], collide=False, decal="pal_w_brick")
    for k in range(10):
        a, c = z0 + (z1 - z0) * k / 10.0, z0 + (z1 - z0) * (k + 1) / 10.0
        for x, yaw in ((x0 + 0.04, math.pi / 2.0), (x1 - 0.04, -math.pi / 2.0)):
            if x < 0 and c > 0.5 and a < 9.5:
                continue
            for y0, y1 in ((UNDER, mid), (mid, C0)):
                b.box([x, (y0 + y1) / 2.0, (a + c) / 2.0], [c - a, y1 - y0, 0.08], "#a8543a", r=[0.0, yaw, 0.0], collide=False, decal="pal_w_brick")
    _coffers(b, rect(*MIN), C0, "#7a5a44", 8, 6, beam=IRON, decal="", deep=0.9, holes=[SECRET_HOLE])


# ============================================================== what stands about
def _things(b: ArenaArea) -> None:
    """Small things, each where somebody left it: (what, x, z, y, which way)."""
    for name, x, z, y, q in (
            # the foyer: busts of nobody, tonight's programme
            ("marble_bust", -19.0, 22.8, G, 1), ("marble_bust", 19.0, 28.6, G, 3), ("menu_easel", 14.4, 28.2, G, 3),
            ("grandfather_clock", -34.7, 17.4, G, 1),
            # the boudoir
            ("dress_form", -34.2, 13.0, U, 1), ("music_box", -34.0, 30.4, U + 2.6, 1), ("hatbox", -22.6, 31.8, U, 0), ("hatbox", -22.4, 31.8, U + 1.1, 1),
            # the director's: what he looks through, what he looks at
            ("hat_stand", 22.0, 33.4, U, 0), ("telescope", 30.6, 32.8, U, 2), ("phrenology_head", 34.0, 33.2, U + 4.4, 3), ("hourglass", 27.2, 25.6, U + TABLE_TOP, 2),
            ("inkwell", 29.6, 25.8, U + TABLE_TOP, 2), ("ship_bottle", 22.6, ZS + H + 0.9, U + 8.6, 0), ("book_stack", 25.0, ZS + H + 0.9, U + 8.6, 1),
            # the cafe's bar
            ("cash_register", 32.0, 32.0, G + 3.65, 2), ("coffee_pot", 30.2, 32.2, G + 3.65, 2), ("croquembouche", 26.4, 32.0, G + 3.65, 0), ("cloche", 28.3, 32.0, G + 3.65, 0),
            ("hat_stand", 22.0, 30.8, G, 0), ("menu_easel", 24.8, 11.8, G, 0), ("potted_plant", 34.4, 33.6, G, 0),
            # the theatre: a prince's things, the horse he rides
            ("rocking_horse", 64.4, -48.6, STAGE, 3), ("yorick_skull", 44.4, -49.2, STAGE, 1), ("hat_stand", 72.0, -44.2, G, 3), ("rope_coil", 71.6, -41.4, G, 0),
            ("champagne_bucket", 37.8, -8.0, U, 0),
            # the winter garden: not everything in it is a vegetarian
            ("fern", 37.9, 18.2, G, 0), ("fern", 37.9, 28.0, G, 0), ("venus_trap", 71.2, 18.6, G, 3), ("cactus_pot", 71.4, 8.4, G, 3), ("urn", 62.0, 16.9, G, 0),
            # the dressing rooms, the gallery of fat and thin
            ("top_hat", 46.2, -34.4, U + 3.2, 2), ("jack_in_box", -71.4, 31.8, U, 1), ("rocking_horse", -38.6, 33.0, U, 3),
            # the roof keeps bees
            ("beehive", -33.4, -48.4, TOP, 0), ("beehive", -30.4, -48.8, TOP, 1), ("telescope", -22.0, 32.8, TOP, 0), ("telescope", 22.0, 32.8, TOP, 0),
            # behind the glass
            ("step_ladder", -34.2, -31.4, G, 1), ("rope_coil", -34.0, 2.6, G, 0), ("dress_form", 34.2, 2.4, G, 3), ("hat_stand", -34.4, -29.6, U, 0), ("paint_can", 34.4, -28.0, U, 0),
            # the quay, the street of nations
            ("menu_easel", -56.8, 61.4, 0.1, 0), ("luggage_cart", -100.4, 72.6, 0.12, 1), ("suitcase", -97.0, 73.0, 0.12, 0),
            ("amphora", -90.0, -65.4, G, 0), ("urn", -90.0, -76.8, G, 1), ("log_basket", -90.2, -37.8, G, 1), ("wine_barrel", -90.2, -50.4, G, 0),
            ("basket", -90.2, -10.0, G, 1), ("apple_basket", -90.2, -22.4, G, 1), ("teacups", -90.2, 25.2, MID, 1),
            # the court: illusions past their best
            ("mummy_case", -4.0, -80.6, G, 0), ("armour", 9.6, -80.4, G, 0), ("totem", 12.4, -80.8, G, 0), ("rocking_horse", -35.0, -74.6, G, 1)):
        place(b, name, x, z, y, q, hide=False)
    # ---- the cafe's pastry case
    stamp(b, fx.display_case(6.0, 2.8, 3.2), 33.9, 14.8, G, 3)
    for name, z, h in (("gateau", 12.9, 3.2), ("macarons", 14.8, 3.2), ("croissants", 16.7, 3.2)):
        place(b, name, 33.9, z, G + h, 3, hide=False)
    # rugs: the director's, the boudoir's
    stamp(b, fx.rug(12.0, 9.0, GOLD_DARK, border=CRIMSON), 28.4, 27.4, U)
    stamp(b, fx.rug(7.0, 9.0, ROSE, border="#f6e0e4"), -30.4, 27.0, U)




# ================================================================= the roof
def _onion(b: ArenaArea, x: float, y: float, z: float, r: float, colour: str, lit: str = LAMP) -> None:
    """An onion of a dome on a drum: gilt ring, green copper, a needle."""
    b.cyl([x, y + 0.5, z], [r * 2.3, 1.0, r * 2.3], GOLD, material="metal")
    b.sphere([x, y + r * 1.05, z], [r * 2.35, r * 2.1, r * 2.35], colour)
    b.cone([x, y + r * 2.45, z], [r * 1.35, r * 1.5, r * 1.35], colour, collide=False)
    b.cyl([x, y + r * 3.5, z], [0.4, r * 1.2, 0.4], GOLD, material="metal", collide=False)
    b.sphere([x, y + r * 3.0, z], [1.1, 1.1, 1.1], GOLD, material="metal", collide=False)
    for k in range(10):
        a = k * TURN / 10.0
        b.box([x + math.sin(a) * r * 1.17, y + 0.9, z + math.cos(a) * r * 1.17], [0.6, 0.6, 0.6], lit, r=[0.0, a, 0.0], material="neon",
              collide=False)


def _roof(b: ArenaArea, g: Glasses) -> None:
    y = TOP
    # ---- the parapet: open balusters, a lamp on every pier
    for axis, at, lo, hi in (("x", Z1 - H, X0 + 4.0, X1 - 4.0), ("x", Z0 + H, X0 + 4.0, X1 - 4.0), ("z", X0 + H, Z0 + 4.0, Z1 - 4.0),
                             ("z", X1 - H, Z0 + 4.0, -4.7)):
        rail(b, axis, at, lo, hi, y, CREAM_DARK, height=2.8, cap=GOLD, t=0.8)
        n = int((hi - lo) / 11.0)
        for k in range(n + 1):
            u = lo + (hi - lo) * k / n
            p = [u, y + 2.0, at] if axis == "x" else [at, y + 2.0, u]
            b.box(p, [1.6, 4.0, 1.6], CREAM)
            b.sphere([p[0], y + 4.7, p[2]], [1.4, 1.4, 1.4], LAMP, material="neon", collide=False)
    # ---- the four towers and their onions
    for sx in (-1.0, 1.0):
        for z, base in ((38.0, Q), (-54.0, G)):
            x = sx * 76.0
            b.cyl([x, (base + y + 6.0) / 2.0, z], [8.4, y + 6.0 - base, 8.4], CREAM)
            for h in (G + 0.4, U, y):
                b.cyl([x, h, z], [9.2, 0.8, 9.2], GOLD, material="metal")
            for k in range(6):
                a = k * TURN / 6.0 + 0.5
                for h in (U + 6.0, y + 3.0):
                    b.box([x + math.sin(a) * 4.0, h, z + math.cos(a) * 4.0], [1.5, 3.4, 0.6], "#ffd884", r=[0.0, a, 0.0], material="neon", collide=False)
            _onion(b, x, y + 6.0, z, 4.6, ABSINTHE_DARK if (sx > 0) == (z > 0) else VIOLET)
    # ---- the balloon's deck over the Glass Floor: planks, the ring the
    # cables run to, the winch (the balloon is the script's)
    deck = rect(-65.0, -43.0, -41.0, -19.0)
    slab(b, deck, y + 0.8, 0.8, WOOD)
    tiled(b, deck, y + 0.8, "#b8845a", "planks", 11.0)
    for k in range(8):
        a = k * TURN / 8.0 + TURN / 16.0
        b.box([-54.0 + math.sin(a) * 9.2, y + 1.5, -30.0 + math.cos(a) * 9.2], [1.4, 1.4, 1.4], IRON, material="metal")
    b.cyl([-54.0, y + 0.95, -30.0], [13.0, 0.3, 13.0], CRIMSON, collide=False)
    b.cyl([-54.0, y + 1.02, -30.0], [11.6, 0.3, 11.6], CREAM, collide=False)
    b.box([-41.0 + 0.6, y + 1.8, -30.0], [2.6, 3.6, 4.6], IRON_GREEN, material="metal")
    b.cyl([-40.4, y + 4.2, -30.0], [2.4, 3.6, 2.4], BRASS, r=[math.pi / 2.0, 0.0, 0.0], material="metal", collide=False)
    flight(b, "z", -17.0, -19.0, -58.0, -50.0, y, y + 0.8, WOOD, fill=y, rise=0.8)
    for x, z in ((-66.0, -44.0), (-42.0, -16.0)):
        stamp(b, [B(0.0, 0.0, 0.0, 2.4, 1.6, 1.6, "#a8946a"), B(0.4, 1.6, 0.0, 1.8, 0.8, 1.4, "#c8b48a")], x, z, y)
    b.box([-54.0, y + 5.4, -42.6], [12.0, 3.0, 0.5], CRIMSON)
    for x in (-59.6, -48.4):
        b.box([x, y + 2.0, -42.6], [0.6, 4.0, 0.6], WOOD_DARK)
    letters(b, -54.0, y + 5.4, -42.35, "BALLON CAPTIF", 0.86, CRIMSON, "#ffe8b0", "z+", depth=0.1)
    # ---- the Camera Obscura: a dark round room (square, for the bricks),
    # its table, its eye on the roof
    x0, x1, z0, z1 = 44.0, 62.0, -43.0, -25.0
    top = y + 10.0
    for axis, at, lo, hi, gap in (("x", z0 + 0.3, x0, x1, None), ("x", z1 - 0.3, x0, x1, (50.0, 56.0)), ("z", x0 + 0.3, z0 + 0.6, z1 - 0.6, (-37.0, -31.0)),
                                  ("z", x1 - 0.3, z0 + 0.6, z1 - 0.6, None)):
        spans = [(lo, hi, y, top)] if gap is None else [(lo, gap[0], y, top), (gap[1], hi, y, top), (gap[0], gap[1], y + 8.4, top)]
        for a, c, ya, yb in spans:
            if axis == "x":
                b.box([(a + c) / 2.0, (ya + yb) / 2.0, at], [c - a, yb - ya, 0.6], VIOLET_DARK)
            else:
                b.box([at, (ya + yb) / 2.0, (a + c) / 2.0], [0.6, yb - ya, c - a], VIOLET_DARK)
    slab(b, rect(x0 - 0.8, x1 + 0.8, z0 - 0.8, z1 + 0.8), top + 0.6, 0.6, GOLD_DARK)
    b.cone([53.0, top + 3.6, -34.0], [17.0, 6.0, 17.0], ABSINTHE_DARK, collide=False)
    b.cyl([53.0, top + 6.6, -34.0], [2.4, 3.0, 2.4], BRASS, material="metal")
    tiled(b, rect(x0 + 0.6, x1 - 0.6, z0 + 0.6, z1 - 0.6), y, "#3a2a5a", "planks", 8.0)
    b.cyl([53.0, y + 0.3, -34.0], [7.6, 0.6, 7.6], WOOD_DARK)
    b.cyl([53.0, y + 1.6, -34.0], [5.0, 2.0, 5.0], WOOD)
    b.cyl([53.0, y + 2.8, -34.0], [7.0, 0.4, 7.0], BRASS, material="metal")
    g.hang("obscura", 53.0, y + 3.06, -34.0, "up", 6.6, 6.6, "table")
    b.cyl([53.0, y + 8.0, -34.0], [1.0, 4.0, 1.0], BRASS, material="metal")
    for x, z in ((46.4, -40.6), (59.6, -40.6), (59.6, -27.4)):
        stamp(b, [C(0.0, 0.0, 0.0, 1.6, 1.7, 1.6, WOOD), C(0.0, 1.7, 0.0, 1.8, 0.2, 1.8, CRIMSON)], x, z, y)
    for x in (x0 + 0.75, x1 - 0.75):
        b.box([x, y + 9.4, -34.0], [0.3, 0.4, 10.0], PURPLE_LAMP, material="neon", collide=False)
    b.box([53.0, y + 9.2, z1 + 0.12], [9.0, 1.3, 0.24], GOLD_DARK)
    letters(b, 53.0, y + 9.2, z1 + 0.24, "CAMERA OBSCURA", 0.72, GOLD_DARK, "#fff0c0", "z+", depth=0.08)
    g.room("obscura", [[x0 - 14.0, x1, z0, z1 + 16.0, y, top]], [], dark="#120c20",
           feed={"eye": [0.0, 44.0, CZ + 0.4], "at": [0.0, G, CZ], "fov": 62.0, "aspect": 1.0, "share": 0.55, "show": "hall"})
    # ---- chimneys and vents, so that the roof is not a plain
    for x, z in ((-30.0, -46.0), (28.0, 31.0), (-66.0, 20.0), (-42.0, 8.0), (68.0, -16.0)):
        b.box([x, y + 2.6, z], [4.0, 5.2, 2.6], "#a8543a")
        b.box([x, y + 5.4, z], [4.6, 0.5, 3.2], CREAM_DARK)
        for dx in (-1.1, 1.1):
            b.cyl([x + dx, y + 6.4, z], [1.0, 1.6, 1.0], COPPER)
    for x, z, w_, d in ((-54.0, 14.0, 14.0, 9.0), (-28.0, 24.0, 6.0, 8.0), (0.0, 22.0, 12.0, 6.0)):
        b.box([x, y + 0.8, z], [w_, 1.6, d], IRON_GREEN)
        b.box([x, y + 2.0, z], [w_ - 0.6, 0.8, d - 0.6], "#a8f0ff", material="glass", alpha=0.6)
        b.box([x, y + 1.7, z], [w_ - 1.6, 0.2, d - 1.6], LAMP, material="neon", collide=False)


# ================================================================= the front
def _front(b: ArenaArea, g: Glasses) -> None:
    """The face it turns to the river: arches of lamps, gilt and green, the
    fan of light behind the Fairy, the water coming down."""
    f = Z1
    # ---- pilasters, bands, a frieze; rows of lamps along everything
    for x in (-73.0, -62.0, -49.6, -36.6, -21.4, -16.4, -6.3, 6.3, 16.4, 21.4, 36.6, 46.1, 54.7, 63.6, 73.0):
        lo = Q if abs(x) > 50.0 else G
        b.box([x, (lo + TOP) / 2.0, f + 0.3], [1.3, TOP - lo, 0.6], CREAM_DARK)
        b.box([x, TOP - 1.0, f + 0.45], [2.0, 1.6, 0.9], GOLD, material="metal", collide=False)
        b.box([x, G + 0.7, f + 0.45], [1.9, 1.4, 0.9], GOLD_DARK, collide=abs(x) < 50.0)
    for lo, hi in ((X0 + 3.4, -21.0), (21.0, X1 - 3.4)):
        b.box([(lo + hi) / 2.0, C1 + 0.3, f + 0.2], [hi - lo, 1.2, 0.4], TEAL, collide=False)
        _bulbs(b, "x", f + 0.5, lo, hi, C1 + 0.3, 1.9)
    b.box([0.0, TOP - 0.2, f + 0.5], [X1 - X0 - 8.0, 1.1, 1.0], GOLD, material="metal", collide=False)
    _bulbs(b, "x", f + 1.05, X0 + 5.0, X1 - 5.0, TOP - 0.2, 2.0, 0.55)
    # an arch of lamps over each wing window and each door
    for x in (-67.2, -54.6, -42.0):
        for y in (G + 11.0, U + 10.0):
            _arch(b, "z-", f + 0.02, x, y - 0.3, 3.6, GOLD, 0.6, 0.4, 7, LAMP, 0.42)
    for x in (42.1, 50.1, 59.3, 67.9):
        _arch(b, "z-", f + 0.02, x, TOP - 2.9, 3.6, ABSINTHE_DARK, 0.7, 0.5, 7, LAMP, 0.36)
    for x, r in ((-11.4, 3.7), (0.0, 5.0), (11.4, 3.7)):
        _arch(b, "z-", f + 0.02, x, G + (11.0 if x == 0.0 else 9.8), r, GOLD, 0.9, 0.6, 9, LAMP, 0.42)
    _arch(b, "z-", f + 0.02, 0.0, U + 6.5, 8.0, TEAL, 1.0, 0.5, 15, "#8affd8", 1.0)
    _arch(b, "z-", f + 0.02, 0.0, U + 6.5, 9.3, GOLD, 0.8, 0.6, 17, LAMP, 1.0)
    b.box([0.0, C1 + 0.2, f + 0.4], [21.0, 2.0, 0.8], TEAL_DARK)
    letters(b, 0.0, C1 + 0.2, f + 0.8, "PALAIS DES ILLUSIONS", 1.3, TEAL_DARK, "#fff0b0", "z+", depth=0.14)
    # ---- the crest: a stepped gable on the roof's edge, the Fairy on it (her
    # star and the fan of light behind her turn: the script's)
    for k in range(5):
        w_ = 34.0 - k * 6.4
        b.box([0.0, TOP + 1.0 + k * 1.9, f - 1.6], [w_, 1.9, 2.4 - k * 0.12], CREAM if k % 2 else CREAM_DARK)
        for sx in (-1.0, 1.0):
            b.box([sx * (w_ / 2.0 - 0.9), TOP + 2.25 + k * 1.9, f - 1.6], [1.2, 0.6, 2.7], GOLD, material="metal")
    b.box([0.0, TOP + 11.3, f - 1.6], [4.6, 1.6, 3.2], GOLD, material="metal")
    fy = TOP + 12.1
    robe = "#e8f0ff"
    for y0, w_, d, h in ((0.0, 3.4, 2.6, 2.6), (2.6, 2.6, 2.0, 2.4), (5.0, 2.1, 1.4, 2.2)):
        b.box([0.0, fy + y0 + h / 2.0, f - 1.6], [w_, h, d], robe)
    b.box([0.0, fy + 7.9, f - 1.6], [1.3, 1.4, 1.3], "#f8e8d0")
    b.box([0.0, fy + 8.7, f - 1.7], [1.5, 0.5, 1.5], GOLD, material="metal", collide=False)
    for sx in (-1.0, 1.0):
        b.box([sx * 1.7, fy + 7.4, f - 1.6], [0.6, 3.4, 0.6], "#f8e8d0", r=[0.0, 0.0, -sx * 0.55], collide=False)
    # ---- the parvis: its paving, the balustrade, candelabra
    s = [rect(-13.0, 13.0, 42.4, 52.0)]
    for piece in carve(rect(-49.4, 49.4, f, 51.4), s):
        tiled(b, piece, G, "#d8d0e0", "pal_lilies", 8.0)
    for lo, hi in ((-49.7, -45.2), (-31.8, -13.0), (13.0, 31.8), (45.2, 49.7)):
        rail(b, "x", 51.7, lo, hi, G, CREAM_DARK, height=2.8, cap=GOLD, t=0.6)
    for sx in (-1.0, 1.0):
        rail(b, "z", sx * 49.7, f + 0.6, 51.4, G, CREAM_DARK, height=2.8, cap=GOLD, t=0.6)
        for x, z in ((sx * 47.4, 38.6), (sx * 22.0, 49.4), (sx * 16.6, 40.0)):
            b.box([x, G + 0.9, z], [2.4, 1.8, 2.4], CREAM_DARK)
            _globe_lamp(b, x, G + 1.8, z, 7.6, ABSINTHE_DARK, 3)
        for lo, hi in ((sx * 45.2, 52.0), (sx * 31.8, 52.0)):
            _banister(b, "z", lo, 68.0, 52.0, Q, G, CREAM_DARK, GOLD, rise=1.3, first=0, h=2.8, t=0.6)
        for x in (sx * 45.2, sx * 31.8):
            b.box([x, Q + 2.0, 69.0], [2.0, 4.0, 2.0], CREAM)
            _globe_lamp(b, x, Q + 4.0, 69.0, 5.0, ABSINTHE_DARK, 1)
    # ---- the basin it all comes from, on the parvis
    for lo, hi, a, c in ((-13.0, 13.0, 42.4, 43.4), (-13.0, -12.0, 43.4, 52.0), (12.0, 13.0, 43.4, 52.0)):
        slab(b, rect(lo, hi, a, c), G + 1.5, 1.5, CREAM_DARK)
    slab(b, rect(-12.0, 12.0, 43.4, 52.0), G + 0.7, 0.7, "#1a4a8a")
    for x in (-13.6, 13.6):                          # the flambeaux at its corners
        b.box([x, G + 1.9, 42.6], [2.4, 3.8, 2.4], CREAM)
        b.box([x, G + 4.0, 42.6], [2.9, 0.4, 2.9], GOLD, material="metal")
        b.add("bowl", [x, G + 4.8, 42.6], [3.4, 1.6, 3.4], BRASS, material="metal", collide=False)
    b.box([0.0, G + 1.1, 47.7], [24.0, 0.1, 8.6], "#6ad0ff", material="glass", alpha=0.6, collide=False)
    # ---- the steps the water takes either side of the grotto's mouth
    for sx in (-1.0, 1.0):
        for k in range(4):
            y, z = 8.6 - k * 2.1, 52.0 + k * 2.4
            lo, hi = sorted((sx * 10.0, sx * (24.0 + k * 1.2)))
            slab(b, rect(lo, hi, z, z + 2.4), y, y, "#5a5a94", studs=True)
            b.box([(lo + hi) / 2.0, y + 0.1, z + 1.1], [hi - lo - 0.8, 0.2, 2.0], ("#5ae0ff", "#9a8aff", "#ff8ad8", "#8affb0")[k], material="glass",
                  alpha=0.55, collide=False)
        # the pool at the foot
        lo, hi = sorted((sx * 6.0, sx * 29.4))
        slab(b, rect(lo, hi, 61.6, 71.0), Q + 0.3, 0.3, "#1a3a7a")
        for a, c, d, e in ((lo, hi, 70.0, 71.0), (lo, lo + 1.0, 61.6, 70.0), (hi - 1.0, hi, 61.6, 70.0)):
            slab(b, rect(a, c, d, e), Q + 1.4, 1.1, CREAM_DARK)
        b.box([(lo + hi) / 2.0, Q + 0.95, 65.8], [hi - lo - 2.0, 0.1, 8.4], "#5ac8ff", material="glass", alpha=0.62, collide=False)
        for k in range(3):
            b.cyl([sx * (11.0 + k * 6.6), Q + 0.8, 66.0], [1.6, 1.0, 1.6], GOLD, material="metal")
    # the rock face of the grotto's mouth, and the lip over it
    b.box([0.0, G - 0.9, 52.35], [20.0, 1.8, 0.7], "#5a5a94")
    for sx in (-1.0, 1.0):
        b.box([sx * 9.7, 4.2, 52.5], [0.6, 8.4, 1.0], "#46467a")


# ================================================================= the quay
def _quay(b: ArenaArea, g: Glasses, s: Surfaces, rng: random.Random) -> None:
    hx = HALF[0]
    # ---- the paving: cobbles, a crossing of pale stone before the pools
    s.reserve(rect(-50.0, 50.0, Z1, 52.0))
    for sx in (-1.0, 1.0):
        s.reserve(rect(*sorted((sx * 32.0, sx * 45.0)), 52.0, 68.0))
        s.reserve(rect(*sorted((sx * 10.0, sx * 27.6)), 52.0, 61.6))
        s.reserve(rect(*sorted((sx * 6.0, sx * 29.4)), 61.6, 71.0))
    s.reserve(rect(-hx, -X1, Z1, 46.0))
    s.reserve(rect(X1, hx, Z1, 54.0))
    s.lay(rect(-hx, hx, 71.0, 75.4), 0.12, "#a89cb8")
    s.lay(rect(-6.0, 6.0, 52.0, 71.0), 0.12, "#a89cb8")
    s.lay(rect(-hx, hx, 88.4, 90.0), 0.12, "#a89cb8")
    s.lay(rect(-hx, hx, Z1, 71.0), 0.1, COBBLE, studs=True)
    # ---- the Moving Pavement: a slow deck and a fast one, their skirts
    s.reserve(rect(-hx, hx, 75.4, 88.4))
    for z0, z1, y, c in ((75.4, 76.4, 0.5, IRON_GREEN), (*DECKS[0][2:5], "#7a5a3a"), (*DECKS[1][2:5], "#8a6a44"), (87.4, 88.4, 1.0, IRON_GREEN)):
        slab(b, rect(-94.0, 94.0, z0, z1), y, y, c)
    for lo, hi in ((-hx, -94.0), (94.0, hx)):
        slab(b, rect(lo, hi, 75.4, 88.4), 0.12, 0.12, "#a89cb8")
    # its two stations: a turntable, a roof like a fan, the name
    for sx in (-1.0, 1.0):
        x = sx * 99.0
        b.cyl([x, 0.5, 82.0], [9.0, 1.0, 9.0], IRON_GREEN, material="metal")
        b.cyl([x, 5.6, 82.0], [0.9, 9.4, 0.9], IRON_GREEN, material="metal")
        b.cyl([x, 10.6, 82.0], [12.0, 0.8, 12.0], ABSINTHE_DARK)
        b.cone([x, 12.2, 82.0], [11.0, 2.4, 11.0], ABSINTHE, collide=False)
        for k in range(8):
            a = k * TURN / 8.0
            b.box([x + math.sin(a) * 5.4, 10.0, 82.0 + math.cos(a) * 5.4], [0.6, 0.6, 0.6], LAMP, r=[0.0, a, 0.0], material="neon", collide=False)
        b.box([x - sx * 5.8, 8.4, 82.0], [0.4, 1.5, 9.6], CRIMSON, collide=False)
        letters(b, x - sx * 6.0, 8.4, 82.0, "TROTTOIR", 1.1, CRIMSON, "#fff0c0", "x-" if sx > 0 else "x+", depth=0.1)
    # ---- the parapet over the river, lamps along it, the steps down
    for lo, hi in ((-hx, -65.0), (-57.0, 57.0), (65.0, hx)):
        rail(b, "x", 91.2, lo, hi, Q, STONE, height=2.8, cap=STONE_DARK, t=1.2)
    for x in range(-96, 100, 24):
        if abs(abs(x) - 61) < 5:
            continue
        _globe_lamp(b, float(x), Q + 0.12, 89.4, 10.0, ABSINTHE_DARK, 3)
    for x in (-84.0, -60.0, 60.0, 84.0):
        _globe_lamp(b, x, Q + 0.12, 73.4, 10.0, ABSINTHE_DARK, 3)
    # ---- the river, out to the other bank; a wall in the air at the edge
    b.box([0.0, -4.6, 170.0], [520.0, 0.2, 156.0], "#16244e", collide=False, alpha=0.96)
    b.box([0.0, 6.0, HALF[1] + 1.0], [2 * hx + 30.0, 40.0, 2.0], "#ffffff", alpha=0.0)
    for x in (-59.0, 59.0):
        b.box([x, -2.0, RIVER_Z + 7.4], [13.0, 8.0, 0.8], STONE)
    # ---- stalls and what stands about on a quay
    for x, c, top in ((-62.0, CRIMSON, "CHAUDS LES MARRONS"), (72.0, TEAL, "FLEURS")):
        stamp(b, [B(0.0, 0.0, 0.0, 7.0, 3.2, 3.4, WOOD), B(0.0, 3.2, 0.0, 7.4, 0.3, 3.8, WOOD_DARK), B(-3.3, 3.5, 1.5, 0.4, 5.0, 0.4, WOOD_DARK),
                  B(3.3, 3.5, 1.5, 0.4, 5.0, 0.4, WOOD_DARK), B(-3.3, 3.5, -1.5, 0.4, 5.0, 0.4, WOOD_DARK), B(3.3, 3.5, -1.5, 0.4, 5.0, 0.4, WOOD_DARK)],
              x, 60.0, 0.1)
        for k in range(7):
            b.box([x - 3.6 + k * 1.2, 9.0 - abs(k % 2) * 0.02, 60.4], [1.2, 0.4, 5.4], c if k % 2 else CREAM)
        b.box([x, 8.0, 63.0], [7.0, 1.3, 0.3], WOOD_DARK, collide=False)
        letters(b, x, 8.0, 63.15, top, 0.62 if len(top) > 8 else 0.9, WOOD_DARK, "#ffe8b0", "z+", depth=0.08)
    b.cyl([-62.0, 0.1 + 4.0, 60.0], [2.6, 1.4, 2.6], IRON, material="metal")
    b.cyl([-62.0, 0.1 + 4.8, 60.0], [2.2, 0.2, 2.2], "#ff7a2a", material="neon", collide=False)
    for k in range(9):
        b.box([69.4 + k * 0.65, 0.1 + 4.0, 59.6 + (k % 3) * 0.5], [0.5, 1.0, 0.5], (ROSE, "#ffb03a", WHITE, VIOLET)[k % 4], r=[0.0, k * 0.4, 0.0], collide=False)
    for x, z, q in ((-76.0, 71.8, 0), (-30.0, 73.6, 0), (30.0, 73.6, 0), (74.0, 71.8, 0)):
        stamp(b, fx.bench(6.0, WOOD, IRON_GREEN), x, z, 0.12, q)
    for x, z in ((-52.0, 64.0), (-92.0, 64.0), (52.0, 66.0), (90.0, 64.0)):
        _plane_tree(b, x, 0.1, z, rng)
    # the souvenir stall: little towers, and a balloon seller's post
    stamp(b, [B(0.0, 0.0, 0.0, 6.0, 3.0, 3.0, TEAL_DARK), B(0.0, 3.0, 0.0, 6.4, 0.3, 3.4, GOLD, m="metal")], -82.0, 58.0, 0.1)
    for k in range(5):
        stamp(b, [B(0.0, 0.0, 0.0, 0.8, 0.3, 0.8, BRASS, m="metal"), B(0.0, 0.3, 0.0, 0.5, 0.7, 0.5, BRASS, m="metal"),
                  B(0.0, 1.0, 0.0, 0.2, 1.0, 0.2, BRASS, m="metal")], -84.2 + k * 1.1, 58.0, 0.1 + 3.3)


def _plane_tree(b: ArenaArea, x: float, y: float, z: float, rng: random.Random, s: float = 1.0) -> None:
    """A plane tree in its grate, paper lanterns among the leaves."""
    b.box([x, y + 0.08, z], [5.0, 0.16, 5.0], IRON, collide=False)
    b.cyl([x, y + 5.4 * s, z], [1.5 * s, 10.8 * s, 1.5 * s], "#7a6a54")
    for k in range(5):
        a, r = k * TURN / 5.0, 2.6 * s
        b.box([x + math.sin(a) * r, y + (12.4 + (k % 2) * 1.6) * s, z + math.cos(a) * r], [4.6 * s, 3.4 * s, 4.6 * s], ("#3a8a4a", "#2f7a44", "#4a9a4a")[k % 3],
              r=[0.0, a, 0.0], collide=False)
        lx, lz = x + math.sin(a) * 4.2 * s, z + math.cos(a) * 4.2 * s
        b.box([lx, y + 10.8 * s, lz], [0.08, 1.6, 0.08], INK, r=[0.0, HAIR, 0.0], collide=False)
        b.sphere([lx, y + 9.6 * s, lz], [1.1, 1.3, 1.1], ("#ff9a4a", "#ffe05a", "#ff6a8a", "#8affc0", "#c08aff")[k], r=[0.0, HAIR, 0.0],
                 material="neon", collide=False)
    b.box([x, y + 15.2 * s, z], [5.0 * s, 3.0 * s, 5.0 * s], "#3a8a4a", r=[0.0, 0.4, 0.0], collide=False)


# ======================================================= the street of nations
def _nations(b: ArenaArea, rng: random.Random) -> None:
    """The Rue des Nations: four countries nobody has been to, each with a
    front door to be proud of."""
    x0, face = -HALF[0], -93.0
    y = G
    for z in (-76.0, -40.0, -10.0):
        _globe_lamp(b, -77.6, y, z, 9.0, ABSINTHE_DARK, 3)

    def shell(z0, z1, h, colour, y_=G, door=None):
        """Its front wall and sides, a door painted in it."""
        b.box([(x0 + face) / 2.0, y_ + h / 2.0, (z0 + z1) / 2.0], [face - x0, h, z1 - z0], colour)
        if door:
            zc, w_, dh, c = door
            b.box([face + 0.05, y_ + dh / 2.0, zc], [0.1, dh, w_], c, collide=False)

    def steps(z0, z1, y_=G):
        slab(b, rect(face, face + 2.0, z0, z1), y_ + 1.6, 1.6, STONE)
        slab(b, rect(face + 2.0, face + 4.0, z0, z1), y_ + 0.8, 0.8, STONE)

    # ---- the Sultanate of Kandarra: horseshoe arch, blue tile, a minaret
    shell(-82.0, -60.0, 15.0, "#f4ead0", door=(-71.0, 6.0, 8.0, "#123a6a"))
    steps(-76.0, -66.0)
    for z in (-79.6, -62.4):
        b.box([face + 0.05, y + 5.4, z], [3.0, 8.0, 0.1], "#1f6ac8", collide=False, decal="pal_zellij", r=[0.0, math.pi / 2.0, 0.0])
    b.box([face + 0.3, y + 13.6, -71.0], [0.6, 1.6, 22.0], "#1f8a9a", collide=False)
    for k in range(11):
        b.box([face - 0.6, y + 15.9, -81.0 + k * 2.0], [1.2, 1.8, 1.1], "#f4ead0")
        b.box([face + 0.7, y + 13.6, -81.0 + k * 2.0], [0.4, 0.5, 0.5], LAMP, material="neon", collide=False)
    _arch(b, "x-", face + 0.2, -71.0, y + 7.4, 3.9, GOLD, 1.1, 0.5, 13, LAMP, 1.0)
    b.cyl([face - 5.0, y + 15.0 + 8.0, -78.0], [5.0, 16.0, 5.0], "#f4ead0")
    b.cyl([face - 5.0, y + 31.0, -78.0], [6.6, 1.1, 6.6], "#1f8a9a", collide=False)
    b.sphere([face - 5.0, y + 34.2, -78.0], [5.4, 6.0, 5.4], GOLD, material="metal", collide=False)
    b.sphere([face - 5.4, y + 17.4, -68.0], [11.0, 10.0, 11.0], "#1f8a9a", collide=False)
    # ---- the Duchy of Fjordelande: a stave house, roof on roof, dragons
    shell(-54.0, -34.0, 11.0, "#7a3a24", door=(-44.0, 5.6, 8.0, "#2a1408"))
    steps(-49.0, -39.0)
    for k in range(10):
        b.box([face + 0.12, y + 5.5, -53.0 + k * 2.0], [0.24, 11.0, 0.5], "#5a2816", collide=False)
    for k in range(4):
        wide = 22.0 - k * 5.2
        b.box([(x0 + face) / 2.0 + 0.5, y + 11.6 + k * 3.4, -44.0], [face - x0 + 1.6 - k * 2.2, 1.2, wide], "#2a4a3a" if k % 2 else "#1f3a30")
        b.box([(x0 + face) / 2.0, y + 13.6 + k * 3.4, -44.0], [face - x0 - 1.0 - k * 2.6, 2.8, wide - 3.4], "#8a4428")
        for sz in (-1.0, 1.0):
            b.box([face + 0.6 - k * 1.1, y + 13.0 + k * 3.4, -44.0 + sz * (wide / 2.0 - 0.2)], [0.8, 2.2, 0.6], GOLD, r=[0.0, 0.0, -0.5], material="metal", collide=False)
    b.cone([(x0 + face) / 2.0, y + 28.0, -44.0], [5.0, 8.0, 5.0], "#1f3a30", collide=False)
    for z in (-50.4, -37.6):
        b.box([face + 0.14, y + 7.0, z], [0.28, 3.0, 2.4], "#ffc05a", material="neon", collide=False)
    # ---- the Kingdom of Pamplemousse: half a grapefruit three storeys high
    shell(-27.0, -5.0, 12.0, "#f8d08a", door=(-16.0, 6.0, 8.4, "#a83a4a"))
    steps(-21.0, -11.0)
    b.sphere([(x0 + face) / 2.0 + 1.0, y + 12.0, -16.0], [16.0, 19.0, 21.0], "#ffb83a", collide=False)
    b.cyl([face + 0.5, y + 13.4, -16.0], [16.0, 1.0, 16.0], "#fff0c8", r=[0.0, 0.0, math.pi / 2.0], collide=False)
    b.cyl([face + 0.62, y + 13.4, -16.0], [14.4, 0.8, 14.4], "#ff7a6a", r=[0.0, 0.0, math.pi / 2.0], collide=False)
    for z in (-24.0, -8.0):
        b.cyl([face + 1.4, y + 5.2, z], [1.4, 10.4, 1.4], WHITE)
        b.sphere([face + 1.4, y + 11.4, z], [2.4, 2.4, 2.4], "#ff9a4a")
    # ---- the Republic of Bergamote: a teapot of a house, on the terrace
    y = MID
    shell(24.0, 37.0, 9.0, "#7ac8a8", y_=MID, door=(30.5, 5.6, 7.6, "#1f5a4a"))
    b.sphere([(x0 + face) / 2.0, y + 10.0, 30.5], [14.0, 13.0, 13.0], "#e8f4f0", collide=False)
    b.sphere([(x0 + face) / 2.0, y + 17.4, 30.5], [2.6, 2.6, 2.6], GOLD, material="metal", collide=False)
    b.cyl([(x0 + face) / 2.0, y + 15.8, 30.5], [7.0, 1.0, 7.0], "#7ac8a8", collide=False)
    b.box([face + 0.6, y + 12.0, 30.5], [1.6, 7.0, 1.8], "#e8f4f0", r=[0.0, 0.0, -0.6], collide=False)
    b.box([face + 0.25, y + 7.9, 30.5], [0.5, 1.4, 12.6], CRIMSON, collide=False)
    # their names, and the arch over the street's end
    for z, name, y_ in ((-71.0, "KANDARRA", G + 11.6), (-44.0, "FJORDELANDE", G + 10.0), (-16.0, "PAMPLEMOUSSE", G + 9.8), (30.5, "BERGAMOTE", MID + 7.9)):
        letters(b, face + (0.5 if z > 0 else 0.62 if z < -60 else 0.3), y_, z, name, 1.1, CRIMSON if z > 0 else "#5a2a1a", "#ffe8b0", "x+", depth=0.1)
    for z in (-57.0, -30.5, 2.0):
        b.box([(x0 + face) / 2.0, G + 3.0, z], [face - x0, 6.0, 2.6], "#2a6a3a", studs=True)
    b.box([(x0 + face) / 2.0, G + 3.0, 8.0], [face - x0, 6.0, 9.0], "#2a6a3a", studs=True)
    for x in (-82.4, -75.0):
        b.box([x, G + 5.0, 13.0], [1.2, 10.0, 1.2], IRON_GREEN, material="metal")
    b.box([-78.7, G + 10.6, 13.0], [9.6, 1.8, 0.8], ABSINTHE_DARK)
    letters(b, -78.7, G + 10.6, 13.4, "RUE DES NATIONS", 0.72, ABSINTHE_DARK, "#ffe8b0", "z+", depth=0.08)
    # string the street with flags of nowhere: poles by the palace wall
    for z in (-58.0, -26.0):
        b.cyl([-76.4, G + 7.0, z], [0.5, 14.0, 0.5], WHITE)
        b.sphere([-76.4, G + 14.3, z], [0.9, 0.9, 0.9], GOLD, material="metal", collide=False)


# ================================================= the court, the east garden
def _court(b: ArenaArea, rng: random.Random) -> None:
    """Behind the palace: the Court of Scenery, where yesterday's illusions
    lean on each other, and the glassblowers' shed at the end of it."""
    y = G
    s0, s1 = COURT_Z, Z0
    for x, z, w_, pic, c, turn in ((-44.0, -80.0, 16.0, "pal_moon", "#2a3a7a", 0), (-24.0, -80.6, 14.0, "pal_waves", "#2a7aa8", 0),
                                   (22.0, -80.0, 15.0, "pal_castle", "#6a4a8a", 0), (40.0, -80.6, 13.0, "opera_trees", "#3a7a4a", 0)):
        b.box([x, y + 6.5, z], [w_, 13.0, 0.5], c)
        b.box([x, y + 6.5, z + 0.3], [w_ - 0.6, 12.4, 0.1], c, collide=False, decal=pic)
        for dx in (-w_ / 2.0 + 1.0, w_ / 2.0 - 1.0):
            b.box([x + dx, y + 1.6, z - 1.0], [0.5, 3.2, 1.6], WOOD)
    # the scenery wagons, one with the moon still on it
    stamp(b, [B(0.0, 1.2, 0.0, 12.0, 0.8, 6.0, WOOD), B(0.0, 2.0, 0.0, 9.0, 0.4, 5.0, WOOD_DARK)], -14.0, -70.0, y)
    stamp(b, [B(0.0, 1.2, 0.0, 12.0, 0.8, 6.0, WOOD), B(-3.0, 2.0, 0.0, 4.0, 3.4, 4.0, "#8a6a42"), B(2.4, 2.0, 0.4, 3.6, 2.4, 3.6, "#a8845a")], 30.0, -66.0, y)
    for x, z in ((-14.0, -70.0), (30.0, -66.0)):
        for dx in (-4.6, 4.6):
            for dz in (-3.2, 3.2):
                b.box([x + dx, y + 1.0, z + dz], [2.0, 2.0, 0.5], IRON)
    b.cyl([-14.0, y + 7.4, -70.0], [9.6, 1.0, 9.6], "#fff0b0", r=[math.pi / 2.0, 0.0, 0.0], material="neon")
    b.cyl([-15.8, y + 8.2, -69.3], [2.6, 0.4, 2.6], "#e8d080", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    b.cyl([-12.2, y + 6.0, -69.3], [1.8, 0.4, 1.8], "#e8d080", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    for x, z in ((-62.0, -76.0), (-66.0, -72.0), (6.0, -78.0), (54.0, -60.0), (58.0, -62.4)):
        stamp(b, [B(0.0, 0.0, 0.0, 4.4, 4.4, 4.4, rng.choice((WOOD, "#a8743a", "#7a5a44")))], x, z, y)
    stamp(b, [B(0.0, 0.0, 0.0, 3.2, 3.2, 3.2, "#a8845a")], 55.4, -61.0, y + 4.4)
    for x in (-60.0, -34.0, 14.0, 48.0):
        _globe_lamp(b, x, y, -57.0, 9.0, ABSINTHE_DARK, 1)
    # ---- the glassblowers: a shed open to the yard, two furnaces, racks of
    # colour, the bench where the long pipes turn
    x0, x1, z0, z1 = 80.0, 104.0, -80.0, -56.0
    slab(b, rect(x0, x1, z0, z1), y + 0.5, 0.5, "#8a5a44", studs=True)
    b.box([x1 - 0.5, y + 7.0, (z0 + z1) / 2.0], [1.0, 13.0, z1 - z0], "#a8543a")
    b.box([(x0 + x1 - 1.0) / 2.0, y + 7.0, z0 + 0.5], [x1 - x0 - 1.0, 13.0, 1.0], "#a8543a")
    for x, z in ((x0 + 0.8, z1 - 0.8), (x0 + 0.8, -68.0), (92.0, z1 - 0.8), (x1 - 1.8, z1 - 0.8)):
        b.box([x, y + 7.0, z], [1.2, 13.0, 1.2], IRON_GREEN, material="metal")
    for k in range(4):
        b.box([(x0 + x1) / 2.0, y + 13.9 + k * 0.8, (z0 + z1) / 2.0], [x1 - x0 + 1.0 - k * 5.0, 0.8, z1 - z0 + 1.0 - k * 1.0], ("#5a3a5a", "#6a4a6a")[k % 2])
    for x in (86.0, 97.0):
        b.box([x, y + 2.8, z0 + 3.4], [7.0, 4.6, 4.8], "#7a4434")
        b.box([x, y + 6.0, z0 + 3.4], [5.0, 1.8, 3.6], "#8a5040")
        b.box([x, y + 3.2, z0 + 5.86], [2.6, 2.2, 0.2], "#ff9a2a", material="neon", collide=False)
        b.box([x, y + 10.0, z0 + 3.0], [2.0, 6.4, 2.0], "#7a4434")
    stamp(b, fx.table(9.0, 3.2, WOOD, WOOD_DARK), 90.0, -66.0, y + 0.5)
    for z in (-64.0, -60.0):
        stamp(b, fx.shelf_unit(3.4, 3, 2.0, WOOD_DARK, metal=False), x1 - 2.2, z, y + 0.5, 3)
        for lev in fx.shelf_tops(3)[1:]:
            for j in range(3):
                b.cyl([x1 - 2.2, y + 0.5 + lev + 0.6, z - 1.1 + j * 1.1], [0.8, 1.2, 0.8], (ABSINTHE, "#ff6a8a", "#5ac8ff", GOLD, VIOLET)[(j + int(lev)) % 5], material="glass",
                      alpha=0.85, collide=False)
    b.box([88.0, y + 12.0, z1 + 0.1], [14.0, 1.8, 0.5], WOOD_DARK, collide=False)
    letters(b, 88.0, y + 12.0, z1 + 0.35, "VERRERIE", 1.3, WOOD_DARK, "#ffb86a", "z+", depth=0.1)


def _garden(b: ArenaArea, rng: random.Random) -> None:
    """The east garden: a luminous fountain on the high terrace, hedges and
    orange trees down to the quay."""
    y = G
    b.cyl([91.0, y + 0.7, -10.0], [22.0, 1.4, 22.0], CREAM_DARK)
    b.cyl([91.0, y + 1.45, -10.0], [19.6, 0.12, 19.6], "#5ac8ff", material="glass", alpha=0.85)
    b.cyl([91.0, y + 2.6, -10.0], [5.0, 2.6, 5.0], CREAM)
    b.cyl([91.0, y + 4.1, -10.0], [9.0, 0.7, 9.0], GOLD, material="metal")
    b.cyl([91.0, y + 6.0, -10.0], [1.8, 3.4, 1.8], CREAM)
    b.cyl([91.0, y + 7.9, -10.0], [4.6, 0.6, 4.6], GOLD, material="metal")
    for k in range(12):
        a = k * TURN / 12.0
        b.box([91.0 + math.sin(a) * 9.0, y + 1.56, -10.0 + math.cos(a) * 9.0], [0.7, 0.3, 0.7], ("#ff8ad8", "#8affd0", "#ffe08a")[k % 3], r=[0.0, a, 0.0],
              material="neon", collide=False)
    for x, z, w_, d in ((103.0, -10.0, 3.0, 40.0), (91.0, -36.0, 20.0, 3.0), (79.0, -30.0, 3.0, 10.0), (103.0, 24.0, 3.0, 7.0)):
        b.box([x, y + 2.0, z], [w_, 4.0, d], "#2a6a3a", studs=True)
        b.box([x, y + 4.2, z], [w_ - 0.8, 0.4, d - 0.8], "#3a8a4a", collide=False)
    for x, z, y_ in ((79.0, 17.0, G), (100.6, 12.0, G), (100.6, -28.0, G), (101.0, 34.0, MID), (84.0, 40.0, MID), (101.0, 60.0, Q + 0.1)):
        stamp(b, [B(0.0, 0.0, 0.0, 3.4, 2.6, 3.4, IRON_GREEN), B(0.0, 2.6, 0.0, 2.8, 0.2, 2.8, "#4a3424"), C(0.0, 2.8, 0.0, 0.6, 3.6, 0.6, WOOD)], x, z, y_)
        b.box([x, y_ + 8.2, z], [4.4, 3.6, 4.4], "#2f8a3a")
        for k in range(7):
            b.box([x + rng.uniform(-2.2, 2.2), y_ + 6.6 + rng.uniform(0.0, 2.6), z + (2.2 if k % 2 else -2.2)], [0.8, 0.8, 0.5], "#ff9a2a", collide=False)
    for x, z, q in ((91.0, 4.0, 2), (91.0, -24.0, 0), (78.0, -10.0, 1)):
        stamp(b, fx.bench(6.0, WOOD, IRON_GREEN), x, z, y, q)
    for x, z in ((80.0, 3.4), (80.0, -23.0), (101.0, 2.0), (101.0, -20.0)):
        _globe_lamp(b, x, y, z, 9.0, ABSINTHE_DARK, 3)
    # the terrace half way: flower beds in the pattern of a peacock's eye
    y = MID
    for cx, cz in ((88.0, 37.0),):
        for r, c, h in ((5.0, ABSINTHE_DARK, 0.6), (3.6, "#2ad0c0", 1.0), (2.0, VIOLET, 1.4)):
            b.cyl([cx, y + h / 2.0, cz], [r * 2.0, h, r * 2.0], c)
    rail(b, "x", 27.7, 92.2, 105.0, G, CREAM_DARK, height=2.8, cap=GOLD, t=0.6)
    rail(b, "x", 53.7, 96.2, 105.0, MID, CREAM_DARK, height=2.8, cap=GOLD, t=0.6)
    rail(b, "x", 21.7, -105.0, METRO[0] - 0.2, G, CREAM_DARK, height=2.8, cap=GOLD, t=0.6)
    rail(b, "x", 45.7, -105.0, -98.2, MID, CREAM_DARK, height=2.8, cap=GOLD, t=0.6)


# ======================================================= the city round it all
def _city(b: ArenaArea, rng: random.Random) -> None:
    """Paris round the hill: tall houses with their lamps lit, the far bank
    of the river all domes and garlands, the iron tower over it."""
    hx, hz = HALF[0], HALF[1]
    stone = ("#b8a888", "#c8b89a", "#a89878", "#d0c0a0", "#b0a090")

    def house(x, z, w_, d, h, base, face):
        """``face`` which way its lit front looks: "x+", "x-", "z+"."""
        sink = 3.0 + (int(abs(x) * 7 + abs(z) * 3) % 41) * 0.037
        b.box([x, base + (h - sink) / 2.0, z], [w_, h + sink, d], rng.choice(stone), collide=False)
        b.box([x, base + h + 2.6, z], [w_ - 1.4, 5.2, d - 1.4], "#4a4a68", collide=False)
        b.box([x + rng.uniform(-0.3, 0.3) * w_, base + h + 6.4, z], [2.0, 4.4, 2.0], "#9a5a44", collide=False)
        # its front: five floors of windows, painted; a row of dormers on the
        # slates over them
        along, s = (d, 1.0 if face == "x+" else -1.0) if face[0] == "x" else (w_, 1.0)
        yaw = s * math.pi / 2.0 if face[0] == "x" else 0.0
        pic = "pal_house_%d" % rng.randrange(3)
        b.box([x + s * (w_ / 2.0 + 0.06), base + h / 2.0, z] if yaw else [x, base + h / 2.0, z + d / 2.0 + 0.06], [along, h, 0.14], rng.choice(stone),
              r=[0.0, yaw, 0.0], collide=False, decal=pic)
        for k in range(3):
            u = (k - 1) * along / 3.4
            lit = rng.choice(("#ffd884", "#ffc06a", "#fff0b8", "#3a4060"))
            b.box([x + s * (w_ / 2.0 - 0.5), base + h + 2.4, z + u] if yaw else [x + u, base + h + 2.4, z + d / 2.0 - 0.5], [0.8, 2.6, 1.9] if yaw else [1.9, 2.6, 0.8],
                  lit, material="neon" if lit != "#3a4060" else "", collide=False)

    # ---- behind the court: solid, the end of the world that way
    b.box([0.0, G + 8.0, (COURT_Z - hz) / 2.0], [2 * hx, 16.0, hz + COURT_Z], "#8a7a68")
    for k in range(14):
        b.box([-hx + 2 * hx * (k + 0.5) / 14.0, G + 8.0, COURT_Z + 0.05], [2 * hx / 14.0 - 0.3, 16.0, 0.1], ("#b8a888", "#c8b89a", "#a89878")[k % 3], collide=False,
              decal="pal_house_%d" % (k * 2 % 3))
    b.box([0.0, G + 16.3, COURT_Z - 0.2], [2 * hx, 1.1, 1.2], CREAM_DARK)
    b.box([0.0, G + 19.0, COURT_Z - 6.0], [2 * hx - 1.0, 5.4, 9.0], "#4a4a68")
    # ---- the walls of the world either side: the pavilions' backs, a hedge
    # and a railing over the drop on the garden's
    m = b.margin
    k_ = m - 0.4
    b.box([-hx - k_ / 2.0, 14.0, 0.0], [k_, 28.0, 2 * (hz + k_) + 0.3], "#5a4a5c")
    b.box([hx + k_ / 2.0, 10.0, 0.0], [k_, 20.0, 2 * (hz + k_) + 0.3], "#24502f", studs=True)
    b.box([0.0, 14.0, -hz - k_ / 2.0], [2 * hx, 28.0, k_], "#5a4a5c")
    for k in range(26):
        z = -96.0 + k * 7.7
        b.box([hx + 1.4, 20.6 + (k % 3) * 0.4, z], [2.4, 1.4, 6.6], "#2f6a3a")
    # ---- rows of houses beyond, the hill climbing behind them
    for row, d in ((0, 16.0), (1, 46.0), (2, 78.0)):
        for k in range(9):
            z = -150.0 + k * 34.0 + row * 9.0
            if z < 100.0:
                house(-hx - m - d, z, 26.0, 30.0, rng.uniform(30.0, 40.0) + row * 11.0, 0.0, "x+")
        for k in range(10):
            x = -170.0 + k * 38.0 + row * 11.0
            house(x, -hz - m - d + 6.0, 34.0, 26.0, rng.uniform(34.0, 44.0) + row * 11.0, 4.0, "z+")
    for k in range(5):
        house(hx + m + 60.0, -140.0 + k * 40.0, 26.0, 34.0, rng.uniform(26.0, 38.0), 0.0, "x-")
    # ---- the other bank: its wall, its pavilions, garlands, trees
    far = 250.0
    b.box([0.0, -1.0, far + 40.0], [640.0, 8.0, 80.0], "#4a4a6a", collide=False)
    b.box([0.0, 3.3, far + 0.9], [640.0, 0.8, 2.0], STONE, collide=False)
    hues = (ABSINTHE_DARK, VIOLET, "#1f8a9a", CRIMSON, "#c8963a")
    for k in range(13):
        x = -270.0 + k * 45.0 + rng.uniform(-6.0, 6.0)
        h, w_ = rng.uniform(16.0, 30.0), rng.uniform(22.0, 32.0)
        z = far + 22.0 + rng.uniform(0.0, 16.0)
        b.box([x, 2.0 + h / 2.0 + 0.8, z], [w_, h, 18.0], rng.choice((CREAM, "#e8d0b0", "#d8c8e8")), collide=False)
        b.sphere([x, 3.0 + h, z], [w_ * 0.72, w_ * 0.7, w_ * 0.72], hues[k % 5], collide=False)
        b.cone([x, 3.0 + h + w_ * 0.35 + 3.8, z], [2.6, 9.0, 2.6], GOLD, material="metal", collide=False)
        for j in range(6):
            u = (j - 2.5) * w_ / 6.4
            b.box([x + u, 3.4 + h, z - 9.1], [1.2, 1.2, 0.4], LAMP, material="neon", collide=False)
            b.box([x + u, 8.0 + (j % 2) * 0.02, z - 9.1], [2.2, 6.0, 0.4], "#ffd884", material="neon", collide=False)
    for k in range(28):
        x = -290.0 + k * 21.5
        b.box([x, 6.0, far + 1.2], [0.6, 5.0, 0.6], IRON, collide=False)
        b.sphere([x, 9.0, far + 1.2], [2.0, 2.0, 2.0], LAMP, material="neon", collide=False)
    # ---- the tower, on the far bank to the west
    tx, tz, iron = -150.0, 380.0, "#7a5a4a"
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            b.box([tx + sx * 20.0, 34.0, tz + sz * 20.0], [7.0, 76.0, 7.0], iron, collide=False, r=[sz * 0.24, 0.0, -sx * 0.24])
            b.box([tx + sx * 8.6, 98.0, tz + sz * 8.6], [4.4, 70.0, 4.4], iron, collide=False, r=[sz * 0.1, 0.0, -sx * 0.1])
    for y_, w_ in ((68.0, 36.0), (132.0, 17.0)):
        b.box([tx, y_, tz], [w_, 4.0, w_], iron, collide=False)
        b.box([tx, y_ + 2.6, tz], [w_ - 3.0, 1.2, w_ - 3.0], "#ffd884", material="neon", collide=False)
    b.box([tx, 172.0, tz], [5.4, 78.0, 5.4], iron, collide=False)
    b.box([tx, 212.0, tz], [8.0, 4.0, 8.0], "#fff4c8", material="neon", collide=False)


# ==================================================================== rigs
def _rigs(b: ArenaArea, rng: random.Random) -> None:
    """Everything that moves (static/js/worlds/whodunit/palais.js, and the
    world's own kinds)."""
    half = RAD / 2.0
    drums = [(sx * (half - 0.9), G, CZ + sz * (AP - 1.6)) for sx in (-1.0, 1.0) for sz in (-1.0, 1.0)]
    rig(b, "palais_hall", 0.0, G, CZ, pts=drums, h=GLASS_TOP - G, top=TOP - G, r=AP)
    rig(b, "palais_ball", 0.0, G, CZ, n=7, r=13.5)
    rig(b, "palais_light", 0.0, 0.0, 0.0, zones=[
        _wrect(b, (-24.0, 24.0, -36.0, 8.0), G, TOP + 20.0) + ["scene"],
        _wrect(b, (HW, HE, ZN, ZS), G, TOP) + ["#c8b0ff"],
        _wrect(b, (HW, HE, Z0, ZN), G, TOP) + ["#d0f0ff"],
        _wrect(b, (X0, XW, Z0, -2.0), G, C1) + ["#d8d0ff"],
        _wrect(b, (X0, XW, Z0, -2.0), U, TOP) + ["#d8f4ff"],
        _wrect(b, (X0, XW, -2.0, Z1), G, TOP) + ["#ffe8c0"],
        _wrect(b, (-XV, XV, ZS, Z1), G, C1) + ["#fff4d0"],
        _wrect(b, (-XV, XV, ZS, Z1), U, TOP) + ["tiles"],
        _wrect(b, (XE, X1, Z0, -5.0), G, C2) + ["#d0a8ff"],
        _wrect(b, (XE, X1, -5.0, Z1), G, TOP + 6.0) + ["#e8ffd0"],
        _wrect(b, (MACH[0], MACH[1], MACH[2], MACH[3]), UNDER - 1.0, C0) + ["#ffdca8"],
        _wrect(b, (TUNNEL[0], TUNNEL[1], TUNNEL[2], TUNNEL[3]), UNDER - 1.0, 4.0) + ["#fff0d0"],
        _wrect(b, (GROTTO[0], GROTTO[1], 16.0, GROTTO[3]), UNDER - 1.0, C0) + ["water"],
        _wrect(b, (44.0, 62.0, -43.0, -25.0), TOP, TOP + 10.0) + ["#b088ff"]])
    # ---- lamps in waves: the foyer, the crystal stairs, the cafe, the salon
    rig(b, "palais_chandelier", 0.0, C1, 23.0, drop=1.5, r=7.4, rings=3, flat=1, seed=1)
    rig(b, "palais_paon", 0.0, G + 4.2, 23.0)
    rig(b, "palais_chandelier", 0.0, C2, -48.1, drop=9.0, r=5.6, rings=4, colour="#dff6ff", metal="#9ad0ec", seed=2)
    rig(b, "palais_chandelier", 28.0, C1, 21.0, drop=4.0, r=2.8, rings=2, seed=3)
    rig(b, "palais_chandelier", 54.7, C2, -22.0, drop=5.0, r=4.4, rings=3, seed=4, colour="#ffe0c0")
    rig(b, "palais_tiles", 0.0, U + 0.075, 22.7, w=2 * XV - P, d=IZ1 - ZS - H, nx=10, nz=6)
    # ---- the walls that dance, the garden of horns
    rig(b, "palais_cancan", -67.0, G + 8.0, 12.0 - 0.2, math.pi, seed=1)
    rig(b, "palais_cancan", -53.0, G + 8.0, -1.4 + 0.2, 0.0, seed=2)
    rig(b, "palais_phono", -54.6, G, 23.6, seed=1, q=PHONO)
    rig(b, "palais_laugher", -41.0, U + 2.8, 12.8, 0.0)
    # ---- the theatre
    rig(b, "palais_silk", 54.4, STAGE, -44.4, 0.0)
    rig(b, "palais_beam", 54.4, U + 4.3, -13.6, q=(54.4, STAGE + 5.0, IZ0 + 0.3), w=14.0, h=8.4)
    rig(b, "wd_npc", 40.0, G, -30.7, math.pi, act="play", thing="piano", seat=1.8, top=2.9, bench=0, seed=6, look="musician")
    rig(b, "palais_house", 54.4, G, -20.0, seats=[b.at(x, G + 0.45 * k + 1.5, z + 0.1) for k, z in enumerate((-29.6, -26.4, -23.2, -20.0))
                                                 for x in (44.4, 48.6, 50.4, 58.6, 62.6, 64.4)])
    # ---- the winter garden
    rig(b, "palais_swan", 58.9, G + 1.2, 26.4, 0.0)
    rig(b, "palais_parrots", 56.0, G + 14.0, 16.0, r=12.0, n=4)
    rig(b, "palais_butterflies", 54.0, G + 3.0, 14.0, n=10, pts=[(50.0, G + 3.2, 6.4), (57.0, G + 3.2, 6.4), (48.6, G + 3.2, 22.0), (49.0, G + 3.2, 31.8), (69.0, G + 3.2, 27.0)])
    rig(b, "wd_npc", 63.4, G, 7.6, 2.4, act="water", look="gardener", seed=3)
    # ---- the crystal, the glass
    rig(b, "palais_glint", -54.7, U, -26.4, pts=[(-40.0, U + 5.0, -47.4), (-54.6, U + 4.6, -47.4), (-69.0, U + 4.8, -47.4), (-39.6, U + 5.0, -5.4),
                                               (-39.8, U + 4.6, -27.0), (-69.0, U + 4.8, -33.0)])
    rig(b, "palais_owl", -39.6, U + 2.1 + 2.8, -5.4)
    rig(b, "palais_fans", 44.0, U + 7.4, -33.3, math.pi, pts=[(68.8, U + 6.4, -33.24), (71.4, U + 6.4, -33.24), (70.1, U + 8.7, -33.24)])
    # ---- underneath
    for sx in (-1.0, 1.0):
        rig(b, "palais_dynamo", sx * 16.0, UNDER + 6.6, -14.0, side=sx, seed=2 + sx)
    rig(b, "palais_engine", 33.0, UNDER, -6.0)
    rig(b, "palais_hoist", 6.2, C0 - 1.9, -36.0, q=(6.2, C0 - 1.9, 9.0), drop=2.6)
    rig(b, "palais_gauges", 0.0, UNDER + 9.4, MIN[2] + 1.24, n=10, step=2.4)
    rig(b, "wd_npc", 33.8, UNDER, 9.6, math.pi / 2.0, act="stoke", look="worker", seed=1)
    rig(b, "wd_walker", 0.0, UNDER, 0.0, path=[(-6.0, UNDER, 4.0), (-6.0, UNDER, -34.0)], speed=3.6, look="engineer", carry="lamp", seed=4)
    rig(b, "palais_fairy", 0.0, GR + 1.9, 37.0, 0.0)
    rig(b, "palais_verte", 21.6, GR + 5.6, 32.0)
    rig(b, "palais_koi", 0.0, GR, 42.0, pts=[(-14.5, GR + 0.5, 42.0), (14.5, GR + 0.5, 42.0)])
    rig(b, "wd_smoke", 0.0, GR + 0.4, 44.0, n=8, rise=2.6, spread=7.0, size=4.5, colour="#c8d8ff", a=0.13, rate=0.07, wind=[0.0, 0.4], seed=3)
    # ---- the water
    rig(b, "palais_falls", 0.0, G + 1.1, 52.6, w=18.6, h=G + 0.9, sheet=1)
    for sx in (-1.0, 1.0):
        for k in range(4):
            y, z = 8.6 - k * 2.1, 52.0 + k * 2.4
            lo, hi = sorted((sx * 10.0, sx * (24.0 + k * 1.2)))
            rig(b, "palais_falls", (lo + hi) / 2.0, y + 0.2, z + 2.42, w=hi - lo - 0.8, h=2.3 if k < 3 else 1.4, seed=k)
        rig(b, "palais_jets", sx * 17.6, Q + 1.0, 66.0, n=3, step=6.6, h=7.0, seed=sx)
    rig(b, "palais_jets", 91.0, G + 4.6, -10.0, n=1, h=9.0, ring=9.0, seed=5)
    # ---- the front: the Fairy's star and her fan of light
    rig(b, "palais_crest", 0.0, TOP + 20.4, Z1 - 1.7)
    rig(b, "palais_torch", 0.0, G + 5.2, 42.6, pts=[(-13.6, G + 5.0, 42.6), (13.6, G + 5.0, 42.6)])
    # ---- the quay
    rig(b, "palais_pavement", 0.0, Q, 82.0, x0=-94.0, x1=94.0)
    rig(b, "palais_boats", 0.0, -4.5, 140.0, span=230.0)
    rig(b, "palais_wheel", 236.0, 4.0, 40.0, -math.pi / 2.0 - 0.35, r=62.0)
    rig(b, "palais_balloon", -54.0, TOP + 1.2, -30.0)
    rig(b, "palais_sky", 0.0, 0.0, 190.0, tower=b.at(-150.0, 214.0, 380.0), moon=b.at(150.0, 190.0, 560.0), inside=[
        _wrect(b, (X0, X1, Z0, Z1), -20.0, TOP - 0.5), _wrect(b, (-28.0, 28.0, 16.0, 53.0), -20.0, G - 0.4),
        _wrect(b, (80.0, 104.0, -80.0, -56.0), -20.0, G + 13.0), _wrect(b, (44.0, 62.0, -43.0, -25.0), 0.0, TOP + 10.0),
        _wrect(b, (TUNNEL[0], X0, TUNNEL[2], METRO_OPEN), -20.0, G - 0.4)])
    rig(b, "wd_npc", -62.0, 0.1, 57.4, 0.0, act="stir", look="cook", top=4.6, seed=5)
    rig(b, "wd_npc", 72.0, 0.1, 57.6, 0.0, act="stand", look="lady", seed=6)
    rig(b, "wd_npc", -40.0, 0.12, 73.0, math.pi, act="photo", look="gent", seed=8)
    rig(b, "wd_walker", 0.0, 0.0, 56.0, path=[(-54.0, 0.1, 56.4), (-92.0, 0.1, 56.4)], speed=4.2, look="copper", carry="stick", seed=2)
    rig(b, "wd_walker", 48.0, 0.0, 72.6, path=[(10.0, 0.12, 72.8), (80.0, 0.12, 72.8)], speed=3.6, look="lady", seed=7)
    rig(b, "palais_sellers", 46.0, 0.12, 71.8, seed=3)
    # ---- the street, the court, the garden
    rig(b, "palais_flags", -76.4, G + 13.0, -58.0, pts=[(-76.4, G + 13.0, -58.0), (-92.0, G + 14.0, -58.0), (-76.4, G + 13.0, -26.0), (-92.0, G + 13.0, -28.0)])
    rig(b, "wd_walker", -83.0, G, -40.0, path=[(-85.0, G, -78.0), (-85.0, G, -4.0)], speed=4.0, look="gent", seed=9)
    rig(b, "wd_npc", -89.4, G + 0.0, -14.0, math.pi / 2.0, act="wave", look="porter", seed=11)
    rig(b, "palais_fruit", -92.0, G + 13.4, -16.0)
    rig(b, "wd_smoke", -90.4, MID + 15.6, 30.5, n=5, rise=6.0, spread=0.8, size=1.3, colour="#f4f8ff", a=0.34, rate=0.2, wind=[0.5, 0.1], seed=5)
    rig(b, "palais_blower", 88.0, G + 0.5, -69.4, 0.0, seed=1)
    rig(b, "palais_blower", 95.6, G + 0.5, -71.4, 0.2, seed=2)
    rig(b, "palais_peacock", 92.0, G, 9.0, path=[(84.0, G, 8.6), (98.0, G, 10.0), (97.0, G, 15.6), (86.0, G, 15.0)])
    rig(b, "wd_npc", -20.6, G, -73.2, 0.6, act="sweep", look="stagehand", seed=12)
    rig(b, "wd_walker", 28.0, G, 18.0, path=[(22.6, G, 22.6), (34.0, G, 22.6)], speed=3.0, look="waiter", carry="tray", seed=14)
    # ---- the director's board: every wall of the maze
    across, down = _maze_plan()
    lines = [[round(v, 2) for v in (XL[i + 1] + b.ox, ZL[j] + b.oz, XL[i + 1] + b.ox, ZL[j + 1] + b.oz)] + [k == "c"]
             for (i, j), k in sorted(across.items()) if k]
    lines += [[round(v, 2) for v in (XL[i] + b.ox, ZL[j + 1] + b.oz, XL[i + 1] + b.ox, ZL[j + 1] + b.oz)] + [k == "c"]
              for (i, j), k in sorted(down.items()) if k]
    ways = ((MX0, MZ0, XL[1], MZ0), (XL[2], MZ0, MX1, MZ0), (MX0, MZ1, XL[1], MZ1), (XL[2], MZ1, MX1, MZ1), (MX0, MZ0, MX0, MZ1),
            (MX1, MZ0, MX1, ZL[2]), (MX1, ZL[3], MX1, ZL[5]), (MX1, ZL[6], MX1, MZ1))
    lines += [[round(x0 + b.ox, 2), round(z0 + b.oz, 2), round(x1 + b.ox, 2), round(z1 + b.oz, 2), False] for x0, z0, x1, z1 in ways]
    rig(b, "palais_plan", XV + P / 2.0 + 0.16, U + 6.2, 16.4, math.pi / 2.0, w=6.3, h=4.7, floor=G, lines=lines,
        area=_wrect(b, (MX0, MX1, MZ0, MZ1))[:4])
    # ---- somebody asleep on the job behind the glass, and a visitor in the
    # maze's mirrors who is not in the maze
    rig(b, "wd_npc", -24.0, G, -22.0, 1.0, act="sit", seat=1.9, look="stagehand", seed=15)
    rig(b, "palais_visitor", -54.7, G, -24.0, path=[(XL[1] - 3.6, G, ZL[6] + 4.0), (XL[4] + 3.4, G, ZL[6] + 4.0), (XL[4] + 3.4, G, ZL[1] - 3.0), (XL[1] - 3.6, G, ZL[1] - 3.0),
                                                    (XL[1] - 3.6, G, ZL[6] + 4.0)])
    pigeons = [(-90.0, 58.0), (30.0, 57.0)]
    for x, z in pigeons:
        rig(b, "wd_birds", x, 40.0, z, n=6, r=26.0, colour="#c8c8d8", seed=int(abs(x)))


def _views(b: ArenaArea) -> None:
    """From where each moving thing can be seen at all (the script draws it
    from nowhere else): by the room it is in, or, out of doors, by the rooms
    that look out on nothing."""
    roof = (-110.0, 110.0, -106.0, 106.0, TOP - 1.0, 400.0)
    rooms = (                              # (the room, [where it is seen from])
        ((-26.0, 26.0, -37.0, 9.0, G - 1.0, TOP + 30.0), [(-37.0, 37.0, -53.0, 54.0, G - 1.0, TOP), roof]),
        ((-36.0, -20.0, -37.0, -10.0, G - 1.0, C1), [(-37.0, -10.0, -38.0, -9.0, G - 1.0, C1)]),
        ((-20.0, 20.0, 10.0, 35.0, G - 1.0, C1 + 0.1), [(-37.0, 37.0, -38.0, 56.0, G - 1.0, C1)]),
        ((-20.0, 20.0, 10.0, 35.0, U - 1.0, C2 + 0.1), [(-37.0, 37.0, 8.0, 36.0, U - 1.0, C2)]),
        ((-36.0, 36.0, -51.0, -38.0, G - 1.0, TOP), [(-42.0, 42.0, -84.0, 10.0, G - 1.0, TOP)]),
        ((20.0, 36.0, 10.0, 35.0, G - 1.0, C1 + 0.1), [(10.0, 74.0, 8.0, 56.0, G - 1.0, C1)]),
        ((20.0, 36.0, 10.0, 35.0, U - 1.0, C2), [(14.0, 46.0, 8.0, 36.0, U - 1.0, C2)]),
        ((36.0, 73.0, -51.0, -5.0, G - 1.0, TOP), [(20.0, 92.0, -72.0, 0.0, G - 1.0, TOP)]),
        ((36.0, 73.0, -5.0, 35.0, G - 1.0, TOP + 8.0), [(10.0, 110.0, -8.0, 92.0, -3.0, TOP), roof]),
        ((-73.0, -36.0, -2.0, 12.2, G - 1.0, C1), [(-106.0, -20.0, -53.0, 30.0, G - 1.0, C1)]),
        ((-73.0, -36.0, 12.2, 35.0, G - 1.0, C1), [(-106.0, -10.0, 0.0, 70.0, 0.0, C1)]),
        ((-73.0, -36.0, -2.0, 35.0, U - 1.0, TOP), [(-76.0, -18.0, -12.0, 36.0, U - 1.0, TOP)]),
        ((-73.0, -36.0, -51.0, -2.0, U - 1.0, TOP), [(-76.0, -18.0, -52.0, 6.0, U - 1.0, TOP)]),
        ((MACH[0], MACH[1], MACH[2], MACH[3], UNDER - 1.0, G), [(-92.0, 45.0, -47.0, 40.0, UNDER - 1.0, G + 0.6), (20.0, 40.0, -39.0, -30.0, 0.0, G + 7.0)]),
        ((GROTTO[0], GROTTO[1], 27.0, 51.0, UNDER - 1.0, G), [(-30.0, 30.0, 10.0, 104.0, UNDER - 1.0, G + 4.0)]),
        # out of doors: the cascade, the east garden, the court, the street
        ((-32.0, 32.0, 36.0, 72.0, -1.0, TOP - 1.0), [(-110.0, 110.0, 34.0, 106.0, -4.0, TOP), (-30.0, 30.0, 26.0, 56.0, -3.0, G), (-37.0, 73.0, 9.0, 36.0, G, TOP), roof]),
        ((74.0, 106.0, -52.0, 30.0, 0.0, TOP), [(36.0, 110.0, -106.0, 90.0, -3.0, TOP), roof]),
        ((-74.0, 106.0, -84.0, -52.0, 0.0, TOP), [(-110.0, 110.0, -106.0, -36.0, G - 1.0, TOP), roof]),
        ((-106.0, -74.0, -84.0, 40.0, 0.0, TOP), [(-110.0, -36.0, -106.0, 90.0, -3.0, TOP), roof]))
    dark = [(-73.0, 36.0, -51.0, 9.4, UNDER - 1.0, TOP - 0.5), (36.0, 73.0, -51.0, -4.7, UNDER - 1.0, TOP - 0.5),
            (-44.0, 44.0, -46.0, 27.0, UNDER - 1.0, G - 0.2), (TUNNEL[0], X0, TUNNEL[2], 12.0, UNDER - 1.0, G)]
    for r in b.extra["rigs"]:
        kind, p = r["kind"], r["p"]
        if kind in ("palais_glass", "palais_light", "palais_ball", "palais_visitor", "palais_sky"):
            continue
        x, y, z = p[0] - b.ox, p[1], p[2] - b.oz
        if kind in ("palais_boats", "palais_wheel", "palais_pavement", "palais_crest"):
            r["hide"] = [_wrect(b, q[:4], q[4], q[5]) for q in dark]
            continue
        if kind == "palais_balloon":
            continue
        for where, seen in rooms:
            if where[0] <= x <= where[1] and where[2] <= z <= where[3] and where[4] <= y <= where[5]:
                r["see"] = [_wrect(b, q[:4], q[4], q[5]) for q in seen]
                break
        else:
            r["hide"] = [_wrect(b, q[:4], q[4], q[5]) for q in dark]
        if kind.startswith("wd_"):
            r["of"], r["kind"] = kind, "palais_in"


def _glass_rooms(b: ArenaArea, g: Glasses) -> None:
    """The rigs for each room's glass (Glasses.room), once it is all hung."""
    roof = TOP + 34.0
    g.room("hall", [(-35.0, 35.0, -52.0, 36.0, G, TOP + 24.0)], [(-26.5, 26.5, -40.0, 12.0, G - 1.3, roof), (-10.0, 10.0, -52.0, 30.0, G - 1.3, C1 + 1.0)],
           dark="#1c1436")
    g.room("corridors", [(-50.0, 50.0, -18.1, -9.9, G, C2)], [(-46.0, 46.0, -22.0, -6.0, G - 1.3, TOP)], dark="#1c1436")
    g.room("crystal", [(HW, HE, Z0 - 8.0, ZN + 1.0, G, C2)], [(HW - 2.0, HE + 2.0, Z0 - 1.0, ZN + 1.0, G - 1.3, TOP)], dark="#8ab8d0")
    g.room("foyer", [(-34.0, 34.0, ZS, 53.0, G, C1)], [(-XV - 1.0, XV + 1.0, ZS - 1.0, 53.0, G - 1.3, U + 0.5)], dark="#2a2850")
    g.room("stair", [(HW - 8.0, -XV + 6.0, ZS, Z1, G, C2)], [(HW - 1.0, -XV + 1.0, ZS - 1.0, Z1, G - 1.3, TOP)], dark="#143a3a")
    g.room("boudoir", [(HW - 6.0, -XV + 6.0, ZS, Z1, U, C2)], [(HW - 1.0, -XV + 1.0, ZS - 1.0, Z1 + 1.0, G + 6.0, TOP)], dark="#3a1a28")
    g.room("cafe", [(XV - 6.0, HE + 8.0, ZS, Z1, G, C1)], [(XV - 1.0, HE + 1.0, ZS - 1.0, Z1 + 1.0, G - 1.3, U)], dark="#3a1a14")
    g.room("office", [(XV - 6.0, HE + 8.0, ZS, Z1, U, C2)], [(XV - 1.0, HE + 1.0, ZS - 1.0, Z1 + 1.0, U - 1.3, TOP)], dark="#141f1a")
    g.room("rose", [(-XV - 2.0, XV + 2.0, ZS, Z1, U, C2)], [(-XV - 1.0, XV + 1.0, ZS - 1.0, Z1 + 1.0, U - 1.3, TOP)], dark="#140c30")
    outside = [(-110.0, 110.0, 35.0, 106.0, -9.0, 90.0), (-330.0, 330.0, 106.0, 560.0, -12.0, 260.0)]
    g.room("lens", [(-XV, XV, ZS, Z1, U, C2)], outside, sky=1, thru=1)
    g.room("salon", [(IX0, -XV, 6.0, Z1, G, C1)], [(IX0 - 2.0, WW + 2.0, 11.0, Z1 + 1.0, G - 1.3, U)], dark="#30101a")
    g.room("lies", [(IX0, -28.0, -8.0, Z1, U, C2)], [(IX0 - 2.0, WW + 2.0, -3.0, Z1 + 1.0, U - 1.3, TOP)], dark="#24361a")
    g.room("loges", [(HE - 4.0, IX1, IZ0, -30.0, U, C2)], [(WE - 1.0, IX1 + 2.0, Z0 - 1.0, -31.0, U - 1.3, TOP)], dark="#3a1c28")
    # the quay is still wet from the last shower, and then there is the river
    g.hang("quay", 0.0, 0.17, 72.0, "up", 2 * HALF[0] - 4.0, 38.0, "wet")
    g.hang("quay", 0.0, -4.44, 171.0, "up", 520.0, 158.0, "river")
    g.room("quay", [(-124.0, 124.0, 34.0, 122.0, -6.0, 120.0)], outside + [(-80.0, 80.0, -60.0, 36.0, TOP - 3.0, roof)], sky=1, open=1)


# ==================================================================== meta
def _meta(b: ArenaArea) -> None:
    starts = [(-14.2, 14.2), (-6.0, 14.2), (6.0, 14.2), (14.2, 14.2), (-15.8, 19.4), (-6.8, 18.6), (6.8, 18.6), (15.8, 19.4), (-16.2, 31.6),
              (-6.2, 31.8), (6.2, 31.8), (14.4, 32.0), (0.0, 29.4), (0.0, 33.0), (-9.0, -10.0), (9.0, -10.0), (-9.0, -18.0), (9.0, -18.0)]
    for x, z in starts:
        b.team_spawn("start", x, G, z, yaw=math.pi if z > 0 else 0.0)
    # ---- the ground floor
    room(b, "the peacock foyer", 0.0, G, 14.6, [(-17.0, 24.0), (17.0, 33.0)], snap=True)
    room(b, "the Hexagon", 5.0, G, -14.0, [(-12.0, -22.0), (12.0, -6.0), (0.0, -31.0)], snap=True)
    room(b, "the west corridor", -29.0, G, -14.0, [], snap=True)
    room(b, "the east corridor", 29.0, G, -14.0, [], snap=True)
    room(b, "the lane behind the north-west glass", -27.0, G, -26.0, [(-32.0, -34.0)], snap=True)
    room(b, "the lane behind the north-east glass", 27.6, G, -25.6, [(33.0, -21.0)], snap=True)
    room(b, "the lane behind the south-west glass", -27.0, G, -2.0, [(-32.0, 6.0)], snap=True)
    room(b, "the lane behind the south-east glass", 27.0, G, -2.0, [(32.0, 6.0)], snap=True)
    room(b, "the crystal stairs", 0.0, G, -42.0, [(-31.0, -48.0), (31.0, -44.0)], snap=True)
    mid = lambda i, j: ((XL[i] + XL[i + 1]) / 2.0, (ZL[j] + ZL[j + 1]) / 2.0)                  # noqa: E731
    room(b, "the heart of the maze", *_xyz(mid(2, 3)), [], snap=True)
    room(b, "the mirror maze", *_xyz(mid(3, 5)), [mid(0, 5), mid(4, 3)], snap=True)
    room(b, "the far end of the maze", *_xyz(mid(1, 0)), [mid(4, 0), mid(0, 2)], snap=True)
    room(b, "the poster gallery", -56.0, G, 2.6, [(-70.0, 5.0), (-40.0, 9.4)], snap=True)
    room(b, "the phonograph salon", -46.0, G, 20.0, [(-68.0, 20.0), (-60.0, 30.0)], snap=True)
    room(b, "the peacock stair", -31.6, G, 20.0, [(-32.0, 31.0)], snap=True)
    room(b, "the Cafe des Glaces", 28.0, G, 18.4, [(22.6, 28.0)], snap=True)
    room(b, "the theatre", 54.4, G, -12.0, [(38.6, -26.0), (70.0, -22.0)], snap=True)
    room(b, "the boards", 48.6, STAGE, -41.0, [(62.0, -47.0)], snap=True)
    b.mark("clue", *_snap(b, 69.4, G, -47.0))
    room(b, "the winter garden", 61.0, G, 9.6, [(41.0, 1.0), (70.0, 12.0), (41.0, 26.0)], snap=True)
    # ---- upstairs
    room(b, "the Rose Room", 0.0, U, 14.4, [(-14.0, 22.0), (13.0, 31.0)], snap=True)
    room(b, "the director's office", 26.0, U, 21.4, [(33.0, 20.0)], snap=True)
    room(b, "the boudoir", -31.0, U, 22.0, [(-26.0, 30.0)], snap=True)
    room(b, "the west balcony", -28.0, U, -14.0, [], snap=True)
    room(b, "the east balcony", 28.0, U, -14.0, [], snap=True)
    room(b, "the crystal landing", 0.0, U, -42.0, [(-31.0, -44.0), (31.0, -44.0)], snap=True)
    for sx, sz, name in ((-1.0, -1.0, "north-west"), (1.0, -1.0, "north-east"), (-1.0, 1.0, "south-west"), (1.0, 1.0, "south-east")):
        x, z = sx * 28.6, CZ + sz * 11.6
        room(b, "the %s spy-hole" % name, x, U, z, [(sx * 31.4, CZ + sz * 20.0)] if sx * sz > 0 else [], snap=True)
    room(b, "the glass floor", -48.0, U, -20.0, [(-60.0, -38.0), (-70.0, -45.0), (-42.0, -10.0)], snap=True)
    room(b, "the gallery of fat and thin", -46.0, U, 8.0, [(-66.0, 14.0), (-60.0, 28.0), (-42.0, 24.0)], snap=True)
    room(b, "the dressing rooms", 55.0, U, -40.6, [(40.0, -40.0), (69.0, -43.0)], snap=True)
    room(b, "the projection box", 48.0, U, -11.0, [(69.0, -10.4)], snap=True)
    room(b, "the iron gallery", 39.6, U, 3.6, [(39.6, 29.0), (62.0, -1.4)], snap=True)
    # ---- the roof
    room(b, "the balloon deck", -48.0, TOP + 0.8, -24.0, [(-62.0, -22.0)], snap=True)
    room(b, "the walk round the dome", 0.0, TOP, 15.4, [(-28.0, 14.0), (22.0, -46.0)], snap=True)
    room(b, "the Camera Obscura", 47.6, TOP, -34.0, [(58.6, -34.0)], snap=True)
    b.mark("clue", *_snap(b, 68.0, TOP, -26.0))
    # ---- underneath
    room(b, "the Machine Hall", 0.0, UNDER, -10.0, [(-24.0, 4.0), (24.0, -30.0)], snap=True)
    room(b, "the switchboard", 0.0, UNDER + 1.6, -40.4, [], snap=True)
    room(b, "the steam engine", 26.4, UNDER, -4.0, [(38.0, -28.0)], snap=True)
    room(b, "the accumulators", -37.4, UNDER, -26.0, [(-37.4, 10.0)], snap=True)
    room(b, "the grotto", 0.0, GR, 30.6, [(-22.0, 32.0), (0.0, 46.0), (18.0, 32.6)], snap=True)
    room(b, "the tiled passage", -66.0, UNDER, 5.0, [(-54.0, 5.0)], snap=True)
    # ---- out of doors
    room(b, "the parvis", -22.0, G, 42.0, [(36.0, 41.0), (-42.0, 44.0)], snap=True)
    room(b, "the quay", 0.0, 0.12, 73.2, [(-46.0, 70.0), (47.0, 70.0)], snap=True)
    room(b, "the moving pavement", -40.0, 1.0, 79.0, [(40.0, 79.0)], snap=True)
    room(b, "the west quay", -84.0, 0.1, 66.0, [(-98.0, 58.0)], snap=True)
    room(b, "the east quay", 80.0, 0.1, 64.0, [(98.0, 68.0)], snap=True)
    room(b, "the Rue des Nations", -83.0, G, -50.0, [(-80.0, -74.0), (-82.0, -20.0)], snap=True)
    room(b, "the lower street", -79.0, MID, 31.0, [(-96.0, 34.0)], snap=True)
    room(b, "the court of scenery", 8.0, G, -64.0, [(-40.0, -72.0), (44.0, -72.0)], snap=True)
    room(b, "the glassblowers' shed", 87.0, G + 0.5, -60.0, [(100.0, -62.0)], snap=True)
    room(b, "the luminous fountain", 91.0, G, 7.0, [(80.0, -40.0), (97.0, -22.0)], snap=True)
    room(b, "the lower garden", 80.0, MID, 37.0, [(98.0, 36.0)], snap=True)
    # ---- every staircase, for the bots
    for sx in (-1.0, 1.0):
        stair(b, (sx * 5.2, G, -48.9), (sx * 28.4, U, -48.1))
        stair(b, (sx * 38.5, Q + 0.1, 70.4), (sx * 38.5, G, 49.6))
    stair(b, (41.0, UNDER, -34.65), (19.2, G, -34.65))
    stair(b, (-23.75, G, 32.2), (-23.75, U, 13.0))
    stair(b, (-23.75, GR, 29.6), (-23.75, G, 14.2))
    stair(b, (63.2, G, 13.0), (40.4, U, 13.0))
    stair(b, (-69.9, U, -5.8), (-69.9, TOP, -26.4))
    stair(b, (47.8, U, -47.9), (68.6, TOP, -47.9))
    stair(b, (-87.75, UNDER, 7.6), (-87.75, MID, 26.2))
    stair(b, (0.0, UNDER, 14.6), (0.0, GR, 28.6))
    stair(b, (-78.5, MID, 24.2), (-78.5, G, 11.8))
    stair(b, (-86.0, Q + 0.1, 48.4), (-86.0, MID, 35.8))
    stair(b, (85.0, MID, 30.2), (85.0, G, 17.8))
    stair(b, (85.0, Q + 0.1, 56.4), (85.0, MID, 43.8))
    b.camera(-34.0, 12.0, 101.0, 4.0, 24.0, 30.0)
    b.camera(13.0, G + 10.0, 1.0, -7.0, G + 6.0, -24.0)
    b.camera(-41.0, U + 9.0, -6.0, -58.0, U - 2.0, -32.0)
    b.extra.update({"accent": "#ffd86a", "twist": "phantoms", "round_seconds": 190.0,
                    "decks": [_wrect(b, d)[:4] + list(d[4:]) for d in DECKS]})


def _xyz(p: Tuple[float, float]) -> Tuple[float, float, float]:
    return p[0], G, p[1]


def build(b: ArenaArea) -> None:
    rng = random.Random(1900)
    b.margin = 16.0
    _hill(b)
    s = Surfaces(b)
    walls = _walls()
    g = Glasses(b, walls)
    walls.build(b)
    _floors(b)
    _stairs(b)
    _hexagon(b, g)
    _lanes(b, g, walls)
    _crystal(b, g, walls)
    _foyer(b, g, walls)
    _side_rooms(b, g, walls)
    _rose_room(b, g, walls)
    _maze(b, g, walls)
    _posters(b, g, walls)
    _salon(b, g, walls)
    _glass_room(b, g, walls)
    _fat_and_thin(b, g, walls)
    _theatre(b, g, walls)
    _winter_garden(b, g, walls)
    _loges(b, g, walls)
    _dress(b, g, walls)
    _things(b)
    _machines(b, g)
    _grotto(b, g)
    _tunnel(b)
    _roof(b, g)
    _front(b, g)
    _quay(b, g, s, rng)
    _nations(b, rng)
    _court(b, rng)
    _garden(b, rng)
    _city(b, rng)
    skirt(b, HALF[0] + b.margin, HALF[1] + b.margin, "#3a3a4c", reach=260.0)
    _glass_rooms(b, g)
    _rigs(b, rng)
    _views(b)
    _meta(b)
