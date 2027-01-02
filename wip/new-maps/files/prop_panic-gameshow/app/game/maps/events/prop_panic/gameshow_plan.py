"""The plan of Prize Studio 5 and the tools its rooms are drawn with: the
palette, every wall with its doors and windows, the paint that knows where
they are, the big 1970s stripes and bullseyes, and the shell of the cable
ducts.  The place itself is gameshow.py, its rooms gameshow_rooms.py.
"""
from __future__ import annotations

import math
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from ..kit import carve, rect, slab
from .rooms import PAINT, paint

Rect = Tuple[float, float, float, float]

# ---------------------------------------------------------------- palette
ORANGE = "#f27a1a"
TANGERINE = "#ff9c30"
GOLD = "#f4bc30"
YELLOW = "#ffd84a"
BROWN = "#6c3a1c"
CHOC = "#4a2612"
WALNUT = "#8a5228"
CREAM = "#fbeccc"
SAND = "#eccf9a"
TEAL = "#14a498"
AQUA = "#46d4ca"
PURPLE = "#7a3ac4"
PLUM = "#4a2078"
AUBERGINE = "#34164e"
MAGENTA = "#de3a94"
PINK = "#f88cbc"
LIME = "#a8cc30"
LEAF = "#46a83c"
GRASS = "#58b845"
RED = "#e2362a"
SKY = "#5ac0f0"
WHITE = "#fdfaf2"
CHROME = "#dfe4ea"
STEEL = "#8c949e"
DARK = "#2a2830"
BLACK = "#1c1a20"
PLY = "#dcb47a"
CARD = "#c89c64"
BULB = "#fff2b8"
SUNSET = ("#6a2a92", "#a8348e", "#de4478", "#f4683a", "#fb9434", "#ffc44a")     # top to bottom

# ---------------------------------------------------------------- levels
F = 0.3                     # a ground-floor room's floor
C0, D1 = 15.2, 16.0         # its ceiling, and the floor upstairs
C1, TOP1 = 31.2, 32.0       # the ceiling upstairs, the wings' roofs
C2, TOP2 = 39.2, 40.0       # Stage One's and the dock's ceiling and roof
UB, UC = -13.0, -1.2        # the cable ducts' floor and ceiling
WALK = 28.0                 # the lighting catwalks
STAGE, DAIS = 3.2, 4.8      # the stage, and the step the Wheel stands on
PLAZA_Y = -3.2

# ---------------------------------------------------------------- the plan
HALF = (160.0, 140.0)
HX, HZ = HALF
T, P = 1.2, 1.0                                   # outer and inner walls
XW, WE, SW, SE, EW, XE = -90.8, -56.0, -55.0, 55.0, 56.0, 150.8     # faces of the walls, west to east
ZN, ZD, ZS, RT, FN, FS = -130.8, -50.0, -49.0, 52.0, 53.0, 82.8     # ... and north to south
STAGE_ONE = rect(SW, SE, ZS, RT)
FOYER = rect(SW, SE, FN, FS)
DOCK = rect(XW, SE, ZN, ZD)
WAREHOUSE = rect(EW, XE, ZN, -37.0)
KITCHEN = rect(XW, WE, ZS, 2.0)
WEATHER = rect(XW, WE, 3.0, 52.0)
NOISE = rect(XW, WE, FN, FS)
CORRIDOR = rect(EW, 66.0, -36.0, FS)
CANTEEN = rect(67.0, 118.0, -36.0, 12.0)
SERVERY = rect(119.0, XE, -36.0, 12.0)
CITY = rect(67.0, XE, 13.0, 56.0)
COMPUTER = rect(67.0, 108.0, 57.0, FS)
PUPPETS = rect(109.0, XE, 57.0, FS)
# upstairs
REHEARSAL = rect(XW, WE, ZS, 2.0)
COSTUMES = rect(XW, WE, 3.0, 52.0)
GREEN = rect(XW, WE, FN, FS)
CONTROL = rect(EW, 98.0, -36.0, 8.0)
MAKEUP = rect(EW, 98.0, 9.0, 56.0)
HALL = rect(99.0, 107.0, -36.0, 56.0)
STAR = rect(108.0, XE, -36.0, -4.0)
TWINS = rect(108.0, XE, -3.0, 26.0)
NOBODY = rect(108.0, XE, 27.0, 56.0)
MEZZ = rect(EW, XE, ZD, -37.0)
SUNDECK = rect(EW, XE + T, 57.0, FS + T)
FOYER_VOID = [rect(-48.0, 48.0, 74.6, FS), rect(-20.0, 20.0, 62.0, 74.6)]
# outside
PLAZA = rect(-44.0, 44.0, 104.0, 134.0)
CUSTARD = rect(-150.0, -106.0, -38.0, -8.0)
MOAT = rect(-39.0, 2.0, -84.0, -77.0)
JUNGLE_POOL = rect(24.0, 44.0, -96.0, -82.0)
# the cable ducts (what they enclose), and where they are open to the air
CRATER = rect(-86.0, -66.0, -118.0, -98.0)
DUCTS: List[Rect] = [
    rect(-76.0, -66.0, -98.0, 70.0), CRATER,                             # the west duct, up the moon crater
    rect(-66.0, 100.0, -34.0, -24.0), rect(-24.0, 24.0, -50.0, -34.0),   # under the stage: the trap room
    rect(-50.0, -20.0, -56.0, -50.0),                                    # the backstage stair
    rect(90.0, 100.0, -108.0, 112.0),                                    # the east duct, a stair at both ends
    rect(-66.0, 90.0, 60.0, 70.0), rect(-20.0, 20.0, 54.0, 60.0), rect(-20.0, 20.0, 70.0, 82.0),
    rect(-44.0, -32.0, 70.0, 82.0),                                      # the 1974 booth
    rect(26.0, 34.0, 70.0, 104.0),                                       # the plaza's grotto stair
]
WELLS: List[Rect] = [CRATER, rect(-50.0, -30.0, -56.0, -50.0), rect(90.0, 100.0, -108.0, -88.0),
                     rect(90.0, 100.0, 92.0, 112.0), rect(26.0, 34.0, 84.0, 104.0)]


# ================================================================ the walls
WALLS: List[Dict[str, Any]] = []


def _w(axis: str, at: float, lo: float, hi: float, y0: float, y1: float, doors: Sequence[Sequence[float]] = (),
       wins: Sequence[Tuple[float, float, float, float]] = (), colour: str = CREAM, t: float = P, out: int = 0,
       frame: str = GOLD) -> None:
    """A wall: ``doors`` are (start, end, top) from its foot, or (start, end,
    bottom, top); ``out`` is the side the open air is on."""
    holes = [(d[0], d[1], y0, d[2]) if len(d) == 3 else tuple(d) for d in doors]
    WALLS.append({"axis": axis, "at": at, "t": t, "lo": lo, "hi": hi, "y0": y0, "y1": y1, "doors": holes,
                  "wins": list(wins), "colour": colour, "out": out, "frame": frame})


def plan() -> None:
    if WALLS:
        return
    # ---- the outer walls
    _w("z", -91.4, -132.0, ZD, 0.0, TOP2, doors=[(-73.0, -60.0, 12.6)], t=T, out=-1)
    _w("z", -91.4, ZD, 84.0, 0.0, D1, doors=[(-26.0, -18.0, 10.3), (20.0, 34.0, 12.6)],
       wins=[(58.0, 66.0, 4.0, 11.0), (70.0, 78.0, 4.0, 11.0)], t=T, out=-1)
    _w("z", -91.4, ZD, 84.0, D1, TOP1, doors=[(24.0, 32.0, D1 + 10.0)],
       wins=[(-44.0, -34.0, D1 + 3.0, D1 + 12.0), (-28.0, -18.0, D1 + 3.0, D1 + 12.0), (-12.0, -2.0, D1 + 3.0, D1 + 12.0),
             (8.0, 18.0, D1 + 5.0, D1 + 12.0), (38.0, 48.0, D1 + 5.0, D1 + 12.0), (58.0, 66.0, D1 + 3.0, D1 + 12.0),
             (70.0, 78.0, D1 + 3.0, D1 + 12.0)], t=T, out=-1)
    _w("x", -131.4, XW, SE, 0.0, TOP2, t=T, out=-1)
    _w("x", -131.4, EW, XE, 0.0, TOP1, doors=[(110.0, 118.0, 10.3)],
       wins=[(62.0, 74.0, 20.0, 27.0), (82.0, 94.0, 20.0, 27.0), (102.0, 114.0, 20.0, 27.0), (122.0, 134.0, 20.0, 27.0)],
       t=T, out=-1)
    _w("x", -131.4, SE, EW, 0.0, TOP2, t=T, out=-1)
    _w("z", 151.4, -132.0, 84.0, 0.0, D1, doors=[(-104.0, -90.0, 12.6), (-20.0, -12.0, 10.3)],
       wins=[(-30.0, -24.0, 5.0, 11.0), (-6.0, 4.0, 5.0, 11.0), (62.0, 70.0, 4.0, 11.0), (72.0, 80.0, 4.0, 11.0)], t=T, out=1)
    _w("z", 151.4, -132.0, 57.0, D1, TOP1,
       wins=[(-124.0, -112.0, 20.0, 27.0), (-104.0, -92.0, 20.0, 27.0), (-84.0, -72.0, 20.0, 27.0), (-30.0, -14.0, D1 + 3.0, D1 + 12.0),
             (4.0, 18.0, D1 + 3.0, D1 + 12.0), (38.0, 42.0, D1 + 5.0, D1 + 9.0)], t=T, out=1)
    _w("x", 83.4, XW, -56.0, 0.0, D1, doors=[(-80.0, -72.0, 10.3)], wins=[(-68.0, -60.0, 4.0, 11.0)], t=T, out=1)
    _w("x", 83.4, XW, -56.0, D1, TOP1, wins=[(-86.0, -76.0, D1 + 3.0, D1 + 12.0), (-70.0, -60.0, D1 + 3.0, D1 + 12.0)], t=T, out=1)
    _w("x", 83.4, -56.0, 56.0, 0.0, TOP1, doors=[(-20.0, -12.0, 10.6), (-4.0, 4.0, 10.6), (12.0, 20.0, 10.6)],
       wins=[(-52.0, -42.0, 3.0, 28.0), (-38.0, -26.0, 3.0, 28.0), (26.0, 38.0, 3.0, 28.0), (42.0, 52.0, 3.0, 28.0),
             (-20.0, -12.0, 13.0, 28.0), (-4.0, 4.0, 13.0, 28.0), (12.0, 20.0, 13.0, 28.0)], t=T, out=1)
    _w("x", 83.4, 56.0, XE, 0.0, D1, doors=[(126.0, 134.0, 10.3)],
       wins=[(60.0, 65.0, 4.0, 11.0), (70.0, 80.0, 4.0, 11.0), (92.0, 104.0, 4.0, 11.0), (112.0, 122.0, 4.0, 11.0), (138.0, 148.0, 4.0, 11.0)],
       t=T, out=1)
    _w("x", 56.5, EW, XE, D1, TOP1, doors=[(99.0, 107.0, D1 + 10.0)],
       wins=[(62.0, 74.0, D1 + 3.0, D1 + 12.0), (80.0, 92.0, D1 + 3.0, D1 + 12.0), (116.0, 122.0, D1 + 5.0, D1 + 9.0),
             (134.0, 140.0, D1 + 5.0, D1 + 9.0)], out=1)
    # ---- round Stage One
    _w("z", -55.5, ZS, FS, 0.0, D1, doors=[(-12.0, -4.0, 10.3), (62.0, 70.0, 10.3)])
    _w("z", -55.5, ZS, FS, D1, TOP1, doors=[(64.0, 72.0, D1 + 10.0)])
    _w("z", -55.5, ZS, 52.5, TOP1, TOP2, out=-1)
    _w("z", 55.5, ZN, ZD, 0.0, D1, doors=[(-73.0, -60.0, 12.6)])
    _w("z", 55.5, ZN, ZD, D1, TOP1, doors=[(-62.0, -56.0, D1 + 10.0)])
    _w("z", 55.5, ZN, 52.5, TOP1, TOP2, out=1)
    _w("z", 55.5, ZD, FS, 0.0, D1, doors=[(-12.0, -4.0, 10.3), (62.0, 70.0, 10.3)])
    _w("z", 55.5, ZD, FS, D1, TOP1, doors=[(64.0, 72.0, D1 + 10.0)], wins=[(-32.0, 4.0, D1 + 6.4, D1 + 13.6)])
    _w("x", -49.5, XW, -55.0, 0.0, D1, doors=[(-82.0, -70.0, 12.3)])
    _w("x", -49.5, XW, -55.0, D1, TOP2, doors=[(-65.0, -57.0, D1 + 10.0)])
    _w("x", -49.5, -55.0, SE, 0.0, D1, doors=[(-26.5, -18.5, STAGE, 14.6), (18.5, 26.5, STAGE, 14.6)])
    _w("x", -49.5, -55.0, SE, D1, TOP2, doors=[(-54.6, -49.0, D1 + 10.0), (49.0, 54.6, D1 + 10.0)])
    _w("x", 52.5, SW, SE, 0.0, D1, doors=[(-38.0, -30.0, 9.3), (30.0, 38.0, 9.3)])
    _w("x", 52.5, SW, SE, D1, TOP1, doors=[(-18.0, -8.0, D1 + 11.0), (8.0, 18.0, D1 + 11.0)])
    _w("x", 52.5, -56.0, 56.0, TOP1, TOP2, out=1)
    # ---- the west wing
    _w("x", 2.5, XW, WE, 0.0, D1, doors=[(-78.0, -68.0, 10.3)])
    _w("x", 52.5, XW, WE, 0.0, D1, doors=[(-78.0, -70.0, 10.3)])
    _w("x", 2.5, XW, WE, D1, TOP1, doors=[(-78.0, -70.0, D1 + 10.0)])
    _w("x", 52.5, XW, WE, D1, TOP1, doors=[(-78.0, -70.0, D1 + 10.0)])
    # ---- the east wing
    _w("x", -36.5, EW, XE, 0.0, D1, doors=[(57.0, 65.0, 10.3), (130.0, 138.0, 10.3)])
    _w("x", -36.5, EW, XE, D1, TOP1, doors=[(99.0, 107.0, D1 + 10.0)])
    _w("z", 66.5, -36.0, FS, 0.0, D1, doors=[(-10.0, -2.0, 10.3), (28.0, 40.0, 12.3), (64.0, 72.0, 10.3)])
    _w("x", 12.5, 67.0, XE, 0.0, D1, doors=[(96.0, 104.0, 10.3)])
    _w("x", 56.5, 67.0, XE, 0.0, D1, doors=[(126.0, 134.0, 10.3)])
    _w("z", 118.5, -36.0, 12.0, 0.0, D1, doors=[(-2.0, 6.0, 10.3)], wins=[(-30.0, -8.0, 3.5, 9.5)])
    _w("z", 108.5, 57.0, FS, 0.0, D1, doors=[(66.0, 74.0, 10.3)])
    _w("z", 98.5, -36.0, 56.0, D1, TOP1, doors=[(-18.0, -10.0, D1 + 10.0), (24.0, 32.0, D1 + 10.0)])
    _w("z", 107.5, -36.0, 56.0, D1, TOP1, doors=[(-24.0, -16.0, D1 + 10.0), (8.0, 16.0, D1 + 10.0), (38.0, 46.0, D1 + 10.0)])
    _w("x", 8.5, EW, 98.0, D1, TOP1, doors=[(84.0, 92.0, D1 + 10.0)])
    _w("x", -3.5, 108.0, XE, D1, TOP1)
    _w("x", 26.5, 108.0, XE, D1, TOP1)


def wall_holes(axis: str, face: float, lo: float, hi: float, y0: float, y1: float) -> List[Tuple[float, float, float, float]]:
    """The doors and windows of whichever walls have a face at ``face`` (a
    door's a little bigger, for its trim), cut to this stretch."""
    out = []
    for w in WALLS:
        if w["axis"] != axis or min(abs(w["at"] - w["t"] / 2.0 - face), abs(w["at"] + w["t"] / 2.0 - face)) > 0.02:
            continue
        if w["hi"] <= lo or w["lo"] >= hi or w["y1"] <= y0 or w["y0"] >= y1:
            continue
        for a, c, bottom, top in w["doors"]:
            out.append((a - 0.5, c + 0.5, bottom - (0.6 if bottom <= w["y0"] + 0.01 else 0.0), top + 0.5))
        out.extend((a - 0.5, c + 0.5, sill - 0.5, top + 0.5) for a, c, sill, top in w["wins"])
    return [(a, c, max(bot, y0 - 1.0), min(top, y1)) for a, c, bot, top in out if top > y0 + 0.01 and bot < y1 - 0.01]


def coat(b, inner: Rect, y0: float, y1: float, colour: str, sides: str = "wens", extra: Sequence[Tuple] = ()) -> None:
    """Paint a room's walls (w e n s), every door and window left open;
    ``extra`` holes are (side, start, end, bottom, top)."""
    x0, x1, z0, z1 = inner

    def holes(side: str, axis: str, face: float, lo: float, hi: float):
        return wall_holes(axis, face, lo, hi, y0, y1) + [h[1:] for h in extra if h[0] == side]

    if "w" in sides:
        paint(b, "z", x0, 1, z0, z1, y0, y1, colour, holes("w", "z", x0, z0, z1))
    if "e" in sides:
        paint(b, "z", x1, -1, z0, z1, y0, y1, colour, holes("e", "z", x1, z0, z1))
    if "n" in sides:
        paint(b, "x", z0, 1, x0 + PAINT, x1 - PAINT, y0, y1, colour, holes("n", "x", z0, x0, x1))
    if "s" in sides:
        paint(b, "x", z1, -1, x0 + PAINT, x1 - PAINT, y0, y1, colour, holes("s", "x", z1, x0, x1))


def bands(b, inner: Rect, y0: float, y1: float, layers: Sequence[Tuple[float, str]], sides: str = "wens",
          extra: Sequence[Tuple] = ()) -> None:
    """A room painted in bands from the floor up: (height each ends at,
    colour); the last goes on to the ceiling."""
    y = y0
    for k, (end, colour) in enumerate(layers):
        top = y1 if k == len(layers) - 1 else min(y1, end)
        if top > y + 0.01:
            coat(b, inner, y, top, colour, sides, extra)
        y = top


# ================================================================ the style
def on_wall(b, axis: str, face: float, facing: int, u: float, v: float, w: float, h: float, colour: str, lift: float = PAINT,
            thick: float = 0.06, material: str = "", decal: str = "") -> None:
    """A flat rectangle on a wall face: centre (u along it, v up), ``lift``
    proud of it at the back."""
    at = face + facing * (lift + thick / 2.0)
    if axis == "z":
        if decal:
            b.box([at, v, u], [w, h, thick], colour, r=[0.0, facing * math.pi / 2.0, 0.0], collide=False, material=material, decal=decal)
        else:
            b.box([at, v, u], [thick, h, w], colour, collide=False, material=material)
    elif decal:
        b.box([u, v, at], [w, h, thick], colour, r=[0.0, 0.0 if facing > 0 else math.pi, 0.0], collide=False, material=material, decal=decal)
    else:
        b.box([u, v, at], [w, h, thick], colour, collide=False, material=material)


def stripes(b, axis: str, face: float, facing: int, path: Sequence[Tuple[float, float]], colours: Sequence[str], w: float,
            lift: float = PAINT, thick: float = 0.06, material: str = "") -> None:
    """The 1970s in one function: parallel stripes ``w`` wide running along a
    wall, turning square corners together.  ``path`` is (along, up) points,
    each leg level or upright."""
    n = len(colours)
    legs = []
    for (u0, v0), (u1, v1) in zip(path, path[1:]):
        legs.append((math.copysign(1.0, u1 - u0) if abs(u1 - u0) > 1e-6 else 0.0,
                     math.copysign(1.0, v1 - v0) if abs(v1 - v0) > 1e-6 else 0.0))
    for i, colour in enumerate(colours):
        d = (i - (n - 1) / 2.0) * w
        pts = []
        for j, (u, v) in enumerate(path):
            nx = ny = 0.0
            near = [legs[j - 1]] if j else []
            if j < len(legs):
                near.append(legs[j])
            for du, dv in set(near):
                nx, ny = nx - dv, ny + du
            pts.append((u + nx * d, v + ny * d))
        for j, (du, dv) in enumerate(legs):
            (ua, va), (uc, vc) = pts[j], pts[j + 1]
            first, last = j > 0, j + 1 < len(legs)        # is there a corner at its start, at its end
            low, high = (first, last) if du + dv > 0 else (last, first)
            if du:                                        # a level leg takes the corners
                lo = min(ua, uc) - (w / 2.0 if low else 0.0)
                hi = max(ua, uc) + (w / 2.0 if high else 0.0)
                on_wall(b, axis, face, facing, (lo + hi) / 2.0, va, hi - lo, w, colour, lift, thick, material)
            else:
                lo = min(va, vc) + (w / 2.0 if low else 0.0)
                hi = max(va, vc) - (w / 2.0 if high else 0.0)
                if hi > lo + 1e-3:
                    on_wall(b, axis, face, facing, ua, (lo + hi) / 2.0, w, hi - lo, colour, lift, thick, material)


def bullseye(b, x: float, y: float, z: float, facing: str, radii: Sequence[float], colours: Sequence[str], lift: float = PAINT,
             step: float = 0.07, neon: Sequence[int] = ()) -> None:
    """Circles in circles, flat on a wall (biggest first)."""
    turn = [math.pi / 2.0, 0.0, 0.0] if facing[0] == "z" else [0.0, 0.0, math.pi / 2.0]
    sign = 1.0 if facing[1] == "+" else -1.0
    for k, (r, colour) in enumerate(zip(radii, colours)):
        th = 0.06 + step * k
        at = lift + th / 2.0
        p = [x, y, z + sign * at] if facing[0] == "z" else [x + sign * at, y, z]
        b.cyl(p, [2.0 * r, th, 2.0 * r], colour, r=turn, collide=False, material="neon" if k in neon else "")


def sunburst(b, x: float, y: float, z: float, facing: str, r0: float, r1: float, n: int, w: float, colours: Sequence[str],
             a0: float = 0.0, a1: float = math.tau, lift: float = PAINT, thick: float = 0.1) -> None:
    """Rays round a point, flat on a wall: every one a turned box (paint, as
    far as anybody walking into it is concerned)."""
    sign = 1.0 if facing[1] == "+" else -1.0
    for k in range(n):
        a = a0 + (a1 - a0) * (k + 0.5) / n
        r = (r0 + r1) / 2.0
        du, dv = math.cos(a) * r, math.sin(a) * r
        th = thick + 0.012 * (k % 3)
        if facing[0] == "z":
            b.box([x + du, y + dv, z + sign * (lift + th / 2.0)], [r1 - r0, w, th], colours[k % len(colours)], r=[0.0, 0.0, a],
                  collide=False)
        else:
            b.box([x + sign * (lift + th / 2.0), y + dv, z + du], [th, w, r1 - r0], colours[k % len(colours)], r=[-a, 0.0, 0.0],
                  collide=False)


# ================================================================ the ducts
def disjoint(rects: Iterable[Rect]) -> List[Rect]:
    out: List[Rect] = []
    seen: List[Rect] = []
    for r in rects:
        out.extend(carve(r, seen))
        seen.append(r)
    return out


def grown(r: Rect, by: float) -> Rect:
    return (r[0] - by, r[1] + by, r[2] - by, r[3] + by)


def tunnel_walls(b, rects: Sequence[Rect], y0: float, y1: float, t: float, colour: str,
                 low: Sequence[Tuple[Rect, float]] = ()) -> List[Tuple[str, float, int, float, float]]:
    """Walls round everything ``rects`` enclose between them, standing outside
    it: at an outside corner the wall along x turns it, at an inside one the
    wall along z stops short, so none of them overlap.  ``low``: walls that
    touch a rectangle stop at a height.  Returns the faces, for paint:
    (axis, at, facing, start, end)."""
    xs = sorted({v for r in rects for v in r[:2]})
    zs = sorted({v for r in rects for v in r[2:]})
    cells = {(i, j) for i in range(len(xs) - 1) for j in range(len(zs) - 1)
             if any(r[0] < xs[i] + 0.01 and r[1] > xs[i + 1] - 0.01 and r[2] < zs[j] + 0.01 and r[3] > zs[j + 1] - 0.01 for r in rects)}
    faces = []

    def build(area: Rect) -> None:
        top = y1
        for r, height in low:
            if area[0] < r[1] and area[1] > r[0] and area[2] < r[3] and area[3] > r[2]:
                top = min(top, height)
        slab(b, area, top, top - y0, colour)

    for j, z in enumerate(zs):
        i = 0
        while i < len(xs) - 1:
            side = ((i, j - 1) in cells) - ((i, j) in cells)      # 1: what it encloses is north of the wall
            if not side:
                i += 1
                continue
            k = i
            while k < len(xs) - 1 and ((k, j - 1) in cells) - ((k, j) in cells) == side:
                k += 1
            row = j - 1 if side > 0 else j
            lo = xs[i] - (0.0 if (i - 1, row) in cells else t)
            hi = xs[k] + (0.0 if (k, row) in cells else t)
            build(rect(lo, hi, z, z + side * t))
            faces.append(("x", z, -side, xs[i], xs[k]))
            i = k
    for i, x in enumerate(xs):
        j = 0
        while j < len(zs) - 1:
            side = ((i - 1, j) in cells) - ((i, j) in cells)
            if not side:
                j += 1
                continue
            k = j
            while k < len(zs) - 1 and ((i - 1, k) in cells) - ((i, k) in cells) == side:
                k += 1
            col = i - 1 if side > 0 else i
            lo = zs[j] + (t if (col, j - 1) in cells else 0.0)
            hi = zs[k] - (t if (col, k) in cells else 0.0)
            build(rect(x, x + side * t, lo, hi))
            faces.append(("z", x, -side, zs[j], zs[k]))
            j = k
    return faces
