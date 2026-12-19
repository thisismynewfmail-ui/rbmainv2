"""Thalassa Deep -- an undersea research station on the floor of the
Caribbean, 1964.

Layout (north is -z)::

                      the MARINE LAB (N): tanks, the wet porch down to the
                      seabed; upstairs the biologist's office, the library
                                  |  the north tube
    ENGINEERING (W): the  --- the HUB: the mess (D1), the control room (D2),
    reactor, the airlock   |  the observation dome on top (D3)
    down to the seabed;    |       --- the CREW QUARTERS (E): bunks, the
    upstairs hydroponics   |           galley; upstairs the commander's
                           |           cabin and the sick bay
                      the MOON POOL (S): the pool open to the sea below, the
                      mini-sub, the dive locker; upstairs the sub control
                      room and the decompression chamber

All of it stands on legs over the seabed (0): the decks are at 8 and 19,
the dome's at 30.  Outside: the coral garden, the kelp, the wreck of the
Corazon to the north-east, the old diving bell, a rock arch, and to the
south the edge of the trench.

The twist is the seaquake: the station lurches, and out on the seabed the
current takes you.
"""
from __future__ import annotations

import math
import random
from typing import List, Sequence, Tuple

from ..kit import ArenaArea, backdrop, carve, flight, ground, letters, perimeter, rect, slab
from ..prop_panic import furniture as fx
from ..prop_panic.catalogue import WHITE, place, stamp
from ..prop_panic.furniture import TABLE_TOP
from ..prop_panic.rooms import covering, tiled
from .common import (Walls, clear_spot, flat_lamp, flight_rail, paint_room, rig, room, stair, wall_pic)

HALF = (84.0, 84.0)
SKY = {"top": "#021018", "horizon": "#0a4a6a", "sun": [0.2, 0.9, 0.3], "clouds": 0.0, "tint": "#7ad8ff"}
AMBIENT = "#3a6a8a"
GROUND = "#c8b888"
FOG = 230.0

# ------------------------------------------------------------------ palette
HULL = "#d8dce0"           # the modules' painted steel
HULL_DARK = "#9aa4ae"
ORANGE = "#e8783a"         # the station's safety orange
YELLOW = "#f2c83a"
SAND = "#c8b888"
STEEL = "#6a727c"
DECK = "#5a646e"
TEAL = "#2a8a8a"
WOOD = "#8a6a48"
GLASS = "#9fd8ff"

# ----------------------------------------------------------------- levels
T, P = 1.0, 0.6
H = P / 2.0
SEABED, D1, D2, D3 = 0.0, 8.0, 19.0, 30.0
C1, C2 = D2 - 0.6, D3 - 0.6
ROOF = D3                  # the modules' roofs (the hub carries on up to the dome)
DOOR = 7.0
HUB = (-16.0, 16.0, -16.0, 16.0)
MODS = {
    "N": (-12.0, 12.0, -60.0, -30.0),
    "S": (-12.0, 12.0, 30.0, 60.0),
    "E": (30.0, 60.0, -12.0, 12.0),
    "W": (-60.0, -30.0, -12.0, 12.0),
}
TUBE = 3.0                 # the tubes' half width (6 wide inside)
HUB_A = (-6.0, 0.0)        # the hub's stair: lanes A and B
HUB_B = (0.0, 6.0)
HUB_Z = (-6.0, 6.0)        # its flights between these
MOON = (-6.0, 6.0, 38.0, 50.0)                    # the moon pool's opening in the south module's floor
TRENCH = 70.0              # the seabed falls away past here
WRECK = (34.0, 74.0, -66.0, -50.0)                # the Corazon, x0, x1, z0, z1
BELL = (-52.0, -52.0)      # the old diving bell
ARCH = (52.0, 40.0)        # the rock arch


def _door(a: float, c: float, y: float = D1, h: float = DOOR) -> Tuple[float, float, float, float, str]:
    return (a, c, y, y + h, "door")


def _port(a: float, c: float, y0: float, y1: float) -> Tuple[float, float, float, float, str]:
    return (a, c, y0, y1, "win")


# ================================================================ the walls
def _walls() -> Walls:
    w = Walls(ORANGE, "#3a4048")
    w.proud = 0.08
    w.trim_from_door = True
    dg, win = _door, _port
    # ---- the hub: a tube's door on each side at D1, portholes all round
    hx0, hx1, hz0, hz1 = HUB
    for z, out in ((hz0, -1), (hz1, 1)):
        holes = [dg(-TUBE, TUBE)] + [win(x, x + 3.0, y + 2.5, y + 6.0) for x in (-13.0, 9.0) for y in (D1, D2)]
        holes += [win(-2.0, 2.0, D2 + 2.5, D2 + 6.0)]
        w.add("x", z + (T / 2.0 if out < 0 else -T / 2.0), hx0, hx1, D1, C2, HULL, holes, t=T, out=out)
    for x, out in ((hx0, -1), (hx1, 1)):
        holes = [dg(-TUBE, TUBE)] + [win(z, z + 3.0, y + 2.5, y + 6.0) for z in (-13.0, 9.0) for y in (D1, D2)]
        holes += [win(-2.0, 2.0, D2 + 2.5, D2 + 6.0)]
        w.add("z", x + (T / 2.0 if out < 0 else -T / 2.0), hz0 + T, hz1 - T, D1, C2, HULL, holes, t=T, out=out)
    # ---- the four modules: each a box on two decks, its tube's door
    # towards the hub, its own portholes; the north has the wet porch's door,
    # the west the airlock's
    for key, (x0, x1, z0, z1) in MODS.items():
        long_x = (x1 - x0) > (z1 - z0)
        for z, out in ((z0, -1), (z1, 1)):
            holes = [win(x, x + 3.0, y + 2.5, y + 6.0) for x in (x0 + 4.0, x1 - 7.0) for y in (D1, D2)]
            if key == "N" and out > 0 or key == "S" and out < 0:
                holes.append(dg(-TUBE, TUBE))
            if key == "N" and out < 0:
                holes.append(dg(-3.0, 3.0))
            if key in ("E", "W"):
                holes += [win((x0 + x1) / 2.0 - 1.5, (x0 + x1) / 2.0 + 1.5, D1 + 2.5, D1 + 6.0)]
            w.add("x", z + (T / 2.0 if out < 0 else -T / 2.0), x0, x1, D1, ROOF, HULL, holes, t=T, out=out)
        for x, out in ((x0, -1), (x1, 1)):
            holes = [win(z, z + 3.0, y + 2.5, y + 6.0) for z in (z0 + 4.0, z1 - 7.0) for y in (D1, D2)]
            if key == "E" and out < 0 or key == "W" and out > 0:
                holes.append(dg(-TUBE, TUBE))
            if key == "W" and out < 0:
                holes.append(dg(-3.0, 3.0))
            if key in ("N", "S"):
                holes += [win((z0 + z1) / 2.0 - 1.5, (z0 + z1) / 2.0 + 1.5, D1 + 2.5, D1 + 6.0)]
            w.add("z", x + (T / 2.0 if out < 0 else -T / 2.0), z0 + T, z1 - T, D1, ROOF, HULL, holes, t=T, out=out)
    # ---- the tubes between them (their walls; their roofs are slabs)
    for key, (x0, x1, z0, z1) in MODS.items():
        if key in ("N", "S"):
            za, zb = (z1, HUB[2]) if key == "N" else (HUB[3], z0)
            for x in (-TUBE - H, TUBE + H):
                w.add("z", x, za, zb, D1, D1 + 7.6, HULL_DARK, [win(za + 4.0, za + 7.0, D1 + 2.5, D1 + 5.5)])
        else:
            xa, xb = (HUB[1], x0) if key == "E" else (x1, HUB[0])
            for z in (-TUBE - H, TUBE + H):
                w.add("x", z, xa, xb, D1, D1 + 7.6, HULL_DARK, [win(xa + 4.0, xa + 7.0, D1 + 2.5, D1 + 5.5)])
    return w


MOON = (-3.0, 9.0, 40.0, 48.0)                     # the moon pool's opening (its east half the ladder-stair)
WELL_HUB2 = (HUB_A[0], HUB_A[1], HUB_Z[0] - 4.0, HUB_Z[1])
WELL_HUB3 = (HUB_B[0], HUB_B[1], HUB_Z[0], HUB_Z[1] + 4.0)
# each module's stair: axis, lane (lo, hi), foot, top; its well in D2
MSTAIR = {
    "N": ("z", (5.0, 11.0), -36.0, -48.0),
    "S": ("z", (-11.0, -5.0), 36.0, 48.0),
    "E": ("x", (5.0, 11.0), 36.0, 48.0),
    "W": ("x", (-11.0, -5.0), -36.0, -48.0),
}


def _well(key: str) -> Tuple[float, float, float, float]:
    axis, (a, c), foot, top = MSTAIR[key]
    sgn = 1.0 if top > foot else -1.0
    lo, hi = sorted((foot - sgn * 4.0, top))
    return (lo, hi, a, c) if axis == "x" else (a, c, lo, hi)


def _inner(r: Tuple[float, float, float, float]) -> Tuple[float, float, float, float]:
    return (r[0] + T, r[1] - T, r[2] + T, r[3] - T)


def _railing(b: ArenaArea, axis: str, at: float, lo: float, hi: float, y: float, colour: str = YELLOW,
             cap: str = "", screen: float = 0.0, height: float = 3.2) -> None:
    """A railing: a clear panel that stops a body (and the bots' graph), as
    tall as ``screen`` over the rail where a ceiling is near; a handrail, a
    mid rail and posts in ``colour``."""
    if hi - lo < 0.05:
        return
    span, m = hi - lo, (lo + hi) / 2.0
    n = max(1, int(span // 1.4))
    top = height + screen
    if axis == "x":
        b.box([m, y + 0.02 + (top - 0.14) / 2.0, at], [span, top - 0.14, 0.1], "#cfe8f0", material="glass", alpha=0.1)
        b.box([m, y + height - 0.12, at], [span, 0.24, 0.3], colour, material="metal")
        b.box([m, y + height * 0.5, at], [span, 0.16, 0.24], colour, material="metal")
        for k in range(n + 1):
            b.box([lo + span * k / n, y + (height - 0.06) / 2.0, at], [0.16, height - 0.06, 0.16], colour, material="metal")
    else:
        b.box([at, y + 0.02 + (top - 0.14) / 2.0, m], [0.1, top - 0.14, span], "#cfe8f0", material="glass", alpha=0.1)
        b.box([at, y + height - 0.12, m], [0.3, 0.24, span], colour, material="metal")
        b.box([at, y + height * 0.5, m], [0.24, 0.16, span], colour, material="metal")
        for k in range(n + 1):
            b.box([at, y + (height - 0.06) / 2.0, lo + span * k / n], [0.16, height - 0.06, 0.16], colour, material="metal")


# ================================================================ the decks
def _slabs(b: ArenaArea) -> None:
    hub = _inner(HUB)
    slab(b, hub, D1, 0.6, DECK)
    for piece in carve(hub, [WELL_HUB2]):
        slab(b, piece, D2, 0.6, DECK)
    for piece in carve((HUB[0], HUB[1], HUB[2], HUB[3]), [WELL_HUB3]):
        slab(b, piece, D3, 0.6, DECK)
    for key, r in MODS.items():
        inner = _inner(r)
        if key == "S":
            for piece in carve(inner, [MOON]):
                slab(b, piece, D1, 0.6, DECK)
        else:
            slab(b, inner, D1, 0.6, DECK)
        for piece in carve(inner, [_well(key)]):
            slab(b, piece, D2, 0.6, DECK)
        slab(b, (r[0] - 0.4, r[1] + 0.4, r[2] - 0.4, r[3] + 0.4), ROOF + 0.6, 0.6, HULL_DARK)
    # the tubes' floors and roofs
    for key, (x0, x1, z0, z1) in MODS.items():
        if key in ("N", "S"):
            za, zb = (z1, HUB[2]) if key == "N" else (HUB[3], z0)
            slab(b, (-TUBE, TUBE, za, zb), D1, 0.6, DECK)
            slab(b, (-TUBE - P, TUBE + P, za, zb), D1 + 8.2, 0.6, HULL_DARK)
        else:
            xa, xb = (HUB[1], x0) if key == "E" else (x1, HUB[0])
            slab(b, (xa, xb, -TUBE, TUBE), D1, 0.6, DECK)
            slab(b, (xa, xb, -TUBE - P, TUBE + P), D1 + 8.2, 0.6, HULL_DARK)
    # the porches outside the wet porch's door and the airlock's
    slab(b, (-4.0, 4.0, MODS["N"][2] - 6.0, MODS["N"][2]), D1, 0.6, DECK)
    slab(b, (MODS["W"][0] - 6.0, MODS["W"][0], -4.0, 4.0), D1, 0.6, DECK)


def _legs(b: ArenaArea) -> None:
    """The station's legs down to the seabed, cross-braced, a foot each."""
    for key, (x0, x1, z0, z1) in list(MODS.items()) + [("H", HUB)]:
        for x in (x0 + 1.5, (x0 + x1) / 2.0, x1 - 1.5):
            for z in (z0 + 1.5, z1 - 1.5):
                b.cyl([x, (SEABED + D1 - 0.6) / 2.0, z], [1.4, D1 - 0.6 - SEABED, 1.4], STEEL, material="metal")
                b.cyl([x, SEABED + 0.3, z], [2.6, 0.6, 2.6], "#5a5e66", material="metal")
    for key, (x0, x1, z0, z1) in MODS.items():
        for z in (z0 + 1.5, z1 - 1.5):
            b.box([(x0 + x1) / 2.0, D1 - 1.4, z], [x1 - x0 - 3.0, 0.6, 0.6], STEEL, material="metal")


# ================================================================ the stairs
def _stairs(b: ArenaArea) -> None:
    za, zb = HUB_Z
    flight(b, "z", za, zb, HUB_A[0], HUB_A[1], D1, D2, DECK, fill=D1)
    flight(b, "z", zb, za, HUB_B[0], HUB_B[1], D2, D3, DECK, fill=D2)
    for y0, y1, lane, near, far in ((D1, D2, HUB_A, za, zb), (D2, D3, HUB_B, zb, za)):
        for x in (lane[0] + 0.2, lane[1] - 0.2):
            flight_rail(b, "z", x, near, far, y0, y1, YELLOW, cap=YELLOW)
    _railing(b, "z", HUB_A[0] - 0.3, WELL_HUB2[2], WELL_HUB2[3], D2, YELLOW, cap=YELLOW, screen=1.8)
    _railing(b, "z", HUB_A[1] + 0.3, WELL_HUB2[2], za, D2, YELLOW, cap=YELLOW, screen=1.8)
    _railing(b, "x", WELL_HUB2[2] - 0.3, HUB_A[0] - 0.6, HUB_A[1] + 0.6, D2, YELLOW, cap=YELLOW, screen=1.8)
    _railing(b, "z", HUB_B[1] + 0.3, WELL_HUB3[2], WELL_HUB3[3], D3, YELLOW, cap=YELLOW)
    _railing(b, "z", HUB_B[0] - 0.3, zb, WELL_HUB3[3], D3, YELLOW, cap=YELLOW)
    _railing(b, "x", WELL_HUB3[3] + 0.3, HUB_B[0] - 0.6, HUB_B[1] + 0.6, D3, YELLOW, cap=YELLOW)
    # each module's own stair up to its upper deck
    for key, (axis, (a, c), foot, top) in MSTAIR.items():
        flight(b, axis, foot, top, a, c, D1, D2, DECK, fill=D1)
        for u in (a + 0.2, c - 0.2):
            flight_rail(b, axis, u, foot, top, D1, D2, YELLOW, cap=YELLOW)
        lo, hi = sorted((foot, top))
        wx0, wx1, wz0, wz1 = _well(key)
        sgn = 1.0 if top > foot else -1.0
        beyond = (foot - sgn * 4.0, foot)
        inner_side = c + 0.3 if a < 0 else a - 0.3
        if axis == "z":
            _railing(b, "z", inner_side, wz0, wz1, D2, YELLOW, cap=YELLOW, screen=1.8)
            _railing(b, "x", foot - sgn * 4.3, a - (0.6 if a > 0 else 0.0), c + (0.6 if a < 0 else 0.0), D2, YELLOW,
                 cap=YELLOW, screen=1.8)
        else:
            _railing(b, "x", inner_side, wx0, wx1, D2, YELLOW, cap=YELLOW, screen=1.8)
            _railing(b, "z", foot - sgn * 4.3, a - (0.6 if a > 0 else 0.0), c + (0.6 if a < 0 else 0.0), D2, YELLOW,
                 cap=YELLOW, screen=1.8)
    # the moon pool's ladder-stair up from the seabed
    mx0, mx1, mz0, mz1 = MOON
    flight(b, "z", mz0, mz1, 3.0, mx1, SEABED, D1, STEEL, fill=SEABED)
    flight_rail(b, "z", 3.2, mz0, mz1, SEABED, D1, YELLOW, cap=YELLOW)
    _railing(b, "z", mx0 - 0.3, mz0, mz1, D1, YELLOW, cap=YELLOW)
    _railing(b, "x", mz0 - 0.3, mx0 - 0.6, 3.0, D1, YELLOW, cap=YELLOW)
    # the wet porch's stair and the airlock's, down to the seabed
    nz0 = MODS["N"][2]
    flight(b, "z", nz0 - 14.0, nz0 - 6.0, -3.0, 3.0, SEABED, D1, STEEL, fill=SEABED)
    for x in (-2.8, 2.8):
        flight_rail(b, "z", x, nz0 - 14.0, nz0 - 6.0, SEABED, D1, YELLOW, cap=YELLOW)
    for x in (-3.7, 3.7):
        _railing(b, "z", x, nz0 - 6.0, nz0, D1, YELLOW, cap=YELLOW)
    wx0 = MODS["W"][0]
    flight(b, "x", wx0 - 14.0, wx0 - 6.0, -3.0, 3.0, SEABED, D1, STEEL, fill=SEABED)
    for z in (-2.8, 2.8):
        flight_rail(b, "x", z, wx0 - 14.0, wx0 - 6.0, SEABED, D1, YELLOW, cap=YELLOW)
    for z in (-3.7, 3.7):
        _railing(b, "x", z, wx0 - 6.0, wx0, D1, YELLOW, cap=YELLOW)


def _rails_outside(b: ArenaArea) -> None:
    """The moon pool's rails, the dome deck's, the porches'."""
    mx0, mx1, mz0, mz1 = MOON
    _railing(b, "x", mz0 - 0.3, mx0 - 0.6, mx1 + 0.6, D1, YELLOW, cap=YELLOW)
    _railing(b, "z", mx0 - 0.3, mz0, mz1, D1, YELLOW, cap=YELLOW)
    _railing(b, "z", mx1 + 0.3, mz0, mz1, D1, YELLOW, cap=YELLOW)
    _railing(b, "x", mz1 + 0.3, mx0 - 0.6, 3.0, D1, YELLOW, cap=YELLOW)
    # the dome deck: a rail round its edge
    hx0, hx1, hz0, hz1 = HUB
    _railing(b, "x", hz0 + 0.3, hx0, hx1, D3, YELLOW, cap=YELLOW)
    _railing(b, "x", hz1 - 0.3, hx0, hx1, D3, YELLOW, cap=YELLOW)
    for x in (hx0 + 0.3, hx1 - 0.3):
        _railing(b, "z", x, hz0 + 0.6, hz1 - 0.6, D3, YELLOW, cap=YELLOW)
    # the dome over it, its ribs
    b.sphere([0.0, D3 + 0.6, 0.0], [30.0, 26.0, 30.0], GLASS, collide=False, material="glass", alpha=0.18)
    for k in range(8):
        a = k * math.pi / 4.0
        b.box([math.cos(a) * 14.6, D3 + 5.0, math.sin(a) * 14.6], [0.5, 10.0, 0.5], STEEL, collide=False,
              material="metal")
    b.cyl([0.0, D3 + 13.4, 0.0], [3.0, 0.6, 3.0], STEEL, collide=False, material="metal")


# ================================================================== the rooms
def _rooms(b: ArenaArea, w: Walls) -> None:
    hub = _inner(HUB)
    paint_room(b, w, hub, D1, C1, "#d8e0e4", floor="#4a5a6a", decal="station_deck", ceil="#b8c0c8",
               ceil_skip=[WELL_HUB2])
    paint_room(b, w, hub, D2, C2, "#c8d4dc", floor="#3a4a5a", decal="station_deck", ceil="#a8b0b8",
               floor_skip=[(WELL_HUB2[0] - 0.6, WELL_HUB2[1] + 0.6, WELL_HUB2[2] - 0.6, WELL_HUB2[3])],
               ceil_skip=[WELL_HUB3])
    for piece in carve((HUB[0] + 0.6, HUB[1] - 0.6, HUB[2] + 0.6, HUB[3] - 0.6),
                       [(WELL_HUB3[0] - 0.6, WELL_HUB3[1] + 0.6, WELL_HUB3[2], WELL_HUB3[3] + 0.6)]):
        tiled(b, piece, D3, "#2a3a4a", "station_deck", 10.0)
    colours = {"N": ("#d8ecec", "#c8dce0"), "S": ("#c8d8e0", "#d0d8e0"), "E": ("#e8e0d0", "#e0d8e8"),
               "W": ("#d0d8c8", "#d8e8d0")}
    for key, r in MODS.items():
        inner = _inner(r)
        lo, hi = colours[key]
        well = _well(key)
        paint_room(b, w, inner, D1, C1, lo, floor="#4a5a6a", decal="station_deck", ceil="#b8c0c8",
                   floor_skip=[MOON] if key == "S" else [], ceil_skip=[well])
        pad = (well[0] - (0.6 if well[0] > inner[0] + 0.1 else 0.0), well[1] + (0.6 if well[1] < inner[1] - 0.1 else 0.0),
               well[2] - (0.6 if well[2] > inner[2] + 0.1 else 0.0), well[3] + (0.6 if well[3] < inner[3] - 0.1 else 0.0))
        paint_room(b, w, inner, D2, ROOF, hi, floor="#5a6470", decal="station_deck", ceil="#b8c0c8",
                   floor_skip=[pad])
    for key, (x0, x1, z0, z1) in MODS.items():
        if key in ("N", "S"):
            za, zb = (z1, HUB[2]) if key == "N" else (HUB[3], z0)
            inner = (-TUBE, TUBE, za, zb)
        else:
            xa, xb = (HUB[1], x0) if key == "E" else (x1, HUB[0])
            inner = (xa, xb, -TUBE, TUBE)
        paint_room(b, w, inner, D1, D1 + 7.6, "#a8b4bc", floor="#4a5a6a", decal="station_deck", ceil="#8a949c",
                   sides=("x-", "x+") if key in ("N", "S") else ("z-", "z+"))


# ================================================================ furniture
def _console(b: ArenaArea, x: float, z: float, y: float, along: str, n: int = 3) -> None:
    """A run of consoles against a wall: grey cabinets, green screens,
    dials."""
    for k in range(n):
        cx, cz = (x + (k - (n - 1) / 2.0) * 3.2, z) if along == "x" else (x, z + (k - (n - 1) / 2.0) * 3.2)
        b.box([cx, y + 1.8, cz], [3.0, 3.6, 2.0] if along == "x" else [2.0, 3.6, 3.0], "#7a8288", material="metal")
        b.box([cx, y + 3.7, cz], [3.0, 0.2, 2.0] if along == "x" else [2.0, 0.2, 3.0], "#4a5258", material="metal")


def _furnish(b: ArenaArea) -> None:
    # ---- the hub: the mess (D1), the control room (D2), the dome (D3)
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            x, z = sx * 11.0, sz * 11.0
            b.cyl([x, D1 + 1.4, z], [0.5, 2.8, 0.5], STEEL, material="metal")
            b.cyl([x, D1 + 2.9, z], [4.0, 0.3, 4.0], "#e8e4d8")
            for a in (0.6, 2.2, 3.8, 5.4):
                b.cyl([x + math.cos(a) * 2.8, D1 + 0.9, z + math.sin(a) * 2.8], [1.2, 1.8, 1.2], ORANGE)
    b.box([HUB[1] - T - 1.06, D1 + 2.4, -7.0], [1.8, 4.8, 3.0], "#c83a2a")
    b.box([HUB[1] - T - 2.0, D1 + 3.0, -7.0], [0.06, 2.4, 2.0], "#ffe8a8", collide=False, material="neon")
    wall_pic(b, "z-", HUB[2] + T, -9.0, D1 + 4.6, 5.0, 3.4, "station_board", colour="#c8a878", frame=WOOD)
    _console(b, -12.8, 0.0, D2, "z", 3)
    _console(b, 12.8, 0.0, D2, "z", 3)
    _console(b, -9.0, -12.8, D2, "x", 2)
    b.box([9.0, D2 + 1.6, -11.0], [5.0, 3.2, 3.0], WOOD)
    b.box([9.0, D2 + 3.25, -11.0], [4.6, 0.1, 2.6], "#e8dcc0", collide=False, decal="station_chart")
    b.cyl([9.0, D2 + 1.2, 11.0], [1.6, 2.4, 1.6], ORANGE)
    for k in range(6):
        a = k * math.pi / 3.0 + 0.5
        b.box([math.cos(a) * 10.5, D3 + 1.0, math.sin(a) * 10.5], [2.2, 2.0, 2.2], "#2a6a8a")
    b.cyl([-9.0, D3 + 2.0, 9.0], [0.3, 4.0, 0.3], STEEL, material="metal")
    # ---- the marine lab (N): tanks, the dissection table, microscopes;
    # upstairs the biologist's office and the library
    x0, x1, z0, z1 = _inner(MODS["N"])
    for z in (-56.0, -50.0, -44.0):
        b.box([x0 + 1.26, D1 + 2.0, z], [2.4, 4.0, 4.6], GLASS, material="glass", alpha=0.35)
        b.box([x0 + 1.26, D1 + 0.2, z], [2.4, 0.4, 4.6], STEEL, material="metal")
    stamp(b, fx.table(8.0, 3.0, "#d8dcdc", STEEL), -3.0, -44.0, D1)
    for x in (-5.0, -1.0):
        b.cyl([x, D1 + TABLE_TOP + 0.5, -44.0], [0.5, 1.0, 0.5], "#2a2a30", material="metal")
    stamp(b, fx.shelf_unit(8.0, 2, 1.4, STEEL), -3.0, z0 + 0.76, D1, 0)
    stamp(b, fx.table(6.0, 3.0, WOOD, WOOD), -4.0, -52.0, D2)
    stamp(b, fx.bookcase(6.0, 8.0, 1.6, WOOD, seed=3), -4.0, z0 + 0.86, D2, 0)
    stamp(b, fx.bookcase(6.0, 8.0, 1.6, WOOD, seed=5), x0 + 0.86, -40.0, D2, 1)
    wall_pic(b, "z+", z1, -4.0, D2 + 5.6, 7.0, 3.0, "station_fishbones", colour="#e8e0d0", frame=WOOD)
    # ---- the crew's quarters (E): the galley, bunks; upstairs the
    # commander's cabin and the sick bay
    x0, x1, z0, z1 = _inner(MODS["E"])
    stamp(b, fx.stove(3.4, 2.6), 36.0, z0 + 1.4, D1, 0)
    stamp(b, fx.counter(6.0, 2.6, "#e8e4d8", "#7a8288"), 41.0, z0 + 1.4, D1, 0)
    stamp(b, fx.fridge("#e8f0f0", 3.4, 2.8, 7.0), x1 - 1.5, z0 + 1.6, D1, 0)
    for x in (52.0, 56.0):
        for y in (D1, D1 + 4.0):
            b.box([x, y + 1.2, z1 - 3.6], [3.0, 0.6, 6.6], "#e8e4d8")
            b.box([x, y + 0.5, z1 - 3.7], [3.2, 1.0, 6.6], STEEL, material="metal")
        b.box([x, D1 + 3.6, z1 - 0.3], [3.2, 7.2, 0.4], STEEL, material="metal")
    stamp(b, fx.table(5.0, 3.0, "#e8e4d8", STEEL), 44.0, 0.0, D1)
    stamp(b, fx.bed("#2a4a6a", 4.0, 7.0, "#f2f0ea"), 55.0, z0 + 4.0, D2, 0)
    stamp(b, fx.table(4.0, 2.4, WOOD, WOOD), 46.0, z0 + 1.6, D2)
    for x in (34.0, 38.0):
        b.box([x, D2 + 1.0, z0 + 4.8], [3.0, 2.0, 7.0], STEEL, material="metal")
        b.box([x, D2 + 2.2, z0 + 4.8], [2.8, 0.4, 6.8], "#f2f0ea")
    b.box([x1 - 0.86, D2 + 3.0, 0.0], [1.4, 6.0, 4.0], "#f2f0ea")
    b.box([x1 - 1.6, D2 + 3.6, 0.0], [0.06, 1.0, 1.0], "#c83a2a", collide=False)
    # ---- the moon pool (S): the dive locker; upstairs the sub control
    # room and the decompression chamber
    x0, x1, z0, z1 = _inner(MODS["S"])
    for k in range(4):
        z = 52.0 + k * 1.6
        b.box([x1 - 0.86, D1 + 3.0, z], [1.2, 6.0, 1.2], "#c8a040")
        b.sphere([x1 - 0.86, D1 + 6.6, z], [1.4, 1.4, 1.4], "#c89a3a", material="metal")
    for k in range(5):
        b.cyl([x0 + 6.0 + k * 1.2, D1 + 1.6, z1 - 0.8], [1.0, 3.2, 1.0], YELLOW, material="metal")
    _console(b, 3.0, z1 - 1.06, D2, "x", 3)
    b.cyl([-2.0, D2 + 3.2, 40.0], [6.0, 6.4, 6.0], "#8a949c", material="metal")
    b.cyl([-2.0, D2 + 3.2, 37.0], [1.6, 1.6, 0.2], GLASS, collide=False, material="glass", alpha=0.5,
          r=[math.pi / 2.0, 0.0, 0.0])
    # ---- engineering (W): the reactor, pumps; upstairs hydroponics
    x0, x1, z0, z1 = _inner(MODS["W"])
    b.cyl([-45.0, D1 + 3.0, 5.0], [7.0, 6.0, 7.0], "#5a6470", material="metal")
    b.cyl([-45.0, D1 + 6.4, 5.0], [7.6, 0.8, 7.6], ORANGE, material="metal")
    for x in (-38.0, -52.0):
        b.box([x, D1 + 1.6, z1 - 1.66], [3.0, 3.2, 3.0], "#4a7a5a", material="metal")
    b.box([-45.0, C1 - 0.6, 0.0], [26.0, 0.8, 0.8], "#8a5a3a", material="metal")
    for k in range(3):
        x = -54.0 + k * 6.0
        stamp(b, fx.shelf_unit(5.0, 2, 1.6, STEEL), x, z1 - 0.86, D2, 2)
        for j in range(4):
            b.box([x - 1.6 + j * 1.05, D2 + 3.4 + 0.3 + 0.4, z1 - 0.86], [0.8, 0.8, 1.2], "#3a9a3a", collide=False)
        b.box([x, D2 + 6.6 + 0.6, z1 - 0.86], [4.4, 0.2, 0.6], "#c8ff8a", collide=False, material="neon")
    for k, (x, z) in enumerate(((-56.0, -9.0), (-53.4, -9.0), (-56.0, -6.4))):
        b.box([x, D2 + 1.0, z], [2.4, 2.0, 2.4], "#8a6a44")


# ================================================================ outside
def _seabed(b: ArenaArea, rng: random.Random) -> None:
    """The coral and the kelp beds, rocks, the arch, the wreck of the
    Corazon, the old diving bell, floodlights, the cable to the surface."""
    # rocks and coral heads (the big ones solid), well clear of the station
    def clear(x: float, z: float, r: float) -> bool:
        for (x0, x1, z0, z1) in list(MODS.values()) + [HUB, WRECK]:
            if x0 - r - 6.0 < x < x1 + r + 6.0 and z0 - r - 6.0 < z < z1 + r + 6.0:
                return False
        if abs(x) < 8 and (abs(z) < 80):
            return False
        if abs(z) < 8 and abs(x) < 80:
            return False
        return z < TRENCH - 8.0
    placed = 0
    for k in range(80):
        x, z = rng.uniform(-78.0, 78.0), rng.uniform(-78.0, 64.0)
        r = rng.uniform(2.0, 5.0)
        if not clear(x, z, r):
            continue
        placed += 1
        if placed % 3 == 0:
            b.sphere([x, r * 0.3, z], [r * 2.0, r * 1.4, r * 1.8], rng.choice(("#6a6a62", "#5a5e5a", "#7a766a")))
        else:
            for j in range(4):
                a = j * 1.57 + rng.uniform(0, 1)
                cx, cz = x + math.cos(a) * r * 0.5, z + math.sin(a) * r * 0.5
                h = rng.uniform(1.0, 3.6)
                b.cone([cx, h / 2.0, cz], [1.2, h, 1.2], rng.choice(("#e8785a", "#f2a8c8", "#c84a8a", "#f2d84a",
                                                                     "#8ad8c8")), collide=False)
            b.sphere([x, 0.6, z], [r, 1.4, r], rng.choice(("#c86a5a", "#d88a4a", "#a85a8a")), collide=False)
        if placed >= 34:
            break
    # the rock arch
    ax, az = ARCH
    for dx in (-6.0, 6.0):
        b.box([ax + dx, 5.75, az], [4.0, 11.5, 5.0], "#6a6458")
    b.box([ax, 13.0, az], [16.0, 3.0, 4.6], "#6a6458")
    b.sphere([ax, 14.4, az], [14.0, 3.0, 5.6], "#7a7468", collide=False)
    # the ridge along the trench's lip, with ways through
    for x0, x1 in ((-78.0, -40.0), (-30.0, 0.0), (10.0, 44.0), (54.0, 78.0)):
        b.box([(x0 + x1) / 2.0, 1.2, TRENCH - 2.0], [x1 - x0, 2.4, 3.0], "#5a5a52")
    # the old diving bell, a hiding place
    bx, bz = BELL
    b.box([bx, 4.0, bz - 4.7], [10.0, 8.0, 0.6], "#8a7a4a", material="metal")
    for x in (bx - 4.7, bx + 4.7):
        b.box([x, 4.0, bz + 0.3], [0.6, 8.0, 9.4], "#8a7a4a", material="metal")
    for x in (bx - 3.7, bx + 3.7):
        b.box([x, 4.0, bz + 4.7], [1.4, 8.0, 0.6], "#8a7a4a", material="metal")
    b.cyl([bx, 8.4, bz], [10.4, 0.8, 10.4], "#8a7a4a", material="metal")
    b.cone([bx, 10.4, bz], [9.0, 3.2, 9.0], "#8a7a4a", material="metal")
    b.cyl([bx, 12.6, bz], [1.6, 1.2, 1.6], "#6a5a3a", material="metal")
    # floodlights on poles round the station, the cable going up
    for x, z in ((-24.0, -24.0), (24.0, -24.0), (-24.0, 24.0), (24.0, 24.0)):
        b.cyl([x, 6.0, z], [0.6, 12.0, 0.6], STEEL, material="metal")
        b.box([x, 12.4, z], [1.6, 1.0, 1.6], "#fff4c8", material="neon")
    b.cyl([0.0, D3 + 13.6 + 40.0, 0.0], [0.8, 80.0, 0.8], "#2a2a30", collide=False, material="metal")
    letters(b, 0.0, D2 + 3.0, HUB[3] + 0.02, "THALASSA DEEP", 1.6, "#1e3a5a", "#f2c83a", facing="z+")


def _wreck(b: ArenaArea) -> None:
    """The Corazon: a freighter sunk on her keel, her side stove in so a
    diver can walk into the hold; a ladder up to the deck; her mast down
    across the sand, her funnel fallen."""
    x0, x1, z0, z1 = WRECK
    deck = 9.0
    gap = (48.0, 56.0)
    for z in (z0, z1):
        for a, c in ((x0, gap[0]), (gap[1], x1)) if z == z1 else ((x0, x1),):
            b.box([(a + c) / 2.0, deck / 2.0, z + (0.4 if z == z0 else -0.4)], [c - a, deck, 0.8], "#5a3a2a")
    for x in (x0, x1):
        b.box([x + (0.4 if x == x0 else -0.4), deck / 2.0, (z0 + z1) / 2.0], [0.8, deck, z1 - z0 - 1.6], "#5a3a2a")
    b.box([(gap[0] + gap[1]) / 2.0, deck - 1.2, z1 - 0.4], [gap[1] - gap[0], 2.4, 0.8], "#5a3a2a")
    for piece in carve((x0 + 0.8, x1 - 0.8, z0 + 0.8, z1 - 0.8), [(40.0, 46.0, -62.0, -54.0)]):
        slab(b, piece, deck, 0.6, "#6a5040")
    flight(b, "z", -54.0, -62.0, 40.0, 46.0, 0.0, deck, "#6a5040", fill=0.0)
    b.box([x1 + 5.0, 3.0, (z0 + z1) / 2.0], [10.0, 6.0, z1 - z0 - 4.0], "#5a3a2a")
    b.box([(x0 + x1) / 2.0 - 6.0, 1.0, z1 + 10.0], [28.0, 1.2, 1.2], "#4a3a2a")
    b.cyl([x0 - 6.0, 2.0, z0 + 4.0], [4.0, 4.0, 4.0], "#6a2a2a", material="metal", collide=False,
          r=[0.0, 0.0, math.pi / 2.0])
    b.box([(x0 + x1) / 2.0 + 8.0, deck + 0.8, (z0 + z1) / 2.0], [6.0, 1.0, 6.0], "#5a3a2a")
    letters(b, x0 + 8.0, deck - 2.0, z1, "CORAZON", 1.2, "#4a3a2a", "#c8b878", facing="z+")


# ===================================================================== rigs
def _rigs(b: ArenaArea) -> None:
    rig(b, "station_fish", 0.0, 14.0, 0.0, 0.0, n=6, r=60.0)
    rig(b, "station_manta", -20.0, 30.0, 30.0, 0.0, r=50.0)
    rig(b, "station_whale", 0.0, 70.0, 0.0, 0.0, span=240.0)
    rig(b, "station_jellies", 30.0, 20.0, 40.0, 0.0, n=8, r=30.0)
    rig(b, "station_kelp", 0.0, 0.0, 0.0, 0.0,
        pts=[(x, 0.0, z) for x, z in ((-70.0, -40.0), (-64.0, -36.0), (-40.0, 50.0), (-46.0, 56.0), (60.0, 20.0),
                                      (66.0, 28.0), (-70.0, 30.0), (40.0, 60.0), (-20.0, -74.0), (20.0, -76.0))])
    rig(b, "station_bubbles", 0.0, 0.0, 0.0, 0.0,
        pts=[(x, 0.4, z) for x, z in ((-34.0, 40.0), (44.0, -30.0), (-60.0, -60.0), (66.0, 50.0))])
    rig(b, "station_shafts", 0.0, 120.0, 0.0, 0.0, n=7, r=70.0)
    rig(b, "station_minisub", 3.0, D1 - 2.4, 44.0, 0.0, moored_p=[0.0, D1 - 2.0, 44.0], loop_r=46.0)
    rig(b, "station_sonar", 12.8 - 1.0, D2 + 3.9, 0.0, -math.pi / 2.0)
    rig(b, "station_reactor", -45.0, D1 + 3.0, 5.0, 0.0)
    rig(b, "station_tanks", 0.0, D1, 0.0, 0.0, pts=[(-9.74, D1 + 2.0, z) for z in (-56.0, -50.0, -44.0)])
    rig(b, "station_divers", 0.0, 0.0, 0.0, 0.0,
        path=[(-30.0, 0.0, -30.0), (-30.0, 0.0, 30.0), (30.0, 0.0, 30.0), (30.0, 0.0, -30.0)])
    rig(b, "station_octopus", 20.0, -4.0, TRENCH + 6.0, 0.0)
    rig(b, "station_clam", ARCH[0], 0.0, ARCH[1] + 8.0, 0.0)
    rig(b, "station_crabs", -10.0, 0.0, 20.0, 0.0, path=[(-20.0, 0.0, 22.0), (20.0, 0.0, 22.0)])
    rig(b, "station_turtle", 0.0, 22.0, -40.0, 0.0, r=56.0)
    rig(b, "station_treasure", 43.0, 0.0, -64.0, 0.0)
    rig(b, "station_searchlights", 0.0, 0.0, 0.0, 0.0,
        pts=[(x, 12.4, z) for x, z in ((-24.0, -24.0), (24.0, -24.0), (-24.0, 24.0), (24.0, 24.0))])
    rig(b, "station_fish", -50.0, 10.0, 50.0, 0.0, n=3, r=20.0)
    rig(b, "station_fish", 50.0, 18.0, -40.0, 0.0, n=3, r=24.0)
    rig(b, "station_fish", 40.0, 6.0, 50.0, 0.0, n=2, r=14.0)
    rig(b, "station_jellies", -50.0, 26.0, -40.0, 0.0, n=6, r=24.0)
    rig(b, "station_manta", 40.0, 24.0, -30.0, 0.0, r=36.0)
    rig(b, "station_turtle", -30.0, 12.0, 40.0, 0.0, r=24.0)
    rig(b, "station_octopus", -50.0, -4.0, TRENCH + 6.0, 0.0)
    for x, z in ((-64.0, -10.0), (12.0, -70.0)):
        rig(b, "station_clam", x, 0.0, z, 0.0)
    for x, z in ((50.0, -20.0), (-40.0, -66.0)):
        rig(b, "station_crabs", x, 0.0, z, 0.0, path=[(x - 8.0, 0.0, z), (x + 8.0, 0.0, z)])
    rig(b, "station_divers", 0.0, 0.0, 0.0, 0.0,
        path=[(-40.0, 0.0, 40.0), (-40.0, 0.0, -40.0), (40.0, 0.0, -40.0), (40.0, 0.0, 40.0)])
    # the crew at work, the help
    rig(b, "wd_walker", 9.0, D1, 6.0, 0.0, look="steward", carry="tray", speed=4.0, pause=3.0,
        path=[(9.0, D1, 11.0), (-9.0, D1, 11.0), (-9.0, D1, -11.0)])
    # (each at what they are busy at: the instrument racks, the galley's
    # range, the lab bench, the reactor, a bunk)
    rig(b, "wd_npc", -10.4, D2, 0.0, -math.pi / 2.0, act="read", look="scientist", hold="clipboard", seed=1)
    rig(b, "wd_npc", 37.0, D1, -6.9, math.pi, act="stir", look="chef", top=3.2, pot=1, seed=2)
    rig(b, "wd_npc", -3.0, D1, -41.15, math.pi, act="chop", look="scientist", top=3.0, seed=3)
    rig(b, "wd_npc", -45.0, D1, -2.6, 0.0, act="read", look="engineer", hold="clipboard", seed=4)
    rig(b, "wd_npc", 55.0, D2 + 2.4, -8.6, 0.0, act="read", look="aquanaut", ground=1, seed=5)
    rig(b, "wd_fan", 0.0, C1, -12.0, 0.0, r=2.0, speed=3.0)
    rig(b, "wd_fan", 44.0, C1, 0.0, 0.0, r=2.0, speed=2.6, seed=1)
    rig(b, "wd_smoke", 36.0, D1 + 4.6, -9.6, 0.0, n=4, rise=5.0, spread=0.8, size=1.0, colour="#f0f0f0", a=0.3)
    rig(b, "wd_npc", 0.0, D2, MODS["S"][3] - 4.45, 0.0, act="read", look="engineer", hold="clipboard", seed=6)
    rig(b, "wd_npc", -50.0, D2, MODS["W"][3] - 4.1, 0.0, act="water", look="gardener", top=3.7, seed=7)
    rig(b, "wd_walker", 0.0, D1, -40.0, 0.0, look="scientist", speed=3.5, pause=4.0, seed=8,
        path=[(-6.0, D1, -36.0), (-6.0, D1, -54.0)])
    rig(b, "wd_clock", HUB[1] - T - 0.06, D2 + 6.4, 8.0, -math.pi / 2.0, r=1.2)


# ===================================================================== marks
def _meta(b: ArenaArea) -> None:
    spawns = [(-10.5, -4.0), (-10.5, 0.0), (-10.5, 4.0), (10.0, -4.0), (10.0, 0.0), (10.0, 4.0), (0.0, 12.4),
              (-4.0, 12.4), (4.0, 12.4), (0.0, -12.4), (-4.0, -12.4), (4.0, -12.4), (3.0, 9.0), (3.0, -9.0),
              (-3.0, 9.0), (-3.0, -9.0)]
    for x, z in spawns:
        b.team_spawn("start", x, D1, z, yaw=0.0)
    snap = dict(snap=True)
    room(b, "the mess", 11.0, D1, 0.0, [(-11.0, 11.0), (11.0, -11.0)], **snap)
    room(b, "the control room", -11.0, D2, 8.0, [(11.0, -6.0), (-9.0, -10.0)], **snap)
    room(b, "the observation dome", 9.0, D3, -9.0, [(-9.0, 9.0), (-10.0, -10.0)], **snap)
    for key, name_lo, name_hi in (("N", "the marine lab", "the biologist's office"),
                                  ("S", "the moon pool", "the sub control room"),
                                  ("E", "the crew's quarters", "the commander's cabin"),
                                  ("W", "engineering", "hydroponics")):
        x0, x1, z0, z1 = _inner(MODS[key])
        cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
        room(b, name_lo, cx, D1, cz, [(x0 + 3.0, z0 + 3.0), (x1 - 3.0, z1 - 3.0)], **snap)
        room(b, name_hi, cx, D2, cz, [(x0 + 3.0, z1 - 3.0)], **snap)
    for key, (x0, x1, z0, z1) in MODS.items():
        if key in ("N", "S"):
            za, zb = (z1, HUB[2]) if key == "N" else (HUB[3], z0)
            b.mark("roam", 0.0, D1, (za + zb) / 2.0)
        else:
            xa, xb = (HUB[1], x0) if key == "E" else (x1, HUB[0])
            b.mark("roam", (xa + xb) / 2.0, D1, 0.0)
    room(b, "the wet porch", 0.0, D1, MODS["N"][2] - 3.0, [], **snap)
    room(b, "the airlock", MODS["W"][0] - 3.0, D1, 0.0, [], **snap)
    room(b, "the seabed", -30.0, SEABED, -30.0, [(30.0, 40.0), (-40.0, 30.0), (60.0, -30.0)], **snap)
    room(b, "under the station", 20.0, SEABED, 20.0, [(-20.0, -20.0)], **snap)
    room(b, "the wreck of the Corazon", 60.0, SEABED, -58.0, [(38.0, -64.0)], **snap)
    b.mark("clue", 60.0, 9.0, -56.0)
    room(b, "the diving bell", BELL[0], SEABED, BELL[1], [], **snap)
    room(b, "the rock arch", ARCH[0], SEABED, ARCH[1], [], **snap)
    room(b, "the trench's lip", -20.0, SEABED, TRENCH - 8.0, [(50.0, TRENCH - 8.0)], **snap)
    # ---- every staircase, both ends
    za, zb = HUB_Z
    ma, mb = sum(HUB_A) / 2.0, sum(HUB_B) / 2.0
    stair(b, (ma, D1, za - 1.8), (ma, D2, zb + 1.6))
    stair(b, (mb, D2, zb + 1.8), (mb, D3, za - 1.6))
    for key, (axis, (a, c), foot, top) in MSTAIR.items():
        sgn = 1.0 if top > foot else -1.0
        m = (a + c) / 2.0
        if axis == "z":
            stair(b, (m, D1, foot - sgn * 1.8), (m, D2, top + sgn * 1.6))
        else:
            stair(b, (foot - sgn * 1.8, D1, m), (top + sgn * 1.6, D2, m))
    mx0, mx1, mz0, mz1 = MOON
    stair(b, (6.0, SEABED, mz0 - 1.8), (6.0, D1, mz1 + 1.6))
    nz0 = MODS["N"][2]
    stair(b, (0.0, SEABED, nz0 - 15.8), (0.0, D1, nz0 - 4.4))
    wx0 = MODS["W"][0]
    stair(b, (wx0 - 15.8, SEABED, 0.0), (wx0 - 4.4, D1, 0.0))
    stair(b, (43.0, SEABED, -52.4), (43.0, 9.0, -63.6))
    # ---- the spectators' shots
    b.camera(70.0, 50.0, 80.0, 0.0, 10.0, 0.0)
    b.camera(14.0, D1 + 6.0, 14.0, -10.0, D1 + 2.0, -10.0)
    b.camera(-60.0, 20.0, -70.0, 40.0, 4.0, -50.0)
    b.extra.update({
        "accent": "#6ad8ff", "twist": "quake", "twist_every": [36.0, 50.0], "twist_for": 13.0,
        "twist_warn": 6.0, "round_seconds": 190.0, "fall_y": -20.0, "fall_what": "the trench",
        "shelter": [[round(r[0] + b.ox, 2), round(r[1] + b.ox, 2), round(r[2] + b.oz, 2), round(r[3] + b.oz, 2),
                     D1 - 1.0, D3 + 14.0] for r in list(MODS.values()) + [HUB]] +
                   [[round(-TUBE + b.ox, 2), round(TUBE + b.ox, 2), round(-60.0 + b.oz, 2), round(60.0 + b.oz, 2),
                     D1 - 1.0, D1 + 8.0],
                    [round(-60.0 + b.ox, 2), round(60.0 + b.ox, 2), round(-TUBE + b.oz, 2), round(TUBE + b.oz, 2),
                     D1 - 1.0, D1 + 8.0]],
    })


def build(b: ArenaArea) -> None:
    b.void = True                 # past the trench's lip there is no bottom
    rng = random.Random(1964)
    ground(b, SAND, soil="#8a7a5a", material="", holes=[(-HALF[0] - b.margin, HALF[0] + b.margin, TRENCH,
                                                        HALF[1] + b.margin)])
    tiled(b, (-HALF[0], HALF[0], -HALF[1], TRENCH), SEABED, SAND, "station_sand", 24.0)
    perimeter(b, 40.0, "#3a4a4a", rng=rng, ragged=8.0, gaps=("z+",))
    walls = _walls()
    walls.build(b)
    _slabs(b)
    _legs(b)
    _stairs(b)
    _rails_outside(b)
    _rooms(b, walls)
    _furnish(b)
    _seabed(b, rng)
    _wreck(b)
    _rigs(b)
    _meta(b)
