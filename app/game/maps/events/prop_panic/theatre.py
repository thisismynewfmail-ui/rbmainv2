"""The Theatre Royal -- an old variety theatre on the first night of
*Hamlet*: the stage behind its gilded arch with the battlements of Elsinore
on it, the wings and the star trap, the fly galleries and the bridge over
the stage, the paint bridge; the orchestra pit and the dark under the
stage; the raked stalls, the dress circle in three tiers, the boxes; the
foyer with its bar, box office and twin grand staircases up to the circle
bar and the salon; backstage the corridor, the dressing rooms, the green
room (the seekers' pen) and the scene dock, the star's dressing room and
the wardrobe above; the portico, its canopy and the street.

Plan (north is -z; the stage is north)::

    z -100  +- dressing rooms -+- green room -+--- scene dock ---+   upstairs (16): the star's
    z  -68  +------------ the corridor (stair up at x 28..44) -----+   room, the wardrobe
    z  -56  |  wings  |   THE STAGE (4), Elsinore   |  wings   |     paint bridge (16), flies (26)
    z  -12  +============ the proscenium arch ===================+
    z   -6  |  the apron; the orchestra pit, under the stage (-3)  |
    z    2  |  THE STALLS, raked 0.4 .. 6     boxes (18) either side|
    z   30  |  the dress circle (18, 19.2, 20.4)                    |
    z   50  +-- the foyer (6): bar, box office, twin stairs (20.4) --+
    z   80  the portico and its canopy; the street

The twist is the scene change (the rules' ``scene``): at the stage
manager's call every hider must change costume before the curtain rises.
"""
from __future__ import annotations

import math
import random
from typing import List

from ..kit import ArenaArea, carve, flight, ground, letters, rect, sign_decal, slab, wall_sign
from . import catalogue as cat
from . import furniture as fx
from .catalogue import B, C, K, M, S, place, stamp
from .grounds import Spots, flat, rail, rig, skirt_ring, wall_with
from .rooms import pen_door, tiled, trim

HALF = (110.0, 110.0)
SKY = {"top": "#141a3a", "horizon": "#c8705a", "sun": [-0.6, 0.12, 0.7], "clouds": 0.3, "tint": "#ffc890"}
AMBIENT = "#a8a0b8"
GROUND = "#5a5456"
FOG = 900.0

# ---------------------------------------------------------------- palette
VELVET = "#8a1a2a"
GILT = "#e0b040"
CREAM = "#f0e4c8"
STUCCO = "#e0d0b0"
WOOD = "#5a3a24"
WOOD_DARK = "#3a2416"
BLACK = "#1a1418"
BRICK = "#8a4a3a"
STONE = "#8a8478"
GAS = "#ffd890"
IRON = "#2a2a30"
DAMASK = "#7a1a2a"

# ---------------------------------------------------------------- the plan
T, P = 1.2, 0.6
X0, X1, Z0, Z1 = -70.0, 70.0, -100.0, 80.0
IX0, IX1, IZ0, IZ1 = X0 + T, X1 - T, Z0 + T, Z1 - T
STAGE, UP, FLY, FOYER, GALLERY = 4.0, 16.0, 26.0, 6.0, 20.4
BACK_TOP, STAGE_TOP, HOUSE_TOP = 28.0, 44.0, 32.0
DOCK_Z, BACK_Z, ARCH_Z, HOUSE_Z = -68.0, -56.0, -12.0, 50.0
PIT = rect(-30.0, 30.0, -6.0, 2.0)
UNDER = rect(-24.0, 24.0, -40.0, -6.0)
PIT_Y = -3.0
TRAP = rect(-2.0, 2.0, -24.0, -20.0)
ROWS = [(2.0 + 5.5 * k, 2.0 + 5.5 * (k + 1), 0.4 + 0.8 * k) for k in range(8)]
CIRCLE = [(30.0, 36.0, 18.0), (36.0, 42.0, 19.2), (42.0, HOUSE_Z - P / 2.0, GALLERY)]
BLOCKS = [(-50.0, -22.0), (-16.0, 16.0), (22.0, 50.0)]
WELL = rect(28.0, 44.0, DOCK_Z + P / 2.0, DOCK_Z + P / 2.0 + 6.0)
BRIDGE_Z = (BACK_Z + P / 2.0, BACK_Z + P / 2.0 + 5.0)
FLY_Z = (-34.7, -29.7)
PEN = rect(-19.7, 19.7, IZ0, DOCK_Z - P / 2.0)
PEN_DOOR = (-3.0, 3.0)
PAVE = 0.4


def seat_row(w: float, colour: str = VELVET) -> List[cat.Part]:
    """A row of theatre seats facing -z (the stage), gilt arms between."""
    parts = [B(0.0, 0.0, 0.0, w, 1.4, 2.0, colour), B(0.0, 1.4, 0.8, w, 2.2, 0.5, colour)]
    for k in range(int(w // 2.4) + 1):
        parts.append(B(-w / 2.0 + 0.15 + k * 2.4, 1.4, -0.1, 0.25, 0.8, 1.8, GILT))
    return parts


def mirror_table(colour: str = WOOD) -> List[cat.Part]:
    """A dressing table and its mirror ringed with bulbs (facing +z)."""
    parts = [B(0.0, 0.0, 0.0, 6.0, 3.0, 2.4, colour), B(0.0, 3.0, -1.0, 5.6, 4.6, 0.2, colour),
             B(0.0, 3.4, -0.85, 4.8, 3.8, 0.1, "#cfe8ff")]
    for k in range(5):
        parts.append(S(-2.0 + k * 1.0, 7.25, -0.8, 0.4, 0.4, 0.2, "#fff4c0", m="neon"))
    for k in range(3):
        for x in (-2.55, 2.55):
            parts.append(S(x, 3.8 + k * 1.2, -0.8, 0.4, 0.4, 0.2, "#fff4c0", m="neon"))
    return parts


def lamp_post(h: float = 11.0) -> List[cat.Part]:
    return [C(0.0, 0.0, 0.0, 1.2, 1.0, 1.2, IRON), C(0.0, 1.0, 0.0, 0.5, h - 1.0, 0.5, IRON),
            B(0.0, h, 0.0, 1.6, 0.3, 1.6, IRON), B(0.0, h + 0.3, 0.0, 1.2, 1.6, 1.2, GAS, m="neon"),
            K(0.0, h + 1.9, 0.0, 1.8, 1.0, 1.8, IRON)]


def costume_rail(w: float, colours: List[str]) -> List[cat.Part]:
    """A wheeled rail of costumes (along x)."""
    parts = [B(-w / 2.0 + 0.2, 0.3, 0.0, 0.4, 6.1, 0.4, IRON), B(w / 2.0 - 0.2, 0.3, 0.0, 0.4, 6.1, 0.4, IRON),
             B(0.0, 6.4, 0.0, w, 0.3, 0.3, IRON), B(0.0, 0.0, 0.0, w, 0.3, 1.6, IRON)]
    n = max(1, int((w - 1.2) // 1.1))
    for k in range(n):
        parts.append(B(-w / 2.0 + 1.0 + k * 1.1, 1.6, 0.0, 0.9, 4.6, 1.6, colours[k % len(colours)]))
    return parts


def throne(colour: str = VELVET) -> List[cat.Part]:
    return [B(0.0, 0.0, 0.0, 3.4, 2.0, 3.2, GILT), B(0.0, 2.0, -1.3, 3.4, 5.4, 0.6, colour),
            B(0.0, 2.0, 0.2, 2.6, 0.4, 2.6, colour), B(-1.5, 2.0, 0.3, 0.4, 1.4, 2.6, GILT),
            B(1.5, 2.0, 0.3, 0.4, 1.4, 2.6, GILT), K(0.0, 7.4, -1.3, 1.4, 1.2, 0.6, GILT)]


def piano(colour: str = BLACK) -> List[cat.Part]:
    """A grand piano, its lid shut, the keyboard toward +z."""
    return [C(-1.8, 0.0, -1.0, 0.5, 2.4, 0.5, colour), C(1.8, 0.0, -1.0, 0.5, 2.4, 0.5, colour),
            C(0.0, 0.0, -4.6, 0.5, 2.4, 0.5, colour), B(0.0, 2.4, -2.6, 5.0, 1.2, 6.0, colour),
            B(0.0, 2.4, 0.8, 5.0, 0.9, 0.8, colour), B(0.0, 3.3, 0.9, 4.6, 0.15, 0.6, "#f4f0e8")]


def chair(colour: str = BLACK) -> List[cat.Part]:
    return [B(0.0, 0.0, 0.0, 1.6, 1.6, 1.6, colour), B(0.0, 1.6, -0.65, 1.6, 1.8, 0.3, colour)]


def tree(h: float = 14.0, leaf: str = "#3a6a3a") -> List[cat.Part]:
    return [C(0.0, 0.0, 0.0, 1.2, h * 0.6, 1.2, "#4a3424"), S(0.0, h * 0.5, 0.0, 7.0, 6.0, 7.0, leaf),
            S(1.2, h * 0.7, 0.6, 5.0, 4.4, 5.0, leaf)]


def chandelier(b: ArenaArea, x: float, z: float, top: float, drop: float, r: float) -> None:
    """A gilt chandelier on its chain from a ceiling at ``top`` (the rig
    sets its crystals glittering)."""
    low = top - drop
    b.cyl([x, (top + low) / 2.0, z], [0.3, drop, 0.3], GILT, collide=False, material="metal")
    b.sphere([x, low - 0.6, z], [r * 0.7, 1.6, r * 0.7], GILT, collide=False, material="metal")
    b.add("torus", [x, low - 0.6, z], [r * 2.0, 0.5, r * 2.0], GILT, collide=False, material="metal")
    for k in range(8):
        a = k * math.tau / 8.0
        b.sphere([x + math.cos(a) * r, low - 0.2, z + math.sin(a) * r], [0.6, 0.8, 0.6], GAS, collide=False,
                 material="neon")


# ================================================================ the shell
def _ground(b: ArenaArea, rng: random.Random) -> None:
    """The ground (the pit and the under-stage dug out of it), the town
    round about as thick as the margin: lit windows, shopfronts."""
    ground(b, GROUND, soil="#3a3430", material="", holes=[PIT, UNDER])
    slab(b, PIT, PIT_Y, 2.0, "#2a2024")
    slab(b, UNDER, PIT_Y, 2.0, "#2a2420")
    hx, hz, m = HALF[0], HALF[1], b.margin
    for sx in (-1.0, 1.0):
        b.box([sx * (hx + m / 2.0), 20.0, 0.0], [m, 40.0, 2 * hz + 2 * m], "#6a4a3a")
    b.box([0.0, 20.0, -hz - m / 2.0], [2 * hx, 40.0, m], "#5a3a2a")
    b.box([0.0, 20.0, hz + m / 2.0], [2 * hx, 40.0, m], "#7a5a4a")
    for k in range(13):
        u = -hx + 9.0 + k * 17.0
        for y in (22.0, 32.0):
            flat(b, u, y, hz, 5.0, 6.0, GAS if rng.random() < 0.5 else "#2a2a3a", "", "z-", depth=0.1, collide=False)
            flat(b, u, y, -hz, 5.0, 6.0, GAS if rng.random() < 0.3 else "#2a2a3a", "", "z+", depth=0.1, collide=False)
            flat(b, hx, y, u, 5.0, 6.0, GAS if rng.random() < 0.4 else "#2a2a3a", "", "x-", depth=0.1, collide=False)
            flat(b, -hx, y, u, 5.0, 6.0, GAS if rng.random() < 0.4 else "#2a2a3a", "", "x+", depth=0.1, collide=False)
    for k, (name, x) in enumerate((("THE BARD'S HEAD", -78.0), ("COSTUMIER", -30.0), ("SUPPER ROOMS", 30.0),
                                   ("MUSIC & SONG", 78.0))):
        wall_sign(b, x, 13.0, hz - 0.35, 22.0, 2.6, sign_decal(name, ("#2a4a3a", "#5a1a2a", "#1a2a4a")[k % 3],
                                                                GILT, 8.0), "z-", "#2a2a2a")
        flat(b, x, 5.0, hz, 16.0, 8.0, "#2a2a3a", "", "z-", depth=0.2)
        flat(b, x, 5.0, hz - 0.2, 14.0, 6.0, GAS, "", "z-", depth=0.05, collide=False)
    skirt_ring(b, "#4a4446")


def _shell(b: ArenaArea) -> None:
    """Outer walls, the inner walls, the floors and the roofs."""
    west_back = [(-94.0, -84.0, STAGE + 3.0, STAGE + 8.0), (-80.0, -72.0, STAGE + 3.0, STAGE + 8.0),
                 (-94.0, -84.0, UP + 3.0, UP + 8.0), (-80.0, -72.0, UP + 3.0, UP + 8.0)]
    for x, out in ((X0 + T / 2.0, -1), (X1 - T / 2.0, 1)):
        east = out > 0
        wall_with(b, "z", x, T, Z0, BACK_Z - P / 2.0, 0.0, BACK_TOP, BRICK,
                  [(-64.0, -58.0, STAGE, STAGE + 9.0), (-94.0, -80.0, STAGE, STAGE + 16.0)] if east else [],
                  [] if east else west_back, frame=CREAM, out=out)
        wall_with(b, "z", x, T, BACK_Z - P / 2.0, ARCH_Z + T / 2.0, 0.0, STAGE_TOP, BRICK, (), (), frame=CREAM, out=out)
        doors = [(2.5, 7.5, 0.0, 9.0)] + ([(64.0, 70.0, GALLERY, GALLERY + 9.0)] if east else [])
        wins = [(56.0, 62.0, FOYER + 3.0, FOYER + 10.0), (72.0, 77.0, FOYER + 3.0, FOYER + 10.0)]
        if not east:
            wins.append((60.0, 72.0, GALLERY + 3.0, GALLERY + 8.0))
        wall_with(b, "z", x, T, ARCH_Z + T / 2.0, Z1, 0.0, HOUSE_TOP, STUCCO, doors, wins, frame=GILT, out=out)
    wall_with(b, "x", Z0 + T / 2.0, T, IX0, IX1, 0.0, BACK_TOP, BRICK, (),
              [(-62.0, -52.0, STAGE + 3.0, STAGE + 8.0), (-38.0, -28.0, STAGE + 3.0, STAGE + 8.0),
               (-8.0, 8.0, STAGE + 3.0, STAGE + 8.0), (-62.0, -52.0, UP + 3.0, UP + 8.0),
               (-38.0, -28.0, UP + 3.0, UP + 8.0), (-8.0, 8.0, UP + 3.0, UP + 8.0)], frame=CREAM, out=-1)
    wall_with(b, "x", Z1 - T / 2.0, T, IX0, IX1, 0.0, HOUSE_TOP, STUCCO, [(-10.0, 10.0, FOYER, FOYER + 12.0)],
              [(-56.0, -44.0, FOYER + 3.0, FOYER + 10.0), (-36.0, -28.0, FOYER + 3.0, FOYER + 10.0),
               (28.0, 36.0, FOYER + 3.0, FOYER + 10.0), (44.0, 56.0, FOYER + 3.0, FOYER + 10.0),
               (-56.0, -44.0, GALLERY + 3.0, GALLERY + 8.0), (-34.0, -26.0, GALLERY + 3.0, GALLERY + 8.0),
               (26.0, 34.0, GALLERY + 3.0, GALLERY + 8.0), (44.0, 56.0, GALLERY + 3.0, GALLERY + 8.0)],
              frame=GILT, out=1)
    # inside: the back wall of the stage, the proscenium, the corridor and
    # the rooms behind it, the back of the house
    wall_with(b, "x", BACK_Z, P, IX0, IX1, STAGE, STAGE_TOP, BRICK,
              [(-40.0, -32.0, STAGE, STAGE + 10.0), (50.0, 62.0, STAGE, STAGE + 11.0), (-14.0, -8.0, UP, UP + 9.0),
               (8.0, 14.0, UP, UP + 9.0)], (), frame=WOOD)
    wall_with(b, "x", ARCH_Z, T, IX0, IX1, STAGE, STAGE_TOP, CREAM,
              [(-30.0, 30.0, STAGE, 28.0), (-46.0, -40.0, STAGE, STAGE + 10.0), (40.0, 46.0, STAGE, STAGE + 10.0)],
              (), frame=GILT, trims=False)
    for a in (-46.0, 40.0):
        trim(b, "x", ARCH_Z, T, a, a + 6.0, STAGE, STAGE + 10.0, GILT)
    wall_with(b, "x", DOCK_Z, P, IX0, IX1, STAGE, UP - 0.6, CREAM,
              [(-60.0, -54.0, STAGE, STAGE + 9.0), (-36.0, -30.0, STAGE, STAGE + 9.0),
               (PEN_DOOR[0], PEN_DOOR[1], STAGE, STAGE + 9.0), (50.0, 62.0, STAGE, STAGE + 10.5)], (), frame=WOOD)
    wall_with(b, "x", DOCK_Z, P, IX0, IX1, UP, BACK_TOP, CREAM,
              [(-40.0, -34.0, UP, UP + 9.0), (-6.0, 0.0, UP, UP + 9.0)], [(30.0, 46.0, UP + 3.0, UP + 8.0)], frame=WOOD)
    wall_with(b, "z", -44.0, P, IZ0, DOCK_Z - P / 2.0, STAGE, UP - 0.6, CREAM, [(-80.0, -74.0, STAGE, STAGE + 9.0)], (),
              frame=WOOD)
    for x in (-20.0, 20.0):
        wall_with(b, "z", x, P, IZ0, DOCK_Z - P / 2.0, STAGE, UP - 0.6, CREAM, (), (), frame=WOOD)
    wall_with(b, "z", -20.0, P, IZ0, DOCK_Z - P / 2.0, UP, BACK_TOP, CREAM, [(-92.0, -86.0, UP, UP + 9.0)], (),
              frame=WOOD)
    wall_with(b, "z", 20.0, P, IZ0, DOCK_Z - P / 2.0, UP, BACK_TOP, CREAM, (), [(-90.0, -76.0, UP + 3.0, UP + 8.0)],
              frame=WOOD)
    house_doors = []
    for a, c in ((-34.0, -26.0), (-6.0, 6.0), (26.0, 34.0)):
        house_doors += [(a, c, FOYER, FOYER + 9.0), (a, c, GALLERY, GALLERY + 9.0)]
    wall_with(b, "x", HOUSE_Z, P, IX0, IX1, FOYER, HOUSE_TOP, CREAM, house_doors, (), frame=GILT)
    # the floors: the stage and backstage solid at 4 round the hollow under
    # the stage; the stage's boards over it, with the star trap
    for piece in carve(rect(IX0, IX1, IZ0, -6.0), [UNDER]):
        slab(b, piece, STAGE, STAGE, "#3a2a1e")
    for piece in carve(UNDER, [TRAP]):
        slab(b, piece, STAGE, 0.6, "#3a2a1e")
    for piece in carve(rect(IX0, IX1, BACK_Z + P / 2.0, -6.0), [TRAP]):
        tiled(b, piece, STAGE, "#4a3424", "planks", 8.0)
    tiled(b, rect(IX0, IX1, DOCK_Z + P / 2.0, BACK_Z - P / 2.0), STAGE, "#6a5040", "planks", 8.0)
    tiled(b, rect(IX0, -44.3, IZ0, DOCK_Z - P / 2.0), STAGE, "#c8c0b0", "tiles", 6.0)
    tiled(b, rect(-43.7, -20.3, IZ0, DOCK_Z - P / 2.0), STAGE, "#c8c0b0", "tiles", 6.0)
    tiled(b, PEN, STAGE, "#4a6a4a", "paisley", 10.0)
    tiled(b, rect(20.3, IX1, IZ0, DOCK_Z - P / 2.0), STAGE, "#6a5a48", "planks", 8.0)
    # upstairs: over the rooms (not the scene dock) and the corridor, the
    # stair well left open; the paint bridge along the back of the stage
    slab(b, rect(IX0, 20.3, IZ0, DOCK_Z - P / 2.0), UP, 0.6, "#5a4a3a")
    for piece in carve(rect(IX0, IX1, DOCK_Z - P / 2.0, BACK_Z - P / 2.0), [WELL]):
        slab(b, piece, UP, 0.6, "#5a4a3a")
        tiled(b, piece, UP, "#6a5040", "planks", 8.0)
    tiled(b, rect(IX0, -20.3, IZ0, DOCK_Z - P / 2.0), UP, "#7a2a3a", "paisley", 10.0)
    tiled(b, rect(-19.7, 20.3, IZ0, DOCK_Z - P / 2.0), UP, "#8a7a68", "planks", 8.0)
    slab(b, rect(IX0, IX1, BRIDGE_Z[0], BRIDGE_Z[1]), UP, 0.6, WOOD_DARK)
    # the stalls: the rake, the side aisles by the pit, the crossover and
    # the foyer, the portico outside the doors and its steps
    for z0, z1, top in ROWS:
        slab(b, rect(IX0, IX1, z0, z1), top, top, "#4a1a2a")
        tiled(b, rect(IX0, IX1, z0, z1), top, "#8a2a3a", "paisley", 11.0)
    for x0, x1 in ((IX0, -30.0), (30.0, IX1)):
        slab(b, rect(x0, x1, -6.0, 2.0), 0.4, 0.4, "#4a1a2a")
        tiled(b, rect(x0, x1, -6.0, 2.0), 0.4, "#8a2a3a", "paisley", 10.0)
    slab(b, rect(IX0, IX1, 46.0, IZ1), FOYER, FOYER, "#5a3a2a")
    tiled(b, rect(IX0, IX1, 46.0, HOUSE_Z - P / 2.0), FOYER, "#8a2a3a", "paisley", 10.0)
    tiled(b, rect(IX0, IX1, HOUSE_Z + P / 2.0, IZ1), FOYER, "#e8dcc0", "tiles", 8.0)
    slab(b, rect(-28.0, 28.0, Z1, 90.0), FOYER, FOYER, STONE)
    tiled(b, rect(-28.0, 28.0, Z1, 90.0), FOYER, "#d8d0c0", "tiles", 8.0)
    flight(b, "z", 96.0, 90.0, -24.0, 24.0, PAVE, FOYER, STONE, fill=0.0, rise=1.2)
    # the dress circle, the boxes, the landing and the upper foyer, the
    # twin stairs up from the foyer
    for z0, z1, top in CIRCLE:
        slab(b, rect(IX0, IX1, z0, z1), top, 1.2, "#4a1a2a")
        tiled(b, rect(IX0, IX1, z0, z1), top, "#8a2a3a", "paisley", 10.0)
    for x0, x1 in ((IX0, -56.0), (56.0, IX1)):
        slab(b, rect(x0, x1, 4.0, 30.0), CIRCLE[0][2], 1.2, "#4a1a2a")
        tiled(b, rect(x0, x1, 4.0, 30.0), CIRCLE[0][2], "#8a2a3a", "paisley", 10.0)
    for area in (rect(IX0, IX1, HOUSE_Z + P / 2.0, 56.0), rect(IX0, -40.0, 56.0, IZ1), rect(40.0, IX1, 56.0, IZ1)):
        slab(b, area, GALLERY, 0.6, "#4a1a2a")
        tiled(b, area, GALLERY, "#8a2a3a", "paisley", 10.0)
    for x in (-24.0, 18.0):
        flight(b, "z", IZ1, 56.0, x, x + 6.0, FOYER, GALLERY, VELVET, fill=FOYER, rise=1.2)
    # the flies: stairs up from the paint bridge, the galleries and the
    # bridge across the stage
    flight(b, "z", BRIDGE_Z[1], FLY_Z[0], IX0, IX0 + 6.0, UP, FLY, WOOD, fill=STAGE)
    flight(b, "z", BRIDGE_Z[1], FLY_Z[0], IX1 - 6.0, IX1, UP, FLY, WOOD, fill=STAGE)
    for area in (rect(IX0, IX0 + 8.0, FLY_Z[0], ARCH_Z - T / 2.0), rect(IX1 - 8.0, IX1, FLY_Z[0], ARCH_Z - T / 2.0),
                 rect(IX0 + 8.0, IX1 - 8.0, FLY_Z[0], FLY_Z[1])):
        slab(b, area, FLY, 0.6, WOOD_DARK)
    # the stair from the corridor up to the first floor
    flight(b, "x", WELL[0], WELL[1], WELL[2], WELL[3], STAGE, UP, WOOD, fill=STAGE)
    # the roofs
    slab(b, rect(X0, X1, Z0, BACK_Z - P / 2.0), BACK_TOP + 0.8, 0.8, "#3a3a40")
    slab(b, rect(X0, X1, BACK_Z - P / 2.0, ARCH_Z + T / 2.0), STAGE_TOP + 1.0, 1.0, "#3a3a40")
    slab(b, rect(X0, X1, ARCH_Z + T / 2.0, Z1), HOUSE_TOP + 1.0, 1.0, "#4a4a52")
    for x, z in ((-50.0, -90.0), (40.0, -90.0)):
        b.box([x, BACK_TOP + 0.8 + 4.0, z], [3.0, 8.0, 3.0], BRICK)
        b.cyl([x, BACK_TOP + 0.8 + 8.4, z], [1.4, 0.8, 1.4], "#a85a3a")


def _rails(b: ArenaArea) -> None:
    """Balustrades: the pit, the circle and the boxes, the landing and the
    galleries, the paint bridge and the flies, the stair well."""
    rail(b, "x", 2.25, -30.0, 30.0, 0.4, GILT, h=2.4, t=0.5)
    for x in (-30.25, 30.25):
        rail(b, "z", x, -6.0, 2.0, 0.4, GILT, h=2.4, t=0.5)
    rail(b, "x", 30.25, -56.0, 56.0, CIRCLE[0][2], GILT, h=3.0, t=0.5)
    for x in (-55.75, 55.75):
        rail(b, "z", x, 4.0, 30.0, CIRCLE[0][2], GILT, h=3.0, t=0.5)
    rail(b, "x", 4.25, IX0, -56.0, CIRCLE[0][2], GILT, h=3.0, t=0.5)
    rail(b, "x", 4.25, 56.0, IX1, CIRCLE[0][2], GILT, h=3.0, t=0.5)
    for a, c in ((-40.0, -24.0), (-18.0, 18.0), (24.0, 40.0)):
        rail(b, "x", 55.75, a, c, GALLERY, GILT, h=3.0, t=0.5)
    for x in (-40.25, 40.25):
        rail(b, "z", x, 56.0, IZ1, GALLERY, GILT, h=3.0, t=0.5)
    rail(b, "x", BRIDGE_Z[1] - 0.25, IX0 + 6.0, IX1 - 6.0, UP, BLACK, h=3.0, t=0.5)
    rail(b, "x", FLY_Z[0] + 0.25, IX0 + 6.0, IX1 - 6.0, FLY, BLACK, h=3.0, t=0.5)
    rail(b, "x", FLY_Z[1] - 0.25, IX0 + 8.0, IX1 - 8.0, FLY, BLACK, h=3.0, t=0.5)
    for x in (IX0 + 7.75, IX1 - 7.75):
        rail(b, "z", x, FLY_Z[1], ARCH_Z - T / 2.0, FLY, BLACK, h=3.0, t=0.5)
    rail(b, "x", WELL[3] + 0.25, WELL[0] - 0.5, WELL[1], UP, WOOD, h=3.0, t=0.5)
    rail(b, "z", WELL[0] - 0.25, WELL[2], WELL[3], UP, WOOD, h=3.0, t=0.5)


# ================================================================ the house
def _house(b: ArenaArea) -> None:
    """The auditorium: seats in the stalls and the circle, the boxes'
    chairs and canopies, gilt pilasters and damask, the proscenium's gilt,
    the painted dome and the great chandelier."""
    for z0, z1, top in ROWS + CIRCLE:
        for a, c in BLOCKS:
            stamp(b, seat_row(c - a), (a + c) / 2.0, z0 + 1.6, top)
    for sx in (-1.0, 1.0):
        q = 1 if sx < 0 else 3
        for z in (10.0, 22.0):
            place(b, "armchair", sx * 62.0, z, CIRCLE[0][2], q)
        place(b, "side_table", sx * 64.0, 16.0, CIRCLE[0][2])
        b.box([sx * (IX1 + 56.0) / 2.0, 29.0, 17.0], [IX1 - 56.0, 2.0, 26.0], VELVET)
        b.box([sx * 56.2, 27.7, 17.0], [0.4, 0.6, 26.0], GILT)
        wall = sx * IX1
        facing = "x+" if sx < 0 else "x-"
        for z, bottom in ((-8.0, STAGE), (5.0, ROWS[0][2]), (16.0, ROWS[2][2]), (27.0, ROWS[4][2]), (38.0, ROWS[6][2])):
            b.box([wall - sx * 0.3, (bottom + HOUSE_TOP) / 2.0, z], [0.6, HOUSE_TOP - bottom, 1.6], GILT)
            b.sphere([wall - sx * 0.9, 14.0, z], [0.6, 0.8, 0.6], GAS, collide=False, material="neon")
        for z0, z1 in ((-8.0, 5.0), (5.0, 16.0), (16.0, 27.0), (27.0, 38.0), (38.0, 49.0)):
            flat(b, wall, 11.5, (z0 + z1) / 2.0, z1 - z0 - 2.0, 7.0, DAMASK, "filigree", facing, depth=0.1, collide=False)
            flat(b, wall, 24.7, (z0 + z1) / 2.0, z1 - z0 - 2.0, 5.4, DAMASK, "filigree", facing, depth=0.1, collide=False)
    flat(b, IX1, 24.0, 17.0, 6.0, 4.0, GILT, "ea26_crest", "x-", depth=0.15)
    # the proscenium's gilt: pilasters, the band over the arch, the crest
    for x in (-31.0, 31.0):
        b.box([x, (STAGE + 28.0) / 2.0, ARCH_Z + T / 2.0 + 0.2], [2.0, 28.0 - STAGE, 0.4], GILT, material="metal")
    b.box([0.0, 29.0, ARCH_Z + T / 2.0 + 0.2], [64.0, 2.0, 0.4], GILT, material="metal")
    flat(b, 0.0, 31.0, ARCH_Z + T / 2.0 + 0.4, 10.0, 2.0, GILT, "ea26_filigree", "z+", depth=0.1, collide=False)
    b.box([0.0, 26.0, ARCH_Z - T / 2.0 - 0.2], [62.0, 4.0, 0.4], VELVET)
    # the dome: a gilt ring round a painted sky, and the chandelier
    b.add("torus", [0.0, HOUSE_TOP - 0.6, 16.0], [44.0, 1.2, 44.0], GILT, collide=False, material="metal")
    b.cyl([0.0, HOUSE_TOP - 0.05, 16.0], [40.0, 0.1, 40.0], "#2a3a7a", decal="starfield", collide=False)
    chandelier(b, 0.0, 16.0, HOUSE_TOP, 7.0, 5.0)
    # the house lights' sconces on the circle front
    for x in (-40.0, -20.0, 0.0, 20.0, 40.0):
        b.box([x, 17.0, 29.8], [1.6, 1.2, 0.4], GILT, collide=False)


# ================================================================ the foyer
def _foyer(b: ArenaArea) -> None:
    """The foyer: the box office, the cloakroom, the stalls bar, the Bard
    on his plinth, sofas and palms, posters; upstairs the circle bar and
    the salon; the portico outside, its canopy and the name."""
    y = FOYER
    stamp(b, [B(0.0, 0.0, 0.0, 10.0, 3.6, 3.0, WOOD), B(0.0, 3.6, 0.6, 9.6, 3.8, 0.2, "#cfe8ff", m="glass", a=0.45),
              B(0.0, 3.6, -1.3, 10.0, 3.8, 0.4, WOOD), B(-4.8, 3.6, -0.35, 0.4, 3.8, 1.7, WOOD),
              B(4.8, 3.6, -0.35, 0.4, 3.8, 1.7, WOOD), B(0.0, 7.4, -0.2, 10.6, 1.0, 3.6, VELVET),
              B(0.0, 8.4, -0.2, 10.6, 1.6, 0.4, GILT, dec=sign_decal("BOX OFFICE", GILT, VELVET, 6.6))],
          -58.0, 70.0, y, 1)
    stamp(b, fx.counter(10.0, 3.0, body=WOOD, top=GILT, doors=VELVET), -62.0, 57.0, y, 1)
    stamp(b, costume_rail(9.0, ["#2a2a3a", "#3a2a2a", "#1a1a1a", "#4a3a2a"]), -66.2, 57.0, y, 1)
    wall_sign(b, IX0 + 0.35, 15.0, 57.0, 8.0, 1.6, sign_decal("CLOAKROOM", VELVET, GILT, 5.0), "x+", VELVET)
    # the stalls bar
    stamp(b, fx.counter(16.0, 3.6, body=WOOD_DARK, top=GILT, doors=VELVET), 58.0, 66.0, y, 3)
    stamp(b, fx.shelf_unit(14.0, 3, d=2.0, colour=WOOD_DARK, metal=False), IX1 - 1.0, 66.0, y, 3)
    flat(b, IX1, y + 13.0, 66.0, 12.0, 3.6, "#cfe8ff", "mirror", "x-", depth=0.1, collide=False)
    wall_sign(b, IX1 - 0.35, 17.6, 66.0, 10.0, 1.6, sign_decal("STALLS BAR", VELVET, GILT, 6.2), "x-", VELVET)
    tops = fx.shelf_tops(3)
    for k, z in enumerate((61.0, 64.0, 68.0, 71.0)):
        place(b, "wine_bottle", IX1 - 1.0, z, y + tops[1 + k % 2])
        place(b, "bar_stool", 54.0, z - 1.0, y)
    for x, z in ((46.0, 60.0), (46.0, 72.0)):
        place(b, "side_table", x, z, y)
        place(b, "champagne_bucket", x + 3.0, z, y)
    # sofas along the back of the house, busts, the Bard, palms, posters
    for x in (-50.0, -12.0, 12.0, 50.0):
        stamp(b, fx.sofa(VELVET, 9.0, 3.6), x, HOUSE_Z + P / 2.0 + 1.8, y)
    for x in (-30.0, 30.0):
        stamp(b, fx.plinth(3.0, 4.0, "#e8e4dc"), x, 66.0, y)
        place(b, "marble_bust", x, 66.0, y + 4.2)
    stamp(b, [B(0.0, 0.0, 0.0, 6.0, 4.0, 6.0, "#d8d4cc"), B(0.0, 4.0, 0.0, 6.6, 0.4, 6.6, STONE),
              B(0.0, 4.4, 0.0, 2.6, 4.0, 1.6, "#c8c4b8"), B(0.0, 8.4, 0.0, 3.0, 3.0, 1.8, "#c8c4b8"),
              C(0.0, 11.2, 0.0, 2.6, 0.5, 2.6, "#e8e4dc"), S(0.0, 11.5, 0.0, 1.8, 2.0, 1.8, "#c8c4b8"),
              B(1.8, 9.6, 0.8, 0.8, 0.8, 2.4, "#c8c4b8"), S(1.8, 10.0, 2.2, 1.0, 1.0, 1.0, "#e8e4dc")], 0.0, 68.0, y)
    flat(b, 0.0, y + 2.0, 71.0, 4.4, 1.2, GILT, sign_decal("SHAKESPEARE", GILT, BLACK, 3.6), "z+", depth=0.1)
    for x in (-14.0, 14.0):
        place(b, "fern", x, 76.0, y)
        place(b, "stanchion", x * 0.6, 60.0, y)
    for x, title, colour in ((-62.0, "HAMLET", "#1a1a2a"), (-40.0, "THE MIKADO", "#5a1a2a"),
                             (40.0, "PETER PAN", "#1a3a5a"), (62.0, "MACBETH", "#2a1a1a")):
        flat(b, x, y + 7.0, IZ1, 5.0, 7.0, colour, sign_decal(title, colour, GILT, 0.7), "z-", depth=0.15)
    for x, z in ((0.0, 62.0), (-30.0, 72.0), (30.0, 72.0)):
        chandelier(b, x, z, HOUSE_TOP, 5.0, 2.6)
    # upstairs: the circle bar (west), the salon (east), the landing
    g = GALLERY
    stamp(b, fx.counter(10.0, 3.6, body=WOOD_DARK, top=GILT, doors=VELVET), -63.0, 72.5, g, 2)
    stamp(b, fx.shelf_unit(10.0, 3, d=2.0, colour=WOOD_DARK, metal=False), -63.0, IZ1 - 1.0, g, 2)
    for x in (-66.0, -62.5, -59.0):
        place(b, "bar_stool", x, 68.5, g)
    for x, z in ((-50.0, 62.0), (-50.0, 72.0)):
        place(b, "side_table", x, z, g)
        place(b, "armchair", x - 3.2, z, g, 1)
    stamp(b, piano(), 54.0, 66.0, g, 3)
    stamp(b, fx.sofa("#5a2a4a", 9.0, 3.6), 52.0, 76.0, g, 2)
    for z, key in ((58.0, "armchair"), (74.0, "floor_lamp")):
        place(b, key, 64.0, z, g, 3)
    for z in (58.0, 75.0):
        flat(b, IX1, g + 6.0, z, 4.0, 5.0, "#3a2a1a", "portrait", "x-", depth=0.15)
    for x in (-12.0, 12.0):
        stamp(b, fx.sofa(VELVET, 9.0, 3.6), x, HOUSE_Z + P / 2.0 + 1.8, g)
    for x in (-50.0, 50.0):
        place(b, "potted_plant", x, 53.0, g)
    # outside: the canopy and its posts, the facade's pilasters, the
    # cornice and the parapet with the name, playbills
    b.box([0.0, 17.6, 85.0], [56.0, 1.2, 10.0], IRON)
    b.box([0.0, 20.0, 89.7], [56.0, 3.6, 0.6], "#1a1a2a")
    letters(b, 0.0, 20.0, 90.0, "HAMLET", 2.6, "#1a1a2a", GAS, "z+", depth=0.3)
    b.box([0.0, 16.9, 85.0], [50.0, 0.2, 0.4], GAS, material="neon", collide=False)
    for x in (-26.0, -9.0, 9.0, 26.0):
        b.cyl([x, (y + 17.0) / 2.0, 88.6], [0.8, 17.0 - y, 0.8], IRON)
    for x in (-62.0, -40.0, -22.0, 22.0, 40.0, 62.0):
        b.box([x, (18.2 + HOUSE_TOP) / 2.0, Z1 + 0.3], [2.0, HOUSE_TOP - 18.2, 0.6], CREAM)
    b.box([0.0, HOUSE_TOP + 0.5, Z1 + 0.5], [X1 - X0 + 1.0, 1.0, 1.0], CREAM)
    b.box([0.0, HOUSE_TOP + 3.0, Z1 - T / 2.0], [X1 - X0, 4.0, T], STUCCO)
    letters(b, 0.0, HOUSE_TOP + 3.0, Z1, "THEATRE ROYAL", 3.0, STUCCO, GILT, "z+", depth=0.3)
    for k, w in enumerate((30.0, 18.0, 8.0)):
        b.box([0.0, HOUSE_TOP + 6.0 + k * 2.0, Z1 - T / 2.0], [w, 2.0, T], STUCCO)
    flat(b, 0.0, HOUSE_TOP + 8.0, Z1, 5.0, 3.6, GILT, "ea26_crest", "z+", depth=0.2)
    for x, yy, zz, title, colour in ((-15.0, y + 6.0, Z1, "TONIGHT", "#5a1a2a"), (15.0, y + 6.0, Z1, "HAMLET", "#1a1a2a"),
                                     (-40.0, PAVE + 5.0, Z1 + 0.3, "THE MIKADO", "#2a3a5a"),
                                     (40.0, PAVE + 5.0, Z1 + 0.3, "PETER PAN", "#2a4a2a")):
        flat(b, x, yy, zz, 5.0, 7.0, colour, sign_decal(title, colour, GILT, 0.7), "z+", depth=0.15)
    for x0, x1 in ((X0, -28.0), (28.0, X1)):
        b.box([(x0 + x1) / 2.0, (PAVE + FOYER) / 2.0, Z1 + 0.15], [x1 - x0, FOYER - PAVE, 0.3], "#c8b898")
    for x in (-20.0, 20.0):
        flat(b, x, 25.0, Z1, 2.4, 11.0, VELVET, "ea26_crest", "z+", depth=0.1, collide=False)
    # inside: marble columns under the galleries, mirrors, drapes by the doors
    for x in (-41.2, 41.2):
        for z in (60.0, 68.0, 76.0):
            b.box([x, y + 0.4, z], [3.0, 0.8, 3.0], STONE)
            b.cyl([x, (y + 0.8 + GALLERY - 1.8) / 2.0, z], [2.4, GALLERY - 1.8 - y - 0.8, 2.4], "#e8e4dc")
            b.box([x, GALLERY - 1.2, z], [3.0, 1.2, 3.0], GILT)
    for x in (-30.0, 30.0):
        b.box([x, y + 0.4, 54.8], [3.0, 0.8, 2.4], STONE)
        b.cyl([x, (y + 0.8 + GALLERY - 1.8) / 2.0, 54.8], [2.2, GALLERY - 1.8 - y - 0.8, 2.2], "#e8e4dc")
        b.box([x, GALLERY - 1.2, 54.8], [3.0, 1.2, 2.4], GILT)
    for x in (-48.0, -16.0, 16.0, 48.0):
        flat(b, x, y + 8.0, HOUSE_Z + P / 2.0, 6.0, 5.0, "#cfe8ff", "mirror", "z+", depth=0.1, collide=False)
    for a, c in ((-34.0, -26.0), (-6.0, 6.0), (26.0, 34.0)):
        for x in (a - 1.4, c + 1.4):
            flat(b, x, y + 5.0, HOUSE_Z + P / 2.0, 1.6, 10.0, VELVET, "", "z+", depth=0.1, collide=False)


# ================================================================ the stage
def _stage(b: ArenaArea) -> None:
    """Elsinore on the stage (the rostrum and its steps, the battlements
    with a gate, towers, two thrones), the footlights; the wings: booms of
    lanterns, flats stacked, props tables, the quick-change booth, costume
    rails, the prompt desk, the wind machine and the thunder sheet; up
    above the pin rail and its ropes, the grid."""
    s = STAGE
    slab(b, rect(-26.0, 26.0, -49.0, -38.0), s + 4.0, 4.0, "#5a5048")
    tiled(b, rect(-26.0, 26.0, -49.0, -38.0), s + 4.0, "#7a7468", "sp_stone", 8.0)
    flight(b, "z", -30.0, -38.0, -5.0, 5.0, s, s + 4.0, "#5a5048", fill=s, rise=1.0)
    for near, far in ((-32.0, -26.0), (32.0, 26.0)):
        flight(b, "x", near, far, -46.0, -40.0, s, s + 4.0, "#5a5048", fill=s, rise=1.0)
    wall_with(b, "x", -48.4, 1.2, -26.0, 26.0, s + 4.0, s + 18.0, STONE, [(-4.0, 4.0, s + 4.0, s + 12.0)], (),
              frame="#6a6458")
    for x in range(-24, 25, 6):
        b.box([float(x), s + 19.0, -48.4], [3.0, 2.0, 1.2], STONE)
    for x in (-28.0, 28.0):
        b.box([x, s + 11.0, -48.4], [4.0, 22.0, 1.2], STONE)
        for dx in (-1.0, 1.0):
            b.box([x + dx, s + 23.0, -48.4], [1.4, 2.0, 1.2], STONE)
    for x in (-15.0, 15.0):
        flat(b, x, s + 11.0, -47.8, 21.0, 13.0, STONE, "sp_stone", "z+", depth=0.05, collide=False)
    for x0, x1, colour in ((-22.0, -12.0, VELVET), (12.0, 22.0, "#2a3a6a")):
        slab(b, rect(x0, x1, -32.0, -24.0), s + 1.2, 1.2, colour)
        stamp(b, throne(colour), (x0 + x1) / 2.0, -29.0, s + 1.2)
    b.box([0.0, s + 0.4, -6.5], [56.0, 0.8, 0.8], "#2a2a2a")
    b.box([0.0, s + 0.9, -6.3], [55.0, 0.2, 0.3], "#fff4c0", material="neon")
    # the backcloth under the paint bridge, the paint frame over it
    flat(b, 0.0, s + 5.6, BRIDGE_Z[0], 56.0, 11.0, "#1a2a5a", "starfield", "z+", depth=0.1, collide=False)
    flat(b, 0.0, 34.0, BRIDGE_Z[0], 70.0, 16.0, "#d8d0c0", "canvas", "z+", depth=0.1, collide=False)
    # the wings: lantern booms, flats, props tables, the booth, rails
    for x in (-34.0, 34.0):
        inward = -math.copysign(1.0, x)
        for z in (-18.0, -30.0, -44.0):
            b.cyl([x, s + 0.15, z], [1.6, 0.3, 1.6], IRON)
            b.cyl([x, s + 0.3 + 7.85, z], [0.4, 15.7, 0.4], IRON)
            for yy in (s + 7.0, s + 10.0, s + 13.0):
                b.box([x + inward * 0.7, yy, z], [1.0, 1.0, 1.0], BLACK)
                b.box([x + inward * 1.25, yy, z], [0.1, 0.8, 0.8], "#fff4c0", material="neon", collide=False)
    for x, dirn in ((IX0 + 0.2, 1.0), (IX1 - 0.2, -1.0)):
        for z in (-30.0, -20.0):
            for k in range(3):
                b.box([x + dirn * k * 1.4, s + 6.0, z], [0.4, 12.0, 8.0], ("#c8b890", "#8a9a7a", "#9a8a6a")[k])
    for x, z in ((-42.0, -40.0), (44.0, -24.0)):
        stamp(b, fx.table(8.0, 3.6, top=WOOD, legs=WOOD_DARK), x, z, s)
    for x, z, key in ((-44.5, -40.0, "prop_crown"), (-42.0, -40.0, "yorick_skull"), (-39.5, -40.0, "goblet"),
                      (41.5, -24.0, "feather_fan"), (44.0, -24.0, "top_hat"), (46.5, -24.0, "lantern")):
        place(b, key, x, z, s + 3.0)
    qx, qz = -46.0, -22.0
    b.box([qx - 3.0, s + 4.0, qz], [0.4, 8.0, 6.4], WOOD)
    for dz in (-3.0, 3.0):
        b.box([qx + 0.2, s + 4.0, qz + dz], [6.0, 8.0, 0.4], WOOD)
    b.box([qx + 2.6, s + 4.3, qz - 1.6], [0.3, 7.4, 2.4], VELVET)
    flat(b, qx - 2.8, s + 5.0, qz, 2.0, 4.0, "#cfe8ff", "mirror", "x+", depth=0.1, collide=False)
    place(b, "dress_form", qx - 1.0, qz + 1.0, s)
    for x in (-52.0, 52.0):
        stamp(b, costume_rail(10.0, [VELVET, "#2a3a6a", "#e8e0c8", "#3a5a3a"]), x, -48.0, s)
    stamp(b, [B(0.0, 0.0, 0.0, 3.0, 4.2, 2.0, WOOD_DARK), B(0.0, 4.2, 0.2, 3.4, 0.2, 2.4, WOOD_DARK),
              C(1.0, 4.4, -0.5, 0.2, 1.6, 0.2, IRON), S(1.0, 5.8, -0.2, 0.6, 0.5, 0.6, "#3a8a3a", m="neon")],
          34.0, -15.5, s, 3)
    place(b, "book_stack", 33.8, -15.0, s + 4.4)
    stamp(b, [B(-1.8, 0.0, 0.0, 0.4, 4.4, 3.0, WOOD), B(1.8, 0.0, 0.0, 0.4, 4.4, 3.0, WOOD),
              B(0.0, 0.0, 0.0, 3.2, 0.4, 3.0, WOOD)], 56.0, -40.0, s)
    b.box([64.0, s + 14.0, -20.0], [0.1, 10.0, 4.0], "#8a8a90", material="metal", collide=False)
    for dz in (-1.5, 1.5):
        b.cyl([64.0, (s + 19.0 + FLY - 0.6) / 2.0, -20.0 + dz], [0.1, FLY - 0.6 - s - 19.0, 0.1], IRON, collide=False)
    for x, z, key in ((-60.0, -40.0, "step_ladder"), (60.0, -52.0, "fire_extinguisher"), (-58.0, -16.0, "rope_coil"),
                      (58.0, -16.0, "stage_lantern"), (-36.0, -52.0, "stage_lantern"), (40.0, -40.0, "school_trunk"),
                      (-24.0, -52.0, "wine_crate"), (22.0, -52.0, "treasure_chest")):
        place(b, key, x, z, s)
    # the flies: the pin rail and its ropes, sandbags, the grid
    b.box([IX0 + 0.4, FLY + 1.7, -23.0], [0.8, 3.4, 18.0], WOOD)
    for k in range(18):
        b.cyl([IX0 + 0.4, (FLY + 3.4 + STAGE_TOP) / 2.0, -31.5 + k * 1.0], [0.12, STAGE_TOP - FLY - 3.4, 0.12],
              "#c8b890", collide=False)
    for x, z in ((IX1 - 1.4, -26.0), (IX1 - 1.4, -18.0), (IX0 + 3.0, -14.0)):
        b.box([x, FLY + 0.8, z], [1.6, 1.6, 1.6], "#8a7a5a")
    for x in (-40.0, -20.0, 0.0, 20.0, 40.0):
        b.box([x, STAGE_TOP - 1.0, (BRIDGE_Z[0] + ARCH_Z - T / 2.0) / 2.0], [1.0, 2.0, ARCH_Z - T / 2.0 - BRIDGE_Z[0]],
              IRON)
    for x in (-30.0, -10.0, 20.0, 40.0):
        place(b, "paint_can", x, BRIDGE_Z[0] + 2.0, UP)


# ================================================================ under the stage
def _under(b: ArenaArea) -> None:
    """The orchestra pit (the piano, the timpani, the harp, chairs and
    stands, the conductor's podium) and the dark under the stage: posts,
    the star trap's guides and winch, old scenery and forgotten props."""
    y = PIT_Y
    ceiling = STAGE - 0.6
    for x, z in ((-12.0, -32.0), (12.0, -32.0), (-12.0, -14.0), (12.0, -14.0)):
        b.box([x, (y + ceiling) / 2.0, z], [1.0, ceiling - y, 1.0], WOOD_DARK)
    for x, z in ((-2.4, -24.4), (2.4, -24.4), (-2.4, -19.6), (2.4, -19.6)):
        b.box([x, (y + ceiling) / 2.0, z], [0.4, ceiling - y, 0.4], IRON)
    stamp(b, [B(0.0, 0.0, 0.0, 3.0, 2.4, 2.0, IRON), C(0.0, 2.4, 0.0, 1.6, 1.4, 1.6, WOOD)], -7.0, -22.0, y)
    b.box([16.0, y + 1.0, -26.0], [6.0, 2.0, 4.0], "#5a4a3a")
    b.box([16.5, y + 2.8, -26.5], [4.0, 1.6, 3.0], "#6a5a4a")
    for x, z, key, q in ((-20.0, -36.0, "mummy_case", 0), (-15.0, -37.0, "treasure_chest", 0),
                         (18.0, -36.0, "cauldron", 0), (20.0, -18.0, "rope_coil", 0), (-20.0, -20.0, "school_trunk", 1),
                         (8.0, -37.0, "candelabra", 0), (-8.0, -10.0, "wine_crate", 0), (12.0, -10.0, "yorick_skull", 0),
                         (-18.0, -10.0, "suitcase", 0)):
        place(b, key, x, z, y, q)
    b.cyl([0.0, ceiling - 0.15, -32.0], [0.1, 0.3, 0.1], IRON, collide=False)
    b.sphere([0.0, ceiling - 0.5, -32.0], [0.4, 0.4, 0.4], GAS, collide=False, material="neon")
    # the pit
    stamp(b, [B(0.0, 0.0, 0.0, 3.0, 1.0, 2.4, WOOD_DARK)], 0.0, 0.4, y)
    b.box([0.0, y + 1.6, -1.2], [0.2, 3.2, 0.2], IRON)
    b.box([0.0, y + 3.4, -1.2], [1.4, 1.0, 0.1], IRON)
    stamp(b, piano(), -24.0, -2.0, y, 1)
    for x, z in ((22.0, -1.0), (25.6, -2.2)):
        b.cyl([x, y + 1.3, z], [2.6, 2.6, 2.6], "#c88a3a", material="metal")
    stamp(b, [B(0.0, 0.0, 0.0, 1.6, 0.6, 1.2, GILT), B(0.6, 0.6, 0.0, 0.3, 5.4, 0.3, GILT),
              B(-0.2, 6.0, 0.0, 1.9, 0.4, 0.3, GILT)], 27.6, -4.6, y)
    for x in (-15.0, -10.0, -5.0, 5.0, 10.0, 15.0):
        stamp(b, chair(), x, -4.0, y)
        b.box([x, y + 1.6, -2.2], [0.2, 3.2, 0.2], IRON)
        b.box([x, y + 3.4, -2.2], [1.4, 1.0, 0.1], IRON)


# ================================================================ backstage
def _backstage(b: ArenaArea) -> None:
    """The corridor, the dressing rooms, the green room, the scene dock;
    upstairs the star's dressing room and the wardrobe."""
    s, u = STAGE, UP
    corr = DOCK_Z + P / 2.0
    flat(b, -20.0, s + 6.0, BACK_Z - P / 2.0, 6.0, 4.0, "#8a6a4a", sign_decal("CALL BOARD", "#8a6a4a", CREAM, 1.5),
         "z-", depth=0.15)
    wall_sign(b, -44.5, s + 7.0, BACK_Z - P / 2.0 - 0.35, 5.0, 1.4, sign_decal("SILENCE", "#8a1a1a", CREAM, 3.6),
              "z-", "#8a1a1a")
    b.box([10.0, s + 5.0, corr + 0.2], [6.0, 0.3, 0.4], "#a82a2a")
    for k in range(4):
        b.cyl([7.8 + k * 1.5, s + 5.65, corr + 0.2], [0.8, 1.0, 0.8], "#c82a2a")
    for x, key in ((-10.0, "hose_reel"), (24.0, "fire_extinguisher"), (-64.0, "laundry_basket"), (64.0, "bin")):
        place(b, key, x, corr + 1.4, s)
    stamp(b, fx.bench(6.0, wood=WOOD, iron=IRON), -24.0, BACK_Z - P / 2.0 - 1.4, s)
    # dressing room one (west) and two
    for z in (-94.0, -86.0):
        stamp(b, mirror_table(), -45.5, z, s, 3)
        place(b, "dining_chair", -49.0, z, s, 1)
        place(b, "phrenology_head", -45.5, z - 1.6, s + 3.0)
    for z in (-94.0, -86.0, -78.0):
        stamp(b, mirror_table("#6a4a34"), -21.5, z, s, 3)
        place(b, "makeup_case", -21.5, z + 1.6, s + 3.0)
    stamp(b, costume_rail(8.0, [VELVET, "#e8e0c8", "#2a3a6a"]), -64.0, -78.0, s)
    stamp(b, costume_rail(8.0, ["#3a5a3a", GILT, "#5a2a4a"]), -32.0, -96.0, s)
    for x, z, key in ((-64.0, -94.0, "dress_form"), (-56.0, -96.0, "hatbox"), (-36.0, -80.0, "feather_fan"),
                      (-30.0, -86.0, "dress_form"), (-60.0, -86.0, "umbrella_stand")):
        place(b, key, x, z, s)
    # the green room (the pen)
    stamp(b, fx.sofa("#3a5a3a", 9.0, 3.6), -17.7, -84.0, s, 1)
    stamp(b, [B(0.0, 0.0, 0.0, 6.0, 5.0, 2.4, WOOD_DARK), B(0.0, 2.6, 1.2, 5.6, 0.3, 0.8, "#f4f0e8")], -8.0, IZ0 + 1.2, s)
    stamp(b, fx.table(6.0, 3.0, top=WOOD, legs=WOOD_DARK), 17.0, -84.0, s, 1)
    place(b, "coffee_pot", 17.0, -85.0, s + 3.0)
    place(b, "teacups", 17.0, -82.5, s + 3.0)
    flat(b, 10.0, s + 6.0, DOCK_Z - P / 2.0, 6.0, 4.0, "#8a6a4a", sign_decal("CALL BOARD", "#8a6a4a", CREAM, 1.5),
         "z-", depth=0.15)
    place(b, "armchair", 16.0, -94.0, s, 3)
    # the scene dock: racks of flats, the paint frame, rostra, shelves
    for x0 in (24.0, 36.0):
        for k in range(4):
            b.box([x0 + k * 1.6, s + 8.0, -88.0], [0.4, 16.0, 12.0], ("#c8b890", "#8a9a7a", "#9a8a6a", "#b8a8c8")[k])
    flat(b, 52.0, s + 12.0, IZ0, 28.0, 14.0, "#d8d0c0", "canvas", "z+", depth=0.1, collide=False)
    b.box([60.0, s + 1.0, -76.0], [8.0, 2.0, 8.0], WOOD)
    b.box([61.0, s + 3.0, -77.0], [6.0, 2.0, 6.0], "#6a4a30")
    b.box([62.0, s + 5.0, -78.0], [4.0, 2.0, 4.0], WOOD)
    stamp(b, fx.shelf_unit(12.0, 3, d=2.4, colour="#8a7a60", metal=False), 21.5, -80.0, s, 1)
    for k, key in enumerate(("prop_crown", "goblet", "candelabra")):
        place(b, key, 21.5, -84.0 + k * 4.0, s + fx.shelf_tops(3)[1 + k % 2])
    stamp(b, [M("disc", 0.0, 0.0, 0.0, 10.0, 10.0, 0.4, "#f4e8b0", turn=3)], IX1 - 0.3, -90.0, s)
    b.box([30.0, s + 7.0, -74.0], [6.0, 14.0, 0.4], "#3a6a3a")
    for x, z, key in ((46.0, -76.0, "step_ladder"), (44.0, -96.0, "paint_can"), (50.0, -96.0, "toolbox"),
                      (56.0, -96.0, "broomstick"), (30.0, -78.0, "box_pallet")):
        place(b, key, x, z, s)
    # upstairs: the star's dressing room
    stamp(b, mirror_table("#f0e0e8"), -21.5, -78.0, u, 3)
    stamp(b, fx.sofa(VELVET, 9.0, 3.6), IX0 + 1.8, -88.0, u, 1)
    stamp(b, fx.wardrobe(WOOD, 6.0, 9.0, 2.4), -46.0, IZ0 + 1.2, u)
    for k, dz in enumerate((-1.5, 0.0, 1.5)):
        b.box([-40.0 + k * 0.35, u + 3.5, -84.0 + dz * 2.0], [0.3, 7.0, 3.0], "#e8d0b0")
    for x, z, key in ((-30.0, -94.0, "dress_form"), (-56.0, -76.0, "bouquet"), (-24.0, -92.0, "rose_vase"),
                      (-50.0, -90.0, "champagne_bucket"), (-36.0, -74.0, "hatbox"), (-60.0, -96.0, "feather_fan")):
        place(b, key, x, z, u)
    place(b, "bouquet", -21.5, -79.6, u + 3.0)
    # the wardrobe department
    for x in (-8.0, 8.0):
        for z in (-92.0, -82.0):
            stamp(b, costume_rail(12.0, [VELVET, "#2a3a6a", "#e8e0c8", "#5a2a4a", GILT, "#3a5a3a"]), x, z, u)
    stamp(b, fx.table(6.0, 3.6, top=WOOD, legs=WOOD_DARK), -14.0, -74.0, u)
    stamp(b, [B(0.0, 0.0, 0.0, 2.4, 0.4, 1.2, "#2a2a2a"), B(0.8, 0.4, 0.0, 0.6, 1.4, 1.0, "#2a2a2a"),
              B(-0.2, 1.8, 0.0, 2.6, 0.5, 1.0, "#2a2a2a")], -14.0, -74.0, u + 3.0)
    for x, z, key in ((6.0, -74.0, "dress_form"), (12.0, -74.0, "dress_form"), (16.0, -96.0, "hatbox"),
                      (-16.0, -96.0, "laundry_basket"), (14.0, -86.0, "top_hat")):
        place(b, key, x, z, u)
    for x in (-14.0, 14.0):
        stamp(b, fx.shelf_unit(8.0, 3, d=2.0, colour=WOOD, metal=False), x, IZ0 + 1.0, u)
    # the upstairs corridor
    for x, key in ((-56.0, "fire_extinguisher"), (-24.0, "laundry_basket"), (8.0, "school_trunk"), (56.0, "bin")):
        place(b, key, x, BACK_Z - P / 2.0 - 1.4, u)


# ================================================================ outside
def _outside(b: ArenaArea, rng: random.Random) -> None:
    """The pavement and the road, lamps, a poster pillar and a flower
    barrow, a motor cab; the little park to the west; the alley to the
    east with the stage door, the fire escape and the scene dock's lorry."""
    for piece in carve(rect(-HALF[0], HALF[0], Z1, 98.0), [rect(-28.0, 28.0, Z1, 96.0)]):
        slab(b, piece, PAVE, PAVE, "#8a8480")
    for x in (-90.0, -62.0, -36.0, 36.0, 62.0, 90.0):
        stamp(b, lamp_post(11.0), x, 97.0, PAVE)
    stamp(b, [C(0.0, 0.0, 0.0, 3.4, 9.0, 3.4, "#2a4a3a", dec="bigtop_poster", wrap=True),
              C(0.0, 9.0, 0.0, 3.8, 0.6, 3.8, "#2a4a3a"), K(0.0, 9.6, 0.0, 3.0, 1.6, 3.0, "#2a4a3a")], -50.0, 92.0, PAVE)
    stamp(b, [B(0.0, 1.2, 0.0, 5.0, 1.6, 3.0, WOOD), M("disc", -2.75, 0.0, 0.0, 2.4, 2.4, 0.3, IRON, turn=1),
              M("disc", 2.75, 0.0, 0.0, 2.4, 2.4, 0.3, IRON, turn=1)], 46.0, 91.0, PAVE)
    for dx in (-1.2, 1.2):
        place(b, "bouquet", 46.0 + dx, 91.0, PAVE + 2.8)
    stamp(b, [B(0.0, 1.2, 0.0, 4.0, 3.0, 9.0, "#1a1a2a"), B(0.0, 4.2, -1.0, 3.8, 2.6, 4.4, "#1a1a2a"),
              B(0.0, 4.6, 1.25, 3.6, 1.8, 0.1, "#9ab8d8"), S(-1.3, 2.4, 4.5, 0.8, 0.8, 0.4, GAS, m="neon"),
              S(1.3, 2.4, 4.5, 0.8, 0.8, 0.4, GAS, m="neon")]
          + [M("disc", sx * 2.15, 0.0, dz, 2.4, 2.4, 0.3, BLACK, turn=1) for sx in (-1.0, 1.0) for dz in (-3.0, 3.0)],
          74.0, 104.0, 0.0, 1)
    # the park
    slab(b, rect(-108.0, -76.0, -60.0, 76.0), PAVE, PAVE, "#4a6a3a")
    for x, z in ((-96.0, -40.0), (-84.0, -20.0), (-100.0, 2.0), (-86.0, 30.0), (-98.0, 52.0), (-82.0, 66.0)):
        stamp(b, tree(14.0 + (z % 3)), x, z, PAVE)
    for z in (-10.0, 16.0, 44.0):
        stamp(b, fx.bench(6.0), -79.0, z, PAVE, 1)
    stamp(b, [C(0.0, 0.0, 0.0, 10.0, 1.2, 10.0, STONE), C(0.0, 1.2, 0.0, 8.6, 0.3, 8.6, "#3a6a8a", m="glass"),
              C(0.0, 1.2, 0.0, 1.2, 3.0, 1.2, STONE), C(0.0, 4.2, 0.0, 4.0, 0.6, 4.0, STONE)], -92.0, 16.0, PAVE)
    # the alley: the stage door and its lamp, the fire escape, the dock
    flight(b, "x", 76.0, X1, -64.5, -57.5, 0.0, STAGE, STONE, fill=0.0, rise=1.0)
    wall_sign(b, X1 + 0.35, STAGE + 11.0, -61.0, 7.0, 1.4, sign_decal("STAGE DOOR", BLACK, CREAM, 5.0), "x+", BLACK)
    b.box([X1 + 0.4, STAGE + 9.6, -61.0], [0.8, 0.8, 0.8], GAS, material="neon")
    flight(b, "z", 30.0, 62.0, 71.0, 77.0, 0.0, GALLERY, IRON, fill=0.0, rise=1.2)
    slab(b, rect(X1, 78.0, 62.0, 72.0), GALLERY, 0.6, IRON)
    for z in (63.0, 71.0):
        b.cyl([77.4, (GALLERY - 0.6) / 2.0, z], [0.6, GALLERY - 0.6, 0.6], IRON)
    rail(b, "x", 71.75, X1, 78.0, GALLERY, IRON, h=3.0, t=0.5)
    rail(b, "z", 77.75, 62.0, 71.5, GALLERY, IRON, h=3.0, t=0.5)
    slab(b, rect(X1, 84.0, -96.0, -78.0), STAGE, STAGE, "#6a6a6a")
    flight(b, "z", -74.0, -78.0, 72.0, 82.0, 0.0, STAGE, "#6a6a6a", fill=0.0)
    stamp(b, [B(0.0, 1.6, 0.0, 16.0, 9.0, 8.0, "#3a5a3a"), B(10.5, 1.6, 0.0, 5.0, 6.0, 7.6, "#3a5a3a"),
              B(12.9, 4.2, 0.0, 0.2, 2.4, 6.0, "#9ab8d8"), B(-2.0, 10.6, 0.0, 12.0, 1.0, 0.4, GILT)]
          + [M("disc", dx, 0.0, sz * 4.05, 3.2, 3.2, 0.3, BLACK) for dx in (-5.0, 3.0, 10.5) for sz in (-1.0, 1.0)],
          92.4, -88.0, 0.0)
    flat(b, 92.4, 7.0, -92.0, 12.0, 3.0, "#3a5a3a", sign_decal("ROYAL TOURING CO.", "#3a5a3a", GILT, 4.0), "z-",
         depth=0.1, collide=False)
    for x, z, key in ((74.0, -50.0, "bin"), (76.0, -70.0, "wine_crate"), (90.0, -60.0, "box_pallet"),
                      (100.0, -30.0, "bin"), (86.0, 10.0, "wine_barrel"), (-80.0, -90.0, "bin"),
                      (-40.0, -104.0, "box_pallet"), (30.0, -104.0, "wine_crate"), (100.0, 40.0, "milk_churn")):
        place(b, key, x, z, 0.0)


# ================================================================ moving things
def _rigs(b: ArenaArea) -> None:
    s = STAGE
    rig(b, "theatre_curtain", 0.0, s, ARCH_Z - T / 2.0 - 0.8, w=60.0, h=24.0)
    rig(b, "theatre_chandelier", 0.0, HOUSE_TOP - 7.0, 16.0, r=5.0)
    for x, z in ((0.0, 62.0), (-30.0, 72.0), (30.0, 72.0)):
        rig(b, "theatre_chandelier", x, HOUSE_TOP - 5.0, z, r=2.6)
    rig(b, "theatre_actors", 0.0, s + 4.0, -43.0)
    rig(b, "theatre_ghostking", 0.0, s + 20.0, -48.4)
    rig(b, "theatre_pit", 0.0, PIT_Y, 0.0, players_xz=[[x, -4.0, 0.0] for x in (-15.0, -10.0, -5.0, 5.0, 10.0, 15.0)],
        conductor_p=[0.0, PIT_Y + 1.0, 0.4], pianist_p=[-21.4, PIT_Y, -2.0])
    for x0, x1 in BLOCKS:
        seats = []
        for k, (z0, z1, top) in enumerate(ROWS):
            for j in range(int((x1 - x0) // 2.4)):
                if (j * 7 + k * 3 + int(x0)) % 5 == 0:
                    seats.append((x0 + 1.4 + j * 2.4, top, z0 + 1.6))
        rig(b, "theatre_audience", (x0 + x1) / 2.0, 0.0, 20.0, seats_path=seats)
    seats = []
    for k, (z0, z1, top) in enumerate(CIRCLE):
        for x0, x1 in BLOCKS:
            for j in range(int((x1 - x0) // 2.4)):
                if (j * 5 + k * 2) % 4 == 0:
                    seats.append((x0 + 1.4 + j * 2.4, top, z0 + 1.6))
    rig(b, "theatre_audience", 0.0, CIRCLE[0][2], 40.0, seats_path=seats)
    rig(b, "theatre_spots", 0.0, 0.0, 0.0, from_path=[(-20.0, 23.0, 31.0), (20.0, 23.0, 31.0)], to_p=[0.0, s + 4.0, -43.0])
    rig(b, "theatre_flys", 0.0, s, 0.0, bars_xz=[[0.0, -36.0, "#1a3a2a"], [0.0, -26.0, "#5a1a2a"], [0.0, -18.0, "#2a2a5a"]])
    rig(b, "theatre_marquee", 0.0, 20.0, 90.0, w=56.0, h=3.6)
    rig(b, "theatre_stagehands", 0.0, s, 0.0, route_path=[(-60.0, s, -14.0), (-60.0, s, -50.0), (-36.0, s, -52.0),
                                                       (-36.0, s, -16.0), (-60.0, s, -14.0)], carry="flat")
    rig(b, "theatre_stagehands", 0.0, s, 0.0, route_path=[(60.0, s, -30.0), (60.0, s, -54.0), (40.0, s, -54.0),
                                                       (40.0, s, -30.0), (60.0, s, -30.0)], carry="box")
    rig(b, "theatre_stagehands", 0.0, s, 0.0, route_path=[(-60.0, s, -62.0), (60.0, s, -62.0), (-60.0, s, -62.0)],
        carry="none")
    rig(b, "theatre_stagehands", 0.0, s, 0.0, route_path=[(32.0, s, -80.0), (64.0, s, -84.0), (32.0, s, -80.0)],
        carry="flat")
    rig(b, "theatre_dresser", -14.0, UP, -71.6, yaw=math.pi, job="sew")
    rig(b, "theatre_dresser", 9.0, UP, -74.0, yaw=0.0, job="pin")
    rig(b, "theatre_dresser", -5.0, UP, -84.4, yaw=0.0, job="brush")      # at the costume rail (z -82)
    # actors making up, each sat facing a dressing-table mirror (the first on
    # the room's own chair, its seat 2.16 up; the second on a stool of her own)
    rig(b, "theatre_dresser", -49.0, STAGE, -86.0, yaw=math.pi / 2.0, job="sit", seat=2.16)
    rig(b, "theatre_dresser", -24.6, STAGE, -86.0, yaw=math.pi / 2.0, job="sit", seat=2.0, chair=1)
    rig(b, "theatre_patrons", 0.0, FOYER, 0.0, people_xz=[[50.0, 62.5, 0.4], [51.5, 69.0, 2.8], [44.0, 66.0, 1.6],
                                                         [-36.0, 58.0, 3.0], [-24.0, 60.0, -1.2], [20.0, 74.0, 2.2],
                                                         [-6.0, 56.0, 0.0], [8.0, 58.0, 3.4]],
        barman_xz=[[61.5, 66.0, -math.pi / 2.0]])
    rig(b, "theatre_patrons", 0.0, GALLERY, 0.0, people_xz=[[-66.0, 67.0, 3.14], [-59.0, 67.0, 3.14], [-46.0, 66.0, 1.2],
                                                           [-52.0, 58.0, 0.2]], barman_xz=[[-63.0, 75.6, math.pi]])
    rig(b, "theatre_patrons", 0.0, GALLERY, 0.0, people_xz=[[48.0, 70.0, 1.6], [58.0, 60.0, -2.6], [46.0, 60.0, 0.8]],
        pianist_xz=[[51.2, 66.0, math.pi / 2.0]])     # at the salon piano's keys (they face -x)
    rig(b, "theatre_patrons", 0.0, GALLERY, 0.0, people_xz=[[-30.0, 53.0, 3.1], [26.0, 52.5, 2.9], [-56.0, 52.5, 3.3],
                                                           [60.0, 53.0, 0.2]])
    rig(b, "theatre_boxoffice", -60.5, FOYER, 70.0, yaw=math.pi / 2.0,
        queue_xz=[[-53.0, 70.0], [-50.0, 71.0], [-47.0, 69.5], [-44.0, 70.5]])
    rig(b, "theatre_street", 0.0, 0.0, 104.0, seller_p=[46.0, PAVE, 94.2], boy_p=[-24.0, PAVE, 97.0],
        doorman_p=[13.0, FOYER, 86.0])
    rig(b, "theatre_lamps", 0.0, PAVE, 0.0, lamps_xz=[[x, 97.0] for x in (-90.0, -62.0, -36.0, 36.0, 62.0, 90.0)])
    rig(b, "theatre_wind", 56.0, s, -40.0, sheet_p=[64.0, s + 14.0, -20.0])
    rig(b, "theatre_footlights", 0.0, s + 1.0, -6.3, w=55.0)
    rig(b, "theatre_ropes", IX0 + 0.4, FLY + 3.4, -23.0, n=18)
    rig(b, "theatre_painter", 6.0, UP, BRIDGE_Z[0] + 2.2)
    rig(b, "theatre_fountain", -92.0, PAVE + 4.8, 16.0)
    rig(b, "theatre_pigeons", -90.0, PAVE, 20.0)
    rig(b, "theatre_trap", 0.0, s, -22.0)
    rig(b, "theatre_greylady", 0.0, GALLERY, 47.0, span=46.0)
    rig(b, "theatre_rabbit", 44.0, s + 3.0, -24.0)
    rig(b, "theatre_applause", 0.0, s, -9.0)
    rig(b, "theatre_cat", 34.0, s + 4.4, -16.4)
    rig(b, "theatre_searchlights", 0.0, PAVE, 100.0, from_path=[(-40.0, PAVE, 100.0), (40.0, PAVE, 100.0)])
    rig(b, "pp_moon", 240.0, 150.0, 420.0, s=40.0, colour="#f8e8c8", halo="#ffb890")
    rig(b, "pp_clouds", 0.0, 0.0, 0.0, n=6, span=700.0, h=180.0, colour="#c87a8a", a=0.45, speed=3.0)
    rig(b, "pp_birds", 0.0, 60.0, 10.0, bird="pigeon", n=6, r=46.0, speed=0.35)
    for x, z in ((-50.0, -90.0), (40.0, -90.0)):
        rig(b, "pp_smoke", x, BACK_TOP + 9.6, z, colour="#b8b0b0", n=4, rise=2.0, size=2.0, a=0.3)


# ================================================================ the pen
def _pen(b: ArenaArea) -> None:
    """The green room is the seekers' pen: its door onto the corridor."""
    pen_door(b, "x", DOCK_Z, PEN_DOOR[0], PEN_DOOR[1], STAGE, STAGE + 9.0, P, "#3a5a3a", decal="panels")
    wall_sign(b, 0.0, STAGE + 10.3, DOCK_Z + P / 2.0 + 0.35, 8.0, 1.4, sign_decal("GREEN ROOM", "#2a4a3a", CREAM, 5.7),
              "z+", "#2a4a3a")


# ================================================================ the meta
def _meta(b: ArenaArea) -> None:
    spots = Spots(b)
    s = STAGE
    for x, y, z in ((0.0, FOYER, 62.0), (-30.0, FOYER, 60.5), (30.0, FOYER, 60.5), (-40.0, 0.4, -2.0),
                    (40.0, 0.4, -2.0), (0.0, s, -16.0), (-50.0, s, -30.0), (50.0, s, -30.0), (0.0, s, -62.0),
                    (-60.0, GALLERY, 62.0), (46.0, GALLERY, 70.0), (0.0, GALLERY, 53.0), (-60.0, 18.0, 16.0),
                    (0.0, 0.0, 104.0), (-90.0, PAVE, 8.0), (90.0, 0.0, 20.0)):
        b.team_spawn("props", x, y + 0.6, z, yaw=math.pi)
    for x in (-9.0, -3.0, 3.0, 9.0):
        for z in (-90.0, -84.0, -78.0):
            b.team_spawn("hunters", x, s + 0.6, z, yaw=0.0)
    b.mark("pen", 0.0, s + 0.6, -84.0, r=14.0)
    hides = [
        # the stage, the wings, the flies
        (s, -40.0, -50.0), (s, -56.0, -44.0), (s, -50.0, -16.0), (s, 40.0, -50.0), (s, 56.0, -44.0),
        (s, 50.0, -16.0), (s, -36.0, -8.0), (s, 36.0, -8.0), (s, 0.0, -16.0), (s, -16.0, -20.0), (s, 16.0, -20.0),
        (s, 0.0, -52.0), (s, -20.0, -52.0), (s, 20.0, -52.0), (s + 4.0, -18.0, -42.0), (s + 4.0, 18.0, -42.0),
        (UP, -40.0, -53.0), (UP, 40.0, -53.0), (FLY, -64.0, -24.0), (FLY, 64.0, -24.0), (FLY, 0.0, -32.2),
        # the pit and under the stage
        (PIT_Y, -10.0, -0.5), (PIT_Y, 10.0, -0.5), (PIT_Y, -16.0, -30.0), (PIT_Y, 16.0, -16.0), (PIT_Y, 0.0, -36.0),
        (PIT_Y, -20.0, -14.0),
        # the house
        (0.4, -40.0, -2.0), (0.4, 40.0, -2.0), (0.4, -60.0, 4.75), (2.8, -60.0, 21.25), (4.4, 60.0, 32.25),
        (2.0, 60.0, 15.75), (FOYER, -50.0, 48.0), (FOYER, 50.0, 48.0), (GALLERY, -40.0, 47.8), (GALLERY, 40.0, 47.8),
        (18.0, -53.0, 34.0), (18.0, 53.0, 34.0), (18.0, -62.0, 16.0), (18.0, 62.0, 16.0),
        # the foyer, upstairs
        (FOYER, -50.0, 60.0), (FOYER, 50.0, 56.0), (FOYER, -34.0, 76.0), (FOYER, 34.0, 76.0), (FOYER, -64.0, 76.0),
        (FOYER, 64.0, 54.0), (FOYER, 0.0, 56.0), (GALLERY, -56.0, 60.0), (GALLERY, 56.0, 76.0),
        (GALLERY, -30.0, 53.0), (GALLERY, 30.0, 53.0), (GALLERY, 62.0, 62.0),
        # backstage
        (s, -50.0, -62.0), (s, 0.0, -62.0), (s, 60.0, -62.0), (s, -56.0, -90.0), (s, -32.0, -90.0),
        (s, 60.0, -92.0), (s, 32.0, -76.0), (UP, -50.0, -84.0), (UP, -30.0, -76.0), (UP, 0.0, -74.0),
        (UP, 12.0, -96.0), (UP, -40.0, -60.0), (UP, 52.0, -60.0),
        # outside
        (PAVE, -90.0, 30.0), (PAVE, -96.0, -40.0), (0.0, 90.0, 0.0), (0.0, 90.0, -40.0), (PAVE, -80.0, 92.0),
        (PAVE, 80.0, 92.0), (0.0, 0.0, 104.0), (FOYER, -20.0, 84.0), (FOYER, 20.0, 84.0), (s, 78.0, -90.0),
    ]
    for level, x, z in hides:
        spots.mark("hide", level, x, z)
    searches = [
        (s, 0.0, -30.0, "the stage"), (s, -50.0, -30.0, "the wings"), (FLY, -64.0, -20.0, "the fly gallery"),
        (UP, 0.0, -53.0, "the paint bridge"), (PIT_Y, 0.0, -2.0, "the orchestra pit"),
        (PIT_Y, 0.0, -30.0, "under the stage"), (2.8, -19.0, 21.0, "the stalls"),
        (GALLERY, 0.0, 47.8, "the dress circle"), (18.0, -62.0, 16.0, "the boxes"), (FOYER, 0.0, 56.0, "the foyer"),
        (GALLERY, -56.0, 64.0, "the circle bar"), (GALLERY, 56.0, 62.0, "the salon"),
        (s, -50.0, -84.0, "the dressing rooms"), (s, 44.0, -80.0, "the scene dock"),
        (UP, -40.0, -84.0, "the star's dressing room"), (UP, 0.0, -87.0, "the wardrobe"),
        (s, 20.0, -62.0, "the corridor"), (0.0, 0.0, 104.0, "the street"), (0.0, 90.0, -60.0, "the stage door"),
        (PAVE, -90.0, 10.0, "the park"),
    ]
    for level, x, z, name in searches:
        spots.mark("search", level, x, z, name=name)
        b.landmark(x, z, name)
    b.camera(0.0, 26.0, 44.0, 0.0, 8.0, -30.0)
    b.camera(-30.0, 40.0, 106.0, 0.0, 18.0, 80.0)
    b.camera(-56.0, 14.0, -14.0, 0.0, 6.0, -40.0)
    b.extra.update({"accent": GILT, "twist": "scene", "pen_key": "pen", "round_seconds": 250.0})
    if spots.dropped:
        b.extra["dropped_spots"] = [list(d) for d in spots.dropped]


def build(b: ArenaArea) -> None:
    rng = random.Random(1601)
    _ground(b, rng)
    _shell(b)
    _rails(b)
    _house(b)
    _foyer(b)
    _stage(b)
    _under(b)
    _backstage(b)
    _outside(b, rng)
    _pen(b)
    _rigs(b)
    _meta(b)
    cat.finish(b, "top_hat")
