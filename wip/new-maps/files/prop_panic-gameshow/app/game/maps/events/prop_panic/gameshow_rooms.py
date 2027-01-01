"""Prize Studio 5's rooms on the ground floor: Stage One with its Wheel, the
foyer, the kitchen quiz, the weather corner, the noise room, the canteen,
the very small city, the computer and the puppets.  (The scenery dock and
the warehouse are in gameshow_sets.py, upstairs and the ducts in
gameshow_upstairs.py.)
"""
from __future__ import annotations

import math
import random
from typing import List, Sequence, Tuple

from ..kit import ArenaArea, carve, flight, letters, plate, rect, sign_decal, slab
from . import furniture as fx
from .catalogue import B, C, K, M, R, S, Part, place, stamp
from .gameshow_plan import (
    AQUA, AUBERGINE, BLACK, BROWN, BULB, C0, C1, C2, CANTEEN, CARD, CHOC, CHROME, CITY, COMPUTER, CORRIDOR, CREAM, D1, DAIS, DARK, EW, F,
    FN, FOYER, FOYER_VOID, FS, GOLD, GRASS, KITCHEN, LEAF, LIME, MAGENTA, NOISE, ORANGE, PINK, PLUM, PLY, PUPPETS, PURPLE, RED, RT, SAND,
    SE, SERVERY, SKY, STAGE, STAGE_ONE, STEEL, SUNSET, SW, TANGERINE, TEAL, UC, WALK, WALNUT, WE, WEATHER, WHITE, XE, XW, YELLOW, ZD, ZS,
    bands, bullseye, coat, grown, on_wall, stripes, sunburst)
from .grounds import Layer, flat, rail, rig
from .rooms import PAINT, covering, pen_door, tiled

HOT = (ORANGE, TANGERINE, GOLD, MAGENTA, PINK)


# ================================================================ odds and ends
def inset(r, by: float = PAINT):
    return (r[0] + by, r[1] - by, r[2] + by, r[3] - by)


def ledges(b, axis: str, near: float, far: float, lo: float, hi: float, y0: float, y1: float, colour: str, runner: str = "",
           thick: float = 1.4, rise: float = 1.6) -> None:
    """A flight of floating treads, open underneath."""
    steps = max(1, int(math.ceil(abs(y1 - y0) / rise - 1e-6)))
    run, dy = (far - near) / steps, (y1 - y0) / steps
    for k in range(steps):
        a, c = near + run * k, near + run * (k + 1)
        top = max(y0 + dy * (k + 1), y0 + dy * k) if dy < 0 else y0 + dy * (k + 1)
        if dy < 0:
            top = y0 + dy * (k + 1)
        mid, long = (a + c) / 2.0, abs(c - a)
        if axis == "x":
            b.box([mid, top - thick / 2.0, (lo + hi) / 2.0], [long, thick, hi - lo], colour)
            if runner:
                b.box([mid, top + 0.02, (lo + hi) / 2.0], [long - 0.3, 0.04, hi - lo - 1.4], runner, collide=False)
        else:
            b.box([(lo + hi) / 2.0, top - thick / 2.0, mid], [hi - lo, thick, long], colour)
            if runner:
                b.box([(lo + hi) / 2.0, top + 0.02, mid], [hi - lo - 1.4, 0.04, long - 0.3], runner, collide=False)


def stair_rail(b, axis: str, near: float, far: float, at: float, y0: float, y1: float, colour: str, rise: float = 1.6, t: float = 0.4,
               h: float = 3.0) -> None:
    """A balustrade up the open side of a flight, a piece to a step."""
    steps = max(1, int(math.ceil(abs(y1 - y0) / rise - 1e-6)))
    run, dy = (far - near) / steps, (y1 - y0) / steps
    for k in range(steps):
        a, c = near + run * k, near + run * (k + 1)
        top = y0 + dy * (k + 1)
        p, s = [(a + c) / 2.0, top + h / 2.0, at], [abs(c - a), h, t]
        b.box(p if axis == "x" else [p[2], p[1], p[0]], s if axis == "x" else [s[2], s[1], s[0]], colour)


def screen(b, x: float, y: float, z: float, w: float, h: float, facing: str, case: str = WALNUT, depth: float = 0.9) -> None:
    """A monitor's case, its back on the plane through (x, z); what is on it
    is the screens rig's business (it is told where they all are)."""
    out = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}[facing]
    along_x = facing[0] == "z"
    size = [w + 0.7, h + 0.7, depth] if along_x else [depth, h + 0.7, w + 0.7]
    b.box([x + out[0] * depth / 2.0, y, z + out[1] * depth / 2.0], size, case)
    face = [x + out[0] * (depth + 0.02), y, z + out[1] * (depth + 0.02)]
    size = [w, h, 0.04] if along_x else [0.04, h, w]
    b.box(face, size, BLACK, collide=False)
    yaw = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}[facing]
    p = b.at(x + out[0] * (depth + 0.07), y, z + out[1] * (depth + 0.07))
    b.extra.setdefault("screens", []).append([p[0], p[1], p[2], round(yaw, 3), round(w, 2), round(h, 2)])


def bulbs(b, a: Sequence[float], c: Sequence[float], every: float = 1.4, colour: str = BULB) -> None:
    """A row of chasing bulbs from a to c (the bulbs rig draws them)."""
    b.extra.setdefault("bulbs", []).append([b.at(*a), b.at(*c), every, colour])


def bulb_frame(b, x0: float, x1: float, y0: float, y1: float, z: float, every: float = 1.4, colour: str = BULB, axis: str = "x",
               foot: bool = False) -> None:
    """Bulbs up one side of an opening, over it and down the other."""
    def pt(u, v):
        return (u, v, z) if axis == "x" else (z, v, u)
    bulbs(b, pt(x0, y0), pt(x0, y1), every, colour)
    bulbs(b, pt(x0, y1), pt(x1, y1), every, colour)
    bulbs(b, pt(x1, y1), pt(x1, y0), every, colour)
    if foot:
        bulbs(b, pt(x1, y0), pt(x0, y0), every, colour)


def sign(b, x: float, y: float, z: float, w: float, h: float, text: str, facing: str, bg: str = BROWN, ink: str = YELLOW,
         depth: float = 0.3, collide: bool = False) -> None:
    flat(b, x, y, z, w, h, bg, sign_decal(text, bg, ink, w / h), facing, depth=depth, collide=collide)


def lamp_can(b, x: float, y: float, z: float, light: str = "#fff2c0", case: str = BLACK) -> None:
    """A studio lamp hanging from what is at ``y``: a hook, a can, its glass."""
    b.box([x, y - 0.35, z], [0.3, 0.7, 0.3], STEEL, collide=False)
    b.box([x, y - 1.5, z], [1.5, 1.6, 1.7], case, collide=False)
    b.box([x, y - 2.33, z], [1.2, 0.08, 1.4], light, collide=False, material="neon")


def lightbar(b, x: float, y: float, z: float, w: float, d: float, colour: str = "#fff4d0") -> None:
    """A strip light, its top sunk in the ceiling at ``y``."""
    b.box([x, y - 0.15, z], [w, 0.5, d], colour, collide=False, material="neon")


def ceiling(b, area, y: float, colour: str, beam: str = "", across: str = "x", every: float = 9.0, deep: float = 0.7) -> None:
    """A room's ceiling: a coat of colour under the slab whose underside is
    ``y``, and beams running ``across`` it, their tops in the coat."""
    x0, x1, z0, z1 = area
    b.box([(x0 + x1) / 2.0, y - 0.03, (z0 + z1) / 2.0], [x1 - x0, 0.06, z1 - z0], colour, collide=False)
    if not beam:
        return
    lo, hi = (z0, z1) if across == "x" else (x0, x1)
    n = max(1, int(round((hi - lo) / every)))
    for k in range(1, n):
        u = lo + (hi - lo) * k / n
        if across == "x":
            b.box([(x0 + x1) / 2.0, y - 0.05 - deep / 2.0, u], [x1 - x0, deep, 0.9], beam, collide=False)
        else:
            b.box([u, y - 0.05 - deep / 2.0, (z0 + z1) / 2.0], [0.9, deep, z1 - z0], beam, collide=False)


def chequers(b, ly: Layer, area, top: float, a: str, c: str, size: float = 5.6, studs: bool = False) -> None:
    """A floor in two colours of square."""
    x0, x1, z0, z1 = area
    nx, nz = max(1, int(round((x1 - x0) / size))), max(1, int(round((z1 - z0) / size)))
    for i in range(nx):
        for j in range(nz):
            ly.lay(rect(x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx, z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz), top,
                   (a, c)[(i + j) % 2], studs=studs)


def globe(b, x: float, y: float, z: float, drop: float = 3.0, colour: str = "#ffe9b0", d: float = 2.0, cap: str = GOLD) -> None:
    b.cyl([x, y - 0.1, z], [1.4, 0.2, 1.4], cap, collide=False, material="metal")
    b.cyl([x, y - drop / 2.0, z], [0.16, drop, 0.16], cap, collide=False, material="metal")
    b.sphere([x, y - drop - d * 0.45, z], [d, d, d], colour, collide=False, material="neon")


def put(b, items, y: float) -> None:
    """Things to be: (x, z, kind[, quarter[, height above y]])."""
    for it in items:
        place(b, it[2], it[0], it[1], y + (it[4] if len(it) > 4 else 0.0), it[3] if len(it) > 3 else 0)


# ================================================================ furniture
def cinema_seat(colour: str, back: str) -> List[Part]:
    return [B(0.0, 0.0, 0.0, 2.3, 1.2, 1.7, colour), B(0.0, 0.0, 1.05, 2.3, 2.9, 0.4, back)]


def studio_table(w: float, d: float, top: str = ORANGE, h: float = 3.0, leg: str = CHROME) -> List[Part]:
    return [C(0.0, 0.0, 0.0, min(w, d) * 0.5, 0.25, min(w, d) * 0.5, leg, m="metal"), C(0.0, 0.25, 0.0, 0.6, h - 0.55, 0.6, leg, m="metal"),
            C(0.0, h - 0.3, 0.0, w, 0.3, d, top)]


def shell_chair(colour: str) -> List[Part]:
    """A moulded plastic chair, facing +z."""
    return [C(0.0, 0.0, 0.0, 1.5, 0.2, 1.5, CHROME, m="metal"), C(0.0, 0.2, 0.0, 0.4, 1.3, 0.4, CHROME, m="metal"),
            B(0.0, 1.5, 0.0, 2.0, 0.4, 2.0, colour), B(0.0, 1.9, -0.85, 2.0, 1.9, 0.3, colour)]


def desk(w: float, d: float = 3.0, body: str = WALNUT, top: str = CREAM, h: float = 3.2) -> List[Part]:
    return [B(0.0, 0.0, 0.0, w, h - 0.3, d - 0.4, body), B(0.0, h - 0.3, 0.0, w, 0.3, d, top),
            B(0.0, 0.5, d / 2.0 - 0.2, w - 0.8, h - 1.3, 0.05, GOLD, dec="gs_waves")]


def flat_brace(w: float, h: float) -> List[Part]:
    """What holds a piece of scenery up from behind (its foot at -z)."""
    return [B(-w / 2.0 + 0.3, 0.0, -0.3, 0.4, h, 0.4, PLY), B(w / 2.0 - 0.3, 0.0, -0.3, 0.4, h, 0.4, PLY),
            B(0.0, h * 0.55, -0.3, w - 1.0, 0.5, 0.4, PLY), B(0.0, 0.0, -1.6, 0.5, 0.6, 2.2, PLY), B(0.0, 0.6, -2.2, 1.6, 0.6, 1.0, "#5a6470")]


# ================================================================ Stage One
def _rake(b: ArenaArea) -> None:
    """The audience's seats, ten steps of them up to the bar's doors, the way
    through under them from the foyer, the contestants' booth and its run."""
    carpet = ("#17a79b", "#129087")
    for k in range(10):
        z0, y = RT - 40.0 + 4.0 * k, 1.6 * (k + 1)
        if k < 6:
            parts = [(SW, -38.0), (-30.0, -5.0), (5.0, 30.0), (38.0, SE)]
        else:
            parts = [(SW, -39.0), (39.0, SE)]
            slab(b, rect(-39.0, 39.0, z0, z0 + 4.0), y, 2.2, carpet[k % 2])
        for x0, x1 in parts:
            slab(b, rect(x0, x1, z0, z0 + 4.0), y, y, carpet[k % 2])
        for x0, x1 in parts if k < 6 else [(SW, SE)]:
            b.box([(x0 + x1) / 2.0, y - 0.12, z0 - 0.03], [x1 - x0, 0.24, 0.06], YELLOW, collide=False)
        for x0, x1 in ([(SW, SE)] if k >= 6 else parts):
            covering(b, rect(x0, x1, z0 + 0.1, z0 + 4.0), y, carpet[k % 2], "gs_shag") if x1 - x0 < 30 else tiled(
                b, rect(x0, x1, z0 + 0.1, z0 + 4.0), y, carpet[k % 2], "gs_shag", 10.0)
        if k == 9:
            continue
        # the seats: a sunburst of colours spreading from the middle
        blocks = [(-54.6, -39.6), (-29.4, -21.4), (-15.2, -5.6), (5.6, 15.2), (21.4, 29.4), (39.6, 54.6)] if k < 6 else \
                 [(-48.6, -21.4), (-15.2, 15.2), (21.4, 48.6)]
        for x0, x1 in blocks:
            n = int((x1 - x0) // 2.45)
            for i in range(n):
                x = (x0 + x1) / 2.0 + (i - (n - 1) / 2.0) * 2.45
                c = (ORANGE, TANGERINE, GOLD, MAGENTA, PURPLE)[int(math.hypot(x / 7.0, (k - 11) * 1.0)) % 5]
                stamp(b, cinema_seat(c, c), x, z0 + 2.2, y)
    # under the seats: the two ways through, the booth, the two stores
    for x in (-38.5, -29.5, -14.5, 14.5, 29.5, 38.5):
        top = 9.0
        if x in (-29.5, 29.5):
            slab(b, rect(x - 0.5, x + 0.5, 36.0, 43.0), top, top, PLUM)
            slab(b, rect(x - 0.5, x + 0.5, 49.0, RT), top, top, PLUM)
        else:
            slab(b, rect(x - 0.5, x + 0.5, 36.0, RT), top, top, PLUM)
    # the tiers step up over them: close the gaps at the sides of each step
    for k in range(7, 10):
        z0, y = RT - 40.0 + 4.0 * k, 1.6 * (k + 1) - 2.2
        for x in (-38.5, -29.5, -14.5, 14.5, 29.5, 38.5):
            slab(b, rect(x - 0.5, x + 0.5, z0, z0 + 4.0), y, y - 9.0, PLUM)
    ly = Layer(b, 0.0)
    for x0, x1, c in ((-38.0, -30.0, ORANGE), (30.0, 38.0, ORANGE), (-5.0, 5.0, RED)):
        ly.lay(rect(x0, x1, 12.0, 36.0), F, c, studs=True)
    for x0, x1, c in ((-38.0, -30.0, ORANGE), (30.0, 38.0, ORANGE), (-14.0, 14.0, "#c8501e"), (-29.0, -15.0, "#7a5a3a"), (15.0, 29.0, "#7a5a3a")):
        ly.lay(rect(x0, x1, 36.0, RT), F, c, studs=True)
    for x in (-29.5, 29.5):
        slab(b, rect(x - 0.5, x + 0.5, 43.0, 49.0), F, F, BROWN)
    # the ways through: stripes, bulbs over their mouths
    for s in (-1.0, 1.0):
        for face, facing in ((s * 38.0, -s), (s * 30.0, s)):
            z0 = 36.0
            for k, c in enumerate((ORANGE, GOLD, CREAM)):
                if face == s * 30.0:
                    on_wall(b, "z", face, int(facing), 39.5, 3.4 + k * 0.9, 7.0, 0.8, c, lift=0.0)
                else:
                    on_wall(b, "z", face, int(facing), (z0 + RT) / 2.0, 3.4 + k * 0.9, RT - z0, 0.8, c, lift=0.0)
        sign(b, s * 34.0, 10.1, 36.0, 7.4, 1.5, "FOYER", "z-", TEAL, WHITE)
        bulb_frame(b, s * 34.0 - 4.4, s * 34.0 + 4.4, 1.0, 9.6, 35.8)
        lightbar(b, s * 34.0, 9.0, 38.0, 3.0, 1.2)
        lightbar(b, s * 34.0, 12.2, 46.0, 3.0, 1.2)
        # the stores under the seats: what audiences leave behind
        lightbar(b, s * 22.0, 10.6, 42.0, 5.0, 1.0)
        put(b, [(s * 26.0, 38.5, "luggage_set"), (s * 18.0, 50.0, "wig_stand"), (s * 17.0, 44.5, "bean_bag"), (s * 25.5, 50.4, "umbrella_stand"),
                (s * 21.5, 38.0, "contestant_cutout", 0)], F)
    # the contestants' booth (the seekers' pen): padded, no windows, one way out
    booth = rect(-14.0, 14.0, 36.0, RT)
    coat(b, booth, F, 9.0, "#e0621c", "wes")
    for face, facing in ((-14.0, 1), (14.0, -1)):
        for i in range(4):
            on_wall(b, "z", face, facing, 38.0 + i * 4.0, 5.0, 3.7, 7.6, "#f58a2e", thick=0.3, decal="gs_foam")
    for i in range(7):
        if i != 3:
            on_wall(b, "x", RT, -1, -12.0 + i * 4.0, 5.0, 3.7, 7.6, "#f58a2e", thick=0.3, decal="gs_foam")
    on_wall(b, "x", RT, -1, 0.0, 6.4, 3.7, 2.2, "#ffd84a", thick=0.3, decal=sign_decal("NO PEEKING", YELLOW, "#8a1a1a", 1.7))
    on_wall(b, "x", RT, -1, 0.0, 3.2, 3.7, 3.4, "#f58a2e", thick=0.3, decal="gs_foam")
    for x in (-8.0, 0.0, 8.0):
        lightbar(b, x, 10.6, 42.0, 4.0, 1.2, "#ffd890")
    pen_door(b, "x", 36.5, -5.0, 5.0, F, 9.0, 1.0, "#d8341e", decal="gs_burst")
    sign(b, 0.0, 10.1, 36.0, 9.6, 1.7, "COME ON DOWN!", "z-", RED, YELLOW)
    bulb_frame(b, -5.3, 5.3, 1.0, 9.6, 35.8, every=1.1)
    for x, facing in ((-5.0, 1), (5.0, -1)):
        for k in range(6):
            on_wall(b, "z", x, facing, 14.0 + 4.0 * k, 0.75 + 0.8 * k, 3.6, 0.9 + 1.6 * k, (ORANGE, GOLD)[k % 2], lift=0.0)


def _floor(b: ArenaArea) -> None:
    """The studio floor: the light-up dance floor, the band's stand, the crane."""
    ly = Layer(b, 0.0)
    ly.lay(rect(-26.0, 26.0, -13.0, 11.0), F, "#1a1030")
    ly.lay(rect(-28.0, 28.0, -14.0, 12.0), F, GOLD, studs=True)
    ly.lay(rect(-31.0, 31.0, -14.0, 12.0), F, ORANGE, studs=True)
    ly.lay(rect(-34.0, 34.0, -14.0, 12.0), F, MAGENTA, studs=True)
    ly.lay(rect(SW, SE, -14.0, 12.0), F, "#5e34a4", studs=True)
    # the band
    slab(b, rect(SW, -36.0, -3.0, 12.0), F + 1.4, 1.4, ORANGE, studs=True)
    slab(b, rect(SW, -45.0, -3.0, 12.0), F + 2.8, 1.4, GOLD, studs=True)
    for k, x in enumerate((-37.4, -46.4)):
        y = F + 1.4 * (k + 1)
        for z in (0.2, 4.6, 9.0):
            stamp(b, [B(0.0, 0.0, 0.0, 0.4, 2.2, 1.0, BROWN), B(0.3, 2.0, 0.0, 0.5, 1.8, 2.6, CREAM), B(0.57, 2.1, 0.0, 0.05, 1.6, 2.4, PURPLE)], x, z, y)
    y = F + 2.8
    # the organ, the drums
    stamp(b, [B(0.0, 0.0, 0.0, 2.4, 2.8, 5.0, WALNUT), B(0.9, 2.8, 0.0, 1.4, 0.2, 4.6, WHITE), B(-0.7, 2.8, 0.0, 1.0, 1.4, 5.0, WALNUT),
              B(-0.18, 3.2, 0.0, 0.06, 0.7, 4.4, GOLD), B(1.0, 3.0, 0.0, 0.7, 0.06, 4.2, BLACK)], -52.6, 1.0, y)
    stamp(b, [C(0.0, 0.0, 0.0, 1.9, 2.4, 1.9, RED), C(0.0, 2.4, 0.0, 1.9, 0.1, 1.9, WHITE), C(1.4, 0.0, -1.5, 1.6, 2.0, 1.6, RED),
              C(1.4, 2.0, -1.5, 1.6, 0.1, 1.6, WHITE), C(1.4, 0.0, 1.5, 1.6, 2.6, 1.6, RED), C(1.4, 2.6, 1.5, 1.6, 0.1, 1.6, WHITE),
              C(-0.6, 0.0, 2.6, 0.2, 3.6, 0.2, CHROME, m="metal"), C(-0.6, 3.6, 2.6, 2.0, 0.1, 2.0, GOLD, m="metal"),
              C(-0.6, 0.0, -2.6, 0.2, 3.9, 0.2, CHROME, m="metal"), C(-0.6, 3.9, -2.6, 2.0, 0.1, 2.0, GOLD, m="metal")], -51.6, 8.2, y)
    sign(b, -36.0, F + 0.75, 4.5, 14.6, 1.1, "THE HALF-HOUR ORCHESTRA", "x+", PURPLE, YELLOW, depth=0.12)
    # the camera crane's truck
    stamp(b, [B(0.0, 0.5, 0.0, 6.0, 1.6, 4.0, TEAL), B(0.0, 2.1, 0.0, 3.0, 1.0, 3.0, DARK), C(0.0, 3.1, 0.0, 1.4, 2.2, 1.4, CHROME, m="metal")]
          + [B(sx * 2.3, 0.0, sz * 1.9, 1.3, 1.3, 0.6, BLACK) for sx in (-1, 1) for sz in (-1, 1)], 44.0, 5.0, F)
    put(b, [(-32.0, -10.0, "floor_spot"), (32.0, 9.0, "floor_spot", 2), (-33.0, 9.6, "cue_cards", 2), (30.0, -11.0, "applause_sign", 2),
            (36.0, -1.0, "directors_chair", 3), (51.5, 9.0, "film_cans"), (52.0, -1.6, "studio_gong", 3), (-40.0, 9.6, "crooner_mic", 0, 1.4),
            (-51.0, -11.6, "prize_palm"), (47.0, -11.5, "big_buzzer"), (39.4, 9.6, "clapperboard", 2)], F)


def _stage(b: ArenaArea) -> None:
    """The stage: three steps up, a step more to the Wheel; the turntable;
    doors one, two and three."""
    steps = [(-14.0, -16.0, STAGE / 3.0, ORANGE), (-16.0, -18.0, STAGE * 2.0 / 3.0, TANGERINE)]
    for z1, z0, y, c in steps:
        slab(b, rect(SW, SE, z0, z1), y, y, c, studs=True)
        b.box([0.0, y - 0.2, z1 + 0.04], [109.6, 0.24, 0.08], YELLOW, collide=False, material="neon")
    b.box([0.0, STAGE - 0.2, -18.0 + 0.04], [109.6, 0.24, 0.08], YELLOW, collide=False, material="neon")
    ly = Layer(b, 0.0)
    dais = rect(-17.5, 17.5, ZS, -33.0)
    ly.lay(dais, DAIS, MAGENTA, studs=True)
    b.box([0.0, DAIS - 0.25, -33.0 + 0.04], [34.8, 0.3, 0.08], PINK, collide=False, material="neon")
    # a sunrise of stripes across the boards, spreading from the Wheel
    for k, c in enumerate(("#f6a030", "#f27a1a", "#d84a8a", "#8a46c8")):
        ly.lay(rect(-20.5 - 3.0 * k, 20.5 + 3.0 * k, ZS, -30.0 + 3.0 * k), STAGE, c, studs=True)
    ly.lay(rect(SW, SE, ZS, -18.0), STAGE, "#6a34b0", studs=True)
    # the Wheel's own shape, solid, just inside the one that turns (the rig)
    cx, cy, r = 0.0, 20.8, 13.2
    n = 13
    for k in range(n):
        y0, y1 = cy - r + 2.0 * r * k / n, cy - r + 2.0 * r * (k + 1) / n
        far = max(abs(y0 - cy), abs(y1 - cy))
        half = math.sqrt(max(0.0, r * r - far * far))
        if half > 1.0:
            slab(b, rect(-half, half, ZS + 0.3, -46.2), y1, y1 - y0, BROWN)
    b.box([0.0, (DAIS + 8.4) / 2.0, -47.2], [11.0, 8.4 - DAIS, 3.2], GOLD)
    b.box([0.0, DAIS + 0.5, -47.2], [13.0, 1.0, 3.6 + 0.02], BROWN)
    on_wall(b, "x", -45.6, 1, 0.0, DAIS + 2.2, 2.4, 2.4, CREAM, lift=0.0, decal="gs_five")
    # what the wall behind it wears: rays, and rings round the Wheel
    for k in range(27):
        a = math.radians(-8.0 + 196.0 * k / 26.0)
        ca, sa = math.cos(a), math.sin(a)
        reach = min((C2 - 0.3 - cy) / sa if sa > 0.02 else 1e9, 54.0 / abs(ca) if abs(ca) > 0.02 else 1e9, 54.0)
        w = 2.4
        r0, r1 = 15.0, reach - w * 0.6
        if r1 - r0 < 2.0:
            continue
        rr = (r0 + r1) / 2.0
        b.box([ca * rr, cy + sa * rr, ZS + PAINT + 0.06 + 0.01 * (k % 3)], [r1 - r0, w, 0.12], (GOLD, ORANGE, "#ff5a8a")[k % 3], r=[0.0, 0.0, a],
              collide=False)
    bullseye(b, 0.0, cy, ZS, "z+", (17.4, 16.6, 15.8, 14.9), (BROWN, ORANGE, GOLD, CREAM), lift=0.2)
    # the arches either side: a frame, and a curtain of glitter (a rig)
    for s in (-1.0, 1.0):
        x = s * 22.5
        bulb_frame(b, x - 4.8, x + 4.8, STAGE + 0.6, 15.3, ZS + 0.3, every=1.2)
        rig(b, "gs_glitter", x, 14.4, ZS + 0.5, w=7.8, h=11.0, colours=[GOLD, "#ffe79a", ORANGE] if s < 0 else [MAGENTA, PINK, GOLD])
        flight(b, "z", ZD, ZD - 4.0, x - 4.0, x + 4.0, STAGE, F, BROWN, fill=0.0, rise=1.5)
        slab(b, rect(x - 4.0, x + 4.0, ZD, ZS), STAGE, STAGE, BROWN)
    # the turntable
    tx, tz = -39.5, -31.0
    b.cyl([tx, STAGE + 1.4, tz], [22.0, 2.8, 22.0], BROWN)
    b.cyl([tx, STAGE + 2.95, tz], [20.6, 0.3, 20.6], GOLD, material="metal")
    b.box([tx, STAGE + 4.8, tz], [4.4, 3.0, 4.4], RED)
    sign(b, tx, 14.0, ZS + PAINT, 22.0, 4.2, "A NEW CAR!", "z+", RED, YELLOW, depth=0.6)
    bulb_frame(b, tx - 11.4, tx + 11.4, 11.6, 16.4, ZS + 0.75, foot=True)
    # doors one, two and three
    z0, z1, roof = ZS, -37.0, 12.8
    for x in (28.0, 35.6, 43.2, 50.8):
        slab(b, rect(x - 0.3, x + 0.3, z0, z1), roof - 0.6, roof - 0.6 - STAGE, CREAM)
    slab(b, rect(27.7, 51.1, z0, z1), roof, 0.6, BROWN)
    slab(b, rect(51.1, SE, z0, z1), roof, roof - STAGE, ORANGE)
    slab(b, rect(27.7, SE, z1 - 0.6, z1), 16.8, 16.8 - roof, BROWN)
    for k, x in enumerate((31.8, 39.4, 47.0)):
        c = (TEAL, MAGENTA, GOLD)[k]
        b.cyl([x, 14.8, z1 + 0.1], [3.7, 0.24, 3.7], c, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        flat(b, x, 14.8, z1 + 0.22, 2.3, 2.5, c, sign_decal(str(k + 1), c, WHITE, 0.95), "z+", depth=0.1, collide=False)
        bulb_frame(b, x - 3.8, x + 3.8, STAGE + 0.6, 12.5, z1 + 0.15, every=1.2)
        coat(b, rect(x - 3.5, x + 3.5, z0, z1), STAGE, roof - 0.6, ("#0e7a74", "#8a1e5a", "#8ac83a")[k], "wen")
        lightbar(b, x, roof - 0.6, -43.0, 3.0, 1.0)
        rig(b, "gs_door", x, STAGE, z1 - 0.3, w=6.9, h=9.0, n=k, colour=c)
    # behind door one, a home of your own; behind two, a holiday; behind three, a goat (always)
    put(b, [(29.6, -46.6, "stereogram"), (33.6, -46.8, "colour_tv"), (30.2, -41.0, "lava_lamp"), (33.8, -41.4, "chrome_toaster"),
            (37.6, -46.6, "luggage_set"), (41.4, -46.6, "prize_palm"), (38.0, -41.4, "speedboat_model"), (41.6, -41.0, "weather_sun", 3),
            (49.2, -47.6, "hay_bale"), (44.9, -47.0, "milk_pail"), (49.6, -39.4, "contestant_podium", 3)], STAGE)
    on_wall(b, "x", ZS, 1, 39.4, 8.0, 6.0, 5.0, SKY, lift=0.12, decal="gs_show_west")
    rig(b, "gs_goat", 47.0, STAGE, -43.2, yaw=0.0)
    # the contestants' end, the host's
    put(b, [(-14.0, -24.0, "contestant_podium"), (-8.0, -24.0, "contestant_podium"), (-2.0, -24.0, "contestant_podium"),
            (12.0, -22.0, "crooner_mic"), (17.0, -36.0, "star_trophy", 0, DAIS - STAGE), (-15.6, -36.0, "golden_goose", 0, DAIS - STAGE),
            (24.0, -22.0, "giant_cheque"), (-24.0, -21.0, "mystery_box"), (-52.0, -21.0, "mirror_ball"), (52.4, -22.0, "mirror_ball"),
            (46.0, -30.0, "pedal_car", 3), (-53.0, -44.0, "gift_box"), (-27.0, -45.0, "gift_box"), (-51.0, -46.6, "mystery_box"),
            (30.0, -29.0, "platform_boots"), (36.0, -33.0, "bouncy_hopper"), (-25.4, -39.0, "lips_sofa", 1)], STAGE)


def _overhead(b: ArenaArea) -> None:
    """The lighting grid, the catwalks and the stairs up to them, the screens
    and the signs the audience watches."""
    for z in (-41.0, -26.0, -11.0, 4.0, 24.0, 40.0):
        for y in (36.4, 38.2):
            b.box([0.0, y, z], [109.9, 0.5, 0.5], STEEL, material="metal")
        for i in range(12):
            b.box([-50.0 + i * 9.1, 37.3, z], [0.4, 1.3, 0.4], STEEL, material="metal")
            if z < 20.0 or i % 2:
                lamp_can(b, -50.0 + i * 9.1 + 4.5, 36.15, z, ("#fff2c0", "#ffd0e8", "#d8f4ff")[i % 3])
    for x in (-54.0, -27.0, 27.0, 54.0):
        b.box([x, 38.75, -0.5], [0.8, 0.6, 96.0], STEEL, material="metal")
    grate, side = "#5a5a86", ORANGE
    for s in (-1.0, 1.0):
        x0, x1 = (SW, -49.4) if s < 0 else (49.4, SE)
        inner = -49.4 if s < 0 else 49.4
        ledges(b, "z", 48.0, 24.0, x0, x1, D1, WALK, grate, "", thick=1.2, rise=1.5)
        stair_rail(b, "z", 48.0, 24.0, inner - s * 0.2, D1, WALK, side, rise=1.5)
        slab(b, rect(x0, x1, -20.0, 24.0), WALK, 1.0, grate, studs=True)
        rail(b, "z", inner - s * 0.2, -20.0, 7.6, WALK, side, h=3.0, t=0.4, posts=GOLD, every=7.0)
        rail(b, "z", inner - s * 0.2, 14.4, 24.0, WALK, side, h=3.0, t=0.4, posts=GOLD, every=7.0)
        ledges(b, "z", -20.0, -44.0, x0, x1, WALK, D1, grate, "", thick=1.2, rise=1.5)
        stair_rail(b, "z", -20.0, -44.0, inner - s * 0.2, WALK, D1, side, rise=1.5)
        slab(b, rect(x0, x1, ZS, -44.0), D1, 1.2, grate, studs=True)
        rail(b, "z", inner - s * 0.2, ZS, -44.0, D1, side, h=3.0, t=0.4)
        # brackets on the wall, rods from the roof
        for z in (-18.0, -6.0, 6.0, 18.0):
            b.box([(x0 + x1) / 2.0, WALK - 1.5, z], [abs(x1 - x0), 1.0, 0.8], STEEL)
        for z in (-14.0, 0.0, 20.0):
            b.box([inner - s * 0.2, (WALK + 3.0 + C2) / 2.0, z], [0.3, C2 - WALK - 3.0, 0.3], STEEL)
    slab(b, rect(-49.4, 49.4, 8.0, 14.0), WALK, 1.0, grate, studs=True)
    for z in (8.2, 13.8):
        rail(b, "x", z, -49.2, 49.2, WALK, side, h=3.0, t=0.4, posts=GOLD, every=9.0)
    for x in (-30.0, -10.0, 10.0, 30.0):
        for z in (8.2, 13.8):
            b.box([x, (WALK + 3.0 + C2) / 2.0, z], [0.3, C2 - WALK - 3.0, 0.3], STEEL)
    for i in range(9):
        lamp_can(b, -40.0 + i * 10.0, WALK - 1.0, 8.6, "#ffe9a0")
    # what hangs off the bridge for the audience to look at
    for x in (-26.0, 26.0):
        for dx in (-3.0, 3.0):
            b.box([x + dx, 26.6, 13.0], [0.3, 0.8, 0.3], STEEL)
        screen(b, x, 23.0, 12.4, 9.0, 5.6, "z+")
    put(b, [(-52.0, 18.0, "floor_spot", 1), (52.0, 18.0, "floor_spot", 3), (-52.6, -8.0, "film_cans"), (52.6, -12.0, "toolbox"),
            (0.0, 9.6, "studio_camera", 2), (-44.0, 12.4, "coiled_hose"), (40.0, 12.4, "lunch_box")], WALK)


def _stage_walls(b: ArenaArea) -> None:
    side = rect(SW, SE, ZS, RT)
    # the wall the Wheel hangs on, and the two at the sides
    coat(b, side, 0.0, C2, "#a81e6e", "n")
    for s in "we":
        coat(b, side, 0.0, 10.0, "#5a2a98", s)
        coat(b, side, 10.0, 11.0, GOLD, s)
        coat(b, side, 11.0, C2, "#4a2084", s)
    coat(b, side, D1, C2, "#5a2a98", "s")
    # stripes from the bar's doors along the walls and down to the stage
    for axis_at, facing in ((SW, 1), (SE, -1)):
        path = [(51.0, 34.0), (-24.0, 34.0), (-24.0, 14.6), (-48.0, 14.6)] if facing > 0 else [(51.0, 34.0), (10.0, 34.0), (10.0, 14.6), (-34.6, 14.6)]
        stripes(b, "z", axis_at, facing, path, (BROWN, "#d8481c", ORANGE, TANGERINE, GOLD, CREAM), 1.1)
    for x in (-46.0, -34.0, 34.0, 46.0):
        bullseye(b, x, 27.0, RT, "z-", (4.6, 3.6, 2.6, 1.5), (BROWN, ORANGE, GOLD, CREAM))
    sign(b, 0.0, 30.6, RT - PAINT, 26.0, 3.0, "HIDE OR SEEK!", "z-", PURPLE, YELLOW, depth=0.4)
    bulb_frame(b, -13.6, 13.6, 28.8, 32.4, RT - 0.55, foot=True)


def _show(b: ArenaArea) -> None:
    """Everything on Stage One that moves (drawn by the clients)."""
    rig(b, "gs_wheel", 0.0, 20.8, -45.4, r=12.9)
    rig(b, "gs_beams", 0.0, 36.0, 0.0)
    rig(b, "gs_mirrorball", 0.0, 32.0, -11.0, box=[b.ox + SW, b.ox + SE, 0.4, C2, b.oz + ZS, b.oz + RT])
    rig(b, "gs_dancefloor", 0.0, F + 0.06, -1.0, area_rect=[-26.0, 26.0, -13.0, 11.0])
    rig(b, "gs_confetti", 0.0, 35.0, -16.0)
    rig(b, "gs_audience", 0.0, 0.0, RT - 40.0)
    rig(b, "gs_band", 0.0, F + 1.4, 0.0)
    rig(b, "gs_host", 0.0, STAGE, -21.0)
    rig(b, "gs_kickline", 0.0, STAGE, -27.4)
    rig(b, "gs_showcams", 0.0, F, 0.0)
    rig(b, "gs_crane", 44.0, F + 6.2, 5.0)
    rig(b, "gs_car", -39.5, STAGE + 3.1, -31.0, colour=RED)
    rig(b, "gs_applause", -14.0, WALK + 1.9, 14.3, w=10.0, h=3.4)
    rig(b, "gs_applause", 14.0, WALK + 1.9, 14.3, w=10.0, h=3.4)


def stage_one(b: ArenaArea) -> None:
    ceiling(b, STAGE_ONE, C2, "#8a4ad8", "#5a2a98", "x", 16.5, 0.5)
    _stage_walls(b)
    _rake(b)
    _floor(b)
    _stage(b)
    _overhead(b)
    _show(b)


# ================================================================ the foyer
def foyer(b: ArenaArea) -> None:
    """Where the audience comes in: the ticket desk, two sweeping stairs to
    the bar, sweets, coats, and a round seat under the great mobile."""
    bands(b, FOYER, 0.0, D1, [(4.0, WALNUT), (4.6, GOLD), (99.0, "#e8701c")])
    ly = Layer(b, 0.0)
    ly.lay(rect(-9.0, 9.0, 59.5, 74.5), F, "#c8401e", studs=True)
    ly.lay(rect(-38.0, -30.0, FN, 74.5), F, ORANGE, studs=True)
    ly.lay(rect(30.0, 38.0, FN, 74.5), F, ORANGE, studs=True)
    ly.lay(rect(SW, SE, 74.5, 83.0), F, GOLD, studs=True)
    ly.lay(rect(SW, SE, FN, 83.0), F, "#7a1e4e")
    for x0, x1 in ((SW, -38.0), (-30.0, -9.0), (9.0, 30.0), (38.0, SE)):
        tiled(b, rect(x0 + 0.3, x1 - 0.3, FN + 0.3, 74.2), F, "#7a1e4e", "gs_hex", 9.0)
    for x0, x1 in ((-9.0, 9.0),):
        tiled(b, rect(x0, x1, FN + 0.3, 59.3), F, "#7a1e4e", "gs_hex", 9.0)
    for piece in carve(FOYER, FOYER_VOID):
        ceiling(b, piece, C0, "#ffa03a", "", "z")
    # paper on the wall between the ways through, posters on it
    for x0, x1 in ((-54.0, -39.6), (-28.4, 28.4), (39.6, 54.0)):
        n = max(1, int(round((x1 - x0) / 9.4)))
        for i in range(n):
            on_wall(b, "x", FN, 1, x0 + (x1 - x0) * (i + 0.5) / n, 9.6, (x1 - x0) / n - 0.1, 9.4, "#a85a22", decal="gs_circles")
    for x, dec in ((-47.0, "gs_post_wheel"), (-22.0, "gs_post_bake"), (22.0, "gs_post_toaster"), (47.0, "gs_post_you")):
        b.box([x, 9.4, FN + 0.35], [6.6, 7.4, 0.4], GOLD, collide=False, material="metal")
        on_wall(b, "x", FN, 1, x, 9.4, 5.8, 6.6, WHITE, lift=0.55, decal=dec)
    # the ticket desk
    stamp(b, desk(26.0, 3.4, WALNUT, CREAM), 0.0, 58.4, F, 0)
    for x in (-12.4, 12.4):
        stamp(b, desk(5.4, 2.0, WALNUT, CREAM), x, 55.2, F, 1)
    b.box([0.0, 13.2, FN + 0.8], [22.0, 2.6, 1.2], BROWN)
    sign(b, 0.0, 13.2, FN + 1.4, 20.8, 2.0, "TICKETS (ALL GONE)", "z+", PURPLE, YELLOW, depth=0.12)
    bulb_frame(b, -10.9, 10.9, 12.0, 14.4, FN + 1.5, foot=True)
    rig(b, "gs_staff", 0.0, F, 56.0, role="tickets", at_xz=[[-7.0, 56.0, 0.0], [6.0, 56.0, 0.0]])
    screen(b, -14.6, 9.6, FN + PAINT, 5.0, 3.6, "z+")
    screen(b, 14.6, 9.6, FN + PAINT, 5.0, 3.6, "z+")
    # the great stairs, along the windows
    for s in (-1.0, 1.0):
        near, far = s * 20.0, s * 48.0
        ledges(b, "x", near, far, 75.4, 82.2, F, D1, CREAM, "#c8401e", thick=1.5, rise=1.45)
        for z in (75.2, 82.4):
            stair_rail(b, "x", near, far, z, F, D1, GOLD, rise=1.45)
        # a planter in the crook of each
        x = s * 25.0
        stamp(b, [B(0.0, 0.0, 0.0, 8.0, 1.4, 3.0, TEAL), B(0.0, 1.4, 0.0, 7.4, 0.06, 2.4, "#4a3020")] +
              [K(-2.6 + i * 1.3, 1.4, (i % 2) * 0.8 - 0.4, 1.4, 2.6 + (i % 3), 1.4, (LEAF, "#6ad25a", "#2e8a3c")[i % 3]) for i in range(5)],
              x, 72.6, F)
    # the round seat, and what turns over it
    b.cyl([0.0, F + 0.7, 67.0], [13.0, 1.4, 13.0], MAGENTA)
    b.cyl([0.0, F + 1.9, 67.0], [8.4, 3.8, 8.4], PURPLE)
    b.cyl([0.0, F + 3.85, 67.0], [7.4, 0.1, 7.4], "#4a3020", collide=False)
    for k in range(7):
        a = k * math.tau / 7.0
        b.cone([math.cos(a) * 2.6, F + 5.2, 67.0 + math.sin(a) * 2.6], [1.8, 2.8, 1.8], (LEAF, "#6ad25a")[k % 2], collide=False)
    rig(b, "gs_mobile", 0.0, 22.0, 67.0, top=C1)
    # coats to the west, sweets to the east
    stamp(b, desk(9.0, 2.6, TEAL, CREAM), -46.0, 60.6, F)
    for z in (55.0, 57.4):
        b.box([-47.0, F + 6.6, z], [13.6, 0.3, 0.3], CHROME, material="metal")
        for x in (-53.6, -40.4):
            b.box([x, F + 3.3, z], [0.3, 6.6, 0.3], CHROME, material="metal")
        for i in range(9):
            b.box([-52.4 + i * 1.35, F + 4.6, z], [0.9, 3.6, 1.5], (RED, TEAL, MAGENTA, LIME, "#e8c890", PURPLE, ORANGE)[(i + int(z)) % 7])
    stamp(b, desk(9.0, 2.6, MAGENTA, CREAM), 46.4, 60.6, F)
    stamp(b, fx.shelf_unit(9.0, 2, colour="#e8a0c0", gap=3.0, metal=False), 46.4, 55.0, F)
    put(b, [(43.6, 55.2, "gumball_machine", 0, 0.3), (46.4, 55.2, "cookie_jar", 0, 0.3), (49.2, 55.2, "teacups", 0, 0.3),
            (44.0, 55.2, "macarons", 0, 3.3), (47.0, 55.2, "pineapple_bucket", 0, 3.3), (49.4, 55.2, "gateau", 0, 3.3),
            (44.6, 60.6, "cash_register", 2, 3.2), (48.8, 60.6, "cloche", 0, 3.2), (53.0, 57.0, "popcorn_maker", 3), (39.8, 60.0, "stanchion"),
            (-46.0, 60.6, "hatbox", 0, 3.2), (-40.0, 60.4, "umbrella_stand"), (-53.0, 66.0, "luggage_set", 1), (-41.6, 70.4, "prize_palm"),
            (41.6, 70.4, "prize_palm"), (-10.4, 58.4, "big_buzzer", 0, 3.2), (9.6, 58.4, "star_trophy", 0, 3.2), (3.0, 58.4, "typewriter", 2, 3.2),
            (-14.0, 64.0, "stanchion"), (-14.0, 70.0, "stanchion"), (14.0, 64.0, "stanchion"), (14.0, 70.0, "stanchion"),
            (-26.0, 60.0, "bean_bag"), (26.4, 60.4, "lips_sofa", 3), (-24.0, 66.4, "contestant_cutout", 1), (24.0, 66.0, "contestant_cutout", 3),
            (52.6, 72.8, "bin"), (-52.8, 72.8, "bin"), (-8.4, 80.6, "giant_cheque", 2), (8.4, 80.6, "menu_easel", 2)], F)
    for x in (-47.0, -34.0, 34.0, 47.0):
        globe(b, x, C0, 66.0, 2.6, "#ffd890", 2.2)
    for x in (-24.0, -12.0, 12.0, 24.0):
        globe(b, x, C0, 57.0, 2.2, "#ffd890", 2.0)


# ================================================================ Bake or Break!
def kitchen(b: ArenaArea) -> None:
    """The kitchen quiz: two teams, two kitchens, one cake as big as a van."""
    bands(b, KITCHEN, 0.0, C0, [(5.0, "#0f8f88"), (5.6, YELLOW), (99.0, "#f8e08a")])
    ly = Layer(b, 0.0)
    stage = rect(-74.0, WE, ZS, -15.0)
    for i in range(6):
        for j in range(6):
            x0, z0 = -74.0 + i * 3.0, ZS + j * 34.0 / 6.0
            ly.lay(rect(x0, x0 + 3.0, z0, z0 + 34.0 / 6.0), F + 1.2, (AQUA, WHITE)[(i + j) % 2], studs=True)
    ly.lay(rect(-75.6, WE, ZS, -13.4), F + 0.6, YELLOW, studs=True)
    ly.lay(rect(-89.0, -77.6, -47.0, 0.0), F, "#1fa79c", studs=True)
    ly.lay(KITCHEN, F, "#157f78", studs=True)
    ceiling(b, KITCHEN, C0, "#ffe060", "#0f8f88", "x", 8.5)
    y = F + 1.2
    # the set's back wall: gingham, giant cutlery, the name in lights
    for i in range(4):
        for j in range(2):
            on_wall(b, "z", WE, -1, -44.0 + i * 8.4, 5.2 + j * 6.4, 8.3, 6.3, WHITE, lift=0.12, decal="ea_gingham")
    for z in (-46.0, -18.0):
        b.box([WE - 0.7, 8.0, z], [0.5, 9.0, 0.9], CHROME, material="metal", collide=False)
        b.sphere([WE - 0.7, 12.4, z], [0.5, 3.4, 2.4], CHROME, material="metal", collide=False)
    letters(b, WE - 0.2, 12.9, -32.0, "BAKE OR BREAK!", 2.2, RED, YELLOW, facing="x-", depth=0.4)
    bulb_frame(b, -46.6, -17.4, 11.4, 14.4, WE - 0.7, axis="z", foot=True)
    # the two kitchens, red and blue
    for z, c, name in ((-42.0, RED, "RED"), (-21.0, "#2f7ad8", "BLUE")):
        stamp(b, [B(0.0, 0.0, 0.0, 10.0, 2.9, 3.6, c), B(0.0, 2.9, 0.0, 10.4, 0.3, 4.0, CREAM), B(-3.4, 3.2, -0.4, 2.6, 0.12, 2.4, BLACK),
                  C(-4.0, 3.32, -0.4, 0.9, 0.06, 0.9, "#ff6a3a", m="neon", ghost=True), C(-2.8, 3.32, -0.4, 0.9, 0.06, 0.9, "#ff6a3a", m="neon", ghost=True),
                  B(3.4, 3.2, -0.2, 2.2, 0.06, 1.8, CHROME, m="metal"), B(3.4, 3.2, -1.3, 0.24, 1.6, 0.24, CHROME, m="metal")]
              + [B(-3.4 + k * 3.4, 0.6, 1.8, 2.8, 1.8, 0.06, WHITE) for k in range(3)], -62.0, z, y, 3)
        stamp(b, fx.fridge(c, 3.8, 3.2, 8.0), -58.4, z + (-4.8 if z < -30 else 4.0), y, 3)
        b.box([-62.0, 13.4, z], [0.3, 3.6, 0.3], STEEL, collide=False)
        sign(b, -62.4, 11.2, z, 6.0, 1.6, name, "x-", c, WHITE, depth=0.5)
    # the cake: a ledge to a layer, somebody in the top of it
    cx, cz = -68.0, -31.5
    for d, h, y0, c in ((10.4, 2.4, y, "#f8a0c8"), (7.6, 2.4, y + 2.6, WHITE), (4.8, 2.0, y + 5.2, "#f8a0c8")):
        b.cyl([cx, y0 + h / 2.0, cz], [d, h, d], c)
        b.cyl([cx, y0 + h + 0.1, cz], [d + 0.4, 0.2, d + 0.4], CHOC)
        for k in range(int(d * 1.6)):
            a = k * math.tau / int(d * 1.6)
            b.sphere([cx + math.cos(a) * d * 0.5, y0 + h + 0.24, cz + math.sin(a) * d * 0.5], [0.6, 0.6, 0.6], (RED, YELLOW, LIME)[k % 3], collide=False)
    rig(b, "gs_cake", cx, y + 7.4, cz)
    rig(b, "gs_cooks", -62.0, y, -31.0, at_xz=[[-59.4, -42.0, -math.pi / 2.0], [-59.4, -21.0, -math.pi / 2.0]])
    # the plates nobody caught
    rng = random.Random(9)
    for _ in range(26):
        x, z = rng.uniform(-73.0, -65.5), rng.uniform(-27.0, -16.4)
        b.box([x, y + 0.05, z], [rng.uniform(0.4, 1.1), 0.1 + rng.random() * 0.02, rng.uniform(0.4, 1.0)], WHITE, r=[0.0, rng.random() * 3.0, 0.0], collide=False)
    rig(b, "gs_plates", -72.0, y, -20.0)
    # the floor: cameras, lights, a table of what is left, the cutlery wall
    for i in range(5):
        lamp_can(b, -76.0, C0, -45.0 + i * 8.0, ("#fff2c0", "#ffe0a8")[i % 2])
        lightbar(b, -84.0, C0, -44.0 + i * 11.0, 8.0, 1.2)
    stamp(b, fx.table(9.0, 4.0, ORANGE, WALNUT), -87.0, -40.0, F, 1)
    stamp(b, fx.counter(14.0, 3.6, "#e8e2d4", ORANGE, AQUA), -88.8, -8.0, F, 1)
    screen(b, XW + PAINT, 9.4, -38.0, 6.0, 4.2, "x+")
    for z, dec in ((-46.0, "gs_post_bake"), (-6.0, "gs_show_cook")):
        on_wall(b, "z", XW, 1, z, 9.6, 5.0, 5.6, WHITE, thick=0.2, decal=dec)
    put(b, [(-87.0, -42.6, "gateau", 0, 3.0), (-87.0, -39.6, "pie", 0, 3.0), (-87.0, -37.0, "chrome_toaster", 1, 3.0), (-89.0, -12.8, "mixing_bowl", 0, 3.2),
            (-89.0, -9.6, "stock_pot", 0, 3.2), (-89.0, -6.4, "knife_block", 0, 3.2), (-89.0, -3.2, "cookie_jar", 0, 3.2), (-80.0, -31.0, "studio_camera", 1),
            (-80.4, -20.0, "studio_camera", 1), (-79.0, -44.6, "applause_sign", 1), (-81.0, -37.6, "directors_chair", 1), (-84.6, -30.0, "cue_cards", 1),
            (-60.0, 0.0, "hostess_trolley", 0), (-65.0, -0.6, "bin"), (-58.4, -2.4, "fondue_set"), (-88.4, -29.4, "popcorn_maker", 1), (-84.0, 0.2, "wet_floor")], F)
    put(b, [(-62.0, -44.6, "copper_pan", 1, 3.2), (-61.4, -18.2, "fondue_set", 0, 3.2), (-72.4, -46.4, "contestant_podium", 3), (-72.4, -40.6, "contestant_podium", 3),
            (-57.8, -31.6, "milk_churn"), (-57.8, -34.6, "flour_sack"), (-57.8, -28.6, "pineapple_bucket"), (-72.6, -24.0, "big_buzzer")], y)


# ================================================================ the weather corner
def weather(b: ArenaArea) -> None:
    """The weather, live: a map with magnets, a presenter, and a machine over
    them that makes whatever they point at."""
    bands(b, WEATHER, 0.0, C0, [(3.2, "#2a5ab0"), (3.8, YELLOW), (99.0, "#7ac8f4")])
    ly = Layer(b, 0.0)
    tray = rect(-74.0, WE, 11.0, 44.0)
    ly.lay(rect(-73.0, WE, 12.0, 43.0), F + 0.4, "#2f8ad8", studs=True)
    ly.lay(tray, F + 1.0, WHITE, studs=True)
    ly.lay(rect(-89.0, -77.0, 5.0, 50.0), F, "#3a6ac8", studs=True)
    ly.lay(WEATHER, F, "#28509a", studs=True)
    ceiling(b, WEATHER, C0, "#8ad8ff", "#2a5ab0", "z", 8.7)
    # the sky they stand in front of: three clouds and the map
    b.box([WE - 0.5, 8.0, 21.0], [0.6, 11.4, 13.0], WALNUT)
    on_wall(b, "z", WE, -1, 21.0, 8.0, 12.2, 10.6, SKY, lift=0.82, decal="gs_map")
    for z, y, d in ((34.0, 11.0, 7.0), (40.0, 7.6, 5.0), (31.0, 5.4, 4.6)):
        b.add("skycloud", [WE - 0.6, y, z], [d, d * 0.62, 0.7], WHITE, r=[0.0, -math.pi / 2.0, 0.0], collide=False)
        b.box([WE - 0.2, y, z], [0.4, 0.5, 0.5], STEEL, collide=False)
    letters(b, WE - 0.2, 13.4, 36.0, "WEATHER", 1.9, "#2a5ab0", YELLOW, facing="x-", depth=0.4)
    rig(b, "gs_weather", -65.0, F + 0.4, 27.5, zone_rect=[-72.5, -57.5, 13.0, 42.0], top=C0 - 1.6)
    rig(b, "gs_forecaster", -61.0, F + 0.4, 28.6)
    # the machine itself: tanks, pipes and a gantry over the tray
    for z in (14.0, 27.5, 41.0):
        b.box([-65.0, C0 - 0.9, z], [17.0, 0.7, 0.7], STEEL, material="metal")
    for x in (-71.0, -65.0, -59.0):
        b.box([x, C0 - 1.5, 27.5], [0.5, 0.5, 28.0], AQUA, collide=False)
    for x, c in ((-71.0, "#5ab4f0"), (-65.0, WHITE), (-59.0, "#5ab4f0")):
        b.cyl([x, C0 - 1.6, 46.6], [3.4, 2.8, 3.4], c)
        b.box([x, C0 - 1.7, 45.0], [0.6, 0.6, 2.0], AQUA)
    # the wind machine, the control desk, the gallery of better weather
    stamp(b, [B(0.0, 0.0, 0.0, 6.0, 1.0, 5.0, DARK), B(-2.6, 1.0, 0.0, 0.6, 5.6, 2.0, ORANGE), B(2.6, 1.0, 0.0, 0.6, 5.6, 2.0, ORANGE),
              B(0.0, 6.2, 0.0, 5.8, 0.6, 2.0, ORANGE)], -78.0, 12.0, F, 1)
    rig(b, "gs_fan", -78.0, F + 3.8, 12.0, yaw=math.pi / 2.0, r=2.4)
    stamp(b, desk(10.0, 3.0, "#2a5ab0", WHITE), -82.0, 42.0, F, 1)
    screen(b, -90.75, 9.6, 12.0, 6.6, 4.6, "x+")
    screen(b, -90.75, 9.6, 43.0, 6.6, 4.6, "x+")
    for x, dec in ((-86.0, "gs_show_card"), (-62.0, "gs_post_moon")):
        on_wall(b, "x", 3.0, 1, x, 9.6, 5.0, 5.6, WHITE, thick=0.2, decal=dec)
    for i in range(4):
        lightbar(b, -84.0, C0, 9.0 + i * 12.0, 8.0, 1.2)
        lamp_can(b, -76.0, C0, 12.0 + i * 10.0, "#fff2c0")
    put(b, [(-81.0, 24.0, "studio_camera", 1), (-81.0, 33.0, "studio_camera", 1), (-78.0, 47.0, "weather_sun", 1), (-88.6, 38.6, "weather_sun", 1),
            (-88.6, 18.0, "umbrella_stand"), (-59.0, 48.6, "umbrella_stand"), (-63.0, 49.0, "moon_boots"), (-67.0, 49.0, "watering_can"),
            (-82.0, 39.0, "radio", 1, 3.2), (-82.0, 44.6, "globe", 1, 3.2), (-84.8, 42.0, "directors_chair", 1), (-89.0, 47.0, "potted_plant"),
            (-58.6, 7.0, "thunder_sheet", 0), (-66.0, 6.4, "milk_pail"), (-88.0, 7.6, "floor_spot", 1), (-72.0, 47.6, "cue_cards", 2)], F)
    put(b, [(-58.6, 15.0, "lawn_flamingo"), (-71.4, 40.0, "wet_floor"), (-58.8, 41.0, "potted_plant")], F + 0.4)


# ================================================================ the noise room
def noise(b: ArenaArea) -> None:
    """Where the sounds are made: gravel to walk on, a door that leads
    nowhere, stairs that go nowhere, thunder, hooves and wind."""
    bands(b, NOISE, 0.0, C0, [(1.6, CHOC), (99.0, "#8a2a3a")])
    for axis, face, facing, lo, hi in (("z", XW, 1, 54.0, 57.4), ("z", WE, -1, 71.0, 82.0), ("z", WE, -1, 54.0, 61.0), ("x", FN, 1, -89.6, -79.0),
                                       ("x", FN, 1, -69.0, -57.0)):
        n = max(1, int(round((hi - lo) / 3.6)))
        for i in range(n):
            for j in range(3):
                on_wall(b, axis, face, facing, lo + (hi - lo) * (i + 0.5) / n, 3.6 + j * 3.9, (hi - lo) / n - 0.1, 3.8, "#b03a4a", thick=0.4, decal="gs_foam")
    ly = Layer(b, 0.0)
    for k, c in enumerate(("#a8a0b0", "#c8a060", "#6a5a4a")):
        ly.lay(rect(-89.0, -84.0, 58.0 + k * 5.6, 63.0 + k * 5.6), F + 0.35, c, studs=True)
        ly.lay(rect(-89.6, -83.4, 57.4 + k * 5.6, 63.6 + k * 5.6 if k == 2 else 63.0 + k * 5.6), F + 0.7, WALNUT)
    ly.lay(rect(-79.0, -66.0, 58.0, 78.0), F, ORANGE)
    ly.lay(NOISE, F, "#5a1e2c", studs=True)
    tiled(b, rect(-78.6, -66.4, 58.4, 77.6), F, ORANGE, "gs_shag", 9.0)
    ceiling(b, NOISE, C0, "#e8506a", CHOC, "x", 7.4)
    # the door to nowhere, the stairs to nowhere
    stamp(b, [B(-2.8, 0.0, 0.0, 0.6, 8.6, 1.2, WALNUT), B(2.8, 0.0, 0.0, 0.6, 8.6, 1.2, WALNUT), B(0.0, 8.6, 0.0, 6.2, 0.6, 1.2, WALNUT),
              B(-3.6, 0.0, 0.0, 1.0, 0.5, 4.0, WALNUT), B(3.6, 0.0, 0.0, 1.0, 0.5, 4.0, WALNUT)], -72.4, 76.4, F)
    rig(b, "gs_slam", -72.4, F, 76.4, w=5.0, h=8.6)
    for k in range(5):
        slab(b, rect(-63.0 + 1.3 * k, -63.0 + 1.3 * (k + 1), 74.0, 79.0), F + 1.3 * (k + 1), 1.3 * (k + 1), (TANGERINE, ORANGE)[k % 2])
    # the engineer's glass box in the corner
    stamp(b, desk(9.0, 3.0, DARK, "#3a3440"), -61.6, 58.0, F, 2)
    for i in range(3):
        b.box([-64.4 + i * 2.8, F + 3.5, 58.2], [2.4, 0.5, 1.9], "#c8d0d8", collide=False, decal="gs_dials", ).update({"dw": 1})
    stamp(b, [B(0.0, 0.0, 0.0, 6.6, 8.4, 2.0, CHROME, m="metal"), B(0.0, 0.6, 1.0, 6.0, 7.2, 0.06, WHITE, dec="gs_tape")], -61.4, 54.4, F)
    rig(b, "gs_reels", -61.4, F + 6.0, 55.52, w=3.0, r=1.2)
    rig(b, "gs_foley", -86.5, F, 66.0, trays_xz=[[-86.5, 60.5], [-86.5, 66.1], [-86.5, 71.7]], y0=F + 0.35)
    rig(b, "gs_windmill", -79.0, F + 0.0, 55.4)
    stamp(b, [B(-1.8, 0.0, 0.0, 0.4, 3.4, 2.6, WALNUT), B(1.8, 0.0, 0.0, 0.4, 3.4, 2.6, WALNUT), B(0.0, 0.0, 0.0, 3.2, 0.4, 2.0, WALNUT)], -80.6, 55.4, F)
    stamp(b, fx.table(7.0, 3.2, WALNUT, CHOC), -70.0, 64.0, F)
    screen(b, -86.0, 10.6, FN + 0.5, 5.6, 4.0, "z+")
    put(b, [(-72.0, 64.0, "coconuts", 0, 3.0), (-69.0, 64.0, "coconuts", 1, 3.0), (-66.6 - 0.6, 64.0, "megaphone", 0, 3.0),
            (-57.6, 72.4, "thunder_sheet", 3), (-88.6, 76.8, "thunder_sheet", 1), (-88.8, 80.8, "bin"), (-68.6, 80.4, "crooner_mic", 2), (-76.4, 72.0, "crooner_mic"),
            (-81.4, 61.0, "crooner_mic", 1), (-81.4, 68.0, "crooner_mic", 1), (-64.0, 81.0, "studio_gong", 2), (-58.0, 61.2, "fire_bell"), (-66.2, 55.0, "film_cans"),
            (-82.6, 81.0, "washtub"), (-70.4, 70.0, "bean_bag"), (-75.0, 60.2, "platform_boots"), (-60.0, 63.4, "toolbox", 1),
            (-66.6, 58.4, "directors_chair", 1)], F)
    for x in (-84.0, -72.0, -62.0):
        for z in (61.0, 74.0):
            globe(b, x, C0, z, 2.0, "#ffd0a0", 1.8)


# ================================================================ the star corridor
def corridor(b: ArenaArea) -> None:
    """Past the stars, some of them people: from the foyer to the warehouse."""
    bands(b, CORRIDOR, 0.0, C0, [(3.0, PLUM), (99.0, "#f8b04a")])
    ly = Layer(b, 0.0)
    ly.lay(rect(57.6, 64.4, -35.0, 82.0), F, "#7a1e4e")
    ly.lay(CORRIDOR, F, GOLD, studs=True)
    tiled(b, rect(57.6, 64.4, -35.0, 82.0), F, "#7a1e4e", "gs_hex", 6.9)
    ceiling(b, CORRIDOR, C0, "#ff5aa8", GOLD, "x", 15.0, 0.5)
    names = ("A. TOASTER", "GOAT (DOOR 3)", "BIG SHIRLEY", "A MAN WHO WON", "THE LEFT GLOVE", "YOU?", "SIR TWIRL", "NOBODY")
    for k in range(8):
        z = -30.0 + k * 15.0
        b.add("star", [61.0, F + 0.09, z], [5.0, 5.0, 0.1], YELLOW, r=[-math.pi / 2.0, 0.0, 0.0], collide=False)
        b.box([61.0, F + 0.17, z], [3.4, 0.05, 0.9], MAGENTA, collide=False, decal=sign_decal(names[k], MAGENTA, WHITE, 3.8)).update({"dw": 1})
        globe(b, 61.0, C0, z + 7.0, 2.0, "#ffe9b0", 2.0)
    for face, facing, runs in ((EW, 1, [(-34.0, -13.6), (-2.4, 60.4), (71.6, 82.4)]), (66.0, -1, [(-34.0, -11.6), (-0.4, 26.4), (41.6, 62.4), (73.6, 82.4)])):
        for lo, hi in runs:
            for k, c in enumerate(("#d8481c", ORANGE, GOLD, CREAM, TEAL)):
                on_wall(b, "z", face, facing, (lo + hi) / 2.0, 4.0 + k * 0.62, hi - lo, 0.6, c)
    for z, dec in ((-26.0, "gs_post_moon"), (8.0, "gs_post_shoe"), (22.0, "gs_post_badset"), (36.0, "gs_post_toaster"), (50.0, "gs_post_puppet")):
        b.box([EW + 0.3, 11.0, z], [0.4, 6.4, 6.4], GOLD, collide=False, material="metal")
        on_wall(b, "z", EW, 1, z, 11.0, 5.6, 5.6, WHITE, lift=0.5, decal=dec)
    for z, dec in ((-22.0, "gs_show_quiz"), (12.0, "gs_show_soap"), (52.0, "gs_show_cat")):
        b.box([66.0 - 0.3, 11.0, z], [0.4, 6.4, 6.4], GOLD, collide=False, material="metal")
        on_wall(b, "z", 66.0, -1, z, 11.0, 5.6, 5.6, WHITE, lift=0.5, decal=dec)
    put(b, [(57.6, 1.0, "potted_plant"), (57.6, 16.0, "water_cooler", 1), (64.6, 20.0, "fire_extinguisher"), (57.8, 30.0, "bouquet"), (64.6, 46.0, "umbrella_stand"),
            (57.8, 44.0, "marble_bust", 1), (57.8, 58.0, "star_trophy"), (64.4, 78.6, "prize_palm"), (57.6, 78.0, "floor_lamp"), (64.6, 0.6, "bin"), (64.6, -31.6, "suitcase", 3)], F)


# ================================================================ the canteen
def canteen(b: ArenaArea) -> None:
    """Everybody eats here, in whatever they are wearing: spacemen, kings,
    and the gorilla (with its head off)."""
    bands(b, CANTEEN, 0.0, C0, [(4.2, LIME), (4.8, WHITE), (99.0, "#ffd86a")])
    ly = Layer(b, 0.0)
    deck = rect(67.0, 96.0, -36.0, -26.0)
    ly.lay(deck, F + 1.2, ORANGE, studs=True)
    ly.lay(rect(67.0, 97.6, -36.0, -24.6), F + 0.6, TANGERINE, studs=True)
    for i in range(9):
        for j in range(7):
            x0, z0 = 67.0 + i * 51.0 / 9.0, -24.6 + j * 36.6 / 7.0
            ly.lay(rect(x0, x0 + 51.0 / 9.0, z0, z0 + 36.6 / 7.0), F, ("#f6f0e0", "#8ac83a")[(i + j) % 2])
    ly.lay(CANTEEN, F, "#8ac83a")
    ceiling(b, CANTEEN, C0, "#c8f050", "#fff4d0", "z", 10.2, 0.5)
    # booths up on the deck
    for x in (72.0, 81.0, 90.0):
        for s, q in ((-3.2, 1), (3.2, 3)):
            stamp(b, [B(0.0, 0.0, 0.0, 6.4, 1.6, 2.0, MAGENTA), B(0.0, 1.6, -0.75, 6.4, 3.0, 0.5, MAGENTA)], x + s, -32.4, F + 1.2, q)
        stamp(b, studio_table(3.4, 5.4, WHITE), x, -32.4, F + 1.2)
        globe(b, x, C0, -32.4, 4.6, "#ffd07a", 1.8, cap=CHROME)
    # the tables
    tables = [(76.0, -14.0), (88.0, -17.0), (100.0, -13.0), (78.0, 0.0), (91.0, -3.0), (104.0, 1.0)]
    seats = []
    for k, (x, z) in enumerate(tables):
        b.cyl([x, F + 0.12, z], [3.0, 0.24, 3.0], CHROME, material="metal")
        b.cyl([x, F + 1.5, z], [0.6, 2.6, 0.6], CHROME, material="metal")
        b.cyl([x, F + 2.9, z], [5.6, 0.3, 5.6], WHITE)
        b.cyl([x, F + 2.9, z], [5.8, 0.2, 5.8], ORANGE, collide=False)
        for i in range(3):
            q = (k + i) % 4
            dx, dz = ((0.0, -3.9), (-3.9, 0.0), (0.0, 3.9), (3.9, 0.0))[q]
            stamp(b, shell_chair((ORANGE, LIME, MAGENTA)[(k + i) % 3]), x + dx, z + dz, F, (0, 1, 2, 3)[q])
            seats.append([x + dx, z + dz, (0.0, math.pi / 2.0, math.pi, -math.pi / 2.0)[q]])
        globe(b, x, C0, z, 3.4, "#fff0c0", 2.2, cap=ORANGE)
    rig(b, "gs_diners", 90.0, F, -6.0, seats_xz=seats, table=3.1)
    # the hatch, its counter and the trays going round
    stamp(b, [B(0.0, 0.0, 0.0, 24.0, 2.9, 2.6, TEAL), B(0.0, 2.9, 0.0, 24.4, 0.3, 3.0, CHROME, m="metal"), B(0.0, 1.6, 1.9, 24.0, 0.2, 1.0, CHROME, m="metal")],
          115.8, -19.0, F, 3)
    rig(b, "gs_trays", 115.8, F + 3.24, -19.0, w=22.0)
    menu = [("BEANS  4p", 13.2), ("TOAST  3p", 11.7), ("BEANS ON TOAST  9p", 10.2)]
    b.box([117.7, 12.0, 0.0], [0.5, 5.4, 10.4], WALNUT, collide=False)
    for text, y in menu:
        flat(b, 117.44, y - 0.0, 0.0, 9.4, 1.4, DARK, sign_decal(text, DARK, YELLOW, 6.7), "x-", depth=0.08, collide=False)
    # machines along the wall, the cutlery, a clock that says it is always lunch
    for x, c, t in ((72.0, RED, "TEA"), (77.0, "#2f7ad8", "SOUP"), (82.0, ORANGE, "TEA (SOUP)")):
        stamp(b, [B(0.0, 0.0, 0.0, 4.4, 8.6, 3.0, c), B(0.0, 5.2, 1.5, 3.6, 2.6, 0.06, WHITE, dec=sign_decal(t, WHITE, c, 1.4)), B(-0.6, 2.4, 1.5, 1.8, 2.0, 0.06, BLACK),
                  B(1.2, 2.4, 1.5, 0.7, 2.0, 0.08, CHROME, m="metal")], x, 10.2, F, 2)
    b.cyl([90.0, 11.6, 11.8], [4.6, 0.3, 4.6], WHITE, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    rig(b, "gs_clock", 90.0, 11.6, 11.6, yaw=math.pi, r=2.1, lunch=1)
    screen(b, 67.0 + PAINT, 11.4, -18.0, 7.0, 5.0, "x+")
    put(b, [(76.0, -14.0, "teapot", 0, 3.05), (88.0, -17.0, "napkin_holder", 0, 3.05), (100.0, -13.0, "milkshake", 0, 3.05), (78.0, 0.0, "burger_basket", 1, 3.05),
            (91.0, -3.0, "fondue_set", 0, 3.05), (104.0, 1.0, "teacups", 0, 3.05), (68.6, -6.0 + 6.8, "bin"), (112.6, 9.8, "hostess_trolley", 2), (107.0, 10.0, "water_cooler", 2),
            (69.0, -21.0, "potted_plant"), (110.0, -33.4, "monster_head"), (114.6, -33.6, "wig_stand"), (104.0, -34.0, "space_helmet"), (100.0, -34.0, "prop_crown"),
            (115.8, -28.0, "cash_register", 3, 3.2), (115.8, -9.4, "pie_stand", 3, 3.2), (69.0, 10.0, "contestant_cutout", 1), (113.0, 4.6, "prize_palm")], F)
    put(b, [(81.0, -32.4, "gateau", 0, 3.0), (72.0, -32.4, "soda_bottle", 0, 3.0)], F + 1.2)


def servery(b: ArenaArea) -> None:
    """Behind the hatch: the great pot of beans, the ovens, the cold store."""
    bands(b, SERVERY, 0.0, C0, [(6.0, WHITE), (6.6, TEAL), (99.0, "#c8f0e8")])
    ly = Layer(b, 0.0)
    chequers(b, ly, SERVERY, F, "#f2f0ea", "#38c0b4", 5.4)
    ceiling(b, SERVERY, C0, "#8af0e0")
    stamp(b, fx.counter(20.0, 3.4, "#e8e2d4", CHROME, TEAL), 121.4, -19.0, F, 1)
    for x in (142.0, 146.4):
        stamp(b, fx.stove(4.0, 3.6), x, -34.0, F)
    stamp(b, fx.fridge("#d8f0f0", 5.0, 3.6, 9.0), 126.0, -33.8, F)
    b.cyl([136.0, F + 1.0, -14.0], [9.4, 2.0, 9.4], DARK)
    b.cyl([136.0, F + 3.6, -14.0], [8.6, 3.4, 8.6], CHROME, material="metal")
    b.cyl([136.0, F + 5.15, -14.0], [7.8, 0.34, 7.8], "#d8641e", collide=False)
    rig(b, "gs_beans", 136.0, F + 5.3, -14.0, r=3.6)
    slab(b, rect(129.4, 131.0, -16.6, -11.4), F + 1.3, 1.3, ORANGE)
    stamp(b, fx.counter(12.0, 3.6, "#e8e2d4", CHROME, ORANGE), 142.0, 9.8, F, 2)
    stamp(b, fx.shelf_unit(12.0, 3, colour="#c8d0d8", gap=3.4), 148.8, -24.0 + 0.0, F, 3)
    stamp(b, fx.sink_unit(6.0, 3.6), 124.0, 9.8, F, 2)
    put(b, [(121.4, -26.0, "copper_pan", 1, 3.2), (121.4, -21.0, "veg_crate", 1, 3.2), (121.4, -16.0, "stock_pot", 0, 3.2), (121.4, -11.6, "baguettes", 1, 3.2),
            (138.6, 9.8, "roast", 2, 3.2), (142.0, 9.8, "pie", 0, 3.2), (145.6, 9.8, "mixing_bowl", 0, 3.2), (149.0, -28.4, "paint_can", 0, 0.3), (149.0, -24.0, "cereal_box", 1, 0.3),
            (149.0, -20.0, "flour_sack", 1, 0.3), (149.0, -28.0, "cookie_jar", 0, 3.7), (149.0, -21.0, "chrome_toaster", 1, 3.7), (131.0, -30.0, "flour_sack"), (128.0, 2.6, "washtub"),
            (133.0, 9.6, "bin"), (149.0, 9.6, "milk_churn"), (143.6, -13.0, "trolley", 0), (128.6, -23.4, "fire_extinguisher")], F)
    for x in (128.0, 144.0):
        for z in (-26.0, -14.0, 2.0):
            lightbar(b, x, C0, z, 8.0, 1.4)


# ================================================================ the very small city
def city(b: ArenaArea, rng: random.Random) -> None:
    """Stage Two, where THE TOASTER FROM OUTER SPACE is being filmed: a city
    you could step over, if it were not for the skyscrapers."""
    # the cloth round it: a sunset in stripes, with the green left for later
    for k, c in enumerate(SUNSET):
        top = C0 if k == 0 else C0 - 1.9 * k
        bot = C0 - 1.9 * (k + 1) if k < 5 else 0.0
        coat(b, CITY, bot, top, c, "nes")
    coat(b, CITY, 0.0, C0, "#3ad860", "w")
    ceiling(b, CITY, C0, "#5a3a9a", "#3a2a6a", "z", 12.0, 0.6)
    ly = Layer(b, 0.0)
    blocks = [(72.0, 94.0, 15.4, 27.6), (106.0, 124.0, 15.4, 27.6), (136.0, 149.6, 15.4, 27.6), (72.0, 94.0, 40.4, 54.4), (100.0, 124.0, 40.4, 54.4),
              (136.0, 149.6, 40.4, 54.4)]
    for x0, x1, z0, z1 in blocks:
        ly.lay(rect(x0, x1, z0, z1), F + 0.3, "#c8c0d0", studs=True)
    for z in (29.4, 38.4):
        for i in range(20):
            ly.lay(rect(69.0 + i * 4.0, 71.0 + i * 4.0, z - 0.1, z + 0.1), F + 0.02, WHITE, collide=False)
    for i in range(20):
        ly.lay(rect(68.6 + i * 4.0, 70.6 + i * 4.0, 33.8, 34.2), F + 0.02, YELLOW, collide=False)
    ly.lay(CITY, F, "#4a4668")
    y = F + 0.3
    tall = [(0, 1, 11.0), (1, 0, 9.0), (3, 2, 7.6), (4, 3, 11.6), (2, 1, 8.2), (5, 1, 10.0)]
    for n, (x0, x1, z0, z1) in enumerate(blocks):
        nx, nz = max(2, int((x1 - x0) // 5.4)), 2
        for i in range(nx):
            for j in range(nz):
                cx, cz = x0 + (x1 - x0) * (i + 0.5) / nx, z0 + (z1 - z0) * (j + 0.5) / nz
                w, d = rng.uniform(3.2, 4.4), rng.uniform(3.6, 5.0)
                if (n + i * 2 + j * 3) % 7 == 3:              # a park, a pocket to be a prop in
                    b.box([cx, y + 0.1, cz], [w + 0.6, 0.2, d + 0.6], GRASS, studs=True)
                    b.cyl([cx + 1.4, y + 0.7, cz - 1.6], [0.3, 1.0, 0.3], WALNUT)
                    b.sphere([cx + 1.4, y + 1.7, cz - 1.6], [1.4, 1.4, 1.4], LEAF, collide=False)
                    continue
                h = rng.uniform(2.6, 6.0)
                for bn, bi, bh in tall:
                    if bn == n and bi == i and j == (n % 2):
                        h = bh
                c = rng.choice(["#e88a5a", "#8a7ac8", "#5aa8b8", "#d85a7a", "#e8c86a", "#7a9ad8"])
                dec = "gs_brickets" if h < 4.2 else "gs_windows"
                b.box([cx, y + h / 2.0, cz], [w, h, d], c, decal=dec).update({"dw": 1})
                b.box([cx, y + h + 0.12, cz], [w + 0.3, 0.24, d + 0.3], ("#5a3a6a", "#3a5a7a", BROWN)[(i + j) % 3])
                if h > 7.0:
                    b.box([cx, y + h + 1.2, cz], [w * 0.6, 2.0, d * 0.6], c, decal="gs_windows").update({"dw": 1})
                    b.box([cx, y + h + 3.0, cz], [0.3, 1.8, 0.3], CHROME, material="metal")
                    b.box([cx, y + h + 4.0, cz], [0.4, 0.4, 0.4], RED, collide=False, material="neon")
                elif (i + j) % 2:
                    b.cyl([cx - w * 0.2, y + h + 0.8, cz], [1.2, 1.1, 1.2], WALNUT)
                else:
                    b.wedge([cx, y + h + 0.7, cz], [w * 0.9, 1.0, d * 0.9], RED)
    # the bridge over the boulevard, its deck above anybody's head
    for z in (28.6, 39.4):
        for x in (96.6, 98.4 + 1.0):
            b.box([x, F + 6.6, z], [0.9, 13.2, 0.9], "#d8402a")
        for yy in (9.6, 12.8):
            b.box([98.0, F + yy, z], [3.7, 0.6, 0.7], "#d8402a")
    b.box([98.0, F + 9.0, 34.0], [3.4, 0.5, 11.6], "#4a4668")
    for x in (96.5, 99.5):
        b.box([x, F + 9.6, 34.0], [0.24, 0.7, 11.6], "#d8402a")
    rig(b, "gs_city", 98.0, F, 34.0, lanes_xz=[[69.0, 31.6], [149.0, 31.6], [149.0, 36.4], [69.0, 36.4]], bridge=F + 9.25,
        loop_xz=[[70.0, 14.4], [95.4, 14.4], [95.4, 28.4], [70.0, 28.4]])
    rig(b, "gs_monster", 112.0, F + 9.4, 34.0, rail_xz=[[104.0, 34.0], [140.0, 34.0]], top=C0)
    # how it is done: the camera on its rails, the lamps, the strings
    for x in (68.4, 71.0):
        b.box([x, F + 0.1, 48.0], [0.2, 0.2, 12.0], CHROME, collide=False, material="metal")
    b.box([122.0, C0 - 0.5, 34.0], [44.0, 0.4, 0.6], STEEL, material="metal")
    for i in range(5):
        lamp_can(b, 74.0 + i * 17.0, C0, 22.0, ("#ffd0e8", "#d8f4ff")[i % 2])
        lamp_can(b, 74.0 + i * 17.0, C0, 47.0, ("#d8f4ff", "#ffe0a8")[i % 2])
    sign(b, 67.0 + PAINT, 12.6, 20.0, 9.0, 2.0, "QUIET! TINY PEOPLE", "x+", RED, WHITE, depth=0.3)
    put(b, [(69.8, 45.0, "studio_camera", 1), (69.0, 24.0, "studio_camera", 1), (69.4, 18.0, "directors_chair", 1), (68.8, 53.6, "clapperboard", 1), (102.0, 53.4, "chrome_toaster", 2, 0.3),
            (100.0, 15.0, "floor_spot"), (130.0, 16.0, "card_rocket"), (149.0, 31.0, "chrome_toaster", 3), (126.4, 33.6, "pedal_car", 1), (81.6, 34.0, "toy_car", 1), (145.6, 37.6, "toy_robot", 3),
            (133.0, 43.0, "space_tv"), (103.6, 25.6, "monster_head"), (126.0, 25.0, "toy_rocket"), (134.0, 53.0, "film_cans"), (149.0, 38.6, "ufo_lamp")], F)


# ================================================================ the computer
def computer(b: ArenaArea) -> None:
    """The machine that knows the answers, all of them, but not the questions."""
    bands(b, COMPUTER, 0.0, C0, [(2.0, "#c8d8dc"), (99.0, "#e8f2f0")])
    ly = Layer(b, 0.0)
    deck = rect(75.0, 105.0, 60.0, 80.0)
    ly.lay(rect(76.0, 104.0, 61.0, 79.0), F + 1.2, "#2ab8ac")
    ly.lay(deck, F + 1.2, WHITE)
    ly.lay(rect(73.6, 106.4, 58.6, 81.4), F + 0.6, "#ffb43a", studs=True)
    ly.lay(COMPUTER, F, "#a8bcc4", studs=True)
    tiled(b, rect(76.0, 104.0, 61.0, 79.0), F + 1.2, "#2ab8ac", "tiles", 7.0)
    ceiling(b, COMPUTER, C0, "#9af0ea", "#ffffff", "z", 6.8, 0.4)
    # the answer machine, all along the north wall
    b.box([87.4, F + 6.6, 58.0], [30.0, 13.2, 2.0], "#3a4a5a")
    b.box([87.4, F + 9.4, 59.03], [27.0, 5.0, 0.06], BLACK, collide=False)
    rig(b, "gs_answers", 87.4, F + 9.4, 59.1, w=26.0, h=4.6)
    sign(b, 87.4, F + 12.9, 59.0, 24.0, 1.5, "THE ANSWER MACHINE", "z+", ORANGE, WHITE, depth=0.2)
    for i in range(5):
        b.box([76.4 + i * 5.5, F + 4.4, 59.04], [4.6, 3.6, 0.08], WHITE, collide=False, decal="gs_dials")
    # tape units
    for k, x in enumerate((78.4, 83.0, 87.6, 92.2, 96.8, 101.4)):
        stamp(b, [B(0.0, 0.0, 0.0, 4.0, 8.4, 2.6, (ORANGE, "#e8ecf0")[k % 2]), B(0.0, 0.5, 1.3, 3.4, 7.4, 0.06, WHITE, dec="gs_tape")], x, 77.4, F + 1.2, 2)
        rig(b, "gs_reels", x, F + 7.4, 75.98, yaw=math.pi, w=1.7, r=0.72, seed=k)
    # the operators' desk, the card punch, a mile of paper
    stamp(b, [B(0.0, 0.0, 0.0, 9.0, 2.7, 3.0, "#e8ecf0"), B(0.0, 2.7, -0.8, 9.0, 1.4, 1.4, ORANGE), B(0.0, 2.7, 0.9, 8.4, 0.12, 1.0, BLACK),
              B(0.0, 3.0, -0.08, 8.4, 1.0, 0.05, WHITE, dec="gs_dials")], 88.0, 68.4, F + 1.2, 2)
    rig(b, "gs_operator", 88.0, F + 1.2, 65.0)
    stamp(b, [B(0.0, 0.0, 0.0, 3.4, 3.6, 2.6, TEAL), B(0.0, 3.6, -0.4, 2.8, 0.8, 1.6, WHITE), B(0.0, 2.0, 1.35, 2.2, 0.2, 0.2, BLACK)], 78.6, 65.0, F + 1.2, 1)
    rig(b, "gs_cards", 80.4, F + 3.4, 65.0, yaw=math.pi / 2.0)
    for i, (x, z, w, d) in enumerate(((96.0, 65.4, 1.6, 7.0), (97.4, 68.6, 6.0, 1.6), (100.0, 70.6, 1.6, 5.4))):
        b.box([x, F + 1.24 + i * 0.012, z], [w, 0.06, d], WHITE, collide=False, decal="ticker")
    stamp(b, [B(0.0, 0.0, 0.0, 3.6, 3.4, 3.0, "#e8ecf0"), B(0.0, 3.4, 0.2, 3.2, 0.6, 2.0, "#3a4a5a")], 96.0, 63.0, F + 1.2)
    for x in (80.0, 91.0, 102.0):
        lightbar(b, x, C0, 66.0, 6.0, 5.0, "#e8f8ff")
    sign(b, 67.0 + PAINT, 11.6, 77.0, 7.0, 3.0, "DO NOT ASK IT WHY", "x+", TEAL, WHITE, depth=0.3)
    put(b, [(69.0, 60.0, "encyclopaedias", 1), (69.0, 80.4, "encyclopaedias", 1), (70.0, 76.6, "water_cooler", 1), (106.6, 60.6, "potted_plant"), (70.6, 58.8, "film_cans"), (106.4, 80.6, "fire_extinguisher")], F)
    put(b, [(103.0, 64.0, "chrome_bot", 3), (84.6, 63.0, "directors_chair", 0), (101.6, 73.0, "fibre_lamp"), (77.6, 72.6, "space_tv", 1), (93.0, 72.6, "bin")], F + 1.2)


# ================================================================ Mister Corners & friends
def puppets(b: ArenaArea) -> None:
    """The programme for the smallest: a booth with a dog and a crocodile in
    it, bricks taller than the presenter, a round window and an arched one."""
    bands(b, PUPPETS, 0.0, C0, [(4.0, "#ff5a4a"), (4.6, WHITE), (99.0, "#58c8f0")])
    ly = Layer(b, 0.0)
    for k, (r, c) in enumerate(((3.0, YELLOW), (6.0, "#ff5a4a"), (9.0, "#4ab8f0"), (12.0, LIME))):
        ly.lay(rect(129.0 - r, 129.0 + r, 69.5 - r, 69.5 + r), F, c, studs=True)
    ly.lay(PUPPETS, F, "#ffb43a", studs=True)
    ceiling(b, PUPPETS, C0, "#8ae0ff", WHITE, "x", 6.4, 0.4)
    # the shapes on the wall: which window will it be today?
    for x, kind in ((114.0, "square"), (120.0, "round"), (140.0, "arch"), (146.4, "square")):
        c = {"square": "#ff5a4a", "round": YELLOW, "arch": LIME}[kind]
        if kind == "round":
            bullseye(b, x, 9.4, 57.0, "z+", (2.6, 2.0), (c, "#bfe8ff"))
        else:
            on_wall(b, "x", 57.0, 1, x, 9.4, 4.8, 5.0, c)
            on_wall(b, "x", 57.0, 1, x, 9.4, 3.8, 4.0, "#bfe8ff", lift=0.13)
            if kind == "arch":
                b.cyl([x, 11.9, 57.0 + 0.09], [4.8, 0.08, 4.8], c, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        on_wall(b, "x", 57.0, 1, x, 9.4, 0.3, 4.4 if kind != "round" else 4.0, WHITE, lift=0.24)
        on_wall(b, "x", 57.0, 1, x, 9.4, 4.4 if kind != "round" else 4.0, 0.3, WHITE, lift=0.24)
    for k, c in enumerate(("#ff5a4a", ORANGE, YELLOW, LIME, "#4ab8f0", PURPLE)):
        d = 24.0 - k * 2.6
        b.add("rainbowarc", [XE - 0.35 - 0.05 * k, 5.4 + d * 0.25, 69.5], [d, d * 0.5, 0.3], c, r=[0.0, -math.pi / 2.0, 0.0], collide=False)
    # the booth
    bx, bz = 144.0, 69.5
    stamp(b, [B(0.0, 0.0, 1.8, 12.0, 4.2, 1.0, "#ff5a4a"), B(-5.4, 4.2, 1.8, 1.2, 5.0, 1.0, "#ff5a4a"), B(5.4, 4.2, 1.8, 1.2, 5.0, 1.0, "#ff5a4a"),
              B(0.0, 9.2, 1.8, 12.0, 2.0, 1.2, YELLOW), B(-5.6, 0.0, -0.6, 0.8, 9.2, 3.8, "#ff5a4a"), B(5.6, 0.0, -0.6, 0.8, 9.2, 3.8, "#ff5a4a"),
              B(0.0, 4.2, 2.5, 10.0, 0.4, 1.4, WHITE), B(0.0, 9.4, 2.42, 10.6, 1.6, 0.06, YELLOW, dec=sign_decal("MISTER CORNERS", YELLOW, "#c8281e", 6.6)),
              B(0.0, 1.0, 2.32, 8.0, 2.4, 0.06, WHITE, dec="gs_spots")], bx, bz, F, 3)
    rig(b, "gs_puppets", bx - 1.0, F + 4.4, bz, yaw=-math.pi / 2.0)
    # big bricks, a step at a time up to the top one
    for x, z, h, s, t, c in ((112.0, 60.6, 0.0, 4.4, "A", "#ff5a4a"), (116.6, 60.4, 0.0, 3.6, "B", "#4ab8f0"), (120.4, 60.0, 0.0, 2.0, "C", LIME), (112.2, 60.6, 4.4, 3.4, "5", YELLOW),
                             (112.4, 80.0, 0.0, 4.0, "?", PURPLE), (117.0, 80.4, 0.0, 2.6, "!", ORANGE)):
        b.box([x, F + h + s / 2.0, z], [s, s, s], c, decal=sign_decal(t, c, WHITE, 1.0)).update({"dw": 1})
    # benches in three colours, daisies taller than you
    for k, x in enumerate((121.0, 124.6)):
        for z in (64.6, 74.4):
            stamp(b, [B(0.0, 0.0, 0.0, 6.4, 1.2, 1.8, (YELLOW, "#4ab8f0")[k])], x, z, F, 1)
    for x, z, h, c in ((111.0, 64.8 - 0.4, 8.6, MAGENTA), (148.0, 59.4, 9.6, ORANGE), (148.6, 80.4, 8.0, WHITE), (139.0, 80.6, 7.0, MAGENTA)):
        b.box([x, F + h / 2.0, z], [0.5, h, 0.5], LEAF)
        b.add("disc", [x, F + h, z + 0.3], [3.6, 3.6, 0.4], c, collide=False)
        b.add("disc", [x, F + h, z + 0.52], [1.5, 1.5, 0.3], YELLOW, collide=False)
        b.box([x + 0.9, F + h * 0.4, z], [1.6, 0.3, 0.7], LEAF, collide=False)
    for x in (118.0, 134.0):
        for z in (64.0, 76.0):
            globe(b, x, C0, z, 2.4, (YELLOW, "#ffb0c8")[(int(x) + int(z)) % 2], 2.6, cap=WHITE)
    put(b, [(124.0, 80.4, "studio_camera", 1), (120.0, 69.6, "bouncy_hopper"), (111.6, 77.0 + 0.2, "teddy_bear", 1), (136.0, 60.4, "cuddly_donkey", 0),
            (131.6, 63.0, "toy_drum"), (127.0, 76.6, "jack_in_box", 3), (147.8, 63.6 - 1.6, "rocking_horse", 3), (142.4, 80.2, "toy_block"), (144.8, 80.4, "toy_block_b"), (118.0, 65.0, "plush_dino", 1),
            (137.6, 77.0, "cue_cards", 3), (149.0, 74.0 + 2.6, "ball_chest", 3), (123.4, 59.6, "xylophone"), (133.0, 80.6, "spinning_top")], F)


# ================================================================ all of it
def furnish(b: ArenaArea, rng: random.Random) -> None:
    stage_one(b)
    foyer(b)
    kitchen(b)
    weather(b)
    noise(b)
    corridor(b)
    canteen(b)
    servery(b)
    city(b, rng)
    computer(b)
    puppets(b)
