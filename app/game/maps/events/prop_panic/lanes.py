"""Lucky Strike Lanes -- a 1950s googie bowling alley out on the desert
highway at night: ten lanes under a boomerang roof, the pinsetters behind
the masking, the shoe counter, the ball racks and the snack bar on the
concourse, the Atomic Lounge on the mezzanine, Lucky's Diner next door,
the car park with its tail-finned cars and the great starburst sign, a
gas station, crazy golf round a fibreglass dinosaur.

Plan (north is -z)::

    z -120  service yard (dumpsters, a delivery truck)
    z  -76  +------- the pinsetters (a catwalk behind them) -------+
    z  -58  |  masking: a door at each side                        |
            |  TEN LANES (pin decks, the pit, gutters, cappings)   |  LUCKY'S
    z   -2  |  the approach (ball returns)                         |  DINER
    z    6  |  the settees (up a step), the overhead scores        |
    z   16  |  the concourse: ball racks; under the mezzanine the  |
            |  shoe counter, the pro shop, the snack bar, lockers, |
            |  restrooms -- the Atomic Lounge and the party room   |
    z   40  +------------- the entrance --------------------------+
            the car park, the sign, the gas station; crazy golf to the west

The twist is cosmic bowling (the rules' ``cosmic``): the house lights go
down and the blacklights come on, and a hider that moves leaves a trail of
glowing footprints.
"""
from __future__ import annotations

import math
import random
from typing import List, Sequence, Tuple

from ..kit import ArenaArea, carve, flight, ground, letters, perimeter, plate, rect, sign_decal, slab, wall_sign
from . import catalogue as cat
from . import furniture as fx
from .catalogue import B, C, K, M, R, S, place, stamp
from .grounds import Spots, flat, rail, rig, skirt_ring, wall_with
from .rooms import PAINT, covering, paint, pen_door, tiled

HALF = (140.0, 120.0)
SKY = {"top": "#0a0a26", "horizon": "#4a2a5a", "sun": [-0.4, 0.25, 0.85], "clouds": 0.12, "tint": "#ffd0a0"}
AMBIENT = "#9a90c0"
GROUND = "#c8a878"
FOG = 900.0

# ---------------------------------------------------------------- palette
TURQ = "#2ac8c0"
CORAL = "#f0705a"
MUSTARD = "#f2c230"
CREAM = "#f4ecd8"
PINKY = "#f07aa8"
BOOM = "#3a2a6a"           # the night-purple of the lounge
MAPLE = "#e0c08a"          # the lanes
CHROME = "#d8dce2"
ASPHALT = "#3a3a40"
NEONS = ["#ff4ad8", "#4af0ff", "#7aff4a", "#ffd23a", "#ff8a3a"]

# ---------------------------------------------------------------- the plan
T, P = 1.2, 0.6
X0, X1, Z0, Z1 = -80.0, 80.0, -76.0, 40.0
IX0, IX1, IZ0, IZ1 = X0 + T, X1 - T, Z0 + T, Z1 - T
F = 1.2                    # the hall's floor
UP = 2.0                   # the settees and the concourse, a step up
MEZZ = 14.0                # the mezzanine
MEZZ_Z = 20.0              # its front edge
CEIL = 26.0                # the hall's ceiling
ROOF = 27.0
MASK_Z = -58.0             # the masking wall, the pinsetters behind it
PIT = (-58.0 + P / 2.0, -56.0)
LANES = [-45.0 + 10.0 * k for k in range(10)]
LANE_Z = (-56.0, -2.0)     # pin deck to foul line
SETTEE_Z = 6.0
DINER = rect(80.0, 130.0, -40.0, 20.0)
DINER_F, DINER_C = 1.2, 14.0
GOLF = rect(-132.0, -88.0, -104.0, 28.0)
CANOPY = (110.0, 76.0)     # the gas station
SIGN = (-34.0, 72.0)       # the starburst sign
STAIRS = [("z", 38.5, 22.0, IX0 + PAINT, IX0 + PAINT + 6.0, UP, MEZZ),
          ("z", 38.5, 22.0, 33.6, 39.6, UP, MEZZ)]
PEN = rect(40.3, IX1, MEZZ_Z, IZ1)
PEN_DOOR = (26.0, 32.0)


def car(colour: str, fin: str = CHROME) -> List[cat.Part]:
    """A tail-finned 1950s car, nose to +z."""
    return [B(0.0, 0.6, 0.0, 5.2, 1.8, 12.0, colour), B(0.0, 2.4, -0.6, 4.6, 1.6, 6.0, colour),
            B(0.0, 2.6, -0.6, 4.7, 1.2, 5.6, "#9ad0f0", m="glass", a=0.6),
            B(-2.0, 2.4, -5.4, 0.6, 1.4, 1.8, colour), B(2.0, 2.4, -5.4, 0.6, 1.4, 1.8, colour),
            B(-2.0, 1.6, -6.05, 0.6, 0.5, 0.1, "#ff3a2a", m="neon"), B(2.0, 1.6, -6.05, 0.6, 0.5, 0.1, "#ff3a2a", m="neon"),
            B(0.0, 0.8, 6.05, 5.4, 0.6, 0.2, fin, m="metal"), B(0.0, 0.8, -6.05, 5.4, 0.6, 0.2, fin, m="metal"),
            B(-1.8, 1.5, 6.05, 0.8, 0.5, 0.1, "#fff4c0", m="neon"), B(1.8, 1.5, 6.05, 0.8, 0.5, 0.1, "#fff4c0", m="neon"),
            M("disc", -2.6, 0.0, 3.6, 1.4, 1.4, 0.5, "#1a1a1a", turn=1), M("disc", 2.6, 0.0, 3.6, 1.4, 1.4, 0.5, "#1a1a1a", turn=1),
            M("disc", -2.6, 0.0, -3.6, 1.4, 1.4, 0.5, "#1a1a1a", turn=1), M("disc", 2.6, 0.0, -3.6, 1.4, 1.4, 0.5, "#1a1a1a", turn=1),
            B(0.0, 1.3, 0.0, 5.3, 0.2, 10.0, fin, m="metal")]


def settee(colour: str, w: float = 8.0) -> List[cat.Part]:
    """A curved bowlers' settee (drawn facing +z... the lanes are -z, so it
    goes in turned)."""
    return [B(0.0, 0.0, 0.0, w, 1.4, 2.6, colour), R(0.0, 1.4, -1.0, w, 2.0, 0.6, colour),
            B(-w / 2.0 + 0.3, 1.4, 0.0, 0.6, 0.8, 2.6, colour), B(w / 2.0 - 0.3, 1.4, 0.0, 0.6, 0.8, 2.6, colour),
            B(0.0, 0.0, 0.0, w - 0.4, 0.3, 2.7, CHROME, m="metal")]


def booth(colour: str, table: str = CREAM) -> List[cat.Part]:
    """A diner booth: two benches either side of a table, high backs."""
    return [B(0.0, 0.0, -2.6, 6.0, 1.6, 2.0, colour), B(0.0, 1.6, -3.4, 6.0, 2.6, 0.5, colour),
            B(0.0, 0.0, 2.6, 6.0, 1.6, 2.0, colour), B(0.0, 1.6, 3.4, 6.0, 2.6, 0.5, colour),
            B(0.0, 0.0, 0.0, 0.6, 2.8, 0.6, CHROME, m="metal"), B(0.0, 2.8, 0.0, 6.0, 0.3, 2.6, table)]


def canopy(w: float, d: float, h: float, colour: str, post: str = CHROME, top: str = "") -> List[cat.Part]:
    parts = [B(0.0, h, 0.0, w, 0.6, d, colour)]
    if top:
        parts.append(B(0.0, h + 0.6, 0.0, w - 1.0, 0.3, d - 1.0, top))
    for sx in (-1, 1):
        for sz in (-1, 1):
            parts.append(C(sx * (w / 2.0 - 0.5), 0.0, sz * (d / 2.0 - 0.5), 0.5, h, 0.5, post, m="metal"))
    return parts


def stool(colour: str) -> List[cat.Part]:
    return [C(0.0, 0.0, 0.0, 1.2, 0.2, 1.2, CHROME, m="metal"), C(0.0, 0.2, 0.0, 0.3, 2.2, 0.3, CHROME, m="metal"),
            C(0.0, 2.4, 0.0, 1.5, 0.5, 1.5, colour)]


# ================================================================ the ground
def _ground(b: ArenaArea, rng: random.Random) -> None:
    """Desert sand, the car park's asphalt, the edge of the world a ring of
    mesas, more of them and the highway beyond."""
    ground(b, GROUND, soil="#8a6a48", material="", holes=[rect(-118.0, -106.0, -66.0, -54.0)])
    perimeter(b, 34.0, "#b8683a", cap="#9a5430", rng=rng, ragged=5.0)
    skirt_ring(b, "#b8986a", reach=650.0)
    b.box([0.0, 0.03, 80.0], [160.0, 0.06, 80.0], ASPHALT, collide=False)
    for k in range(-7, 8):
        b.box([k * 10.0, 0.08, 60.0], [0.4, 0.04, 14.0], CREAM, collide=False)
        b.box([k * 10.0, 0.08, 100.0], [0.4, 0.04, 14.0], CREAM, collide=False)
    b.box([0.0, 0.03, -98.0], [140.0, 0.06, 40.0], "#8a8a84", collide=False)
    # the pond on the golf course
    slab(b, rect(-118.0, -106.0, -66.0, -54.0), -1.4, 4.6, "#2a5a6a")
    b.box([-112.0, -0.4, -60.0], [12.0, 0.1, 12.0], "#4ab0c8", material="glass", alpha=0.7, collide=False)
    # far mesas and the highway out there
    for k in range(14):
        a = k * math.tau / 14.0 + rng.uniform(-0.1, 0.1)
        d = 420.0 + rng.uniform(0, 160)
        h = rng.uniform(40, 110)
        x, z = math.cos(a) * d, math.sin(a) * d
        b.box([x, h / 2.0 - 2.0, z], [rng.uniform(80, 160), h, rng.uniform(60, 120)], rng.choice(("#a85a34", "#b86a3a",
                                                                                                   "#9a4a2a")),
              collide=False)
        b.box([x, h - 0.5, z], [rng.uniform(70, 140), 3.0, rng.uniform(50, 100)], "#c87a44", collide=False)


# ================================================================ the building
def _shell(b: ArenaArea) -> None:
    """The hall's walls, its floors and levels, the boomerang roof."""
    south_doors = [(10.0, 24.0, F, F + 12.0)]
    south_wins = [(-74.0, -56.0, UP + 3.0, UP + 9.0), (-48.0, -28.0, UP + 3.0, UP + 9.0),
                  (30.0, 46.0, UP + 3.0, UP + 9.0), (-74.0, -44.0, MEZZ + 2.0, MEZZ + 9.0),
                  (-20.0, 36.0, MEZZ + 2.0, MEZZ + 9.0), (46.0, 74.0, MEZZ + 2.0, MEZZ + 9.0)]
    east_doors = [(0.0, 8.0, F, F + 10.0)]
    wall_with(b, "z", X0 + T / 2.0, T, Z0, Z1, 0.0, ROOF, CREAM, [(-30.0, -24.0, F, F + 10.0)],
              [(-50.0, -36.0, F + 8.0, F + 16.0), (-10.0, 4.0, F + 8.0, F + 16.0)], frame=TURQ, out=-1)
    wall_with(b, "z", X1 - T / 2.0, T, Z0, Z1, 0.0, ROOF, CREAM, east_doors,
              [(-70.0, -60.0, F + 3.0, F + 9.0), (24.0, 34.0, UP + 3.0, UP + 9.0)], frame=TURQ, out=1)
    wall_with(b, "x", Z0 + T / 2.0, T, IX0, IX1, 0.0, ROOF, CREAM, [(-6.0, 6.0, F, F + 10.0)], (), frame=TURQ,
              out=-1)
    wall_with(b, "x", Z1 - T / 2.0, T, IX0, IX1, 0.0, ROOF, CORAL, south_doors, south_wins, frame=CREAM, out=1)
    # the floors: the hall at F (the pit open), the settees and concourse a
    # step up, the lanes' bed laid over a lower base (the gutters)
    hall = rect(IX0, IX1, IZ0, SETTEE_Z)
    lanes = rect(LANES[0] - 5.0, LANES[-1] + 5.0, LANE_Z[0] + 4.0, LANE_Z[1])
    pit = rect(LANES[0] - 5.0, LANES[-1] + 5.0, PIT[0], PIT[1])
    plate(b, carve(hall, [lanes, pit]), F, F, "#5a2a4a")
    slab(b, lanes, F - 0.4, F - 0.4, "#2a2a30")
    slab(b, rect(IX0, IX1, SETTEE_Z, IZ1), UP, UP, "#3a2a5a")
    for c in LANES:
        slab(b, rect(c - 3.8, c + 3.8, lanes[2], lanes[3]), F, 0.4, MAPLE)
        covering(b, rect(c - 3.8, c + 3.8, lanes[2], lanes[3]), F, MAPLE, "planks")
    for c in LANES[:-1]:
        slab(b, rect(c + 4.6, c + 5.4, lanes[2], lanes[3]), F + 0.5, 0.9, CHROME, material="metal")
    for a, c in ((LANES[0] - 5.0, LANES[0] - 4.4), (LANES[-1] + 4.4, LANES[-1] + 5.0)):
        slab(b, rect(a, c, lanes[2], lanes[3]), F + 0.5, 0.9, CHROME, material="metal")
    # the mezzanine (holes for its stairs), the ceiling, the roof
    holes = [rect(s[3] - PAINT, s[4], s[2], IZ1) for s in STAIRS]
    plate(b, carve(rect(IX0, IX1, MEZZ_Z, IZ1), holes), MEZZ, 0.6, "#3a2a5a")
    slab(b, rect(IX0, IX1, IZ0, IZ1), ROOF, ROOF - CEIL, "#4a3a6a")
    # the boomerang: a great swept canopy over the entrance, the roof's lip
    for k in range(5):
        b.box([17.0 - k * 3.0, ROOF + 1.0 + k * 1.2, Z1 + 9.0 + k * 3.0], [40.0 - k * 5.0, 1.0, 16.0],
              CORAL if k % 2 == 0 else CREAM)
    slab(b, rect(10.0, 24.0, Z1, Z1 + 3.0), 1.0, 1.0, CREAM)
    b.box([17.0, ROOF + 1.1, Z1 + 4.0], [44.0, 1.0, 8.0], CREAM)
    for x in (0.0, 34.0):
        b.box([x, (ROOF + 0.6) / 2.0, Z1 + 7.0], [1.0, ROOF + 0.6, 1.0], CHROME, material="metal")
    slab(b, rect(X0 - 2.0, X1 + 2.0, Z0 - 2.0, Z1 + 2.0), ROOF + 0.6, 0.6, TURQ)


# ================================================================ inside walls
def _walls(b: ArenaArea) -> None:
    """The masking over the pins (a doorway at each side, the lanes' pits
    open under it), the pro shop's glass front, the restrooms, the party
    room (the seekers' pen) on the mezzanine."""
    doors = [(c - 4.0, c + 4.0, 0.0, F + 5.4) for c in LANES] + [(-66.0, -58.0, 0.0, F + 10.0),
                                                                   (58.0, 66.0, 0.0, F + 10.0)]
    wall_with(b, "x", MASK_Z, P, IX0, IX1, 0.0, CEIL, "#2a1a4a", doors, (), frame=TURQ)
    # the masking's murals: a planet and a starburst over every lane, neon
    for k, c in enumerate(LANES):
        col = NEONS[k % len(NEONS)]
        flat(b, c, F + 9.5, MASK_Z + P / 2.0, 7.0, 6.0, "#1a0e30", "", "z+", depth=0.1)
        b.cyl([c - 1.2, F + 9.8, MASK_Z + P / 2.0 + 0.16], [2.6, 0.12, 2.6], col, r=[math.pi / 2.0, 0.0, 0.0],
              material="neon", collide=False)
        b.add("torus", [c - 1.2, F + 9.8, MASK_Z + P / 2.0 + 0.2], [4.2, 0.3, 4.2], NEONS[(k + 2) % 5],
              r=[math.pi / 2.0, 0.0, 0.0], material="neon", collide=False)
        for j in range(4):
            b.box([c + 2.0, F + 9.5, MASK_Z + P / 2.0 + 0.15], [2.6, 0.2, 0.1], NEONS[(k + 1) % 5],
                  material="neon", collide=False, r=[0.0, 0.0, j * math.pi / 4.0])
        letters(b, c, F + 7.6, MASK_Z + P / 2.0 + 0.1, str(k + 1), 1.6, "#1a0e30", "#f4f0e0", facing="z+")
    # the pro shop's glass front, its side walls
    wall_with(b, "x", 24.0, P, -46.0, -26.0, UP, MEZZ - 0.6, CREAM, [(-38.0, -32.0, UP, UP + 9.0)],
              [(-45.0, -39.0, UP + 1.0, UP + 9.0), (-31.0, -27.0, UP + 1.0, UP + 9.0)], frame=CHROME,
              glass_colour="#b8e8f0")
    for x in (-46.0, -26.0):
        wall_with(b, "z", x, P, 24.3, IZ1, UP, MEZZ - 0.6, CREAM, (), (), frame=CHROME)
    # the restrooms under the party room
    wall_with(b, "x", 26.0, P, 58.0, IX1, UP, MEZZ - 0.6, TURQ, [(62.0, 68.0, UP, UP + 9.0)], (), frame=CHROME)
    wall_with(b, "z", 58.0, P, 26.3, IZ1, UP, MEZZ - 0.6, TURQ, (), (), frame=CHROME)
    # the party room: a wall onto the lounge (the pen's door), glass over the lanes
    wall_with(b, "z", 40.0, P, MEZZ_Z, IZ1, MEZZ, CEIL, PINKY, [(PEN_DOOR[0], PEN_DOOR[1], MEZZ, MEZZ + 10.0)],
              (), frame=CHROME)
    wall_with(b, "x", MEZZ_Z + P / 2.0, P, 40.3, IX1, MEZZ, CEIL, PINKY, (),
              [(44.0, 58.0, MEZZ + 3.0, MEZZ + 9.0), (62.0, 76.0, MEZZ + 3.0, MEZZ + 9.0)], frame=CHROME,
              glass_colour="#f8c8e0")
    pen_door(b, "z", 40.0, PEN_DOOR[0], PEN_DOOR[1], MEZZ, MEZZ + 10.0, P, PINKY, decal="panels")
    wall_sign(b, 40.0 - 0.65, MEZZ + 11.4, (PEN_DOOR[0] + PEN_DOOR[1]) / 2.0, 10.0, 1.6,
              sign_decal("PARTY ROOM", PINKY, "#ffffff", 6.0), "x-", PINKY)


def _paint(b: ArenaArea) -> None:
    """The hall's walls: dusk purple below, a mural band of cosmic neon."""
    paint(b, "z", IX0, 1, IZ0, IZ1, F, CEIL, "#4a2a6a",
          [(-30.5, -23.5, F - 1.0, F + 10.5), (-50.0, -36.0, F + 8.0, F + 16.0), (-10.0, 4.0, F + 8.0, F + 16.0)])
    paint(b, "z", IX1, -1, IZ0, IZ1, F, CEIL, "#4a2a6a",
          [(-0.5, 8.5, F - 1.0, F + 10.5), (-70.0, -60.0, F + 3.0, F + 9.0), (24.0, 34.0, UP + 3.0, UP + 9.0)])
    for k in range(9):
        z = -54.0 + k * 7.0
        for x, facing in ((IX0 + PAINT, "x+"), (IX1 - PAINT, "x-")):
            col = NEONS[k % 5]
            flat(b, x, 18.0 + (k % 3) * 2.0, z, 3.0, 0.4, col, "", facing, depth=0.1, collide=False)


# ================================================================ the lanes
def _lanes(b: ArenaArea) -> None:
    """The lanes' furniture: the foul line, the arrows, pins on four of the
    decks (the others the pinsetters' business), the ball returns, the
    settees and score tables, the overhead monitors' frames."""
    zf = LANE_Z[1]
    b.box([0.0, F + 0.06, zf], [100.0, 0.06, 0.4], "#ff3a3a", material="neon", collide=False)
    for k, c in enumerate(LANES):
        col = NEONS[k % 5]
        for j, dx in enumerate((-2.4, -1.2, 0.0, 1.2, 2.4)):
            b.box([c + dx, F + 0.06, zf - 15.0 - abs(dx) * 1.2], [0.5, 0.05, 0.9], col, material="neon",
                  collide=False)
        for dx in (-2.0, 0.0, 2.0):
            b.cyl([c + dx, F + 0.06, zf - 6.0], [0.3, 0.05, 0.3], col, material="neon", collide=False)
        b.box([c, F + 0.06, LANE_Z[0] + 3.0], [7.0, 0.05, 0.2], col, material="neon", collide=False)
    rack = [(0.0, 0.0), (-0.9, -1.3), (0.9, -1.3), (-1.8, -2.6), (0.0, -2.6), (1.8, -2.6),
            (-2.7, -3.9), (-0.9, -3.9), (0.9, -3.9), (2.7, -3.9)]
    for k in (0, 3, 6, 9):
        for j, (dx, dz) in enumerate(rack):
            if (j + k) % 3 == 2:
                continue
            place(b, "bowling_pin", LANES[k] + dx, -51.6 + dz, F)
    # the ball returns, between each pair of lanes, on the approach
    for x in (-40.0, -20.0, 0.0, 20.0, 40.0):
        stamp(b, [B(0.0, 0.0, 0.0, 2.6, 2.2, 6.0, "#2a2a30", m="metal"), B(0.0, 2.2, 0.0, 2.0, 0.4, 5.6, CHROME, m="metal"),
                  B(0.0, 2.2, 2.4, 2.6, 1.6, 1.2, "#2a2a30", m="metal")], x, 1.2, F)
        place(b, "bowling_ball", x, 0.4, F + 2.6)
    # the settees and score tables, a pair of lanes to a set
    for p, x in enumerate((-40.0, -20.0, 0.0, 20.0, 40.0)):
        col = (TURQ, CORAL, MUSTARD, PINKY, TURQ)[p]
        stamp(b, settee(col, 8.0), x - 5.0, 12.4, UP, 2)
        stamp(b, settee(col, 8.0), x + 5.0, 12.4, UP, 2)
        stamp(b, [C(0.0, 0.0, 0.0, 1.4, 0.3, 1.4, CHROME, m="metal"), C(0.0, 0.3, 0.0, 0.4, 2.4, 0.4, CHROME, m="metal"),
                  B(0.0, 2.7, 0.0, 5.0, 0.3, 2.4, "#2a2a30"), B(0.0, 3.0, -0.6, 2.4, 1.2, 0.3, "#1a1a1a"),
                  B(0.0, 3.2, -0.44, 2.0, 0.8, 0.02, "#4af0ff", m="neon")], x, 8.6, UP)
        for dx in (-7.0, 7.0):
            b.box([x + dx, CEIL - 3.0, 2.0], [0.2, 6.0, 0.2], CHROME, material="metal")
        b.box([x, CEIL - 6.6, 2.0], [16.0, 1.2, 0.6], "#2a2a30")
    rng = random.Random(77)
    for p, x in enumerate((-40.0, -20.0, 0.0, 20.0, 40.0)):
        for dx, key in ((-9.0, "ball_bag"), (4.4, "bowling_shoes"), (8.6, "bowling_ball")):
            if rng.random() < 0.8:
                place(b, key, x + dx, 7.4, UP)
    # the step up to the settees, a rail along it with gaps
    for a, c in ((-50.0, -46.0), (-34.0, -26.0), (-14.0, -6.0), (6.0, 14.0), (26.0, 34.0), (46.0, 50.0)):
        rail(b, "x", SETTEE_Z + 0.3, a, c, UP, CHROME, h=2.6, t=0.4)


def _hall(b: ArenaArea) -> None:
    """The hall's ceiling: coloured tubes across it, atomic mobiles hung
    over the lanes; along the side aisles vending machines, benches, a
    wall of fame."""
    for k in range(8):
        z = -50.0 + k * 8.0
        b.box([0.0, CEIL - 0.15, z], [104.0, 0.3, 0.6], NEONS[k % 5], material="neon", collide=False)
    for k, x in enumerate((-36.0, -12.0, 12.0, 36.0)):
        z = -30.0 + (k % 2) * 10.0
        b.cyl([x, CEIL - 2.5, z], [0.2, 5.0, 0.2], CHROME, material="metal")
        b.sphere([x, CEIL - 6.0, z], [3.0, 3.0, 3.0], NEONS[k % 5], material="neon")
        for j in range(3):
            b.add("torus", [x, CEIL - 6.0, z], [9.0, 0.5, 9.0], CHROME, collide=False, material="metal",
                  r=[0.6 + j * 0.9, j * 1.0, 0.3])
    for x, facing in ((IX0 + PAINT, 1), (IX1 - PAINT, 3)):
        for z in (-46.0, -22.0):
            stamp(b, [B(0.0, 0.0, 0.0, 5.0, 8.0, 3.0, "#d8302a" if z < -30 else "#2a5ab0"),
                      B(0.0, 2.6, 1.55, 3.6, 3.8, 0.1, "#cfe8ff", m="glass", a=0.6),
                      B(0.0, 6.6, 1.55, 4.0, 1.0, 0.1, "#ffd23a", m="neon")], x + (1.5 if facing == 1 else -1.5),
                  z, F, facing)
        stamp(b, fx.bench(8.0, wood=CORAL, iron=CHROME), x + (1.4 if facing == 1 else -1.4), -34.0, F, facing)
    for k in range(6):
        z = -48.0 + k * 9.0
        stamp(b, [B(0.0, 0.0, 0.0, 4.0, 5.0, 0.2, "#e0b040"), B(0.0, 0.4, 0.15, 3.4, 4.2, 0.1,
                                                                ("#2a2a6a", "#6a2a2a", "#2a5a3a")[k % 3])],
              IX0 + PAINT + 0.1, z, F + 9.0, 1)
    for x, z, key in ((-74.0, -14.0, "trophy_pin"), (74.0, -10.0, "gumball_machine"), (-56.0, -50.0, "ball_bag"),
                      (56.0, -48.0, "bowling_shoes"), (-74.0, 2.0, "bowling_ball"), (74.0, -50.0, "cactus_pot")):
        place(b, key, x, z, F)


def _machines(b: ArenaArea) -> None:
    """Behind the masking: a pinsetter to each lane, the catwalk behind
    them (somewhere to be under), a workbench, spare pins."""
    for k, c in enumerate(LANES):
        stamp(b, [B(0.0, 0.0, 0.0, 8.0, 0.8, 10.0, "#5a5e68", m="metal"),
                  B(-3.7, 0.8, 0.0, 0.6, 10.0, 10.0, "#8a8e98", m="metal"),
                  B(3.7, 0.8, 0.0, 0.6, 10.0, 10.0, "#8a8e98", m="metal"),
                  B(0.0, 10.8, 0.0, 8.0, 0.6, 10.0, "#5a5e68", m="metal"),
                  C(0.0, 8.0, 1.0, 5.0, 1.2, 5.0, "#c84a2a", m="metal"),
                  B(0.0, 2.4, -3.0, 6.8, 2.4, 3.0, "#3a3a40", m="metal"),
                  B(0.0, 5.0, 4.6, 6.8, 0.4, 0.4, "#f2c230", m="metal")], c, -65.4, F)
    slab(b, rect(-76.0, 60.0, IZ0, -70.8), 8.4, 0.6, "#5a5e68")
    for x in range(-70, 60, 14):
        b.box([float(x), (8.4 - 0.6 + F) / 2.0, -71.2], [0.6, 8.4 - 0.6 - F, 0.6], "#3a3a40", material="metal")
    rail(b, "x", -71.1, -76.0, 59.5, 8.4, "#f2c230", h=3.2, t=0.5)
    flight(b, "x", 72.0, 60.0, IZ0 + PAINT, -70.8, F, 8.4, "#5a5e68", fill=F, rise=1.5)
    stamp(b, fx.table(8.0, 3.6, top="#6a5a4a", legs="#3a3a40"), -70.0, -62.0, F, 1)
    stamp(b, fx.shelf_unit(8.0, 3, d=2.4, colour="#8a8e98"), 70.0, -62.0, F, 3)
    place(b, "toolbox", -70.0, -60.0, F + 3.0)
    for x, z, key in ((-74.0, -68.0, "bowling_pin"), (-60.0, -74.0, "fuel_can"), (-20.0, -73.0, "bowling_pin"),
                      (10.0, -73.0, "step_ladder"), (36.0, -73.0, "box_pallet"), (74.0, -54.0, "bowling_pin"),
                      (-40.0, -73.0, "spare_tyre")):
        place(b, key, x, z, F)
    for z in (-60.0, -64.0):
        place(b, "bowling_pin", 70.0, z, F + fx.shelf_tops(3)[1])


# ================================================================ the concourse
def _concourse(b: ArenaArea) -> None:
    """Up the step from the lanes: ball racks, the shoe counter and its
    cubbies, the pro shop, the snack bar, lockers, the trophy case, the
    restrooms, the stairs up to the mezzanine."""
    y = UP
    for x in (-64.0, -16.0, 16.0, 64.0):
        stamp(b, [B(0.0, 0.0, 0.0, 9.2, 0.6, 1.8, CHROME, m="metal"), B(-4.8, 0.0, 0.0, 0.4, 3.6, 1.8, CHROME, m="metal"),
                  B(4.8, 0.0, 0.0, 0.4, 3.6, 1.8, CHROME, m="metal"), B(0.0, 1.8, 0.0, 9.2, 0.3, 1.8, CHROME, m="metal"),
                  B(0.0, 3.6, 0.0, 10.4, 0.3, 2.0, CHROME, m="metal")], x, 17.6, y)
        for k, dx in enumerate((-3.0, 0.0, 3.0)):
            place(b, "bowling_ball", x + dx, 17.6, y + (2.1 if k != 1 else 3.9))
    for s in STAIRS:
        axis, near, far, lo, hi, y0, y1 = s
        flight(b, axis, near, far, lo, hi, y0, y1, "#3a2a5a", fill=UP, rise=1.5)
    rail(b, "z", -72.45, 22.0, IZ1 - PAINT, MEZZ, CHROME, h=3.2, t=0.5)
    rail(b, "z", 33.25, 22.0, IZ1 - PAINT, MEZZ, CHROME, h=3.2, t=0.5)
    # the shoe counter, its cubbies of shoes
    stamp(b, fx.counter(16.0, 3.0, body=TURQ, top=CREAM, doors=CORAL), -61.0, 30.0, y, 2)
    for x in (-66.0, -56.0):
        stamp(b, fx.shelf_unit(8.0, 3, d=2.4, colour="#8a5a3a", metal=False), x, IZ1 - PAINT - 1.2, y, 2)
        for k, top in enumerate(fx.shelf_tops(3)[1:3]):
            place(b, "bowling_shoes", x + (-1.8 if k else 1.8), IZ1 - PAINT - 1.2, y + top)
    place(b, "bowling_shoes", -58.0, 30.0, y + fx.COUNTER_TOP)
    place(b, "cash_register", -64.0, 30.0, y + fx.COUNTER_TOP)
    wall_sign(b, -61.0, y + 8.0, IZ1 - PAINT - 0.35, 14.0, 1.8, sign_decal("SHOES", TURQ, CREAM, 6.0), "z-", TURQ)
    # the pro shop
    stamp(b, fx.display_case(6.0, 3.0, 3.0), -36.0, 34.0, y)
    stamp(b, fx.table(6.0, 3.0, top=CREAM, legs=CHROME), -40.0, 28.0, y)
    for x, z, key, yy in ((-37.0, 34.0, "trophy_pin", y + 3.06), (-34.0, 34.0, "bowling_ball", y + 3.06),
                          (-41.0, 28.0, "ball_bag", y + 3.0), (-38.5, 28.0, "bowling_shoes", y + 3.0),
                          (-29.0, 37.0, "ball_bag", y), (-44.0, 37.0, "bowling_ball", y)):
        place(b, key, x, z, yy)
    wall_sign(b, -36.0, y + 10.4, 24.0 - 0.65, 14.0, 1.6, sign_decal("PRO SHOP", BOOM, MUSTARD, 6.0), "z-", BOOM)
    # the snack bar
    stamp(b, fx.counter(26.0, 3.0, body=CORAL, top=CHROME, doors=MUSTARD), -6.0, 31.0, y, 2)
    for x in (-16.0, -11.0, -6.0, -1.0, 4.0):
        stamp(b, stool(TURQ), x, 27.4, y)
    stamp(b, [B(0.0, 0.0, 0.0, 6.0, 4.0, 2.4, CHROME, m="metal"), B(0.0, 4.0, 0.0, 5.0, 2.0, 2.0, "#cfe8ff", m="glass", a=0.5),
              B(0.0, 4.1, 0.0, 4.4, 1.0, 1.6, "#f8e0a0")], -14.0, IZ1 - PAINT - 1.2, y, 2)
    stamp(b, [B(0.0, 0.0, 0.0, 6.0, 4.4, 2.4, "#d8302a"), B(0.0, 4.4, 0.0, 6.0, 0.6, 2.4, CHROME, m="metal")],
          2.0, IZ1 - PAINT - 1.2, y, 2)
    flat(b, -6.0, y + 8.6, IZ1 - PAINT, 20.0, 4.0, "#1a1a2a",
         sign_decal("HOT DOGS 25c   SHAKES 30c   FRIES 15c", "#1a1a2a", "#ffd23a", 5.0), "z-", depth=0.12)
    for x, key in ((-14.0, "milkshake"), (-9.0, "burger_basket"), (-3.0, "napkin_holder"), (3.0, "soda_bottle")):
        place(b, key, x, 31.0, y + fx.COUNTER_TOP)
    # lockers, the trophy case, the restrooms
    for x in (27.0, 31.0):
        stamp(b, [B(0.0, 0.0, 0.0, 3.8, 8.0, 2.4, "#4a8ab0", m="metal"), B(0.0, 4.0, 1.21, 3.4, 0.1, 0.02, "#2a2a30")],
              x, IZ1 - PAINT - 1.2, y, 2)
    stamp(b, fx.display_case(10.0, 3.0, 3.2), 50.0, IZ1 - PAINT - 1.6, y, 2)
    for x in (47.0, 50.0, 53.0):
        place(b, "trophy_pin", x, IZ1 - PAINT - 1.6, y + 3.26)
    stamp(b, fx.toilet(), 74.0, 36.6, y, 2)
    stamp(b, fx.basin(), 64.0, 37.0, y, 2)
    # benches, cacti, gumballs, a payphone
    for x in (-48.0, 48.0):
        stamp(b, fx.bench(6.0, wood=CORAL, iron=CHROME), x, 19.0, y, 2)
    for x, z, key in ((-74.0, 18.4, "cactus_pot"), (74.0, 18.4, "cactus_pot"), (-24.0, 18.4, "gumball_machine"),
                      (8.0, 21.0, "gumball_machine"), (36.0, 21.0, "cactus_pot"), (-50.0, 26.0, "ball_bag")):
        place(b, key, x, z, y)
    letters(b, 17.0, y + 11.0, IZ1 - PAINT, "LUCKY STRIKE", 1.6, BOOM, "#ff4ad8", facing="z-")


def _lounge(b: ArenaArea) -> None:
    """The Atomic Lounge on the mezzanine: the bar and its bottles, pool
    tables, the jukebox, lounge pods under hoods, the crooner's stage; the
    rail along the front over the lanes."""
    y = MEZZ
    rail(b, "x", MEZZ_Z + 0.3, IX0 + PAINT, 39.65, y, TURQ, h=2.6, t=0.5)
    stamp(b, fx.counter(28.0, 3.0, body=BOOM, top=CHROME, doors="#ff4ad8"), -40.0, 32.0, y, 2)
    stamp(b, fx.shelf_unit(24.0, 2, d=2.0, colour="#5a3a24", metal=False), -40.0, IZ1 - PAINT - 1.0, y, 2)
    for x in (-50.0, -45.0, -40.0, -35.0, -30.0):
        stamp(b, stool(PINKY), x, 28.4, y)
    for k, x in enumerate((-50.0, -44.0, -36.0, -30.0)):
        place(b, "wine_bottle" if k % 2 else "cocktail_shaker", x, IZ1 - PAINT - 1.0, y + fx.shelf_tops(2)[1])
    place(b, "cocktail_shaker", -42.0, 32.0, y + fx.COUNTER_TOP)
    place(b, "champagne_bucket", -27.0, 34.0, y)
    for z in (26.0, 34.0):
        stamp(b, fx.table(9.0, 5.0, top="#1e6a3a", legs="#5a3a24"), -62.0, z, y)
        place(b, "pool_balls", -62.0, z, y + 3.0)
    place(b, "jukebox", -20.0, IZ1 - PAINT - 1.0, y, 2)
    for x in (0.0, 12.0):
        stamp(b, [B(0.0, 0.0, -3.0, 8.0, 1.4, 2.2, TURQ), R(0.0, 1.4, -3.6, 8.0, 2.6, 0.8, TURQ),
                  B(-3.4, 0.0, 0.0, 1.2, 1.4, 4.0, TURQ), B(3.4, 0.0, 0.0, 1.2, 1.4, 4.0, TURQ),
                  C(0.0, 0.0, 0.0, 3.0, 1.8, 2.0, MUSTARD), B(0.0, 1.4, -4.15, 9.0, 4.8, 0.3, TURQ),
                  B(0.0, 6.2, -1.2, 9.0, 0.6, 6.6, CORAL)], x, 30.0 + 4.0, y, 2)
    slab(b, rect(18.0, 33.0, 31.0, IZ1 - PAINT), y + 0.8, 0.8, "#2a1a4a")
    stamp(b, [C(0.0, 0.0, 0.0, 1.2, 0.2, 1.2, "#2a2a2a"), C(0.0, 0.2, 0.0, 0.2, 4.6, 0.2, CHROME, m="metal"),
              S(0.0, 4.8, 0.0, 0.6, 0.8, 0.6, "#2a2a2a")], 25.0, 34.0, y + 0.8)
    for x, z, key in ((0.0, 24.6, "milkshake"), (12.0, 24.6, "soda_bottle"),
                      (-6.0, 23.0, "cactus_pot"), (30.0, 23.0, "lawn_flamingo"), (-74.0 + 4.0, 23.0, "pool_balls")):
        place(b, key, x, z, y)
    # the party room (the seekers' pen): a cake, presents, balloons at the ceiling
    stamp(b, fx.table(14.0, 5.0, top=CREAM, legs=CHROME, cloth=PINKY), 60.0, 36.0, y)
    for x, key in ((56.0, "gateau"), (60.0, "gift_box"), (64.0, "soda_bottle")):
        place(b, key, x, 36.0, y + 3.0)
    for k in range(7):
        b.sphere([44.0 + k * 5.0, CEIL - 1.4, 24.0 + (k % 3) * 5.0], [2.6, 2.8, 2.6], NEONS[k % 5])


# ================================================================ Lucky's Diner
def _diner(b: ArenaArea) -> None:
    """Lucky's Diner, through the door from the lanes: chrome and
    turquoise, a checkered floor, the counter and its stools, the grill
    behind, booths along the windows, the jukebox, EAT on the roof."""
    x0, x1, z0, z1 = DINER
    f, c = DINER_F, DINER_C
    wall_with(b, "x", z0 + T / 2.0, T, x0, x1, 0.0, c + 1.0, CREAM, [(110.0, 116.0, f, f + 9.0)], (),
              frame=TURQ, out=-1)
    wall_with(b, "x", z1 - T / 2.0, T, x0, x1, 0.0, c + 1.0, TURQ, [(96.0, 104.0, f, f + 10.0)],
              [(84.0, 94.0, f + 3.0, f + 10.0), (106.0, 126.0, f + 3.0, f + 10.0)], frame=CHROME, out=1)
    wall_with(b, "z", x1 - T / 2.0, T, z0 + T, z1 - T, 0.0, c + 1.0, TURQ, (),
              [(-36.0, -8.0, f + 3.0, f + 10.0), (0.0, 16.0, f + 3.0, f + 10.0)], frame=CHROME, out=1)
    inner = rect(x0, x1 - T, z0 + T, z1 - T)
    slab(b, inner, f, f, "#2a2a30")
    tiled(b, inner, f, "#f4f4f4", "harlequin", 8.0)
    slab(b, rect(x0, x1, z0, z1), c + 1.0 + 0.6, 0.6, CREAM)
    slab(b, inner, c + 1.0, 1.0, "#f4f0e8")
    slab(b, rect(96.0, 104.0, z1, z1 + 3.0), 0.6, 0.6, CREAM)
    # the counter, its stools; the kitchen behind
    stamp(b, fx.counter(36.0, 3.0, body=TURQ, top=CHROME, doors=CREAM), 106.0, -26.0, f, 2)
    for x in range(90, 124, 4):
        stamp(b, stool(CORAL), float(x), -22.0, f)
    stamp(b, fx.stove(6.0, 3.6), 96.0, z0 + T + 1.8, f)
    stamp(b, fx.stove(6.0, 3.6), 104.0, z0 + T + 1.8, f)
    stamp(b, fx.counter(12.0, 3.6, body=CHROME, top=CHROME, doors=CHROME), 120.0, z0 + T + 1.8, f)
    stamp(b, fx.fridge("#e8f0f0", 4.0, 3.4, 8.0), 88.0, z0 + T + 1.7, f)
    for x, key in ((94.0, "pie_stand"), (100.0, "milkshake"), (108.0, "napkin_holder"), (114.0, "burger_basket"),
                   (120.0, "milkshake")):
        place(b, key, x, -26.0, f + fx.COUNTER_TOP)
    # booths along the windows
    for x in (88.0, 112.0, 120.5):
        stamp(b, booth(CORAL), x, 14.0, f, 0)
    for z in (-14.0, 2.0):
        stamp(b, booth(CORAL), 124.4, z, f, 1)
    for x, z, key, yy in ((88.0, 14.0, "burger_basket", f + 3.1), (112.0, 14.0, "milkshake", f + 3.1),
                          (124.4, -14.0, "napkin_holder", f + 3.1), (124.4, 2.0, "pie_stand", f + 3.1),
                          (120.5, 14.0, "soda_bottle", f + 3.1)):
        place(b, key, x, z, yy)
    place(b, "jukebox", 84.0, -6.0, f, 1)
    place(b, "gumball_machine", 84.0, 6.0, f)
    place(b, "cactus_pot", 126.0, -36.0, f)
    place(b, "wet_floor", 104.0, -6.0, f)
    # EAT on the roof
    b.box([105.0, c + 6.0, z1 - 4.0], [22.0, 8.0, 0.8], CORAL)
    letters(b, 105.0, c + 6.0, z1 - 3.6, "EAT", 6.0, CORAL, "#fff4c0", facing="z+")
    for x in (96.0, 114.0):
        b.box([x, c + 2.4, z1 - 4.0], [0.6, 3.2, 0.6], CHROME, material="metal")


# ================================================================ outside
def saguaro(h: float) -> List[cat.Part]:
    return [C(0.0, 0.0, 0.0, 1.4, h, 1.4, "#3a7a3a"), S(0.0, h - 0.5, 0.0, 1.4, 1.0, 1.4, "#3a7a3a"),
            B(-1.2, h * 0.45, 0.0, 1.6, 0.9, 0.9, "#3a7a3a"), C(-1.8, h * 0.45, 0.0, 0.9, h * 0.35, 0.9, "#3a7a3a"),
            B(1.1, h * 0.6, 0.0, 1.4, 0.9, 0.9, "#3a7a3a"), C(1.6, h * 0.6, 0.0, 0.9, h * 0.25, 0.9, "#3a7a3a")]


def _outside(b: ArenaArea, rng: random.Random) -> None:
    """The car park and its cars, the great sign, the gas station, crazy
    golf round a dinosaur, the service yard, the desert."""
    cols = ["#d8302a", "#2ac8c0", "#f2c230", "#f07aa8", "#5a8ad8", "#f4ecd8", "#7ad87a", "#c86a3a"]
    for k, (x, z, q) in enumerate(((-62.0, 58.0, 2), (-46.0, 58.0, 2), (46.0, 58.0, 2), (62.0, 58.0, 2),
                                   (-54.0, 102.0, 0), (-18.0, 102.0, 0), (22.0, 102.0, 0), (58.0, 102.0, 0))):
        stamp(b, car(cols[k]), x, z, 0.0, q)
    for x in (-70.0, 0.0, 70.0):
        b.cyl([x, 9.0, 80.0], [0.8, 18.0, 0.8], CHROME, material="metal")
        b.box([x, 18.4, 80.0], [5.0, 0.8, 2.0], TURQ)
        b.box([x, 17.95, 80.0], [4.0, 0.1, 1.4], "#fff4d0", material="neon", collide=False)
    # the sign: two legs, the name, an arrow at the door (its bulbs are a rig)
    sx, sz = SIGN
    for dx in (-6.0, 6.0):
        b.box([sx + dx, 21.0, sz], [2.0, 42.0, 2.0], CORAL)
    b.box([sx, 27.0, sz], [16.0, 8.0, 1.2], BOOM)
    letters(b, sx, 29.0, sz + 0.6, "LUCKY", 3.0, BOOM, "#ff4ad8", facing="z+")
    letters(b, sx, 25.4, sz + 0.6, "STRIKE", 3.0, BOOM, "#4af0ff", facing="z+")
    b.box([sx, 17.0, sz], [12.0, 4.0, 1.0], CREAM)
    letters(b, sx, 17.0, sz + 0.5, "BOWL", 2.6, CREAM, "#d8302a", facing="z+")
    b.box([sx + 16.0, 12.0, sz], [20.0, 3.0, 1.0], MUSTARD)
    b.box([sx + 27.0, 12.0, sz], [2.4, 6.0, 1.0], MUSTARD)
    # the gas station
    gx, gz = CANOPY
    stamp(b, canopy(28.0, 16.0, 8.6, CORAL, post=CREAM, top=CREAM), gx, gz, 0.0)
    for z in (gz - 4.0, gz + 4.0):
        slab(b, rect(gx - 9.0, gx + 9.0, z - 1.2, z + 1.2), 0.4, 0.4, "#c8c0b0")
        for dx in (-5.0, 5.0):
            place(b, "gas_pump", gx + dx, z, 0.4)
    hut = rect(120.0, 132.0, 92.0, 102.0)
    wall_with(b, "x", hut[2] + 0.3, 0.6, hut[0], hut[1], 0.0, 9.0, CREAM, [(124.0, 128.0, 0.0, 7.0)],
              [(121.0, 123.5, 3.0, 6.0), (128.5, 131.0, 3.0, 6.0)], frame=TURQ)
    wall_with(b, "x", hut[3] - 0.3, 0.6, hut[0], hut[1], 0.0, 9.0, CREAM, (), (), frame=TURQ)
    for x in (hut[0] + 0.3, hut[1] - 0.3):
        wall_with(b, "z", x, 0.6, hut[2] + 0.6, hut[3] - 0.6, 0.0, 9.0, CREAM, (), (), frame=TURQ)
    slab(b, rect(hut[0] - 1.0, hut[1] + 1.0, hut[2] - 1.0, hut[3] + 1.0), 9.6, 0.6, CORAL)
    stamp(b, fx.counter(6.0, 2.4, body=TURQ, top=CREAM, doors=CREAM), 126.0, 99.0, 0.0, 2)
    place(b, "cash_register", 126.0, 99.0, fx.COUNTER_TOP)
    for x, z, key in ((123.0, 95.0, "fuel_can"), (130.0, 95.0, "fuel_can"), (116.0, 96.0, "spare_tyre"),
                      (116.0, 100.0, "spare_tyre"), (100.0, 90.0, "parking_meter"), (96.0, 66.0, "traffic_cone")):
        place(b, key, x, z, 0.0)
    b.cyl([gx + 18.0, 10.0, gz - 12.0], [1.0, 20.0, 1.0], CHROME, material="metal")
    b.box([gx + 18.0, 21.0, gz - 12.0], [8.0, 4.0, 1.0], CORAL)
    letters(b, gx + 18.0, 21.0, gz - 11.5, "GAS", 2.6, CORAL, "#fff4c0", facing="z+")
    # crazy golf: a fenced course, greens up steps, a windmill, a castle, a
    # volcano, a pond with a bridge, the dinosaur, the clubhouse
    x0, x1, z0, z1 = GOLF
    pond = rect(-118.0, -106.0, -66.0, -54.0)
    plate(b, carve(rect(x0, x1, z0, z1), [pond]), 0.6, 0.6, "#3a9a4a")
    for a, c2, d0, d1, top in ((-130.0, -112.0, -102.0, -84.0, 1.8), (-128.0, -116.0, -100.0, -88.0, 3.0),
                               (-104.0, -90.0, -44.0, -30.0, 1.8), (-128.0, -114.0, -16.0, 2.0, 1.8)):
        slab(b, rect(a, c2, d0, d1), top, top - 0.6, "#4aaa5a")
    for a, c2 in ((x0, -116.0), (-110.0, x1)):
        b.box([(a + c2) / 2.0, 1.0, z1 - 0.3], [c2 - a, 0.8, 0.6], CREAM)
    b.box([x0 + 0.3, 1.0, (z0 + z1) / 2.0], [0.6, 0.8, z1 - z0], CREAM)
    b.box([x1 - 0.3, 1.0, (z0 + z1) / 2.0], [0.6, 0.8, z1 - z0], CREAM)
    b.box([(x0 + x1) / 2.0, 1.0, z0 + 0.3], [x1 - x0 - 1.2, 0.8, 0.6], CREAM)
    for a, c2, z in ((-128.0, -96.0, -76.0), (-124.0, -92.0, -48.0), (-130.0, -100.0, 8.0)):
        b.box([(a + c2) / 2.0, 0.9, z], [c2 - a, 0.6, 0.5], "#f4f4f4")
    b.box([-100.0, 6.6, -92.0], [5.0, 12.0, 5.0], CORAL)
    b.add("cone", [-100.0, 14.6, -92.0], [7.0, 4.0, 7.0], "#8a3a2a")
    for k, (d, h) in enumerate(((12.0, 1.8), (8.0, 3.6), (4.6, 5.4))):
        b.cyl([-120.0, 0.6 + h / 2.0, -26.0], [d, h, d], ("#6a3a2a", "#8a4a2a", "#a85a2a")[k])
    b.cyl([-120.0, 0.6 + 5.4 + 0.1, -26.0], [3.0, 0.2, 3.0], "#ff4a1a", material="neon")
    for dx in (-4.0, 4.0):
        b.cyl([-97.0 + dx, 4.6, -16.0], [3.0, 8.0, 3.0], "#a8a8b0")
        b.box([-97.0 + dx, 9.0, -16.0], [3.4, 0.8, 3.4], "#a8a8b0")
    b.box([-97.0, 7.0, -16.0], [5.0, 2.8, 2.4], "#a8a8b0")
    slab(b, rect(-113.0, -111.0, -67.0, -53.0), 0.8, 0.4, "#8a5a3a")
    # the dinosaur
    dx0, dz0 = -110.0, 14.0
    dino = [(0.0, 5.0, 0.0, 8.0, 5.0, 14.0), (-2.6, 0.6, -4.6, 2.2, 4.4, 2.2), (2.6, 0.6, -4.6, 2.2, 4.4, 2.2),
            (-2.6, 0.6, 4.6, 2.2, 4.4, 2.2), (2.6, 0.6, 4.6, 2.2, 4.4, 2.2), (0.0, 9.0, -8.6, 2.6, 4.0, 3.0),
            (0.0, 12.0, -10.4, 2.2, 4.0, 2.6), (0.0, 15.0, -11.8, 2.0, 3.0, 2.2), (0.0, 17.2, -13.0, 2.4, 1.8, 3.6),
            (0.0, 4.4, 8.4, 3.0, 2.4, 4.0), (0.0, 3.2, 11.4, 1.8, 1.8, 4.0), (0.0, 2.2, 14.6, 1.0, 1.2, 3.0)]
    for x, y0, z, w, h, d in dino:
        b.box([dx0 + x, 0.6 + y0 + h / 2.0 - 0.6, dz0 + z], [w, h, d], "#7a5ad8")
    b.box([dx0 + 0.9, 17.6, dz0 - 14.5], [0.4, 0.4, 0.2], "#1a1a1a")
    b.box([dx0 - 0.9, 17.6, dz0 - 14.5], [0.4, 0.4, 0.2], "#1a1a1a")
    stamp(b, fx.counter(8.0, 2.6, body=CREAM, top=TURQ, doors=CORAL), -94.0, 22.0, 0.6, 3)
    for x, z, key, yy in ((-96.0, 18.0, "putter_bucket", 0.6), (-94.0, 24.0, "putter_bucket", 0.6),
                          (-120.0, -94.0, "lawn_flamingo", 3.0), (-96.0, -40.0, "lawn_flamingo", 1.8),
                          (-122.0, -6.0, "cactus_pot", 1.8), (-104.0, -70.0, "lawn_flamingo", 0.6),
                          (-128.0, 20.0, "cactus_pot", 0.6)):
        place(b, key, x, z, yy)
    wall_sign(b, -110.0, 4.6, z1 + 0.5, 16.0, 2.4, sign_decal("CRAZY GOLF", "#3a9a4a", "#ffffff", 6.0), "z+", CREAM)
    # the service yard: dumpsters, the delivery truck, pallets
    for x in (-40.0, -24.0):
        b.box([x, 2.6, -88.0], [10.0, 5.2, 6.0], "#2a6a4a")
        b.box([x, 5.4, -88.0], [10.4, 0.4, 6.4], "#1a4a3a")
    b.box([40.0, 5.6, -100.0], [9.0, 10.0, 22.0], CREAM)
    b.box([40.0, 4.0, -86.0], [8.4, 7.0, 6.0], "#d8302a")
    b.box([40.0, 5.6, -82.95], [7.0, 2.6, 0.1], "#9ad0f0", material="glass", alpha=0.6)
    for x in (36.0, 44.0):
        b.cyl([x, 1.4, -86.0], [1.2, 2.8, 2.8], "#1a1a1a", r=[0.0, 0.0, math.pi / 2.0])
        b.cyl([x, 1.4, -106.0], [1.2, 2.8, 2.8], "#1a1a1a", r=[0.0, 0.0, math.pi / 2.0])
    letters(b, 44.55, 6.0, -100.0, "PINS", 2.4, CREAM, "#d8302a", facing="x+")
    for x, z, key in ((10.0, -88.0, "box_pallet"), (16.0, -92.0, "box_pallet"), (-60.0, -100.0, "cactus_pot"),
                      (60.0, -84.0, "traffic_cone"), (-8.0, -90.0, "spare_tyre"), (24.0, -110.0, "fuel_can")):
        place(b, key, x, z, 0.0)
    # the desert: saguaros, rocks, the town's welcome sign
    spots = [(-130.0, 50.0), (-100.0, 112.0), (-126.0, 100.0), (-92.0, 64.0), (128.0, -60.0), (110.0, -100.0),
             (-130.0, -116.0), (90.0, -110.0), (130.0, 30.0), (-84.0, -112.0)]
    for k, (x, z) in enumerate(spots):
        stamp(b, saguaro(8.0 + (k % 4) * 2.5), x, z, 0.0, k % 4)
    for k in range(8):
        x, z = rng.uniform(-136.0, -90.0), rng.uniform(36.0, 116.0)
        b.sphere([x, 0.6, z], [rng.uniform(3, 7), rng.uniform(2, 4), rng.uniform(3, 6)], "#a8683a")
    for dx in (-5.0, 5.0):
        b.box([-110.0 + dx, 6.0, 80.0], [0.8, 12.0, 0.8], CHROME, material="metal")
    b.box([-110.0, 14.0, 80.0], [14.0, 6.0, 0.8], MUSTARD)
    letters(b, -110.0, 15.4, 80.45, "WELCOME TO", 1.2, MUSTARD, BOOM, facing="z+")
    letters(b, -110.0, 13.2, 80.45, "STARDUST JCT", 1.6, MUSTARD, "#d8302a", facing="z+")
    for x, z in ((92.0, 30.0), (136.0, 50.0)):
        b.cyl([x, 8.0, z], [1.4, 16.0, 1.4], "#8a6a4a")
        b.sphere([x, 16.3, z], [2.4, 1.6, 2.4], "#3a7a3a")
        for k in range(6):
            a = k * math.tau / 6.0
            b.box([x + math.cos(a) * 3.0, 16.0 + k * 0.12, z + math.sin(a) * 3.0], [6.0 if k % 3 == 0 else 1.6, 0.4,
                  1.6 if k % 3 == 0 else 6.0], "#3a8a3a", collide=False)
    for x, z in ((96.0, 48.0), (124.0, 30.0)):
        stamp(b, fx.table(8.0, 4.0, top=CORAL, legs=CHROME), x, z, 0.0)
        for sz in (-1.0, 1.0):
            stamp(b, fx.bench(8.0, wood=CREAM, iron=CHROME), x, z + sz * 3.4, 0.0, 0 if sz < 0 else 2)
    for x, z, key in ((96.0, 48.0, "burger_basket"), (124.0, 30.0, "milkshake")):
        place(b, key, x, z, 3.0)


# ================================================================ more of it
def _more(b: ArenaArea, rng: random.Random) -> None:
    """The clutter of a busy night: house balls, bags and shoes everywhere,
    a photo booth, pinball machines and arcade cabinets, a bus shelter,
    newspaper boxes, parking meters, more cars, crates in the yard."""
    # house-ball carts at the ends of the approach
    for x in (-56.0, 56.0):
        stamp(b, [B(0.0, 0.0, 0.0, 3.0, 0.6, 8.0, CHROME, m="metal"), B(0.0, 0.6, 0.0, 2.4, 0.2, 7.6, "#2a2a30"),
                  B(-1.3, 0.0, 0.0, 0.3, 2.6, 8.0, CHROME, m="metal"), B(1.3, 0.0, 0.0, 0.3, 2.6, 8.0, CHROME, m="metal")],
              x, 0.0, F)
        for k, dz in enumerate((-2.6, 0.0, 2.6)):
            place(b, "bowling_ball", x, dz, F + 0.8)
    # odds and ends round the settees and the approach
    for x, z, key, yy in ((-48.0, 14.6, "ball_bag", UP), (-28.0, 15.0, "bowling_shoes", UP), (-8.0, 14.6, "milkshake", UP),
                          (12.0, 15.0, "ball_bag", UP), (32.0, 14.6, "bowling_shoes", UP), (48.0, 15.0, "cactus_pot", UP),
                          (-40.0, 8.6, "milkshake", UP + 2.9), (0.0, 8.6, "burger_basket", UP + 2.9),
                          (40.0, 8.6, "trophy_pin", UP + 2.9), (-60.0, -8.0, "bowling_pin", F),
                          (60.0, -6.0, "ball_bag", F), (-70.0, -26.0, "jukebox", F), (70.0, -40.0, "bowling_ball", F)):
        place(b, key, x, z, yy, 1 if key == "jukebox" else 0)
    # the photo booth on the concourse (a box to hide in)
    x0, x1, z0, z1 = -51.6, -46.6, 26.0, IZ1 - PAINT
    for x in (x0, x1):
        b.box([x, UP + 3.4, (z0 + z1) / 2.0], [0.4, 6.8, z1 - z0], "#d8302a")
    b.box([(x0 + x1) / 2.0, UP + 6.8 + 0.3, (z0 + z1) / 2.0], [x1 - x0 + 0.4, 0.6, z1 - z0], "#d8302a")
    b.box([(x0 + x1) / 2.0, UP + 7.6, z0 - 0.1], [x1 - x0, 1.0, 0.2], MUSTARD)
    stamp(b, [B(0.0, 0.0, 0.0, 4.0, 1.6, 1.6, CREAM)], (x0 + x1) / 2.0, z1 - 1.2, UP)
    # pinball machines and cabinets in the lounge, cocktail tables
    for k, x in enumerate((-8.0, -4.0, 0.0)):
        stamp(b, [B(0.0, 0.0, 0.0, 2.6, 3.0, 5.4, ("#3a2a8a", "#8a2a3a", "#2a6a5a")[k]),
                  B(0.0, 3.0, 0.0, 2.4, 0.2, 5.2, "#cfe8ff", m="glass", a=0.5),
                  B(0.0, 3.0, -2.4, 2.6, 3.2, 0.6, ("#3a2a8a", "#8a2a3a", "#2a6a5a")[k]),
                  B(0.0, 4.2, -2.08, 2.2, 1.8, 0.04, NEONS[k], m="neon")], x, 24.0 + 2.7, MEZZ, 2)
    for x, z in ((-56.0, 22.5), (-30.0, 24.0), (-14.0, 30.5)):
        stamp(b, [C(0.0, 0.0, 0.0, 1.2, 0.2, 1.2, CHROME, m="metal"), C(0.0, 0.2, 0.0, 0.3, 3.0, 0.3, CHROME, m="metal"),
                  C(0.0, 3.2, 0.0, 3.0, 0.2, 3.0, CORAL)], x, z, MEZZ)
    for x, z, key in ((-56.0, 22.5, "milkshake"), (-30.0, 24.0, "burger_basket"), (-14.0, 30.5, "soda_bottle")):
        place(b, key, x, z, MEZZ + 3.4)
    flat(b, IX0 + PAINT, MEZZ + 6.0, 30.0, 3.0, 3.0, "#d8c8a0", "clockface", "x+", depth=0.15)
    # the car park: a bus shelter, newspaper boxes, meters, two more cars
    stamp(b, canopy(12.0, 5.0, 7.0, TURQ, post=CHROME, top=CREAM), -96.0, 46.0, 0.0)
    stamp(b, fx.bench(8.0, wood=CORAL, iron=CHROME), -96.0, 47.2, 0.0, 2)
    for k, x in enumerate((-2.0, 1.0)):
        stamp(b, [B(0.0, 0.0, 0.0, 2.0, 3.4, 1.6, ("#2a5ab0", "#d8302a")[k]), B(0.0, 2.2, 0.81, 1.6, 0.8, 0.02,
                                                                                  "#f4f4e8")], x, 44.0, 0.0)
    for x in (-70.0, -50.0, 50.0, 70.0):
        place(b, "parking_meter", x, 66.0, 0.0)
    for k, (x, z, q) in enumerate(((-30.0, 58.0, 2), (30.0, 102.0, 0))):
        stamp(b, car(("#f2c230", "#5a8ad8")[k]), x, z, 0.0, q)
    for x, z in ((-84.0, 44.0), (84.0, 60.0), (40.0, 116.0), (-40.0, 116.0)):
        place(b, "bin", x, z, 0.0)
    # the gas station's odds and ends, the yard's crates, flamingos on the golf
    for x, z, key in ((94.0, 86.0, "fuel_can"), (126.0, 86.0, "spare_tyre"), (132.0, 70.0, "traffic_cone"),
                      (-126.0, -50.0, "lawn_flamingo"), (-92.0, -100.0, "putter_bucket"), (-128.0, 10.0, "lawn_flamingo"),
                      (-50.0, -84.0, "box_pallet"), (-12.0, -100.0, "toolbox"), (64.0, -96.0, "cactus_pot"),
                      (-90.0, 36.0, "cactus_pot"), (100.0, -56.0, "lawn_flamingo"), (66.0, 46.0, "parking_meter")):
        place(b, key, x, z, 0.6 if x < -86.0 and z < 30.0 else 0.0)
    for k in range(6):
        x, z = 4.0 + (k % 3) * 4.2, -112.0 + (k // 3) * 4.2
        b.box([x, 1.4 + (k // 3) * 0.0, z], [3.6, 2.8, 3.6], rng.choice(("#c8a060", "#8a6a44")))


# ================================================================ moving things
def _rigs(b: ArenaArea) -> None:
    rig(b, "pp_moon", -220.0, 190.0, 420.0, s=46.0, colour="#f8ecd0", halo="#ffc890")
    rig(b, "pp_clouds", 0.0, 0.0, 0.0, n=7, span=700.0, h=170.0, colour="#6a4a8a", a=0.5, speed=4.0)
    rig(b, "pp_birds", -40.0, 40.0, -60.0, bird="bat", n=6, r=40.0, speed=0.6)
    rig(b, "pp_birds", 60.0, 36.0, 90.0, bird="bat", n=4, r=30.0, speed=0.7)
    for p, x in enumerate((-40.0, -20.0, 0.0, 20.0, 40.0)):
        rig(b, "lanes_bowlers", x, F, 0.0, pair=p, top=LANE_Z[0] + 4.0)
        rig(b, "lanes_scores", x, CEIL - 6.6, 2.0, pair=p)
    rig(b, "lanes_pinsetters", 0.0, F, -65.4, dxs=list(LANES))
    rig(b, "lanes_mirrorball", 0.0, CEIL, -26.0)
    rig(b, "lanes_sign", SIGN[0], 42.0, SIGN[1], arrow_p=(SIGN[0] + 16.0, 12.0, SIGN[1] + 0.6))
    rig(b, "lanes_diner", 106.0, DINER_F, -30.0, cook_p=(100.0, DINER_F, -33.4),
        skate_path=[(90.0, DINER_F, -19.0), (122.0, DINER_F, -19.0), (118.0, DINER_F, 6.0), (92.0, DINER_F, 6.0),
                    (90.0, DINER_F, -19.0)])
    rig(b, "lanes_jukebox", 84.0, DINER_F, -6.0)
    # the crooner on his stage, the bartender behind the bar, a game on the
    # near pool table (pool_p is that table's middle: the player at its end)
    rig(b, "lanes_lounge", 0.0, MEZZ, 30.0, crooner_p=(25.0, MEZZ + 0.8, 35.5), bar_p=(-40.0, MEZZ, 35.6),
        pool_p=(-62.0, MEZZ, 26.0))
    loop = [(-120.0, 0.0, 128.0), (-60.0, 0.0, 80.0), (60.0, 0.0, 80.0), (120.0, 0.0, 128.0)]
    rig(b, "lanes_cars", 0.0, 0.0, 80.0, route_path=loop, colour="#f07aa8", delay=0.0)
    rig(b, "lanes_cars", 0.0, 0.0, 80.0, route_path=[(x, y, z) for x, y, z in reversed(loop)], colour="#2ac8c0",
        delay=21.0)
    rig(b, "lanes_windmill", -100.0, 12.6, -92.0 + 2.6)
    rig(b, "lanes_golfers", -112.0, 0.6, -40.0, hole_p=(-104.0, 0.6, -40.0))
    rig(b, "lanes_golfers", -96.0, 1.8, -37.0, hole_p=(-96.0, 1.8, -32.0))
    rig(b, "lanes_tumbleweeds", 0.0, 0.0, 80.0, area_rect=[-130.0, 130.0, 44.0, 116.0], n=3)
    rig(b, "lanes_tumbleweeds", 0.0, 0.0, -98.0, area_rect=[-130.0, 130.0, -116.0, -82.0], n=2)
    rig(b, "lanes_ghost", LANES[9], F, -1.0)
    rig(b, "lanes_ufo", -280.0, 70.0, -240.0)
    rig(b, "lanes_coyote", 148.0, 36.0, -40.0)
    for x, y, z, colour in ((105.0, DINER_C + 6.0, 16.6, "#fff4c0"), (SIGN[0], 29.0, SIGN[1] + 0.8, "#ff4ad8"),
                            (SIGN[0], 25.4, SIGN[1] + 0.8, "#4af0ff"), (CANOPY[0] + 18.0, 21.0, CANOPY[1] - 11.3,
                                                                        "#fff4c0"),
                            (17.0, UP + 11.0, IZ1 - PAINT - 0.4, "#ff4ad8"), (-110.0, 14.0, 80.6, "#ffd23a"),
                            (0.0, F + 0.3, -2.0, "#ff3a3a"), (0.0, 8.0, 41.0, "#ff4ad8")):
        rig(b, "lanes_neon", x, y, z, colour=colour)
    rig(b, "pp_smoke", 100.0, DINER_C + 1.6, -36.0, colour="#d8d8d8", n=5, rise=1.6, size=1.6, a=0.3)
    rig(b, "pp_smoke", 40.0, 11.0, -100.0, colour="#c8c8c8", n=3, rise=0.8, size=1.0, a=0.2)


# ================================================================ the meta
def _meta(b: ArenaArea) -> None:
    spots = Spots(b)
    for x, y, z in ((-64.0, F, -20.0), (64.0, F, -20.0), (-10.0, F, 2.0), (-20.0, UP, 22.0), (48.0, UP, 24.0),
                    (-66.0, F, -40.0), (-20.0, MEZZ, 26.0), (6.0, MEZZ, 24.0), (104.0, DINER_F, -10.0),
                    (96.0, DINER_F, 6.0), (-80.0, 0.0, 70.0), (30.0, 0.0, 80.0), (100.0, 0.0, 60.0),
                    (-96.0, 0.6, -60.0), (0.0, 0.0, -90.0), (136.0, 0.0, -20.0)):
        b.team_spawn("props", x, y + 0.6, z, yaw=0.0)
    for x in (45.0, 52.0, 59.0, 66.0, 73.0):
        for z in (23.5, 29.0):
            b.team_spawn("hunters", x, MEZZ + 0.6, z, yaw=math.pi)
    for x in (45.0, 75.0):
        b.team_spawn("hunters", x, MEZZ + 0.6, 35.0, yaw=math.pi)
    b.mark("pen", 60.0, MEZZ + 0.6, 28.0, r=16.0)
    hides = [
        # the lanes and their decks, the pinsetters, the side aisles
        (F, LANES[1], -53.0), (F, LANES[4], -53.0), (F, LANES[7], -53.0), (F, -60.0, -73.0), (F, -30.0, -73.0),
        (F, 0.0, -73.0), (F, 30.0, -73.0), (F, -30.0, 2.0), (F, 30.0, 2.0), (F, 10.0, 0.0), (UP, -45.0, 8.6),
        (UP, 25.0, 15.0), (F, -70.0, -40.0), (F, 70.0, -30.0), (F, -60.0, 0.0), (F, 66.0, 4.0), (F, -66.0, -54.0),
        # the concourse, the lounge
        (UP, -60.0, 26.0), (UP, -36.0, 30.0), (UP, -6.0, 35.0), (UP, 20.0, 30.0), (UP, 44.0, 30.0),
        (UP, 68.0, 32.0), (UP, 0.0, 22.0), (UP, -49.1, 32.0), (MEZZ, -50.0, 24.0), (MEZZ, -40.0, 24.0), (MEZZ + 0.8, 22.0, 36.0),
        (MEZZ, 30.0, 24.0), (MEZZ, -20.0, 30.0),
        # the diner
        (DINER_F, 110.0, -31.0), (DINER_F, 90.0, -31.0), (DINER_F, 100.0, 4.0), (DINER_F, 116.0, -8.0),
        (DINER_F, 100.0, 12.0),
        # outside
        (0.0, -40.0, 80.0), (0.0, 10.0, 60.0), (0.0, 40.0, 90.0), (0.0, 80.0, 108.0), (0.0, 110.0, 76.0),
        (0.0, 124.0, 95.5), (0.6, -96.0, -60.0), (3.0, -122.0, -94.0), (1.8, -97.0, -37.0), (1.8, -121.0, -7.0),
        (0.6, -100.0, 0.0), (0.6, -102.0, 14.0), (0.6, -90.0, 14.0), (0.0, -32.0, -96.0), (0.0, 28.0, -90.0),
        (0.0, 56.0, -110.0), (0.0, -70.0, -100.0), (0.0, -120.0, 70.0), (0.0, -96.0, 104.0), (0.0, 120.0, -80.0),
        (0.0, 110.0, 26.0), (0.0, 132.0, 70.0), (0.0, -130.0, -116.0), (0.0, 96.0, -60.0),
    ]
    for level, x, z in hides:
        spots.mark("hide", level, x, z)
    searches = [
        (F, 0.0, -20.0, "the lanes"), (F, 0.0, 3.0, "the approach"), (F, -30.0, -73.0, "the pinsetters"),
        (UP, 0.0, 19.0, "the concourse"), (UP, -60.0, 24.0, "the shoe counter"), (UP, -36.0, 30.0, "the pro shop"),
        (UP, -6.0, 25.0, "the snack bar"), (UP, 68.0, 32.0, "the restrooms"), (MEZZ, -20.0, 26.0, "the Atomic Lounge"),
        (DINER_F, 104.0, -10.0, "Lucky's Diner"), (DINER_F, 104.0, -31.0, "the diner's kitchen"),
        (0.0, 0.0, 80.0, "the car park"), (0.0, -34.0, 64.0, "the sign"), (0.0, 110.0, 76.0, "the gas station"),
        (0.6, -110.0, -40.0, "crazy golf"), (0.6, -100.0, 6.0, "the dinosaur"), (0.0, 0.0, -95.0, "the service yard"),
        (0.0, -120.0, 100.0, "the desert"), (F, -66.0, -30.0, "the west aisle"), (F, 66.0, -30.0, "the east aisle"),
    ]
    for level, x, z, name in searches:
        spots.mark("search", level, x, z, name=name)
        b.landmark(x, z, name)
    b.landmark(60.0, 28.0, "the party room")
    b.camera(0.0, 12.0, 10.0, 0.0, 4.0, -50.0)
    b.camera(84.0, 9.0, 14.0, 120.0, 3.0, -26.0)
    b.camera(-60.0, 30.0, 118.0, 0.0, 10.0, 40.0)
    b.extra.update({"accent": "#ff4ad8", "twist": "cosmic", "pen_key": "pen", "round_seconds": 250.0})
    if spots.dropped:
        b.extra["dropped_spots"] = [list(d) for d in spots.dropped]


def build(b: ArenaArea) -> None:
    rng = random.Random(1958)
    _ground(b, rng)
    _shell(b)
    _walls(b)
    _paint(b)
    _lanes(b)
    _hall(b)
    _machines(b)
    _concourse(b)
    _lounge(b)
    _diner(b)
    _outside(b, rng)
    _more(b, rng)
    _rigs(b)
    _meta(b)
    cat.finish(b, "bowling_pin")
