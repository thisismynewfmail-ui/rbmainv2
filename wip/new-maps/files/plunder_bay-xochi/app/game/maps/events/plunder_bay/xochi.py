"""Xochi Gardens: flower gardens afloat on a lake in a volcano's lap, on a
brilliant morning.  An invented place, made with love for the canals and the
floating fields of the old lakes of Mexico: painted boats with arches of
flowers, willows along the water, a market, a ballcourt, papel picado over
everything.  In the middle a temple dripping with marigolds, and the widest
canal runs right through it -- in at the smile of one stone axolotl and out
at the smile of another.  Down the stair in its canal hall are the cenote
halls, turquoise and still, and in their pool the Old One: an axolotl as big
as a hill, asleep, with the daylight coming down the Eye onto its face.

Layout (north is -z; the Scarlet Corsairs' ship off the west shore, the
Azure Buccaneers' off the east; heights in brackets)::

    z -120  GRANDMOTHER TREE (7.6, platform 16.8)  the frog marsh   GRANDFATHER TREE
    z  -88  ~~~~~~ lane 1: the maize garden ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    z  -66  cistern | obsidian workshop |c| the BALLCOURT |c| feather loft | cistern
            ======== the aqueduct (16.8), wheel to wheel, over all of them ========
    z  -44  ~wheel~ lane 2: the dahlia garden ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~ ~wheel~
    z  -22  yard    | painters' row     |a|   T H E       |a| painters' row  | yard
   SCARLET ======== lane 3: the marigold garden, through the TEMPLE ================ BLUE
    QUEEN   plaza   | garland arcade    |n|  (altar 27.2) |n| garland arcade | plaza MARLIN
    z   44  ~~~~~~~ lane 4: the cockscomb garden ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    z   66  market  | potter's house    |a|   the EYE     |a| paper house    | market
    z   88  ~~~~~~~ lane 5: the chilli garden ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    z  112  maize terraces (9.2)        |l| the landing   |l| cactus terraces
    under   galleries (-17.4) from the potter's and the paper house to the cenote halls
            (-19) under lanes 4 and 5, and a stair up into the temple's canal hall

The halves are mirror images as far as feet go; what a pair of houses is for
differs.  The lanes bend outward round the temple: each garden (24 x 16, its
deck at 0.4) keeps to its lane, from the west mooring (x -62) by the middle
one (0) to the east one (62).  Along every lane runs a towpath at -0.6,
flush with the gardens, and under every mooring a ford at -1.6, so the
crossings hold whether a garden is there or not.  ``|canal|`` is one of the
two boat canals, with its moon bridges.

Ways across: the avenues and through the temple; high, along the aqueduct
from either cistern (or down the bridge from a tree) to the temple's third
terrace; low, by the galleries and round the Old One; or aboard a garden.

The twist is the drift (``extra["twist"] = "drift"``,
app/game/worlds/area_rules/plunder_bay/xochi.py): the conch sounds, the Old
One turns over in its sleep and the gardens come loose.  Whichever crew has
the most hands aboard a garden pushes it along towards its own side, with
whoever and whatever is on it.  Each garden is a switchable solid
(``garden0``...): the rules move it, the browsers draw it where it is.

The ground is drawn on a grid of two-unit cells (:class:`Ground`), each with
a height, a turf and a soil of its own, joined up into as few blocks as they
make.
"""
from __future__ import annotations

import math
import random
from typing import Any, Dict, Iterator, List, Optional, Sequence, Set, Tuple

from ..kit import ArenaArea, carve, flight, sign_decal, slab
from .common import SEA_TOP, SHIP_X, Isle, galleon

Rect = Tuple[float, float, float, float]

HALF = (170.0, 138.0)
SKY = {"top": "#3f9df6", "horizon": "#fdeed4", "sun": [0.30, 0.66, 0.68], "clouds": 0.36, "tint": "#fff3d6"}
AMBIENT = "#fff0dc"
GROUND = "#12a7ae"
FOG = 940.0

# ----------------------------------------------------------------- colours
GRASS = ("#4fb23e", "#5cc048", "#45a438")
MEADOW = ("#7cc443", "#8fd04c", "#6cb63c")
EARTH = ("#c9834a", "#bd7841", "#d38f56")
SOIL = "#8a5430"
TEZONTLE = ("#b4503a", "#a54530", "#c25c44")     # the red volcanic stone everything is faced with
BASALT = ("#5d5862", "#524d58", "#69636e")
LIME = "#ffebc2"
LIME_DARK = "#f4d7a0"
CORAL = "#f2603c"
CORAL_DARK = "#d6452a"
TURQ = "#17bfae"
TURQ_DARK = "#0f8f8c"
TURQ_PALE = "#7be6d6"
MARIGOLD = ("#ff9a14", "#ffb524", "#ff7d10")
MAGENTA = "#e32a82"
PINK = "#ff74b0"
VIOLET = "#8a3fd6"
SUN = "#ffc928"
GOLD = "#f0bd2c"
CHILLI = "#e0261c"
LEAF = ("#2f8f34", "#3aa03c", "#267a2e")
WILLOW = ("#5fae3a", "#74c048", "#4f9c34")
WOOD = "#a0683a"
WOOD_DARK = "#6e4224"
WOOD_PALE = "#cf9a5e"
WATTLE = "#8f6238"
SANDSTONE = "#efcf96"
SAND = "#f2dba6"
SAND_WET = "#d9b978"
WATER = "#12b6b3"
WATER_DEEP = "#0d8f98"
BED = "#1f8f86"
BED_DEEP = "#157a78"
ROPE = "#e6cf9c"
OBSIDIAN = "#1b1824"
# the Old One, and every axolotl after it
AXO = "#ffb0cb"
AXO_DARK = "#f27aa6"
AXO_DEEP = "#e24c86"
GILL = "#f0357c"
# the halls under the lake
CAVE = ("#1f5f73", "#1a5366", "#266b80")
CAVE_FLOOR = ("#2b7f8c", "#2f8a94", "#27737f")
GLOW = "#2ff3e2"

# ----------------------------------------------------------------- heights
C = 2.0                    # a cell of the ground
TURF = 0.5                 # how thick its turf is
BOTTOM = -5.0              # the ground's underside: the roof of the halls
LAKEBED = -3.0
BED_Y = -2.6               # a lane's bed
FORD = -1.6                # ... under a mooring
TOWPATH = -0.6
LAND = 1.2
QUAY = 1.4                 # the shores and the avenues: a step up from a towpath
DECK = 0.4                 # a garden's deck
HALL = -17.4               # the walkways of the cenote halls
POOL = -20.4               # the bed of their pool
POOL_TOP = -18.4           # its water
AQUA = 16.8                # the aqueduct, the trees' platforms, the temple's third terrace

# ------------------------------------------------------------------- lanes
# (its garden's middle at the side moorings, and at the middle one)
LANES = ((-88.0, -100.0), (-44.0, -52.0), (0.0, 0.0), (44.0, 52.0), (88.0, 100.0))
DOCKS = (-62.0, 0.0, 62.0)
FLAT, BEND = 16.0, 44.0    # a lane runs straight this far from the middle, and from here out
HX, HZ = 12.0, 8.0         # a garden's half length and half width
LANE_END = 76.0
SHORE = 112.0
CANAL = (38.0, 46.0)       # a boat canal (east; the west is its mirror)

# ------------------------------------------------------------------ places
TEMPLE = ((30.0, 31.0, 6.4), (25.0, 25.5, 11.6), (20.0, 20.0, 16.8), (15.0, 14.5, 22.0), (11.0, 9.5, 27.2))
VAULT = 12.4               # the ceiling of the temple's canal hall
EYE = (-10.0, 10.0, 68.0, 80.0)
GALLERY = (62.0, 70.0)     # z of the galleries and their stairs
STAIR_X = (50.0, 78.0)     # ... the stairs' foot and head
STAIR_HOLE = (62.0, 78.0)  # ... and where they are open to the house above
PAD = 1.4                  # the floors of the houses on the side strips
HALL_STAIR = (13.0, 40.0)  # the temple's stair down: z of its head and its foot


def smooth(f: float) -> float:
    f = 0.0 if f < 0.0 else (1.0 if f > 1.0 else f)
    return f * f * (3.0 - 2.0 * f)


def lane_z(i: int, x: float) -> float:
    """Where the middle of lane ``i``'s garden is when it is at ``x``."""
    side, mid = LANES[i]
    return side + (mid - side) * smooth((BEND - abs(x)) / (BEND - FLAT))


def swept(i: int, x0: float, x1: float) -> Tuple[float, float]:
    """The z range lane ``i``'s garden can cover between ``x0`` and ``x1``."""
    lo, hi = max(-62.0, x0 - HX), min(62.0, x1 + HX)
    at = [lo, hi] + ([0.0] if lo < 0.0 < hi else [])
    zs = [lane_z(i, c) for c in at]
    return min(zs) - HZ, max(zs) + HZ


# ================================================================== helpers
def box(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, colour: str, **kw):
    xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
    za, zb = (z0, z1) if z0 <= z1 else (z1, z0)
    return b.box([(xa + xb) / 2.0, (y0 + y1) / 2.0, (za + zb) / 2.0], [xb - xa, y1 - y0, zb - za], colour, **kw)


def rod(b: ArenaArea, a: Sequence[float], c: Sequence[float], w: float, colour: str, **kw):
    """A rope or a spar from a to c (drawn, never solid)."""
    vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    n = math.sqrt(vx * vx + vy * vy + vz * vz)
    return b.box([(a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0], [w, n, w], colour, collide=False,
                 r=[math.acos(max(-1.0, min(1.0, vy / n))), math.atan2(vx, vz), 0.0], **kw)


FACING = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}


def board(b: ArenaArea, x: float, y: float, z: float, w: float, h: float, decal: str, face: str, colour: str,
          t: float = 0.24, collide: bool = False, **kw):
    """A panel with a picture on it, facing ``face``."""
    return b.box([x, y, z], [w, h, t], colour, r=[0.0, FACING[face], 0.0], decal=decal, collide=collide, **kw)


def printed(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, colour: str, decal: str,
            turn: int = 0, **kw):
    """A block with a pattern over the whole of it (``turn``: quarter turns)."""
    xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
    za, zb = (z0, z1) if z0 <= z1 else (z1, z0)
    size = [xb - xa, y1 - y0, zb - za]
    if turn % 2:
        size = [size[2], size[1], size[0]]
    part = b.box([(xa + xb) / 2.0, (y0 + y1) / 2.0, (za + zb) / 2.0], size, colour, decal=decal,
                 r=[0.0, turn * math.pi / 2.0, 0.0], **kw)
    part["dw"] = 1
    return part


def floor(b: ArenaArea, x: float, z: float, below: float = 60.0) -> float:
    """The highest solid top under (x, z) at or below ``below``."""
    wx, wz = x + b.ox, z + b.oz
    best = -60.0
    for part in b.parts[b.start:]:
        if not part.get("col"):
            continue
        sx, sy, sz = part["s"]
        turn = part.get("r")
        if turn:
            if abs(turn[0]) > 1e-3 or abs(turn[2]) > 1e-3:
                continue
            quarter = turn[1] / (math.pi / 2.0)
            if abs(quarter - round(quarter)) > 1e-3:
                continue
            if int(round(quarter)) % 2:
                sx, sz = sz, sx
        if part.get("t") == "cyl":
            sx, sz = sx * 0.86, sz * 0.86
        elif part.get("t") == "sph":
            sx, sy, sz = sx * 0.78, sy * 0.78, sz * 0.78
        px, py, pz = part["p"]
        if abs(wx - px) > sx / 2.0 or abs(wz - pz) > sz / 2.0:
            continue
        top = py + sy / 2.0
        if best < top <= below:
            best = top
    return best


class Half:
    """One half of the island: whatever is asked of it is drawn east of the
    middle for ``sx`` 1 and mirrored across x = 0 for -1."""

    def __init__(self, isle: Isle, sx: float):
        self.isle, self.b, self.sx = isle, isle.b, sx
        self.west = sx < 0

    def x(self, x: float) -> float:
        return self.sx * x

    def pick(self, east: Any, west: Any) -> Any:
        """What differs between the halves."""
        return west if self.west else east

    def face(self, face: str) -> str:
        if not self.west or face[0] == "z":
            return face
        return "x-" if face == "x+" else "x+"

    def box(self, x0, x1, y0, y1, z0, z1, colour, **kw):
        r = kw.pop("r", None)
        if r is not None:
            kw["r"] = [r[0], self.sx * r[1], self.sx * r[2]]
        return box(self.b, self.sx * x0, self.sx * x1, y0, y1, z0, z1, colour, **kw)

    def printed(self, x0, x1, y0, y1, z0, z1, colour, decal, turn=0, **kw):
        return printed(self.b, self.sx * x0, self.sx * x1, y0, y1, z0, z1, colour, decal, turn=turn, **kw)

    def shape(self, kind, x, y, z, size, colour, r=None, **kw):
        if r is not None:
            kw["r"] = [r[0], self.sx * r[1], self.sx * r[2]]
        return self.b.add(kind, [self.sx * x, y, z], size, colour, **kw)

    def cyl(self, x, z, y0, y1, d, colour, **kw):
        return self.b.cyl([self.sx * x, (y0 + y1) / 2.0, z], [d, y1 - y0, d], colour, **kw)

    def rod(self, a, c, w, colour, **kw):
        return rod(self.b, (self.sx * a[0], a[1], a[2]), (self.sx * c[0], c[1], c[2]), w, colour, **kw)

    def board(self, x, y, z, w, h, decal, face, colour, **kw):
        return board(self.b, self.sx * x, y, z, w, h, decal, self.face(face), colour, **kw)

    def flight(self, axis, near, far, lo, hi, y_near, y_far, colour, **kw):
        if axis == "x":
            flight(self.b, "x", self.sx * near, self.sx * far, lo, hi, y_near, y_far, colour, **kw)
        else:
            a, c = sorted((self.sx * lo, self.sx * hi))
            flight(self.b, "z", near, far, a, c, y_near, y_far, colour, **kw)

    def floor(self, x, z, below=60.0):
        return floor(self.b, self.sx * x, z, below)

    def rig(self, kind, x, y, z, yaw=0.0, **params):
        """A rig, its yaw and any point among its params mirrored too."""
        for key, value in list(params.items()):
            if (key == "q" or key.endswith("_p")) and isinstance(value, (list, tuple)):
                params[key] = [self.sx * value[0], value[1], value[2]]
        self.b.rig(kind, self.sx * x, y, z, yaw=self.sx * yaw, **params)


# =============================================================== the ground
class Ground:
    """The island and the lake's bed on a grid of cells ``C`` across.

    A cell has a height, the colour of its turf and of the soil under it,
    where its underside is, and what it is: ``lake``, ``water`` (a lane, a
    canal), ``path`` (the edge of one, just clear of the water), ``beach``,
    ``land`` or ``none`` (open: a shaft).  Cells that match are joined into
    blocks, so nothing here overlaps anything else here."""

    X0, X1, Z0, Z1 = -124.0, 124.0, -140.0, 140.0

    def __init__(self) -> None:
        self.nx = int((self.X1 - self.X0) / C)
        self.nz = int((self.Z1 - self.Z0) / C)
        n = self.nx * self.nz
        self.h = [LAKEBED] * n
        self.top = [BED_DEEP] * n
        self.soil = [SOIL] * n
        self.under = [BOTTOM] * n
        self.kind = ["lake"] * n

    def at(self, x: float, z: float) -> int:
        i = int((x - self.X0) // C)
        j = int((z - self.Z0) // C)
        return i * self.nz + j

    def cells(self, r: Rect) -> Iterator[Tuple[int, float, float]]:
        i0, i1 = max(0, int(round((r[0] - self.X0) / C))), min(self.nx, int(round((r[1] - self.X0) / C)))
        j0, j1 = max(0, int(round((r[2] - self.Z0) / C))), min(self.nz, int(round((r[3] - self.Z0) / C)))
        for i in range(i0, i1):
            for j in range(j0, j1):
                yield i * self.nz + j, self.X0 + (i + 0.5) * C, self.Z0 + (j + 0.5) * C

    def stamp(self, r: Rect, h: Optional[float] = None, top: Any = None, soil: Optional[str] = None,
              under: Optional[float] = None, kind: Optional[str] = None, only: Sequence[str] = ("land",)) -> None:
        """Change the cells of a rectangle that are one of ``only``."""
        for k, x, z in self.cells(r):
            if self.kind[k] not in only:
                continue
            if h is not None:
                self.h[k] = h
            if top is not None:
                self.top[k] = top(x, z) if callable(top) else top
            if soil is not None:
                self.soil[k] = soil
            if under is not None:
                self.under[k] = under
            if kind is not None:
                self.kind[k] = kind

    def both(self, r: Rect, **kw: Any) -> None:
        """A stamp and its twin across x = 0."""
        self.stamp(r, **kw)
        self.stamp((-r[1], -r[0], r[2], r[3]), **kw)

    def runs(self, key: Any) -> List[Tuple[Any, Rect]]:
        """The cells joined into rectangles of the same key (None: left out):
        grown along z first or along x first, whichever makes fewer."""
        nx, nz = self.nx, self.nz
        keys = [key(k) for k in range(nx * nz)]
        best: Optional[List[Tuple[Any, Rect]]] = None
        for flip in (False, True):
            na, nc = (nz, nx) if flip else (nx, nz)
            at = (lambda a, c: c * nz + a) if flip else (lambda a, c: a * nz + c)
            done = [False] * (nx * nz)
            out: List[Tuple[Any, Rect]] = []
            for a in range(na):
                for c in range(nc):
                    k = at(a, c)
                    want = keys[k]
                    if done[k] or want is None:
                        continue
                    c1 = c
                    while c1 + 1 < nc and not done[at(a, c1 + 1)] and keys[at(a, c1 + 1)] == want:
                        c1 += 1
                    a1 = a
                    while a1 + 1 < na and all(not done[at(a1 + 1, q)] and keys[at(a1 + 1, q)] == want for q in range(c, c1 + 1)):
                        a1 += 1
                    for p in range(a, a1 + 1):
                        for q in range(c, c1 + 1):
                            done[at(p, q)] = True
                    i0, i1, j0, j1 = (c, c1, a, a1) if flip else (a, a1, c, c1)
                    out.append((want, (self.X0 + i0 * C, self.X0 + (i1 + 1) * C, self.Z0 + j0 * C, self.Z0 + (j1 + 1) * C)))
            if best is None or len(out) < len(best):
                best = out
        return best or []

    def lay(self, b: ArenaArea) -> None:
        """Build it: turf over soil where there is land, single blocks where
        there is not."""
        thick = ("land", "beach")
        for (y, colour), r in self.runs(lambda k: (self.h[k], self.top[k]) if self.kind[k] in thick else None):
            box(b, r[0], r[1], y - TURF, y, r[2], r[3], colour, studs=True)
        for (y, colour, under), r in self.runs(lambda k: (self.h[k] - TURF, self.soil[k], self.under[k])
                                               if self.kind[k] in thick else None):
            if y - under > 0.01:
                box(b, r[0], r[1], under, y, r[2], r[3], colour)
        for (y, colour, under), r in self.runs(lambda k: (self.h[k], self.top[k], self.under[k])
                                               if self.kind[k] not in thick and self.kind[k] != "none" else None):
            box(b, r[0], r[1], under, y, r[2], r[3], colour, studs=True)


def patches(shades: Sequence[str], seed: int, size: float = 15.0):
    """A turf in patches: which of ``shades`` lies at (x, z)."""
    def at(x: float, z: float) -> str:
        x, z = 4.0 * math.floor(x / 4.0), 4.0 * math.floor(z / 4.0)
        v = (math.sin(abs(x) / size + seed) + math.sin(z / size * 1.3 + seed * 2.1)) / 2.0
        k = 1 if v > 0.45 else (2 if v < -0.5 else 0)
        return shades[k % len(shades)]
    return at


def coast(x: float) -> float:
    """How far the island reaches north and south at ``x``."""
    return 2.0 * round((124.5 + 2.6 * math.sin(abs(x) * 0.13 + 0.8)) / 2.0)


def _ground(isle: Isle) -> Ground:
    """The whole island's ground: the land inside its coast, the beaches, the
    five lanes and their towpaths, the boat canals and the channels out to
    the lake; then what each place does with its patch of it."""
    g = Ground()
    whole = (g.X0, g.X1, g.Z0, g.Z1)
    grass = patches(GRASS, 1)
    for k, x, z in g.cells(whole):
        ax, az = abs(x), abs(z)
        out = max(ax - SHORE, az - coast(x))
        if out < 0.0:
            g.kind[k], g.h[k], g.top[k] = "land", (QUAY if ax > 80.0 else LAND), grass(x, z)
        elif out < 4.0:
            g.kind[k], g.h[k], g.top[k], g.soil[k] = "beach", -0.4, SAND, SAND_WET
        elif out < 8.0:
            g.kind[k], g.h[k], g.top[k], g.soil[k] = "beach", -1.6, SAND_WET, SAND_WET
    # the water: every cell a garden can pass over, the canals, the channels
    wet: Dict[int, float] = {}
    lane: Set[int] = set()
    for i in range(len(LANES)):
        for cx in range(int(-LANE_END), int(LANE_END), int(C)):
            z0, z1 = swept(i, float(cx), cx + C)
            z0, z1 = C * math.floor(z0 / C + 1e-6), C * math.ceil(z1 / C - 1e-6)
            mid = abs(cx + C / 2.0)
            bed = FORD if mid < FLAT or mid > 48.0 else BED_Y
            for k, _, _ in g.cells((float(cx), cx + C, z0, z1)):
                wet[k] = bed
                lane.add(k)
        side = LANES[i][0]
        for sx in (-1.0, 1.0):
            r = (LANE_END, 122.0, side - 4.0, side + 4.0) if sx > 0 else (-122.0, -LANE_END, side - 4.0, side + 4.0)
            for k, _, _ in g.cells(r):
                wet.setdefault(k, BED_Y)
    for sx in (-1.0, 1.0):
        a, c = sorted((sx * CANAL[0], sx * CANAL[1]))
        for k, _, _ in g.cells((a, c, g.Z0, g.Z1)):
            if g.kind[k] != "lake":
                wet[k] = min(wet.get(k, 0.0), BED_Y)
    for k, bed in wet.items():
        g.kind[k], g.h[k], g.top[k] = "water", bed, (BED if bed == FORD else BED_DEEP)
    # their edges: four units of towpath along a lane, two along a canal
    n = g.nz
    for i in range(g.nx):
        for j in range(g.nz):
            k = i * n + j
            if g.kind[k] not in ("land", "beach"):
                continue
            near = far = False
            for di in range(-2, 3):
                for dj in range(-2, 3):
                    ii, jj = i + di, j + dj
                    if not (0 <= ii < g.nx and 0 <= jj < g.nz):
                        continue
                    q = ii * n + jj
                    if q in lane:
                        far = True
                    if q in wet and max(abs(di), abs(dj)) <= 1:
                        near = True
            if (far or near) and g.h[k] > TOWPATH:
                g.kind[k], g.h[k], g.top[k] = "path", TOWPATH, (SANDSTONE, SAND)[(abs(i - g.nx // 2) // 8) % 2]
    return g


def _shape(g: Ground) -> None:
    """What each place does with its ground."""
    # ---- the temple's precinct, and the open stair under it
    g.stamp((-36.0, 36.0, -40.0, 40.0), h=LAND, top=lambda x, z: EARTH[0] if int(abs(x) // 6) % 2 else EARTH[2])
    g.stamp((-4.0, 4.0, 12.0, 32.0), kind="none", only=("land", "path"))
    g.stamp((-4.0, 4.0, 32.0, 40.0), under=-2.6)
    # ---- the avenues either side of the marigold lane, the shores
    path = patches(EARTH, 5, 9.0)
    walk = lambda x, z: (SANDSTONE, "#f7dcaa")[int(abs(z) // 6) % 2]  # noqa: E731
    g.both((100.0, 108.0, -100.0, 100.0), top=walk)
    for z in (-66.0, 66.0):
        g.both((80.0, 100.0, z - 4.0, z + 4.0), top=walk)
    g.both((48.0, 82.0, 12.0, 32.0), h=QUAY, top=path)
    g.both((48.0, 82.0, -32.0, -12.0), h=QUAY, top=path)
    # ---- the side strips' house pads
    g.both((48.0, 82.0, 56.0, 76.0), h=PAD, soil=TEZONTLE[0])
    g.both((48.0, 80.0, -76.0, -56.0), h=PAD, soil=TEZONTLE[1])
    # ... the galleries' stairs under them: the roof over their lower half,
    # and open above the upper
    for a, c, under in ((50.0, 54.0, -4.4), (54.0, 58.0, -1.6), (58.0, 62.0, 1.2)):
        g.both((a, c, 62.0, 70.0), under=under)
    g.both((STAIR_HOLE[0], STAIR_HOLE[1], 62.0, 70.0), kind="none")
    # ---- the Eye: a terrace round it, the shaft
    g.stamp((-20.0, 20.0, 66.0, 88.0), h=PAD, top=lambda x, z: TURQ_PALE if (int(abs(x) // 4) + int(z // 4)) % 2 else LIME,
            soil=TURQ_DARK)
    g.stamp(EYE, kind="none")
    # ---- the ballcourt: a sunken alley between two banks of steps, an end
    # zone at each end
    court = lambda x, z: SANDSTONE if int(abs(x) // 5) % 2 else SAND  # noqa: E731
    g.stamp((-20.0, 20.0, -82.0, -70.0), h=0.4, top=court, soil=TEZONTLE[0])
    g.stamp((-28.0, 28.0, -78.0, -70.0), h=0.4, top=court, soil=TEZONTLE[0])
    for k, y in enumerate((1.8, 3.2, 4.6, 6.0)):
        for r in ((-20.0, 20.0, -82.0 - 2.0 * k, -80.0 - 2.0 * k), (-20.0, 20.0, -72.0 + 2.0 * k, -70.0 + 2.0 * k)):
            g.stamp(r, h=y, top=(LIME, CORAL, LIME, TURQ)[k], soil=TEZONTLE[k % 3])
    # ---- the old trees' hills
    for sx in (-1.0, 1.0):
        for k, x, z in g.cells((48.0, 100.0, -128.0, -100.0) if sx > 0 else (-100.0, -48.0, -128.0, -100.0)):
            if g.kind[k] != "land":
                continue
            ax = abs(x)
            d = max(52.0 - ax, ax - 84.0, z + 109.0, 0.0)
            y = 7.6 - 1.6 * math.ceil(d / 2.0)
            g.h[k] = max(g.h[k], round(y, 2))
            g.top[k] = GRASS[int(y / 1.6) % 3]
            g.soil[k] = TEZONTLE[int(y / 1.6) % 3]
    # ---- the terraces in the south: five steps of fields up from the lane
    for sx in (-1.0, 1.0):
        for k, x, z in g.cells((48.0, 108.0, 100.0, 128.0) if sx > 0 else (-108.0, -48.0, 100.0, 128.0)):
            if g.kind[k] != "land":
                continue
            step = min(5, int((z - 100.0) // 4.0))
            g.h[k] = round(LAND + 1.6 * step, 2)
            g.top[k] = MEADOW[step % 3] if step else GRASS[0]
            g.soil[k] = TEZONTLE[step % 3]
    # ---- where the bridges in the far north and south come ashore
    g.both((48.0, 56.0, 108.0, 120.0), h=4.4, top=EARTH[1])
    g.both((48.0, 54.0, -120.0, -108.0), h=4.4, top=EARTH[1])
    # ---- the landing and the frog marsh
    g.stamp((-36.0, 36.0, 112.0, 126.0), h=QUAY, top=lambda x, z: WOOD_PALE if int(z // 2) % 2 else "#c48f54", soil=WOOD_DARK)
    for k, x, z in g.cells((-36.0, 36.0, -128.0, -112.0)):
        if g.kind[k] == "land":
            v = math.sin(x * 0.42 + 1.0) + math.sin(z * 0.61 + x * 0.17)
            if 3.0 < abs(x) < 29.0 and v > 0.35:
                g.kind[k], g.h[k], g.top[k] = "water", FORD, BED
            else:
                g.h[k] = 0.2 if v > -0.6 and abs(x) < 29.0 else LAND


def _lake(isle: Isle, g: Ground) -> None:
    """The lake: its bed out past the edge of the island, the water over all
    of it (left out where a shaft goes down through it), and on to the
    horizon."""
    b = isle.b
    hx, hz = HALF
    m = b.margin
    whole = (-hx - m, hx + m, -hz - m, hz + m)
    for k, r in enumerate(carve(whole, [(g.X0, g.X1, g.Z0, g.Z1)])):
        box(b, r[0], r[1], BOTTOM, LAKEBED, r[2], r[3], (BED_DEEP, "#17827e")[k % 2], studs=True)
    dry = [EYE, (-STAIR_HOLE[1], -STAIR_HOLE[0], 62.0, 70.0), (STAIR_HOLE[0], STAIR_HOLE[1], 62.0, 70.0),
           (-4.0, 4.0, 12.0, 40.0)]
    for r in carve(whole, dry):
        box(b, r[0], r[1], SEA_TOP - 0.03, SEA_TOP, r[2], r[3], WATER, material="glass", alpha=0.6, collide=False)
    far = 1500.0
    for x0, x1, z0, z1 in ((-hx - m - far, -hx - m, -hz - m - far, hz + m + far),
                           (hx + m, hx + m + far, -hz - m - far, hz + m + far),
                           (-hx - m, hx + m, -hz - m - far, -hz - m), (-hx - m, hx + m, hz + m, hz + m + far)):
        box(b, x0, x1, SEA_TOP - 0.03, SEA_TOP, z0, z1, WATER, material="glass", alpha=0.6, collide=False)
        box(b, x0, x1, BOTTOM, LAKEBED, z0, z1, BED_DEEP, collide=False)


# ================================================================ the temple
def bed(b: ArenaArea, x0: float, x1: float, z0: float, z1: float, y: float, kind: str, h: float = 0.7,
        trough: str = TEZONTLE[1], seed: int = 0, heads: bool = True, collide: bool = True) -> None:
    """A flower bed standing on ``y``: a trough of stone, a carpet of flowers
    (a pattern on squares as near square as they come) and a few of their
    heads standing up out of it."""
    x0, x1 = min(x0, x1), max(x0, x1)
    z0, z1 = min(z0, z1), max(z0, z1)
    decal, colours, high = CROPS[kind]
    box(b, x0, x1, y, y + h, z0, z1, trough, collide=collide)
    w, d = x1 - x0, z1 - z0
    size = max(1.6, min(3.2, min(w, d)))
    nx, nz = max(1, int(round(w / size))), max(1, int(round(d / size)))
    e = 0.16
    for i in range(nx):
        for j in range(nz):
            xa, xb = x0 + e + (w - 2 * e) * i / nx, x0 + e + (w - 2 * e) * (i + 1) / nx
            za, zb = z0 + e + (d - 2 * e) * j / nz, z0 + e + (d - 2 * e) * (j + 1) / nz
            printed(b, xa, xb, y + h, y + h + high, za, zb, colours[0], decal, turn=(i + j * 3 + seed) % 4,
                    collide=False)
            if heads and (i * 5 + j * 3 + seed) % 2 == 0:
                for q in range(2):
                    v = (i * 7 + j * 11 + q * 5 + seed * 3) % 9
                    s = 0.62 + 0.07 * (v % 4)
                    b.sphere([xa + (xb - xa) * (0.25 + 0.5 * q), y + h + high + s * 0.22, za + (zb - za) * (0.2 + 0.075 * v)],
                             [s, s * 0.72, s], colours[1 + (v + q) % (len(colours) - 1)], collide=False, r=[0.0, 0.3 + v, 0.0])


# what is grown: the pattern of a bed of it, its colours (the bed's own, then
# the heads'), how high it stands
CROPS: Dict[str, Tuple[str, Tuple[str, ...], float]] = {
    "marigold": ("xo_marigold", ("#f58a10", "#ffa51c", "#ffc02e", "#ff7f12"), 0.34),
    "dahlia": ("xo_dahlia", ("#c93a8e", "#ff7ab8", "#ffe4f2", "#b5307f"), 0.4),
    "coxcomb": ("xo_coxcomb", ("#b3155c", "#e8237c", "#d3186a", "#ff4b98"), 0.46),
    "chilli": ("xo_chilli", ("#3a8f2e", "#e5281c", "#ff4a24", "#d11f16"), 0.4),
    "maize": ("xo_maize", ("#4c9a2c", "#8fce3e", "#ffd84a", "#74b832"), 0.3),
    "mixed": ("xo_mixed", ("#3f9a34", "#ff74b0", "#ffc928", "#a55ae8", "#ff5a3c"), 0.36),
    "lily": ("xo_mixed", ("#3f9a34", "#ffffff", "#ffe36a"), 0.3),
}


def frieze(b: ArenaArea, axis: str, at: float, lo: float, hi: float, y: float, face: str, decal: str, colour: str,
           h: float = 2.2, w: float = 4.4, skip: Sequence[Tuple[float, float]] = ()) -> None:
    """A row of painted panels along a wall (``axis`` the way it runs), as
    many as fit between ``lo`` and ``hi``, none across a ``skip``."""
    n = int((hi - lo + 0.01) // w)
    if n < 1:
        return
    step = (hi - lo) / n
    for k in range(n):
        c = lo + step * (k + 0.5)
        if any(c + w / 2.0 > s0 and c - w / 2.0 < s1 for s0, s1 in skip):
            continue
        out = 0.07 if face[1] == "+" else -0.07
        if axis == "x":
            board(b, c, y, at + out, w - 0.3, h, decal, face, colour, t=0.14)
        else:
            board(b, at + out, y, c, w - 0.3, h, decal, face, colour, t=0.14)


def _temple(isle: Isle) -> None:
    """Five tiers of painted stucco over the marigold lane: the canal hall
    through the foot of it, the Hall of Petals inside its crown, the altar on
    top.  Every ledge is a flower bed."""
    b = isle.b
    ground = LAND
    walls = (CORAL, LIME, CORAL, LIME, CORAL)
    trims = (GOLD, TURQ, GOLD, MAGENTA, GOLD)
    top1, top2, top3, top4, alt = (t[2] for t in TEMPLE)
    # ---- the first two tiers, each side of the hall: in the south ones the
    # stair down to the cenote halls, in the north ones a shrine's alcove
    for sz, holes in ((-1.0, ((ground, top1, 12.0, 19.0), (top1, 8.6, 12.0, 19.0))),
                      (1.0, ((ground, top1, 12.0, 22.0), (ground, 3.4, 22.0, 27.0), (ground, 0.4, 27.0, 31.0),
                             (top1, 9.0, 12.0, 17.0)))):
        for tier in (0, 1):
            hx, hz, top = TEMPLE[tier]
            foot = ground if tier == 0 else top1
            for sx in (-1.0, 1.0):
                box(b, sx * 4.0, sx * hx, foot, top, sz * 12.0, sz * hz, walls[tier])
            # over (and past) the opening
            cuts = sorted({12.0, hz} | {v for h in holes for v in h[2:4] if 12.0 < v < hz})
            for z0, z1 in zip(cuts, cuts[1:]):
                low = max([h[1] for h in holes if h[0] <= foot + 1e-6 < h[1] and h[2] <= z0 + 1e-6 and z1 <= h[3] + 1e-6]
                          or [foot])
                if low < top - 0.01:
                    box(b, -4.0, 4.0, low, top, sz * z0, sz * z1, walls[tier])
        hx, hz, _ = TEMPLE[2]
        box(b, -hx, hx, top2, VAULT, sz * 12.0, sz * hz, walls[2])
    # ---- the third tier over the hall
    hx, hz, _ = TEMPLE[2]
    box(b, -hx, hx, VAULT, top3, -hz, hz, walls[2])
    # ---- the crown: the Hall of Petals (x to 10, z to 8.5, 8.2 high) inside
    # the fourth and fifth tiers, its porches east and west
    hx4, hz4, _ = TEMPLE[3]
    hx5, hz5, _ = TEMPLE[4]
    lid = 25.0
    for sz in (-1.0, 1.0):
        box(b, -hx4, hx4, top3, top4, sz * 8.5, sz * hz4, walls[3])
        box(b, -hx5, hx5, top4, lid, sz * 8.5, sz * hz5, walls[4])
        for sx in (-1.0, 1.0):
            box(b, sx * 10.0, sx * hx4, top3, top4, sz * 4.0, sz * 8.5, walls[3])
            box(b, sx * 10.0, sx * hx5, top4, lid, sz * 4.0, sz * 8.5, walls[4])
            box(b, sx * hx4, sx * 17.0, top3, lid, sz * 4.0, sz * 6.0, walls[4])
            box(b, sx * hx5, sx * hx4, top4, lid, sz * 4.0, sz * 6.0, walls[4])
    box(b, -hx5, hx5, lid, alt, -hz5, hz5, walls[4])
    for sx in (-1.0, 1.0):
        box(b, sx * hx5, sx * 17.6, lid, lid + 1.2, -6.6, 6.6, GOLD)
        box(b, sx * hx5, sx * 16.8, lid + 1.2, lid + 2.2, -4.4, 4.4, TURQ)
        board(b, sx * 16.9, lid - 0.86, 0.0, 7.9, 1.7, "xo_glyphs", "x+" if sx > 0 else "x-", MAGENTA, t=0.14)
    # ---- the great stairs, north and south, balustrades either side
    steps = 25
    run = (39.0 - hz5) / steps
    for sz in (-1.0, 1.0):
        for k in range(1, steps + 1):
            y = ground + (alt - ground) * k / steps
            z0, z1 = 39.0 - run * k, 39.0 - run * (k - 1)
            box(b, -6.0, 6.0, max(ground, y - 4.2), y, sz * z0, sz * z1, LIME if k % 5 else TURQ, studs=not k % 5)
            for sx in (-1.0, 1.0):
                box(b, sx * 6.0, sx * 7.6, max(ground, y - 4.2), y + 1.1, sz * z0, sz * z1, CORAL_DARK if k % 5 else GOLD)
        # a stone axolotl's head at the foot of each balustrade
        for sx in (-1.0, 1.0):
            x = sx * 6.8
            box(b, x - 1.5, x + 1.5, ground, ground + 2.6, sz * 39.0, sz * 41.0, AXO)
            for e in (-1.0, 1.0):
                box(b, x + e * 0.95 - 0.25, x + e * 0.95 + 0.25, ground + 1.7, ground + 2.2, sz * 41.0, sz * 41.12,
                    OBSIDIAN, collide=False)
                for g in range(3):
                    box(b, x + e * 1.5, x + e * (2.3 + 0.2 * g), ground + 0.9 + g * 0.6, ground + 1.2 + g * 0.6,
                        sz * 39.4, sz * 39.9, GILL, collide=False)
    # ---- the ledges: a cornice along each edge, a bed of flowers behind it
    crops = ("marigold", "coxcomb", "marigold", "dahlia")
    for tier in range(4):
        hx, hz, top = TEMPLE[tier]
        inner = 17.0 if tier < 2 else (8.2 if tier == 2 else 6.4)     # clear of the gates' heads, the porches
        for sz in (-1.0, 1.0):
            branch = tier == 2 and sz < 0          # where the aqueduct comes in
            for sx in (-1.0, 1.0):
                x1 = 10.4 if branch else hx
                bed(b, sx * 8.4, sx * x1, sz * (hz - 1.9), sz * hz, top, crops[tier], seed=tier * 3)
                box(b, sx * 7.6, sx * (hx + 0.35), top - 0.55, top - 0.05, sz * hz, sz * (hz + 0.35), trims[tier])
        for sx in (-1.0, 1.0):
            for sz in (-1.0, 1.0):
                if tier == 2 and sz < 0:
                    continue
                bed(b, sx * (hx - 1.9), sx * hx, sz * inner, sz * (hz - 1.9), top, crops[tier], seed=tier + 5)
                box(b, sx * hx, sx * (hx + 0.35), top - 0.55, top - 0.05, sz * (12.0 if tier < 2 else 6.0),
                    sz * hz, trims[tier])
    # ---- painted panels along every face
    panels = ("xo_frieze", "xo_sun", "xo_frieze", "xo_sun", "xo_frieze")
    for tier in range(4):
        hx, hz, top = TEMPLE[tier]
        foot = ground if tier == 0 else TEMPLE[tier - 1][2]
        y = (foot + top) / 2.0 - 0.2
        for face, sz in (("z+", 1.0), ("z-", -1.0)):
            for lo, hi in ((-hx + 0.4, -7.8), (7.8, hx - 0.4)):
                frieze(b, "x", sz * hz, lo, hi, y, face, panels[tier], (TURQ_DARK, CORAL)[tier % 2], h=2.6)
        for face, sx in (("x+", 1.0), ("x-", -1.0)):
            for lo, hi in ((-hz + 0.4, -17.4 if tier < 2 else -6.4), (17.4 if tier < 2 else 6.4, hz - 0.4)):
                frieze(b, "z", sx * hx, lo, hi, y, face, panels[tier], (TURQ_DARK, CORAL)[tier % 2], h=2.6)
    # ---- the altar, under its feathered canopy (the feathers are a rig)
    isle.idol(0.0, alt, 0.0, colour=LIME)
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            box(b, sx * 9.6, sx * 8.2, alt, alt + 11.0, sz * 8.2, sz * 6.8, TURQ)
            box(b, sx * 9.9, sx * 7.9, alt, alt + 0.8, sz * 8.5, sz * 6.5, GOLD)
            box(b, sx * 9.9, sx * 7.9, alt + 10.2, alt + 11.0, sz * 8.5, sz * 6.5, GOLD, collide=False)
    box(b, -11.2, 11.2, alt + 11.0, alt + 12.2, -9.8, 9.8, CORAL)
    box(b, -9.0, 9.0, alt + 12.2, alt + 13.4, -7.6, 7.6, LIME)
    box(b, -6.4, 6.4, alt + 13.4, alt + 14.8, -5.0, 5.0, MAGENTA)
    for face, z in (("z+", 9.8), ("z-", -9.8)):
        frieze(b, "x", z, -11.0, 11.0, alt + 11.6, face, "xo_frieze", TURQ_DARK, h=1.0, w=3.6)
    for face, x in (("x+", 11.2), ("x-", -11.2)):
        frieze(b, "z", x, -9.6, 9.6, alt + 11.6, face, "xo_frieze", TURQ_DARK, h=1.0, w=3.6)
    _canal_hall(isle)
    _petal_hall(isle)
    for sx in (-1.0, 1.0):
        _gate(Half(isle, sx))


def _canal_hall(isle: Isle) -> None:
    """The canal hall: pilasters and murals along its walls, a ceiling of
    painted stars, lamps under the cornice, a flower shrine in the alcove in
    the north wall opposite the stair down."""
    b = isle.b
    tile = lambda i, j: TURQ if (i + j) % 2 else TURQ_DARK          # noqa: E731
    for i in range(-3, 3):
        for j in range(-2, 2):
            printed(b, i * 6.6, i * 6.6 + 6.6, VAULT - 0.3, VAULT, j * 6.0, j * 6.0 + 6.0, tile(i, j), "xo_stars",
                    turn=(i + 2 * j) % 4, collide=False)
    for sz in (-1.0, 1.0):
        for x in (-18.6, -11.4, -5.2, 5.2, 11.4, 18.6):
            box(b, x - 0.8, x + 0.8, LAND, 10.8, sz * 11.5, sz * 12.0, LIME)
            box(b, x - 1.1, x + 1.1, 10.8, 11.4, sz * 11.3, sz * 12.0, GOLD)
        box(b, -20.0, 20.0, 11.4, 11.7, sz * 11.2, sz * 12.0, GLOW, material="neon", collide=False)
        face = "z-" if sz > 0 else "z+"
        for k, x in enumerate((-15.0, -8.3, 8.3, 15.0)):
            board(b, x, 6.4, sz * 11.93, 4.4, 6.4, "xo_mural%d" % ((k + (2 if sz > 0 else 0)) % 4), face, LIME, t=0.14)
        # the edge of the towpath under the walls: marigolds in a ring of tiles
        for x0, x1 in ((-20.0, -4.4), (4.4, 20.0)):
            n = 6
            for q in range(n):
                xa = x0 + (x1 - x0) * q / n
                printed(b, xa, xa + (x1 - x0) / n, TOWPATH, LAND, sz * 11.9, sz * 12.0, TURQ, "xo_tile", collide=False)
        box(b, -4.4, -4.0, TOWPATH, 9.0 if sz > 0 else 8.6, sz * 11.6, sz * 12.0, GOLD)
        box(b, 4.0, 4.4, TOWPATH, 9.0 if sz > 0 else 8.6, sz * 11.6, sz * 12.0, GOLD)
        box(b, -4.4, 4.4, 9.0 if sz > 0 else 8.6, 9.6, sz * 11.6, sz * 12.0, GOLD)
        board(b, 0.0, 10.4, sz * 11.9, 7.4, 1.5, sign_decal("THE HALLS BELOW" if sz > 0 else "FLOWER SHRINE", TURQ_DARK,
              "#ffe9a8", 4.9), face, TURQ_DARK, t=0.2)
    # the alcove: steps of candles and flowers up its back wall
    for k in range(3):
        box(b, -4.0, 4.0, LAND, LAND + 1.4 * (k + 1), -19.0 + 1.5 * (2 - k), -19.0 + 1.5 * (3 - k), (MAGENTA, CORAL, SUN)[k])
        for q in range(4):
            x = -3.0 + q * 2.0
            zc = -19.0 + 1.5 * (2 - k) + 0.75
            y = LAND + 1.4 * (k + 1)
            if (q + k) % 2:
                b.cyl([x, y + 0.5, zc], [0.5, 1.0, 0.5], "#fff2d8")
                b.box([x, y + 1.18, zc], [0.22, 0.36, 0.22], "#ffd45a", material="neon", collide=False, r=[0.0, 0.4, 0.0])
            else:
                b.sphere([x, y + 0.5, zc], [1.3, 1.0, 1.3], MARIGOLD[(q + k) % 3])
    printed(b, -3.4, 3.4, 5.6, 8.4, -18.99, -18.86, SUN, "xo_sun", collide=False)
    # (the alcove's own floor is the ground's)


def _petal_hall(isle: Isle) -> None:
    """The Hall of Petals under the altar: painted walls, the wheel of the
    year on its south wall (a rig turns it), benches of flowers, a floor laid
    with petals."""
    b = isle.b
    y = TEMPLE[2][2]
    for i in range(5):
        for j in range(4):
            printed(b, -10.0 + 4.0 * i, -6.0 + 4.0 * i, y, y + 0.08, -8.5 + 4.25 * j, -4.25 + 4.25 * j,
                    (MARIGOLD[0], MARIGOLD[1])[(i + j) % 2], "xo_petals", turn=(i * 3 + j) % 4, collide=False)
    for sz in (-1.0, 1.0):
        face = "z-" if sz > 0 else "z+"
        for k, x in enumerate((-7.4, 7.4)):
            board(b, x, y + 4.2, sz * 8.43, 4.6, 6.0, "xo_mural%d" % (k + (0 if sz > 0 else 2)), face, LIME, t=0.14)
        for sx in (-1.0, 1.0):
            bed(b, sx * 3.6, sx * 9.6, sz * 8.5, sz * 6.9, y, "coxcomb" if sz > 0 else "marigold", h=1.0, trough=TURQ_DARK)
        box(b, -10.0, 10.0, y + 7.7, y + 8.0, sz * 8.2, sz * 8.5, GLOW, material="neon", collide=False)
    board(b, 0.0, y + 4.4, -8.42, 5.6, 5.6, "xo_sun", "z+", CORAL, t=0.16)
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            box(b, sx * 9.4, sx * 10.0, y, y + 8.2, sz * 4.0, sz * 4.6, GOLD)
    printed(b, -9.6, 9.6, y + 7.94, y + 8.2, -8.1, 8.1, TURQ_DARK, "xo_stars", collide=False)


def _gate(h: Half) -> None:
    """A gate of the canal hall: the head of a stone axolotl over the lane,
    smiling, the canal running in at its mouth.  You can stand on its brow.
    Its gills are plumes either side (a rig waves their fronds)."""
    v = VAULT
    skin = "xo_axo"
    for sz in (-1.0, 1.0):
        # the head over the hall, in panels so its freckles keep their size
        for k, (x0, x1) in enumerate(((20.0, 27.0), (27.0, 34.0))):
            h.printed(x0, x1, v, 18.6, 0.0, sz * 8.0, AXO, skin, turn=k)
            h.printed(x0, x1, v, 18.6, sz * 8.0, sz * 16.0, AXO, skin, turn=k + 1)
        h.printed(20.0, 26.0, 18.6, 20.2, 0.0, sz * 7.0, AXO, skin)
        h.printed(26.0, 32.0, 18.6, 20.2, 0.0, sz * 7.0, AXO, skin, turn=1)
        h.printed(20.0, 26.0, 18.6, 20.2, sz * 7.0, sz * 13.6, AXO, skin, turn=2)
        h.printed(26.0, 32.0, 18.6, 20.2, sz * 7.0, sz * 13.6, AXO, skin, turn=3)
        # the cheeks down to the ground, the hall's walls between them
        h.printed(27.0, 33.0, LAND, v, sz * 12.0, sz * 17.0, AXO, skin)
        h.box(20.0, 25.0, TEMPLE[1][2], v, sz * 12.0, sz * 17.0, CORAL)
        # the lips: a line that turns up at the corners
        for z0, z1, y0, y1 in ((0.0, 9.0, v - 0.1, v + 0.9), (9.0, 12.4, v + 0.3, v + 1.3), (12.4, 14.4, v + 1.0, v + 2.2),
                               (14.4, 15.8, v + 2.0, v + 3.2)):
            h.box(34.0, 34.4, y0, y1, sz * z0, sz * z1, AXO_DEEP, collide=False)
        # the eyes, wide apart, a light in each; a blush under them
        h.shape("sph", 33.7, 16.9, sz * 11.8, [1.9, 3.0, 3.0], OBSIDIAN, collide=False)
        h.box(34.5, 34.72, 17.2, 18.0, sz * 11.8 - 0.75, sz * 11.8 + 0.05, "#ffffff", collide=False)
        h.box(34.0, 34.12, 14.5, 15.5, sz * 7.2, sz * 9.6, "#ff7fa8", collide=False)
        h.box(34.0, 34.14, 15.6, 16.1, sz * 1.0, sz * 1.6, AXO_DEEP, collide=False)
        # a parapet along the brow
        h.box(33.2, 34.0, 18.6, 19.6, 0.0, sz * 16.0, AXO_DARK)
        h.box(20.0, 33.2, 18.6, 19.6, sz * 15.2, sz * 16.0, AXO_DARK)
        # the gills' stems
        for k, (y, z1, y1) in enumerate(((19.4, 27.0, 27.5), (16.6, 29.0, 20.5), (13.8, 27.5, 13.0))):
            h.rod((31.4, y, sz * 15.6), (32.6, y1, sz * z1), 1.5 - 0.15 * k, AXO_DEEP)
        # inside its mouth, the first of the hall: the roof of it, the walls
        h.box(20.2, 33.9, v - 0.14, v, 0.0, sz * 12.0, AXO_DEEP, collide=False)
        h.box(20.0, 33.0, LAND, v - 0.14, sz * 11.86, sz * 12.0, "#f0609a", collide=False)
    h.rig("xo_gills", 31.4, 16.6, 0.0, side=h.sx)


def _hall_stair(isle: Isle) -> None:
    """The stair from the temple's canal hall down to the cenote halls."""
    b = isle.b
    flight(b, "z", HALL_STAIR[0], HALL_STAIR[1], -4.0, 4.0, TOWPATH, HALL, LIME_DARK, fill=HALL - 2.0, rise=0.82)
    box(b, -4.0, 4.0, BOTTOM, TOWPATH, 12.0, 13.0, LIME_DARK)
    for sx in (-1.0, 1.0):
        # (the ground's own side is the wall down to its underside)
        box(b, sx * 4.0, sx * 6.0, HALL - 2.0, BOTTOM, 12.0, 36.0, TURQ_DARK)


# ================================================================= the bridges
# (each a moon bridge over a boat canal: the middle of it across, the ground
# at its inner and its outer end, its paint east and west)
SPAN = 5.0
BRIDGES = ((-114.0, LAND, 4.4, (TURQ, SUN)), (-66.0, LAND, PAD, (MAGENTA, VIOLET)), (-22.0, LAND, QUAY, (SUN, MAGENTA)),
           (22.0, LAND, QUAY, (CORAL, TURQ)), (66.0, LAND, PAD, (VIOLET, CORAL)), (114.0, QUAY, 4.4, (TURQ, PINK)))


def _bridges(isle: Isle) -> None:
    b = isle.b
    for z, y_in, y_out, paints in BRIDGES:
        for sx in (-1.0, 1.0):
            h = Half(isle, sx)
            paint = h.pick(paints[0], paints[1])
            z0, z1 = z - 4.0, z + 4.0
            h.box(37.0, 47.0, SPAN - 0.8, SPAN, z0, z1, WOOD_PALE, studs=True)
            for x0, x1, y in ((37.0, 38.6, SPAN - 2.2), (38.6, 40.0, SPAN - 1.5), (44.0, 45.4, SPAN - 1.5),
                              (45.4, 47.0, SPAN - 2.2)):
                h.box(x0, x1, y, SPAN - 0.8, z0 + 0.3, z1 - 0.3, paint)
            for end, out, y in ((37.0, -1.0, y_in), (47.0, 1.0, y_out)):
                n = max(1, int(math.ceil((SPAN - y) / 0.9)))
                run = 1.3
                for k in range(n):
                    top = SPAN - (SPAN - y) * (k + 1) / (n + 1.0)
                    a, c = end + out * run * k, end + out * run * (k + 1)
                    h.box(a, c, TOWPATH if k == 0 else y - 0.4, top, z0, z1, (LIME, SANDSTONE)[k % 2], studs=True)
            # the rails: a kerb you can sit on, a post at each corner
            for zz0, zz1 in ((z0, z0 + 0.6), (z1 - 0.6, z1)):
                h.box(37.0, 47.0, SPAN, SPAN + 1.1, zz0, zz1, paint)
                h.box(36.9, 47.1, SPAN + 1.1, SPAN + 1.4, zz0 - 0.1, zz1 + 0.1, GOLD)
                for x in (37.6, 46.4):
                    h.cyl(x, (zz0 + zz1) / 2.0, SPAN + 1.4, SPAN + 7.4, 0.5, WOOD_DARK)
                    h.shape("sph", x, SPAN + 7.6, (zz0 + zz1) / 2.0, [0.9, 0.9, 0.9], MARIGOLD[0])
            for x in (37.6, 46.4):
                h.rig("xo_picado", x, SPAN + 7.2, z0 + 0.3, q=[x, SPAN + 7.2, z1 - 0.3], seed=int(abs(z)) + int(x))
            h.rig("xo_picado", 37.6, SPAN + 7.2, z0 + 0.3, q=[46.4, SPAN + 7.2, z0 + 0.3], seed=int(abs(z)) + 3)
            h.rig("xo_picado", 37.6, SPAN + 7.2, z1 - 0.3, q=[46.4, SPAN + 7.2, z1 - 0.3], seed=int(abs(z)) + 5)


# ================================================================ the aqueduct
AQ = -66.0                 # its middle line
AQ_END = 98.0              # it runs from cistern to cistern
BRANCH = 15.0              # ... and x of the branches in to the temple
ARCHES = (8.0, 24.0, 84.0)
WHEEL = (89.0, 9.6, -44.0, 11.0)       # a waterwheel: its hub, its radius


def _trough(b: ArenaArea, axis: str, u0: float, u1: float, c: float, gaps: Sequence[Tuple[float, float, int]] = (),
            walls: bool = True) -> None:
    """A length of the aqueduct along ``axis``, ``c`` its middle line: the
    slab, a walk each side of the water, and parapets (left open at ``gaps``:
    from, to, which side)."""
    def put(ua, ub, va, vb, y0, y1, colour, **kw):
        if axis == "x":
            return box(b, ua, ub, y0, y1, c + va, c + vb, colour, **kw)
        return box(b, c + va, c + vb, y0, y1, ua, ub, colour, **kw)
    put(u0, u1, -4.0, 4.0, AQUA - 1.4, AQUA - 0.6, TEZONTLE[0])
    put(u0, u1, -4.0, -2.0, AQUA - 0.6, AQUA, LIME, studs=True)
    put(u0, u1, 2.0, 4.0, AQUA - 0.6, AQUA, LIME, studs=True)
    put(u0, u1, -2.0, 2.0, AQUA - 0.28, AQUA - 0.25, GLOW, material="glass", alpha=0.55, collide=False)
    put(u0, u1, -2.0, 2.0, AQUA - 0.6, AQUA - 0.54, TURQ_DARK, collide=False)
    if not walls:
        return
    for side in (-1, 1):
        cuts = sorted((max(u0, a), min(u1, e)) for a, e, s in gaps if s == side and e > u0 and a < u1)
        at = u0
        for a, e in cuts + [(u1, u1)]:
            if a - at > 0.05:
                put(at, a, side * 4.0 - (0.5 if side > 0 else 0.0), side * 4.0 + (0.5 if side < 0 else 0.0), AQUA, AQUA + 0.9,
                    CORAL)
                put(at, a, side * 4.0 - (0.6 if side > 0 else -0.1) + (0.0 if side > 0 else -0.2),
                    side * 4.0 + (0.6 if side < 0 else 0.1), AQUA + 0.9, AQUA + 1.15, GOLD, collide=False)
            at = max(at, e)


def _pier(b: ArenaArea, x: float, z: float, foot: float, along: str = "x", w: float = 3.0, d: float = 6.0) -> None:
    """A pier of the aqueduct and the two springs of the arches off it."""
    top = AQUA - 1.4
    for k, (grow, y0, y1, colour) in enumerate(((0.0, foot, top - 2.0, TEZONTLE[0]), (1.5, top - 2.0, top - 1.0, TEZONTLE[2]),
                                                (3.0, top - 1.0, top, TEZONTLE[1]))):
        a, c = w / 2.0 + grow, d / 2.0
        if along == "x":
            box(b, x - a, x + a, y0, y1, z - c, z + c, colour)
        else:
            box(b, x - c, x + c, y0, y1, z - a, z + a, colour)
    a, c = (w / 2.0 + 0.3, d / 2.0 + 0.3) if along == "x" else (d / 2.0 + 0.3, w / 2.0 + 0.3)
    for y in (foot + (top - foot) * 0.34, foot + (top - foot) * 0.68):
        box(b, x - a, x + a, y, y + 0.7, z - c, z + c, LIME)


def _aqueduct(isle: Isle) -> None:
    """The aqueduct, from one cistern to the other along the north side: over
    the ballcourt, over the roofs of the workshops, over the boat canals, a
    branch in to the temple's third terrace either side of its stair.  The
    water runs in the middle; the walks run either side."""
    b = isle.b
    tree = (67.0, 73.0)
    gaps: List[Tuple[float, float, int]] = []
    for sx in (-1.0, 1.0):
        for x0, x1, side in ((BRANCH - 4.0, BRANCH + 4.0, 1), (tree[0], tree[1], -1), (58.0, 63.0, 1)):
            a, c = sorted((sx * x0, sx * x1))
            gaps.append((a, c, side))
    _trough(b, "x", -AQ_END, AQ_END, AQ, gaps)
    for sx in (-1.0, 1.0):
        h = Half(isle, sx)
        for x in ARCHES:
            foot = {8.0: 3.0, 24.0: 0.0, 84.0: QUAY - 0.3}[x]
            _pier(b, sx * x, AQ, foot)
        _trough(b, "z", AQ + 4.0, -TEMPLE[2][1], sx * BRANCH)
        _pier(b, sx * BRANCH, -28.2, TEMPLE[0][2], along="z", w=2.6, d=6.0)
        # the spring of the branch's arch where it leaves the main line
        h.box(BRANCH - 3.0, BRANCH + 3.0, AQUA - 3.4, AQUA - 1.4, AQ + 4.0, AQ + 5.6, TEZONTLE[2])
        h.box(BRANCH - 3.0, BRANCH + 3.0, AQUA - 2.4, AQUA - 1.4, AQ + 5.6, AQ + 7.4, TEZONTLE[1])
        # a spout off the side of it, falling into the lane
        for z in (-54.0, -46.0):
            h.box(19.0, 20.4, AQUA - 1.2, AQUA - 0.7, z - 0.7, z + 0.7, GOLD)
            h.rig("xo_fall", 20.6, AQUA - 0.8, z, h=AQUA - 0.8 - SEA_TOP, w=1.2, seed=int(-z))
        h.rig("xo_channel", 0.0, AQUA - 0.24, AQ, side=sx, to=AQ_END, branch=BRANCH, end=-TEMPLE[2][1])
        _cistern(h)


def _cistern(h: Half) -> None:
    """A cistern house at the aqueduct's head: a long stair up its side to
    the tank on its roof, the pool room inside; beside it the great wheel in
    the channel that keeps the tank full."""
    x0, x1, z0, z1 = 98.0, 110.0, -76.0, -58.0
    y = QUAY
    lid = 12.6
    b = h.b
    # the walls: a door south on the shore, one west under the aqueduct
    h.box(x0, x1, y, lid, z0, z0 + 1.4, CORAL)
    for a, c in ((x0, 100.6), (107.4, x1)):
        h.box(a, c, y, lid, z1 - 1.4, z1, CORAL)
    h.box(100.6, 107.4, y + 9.0, lid, z1 - 1.4, z1, CORAL)
    h.box(x1 - 1.4, x1, y, lid, z0 + 1.4, z1 - 1.4, CORAL)
    for a, c in ((z0 + 1.4, -70.0), (-62.0, z1 - 1.4)):
        h.box(x0, x0 + 1.4, y, lid, a, c, CORAL)
    h.box(x0, x0 + 1.4, y + 9.0, lid, -70.0, -62.0, CORAL)
    h.box(x0, x1, lid, AQUA - 1.0, z0, z1, TEZONTLE[0])
    # the tank on the roof, its rim, the water in it
    h.box(x0, x1, AQUA - 1.0, AQUA, z0, -73.6, LIME, studs=True)
    h.box(x0, x1, AQUA - 1.0, AQUA, -60.4, z1, LIME, studs=True)
    h.box(x0, x0 + 2.0, AQUA - 1.0, AQUA, -73.6, -70.0, LIME, studs=True)
    h.box(x0, x0 + 2.0, AQUA - 1.0, AQUA, -62.0, -60.4, LIME, studs=True)
    h.box(x1 - 2.0, x1, AQUA - 1.0, AQUA, -73.6, -60.4, LIME, studs=True)
    h.box(x0, x1 - 2.0, AQUA - 0.28, AQUA - 0.25, -70.0, -62.0, GLOW, material="glass", alpha=0.55, collide=False)
    h.box(x0 + 2.0, x1 - 2.0, AQUA - 0.28, AQUA - 0.25, -73.6, -70.0, GLOW, material="glass", alpha=0.55, collide=False)
    h.box(x0 + 2.0, x1 - 2.0, AQUA - 0.28, AQUA - 0.25, -62.0, -60.4, GLOW, material="glass", alpha=0.55, collide=False)
    for a, c, d, e in ((x1 - 0.5, x1, z0, z1), (x0, x1 - 0.5, z1 - 0.5, z1)):
        h.box(a, c, AQUA, AQUA + 1.0, d, e, CORAL_DARK)
    # the stair up the north side, a landing at its head
    h.flight("x", 79.9, x0, -81.96, z0, QUAY, AQUA, LIME, fill=QUAY - 0.4, rise=0.86)
    h.box(x0, 105.0, QUAY - 0.4, AQUA, -81.96, z0, TEZONTLE[1])
    h.box(x0, 105.0, AQUA, AQUA + 1.0, -82.0, -81.5, CORAL_DARK)
    h.box(104.5, 105.0, AQUA, AQUA + 1.0, -81.5, z0, CORAL_DARK)
    # inside: tiled walls, a pool with jars round it, light off the water
    for k in range(4):
        for wall, zz in (("z+", z0 + 1.46), ):
            board(b, h.x(101.0 + 2.4 * k), y + 3.6, zz, 2.3, 2.3, "xo_tile", wall, LIME, t=0.12)
            board(b, h.x(101.0 + 2.4 * k), y + 6.0, zz, 2.3, 2.3, "xo_tile", wall, LIME, t=0.12)
    for k in range(6):
        h.board(x1 - 1.46, y + 3.6, -73.2 + 2.5 * k, 2.4, 2.4, "xo_tile", "x-", LIME, t=0.12)
        h.board(x1 - 1.46, y + 6.1, -73.2 + 2.5 * k, 2.4, 2.4, "xo_tile", "x-", LIME, t=0.12)
    h.box(102.6, 108.6, y, y + 0.9, -73.4, -72.8, TURQ)
    h.box(102.6, 103.2, y, y + 0.9, -72.8, -64.0, TURQ)
    h.box(102.6, 108.6, y, y + 0.9, -64.0, -63.4, TURQ)
    h.box(103.2, 108.6, y, y + 0.06, -72.8, -64.0, GLOW, material="neon", collide=False)
    h.box(103.2, 108.6, y + 0.6, y + 0.63, -72.8, -64.0, GLOW, material="glass", alpha=0.5, collide=False)
    h.rig("xo_fall", 108.4, 9.6, -68.4, h=9.6 - y - 0.6, w=2.4, seed=4, thin=1)
    h.box(107.8, 108.6, 9.4, 10.0, -69.8, -67.0, GOLD, collide=False)
    for k, (x, z, s) in enumerate(((101.0, -73.6, 1.5), (100.8, -60.6, 1.7), (108.0, -61.0, 1.4))):
        _jar(h, x, y, z, s, k)
    h.box(100.0, 108.4, lid - 0.3, lid, -74.5, -74.1, GLOW, material="neon", collide=False)
    # its painted face to the shore
    h.board(104.0, y + 9.9, z1 + 0.1, 6.6, 1.5, sign_decal("THE CISTERN", TURQ_DARK, "#ffe9a8", 4.4), "z+", TURQ_DARK, t=0.2)
    for x in (99.4, 108.7):
        h.board(x, y + 5.0, z1 + 0.08, 2.0, 6.0, "xo_glyphs", "z+", MAGENTA, t=0.16)
    for k in range(4):
        h.board(82.4 + 4.3 * k, 1.5 + 3.6 * k, -82.03, 3.6, 2.6, "xo_frieze", "z-", TURQ_DARK, t=0.14)
    # ---- the wheel: its frames on the banks of the channel, the axle, the
    # chute its pots pour into (the wheel itself is a rig; what stands in for
    # it is a disc of see-through blocks, so nobody walks through its spokes)
    wx, wy, wz, r = WHEEL
    for dz in (-3.6, 3.6):
        for e in (-1.0, 1.0):
            h.rod((wx + e * 5.0, TOWPATH, wz + dz * 1.35), (wx + e * 0.5, wy + 1.2, wz + dz * 0.75), 0.9, WOOD_DARK)
            h.box(wx + e * 5.0 - 0.7, wx + e * 5.0 + 0.7, TOWPATH, TOWPATH + 1.6, wz + dz * 1.35 - 0.7, wz + dz * 1.35 + 0.7,
                  TEZONTLE[1])
        h.box(wx - 1.0, wx + 1.0, wy - 0.9, wy + 0.9, wz + dz * 0.75 - 0.5, wz + dz * 0.75 + 0.5, WOOD)
    for a, c, y0, y1 in ((-0.98, 0.98, -0.3, 0.3), (-0.8, 0.8, -0.62, -0.3), (-0.8, 0.8, 0.3, 0.62), (-0.5, 0.5, -0.9, -0.62),
                         (-0.5, 0.5, 0.62, 0.9)):
        h.box(wx + a * r, wx + c * r, max(BED_Y, wy + y0 * r), wy + y1 * r, wz - 1.3, wz + 1.3, WOOD, alpha=0.0)
    h.rig("xo_wheel", wx, wy, wz, r=r, side=h.sx)
    # the chute from the top of the wheel to the aqueduct
    h.box(wx - 1.6, wx + 1.6, AQUA + 0.4, AQUA + 0.8, -62.2, wz - 1.8, WOOD_PALE)
    for e in (-1.0, 1.0):
        h.box(wx + e * 1.2, wx + e * 1.6, AQUA + 0.8, AQUA + 1.5, -62.2, wz - 1.8, WOOD)
    h.box(wx - 1.2, wx + 1.2, AQUA + 1.1, AQUA + 1.13, -62.2, wz - 1.8, GLOW, material="glass", alpha=0.55, collide=False)
    h.box(wx - 0.5, wx + 0.5, QUAY - 0.4, AQUA + 0.4, -54.6, -53.6, WOOD_DARK)
    h.rig("xo_fall", wx, AQUA + 0.9, -62.6, h=1.1, w=2.2, seed=9, thin=1)


def _jar(h: Half, x: float, y: float, z: float, s: float, k: int = 0) -> None:
    """A clay jar: a foot, a belly, a neck, painted."""
    colour = (CORAL, TURQ, "#c8703a", MAGENTA, SUN)[k % 5]
    h.shape("cyl", x, y + 0.2 * s, z, [0.9 * s, 0.4 * s, 0.9 * s], colour)
    h.shape("sph", x, y + 1.0 * s, z, [1.7 * s, 1.6 * s, 1.7 * s], colour)
    h.shape("cyl", x, y + 1.85 * s, z, [0.7 * s, 0.6 * s, 0.7 * s], colour)
    h.shape("cyl", x, y + 1.0 * s, z, [1.74 * s, 0.24 * s, 1.74 * s], LIME, collide=False)


# =============================================================== the ballcourt
def _ballcourt(isle: Isle) -> None:
    """The ballcourt between two banks of painted steps: the alley, the end
    zones, a stone ring on each side of the middle."""
    b = isle.b
    y = 0.4
    for i in range(-5, 5):
        printed(b, i * 4.0, i * 4.0 + 4.0, y, y + 0.05, -78.0, -74.0, SANDSTONE, "xo_clay", turn=i % 2, collide=False)
    box(b, -0.3, 0.3, y + 0.05, y + 0.1, -82.0, -70.0, MAGENTA, collide=False)
    for sx in (-1.0, 1.0):
        box(b, sx * 20.0, sx * 20.6, y, y + 0.06, -78.0, -70.0, TURQ, collide=False)
        # the end walls, open in the middle
        for z0, z1 in ((-78.0, -77.0), (-71.0, -70.0)):
            box(b, sx * 25.0, sx * 26.0, y, y + 3.0, z0, z1, CORAL)
            box(b, sx * 24.8, sx * 26.2, y + 3.0, y + 3.5, z0, z1, GOLD)
        _banner(b, sx * 23.4, y, -77.4, (MAGENTA, TURQ)[sx > 0], 9.0)
        _banner(b, sx * 23.4, y, -70.6, (SUN, CORAL)[sx > 0], 9.0)
    for sz in (-1.0, 1.0):
        # the ring: a stone eye held out over the alley from a stem on the bank
        wall = -76.0 + sz * 6.0
        box(b, -0.9, 0.9, 1.8, 9.0, wall, wall + sz * 1.1, TEZONTLE[1])
        box(b, -1.3, 1.3, 9.0, 9.7, wall - sz * 0.3, wall + sz * 1.4, LIME)
        box(b, -0.5, 0.5, 6.2, 7.0, wall - sz * 0.5, wall, TEZONTLE[1])
        for size, colour, w in ((3.4, GOLD, 2.2), (4.0, TEZONTLE[0], 1.5)):
            b.add("torus", [0.0, 6.6, wall - sz * 2.2], [size, w, size], colour, r=[0.0, 0.0, math.pi / 2.0], collide=False)
    b.rig("xo_ballgame", 0.0, y + 0.05, -76.0, half=17.0, wide=4.0, ring=6.6)


def _banner(b: ArenaArea, x: float, y: float, z: float, colour: str, h: float) -> None:
    b.cyl([x, y + h / 2.0, z], [0.5, h, 0.5], WOOD_DARK)
    b.sphere([x, y + h + 0.3, z], [0.9, 0.9, 0.9], GOLD)
    b.rig("xo_banner", x, y + h - 0.3, z, colour=colour, h=min(5.0, h * 0.55), seed=int(abs(x) + abs(z)))


# ============================================================== the workshops
def _workshops(isle: Isle) -> None:
    """Under the aqueduct, on the northern strips: in the west the obsidian
    workshop, in the east the feather weavers' hall -- one tall room each, a
    stair up to a roof terrace and from there onto the aqueduct."""
    for sx in (-1.0, 1.0):
        h = Half(isle, sx)
        y, lid, roof = PAD, 13.0, 14.2
        x0, x1, z0, z1 = 50.0, 78.0, -75.9, -57.0
        wall, trim = h.pick(("#ff8fb0", MAGENTA), ("#2f9f94", SUN))
        # ---- the floor, the walls and their doors
        h.box(x0 + 0.04, x1 - 0.04, TOWPATH - 0.3, y - 0.04, z0 + 0.04, z1 - 0.04, TEZONTLE[0])
        for i in range(6):
            for j in range(4):
                h.printed(x0 + 1.0 + 26.0 * i / 6.0, x0 + 1.0 + 26.0 * (i + 1) / 6.0, y, y + 0.06, z0 + 1.0 + 4.225 * j, z0 + 5.225 + 4.225 * j,
                          h.pick("#e8a23c", BASALT[1]), h.pick("xo_clay", "xo_shards"), turn=(i + j) % 4, collide=False)
        for x in (x0, x1 - 1.0):
            h.box(x, x + 1.0, y, lid, z0, -70.0, wall)
            h.box(x, x + 1.0, y, lid, -62.0, z1, wall)
            h.box(x, x + 1.0, y + 9.0, lid, -70.0, -62.0, wall)
        h.box(x0 + 1.0, x1 - 1.0, y, lid, z0, z0 + 1.0, wall)
        for a, c in ((x0 + 1.0, 53.0), (56.0, 60.0), (68.0, 72.0), (75.0, x1 - 1.0)):
            h.box(a, c, y, lid, z1 - 1.0, z1, wall)
        h.box(60.0, 68.0, y + 8.6, lid, z1 - 1.0, z1, wall)
        for a in (53.0, 72.0):
            # a window each side of the door, a flower box under it
            h.box(a, a + 3.0, y, y + 3.4, z1 - 1.0, z1, wall)
            h.box(a, a + 3.0, y + 7.0, lid, z1 - 1.0, z1, wall)
            h.box(a - 0.3, a + 3.3, y + 3.1, y + 3.4, z1, z1 + 0.86, WOOD)
            h.box(a - 0.3, a + 3.3, y + 7.0, y + 7.4, z1, z1 + 0.25, trim, collide=False)
            for e in (-0.8, 3.0):
                h.box(a + e, a + e + 0.8, y + 3.4, y + 7.0, z1, z1 + 0.16, trim, collide=False)
            bed(h.b, h.x(a), h.x(a + 3.0), z1 + 0.02, z1 + 0.84, y + 3.4, "mixed", h=0.4, trough=WOOD, heads=False)
        # door frames, painted
        for x, face in ((x0, "x-"), (x1, "x+")):
            e = -0.16 if face == "x-" else 0.16
            for a, c in ((-70.7, -70.0), (-62.0, -61.3)):
                h.box(x, x + e, y, y + 9.7, a, c, trim, collide=False)
            h.box(x, x + e, y + 9.0, y + 9.7, -70.0, -62.0, trim, collide=False)
            h.board(x + (0.1 if e > 0 else -0.1), y + 10.6, AQ, 7.6, 1.5, sign_decal(h.pick("FEATHER WEAVERS", "OBSIDIAN WORKS"), INK_DARK, "#ffe9a8", 5.1),
                    face, INK_DARK, t=0.2)
        for a, c in ((59.4, 60.0), (68.0, 68.6)):
            h.box(a, c, y, y + 9.2, z1, z1 + 0.16, trim, collide=False)
        h.box(60.0, 68.0, y + 8.6, y + 9.2, z1, z1 + 0.16, trim, collide=False)
        for k in range(3):
            h.board(56.4 + 7.6 * k, y + 6.0, z0 - 0.09, 5.4, 5.4, "xo_mural%d" % ((k + h.pick(1, 3)) % 4), "z-", LIME, t=0.16)
        # ---- the stair along the north wall, up through the roof
        sx0, sx1 = 54.0, 72.0
        h.flight("x", sx0, sx1, z0 + 1.0, -70.0, y, roof, h.pick(LIME, BASALT[2]), fill=y, rise=0.86)
        for a, c, d, e in ((x0, x1, -70.0, z1), (x0, 59.0, z0, -70.0), (72.0, x1, z0, -70.0), (59.0, 72.0, z0, z0 + 1.0)):
            h.box(a, c, lid, roof, d, e, LIME, studs=True)
        h.box(sx0 + 4.0, sx1 - 0.4, y + 3.2 + 2.2, y + 3.5 + 2.2, -69.95, -69.7, trim, collide=False)
        # the parapets round the roof, the wall the aqueduct rides on
        h.box(x0, x1, roof, AQUA - 1.4, AQ - 4.0, AQ + 4.0, TEZONTLE[1])
        for a, c, d, e in ((x0, x1, z0, z0 + 0.5), (x0, x1, z1 - 0.5, z1), (x0, x0 + 0.5, z0 + 0.5, -70.0),
                           (x0, x0 + 0.5, -62.0, z1 - 0.5), (x1 - 0.5, x1, z0 + 0.5, -70.0), (x1 - 0.5, x1, -62.0, z1 - 0.5),
                           (58.4, 58.9, z0 + 1.0, -70.0)):
            h.box(a, c, roof, roof + 1.1, d, e, wall)
        # steps from the roof up onto the aqueduct, north and south of it
        for k in range(2):
            h.box(73.6, 77.5, roof, roof + 0.87 * (k + 1), -72.4 + 1.2 * k, -71.2 + 1.2 * k, LIME)
            h.box(58.2, 62.8, roof, roof + 0.87 * (k + 1), -59.6 - 1.2 * (k + 1), -59.6 - 1.2 * k, LIME)
        # the roof garden
        bed(h.b, h.x(64.0), h.x(77.2), -59.4, -57.6, roof, h.pick("dahlia", "marigold"))
        # ---- inside
        h.box(x0 + 1.2, x1 - 1.2, lid - 0.5, lid - 0.2, -61.4, -61.0, GLOW, material="neon", collide=False)
        h.box(x0 + 1.2, x1 - 1.2, lid - 0.5, lid - 0.2, -58.4, -58.0, "#ffd98a", material="neon", collide=False)
        for x in (56.0, 64.0, 72.0):
            h.box(x - 0.35, x + 0.35, lid - 0.9, lid, -69.9, -58.1, WOOD_DARK)
        (_feathers if not h.west else _obsidian)(h, y, lid)


INK_DARK = "#2a1626"


def _obsidian(h: Half, y: float, lid: float) -> None:
    """The obsidian works: cores of black glass on the bench, blades in racks
    on the wall, the polishing wheel, the smoking mirror nobody lets you look
    into for long."""
    # the bench down the middle, cores and flakes on it
    h.box(56.0, 66.0, y + 1.7, y + 2.1, -66.8, -64.2, WOOD)
    for x in (56.6, 65.0):
        for z in (-66.4, -65.0):
            h.box(x, x + 0.5, y, y + 1.7, z, z + 0.5, WOOD_DARK)
    for k, (x, s) in enumerate(((57.4, 0.9), (59.6, 0.6), (61.8, 1.1), (64.4, 0.7))):
        h.shape("gem", x, y + 2.1 + s * 0.6, -65.8 + 0.4 * (k % 2), [s * 1.3, s * 1.8, s * 1.3], OBSIDIAN, material="metal", collide=False,
                r=[0.2 * k, 0.5 * k, 0.1])
    h.rig("xo_knapper", 61.0, y, -62.9, yaw=math.pi, bench=2.1)
    # racks of blades on the inner wall, a rack of clubs
    for z in (-73.4, -60.0):
        h.board(51.12, y + 5.4, z, 3.6, 5.2, "xo_blades", "x+", WOOD_DARK, t=0.24)
        h.board(76.88, y + 5.4, z, 3.6, 5.2, "xo_blades", "x-", WOOD_DARK, t=0.24)
    # the smoking mirror on its stand against the south wall
    h.box(69.6, 75.6, y, y + 0.7, -60.4, -58.0, BASALT[2])
    h.shape("cyl", 72.6, y + 4.5, -58.9, [6.6, 0.6, 6.6], GOLD, r=[math.pi / 2.0, 0.0, 0.0], material="metal")
    h.shape("cyl", 72.6, y + 4.5, -59.25, [5.6, 0.2, 5.6], OBSIDIAN, r=[math.pi / 2.0, 0.0, 0.0], material="metal", collide=False)
    h.box(70.6, 71.4, y + 0.7, y + 2.6, -59.4, -58.4, BASALT[0])
    h.box(73.8, 74.6, y + 0.7, y + 2.6, -59.4, -58.4, BASALT[0])
    h.rig("xo_mirror", 72.6, y + 4.5, -59.4, yaw=math.pi, r=2.7)
    # raw blocks and a heap of flakes
    for k, (x, z, s) in enumerate(((52.6, -59.2, 2.2), (54.9, -58.9, 1.6), (53.0, -61.0, 1.4), (75.6, -72.9, 2.4), (74.0, -71.4, 1.5))):
        h.box(x - s / 2.0, x + s / 2.0, y - 0.03, y + s * 0.9, z - s / 2.0, z + s / 2.0, OBSIDIAN, material="metal")
        h.box(x - s * 0.3, x + s * 0.34, y + s * 0.9, y + s * 1.25, z - s * 0.32, z + s * 0.3, "#2c2838", material="metal")
    # the polishing wheel
    h.box(68.4, 69.2, y, y + 2.6, -66.4, -64.6, WOOD_DARK)
    h.box(71.4, 72.2, y, y + 2.6, -66.4, -64.6, WOOD_DARK)
    h.rig("xo_grinder", 70.3, y + 2.7, -65.5, r=1.6)


def _feathers(h: Half, y: float, lid: float) -> None:
    """The feather weavers' hall: tall looms, capes on their stands, baskets
    of feathers by colour, the vats the thread is dyed in -- and one loom
    that is weaving this very island."""
    looms = ((58.0, -65.4, "xo_map"), (66.4, -65.4, "xo_cloth0"))
    for k, (x, z, cloth) in enumerate(looms):
        for e in (-2.6, 2.6):
            h.box(x + e - 0.25, x + e + 0.25, y, y + 7.4, z - 0.3, z + 0.3, WOOD_DARK)
            h.box(x + e - 0.4, x + e + 0.4, y, y + 0.4, z - 1.4, z + 1.4, WOOD_DARK)
        for yy in (y + 1.2, y + 6.8):
            h.box(x - 2.8, x + 2.8, yy, yy + 0.5, z - 0.35, z + 0.35, WOOD)
        for side in ("z+", "z-"):
            h.board(x, y + 4.2, z + (0.09 if side == "z+" else -0.09), 4.6, 5.1, cloth, side, LIME, t=0.1, collide=side == "z+")
        h.rig("xo_weaver", x, y, z + 2.2, yaw=math.pi, loom=1, seed=k)
    # capes on stands along the south wall, the capes' fans of feathers
    for k, (x, colours) in enumerate(((57.8, ("#1fbf6a", "#14a39a", GOLD)), (70.3, (MAGENTA, VIOLET, SUN)))):
        z = -58.9
        h.cyl(x, z, y, y + 3.4, 0.4, WOOD_DARK)
        h.box(x - 0.9, x + 0.9, y, y + 0.3, z - 0.6, z + 0.6, WOOD_DARK)
        for ring, (n, r, c) in enumerate(((13, 3.6, colours[0]), (11, 2.8, colours[1]), (9, 1.9, colours[2]))):
            for q in range(n):
                a = (q / (n - 1.0) - 0.5) * 2.7
                h.box(x + math.sin(a) * r * 0.55 - 0.24, x + math.sin(a) * r * 0.55 + 0.24, y + 4.0 + math.cos(a) * r * 0.55 - r * 0.5,
                      y + 4.0 + math.cos(a) * r * 0.55 + r * 0.5, z - 0.1 - ring * 0.12, z - 0.02 - ring * 0.12, c, collide=False,
                      r=[0.0, 0.0, -a])
    # the dye vats
    for k, (x, z, c) in enumerate(((53.4, -59.6, "#e8207a"), (74.0, -72.8, "#18b8c8"))):
        h.cyl(x, z, y, y + 2.0, 3.2, TEZONTLE[k])
        h.cyl(x, z, y + 2.0, y + 2.08, 2.7, c, material="neon", collide=False)
        h.rig("xo_steam", x, y + 2.2, z, colour=c, seed=k)
    # baskets of feathers, one colour to each
    for k, c in enumerate(("#1fbf6a", MAGENTA, SUN, "#2a8ae8")):
        xx, zz = 74.6 - 2.3 * (k % 2), -59.4 - 2.2 * (k // 2)
        h.cyl(xx, zz, y, y + 1.3, 1.9, WATTLE)
        for q in range(5):
            a = q * 1.26 + k
            h.box(xx + math.cos(a) * 0.45 - 0.12, xx + math.cos(a) * 0.45 + 0.12, y + 1.2, y + 3.0, zz + math.sin(a) * 0.45 - 0.05,
                  zz + math.sin(a) * 0.45 + 0.05, c, collide=False, r=[0.25 * math.sin(a), a, -0.25 * math.cos(a)])
    # cloth on the walls
    for z, d in ((-73.4, "xo_cloth1"), (-60.0, "xo_cloth2")):
        h.board(51.1, y + 5.6, z, 4.2, 6.4, d, "x+", LIME, t=0.16)
        h.board(76.9, y + 5.6, z, 4.2, 6.4, d, "x-", LIME, t=0.16)


# ================================================== the houses over the galleries
def _cellars(isle: Isle) -> None:
    """The potter's house in the west, the paper house in the east: a roof on
    posts over the stair down to the galleries."""
    for sx in (-1.0, 1.0):
        h = Half(isle, sx)
        y, lid = PAD, 10.8
        x0, x1, z0, z1 = 57.0, 82.0, 56.6, 75.4
        paint = h.pick(VIOLET, TEZONTLE[2])
        hole = (STAIR_HOLE[0], STAIR_HOLE[1], GALLERY[0], GALLERY[1])
        for r in carve((x0 + 1.0, x1, z0, z1), [(hole[0] - 0.6, hole[1], hole[2] - 0.6, hole[3] + 0.6)]):
            n = max(1, int(round((r[1] - r[0]) / 4.6)))
            m = max(1, int(round((r[3] - r[2]) / 4.6)))
            for i in range(n):
                for j in range(m):
                    h.printed(r[0] + (r[1] - r[0]) * i / n, r[0] + (r[1] - r[0]) * (i + 1) / n, y, y + 0.06,
                              r[2] + (r[3] - r[2]) * j / m, r[2] + (r[3] - r[2]) * (j + 1) / m, SANDSTONE,
                              h.pick("xo_tile", "xo_clay"), collide=False)
        # the back wall, posts, the kerb round the stair
        h.box(x0, x0 + 1.0, y, lid, z0, z1, h.pick("#a58be8", "#ff9a5c"))
        h.board(x0 - 0.09, y + 5.2, 66.0, 7.0, 7.0, h.pick("xo_mural3", "xo_mural0"), "x-", LIME, t=0.16)
        for x in (65.0, 73.0, 81.0):
            for z in (z0 + 0.6, z1 - 0.6):
                h.box(x - 0.6, x + 0.6, y, lid, z - 0.6, z + 0.6, paint)
                h.box(x - 0.9, x + 0.9, y, y + 0.7, z - 0.9, z + 0.9, GOLD)
                h.box(x - 0.9, x + 0.9, lid - 0.6, lid, z - 0.9, z + 0.9, GOLD, collide=False)
        h.box(hole[0] - 0.6, hole[0], y, y + 1.2, hole[2] - 0.6, hole[3] + 0.6, paint)
        for z in (hole[2] - 0.6, hole[3]):
            h.box(hole[0], hole[1], y, y + 1.2, z, z + 0.6, paint)
            h.box(hole[0], hole[1], y + 1.2, y + 1.4, z - 0.1, z + 0.7, GOLD)
        # the roof, stepped, tiled in the crop colours
        h.box(x0 - 0.8, x1 + 1.0, lid, lid + 0.7, z0 - 1.2, z1 + 1.2, CORAL_DARK)
        for k in range(4):
            e = 2.3 * (k + 1)
            h.box(x0 - 0.8 + 0.3 * k, x1 + 1.0 - 0.3 * k, lid + 0.7 + 0.85 * k, lid + 1.55 + 0.85 * k, z0 - 1.2 + e, z1 + 1.2 - e,
                  h.pick((MAGENTA, PINK), (CORAL, "#ff8a5a"))[k % 2])
        h.board(x1 + 1.1, lid + 0.35, 66.0, 9.0, 1.3, sign_decal(h.pick("PAPER HOUSE", "POTTER'S HOUSE"), INK_DARK, "#ffe9a8", 6.9),
                "x+", INK_DARK, t=0.2)
        # light down the stair
        for x in (54.0, 60.0, 66.0, 72.0):
            fy = HALL + (x - STAIR_X[0]) / (STAIR_X[1] - STAIR_X[0]) * (PAD - HALL)
            for z in (hole[2] + 0.02, hole[3] - 0.26):
                h.box(x - 0.6, x + 0.6, fy + 4.4, fy + 5.2, z, z + 0.24, h.pick("#ff9ad0", "#ffc060"), material="neon", collide=False)
        for x in (38.0, 44.0, 49.0):
            for z in (hole[2] + 0.02, hole[3] - 0.26):
                h.box(x - 0.6, x + 0.6, HALL + 5.0, HALL + 5.8, z, z + 0.24, GLOW, material="neon", collide=False)
        if h.west:
            # the kiln against the back wall, the wheels, the shelves of jars
            h.box(58.0, 61.0, y, y + 3.4, 63.4, 68.6, TEZONTLE[0])
            h.box(58.0, 60.4, y + 3.4, y + 4.8, 64.2, 67.8, TEZONTLE[2])
            h.box(58.0, 59.4, y + 4.8, lid, 65.2, 66.8, TEZONTLE[1])
            h.box(61.0, 61.08, y + 0.5, y + 2.4, 65.0, 67.0, "#ff7a1c", material="neon", collide=False)
            h.rig("xo_kiln", 61.1, y + 1.4, 66.0, side=h.sx)
            for k, (x, z) in enumerate(((67.0, 59.2), (74.6, 72.6))):
                h.rig("xo_potter", x, y, z, yaw=0.0 if z < 66.0 else math.pi, seed=k)
            for k, (x, z) in enumerate(((59.4, 58.2), (59.4, 60.4), (59.4, 71.8), (59.4, 73.8), (70.0, 58.0), (71.8, 73.9), (79.0, 58.2))):
                _jar(h, x, y, z, 1.0 + 0.2 * (k % 3), k)
            for z in (57.9, 74.1):
                h.board(62.0, y + 4.6, z, 5.0, 4.4, "xo_pots", "z+" if z < 66.0 else "z-", WOOD_DARK, t=0.5, collide=True)
        else:
            # tables of cut paper, lines of it hung to dry, piñatas
            for k, (x, z) in enumerate(((67.6, 59.0), (75.0, 73.0))):
                h.box(x - 2.4, x + 2.4, y + 1.9, y + 2.2, z - 1.0, z + 1.0, WOOD_PALE)
                for e in (-2.1, 2.1):
                    h.box(x + e - 0.2, x + e + 0.2, y, y + 1.9, z - 0.8, z + 0.8, WOOD)
                for q in range(4):
                    h.b.box([h.x(x - 1.6 + q * 1.05), y + 2.24 + 0.02 * q, z + 0.2 * (q % 2)], [1.0, 0.05, 1.3],
                            (MAGENTA, SUN, TURQ, VIOLET)[q], collide=False, r=[0.0, 0.2 * q - 0.3, 0.0])
                h.rig("xo_cutter", x, y, z + (1.9 if z < 66.0 else -1.9), yaw=math.pi if z < 66.0 else 0.0, seed=k)
            for k, x in enumerate((60.5, 66.0, 71.5, 77.0)):
                h.rig("xo_picado", x, lid - 0.3, z0 + 1.4, q=[x, lid - 0.3, z1 - 1.4], seed=20 + k)
            for k, (x, z) in enumerate(((69.0, 73.4), (77.4, 58.8), (61.0, 59.0))):
                h.rig("xo_pinata", x, lid - 0.2, z, seed=k, drop=3.0)
            h.board(58.07, y + 5.0, 66.0, 6.4, 6.4, "xo_paper0", "x+", LIME, t=0.14)


# ================================================================== the markets
def _markets(isle: Isle) -> None:
    """The market halls on the shores: in the west flowers, in the east fruit,
    tortillas and everything else.  Posts, a tall roof with a lantern of
    coloured glass down the middle, stalls you walk between."""
    for sx in (-1.0, 1.0):
        h = Half(isle, sx)
        y, lid = QUAY + 0.4, 12.0
        x0, x1, z0, z1 = 84.0, 108.0, 53.0, 80.0
        for i in range(6):
            for j in range(6):
                h.printed(x0 + 4.0 * i, x0 + 4.0 * i + 4.0, QUAY - 0.3, y, z0 + 4.5 * j, z0 + 4.5 * j + 4.5, SANDSTONE, "xo_clay",
                          turn=(i + j) % 2)
        for x in (x0 + 0.8, 92.0, 100.0, x1 - 0.8):
            for z in (z0 + 0.8, 62.0, 71.0, z1 - 0.8):
                inner = x in (92.0, 100.0)
                e = 0.54 if inner else 0.6
                h.box(x - e, x + e, y, lid if not inner else lid + 3.0, z - e, z + e, h.pick(CORAL, TURQ))
                h.box(x - 0.9, x + 0.9, y, y + 0.6, z - 0.9, z + 0.9, GOLD)
        # the roof: two slopes of stripes, the lantern between them
        for k in range(9):
            zz0, zz1 = z0 - 1.0 + k * 29.0 / 9.0, z0 - 1.0 + (k + 1) * 29.0 / 9.0
            c = h.pick((SUN, CORAL, "#ffe9b8"), (MAGENTA, "#ffe9b8", TURQ))[k % 3]
            h.box(x0 - 1.0, 88.0, lid, lid + 0.6, zz0, zz1, c)
            h.box(88.0, 91.4, lid + 0.6, lid + 1.4, zz0, zz1, c)
            h.box(100.6, 104.0, lid + 0.6, lid + 1.4, zz0, zz1, c)
            h.box(104.0, x1 + 1.0, lid, lid + 0.6, zz0, zz1, c)
            h.box(91.4, 100.6, lid + 3.0, lid + 3.6, zz0, zz1, c)
            for x in (91.4, 100.3):
                h.box(x, x + 0.3, lid + 1.4, lid + 3.0, zz0 + 0.2, zz1 - 0.2, (MAGENTA, SUN, TURQ, CORAL)[k % 4], material="glass",
                      alpha=0.62, collide=False)
        for x in (88.0, 104.0):
            h.box(x - 0.3, x + 0.3, lid - 0.5, lid, z0, z1, WOOD_DARK, collide=False)
        # the back wall to the lake, painted
        h.box(x1 - 0.2, x1 + 0.4, y, lid, 57.0, 76.0, h.pick(LIME, "#ffd0e0"))
        for k in range(3):
            h.board(x1 - 0.27, y + 5.2, 60.4 + 6.1 * k, 5.4, 6.2, "xo_mural%d" % ((k + h.pick(2, 1)) % 4), "x-", LIME, t=0.14)
            h.board(x1 + 0.47, y + 5.2, 60.4 + 6.1 * k, 5.4, 6.2, "xo_sun", "x+", CORAL, t=0.14)
        h.board(x0 - 1.1, lid + 1.4, 66.5, 11.0, 2.0, sign_decal(h.pick("MERCADO", "FLOWER MARKET"), INK_DARK, "#ffe9a8", 5.5), "x-",
                INK_DARK, t=0.24)
        h.box(x0 - 1.0, x0 - 0.7, lid + 0.6, lid + 2.5, 60.8, 72.2, GOLD)
        # the stalls: a counter each, what is on it, somebody behind it
        for k, (x, z) in enumerate(((88.0, 57.6), (88.0, 66.4), (88.0, 75.4), (96.0, 57.6), (96.0, 75.4), (104.0, 57.6), (104.0, 75.4))):
            _stall(h, x, y, z, k)
        for k, x in enumerate((88.0, 96.0, 104.0)):
            h.rig("xo_picado", x, lid - 0.6, z0 + 0.8, q=[x, lid - 0.6, z1 - 0.8], seed=40 + k)
        if h.west:
            # buckets of flowers all over the floor between them
            for k, (x, z) in enumerate(((92.4, 59.6), (99.6, 59.6), (92.4, 73.2), (99.6, 73.2), (105.6, 63.6), (105.8, 66.4), (105.6, 69.4),
                                        (84.6, 62.0), (84.6, 71.2))):
                _bucket(h, x, y, z, k)
        else:
            h.rig("xo_griddle", 105.6, y, 69.6, yaw=math.pi, top=2.42, out=3.2)
            h.cyl(105.6, 66.4, y, y + 2.2, 3.4, TEZONTLE[0])
            h.cyl(105.6, 66.4, y + 2.2, y + 2.4, 3.2, "#3a3236")
            for k, (x, z) in enumerate(((92.4, 59.6), (99.6, 73.2))):
                _jar(h, x, y, z, 1.4, k + 1)
            for k, (x, z) in enumerate(((92.0, 66.5), (100.0, 62.0))):
                h.rig("xo_pinata", x, lid + 2.8, z, seed=5 + k, drop=4.6)


def _stall(h: Half, x: float, y: float, z: float, k: int) -> None:
    """A market stall: a counter with a cloth over it, crates of what it
    sells, an awning over the seller."""
    cloth = ("xo_cloth0", "xo_cloth1", "xo_cloth2")[k % 3]
    face = 1.0 if z < 60.0 else -1.0
    if 60.0 < z < 72.0:
        face = 1.0
    h.box(x - 2.6, x + 2.6, y, y + 2.0, z - 0.9, z + 0.9, WOOD)
    h.board(x, y + 1.1, z + face * 0.98, 5.0, 1.7, cloth, "z+" if face > 0 else "z-", LIME, t=0.12)
    goods = (("#ff8a14", "#ffb524"), ("#e5281c", "#ff5a3a"), ("#7ac83c", "#4fa02c"), ("#ffd84a", "#ffe88a"), (MAGENTA, PINK), ("#a55ae8", "#c884ff"))
    kinds = ("marigold", "dahlia", "coxcomb", "mixed")
    for q in range(3):
        xx = x - 1.7 + 1.7 * q
        if h.west:
            bed(h.b, h.x(xx - 0.75), h.x(xx + 0.75), z - 0.75, z + 0.75, y + 2.0, kinds[(k + q) % 4], h=0.35, trough=WOOD_PALE, heads=q == 1)
        else:
            a, c = goods[(k * 2 + q) % len(goods)]
            h.box(xx - 0.75, xx + 0.75, y + 2.0, y + 2.4, z - 0.75, z + 0.75, WOOD_PALE)
            for i in range(9):
                h.shape("sph", xx - 0.45 + 0.45 * (i % 3), y + 2.55 + 0.1 * ((i * 3 + q) % 2), z - 0.45 + 0.45 * (i // 3), [0.5, 0.5, 0.5],
                        a if (i + q) % 2 else c, collide=False)
    h.rig("xo_seller", x, y, z - face * 1.9, yaw=0.0 if face > 0 else math.pi, seed=k + (0 if h.west else 7))


def _bucket(h: Half, x: float, y: float, z: float, k: int) -> None:
    kind = ("marigold", "dahlia", "coxcomb", "mixed", "lily")[k % 5]
    colours = CROPS[kind][1]
    h.cyl(x, z, y, y + 1.3, 1.7, (TURQ, CORAL, VIOLET, SUN)[k % 4])
    for q in range(6):
        a = q * 1.047 + k
        r = 0.75 if q else 0.0
        h.shape("sph", x + math.cos(a) * r, y + 1.75 + 0.2 * (q % 2), z + math.sin(a) * r, [1.0, 0.8, 1.0], colours[1 + (q + k) % (len(colours) - 1)],
                collide=False, r=[0.0, 0.3 + q, 0.0])


# ================================================================= the avenues
def _tiles(h: Half, x0: float, x1: float, z0: float, z1: float, y: float, decal: str, colour: str, size: float = 4.0,
           thick: float = 0.06) -> None:
    """A paving of printed squares laid on the ground."""
    n, m = max(1, int(round((x1 - x0) / size))), max(1, int(round((z1 - z0) / size)))
    for i in range(n):
        for j in range(m):
            h.printed(x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n, y, y + thick, z0 + (z1 - z0) * j / m,
                      z0 + (z1 - z0) * (j + 1) / m, colour, decal, turn=(i + j) % 2, collide=False)


def _row(isle: Isle) -> None:
    """Painters' Row, north of the marigold lane: three houses to a side,
    each its own colours, flower pots on every sill.  The middle one is a
    mask maker's, open at the front and at the back."""
    y = QUAY
    for sx in (-1.0, 1.0):
        h = Half(isle, sx)
        _tiles(h, 50.0, 82.0, -20.0, -12.0, y, "xo_clay", SANDSTONE)
        plots = ((50.0, 59.4, 9.4, h.pick("#ffb02a", "#28b7d8"), h.pick(MAGENTA, SUN)),
                 (60.2, 69.8, 11.2, h.pick("#ff6fa8", "#ff7a4a"), h.pick(SUN, TURQ_DARK)),
                 (70.6, 80.0, 8.8, h.pick("#58c26a", "#b06ae8"), h.pick(CORAL, SUN)))
        for k, (x0, x1, high, wall, trim) in enumerate(plots):
            z0, z1 = -31.4, -21.0
            top = y + high
            mid = (x0 + x1) / 2.0
            if k == 1:
                # the mask maker's: walk through it
                for zz, face in ((z1 - 0.9, "z+"), (z0, "z-")):
                    h.box(x0, mid - 2.8, y, top, zz, zz + 0.9, wall)
                    h.box(mid + 2.8, x1, y, top, zz, zz + 0.9, wall)
                    h.box(mid - 2.8, mid + 2.8, y + 8.2, top, zz, zz + 0.9, wall)
                for x in (x0, x1 - 0.9):
                    h.box(x, x + 0.9, y, top, z0 + 0.9, z1 - 0.9, wall)
                _tiles(h, x0 + 0.9, x1 - 0.9, z0 + 0.9, z1 - 0.9, y, "xo_tile", LIME, 3.9)
                for x, face in ((x0 + 0.96, "x+"), (x1 - 0.96, "x-")):
                    for zz in (-28.6, -23.8):
                        h.board(x, y + 5.0, zz, 4.2, 5.6, "xo_masks", face, "#7a2a5a", t=0.14)
                h.box(x0 + 1.0, x0 + 2.6, y, y + 2.0, -27.4, -25.0, WOOD)
                h.rig("xo_carver", x0 + 3.6, y, -26.2, yaw=-math.pi / 2.0, bench=2.0)
                h.box(mid - 3.0, mid + 3.0, y + 8.4, y + 8.7, z0 + 0.9, z0 + 1.2, "#ffd98a", material="neon", collide=False)
            else:
                h.box(x0, x1, y, top, z0, z1, wall)
                # a door and its step, two shuttered windows, a balcony of pots
                h.board(mid, y + 3.6, z1 + 0.09, 4.0, 7.0, "xo_door", "z+", trim, t=0.18)
                h.box(mid - 2.4, mid + 2.4, y + 7.2, y + 7.8, z1, z1 + 0.4, trim, collide=False)
                for e in (-3.2, 3.2):
                    h.board(mid + e, y + 4.6, z1 + 0.08, 1.9, 3.0, "xo_window", "z+", trim, t=0.16)
                    h.box(mid + e - 1.2, mid + e + 1.2, y + 2.6, y + 3.0, z1, z1 + 0.8, trim)
                    bed(h.b, h.x(mid + e - 1.0), h.x(mid + e + 1.0), z1 + 0.05, z1 + 0.75, y + 3.0, ("marigold", "dahlia")[k // 2], h=0.25,
                        trough=WOOD, heads=False)
                h.board(mid, y + 4.4, z0 - 0.08, 6.4, 5.0, "xo_mural%d" % ((k + h.pick(0, 2)) % 4), "z-", LIME, t=0.16)
            # the roof: a parapet with a stepped middle, tiles, pots along it
            h.box(x0, x1, top, top + 0.6, z0, z1, trim)
            for d, e in ((z0, z0 + 0.6), (z1 - 0.6, z1)):
                h.box(x0, x1, top + 0.6, top + 1.8, d, e, wall)
                h.box(mid - 2.4, mid + 2.4, top + 1.8, top + 3.0, d, e, wall)
                h.box(mid - 1.2, mid + 1.2, top + 3.0, top + 4.0, d, e, trim)
            for x in (x0, x1 - 0.6):
                h.box(x, x + 0.6, top + 0.6, top + 1.8, z0 + 0.6, z1 - 0.6, wall)
            for q in range(3):
                _jar(h, x0 + 2.0 + q * 2.7, top + 0.6, z0 + 3.0 + (q % 2) * 4.0, 0.9, k + q)
            h.board(mid, top + 1.5, z1 + 0.05, 3.0, 2.2, "xo_sun", "z+", CORAL, t=0.1)
        h.board(65.0, y + 9.6, -20.93, 7.0, 1.4, sign_decal(h.pick("MASKS", "CARETAS"), INK_DARK, "#ffe9a8", 5.0), "z+", INK_DARK, t=0.18)
        # lamps along the street, garlands across it
        for k, x in enumerate((50.6, 60.0, 70.2, 81.0)):
            _lamp(h, x, y, -13.0, k)
        for k, x in enumerate((55.0, 65.0, 75.0)):
            h.rig("xo_picado", x, y + 8.6, -20.7, q=[x, y + 7.2, -13.0], seed=60 + k)
        for k, x in enumerate((55.0, 65.0, 75.0)):
            h.cyl(x, -13.0, y, y + 7.4, 0.4, WOOD_DARK)


def _arcade(isle: Isle) -> None:
    """The Garland Arcade, south of the marigold lane: a long porch where the
    garlands are strung, a roof terrace over it with a stair up inside."""
    y, lid = QUAY, 10.6
    for sx in (-1.0, 1.0):
        h = Half(isle, sx)
        x0, x1, z0, z1 = 48.6, 80.6, 20.6, 31.4
        _tiles(h, 50.0, 82.0, 12.0, 20.0, y, "xo_clay", SANDSTONE)
        _tiles(h, x0, x1, 20.6, 25.4, y, "xo_tile", LIME, 4.8)
        paint = h.pick(TURQ, MAGENTA)
        n = 5
        for k in range(n):
            x = x0 + 0.7 + (x1 - x0 - 1.4) * k / (n - 1.0)
            h.box(x - 0.7, x + 0.7, y, lid, z0, z0 + 1.4, paint)
            h.box(x - 1.0, x + 1.0, y, y + 0.8, z0 - 0.3, z0 + 1.7, GOLD)
            h.box(x - 1.0, x + 1.0, lid - 0.7, lid, z0 - 0.3, z0 + 1.7, GOLD, collide=False)
            if k < n - 1:
                step = (x1 - x0 - 1.4) / (n - 1.0)
                # an arch of flowers from post to post
                m = 9
                for q in range(m):
                    a = math.pi * (q + 0.5) / m
                    fx, fy = x + step / 2.0 - math.cos(a) * (step / 2.0 - 0.9), lid - 3.0 + math.sin(a) * 2.6
                    h.shape("sph", fx, fy, z0 + 0.7, [1.3, 1.1, 1.3], (MARIGOLD[q % 3], MARIGOLD[(q + 1) % 3], MAGENTA)[(q + k) % 3],
                            collide=False, r=[0.0, 0.3 + q, 0.0])
        # the back wall, its murals to the lane behind
        h.box(x0, x1, y, lid, z1 - 0.9, z1, h.pick("#ffcf5a", "#ff9ac0"))
        for k in range(4):
            h.board(x0 + 4.4 + 7.8 * k, y + 4.8, z1 + 0.09, 6.0, 5.6, "xo_mural%d" % ((k + h.pick(1, 0)) % 4), "z+", LIME, t=0.16)
        # the stair along the back wall, the terrace it comes out on
        h.flight("x", x0 + 1.4, x0 + 15.4, 25.5, z1 - 0.9, y, lid + 0.8, SANDSTONE, fill=y, rise=0.86)
        for a, c, d, e in ((x0, x1, z0, 25.5), (x0 + 15.4, x1, 25.5, z1), (x0, x0 + 5.6, 25.5, z1), (x0 + 5.6, x0 + 15.4, z1 - 0.9, z1)):
            h.box(a, c, lid, lid + 0.8, d, e, (LIME, SANDSTONE)[int(a) % 2], studs=True)
        r = lid + 0.8
        for a, c, d, e in ((x0, x1, z0, z0 + 0.5), (x0, x1, z1 - 0.5, z1), (x0, x0 + 0.5, z0 + 0.5, z1 - 0.5), (x1 - 0.5, x1, z0 + 0.5, z1 - 0.5),
                           (x0 + 5.1, x0 + 5.6, 25.5, z1 - 0.9), (x0 + 5.6, x0 + 15.4, 25.0, 25.5)):
            h.box(a, c, r, r + 1.1, d, e, paint)
        for k in range(2):
            bx = x0 + 17.0 + 7.6 * k
            bed(h.b, h.x(bx), h.x(bx + 5.6), 29.2, 30.8, r, ("coxcomb", "marigold")[k])
        # a pergola over the terrace, a table under it
        for x in (x0 + 17.0, x0 + 30.4):
            for z in (22.4, 28.0):
                h.cyl(x, z, r, r + 8.4, 0.6, WOOD_DARK)
        for z in (22.4, 28.0):
            h.box(x0 + 16.4, x0 + 31.0, r + 8.4, r + 8.8, z - 0.3, z + 0.3, WOOD)
        for k in range(8):
            x = x0 + 17.4 + 1.8 * k
            h.box(x, x + 0.5, r + 8.8, r + 9.1, 21.6, 28.8, WOOD_PALE)
            h.shape("sph", x + 0.9, r + 9.3, 23.0 + (k * 3) % 5, [2.6, 1.0, 2.6], (MAGENTA, PINK, "#d61f9a")[k % 3], collide=False, r=[0.0, 0.4 + k, 0.0])
        h.box(x0 + 21.6, x0 + 25.6, r + 1.7, r + 2.0, 24.2, 26.2, WOOD_PALE)
        h.box(x0 + 23.2, x0 + 24.0, r, r + 1.7, 24.8, 25.6, WOOD)
        for k in range(2):
            h.rig("xo_garlander", x0 + 9.0 + 14.0 * k, y, 22.9, yaw=math.pi, seed=k + (3 if h.west else 0))
            h.box(x0 + 8.0 + 14.0 * k, x0 + 10.0 + 14.0 * k, y, y + 1.2, 21.9, 22.5, WOOD)
            _bucket(h, x0 + 11.6 + 14.0 * k, y, 23.4, k)
        for k, x in enumerate((50.6, 60.0, 70.2, 81.0)):
            _lamp(h, x, y, 13.0, k)


def _lamp(h: Half, x: float, y: float, z: float, k: int = 0) -> None:
    """A street lamp: a painted post, a lantern like a flower bud."""
    h.box(x - 0.6, x + 0.6, y, y + 0.7, z - 0.6, z + 0.6, TEZONTLE[1])
    h.cyl(x, z, y + 0.7, y + 6.2, 0.5, (TURQ_DARK, MAGENTA, CORAL_DARK)[k % 3])
    h.box(x - 0.6, x + 0.6, y + 6.2, y + 6.5, z - 0.6, z + 0.6, GOLD)
    h.box(x - 0.45, x + 0.45, y + 6.5, y + 7.6, z - 0.45, z + 0.45, "#ffe7a0", material="neon")
    h.box(x - 0.7, x + 0.7, y + 7.6, y + 7.9, z - 0.7, z + 0.7, GOLD)
    h.shape("cone", x, y + 8.4, z, [1.0, 1.0, 1.0], (TURQ, PINK, SUN)[k % 3])


# ================================================================== the shores
def _plazas(isle: Isle) -> None:
    """Where the crews come ashore: south of each channel a plaza with the
    calendar of flowers laid in tiles and a painted beast on guard; north of
    it the boat painters' yard."""
    for sx in (-1.0, 1.0):
        h = Half(isle, sx)
        y = QUAY
        # ---- the calendar: four quarters of one wheel
        cx, cz, r = 96.0, 24.6, 11.0
        for i, (dx, dz, turn) in enumerate(((0.0, 0.0, 0), (0.0, -r, 1), (-r, -r, 2), (-r, 0.0, 3))):
            h.printed(cx + dx, cx + dx + r, y, y + 0.08, cz + dz, cz + dz + r, LIME, "xo_calendar", turn=turn if sx > 0 else (3, 2, 1, 0)[i],
                      collide=False)
        for k in range(12):
            a = k * math.tau / 12.0 + 0.26
            x, z = cx + math.sin(a) * 13.4, cz + math.cos(a) * 13.4
            if 82.5 < x < 109.5 and 9.6 < z < 37.4 and not (x > 104.0 and z < 20.0):
                h.box(x - 1.0, x + 1.0, y, y + 1.0, z - 1.0, z + 1.0, (CORAL, TURQ, SUN)[k % 3])
                h.shape("sph", x, y + 1.7, z, [1.9, 1.7, 1.9], (LEAF[k % 3]))
                h.shape("sph", x + 0.3, y + 2.6, z, [0.9, 0.7, 0.9], (MAGENTA, SUN, PINK)[k % 3], collide=False, r=[0.0, 0.5, 0.0])
        h.rig("xo_dancers" if h.west else "xo_marimba", cx, y + 0.08, cz, r=7.4, side=h.sx)
        # ---- the beast on guard over the way in
        _beast(h, 87.0, y, 34.0)
        # ---- the flower arch over the head of each walkway
        for zc, name in ((15.0, h.pick("BIENVENIDOS", "WELCOME ASHORE")), (-15.0, h.pick("XOCHI GARDENS", "XOCHI GARDENS"))):
            for z in (zc - 4.6, zc + 4.6):
                h.box(108.4, 110.0, y, y + 9.6, z - 0.8, z + 0.8, (MAGENTA, TURQ)[zc < 0])
                h.box(108.1, 110.3, y, y + 0.9, z - 1.1, z + 1.1, GOLD)
            h.box(108.6, 109.8, y + 9.6, y + 11.6, zc - 5.6, zc + 5.6, SUN)
            for face, e in (("x+", 0.08), ("x-", -0.08)):
                h.board(109.2 + (0.6 if e > 0 else -0.6) + e, y + 10.6, zc, 10.4, 1.7, sign_decal(name, INK_DARK, "#ffe9a8", 6.1), face,
                        INK_DARK, t=0.16)
            for q in range(17):
                a = math.pi * q / 16.0
                h.shape("sph", 109.2, y + 11.6 + math.sin(a) * 2.6, zc - math.cos(a) * 5.4, [1.6, 1.4, 1.6],
                        (MARIGOLD[q % 3], MAGENTA, MARIGOLD[(q + 1) % 3], PINK)[q % 4], collide=False, r=[0.0, 0.4 + q, 0.0])
        # ---- the painters' yard: a boat on trestles half painted, its arch
        # leaning on the shed, pots of paint, poles
        _boat_hull(h, 95.0, y + 2.0, -30.0, 13.0, 4.6, h.pick((CORAL, SUN), (TURQ, MAGENTA)), bare=0.45)
        for x in (90.6, 99.4):
            h.box(x - 0.4, x + 0.4, y, y + 2.0, -32.4, -27.6, WOOD_DARK)
        for k, c in enumerate((MAGENTA, SUN, TURQ, CORAL, VIOLET)):
            x, z = 89.0 + 1.9 * k, -25.4 + 0.5 * (k % 2)
            h.cyl(x, z, y, y + 1.1, 1.2, "#c9ccd2", material="metal")
            h.cyl(x, z, y + 1.1, y + 1.16, 1.0, c, collide=False)
        h.rig("xo_painter", 95.8, y, -25.9, yaw=math.pi, seed=int(h.sx + 2))
        # the shed behind it
        sx0, sx1, sz0, sz1 = 83.4, 88.6, -37.4, -24.0
        h.box(sx0, sx0 + 0.7, y, y + 8.6, sz0, sz1, h.pick("#28b7d8", "#ffb02a"))
        h.box(sx0 + 0.7, sx1, y, y + 8.6, sz0, sz0 + 0.7, h.pick("#28b7d8", "#ffb02a"))
        for z in (-30.6, sz1 - 0.7):
            h.box(sx1 - 0.7, sx1, y, y + 8.6, z, z + 0.7, WOOD_DARK)
        h.box(sx0 - 0.5, sx1 + 0.9, y + 8.6, y + 9.2, sz0 - 0.5, sz1 + 0.5, CORAL)
        h.box(sx0 + 0.6, sx1 - 0.2, y + 9.2, y + 10.0, sz0 - 0.5, sz1 + 0.5, CORAL_DARK)
        h.board(sx0 + 0.78, y + 4.8, -30.6, 5.6, 5.0, "xo_pots", "x+", WOOD_DARK, t=0.14)
        for k in range(5):
            h.rod((84.6 + 0.3 * k, y + 0.1, -25.0 - 0.7 * k), (84.3, y + 8.4, -25.4 - 0.7 * k), 0.26, (WOOD, WOOD_PALE)[k % 2])
        for k, (x, z, w) in enumerate(((104.6, -34.8, 2.4), (107.2, -34.2, 2.0), (105.8, -31.9, 1.8))):
            h.box(x - w / 2.0, x + w / 2.0, y, y + w, z - w / 2.0, z + w / 2.0, WOOD_PALE, decal="planks")
        for k, z in enumerate((-9.6, 9.6, 36.6, -37.0)):
            _lamp(h, 100.0, y, z, k)


def _beast(h: Half, x: float, y: float, z: float) -> None:
    """A painted beast out of somebody's dream, all of blocks and patterns:
    in the west a tortoise with a rabbit's ears, in the east a jaguar with a
    moth's wings.  It stands on a drum of tiles; a rig turns its head."""
    h.box(x - 3.6, x + 3.6, y, y + 1.2, z - 3.0, z + 3.0, TURQ_DARK)
    h.box(x - 3.0, x + 3.0, y + 1.2, y + 1.9, z - 2.4, z + 2.4, SUN)
    f = y + 1.9
    main, spot, leg = h.pick(("#ff7a1c", "xo_dream0", VIOLET), ("#18b8c8", "xo_dream1", MAGENTA))
    for e in (-1.7, 1.7):
        for d in (-1.2, 1.2):
            h.printed(x + e - 0.6, x + e + 0.6, f, f + 2.6, z + d - 0.55, z + d + 0.55, leg, spot)
    h.printed(x - 2.6, x + 2.6, f + 2.6, f + 5.6, z - 1.7, z + 1.7, main, spot)
    if h.west:
        h.printed(x - 2.0, x + 2.0, f + 5.6, f + 7.4, z - 1.3, z + 1.3, "#3ac85a", spot)
        h.printed(x - 1.2, x + 1.2, f + 7.4, f + 8.2, z - 0.9, z + 0.9, SUN, spot)
    else:
        for e in (-1.0, 1.0):
            h.box(x - 1.4, x + 1.0, f + 4.6, f + 9.4, z + e * 2.2 - 0.12, z + e * 2.2 + 0.12, MAGENTA, collide=False, r=[e * 0.5, 0.0, 0.1])
            h.box(x - 1.9, x - 0.2, f + 4.0, f + 7.2, z + e * 2.4 - 0.1, z + e * 2.4 + 0.1, SUN, collide=False, r=[e * 0.6, 0.0, 0.3])
    h.rig("xo_beast", x + 2.6, f + 5.0, z, yaw=math.pi / 2.0, beast=0 if h.west else 1)


def _boat_hull(h: Half, x: float, y: float, z: float, long: float, wide: float, paints: Sequence[str], bare: float = 0.0,
               benches: bool = False, arch: str = "", along: str = "x") -> None:
    """A flat canal boat (its bottom at ``y``), square ended, its ends lifted;
    ``bare`` is how much of its length has no paint on yet, ``arch`` the name
    on the flower arch at its bow."""
    def put(u0, u1, y0, y1, v0, v1, c, **kw):
        if along == "x":
            return h.box(x + u0, x + u1, y0, y1, z + v0, z + v1, c, **kw)
        return h.box(x + v0, x + v1, y0, y1, z + u0, z + u1, c, **kw)
    hl, hw = long / 2.0, wide / 2.0
    split = hl - long * bare
    put(-hl + 1.2, hl - 1.2, y, y + 0.5, -hw + 0.3, hw - 0.3, WOOD)
    for a, c, paint in ((-hl, split, paints[0]), (split, hl, WOOD_PALE)):
        if c - a < 0.1:
            continue
        for v in (-1.0, 1.0):
            put(a, c, y + 0.4, y + 1.7, v * hw, v * (hw - 0.4), paint)
            put(a, c, y + 1.7, y + 2.0, v * (hw + 0.12), v * (hw - 0.5), paints[1] if paint != WOOD_PALE else WOOD)
    for u0, u1, paint in ((-hl, -hl + 1.2, paints[1]), (hl - 1.2, hl, paints[1] if not bare else WOOD_PALE)):
        put(u0, u1, y + 0.5, y + 1.9, -hw + 0.4, hw - 0.4, paint)
    if benches:
        for v in (-1.0, 1.0):
            put(-hl + 2.4, hl - 4.0, y + 0.5, y + 1.3, v * (hw - 0.4), v * (hw - 1.5), WOOD_PALE)
    if arch:
        u = hl - 2.4
        for v in (-1.0, 1.0):
            put(u - 0.25, u + 0.25, y + 2.0, y + 8.2, v * (hw - 0.1), v * (hw - 0.5), paints[1])
        put(u - 0.3, u + 0.3, y + 7.4, y + 9.0, -hw, hw, paints[0])
        for q in range(9):
            a = math.pi * q / 8.0
            fy, fv = y + 9.0 + math.sin(a) * 1.5, -math.cos(a) * hw
            pos = (x + u, fy, z + fv) if along == "x" else (x + fv, fy, z + u)
            h.shape("sph", pos[0], pos[1], pos[2], [1.2, 1.1, 1.2], (MARIGOLD[q % 3], MAGENTA, PINK)[q % 3], collide=False, r=[0.0, 0.3 + q, 0.0])
        for face, e in ((("x+", 0.38), ("x-", -0.38)) if along == "x" else (("z+", 0.38), ("z-", -0.38))):
            px, pz = (x + u + e, z) if along == "x" else (x, z + u + e)
            h.board(px, y + 8.2, pz, wide - 0.4, 1.4, sign_decal(arch, "#fff4d8", "#b3155c", (wide - 0.4) / 1.4), face, "#fff4d8", t=0.12)


# =================================================================== the trees
def _trees(isle: Isle) -> None:
    """Grandmother and Grandfather: two cypresses older than the lake, one on
    each northern hill.  A hollow at the foot, a stair up to a deck round the
    trunk, and from the deck a plank bridge over lane 1 to the aqueduct."""
    b = isle.b
    for sx in (-1.0, 1.0):
        h = Half(isle, sx)
        rng = random.Random(400 + int(sx))
        y, cx, cz = 7.6, 70.0, -117.0
        bark = ("#8f6a48", "#7d5a3c", "#9c7852")
        # the trunk, hollow at the foot, a door in the south of it
        for a, c, d, e in ((-5.0, 5.0, -5.0, -3.6), (-5.0, -3.6, -3.6, 5.0), (3.6, 5.0, -3.6, 5.0), (-3.6, -2.6, 3.6, 5.0), (2.6, 3.6, 3.6, 5.0)):
            h.box(cx + a, cx + c, y, y + 9.2, cz + d, cz + e, bark[0])
        h.box(cx - 2.6, cx + 2.6, y + 8.2, y + 9.2, cz + 3.6, cz + 5.0, bark[1])
        h.box(cx - 5.0, cx + 5.0, y + 9.2, 32.0, cz - 5.0, cz + 5.0, bark[0])
        for a, c, d, e, top in ((-6.2, -5.0, -3.0, 2.4, 24.0), (5.0, 6.4, -2.0, 3.4, 21.0), (-3.4, 2.0, -6.2, -5.0, 27.0), (-4.4, -2.8, 5.0, 6.0, 15.0),
                                (3.0, 4.6, 5.0, 6.2, 13.4)):
            h.box(cx + a, cx + c, y, top, cz + d, cz + e, bark[1])
        h.box(cx - 4.0, cx + 4.2, 32.0, 38.0, cz - 4.0, cz + 3.8, bark[2])
        # the roots: stepped ridges running out down the hill
        for a, n in ((0.5, 5), (1.35, 4), (2.2, 5), (3.6, 4), (4.4, 5), (5.5, 4)):
            for q in range(n):
                r = 6.4 + q * 2.3
                x, z = cx + math.sin(a + q * 0.1) * r, cz + math.cos(a + q * 0.1) * r
                if z > cz + 4.0 and abs(x - cx) < 5.6:
                    continue
                if x < 61.0 and z > -124.0:
                    continue
                gy = h.floor(x, z, 12.0)
                tall = max(0.7, 3.4 - q * 0.75)
                if gy < 0.0:
                    continue
                h.box(x - 1.3, x + 1.3, gy, gy + tall, z - 1.3, z + 1.3, bark[(q + n) % 3])
        # inside: moss, a lamp, an owl's shelf
        h.box(cx - 3.6, cx + 3.6, y, y + 0.08, cz - 3.6, cz + 3.6, LEAF[0], collide=False)
        h.box(cx - 2.4, cx + 2.4, y, y + 1.6, cz - 3.6, cz - 2.2, bark[2])
        for e in (-3.6, 3.3):
            h.box(cx + e, cx + e + 0.3, y + 4.2, y + 5.4, cz - 1.0, cz + 0.2, "#ffd27a", material="neon", collide=False)
        # the deck round the trunk
        dk = AQUA
        for a, c, d, e in ((-10.0, 10.0, 5.0, 10.0), (-10.0, 10.0, -10.0, -5.0), (-10.0, -5.0, -5.0, 5.0), (5.0, 10.0, -5.0, 5.0)):
            h.box(cx + a, cx + c, dk - 0.6, dk, cz + d, cz + e, (WOOD_PALE, "#c48f54")[int(d) % 2], studs=True)
        for a, d in ((-9.4, -9.4), (9.4, -9.4), (-9.4, 9.4), (9.4, 9.4)):
            gy = h.floor(cx + a, cz + d, 12.0)
            h.cyl(cx + a, cz + d, gy, dk - 0.6, 1.0, WOOD_DARK)
        # rails, open where the stair comes up and where the bridge goes off
        for a, c, d, e in ((-10.0, -3.2, 9.6, 10.0), (3.2, 10.0, 9.6, 10.0), (9.6, 10.0, -9.6, 9.6), (-9.6, 9.6, -10.0, -9.6), (-10.0, -9.6, -3.6, 9.6)):
            h.box(cx + a, cx + c, dk, dk + 1.2, cz + d, cz + e, h.pick(MAGENTA, TURQ))
        # the stair up the outer side of it
        h.flight("z", -106.6, cz - 4.2, 54.4, 60.0, y, dk, WOOD_PALE, fill=y, rise=0.86)
        h.box(54.4, 60.0, dk - 0.6, dk, cz - 10.0, cz - 4.2, WOOD_PALE, studs=True)
        h.box(54.4, 60.0, y, dk - 0.6, cz - 10.0, cz - 4.2, WOOD_DARK)
        h.box(54.4, 54.8, dk, dk + 1.2, cz - 10.0, cz - 4.2, h.pick(MAGENTA, TURQ))
        # the bridge south to the aqueduct, garlanded
        n = 18
        for k in range(n):
            za, zb = cz + 10.0 + k * (AQ - 4.0 - cz - 10.0) / n, cz + 10.0 + (k + 1) * (AQ - 4.0 - cz - 10.0) / n
            h.box(67.0, 73.0, dk - 0.4, dk, za, zb - 0.1, (WOOD_PALE, "#c48f54")[k % 2], studs=True)
        for x in (67.4, 72.6):
            h.box(x - 0.3, x + 0.3, dk - 1.1, dk - 0.4, cz + 10.0, AQ - 4.0, WOOD_DARK)
            for z in (cz + 10.6, -98.4, -78.0):
                foot = h.floor(x, z, 14.4)
                h.cyl(x + (0.55 if x > 70.0 else -0.55), z, foot, dk + 3.6, 0.6, WOOD_DARK)
            h.box(x - 0.12 + (0.55 if x > 70.0 else -0.55), x + 0.12 + (0.55 if x > 70.0 else -0.55), dk + 2.9, dk + 3.2, cz + 10.6, -78.0, ROPE,
                  collide=False)
        # the crown
        for k in range(15):
            a = k * 2.4
            r = 5.0 + (k % 5) * 3.0
            sy = 33.0 + (k * 7) % 11
            s = 15.0 + rng.uniform(0.0, 7.0)
            b.sphere([h.x(cx + math.sin(a) * r), sy, cz + math.cos(a) * r], [s, s * 0.52, s], (LEAF + WILLOW)[k % 6], collide=False)
        h.rig("xo_moss", cx, 30.0, cz, r=13.0, n=22, seed=int(sx + 2))
        h.rig("xo_swing", cx + 13.0, 30.0, cz + 6.0, drop=30.0 - h.floor(cx + 13.0, cz + 6.0, 12.0) - 2.2, seed=int(sx + 2))
        h.rod((cx + 4.6, 28.0, cz + 2.0), (cx + 15.0, 30.4, cz + 6.4), 1.5, bark[1])


# ================================================================ the terraces
def _maize(h: Half, x: float, y: float, z: float, k: int) -> None:
    """A maize plant: a stalk, leaves arching off it, a cob, the tassel."""
    tall = 4.6 + 0.9 * ((k * 7) % 4) / 3.0
    h.box(x - 0.13, x + 0.13, y, y + tall, z - 0.13, z + 0.13, "#7ab83a", collide=False, r=[0.0, 0.6, 0.0])
    for q in range(3):
        a = q * 2.1 + k
        yy = y + 1.1 + q * 1.15
        h.box(x + math.cos(a) * 0.75 - 0.85, x + math.cos(a) * 0.75 + 0.85, yy, yy + 0.1, z + math.sin(a) * 0.75 - 0.18, z + math.sin(a) * 0.75 + 0.18,
              ("#5aa82e", "#83c63c", "#6cb834")[q % 3], collide=False, r=[0.0, -a, 0.45])
    if k % 2:
        h.box(x + 0.14, x + 0.52, y + 2.3, y + 3.5, z - 0.19, z + 0.19, "#ffd23a", collide=False, r=[0.0, 0.3, -0.3])
    h.box(x - 0.09, x + 0.09, y + tall, y + tall + 0.8, z - 0.09, z + 0.09, "#e8c868", collide=False, r=[0.2, 0.0, 0.1])


def _cactus(h: Half, x: float, y: float, z: float, k: int) -> None:
    """A prickly pear: paddles on paddles, red fruit along their tops -- or
    an agave, a star of blue swords."""
    if k % 3 == 2:
        for q in range(7):
            a = q * math.tau / 7.0 + k
            h.box(x + math.cos(a) * 0.8 - 0.95, x + math.cos(a) * 0.8 + 0.95, y + 0.55, y + 0.8, z + math.sin(a) * 0.8 - 0.22, z + math.sin(a) * 0.8 + 0.22,
                  ("#58c2b4", "#79d6c6", "#46aea4")[q % 3], collide=False, r=[0.0, -a, 0.75])
        h.shape("sph", x, y + 0.5, z, [1.3, 1.0, 1.3], "#3b948c")
        return
    for dx, dy, w, t in ((0.0, 1.1, 1.7, 0.0), (-0.75, 2.7, 1.4, 0.45), (0.8, 2.8, 1.5, -0.4), (0.15, 4.0, 1.2, 0.1)):
        h.box(x + dx - w / 2.0, x + dx + w / 2.0, y + dy - 1.05, y + dy + 1.05, z - 0.25, z + 0.25, ("#56bd55", "#6dcc62")[int(dy) % 2],
              collide=False, r=[0.0, 0.35 * (k % 3) + 0.2, t])
        h.box(x + dx - 0.2 + 0.3 * t, x + dx + 0.2 + 0.3 * t, y + dy + 1.0, y + dy + 1.5, z - 0.2, z + 0.2, (CHILLI, MAGENTA)[k % 2], collide=False,
              r=[0.0, 0.35, t])


def _terraces(isle: Isle) -> None:
    """The southern hills: five terraces of fields.  In the west maize with
    squashes between it, a granary like a great jar on the top step and a
    scarecrow; in the east prickly pears and agaves, beehives."""
    for sx in (-1.0, 1.0):
        h = Half(isle, sx)
        for step in range(1, 6):
            y = round(LAND + 1.6 * step, 2)
            z = 102.0 + 4.0 * step
            if z > coast(60.0) + 1.0:
                break
            for i in range(10):
                x = 58.6 + i * 4.8 + (step % 2) * 1.8
                if x > 106.0 or 75.6 < x < 83.4 or abs(h.floor(x, z, 14.0) - y) > 0.2:
                    continue
                k = i * 3 + step * 5
                if h.west:
                    for dz in (-0.9, 0.9):
                        _maize(h, x + 0.5 * (k % 2), y, z + dz, k + int(dz > 0))
                    if k % 4 == 0:
                        h.shape("sph", x + 1.9, y + 0.6, z, [1.8, 1.2, 1.8], ("#ff8a1c", "#ffa52e")[k % 2])
                        h.box(x + 1.8, x + 2.0, y + 1.1, y + 1.5, z - 0.1, z + 0.1, "#4f8a2a", collide=False, r=[0.2, 0.0, 0.2])
                else:
                    _cactus(h, x, y, z, k)
            # the wall of each terrace: a course of pale stone along its lip
            h.box(57.0, 107.0, y - 0.32, y - 0.06, z - 2.08, z - 2.0, LIME, collide=False)
        # the steps up the middle of them
        h.flight("z", 99.9, 120.0, 76.6, 82.4, LAND, 9.2, LIME, fill=0.0, rise=0.8)
        y = 9.2
        if h.west:
            # the granary: a jar of clay taller than a house, a hat of straw
            gx, gz = 90.0, 122.0
            h.shape("cyl", gx, y + 0.4, gz, [5.0, 0.8, 5.0], TEZONTLE[1])
            h.shape("cyl", gx, y + 1.6, gz, [4.2, 1.6, 4.2], "#e0a468")
            h.shape("sph", gx, y + 4.6, gz, [6.4, 6.4, 6.4], "#e8b078")
            h.shape("cyl", gx, y + 7.6, gz, [3.4, 1.4, 3.4], "#d89a5e")
            h.shape("cone", gx, y + 10.0, gz, [6.6, 4.2, 6.6], "#e6c56a")
            h.board(gx, y + 4.4, gz - 3.05, 1.9, 1.9, "xo_sun", "z-", CORAL, t=0.2)
            h.rig("xo_scarecrow", 66.0, h.floor(66.0, 114.0, 14.0), 114.0, yaw=math.pi, seed=1)
        else:
            for k in range(4):
                x, z = 88.0 + 3.6 * k, 122.4
                gy = h.floor(x, z, 14.0)
                h.box(x - 1.1, x + 1.1, gy, gy + 0.7, z - 1.0, z + 1.0, WOOD_DARK)
                h.box(x - 1.0, x + 1.0, gy + 0.7, gy + 2.7, z - 0.9, z + 0.9, (SUN, PINK, TURQ, "#ffffff")[k])
                h.box(x - 1.3, x + 1.3, gy + 2.7, gy + 3.1, z - 1.2, z + 1.2, WOOD)
                h.box(x - 0.5, x + 0.5, gy + 0.9, gy + 1.1, z - 1.0, z - 0.9, INK_DARK, collide=False)
            h.rig("xo_bees", 93.4, 12.0, 121.4, n=16, r=4.0, seed=3)


# ==================================================================== the Eye
def _eye(isle: Isle) -> None:
    """The Eye: the shaft down to the cenote halls, on a terrace of tiles, a
    ring of stone round it to lean on, four stone axolotls spouting into its
    corner pools; from the rim you look down on the Old One's face."""
    b = isle.b
    y = PAD
    x0, x1, z0, z1 = EYE
    for a, c, d, e in ((x0 - 1.2, x1 + 1.2, z0 - 1.2, z0), (x0 - 1.2, x1 + 1.2, z1, z1 + 1.2), (x0 - 1.2, x0, z0, z1), (x1, x1 + 1.2, z0, z1)):
        box(b, a, c, y, y + 0.9, d, e, LIME)
        box(b, a - 0.1, c + 0.1, y + 0.9, y + 1.15, d - 0.1, e + 0.1, GOLD)
    # the shaft's walls: tiles, then rock, ferns hanging in it
    for zz, face in ((z0 + 0.09, "z+"), (z1 - 0.09, "z-")):
        for k in range(5):
            for yy in (y - 1.62, y - 4.76):
                board(b, x0 + 2.0 + 4.0 * k, yy, zz, 3.9, 3.1, "xo_tile", face, LIME, t=0.16)
    for xx, face in ((x0 + 0.09, "x+"), (x1 - 0.09, "x-")):
        for k in range(3):
            for yy in (y - 1.62, y - 4.76):
                board(b, xx, yy, z0 + 2.0 + 4.0 * k, 3.9, 3.1, "xo_tile", face, LIME, t=0.16)
    b.rig("xo_vines", 0.0, y, (z0 + z1) / 2.0, hx=x1 - 0.5, hz=(z1 - z0) / 2.0 - 0.5, seed=2)
    b.rig("xo_sunbeam", 0.0, HALL, (z0 + z1) / 2.0, top=y + 6.0, hx=x1, hz=(z1 - z0) / 2.0)
    # the four spouts and their pools
    for sx in (-1.0, 1.0):
        h = Half(isle, sx)
        for z in (69.6, 78.4):
            px = 16.0
            h.box(px - 2.4, px + 2.4, y, y + 0.8, z - 2.4, z - 1.9, TURQ)
            h.box(px - 2.4, px + 2.4, y, y + 0.8, z + 1.9, z + 2.4, TURQ)
            h.box(px - 2.4, px - 1.9, y, y + 0.8, z - 1.9, z + 1.9, TURQ)
            h.box(px + 1.9, px + 2.4, y, y + 0.8, z - 1.9, z + 1.9, TURQ)
            h.box(px - 1.9, px + 1.9, y, y + 0.1, z - 1.9, z + 1.9, GLOW, material="neon", collide=False)
            h.box(px - 1.9, px + 1.9, y + 0.55, y + 0.58, z - 1.9, z + 1.9, GLOW, material="glass", alpha=0.5, collide=False)
            # the little stone axolotl on its plinth
            h.box(px - 0.7, px + 0.7, y, y + 1.5, z - 0.7, z + 0.7, LIME)
            h.box(px - 0.9, px + 0.9, y + 1.5, y + 2.7, z - 0.8, z + 0.8, AXO)
            for e in (-1.0, 1.0):
                h.box(px - 0.98, px - 0.9, y + 2.1, y + 2.4, z + e * 0.5 - 0.14, z + e * 0.5 + 0.14, INK_DARK, collide=False)
                for g in range(3):
                    h.box(px + 0.2, px + 0.6, y + 1.8 + 0.34 * g, y + 2.0 + 0.34 * g, z + e * 0.8, z + e * (1.3 + 0.12 * g), GILL, collide=False)
            h.rig("xo_spout", px - 0.95, y + 2.0, z, yaw=-math.pi / 2.0, h=1.4)
        # benches and beds out on the lawns, a gate of flowers to each
        bed(b, h.x(24.0), h.x(33.0), 85.4, 87.0, LAND, "coxcomb")
        bed(b, h.x(24.0), h.x(33.0), 66.0, 67.6, LAND, "dahlia")
        bed(b, h.x(22.4), h.x(24.0), 74.0, 80.0, LAND, "marigold")
        for z in (71.4, 82.6):
            h.box(26.0, 31.0, LAND, LAND + 1.0, z - 0.7, z + 0.7, h.pick(VIOLET, CORAL))
            h.box(25.7, 31.3, LAND + 1.0, LAND + 1.3, z - 0.9, z + 0.9, WOOD_PALE)
        _willow(h, 33.4, LAND, 84.6, 9.0, 1)
        _willow(h, 33.4, LAND, 69.4, 8.0, 2)
    # the sign: which eye it is
    board(b, 0.0, y + 2.6, 66.9, 9.0, 1.6, sign_decal("THE EYE - IT SLEEPS, WHISPER", TURQ_DARK, "#ffe9a8", 5.6), "z-", TURQ_DARK, t=0.24, collide=True)
    for x in (-4.0, 4.0):
        box(b, x - 0.2, x + 0.2, y, y + 1.9, 66.8, 67.2, WOOD_DARK)


def _willow(h: Half, x: float, y: float, z: float, tall: float, k: int = 0) -> None:
    """One of the slim willows that hold the gardens' banks together."""
    h.cyl(x, z, y, y + tall * 0.4, 0.7, "#8a7a4a")
    for q in range(3):
        w = 2.5 - 0.5 * q
        h.box(x - w / 2.0, x + w / 2.0, y + tall * (0.3 + 0.22 * q), y + tall * (0.3 + 0.22 * q) + tall * 0.3, z - w / 2.0, z + w / 2.0,
              WILLOW[(q + k) % 3], collide=False, r=[0.0, 0.35 + 0.5 * q + k, 0.0])


# ================================================================= the landing
def _landing(isle: Isle) -> None:
    """The landing in the south: a wooden quay, jetties, painted boats tied up
    at them that you can hop along, the band's stage at the end of the middle
    jetty."""
    b = isle.b
    y = QUAY
    names = (("MAÑANA", (CORAL, SUN)), ("LUPITA", (TURQ, MAGENTA)), ("LA CHIVA", (VIOLET, SUN)), ("DOÑA FLOR", (MAGENTA, TURQ)))
    edge = coast(0.0)
    box(b, -4.0, 4.0, y - 0.5, y, edge, 136.0, WOOD_PALE, studs=True)
    for z in (127.0, 135.2):
        for x in (-3.4, 3.4):
            b.cyl([x, (LAKEBED + y - 0.5) / 2.0, z], [0.9, y - 0.5 - LAKEBED, 0.9], WOOD_DARK)
    # the stage
    box(b, -8.0, 8.0, LAKEBED, y + 0.6, 136.0, 147.0, TURQ_DARK)
    printed(b, -8.0, 0.0, y + 0.6, y + 0.7, 136.0, 147.0, LIME, "xo_clay")
    printed(b, 0.0, 8.0, y + 0.6, y + 0.7, 136.0, 147.0, LIME, "xo_clay")
    for sx in (-1.0, 1.0):
        for z in (137.0, 146.0):
            box(b, sx * 6.9, sx * 7.7, y + 0.7, y + 10.0, z - 0.4, z + 0.4, MAGENTA)
    for k in range(8):
        box(b, -8.6 + 2.15 * k, -8.6 + 2.15 * (k + 1), y + 10.0, y + 10.6, 135.4, 147.6, (SUN, MAGENTA, LIME, TURQ)[k % 4])
    board(b, 0.0, y + 9.2, 136.4, 12.6, 1.6, sign_decal("LOS AJOLOTES SONRIENTES", INK_DARK, "#ffe9a8", 7.9), "z-", INK_DARK, t=0.2)
    b.rig("xo_band", 0.0, y + 0.7, 141.4, yaw=math.pi)
    k = 0
    for sx in (-1.0, 1.0):
        h = Half(isle, sx)
        h.box(16.0, 20.0, y - 0.5, y, coast(18.0), 138.0, WOOD_PALE, studs=True)
        for z in (128.0, 137.0):
            for x in (16.5, 19.5):
                h.cyl(x, z, LAKEBED, y - 0.5, 0.8, WOOD_DARK)
        for x in (12.4, 23.6):
            name, paints = names[k]
            _boat_hull(h, x, SEA_TOP - 0.55, 131.0 + (k % 2), 13.0, 4.8, paints, benches=True, arch=name, along="z")
            k += 1
        for x, z, kk in ((10.0, 115.0, 1), (31.0, 122.0, 2)):
            _lamp(h, x, y, z, kk)
        for q, (x, z) in enumerate(((22.0, 114.4), (26.0, 114.4))):
            _bucket(h, x, y, z, q + 1)
        for q, (x, z) in enumerate(((13.0, 121.0), (14.8, 119.6))):
            _jar(h, x, y, z, 1.2 + 0.2 * q, q + 2)
        bed(b, h.x(28.0), h.x(34.6), 112.6, 114.2, y, "marigold")
        h.box(24.0, 29.0, y, y + 1.1, 120.4, 121.8, WOOD)
        h.rig("xo_picado", 4.0, y + 9.0, 126.0, q=[18.0, y + 9.0, 124.0], seed=80)
        h.cyl(18.0, 124.0, y, y + 9.4, 0.5, WOOD_DARK)
        h.cyl(4.0, 126.0, y - 0.5, y + 9.4, 0.5, WOOD_DARK)


def _marsh(isle: Isle) -> None:
    """The frog marsh in the north, between the hills: hummocks and still
    pools, lily pads that take your weight, reeds."""
    b = isle.b
    rng = random.Random(88)
    n = 0
    for k in range(200):
        x, z = rng.uniform(-28.0, 28.0), rng.uniform(-125.0, -113.0)
        gy = floor(b, x, z, 6.0)
        if gy < -1.2 and n < 16:
            s = rng.uniform(3.0, 4.6)
            if any(math.hypot(x - q[0], z - q[1]) < (s + q[2]) / 2.0 + 0.3 for q in PADS):
                continue
            PADS.append((x, z, s))
            b.cyl([x, (gy + SEA_TOP + 0.16) / 2.0, z], [s, SEA_TOP + 0.16 - gy, s], WILLOW[n % 3])
            if n % 3 == 0:
                b.sphere([x + s * 0.2, SEA_TOP + 0.6, z], [1.3, 1.0, 1.3], (PINK, "#ffffff")[n % 2], collide=False, r=[0.0, 0.4, 0.0])
            n += 1
    for k in range(46):
        x, z = rng.uniform(-34.0, 34.0), rng.uniform(-127.0, -112.0)
        gy = floor(b, x, z, 6.0)
        if gy < 0.0 or gy > 1.3:
            continue
        for q in range(3):
            t = 2.6 + rng.uniform(0.0, 1.8)
            dx, dz = rng.uniform(-0.7, 0.7), rng.uniform(-0.7, 0.7)
            b.box([x + dx, gy + t / 2.0, z + dz], [0.16, t, 0.16], ("#6aa83a", "#86bf4a")[q % 2], collide=False,
                  r=[rng.uniform(-0.12, 0.12), 0.5, rng.uniform(-0.12, 0.12)])
            if q == 0:
                b.box([x + dx, gy + t, z + dz], [0.36, 0.9, 0.36], "#8a5a2a", collide=False, r=[0.0, 0.5, 0.05])


PADS: List[Tuple[float, float, float]] = []


# ================================================================== the gardens
# (what grows on it, the name on its arch, its colour, where it is moored
# when the haul starts)
GARDENS = (("maize", "ABUELA'S ACRE", "#ffd23a", -62.0, "the maize garden"),
           ("dahlia", "LA BAILARINA", "#ff6fb4", 62.0, "the dahlia garden"),
           ("marigold", "THOUSAND SUNS", "#ff9a14", 0.0, "the marigold garden"),
           ("coxcomb", "TERCIOPELO", "#e8237c", -62.0, "the cockscomb garden"),
           ("chilli", "PICA PICA", "#f0361e", 62.0, "the chilli garden"))
POLES = ((-9.7, 5.3), (9.7, -5.3))         # the two poles of a garden, from its middle


def _gardens(isle: Isle) -> None:
    """The five floating gardens, each a switchable solid.  They are built
    where they are moored at the start; the rules move them from there."""
    b = isle.b
    info = []
    for i, (crop, name, colour, x, said) in enumerate(GARDENS):
        z = lane_z(i, x)
        with b.detached() as parts:
            _garden(b, i, x, z, crop, name, colour)
        b.dynamic("garden%d" % i, parts, on=True, group="gardens")
        first_dig, first_loot = isle.digs, isle.loots
        isle.dig(x, DECK, z, said)
        for dx, dz, what in ((-5.6, 0.0, "any"), (5.6, 0.0, "bar")):
            isle.loot(x + dx, DECK, z + dz, what, said)
        info.append({"key": "garden%d" % i, "crop": crop, "name": name, "said": said, "colour": colour, "at": x,
                     "side": LANES[i][0], "mid": LANES[i][1], "digs": [first_dig], "loots": [first_loot, first_loot + 1]})
        b.rig("xo_garden", x, DECK, z, i=i, crop=crop, colour=colour)
    # posts on the banks at every mooring, for the ropes (a rig's)
    for i in range(len(LANES)):
        for x in DOCKS:
            z = lane_z(i, x)
            for dx in ((-9.0, 9.0) if x else (-6.0, 6.0)):
                for dz in (-9.1, 9.1):
                    y = floor(b, x + dx, z + dz, 3.0)
                    b.cyl([x + dx, y + 0.5, z + dz], [0.8, 1.0, 0.8], WOOD_DARK)
                    b.cyl([x + dx, y + 1.1, z + dz], [0.9, 0.2, 0.9], LIME)
    b.extra["drift"] = {"gardens": info, "docks": list(DOCKS), "flat": FLAT, "bend": BEND, "half": [HX, HZ], "deck": DECK,
                        "poles": [list(q) for q in POLES], "bed": BED_Y}


def _garden(b: ArenaArea, i: int, cx: float, cz: float, crop: str, name: str, colour: str) -> None:
    """One garden: a raft of soil in a wattle basket, planks at both ends to
    step aboard by, four beds, a flower arch over the middle with its name,
    a striped pole at each end to push off with."""
    def g(x0, x1, y0, y1, z0, z1, c, **kw):
        return box(b, cx + x0, cx + x1, y0, y1, cz + z0, cz + z1, c, **kw)
    d = DECK
    g(-11.8, 11.8, FORD + 0.12, d - 0.4, -7.8, 7.8, "#6e4727")
    # the basket: woven sides, a rim of willow withies
    for k in range(8):
        for sz in (-1.0, 1.0):
            board(b, cx - 11.8 + 1.475 + 2.95 * k, -0.62, cz + sz * 7.87, 2.95, 1.6, "xo_wattle", "z+" if sz > 0 else "z-", WATTLE, t=0.14)
    for k in range(5):
        for sx in (-1.0, 1.0):
            board(b, cx + sx * 11.87, -0.62, cz - 7.8 + 1.56 + 3.12 * k, 3.12, 1.6, "xo_wattle", "x+" if sx > 0 else "x-", WATTLE, t=0.14)
    # the deck: planks at the ends, grass between
    for sx in (-1.0, 1.0):
        for k in range(3):
            g(sx * (8.86 + 1.0 * k), sx * (9.86 + 1.0 * k), d - 0.4, d, -7.9, 7.9, (WOOD_PALE, "#c48f54")[(k + i) % 2], studs=True)
    g(-8.86, 8.86, d - 0.4, d, -7.9, 7.9, GRASS[i % 3], studs=True)
    # stakes at the corners, their tops painted
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            b.cyl([cx + sx * 11.2, d + 0.5, cz + sz * 7.2], [0.8, 1.0, 0.8], WOOD_DARK)
            b.cyl([cx + sx * 11.2, d + 1.15, cz + sz * 7.2], [0.9, 0.3, 0.9], colour)
    # the poles
    for px, pz in POLES:
        g(px - 0.8, px + 0.8, d, d + 0.4, pz - 0.8, pz + 0.8, WOOD_DARK)
        for k in range(8):
            b.cyl([cx + px, d + 0.95 + 1.1 * k, cz + pz], [0.5, 1.1, 0.5], (LIME, colour)[k % 2], collide=k < 6)
        b.sphere([cx + px, d + 9.5, cz + pz], [0.9, 0.9, 0.9], GOLD, collide=False)
    # the beds
    beds = [(sx * 1.7, sx * 8.3, sz * 4.0, sz * 7.2) for sx in (-1.0, 1.0) for sz in (-1.0, 1.0)]
    for k, r in enumerate(beds):
        bed(b, cx + r[0], cx + r[1], cz + r[2], cz + r[3], d, crop, h=0.7, trough=TEZONTLE[k % 3], seed=i * 4 + k, heads=crop not in ("maize", "chilli"))
    # the arch
    for sz in (-1.0, 1.0):
        g(-0.45, 0.45, d, d + 7.4, sz * 7.0, sz * 6.1, LIME)
        g(-0.7, 0.7, d, d + 0.7, sz * 7.2, sz * 5.9, colour)
    g(-0.4, 0.4, d + 7.4, d + 9.0, -7.2, 7.2, LIME)
    for face, e in (("x+", 0.47), ("x-", -0.47)):
        board(b, cx + e, d + 8.2, cz, 12.6, 1.35, sign_decal(name, "#fff4d8", "#a3155c", 9.3), face, "#fff4d8", t=0.12)
    colours = CROPS[crop][1]
    for q in range(15):
        a = math.pi * q / 14.0
        b.sphere([cx + 0.1 * ((q % 3) - 1), d + 9.0 + math.sin(a) * 1.5, cz - math.cos(a) * 7.0], [1.3, 1.1, 1.3],
                 (colours[1 + q % (len(colours) - 1)], colour)[q % 2], collide=False, r=[0.0, 0.3 + q, 0.0])
    y = d + 0.7
    if crop == "maize":
        for k, r in enumerate(beds):
            for q in range(5):
                for w in range(2):
                    x = r[0] + (r[1] - r[0]) * (q + 0.5) / 5.0
                    z = r[2] + (r[3] - r[2]) * (w + 0.5) / 2.0
                    _maize(PLAIN(b, cx, cz), x, y, z, q * 2 + w + k)
        for x, z in ((-7.4, 2.9), (7.2, -3.0), (6.0, 3.1)):
            b.sphere([cx + x, d + 0.55, cz + z], [1.7, 1.2, 1.7], "#ff8a1c")
            b.box([cx + x, d + 1.25, cz + z], [0.2, 0.5, 0.2], "#4f8a2a", collide=False, r=[0.2, 0.3, 0.1])
    elif crop == "dahlia":
        for k, r in enumerate(beds):
            for q in range(3):
                x, z = cx + r[0] + (r[1] - r[0]) * (q + 0.5) / 3.0, cz + (r[2] + r[3]) / 2.0
                t = 2.2 + 0.8 * ((q + k) % 3)
                b.box([x, y + t / 2.0, z], [0.18, t, 0.18], LEAF[1], collide=False, r=[0.06, 0.4, 0.05])
                ring = (("#b5207a", "#ff6fb4", "#ffd0e8"), ("#ffffff", "#ffd6ea", SUN), ("#6f23b0", "#a85af0", "#e8ccff"))[(q + k) % 3]
                for w, (s, c) in enumerate(zip((2.7, 2.0, 1.2), ring)):
                    b.sphere([x, y + t + 0.26 * w, z], [s, s * 0.42, s], c, collide=False, r=[0.0, 0.3 + w, 0.1])
    elif crop == "marigold":
        for k, r in enumerate(beds):
            x, z = cx + (r[0] + r[1]) / 2.0, cz + (r[2] + r[3]) / 2.0
            for w, s in enumerate((2.4, 1.7, 1.0)):
                b.box([x, y + 0.75 + 1.05 * w, z], [s + 0.5, 0.5, s + 0.5], TEZONTLE[w], collide=False, r=[0.0, 0.2, 0.0])
                for q in range(6 if w < 2 else 1):
                    a = q * math.tau / 6.0 + w * 0.5
                    rr = s * 0.52 if w < 2 else 0.0
                    b.sphere([x + math.cos(a) * rr, y + 1.25 + 1.05 * w, z + math.sin(a) * rr], [1.2, 0.95, 1.2], MARIGOLD[(q + w + k) % 3],
                             collide=False, r=[0.0, 0.3 + q, 0.0])
    elif crop == "coxcomb":
        for k, r in enumerate(beds):
            for q in range(4):
                x, z = cx + r[0] + (r[1] - r[0]) * (q + 0.5) / 4.0, cz + (r[2] + r[3]) / 2.0 + 0.5 * ((q % 2) * 2 - 1)
                t = 2.0 + 0.6 * ((q * 2 + k) % 3)
                b.box([x, y + t / 2.0, z], [0.22, t, 0.22], "#8a2a4a", collide=False, r=[0.0, 0.4, 0.05])
                for w in range(4):
                    b.box([x, y + t + 0.3 + 0.36 * w, z], [1.8 - 0.32 * w, 0.42, 0.8], ("#b3155c", "#e8237c", "#ff4b98", "#ff86b8")[w], collide=False,
                          r=[0.0, 0.5 + q + 0.22 * w, 0.0])
        g(5.0, 7.0, d, d + 2.2, 1.6, 3.2, SUN)
        g(4.8, 7.2, d + 2.2, d + 2.6, 1.4, 3.4, WOOD)
        g(5.6, 6.4, d + 0.5, d + 0.8, 1.5, 1.6, INK_DARK, collide=False)
    else:
        for k, r in enumerate(beds):
            for q in range(4):
                x, z = cx + r[0] + (r[1] - r[0]) * (q + 0.5) / 4.0, cz + (r[2] + r[3]) / 2.0 + 0.6 * ((q % 2) * 2 - 1)
                b.sphere([x, y + 1.0, z], [1.7, 1.7, 1.7], LEAF[(q + k) % 3], collide=False, r=[0.0, 0.3, 0.0])
                for w in range(5):
                    a = w * 1.26 + q
                    b.box([x + math.cos(a) * 0.82, y + 0.9 + 0.22 * (w % 3), z + math.sin(a) * 0.82], [0.22, 0.85, 0.22], (CHILLI, "#ff5a24", SUN)[w % 3],
                          collide=False, r=[0.3 * math.sin(a), a, -0.3 * math.cos(a)])
        # a frame with strings of them hung to dry
        for x in (-7.0, -3.4):
            b.cyl([cx + x, d + 2.6, cz - 2.6], [0.4, 5.2, 0.4], WOOD_DARK)
        g(-7.3, -3.1, d + 5.2, d + 5.5, -2.8, -2.4, WOOD)
        for q in range(4):
            for w in range(5):
                b.box([cx - 6.5 + 0.9 * q, d + 4.7 - 0.52 * w, cz - 2.6], [0.6 - 0.05 * w, 0.62, 0.42], ("#d11f16", "#f0361e")[(w + q) % 2],
                      collide=False, r=[0.12, 0.4 * w, 0.2 * ((w % 2) * 2 - 1)])


class PLAIN:
    """Stands in for a :class:`Half` where something is drawn from a middle
    of its own rather than mirrored."""

    def __init__(self, b: ArenaArea, x: float, z: float):
        self.b, self.ox, self.oz = b, x, z

    def box(self, x0, x1, y0, y1, z0, z1, colour, **kw):
        return box(self.b, self.ox + x0, self.ox + x1, y0, y1, self.oz + z0, self.oz + z1, colour, **kw)


# ============================================================== along the water
def _shores(isle: Isle) -> None:
    """Everything along the water: the promenade's footbridges over the
    channels, rows of willows, lily pads, reeds, boats pulled up."""
    b = isle.b
    rng = random.Random(51)
    for sx in (-1.0, 1.0):
        h = Half(isle, sx)
        for k, (side, _) in enumerate(LANES):
            paint = (TURQ, MAGENTA, SUN, CORAL, VIOLET)[k if sx > 0 else 4 - k]
            y = QUAY
            h.box(101.0, 107.0, y + 0.7, y + 1.3, side - 5.4, side + 5.4, WOOD_PALE, studs=True)
            for e in (-1.0, 1.0):
                h.box(101.0, 107.0, y - 0.5, y + 0.7, side + e * 5.4, side + e * 7.0, LIME, studs=True)
                h.box(101.0, 107.0, y - 0.4, y + 0.7, side + e * 4.4, side + e * 5.4, paint)
            for x in (101.0, 106.5):
                h.box(x, x + 0.5, y + 1.3, y + 2.2, side - 5.4, side + 5.4, paint)
                h.box(x - 0.08, x + 0.58, y + 2.2, y + 2.4, side - 5.5, side + 5.5, GOLD)
            # a canoe tied up in the channel, pads and reeds along it
            _canoe(h, 94.0 - 3.0 * (k % 2), side + 2.4 * ((k % 2) * 2 - 1), k)
            for q in range(5):
                _pads(h, 111.0 + 1.9 * q, side + 2.8 * ((q % 2) * 2 - 1), q + k, 1.6)
        # willows: along the back of every strip, clear of the ways through
        for x, z, t in ((49.4, -56.9, 9.0), (81.6, -78.4, 10.0), (81.4, -53.0, 8.0), (92.0, -52.4, 9.0), (110.4, -53.0, 9.0),
                        (82.0, 55.0, 0.0), (81.6, 78.4, 9.0), (110.4, 82.0, 9.0), (81.4, -9.0, 9.0), (90.6, -9.0, 8.0), (81.4, 9.0, 9.0),
                        (90.4, 8.4, 8.0), (110.6, -37.0, 9.0), (110.6, 37.0, 9.0), (34.6, 34.6, 0.0), (81.8, 96.6, 9.0), (92.0, 96.4, 8.0),
                        (110.4, 97.0, 9.0), (92.4, -96.2, 9.0), (110.4, -97.0, 9.0), (104.6, -110.0, 10.0), (98.6, -119.0, 9.0),
                        (34.4, -85.4, 8.0), (34.4, -61.4, 0.0), (33.8, 31.8, 0.0), (111.0, 120.0, 8.0)):
            if t > 0.0:
                _willow(h, x, h.floor(x, z, 12.0), z, t, int(x + z))
        # beds along the avenues' and the shore's lawns
        for x0, x1, z0, z1, crop in ((82.4, 84.4, -20.0, -11.0, "marigold"), (108.6, 111.0, -30.0, -21.0, "coxcomb"), (108.6, 111.0, 22.0, 34.0, "dahlia"),
                                     (92.6, 98.6, -56.6, -54.6, "marigold"), (82.0, 83.6, -72.0, -62.6, "dahlia"), (109.0, 111.0, -92.0 + 40.0, -92.0 + 41.0, "")):
            if crop:
                bed(b, h.x(x0), h.x(x1), z0, z1, h.floor((x0 + x1) / 2.0, (z0 + z1) / 2.0, 6.0), crop)
        # benches looking out over the lake
        for z in (-104.0, 30.0, 101.0):
            y = h.floor(110.0, z, 6.0)
            h.box(108.8, 110.0, y, y + 1.0, z - 2.2, z + 2.2, (CORAL, TURQ, VIOLET)[int(abs(z)) % 3])
            h.box(108.6, 110.2, y + 1.0, y + 1.3, z - 2.5, z + 2.5, WOOD_PALE)
    # reeds and pads round the coast, off every beach
    for k in range(96):
        side = k % 4
        t = rng.uniform(-1.0, 1.0)
        if side < 2:
            x, z = t * 108.0, (1.0 if side else -1.0) * (coast(t * 108.0) + rng.uniform(5.0, 10.5))
        else:
            x, z = (1.0 if side == 2 else -1.0) * (SHORE + rng.uniform(5.0, 9.0)), t * 118.0
            if abs(z) < 24.0:
                continue
        if 36.0 < abs(x) < 48.0 or abs(x) < 26.0 and z > 0.0:
            continue
        gy = floor(b, x, z, 2.0)
        if gy > -1.0:
            continue
        for q in range(3):
            h_ = SEA_TOP - gy + rng.uniform(1.8, 3.6)
            dx, dz = rng.uniform(-0.9, 0.9), rng.uniform(-0.9, 0.9)
            b.box([x + dx, gy + h_ / 2.0, z + dz], [0.18, h_, 0.18], ("#6aa83a", "#8cc850", "#58983a")[(k + q) % 3], collide=False,
                  r=[rng.uniform(-0.14, 0.14), 0.4, rng.uniform(-0.14, 0.14)])
        if k % 3 == 0:
            _pads(PLAINHALF(isle), x + 1.8, z + 1.0, k, 2.2)


def PLAINHALF(isle: Isle) -> Half:
    return Half(isle, 1.0)


def _pads(h: Half, x: float, z: float, k: int, s: float) -> None:
    """Lily pads on the water, a flower on some."""
    for q in range(3):
        a = q * 2.1 + k
        r = s * (0.62 - 0.12 * q)
        px, pz = x + math.cos(a) * s * 0.7, z + math.sin(a) * s * 0.7
        h.shape("cyl", px, SEA_TOP + 0.05 + 0.02 * q, pz, [r * 2.0, 0.06, r * 2.0], WILLOW[(q + k) % 3], collide=False, r=[0.0, 0.3 + q, 0.0])
        if (q + k) % 3 == 0:
            h.shape("sph", px, SEA_TOP + 0.3, pz, [0.9, 0.55, 0.9], (PINK, "#ffffff", MAGENTA)[k % 3], collide=False, r=[0.0, 0.3, 0.0])


def _canoe(h: Half, x: float, z: float, k: int) -> None:
    c = (CORAL, TURQ, SUN, MAGENTA, VIOLET)[k % 5]
    y = SEA_TOP - 0.36
    h.box(x - 3.4, x + 3.4, y, y + 0.3, z - 0.8, z + 0.8, WOOD)
    for e in (-1.0, 1.0):
        h.box(x - 3.4, x + 3.4, y + 0.3, y + 1.0, z + e * 1.1, z + e * 0.8, c)
        h.box(x + e * 3.4, x + e * 4.2, y + 0.2, y + 1.4, z - 0.7, z + 0.7, c)
    h.box(x - 0.6, x + 0.2, y + 0.3, y + 0.8, z - 0.8, z + 0.8, WOOD_PALE)


# ============================================================ under the lake
def _cenote(isle: Isle) -> None:
    """The halls under the lake: rock walls round a pool, walkways either
    side of it, the Eye's shaft, the galleries out to the houses and their
    stairs."""
    b = isle.b
    low = POOL - 1.6
    # which four-unit cells are open
    def open_at(x: float, z: float) -> bool:
        ax = abs(x)
        if not 40.0 < z < 120.0:
            return False
        if z < 92.0:
            wide = 36.0 - max(0.0, 48.0 - z) * 1.0 - max(0.0, z - 84.0) * 1.0
        else:
            wide = 25.6 + 2.6 * math.sin((z - 92.0) * 0.28)
        return ax < wide
    n = 0
    for iz in range(9, 32):
        z0 = iz * 4.0
        for ix in range(-11, 11):
            x0 = ix * 4.0
            cx, cz = x0 + 2.0, z0 + 2.0
            if open_at(cx, cz):
                continue
            if not any(open_at(cx + dx, cz + dz) for dx in (-4.0, 0.0, 4.0) for dz in (-4.0, 0.0, 4.0)):
                continue
            if abs(cx) > 36.0 and GALLERY[0] - 3.0 < cz < GALLERY[1] + 3.0:
                continue
            if abs(cx) < 4.0 and cz < 40.0:
                continue
            n += 1
            jut = ((ix * 7 + iz * 13) % 5) * 0.5 + 0.06 * (n % 7)
            box(b, x0, x0 + 4.0, low, BOTTOM, z0, z0 + 4.0, CAVE[n % 3])
            if n % 2:
                # a shelf of rock at its foot
                for dx, dz in ((1.0, 0.0), (-1.0, 0.0), (0.0, 1.0), (0.0, -1.0)):
                    if open_at(cx + dx * 4.0, cz + dz * 4.0) and not (abs(cx) > 34.0 and 58.0 < cz < 74.0):
                        r = [cx - 1.7, cx + 1.7, cz - 1.7, cz + 1.7]
                        if dx > 0:
                            r[0], r[1] = x0 + 4.0, x0 + 4.0 + 1.0 + jut * 0.4
                        elif dx < 0:
                            r[0], r[1] = x0 - 1.0 - jut * 0.4, x0
                        elif dz > 0:
                            r[2], r[3] = z0 + 4.0, z0 + 4.0 + 1.0 + jut * 0.4
                        else:
                            r[2], r[3] = z0 - 1.0 - jut * 0.4, z0
                        box(b, r[0], r[1], HALL, HALL + 1.4 + jut, r[2], r[3], CAVE[(n + 1) % 3])
                        break
    # the floors: the walkways, a step down all round the pool, its bed
    pool = (-20.0, 20.0, 60.0, 112.0)
    lip = (-22.0, 22.0, 58.0, 114.0)
    flags: Dict[Tuple[int, int], List[Tuple[float, float]]] = {}
    for iz in range(10, 30):
        z0 = iz * 4.0
        for ix in range(-10, 10):
            x0 = ix * 4.0
            cx, cz = x0 + 2.0, z0 + 2.0
            if not open_at(cx, cz):
                continue
            flags.setdefault((ix // 3, iz // 3), []).append((x0, z0))
    for (fi, fj), cells in sorted(flags.items()):
        # (each flag of three cells by three laid in strips)
        for z0 in sorted({c[1] for c in cells}):
            xs = sorted(c[0] for c in cells if c[1] == z0)
            for r in carve((xs[0], xs[-1] + 4.0, z0, z0 + 4.0), [lip]):
                box(b, r[0], r[1], low, HALL, r[2], r[3], CAVE_FLOOR[(fi + fj * 2) % 3], studs=True)
    for r in carve(lip, [pool]):
        box(b, r[0], r[1], low, HALL - 1.5, r[2], r[3], "#3aa7a8", studs=True)
    box(b, pool[0], pool[1], low, POOL, pool[2], pool[3], "#12b8b4", material="neon")
    box(b, lip[0], lip[1], POOL_TOP - 0.03, POOL_TOP, lip[2], lip[3], GLOW, material="glass", alpha=0.42, collide=False)
    # the galleries, and their stairs up into the houses
    for sx in (-1.0, 1.0):
        h = Half(isle, sx)
        g0, g1 = GALLERY
        h.box(36.0, STAIR_X[0], low + 0.1, HALL, g0, g1, CAVE_FLOOR[0], studs=True)
        for z0, z1 in ((g0 - 2.0, g0), (g1, g1 + 2.0)):
            h.box(36.0, STAIR_X[0], low, BOTTOM, z0, z1, CAVE[0])
            h.box(STAIR_X[0], STAIR_HOLE[1], low, BOTTOM, z0, z1, CAVE[1])
        h.box(36.0, STAIR_X[0], BOTTOM - 1.0, BOTTOM, g0, g1, CAVE[2])
        h.flight("x", STAIR_X[0], STAIR_X[1], g0, g1, HALL, PAD, CAVE_FLOOR[1], fill=low + 0.1, rise=0.92)
    _old_one(isle)
    _halls(isle, open_at)


def _halls(isle: Isle, open_at: Any) -> None:
    """The dressing of the cenote halls: a roof of rock with stone icicles
    hanging from it, pillars, crystals, lanterns, a path of petals from the
    foot of the stair to the water, and at the far end, behind the Old One's
    tail, the grotto where its dreams come out."""
    b = isle.b
    rng = random.Random(19)
    for iz in range(10, 30):
        for ix in range(-10, 10):
            x0, z0 = ix * 4.0, iz * 4.0
            cx, cz = x0 + 2.0, z0 + 2.0
            if not open_at(cx, cz):
                continue
            pieces = carve((x0, x0 + 4.0, z0, z0 + 4.0), [EYE, (-4.0, 4.0, 12.0, 40.0)])
            for r in pieces:
                low = 0.5 + 0.45 * ((ix * 5 + iz * 3) % 4)
                box(b, r[0], r[1], BOTTOM - low, BOTTOM, r[2], r[3], CAVE[(ix + iz) % 3])
            if len(pieces) != 1:
                continue
            if rng.random() < 0.5 and abs(cx) > 3.0 and not (abs(cx) < 13.0 and 60.0 < cz < 86.0):
                t = rng.uniform(1.6, 5.4)
                s = rng.uniform(0.9, 2.2)
                top = BOTTOM - 0.5
                b.cone([cx + rng.uniform(-1.0, 1.0), top - t / 2.0, cz + rng.uniform(-1.0, 1.0)], [s, t, s],
                       CAVE[(ix + iz + 1) % 3] if rng.random() < 0.6 else "#3fb8c0", collide=False, r=[math.pi, 0.0, 0.0])
    # pillars where a stone icicle and its mate have met
    for sx in (-1.0, 1.0):
        h = Half(isle, sx)
        for x, z, s in ((27.0, 52.0, 3.4), (30.0, 78.0, 3.0), (24.6, 88.0, 2.8), (12.0, 47.0, 2.4)):
            y = HALL
            for k, (w, t) in enumerate(((1.5, 1.6), (1.05, 2.4), (0.72, 3.0), (0.95, 2.6), (1.35, 0.0))):
                y1 = y + t if t else BOTTOM - 0.5
                h.box(x - s * w / 2.0, x + s * w / 2.0, y, y1, z - s * w / 2.0, z + s * w / 2.0, CAVE[(k + int(x)) % 3])
                y = y1
        # crystals in clusters along the walls
        for k, (x, z) in enumerate(((33.4, 48.6), (34.0, 84.0), (21.4, 98.6), (22.6, 110.0), (17.0, 116.6), (34.4, 75.0))):
            c = ((GLOW, "#7be6ff"), ("#c884ff", "#8a3fd6"), (PINK, MAGENTA))[k % 3]
            for q in range(5):
                a = q * 1.3 + k
                t = 1.4 + 0.8 * ((q * 3 + k) % 4)
                h.shape("gem", x + math.cos(a) * (0.9 if q else 0.0), HALL + t * 0.36, z + math.sin(a) * (0.9 if q else 0.0), [0.9, t, 0.9], c[q % 2],
                        material="neon" if q % 2 else "glass", alpha=1.0 if q % 2 else 0.8, collide=False, r=[0.22 * math.sin(a), a, 0.22 * math.cos(a)])
            h.box(x - 1.3, x + 1.3, HALL, HALL + 0.5, z - 1.3, z + 1.3, CAVE[k % 3])
        # lanterns on posts along the walkways, warm against the water
        for k, (x, z) in enumerate(((23.4, 58.0), (23.4, 70.0), (23.4, 82.0), (14.6, 56.6), (18.6, 114.8))):
            h.cyl(x, z, HALL, HALL + 5.0, 0.4, WOOD_DARK)
            h.box(x - 0.5, x + 0.5, HALL + 5.0, HALL + 6.2, z - 0.5, z + 0.5, "#ffb040", material="neon")
            h.box(x - 0.7, x + 0.7, HALL + 6.2, HALL + 6.5, z - 0.7, z + 0.7, GOLD)
    # the path of petals, candles along it
    for k in range(4):
        printed(b, -4.0, 0.0, HALL, HALL + 0.05, 40.0 + 4.0 * k, 44.0 + 4.0 * k, MARIGOLD[0], "xo_petals", turn=k % 4, collide=False)
        printed(b, 0.0, 4.0, HALL, HALL + 0.05, 40.0 + 4.0 * k, 44.0 + 4.0 * k, MARIGOLD[1], "xo_petals", turn=(k + 2) % 4, collide=False)
        for sx in (-1.0, 1.0):
            b.cyl([sx * 4.7, HALL + 0.5, 42.0 + 4.0 * k], [0.5, 1.0, 0.5], "#fff2d8")
            b.box([sx * 4.7, HALL + 1.2, 42.0 + 4.0 * k], [0.24, 0.4, 0.24], "#ffd45a", material="neon", collide=False, r=[0.0, 0.4, 0.0])
    # stepping stones across the pool, before its nose and behind its tail
    for x in (-15.0, -10.0, -5.0, 0.0, 5.0, 10.0, 15.0):
        for z, s in ((62.0, 3.2), (109.4, 3.0)):
            box(b, x - s / 2.0, x + s / 2.0, POOL, HALL - 0.3, z - s / 2.0, z + s / 2.0, CAVE_FLOOR[int(abs(x)) % 3], studs=True)
    # the grotto: an altar of crystal the dreams rise from
    printed(b, -4.0, 4.0, HALL, HALL + 0.5, 114.4, 118.4, TURQ, "xo_tile")
    box(b, -2.4, 2.4, HALL + 0.5, HALL + 1.3, 115.4, 118.0, "#8a3fd6")
    for k, (x, t) in enumerate(((0.0, 5.0), (-1.5, 3.2), (1.6, 3.6))):
        b.add("gem", [x, HALL + 1.3 + t * 0.42, 117.0], [1.5, t, 1.5], ("#c884ff", PINK, GLOW)[k], material="neon", collide=False,
              r=[0.0, 0.4 * k, 0.14 * (k - 1)])
    b.rig("xo_oldone", 0.0, POOL_TOP, 66.0, floor=HALL)
    b.rig("xo_dreams", 0.0, HALL + 5.0, 116.4)
    b.rig("xo_drips", 0.0, POOL_TOP, 86.0, hx=19.0, hz=24.0, top=BOTTOM)


def _old_one(isle: Isle) -> None:
    """The Old One, asleep in the pool: its head under the Eye, its arms out
    in front of it, its back and its tail away into the dark.  All of it that
    can be reached is solid, and its arms are a way up onto it."""
    b = isle.b
    y0 = POOL
    skin = "xo_axo"
    printed(b, -9.0, 9.0, y0, -11.6, 67.0, 80.0, AXO, skin)
    printed(b, -8.0, 8.0, -11.6, -10.4, 68.0, 79.0, AXO, skin)
    printed(b, -8.2, 8.2, y0, -13.2, 65.6, 67.0, AXO, skin)
    box(b, -6.4, 6.4, y0, -16.4, 64.6, 65.6, "#ffc6da")
    # the back, a ridge along it
    printed(b, -7.4, 7.4, y0, -12.0, 80.0, 90.0, AXO, skin)
    printed(b, -6.6, 6.6, y0, -12.8, 90.0, 99.0, AXO, skin)
    printed(b, -4.8, 4.8, y0, -14.0, 99.0, 105.0, AXO, skin)
    for k, (z0, z1, y) in enumerate(((81.0, 90.0, -12.0), (90.0, 99.0, -12.8), (99.0, 105.0, -14.0))):
        box(b, -0.7, 0.7, y, y + 1.5, z0, z1, AXO_DARK)
    # the arms and the legs: paw, forearm, elbow, up to the shoulder
    for sx in (-1.0, 1.0):
        h = Half(isle, sx)
        for x0, x1, y, zz0, zz1 in ((14.0, 18.5, -18.2, 66.0, 71.0), (12.4, 17.0, -16.4, 71.0, 75.0),
                                    (10.6, 15.6, -14.6, 75.0, 79.0), (9.0, 13.4, -13.0, 79.0, 83.0)):
            h.printed(x0, x1, y0, y, zz0, zz1, AXO, skin)
        for k in range(4):
            h.box(14.2 + k * 1.15, 14.2 + k * 1.15 + 0.8, y0, -18.8, 64.4, 66.0, AXO_DARK)
        for x0, x1, y, zz0, zz1 in ((6.6, 11.0, -15.6, 92.0, 97.0), (9.0, 14.0, -17.4, 88.0, 92.6)):
            h.printed(x0, x1, y0, y, zz0, zz1, AXO, skin)


# ================================================================== the edge
def _horizon(isle: Isle) -> None:
    """Out past the lake: the crater's rim, green and terraced; and in the
    north the two old volcanoes, the Smoker and the Sleeper."""
    b = isle.b
    rng = random.Random(77)
    base = -6.0
    rows = (("#4f9a58", "#5fae5e", "#3f8850"), ("#5a9aa0", "#6caab0", "#4c8a94"))
    for ring, (dist, tall, count) in enumerate(((330.0, 40.0, 26), (470.0, 78.0, 22))):
        for k in range(count):
            a = k * math.tau / count + ring * 0.1
            x, z = math.sin(a) * dist * 1.15, math.cos(a) * dist
            wide = dist * math.tau / count * 1.5
            h = tall * rng.uniform(0.55, 1.1)
            y = base
            tiers = 4
            for t in range(tiers):
                th = h / tiers
                s = 1.0 - t * 0.2
                b.box([x, y + th / 2.0, z], [wide * s, th, wide * 0.55 * s], rows[ring][(k + t) % 3], collide=False,
                      r=[0.0, a, 0.0])
                y += th
    for x, z, high, wide, cone, cap in ((-250.0, -600.0, 235.0, 400.0, ("#6b6fa8", "#7a7db4", "#5d619c"), 0.60),
                                        (290.0, -640.0, 190.0, 460.0, ("#7277ae", "#8085bb", "#646aa2"), 0.56)):
        layers = 15
        for k in range(layers):
            f = k / float(layers)
            w = wide * (1.0 - f) ** 1.25 + wide * 0.075
            th = high / layers
            colour = "#f6f9ff" if f > cap + 0.06 * (k % 2) else cone[k % 3]
            for turn in (0.0, math.pi / 4.0):
                b.box([x, base + th * (k + 0.5) + turn * 0.2, z], [w, th, w], colour, collide=False,
                      r=[0.0, turn + 0.2, 0.0])


def _far_lake(isle: Isle) -> None:
    """Out on the lake: rows of other gardens with their willows, and on the
    crater's rim white villages with red roofs."""
    b = isle.b
    rng = random.Random(23)
    colours = ("#ff9a14", "#e8237c", "#ffd23a", "#ff6fb4", "#f0361e", "#a85af0", "#ffffff")
    for k in range(26):
        a = rng.uniform(0.0, math.tau)
        dist = rng.uniform(205.0, 290.0)
        x, z = math.sin(a) * dist * 1.12, math.cos(a) * dist
        if abs(z) < 176.0 and abs(x) < 206.0:
            continue
        w, d = rng.uniform(26.0, 46.0), rng.uniform(7.0, 11.0)
        turn = a + rng.uniform(-0.3, 0.3)
        c, sn = math.cos(turn), math.sin(turn)
        b.box([x, -0.6, z], [w, 1.4, d], SOIL, collide=False, r=[0.0, turn, 0.0])
        for q in range(3):
            off = (q - 1) * d * 0.3
            b.box([x + sn * off, 0.4, z + c * off], [w * 0.94, 1.0, d * 0.24], colours[(k + q * 2) % len(colours)], collide=False, r=[0.0, turn, 0.0])
        for q in range(4):
            u = (q - 1.5) * w * 0.28
            px, pz = x + c * u + sn * d * 0.52, z - sn * u + c * d * 0.52
            t = rng.uniform(8.0, 13.0)
            b.box([px, t / 2.0, pz], [2.4, t, 2.4], WILLOW[(q + k) % 3], collide=False, r=[0.0, turn + 0.4, 0.0])
    for k in range(15):
        a = k * math.tau / 15.0 + 0.3
        x, z = math.sin(a) * 330.0 * 1.15, math.cos(a) * 330.0
        inx, inz = -math.sin(a), -math.cos(a)
        for q in range(7):
            u, v = rng.uniform(-22.0, 22.0), rng.uniform(24.0, 40.0)
            hx, hz = x + math.cos(a) * u + inx * v, z - math.sin(a) * u + inz * v
            y = -1.0 + (40.0 - v) * 0.5
            w, t = rng.uniform(4.0, 7.0), rng.uniform(4.0, 7.0)
            b.box([hx, y + t / 2.0 - 2.0, hz], [w, t + 4.0, w * 0.8], ("#fff6e6", "#ffe2b8", "#ffd0dc")[q % 3], collide=False, r=[0.0, a, 0.0])
            b.box([hx, y + t + 0.6, hz], [w * 1.16, 1.4, w * 0.96], ("#d8502e", "#c8442a")[q % 2], collide=False, r=[0.0, a, 0.0])
        if k % 3 == 0:
            hx, hz = x + inx * 30.0, z + inz * 30.0
            b.box([hx, 8.0, hz], [5.0, 20.0, 5.0], "#fff6e6", collide=False, r=[0.0, a, 0.0])
            b.sphere([hx, 19.0, hz], [6.4, 5.6, 6.4], "#ffc22e", collide=False, r=[0.0, 0.3, 0.0])


def _treasure(isle: Isle) -> None:
    """Where X may mark the spot and where loose treasure turns up (the
    gardens' own are theirs, :func:`_gardens`): each place's twin lies across
    the temple from it."""
    b = isle.b
    for sx in (-1.0, 1.0):
        h = Half(isle, sx)
        for x, z, below, name in ((80.0, -112.0, 12.0, h.pick("Grandfather's roots", "Grandmother's roots")),
                                  (105.0, -25.6, 6.0, "the boat painters' yard"),
                                  (96.0, 66.5, 6.0, h.pick("the mercado", "the flower market")),
                                  (22.6, -74.0, 2.0, "the ballcourt"),
                                  (79.5, 123.2, 12.0, h.pick("the top of the cactus hill", "the top of the maize hill")),
                                  (28.6, 77.0, 3.0, "the lawns by the Eye"),
                                  (30.4, 57.0, -12.0, "the halls under the lake")):
            isle.dig(sx * x, h.floor(x, z, below), z, name)
        for x, z, below, what, name in (
                (76.4, -110.4, 20.0, "any", h.pick("Grandfather's deck", "Grandmother's deck")),
                (70.0, -117.2, 12.0, "bar", h.pick("Grandfather's hollow", "Grandmother's hollow")),
                (46.0, -63.0, 20.0, "any", "the aqueduct"),
                (106.8, -74.8, 20.0, "gem", "the cistern's roof"),
                (101.2, -70.4, 6.0, "any", "the cistern"),
                (62.4, -60.4, 6.0, "bar", h.pick("the feather weavers' hall", "the obsidian works")),
                (53.6, -59.6, 16.0, "any", h.pick("the weavers' roof", "the works' roof")),
                (14.0, -65.0, 8.0, "any", "the ballcourt's steps"),
                (26.6, 8.0, 22.0, "gem", h.pick("the eastern smile", "the western smile")),
                (66.8, -26.2, 6.0, "bar", "the mask maker's"),
                (76.0, 23.4, 14.0, "any", "the arcade's terrace"),
                (102.2, 66.5, 6.0, "any", h.pick("the mercado", "the flower market")),
                (84.6, 123.4, 12.0, "any", h.pick("the cactus hill", "the maize hill")),
                (23.6, 131.6, 1.0, "gem", "the painted boats"),
                (44.0, 66.0, -12.0, "any", "the galleries"),
                (9.4, 116.4, -12.0, "bar", "the grotto")):
            isle.loot(sx * x, h.floor(x, z, below), z, what, name)
    isle.loot(0.0, floor(b, 0.0, 0.0, 20.0), 0.0, "gem", "the Hall of Petals")
    isle.loot(0.0, floor(b, 0.0, -13.6, 4.0), -13.6, "any", "the flower shrine")
    isle.loot(0.0, floor(b, 0.0, 73.0, -8.0), 73.0, "gem", "the Old One's head")
    isle.loot(0.0, floor(b, 0.0, 144.6, 6.0), 144.6, "any", "behind the band")


def _life(isle: Isle) -> None:
    """What moves that belongs to no place in particular: the boats, the
    animals, the kites, the petals in the air, the Smoker's plume."""
    b = isle.b
    alt = TEMPLE[4][2]
    b.rig("xo_feathers", 0.0, alt + 14.8, 0.0)
    b.rig("xo_petals", 0.0, 0.0, 0.0)
    b.rig("xo_glitter", 0.0, SEA_TOP, 0.0)
    b.rig("xo_plume", -250.0, 229.0, -600.0)
    b.rig("xo_boats", 0.0, SEA_TOP, 0.0, x=42.0, north=-141.0, south=155.0, n=4)
    b.rig("xo_yearwheel", 0.0, TEMPLE[2][2] + 4.4, 8.28, yaw=math.pi, r=3.3)
    b.rig("xo_butterflies", -58.0, 23.0, -114.0, q=[58.0, 23.0, -114.0], arc=-5.0, r=5.0, n=44)
    b.rig("xo_frogs", 0.0, SEA_TOP + 0.16, -119.0, n=7, points=[[round(x, 2), 0.0, round(z + 119.0, 2)] for x, z, _ in PADS])
    b.rig("xo_egrets", 0.0, 52.0, 0.0, r=136.0, n=7)
    b.rig("xo_ducks", 0.0, SEA_TOP, -152.0, rx=16.0, rz=5.0, n=6)
    for sx in (-1.0, 1.0):
        h = Half(isle, sx)
        h.rig("xo_conch", 27.0, 20.2, -8.6, yaw=math.pi / 2.0, seed=int(sx + 2))
        for z, seed in ((-44.0, 1), (20.0, 2), (92.0, 3)):
            h.rig("xo_axolotls", 42.0, SEA_TOP, z, n=2, rx=2.2, rz=11.0, r=11.0, s=0.72, seed=seed + int(sx))
        h.rig("xo_axolotls", 33.0, SEA_TOP, 133.5, n=3, rx=8.0, rz=3.2, r=9.0, s=1.1, hat=1 if h.west else 0, seed=7 + int(sx))
        h.rig("xo_axolotls", 17.4, POOL_TOP, 99.0, n=2, rx=1.5, rz=8.0, r=8.0, s=0.55, seed=5 + int(sx))
        h.rig("xo_butterflies", 64.0, 15.6, 25.4, r=7.0, n=12, seed=3 + int(sx))
        b.rig("xo_hummers", h.x(64.6), 10.0, 19.9, n=2, points=[[-11.4, 0.2, 0.0], [-3.8, 0.5, 0.0], [3.8, 0.1, 0.0], [11.4, 0.4, 0.0]])
        b.rig("xo_hummers", h.x(28.5), LAND + 2.9, 66.8, n=1, points=[[-3.4, 0.0, 1.5], [0.0, 0.3, 1.6], [3.2, 0.0, -1.5], [-1.0, 0.2, -1.6]])
        h.rig("xo_heron", 66.0, -0.4, coast(66.0) + 2.0, r=6.0)
        h.rig("xo_kites", 62.0, h.floor(62.0, 123.4, 14.0), 123.4, up=34.0, seed=int(sx + 1), side=sx)
        h.rig("xo_ducks", 76.0, SEA_TOP, 145.0, rx=12.0, rz=3.5, n=4, seed=int(sx + 4))
    b.rig("xo_kites", -28.0, QUAY, 123.0, up=46.0, seed=5, side=-0.6)
    # a dog on its rounds of Painters' Row, a cat on the roof over the way
    b.rig("xo_dog", -66.0, QUAY + 0.06, -16.8, points=[[13.0, 0.0, 0.9], [-13.0, 0.0, 0.9], [-14.4, 0.0, -0.6], [-12.0, 0.0, -1.6], [12.0, 0.0, -1.6], [14.4, 0.0, -0.4]])
    b.rig("xo_cat", 52.4, QUAY + 9.4 + 1.8, -21.3, yaw=0.3, colour="#f4a030")
    b.rig("xo_cat", -72.4, QUAY + 8.8 + 1.8, -21.3, yaw=-0.3, colour="#4a4450")
    west = Half(isle, -1.0)
    for k, (x, z) in enumerate(((64.0, 112.8), (68.6, 113.2))):
        b.rig("xo_crow", -x, west.floor(x, z, 14.0), z, seed=k)
    # whoever is at the ball game, on the steps
    points = []
    for k, x in enumerate((-16.0, -12.4, -4.6, 4.4, 12.0, 15.8)):
        y = floor(b, x, -69.0, 5.0)
        points.append([x, round(y - 0.45, 2), 7.0])
    b.rig("xo_fans", 0.0, 0.45, -76.0, points=points, seed=2)
    # the small person with the tall hat: where it has been seen
    spots, yaws = [], []
    for x, z, below, yaw in ((PADS[2][0], PADS[2][1], 2.0, 0.4), (28.5, 82.6, 4.0, math.pi), (-96.4, 20.0, 3.0, 1.2), (53.0, -58.4, 16.0, 0.6),
                             (-86.4, 124.0, 12.0, 2.8), (107.4, -59.6, 18.0, 0.9), (-31.6, 59.6, -12.0, 2.2), (18.0, 136.4, 3.0, 0.2)):
        spots.append([round(x, 2), round(floor(b, x, z, below), 2), round(z, 2)])
        yaws.append(yaw)
    b.rig("xo_gnome", 0.0, 0.0, 0.0, points=spots, yaws=yaws)


def _meta(isle: Isle) -> None:
    b = isle.b
    for x, z, name in ((-SHIP_X, 0.0, "the Scarlet Queen"), (SHIP_X, 0.0, "the Blue Marlin"),
                       (0.0, 0.0, "the temple"), (0.0, -76.0, "the ballcourt"), (0.0, 77.0, "the Eye"),
                       (0.0, 119.0, "the landing"), (0.0, -119.0, "the frog marsh")):
        b.landmark(x, z, name)
    b.camera(0.0, 62.0, 176.0, 0.0, 4.0, -10.0)
    b.camera(150.0, 30.0, 60.0, 0.0, 6.0, -10.0)
    b.camera(100.0, 9.0, 6.0, 0.0, 9.0, 0.0)
    b.camera(-20.0, -10.0, 46.0, 4.0, -14.0, 76.0)
    b.extra["dry"] = [[-40.0, 40.0, 40.0, 122.0, BOTTOM + 0.5], [-6.0, 6.0, 12.0, 41.0, 3.0],
                      [36.0, 50.0, 60.0, 72.0, BOTTOM + 0.5], [-50.0, -36.0, 60.0, 72.0, BOTTOM + 0.5],
                      [50.0, 80.0, 60.0, 72.0, 3.0], [-80.0, -50.0, 60.0, 72.0, 3.0]]
    b.extra.update({"accent": "#ff9a14", "twist": "drift", "drift_every": [44, 58], "drift_for": 26.0, "warn": 6.0,
                    "twist_line": "the gardens are coming loose"})


def build(b: ArenaArea) -> None:
    rng = random.Random(0x0C41)
    isle = Isle(b, rng)
    PADS.clear()
    g = _ground(isle)
    _shape(g)
    g.lay(b)
    _lake(isle, g)
    _temple(isle)
    _hall_stair(isle)
    _bridges(isle)
    _aqueduct(isle)
    _ballcourt(isle)
    _workshops(isle)
    _cellars(isle)
    _markets(isle)
    _row(isle)
    _arcade(isle)
    _plazas(isle)
    _trees(isle)
    _terraces(isle)
    _eye(isle)
    _landing(isle)
    _marsh(isle)
    _gardens(isle)
    _shores(isle)
    _cenote(isle)
    _horizon(isle)
    _far_lake(isle)
    galleon(isle, "red", 0.0)
    galleon(isle, "blue", 0.0)
    _treasure(isle)
    _life(isle)
    _meta(isle)
