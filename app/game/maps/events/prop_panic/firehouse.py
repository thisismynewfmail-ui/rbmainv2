"""Fire Station No. 9 -- an old brick firehouse half-way up a steep city hill
above the bay, on a bright windy afternoon: painted houses climbing the hill
in terraces, a cable car clanking up it, the bay and its red bridge below.

Layout (north is -z: uphill; the bay is to the south)::

    z -150  ===== the hilltop houses ===== the white tower on the next hill =====
            the upper yard (14 up): the drill tower, the drill house (the
            seekers' pen), the basketball court, the vegetable garden, the
            memorial
    z  -60  ---- a wall of six, stairs up it ----
            the plateau (8 up): FIRE STATION No. 9 -- the apparatus bay
            (three engines; the middle one answers the calls), the watch
            room, the kitchen and mess, the museum, the gear room, the hose
            tower; upstairs the bunk room with its two poles, the rec room,
            the captain's office, the locker room, the gym, the store; the
            roof deck.  The corner deli across the side street.
    z   20  the apron
    z   40  the hill: terraces two apart (6, 4, 2), painted houses either side
    z   85  the waterfront (0): the turning circle, the cable car's
            turntable, palms, the pier sheds along the water
    z  150  ===== the bay, the red bridge, the island =====

The twist is the call out (the rules' ``engine``): the middle engine leaves
its bay and drives the route in ``extra["engine_route"]`` -- out across the
apron, down the hill, round the turning circle and back up -- knocking
flying any hider in its lane.  The engine parked in its bay is the
switchable solid ``engine`` (``extra["engine_group"]``), gone while it is
out.
"""
from __future__ import annotations

import math
import random
from typing import List, Sequence, Tuple

from ..kit import (ArenaArea, Surfaces, carve, flight, ground, letters, plate, rect, sign_decal,
                   slab, wall_sign)
from ...lastlight.kit import car, van
from . import catalogue as cat
from . import furniture as fx
from .catalogue import B, C, K, R, S, place, stamp
from .grounds import Spots, rail, rig, skirt_ring, stepped_roof, wall_with
from .rooms import (DECAL_TILE, PAINT, covering, door_holes, paint, pen_door, tiled)

HALF = (160.0, 150.0)
SKY = {"top": "#3a78d0", "horizon": "#d8e8f4", "sun": [0.45, 0.8, 0.35], "clouds": 0.45,
       "tint": "#fff2d8"}
AMBIENT = "#a8b2c4"
GROUND = "#8a8a84"
FOG = 760.0

# ---------------------------------------------------------------- palette
BRICK = "#a8402e"
BRICK_DARK = "#7e2e22"
STONE = "#d8d0c0"
CONCRETE = "#b8b4ac"
ASPHALT = "#4a4a50"
FIRE_RED = "#c8241e"
CHROME = "#d8dce2"
BRASS = "#d0a048"
OAK = "#8a5a34"
OAK_DARK = "#5a3a22"
IRON = "#2a2a2e"
NAVY = "#24304a"
TURNOUT = "#c8a050"
LADIES = [("#e88a9a", "#f4f0e8"), ("#6ab0c8", "#f4ecd8"), ("#f2c85a", "#2a4a6a"), ("#9ac86a", "#f4f0e8"),
          ("#c88ad8", "#f4e8a0"), ("#f4a85a", "#3a5a8a"), ("#7ac8b8", "#e85a6a"), ("#e8e0d0", "#2a6a5a")]

# ---------------------------------------------------------------- the hill
WATERFRONT = 0.2            # z 85..150
STEPS = [(2.0, 70.0, 85.0), (4.0, 55.0, 70.0), (6.0, 40.0, 55.0)]   # (y, z0, z1)
PLATEAU = 8.0               # z -60..40
UPPER = 14.0                # z -150..-60
UPPER_EDGE = -60.0
PIERS = 140.0               # the pier sheds stand along z 140..150 and over the margin

# ---------------------------------------------------------------- the station
T, P = 1.4, 0.6
X0, X1, Z0, Z1 = -60.0, 60.0, -40.0, 20.0
IX0, IX1, IZ0, IZ1 = X0 + T, X1 - T, Z0 + T, Z1 - T
F1, C1 = PLATEAU + 0.6, PLATEAU + 16.6
F2, C2 = C1 + 1.0, C1 + 13.0
ROOF = C2 + 1.0
XB = 36.0                   # the bay's side walls are at +-XB
ZW = -2.0                   # the side rooms' cross wall
ZR = -6.0                   # upstairs: the bunk room behind, the rec room in front
BAY_DOORS = [(-32.0, -16.0), (-8.0, 8.0), (16.0, 32.0)]
DOOR_TOP = F1 + 13.0
ENGINE_HOME = (0.0, -9.0)   # the middle engine's place in the bay (it faces +z)
POLES = [(-16.0, -12.0), (16.0, -12.0)]
ROOF_STAIR = (-58.0, -52.0, 14.0, -2.0)     # x0, x1, z bottom, z top (the store, to the roof)
TOWER = rect(-60.0, -44.0, -56.0, Z0)
TOWER_TOP = 64.0
DELI = rect(74.0, 108.0, -30.0, 10.0)
CABLE_X = (116.0, 130.0)    # the cable car's street, up the east side
PEN = rect(96.0, 134.0, -136.0, -108.0)
PEN_DOOR = (108.0, 120.0)
DRILL = rect(-122.0, -100.0, -132.0, -110.0)
COURT = rect(30.0, 76.0, -136.0, -100.0)
CIRCLE = (0.0, 118.0)       # the turning circle at the bottom of the hill
TURNTABLE = (123.0, 122.0)


def band_y(z: float) -> float:
    """The height of the hill's surface at ``z`` (off the buildings)."""
    if z < UPPER_EDGE:
        return UPPER
    for y, z0, z1 in STEPS:
        if z0 <= z < z1:
            return y
    return PLATEAU if z < STEPS[-1][1] else WATERFRONT


# ================================================================ furniture
def bunk() -> List[cat.Part]:
    """A steel-framed bunk bed, made up, its head to -z."""
    grey = "#5a6070"
    parts = []
    for x in (-1.5, 1.5):
        for z in (-3.4, 3.4):
            parts.append(B(x, 0.0, z, 0.3, 6.4, 0.3, grey, m="metal"))
    for y in (1.0, 4.0):
        parts += [B(0.0, y, 0.0, 3.3, 0.3, 7.1, grey, m="metal"),
                  B(0.0, y + 0.3, 0.0, 3.0, 0.6, 6.7, "#e8e8e0"),
                  B(0.0, y + 0.9, 1.0, 3.0, 0.14, 4.6, "#3a5a8a"),
                  R(0.0, y + 0.9, -2.7, 2.2, 0.5, 1.0, "#f4f4f4")]
    return parts


def locker_row(n: int, colour: str = "#8a2a24") -> List[cat.Part]:
    """A row of tall lockers against the wall behind them (-z)."""
    parts = [B(0.0, 0.0, 0.0, n * 2.2, 8.0, 2.2, colour, m="metal")]
    for k in range(n):
        x = -n * 1.1 + 1.1 + k * 2.2
        parts.append(B(x, 0.3, 1.12, 2.0, 7.4, 0.04, "#a03a30", m="metal"))
        parts.append(B(x + 0.6, 4.0, 1.16, 0.12, 0.8, 0.06, CHROME, m="metal"))
        for v in range(3):
            parts.append(B(x, 6.6 + v * 0.3, 1.16, 1.2, 0.08, 0.04, "#5a1a14"))
    return parts


def pool_table() -> List[cat.Part]:
    return [B(-4.0, 0.0, -2.0, 0.6, 2.4, 0.6, OAK_DARK), B(4.0, 0.0, -2.0, 0.6, 2.4, 0.6, OAK_DARK),
            B(-4.0, 0.0, 2.0, 0.6, 2.4, 0.6, OAK_DARK), B(4.0, 0.0, 2.0, 0.6, 2.4, 0.6, OAK_DARK),
            B(0.0, 2.4, 0.0, 9.6, 0.6, 5.6, OAK_DARK), B(0.0, 3.0, 0.0, 8.6, 0.1, 4.6, "#2a7a3a"),
            B(0.0, 3.0, 2.55, 9.6, 0.4, 0.5, OAK), B(0.0, 3.0, -2.55, 9.6, 0.4, 0.5, OAK),
            B(4.55, 3.0, 0.0, 0.5, 0.4, 4.6, OAK), B(-4.55, 3.0, 0.0, 0.5, 0.4, 4.6, OAK)]


def mess_table(w: float) -> List[cat.Part]:
    """The long table in the mess, benches either side."""
    parts = [B(0.0, 2.7, 0.0, w, 0.3, 4.0, OAK)]
    for sx in (-1.0, 1.0):
        parts.append(B(sx * (w / 2.0 - 0.8), 0.0, 0.0, 0.5, 2.7, 3.0, OAK_DARK))
    for sz in (-3.2, 3.2):
        parts.append(B(0.0, 1.5, sz, w, 0.3, 1.4, OAK))
        for sx in (-1.0, 1.0):
            parts.append(B(sx * (w / 2.0 - 0.8), 0.0, sz, 0.4, 1.5, 1.0, OAK_DARK))
    return parts


def alarm_board(w: float) -> List[cat.Part]:
    """The watch desk's alarm board on the wall behind it, its lamps."""
    parts = [B(0.0, 3.6, -0.2, w, 4.6, 0.4, "#2a2a30", m="metal")]
    for r in range(3):
        for k in range(int(w // 1.2)):
            parts.append(B(-w / 2.0 + 0.6 + k * 1.2, 4.4 + r * 1.3, 0.02, 0.5, 0.5, 0.04,
                           ["#3aaa4a", "#e8c020", "#3aaa4a", "#c83a2a"][(r + k) % 4], m="neon"))
    parts += [B(0.0, 0.0, 1.6, w, 2.9, 2.0, OAK_DARK), B(0.0, 2.9, 1.6, w + 0.4, 0.2, 2.4, "#2a2a2a")]
    return parts


def ladder_truck() -> List[cat.Part]:
    """The ladder truck in the west bay: its cab to +z, the ladder along it."""
    red = FIRE_RED
    parts = [B(0.0, 0.6, 0.0, 7.4, 1.0, 26.0, "#2a2a2a"),
             B(0.0, 1.6, -3.0, 7.6, 3.8, 20.0, red, m="metal"),
             B(0.0, 1.6, 9.6, 7.4, 5.6, 6.6, red, m="metal"),
             B(0.0, 4.8, 12.95, 6.6, 2.0, 0.1, "#9ad0e8", m="glass"),
             B(0.0, 3.0, 12.95, 7.7, 0.5, 0.1, "#f4f4f4"),
             B(0.0, 1.0, 13.1, 7.6, 1.0, 0.4, CHROME, m="metal"),
             B(0.0, 5.4, -4.0, 3.2, 1.0, 22.0, CHROME, m="metal"),
             B(0.0, 6.4, -4.0, 2.6, 0.4, 21.0, "#a8acb2", m="metal"),
             C(0.0, 5.4, -13.0, 2.6, 1.0, 2.6, "#3a3a3a", m="metal"),
             B(-2.4, 7.2, 9.6, 2.2, 0.5, 0.8, "#ff2a2a", m="neon"),
             B(2.4, 7.2, 9.6, 2.2, 0.5, 0.8, "#ff2a2a", m="neon")]
    for z in (9.0, 2.0, -6.0, -10.0):
        for sx in (-1.0, 1.0):
            parts.append(C(sx * 3.4, 0.0, z, 1.0, 2.6, 2.6, "#1a1a1a"))
    return parts


def rescue_truck() -> List[cat.Part]:
    """The rescue squad's box truck in the east bay."""
    parts = [B(0.0, 0.6, 0.0, 7.0, 1.0, 20.0, "#2a2a2a"),
             B(0.0, 1.6, -2.4, 7.2, 7.0, 14.0, FIRE_RED, m="metal"),
             B(0.0, 1.6, 6.8, 7.0, 5.2, 5.6, FIRE_RED, m="metal"),
             B(0.0, 4.6, 9.65, 6.2, 1.8, 0.1, "#9ad0e8", m="glass"),
             B(0.0, 4.8, -2.4, 7.3, 0.6, 14.1, "#f4f4f4"),
             B(0.0, 8.6, 6.8, 4.0, 0.5, 0.8, "#ff2a2a", m="neon")]
    for k in range(3):
        parts.append(B(3.62, 2.2, -7.0 + k * 4.6, 0.04, 4.0, 4.0, CHROME, m="metal"))
        parts.append(B(-3.62, 2.2, -7.0 + k * 4.6, 0.04, 4.0, 4.0, CHROME, m="metal"))
    for z in (6.4, -6.0):
        for sx in (-1.0, 1.0):
            parts.append(C(sx * 3.2, 0.0, z, 1.0, 2.6, 2.6, "#1a1a1a"))
    return parts


def engine_parts() -> List[cat.Part]:
    """The middle engine, parked: the one that answers the calls (its cab to
    +z).  The same engine the plugin draws on the road."""
    red = FIRE_RED
    parts = [B(0.0, 0.6, 0.0, 6.4, 0.8, 16.0, "#2a2a2a"),
             B(0.0, 1.4, -2.0, 6.8, 4.0, 12.0, red, m="metal"),
             B(0.0, 1.4, 6.2, 6.8, 5.6, 4.4, red, m="metal"),
             B(0.0, 4.7, 8.42, 6.0, 2.2, 0.06, "#9ad0e8", m="glass"),
             B(0.0, 2.35, 8.42, 6.9, 0.5, 0.06, "#f4f4f4"),
             B(0.0, 1.1, 8.6, 6.8, 1.0, 0.4, CHROME, m="metal"),
             B(0.0, 5.4, -2.0, 3.8, 0.2, 13.4, "#3a3a3a"),
             B(-1.6, 5.6, -2.0, 0.24, 0.3, 13.0, CHROME, m="metal"),
             B(1.6, 5.6, -2.0, 0.24, 0.3, 13.0, CHROME, m="metal"),
             B(-1.6, 7.0, 6.6, 2.6, 0.5, 0.9, "#7a1a14"),
             B(1.6, 7.0, 6.6, 2.6, 0.5, 0.9, "#7a1a14")]
    for z in (5.6, -3.2, -5.8):
        for sx in (-1.0, 1.0):
            parts.append(C(sx * 3.0, 0.0, z, 1.0, 2.6, 2.6, "#1a1a1a"))
    return parts


def steam_pumper() -> List[cat.Part]:
    """The station's old horse-drawn steam pumper, polished brass and red."""
    parts = [B(0.0, 2.2, 0.0, 3.6, 0.8, 10.0, FIRE_RED),
             C(0.0, 3.0, -2.0, 2.8, 5.0, 2.8, BRASS, m="metal"),
             C(0.0, 8.0, -2.0, 1.4, 1.4, 1.4, BRASS, m="metal"),
             K(0.0, 9.4, -2.0, 2.0, 1.2, 2.0, "#2a2a2a"),
             B(0.0, 3.0, 3.0, 3.0, 2.4, 3.0, "#2a2a2a"),
             B(0.0, 5.4, 3.0, 3.2, 0.3, 3.2, FIRE_RED)]
    for z, d in ((-3.6, 4.6), (3.6, 3.4)):
        for sx in (-1.0, 1.0):
            parts.append(M_wheel(sx * 2.2, z, d))
    parts.append(B(0.0, 2.0, 7.0, 0.3, 0.3, 4.0, OAK))
    return parts


def M_wheel(x: float, z: float, d: float) -> cat.Part:
    """A spoked wheel, upright, its axle across (along x)."""
    return cat.M("disc", x, 0.0, z, d, d, 0.3, "#c8241e", turn=1)


def bbq() -> List[cat.Part]:
    return [C(0.0, 0.0, 0.0, 0.3, 2.6, 0.3, IRON, m="metal"),
            S(0.0, 2.0, 0.0, 2.4, 1.6, 2.4, "#1a1a1a", m="metal"),
            C(0.0, 2.8, 0.0, 2.4, 0.1, 2.4, "#4a4a4a", m="metal")]


def hoop() -> List[cat.Part]:
    """A basketball hoop on its pole, the board facing +z."""
    return [C(0.0, 0.0, -1.6, 0.6, 11.0, 0.6, "#3a3a3a", m="metal"),
            B(0.0, 9.2, -1.0, 6.0, 4.0, 0.3, "#f4f4f4"),
            B(0.0, 10.2, -0.82, 2.0, 1.4, 0.06, "#c8241e"),
            B(0.0, 9.6, 0.3, 0.3, 0.2, 2.2, "#e8742a", m="metal")]


def palm(b: ArenaArea, x: float, z: float, y: float, h: float = 16.0) -> None:
    """A palm on the waterfront: a ringed trunk, fronds at the top."""
    b.cyl([x, y + h / 2.0, z], [1.2, h, 1.2], "#8a6a4a")
    for k in range(3):
        b.cyl([x, y + 2.0 + k * h / 3.0, z], [1.4, 0.3, 1.4], "#6a4a2a", collide=False)
    for k in range(6):
        a = k * math.pi / 3.0
        b.box([x + math.cos(a) * 2.6, y + h + 0.2, z + math.sin(a) * 2.6], [5.4, 0.3, 1.6], "#3a8a3a",
              collide=False, r=[0.0, -a, 0.35])
    b.sphere([x, y + h, z], [2.0, 1.6, 2.0], "#4a7a2a", collide=False)


# ================================================================ the hill
def _ground(b: ArenaArea, s: Surfaces) -> None:
    """The hill in terraces: the upper yard, the plateau the station stands
    on, three steps of street two apart, the waterfront.  The hill street
    and the cable car's street are asphalt, the rest pavement."""
    hx, hz = HALF
    s.lay(rect(-hx, hx, -hz, UPPER_EDGE), UPPER, "#9a9488", studs=True)
    s.lay(rect(X0, X1, Z0, Z1), PLATEAU, CONCRETE)
    s.lay(DELI, PLATEAU, CONCRETE)
    s.lay(rect(-36.0, 36.0, Z1, 40.0), PLATEAU, "#a8a49a", studs=True)
    for y, z0, z1 in [(PLATEAU, UPPER_EDGE, 40.0)] + STEPS + [(WATERFRONT, 85.0, hz)]:
        s.lay(rect(-14.0, 14.0, z0, z1), y, ASPHALT)
        s.lay(rect(CABLE_X[0], CABLE_X[1], z0, z1), y, ASPHALT)
        s.lay(rect(-hx, hx, z0, z1), y, "#a8a49a" if y > 0.5 else "#b8b2a4", studs=True)


def _rails(b: ArenaArea) -> None:
    """The cable car's rails up its street, and its slot between them."""
    for y, z0, z1 in [(UPPER, -150.0, UPPER_EDGE), (PLATEAU, UPPER_EDGE, 40.0)] + STEPS + \
            [(WATERFRONT, 85.0, 136.0)]:
        for x in (CABLE_X[0] + 4.6, CABLE_X[1] - 4.6):
            b.box([x, y + 0.04, (z0 + z1) / 2.0], [0.3, 0.08, z1 - z0 - 0.4], CHROME, material="metal",
                  collide=False)
        b.box([(CABLE_X[0] + CABLE_X[1]) / 2.0, y + 0.04, (z0 + z1) / 2.0], [0.4, 0.08, z1 - z0 - 0.4],
              "#2a2a2a", collide=False)
    # the turntable at the bottom: a wooden disc in the road
    tx, tz = TURNTABLE
    b.cyl([tx, WATERFRONT + 0.05, tz], [16.0, 0.1, 16.0], "#8a6a44", collide=False)
    b.add("torus", [tx, WATERFRONT + 0.1, tz], [16.2, 0.4, 16.2], IRON, collide=False, material="metal")


def _stairs_up(b: ArenaArea) -> None:
    """Flights up the wall of six from the plateau to the upper yard."""
    for lo, hi in ((-96.0, -84.0), (-10.0, 10.0), (84.0, 96.0), CABLE_X):
        flight(b, "z", UPPER_EDGE + 9.0, UPPER_EDGE, lo, hi, PLATEAU, UPPER, CONCRETE, fill=PLATEAU,
               rise=1.5)
    # the wall of six itself: a stone face with a rail along its top
    hx = HALF[0]
    gaps = sorted([(-96.0, -84.0), (-10.0, 10.0), (84.0, 96.0), CABLE_X])
    x = -hx
    for a, c in gaps + [(hx, hx)]:
        if a - x > 0.5:
            b.box([(x + a) / 2.0, UPPER + 1.6, UPPER_EDGE - 0.25], [a - x, 3.2, 0.5], STONE)
        x = c


# ================================================================ the station
BAY_STAIR = (30.0, 6.0, IZ0 + PAINT, IZ0 + PAINT + 6.0)   # x bottom, x top, z0, z1 (the bay, to the bunks)
ROOF_HOLE = rect(-58.0, -52.0, -2.0, 14.0)


def _shell(b: ArenaArea) -> None:
    """The brick shell: the three arched bays in front, the cornice, the
    name, the floors."""
    g = PLATEAU
    top = ROOF + 3.0
    f1w, f2w = (F1 + 4.0, F1 + 11.0), (F2 + 2.0, F2 + 9.0)
    south_d = [(a, c, 0.0, DOOR_TOP) for a, c in BAY_DOORS] + [(44.0, 52.0, 0.0, F1 + 9.0),
                                                               (-57.0, -51.0, 0.0, F1 + 9.0)]
    south_w = [(-56.0, -46.0, f2w[0], f2w[1]), (-42.0, -38.0, f2w[0], f2w[1]),
               (-30.0, -18.0, f2w[0], f2w[1]), (-6.0, 6.0, f2w[0], f2w[1]), (18.0, 30.0, f2w[0], f2w[1]),
               (38.0, 42.0, f2w[0], f2w[1]), (46.0, 56.0, f2w[0], f2w[1])]
    north_d = [(44.0, 52.0, 0.0, F1 + 9.0), (-56.0, -48.0, 0.0, F1 + 9.0), (-4.0, 4.0, 0.0, F1 + 10.0)]
    north_w = [(38.0, 42.0, f1w[0], f1w[1]), (54.0, 57.0, f1w[0], f1w[1]),
               (-30.0, -20.0, f2w[0], f2w[1]), (-10.0, -4.0, f2w[0], f2w[1]), (4.0, 10.0, f2w[0], f2w[1]),
               (20.0, 30.0, f2w[0], f2w[1]), (40.0, 48.0, f2w[0], f2w[1]), (-42.0, -38.0, f1w[0], f1w[1])]
    west_w = [(4.0, 14.0, f1w[0], f1w[1]), (-30.0, -20.0, f1w[0], f1w[1]), (-14.0, -6.0, f1w[0], f1w[1]),
              (4.0, 14.0, f2w[0], f2w[1]), (-30.0, -20.0, f2w[0], f2w[1])]
    east_d = [(6.0, 14.0, 0.0, F1 + 9.0)]
    east_w = [(-14.0, -6.0, f1w[0], f1w[1]), (-30.0, -20.0, f1w[0], f1w[1]),
              (4.0, 14.0, f2w[0], f2w[1]), (-30.0, -20.0, f2w[0], f2w[1]), (-12.0, -4.0, f2w[0], f2w[1])]
    wall_with(b, "z", X0 + T / 2.0, T, Z0, Z1, g, top, BRICK, (), west_w, frame=STONE, out=-1)
    wall_with(b, "z", X1 - T / 2.0, T, Z0, Z1, g, top, BRICK, east_d, east_w, frame=STONE, out=1)
    wall_with(b, "x", Z0 + T / 2.0, T, IX0, IX1, g, top, BRICK, north_d, north_w, frame=STONE, out=-1)
    wall_with(b, "x", Z1 - T / 2.0, T, IX0, IX1, g, top, BRICK, south_d, south_w, frame=STONE, out=1)
    # the arches over the bays, the cornices, a stone base
    for a, c in BAY_DOORS:
        b.box([(a + c) / 2.0, DOOR_TOP + 0.6, Z1 + 0.3], [c - a + 2.0, 1.2, 0.6], STONE)
    for y, h, colour in ((g + 1.2, 1.2, STONE), (F2 - 0.2, 0.8, STONE), (ROOF + 3.0, 0.8, STONE)):
        slab(b, rect(X0 - 0.3, X1 + 0.3, Z1, Z1 + 0.3), y + h / 2.0, h, colour)
        slab(b, rect(X0 - 0.3, X1 + 0.3, Z0 - 0.3, Z0), y + h / 2.0, h, colour)
        slab(b, rect(X0 - 0.3, X0, Z0, Z1), y + h / 2.0, h, colour)
        slab(b, rect(X1, X1 + 0.3, Z0, Z1), y + h / 2.0, h, colour)
    letters(b, 0.0, DOOR_TOP + 2.3, Z1, "FIRE STATION NO 9", 2.0, BRICK_DARK, "#f2d878")
    b.cyl([0.0, ROOF - 3.0, Z1 + 0.35], [4.0, 0.3, 4.0], STONE, r=[1.5708, 0.0, 0.0])
    b.cyl([0.0, ROOF - 3.0, Z1 + 0.55], [3.2, 0.1, 3.2], "#f4f0e0", r=[1.5708, 0.0, 0.0], collide=False)
    # doorsteps
    for a, c in BAY_DOORS + [(44.0, 52.0), (-57.0, -51.0)]:
        slab(b, rect(a, c, IZ1, Z1), F1, F1 - g, CONCRETE)
    for a, c in ((44.0, 52.0), (-56.0, -48.0), (-4.0, 4.0)):
        slab(b, rect(a, c, Z0, IZ0), F1, F1 - g, CONCRETE)
    slab(b, rect(IX1, X1, 6.0, 14.0), F1, F1 - g, CONCRETE)
    # floors: the ground floor, the upper floor (the bay stair's well, the
    # poles' holes), the roof (its stair's hole)
    slab(b, rect(IX0, IX1, IZ0, IZ1), F1, F1 - g, "#9a9a94")
    holes = [rect(BAY_STAIR[1], BAY_STAIR[0], IZ0, BAY_STAIR[3])]
    holes += [rect(x - 1.6, x + 1.6, z - 1.6, z + 1.6) for x, z in POLES]
    plate(b, carve(rect(IX0, IX1, IZ0, IZ1), holes), F2, F2 - C1, "#b8b0a0")
    plate(b, carve(rect(IX0, IX1, IZ0, IZ1), [ROOF_HOLE]), ROOF, ROOF - C2, "#8a8a84", studs=True)


def _inside_walls(b: ArenaArea) -> None:
    inner = "#e8e0d0"
    d = 0.0
    side_doors = [(4.0, 12.0, d, F1 + 9.0), (-24.0, -16.0, d, F1 + 9.0)]
    for x in (-XB, XB):
        wall_with(b, "z", x, P, IZ0, IZ1, F1, C1, inner, side_doors, (), glass=False)
        wall_with(b, "z", x, P, IZ0, IZ1, F2, C2, inner, [(8.0, 16.0, d, F2 + 9.0), (-24.0, -16.0, d, F2 + 9.0)],
                  (), glass=False)
    for a, c, door in ((XB + P / 2.0, IX1, (44.0, 50.0)), (IX0, -XB - P / 2.0, (-50.0, -44.0))):
        wall_with(b, "x", ZW, P, a, c, F1, C1, inner, [(door[0], door[1], d, F1 + 9.0)], (), glass=False)
        wall_with(b, "x", ZW, P, a, c, F2, C2, inner, [(door[0], door[1], d, F2 + 9.0)], (), glass=False)
    wall_with(b, "x", ZR, P, -XB + P / 2.0, XB - P / 2.0, F2, C2, inner,
              [(-20.0, -12.0, d, F2 + 9.0), (12.0, 20.0, d, F2 + 9.0)], (), glass=False)


def _paint(b: ArenaArea) -> None:
    f1w, f2w = (F1 + 4.0, F1 + 11.0), (F2 + 2.0, F2 + 9.0)

    def dh(doors, y0):
        return door_holes(list(doors), y0)

    side1 = dh([(4.0, 12.0, F1 + 9.0), (-24.0, -16.0, F1 + 9.0)], F1)
    side2 = dh([(8.0, 16.0, F2 + 9.0), (-24.0, -16.0, F2 + 9.0)], F2)
    rooms = [
        ("bay", rect(-XB + P / 2.0, XB - P / 2.0, IZ0, IZ1), F1, C1, "#e8dcc8", side1, side1,
         dh([(-4.0, 4.0, F1 + 10.0)], F1), dh([(a, c, DOOR_TOP) for a, c in BAY_DOORS], F1)),
        ("watch", rect(XB + P / 2.0, IX1, ZW + P / 2.0, IZ1), F1, C1, "#c8d8e8",
         dh([(4.0, 12.0, F1 + 9.0)], F1), dh([(6.0, 14.0, F1 + 9.0)], F1), dh([(44.0, 50.0, F1 + 9.0)], F1),
         dh([(44.0, 52.0, F1 + 9.0)], F1)),
        ("kitchen", rect(XB + P / 2.0, IX1, IZ0, ZW - P / 2.0), F1, C1, "#f2e8c8",
         dh([(-24.0, -16.0, F1 + 9.0)], F1), [(-14.0, -6.0, f1w[0], f1w[1]), (-30.0, -20.0, f1w[0], f1w[1])],
         dh([(44.0, 52.0, F1 + 9.0)], F1) + [(38.0, 42.0, f1w[0], f1w[1]), (54.0, 57.0, f1w[0], f1w[1])],
         dh([(44.0, 50.0, F1 + 9.0)], F1)),
        ("museum", rect(IX0, -XB - P / 2.0, ZW + P / 2.0, IZ1), F1, C1, "#e8d8b8",
         [(4.0, 14.0, f1w[0], f1w[1])], dh([(4.0, 12.0, F1 + 9.0)], F1), dh([(-50.0, -44.0, F1 + 9.0)], F1),
         dh([(-57.0, -51.0, F1 + 9.0)], F1)),
        ("gear", rect(IX0, -XB - P / 2.0, IZ0, ZW - P / 2.0), F1, C1, "#d8dcc8",
         [(-30.0, -20.0, f1w[0], f1w[1]), (-14.0, -6.0, f1w[0], f1w[1])], dh([(-24.0, -16.0, F1 + 9.0)], F1),
         dh([(-56.0, -48.0, F1 + 9.0)], F1) + [(-42.0, -38.0, f1w[0], f1w[1])],
         dh([(-50.0, -44.0, F1 + 9.0)], F1)),
        ("bunks", rect(-XB + P / 2.0, XB - P / 2.0, IZ0, ZR - P / 2.0), F2, C2, "#d8e0e8", side2, side2,
         [(-30.0, -20.0, f2w[0], f2w[1]), (-10.0, -4.0, f2w[0], f2w[1]), (4.0, 10.0, f2w[0], f2w[1]),
          (20.0, 30.0, f2w[0], f2w[1])], dh([(-20.0, -12.0, F2 + 9.0), (12.0, 20.0, F2 + 9.0)], F2)),
        ("rec", rect(-XB + P / 2.0, XB - P / 2.0, ZR + P / 2.0, IZ1), F2, C2, "#e8d8b8", side2, side2,
         dh([(-20.0, -12.0, F2 + 9.0), (12.0, 20.0, F2 + 9.0)], F2),
         [(-30.0, -18.0, f2w[0], f2w[1]), (-6.0, 6.0, f2w[0], f2w[1]), (18.0, 30.0, f2w[0], f2w[1])]),
        ("office", rect(XB + P / 2.0, IX1, ZW + P / 2.0, IZ1), F2, C2, "#2a4a3a",
         dh([(8.0, 16.0, F2 + 9.0)], F2), [(4.0, 14.0, f2w[0], f2w[1])], dh([(44.0, 50.0, F2 + 9.0)], F2),
         [(38.0, 42.0, f2w[0], f2w[1]), (46.0, 56.0, f2w[0], f2w[1])]),
        ("lockers", rect(XB + P / 2.0, IX1, IZ0, ZW - P / 2.0), F2, C2, "#c8d8c8",
         dh([(-24.0, -16.0, F2 + 9.0)], F2), [(-30.0, -20.0, f2w[0], f2w[1]), (-12.0, -4.0, f2w[0], f2w[1])],
         [(40.0, 48.0, f2w[0], f2w[1])], dh([(44.0, 50.0, F2 + 9.0)], F2)),
        ("gym", rect(IX0, -XB - P / 2.0, IZ0, ZW - P / 2.0), F2, C2, "#c8c0d8",
         [(-30.0, -20.0, f2w[0], f2w[1])], dh([(-24.0, -16.0, F2 + 9.0)], F2),
         [(-42.0, -38.0, f2w[0], f2w[1])], dh([(-50.0, -44.0, F2 + 9.0)], F2)),
        ("store", rect(IX0, -XB - P / 2.0, ZW + P / 2.0, IZ1), F2, C2, "#d8d0c0",
         [(4.0, 14.0, f2w[0], f2w[1])], dh([(8.0, 16.0, F2 + 9.0)], F2), dh([(-50.0, -44.0, F2 + 9.0)], F2),
         [(-56.0, -46.0, f2w[0], f2w[1]), (-42.0, -38.0, f2w[0], f2w[1])]),
    ]
    floors = {"bay": ("#8a8a86", ""), "watch": ("#6a5a4a", "planks"), "kitchen": ("#e8e0d0", "tiles"),
              "museum": ("#7a5a3a", "planks"), "gear": ("#8a8a86", ""), "bunks": ("#7a6a5a", "planks"),
              "rec": ("#7a5a3a", "planks"), "office": ("#5a3a24", "planks"), "lockers": ("#d8dce0", "tiles"),
              "gym": ("#3a3a40", ""), "store": ("#8a7a68", "planks")}
    for name, inner, y0, y1, colour, hx0, hx1, hz0, hz1 in rooms:
        x0, x1, z0, z1 = inner
        paint(b, "z", x0, 1, z0, z1, y0, y1, colour, hx0)
        paint(b, "z", x1, -1, z0, z1, y0, y1, colour, hx1)
        paint(b, "x", z0, 1, x0 + PAINT, x1 - PAINT, y0, y1, colour, hz0)
        paint(b, "x", z1, -1, x0 + PAINT, x1 - PAINT, y0, y1, colour, hz1)
        cut = []
        if name in ("bunks", "bay"):
            cut = [rect(BAY_STAIR[1] - 0.1, BAY_STAIR[0] + 0.1, IZ0 - 0.1, BAY_STAIR[3] + 0.1)]
        if name == "bunks":
            cut += [rect(x - 1.7, x + 1.7, z - 1.7, z + 1.7) for x, z in POLES]
        elif name == "store":
            cut = [rect(ROOF_HOLE[0] - 0.1, ROOF_HOLE[1] + 0.1, ROOF_HOLE[2] - 0.1, ROOF_HOLE[3] + 0.1)]
        floor, decal = floors[name]
        for piece in carve(inner, cut) if cut else [inner]:
            if decal:
                tiled(b, piece, y0, floor, decal, DECAL_TILE.get(decal, 8.0))
            else:
                covering(b, piece, y0, floor)


def _stairs(b: ArenaArea) -> None:
    """The stair along the back of the bay up to the bunk room, the poles
    down from it, the stair up from the store to the roof."""
    bx, tx, z0, z1 = BAY_STAIR
    flight(b, "x", bx, tx, z0, z1, F1, F2, "#8a8a8a", fill=F1)
    rail(b, "x", z1 + 0.25, tx, bx + 0.5, F2, "#c8241e", h=3.2, t=0.5)
    rail(b, "z", bx + 0.25, z0, z1, F2, "#c8241e", h=3.2, t=0.5)
    for x, z in POLES:
        b.cyl([x, (F1 + C2) / 2.0, z], [0.5, C2 - F1, 0.5], BRASS, material="metal")
        rail(b, "x", z - 1.85, x - 2.1, x + 2.1, F2, "#c8241e", h=3.2, t=0.5)
        rail(b, "z", x - 1.85, z - 1.6, z + 1.6, F2, "#c8241e", h=3.2, t=0.5)
        rail(b, "z", x + 1.85, z - 1.6, z + 1.6, F2, "#c8241e", h=3.2, t=0.5)
        b.cyl([x, F1 + 0.06, z], [5.0, 0.12, 5.0], "#2a2a2a", collide=False)
    x0, x1, zb, zt = ROOF_STAIR
    flight(b, "z", zb, zt, x0, x1, F2, ROOF, "#8a7a68", fill=F2)
    rail(b, "z", x1 + 0.25, zt, zb + 0.5, ROOF, IRON, h=3.0, t=0.5)
    rail(b, "x", zb + 0.25, x0, x1 - 0.6, ROOF, IRON, h=3.0, t=0.5)


# ================================================================ the rooms
def _lights(b: ArenaArea) -> None:
    for x in (-24.0, 0.0, 24.0):
        for z in (-28.0, -12.0, 6.0):
            if (x, z) in ((0.0, -12.0),):
                continue
            stamp(b, fx.pendant(2.4, shade="#3a3a3a", lamp="#fff4d0"), x, z, C1)
    for x, z, y in ((47.0, 8.0, C1), (47.0, -20.0, C1), (-47.0, 8.0, C1), (-47.0, -20.0, C1),
                    (-24.0, -22.0, C2), (6.0, -22.0, C2), (-12.0, 6.0, C2), (12.0, 6.0, C2), (47.0, 8.0, C2),
                    (47.0, -20.0, C2), (-47.0, -20.0, C2), (-45.0, 8.0, C2)):
        stamp(b, fx.pendant(2.4, shade="#e8dcc0", lamp="#ffe8b0"), x, z, y)


def _bay(b: ArenaArea) -> None:
    """The apparatus bay: the ladder truck, the rescue truck, the engine (a
    switchable solid: gone while it is out on a call), the workbench."""
    y = F1
    stamp(b, ladder_truck(), -24.0, -12.0, y)
    stamp(b, rescue_truck(), 24.0, -10.0, y)
    with b.detached() as parts:
        stamp(b, engine_parts(), ENGINE_HOME[0], ENGINE_HOME[1], y)
    b.dynamic("engine_home", parts, on=True, group="engine")
    # the workbench and the hose racks along the back wall
    stamp(b, fx.counter(16.0, d=3.0, body="#5a6070", top="#8a8f96", doors="#4a5060"), -20.0,
          IZ0 + PAINT + 1.5, y)
    for x, k in ((-26.0, "toolbox"), (-21.0, "first_aid"), (-16.0, "megaphone")):
        place(b, k, x, IZ0 + PAINT + 1.5, y + fx.COUNTER_TOP)
    for x, z, k, q in ((-34.0, -30.0, "hose_reel", 1), (-34.0, -26.0, "coiled_hose", 0),
                       (-9.0, -36.4, "air_tank", 0), (-7.4, -36.4, "air_tank", 0),
                       (-34.2, -4.0, "fuel_can", 1), (-34.2, 0.0, "spare_tyre", 0), (-12.0, 15.0, "traffic_cone", 0),
                       (12.0, 15.0, "traffic_cone", 0), (34.0, -26.0, "step_ladder", 3), (34.2, 0.0, "toolbox", 3),
                       (34.0, 15.0, "station_dog", 3), (-34.0, 15.0, "fire_extinguisher", 1),
                       (10.0, -30.0, "coiled_hose", 0), (-4.0, -30.0, "beacon", 0)):
        place(b, k, x, z, y, q)
    for z in (-36.0, -33.0):
        place(b, "turnout_gear", -XB + P / 2.0 + PAINT + 0.8, z, y, 1)
    # the dog's bed by the door
    b.cyl([8.0, y + 0.3, 12.0], [4.4, 0.6, 3.4], "#8a2a24")
    b.cyl([8.0, y + 0.62, 12.0], [3.6, 0.04, 2.6], "#c8a878", collide=False)
    # the station's name on the back wall, a big clock over it
    wall_sign(b, -14.0, y + 11.0, IZ0 + PAINT + 0.35, 14.0, 2.0,
              sign_decal("ENGINE COMPANY 9", FIRE_RED, "#f4ecd8", 7.0), "z+", FIRE_RED)


def _watch(b: ArenaArea) -> None:
    y = F1
    stamp(b, alarm_board(7.0), 54.5, ZW + P / 2.0 + PAINT + 0.4, y)
    for x, k in ((52.0, "radio"), (55.0, "coffee_pot"), (57.0, "lunch_box")):
        place(b, k, x, ZW + P / 2.0 + PAINT + 2.0, y + 3.1)
    place(b, "dining_chair", 54.5, 3.6, y, 2)
    place(b, "water_cooler", 37.4, 17.2, y)
    place(b, "grandfather_clock", IX1 - PAINT - 0.7, 17.0, y, 3)
    place(b, "first_aid", 37.6, 0.2, y, 1)
    b.box([39.0, y + 3.0, -0.6], [3.0, 6.0, 1.8], "#6a7080", material="metal")
    place(b, "trophy", 39.0, -0.6, y + 6.0)


def _kitchen(b: ArenaArea) -> None:
    y = F1
    stamp(b, fx.counter(6.0, d=3.4), 40.3, IZ0 + PAINT + 1.7, y)
    stamp(b, fx.stove(), 55.5, IZ0 + PAINT + 1.8, y)
    stamp(b, fx.fridge(), IX1 - PAINT - 1.7, -17.0, y, 3)
    place(b, "chili_pot", 55.5, IZ0 + PAINT + 1.8, y + fx.COUNTER_TOP)
    for x, k in ((38.6, "coffee_pot"), (41.0, "toaster")):
        place(b, k, x, IZ0 + PAINT + 1.7, y + fx.COUNTER_TOP)
    stamp(b, mess_table(16.0), 48.0, -29.0, y)
    for x, k in ((42.0, "pizza_boxes"), (46.0, "pie"), (50.0, "lunch_box"), (54.0, "soda_bottle")):
        place(b, k, x, -29.0, y + 3.0)
    for x, z, k in ((38.0, -6.0, "bin"), (57.6, -5.0, "cereal_box"), (37.6, -12.0, "trophy")):
        place(b, k, x, z, y)


def _museum(b: ArenaArea) -> None:
    y = F1
    stamp(b, steam_pumper(), -45.0, 8.0, y)
    for x, z in ((-49.5, 1.0), (-40.5, 1.0), (-49.5, 15.0), (-40.5, 15.0)):
        place(b, "stanchion", x, z, y)
    for z, k in ((-0.2, "fire_helmet"), (4.0, "fire_bell"), (8.0, "trophy"), (12.0, "fire_helmet")):
        stamp(b, fx.plinth(2.4, 2.4), IX0 + PAINT + 1.6, z, y)
        place(b, k, IX0 + PAINT + 1.6, z, y + 2.6, 1)
    place(b, "turnout_gear", -38.6, 16.6, y, 3)
    place(b, "station_dog", -38.4, 0.8, y, 3)
    for x in (-54.0, -42.0):
        stamp(b, fx.painting(5.0, 4.0, "portrait"), x, ZW + P / 2.0 + PAINT, y + 6.0)


def _gear(b: ArenaArea) -> None:
    y = F1
    for z in (-36.0, -33.0, -18.0, -15.0, -4.6):
        place(b, "turnout_gear", IX0 + PAINT + 0.8, z, y, 1)
    for x in (-44.0, -41.0, -38.4):
        place(b, "turnout_gear", x, IZ0 + PAINT + 0.8, y)
    stamp(b, fx.bench(6.0, wood=OAK, iron=IRON), -47.0, -20.0, y, 1)
    for z, k in ((-22.0, "fire_boots"), (-19.5, "fire_helmet")):
        place(b, k, -47.0, z, y + 1.6, 1)
    for x, z, k, q in ((-40.0, -8.0, "air_tank", 0), (-41.6, -8.0, "air_tank", 0), (-38.6, -12.0, "hose_reel", 3),
                       (-38.4, -28.0, "fire_axe", 3), (-52.0, -5.0, "fire_boots", 0), (-50.0, -30.0, "coiled_hose", 0)):
        place(b, k, x, z, y, q)


def _bunks(b: ArenaArea) -> None:
    y = F2
    for x in (-31.0, -26.0, -21.0, -2.0):
        stamp(b, bunk(), x, IZ0 + PAINT + 3.7, y)
    for x in (-31.0, -26.0, 26.0, 31.0):
        stamp(b, bunk(), x, ZR - P / 2.0 - PAINT - 3.7, y, 2)
    for x, z, k in ((-28.5, -26.0, "fire_boots"), (-23.5, -26.0, "teddy_bear"), (0.6, -26.6, "book_stack"),
                    (-6.0, -36.6, "radio"), (28.5, -18.4, "fire_boots"), (-33.6, -18.0, "laundry_basket"),
                    (10.0, -24.0, "footstool"), (-12.0, -30.0, "fire_helmet")):
        place(b, k, x, z, y)


def _rec(b: ArenaArea) -> None:
    y = F2
    stamp(b, pool_table(), -18.0, 6.0, y)
    place(b, "television", 0.0, ZR + P / 2.0 + PAINT + 1.2, y)
    stamp(b, fx.sofa("#8a3a2a", 9.0, 3.6), 0.0, 6.0, y, 2)
    stamp(b, fx.table(5.0, 3.0, top=OAK, legs=OAK_DARK, h=1.8), 0.0, 1.0, y)
    for x, k in ((-1.4, "board_games"), (1.4, "pizza_boxes")):
        place(b, k, x, 1.0, y + 1.8)
    for x, z, k, q in ((10.0, 4.0, "armchair", 3), (28.0, 14.0, "basketball", 0), (32.0, -2.0, "soda_bottle", 0),
                       (-32.0, 14.0, "potted_plant", 0), (24.0, 2.0, "footstool", 0), (-30.0, -3.0, "radio", 0)):
        place(b, k, x, z, y, q)
    # an arcade cabinet in the corner, a dartboard on the wall
    stamp(b, [B(0.0, 0.0, 0.0, 3.0, 7.0, 2.6, "#2a2a6a"), B(0.0, 4.0, 1.32, 2.4, 2.0, 0.04, "#3ac8f0", m="neon"),
              B(0.0, 2.8, 1.4, 2.6, 0.6, 0.6, "#1a1a1a"), B(0.0, 6.2, 1.32, 2.8, 0.8, 0.04, "#f2c230", m="neon")],
          30.0, IZ1 - PAINT - 1.3, y, 2)
    b.cyl([XB - P / 2.0 - PAINT - 0.1, y + 6.5, 2.0], [2.4, 0.2, 2.4], "#2a2a2a", r=[0.0, 0.0, 1.5708])


def _office(b: ArenaArea) -> None:
    y = F2
    stamp(b, [B(0.0, 0.0, 0.0, 8.0, 2.8, 3.6, OAK_DARK), B(0.0, 2.8, 0.0, 8.4, 0.2, 4.0, "#3a2a1a")], 47.0, 8.0, y)
    for x, k in ((44.4, "radio"), (47.0, "fire_helmet"), (49.8, "coffee_pot")):
        place(b, k, x, 8.0, y + 3.0)
    place(b, "armchair", 47.0, 3.6, y, 0)
    stamp(b, fx.bookcase(8.0, 9.0, 2.0, colour=OAK_DARK, seed=19), IX1 - PAINT - 1.0, 6.0, y, 3)
    for x, z, k, q in ((38.6, 16.8, "hat_stand", 0), (56.6, 16.6, "globe", 0), (38.4, 0.6, "trophy", 0),
                       (56.8, -0.2, "potted_plant", 0)):
        place(b, k, x, z, y, q)
    stamp(b, fx.painting(6.0, 4.0, "portrait"), 47.0, ZW + P / 2.0 + PAINT, y + 6.0)


def _lockers(b: ArenaArea) -> None:
    y = F2
    stamp(b, locker_row(6), 47.5, IZ0 + PAINT + 1.1, y)
    stamp(b, locker_row(4), IX1 - PAINT - 1.1, -24.0, y, 3)
    stamp(b, fx.bench(8.0, wood=OAK, iron="#8a8f96"), 47.0, -24.0, y, 1)
    for x, z, k in ((38.0, -6.0, "laundry_basket"), (40.0, -14.0, "wet_floor"), (56.6, -6.0, "toilet_rolls"),
                    (47.0, -27.0, "fire_boots"), (47.0, -20.6, "lunch_box")):
        place(b, k, x, z, y)


def _gym(b: ArenaArea) -> None:
    y = F2
    for x, z, k in ((-55.0, -36.0, "punch_bag"), (-40.0, -36.0, "punch_bag"), (-50.0, -20.0, "dumbbells"),
                    (-46.0, -20.0, "dumbbells"), (-42.0, -6.0, "basketball"), (-56.6, -6.0, "water_cooler"),
                    (-38.4, -14.0, "dumbbells")):
        place(b, k, x, z, y)
    # a weight bench and a rack
    stamp(b, [B(0.0, 0.0, 0.0, 1.6, 1.8, 5.0, "#2a2a2a"), B(0.0, 1.8, 0.0, 1.8, 0.4, 5.2, "#8a2a24"),
              B(-2.0, 0.0, -2.0, 0.3, 5.0, 0.3, CHROME, m="metal"), B(2.0, 0.0, -2.0, 0.3, 5.0, 0.3, CHROME, m="metal"),
              B(0.0, 4.6, -2.0, 6.0, 0.24, 0.24, CHROME, m="metal")], -48.0, -29.0, y)
    # a treadmill by the window
    stamp(b, [B(0.0, 0.0, 0.0, 2.6, 0.8, 6.0, "#2a2a2a"), B(0.0, 0.8, 0.0, 2.2, 0.06, 5.6, "#4a4a4a"),
              B(-1.1, 0.8, -2.6, 0.2, 3.6, 0.2, "#8a8f96", m="metal"), B(1.1, 0.8, -2.6, 0.2, 3.6, 0.2, "#8a8f96", m="metal"),
              B(0.0, 4.2, -2.6, 2.6, 0.6, 0.8, "#2a2a2a")], -54.0, -13.0, y, 1)


def _store(b: ArenaArea) -> None:
    y = F2
    tops = [y + t for t in fx.shelf_tops(2)]
    stamp(b, fx.shelf_unit(12.0, 2, d=2.4, colour="#8a8f96"), -44.0, ZW + P / 2.0 + PAINT + 1.3, y)
    for i, x in enumerate((-48.0, -44.0, -40.0)):
        place(b, ["toilet_rolls", "first_aid", "cereal_box"][i], x, ZW + P / 2.0 + PAINT + 1.3, tops[1])
        place(b, ["first_aid", "toilet_rolls", "toolbox"][i], x, ZW + P / 2.0 + PAINT + 1.3, tops[2])
    for x, z, k, q in ((-40.0, 16.4, "box_pallet", 0), (-44.0, 16.4, "box_pallet", 1), (-38.8, 8.0, "spare_tyre", 0),
                       (-48.0, 9.0, "fuel_can", 0), (-38.8, 3.0, "coiled_hose", 0)):
        place(b, k, x, z, y, q)


def _roof(b: ArenaArea) -> None:
    """The roof deck: the bell in its cupola, the barbecue and the deck
    chairs, the water tank, the flagpole."""
    y = ROOF
    # the cupola over the bell
    cx, cz = 0.0, -20.0
    for dx in (-3.0, 3.0):
        for dz in (-3.0, 3.0):
            b.box([cx + dx, y + 4.0, cz + dz], [0.6, 8.0, 0.6], STONE)
    b.box([cx, y + 8.3, cz], [7.4, 0.6, 7.4], STONE)
    b.cone([cx, y + 10.6, cz], [7.0, 4.0, 7.0], "#3a5a4a", collide=False)
    stamp(b, bbq(), -28.0, -24.0, y)
    stamp(b, fx.table(8.0, 4.0, top=OAK, legs=OAK_DARK), -28.0, -12.0, y)
    for x, k in ((-30.0, "chili_pot"), (-26.0, "coffee_pot")):
        place(b, k, x, -12.0, y + fx.TABLE_TOP)
    for i, x in enumerate((18.0, 24.0, 30.0)):
        stamp(b, [B(-1.0, 0.0, 0.6, 0.2, 1.2, 0.2, OAK), B(1.0, 0.0, 0.6, 0.2, 1.2, 0.2, OAK),
                  B(-1.0, 0.0, -1.2, 0.2, 2.6, 0.2, OAK), B(1.0, 0.0, -1.2, 0.2, 2.6, 0.2, OAK),
                  B(0.0, 1.0, -0.2, 2.0, 0.12, 1.8, ["#c8241e", "#2a4a8a", "#f2c230"][i]),
                  B(0.0, 1.2, -1.3, 2.0, 1.8, 0.12, ["#c8241e", "#2a4a8a", "#f2c230"][i])], x, -30.0, y, 2)
    for dx in (-2.0, 2.0):
        for dz in (-2.0, 2.0):
            b.box([44.0 + dx, y + 2.0, -28.0 + dz], [0.5, 4.0, 0.5], IRON)
    b.cyl([44.0, y + 7.0, -28.0], [6.0, 6.0, 6.0], "#8a5a3a", decal="planks")
    b.cone([44.0, y + 11.0, -28.0], [6.4, 2.0, 6.4], "#5a3a24", collide=False)
    b.cyl([40.0, y + 9.0, 14.0], [0.4, 18.0, 0.4], "#c8ccd2", material="metal")
    for x, z, k in ((-44.0, -30.0, "flower_pot"), (-40.0, -30.0, "potted_plant"), (12.0, -8.0, "basketball"),
                    (-12.0, 10.0, "spare_tyre"), (8.0, 10.0, "fire_extinguisher")):
        place(b, k, x, z, y)


def _tower(b: ArenaArea) -> None:
    """The hose tower behind the gear room: tall, narrow-windowed, the hoses
    hung to dry from its top (a rig), a cupola on it."""
    x0, x1, z0, z1 = TOWER
    g = PLATEAU
    wins = [(z0 + 4.0, z1 - 4.0, y, y + 6.0) for y in (20.0, 34.0, 48.0)]
    wall_with(b, "z", x0 + 0.6, 1.2, z0, z1, g, TOWER_TOP, BRICK, (), wins, frame=STONE, out=-1)
    wall_with(b, "z", x1 - 0.6, 1.2, z0, z1, g, TOWER_TOP, BRICK, (), wins, frame=STONE, out=1)
    wall_with(b, "x", z0 + 0.6, 1.2, x0 + 1.2, x1 - 1.2, g, TOWER_TOP, BRICK, (),
              [(x0 + 4.0, x1 - 4.0, y, y + 6.0) for y in (20.0, 34.0, 48.0)], frame=STONE, out=-1)
    slab(b, rect(x0 + 1.2, x1 - 1.2, z0 + 1.2, z1), F1, F1 - g, "#9a9a94")
    slab(b, rect(x0 - 0.4, x1 + 0.4, z0 - 0.4, z1), TOWER_TOP + 1.0, 1.0, STONE)
    stepped_roof(b, rect(x0, x1, z0, z1 - 0.4), TOWER_TOP + 1.0, "#3a5a4a", tiers_n=3, rise=2.0)
    b.box([(x0 + x1) / 2.0, TOWER_TOP - 4.0, (z0 + z1) / 2.0], [x1 - x0 - 2.4, 0.6, 0.6], OAK_DARK)
    for x, k in ((-55.0, "coiled_hose"), (-49.0, "hose_reel")):
        place(b, k, x, -52.0, F1)
    paint(b, "z", x0 + 1.2, 1, z0 + 1.2, z1 - 1.4, F1, TOWER_TOP, "#c8b8a0")
    paint(b, "z", x1 - 1.2, -1, z0 + 1.2, z1 - 1.4, F1, TOWER_TOP, "#c8b8a0")


# ================================================================ the houses
def painted_lady(b: ArenaArea, x: float, z: float, y: float, w: float, d: float, colours: Tuple[str, str],
                 storeys: int = 3, seed: int = 0) -> None:
    """A Victorian house on its terrace, front (+z, downhill) to the bay: a
    stoop up to its raised ground floor, a bay window with a perch on top,
    trim at every floor, a stepped gable.  Shut, solid."""
    body, trim = colours
    base = 2.8                                   # the ground floor is up the stoop
    h = base + storeys * 7.0
    x0, x1, z0, z1 = x - w / 2.0, x + w / 2.0, z - d / 2.0, z + d / 2.0
    b.box([x, y + h / 2.0, z], [w, h, d], body)
    side = 1.0 if seed % 2 else -1.0
    dx, bx = x + side * w / 4.0, x - side * w / 4.0
    # the stoop: two steps up to the door
    b.box([dx, y + 0.7, z1 + 2.25], [4.4, 1.4, 1.5], trim)
    b.box([dx, y + 1.4, z1 + 0.75], [4.4, 2.8, 1.5], trim)
    b.box([dx, y + base + 2.8, z1 + 0.06], [3.0, 5.6, 0.12], "#3a2a2a", collide=False)
    b.box([dx, y + base + 6.1, z1 + 0.06], [3.0, 1.0, 0.12], "#ffe8b0", material="neon", collide=False)
    # the bay window on the ground floor, a perch on its top
    b.box([bx, y + 1.5 + base / 2.0 + 2.6, z1 + 0.9], [5.0, base + 5.0, 1.8], body)
    b.box([bx, y + base + 7.6 + 0.3, z1 + 1.0], [5.6, 0.6, 2.0], trim)
    b.box([bx, y + base + 4.6, z1 + 1.86], [3.6, 4.2, 0.12], "#ffe0a0" if seed % 3 == 0 else "#3a4a5a",
          material="neon" if seed % 3 == 0 else "glass", collide=False)
    # windows on the floors above, trim along every floor, the cornice
    for k in range(1, storeys):
        fy = y + base + k * 7.0
        for wx in (dx, bx):
            lit = (seed + k + int(wx)) % 3 == 0
            b.box([wx, fy + 3.6, z1 + 0.06], [2.8, 4.2, 0.12], "#ffe8c0" if lit else "#3a4a5a",
                  material="neon" if lit else "glass", collide=False)
        b.box([x, fy, z1 + 0.07], [w, 0.4, 0.14], trim, collide=False)
    b.box([x, y + h + 0.5, z], [w + 0.8, 1.0, d + 0.8], trim)
    stepped_roof(b, rect(x0, x1, z0, z1), y + h + 1.0, "#5a5a62", tiers_n=3, rise=1.6)


def _hill(b: ArenaArea, rng: random.Random) -> None:
    """The painted houses on the steps either side of the hill street, and
    the street's furniture: lamps, hydrants, trees in their pits."""
    i = 0
    for y, z0, z1 in STEPS:
        zc = z0 + 5.5
        for x in (-104.0, -86.0, -50.0, -32.0, 32.0, 50.0, 86.0, 104.0):
            painted_lady(b, x, zc, y, 16.0, 10.0, LADIES[i % len(LADIES)], storeys=3, seed=i)
            # something on the step between the stoop and the bay window
            side = 1.0 if i % 2 else -1.0
            stoop = ["flower_pot", "bin", "umbrella_stand", "garden_gnome", "watering_can", "potted_plant",
                     "pedal_bin", "beach_ball"][i % 8]
            place(b, stoop, x + side * 0.15, zc + 5.0 + 1.2, y)
            i += 1
        for x in (-20.0, 20.0, -68.0, 68.0):
            b.cyl([x, y + 5.5, z1 - 2.0], [0.5, 11.0, 0.5], IRON, material="metal")
            b.sphere([x, y + 11.2, z1 - 2.0], [1.4, 1.4, 1.4], "#fff4d0", material="neon")
    for y, z0, z1 in STEPS:
        for x, k in ((-17.0, "hydrant"), (17.0, "bin"), (-128.0, "flower_pot"), (128.0, "bin")):
            place(b, k, x, z1 - 4.0, y)
    for x in (-140.0, 140.0):
        for y, z0, z1 in STEPS:
            b.tree(x, z0 + 7.5, y, 1.3, leaf_c="#4a8a3a")


def _plateau(b: ArenaArea, rng: random.Random) -> None:
    """Round the station on its plateau: the apron's markings, the yard
    behind, the side street, the memorial, parked cars."""
    g = PLATEAU
    # the apron: yellow hatching in front of the middle bay, KEEP CLEAR
    for k in range(4):
        b.box([0.0, g + 0.04, Z1 + 3.0 + k * 3.0], [14.0, 0.08, 0.8], "#f2c230", collide=False)
    b.box([0.0, g + 0.04, 36.5], [12.0, 0.08, 3.0], "#f2c230", collide=False,
          decal=sign_decal("KEEP CLEAR", "#f2c230", "#2a2a2a", 4.0))
    for x in (-38.0, 38.0):
        for z in (24.0, 32.0):
            b.cyl([x, g + 1.5, z], [1.0, 3.0, 1.0], "#f2c230")
    # the memorial: a bronze firefighter with a child, a bell, flags
    mx, mz = -110.0, -10.0
    bronze = "#6a5a32"
    b.box([mx, g + 1.0, mz], [8.0, 2.0, 8.0], STONE)
    b.box([mx, g + 4.0, mz], [5.0, 4.0, 5.0], "#c8c0b0")
    wall_sign(b, mx, g + 4.2, mz + 2.86, 4.4, 1.2, sign_decal("WE REMEMBER", "#c8c0b0", "#3a3020", 3.7),
              "z+", "#c8c0b0")
    t = g + 6.0
    for dx in (-0.6, 0.6):
        b.box([mx + dx, t + 1.4, mz], [1.0, 2.8, 1.0], bronze, material="metal")
    b.box([mx, t + 4.0, mz], [2.6, 2.6, 1.4], bronze, material="metal")
    b.cyl([mx, t + 6.0, mz], [1.4, 1.4, 1.4], bronze, material="metal")
    b.cyl([mx, t + 6.8, mz - 0.2], [2.2, 0.3, 2.6], bronze, material="metal")
    b.sphere([mx, t + 7.1, mz - 0.1], [1.5, 1.0, 1.6], bronze, material="metal")
    b.box([mx + 1.7, t + 4.6, mz + 0.4], [1.6, 2.0, 1.2], bronze, material="metal")
    b.cyl([mx + 1.7, t + 6.1, mz + 0.4], [1.0, 1.0, 1.0], bronze, material="metal")
    for x, z in ((mx - 8.0, mz - 8.0), (mx + 8.0, mz - 8.0)):
        b.cyl([x, g + 9.0, z], [0.4, 18.0, 0.4], CHROME, material="metal")
    for x, z, k in ((mx - 6.0, mz + 6.0, "flower_pot"), (mx + 6.0, mz + 6.0, "flower_pot"),
                    (mx, mz + 7.0, "fire_bell"), (mx - 9.0, mz + 2.0, "bin")):
        place(b, k, x, z, g)
    for x in (mx - 10.0, mx + 10.0):
        stamp(b, fx.bench(6.0, wood=OAK, iron=IRON), x, mz + 10.0, g, 2)
    # the yard behind the station: a hose rack, picnic tables, the crew's cars
    for x in (-34.0, -22.0):
        b.box([x, g + 4.0, -52.0], [0.4, 8.0, 0.4], IRON, material="metal")
    b.box([-28.0, g + 8.0, -52.0], [12.4, 0.4, 0.4], IRON, material="metal")
    for x in (24.0, 36.0):
        stamp(b, fx.table(8.0, 4.0, top=OAK, legs=OAK_DARK), x, -50.0, g)
    car(b, -150.0, -30.0, "z", colour="#3a5a8a", length=11.0, y=g)
    car(b, -150.0, 0.0, "z", colour="#e8e0d0", length=11.0, y=g)
    car(b, 140.0, 20.0, "z", colour="#8a2a24", length=11.0, y=g)
    van(b, 50.0, -50.0, "x", colour="#f4f4f4", stripe=FIRE_RED, length=14.0, y=g)
    for x, z, k, q in ((10.0, -46.0, "hydrant", 0), (-14.0, -46.0, "spare_tyre", 0), (20.0, -56.0, "bin", 0),
                       (-36.0, -56.0, "coiled_hose", 0), (64.0, 24.0, "hydrant", 0), (-64.0, 24.0, "hydrant", 0),
                       (66.0, -20.0, "traffic_cone", 0), (-140.0, 30.0, "bin", 0), (150.0, -40.0, "flower_pot", 0)):
        place(b, k, x, z, g, q)
    for x, z in ((-70.0, 30.0), (70.0, 34.0), (-140.0, -50.0), (150.0, 30.0), (-80.0, -54.0)):
        b.tree(x, z, g, 1.5, leaf_c="#4a8a3a")


def _deli(b: ArenaArea) -> None:
    """The corner deli across the side street: shelves, the counter, its
    sign over the door."""
    x0, x1, z0, z1 = DELI
    g, y = PLATEAU, PLATEAU + 0.6
    top = y + 12.0
    wall_with(b, "z", x0 + 0.6, 1.2, z0, z1, g, top + 8.0, "#f2c85a", [(-10.0, -2.0, 0.0, y + 9.0)],
              [(-26.0, -16.0, y + 3.0, y + 9.0), (2.0, 8.0, y + 3.0, y + 9.0)], frame="#2a4a6a", out=-1)
    wall_with(b, "z", x1 - 0.6, 1.2, z0, z1, g, top + 8.0, "#f2c85a", (), (), frame="#2a4a6a", out=1)
    wall_with(b, "x", z0 + 0.6, 1.2, x0 + 1.2, x1 - 1.2, g, top + 8.0, "#f2c85a", (), (), out=-1)
    wall_with(b, "x", z1 - 0.6, 1.2, x0 + 1.2, x1 - 1.2, g, top + 8.0, "#f2c85a", [(86.0, 94.0, 0.0, y + 9.0)],
              [(77.0, 84.0, y + 2.0, y + 9.0), (96.0, 105.0, y + 2.0, y + 9.0)], frame="#2a4a6a", out=1)
    inner = rect(x0 + 1.2, x1 - 1.2, z0 + 1.2, z1 - 1.2)
    slab(b, inner, y, 0.6, "#8a6a44")
    slab(b, rect(86.0, 94.0, z1 - 1.2, z1), y, 0.6, CONCRETE)
    slab(b, rect(x0, x0 + 1.2, -10.0, -2.0), y, 0.6, CONCRETE)
    tiled(b, inner, y, "#e8e0d0", "tiles", 8.0)
    slab(b, inner, top + 1.0, 1.0, "#e8e0d0")
    slab(b, rect(x0 - 0.6, x1 + 0.6, z0 - 0.6, z1 + 0.6), top + 9.0, 1.0, "#5a5a62")
    letters(b, 90.0, y + 10.8, z1 + 0.3, "GOLDEN HILL DELI", 1.4, "#2a4a6a", "#f2c85a")
    b.box([90.0, y + 9.6, z1 + 1.6], [30.0, 0.3, 3.2], "#2a6a4a", collide=False)
    # inside: shelves in rows, the counter and its register, the cold case
    tops = [y + t for t in fx.shelf_tops(3)]
    for z in (-20.0, -10.0):
        stamp(b, fx.shelf_unit(16.0, 3, d=2.4, colour="#c8ccd2"), 94.0, z, y)
        for i, x in enumerate((88.0, 94.0, 100.0)):
            for lv in (1, 2, 3):
                place(b, ["cereal_box", "soda_bottle", "cookie_jar", "toilet_rolls"][(i + lv + int(z)) % 4], x, z,
                      tops[lv])
    stamp(b, fx.counter(10.0, d=3.0, body="#2a4a6a", top="#e8e0d0", doors="#3a5a7a"), 82.0, 0.0, y)
    place(b, "cash_register", 80.0, 0.0, y + fx.COUNTER_TOP)
    place(b, "coffee_pot", 84.6, 0.0, y + fx.COUNTER_TOP)
    stamp(b, fx.fridge("#e8f4f8", 8.0, 3.0, 8.0), x1 - 1.2 - 1.6, -20.0, y, 3)
    for x, z, k in ((106.0, 6.0, "pedal_bin"), (77.0, -27.0, "box_pallet"), (105.6, -27.0, "soda_bottle")):
        place(b, k, x, z, y)


def _waterfront(b: ArenaArea, rng: random.Random) -> None:
    """The bottom of the hill: the turning circle round its island, palms,
    benches, the kids in the hydrant's spray, a fish stall, the cable car's
    turntable; the pier sheds along the water."""
    g = WATERFRONT
    cx, cz = CIRCLE
    b.cyl([cx, g + 0.6, cz], [12.0, 1.2, 12.0], STONE)
    b.cyl([cx, g + 1.3, cz], [10.4, 0.2, 10.4], "#4a8a3a", collide=False)
    palm(b, cx, cz, g + 1.2, 18.0)
    for k in range(8):
        a = k * math.pi / 4.0
        if abs(math.sin(a)) > 0.3:
            b.cyl([cx + math.cos(a) * 31.0, g + 1.0, cz + math.sin(a) * 31.0], [1.0, 2.0, 1.0], "#f2c230")
    for x in (-130.0, -100.0, -70.0, -40.0, 40.0, 70.0, 100.0, 150.0):
        palm(b, x, 98.0, g, 16.0)
    for x in (-110.0, -60.0, 60.0, 90.0):
        stamp(b, fx.bench(6.0, wood=OAK, iron=IRON), x, 132.0, g, 0)
    for x in (-145.0, -85.0, -25.0, 25.0, 85.0, 145.0):
        stamp(b, fx.lamp_stand(11.0, colour=IRON), x, 128.0, g)
    # the hydrant the kids have opened, a fish stall, a hot dog cart
    place(b, "hydrant", -70.0, 118.0, g)
    stamp(b, [B(0.0, 0.0, 0.0, 8.0, 3.0, 3.0, "#e8e0d0", dec="planks"), B(0.0, 3.0, 0.0, 8.2, 0.2, 3.2, "#5a4a3a"),
              B(-3.8, 0.0, -1.4, 0.3, 8.0, 0.3, "#3a3a3a", m="metal"), B(3.8, 0.0, -1.4, 0.3, 8.0, 0.3, "#3a3a3a", m="metal"),
              B(0.0, 8.0, -0.4, 8.6, 0.2, 3.4, "#2a6ab8"),
              B(0.0, 7.4, 1.3, 8.6, 0.8, 0.1, "#f4f4f4", dec=sign_decal("FRESH CRAB", "#f4f4f4", "#2a6ab8", 10.0))],
          -30.0, 112.0, g)
    for dx, k in ((-2.4, "fish_tray"), (0.6, "lobster_tank"), (3.0, "fish_tray")):
        if k == "lobster_tank":
            place(b, k, -30.0 + dx, 108.6, g, 2)
            continue
        place(b, k, -30.0 + dx, 112.0, g + 3.2)
    stamp(b, [B(0.0, 1.0, 0.0, 6.0, 3.0, 3.0, "#f4f4f4"), C(-2.0, 0.0, 1.0, 2.0, 2.0, 2.0, "#1a1a1a"),
              C(2.0, 0.0, 1.0, 2.0, 2.0, 2.0, "#1a1a1a"), B(0.0, 4.0, 0.0, 0.2, 4.0, 0.2, "#8a8f96", m="metal"),
              K(0.0, 8.0, 0.0, 6.0, 2.0, 6.0, "#e8402a")], 40.0, 112.0, g)
    for x, z, k in ((46.0, 110.0, "bin"), (-66.0, 120.0, "beach_ball"), (-76.0, 115.0, "traffic_cone"),
                    (120.0, 104.0, "bin"), (-120.0, 120.0, "flower_pot"), (-14.0, 104.0, "hydrant"),
                    (130.0, 130.0, "lifebuoy"), (-140.0, 132.0, "rope_coil"), (110.0, 136.0, "rope_coil")):
        place(b, k, x, z, g)


def _piers(b: ArenaArea, rng: random.Random) -> None:
    """The pier sheds along the water: the place's south wall, out of
    reach, their arched fronts on the waterfront, a clock tower in the
    middle; the bay beyond."""
    hx, hz, m = HALF[0], HALF[1], b.margin
    z0 = PIERS
    top = 16.0
    b.box([0.0, top / 2.0, (z0 + hz + m) / 2.0], [2 * (hx + m), top, hz + m - z0], "#c8b898")
    face = z0 - 0.06
    green = "#3a6a5a"
    for k in range(-5, 6):
        x = k * 28.0
        if abs(x) < 10.0:
            continue
        # a great arched door, its windows either side, the pier's name over it
        b.box([x, 5.0, face], [12.0, 9.0, 0.12], "#2a2a30", collide=False)
        b.cyl([x, 9.5, face], [12.0, 0.12, 6.0], "#2a2a30", collide=False, r=[1.5708, 0.0, 0.0])
        b.box([x, 7.0, face - 0.08], [0.4, 13.0, 0.04], green, collide=False)
        for dx in (-9.5, 9.5):
            b.box([x + dx, 6.0, face], [4.0, 6.0, 0.12], "#ffe8b0" if (k + int(dx)) % 3 == 0 else "#3a5a7a",
                  material="neon" if (k + int(dx)) % 3 == 0 else "glass", collide=False)
            b.box([x + dx, 2.4, z0 - 0.1], [4.6, 0.6, 0.2], green)
        b.box([x, 13.6, face], [10.0, 1.8, 0.12], green, collide=False,
              decal=sign_decal("PIER %d" % (abs(k) * 2 + (1 if k > 0 else 3)), green, "#f4ecd8", 5.6))
    for k in range(-6, 7):
        b.box([k * 28.0 + 14.0, top / 2.0, z0 - 0.3], [1.4, top, 0.6], "#b8a888")
    b.box([0.0, top + 0.5, z0 - 0.4], [2 * hx, 1.0, 0.8], green)
    # the sheds' pitched roofs behind the parapet, a lantern along each ridge
    for k in range(-6, 6):
        x = k * 28.0 + 28.0 / 2.0 - 14.0 + 14.0
        for i, (wd, dp) in enumerate(((26.0, 22.0), (18.0, 14.0), (10.0, 6.0))):
            b.box([x, top + i * 1.6 + 0.8, z0 + 14.0], [wd, 1.6, dp], "#7a8a8a")
    # the clock tower over the middle pier
    b.box([0.0, top + 20.0, z0 + 8.0], [12.0, 40.0, 12.0], "#d8cbb0")
    for dx in (-5.4, 5.4):
        b.box([dx, top + 20.0, z0 + 1.85], [1.2, 40.0, 0.3], "#c8b898", collide=False)
    for y in (top + 10.0, top + 20.0):
        b.box([0.0, y, z0 + 1.9], [3.0, 5.0, 0.2], "#3a5a7a", material="glass", collide=False)
    b.box([0.0, top + 41.0, z0 + 8.0], [13.0, 2.0, 13.0], "#c8b898")
    b.box([0.0, top + 46.0, z0 + 8.0], [8.0, 8.0, 8.0], "#d8cbb0")
    for dx, dz in ((0.0, -4.06), (0.0, 4.06)):
        b.box([dx, top + 46.0, z0 + 8.0 + dz], [3.0, 5.0, 0.12], "#2a2a30", collide=False)
    b.cone([0.0, top + 54.0, z0 + 8.0], [7.0, 8.0, 7.0], "#6a8a8a", collide=False)
    b.cyl([0.0, top + 32.0, z0 + 1.94], [6.0, 0.12, 6.0], "#f4f0e0", collide=False, r=[1.5708, 0.0, 0.0])
    b.box([0.0, top + 32.8, z0 + 1.86], [0.3, 1.8, 0.06], "#1a1a1a", collide=False)
    b.box([0.6, top + 32.0, z0 + 1.84], [1.4, 0.3, 0.06], "#1a1a1a", collide=False)
    b.box([0.0, 5.0, face], [8.0, 9.0, 0.12], "#2a2a30", collide=False)
    # the bay, the bridge, the island, the far shore
    b.box([0.0, -0.4, hz + m + 300.0], [1600.0, 0.2, 600.0], "#3a6a9a", material="glass", alpha=0.95,
          collide=False)
    bx, bz = -260.0, 420.0
    for tz in (0.0,):
        for tx in (-90.0, 90.0):
            b.box([bx + tx, 60.0, bz + tz], [8.0, 120.0, 8.0], "#c8402a", collide=False)
            b.box([bx + tx, 120.0, bz + tz], [12.0, 4.0, 12.0], "#c8402a", collide=False)
    b.box([bx, 26.0, bz], [400.0, 3.0, 14.0], "#c8402a", collide=False)
    # its main cables, in straight runs: tower to tower, towers to the shore
    for side in (-6.0, 6.0):
        for (ax, ay), (cx2, cy2) in (((-90.0, 118.0), (0.0, 32.0)), ((0.0, 32.0), (90.0, 118.0)),
                                     ((-200.0, 28.0), (-90.0, 118.0)), ((90.0, 118.0), (200.0, 28.0))):
            length = math.hypot(cx2 - ax, cy2 - ay)
            b.box([bx + (ax + cx2) / 2.0, (ay + cy2) / 2.0, bz + side], [length, 1.0, 1.0], "#c8402a",
                  collide=False, r=[0.0, 0.0, math.atan2(cy2 - ay, cx2 - ax)])
    ix, iz = 120.0, 360.0
    b.sphere([ix, -8.0, iz], [90.0, 40.0, 60.0], "#8a7a5a", collide=False)
    b.box([ix, 16.0, iz], [40.0, 10.0, 20.0], "#d8d0c0", collide=False)
    b.cyl([ix + 24.0, 24.0, iz], [3.0, 24.0, 3.0], "#e8e4dc", collide=False)
    b.sphere([-60.0, -40.0, 640.0], [900.0, 120.0, 120.0], "#7a8a5a", collide=False)


# ================================================================ the upper yard
def _drill_tower(b: ArenaArea) -> None:
    """The drill tower in the upper yard: solid concrete, windows blanked
    for ladder drills, a stair up its east side and along its north side
    to the roof -- the best view of the hill."""
    x0, x1, z0, z1 = DRILL
    g = UPPER
    top = g + 30.0
    b.box([(x0 + x1) / 2.0, (g + top) / 2.0, (z0 + z1) / 2.0], [x1 - x0, top - g, z1 - z0], "#c8c0b4")
    for k in range(3):
        y = g + 5.0 + k * 8.0
        for u in (-6.0, 0.0, 6.0):
            b.box([(x0 + x1) / 2.0 + u, y, z1 + 0.06], [3.0, 4.0, 0.12], "#2a2a30", collide=False)
            b.box([x0 - 0.06, y, (z0 + z1) / 2.0 + u], [0.12, 4.0, 3.0], "#2a2a30", collide=False)
    # the stair: up the east face going north, a landing, along the north face going west
    flight(b, "z", z1 + 2.0, z0, x1, x1 + 5.0, g, g + 16.0, CONCRETE, fill=g)
    slab(b, rect(x1, x1 + 5.0, z0 - 5.0, z0), g + 16.0, 16.0, CONCRETE)
    flight(b, "x", x1, x0, z0 - 5.0, z0, g + 16.0, top, CONCRETE, fill=g)
    rail(b, "z", x1 + 5.25, z0 - 5.0, z1 + 2.0, g + 16.0, "#c8241e", h=3.0, t=0.5)
    rail(b, "x", z0 - 5.25, x0, x1 + 5.5, top, "#c8241e", h=3.0, t=0.5)
    # the roof's parapet, open where the stair arrives
    for a, c, at, axis in ((x0 + 0.6, x1 - 0.6, z1 - 0.25, "x"), (z0 + 3.0, z1, x0 + 0.25, "z"),
                           (z0, z1, x1 - 0.25, "z")):
        rail(b, axis, at, a, c, top, "#c8241e", h=3.0, t=0.5)
    for x, z, k in ((x1 + 8.0, z1 + 4.0, "traffic_cone"), (x1 + 11.0, z1 + 4.0, "traffic_cone"),
                    (x0 - 4.0, z1 + 4.0, "coiled_hose"), (x0 - 4.0, z1 - 4.0, "air_tank")):
        place(b, k, x, z, g)


def _pen(b: ArenaArea) -> None:
    """The drill house: a classroom where the seekers wait, its roller door
    onto the upper yard."""
    x0, x1, z0, z1 = PEN
    g, y = UPPER, UPPER + 0.6
    top = y + 14.0
    wall_with(b, "z", x0 + 0.6, 1.2, z0, z1, g, top, "#b8b0a0", (), [(-130.0, -114.0, y + 4.0, y + 10.0)], out=-1)
    wall_with(b, "z", x1 - 0.6, 1.2, z0, z1, g, top, "#b8b0a0", (), (), out=1)
    wall_with(b, "x", z0 + 0.6, 1.2, x0 + 1.2, x1 - 1.2, g, top, "#b8b0a0", (), (), out=-1)
    wall_with(b, "x", z1 - 0.6, 1.2, x0 + 1.2, x1 - 1.2, g, top, "#b8b0a0", [(PEN_DOOR[0], PEN_DOOR[1], 0.0, y + 10.0)],
              [(100.0, 106.0, y + 4.0, y + 10.0), (122.0, 130.0, y + 4.0, y + 10.0)], out=1, trims=False)
    inner = rect(x0 + 1.2, x1 - 1.2, z0 + 1.2, z1 - 1.2)
    slab(b, inner, y, 0.6, "#8a8a86")
    slab(b, rect(PEN_DOOR[0], PEN_DOOR[1], z1 - 1.2, z1), y, 0.6, CONCRETE)
    slab(b, rect(x0 - 0.6, x1 + 0.6, z0 - 0.6, z1 + 0.6), top + 1.0, 1.0, "#6a6a70")
    pen_door(b, "x", z1 - 0.6, PEN_DOOR[0], PEN_DOOR[1], y, y + 10.0, 0.6, "#c8241e", decal="panels")
    wall_sign(b, (PEN_DOOR[0] + PEN_DOOR[1]) / 2.0, y + 11.6, z1 + 0.35, 14.0, 1.6,
              sign_decal("DRILL HOUSE", "#c8241e", "#f4ecd8", 8.0), "z+", "#c8241e")
    # benches in rows facing a whiteboard, a training dummy
    for z in (-126.0, -118.0):
        stamp(b, fx.bench(8.0, wood=OAK, iron=IRON), 115.0, z, y, 2)
    b.box([115.0, y + 6.0, z0 + 1.2 + PAINT + 0.15], [14.0, 6.0, 0.3], "#f4f4f4")


def _court_and_garden(b: ArenaArea) -> None:
    g = UPPER
    x0, x1, z0, z1 = COURT
    b.box([(x0 + x1) / 2.0, g + 0.03, (z0 + z1) / 2.0], [x1 - x0, 0.06, z1 - z0], "#4a6a8a", collide=False)
    for zz in (z0 + 14.0,):
        b.box([(x0 + x1) / 2.0, g + 0.07, zz], [x1 - x0 - 2.0, 0.04, 0.3], "#f4f4f4", collide=False)
    b.cyl([(x0 + x1) / 2.0, g + 0.07, z0 + 14.0], [10.0, 0.04, 10.0], "#f4f4f4", collide=False)
    stamp(b, hoop(), (x0 + x1) / 2.0, z0 + 2.0, g)
    for x in (x0 + 6.0, x1 - 6.0):
        stamp(b, fx.bench(6.0, wood=OAK, iron=IRON), x, z1 + 3.0, g, 2)
    place(b, "basketball", x0 + 4.0, z1 - 2.0, g)
    # the vegetable garden: beds, a shed, the tools
    for x in (-46.0, -34.0, -22.0):
        for z in (-136.0, -124.0):
            stamp(b, fx.raised_bed(8.0, 4.0, plants="#5a9a3a", wood="#8a6a44"), x, z, g)
    b.box([-10.0, g + 4.0, -132.0], [8.0, 8.0, 8.0], "#8a5a3a", decal="planks")
    b.box([-10.0, g + 8.4, -132.0], [9.0, 0.8, 9.0], "#4a4a52")
    for x, z, k in ((-52.0, -116.0, "watering_can"), (-40.0, -116.0, "wheelbarrow"), (-28.0, -116.0, "flower_pot"),
                    (-14.0, -122.0, "garden_gnome"), (-4.0, -124.0, "bin"), (-58.0, -128.0, "birdbath")):
        place(b, k, x, z, g)
    for x, z in ((-80.0, -140.0), (-130.0, -80.0), (10.0, -100.0), (90.0, -90.0), (140.0, -140.0),
                 (-150.0, -140.0)):
        b.tree(x, z, g, 1.6, leaf_c="#4a8a3a")
    for x, z, k in ((20.0, -80.0, "bin"), (-60.0, -86.0, "pedal_bin"), (-140.0, -100.0, "flower_pot"),
                    (150.0, -100.0, "traffic_cone"), (-90.0, -76.0, "traffic_cone"), (-84.0, -76.0, "traffic_cone"),
                    (-78.0, -76.0, "traffic_cone"), (30.0, -70.0, "spare_tyre"), (-20.0, -96.0, "wheelbarrow"),
                    (80.0, -140.0, "box_pallet"), (140.0, -96.0, "bin"), (-120.0, -140.0, "coiled_hose"),
                    (0.0, -70.0, "hydrant"), (100.0, -70.0, "flower_pot")):
        place(b, k, x, z, g)


# ================================================================ the edge
EDGE_TOP = 48.0


def _lady_fronts(b: ArenaArea, facing: str, at: float, lo: float, hi: float, g: float, seed: int) -> None:
    """House fronts on the inner face of an edge wall, standing on the
    terrace at ``g``: each a coat of its own colour, a stoop up to its
    door, a bay window with a perch on top, windows up the floors and trim
    along them (flat on the wall), a gable over the wall's top."""
    sgn = 1.0 if facing.endswith("+") else -1.0
    along_x = facing in ("z+", "z-")

    def put(u, y0, y1, w, d0, d1, colour, **kw):
        cd = at + sgn * (d0 + d1) / 2.0
        if along_x:
            b.box([u, (y0 + y1) / 2.0, cd], [w, y1 - y0, d1 - d0], colour, **kw)
        else:
            b.box([cd, (y0 + y1) / 2.0, u], [d1 - d0, y1 - y0, w], colour, **kw)

    n = max(1, int((hi - lo) // 16.0))
    w = (hi - lo) / n
    base = 2.8
    for i in range(n):
        u = lo + (i + 0.5) * w
        body, trim = LADIES[(seed + i) % len(LADIES)]
        put(u, g, EDGE_TOP - 4.0, w - 0.6, 0.0, 0.06, body, collide=False)
        side = 1.0 if (seed + i) % 2 else -1.0
        du, bu = u + side * w / 4.0, u - side * w / 4.0
        put(du, g, g + 1.4, 4.4, 1.5, 3.0, trim)
        put(du, g, g + base, 4.4, 0.0, 1.5, trim)
        put(du, g + base, g + base + 5.6, 3.0, 0.06, 0.14, "#3a2a2a", collide=False)
        put(du, g + base + 5.6, g + base + 6.6, 3.0, 0.06, 0.14, "#ffe8b0", material="neon", collide=False)
        put(bu, g, g + base + 7.6, 5.0, 0.06, 1.8, body)
        put(bu, g + base + 7.6, g + base + 8.2, 5.6, 0.06, 2.0, trim)
        lit = (seed + i) % 3 == 0
        put(bu, g + base + 2.6, g + base + 6.8, 3.6, 1.8, 1.92, "#ffe0a0" if lit else "#3a4a5a",
            material="neon" if lit else "glass", collide=False)
        k = 1
        while g + base + k * 7.0 + 6.0 < EDGE_TOP - 4.0:
            fy = g + base + k * 7.0
            for wu in (du, bu):
                lit = (seed + i + k + int(wu)) % 4 == 0
                put(wu, fy + 1.6, fy + 5.8, 2.8, 0.06, 0.14, "#ffe8c0" if lit else "#3a4a5a",
                    material="neon" if lit else "glass", collide=False)
            put(u, fy - 0.2, fy + 0.2, w - 0.6, 0.06, 0.14, trim, collide=False)
            k += 1
        put(u, EDGE_TOP - 4.0, EDGE_TOP - 3.0, w - 0.2, 0.0, 0.8, trim, collide=False)
        # the gable over the top of the wall
        for k, (wd, hh) in enumerate(((w - 1.0, 2.0), (w * 0.62, 2.0), (w * 0.3, 2.0))):
            put(u, EDGE_TOP + k * 2.0, EDGE_TOP + k * 2.0 + hh, wd, -6.0, -0.4, "#5a5a62", collide=False)


def _edges(b: ArenaArea, rng: random.Random) -> None:
    """The edge of the place: the houses climbing the hill either side (the
    walls, solid, as thick as the margin), the hilltop's along the top, the
    pier sheds along the bottom; the city beyond, the white tower on the
    next hill."""
    hx, hz, m = HALF[0], HALF[1], b.margin
    for sgn in (-1.0, 1.0):
        b.box([sgn * (hx + m / 2.0), EDGE_TOP / 2.0, (-hz - m + PIERS) / 2.0], [m, EDGE_TOP, PIERS + hz + m],
              "#d8d0c0")
    b.box([0.0, EDGE_TOP / 2.0, -hz - m / 2.0], [2 * hx, EDGE_TOP, m], "#d8d0c0")
    bands = [(UPPER, -hz, UPPER_EDGE), (PLATEAU, UPPER_EDGE, 40.0)] + [(y, z0, z1) for y, z0, z1 in STEPS] + \
        [(WATERFRONT, 85.0, PIERS)]
    for k, (y, z0, z1) in enumerate(bands):
        if z1 - z0 < 10.0:
            continue
        _lady_fronts(b, "x+", -hx, z0 + 0.4, z1 - 0.4, y, 2 * k)
        _lady_fronts(b, "x-", hx, z0 + 0.4, z1 - 0.4, y, 2 * k + 1)
    _lady_fronts(b, "z+", -hz, -hx + 1.0, hx - 1.0, UPPER, 5)
    # the city round about: roofs in rows climbing away, the white tower
    cols = ["#e8d0c0", "#d0e0e8", "#f0e0b0", "#e0c8d8", "#d8e8c8", "#f4f0e8"]
    for side in (-1.0, 1.0):
        for k in range(10):
            z = -hz + 20.0 + k * 30.0
            for ring in range(2):
                x = side * (hx + m + 20.0 + ring * 40.0 + rng.uniform(0, 8))
                h = EDGE_TOP + 6.0 + ring * 10.0 - k * 2.0 + rng.uniform(-3, 3)
                b.box([x, h / 2.0 - 1.4, z], [30.0, h + 2.8, 26.0], rng.choice(cols), collide=False)
                b.box([x, h + 2.0, z], [26.0, 4.0, 22.0], "#5a5a62", collide=False)
    for k in range(9):
        x = -hx + 20.0 + k * 40.0
        h = EDGE_TOP + 14.0 + rng.uniform(0, 10)
        b.box([x, h / 2.0 - 1.4, -hz - m - 26.0], [36.0, h + 2.8, 30.0], rng.choice(cols), collide=False)
        b.box([x, h + 2.0, -hz - m - 26.0], [32.0, 4.0, 26.0], "#5a5a62", collide=False)
    tx, tz = 40.0, -330.0
    b.sphere([tx, -20.0, tz], [260.0, 150.0, 200.0], "#5a8a4a", collide=False)
    b.cyl([tx, 80.0, tz], [16.0, 60.0, 16.0], "#f4f0e8", collide=False)
    b.cyl([tx, 112.0, tz], [18.0, 4.0, 18.0], "#e8e4dc", collide=False)
    skirt_ring(b, "#6a6a64")


# ================================================================ moving things
def engine_route() -> List[Tuple[float, float, float]]:
    """The call's route: out of the middle bay, down the hill street, round
    the turning circle and back up into the bay."""
    down = [(0.0, F1, ENGINE_HOME[1]), (0.0, F1, IZ1 - 1.0), (0.0, PLATEAU, Z1 + 2.0), (0.0, PLATEAU, 39.0),
            (0.0, 6.0, 41.0), (0.0, 6.0, 54.0), (0.0, 4.0, 56.0), (0.0, 4.0, 69.0), (0.0, 2.0, 71.0),
            (0.0, 2.0, 84.0), (0.0, WATERFRONT, 86.0), (0.0, WATERFRONT, 100.0)]
    cx, cz = CIRCLE
    r = 15.0
    ring = []
    for k in range(13):
        a = -math.pi / 2.0 + k * math.pi * 2.0 / 12.0
        ring.append((cx + math.cos(a) * r, WATERFRONT, cz + math.sin(a) * r))
    back = list(reversed(down))
    return down + ring + back


def _rigs(b: ArenaArea) -> None:
    rig(b, "pp_weather", 0.0, 0.0, 0.0, weather="leaves", wind=[0.8, 0.4])
    rig(b, "pp_clouds", 0.0, 0.0, 0.0, n=12, span=800.0, h=190.0, colour="#f4f8fc", a=0.8, speed=9.0)
    rig(b, "pp_birds", 0.0, 50.0, 120.0, bird="gull", n=8, r=60.0, speed=0.35)
    rig(b, "pp_birds", -60.0, 60.0, -40.0, bird="gull", n=5, r=40.0, speed=0.45)
    rig(b, "pp_flag", 40.0, ROOF + 15.0, 14.0, colours=["#c8241e", "#f4f4f4", "#2a4a8a"], w=6.0, h=4.0)
    for x in (-118.0, -102.0):
        rig(b, "pp_flag", x, PLATEAU + 15.0, -18.0, colours=["#c8241e", "#f4ecd8"], w=4.0, h=2.6)
    rig(b, "pp_smoke", -28.0, ROOF + 3.6, -24.0, colour="#d8d8d8", n=6, rise=2.0, size=1.6, a=0.35)
    # the crew at the trucks' sides: washing the ladder truck's cab, polishing
    # the rescue truck's chrome lockers (wash_p and polish_p are on each
    # truck's centre line, level with the panel worked on), coiling hose
    rig(b, "fire_crew", 0.0, F1, 0.0, wash_p=(-24.0, F1, -2.0), polish_p=(24.0, F1, -7.8), coil_p=(10.0, F1, -24.0))
    for x, z in POLES:
        rig(b, "fire_pole", x, F1, z, top=C2 - F1)
    rig(b, "fire_dog", 8.0, F1, 12.0)
    rig(b, "fire_cook", 55.5, F1, IZ0 + PAINT + 5.4, yaw=math.pi)
    rig(b, "fire_mess", 48.0, F1, -29.0)
    rig(b, "fire_watch", 54.5, F1, 2.0, yaw=math.pi)
    rig(b, "fire_rec", -18.0, F2, 6.0)
    rig(b, "fire_bunks", 0.0, F2, -20.0, beds_xz=[[-26.0, IZ0 + PAINT + 3.7, 0.0], [-2.0, IZ0 + PAINT + 3.7, 0.0],
                                                   [31.0, ZR - P / 2.0 - PAINT - 3.7, math.pi]])
    rig(b, "fire_gym", -48.0, F2, -29.0)
    rig(b, "fire_hoses", (TOWER[0] + TOWER[1]) / 2.0, TOWER_TOP - 4.0, (TOWER[2] + TOWER[3]) / 2.0)
    rig(b, "fire_bell", 0.0, ROOF + 7.6, -20.0)
    rig(b, "fire_siren", 30.0, ROOF + 0.0, -36.0)
    rig(b, "fire_beacons", 0.0, C1 - 0.4, 0.0, spots_xz=[[-24.0, -30.0], [24.0, -30.0], [-24.0, 10.0], [24.0, 10.0]])
    rig(b, "fire_deli", 82.0, PLATEAU + 0.6, -3.0)
    cable = [((CABLE_X[0] + CABLE_X[1]) / 2.0, WATERFRONT, TURNTABLE[1]),
             ((CABLE_X[0] + CABLE_X[1]) / 2.0, WATERFRONT, 86.0), ((CABLE_X[0] + CABLE_X[1]) / 2.0, 2.0, 84.0),
             ((CABLE_X[0] + CABLE_X[1]) / 2.0, 2.0, 71.0), ((CABLE_X[0] + CABLE_X[1]) / 2.0, 4.0, 69.0),
             ((CABLE_X[0] + CABLE_X[1]) / 2.0, 4.0, 56.0), ((CABLE_X[0] + CABLE_X[1]) / 2.0, 6.0, 54.0),
             ((CABLE_X[0] + CABLE_X[1]) / 2.0, 6.0, 41.0), ((CABLE_X[0] + CABLE_X[1]) / 2.0, PLATEAU, 39.0),
             ((CABLE_X[0] + CABLE_X[1]) / 2.0, PLATEAU, -51.0), ((CABLE_X[0] + CABLE_X[1]) / 2.0, UPPER, -60.0),
             ((CABLE_X[0] + CABLE_X[1]) / 2.0, UPPER, -140.0)]
    rig(b, "fire_cablecar", cable[0][0], cable[0][1], cable[0][2], route_path=cable, stop_p=(116.0, WATERFRONT, 104.0))
    rig(b, "fire_kids", -70.0, WATERFRONT, 118.0)
    rig(b, "fire_hoops", (COURT[0] + COURT[1]) / 2.0, UPPER, COURT[2] + 10.0)
    rig(b, "fire_drill", (DRILL[0] + DRILL[1]) / 2.0, UPPER, (DRILL[2] + DRILL[3]) / 2.0, half=11.0, top=30.0)
    rig(b, "fire_kitten", -140.0, PLATEAU, -50.0)
    rig(b, "fire_sailboats", 0.0, -0.3, 300.0, n=7)
    rig(b, "fire_bridge", -260.0, 27.6, 420.0, span=400.0)
    rig(b, "fire_seals", 90.0, -0.3, 190.0)


# ================================================================ the meta
def _meta(b: ArenaArea) -> None:
    spots = Spots(b)
    for x, z in ((-24.0, 30.0), (24.0, 30.0), (-50.0, 30.0), (50.0, 30.0), (-80.0, 34.0), (80.0, 34.0),
                 (-110.0, 30.0), (110.0, 30.0), (-90.0, 0.0), (140.0, 0.0), (-140.0, 12.0), (-60.0, 36.0),
                 (60.0, 36.0), (-40.0, -50.0), (40.0, -56.0), (130.0, -20.0)):
        b.team_spawn("props", x, None, z, yaw=math.pi)
    for x in (102.0, 108.0, 122.0, 128.0):
        for z in (-130.0, -122.0, -114.0):
            b.team_spawn("hunters", x, UPPER + 0.6, z, yaw=0.0)
    b.mark("pen", 115.0, UPPER + 0.6, -122.0, r=14.0)
    hides = [
        # the bay, the watch room, the kitchen, the museum, the gear room
        (F1, -32.0, 8.0), (F1, -14.0, -30.0), (F1, 32.0, -30.0), (F1, 14.0, 6.0), (F1, -16.0, 16.0),
        (F1, 32.0, 14.0), (F1, -30.0, -36.0), (F1, 40.0, 14.0), (F1, 56.0, 10.0), (F1, 40.0, -10.0),
        (F1, 56.0, -24.0), (F1, 40.0, -36.0), (F1, -40.0, 16.0), (F1, -56.0, 6.0), (F1, -54.0, -12.0),
        (F1, -40.0, -30.0), (F1, -52.0, -50.0),
        # upstairs
        (F2, -14.0, -20.0), (F2, 20.0, -24.0), (F2, -32.0, -30.0), (F2, 4.0, -14.0), (F2, -30.0, 14.0),
        (F2, 28.0, 8.0), (F2, 12.0, 14.0), (F2, 40.0, 4.0), (F2, 56.0, 14.0), (F2, 40.0, -30.0),
        (F2, 56.0, -12.0), (F2, -42.0, -12.0), (F2, -56.0, -36.0), (F2, -44.0, 6.0), (F2, -40.0, 14.0),
        # the roof, the drill tower, the deli
        (ROOF, -40.0, -20.0), (ROOF, 20.0, -10.0), (ROOF, 50.0, 0.0), (UPPER + 30.0, -110.0, -120.0),
        (PLATEAU + 0.6, 100.0, -26.0), (PLATEAU + 0.6, 78.0, -14.0), (PLATEAU + 0.6, 104.0, 4.0),
        # outside: the yard, the memorial, the apron's edges, the hill, the waterfront, the upper yard
        (PLATEAU, -14.0, -54.0), (PLATEAU, 30.0, -46.0), (PLATEAU, -100.0, -2.0), (PLATEAU, -124.0, -30.0),
        (PLATEAU, -46.0, 34.0), (PLATEAU, 46.0, 34.0), (PLATEAU, 150.0, -10.0), (PLATEAU, 66.0, -40.0),
        (6.0, -24.0, 52.0), (6.0, 62.0, 52.0), (4.0, -62.0, 67.0), (4.0, 24.0, 66.0), (2.0, -120.0, 80.0),
        (2.0, 120.0, 80.0), (WATERFRONT, -50.0, 112.0), (WATERFRONT, 56.0, 122.0), (WATERFRONT, -100.0, 136.0),
        (WATERFRONT, 140.0, 112.0), (WATERFRONT, -146.0, 104.0), (WATERFRONT, 26.0, 106.0),
        (UPPER, -40.0, -130.0), (UPPER, -96.0, -100.0), (UPPER, 60.0, -96.0), (UPPER, 140.0, -80.0),
        (UPPER, -150.0, -120.0), (UPPER, -6.0, -120.0), (UPPER + 0.6, 128.0, -132.0),
    ]
    for level, x, z in hides:
        spots.mark("hide", level, x, z)
    searches = [
        (F1, 0.0, 10.0, "the apparatus bay"), (F1, 47.0, 8.0, "the watch room"), (F1, 46.0, -18.0, "the mess"),
        (F1, -47.0, 8.0, "the museum"), (F1, -47.0, -24.0, "the gear room"), (F1, -52.0, -48.0, "the hose tower"),
        (F2, -10.0, -20.0, "the bunk room"), (F2, 0.0, 8.0, "the rec room"), (F2, 47.0, 10.0, "the captain's office"),
        (F2, 47.0, -14.0, "the locker room"), (F2, -47.0, -22.0, "the gym"), (F2, -46.0, 8.0, "the store"),
        (ROOF, 0.0, -10.0, "the roof"), (PLATEAU + 0.6, 92.0, -16.0, "the deli"),
        (PLATEAU, 0.0, 30.0, "the apron"), (PLATEAU, 0.0, -50.0, "the yard"), (PLATEAU, -110.0, 4.0, "the memorial"),
        (6.0, 0.0, 48.0, "the hill"), (WATERFRONT, 0.0, 104.0, "the turning circle"),
        (WATERFRONT, -60.0, 110.0, "the waterfront"), (WATERFRONT, 110.0, 118.0, "the cable car turntable"),
        (UPPER, -96.0, -110.0, "the drill tower"), (UPPER, 53.0, -112.0, "the basketball court"),
        (UPPER, -30.0, -128.0, "the vegetable garden"),
    ]
    for level, x, z, name in searches:
        spots.mark("search", level, x, z, name=name)
        b.landmark(x, z, name)
    b.landmark(115.0, -122.0, "the drill house")
    b.camera(0.0, 34.0, 96.0, 0.0, 14.0, 10.0)
    b.camera(20.0, F1 + 8.0, 16.0, -10.0, F1 + 3.0, -20.0)
    b.camera(-80.0, 30.0, 140.0, 0.0, 8.0, 40.0)
    b.extra.update({"accent": "#e8402a", "twist": "engine", "pen_key": "pen", "round_seconds": 250.0,
                    "engine_route": [b.at(*pt) for pt in engine_route()], "engine_group": "engine"})
    if spots.dropped:
        b.extra["dropped_spots"] = [list(d) for d in spots.dropped]


def build(b: ArenaArea) -> None:
    rng = random.Random(9119)
    ground(b, GROUND, soil="#5a4a38", material="")
    s = Surfaces(b)
    _ground(b, s)
    _edges(b, rng)
    _rails(b)
    _stairs_up(b)
    _shell(b)
    _inside_walls(b)
    _paint(b)
    _stairs(b)
    _lights(b)
    _bay(b)
    _watch(b)
    _kitchen(b)
    _museum(b)
    _gear(b)
    _bunks(b)
    _rec(b)
    _office(b)
    _lockers(b)
    _gym(b)
    _store(b)
    _roof(b)
    _tower(b)
    _plateau(b, rng)
    _deli(b)
    _hill(b, rng)
    _waterfront(b, rng)
    _piers(b, rng)
    _drill_tower(b)
    _pen(b)
    _court_and_garden(b)
    _smokehouse(b)
    _plateau_more(b)
    _props_more(b)
    _rigs(b)
    _meta(b)
    cat.finish(b, "fire_helmet")


# ================================================================ more of it
def _smokehouse(b: ArenaArea) -> None:
    """The burn building in the upper yard: a concrete box sooted round its
    window and door, where the crews practise in smoke -- open, so you can
    hide in it."""
    x0, x1, z0, z1 = -64.0, -40.0, -108.0, -88.0
    g = UPPER
    top = g + 14.0
    wall_with(b, "z", x0 + 0.6, 1.2, z0, z1, g, top, "#a8a49c", (), [(-102.0, -96.0, g + 5.0, g + 10.0)],
              frame="#3a3a3a", out=-1, glass=False)
    wall_with(b, "z", x1 - 0.6, 1.2, z0, z1, g, top, "#a8a49c", [(-102.0, -94.0, 0.0, g + 9.0)], (),
              frame="#3a3a3a", out=1)
    wall_with(b, "x", z0 + 0.6, 1.2, x0 + 1.2, x1 - 1.2, g, top, "#a8a49c", (), (), out=-1)
    wall_with(b, "x", z1 - 0.6, 1.2, x0 + 1.2, x1 - 1.2, g, top, "#a8a49c", (),
              [(-58.0, -50.0, g + 5.0, g + 10.0)], frame="#3a3a3a", out=1, glass=False)
    slab(b, rect(x0 - 0.4, x1 + 0.4, z0 - 0.4, z1 + 0.4), top + 1.0, 1.0, "#8a8680")
    for x, z, w, d in ((x1 + 0.08, -98.0, 0.12, 12.0), (-54.0, z1 + 0.08, 12.0, 0.12), (x0 - 0.08, -99.0, 0.12, 10.0)):
        b.box([x, g + 12.0, z], [w, 4.0, d], "#3a3634", collide=False)
    for x, z, k in ((-60.0, -104.0, "air_tank"), (-46.0, -104.0, "spare_tyre"), (-60.0, -92.0, "box_pallet"),
                    (-52.0, -100.0, "fuel_can")):
        place(b, k, x, z, g)


def _plateau_more(b: ArenaArea) -> None:
    """The deli's tables on its pavement, a playground by the memorial, a
    hose drying rack, the crew's car park behind the deli."""
    g = PLATEAU
    for i, x in enumerate((80.0, 90.0, 100.0)):
        stamp(b, [C(0.0, 0.0, 0.0, 1.2, 0.2, 1.2, IRON, m="metal"), C(0.0, 0.2, 0.0, 0.3, 2.6, 0.3, IRON, m="metal"),
                  C(0.0, 2.8, 0.0, 3.2, 0.2, 3.2, "#f4f0e8")], x, 18.0, g)
        place(b, ["soda_bottle", "coffee_pot", "pie"][i], x + 0.5, 18.0, g + 3.0)
        for dz, q in ((-2.8, 0), (2.8, 2)):
            place(b, "bistro_chair", x, 18.0 + dz, g, q)
    # the playground: swings, a slide, a sandpit
    px, pz = -100.0, 24.0
    for dx in (-5.0, 5.0):
        for dz in (-1.5, 1.5):
            b.box([px + dx, g + 4.5, pz + dz], [0.4, 9.0, 0.4], "#c8241e", material="metal")
    b.box([px, g + 9.2, pz], [10.8, 0.4, 3.4], "#c8241e", material="metal")
    for dx in (-2.4, 2.4):
        b.box([px + dx, g + 5.0, pz], [0.1, 8.0, 0.1], "#3a3a3a", collide=False)
        b.box([px + dx, g + 1.0, pz], [1.6, 0.2, 0.8], "#2a4a8a")
    sx, sz = -126.0, 24.0
    flight(b, "z", sz - 6.0, sz, sx - 1.5, sx + 1.5, g, g + 6.0, "#f2c230", fill=g, rise=1.5)
    b.box([sx, g + 3.0, sz + 1.5], [3.0, 6.0, 3.0], "#f2c230")
    b.box([sx, g + 3.0, sz + 7.0], [3.0, 0.4, 8.0], "#3ab0e8", r=[-0.6, 0.0, 0.0], collide=False)
    b.box([-112.0, g + 0.2, 36.0], [10.0, 0.4, 6.0], "#e8d8a8", collide=False)
    # a rack where the hoses hang to dry
    for x in (-36.0, -20.0):
        b.box([x, g + 6.0, -55.0], [0.5, 12.0, 0.5], IRON, material="metal")
    b.box([-28.0, g + 12.2, -55.0], [16.5, 0.4, 0.5], IRON, material="metal")
    for k in range(5):
        b.box([-34.0 + k * 3.0, g + 8.0, -55.0], [0.6, 8.0, 0.3], "#e8dcc0", collide=False)
    for x, z, k, q in ((70.0, -10.0, "bin", 0), (110.0, 14.0, "flower_pot", 0), (112.0, -34.0, "bin", 0),
                       (70.0, 10.0, "hydrant", 0), (-70.0, -30.0, "bin", 0), (-90.0, 30.0, "beach_ball", 0),
                       (-120.0, 34.0, "teddy_bear", 0), (-70.0, 10.0, "flower_pot", 0), (138.0, -30.0, "hydrant", 0),
                       (150.0, 36.0, "traffic_cone", 0), (-150.0, 36.0, "bin", 0), (96.0, -46.0, "box_pallet", 1)):
        place(b, k, x, z, g, q)
    car(b, 84.0, -46.0, "x", colour="#2a6a4a", length=11.0, y=g)
    car(b, 140.0, -40.0, "z", colour="#c8c0a8", length=11.0, y=g)


def _props_more(b: ArenaArea) -> None:
    """Everything else a busy station keeps about the place."""
    y = F1
    for x, z, k, q in (
            # the bay
            (-10.0, 16.6, "wet_floor", 0), (20.0, 16.6, "bin", 0), (-34.2, -12.0, "fire_extinguisher", 1),
            (34.2, -12.0, "fire_extinguisher", 3), (-14.0, -36.4, "toolbox", 0), (-30.0, -36.4, "fuel_can", 0),
            (-34.0, 6.0, "hose_reel", 1), (14.0, -36.4, "pedal_bin", 0),
            # the watch room
            (37.4, 8.0, "umbrella_stand", 0), (57.4, 17.0, "potted_plant", 0), (44.0, 0.0, "bin", 0),
            # the kitchen
            (37.2, -36.6, "cookie_jar", 0), (57.6, -10.0, "wet_floor", 0), (38.0, -16.0, "pedal_bin", 0),
            # the museum and the gear room
            (-56.6, 17.0, "fire_bell", 0), (-38.6, 6.0, "fire_extinguisher", 3), (-56.6, -24.0, "fire_boots", 1),
            (-44.0, -36.4, "fire_helmet", 0), (-56.6, -10.0, "air_tank", 0)):
        place(b, k, x, z, y, q)
    for x, k in ((37.6, "teapot"), (42.8, "cereal_box")):
        place(b, k, x, IZ0 + PAINT + 1.7, y + fx.COUNTER_TOP)
    y = F2
    for x, z, k, q in (
            # the bunks
            (-32.6, -26.4, "fire_boots", 0), (2.6, -26.0, "teddy_bear", 0), (-16.6, -30.0, "laundry_basket", 0),
            (24.0, -10.4, "fire_boots", 0), (-4.0, -10.4, "radio", 0),
            # the rec room
            (-32.0, 0.0, "floor_lamp", 0), (32.0, 8.0, "potted_plant", 0), (-6.0, 16.4, "book_stack", 0),
            (16.0, 16.4, "board_games", 0),
            # the office, the lockers, the gym, the store
            (38.6, 10.0, "fire_axe", 1), (56.6, -36.6, "toilet_rolls", 0), (38.4, -36.6, "wet_floor", 0),
            (-38.4, -36.4, "water_cooler", 0), (-56.6, 16.4, "fuel_can", 0)):
        place(b, k, x, z, y, q)
