"""Seven Hills -- a sun-washed city of painted tiles, piled up seven hills
above a river mouth on the day of its sardine festival, and so steep that
its two tram lines have to be hauled up it by water.

Layout (north is -z, the river is west; the ground is the middle column)::

    z -250  the windmill hill       the aqueduct            THE CASTLE, its peacocks          the glasshouse
            SARDINE YARD ==lift==>  the Cat Street  |   rows of houses down to the station ==lift==> CROWN SOUTH...
            the ferry    the arcade: café, tin museum     |              the skybridge          the royal garden
    z    0  the quay, the columns  THE MURAL STAIR  the Water House -X- THE STATION  THE IRON LIFT  the Crown
            the fish market   the arcade: tiles, fado     |              the skybridge          the palace
            LEMON YARD   ==lift==>  the tram street |   the orange terraces        ==lift==> CROWN NORTH...
    z +250  the lighthouse, the boats   the aqueduct        THE ROOFLESS CONVENT, a wedding   the tile works
    y        3 ............ 15 ...... 23 ............. 23 ... 15 ........... 17 ......... 44 .......... 46

    under it all: the Old Cistern under the Water House, with a gallery to
    the foot of each lower lift; the wine cellars under the crown, with one
    to each upper lift.

The twist (``waterlift``): on each line two inclines are worked by water.
Beside each runs a counterweight car with a tank: hold E at your valve at
the top of a lift and its tank fills, and while there is water in it your
cart is hauled up, pushed or not.  With no water it climbs at a crawl.  The
other company pulls the plug: hold E at the drain cock in the gallery right
underneath.
"""
from __future__ import annotations

import math
import random
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ..kit import (ArenaArea, carve, crenels, flight, ground, letters, plate, rect, room_walls, sign_decal, slab, wall)
from . import rails
from .land import Land, cumulative, densify, lay_graded, world_lane
from .rails import beside, fillet, lever, mirror, split_at

HALF = (400.0, 250.0)
SKY = {"top": "#68aef4", "horizon": "#ffe9c8", "sun": [-0.5, 0.8, 0.34], "clouds": 0.5, "tint": "#fff4d8"}
AMBIENT = "#ffe2b2"           # the light the warm stone throws back up into the shade
GROUND = "#ffdfae"
FOG = 1150.0

Rect = Tuple[float, float, float, float]
TAU = math.pi * 2.0

# --------------------------------------------------------------- palette
LIME = "#ffebc8"             # dressed limestone: trims, steps, kerbs
LIME_DARK = "#f0cf9a"
WHITE = "#fff8ea"
COBBLE = "#ffdfae"
SETTS = "#77706a"           # the dark stones the rails lie in
SETTS_DARK = "#565250"
CALCADA = "#fff0d2"         # the white stones of the patterned pavements
QUAY = "#ffe4b8"
BASALT = "#454b57"           # the black of the wave pavements
COBALT = "#1f52b0"
RED = "#e03a2e"
NAVY = "#17336e"
SKYBLUE = "#86bdf0"
LEMON = "#ffd23a"
OCHRE = "#f0ab3c"
TERRA = "#cf6439"
TERRA_LIGHT = "#e2824f"
TERRA_DARK = "#a94c2b"
PINK = "#f3aaa2"
ROSE = "#dd6f78"
MINT = "#a5d9b8"
TEAL = "#2a8f92"
GRASS = "#74b241"
GARDEN = "#5c9e3c"
OLIVE = "#8ea65a"
SOIL = "#8a6748"
IRON = "#1f5148"             # wrought iron, painted green
IRON_DARK = "#2a2f38"
BRASS = "#e8b23a"
RIVER = "#2a8bd0"
POOL = "#38b4d8"
TIMBER = "#8a5a36"
TIMBER_DARK = "#5e3b22"
VAULT = "#e0c9a0"            # the galleries' stone, warm in the lamplight
VAULT_DARK = "#b89a70"
ROOFS = (TERRA, TERRA_LIGHT, "#c4562e", "#d87243", TERRA_DARK)
WALLS = (WHITE, "#fbe6a8", "#f9c9a0", PINK, "#bfe0f2", MINT, "#fff3d8", "#f7d25a", "#e8f0f4", "#f4b27a")

# ----------------------------------------------------------------- lanes
# along the quay, up the lower lift, over the first hill, down to the
# station (where the lines cross), up the upper lift, on to the Crown
WAY = [(-372.0, -150.0), (-180.0, -150.0), (-180.0, -74.0), (-112.0, -74.0), (-70.0, -24.0), (70.0, 24.0),
       (106.0, 74.0), (222.0, 74.0), (222.0, 150.0), (372.0, 150.0)]
QUAY_Y, TERRACE_Y, HILL_Y, BAIXA_Y, FOOT_Y, MID_Y, CROWN_Y, END_Y = 3.0, 15.0, 23.0, 15.0, 17.0, 31.0, 44.0, 46.0
LIFT1 = (-296.0, -216.0)     # x where the lower lifts start and end
LIFT2 = (120.0, 196.0)       # ... and the upper ones
PROFILE_X = [(-400.0, QUAY_Y), (LIFT1[0], QUAY_Y), (LIFT1[1], HILL_Y), (-132.0, HILL_Y), (-84.0, BAIXA_Y),
             (72.0, BAIXA_Y), (112.0, FOOT_Y), (LIFT2[0], FOOT_Y), (LIFT2[1], CROWN_Y), (250.0, CROWN_Y),
             (312.0, END_Y), (400.0, END_Y)]


def _profile(x: float) -> float:
    for (x0, y0), (x1, y1) in zip(PROFILE_X, PROFILE_X[1:]):
        if x <= x1:
            k = 0.0 if x1 <= x0 else max(0.0, (x - x0) / (x1 - x0))
            return y0 + (y1 - y0) * k
    return PROFILE_X[-1][1]


LANE_A = [(round(x, 4), round(z, 4)) for x, z in densify(
    split_at(fillet(WAY, radius=24.0, step=4.0), xs=(-296.0, -216.0, -132.0, -84.0, 120.0, 196.0, 250.0, 312.0)), 8.0)]
YS = [round(_profile(x), 3) for x, _z in LANE_A]
LANE_B = mirror(LANE_A)
LANES = (LANE_A, LANE_B)
LANE_OF = {"a": LANE_A, "b": LANE_B}
TOTAL = rails.length(LANE_A)
SIDE = {"a": -1.0, "b": 1.0}         # which way (in z) a lane's lower half lies; its upper half lies the other way
NAMES = {"a": "the Sardine line", "b": "the Lemon line"}

# the lifts: each lane's lower one runs up z = +-150, its upper one z = +-74;
# the counterweight's track lies beside it, 12 further out
LOWER_Z, UPPER_Z = 150.0, 74.0
CW_OFF = 12.0
LIFT_NAMES = {"a": ("the Sardine Lift", "the Rooster Lift"), "b": ("the Lemon Lift", "the Swallow Lift")}

# ------------------------------------------------------------ the places
STAIR = rect(-296.0, -240.0, -22.0, 22.0)
WATERHOUSE = rect(-168.0, -120.0, -22.0, 22.0)
AQ_X = (-150.0, -139.0)              # the aqueduct, across the whole city
AQ_Y = CROWN_Y                       # its walk on top
STATION = rect(-62.0, 62.0, -34.0, 34.0)
TOWER = (98.0, 0.0)
CISTERN = rect(-236.0, -124.0, -30.0, 30.0)
CELLAR = rect(148.0, 196.0, -34.0, 34.0)

KEEP: List[Rect] = []
RIGS: Dict[str, List[Any]] = {}
LAND: Dict[str, Any] = {}


def _keep(*area: float) -> None:
    KEEP.append(rect(*area))


# ================================================================ helpers
def bx(b, x0, x1, y0, y1, z0, z1, c, **kw):
    """A box by its bounds."""
    return b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0],
                 [abs(x1 - x0), y1 - y0, abs(z1 - z0)], c, **kw)


def zr(s: float, a0: float, a1: float) -> Tuple[float, float]:
    """The z range from a0 to a1 out from the middle on side ``s``."""
    lo, hi = sorted((s * a0, s * a1))
    return lo, hi


def sbx(b, s, x0, x1, y0, y1, a0, a1, c, **kw):
    """A box by its bounds, its z given outward from the middle on side s."""
    z0, z1 = zr(s, a0, a1)
    return bx(b, x0, x1, y0, y1, z0, z1, c, **kw)


FACE_YAW = {"z+": 0.002, "z-": math.pi + 0.002, "x+": math.pi / 2.0 + 0.002, "x-": -math.pi / 2.0 + 0.002}
FACE_OUT = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}


def face(b, side: str, at: float, u: float, y: float, w: float, h: float, decal: str, colour: str = WHITE,
         out: float = 0.06, t: float = 0.12, sticker: bool = False, neon: bool = False) -> None:
    """A painted sheet on a wall: ``at`` is the wall's plane, ``u`` the
    middle along it, ``y`` the sheet's foot.  A sticker shows its paint only."""
    ox, oz = FACE_OUT[side]
    if side[0] == "z":
        p = [u, y + h / 2.0, at + oz * out]
    else:
        p = [at + ox * out, y + h / 2.0, u]
    kw: Dict[str, Any] = {"r": [0.0, FACE_YAW[side], 0.0], "collide": False, "decal": decal}
    if sticker:
        kw["alpha"] = -1.0
    if neon:
        kw["material"] = "neon"
    b.box(p, [w, h, t], colour, **kw)


def tiled(b, side: str, at: float, u0: float, u1: float, y0: float, y1: float, pattern: str, size: float = 6.0,
          colour: str = "#dfe9f2", out: float = 0.05, odd: str = "") -> None:
    """A wall faced with azulejos: sheets of one pattern, each about ``size``
    across, so the tiles keep their shape.  ``odd`` is painted in place of
    one of the sheets."""
    nu = max(1, int(round((u1 - u0) / size)))
    ny = max(1, int(round((y1 - y0) / size)))
    for i in range(nu):
        for j in range(ny):
            w, h = (u1 - u0) / nu, (y1 - y0) / ny
            name = odd if odd and i == nu // 2 and j == 0 else pattern
            face(b, side, at, u0 + (i + 0.5) * w, y0 + j * h, w, h, name, colour, out=out, t=0.1)


def paving(b, x0, x1, z0, z1, y, pattern: str, size: float = 11.0, colour: str = CALCADA) -> None:
    """Patterned pavement laid on a level floor: thin sheets printed on top."""
    nx = max(1, int(round((x1 - x0) / size)))
    nz = max(1, int(round((z1 - z0) / size)))
    for i in range(nx):
        for j in range(nz):
            xa, xb = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx
            za, zb = z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz
            part = bx(b, xa, xb, y + 0.01, y + 0.09, za, zb, colour, collide=False, studs=True, decal=pattern)
            part["dw"] = 1


def ripple(b, x: float, z: float, y: float, r: float, colour: str = CALCADA) -> None:
    """A pavement of rings, as if a drop had just fallen in the middle of
    the square: one quarter painted, laid four times."""
    for k, (qx, qz) in enumerate(((1.0, 1.0), (1.0, -1.0), (-1.0, -1.0), (-1.0, 1.0))):
        b.box([x + qx * r / 2.0, y + 0.05, z + qz * r / 2.0], [r, 0.08, r], colour, collide=False, studs=True, decal="sh_cal5",
              r=[0.0, k * math.pi / 2.0, 0.0])
        b.parts[-1]["dw"] = 1


def steps(b, axis: str, near: float, far: float, lo: float, hi: float, y_near: float, y_far: float,
          colour: str = LIME, fill: Optional[float] = None, rise: float = 1.0, tiles: str = "", inset: float = 1.0) -> None:
    """A flight of stone steps, a riser at most ``rise`` high; with
    ``tiles``, a painted strip on every riser."""
    flight(b, axis, near, far, lo, hi, y_near, y_far, colour,
           fill=min(y_near, y_far) - 0.4 if fill is None else fill, rise=rise)
    if not tiles:
        return
    n = max(1, int(math.ceil(abs(y_far - y_near) / rise - 1e-6)))
    side = ("x-" if far > near else "x+") if axis == "x" else ("z-" if far > near else "z+")
    dy = (y_far - y_near) / n
    for k in range(n):
        face(b, side, near + (far - near) * k / n, (lo + hi) / 2.0, y_near + k * dy + 0.05, hi - lo - 2.0 * inset, dy - 0.1, tiles,
             CALCADA, out=0.04, t=0.08)


def rail_walls(b, axis: str, near: float, far: float, at: Sequence[float], y_near: float, y_far: float,
               colour: str = LIME, h: float = 2.6, t: float = 0.8, every: float = 4.0, foot: float = 0.6) -> None:
    """Low stone walls up the sides of a flight, stepping up with it: ``at``
    is where across the flight each one stands (its middle).  They stand a
    hair proud of the flight's own sides."""
    t += 0.06
    n = max(1, int(round(abs(far - near) / every)))
    for k in range(n):
        a, c = near + (far - near) * k / n, near + (far - near) * (k + 1) / n
        ya, yc = y_near + (y_far - y_near) * k / n, y_near + (y_far - y_near) * (k + 1) / n
        lo, hi = min(ya, yc) - foot, max(ya, yc) + h
        for w in at:
            if axis == "x":
                bx(b, a, c, lo, hi, w - t / 2.0, w + t / 2.0, colour)
            else:
                bx(b, w - t / 2.0, w + t / 2.0, lo, hi, a, c, colour)


def balustrade(b, x0, z0, x1, z1, y, colour: str = LIME, h: float = 2.6, every: float = 8.0) -> None:
    """A stone balustrade along x or z: posts, a plinth, a hand rail, all of
    it solid, and the balusters between painted on a clear sheet."""
    along_x = abs(z1 - z0) < 1e-6
    lo, hi = (min(x0, x1), max(x0, x1)) if along_x else (min(z0, z1), max(z0, z1))
    n = max(1, int(round((hi - lo) / every)))
    at = z0 if along_x else x0

    def piece(a, c, ya, yb, t, **kw):
        if along_x:
            bx(b, a, c, ya, yb, at - t / 2.0, at + t / 2.0, colour, **kw)
        else:
            bx(b, at - t / 2.0, at + t / 2.0, ya, yb, a, c, colour, **kw)

    piece(lo, hi, y - 0.2, y + 0.45, 0.9)
    piece(lo, hi, y + h - 0.45, y + h, 0.9)
    for k in range(n + 1):
        u = lo + (hi - lo) * k / n
        piece(max(lo, u - 0.55), min(hi, u + 0.55), y - 0.1, y + h + 0.35, 1.2)
    side = "z+" if along_x else "x+"
    for k in range(n):
        w = (hi - lo) / n
        face(b, side, at, lo + (k + 0.5) * w, y + 0.45, w - 0.9, h - 0.9, "sh_balus", colour, out=0.0, t=0.3, sticker=True)


def arch(b, axis: str, t0: float, t1: float, u0: float, u1: float, spring: float, top: float, colour: str,
         cols: int = 8, ring: str = "", **kw) -> None:
    """The stone over a round-headed opening: from the arch's curve (it
    springs at ``spring`` and is as high as half the opening is wide) up to
    ``top``.  The opening runs u0..u1 along ``axis``; the stone is t0..t1
    thick across it."""
    a = (u1 - u0) / 2.0
    mid = (u0 + u1) / 2.0
    rise = min(a, top - spring - 0.4)
    c = (u1 - u0) / cols
    for i in range(cols):
        ua, ub = u0 + i * c, u0 + (i + 1) * c
        near = 0.0 if ua < mid < ub else min(abs(ua - mid), abs(ub - mid))
        y = spring + rise * math.sqrt(max(0.0, 1.0 - (near / a) ** 2))
        if top - y < 0.06:
            continue
        if axis == "x":
            bx(b, ua, ub, y, top, t0, t1, colour, **kw)
        else:
            bx(b, t0, t1, y, top, ua, ub, colour, **kw)
    if ring:
        n = 9
        for i in range(n):
            th = math.pi * (i + 0.5) / n
            r = a + 0.3
            ry = (rise + 0.3) / r
            u, y = mid + r * math.cos(th), spring + r * ry * math.sin(th)
            size = [math.pi * r / n + 0.1, 0.7, (t1 - t0) + 0.4]
            if axis == "x":
                b.box([u, y, (t0 + t1) / 2.0], size, ring, r=[0.0, 0.0, th - math.pi / 2.0], collide=False)
            else:
                b.box([(t0 + t1) / 2.0, y, u], size, ring, r=[0.0, math.pi / 2.0, -(th - math.pi / 2.0)], collide=False)


def lamp(b, x, y, z, h: float = 7.4, arms: int = 1) -> None:
    """A street lamp of the city: a green iron post on a stone foot, a
    glowing lantern under a little cap."""
    bx(b, x - 0.7, x + 0.7, y - 0.3, y + 0.8, z - 0.7, z + 0.7, LIME_DARK)
    b.cyl([x, y + 0.8 + h / 2.0, z], [0.5, h, 0.5], IRON, material="metal")
    top = y + 0.8 + h
    if arms > 1:
        bx(b, x - 1.9, x + 1.9, top - 0.9, top - 0.6, z - 0.14, z + 0.14, IRON, material="metal", collide=False)
        spots = (-1.8, 1.8)
    else:
        spots = (0.0,)
    for dx in spots:
        fy = top - (0.6 if arms > 1 else 0.0)
        b.box([x + dx, fy + 0.65, z], [0.9, 1.3, 0.9], "#ffe9a8", material="neon", collide=False)
        b.box([x + dx, fy + 1.45, z], [1.3, 0.3, 1.3], IRON, material="metal", collide=False)


def pot(b, x, y, z, bloom: str = "#e8344a", s: float = 1.0, leaf: str = "#3f8a3a") -> None:
    """A terracotta pot of geraniums."""
    b.cyl([x, y + 0.55 * s, z], [1.3 * s, 1.1 * s, 1.3 * s], TERRA)
    b.sphere([x, y + 1.5 * s, z], [1.7 * s, 1.4 * s, 1.7 * s], leaf, collide=False)
    for k in range(3):
        a = k * 2.1 + x
        b.sphere([x + math.cos(a) * 0.5 * s, y + 2.0 * s + (k % 2) * 0.2, z + math.sin(a) * 0.5 * s],
                 [0.62 * s, 0.5 * s, 0.62 * s], bloom, collide=False)


# =================================================================== land
class Hill(Land):
    """The city's hills: land.py's heightfield whose cells can also be
    hollow, because the cistern, the galleries and the cellars run through
    the hills rather than under the ground: a hollow cell is a floor, the
    air over it and the roof that carries the street."""

    def __init__(self, area: Rect, cell: float = 4.0, step: float = 1.0):
        super().__init__(area, cell, step)
        self.void: List[List[Optional[Tuple[float, float]]]] = [[None] * self.nx for _ in range(self.nz)]

    def hollow(self, area: Rect, floor: float, roof: float) -> None:
        for i, j, _x, _z in self.cells(area):
            self.void[j][i] = (floor, roof)

    def build(self, b, default: str, studs: bool = True, material: str = "") -> int:
        done = [[False] * self.nx for _ in range(self.nz)]
        count = 0

        def key(i, j):
            return (self.top(i, j), self.paint[j][i], self.void[j][i])

        def open_(i, j):
            return not done[j][i] and not self.hole[j][i] and self.top(i, j) > 0.01

        for j in range(self.nz):
            for i in range(self.nx):
                if not open_(i, j):
                    continue
                k = key(i, j)
                i1 = i
                while i1 + 1 < self.nx and open_(i1 + 1, j) and key(i1 + 1, j) == k:
                    i1 += 1
                j1 = j
                while j1 + 1 < self.nz and all(open_(q, j1 + 1) and key(q, j1 + 1) == k for q in range(i, i1 + 1)):
                    j1 += 1
                for jj in range(j, j1 + 1):
                    for ii in range(i, i1 + 1):
                        done[jj][ii] = True
                x0, x1 = self.x0 + i * self.cell, self.x0 + (i1 + 1) * self.cell
                z0, z1 = self.z0 + j * self.cell, self.z0 + (j1 + 1) * self.cell
                top, paint, void = k
                if void:
                    bx(b, x0, x1, 0.0, void[0], z0, z1, VAULT_DARK, studs=studs)
                    bx(b, x0, x1, void[1], top, z0, z1, paint or default, studs=studs, material=material)
                else:
                    bx(b, x0, x1, 0.0, top, z0, z1, paint or default, studs=studs, material=material)
                count += 1
        return count


def _edge_y(a: float) -> float:
    """The hillsides behind the quay, rising to the north and the south."""
    return QUAY_Y + (HILL_Y - QUAY_Y) * max(0.0, min(1.0, (a - 186.0) / 56.0))


def _band(a: float) -> float:
    """The castle's hill and the convent's: streets one above another from
    the station's side up to the walls."""
    if a < 46.0:
        return 0.0
    if a < 62.0:
        return BAIXA_Y
    if a < 90.0:
        return 23.0
    if a < 118.0:
        return MID_Y
    if a < 130.0:
        return 38.0
    return CROWN_Y


GARDEN_X = ((232.0, CROWN_Y), (252.0, 48.0), (272.0, 52.0), (292.0, 56.0), (400.0, 60.0))
PALACE_Y = 60.0


def _garden_y(x: float) -> float:
    """The royal garden climbs from the belvedere to the crown in terraces."""
    for x1, y in GARDEN_X:
        if x < x1:
            return y
    return PALACE_Y


def _roll(x: float, a: float) -> float:
    """The ridges behind the upper stations step up toward the city's edge."""
    return 2.0 * max(0, min(5, int((a - 162.0) // 14.0))) if a > 162.0 else 0.0


def _height(x: float, z: float) -> float:
    a = abs(z)
    base = _profile(x)
    if x < LIFT1[0]:
        return _edge_y(a) if a > 186.0 else QUAY_Y
    if x < -216.0:
        if a > 182.0:
            return max(base, _edge_y(a))
        if a > 166.0:
            return base
        if a >= 46.0:
            if x < -272.0:
                return QUAY_Y                      # the arcade's own floor
            return TERRACE_Y if x < -236.0 else HILL_Y
        return TERRACE_Y if x < -252.0 else HILL_Y
    if x < -132.0:
        if a > 186.0:
            return max(base, _edge_y(a))
        return base
    if x < 112.0:
        limit = 70.0 if a < 62.0 else 84.0
        if a < 90.0:
            return max(base, _band(a)) if abs(x) < limit else base
        if x < -92.0:
            # the wooded slope between the aqueduct and the castle's hill
            return min(_band(max(a, 90.0)), HILL_Y + (CROWN_Y - HILL_Y) * (x + 132.0) / 40.0)
        if x < 84.0 or a > 142.0:
            return _band(a)
        k = (x - 84.0) / 28.0
        return _band(a) + (FOOT_Y - _band(a)) * k
    if x < 196.0:
        if a > 142.0:
            return CROWN_Y + _roll(x, a)
        if a < 62.0:
            if x < 128.0:
                return FOOT_Y
            if a < 14.0 and x < 148.0:
                return MID_Y                       # over the way into the cellars
            return FOOT_Y if x < 148.0 else (MID_Y if x < 184.0 else CROWN_Y)
        if a > 90.0:
            if x < 148.0:
                return FOOT_Y if x < 132.0 else 24.0
            return MID_Y if x < 180.0 else CROWN_Y
        return base
    if a < 78.0:
        return _garden_y(x)
    if a > 198.0 or x < 306.0:
        return base + _roll(x, a)
    return base


def _paint(x: float, z: float, h: float) -> Optional[str]:
    a = abs(z)
    n = math.sin(x / 23.0 + 0.7) * math.sin(z / 17.0 + math.sin(x / 31.0) * 1.4)
    if a > 182.0 and x < -140.0:
        return GRASS if n > -0.3 else OLIVE
    if x < LIFT1[0]:
        return QUAY
    if -140.0 < x < -92.0 and a > 90.0:
        return "#6fa63f"
    if -92.0 < x < 112.0 and a > 130.0:
        return "#e6c88e" if z < 0.0 else GRASS                      # the castle's sandy ground, the convent's lawns
    if -92.0 < x < 84.0 and z > 62.0 and 74.0 <= a < 118.0:
        return GARDEN
    if x > 232.0 and a < 78.0:
        return GRASS if x < 292.0 else QUAY
    if x > 246.0 and a < 138.0:
        return GRASS
    if x > 112.0 and a > 162.0 and not (x > 306.0 and a < 198.0):
        return GRASS if n > -0.45 else "#86bd4c"
    return None


def _land() -> Hill:
    hx, hz = HALF
    land = Hill(rect(-hx, hx, -hz, hz))
    land.add(_height)
    # the lines are pinned into the streets they run along
    for path in LANES:
        land.pin_path(path, YS, half=8.0, blend=0.01)
    # the station's floor is one level all through
    land.flatten(rect(-84.0, 84.0, -46.0, 46.0), BAIXA_Y)
    land.colour(_paint)
    # the river, and what is built rather than laid: the lifts, the stairs
    land.cut(rect(-hx, -388.0, -hz, hz))
    land.cut(STAIR)
    for s in (-1.0, 1.0):
        land.cut(rect(-296.0, -240.0, *zr(s, 22.0, 30.0)))
        land.cut(rect(LIFT1[0], LIFT1[1], *zr(s, 138.0, 166.0)))
        land.cut(rect(LIFT2[0], LIFT2[1], *zr(s, 62.0, 90.0)))
        land.cut(rect(-252.0, -236.0, *zr(s, 30.0, 46.0)))         # steps up from the Cat Street
        land.cut(rect(-252.0, -236.0, *zr(s, 86.0, 94.0)))
        # the stairs out of the lower galleries, open to the sky at their head
        land.cut(rect(-196.0, -172.0, *zr(s, 166.0, 178.0)))
        land.cut(rect(152.0, 172.0, *zr(s, 94.0, 106.0)))
        # stairs between the castle's (and the convent's) streets
        for x0, x1, a0, a1 in HILL_STAIRS:
            land.cut(rect(x0, x1, *zr(s, a0, a1)))
        land.cut(rect(120.0, 148.0, *zr(s, 50.0, 62.0)))          # the long stair up beside the upper lift
        land.cut(rect(156.0, 184.0, *zr(s, 50.0, 62.0)))
    land.cut(rect(-164.0, -128.0, 10.0, 18.0))                      # down into the cistern from the Water House
    land.cut(rect(156.0, 176.0, -6.0, 6.0))                         # up out of the cellars
    for x0, x1 in GARDEN_STAIRS:
        for s in (-1.0, 1.0):
            land.cut(rect(x0, x1, *zr(s, 6.0, 14.0)))
    land.cut(rect(224.0, 296.0, -6.0, 6.0))                         # the water stair
    for s in (-1.0, 1.0):
        land.cut(rect(300.0, 316.0, *zr(s, 78.0, 106.0)))           # up to the crown from the upper stations
    for x0, x1, z0, z1, y in PADS:
        land.flatten(rect(x0, x1, z0, z1), y)
    # the steep street up the lighthouse's hill lies under its tram's rails
    for i, j, _x, z in land.cells(rect(-312.0, -300.0, 186.0, 246.0)):
        land.pin[j][i] = round(min(HILL_Y, QUAY_Y + (HILL_Y - QUAY_Y) * (z - 2.0 - 186.0) / 56.0) - 0.1, 2)
    # the hollows
    land.hollow(CISTERN, QUAY_Y, 19.0)
    for s in (-1.0, 1.0):
        land.hollow(rect(-296.0, -236.0, *zr(s, 34.0, 46.0)), QUAY_Y, 13.0)     # in from the quay
        land.hollow(rect(-236.0, -220.0, *zr(s, 30.0, 138.0)), QUAY_Y, 15.0)    # along to the lift
        land.hollow(rect(-224.0, -212.0, *zr(s, 166.0, 178.0)), QUAY_Y, 15.0)   # ... and out on the far side
        land.hollow(rect(-212.0, -196.0, *zr(s, 166.0, 178.0)), QUAY_Y, 20.0)
        land.hollow(rect(180.0, 196.0, *zr(s, 34.0, 62.0)), FOOT_Y, 29.0)
        land.hollow(rect(172.0, 196.0, *zr(s, 90.0, 106.0)), FOOT_Y, 29.0)
    land.hollow(CELLAR, FOOT_Y, 29.0)
    land.hollow(rect(128.0, 148.0, -6.0, 6.0), FOOT_Y, 28.0)
    return land


GARDEN_STAIRS = ((224.0, 232.0), (244.0, 252.0), (264.0, 272.0), (284.0, 292.0))
# ground levelled for what stands on it: x0, x1, z0, z1, y
PADS = ((256.0, 316.0, -246.0, -202.0, 50.0), (144.0, 176.0, -222.0, -190.0, 48.0), (256.0, 312.0, 198.0, 242.0, 50.0),
        (-360.0, -332.0, -242.0, -214.0, 19.0), (-382.0, -362.0, 214.0, 238.0, 17.0), (84.0, 112.0, -14.0, 14.0, 16.0))

# flights up the castle's hill and the convent's: x0, x1, from, to (outward)
HILL_STAIRS = ((-8.0, 8.0, 46.0, 62.0), (-8.0, 8.0, 74.0, 90.0), (-8.0, 8.0, 102.0, 118.0),
               (-8.0, 8.0, 122.0, 134.0),
               (-60.0, -52.0, 46.0, 62.0), (52.0, 60.0, 46.0, 62.0),
               (-60.0, -52.0, 74.0, 90.0), (52.0, 60.0, 74.0, 90.0),
               (-44.0, -36.0, 102.0, 118.0), (36.0, 44.0, 102.0, 118.0))


# ================================================================= the lifts
def _lift_specs() -> Dict[str, List[Dict[str, Any]]]:
    """Every lift in the map's own coordinates: which side it lies, where it
    starts and ends, and the spots people work it from."""
    out: Dict[str, List[Dict[str, Any]]] = {"a": [], "b": []}
    cum = cumulative(LANE_A)
    for lane in ("a", "b"):
        for k, ((x0, x1), z, s) in enumerate(((LIFT1, LOWER_Z, SIDE[lane]), (LIFT2, UPPER_Z, -SIDE[lane]))):
            d0 = next(d for (x, _z), d in zip(LANE_A, cum) if abs(x - x0) < 1e-3)
            d1 = next(d for (x, _z), d in zip(LANE_A, cum) if abs(x - x1) < 1e-3)
            y0, y1 = _profile(x0), _profile(x1)
            floor = QUAY_Y if k == 0 else FOOT_Y
            cw = s * (z + CW_OFF)
            out[lane].append({
                "k": k, "s": s, "x0": x0, "x1": x1, "z": s * z, "cw": cw, "y0": y0, "y1": y1, "d0": d0, "d1": d1,
                "name": LIFT_NAMES[lane][k], "floor": floor,
                "valve": (x1 + 8.0, y1, cw), "drain": (x1 - (6.0 if k == 0 else 12.0), floor, s * (z + 7.4)),
                "wheel": (x1 + 3.0, y1 + 20.5, s * (z + CW_OFF / 2.0)),
                "spout": (x1 - 5.0, y1 + 7.0, cw)})
    return out


def _ribbon(b, x0, y0, x1, y1, z, w, c, top: float = 0.1, under: float = 0.6) -> None:
    """A strip laid up a slope along x: paint, a kerb, a line of tiles."""
    seg = x1 - x0
    pitch = math.atan2(y1 - y0, seg)
    b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0 + (top - under) / 2.0, z], [w, top + under, math.hypot(seg, y1 - y0)], c,
          r=[-pitch, math.pi / 2.0, 0.0], collide=False)


def _lifts(b: ArenaArea) -> None:
    """The four inclines: each a street of shallow steps from the quay (or
    the foot of the crown) to the top, the line up the middle of it, the
    counterweight's own track beside, and at the head the winding house
    astride the street with the great wheel on its face."""
    for lane, lifts in _lift_specs().items():
        for lift in lifts:
            s, x0, x1 = lift["s"], lift["x0"], lift["x1"]
            a0, a1 = (138.0, 166.0) if lift["k"] == 0 else (62.0, 90.0)
            hollow = (-236.0, 15.0) if lift["k"] == 0 else (172.0, 29.0)
            n = int((x1 - x0) / 2.0)
            for i in range(n):
                xa, xb = x0 + i * 2.0, x0 + (i + 1) * 2.0
                y = _profile(xa) - 0.04
                c = LIME if i % 2 else "#e9dfc8"
                if xa >= hollow[0]:
                    sbx(b, s, xa, xb, hollow[1], y, a0, a1, c)
                else:
                    sbx(b, s, xa, xb, 0.0, y, a0, a1, c)
            sbx(b, s, hollow[0], x1, 0.0, lift["floor"], a0, a1, VAULT_DARK, studs=True)
            # the counterweight's track, and a line of black stones up either side of the street
            path = densify([(x0 + 1.0, lift["cw"]), (x1 - 1.0, lift["cw"])], 8.0)
            lay_graded(b, path, [_profile(x) for x, _z in path], ballast=BASALT, sleeper="#6d6455", rail="#aab0b8",
                       sleeper_every=4.0)
            for a in (a0 + 1.0, abs(lift["z"]) + 6.2):
                _ribbon(b, x0, lift["y0"], x1, lift["y1"], s * a, 0.7, BASALT)
            # stops at both ends of the counterweight's track
            for bxx, yy in ((x0 + 0.4, lift["y0"]), (x1 - 0.6, lift["y1"])):
                b.box([bxx, yy + 0.8, lift["cw"]], [0.8, 2.0, 4.6], LIME_DARK)
                b.box([bxx, yy + 2.0, lift["cw"]], [1.0, 0.4, 5.0], "#c8302a")
            _winding_house(b, lane, lift)
            _drain_room(b, lift)


def _winding_house(b: ArenaArea, lane: str, lift: Dict[str, Any]) -> None:
    """The house over the head of a lift: two tiled legs, the machine room
    across the street on a stone arch, the wheel's iron bracket on its face,
    the pipe that fills the tank and the valve that lets it run."""
    s, x1, y = lift["s"], lift["x1"], lift["y1"]
    z0 = abs(lift["z"])
    hx0, hx1 = x1 + 1.0, x1 + 14.0
    a0, a1 = z0 - 12.0, z0 + 22.0              # the legs' outer faces
    under, top = y + 14.6, y + 27.0
    tile = "sh_az%d" % ({("a", 0): 1, ("a", 1): 5, ("b", 0): 6, ("b", 1): 3}[(lane, lift["k"])])
    colour = {("a", 0): "#e3edf7", ("a", 1): "#dbe6f4", ("b", 0): "#fbe9b0", ("b", 1): "#dcefe2"}[(lane, lift["k"])]
    for la, lb in ((a0, a0 + 4.0), (a1 - 4.0, a1)):
        sbx(b, s, hx0, hx1, y - 0.6, under, la, lb, colour)
        sbx(b, s, hx0 - 0.2, hx1 + 0.2, y - 0.5, y + 1.6, la - 0.2, lb + 0.2, LIME)
        for side in ("x-", "x+"):
            at = hx0 if side == "x-" else hx1
            zz = zr(s, la, lb)
            tiled(b, side, at, zz[0] + 0.3, zz[1] - 0.3, y + 1.6, under - 1.0, tile, 3.6, colour)
    # the machine room, its windows, its roof
    sbx(b, s, hx0, hx1, under, top, a0, a1, colour)
    zz = zr(s, a0, a1)
    sbx(b, s, hx0 - 0.4, hx1 + 0.4, under - 0.06, under + 0.9, a0 - 0.4, a1 + 0.4, LIME)
    sbx(b, s, hx0 - 0.5, hx1 + 0.5, top - 0.9, top, a0 - 0.5, a1 + 0.5, LIME)
    for side, at in (("x-", hx0), ("x+", hx1)):
        tiled(b, side, at, zz[0] + 0.4, zz[1] - 0.4, under + 0.9, top - 0.9, tile, 6.0, colour)
        for u in ((zz[0] + 4.6, zz[1] - 4.6) if side == "x-" else (zz[0] + 5.0, zz[0] + 13.0, zz[1] - 13.0, zz[1] - 5.0)):
            window(b, side, at, u, under + 4.0, 2.6, 4.2, "sh_w%d" % (1 + int(abs(u)) % 4))
    _hip(b, hx0, hx1, *zz, top, TERRA, 3, 0.8, "z")
    # the wheel's bracket (the wheel is the client's: it turns with the cart)
    _wx, wy, wz = lift["wheel"]
    b.box([hx0 - 0.5, wy, wz], [1.0, 2.0, 2.0], IRON_DARK, material="metal")
    b.box([hx0 - 0.12, wy, wz], [0.24, 14.4, 14.4], "#33404f", material="metal")
    # the pipe from the aqueduct: down the far leg, along under the room, out over the tank
    px, py, pz = lift["spout"]
    pipe = s * (z0 + CW_OFF + 5.4)
    b.box([hx0 - 0.9, (y + py + 4.0) / 2.0, pipe], [1.2, py + 4.0 - y, 1.2], "#c9862f", material="metal")
    bx(b, px - 0.6, hx0 - 0.3, py + 3.4, py + 4.6, *zr(s, z0 + CW_OFF + 4.8, z0 + CW_OFF + 6.0), "#c9862f", material="metal")
    bx(b, px - 0.6, px + 0.6, py + 3.4, py + 4.6, *zr(s, z0 + CW_OFF - 0.6, z0 + CW_OFF + 4.8), "#c9862f", material="metal")
    b.box([px, py + 2.6, pz], [1.6, 1.8, 1.6], BRASS, material="metal")
    # the valve on its pedestal, a tiled plate behind it (its hand wheel is the client's)
    vx, vy, vz = lift["valve"]
    b.box([vx, vy + 1.1, vz], [2.0, 2.2, 2.0], "#c9862f", material="metal")
    b.box([vx, vy + 2.5, vz], [1.2, 0.8, 1.2], BRASS, material="metal")
    paving(b, vx - 4.0, vx + 4.0, vz - 4.0, vz + 4.0, vy, "sh_cal2", 8.0)
    b.mark("valve", vx, vy + 0.2, vz + s * 3.0, lane=lane, index=lift["k"])
    # the lift's name over the arch, both ways
    for side, at in (("x-", hx0), ("x+", hx1)):
        face(b, side, at, lift["z"] - s * 1.0, under - 0.04, 13.0, 2.4,
             sign_decal(lift["name"][4:].upper(), NAVY, "#ffffff", 13.0 / 2.4), NAVY, out=0.62, t=0.36)
    _keep(hx0 - 4.0, hx1 + 2.0, *zr(s, a0 - 2.0, a1 + 2.0))
    _keep(lift["x0"], x1, *zr(s, z0 - 13.0, z0 + 17.0))


# =========================================================== the undergrounds
def _vault(b, x0, x1, z0, z1, floor, roof, doors, band: str = "", ribs: Optional[str] = None,
           lamps: bool = True, gap: float = 14.0) -> None:
    """A gallery's lining inside its hollow: walls a unit thick with ways
    through them, stone ribs across it every few steps, lanterns between
    the ribs, a band of tiles along at eye height."""
    room_walls(b, rect(x0, x1, z0, z1), 1.0, floor, roof, VAULT, doors=doors)
    along = ribs or ("x" if (x1 - x0) >= (z1 - z0) else "z")
    lo, hi = (x0, x1) if along == "x" else (z0, z1)
    n = max(1, int(round((hi - lo) / gap)))

    def open_at(side: str, a: float, c: float) -> bool:
        return any(ga < c and gb > a for ga, gb, _h in doors.get(side, ()))

    for k in range(n):
        u = lo + (hi - lo) * (k + 0.5) / n
        w = 0.9
        if along == "x":
            sides = (("z-", z0 + 1.0, z0 + 1.8), ("z+", z1 - 1.8, z1 - 1.0))
            bx(b, u - w, u + w, roof - 1.1, roof - 0.02, z0 + 1.0, z1 - 1.0, VAULT_DARK)
        else:
            sides = (("x-", x0 + 1.0, x0 + 1.8), ("x+", x1 - 1.8, x1 - 1.0))
            bx(b, x0 + 1.0, x1 - 1.0, roof - 1.1, roof - 0.02, u - w, u + w, VAULT_DARK)
        for side, p, q in sides:
            if open_at(side, u - w, u + w):
                continue
            if along == "x":
                bx(b, u - w, u + w, floor, roof - 1.1, p, q, VAULT_DARK)
            else:
                bx(b, p, q, floor, roof - 1.1, u - w, u + w, VAULT_DARK)
    if not lamps:
        return
    for k in range(n + 1):
        u = lo + (hi - lo) * k / n
        u = max(lo + 2.4, min(hi - 2.4, u))
        for side in (("z-", "z+") if along == "x" else ("x-", "x+")):
            if open_at(side, u - 1.2, u + 1.2):
                continue
            ox, oz = FACE_OUT[side]
            at = {"z-": z0 + 1.0, "z+": z1 - 1.0, "x-": x0 + 1.0, "x+": x1 - 1.0}[side]
            if along == "x":
                p = [u, floor + 6.4, at - oz * 0.35]
            else:
                p = [at - ox * 0.35, floor + 6.4, u]
            b.box(p, [0.7, 1.3, 0.7], "#ffdf8c", material="neon", collide=False)
            b.box([p[0], p[1] - 0.85, p[2]], [0.9, 0.4, 0.9], IRON_DARK, collide=False)
    if band:
        for side in (("z-", "z+") if along == "x" else ("x-", "x+")):
            inner = {"z-": "z+", "z+": "z-", "x-": "x+", "x+": "x-"}[side]
            at = {"z-": z0 + 1.0, "z+": z1 - 1.0, "x-": x0 + 1.0, "x+": x1 - 1.0}[side]
            for k in range(n + 1):
                a = lo + 1.0 if k == 0 else lo + (hi - lo) * (k - 0.5) / n + 0.95
                c = hi - 1.0 if k == n else lo + (hi - lo) * (k + 0.5) / n - 0.95
                if c - a < 1.5 or open_at(side, a, c):
                    continue
                m = max(1, int(round((c - a) / 5.0)))
                for q in range(m):
                    w = (c - a) / m
                    face(b, inner, at, a + (q + 0.5) * w, floor + 2.0, w, 2.6, band, "#dfe9f2", out=0.05, t=0.1)


def _drain_room(b: ArenaArea, lift: Dict[str, Any]) -> None:
    """Right under the head of a lift: the chamber where its tank is
    emptied.  A fat pipe comes down out of the roof to a brass cock over a
    stone gutter; the gutter runs away under a grating."""
    s = lift["s"]
    dx, fy, dz = lift["drain"]
    pz = dz + s * 3.6
    roof = fy + 12.0
    b.box([dx, (fy + 4.6 + roof) / 2.0, pz], [2.2, roof - fy - 4.6, 2.2], "#c9862f", material="metal")
    b.box([dx, fy + 9.4, pz], [3.0, 0.7, 3.0], "#8c5a1c", material="metal")
    b.box([dx, fy + 3.9, pz], [2.8, 1.6, 2.8], BRASS, material="metal")
    # the gutter it empties into, kerbed, and the pipe's bracket on the wall
    sbx(b, s, dx - 3.4, dx + 3.4, fy, fy + 0.7, abs(pz) - 1.9, abs(pz) - 1.5, LIME_DARK)
    sbx(b, s, dx - 3.4, dx + 3.4, fy, fy + 0.7, abs(pz) + 2.0, abs(pz) + 2.4, LIME_DARK)
    sbx(b, s, dx - 3.4, dx - 3.0, fy, fy + 0.7, abs(pz) - 1.5, abs(pz) + 2.0, LIME_DARK)
    sbx(b, s, dx + 3.0, dx + 3.4, fy, fy + 0.7, abs(pz) - 1.5, abs(pz) + 2.0, LIME_DARK)
    sbx(b, s, dx - 3.0, dx + 3.0, fy, fy + 0.12, abs(pz) - 1.5, abs(pz) + 2.0, "#2c7ea8", collide=False)
    b.mark("drain", dx, fy + 0.2, dz - s * 0.6, index=lift["k"])


def _undergrounds(b: ArenaArea) -> None:
    """The galleries: the cistern's, in from the quay either side of the
    great stair and along to the foot of the lower lifts; and the cellars',
    in from the lift tower's square and along to the upper ones."""
    for s in (-1.0, 1.0):
        def sides(d):
            """Doors given for the southern half, turned for the northern."""
            if s > 0:
                return d
            flip = {"z-": "z+", "z+": "z-"}
            out = {}
            for side, rows in d.items():
                if side in flip:
                    out[flip[side]] = rows
                else:
                    out[side] = [(-c, -a, h) for a, c, h in rows]
            return out
        z = lambda a0, a1: zr(s, a0, a1)                                    # noqa: E731
        # in from the quay
        _vault(b, -296.0, -236.0, *z(34.0, 46.0), QUAY_Y, 13.0,
               sides({"x-": [(35.0, 45.0, 13.0)], "x+": [(35.0, 45.0, 12.0)]}), band="sh_az9")
        # along to the lift
        _vault(b, -236.0, -220.0, *z(30.0, 134.0), QUAY_Y, 15.0,
               sides({"z-": [(-234.0, -222.0, 13.6)], "x-": [(35.0, 45.0, 12.0)], "z+": [(-234.0, -222.0, 13.6)]}),
               band="sh_az9")
        # the drain chamber, and out on its far side
        _vault(b, -236.0, -212.0, *z(134.0, 166.0), QUAY_Y, 15.0,
               sides({"z-": [(-234.0, -222.0, 13.6)], "z+": [(-223.0, -213.0, 13.0)]}), ribs="z", gap=16.0, band="sh_az2")
        _vault(b, -224.0, -212.0, *z(166.0, 178.0), QUAY_Y, 15.0,
               sides({"z-": [(-223.0, -213.0, 13.0)], "x+": [(167.0, 177.0, 15.0)]}), ribs="z")
        for a in (166.0, 177.0):
            sbx(b, s, -212.0, -196.0, QUAY_Y, 20.0, a, a + 1.0, VAULT)
            sbx(b, s, -196.0, -172.0, 0.0, HILL_Y + 2.6, a, a + 1.0, LIME)
        sbx(b, s, -197.0, -195.94, 19.94, HILL_Y + 2.6, 167.0, 177.0, LIME)
        steps(b, "x", -212.0, -172.0, *z(167.0, 177.0), QUAY_Y, HILL_Y, LIME, fill=QUAY_Y - 0.4)
        sbx(b, s, -196.0, -172.0, 0.0, QUAY_Y - 0.4, 167.0, 177.0, VAULT_DARK)
        for x in (-206.0, -188.0):
            for a, side in ((167.35, 1.0), (176.65, -1.0)):
                y = QUAY_Y + (x + 212.0) / 2.0 + 6.4
                b.box([x, y, s * a], [0.7, 1.3, 0.7], "#ffdf8c", material="neon", collide=False)
        _keep(-198.0, -170.0, *z(164.0, 180.0))
        # ---- under the crown: the cellars' two galleries
        _vault(b, 180.0, 196.0, *z(34.0, 62.0), FOOT_Y, 29.0,
               sides({"z-": [(182.0, 194.0, 27.6)], "z+": [(182.0, 194.0, 27.6)]}), ribs="z", band="sh_az7")
        _vault(b, 172.0, 196.0, *z(62.0, 94.0), FOOT_Y, 29.0,
               sides({"z-": [(182.0, 194.0, 27.6)], "z+": [(181.0, 191.0, 27.0)]}), ribs="z", gap=16.0, band="sh_az7")
        _vault(b, 172.0, 196.0, *z(94.0, 106.0), FOOT_Y, 29.0,
               sides({"z-": [(181.0, 191.0, 27.0)], "x-": [(95.0, 105.0, 29.0)]}), ribs="z", lamps=False)
        steps(b, "x", 180.0, 152.0, *z(95.0, 105.0), FOOT_Y, MID_Y, LIME, fill=FOOT_Y - 0.4)
        sbx(b, s, 152.0, 172.0, 0.0, FOOT_Y - 0.4, 95.0, 105.0, VAULT_DARK)
        for a in (94.0, 105.0):
            sbx(b, s, 152.0, 172.0, 0.0, MID_Y + 2.6, a, a + 1.0, LIME)
        sbx(b, s, 171.94, 173.0, 28.94, MID_Y + 2.6, 95.0, 105.0, LIME)
        for x in (176.0, 162.0):
            for a in (95.35, 104.65):
                y = FOOT_Y + max(0.0, (180.0 - x) / 2.0) + 6.4
                b.box([x, y, s * a], [0.7, 1.3, 0.7], "#ffdf8c", material="neon", collide=False)
        _keep(150.0, 174.0, *z(92.0, 108.0))
    _cistern(b)
    _cellars(b)


def _cistern(b: ArenaArea) -> None:
    """The Old Cistern under the Water House: a forest of columns standing
    in clear shallow water, arches from head to head, daylight falling
    through the gratings of the square above; the stair up into the Water
    House along its south wall."""
    x0, x1, z0, z1 = CISTERN
    f, r = QUAY_Y, 19.0
    room_walls(b, CISTERN, 1.0, f, r, VAULT,
               doors={"z-": [(-234.0, -222.0, 16.0)], "z+": [(-234.0, -222.0, 16.0)]})
    # the floor under the open shaft of the stair
    bx(b, -164.0, -128.0, 0.0, f, 10.0, 18.0, VAULT_DARK, studs=True)
    # walks round the water and across it, the water itself over a floor of tiles
    walks = [rect(x0 + 1.0, -218.0, z0 + 1.0, z1 - 1.0), rect(-218.0, x1 - 1.0, z0 + 1.0, z0 + 7.0),
             rect(-218.0, x1 - 1.0, z1 - 7.0, z1 - 1.0), rect(-218.0, x1 - 1.0, -3.0, 3.0)]
    for area in walks:
        slab(b, area, f + 1.0, 1.0, "#d9c49b", studs=True)
    for za, zb in ((z0 + 7.0, -3.0), (3.0, z1 - 7.0)):
        nx = 8
        for k in range(nx):
            xa = -218.0 + (x1 - 1.0 + 218.0) * k / nx
            xb = -218.0 + (x1 - 1.0 + 218.0) * (k + 1) / nx
            part = bx(b, xa, xb, f + 0.01, f + 0.08, za, zb, "#3f9fd0", collide=False, decal="sh_az4")
            part["dw"] = 1
        bx(b, -218.0, x1 - 1.0, f + 0.3, f + 0.62, za, zb, "#58c6e6", collide=False, material="glass", alpha=0.45)
    # the columns and the arches from one to the next
    xs = [x0 + 18.0 + k * 15.0 for k in range(7)]
    zs = (-20.0, -9.0, 9.0, 20.0)
    for x in xs:
        for z in zs:
            if z > 0 and -166.0 < x < -126.0 and z < 20.0:
                continue                                  # (the stair stands here)
            b.box([x, f + 1.2, z], [3.2, 2.4, 3.2], VAULT_DARK)
            b.cyl([x, f + 2.4 + 4.3, z], [2.2, 8.6, 2.2], "#ead7b2")
            b.box([x, f + 11.5, z], [3.0, 1.0, 3.0], LIME)
            b.box([x, f + 12.5, z], [3.8, 1.0, 3.8], LIME)
    for z in zs:
        # (the beam over the stair stops short of it)
        bx(b, x0 + 1.0, -166.0 if z == 9.0 else x1 - 1.0, r - 2.0, r - 0.02, z - 1.0, z + 1.0, VAULT)
        for x in xs:
            if z > 0 and -166.0 < x < -126.0 and z < 20.0:
                continue
            for k, w in ((0, 6.0), (1, 4.4)):
                b.box([x, r - 2.0 - 0.45 - k * 0.9, z], [w, 0.9, 1.7 - k * 0.1], VAULT)
            b.box([x, f + 13.5, z], [3.0, 1.0, 1.4], VAULT)
    for x in xs:
        for za, zb in ((z0 + 1.0, -21.0), (-19.0, -10.0), (-8.0, 8.0), (10.0, 19.0), (21.0, z1 - 1.0)):
            if za > 0 and zb < 20.0 and -166.0 < x < -126.0:
                continue
            bx(b, x - 0.8, x + 0.8, r - 1.6, r - 0.02, za, zb, VAULT_DARK)
    # the stair, a block of masonry with walls up both sides
    steps(b, "x", -164.0, -128.0, 10.6, 17.4, f, HILL_Y, LIME, fill=f - 0.4)
    rail_walls(b, "x", -164.0, -138.0, (10.3, 17.7), f, f + 20.0 * 26.0 / 36.0, LIME_DARK, h=2.4, t=0.6, every=5.2, foot=3.0)
    # the daylight: a shaft of it from each grating
    for x, z in ((-211.0, 0.0), (-196.0, -14.5), (-181.0, 14.5), (-151.0, -14.5), (-196.0, 14.5), (-136.0, -14.5)):
        b.box([x, (f + r) / 2.0 + 0.3, z], [5.0, r - f - 0.6, 5.0], "#fff0c0", material="neon", alpha=0.1, collide=False)
        b.box([x, r - 0.06, z], [5.4, 0.12, 5.4], "#fff6d8", material="neon", collide=False)
    for x in xs[::2]:
        for z in (z0 + 1.35, z1 - 1.35):
            b.box([x + 7.5, f + 7.4, z], [0.7, 1.3, 0.7], "#ffdf8c", material="neon", collide=False)
    RIGS["cistern"].append((x0 + 18.0, f, z0 + 7.0, x1 - 1.0, z1 - 7.0))
    # the boatman and the plaque that says how old the place is
    face(b, "x+", x0 + 1.0, 0.0, f + 5.0, 16.0, 4.0, sign_decal("THE OLD CISTERN", NAVY, "#ffffff", 4.0), NAVY, out=0.12, t=0.24)


def _cellars(b: ArenaArea) -> None:
    """The wine cellars under the crown: barrels as tall as a house down
    both walls, candles on the casks, the long tasting table, and the stair
    up into the courtyard."""
    x0 = CELLAR[0]
    f, r = FOOT_Y, 29.0
    _vault(b, 128.0, 148.0, -6.0, 6.0, f, 28.0, {"x-": [(-5.0, 5.0, 28.0)], "x+": [(-5.0, 5.0, 27.0)]}, band="sh_az7", gap=10.0)
    room_walls(b, CELLAR, 1.0, f, r, "#d8b283",
               doors={"x-": [(-5.0, 5.0, 27.0)], "z-": [(182.0, 194.0, 27.6)], "z+": [(182.0, 194.0, 27.6)]})
    bx(b, 156.0, 176.0, 0.0, f, -6.0, 6.0, VAULT_DARK, studs=True)
    steps(b, "x", 184.0, 156.0, -5.0, 5.0, f, MID_Y, LIME, fill=f - 0.4)
    for s in (-1.0, 1.0):
        sbx(b, s, 156.0, 176.0, r, MID_Y + 2.6, 5.0, 6.0, LIME)
        rail_walls(b, "x", 184.0, 156.0, (s * 5.5,), f, MID_Y - 2.6, TIMBER, h=2.4, t=0.6, every=5.6, foot=14.0)
        # the great barrels lying along the outer walls, on their cradles
        for k in range(3):
            cx = 154.0 + k * 9.4
            cz = s * 28.0
            b.box([cx, f + 0.7, cz], [5.4, 1.4, 9.0], TIMBER_DARK)
            b.cyl([cx, f + 5.0, cz], [7.8, 9.0, 7.8], "#9c5e30", r=[math.pi / 2.0, 0.0, 0.0])
            for off in (-3.6, -1.4, 1.4, 3.6):
                b.cyl([cx, f + 5.0, cz + off], [8.0, 0.5, 8.0], IRON_DARK, r=[math.pi / 2.0, 0.0, 0.0], collide=False,
                      material="metal")
            face(b, "z-" if s > 0 else "z+", cz - s * 4.5, cx, f + 3.6, 3.0, 2.8, "sh_cask%d" % (1 + k % 2), "#b8783f",
                 out=0.08)
            b.box([cx, f + 1.9, cz - s * 4.9], [0.5, 0.5, 0.9], BRASS, material="metal")
            RIGS["candles"].append((cx + 4.7, f + 1.4, cz - s * 3.0))
            b.box([cx + 4.7, f + 0.7, cz - s * 3.0], [1.4, 1.4, 1.4], TIMBER)
        # small casks, stacked three and two
        for k in range(4):
            cz = s * (9.8 + k * 3.0)
            b.cyl([151.4, f + 1.4, cz], [2.8, 3.4, 2.8], "#a8683a", r=[0.0, 0.0, math.pi / 2.0], collide=False)
        sbx(b, s, 149.7, 153.1, f, f + 0.4, 8.4, 20.2, TIMBER_DARK)
        for k in range(3):
            cz = s * (11.3 + k * 3.0)
            b.cyl([151.4, f + 3.9, cz], [2.8, 3.4, 2.8], "#b87a48", r=[0.0, 0.0, math.pi / 2.0], collide=False)
        # the tasting table, its benches, bottles and glasses
        ty = f + 2.4
        cx = 168.0
        cz = s * 14.0
        b.box([cx, ty, cz], [14.0, 0.5, 3.6], TIMBER)
        for k in (-5.6, 5.6):
            b.box([cx + k, f + 1.08, cz], [0.8, 2.16, 2.8], TIMBER_DARK)
        for k in (-1.0, 1.0):
            b.box([cx, f + 1.3, cz + k * 3.4], [13.0, 0.4, 1.4], TIMBER)
            for q in (-5.0, 5.0):
                b.box([cx + q, f + 0.55, cz + k * 3.4], [0.6, 1.1, 1.2], TIMBER_DARK)
        for k in range(5):
            b.cyl([cx - 5.0 + k * 2.5, ty + 0.85, cz + (0.5 if k % 2 else -0.4)], [0.5, 1.2, 0.5],
                  ("#2f5a34", "#5a1a2a")[k % 2], collide=False)
        RIGS["candles"].append((cx - 1.2, ty + 0.25, cz))
        RIGS["candles"].append((cx + 3.8, ty + 0.25, cz))
        RIGS["folk"].append((cx - 3.0, f + 1.5, cz + s * 3.4, math.pi if s > 0 else 0.0, "taster", {}))
        RIGS["folk"].append((cx + 2.0, f + 1.5, cz - s * 3.4, 0.0 if s > 0 else math.pi, "taster", {}))
    # beams across, lamps hung from them
    for k in range(5):
        x = 152.0 + k * 9.6
        for s in (-1.0, 1.0):
            sbx(b, s, x - 0.7, x + 0.7, r - 1.3, r - 0.02, 6.2, 33.0, TIMBER_DARK)
            if k % 2 == 0:
                for a in (14.0, 24.0):
                    b.box([x, r - 2.2, s * a], [0.16, 1.8, 0.16], IRON_DARK, collide=False)
                    b.box([x, r - 3.5, s * a], [1.1, 1.1, 1.1], "#ffcf6a", material="neon", collide=False)
    face(b, "x+", x0 + 1.0, 14.0, f + 7.0, 9.0, 2.6, sign_decal("THE CROWN CELLARS", "#6a1f2e", "#ffe6b0", 9.0 / 2.6), "#6a1f2e",
         out=0.12, t=0.24)
    _keep(154.0, 178.0, -8.0, 8.0)


# ================================================================ the stair
def _mural(col: int, row: int) -> str:
    """The picture on the great stair, tile by tile: a sardine as long as a
    street leaping over the seven hills with the sun coming up under its
    chin, inside a border of lozenges.  44 tiles across, 20 up."""
    if col in (0, 43) or row in (0, 19):
        return COBALT if ((col + row) // 2) % 2 else LEMON
    if col in (1, 42) or row in (1, 18):
        return WHITE
    x, y = col + 0.5, row + 0.5
    # the sardine, arched over the hills: back, flank, belly, tail, eye
    u = (x - 23.5) / 14.0
    mid = 12.6 - 2.6 * u * u
    half = 3.3 * math.sqrt(max(0.0, 1.0 - u * u)) * (1.0 - 0.18 * u) if abs(u) < 1.0 else 0.0
    v = y - mid
    if half > 0.35 and abs(v) < half:
        if abs(x - 33.5) < 1.1 and abs(v - 0.7) < 1.1:
            return "#141a26" if abs(x - 33.5) < 0.6 and abs(v - 0.7) < 0.6 else WHITE
        if v > half - 1.05:
            return NAVY
        if v > half * 0.12:
            return COBALT
        if abs(x - 30.5) < 0.6:
            return NAVY
        if v > -half + 1.0 and int(x) % 4 == 1 and abs(v) < half * 0.5:
            return "#6fa0dc"
        return "#c3d6e8"
    if x < 11.0:
        k = (11.0 - x) / 6.0
        ty = 9.3 + 0.2 * (x - 10.0)
        if 3.6 < x and abs(abs(y - ty) - k * 2.6) < 1.15 + 0.2 * k:
            return NAVY
    # fins
    if 20.0 < x < 25.0 and 0 < y - (mid + half) < 1.6 - 0.25 * (x - 20.0):
        return COBALT
    # the sun
    d, ang = math.hypot(x - 36.5, y - 6.4), math.atan2(y - 6.4, x - 36.5)
    hill = 4.6 + 1.6 * math.sin(x * 0.92 + 0.2) + 0.5 * math.sin(x * 0.31 + 1.0)
    if y < 3.0:
        return "#2f74d0" if int(row) % 2 else (WHITE if (col // 2 + row) % 3 == 0 else COBALT)
    if y < hill:
        return (TERRA, "#f0a53a", "#e2734a", "#f6d78a", TERRA_DARK)[(col // 2 * 3 + row) % 5]
    if d < 3.6: return LEMON
    if d < 4.6: return "#ff9d2e"
    if d < 7.4 and math.cos(ang * 9.0) > 0.2: return "#ffc24a"
    if (col * 5 + row * 11) % 29 == 0: return WHITE
    return "#cbe2f7"


def _stairway(b: ArenaArea) -> None:
    """The great stair from the quay to the Water House: two flights with a
    walk across between them, a picture in tiles on its risers that only
    comes together from the quay, and the aqueduct's water coming down in
    basins on either side."""
    risers = []
    for k in range(12):
        risers.append((-296.0 + 28.0 / 12.0 * k, QUAY_Y + k))
    for k in range(8):
        risers.append((-260.0 + 2.5 * k, TERRACE_Y + k))
    steps(b, "x", -296.0, -268.0, -22.0, 22.0, QUAY_Y, TERRACE_Y, LIME, fill=0.0)
    bx(b, -268.0, -260.0, 0.0, TERRACE_Y, -22.0, 22.0, LIME, studs=True)
    steps(b, "x", -260.0, -240.0, -22.0, 22.0, TERRACE_Y, HILL_Y, LIME, fill=0.0)
    for row, (x, y) in enumerate(risers):
        col = 0
        while col < 44:
            c = _mural(col, row)
            end = col + 1
            while end < 44 and _mural(end, row) == c:
                end += 1
            bx(b, x - 0.1, x, y + 0.02, y + 1.0, -22.0 + col, -22.0 + end, c, collide=False)
            col = end
    RIGS["mural"] = [(round(x, 3), y) for x, y in risers]
    for s in (-1.0, 1.0):
        # the walk's two little bridges, the street either side of the stair
        sbx(b, s, -268.0, -260.0, 0.0, 12.6, 22.0, 30.0, LIME_DARK)
        sbx(b, s, -268.0, -260.0, 14.0, TERRACE_Y, 22.0, 30.0, LIME, studs=True)
        basins = [(-296.0 + 28.0 / 6.0 * k, -296.0 + 28.0 / 6.0 * (k + 1), QUAY_Y + 2.0 * k) for k in range(6)]
        basins += [(-260.0 + 5.0 * k, -260.0 + 5.0 * (k + 1), TERRACE_Y + 2.0 * k) for k in range(4)]
        for k, (xa, xb, y) in enumerate(basins):
            sbx(b, s, xa, xb, 0.0, y + 0.4, 23.0, 29.0, "#8fc4d8")
            sbx(b, s, xa, xa + 0.7, y + 0.4, y + 1.5, 23.0, 29.0, LIME)
            sbx(b, s, xa + 0.7, xb, y + 1.0, y + 1.3, 23.0, 29.0, POOL, collide=False, material="glass", alpha=0.7)
            sbx(b, s, xb - 0.5, xb - 0.1, y + 1.2, y + 3.4 - (0.6 if k in (5, 9) else 0.0), 23.6, 28.4, "#d8f4ff",
                collide=False, material="glass", alpha=0.55)
            for a in (22.0, 29.0):
                sbx(b, s, xa, xb, 0.0, y + 2.7, a, a + 1.0, LIME)
                sbx(b, s, xa - 0.1, xb + 0.0, y + 2.7, y + 3.0, a - 0.14, a + 1.14, WHITE)
            RIGS["cascade"].append((xa, y, s))
        # the pool at the foot
        sbx(b, s, -306.0, -305.0, QUAY_Y - 0.2, QUAY_Y + 1.5, 20.0, 32.0, LIME)
        for a in (20.0, 31.0):
            sbx(b, s, -305.0, -296.0, QUAY_Y - 0.2, QUAY_Y + 1.5, a, a + 1.0, LIME)
        sbx(b, s, -305.0, -296.1, QUAY_Y + 0.02, QUAY_Y + 0.1, 21.0, 31.0, "#3f9fd0", collide=False)
        sbx(b, s, -305.0, -296.1, QUAY_Y + 0.8, QUAY_Y + 1.1, 21.0, 31.0, POOL, collide=False, material="glass", alpha=0.7)
        RIGS["fountains"].append((-300.6, QUAY_Y + 1.1, s * 26.0, 3.0, 5))
        # the rill that feeds it, across the square from the Water House
        for a in (24.0, 27.4):
            sbx(b, s, -240.0, -168.0, HILL_Y - 0.2, HILL_Y + 0.5, a, a + 0.6, LIME)
        sbx(b, s, -240.0, -168.0, HILL_Y + 0.02, HILL_Y + 0.26, 24.6, 27.4, POOL, collide=False, material="glass", alpha=0.75)
        _keep(-306.0, -238.0, *zr(s, 0.0, 32.0))
        _keep(-240.0, -168.0, *zr(s, 23.0, 29.0))
        # the way into the galleries: a rusticated arch in the terrace's wall
        face_z = zr(s, 30.0, 46.0)
        sbx(b, s, -296.5, -295.98, QUAY_Y - 0.2, 13.0, 33.0, 35.0, LIME)
        sbx(b, s, -296.5, -295.98, QUAY_Y - 0.2, 13.0, 45.0, 46.0, LIME)
        sbx(b, s, -296.5, -295.98, 13.0, 14.6, 33.0, 46.0, LIME)
        face(b, "x-", -296.5, s * 40.0, 12.96, 9.6, 1.6, sign_decal("OLD CISTERN", NAVY, "#ffffff", 6.0), NAVY, out=0.1, t=0.2)
        u = face_z[0] + 0.1 if s > 0 else face_z[1] - 3.0
        tiled(b, "x-", -296.0, u, u + 2.9, QUAY_Y, 14.6, "sh_az9", 3.0)


# =============================================================== the houses
TILE_WALL = {1: "#e3edf7", 2: "#dfeaf6", 3: "#dcefe2", 4: "#e6eef8", 5: "#dbe6f4", 6: "#fbe9b0", 7: "#f7dcd8", 8: "#d2ecec",
             10: "#f6e3c4", 11: "#e4eed0"}
BLOOMS = ("#e8457f", "#c83ad0", "#f0564a", "#ff8a3c", "#ffd23a", "#fff3f6")
AWNINGS = ("#d8322a", "#1f6fb8", "#2a9a62", "#f0a22a", "#e8567a", "#fdf9f0")


def _on(b, side: str, at: float, u0, u1, y0, y1, o0, o1, c, **kw):
    """A box standing on a wall: u0..u1 along it, o0..o1 out from it."""
    ox, oz = FACE_OUT[side]
    if side[0] == "x":
        xa, xb = sorted((at + ox * o0, at + ox * o1))
        return bx(b, xa, xb, y0, y1, u0, u1, c, **kw)
    za, zb = sorted((at + oz * o0, at + oz * o1))
    return bx(b, u0, u1, y0, y1, za, zb, c, **kw)


def window(b, side: str, at: float, u: float, y: float, w: float = 2.2, h: float = 3.2, name: str = "sh_w1",
           sill: bool = True, out: float = 0.14, colour: str = LIME) -> None:
    """A window: the painted sheet (surround, shutters, panes) and a stone
    sill under it."""
    face(b, side, at, u, y, w, h, name, colour, out=out, t=0.12)
    if sill:
        _on(b, side, at, u - w / 2.0 - 0.2, u + w / 2.0 + 0.2, y - 0.28, y, 0.0, 0.5, LIME)


def _balcony(b, side: str, at: float, u0: float, u1: float, y: float, deep: float = 1.5) -> None:
    """An iron balcony: a stone slab and a railing of wrought iron painted
    on clear sheets, with a solid hand rail."""
    _on(b, side, at, u0, u1, y - 0.3, y, 0.0, deep, LIME_DARK)
    _on(b, side, at, u0, u1, y + 2.3, y + 2.5, deep - 0.16, deep, IRON_DARK, material="metal")
    ox, oz = FACE_OUT[side]
    n = max(1, int(round((u1 - u0) / 4.0)))
    for k in range(n):
        w = (u1 - u0) / n
        face(b, side, at + (ox + oz) * (deep - 0.08), u0 + (k + 0.5) * w, y, w, 2.3, "sh_iron", IRON_DARK, out=0.0, t=0.05,
             sticker=True)
    for u, turn in ((u0, -1.0), (u1, 1.0)):
        if side[0] == "x":
            sd = "z+" if turn > 0 else "z-"
            face(b, sd, u, at + ox * deep / 2.0, y, deep, 2.3, "sh_iron", IRON_DARK, out=0.0, t=0.05, sticker=True)
        else:
            sd = "x+" if turn > 0 else "x-"
            face(b, sd, u, at + oz * deep / 2.0, y, deep, 2.3, "sh_iron", IRON_DARK, out=0.0, t=0.05, sticker=True)


def _tiles_on(part: Dict[str, Any], decal: str = "sh_roof") -> Dict[str, Any]:
    part["dec"] = decal
    part["dw"] = 1
    return part


def _roof_box(b, x0, x1, y0, y1, z0, z1, c, along: str) -> None:
    """One tier of a tiled roof, its rows of tiles running down from a ridge
    along ``along``."""
    if along == "x":
        _tiles_on(bx(b, x0, x1, y0, y1, z0, z1, c))
    else:
        _tiles_on(b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0], [z1 - z0, y1 - y0, x1 - x0], c,
                        r=[0.0, math.pi / 2.0, 0.0]))


def _gable_roof(b, x0, x1, z0, z1, y, c, tiers: int = 3, over: float = 0.8, along: str = "x", rise: float = 1.1,
                ends: float = 0.0) -> float:
    """A terracotta roof with its ridge along ``along``: an eave and steps up
    to a ridge of capping tiles.  Returns the ridge's height."""
    ex, ez = (ends, over) if along == "x" else (over, ends)
    _roof_box(b, x0 - ex, x1 + ex, y, y + 0.55, z0 - ez, z1 + ez, c, along)
    half = ((z1 - z0) if along == "x" else (x1 - x0)) / 2.0
    top = y + 0.55
    for k in range(tiers):
        inset = half * (k + 0.55) / (tiers + 0.25)
        if along == "x":
            _roof_box(b, x0 - ends, x1 + ends, top, top + rise, z0 + inset, z1 - inset, c, along)
        else:
            _roof_box(b, x0 + inset, x1 - inset, top, top + rise, z0 - ends, z1 + ends, c, along)
        top += rise
    if along == "x":
        zc = (z0 + z1) / 2.0
        bx(b, x0 - ends - 0.05, x1 + ends + 0.05, top - 0.05, top + 0.35, zc - 0.5, zc + 0.5, TERRA_DARK)
    else:
        xc = (x0 + x1) / 2.0
        bx(b, xc - 0.5, xc + 0.5, top - 0.05, top + 0.35, z0 - ends - 0.05, z1 + ends + 0.05, TERRA_DARK)
    return top + 0.35


def _hip(b, x0, x1, z0, z1, y, c, tiers: int = 3, over: float = 0.8, along: str = "x", rise: float = 1.1) -> float:
    """A roof that slopes on all four sides."""
    _roof_box(b, x0 - over, x1 + over, y, y + 0.55, z0 - over, z1 + over, c, along)
    half = min(x1 - x0, z1 - z0) / 2.0
    top = y + 0.55
    for k in range(tiers):
        inset = half * (k + 0.55) / (tiers + 0.25)
        _roof_box(b, x0 + inset, x1 - inset, top, top + rise, z0 + inset, z1 - inset, c, along)
        top += rise
    return top


def facade(b, side: str, at: float, u0: float, u1: float, y0: float, y1: float, st: Dict[str, Any], rng: random.Random,
           ground: bool = True, fancy: bool = True) -> None:
    """Dress one side of a house: its tiles, windows, a door, a balcony, a
    shop with its awning."""
    w = u1 - u0
    if st.get("tile"):
        tiled(b, side, at, u0 + 0.05, u1 - 0.05, y0 + (1.3 if ground else 0.05), y1 - 0.7, "sh_az%d" % st["tile"], 6.6, st["wall"])
    own = random.Random(int(u0 * 31.0) + int(at * 17.0) + int(y0))      # the flowers' own dice: they never move a house
    bays = max(1, int(round((w - 1.0) / (4.8 if fancy else 6.4))))
    bw = w / bays
    y = y0
    if ground:
        door = rng.randrange(bays)
        shop = st.get("shop")
        if shop and bays >= 2:
            sw = w - bw - 1.2
            su = (u0 + bw + 0.6 + u1 - 0.6) / 2.0 if door == 0 or bays == 2 and door == 0 else (u0 + 0.6 + u1 - bw - 0.6) / 2.0
            door = 0 if su > (u0 + u1) / 2.0 else bays - 1
            face(b, side, at, su, y + 0.5, sw, 4.2, "sh_shop%d" % shop, WHITE, out=0.16, t=0.14)
            _on(b, side, at, su - sw / 2.0, su + sw / 2.0, y - 0.2, y + 0.5, 0.0, 0.4, LIME)
            _awning(b, side, at, su, y + 5.4, sw + 0.4, st.get("awning", "#d8322a"))
        for k in range(bays):
            u = u0 + (k + 0.5) * bw
            if k == door:
                face(b, side, at, u, y + 0.3, 3.0, 5.0, "sh_d%d" % rng.randint(1, 4), LIME, out=0.16, t=0.14)
                _on(b, side, at, u - 1.8, u + 1.8, y - 0.3, y + 0.3, 0.0, 1.0, LIME)
                if own.random() < 0.45 and bw > 5.4:
                    for q in (-2.35, 2.35):
                        _doorpot(b, side, at, u + q, y, own.choice(BLOOMS))
            elif not shop:
                window(b, side, at, u, y + 1.7, 2.3, 3.0, "sh_w%d" % st["win"], sill=fancy)
                _cat(st, side, at, u, y + 1.7)
        y += 5.9
    row = 0
    while y + 4.0 < y1 - 0.4:
        long_one = fancy and row == 0 and st.get("balcony") and w > 8.0
        for k in range(bays):
            u = u0 + (k + 0.5) * bw
            if long_one:
                face(b, side, at, u, y + 0.05, 2.3, 3.8, "sh_w%d" % (st["win"] if k % 2 else 8), LIME, out=0.14, t=0.12)
            else:
                kind = st["win"] if rng.random() < 0.8 else rng.choice((5, 6, 7))
                window(b, side, at, u, y + 0.9, 2.2, 3.0, "sh_w%d" % kind, sill=fancy)
                if fancy:
                    _cat(st, side, at, u, y + 0.9)
        if long_one:
            _balcony(b, side, at, u0 + 0.7, u1 - 0.7, y)
            if own.random() < 0.7:
                bloom = _on(b, side, at, u0 + 1.2, u1 - 1.2, y + 1.75, y + 2.75, 1.42, 1.98, own.choice(BLOOMS), collide=False)
                _tiles_on(bloom, "sh_bloom")
        y += 4.8
        row += 1
    if ground and not st.get("tile") and not st.get("shop") and own.random() < 0.6:
        _vine(b, side, at, u0 if own.random() < 0.5 else u1, (u0 + u1) / 2.0, y0, min(y1 - y0 - 1.6, own.uniform(8.0, 13.0)),
              own.choice(BLOOMS[:4]))


def _doorpot(b, side: str, at: float, u: float, y: float, bloom: str) -> None:
    """A square pot of flowers beside a door."""
    _on(b, side, at, u - 0.6, u + 0.6, y - 0.2, y + 1.1, 0.35, 1.55, TERRA)
    _tiles_on(_on(b, side, at, u - 0.75, u + 0.75, y + 1.1, y + 2.1, 0.2, 1.7, bloom, collide=False), "sh_bloom")


def _vine(b, side: str, at: float, corner: float, mid: float, y: float, h: float, bloom: str) -> None:
    """A bougainvillea up the corner of a house and along over its door."""
    o = 1.0 if mid > corner else -1.0
    def patch(ua, ub, ya, yb, out, c):
        lo, hi = sorted((corner + o * ua, corner + o * ub))
        _tiles_on(_on(b, side, at, lo, hi, y + ya, y + yb, 0.0, out, c, collide=False), "sh_bloom")
    patch(0.1, 0.9, -0.2, h - 1.0, 0.34, "#4f9a3e")
    patch(-0.1, 2.9, h - 2.6, h - 0.5, 0.78, bloom)
    patch(0.3, 5.0, h - 1.4, h, 0.95, bloom)
    patch(3.6, 4.5, h - 2.5, h - 1.4, 0.6, bloom)


def _cat(st: Dict[str, Any], side: str, at: float, u: float, y: float) -> None:
    """In one street there is a cat in every window."""
    if st.get("cats"):
        ox, oz = FACE_OUT[side]
        x, z = (at + ox * 0.34, u) if side[0] == "x" else (u, at + oz * 0.34)
        RIGS["cats"].append((round(x, 2), y, round(z, 2), round(math.atan2(ox, oz), 3)))


def _awning(b, side: str, at: float, u: float, y: float, w: float, c: str) -> None:
    """A striped awning over a shop, on its way down from the wall."""
    ox, oz = FACE_OUT[side]
    yaw = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}[side]
    p = [at + ox * 1.35, y, u] if side[0] == "x" else [u, y, at + oz * 1.35]
    part = b.box(p, [w, 0.2, 2.8], c, r=[0.28, yaw, 0.0], collide=False)
    _tiles_on(part, "sh_awn")


def house(b, area: Rect, base: float, h: float, front: str, st: Dict[str, Any], rng: random.Random, *,
          sides: Sequence[Tuple[str, float]] = (), sink: float = 1.2, roof: str = "gable", along: str = "") -> float:
    """A house of the city: plastered or tiled walls, limestone at its foot,
    its corners and its cornice, windows and a door, a terracotta roof or a
    terrace with somebody's washing on it.  ``sides`` are the other walls
    that show, each with the height its ground is at.  Returns the height of
    the roof you would stand on."""
    x0, x1, z0, z1 = area
    top = base + h
    RIGS["houses"].append((x0, x1, z0, z1, base, top, st["wall"], st["roof"]))
    body = bx(b, x0, x1, base - sink, top, z0, z1, st["wall"])
    if not st.get("tile"):
        _tiles_on(body, "sh_plaster")
    long_x = front[0] == "z"
    # the foot and the cornice run along the street and stop just inside the
    # party walls, so neighbours never fight over a corner
    foot = st.get("band") or LIME
    if long_x:
        bx(b, x0 + 0.02, x1 - 0.02, base - sink, base + 1.3, z0 - 0.14, z1 + 0.14, foot)
        bx(b, x0 + 0.02, x1 - 0.02, top - 0.7, top - 0.01, z0 - 0.3, z1 + 0.3, LIME)
    else:
        bx(b, x0 - 0.14, x1 + 0.14, base - sink, base + 1.3, z0 + 0.02, z1 - 0.02, foot)
        bx(b, x0 - 0.3, x1 + 0.3, top - 0.7, top - 0.01, z0 + 0.02, z1 - 0.02, LIME)
    at = {"x-": x0, "x+": x1, "z-": z0, "z+": z1}
    span = {"x-": (z0, z1), "x+": (z0, z1), "z-": (x0, x1), "z+": (x0, x1)}
    u0, u1 = span[front]
    if st.get("quoins"):
        for a, c in ((u0 + 0.03, u0 + 0.8), (u1 - 0.8, u1 - 0.03)):
            _on(b, front, at[front], a, c, base + 1.3, top - 0.7, 0.0, 0.16, LIME)
    facade(b, front, at[front], u0, u1, base, top, st, rng, ground=True)
    for side, gy in sides:
        a, c = span[side]
        facade(b, side, at[side], a, c, max(gy, base), top, st, rng, ground=False, fancy=False)
    ridge = along or ("x" if long_x else "z")
    if roof == "terrace":
        slab(b, rect(x0 + 0.02, x1 - 0.02, z0 + 0.02, z1 - 0.02), top + 0.3, 0.3, "#d98a5c", studs=True)
        for side in ("x-", "x+", "z-", "z+"):
            a, c = span[side]
            if side[0] == "x":
                a, c = a + 0.5, c - 0.5
            _on(b, side, at[side], a, c, top + 0.3, top + 1.6, -0.5, 0.0 if side == front else -0.02, WHITE)
        RIGS["roofs"].append((x0, x1, z0, z1, top + 0.3, rng.random()))
        return top + 0.3
    if roof == "hip":
        y = _hip(b, x0, x1, z0, z1, top, st["roof"], 3, 0.8, ridge)
    else:
        y = _gable_roof(b, x0 + 0.02, x1 - 0.02, z0, z1, top, st["roof"], 3, 0.8, ridge)
    if rng.random() < 0.6:
        cx = x0 + (x1 - x0) * rng.uniform(0.2, 0.8)
        cz = z0 + (z1 - z0) * (0.3 if rng.random() < 0.5 else 0.7)
        b.box([cx, y - 0.6, cz], [1.4, 3.4, 1.4], st["wall"])
        b.box([cx, y + 1.25, cz], [1.8, 0.3, 1.8], TERRA_DARK)
        if rng.random() < 0.4:
            RIGS["smoke"].append((cx, y + 1.6, cz))
    return y


def _style(rng: random.Random, tiles: Sequence[int] = (1, 2, 3, 4, 5, 6, 7, 10, 11), p: float = 0.45,
           walls: Sequence[str] = WALLS, shop: float = 0.0, bands: Sequence[str] = (), cats: bool = False
           ) -> Dict[str, Any]:
    st: Dict[str, Any] = {"roof": rng.choice(ROOFS), "win": rng.randint(1, 4), "balcony": rng.random() < 0.55,
                          "quoins": rng.random() < 0.5}
    if rng.random() < p:
        st["tile"] = rng.choice(list(tiles))
        st["wall"] = TILE_WALL[st["tile"]]
    else:
        st["wall"] = rng.choice(list(walls))
        if bands:
            st["band"] = rng.choice(list(bands))
    if cats:
        st["cats"] = True
    if rng.random() < shop:
        st["shop"] = rng.randint(1, 4)
        st["awning"] = rng.choice(AWNINGS)
    return st


def _plots(rng: random.Random, u0: float, u1: float, gaps: Sequence[Tuple[float, float]], lo: float = 10.5,
           hi: float = 15.0) -> List[Tuple[float, float, bool, bool]]:
    """A row of plots between u0 and u1 leaving ``gaps`` open: (start, end,
    open on its left, open on its right)."""
    spans: List[Tuple[float, float]] = []
    u0, u1 = u0 + 0.06, u1 - 0.06                 # (never flush with the end of the terrace)
    gaps = [(a - 0.06, c + 0.06) for a, c in gaps]
    cursor = u0
    for a, c in sorted(gaps):
        if a - cursor > 6.0:
            spans.append((cursor, a))
        cursor = max(cursor, c)
    if u1 - cursor > 6.0:
        spans.append((cursor, u1))
    out = []
    for a, c in spans:
        n = max(1, int(round((c - a) / rng.uniform(lo, hi))))
        cuts = [a + (c - a) * k / n for k in range(n + 1)]
        for k in range(1, n):
            cuts[k] += rng.uniform(-1.2, 1.2)
        for k in range(n):
            out.append((cuts[k], cuts[k + 1], k == 0, k == n - 1))
    return out


def row(b, front: str, at: float, depth: float, u0: float, u1: float, base: float, rng: random.Random, *,
        gaps: Sequence[Tuple[float, float]] = (), heights: Sequence[float] = (11.4, 16.2), back: Optional[float] = None,
        roofs: Sequence[str] = ("gable", "gable", "gable", "terrace"), sink: float = 1.2, kerb: float = 2.8,
        **style: Any) -> None:
    """A row of houses along a street, their fronts on the plane ``at``.
    ``back`` is the height of the ground behind them, if anybody sees that
    side; ``kerb`` is how deep the pavement before them is."""
    ox, oz = FACE_OUT[front]
    behind = {"x-": "x+", "x+": "x-", "z-": "z+", "z+": "z-"}[front]
    plots = _plots(rng, u0, u1, gaps)
    if kerb > 0.0:
        # the pavement along the fronts, white stones a hand higher than the street
        start = None
        for a, c, left, right in plots:
            start = a if left else start
            if right:
                _on(b, front, at, start, c, base - 0.3, base + 0.22, 0.0, kerb, CALCADA, studs=True)
                _on(b, front, at, start, c, base - 0.3, base + 0.16, kerb, kerb + 0.5, LIME_DARK)
    for a, c, left, right in plots:
        if front[0] == "x":
            x0, x1 = sorted((at, at - ox * depth))
            area = (x0, x1, a, c)
            ends = [("z-", left), ("z+", right)]
        else:
            z0, z1 = sorted((at, at - oz * depth))
            area = (a, c, z0, z1)
            ends = [("x-", left), ("x+", right)]
        st = _style(rng, **style)
        sides = [(side, base) for side, open_ in ends if open_]
        if back is not None:
            sides.append((behind, back))
        house(b, area, base, rng.choice(list(heights)), front, st, rng, sides=sides, sink=sink, roof=rng.choice(list(roofs)))
        _keep(area[0] - 1.0, area[1] + 1.0, area[2] - 1.0, area[3] + 1.0)


def retaining(b, side: str, at: float, u0: float, u1: float, y0: float, y1: float, tile: str = "", every: float = 9.0,
              coping: bool = True) -> None:
    """A terrace's retaining wall dressed: buttresses of limestone, a band of
    tiles between them, a coping along the top."""
    n = max(1, int(round((u1 - u0) / every)))
    for k in range(n + 1):
        u = u0 + (u1 - u0) * k / n
        a, c = max(u0, u - 0.7), min(u1, u + 0.7)
        _on(b, side, at, a, c, y0 - 0.4, y1 - 0.02, 0.0, 0.6, LIME_DARK)
    if tile:
        for k in range(n):
            a, c = u0 + (u1 - u0) * k / n + 0.7, u0 + (u1 - u0) * (k + 1) / n - 0.7
            h = min(3.6, y1 - y0 - 1.6)
            if h > 1.0 and c - a > 1.0:
                m = max(1, int(round((c - a) / h)))
                for q in range(m):
                    w = (c - a) / m
                    face(b, side, at, a + (q + 0.5) * w, y1 - 0.9 - h, w, h, tile, "#dfe9f2", out=0.05, t=0.1)
    if coping:
        _on(b, side, at, u0, u1, y1 - 0.02, y1 + 0.5, -0.9, 0.75, LIME)


# =================================================================== rows
def _rows(b: ArenaArea, rng: random.Random) -> None:
    """The streets of houses, hill by hill."""
    quay = dict(shop=0.0, p=0.5)
    # ---- the first hill: the Cat Street, the row over the lower lifts, the block on the top
    for s in (-1.0, 1.0):
        z = lambda a0, a1: zr(s, a0, a1)                                    # noqa: E731
        lo, hi = z(46.0, 134.0)
        gap = z(86.0, 94.0)
        row(b, "x-", -252.0, 15.9, lo, hi, TERRACE_Y, rng, gaps=[gap], heights=(16.2, 16.2, 21.0), back=HILL_Y, cats=s < 0, **quay)
        lo, hi = z(62.0, 134.0)
        row(b, "x-", -212.0, 14.0, lo, hi, HILL_Y, rng, gaps=[z(94.0, 130.0)], heights=(11.4, 16.2), back=HILL_Y, shop=0.5)
        lo, hi = z(88.0, 138.0)
        row(b, "x-", -168.0, 13.0, lo, hi, HILL_Y, rng, heights=(11.4, 11.4, 16.2), back=HILL_Y, shop=0.4)
        lo, hi = z(44.0, 60.0)
        side = "z+" if s < 0 else "z-"
        row(b, side, s * 46.0, 13.0, -206.0, -156.0, HILL_Y, rng, heights=(11.4, 16.2), back=HILL_Y, shop=0.7)
        # up the outer side of the lower lift: a house to every sixteen units, each four higher
        for k in range(4):
            xa = -292.0 + k * 16.0
            base = _profile(xa)
            st = _style(rng, p=0.55, shop=0.35)
            house(b, rect(xa, xa + 15.9, *z(166.4, 180.0)), base, 11.4 if k % 2 else 16.2, side, st, rng, sink=2.0,
                  sides=(("x-", base), ("x+", base + 4.0), ("z-" if s < 0 else "z+", base + 3.0)),
                  roof="gable" if k != 2 else "terrace")
            _keep(xa - 1.0, xa + 17.0, *z(165.0, 182.0))


def _hill_rows(b: ArenaArea, rng: random.Random) -> None:
    """The castle's hill: rows of white houses one above another, a stripe
    of blue or yellow along the foot of each, looking down on the station."""
    white = dict(walls=(WHITE, "#fffaf0", "#fdf3df"), bands=("#2f6fc4", "#f2b632", "#d8502f", "#2f8f6a"), p=0.28)
    gaps1 = [(-8.0, 8.0), (-60.0, -52.0), (52.0, 60.0)]
    row(b, "z+", -46.0, 15.9, -68.0, 68.0, BAIXA_Y, rng, gaps=gaps1, heights=(11.4, 16.2, 16.2), back=23.0, shop=0.55, **white)
    row(b, "z+", -74.0, 15.9, -82.0, 82.0, 23.0, rng, gaps=gaps1, heights=(11.4, 16.2), back=MID_Y, shop=0.2, **white)
    row(b, "z+", -102.0, 15.9, -82.0, 82.0, MID_Y, rng, gaps=[(-8.0, 8.0), (-44.0, -36.0), (36.0, 44.0)],
        heights=(11.4, 11.4, 16.2), back=38.0, **white)
    # the convent's side: one row, and orange gardens above it
    warm = dict(walls=("#f7d25a", "#f4b27a", PINK, "#fbe6a8", "#f9c9a0"), p=0.35)
    row(b, "z-", 46.0, 15.9, -68.0, 68.0, BAIXA_Y, rng, gaps=gaps1, heights=(11.4, 16.2), back=23.0, shop=0.6, **warm)


def _crown_rows(b: ArenaArea, rng: random.Random) -> None:
    """Houses on the way up to the crown, either side of the upper lifts."""
    grand = dict(p=0.7, walls=(WHITE, "#fbe6a8", "#bfe0f2"))
    for s in (-1.0, 1.0):
        z = lambda a0, a1: zr(s, a0, a1)                                    # noqa: E731
        side = "z+" if s < 0 else "z-"
        # below the walls, between the two lifts, looking west over the station
        lo, hi = z(14.0, 50.0)
        row(b, "x-", 128.0, 15.9, lo, hi, FOOT_Y, rng, heights=(16.2, 21.0), back=MID_Y, shop=0.3, **grand)
        row(b, "x-", 164.0, 15.9, lo, hi, MID_Y, rng, heights=(11.4, 16.2), back=CROWN_Y, shop=0.2, **grand)
        # up the outer side of the lift
        for xa, xb in ((122.0, 134.0), (134.0, 147.8)):
            base = _profile(xa)
            house(b, rect(xa, xb, *z(90.4, 104.0)), base, 16.2, side, _style(rng, p=0.7), rng, sink=4.0,
                  sides=(("x-", base), ("x+", base + 6.0)), roof="gable")
            _keep(xa - 1.0, xb + 1.0, *z(89.0, 105.0))
        row(b, "x-", 134.0, 13.9, *z(108.0, 140.0), 24.0, rng, heights=(11.4, 16.2), back=MID_Y, sink=8.0, **grand)
        row(b, "x-", 166.0, 13.9, *z(108.0, 140.0), MID_Y, rng, heights=(11.4, 16.2), back=CROWN_Y, sink=3.0, **grand)


# ============================================================== the aqueduct
AQ_PIERS = tuple(38.0 + 24.0 * k for k in range(9))        # how far out from the middle its piers stand
AQ_TILES = ("sh_az5", "sh_azb", "sh_az1")


def _aqueduct(b: ArenaArea) -> None:
    """The Old Aqueduct, right across the city from the northern edge to the
    southern through the Water House: round arches on tall piers, both lines
    running through under them, a walk along the top beside the channel --
    and a branch over to each of the two high hills."""
    x0, x1 = AQ_X
    soffit = AQ_Y - 1.5
    spring = soffit - 1.0 - 9.5
    for s in (-1.0, 1.0):
        for a in AQ_PIERS:
            sbx(b, s, x0 + 0.6, x1 - 0.6, HILL_Y - 1.2, soffit, a - 2.5, a + 2.5, LIME)
            sbx(b, s, x0 + 0.1, x1 - 0.1, HILL_Y - 1.0, HILL_Y + 2.0, a - 3.0, a + 3.0, LIME_DARK)
            sbx(b, s, x0 + 0.2, x1 - 0.2, spring - 0.9, spring, a - 2.9, a + 2.9, LIME_DARK)
            _keep(x0 - 2.0, x1 + 2.0, *zr(s, a - 4.0, a + 4.0))
            # a picture in tiles on each pier, looking up and down the street
            for side, at in (("x-", x0 + 0.6), ("x+", x1 - 0.6)):
                face(b, side, at, s * a, HILL_Y + 3.0, 4.2, 4.2, AQ_TILES[AQ_PIERS.index(a) % 3], CALCADA, out=0.06)
                face(b, side, at, s * a, HILL_Y + 7.3, 4.2, 1.0, "sh_ris1", CALCADA, out=0.06)
        bays = [(22.0, 35.5)] + [(a + 2.5, a + 21.5) for a in AQ_PIERS]
        bays[-1] = (bays[-1][0], 250.0)
        for k, (lo, hi) in enumerate(bays):
            za, zb = zr(s, lo, hi)
            over_line = lo < 74.0 < hi
            arch(b, "z", x0 + 0.6, x1 - 0.6, za, zb, spring if k else soffit - 8.0, soffit, LIME, cols=8 if over_line else 6,
                 ring=LIME_DARK if over_line else "")
        # the deck, its parapets, the walk and the channel with its water
        sbx(b, s, x0, x1, soffit, AQ_Y, 22.0, 250.0, "#eadfc6")
        sbx(b, s, x0 - 0.35, x1 + 0.35, soffit - 0.02, soffit + 0.6, 22.06, 249.94, LIME_DARK)
        # a ribbon of blue and white tiles along the walk, all the way across the city
        for side, at, spans in (("x-", x0, ((22.0, 245.6),)), ("x+", x1, ((22.0, 198.6), (209.4, 245.6)))):
            for lo, hi in spans:
                n = int(round((hi - lo) / 14.0))
                for k in range(n):
                    w = (hi - lo) / n
                    face(b, side, at, s * (lo + (k + 0.5) * w), AQ_Y + 0.5, w, 1.6, "sh_ris1", CALCADA, out=0.06)
        gap = (199.0, 209.0)                                  # the branch leaves here, on the hill's side
        sbx(b, s, x0, x0 + 0.9, AQ_Y, AQ_Y + 2.6, 22.0, 250.0, LIME)
        for lo, hi in ((22.0, gap[0]), (gap[1], 250.0)):
            sbx(b, s, x1 - 0.9, x1, AQ_Y, AQ_Y + 2.6, lo, hi, LIME)
            sbx(b, s, x1 - 4.4, x1 - 4.0, AQ_Y, AQ_Y + 0.7, lo, hi, LIME_DARK)
            sbx(b, s, x1 - 4.0, x1 - 0.9, AQ_Y + 0.02, AQ_Y + 0.42, lo, hi, POOL, collide=False, material="glass", alpha=0.75)
        for a in (62.0, 110.0, 158.0, 230.0):
            lamp(b, x0 + 1.6, AQ_Y, s * a, 5.0)
        RIGS["channel"].append((x1 - 2.45, AQ_Y + 0.45, s * 24.0, s * 248.0))
        # the branch: two more arches over the wooded slope, onto the hill
        lo, hi = gap
        for ax in (-124.0, -104.0):
            sbx(b, s, ax - 2.2, ax + 2.2, 20.0, soffit, lo + 0.6, hi - 0.6, LIME)
        for ua, ub in ((x1 - 0.6, -126.2), (-121.8, -106.2), (-101.8, -92.0)):
            arch(b, "x", *zr(s, lo + 0.6, hi - 0.6), ua, ub, soffit - 0.9 - (ub - ua) / 2.0, soffit, LIME, cols=6)
        sbx(b, s, x1, -92.0, soffit, AQ_Y - 0.02, lo, hi, "#eadfc6")
        for a in (lo, hi - 0.9):
            sbx(b, s, x1, -92.0, AQ_Y - 0.02, AQ_Y + 2.6, a, a + 0.9, LIME)
        b.mark("perch", -146.0, AQ_Y + 0.3, s * 74.0)
        _keep(-140.0, -92.0, *zr(s, lo - 1.0, hi + 1.0))
        # the gatehouse where it goes out through the city's edge
        sbx(b, s, x0 - 3.0, x1 + 3.0, AQ_Y, AQ_Y + 11.0, 246.0, 250.06, LIME)
        face(b, "z+" if s < 0 else "z-", s * 246.0, (x0 + x1) / 2.0, AQ_Y + 0.2, 6.0, 8.0, "sh_d1", LIME_DARK, out=0.1)


# =========================================================== the Water House
def _waterhouse(b: ArenaArea) -> None:
    """The Mother of Water, at the head of the great stair: the aqueduct
    comes in at the upper floor from both sides and falls the height of the
    hall into a pool; stairs climb the north wall to the aqueduct's walk and
    drop into the cistern under the floor."""
    x0, x1, z0, z1 = WATERHOUSE
    y, up, top = HILL_Y, AQ_Y, AQ_Y + 11.0
    wall_c = WHITE
    door_w = (-6.0, 6.0)
    # the walls, two storeys: the arched ways through west and east, the
    # aqueduct's doors north and south
    for side, xa, xb in (("x-", x0, x0 + 2.0), ("x+", x1 - 2.0, x1)):
        bx(b, xa, xb, y - 1.0, up - 1.0, z0, door_w[0], wall_c)
        bx(b, xa, xb, y - 1.0, up - 1.0, door_w[1], z1, wall_c)
        arch(b, "z", xa, xb, door_w[0], door_w[1], y + 8.0, up - 1.0, wall_c, cols=8, ring=LIME)
    for zz0, zz1 in ((z0, z0 + 2.0), (z1 - 2.0, z1)):
        bx(b, x0 + 2.0, x1 - 2.0, y - 1.0, up - 1.0, zz0, zz1, wall_c)
    # the upper storey, its windows all round; doors onto the walk
    walk = (AQ_X[0] + 1.0, AQ_X[1] - 1.0)
    for side, xa, xb in (("x-", x0 + 1.0, x0 + 2.6), ("x+", x1 - 2.6, x1 - 1.0)):
        wall(b, "z", (xa + xb) / 2.0, xb - xa, z0 + 1.0, z1 - 1.0, up, top, wall_c,
             gaps=[(-4.0, 4.0, up + 8.4)] if side == "x-" else ())
    for zz0, zz1 in ((z0 + 1.0, z0 + 2.6), (z1 - 2.6, z1 - 1.0)):
        wall(b, "x", (zz0 + zz1) / 2.0, zz1 - zz0, x0 + 2.6, x1 - 2.6, up, top, wall_c, gaps=[(walk[0], walk[1], up + 8.4)])
    # the floor between them: a gallery round the well the water falls down
    well = rect(-156.0, -132.0, -14.0, 8.0)
    stairhole = rect(-140.0, -124.0, z0 + 2.0, z0 + 7.0)
    plate(b, carve(rect(x0, x1, z0, z1), [well, stairhole]), up, 1.0, "#e9d3a6", studs=True)
    for (ax, az, cx, cz) in ((well[0], well[2], well[0], well[3]), (well[1], well[2], well[1], well[3]),
                             (well[0], well[3], well[1], well[3])):
        balustrade(b, ax, az, cx, cz, up, every=6.0)
    bx(b, well[0], -146.0, up, up + 2.6, well[2] - 0.4, well[2] + 0.4, LIME)
    bx(b, -138.0, well[1], up, up + 2.6, well[2] - 0.4, well[2] + 0.4, LIME)
    bx(b, stairhole[0], stairhole[1], up, up + 2.6, stairhole[3], stairhole[3] + 0.7, LIME)
    bx(b, stairhole[0] - 0.7, stairhole[0], up, up + 2.6, stairhole[2], stairhole[3] + 0.7, LIME)
    # the channels in: the northern one runs to the lip and falls, the
    # southern one fills the stone tank
    cx0, cx1 = AQ_X[1] - 4.0, AQ_X[1] - 0.9
    for a in (cx0 - 0.4, cx1):
        bx(b, a, a + 0.4, up, up + 0.8, z0 + (2.6 if a > cx0 else 7.8), well[2], LIME_DARK)
    bx(b, cx0, cx1, up + 0.02, up + 0.46, z0 + 1.0, well[2] + 0.5, POOL, collide=False, material="glass", alpha=0.75)
    bx(b, cx0 - 2.0, cx1 + 1.6, up, up + 1.7, z1 - 8.6, z1 - 2.6, LIME)
    bx(b, cx0 - 1.4, cx1 + 1.0, up + 1.7, up + 1.78, z1 - 8.0, z1 - 3.2, "#5ad0ee", collide=False)
    # the pool it falls into, and the hall
    bx(b, -158.0, -130.0, y - 0.2, y + 1.6, -15.0, -14.0, LIME)
    bx(b, -158.0, -130.0, y - 0.2, y + 1.6, -8.0, -7.0, LIME)
    bx(b, -158.0, -157.0, y - 0.2, y + 1.6, -14.0, -8.0, LIME)
    bx(b, -131.0, -130.0, y - 0.2, y + 1.6, -14.0, -8.0, LIME)
    part = bx(b, -157.0, -131.0, y + 0.02, y + 0.1, -14.0, -8.0, "#3f9fd0", collide=False, decal="sh_az5")
    part["dw"] = 1
    bx(b, -157.0, -131.0, y + 0.9, y + 1.2, -14.0, -8.0, POOL, collide=False, material="glass", alpha=0.6)
    RIGS["waterfall"].append(((cx0 + cx1) / 2.0, up + 0.3, well[2] + 1.6, y + 1.2, cx1 - cx0))
    paving(b, x0 + 2.0, x1 - 2.0, -7.0, 9.0, y, "sh_cal3", 9.0)
    # up the north wall to the aqueduct's level
    steps(b, "x", -161.0, -124.0, z0 + 2.0, z0 + 7.0, y, up, LIME, fill=y - 0.4)
    rail_walls(b, "x", -161.0, -140.8, (z0 + 7.4,), y, y + (up - y) * 20.2 / 37.0, LIME, h=2.6, t=0.5, every=4.0, foot=0.8)
    # round the stair down to the cistern: a balustrade, open at its head
    balustrade(b, -164.0, 9.6, -128.0, 9.6, y, every=6.0)
    balustrade(b, -164.4, 9.6, -164.4, 18.0, y, every=4.2)
    face(b, "z-", 20.0, -146.0, y + 9.0, 14.0, 2.6, sign_decal("TO THE CISTERN", NAVY, "#ffffff", 14.0 / 2.6), NAVY, out=0.12)
    # tiles inside: a deep band all round, and lamps
    tiled(b, "z-", z1 - 2.0, x0 + 2.2, x1 - 2.2, y + 1.0, y + 8.0, "sh_az5", 7.0)
    for side, at in (("x+", x0 + 2.0), ("x-", x1 - 2.0)):
        tiled(b, side, at, z0 + 7.8, -7.2, y + 1.0, y + 8.0, "sh_az5", 7.0)
    for u in (-160.0, -146.0, -128.0):
        b.box([u, y + 11.4, z1 - 2.5], [1.0, 1.8, 1.0], "#ffe9a8", material="neon", collide=False)
    # the front: pilasters, tiles, windows over the door, a balcony, the name
    for side, at in (("x-", x0), ("x+", x1)):
        for u in (-21.0, -8.6, 8.6, 21.0):
            _on(b, side, at, u - 1.0, u + 1.0, y - 0.6, up - 1.0, 0.0, 0.7, LIME)
        for a, c in ((-19.8, -9.8), (9.8, 19.8)):
            tiled(b, side, at, a, c, y + 1.4, y + 14.0, "sh_az1", 5.0)
            window(b, side, at, (a + c) / 2.0, y + 6.0, 3.4, 5.4, "sh_w3")
        _on(b, side, at, -22.6, 22.6, up - 1.6, up + 0.01 if side == "x+" else up - 0.02, 0.0, 1.0, LIME)
        face(b, side, at, 0.0, up - 4.6, 15.0, 2.7, sign_decal("MOTHER OF WATER", NAVY, "#ffffff", 15.0 / 2.7), NAVY,
             out=0.3, t=0.5)
    _on(b, "x-", x0, -9.0, 9.0, up - 0.7, up - 0.02, 1.0, 4.4, LIME)
    balustrade(b, x0 - 4.0, -9.0, x0 - 4.0, 9.0, up, every=5.0)
    for u in (-8.6, 8.6):
        balustrade(b, x0 - 3.8, u, x0 + 1.0, u, up, every=4.4)
    for u in (-17.0, -10.0, 10.0, 17.0):
        window(b, "x-", x0 + 1.0, u, up + 2.0, 3.0, 5.2, "sh_w4")
        window(b, "x+", x1 - 1.0, u, up + 2.0, 3.0, 5.2, "sh_w1")
    # the roof and its lantern
    r = _hip(b, x0 + 1.0, x1 - 1.0, z0 + 1.0, z1 - 1.0, top, TERRA, 4, 1.4, "z", rise=1.4)
    b.box([-144.0, r + 2.0, 0.0], [8.0, 5.0, 8.0], WHITE)
    for side, at in (("x-", -148.0), ("x+", -140.0)):
        window(b, side, at, 0.0, r + 0.6, 3.0, 3.4, "sh_w3", sill=False)
    _hip(b, -148.0, -140.0, -4.0, 4.0, r + 4.5, COBALT, 2, 0.6, "x", rise=1.0)
    b.cyl([-144.0, r + 9.4, 0.0], [0.4, 5.0, 0.4], BRASS, material="metal")
    RIGS["vanes"].append((-144.0, r + 12.0, 0.0, "fish"))
    # the lions' spouts that feed the rills
    for s in (-1.0, 1.0):
        sbx(b, s, x0 - 0.6, x0 + 1.4, y - 0.4, y + 6.0, 22.0, 30.0, LIME)
        sbx(b, s, x0 - 1.4, x0 - 0.6, y + 3.0, y + 4.8, 25.0, 27.0, BRASS, material="metal")
        RIGS["spouts"].append((x0 - 1.5, y + 3.6, s * 26.0, y + 0.3))
    b.mark("perch", x0 - 1.6, up + 0.2, 0.0)
    _keep(x0 - 6.0, x1 + 4.0, z0 - 2.0, z1 + 2.0)


# ================================================================ the station
def _station(b: ArenaArea) -> None:
    """The Seven Hills station, over the place where the lines cross: three
    arches at either end for the two tracks and the people, a glass roof on
    iron ribs, a gallery down both sides -- and on its walls, in blue and
    white tiles, the story of every railroad the Rail Rivals ever raced."""
    x0, x1, z0, z1 = STATION
    y, top = BAIXA_Y, BAIXA_Y + 23.0
    t = 3.0
    paving(b, x0 + t, x1 - t, z0 + t, z1 - t, y, "sh_cal3", 11.0)
    for xa, xb, side in ((x0, x0 + t, "x-"), (x1 - t, x1, "x+")):
        for a, c in ((z0, -30.0), (-14.0, -8.5), (8.5, 14.0), (30.0, z1)):
            bx(b, xa, xb, y - 1.0, top, a, c, WHITE)
        for a, c, sp in ((-30.0, -14.0, y + 9.0), (-8.5, 8.5, y + 7.0), (14.0, 30.0, y + 9.0)):
            arch(b, "z", xa, xb, a, c, sp, top, WHITE, cols=8, ring=LIME)
        at = xa if side == "x-" else xb
        for u in (z0 + 1.0, -30.0 + 0.0, -11.2, 11.2, 30.0, z1 - 1.0):
            _on(b, side, at, u - 1.0, u + 1.0, y - 0.8, top, 0.0, 0.8, LIME)
        _on(b, side, at, z0 - 0.6, z1 + 0.6, top - 1.4, top + 0.6, -0.02, 1.4, LIME)
        for a, c in ((-28.8, -12.4), (12.4, 28.8)):
            tiled(b, side, at, a, c, y + 17.6, top - 1.5, "sh_az5", 4.0)
        tiled(b, side, at, -10.0, 10.0, y + 16.2, top - 1.5, "sh_az1", 5.0)
        # the pediment with the clock
        bx(b, xa, xb, top, top + 9.0, -9.0, 9.0, WHITE)
        _on(b, side, at, -9.6, 9.6, top + 8.4, top + 9.4, -3.2, 0.8, LIME)
        _on(b, side, at, -6.0, 6.0, top + 9.4, top + 11.0, -2.4, 0.2, LIME)
        RIGS["clocks"].append((at + FACE_OUT[side][0] * 0.35, top + 4.4, 0.0, side, 3.2))
        letters(b, at + FACE_OUT[side][0] * 1.4, top - 0.35, 0.0, "SEVEN HILLS", 1.6, NAVY, "#ffffff", side, depth=0.2)
        for a in (z0 + 2.0, z1 - 2.0):
            b.box([(xa + xb) / 2.0, top + 3.0, a], [5.0, 6.0, 5.0], WHITE)
            _tiles_on(b.box([(xa + xb) / 2.0, top + 6.9, a], [5.6, 1.8, 5.6], COBALT), "sh_az5")
            b.box([(xa + xb) / 2.0, top + 8.4, a], [3.6, 1.2, 3.6], COBALT)
            b.cyl([(xa + xb) / 2.0, top + 10.4, a], [0.4, 2.8, 0.4], BRASS, material="metal")
    # the long walls: a door in the middle of each, windows over the gallery
    gy = y + 12.0
    murals = 1
    for s, zz0, zz1 in ((-1.0, z0, z0 + t), (1.0, z1 - t, z1)):
        inner = "z+" if s < 0 else "z-"
        outer = "z-" if s < 0 else "z+"
        at_in = zz1 if s < 0 else zz0
        at_out = zz0 if s < 0 else zz1
        wall(b, "x", (zz0 + zz1) / 2.0, t, x0 + t, x1 - t, y - 1.0, top, "#f7dd9c", gaps=[(-5.0, 5.0, y + 9.6)])
        _on(b, outer, at_out, x0 + t, x1 - t, top - 0.9, top + 0.3, -0.02, 0.8, LIME)
        for u in (-54.0, -40.0, -26.0, -12.0, 12.0, 26.0, 40.0, 54.0):
            _on(b, outer, at_out, u - 0.8, u + 0.8, y - 0.8, top - 0.9, 0.0, 0.5, LIME)
        for u in (-47.0, -33.0, -19.0, 19.0, 33.0, 47.0):
            tiled(b, outer, at_out, u - 6.0, u + 6.0, y + 1.0, y + 7.0, "sh_az1", 6.0)
            window(b, outer, at_out, u, y + 13.0, 5.0, 7.0, "sh_w3")
            window(b, inner, at_in, u, gy + 2.0, 4.4, 6.4, "sh_w3", sill=False)
        # the murals, under the gallery
        for u in (-31.0, -20.4, -9.8 - 0.0, 9.8, 20.4, 31.0):
            if abs(u) < 10.0:
                u = 10.4 if u > 0 else -10.4
            face(b, inner, at_in, u, y + 1.6, 10.0, 8.6, "sh_mur%d" % murals, WHITE, out=0.1, t=0.16)
            _on(b, inner, at_in, u - 5.2, u + 5.2, y + 1.0, y + 1.6, 0.0, 0.3, LIME)
            _on(b, inner, at_in, u - 5.2, u + 5.2, y + 10.2, y + 10.6, 0.0, 0.3, LIME)
            murals += 1
        # the gallery and the stairs up to it at both ends
        ga = zr(s, 25.0, 31.0)
        bx(b, -37.0, 37.0, gy - 1.0, gy, ga[0], ga[1], "#e9d3a6", studs=True)
        sbx(b, s, -37.0, 37.0, gy - 1.6, gy - 0.4, 24.6, 25.0, IRON, material="metal")
        for end in (-1.0, 1.0):
            steps(b, "x", end * 56.0, end * 37.0, *zr(s, 25.6, 31.0), y, gy, LIME, fill=y - 0.4)
            rail_walls(b, "x", end * 56.0, end * 37.0, (s * 25.3,), y, gy, IRON, h=2.4, t=0.3, every=3.8, foot=0.5)
        sbx(b, s, -37.0, 37.0, gy + 2.2, gy + 2.5, 24.9, 25.2, IRON, material="metal")
        for k in range(10):
            face(b, inner, s * 25.0, -33.3 + k * 7.4, gy, 7.4, 2.2, "sh_iron", IRON, out=0.0, t=0.05, sticker=True)
        for u in (-37.0, -22.2, -7.4, 7.4, 22.2, 37.0):
            b.box([u, (y + top + 8.4) / 2.0, s * 24.4], [0.8, top + 8.4 - y, 0.8], IRON, material="metal")
            b.box([u, y + 0.7, s * 24.4], [1.6, 1.4, 1.6], IRON_DARK, material="metal")
            b.box([u, gy - 2.2, s * 24.4], [1.4, 0.6, 1.4], BRASS, material="metal")
        b.mark("perch", 14.0, gy + 0.2, s * 28.0)
        # benches with their backs to the wall, lamps under the gallery
        for u in (-20.0, 20.0):
            b.box([u, y + 1.1, s * 29.2], [9.0, 0.4, 1.8], TIMBER)
            b.box([u, y + 0.45, s * 29.2], [8.0, 0.9, 1.2], IRON_DARK)
        for u in (-29.6, -14.8, 14.8, 29.6):
            b.box([u, gy - 1.5, s * 28.0], [1.0, 0.9, 1.0], "#ffe9a8", material="neon", collide=False)
            b.box([u, gy - 1.02, s * 28.0], [1.4, 0.1, 1.4], IRON_DARK, collide=False)
    _station_roof(b, top)
    _station_floor(b, y)
    _keep(x0 - 4.0, x1 + 4.0, z0 - 3.0, z1 + 3.0)


def _station_roof(b: ArenaArea, top: float) -> None:
    """Iron ribs and glass, wall to wall in one span; under the glass, where
    nobody sees them, plain level steps hold up whoever lands on it."""
    x0, x1, z0, z1 = STATION
    half, rise = (z1 - z0) / 2.0 - 1.5, 13.0
    n = 8
    pts = []
    for k in range(n + 1):
        th = math.pi * k / n
        pts.append((-math.cos(th) * half, top + math.sin(th) * rise))
    for k in range(n):
        (za, ya), (zb, yb) = pts[k], pts[k + 1]
        run, dy = zb - za, yb - ya
        ln, pitch = math.hypot(run, dy), math.atan2(dy, run)
        mz, my = (za + zb) / 2.0, (ya + yb) / 2.0
        b.box([0.0, my, mz], [x1 - x0 - 6.4, 0.16, ln - 0.3], "#bfe6f7", r=[-pitch, 0.0, 0.0], collide=False, material="glass",
              alpha=0.3)
        for i in range(11):
            x = x0 + 3.4 + (x1 - x0 - 6.8) * i / 10.0
            b.box([x, my, mz], [0.7, 0.9, ln + 0.25], IRON, r=[-pitch, 0.0, 0.0], collide=False, material="metal")
    for k in range(1, n):
        z, yy = pts[k]
        b.box([0.0, yy, z], [x1 - x0 - 6.0, 0.6, 0.6], IRON, r=[0.0, 0.002, 0.0], collide=False, material="metal")
    for s in (-1.0, 1.0):
        for za, zb, k in ((0.0, 13.0, 0.88), (13.0, 23.0, 0.64), (23.0, 30.9, 0.2)):
            bx(b, x0 + 3.1, x1 - 3.1, top + rise * k - 0.8, top + rise * k - 0.5 + za * 0.001, *zr(s, za, zb), "#bfe6f7", alpha=0.0)
    # the fan of glass over the arches at each end
    for x in (x0 + 1.5, x1 - 1.5):
        for k in range(10):
            za = -half + (2.0 * half) * k / 10.0
            zb = za + 2.0 * half / 10.0
            if abs(za + zb) / 2.0 < 9.0:
                continue
            near = min(abs(za), abs(zb))
            h = rise * math.sqrt(max(0.0, 1.0 - (max(abs(za), abs(zb)) / half) ** 2))
            if h > 1.0:
                bx(b, x - 0.15, x + 0.15, top, top + h, za + 0.1, zb - 0.1, "#9fd6f0", material="glass", alpha=0.45)
            if near < half - 2.0:
                edge = za if za < 0 else zb
                bx(b, x - 0.4, x + 0.4, top, top + rise * math.sqrt(max(0.0, 1.0 - (near / half) ** 2)) - 0.2,
                   edge - 0.2, edge + 0.2, IRON, material="metal")


def _station_floor(b: ArenaArea, y: float) -> None:
    """What stands about under the clock: the ticket kiosk and the flower
    kiosk at either end of the wedge between the lines, luggage in heaps, a
    piano somebody always plays, the timetable."""
    for s, name, tile, c in ((-1.0, "TICKETS", 1, "#2f6fc4"), (1.0, "FLOWERS", 6, "#d8502f")):
        x = s * 47.0
        b.box([x, y + 3.6, 0.0], [7.0, 7.2, 7.0], TILE_WALL[tile])
        b.box([x, y + 1.0, 0.0], [7.5, 2.0, 7.5], LIME)
        for side in ("x-", "x+", "z-", "z+"):
            at = (x - 3.5 if side == "x-" else x + 3.5) if side[0] == "x" else (-3.5 if side == "z-" else 3.5)
            face(b, side, at, 0.0 if side[0] == "x" else x, y + 2.0, 6.6, 2.0, "sh_az%d" % tile, WHITE)
            face(b, side, at, 0.0 if side[0] == "x" else x, y + 4.0, 5.0, 3.0, "sh_w3" if s < 0 else "sh_w4", LIME)
            face(b, side, at, 0.0 if side[0] == "x" else x, y + 7.6, 6.4, 1.3, sign_decal(name, c, "#ffffff", 5.0), c,
                 out=0.75, t=0.2)
        b.box([x, y + 7.5, 0.0], [9.0, 0.6, 9.0], c)
        _tiles_on(b.box([x, y + 8.4, 0.0], [6.6, 1.2, 6.6], c), "sh_roof")
        b.box([x, y + 9.4, 0.0], [3.6, 0.9, 3.6], c)
        b.box([x, y + 10.3, 0.0], [0.7, 1.0, 0.7], BRASS, material="metal")
    # luggage
    colours = ("#8a4a2a", "#2f5f8f", "#a8322a", "#3f7f5a", "#c89a4a")
    for k, (x, z) in enumerate(((-8.0, -15.5), (10.0, 15.8), (-13.0, 16.6), (14.5, -16.4))):
        b.box([x, y + 0.9, z], [6.0, 0.4, 3.0], TIMBER_DARK)
        for dx in (-2.2, 2.2):
            b.box([x + dx, y + 0.35, z], [0.5, 0.7, 2.6], IRON_DARK)
        for q in range(4):
            w = 1.5 + (q % 2) * 0.5
            b.box([x - 1.9 + q * 1.25, y + 1.1 + w / 2.0, z + (q % 2) * 0.2], [1.1, w, 2.0], colours[(k + q) % 5])
        b.box([x - 0.6, y + 3.4, z], [2.4, 0.9, 1.5], colours[(k + 4) % 5])
    # the piano, on its own bit of carpet
    b.box([0.0, y + 2.0, -19.0], [5.0, 4.0, 1.8], "#1b1a20")
    b.box([0.0, y + 2.5, -17.7], [5.0, 0.5, 1.0], "#1b1a20")
    b.box([0.0, y + 2.8, -17.7], [4.6, 0.12, 0.8], "#fdf9f0", collide=False)
    b.box([0.0, y + 1.0, -15.4], [2.0, 0.4, 1.2], "#a8322a")
    b.box([0.0, y + 0.45, -15.4], [1.2, 0.8, 0.8], "#1b1a20")
    RIGS["piano"] = (0.0, y, -17.7)
    RIGS["board"] = (STATION[0] + 3.2, y + 18.6, 0.0)


# =============================================================== the iron lift
def _tower(b: ArenaArea) -> None:
    """The iron lift: a tower of green ironwork behind the station, a stair
    winding up inside it round the cage of the lift, and at the top a deck
    with a bridge to the castle, a bridge to the convent and a bridge to
    the crown."""
    cx, cz = TOWER
    g = 16.0
    up = CROWN_Y
    r = 11.0
    # the stone it stands on, the legs, the belts of ironwork
    paving(b, cx - 14.0, cx + 14.0, -14.0, 14.0, g, "sh_cal2", 14.0)
    for dx in (-1.0, 1.0):
        for dz in (-1.0, 1.0):
            lx, lz = cx + dx * (r - 0.3), cz + dz * (r - 0.3)
            b.box([lx, g + 1.4, lz], [3.4, 2.8, 3.4], LIME)
            b.box([lx, (g + 2.8 + up - 1.0) / 2.0, lz], [1.5, up - 1.0 - g - 2.8, 1.5], IRON, material="metal")
            b.box([lx, up + 7.0, lz], [1.0, 14.0, 1.0], IRON, material="metal")
    y = g + 8.0
    while y < up - 2.0:
        for side, at in (("x-", cx - r), ("x+", cx + r), ("z-", cz - r), ("z+", cz + r)):
            _on(b, side, at, (cz if side[0] == "x" else cx) - r + 1.0, (cz if side[0] == "x" else cx) + r - 1.0, y, y + 0.7,
                -0.6, -0.1, IRON, material="metal")
        y += 7.0
    for side, at, mid in (("x-", cx - r, cz), ("x+", cx + r, cz), ("z-", cz - r, cx), ("z+", cz + r, cx)):
        for k in range(4):
            yy = g + 8.0 + k * 7.0 - 7.0
            if k == 0:
                continue
            for q in range(2):
                face(b, side, at, mid + (q - 0.5) * (r - 1.0) * 1.0, yy + 0.7 - 7.0 + 7.0, r - 1.0, 6.3, "sh_truss", IRON,
                     out=-0.35, t=0.05, sticker=True)
    # the stair: landings at the corners, a flight up each side in turn
    corners_ = [(-1.0, -1.0), (1.0, -1.0), (1.0, 1.0), (-1.0, 1.0)]
    lo, hi = r - 6.0, r - 0.0
    yy = g
    k = 0
    while yy < up - 0.01:
        a, c = corners_[k % 4], corners_[(k + 1) % 4]
        rise = min(5.0, up - yy)
        if a[0] != c[0]:                                          # along x
            za, zb = zr(a[1], lo, hi - 0.6)
            xa, xb = cx + a[0] * lo, cx + c[0] * lo
            _treads(b, "x", xa, xb, za, zb, yy, yy + rise)
        else:
            xa, xb = sorted((cx + a[0] * lo, cx + a[0] * (hi - 0.6)))
            za, zb = cz + a[1] * lo, cz + c[1] * lo
            _treads(b, "z", za, zb, xa, xb, yy, yy + rise)
        yy += rise
        k += 1
        px0, px1 = sorted((cx + c[0] * lo, cx + c[0] * (hi - 0.6)))
        pz0, pz1 = sorted((cz + c[1] * lo, cz + c[1] * (hi - 0.6)))
        if yy < up - 0.01:
            bx(b, px0, px1, yy - 0.6, yy, pz0, pz1, "#c9b48a", studs=True)
            bx(b, *((px1 - 0.3, px1) if c[0] > 0 else (px0, px0 + 0.3)), yy, yy + 2.8, pz0, pz1, IRON, material="metal")
            if c[1] > 0:
                bx(b, px0, px1 - (0.3 if c[0] > 0 else 0.0), yy, yy + 2.8, pz1 - 0.3, pz1, IRON, material="metal")
            else:
                bx(b, px0, px1 - (0.3 if c[0] > 0 else 0.0), yy, yy + 2.8, pz0, pz0 + 0.3, IRON, material="metal")
    # the deck, open over the last flight and down the lift's shaft
    holes = [rect(cx - 6.0, cx + r - 0.6, -r + 0.6, -lo), rect(cx + lo, cx + r - 0.6, -lo, lo), rect(cx - 4.0, cx + 4.0, -4.0, 4.0)]
    deck = rect(cx - 16.0, cx + 16.0, -16.0, 16.0)
    plate(b, carve(deck, holes), up, 1.0, "#d9b98a", studs=True)
    for za, zb in ((-16.0, -15.4), (15.4, 16.0)):
        bx(b, cx - 16.0, cx + 16.0, up - 2.0, up - 1.0, za, zb, IRON, material="metal")
    for xa, xb in ((cx - 16.0, cx - 15.4), (cx + 15.4, cx + 16.0)):
        bx(b, xa, xb, up - 2.0, up - 1.0, -15.4, 15.4, IRON, material="metal")
    # railings: round the edge but for the three bridges, round the holes
    for a, c in ((-16.0, -4.0), (4.0, 16.0)):
        for zz in (-15.8, 15.8):
            _rail(b, "x", cx + a, cx + c, zz, up)
        _rail(b, "z", a, c, cx + 15.8, up)
    _rail(b, "z", -16.0, 16.0, cx - 15.8, up)
    _rail(b, "x", cx - 6.0, cx + 4.7, -lo + 0.2, up)
    _rail(b, "z", -lo, lo, cx + lo - 0.2, up)
    _rail(b, "z", -r + 0.6, -lo, cx - 6.2, up)
    for za in (-4.2, 4.2):
        _rail(b, "x", cx - 4.2, cx + 4.2, za, up)
    _rail(b, "z", -4.2, 4.2, cx - 4.2, up)
    # the pavilion over it, the crown of iron on that
    b.box([cx, up + 14.3, cz], [27.0, 0.8, 27.0], IRON, material="metal")
    _hip(b, cx - 13.0, cx + 13.0, -13.0, 13.0, up + 14.7, "#2f7f6d", 4, 0.4, "x", rise=1.5)
    for k in range(12):
        a = k * TAU / 12.0
        b.box([cx + math.cos(a) * 3.6, up + 24.4, math.sin(a) * 3.6], [0.5, 7.0, 0.5], BRASS,
              r=[math.sin(a) * 0.28, 0.0, -math.cos(a) * 0.28], collide=False, material="metal")
    b.cyl([cx, up + 26.0, cz], [0.7, 12.0, 0.7], BRASS, material="metal")
    b.sphere([cx, up + 28.0, cz], [2.6, 2.6, 2.6], BRASS, collide=False, material="metal")
    RIGS["vanes"].append((cx, up + 32.0, cz, "ship"))
    RIGS["cage"] = (cx, g, cz, up)
    for dx in (-3.6, 3.6):
        for dz in (-3.6, 3.6):
            b.box([cx + dx, (g + up + 10.0) / 2.0, dz], [0.4, up + 10.0 - g, 0.4], IRON_DARK, material="metal")
    # the sign over the way in, a perch at the rail
    face(b, "x-", cx - r + 0.4, -8.0, g + 9.2, 8.0, 1.8, sign_decal("IRON LIFT", IRON, "#ffe6b0", 8.0 / 1.8), IRON, out=0.9, t=0.3)
    b.mark("perch", cx - 13.6, up + 0.2, 0.0)
    _keep(cx - 15.0, cx + 15.0, -15.0, 15.0)


def _treads(b, axis: str, near: float, far: float, lo: float, hi: float, y0: float, y1: float) -> None:
    """An open iron flight: treads you can see between, a railing down both
    sides of it."""
    n = max(1, int(math.ceil((y1 - y0) / 1.0 - 1e-6)))
    for k in range(n):
        a, c = near + (far - near) * k / n, near + (far - near) * (k + 1) / n
        y = y0 + (y1 - y0) * (k + 1) / n
        for lo2, hi2, ya, yb, col, st in ((lo, hi, y - 0.6, y, "#c9b48a", True), (lo, lo + 0.25, y, y + 2.7, IRON, False),
                                          (hi - 0.25, hi, y, y + 2.7, IRON, False)):
            if axis == "x":
                bx(b, a, c, ya, yb, lo2, hi2, col, studs=st, material="" if st else "metal")
            else:
                bx(b, lo2, hi2, ya, yb, a, c, col, studs=st, material="" if st else "metal")


def _rail(b, axis: str, u0: float, u1: float, at: float, y: float, every: float = 6.0) -> None:
    """An iron railing: posts and a hand rail, solid, wrought iron between."""
    n = max(1, int(round((u1 - u0) / every)))
    for k in range(n + 1):
        u = u0 + (u1 - u0) * k / n
        a, c = max(u0, u - 0.2), min(u1, u + 0.2)
        if axis == "x":
            bx(b, a, c, y, y + 2.9, at - 0.2, at + 0.2, IRON, material="metal")
        else:
            bx(b, at - 0.2, at + 0.2, y, y + 2.9, a, c, IRON, material="metal")
    if axis == "x":
        bx(b, u0, u1, y + 2.4, y + 2.7, at - 0.14, at + 0.14, IRON, material="metal")
        bx(b, u0, u1, y, y + 0.3, at - 0.12, at + 0.12, IRON, material="metal")
    else:
        bx(b, at - 0.14, at + 0.14, y + 2.4, y + 2.7, u0, u1, IRON, material="metal")
        bx(b, at - 0.12, at + 0.12, y, y + 0.3, u0, u1, IRON, material="metal")
    for k in range(n):
        w = (u1 - u0) / n
        face(b, "z+" if axis == "x" else "x+", at, u0 + (k + 0.5) * w, y + 0.3, w, 2.1, "sh_iron", IRON, out=0.0, t=0.05,
             sticker=True)


def _skybridge(b, axis: str, u0: float, u1: float, at: float, y: float, piers: Sequence[Tuple[float, float]] = ()) -> None:
    """A long iron footbridge in the sky: a boarded deck between two
    trusses, ironwork arching under it, lamps along it."""
    w = 3.6

    def bar(a, c, y_0, y_1, p, q, col, **kw):
        if axis == "x":
            return bx(b, a, c, y_0, y_1, at + p, at + q, col, **kw)
        return bx(b, at + p, at + q, y_0, y_1, a, c, col, **kw)

    bar(u0, u1, y - 0.8, y, -w, w, "#d9b98a", studs=True)
    n = max(2, int(round((u1 - u0) / 9.0)))
    for p in (-w, w - 0.4):
        bar(u0, u1, y + 2.5, y + 2.9, p, p + 0.4, IRON, material="metal")
        bar(u0, u1, y - 1.6, y - 0.8, p, p + 0.4, IRON, material="metal")
        for k in range(n + 1):
            u = u0 + (u1 - u0) * k / n
            bar(max(u0, u - 0.25), min(u1, u + 0.25), y - 0.02, y + 2.5, p + 0.02, p + 0.38, IRON, material="metal")
    side = "z+" if axis == "x" else "x+"
    for k in range(n):
        m = (u1 - u0) / n
        u = u0 + (k + 0.5) * m
        for p in (-w + 0.2, w - 0.2):
            face(b, side, at + p, u, y, m, 2.5, "sh_truss", IRON, out=0.0, t=0.05, sticker=True)
        # the arch of the span underneath, deeper toward its ends
        f = abs((k + 0.5) / n - 0.5) * 2.0
        deep = 2.0 + 5.0 * f * f
        for p in (-w + 0.2, w - 0.2):
            face(b, side, at + p, u, y - 1.6 - deep, m, deep, "sh_truss", IRON, out=0.0, t=0.05, sticker=True)
        if k % 3 == 1:
            lx, lz = (u, at - w - 0.4) if axis == "x" else (at - w - 0.4, u)
            b.box([lx, y + 4.4, lz], [0.3, 4.4, 0.3], IRON, material="metal")
            b.box([lx, y + 7.1, lz], [1.0, 1.2, 1.0], "#ffe9a8", material="neon", collide=False)
    for u, foot in piers:
        for p in (-w + 0.5, w - 1.3):
            bar(u - 0.6, u + 0.6, foot - 0.6, y - 1.6, p, p + 0.8, IRON, material="metal")
        for q in range(int((y - 4.0 - foot) // 6.0)):
            bar(u - 0.3, u + 0.3, foot + 4.0 + q * 6.0, foot + 4.6 + q * 6.0, -w + 1.3, w - 1.3, IRON, material="metal")
        bar(u - 1.6, u + 1.6, foot - 0.8, foot + 1.0, -w, w, LIME)


def _bridges(b: ArenaArea) -> None:
    cx, _cz = TOWER
    land = LAND["land"]
    for s in (-1.0, 1.0):
        lo, hi = zr(s, 16.0, 142.0)
        foot = land.height(cx, s * 104.0)
        _skybridge(b, "z", lo, hi, cx, CROWN_Y, piers=[(s * 104.0, foot)])
        _keep(cx - 5.0, cx + 5.0, *zr(s, 98.0, 110.0))
    _skybridge(b, "x", cx + 16.0, 184.0, 0.0, CROWN_Y, piers=[(139.0, MID_Y)])
    b.mark("perch", cx, CROWN_Y + 0.2, 60.0)
    b.mark("perch", cx, CROWN_Y + 0.2, -60.0)


# ================================================================ the yards
def _canopy(b, axis: str, u0: float, u1: float, at: float, floor: float, h: float, deep: float, c: str = IRON,
            glass: bool = True) -> None:
    """A station canopy: one row of iron posts along the middle, arms out
    both sides, a glass roof with a painted valance round it."""
    n = max(1, int(round((u1 - u0 - 4.0) / 13.0)))
    top = floor + h

    def put(a, c_, ya, yb, p, q, col, **kw):
        if axis == "x":
            return bx(b, a, c_, ya, yb, at + p, at + q, col, **kw)
        return bx(b, at + p, at + q, ya, yb, a, c_, col, **kw)

    for k in range(n + 1):
        u = u0 + 2.0 + (u1 - u0 - 4.0) * k / n
        put(u - 0.4, u + 0.4, floor, top, -0.4, 0.4, c, material="metal")
        put(u - 0.7, u + 0.7, floor, floor + 1.0, -0.7, 0.7, c, material="metal")
        put(u - 0.2, u + 0.2, top - 0.7, top, -deep + 0.4, deep - 0.4, c, material="metal")
    put(u0 + 0.06, u1 - 0.06, top, top + 0.4, -deep + 0.06, deep - 0.06, "#bfe6f7" if glass else TERRA, **({"alpha": 0.55, "material": "glass"} if glass else {}))
    for p in (-deep, deep - 0.3):
        put(u0, u1, top - 0.9, top - 0.02, p, p + 0.3, "#fdf9f0")
        put(u0, u1, top - 0.02, top + 0.7, p, p + 0.3, c, material="metal")
    put(u0 + 1.0, u1 - 1.0, top + 0.4, top + 0.8, -0.5, 0.5, c, material="metal")


def _yard(b: ArenaArea, lane: str) -> None:
    """Where a company starts, down on the quay: a limestone platform by the
    buffers, an iron canopy, the yard's name in tiles, twelve places to
    stand."""
    s = SIDE[lane]
    name = {"a": "SARDINE YARD", "b": "LEMON YARD"}[lane]
    c = {"a": COBALT, "b": "#d99a12"}[lane]
    base, top = QUAY_Y, QUAY_Y + 1.2
    x0, x1 = -377.0, -322.0
    sbx(b, s, x0, x1, base - 0.4, top, 159.0, 173.0, LIME, studs=True)
    sbx(b, s, x0, x1, top - 0.02, top + 0.06, 159.3, 160.1, LEMON, collide=False)
    steps(b, "x", x1 + 3.0, x1, *zr(s, 161.0, 171.0), base, top, LIME, rise=0.6)
    _canopy(b, "x", x0 + 4.0, x1 - 6.0, s * 166.0, top, 9.4, 5.2)
    # the back wall of the platform, tiled, the name along it
    sbx(b, s, x0, x1 - 6.0, base - 0.4, top + 8.0, 173.0, 174.2, WHITE)
    sbx(b, s, x0 - 0.3, x1 - 5.7, top + 8.0, top + 8.7, 172.7, 174.5, LIME)
    inner = "z+" if s < 0 else "z-"
    tiled(b, inner, s * 173.0, x0 + 0.4, x1 - 6.4, top + 0.4, top + 4.4, "sh_az%d" % (1 if lane == "a" else 6), 4.0)
    face(b, inner, s * 173.0, (x0 + x1 - 6.0) / 2.0, top + 4.8, 26.0, 2.8, sign_decal(name, c, "#ffffff", 26.0 / 2.8), c, out=0.15, t=0.2)
    for k in range(3):
        u = x0 + 9.0 + k * 15.0
        b.box([u, top + 1.1, s * 171.4], [6.0, 0.4, 1.8], TIMBER)
        b.box([u, top + 0.45, s * 171.4], [5.2, 0.9, 1.2], IRON_DARK)
    for k in range(6):
        for w in (-1.6, 1.6):
            b.team_spawn(lane, x0 + 5.0 + k * 9.0, top + 0.31, s * (162.2 + w * 0.5), math.pi / 2.0, 0)
    rails.buffer_stop(b, -374.4, s * 150.0, math.pi / 2.0, c, base=base)
    b.mark("start", -362.0, base + 0.5, s * 150.0, lane=lane)
    for x in (-316.0, -300.0):
        lamp(b, x, QUAY_Y, s * 170.0)
    _keep(x0 - 6.0, x1 + 5.0, *zr(s, 142.0, 176.0))
    RIGS["folk"].append((x1 - 12.0, top, s * 168.0, math.pi / 2.0, "porter", {}))


STOPS = (("a", 0, "HILLTOP"), ("b", 0, "HILLTOP"), ("a", 1, "IRON LIFT"), ("b", 1, "IRON LIFT"),
         ("a", 2, "CROWN GARDEN"), ("b", 2, "CROWN GARDEN"))


def _stop_area(lane: str, k: int) -> Tuple[Rect, float, str, float]:
    """A stop's platform, the height of the street there, the way it runs and
    the yaw that looks onto the line."""
    s = SIDE[lane] if k == 0 else -SIDE[lane]
    if k == 0:
        return rect(-203.0, -191.0, *zr(s, 95.0, 127.0)), HILL_Y, "z", math.pi / 2.0
    if k == 1:
        return rect(92.0, 122.0, *zr(s, 27.0, 38.0)), FOOT_Y, "x", 0.0 if s > 0 else math.pi
    return rect(232.6, 244.0, *zr(s, 96.0, 128.0)), CROWN_Y, "z", -math.pi / 2.0


def _stops(b: ArenaArea) -> None:
    """The stops up the line, where a company comes back once its cart has
    passed them: a platform, a little iron-and-glass shelter, a bench, the
    name in tiles, eight places to stand."""
    cum = cumulative(LANE_A)
    for lane, k, name in STOPS:
        area, base, axis, yaw = _stop_area(lane, k)
        x0, x1, z0, z1 = area
        top = base + 1.2
        slab(b, area, top, 1.6, LIME, studs=True)
        cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
        if axis == "z":
            for near, far in ((z0 - 3.0, z0), (z1 + 3.0, z1)):
                steps(b, "z", near, far, x0 + 2.0, x1 - 2.0, base, top, LIME, rise=0.6)
            _canopy(b, "z", cz - 10.0, cz + 10.0, cx, top, 8.6, 4.0)
        else:
            for near, far in ((x0 - 3.0, x0), (x1 + 3.0, x1)):
                steps(b, "x", near, far, z0 + 2.0, z1 - 2.0, base, top, LIME, rise=0.6)
            _canopy(b, "x", cx - 10.0, cx + 10.0, cz, top, 8.6, 4.0)
        c = {"a": COBALT, "b": "#d99a12"}[lane]
        # the name on a tiled board over the canopy, read from both sides
        if axis == "z":
            b.box([cx, top + 10.4, cz], [0.5, 2.0, 14.0], c)
            for side in ("x-", "x+"):
                face(b, side, cx + FACE_OUT[side][0] * 0.25, cz, top + 9.4, 14.0, 2.0, sign_decal(name, c, "#ffffff", 7.0), c)
        else:
            b.box([cx, top + 10.4, cz], [14.0, 2.0, 0.5], c)
            for side in ("z-", "z+"):
                face(b, side, cz + FACE_OUT[side][1] * 0.25, cx, top + 9.4, 14.0, 2.0, sign_decal(name, c, "#ffffff", 7.0), c)
        for u in (-13.0, -3.0, 3.0, 13.0):
            for w in (-2.6, 2.6):
                if axis == "z":
                    b.team_spawn(lane, cx + w, top + 0.31, cz + u, yaw, k + 1)
                else:
                    b.team_spawn(lane, cx + u, top + 0.31, cz + w, yaw, k + 1)
        path = LANE_OF[lane]
        best = min(range(len(path)), key=lambda i: math.hypot(path[i][0] - cx, path[i][1] - cz))
        b.mark("depot", cx, top + 0.3, cz, lane=lane, fraction=round(cum[best] / TOTAL, 4), name=name.title() + " stop")
        _keep(x0 - 4.0, x1 + 4.0, z0 - 4.0, z1 + 4.0)


def _termini(b: ArenaArea) -> None:
    """The two stations at the top of the city, at either end of the Crown:
    a platform with its canopy, the buffers, and behind them a tiled house
    you can walk through."""
    for lane, name, tile, wall_c, c in (("a", "CROWN SOUTH", 6, "#fbe9b0", "#d99a12"), ("b", "CROWN NORTH", 1, "#e3edf7", COBALT)):
        s = -SIDE[lane]
        base, top = END_Y, END_Y + 1.2
        x0, x1 = 316.0, 382.0
        sbx(b, s, x0, x1, base - 0.4, top, 159.0, 173.0, LIME, studs=True)
        sbx(b, s, x0, x1, top - 0.02, top + 0.06, 159.3, 160.1, LEMON, collide=False)
        steps(b, "x", x0 - 3.0, x0, *zr(s, 161.0, 171.0), base, top, LIME, rise=0.6)
        _canopy(b, "x", x0 + 4.0, x1 - 4.0, s * 166.0, top, 9.4, 5.2)
        rails.buffer_stop(b, 374.4, s * 150.0, math.pi / 2.0, c, base=base)
        b.mark("finish", 362.0, base + 0.5, s * 150.0, lane=lane)
        # the house: a hall with a door each end and one onto the platform
        area = rect(324.0, 378.0, *zr(s, 173.0, 193.0))
        ha, hb = area[2], area[3]
        front = "z-" if s > 0 else "z+"
        at = s * 173.0
        h = 14.0
        room_walls(b, area, 1.4, base - 1.0, top + h, wall_c,
                   doors={front: [(332.0, 339.0, top + 8.0), (347.0, 355.0, top + 9.0), (363.0, 370.0, top + 8.0)],
                          "x-": [(ha + 6.0, hb - 6.0, top + 8.4)], "x+": [(ha + 6.0, hb - 6.0, top + 8.4)]})
        slab(b, rect(area[0] + 1.4, area[1] - 1.4, ha + 1.4, hb - 1.4), top, 1.4, "#e9d3a6", studs=True)
        for a, d in ((332.0, 339.0), (347.0, 355.0), (363.0, 370.0)):
            sbx(b, s, a, d, base - 0.6, top, 173.0, 174.4, "#e9d3a6")
        for xa, xb, near in ((area[0], area[0] + 1.4, area[0] - 2.4), (area[1] - 1.4, area[1], area[1] + 2.4)):
            bx(b, xa, xb, base - 0.6, top, ha + 6.0, hb - 6.0, "#e9d3a6")
            steps(b, "x", near, area[0] if near < area[0] else area[1], ha + 6.0, hb - 6.0, base, top, LIME, rise=0.6)
        for a, d in ((325.0, 331.5), (339.6, 346.4), (355.6, 362.4), (370.6, 377.0)):
            tiled(b, front, at, a, d, top + 0.2, top + 9.0, "sh_az%d" % tile, 4.4, wall_c)
        sbx(b, s, area[0] - 0.5, area[1] + 0.5, top + h - 1.0, top + h, 172.5, 193.5, LIME)
        _on(b, front, at, area[0], area[1], top + 9.4, top + 9.9, 0.0, 0.4, LIME)
        face(b, front, at, 351.0, top + 10.2, 24.0, 2.6, sign_decal(name, c, "#ffffff", 24.0 / 2.6), c, out=0.15, t=0.2)
        for u in (331.0, 371.0):
            window(b, front, at, u, top + 10.2, 2.6, 2.8, "sh_w3")
        r = _hip(b, area[0], area[1], ha, hb, top + h, TERRA, 3, 1.2, "x", rise=1.3)
        # the clock turret
        b.box([351.0, r + 2.0, (ha + hb) / 2.0], [6.0, 6.0, 6.0], WHITE)
        _hip(b, 348.0, 354.0, (ha + hb) / 2.0 - 3.0, (ha + hb) / 2.0 + 3.0, r + 5.0, c, 2, 0.6, "x", rise=1.4)
        RIGS["clocks"].append((351.0, r + 2.4, (ha + hb) / 2.0 + (-3.0 if s > 0 else 3.0) * 1.02, front, 1.9))
        # inside: a counter, benches, a model of the line in a case
        zc = (ha + hb) / 2.0
        b.box([351.0, top + 1.7, s * 190.0], [16.0, 3.4, 1.8], TIMBER_DARK)
        b.box([351.0, top + 3.5, s * 190.0], [16.6, 0.3, 2.4], TIMBER)
        for u in (334.0, 368.0):
            b.box([u, top + 1.1, s * 189.6], [8.0, 0.4, 1.8], TIMBER)
            b.box([u, top + 0.45, s * 189.6], [7.2, 0.9, 1.2], IRON_DARK)
        for u in (336.0, 351.0, 366.0):
            b.box([u, top + h - 2.6, zc], [0.2, 3.6, 0.2], IRON_DARK, collide=False)
            b.box([u, top + h - 4.9, zc], [2.0, 1.1, 2.0], "#ffe9a8", material="neon", collide=False)
        slab(b, rect(area[0] + 1.4, area[1] - 1.4, ha + 1.4, hb - 1.4), top + h - 0.02, 0.8, TIMBER)
        _keep(x0 - 6.0, 388.0, *zr(s, 142.0, 197.0))
        RIGS["folk"].append((344.0, top, s * 183.0, 0.0, "tourist", {}))


# ================================================================== the quay
SHOPS = {(-1.0, 0): ("PASTELARIA", "#8a3a22"), (-1.0, 1): ("SARDINE TIN MUSEUM", COBALT), (-1.0, 2): ("LOST PROPERTY", "#5a5f6e"),
         (1.0, 0): ("TILE WORKSHOP", "#1f7f6a"), (1.0, 1): ("TASCA DA SAUDADE", "#8a1f2e"), (1.0, 2): ("THE NET LOFT", "#2f6f8f")}
ROOMS = ((47.0, 76.0), (77.0, 107.0), (108.0, 137.0))


def _arcades(b: ArenaArea) -> None:
    """The yellow arcades either side of the great stair: ten arches each
    along the quay, a covered walk behind them, three rooms you can go
    into, and on the roof the terrace of the street above."""
    yellow = "#f9cf5a"
    x0, xw, x1 = -296.0, -287.0, -272.0
    y, soffit, top = QUAY_Y, 14.0, TERRACE_Y
    for s in (-1.0, 1.0):
        n = 10
        pitch = 92.0 / n
        for k in range(n + 1):
            a = 46.0 + k * pitch
            lo, hi = max(46.0, a - 1.2), min(138.0, a + 1.2)
            sbx(b, s, x0, x0 + 2.4, y - 0.6, soffit, lo, hi, yellow)
            sbx(b, s, x0 - 0.2, x0 + 2.6, y - 0.4, y + 1.2, lo - 0.15, hi + 0.15, LIME)
            sbx(b, s, x0 - 0.15, x0 + 2.55, y + 4.9, y + 5.4, lo - 0.1, hi + 0.1, LIME)
        for k in range(n):
            lo, hi = 46.0 + k * pitch + 1.2, 46.0 + (k + 1) * pitch - 1.2
            arch(b, "z", x0, x0 + 2.4, *zr(s, lo, hi), y + 5.4, soffit, yellow, cols=6)
            if k % 2 == 0:
                b.box([x0 + 5.6, soffit - 0.9, s * (lo + hi) / 2.0], [1.0, 1.2, 1.0], "#ffe9a8", material="neon", collide=False)
                b.box([x0 + 5.6, soffit - 0.2, s * (lo + hi) / 2.0], [0.2, 0.4, 0.2], IRON_DARK, collide=False)
        lo, hi = zr(s, 46.0, 138.0)
        slab(b, rect(x0, x1, lo, hi), top, 1.0, QUAY, studs=True)
        _on(b, "x-", x0, lo, hi, soffit - 0.4, soffit + 0.5, 0.0, 0.7, LIME)
        balustrade(b, x0 + 0.4, lo, x0 + 0.4, hi, top, every=9.2)
        for k in range(n + 1):
            if k % 2 == 1:
                pot(b, x0 + 0.4, top + 2.95, s * (46.0 + k * pitch), ("#e8344a", "#ff7aa0", LEMON)[k % 3], 0.8)
        # end walls, the wall of the rooms with a door and a window to each, partitions
        sbx(b, s, x0 + 2.4, x1, y - 0.6, soffit, 46.0, 47.0, yellow)
        sbx(b, s, x0 + 2.4, x1, y - 0.6, soffit, 137.0, 138.0, yellow)
        doors = [(a + 10.5, a + 18.5) for a, _c in ROOMS]
        gaps = [(*zr(s, p, q), y + 8.6) for p, q in doors]
        wall(b, "z", xw + 0.5, 1.0, *zr(s, 47.0, 137.0), y - 0.6, soffit, "#fff3d0", gaps=gaps)
        for a in (76.0, 107.0):
            sbx(b, s, xw + 1.0, x1 - 1.0, y - 0.6, soffit, a, a + 1.0, "#fff3d0")
        sbx(b, s, x1 - 1.0, x1, y - 0.6, soffit, 47.0, 137.0, "#fff3d0")
        slab(b, rect(xw - 0.06, x1 - 1.0, *zr(s, 47.0, 137.0)), y + 0.35, 0.6, "#c9875a", studs=True)
        for k, (a, c) in enumerate(ROOMS):
            name, col = SHOPS[(s, k)]
            mid = (a + c) / 2.0
            face(b, "x-", xw, s * mid, y + 8.8, 13.0, 1.7, sign_decal(name, col, "#ffffff", 13.0 / 1.7), col, out=0.2, t=0.3)
            shop = {(-1.0, 0): 1, (-1.0, 1): 2, (1.0, 0): 3, (1.0, 1): 4}.get((s, k), 0)
            for p, q in ((a + 0.8, a + 9.6), (c - 9.6, c - 0.8)):
                if shop:
                    face(b, "x-", xw, s * (p + q) / 2.0, y + 1.2, 8.4, 6.0, "sh_shop%d" % shop, WHITE)
                else:
                    window(b, "x-", xw, s * (p + q) / 2.0, y + 2.0, 6.0, 5.0, "sh_w3")
            for u in (a + 6.0, c - 6.0):
                b.box([-279.5, soffit - 0.5, s * u], [1.6, 1.0, 1.6], "#ffe9a8", material="neon", collide=False)
        _keep(x0 - 1.0, x1, lo, hi)
    _pastelaria(b, -1.0)
    _tin_museum(b, -1.0)
    _lost_property(b, -1.0)
    _workshop(b, 1.0)
    _tasca(b, 1.0)
    _net_loft(b, 1.0)


RY = QUAY_Y + 0.35           # the floor of the arcade's rooms


def _table(b, x, y, z, r: float = 2.8, c: str = "#fdf9f0", chairs: int = 2) -> None:
    """A café table and its stools."""
    b.cyl([x, y + 2.05, z], [r, 0.22, r], c)
    b.cyl([x, y + 0.97, z], [0.4, 1.94, 0.4], IRON_DARK, material="metal")
    for k in range(chairs):
        a = k * TAU / chairs + 0.5
        b.cyl([x + math.cos(a) * 2.5, y + 0.6, z + math.sin(a) * 2.5], [1.3, 1.2, 1.3], ("#d8322a", COBALT)[k % 2])


def _pastelaria(b: ArenaArea, s: float) -> None:
    """The pastry shop: a tiled counter with a glass case of custard tarts, a
    coffee machine in brass, shelves of bottles, two tables."""
    b.box([-276.6, RY + 1.7, s * 61.5], [2.2, 3.4, 22.0], WHITE)
    b.box([-276.6, RY + 3.5, s * 61.5], [2.8, 0.3, 22.6], "#e6ded0")
    tiled(b, "x-", -277.7, *zr(s, 50.6, 72.4), RY + 0.2, RY + 3.2, "sh_az7", 3.0)
    b.box([-276.6, RY + 4.4, s * 57.0], [2.0, 1.5, 9.0], "#cfeefa", material="glass", alpha=0.4)
    for k in range(8):
        for q in range(2):
            b.cyl([-277.0 + q * 0.9, RY + 3.85, s * (53.2 + k * 1.08)], [0.75, 0.3, 0.75], "#e8a24a", collide=False)
    b.box([-276.4, RY + 4.8, s * 67.0], [1.8, 2.3, 4.0], BRASS, material="metal")
    b.cyl([-276.4, RY + 6.5, s * 67.0], [1.3, 1.1, 1.3], BRASS, material="metal")
    for k in range(3):
        b.box([-273.7, RY + 4.4 + k * 1.7, s * 61.5], [1.2, 0.2, 20.0], TIMBER)
        for q in range(9):
            b.box([-273.7, RY + 4.95 + k * 1.7, s * (53.4 + q * 2.0)], [0.5, 0.9, 0.5],
                  ("#d8322a", "#2f8f5a", LEMON, "#3f86d8")[(k + q) % 4], collide=False)
    for a in (51.6, 71.6):
        _table(b, -282.0, RY, s * a)
        RIGS["folk"].append((-282.0, RY, s * a, 0.0, "cafe", {}))
    RIGS["folk"].append((-274.9, RY, s * 60.0, -math.pi / 2.0, "baker", {}))
    RIGS["steam"].append((-276.4, RY + 7.2, s * 67.0))


def _tin_museum(b: ArenaArea, s: float) -> None:
    """The sardine tin museum: a tin for every year since 1888 up both walls,
    the golden tin on its velvet, and under glass the oldest sardine in the
    world (please do not tap)."""
    for side, at in ((("z+" if s < 0 else "z-"), s * 107.0), (("z-" if s < 0 else "z+"), s * 77.0)):
        for k in range(2):
            face(b, side, at, -282.8 + k * 6.4, RY + 1.2, 6.2, 7.0, "sh_tins", WHITE, out=0.1, t=0.18)
    for k in range(4):
        face(b, "x-", -273.0, s * (81.0 + k * 7.4), RY + 1.2, 7.0, 7.0, "sh_tins", WHITE, out=0.1, t=0.18)
    b.box([-278.6, RY + 1.5, s * 92.0], [4.0, 3.0, 4.0], "#a8182a")
    b.box([-278.6, RY + 3.15, s * 92.0], [4.4, 0.3, 4.4], BRASS, material="metal")
    RIGS["goldtin"] = (-278.6, RY + 4.8, s * 92.0)
    for a, c in ((84.4, "#1f52b0"), (99.6, "#2f8f5a")):
        b.box([-279.6, RY + 1.3, s * a], [2.6, 2.6, 5.0], TIMBER_DARK)
        b.box([-279.6, RY + 3.3, s * a], [2.4, 1.4, 4.8], "#cfeefa", material="glass", alpha=0.35)
        b.box([-279.6, RY + 2.9, s * a], [0.8, 0.5, 2.6], c, collide=False)
    b.box([-279.6, RY + 3.0, s * 99.6], [0.5, 0.3, 1.9], "#8a93a0", collide=False)
    face(b, "x-", -280.9, s * 99.6, RY + 0.6, 4.2, 1.2, sign_decal("OLDEST SARDINE 1888", NAVY, "#ffffff", 3.5), NAVY)
    RIGS["folk"].append((-282.6, RY, s * 95.6, math.pi * (0.5 if s > 0 else 0.5), "tourist", {}))


def _lost_property(b: ArenaArea, s: float) -> None:
    """The lost property office: umbrellas, one shoe of every kind, a tuba, a
    propeller, a crate marked "left arm", and a ship's figurehead."""
    b.box([-279.0, RY + 1.7, s * 122.5], [2.0, 3.4, 20.0], TIMBER)
    b.box([-279.0, RY + 3.5, s * 122.5], [2.6, 0.3, 20.6], TIMBER_DARK)
    for k in range(3):
        b.box([-274.2, RY + 1.6 + k * 2.6, s * 122.5], [2.2, 0.25, 26.0], TIMBER_DARK)
        for q in range(8):
            h = 0.9 + ((k * 3 + q * 5) % 4) * 0.35
            b.box([-274.2, RY + 1.73 + k * 2.6 + h / 2.0, s * (110.4 + q * 3.3)], [1.4, h, 1.2 + (q % 3) * 0.5],
                  ("#b8562e", "#3f86d8", "#e8c86a", "#7a3a6a", "#2f8f5a", "#d8d2c4")[(k + q * 2) % 6], collide=False)
    b.box([-274.2, RY + 4.5, s * 109.0], [0.3, 9.0, 0.3], TIMBER_DARK)
    for k, c in enumerate(("#d8322a", "#1b1a20", "#2f6fc4", "#f0a22a")):
        b.cyl([-284.6, RY + 1.6, s * (111.0 + k * 0.9)], [0.3, 3.2, 0.3], c, collide=False)
    b.cyl([-284.6, RY + 0.6, s * 112.4], [2.0, 1.2, 4.6], "#5a5f6e")
    b.box([-283.4, RY + 1.4, s * 133.6], [3.4, 2.8, 4.2], TIMBER)
    face(b, "z+" if s < 0 else "z-", s * 131.5, -283.4, RY + 0.8, 3.0, 1.4, sign_decal("LEFT ARM", TIMBER, "#1b1a20", 2.1), TIMBER)
    b.cyl([-279.0, RY + 4.6, s * 116.0], [2.4, 0.5, 2.4], BRASS, r=[math.pi / 2.0, 0.0, 0.0], collide=False, material="metal")
    b.cyl([-279.0, RY + 4.3, s * 117.0], [0.7, 1.3, 0.7], BRASS, collide=False, material="metal")
    RIGS["folk"].append((-276.8, RY, s * 124.0, -math.pi / 2.0, "clerk", {}))


def _workshop(b: ArenaArea, s: float) -> None:
    """The tile workshop: the kiln glowing in the corner, tiles drying in
    racks, the long table where a picture is being painted tile by tile."""
    b.box([-275.6, RY + 3.0, s * 51.0], [5.0, 6.0, 6.4], "#b8562e")
    b.box([-275.6, RY + 6.4, s * 51.0], [3.4, 1.0, 4.4], TERRA_DARK)
    b.box([-275.6, RY + 8.6, s * 51.0], [1.6, 3.6, 1.6], TERRA_DARK)
    b.box([-278.14, RY + 1.8, s * 51.0], [0.1, 2.6, 2.6], "#ff8a2a", material="neon", collide=False)
    b.box([-278.24, RY + 3.3, s * 51.0], [0.3, 0.5, 3.4], IRON_DARK)
    RIGS["kiln"] = (-278.4, RY + 1.8, s * 51.0)
    b.box([-281.4, RY + 2.3, s * 63.0], [4.0, 0.4, 11.0], TIMBER)
    for q in (-4.8, 4.8):
        b.box([-281.4, RY + 1.05, s * (63.0 + q)], [3.2, 2.1, 0.7], TIMBER_DARK)
    for k in range(3):
        for q in range(7):
            part = b.box([-282.5 + k * 1.15, RY + 2.56, s * (59.4 + q * 1.2)], [1.05, 0.12, 1.05], WHITE, collide=False)
            if (k * 7 + q) % 5 != 0:
                _tiles_on(part, "sh_azb" if (k + q) % 2 else "sh_az1")
    for k in range(5):
        b.box([-274.2, RY + 1.0 + k * 1.5, s * 66.0], [2.2, 0.2, 16.0], TIMBER)
    for q in (58.2, 66.0, 73.8):
        b.box([-274.2, RY + 3.6, s * q], [2.0, 7.2, 0.3], TIMBER_DARK)
    for k in range(5):
        for q in range(2):
            face(b, "x-", -275.32, s * (62.1 + q * 7.8), RY + 1.1 + k * 1.5, 7.2, 1.2, "sh_az%d" % (1 + (k * 2 + q) % 7), WHITE, out=0.0)
    RIGS["folk"].append((-284.4, RY, s * 61.0, math.pi / 2.0, "painter", {}))


def _tasca(b: ArenaArea, s: float) -> None:
    """The tavern: a little stage with a red cloth behind it, barrels for
    tables, hams over the bar, lanterns turned low -- somebody is always
    just about to sing."""
    b.box([-276.0, RY + 0.5, s * 82.0], [6.0, 1.0, 9.0], TIMBER_DARK, studs=True)
    b.box([-273.3, RY + 5.0, s * 82.0], [0.5, 8.0, 9.0], "#a8182a")
    b.box([-273.5, RY + 9.2, s * 82.0], [0.7, 0.6, 9.6], BRASS, material="metal")
    RIGS["fado"] = (-276.4, RY + 1.0, s * 82.0)
    b.box([-276.4, RY + 1.8, s * 99.0], [2.0, 3.6, 13.0], TIMBER)
    b.box([-276.4, RY + 3.7, s * 99.0], [2.6, 0.3, 13.6], TIMBER_DARK)
    for q in range(5):
        b.box([-275.0, RY + 8.0, s * (94.0 + q * 2.4)], [0.9, 2.0, 0.9], ("#a8463a", "#8a2f2a")[q % 2], collide=False)
        b.box([-275.0, RY + 9.6, s * (94.0 + q * 2.4)], [0.1, 1.9, 0.1], TIMBER_DARK, collide=False)
    for a in (87.0, 94.0, 101.5):
        b.cyl([-282.6, RY + 1.3, s * a], [2.8, 2.6, 2.8], "#9c5e30")
        b.cyl([-282.6, RY + 2.7, s * a], [3.2, 0.2, 3.2], TIMBER_DARK)
        for d in (-2.6, 2.6):
            b.cyl([-282.6, RY + 0.6, s * a + d], [1.3, 1.2, 1.3], TIMBER_DARK)
        RIGS["candles"].append((-282.6, RY + 2.8, s * a))
        RIGS["folk"].append((-282.6, RY, s * a, 0.0, "listener", {}))
    RIGS["folk"].append((-274.6, RY, s * 99.0, -math.pi / 2.0, "barman", {}))


def _net_loft(b: ArenaArea, s: float) -> None:
    """The net loft: a boat on trestles having its eye repainted, nets hung
    from the beams, glass floats, a pile of lobster pots."""
    x, z = -279.8, s * 122.0
    for d in (-4.4, 4.4):
        b.box([x, RY + 0.8, z + d], [4.4, 1.6, 0.6], TIMBER_DARK)
    b.box([x, RY + 2.5, z], [3.4, 1.8, 12.0], "#e8443a")
    b.box([x, RY + 3.7, z], [4.2, 0.7, 13.0], WHITE)
    b.box([x, RY + 4.1, z], [3.4, 0.2, 11.4], "#2f86c8", collide=False)
    for d in (-6.9, 6.9):
        b.box([x, RY + 3.5, z + d], [2.0, 2.0, 1.2], "#e8443a")
    for d in (-1.0, 1.0):
        face(b, "x-" if d < 0 else "x+", x + d * 1.7, z + 4.2, RY + 1.9, 1.6, 1.4, "sh_eye", "#e8443a", out=0.05)
    for k in range(4):
        part = b.box([-274.0, RY + 5.6, s * (112.0 + k * 6.4)], [0.2, 6.0, 5.6], "#d8c79a", r=[0.0, 0.03, 0.0], collide=False,
                     alpha=0.55)
        part["dec"] = "sh_net"
        part["dw"] = 1
    b.box([-274.0, RY + 8.8, s * 122.5], [0.3, 0.3, 29.0], TIMBER_DARK, collide=False)
    for k in range(5):
        b.sphere([-275.6 + (k % 2) * 1.2, RY + 0.7, s * (131.0 + k * 1.1)], [1.4, 1.4, 1.4],
                 ("#4fc0a8", "#e8a23a", "#4f9ad8")[k % 3], material="glass", alpha=0.8)
    for k in range(3):
        b.box([-283.8 + k * 0.1, RY + 0.8 + (k // 2) * 1.6, s * (111.4 + (k % 2) * 2.8)], [2.2, 1.6, 2.4], "#a8824a")
    RIGS["folk"].append((-284.2, RY, s * 119.0, math.pi / 2.0, "mender", {}))


# ==================================================================== trees
def _tree(b, x: float, y: float, z: float, kind: str = "jacaranda", s: float = 1.0) -> None:
    """The city's trees: jacarandas in purple flower, orange trees, umbrella
    pines, cypresses, olives, palms."""
    if kind == "jacaranda":
        b.cyl([x, y + 3.6 * s, z], [1.3 * s, 7.2 * s, 1.3 * s], "#6b4a38")
        b.box([x + 1.2 * s, y + 7.0 * s, z], [3.4 * s, 0.7 * s, 0.7 * s], "#6b4a38", r=[0.0, 0.5, 0.6], collide=False)
        for dx, dy, dz, w, c in ((0.0, 9.4, 0.0, 8.4, "#9a6be0"), (2.8, 8.6, 1.6, 5.4, "#b48af0"), (-2.6, 8.8, -1.6, 5.6, "#8658cf")):
            b.sphere([x + dx * s, y + dy * s, z + dz * s], [w * s, w * 0.62 * s, w * s], c, collide=False)
    elif kind in ("orange", "lemon"):
        b.cyl([x, y + 1.7 * s, z], [0.8 * s, 3.4 * s, 0.8 * s], "#6b4a38")
        b.sphere([x, y + 4.8 * s, z], [5.0 * s, 4.4 * s, 5.0 * s], "#2f7a34", collide=False)
        for k in range(6):
            a = k * 1.05 + x
            b.sphere([x + math.cos(a) * 2.1 * s, y + (4.0 + (k % 3) * 0.9) * s, z + math.sin(a) * 2.1 * s],
                     [0.75 * s, 0.75 * s, 0.75 * s], "#ff8c1f" if kind == "orange" else LEMON, collide=False)
    elif kind == "pine":
        b.cyl([x, y + 5.4 * s, z], [1.2 * s, 10.8 * s, 1.2 * s], "#8a5a3c")
        b.sphere([x, y + 11.6 * s, z], [12.0 * s, 3.6 * s, 12.0 * s], "#3d8040", collide=False)
        b.sphere([x + 1.4 * s, y + 12.8 * s, z - 1.0 * s], [7.6 * s, 2.8 * s, 7.6 * s], "#4f9648", collide=False)
    elif kind == "cypress":
        b.cyl([x, y + 1.2 * s, z], [0.9 * s, 2.4 * s, 0.9 * s], "#5a3f2e")
        b.sphere([x, y + 8.0 * s, z], [3.2 * s, 13.6 * s, 3.2 * s], "#23603a", collide=False)
    elif kind == "olive":
        b.cyl([x, y + 1.8 * s, z], [1.1 * s, 3.6 * s, 1.1 * s], "#7a6a58")
        b.sphere([x, y + 5.0 * s, z], [5.8 * s, 3.8 * s, 5.8 * s], "#8fa676", collide=False)
        b.sphere([x + 1.6 * s, y + 5.8 * s, z + 0.8 * s], [3.6 * s, 2.6 * s, 3.6 * s], "#a3b88a", collide=False)
    else:                                                             # a palm
        b.cyl([x, y + 5.0 * s, z], [1.0 * s, 10.0 * s, 1.0 * s], "#a8845c")
        for k in range(7):
            a = k * TAU / 7.0 + 0.2
            b.box([x + math.sin(a) * 2.5 * s, y + 10.2 * s, z + math.cos(a) * 2.5 * s], [1.1 * s, 0.24 * s, 5.4 * s], "#3f9a4a",
                  r=[0.34, a, 0.0], collide=False)
        b.sphere([x, y + 10.0 * s, z], [1.8 * s, 1.4 * s, 1.8 * s], "#8a5a2c", collide=False)
    _keep(x - 1.6, x + 1.6, z - 1.6, z + 1.6)


# ==================================================================== river
def _river(b: ArenaArea) -> None:
    """The river along the west: deep water off the quay wall, running on
    out to the far bank; the water steps with their two columns."""
    hz, m = b.half_z, b.margin
    slab(b, rect(-416.0, -388.0, -hz - m, hz + m), -72.0, 1.0, "#123a5a")
    b.box([-900.0, -10.0, 0.0], [1024.0, 1.0, 2400.0], "#1c6aa6", collide=False, r=[0.0, 0.0001, 0.0])
    b.box([-900.1, 0.3, 0.0], [1024.0, 0.6, 2400.0], RIVER, collide=False, r=[0.0, 0.0001, 0.0], material="glass", alpha=0.86)
    # the quay's face, its mooring rings, a line of weed at the waterline
    bx(b, -388.7, -388.0, -9.0, 2.6, -hz - m, hz + m, "#b9ab90")
    bx(b, -389.2, -387.0, 2.6, 3.3, -hz, -15.0, LIME)
    bx(b, -389.2, -387.0, 2.6, 3.3, 15.0, hz, LIME)
    bx(b, -388.78, -388.7, -0.2, 1.3, -hz, -15.4, "#5a7a4a", collide=False)
    bx(b, -388.78, -388.7, -0.2, 1.3, 15.4, hz, "#5a7a4a", collide=False)
    for lo, hi in ((-180.0, -96.0), (-76.0, -15.4), (15.4, 84.0), (108.0, 180.0)):
        balustrade(b, -387.9, lo, -387.9, hi, 3.3, every=9.0)
    # the water steps and the columns
    for k in range(6):
        bx(b, -391.0 - k * 2.4, -388.7 if k == 0 else -388.6 - k * 2.4, -14.0 - 0.05 * k, 2.35 - k * 0.92, -14.0, 14.0,
           LIME if k % 2 else LIME_DARK)
    for s in (-1.0, 1.0):
        b.box([-398.0, -6.5, s * 11.0], [4.4, 16.0, 4.4], LIME_DARK)
        b.cyl([-398.0, 7.5, s * 11.0], [2.6, 11.4, 2.6], LIME)
        b.box([-398.0, 13.6, s * 11.0], [3.6, 0.9, 3.6], LIME)
        b.sphere([-398.0, 15.5, s * 11.0], [3.0, 3.0, 3.0], LIME)
        sbx(b, s, -402.2, -388.76, -14.4, 3.3, 14.0, 15.4, LIME)
    RIGS["ferry"] = (-404.0, 0.6, -86.0)


def _quay(b: ArenaArea, rng: random.Random) -> None:
    """The quay: black waves in white stone, the golden sardine on its
    column, jacarandas, the festival's grills and long tables, the tram
    along the arcades, boats hauled out to be painted."""
    y = QUAY_Y
    paving(b, -385.0, -309.0, -55.0, 55.0, y, "sh_wave", 11.0)
    for s in (-1.0, 1.0):
        sbx(b, s, -385.0, -309.0, y, y + 0.1, 55.0, 56.0, BASALT, collide=False)
    bx(b, -309.0, -308.0, y, y + 0.1, -56.0, 56.0, BASALT, collide=False)
    # the tram's rails along the front of the arcades
    bx(b, -304.6, -299.4, y + 0.0, y + 0.06, -134.0, -33.0, "#b9ae9a", collide=False)
    bx(b, -304.6, -299.4, y + 0.0, y + 0.06, 33.0, 134.0, "#b9ae9a", collide=False)
    for s in (-1.0, 1.0):
        for dx in (-0.9, 0.9):
            sbx(b, s, -302.0 + dx - 0.16, -302.0 + dx + 0.16, y, y + 0.16, 33.0, 134.0, "#aab0b8", collide=False, material="metal")
        RIGS["quaytram"].append((-302.0, y + 0.16, s * 36.0, s * 130.0))
    # the golden sardine
    mx = -346.0
    b.box([mx, y + 0.6, 0.0], [16.0, 1.2, 16.0], LIME)
    b.box([mx, y + 1.3, 0.0], [14.0, 0.2, 14.0], "#3f9fd0")
    for dx, dz, w, d in ((-7.3, 0.0, 1.2, 15.8), (7.3, 0.0, 1.2, 15.8), (0.0, -7.3, 13.4, 1.2), (0.0, 7.3, 13.4, 1.2)):
        b.box([mx + dx, y + 1.5, dz], [w, 1.4, d], LIME)
    b.box([mx, y + 1.62, 0.0], [13.6, 0.3, 13.6], POOL, collide=False, material="glass", alpha=0.7)
    b.box([mx, y + 4.4, 0.0], [5.6, 6.4, 5.6], WHITE)
    for side in ("x-", "x+", "z-", "z+"):
        at = (mx if side[0] == "x" else 0.0) + (2.8 if side[1] == "+" else -2.8)
        face(b, side, at, 0.0 if side[0] == "x" else mx, y + 2.4, 5.4, 4.6, "sh_azb", WHITE)
    b.box([mx, y + 7.9, 0.0], [6.6, 0.6, 6.6], LIME)
    b.cyl([mx, y + 13.2, 0.0], [2.6, 10.0, 2.6], LIME)
    b.box([mx, y + 18.5, 0.0], [4.0, 0.7, 4.0], LIME)
    RIGS["goldfish"] = (mx, y + 22.4, 0.0)
    RIGS["fountains"].append((mx, y + 1.9, 0.0, 5.4, 8))
    _keep(mx - 9.0, mx + 9.0, -9.0, 9.0)
    for x, z in ((-376.0, -44.0), (-354.0, -44.0), (-332.0, -48.0), (-376.0, 44.0), (-354.0, 44.0), (-332.0, 48.0)):
        b.box([x, y + 0.4, z], [4.4, 0.8, 4.4], LIME)
        b.box([x, y + 0.85, z], [3.4, 0.1, 3.4], SOIL)
        _tree(b, x, y + 0.8, z, "jacaranda", 1.0 + 0.1 * math.sin(x))
    for x in (-380.0, -314.0):
        for z in (-24.0, 24.0):
            lamp(b, x, y, z, 8.4, arms=2)
    # the festival: grills under awnings, long tables, garlands overhead
    for s in (-1.0, 1.0):
        gx, gz = -322.0, s * 24.0
        b.box([gx, y + 1.0, gz], [2.4, 2.0, 7.0], "#3a3f48")
        b.box([gx, y + 2.05, gz], [2.0, 0.12, 6.6], "#ff7a2a", material="neon", collide=False)
        for q in (-3.4, 3.4):
            b.box([gx, y + 3.4, gz + q], [0.3, 6.8, 0.3], TIMBER)
        b.box([gx, y + 7.0, gz], [5.0, 0.2, 9.0], "#d8322a" if s < 0 else COBALT, collide=False, r=[0.0, 0.0, 0.12])
        RIGS["grills"].append((gx, y + 2.1, gz, s))
        for tz in (s * 18.0, s * 31.0):
            b.box([-331.0, y + 2.3, tz], [9.0, 0.3, 2.6], WHITE)
            for q in (-3.6, 3.6):
                b.box([-331.0 + q, y + 1.07, tz], [0.5, 2.14, 2.2], TIMBER_DARK)
            for q in (-1.0, 1.0):
                b.box([-331.0, y + 1.25, tz + q * 2.5], [8.6, 0.35, 1.2], TIMBER)
                b.box([-331.0, y + 0.54, tz + q * 2.5], [7.0, 1.08, 0.6], TIMBER_DARK)
            RIGS["folk"].append((-331.0, y + 1.42, tz, 0.0, "feast", {}))
        _keep(-338.0, -318.0, *zr(s, 14.0, 36.0))
        RIGS["garlands"].append(((-376.0, y + 9.0, s * 44.0), (-354.0, y + 9.0, s * 44.0)))
        RIGS["garlands"].append(((-354.0, y + 9.0, s * 44.0), (-332.0, y + 9.0, s * 48.0)))
        RIGS["garlands"].append(((-332.0, y + 9.0, s * 48.0), (-295.2, TERRACE_Y + 2.6, s * 58.0)))
        RIGS["garlands"].append(((-314.0, y + 8.6, s * 24.0), (-295.2, TERRACE_Y - 1.0, s * 32.0)))
    # boats hauled out, crates, bollards
    for k, (x, z, c) in enumerate(((-352.0, 120.0, "#e8443a"), (-368.0, 128.0, "#1f8fb0"), (-334.0, 126.0, LEMON))):
        _boat(b, x, y, z, c)
        _keep(x - 8.0, x + 8.0, z - 4.0, z + 4.0)
    for k in range(9):
        x, z = -372.0 + (k % 3) * 3.6, -128.0 + (k // 3) * 3.6
        h = 3.0 + (k % 2) * 0.4
        b.box([x, y + h / 2.0, z], [3.2, h, 3.2], ("#c89a5a", "#b5854a", "#d6ab6c")[k % 3], studs=True)
    b.box([-368.4, y + 4.7, -124.4], [3.0, 3.0, 3.0], "#c89a5a", studs=True)
    _keep(-376.0, -360.0, -132.0, -116.0)
    for z in range(-170, 171, 20):
        if abs(z) > 20:
            b.cyl([-384.6, y + 0.8, float(z)], [1.2, 1.6, 1.2], IRON_DARK, material="metal")
    _fish_market(b)
    _ferry_house(b)


def _boat(b, x, y, z, c: str) -> None:
    """A fishing boat propped on the quay: a bright hull with an eye at the
    bow, a stripe, a little wheelhouse."""
    for d in (-4.0, 4.0):
        b.box([x + d, y + 0.5, z], [0.8, 1.0, 4.4], TIMBER_DARK)
    b.box([x, y + 2.0, z], [13.0, 2.0, 4.2], c)
    b.box([x, y + 3.3, z], [14.4, 0.6, 5.0], WHITE)
    b.box([x + 7.4, y + 3.2, z], [2.0, 2.2, 2.6], c)
    b.box([x + 8.8, y + 3.9, z], [1.2, 1.8, 1.2], c)
    b.box([x, y + 3.65, z], [12.4, 0.14, 3.8], "#2f86c8", collide=False)
    b.box([x - 3.4, y + 5.3, z], [3.4, 3.4, 3.0], WHITE)
    b.box([x - 3.4, y + 7.2, z], [4.0, 0.4, 3.6], c)
    for side, d in (("z-", -2.1), ("z+", 2.1)):
        face(b, side, z + d, x + 4.6, y + 1.3, 2.0, 1.5, "sh_eye", c, out=0.05)
        face(b, side, z + d * 1.5 / 2.1, x - 3.4, y + 4.4, 2.0, 1.8, "sh_w3", WHITE, out=0.05)


def _fish_market(b: ArenaArea) -> None:
    """The fish market: a hall of iron and glass open to the quay all round,
    scales of teal tiles on its gables, marble slabs heaped with ice, two
    rows of stalls -- and the catch goes from hand to hand through the air."""
    x0, x1, z0, z1 = -374.0, -326.0, 64.0, 106.0
    y, h = QUAY_Y, 11.0
    paving(b, x0, x1, z0, z1, y, "sh_cal4", 9.0)
    xs = [x0 + 1.0 + k * (x1 - x0 - 2.0) / 4.0 for k in range(5)]
    for x in xs:
        for z in (z0 + 1.0, (z0 + z1) / 2.0, z1 - 1.0):
            b.cyl([x, y + h / 2.0, z], [1.0, h, 1.0], IRON, material="metal")
            b.box([x, y + 0.8, z], [1.8, 1.6, 1.8], LIME)
        for za, zb in ((z0 + 1.0, (z0 + z1) / 2.0), ((z0 + z1) / 2.0, z1 - 1.0)):
            bx(b, x - 0.3, x + 0.3, y + h - 0.9, y + h, za + 0.5, zb - 0.5, IRON, material="metal")
    for z in (z0 + 1.0, z1 - 1.0):
        for xa, xb in zip(xs, xs[1:]):
            bx(b, xa + 0.5, xb - 0.5, y + h - 0.9, y + h, z - 0.3, z + 0.3, IRON, material="metal")
            face(b, "z-" if z < 80 else "z+", z + (-0.3 if z < 80 else 0.3), (xa + xb) / 2.0, y + h - 3.2, xb - xa - 1.0, 2.3, "sh_iron",
                 IRON, out=0.0, t=0.05, sticker=True)
    slab(b, rect(x0 - 1.4, x1 + 1.4, z0 - 1.4, z1 + 1.4), y + h + 0.6, 0.6, "#2f8f86", studs=True)
    r1 = y + h + 0.6
    bx(b, x0, x1, r1, r1 + 3.0, z0 + 6.0, z1 - 6.0, "#bfe6f7", material="glass", alpha=0.55)
    slab(b, rect(x0 - 0.6, x1 + 0.6, z0 + 5.0, z1 - 5.0), r1 + 3.6, 0.6, "#2f8f86", studs=True)
    bx(b, x0 + 4.0, x1 - 4.0, r1 + 3.6, r1 + 5.0, z0 + 13.0, z1 - 13.0, "#2f8f86")
    for side, at in (("x-", x0 - 1.4), ("x+", x1 + 1.4)):
        o = FACE_OUT[side][0]
        bx(b, *sorted((at, at + o * 0.8)), y + h - 1.6, r1 + 5.6, 74.0, 96.0, WHITE)
        tiled(b, side, at + o * 0.8, 74.4, 95.6, y + h + 0.6, r1 + 5.2, "sh_az8", 5.4)
        face(b, side, at + o * 0.8, 85.0, y + h - 1.4, 18.0, 1.9, sign_decal("FISH MARKET", TEAL, "#ffffff", 9.5), TEAL, out=0.12)
    for z, f in ((75.0, 1.0), (95.0, -1.0)):
        for k in range(4):
            x = x0 + 8.0 + k * 10.6
            b.box([x, y + 1.3, z], [8.0, 2.6, 3.4], WHITE)
            _tiles_on(b.box([x, y + 1.3, z], [8.1, 1.9, 3.5], "#2f9a9a", collide=False), "sh_az8")
            b.box([x, y + 2.75, z], [8.4, 0.3, 3.8], "#e8f4fa")
            for q in range(4):
                b.box([x - 2.8 + q * 1.9, y + 3.05, z + (q % 2 - 0.5) * 1.0], [1.5, 0.35, 0.6],
                      ("#8a9ab0", "#e8765a", "#b9c6d6", "#5f7a9a")[(k + q) % 4], collide=False)
            RIGS["fishers"].append((x, y, z - f * 3.4, 0.0 if f > 0 else math.pi, k))
    _keep(x0 - 3.0, x1 + 3.0, z0 - 3.0, z1 + 3.0)


def _ferry_house(b: ArenaArea) -> None:
    """The ferry house: a white hall with a blue clock tower, the way
    through it out to the pontoon where the ferry comes in."""
    x0, x1, z0, z1 = -382.0, -346.0, -106.0, -70.0
    y, h = QUAY_Y, 13.0
    area = rect(x0, x1, z0, z1)
    room_walls(b, area, 1.6, y - 0.8, y + h, WHITE,
               doors={"x-": [(-94.0, -80.0, y + 9.4)], "x+": [(-94.0, -80.0, y + 9.4)], "z+": [(-368.0, -360.0, y + 8.4)],
                      "z-": [(-368.0, -360.0, y + 8.4)]})
    paving(b, x0 + 1.6, x1 - 1.6, z0 + 1.6, z1 - 1.6, y, "sh_cal3", 11.0)
    slab(b, area, y + h + 1.0, 1.0, "#d98a5c", studs=True)
    for side, at in (("x-", x0), ("x+", x1)):
        for a, c in ((z0 + 0.4, -95.0), (-79.0, z1 - 0.4)):
            tiled(b, side, at, a, c, y + 0.6, y + 8.0, "sh_az2", 5.0)
        face(b, side, at, -87.0, y + 9.8, 13.0, 2.4, sign_decal("FERRY", COBALT, "#ffffff", 5.4), COBALT, out=0.14, t=0.2)
        _on(b, side, at, z0, z1, y + h - 0.6, y + h + 1.6, 0.0, 0.7, LIME)
    for side, at in (("z-", z0), ("z+", z1)):
        for u in (-376.0, -352.0):
            window(b, side, at, u, y + 3.0, 4.4, 5.4, "sh_w3")
        _on(b, side, at, x0, x1, y + h - 0.6, y + h + 1.6, 0.0, 0.7, LIME)
    # the clock tower on the roof
    b.box([-364.0, y + h + 6.0, -88.0], [9.0, 10.0, 9.0], WHITE)
    b.box([-364.0, y + h + 11.4, -88.0], [10.4, 0.8, 10.4], LIME)
    _hip(b, -368.5, -359.5, -92.5, -83.5, y + h + 11.8, COBALT, 3, 0.4, "x", rise=1.6)
    for side, at in (("x-", -368.5), ("x+", -359.5), ("z-", -92.5), ("z+", -83.5)):
        o = FACE_OUT[side]
        RIGS["clocks"].append((-364.0 + o[0] * 4.6, y + h + 6.6, -88.0 + o[1] * 4.6, side, 2.6))
    for z in (-99.0, -75.6):
        b.box([-364.0, y + 1.1, z], [16.0, 0.4, 2.0], TIMBER)
        b.box([-364.0, y + 0.45, z], [15.0, 0.9, 1.4], IRON_DARK)
    for x in (-372.0, -356.0):
        b.box([x, y + h - 1.2, -88.0], [0.2, 2.4, 0.2], IRON_DARK, collide=False)
        b.box([x, y + h - 2.9, -88.0], [2.0, 1.1, 2.0], "#ffe9a8", material="neon", collide=False)
    # the gangway and the pontoon
    bx(b, -401.0, -388.7, 1.6, 2.4, -94.0, -80.0, "#b98a58", studs=True)
    bx(b, -400.0, -389.6, -2.0, 1.6, -93.0, -81.0, "#8a2f2a")
    for z in (-93.6, -80.4):
        bx(b, -401.0, -388.7, 2.4, 5.0, z - 0.2, z + 0.2, WHITE)
    RIGS["folk"].append((-370.0, y, -90.0, -math.pi / 2.0, "porter", {}))
    _keep(x0 - 6.0, x1 + 3.0, z0 - 3.0, z1 + 3.0)


# ============================================================ the two corners
def _windmill_hill(b: ArenaArea) -> None:
    """The first hill, over the Sardine yard: the white windmill with its
    clay whistles, a miller's cottage, olives and agaves."""
    land = LAND["land"]
    x, z = -346.0, -226.0
    y = land.height(x, z)
    b.cyl([x, y + 7.6, z], [13.6, 16.4, 13.6], WHITE)
    b.cyl([x, y + 1.6, z], [14.4, 3.2, 14.4], COBALT)
    b.cyl([x, y + 16.2, z], [14.4, 0.8, 14.4], LIME)
    b.cone([x, y + 19.6, z], [14.6, 6.4, 14.6], TERRA)
    face(b, "z+", z + 6.72, x, y + 0.4, 3.0, 5.2, "sh_d3", LIME, out=0.1)
    face(b, "z+", z + 6.72, x, y + 9.0, 2.2, 2.8, "sh_w1", LIME, out=0.1)
    b.box([x, y + 14.6, z + 7.4], [1.2, 1.2, 3.0], TIMBER_DARK)
    RIGS["mill"] = (x, y + 14.6, z + 9.0)
    _keep(x - 13.0, x + 13.0, z - 9.0, z + 14.0)
    rng = random.Random(61)
    house(b, rect(-318.0, -302.0, -238.0, -226.0), land.height(-310.0, -224.0), 6.6, "z+", _style(rng, p=0.0, walls=(WHITE,),
          bands=("#2f6fc4",)), rng, sink=5.0, roof="hip")
    _keep(-320.0, -300.0, -240.0, -222.0)
    for k, (tx, tz, kind) in enumerate(((-384.0, -206.0, "olive"), (-372.0, -224.0, "olive"), (-326.0, -204.0, "olive"),
                                         (-292.0, -206.0, "cypress"), (-284.0, -212.0, "cypress"), (-276.0, -220.0, "cypress"),
                                         (-254.0, -214.0, "pine"), (-232.0, -228.0, "pine"), (-210.0, -206.0, "pine"),
                                         (-184.0, -222.0, "pine"), (-166.0, -204.0, "cypress"))):
        _tree(b, tx, land.height(tx, tz), tz, kind, 1.0 + 0.07 * (k % 4))
    _viewpoint(b, 1, -380.0, land.height(-380.0, -232.0), -236.0, "z+")


def _lighthouse_hill(b: ArenaArea) -> None:
    """The second hill, over the Lemon yard: the striped lighthouse, the
    fishermen's huts in deckchair stripes, washing and nets between."""
    land = LAND["land"]
    x, z = -372.0, 226.0
    y = land.height(x, z)
    b.box([x, y + 0.6, z], [16.0, 3.0, 16.0], LIME)
    for k in range(6):
        w = 9.6 - k * 0.7
        b.cyl([x, y + 2.1 + 3.0 + k * 6.0, z], [w, 6.0, w], RED if k % 2 else WHITE)
    b.cyl([x, y + 38.6, z], [9.6, 1.0, 9.6], IRON_DARK)
    b.cyl([x, y + 41.0, z], [5.0, 4.0, 5.0], "#cfeefa", material="glass", alpha=0.5)
    b.cyl([x, y + 41.0, z], [1.6, 3.2, 1.6], "#ffe9a8", material="neon", collide=False)
    b.cone([x, y + 45.0, z], [6.4, 4.0, 6.4], RED)
    face(b, "z-", z - 4.86, x, y + 2.2, 2.8, 4.8, "sh_d2", LIME, out=0.1)
    RIGS["light"] = (x, y + 41.0, z)
    _keep(x - 9.0, x + 9.0, z - 9.0, z + 9.0)
    for k in range(5):
        hx = -340.0 + k * 13.0
        hz = 214.0 + (k % 2) * 8.0
        hy = land.height(hx, hz - 8.0)
        c = ("#e8443a", COBALT, "#2f9a6a", "#f0a22a", "#d9569a")[k]
        b.box([hx, hy + 3.2, hz], [10.0, 9.0, 11.0], WHITE)
        for q in range(5):
            for side in ("z-",):
                _on(b, side, hz - 5.5, hx - 4.5 + q * 2.0, hx - 3.5 + q * 2.0, hy - 0.6, hy + 7.7, 0.0, 0.12, c, collide=False)
        _gable_roof(b, hx - 5.0, hx + 5.0, hz - 5.5, hz + 5.5, hy + 7.7, c, 3, 0.7, "z", rise=1.0)
        face(b, "z-", hz - 5.5, hx, hy + 0.1, 3.0, 5.0, "sh_d%d" % (1 + k % 4), LIME, out=0.2)
        _keep(hx - 6.0, hx + 6.0, hz - 7.0, hz + 7.0)
        if k < 4:
            RIGS["washing"].append(((hx + 5.0, hy + 6.4, hz - 2.0), (hx + 8.0, hy + 6.4, 214.0 + ((k + 1) % 2) * 8.0 - 2.0)))
    for k, (tx, tz, kind) in enumerate(((-268.0, 212.0, "palm"), (-252.0, 226.0, "palm"), (-232.0, 208.0, "palm"),
                                         (-206.0, 224.0, "olive"), (-184.0, 210.0, "olive"), (-166.0, 226.0, "pine"),
                                         (-392.0 + 6.0, 200.0, "palm"))):
        _tree(b, tx, land.height(tx, tz), tz, kind, 1.0 + 0.08 * (k % 3))
    # the steep street, and the stop its tram never quite gets to
    path = densify([(-306.0, 187.0), (-306.0, 242.0)], 8.0)
    ys = [QUAY_Y + (HILL_Y - QUAY_Y) * (pz - 186.0) / 56.0 for _px, pz in path]
    lay_graded(b, path, ys, ballast=SETTS, sleeper=SETTS_DARK, rail="#d3d8e0", sleeper_every=4.0)
    RIGS["almost"] = (-306.0, ys[0] + 2.4, 194.0, ys[-1] + 0.2, 240.0)
    b.box([-300.6, HILL_Y + 3.6, 244.0], [0.4, 7.2, 0.4], IRON, material="metal")
    b.box([-300.6, HILL_Y + 6.0, 244.0], [5.4, 2.0, 0.4], COBALT)
    face(b, "z-", 243.8, -300.6, HILL_Y + 5.0, 5.4, 2.0, sign_decal("ANY MINUTE NOW", COBALT, "#ffffff", 2.7), COBALT)
    b.box([-300.6, HILL_Y + 1.1, 247.0], [6.0, 0.4, 1.8], TIMBER)
    b.box([-300.6, HILL_Y + 0.45, 247.0], [5.0, 0.9, 1.4], IRON_DARK)
    for k in range(3):
        RIGS["folk"].append((-302.4 + k * 1.8, HILL_Y, 245.4, math.pi + 0.3 * (k - 1), ("tourist", "porter", "tourist")[k], {}))
    _keep(-311.0, -296.0, 186.0, 250.0)
    _viewpoint(b, 2, -346.0, land.height(-346.0, 236.0), 238.0, "z-")


HILL_NAMES = ("WINDMILL", "LIGHTHOUSE", "WATER", "CASTLE", "CONVENT", "IRON", "CROWN")


def _viewpoint(b, n: int, x: float, y: float, z: float, side: str) -> None:
    """One of the seven hills' own plaques: its number and name in tiles on a
    little wall with a bench before it."""
    ox, oz = FACE_OUT[side]
    along_x = side[0] == "z"
    size = [9.0, 5.0, 0.9] if along_x else [0.9, 5.0, 9.0]
    b.box([x, y + 2.3, z], size, WHITE)
    b.box([x, y + 5.0, z], [size[0] + (0.6 if along_x else 0.4), 0.5, size[2] + (0.4 if along_x else 0.6)], LIME)
    at = z + oz * 0.45 if along_x else x + ox * 0.45
    u = x if along_x else z
    face(b, side, at, u, y + 2.6, 8.4, 1.9, sign_decal("HILL %d - %s" % (n, HILL_NAMES[n - 1]), NAVY, "#ffffff", 4.4), NAVY, out=0.1)
    bench = [7.0, 0.4, 1.8] if along_x else [1.8, 0.4, 7.0]
    b.box([x + ox * 1.6, y + 1.3, z + oz * 1.6], bench, LIME)
    b.box([x + ox * 1.5, y + 0.45, z + oz * 1.5], [bench[0] * 0.8, 1.3, bench[2] * 0.8], LIME_DARK)
    _keep(x - 5.0, x + 5.0, z - 5.0, z + 5.0)


# ================================================================ the castle
def _castle(b: ArenaArea) -> None:
    """The castle on the fourth hill: a curtain wall you can walk right
    round, four corner towers, the keep with the hall of maps in it, umbrella
    pines and two old guns looking out to sea -- and the peacocks, who own
    it."""
    y = CROWN_Y
    stone, dark = "#d9bd8e", "#c2a374"
    x0, x1, z0, z1 = -64.0, 64.0, -238.0, -142.0
    t, walk = 5.0, y + 10.0
    gate = (-6.0, 6.0)
    # the walls: a way in through the south one (from the city), posterns east and west
    wall(b, "x", z1 - t / 2.0, t, x0 + t, x1 - t, y - 1.0, walk, stone, gaps=[(gate[0], gate[1], y + 8.6)])
    wall(b, "x", z0 + t / 2.0, t, x0 + t, x1 - t, y - 1.0, walk, stone)
    wall(b, "z", x0 + t / 2.0, t, z0, z1, y - 1.0, walk, stone, gaps=[(-210.0, -198.0, y + 8.6)])
    wall(b, "z", x1 - t / 2.0, t, z0, z1, y - 1.0, walk, stone, gaps=[(-166.0, -154.0, y + 8.6)])
    _on(b, "z+", z1, x0, x1, walk - 1.4, walk - 0.6, 0.0, 0.5, dark)
    for axis, at, lo, hi in (("x", z1 - 0.7, x0 + 8.0, x1 - 8.0), ("x", z0 + 0.7, x0 + 8.0, x1 - 8.0)):
        _battlements(b, axis, at, lo, hi, walk, stone)
    for at in (x0 + 0.7, x1 - 0.7):
        _battlements(b, "z", at, z0 + 8.0, z1 - 8.0, walk, stone)
    # corner towers, a step and a jump above the walk
    for tx in (x0 + 4.0, x1 - 4.0):
        for tz in (z0 + 4.0, z1 - 4.0):
            b.box([tx, (y - 1.0 + walk + 4.6) / 2.0, tz], [15.0, walk + 5.6 - y, 15.0], stone)
            b.box([tx, walk + 4.4, tz], [16.2, 1.2, 16.2], dark)
            for sx in (-1.0, 1.0):
                for sz in (-1.0, 1.0):
                    b.box([tx + sx * 6.4, walk + 6.2, tz + sz * 6.4], [3.0, 2.4, 3.0], stone)
                b.box([tx + sx * 7.2, walk + 6.2, tz], [1.4, 2.4, 3.6], stone)
                b.box([tx, walk + 6.2, tz + sx * 7.2], [3.6, 2.4, 1.4], stone)
            RIGS["flags"].append((tx, walk + 5.0, tz, (RED, COBALT, LEMON, "#2f9a6a")[len(RIGS["flags"]) % 4]))
    # stairs up to the walk, inside the south wall
    for s in (-1.0, 1.0):
        steps(b, "x", s * 12.0, s * 30.0, z1 - t - 6.0, z1 - t, y, walk, dark, fill=y - 0.4)
        bx(b, *sorted((s * 30.0, s * 36.0)), y - 0.4, walk, z1 - t - 6.0, z1 - t, dark)
    # the gate: a pointed arch and the city's arms over it
    for a in (gate[0] - 2.0, gate[1]):
        _on(b, "z+", z1, a, a + 2.0, y - 1.0, y + 10.6, 0.0, 0.8, dark)
    face(b, "z+", z1, 0.0, y + 8.8, 11.6, 3.6, sign_decal("CASTELO", "#8a1f2e", "#ffe6b0", 11.6 / 3.6), "#8a1f2e", out=0.3, t=0.4)
    # the keep: a hall with doors north and south, a stair inside to the roof
    kx0, kx1, kz0, kz1 = -16.0, 16.0, -224.0, -198.0
    kh = y + 13.0
    room_walls(b, rect(kx0, kx1, kz0, kz1), 2.4, y - 1.0, kh, stone,
               doors={"z+": [(-5.0, 5.0, y + 9.0)], "x+": [(-216.0, -208.0, y + 8.4)]})
    hole = rect(-13.6, 2.0, kz0 + 2.4, kz0 + 8.0)
    plate(b, carve(rect(kx0, kx1, kz0, kz1), [hole]), kh + 1.0, 1.0, "#cbb084", studs=True)
    steps(b, "x", 10.0, -10.0, kz0 + 2.4, kz0 + 8.0, y, kh + 1.0, dark, fill=y - 0.4)
    bx(b, -13.6, -10.0, y - 0.4, kh + 1.0, kz0 + 2.4, kz0 + 8.0, dark)
    bx(b, -10.0, 2.7, kh + 1.0, kh + 3.6, kz0 + 8.0, kz0 + 8.6, stone)
    bx(b, 2.0, 2.7, kh + 1.0, kh + 3.6, kz0 + 2.4, kz0 + 8.0, stone)
    for axis, at, lo, hi in (("x", kz0 + 0.7, kx0, kx1), ("x", kz1 - 0.7, kx0, kx1)):
        _battlements(b, axis, at, lo, hi, kh + 1.0, stone)
    for at in (kx0 + 0.7, kx1 - 0.7):
        _battlements(b, "z", at, kz0 + 2.0, kz1 - 2.0, kh + 1.0, stone)
    b.box([10.0, kh + 7.0, kz1 - 7.0], [8.0, 12.0, 8.0], stone)
    b.box([10.0, kh + 13.4, kz1 - 7.0], [9.2, 0.9, 9.2], dark)
    RIGS["flags"].append((10.0, kh + 13.8, kz1 - 7.0, "arms"))
    face(b, "z-", kz1 - 2.4, 10.4, y + 2.0, 6.0, 6.0, "sh_map", WHITE, out=0.1, t=0.18)
    for u in (-10.6, 10.6):
        face(b, "z+", kz1, u, y + 2.0, 4.0, 7.0, "sh_banner", "#8a1f2e", out=0.1)
        b.box([u, y + 10.0, kz1 + 0.3], [5.0, 0.4, 0.5], TIMBER_DARK, collide=False)
    b.box([0.0, y + 1.6, -212.0], [12.0, 0.5, 4.4], TIMBER)
    for q in (-4.8, 4.8):
        b.box([q, y + 0.67, -212.0], [0.8, 1.35, 3.6], TIMBER_DARK)
    for u, v in ((-13.0, -202.0), (13.0, -220.0)):
        b.box([u, y + 6.6, v], [0.8, 1.6, 0.8], "#ffcf6a", material="neon", collide=False)
        b.box([u + (0.7 if u > 0 else -0.7), y + 6.2, v], [1.2, 0.4, 0.4], IRON_DARK, collide=False)
    # the court: pines, a well, the guns on the west terrace
    for tx, tz in ((-40.0, -170.0), (36.0, -176.0), (-34.0, -214.0), (42.0, -216.0), (24.0, -158.0)):
        _tree(b, tx, y, tz, "pine", 1.05)
    b.cyl([-20.0, y + 1.2, -172.0], [5.0, 2.4, 5.0], stone)
    for q in (-2.2, 2.2):
        b.box([-20.0 + q, y + 4.0, -172.0], [0.4, 5.6, 0.4], TIMBER_DARK)
    b.box([-20.0, y + 6.9, -172.0], [6.0, 0.5, 2.6], TERRA)
    for gz in (-160.0, -184.0):
        b.box([-76.0, y + 0.9, gz], [5.0, 1.8, 3.0], TIMBER_DARK)
        b.cyl([-78.6, y + 2.4, gz], [1.7, 8.0, 1.7], "#3a3f48", r=[0.0, 0.0, math.pi / 2.0 - 0.06], collide=False, material="metal")
        for q in (-1.8, 1.8):
            b.cyl([-74.6, y + 1.2, gz + q], [2.4, 0.5, 2.4], TIMBER, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        _keep(-84.0, -72.0, gz - 3.0, gz + 3.0)
    balustrade(b, -91.0, -198.0, -91.0, -134.0, y, colour=stone, every=8.0)
    balustrade(b, -91.0, -240.0, -91.0, -210.0, y, colour=stone, every=7.5)
    RIGS["peacocks"] = (0.0, y, -178.0)
    b.mark("perch", 0.0, kh + 1.2, kz1 - 3.0)
    b.mark("perch", 40.0, walk + 0.2, z1 - 3.0)
    _viewpoint(b, 4, 78.0, y, -238.0, "z+")
    _keep(x0 - 5.0, x1 + 5.0, z0 - 4.0, z1 + 4.0)


def _battlements(b, axis, at, lo, hi, y, colour) -> None:
    wall_h = 1.1
    if axis == "x":
        bx(b, lo, hi, y, y + wall_h, at - 0.7, at + 0.7, colour)
    else:
        bx(b, at - 0.7, at + 0.7, y, y + wall_h, lo, hi, colour)
    crenels(b, axis, at, lo, hi, y + wall_h, colour, every=6.4, size=3.2, height=2.0, thickness=1.4)


# =============================================================== the convent
def _convent(b: ArenaArea) -> None:
    """The convent on the fifth hill, that lost its roof one All Saints' Day
    and was never given another: white arches over a lawn, the sky for a
    ceiling, a bell tower -- and today a wedding on its steps."""
    y = CROWN_Y
    stone, dark = "#f1e4c8", "#d6c49c"
    x0, x1, z0, z1 = -19.0, 19.0, 150.0, 232.0
    t, h = 2.6, 21.0
    bays = 5
    pitch = (z1 - z0 - t) / bays
    # the side walls: a tall window to every bay, a buttress between
    for s in (-1.0, 1.0):
        xa, xb = sorted((s * 19.0, s * (19.0 - t)))
        for k in range(bays):
            lo = z0 + t + k * pitch
            mid = lo + pitch / 2.0
            w = 3.2
            bx(b, xa, xb, y - 1.0, y + h, lo, mid - w, stone)
            bx(b, xa, xb, y - 1.0, y + h, mid + w, lo + pitch, stone)
            door = k == 2
            if not door:
                bx(b, xa, xb, y - 1.0, y + 5.0, mid - w, mid + w, stone)
            arch(b, "z", xa, xb, mid - w, mid + w, y + 13.0, y + h, stone, cols=6)
            if not door:
                bx(b, (xa + xb) / 2.0 - 0.25, (xa + xb) / 2.0 + 0.25, y + 5.0, y + 15.6, mid - 0.25, mid + 0.25, dark)
            sbx_x = sorted((s * 19.0, s * 21.6))
            bx(b, *sbx_x, y - 1.0, y + 14.0, lo - 1.1, lo + 1.1, dark)
            bx(b, *sorted((s * 19.0, s * 20.6)), y + 14.0, y + 18.0, lo - 0.9, lo + 0.9, dark)
        # broken tops, no two the same height
        for k in range(bays * 2):
            lo = z0 + t + k * pitch / 2.0
            hh = (1.4, 3.0, 0.7, 2.2, 0.0, 2.6, 1.0, 3.4, 0.5, 1.8)[(k + (3 if s > 0 else 0)) % 10]
            if hh > 0:
                bx(b, xa + 0.05, xb - 0.05, y + h, y + h + hh, lo + 0.05, lo + pitch / 2.0 - 0.05, stone)
    # the arches over the nave, springing from half columns, nothing on them but sky
    for k in range(bays + 1):
        z = z0 + t + k * pitch
        for s in (-1.0, 1.0):
            bx(b, *sorted((s * 16.4, s * 14.6)), y - 0.5, y + 12.0, z - 0.9, z + 0.9, stone)
            bx(b, *sorted((s * 16.4, s * 14.2)), y + 12.0, y + 13.0, z - 1.2, z + 1.2, dark)
        n = 12
        for i in range(n):
            th = math.pi * (i + 0.5) / n
            rx, ry = 15.4, 13.4
            px, py = math.cos(th) * rx, y + 13.0 + math.sin(th) * ry
            tx_, ty_ = -math.sin(th) * rx, math.cos(th) * ry
            ln = math.hypot(tx_, ty_) * math.pi / n + 0.25
            b.box([px, py, z], [ln, 1.5, 1.7], stone, r=[0.0, 0.0, math.atan2(ty_, tx_)], collide=False)
    # the front: the portal, the ring that was a rose window, two stumps of gable
    pw = 5.0
    bx(b, x0, -pw, y - 1.0, y + h, z0, z0 + t, stone)
    bx(b, pw, x1, y - 1.0, y + h, z0, z0 + t, stone)
    arch(b, "x", z0, z0 + t, -pw, pw, y + 8.4, y + h, stone, cols=8, ring=dark)
    for k, (a, c, hh) in enumerate(((-19.0, -13.0, 2.0), (-13.0, -9.0, 5.4), (9.0, 13.0, 7.0), (13.0, 19.0, 3.0))):
        bx(b, a + 0.05, c - 0.05, y + h, y + h + hh, z0 + 0.05, z0 + t - 0.05, stone)
    for i in range(16):
        th = TAU * i / 16.0
        b.box([math.cos(th) * 7.0, y + h + 7.6 + math.sin(th) * 7.0, z0 + t / 2.0], [2.9, 1.4, 1.8], dark,
              r=[0.0, 0.0, th + math.pi / 2.0], collide=False)
    for i in range(8):
        th = TAU * i / 8.0
        b.box([math.cos(th) * 3.5, y + h + 7.6 + math.sin(th) * 3.5, z0 + t / 2.0], [6.0, 0.6, 0.6], stone, r=[0.0, 0.002, th],
              collide=False)
    # the bell tower on the west side of the front
    b.box([-26.0, y + 14.0, z0 + 6.0], [13.0, 30.0, 13.0], stone)
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            b.box([-26.0 + sx * 5.2, y + 33.0, z0 + 6.0 + sz * 5.2], [2.6, 8.0, 2.6], stone)
    b.box([-26.0, y + 37.6, z0 + 6.0], [14.4, 1.2, 14.4], dark)
    _hip(b, -32.5, -19.5, z0 - 0.5, z0 + 12.5, y + 38.2, TERRA, 3, 0.3, "x", rise=1.8)
    RIGS["bells"] = (-26.0, y + 35.4, z0 + 6.0)
    for side, at, u in (("z-", z0 - 0.5, -26.0), ("x-", -32.5, z0 + 6.0)):
        window(b, side, at, u, y + 16.0, 4.0, 7.0, "sh_w3")
        tiled(b, side, at, u - 6.0, u + 6.0, y + 2.0, y + 8.0, "sh_az2", 6.0)
    # the apse, the altar steps, the lawn with its path
    bx(b, x0 + t, -6.0, y - 1.0, y + h - 4.0, z1 - t, z1 - 0.06, stone)
    bx(b, 6.0, x1 - t, y - 1.0, y + h - 4.0, z1 - t, z1 - 0.06, stone)
    arch(b, "x", z1 - t, z1, -6.0, 6.0, y + 9.0, y + h - 4.0, stone, cols=8, ring=dark)
    paving(b, -3.0, 3.0, z0 + t, z1 - 14.0, y, "sh_cal3", 6.0)
    for k in range(3):
        bx(b, -11.0 + k, 11.0 - k, y - 0.3, y + 0.6 * (k + 1), z1 - 13.0 + k * 2.0, z1 - 13.0 + (k + 1) * 2.0 if k < 2 else z1 - t, LIME)
    # the garden of oranges on the west side
    RIGS["wedding"] = (0.0, y, z0 - 4.0)
    for k in range(4):
        for q in range(3):
            _tree(b, -48.0 - q * 13.0, y, 160.0 + k * 17.0, "orange", 1.15)
    b.box([-61.0, y + 0.7, 222.0], [12.0, 1.4, 12.0], LIME)
    b.box([-61.0, y + 1.5, 222.0], [10.0, 0.3, 10.0], POOL, collide=False, material="glass", alpha=0.7)
    b.cyl([-61.0, y + 2.4, 222.0], [1.6, 3.0, 1.6], LIME)
    b.cyl([-61.0, y + 4.0, 222.0], [5.0, 0.6, 5.0], LIME)
    RIGS["fountains"].append((-61.0, y + 4.4, 222.0, 2.6, 6))
    _keep(-68.0, -54.0, 215.0, 229.0)
    # the football court on the east side: the walls are the goals
    cx0, cx1, cz0, cz1 = 34.0, 82.0, 158.0, 216.0
    bx(b, cx0, cx1, y + 0.01, y + 0.1, cz0, cz1, "#c9663a", collide=False)
    for a, c, d, e in ((cx0, cx1, cz0, cz0 + 0.5), (cx0, cx1, cz1 - 0.5, cz1), (cx0, cx0 + 0.5, cz0 + 0.5, cz1 - 0.5),
                       (cx1 - 0.5, cx1, cz0 + 0.5, cz1 - 0.5), (cx0 + 0.5, cx1 - 0.5, 186.7, 187.3)):
        bx(b, a, c, y + 0.1, y + 0.16, d, e, WHITE, collide=False)
    for gz, o in ((cz0 - 1.0, 1.0), (cz1 + 1.0, -1.0)):
        for q in (-5.0, 5.0):
            b.box([58.0 + q, y + 3.0, gz], [0.6, 6.0, 0.6], WHITE)
        b.box([58.0, y + 6.2, gz], [10.6, 0.5, 0.6], WHITE)
        bx(b, cx0, cx1, y - 0.4, y + 9.0, *sorted((gz - o * 2.0, gz - o * 3.0)), "#f7d25a")
        face(b, "z+" if o > 0 else "z-", gz - o * 2.0, 58.0, y + 0.4, 10.0, 5.6, "sh_net", "#e8b84a", out=0.08)
    RIGS["football"] = (58.0, y + 0.2, 187.0, 21.0, 26.0)
    _keep(cx0 - 2.0, cx1 + 2.0, cz0 - 5.0, cz1 + 5.0)
    balustrade(b, -91.0, 134.0, -91.0, 198.0, y, every=8.0)
    balustrade(b, -91.0, 210.0, -91.0, 240.0, y, every=7.5)
    b.mark("perch", 24.0, y + 0.2, 140.0)
    _viewpoint(b, 5, 70.0, y, 238.0, "z-")
    _keep(-34.0, 24.0, z0 - 14.0, z1 + 3.0)


def _climb(b, s: float, x0: float, x1: float, a0: float, a1: float, y0: float, y1: float, **kw) -> None:
    """A street of steps climbing east, a stone wall up either side."""
    steps(b, "x", x0, x1, *zr(s, a0, a1), y0, y1, **kw)
    n = (x1 - x0) / max(1.0, round((x1 - x0) / 4.0))
    rail_walls(b, "x", x0, x1, (s * (a0 + 0.5), s * (a1 - 0.5)), y0, y1, WHITE, t=1.0, every=n, foot=1.2)


def _side_streets(b: ArenaArea) -> None:
    """The streets that are all steps: two up from the Cat Street (and from
    the tram street) onto the first hill, and the long stair beside each
    upper lift from the foot of the crown to its gate."""
    for s in (-1.0, 1.0):
        # over the way in to the galleries: solid at the side, a floor, the steps on its roof
        sbx(b, s, -252.0, -236.0, 0.0, 13.0, 30.0, 34.0, VAULT_DARK)
        sbx(b, s, -252.0, -236.0, 0.0, QUAY_Y, 34.0, 46.0, VAULT_DARK, studs=True)
        _climb(b, s, -252.0, -236.0, 30.0, 46.0, TERRACE_Y, HILL_Y, fill=13.0, tiles="sh_ris%d" % (2 + (s > 0)))
        _climb(b, s, -252.0, -236.0, 86.0, 94.0, TERRACE_Y, HILL_Y, fill=0.0, tiles="sh_ris%d" % (1 + (s > 0)))
        # beside the upper lift, a landing half way at the terraces' level
        _climb(b, s, 120.0, 148.0, 50.0, 62.0, FOOT_Y, MID_Y, fill=0.0, tiles="sh_ris3")
        sbx(b, s, 156.0, 158.0, 0.0, MID_Y, 50.0, 62.0, LIME)
        _climb(b, s, 158.0, 180.0, 50.0, 62.0, MID_Y, 42.0, fill=0.0, tiles="sh_ris3")
        sbx(b, s, 180.0, 184.0, 0.0, FOOT_Y, 50.0, 62.0, VAULT_DARK, studs=True)
        _climb(b, s, 180.0, 184.0, 50.0, 62.0, 42.0, CROWN_Y, fill=29.0, tiles="sh_ris3")
        for x, a in ((118.6, 49.2), (150.0, 49.2), (154.0, 62.8)):
            lamp(b, x, _profile(x) if a > 62.0 else (FOOT_Y if x < 130.0 else MID_Y), s * a)


def _terraces(b: ArenaArea, rng: random.Random) -> None:
    """The slopes on either side of the station: the walls between one
    street and the next dressed in stone and tiles, the great flights of
    steps up through them, orange trees along the convent's side."""
    for s in (-1.0, 1.0):
        out = "z+" if s < 0 else "z-"
        levels = ((BAIXA_Y, 23.0), (23.0, MID_Y), (MID_Y, 38.0), (38.0, CROWN_Y))
        for x0, x1, a0, a1 in HILL_STAIRS:
            y0, y1 = levels[(46.0, 74.0, 102.0, 122.0).index(a0)]
            steps(b, "z", s * a0, s * a1, x0, x1, y0, y1, LIME, fill=0.0,
                  tiles="sh_ris%d" % (1 + (s > 0)) if x1 - x0 > 10.0 else "")
            for x in (x0 + 0.5, x1 - 0.5):
                rail_walls(b, "z", s * a0, s * a1, (x,), y0, y1, WHITE, h=2.6, t=1.0, every=4.0, foot=1.2)
        # retaining walls where no house hides them
        if s > 0:
            for a, c in ((-82.0, -60.0), (-52.0, -8.0), (8.0, 52.0), (60.0, 82.0)):
                retaining(b, out, s * 90.0, a, c, 23.0, MID_Y, tile="sh_az6")
            for a, c in ((-82.0, -44.0), (-36.0, -8.0), (8.0, 36.0), (44.0, 82.0)):
                retaining(b, out, s * 118.0, a, c, MID_Y, 38.0, tile="sh_az10")
            for level, a, xs in ((23.0, 82.0, (-74.0, -44.0, -32.0, -20.0, 20.0, 32.0, 44.0, 74.0)),
                                 (MID_Y, 97.0, (-74.0, -62.0, -50.0, -26.0, 26.0, 50.0, 62.0, 74.0)),
                                 (MID_Y, 110.0, (-68.0, -56.0, -26.0, 26.0, 56.0, 68.0))):
                for k, x in enumerate(xs):
                    _tree(b, x, level, s * a, "orange", 1.0 + 0.08 * math.sin(x))
                    if k % 3 == 0:
                        RIGS["sprinklers"].append((x + 6.0, level, s * a))
        for a, c in ((-92.0, -8.0), (8.0, 84.0)):
            retaining(b, out, s * 130.0, a, c, 38.0, CROWN_Y, tile="" if s < 0 else "sh_az3", every=12.0)
        for x in (-30.0, 30.0):
            lamp(b, x, 23.0, s * 68.0)
            lamp(b, x * 0.6, 38.0, s * 124.0)
        for x in (-20.0, 20.0):
            lamp(b, x, BAIXA_Y, s * 41.0)
# ============================================ the gardens, the fair, the market
def _bloom(part: Dict[str, Any]) -> Dict[str, Any]:
    """Leaves and petals painted all over a box whose colour is the flower's."""
    return _tiles_on(part, "sh_bloom")


def _planter(b, x: float, y: float, z: float, kind: str, s: float = 0.9) -> None:
    """A tree in a square stone box, geraniums round its foot."""
    b.box([x, y + 0.5, z], [4.2, 1.2, 4.2], LIME)
    _bloom(b.box([x, y + 1.15, z], [3.4, 0.5, 3.4], "#e8457f", collide=False))
    _tree(b, x, y + 1.0, z, kind, s)
    _keep(x - 3.0, x + 3.0, z - 3.0, z + 3.0)


def _kiosk(b, x: float, y: float, z: float, colour: str) -> None:
    """A little iron refreshment kiosk: counter all round, a roof like a hat,
    two tables under parasols."""
    b.box([x, y + 0.25, z], [7.0, 0.5, 7.0], LIME)
    b.box([x, y + 2.0, z], [5.2, 3.2, 5.2], colour)
    b.box([x, y + 3.75, z], [6.2, 0.35, 6.2], LIME)
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            b.box([x + sx * 2.5, y + 6.0, z + sz * 2.5], [0.3, 4.2, 0.3], colour, material="metal")
    for k, (w, h) in enumerate(((7.6, 0.5), (5.8, 0.7), (3.8, 0.8), (1.8, 0.9))):
        b.box([x, y + 8.3 + k * 0.66, z], [w, h, w], colour if k % 2 == 0 else WHITE)
    b.box([x, y + 11.1, z], [0.4, 1.0, 0.4], BRASS, material="metal")
    for k, c in enumerate((RED, LEMON, "#ff8c1f")):
        b.box([x - 1.6 + k * 1.6, y + 4.3, z], [0.9, 0.8, 0.9], c)
    _keep(x - 4.5, x + 4.5, z - 4.5, z + 4.5)


def _hilltop(b: ArenaArea) -> None:
    """The streets on the first hill: orange trees down one side, a kiosk at
    either end of the square, beds of flowers on the way down to the
    station, laid along the slope in stripes like a carpet."""
    for s in (-1.0, 1.0):
        for a in (54.0, 72.0, 102.0, 122.0):
            _planter(b, -232.4, HILL_Y, s * a, "orange" if s < 0 else "lemon", 0.92)
        _kiosk(b, -179.0, HILL_Y, s * 35.0, "#c8302a" if s < 0 else "#1f7f5a")
        for k, (x, hi) in enumerate(((-129.0, 60.0), (-118.5, 60.0), (-108.0, 46.0), (-97.5, 34.0))):
            base = _profile(x + 1.5)
            for lo, top in ((15.0, 15.0 + (hi - 21.0) / 2.0), (21.0 + (hi - 21.0) / 2.0, hi)):
                sbx(b, s, x - 1.5, x + 1.5, base - 2.0, base + 1.0, lo, top, LIME)
                _bloom(sbx(b, s, x - 1.1, x + 1.1, base + 1.0, base + 1.9, lo + 0.4, top - 0.4,
                           BLOOMS[(k * 2 + (1 if lo > 15.0 else 0) + (3 if s > 0 else 0)) % len(BLOOMS)]))
            _keep(x - 2.0, x + 2.0, *zr(s, 14.0, hi + 1.0))


def _plaques(b: ArenaArea) -> None:
    """The two hills whose plaques have no place of their own: the water's,
    beside the Water House's door, and the iron one, which was made in a
    factory and delivered."""
    _viewpoint(b, 3, -171.4, HILL_Y, -14.0, "x-")
    _viewpoint(b, 6, 119.0, FOOT_Y, -12.0, "z+")


def _upper_squares(b: ArenaArea) -> None:
    """A small square in the bend of each line at the top: a round of white
    stones, water in the middle of it, lemon trees at its corners."""
    for s in (-1.0, 1.0):
        x, a, y = 199.0, 121.0, CROWN_Y
        ripple(b, x, s * a, y, 11.0)
        b.cyl([x, y + 0.6, s * a], [8.4, 1.4, 8.4], LIME)
        b.cyl([x, y + 1.34, s * a], [7.2, 0.12, 7.2], "#3f9fd0", collide=False)
        b.cyl([x, y + 2.2, s * a], [1.3, 2.2, 1.3], LIME)
        b.cyl([x, y + 3.5, s * a], [3.6, 0.5, 3.6], LIME)
        RIGS["fountains"].append((x, y + 3.7, s * a, 2.0, 6))
        for dx in (-9.0, 9.0):
            for da in (-10.0, 10.0):
                _planter(b, x + dx, y, s * (a + da), "orange" if dx * da > 0.0 else "lemon", 0.9)
        _keep(x - 5.0, x + 5.0, *zr(s, a - 5.0, a + 5.0))


def _wheat(b: ArenaArea) -> None:
    """What the windmill has to grind: strips of wheat along the contours,
    poppies at their ends."""
    land = LAND["land"]
    for k in range(5):
        z = -196.0 - k * 8.0
        for xa, xb in ((-330.0, -312.0), (-306.0, -282.0)):
            if k == 4 and xa < -310.0:
                continue                                          # (the miller's house)
            y = land.height((xa + xb) / 2.0, z)
            _bloom(bx(b, xa, xb, y - 0.4, y + 2.0, z - 1.5, z + 1.5, ("#f2c84a", "#e8b838")[k % 2]))
            _bloom(bx(b, xb, xb + 1.6, y - 0.4, y + 1.2, z - 1.3, z + 1.3, "#e8342a"))


def _groves(b: ArenaArea) -> None:
    """The steep woods between the aqueduct and the two high hills: pines and
    cork oaks, mossy rocks -- goats on the castle's side, and on the
    convent's the nuns' beehives, painted blue."""
    land = LAND["land"]
    for s in (-1.0, 1.0):
        for k, (x, a, kind) in enumerate(((-130.0, 98.0, "cypress"), (-118.0, 104.0, "pine"), (-103.0, 97.0, "olive"), (-128.0, 120.0, "olive"),
                                          (-108.0, 122.0, "pine"), (-97.0, 112.0, "cypress"), (-132.0, 140.0, "pine"),
                                          (-116.0, 146.0, "olive"), (-100.0, 142.0, "olive"), (-126.0, 166.0, "cypress"),
                                          (-108.0, 168.0, "pine"), (-97.0, 182.0, "cypress"), (-130.0, 188.0, "olive"),
                                          (-116.0, 190.0, "pine"), (-122.0, 224.0, "pine"), (-104.0, 232.0, "olive"))):
            _tree(b, x, land.height(x, s * a) - 0.3, s * a, kind, 0.92 + 0.07 * (k % 4))
        for k, (x, a, w) in enumerate(((-124.0, 110.0, 5.0), (-104.0, 130.0, 4.0), (-121.0, 156.0, 6.0), (-103.0, 156.0, 4.4), (-112.0, 180.0, 5.0))):
            y = land.height(x, s * a)
            b.box([x, y + 0.5, s * a], [w, 3.4, w * 0.8], "#b9a98c")
            b.box([x + w * 0.2, y + 1.9, s * a], [w * 0.55, 1.4, w * 0.5], "#cdbd9e")
            b.box([x - w * 0.24, y + 2.3, s * a + 0.3], [w * 0.5, 0.3, w * 0.5], "#7fa04a")
            _keep(x - w, x + w, *zr(s, a - w, a + w))
    # the hives, two to a shelf, facing the sun
    for k in range(6):
        x, z = -127.0 + (k % 3) * 12.0, 134.0 + (k // 3) * 40.0
        y = land.height(x, z)
        b.box([x, y + 0.6, z], [3.0, 1.2, 2.4], TIMBER)
        b.box([x, y + 2.2, z], [2.4, 2.0, 2.0], ("#2f6fc4", "#3f86d8", LEMON)[k % 3])
        b.box([x, y + 3.35, z], [2.8, 0.3, 2.4], WHITE)
        b.box([x, y + 1.6, z + 1.02], [1.2, 0.24, 0.1], IRON_DARK, collide=False)
        RIGS["hives"].append((x, y + 2.4, z + 1.2))
        _keep(x - 2.0, x + 2.0, z - 2.0, z + 2.0)
    # ledges for the goats, where the ground is level along the hill
    for x, a0, a1 in ((-126.0, 126.0, 156.0), (-114.0, 128.0, 142.0), (-118.0, 158.0, 178.0), (-106.0, 102.0, 118.0), (-98.0, 148.0, 176.0)):
        RIGS["goats"].append((x, land.height(x, -a1) + 0.02, -a1, a1 - a0))


def _stall(b, x: float, y: float, z: float, out: float, colour: str, goods: Sequence[str]) -> None:
    """A market stall with its back to the quay: ``out`` is which way (in x)
    its counter faces."""
    b.box([x, y + 1.3, z], [2.6, 2.6, 7.6], TIMBER)
    b.box([x + out * 0.1, y + 2.7, z], [3.0, 0.24, 8.0], LIME)
    for sz in (-1.0, 1.0):
        for dx in (-1.5, 1.5):
            b.box([x + dx, y + 4.4, z + sz * 3.7], [0.28, 8.8, 0.28], TIMBER_DARK)
    _tiles_on(b.box([x, y + 8.9, z], [8.6, 0.22, 4.6], colour, r=[0.16, out * math.pi / 2.0, 0.0], collide=False), "sh_awn")
    for k, c in enumerate(goods):
        part = b.box([x + out * 0.15, y + 3.3, z - 2.6 + k * 2.6], [2.0, 1.0, 2.2], c)
        if c in BLOOMS:
            _bloom(part)
        b.box([x + out * 0.15, y + 2.9, z - 2.6 + k * 2.6], [2.3, 0.5, 2.4], "#c89a5a")
    _keep(x - 3.0, x + 3.0, z - 4.5, z + 4.5)


def _market(b: ArenaArea) -> None:
    """The festival market on the north quay: two rows of stalls under
    striped cloth, one with nothing on it but paper sardines."""
    y = QUAY_Y
    goods = (("#ff8c1f", LEMON, "#5fb04a"), BLOOMS[:3], ("#c98a4a", "#e8b46a", "#a86a34"), ("#8fa8c4", "#6f8cae", "#8fa8c4"),
             (COBALT, WHITE, LEMON), ("#a8283a", "#7a1830", "#3f6a34"), (BLOOMS[1], BLOOMS[4], BLOOMS[2]), ("#e8457f", "#3f86d8", "#ffd23a"))
    for k in range(4):
        z = -130.0 + k * 13.0 + (4.0 if k > 1 else 0.0)
        _stall(b, -338.0, y, z, 1.0, AWNINGS[k], goods[k])
        _stall(b, -317.0, y, z, -1.0, AWNINGS[(k + 2) % 5], goods[k + 4])
        RIGS["folk"].append((-340.4, y, z, math.pi / 2.0, ("clerk", "baker", "barman", "clerk")[k], {}))
        RIGS["folk"].append((-314.6, y, z, -math.pi / 2.0, ("barman", "clerk", "baker", "clerk")[k], {}))
        if k < 3:
            RIGS["garlands"].append(((-336.5, y + 8.8, z + 3.7), (-318.5, y + 8.8, z + 9.3)))
    for x, z, c in ((-328.0, -136.5, "#c8302a"), (-328.0, -72.0, COBALT)):
        b.box([x, y + 0.5, z], [3.4, 1.0, 3.4], LIME)
        _bloom(b.box([x, y + 1.6, z], [3.0, 1.4, 3.0], c))


def _fair(b: ArenaArea) -> None:
    """The fair in the castle's court: three striped tents, and a garden of
    herbs in knots round the well."""
    y = CROWN_Y
    for x, z, c, side in ((-46.0, -186.0, "#c8302a", "x+"), (14.0, -184.0, "#1f6fb8", "x+"), (48.0, -192.0, "#f0a22a", "x-")):
        o = 1.0 if side == "x+" else -1.0
        for dx in (-4.3, 4.3):
            for dz in (-4.3, 4.3):
                b.box([x + dx, y + 4.2, z + dz], [0.5, 8.4, 0.5], TIMBER_DARK)
        _tiles_on(b.box([x, y + 3.9, z - 4.3], [8.2, 7.8, 0.24], c), "sh_awn")
        _tiles_on(b.box([x, y + 3.9, z + 4.3], [8.2, 7.8, 0.24], c), "sh_awn")
        _tiles_on(b.box([x - o * 4.3, y + 3.9, z], [8.2, 7.8, 0.24], c, r=[0.0, math.pi / 2.0, 0.0]), "sh_awn")
        for k, w in enumerate((10.4, 7.6, 4.8, 2.2)):
            b.box([x, y + 8.7 + k * 1.1, z], [w, 1.12, w], c if k % 2 == 0 else WHITE)
        b.box([x - o * 1.4, y + 1.2, z], [2.0, 2.4, 6.0], TIMBER)
        for k, g in enumerate((LEMON, WHITE, "#5fb04a")):
            b.box([x - o * 1.4, y + 2.8, z - 1.9 + k * 1.9], [1.3, 0.8, 1.3], g)
        RIGS["flags"].append((x, y + 12.9, z, c))
        RIGS["folk"].append((x - o * 3.2, y, z, math.pi / 2.0 * o, "clerk", {}))
        _keep(x - 6.5, x + 6.5, z - 6.5, z + 6.5)
    for dx, dz, w, d in ((-6.4, 0.0, 2.0, 9.0), (6.4, 0.0, 2.0, 9.0), (0.0, -6.4, 9.0, 2.0), (0.0, 6.4, 9.0, 2.0)):
        _bloom(b.box([-20.0 + dx, y + 0.8, -172.0 + dz], [w, 1.6, d], ("#8f5ad0", "#5c9e3c")[int(dx == 0.0)]))


def _orchard(b: ArenaArea) -> None:
    """The lemon orchard on the north lawn, picking day."""
    y = CROWN_Y
    for i in range(3):
        for j in range(4):
            x, z = 270.0 + i * 11.0, -131.0 + j * 12.5
            if x < 275.0 and z > -98.0:
                continue
            _tree(b, x, LAND["land"].height(x, z), z, "lemon", 1.05 + 0.08 * ((i + j) % 3))
    y = LAND["land"].height(287.0, -112.0)
    for k, (x, z) in enumerate(((286.6, -112.2), (288.2, -113.4), (287.2, -113.0))):
        b.box([x, y + 0.6 + (1.2 if k == 2 else 0.0), z], [1.9, 1.2, 1.5], "#c89a5a")
        b.box([x, y + 1.25 + (1.2 if k == 2 else 0.0), z], [1.6, 0.3, 1.2], LEMON)


# the sardine of box and flowers on the lawn, from nose (west) to tail: one
# row of letters a hedge wide, seen best from the palace's terrace
PARTERRE = ("......gggggggg..........",
            "....ggbbbbbbbbgg......gg",
            "..ggbbwbbwbbwbbbgg..ggrg",
            ".gyybbbwbbwbbwbbbbggrrg.",
            "gykybbbbwbbwbbwbbbbrrrg.",
            ".gyywwwwwwwwwwwwwwggrrg.",
            "..ggwwlwwlwwlwwwgg..ggrg",
            "....ggwwwwwwwwgg......gg",
            "......gggggggg..........")
PARTERRE_COLOURS = {"g": "#3f7f3a", "b": "#3f5fd0", "w": "#f4f0ff", "y": "#ffd23a", "k": "#20242c", "r": "#e8344a", "l": "#8fb4ff"}


def _parterre(b: ArenaArea) -> None:
    """A garden planted in the shape of what the festival is about."""
    x0, z0, w, d = 321.0, -131.6, 2.06, 4.9
    y = LAND["land"].height(345.0, -110.0)
    bx(b, x0 - 1.4, x0 + 24.0 * w + 1.4, y, y + 0.08, z0 - 1.4, z0 + 9.0 * d + 1.4, "#ffe9c0", collide=False, studs=True)
    for j, line in enumerate(PARTERRE):
        i = 0
        while i < len(line):
            k = i
            while k + 1 < len(line) and line[k + 1] == line[i]:
                k += 1
            if line[i] != ".":
                h = 1.9 if line[i] == "g" else 1.3
                _bloom(bx(b, x0 + i * w, x0 + (k + 1) * w, y - 0.2, y + h, z0 + j * d, z0 + (j + 1) * d, PARTERRE_COLOURS[line[i]]))
            i = k + 1
    _keep(x0 - 2.0, x0 + 24.0 * w + 2.0, z0 - 2.0, z0 + 9.0 * d + 2.0)


# ---------------------------------------------------------- the little city
LITTLE = (345.0, 110.0, 1.0 / 14.5, 1.0 / 11.0)       # where its middle stands, its scale across and up


def _little_city(b: ArenaArea) -> None:
    """Seven Little Hills: the whole city again, knee high, on the south lawn
    of the crown -- every house where it really stands, and two small carts
    on its lines that run as the big ones do (the script's half).  On its own
    little crown there is, of course, a smaller one."""
    cx, cz, k, up = LITTLE
    g = LAND["land"].height(cx, cz)

    def mini(x0, x1, y0, y1, z0, z1, c, **kw):
        return bx(b, cx + x0 * k, cx + x1 * k, g + y0, g + y1, cz + z0 * k, cz + z1 * k, c, **kw)

    def lift(y):
        return 0.5 + y * up

    hx, hz = 400.0, 250.0
    bx(b, cx - hx * k - 1.2, cx + hx * k + 1.2, g - 0.3, g + 0.4, cz - hz * k - 1.2, cz + hz * k + 1.2, LIME)
    mini(-hx, -388.0, 0.3, 0.62, -hz, hz, "#3f9fe0", collide=False)
    sand, grass = "#ffdfae", "#7fbf4a"
    ground_: List[Tuple[float, float, float, float, float]] = []
    for x0, x1, a0, a1, y, c in ((-388.0, -296.0, 0.0, 186.0, 3.0, sand), (-296.0, -252.0, 22.0, 182.0, 15.0, sand),
                                 (-252.0, -132.0, 0.0, 186.0, 23.0, sand), (-388.0, -132.0, 186.0, 250.0, 23.0, grass),
                                 (-132.0, -92.0, 0.0, 90.0, 19.0, sand), (-132.0, -92.0, 90.0, 250.0, 34.0, grass),
                                 (-92.0, 128.0, 0.0, 62.0, 15.0, sand), (-92.0, 112.0, 62.0, 90.0, 23.0, sand),
                                 (-92.0, 112.0, 90.0, 118.0, 31.0, sand), (-92.0, 112.0, 118.0, 250.0, 44.0, "#f0d49a"),
                                 (128.0, 148.0, 0.0, 62.0, 17.0, sand), (112.0, 148.0, 62.0, 142.0, 22.0, sand),
                                 (148.0, 184.0, 0.0, 142.0, 31.0, sand), (112.0, 184.0, 142.0, 250.0, 46.0, grass),
                                 (184.0, 232.0, 0.0, 250.0, 44.0, sand), (232.0, 292.0, 0.0, 78.0, 51.0, grass),
                                 (232.0, 400.0, 78.0, 250.0, 46.0, grass), (292.0, 400.0, 0.0, 78.0, 60.0, sand)):
        for s in ((-1.0, 1.0) if a0 > 0.0 else (0.0,)):
            lo, hi = zr(s, a0, a1) if s else (-a1, a1)
            mini(x0, x1, 0.3, lift(y), lo, hi, c, studs=True)
            ground_.append((x0, x1, lo, hi, lift(y)))
    for x in range(6):                                                       # the mural stair, in two blues and a yellow
        mini(-296.0 + x * 7.4, -288.6 + x * 7.4, 0.3, lift(3.0 + (x + 1) * 3.2), -22.0, 22.0, (COBALT, "#bfe0f7", LEMON)[x % 3])
    # the lines, laid over the ground wherever it goes, and where along
    # them each little cart is when the big one is so far along its own
    far = cumulative(LANE_A)
    rails_ = {}
    for lane, path in LANE_OF.items():
        line = []
        for i in list(range(0, len(path) - 1, 2)) + [len(path) - 1]:
            x, z = path[i]
            line.append((x, max([lift(_profile(x))] + [t for a0, a1, c0, c1, t in ground_ if a0 <= x <= a1 and c0 <= z <= c1]) + 0.08, z, far[i]))
        for (xa, ya, za, _da), (xb, yb, zb, _db) in zip(line, line[1:]):
            run = math.hypot(xb - xa, zb - za) * k
            b.box([cx + (xa + xb) / 2.0 * k, g + (ya + yb) / 2.0, cz + (za + zb) / 2.0 * k],
                  [0.34, 0.08, math.hypot(run, yb - ya) + 0.1], SETTS_DARK,
                  r=[-math.atan2(yb - ya, run), math.atan2(xb - xa, zb - za) + 0.002, 0.0], collide=False)
        rails_[lane] = [[round(v, 3) for v in b.at(cx + x * k, g + y, cz + z * k)] + [round(d, 2)] for x, y, z, d in line]
    b.extra["little"] = rails_
    for x0, x1, z0, z1, base, top, wall_c, roof_c in RIGS["houses"]:
        if x0 > 232.0 and abs(z0) > 78.0:
            continue
        mini(x0 + 0.8, x1 - 0.8, lift(base) - 0.3, lift(top), z0 + 0.8, z1 - 0.8, wall_c)
        mini(x0 - 0.2, x1 + 0.2, lift(top), lift(top) + 0.34, z0 - 0.2, z1 + 0.2, roof_c)
    _little_landmarks(mini, lift)
    # its sign, and its own little one
    sz = cz + 22.0
    for x in (cx - 4.2, cx + 4.2):
        b.box([x, g + 2.0, sz], [0.5, 4.4, 0.5], TIMBER)
    b.box([cx, g + 4.6, sz], [10.0, 3.0, 0.5], COBALT)
    for side, at in (("z+", sz + 0.25), ("z-", sz - 0.25)):
        face(b, side, at, cx, g + 4.7, 9.4, 1.3, sign_decal("SEVEN LITTLE HILLS", COBALT, "#ffffff", 7.2), COBALT)
        face(b, side, at, cx, g + 3.3, 9.4, 1.1, sign_decal("DO NOT SIT ON THE CASTLE", COBALT, "#ffe27a", 8.5), COBALT)
    RIGS["little"] = (cx, g, cz, k, up)
    _keep(cx - 30.0, cx + 30.0, cz - 20.0, cz + 23.0)


def _little_landmarks(mini, lift) -> None:
    """What makes the little city this one: the aqueduct, the Water House,
    the station's glass, the iron lift, the castle, the convent, the palace
    and the crown."""
    for s in (-1.0, 1.0):
        for a in range(30, 250, 36):
            mini(-149.0, -140.0, lift(20.0), lift(41.0), *zr(s, a, a + 12.0), LIME)
        mini(-151.0, -138.0, lift(41.0), lift(46.0), *zr(s, 22.0, 250.0), LIME)
    mini(-168.0, -120.0, lift(20.0), lift(55.0), -22.0, 22.0, WHITE)
    mini(-171.0, -117.0, lift(55.0), lift(61.0), -25.0, 25.0, TERRA)
    mini(-62.0, 62.0, lift(15.0), lift(30.0), -34.0, 34.0, "#f7d98a")
    mini(-56.0, 56.0, lift(30.0), lift(41.0), -24.0, 24.0, "#9fd8f2")
    mini(90.0, 106.0, lift(15.0), lift(56.0), -8.0, 8.0, IRON)
    mini(84.0, 112.0, lift(56.0), lift(60.0), -14.0, 14.0, IRON)
    for s in (-1.0, 1.0):
        mini(95.0, 101.0, lift(43.0), lift(47.0), *zr(s, 14.0, 142.0), IRON)
    stone = "#d9bd8e"
    for x0, x1, z0, z1, top in ((-64.0, 64.0, -147.0, -139.0, 56.0), (-64.0, 64.0, -241.0, -233.0, 56.0), (-66.0, -56.0, -238.0, -142.0, 56.0),
                                (56.0, 66.0, -238.0, -142.0, 56.0), (-16.0, 16.0, -224.0, -198.0, 66.0)):
        mini(x0, x1, lift(43.0), lift(top), z0, z1, stone)
    for x in (-60.0, 60.0):
        for z in (-234.0, -146.0):
            mini(x - 10.0, x + 10.0, lift(43.0), lift(62.0), z - 10.0, z + 10.0, stone)
    for x in (-19.0, 19.0):
        mini(x - 4.0, x + 4.0, lift(43.0), lift(66.0), 150.0, 232.0, "#f1e4c8")
    mini(-34.0, -18.0, lift(43.0), lift(80.0), 148.0, 164.0, "#f1e4c8")
    mini(34.0, 82.0, lift(44.0), lift(44.0) + 0.1, 158.0, 216.0, "#c9663a", collide=False)
    mini(376.0, 400.0, lift(59.0), lift(86.0), -74.0, 74.0, PINK)
    mini(374.0, 400.0, lift(86.0), lift(92.0), -76.0, 76.0, "#3a8f8a")
    mini(324.0, 344.0, lift(59.0), lift(70.0), -10.0, 10.0, WHITE)
    mini(322.0, 346.0, lift(70.0), lift(80.0), -12.0, 12.0, BRASS, material="metal")
    mini(-380.0, -364.0, lift(20.0), lift(62.0), 218.0, 234.0, RED)
    mini(-354.0, -338.0, lift(20.0), lift(42.0), -236.0, -220.0, WHITE)
    mini(-352.0, -340.0, lift(3.0), lift(28.0), -6.0, 6.0, BRASS, material="metal")
    mini(-381.0, -346.0, lift(3.0), lift(17.0), -106.0, -70.0, "#d98a5c")
    mini(-380.0, -328.0, lift(3.0), lift(20.0), 62.0, 108.0, TEAL)
    # a smaller one, where this one stands
    x, z, _k, _up = LITTLE
    mini(x - 29.0, x + 29.0, lift(45.0), lift(48.0), z - 18.0, z + 18.0, LIME)
    for q, c in enumerate(("#ffdfae", TERRA, "#ffdfae", TERRA, "#7fbf4a")):
        mini(x - 24.0 + q * 10.0, x - 16.0 + q * 10.0, lift(48.0), lift(51.0 + q * 3.0), z - 13.0, z + 13.0, c)


def _lawns(b: ArenaArea) -> None:
    """The lawns either side of the crown: lemons and the flower sardine on
    the north, the city's mowers and the little city on the south."""
    _orchard(b)
    _parterre(b)
    _little_city(b)
    g = LAND["land"].height(283.0, 112.0)
    b.box([271.0, g + 2.0, 134.0], [0.5, 4.0, 0.5], TIMBER)
    b.box([279.0, g + 2.0, 134.0], [0.5, 4.0, 0.5], TIMBER)
    b.box([275.0, g + 4.0, 134.0], [9.4, 2.6, 0.5], "#2f7f4a")
    for side, at in (("z+", 134.25), ("z-", 133.75)):
        face(b, side, at, 275.0, g + 4.0, 9.0, 1.2, sign_decal("CITY LAWNMOWERS", "#2f7f4a", "#ffffff", 7.5), "#2f7f4a")
        face(b, side, at, 275.0, g + 2.8, 9.0, 1.1, sign_decal("PLEASE DO NOT FEED THEM", "#2f7f4a", "#ffe27a", 8.2), "#2f7f4a")
    RIGS["sheep"] = (281.0, g, 114.0, 12.0, 15.0)


# ================================================================= the crown
def _hedge(b, x0, x1, z0, z1, y, h: float = 1.8, c: str = "#3f8a3a") -> None:
    bx(b, x0, x1, y - 0.3, y + h, z0, z1, c, studs=True)




def _bed(b, x0, x1, z0, z1, y, bloom: str) -> None:
    """A flower bed in a clipped border."""
    _hedge(b, x0, x1, z0, z0 + 0.8, y, 1.3)
    _hedge(b, x0, x1, z1 - 0.8, z1, y, 1.3)
    _hedge(b, x0, x0 + 0.8, z0 + 0.8, z1 - 0.8, y, 1.3)
    _hedge(b, x1 - 0.8, x1, z0 + 0.8, z1 - 0.8, y, 1.3)
    bx(b, x0 + 0.8, x1 - 0.8, y - 0.2, y + 0.9, z0 + 0.8, z1 - 0.8, bloom, studs=True)


def _crown(b: ArenaArea, rng: random.Random) -> None:
    """The seventh hill.  The belvedere at its edge, where the bridge comes
    in over the roofs; the royal garden climbing behind it in terraces, with
    a stair of water down the middle; and at the top the square with the
    crown itself, gold on a tiled fountain, slowly turning, before the pink
    palace."""
    y = CROWN_Y
    # ---- the belvedere
    paving(b, 185.0, 207.0, -58.0, 58.0, y, "sh_wave", 11.0)
    for lo, hi in ((-58.0, -5.0), (5.0, 58.0)):
        balustrade(b, 184.6, lo, 184.6, hi, y, every=7.6)
    for s in (-1.0, 1.0):
        # a pergola with bougainvillea over a row of tables
        for k in range(4):
            for px in (192.0, 201.0):
                b.box([px, y + 4.4, s * (18.0 + k * 10.6)], [0.9, 8.8, 0.9], WHITE)
            b.box([196.5, y + 9.0, s * (18.0 + k * 10.6)], [12.0, 0.6, 0.6], TIMBER)
        for px in (192.0, 201.0):
            sbx(b, s, px - 0.35, px + 0.35, y + 8.2, y + 8.7, 15.0, 53.0, TIMBER)
        for k in range(8):
            b.sphere([192.5 + (k * 37 % 9), y + 9.8, s * (18.0 + k * 4.6)], [5.6, 1.8, 5.6],
                     ("#e0379a", "#f05ab4", "#c42a86")[k % 3], collide=False)
        for k in range(3):
            _table(b, 196.6, y, s * (23.3 + k * 10.6), chairs=2)
            RIGS["folk"].append((196.6, y, s * (23.3 + k * 10.6), 0.0, "cafe", {}))
        b.cyl([187.6, y + 1.7, s * 11.0], [0.7, 3.4, 0.7], IRON_DARK, material="metal")
        b.box([187.2, y + 3.9, s * 11.0], [3.2, 0.9, 0.9], BRASS, material="metal")
        RIGS["folk"].append((189.8, y, s * 11.0, -math.pi / 2.0, "gazer", {}))
        # the kiosk
        b.box([204.0, y + 3.0, s * 11.0], [5.0, 6.0, 5.0], IRON, material="metal")
        face(b, "x-", 201.5, s * 11.0, y + 2.2, 4.4, 3.2, "sh_shop1" if s < 0 else "sh_w4", WHITE)
        _hip(b, 201.5, 206.5, s * 11.0 - 2.5, s * 11.0 + 2.5, y + 6.0, RED if s < 0 else COBALT, 2, 1.4, "x", rise=1.0)
        b.mark("perch", 188.0, y + 0.2, s * 30.0)
    _keep(183.0, 209.0, -60.0, 60.0)
    # ---- the garden's terraces: walls, stairs, the stair of water, beds and trees
    levels = [CROWN_Y, 48.0, 52.0, 56.0, PALACE_Y]
    edges = [232.0, 252.0, 272.0, 292.0]
    for k, x in enumerate(edges):
        lo, hi = levels[k], levels[k + 1]
        for s in (-1.0, 1.0):
            z = lambda a0, a1: zr(s, a0, a1)                                # noqa: E731
            retaining(b, "x-", x, *z(14.0, 78.0), lo, hi, tile=("sh_az9", "sh_az5", "sh_az9", "sh_az1")[k], every=10.6)
            steps(b, "x", x - 8.0, x, *z(6.0, 14.0), lo, hi, LIME, fill=0.0)
            rail_walls(b, "x", x - 8.0, x, (s * 13.6,), lo, hi, WHITE, h=2.4, t=0.8, every=4.0, foot=1.0)
            for a in (24.6, 45.8):
                pot(b, x + 0.9, hi + 0.5, s * a, BLOOMS[(k + int(a)) % 5], 1.3)
    for x0, y0 in ((224.0, 44.0), (244.0, 48.0), (264.0, 52.0), (284.0, 56.0)):
        for k in range(2):
            xa, xb, yy = x0 + k * 4.0, x0 + (k + 1) * 4.0, y0 + k * 2.0
            bx(b, xa, xb, 0.0, yy + 0.5, -4.6, 4.6, "#8fd0e4")
            bx(b, xa, xa + 0.6, yy + 0.5, yy + 1.4, -4.6, 4.6, LIME)
            bx(b, xa + 0.6, xb, yy + 0.9, yy + 1.2, -4.6, 4.6, POOL, collide=False, material="glass", alpha=0.7)
            bx(b, xb - 0.5, xb - 0.1, yy + 1.1, yy + 3.2, -4.0, 4.0, "#d8f4ff", collide=False, material="glass", alpha=0.55)
            for s in (-1.0, 1.0):
                sbx(b, s, xa, xb, 0.0, yy + 2.9, 4.6, 6.0, WHITE)
        RIGS["cascade"].append((x0, y0, 0.0))
    for x0, x1, yy in ((232.0, 244.0, 48.0), (252.0, 264.0, 52.0), (272.0, 284.0, 56.0), (292.0, 296.0, 60.0)):
        bx(b, x0, x1, 0.0, yy + 0.1, -6.0, 6.0, LIME)
        bx(b, x0, x1, yy + 0.1, yy + 1.2, -6.0, -5.0, LIME)
        bx(b, x0, x1, yy + 0.1, yy + 1.2, 5.0, 6.0, LIME)
        part = bx(b, x0, x1, yy + 0.12, yy + 0.2, -5.0, 5.0, "#3f9fd0", collide=False, decal="sh_az5")
        part["dw"] = 1
        bx(b, x0, x1, yy + 0.6, yy + 0.9, -5.0, 5.0, POOL, collide=False, material="glass", alpha=0.6)
        if x1 - x0 > 6.0:
            for s in (-1.0, 1.0):
                RIGS["fountains"].append(((x0 + x1) / 2.0, yy + 0.9, s * 2.4, 1.5, 4))
    bx(b, 296.0, 297.0, 59.7, 61.2, -6.0, 6.0, LIME)
    for s in (-1.0, 1.0):
        z = lambda a0, a1: zr(s, a0, a1)                                    # noqa: E731
        for k, (xa, xb, yy) in enumerate(((235.0, 243.0, 48.0), (255.0, 263.0, 52.0), (275.0, 283.0, 56.0))):
            _bed(b, xa, xb, *z(18.0, 34.0), yy, BLOOMS[(k + (1 if s > 0 else 0)) % 5])
            _bed(b, xa, xb, *z(56.0, 72.0), yy, BLOOMS[(k + 3) % 5])
            paving(b, xa - 2.0, xb + 1.0, *z(40.0, 50.0), yy, "sh_cal2", 10.0)
            RIGS["sprinklers"].append(((xa + xb) / 2.0, yy, s * 37.0))
        _topiary(b, 239.0, 48.0, s * 45.0, "rooster" if s < 0 else "tram")
        _topiary(b, 279.0, 56.0, s * 45.0, "tram" if s < 0 else "rooster")
        for x, a, yy in ((259.0, 45.0, 52.0), (248.6, 68.0, 48.0), (286.6, 24.0, 56.0)):
            _tree(b, x, yy, s * a, "jacaranda", 1.1)
        for x, a in ((213.0, 26.0), (213.0, 48.0)):
            _tree(b, x, y, s * a, "orange", 1.35)
        lamp(b, 216.0, y, s * 17.0, 7.4, arms=2)
        # the garden's side walls, and the broad stairs from the upper stations
        for x0, x1, yy in ((232.0, 252.0, 48.0), (252.0, 272.0, 52.0), (272.0, 292.0, 56.0), (292.0, 300.0, 60.0), (316.0, 376.0, 60.0)):
            low = _profile((x0 + x1) / 2.0) if x1 > 250.0 else CROWN_Y
            retaining(b, "z-" if s < 0 else "z+", s * 78.0, x0, x1, low - 0.4, yy, tile="sh_az6" if s > 0 else "sh_az1", every=10.0)
            balustrade(b, x0 + 1.0, s * 77.3, x1 - 1.0, s * 77.3, yy, every=9.0)
        steps(b, "z", s * 106.0, s * 78.0, 300.0, 316.0, _profile(308.0) - 0.4, PALACE_Y, LIME, fill=0.0)
        for x in (300.5, 315.5):
            rail_walls(b, "z", s * 106.0, s * 78.0, (x,), END_Y - 0.4, PALACE_Y, WHITE, h=2.4, t=1.0, every=4.0, foot=1.2)
        _keep(298.0, 318.0, *z(76.0, 110.0))
    _keep(210.0, 376.0, -80.0, 80.0)
    # ---- the square and the crown
    qx, qy = 334.0, PALACE_Y
    paving(b, qx - 33.0, qx + 33.0, -33.0, 33.0, qy, "sh_wave", 11.0)
    b.cyl([qx, qy + 0.5, 0.0], [28.0, 1.4, 28.0], LIME)
    b.box([qx, qy + 1.8, 0.0], [17.0, 2.0, 17.0], LIME)
    b.box([qx, qy + 2.9, 0.0], [15.6, 0.2, 15.6], "#3f9fd0")
    b.box([qx, qy + 4.8, 0.0], [10.0, 4.4, 10.0], WHITE)
    for side in ("x-", "x+", "z-", "z+"):
        o = FACE_OUT[side]
        face(b, side, (qx if side[0] == "x" else 0.0) + (o[0] + o[1]) * 5.0, 0.0 if side[0] == "x" else qx, qy + 3.0, 9.6, 3.8, "sh_azb",
             WHITE)
    b.box([qx, qy + 7.3, 0.0], [11.4, 0.6, 11.4], LIME)
    b.cyl([qx, qy + 10.2, 0.0], [4.4, 5.6, 4.4], LIME)
    b.box([qx, qy + 13.3, 0.0], [7.0, 0.8, 7.0], LIME)
    RIGS["crown"] = (qx, qy + 13.7, 0.0)
    RIGS["fountains"].append((qx, qy + 3.0, 0.0, 6.6, 12))
    for k in range(8):
        a = (k + 0.5) * TAU / 8.0
        pot(b, qx + math.cos(a) * 22.0, qy, math.sin(a) * 22.0, BLOOMS[k % 5], 1.6)
    for s in (-1.0, 1.0):
        for x in (310.0, 334.0, 358.0):
            b.box([x, qy + 0.4, s * 56.0], [5.0, 0.8, 5.0], LIME)
            _tree(b, x, qy + 0.6, s * 56.0, "jacaranda", 1.25)
        for x in (322.0, 346.0):
            lamp(b, x, qy, s * 44.0, 8.4, arms=2)
            b.box([x, qy + 1.1, s * 62.0], [7.0, 0.4, 2.0], LIME)
            b.box([x, qy + 0.45, s * 62.0], [5.6, 0.9, 1.5], LIME_DARK)
        b.mark("perch", 300.0, qy + 0.2, s * 74.0)
    _viewpoint(b, 7, 366.0, qy, 40.0, "z-")
    _palace(b)


def _topiary(b, x, y, z, what: str) -> None:
    """Something clipped out of a hedge."""
    g, d = "#3f8a3a", "#2f7232"
    b.box([x, y + 0.8, z], [9.0, 1.6, 5.0], LIME)
    b.box([x, y + 1.7, z], [8.4, 0.3, 4.4], SOIL)
    if what == "rooster":
        b.box([x, y + 4.6, z], [5.0, 3.4, 2.6], g, studs=True)
        b.box([x - 2.4, y + 7.2, z], [2.0, 3.4, 2.0], g, studs=True)
        b.box([x - 2.6, y + 9.7, z], [2.4, 2.0, 1.8], g, studs=True)
        b.box([x - 2.4, y + 11.1, z], [1.8, 0.9, 0.7], d)
        b.box([x - 4.1, y + 9.4, z], [0.8, 0.6, 0.7], d)
        for k in range(3):
            b.box([x + 2.9 + k * 0.7, y + 5.8 + k * 1.2, z], [1.2, 3.8, 1.8 - k * 0.3], g if k % 2 == 0 else d)
        for q in (-0.7, 0.7):
            b.box([x, y + 2.35, z + q], [0.7, 1.2, 0.6], d)
    else:
        b.box([x, y + 4.2, z], [8.0, 4.0, 3.4], g, studs=True)
        b.box([x, y + 6.5, z], [7.0, 0.7, 3.0], d)
        for k in range(4):
            for q in (-1.76, 1.76):
                b.box([x - 2.7 + k * 1.8, y + 5.0, z + q], [1.1, 1.3, 0.1], d, collide=False)
        for k in (-2.4, 2.4):
            b.box([x + k, y + 2.1, z], [1.6, 0.6, 3.6], d)
        b.box([x + 0.6, y + 7.7, z], [0.4, 1.8, 0.4], d)
    _keep(x - 6.0, x + 6.0, z - 4.0, z + 4.0)


def _palace(b: ArenaArea) -> None:
    """The pink palace that closes the top of the square: an arcade to walk
    through along its front, tall windows, urns on the roof, a dome."""
    pink, y = "#f7b7a8", PALACE_Y
    x0, xw, x1 = 376.0, 386.0, 400.0
    half = 77.0
    n = 14
    pitch = 2.0 * half / n
    for k in range(n + 1):
        z = -half + k * pitch
        lo, hi = max(-half, z - 1.5), min(half, z + 1.5)
        bx(b, x0, x0 + 2.4, y - 1.0, y + 12.0, lo, hi, pink)
        bx(b, x0 - 0.5, x0, y - 0.6, y + 27.0, max(-half, z - 0.7), min(half, z + 0.7), WHITE)
    for k in range(n):
        lo, hi = -half + k * pitch + 1.5, -half + (k + 1) * pitch - 1.5
        arch(b, "z", x0, x0 + 2.4, lo, hi, y + 6.4, y + 12.0, pink, cols=6)
        face(b, "x-", x0, (lo + hi) / 2.0, y + 15.0, 3.6, 7.4, "sh_w8", LIME, out=0.14)
        _on(b, "x-", x0, (lo + hi) / 2.0 - 2.2, (lo + hi) / 2.0 + 2.2, y + 22.6, y + 23.2, 0.0, 0.6, WHITE)
        if k % 2 == 0:
            face(b, "x-", xw, (lo + hi) / 2.0, y + 0.2, 4.0, 7.6, "sh_d%d" % (1 + k % 4), LIME)
        else:
            tiled(b, "x-", xw, lo, hi, y + 1.0, y + 9.0, "sh_az5", 4.0)
        if k % 3 == 1:
            b.box([x0 + 6.0, y + 10.9, (lo + hi) / 2.0], [1.0, 1.2, 1.0], "#ffe9a8", material="neon", collide=False)
            b.box([x0 + 6.0, y + 11.75, (lo + hi) / 2.0], [0.2, 0.5, 0.2], IRON_DARK, collide=False)
    bx(b, x0, x1 + 0.1, y + 12.06, y + 27.0, -half, half, pink)
    bx(b, xw, x1, y - 1.0, y + 12.0, -half, half, "#fff0dc")
    bx(b, x0 - 0.8, x1, y + 12.0, y + 13.0, -half - 0.4, half + 0.4, WHITE)
    bx(b, x0 - 1.0, x1, y + 26.6, y + 28.0, -half - 0.6, half + 0.6, WHITE)
    for k in range(0, n + 1, 2):
        z = -half + k * pitch
        b.box([x0 + 1.4, y + 29.0, max(-half + 1.0, min(half - 1.0, z))], [1.8, 2.0, 1.8], WHITE)
        b.sphere([x0 + 1.4, y + 30.6, max(-half + 1.0, min(half - 1.0, z))], [2.2, 2.0, 2.2], TERRA)
    # the middle: a pediment, the dome
    bx(b, x0 - 1.4, x1, y + 28.0, y + 36.0, -18.0, 18.0, WHITE)
    tiled(b, "x-", x0 - 1.4, -16.0, 16.0, y + 28.8, y + 35.2, "sh_az1", 6.4)
    bx(b, x0 - 2.2, x1, y + 36.0, y + 37.0, -19.0, 19.0, LIME)
    b.cyl([391.0, y + 40.0, 0.0], [16.0, 6.0, 16.0], WHITE)
    b.sphere([391.0, y + 44.0, 0.0], [17.0, 17.0, 17.0], "#2f8f86")
    b.cyl([391.0, y + 55.0, 0.0], [2.6, 6.0, 2.6], WHITE)
    b.cyl([391.0, y + 60.0, 0.0], [0.5, 6.0, 0.5], BRASS, material="metal")
    RIGS["flags"].append((391.0, y + 62.0, 0.0, "arms"))
    _keep(372.0, 400.0, -half - 2.0, half + 2.0)


def _glasshouse(b: ArenaArea) -> None:
    """The glasshouse on the north ridge: white iron and glass, palms and a
    banana inside, steam on the panes, a pond with lilies."""
    x0, x1, z0, z1 = 262.0, 310.0, -240.0, -206.0
    y = LAND["land"].height(286.0, -220.0)
    h = 12.0
    slab(b, rect(x0, x1, z0, z1), y + 0.5, 1.0, "#e9d3a6", studs=True)
    for k in range(9):
        x = x0 + 0.6 + k * (x1 - x0 - 1.2) / 8.0
        for z in (z0 + 0.4, z1 - 0.4):
            b.box([x, y + 0.5 + h / 2.0, z], [0.8, h, 0.8], WHITE, material="metal")
        for s in (-1.0, 1.0):
            b.box([x, y + h + 4.4, (z0 + z1) / 2.0 + s * 8.6], [0.6, 0.6, 18.6], WHITE, r=[s * 0.42, 0.0, 0.0], collide=False,
                  material="metal")
    for z, door in ((z0 + 0.4, False), (z1 - 0.4, True)):
        for k in range(8):
            xa = x0 + 1.0 + k * (x1 - x0 - 1.2) / 8.0
            xb = xa + (x1 - x0 - 1.2) / 8.0 - 0.8
            if door and k in (3, 4):
                bx(b, xa, xb, y + 9.5, y + h + 0.5, z - 0.12, z + 0.12, "#cfeefa", material="glass", alpha=0.4)
                continue
            bx(b, xa, xb, y + 0.5, y + h + 0.5, z - 0.12, z + 0.12, "#cfeefa", material="glass", alpha=0.35)
    for x, side in ((x0 + 0.4, "x-"), (x1 - 0.4, "x+")):
        bx(b, x - 0.12, x + 0.12, y + 0.5, y + h + 0.5, z0 + 0.8, -228.0, "#cfeefa", material="glass", alpha=0.35)
        bx(b, x - 0.12, x + 0.12, y + 0.5, y + h + 0.5, -218.0, z1 - 0.8, "#cfeefa", material="glass", alpha=0.35)
        bx(b, x - 0.12, x + 0.12, y + 9.5, y + h + 0.5, -228.0, -218.0, "#cfeefa", material="glass", alpha=0.35)
        for z in (-228.0, -218.0):
            b.box([x, y + 0.5 + h / 2.0, z], [0.8, h, 0.8], WHITE, material="metal")
    for z in (z0 + 0.4, z1 - 0.4):
        bx(b, x0, x1, y + h + 0.5, y + h + 1.1, z - 0.4, z + 0.4, WHITE)
    for s in (-1.0, 1.0):
        b.box([(x0 + x1) / 2.0, y + h + 4.6, (z0 + z1) / 2.0 + s * 8.6], [x1 - x0, 0.14, 18.4], "#cfeefa", r=[s * 0.42, 0.0, 0.0],
              collide=False, material="glass", alpha=0.35)
    b.box([(x0 + x1) / 2.0, y + h + 8.6, (z0 + z1) / 2.0], [x1 - x0, 0.7, 1.2], WHITE, r=[0.0, 0.002, 0.0], collide=False)
    for tx, tz in ((272.0, -233.0), (300.0, -232.0), (271.0, -213.0), (301.0, -214.0)):
        _tree(b, tx, y + 0.5, tz, "palm", 0.95)
    b.box([286.0, y + 1.0, -223.0], [14.0, 1.0, 9.0], LIME)
    b.box([286.0, y + 1.55, -223.0], [12.6, 0.2, 7.6], POOL, collide=False)
    for k in range(5):
        b.cyl([281.0 + k * 2.4, y + 1.7, -224.5 + (k % 3) * 1.6], [2.0, 0.1, 2.0], "#3f9a4a", collide=False)
    RIGS["steam"].append((286.0, y + 2.0, -223.0))
    _keep(x0 - 3.0, x1 + 3.0, z0 - 3.0, z1 + 5.0)


def _tileworks(b: ArenaArea) -> None:
    """The tile works on the south ridge: two bottle kilns, sheds, stacks of
    crates ready to go -- and out in front the works' own show wall, every
    tile on it perfect (nearly)."""
    land = LAND["land"]
    for k, (x, z) in enumerate(((272.0, 226.0), (296.0, 230.0))):
        y = land.height(x, z)
        for j, (w, h) in enumerate(((15.0, 7.0), (13.0, 6.0), (10.0, 5.0), (7.0, 5.0), (4.6, 6.0))):
            base = y - 0.4 + sum((7.0, 6.0, 5.0, 5.0, 6.0)[:j])
            b.cyl([x, base + h / 2.0, z], [w, h, w], ("#c4623a", "#b8562e")[(j + k) % 2])
        face(b, "z-", z - 7.0, x, y + 0.2, 4.0, 5.0, "sh_kiln", "#5a2a1a", out=0.75)
        RIGS["smoke"].append((x, y + 29.0, z))
        _keep(x - 9.0, x + 9.0, z - 9.0, z + 9.0)
    # the show wall
    y = land.height(284.0, 200.0)
    b.box([284.0, y + 5.4, 206.0], [34.0, 11.4, 1.4], WHITE)
    b.box([284.0, y + 11.4, 206.0], [35.0, 0.8, 2.2], LIME)
    for side, at in (("z-", 205.3), ("z+", 206.7)):
        for i in range(6):
            for j in range(2):
                odd = side == "z-" and i == 4 and j == 0
                face(b, side, at, 284.0 - 13.3 + i * 5.32, y + 0.4 + j * 5.1, 5.32, 5.1, "sh_azbx" if odd else "sh_azb", WHITE, out=0.05,
                     t=0.1)
    b.box([304.4, y + 2.6, 205.6], [5.2, 2.6, 0.5], NAVY)
    face(b, "z-", 205.35, 304.4, y + 1.5, 5.0, 2.2, sign_decal("NOT ONE CROOKED", NAVY, "#ffffff", 2.3), NAVY)
    b.box([304.4, y + 0.7, 205.6], [0.6, 1.4, 0.4], IRON_DARK)
    _keep(264.0, 308.0, 198.0, 210.0)
    for k in range(6):
        x, z = 256.0 + (k % 3) * 3.8, 214.0 + (k // 3) * 3.8
        b.box([x, land.height(x, z) + 1.4, z], [3.4, 3.0, 3.4], "#c89a5a", studs=True)
    _keep(253.0, 267.0, 211.0, 221.0)


def _ridges(b: ArenaArea, rng: random.Random) -> None:
    """The high ground between the two great hills and the crown: vines on
    the south side, the bandstand and its park on the north."""
    land = LAND["land"]
    y = CROWN_Y
    # the bandstand, a round roof on eight posts
    x, z = 160.0, -206.0
    y = land.height(x, z)
    b.cyl([x, y + 0.7, z], [18.0, 1.6, 18.0], LIME)
    for k in range(8):
        a = (k + 0.5) * TAU / 8.0
        b.cyl([x + math.cos(a) * 6.8, y + 6.0, z + math.sin(a) * 6.8], [0.6, 9.0, 0.6], IRON, material="metal")
    b.cone([x, y + 12.6, z], [20.0, 4.4, 20.0], RED)
    b.cyl([x, y + 10.4, z], [19.0, 0.6, 19.0], WHITE)
    b.sphere([x, y + 15.2, z], [1.4, 1.4, 1.4], BRASS, material="metal")
    RIGS["band"] = (x, y + 1.5, z)
    _keep(x - 12.0, x + 12.0, z - 12.0, z + 12.0)
    for k, (tx, tz, kind) in enumerate(((126.0, -186.0, "jacaranda"), (128.0, -224.0, "pine"), (150.0, -232.0, "jacaranda"),
                                         (184.0, -224.0, "jacaranda"), (196.0, -190.0, "pine"), (214.0, -212.0, "jacaranda"),
                                         (236.0, -228.0, "cypress"), (244.0, -204.0, "cypress"), (148.0, -176.0, "olive"),
                                         (178.0, -178.0, "olive"))):
        _tree(b, tx, land.height(tx, tz), tz, kind, 1.05 + 0.08 * (k % 3))
    for k in range(4):
        a = k * TAU / 4.0 + 0.4
        px, pz = x + math.cos(a) * 15.5, z + math.sin(a) * 15.5
        along = abs(math.cos(a)) > 0.7
        size = [2.0, 0.4, 7.0] if along else [7.0, 0.4, 2.0]
        b.box([px, y + 1.2, pz], size, TIMBER)
        b.box([px, y + 0.5, pz], [size[0] * 0.8, 1.0, size[2] * 0.8], IRON_DARK)
        _keep(px - 4.0, px + 4.0, pz - 4.0, pz + 4.0)
    # the vines: rows on wires, a wine press, a scarecrow in a festival hat
    for k in range(6):
        vz = 170.0 + k * 14.0
        for q in range(3):
            xa = 124.0 + q * 32.0
            y = land.height(xa + 4.0, vz)
            bx(b, xa, xa + 26.0, y + 0.0, y + 4.2, vz - 0.8, vz + 0.8, ("#5c9e3c", "#6fae46")[(k + q) % 2], studs=True)
            for e in (xa - 0.5, xa + 26.5):
                b.box([e, y + 2.4, vz], [0.5, 5.2, 0.5], TIMBER)
            for g in range(4):
                b.box([xa + 3.0 + g * 6.4, y + 2.2, vz - 0.95], [1.0, 1.3, 0.3], "#6a2a7a", collide=False)
    _keep(120.0, 222.0, 172.0, 238.0)
    RIGS["scarecrow"] = (172.0, land.height(172.0, 177.0), 177.0)
    y = land.height(230.0, 208.0)
    b.cyl([230.0, y + 1.4, 208.0], [7.0, 2.8, 7.0], TIMBER)
    b.box([230.0, y + 5.0, 208.0], [0.8, 6.0, 0.8], IRON_DARK, material="metal")
    b.box([230.0, y + 7.8, 208.0], [8.0, 0.6, 0.6], TIMBER_DARK)
    _keep(224.0, 236.0, 202.0, 214.0)


# ================================================================ furniture
LEVERS = {"a": ((0.335, 1.0), (0.875, -1.0)), "b": ((0.335, -1.0), (0.875, 1.0))}
COAL = ((-196.0, -40.0, HILL_Y), (-196.0, 40.0, HILL_Y), (78.0, -40.0, BAIXA_Y), (78.0, 40.0, BAIXA_Y),
        (262.0, -92.0, CROWN_Y), (262.0, 92.0, CROWN_Y))


def _furniture(b: ArenaArea, rng: random.Random) -> None:
    """The brake levers, the coal for the carts, lamps, benches, pots of
    geraniums, the lines of washing across the streets."""
    land = LAND["land"]
    for lane, rows in LEVERS.items():
        path = LANE_OF[lane]
        for index, (f, side) in enumerate(rows):
            x, z, _yaw = beside(path, TOTAL * f, side * 6.5)
            lever(b, lane, path, f, side, index, base=land.height(x, z), plate=False)
            _keep(x - 4.0, x + 4.0, z - 4.0, z + 4.0)
    for x, z, _y in COAL:
        rails.coal_heap(b, x, z, rng, base=land.height(x, z))
        _keep(x - 5.0, x + 5.0, z - 5.0, z + 5.0)
    # the pavements: a drop's rings before the Water House, paw marks up the Cat Street, stars along the others
    ripple(b, -198.0, 0.0, HILL_Y, 22.0)
    paving(b, -266.0, -258.0, -132.0, -48.0, TERRACE_Y, "sh_cal6", 8.0)
    for a in (54.0, 70.0, 88.0, 106.0, 124.0):
        paving(b, -266.0, -258.0, a - 4.0, a + 4.0, TERRACE_Y, "sh_cal2", 8.0)
    for s in (-1.0, 1.0):
        for a in (60.0, 84.0, 108.0):
            paving(b, -229.0, -221.0, *zr(s, a - 4.0, a + 4.0), HILL_Y, "sh_cal2", 8.0)
    for s in (-1.0, 1.0):
        # the square before the Water House, the streets on the hilltop
        for x, a in ((-228.0, 12.0), (-228.0, 40.0), (-200.0, 12.0), (-184.0, 40.0), (-214.0, 58.0)):
            lamp(b, x, HILL_Y, s * a, 7.6, arms=2)
        for x in (-220.0, -208.0):
            b.box([x, HILL_Y + 1.1, s * 33.0], [7.0, 0.4, 2.0], LIME)
            b.box([x, HILL_Y + 0.45, s * 33.0], [5.6, 0.9, 1.5], LIME_DARK)
        for x in (-262.0,):
            for a in (56.0, 78.0, 104.0, 126.0):
                lamp(b, x - 6.0, TERRACE_Y, s * a, 7.0)
        # washing across the Cat Street and the tram street, high up
        for a in (64.0, 72.0, 104.0, 118.0):
            RIGS["washing"].append(((-252.3, TERRACE_Y + 12.4, s * a), (-271.6, TERRACE_Y + 11.0, s * (a + 1.0))))
            b.box([-271.8, TERRACE_Y + 5.6, s * (a + 1.0)], [0.5, 11.2, 0.5], TIMBER_DARK)
        for x in (100.0, 116.0):
            lamp(b, x, land.height(x, s * 22.0), s * 22.0)
        for a in (20.0, 34.0, 48.0):
            lamp(b, 154.0, MID_Y, s * a, 7.0)
        for x in (240.0, 262.0, 284.0, 306.0):
            lamp(b, x, land.height(x, s * 138.0), s * 138.0)
    for a, y in ((68.0, 23.0), (96.0, MID_Y)):
        for x in (-24.0, 24.0, -64.0, 64.0):
            b.box([x, y + 0.9, -a], [6.0, 0.4, 1.8], LIME)
            b.box([x, y + 0.35, -a], [5.0, 0.7, 1.4], LIME_DARK)


# ==================================================================== edges
def _edges(b: ArenaArea, rng: random.Random) -> None:
    """The city goes on past the edge of it: streets of houses along the
    north, the south and the east, more hills behind them piled with
    houses; across the river the far bank, the red bridge and the giant
    rooster."""
    land = LAND["land"]
    hx, hz, m = b.half_x, b.half_z, b.margin
    for s in (-1.0, 1.0):
        u = -388.0
        side = "z+" if s < 0 else "z-"
        k = 0
        while u < 416.0 - 1.0:
            w = min(416.0 - u, rng.uniform(14.0, 21.0))
            if 416.0 - u - w < 8.0:
                w = 416.0 - u
            if u < -136.0 and u + w > -153.0:
                w = -136.0 - u                     # one house right behind the aqueduct's gate
            samples = [land.height(max(-387.0, min(399.0, u + w * q / 4.0)), s * (hz - d)) for q in range(5) for d in (1.0, 5.0, 9.0)]
            top = max(samples) + rng.uniform(14.0, 24.0)
            st = _style(rng, p=0.4)
            bx(b, u, u + w, 0.0, top, *zr(s, hz, hz + m), st["wall"])
            n = max(1, int(round(w / 9.0)))
            y0 = max(samples) + 0.4
            rows = max(1, int(round((top - y0) / 9.5)))
            for i in range(n):
                for j in range(rows):
                    h = (top - y0 - 0.6) / rows
                    face(b, side, s * hz, u + (i + 0.5) * w / n, y0 + j * h, w / n - 0.2, h - 0.1, "sh_far%d" % rng.randint(1, 4), st["wall"],
                         out=0.08)
            _far_roof(b, u + 0.05, u + w - 0.05, *zr(s, hz - 0.8, hz + m), top, st["roof"], "x")
            u += w
            k += 1
        # behind them, hills of houses
        for cx, w, h in ((-330.0, 200.0, 62.0), (-150.0, 190.0, 74.0), (40.0, 220.0, 104.0), (240.0, 210.0, 112.0), (420.0, 200.0, 104.0)):
            _far_hill(b, rng, cx, s * (hz + 130.0 + rng.uniform(0.0, 40.0)), w, h)
    # the east side: rows either side of the palace
    for lo, hi in ((-250.0, -94.0), (94.0, 250.0)):
        z = lo
        while z < hi - 1.0:
            w = min(hi - z, rng.uniform(14.0, 21.0))
            if hi - z - w < 8.0:
                w = hi - z
            top = END_Y + rng.uniform(16.0, 24.0)
            st = _style(rng, p=0.4)
            bx(b, hx, hx + m, 0.0, top, z, z + w, st["wall"])
            n = max(1, int(round(w / 9.0)))
            for i in range(n):
                for j in range(2):
                    h = (top - END_Y - 1.0) / 2.0
                    face(b, "x-", hx, z + (i + 0.5) * w / n, END_Y + 0.4 + j * h, w / n - 0.2, h - 0.1, "sh_far%d" % rng.randint(1, 4),
                         st["wall"], out=0.08)
            _far_roof(b, hx - 0.8, hx + m, z + 0.05, z + w - 0.05, top, st["roof"], "z")
            z += w
    bx(b, hx, hx + m, 0.0, PALACE_Y + 24.0, -94.0, 94.0, "#f7b7a8")
    for cz, w, h in ((-150.0, 190.0, 110.0), (30.0, 220.0, 124.0), (190.0, 200.0, 112.0)):
        _far_hill(b, rng, hx + 150.0, cz, w, h)
    b.box([500.0, -2.6, 0.0], [1776.0, 1.0, 2400.0], "#8fae62", collide=False)
    # across the river
    for cz, w, h in ((-560.0, 300.0, 40.0), (-320.0, 280.0, 52.0), (-40.0, 300.0, 46.0), (240.0, 280.0, 66.0), (520.0, 300.0, 44.0)):
        _far_hill(b, rng, -790.0, cz, w, h)
    RIGS["rooster"] = (-742.0, 61.0, 226.0)
    b.box([-742.0, 52.0, 226.0], [34.0, 18.0, 34.0], LIME, collide=False)
    b.box([-742.0, 38.0, 226.0], [46.0, 16.0, 46.0], LIME_DARK, collide=False)
    # the red bridge: two towers, the deck, cables
    bz = -330.0
    red = "#c8402e"
    b.box([-590.0, 34.0, bz], [420.0, 2.4, 10.0], red, collide=False)
    for tx in (-500.0, -680.0):
        for dz in (-6.0, 6.0):
            b.box([tx, 48.0, bz + dz], [5.0, 100.0, 3.4], red, collide=False)
        for ty in (52.0, 74.0, 95.0):
            b.box([tx, ty, bz], [4.6, 3.0, 9.6], red, collide=False)
        b.box([tx, 0.0, bz], [14.0, 8.0, 24.0], LIME_DARK, collide=False)
    for dz in (-6.0, 6.0):
        pts = [(-380.0, 36.0), (-440.0, 62.0), (-500.0, 98.0), (-530.0, 72.0), (-560.0, 54.0), (-590.0, 47.0), (-620.0, 54.0),
               (-650.0, 72.0), (-680.0, 98.0), (-740.0, 62.0), (-800.0, 36.0)]
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            ln = math.hypot(xb - xa, yb - ya)
            b.box([(xa + xb) / 2.0, (ya + yb) / 2.0, bz + dz], [ln, 0.9, 0.9], red, r=[0.0, 0.0, math.atan2(yb - ya, xb - xa)],
                  collide=False)
        for k in range(26):
            x = -392.0 - k * 15.8
            yb = next(ya + (yb_ - ya) * (x - xa) / (xb - xa) for (xa, ya), (xb, yb_) in zip(pts, pts[1:]) if xb <= x <= xa)
            b.box([x, (yb + 35.0) / 2.0, bz + dz], [0.3, max(0.5, yb - 35.0), 0.3], red, r=[0.0, 0.5, 0.0], collide=False)
    RIGS["bridge"] = (-590.0, 35.4, bz)


def _far_roof(b, x0, x1, z0, z1, y, c, along: str) -> None:
    """The roof of a house at the edge: an eave and a ridge."""
    _roof_box(b, x0, x1, y, y + 1.0, z0, z1, c, along)
    if along == "x":
        d = (z1 - z0) * 0.24
        _roof_box(b, x0 + 0.02, x1 - 0.02, y + 1.0, y + 3.4, z0 + d, z1 - d, c, along)
    else:
        d = (x1 - x0) * 0.24
        _roof_box(b, x0 + d, x1 - d, y + 1.0, y + 3.4, z0 + 0.02, z1 - 0.02, c, along)


def _far_hill(b, rng: random.Random, x: float, z: float, w: float, h: float, step: int = 5) -> None:
    """A hill in the distance: three great steps of green with houses on
    their edges."""
    d = w * 0.62
    for k in range(2):
        f = 1.0 - k * 0.4
        top = h * (0.6 + 0.4 * k)
        ww, dd = (w * f, d * f) if abs(z) > 250.0 and x > -500.0 else (d * f, w * f)
        jit = 0.11 * k + 0.013 * (int(abs(x) + abs(z)) % 7)
        sink = 3.0 + 0.06 * len(RIGS["hills"])                  # (no two feet in one plane)
        RIGS["hills"].append((x, z))
        b.box([x + jit, (top - sink) / 2.0, z - jit], [ww, top + sink, dd], ("#86b45c", "#9bc26e")[k], collide=False)
        n = max(2, step - k)
        for q in range(n):
            u = (q + 0.5) / n - 0.5 + rng.uniform(-0.05, 0.05)
            toward = -1.0 if (z > 0 if ww > dd else x > 0) else 1.0
            if ww > dd:
                px, pz = x + u * ww * 0.9, z + toward * (dd / 2.0 - 5.0)
            else:
                px, pz = x + toward * (ww / 2.0 - 5.0), z + u * dd * 0.9
            hw, hh = rng.uniform(9.0, 15.0), rng.uniform(7.0, 14.0)
            b.box([px, top + hh / 2.0 - 0.2, pz], [hw, hh + 0.4, hw * 0.8], rng.choice(WALLS), collide=False)
            b.box([px, top + hh + 1.0, pz], [hw + 1.0, 2.0, hw * 0.8 + 1.0], rng.choice(ROOFS), collide=False)


# ===================================================================== rigs
def _people(b: ArenaArea) -> None:
    """Who is about: the strollers on every street, children after each
    other, a couple of couples dancing on the quay."""
    y = QUAY_Y
    RIGS["walkers"] += [
        ((-352.0, y, -40.0), (-312.0, y, -40.0), 3, "stroll"), ((-327.5, y, -132.0), (-327.5, y, -78.0), 4, "stroll"), ((-378.0, y, 20.0), (-378.0, y, -60.0), 2, "stroll"),
        ((-350.0, y, 39.0), (-312.0, y, 40.0), 3, "run"), ((-291.4, y, -52.0), (-291.4, y, -132.0), 3, "stroll"),
        ((-291.4, y, 52.0), (-291.4, y, 132.0), 3, "stroll"), ((-262.0, TERRACE_Y, -56.0), (-262.0, TERRACE_Y, -128.0), 3, "stroll"),
        ((-262.0, TERRACE_Y, 56.0), (-262.0, TERRACE_Y, 128.0), 2, "stroll"), ((-230.0, HILL_Y, -8.0), (-176.0, HILL_Y, -8.0), 3, "stroll"),
        ((-226.0, HILL_Y, -56.0), (-226.0, HILL_Y, -126.0), 2, "stroll"), ((-226.0, HILL_Y, 56.0), (-226.0, HILL_Y, 126.0), 3, "stroll"),
        ((-56.0, BAIXA_Y, 40.0), (56.0, BAIXA_Y, 40.0), 3, "stroll"), ((56.0, BAIXA_Y, -40.0), (-56.0, BAIXA_Y, -40.0), 3, "stroll"),
        ((-30.0, BAIXA_Y, 3.0), (-12.0, BAIXA_Y, 17.0), 2, "stroll"), ((70.0, 23.0, -68.0), (12.0, 23.0, -68.0), 2, "stroll"),
        ((-70.0, 23.0, -68.0), (-12.0, 23.0, -68.0), 3, "run"), ((-70.0, MID_Y, -96.0), (-12.0, MID_Y, -96.0), 2, "stroll"),
        ((70.0, 23.0, 68.0), (12.0, 23.0, 68.0), 2, "stroll"), ((-70.0, MID_Y, 94.0), (-12.0, MID_Y, 94.0), 2, "stroll"),
        ((156.0, MID_Y, 14.0), (156.0, MID_Y, 48.0), 2, "stroll"), ((156.0, MID_Y, -14.0), (156.0, MID_Y, -48.0), 2, "stroll"),
        ((210.0, CROWN_Y, -50.0), (210.0, CROWN_Y, 50.0), 3, "stroll"), ((306.0, PALACE_Y, 36.0), (364.0, PALACE_Y, 36.0), 3, "stroll"),
        ((364.0, PALACE_Y, -40.0), (306.0, PALACE_Y, -40.0), 3, "run"), ((-3.0, CROWN_Y, -150.0), (-3.0, CROWN_Y, -192.0), 2, "stroll"),
        ((-60.0, CROWN_Y, 140.0), (-14.0, CROWN_Y, 140.0), 2, "stroll"), ((98.0, CROWN_Y, 30.0), (98.0, CROWN_Y, 120.0), 2, "stroll"),
        ((98.0, CROWN_Y, -30.0), (98.0, CROWN_Y, -120.0), 2, "stroll"), ((-146.0, CROWN_Y, 40.0), (-146.0, CROWN_Y, 180.0), 2, "stroll"),
    ]
    RIGS["folk"] += [
        (-325.0, y, -4.0, math.pi / 2.0, "busker", {}), (-315.0, y, 0.0, 0.0, "dancers", {}), (-322.0, y, 58.0, -math.pi / 2.0, "seller", {}),
        (-340.0, y, 10.0, math.pi / 2.0, "tourist", {}), (-212.0, HILL_Y, 20.0, -math.pi / 2.0, "tourist", {}),
        (-178.0, HILL_Y, 8.0, -math.pi / 2.0, "porter", {}), (-26.0, BAIXA_Y, -8.0, 0.4, "tourist", {}), (28.0, BAIXA_Y, 10.0, 2.6, "porter", {}),
        (322.0, PALACE_Y, 18.0, math.pi / 2.0, "tourist", {}), (306.0, PALACE_Y, -22.0, 0.3, "seller", {}), (22.0, CROWN_Y, 136.0, 2.8, "tourist", {}),
        (-14.0, CROWN_Y + 10.0, -146.0, 0.0, "gazer", {}), (186.6, CROWN_Y, -24.0, -math.pi / 2.0, "tourist", {}),
    ]


def _spots(b: ArenaArea, rows: Sequence[Sequence[Any]]) -> List[List[Any]]:
    """Rows that start with a place, the place put where the map is."""
    return [[round(v, 2) for v in b.at(r[0], r[1], r[2])] + list(r[3:]) for r in rows]


def _rigs(b: ArenaArea) -> None:
    """Everything that moves: most kinds are one rig with a list of places."""
    def one(kind: str, rows: Sequence[Sequence[Any]], at: Tuple[float, float, float] = (0.0, 20.0, 0.0), **kw: Any) -> None:
        if rows:
            b.rig(kind, *at, pts=_spots(b, rows), **kw)

    # water
    lower = [(x, y, s * 26.0, 6.0, 2.0) for x, y, s in RIGS["cascade"] if s and x < -262.0]
    upper = [(x, y, s * 26.0, 6.0, 2.0) for x, y, s in RIGS["cascade"] if s and x > -262.0]
    one("sh_cascade", lower, (-280.0, 9.0, 0.0), step=28.0 / 6.0)
    one("sh_cascade", upper, (-250.0, 19.0, 0.0), step=5.0)
    steps_ = [(x + k * 4.0, y + k * 2.0, 0.0, 9.0, 1.9) for x, y, s in RIGS["cascade"] if not s for k in range(2)]
    one("sh_cascade", steps_, (256.0, 52.0, 0.0), step=4.0)
    for x, y0, z, y1, w in RIGS["waterfall"]:
        b.rig("sh_fall", x, y0, z, bottom=y1, w=w)
    for x, y0, z, y1 in RIGS["spouts"]:
        b.rig("sh_fall", x, y0, z, bottom=y1, w=1.0)
    one("sh_fountains", RIGS["fountains"])
    b.rig("sh_mural", -270.0, 12.0, 0.0, rows=_spots(b, [(x, y, 0.0) for x, y in RIGS["mural"]]))
    for x0, y, z0, x1, z1 in RIGS["cistern"]:
        b.rig("sh_cistern", (x0 + x1) / 2.0, y, (z0 + z1) / 2.0, hx=(x1 - x0) / 2.0, hz=(z1 - z0) / 2.0)
    # the city's kit
    for x, y, z, side, r in RIGS["clocks"]:
        b.rig("sh_clock", x, y, z, side=side, r=r)
    for p, q in RIGS["garlands"]:
        b.rig("sh_garland", *p, q=list(q))
    for k, (p, q) in enumerate(RIGS["washing"]):
        b.rig("sh_wash", *p, q=list(q), seed=k)
    one("sh_smoke", RIGS["smoke"])
    one("sh_candles", RIGS["candles"])
    one("sh_sprinklers", RIGS["sprinklers"])
    for x, y, z, what in RIGS["vanes"]:
        b.rig("sh_vane", x, y, z, what=what)
    for x, y, z, colour in RIGS["flags"]:
        b.rig("sh_flag", x, y, z, colour=colour)
    for x, y, z in RIGS["steam"]:
        b.rig("sh_steam", x, y, z)
    # trams, the cage of the iron lift, the river
    for k, (x, y, z0, z1) in enumerate(RIGS["quaytram"]):
        b.rig("sh_tram", x, y, z0, q=[x, y, z1], name=("CATS 28", "FISH 15")[k], surfers=k == 1, phase=k * 11.0)
    ax, ay, az, by, bz = RIGS["almost"]
    b.rig("sh_almost", ax, ay, az, q=[ax, by, bz])
    x, y, z, top = RIGS["cage"]
    b.rig("sh_cage", x, y + 0.1, z, top=top)
    b.rig("sh_ferry", *RIGS["ferry"])
    b.rig("sh_boats", -400.0, 0.6, 0.0)
    b.rig("sh_rooster", *RIGS["rooster"], yaw=1.35)
    b.rig("sh_bridge", *RIGS["bridge"])
    b.rig("sh_light", *RIGS["light"])
    b.rig("sh_mill", *RIGS["mill"])
    # gold
    b.rig("sh_goldfish", *RIGS["goldfish"])
    b.rig("sh_goldtin", *RIGS["goldtin"])
    b.rig("sh_crown", *RIGS["crown"])
    # people
    one("sh_folk", [row[:4] + (row[4], k) for k, row in enumerate(RIGS["folk"])])
    b.rig("sh_walkers", 0.0, 20.0, 0.0, lines=[[b.at(*p), b.at(*q), n, kind] for p, q, n, kind in RIGS["walkers"]])
    for x, y, z, s in RIGS["grills"]:
        b.rig("sh_grill", x, y, z, side=s)
    one("sh_fishers", RIGS["fishers"], (-350.0, QUAY_Y, 85.0))
    b.rig("sh_fado", *RIGS["fado"], yaw=-math.pi / 2.0)
    for x, y, z, yaw in RIGS["windowsong"]:
        b.rig("sh_fado", x, y, z, yaw=yaw, solo=True)
    b.rig("sh_piano", *RIGS["piano"])
    b.rig("sh_board", *RIGS["board"])
    b.rig("sh_band", *RIGS["band"])
    b.rig("sh_wedding", *RIGS["wedding"])
    b.rig("sh_bells", *RIGS["bells"])
    fx, fy, fz, hx, hz = RIGS["football"]
    b.rig("sh_football", fx, fy, fz, hx=hx, hz=hz)
    one("sh_kites", [(318.0, PALACE_Y, 46.0), (352.0, PALACE_Y, -48.0), (24.0, CROWN_Y, 224.0), (128.0, CROWN_Y, -232.0)], (200.0, 60.0, 0.0))
    b.rig("sh_kiln", *RIGS["kiln"])
    b.rig("sh_scarecrow", *RIGS["scarecrow"])
    b.rig("sh_parade", -364.0, QUAY_Y, 0.0, len=52.0)
    x, y, z, k, up = RIGS["little"]
    b.rig("sh_little", x, y, z, k=k, up=up)
    # animals
    one("sh_goats", RIGS["goats"], (-112.0, 34.0, -140.0))
    one("sh_bees", RIGS["hives"], (-115.0, 34.0, 154.0))
    x, y, z, hx, hz = RIGS["sheep"]
    b.rig("sh_sheep", x, y, z, hx=hx, hz=hz)
    one("sh_cats", RIGS["cats"], (-252.0, TERRACE_Y, -90.0))
    b.rig("sh_peacocks", *RIGS["peacocks"])
    for x, y, z, r, h in ((0.0, BAIXA_Y + 27.0, 0.0, 25.0, 6.0), (-146.0, 52.0, -74.0, 34.0, 12.0), (0.0, 66.0, -190.0, 44.0, 14.0),
                          (98.0, 62.0, 0.0, 30.0, 12.0)):
        b.rig("sh_swallows", x, y, z, r=r, h=h)
    b.rig("sh_pigeons", -344.0, QUAY_Y + 0.1, 22.0, n=9, r=12)
    b.rig("sh_pigeons", -200.0, HILL_Y + 0.1, 0.0, n=11, r=17)
    b.rig("sh_pigeons", 340.0, PALACE_Y + 0.1, 40.0, n=8, r=12)
    b.rig("sh_gulls", -396.0, 30.0, 60.0, n=8, r=46)
    b.rig("sh_gulls", -376.0, 62.0, 226.0, n=5, r=26)


def _lift_data(b: ArenaArea, lift: Dict[str, Any]) -> Dict[str, Any]:
    """What the rules and the client want to know about a lift."""
    s, x0, x1 = lift["s"], lift["x0"], lift["x1"]
    vx, vy, vz = lift["valve"]
    dx, dy, dz = lift["drain"]
    return {"s0": round(lift["d0"], 2), "s1": round(lift["d1"], 2), "name": lift["name"],
            "valve": b.at(vx, vy + 0.2, vz + s * 3.0), "drain": b.at(dx, dy + 0.2, dz - s * 0.6),
            "post": b.at(vx, vy + 2.9, vz), "cock": b.at(dx, dy + 3.9, dz + s * 3.6), "wheel": b.at(*lift["wheel"]),
            "foot": b.at(x0 + 6.0, _profile(x0 + 6.0), lift["cw"]), "head": b.at(x1 - 6.0, _profile(x1 - 6.0), lift["cw"]),
            "spout": b.at(*lift["spout"]), "side": s}


LANDMARKS = (
    (-352.0, -150.0, "Sardine Yard"), (-352.0, 150.0, "Lemon Yard"), (-350.0, 0.0, "the quay"), (-262.0, 0.0, "the mural stair"),
    (-262.0, -92.0, "the Cat Street"), (-262.0, 92.0, "the tram street"), (-350.0, 86.0, "the fish market"),
    (-346.0, -228.0, "the windmill"), (-372.0, 226.0, "the lighthouse"), (-256.0, -150.0, "the Sardine Lift"),
    (-256.0, 150.0, "the Lemon Lift"), (-144.0, 0.0, "the Water House"), (-180.0, 0.0, "the cistern"), (0.0, 0.0, "the station"),
    (98.0, 0.0, "the iron lift"), (0.0, -186.0, "the castle"), (-10.0, 186.0, "the convent"), (0.0, 78.0, "the orange terraces"),
    (172.0, 0.0, "the wine cellars"), (158.0, 74.0, "the Rooster Lift"), (158.0, -74.0, "the Swallow Lift"),
    (262.0, 0.0, "the royal garden"), (344.0, 0.0, "the palace"), (350.0, 150.0, "Crown North"), (350.0, -150.0, "Crown South"),
    (286.0, -224.0, "the glasshouse"), (284.0, 220.0, "the tile works"),
)


def build(b: ArenaArea) -> None:
    rng = random.Random(0x7A11)
    del KEEP[:]
    RIGS.clear()
    for key in ("cistern", "candles", "cascade", "fountains", "folk", "roofs", "smoke", "waterfall", "spouts", "vanes", "channel",
                "clocks", "steam", "garlands", "grills", "washing", "quaytram", "fishers", "flags", "sprinklers",
                "hills", "cats", "walkers", "windowsong", "houses", "hives", "goats"):
        RIGS[key] = []
    land = _land()
    LAND["land"] = land
    b.extra.update({
        "accent": "#ffd23a", "twist": "waterlift",
        "lanes": {"a": world_lane(b, LANE_A, YS), "b": world_lane(b, LANE_B, YS)}, "names": NAMES,
        "drown_y": -4.0, "drown_what": "the river",
        "waterlift": {lane: [_lift_data(b, lift) for lift in lifts] for lane, lifts in _lift_specs().items()},
    })
    ground(b, COBBLE, soil="#8a7a62", material="", holes=[rect(-416.0, -388.0, -266.0, 266.0)])
    land.build(b, COBBLE)
    for lane, path in (("a", LANE_A), ("b", LANE_B)):
        start = len(b.parts)
        lay_graded(b, path, YS, ballast=SETTS, sleeper=SETTS_DARK, rail="#d3d8e0", sleeper_every=4.0)
        if lane == "b":
            for part in b.parts[start:]:
                part["p"][1] = round(part["p"][1] + 0.006, 3)
    _river(b)
    _lifts(b)
    _undergrounds(b)
    _stairway(b)
    _yard(b, "a")
    _yard(b, "b")
    _stops(b)
    _termini(b)
    _arcades(b)
    _aqueduct(b)
    _waterhouse(b)
    _station(b)
    _tower(b)
    _bridges(b)
    _terraces(b, rng)
    _side_streets(b)
    _rows(b, rng)
    _hill_rows(b, rng)
    _crown_rows(b, rng)
    _quay(b, rng)
    _castle(b)
    _convent(b)
    _crown(b, rng)
    _glasshouse(b)
    _tileworks(b)
    _ridges(b, rng)
    _windmill_hill(b)
    _lighthouse_hill(b)
    _furniture(b, rng)
    _hilltop(b)
    _plaques(b)
    _upper_squares(b)
    _wheat(b)
    _groves(b)
    _market(b)
    _fair(b)
    _lawns(b)
    _edges(b, rng)
    _people(b)
    _rigs(b)
    for x, z, name in LANDMARKS:
        b.landmark(x, z, name)
    b.camera(-384.0, 16.0, -46.0, -250.0, 18.0, 10.0)          # the quay, the mural stair, the city behind
    b.camera(-92.0, 52.0, -96.0, 90.0, 24.0, 20.0)             # over the station from the castle's side
    b.camera(-318.0, 22.0, 122.0, -216.0, 26.0, 154.0)         # up the Lemon Lift
    b.camera(262.0, 84.0, 112.0, 352.0, 62.0, -20.0)           # the crown, its garden and both ends of the line
