"""The Unfinished Map: an island on a sheet of parchment on somebody's desk,
and the somebody is still drawing it.  The brush has been over the north of
it -- every height in its own colour, the way an atlas does it, sepia
contours, a jungle painted outside its lines, a mountain that is only a blot
-- and stopped in the middle of the sheet in ragged strokes; south of that
there is nothing but clean paper and ink; and the last of it is construction
lines in pencil, with the set square, the protractor and the pencil itself
left lying on them.  The sheet was folded in three while the ink was wet:
the two folds are canyons with ink lying deep in them, and the east half is
the print of the west, named afterwards by somebody who had run out of names.
Round it stands the desk --
the inkwell, the mug, the candle, the books and the cat on the books -- and
over the south edge of it all bends the colossal cartographer, quill in hand.

Layout (north is -z; the Scarlet Corsairs' ship off the west shore, the
Azure Buccaneers' off the east)::

            moth corner                                          burnt corner
    z -118 ---------------|fold|------ the north strand ------|fold|---------
    z  -96   Hatching     | P0 |        ( MOUNT BLOT )        | P0 |  Hatching
    z  -76     Hills      |    |    a crater full of ink,     |    |    Hills
             the press    |    |    the Black Gallery in it   |    |  the press
    z  -56    in them     | P1 |  saddle | the ridge | saddle | P1 |   in them
    z  -30  jungle,       |    |                              |    |   jungle,
             paint box    |bb  |    [ the plateau, y 14 ]     |  bb|  paint box
   SCARLET   compass  tape|====|    [  THE TITLE, idol  ]     |====|tape  compass  MARLIN
    QUEEN     rose    tower    |    [ the Blank Spaces  ]     |    tower   rose
    z  24    Surveyor's   |bb  |    [   under it, y 0   ]     |  bb| Surveyor's
    z  56    terraces     | P2 |  saddle |  the cut  | saddle | P2 | terraces
    z  76     pencil      |    |       ( the Coffee-Ring      |    |  pencil
    z  96      flats      | P3 |           Lagoon )           | P3 |   flats
    z 112 ==============the scale bar, black and white, over both folds==========
             inset map                                          inset map

The halves are mirror images.  Ways over a fold: the strip of sticky tape
from the top of the tape tower to the plateau (high, straight, and it
sticks); the blots at z = -24 and 24, down by the ink, to the doors of the
Blank Spaces; the scale bar along the south; wading round the ends -- and
the quill's own bridges, P0 to P3, of which two pairs stand at any time.
The Blank Spaces, the tunnel under the ridge and the Black Gallery join up
under the whole of the middle; the crater has no bottom.

The twist is the quill (``extra["twist"] = "quill"``, app/game/worlds/
area_rules/plunder_bay/inkwell.py): the cartographer leans over and writes.
It inks a pair of bridges in, plank by plank -- switchable solids, five to a
span -- marks two fresh X's, flicks gilding about, and scratches out an old
pair from under whoever is on it.
"""
from __future__ import annotations

import math
import random
from collections import defaultdict
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from ..kit import ArenaArea, carve, flight, sign_decal, slab
from .common import SEA_TOP, SEABED, SHIP_X, Isle, galleon

Rect = Tuple[float, float, float, float]

HALF = (170.0, 130.0)
SKY = {"top": "#a9d9d2", "horizon": "#f6ecd2", "sun": [0.34, 0.78, 0.42], "clouds": 0.0, "tint": "#fff6e0"}
AMBIENT = "#e6dcc4"
GROUND = "#efe2c2"
FOG = 900.0

# ----------------------------------------------------------------- colours
INK = "#1d1712"
SEPIA = "#6a4424"
PENCIL = "#8d8c90"
RED = "#c8382c"                                 # the red ink corrections are made in
PAPER = ("#faf5e8", "#f5eedd", "#f1e8d3")       # where nothing is painted yet
SHEET = ("#ecdfbd", "#e8dab6")                  # the bare sheet, under the sea
SCUFF = ("#f3ecdc", "#ece4d2")                  # rubbed out and drawn again: the pencil end
FACE = "#f1e7d0"                                # the side of a cliff of paper
TINTS = ("#94c674", "#a8cf78", "#bdd77e", "#d3dc86", "#e6da8c", "#efcd84", "#edbb74", "#e5a764",
         "#d99256", "#ca7e4a", "#b86d42", "#a55d3a", "#924f34", "#7f432e", "#f7f3ea")
BLOT = ("#2b2833", "#25222c", "#312d3a", "#1f1c26")
SCRATCH = "#cfc6b6"                             # lines scratched white out of the black
SEAS = ("#b4e0cf", "#86ccc0", "#5fb4b4", "#4299a6")   # the sea's tints, shallow to deep
WASH = "#8fd6cc"
FOLD_INK = "#1f4a7c"                            # what has run into the folds
FOLD_FLOOR = "#6f93a8"
CHAR = ("#2c2420", "#3a2e28", "#221c1a")
EMBER = "#ff7a2a"
GOLD = "#e0b040"
LEAF = ("#4fa85a", "#3f9450", "#6abb62")
TEAL = ("#35a79c", "#2a9088")
CORAL = ("#ef7d62", "#e5674e")
VIOLET = "#8c6cbc"
COFFEE = ("#b98a56", "#a97844")
WOOD = ("#a8794c", "#94683e", "#b98a5a")

# ------------------------------------------------------------------ layout
L0, RISE = 0.4, 1.4                 # every floor here is on the same ladder of heights
MID = 36.0                          # the middle panel's half width
FOLD = (36.0, 56.0)                 # a fold: the sheet was folded in three
FOLD_BED = -6.0
FLOOR = -6.5                        # how far down a bank of a fold goes
NORTH, SOUTH = -120.0, 120.0
CELL = 3.0


def lv(k: int) -> float:
    """The k-th height of the ladder."""
    return round(L0 + RISE * k, 2)


BLANK = lv(0)                       # 0.4: the Blank Spaces and everything under the ground
SHORE = lv(1)                       # 1.8: the landings
LOW = lv(2)                         # 3.2: the outer bridges
HIGH = lv(5)                        # 7.4: the inner ones
RIDGE = lv(9)                       # 13.0: the ridge from the plateau to the mountain
TOP = lv(10)                        # 14.4: the plateau
ROOF = 12.4                         # the Blank Spaces' ceiling
CAVE = 11.6                         # the Black Gallery's
CREST = 28.4                        # the title's top, where the idol stands

# the quill's bridges: (z, deck) of each pair, outer north to outer south
SPANS = ((-96.0, LOW), (-56.0, HIGH), (56.0, HIGH), (96.0, LOW))
SPAN_W = 8.0
SPAN_CUTS = 5                       # how many strokes a span is drawn in
STANDING = (0, 2)                   # the pairs that stand when a haul begins

TAPE = (33.0, 60.0, -5.0, 5.0)      # the sticky tape, and its top
TAPE_Y = 14.9
TOWER = (56.0, 95.0, -9.0, 9.0)     # the tape tower
ROSE = (103.0, 0.0)                 # the compass rose on the landing
BOX = (84.0, 110.0, -41.0, -26.0)   # the paint box
HALL = (77.0, 95.0, -90.0, -69.0)   # the press room in Hatching Hills
HALL_TOP = 12.0
HOUSE = (75.0, 93.0, 38.0, 52.0)    # the Surveyor's house
TERRACE = lv(7)                     # 10.2: what it stands on
RING = (0.0, 86.0)                  # the coffee ring
INSET = (86.0, 106.0, 89.0, 105.0)  # the inset map in the corner
BAR = (108.0, 113.8)                # the scale bar (z)


# ================================================================== numbers
def clamp(v: float, lo: float, hi: float) -> float:
    return lo if v < lo else (hi if v > hi else v)


def smooth(t: float) -> float:
    t = clamp(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def bump(x: float, z: float, cx: float, cz: float, rx: float, rz: float, top: float, core: float) -> float:
    """A hill: flat on top out to ``core``, easing down to nothing at its rim."""
    d = math.hypot((x - cx) / rx, (z - cz) / rz)
    if d >= 1.0:
        return -9.0
    return top if d <= core else top * smooth((1.0 - d) / (1.0 - core))


def snap(h: float) -> float:
    """The rung of the ladder nearest ``h``."""
    return lv(int(round((h - L0) / RISE)))


def rung(h: float) -> int:
    return int(round((h - L0) / RISE))


def mirror(r: Rect) -> Rect:
    return (-r[1], -r[0], r[2], r[3])


def within(x: float, z: float, r: Rect) -> bool:
    return r[0] < x < r[1] and r[2] < z < r[3]


def noise(x: float, z: float) -> float:
    return (math.sin(x * 0.31 + z * 0.17) * math.cos(z * 0.23 - x * 0.11)
            + 0.5 * math.sin(x * 0.07 + z * 0.29 + 1.3)) / 1.5


def hashed(n: float) -> float:
    v = math.sin(n * 127.1 + 311.7) * 43758.5453
    return v - math.floor(v)


# =============================================================== the pen
class Pen:
    """The ink.  Every block drawn with it is remembered by its edges; at
    the end (:meth:`dry`) the edges are joined into long strokes, whatever is
    hidden behind or run on by another block is left out, and what remains --
    the edges an artist would draw -- is laid down as thin dark battens let
    into the corner, standing a hair proud of both faces."""

    PROUD = 0.05

    def __init__(self, b: ArenaArea):
        self.b = b
        self.runs: Dict[Tuple, List[Tuple[float, float, float]]] = defaultdict(list)

    def edge(self, axis: str, a: float, c: float, u: float, v: float, su: int, sv: int, w: float,
             colour: str, over: float = 0.0, crease: str = "") -> None:
        """An edge along ``axis`` from a to c at (u, v) -- the two other
        coordinates, in x, y, z order -- with the block on the far side of su
        and sv from it.  ``over``: how far the stroke runs on past a corner.
        ``crease``: the edge is where the block meets a floor or a ceiling,
        and is drawn all the same; which of the two coordinates is the height."""
        if c - a > 0.05:
            self.runs[(axis, round(u, 3), round(v, 3), su, sv, w, colour, crease)].append(
                (round(a, 3), round(c, 3), over))

    def box(self, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, w: float = 0.24,
            colour: str = INK, edges: str = "ts", over: float = 0.0) -> None:
        """The edges of a block: t round its top, s down its corners, f along
        its foot (c round its top where that is against a ceiling)."""
        x0, x1 = min(x0, x1), max(x0, x1)
        z0, z1 = min(z0, z1), max(z0, z1)
        for level, sy, on, crease in ((y1, 1, "t" in edges, 0), (y0, -1, "f" in edges, 1), (y1, 1, "c" in edges, 1)):
            if not on:
                continue
            for z, s in ((z0, -1), (z1, 1)):
                self.edge("x", x0, x1, level, z, sy, s, w, colour, over, "u" if crease else "")
            for x, s in ((x0, -1), (x1, 1)):
                self.edge("z", z0, z1, x, level, s, sy, w, colour, over, "v" if crease else "")
        if "s" in edges:
            for x, sx in ((x0, -1), (x1, 1)):
                for z, sz in ((z0, -1), (z1, 1)):
                    self.edge("y", y0, y1, x, z, sx, sz, w, colour, over)

    def dry(self) -> int:
        """Lay the strokes down; returns how many there were."""
        b = self.b
        size = 12.0
        grid: Dict[Tuple[int, int], List[int]] = defaultdict(list)
        solids: List[Tuple[Tuple[float, float], ...]] = []
        for part in b.parts[b.start:]:
            s = part["s"]
            if part.get("t") != "box" or "r" in part or part.get("a", 1.0) < 0.999 or not part.get("col") or \
                    min(s) < 0.28:
                continue
            x, y, z = part["p"][0] - b.ox, part["p"][1], part["p"][2] - b.oz
            solids.append(((x - s[0] / 2, x + s[0] / 2), (y - s[1] / 2, y + s[1] / 2), (z - s[2] / 2, z + s[2] / 2)))
            for cx in range(int((x - s[0] / 2) // size), int((x + s[0] / 2) // size) + 1):
                for cz in range(int((z - s[2] / 2) // size), int((z + s[2] / 2) // size) + 1):
                    grid[(cx, cz)].append(len(solids) - 1)
        laid, near = 0, 0.12
        for (axis, u, v, su, sv, w, colour, crease), spans in self.runs.items():
            ai, ui, vi = {"x": (0, 1, 2), "y": (1, 0, 2), "z": (2, 0, 1)}[axis]
            spans.sort()
            joined: List[List[float]] = []
            for a, c, over in spans:
                if joined and a <= joined[-1][1] + 0.02:
                    if c > joined[-1][1]:
                        joined[-1][1], joined[-1][3] = c, over
                else:
                    joined.append([a, c, over, over])
            # just outside the edge three ways: over the top, off the face,
            # and off the corner -- something solid at any of them, and it is
            # no edge there
            probes = ((u + su * near, v - sv * near), (u - su * near, v + sv * near), (u + su * near, v + sv * near))
            if crease:                               # only: is there air in front of the face?
                probes = probes[1:2] if crease == "u" else probes[:1]
            for a, c, oa, oc in joined:
                cells = set()
                if axis == "y":
                    for dx in (-0.3, 0.3):
                        for dz in (-0.3, 0.3):
                            cells.add((int((u + dx) // size), int((v + dz) // size)))
                else:
                    for k in range(int(a // size), int(c // size) + 1):
                        for off in (-0.3, 0.3):
                            cells.add((k, int((v + off) // size)) if axis == "x" else (int((u + off) // size), k))
                found = set()
                for key in cells:
                    found.update(grid.get(key, ()))
                hidden = []
                for i in found:
                    s = solids[i]
                    if s[ai][1] > a and s[ai][0] < c and any(
                            s[ui][0] < pu < s[ui][1] and s[vi][0] < pv < s[vi][1] for pu, pv in probes):
                        hidden.append(s[ai])
                hidden.sort()
                at, pieces = a, []
                for h0, h1 in hidden:
                    if h0 > at + 0.02:
                        pieces.append((at, h0))
                    at = max(at, h1)
                if at < c - 0.02:
                    pieces.append((at, c))
                for p0, p1 in pieces:
                    e0 = p0 - (oa if p0 <= a + 0.01 else 0.0)
                    e1 = p1 + (oc if p1 >= c - 0.01 else 0.0)
                    if e1 - e0 >= 0.2:
                        self.lay(axis, e0, e1, u, v, su, sv, w, colour)
                        laid += 1
        self.runs.clear()
        return laid

    def lay(self, axis: str, a: float, c: float, u: float, v: float, su: int, sv: int, w: float, colour: str) -> None:
        cu, cv = u + su * (self.PROUD - w / 2.0), v + sv * (self.PROUD - w / 2.0)
        m, n = (a + c) / 2.0, c - a + 0.06            # (a hair past the corner: never flush with the face it ends on)
        if axis == "x":
            self.b.box([m, cu, cv], [n, w, w], colour, collide=False)
        elif axis == "y":
            self.b.box([cu, m, cv], [w, n, w], colour, collide=False)
        else:
            self.b.box([cu, cv, m], [w, w, n], colour, collide=False)


# =========================================================== building blocks
class Draw:
    """The map under construction.  Whatever is given in the east half's
    coordinates (x from 0 out) is built there and, as its print, in the west.
    A colour may be a pair: the east's and the west's."""

    def __init__(self, isle: Isle, pen: Pen):
        self.isle, self.pen, self.b = isle, pen, isle.b
        self.corner_spots: List[Tuple[float, float, float, float, float]] = []      # (see _corners)

    def sides(self, x0: float, x1: float) -> Tuple[float, ...]:
        return (1.0,) if x0 < 0.0 < x1 else (1.0, -1.0)

    @staticmethod
    def shade(colour, sx: float) -> str:
        return colour if isinstance(colour, str) else colour[0 if sx > 0 else 1]

    def box(self, x0, x1, y0, y1, z0, z1, colour, ink=0.0, line=INK, edges="ts", over=0.0, **kw):
        """A block, and its print.  ``ink`` is the width of the strokes along
        its edges (``edges``: t top, s sides, f foot); 0 draws none."""
        out = None
        for sx in self.sides(x0, x1):
            xa, xb = sorted((sx * x0, sx * x1))
            out = self.b.box([(xa + xb) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0], [xb - xa, y1 - y0, z1 - z0],
                             self.shade(colour, sx), **kw)
            if ink:
                self.pen.box(xa, xb, y0, y1, z0, z1, ink, self.shade(line, sx), edges, over)
        return out

    def cyl(self, x, z, y0, y1, dia, colour, t="cyl", **kw):
        out = None
        for sx in ((1.0,) if abs(x) < 1e-6 else (1.0, -1.0)):
            out = self.b.add(t, [sx * x, (y0 + y1) / 2.0, z], [dia, y1 - y0, dia], self.shade(colour, sx), **kw)
        return out

    def blob(self, x, y, z, size, colour, **kw):
        """A ball (or an egg) of paint."""
        for sx in ((1.0,) if abs(x) < 1e-6 else (1.0, -1.0)):
            self.b.sphere([sx * x, y, z], list(size) if isinstance(size, (tuple, list)) else [size] * 3,
                          self.shade(colour, sx), **kw)

    def rod(self, a, c, w, colour, both=True, **kw):
        """A straight line in the air (or a string, or a spar) from a to c."""
        kw.setdefault("collide", False)
        for sx in ((1.0, -1.0) if both else (1.0,)):
            ax, cx = sx * a[0], sx * c[0]
            vx, vy, vz = cx - ax, c[1] - a[1], c[2] - a[2]
            n = math.sqrt(vx * vx + vy * vy + vz * vz)
            self.b.box([(ax + cx) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0], [w, n, w], self.shade(colour, sx),
                       r=[math.acos(clamp(vy / n, -1.0, 1.0)), math.atan2(vx, vz), 0.0], **kw)

    def flat(self, x0, x1, z0, z1, y, colour, h=0.06, **kw):
        """Paint on a floor whose top is ``y``: nothing to trip over."""
        return self.box(x0, x1, y, y + h, z0, z1, colour, collide=False, **kw)

    def stairs(self, axis, near, far, lo, hi, y0, y1, colour, rise=1.2, ink=0.16, line=INK, fill=None, **kw):
        """A flight from ``near`` (at y0) to ``far`` (at y1), each tread
        inked.  Along x it is mirrored end for end with its print."""
        n = max(1, int(math.ceil(abs(y1 - y0) / rise - 1e-6)))
        run, dy = (far - near) / n, (y1 - y0) / n
        base = min(y0, y1) if fill is None else fill
        for i in range(n):
            a, c = near + run * i, near + run * (i + 1)
            top = y0 + dy * (i + 1)
            if top - base < 0.02:
                continue                             # (the last tread is the floor itself)
            if axis == "x":
                self.box(a, c, base, top, lo, hi, colour, ink=ink, line=line, edges="t", **kw)
            else:
                self.box(lo, hi, base, top, min(a, c), max(a, c), colour, ink=ink, line=line, edges="t", **kw)


# ================================================================ lettering
# Capitals as a nib draws them, on a cell 4 wide and 6 high: strokes, each a
# run of points; downstrokes are laid thick and the rest thin.
_FONT: Dict[str, Tuple[float, Tuple[Tuple[Tuple[float, float], ...], ...]]] = {
    "A": (4.2, (((0, 0), (2.1, 6), (4.2, 0)), ((0.8, 2.1), (3.4, 2.1)))),
    "B": (3.6, (((0, 0), (0, 6), (2.2, 6), (3.2, 5.2), (3.2, 4), (2.2, 3.2), (0, 3.2)),
                ((2.2, 3.2), (3.6, 2.4), (3.6, 0.9), (2.4, 0), (0, 0)))),
    "C": (3.8, (((3.8, 5), (2.8, 6), (1.2, 6), (0, 4.6), (0, 1.4), (1.2, 0), (2.8, 0), (3.8, 1)),)),
    "D": (3.9, (((0, 0), (0, 6), (2.4, 6), (3.9, 4.5), (3.9, 1.5), (2.4, 0), (0, 0)),)),
    "E": (3.2, (((3.2, 6), (0, 6), (0, 0), (3.2, 0)), ((0, 3.1), (2.4, 3.1)))),
    "F": (3.2, (((3.2, 6), (0, 6), (0, 0)), ((0, 3.1), (2.4, 3.1)))),
    "G": (3.9, (((3.8, 5), (2.8, 6), (1.2, 6), (0, 4.6), (0, 1.4), (1.2, 0), (2.9, 0), (3.9, 1), (3.9, 2.8), (2.4, 2.8)),)),
    "H": (3.8, (((0, 0), (0, 6)), ((3.8, 0), (3.8, 6)), ((0, 3.1), (3.8, 3.1)))),
    "I": (0.8, (((0.4, 0), (0.4, 6)),)),
    "J": (2.8, (((2.8, 6), (2.8, 1.2), (1.9, 0), (0.9, 0), (0, 1.2)),)),
    "K": (3.6, (((0, 0), (0, 6)), ((3.5, 6), (0, 2.6)), ((1.2, 3.7), (3.6, 0)))),
    "L": (3.1, (((0, 6), (0, 0), (3.1, 0)),)),
    "M": (4.8, (((0, 0), (0.4, 6), (2.4, 1.4), (4.4, 6), (4.8, 0)),)),
    "N": (3.9, (((0, 0), (0, 6), (3.9, 0), (3.9, 6)),)),
    "O": (4.1, (((1.3, 0), (0, 1.6), (0, 4.4), (1.3, 6), (2.8, 6), (4.1, 4.4), (4.1, 1.6), (2.8, 0), (1.3, 0)),)),
    "P": (3.5, (((0, 0), (0, 6), (2.3, 6), (3.5, 5.1), (3.5, 3.7), (2.3, 2.8), (0, 2.8)),)),
    "Q": (4.1, (((1.3, 0), (0, 1.6), (0, 4.4), (1.3, 6), (2.8, 6), (4.1, 4.4), (4.1, 1.6), (2.8, 0), (1.3, 0)),
                ((2.4, 1.6), (4.3, -0.8)))),
    "R": (3.7, (((0, 0), (0, 6), (2.3, 6), (3.4, 5.1), (3.4, 3.8), (2.3, 2.9), (0, 2.9)), ((1.8, 2.9), (3.7, 0)))),
    "S": (3.5, (((3.4, 5.1), (2.5, 6), (1, 6), (0.1, 5), (0.3, 3.9), (3.1, 2.4), (3.5, 1.2), (2.6, 0), (0.9, 0), (0, 0.9)),)),
    "T": (3.8, (((0, 6), (3.8, 6)), ((1.9, 6), (1.9, 0)))),
    "U": (3.9, (((0, 6), (0, 1.3), (1.2, 0), (2.7, 0), (3.9, 1.3), (3.9, 6)),)),
    "V": (4.0, (((0, 6), (2, 0), (4, 6)),)),
    "W": (5.4, (((0, 6), (1.4, 0), (2.7, 4.6), (4, 0), (5.4, 6)),)),
    "X": (3.8, (((0, 0), (3.8, 6)), ((0, 6), (3.8, 0)))),
    "Y": (3.8, (((0, 6), (1.9, 3), (3.8, 6)), ((1.9, 3), (1.9, 0)))),
    "Z": (3.6, (((0, 6), (3.6, 6), (0, 0), (3.6, 0)),)),
    "0": (3.4, (((1, 0), (0, 1.4), (0, 4.6), (1, 6), (2.4, 6), (3.4, 4.6), (3.4, 1.4), (2.4, 0), (1, 0)),)),
    "1": (1.6, (((0, 4.8), (1.2, 6), (1.2, 0)),)),
    "2": (3.4, (((0, 4.8), (0.9, 6), (2.5, 6), (3.3, 4.9), (3, 3.6), (0, 0), (3.4, 0)),)),
    "3": (3.3, (((0, 5.2), (0.9, 6), (2.4, 6), (3.1, 5), (2.4, 3.2), (1.2, 3.1)), ((2.4, 3.2), (3.3, 1.6), (2.4, 0), (0.8, 0), (0, 0.9)))),
    "4": (3.6, (((2.7, 0), (2.7, 6), (0, 1.8), (3.6, 1.8)),)),
    "5": (3.3, (((3.1, 6), (0.4, 6), (0.2, 3.4), (2.2, 3.7), (3.3, 2.5), (3.2, 1), (2.2, 0), (0.7, 0), (0, 0.8)),)),
    "6": (3.3, (((2.9, 6), (0.8, 4), (0, 1.8), (0.9, 0), (2.4, 0), (3.3, 1.5), (2.4, 3.1), (0.6, 2.8)),)),
    "7": (3.3, (((0, 6), (3.3, 6), (1.2, 0)),)),
    "8": (3.3, (((1.6, 3.2), (0.3, 4.4), (0.9, 6), (2.4, 6), (3, 4.4), (1.6, 3.2), (0, 1.6), (0.8, 0), (2.5, 0), (3.3, 1.6), (1.6, 3.2)),)),
    "9": (3.3, (((0.4, 0), (2.5, 2), (3.3, 4.2), (2.4, 6), (0.9, 6), (0, 4.5), (0.9, 2.9), (2.7, 3.2)),)),
    "'": (0.8, (((0.5, 6), (0.2, 4.6)),)),
    ".": (0.8, (((0.4, 0), (0.4, 0.5)),)),
    ",": (0.8, (((0.5, 0.5), (0.1, -0.9)),)),
    "!": (0.8, (((0.4, 6), (0.4, 1.7)), ((0.4, 0), (0.4, 0.5)))),
    "?": (3.0, (((0, 5), (0.8, 6), (2.2, 6), (3, 4.9), (2.6, 3.6), (1.4, 2.7), (1.4, 1.7)), ((1.4, 0), (1.4, 0.5)))),
    "-": (2.4, (((0.2, 2.8), (2.2, 2.8)),)),
    "(": (1.5, (((1.4, 6.6), (0.3, 4.8), (0.3, 1.2), (1.4, -0.6)),)),
    ")": (1.5, (((0.1, 6.6), (1.2, 4.8), (1.2, 1.2), (0.1, -0.6)),)),
    "&": (4.2, (((4, 0), (0.9, 4.3), (1, 5.6), (1.8, 6), (2.6, 5.4), (2.4, 4.2), (0.3, 2.2), (0.2, 0.8), (1.2, 0), (2.4, 0.3), (4, 2.4)),)),
    " ": (2.4, ()),
}


def spell(text: str, gap: float = 1.5) -> Tuple[List[Tuple[Tuple[float, float], Tuple[float, float]]], float]:
    """``text`` as straight strokes on a line 6 high from 0, and how long the
    line is."""
    out, at = [], 0.0
    for ch in text:
        width, strokes = _FONT[ch]
        for run in strokes:
            for p, q in zip(run, run[1:]):
                out.append(((at + p[0], p[1]), (at + q[0], q[1])))
        at += width + gap
    return out, at - gap


def _nib(dx: float, dy: float, thick: float, thin: float) -> float:
    """How wide a stroke in this direction comes out of a broad nib."""
    n = math.hypot(dx, dy) or 1.0
    return thin + (thick - thin) * abs(dy) / n


def letter(d: Draw, text: str, x: float, z: float, y: float, size: float, colour: str = INK, gap: float = 1.5,
           both: bool = True, turn: float = 0.0, thick: float = 0.0, h: float = 0.07, east: str = "") -> None:
    """Lettering on the ground, read from the south, its middle at (x, z);
    ``turn`` leans the whole line (radians).  ``both``: in both halves, and
    ``east`` is what it says in the east one, if that is something else."""
    thick = thick or size * 0.13
    k = size / 6.0
    c, s = math.cos(turn), math.sin(turn)
    for sx in ((-1.0, 1.0) if both else (-1.0 if x < 0 else 1.0,)):
        strokes, length = spell(east if (east and sx > 0) else text, gap)
        mid = (sx * abs(x)) if both else x
        for (ax, ay), (bx, by) in strokes:
            pts = []
            for px, py in ((ax, ay), (bx, by)):
                u, v = (px - length / 2.0) * k, (3.0 - py) * k
                pts.append((mid + u * c - v * s, z + u * s + v * c))
            (x0, z0), (x1, z1) = pts
            dx, dz = x1 - x0, z1 - z0
            n = math.hypot(dx, dz)
            w = _nib(bx - ax, by - ay, thick, thick * 0.45)
            d.b.box([(x0 + x1) / 2.0, y + h / 2.0, (z0 + z1) / 2.0], [n + w * 0.7, h, w], colour, collide=False,
                    r=[0.0, math.atan2(-dz, dx), 0.0])


def inscribe(d: Draw, text: str, x: float, y: float, z: float, size: float, face: str = "z+", colour: str = INK,
             gap: float = 1.5, thick: float = 0.0, deep: float = 0.12) -> None:
    """Lettering on a wall, its middle at (x, y, z) on the wall's face, read
    from the side it faces."""
    strokes, length = spell(text, gap)
    k = size / 6.0
    thick = thick or size * 0.14
    for (ax, ay), (bx, by) in strokes:
        u0, v0, u1, v1 = (ax - length / 2.0) * k, (ay - 3.0) * k, (bx - length / 2.0) * k, (by - 3.0) * k
        n = math.hypot(u1 - u0, v1 - v0)
        w = _nib(bx - ax, by - ay, thick, thick * 0.45)
        mu, mv, ang = (u0 + u1) / 2.0, (v0 + v1) / 2.0, math.atan2(v1 - v0, u1 - u0)
        size3 = [n + w * 0.7, w, deep]
        if face == "z+":
            d.b.box([x + mu, y + mv, z + deep / 2.0], size3, colour, collide=False, r=[0.0, 0.0, ang])
        elif face == "z-":
            d.b.box([x - mu, y + mv, z - deep / 2.0], size3, colour, collide=False, r=[0.0, math.pi, ang])
        elif face == "x+":
            d.b.box([x + deep / 2.0, y + mv, z - mu], size3, colour, collide=False, r=[0.0, math.pi / 2.0, ang])
        else:
            d.b.box([x - deep / 2.0, y + mv, z + mu], size3, colour, collide=False, r=[0.0, -math.pi / 2.0, ang])


# ================================================================== the land
def relief(d: Draw, area: Rect, cell: float, height: Callable[[float, float], Optional[float]],
           tint: Callable[[float, float, float], object], line: Callable[[float, float, float], Tuple[float, str]],
           base: Callable[[float, float], float]) -> None:
    """Country drawn the way a map draws it: every height a terrace, every
    terrace's rim a contour.  ``height`` is asked at the middle of every cell
    of the east half (None: nothing there), cells alike are joined into
    slabs that stand on ``base``, and the west half is the print of it."""
    x0, x1, z0, z1 = area
    nx, nz = int(round((x1 - x0) / cell)), int(round((z1 - z0) / cell))
    grid: List[List[Optional[Tuple]]] = []
    for j in range(nz):
        row: List[Optional[Tuple]] = []
        for i in range(nx):
            x, z = x0 + (i + 0.5) * cell, z0 + (j + 0.5) * cell
            h = height(x, z)
            row.append(None if h is None else (h, tint(h, x, z), base(x, z), line(h, x, z)))
        grid.append(row)
    for j in range(nz):
        for i in range(nx):
            key = grid[j][i]
            if key is None:
                continue
            # the widest slab of this kind from here, then as deep as it goes
            i1 = i
            while i1 < nx and grid[j][i1] == key:
                i1 += 1
            j1 = j + 1
            while j1 < nz and all(grid[j1][k] == key for k in range(i, i1)):
                j1 += 1
            for jj in range(j, j1):
                for ii in range(i, i1):
                    grid[jj][ii] = None
            h, colour, low, (w, ink) = key
            d.box(x0 + i * cell, x0 + i1 * cell, low, h, z0 + j * cell, z0 + j1 * cell, colour, ink=w, line=ink,
                  edges="t", studs=True)


def shore(z: float) -> float:
    """How far out the wings' shore runs at z (dead straight at the piers)."""
    out = 113.5 + 2.6 * math.sin(z * 0.085 + 0.7) + 1.8 * math.sin(z * 0.19 + 2.1)
    return 112.0 + (out - 112.0) * smooth((abs(z) - 20.0) / 10.0)


def coast(x: float, z: float) -> float:
    """How far (x, z) is inside the land, from the nearest open sea."""
    return min(shore(z) - x, 118.5 + 1.8 * math.sin(x * 0.17) - abs(z))


# level ground in the wings, for what stands on it: (where, height)
WING_FLATS: Tuple[Tuple[Rect, float], ...] = (
    ((56.0, 116.0, -20.0, 20.0), SHORE), ((81.0, 113.0, -45.0, -20.0), SHORE), ((56.0, 63.0, -33.0, -18.0), SHORE),
    ((56.0, 63.0, 18.0, 33.0), SHORE), ((56.0, 68.0, -102.0, -90.0), LOW), ((56.0, 68.0, -63.0, -48.0), HIGH),
    ((56.0, 68.0, 48.0, 63.0), HIGH), ((56.0, 68.0, 90.0, 102.0), LOW), ((71.0, 98.0, 33.0, 57.0), TERRACE),
    ((68.0, 101.0, 66.0, 87.0), LOW), ((83.0, 110.0, 87.0, 108.0), SHORE), ((56.0, 113.0, 108.0, 117.0), BLANK),
    ((69.0, 78.0, -45.0, -39.0), SHORE), ((80.0, 89.0, -66.0, -54.0), SHORE), ((80.0, 89.0, -108.0, -96.0), SHORE))
WING_HILLS = ((86.0, -80.0, 30.0, 33.0, 21.4, 0.10), (64.0, -96.0, 15.0, 10.0, 3.4, 0.6),
              (64.0, -56.0, 17.0, 13.0, 7.6, 0.55), (103.0, -108.0, 13.0, 12.0, 6.0, 0.35),
              (68.0, -38.0, 9.0, 9.0, 4.6, 0.3), (74.0, -26.0, 6.0, 5.0, 3.2, 0.3),
              (84.0, 46.0, 30.0, 25.0, 10.4, 0.45), (64.0, 56.0, 15.0, 13.0, 7.6, 0.55),
              (62.0, 96.0, 15.0, 11.0, 3.4, 0.6), (106.0, 78.0, 9.0, 9.0, 4.6, 0.35), (76.0, 100.0, 9.0, 6.0, 3.2, 0.4))


def under_hill(x: float, z: float) -> bool:
    """Inside Hatching Hills: the press room and the passages to it."""
    return within(x, z, HALL) or (80.0 < x < 89.0 and (-96.0 < z < -90.0 or -69.0 < z < -66.0))


def wing(x: float, z: float) -> Optional[float]:
    """The wings' country: Hatching Hills in the north, the jungle's mounds,
    the landing, the Surveyor's terraces, the pencil flats."""
    c = coast(x, z)
    if c < 0.0:
        return None
    if c < 3.0:
        return -1.8
    if c < 6.0 and abs(z) > 20.0:
        return -0.4
    for r, h in reversed(WING_FLATS):
        if within(x, z, r):
            return h
    h = 1.2 + 0.75 * noise(x * 1.3, z * 1.3)
    for hill in WING_HILLS:
        h = max(h, bump(x, z, *hill))
    if 74.0 < x < 98.0 and -96.0 < z < -66.0:
        h = max(h, TOP)
    return snap(max(0.4, h))


def wing_base(x: float, z: float) -> float:
    if under_hill(x, z):
        return HALL_TOP
    return FLOOR if x < 60.0 else SEABED


def blot(x: float, z: float) -> float:
    """How far out from the middle of Mount Blot, as a splash of ink spreads:
    in lobes."""
    x = abs(x)
    a = math.atan2(x, -(z + 76.0))
    return math.hypot(x, (z + 76.0) / 0.86) / (1.0 + 0.13 * math.cos(3.0 * a + 0.4) + 0.08 * math.cos(5.0 * a + 1.0))


def middle(x: float, z: float) -> Optional[float]:
    """The middle panel, but for the plateau: Mount Blot and its ridge, the
    saddles, the Coffee-Ring Lagoon."""
    c = coast(x, z)
    if c < 0.0:
        return None
    if c < 3.0:
        return -1.8
    if c < 6.0:
        return -0.4
    if abs(z) < 32.0:
        return None
    if z < 0.0:
        r = blot(x, z)
        if x < 2.0 and -78.0 < z < -74.0:
            return None                              # the crater has no bottom
        if 18.0 < x < 28.0 and -62.0 < z < -56.0:
            return None                              # the stairs up out of the gallery
        if r < 8.0:
            return lv(14)
        if r < 12.5:
            return lv(16)
        if r < 18.5:
            return lv(13)
        if r < 25.0 or (x < 4.0 and -102.0 < z < -90.0) or (x < 10.0 and z > -60.0):
            return RIDGE
        if x < 7.0 and z < -100.0:
            return SHORE
        if r < 32.0 and z > -92.0:
            return HIGH
        if z > -63.0:
            return snap(HIGH + clamp((z + 46.0) / 13.0, 0.0, 1.0) * (TOP - HIGH))
        return LOW if z < -84.0 else snap(LOW + (HIGH - LOW) * clamp((z + 84.0) / 14.0, 0.0, 1.0))
    if z > 108.0:
        return BLANK
    if x < 4.0 and 40.0 < z < 62.0:
        return BLANK if z < 46.0 else (SHORE if z < 53.0 else LOW)      # the cut
    if x < 10.0 and z < 40.0:
        return TOP
    r = math.hypot(x - RING[0], z - RING[1])
    if r < 6.0:
        return SHORE
    if r < 18.5:
        return None
    if r < 26.0:
        return LOW
    if z < 66.0:
        start = 56.0 if x < 24.0 else 60.0
        down = clamp((z - start) / 6.0, 0.0, 1.0) * (HIGH - LOW)
        return snap(TOP - clamp((z - 33.0) / 13.0, 0.0, 1.0) * (TOP - HIGH) - down)
    return LOW


def middle_base(x: float, z: float) -> float:
    if z < 0.0:
        if x < 14.0 and -90.0 < z < -62.0:
            return 17.2 if x < 8.0 and -84.0 < z < -68.0 else CAVE
        if (x < 4.0 and (-102.0 < z < -90.0 or -62.0 < z < -32.0)) or (14.0 < x < 18.0 and -62.0 < z < -56.0):
            return CAVE
    elif x < 4.0 and 32.0 < z < 40.0:
        return ROOF
    return FLOOR if x > 34.0 else SEABED


def painted(x: float, z: float) -> bool:
    """Has the brush been here yet?  It stopped in the middle of the sheet,
    in ragged strokes."""
    return z < -9.0 - 10.0 * hashed(math.floor(x / 3.0) * 1.7 + 0.3)


def tint(h: float, x: float, z: float):
    k = rung(h)
    if h < 0.0:
        if z > 10.0:
            return SHEET[k % 2]
        return "#ecd9a4" if h > -1.0 else "#cfe2c0"
    if z < -99.0 and x > 90.0 and coast(x, z) < 24.0 - (x - 90.0) * 0.1 and x + abs(z) > 202.0:
        # the corner: burnt in the east, eaten by the moth in the west
        return (CHAR[k % 3], ("#e9dcba", "#dccba2", "#f1e6c8")[k % 3])
    if painted(x, z):
        return TINTS[int(clamp(k, 0, len(TINTS) - 1))]
    if z > 64.0:
        return SCUFF[k % 2]
    return PAPER[k % 3]


def is_blot(x: float, z: float, h: float) -> bool:
    return z < -32.0 and h >= HIGH and ((blot(x, z) < 32.0 and z > -104.0) or (x < 10.0 and z > -64.0))


def tint_mid(h: float, x: float, z: float):
    if is_blot(x, z, h):
        return BLOT[rung(h) % 4]
    if z > 50.0:
        r = math.hypot(x - RING[0], z - RING[1])
        if 18.0 < r < 26.0 and h == LOW:
            return COFFEE[0] if r > 21.0 else COFFEE[1]
    return tint(h, x, z)


def contour(h: float, x: float, z: float) -> Tuple[float, str]:
    """The line round a height: every fifth one heavy, sepia where it is
    painted, pencil where it is hardly begun."""
    k = rung(h)
    if h < 0.0:
        return (0.18, SEPIA if z < 10.0 else PENCIL)
    if painted(x, z):
        return (0.34 if k % 5 == 0 else 0.2, SEPIA)
    if z > 64.0:
        return (0.18, PENCIL)
    return (0.36 if k % 5 == 0 else 0.22, INK)


def contour_mid(h: float, x: float, z: float) -> Tuple[float, str]:
    if is_blot(x, z, h):
        return (0.16, SCRATCH)
    return contour(h, x, z)


# ================================================================= the sheet
class Lines:
    """Straight lines ruled on something flat: gathered, joined where they
    run on, and laid down as one."""

    def __init__(self):
        self.runs: Dict[Tuple, List[Tuple[float, float]]] = defaultdict(list)

    def add(self, axis: str, at: float, a: float, c: float, y: float, w: float, colour: str) -> None:
        self.runs[(axis, round(at, 3), round(y, 3), w, colour)].append((min(a, c), max(a, c)))

    def rule(self, b: ArenaArea, h: float = 0.05) -> None:
        for (axis, at, y, w, colour), spans in self.runs.items():
            spans.sort()
            joined: List[List[float]] = []
            for a, c in spans:
                if joined and a <= joined[-1][1] + 0.01:
                    joined[-1][1] = max(joined[-1][1], c)
                else:
                    joined.append([a, c])
            for a, c in joined:
                if axis == "x":
                    b.box([(a + c) / 2.0, y + h / 2.0, at], [c - a + w, h, w], colour, collide=False)
                else:
                    b.box([at, y + h / 2.0, (a + c) / 2.0], [w, h, c - a + w], colour, collide=False)
        self.runs.clear()


def _sheet(d: Draw) -> None:
    """The sheet of parchment: the sea on it, tinted shallow to deep as far
    south as the wash has got, bare paper from there; the folds and the ink
    in them; the wash lying over it all, which is what you wade in."""
    b = d.b
    cell = 4.0
    nx, nz = 43, 66
    lines = Lines()
    grid: List[List[Optional[str]]] = []
    for j in range(nz):
        row: List[Optional[str]] = []
        for i in range(nx):
            x, z = (i + 0.5) * cell, -132.0 + (j + 0.5) * cell
            if (FOLD[0] < x < FOLD[1] and abs(z) < 120.0) or (FOLD[0] - 4.0 < x < FOLD[1] + 4.0 and abs(z) < 108.0):
                row.append(None)                     # (and the banks of the fold go down past the sheet)
                continue
            out = math.hypot(max(0.0, x - 113.0), max(0.0, abs(z) - 117.0))
            if x < 36.0 and abs(z - RING[1]) < 22.0:
                row.append("#cfe0c8")                # the lagoon's own floor
            elif out <= 0.0:
                row.append(SEAS[0] if z < 0.0 else SHEET[0])
            elif z > 12.0 + 18.0 * (hashed(i * 3.1 + 0.7) - 0.5):
                row.append(SHEET[1] if noise(x * 0.8, z * 0.8) > 0.15 else SHEET[0])
            else:
                out += 2.6 * noise(x * 0.7, z * 0.7)
                row.append(SEAS[0 if out < 8.0 else (1 if out < 20.0 else (2 if out < 34.0 else 3))])
        grid.append(row)
    # the lines between one depth and the next
    for j in range(nz):
        for i in range(nx):
            c = grid[j][i]
            for di, dj in ((1, 0), (0, 1)):
                if i + di >= nx or j + dj >= nz:
                    continue
                o = grid[j + dj][i + di]
                if c is None or o is None or c == o or c not in SEAS or o not in SEAS:
                    continue
                x0, z0 = i * cell, -132.0 + j * cell
                for sx in (1.0, -1.0):
                    if di:
                        lines.add("z", sx * (x0 + cell), z0, z0 + cell, SEABED, 0.3, "#2c7a86")
                    else:
                        lines.add("x", z0 + cell, sx * x0, sx * (x0 + cell), SEABED, 0.3, "#2c7a86")
    lines.rule(b)
    for j in range(nz):
        for i in range(nx):
            key = grid[j][i]
            if key is None:
                continue
            i1 = i
            while i1 < nx and grid[j][i1] == key:
                i1 += 1
            j1 = j + 1
            while j1 < nz and all(grid[j1][k] == key for k in range(i, i1)):
                j1 += 1
            for jj in range(j, j1):
                for ii in range(i, i1):
                    grid[jj][ii] = None
            # (stopping a hair short of a fold: the bank's own face is there)
            x0, x1 = i * cell + (0.3 if i * cell == FOLD[1] else 0.0), i1 * cell - (0.3 if i1 * cell == FOLD[0] else 0.0)
            z0, z1 = -132.0 + j * cell, -132.0 + j1 * cell
            if i == 0:                                # across the middle in one piece
                b.box([0.0, SEABED - 1.5, (z0 + z1) / 2.0], [2 * x1, 3.0, z1 - z0], key, studs=True)
            else:
                d.box(x0, x1, SEABED - 3.0, SEABED, z0, z1, key, studs=True)
    hx, hz = HALF
    # (none of it under the land, where there are rooms)
    dry = [(FOLD[0] - 0.3, FOLD[1] + 0.3, NORTH - 0.6, SOUTH + 0.6), (34.0, 104.0, -107.4, 107.4)]
    dry += [mirror(r) for r in dry] + [(-34.0, 34.0, -107.4, 61.4)]
    for x0, x1, z0, z1 in carve((-hx, hx, -hz, hz), dry):
        b.box([(x0 + x1) / 2.0, (SEABED + SEA_TOP) / 2.0, (z0 + z1) / 2.0], [x1 - x0, SEA_TOP - SEABED - 0.1, z1 - z0],
              WASH if (z0 + z1) / 2.0 < 60.0 else "#c9dfc8", material="glass", alpha=0.36, collide=False)
    for sx in (1.0, -1.0):
        x = sx * (FOLD[0] + FOLD[1]) / 2.0
        b.box([x, FOLD_BED - 1.5, 0.0], [20.0, 3.0, 234.0], FOLD_FLOOR, studs=True)
        for sz in (1.0, -1.0):                        # up a step at either end, out into the sea
            b.box([x, (FOLD_BED - 3.0 - 4.5) / 2.0, sz * 118.5], [19.8, 4.5, 3.0], "#8fb0b8", studs=True)
        b.box([x, (FOLD_BED + SEA_TOP) / 2.0, 0.0], [20.0, SEA_TOP - FOLD_BED, SOUTH - NORTH], FOLD_INK,
              material="glass", alpha=0.8, collide=False)


def _border(d: Draw) -> None:
    """The border every map has: a ladder of black and white bars, taller
    than anybody can jump, a square at each corner; the bare margin outside
    it, its edge torn."""
    b = d.b
    hx, hz = HALF
    top, low = 7.0, -5.0
    for n, half, along in ((34, hx, "x"), (26, hz, "z")):
        step = 2.0 * half / n
        for k in range(n):
            c = -half + (k + 0.5) * step
            dark = (k + (1 if k >= n / 2 else 0)) % 2      # (the halves are mirror images)
            for s in (1.0, -1.0):
                if along == "x":
                    r = (c - step / 2.0, c + step / 2.0, s * hz, s * (hz + 4.0))
                else:
                    r = (s * hx, s * (hx + 4.0), c - step / 2.0, c + step / 2.0)
                xa, xb = sorted(r[:2])
                za, zb = sorted(r[2:])
                b.box([(xa + xb) / 2.0, (low + top) / 2.0, (za + zb) / 2.0], [xb - xa, top - low, zb - za],
                      INK if dark else PAPER[0])
    for sx in (1.0, -1.0):
        # a rule along the top, inside and out
        for z0 in (hz, hz + 3.6):
            for s in (1.0, -1.0):
                za, zb = sorted((s * z0, s * (z0 + 0.4)))
                if sx > 0:
                    b.box([0.0, top + 0.15, (za + zb) / 2.0], [2 * hx, 0.3, 0.4], INK)
        for x0 in (hx, hx + 3.6):
            b.box([sx * (x0 + 0.2), top + 0.15, 0.0], [0.4, 0.3, 2 * hz], INK)
        for sz in (1.0, -1.0):
            b.box([sx * (hx + 2.0), (low + top + 1.4) / 2.0, sz * (hz + 2.0)], [4.0, top + 1.4 - low, 4.0], CORAL[0])
            b.box([sx * (hx + 2.0), top + 1.7, sz * (hz + 2.0)], [2.4, 0.6, 2.4], GOLD, material="metal")
    # the margin: clean paper, torn along the outside
    m = b.margin
    for x0, x1, z0, z1 in ((-hx - m, -hx - 4.0, -hz - m, hz + m), (hx + 4.0, hx + m, -hz - m, hz + m),
                           (-hx - 4.0, hx + 4.0, -hz - m, -hz - 4.0), (-hx - 4.0, hx + 4.0, hz + 4.0, hz + m)):
        b.box([(x0 + x1) / 2.0, -3.4, (z0 + z1) / 2.0], [x1 - x0, 5.2, z1 - z0], "#f0e4c6", studs=True)
    rng = d.isle.rng
    for side in range(4):
        half = hx if side < 2 else hz
        n = 30 if side < 2 else 22
        for k in range(n):
            c = -half - m + (k + 0.5) * 2.0 * (half + m) / n
            w, out = 2.0 * (half + m) / n * rng.uniform(0.6, 1.0), rng.uniform(1.0, 5.0)
            y = -1.1 - rng.uniform(0.0, 1.6)
            if side < 2:
                z = (hz + m + out / 2.0) * (1.0 if side else -1.0)
                b.box([c, y - 1.0, z], [w, 2.0, out], ("#e6d6b0", "#dccba0")[k % 2], collide=False)
            else:
                x = (hx + m + out / 2.0) * (1.0 if side == 3 else -1.0)
                b.box([x, y - 1.0, c], [out, 2.0, w], ("#e6d6b0", "#dccba0")[k % 2], collide=False)


def _land(d: Draw) -> None:
    """All of the country, and the floors of what is under it."""
    relief(d, (56.0, 119.0, NORTH, SOUTH), CELL, wing, tint, contour, wing_base)
    relief(d, (0.0, 36.0, NORTH, -32.0), 2.0, middle, tint_mid, contour_mid, middle_base)
    relief(d, (0.0, 36.0, 32.0, SOUTH), 2.0, middle, tint_mid, contour_mid, middle_base)
    # the press room's floor and the passages', in the hill
    x0, x1, z0, z1 = HALL
    d.box(x0, x1, SEABED, SHORE, z0, z1, "#d8c49a", studs=True)
    d.box(80.0, 89.0, SEABED, SHORE, -96.0, z0, "#d2bd90", studs=True)
    d.box(80.0, 89.0, SEABED, SHORE, z1, -66.0, "#d2bd90", studs=True)
    # the Black Gallery's floor, the tunnels' and the shaft's
    dark = "#3a3644"
    d.box(-14.0, 14.0, SEABED, BLANK, -90.0, -62.0, dark, studs=True)
    d.box(-4.0, 4.0, SEABED, BLANK, -102.0, -90.0, "#443f50", studs=True)
    d.box(-4.0, 4.0, SEABED, BLANK, -62.0, -32.0, "#443f50", studs=True)
    d.box(14.0, 18.0, SEABED, BLANK, -62.0, -56.0, "#443f50", studs=True)
    d.box(-4.0, 4.0, SEABED, BLANK, 32.0, 40.0, PAPER[1], studs=True)


# =================================================================== walls
def wall(d: Draw, axis: str, at0: float, at1: float, lo: float, hi: float, y0: float, y1: float, colour,
         holes: Sequence[Tuple[float, float, float, float]] = (), ink: float = 0.2, line=INK, edges: str = "tsf",
         **kw) -> None:
    """A straight wall from ``lo`` to ``hi`` along ``axis``, between at0 and
    at1 across it, with openings ``(start, end, bottom, top)`` left in it."""
    def piece(a: float, c: float, ya: float, yb: float) -> None:
        if c - a < 1e-6 or yb - ya < 1e-6:
            return
        if axis == "x":
            d.box(a, c, ya, yb, at0, at1, colour, ink=ink, line=line, edges=edges, **kw)
        else:
            d.box(at0, at1, ya, yb, a, c, colour, ink=ink, line=line, edges=edges, **kw)

    cursor = lo
    for a, c, bottom, top in sorted(holes):
        piece(cursor, a, y0, y1)
        piece(a, c, y0, bottom)
        piece(a, c, top, y1)
        cursor = c
    piece(cursor, hi, y0, y1)


def lights(d: Draw, x: float, z: float, y: float, length: float, axis: str = "x", colour: str = "#fff4d0",
           width: float = 1.2) -> None:
    """A strip let into a ceiling whose underside is ``y``."""
    a, c = (length / 2.0, width / 2.0) if axis == "x" else (width / 2.0, length / 2.0)
    if abs(x) < 1e-6:
        d.b.box([0.0, y - 0.12, z], [2 * a, 0.44, 2 * c], colour, material="neon", collide=False)
    else:
        d.box(x - a, x + a, y - 0.34, y + 0.1, z - c, z + c, colour, material="neon", collide=False)


# ======================================================== under the plateau
def _blank_spaces(d: Draw) -> None:
    """The Blank Spaces, where nothing has been drawn yet: a hall along the
    north, a hall along the south with the two stairs up to the plateau in
    it, three rooms between them; doors out to the blots in both folds, to
    the tunnel under the ridge and to the cut."""
    white, floor = "#fffdf6", "#fdfaf1"
    page: Dict = {"material": "neon", "edges": "csf"}      # (no light and shade on a blank page)
    d.box(-34.0, 34.0, SEABED, BLANK, -30.0, 30.0, floor, studs=True)
    # the banks of the folds are its outer walls
    doors = [(-28.0, -20.0, BLANK, BLANK + 10.0), (20.0, 28.0, BLANK, BLANK + 10.0)]
    wall(d, "z", 34.0, 36.0, -32.0, 32.0, FLOOR, ROOF, FACE, holes=doors, ink=0.3)
    for s in (1.0, -1.0):
        z0, z1 = sorted((s * 30.0, s * 32.0))
        wall(d, "x", z0, z1, -34.0, 34.0, SEABED, ROOF, white, holes=[(-4.0, 4.0, BLANK, BLANK + 10.0)], **page)
    # the rooms' walls
    wall(d, "x", -12.0, -10.0, -34.0, 34.0, BLANK, ROOF, white,
         holes=[(-29.0, -22.0, BLANK, BLANK + 9.0), (-4.0, 4.0, BLANK, BLANK + 10.0), (22.0, 29.0, BLANK, BLANK + 9.0)],
         **page)
    wall(d, "x", 10.0, 12.0, -34.0, 34.0, BLANK, ROOF, white, holes=[(-4.0, 4.0, BLANK, BLANK + 10.0)], **page)
    wall(d, "z", 14.0, 16.0, -10.0, 10.0, BLANK, ROOF, white, holes=[(-3.5, 3.5, BLANK, BLANK + 9.0)], **page)
    # (the banks' inner faces, the ceiling, and a line in every corner)
    for z0, z1 in ((-30.0, -28.0), (-20.0, -12.0), (-10.0, 10.0), (12.0, 20.0), (28.0, 30.0)):
        d.box(33.9, 34.0, BLANK, ROOF, z0, z1, white, ink=0.16, edges="cf", material="neon")
    for z0, z1 in ((-28.0, -20.0), (20.0, 28.0)):
        d.box(33.9, 34.0, BLANK + 10.0, ROOF, z0, z1, white, ink=0.16, edges="cf", material="neon")
    for x, z in ((33.9, -30.0), (33.9, -12.0), (33.9, -10.0), (33.9, 10.0), (33.9, 30.0), (16.0, -10.0), (16.0, 10.0),
                 (14.0, -10.0), (14.0, 10.0)):
        sx, sz = (1.0 if x == 16.0 else -1.0), (1.0 if z in (-30.0, -10.0, 12.0) else -1.0)
        d.box(x, x + sx * 0.12, BLANK, ROOF, z, z + sz * 0.12, INK, collide=False)
    for x0, x1, z0, z1 in ((-33.9, 33.9, -30.0, -12.0), (-14.0, 14.0, -10.0, 10.0), (16.0, 33.9, -10.0, 10.0),
                           (-33.9, 33.9, 18.0, 30.0), (24.0, 33.9, 12.0, 18.0), (-4.0, 4.0, 12.0, 18.0)):
        d.box(x0, x1, ROOF - 0.08, ROOF, z0, z1, white, material="neon", collide=False)
    # the stairs up, from either end of the south hall to the middle of the
    # court; the plateau, with the two wells they come up in
    d.stairs("x", 32.0, 4.0, 12.0, 18.0, BLANK, TOP, PAPER[0], rise=1.0, ink=0.18, fill=BLANK, studs=True)
    d.box(4.0, 32.0, BLANK, BLANK + 0.02, 18.0, 18.12, INK, collide=False)
    wells = [(4.0, 24.0, 12.0, 18.0), (-24.0, -4.0, 12.0, 18.0)]
    for x0, x1, z0, z1 in carve((-36.0, 36.0, -32.0, 32.0), wells):
        d.b.box([(x0 + x1) / 2.0, (ROOF + TOP) / 2.0, (z0 + z1) / 2.0], [x1 - x0, TOP - ROOF, z1 - z0], PAPER[0],
                studs=True)
        d.pen.box(x0, x1, ROOF, TOP, z0, z1, 0.36, INK, "ts")
    # a balustrade round each well, open at the head of the stairs
    for z in (11.5, 18.5):
        d.box(4.0, 24.4, TOP + 2.2, TOP + 2.6, z - 0.2, z + 0.2, PAPER[0], ink=0.1)
        for k in range(6):
            d.box(4.6 + k * 3.9, 5.0 + k * 3.9, TOP, TOP + 2.2, z - 0.2, z + 0.2, PAPER[0], ink=0.1, edges="s")
    d.box(24.0, 24.4, TOP + 2.2, TOP + 2.6, 11.7, 18.3, PAPER[0], ink=0.1)
    for z in (13.0, 15.0, 17.0):
        d.box(24.0, 24.4, TOP, TOP + 2.2, z - 0.2, z + 0.2, PAPER[0], ink=0.1, edges="s")
    for x in (0.0, 20.0):
        lights(d, x, -21.0, ROOF, 14.0)
        lights(d, x, 25.0, ROOF, 14.0)
    lights(d, 0.0, 0.0, ROOF, 14.0)
    lights(d, 25.0, 0.0, ROOF, 12.0, "z")
    # furniture that has only been drawn: a table and stools, a bed, a stove
    # with its pipe, shelves -- white boxes with lines round them
    def drawn(x0, x1, y0, y1, z0, z1, over=0.35):
        d.box(x0, x1, y0, y1, z0, z1, "#fefcf5", ink=0.14, edges="tsf", over=over)

    y = BLANK
    drawn(23.0, 28.0, y + 2.2, y + 2.6, 1.5, 4.5)
    for x in (23.4, 27.2):
        for z in (1.9, 3.7):
            drawn(x, x + 0.4, y, y + 2.2, z, z + 0.4, 0.0)
    for x, z in ((21.0, 2.4), (28.8, 2.4), (25.0, 6.0)):
        drawn(x, x + 1.4, y, y + 1.3, z, z + 1.4)
    drawn(28.0, 33.0, y, y + 1.4, -9.0, -5.6)
    drawn(31.4, 33.0, y + 1.4, y + 2.0, -8.8, -5.8)
    drawn(17.0, 19.4, y, y + 3.2, -9.2, -6.8)
    drawn(17.8, 18.6, y + 3.2, ROOF, -8.4, -7.6, 0.0)
    drawn(30.6, 33.6, y, y + 7.0, 7.4, 9.6)
    for k in range(3):
        d.box(30.5, 33.7, y + 1.8 + k * 1.8, y + 1.95 + k * 1.8, 7.3, 7.4, INK, collide=False)
    # crates and a barrel by the doors, cover to anybody coming in from a fold
    drawn(26.0, 29.0, y, y + 3.0, -18.0, -15.0)
    drawn(29.4, 31.6, y, y + 2.2, -17.4, -15.2)
    drawn(26.6, 28.6, y + 3.0, y + 5.0, -17.6, -15.6)
    drawn(18.0, 21.0, y, y + 3.0, 26.4, 29.4)
    drawn(10.0, 12.4, y, y + 4.6, -29.4, -27.0)
    drawn(6.6, 9.4, y, y + 2.6, -15.0, -12.2)


def scroll(d: Draw, x: float, y: float, z0: float, z1: float, r: float, colours: Sequence[str], turn: float = 1.0) -> None:
    """A volute: a rolled end of strapwork seen end on, ring inside ring, on a
    square core that is what you bump into."""
    n = len(colours)
    for sx in (1.0, -1.0):
        for k in range(n):
            q = r * (1.0 - k / float(n))
            out = 0.22 * k
            d.b.cyl([sx * (x + turn * (r - q) * 0.22), y - (r - q) * 0.12, (z0 + z1) / 2.0],
                    [2 * q, z1 - z0 + 2 * out, 2 * q], colours[k], collide=False, r=[math.pi / 2.0, 0.0, 0.0])
        d.b.box([sx * x, y, (z0 + z1) / 2.0], [r * 1.42, r * 1.42, z1 - z0 - 0.1], colours[0])


def _title(d: Draw) -> None:
    """The cartouche: the map's title in a baroque frame as big as a church
    front.  Steps along its foot; the title across the middle; strapwork
    rolled up at either side; behind it two stairs climbing its back to the
    crest, where the idol's altar stands in front of a scallop shell."""
    b = d.b
    y = TOP
    cream, gold = "#fbf3dc", GOLD
    # its steps
    d.box(-33.0, 33.0, y, y + 1.4, -8.0, 7.0, PAPER[1], ink=0.3, studs=True)
    d.box(-29.0, 29.0, y + 1.4, y + 2.8, -8.0, 4.0, PAPER[2], ink=0.3, studs=True)
    # the wall the title is on, its cornice, the balcony in front of the shell
    d.box(-26.0, 26.0, y, CREST - 1.4, -14.0, -8.0, cream, ink=0.34)
    d.box(-27.5, 27.5, CREST - 1.4, CREST, -14.0, -6.6, CORAL[0], ink=0.3, studs=True)
    d.box(-12.0, 12.0, CREST - 1.4, CREST, -6.6, -2.0, CORAL[1], ink=0.3, studs=True)
    d.box(-28.0, 28.0, CREST - 2.2, CREST - 1.4, -8.0, -7.2, gold, material="metal", collide=False)
    for x in (3.0, 10.4):
        d.box(x - 0.6, x + 0.6, CREST - 2.2, CREST - 1.4, -7.2, -3.0, TEAL[0], ink=0.14)
        d.box(x - 0.6, x + 0.6, CREST - 3.0, CREST - 2.2, -7.2, -5.2, TEAL[1], ink=0.14)
    # the panel and its frame
    fy0, fy1 = y + 3.6, CREST - 2.6
    d.box(-22.0, 22.0, fy0, fy1, -8.0, -7.7, "#fffdf4")
    for x0, x1, y0, y1 in ((-23.0, 23.0, fy0 - 0.9, fy0), (-23.0, 23.0, fy1, fy1 + 0.4)):
        d.box(x0, x1, y0, y1, -8.0, -7.3, gold, material="metal")
    d.box(22.0, 23.0, fy0, fy1, -8.0, -7.3, gold, material="metal")
    mid = (fy0 + fy1) / 2.0
    inscribe(d, "THE", 0.0, fy1 - 1.0, -7.7, 1.3, gap=2.4)
    inscribe(d, "UNFINISHED", 0.0, mid + 0.35, -7.7, 3.7, gap=1.5, thick=0.62)
    inscribe(d, "MA", -1.6, fy0 + 1.35, -7.7, 1.9, gap=2.4)
    # ... and its last letter has only been sketched
    inscribe(d, "P", 2.0, fy0 + 1.35, -7.7, 1.9, colour="#a8a6aa", thick=0.14)
    for dx, dy in ((0.0, 1.05), (0.0, -1.05)):
        b.box([2.0, fy0 + 1.35 + dy, -7.62], [3.4, 0.06, 0.1], "#b8b6ba", collide=False)
    for x in (9.0, 13.0, 17.0):
        d.box(x - 1.3, x + 1.3, fy0 + 1.25, fy0 + 1.4, -7.7, -7.55, INK, collide=False)
        d.box(x - 0.4, x + 0.4, fy0 + 1.0, fy0 + 1.65, -7.7, -7.5, RED if x == 13.0 else gold, collide=False)
    # the strapwork rolled up at its sides, and hung with fruit
    scroll(d, 28.6, y + 7.4, -13.0, -8.4, 4.6, (CORAL[0], cream, CORAL[1], gold))
    scroll(d, 28.0, y + 13.6, -12.4, -9.0, 2.6, (TEAL[0], cream, gold), turn=-1.0)
    d.box(26.0, 30.6, y, y + 4.4, -13.0, -8.4, TEAL[0], ink=0.26)
    for k in range(7):
        t = k / 6.0
        px, py = 25.6 - 1.2 * math.sin(t * math.pi), y + 11.6 - t * 6.6
        d.blob(px, py, -7.9, 1.3 - 0.35 * abs(t - 0.5), (CORAL[0], gold, LEAF[0], VIOLET, TEAL[0])[k % 5], collide=False)
    # its back: two stairs up to the crest
    d.stairs("x", 34.0, 6.0, -20.0, -14.0, y, CREST, cream, rise=1.0, ink=0.2, fill=y, studs=True)
    d.box(-6.0, 6.0, y, CREST, -20.0, -14.0, cream, ink=0.3, studs=True)
    # the scallop: a fan of ribs behind the altar on a low wall
    d.box(-7.0, 7.0, y, CREST + 2.0, -22.0, -20.0, cream, ink=0.3)
    for k in range(11):
        a = -1.32 + k * 0.264
        n = 11.6 + 1.0 * math.cos(a * 2.0)
        colour = (CORAL[0], "#f7b8a4")[k % 2]
        for dz, w, q in ((0.0, 2.5, n), (0.42, 0.5, n * 0.94)):
            b.box([math.sin(a) * q / 2.0, CREST + 1.2 + math.cos(a) * q / 2.0, -20.8 + dz], [w, q, 0.7],
                  colour if dz == 0.0 else INK, collide=False, r=[0.0, 0.0, -a])
        b.sphere([math.sin(a) * n, CREST + 1.2 + math.cos(a) * n, -20.8], [3.3, 3.3, 1.0], colour, collide=False)
    b.sphere([0.0, CREST + 2.0, -20.2], [4.4, 3.2, 1.8], gold, material="metal", collide=False)
    d.isle.idol(0.0, CREST, -10.0, colour=cream)
    # an obelisk at either end of the cornice
    d.box(24.6, 27.0, CREST, CREST + 1.2, -11.6, -9.2, gold, material="metal")
    d.box(25.1, 26.5, CREST + 1.2, CREST + 5.2, -11.1, -9.7, cream, ink=0.16)
    d.blob(25.8, CREST + 6.0, -10.4, 1.7, CORAL[0])
    # the court in front of it: a compass drawn on the paving, lines ruled
    # out from it to the edges of the page
    for k in range(16):
        a = k * math.pi / 8.0
        n = 26.0 if k % 4 == 0 else (18.0 if k % 2 == 0 else 13.0)
        x1, z1 = math.sin(a) * n, 25.0 + math.cos(a) * n
        if abs(x1) < 35.0 and 19.6 < z1 < 31.6:
            m = math.hypot(x1, z1 - 25.0)
            b.box([x1 / 2.0, y + 0.03, (25.0 + z1) / 2.0], [0.16, 0.06, m], SEPIA, collide=False,
                  r=[0.0, a, 0.0])


# =============================================================== Mount Blot
def _gallery(d: Draw) -> None:
    """The Black Gallery, inside the blot: a hall with a dome, black as the
    ink it is; the pool in the middle that the crater empties into, rimmed in
    gold; veins of gilding in the walls, chalk drawings (rigs), lamps."""
    b = d.b
    y = BLANK
    gild = "#ffce56"
    # the pool under the shaft
    for x0, x1, z0, z1 in ((-5.4, 5.4, -81.4, -80.2), (-5.4, 5.4, -71.8, -70.6)):
        d.box(x0, x1, y, y + 0.9, z0, z1, GOLD, material="metal")
    d.box(4.2, 5.4, y, y + 0.9, -80.2, -71.8, GOLD, material="metal")
    b.box([0.0, y + 0.35, -76.0], [8.4, 0.7, 8.4], "#15131c", material="glass", alpha=0.9, collide=False)
    # pillars, banded
    for x, z in ((10.5, -86.6), (10.5, -65.4)):
        d.box(x - 1.3, x + 1.3, y, CAVE, z - 1.3, z + 1.3, BLOT[2], ink=0.12, line=SCRATCH, edges="s")
        for yy in (1.6, 6.0, 9.4):
            d.box(x - 1.45, x + 1.45, y + yy, y + yy + 0.4, z - 1.45, z + 1.45, GOLD, material="metal", collide=False)
    # veins of gilding, running down the walls and along them
    def vein(points, w=0.34):
        for (ax, ay, az), (bx, by, bz) in zip(points, points[1:]):
            x0, x1 = sorted((ax, bx))
            y0, y1 = sorted((ay, by))
            z0, z1 = sorted((az, bz))
            d.box(x0 - (0.0 if x1 > x0 else 0.16), x1 + (0.0 if x1 > x0 else 0.16), y0 - (0.0 if y1 > y0 else w / 2),
                  y1 + (0.0 if y1 > y0 else w / 2), z0 - (0.0 if z1 > z0 else 0.16), z1 + (0.0 if z1 > z0 else 0.16), gild,
                  material="neon", collide=False)

    vein([(13.95, 10.6, -88.0), (13.95, 8.2, -88.0), (13.95, 8.2, -83.0), (13.95, 5.6, -83.0), (13.95, 5.6, -78.0),
          (13.95, 9.0, -78.0), (13.95, 9.0, -72.0), (13.95, 6.4, -72.0), (13.95, 6.4, -67.0), (13.95, 10.4, -67.0)])
    vein([(5.0, 11.0, -89.95), (5.0, 8.0, -89.95), (9.0, 8.0, -89.95), (9.0, 4.6, -89.95), (13.0, 4.6, -89.95)])
    vein([(5.0, 10.6, -62.05), (5.0, 7.0, -62.05), (12.6, 7.0, -62.05)])
    # light: strips where the walls meet the ceiling, a crown under the dome
    for z in (-86.0, -66.0):
        lights(d, 0.0, z, CAVE, 12.0, "x", "#ffe2a0", 0.8)
    lights(d, 11.0, -76.0, CAVE, 14.0, "z", "#ffe2a0", 0.8)
    for x0, x1, z0, z1 in ((-8.0, 8.0, -84.0, -83.6), (-8.0, 8.0, -68.4, -68.0)):
        d.box(x0, x1, 15.4, 15.9, z0, z1, gild, material="neon", collide=False)
    d.box(7.6, 8.0, 15.4, 15.9, -83.6, -68.4, gild, material="neon", collide=False)
    # the tunnel under the ridge and the way in from the strand
    for z in (-57.0, -47.0, -37.0, -96.0):
        lights(d, 0.0, z, CAVE, 5.0, "x", "#ffe2a0", 0.8)
    # the stairs up out of it to the saddle, and a parapet round their well
    d.stairs("x", 14.0, 28.0, -62.0, -56.0, BLANK, HIGH, "#443f50", rise=1.0, ink=0.14, line=SCRATCH, fill=SEABED,
             studs=True)
    # the ways up from the saddle to the ridge, and from the ridge: straight
    # up to the rim, or round the side to the ring below it
    d.stairs("x", 20.0, 10.0, -51.0, -45.0, HIGH, RIDGE, BLOT[2], rise=1.0, ink=0.14, line=SCRATCH, fill=HIGH, studs=True)
    d.stairs("z", -48.1, -67.9, -4.0, 4.0, RIDGE, lv(16), BLOT[2], rise=1.0, ink=0.14, line=SCRATCH, fill=RIDGE,
             studs=True)
    d.stairs("z", -64.0, -76.0, 18.0, 24.0, RIDGE, lv(13), BLOT[2], rise=1.0, ink=0.14, line=SCRATCH, fill=RIDGE,
             studs=True)
    # the crater: ink to the brim
    b.box([0.0, 21.0, -76.0], [17.0, 2.0, 14.6], "#14121b", material="glass", alpha=0.92, collide=False)
    # the lintel over each mouth
    d.box(-5.0, 5.0, CAVE - 0.4, CAVE + 1.0, -103.0, -101.6, GOLD, material="metal", collide=False)


def _soak(d: Draw) -> None:
    """The tunnel from the Blank Spaces to the gallery: clean paper at the one
    end, and the further in, the more of it the blot has got to."""
    step, rows = 2.0, 7
    tall = (CAVE - BLANK) / rows
    for side in range(2):                            # the two walls; the ceiling
        for r in range(rows if side == 0 else 4):
            start = None
            for k in range(16):
                z = -32.0 - k * step
                far = k / 15.0 + 0.34 * (hashed(k * 3.1 + r * 7.7 + side * 31.0) - 0.5) + (0.10 if side else 0.0)
                clean = k < 15 and far < 0.56
                if clean and start is None:
                    start = z
                elif not clean and start is not None:
                    if side == 0:
                        d.box(3.9, 4.0, BLANK + r * tall, BLANK + (r + 1) * tall, z, start, "#fffdf6", material="neon",
                              collide=False)
                    else:
                        d.b.box([-3.0 + r * 2.0, CAVE - 0.05, (z + start) / 2.0], [2.0, 0.1, start - z], "#fffdf6",
                                material="neon", collide=False)
                    start = None
    # spots of it that have got further than the rest
    for x, y, z, s in ((3.84, 3.0, -36.4, 1.5), (3.84, 8.2, -38.8, 1.1), (3.84, 5.6, -35.0, 0.7), (3.84, 1.7, -40.0, 0.9)):
        d.box(x - 0.03, x, y - s / 2, y + s / 2, z - s * 0.36, z + s * 0.36, BLOT[0], collide=False)
        d.box(x - 0.04, x, y - s * 0.3, y + s * 0.3, z - s * 0.6, z + s * 0.6, BLOT[0], collide=False)


# ================================================================ the folds
def _folds(d: Draw) -> None:
    """The ways over the ink: shelves at the doors and across from them, the
    blots between, steps down into it and up out of it beside them."""
    for s in (1.0, -1.0):
        z0, z1 = sorted((s * 19.0, s * 29.0))
        for x0, x1, colour in ((36.0, 40.0, PAPER[1]), (52.0, 56.0, PAPER[2])):
            d.box(x0, x1, FOLD_BED, BLANK, z0, z1, colour, ink=0.24, studs=True)
            d.stairs("z", s * 29.0, s * 38.0, x0, x1, BLANK, FOLD_BED + 0.4, colour, rise=1.2, ink=0.16, fill=FOLD_BED,
                     studs=True)
        for x, dz, k in ((43.0, -0.6, 0), (48.8, 0.7, 1)):
            z = s * 24.0 + dz
            d.box(x - 2.6, x + 2.6, FOLD_BED, BLANK, z - 1.9, z + 1.9, BLOT[k], ink=0.14, line=SCRATCH, studs=True)
            for e in (1.0, -1.0):
                za, zb = sorted((z + e * 1.9, z + e * 2.9))
                d.box(x - 1.7, x + 1.7, FOLD_BED, BLANK, za, zb, BLOT[k], ink=0.14, line=SCRATCH, studs=True)
                d.cyl(x + e * 2.4, z - e * 4.4, FOLD_BED, SEA_TOP + 0.5, 1.3, BLOT[1])


def _tape(d: Draw) -> None:
    """The tear across the fold, mended with a strip of sticky tape."""
    x0, x1, z0, z1 = TAPE
    d.box(x0, x1, TOP, TAPE_Y, z0, z1, "#f2e2a4", material="glass", alpha=0.62)
    for z in (z0, z1):
        d.box(x0, x1, TAPE_Y - 0.06, TAPE_Y + 0.05, z - 0.08, z + 0.08, "#c9a85a", collide=False)
    for x in (x0, x1):
        for k in range(10):
            z = z0 + 0.5 + k
            for sx in (1.0, -1.0):
                d.b.box([sx * x, (TOP + TAPE_Y) / 2.0, z], [0.7, TAPE_Y - TOP - 0.04, 0.7], "#ecd994",
                        collide=False, r=[0.0, math.pi / 4.0, 0.0])
    # a bubble or two under it, and where it has creased
    for x, z in ((41.0, -2.2), (46.0, 1.8), (51.0, -0.6)):
        d.box(x - 0.06, x + 0.06, TAPE_Y, TAPE_Y + 0.05, z - 1.6, z + 1.6, "#fdf6d8", collide=False)


def _tower(d: Draw) -> None:
    """The tape's dispenser: a stair of eight big steps from the landing up
    to its top, the roll standing there, an arch through it along the bank."""
    x0, x1, z0, z1 = TOWER
    a, c = ("#ee7a5e", "#4fb0a8"), ("#e46a50", "#43a098")
    d.box(x0, 60.0, SHORE, ROOF, z0, z1, a, ink=0.3)
    d.box(70.0, 72.0, SHORE, ROOF, z0, z1, a, ink=0.3)
    d.box(x0, 72.0, ROOF, TOP, z0, z1, c, ink=0.34, edges="tsf", studs=True)
    n = 8
    for k in range(n):
        d.box(72.0 + k * 2.8, 74.8 + k * 2.8, SHORE, round(TOP - RISE * (k + 1), 2), z0, z1, (a, c)[k % 2], ink=0.3,
              studs=True)
    lights(d, 65.0, 0.0, ROOF, 12.0, "z")
    # the cutter along the edge over the fold
    d.box(56.0, 56.7, TOP, TOP + 0.3, z0, -5.2, "#c9ced2", material="metal", collide=False)
    d.box(56.0, 56.7, TOP, TOP + 0.3, 5.2, z1, "#c9ced2", material="metal", collide=False)
    for k in range(18):
        z = z0 + 0.5 + k
        d.box(55.66, 56.0, TOP - 0.9, TOP - 0.2, z - 0.3, z + 0.3, "#c9ced2", material="metal", collide=False)
    # the roll
    b = d.b
    r, y = 6.0, TOP + 6.0
    for sx in (1.0, -1.0):
        for q, w, colour in ((r, 5.0, "#ecd994"), (r * 0.86, 5.16, "#e2cb82"), (r * 0.62, 5.3, "#f7f0dc"),
                             (r * 0.5, 5.44, ("#ee7a5e", "#4fb0a8")[sx < 0])):
            b.cyl([sx * 65.0, y, 0.0], [2 * q, w, 2 * q], colour, collide=False, r=[math.pi / 2.0, 0.0, 0.0])
        for w, h, e in ((10.4, 5.6, 4.9), (5.6, 10.4, 4.8)):
            b.box([sx * 65.0, y, 0.0], [w, h, e], "#ecd994")
        # the cradle it turns in
        for z in (-3.6, 3.6):
            b.box([sx * 65.0, TOP + 3.2, z], [3.0, 6.4, 0.9], ("#e46a50", "#43a098")[sx < 0])
    # somebody's list, stuck up under the arch; and a number to ring
    for sx in (1.0, -1.0):
        b.box([sx * 60.06, SHORE + 6.0, 2.0], [3.6, 3.6, 0.12], "#fff2a8", r=[0.0, sx * math.pi / 2.0, 0.06], collide=False,
              decal="iw_list")
        b.box([sx * 69.94, SHORE + 6.2, -3.0], [3.2, 3.2, 0.12], "#bfe4f2", r=[0.0, -sx * math.pi / 2.0, -0.05], collide=False,
              decal="iw_phone")
    # who made it
    for face, z in (("z+", z1), ("z-", z0)):
        for sx in (1.0, -1.0):
            inscribe(d, "BARNACLE", sx * 81.0, SHORE + 2.0, z, 1.9, face=face, colour="#fff6e0",
                     )
            inscribe(d, "TAPE", sx * 65.0, ROOF + 1.0, z, 1.3, face=face, colour="#fff6e0", gap=2.2)


def _scale_bar(d: Draw) -> None:
    """The scale bar: a causeway of black and white along the whole of the
    south shore, over both folds."""
    z0, z1 = BAR
    for k in range(9):
        x0, x1 = k * 12.0, (k + 1) * 12.0
        colour = INK if k % 2 else PAPER[0]
        span = (FOLD[0] - 0.5, FOLD[1] + 0.5)          # (it rests on the banks)
        cuts = [x0] + [c for c in span if x0 < c < x1] + [x1]
        for a, c in zip(cuts, cuts[1:]):
            over = span[0] <= a and c <= span[1]
            low = BLANK if over else SEABED
            if a == 0.0:
                d.b.box([0.0, (low + SHORE) / 2.0, (z0 + z1) / 2.0], [2 * c, SHORE - low, z1 - z0], colour, studs=True)
                d.pen.box(-c, c, low, SHORE, z0, z1, 0.24, SCRATCH if k % 2 else INK, "ts")
            else:
                d.box(a, c, low, SHORE, z0, z1, colour, ink=0.24, line=SCRATCH if k % 2 else INK, studs=True)
    for x in (42.0, 50.0):                            # what holds it up in the ink
        d.box(x - 0.8, x + 0.8, FOLD_BED, BLANK, z0 + 0.8, z0 + 2.4, PAPER[2], ink=0.14)
        d.box(x - 0.8, x + 0.8, FOLD_BED, BLANK, z1 - 2.4, z1 - 0.8, PAPER[2], ink=0.14)


# ======================================================= the quill's bridges
def _spans(d: Draw) -> None:
    """The four pairs of bridges the quill inks in and scratches out: each
    span five strokes long, each stroke a solid of its own
    (``quill_<pair>_<e or w>_<stroke, from the wing's bank>``).  All of them
    are down when the map is built, so the bots' graph has them all; the
    twist takes two pairs away as the haul is set up."""
    b = d.b
    white = "#fefbf2"
    step = (FOLD[1] - FOLD[0]) / SPAN_CUTS
    half = SPAN_W / 2.0
    for p, (zc, y) in enumerate(SPANS):
        for sx, name in ((1.0, "e"), (-1.0, "w")):
            for k in range(SPAN_CUTS):
                xa, xb = FOLD[1] - step * (k + 1), FOLD[1] - step * k
                near_bank = k in (0, SPAN_CUTS - 1)

                def put(u0, u1, y0, y1, v0, v1, colour=white, **kw):
                    b.box([sx * (xa + (u0 + u1) / 2.0), (y0 + y1) / 2.0, zc + (v0 + v1) / 2.0],
                          [u1 - u0, y1 - y0, v1 - v0], colour, **kw)

                def ink_line(u0, u1, y0, y1, v0, v1, colour=INK):
                    put(u0, u1, y0, y1, v0, v1, colour, collide=False)

                with b.detached() as parts:
                    if p == 0:                        # planks and rope
                        for j in range(3):
                            u = j * step / 3.0
                            put(u + 0.05, u + step / 3.0 - 0.05, y - 0.5, y, -half, half)
                            for v in (-half, half):
                                ink_line(u + 0.05, u + step / 3.0 - 0.05, y - 0.2, y + 0.05, v - 0.1, v + 0.1)
                            ink_line(u - 0.1, u + 0.1, y - 0.45, y + 0.03, -half, half)
                        for v in (-half + 0.25, half - 0.25):
                            put(0.0, step, y - 1.1, y - 0.5, v - 0.3, v + 0.3, INK)
                            put(0.1, 0.6, y, y + 3.0, v - 0.25, v + 0.25)
                            ink_line(0.05, 0.22, y, y + 3.05, v - 0.3, v - 0.1)
                            put(0.6, step + 0.1, y + 2.5, y + 2.75, v - 0.12, v + 0.12, INK)
                            put(0.6, step + 0.1, y + 1.3, y + 1.5, v - 0.1, v + 0.1, INK)
                    elif p == 1:                      # a stone arch
                        drop = (4.4, 2.0, 1.2, 2.0, 4.4)[k]
                        put(0.0, step, y - drop, y, -half, half)
                        for v0, v1 in ((-half, -half + 0.9), (half - 0.9, half)):
                            put(0.0, step, y, y + 1.6, v0, v1)
                            ink_line(0.0, step, y + 1.44, y + 1.66, v0 - 0.05, v0 + 0.14)
                            ink_line(0.0, step, y + 1.44, y + 1.66, v1 - 0.14, v1 + 0.05)
                        for s in (-1.0, 1.0):
                            v0, v1 = sorted((s * half, s * (half + 0.06)))
                            ink_line(0.0, step, y - drop, y - drop + 0.2, v0, v1)
                            ink_line(0.0, step, y - 0.1, y + 0.1, v0, v1)
                            for j in range(2):        # the joints of the masonry
                                ink_line(0.8 + j * 2.0, 0.95 + j * 2.0, y - drop + 0.2, y - 0.1, v0, v1)
                        ink_line(-0.1, 0.1, y - 0.2, y + 0.03, -half + 0.9, half - 0.9)
                    elif p == 2:                      # a covered bridge
                        put(0.0, step, y - 0.8, y, -half, half)
                        for v0, v1 in ((-half, -half + 0.6), (half - 0.6, half)):
                            put(0.0, step, y, y + 2.0, v0, v1)
                            put(0.0, 0.6, y + 2.0, y + 9.0, v0, v1)
                            if k == SPAN_CUTS - 1 or near_bank:
                                put(step - 0.6, step, y + 2.0, y + 9.0, v0, v1)
                            ink_line(-0.04, step + 0.04, y + 1.85, y + 2.05, v0 - 0.05, v1 + 0.05)
                            ink_line(-0.05, 0.12, y + 2.0, y + 9.0, v0 - 0.05, v1 + 0.05)
                        put(0.0, step, y + 9.0, y + 9.6, -half - 1.0, half + 1.0)
                        put(0.0, step, y + 9.6, y + 10.6, -half + 1.0, half - 1.0)
                        put(0.0, step, y + 10.6, y + 11.4, -half + 2.8, half - 2.8)
                        for v, yy in ((half + 1.0, y + 9.45), (half - 1.0, y + 10.45), (half - 2.8, y + 11.25)):
                            ink_line(0.0, step, yy, yy + 0.2, v - 0.15, v + 0.05)
                            ink_line(0.0, step, yy, yy + 0.2, -v - 0.05, -v + 0.15)
                        ink_line(-0.1, 0.1, y - 0.2, y + 0.03, -half + 0.6, half - 0.6)
                    else:                             # planks over barrels
                        for j in range(3):
                            u = j * step / 3.0
                            put(u + 0.05, u + step / 3.0 - 0.05, y - 0.5, y, -half, half)
                            ink_line(u - 0.1, u + 0.1, y - 0.45, y + 0.03, -half, half)
                            for v in (-half, half):
                                ink_line(u + 0.05, u + step / 3.0 - 0.05, y - 0.2, y + 0.05, v - 0.1, v + 0.1)
                        put(0.4, step - 0.4, y - 1.1, y - 0.5, -half + 0.4, half - 0.4, INK)
                        for v in (-2.3, 2.3):
                            b.cyl([sx * (xa + step / 2.0), (SEA_TOP - 1.0 + y - 1.1) / 2.0, zc + v],
                                  [3.2, y - 0.1 - SEA_TOP, 3.2], white)
                            for yy in (0.0, 1.3):
                                b.cyl([sx * (xa + step / 2.0), yy, zc + v], [3.36, 0.24, 3.36], INK, collide=False)
                        for v in (-half + 0.2, half - 0.2):
                            put(0.1, 0.5, y, y + 1.9, v - 0.2, v + 0.2, INK)
                            put(0.5, step + 0.1, y + 1.6, y + 1.8, v - 0.1, v + 0.1, INK)
                b.dynamic("quill_%d_%s_%d" % (p, name, k), parts, on=True, group="quill_%d" % p)
    b.extra["quill"] = {"spans": [{"z": z, "y": y} for z, y in SPANS], "x0": FOLD[0], "x1": FOLD[1], "w": SPAN_W,
                        "cuts": SPAN_CUTS, "up": list(STANDING), "tape": list(TAPE) + [TOP]}


def _hachures(d: Draw) -> None:
    """Every steep place shaded the old way: strokes let down the face of it
    from its rim, longer the higher it is (a painted sticker each, on the
    face itself); in sepia where the brush has been, in ink where it has not."""
    b = d.b

    def panel(x: float, z: float, nx: float, nz: float, wide: float, y: float, drop: float, k: int) -> None:
        """One panel of strokes on a face that looks along (nx, nz)."""
        h = min(drop - 0.2, 1.6 + drop * 0.62)
        yaw = 0.0 if nz > 0 else (math.pi if nz < 0 else nx * math.pi / 2.0)
        for sx in (1.0, -1.0):
            b.box([sx * (x + nx * 0.06), y - h / 2.0 - 0.02, z + nz * 0.06], [wide, h, 0.05], "#ffffff", alpha=-1.0,
                  collide=False, r=[0.0, sx * yaw if nx else yaw, 0.0],
                  decal="iw_hach%d" % (k % 3 + (3 if z < 4.0 * noise(x, 0.0) else 0)))

    # the banks of the folds
    for x, face in ((FOLD[1], -1.0), (FOLD[0], 1.0)):
        z = -112.0
        while z < 112.0:
            # as far along as the rim stays level, a panel at a time
            y = ground_at(d, x - 0.4 * face, z + 0.5)
            z1 = z + 1.0
            while z1 < 112.0 and z1 - z < 9.0 and ground_at(d, x - 0.4 * face, z1 + 0.5) == y:
                z1 += 1.0
            door = abs(x - FOLD[0]) < 0.1 and any(z < e and z1 > a for a, e in ((-28.0, -20.0), (20.0, 28.0)))
            if y > 2.5 and z1 - z >= 2.0 and not door:
                panel(x, (z + z1) / 2.0, face, 0.0, z1 - z, y, y - SEA_TOP, int(z))
            z = z1
    # the steps of the hills: where the ground goes up two contours or more
    for (x0, x1, z0, z1), cell in (((56.0, 119.0, NORTH, SOUTH), CELL), ((0.0, 36.0, -46.0, -32.0), 2.0),
                                   ((0.0, 36.0, 32.0, 62.0), 2.0)):
        nx, nz = int(round((x1 - x0) / cell)), int(round((z1 - z0) / cell))
        tops = [[ground_at(d, x0 + (i + 0.5) * cell, z0 + (j + 0.5) * cell) for i in range(nx)] for j in range(nz)]
        for across in (True, False):
            for m in range(1, nx if across else nz):
                n, k = (nz if across else nx), 0
                while k < n:
                    a, c = (tops[k][m - 1], tops[k][m]) if across else (tops[m - 1][k], tops[m][k])
                    k1 = k + 1
                    while k1 < n and (k1 - k) * cell < 8.9 and \
                            ((tops[k1][m - 1], tops[k1][m]) if across else (tops[m - 1][k1], tops[m][k1])) == (a, c):
                        k1 += 1
                    drop = abs(a - c)
                    if 2.6 < drop < 9.0 and min(a, c) > SEA_TOP - 0.1 and max(a, c) < 24.0:
                        mid, way = (k + k1) / 2.0 * cell, 1.0 if a > c else -1.0
                        at = (x0 + m * cell, z0 + mid) if across else (x0 + mid, z0 + m * cell)
                        # (only where that is really a face, from edge to edge)
                        u = (k1 - k) * cell / 2.0 - 0.3
                        if all(abs(ground_at(d, at[0] - way * 0.3 if across else at[0] + e, at[1] + e if across else
                                             at[1] - way * 0.3) - max(a, c)) < 0.05 and
                               abs(ground_at(d, at[0] + way * 0.3 if across else at[0] + e, at[1] + e if across else
                                             at[1] + way * 0.3) - min(a, c)) < 0.05 for e in (-u, 0.0, u)):
                            panel(at[0], at[1], way if across else 0.0, 0.0 if across else way, (k1 - k) * cell, max(a, c),
                                  drop, k * 7 + m)
                    k = k1


# ================================================================= the wings
def wire(d: Draw, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, w: float = 0.18,
         colour: str = INK) -> None:
    """A box that is only its twelve edges: something drawn and not filled
    in.  For overhead: there is nothing in it to bump into."""
    h = w / 2.0
    for y in (y0, y1):
        for z in (z0, z1):
            d.box(x0 - h, x1 + h, y - h, y + h, z - h, z + h, colour, collide=False)
        for x in (x0, x1):
            d.box(x - h, x + h, y - h, y + h, z0 + h, z1 - h, colour, collide=False)
    for x in (x0, x1):
        for z in (z0, z1):
            d.box(x - h, x + h, y0 + h, y1 - h, z - h, z + h, colour, collide=False)


def ground_at(d: Draw, x: float, z: float, below: float = 90.0) -> float:
    """What is underfoot at (x, z) -- the sea's bed included -- the highest
    of it no higher than ``below``.  (What has been built is looked up by the
    square it stands on, and only what is new since the last time is added.)"""
    b, size = d.b, 8.0
    seen: Dict = d.__dict__.setdefault("floors", {"n": b.start, "at": defaultdict(list)})
    for part in b.parts[seen["n"]:]:
        if part.get("col") and "r" not in part:
            px, py, pz = part["p"][0] - b.ox, part["p"][1], part["p"][2] - b.oz
            sx, sy, sz = part["s"]
            box = (px - sx / 2.0, px + sx / 2.0, pz - sz / 2.0, pz + sz / 2.0, py + sy / 2.0)
            for i in range(int(box[0] // size), int(box[1] // size) + 1):
                for j in range(int(box[2] // size), int(box[3] // size) + 1):
                    seen["at"][(i, j)].append(box)
    seen["n"] = len(b.parts)
    return max((q[4] for q in seen["at"].get((int(x // size), int(z // size)), ())
                if q[0] <= x <= q[1] and q[2] <= z <= q[3] and q[4] <= below), default=-40.0)


def level(d: Draw, x: float, z: float, w: float, e: float) -> Optional[float]:
    """The height of the ground at (x, z) if it is the same all over a patch
    ``w`` by ``e`` round it, else None: paint may not hang over an edge."""
    y = ground_at(d, x, z)
    for i in range(5):
        for j in range(5):
            if abs(ground_at(d, x + w * (i / 4.0 - 0.5), z + e * (j / 4.0 - 0.5)) - y) > 0.01:
                return None
    return y


def clear_spot(d: Draw, x: float, z: float, below: float = 90.0, room: float = 5.2) -> Tuple[float, float, float]:
    """The nearest level place to (x, z) with room to stand and dig."""
    best = None
    for i in range(-6, 7):
        for j in range(-6, 7):
            far = math.hypot(i, j)
            if best is not None and far >= best[0]:
                continue
            cx, cz = x + i * 0.8, z + j * 0.8
            y = ground_at(d, cx, cz, below)
            if y > -0.5 and all(abs(ground_at(d, cx + room * (p / 10.0 - 0.5), cz + room * (q / 10.0 - 0.5), y + 6.0) - y) < 0.12
                                for p in range(11) for q in range(11)):
                best = (far, cx, y, cz)
    if best is None:
        return x, ground_at(d, x, z, below), z
    return round(best[1], 2), best[2], round(best[3], 2)


def _press(d: Draw) -> None:
    """The press room in the hill: plaster walls and a beamed ceiling, the
    great press by the wall (its wheel and its platen are rigs), the copper
    plates hung in a row, a counter, ink by the barrel."""
    x0, x1, z0, z1 = HALL
    y, top = SHORE, HALL_TOP
    plaster = "#f6ecd4"
    d.box(x0, x0 + 0.5, y, top, z0, z1, plaster)
    d.box(x1 - 0.5, x1, y, top, z0, z1, plaster)
    for a, c in ((x0 + 0.5, 80.0), (89.0, x1 - 0.5)):
        d.box(a, c, y, top, z0, z0 + 0.5, plaster)
        d.box(a, c, y, top, z1 - 0.5, z1, plaster)
    for z in (z0 + 3.0, z0 + 10.0, z0 + 17.0):
        d.box(x0 + 0.5, x1 - 0.5, top - 0.8, top, z - 0.5, z + 0.5, WOOD[1], ink=0.12, edges="f", collide=False)
    lights(d, 82.0, -83.5, top, 5.0, "z")
    lights(d, 90.0, -83.5, top, 5.0, "z")
    lights(d, 82.0, -76.0, top, 5.0, "z")
    lights(d, 90.0, -76.0, top, 5.0, "z")
    for z in (-94.0, -67.0):
        lights(d, 84.5, z, top, 5.0)
    # the press: its bed, two cheeks, the head between them
    d.box(87.4, 93.6, y, y + 2.4, -83.0, -76.0, WOOD[1], ink=0.16)
    d.box(88.0, 93.0, y + 2.4, y + 2.7, -82.4, -76.6, "#b8bcc0", material="metal")
    for z in (-83.0, -77.2):
        d.box(89.6, 91.4, y + 2.4, y + 8.6, z, z + 1.2, WOOD[0], ink=0.16)
    d.box(89.2, 91.8, y + 7.4, y + 8.8, -81.8, -77.2, WOOD[2], ink=0.16)
    # the counter with the ink slab on it, sheets in piles
    d.box(77.5, 79.7, y, y + 2.6, -88.6, -80.6, WOOD[0], ink=0.14)
    d.box(77.8, 79.4, y + 2.6, y + 2.75, -87.8, -85.4, "#2a2830", collide=False)
    d.box(77.8, 79.4, y + 2.6, y + 3.5, -84.6, -82.6, PAPER[0], ink=0.08)
    d.box(77.5, 79.9, y, y + 1.6, -76.2, -73.0, PAPER[1], ink=0.1)
    d.box(77.6, 79.6, y + 1.6, y + 2.4, -75.8, -73.4, PAPER[0], ink=0.1)
    # copper plates on the wall over it
    for k, z in enumerate((-86.0, -82.0, -78.0)):
        for sx in (1.0, -1.0):
            d.b.box([sx * 77.58, y + 6.0, z], [2.9, 3.4, 0.16], "#c9824e", material="metal", collide=False,
                    r=[0.0, sx * math.pi / 2.0, 0.0], decal="iw_plate%d" % (k % 2))
    for x, z in ((93.2, -72.2), (91.0, -71.0), (93.0, -87.8)):
        d.cyl(x, z, y, y + 3.0, 2.2, "#2b2833")
        d.cyl(x, z, y + 0.7, y + 1.0, 2.3, GOLD, material="metal", collide=False)
    # the mouth of the passage on either hillside: a frame of dressed stone
    for z, zz in ((-66.3, -65.1), (-96.9, -95.7)):
        for a, c in ((80.0, 80.8), (88.2, 89.0)):
            d.box(a, c, y, top, z, zz, PAPER[2], ink=0.2)
        a, c = (zz - 0.85, zz) if z > -90.0 else (z, z + 0.85)
        d.box(79.4, 89.6, top, top + 1.6, a, c, PAPER[1], ink=0.24)
    inscribe(d, "PRESS", 84.5, top + 0.8, -65.1, 1.0, gap=2.0)


def _paint_box(d: Draw) -> None:
    """The paint box, left open on the grass: two rows of pans you can walk
    over, the enamel lid stood up behind them, the brush in front."""
    x0, x1, z0, z1 = BOX
    y = SHORE
    d.box(x0, x1, y, y + 1.2, z0 + 1.6, z1, "#2a2c34", ink=0.0)
    d.box(x0 + 0.5, x1 - 0.5, y + 1.2, y + 1.3, z0 + 2.1, z1 - 0.5, "#fbfaf4")
    for a, c, e, f in ((x0, x1, z0 + 1.6, z0 + 2.1), (x0, x1, z1 - 0.5, z1), (x0, x0 + 0.5, z0 + 2.1, z1 - 0.5),
                       (x1 - 0.5, x1, z0 + 2.1, z1 - 0.5)):
        d.box(a, c, y + 1.2, y + 1.8, e, f, "#2a2c34")
    pans = ("#e23c34", "#f08a28", "#f6cc3a", "#7cc04a", "#2f9e5a", "#24a3a0", "#3a7bd0", "#5a4cb4", "#d8508e", "#8a5232")
    for k, colour in enumerate(pans):
        cx, cz = x0 + 2.9 + (k % 5) * 5.05, (z0 + 5.2) if k < 5 else (z1 - 3.6)
        d.box(cx - 2.2, cx + 2.2, y + 1.3, y + 1.75, cz - 2.7, cz + 2.7, "#fbfaf4", ink=0.1)
        d.box(cx - 1.9, cx + 1.9, y + 1.75, y + 2.1 - 0.12 * (k % 3), cz - 2.4, cz + 2.4, colour, studs=True)
    # the lid: enamel inside, mixing wells and a mess of colours in it
    d.box(x0, x1, y, y + 15.0, z0, z0 + 0.8, "#2a2c34")
    d.box(x0 + 0.6, x1 - 0.6, y + 1.6, y + 14.4, z0 + 0.8, z0 + 1.0, "#fdfcf6")
    for k, (px, py, w, h, colour) in enumerate((
            (88.0, 7.0, 5.4, 4.6, pans[6]), (94.0, 8.6, 6.0, 5.0, pans[4]), (100.6, 6.8, 5.0, 4.2, pans[1]),
            (106.0, 8.4, 4.8, 5.2, pans[8]), (91.0, 12.0, 4.0, 2.4, pans[2]), (97.4, 12.6, 4.6, 2.2, pans[7]),
            (103.4, 12.2, 4.4, 2.6, pans[3]))):
        for sx in (1.0, -1.0):
            d.b.sphere([sx * px, y + py, z0 + 1.0], [w, h, 0.5], colour, collide=False)
            d.b.sphere([sx * (px + w * 0.3), y + py - h * 0.36, z0 + 1.02], [w * 0.36, h * 0.6, 0.44], colour, collide=False)
    for sx in (1.0, -1.0):
        inscribe(d, "TEN LESS PLEASANT ONES" if sx > 0 else "TEN PLEASANT COLOURS", sx * (x0 + x1) / 2.0, y + 3.2, z0 + 1.0, 1.1,
                 colour="#2a2c34", deep=0.08)
    for x in (x0 + 4.0, x1 - 4.0):
        d.box(x - 1.0, x + 1.0, y + 1.0, y + 2.0, z0 + 0.8, z0 + 1.6, "#c9ced2", material="metal")
    # the brush, laid down wet along the front of it
    z = z1 + 2.4
    d.box(91.0, 110.5, y, y + 1.5, z - 0.75, z + 0.75, CORAL[0], ink=0.14)
    d.box(107.5, 110.5, y + 1.54, y + 1.6, z - 0.75, z + 0.75, GOLD, collide=False)
    d.box(87.6, 91.0, y, y + 1.7, z - 0.95, z + 0.95, "#c9ced2", material="metal")
    d.box(84.2, 87.6, y, y + 1.4, z - 1.05, z + 1.05, "#6a4a2e")
    d.box(82.4, 84.2, y, y + 0.9, z - 0.7, z + 0.7, pans[5])
    d.box(81.4, 82.4, y, y + 0.5, z - 0.35, z + 0.35, pans[5])
    d.flat(79.6, 84.0, z - 2.0, z + 1.6, y, pans[5])
    d.flat(78.6, 82.2, z + 1.6, z + 2.6, y, pans[5])


def tree(d: Draw, x: float, z: float, h: float, paint: str, k: int = 0, trunk: str = "#a8734a") -> None:
    """A tree of the Watercolour Jungle: the drawing of it, clean and square,
    and the paint, which has missed."""
    y = ground_at(d, x, z)
    dx, dz = ((1.13, 0.83), (-1.03, 0.93), (0.93, -1.03))[k % 3]
    tall = h + (7.4 if k % 2 else 8.8)                # (up through the crown: nowhere to stand in it)
    d.box(x - 0.8, x + 0.8, y, y + tall, z - 0.8, z + 0.8, "#fdf9ee", ink=0.18, edges="s")
    d.box(x - 0.6 + dx * 0.6, x + 0.75 + dx * 0.6, y, y + tall - 0.4, z - 0.6 + dz * 0.6, z + 0.7 + dz * 0.6, trunk)
    top = y + h
    for j, (ox, oy, oz, w, t, e) in enumerate(((0.0, 1.6, 0.0, 9.0, 3.4, 8.4), (0.6, 5.0, -0.4, 6.2, 3.2, 6.0),
                                               (0.2, 7.8, 0.2, 3.4, 2.4, 3.2))):
        if j == 2 and k % 2:
            continue
        wire(d, x + ox - w / 2, x + ox + w / 2, top + oy - t / 2, top + oy + t / 2, z + oz - e / 2, z + oz + e / 2, 0.2)
        d.box(x + ox - w / 2 + dx, x + ox + w / 2 + dx, top + oy - t / 2 - 0.5, top + oy + t / 2 - 0.45,
              z + oz - e / 2 + dz, z + oz + e / 2 + dz, paint, collide=False)
        d.box(x + ox - w * 0.2 - dx * 1.6, x + ox + w * 0.3 - dx * 1.6, top + oy - t * 0.1, top + oy + t / 2 + 0.7,
              z + oz - e * 0.3 - dz * 1.2, z + oz + e * 0.2 - dz * 1.2, paint, collide=False)


def _jungle(d: Draw) -> None:
    """The Watercolour Jungle (the label has been corrected)."""
    trees = ((66.0, -43.5, 11.0, LEAF[0]), (73.0, -48.0, 12.7, TEAL[0]), (79.0, -46.4, 11.0, LEAF[2]),
             (76.6, -37.6, 12.0, CORAL[0]), (69.6, -36.0, 10.5, LEAF[1]), (72.0, -27.4, 12.3, "#e8b23c"),
             (78.0, -22.6, 11.0, LEAF[0]), (101.6, -48.6, 11.0, TEAL[1]), (109.6, -50.4, 12.0, LEAF[1]),
             (92.0, -50.0, 10.5, "#d86a9a"))
    for k, (x, z, h, paint) in enumerate(trees):
        tree(d, x, z, h, paint, k)
    # flowers and ferns: a stroke for the stalk, a dab that is nearly on it
    dabs = (CORAL[0], "#f6cc3a", VIOLET, "#e86a9a", TEAL[0])
    for k in range(26):
        x, z = 64.0 + 18.0 * hashed(k * 2.3), -51.0 + 31.0 * hashed(k * 5.7 + 1.0)
        if coast(x, z) < 7.0 or any(abs(x - t[0]) < 2.4 and abs(z - t[1]) < 2.4 for t in trees):
            continue
        y = ground_at(d, x, z)
        d.box(x - 0.07, x + 0.07, y, y + 1.3, z - 0.07, z + 0.07, INK, collide=False)
        d.box(x - 0.1, x + 0.6, y + 1.1, y + 1.6, z - 0.3, z + 0.4, dabs[k % 5], collide=False)
        if level(d, x - 0.2, z + 0.35, 1.5, 1.2) is not None:
            d.flat(x - 0.9, x + 0.5, z - 0.2, z + 0.9, y + 0.02 * (k % 3), LEAF[k % 3])


def _rose(d: Draw) -> None:
    """The compass rose on the landing: eight points inlaid in the paper
    round a spindle (the needle on it is a rig)."""
    b = d.b
    cx, cz = ROSE
    y = SHORE
    for sx in (1.0, -1.0):
        for dia, h, colour in ((13.8, 0.04, INK), (13.1, 0.06, PAPER[0]), (9.4, 0.08, SEPIA), (9.0, 0.10, "#f7ecd0")):
            b.cyl([sx * cx, y + h / 2.0, cz], [dia, h, dia], colour, collide=False)
        for k in range(8):
            a = k * math.pi / 4.0
            n, w = (8.0, 3.0) if k % 2 == 0 else (5.6, 2.6)
            colour = INK if k == 4 else ((CORAL[0] if sx > 0 else TEAL[0]) if k % 2 == 0 else GOLD)
            b.cone([sx * cx + math.sin(a) * n / 2.0, y + 0.12 + 0.03 * (k % 2), cz + math.cos(a) * n / 2.0],
                   [w, n, 0.12], colour, collide=False, r=[math.pi / 2.0, a, 0.0])
    d.cyl(cx, cz, y, y + 0.5, 3.0, "#fdf6e2")
    d.cyl(cx, cz, y + 0.5, y + 1.5, 0.9, GOLD, material="metal")
    letter(d, "N", cx, cz - 9.6, y, 1.8)


def _house(d: Draw) -> None:
    """The Surveyor's house, all lines and no paint: one room with the map
    table in it, a pitched roof over one half and a flat one over the other,
    where the theodolite stands; an outside stair up to that."""
    x0, x1, z0, z1 = HOUSE
    y = TERRACE
    top = y + 9.4
    white = "#fdfaf0"
    split = 84.0
    door = (81.0, 87.0, y, y + 8.2)
    wall(d, "x", z1 - 0.8, z1, x0, x1, y, top, white, holes=[(76.8, 79.4, y + 3.0, y + 6.0), door, (89.0, 91.6, y + 3.0, y + 6.0)])
    wall(d, "x", z0, z0 + 0.8, x0, x1, y, top, white, holes=[door, (89.0, 91.6, y + 3.0, y + 6.0)])
    wall(d, "z", x0, x0 + 0.8, z0 + 0.8, z1 - 0.8, y, top, white, holes=[(43.0, 47.0, y + 3.0, y + 6.0)])
    wall(d, "z", x1 - 0.8, x1, z0 + 0.8, z1 - 0.8, y, top, white)
    d.box(x0 + 0.8, x1 - 0.8, y, y + 0.06, z0 + 0.8, z1 - 0.8, "#efe6d0", studs=True)
    d.box(x0 - 0.6, split, top, top + 0.6, z0 - 0.6, z1 + 0.6, PAPER[2], ink=0.24)
    for k in range(4):
        n = 1.65 * (k + 1)
        d.box(x0 - 0.6, split, top + 0.6 + k * 1.1, top + 1.7 + k * 1.1, z0 - 0.6 + n, z1 + 0.6 - n, (PAPER[0], PAPER[2])[k % 2],
              ink=0.22)
    d.box(77.0, 79.0, top + 0.6, top + 9.0, 41.0, 43.0, white, ink=0.2)
    # the flat half, a parapet round it, open where the stair comes up
    d.box(split, x1 + 0.4, top, top + 0.6, z0 - 0.6, z1 + 0.6, PAPER[0], ink=0.24, studs=True)
    deck = top + 0.6
    d.box(split, x1 + 0.4, deck, deck + 1.8, z1 - 0.1, z1 + 0.6, white, ink=0.18)
    d.box(split, x1 + 0.4, deck, deck + 1.8, z0 - 0.6, z0 + 0.1, white, ink=0.18)
    d.box(x1 - 0.3, x1 + 0.4, deck, deck + 1.8, 43.0, z1 - 0.1, white, ink=0.18)
    d.stairs("z", 57.0, 38.0, x1 + 0.4, x1 + 4.6, y, deck, white, rise=0.95, ink=0.16, fill=y, studs=True)
    # inside: the map table (the model on it is a rig), a desk and its stool,
    # shelves, a chest, a stove
    d.box(77.6, 86.4, y, y + 2.0, 43.2, 48.8, WOOD[0], ink=0.16)
    d.box(77.2, 86.8, y + 2.0, y + 2.3, 42.8, 49.2, WOOD[2], ink=0.12)
    d.box(90.0, 92.2, y, y + 2.6, 40.0, 46.0, white, ink=0.14, over=0.3)
    d.box(88.0, 89.4, y, y + 1.5, 42.2, 43.6, white, ink=0.12, over=0.2)
    d.box(75.8, 77.4, y, y + 7.0, 49.0, 51.2, white, ink=0.14)
    d.box(75.8, 78.4, y, y + 1.8, 39.0, 41.4, white, ink=0.14, over=0.3)
    lights(d, 80.0, 45.0, top, 8.0, "z")
    lights(d, 89.0, 45.0, top, 8.0, "z")
    for sx in (1.0, -1.0):
        inscribe(d, "SECOND OPINION" if sx > 0 else "SURVEYOR", sx * 84.0, top - 0.7, z1, 0.95, gap=1.8, deep=0.1)
    # the path up from the landing: steps cut in the terraces
    for k in range(3):
        d.box(81.5, 86.5, TERRACE, TERRACE + 0.05, 53.0 + k * 1.4, 53.9 + k * 1.4, INK, collide=False)


def _drafting(d: Draw) -> None:
    """The pencil flats: what the map is being drawn with, left lying on it.
    The set square stands on its edge, a stair of green plastic; the
    protractor stands beside it, an arch to go through or over; the pencil
    lies along the shore; the rubber and what it has rubbed out."""
    b = d.b
    y = LOW
    green, blue = "#5cc4a0", "#58aee0"
    x0, run, n = 70.0, 3.0, 8
    for k in range(n):
        d.box(x0 + k * run, x0 + (k + 1) * run, y, y + RISE * (k + 1), 78.0, 82.4, green, material="glass", alpha=0.72)
        yy = y + RISE * (k + 1)
        for z in (78.0, 82.4):
            d.box(x0 + k * run, x0 + (k + 1) * run, yy - 0.06, yy + 0.05, z - 0.09, z + 0.09, "#2c7a62", collide=False)
        d.box(x0 + k * run - 0.05, x0 + k * run + 0.08, yy - RISE, yy + 0.05, 77.94, 82.46, "#2c7a62", collide=False)
        d.box(x0 + k * run + 1.4, x0 + k * run + 1.56, y, y + 0.9, 82.4, 82.46, "#17463a", collide=False)
    d.box(x0 + n * run - 0.06, x0 + n * run + 0.06, y, y + RISE * n + 0.05, 77.94, 82.46, "#2c7a62", collide=False)
    # the protractor
    cx, r, q = 82.0, 13.0, 9.0
    for k in range(-6, 7):
        xa, xc = cx + k * 2.0 - 1.0, cx + k * 2.0 + 1.0
        u = abs(k) * 2.0
        hi = round(math.sqrt(max(0.0, r * r - max(0.0, u - 0.6) ** 2)), 1)
        lo = round(math.sqrt(max(0.0, q * q - (u + 1.0) ** 2)), 1) if u + 1.0 < q else 0.0
        d.box(xa, xc, y + lo, y + hi, 69.0, 73.4, blue, material="glass", alpha=0.6)
        for z in (69.0, 73.4):
            d.box(xa, xc, y + hi - 0.06, y + hi + 0.05, z - 0.09, z + 0.09, "#24587c", collide=False)
        a = math.asin(clamp(u / (r - 0.6), -1.0, 1.0)) * (1 if k >= 0 else -1)
        for sx in (1.0, -1.0):                       # the degrees, marked round the rim
            b.box([sx * (cx + math.sin(a) * (r - 1.6)), y + math.cos(a) * (r - 1.6), 73.45], [0.16, 1.5, 0.06], "#17364c",
                  collide=False, r=[0.0, 0.0, -sx * a])
    # the pencil along the shore
    z = 104.6
    p = SHORE
    d.box(60.6, 82.0, p, p + 2.6, z - 1.3, z + 1.3, "#f2bf34", ink=0.12)
    d.box(60.6, 82.0, p + 0.8, p + 1.8, z - 1.55, z + 1.55, "#e6ae24")
    d.box(82.0, 84.0, p, p + 2.7, z - 1.5, z + 1.5, "#c9ced2", material="metal")
    d.box(84.0, 86.4, p, p + 2.6, z - 1.4, z + 1.4, "#f08a94")
    d.box(59.2, 60.6, p + 0.4, p + 2.2, z - 0.9, z + 0.9, "#ecd0a0")
    d.box(58.0, 59.2, p + 0.8, p + 1.8, z - 0.5, z + 0.5, "#ecd0a0")
    d.box(57.0, 58.0, p + 1.0, p + 1.6, z - 0.25, z + 0.25, "#3a3a40")
    # the rubber, and crumbs of it
    y2 = ground_at(d, 63.0, 78.0)
    d.box(59.6, 66.4, y2, y2 + 3.6, 76.0, 80.4, "#f4f1ea", ink=0.16)
    d.box(59.5, 62.6, y2 - 0.02, y2 + 3.7, 75.9, 80.5, "#e8707a")
    for k in range(8):
        x, z = 58.0 + 12.0 * hashed(k * 3.3), 70.0 + 16.0 * hashed(k * 1.9 + 4.0)
        if 58.8 < x < 67.2 and 75.2 < z < 81.2:
            continue
        yy = ground_at(d, x, z)
        d.box(x - 0.6, x + 0.5, yy, yy + 0.4, z - 0.25, z + 0.25, "#d8c8c8", collide=False)


def _inset(d: Draw) -> None:
    """The inset map: another island altogether, drawn from memory, badly."""
    x0, x1, z0, z1 = INSET
    y = SHORE
    for a, c, e, f in ((x0, x1, z0, z0 + 0.6), (x0, x1, z1 - 0.6, z1), (x0, x0 + 0.6, z0 + 0.6, z1 - 0.6),
                       (x1 - 0.6, x1, z0 + 0.6, z1 - 0.6)):
        d.box(a, c, y, y + 0.7, e, f, INK)
    d.flat(x0 + 0.6, x1 - 0.6, z0 + 0.6, z1 - 0.6, y, "#bfe0d6", h=0.1)
    # an island like a skull (it is nothing like that), its hill, two eyes
    for a, c, e, f, h, colour in ((90.0, 102.0, 92.4, 101.0, 0.7, "#ecd9a4"), (91.4, 100.6, 93.4, 99.6, 1.3, TINTS[1]),
                                  (93.0, 99.6, 94.0, 98.6, 2.1, TINTS[4]), (94.4, 98.6, 94.6, 97.4, 3.1, TINTS[8]),
                                  (93.0, 99.0, 101.0, 102.4, 0.5, "#ecd9a4")):
        d.box(a, c, y, y + h, e, f, colour, ink=0.1, line=SEPIA, studs=True)
    for x in (95.4, 97.6):
        d.box(x - 0.5, x + 0.5, y + 2.1, y + 2.9, 97.4, 97.46, INK, collide=False)
    for x, z in ((90.8, 97.0), (101.2, 95.0), (100.6, 100.2)):
        yy = y + 0.7
        d.box(x - 0.12, x + 0.12, yy, yy + 1.5, z - 0.12, z + 0.12, "#7a5a38", collide=False)
        d.box(x - 0.6, x + 0.6, yy + 1.5, yy + 1.7, z - 0.2, z + 0.2, LEAF[0], collide=False)
        d.box(x - 0.2, x + 0.2, yy + 1.5, yy + 1.72, z - 0.6, z + 0.6, LEAF[1], collide=False)
    for x, colour in ((88.2, "#b8282a"), (103.8, "#2a5aa8")):
        d.box(x - 0.5, x + 0.5, y, y + 0.7, 95.4, 98.6, "#5a3a22")
        d.box(x - 0.08, x + 0.08, y + 0.7, y + 2.6, 96.9, 97.1, "#5a3a22", collide=False)
        d.box(x - 0.7, x + 0.7, y + 1.2, y + 2.3, 96.95, 97.05, colour, collide=False)
    letter(d, "SKULL COVE", (x0 + x1) / 2.0, z1 - 1.5, y + 0.1, 1.0)
    letter(d, "(I THINK)", (x0 + x1) / 2.0 + 4.0, z0 + 1.7, y + 0.1, 0.8, RED)


def _corners(d: Draw) -> None:
    """The north corners: burnt in the east, where somebody left a candle too
    near, and the moth's in the west."""
    b = d.b
    spots = []
    for k in range(120):
        x, z = 90.0 + 24.0 * hashed(k * 1.7), -116.0 + 18.0 * hashed(k * 3.1 + 2.0)
        w, e = 2.4 + 3.0 * hashed(k + 0.4), 2.0 + 2.4 * hashed(k * 2.2)
        if len(spots) < 7 and x + abs(z) > 200.0 and all(abs(x - q[0]) > (w + q[2]) * 0.6 or
                                                         abs(z - q[1]) > (e + q[3]) * 0.6 for q in spots):
            y = level(d, x, z, w * 1.3, e * 1.3)
            if y is not None and y > 0.0:
                spots.append((x, z, w, e, y))
    d.corner_spots = spots
    for k, (x, z, w, e, y) in enumerate(spots):
        # west: a hole, the dark of the desk under it, its edge nibbled
        b.box([-x, y + 0.03, z], [w, 0.06, e], "#4a3524", collide=False)
        for j in range(5):
            a = j * 1.26 + k
            b.box([-x + math.cos(a) * w * 0.46, y + 0.035, z + math.sin(a) * e * 0.46], [w * 0.36, 0.05, e * 0.3],
                  "#4a3524", collide=False, r=[0.0, a, 0.0])
        # east: embers in the cracks
        for j in range(3):
            a = j * 1.9 + k * 0.7
            b.box([x + math.cos(a) * w * 0.3, y + 0.05, z + math.sin(a) * e * 0.3], [w * 0.8, 0.08, 0.22], EMBER,
                  material="neon", collide=False, r=[0.0, a, 0.0])


def _lagoon(d: Draw) -> None:
    """The Coffee-Ring Lagoon: where the mug stood.  Lumps of sugar across it
    to the islet in the middle, the drips it left, the spoon."""
    cx, cz = RING
    cube = "#fdfbf4"
    for s in (1.0, -1.0):
        for q in (9.4, 14.4):
            z = cz + s * q
            d.b.box([0.0, (SEABED + SHORE) / 2.0, z], [3.4, SHORE - SEABED, 3.4], cube, studs=True)
            d.pen.box(-1.7, 1.7, SEABED, SHORE, z - 1.7, z + 1.7, 0.14, "#b8b0a0", "ts")
    for q in (9.4, 14.4):
        d.box(q - 1.7, q + 1.7, SEABED, SHORE, cz - 1.7, cz + 1.7, cube, ink=0.14, line="#b8b0a0", studs=True)
    # the drips
    for x, z, w in ((29.0, 73.0, 3.0), (31.4, 77.4, 1.8), (30.0, 104.0, 2.4), (14.0, 64.6, 2.2)):
        y = ground_at(d, x, z)
        d.cyl(x, z, y, y + 0.08, w, COFFEE[0], collide=False)
    # an inked palm on the islet, the only thing on it (bar the treasure)
    b = d.b
    y = SHORE
    for k in range(6):
        b.box([0.35 * k, y + 0.9 + k * 1.8, cz - 2.4], [1.0, 1.8, 1.0], "#fdf9ee")
        d.pen.box(0.35 * k - 0.5, 0.35 * k + 0.5, y + k * 1.8, y + (k + 1) * 1.8, cz - 2.9, cz - 1.9, 0.14, INK, "ts")
    for k in range(7):
        a = k * math.tau / 7.0
        b.box([1.9 + math.cos(a) * 2.4, y + 11.0 - 0.3 * (k % 2), cz - 2.4 + math.sin(a) * 2.4], [4.8, 0.3, 1.1],
              PAPER[0] if k % 2 else LEAF[0], collide=False, r=[0.0, -a, -0.3])
        b.box([1.9 + math.cos(a) * 2.4, y + 11.16 - 0.3 * (k % 2), cz - 2.4 + math.sin(a) * 2.4], [4.8, 0.06, 0.16],
              INK, collide=False, r=[0.0, -a, -0.3])
    b.sphere([1.9, y + 10.8, cz - 2.4], [1.4, 1.4, 1.4], PAPER[0], collide=False)


PINS = ((61.0, -46.0, 13.0, CORAL[0]), (90.0, -80.0, 9.0, "#f6cc3a"), (112.0, -24.0, 12.0, TEAL[0]),
        (70.0, 60.0, 12.0, CORAL[0]), (96.0, 60.0, 13.0, "#3a7bd0"), (66.0, 24.0, 13.0, "#f6cc3a"),
        (104.0, 24.0, 12.0, TEAL[0]), (66.0, 90.0, 12.0, VIOLET), (104.0, 84.0, 12.0, CORAL[0]),
        (28.0, 50.0, 13.0, TEAL[0]), (26.0, 108.0, 0.0, ""), (32.0, 25.0, 11.0, CORAL[0]))
THREADS = ((5, 3), (3, 7), (6, 4), (4, 8), (3, 4), (9, 11))


def _pins(d: Draw) -> None:
    """Map pins with coloured heads, stuck in all over the unfinished part,
    and red thread wound from one to the next: a voyage somebody is
    planning."""
    tops = []
    for x, z, h, colour in PINS:
        if not h:
            tops.append(None)
            continue
        y = ground_at(d, x, z)
        d.cyl(x, z, y, y + h, 0.5, "#c9ced2", material="metal")
        d.cyl(x, z, y + h, y + h + 0.7, 1.7, colour)
        d.blob(x, y + h + 1.9, z, 3.0, colour)
        tops.append((x, y + h - 0.4, z))
    for i, j in THREADS:
        a, c = tops[i], tops[j]
        n = 6
        prev = a
        for k in range(1, n + 1):
            t = k / float(n)
            p = (a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t - 1.4 * math.sin(t * math.pi), a[2] + (c[2] - a[2]) * t)
            d.rod(prev, p, 0.16, RED)
            prev = p


def _square(d: Draw) -> None:
    """The court in front of the title is going to be a town square one day.
    So far somebody has drawn the fountain, a pair of mills (the caps are the
    only colour on them) and some trees, and ruled the paving."""
    y, white = TOP, "#fefcf5"
    b = d.b
    for x0, x1, z0, z1 in ((-2.6, 2.6, 23.0, 23.7), (-2.6, 2.6, 27.5, 28.2)):
        b.box([0.0, y + 0.55, (z0 + z1) / 2.0], [x1 - x0, 1.1, z1 - z0], white)
        d.pen.box(x0, x1, y, y + 1.1, z0, z1, 0.14, INK, "ts")
    d.box(1.9, 2.6, y, y + 1.1, 23.7, 27.5, white, ink=0.14, edges="t")
    b.box([0.0, y + 0.4, 25.6], [3.8, 0.7, 3.8], "#8fd0c8", material="glass", alpha=0.75, collide=False)
    for w, y0, y1 in ((1.1, 0.0, 3.0), (2.6, 3.0, 3.5), (0.7, 3.5, 4.6)):
        b.box([0.0, y + (y0 + y1) / 2.0, 25.6], [w, y1 - y0, w], white)
        d.pen.box(-w / 2.0, w / 2.0, y + y0, y + y1, 25.6 - w / 2.0, 25.6 + w / 2.0, 0.12, INK, "ts")
    # the mills: their sails are a rig
    for k, (w, y0, y1) in enumerate(((4.6, 0.0, 3.8), (3.8, 3.8, 7.4), (3.0, 7.4, 11.0))):
        d.box(18.4 - w / 2.0, 18.4 + w / 2.0, y + y0, y + y1, 27.4 - w / 2.0, 27.4 + w / 2.0, white, ink=0.18, edges="ts",
              over=0.25 if k == 2 else 0.0)
    for w, y0, y1 in ((3.8, 11.0, 11.7), (2.6, 11.7, 12.5)):
        d.box(18.4 - w / 2.0, 18.4 + w / 2.0, y + y0, y + y1, 27.4 - w / 2.0, 27.4 + w / 2.0, (CORAL[0], TEAL[0]), ink=0.16,
              studs=True)
    for z in (25.06, 29.74):                          # a door and a window, just lines
        d.box(17.6, 19.2, y, y + 2.9, z - 0.04, z + 0.04, white, ink=0.12, edges="ts", collide=False)
    for yy in (4.8, 8.4):
        d.box(17.9, 18.9, y + yy, y + yy + 1.3, 25.5 if yy < 8.0 else 25.9, 25.6 if yy < 8.0 else 26.0, white, ink=0.1,
              edges="ts", collide=False)
    # trees: a stick, and a scribble
    for x, z, h in ((32.4, 21.6, 4.0), (9.6, 29.6, 3.4), (33.0, 9.0, 4.4)):
        d.box(x - 0.35, x + 0.35, y, y + h, z - 0.35, z + 0.35, white, ink=0.1, edges="s")
        for w, yy, e in ((3.4, h, 1.7), (2.6, h + 1.7, 1.4), (1.4, h + 3.1, 1.0)):
            d.box(x - w / 2.0, x + w / 2.0, y + yy, y + yy + e, z - w / 2.0, z + w / 2.0, white, ink=0.14, edges="tsf", over=0.22)
    # the paving, as far as the ruler got
    for k in range(7):
        x = 8.0 + k * 4.0
        d.box(x - 0.05, x + 0.05, y, y + 0.05, 20.4 + 0.5 * (k % 3), 30.6 - 0.7 * (k % 2), PENCIL, collide=False)
    for z in (21.4, 24.4, 30.2):
        d.box(5.0, 33.4 - (z - 21.4) * 0.5, y, y + 0.06, z - 0.05, z + 0.05, PENCIL, collide=False)


def _symbols(d: Draw) -> None:
    """What a map puts for mountains and for woods, left standing about on the
    north strand."""
    white = "#fefcf5"
    for x, z, k in ((13.4, -110.4, 1.0), (19.0, -111.0, 0.78), (25.6, -109.4, 0.9), (14.6, -98.6, 0.8), (26.6, -99.6, 1.0)):
        y = ground_at(d, x, z)
        for j, (w, h, e) in enumerate(((5.0, 1.9, 2.2), (3.4, 1.7, 1.8), (1.8, 1.5, 1.4))):
            y1 = y + h * k
            d.box(x - w * k / 2.0, x + w * k / 2.0, y, y1, z - e / 2.0, z + e / 2.0, white if j else PAPER[1], ink=0.16, edges="ts",
                  studs=True)
            for face in (1.0, -1.0):                   # the shaded side of it
                d.b.box([x + w * k * 0.25, (y + y1) / 2.0, z + face * (e / 2.0 + 0.05)], [w * k * 0.5, h * k * 0.94, 0.05], "#ffffff",
                        alpha=-1.0, collide=False, r=[0.0, 0.0 if face > 0 else math.pi, 0.0], decal="iw_hach%d" % j)
                d.b.box([-x + w * k * 0.25, (y + y1) / 2.0, z + face * (e / 2.0 + 0.05)], [w * k * 0.5, h * k * 0.94, 0.05], "#ffffff",
                        alpha=-1.0, collide=False, r=[0.0, 0.0 if face > 0 else math.pi, 0.0], decal="iw_hach%d" % j)
            y = y1


def _outline(d: Draw) -> None:
    """On the pencil flats, a house that has only got as far as its edges: in
    at any wall you like."""
    x0, x1, z0, z1, top = 58.4, 65.8, 66.8, 74.8, 11.4
    for x, z in ((x0, z0), (x1, z0), (x0, z1), (x1, z1), (60.6, z1), (63.6, z1)):
        foot = ground_at(d, x, z) - 0.5
        d.box(x - 0.17, x + 0.17, foot, top if x in (x0, x1) else 9.6, z - 0.17, z + 0.17, PENCIL)
    for z in (z0, z1):
        d.box(x0 - 1.4, x1 + 1.4, top, top + 0.3, z - 0.15, z + 0.15, PENCIL)
        d.rod((x0 - 0.9, top + 0.15, z), ((x0 + x1) / 2.0 + 0.4, top + 4.9, z), 0.26, PENCIL)
        d.rod((x1 + 0.9, top + 0.15, z), ((x0 + x1) / 2.0 - 0.4, top + 4.9, z), 0.26, PENCIL)
    for x in (x0, x1):
        d.box(x - 0.15, x + 0.15, top + 0.3, top + 0.56, z0 - 1.4, z1 + 1.4, PENCIL)
    d.box(60.6, 63.6, 9.3, 9.6, z1 - 0.15, z1 + 0.15, PENCIL)
    d.rod(((x0 + x1) / 2.0, top + 4.5, z0 - 1.0), ((x0 + x1) / 2.0, top + 4.5, z1 + 1.0), 0.26, PENCIL)
    # its measurements
    for k in range(9):
        d.box(56.9, 57.1, 1.8, 1.86, z0 + k * 0.9, z0 + k * 0.9 + 0.5, RED, collide=False)


def _labels(d: Draw) -> None:
    """What the map calls things.  The west got the names; in the east, where
    the wet sheet was folded on it and everything is there again, whoever does
    the names had none left."""
    sea = SEABED + 0.02                               # on the sheet, under the wash
    letter(d, "HATCHING HILLS", 86.0, -124.4, sea, 3.2, east="MORE OF THE SAME")
    letter(d, "MOUNT BLOT", 21.6, -106.0, LOW, 2.4, east="(A MISTAKE)")
    letter(d, "WATERCOLOUR JUNGEL", 80.0, -14.4, SHORE, 2.0, east="JUNGLE, DITTO")
    # corrected, in red
    d.b.box([-63.8, SHORE + 0.12, -14.4], [3.6, 0.08, 0.3], RED, collide=False, r=[0.0, -0.12, 0.0])
    letter(d, "LE", -63.6, -11.4, SHORE, 1.8, RED, both=False)
    letter(d, "SURVEYOR'S TERRACES", 80.0, 14.6, SHORE, 2.0, east="TERRACES, AS SHOWN")
    letter(d, "PENCIL FLATS", 84.0, 85.0, LOW, 2.0, PENCIL, east="FLATTER STILL")
    letter(d, "THE FOLD", 46.0, 124.0, sea, 2.2, east="THE OTHER FOLD")
    letter(d, "COFFEE-RING LAGOON", 0.0, 124.0, sea, 2.6, both=False)
    letter(d, "HERE BE DRAGONS", 142.0, -86.0, sea, 3.6, east="AND ANOTHER ONE")
    letter(d, "THE UNFINISHED SEA", 142.0, 96.0, sea, 3.0, PENCIL, east="SEA, CONTINUED")
    letter(d, "MIND THE TAPE", 65.0, 7.0, TOP, 1.0, gap=1.8)
    # the scale's figures along its north side, and what they are worth
    for k, text in enumerate(("0", "1", "2", "3", "4")):
        if k in (0, 1):
            z = 106.6
            letter(d, text, k * 24.0, z, LOW, 1.6, both=(k > 0))
    # the voyage so far: a dotted line across the sea, and where it ends
    for k in range(14):
        x, z = 118.0 + k * 3.4, 40.0 + 14.0 * math.sin(k * 0.5) + k * 1.6
        d.flat(x - 0.7, x + 0.7, z - 0.2, z + 0.2, sea, RED)
    for sx in (1.0, -1.0):
        for a in (0.7, -0.7):
            d.b.box([sx * 166.0, sea + 0.05, 62.0], [5.0, 0.1, 0.7], RED, collide=False, r=[0.0, a, 0.0])


def _crumbs(d: Draw) -> None:
    """Crumbs of the cartographer's lunch, the size of boulders."""
    crust, inside = "#b8793e", "#ecd0a0"
    for x, z, s in ((60.0, 14.0, 3.0), (92.0, 25.0, 3.6), (70.0, 30.0, 2.8), (108.0, 46.0, 3.4), (30.0, -45.0, 2.6),
                    (14.0, 28.6, 2.6), (104.0, 66.0, 3.2), (68.0, -15.6, 2.4)):
        y = ground_at(d, x, z)
        d.box(x - s / 2, x + s / 2, y, y + s * 0.7, z - s * 0.42, z + s * 0.42, inside, studs=True)
        d.box(x - s * 0.36, x + s * 0.5, y + s * 0.7, y + s * 0.98, z - s * 0.36, z + s * 0.3, crust, studs=True)
        d.box(x + s / 2, x + s * 0.8, y, y + s * 0.42, z - s * 0.3, z + s * 0.24, crust, studs=True)


# ================================================================== the desk
def haze(colour: str, k: float) -> str:
    """``colour`` as it looks a long way off across the room."""
    a, c = (int(colour[i:i + 2], 16) for i in (1, 3, 5)), (0xF6, 0xEC, 0xD2)
    return "#" + "".join("%02x" % int(round(u + (v - u) * k)) for u, v in zip(a, c))


DESK = -92.0
INKWELL = (266.0, 120.0)
MUG = (-268.0, 106.0)
CANDLE = (-254.0, -150.0)
BOOKS = (256.0, -150.0)


def _desk(d: Draw) -> None:
    """What the sheet is lying on: a pile of other charts, on a desk, in a
    room that goes on a long way.  Nobody ever gets there; it is only what
    you see over the border."""
    b = d.b

    def box(x, y0, y1, z, w, e, colour, yaw=0.0, **kw):
        kw.setdefault("collide", False)
        return b.box([x, (y0 + y1) / 2.0, z], [w, y1 - y0, e], colour, r=[0.0, yaw, 0.0], **kw)

    def cyl(x, y0, y1, z, dia, colour, **kw):
        kw.setdefault("collide", False)
        return b.cyl([x, (y0 + y1) / 2.0, z], [dia, y1 - y0, dia], colour, **kw)

    for k in range(7):
        box(0.0, DESK - 8.0, DESK, 196.0 - k * 160.0, 2600.0, 157.0, WOOD[k % 3])
    box(0.0, DESK - 30.0, DESK - 1.0, -284.0, 2590.0, 1110.0, "#4a3020")
    box(0.0, -560.0, -552.0, 300.0, 3400.0, 2400.0, haze("#8a5a44", 0.35))
    # the chair at it
    for s in (1.0, -1.0):
        box(s * 116.0, -552.0, 148.0, 470.0, 22.0, 24.0, "#5a3826")
        box(s * 116.0, 148.0, 170.0, 470.0, 28.0, 28.0, "#6a4630")
    for y, h in ((-40.0, 24.0), (34.0, 24.0), (98.0, 38.0)):
        box(0.0, y, y + h, 472.0, 212.0, 12.0, "#6a4630")
    # the pile of charts
    top = -6.2
    for k, (h, w, e, yaw, colour) in enumerate(((10.0, 420.0, 330.0, 0.02, "#dccba2"), (16.0, 392.0, 318.0, -0.05, "#c9b68c"),
                                                (22.0, 440.0, 336.0, 0.03, "#8a3a30"), (14.0, 404.0, 322.0, 0.08, "#e0d2ac"),
                                                (23.7, 452.0, 352.0, -0.02, "#2f5a5a"))):
        box(0.0, top - h, top, 0.0, w, e, colour, yaw)
        top -= h
    # the inkwell the quill goes back to
    x, z = INKWELL
    box(x, DESK, -26.0, z, 92.0, 92.0, "#16202c")
    box(x, DESK - 0.0 + 0.2, -22.0, z, 98.0, 98.0, "#7fb8c0", material="glass", alpha=0.36)
    box(x, -22.0, -14.0, z, 78.0, 78.0, "#7fb8c0", material="glass", alpha=0.5)
    cyl(x, -14.0, 3.0, z, 52.0, "#8fc4ca", material="glass", alpha=0.6)
    cyl(x, 0.0, 6.0, z, 60.0, GOLD, material="metal")
    cyl(x, 5.6, 6.6, z, 48.0, "#14121b")
    # the mug
    x, z = MUG
    cyl(x, DESK, 40.0, z, 104.0, "#d8604a")
    cyl(x, 12.0, 24.0, z, 105.0, "#fbf3dc")
    cyl(x, -70.0, -62.0, z, 105.0, "#fbf3dc")
    cyl(x, 40.0, 44.0, z, 106.0, "#fbf3dc")
    cyl(x, 43.6, 44.6, z, 92.0, "#5a3218")
    for k in range(7):
        a = -1.2 + k * 0.4
        box(x - 50.0 - 30.0 * math.cos(a), -28.0 + 38.0 * math.sin(a) - 9.0, -28.0 + 38.0 * math.sin(a) + 9.0, z, 16.0, 18.0 - 1.2 * (k % 2), "#d8604a")
    b.box([x + 52.6, -20.0, z], [74.0, 40.0, 1.2], "#fbf3dc", collide=False, r=[0.0, math.pi / 2.0, 0.0],
          decal=sign_decal("WORLD'S OKAYEST MAP MAKER", "#fbf3dc", "#7a2a20", 1.85))
    # the candle (its flame is a rig)
    x, z = CANDLE
    cyl(x, DESK, DESK + 8.0, z, 96.0, GOLD, material="metal")
    cyl(x, DESK + 8.0, 62.0, z, 36.0, "#f7eed6")
    for k in range(6):
        a = k * 1.05 + 0.3
        h = 20.0 + 26.0 * hashed(k + 0.5)
        box(x + math.cos(a) * 17.0, 62.0 - h, 61.0, z + math.sin(a) * 17.0, 8.0, 8.0, "#f1e4c4", a)
    cyl(x, 62.0, 68.0, z, 2.4, "#2a2420")
    # the books, for the cat to lie on
    x, z = BOOKS
    y = DESK
    for k, (h, w, e, yaw, colour) in enumerate(((24.0, 130.0, 96.0, 0.08, "#7a2f2c"), (18.0, 118.0, 90.0, -0.12, "#2f6a6a"),
                                                (26.0, 126.0, 92.0, 0.05, "#c08a34"), (20.0, 112.0, 84.0, 0.2, "#3a5a34"),
                                                (16.0, 120.0, 88.0, -0.06, "#2a3a66"))):
        box(x, y, y + h, z, w, e, colour, yaw)
        box(x, y + 3.0, y + h - 3.0, z + math.cos(yaw) * 1.0, w - 6.0, e + 1.0, "#efe2c2", yaw)
        y += h
    # the room: shelves of books on three sides of it, a globe, a window
    shades = ("#7a4a3a", "#4a6a62", "#a8803a", "#5a4a6a", "#8a3a34", "#3a5a78", "#6a7a44", "#9a6a4a")
    for side in range(3):
        u, k = -600.0, 0
        while u < 600.0:
            w = 46.0 + 44.0 * hashed(k * 1.3 + side * 7.0)
            h = 130.0 + 100.0 * hashed(k * 2.9 + side)
            e = 60.0 + 6.0 * hashed(k * 4.1)
            colour, band = haze(shades[(k * 3 + side) % 8], 0.62), haze(GOLD, 0.6)
            at = u + w / 2.0
            if side == 0:
                box(at, DESK, DESK + h, -640.0, w - 1.0, e, colour)
                box(at, DESK + h * 0.72, DESK + h * 0.8, -640.0 + e / 2.0 + 0.5, w - 1.0, 1.0, band)
            elif not -190.0 < at < 110.0:
                s = 1.0 if side == 1 else -1.0
                box(s * 700.0, DESK, DESK + h, at, e, w - 1.0, colour)
                box(s * (700.0 - e / 2.0 - 0.5), DESK + h * 0.72, DESK + h * 0.8, at, 1.0, w - 1.0, band)
            u += w
            k += 1


# ================================================================== treasure
def _treasure(d: Draw) -> None:
    isle, b = d.isle, d.b
    for x, z, y, name in (
            (86.0, -80.0, None, "the top of Hatching Hills"), (104.0, -105.0, None, "the corner"),
            (73.4, -42.0, None, "the Watercolour Jungle"), (78.0, 55.0, None, "the Surveyor's garden"),
            (97.6, 71.6, None, "the pencil flats"), (89.0, 102.6, None, "the inset map"),
            (10.4, -76.0, None, "the rim of Mount Blot"), (11.0, -76.0, BLANK, "the Black Gallery"),
            (16.0, -21.0, BLANK, "the Blank Spaces, north"), (12.0, 24.0, BLANK, "the Blank Spaces, south"),
            (28.0, 27.0, None, "the title's court"), (22.0, 86.0, None, "the coffee ring"),
            (31.0, -106.6, None, "the north strand")):
        x, y, z = clear_spot(d, x, z, 90.0 if y is None else y + 0.2)
        for sx in (1.0, -1.0):
            isle.dig(sx * x, y, z, name)
    # little and light near the ships; the nearer the middle the better it is
    deck = TERRACE + 10.0
    for x, z, y, kind, name in (
            (88.0, 45.0, deck, "any", "the Surveyor's roof"), (82.0, 71.2, LOW + 13.0, "gem", "the protractor"),
            (97.0, -28.6, None, "any", "the paint box"), (82.0, -79.0, SHORE, "bar", "the press room"),
            (82.0, 111.0, SHORE, "any", "the scale bar"), (46.0, 111.0, SHORE, "bar", "the scale bar"),
            (48.8, 24.7, BLANK, "any", "the blots"), (46.0, 0.0, TAPE_Y, "bar", "the tape"),
            (67.0, -98.0, None, "any", "the cutting"), (64.0, 96.0, LOW, "any", "the pencil flats"),
            (22.0, -10.4, CREST, "gem", "the title"), (25.0, -3.0, BLANK, "any", "a room with nothing in it"),
            (5.4, -76.0, lv(14), "gem", "the crater"), (29.0, -54.0, HIGH, "bar", "the north saddle"),
            (18.0, 51.0, HIGH, "bar", "the south saddle"), (31.0, 84.0, LOW, "bar", "the lagoon's shore"),
            (29.0, -96.0, LOW, "bar", "the north strand"), (8.0, -84.0, BLANK, "gem", "the Black Gallery")):
        for sx in (1.0, -1.0):
            isle.loot(sx * x, ground_at(d, sx * x, z) if y is None else y, z, kind, name)
    isle.loot(0.0, SHORE, RING[1] + 2.0, "gem", "the islet")
    isle.loot(0.0, BLANK, 0.0, "bar", "the middle of nowhere")


# ====================================================================== life
def _life(d: Draw) -> None:
    """Everything that moves (static/js/worlds/plunder_bay/inkwell.js)."""
    b = d.b
    rig = b.rig
    # round the desk: whose it is, their cat, the candle, the coffee, the
    # weather as an engraver draws it
    rig("iw_giant", 0.0, DESK - 78.0, 356.0, s=60.0, c_p=[0.0, 0.0, 0.0], ink_p=[INKWELL[0], 6.0, INKWELL[1]])
    x, z = BOOKS
    rig("iw_cat", x, 12.0, z, yaw=math.atan2(-x, -z), s=1.0)
    rig("iw_candle", CANDLE[0], 66.0, CANDLE[1])
    rig("iw_steam", MUG[0], 46.0, MUG[1])
    rig("iw_clouds", 0.0, 176.0, -360.0, w=1100.0, n=7, seed=1)
    rig("iw_clouds", 0.0, 262.0, -170.0, w=900.0, n=4, seed=5)
    for k, (x, z) in enumerate(((128.0, -150.0), (-128.0, -150.0), (180.0, 140.0), (-180.0, 140.0))):
        rig("iw_winds", x, 24.0, z, yaw=math.atan2(-x, -z), seed=k)
    rig("iw_fountain", 0.0, TOP + 4.6, 25.6)
    rig("iw_eraser", 64.0, -0.8, -140.6)
    # the sea
    for k, (x, z, w, e, n) in enumerate(((0.0, -125.0, 320.0, 10.0, 16), (143.0, -64.0, 50.0, 120.0, 26), (-143.0, -64.0, 50.0, 120.0, 26),
                                         (143.0, 74.0, 50.0, 100.0, 22), (-143.0, 74.0, 50.0, 100.0, 22), (0.0, 124.6, 320.0, 10.0, 16))):
        rig("iw_waves", x, SEA_TOP, z, w=w, d=e, n=n, seed=k * 3)
    rig("iw_gulls", 0.0, 42.0, -44.0, r=64.0, n=6, seed=2)
    rig("iw_dividers", 0.0, SEA_TOP, -125.4, w=270.0)
    rig("iw_crumbs", 0.0, SEA_TOP, 0.0)
    rig("iw_motes", 0.0, 10.0, 0.0)
    spots = d.corner_spots
    for s in (1.0, -1.0):
        rig("iw_gulls", s * 104.0, 27.0, 62.0, r=32.0, n=4, seed=int(4 + s))
        rig("iw_dragon", s * 142.0, SEA_TOP, -106.0, r=13.0, side=s)
        rig("iw_voyage", 0.0, SEA_TOP, 0.0, side=s)
        rig("iw_needle", s * ROSE[0], SHORE + 1.5, ROSE[1])
        rig("iw_press", s * 90.5, SHORE, -79.5, side=s)
        rig("iw_table", s * 82.0, TERRACE + 2.3, 46.0, c_p=[0.0, 0.0, 0.0])
        rig("iw_survey", s * 88.8, TERRACE + 10.0, 41.6, side=s, staff_p=[s * 73.0, TERRACE, 35.6])
        rig("iw_painters", s * 17.0, HIGH, 49.0, side=s)
        rig("iw_mill", s * 18.4, TOP + 9.6, 25.7, side=s)
        rig("iw_sugar", 0.0, SEA_TOP, RING[1], pts=[[s * 9.4, 0.0], [s * 14.4, 0.0], [0.0, s * 9.4], [0.0, s * 14.4]])
        # ink running off the blot into the folds
        ways = []
        for k in range(9):
            z = -100.0 + k * 6.2
            y = ground_at(d, 35.6, z)
            if y > 5.0:
                ways.append([s * 36.0, round(y - 0.1, 2), SEA_TOP, round(z + 76.0, 2), s])
        rig("iw_drips", 0.0, 0.0, -76.0, ways=ways)
        # what is on the walls downstairs
        n, e = math.pi, -s * math.pi / 2.0
        for what, x, y, z, yaw, more in (
                ("duel", s * 13.0, BLANK + 0.9, -12.04, n, {"s": 1.05}), ("horse", s * 18.0, BLANK + 0.8, -29.96, 0.0, {"len": 24.0}),
                ("ship", s * 19.0, BLANK + 1.0, 29.96, n, {"len": 26.0, "s": 1.1}), ("fish", s * 33.86, BLANK + 6.0, 0.0, e, {"len": 18.0, "s": 1.1}),
                ("clock" if s > 0 else "sun", s * 9.0, BLANK + 7.4, -9.96, 0.0, {"s": 1.0}),
                ("door" if s > 0 else "plank", s * 9.0, BLANK + 0.1, 9.96, n, {"len": 9.0})):
            rig("iw_doodles", x, y, z, yaw=yaw, what=what, seed=int(3 + s * 2), **more)
        rig("iw_chalk", s * 13.92, BLANK + 0.9, -76.0, yaw=e, what="crew", seed=int(3 + s))
        rig("iw_chalk", s * 9.2, BLANK + (1.2 if s > 0 else 2.0), -62.1, yaw=n, what="hand" if s > 0 else "stars", seed=4)
        rig("iw_doodles", s * 3.86, BLANK + 0.3, -41.6, yaw=e, what="mop" if s > 0 else "run", len=9.0, seed=6, s=0.84)
    # what lives in the ink, as far as anybody has seen of it
    eyes = []
    for s in (1.0, -1.0):
        e = -s * math.pi / 2.0
        eyes += [[s * 3.94, 7.6, -57.0, e, 1.0], [s * 3.94, 3.6, -52.4 - s, e, 0.7], [s * 13.9, 9.6, -69.0 - 2 * s, e, 1.3],
                 [s * 13.9, 7.4, -86.6 + s, e, 0.9], [s * 3.94, 6.6, -97.0 + s, e, 1.0], [s * 7.0, 9.4, -89.9, 0.0, 1.1]]
        # and on the outside of it: wherever it goes up like a wall
        for z, size in ((-89.0, 1.2), (-81.0, 1.5), (-61.0, 1.1), (-98.0, 1.0)):
            x = 35.5
            while x > 6.0:
                foot = ground_at(d, s * (x + 0.3), z)
                if ground_at(d, s * (x - 0.3), z) - foot > 4.0:
                    eyes.append([round(s * (x + 0.06), 2), foot + 2.6, z, s * math.pi / 2.0, size])
                    break
                x -= 0.5
    rig("iw_eyes", 0.0, 0.0, -76.0, pts=[[x, y, round(z + 76.0, 2), round(yaw, 3), k] for x, y, z, yaw, k in eyes])
    rig("iw_inkfall", 0.0, 0.0, -76.0, top=17.0, low=BLANK + 0.72, lake=22.0)
    rig("iw_embers", 102.0, 0.0, -108.0, pts=[[round(q[0] - 102.0, 2), q[4], round(q[1] + 108.0, 2)] for q in spots])
    rig("iw_moth", -102.0, 0.0, -108.0, pts=[[round(102.0 - q[0], 2), q[4], round(q[1] + 108.0, 2)] for q in spots])


def _meta(d: Draw) -> None:
    b = d.b
    for x, z, name in ((-SHIP_X, 0.0, "the Scarlet Queen"), (SHIP_X, 0.0, "the Blue Marlin"), (0.0, -8.0, "the title"),
                       (0.0, -76.0, "Mount Blot"), (0.0, 86.0, "the Coffee-Ring Lagoon"), (0.0, 111.0, "the scale bar")):
        b.landmark(x, z, name)
    for sx in (1.0, -1.0):
        for x, z, name in ((86.0, -80.0, "Hatching Hills"), (72.0, -36.0, "the Watercolour Jungle"),
                           (97.0, -33.0, "the paint box"), (70.0, 0.0, "the tape tower"), (84.0, 45.0, "the Surveyor's house"),
                           (84.0, 76.0, "the pencil flats"), (96.0, 97.0, "the inset map"), (46.0, 0.0, "the fold")):
            b.landmark(sx * x, z, name)
    b.camera(0.0, 96.0, 170.0, 0.0, 4.0, -6.0)
    b.camera(132.0, 40.0, 70.0, 0.0, 8.0, -24.0)
    b.camera(60.0, 24.0, 40.0, 4.0, 16.0, -40.0)
    b.camera(-104.0, 12.0, 14.0, -60.0, 10.0, -40.0)
    b.extra.update({"twist": "quill", "quill_every": [40.0, 52.0], "quill_for": 27.0, "warn": 6.0, "accent": "#ef7d62",
                    "twist_line": "the quill is coming down"})


def build(b: ArenaArea) -> None:
    isle = Isle(b, random.Random(0x1D0E))
    pen = Pen(b)
    d = Draw(isle, pen)
    _sheet(d)
    _border(d)
    _land(d)
    _blank_spaces(d)
    _title(d)
    _gallery(d)
    _soak(d)
    _folds(d)
    _tape(d)
    _tower(d)
    _scale_bar(d)
    _press(d)
    _paint_box(d)
    _jungle(d)
    _rose(d)
    _house(d)
    _drafting(d)
    _inset(d)
    _corners(d)
    _lagoon(d)
    _square(d)
    _symbols(d)
    _outline(d)
    _pins(d)
    _crumbs(d)
    _labels(d)
    _spans(d)
    _hachures(d)
    pen.dry()
    _desk(d)
    _treasure(d)
    _life(d)
    galleon(isle, "red", 0.0)
    galleon(isle, "blue", 0.0)
    _meta(d)
