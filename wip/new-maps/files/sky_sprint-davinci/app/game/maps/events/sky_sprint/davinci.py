"""Leonardo's Skyworks: every flying machine in the old inventor's notebooks
works, and the race goes through the pages -- a morning in Tuscany, from the
workshop on its tower, round a cathedral as high as a hill and up on to the
top of its dome.

The course leaves the **workshop**, crosses the **proving yard** on beams while
a trebuchet's weight swings across them, is thrown up to the **launch tower**
by the catapults, takes hold of a canvas wing and **glides** over the town (by
the straight way, down to the haymakers, or through the bells of the
campanile and up the warm air to the mill's roof); crosses the turning gears
of the **mill** and rides its water-screw up; goes up in an **aerial screw**
to the gears of the **gear bridge**; is shot over the town by the **great
crossbow** at the **figure** in the square and the circle; runs the
**parchment gallery** on steps of ink a quill is only just drawing; and then
the back of the **great bird** itself, between the beats of its wings, to the
scaffold round the **dome** and the lantern on its top.

The twist: **EUREKA!** -- a stroke of genius: the screws, the gears and the
weights run nearly twice as fast, the wings hardly sink at all, and steps of
golden ink draw themselves across the sky.

                                  N (z -)
          gallery <-- the figure <-- (shot) <-- crossbow
         corner            y 88                  y 90   \\  gear bridge
          y 91                                            gears y 85-88
            |                                                \\
          perch  ==== the great bird ====> .-------.        gear tower y 84
          y 95      y 96 -> 109           /  DOME   \\          ^ aerial screws
                                         |  FINISH   |         |
     WORKSHOP -> yard -> launch           \\  y 126  /        pier y 54
       y 44     (beams,   y 62  ~~~~~~~~~~ `-------' ~~~~>     ^ water-screw
                catapults)      the gulf   [bells]  landing -> MILL (gears y 30)
                                                    haymakers -> cistern y 12
                                  S (z +)
"""
from __future__ import annotations

import math
import random
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple, Union

from ..kit import ArenaArea, flight, letters
from ....worlds.area_rules.sky_sprint import davinci as rules  # noqa: F401  (its machines, for the marks laid on them)
from .common import DECK_T, JUMP, WALK, Course

HALF = (232.0, 160.0)
SKY = {"top": "#2f86dc", "horizon": "#ffe6b4", "sun": [-0.46, 0.55, 0.62], "clouds": 0.42, "tint": "#fff0cc"}
AMBIENT = "#e8d4a8"
GROUND = "#8fbf58"
FOG = 980.0

# ------------------------------------------------------------------ palette
PLASTER = "#f6dca0"
OCHRE = "#eeb04c"
ROSE = "#e88c68"
SIENNA = "#c8643a"
STONE = "#e2d2a8"
STONE_D = "#c0aa7e"
STONE_L = "#f2e6c6"
BRICK = "#c8683e"
BRICK_D = "#9c4a2a"
TERRA = "#e2662e"
TERRA_D = "#ba4c22"
TIMBER = "#b0743c"
TIMBER_L = "#d49a56"
TIMBER_M = "#c4864a"
TIMBER_D = "#6e4424"
WALNUT = "#5a3218"
CANVAS = "#fbf0d2"
CANVAS_D = "#e6d2a0"
PARCH = "#f6e4b4"
PARCH_D = "#dcc084"
INK = "#46280f"
SEPIA = "#8a5426"
BRASS = "#e8b03c"
GOLD = "#ffd040"
VERM = "#ee4426"
AZURE = "#3a9ae8"
IRON = "#5a5650"
MARBLE = "#faf6ec"
MARBLE_G = "#4e8a64"
MARBLE_P = "#efb09c"
CYPRESS = "#2c7440"
CYPRESS_L = "#3a8a4a"
OLIVE = "#9ab45a"
GRASS = "#84c24c"
GRASS_D = "#6aa83e"
WHEAT = "#f0cc50"
HAY = "#f2cf58"
HAY_D = "#d8ac38"
EARTH = "#c08a50"
VINE = "#4f9a3c"
WATER = "#4cb8e4"
LAMP = "#ffdf90"

THEME = {
    "deck": TIMBER_L, "trim": VERM, "under": TIMBER_D, "post": TIMBER, "stone_a": TIMBER_L, "stone_b": CANVAS_D,
    "rail": TIMBER, "arch": "#c8402a", "finish": BRASS, "glow": "#ffe8a8", "pad": BRASS, "boost": VERM,
    "belt": TIMBER, "roller": TIMBER_D, "hub": TIMBER_D, "start": "#e8cf98", "gate": "#ffcf5a", "look": "gear",
    "ring": BRASS, "grate": TIMBER_D,
}

# ------------------------------------------------------------------- places
# (the numbers the whole course hangs on; everything is in the map's own
# coordinates: x east, z south, y up)
VALLEY = -72.0                    # the floor of the valley, far below
HILL = 2.5                        # the grass on the two hills the course stands on
DUOMO = (0.0, 8.0)                # the middle of the great dome
DOME_FOOT = 64.0                  # where the dome springs from its drum
DOME_RISE = 58.0
DOME_R = 41.0                     # the dome's apothem at its foot
SHOP_Y = 44.0                     # the workshop's start deck and the yard
LAUNCH_Y = 62.0
LAND_Y = 30.0                     # the landing stage and the gear hall
CIST_Y = 12.0                     # the haymakers' terrace and the cistern under the hall
ROOF_Y = 52.0                     # the mill's roof garden
PIER_Y = 54.0
TOWER_Y = 84.0                    # the gear tower
BOW_Y = 90.0
MAN_Y = 88.0
CORNER_Y = 91.0
PERCH_Y = 95.0
TOP_Y = 126.0                     # the scaffold round the lantern: the finish

Foot = Union[float, Callable[[float, float], float]]


# ================================================================== helpers
def _b(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, colour: str,
       wrap: bool = False, **kw: Any):
    """A box between two corners.  ``wrap`` prints its decal on every face."""
    part = b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0], [x1 - x0, y1 - y0, z1 - z0], colour, **kw)
    if wrap:
        part["dw"] = 1
    return part


def _roof(b: ArenaArea, x0: float, x1: float, z0: float, z1: float, y: float, rise: float, colour: str = TERRA,
          along: str = "x", over: float = 0.8) -> None:
    """A pitched roof of two wedges, its ridge along ``along``."""
    x0, x1, z0, z1 = x0 - over, x1 + over, z0 - over, z1 + over
    cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    if along == "x":
        d = (z1 - z0) / 2.0
        b.wedge([cx, y + rise / 2.0, cz + d / 2.0], [x1 - x0, rise, d], colour, collide=False)
        b.wedge([cx, y + rise / 2.0, cz - d / 2.0], [x1 - x0, rise, d], colour, collide=False, r=[0.0, math.pi, 0.0])
        _b(b, x0, x1, y + rise - 0.25, y + rise + 0.35, cz - 0.4, cz + 0.4, TERRA_D, collide=False)
    else:
        w = (x1 - x0) / 2.0
        b.wedge([cx + w / 2.0, y + rise / 2.0, cz], [z1 - z0, rise, w], colour, collide=False,
                r=[0.0, math.pi / 2.0, 0.0])
        b.wedge([cx - w / 2.0, y + rise / 2.0, cz], [z1 - z0, rise, w], colour, collide=False,
                r=[0.0, -math.pi / 2.0, 0.0])
        _b(b, cx - 0.4, cx + 0.4, y + rise - 0.25, y + rise + 0.35, z0, z1, TERRA_D, collide=False)


def _slope(b: ArenaArea, x0: float, x1: float, ye: float, ze: float, yr: float, zr: float, nx: int, ny: int,
           colours: Sequence[str] = (TERRA, "#d85a2a"), over: float = 0.6) -> None:
    """One side of a big roof as sheets of tile, from the eaves (``ye`` at
    ``ze``) up to the ridge (``yr`` at ``zr``), its ridge along x."""
    run, rise = zr - ze, yr - ye
    size = math.hypot(run, rise)
    lean = math.atan2(rise, abs(run))
    turn = lean if run < 0.0 else -lean          # (about x: up toward -z, or toward +z)
    w = (x1 - x0) / nx
    for i in range(nx):
        for j in range(ny):
            f = (j + 0.5) / ny
            part = b.box([x0 + (i + 0.5) * w, ye + rise * f, ze + run * f], [w + 0.1, 1.0, size / ny + over],
                         colours[(i + j) % len(colours)], r=[turn, 0.0, 0.0], collide=False, decal="davinci_tiles")
            part["dw"] = 1


def _rod(b: ArenaArea, a: Sequence[float], c: Sequence[float], w: float, colour: str, kind: str = "box",
         **kw: Any) -> None:
    """A beam from ``a`` to ``c`` (decoration: a strut, a brace, a rope)."""
    dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    if length < 1e-3:
        return
    yaw = math.atan2(dx, dz)
    pitch = math.atan2(math.hypot(dx, dz), dy)
    b.add(kind, [(a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0], [w, length, w], colour,
          r=[pitch, yaw, 0.0], collide=False, **kw)


def _trestle(b: ArenaArea, xs: Sequence[float], zs: Sequence[float], top: float, foot: Foot, w: float = 1.6,
             colour: str = TIMBER, tie: str = TIMBER_D, pitch: float = 13.0, sides: str = "nsew") -> None:
    """Timber legs under a deck, tied round at every storey and cross-braced
    down their outer faces, each standing on whatever ``foot`` says is there."""
    at = foot if callable(foot) else (lambda x, z: foot)
    for x in xs:
        for z in zs:
            y0 = at(x, z)
            b.box([x, (top + y0) / 2.0, z], [w, top - y0, w], colour)
            b.box([x, y0 + 0.47, z], [w + 1.4, 1.06, w + 1.4], STONE_D)
    low = max(at(x, z) for x in (xs[0], xs[-1]) for z in (zs[0], zs[-1])) + 1.0
    n = max(1, int(round((top - low) / pitch)))
    for k in range(n):
        y1 = top - 0.6 - k * (top - low) / n
        y0 = top - 0.6 - (k + 1) * (top - low) / n + 0.6
        for side, z in (("n", zs[0]), ("s", zs[-1])):
            if side not in sides:
                continue
            if k:
                b.box([(xs[0] + xs[-1]) / 2.0, y1, z], [xs[-1] - xs[0], 0.9, w * 0.7], tie, collide=False)
            for i in range(len(xs) - 1):
                a, c = (xs[i], xs[i + 1]) if (i + k) % 2 else (xs[i + 1], xs[i])
                _rod(b, (a, y0, z), (c, y1, z), 0.7, tie)
        for side, x in (("w", xs[0]), ("e", xs[-1])):
            if side not in sides:
                continue
            if k:
                b.box([x, y1, (zs[0] + zs[-1]) / 2.0], [w * 0.7, 0.9, zs[-1] - zs[0]], tie, collide=False)
            for i in range(len(zs) - 1):
                a, c = (zs[i], zs[i + 1]) if (i + k) % 2 else (zs[i + 1], zs[i])
                _rod(b, (x, y0, a), (x, y1, c), 0.7, tie)


def _planks(c: Course, x0: float, x1: float, z0: float, z1: float, y: float, along: str = "x",
            colours: Sequence[str] = (TIMBER_L, TIMBER_M), pitch: float = 3.4, trim: Optional[str] = None,
            skip: Sequence[str] = (), under: bool = True, studs: bool = True, thick: float = DECK_T) -> None:
    """A deck of planks laid ``along`` one way in two or more colours, a band
    of trim round its edge (``skip`` names the sides with none) and joists
    under it."""
    b = c.b
    span = (z1 - z0) if along == "x" else (x1 - x0)
    n = max(1, int(round(span / pitch)))
    w = span / n
    for k in range(n):
        col = colours[k % len(colours)]
        if along == "x":
            b.box([(x0 + x1) / 2.0, y - thick / 2.0, z0 + (k + 0.5) * w], [x1 - x0, thick, w], col, studs=studs)
        else:
            b.box([x0 + (k + 0.5) * w, y - thick / 2.0, (z0 + z1) / 2.0], [w, thick, z1 - z0], col, studs=studs)
    edge = trim or c.t["trim"]
    ex0, ex1 = x0 - (0.2 if "x0" not in skip else 0.0), x1 + (0.2 if "x1" not in skip else 0.0)
    if "z0" not in skip:
        _b(b, ex0, ex1, y - 0.6, y, z0 - 0.2, z0, edge, collide=False)
    if "z1" not in skip:
        _b(b, ex0, ex1, y - 0.6, y, z1, z1 + 0.2, edge, collide=False)
    if "x0" not in skip:
        _b(b, x0 - 0.2, x0, y - 0.6, y, z0, z1, edge, collide=False)
    if "x1" not in skip:
        _b(b, x1, x1 + 0.2, y - 0.6, y, z0, z1, edge, collide=False)
    if under and x1 - x0 > 3.0 and z1 - z0 > 3.0:
        m = max(2, int(((x1 - x0) if along == "x" else (z1 - z0)) / 6.0))
        for k in range(m):
            if along == "x":
                x = x0 + 1.2 + k * (x1 - x0 - 2.4) / (m - 1)
                b.box([x, y - thick - 0.6, (z0 + z1) / 2.0], [1.0, 1.2, z1 - z0 - 1.0], c.t["under"], collide=False)
            else:
                z = z0 + 1.2 + k * (z1 - z0 - 2.4) / (m - 1)
                b.box([(x0 + x1) / 2.0, y - thick - 0.6, z], [x1 - x0 - 1.0, 1.2, 1.0], c.t["under"], collide=False)


def _fence(b: ArenaArea, x0: float, z0: float, x1: float, z1: float, y: float, h: float = 2.9, colour: str = TIMBER,
           post: str = TIMBER_D, pitch: float = 5.0, knob: str = "") -> None:
    """A rail along an edge that does hold you: posts and two bars."""
    along_x = abs(x1 - x0) >= abs(z1 - z0)
    length = abs(x1 - x0) + abs(z1 - z0)
    n = max(1, int(round(length / pitch)))
    for k in range(n + 1):
        x, z = x0 + (x1 - x0) * k / n, z0 + (z1 - z0) * k / n
        b.box([x, y + (h + 0.4) / 2.0, z], [0.7, h + 0.4, 0.7], post)
        if knob:
            b.sphere([x, y + h + 0.75, z], [0.9, 0.9, 0.9], knob, collide=False, material="metal")
    cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    for up, t in ((h - 0.25, 0.42), (h * 0.5, 0.34)):
        size = [length - 0.6, t, t] if along_x else [t, t, length - 0.6]
        b.box([cx, y + up, cz], size, colour)


def _lantern(b: ArenaArea, x: float, y: float, z: float, s: float = 1.0) -> None:
    """A lantern hanging at (x, y, z) -- ``y`` its hook -- from what is there."""
    b.box([x, y - 0.5 * s, z], [0.14 * s, 1.0 * s, 0.14 * s], IRON, collide=False)
    b.box([x, y - 1.1 * s, z], [1.3 * s, 0.24 * s, 1.3 * s], IRON, collide=False)
    b.box([x, y - 1.9 * s, z], [0.95 * s, 1.4 * s, 0.95 * s], LAMP, collide=False, material="neon")
    b.box([x, y - 2.7 * s, z], [1.3 * s, 0.24 * s, 1.3 * s], IRON, collide=False)


def _barrel(b: ArenaArea, x: float, y: float, z: float, s: float = 1.0, colour: str = TIMBER) -> None:
    b.cyl([x, y + 1.6 * s, z], [2.6 * s, 3.2 * s, 2.6 * s], colour)
    for h in (0.6, 2.6):
        b.cyl([x, y + h * s, z], [2.72 * s, 0.3 * s, 2.72 * s], IRON, collide=False)


def _crate(b: ArenaArea, x: float, y: float, z: float, s: float = 3.4, colour: str = TIMBER_L) -> None:
    _b(b, x - s / 2.0, x + s / 2.0, y, y + s, z - s / 2.0, z + s / 2.0, colour, wrap=True, decal="davinci_crate")


def _pot(b: ArenaArea, x: float, y: float, z: float, s: float = 1.0, plant: str = "", colour: str = TERRA) -> None:
    """A terracotta pot, with a lemon tree or herbs in it."""
    b.cyl([x, y + 0.9 * s, z], [2.2 * s, 1.8 * s, 2.2 * s], colour)
    b.cyl([x, y + 1.75 * s, z], [2.6 * s, 0.4 * s, 2.6 * s], TERRA_D, collide=False)
    if plant == "lemon":
        b.box([x, y + 3.6 * s, z], [0.45 * s, 3.4 * s, 0.45 * s], TIMBER_D)
        b.sphere([x, y + 6.0 * s, z], [4.4 * s, 4.0 * s, 4.4 * s], CYPRESS_L, collide=False)
        for k in range(7):
            a = k * 2.4
            b.sphere([x + math.cos(a) * 1.9 * s, y + (5.0 + (k % 3) * 0.8) * s, z + math.sin(a) * 1.9 * s],
                     [0.7 * s, 0.7 * s, 0.7 * s], GOLD, collide=False)
    elif plant:
        b.sphere([x, y + 2.7 * s, z], [2.6 * s, 2.0 * s, 2.6 * s], VINE, collide=False)


def _sacks(b: ArenaArea, x: float, y: float, z: float, along: str = "x") -> None:
    for k, (u, h) in enumerate(((-1.5, 0.0), (1.5, 0.0), (0.0, 1.5))):
        px, pz = (x + u, z) if along == "x" else (x, z + u)
        b.add("rbox", [px, y + h + 0.8, pz], [2.8, 1.6, 2.4], CANVAS_D if k % 2 else CANVAS)


def _haystack(b: ArenaArea, x: float, y: float, z: float, s: float = 1.0) -> None:
    b.cyl([x, y + 1.7 * s, z], [7.0 * s, 3.4 * s, 7.0 * s], HAY, decal="davinci_hay")["dw"] = 1
    b.cyl([x, y + 4.4 * s, z], [5.6 * s, 2.2 * s, 5.6 * s], HAY_D, decal="davinci_hay")["dw"] = 1
    b.cone([x, y + 6.8 * s, z], [5.8 * s, 3.0 * s, 5.8 * s], HAY, collide=False, decal="davinci_hay")["dw"] = 1
    b.box([x, y + 8.6 * s, z], [0.4 * s, 1.4 * s, 0.4 * s], TIMBER_D, collide=False)


def _bale(b: ArenaArea, x: float, y: float, z: float, w: float = 5.0, h: float = 3.0, d: float = 3.4) -> None:
    _b(b, x - w / 2.0, x + w / 2.0, y, y + h, z - d / 2.0, z + d / 2.0, HAY, wrap=True, decal="davinci_hay")
    for u in (-w * 0.25, w * 0.25):
        b.box([x + u, y + h / 2.0, z], [0.3, h + 0.08, d + 0.08], SEPIA, collide=False)


def _board(b: ArenaArea, x: float, y: float, z: float, w: float, h: float, decal: str, facing: str,
           colour: str = PARCH, frame: str = TIMBER_D, solid: bool = False) -> None:
    """A picture or a sign flat on a wall: ``(x, y, z)`` its middle on the
    wall's face, ``facing`` the way it looks."""
    n = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}[facing]
    turn = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}[facing]
    if frame:
        b.box([x + n[0] * 0.12, y, z + n[1] * 0.12], [w + 0.9, h + 0.9, 0.24], frame, r=[0.0, turn, 0.0], collide=solid)
    off = 0.3 if frame else 0.13
    b.box([x + n[0] * off, y, z + n[1] * off], [w, h, 0.24], colour, r=[0.0, turn, 0.0], decal=decal, collide=solid)


def _text(text: str, bg: str, fg: str, aspect: float) -> str:
    return "t~%s~%s~%s~%.2f" % (text, bg, fg, aspect)


def _panels(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, nx: int, ny: int, nz: int,
            pick: Callable[[int, int, int], Tuple[str, str]], collide: bool = True) -> None:
    """A big building's shell in panels, so that every one of them has its own
    print at a readable size: ``pick(storey, side, n)`` gives (colour, decal)."""
    dx, dy, dz = (x1 - x0) / nx, (y1 - y0) / ny, (z1 - z0) / nz
    for j in range(ny):
        n = 0
        for i in range(nx):
            for k in range(nz):
                if 0 < i < nx - 1 and 0 < k < nz - 1:
                    continue
                side = 0 if k in (0, nz - 1) else 1
                colour, decal = pick(j, side, n)
                n += 1
                _b(b, x0 + i * dx, x0 + (i + 1) * dx, y0 + j * dy, y0 + (j + 1) * dy, z0 + k * dz, z0 + (k + 1) * dz,
                   colour, wrap=True, decal=decal, collide=collide)


def _holed(b: ArenaArea, axis: str, at: float, thick: float, lo: float, hi: float, y0: float, y1: float, colour: str,
           holes: Sequence[Tuple[float, float, float, float]] = (), decal: str = "", trim: str = "",
           bars: str = "") -> None:
    """A wall along ``axis`` (standing at the other one's ``at``) with openings
    ``(from, to, bottom, top)``, a frame round each, bars across it."""
    def put(a: float, e: float, ya: float, yb: float, col: str = colour, t: float = thick, d: str = decal,
            solid: bool = True, wrap: bool = True) -> None:
        if e - a < 1e-6 or yb - ya < 1e-6:
            return
        kw = {"collide": solid}
        if d:
            kw["decal"] = d
        if axis == "z":
            _b(b, at - t / 2.0, at + t / 2.0, ya, yb, a, e, col, wrap=wrap and bool(d), **kw)
        else:
            _b(b, a, e, ya, yb, at - t / 2.0, at + t / 2.0, col, wrap=wrap and bool(d), **kw)
    cursor = lo
    for a, e, bottom, top in sorted(holes):
        put(cursor, a, y0, y1)
        put(a, e, y0, max(y0, bottom))
        put(a, e, min(y1, top), y1)
        if trim:
            # (each a hair inside the opening, clear of the wall's own faces)
            put(a - 0.5, a + 0.07, max(y0, bottom), top, trim, thick + 0.5, "")
            put(e - 0.07, e + 0.5, max(y0, bottom), top, trim, thick + 0.5, "")
            put(a - 0.8, e + 0.8, top - 0.07, top + 0.7, trim, thick + 0.7, "")
            if bars and bottom > y0 + 0.1:
                put(a - 0.8, e + 0.8, bottom - 0.5, bottom + 0.07, trim, thick + 1.0, "")
        if bars and bottom > y0 + 0.1:
            put((a + e) / 2.0 - 0.18, (a + e) / 2.0 + 0.18, bottom, top, bars, 0.36, "")
            put(a, e, (bottom + top) / 2.0 - 0.18, (bottom + top) / 2.0 + 0.18, bars, 0.3, "")
        cursor = max(cursor, e)
    put(cursor, hi, y0, y1)


def _gate(c: Course, x: float, y: float, z: float, name: str, yaw: float = 0.0, r: float = 6.0,
          finish: bool = False) -> None:
    """A checkpoint in the inventor's own style: two masts, a boom across them
    and a sheet of parchment hung from it with the number written on it.  The
    mark is the kit's (Course.checkpoint)."""
    c.cps += 1
    b = c.b
    co, si = math.cos(yaw), math.sin(yaw)
    span = r + 0.8
    for side in (-1, 1):
        px, pz = x + co * span * side, z - si * span * side
        b.box([px, y + 5.4, pz], [0.9, 10.8, 0.9], TIMBER)
        b.box([px, y + 0.35, pz], [1.9, 0.7, 1.9], STONE)
        b.box([px, y + 3.0, pz], [1.1, 0.4, 1.1], VERM, collide=False)
        b.sphere([px, y + 11.3, pz], [1.3, 1.3, 1.3], GOLD, material="metal", collide=False)
        b.rig("davinci_pennant", px, y + 11.6, pz, h=3.4, l=4.2, c=(VERM, AZURE)[(c.cps + (side > 0)) % 2], seed=c.cps + side,
              pole=0)
    b.box([x, y + 10.4, z], [span * 2.0 + 0.7, 0.6, 0.6], TIMBER_D, r=[0.0, yaw, 0.0], collide=False)
    label = "THE LANTERN" if finish else "PAGE %s" % ("I", "II", "III", "IV", "V", "VI", "VII")[c.cps - 1]
    w = span * 1.72
    b.box([x, y + 8.75, z], [w, 2.7, 0.18], PARCH, r=[0.0, yaw, 0.0], collide=False,
          decal=_text(label, PARCH, SEPIA, w / 2.7))
    b.box([x, y + 8.75, z], [w * 0.999, 2.69, 0.2], PARCH, r=[0.0, yaw + math.pi, 0.0], collide=False,
          decal=_text(label, PARCH, SEPIA, w / 2.7))
    b.cyl([x, y + 0.04, z], [r * 1.9, 0.08, r * 1.9], c.t["glow"], collide=False, material="neon", alpha=0.4)
    b.mark("cp", x, y, z, i=c.cps, r=r, name=name, finish=finish)


def _cypress(b: ArenaArea, x: float, y: float, z: float, h: float, k: int = 0, solid: bool = False) -> None:
    b.box([x, y + h * 0.06, z], [h * 0.05, h * 0.12, h * 0.05], TIMBER_D, collide=solid)
    b.cone([x, y + h * 0.56, z], [h * 0.25, h * 0.96, h * 0.25], CYPRESS if k % 2 else CYPRESS_L, collide=False)


def _olive(b: ArenaArea, x: float, y: float, z: float, s: float, k: int = 0, solid: bool = False) -> None:
    b.box([x, y + 1.4 * s, z], [0.8 * s, 2.8 * s, 0.8 * s], TIMBER_D, collide=solid)
    b.sphere([x, y + 4.2 * s, z], [5.4 * s, 3.8 * s, 5.0 * s], OLIVE if k % 2 else "#88a850", collide=False)


def _pine(b: ArenaArea, x: float, y: float, z: float, s: float) -> None:
    """An umbrella pine: a tall bare trunk and a flat parasol of green."""
    b.box([x, y + 6.0 * s, z], [1.1 * s, 12.0 * s, 1.1 * s], SIENNA)
    b.sphere([x, y + 13.0 * s, z], [14.0 * s, 4.2 * s, 14.0 * s], "#3f8a42", collide=False)
    b.sphere([x + 1.5 * s, y + 14.4 * s, z - 1.0 * s], [9.0 * s, 3.2 * s, 9.0 * s], "#54a04c", collide=False)
WALLS = (PLASTER, OCHRE, ROSE, "#f2c890", "#e8a078", STONE_L, "#f8e8c0", "#dc9a5a")


def _house(b: ArenaArea, x: float, y: float, z: float, w: float, d: float, h: float, k: int, along: str = "x",
           rise: float = 4.0) -> None:
    """A town house: a plastered box, shuttered windows all round, a tiled
    roof -- and a chimney on every third."""
    _b(b, x - w / 2.0, x + w / 2.0, y, y + h, z - d / 2.0, z + d / 2.0, WALLS[k % len(WALLS)], wrap=True,
       collide=False, decal="davinci_windows%d" % (k % 3))
    _roof(b, x - w / 2.0, x + w / 2.0, z - d / 2.0, z + d / 2.0, y + h, rise, TERRA if k % 3 else "#d85a2a", along)
    if k % 3 == 0:
        b.box([x + w * 0.22, y + h + rise * 0.8, z + d * 0.2], [1.6, rise * 1.2, 1.6], BRICK, collide=False)


def _tower(b: ArenaArea, x0: float, x1: float, z0: float, z1: float, y0: float, y1: float, colour: str,
           decal: str = "davinci_stone", seg: float = 30.0, band: str = STONE_L, collide: bool = True) -> None:
    """A tall tower: storeys of stone with a string course between them,
    each printed with its own courses so that no wall is a bare face."""
    n = max(1, int(round((y1 - y0) / seg)))
    for k in range(n):
        a, e = y0 + (y1 - y0) * k / n, y0 + (y1 - y0) * (k + 1) / n
        _b(b, x0, x1, a, e, z0, z1, colour, wrap=True, collide=collide, decal=decal)
        if k:
            _b(b, x0 - 0.5, x1 + 0.5, a - 0.6, a + 0.6, z0 - 0.5, z1 + 0.5, band, collide=False)


def _crenels(b: ArenaArea, x0: float, x1: float, z0: float, z1: float, y: float, colour: str, pitch: float = 4.0,
             h: float = 2.6, t: float = 1.2, sides: str = "nsew", solid: bool = True) -> None:
    """Swallow-tail battlements along the edges of a tower's top."""
    def row(horizontal: bool, at: float, a0: float, a1: float) -> None:
        n = max(2, int(round((a1 - a0) / pitch)))
        step = (a1 - a0) / n
        for k in range(n):
            u = a0 + (k + 0.5) * step
            w = step * 0.56
            if horizontal:
                b.box([u, y + h / 2.0, at], [w, h, t], colour, collide=solid)
                for s in (-1, 1):
                    b.box([u + s * w * 0.32, y + h + 0.4, at], [w * 0.36, 0.8, t], colour, collide=False)
            else:
                b.box([at, y + h / 2.0, u], [t, h, w], colour, collide=solid)
                for s in (-1, 1):
                    b.box([at, y + h + 0.4, u + s * w * 0.32], [t, 0.8, w * 0.36], colour, collide=False)
    if "n" in sides:
        row(True, z0 + t / 2.0, x0, x1)
    if "s" in sides:
        row(True, z1 - t / 2.0, x0, x1)
    if "w" in sides:
        row(False, x0 + t / 2.0, z0 + t, z1 - t)
    if "e" in sides:
        row(False, x1 - t / 2.0, z0 + t, z1 - t)


# ================================================================= the land
def _hill(b: ArenaArea, cx: float, cz: float, rx: float, rz: float, top: float, tiers: int, rng: random.Random,
          colours: Sequence[str]) -> float:
    """A far hill in stepped terraces, each a little askew on the one below."""
    y = VALLEY
    for k in range(tiers):
        f = 1.0 - k / float(tiers)
        w, d = rx * 2.0 * (f ** 0.8), rz * 2.0 * (f ** 0.8)
        rise = (top - VALLEY) / tiers * rng.uniform(0.85, 1.15)
        x, z = cx + rng.uniform(-0.05, 0.05) * rx, cz + rng.uniform(-0.05, 0.05) * rz
        b.box([x, y + rise / 2.0, z], [w, rise, d], colours[k % len(colours)], collide=False, material="grass")
        if k < tiers - 1 and w > 40.0:
            n = max(3, int(w / 26.0))
            for j in range(n):
                if rng.random() < 0.55:
                    _cypress(b, x - w / 2.0 + (j + 0.5) * w / n, y + rise, z + d / 2.0 - rng.uniform(3.0, 7.0),
                             rng.uniform(13.0, 22.0), j)
        y += rise
    return y


def _land(b: ArenaArea, rng: random.Random) -> None:
    """The valley far below the course: fields in stripes of wheat and vines,
    a river, farms, roads lined with cypresses, and hills to the horizon."""
    b.box([0.0, VALLEY - 3.0, 0.0], [2600.0, 6.0, 2600.0], GRASS, collide=False, material="grass")
    crops = ((WHEAT, "#d8ac38"), (GRASS_D, VINE), (EARTH, "#a06c38"), ("#b8d060", OLIVE), ("#f2d878", "#dcb848"),
             ("#9ccc54", "#5c9a3a"))
    n = 0
    for i in range(-5, 6):
        for j in range(-5, 6):
            x, z = i * 176.0 + rng.uniform(-22.0, 22.0), j * 168.0 + rng.uniform(-20.0, 20.0)
            if abs(x) < 330.0 and -260.0 < z < 330.0:
                continue
            w, d = rng.uniform(110.0, 160.0), rng.uniform(100.0, 150.0)
            field, row = crops[(i * 3 + j * 5 + 40) % len(crops)]
            top = VALLEY + 0.6 + (n % 9) * 0.13
            n += 1
            b.box([x, (VALLEY + top) / 2.0, z], [w, top - VALLEY, d], field, collide=False)
            if abs(x) + abs(z) < 820.0:
                rows = 7
                for k in range(rows):
                    if (i + j) % 2:
                        b.box([x, top + 0.9, z - d / 2.0 + (k + 0.5) * d / rows], [w * 0.9, 1.8, d / rows * 0.36], row,
                              collide=False)
                    else:
                        b.box([x - w / 2.0 + (k + 0.5) * w / rows, top + 0.9, z], [w / rows * 0.36, 1.8, d * 0.9], row,
                              collide=False)
    # the hills to the horizon, a villa and its cypresses on every other one
    greens = (GRASS_D, "#8cc452", "#b4cc58", WHEAT, "#a4cc58")
    ring = 30
    for k in range(ring):
        a = k / float(ring) * math.tau + rng.uniform(-0.06, 0.06)
        dist = 560.0 + (k % 3) * 130.0 + rng.uniform(-20.0, 20.0)
        x, z = math.cos(a) * dist, math.sin(a) * dist
        rx, rz = rng.uniform(80.0, 140.0), rng.uniform(70.0, 120.0)
        top = _hill(b, x, z, rx, rz, VALLEY + rng.uniform(50.0, 120.0), 4 + k % 2, rng, greens[k % 3:] + greens[:k % 3])
        if k % 2 == 0:
            _house(b, x, top, z, 18.0, 13.0, 11.0, k)
            _house(b, x + 11.0, top, z + 3.0, 9.0, 9.0, 18.0, k + 1, rise=3.0)
            for s in (-17.0, -13.0, 21.0, 25.0):
                _cypress(b, x + s, top, z + 7.0, 20.0, k)
    # the river, winding across the south of the valley, and its banks
    reaches = ((-760.0, -420.0, 330.0), (-440.0, -150.0, 290.0), (-170.0, 160.0, 312.0), (140.0, 430.0, 280.0),
               (410.0, 800.0, 340.0))
    for k, (x0, x1, z) in enumerate(reaches):
        y = VALLEY + 1.9 + k * 0.05
        _b(b, x0 - 6.0, x1 + 6.0, VALLEY, y, z - 24.0, z + 24.0, "#d8c890", collide=False)
        _b(b, x0, x1, y, y + 0.3, z - 18.0, z + 18.0, WATER, collide=False, material="glass")
    # white roads up to the two hills, cypresses either side
    for k, (x0, x1, z0, z1) in enumerate(((-330.0, -318.0, 60.0, 300.0), (-330.0, -60.0, 236.0, 246.0),
                                          (300.0, 312.0, 40.0, 262.0), (80.0, 312.0, 228.0, 238.0),
                                          (-6.0, 6.0, 240.0, 420.0))):
        e = k * 0.12                         # (no two roads share a face where they cross)
        _b(b, x0 + e, x1 - e, VALLEY, VALLEY + 2.4 + k * 0.05, z0 + e, z1 - e, STONE_L, collide=False)
        long_x = x1 - x0 > z1 - z0
        length = (x1 - x0) if long_x else (z1 - z0)
        for j in range(int(length / 15.0)):
            u = (j + 0.5) * 15.0
            for side in (-1, 1):
                if long_x:
                    _cypress(b, x0 + u, VALLEY, (z0 + z1) / 2.0 + side * 9.5, 17.0 + (j * 7 % 5), j)
                else:
                    _cypress(b, (x0 + x1) / 2.0 + side * 9.5, VALLEY, z0 + u, 17.0 + (j * 7 % 5), j)


def _home_hills(b: ArenaArea, rng: random.Random) -> None:
    """The two hills the course begins and lands on, terraced from the valley
    floor to a green shoulder just under the lowest decks: vines, olives and
    wheat on the steps, dry-stone walls holding them up."""
    west = ((-318.0, -44.0, -50.0, 226.0, -60.0, GRASS_D), (-292.0, -48.0, -26.0, 200.0, -46.0, WHEAT),
            (-270.0, -52.0, -6.0, 178.0, -30.0, GRASS), (-254.0, -56.0, 12.0, 160.0, -14.0, "#b0cc58"),
            (-240.0, -60.0, 28.0, 142.0, 2.0, GRASS))
    east = ((58.0, 286.0, -52.0, 216.0, -60.0, GRASS_D), (66.0, 260.0, -30.0, 194.0, -46.0, "#b0cc58"),
            (74.0, 236.0, -8.0, 174.0, -30.0, WHEAT), (80.0, 216.0, 10.0, 156.0, -14.0, GRASS),
            (86.0, 198.0, 26.0, 140.0, 2.0, "#9ccc54"))
    for side, tiers in enumerate((west, east)):
        y0 = VALLEY
        for k, (x0, x1, z0, z1, top, col) in enumerate(tiers):
            _b(b, x0, x1, y0, top, z0, z1, STONE_D if k % 2 else "#c8b488", wrap=True, decal="davinci_drystone")
            _b(b, x0 + 1.4, x1 - 1.4, top, top + 0.5, z0 + 1.4, z1 - 1.4, col, material="grass")
            y0 = top
        # what grows on the steps: rows of vines, olives, cypresses
        for k in range(len(tiers) - 1):
            x0, x1, z0, z1, top, _ = tiers[k]
            nx0, nx1, nz0, nz1 = tiers[k + 1][:4]
            y = top + 0.5
            for zc, room in (((z1 + nz1) / 2.0, z1 - nz1), ((z0 + nz0) / 2.0, nz0 - z0)):
                if room < 10.0:
                    continue
                if k % 2 == 0:
                    for r in range(3):
                        zz = zc + (r - 1) * room * 0.24
                        _b(b, x0 + 8.0, x1 - 8.0, y, y + 2.6, zz - 0.8, zz + 0.8, VINE, wrap=True, decal="davinci_vine")
                else:
                    m = int((x1 - x0) / 16.0)
                    for j in range(m):
                        _olive(b, x0 + (j + 0.5) * (x1 - x0) / m, y, zc + rng.uniform(-3.0, 3.0), 1.5, j, True)
            xs = (((x0 + nx0) / 2.0, nx0 - x0),) if side == 0 else (((x1 + nx1) / 2.0, x1 - nx1),)
            for xc, room in xs:
                m = int((z1 - z0) / 18.0)
                for j in range(m):
                    _cypress(b, xc + rng.uniform(-2.0, 2.0), y, z0 + (j + 0.5) * (z1 - z0) / m, 17.0 + j % 4, j, True)


def _city(b: ArenaArea, rng: random.Random) -> None:
    """The town in the valley round its cathedral: tiled roofs in crooked
    rows, tower houses, a wall with its gates, the bridge over the river."""
    x0, x1, z0, z1 = -43.0, 57.0, -236.0, 262.0
    _b(b, x0, x1, VALLEY, VALLEY + 1.0, z0, z1, "#e4cfa0", collide=False)
    k = 0
    for i in range(9):
        for j in range(38):
            x = x0 + 8.0 + i * 10.6 + rng.uniform(-1.0, 1.0)
            z = z0 + 10.0 + j * 12.8 + rng.uniform(-1.2, 1.2)
            if -62.0 < z < 172.0 and abs(x) < 47.0 or 100.0 < z < 136.0 and x > 34.0:
                continue                     # the cathedral, its square and its bell tower
            if -92.0 < z < -52.0:
                continue                     # the feet of the two great towers
            if j % 5 == 4 or (i == 4 and j % 2):
                continue                     # a street, a courtyard
            k += 1
            h = rng.uniform(9.0, 19.0)
            _house(b, x, VALLEY + 1.0, z, rng.uniform(8.0, 10.0), rng.uniform(9.0, 11.5), h, k, "x" if k % 2 else "z",
                   rise=rng.uniform(2.6, 4.0))
    # the tower houses, each trying to be taller than its neighbour
    for n, (x, z, w, top) in enumerate(((-30.0, -118.0, 11.0, 18.0), (4.0, -112.0, 10.0, -4.0),
                                        (30.0, -128.0, 12.0, 34.0), (-14.0, -150.0, 11.0, 6.0),
                                        (46.0, -164.0, 10.0, -14.0), (12.0, -186.0, 12.0, 14.0),
                                        (-34.0, -190.0, 10.0, -20.0), (-32.0, 196.0, 11.0, -8.0),
                                        (34.0, 206.0, 12.0, -18.0), (6.0, 232.0, 10.0, -26.0))):
        c = (BRICK, STONE_D, "#d8945a", STONE)[n % 4]
        _tower(b, x - w / 2.0, x + w / 2.0, z - w / 2.0, z + w / 2.0, VALLEY, top, c, seg=28.0, collide=False,
               decal="davinci_brick" if n % 2 == 0 else "davinci_stone")
        _b(b, x - w / 2.0 - 0.9, x + w / 2.0 + 0.9, top, top + 2.4, z - w / 2.0 - 0.9, z + w / 2.0 + 0.9, c, collide=False)
        _crenels(b, x - w / 2.0 - 0.9, x + w / 2.0 + 0.9, z - w / 2.0 - 0.9, z + w / 2.0 + 0.9, top + 2.4, c, 3.4, 2.2,
                 1.0, solid=False)
        b.rig("davinci_pennant", x, top + 2.4, z, h=13.0, c=(VERM, AZURE, GOLD)[n % 3], seed=n)
    # the town wall and its gate towers
    for zz in (z0, z1):
        _b(b, x0, x1, VALLEY, VALLEY + 16.0, zz - 1.5, zz + 1.5, BRICK, collide=False, decal="davinci_brick", wrap=True)
        for x in (x0, -10.0, 10.0, x1):
            _b(b, x - 4.0, x + 4.0, VALLEY, VALLEY + 24.0, zz - 4.0, zz + 4.0, BRICK, collide=False, wrap=True,
               decal="davinci_brick")
            _roof(b, x - 4.0, x + 4.0, zz - 4.0, zz + 4.0, VALLEY + 24.0, 4.0)
    # the bridge over the river, shops all the way across
    for x in (-10.0, 10.0):
        for j in range(3):
            _b(b, x - 5.0, x + 5.0, VALLEY + 1.0, VALLEY + 12.0, 290.0 + j * 16.0, 296.0 + j * 16.0, STONE_D,
               collide=False)
    _b(b, -15.0, 15.0, VALLEY + 12.0, VALLEY + 14.0, 284.0, 340.0, STONE, collide=False)
    for j in range(5):
        for s in (-1, 1):
            _house(b, s * 11.0, VALLEY + 14.0, 290.0 + j * 11.0, 7.0, 9.6, 8.0 + (j * 5 + s) % 4, j * 2 + s + 3, "z", 3.0)


# ============================================================ the cathedral
def _dome_at(theta: float) -> Tuple[float, float]:
    """(apothem, height) of the dome's shell at ``theta`` up its curve."""
    return DOME_R * math.cos(theta), DOME_FOOT + DOME_RISE * math.sin(theta)


def _duomo(b: ArenaArea) -> None:
    """The cathedral in the middle of it all: striped marble walls, the drum
    with its round windows, and the great tiled dome with its white ribs --
    the race goes right round it and finishes on its top."""
    cx, cz = DUOMO
    # the crossing under the dome: three storeys of marble, cornices between
    levels = (VALLEY, -36.0, 0.0, 36.0)
    for k in range(3):
        _b(b, cx - 42.0, cx + 42.0, levels[k], levels[k + 1], cz - 42.0, cz + 42.0, MARBLE, wrap=True,
           decal="davinci_marble")
        _b(b, cx - 43.4, cx + 43.4, levels[k + 1] - 1.4, levels[k + 1] + 0.4, cz - 43.4, cz + 43.4, MARBLE_P,
           collide=False)
        for sx in (-1, 1):
            for sz in (-1, 1):
                _b(b, cx + sx * 42.0 - 3.0, cx + sx * 42.0 + 3.0, levels[k], levels[k + 1] - 1.4,
                   cz + sz * 42.0 - 3.0, cz + sz * 42.0 + 3.0, MARBLE_G if k % 2 else MARBLE_P, collide=False)
    # the tribunes round it, a tiled half-dome on each
    for tx, tz in ((-1.0, 0.0), (1.0, 0.0), (0.0, -1.0)):
        px, pz = cx + tx * 40.0, cz + tz * 40.0
        b.cyl([px, (VALLEY + 8.0) / 2.0, pz], [34.0, 8.0 - VALLEY, 34.0], MARBLE, collide=False,
              decal="davinci_marble")["dw"] = 1
        b.cyl([px, 8.6, pz], [36.5, 1.6, 36.5], MARBLE_P, collide=False)
        b.add("hemi", [px, 9.4 + 7.0, pz], [34.0, 14.0, 34.0], TERRA, collide=False)
    # the nave and its aisles down to the south front
    z0, z1 = cz + 42.0, 152.0
    _b(b, -23.0, 23.0, VALLEY, -8.0, z0, z1, MARBLE, wrap=True, collide=False, decal="davinci_marble")
    _roof(b, -23.0, 23.0, z0 + 1.0, z1 - 1.0, -8.0, 10.0, TERRA, "z", 1.4)
    for s in (-1, 1):
        _b(b, min(s * 23.0, s * 38.0), max(s * 23.0, s * 38.0), VALLEY, -32.0, z0, z1, MARBLE, wrap=True,
           collide=False, decal="davinci_marble")
        b.wedge([s * 30.9, -29.0, (z0 + z1) / 2.0], [z1 - z0, 6.0, 15.8], TERRA_D, collide=False,
                r=[0.0, s * math.pi / 2.0, 0.0])
        for j in range(6):
            zz = z0 + 9.0 + j * 17.0
            _b(b, min(s * 23.0, s * 27.0), max(s * 23.0, s * 27.0), -26.0, -10.0, zz - 1.2, zz + 1.2, MARBLE_G,
               collide=False)
    _b(b, -26.0, 26.0, VALLEY, 0.0, z1, z1 + 3.0, MARBLE, collide=False, decal="davinci_front")
    # the drum: eight walls, a round window in each, a balustrade on top
    half = 41.0 * math.tan(math.pi / 8.0)
    for k in range(8):
        a = k * math.pi / 4.0
        nx, nz = math.sin(a), math.cos(a)
        b.box([cx + nx * 39.6, 49.5, cz + nz * 39.6], [half * 2.0 + 0.6, 27.0, 3.0], MARBLE, r=[0.0, a, 0.0],
              collide=False, decal="davinci_drum")
        b.box([cx + nx * 40.4, 62.6, cz + nz * 40.4], [half * 2.0 + 2.4, 1.6, 4.6 + 0.01 * k], MARBLE_P,
              r=[0.0, a, 0.0], collide=False)
        e = a + math.pi / 8.0
        r = 40.0 / math.cos(math.pi / 8.0)
        b.box([cx + math.sin(e) * r, 50.0, cz + math.cos(e) * r], [4.4, 28.0, 4.4], MARBLE_G, r=[0.0, e, 0.0],
              collide=False)
    # what is solid of the drum and the dome, just inside what shows
    for y0, y1, r in ((36.4, 63.0, 38.5), (63.0, 80.0, 36.0), (80.0, 96.0, 30.0), (96.0, 109.0, 22.0),
                      (109.0, 118.0, 13.0)):
        q = r * math.tan(math.pi / 8.0)
        g = r * math.cos(math.pi / 4.0)
        _b(b, cx - r, cx + r, y0, y1, cz - q, cz + q, TERRA_D)
        _b(b, cx - q, cx + q, y0, y1, cz - r, cz - q, TERRA_D)
        _b(b, cx - q, cx + q, y0, y1, cz + q, cz + r, TERRA_D)
        for sx in (-1, 1):
            for sz in (-1, 1):
                _b(b, min(cx + sx * q, cx + sx * g), max(cx + sx * q, cx + sx * g), y0, y1,
                   min(cz + sz * q, cz + sz * g), max(cz + sz * q, cz + sz * g), TERRA_D)
    # the shell: eight sails of tile, a white rib up every corner
    rows = 9
    top = math.radians(74.0)
    for j in range(rows):
        t0, t1 = top * j / rows, top * (j + 1) / rows
        (r0, y0), (r1, y1) = _dome_at(t0), _dome_at(t1)
        rm, ym = (r0 + r1) / 2.0, (y0 + y1) / 2.0
        tall = math.hypot(r1 - r0, y1 - y0)
        lean = math.atan2(r0 - r1, y1 - y0)
        for k in range(8):
            a = k * math.pi / 4.0
            w = 2.0 * rm * math.tan(math.pi / 8.0)
            b.box([cx + math.sin(a) * rm, ym, cz + math.cos(a) * rm], [w + 0.5, tall + 0.5, 2.0],
                  TERRA if (j + k) % 2 else "#dc5e28", r=[-lean, a, 0.0], collide=False, decal="davinci_tiles")
            e = a + math.pi / 8.0
            rr = (rm + 0.5) / math.cos(math.pi / 8.0)
            lean_r = math.atan2((r0 - r1) / math.cos(math.pi / 8.0), y1 - y0)
            b.box([cx + math.sin(e) * rr, ym, cz + math.cos(e) * rr], [2.8 - j * 0.12, tall + 1.2, 2.6], MARBLE,
                  r=[-lean_r, e, 0.0], collide=False)
    # little round windows in the sails, scaffold holes left by the builders
    for k in range(8):
        a = k * math.pi / 4.0
        for t in (0.34, 0.72):
            r, y = _dome_at(t)
            lean = math.atan2(DOME_R * math.sin(t), DOME_RISE * math.cos(t))
            b.cyl([cx + math.sin(a) * (r + 0.7), y, cz + math.cos(a) * (r + 0.7)], [3.4, 1.0, 3.4], MARBLE,
                  r=[math.pi / 2.0 - lean, a, 0.0], collide=False)
            b.cyl([cx + math.sin(a) * (r + 0.9), y, cz + math.cos(a) * (r + 0.9)], [2.2, 1.0, 2.2], "#3a2a20",
                  r=[math.pi / 2.0 - lean, a, 0.0], collide=False)


def _campanile(b: ArenaArea) -> None:
    """The bell tower: marble in three colours from the square up to an open
    belfry (a wing can be flown clean through it), the bells hung in its
    head."""
    x0, x1, z0, z1 = 41.0, 59.0, 109.0, 127.0
    for k in range(4):
        a, e = VALLEY + k * 25.5, VALLEY + (k + 1) * 25.5
        _b(b, x0, x1, a, e, z0, z1, MARBLE, wrap=True, decal="davinci_belltower")
        _b(b, x0 - 0.9, x1 + 0.9, e - 1.0, e + 0.6, z0 - 0.9, z1 + 0.9, MARBLE_P if k % 2 else MARBLE_G, collide=False)
    y = 30.0
    for x in (x0, x1 - 3.0):
        for z in (z0, z1 - 3.0):
            _b(b, x, x + 3.0, y + 0.6, 49.0, z, z + 3.0, MARBLE_P)
            for m in range(4):
                _b(b, x - 0.25, x + 3.25, y + 4.0 + m * 4.0, y + 5.0 + m * 4.0, z - 0.25, z + 3.25, MARBLE_G, collide=False)
    _b(b, x0, x1, 49.0, 60.0, z0, z1, MARBLE, wrap=True, decal="davinci_belltower")
    _b(b, x0 - 1.2, x1 + 1.2, 48.2, 49.6, z0 - 1.2, z1 + 1.2, MARBLE_P, collide=False)
    _b(b, x0 - 1.6, x1 + 1.6, 60.0, 61.6, z0 - 1.6, z1 + 1.6, MARBLE_G)
    b.cone([50.0, 68.0, 118.0], [17.0, 13.0, 17.0], TERRA, collide=False)
    b.sphere([50.0, 75.0, 118.0], [2.2, 2.2, 2.2], GOLD, collide=False, material="metal")
    b.rig("davinci_bells", 50.0, 48.2, 118.0, n=3, w=11.0, big=2.0)




# ============================================================ the workshop
def _workshop(c: Course, rng: random.Random) -> None:
    """The start: the inventor's workshop on top of its tower, open to the
    morning on the side the race runs out of.  Inside: the plan table (and the
    cat on it), a loft over it, the carpenters at their bench, the furnace, the
    models hung from the beams -- and a portrait turned to the wall."""
    b = c.b
    x0, x1, z0, z1 = -214.0, -176.5, 58.0, 110.0
    fl, eaves, ridge = SHOP_Y - 1.0, 65.0, 84.0
    # the tower under it: a battered foot, three storeys, a corbelled top
    _b(b, x0 - 2.0, x1 + 2.0, HILL, 6.5, z0 - 2.0, z1 + 2.0, STONE_D, wrap=True, decal="davinci_drystone")
    _b(b, x0, x1, 6.5, 9.0, z0, z1, STONE, wrap=True, decal="davinci_stone")
    looks = ((BRICK, "davinci_brick"), (PLASTER, "davinci_windows1"), (OCHRE, "davinci_windows0"))
    _panels(b, x0 + 2.0, x1 - 2.0, 9.0, 39.0, z0 + 2.0, z1 - 2.0, 3, 3, 4,
            lambda j, side, n: looks[j] if (n + j) % 5 else (looks[j][0], "davinci_brick" if j == 0 else "davinci_windows2"))
    for y in (19.0, 29.0):
        _b(b, x0 + 1.4, x1 - 1.4, y - 0.45, y + 0.45, z0 + 1.4, z1 - 1.4, STONE_L, collide=False)
    for x in (x0 + 2.0, x1 - 2.0):
        for z in (z0 + 2.0, z1 - 2.0):
            for k in range(6):
                s = 1.5 if k % 2 else 1.1
                _b(b, x - s, x + s, 9.0 + k * 5.0, 14.0 + k * 5.0, z - (2.6 - s), z + (2.6 - s), STONE, collide=False)
    _b(b, x0 + 1.0, x1 - 1.0, 39.0, 40.4, z0 + 1.0, z1 - 1.0, STONE)
    for k in range(10):
        z = z0 + 2.6 + k * 5.2
        for x in (x0 + 0.9, x1 - 0.9):
            _b(b, x - 0.7, x + 0.7, 38.4, 41.8, z - 0.7, z + 0.7, TIMBER_D, collide=False)
    for k in range(7):
        x = x0 + 3.0 + k * 5.2
        for z in (z0 + 0.9, z1 - 0.9):
            _b(b, x - 0.7, x + 0.7, 38.45, 41.8, z - 0.7, z + 0.7, TIMBER_D, collide=False)
    _planks(c, x0, x1, z0, z1, fl, colours=("#a8703a", "#b87c42", "#9c6634"), trim=TIMBER_D, under=False)
    # its walls, tall windows in three of them, the fourth one all door
    wall = {"decal": "davinci_plaster", "trim": TIMBER_D, "bars": TIMBER_D}
    _holed(b, "z", x0 + 1.0, 2.0, z0, z1, fl, eaves, PLASTER, [(63.0, 70.0, 46.5, 52.0), (98.0, 105.0, 46.5, 52.0),
                                                                (79.0, 89.0, 55.0, 63.0)], **wall)
    _holed(b, "x", z0 + 1.0, 2.0, x0 + 2.0, x1 - 2.0, fl, eaves, PLASTER, [(-199.0, -192.0, 54.0, 62.0),
                                                                            (-187.5, -180.5, 47.0, 58.0)], **wall)
    _holed(b, "x", z1 - 1.0, 2.0, x0 + 2.0, x1 - 2.0, fl, eaves, PLASTER, [(-202.0, -197.0, 47.0, 58.0),
                                                                            (-187.5, -180.5, 47.0, 58.0)], **wall)
    _holed(b, "z", x1 - 1.0, 2.0, z0, z1, fl, eaves, ROSE, [(64.0, 104.0, fl, 60.0)], decal="davinci_plaster")
    for z in (64.7, 103.3):
        _b(b, x1 - 2.4, x1 + 0.4, SHOP_Y, 59.0, z - 0.7, z + 0.7, TIMBER_D)
    _b(b, x1 - 2.4, x1 + 0.4, 59.0, 60.6, 63.4, 104.6, TIMBER_D)
    letters(b, x1 + 0.02, 62.9, 84.0, "FLYING MACHINES", 2.5, "#b8402a", "#ffe8b0", facing="x+", pitch=2.5)
    letters(b, x1 + 0.02, 67.6, 84.0, "NO REFUNDS", 1.6, "#b8402a", "#ffe8b0", facing="x+", pitch=1.6)
    # the roof: tiles outside, beams inside, a gable at each end
    _slope(b, x0 - 2.4, x1 + 2.4, eaves - 0.6, z1 + 2.6, ridge, 84.0, 4, 3)
    _slope(b, x0 - 2.4, x1 + 2.4, eaves - 0.6, z0 - 2.6, ridge, 84.0, 4, 3)
    _b(b, x0 - 2.5, x1 + 2.5, ridge - 0.2, ridge + 0.9, 83.2, 84.8, TERRA_D, collide=False)
    for x in (x0 + 1.0, x1 - 1.0):
        for z, turn in ((84.0 + 13.0, 0.0), (84.0 - 13.0, math.pi)):
            b.wedge([x, eaves + 9.3, z], [2.0, 18.6, 26.0], PLASTER if x < -200.0 else ROSE, collide=False,
                    r=[0.0, turn, 0.0])
    for r, colour, d in ((3.6, TIMBER_D, 2.5), (3.0, "#9ad8f4", 2.7)):
        b.cyl([x1 - 1.0, 74.0, 84.0], [r * 2.0, d, r * 2.0], colour, r=[0.0, 0.0, math.pi / 2.0], collide=False)
    _b(b, x1 + 0.4, x1 + 0.7, 73.8, 74.2, 81.0, 87.0, TIMBER_D, collide=False)
    _b(b, x1 + 0.4, x1 + 0.7, 71.0, 77.0, 83.8, 84.2, TIMBER_D, collide=False)
    _b(b, x1, -165.0, 79.4, 80.6, 83.4, 84.6, TIMBER_D, collide=False)
    b.rig("davinci_hoist", -166.0, 79.4, 84.0, drop=9.0)
    for x in (-205.0, -196.0, -187.0):
        _b(b, x - 0.6, x + 0.6, eaves - 0.6, eaves + 0.6, z0 + 2.0, z1 - 2.0, TIMBER_D, collide=False)
        _b(b, x - 0.5, x + 0.5, eaves + 0.6, ridge - 0.1, 83.5, 84.5, TIMBER_D, collide=False)
        for s in (-1.0, 1.0):
            _rod(b, (x, eaves + 0.6, 84.0 + s * 15.0), (x, eaves + 11.0, 84.0 + s * 0.6), 0.8, TIMBER)
            _lantern(b, x, eaves - 0.6, 84.0 + s * 14.0)
    # the loft over the back of it, up a stair along the north wall
    _planks(c, x0 + 2.0, -203.0, z0 + 2.0, z1 - 2.0, 53.6, along="z", colours=(TIMBER_M, TIMBER), trim=TIMBER_D,
            skip=("x0", "z0", "z1"), under=False, thick=1.0, pitch=3.0)
    flight(b, "x", -185.4, -203.0, 60.2, 65.2, fl, 53.6, TIMBER, fill=fl - 0.8, studs=True)
    for z in (66.0, 78.0, 90.0, 102.0):
        _b(b, -204.0, -203.0, fl, 52.6, z - 0.5, z + 0.5, TIMBER_D)
    _fence(b, -203.3, 65.8, -203.3, 107.6, 53.6, pitch=5.2)
    _workshop_things(c, fl, rng)


def _workshop_things(c: Course, fl: float, rng: random.Random) -> None:
    """What is lying about in the workshop."""
    b = c.b
    # the plan table under the loft, sheets all over it, the cat on the best
    _b(b, -210.6, -205.0, fl + 2.6, fl + 3.1, 76.0, 92.0, TIMBER_L, studs=False)
    for x in (-210.0, -205.6):
        for z in (76.8, 91.2):
            _b(b, x - 0.4, x + 0.4, fl, fl + 2.6, z - 0.4, z + 0.4, TIMBER_D)
    for k, (x, z, w, d, a) in enumerate(((-207.6, 79.4, 4.4, 5.0, 0.0), (-208.0, 84.6, 4.6, 5.0, 0.12),
                                         (-207.4, 89.4, 4.2, 4.4, -0.1))):
        b.box([x, fl + 3.13 + k * 0.05, z], [w, 0.06, d], PARCH, r=[0.0, a, 0.0], collide=False)
        b.box([x, fl + 3.17 + k * 0.05, z], [w - 0.3, d - 0.3, 0.02], PARCH, r=[-math.pi / 2.0, math.pi / 2.0 + a, 0.0],
              collide=False, decal="davinci_p%d" % (k * 2))
    b.rig("davinci_cat", -207.8, fl + 3.3, 84.8, yaw=1.2, seed=1, mode="loaf")
    for k, z in enumerate((77.0, 91.0)):
        b.cyl([-205.8, fl + 3.7, z], [0.7, 1.1, 0.7], INK, collide=False)
        _rod(b, (-205.8, fl + 4.0, z), (-205.0 + k * 0.2, fl + 6.0, z + 0.9), 0.22, CANVAS)
    # shelves of glue and colours up the back wall, either side of the table
    for z in (72.8, 95.2):
        for k in range(4):
            y = fl + 0.6 + k * 2.1
            _b(b, -212.0, -210.3, y, y + 0.35, z - 2.2, z + 2.2, TIMBER)
            for j in range(3):
                col = (VERM, AZURE, GOLD, MARBLE_G, CANVAS, SIENNA)[(k * 2 + j + int(z)) % 6]
                b.cyl([-211.1, y + 0.95, z - 1.4 + j * 1.4], [0.95, 1.2, 0.95], col, collide=False)
        for s in (-2.4, 2.4):
            _b(b, -212.0, -210.3, fl, fl + 9.0, z + s - 0.18, z + s + 0.18, TIMBER_D)
    # the furnace in the corner, its bellows worked by an apprentice
    _b(b, -212.0, -206.0, fl, fl + 3.4, 103.0, 108.0, BRICK, wrap=True, decal="davinci_brick")
    _b(b, -211.6, -207.4, fl + 3.4, fl + 9.6, 104.4, 108.0, BRICK_D)
    _b(b, -209.6, -207.6, fl + 3.42, fl + 4.0, 103.4, 104.4, "#ff8a2a", material="neon", collide=False)
    b.rig("davinci_forge", -208.6, fl + 3.5, 103.8)
    b.rig("davinci_bellows", -203.4, fl, 105.0, yaw=-math.pi / 2.0)
    # the carpenters' bench down the south side
    _b(b, -193.4, -190.6, fl, fl + 2.5, 102.4, 107.2, TIMBER)
    b.rig("davinci_sawyers", -192.0, fl + 2.5, 104.8, yaw=0.0)
    for k in range(4):
        _b(b, -186.6, -178.9, fl + k * 0.9, fl + 0.85 + k * 0.9, 105.0 + (k % 2) * 0.3, 107.6 - (k % 2) * 0.2,
           (TIMBER_L, TIMBER_M)[k % 2])
    # the portrait on its easel, face to the wall -- and the mirror that tells
    _b(b, -200.3, -196.7, fl + 2.4, fl + 7.6, 103.55, 103.9, CANVAS_D)
    b.box([-198.5, fl + 5.0, 103.98], [3.5, 5.1, 0.1], "#3a4a3a", collide=False, decal="davinci_smile")
    for u in (-1.5, 1.5):
        _rod(b, (-198.5 + u, fl, 102.6), (-198.5 + u * 0.3, fl + 8.6, 103.5), 0.3, TIMBER_D)
    _rod(b, (-198.5, fl, 101.4), (-198.5, fl + 7.0, 103.4), 0.3, TIMBER_D)
    _board(b, -194.4, fl + 7.0, 108.0, 4.2, 6.0, "davinci_mirror", "z-", "#bcd8e0", BRASS)
    # drawings pinned up wherever there is wall
    for k, (z, d) in enumerate(((75.0, "davinci_p1"), (93.0, "davinci_p3"))):
        _board(b, -212.0, 59.0, z, 6.0, 7.0, d, "x+", PARCH, "")
    _board(b, -203.0 + 12.0, 50.0, 60.0, 5.6, 7.2, "davinci_p5", "z+", PARCH, "")
    _board(b, -209.0, 57.6, 60.0, 4.4, 5.6, "davinci_p7", "z+", PARCH, "")
    _board(b, -209.0, 57.8, 108.0, 4.8, 6.0, "davinci_p9", "z-", PARCH, "")
    _board(b, -178.5, 52.6, 61.0, 4.6, 6.0, "davinci_p11", "x-", PARCH, "")
    _board(b, -178.5, 52.6, 107.0, 4.6, 6.0, "davinci_pizza", "x-", PARCH, "")
    # the loft: where the inventor sleeps, when the inventor sleeps
    _b(b, -211.8, -207.0, 53.6, 55.2, 97.0, 106.8, TIMBER_D)
    _b(b, -211.6, -207.2, 55.2, 55.9, 97.2, 106.6, VERM)
    _b(b, -211.4, -207.4, 55.9, 56.5, 103.8, 106.4, CANVAS)
    _b(b, -212.0, -210.4, 53.6, 61.6, 69.0, 77.0, TIMBER_D)
    for k in range(3):
        for j in range(9):
            col = (VERM, AZURE, SIENNA, MARBLE_G, OCHRE, SEPIA)[(k * 5 + j * 7) % 6]
            h = 1.5 + (j * 3 + k) % 3 * 0.2
            _b(b, -210.5, -210.1, 54.2 + k * 2.5, 54.2 + k * 2.5 + h, 69.4 + j * 0.8, 70.1 + j * 0.8, col, collide=False)
    b.rig("davinci_globe", -206.6, 53.6, 93.0)
    for k in range(3):
        b.cyl([-205.4 + (k % 2) * 0.9, 55.0, 70.0 + k * 0.9], [0.7, 2.8, 0.7], PARCH, collide=False)
    b.cyl([-205.0, 54.4, 70.9], [2.8, 1.6, 2.8], TIMBER)
    # and what hangs from the beams
    b.rig("davinci_model", -193.0, 58.4, 84.0, yaw=math.pi / 2.0, what="bird", hang=6.0)
    b.rig("davinci_model", -200.0, 58.8, 73.0, what="screw", hang=5.6)
    b.rig("davinci_model", -186.0, 58.0, 96.0, what="chute", hang=6.4)


# =========================================================== the proving yard
def _yard(c: Course, rng: random.Random) -> None:
    """The timber pier in front of the workshop where everything is tried: the
    stacks of lumber, last month's wings, three beams across a gap with the
    trebuchet's weight swinging over them, and the catapults."""
    b = c.b
    y = SHOP_Y
    _planks(c, -179.0, -146.0, 64.0, 104.0, y, skip=("x0", "x1"))
    _trestle(b, (-172.0, -160.0, -148.0), (66.0, 84.0, 102.0), y - DECK_T, HILL, pitch=13.0)
    # the workshop's great doors, thrown back
    for z0, z1 in ((62.6, 63.5), (104.5, 105.4)):
        _b(b, -176.2, -167.0, y + 0.2, 59.6, z0, z1, VERM, wrap=True, decal="davinci_door")
        _b(b, -166.9, -157.6, y + 0.2, 59.6, z0, z1, VERM, wrap=True, decal="davinci_door")
    for z in (64.4, 103.6):
        _fence(b, -157.2, z, -146.4, z, y)
    # lumber to the north, last month's wings to the south
    for k in range(5):
        for j in range(3 - k // 2):
            _b(b, -173.0 + k * 0.4, -159.0 - k * 0.3, y + k * 0.8, y + 0.75 + k * 0.8, 64.6 + j * 1.5 + (k % 2) * 0.6,
               65.95 + j * 1.5 + (k % 2) * 0.6, (TIMBER_L, TIMBER_M, "#e0b070")[(j + k) % 3])
    _barrel(b, -156.0, y, 66.6)
    _barrel(b, -152.8, y, 66.9, 0.9, SIENNA)
    _crate(b, -174.0, y, 100.6)
    _crate(b, -170.0, y, 101.2, 2.8, TIMBER_M)
    _crate(b, -173.6, y + 3.4, 100.8, 2.6, TIMBER_M)
    b.rig("davinci_wreck", -163.0, y, 100.0, yaw=0.5)
    _b(b, -166.6, -159.4, y, y + 1.0, 98.2, 102.2, TIMBER_D)
    _b(b, -151.7, -151.3, y, y + 5.0, 100.6, 101.0, TIMBER_D)
    _b(b, -151.7, -151.3, y, y + 5.0, 103.0, 103.4, TIMBER_D)
    _board(b, -151.7, y + 5.6, 102.0, 4.6, 5.8, "davinci_wanted", "x-", PARCH, TIMBER, True)
    for z in (74.0, 84.0, 94.0):                         # sawhorses with a plank on: hop over
        _b(b, -164.0, -162.0, y + 1.1, y + 1.5, z - 2.8, z + 2.8, "#e0b070", studs=True)
        for u in (-2.0, 2.0):
            _b(b, -163.6, -162.4, y, y + 1.1, z + u - 0.4, z + u + 0.4, TIMBER_D)
    b.rig("davinci_flagger", -149.0, y, 98.0, yaw=-math.pi / 2.0, seed=2)
    # the gap: three beams, and the weight on its arm over them
    for z in (76.5, 84.0, 91.5):
        _b(b, -146.0, -130.0, y - 1.6, y, z - 2.2, z + 2.2, "#e0b070", studs=True)
        for x in (-143.0, -133.0):
            _b(b, x - 0.5, x + 0.5, y - 2.2, y - 1.6, z - 2.6, z + 2.6, IRON, collide=False)
    for z in (66.4, 101.6):
        _b(b, -139.4, -136.6, HILL, 71.0, z - 1.4, z + 1.4, TIMBER)
        for u in (-11.0, 11.0):
            _rod(b, (-138.0 + u, HILL, z), (-138.0, 56.0, z), 1.3, TIMBER_D)
        _b(b, -141.0, -135.0, HILL, HILL + 2.0, z - 3.0, z + 3.0, STONE_D)
        _b(b, -139.8, -136.2, 71.0, 72.2, z - 1.8, z + 1.8, IRON, collide=False)
    b.cyl([-138.0, 69.0, 84.0], [1.7, 33.0, 1.7], TIMBER_D, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    weight = c.machine("davinci_weight", pivot=b.at(-138.0, 69.0, 84.0), len=20.0, axis="z", amp=0.86, period=3.4,
                       head=[5.0, 5.5, 5.0], force=34.0, up=15.0, look="", what="treb")
    # the far side: the catapults
    _planks(c, -130.0, -108.0, 68.0, 100.0, y, skip=("x0",))
    _trestle(b, (-128.0, -110.0), (70.0, 84.0, 98.0), y - DECK_T, HILL)
    lanes = (75.0, 84.0, 93.0)
    for z in lanes:
        for s in (-1.0, 1.0):
            _b(b, -121.0, -110.0, y, y + 0.9, z + s * 3.0 - 0.45, z + s * 3.0 + 0.45, TIMBER_D)
            _b(b, -111.8, -110.6, y + 0.9, y + 8.0, z + s * 3.0 - 0.5, z + s * 3.0 + 0.5, TIMBER)
            _rod(b, (-117.0, y + 0.9, z + s * 3.0), (-111.4, y + 7.0, z + s * 3.0), 0.6, TIMBER_D)
        _b(b, -111.9, -110.5, y + 8.0, y + 9.4, z - 3.8, z + 3.8, VERM, collide=False)
    sling = c.machine("davinci_catapult", arms=[b.at(-117.0, y, z)[::2] for z in lanes], y=y, r=2.1,
                      lands=[b.at(-92.0, LAUNCH_Y + 0.2, 84.0 + (z - 84.0) * 0.55) for z in lanes], secs=1.34, look="")
    _sacks(b, -127.0, y, 71.0, "z")
    _barrel(b, -127.6, y, 97.4)
    b.rig("davinci_winder", -124.6, y, 97.0, yaw=1.0)
    _board(b, -130.0 + 0.6, y - 2.4, 84.0, 12.0, 2.2, _text("KEEP YOUR ARMS IN", PARCH, SEPIA, 5.4), "x-", PARCH, TIMBER)
    c.node(-172.0, y, 84.0)
    c.node(-148.5, y, 84.0, WALK, m=weight)
    c.node(-127.0, y, 84.0)
    c.node(-122.0, y, 84.0, WALK, m=sling)


# =========================================================== the launch tower
def _launch(c: Course, rng: random.Random) -> int:
    """The launch tower: the first page's end, and the rack of canvas wings on
    their rail at the edge of everything."""
    b = c.b
    y = LAUNCH_Y
    _planks(c, -102.0, -66.0, 68.0, 100.0, y)
    _trestle(b, (-100.0, -84.0, -68.0), (70.0, 84.0, 98.0), y - DECK_T, HILL, w=1.9, pitch=14.0)
    _fence(b, -101.4, 68.5, -66.6, 68.5, y)
    _fence(b, -101.4, 99.5, -66.6, 99.5, y)
    for z0, z1 in ((69.1, 77.0), (91.0, 98.9)):
        _fence(b, -66.5, z0, -66.5, z1, y)
    c.node(-92.0, y, 84.0)
    _gate(c, -88.0, y, 84.0, "the launch tower", yaw=math.pi / 2.0, r=6.0)
    # the launching rail, run out past the edge
    for s in (-1.0, 1.0):
        _rod(b, (-80.0, y + 0.2, 84.0 + s * 2.6), (-58.0, y + 2.4, 84.0 + s * 2.6), 0.6, VERM)
        _rod(b, (-66.4, y - 9.0, 84.0 + s * 2.6), (-59.0, y + 1.8, 84.0 + s * 2.6), 0.7, TIMBER_D)
    for k in range(4):
        x = -64.4 + k * 1.9
        b.box([x, y + 2.05 + k * 0.19, 84.0], [0.5, 0.3, 5.6], TIMBER_D, r=[0.0, 0.0, 0.1], collide=False)
    for z in (80.2, 87.8):
        _b(b, -73.4, -72.4, y, y + 9.0, z - 0.5, z + 0.5, TIMBER)
    _b(b, -73.6, -72.2, y + 9.0, y + 10.0, 79.4, 88.6, TIMBER_D, collide=False)
    _board(b, -73.6, y + 9.5, 84.0, 8.4, 1.9, _text("BEND YOUR KNEES", PARCH, SEPIA, 4.4), "x-", PARCH, TIMBER)
    # spare wings on their racks, a bench of tools, the wind to be read off
    for k, (z, s) in enumerate(((71.6, 1.0), (96.4, -1.0))):
        b.rig("davinci_spare", -80.0, y, z, yaw=0.0 if s > 0 else math.pi, n=3)
        _b(b, -88.0, -72.4, y, y + 0.8, z - 1.6, z + 1.6, TIMBER_D)
    b.rig("davinci_sock", -100.4, y, 70.0, h=11.0)
    b.rig("davinci_flagger", -69.4, y, 78.4, yaw=math.pi / 2.0, seed=5)
    b.rig("davinci_flagger", -69.4, y, 89.6, yaw=math.pi / 2.0, seed=8)
    _crate(b, -98.0, y, 72.0)
    _sacks(b, -97.0, y, 96.0)
    c.power(-79.0, y, 92.4)
    # what the warm air does over the town: over the nave's roof, behind the
    # belfry and off the mill's chimney
    wings = c.glider(-70.0, y, 84.0, (99.0, LAND_Y, 98.0), speed=27.0, sink=4.5, turn=2.0, last=15.0, zone=5.0,
                     lifts=LIFTS, look="davinci_wing", twist={"sink": 1.8, "v": 34.0})
    # (the bots have ways of their own across: low, to the haymakers; or high,
    # through the belfry and up the two fires' warm air to the mill's roof)
    c.extra["machines"][wings].update({"k": "davinci_glider", "ways": [
        [14, b.at(79.0, 11.0, 101.0)],
        [16, b.at(36.0, 37.0, 118.0), b.at(62.0, 38.0, 118.0), b.at(75.0, 46.0, 118.0), b.at(98.0, 62.0, 116.0),
         b.at(118.0, 58.0, 100.0), b.at(138.0, ROOF_Y, 86.0)]]})
    return wings


# (x, z, r, up) -- the rigs that show them are laid by the sky (_sky)
LIFTS = ((-18.0, 86.0, 7.0, 9.0), (73.0, 118.0, 8.5, 19.0), (98.0, 118.0, 8.0, 18.0))


def _west_field(c: Course, rng: random.Random) -> None:
    """The hilltop under the yard: where the earlier attempts came down -- a
    flag by each -- the sheep that have stopped looking up, and the great clay
    horse that was never cast."""
    b = c.b
    y = HILL
    for k, (x, z, w) in enumerate(((-140.0, 82.0, 10.0), (-133.0, 96.0, 7.0), (-120.0, 78.0, 8.0), (-138.0, 66.0, 6.0),
                                   (-90.0, 104.0, 9.0), (-74.0, 112.0, 6.0))):
        b.cyl([x, y + 0.25, z], [w, 0.5, w * 0.8], EARTH, collide=False)
        b.cyl([x, y + 0.42, z], [w * 0.6, 0.24, w * 0.5], "#8a5a30", collide=False)
        _b(b, x + w * 0.5, x + w * 0.5 + 0.3, y, y + 5.0, z - 0.15, z + 0.15, TIMBER_D)
        b.box([x + w * 0.5 + 1.5, y + 4.3, z], [2.6, 1.4, 0.12], VERM, collide=False,
              decal=_text(str(k * 7 + 3), VERM, "#fff0c8", 1.9))
    b.rig("davinci_wreck", -124.0, y, 90.0, yaw=2.2)
    b.rig("davinci_wreck", -98.0, y, 112.0, yaw=-0.7)
    (ax, _, az), (bx, _, bz) = b.at(-116.0, y, 108.0), b.at(-64.0, y, 138.0)
    b.rig("davinci_sheep", -92.0, y, 124.0, area=[ax, bx, az, bz], n=9, seed=3)
    # the horse: clay on a brick plinth, scaffolding down one side
    x, z = -146.0, 124.0
    _b(b, x - 13.0, x + 13.0, y, y + 5.0, z - 7.0, z + 7.0, BRICK, wrap=True, decal="davinci_brick")
    _b(b, x - 13.8, x + 13.8, y + 5.0, y + 6.0, z - 7.8, z + 7.8, STONE_L)
    _board(b, x, y + 2.8, z - 7.0, 14.0, 2.6, _text("HORSE. STILL DRYING", STONE_L, SEPIA, 5.4), "z-", STONE_L, "")
    b.rig("davinci_horse", x, y + 6.0, z, yaw=-math.pi / 2.0)
    for px in (x - 9.0, x, x + 9.0):
        for pz in (z + 9.0, z + 12.0):
            _b(b, px - 0.35, px + 0.35, y, y + 30.0, pz - 0.35, pz + 0.35, TIMBER)
    for h in (10.0, 19.0, 28.0):
        _b(b, x - 10.0, x + 10.0, y + h, y + h + 0.6, z + 8.4, z + 12.6, TIMBER_L)
    b.rig("davinci_painters", x - 3.0, y + 19.6, z + 10.4, yaw=math.pi, seed=4)
    # a pond, a path of flags to the tower's door, pines
    b.cyl([-206.0, y + 0.2, 128.0], [26.0, 0.4, 16.0], STONE_D, collide=False)
    b.cyl([-206.0, y + 0.3, 128.0], [23.0, 0.4, 13.0], WATER, collide=False, material="glass")
    b.rig("davinci_ducks", -206.0, y + 0.5, 128.0, r=7.0, n=5)
    for k in range(9):
        _b(b, -172.0 + k * 4.6, -169.0 + k * 4.6, y, y + 0.3, 112.0 + (k % 3) * 0.7, 115.0 + (k % 3) * 0.7, STONE,
           collide=False)
    for x, z, s in ((-228.0, 44.0, 1.5), (-226.0, 118.0, 1.3), (-190.0, 40.0, 1.2), (-128.0, 40.0, 1.3),
                    (-70.0, 40.0, 1.4)):
        _pine(b, x, y, z, s)
    for k in range(8):
        _cypress(b, -218.0 + k * 9.0, y, 50.0, 18.0 + k % 3, k, True)


# ============================================================== the landing
def _landing(c: Course, rng: random.Random) -> None:
    """The far side of the gulf: the landing stage at the mill's door, and the
    haymakers' terrace under it that catches whoever comes in short."""
    b = c.b
    y = LAND_Y
    _planks(c, 84.0, 112.0, 84.0, 112.0, y, skip=("x1",), colours=("#e0b070", TIMBER_L))
    b.box([97.0, y + 0.03, 98.0], [22.0, 0.06, 22.0], PARCH, collide=False)
    b.box([97.0, y + 0.07, 98.0], [21.6, 21.6, 0.02], PARCH, r=[-math.pi / 2.0, -math.pi / 2.0, 0.0], collide=False,
          decal="davinci_target")
    _trestle(b, (86.0, 98.0), (86.0, 93.6, 110.0), y - DECK_T, CIST_Y - 0.4, pitch=17.0, sides="ns")
    for z0, z1 in ((84.4, 84.4), (111.6, 111.6)):
        _fence(b, 92.0, z0, 111.6, z1, y)
    b.rig("davinci_flagger", 107.0, y, 87.4, yaw=-math.pi / 2.0, seed=11, wave=1)
    b.rig("davinci_flagger", 107.0, y, 108.6, yaw=-math.pi / 2.0, seed=14, wave=1)
    _bale(b, 88.0, y, 86.6)
    _bale(b, 88.6, y, 109.6, 5.0, 3.0)
    _bale(b, 103.6, y, 109.8, 4.6)
    # the terrace: three broad steps of stone and hay on an arcade
    steps = ((90.0, 112.0, 12.0, "#e8cc6a"), (74.0, 90.0, 11.0, "#dcbc58"), (58.0, 74.0, 10.0, "#e8cc6a"))
    for k, (x0, x1, top, col) in enumerate(steps):
        for j in range(6):
            z0 = 66.0 + j * 11.0
            _b(b, x0, x1, top - 1.6, top, z0, z0 + 11.0, col if (j + k) % 2 else "#d2b04c", material="grass")
        _b(b, x0 - 0.35, x0, top - 1.9, top + 0.12, 66.0, 132.0, STONE)
        _b(b, x0, x1, top - 2.4, top - 1.6, 66.0, 132.0, STONE_D)
    _b(b, 86.0, 112.0, HILL, 9.6, 66.4, 131.6, STONE, wrap=True, decal="davinci_drystone")
    for x, foot in ((60.5, -59.5), (71.5, -45.5), (82.5, -13.5)):
        for z in (69.0, 84.0, 99.0, 114.0, 129.0):
            _b(b, x - 2.0, x + 2.0, foot, 7.6 if x < 74.0 else 8.6, z - 2.0, z + 2.0, STONE, wrap=True, decal="davinci_stone")
        for z in (76.5, 91.5, 106.5, 121.5):
            _b(b, x - 1.6, x + 1.6, (7.6 if x < 74.0 else 8.6) - 1.7, 7.6 if x < 74.0 else 8.6, z - 5.5, z + 5.5, STONE_D)
            for s in (-1.0, 1.0):
                _b(b, x - 1.6, x + 1.6, (7.6 if x < 74.0 else 8.6) - 4.4, (7.6 if x < 74.0 else 8.6) - 1.7,
                   z + s * 4.0 - 1.5, z + s * 4.0 + 1.5, STONE_D)
    for x, z, s in ((64.6, 73.0, 1.0), (63.8, 104.0, 0.85), (82.0, 128.0, 0.95), (106.0, 126.4, 1.05), (68.0, 128.0, 0.8)):
        _haystack(b, x, 10.0 if x < 74.0 else (11.0 if x < 90.0 else 12.0), z, s)
    for x, z, w in ((78.0, 72.0, 5.0), (78.4, 75.6, 5.0), (94.0, 70.0, 5.0), (99.6, 70.4, 4.4), (70.0, 90.0, 5.0),
                    (80.0, 112.0, 5.0), (104.0, 116.0, 5.0)):
        _bale(b, x, 10.0 if x < 74.0 else (11.0 if x < 90.0 else 12.0), z, w)
    _bale(b, 78.2, 14.0, 73.8, 5.0)
    # the two fires the haymakers keep: warm air to climb on
    for x, z, y0 in ((73.0, 118.0, 11.0), (98.0, 118.0, 12.0)):
        x += 2.0 if x < 74.0 else 0.0
        b.cyl([x, y0 + 0.6, z], [6.0, 1.2, 6.0], STONE_D)
        for k in range(5):
            a = k / 5.0 * math.tau
            _rod(b, (x + math.cos(a) * 1.9, y0 + 1.1, z + math.sin(a) * 1.9), (x, y0 + 4.2, z), 0.6, TIMBER_D)
        b.rig("davinci_fire", x, y0 + 1.2, z)
    b.rig("davinci_cart", 80.0, 11.0, 84.6, yaw=2.6)
    b.rig("davinci_scarecrow", 61.6, 10.0, 90.0, yaw=-math.pi / 2.0)
    b.rig("davinci_haymaker", 70.4, 10.0, 79.0, yaw=0.6, seed=1)
    b.rig("davinci_haymaker", 88.6, 11.0, 124.0, yaw=2.4, seed=3)
    b.rig("davinci_haymaker", 92.6, 12.0, 76.0, yaw=-1.0, seed=5)
    c.node(100.0, y, 98.0)
    c.node(109.6, y, 98.0)


# ================================================================= the mill
MILL = (112.0, 180.0, 62.0, 112.0)
SCREW_X = 173.6                                 # the water-screw's middle
SCREW = ((SCREW_X, 28.6, 80.0), (SCREW_X, 28.6, 70.6), (SCREW_X, 52.6, 35.6), (SCREW_X, 52.6, 27.0))


def _screw_y(z: float) -> float:
    """How high the water-screw's pockets are at ``z``."""
    f = (70.6 - z) / 35.0
    return 28.6 + 24.0 * min(1.0, max(0.0, f))


def _mill(c: Course, rng: random.Random) -> List[int]:
    """The mill: a gear hall over a cistern, open from one to the other.  Up
    here three great gears turn from the door to the far balcony; down there
    are stones across the water, a tortoise that ferries, and the bucket wheel
    that brings you back up."""
    b = c.b
    x0, x1, z0, z1 = MILL
    fl, low, wet = LAND_Y, 8.4, 10.5
    # ---- the shell: rusticated stone below, brick above
    _b(b, x0 + 2.0, x1 - 2.0, HILL, low, z0 + 2.0, z1 - 2.0, STONE_D)
    stone = {"decal": "davinci_stone"}
    brick = {"decal": "davinci_plaster", "trim": STONE_L, "bars": TIMBER_D}
    for n, (axis, at, lo, hi) in enumerate((("z", x0 + 1.0, z0, z1), ("z", x1 - 1.0, z0, z1),
                                            ("x", z0 + 1.0, x0 + 2.0, x1 - 2.0), ("x", z1 - 1.0, x0 + 2.0, x1 - 2.0))):
        m = 3 if axis == "z" else 4
        for k in range(m):
            a, e = lo + (hi - lo) * k / m, lo + (hi - lo) * (k + 1) / m
            holes = []
            if n == 0 and a < 99.0 < e:
                holes = [(95.33, 104.0, CIST_Y, 22.5)]
            _holed(b, axis, at, 2.0, a, e, HILL, 28.8, (STONE, STONE_D)[k % 2], holes, trim=TIMBER_D if holes else "",
                   **stone)
    _holed(b, "z", x0 + 1.0, 2.0, z0, 79.0, 28.8, 50.8, "#e8b070", [(66.5, 75.5, 34.0, 47.0)], **brick)
    _holed(b, "z", x0 + 1.0, 2.0, 79.0, 92.0, 28.8, 50.8, "#e8b070", [(81.0, 88.0, 34.0, 47.0)], **brick)
    _holed(b, "z", x0 + 1.0, 2.0, 92.0, z1, 28.8, 50.8, "#e8b070", [(92.0, 104.0, 28.8, 42.0)], **brick)
    _holed(b, "z", x1 - 1.0, 2.0, z0, z1, 28.8, 50.8, "#e8b070", [(72.0, 80.0, 35.0, 47.0), (86.0, 94.0, 35.0, 47.0),
                                                                    (100.0, 107.0, 35.0, 47.0)], **brick)
    _holed(b, "x", z0 + 1.0, 2.0, x0 + 2.0, 141.0, 28.8, 50.8, "#e8b070", [(118.0, 125.0, 35.0, 47.0),
                                                                             (131.0, 138.0, 35.0, 47.0)], **brick)
    _holed(b, "x", z0 + 1.0, 2.0, 141.0, x1 - 2.0, 28.8, 50.8, "#e8b070", [(144.0, 151.0, 35.0, 47.0),
                                                                             (168.4, 178.0, 28.8, 49.4)], **brick)
    _holed(b, "x", z1 - 1.0, 2.0, x0 + 2.0, 146.0, 28.8, 50.8, "#e8b070", [(118.0, 127.0, 34.0, 47.0),
                                                                             (134.0, 143.0, 34.0, 47.0)], **brick)
    _holed(b, "x", z1 - 1.0, 2.0, 146.0, x1 - 2.0, 28.8, 50.8, "#e8b070", [(150.0, 159.0, 34.0, 47.0),
                                                                             (166.0, 174.0, 34.0, 47.0)], **brick)
    # string courses and buttresses outside
    for y in (12.0, 28.8, 49.8):
        for a, e, f, g in ((x0 - 0.5, x1 + 0.5, z0 - 0.5, z0), (x0 - 0.5, x1 + 0.5, z1, z1 + 0.5), (x1, x1 + 0.5, z0, z1)):
            _b(b, a, e, y - 0.5, y + 0.5, f, g, STONE_L, collide=False)
    for x in (128.0, 141.0, 158.0):
        _b(b, x - 1.4, x + 1.4, HILL, 44.0, z0 - 2.4, z0, STONE, wrap=True, decal="davinci_stone")
        _b(b, x - 1.4, x + 1.4, 44.0, 45.0, z0 - 1.6, z0, STONE_L)
    for z in (74.0, 90.0, 106.0):
        _b(b, x1, x1 + 2.4, HILL, 44.0, z - 1.4, z + 1.4, STONE, wrap=True, decal="davinci_stone")
        _b(b, x1, x1 + 1.6, 44.0, 45.0, z - 1.4, z + 1.4, STONE_L)
    _board(b, x0, 45.8, 98.0, 17.0, 4.0, _text("GRINDING, SAWING, GOING UP", PARCH, SEPIA, 4.2), "x-", PARCH, TIMBER)
    # ---- the balconies of the hall, and the way on to the bucket wheel's top
    _planks(c, x0 + 2.0, 120.4, z0 + 2.0, z1 - 2.0, fl, along="z", trim=TIMBER_D, skip=("x0", "z0", "z1"))
    _planks(c, x0, x0 + 2.0, 92.0, 104.0, fl, along="x", trim=TIMBER_D, skip=("x0", "x1", "z0", "z1"), under=False)
    _planks(c, 169.4, x1 - 2.0, 73.0, z1 - 2.0, fl, along="z", trim=TIMBER_D, skip=("x1", "z1"), under=False)
    _planks(c, 154.6, 169.4, 77.3, 85.6, fl, along="x", trim=TIMBER_D, skip=("x1",), under=False)
    _fence(b, 120.0, 64.4, 120.0, 90.6, fl)
    _fence(b, 120.0, 105.4, 120.0, 109.6, fl)
    _fence(b, 169.8, 86.4, 169.8, 91.4, fl)
    _fence(b, 169.8, 104.6, 169.8, 109.6, fl)
    _fence(b, 155.0, 85.2, 169.4, 85.2, fl)
    for z in (68.0, 88.0, 108.0):
        _b(b, 117.0, 119.0, low, fl - 2.4, z - 1.0, z + 1.0, STONE)
    for z in (88.0, 108.0):
        _b(b, 171.0, 173.0, low, fl - 1.2, z - 1.0, z + 1.0, STONE)
    # ---- the gears
    wheels = ((129.2, 98.0, 0.85), (145.0, 88.0, -0.85), (160.2, 98.0, 0.85))
    gears = []
    for k, (x, z, w) in enumerate(wheels):
        gears.append(c.machine("davinci_gear", p=b.at(x, fl, z), r=8.6, th=1.4, w=w, ph=k * 0.13, look="",
                               c=[TIMBER_L, TIMBER_D, BRASS, TIMBER]))
        b.cyl([x, (low + fl - 1.5) / 2.0, z], [3.0, fl - 1.5 - low, 3.0], TIMBER_D)
        b.cyl([x, low + 1.4, z], [5.6, 2.8, 5.6], STONE)
        b.cyl([x, fl - 2.6, z], [5.0, 1.6, 5.0], IRON, collide=False, material="metal")
    # ---- the cistern: water over a stone floor, stones across it, two landings
    _b(b, x0 + 2.0, x1 - 2.0, wet - 0.2, wet, z0 + 2.0, z1 - 2.0, WATER, collide=False, material="glass", alpha=0.62)
    c.zone("taffy", x0 + 2.0, x1 - 2.0, z0 + 2.0, z1 - 2.0, low, scale=0.55)
    _b(b, x0, x0 + 2.0, CIST_Y - 1.2, CIST_Y, 95.33, 104.0, STONE)
    _b(b, x0 + 2.0, 122.0, low, CIST_Y, 66.0, 108.6, STONE_D, studs=True)
    _b(b, 122.0, 122.4, low, CIST_Y - 0.5, 66.0, 108.6, STONE_L, collide=False)
    _b(b, 148.0, 166.4, low, 11.4, 77.3, 88.4, STONE_D, studs=True)
    _b(b, 147.6, 148.0, low, 11.0, 77.3, 88.4, STONE_L, collide=False)
    stones = ((127.6, 102.4), (134.2, 105.2), (141.0, 101.8), (147.6, 97.8), (153.4, 92.6))
    for k, (x, z) in enumerate(stones):
        b.cyl([x, (low + CIST_Y - 0.8) / 2.0, z], [4.4, CIST_Y - 0.8 - low, 4.4], STONE, decal="davinci_stone")["dw"] = 1
        b.cyl([x, CIST_Y - 0.4, z], [6.4, 0.8, 6.4], (STONE_L, MARBLE)[k % 2], studs=True)
    ferry = c.mover([(126.4, CIST_Y, 81.4), (143.6, 11.6, 81.4)], size=(8.0, 7.6), speed=9.0, dwell=1.5, line=False,
                    look="davinci_tortoise", curve=False)
    ring = []
    for k in range(16):
        a = k / 16.0 * math.tau
        ring.append((155.4 + math.sin(a) * 10.0, 21.2 - math.cos(a) * 10.0, 73.0))
    buckets = c.mover(ring, size=(6.0, 7.0), speed=4.9, loop=True, n=6, thick=0.9, line=False, look="davinci_wheel",
                      clock="hazard")
    _b(b, 153.6, 157.2, 19.4, 23.0, z0 + 2.0, z0 + 4.2, IRON, material="metal")
    # lamps, all the way down
    for x, z in ((118.0, 72.0), (118.0, 90.0), (118.0, 106.0)):
        _lantern(b, x - 2.0, fl - 1.2, z, 1.2)
    for x, z in ((129.2, 98.0), (145.0, 88.0), (160.2, 98.0)):
        for s in (-1.0, 1.0):
            _b(b, x + s * 1.3 - 0.7 * (s < 0), x + s * 1.3 + 0.7 * (s > 0), 17.6, 18.0, z - 0.2, z + 0.2, IRON, collide=False)
            _lantern(b, x + s * 1.9, 17.7, z, 1.1)
    for z in (70.0, 92.0):
        _b(b, 176.0, x1 - 2.0, 20.0, 20.4, z - 0.2, z + 0.2, IRON, collide=False)
        _lantern(b, 176.4, 20.1, z, 1.2)
    # beams and lamps under the roof, and the walls' own machinery
    for x in (124.0, 138.0, 152.6, 166.0):
        _b(b, x - 0.7, x + 0.7, 49.2, 50.8, z0 + 2.0, z1 - 2.0, TIMBER_D, collide=False)
        for z in (76.0, 98.0):
            _lantern(b, x, 49.2, z, 1.3)
    b.rig("davinci_train", 128.0, 40.6, z0 + 2.6, w=22.0)
    b.rig("davinci_hammers", 130.0, fl - 6.0, z1 - 4.4, n=4)
    _b(b, 122.4, 137.6, fl - 9.0, fl - 6.0, z1 - 6.0, z1 - 2.0, TIMBER_D)
    for u in (124.0, 130.0, 136.0):
        _b(b, u - 0.8, u + 0.8, low, fl - 9.0, z1 - 5.0, z1 - 3.4, TIMBER)
    b.rig("davinci_miller", 117.0, fl, 74.0, yaw=1.2, seed=2)
    b.rig("davinci_miller", 175.0, fl, 104.0, yaw=-2.2, seed=6)
    _sacks(b, 116.4, fl, 68.4, "z")
    _sacks(b, 116.4, fl, 82.0, "z")
    _sacks(b, 175.6, fl, 108.0)
    _barrel(b, 116.0, fl, 108.0)
    for x, d in ((158.0, "davinci_p2"), (164.8, "davinci_p8")):
        _board(b, x, 41.0, z0 + 2.0, 5.0, 6.6, d, "z+", PARCH, "")
    for x, d in ((130.5, "davinci_p10"), (146.5, "davinci_p4"), (162.5, "davinci_p6")):
        _board(b, x, 40.6, z1 - 2.0, 5.0, 6.6, d, "z-", PARCH, "")
    _board(b, x1 - 2.0, 40.6, 83.0, 5.0, 6.6, "davinci_p0", "x-", PARCH, "")
    c.node(118.4, fl, 98.0, WALK, m=gears[0])
    c.node(134.2, fl, 94.9, JUMP, m=gears[:2])
    c.node(140.6, fl, 90.8, WALK, m=gears[1])
    c.node(149.8, fl, 91.2, JUMP, m=gears[1:])
    c.node(155.6, fl, 95.0, WALK, m=gears[2])
    c.node(165.8, fl, 98.0, JUMP, m=gears[2])
    c.node(173.6, fl, 98.0)
    return [ferry, buckets]


def _water_screw(c: Course, rng: random.Random) -> int:
    """The water-screw: a screw as big as a church tower lying up against the
    mill, its pockets coming out from under the hall's floor and going up
    through the wall to the pier."""
    b = c.b
    # (how far along is measured level, so that the pockets keep their distance
    # where the way turns up and where it turns level again)
    cum = [round(SCREW[0][2] - q[2], 3) for q in SCREW]
    ident = c.machine("davinci_helix", pts=[b.at(*q) for q in SCREW], cum=cum, v=7.4, n=7, size=[7.6, 1.0, 7.0],
                      fit=[7.4, round(cum[2] + 0.6, 3)], look="")
    # the trough: stringers either side, stepped as it climbs; hoops round it
    n = 12
    for k in range(n):
        za, zb = 73.0 - k * 40.6 / n, 73.0 - (k + 1) * 40.6 / n
        top = _screw_y((za + zb) / 2.0) + 3.6
        for x in (169.1, 178.1):
            if x > 170.0 and zb > 62.0:
                continue                     # (the hall's own wall is there)
            _b(b, x - 0.4, x + 0.4, top - 7.4, top, zb, za, (TIMBER, TIMBER_M)[k % 2])
    lean = math.atan2(24.0, 35.0)
    zc, yc = (70.6 + 35.6) / 2.0, 40.6
    b.box([SCREW_X, yc - 3.6, zc + 1.0], [8.2, 0.8, 41.0], TIMBER_D, r=[lean, 0.0, 0.0], collide=False)
    for k in range(5):
        z = 66.0 - k * 7.4
        y = _screw_y(z)
        b.add("torus", [SCREW_X, y + 7.6, z - 5.0], [22.4, 2.0, 22.4], IRON, r=[lean - math.pi / 2.0, 0.0, 0.0],
              collide=False)
    for k, z in enumerate((57.0, 46.0)):
        y = _screw_y(z) - 4.4
        for x in (169.1, 178.1):
            _b(b, x - 0.9, x + 0.9, HILL, y, z - 0.9, z + 0.9, TIMBER)
        _b(b, 169.0, 178.2, y - 6.0, y - 5.0, z - 0.6, z + 0.6, TIMBER_D, collide=False)
    c.node(SCREW_X, LAND_Y, 76.0, WALK, m=ident)
    return ident


def _roof_garden(c: Course, rng: random.Random) -> None:
    """The mill's roof: lemon trees, washing, the patent oven -- and glass over
    the gears.  Whoever has the height to land up here has only a plank bridge
    between them and the pier."""
    b = c.b
    x0, x1, z0, z1 = MILL
    y = ROOF_Y
    gx0, gx1, gz0, gz1 = 122.0, 168.0, 91.0, 105.0
    n = 0
    for a, e, f, g in ((x0 - 1.2, gx0, z0 - 1.2, z1 + 1.2), (gx1, x1 + 1.2, z0 - 1.2, z1 + 1.2),
                       (gx0, gx1, z0 - 1.2, gz0), (gx0, gx1, gz1, z1 + 1.2)):
        nx, nz = max(1, int(round((e - a) / 12.0))), max(1, int(round((g - f) / 12.0)))
        for i in range(nx):
            for k in range(nz):
                n += 1
                _b(b, a + (e - a) * i / nx, a + (e - a) * (i + 1) / nx, y - 1.2, y, f + (g - f) * k / nz,
                   f + (g - f) * (k + 1) / nz, ("#e8a060", "#dc8c50")[(i + k) % 2], studs=True)
    for k in range(4):
        a = gx0 + k * (gx1 - gx0) / 4.0
        _b(b, a + 0.3, a + 11.2, y - 0.7, y - 0.3, gz0, gz1, "#bfe6f4", material="glass", alpha=0.32)
        _b(b, a - 0.3 if k else a, a + 0.3, y - 1.0, y + 0.05, gz0, gz1, TIMBER_D)
    # a kerb where a wing might come in, a parapet everywhere else
    _b(b, x0 - 1.2, x0 - 0.4, y, y + 0.6, z0 - 1.2, z1 + 1.2, STONE_L)
    _b(b, x0 - 0.4, x1 + 1.2, y, y + 0.6, z1 + 0.4, z1 + 1.2, STONE_L)
    _b(b, x1 + 0.4, x1 + 1.2, y, y + 3.2, z0 - 1.2, z1 + 0.4, "#e8b070")
    _b(b, x1 + 0.2, x1 + 1.4, y + 3.2, y + 3.7, z0 - 1.4, z1 + 0.4, STONE_L)
    for a, e in ((x0 - 0.4, 145.0), (153.0, x1 + 0.4)):
        _b(b, a, e, y, y + 3.2, z0 - 1.2, z0 - 0.4, "#e8b070")
        _b(b, a, e, y + 3.2, y + 3.7, z0 - 1.4, z0 - 0.2, STONE_L)
    for x in (145.0, 153.0):
        _b(b, x - 0.9, x + 0.9, y, y + 5.0, z0 - 1.7, z0 + 0.1, "#e8b070")
        b.sphere([x, y + 5.9, z0 - 0.8], [2.0, 2.0, 2.0], STONE_L, collide=False)
    for x, z in ((117.0, 66.0), (126.0, 66.0), (135.0, 66.0), (162.0, 66.0), (171.0, 66.0), (117.0, 109.0), (176.0, 90.0),
                 (176.0, 108.0)):
        _pot(b, x, y, z, 1.15, "lemon")
    for x, z in ((121.6, 66.0), (130.4, 66.0), (166.6, 66.0), (176.2, 84.0), (176.2, 96.0)):
        _pot(b, x, y, z, 0.8, "herb")
    # the patent oven, smoking, and whoever is minding it
    _b(b, 126.0, 134.0, y, y + 3.0, 78.0, 85.0, BRICK, wrap=True, decal="davinci_brick")
    b.add("hemi", [130.0, y + 5.0, 81.5], [8.0, 4.0, 7.0], "#dc8c5a", collide=False)
    _b(b, 127.4, 132.6, y + 3.0, y + 6.4, 80.0, 83.0, BRICK_D)
    _b(b, 129.2, 130.8, y + 6.4, y + 11.0, 80.9, 82.4, BRICK)
    _b(b, 128.4, 131.6, y + 3.1, y + 5.0, 84.9, 85.06, "#2a1410", collide=False)
    _b(b, 128.8, 131.2, y + 3.12, y + 3.8, 85.0, 85.14, "#ff8a2a", collide=False, material="neon")
    _board(b, 124.4, y + 4.0, 81.5, 4.4, 5.6, "davinci_pizza", "x-", PARCH, TIMBER, True)
    _b(b, 124.4, 126.0, y, y + 1.2, 79.0, 84.0, STONE)
    b.rig("davinci_smoke", 130.0, y + 11.0, 81.6, s=1.0)
    b.rig("davinci_baker", 131.6, y, 87.6, yaw=math.pi, seed=1)
    # a pergola over a table, the vines grown right through it
    for x in (158.0, 172.0):
        for z in (72.0, 84.0):
            _b(b, x - 0.5, x + 0.5, y, y + 9.0, z - 0.5, z + 0.5, TIMBER)
    for k in range(6):
        _b(b, 156.6 + k * 3.2, 157.3 + k * 3.2, y + 9.5, y + 10.2, 70.4, 85.6, TIMBER_M, collide=False)
    for z in (72.0, 84.0):
        _b(b, 156.4, 173.6, y + 9.0, y + 9.5, z - 0.4, z + 0.4, TIMBER, collide=False)
    for k in range(11):
        b.sphere([157.6 + (k * 1.55), y + 10.3 + (k % 3) * 0.3, 72.0 + (k * 5) % 13], [4.2, 1.2, 3.6],
                 (VINE, "#6ab04a")[k % 2], collide=False)
    _b(b, 162.0, 168.0, y + 2.4, y + 2.9, 76.0, 80.0, TIMBER_L)
    for x in (162.6, 167.4):
        _b(b, x - 0.4, x + 0.4, y, y + 2.4, 77.4, 78.6, TIMBER_D)
    for z in (74.4, 81.6):
        _b(b, 162.4, 167.6, y + 1.0, y + 1.5, z - 0.7, z + 0.7, TIMBER)
        for x in (163.0, 167.0):
            _b(b, x - 0.3, x + 0.3, y, y + 1.0, z - 0.5, z + 0.5, TIMBER_D)
    b.rig("davinci_lunch", 165.0, y + 2.9, 78.0)
    # the washing, and the storks on the mill's tall chimney
    for x in (136.0, 143.0):
        _b(b, x - 0.25, x + 0.25, y, y + 7.6, 87.3, 87.8, TIMBER_D)
    b.rig("davinci_washing", 136.0, y + 7.2, 87.5, q=[143.0, y + 7.2, 87.5], n=4, seed=2)
    _b(b, 170.0, 174.0, y, y + 15.0, 100.0, 104.0, BRICK, wrap=True, decal="davinci_brick")
    _b(b, 169.3, 174.7, y + 15.0, y + 16.2, 99.3, 104.7, STONE_L)
    b.cyl([172.0, y + 16.9, 102.0], [6.2, 1.4, 6.2], TIMBER_D)
    b.rig("davinci_storks", 172.0, y + 17.6, 102.0)
    # the plank bridge to the pier
    for k, (za, zb, h) in enumerate(((60.8, 51.4, y), (51.4, 42.0, y + 1.0), (42.0, 32.4, y + 2.0))):
        for j in range(5):
            w = (za - zb) / 5.0
            _b(b, 146.0, 152.0, h - 0.8, h, za - (j + 1) * w, za - j * w, (TIMBER_L, TIMBER_M)[(j + k) % 2], studs=True)
        for x in (146.2, 151.8):
            _fence(b, x, za - 0.5, x, zb + 0.5, h, 2.6, pitch=4.4)
    for z in (55.0, 40.0):
        for x in (145.6, 152.4):
            _b(b, x - 0.7, x + 0.7, HILL, y - 0.8, z - 0.7, z + 0.7, TIMBER)
        for h in (18.0, 34.0):
            _b(b, 145.0, 153.0, h - 0.5, h + 0.5, z - 0.5, z + 0.5, TIMBER_D, collide=False)
        _rod(b, (145.6, 3.0, z), (152.4, 17.6, z), 0.6, TIMBER_D)
        _rod(b, (152.4, 18.4, z), (145.6, 33.6, z), 0.6, TIMBER_D)
        _rod(b, (145.6, 34.4, z), (152.4, 50.4, z), 0.6, TIMBER_D)


def _mill_yard(c: Course, rng: random.Random) -> None:
    """Round the mill: the channel that feeds its great wheel, the pond the
    water falls in, geese, a lane of olives."""
    b = c.b
    y = HILL
    # the channel on its arches along the south side
    for k in range(4):
        x = 161.0 + k * 11.0
        _b(b, x - 1.6, x + 1.6, y, 36.0, 114.4, 119.6, STONE, wrap=True, decal="davinci_stone")
    _b(b, 153.0, 197.6, 36.0, 37.2, 113.6, 120.4, STONE_D)
    for z0, z1 in ((113.6, 114.6), (119.4, 120.4)):
        _b(b, 153.0, 197.6, 37.2, 39.4, z0, z1, STONE_L)
    _b(b, 152.6, 197.6, 37.2, 38.6, 114.6, 119.4, WATER, material="glass", collide=False)
    b.rig("davinci_race", 153.0, 38.7, 117.0, w=44.0, d=4.6)
    b.rig("davinci_millwheel", 142.0, 21.0, 117.0, r=15.0)
    _b(b, 140.2, 143.8, y, 20.0, 121.4, 123.2, STONE, wrap=True, decal="davinci_stone")
    b.cyl([142.0, 21.0, 117.4], [2.0, 11.0, 2.0], IRON, r=[math.pi / 2.0, 0.0, 0.0], collide=False, material="metal")
    b.cyl([142.0, y + 0.2, 126.0], [44.0, 0.4, 22.0], STONE_D, collide=False)
    b.cyl([142.0, y + 0.32, 126.0], [41.0, 0.4, 19.0], WATER, collide=False, material="glass")
    b.rig("davinci_ducks", 150.0, y + 0.55, 127.0, r=5.0, n=4, fowl="duck", seed=7)
    for k in range(5):
        _olive(b, 186.0 + (k % 2) * 6.0, y, 40.0 + k * 13.0, 1.6, k, True)
    for x, z in ((118.0, 134.0), (124.0, 137.0), (172.0, 134.0), (184.0, 128.0)):
        _cypress(b, x, y, z, 20.0, int(x), True)
    for k in range(3):
        _haystack(b, 100.0 + k * 11.0, y, 42.0 + (k % 2) * 5.0, 1.1)


# ========================================================== the pier, the screws
def _pier(c: Course, rng: random.Random) -> int:
    """The pier: the water-screw, the plank bridge and the second page all end
    on it; the aerial screws dock at its far side."""
    b = c.b
    y = PIER_Y
    x0, x1, z0, z1 = 140.0, 180.0, 4.0, 32.4
    _planks(c, x0, x1, z0, z1, y, along="z", colours=("#e6d0a0", "#dcc08c"), trim=STONE_L, skip=("z1",))
    for a, e in ((x0 - 0.2, 146.0), (152.0, x1 + 0.2)):
        _b(b, a, e, y - 0.6, y, z1, z1 + 0.2, STONE_L, collide=False)
    _panels(b, x0 + 3.0, x1 - 3.0, -30.0, y - DECK_T - 1.6, z0 + 3.0, 31.0, 3, 5, 2,
            lambda j, side, n: ((STONE, STONE_D)[(j + n) % 2], "davinci_stone" if (n + j) % 3 else "davinci_brick"))
    _b(b, x0 + 1.5, x1 - 1.5, y - DECK_T - 1.6, y - DECK_T, z0 + 1.5, z1 - 0.6, STONE_L)
    for k in range(4):
        _b(b, x0 + 2.4, x1 - 2.4, -30.0 + (k + 1) * 16.2 - 0.55, -30.0 + (k + 1) * 16.2 + 0.55, z0 + 2.4, 31.6, STONE_L,
           collide=False)
    _fence(b, 143.0, z0 + 0.5, x1 - 0.5, z0 + 0.5, y, knob=GOLD)
    _fence(b, x1 - 0.5, z0 + 1.0, x1 - 0.5, z1 - 0.6, y, knob=GOLD)
    _fence(b, 153.6, z1 - 0.5, 168.4, z1 - 0.5, y)
    _fence(b, 140.5, z1 - 0.5, 145.0, z1 - 0.5, y)
    _fence(b, 140.5, z1 - 1.0, 140.5, 24.6, y)
    _fence(b, 140.5, 11.4, 140.5, z0 + 0.6, y)
    c.node(SCREW_X, y, 27.6)
    c.node(166.0, y, 19.0)
    _gate(c, 160.0, y, 18.0, "the mill", yaw=-math.pi / 2.0, r=6.0)
    c.power(172.0, y, 9.0)
    b.rig("davinci_capstan", 150.0, y, 9.6, seed=3)
    _crate(b, 176.0, y, 12.0)
    _crate(b, 175.6, y, 15.6, 2.8, TIMBER_M)
    _barrel(b, 176.4, y, 19.4)
    _pot(b, 143.0, y, 29.6, 1.0, "lemon")
    _pot(b, 143.0, y, 7.0, 1.0, "lemon")
    # the aerial screws, going round: up to the gear tower, down on the far lane
    lift = c.mover([(134.4, y, 18.0), (131.6, 60.0, 8.0), (120.0, 76.0, -14.0), (112.0, TOWER_Y, -26.4), (104.0, 88.0, -19.0),
                    (98.0, 83.0, 2.0), (108.0, 62.0, 26.0), (124.0, 51.0, 32.0), (131.6, 51.0, 27.0)],
                   size=(9.0, 9.0), speed=13.0, dwell=1.7, loop=True, stops=(0, 3), n=3, thick=0.9, look="davinci_screw",
                   start=(143.4, y, 18.0))
    return lift


# ========================================================= the gear tower, bridge
def _tall(b: ArenaArea, x0: float, x1: float, z0: float, z1: float, foot: float, top: float, colours: Sequence[str],
          n: int = 6, wide: int = 2, crown: float = 1.6) -> None:
    """One of the great towers: storeys in panels, a course of stone between
    each, and a corbelled head (the deck on it is the caller's)."""
    looks = ("davinci_brick", "davinci_stone")
    _panels(b, x0, x1, foot, top - 5.0, z0, z1, wide, n, wide,
            lambda j, side, k: (colours[(j + k) % len(colours)], looks[(j + k + side) % 2]))
    for j in range(1, n):
        y = foot + (top - 5.0 - foot) * j / n
        _b(b, x0 - 0.7, x1 + 0.7, y - 0.7, y + 0.7, z0 - 0.7, z1 + 0.7, STONE_L, collide=False)
    _b(b, x0 - crown * 0.4, x1 + crown * 0.4, top - 5.0, top - 2.6, z0 - crown * 0.4, z1 + crown * 0.4, colours[0])
    _b(b, x0 - crown, x1 + crown, top - 2.6, top, z0 - crown, z1 + crown, STONE_L)
    for x in (x0 - crown * 0.7, x1 + crown * 0.7):
        for k in range(5):
            z = z0 + (k + 0.5) * (z1 - z0) / 5.0
            _b(b, x - 0.8, x + 0.8, top - 6.6, top - 2.6, z - 0.9, z + 0.9, STONE_L, collide=False)
    for z in (z0 - crown * 0.7, z1 + crown * 0.7):
        for k in range(5):
            x = x0 + (k + 0.5) * (x1 - x0) / 5.0
            _b(b, x - 0.9, x + 0.9, top - 6.6, top - 2.6, z - 0.8, z + 0.8, STONE_L, collide=False)


def _gear_tower(c: Course, rng: random.Random) -> None:
    """Where the aerial screws set you down, and three gears on shafts as tall
    as steeples that turn you on to the next tower."""
    b = c.b
    y = TOWER_Y
    _tall(b, 99.6, 124.4, -58.4, -33.6, -60.0, y - DECK_T, (BRICK, "#d8804c", BRICK_D))
    _planks(c, 98.0, 126.0, -60.0, -32.0, y, along="z", under=False, colours=("#d8c294", "#ccb482"))
    _crenels(b, 98.0, 126.0, -60.0, -32.0, y, BRICK, 5.0, 3.0, 1.3, "ne")
    _crenels(b, 118.6, 126.0, -60.0, -32.0, y, BRICK, 5.0, 3.0, 1.3, "s")
    _crenels(b, 98.0, 105.4, -60.0, -32.0, y, BRICK, 5.0, 3.0, 1.3, "s")
    _fence(b, 98.4, -33.6, 98.4, -40.0, y)
    b.rig("davinci_train", 116.0, y + 7.0, -56.8, w=13.0, posts=1)
    for x in (110.0, 122.0):
        _b(b, x - 0.6, x + 0.6, y, y + 12.0, -58.0, -56.8, TIMBER)
    _b(b, 109.0, 123.0, y + 12.0, y + 13.0, -58.2, -56.6, TIMBER_D)
    b.rig("davinci_pennant", 122.0, y + 13.0, -57.4, h=12.0, c=AZURE, seed=4)
    b.rig("davinci_flagger", 122.0, y, -37.0, yaw=0.0, seed=17)
    wheels = ((87.6, 85.5, -48.0, 0.72), (72.5, 87.0, -58.0, -0.72), (57.4, 88.5, -68.4, 0.72))
    gears = []
    for k, (x, h, z, w) in enumerate(wheels):
        gears.append(c.machine("davinci_gear", p=b.at(x, h, z), r=8.0, th=1.4, w=w, ph=k * 0.2, look="",
                               c=[("#e0b070", TIMBER_L, "#e0b070")[k], VERM, BRASS, TIMBER_D]))
        foot = -60.0 if x > 58.0 else VALLEY
        b.cyl([x, (foot + h - 1.5) / 2.0, z], [4.2, h - 1.5 - foot, 4.2], TIMBER)
        for q in range(1, 7):
            b.cyl([x, foot + (h - 1.5 - foot) * q / 7.0, z], [5.2, 1.4, 5.2], IRON, collide=False, material="metal")
        b.cyl([x, h - 2.6, z], [6.4, 2.0, 6.4], IRON, collide=False, material="metal")
        b.cyl([x, foot + 5.0, z], [16.0, 10.0, 16.0], STONE, decal="davinci_stone")["dw"] = 1
        for s in range(4):
            a = s * math.pi / 2.0 + 0.6
            _rod(b, (x + math.cos(a) * 6.0, foot + 10.0, z + math.sin(a) * 6.0), (x, foot + 46.0, z), 1.6, TIMBER_D)
    c.node(112.0, y, -37.0)
    c.node(100.4, y, -45.6, JUMP, m=gears[0])
    c.node(88.6, 85.5, -47.4, WALK, m=gears[0])
    c.node(82.2, 85.5, -51.8, JUMP, m=gears[:2])
    c.node(76.4, 87.0, -55.4, WALK, m=gears[1])
    c.node(67.2, 87.0, -61.8, JUMP, m=gears[1:])
    c.node(61.4, 88.5, -65.6, WALK, m=gears[2])
    c.node(52.0, 88.5, -70.6, JUMP, m=gears[2])


# ========================================================== the great crossbow
def _crossbow(c: Course, rng: random.Random) -> int:
    """The crossbow tower: the giant crossbow of the notebooks on its six
    canted wheels, aimed over the town.  You are the bolt."""
    b = c.b
    y = BOW_Y
    _tall(b, 19.6, 46.4, -92.4, -63.6, VALLEY, y - DECK_T, (STONE, STONE_D, "#d8c090"))
    _planks(c, 18.0, 48.0, -94.0, -62.0, y, along="x", under=False, colours=("#d8c294", "#ccb482"))
    _crenels(b, 18.0, 48.0, -94.0, -62.0, y, STONE, 5.0, 3.0, 1.3, "ns")
    _crenels(b, 18.0, 48.0, -94.0, -80.4, y, STONE, 5.0, 3.0, 1.3, "e")
    z = -78.0
    # its stock: the channel the bolt runs in, on a bed of beams
    _b(b, 19.6, 37.4, y, y + 1.4, z - 3.0, z + 3.0, TIMBER, studs=True)
    for s in (-1.0, 1.0):
        _b(b, 18.6, 33.0, y + 1.4, y + 2.6, z + s * 2.6 - 0.4, z + s * 2.6 + 0.4, TIMBER_D)
        _b(b, 19.0, 39.0, y, y + 0.8, z + s * 4.6 - 0.6, z + s * 4.6 + 0.6, TIMBER_D)
    _b(b, 17.4, 21.0, y + 0.4, y + 3.6, z - 4.4, z - 3.0, IRON, material="metal")
    _b(b, 17.4, 21.0, y + 0.4, y + 3.6, z + 3.0, z + 4.4, IRON, material="metal")
    bow = c.machine("davinci_bow", p=b.at(35.4, y + 1.4, z), r=2.0, fuse=0.6, land=b.at(-34.0, MAN_Y + 0.2, z), secs=2.3,
                    g=0.5, look="", nose=b.at(19.0, y + 3.0, z), box=None)
    b.rig("davinci_bowwheels", 28.0, y, z)
    b.rig("davinci_winder", 41.4, y, -86.4, yaw=-1.4, seed=5)
    _board(b, 47.0, y - 3.4, -68.0, 9.0, 2.6, _text("YOU ARE THE BOLT", PARCH, SEPIA, 3.5), "x+", PARCH, TIMBER)
    for k in range(3):                          # the bolts it was meant for, stacked
        for j in range(3 - k):
            b.cyl([26.0, y + 0.6 + k * 1.0, -90.6 + j * 1.2 + k * 0.6], [1.0, 13.0, 1.0], TIMBER_L,
                  r=[0.0, 0.0, math.pi / 2.0], collide=False)
    _b(b, 20.0, 32.0, y, y + 2.8, -91.6, -87.4, TIMBER_M)
    _barrel(b, 45.4, y, -65.0)
    _crate(b, 21.0, y, -65.4)
    b.rig("davinci_pennant", 19.4, y + 3.0, -92.8, h=11.0, c=VERM, seed=7)
    b.rig("davinci_pennant", 46.6, y + 3.0, -92.8, h=11.0, c=GOLD, seed=8)
    c.node(45.4, y, -74.0)
    _gate(c, 43.0, y, z + 1.0, "the gear bridge", yaw=-math.pi / 2.0, r=4.2)
    c.node(39.4, y, z, WALK, m=bow)
    c.power(24.0, y, -67.0)
    return bow


# ====================================================== the figure in the square
def _figure(c: Course, rng: random.Random) -> List[int]:
    """The figure's pier: the famous drawing built full size in timber and
    brass, twice over -- standing in its square with its legs opening and
    shutting, and spread in its circle, turning."""
    b = c.b
    y = MAN_Y
    x0, x1, z0, z1 = -86.0, -22.0, -93.0, -63.0
    _tall(b, -68.0, -40.0, -92.0, -64.0, VALLEY, y - DECK_T, (ROSE, OCHRE, "#e8a078"), wide=2)
    _planks(c, x0, x1, z0, z1, y, colours=("#e6d0a0", "#dcc08c"), under=True, trim=VERM)
    for x in (-80.0, -28.0):
        for z in (-90.0, -66.0):
            _rod(b, (x, y - 2.0, z), (-68.6 if x < -50.0 else -39.4, y - 24.0, z), 1.6, TIMBER_D)
    b.box([-33.0, y + 0.03, -78.0], [18.0, 0.06, 18.0], PARCH, collide=False)
    b.box([-33.0, y + 0.07, -78.0], [17.6, 17.6, 0.02], PARCH, r=[-math.pi / 2.0, math.pi / 2.0, 0.0], collide=False,
          decal="davinci_target")
    for z in (z0 + 0.5, z1 - 0.5):
        _fence(b, -48.0, z, x1 - 0.6, z, y, knob=GOLD)
        _fence(b, -61.0, z, -53.0, z, y, knob=GOLD)
        _fence(b, x0 + 0.6, z, -66.0, z, y, knob=GOLD)
    z = -78.0
    # the square: a frame round the way, its corners braced
    for s in (-1.0, 1.0):
        _b(b, -51.6, -48.4, y, y + 27.0, z + s * 13.4 - 1.4, z + s * 13.4 + 1.4, TIMBER)
        _b(b, -52.0, -48.0, y, y + 1.6, z + s * 13.4 - 1.9, z + s * 13.4 + 1.9, STONE)
        _rod(b, (-50.0, y + 19.5, z + s * 12.2), (-50.0, y + 26.6, z + s * 5.2), 1.0, BRASS, material="metal")
        for h in (6.0, 13.0, 20.0):
            _b(b, -51.9, -48.1, y + h, y + h + 0.7, z + s * 13.4 - 1.6, z + s * 13.4 + 1.6, BRASS, collide=False,
               material="metal")
    _b(b, -51.6, -48.4, y + 27.0, y + 29.6, z - 15.4, z + 15.4, TIMBER_D)
    _board(b, -48.4, y + 28.3, z, 20.0, 2.0, "davinci_mirrored", "x+", PARCH, "")
    legs = c.machine("davinci_figure", p=b.at(-50.0, y, z), mode="legs", h=12.6, r=12.4, th=1.35, d=1.3, foot=7.6,
                     period=3.6, force=26.0, look="", box=None)
    # the circle: the same height, a ring of brass on a timber cradle
    for s in (-1.0, 1.0):
        _b(b, -64.6, -61.4, y, y + 9.0, z + s * 13.4 - 1.4, z + s * 13.4 + 1.4, TIMBER)
        _b(b, -65.0, -61.0, y, y + 1.6, z + s * 13.4 - 1.9, z + s * 13.4 + 1.9, STONE)
        _rod(b, (-63.0, y + 8.6, z + s * 13.6), (-63.0, y + 24.0, z + s * 10.2), 1.2, TIMBER_D)
    n = 26
    for k in range(n):
        a = (k + 0.5) / n * math.tau
        if math.cos(a) < -0.86:
            continue                                 # (open at the foot: that is the way)
        b.box([-63.0, y + 13.0 + math.cos(a) * 13.0, z + math.sin(a) * 13.0], [2.4, 1.3, 3.3], BRASS, r=[-a, 0.0, 0.0],
              collide=False, material="metal")
    wheel = c.machine("davinci_figure", p=b.at(-63.0, y, z), mode="wheel", h=13.0, r=11.6, th=1.3, d=1.2, n=4, w=-1.05,
                      ph=0.4, force=26.0, look="", box=None)
    b.rig("davinci_measurer", -56.6, y, -67.4, yaw=2.6, seed=1)
    b.rig("davinci_flagger", -40.0, y, -66.0, yaw=0.6, seed=21, wave=1)
    _pot(b, -24.6, y, -90.0, 1.0, "lemon")
    _pot(b, -24.6, y, -66.0, 1.0, "lemon")
    c.node(-33.0, y, z)
    c.node(-45.4, y, z, WALK, m=legs)
    c.node(-56.4, y, z, WALK, m=wheel)
    c.node(-69.6, y, z)
    _gate(c, -75.0, y, z, "the figure", yaw=-math.pi / 2.0, r=5.4)
    c.power(-70.0, y, -89.4)
    return [legs, wheel]


# ==================================================== the parchment gallery
def _page_wall(b: ArenaArea, axis: str, at: float, lo: float, hi: float, y: float, h: float, pages: Sequence[str],
               face: str, drop: float = 5.0) -> None:
    """Great sheets of parchment hung side by side from a rail: the gallery's
    wall."""
    n = len(pages)
    w = (hi - lo) / n
    out = 1.0 if face.endswith("+") else -1.0
    for k, page in enumerate(pages):
        a, e = lo + k * w + 0.5, lo + (k + 1) * w - 0.5
        for q, decal in ((0.0, page), (out * -0.16, "davinci_writing")):
            turn = {"z": (0.0 if out > 0 else math.pi), "x": (math.pi / 2.0 if out > 0 else -math.pi / 2.0)}[
                "z" if axis == "x" else "x"] + (0.0 if q == 0.0 else math.pi)
            p = [(a + e) / 2.0, y + h / 2.0 - drop, at + q] if axis == "x" else [at + q, y + h / 2.0 - drop, (a + e) / 2.0]
            b.box(p, [e - a, h, 0.16], (PARCH, "#f2dca6", "#fbecc4")[k % 3], r=[0.0, turn, 0.0], decal=decal,
                  collide=False)
        for u in (a, e):
            size = 0.55
            p = [u, y + h - drop + 0.3, at] if axis == "x" else [at, y + h - drop + 0.3, u]
            b.box(p, [size, 1.3, size], BRASS, collide=False, material="metal")
    if axis == "x":
        _b(b, lo - 1.0, hi + 1.0, y + h - drop + 0.7, y + h - drop + 1.8, at - 0.4, at + 0.4, TIMBER_D, collide=False)
        _b(b, lo - 1.0, hi + 1.0, y - drop - 0.5, y - drop + 0.3, at - 0.5, at + 0.5, TIMBER_D, collide=False)
    else:
        _b(b, at - 0.4, at + 0.4, y + h - drop + 0.7, y + h - drop + 1.8, lo - 1.0, hi + 1.0, TIMBER_D, collide=False)
        _b(b, at - 0.5, at + 0.5, y - drop - 0.5, y - drop + 0.3, lo - 1.0, hi + 1.0, TIMBER_D, collide=False)


def _gallery(c: Course, rng: random.Random) -> List[int]:
    """The parchment gallery: two runs between walls of hung pages, with no
    floor at all until the quill draws one."""
    b = c.b
    ids = []
    # the first run, west from the figure's pier to the corner tower
    y0, y1 = MAN_Y, CORNER_Y
    steps = []
    for k in range(5):
        steps.append(b.at(-89.9 - k * 7.6, y0 + 0.4 + k * 0.6, -78.0) + [7.4, 7.4])
    ids.append(c.machine("davinci_ink", steps=steps, tau=0.40, hold=2.7, period=4.8, look="", quill=1))
    c.node(-83.8, y0, -78.0, WALK, m=ids[0])
    _page_wall(b, "x", -87.6, -126.0, -86.4, y0 + 1.0, 15.0, ("davinci_p4", "davinci_p0", "davinci_p7"), "z+")
    _page_wall(b, "x", -68.4, -126.0, -86.4, y0 + 1.0, 9.0, ("davinci_p9", "davinci_p2", "davinci_p11"), "z-", 7.0)
    for x in (-87.0, -99.8, -112.6, -125.4):
        for z in (-87.6, -68.4):
            top = y0 + (11.7 if z < -80.0 else 3.7)
            _b(b, x - 0.5, x + 0.5, y0 - 9.0, top, z - 0.5, z + 0.5, TIMBER, collide=False)
        _b(b, x - 0.5, x + 0.5, y0 - 9.6, y0 - 8.6, -88.0, -68.0, TIMBER_D, collide=False)
    _b(b, -126.0, -86.0, y0 - 10.6, y0 - 9.6, -86.0, -84.6, TIMBER_D, collide=False)
    _b(b, -126.0, -86.0, y0 - 10.6, y0 - 9.6, -71.4, -70.0, TIMBER_D, collide=False)
    # the corner: a slim tower with a turret's roof on posts
    _tall(b, -137.0, -127.0, -84.0, -74.0, -60.0, y1 - DECK_T, (OCHRE, PLASTER, "#e8b070"), n=7, wide=1, crown=2.0)
    _planks(c, -140.0, -124.0, -86.0, -70.0, y1, along="z", under=False, colours=("#e6d0a0", "#dcc08c"))
    for x in (-139.2, -124.8):
        for z in (-85.2, -70.8):
            _b(b, x - 0.6, x + 0.6, y1, y1 + 13.0, z - 0.6, z + 0.6, TIMBER)
    _b(b, -140.6, -123.4, y1 + 13.0, y1 + 14.0, -86.6, -69.4, TIMBER_D)
    _roof(b, -140.6, -123.4, -86.6, -69.4, y1 + 14.0, 5.0, TERRA, "x", 0.8)
    _lantern(b, -132.0, y1 + 13.0, -78.0, 1.5)
    _fence(b, -139.4, -84.4, -139.4, -71.6, y1)
    _fence(b, -138.4, -85.4, -125.6, -85.4, y1)
    _pot(b, -137.0, y1, -83.0, 0.9, "lemon")
    b.rig("davinci_cat", -137.4, y1, -73.4, yaw=2.2, seed=6, mode="sit")
    c.node(-127.6, y1, -78.0)
    # the second run, south to the perch
    steps = []
    for k in range(6):
        steps.append(b.at(-132.0, y1 + 0.3 + k * 0.7, -65.7 + k * 8.28) + [7.4, 8.0])
    ids.append(c.machine("davinci_ink", steps=steps, tau=0.42, hold=2.9, period=5.2, ph=1.3, look="", quill=1))
    c.node(-132.0, y1, -72.0, WALK, m=ids[1])
    _page_wall(b, "z", -142.0, -68.4, -22.0, y1 + 1.4, 15.0, ("davinci_p6", "davinci_p10", "davinci_p5", "davinci_p1"), "x+")
    _page_wall(b, "z", -122.0, -68.4, -40.0, y1 + 1.4, 9.0, ("davinci_p8", "davinci_p3"), "x-", 7.0)
    for z in (-68.0, -56.8, -45.2, -33.8, -22.4):
        for x in (-142.0, -122.0):
            if x > -130.0 and z > -40.0:
                continue
            top = y1 + (12.1 if x < -130.0 else 4.1)
            _b(b, x - 0.5, x + 0.5, y1 - 9.0, top, z - 0.5, z + 0.5, TIMBER, collide=False)
        _b(b, -142.4, -121.6, y1 - 9.6, y1 - 8.6, z - 0.5, z + 0.5, TIMBER_D, collide=False)
    for x in (-139.7, -124.3):
        _b(b, x - 0.7, x + 0.7, y1 - 10.6, y1 - 9.6, -70.0, -22.0, TIMBER_D, collide=False)
    return ids


# ============================================================ the great bird
BIRD = (-115.8, -38.0, 8.0)                       # its back: tail, neck, and where along z


def _perch(c: Course, rng: random.Random) -> None:
    """The perch the great bird is moored to: a deck of timber on the tallest
    trestle there is."""
    b = c.b
    y = PERCH_Y
    _planks(c, -142.0, -116.4, -20.0, 20.0, y, along="x")

    def foot(x: float, z: float) -> float:
        return -45.5 if z < -6.0 else (-29.5 if z < 12.0 else -13.5)
    _trestle(b, (-140.0, -129.0, -118.4), (-18.0, 0.0, 18.0), y - DECK_T, foot, w=2.0, pitch=17.0)
    _fence(b, -141.4, -19.4, -141.4, 19.4, y)
    _fence(b, -140.8, 19.4, -117.0, 19.4, y)
    _fence(b, -126.6, -19.4, -117.0, -19.4, y)
    _fence(b, -117.0, -18.8, -117.0, 1.6, y)
    _fence(b, -117.0, 14.4, -117.0, 18.8, y)
    c.node(-132.0, y, -15.4)
    _gate(c, -132.0, y, -9.0, "the parchment gallery", yaw=0.0, r=5.6)
    c.node(-131.0, y, -6.6)
    b.rig("davinci_flagger", -120.0, y, 17.0, yaw=0.9, seed=25)
    b.rig("davinci_winder", -137.4, y, 14.6, yaw=1.6, seed=9)
    _crate(b, -138.4, y, -16.6)
    _barrel(b, -138.6, y, -12.8)
    b.rig("davinci_sock", -140.4, y, 5.0, h=10.0)
    _board(b, -117.4, y + 1.6, -8.0, 8.0, 2.2, _text("DUCK WHEN IT FLAPS", PARCH, SEPIA, 3.6), "x-", PARCH, TIMBER)
    c.power(-122.0, y, -14.0)
    for z in (1.0, 15.0):
        _b(b, -117.6, -116.2, y, y + 6.0, z - 0.6, z + 0.6, TIMBER)
        b.sphere([-116.9, y + 6.6, z], [1.7, 1.7, 1.7], GOLD, collide=False, material="metal")


def _great_bird(c: Course, rng: random.Random) -> int:
    """The great bird itself: ten boards along its back from its tail to its
    neck, wicker screens on three of them.  Everything else of it -- ribs,
    wings, the crew at their pedals -- the browser draws round these."""
    b = c.b
    x0, x1, z = BIRD
    n = 10
    long = (x1 - x0) / n
    wide = (7.0, 8.0, 9.4, 10.0, 10.0, 10.0, 10.0, 9.4, 8.0, 7.0)
    segs = [b.at(x0 + (k + 0.5) * long, PERCH_Y + 0.9 + k * 1.42, z) + [round(long, 3), wide[k]] for k in range(n)]
    walls = [[2, -1.7, 6.0], [5, 1.8, 6.4], [8, -1.6, 5.0]]
    bird = c.machine("davinci_bird", segs=segs, walls=walls, period=3.6, gust=0.24, push=27.0, lift=11.0, heave=0.7, look="",
                     box=None)
    c.node(-119.4, PERCH_Y, 8.0, WALK)
    c.ride(bird, 2, WALK, at=(1.6, -1.7))
    c.ride(bird, 3, WALK, at=(0.0, 2.6))
    c.ride(bird, 5, WALK, at=(1.4, 1.8))
    c.ride(bird, 6, WALK, at=(0.0, -2.8))
    c.ride(bird, 8, WALK, at=(1.4, -1.6))
    c.ride(bird, 9, JUMP, at=(1.6, 2.2))
    return bird


# ================================================================ the dome
def _scaffold(c: Course, rng: random.Random) -> int:
    """Round the top of the dome: the builders' scaffold, half a turn of it, a
    block of marble swinging from their crane across the way -- and the deck
    round the lantern where it all ends."""
    b = c.b
    cx, cz = DUOMO
    y0 = 112.6
    _planks(c, -34.0, -23.8, 0.0, 16.0, y0, along="z")
    rows = ((-19.4, 27.4, 115.0, 9.6, 9.6), (0.0, 31.6, 117.6, 15.0, 10.4), (18.6, 26.0, 120.0, 9.0, 9.0),
            (23.4, 9.0, 122.6, 9.4, 14.0))
    for k, (x, z, y, w, d) in enumerate(rows):
        _planks(c, x - w / 2.0, x + w / 2.0, z - d / 2.0, z + d / 2.0, y, along="x" if w > d else "z")
    # what holds it up: poles down to the tiles, putlogs into them
    for x, z, top in ((-32.8, 1.4, y0), (-32.8, 14.6, y0), (-25.0, 1.4, y0), (-25.0, 14.6, y0), (-23.4, 31.4, 115.0),
                      (-15.6, 31.4, 115.0), (-23.4, 23.4, 115.0), (-6.4, 36.0, 117.6), (6.4, 36.0, 117.6),
                      (-6.4, 27.4, 117.6), (6.4, 27.4, 117.6), (22.4, 29.8, 120.0), (14.8, 29.8, 120.0),
                      (22.4, 22.2, 120.0), (27.4, 2.8, 122.6), (27.4, 15.2, 122.6), (19.4, 2.8, 122.6), (19.4, 15.2, 122.6)):
        d = max(abs((x - cx) * math.sin(k * math.pi / 4.0) + (z - cz) * math.cos(k * math.pi / 4.0)) for k in range(4))
        f = min(1.0, d / DOME_R)
        base = DOME_FOOT + DOME_RISE * math.sqrt(max(0.0, 1.0 - f * f)) - 0.6
        _b(b, x - 0.45, x + 0.45, base, top - DECK_T, z - 0.45, z + 0.45, TIMBER, collide=False)
    for a, e in (((-32.8, 96.0, 1.4), (-25.0, 111.0, 1.4)), ((-32.8, 96.0, 14.6), (-25.0, 111.0, 14.6)),
                 ((-32.8, 97.0, 1.4), (-32.8, 111.0, 14.6)), ((-23.4, 101.0, 31.4), (-15.6, 113.6, 31.4)),
                 ((-6.4, 104.0, 36.0), (6.4, 116.0, 36.0)), ((27.4, 108.0, 2.8), (27.4, 121.0, 15.2))):
        _rod(b, a, e, 0.6, TIMBER_D)
    # the top: a collar of marble on the oculus, the deck, the lantern on it
    b.cyl([cx, 121.4, cz], [27.0, 7.0, 27.0], MARBLE, collide=False, decal="davinci_marble")["dw"] = 1
    b.cyl([cx, 118.6, cz], [30.0, 1.6, 30.0], MARBLE_P, collide=False)
    _planks(c, -17.0, 17.0, -9.0, 25.0, TOP_Y, along="x", colours=("#f4ead0", "#e8d8b0"), trim=GOLD, under=False)
    b.box([cx, TOP_Y - DECK_T - 0.7, cz], [31.0, 1.4, 31.0], STONE_L, collide=False)
    for s in (-1.0, 1.0):
        for u in (-1.0, 1.0):
            _rod(b, (cx + s * 15.6, TOP_Y - 1.6, cz + u * 15.6), (cx + s * 11.0, 118.0, cz + u * 11.0), 1.0, TIMBER_D)
    _fence(b, -16.5, -8.5, -0.6, -8.5, TOP_Y, knob=GOLD, colour=MARBLE, post=MARBLE)
    _fence(b, 7.6, -8.5, 16.5, -8.5, TOP_Y, knob=GOLD, colour=MARBLE, post=MARBLE)
    _fence(b, -16.5, 24.5, 16.5, 24.5, TOP_Y, knob=GOLD, colour=MARBLE, post=MARBLE)
    _fence(b, -16.5, -8.0, -16.5, 24.0, TOP_Y, knob=GOLD, colour=MARBLE, post=MARBLE)
    _fence(b, 16.5, -8.0, 16.5, 2.0, TOP_Y, knob=GOLD, colour=MARBLE, post=MARBLE)
    _fence(b, 16.5, 16.0, 16.5, 24.0, TOP_Y, knob=GOLD, colour=MARBLE, post=MARBLE)
    for k in range(8):
        a = (k + 0.5) * math.pi / 4.0
        x, z = cx + math.sin(a) * 9.6, cz + math.cos(a) * 9.6
        _b(b, x - 1.0, x + 1.0, TOP_Y, TOP_Y + 1.2, z - 1.0, z + 1.0, MARBLE_G)
        _b(b, x - 0.75, x + 0.75, TOP_Y + 1.2, TOP_Y + 13.0, z - 0.75, z + 0.75, MARBLE)
        _b(b, x - 1.1, x + 1.1, TOP_Y + 13.0, TOP_Y + 14.0, z - 1.1, z + 1.1, MARBLE_P)
        e = (k + 1.0) * math.pi / 4.0
        b.box([cx + math.sin(e) * 8.9, TOP_Y + 14.7, cz + math.cos(e) * 8.9], [8.6, 1.6, 2.2], MARBLE, r=[0.0, e, 0.0],
              collide=False)
    b.cyl([cx, TOP_Y + 15.9, cz], [23.0, 1.0, 23.0], MARBLE_G, collide=False)
    b.cone([cx, TOP_Y + 22.4, cz], [20.0, 12.0, 20.0], TERRA, collide=False, decal="davinci_tiles")["dw"] = 1
    b.sphere([cx, TOP_Y + 30.0, cz], [5.0, 5.0, 5.0], GOLD, collide=False, material="metal")
    _b(b, cx - 0.3, cx + 0.3, TOP_Y + 32.0, TOP_Y + 39.0, cz - 0.3, cz + 0.3, GOLD, collide=False, material="metal")
    _b(b, cx - 1.7, cx + 1.7, TOP_Y + 36.0, TOP_Y + 36.6, cz - 0.3, cz + 0.3, GOLD, collide=False, material="metal")
    b.rig("davinci_flame", cx, TOP_Y + 12.4, cz)
    b.rig("davinci_builders", -13.6, TOP_Y, 21.0, seed=1)
    b.rig("davinci_crane", 8.0, TOP_Y, 21.6, q=[0.0, 139.0, 31.6])
    block = c.machine("davinci_weight", pivot=b.at(0.0, 139.0, 31.6), len=18.6, axis="z", amp=0.62, period=3.0,
                      head=[4.6, 4.2, 4.6], force=30.0, up=14.0, ph=0.6, look="", what="block")
    c.node(-28.4, y0, 9.6)
    c.node(-24.4, y0, 14.2, JUMP)
    c.node(-19.4, 115.0, 27.0)
    c.node(-16.2, 115.0, 29.6, JUMP, m=block)
    c.node(-5.0, 117.6, 31.8, WALK, m=block)
    c.node(6.0, 117.6, 31.0, JUMP)
    c.node(18.6, 120.0, 26.0)
    c.node(20.6, 120.0, 23.0, JUMP)
    c.node(23.4, 122.6, 13.0)
    c.node(20.4, 122.6, 9.0, JUMP)
    c.node(13.6, TOP_Y, 9.0)
    _gate(c, cx, TOP_Y, cz, "the lantern", yaw=math.pi / 4.0, r=6.6, finish=True)
    c.node(0.5, TOP_Y, cz + 0.4)
    return block


# ================================================== eureka, and the other ways
def _mark(b: ArenaArea, x: float, y: float, z: float, how: int = WALK, **extra: Any) -> Dict[str, Any]:
    entry: Dict[str, Any] = {"i": 0, "seg": 0, "p": b.at(x, y, z), "how": how}
    entry.update(extra)
    return entry


def _eureka(c: Course, ferry: int, buckets: int) -> None:
    """What EUREKA! draws -- three runs of golden steps and a golden wind --
    and the ways round that are always there: how the bots know them."""
    b = c.b
    # over the yard's south side, up to the launch tower
    yard = [(-143.4, 45.6, 100.4), (-138.4, 47.4, 105.6), (-131.6, 49.2, 107.6), (-125.0, 51.0, 108.0),
            (-118.4, 52.8, 107.4), (-112.6, 54.6, 104.6), (-108.4, 56.4, 99.6), (-107.4, 58.2, 93.4), (-106.2, 60.1, 88.0)]
    # from the gear tower past the gears, straight at the crossbow
    town = [(94.4, 84.5, -59.6), (88.8, 85.1, -63.4), (83.2, 85.7, -67.2), (77.6, 86.3, -71.0), (71.6, 86.9, -74.6),
            (65.4, 87.5, -77.4), (59.0, 88.1, -79.4), (52.4, 88.9, -80.6)]
    # and the short way round the dome
    dome = [(-29.0, 114.3, -4.0), (-25.2, 116.0, -9.0), (-19.8, 117.7, -12.6), (-13.8, 119.4, -14.4), (-7.6, 121.1, -14.8),
            (-1.4, 122.8, -14.4), (3.6, 124.4, -12.8)]
    runs, ids = [yard, town, dome], []
    for steps in runs:
        ids.append(c.machine("davinci_sketch", steps=[b.at(*q) + [6.6, 6.6] for q in steps], tw=1, look=""))
    wind = c.current((105.0, LAND_Y, 88.6), [(110.0, LAND_Y + 7.0, 80.0), (106.0, 46.0, 68.0), (116.0, 60.0, 56.0),
                                             (136.0, 66.0, 44.0), (152.0, 64.0, 26.0)], (158.0, PIER_Y, 12.0), r=4.6,
                     speed=30.0, line=False, tw=1, look="davinci_wind")

    def golden(k: int) -> List[Dict[str, Any]]:
        return [_mark(b, x, y, z, WALK, on=[ids[k], j, 0.0, 0.0]) for j, (x, y, z) in enumerate(runs[k])]

    def rect(x0: float, x1: float, z0: float, z1: float) -> List[float]:
        lo, hi = b.at(x0, 0.0, z0), b.at(x1, 0.0, z1)
        return [lo[0], hi[0], lo[2], hi[2]]
    lines = [
        # down in the cistern: over to the bucket wheel, and up on it
        {"after": 1, "odds": 100, "rect": rect(114.0, 178.0, 64.0, 110.0), "y0": 7.0, "y1": 14.0,
         "say": "wading for the bucket wheel",
         "marks": [_mark(b, 157.0, 11.4, 82.0), _mark(b, 155.4, 11.4, 78.9),
                   _mark(b, 155.4, 11.2, 73.0, on=[buckets, -1, 0.0, 1.4]), _mark(b, 159.4, LAND_Y, 81.4),
                   _mark(b, 167.4, LAND_Y, 81.4), _mark(b, 173.6, LAND_Y, 86.0)]},
        # come down short, on the haymakers' terrace: in at the cistern's door
        {"after": 1, "odds": 100, "rect": rect(58.0, 112.0, 66.0, 132.0), "y0": 8.0, "y1": 13.6,
         "say": "taking the haymakers' door",
         "marks": [_mark(b, 107.0, CIST_Y, 99.6), _mark(b, 118.6, CIST_Y, 99.6), _mark(b, 120.6, CIST_Y, 100.4, JUMP),
                   _mark(b, 127.6, CIST_Y, 102.4, JUMP), _mark(b, 134.2, CIST_Y, 105.2, JUMP),
                   _mark(b, 141.0, CIST_Y, 101.8, JUMP), _mark(b, 147.6, CIST_Y, 97.8, JUMP),
                   _mark(b, 153.4, CIST_Y, 92.6, JUMP), _mark(b, 156.4, 11.4, 84.6)]},
        # come in high, on the mill's roof: over the plank bridge
        {"after": 1, "odds": 100, "rect": rect(111.0, 181.0, 61.0, 113.0), "y0": 51.0, "y1": 53.5,
         "say": "crossing the mill's roof",
         "marks": [_mark(b, 149.0, ROOF_Y, 72.0), _mark(b, 149.0, ROOF_Y, 58.0), _mark(b, 149.0, PIER_Y, 36.0),
                   _mark(b, 150.0, PIER_Y, 26.0), _mark(b, 158.6, PIER_Y, 19.0)]},
        # EUREKA!: up the golden steps, or into the golden wind
        {"after": 0, "odds": 70, "tw": 7.0, "rect": rect(-172.0, -147.0, 72.0, 103.0), "y0": 43.0, "y1": 47.0,
         "say": "running up the golden steps",
         "marks": [_mark(b, -148.4, SHOP_Y, 98.6)] + golden(0) + [_mark(b, -99.4, LAUNCH_Y, 86.0),
                                                                      _mark(b, -93.0, LAUNCH_Y, 84.0)]},
        {"after": 1, "odds": 75, "tw": 7.0, "rect": rect(88.0, 111.0, 85.0, 111.0), "y0": 29.0, "y1": 32.0,
         "say": "leaping into the golden wind",
         "marks": [_mark(b, 105.0, LAND_Y, 88.6, JUMP, m=wind), _mark(b, 158.0, PIER_Y, 12.0), _mark(b, 160.0, PIER_Y, 17.0)]},
        {"after": 2, "odds": 70, "tw": 6.0, "rect": rect(99.0, 125.0, -59.0, -33.0), "y0": 83.0, "y1": 87.0,
         "say": "running the golden bridge",
         "marks": [_mark(b, 101.0, TOWER_Y, -56.4)] + golden(1) + [_mark(b, 45.8, BOW_Y, -79.4), _mark(b, 43.0, BOW_Y, -77.4)]},
        {"after": 5, "odds": 80, "tw": 5.0, "rect": rect(-35.0, -23.0, 0.0, 16.0), "y0": 111.6, "y1": 115.0,
         "say": "taking the golden stair",
         "marks": [_mark(b, -29.0, 112.6, 2.0)] + golden(2) + [_mark(b, 3.6, TOP_Y, -6.6), _mark(b, 0.0, TOP_Y, -4.6),
                                                                      _mark(b, 0.0, TOP_Y, 4.0)]},
    ]
    c.machine("davinci_lines", lines=lines, look="")
    c.extra["golden"] = [b.at(*q) for q in (yard[0], (105.0, LAND_Y, 88.6), town[0], dome[0])]


def _keeper(c: Course) -> None:
    """The roofs that are no way on, and the dome's tiles."""
    b = c.b
    cx, cz = DUOMO
    rows = []
    for x0, x1, z0, z1, y in ((-43.0, 43.0, -35.0, 51.0, 36.0), (41.0, 59.0, 109.0, 127.0, 30.0),
                              (39.0, 61.0, 107.0, 129.0, 61.6), (-141.0, -123.0, -87.0, -69.0, CORNER_Y + 14.0)):
        lo, hi = b.at(x0, 0.0, z0), b.at(x1, 0.0, z1)
        rows.append([lo[0], hi[0], lo[2], hi[2], y])
    at = b.at(cx, 0.0, cz)
    lo, hi = b.at(41.0, 30.0, 109.0), b.at(59.0, 49.0, 127.0)
    c.machine("davinci_keeper", roofs=rows, dome=[at[0], at[2], DOME_FOOT, DOME_RISE, DOME_R, 119.0],
              belfry=[lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]], look="")


# ================================================================ the sky
def _sky(b: ArenaArea, rng: random.Random) -> None:
    """The morning over it all: clouds that are pages of the notebooks, birds,
    kites, the smaller machines out for a turn, and the town at its business."""
    b.rig("davinci_clouds", 0.0, 0.0, 0.0, n=16, seed=3)
    b.rig("davinci_sketchsky", 300.0, 150.0, 30.0, yaw=-math.pi / 2.0, w=150.0, h=92.0, seed=0)
    b.rig("davinci_sketchsky", -40.0, 190.0, -330.0, yaw=0.0, w=150.0, h=92.0, seed=1)
    b.rig("davinci_doves", 0.0, 96.0, 8.0, r=66.0, n=12, seed=1)
    b.rig("davinci_doves", 50.0, 58.0, 118.0, r=26.0, n=7, seed=2)
    b.rig("davinci_doves", -120.0, 74.0, 60.0, r=40.0, n=6, seed=3)
    b.rig("davinci_fliers", 0.0, 0.0, 0.0, n=4, seed=1)
    b.rig("davinci_pages", 0.0, 90.0, 10.0, w=360.0, h=100.0, d=280.0, n=34)
    for x, z, top, h in ((LIFTS[0][0], LIFTS[0][1], 74.0, 53.0), (LIFTS[1][0], LIFTS[1][1], 72.0, 42.0),
                         (LIFTS[2][0], LIFTS[2][1], 74.0, 55.0)):
        b.rig("davinci_thermal", x, 13.0 if x > 0.0 else 4.0, z, top=top, r=7.0, hoop=h)
    b.rig("davinci_kite", 118.0, HILL, 38.0, up=58.0, seed=1, c=VERM)
    b.rig("davinci_kite", -108.0, HILL, 132.0, up=66.0, seed=2, c=AZURE)
    b.rig("davinci_kite", -20.0, VALLEY + 1.0, 214.0, up=92.0, seed=3, c=GOLD)
    b.rig("davinci_parachute", 50.0, 62.0, 118.0, down=128.0, seed=1)
    b.rig("davinci_bicycle", 0.0, 2.6, 60.0, z1=b.at(0.0, 0.0, 146.0)[2])
    b.rig("davinci_piazza", 4.0, VALLEY + 1.0, 178.0, r=17.0, n=9)
    b.rig("davinci_oxen", 236.0, VALLEY + 1.2, 116.0, l=70.0)
    for k, (x, z) in enumerate(((-60.0, 290.0), (120.0, 312.0), (300.0, 280.0))):
        b.rig("davinci_boat", x, VALLEY + 2.4, z, l=90.0, seed=k)
    for k, (x, z, h) in enumerate(((-22.0, -210.0, 24.0), (30.0, -204.0, 22.0), (-34.0, 208.0, 22.0), (44.0, 178.0, 20.0),
                                   (20.0, 238.0, 24.0))):
        b.rig("davinci_smoke", x, VALLEY + h, z, s=1.8, seed=k)
    b.rig("davinci_washing", -34.0, VALLEY + 22.0, 186.0, q=[-18.0, VALLEY + 22.0, 186.0], n=6, seed=5)
    b.rig("davinci_washing", 8.0, VALLEY + 20.0, 208.0, q=[26.0, VALLEY + 20.0, 208.0], n=6, seed=6)


# =============================================================== the course
def build(b: ArenaArea) -> None:
    rng = random.Random(1505)
    b.void = True
    b.kill_y = -80.0
    _land(b, rng)
    _home_hills(b, rng)
    _city(b, rng)
    _duomo(b)
    _campanile(b)
    c = Course(b, THEME)
    c.start(-190.0, SHOP_Y, 84.0, math.pi / 2.0, width=34.0, depth=22.0)
    _workshop(c, rng)
    _west_field(c, rng)
    _yard(c, rng)
    _launch(c, rng)
    _landing(c, rng)
    ferry, buckets = _mill(c, rng)
    _water_screw(c, rng)
    _roof_garden(c, rng)
    _mill_yard(c, rng)
    _pier(c, rng)
    _gear_tower(c, rng)
    _crossbow(c, rng)
    _figure(c, rng)
    _gallery(c, rng)
    _perch(c, rng)
    _great_bird(c, rng)
    _scaffold(c, rng)
    _eureka(c, ferry, buckets)
    _keeper(c)
    _sky(b, rng)
    for x, y, z, tx, ty, tz in ((-246.0, 80.0, 20.0, -120.0, 60.0, 60.0), (-128.0, 96.0, 150.0, -10.0, 66.0, 40.0),
                                (40.0, 74.0, 176.0, 112.0, 34.0, 94.0), (206.0, 104.0, -30.0, 118.0, 66.0, 6.0),
                                (70.0, 118.0, -138.0, -20.0, 92.0, -74.0), (-164.0, 138.0, 76.0, -70.0, 104.0, 4.0),
                                (62.0, 152.0, 80.0, 0.0, 124.0, 10.0)):
        b.camera(x, y, z, tx, ty, tz)
    for name, x, z in (("the workshop", -196.0, 84.0), ("the proving yard", -140.0, 84.0), ("the launch tower", -84.0, 84.0),
                       ("the gulf", 0.0, 90.0), ("the bell tower", 50.0, 118.0), ("the landing stage", 98.0, 98.0),
                       ("the gear hall", 145.0, 90.0), ("the water-screw", 173.0, 50.0), ("the pier", 160.0, 18.0),
                       ("the gear tower", 112.0, -46.0), ("the great crossbow", 33.0, -78.0), ("the figure", -56.0, -78.0),
                       ("the parchment gallery", -118.0, -74.0), ("the great bird", -76.0, 8.0), ("the lantern", 0.0, 8.0)):
        b.landmark(x, z, name)
    c.done(fall_y=5.0, twist="eureka", twist_every=[36.0, 48.0], twist_for=20.0, warn=4.0, round_seconds=260.0,
           accent="#ffb020", twist_rates={"hammer": 1.8},
           twist_text={"warn": "SOMETHING IS COMING TO THEM...", "warnSub": "The inventor has stopped chewing the quill",
                       "on": "EUREKA!", "onSub": "Golden steps, a golden wind -- and every screw at double speed",
                       "off": "Back to the drawing board", "colour": "#ffd040", "chip": "EUREKA"})
