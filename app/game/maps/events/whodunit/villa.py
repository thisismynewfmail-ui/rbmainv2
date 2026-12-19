"""Villa Luminosa -- a sculptor's villa on Lake Como, a summer evening in
1912.

Layout (north is -z, up the mountain; the lake is south, +z)::

    z -80 .. -48  the UPPER GARDEN (26): the cypress walk, the tempietto (the
                  library's secret stair comes up under its floor), the
                  hedge maze, a bench with the view
    z -48 .. -8   the VILLA: GF (14) the sculpture gallery, the hall and its
                  stair, the dining room; behind, the library, the back
                  stair, the kitchen, the pantry.  F1 (26, level with the
                  garden behind) the studio, the upper hall, the master
                  bedroom; the music room, the guest room, the bath.  The
                  roof terrace (38) and the belvedere on the tower (50),
                  the bell in it.
    z  -8 ..  6   the TERRACE (14) and its loggia, the balustrade
    z   6 .. 26   the LOWER GARDEN (6): the parterre and the fountain, the
                  twin stairs up to the terrace with the grotto between
                  them under it, the limonaia
    z  26 .. 36   the QUAY (0): the boathouse, the jetty, the lakeside
                  pavilion, steps down into the shallows
    z  36 ..      the LAKE: shallows (-3) out to the drop, then deep water

The twist is the statues' hour: the tower bell tolls, the lights go out,
and whoever moves is seen.
"""
from __future__ import annotations

import math
import random
from typing import List, Sequence, Tuple

from ..kit import ArenaArea, backdrop, carve, flight, ground, letters, perimeter, rect, slab
from ..prop_panic import furniture as fx
from ..prop_panic.catalogue import WHITE, place, stamp
from ..prop_panic.furniture import TABLE_TOP
from ..prop_panic.rooms import covering, skirt, tiled
from .common import (Walls, chandelier, clear_spot, flat_lamp, flight_rail, hang, paint_room, rail, rail_gaps,
                     rig, room, stair, wall_pic)

HALF = (88.0, 80.0)
SKY = {"top": "#2a3a6a", "horizon": "#ffb87a", "sun": [-0.6, 0.12, 0.5], "clouds": 0.5, "tint": "#ffd8b8"}
AMBIENT = "#7a6a7a"
GROUND = "#5a7a3a"
FOG = 700.0

# ------------------------------------------------------------------ palette
STUCCO = "#e8b888"         # the villa's warm ochre render
STUCCO_DARK = "#c89870"
STONE = "#d8d0c0"          # the balustrades, the quay, the steps
STONE_DARK = "#a8a090"
MARBLE = "#f2efe8"
TERRACOTTA = "#b8583a"
GREEN = "#4a7a3a"
HEDGE = "#3a6a2a"
CYPRESS = "#2a4a2a"
WATER = "#3a7a9a"
GOLD = "#d8a838"
WALNUT = "#6a4428"
CREAM = "#efe4c8"
SHUTTER = "#3a6a4a"
INNER = "#efe6d4"

# ----------------------------------------------------------------- levels
T, P = 1.0, 0.6
H = P / 2.0
BED, WATER_Y = -3.0, -1.2  # the shallows' floor, the lake's face
QUAY, LOW, GF, F1, F2, BEL = 0.0, 6.0, 14.0, 26.0, 38.0, 50.0
C0, C1, C2 = F1 - 0.6, F2 - 0.6, BEL - 0.6
PARAPET = F2 + 3.0         # the roof terrace's parapet
BEL_TOP = BEL + 8.0        # the belvedere's roof
DOOR = 8.0
VX0, VX1, VZ0, VZ1 = -36.0, 36.0, -48.0, -8.0     # the villa
XH0, XH1 = -11.0, 11.0     # the hall: corridors either side of its stair
HALL_A = (-6.0, 0.0)       # the stair's lanes (A goes up from GF and F2)
HALL_B = (0.0, 6.0)
HALL_Z = (-25.0, -13.0)    # its flights run between these
ZM = -28.0                 # the front rooms | the back rooms
WELL_F1 = (HALL_A[0], HALL_A[1], -27.7, -13.0)
WELL_F2 = (HALL_B[0], HALL_B[1], -25.0, -9.0)
WELL_BEL = (HALL_A[0], HALL_A[1], -27.7, -13.0)
TERR = (-8.0, 6.0)         # the terrace in front of the villa (z); it runs back beside it to the hill
LOGGIA = (-30.0, 30.0, -8.0, -2.0)                # its arcade, a balcony on top at F1
LOWZ = (6.0, 26.0)         # the lower garden (z)
QUAYZ = (26.0, 36.0)       # the quay (z)
SHALLOW = 60.0             # the shallows end here; past it, deep water
GROTTO = (-20.0, -8.0, -6.0, 6.0)                 # under the terrace, its arch on the lower garden
TWIN = ((-32.0, -18.0), (18.0, 32.0))             # the twin stairs up to the terrace (x), a landing at the far end
QSTAIR = ((-27.0, -21.0), (21.0, 27.0))           # the quay's stairs up to the lower garden (x)
SIDE = ((-50.0, -44.0), (44.0, 50.0))             # the terrace's stairs up to the upper garden (x), beside the villa
LIMONAIA = (36.0, 60.0, 6.0, 20.0)                 # its back on the terrace's wall, its roof level with it
BOATHOUSE = (36.0, 56.0, 26.0, 36.0)               # its back on the lower garden's wall
JETTY = (-8.0, -2.0, 36.0, 58.0)
PAVILION = (-52.0, -40.0, 27.0, 35.0)
TEMPIETTO = (-30.0, -58.0)                         # its centre (x, z) on the upper garden
SECRET = (-33.0, -27.0, -60.0, -48.0)              # the library's stair up to it: x0, x1, z of its top, z of its foot
MAZE = (8.0, 44.0, -78.0, -54.0)
STATUES = ((-32.0, -13.0), (-26.0, -13.0), (-20.0, -13.0), (-14.0, -13.0), (-32.0, -24.0),
           (-26.0, -24.0))                        # the gallery's plinths
GARDEN_STATUES = ((-30.0, 18.0), (30.0, 18.0), (-44.0, 20.0), (64.0, 23.0))


def _hole_door(a: float, c: float, y: float = GF, h: float = DOOR) -> Tuple[float, float, float, float, str]:
    return (a, c, y, y + h, "door")


def _win(a: float, c: float, y0: float, y1: float) -> Tuple[float, float, float, float, str]:
    return (a, c, y0, y1, "win")


# ================================================================ the walls
def _walls() -> Walls:
    w = Walls(WALNUT, SHUTTER)
    w.proud = 0.08
    w.trim_from_door = True
    dg, win = _hole_door, _win
    top = PARAPET
    # ---- the front, to the lake: the gallery's tall windows, the hall's
    # door, the dining room's french windows; F1's windows, the balcony door
    front = [win(-34.0, -30.0, GF + 2.0, GF + 9.0), win(-26.0, -22.0, GF + 2.0, GF + 9.0),
             win(-18.0, -14.0, GF + 2.0, GF + 9.0), dg(-3.0, 3.0, h=DOOR + 1.0), dg(15.0, 20.4), dg(25.0, 30.4)]
    front += [win(x, x + 4.0, F1 + 2.0, F1 + 9.0) for x in (-34.0, -26.0, -18.0, 14.0, 22.0, 30.0)]
    front += [dg(-2.7, 2.7, F1)]
    w.add("x", VZ1 - T / 2.0, VX0, VX1, GF, top, STUCCO, front, t=T, out=1)
    # ---- the back, into the hill: blind at GF, doors out to the garden at F1
    back = [dg(-2.7, 2.7, F1), dg(-34.0, -28.6, F1), dg(24.0, 29.4, F1), dg(SECRET[0], SECRET[1])]
    back += [win(x, x + 4.0, F1 + 2.0, F1 + 9.0) for x in (-22.0, 14.0)]
    w.add("x", VZ0 + T / 2.0, VX0, VX1, GF, top, STUCCO_DARK, back, t=T, out=-1)
    w.add("z", VX0 + T / 2.0, VZ0 + T, VZ1 - T, GF, top, STUCCO,
          [win(z, z + 4.0, y0 + 2.0, y0 + 9.0) for z in (-40.0, -22.0, -14.0) for y0 in (GF, F1)], t=T, out=-1)
    w.add("z", VX1 - T / 2.0, VZ0 + T, VZ1 - T, GF, top, STUCCO,
          [win(z, z + 4.0, y0 + 2.0, y0 + 9.0) for z in (-40.0, -22.0, -14.0) for y0 in (GF, F1)], t=T, out=1)
    # ---- GF: front | back; the gallery | the hall | the dining room; behind,
    # the library | the back hall | the kitchen
    w.add("x", ZM, VX0 + T, VX1 - T, GF, C0, INNER,
          [dg(-21.0, -15.6), dg(-2.7, 2.7), dg(18.0, 23.4)])
    for x in (XH0, XH1):
        w.add("z", x, ZM + H, VZ1 - T, GF, C0, INNER, [dg(-20.6, -15.2)])
        w.add("z", x, VZ0 + T, ZM - H, GF, C0, INNER, [dg(-40.6, -35.2)])
    w.add("z", 24.0, VZ0 + T, ZM - H, GF, C0, INNER, [dg(-44.0, -38.6)])
    # ---- F1: the studio | the upper hall | the bedroom; behind, the music
    # room | the back hall | the guest room | the bath
    w.add("x", ZM, VX0 + T, VX1 - T, F1, C1, INNER,
          [dg(-21.0, -15.6, F1), dg(-2.7, 2.7, F1), dg(24.0, 29.4, F1)])
    for x in (XH0, XH1):
        w.add("z", x, ZM + H, VZ1 - T, F1, C1, INNER, [dg(-20.6, -15.2, F1)])
        w.add("z", x, VZ0 + T, ZM - H, F1, C1, INNER, [dg(-40.6, -35.2, F1)])
    w.add("z", 24.0, VZ0 + T, ZM - H, F1, C1, INNER, [dg(-44.0, -38.6, F1)])
    # ---- the tower over the hall: its room on the roof (F2), its windows,
    # the belvedere on top
    for x in (XH0, XH1):
        w.add("z", x, ZM + H, VZ1 - T, F2, C2, STUCCO,
              [dg(-21.0, -15.6, F2), win(-26.0, -22.6, F2 + 3.0, BEL - 1.4), win(-13.6, -10.0, F2 + 3.0, BEL - 1.4)],
              out=-1 if x < 0 else 1)
    w.add("x", ZM, XH0 - H, XH1 + H, F2, C2, STUCCO, [win(-3.0, 3.0, F2 + 3.0, BEL - 1.4)], out=-1)
    w.add("x", VZ1 - T / 2.0, XH0 - H, XH1 + H, PARAPET, C2, STUCCO, [win(-3.0, 3.0, PARAPET + 0.6, BEL - 1.4)],
          t=T, out=1)
    return w


XW = 88.0                  # the terraces run out to the cliffs either side


# ================================================================ the ground
def _terrain(b: ArenaArea) -> None:
    """The hillside in its terraces, each a block of earth faced with stone:
    the lower garden's, the terrace's (the villa stands on it, the grotto is
    dug into it), the upper garden's (the library's secret stair goes up
    through it); the shallows' bed, the quay's edge."""
    # the lower garden
    b.box([0.0, LOW / 2.0, (LOWZ[0] + LOWZ[1]) / 2.0], [2 * XW, LOW, LOWZ[1] - LOWZ[0]], STONE_DARK)
    # the terrace, the grotto dug into it
    gx0, gx1, gz0, gz1 = GROTTO
    for x0, x1, z0, z1 in carve((-XW, XW, VZ0, LOWZ[0]), [(gx0, gx1, gz0, gz1)]):
        b.box([(x0 + x1) / 2.0, GF / 2.0, (z0 + z1) / 2.0], [x1 - x0, GF, z1 - z0], STONE_DARK)
    b.box([(gx0 + gx1) / 2.0, LOW / 2.0, (gz0 + gz1) / 2.0], [gx1 - gx0, LOW, gz1 - gz0], STONE_DARK)
    slab(b, (gx0, gx1, gz0, gz1), GF, 0.6, STONE_DARK)
    ax0, ax1 = gx0 + 3.0, gx1 - 3.0                # its arch
    for x0, x1 in ((gx0, ax0), (ax1, gx1)):
        b.box([(x0 + x1) / 2.0, (LOW + GF - 0.6) / 2.0, gz1 - 0.5], [x1 - x0, GF - 0.6 - LOW, 1.0], STONE_DARK)
    b.box([(ax0 + ax1) / 2.0, (LOW + 6.0 + GF - 0.6) / 2.0, gz1 - 0.5], [ax1 - ax0, GF - 0.6 - LOW - 6.0, 1.0],
          STONE_DARK)
    # the upper garden, the secret stair's shaft through it
    sx0, sx1, st, sf = SECRET
    for x0, x1, z0, z1 in carve((-XW, XW, -HALF[1], VZ0), [(sx0, sx1, st, sf)]):
        b.box([(x0 + x1) / 2.0, F1 / 2.0, (z0 + z1) / 2.0], [x1 - x0, F1, z1 - z0], STONE_DARK)
    b.box([(sx0 + sx1) / 2.0, GF / 2.0, (st + sf) / 2.0], [sx1 - sx0, GF, sf - st], STONE_DARK)
    slab(b, (sx0, sx1, st + 7.0, sf), F1, 0.6, STONE_DARK)
    # the shallows' bed, the quay's stone edge over it
    slab(b, (-XW, XW, QUAYZ[1], SHALLOW), BED, 1.2, "#8a7a5a")
    for x0, x1 in ((-XW, 10.0), (16.0, XW)):
        b.box([(x0 + x1) / 2.0, (BED + QUAY) / 2.0, QUAYZ[1] + 0.15], [x1 - x0, QUAY - BED, 0.3], STONE_DARK)
    # the turf, the gravel, the paving on top of it all
    for x0, x1, z0, z1 in carve((-XW, XW, QUAYZ[0], QUAYZ[1]), [BOATHOUSE]):
        tiled(b, (x0, x1, z0, z1), QUAY, STONE, "tiles", 12.0)
    for x0, x1, z0, z1 in carve((-XW, XW, LOWZ[0], LOWZ[1]), [LIMONAIA]):
        tiled(b, (x0, x1, z0, z1), LOW, GREEN, "grass", 16.0)
    for x0, x1, z0, z1 in carve((-XW, XW, TERR[0], LOWZ[0]), [(gx0, gx1, gz0, gz1)]):
        tiled(b, (x0, x1, z0, z1), GF, "#d8c8a8", "tiles", 10.0)
    for x0, x1 in ((-XW, VX0), (VX1, XW)):
        tiled(b, (x0, x1, VZ0, TERR[0]), GF, "#d8c8a8", "tiles", 10.0)
    tiled(b, (gx0, gx1, gz0, gz1), GF, "#d8c8a8", "tiles", 10.0)
    for x0, x1, z0, z1 in carve((-XW, XW, -HALF[1], VZ0), [(sx0, sx1, st, st + 7.0)]):
        tiled(b, (x0, x1, z0, z1), F1, GREEN, "grass", 16.0)
    # the lake: the face of the water over the shallows and out past them
    b.box([0.0, WATER_Y - 0.05, (QUAYZ[1] + 400.0) / 2.0], [800.0, 0.1, 400.0 - QUAYZ[1]], WATER, collide=False,
          material="glass", alpha=0.55)


# ================================================================ the floors
def _slabs(b: ArenaArea) -> None:
    inner = (VX0 + T, VX1 - T, VZ0 + T, VZ1 - T)
    for piece in carve(inner, [WELL_F1]):
        slab(b, piece, F1, 0.6, "#b8a888")
    for piece in carve(inner, [WELL_F2]):
        slab(b, piece, F2, 0.6, "#a89880")
    for piece in carve((XH0 - H, XH1 + H, ZM - H, VZ1), [WELL_BEL]):
        slab(b, piece, BEL, 0.6, STONE)
    # the belvedere's roof on its piers, a lantern on it
    slab(b, (XH0 - 1.0, XH1 + 1.0, ZM - 1.0, VZ1 + 0.5), BEL_TOP + 0.6, 0.6, TERRACOTTA)
    for x in (XH0 - H, 0.0, XH1 + H):
        for z in (ZM, (ZM + VZ1) / 2.0, VZ1 - 0.5):
            if x == 0.0 and z != ZM:
                continue
            b.box([x, (BEL + BEL_TOP) / 2.0, z], [1.2, BEL_TOP - BEL, 1.2], STUCCO)
    b.cyl([0.0, BEL_TOP + 1.6, (ZM + VZ1) / 2.0], [5.0, 2.0, 5.0], TERRACOTTA)
    b.cone([0.0, BEL_TOP + 3.6, (ZM + VZ1) / 2.0], [5.4, 2.0, 5.4], TERRACOTTA)
    # the loggia's roof: the balcony at F1
    lx0, lx1, lz0, lz1 = LOGGIA
    slab(b, (lx0, lx1, lz0, lz1), F1, 0.6, STONE)
    # the boathouse's loft, its roof
    bx0, bx1, bz0, bz1 = BOATHOUSE
    slab(b, (46.0, bx1 - P, bz0 + P, bz1 - P), LOW, 0.6, WALNUT)
    slab(b, (bx0 - 0.6, bx1 + 0.6, bz0, bz1 + 0.8), LOW + 9.0, 0.6, TERRACOTTA)
    # the limonaia's roof, level with the terrace
    mx0, mx1, mz0, mz1 = LIMONAIA
    slab(b, (mx0, mx1, mz0, mz1), GF, 0.6, STONE)


# ================================================================ the stairs
def _stairs(b: ArenaArea) -> None:
    za, zb = HALL_Z
    # ---- the hall's stair, in the middle of it, up all the way
    flight(b, "z", za, zb, HALL_A[0], HALL_A[1], GF, F1, WALNUT, fill=GF)
    flight(b, "z", zb, za, HALL_B[0], HALL_B[1], F1, F2, WALNUT, fill=F1)
    flight(b, "z", za, zb, HALL_A[0], HALL_A[1], F2, BEL, WALNUT, fill=F2)
    for y0, y1, lane, near, far in ((GF, F1, HALL_A, za, zb), (F1, F2, HALL_B, zb, za), (F2, BEL, HALL_A, za, zb)):
        for x in (lane[0] + 0.2, lane[1] - 0.2):
            flight_rail(b, "z", x, near, far, y0, y1, WALNUT, cap=GOLD)
    rail(b, "z", HALL_A[0] - 0.3, WELL_F1[2], WELL_F1[3], F1, WALNUT, cap=GOLD, screen=2.8)
    rail(b, "z", HALL_A[1] + 0.3, WELL_F1[2], za, F1, WALNUT, cap=GOLD, screen=2.8)
    rail(b, "z", HALL_B[1] + 0.3, WELL_F2[2], WELL_F2[3], F2, WALNUT, cap=GOLD, screen=2.8)
    rail(b, "z", HALL_B[0] - 0.3, zb, WELL_F2[3], F2, WALNUT, cap=GOLD, screen=2.8)
    rail(b, "z", HALL_A[0] - 0.3, WELL_BEL[2], WELL_BEL[3], BEL, STONE, cap=STONE)
    rail(b, "z", HALL_A[1] + 0.3, WELL_BEL[2], WELL_BEL[3], BEL, STONE, cap=STONE)
    # ---- the quay's stairs up to the lower garden, the water stair down
    for x0, x1 in QSTAIR:
        flight(b, "z", QUAYZ[0] + 6.0, QUAYZ[0], x0, x1, QUAY, LOW, STONE, fill=QUAY)
        for x in (x0 + 0.2, x1 - 0.2):
            flight_rail(b, "z", x, QUAYZ[0] + 6.0, QUAYZ[0], QUAY, LOW, STONE, cap=STONE)
    flight(b, "z", QUAYZ[1] + 4.0, QUAYZ[1], 10.0, 16.0, BED, QUAY, STONE, fill=BED)
    # ---- the twin stairs up to the terrace, the grotto between them
    for (x0, x1), sgn in zip(TWIN, (-1.0, 1.0)):
        foot, top = (x1, x1 - 8.0) if sgn < 0 else (x0, x0 + 8.0)
        flight(b, "x", foot, top, LOWZ[0], LOWZ[0] + 6.0, LOW, GF, STONE, fill=LOW)
        flight_rail(b, "x", LOWZ[0] + 5.8, foot, top, LOW, GF, STONE, cap=STONE)
        lx0, lx1 = (x0, x0 + 6.0) if sgn < 0 else (x1 - 6.0, x1)
        slab(b, (lx0, lx1, LOWZ[0], LOWZ[0] + 6.0), GF, GF - LOW, STONE)
        rail(b, "x", LOWZ[0] + 5.7, lx0, lx1, GF, STONE, cap=STONE)
        end = lx0 + 0.3 if sgn < 0 else lx1 - 0.3
        rail(b, "z", end, LOWZ[0], LOWZ[0] + 5.4, GF, STONE, cap=STONE)
    # ---- beside the villa, the terrace's stairs up to the upper garden
    for x0, x1 in SIDE:
        flight(b, "z", VZ0 + 12.0, VZ0, x0, x1, GF, F1, STONE, fill=GF)
        for x in (x0 + 0.2, x1 - 0.2):
            flight_rail(b, "z", x, VZ0 + 12.0, VZ0, GF, F1, STONE, cap=STONE)
    # ---- the library's secret stair up into the tempietto
    sx0, sx1, st, sf = SECRET
    flight(b, "z", sf, st, sx0, sx1, GF, F1, STONE_DARK, fill=GF)
    # ---- the boathouse's stair up to its loft
    bx0, bx1, bz0, bz1 = BOATHOUSE
    flight(b, "x", 40.0, 46.0, bz0 + P, bz0 + P + 5.4, QUAY, LOW, WALNUT, fill=QUAY)
    flight_rail(b, "x", bz0 + P + 5.2, 40.0, 46.0, QUAY, LOW, WALNUT, cap=WALNUT)
    rail(b, "z", 46.3, bz0 + P + 5.4, bz1 - P, LOW, WALNUT, cap=WALNUT)


# ======================================================== the balustrades
def _balustrades(b: ArenaArea) -> None:
    """Every edge with a drop: the terrace's front, the lower garden's, the
    quay's on the water, the upper garden's beside the villa, the
    balcony's, the limonaia's roof, the roof terrace and the belvedere."""
    gaps_t2 = [(TWIN[0][0], TWIN[0][0] + 6.0), (TWIN[1][1] - 6.0, TWIN[1][1]), (LIMONAIA[0], LIMONAIA[1])]
    rail_gaps(b, "x", LOWZ[0] - 0.3, -XW, XW, GF, STONE, gaps_t2, cap=STONE)
    gaps_t1 = list(QSTAIR) + [(47.0, 55.0)]
    rail_gaps(b, "x", LOWZ[1] - 0.3, -XW, XW, LOW, STONE, gaps_t1, cap=STONE)
    gaps_q = [(JETTY[0], JETTY[1]), (10.0, 16.0), (BOATHOUSE[0], BOATHOUSE[1])]
    rail_gaps(b, "x", QUAYZ[1] - 0.3, -XW, XW, QUAY, STONE, gaps_q, cap=STONE)
    for x0, x1, gap in ((-XW, VX0, SIDE[0]), (VX1, XW, SIDE[1])):
        rail_gaps(b, "x", VZ0 - 0.3, x0, x1, F1, STONE, [gap], cap=STONE)
    # the balcony on the loggia's roof
    lx0, lx1, lz0, lz1 = LOGGIA
    rail(b, "x", lz1 - 0.3, lx0, lx1, F1, STONE, cap=STONE)
    for x in (lx0 + 0.3, lx1 - 0.3):
        rail(b, "z", x, lz0, lz1 - 0.6, F1, STONE, cap=STONE)
    # the limonaia's roof
    mx0, mx1, mz0, mz1 = LIMONAIA
    rail(b, "x", mz1 - 0.3, mx0, mx1, GF, STONE, cap=STONE)
    for x in (mx0 + 0.3, mx1 - 0.3):
        rail(b, "z", x, mz0, mz1 - 0.6, GF, STONE, cap=STONE)
    # the belvedere, all round
    rail(b, "x", ZM + 0.5, XH0 + 0.2, XH1 - 0.2, BEL, STONE, cap=STONE)
    rail(b, "x", VZ1 - 0.5, XH0 + 0.2, XH1 - 0.2, BEL, STONE, cap=STONE)
    for x in (XH0 + 0.5, XH1 - 0.5):
        rail(b, "z", x, ZM + 0.8, VZ1 - 0.8, BEL, STONE, cap=STONE)


# ============================================================ the outbuildings
def _outbuildings(b: ArenaArea, w: Walls) -> None:
    """The boathouse on the quay, the limonaia in the lower garden (walls
    into ``w`` so their rooms are painted), the loggia's arcade, the
    lakeside pavilion, the tempietto up in the garden, the jetty."""
    dg, win = _hole_door, _win
    bx0, bx1, bz0, bz1 = BOATHOUSE
    top = LOW + 9.0 - 0.6
    w.add("x", bz1 - H, bx0, bx1, QUAY, top, "#8a6a4a", [(38.0, 46.0, QUAY, QUAY + 8.0, "door"),
                                                         win(48.0, 54.0, LOW + 2.0, LOW + 6.0)])
    w.add("x", bz0 + H, bx0, bx1, QUAY, top, "#8a6a4a", [dg(47.6, 53.0, LOW)])
    w.add("z", bx0 + H, bz0 + P, bz1 - P, QUAY, top, "#8a6a4a", [dg(28.6, 34.0, QUAY)])
    w.add("z", bx1 - H, bz0 + P, bz1 - P, QUAY, top, "#8a6a4a", [win(29.0, 33.0, LOW + 2.0, LOW + 6.0)])
    mx0, mx1, mz0, mz1 = LIMONAIA
    front = [dg(mx0 + 3.0, mx0 + 8.4, LOW, 6.6)]
    front += [win(x, x + 3.0, LOW + 1.0, GF - 1.6) for x in (mx0 + 9.6, mx0 + 14.4, mx0 + 19.2)]
    w.add("x", mz1 - H, mx0, mx1, LOW, GF - 0.6, "#e8dcc8", front)
    w.add("z", mx0 + H, mz0, mz1 - P, LOW, GF - 0.6, "#e8dcc8")
    w.add("z", mx1 - H, mz0, mz1 - P, LOW, GF - 0.6, "#e8dcc8", [dg(10.0, 15.4, LOW, 6.6)])
    # the loggia: its columns and the arches between them
    lx0, lx1, lz0, lz1 = LOGGIA
    xs = [lx0 + k * 6.0 for k in range(int((lx1 - lx0) // 6.0) + 1)]
    for x in xs:
        b.box([x, GF + 0.4, lz1 - 0.8], [1.8, 0.8, 1.8], STONE)
        b.cyl([x, (GF + 0.8 + C0 - 2.4) / 2.0, lz1 - 0.8], [1.2, C0 - 2.4 - GF - 0.8, 1.2], MARBLE)
        b.box([x, C0 - 1.9, lz1 - 0.8], [1.8, 1.0, 1.8], STONE)
    b.box([(lx0 + lx1) / 2.0, C0 - 0.7, lz1 - 0.8], [lx1 - lx0 + 1.8, 1.4, 1.4], STONE)
    for a, c in zip(xs, xs[1:]):
        b.box([(a + c) / 2.0, C0 - 2.0, lz1 - 0.8], [c - a - 1.8, 1.2, 0.9], STUCCO)
    # the pavilion on the quay: columns, a roof, a cafe table under it
    px0, px1, pz0, pz1 = PAVILION
    for x in (px0 + 0.6, px1 - 0.6):
        for z in (pz0 + 0.6, pz1 - 0.6):
            b.cyl([x, QUAY + 4.5, z], [0.9, 9.0, 0.9], MARBLE)
    slab(b, (px0 - 0.6, px1 + 0.6, pz0 - 0.6, pz1 + 0.6), QUAY + 9.6, 0.6, STONE)
    b.cone([(px0 + px1) / 2.0, QUAY + 11.2, (pz0 + pz1) / 2.0], [14.0, 2.6, 10.0], TERRACOTTA)
    # the tempietto: eight columns round the secret stair's head, a dome
    tx, tz = TEMPIETTO
    for k in range(8):
        a = k * math.pi / 4.0 + math.pi / 8.0
        cx, cz = tx + math.cos(a) * 9.6, tz + math.sin(a) * 9.6
        b.cyl([cx, F1 + 5.0, cz], [1.2, 10.0, 1.2], MARBLE)
    b.cyl([tx, F1 + 10.4, tz], [21.4, 0.8, 21.4], STONE)
    b.sphere([tx, F1 + 10.8, tz], [19.0, 8.0, 19.0], "#c8c0b0")
    b.cyl([tx, F1 + 14.6, tz], [1.4, 1.6, 1.4], STONE)
    # the jetty on its piles, a bollard or two
    jx0, jx1, jz0, jz1 = JETTY
    slab(b, (jx0, jx1, jz0, jz1), QUAY + 0.5, 0.5, "#8a6a4a")
    for z in (jz0 + 2.0, jz0 + 8.0, jz0 + 14.0, jz1 - 1.0):
        for x in (jx0 + 0.4, jx1 - 0.4):
            b.cyl([x, (BED + QUAY) / 2.0, z], [0.6, QUAY - BED, 0.6], "#5a4a3a")
    for z in (jz0 + 10.0, jz1 - 2.0):
        b.cyl([jx1 - 0.6, QUAY + 1.0, z], [0.7, 1.0, 0.7], "#3a3a40", material="metal")


# ================================================================== the rooms
ROOMS = [
    # name, rect, floor y, ceiling y, walls, floor, floor decal, ceiling, floor skip, ceiling skip
    ("the sculpture gallery", (VX0 + T, XH0 - H, ZM + H, VZ1 - T), GF, C0, "#f2ead8", MARBLE, "villa_marble",
     "#f8f2e4", [], []),
    ("the hall", (XH0 + H, XH1 - H, ZM + H, VZ1 - T), GF, C0, "#e8d8b8", MARBLE, "villa_marble", "#f8f2e4", [],
     [WELL_F1]),
    ("the dining room", (XH1 + H, VX1 - T, ZM + H, VZ1 - T), GF, C0, "#8a3a3a", "#a87848", "villa_parquet",
     "#f2e8d0", [], []),
    ("the library", (VX0 + T, XH0 - H, VZ0 + T, ZM - H), GF, C0, "#3a5a4a", "#8a6a48", "villa_parquet", "#e8dcc0",
     [], []),
    ("the back hall", (XH0 + H, XH1 - H, VZ0 + T, ZM - H), GF, C0, "#e8dcc0", "#c8b8a0", "tiles", "#f2e8d0", [],
     []),
    ("the kitchen", (XH1 + H, 24.0 - H, VZ0 + T, ZM - H), GF, C0, "#f2efe8", "#c86a4a", "tiles", "#f2efe8", [], []),
    ("the pantry", (24.0 + H, VX1 - T, VZ0 + T, ZM - H), GF, C0, "#d8c8a8", "#a89880", "tiles", "#e8dcc0", [], []),
    ("the studio", (VX0 + T, XH0 - H, ZM + H, VZ1 - T), F1, C1, "#f2efe8", "#b8a888", "planks", "#f8f6f0", [], []),
    ("the upper hall", (XH0 + H, XH1 - H, ZM + H, VZ1 - T), F1, C1, "#e8d8b8", "#7a2a2a", "villa_runner",
     "#f8f2e4", [(WELL_F1[0] - 0.6, WELL_F1[1] + 0.6, WELL_F1[2], WELL_F1[3])], [WELL_F2]),
    ("the bedroom", (XH1 + H, VX1 - T, ZM + H, VZ1 - T), F1, C1, "#c8d8e8", "#4a5a7a", "villa_carpet", "#f8f2e4",
     [], []),
    ("the music room", (VX0 + T, XH0 - H, VZ0 + T, ZM - H), F1, C1, "#e8d0d8", "#a87848", "villa_parquet",
     "#f8f2e4", [], []),
    ("the back landing", (XH0 + H, XH1 - H, VZ0 + T, ZM - H), F1, C1, "#e8d8b8", "#7a2a2a", "villa_runner",
     "#f8f2e4", [], []),
    ("the guest room", (XH1 + H, 24.0 - H, VZ0 + T, ZM - H), F1, C1, "#d8e8d0", "#5a7a5a", "villa_carpet",
     "#f8f2e4", [], []),
    ("the blue room", (24.0 + H, VX1 - T, VZ0 + T, ZM - H), F1, C1, "#b8c8e8", "#3a4a6a", "villa_carpet",
     "#f8f2e4", [], []),
    ("the tower room", (XH0 + H, XH1 - H, ZM + H, VZ1 - T), F2, C2, "#e8d8b8", "#a89070", "planks", "#d8c8a8",
     [(WELL_F2[0] - 0.6, WELL_F2[1] + 0.6, WELL_F2[2], WELL_F2[3])], [WELL_BEL]),
    ("the boathouse", (BOATHOUSE[0] + P, BOATHOUSE[1] - P, BOATHOUSE[2] + P, BOATHOUSE[3] - P), QUAY, LOW + 8.4,
     "#a8845a", "#8a6a4a", "planks", "#8a6a4a", [], [(40.0, 46.0, BOATHOUSE[2] + P, BOATHOUSE[2] + P + 5.4)]),
    ("the limonaia", (LIMONAIA[0] + P, LIMONAIA[1] - P, LIMONAIA[2], LIMONAIA[3] - P), LOW, GF - 0.6, "#f2ead8",
     "#c86a4a", "tiles", "#f2ead8", [], []),
]


def _rooms(b: ArenaArea, w: Walls) -> None:
    for name, inner, y0, y1, colour, floor, decal, ceil, skip, cskip in ROOMS:
        paint_room(b, w, inner, y0, y1, colour, floor=floor, decal=decal, ceil=ceil,
                   ceil_decal="villa_coffer" if name in ("the hall", "the sculpture gallery", "the dining room",
                                                         "the library") else "",
                   floor_skip=skip, ceil_skip=cskip)
    # the roof terrace's tiles round the tower
    for piece in carve((VX0 + T, VX1 - T, VZ0 + T, VZ1 - T), [(XH0 - H, XH1 + H, ZM - H, VZ1 - T)]):
        tiled(b, piece, F2, "#c87a5a", "tiles", 10.0)
    # the grotto: its pool's floor, shell-work on its walls
    gx0, gx1, gz0, gz1 = GROTTO
    covering(b, (gx0, gx1, gz0, gz1 - 1.0), LOW, "#8a8478", "tiles")


# ================================================================ furniture
def _plinth(b: ArenaArea, x: float, z: float, y: float, h: float = 2.0, w: float = 2.6) -> None:
    b.box([x, y + h / 2.0, z], [w, h, w], MARBLE)
    b.box([x, y + h + 0.15, z], [w + 0.4, 0.3, w + 0.4], STONE)


def _pot(b: ArenaArea, x: float, z: float, y: float, s: float = 1.0) -> None:
    """A lemon tree in a terracotta pot."""
    b.cyl([x, y + 1.0 * s, z], [2.2 * s, 2.0 * s, 2.2 * s], TERRACOTTA)
    b.cyl([x, y + 2.6 * s, z], [0.3 * s, 1.4 * s, 0.3 * s], "#6a4a2a")
    b.sphere([x, y + 4.0 * s, z], [3.0 * s, 2.6 * s, 3.0 * s], "#3a7a3a", collide=False)


def _cypress(b: ArenaArea, x: float, z: float, y: float, h: float = 14.0) -> None:
    b.cyl([x, y + 1.0, z], [0.8, 2.0, 0.8], "#5a4a3a")
    b.cone([x, y + 2.0 + h / 2.0, z], [3.0, h, 3.0], CYPRESS)


def _olive(b: ArenaArea, x: float, z: float, y: float) -> None:
    b.cyl([x, y + 2.0, z], [0.9, 4.0, 0.9], "#6a5a48")
    b.sphere([x, y + 5.4, z], [6.0, 3.6, 6.0], "#7a8a6a", collide=False)


def _furnish(b: ArenaArea) -> None:
    y = GF
    # ---- the gallery: the plinths (the statues on them move: villa_statue),
    # benches down the middle, chandeliers, paintings on its back wall
    for x, z in STATUES:
        _plinth(b, x, z, y)
    for x in (-30.0, -18.0):
        b.box([x, y + 0.9, -18.4], [5.0, 1.8, 1.6], "#5a3a2a")
    for x in (-29.0, -17.0):
        hang(b, chandelier(drop=3.0, arms=8), x, C0 - 0.04, -18.4)
    for x in (-31.0, -23.0, -15.0):
        wall_pic(b, "z-", ZM + H, x, y + 6.4, 5.0, 4.0, "villa_lake", colour="#f2f0ea", frame=GOLD)
    # ---- the hall: a console, an urn, a chandelier down the stairwell
    b.box([XH0 + H + 0.9, y + 1.6, -11.0], [1.6, 3.2, 3.6], WALNUT)
    b.cyl([XH1 - H - 1.4, y + 1.8, -11.4], [2.0, 3.6, 2.0], "#3a6a8a")
    hang(b, chandelier(drop=6.0, arms=10), 3.0, C1 - 0.04, -26.0)
    # ---- the dining room: the long table, the chairs, the sideboard
    stamp(b, fx.table(16.0, 5.0, "#5a3a24", "#3a2a1a", cloth="#f2f0ea"), 23.0, -18.4, y)
    for k in range(5):
        x = 16.6 + k * 3.2
        for z, face in ((-21.6, 0.0), (-15.2, math.pi)):
            b.box([x, y + 0.9, z], [1.6, 1.8, 1.6], "#7a2a2a")
            b.box([x, y + 3.0, z - 0.6 if face == 0.0 else z + 0.6], [1.6, 2.4, 0.3], "#5a3a24")
    b.box([VX1 - T - 0.96, y + 1.6, -25.6], [1.8, 3.2, 4.0], "#5a3a24")
    hang(b, chandelier(drop=3.4, arms=8), 23.0, C0 - 0.04, -18.4)
    wall_pic(b, "x+", VX1 - T, -18.4, y + 6.8, 6.0, 4.4, "villa_portrait", colour="#f2f0ea", frame=GOLD)
    # ---- the library: shelves all round, the desk, a globe, the chairs,
    # and the bookcase that swings open on the secret stair
    for x in (-32.0, -26.0):
        stamp(b, fx.bookcase(5.6, 9.0, 1.6, "#4a2a1a", seed=int(-x)), x, ZM - H - 0.86, y, 2)
    for z in (-38.6, -33.0):
        stamp(b, fx.bookcase(5.6, 9.0, 1.6, "#4a2a1a", seed=int(-z)), VX0 + T + 0.86, z, y, 1)
    stamp(b, fx.bookcase(5.6, 9.0, 1.6, "#4a2a1a", seed=7), -19.0, VZ0 + T + 0.86, y, 0)
    sx0, sx1, st, sf = SECRET
    b.box([sx0 - 1.0, y + 4.5, VZ0 + T + 2.0], [0.8, 9.0, 3.6], "#4a2a1a")
    for k in range(5):
        b.box([sx0 - 1.0, y + 1.0 + k * 1.8, VZ0 + T + 2.0], [1.0, 0.2, 3.4], "#3a2010")
    b.box([-20.0, y + 1.6, -36.0], [6.0, 3.2, 3.0], "#5a3a24")
    b.cyl([-30.0, y + 1.4, -36.0], [0.4, 2.8, 0.4], GOLD, material="metal")
    b.sphere([-30.0, y + 3.6, -36.0], [2.6, 2.6, 2.6], "#5a8aa8")
    for x, z in ((-24.0, -40.0), (-16.0, -40.0)):
        b.box([x, y + 1.0, z], [2.4, 2.0, 2.4], "#7a3a2a")
        b.box([x, y + 3.0, z - 1.0], [2.4, 2.4, 0.4], "#7a3a2a")
    # ---- the kitchen and the pantry
    for x in (13.4, 17.0):
        stamp(b, fx.stove(3.4, 2.6), x, VZ0 + T + 1.4, y, 0)
    stamp(b, fx.sink_unit(4.0, 2.6), 21.0, VZ0 + T + 1.4, y, 0)
    stamp(b, fx.table(6.0, 3.0, "#c8a878", "#8a6a48"), 17.0, -36.0, y)
    stamp(b, fx.shelf_unit(9.0, 2, 1.4, WALNUT, metal=False), 30.0, VZ0 + T + 0.76, y, 0)
    for x, z in ((33.0, -36.0), (33.0, -33.0), (30.4, -36.0)):
        b.cyl([x, y + 1.6, z], [2.4, 3.2, 2.4], "#6a4428")
    # ---- F1: the studio, the bedroom, the music room, the guest rooms
    y = F1
    for x, z in ((-30.0, -14.0), (-22.0, -22.0)):
        b.box([x, y + 1.6, z], [3.6, 3.2, 3.6], MARBLE)
    b.cyl([-17.0, y + 0.6, -14.0], [3.6, 1.2, 3.6], "#8a6a48")
    stamp(b, fx.shelf_unit(10.0, 2, 1.6, "#c8b898", metal=False), -29.9, ZM + H + 0.86, y, 0)
    for k in range(6):
        b.sphere([-33.6 + k * 1.6, y + 3.7 + 0.5, ZM + H + 0.86], [1.0, 1.2, 1.0], MARBLE, collide=False)
    stamp(b, fx.bed("#5a6a8a", 8.0, 10.0, "#f2f0ea"), 28.0, -16.0, y, 3)
    for x, z in ((23.6, -11.6), (23.6, -20.4)):
        b.box([x, y + 4.5, z], [0.5, 9.0, 0.5], WALNUT)
    b.box([14.0, y + 4.0, ZM + H + 1.3], [5.0, 8.0, 2.4], WALNUT)
    b.box([-24.0, y + 1.6, -38.0], [7.0, 3.2, 4.0], "#1a1a1e")
    b.box([-24.0, y + 3.3, -40.2], [7.0, 0.2, 0.4], "#f2f0ea")
    b.box([-24.0, y + 3.3, -37.6], [6.8, 0.2, 3.4], "#2a2a30")
    b.box([-24.0, y + 0.9, -42.4], [3.0, 1.8, 1.4], "#5a3a24")
    for x, z in ((-32.0, -31.0), (-13.0, -33.0)):
        b.box([x, y + 1.0, z], [2.2, 2.0, 2.2], "#c8a0a8")
    stamp(b, fx.bed("#7a9a7a", 6.0, 8.0, "#f2f0ea"), 17.0, -42.0, y, 0)
    stamp(b, fx.bed("#3a4a7a", 6.0, 8.0, "#f2f0ea"), 30.0, -36.0, y, 0)
    # ---- the tower room: the clock's works, a telescope at the window
    y = F2
    b.box([-7.0, y + 3.0, VZ1 - T - 1.36], [4.0, 6.0, 2.6], "#5a5e66", material="metal")
    b.cyl([8.6, y + 2.0, -10.2], [0.3, 4.0, 0.3], GOLD, material="metal")
    # ---- the roof terrace: deck chairs, pots, the flagpole
    for x, z in ((-28.0, -20.0), (-20.0, -20.0), (20.0, -36.0), (28.0, -20.0)):
        b.box([x, y + 0.8, z], [2.0, 1.6, 4.4], "#e8e0d0")
    for x, z in ((-32.0, -12.0), (32.0, -12.0), (-32.0, -44.0), (32.0, -44.0), (-14.0, -12.0), (14.0, -12.0)):
        _pot(b, x, z, y, 0.8)
    b.cyl([30.0, y + 10.0, -40.0], [0.4, 20.0, 0.4], "#e8e8e0")
    # ---- the terrace: the table laid for dinner, the urns, a telescope
    y = GF
    stamp(b, fx.table(4.0, 14.0, "#e8e0d0", "#8a6a48", cloth="#f2f0ea"), -52.0, -14.0, y)
    for k in range(4):
        for x in (-55.0, -49.0):
            b.box([x, y + 0.9, -19.4 + k * 3.6], [1.4, 1.8, 1.4], "#e8e0d0")
    for x in (-40.0, 40.0, -60.0, 60.0, -76.0, 76.0):
        _pot(b, x, 0.0, y)
    b.cyl([34.0, y + 1.6, 3.6], [0.3, 3.2, 0.3], GOLD, material="metal")
    b.cyl([34.0, y + 3.6, 3.6], [0.5, 2.6, 0.5], GOLD, material="metal")
    for x in (-60.0, -72.0, 60.0, 72.0):
        _olive(b, x, -30.0, y)
    # ---- the grotto: its pool, Neptune's plinth, stalactites, a lamp
    gx0, gx1, gz0, gz1 = GROTTO
    b.box([(gx0 + gx1) / 2.0, LOW + 0.5, gz0 + 2.5], [gx1 - gx0 - 1.0, 1.0, 4.0], "#6a7a7a")
    b.box([(gx0 + gx1) / 2.0, LOW + 0.9, gz0 + 2.5], [gx1 - gx0 - 2.0, 0.2, 3.0], "#3a8aa8", collide=False,
          material="glass", alpha=0.6)
    _plinth(b, (gx0 + gx1) / 2.0, gz0 + 1.2, LOW, 1.0, 2.2)
    for k in range(9):
        x, z = gx0 + 1.5 + (k % 3) * 4.4, gz0 + 1.5 + (k // 3) * 3.6
        b.cone([x, GF - 0.6 - 0.8, z], [0.8, 1.6, 0.8], "#8a8478", collide=False, r=[math.pi, 0.0, 0.0])
    b.box([gx0 + 0.1, LOW + 5.0, (gz0 + gz1) / 2.0], [0.2, 0.6, 0.6], "#ffd27a", collide=False, material="neon")
    # ---- the lower garden: the parterre's hedges, the fountain's basin,
    # statues on pedestals, lemons in pots, benches, the cypresses
    y = LOW
    for x0, x1 in ((-22.0, -9.0), (9.0, 22.0)):
        for z0, z1 in ((15.0, 23.0),):
            b.box([(x0 + x1) / 2.0, y + 1.2, z0 + 0.4], [x1 - x0, 2.4, 0.8], HEDGE)
            b.box([(x0 + x1) / 2.0, y + 1.2, z1 - 0.4], [x1 - x0, 2.4, 0.8], HEDGE)
            b.box([x0 + 0.4, y + 1.2, (z0 + z1) / 2.0], [0.8, 2.4, z1 - z0 - 1.6], HEDGE)
            b.box([x1 - 0.4, y + 1.2, (z0 + z1) / 2.0], [0.8, 2.4, z1 - z0 - 1.6], HEDGE)
            b.box([(x0 + x1) / 2.0, y + 0.1, (z0 + z1) / 2.0], [x1 - x0 - 1.6, 0.2, z1 - z0 - 1.6], "#c83a5a",
                  collide=False)
    b.cyl([0.0, y + 0.6, 18.0], [8.0, 1.2, 8.0], STONE)
    b.cyl([0.0, y + 1.1, 18.0], [7.2, 0.2, 7.2], "#3a8aa8", collide=False, material="glass", alpha=0.6)
    b.cyl([0.0, y + 2.6, 18.0], [1.6, 3.0, 1.6], STONE)
    b.cyl([0.0, y + 4.2, 18.0], [4.0, 0.4, 4.0], STONE)
    for x, z in GARDEN_STATUES:
        _plinth(b, x, z, y, 2.4)
    for x in (-60.0, -48.0, 66.0, 76.0):
        _pot(b, x, 14.0, y)
    for x in (-80.0, -70.0, 80.0):
        _cypress(b, x, 12.0, y)
    for x, z in ((-40.0, 24.0), (-56.0, 24.0), (70.0, 24.0)):
        b.box([x, y + 0.9, z], [5.0, 1.8, 1.6], STONE)
    # ---- the limonaia: lemon trees in their tubs, the gardener's bench
    mx0, mx1, mz0, mz1 = LIMONAIA
    for x in (mx0 + 6.0, mx0 + 12.0, mx0 + 18.0):
        for z in (mz0 + 4.0, mz0 + 10.0):
            _pot(b, x, z, y, 0.9)
    b.box([mx1 - 3.0, y + 1.6, mz0 + 2.0], [4.0, 3.2, 2.4], "#8a6a48")
    # ---- the quay: lamps, bollards, benches; the pavilion's cafe table
    y = QUAY
    for x in (-70.0, -34.0, -14.0, 6.0, 30.0, 64.0):
        b.cyl([x, y + 5.0, 34.6], [0.6, 10.0, 0.6], "#2a2a30", material="metal")
        b.box([x, y + 10.4, 34.6], [1.4, 1.0, 1.4], "#ffe2a8", material="neon")
    for x in (-60.0, 10.0, 70.0):
        b.box([x, y + 0.9, 28.0], [5.0, 1.8, 1.6], STONE)
    px0, px1, pz0, pz1 = PAVILION
    b.cyl([(px0 + px1) / 2.0, y + 1.4, (pz0 + pz1) / 2.0], [0.4, 2.8, 0.4], "#2a2a30")
    b.cyl([(px0 + px1) / 2.0, y + 2.95, (pz0 + pz1) / 2.0], [3.6, 0.3, 3.6], "#f2f0ea")
    # rails round the secret stair's head in the tempietto
    sx0, sx1, st, sf = SECRET
    for x in (sx0 - 0.3, sx1 + 0.3):
        rail(b, "z", x, st, st + 7.0, F1, STONE, cap=STONE)
    rail(b, "x", st + 7.3, sx0 - 0.6, sx1 + 0.6, F1, STONE, cap=STONE)
    # ---- the upper garden: the cypress walk from the back door, the maze,
    # benches, olives
    y = F1
    for z in (-54.0, -60.0, -66.0, -72.0):
        for x in (-6.0, 6.0):
            _cypress(b, x, z, y, 16.0)
    mx0, mx1, mz0, mz1 = MAZE
    b.box([(mx0 + mx1) / 2.0, y + 2.0, mz0], [mx1 - mx0, 4.0, 1.0], HEDGE)
    for x0, x1 in ((mx0, 20.0), (26.0, mx1)):
        b.box([(x0 + x1) / 2.0, y + 2.0, mz1], [x1 - x0, 4.0, 1.0], HEDGE)
    for x in (mx0, mx1):
        b.box([x, y + 2.0, (mz0 + mz1) / 2.0], [1.0, 4.0, mz1 - mz0], HEDGE)
    for x0, x1, z in ((mx0 + 7.0, mx1, -60.0), (mx0, mx1 - 7.0, -66.0), (mx0 + 7.0, mx1, -72.0)):
        b.box([(x0 + x1) / 2.0, y + 2.0, z], [x1 - x0, 4.0, 1.0], HEDGE)
    b.box([(mx0 + mx1) / 2.0 + 4.0, y + 2.0, mz0 + 3.0], [1.0, 4.0, 5.0], HEDGE)
    for x in (-56.0, -70.0, 56.0, 70.0):
        _olive(b, x, -64.0, y)
    b.box([0.0, y + 0.9, -77.4], [6.0, 1.8, 1.6], STONE)


# ============================================================ the dressing
def _face(b: ArenaArea, z: float, x0: float, x1: float, y0: float, y1: float, out: float,
          skip: Sequence[Tuple[float, float]] = ()) -> None:
    """Ashlar on the face of a terrace's wall at ``z`` (``out`` the side it
    faces), in panels, round the stairs and doors in ``skip``."""
    spans = [(x0, x1)]
    for a, c in skip:
        nxt = []
        for u0, u1 in spans:
            if c <= u0 or a >= u1:
                nxt.append((u0, u1))
                continue
            if a > u0:
                nxt.append((u0, a))
            if c < u1:
                nxt.append((c, u1))
        spans = nxt
    for u0, u1 in spans:
        n = max(1, int(math.ceil((u1 - u0) / 8.0)))
        for k in range(n):
            a, c = u0 + (u1 - u0) * k / n, u0 + (u1 - u0) * (k + 1) / n
            b.box([(a + c) / 2.0, (y0 + y1) / 2.0, z + out * 0.03], [c - a, y1 - y0, 0.04], STONE_DARK, collide=False,
                  decal="villa_ashlar")


def _dressing(b: ArenaArea, rng: random.Random) -> None:
    """Ashlar and ivy on the terraces' walls, rocks and cypresses at the
    cliffs' feet, the villa's string course, cornice and quoins, pediments
    over its windows, rough stone round the grotto's mouth."""
    _face(b, LOWZ[1], -XW, XW, QUAY, LOW, 1.0, list(QSTAIR) + [(BOATHOUSE[0], BOATHOUSE[1])])
    _face(b, LOWZ[0], -XW, XW, LOW, GF, 1.0, [(TWIN[0][0], TWIN[0][1]), (TWIN[1][0], TWIN[1][1]),
                                              (GROTTO[0], GROTTO[1]), (LIMONAIA[0], LIMONAIA[1])])
    for x0, x1, gap in ((-XW, VX0, SIDE[0]), (VX1, XW, SIDE[1])):
        _face(b, VZ0, x0, x1, GF, F1, 1.0, [gap])
    # ivy hanging down the walls
    ivy: List[Tuple[float, float, float]] = []
    for k in range(40):
        x = rng.uniform(-XW + 4.0, XW - 4.0)
        which = rng.choice(((LOWZ[1], QUAY, LOW), (LOWZ[0], LOW, GF)))
        z, y0, y1 = which
        if z == LOWZ[1] and (any(a - 3 < x < c + 3 for a, c in QSTAIR) or BOATHOUSE[0] - 3 < x < BOATHOUSE[1] + 3):
            continue
        if z == LOWZ[0] and (any(a - 3 < x < c + 3 for a, c in TWIN) or GROTTO[0] - 3 < x < GROTTO[1] + 3 or
                             LIMONAIA[0] - 3 < x < LIMONAIA[1] + 3):
            continue
        w, h = rng.uniform(2.0, 5.0), rng.uniform(2.0, y1 - y0 - 0.5)
        if any(pz == z and abs(px - x) < (pw + w) / 2.0 + 0.4 for px, pz, pw in ivy):
            continue
        ivy.append((x, z, w))
        b.box([x, y1 - h / 2.0 - 0.05, z + 0.06], [w, h, 0.02], rng.choice(("#3a6a2a", "#2e5a24", "#4a7a32")),
              collide=False)
    # the cliffs' feet: rocks, cypresses
    for side in (-1.0, 1.0):
        for z, y in ((-70.0, F1), (-60.0, F1), (-30.0, GF), (-14.0, GF), (12.0, LOW), (20.0, LOW), (30.0, QUAY)):
            x = side * (XW - 3.0)
            b.sphere([x, y + 1.0, z + rng.uniform(-2.0, 2.0)], [rng.uniform(4.0, 7.0), 3.4, rng.uniform(4.0, 6.0)],
                     "#7a7468", collide=False)
            _cypress(b, side * (XW - 7.0), z + 4.0, y, rng.uniform(12.0, 18.0))
    # the cliffs either side and behind: rock faces on the walls
    for x, sgn in ((-HALF[0], 1.0), (HALF[0], -1.0)):
        for k in range(10):
            z0, z1 = -HALF[1] + k * 16.8, -HALF[1] + (k + 1) * 16.8
            for y0, y1 in ((BED, 24.0), (24.0, 52.0)):
                b.box([x + sgn * 0.03, (y0 + y1) / 2.0, (z0 + z1) / 2.0], [0.04, y1 - y0, z1 - z0], "#7a7468",
                      collide=False, decal="villa_rock")
    for k in range(11):
        x0, x1 = -HALF[0] + k * 16.0, -HALF[0] + (k + 1) * 16.0
        for y0, y1 in ((F1, 39.0), (39.0, 52.0)):
            b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, -HALF[1] + 0.03], [x1 - x0, y1 - y0, 0.04], "#7a7468",
                  collide=False, decal="villa_rock")
    # the villa: a string course at F1, the cornice, quoins at its corners
    for z, sgn in ((VZ1, 1.0), (VZ0, -1.0)):
        b.box([0.0, F1 + 0.5, z + sgn * 0.25], [VX1 - VX0 + 1.0, 0.6, 0.5], STONE)
        b.box([0.0, PARAPET + 0.25, z + sgn * 0.4], [VX1 - VX0 + 1.6, 0.5, 0.8], STONE)
    for x, sgn in ((VX0, -1.0), (VX1, 1.0)):
        b.box([x + sgn * 0.25, F1 + 0.5, (VZ0 + VZ1) / 2.0], [0.5, 0.6, VZ1 - VZ0], STONE)
        b.box([x + sgn * 0.4, PARAPET + 0.25, (VZ0 + VZ1) / 2.0], [0.8, 0.5, VZ1 - VZ0], STONE)
    for x in (VX0, VX1):
        for z in (VZ0, VZ1):
            for k in range(int((PARAPET - GF) // 2.4)):
                y = GF + 1.2 + k * 2.4
                if abs(y - (F1 + 0.5)) < 1.6:
                    continue
                wx, wz = (1.6, 0.8) if k % 2 else (0.8, 1.6)
                b.box([x + (0.2 if x > 0 else -0.2), y, z + (0.2 if z > -20 else -0.2)], [wx + 0.4, 1.0, wz + 0.4],
                      STONE)
    for x in (-34.0, -26.0, -18.0, 14.0, 22.0, 30.0):
        b.box([x + 2.0, F1 + 9.0 + 0.85, VZ1 + 0.35], [5.4, 0.5, 0.7], STONE)
        b.box([x + 2.0, F1 + 9.0 + 1.35, VZ1 + 0.25], [3.6, 0.5, 0.5], STONE)
        b.box([x + 2.0, F1 + 2.0 - 0.75, VZ1 + 0.35], [5.0, 0.3, 0.7], STONE)
    for x in (-34.0, -26.0, -18.0):
        b.box([x + 2.0, GF + 2.0 - 0.75, VZ1 + 0.35], [5.0, 0.3, 0.7], STONE)
    # rough stone round the grotto's mouth
    gx0, gx1, gz0, gz1 = GROTTO
    for k in range(11):
        a = k * math.pi / 10.0
        x = (gx0 + gx1) / 2.0 + math.cos(a) * 4.0
        y = LOW + 5.4 + math.sin(a) * 2.2 if 0 < k < 10 else LOW + 1.0 + (k % 2) * 2.0
        b.sphere([x, y, gz1 + 0.2], [1.6, 1.4, 0.9], "#8a8478", collide=False)


# ===================================================================== rigs
def _rigs(b: ArenaArea) -> None:
    at = b.at
    for i, (x, z) in enumerate(STATUES):
        rig(b, "villa_statue", x, GF + 2.3, z, math.pi if z > -18 else 0.0, pose=i % 4, seed=i)
    for i, (x, z) in enumerate(GARDEN_STATUES):
        rig(b, "villa_statue", x, LOW + 2.7, z, math.pi, pose=(i + 1) % 4, seed=10 + i)
    gx0, gx1, gz0, gz1 = GROTTO
    rig(b, "villa_statue", (gx0 + gx1) / 2.0, LOW + 1.3, gz0 + 1.2, 0.0, pose=4, seed=20, scale=1.25)
    rig(b, "villa_angel", 0.0, F1, -76.0, 0.0, path=[(-3.0, F1, -76.0), (0.0, F1, -70.0), (3.0, F1, -64.0)])
    rig(b, "villa_fountain", 0.0, LOW + 4.4, 18.0, 0.0, basin=LOW + 1.2)
    rig(b, "villa_bell", 3.0, BEL_TOP - 0.2, -18.0, 0.0)
    rig(b, "villa_lanterns", 0.0, 0.0, 0.0, 0.0,
        pts=[(x, LOW + 0.1, z) for x, z in ((-10.0, 7.0), (10.0, 7.0), (-10.0, 25.0), (10.0, 25.0), (-40.0, 14.0),
                                            (40.0, 24.0))] +
            [(x, GF + 0.1, 5.0) for x in (-36.0, -6.0, 6.0, 36.0)] +
            [(x, F1 + 0.1, -50.0) for x in (-10.0, 10.0)])
    rig(b, "villa_steamer", 0.0, WATER_Y, 150.0, 0.0, span=260.0)
    rig(b, "villa_sailboats", 0.0, WATER_Y, 110.0, 0.0, n=4, span=220.0)
    rig(b, "villa_swans", 20.0, WATER_Y, 48.0, 0.0, n=3, r=10.0)
    rig(b, "villa_motorboat", JETTY[1] + 3.2, WATER_Y, 50.0, 0.0)
    rig(b, "villa_rowboat", -40.0, WATER_Y, 80.0, 0.0)
    rig(b, "villa_seaplane", 0.0, WATER_Y, 120.0, 0.0, span=320.0)
    rig(b, "villa_sculptor", -22.0, F1, -18.6, math.pi, block=at(-22.0, F1 + 3.2, -22.0))
    rig(b, "villa_pianist", -24.0, F1, -41.85, 0.0)                 # on the bench's front, the keys at hand
    rig(b, "villa_dinner", -52.0, GF, -14.0, 0.0)
    rig(b, "villa_fireflies", 0.0, LOW + 3.0, 18.0, 0.0, n=40, rx=70.0, rz=8.0)
    rig(b, "villa_fireflies", 0.0, F1 + 3.0, -64.0, 0.0, n=30, rx=70.0, rz=12.0, seed=3)
    rig(b, "villa_flag", 30.0, F2 + 20.0, -40.0, 0.0)
    rig(b, "villa_peacock", -50.0, GF, -20.0, 0.0, path=[(-50.0, GF, -20.0), (-70.0, GF, -12.0), (-58.0, GF, -2.0)])
    rig(b, "villa_clockwork", -7.0, F2 + 6.1, VZ1 - T - 1.36, math.pi)
    rig(b, "villa_grottodrips", (gx0 + gx1) / 2.0, LOW + 1.0, gz0 + 2.5, 0.0)
    # ---- the house's own help, the birds, the candles, the smoke
    rig(b, "wd_walker", 6.0, GF, 0.0, 0.0, look="waiter", carry="tray", speed=4.5, pause=3.0,
        path=[(-30.0, GF, 0.6), (-46.0, GF, 0.6), (-46.0, GF, -12.0)])
    rig(b, "wd_walker", -20.0, LOW, 18.0, 0.0, look="gardener", speed=3.0, pause=5.0, seed=3,
        path=[(-20.0, LOW, 16.0), (-20.0, LOW, 24.0), (20.0, LOW, 24.0)])
    rig(b, "wd_walker", 12.0, GF, -40.0, 0.0, look="maid", carry="tray", speed=4.0, pause=2.0, seed=5,
        path=[(12.0, GF, -40.0), (4.0, GF, -40.0), (4.0, GF, -31.0)])
    # (a violinist playing to the dinner party on the terrace; the cooks at
    # the range and the kitchen table)
    rig(b, "wd_npc", -49.0, GF, -4.0, -2.85, act="play", thing="violin", look="musician", seed=2)
    rig(b, "wd_npc", 13.0, GF, -42.95, math.pi, act="stir", look="chef", top=3.2, pot=1, seed=4)
    rig(b, "wd_npc", 17.0, GF, -33.15, math.pi, act="chop", look="chef", top=3.0, seed=6)
    rig(b, "wd_birds", 0.0, 40.0, 20.0, 0.0, n=8, r=40.0, colour="#2a2a30", speed=0.5)
    rig(b, "wd_birds", -10.0, F1 + 20.0, -60.0, 0.0, n=5, r=18.0, bats=True, seed=4)
    rig(b, "wd_candles", 0.0, GF + TABLE_TOP, 0.0, 0.0,
        pts=[(-52.0, GF + TABLE_TOP + 0.1, z) for z in (-19.0, -14.0, -9.0)] +
            [(x, GF + TABLE_TOP + 0.1, -18.4) for x in (18.0, 23.0, 28.0)])
    for x, y, z, seed in ((20.0, PARAPET + 4.0, -44.0, 1), (-20.0, PARAPET + 4.0, -44.0, 2)):
        b.box([x, (F2 + PARAPET + 3.2) / 2.0, z], [2.4, PARAPET + 3.2 - F2, 2.4], STUCCO_DARK)
        rig(b, "wd_smoke", x, y, z, 0.0, n=5, rise=10.0, spread=1.4, size=1.6, colour="#c8c0c0", a=0.3, seed=seed)
    rig(b, "wd_fan", 23.0, C0, -18.4 + 6.0, 0.0, r=2.6, speed=1.6)
    rig(b, "wd_clock", XH1 - H - 0.06, GF + 6.5, -26.0, -math.pi / 2.0, r=1.4, pendulum=3.0)


# ===================================================================== marks
def _meta(b: ArenaArea) -> None:
    spawns = [(-30.0 + k * 4.0, 1.6) for k in range(16)]
    for x, z in spawns:
        b.team_spawn("start", x, GF, z, yaw=0.0)
    snap = dict(snap=True)
    room(b, "the terrace", 0.0, GF, 1.0, [(-30.0, 2.0), (30.0, 2.0), (-60.0, -20.0), (60.0, -20.0)], **snap)
    room(b, "the loggia", -18.0, GF, -5.0, [(18.0, -5.0)], **snap)
    room(b, "the sculpture gallery", -22.0, GF, -18.4, [(-33.0, -11.0), (-12.0, -26.0)], **snap)
    room(b, "the hall", 7.4, GF, -18.0, [(-7.4, -11.0)], **snap)
    room(b, "the dining room", 23.0, GF, -12.0, [(33.0, -25.0)], **snap)
    room(b, "the library", -22.0, GF, -32.0, [(-33.0, -44.0), (-12.0, -44.0)], **snap)
    room(b, "the back hall", 0.0, GF, -40.0, [(7.0, -30.0)], **snap)
    room(b, "the kitchen", 17.0, GF, -42.0, [(12.0, -31.0)], **snap)
    room(b, "the pantry", 30.0, GF, -31.0, [], **snap)
    room(b, "the studio", -22.0, F1, -12.0, [(-33.0, -25.0), (-13.0, -26.0)], **snap)
    room(b, "the upper hall", 7.4, F1, -18.0, [(-7.4, -26.0)], **snap)
    room(b, "the bedroom", 18.0, F1, -18.0, [(33.0, -24.0)], **snap)
    room(b, "the music room", -22.0, F1, -32.0, [(-33.0, -44.0)], **snap)
    room(b, "the back landing", 0.0, F1, -40.0, [(-7.0, -31.0)], **snap)
    room(b, "the guest room", 17.0, F1, -33.0, [], **snap)
    room(b, "the blue room", 30.0, F1, -32.0, [], **snap)
    room(b, "the balcony", -12.0, F1, -5.0, [(14.0, -5.0)], **snap)
    room(b, "the tower room", 7.4, F2, -18.0, [(-7.4, -11.0)], **snap)
    room(b, "the roof terrace", -24.0, F2, -30.0, [(24.0, -30.0), (-28.0, -12.0), (28.0, -44.0)], **snap)
    room(b, "the belvedere", 7.0, BEL, -20.0, [(-7.0, -10.0)], **snap)
    room(b, "the grotto", -14.0, LOW, 1.0, [], **snap)
    room(b, "the lower garden", -20.0, LOW, 16.0, [(20.0, 16.0), (-60.0, 20.0), (64.0, 22.0)], **snap)
    room(b, "the limonaia", 48.0, LOW, 16.0, [(56.0, 9.0)], **snap)
    room(b, "the limonaia's roof", 48.0, GF, 12.0, [], **snap)
    room(b, "the quay", 0.0, QUAY, 31.0, [(-60.0, 31.0), (66.0, 31.0), (-30.0, 30.0)], **snap)
    room(b, "the pavilion", -46.0, QUAY, 31.0, [], **snap)
    room(b, "the boathouse", 41.0, QUAY, 33.0, [], **snap)
    b.mark("clue", 51.0, LOW, 31.0)
    room(b, "the jetty", -5.0, QUAY + 0.5, 50.0, [], **snap)
    room(b, "the shallows", 24.0, BED, 48.0, [(-30.0, 50.0)], **snap)
    room(b, "the upper garden", -10.0, F1, -64.0, [(-50.0, -70.0), (50.0, -56.0), (60.0, -76.0)], **snap)
    room(b, "the tempietto", -30.0, F1, -64.0, [], **snap)
    room(b, "the maze", 26.0, F1, -63.0, [(12.0, -75.0), (40.0, -57.0)], **snap)
    # ---- every staircase, both ends
    za, zb = HALL_Z
    ma, mb = sum(HALL_A) / 2.0, sum(HALL_B) / 2.0
    stair(b, (ma, GF, za - 1.8), (ma, F1, zb + 1.6))
    stair(b, (mb, F1, zb + 1.8), (mb, F2, za - 1.6))
    stair(b, (ma, F2, za - 1.8), (ma, BEL, zb + 1.6))
    for x0, x1 in QSTAIR:
        stair(b, ((x0 + x1) / 2.0, QUAY, QUAYZ[0] + 7.8), ((x0 + x1) / 2.0, LOW, QUAYZ[0] - 1.6))
    stair(b, (13.0, BED, QUAYZ[1] + 5.8), (13.0, QUAY, QUAYZ[1] - 1.6))
    for (x0, x1), sgn in zip(TWIN, (-1.0, 1.0)):
        foot, top = (x1, x1 - 8.0) if sgn < 0 else (x0, x0 + 8.0)
        landing = (x0 + 3.0) if sgn < 0 else (x1 - 3.0)
        stair(b, (foot - sgn * 1.8, LOW, LOWZ[0] + 3.0), (landing, GF, LOWZ[0] - 1.6))
    for x0, x1 in SIDE:
        stair(b, ((x0 + x1) / 2.0, GF, VZ0 + 13.8), ((x0 + x1) / 2.0, F1, VZ0 - 1.6))
    sx0, sx1, st, sf = SECRET
    stair(b, ((sx0 + sx1) / 2.0, GF, sf + 3.0), ((sx0 + sx1) / 2.0, F1, st - 1.6))
    stair(b, (38.4, QUAY, 29.3), (48.0, LOW, 29.3))
    # ---- the spectators' shots
    b.camera(-70.0, 60.0, 120.0, 0.0, 14.0, -10.0)
    b.camera(40.0, GF + 10.0, 10.0, -20.0, GF + 3.0, -12.0)
    b.camera(-40.0, F1 + 30.0, -90.0, 0.0, F1, -40.0)
    b.extra.update({
        "accent": "#ffe8a8", "twist": "statues", "twist_every": [40.0, 55.0], "twist_for": 14.0,
        "twist_warn": 6.0, "round_seconds": 190.0, "fall_y": -12.0, "fall_what": "the lake",
    })


def build(b: ArenaArea) -> None:
    b.void = True                 # past the shallows the lake has no bottom
    rng = random.Random(1912)
    ground(b, GREEN, soil="#6a5a40", holes=[(-HALF[0] - b.margin, HALF[0] + b.margin, QUAYZ[1],
                                              HALF[1] + b.margin)])
    perimeter(b, 52.0, "#6a6458", rng=rng, ragged=10.0, gaps=("z+",))
    walls = _walls()
    _outbuildings(b, walls)
    walls.build(b)
    _terrain(b)
    _slabs(b)
    _stairs(b)
    _balustrades(b)
    _rooms(b, walls)
    _furnish(b)
    _dressing(b, rng)
    _rigs(b)
    _meta(b)
    backdrop(b, "peaks", -70.0, rng, colours=["#5a6a7a", "#4a5a6a", "#6a7a8a"], sides=("z+",), depth=320.0)
    backdrop(b, "hills", -10.0, rng, colours=["#3a4a3a", "#45553f"], sides=("z+",), depth=160.0)
