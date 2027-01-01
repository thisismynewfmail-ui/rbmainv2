"""Jetway Terminal's jumbo: the whole aeroplane, outside and in.

Its nose is in the lounge's great window and its tail almost at the blast
fence.  The hold is at 7.2, the main deck at 16 (two jetways, both wings and
the tail's airstairs open on to it), and a spiral goes up to the Cloud Nine
Lounge and the flight deck at 27.2.  What is drawn round is only drawn; the
walls inside it are what is solid.  Its fans, wipers and lamps are a rig
(airport_jumbo), and so is the film (airport_cinema).
"""
from __future__ import annotations

import math
from typing import Sequence, Tuple

from ..kit import ArenaArea, carve, plate, rect, sign_decal, slab, wall_sign
from . import airport_things as ap
from . import furniture as fx
from .airport_kit import (BLACK2, DARK, GLASS, GOLD2, HOLD, HOLDC, HUMP_Z, JET_E, JET_W, JIN, JX, JZ0, JZ1, L1,
                          LAMP, LEAD, MAIN, MAINC, ORANGE, ORANGE_DARK, P, PALE, PINK, RED, STEEL, TURQ, UPPER,
                          UPPERC, VIOLET, WALNUT, WALNUT_DARK, WHITE, YELLOW, ZN, banister, bx, downlights,
                          glass_rail, grow2, lettering, poster, put, Rect, steps, unseen)
from .catalogue import B, R, place, stamp
from .grounds import flat
from .rooms import covering, openings, tiled, trim


# ================================================================ the jumbo
SILVER = "#c8ced8"
# the hull's outline from the belly up to the side (half of it), and from the side to the crown
LOWER = [(0.0, 5.8), (7.4, 5.8), (10.6, 7.2), (12.2, 10.0), (12.5, 13.2)]
CROWN = [(12.5, 26.2), (11.5, 29.2), (8.6, 31.4), (4.4, 32.5), (0.0, 32.8)]
HUMP = [(10.6, 36.0), (9.6, 37.8), (6.6, 39.2), (0.0, 39.8)]
DOOR_W, DOOR_E = (-43.4, -36.6), (-55.4, -48.6)       # the jetways' doors
DOOR_WING = (-86.4, -79.6)                             # out onto the wings, both sides
DOOR_TAIL = (-126.4, -119.6)                           # the airstairs' (east)
DOOR_CARGO = (-60.0, -50.0)                            # into the hold (west)
DOOR_SLIDE = (-70.6, -64.4)                            # upstairs (east): the escape slide
SPIRAL = rect(-3.0, 3.0, -62.0, -46.0)                 # the stairs up to the lounge
CREW_STAIR = rect(2.4, 8.4, -127.0, -112.0)            # the stairs down to the hold


def skin(b, pts: Sequence[Tuple[float, float]], z0: float, z1: float, colour: str, side: int = 0,
         thick: float = 0.5, material: str = "") -> None:
    """Plates along a hull between two points of its length, following the
    outline ``pts`` (drawn only: what is solid stands inside them)."""
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        for s in ((-1, 1) if not side else (side,)):
            ang = math.atan2(yb - ya, (xb - xa) * s)
            length = math.hypot(xb - xa, yb - ya)
            nx, ny = (yb - ya), -(xb - xa)              # outward, for the right-hand side
            n = math.hypot(nx, ny) or 1.0
            if ny * ((ya + yb) / 2.0 - 19.0) + nx * (xa + xb) / 2.0 < 0:
                nx, ny = -nx, -ny
            cx = (xa + xb) / 2.0 - nx / n * thick / 2.0
            cy = (ya + yb) / 2.0 - ny / n * thick / 2.0
            b.box([s * cx, cy, (z0 + z1) / 2.0], [length + 0.12, thick, abs(z1 - z0)], colour, r=[0.0, 0.0, ang],
                  collide=False, material=material)


def dome(b, y: float, z: float, w: float, h: float, deep: float, colour: str, toward: int, x: float = 0.0,
         material: str = "") -> None:
    """A round end on a hull: half a ball, its flat side at ``z``."""
    b.add("hemi", [x, y, z + toward * deep / 2.0], [w, deep, h], colour, r=[toward * math.pi / 2.0, 0.0, 0.0],
          collide=False, material=material)


def _hull(b: ArenaArea) -> None:
    """The outside of the jumbo, and everything about it that is solid."""
    # ---- the sides, with the cabin's windows and doors through them
    for s in (-1, 1):
        doors = [DOOR_WING] + ([DOOR_W] if s < 0 else [DOOR_E, DOOR_TAIL])
        holes = [(a, c, MAIN, MAIN + 8.7) for a, c in doors]
        panes = []
        z = JZ0 - 4.6
        while z > JZ1 + 4.0:
            if all(z + 1.7 < a - 0.8 or z - 1.7 > c + 0.8 for a, c in doors):
                panes.append((z - 1.4, z + 1.4, 19.2, 22.2))
            z -= 5.3
        if s < 0:
            holes.append((DOOR_CARGO[0], DOOR_CARGO[1], 0.0, 14.6))
        openings(b, "z", s * 11.9, 1.2, JZ1, JZ0, 13.2, 26.2, WHITE, holes + panes)
        for a, c, y0, y1 in panes:
            bx(b, s * 11.9 - 0.1, s * 11.9 + 0.1, y0, y1, a, c, GLASS, material="glass", alpha=0.3)
            for ya, yb in ((y0 - 0.25, y0 + 0.02), (y1 - 0.02, y1 + 0.25)):
                bx(b, *sorted((s * 12.44, s * 12.62)), ya, yb, a - 0.25, c + 0.25, SILVER, collide=False)
        # the cheatlines, broken at the doors
        spans, at = [], JZ1
        for a, c in sorted(doors):
            spans.append((at, a - 0.5))
            at = c + 0.5
        spans.append((at, JZ0))
        for a, c in spans:
            bx(b, *sorted((s * 12.44, s * 12.6)), 17.5, 18.6, a, c, ORANGE, collide=False)
            bx(b, *sorted((s * 12.44, s * 12.57)), 16.7, 17.2, a, c, TURQ, collide=False)
            bx(b, *sorted((s * 12.44, s * 12.57)), 22.9, 23.3, a, c, ORANGE, collide=False)
        for a, c in doors:
            trim(b, "z", s * 11.9, 1.2, a, c, MAIN, MAIN + 8.7, ORANGE, width=0.5, proud=0.25)
        # below: the plates (cut for the cargo door), above: the crown
        for z0, z1 in ((JZ1, DOOR_CARGO[0] - 0.6), (DOOR_CARGO[1] + 0.6, JZ0)) if s < 0 else ((JZ1, JZ0),):
            skin(b, LOWER[1:], z0, z1, SILVER, side=s, material="metal")
        skin(b, CROWN, JZ1, JZ0, WHITE, side=s)
        # upstairs
        up_holes = [(z - 1.6, z + 1.6, 30.0, 33.2) for z in (-25.5, -30.0, -38.0, -43.4, -48.8, -54.2, -59.6)]
        slide = [(DOOR_SLIDE[0], DOOR_SLIDE[1], UPPER, UPPER + 8.0)] if s > 0 else []
        openings(b, "z", s * 10.0, 1.2, HUMP_Z[0], HUMP_Z[1], 26.2, 36.2, WHITE, up_holes + slide)
        for a, c, y0, y1 in up_holes:
            bx(b, s * 10.0 - 0.1, s * 10.0 + 0.1, y0, y1, a, c, GLASS, material="glass", alpha=0.3)
        for a, c in ((HUMP_Z[0], DOOR_SLIDE[0] - 0.5), (DOOR_SLIDE[1] + 0.5, HUMP_Z[1])) if s > 0 else (HUMP_Z,):
            bx(b, *sorted((s * 10.54, s * 10.7)), 28.4, 29.3, a, c, ORANGE, collide=False)
        for a, c, y0, y1 in slide:
            trim(b, "z", s * 10.0, 1.2, a, c, y0, y1, RED, width=0.4, proud=0.2)
        skin(b, HUMP, HUMP_Z[0], HUMP_Z[1], WHITE, side=s)
    # the belly: flat, and solid (a head goes under it with a hand to spare)
    bx(b, -7.4, 7.4, 5.8, 6.4, JZ1, JZ0, SILVER, material="metal")
    # ---- floors and ceilings
    bx(b, -8.6, 8.6, 6.4, HOLD, JZ1 + 1.0, JZ0 - 1.0, "#8a90a0", material="metal")
    plate(b, carve(rect(-JIN, JIN, JZ1, JZ0), [CREW_STAIR]), MAIN, MAIN - HOLDC, "#b8bcc8")
    plate(b, carve(rect(-JIN, JIN, HUMP_Z[0], JZ0), [SPIRAL]), UPPER, UPPER - MAINC, PALE)
    slab(b, rect(-9.4, 9.4, JZ0, HUMP_Z[1]), UPPER, UPPER - MAINC, PALE)
    slab(b, rect(-JIN, JIN, JZ1, HUMP_Z[0]), MAINC + 0.6, 0.6, PALE)
    slab(b, rect(-9.4, 9.4, HUMP_Z[0], HUMP_Z[1]), UPPERC + 0.6, 0.6, WHITE)
    # the hold's own walls
    openings(b, "z", -8.9, 0.6, JZ1 + 1.0, JZ0 - 1.0, HOLD, HOLDC, "#a8aebc",
             [(DOOR_CARGO[0], DOOR_CARGO[1], 0.0, 14.6)])
    bx(b, 8.6, 9.2, HOLD, HOLDC, JZ1 + 1.0, JZ0 - 1.0, "#a8aebc")
    for z in (JZ1 + 1.3, JZ0 - 1.3):
        bx(b, -8.6, 8.6, HOLD, HOLDC, z - 0.3, z + 0.3, "#a8aebc")
    # the cargo door's sill, cheeks and lintel; the door itself, swung up over it
    a, c = DOOR_CARGO
    bx(b, -12.5, -8.6, 6.4, HOLD, a, c, "#6a7080", material="metal")
    for z0, z1 in ((a - 0.6, a), (c, c + 0.6)):
        bx(b, -12.4, -9.2, 6.4, 13.2, z0, z1, ORANGE)
    b.box([-15.6, 16.6, (a + c) / 2.0], [7.6, 0.4, c - a - 0.4], SILVER, r=[0.0, 0.0, -0.42], collide=False,
          material="metal")
    for z in (a + 0.8, c - 0.8):
        b.box([-14.6, 14.4, z], [5.4, 0.3, 0.3], STEEL, r=[0.0, 0.0, -0.95], collide=False, material="metal")
    # ---- the ends: walls inside, round outside
    bx(b, -JIN, JIN, MAIN, MAINC, JZ0, JZ0 + 0.9, PALE)
    bx(b, -JIN, JIN, MAIN, MAINC, JZ1 - 0.9, JZ1, PALE)
    dome(b, 19.3, JZ0, 25.0, 27.0, 12.6, WHITE, 1)
    dome(b, 19.3, JZ1, 25.0, 27.0, 22.0, WHITE, -1)
    dome(b, 31.6, HUMP_Z[1], 21.2, 16.4, 7.6, WHITE, 1)
    dome(b, 33.2, HUMP_Z[0], 21.2, 13.2, 24.0, WHITE, -1)
    # the flight deck's own front and back walls, its windscreen
    eyes = [(-8.4, -3.2, 30.4, 34.8), (-2.6, 2.6, 30.4, 34.8), (3.2, 8.4, 30.4, 34.8)]
    openings(b, "x", HUMP_Z[1] - 0.4, 0.8, -9.4, 9.4, UPPER, UPPERC, "#6a7080", eyes)
    bx(b, -9.4, 9.4, UPPER, UPPERC, HUMP_Z[0], HUMP_Z[0] + 0.8, PALE)
    openings(b, "x", -34.2, 0.6, -9.4, 9.4, UPPER, UPPERC, PALE, [(-3.4, 3.4, UPPER, UPPER + 8.0)])
    trim(b, "x", -34.2, 0.6, -3.4, 3.4, UPPER, UPPER + 8.0, ORANGE, width=0.4)
    # the eyes themselves on the round of the forehead
    for deg in (-62.0, -37.0, -12.5, 12.5, 37.0, 62.0):
        az, el = math.radians(deg), math.radians(17.0)
        rx, ry, rz = 10.6, 8.2, 7.6
        px, py, pz = rx * math.cos(el) * math.sin(az), ry * math.sin(el), rz * math.cos(el) * math.cos(az)
        nx, ny, nz = px / rx ** 2, py / ry ** 2, pz / rz ** 2
        n = math.sqrt(nx * nx + ny * ny + nz * nz)
        b.box([px, 31.6 + py, HUMP_Z[1] + pz], [3.5, 2.9, 0.5], "#20283c",
              r=[-math.asin(ny / n), math.atan2(nx, nz), 0.0], collide=False, material="glass", alpha=0.7)
    # a smile: the orange line carried round its face, the radome, a mouth
    def face(deg: float, up: float, w: float, h: float, colour: str) -> None:
        az, el = math.radians(deg), math.radians(up)
        rx, ry, rz = 12.5, 13.5, 12.6
        px, py, pz = rx * math.cos(el) * math.sin(az), ry * math.sin(el), rz * math.cos(el) * math.cos(az)
        nx, ny, nz = px / rx ** 2, py / ry ** 2, pz / rz ** 2
        n = math.sqrt(nx * nx + ny * ny + nz * nz)
        b.box([px, 19.3 + py, JZ0 + pz], [w, h, 0.34], colour, r=[-math.asin(ny / n), math.atan2(nx, nz), 0.0], collide=False)
    for k in range(11):
        face(-82.5 + 16.5 * k, -5.0, 3.9, 1.1, ORANGE)
        face(-82.5 + 16.5 * k, -10.0, 3.9, 0.5, TURQ)
    for k in range(9):
        face(-34.0 + 8.5 * k, -25.0 + 0.011 * (-34.0 + 8.5 * k) ** 2, 2.0, 0.55, BLACK2)
    b.sphere([0.0, 19.9, JZ0 + 11.9], [4.6, 4.6, 2.6], ORANGE, collide=False)
    # the name, both sides
    for s in (-1, 1):
        lettering(b, s * 12.5, 24.6, -105.6, ("MAR", "MAL", "ADE"), 1.9, WHITE, ORANGE_DARK, "x+" if s > 0 else "x-", wide=10.2)


def _tailplane(b: ArenaArea) -> None:
    """The fin, stepped like everything here but with its edges smoothed, and
    the little wings under it."""
    n = 8
    for i in range(n):
        t = (i + 0.5) / n
        y0, y1 = 31.0 + 3.9 * i, 31.0 + 3.9 * (i + 1)
        front, back = -124.0 - 20.0 * t, -150.0 - 9.0 * t
        bx(b, -0.9 + 0.3 * t, 0.9 - 0.3 * t, y0, y1, back, front, ORANGE if i > 1 else WHITE, collide=False)
    for (za, zb), w in (((-124.0, -144.0), 2.2), ((-150.0, -159.0), 1.6)):
        length = math.hypot(31.2, zb - za)
        b.box([0.0, 46.6, (za + zb) / 2.0], [1.9, length, w], ORANGE, r=[math.atan2(zb - za, 31.2), 0.0, 0.0],
              collide=False)
    for s in (-1, 1):
        flat(b, s * 0.86, 49.0, -144.6, 12.0, 12.0, ORANGE, "airport_tail", "x+" if s > 0 else "x-", 0.12, collide=False)
        for i in range(5):
            t = (i + 0.5) / 5.0
            xa, xb = sorted((s * (7.0 + 5.4 * i), s * (7.0 + 5.4 * (i + 1))))
            bx(b, xa, xb, 24.0 + 0.5 * i, 25.4 + 0.5 * i, -152.0 - 4.0 * t, -138.0 - 9.0 * t, SILVER, collide=False,
               material="metal")


def _wing(b: ArenaArea, s: int) -> None:
    """A wing you can walk out along: strips that step back and up, its two
    edges drawn straight over the steps, two engines slung under it."""
    n = 12
    for i in range(n):
        t = (i + 0.5) / n
        xa, xb = sorted((s * (JX + 4.5 * i), s * (JX + 4.5 * (i + 1))))
        front, back = -66.0 - 39.0 * t, -102.0 - 17.0 * t
        top = 15.4 + 3.6 * t
        bx(b, xa, xb, top - (3.0 - 1.8 * t), top, back, front, "#dfe3ec" if i % 2 else "#d4d9e4", material="metal")
        if i in (1, 4, 7, 10):
            zm = (front + back) / 2.0
            bx(b, xa + 0.4, xb - 0.4, top, top + 0.05, zm - 2.2, zm + 2.2, YELLOW, decal="hazard", collide=False)
    for (z0, z1), wide in (((-66.0, -105.0), 3.4), ((-102.0, -119.0), 1.8)):
        yaw = math.atan2(-(z1 - z0), 54.0)
        half = math.hypot(54.0, z1 - z0) / 2.0
        for k, thick in ((0, 2.9), (1, 2.0)):
            f = 0.25 + 0.5 * k
            b.box([s * (JX + 54.0 * f), 15.4 + 3.6 * f - thick / 2.0 + 0.12, z0 + (z1 - z0) * f],
                  [half + 0.4, thick, wide], SILVER, r=[0.0, s * yaw, s * 0.0666], collide=False, material="metal")
    # the winglet
    b.box([s * 67.0, 21.4, -113.0], [0.7, 6.4, 7.6], ORANGE, r=[-0.42, 0.0, -s * 0.16], collide=False)
    for x, z, y, wing in ((30.0, -75.0, 9.6, 14.6), (49.0, -87.0, 11.4, 16.4)):
        b.cyl([s * x, y, z], [7.6, 13.0, 7.6], WHITE, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        b.cyl([s * x, y, z + 6.0], [7.8, 1.6, 7.8], ORANGE, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        b.cyl([s * x, y, z + 6.56], [6.6, 0.6, 6.6], "#20242e", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        b.cyl([s * x, y, z - 7.6], [5.0, 2.6, 5.0], STEEL, r=[math.pi / 2.0, 0.0, 0.0], collide=False, material="metal")
        b.cone([s * x, y, z - 10.0], [3.2, 3.6, 3.2], DARK, r=[-math.pi / 2.0, 0.0, 0.0], collide=False)
        unseen(b, rect(s * x - 3.2, s * x + 3.2, z - 9.0, z + 6.6), y - 3.2, y + 3.2)
        bx(b, s * x - 0.6, s * x + 0.6, y + 3.2, wing + 0.6, z - 7.0, z + 2.0, WHITE)


def _gear(b: ArenaArea) -> None:
    """What it stands on."""
    def wheel(x: float, z: float, d: float, w: float) -> None:
        b.cyl([x, d / 2.0, z], [d, w, d], "#1c1e24", r=[0.0, 0.0, math.pi / 2.0], collide=False)
        b.cyl([x, d / 2.0, z], [d * 0.5, w + 0.12, d * 0.5], SILVER, r=[0.0, 0.0, math.pi / 2.0], collide=False)

    bx(b, -0.6, 0.6, 1.2, 5.8, -33.6, -32.4, SILVER, material="metal")
    for x in (-1.3, 1.3):
        wheel(x, -33.0, 3.0, 1.1)
    unseen(b, rect(-1.9, 1.9, -34.4, -31.6), 0.0, 2.8)
    for s in (-1, 1):
        for z in (-88.0, -94.0):
            bx(b, s * 5.2 - 0.7, s * 5.2 + 0.7, 1.4, 5.8, z - 0.7, z + 0.7, SILVER, material="metal")
            bx(b, s * 5.2 - 0.4, s * 5.2 + 0.4, 1.3, 1.9, z - 2.2, z + 2.2, SILVER, material="metal")
            for dz in (-1.8, 1.8):
                for dx in (-1.2, 1.2):
                    wheel(s * 5.2 + dx, z + dz, 3.2, 1.2)
            unseen(b, rect(s * 5.2 - 1.8, s * 5.2 + 1.8, z - 3.2, z + 3.2), 0.0, 3.0)


def _ways_aboard(b: ArenaArea) -> None:
    """The spiral up to the lounge, the crew's stairs to the hold, the
    airstairs, the belt loader, the escape slide."""
    x0, x1, z0, z1 = SPIRAL
    steps(b, "z", z1, z0, x0 + 0.2, x1 - 0.2, MAIN, UPPER, "#f0803a", fill=MAIN, nose=YELLOW)
    for x in (x0 + 0.05, x1 - 0.05):
        banister(b, "z", z1 - 0.8, z0 + 0.4, x, MAIN + 0.6, UPPER, YELLOW, t=0.2)
    for x in (x0 - 0.2, x1 + 0.2):
        glass_rail(b, "z", x, z0, z1 + 0.3, UPPER, cap=YELLOW, h=2.8)
    glass_rail(b, "x", z1 + 0.15, x0, x1, UPPER, cap=YELLOW, h=2.8)
    x0, x1, z0, z1 = CREW_STAIR
    steps(b, "z", z1, z0, x0 + 0.1, x1 - 0.1, HOLD, MAIN, STEEL, fill=HOLD, nose=YELLOW)
    for x in (x0 - 0.2, x1 + 0.2):
        glass_rail(b, "z", x, z0 + 1.0, z1 + 0.3, MAIN, cap=STEEL, h=2.8)
    glass_rail(b, "x", z1 + 0.15, x0, x1, MAIN, cap=STEEL, h=2.8)
    # the airstairs: on the back of a little truck
    a, c = DOOR_TAIL
    steps(b, "x", 37.0, JX + 0.1, a + 0.2, c - 0.2, 0.0, MAIN, "#e8ecf2", fill=0.0, solid_below=5.0, nose=YELLOW,
          sides=ORANGE)
    for z in (a + 0.3, c - 0.3):
        banister(b, "x", 35.4, JX + 0.6, z, 0.6, MAIN, ORANGE, t=0.2)
    for x in (18.0, 27.0):
        for z in (a + 0.6, c - 0.6):
            b.cyl([x, 1.1, z], [2.2, 0.9, 2.2], "#1c1e24", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    bx(b, 14.0, 16.6, 1.0, 13.4, a + 1.0, c - 1.0, YELLOW, material="metal")
    # the belt loader up to the hold
    za, zb = -58.4, -51.6
    steps(b, "x", -36.0, -JX, za, zb, 0.0, HOLD, "#33343e", rise=0.6, fill=0.0, solid_below=2.6, thick=1.0)
    for z in (za - 0.2, zb + 0.2):
        length = math.hypot(23.5, HOLD)
        b.box([-24.2, HOLD / 2.0 + 0.1, z], [length, 1.1, 0.4], YELLOW, r=[0.0, 0.0, math.atan2(HOLD, 23.5)],
              collide=False)
        b.box([-24.2, HOLD / 2.0 + 2.6, z], [length, 0.3, 0.3], DARK, r=[0.0, 0.0, math.atan2(HOLD, 23.5)],
              collide=False)
    for x in (-31.0, -20.0):
        for z in (za - 0.3, zb + 0.3):
            b.cyl([x, 1.0, z], [2.0, 0.7, 2.0], "#1c1e24", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    # the escape slide out of the lounge: a ridge at a time
    a, c = DOOR_SLIDE
    steps(b, "x", 44.0, 10.6, a + 0.1, c - 0.1, 0.0, UPPER, "#ffd84a", thick=1.7, solid_below=1.4, fill=0.0)
    length = math.hypot(33.4, UPPER) + 1.0
    ang = math.atan2(33.4, UPPER)
    for z in (a - 0.5, c + 0.5):
        b.cyl([27.3, UPPER / 2.0 - 0.1, z], [2.0, length, 2.0], "#f8f4e8", r=[0.0, 0.0, ang], collide=False)
    b.box([45.2, 0.9, (a + c) / 2.0], [2.4, 1.8, c - a + 1.4], "#f8f4e8")


def _jetway(b: ArenaArea, r: Rect, s: int, door: Tuple[float, float], number: int) -> None:
    """A jetway: up from its gate in easy steps, round the corner to the
    jumbo's door; ribs, a ribbon of window, posters along the blind side."""
    x0, x1, z0, z1 = r
    wide = z0 + 8.8                                 # the elbow runs from z0 to here
    floor = "#5a5468"
    # the floors
    for i in range(4):
        za, zb = ZN - 6.0 * (i + 1), ZN - 6.0 * i
        bx(b, x0 + 0.05, x1 - 0.05, 12.8, L1 + 0.5 * i, za, zb, floor)
        tiled(b, rect(x0 + 0.6, x1 - 0.6, za, zb), L1 + 0.5 * i, "#e88a4a", "airport_carpet", 8.0)
    far = s * JX
    bx(b, x0 + 0.05, x1 - 0.05, 12.8, MAIN, z0 + 0.05, ZN - 24.0, floor)
    xa, xb = sorted((x1 - 0.05 if s < 0 else x0 + 0.05, far))
    bx(b, xa, xb, 12.8, MAIN, z0 + 0.05, wide - 0.05, floor)
    tiled(b, rect(x0 + 0.6, x1 - 0.6, z0 + 0.6, ZN - 24.0), MAIN, "#e88a4a", "airport_carpet", 11.0)
    tiled(b, rect(xa, xb, z0 + 0.6, wide - 0.6), MAIN, "#e88a4a", "airport_carpet", 11.0)
    # the walls: a ribbon of glass at eye height
    top = 25.4
    outer, inner = (x0 + 0.3, x1 - 0.3) if s < 0 else (x1 - 0.3, x0 + 0.3)

    def side(axis: str, at: float, lo: float, hi: float, glazed: bool) -> None:
        holes = []
        n = max(1, int((hi - lo) // 5.4))
        if glazed:
            for i in range(n):
                a = lo + (hi - lo) * i / n
                holes.append((a + 0.6, a + (hi - lo) / n - 0.6, 18.8, 22.8))
        openings(b, axis, at, P, lo, hi, 12.6, top, WHITE, holes)
        for a, c, y0, y1 in holes:
            if axis == "z":
                bx(b, at - 0.08, at + 0.08, y0, y1, a, c, GLASS, material="glass", alpha=0.3)
            else:
                bx(b, a, c, y0, y1, at - 0.08, at + 0.08, GLASS, material="glass", alpha=0.3)

    side("z", outer, z0, ZN - 0.7, True)
    side("z", inner, wide, ZN - 0.7, False)
    e0, e1 = sorted((x1 - 0.6 if s < 0 else x0 + 0.6, far))
    b0, b1 = sorted((x0 + 0.6 if s < 0 else x1 - 0.6, far))
    side("x", z0 + 0.3, b0, b1, True)
    side("x", wide - 0.3, e0, e1, True)
    # the roof, ribs round it all, the hood against the hull
    bx(b, x0, x1, top, top + 0.8, z0, ZN - 0.7, WHITE)
    bx(b, *sorted((x1 if s < 0 else x0, far)), top, top + 0.8, z0, wide, WHITE)
    for z in [ZN - 4.0 - 7.0 * i for i in range(int((ZN - 4.0 - wide) // 7.0) + 1)]:
        for x in (x0 - 0.15, x1 + 0.15):
            bx(b, x - 0.15, x + 0.15, 12.4, top + 1.1, z - 0.4, z + 0.4, ORANGE, collide=False)
        bx(b, x0 - 0.3, x1 + 0.3, top + 0.8, top + 1.1, z - 0.4, z + 0.4, ORANGE, collide=False)
    ha, hb = sorted((far, far + s * 1.8))
    for za, zb, ya, yb in ((z0 - 0.5, z0, 12.4, 26.0), (wide, wide + 0.5, 12.4, 26.0)):
        bx(b, ha, hb, ya, yb, za, zb, DARK)
    bx(b, ha, hb, top + 0.8, top + 1.3, z0 - 0.5, wide + 0.5, DARK)
    # posters down the blind side, and what somebody put down for a moment
    out = "x-" if s < 0 else "x+"
    at = inner - 0.3 if s < 0 else inner + 0.3
    for z, d in ((ZN - 13.0, "airport_post_moon" if s < 0 else "airport_post_paris"), (ZN - 22.0, "airport_post_reef" if s < 0 else "airport_post_here")):
        poster(b, at, 20.6, z, out, d, 4.0, 5.4, ORANGE if s < 0 else TURQ)
    place(b, "airport_cabin" if s < 0 else "airport_case", x0 + 1.6 if s < 0 else x1 - 1.9, z0 + 1.7, MAIN, 0)
    # its leg: a column on a bogie under the corner
    cx, cz = (x0 + x1) / 2.0, (z0 + wide) / 2.0
    b.cyl([cx, 7.4, cz], [3.0, 10.8, 3.0], STEEL, material="metal")
    bx(b, cx - 3.4, cx + 3.4, 1.4, 2.6, cz - 1.4, cz + 1.4, YELLOW)
    for dx in (-2.6, 2.6):
        b.cyl([cx + dx, 1.4, cz], [2.8, 1.6, 2.8], "#1c1e24", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    unseen(b, rect(cx - 3.8, cx + 3.8, cz - 1.4, cz + 1.4), 0.0, 1.4)
    b.cyl([cx, 6.4, (ZN + wide) / 2.0 + 4.0], [2.2, 12.8, 2.2], STEEL, material="metal")
    wall_sign(b, cx, 26.9, ZN - 1.3, 5.6, 2.2, sign_decal("GATE %d" % number, YELLOW, DARK, 2.55), "z-", YELLOW)


def jumbo(b: ArenaArea) -> None:
    _hull(b)
    _tailplane(b)
    _wing(b, -1)
    _wing(b, 1)
    _gear(b)
    _ways_aboard(b)
    _jetway(b, JET_W, -1, DOOR_W, 14)
    _jetway(b, JET_E, 1, DOOR_E, 15)


# ================================================================ aboard
def cabin(b: ArenaArea) -> None:
    """The main deck: first class in the nose, a galley round the spiral,
    two cabins of rows, the cinema screen between them, the tail."""
    y = MAIN
    for r, colour in ((rect(-JIN, JIN, -44.0, JZ0), "#3ab0c0"), (rect(-JIN, JIN, -64.0, -44.0), "#f0803a"), (rect(-JIN, JIN, -98.0, -64.0), "#e8a040"),
                      (rect(-JIN, JIN, JZ1, -98.0), "#c85a8a")):
        for piece in carve(r, [grow2(SPIRAL, 0.05), grow2(CREW_STAIR, 0.05)]):
            tiled(b, piece, y, colour, "airport_carpet", 11.4)
    # panels up the sides, bins over the rows, light along them
    for s in (-1, 1):
        doors = [DOOR_WING] + ([DOOR_W] if s < 0 else [DOOR_E, DOOR_TAIL])
        spans, at = [], JZ1 + 0.1
        for a, c in sorted(doors):
            spans.append((at, a - 0.6))
            at = c + 0.6
        spans.append((at, JZ0 - 0.1))
        for a, c in spans:
            bx(b, *sorted((s * JIN, s * (JIN - 0.12))), y, y + 2.9, a, c, WHITE)
            bx(b, *sorted((s * JIN, s * 8.6)), y + 8.0, y + 9.95, a, c, WHITE)
            bx(b, *sorted((s * 8.6, s * 8.45)), y + 8.5, y + 9.0, a, c, ORANGE, collide=False)
            bx(b, *sorted((s * 8.6, s * 8.2)), y + 9.6, y + 9.95, a, c, LAMP, material="neon", collide=False)
    downlights(b, rect(-2.4, 2.4, -44.0, JZ0), MAINC, 7.0)
    # the nose: six armchairs, a table of a cloud, a coat stand
    for x, z, q, c in ((-7.0, -28.6, 1, ORANGE), (7.0, -28.6, 3, ORANGE), (-3.6, -27.0, 0, TURQ), (3.6, -27.0, 0, TURQ), (7.6, -36.0, 3, YELLOW), (7.6, -41.0, 3, YELLOW)):
        stamp(b, ap.swivel(c), x, z, y, q)
    stamp(b, ap.round_table(WHITE, 3.2, 2.2), 0.0, -31.0, y)
    flat(b, 0.0, y + 5.4, JZ0, 14.0, 5.6, "#ffffff", "airport_map", "z-", 0.14, collide=False)
    # the galley: either side of the foot of the stairs
    stamp(b, ap.galley(7.0), -7.4, -58.4, y, 1)
    stamp(b, ap.galley(5.4), 7.6, -60.6, y, 3)
    for z in (-63.8, -98.2):
        for x0, x1 in ((-JIN, -8.2), (-3.0, 3.0), (8.2, JIN)):
            bx(b, x0, x1, y, MAINC, z - 0.25, z + 0.25, PALE)
        for s in (-1, 1):
            bx(b, *sorted((s * 3.0, s * 8.2)), y + 8.4, MAINC, z - 0.25, z + 0.25, ORANGE)
    # rows: one, two, one, an aisle each side
    for i, z in enumerate((-68.6, -73.0, -77.4, -90.0, -94.4)):
        c = (ORANGE, TURQ)[i % 2]
        for x, n in ((-9.4, 1), (0.0, 2), (9.4, 1)):
            stamp(b, ap.plane_seats(n, c, 2.7), x, z, y, 0)
    for i, z in enumerate((-102.6, -107.0, -111.2, -118.4)):
        c = (PINK, VIOLET)[i % 2]
        stamp(b, ap.plane_seats(1, c, 2.7), -9.4, z, y, 0)
        if z > -110.0:
            stamp(b, ap.plane_seats(2, c, 2.7), 0.0, z, y, 0)
            stamp(b, ap.plane_seats(1, c, 2.7), 9.4, z, y, 0)
        else:
            stamp(b, ap.plane_seats(2, c, 2.7), -1.6, z, y, 0)
    # the screen (what is on is a rig, airport_cinema), the washrooms by the tail
    bx(b, -2.7, 2.7, y + 2.6, y + 7.0, -64.1, -63.55, BLACK2, collide=False)
    bx(b, -JIN, -6.0, y, MAINC, -126.6, -126.0, PALE)
    flat(b, -8.65, y + 4.2, -126.0, 3.4, 7.6, TURQ, "", "z+", 0.16, collide=False)
    flat(b, -8.65, y + 6.4, -125.84, 2.2, 0.8, RED, sign_decal("ENGAGED", RED, "#ffffff", 2.7), "z+", 0.06, collide=False)
    put(b, y, [("hats", -9.6, -34.4), ("champagne_bucket", 3.0, -34.0), ("vanity", -9.8, -31.6, 1), ("meal_cart", 7.4, -46.0, 0), ("meal_cart", 6.6, -65.6, 0), ("life_vests", -9.6, -88.0, 1), ("neck_pillow", -9.4, -73.0, 0, 1.76), ("case", -9.6, -96.4, 1), ("cabin", 9.6, -99.4, 3), ("duffel", 9.4, -106.9, 0, 1.76), ("pilot_bear", -9.4, -94.4, 0, 1.76),
               ("tray", 0.0, -84.4, 0), ("cat_carrier", 9.4, -77.4, 0, 1.76), ("fire_extinguisher", 10.2, -45.4, 3), ("cello", -9.4, -131.8, 0),
               ("mail_sack", 0.0, -130.6), ("meal_cart", 3.8, -131.2, 1), ("wheelie_bin", 0.4, -99.6, 0), ("teapot", -8.0, -59.6, 1, 3.6), ])


def upper_deck(b: ArenaArea) -> None:
    """Upstairs: the flight deck, and the Cloud Nine Lounge with its piano."""
    y = UPPER
    for piece in carve(rect(-9.4, 9.4, HUMP_Z[0] + 0.8, -34.5), [grow2(SPIRAL, 0.05)]):
        tiled(b, piece, y, "#8a4ab8", "airport_carpet", 10.0)
    covering(b, rect(-9.4, 9.4, -33.9, HUMP_Z[1] - 0.8), y, "#4a5060")
    for s in (-1, 1):
        for a, c in ((HUMP_Z[0] + 0.8, DOOR_SLIDE[0] - 0.4), (DOOR_SLIDE[1] + 0.4, -34.5)) if s > 0 else ((HUMP_Z[0] + 0.8, -34.5),):
            bx(b, *sorted((s * 9.4, s * 9.28)), y, y + 2.6, a, c, WALNUT)
            bx(b, *sorted((s * 9.4, s * 8.8)), UPPERC - 0.5, UPPERC, a, c, "#ffb8f0", material="neon", collide=False)
    # the bar at the back, the piano by the flight deck, sofas under the windows
    stamp(b, [B(0.0, 0.0, 0.0, 9.0, 3.4, 2.0, WALNUT_DARK), B(0.0, 3.4, 0.0, 9.4, 0.3, 2.4, GOLD2, m="metal"), B(0.0, 0.7, 1.02, 8.4, 2.0, 0.06, PINK, dec="airport_wings")], -2.0, -68.4, y, 0)
    bx(b, -7.0, 3.0, y + 3.6, y + 7.6, HUMP_Z[0] + 0.8, HUMP_Z[0] + 1.5, WALNUT)
    for i in range(5):
        b.cyl([-5.8 + i * 1.8, y + 4.6, HUMP_Z[0] + 1.9], [0.6, 1.8, 0.6], (ORANGE, TURQ, "#3a8a4a", RED, YELLOW)[i], collide=False)
    bx(b, -7.0, 3.0, y + 3.4, y + 3.7, HUMP_Z[0] + 1.5, HUMP_Z[0] + 2.4, WALNUT)
    stamp(b, [B(0.0, 0.0, 0.0, 5.0, 2.4, 1.0, "#f4f0ea"), B(0.0, 2.4, -0.2, 5.2, 2.0, 1.0, "#f4f0ea"), B(0.0, 2.4, 0.8, 4.8, 0.2, 1.0, BLACK2), B(0.0, 2.56, 0.86, 4.4, 0.12, 0.7, "#ffffff")],
          -5.8, -37.0, y, 0)
    stamp(b, fx.sofa(ORANGE, 8.0, 3.0), -7.8, -46.0, y, 1)
    stamp(b, fx.sofa(PINK, 8.0, 3.0), 7.8, -42.4, y, 3)
    stamp(b, fx.sofa(TURQ, 8.0, 3.0), -7.8, -57.0, y, 1)
    # the flight deck: consoles, two seats, a wall of dials
    stamp(b, [B(0.0, 0.0, 0.0, 17.6, 2.8, 1.8, "#4a5060"), B(0.0, 2.8, -0.5, 17.6, 0.9, 0.8, "#4a5060"), B(0.0, 0.0, -3.0, 2.0, 2.4, 4.0, "#4a5060")], 0.0, -21.9, y)
    for x in (-5.6, 0.0, 5.6):
        flat(b, x, y + 3.24, -22.8, 5.0, 0.8, BLACK2, "airport_dials", "z-", 0.1, collide=False)
        slab(b, rect(x - 2.4, x + 2.4, -22.1, -21.3), y + 2.86, 0.06, BLACK2, collide=False)
    for x in (-4.4, 4.4):
        stamp(b, [B(0.0, 0.0, 0.0, 1.6, 1.0, 1.6, BLACK2), R(0.0, 1.0, 0.0, 2.6, 0.6, 2.4, "#8a5a3a"), R(0.0, 1.4, -1.1, 2.5, 3.2, 0.5, "#8a5a3a")], x, -26.0, y)
        stamp(b, [B(0.0, 1.8, 0.0, 0.3, 1.6, 0.3, BLACK2), B(0.0, 3.2, 0.0, 1.7, 0.3, 0.3, BLACK2)], x, -23.6, y)
    flat(b, -9.4, y + 5.4, -31.0, 4.0, 4.0, "#3a4050", "airport_dials", "x+", 0.14, collide=False)
    b.box([0.0, UPPERC - 0.2, -27.0], [5.0, 0.44, 3.0], "#3a4050")
    b.box([0.0, UPPERC - 0.46, -27.0], [4.0, 0.1, 2.0], "#ff9a5a", material="neon", collide=False)
    downlights(b, rect(-6.0, 6.0, -46.0, -34.5), UPPERC, 6.0, "#ffd0f0")
    put(b, y, [("cocktail_shaker", 0.4, -68.4, 0, 3.7), ("bar_stool", -4.6, -66.0), ("bar_stool", -1.6, -66.0), ("hats", 8.0, -36.4), ("hats", -7.8, -32.4),
               ("palm", 7.6, -48.6), ("model_plane", 7.6, -31.6, 2), ("trunk", 4.0, -31.6, 0), ("champagne_bucket", 4.2, -43.6), ("bar_stool", -5.8, -39.6),
               ("jukebox", 8.0, -56.6, 3), ("life_vests", 7.8, -62.6, 3)])


def hold(b: ArenaArea) -> None:
    """The hold: containers, crates with breath-holes, a net across the
    bulk bay, and a box of lead nobody will sign for."""
    y = HOLD
    for z in (-42.0, -72.0, -84.0, -102.0):
        b.box([0.0, HOLDC - 0.1, z], [5.0, 0.3, 0.8], "#ffd8a0", material="neon", collide=False)
    for x, z, c, name, q in ((-4.8, -30.4, ORANGE, "BAGPIPES", 0), (4.6, -30.4, TURQ, "BAGPIPES", 0), (4.9, -66.6, YELLOW, "ONE GLOVE", 3), (4.9, -82.0, VIOLET, "SAND, LOOSE", 3),
                             (-4.9, -92.0, ORANGE, "ECHOES", 1), (4.9, -99.0, TURQ, "BEES (ASLEEP)", 3)):
        stamp(b, ap.container(c, 7.0, 6.2, 5.6, name), x, z, y, q)
    # the lead box: a strongroom on wheels against the west side
    x0, x1, z0, z1 = -8.6, -0.6, -82.0, -70.0
    openings(b, "z", x1 - 0.3, 0.6, z0, z1, y, y + 7.6, LEAD, [(-79.6, -73.4, y, y + 7.0)])
    for z in (z0 + 0.3, z1 - 0.3):
        bx(b, x0, x1 - 0.6, y, y + 7.6, z - 0.3, z + 0.3, LEAD)
    flat(b, x1, y + 5.0, -72.0 + 0.3, 1.9, 1.9, YELLOW, "airport_trefoil", "x+", 0.1, collide=False)
    flat(b, x1, y + 7.3, -76.5, 6.6, 0.6, YELLOW, sign_decal("LEAD. HEAVY. BORED.", YELLOW, DARK, 11.0), "x+", 0.1, collide=False)
    for z in (-54.0, -48.0):
        b.box([0.0, y + 0.02, z], [15.0, 0.06, 0.5], YELLOW, collide=False)
    put(b, y, [("emu_crate", -6.4, -47.0, 1), ("emu_crate", 6.4, -55.4, 3), ("flight_case", 6.4, -60.4, 3), ("trunk", 0.0, -38.0, 0), ("case", 3.0, -37.4, 1), ("cello", -7.0, -63.0, 1),
               ("mail_sack", -6.8, -100.0), ("golf_bag", 7.0, -91.0), ("surfboard", -7.6, -111.0, 1), ("bag_trolley", 0.6, -106.6, 0),
               ("trunk", -6.0, -121.0, 1), ("wheelie_bin", 0.0, -90.0, 0), ("flight_case", -6.8, -74.0, 1), ("cat_carrier", -7.0, -78.4, 1), ("hay_bale", 6.6, -48.0, 1), ])
