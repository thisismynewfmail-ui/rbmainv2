"""Dar Zellij -- a riad in the medina of Marrakech, 1942: refugees waiting
on exit visas, a wireless set in an upstairs room, a club on the roof.

Layout (north is -z)::

    z -72 .. -40  the upper quarter on its terrace (steps up from the lane):
                  the minaret, the mosque's gate
    z -32 ..  32  DAR ZELLIJ round its courtyard: the arcade round the
                  fountain on the ground floor (1), the gallery over it
                  (12), the roof terraces (23) -- the Club Sirocco on the
                  south terrace, the minzah's tower room in the north-east
                  corner.  Ground floor: the salon and the dining room (N),
                  the kitchen and the stair room (E), the skifa -- the bent
                  entrance -- and the tea room (S), the hammam and its
                  furnace room (W).  Upstairs the bedrooms, the master's
                  suite, the library and the radio room.  Behind the
                  hammam's tiles and the tea room's cedar screen, stairs
                  down to the old cistern under the courtyard, where the
                  refugees hide.
    x -64 .. -44  the SOUK: the covered street of stalls
    x  32 ..  76  the GARDEN: orange trees, the long pool, the pavilion
    z  40 ..  72  the square: the storyteller, the snake charmer, the Gnawa
                  drummers, the juice carts, the grills

The twist is the sandstorm: the chergui blows a wall of sand in off the
desert -- nobody sees past arm's length, and out in the open the wind
takes you.
"""
from __future__ import annotations

import math
import random
from typing import List, Sequence, Tuple

from ..kit import ArenaArea, backdrop, carve, flight, ground, letters, perimeter, slab
from ..prop_panic import furniture as fx
from ..prop_panic.catalogue import stamp
from ..prop_panic.rooms import covering, tiled
from .common import Walls, ceiling, flight_rail, hang, paint_room, rail, rig, room, stair, wall_pic
from .hacienda import _candle, _hanging_lantern, _pot

HALF = (76.0, 72.0)
SKY = {"top": "#24305e", "horizon": "#ff9a5a", "sun": [-0.7, 0.08, 0.4], "clouds": 0.25, "tint": "#ffd0a0"}
AMBIENT = "#7a5a5a"
GROUND = "#c89a6a"
FOG = 600.0

# ------------------------------------------------------------------ palette
OCHRE = "#d8826a"          # the red city's pink-ochre walls
OCHRE_DARK = "#b8664e"
PLASTER = "#f2e6d0"        # tadelakt indoors
ZELLIGE = "#2a7a6a"
BLUE = "#2a5ab8"
CEDAR = "#7a4a2a"
CEDAR_DARK = "#4a2c1a"
BRASS = "#d8a83a"
TERRACOTTA = "#b8583a"
GREEN = "#3a6a2a"
SAND = "#d8b080"
STONE = "#c8b090"
IRON = "#2a2a30"
CLOTH = "#f2ece0"
WATER = "#3a8ab8"

# ----------------------------------------------------------------- levels
T, P = 1.0, 0.6
H = P / 2.0
BASE, GF, F1, ROOF = 0.0, 1.0, 12.0, 23.0
C0, C1 = F1 - 0.6, ROOF - 0.6
PARAPET = ROOF + 3.0
DOOR = 7.6
UG = -6.0                  # the cistern and the passages to it
UPPER = 4.0                # the upper quarter's terrace
HX, RX, PX = 32.0, 21.0, 14.0
MAIN = (15.0, 20.7, 7.0, -5.0)                    # lane x0, x1; foot z, top z
BACK = (24.7, 30.7, 4.7, 15.7)
ROOFST = (-30.7, -24.7, -6.0, -17.0)
WELL_MAIN = (MAIN[0], MAIN[1], MAIN[3], MAIN[2] + 4.0)
WELL_BACK = (BACK[0], BACK[1], BACK[2] - 4.0, BACK[3])
WELL_ROOF = (ROOFST[0], ROOFST[1], ROOFST[3], ROOFST[2] + 4.0)
# the secret stairs down: from the furnace room (along z) and the tea room (along x)
FURNACE = (-30.7, -24.7, H, 7.3)                  # lane x0, x1; top z, foot z
TEA = (-23.6, -16.6, 25.0, 31.0)                  # foot x, top x; lane z0, z1
SECRET_X = -16.3                                  # the tea room's cedar screen
WELL_FURNACE = (FURNACE[0], FURNACE[1], FURNACE[2], FURNACE[3] + 4.0)
WELL_TEA = (TEA[0] - 4.0, TEA[1], TEA[2], TEA[3])
PASSAGE = (FURNACE[0], -12.0, 6.0, 12.0)
CORRIDOR = (-29.0, -23.0, 12.0, TEA[2])
CISTERN = (-12.0, 12.0, -12.0, 12.0)
HOLES = [(FURNACE[0], FURNACE[1], FURNACE[2], PASSAGE[2]), PASSAGE, CORRIDOR, WELL_TEA, CISTERN]
COLS = [(x, z) for x in (-PX, PX) for z in (-PX, -7.0, 0.0, 7.0, PX)] + \
       [(x, z) for z in (-PX, PX) for x in (-7.0, 0.0, 7.0)]
MINZAH = (20.0, 31.0, -31.0, -20.0)
# ---- outside
SOUK = (-64.0, -44.0, -40.0, 40.0)                # the covered street and its stalls
STREET = (-58.0, -50.0)                           # its walk (x)
GARDEN = (HX, 76.0, -28.0, 28.0)
POOL = (40.0, 58.0, -2.0, 2.0)
PAVILION = (62.0, 74.0, -8.0, 8.0)
BEDS = [(44.0, -14.0), (54.0, -14.0), (44.0, 14.0), (54.0, 14.0)]
SQUARE = (40.0, 72.0)                             # z
UPPER_Z = -40.0
MINARET = (44.0, 54.0, -64.0, -54.0)
TERRACE_STEPS = ((-10.0, -4.0), (30.0, 36.0))


def _door(a: float, c: float, y: float = GF, h: float = DOOR) -> Tuple[float, float, float, float, str]:
    return (a, c, y, y + h, "door")


def _win(a: float, c: float, y0: float, y1: float) -> Tuple[float, float, float, float, str]:
    return (a, c, y0, y1, "win")


# ================================================================ the walls
def _walls() -> Walls:
    w = Walls(CEDAR, CEDAR)
    w.proud = 0.08
    w.trim_from_door = True
    dg, win = _door, _win
    top = PARAPET
    # ---- the outer walls: hardly a window on the lanes; the street door to
    # the skifa, a door to the garden, the hammam's door to the souk lane
    south = [dg(16.6, 22.0)] + [win(x, x + 2.4, F1 + 4.0, F1 + 7.0) for x in (-24.0, -12.0, 4.0, 26.0)]
    w.add("x", HX - T / 2.0, -HX, HX, GF, top, OCHRE, south, t=T, out=1)
    north = [win(x, x + 2.4, F1 + 4.0, F1 + 7.0) for x in (-24.0, -6.0, 8.0, 24.0)]
    w.add("x", -HX + T / 2.0, -HX, HX, GF, top, OCHRE, north, t=T, out=-1)
    east = [dg(-12.0, -6.6), win(-18.0, -15.0, GF + 3.0, GF + 7.0)]
    east += [win(z, z + 3.0, F1 + 3.0, F1 + 7.0) for z in (-18.0, -6.0, 24.0)]
    w.add("z", HX - T / 2.0, -HX + T, HX - T, GF, top, OCHRE, east, t=T, out=1)
    west = [dg(-12.0, -6.6)] + [win(z, z + 2.4, F1 + 4.0, F1 + 7.0) for z in (-26.0, 6.0, 15.0, 26.0)]
    w.add("z", -HX + T / 2.0, -HX + T, HX - T, GF, top, OCHRE, west, t=T, out=-1)
    # ---- the ring round the arcade, both floors
    for y0, y1 in ((GF, C0), (F1, C1)):
        gf = y0 == GF
        n = [dg(-12.0, -6.6, y0), dg(8.0, 13.4, y0)]
        s_ = [dg(-13.4, -8.0, y0), dg(8.0, 13.4, y0)]
        e = [dg(-12.0, -6.6, y0)] + ([] if gf else [dg(14.6, 20.0, y0)])
        wst = [dg(-12.0, -6.6, y0)] if gf else [dg(-6.4, -1.0, y0), dg(6.6, 12.0, y0)]
        w.add("x", -RX, -RX - H, RX + H, y0, y1, PLASTER, n)
        w.add("x", RX, -RX - H, RX + H, y0, y1, PLASTER, s_)
        w.add("z", RX, -RX + H, RX - H, y0, y1, PLASTER, e)
        w.add("z", -RX, -RX + H, RX - H, y0, y1, PLASTER, wst)
        doors = {(-1, -1): True, (1, -1): True, (-1, 1): not gf, (1, 1): not gf}
        for sx, (x0, x1) in ((-1, (-HX + T, -RX - H)), (1, (RX + H, HX - T))):
            for sz in (-1, 1):
                mid = (x0 + x1) / 2.0
                w.add("x", sz * RX, x0, x1, y0, y1, PLASTER,
                      [dg(mid - 2.7, mid + 2.7, y0)] if doors[(sx, sz)] else [])
        w.add("z", 4.0, -HX + T, -RX - H, y0, y1, PLASTER, [dg(-28.0, -22.6, y0)])
        w.add("z", 4.0, RX + H, HX - T, y0, y1, PLASTER, [dg(23.6, 29.0, y0)])
        if gf:
            w.add("z", SECRET_X, RX + H, HX - T, y0, y1, PLASTER, [(TEA[2], TEA[3] - 0.6, y0, y0 + DOOR, "open")])
        w.add("x", 0.0, RX + H, HX - T, y0, y1, PLASTER, [dg(23.0, 28.4, y0)] if gf else [])
        w.add("x", 0.0, -HX + T, -RX - H, y0, y1, PLASTER,
              [(FURNACE[0] + 0.3, FURNACE[1] - 0.3, y0, y0 + DOOR, "open")] if gf else [dg(-28.0, -22.6, y0)])
    # ---- the minzah: the tower room on the roof's north-east corner
    mx0, mx1, mz0, mz1 = MINZAH
    w.add("z", mx0 + H, mz0, mz1 - P, ROOF, ROOF + 9.0, OCHRE, [dg(-28.0, -23.2, ROOF)])
    w.add("x", mz1 - H, mx0, mx1, ROOF, ROOF + 9.0, OCHRE, [win(23.0, 28.0, ROOF + 3.0, ROOF + 6.5)], out=1)
    # ---- the garden's pavilion
    px0, px1, pz0, pz1 = PAVILION
    w.add("z", px1 - H, pz0, pz1, BASE, 10.0, OCHRE, [win(-3.0, 3.0, 3.0, 7.0)], out=1)
    for z in (pz0 + H, pz1 - H):
        w.add("x", z, px0 + 2.0, px1 - P, BASE, 10.0, OCHRE, [win(66.0, 70.0, 3.0, 7.0)], out=1 if z > 0 else -1)
    return w


# ================================================================ the ground
def _terrain(b: ArenaArea) -> None:
    """The house's plinth (its two secret stairwells in it), the cistern and
    its passages dug under it, the upper quarter's terrace, the lanes."""
    for piece in carve((-HX, HX, -HX, HX), [WELL_FURNACE, WELL_TEA]):
        slab(b, piece, GF, GF, STONE)
    for rect in HOLES:
        slab(b, rect, UG, 1.0, "#6a5a48")
    tiled(b, CISTERN, UG, "#8a7a64", "riad_brick", 8.0)
    for rect in HOLES[:4]:
        covering(b, rect, UG, "#7a6a54")
    # the upper quarter: a terrace faced with stone, its steps
    x0, x1 = -HALF[0], HALF[0]
    b.box([0.0, UPPER / 2.0, (-HALF[1] + UPPER_Z) / 2.0], [2 * HALF[0], UPPER, UPPER_Z + HALF[1]], OCHRE_DARK)
    tiled(b, (x0, x1, -HALF[1], UPPER_Z), UPPER, "#c8a478", "riad_paving", 14.0)
    for sx0, sx1 in TERRACE_STEPS:
        flight(b, "z", UPPER_Z + 4.4, UPPER_Z, sx0, sx1, BASE, UPPER, STONE, fill=BASE, rise=1.0)
    # the lanes' paving round the house, the square's
    tiled(b, (-44.0, HX + 4.0, -HX - 8.0, -HX), BASE, "#c8a478", "riad_paving", 12.0)
    tiled(b, (SOUK[1], -HX, -HX, HX), BASE, "#c8a478", "riad_paving", 12.0)
    tiled(b, (-44.0, HX, HX, SQUARE[0]), BASE, "#c8a478", "riad_paving", 12.0)


# ================================================================ the floors
def _slabs(b: ArenaArea) -> None:
    inner = (-HX + T, HX - T, -HX + T, HX - T)
    patio = (-PX, PX, -PX, PX)
    for piece in carve(inner, [patio, WELL_MAIN, WELL_BACK]):
        slab(b, piece, F1, 0.6, CEDAR)
    for piece in carve(inner, [patio, WELL_ROOF]):
        slab(b, piece, ROOF, 0.6, "#c8a07a")
    # the parapet's coping, stepped merlons all round
    for (x0, x1, z0, z1) in ((-HX, HX, HX - T, HX), (-HX, HX, -HX, -HX + T), (HX - T, HX, -HX + T, HX - T),
                             (-HX, -HX + T, -HX + T, HX - T)):
        b.box([(x0 + x1) / 2.0, PARAPET + 0.2, (z0 + z1) / 2.0], [x1 - x0, 0.4, z1 - z0], OCHRE_DARK)
    for k in range(16):
        u = -HX + 2.0 + k * 4.0
        for p, s in (([u, PARAPET + 1.2, HX - T / 2.0], [1.6, 1.6, T]), ([u, PARAPET + 1.2, -HX + T / 2.0], [1.6, 1.6, T]),
                     ([HX - T / 2.0, PARAPET + 1.2, u], [T, 1.6, 1.6]), ([-HX + T / 2.0, PARAPET + 1.2, u], [T, 1.6, 1.6])):
            b.box(p, s, OCHRE)
    # the minzah's roof and its green-tiled pyramid
    mx0, mx1, mz0, mz1 = MINZAH
    slab(b, (mx0 - 0.4, mx1, mz0, mz1 + 0.4), ROOF + 9.6, 0.6, OCHRE_DARK)
    for k, inset in enumerate((0.0, 1.4, 2.8, 4.2)):
        slab(b, (mx0 + inset, mx1 - inset, mz0 + inset, mz1 - inset), ROOF + 10.4 + k * 0.8, 0.8,
             "#2a7a4a" if k % 2 == 0 else "#3a8a5a")
    # the pavilion's roof
    px0, px1, pz0, pz1 = PAVILION
    slab(b, (px0, px1 + 0.4, pz0 - 0.4, pz1 + 0.4), 10.6, 0.6, OCHRE_DARK)
    for k, inset in enumerate((0.6, 2.0, 3.4)):
        slab(b, (px0 + inset, px1 - inset, pz0 + inset, pz1 - inset), 11.4 + k * 0.8, 0.8, "#2a7a4a")


# ================================================================ the stairs
def _stairs(b: ArenaArea) -> None:
    flight(b, "z", MAIN[2], MAIN[3], MAIN[0], MAIN[1], GF, F1, CEDAR, fill=GF)
    flight_rail(b, "z", MAIN[0] + 0.2, MAIN[2], MAIN[3], GF, F1, CEDAR_DARK, cap=BRASS)
    flight(b, "z", BACK[2], BACK[3], BACK[0], BACK[1], GF, F1, CEDAR, fill=GF)
    flight_rail(b, "z", BACK[0] + 0.2, BACK[2], BACK[3], GF, F1, CEDAR_DARK, cap=CEDAR_DARK)
    flight(b, "z", ROOFST[2], ROOFST[3], ROOFST[0], ROOFST[1], F1, ROOF, CEDAR, fill=F1)
    flight_rail(b, "z", ROOFST[1] - 0.2, ROOFST[2], ROOFST[3], F1, ROOF, CEDAR_DARK, cap=CEDAR_DARK)
    flight(b, "z", FURNACE[3], FURNACE[2], FURNACE[0], FURNACE[1], UG, GF, STONE, fill=UG)
    flight(b, "x", TEA[0], TEA[1], TEA[2], TEA[3], UG, GF, STONE, fill=UG)
    # the street door's step, the garden door's, the hammam's
    flight(b, "z", HX + 1.2, HX, 16.0, 22.6, BASE, GF, STONE, fill=BASE, rise=1.0)
    flight(b, "x", HX + 1.2, HX, -12.6, -6.0, BASE, GF, STONE, fill=BASE, rise=1.0)
    flight(b, "x", -HX - 1.2, -HX, -12.6, -6.0, BASE, GF, STONE, fill=BASE, rise=1.0)


# ======================================================= the rails, the posts
def _rails(b: ArenaArea) -> None:
    for y, colour, screen in ((F1, CEDAR, 2.0), (ROOF, OCHRE, 0.0)):
        cap = BRASS if y == F1 else OCHRE_DARK
        for at in (-PX - 0.3, PX + 0.3):
            rail(b, "x", at, -PX - 0.6, PX + 0.6, y, colour, cap=cap, screen=screen)
            rail(b, "z", at, -PX, PX, y, colour, cap=cap, screen=screen)
    rail(b, "x", WELL_MAIN[3] + 0.3, PX + 0.6, MAIN[1], F1, CEDAR, cap=BRASS, screen=2.0)
    rail(b, "z", BACK[0] - 0.3, H, BACK[3], F1, CEDAR, cap=CEDAR_DARK, screen=2.0)
    rail(b, "z", ROOFST[1] + 0.3, WELL_ROOF[2], WELL_ROOF[3] + 0.6, ROOF, OCHRE, cap=OCHRE_DARK)
    rail(b, "x", WELL_ROOF[3] + 0.3, -HX + T, ROOFST[1], ROOF, OCHRE, cap=OCHRE_DARK)
    rail(b, "z", FURNACE[1] + 0.3, FURNACE[2], WELL_FURNACE[3] + 0.6, GF, CEDAR, cap=CEDAR_DARK, screen=2.0)
    rail(b, "x", WELL_FURNACE[3] + 0.3, -HX + T, FURNACE[1], GF, CEDAR, cap=CEDAR_DARK, screen=2.0)
    rail(b, "x", TEA[2] - 0.3, -HX + T, TEA[1], GF, CEDAR, cap=CEDAR_DARK, screen=2.0)
    # the arcade's slender columns, the gallery's carved posts
    for x, z in COLS:
        b.cyl([x, GF + 0.4, z], [1.4, 0.8, 1.4], "#e8dcc8")
        b.cyl([x, (GF + 0.8 + C0 - 0.6) / 2.0, z], [1.2, C0 - 0.6 - GF - 0.8, 1.2], ZELLIGE)
        b.box([x, C0 - 0.3, z], [1.9, 0.6, 1.9], "#e8dcc8")
        b.box([x, (F1 + C1) / 2.0, z], [0.8, C1 - F1, 0.8], CEDAR)
        along_x = abs(z) == PX and abs(x) != PX
        b.box([x, C1 - 0.4, z], [2.8 if along_x else 0.9, 0.8, 0.9 if along_x else 2.8], CEDAR_DARK)
    # the carved stucco friezes over the arches, the gallery's eaves
    for at in (-PX, PX):
        b.box([0.0, C0 - 1.8, at], [2 * PX - 1.9, 2.4, 0.5], "#f2ead8", collide=False, decal="riad_arches")
        b.box([at, C0 - 1.8, 0.0], [0.5, 2.4, 2 * PX - 1.9], "#f2ead8", collide=False, decal="riad_arches")
        b.box([0.0, C1 - 1.1, at], [2 * PX + 0.8, 0.6, 0.6], CEDAR_DARK, collide=False)
        b.box([at, C1 - 1.1, 0.0], [0.6, 0.6, 2 * PX - 0.6], CEDAR_DARK, collide=False)


def _dado(b: ArenaArea, axis: str, at: float, out: float, lo: float, hi: float, y: float,
          gaps: Sequence[Tuple[float, float]] = (), h: float = 3.0) -> None:
    """A band of zellige up the foot of a wall face (``out`` the side it
    faces), round its doors."""
    cursor = lo
    for g0, g1 in sorted(gaps) + [(hi, hi)]:
        if g0 - cursor > 0.2:
            mid = (cursor + g0) / 2.0
            if axis == "x":
                b.box([mid, y + h / 2.0, at + out * 0.05], [g0 - cursor, h, 0.06], ZELLIGE, collide=False,
                      decal="riad_zellige")
            else:
                b.box([at + out * 0.05, y + h / 2.0, mid], [0.06, h, g0 - cursor], ZELLIGE, collide=False,
                      decal="riad_zellige")
        cursor = g1


# ================================================================== the rooms
ROOMS = [
    ("the salon", (-HX + T, 4.0 - H, -HX + T, -RX - H), GF, C0, "#f2e2c8", ZELLIGE, "riad_zellige", "#c8946a", [], []),
    ("the dining room", (4.0 + H, HX - T, -HX + T, -RX - H), GF, C0, "#e8c8b8", ZELLIGE, "riad_zellige", "#c8946a",
     [], []),
    ("the kitchen", (RX + H, HX - T, -RX + H, -H), GF, C0, "#f2f0e2", TERRACOTTA, "riad_tiles", "#d8ccb8", [], []),
    ("the stair room", (RX + H, HX - T, H, RX - H), GF, C0, "#e8dcc0", TERRACOTTA, "riad_tiles", "#d8ccb8", [],
     [WELL_BACK]),
    ("the tea room", (SECRET_X + H, 4.0 - H, RX + H, HX - T), GF, C0, "#f2d8c0", ZELLIGE, "riad_zellige", "#c8946a",
     [], []),
    ("the secret stair", (-HX + T, SECRET_X - H, RX + H, HX - T), GF, C0, "#c8b8a0", "#8a7a64", "", "#b8a890",
     [WELL_TEA], []),
    ("the skifa", (4.0 + H, HX - T, RX + H, HX - T), GF, C0, "#e8d8b8", STONE, "riad_tiles", "#c8946a", [], []),
    ("the hammam", (-HX + T, -RX - H, -RX + H, -H), GF, C0, "#e8e0d0", "#d8d0c0", "riad_tiles", "#e8e0d0", [], []),
    ("the furnace room", (-HX + T, -RX - H, H, RX - H), GF, C0, "#a8988a", "#6a5a4a", "", "#8a7a6a",
     [WELL_FURNACE], []),
    ("the master's suite", (-HX + T, 4.0 - H, -HX + T, -RX - H), F1, C1, "#e8c8d8", CEDAR, "riad_carpet", "#c8946a",
     [], []),
    ("the radio room", (4.0 + H, HX - T, -HX + T, -RX - H), F1, C1, "#c8d8c8", CEDAR, "planks", "#c8946a", [], []),
    ("the guest room", (RX + H, HX - T, -RX + H, -H), F1, C1, "#c8d8e8", CEDAR, "riad_carpet", "#c8946a", [], []),
    ("the back landing", (RX + H, HX - T, H, RX - H), F1, C1, "#e8e0d0", CEDAR, "planks", "#c8946a", [WELL_BACK], []),
    ("the rose room", (-HX + T, 4.0 - H, RX + H, HX - T), F1, C1, "#f2c8c8", CEDAR, "riad_carpet", "#c8946a", [], []),
    ("the blue room", (4.0 + H, HX - T, RX + H, HX - T), F1, C1, "#b8c8f2", CEDAR, "riad_carpet", "#c8946a", [], []),
    ("the library", (-HX + T, -RX - H, -RX + H, -H), F1, C1, "#8aa88a", CEDAR, "planks", "#c8946a", [], [WELL_ROOF]),
    ("the yellow room", (-HX + T, -RX - H, H, RX - H), F1, C1, "#f2e0a0", CEDAR, "riad_carpet", "#c8946a", [], []),
    ("the minzah", (MINZAH[0] + P, HX - T, -HX + T, MINZAH[3] - P), ROOF, ROOF + 9.0, "#f2d8c0", ZELLIGE,
     "riad_zellige", "#c8946a", [], []),
]
PAVILION_ROOM = (PAVILION[0] + 2.0, PAVILION[1] - P, PAVILION[2] + P, PAVILION[3] - P)


def _rooms(b: ArenaArea, w: Walls) -> None:
    for name, inner, y0, y1, colour, floor, decal, ceil, skip, cskip in ROOMS:
        paint_room(b, w, inner, y0, y1, colour, floor=floor, decal=decal, ceil=ceil,
                   ceil_decal="riad_cedar" if y1 in (C0, C1) else "", floor_skip=skip, ceil_skip=cskip)
    paint_room(b, w, PAVILION_ROOM, BASE, 10.0, "#f2e6d0", sides=("x+", "z-", "z+"), floor=ZELLIGE,
               decal="riad_zellige", ceil="#c8946a", ceil_decal="riad_cedar")
    ring = (-RX + H, RX - H, -RX + H, RX - H)
    patio = (-PX, PX, -PX, PX)
    for piece in carve(ring, [patio]):
        tiled(b, piece, GF, ZELLIGE, "riad_zellige", 8.0)
    for piece in carve(ring, [patio, WELL_MAIN]):
        tiled(b, piece, F1, CEDAR, "planks", 8.0)
        ceiling(b, piece, C0, "#c8946a", "riad_cedar")
    for piece in carve(ring, [patio]):
        ceiling(b, piece, C1, "#c8946a", "riad_cedar")
    tiled(b, patio, GF, "#e8e0d0", "riad_courtyard", 7.0)
    for piece in carve((-HX + T, HX - T, -HX + T, HX - T), [patio, WELL_ROOF, (MINZAH[0], HX - T, -HX + T, MINZAH[3])]):
        tiled(b, piece, ROOF, "#d8a878", "riad_tiles", 10.0)
    # zellige up the arcade's walls, round their doors
    _dado(b, "x", -RX + H, 1.0, -RX + H, RX - H, GF, [(-12.5, -6.1), (7.5, 13.9)])
    _dado(b, "x", RX - H, -1.0, -RX + H, RX - H, GF, [(-13.9, -7.5), (7.5, 13.9)])
    _dado(b, "z", RX - H, -1.0, -RX + H, RX - H, GF, [(-12.5, -6.1), (MAIN[3], MAIN[2] + 0.5)])
    _dado(b, "z", -RX + H, 1.0, -RX + H, RX - H, GF, [(-12.5, -6.1)])


# ================================================================ furniture
def _divan(b: ArenaArea, x0: float, x1: float, z0: float, z1: float, y: float, colour: str) -> None:
    """A low divan along a wall, its cushions."""
    b.box([(x0 + x1) / 2.0, y + 0.6, (z0 + z1) / 2.0], [x1 - x0, 1.2, z1 - z0], colour)
    b.box([(x0 + x1) / 2.0, y + 1.3, (z0 + z1) / 2.0], [x1 - x0 - 0.2, 0.2, z1 - z0 - 0.2], "#e8c868", collide=False)


def _low_table(b: ArenaArea, x: float, z: float, y: float, r: float = 1.6) -> None:
    """A low round table: a brass tray on a cedar stand, tea glasses."""
    b.cyl([x, y + 0.6, z], [r * 0.8, 1.2, r * 0.8], CEDAR_DARK)
    b.cyl([x, y + 1.3, z], [r * 2.0, 0.2, r * 2.0], BRASS, material="metal")
    for k in range(3):
        a = k * 2.1
        b.cyl([x + math.cos(a) * 0.8, y + 1.6, z + math.sin(a) * 0.8], [0.3, 0.4, 0.3], "#c8e8d8", material="glass",
              alpha=0.7, collide=False)


def _pouf(b: ArenaArea, x: float, z: float, y: float, colour: str) -> None:
    b.cyl([x, y + 0.5, z], [1.4, 1.0, 1.4], colour)


def _palm(b: ArenaArea, x: float, z: float, y: float, h: float = 14.0) -> None:
    """A date palm: its trunk in rings, a crown of fronds."""
    for k in range(int(h // 2)):
        b.cyl([x + math.sin(k * 0.2) * 0.2, y + 1.0 + k * 2.0, z], [1.1 - k * 0.02, 2.0, 1.1 - k * 0.02],
              "#8a6a4a" if k % 2 else "#7a5a3a")
    top = y + 2.0 * int(h // 2)
    for k in range(8):
        a = k * math.tau / 8.0
        b.box([x + math.sin(a) * 2.6, top + 0.2, z + math.cos(a) * 2.6], [0.8, 0.2, 5.6], GREEN, collide=False,
              r=[0.55, a, 0.0])
    b.sphere([x, top, z], [1.6, 1.4, 1.6], "#6a5a2a", collide=False)


def _orange(b: ArenaArea, x: float, z: float, y: float) -> None:
    b.cyl([x, y + 1.8, z], [0.6, 3.6, 0.6], "#6a4a2a")
    b.sphere([x, y + 5.0, z], [4.4, 3.6, 4.4], "#2a6a2a", collide=False)
    for k in range(7):
        a = k * 0.9
        b.sphere([x + math.cos(a) * 1.8, y + 4.6 + math.sin(a * 1.7) * 0.8, z + math.sin(a) * 1.8], [0.5, 0.5, 0.5],
                 "#ff9a1a", collide=False)


def _furnish(b: ArenaArea) -> List[Tuple[float, float, float]]:
    wicks: List[Tuple[float, float, float]] = []
    y = GF
    # ---- the courtyard: the fountain of zellige, orange trees in pots
    b.cyl([0.0, y + 0.8, 0.0], [9.0, 1.6, 9.0], ZELLIGE)
    b.cyl([0.0, y + 1.55, 0.0], [8.2, 0.1, 8.2], WATER, material="glass", alpha=0.7, collide=False)
    b.cyl([0.0, y + 2.6, 0.0], [1.2, 2.0, 1.2], "#e8dcc8")
    b.cyl([0.0, y + 3.8, 0.0], [3.6, 0.5, 3.6], ZELLIGE)
    b.sphere([0.0, y + 4.6, 0.0], [1.0, 1.0, 1.0], BRASS, material="metal")
    for x in (-11.4, 11.4):
        for z in (-11.4, 11.4):
            b.cyl([x, y + 1.1, z], [2.6, 2.2, 2.6], TERRACOTTA)
            _orange(b, x, z, y + 1.4)
    for x, z in ((-17.4, -17.4), (17.4, 17.4), (-17.4, 17.4), (17.4, -17.4)):
        _pot(b, x, z, y, "#e85a8a", 0.8)
    # ---- the salon: divans round the walls, low tables, the carpet
    _divan(b, -HX + T + 0.06, -HX + T + 2.46, -30.4, -22.0, y, "#7a1a2a")
    _divan(b, -26.0, -14.0, -HX + T + 0.06, -HX + T + 2.46, y, "#7a1a2a")
    _divan(b, -2.0, 3.64, -HX + T + 0.06, -HX + T + 2.46, y, "#7a1a2a")
    stamp(b, fx.rug(14.0, 6.0, "#8a2a2a", decal="riad_carpet"), -18.0, -25.6, y, 0)
    _low_table(b, -19.0, -25.6, y)
    for x, z in ((-22.0, -24.0), (-16.0, -24.0)):
        _pouf(b, x, z, y, "#d8a83a")
    # ---- the dining room: the low table, the cushions, the sideboard
    _low_table(b, 18.0, -26.0, y, 2.4)
    for a in range(5):
        _pouf(b, 18.0 + math.cos(a * 1.26) * 4.2, -26.0 + math.sin(a * 1.26) * 2.6, y, "#2a5ab8")
    b.box([HX - T - 0.66, y + 2.0, -26.0], [1.2, 4.0, 6.0], CEDAR_DARK)
    b.cone([18.0, y + 2.2, -26.0], [1.6, 1.4, 1.6], TERRACOTTA, collide=False)
    # ---- the kitchen: the braziers on their counter, the table, jars
    b.box([(RX + H + HX - T) / 2.0, y + 1.8, -RX + H + 1.33], [HX - T - RX - H - 0.12, 3.6, 2.54], "#d8c8b0",
          decal="riad_tiles")
    for x in (23.5, 27.0, 30.0):
        b.cone([x, y + 4.3, -RX + H + 1.3], [1.4, 1.4, 1.4], TERRACOTTA, collide=False)
    b.box([26.0, y + 1.6, -14.5], [4.0, 3.2, 2.0], "#8a6a4a")
    for k in range(4):
        b.cyl([HX - T - 1.0, y + 1.3, -5.0 + k * 1.3], [1.2, 2.6, 1.2], TERRACOTTA)
    # ---- the stair room: sacks and the pocket of stores past the stair
    b.box([RX + H + 0.66, y + 4.0, 10.0], [1.2, 8.0, 12.0], CEDAR, decal="riad_jars")
    b.box([(BACK[0] + HX - T - 0.06) / 2.0, (GF + C0) / 2.0, (BACK[3] + RX - H - 0.06) / 2.0],
          [HX - T - 0.06 - BACK[0], C0 - GF, RX - H - 0.06 - BACK[3]], "#8a6a4a", decal="riad_jars")
    # ---- the tea room: low tables, poufs, the samovar
    for x in (-10.0, -2.0):
        _low_table(b, x, 26.0, y)
        _pouf(b, x - 2.6, 26.0, y, "#d8a83a")
        _pouf(b, x + 2.6, 26.0, y, "#2a7a6a")
    b.cyl([2.4, y + 1.6, 29.6], [1.6, 3.2, 1.6], BRASS, material="metal")
    # ---- the skifa: the porter's bench, lanterns in the bend
    b.box([26.0, y + 0.7, HX - T - 0.86], [8.0, 1.4, 1.6], "#e8dcc8")
    for x in (10.0, 24.0):
        hang(b, _hanging_lantern(), x, C0, 25.0)
    # ---- the hammam: its marble benches, the copper basins
    b.box([-HX + T + 1.06, y + 0.9, -13.0], [2.0, 1.8, 12.0], "#e8e4dc")
    b.box([-22.4, y + 0.9, -17.0], [1.6, 1.8, 6.0], "#e8e4dc")
    for z in (-16.0, -11.0):
        b.cyl([-27.6, y + 0.5, z], [1.6, 1.0, 1.6], "#c87a3a", material="metal")
    # ---- the furnace room: the boiler, the firewood
    b.cyl([-27.0, y + 3.0, 16.6], [5.0, 6.0, 5.0], "#8a5a3a", material="metal")
    for k in range(4):
        b.cyl([-22.8, y + 0.5 + (k % 2) * 1.0, 14.0 + k * 1.2], [0.9, 2.4, 0.9], "#6a4a2a", r=[0.0, 0.0, math.pi / 2.0])
    # ---- the cistern: its pillars, the pool under the fountain, the
    # refugees' hiding place -- cots, suitcases, the letters of transit
    for x in (-6.0, 6.0):
        for z in (-6.0, 6.0):
            b.box([x, UG / 2.0, z], [1.4, -UG, 1.4], "#9a8a74")
    b.cyl([0.0, UG + 0.3, 0.0], [6.0, 0.6, 6.0], "#8a7a64")
    b.cyl([0.0, UG + 0.62, 0.0], [5.4, 0.04, 5.4], WATER, material="glass", alpha=0.7, collide=False)
    b.cyl([0.0, UG / 2.0 + 0.3, 0.0], [0.6, -UG - 0.6, 0.6], "#5a5a60", material="metal")
    for x in (-9.0, -3.0, 3.0):
        b.box([x, UG + 0.6, -10.4], [2.4, 1.2, 3.0], "#6a5a3a")
        b.box([x, UG + 1.3, -10.4], [2.2, 0.2, 2.8], "#c8c0a8", collide=False)
    for x, z, c in ((8.6, -10.0, "#5a3a2a"), (9.8, -8.2, "#3a4a5a"), (8.8, -8.0, "#7a2a2a")):
        b.box([x, UG + 0.6, z], [1.6, 1.2, 1.0], c)
    b.box([8.0, UG + 1.6, 9.0], [3.0, 0.3, 2.0], CEDAR_DARK)
    for dx, dz in ((-1.2, -0.8), (1.2, -0.8), (-1.2, 0.8), (1.2, 0.8)):
        b.box([8.0 + dx, UG + 0.75, 9.0 + dz], [0.3, 1.5, 0.3], CEDAR_DARK)
    b.box([8.4, UG + 1.78, 9.0], [1.2, 0.06, 0.8], "#f2e8c8", collide=False)
    wicks.append(_candle(b, 7.2, 8.8, UG + 1.75, 0.8))
    # ---- upstairs
    y = F1
    stamp(b, fx.bed("#7a2a4a", 7.0, 10.0), -25.94, -26.0, y, 1)
    stamp(b, fx.wardrobe(CEDAR, 6.0, 8.0, 3.0), -9.5, -HX + T + 1.56, y, 0)
    stamp(b, fx.table(5.0, 2.6, CEDAR, CEDAR_DARK), 20.0, -HX + T + 1.4, y, 0)
    b.box([HX - T - 0.66, y + 4.0, -26.0], [1.2, 8.0, 6.0], CEDAR_DARK, decal="riad_books")
    wall_pic(b, "z-", -HX + T, 12.0, y + 6.4, 6.0, 4.0, "riad_map", frame=CEDAR_DARK)
    stamp(b, fx.bed("#2a5ab8", 7.0, 8.0), HX - T - 4.06, -12.0, y, 3)
    b.box([RX + H + 1.26, y + 4.0, 8.4], [2.4, 8.0, 11.0], CEDAR, decal="riad_carpet")
    stamp(b, fx.bed("#c83a5a", 7.0, 8.0), -19.0, HX - T - 4.06, y, 2)
    stamp(b, fx.bed("#3a5ab8", 7.0, 8.0), 18.0, HX - T - 4.06, y, 2)
    stamp(b, fx.wardrobe(CEDAR, 4.4, 8.0, 3.0), 9.5, HX - T - 1.56, y, 2)
    b.box([(-HX + T + 0.06 + ROOFST[1]) / 2.0, (F1 + C1) / 2.0, (-RX + H + 0.06 + ROOFST[3]) / 2.0],
          [ROOFST[1] - (-HX + T + 0.06), C1 - F1, ROOFST[3] - (-RX + H + 0.06)], CEDAR_DARK, decal="riad_books")
    b.box([-RX - H - 0.66, y + 4.0, -11.0], [1.2, 8.0, 10.0], CEDAR_DARK, decal="riad_books")
    stamp(b, fx.bed("#d8a83a", 7.0, 8.0), -HX + T + 4.06, 12.0, y, 1)
    # ---- the roof: the minzah's divans, the Club Sirocco on the south
    # terrace -- its bar, its tables, its awning, the band's stand
    y = ROOF
    _divan(b, HX - T - 2.46, HX - T - 0.06, -30.4, -22.0, y, "#2a5ab8")
    _low_table(b, 26.0, -26.0, y)
    b.box([0.0, y + 1.7, HX - T - 1.06], [16.0, 3.4, 2.0], CEDAR_DARK)
    b.box([0.0, y + 3.5, HX - T - 1.06], [16.4, 0.2, 2.4], BRASS, material="metal")
    for x, z in ((-12.0, 22.0), (-4.0, 18.0), (6.0, 22.0), (12.0, 18.0)):
        b.cyl([x, y + 1.6, z], [2.4, 0.2, 2.4], CLOTH)
        b.cyl([x, y + 0.8, z], [0.4, 1.6, 0.4], IRON, material="metal")
        wicks.append(_candle(b, x, z, y + 1.7, 0.6))
    b.box([-22.0, y + 0.4, 24.0], [8.0, 0.8, 8.0], CEDAR)
    for x in (-24.0, 24.0):
        for z in (16.0, 30.0):
            b.box([x, y + 4.5, z], [0.4, 9.0, 0.4], CEDAR_DARK)
    b.box([0.0, y + 9.1, 23.0], [48.4, 0.2, 14.4], "#c83a3a", collide=False, decal="riad_awning")
    return wicks


# ================================================================== outside
def _outside(b: ArenaArea, rng: random.Random) -> None:
    # ---- the street door's frame, the name over it
    for x in (16.0, 22.6):
        b.box([x, GF + 4.6, HX + 0.2], [1.2, 9.2, 0.4], ZELLIGE)
    b.box([19.3, GF + 9.6, HX + 0.2], [7.8, 1.0, 0.4], ZELLIGE)
    letters(b, 19.3, GF + 11.6, HX, "DAR ZELLIJ", 1.2, "#2a7a6a", "#f2e6d0", facing="z+", depth=0.2)
    # ---- the souk: its stalls either side of the covered street
    sx0, sx1, sz0, sz1 = SOUK
    goods = ["riad_spices", "riad_lanterns", "riad_carpet", "riad_slippers", "riad_brass", "riad_pots"]
    for side, (x0, x1) in enumerate(((sx0, STREET[0]), (STREET[1], sx1))):
        z = sz0
        k = 0
        while z < sz1 - 1.0:
            z_end = min(z + 10.0, sz1)
            front = x1 if side == 0 else x0
            back = x0 if side == 0 else x1
            # the stall's back wall and side walls, its counter, its awning
            b.box([back + (0.3 if side == 0 else -0.3), 4.0, (z + z_end) / 2.0], [0.6, 8.0, z_end - z], OCHRE_DARK)
            s0, s1 = (x0 + 0.6, x1) if side == 0 else (x0, x1 - 0.6)
            b.box([(s0 + s1) / 2.0, 4.0, z + 0.3], [s1 - s0, 8.0, 0.6], OCHRE_DARK)
            gap = 1.6 if (k % 3 == 1) else 0.0
            b.box([front - (0.5 if side == 0 else -0.5), 1.0, (z + z_end) / 2.0 - gap], [1.0, 2.0, z_end - z - 3.0 - gap],
                  CEDAR)
            b.box([back + (0.62 if side == 0 else -0.62), 4.0, (z + z_end) / 2.0], [0.06, 5.0, z_end - z - 1.4], CLOTH,
                  collide=False, decal=goods[k % len(goods)])
            z = z_end
            k += 1
        s0, s1 = (x0 + 0.6, x1) if side == 0 else (x0, x1 - 0.6)
        b.box([(s0 + s1) / 2.0, 4.0, sz1 - 0.3], [s1 - s0, 8.0, 0.6], OCHRE_DARK)
    # the reed canopy over the street on its beams
    for k in range(int((sz1 - sz0) // 4.0)):
        z = sz0 + 2.0 + k * 4.0
        b.box([(STREET[0] + STREET[1]) / 2.0, 9.0, z], [STREET[1] - STREET[0] + 1.2, 0.4, 0.4], CEDAR_DARK)
    for k in range(int((STREET[1] - STREET[0]) // 1.0)):
        x = STREET[0] + 0.5 + k * 1.0
        if k % 2:
            b.box([x, 9.3, (sz0 + sz1) / 2.0], [0.5, 0.2, sz1 - sz0], "#c8a868", collide=False)
    for z in (sz0, sz1):
        for x in STREET:
            b.box([x, 4.6, z], [0.6, 9.2, 0.6], CEDAR_DARK)
    # ---- the garden: its walls, the gate, the beds, the pool, the paths
    gx0, gx1, gz0, gz1 = GARDEN
    for z, gaps in ((gz0, []), (gz1, [(44.0, 50.0)])):
        cursor = gx0
        for g0, g1 in gaps + [(gx1, gx1)]:
            if g0 - cursor > 0.1:
                b.box([(cursor + g0) / 2.0, 3.5, z + (0.3 if z < 0 else -0.3)], [g0 - cursor, 7.0, 0.6], OCHRE)
            cursor = g1
    for x, z in BEDS:
        b.box([x, 0.4, z], [8.0, 0.8, 8.0], "#6a4a2a")
        b.box([x, 0.82, z], [7.6, 0.04, 7.6], "#3a7a2a", collide=False)
        _orange(b, x, z, 0.8)
    px0, px1, pz0, pz1 = POOL
    for box in ((px0, px1, pz0 - 0.6, pz0), (px0, px1, pz1, pz1 + 0.6), (px0 - 0.6, px0, pz0 - 0.6, pz1 + 0.6),
                (px1, px1 + 0.6, pz0 - 0.6, pz1 + 0.6)):
        b.box([(box[0] + box[1]) / 2.0, 0.4, (box[2] + box[3]) / 2.0], [box[1] - box[0], 0.8, box[3] - box[2]], ZELLIGE)
    b.box([(px0 + px1) / 2.0, 0.3, 0.0], [px1 - px0, 0.6, pz1 - pz0], "#2a5a7a")
    b.box([(px0 + px1) / 2.0, 0.62, 0.0], [px1 - px0, 0.04, pz1 - pz0], WATER, material="glass", alpha=0.7,
          collide=False)
    tiled(b, (gx0, PAVILION[0], -2.0 - 3.0, -2.6), BASE, "#d8c0a0", "riad_paving", 8.0)
    tiled(b, (gx0, PAVILION[0], 2.6, 5.0), BASE, "#d8c0a0", "riad_paving", 8.0)
    for x in (PAVILION[0] + 0.6, ):
        for z in (-5.0, 5.0):
            b.cyl([x, 5.0, z], [1.0, 10.0, 1.0], "#e8dcc8")
    _divan(b, PAVILION[1] - P - 2.46, PAVILION[1] - P - 0.06, -6.0, 6.0, BASE, "#7a1a2a")
    _palm(b, 70.0, -20.0, 0.0)
    _palm(b, 70.0, 20.0, 0.0, 12.0)
    # ---- the square: palms, the juice carts, the grills, the benches
    for x, z, h in ((-30.0, 50.0, 16.0), (10.0, 66.0, 14.0), (60.0, 44.0, 12.0), (-60.0, 66.0, 15.0)):
        _palm(b, x, z, BASE, h)
    for x, z in ((24.0, 48.0), (40.0, 58.0)):
        b.box([x, 1.6, z], [6.0, 3.2, 3.0], "#e8e0c8")
        b.box([x, 3.3, z], [6.4, 0.2, 3.4], "#2a7a4a")
        for k in range(6):
            b.sphere([x - 2.2 + k * 0.9, 3.8, z], [0.8, 0.8, 0.8], "#ff9a1a")
        for dx in (-2.6, 2.6):
            b.cyl([x + dx, 1.0, z + 1.6], [2.0, 0.3, 2.0], CEDAR_DARK, r=[math.pi / 2.0, 0.0, 0.0])
    for x in (-20.0, -8.0):
        b.box([x, 1.4, 62.0], [5.0, 2.8, 2.6], "#5a5a60", material="metal")
        b.box([x, 2.86, 62.0], [4.6, 0.1, 2.2], "#c83a1a", material="neon", collide=False)
        for dz in (-4.0, 4.0):
            b.box([x, 0.7, 62.0 + dz], [5.0, 1.4, 1.2], CEDAR)
    # the storyteller's mat, the snake charmer's basket
    covering(b, (-4.0, 4.0, 46.0, 54.0), BASE, "#8a2a2a", "riad_carpet")
    b.cyl([16.0, 0.6, 66.0], [1.6, 1.2, 1.6], "#c8a058")
    # ---- the upper quarter: the minaret, the mosque's gate, houses
    mx0, mx1, mz0, mz1 = MINARET
    b.box([(mx0 + mx1) / 2.0, UPPER + 22.0, (mz0 + mz1) / 2.0], [mx1 - mx0, 44.0, mz1 - mz0], "#c8946a")
    for yy in (UPPER + 18.0, UPPER + 30.0, UPPER + 40.0):
        b.box([(mx0 + mx1) / 2.0, yy, mz1 + 0.05], [mx1 - mx0 - 2.0, 6.0, 0.1], ZELLIGE, collide=False,
              decal="riad_zellige")
    b.box([(mx0 + mx1) / 2.0, UPPER + 44.6, (mz0 + mz1) / 2.0], [mx1 - mx0 + 1.0, 1.2, mz1 - mz0 + 1.0], OCHRE_DARK)
    b.box([(mx0 + mx1) / 2.0, UPPER + 49.0, (mz0 + mz1) / 2.0], [5.0, 7.6, 5.0], "#c8946a")
    for k, s in enumerate((2.4, 1.6, 1.0)):
        b.sphere([(mx0 + mx1) / 2.0, UPPER + 54.0 + k * 1.8, (mz0 + mz1) / 2.0], [s, s, s], BRASS, material="metal")
    for x0, x1, h, c in ((-70.0, -50.0, 14.0, "#d8826a"), (-46.0, -22.0, 18.0, "#c8765e"), (-18.0, 10.0, 12.0, "#e8a080"),
                         (14.0, 38.0, 16.0, "#d8826a"), (60.0, 74.0, 13.0, "#c8765e")):
        b.box([(x0 + x1) / 2.0, UPPER + h / 2.0, -66.0], [x1 - x0, h, 12.0], c)
        b.box([(x0 + x1) / 2.0, UPPER + 3.8, -59.95], [3.0, 7.6, 0.1], BLUE, collide=False)
    letters(b, 49.0, UPPER + 8.0, mz1, "BAB", 2.0, ZELLIGE, "#f2e6d0", facing="z+", depth=0.2)


def _dressing(b: ArenaArea, rng: random.Random) -> None:
    """The souk's goods on its counters, the square's fountain and its
    tables, the upper quarter's doors and pots, the garden's roses."""
    # ---- the goods on every counter: cones of spice, brass, slippers
    sx0, sx1, sz0, sz1 = SOUK
    for side, front in ((0, STREET[0] - 0.5), (1, STREET[1] + 0.5)):
        z = sz0
        k = 0
        while z < sz1 - 1.0:
            z_end = min(z + 10.0, sz1)
            gap = 1.6 if (k % 3 == 1) else 0.0
            span = z_end - z - 3.0 - gap
            mid = (z + z_end) / 2.0 - gap
            for j in range(3):
                zz = mid - span / 2.0 + (j + 0.5) * span / 3.0
                kind = (k + j) % 3
                if kind == 0:
                    b.cone([front, 2.0 + 0.6, zz], [1.0, 1.2, 1.0], ["#e8a81a", "#c83a1a", "#8a5a2a"][j % 3], collide=False)
                elif kind == 1:
                    b.cyl([front, 2.0 + 0.05, zz], [1.2, 0.1, 1.2], BRASS, material="metal", collide=False)
                else:
                    b.box([front, 2.0 + 0.2, zz], [0.6, 0.4, 1.0], ["#f2d23a", "#c83a3a", "#2a5ab8"][j % 3], collide=False)
            z = z_end
            k += 1
    # ---- the square: the public fountain in its zellige niche, tables
    b.box([-HX - 6.0, 4.0, SQUARE[0] + 0.3], [8.0, 8.0, 0.6], OCHRE_DARK)
    b.box([-HX - 6.0, 3.6, SQUARE[0] + 0.66], [6.0, 5.2, 0.12], ZELLIGE, collide=False, decal="riad_zellige")
    b.box([-HX - 6.0, 0.6, SQUARE[0] + 1.6], [5.0, 1.2, 2.0], "#e8dcc8")
    b.box([-HX - 6.0, 1.22, SQUARE[0] + 1.6], [4.6, 0.04, 1.6], WATER, material="glass", alpha=0.7, collide=False)
    for x in (-26.0, -2.0):
        b.box([x, 1.3, 62.0], [4.0, 0.2, 3.0], CEDAR)
        for dx, dz in ((-1.6, -1.2), (1.6, -1.2), (-1.6, 1.2), (1.6, 1.2)):
            b.box([x + dx, 0.6, 62.0 + dz], [0.2, 1.2, 0.2], CEDAR_DARK)
        b.cone([x, 1.8, 62.0], [1.0, 0.8, 1.0], TERRACOTTA, collide=False)
    # ---- the upper quarter: the mosque's gate in its arch, doors, pots
    mx0, mx1, mz0, mz1 = MINARET
    b.box([30.0, UPPER + 7.0, -59.7], [9.0, 14.0, 0.6], "#c8946a")
    b.box([30.0, UPPER + 5.0, -59.34], [5.0, 9.0, 0.12], ZELLIGE, collide=False, decal="riad_arches")
    b.box([30.0, UPPER + 3.6, -59.22], [3.0, 7.2, 0.12], "#2a5a4a", collide=False)
    for x in (-60.0, -34.0, -4.0, 26.0, 66.0):
        b.cyl([x + 3.0, UPPER + 0.9, -58.6], [1.6, 1.8, 1.6], TERRACOTTA)
        b.sphere([x + 3.0, UPPER + 2.6, -58.6], [2.0, 1.6, 2.0], "#3a7a3a", collide=False)
    # ---- the garden: roses along the paths, lanterns on posts
    for x in (40.0, 48.0, 56.0):
        for z in (-5.6, 5.6):
            b.sphere([x, 0.9, z + (1.0 if z > 0 else -1.0)], [1.6, 1.4, 1.6], "#3a6a2a", collide=False)
            for k in range(3):
                b.sphere([x + (k - 1) * 0.5, 1.5, z + (1.0 if z > 0 else -1.0)], [0.4, 0.4, 0.4], "#e84a6a", collide=False)
    for x in (38.0, 60.0):
        for z in (-6.0, 6.0):
            b.box([x, 3.0, z], [0.3, 6.0, 0.3], IRON, material="metal")
            b.box([x, 6.6, z], [0.9, 1.2, 0.9], "#ffc860", material="neon")
    # ---- indoors: the salon's lanterns, the hammam's star skylights, the
    # master's canopy, a carpet in the tea room
    for x in (-24.0, -12.0):
        hang(b, _hanging_lantern(), x, C0, -26.0)
    for x, z in ((-28.0, -16.0), (-24.0, -10.0), (-28.0, -5.0), (-24.0, -14.0)):
        b.box([x, C0 - 0.05, z], [0.8, 0.06, 0.8], "#fff0c0", material="neon", collide=False)
    stamp(b, fx.rug(14.0, 6.0, "#2a2a5a", decal="riad_carpet"), -6.0, 26.4, GF, 0)
    for x in (-30.4, -21.6):
        b.box([x, F1 + 5.0, -26.0], [0.3, 10.0, 0.3], CEDAR_DARK)
    b.box([-26.0, F1 + 10.1, -26.0], [9.2, 0.2, 8.0], "#c83a5a", collide=False)


# ===================================================================== rigs
def _rigs(b: ArenaArea, wicks: Sequence) -> None:
    at = b.at
    rig(b, "riad_fountain", 0.0, GF + 4.6, 0.0, 0.0, basin=GF + 1.6)
    rig(b, "riad_lanterns", 0.0, 0.0, 0.0, 0.0,
        pts=[(x, C0 - 1.2, z) for x in (-17.4, 17.4) for z in (-10.5, 0.0, 10.5)] +
            [(x, C0 - 1.2, z) for z in (-17.4, 17.4) for x in (-10.5, 0.0, 10.5)])
    rig(b, "riad_lanterns", 0.0, 0.0, 0.0, 0.0, pts=[((STREET[0] + STREET[1]) / 2.0, 7.4, z) for z in range(-34, 40, 10)],
        seed=2)
    rig(b, "riad_lanterns", 0.0, 0.0, 0.0, 0.0,
        pts=[(x, ROOF + 7.0, z) for x in (-20.0, -8.0, 4.0, 16.0) for z in (18.0, 28.0)], seed=3)
    rig(b, "riad_lanterns", 0.0, 0.0, 0.0, 0.0,
        pts=[(x, 6.0, 62.0) for x in (-20.0, -8.0)] + [(x, 5.6, 48.0) for x in (24.0,)] + [(40.0, 5.6, 58.0)], seed=4)
    rig(b, "riad_band", -22.0, ROOF + 0.8, 24.0, -math.pi / 2.0)
    rig(b, "riad_snake", 16.0, BASE, 64.6, math.pi)
    rig(b, "riad_storyteller", 0.0, BASE, 50.0, 0.0, n=6)
    rig(b, "riad_gnawa", -40.0, BASE, 56.0, 0.0, n=4)
    rig(b, "riad_juice", 24.0, BASE, 45.2, 0.0)            # the seller at his cart's edge, facing it
    rig(b, "riad_carpets", 0.0, 0.0, 0.0, 0.0, pts=[(STREET[0] + 0.4, 7.6, z) for z in (-24.0, -8.0, 16.0)], face=math.pi / 2.0)
    rig(b, "riad_carpets", 0.0, 0.0, 0.0, 0.0, pts=[(STREET[1] - 0.4, 7.6, z) for z in (-30.0, 4.0, 24.0)], face=-math.pi / 2.0,
        seed=3)
    rig(b, "riad_radio", 20.0, F1 + 2.8, -HX + T + 1.4, 0.0)
    rig(b, "riad_falcon", 30.0, F1 + 8.1, -26.0, -math.pi / 2.0)
    rig(b, "riad_secret", FURNACE[0] + 0.3, GF, 0.0, 0.0, w=FURNACE[1] - FURNACE[0] - 0.6, axis="x", tiles=True)
    rig(b, "riad_secret", SECRET_X, GF, (TEA[2] + TEA[3] - 0.6) / 2.0, 0.0, w=TEA[3] - 0.6 - TEA[2], axis="z")
    mx = (MINARET[0] + MINARET[1]) / 2.0
    rig(b, "riad_storks", mx, UPPER + 45.2, (MINARET[2] + MINARET[3]) / 2.0, 0.0)
    rig(b, "riad_storks", 26.0, ROOF + 13.6, -26.0, 1.0, seed=2)
    rig(b, "riad_cats", 0.0, BASE, 0.0, 0.0,
        path=[(-38.0, BASE, -20.0), (-38.0, BASE, 36.0), (0.0, BASE, 36.0), (26.0, BASE, 36.0)])
    rig(b, "riad_cats", 0.0, GF, 0.0, 0.0, path=[(-17.4, GF, -17.4), (17.4, GF, -17.4), (17.4, GF, -8.0)], seed=3)
    rig(b, "riad_sand", 10.0, BASE, 56.0, 0.0)
    rig(b, "riad_sand", 50.0, BASE, -16.0, 0.0, seed=2)
    rig(b, "riad_sand", 0.0, ROOF, 0.0, 0.0, seed=3, r=26.0)
    rig(b, "riad_muezzin", mx, UPPER + 48.0, (MINARET[2] + MINARET[3]) / 2.0, 0.0)
    rig(b, "riad_pool", (POOL[0] + POOL[1]) / 2.0, 0.66, 0.0, 0.0, l=POOL[1] - POOL[0])
    # ---- the house's people, the souk's, the candles, the smoke, the birds
    # (the cook at the tagines on the kitchen's range, the porter on his
    # bench in the skifa, a stallholder in his stall and one calling from
    # behind his counter, the barman at the Club Sirocco's back bar, the
    # wireless operator at his set)
    rig(b, "wd_npc", 26.0, GF, -16.9, math.pi, act="stir", look="maid", top=3.6, seed=1)
    rig(b, "wd_npc", -25.0, GF, -6.0, math.pi, act="sweep", look="souk", seed=2)
    rig(b, "wd_npc", 26.0, GF, 30.14, math.pi, act="sit", look="souk", seat=1.4, hold="mug", seed=3)
    rig(b, "wd_npc", -45.6, BASE, -16.0, -math.pi / 2.0, act="read", look="souk", hold="newspaper", seed=4)
    rig(b, "wd_npc", -56.6, BASE, 3.4, -math.pi / 2.0, act="wave", look="souk", seed=5)
    rig(b, "wd_npc", 0.0, ROOF, HX - T - 3.45, 0.0, act="shake", look="barman", top=3.4, seed=6)
    rig(b, "wd_npc", 20.0, F1, -27.0, math.pi, act="work", style="write", look="none", hat="headset", seat=1.8, top=3.0,
        bench=1, seed=7)
    rig(b, "wd_walker", 0.0, BASE, 36.0, 0.0, look="porter", carry="suitcase", speed=3.0, pause=4.0, seed=1,
        path=[(-30.0, BASE, 36.0), (30.0, BASE, 36.0), (30.0, BASE, 60.0)])
    rig(b, "wd_walker", -54.0, BASE, 0.0, 0.0, look="souk", carry="tray", speed=3.4, pause=3.0, seed=2,
        path=[(-54.0, BASE, -36.0), (-54.0, BASE, 36.0)])
    rig(b, "wd_candles", 0.0, 0.0, 0.0, 0.0, pts=list(wicks))
    for x, y, z, seed in ((-14.0, 4.6, 62.0, 1), (-8.0, 4.0, 62.0, 2), (29.0, ROOF + 1.0, -19.0, 3),
                          (-27.0, GF + 7.0, 16.6, 4)):
        rig(b, "wd_smoke", x, y, z, 0.0, n=5, rise=10.0, spread=1.4, size=1.6, colour="#b8b0a8", a=0.3, seed=seed)
    rig(b, "wd_smoke", -26.0, GF + 0.6, -12.0, 0.0, n=6, rise=8.0, spread=3.0, size=2.4, colour="#f2f2f2", a=0.25, seed=5)
    rig(b, "wd_birds", 0.0, 40.0, 10.0, 0.0, n=10, r=36.0, colour="#2a2a30", speed=0.7)
    rig(b, "wd_fan", -18.0, C0, -25.6, 0.0, r=2.6, speed=1.2)


# ===================================================================== marks
def _meta(b: ArenaArea) -> None:
    for u in (-6.0, -2.0, 2.0, 6.0):
        b.team_spawn("start", u, GF, 8.0, yaw=math.pi)
        b.team_spawn("start", u, GF, -8.0, yaw=0.0)
        b.team_spawn("start", 8.0, GF, u, yaw=-math.pi / 2.0)
        b.team_spawn("start", -8.0, GF, u, yaw=math.pi / 2.0)
    snap = dict(snap=True)
    room(b, "the courtyard", 9.0, GF, 9.6, [(-9.6, -9.6), (9.6, -9.6)], **snap)
    room(b, "the arcade", -17.4, GF, -14.0, [(17.4, 16.0), (-17.4, 16.0), (0.0, -17.4)], **snap)
    room(b, "the salon", -10.0, GF, -26.0, [(-27.0, -24.0), (2.0, -27.0)], **snap)
    room(b, "the dining room", 10.0, GF, -26.0, [(28.0, -24.0)], **snap)
    room(b, "the kitchen", 25.0, GF, -9.0, [(25.0, -3.0)], **snap)
    room(b, "the stair room", 27.6, GF, 2.5, [], **snap)
    room(b, "the tea room", -6.0, GF, 23.6, [(-14.0, 29.0)], **snap)
    b.landmarks.append({"p": b.at(-24.0, GF, 23.0), "name": "the secret stair"})
    room(b, "the skifa", 14.0, GF, 26.0, [(28.0, 24.0)], **snap)
    room(b, "the hammam", -26.0, GF, -9.0, [(-26.0, -3.0)], **snap)
    b.landmarks.append({"p": b.at(-24.0, GF, 14.0), "name": "the furnace room"})
    room(b, "the cistern", 0.0, UG, -8.0, [(-8.0, 8.0), (8.0, -2.0)], **snap)
    room(b, "the passage", -20.0, UG, 9.0, [(-26.0, 18.0)], **snap)
    room(b, "the gallery", -17.4, F1, 0.0, [(17.4, -12.0), (0.0, -17.4), (0.0, 17.4)], **snap)
    room(b, "the master's suite", -10.0, F1, -24.6, [(-17.0, -24.0)], **snap)
    room(b, "the radio room", 10.0, F1, -26.0, [(27.0, -24.0)], **snap)
    room(b, "the guest room", 25.0, F1, -4.0, [(25.0, -17.0)], **snap)
    room(b, "the back landing", 26.0, F1, 18.8, [], **snap)
    room(b, "the rose room", -12.0, F1, 26.0, [(-27.0, 26.0)], **snap)
    room(b, "the blue room", 8.0, F1, 26.0, [(26.0, 24.0)], **snap)
    room(b, "the library", -27.0, F1, -3.4, [], **snap)
    room(b, "the yellow room", -24.0, F1, 4.0, [(-24.0, 18.0)], **snap)
    room(b, "the roof terrace", -24.0, ROOF, 0.0, [(-24.0, -24.0), (24.0, 0.0), (0.0, -24.0)], **snap)
    room(b, "the Club Sirocco", 8.0, ROOF, 24.0, [(-12.0, 18.0), (18.0, 26.0)], **snap)
    room(b, "the minzah", 26.0, ROOF, -24.4, [], **snap)
    room(b, "the souk", -54.0, BASE, -20.0, [(-54.0, 20.0), (-54.0, -36.0), (-54.0, 34.0)], **snap)
    room(b, "the lane", -38.0, BASE, 0.0, [(-38.0, -36.0), (24.0, -36.0), (-38.0, 36.0)], **snap)
    room(b, "the garden", 50.0, BASE, -8.0, [(40.0, 22.0), (60.0, 22.0), (40.0, -22.0)], **snap)
    room(b, "the pavilion", 68.0, BASE, 0.0, [], **snap)
    room(b, "the square", 0.0, BASE, 58.0, [(-30.0, 44.0), (30.0, 66.0), (54.0, 52.0), (-54.0, 60.0)], **snap)
    room(b, "the upper quarter", 0.0, UPPER, -50.0, [(-40.0, -50.0), (30.0, -48.0), (64.0, -50.0)], **snap)
    # ---- every staircase, both ends
    mx = (MAIN[0] + MAIN[1]) / 2.0 + 0.2
    stair(b, (mx, GF, MAIN[2] + 1.8), (mx, F1, MAIN[3] - 1.6))
    bx = (BACK[0] + BACK[1]) / 2.0 + 0.2
    stair(b, (bx, GF, BACK[2] - 1.8), (bx, F1, BACK[3] + 1.6))
    rx = (ROOFST[0] + ROOFST[1]) / 2.0 - 0.2
    stair(b, (rx, F1, ROOFST[2] + 1.8), (rx, ROOF, ROOFST[3] - 1.6))
    fx_ = (FURNACE[0] + FURNACE[1]) / 2.0
    stair(b, (fx_, UG, FURNACE[3] + 1.8), (fx_, GF, FURNACE[2] - 2.0))
    tz = (TEA[2] + TEA[3]) / 2.0
    stair(b, (TEA[0] - 1.8, UG, tz), (TEA[1] + 1.6, GF, tz))
    for sx0, sx1 in TERRACE_STEPS:
        stair(b, ((sx0 + sx1) / 2.0, BASE, UPPER_Z + 6.2), ((sx0 + sx1) / 2.0, UPPER, UPPER_Z - 1.6))
    # ---- the spectators' shots
    b.camera(-60.0, 50.0, 90.0, 0.0, 8.0, 0.0)
    b.camera(12.0, GF + 9.0, 12.0, -6.0, GF + 3.0, -6.0)
    b.camera(50.0, 40.0, -10.0, 0.0, 10.0, 30.0)
    shelter = [(-HX, HX, -HX, HX, UG - 1.0, C1), (SOUK[0], SOUK[1], SOUK[2], SOUK[3], -1.0, 9.0),
               (PAVILION[0], PAVILION[1], PAVILION[2], PAVILION[3], -1.0, 10.0),
               (MINZAH[0], MINZAH[1], MINZAH[2], MINZAH[3], ROOF - 1.0, ROOF + 9.0)]
    b.extra.update({
        "accent": "#e8b870", "twist": "sandstorm", "twist_every": [38.0, 52.0], "twist_for": 13.0,
        "twist_warn": 5.0, "round_seconds": 190.0,
        "shelter": [[round(r[0] + b.ox, 2), round(r[1] + b.ox, 2), round(r[2] + b.oz, 2), round(r[3] + b.oz, 2),
                     r[4], r[5]] for r in shelter],
    })


def build(b: ArenaArea) -> None:
    rng = random.Random(1942)
    ground(b, GROUND, soil="#8a6a4a", material="", holes=HOLES)
    perimeter(b, 26.0, OCHRE_DARK, rng=rng, ragged=6.0)
    walls = _walls()
    walls.build(b)
    _terrain(b)
    _slabs(b)
    _stairs(b)
    _rails(b)
    _rooms(b, walls)
    wicks = _furnish(b)
    _outside(b, rng)
    _dressing(b, rng)
    _rigs(b, wicks)
    _meta(b)
    backdrop(b, "city", -6.0, rng, colours=["#c8765e", "#b8664e", "#d8826a"], depth=120.0)
    backdrop(b, "peaks", -30.0, rng, colours=["#8a8aa8", "#9a9ab8"], sides=("z-",), depth=300.0)
