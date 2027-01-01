"""Polar Night Line -- the winter railway across a frozen sea, nine weeks
from the next sunrise: a sky full of northern lights over an arctic port, a
whaler frozen upright in the ice with the line cut clean through her hull,
three ice spires joined by rope bridges, an iceberg the wind has carved into
an arch, an ice hotel where the lines cross, a glacier with a cathedral in
it, a beach that is waiting for March -- and under all of it a blue world of
caves with the seals looking in.

Layout (north is -z; the lines run west to east)::

    z -250  the mountains, the snowplough on its ledge
            SOLVIK (lane a)   THE PATIENCE     the ice works    RADAR HILL     THE SEED VAULT (lane b's end)
             \\ the harbour    | (through her    \\  thin ice      snow shed   |  (lane b)
             lighthouse hill  | hull)            \\             /             |
    z    0   the dog yard   THE SISTERS -- the     -X- HOTEL ZERO   THE GLACIER  the crevasse   MARCH BEACH,
             the toboggans   (rope bridges)       /             \\             |                 the tin sun
             / the bay        | (through)        /  thin ice      bath street |  (lane a)
            SIIDA (lane b)   THE BLUE ARCH     the airfield     the curling    THE HOT SPRINGS (lane a's end)
    z +250  the tents, the reindeer      the ice edge, the bear, the open lead; the icebreaker on the horizon

    up:     the Patience's decks -> her tops -> the Sisters' ledges -> the Arch's crest (rope bridges all the way)
    under:  her hold -> the Ballroom -> the seal gallery -> the Ice Bar, right under the diamond -> the
            glacier's cathedral -> the crevasse floor

The twist (``thinice``): three stretches of each line run over clear, thin
ice (black and yellow flags either side).  It counts heads: every body near
a cart on it, of either company, is a load on it.  Two are nothing, three
crack it, four or more put the cart through in a few seconds -- the ice
opens under it, it has to be winched out, and everybody round it gets a cold
bath.  Planks from the sledges make a piece of it bear a crowd for a while.
"""
from __future__ import annotations

import functools
import math
import random
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

from ..kit import (WARM, WOOD, WOOD_DARK, WOOD_LIGHT, ArenaArea, building, carve, flight, gable, ground, holed_wall,
                   plate, rect, sign_decal, slab, threshold, wall_sign)
from . import common, rails, scenery
from .land import Land, cumulative, cut_at, densify, lay_graded, nearest_on, world_lane
from .newlines import blocked_by, levers_at, rim, smooth, start_yard, terminus
from .rails import RAIL_TOP, SLEEPER_TOP, fillet, mirror, stair, telegraph

Rect = Tuple[float, float, float, float]

HALF = (400.0, 250.0)
SKY = {"top": "#0d1556", "horizon": "#1f7f86", "sun": [-0.42, 0.62, 0.42], "clouds": 0.0, "tint": "#9fc4ff"}
AMBIENT = "#b8d0ff"
GROUND = "#a9bdf0"
FOG = 1000.0

# --------------------------------------------------------------- palette
SNOW = "#d8f0ff"
SNOW_SHADE = "#c3e2fd"
SNOW_BLUE = "#a9d0fa"
SNOW_GREEN = "#bdf3f3"      # snow with the northern lights on it
SNOW_LILAC = "#cfdcff"
SNOW_WARM = "#f6ead8"       # ... and with a window's light on it
ICE_PALE = "#a9e2fb"
ICE_MID = "#6cc0f4"
ICE_BLUE = "#3f94e6"
ICE_DEEP = "#2667c4"
ICE_DARK = "#1a479c"
ABYSS = "#14357f"
CLEAR = "#8fe6ff"           # the thin ice: clear as glass
SEAM = "#5cc0f6"            # the refrozen leads between the floes
ROCK = "#5d70b4"
ROCK_DARK = "#4a5a9c"
ROCK_LIGHT = "#7e90cc"
TIMBER = "#8a5a3a"
TIMBER_DARK = "#5a3a2a"
TIMBER_LIGHT = "#b8845a"
DECK = "#c4976a"
TAR = "#352b3c"
RED = "#d8302a"
BLUE = "#2a66d8"
OCHRE = "#f2a92a"
TEAL = "#17a396"
PINK = "#f478a8"
GRASS = "#6fbf5a"
CREAM = "#fbf0d6"
WHITE = "#f8f9ff"
INK = "#1c1e38"
GOLD = "#ffc53a"
IRON = "#525a7c"
STEEL = "#98a2c8"
SAND = "#f2dba0"
SAND_DARK = "#e2c684"
# (a lamp's colour as the engine shows it is a quarter brighter than it is
# written here: neon is drawn at one and a quarter times itself)
LAMP = "#e0a048"
WINDOW = "#d99a4a"
GLOW = "#58b8d8"            # ice with a light in it
GLOW_DEEP = "#3a86d8"
GLOW_GREEN = "#38c890"
GLOW_PINK = "#d868b0"
VIOLET = "#8a5ae0"

CELL = 5.0
ICE = 3.0                   # the sea ice in the channels: everything is measured from it
FLOE = 4.5                  # the floes stand a step above it
QUAY = 6.0
TOWN = 5.0                  # the hotel's packed snow
END_Y = 13.0                # the east shore, where both lines end
CAVE = -13.0                # the floor under the ice
ROOF = -1.0                 # and its ceiling
PANE = 0.16                 # the clear ice stands this much proud of ICE
SLUSH = 1.9                 # how far down somebody goes when it breaks (a step)

# ----------------------------------------------------------------- lanes
SLOPE = 150.0 / 168.0       # the diagonal through the diamond
WAY = [(-372.0, -150.0), (-168.0, -150.0), (104.0 / SLOPE, 104.0), (272.0, 104.0), (324.0, 150.0), (372.0, 150.0)]
PROFILE_X = [(-400.0, QUAY), (-320.0, QUAY), (-292.0, ICE), (-62.0, ICE), (-38.0, TOWN), (38.0, TOWN), (56.0, ICE),
             (122.0, ICE), (236.0, END_Y), (400.0, END_Y)]


def _profile(x: float) -> float:
    for (x0, y0), (x1, y1) in zip(PROFILE_X, PROFILE_X[1:]):
        if x <= x1:
            k = 0.0 if x1 <= x0 else max(0.0, (x - x0) / (x1 - x0))
            return y0 + (y1 - y0) * k
    return PROFILE_X[-1][1]


LANE_A = [(round(x, 4), round(z, 4)) for x, z in densify(fillet(WAY, radius=62.0, step=4.0), 6.0)]
YS = [round(_profile(x), 3) for x, _z in LANE_A]
LANE_B = mirror(LANE_A)
LANES = (LANE_A, LANE_B)
LANE_OF = {"a": LANE_A, "b": LANE_B}
TOTAL = rails.length(LANE_A)

# ----------------------------------------------------------- the thin ice
# each stretch of a lane, by the x it runs between (the lanes are mirror
# images, so the same three do for both): its name for each lane
THIN = [((-287.0, -238.0), "Harbour Ice", "Tent Bay"),
        ((-138.0, -88.0), "Patience Sound", "Seal Sound"),
        ((62.0, 104.0), "Meltwater Reach", "Glacier Foot")]
THIN_HALF = 12.6            # the clear ice reaches this far either side of a line
BREAK_HALF = 9.6            # ... and opens this far when it goes
PIECE = 8.2                 # the length of line one piece of it carries

# ------------------------------------------------------------ the places
SHIP_X = -205.0
SHIP = rect(-221.0, -189.0, -207.0, -93.0)
SHIP_DECK = 19.0
QUARTER = 28.5
CUT = 9.0                   # half the width of the hole the line runs through her by
SISTER_Z = (-60.0, 0.0, 60.0)
LEDGE = 34.0                # the high road along the Sisters
ARCH = rect(-230.0, -180.0, 95.0, 215.0)
HALL = rect(-32.0, 32.0, -108.0, -50.0)
GLACIER = rect(95.0, 245.0, -85.0, 85.0)
CREVASSE = rect(245.0, 265.0, -130.0, 130.0)
CREV_Y = -7.0
SEA = rect(-150.0, 150.0, 215.0, 250.0)
WATER = 1.2
DROWN_Y = -17.5
LIGHT = (-352.0, 0.0)
RADAR = (196.0, -188.0)
RADAR_Y = 28.0
BAR = rect(-45.0, 45.0, -25.0, 25.0)
RUNWAY = rect(-118.0, 118.0, 166.0, 190.0)

DEPOTS = (("a", 0.243, 1.0, "PATIENCE HALT", 1, RED),
          ("a", 0.42, -1.0, "NORTH GATE", 2, RED),
          ("a", 0.748, -1.0, "BATH STREET", 3, RED),
          ("b", 0.243, -1.0, "ARCH HALT", 1, BLUE),
          ("b", 0.42, 1.0, "SOUTH GATE", 2, BLUE),
          ("b", 0.748, 1.0, "SNOW SHED", 3, BLUE))
LEVER_SPOTS = {"a": ((0.206, 1.0), (0.80, 1.0)), "b": ((0.206, -1.0), (0.80, -1.0))}
COAL = ((-256.0, -118.0), (-256.0, 118.0), (112.0, -128.0), (112.0, 128.0))

KEEP: List[Rect] = []
BASES: Dict[Any, float] = {}
RIGS: Dict[str, Any] = {}
LAND: Dict[str, Land] = {}
PADS: Dict[str, float] = {}


# ================================================================= helpers
def _keep(area: Rect) -> None:
    KEEP.append(area)


@functools.lru_cache(maxsize=60000)
def _off(x: float, z: float) -> float:
    """How far (x, z) is from the nearer line."""
    return min(nearest_on(LANE_A, YS, x, z)[0], nearest_on(LANE_B, YS, x, z)[0])


def _dist_at(x: float) -> float:
    """How far along lane a (and b) the line crosses ``x``."""
    d = 0.0
    for (x0, z0), (x1, z1) in zip(LANE_A, LANE_A[1:]):
        seg = math.hypot(x1 - x0, z1 - z0)
        if x <= x1:
            return d + seg * (0.0 if x1 <= x0 else max(0.0, (x - x0) / (x1 - x0)))
        d += seg
    return d


def _stretches() -> Dict[str, List[Dict[str, Any]]]:
    out: Dict[str, List[Dict[str, Any]]] = {"a": [], "b": []}
    for (x0, x1), name_a, name_b in THIN:
        d0, d1 = round(_dist_at(x0), 2), round(_dist_at(x1), 2)
        out["a"].append({"d0": d0, "d1": d1, "name": name_a})
        out["b"].append({"d0": d0, "d1": d1, "name": name_b})
    return out


@functools.lru_cache(maxsize=60000)
def _thin(x: float, z: float, pad: float = 0.0) -> bool:
    """Is this cell clear, thin ice?"""
    for (x0, x1), _a, _b in THIN:
        if x0 - pad < x < x1 + pad and _off(x, z) < THIN_HALF + pad:
            return True
    return False


def _hash(*n: float) -> float:
    s = 0.0
    for k, v in enumerate(n):
        s += v * (127.1, 311.7, 74.7, 53.9)[k % 4]
    s = math.sin(s) * 43758.5453
    return s - math.floor(s)


def _in(area: Rect, x: float, z: float, pad: float = 0.0) -> bool:
    return area[0] - pad <= x <= area[1] + pad and area[2] - pad <= z <= area[3] + pad


# ============================================================== blocky ice
class Vox:
    """Ice (or rock) in blocks: a patch of square cells, each a stack of
    solid spans, so a berg can have a tunnel through it and a cave a roof.
    Built as boxes, runs of like cells merged into one; the faces of a tall
    piece are banded in the colours ``paint`` gives each height."""

    def __init__(self, cell: float = CELL):
        self.cell = float(cell)
        self.col: Dict[Tuple[int, int], List[Tuple[float, float]]] = {}

    def index(self, x: float, z: float) -> Tuple[int, int]:
        return int(math.floor(x / self.cell)), int(math.floor(z / self.cell))

    def cells(self, area: Rect) -> Iterable[Tuple[int, int, float, float]]:
        c = self.cell
        for i in range(int(round(area[0] / c)), int(round(area[1] / c))):
            for j in range(int(round(area[2] / c)), int(round(area[3] / c))):
                yield i, j, (i + 0.5) * c, (j + 0.5) * c

    def fill(self, area: Rect, y0: Any, y1: Any, where: Optional[Callable[[float, float], bool]] = None) -> None:
        """Solid from ``y0`` to ``y1`` (numbers, or functions of (x, z)
        that may return None to leave a cell alone)."""
        for i, j, x, z in self.cells(area):
            if where is not None and not where(x, z):
                continue
            a = y0(x, z) if callable(y0) else y0
            c = y1(x, z) if callable(y1) else y1
            if a is None or c is None or c - a < 1e-6:
                continue
            spans = self.col.get((i, j), []) + [(a, c)]
            spans.sort()
            out = [spans[0]]
            for s in spans[1:]:
                if s[0] <= out[-1][1] + 1e-6:
                    out[-1] = (out[-1][0], max(out[-1][1], s[1]))
                else:
                    out.append(s)
            self.col[(i, j)] = out

    def cut(self, area: Rect, y0: Any, y1: Any, where: Optional[Callable[[float, float], bool]] = None) -> None:
        for i, j, x, z in self.cells(area):
            if (i, j) not in self.col or (where is not None and not where(x, z)):
                continue
            a = y0(x, z) if callable(y0) else y0
            c = y1(x, z) if callable(y1) else y1
            if a is None or c is None or c - a < 1e-6:
                continue
            out = []
            for s0, s1 in self.col[(i, j)]:
                if s1 <= a or s0 >= c:
                    out.append((s0, s1))
                    continue
                if s0 < a - 1e-6:
                    out.append((s0, a))
                if s1 > c + 1e-6:
                    out.append((c, s1))
            self.col[(i, j)] = out

    def level(self, area: Rect, y: Any, where: Optional[Callable[[float, float], bool]] = None) -> None:
        """Make the top of every column in ``area`` exactly ``y`` (cut down
        to it or filled up to it): a path, a ledge, a landing."""
        for i, j, x, z in self.cells(area):
            if (i, j) not in self.col or not self.col[(i, j)] or (where is not None and not where(x, z)):
                continue
            c = y(x, z) if callable(y) else y
            if c is None:
                continue
            spans = [(s0, min(s1, c)) for s0, s1 in self.col[(i, j)] if s0 < c - 1e-6]
            if not spans:
                spans = [(self.col[(i, j)][0][0], c)]
            spans[-1] = (spans[-1][0], c)
            self.col[(i, j)] = spans

    def top(self, x: float, z: float) -> Optional[float]:
        spans = self.col.get(self.index(x, z))
        return spans[-1][1] if spans else None

    def solid(self, key: Tuple[int, int], a: float, c: float) -> bool:
        return any(s0 <= a + 1e-6 and s1 >= c - 1e-6 for s0, s1 in self.col.get(key, ()))

    def build(self, b: ArenaArea, paint: Callable[..., Any], bands: Sequence[float] = (), cap: float = 1.0,
              cap_colour: Any = None, studs: bool = True, core_colour: str = ICE_BLUE,
              floor_colour: Any = None) -> int:
        """``paint(x, z, y0, y1)`` gives a piece its colour (or a (colour,
        options) pair); ``bands`` are the heights the colour may change at;
        the top ``cap`` of every column open to the sky is ``cap_colour``
        (a colour or a function of (x, z, top)), and the floor of a cave
        ``floor_colour``."""
        core = "core"
        pieces: Dict[Any, set] = {}
        c = self.cell
        for (i, j), spans in self.col.items():
            x, z = (i + 0.5) * c, (j + 0.5) * c
            for n, (s0, s1) in enumerate(spans):
                cuts = [s0] + [q for q in bands if s0 + 1e-6 < q < s1 - 1e-6]
                roofed = n < len(spans) - 1
                lid = floor_colour if roofed else cap_colour
                capped = lid is not None
                if capped and s1 - s0 > cap + 0.2:
                    cuts = [q for q in cuts if q < s1 - cap - 1e-6 or q == s0] + [s1 - cap]
                cuts.append(s1)
                run: Optional[List[float]] = None
                for m, (y0, y1) in enumerate(zip(cuts, cuts[1:])):
                    last = m == len(cuts) - 2
                    hidden = not last and all(self.solid(q, y0, y1) for q in
                                              ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)))
                    if hidden:
                        run = [run[0], y1] if run else [y0, y1]
                        continue
                    if run:
                        pieces.setdefault((run[0], run[1], core), set()).add((i, j))
                        run = None
                    if last and capped:
                        colour = lid(x, z, s1) if callable(lid) else lid
                    else:
                        colour = paint(x, z, y0, y1)
                    pieces.setdefault((y0, y1, colour if isinstance(colour, str) else
                                       (colour[0], tuple(sorted(colour[1].items()))), last), set()).add((i, j))
                if run:
                    pieces.setdefault((run[0], run[1], core), set()).add((i, j))
        count = 0
        for key in sorted(pieces, key=repr):
            cells = pieces[key]
            y0, y1 = key[0], key[1]
            options: Dict[str, Any] = {}
            colour = key[2]
            if colour == core:
                colour = core_colour
            elif not isinstance(colour, str):
                colour, options = colour[0], dict(colour[1])
            if len(key) > 3 and key[3] and studs and "studs" not in options:
                options["studs"] = True
            for i0, i1, j0, j1 in _merge(cells):
                b.box([(i0 + i1 + 1) * c / 2.0, (y0 + y1) / 2.0, (j0 + j1 + 1) * c / 2.0],
                      [(i1 - i0 + 1) * c, y1 - y0, (j1 - j0 + 1) * c], colour, **options)
                count += 1
        return count


def _merge(cells: Iterable[Tuple[int, int]]) -> List[Tuple[int, int, int, int]]:
    """Greedy rectangles over a set of (i, j) cells, tried along x and along
    z: whichever comes out in fewer pieces."""
    def sweep(flip: bool) -> List[Tuple[int, int, int, int]]:
        left = {(j, i) for i, j in cells} if flip else set(cells)
        out = []
        for i, j in sorted(left, key=lambda q: (q[1], q[0])):
            if (i, j) not in left:
                continue
            i1 = i
            while (i1 + 1, j) in left:
                i1 += 1
            j1 = j
            while all((k, j1 + 1) in left for k in range(i, i1 + 1)):
                j1 += 1
            for k in range(i, i1 + 1):
                for m in range(j, j1 + 1):
                    left.discard((k, m))
            out.append((j, j1, i, i1) if flip else (i, i1, j, j1))
        return out
    one, two = sweep(False), sweep(True)
    return one if len(one) <= len(two) else two


# =============================================================== the props
def _level_round(x: float, z: float, y: float, r: float) -> float:
    """The widest round of up to ``r`` about (x, z) that lies all on ground
    at ``y``: on the land, or on a cave's floor.  (On anything else -- a
    deck, a roof -- ``r`` as it is.)"""
    land = LAND.get("land")
    if y < -5.0:
        def at(px: float, pz: float) -> float:
            cave = _cave(math.floor(px / CELL) * CELL + CELL / 2.0, math.floor(pz / CELL) * CELL + CELL / 2.0)
            return cave[0] if cave else 99.0
    elif land is not None:
        at = land.height
    else:
        return r
    if abs(at(x, z) - y) > 0.3:
        return r
    while r > 2.6:
        if all(abs(at(x + math.sin(k * math.tau / 16.0) * q, z + math.cos(k * math.tau / 16.0) * q) - y) < 0.3
               for k in range(16) for q in (r, r * 0.6)):
            break
        r -= 0.5
    return r


def _pool(b: ArenaArea, x: float, z: float, y: float, r: float, kind: str = "warm") -> None:
    """The light a lamp throws on the snow: a soft round of colour lying on
    level ground (no wider than the ground there is level)."""
    r = _level_round(x, z, y, r)
    part = b.cyl([x, y + 0.035, z], [r * 2.0, 0.03, r * 2.0], "#ffffff", collide=False, material="neon", alpha=-1.0,
                 decal="pn_pool_" + kind)
    part["dw"] = 1


def _lamp(b: ArenaArea, x: float, z: float, y: float, h: float = 9.0, pool: float = 9.0, colour: str = LAMP,
          kind: str = "warm") -> None:
    """A harbour lamp: a tarred post, an iron hood with snow on it, the lit
    glass under it and its light on the snow."""
    b.box([x, y + h / 2.0, z], [0.7, h, 0.7], TAR)
    b.box([x, y + 0.4, z], [1.5, 0.8, 1.5], SNOW)
    b.box([x, y + h + 0.6, z], [1.5, 1.2, 1.5], colour, material="neon", collide=False)
    b.box([x, y + h + 1.4, z], [2.2, 0.4, 2.2], IRON, collide=False)
    b.box([x, y + h + 1.75, z], [1.8, 0.3, 1.8], SNOW, collide=False)
    if pool > 0:
        _pool(b, x, z, y, pool, kind)
    _keep(rect(x - 1.5, x + 1.5, z - 1.5, z + 1.5))


def _hung(b: ArenaArea, x: float, y: float, z: float, colour: str = LAMP) -> None:
    """A lantern hung from what is above it: ``y`` is the underside."""
    b.box([x, y - 0.4, z], [0.14, 0.8, 0.14], TAR, collide=False)
    b.box([x, y - 0.95, z], [1.3, 0.3, 1.3], IRON, collide=False)
    b.box([x, y - 1.75, z], [1.0, 1.3, 1.0], colour, material="neon", collide=False)
    b.box([x, y - 2.5, z], [1.2, 0.2, 1.2], IRON, collide=False)


TURN = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}
OUT = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}


def _panel(b: ArenaArea, x: float, y: float, z: float, w: float, h: float, decal: str, facing: str,
           colour: str = "#ffffff", neon: bool = False, thick: float = 0.3, solid: bool = False) -> None:
    """A flat thing on a wall: ``x, z`` is on the wall's face."""
    ox, oz = OUT[facing]
    b.box([x + ox * thick / 2.0, y, z + oz * thick / 2.0], [w, h, thick], colour, r=[0.0, TURN[facing], 0.0],
          decal=decal, collide=solid, material="neon" if neon else "")


def _window(b: ArenaArea, x: float, y: float, z: float, facing: str, k: int = 0, w: float = 3.6, h: float = 4.2) -> None:
    """A lit window in its white frame, somebody's life in it, snow on the
    sill."""
    ox, oz = OUT[facing]
    _panel(b, x, y, z, w, h, "pn_win%d" % (k % 4), facing, "#c8a878", neon=True, thick=0.24)
    sx, sz = (w + 0.6, 0.7) if oz else (0.7, w + 0.6)
    b.box([x + ox * 0.35, y - h / 2.0 - 0.2, z + oz * 0.35], [sx, 0.4, sz], WHITE, collide=False)


def _sign(b: ArenaArea, x: float, y: float, z: float, w: float, h: float, text: str, facing: str, bg: str = CREAM,
          fg: str = INK) -> None:
    ox, oz = OUT[facing]
    wall_sign(b, x + ox * 0.35, y, z + oz * 0.35, w, h, sign_decal(text, bg, fg, w / h), facing, bg)


def _board(b: ArenaArea, x: float, z: float, y: float, w: float, h: float, text: str, facing: str, bg: str = CREAM,
           fg: str = INK, up: float = 5.0) -> None:
    """A notice on two posts, its board from ``up`` over the ground."""
    ox, oz = OUT[facing]
    for s in (-1.0, 1.0):
        dx, dz = (s * (w / 2.0 - 0.5), 0.0) if oz else (0.0, s * (w / 2.0 - 0.5))
        b.box([x + dx, y + (up + h) / 2.0, z + dz], [0.6, up + h, 0.6], TAR)
    b.box([x + ox * 0.5, y + up + h / 2.0, z + oz * 0.5], [w, h, 0.4], bg, r=[0.0, TURN[facing], 0.0],
          decal=sign_decal(text, bg, fg, w / h))
    _keep(rect(x - w / 2.0 - 1.0, x + w / 2.0 + 1.0, z - 1.5, z + 1.5) if oz else
          rect(x - 1.5, x + 1.5, z - w / 2.0 - 1.0, z + w / 2.0 + 1.0))


def _snowy(b: ArenaArea, area: Rect, y: float, colour: str, along: str = "x", tiers: int = 4, rise: float = 1.6,
           over: float = 1.2, snow: str = SNOW) -> float:
    """A steep roof in steps with the snow lying on it, eaves and all: the
    boards show at every step's edge.  Returns the ridge's height."""
    x0, x1, z0, z1 = area[0] - over, area[1] + over, area[2] - over, area[3] + over
    half = ((z1 - z0) if along == "x" else (x1 - x0)) / 2.0
    for i in range(tiers):
        inset = half * i / (tiers + 0.35)
        nxt = half * (i + 1) / (tiers + 0.35)
        top = y + rise * (i + 1)
        if along == "x":
            slab(b, rect(x0, x1, z0 + inset, z1 - inset), top - 0.45, rise - 0.45, colour)
            for a, c in (((z0 + inset - 0.12), z0 + nxt), (z1 - nxt, (z1 - inset + 0.12))):
                slab(b, rect(x0 + 0.25, x1 - 0.25, a, c), top, 0.45, snow, studs=True)
            slab(b, rect(x0 + 0.25, x1 - 0.25, z0 + nxt, z1 - nxt), top, 0.45, snow)
        else:
            slab(b, rect(x0 + inset, x1 - inset, z0, z1), top - 0.45, rise - 0.45, colour)
            for a, c in (((x0 + inset - 0.12), x0 + nxt), (x1 - nxt, (x1 - inset + 0.12))):
                slab(b, rect(a, c, z0 + 0.25, z1 - 0.25), top, 0.45, snow, studs=True)
            slab(b, rect(x0 + nxt, x1 - nxt, z0 + 0.25, z1 - 0.25), top, 0.45, snow)
    return y + rise * tiers


def _chimney(b: ArenaArea, x: float, z: float, y0: float, y1: float, colour: str = "#8a3a30", smoke: float = 1.0) -> None:
    b.box([x, (y0 + y1) / 2.0, z], [2.2, y1 - y0, 2.2], colour)
    b.box([x, y1 + 0.2, z], [2.7, 0.4, 2.7], SNOW, collide=False)
    b.box([x, y1 + 0.7, z], [1.4, 0.6, 1.4], TAR, collide=False)
    if smoke:
        RIGS["smoke"].append((x, y1 + 1.2, z, smoke))


def _house(b: ArenaArea, area: Rect, y: float, h: float, wall: str, roof: str, facing: str, *, enter: bool = False,
           door_w: float = 5.0, sign: str = "", sign_bg: str = CREAM, sign_fg: str = INK, along: str = "",
           tiers: int = 4, windows: int = 2, side_windows: int = 1, chimney: bool = True, seed: int = 0,
           floor: str = "#9a6a44", trim: str = WHITE, back_door: bool = False) -> float:
    """A house of the port: board walls in one bright colour with white
    corner boards, lit windows, a steep roof under its snow, a door (one you
    can go in by, with ``enter``), the sign over it."""
    x0, x1, z0, z1 = area
    ox, oz = OUT[facing]
    front = {"z+": z1, "z-": z0, "x+": x1, "x-": x0}[facing]
    lo, hi = (x0, x1) if oz else (z0, z1)
    mid = (lo + hi) / 2.0
    along = along or ("x" if oz else "z")
    back = {"z-": "z+", "z+": "z-", "x-": "x+", "x+": "x-"}[facing]
    doors = {}
    if enter:
        doors[facing] = [(mid - door_w / 2.0, mid + door_w / 2.0, y + 8.4)]
        if back_door:
            doors[back] = [(mid - door_w / 2.0, mid + door_w / 2.0, y + 8.4)]
        building(b, area, y, h, wall, roof_colour=roof, floor_colour=floor, doors=doors, lights=LAMP, t=1.2,
                 roof_t=0.8, studs_roof=False)
        for side in doors:
            _sill(b, area, side, (mid - door_w / 2.0, mid + door_w / 2.0), y, floor, 1.2)
    else:
        b.box([(x0 + x1) / 2.0, y + h / 2.0, (z0 + z1) / 2.0], [x1 - x0, h, z1 - z0], wall)
        slab(b, area, y + h + 0.8, 0.8, roof)
    # the corner boards, and a plinth of dark stone
    for cx in (x0, x1):
        for cz in (z0, z1):
            b.box([cx, y + h / 2.0, cz], [0.7, h - 0.02, 0.7], trim, collide=False)
    ridge = _snowy(b, area, y + h + 0.8, roof, along, tiers)
    # the door
    px = (lambda u: (u, front)) if oz else (lambda u: (front, u))
    dx, dz = px(mid)
    if not enter:
        _panel(b, dx, y + 3.7, dz, 4.0, 7.4, "pn_door%d" % (seed % 2), facing, trim, thick=0.35, solid=True)
    else:
        for s in (-1.0, 1.0):
            jx, jz = px(mid + s * (door_w / 2.0 + 0.35))
            b.box([jx + ox * 0.15, y + 4.3, jz + oz * 0.15], [0.7, 8.6, 0.5] if oz else [0.5, 8.6, 0.7], trim)
        b.box([dx + ox * 0.15, y + 8.95, dz + oz * 0.15], [door_w + 1.4, 0.7, 0.5] if oz else [0.5, 0.7, door_w + 1.4],
              trim, collide=False)
    b.box([dx + ox * 1.6, y + 0.25, dz + oz * 1.6], [door_w + 1.6, 0.5, 3.2] if oz else [3.2, 0.5, door_w + 1.6],
          TIMBER_LIGHT)
    # windows either side of the door, and on the ends
    span = hi - lo
    n = max(0, windows // 2)
    for s in (-1.0, 1.0):
        for i in range(n):
            u = mid + s * (door_w / 2.0 + 1.6 + (span / 2.0 - door_w / 2.0 - 1.6) * (i + 0.5) / n)
            wx, wz = px(u)
            _window(b, wx, y + 4.8, wz, facing, seed + i + (2 if s > 0 else 0))
    sides = ("x-", "x+") if oz else ("z-", "z+")
    lo2, hi2 = (z0, z1) if oz else (x0, x1)
    for q, side in enumerate(sides):
        face = {"z+": z1, "z-": z0, "x+": x1, "x-": x0}[side]
        for i in range(side_windows):
            u = lo2 + (hi2 - lo2) * (i + 0.5) / side_windows
            wx, wz = (face, u) if oz else (u, face)
            _window(b, wx, y + 4.8, wz, side, seed + q + i + 1)
    if sign:
        w = min(span - 1.5, max(8.0, len(sign) * 1.15))
        _sign(b, dx, y + h - 0.6 if h > 10.6 else y + 10.0, dz, w, 1.7, sign, facing, sign_bg, sign_fg)
    if chimney:
        cx = x0 + (x1 - x0) * (0.24 if along == "x" else 0.5)
        cz = z0 + (z1 - z0) * (0.5 if along == "x" else 0.24)
        _chimney(b, cx, cz, y + h + 0.8, ridge + 2.6)
    _keep(rect(x0 - 2.0, x1 + 2.0, z0 - 2.0, z1 + 2.0))
    _keep(rect(dx - 4.0, dx + 4.0, min(dz, dz + oz * 7.0) - 1.0, max(dz, dz + oz * 7.0) + 1.0) if oz else
          rect(min(dx, dx + ox * 7.0) - 1.0, max(dx, dx + ox * 7.0) + 1.0, dz - 4.0, dz + 4.0))
    return ridge


def _sill(b: ArenaArea, area: Rect, side: str, span: Tuple[float, float], y: float, colour: str, t: float) -> None:
    """The floor carried through a doorway."""
    x0, x1, z0, z1 = area
    a, c = span
    r = {"z-": rect(a, c, z0, z0 + t), "z+": rect(a, c, z1 - t, z1), "x-": rect(x0, x0 + t, a, c),
         "x+": rect(x1 - t, x1, a, c)}[side]
    slab(b, r, y + 0.4, 0.4, colour)


def _shard(b: ArenaArea, x: float, z: float, y: float, w: float, h: float, yaw: float, tilt: float,
           colour: str = ICE_PALE, snow: bool = True) -> None:
    """A slab of sea ice thrown up on its edge: the leaning slab you see,
    and inside it an upright block you meet."""
    s, c = math.sin(yaw), math.cos(yaw)
    b.box([x + s * math.sin(tilt) * h * 0.5, y + math.cos(tilt) * h * 0.5 - 0.6, z + c * math.sin(tilt) * h * 0.5],
          [w, h, 1.6], colour, r=[tilt, yaw, 0.0], collide=False)
    core = min(w * 0.55, 3.4)
    b.box([x + s * math.sin(tilt) * h * 0.22, y + h * 0.3, z + c * math.sin(tilt) * h * 0.22], [core, h * 0.6, core],
          ICE_MID)
    if snow:
        b.box([x - s * 1.4, y + 0.5, z - c * 1.4], [w * 0.8, 1.0, 2.6], SNOW, r=[0.0, yaw, 0.0], collide=False)


def _rope_bridge(b: ArenaArea, axis: str, at: float, u0: float, u1: float, y0: float, y1: float, half: float = 3.0,
                 sag: float = 2.4, lights: bool = True) -> None:
    """A rope bridge along ``axis`` at ``at`` from ``u0`` (y0) to ``u1``
    (y1): planks in short level runs a small step apart, sagging in the
    middle, posts and ropes down both sides (ropes you cannot walk
    through), lanterns on the posts."""
    n = max(4, int(round(abs(u1 - u0) / 5.0)))
    step = (u1 - u0) / n

    def put(u: float, y: float, w: float, su: float, sy: float, sw: float, colour: str, **kw) -> None:
        if axis == "z":
            b.box([at + w, y, u], [sw, sy, su], colour, **kw)
        else:
            b.box([u, y, at + w], [su, sy, sw], colour, **kw)
    for i in range(n):
        f = (i + 0.5) / n
        y = y0 + (y1 - y0) * f - math.sin(math.pi * f) * sag
        y = round(y * 4.0) / 4.0
        u = u0 + step * (i + 0.5)
        put(u, y - 0.25, 0.0, abs(step), 0.5, half * 2.0, TIMBER if i % 2 else TIMBER_LIGHT)
        put(u, y + 0.02, 0.0, 0.5, 0.06, half * 2.0 - 0.2, TIMBER_DARK, collide=False)
        for s in (-1.0, 1.0):
            put(u, y + 1.7, s * (half - 0.14), abs(step), 3.4, 0.16, "#e8d8b0", alpha=0.26)
            put(u, y + 3.35, s * (half - 0.14), abs(step) + 0.02, 0.36, 0.36, "#d8c098", collide=False)
        if i:
            yb = y0 + (y1 - y0) * (i / float(n)) - math.sin(math.pi * i / n) * sag
            for s in (-1.0, 1.0):
                put(u0 + step * i, yb + 1.9, s * (half - 0.14), 0.44, 5.0, 0.44, TIMBER_DARK)
                if lights and (i + (1 if s > 0 else 0)) % 2 == 0:
                    put(u0 + step * i, yb + 4.9, s * (half - 0.14), 0.8, 1.0, 0.8, LAMP, material="neon", collide=False)


def _rail(b: ArenaArea, axis: str, at: float, a: float, c: float, y: float, h: float = 3.2, colour: str = TIMBER_DARK,
          every: float = 6.0, solid: bool = True) -> None:
    """A rail round a deck: posts, a top rail, a mid rail; solid."""
    n = max(1, int(round((c - a) / every)))

    def put(u: float, yy: float, su: float, sy: float, sw: float, col: str, collide: bool) -> None:
        if axis == "x":
            b.box([u, yy, at], [su, sy, sw], col, collide=collide)
        else:
            b.box([at, yy, u], [sw, sy, su], col, collide=collide)
    for i in range(n + 1):
        put(a + 0.25 + (c - a - 0.5) * i / n, y + h / 2.0, 0.5, h, 0.5, colour, solid)
    put((a + c) / 2.0, y + h - 0.2, c - a - 0.02, 0.4, 0.36, colour, solid)
    put((a + c) / 2.0, y + h * 0.5, c - a - 0.03, 0.3, 0.28, colour, solid)


def _crate(b: ArenaArea, x: float, z: float, y: float, s: float = 4.0, colour: str = TIMBER_LIGHT, snow: bool = True) -> None:
    b.box([x, y + s / 2.0, z], [s, s, s], colour)
    for d in (-1.0, 1.0):
        b.box([x + d * (s / 2.0 - 0.3), y + s / 2.0, z], [0.62, s + 0.04, s + 0.04], TIMBER_DARK, collide=False)
    if snow:
        b.box([x, y + s + 0.2, z], [s - 0.2, 0.4, s - 0.2], SNOW, collide=False)


def _drum(b: ArenaArea, x: float, z: float, y: float, colour: str = RED, h: float = 3.6) -> None:
    b.cyl([x, y + h / 2.0, z], [2.6, h, 2.6], colour)
    b.cyl([x, y + h * 0.35, z], [2.72, 0.24, 2.72], IRON, collide=False)
    b.cyl([x, y + h * 0.7, z], [2.72, 0.24, 2.72], IRON, collide=False)


def _side(path: Sequence[Tuple[float, float]], d: float, offset: float) -> Tuple[float, float, float]:
    """A point ``offset`` to the right of a lane at ``d`` along it, and the
    lane's heading there."""
    x, z, yaw = rails.at(path, d)
    return x + math.cos(yaw) * offset, z - math.sin(yaw) * offset, yaw


# ==================================================================== land
FLOE_SIZE = 47.0
RIDGES = [((-176.0, -34.0), (-150.0, -14.0), (-146.0, 10.0), (-172.0, 34.0)),     # the great ridge, west of the plain
          ((-86.0, -30.0), (-72.0, -8.0), (-74.0, 14.0), (-90.0, 32.0)),
          ((-128.0, -176.0), (-92.0, -204.0), (-54.0, -208.0)),
          ((-128.0, 146.0), (-140.0, 176.0), (-124.0, 204.0)),
          ((74.0, 126.0), (120.0, 146.0), (138.0, 172.0)),
          ((74.0, -124.0), (112.0, -152.0), (122.0, -178.0))]


@functools.lru_cache(maxsize=60000)
def _floe(x: float, z: float) -> Tuple[Tuple[int, int], Tuple[int, int], float, float, float]:
    """Which floe of the sea ice (x, z) is on, its nearest neighbour, how
    much further off that one's middle is (small: at the seam), and where on
    its own floe the spot is."""
    gi, gj = int(math.floor(x / FLOE_SIZE)), int(math.floor(z / FLOE_SIZE))
    best: List[Tuple[float, Tuple[int, int], float, float]] = []
    for i in range(gi - 1, gi + 2):
        for j in range(gj - 1, gj + 2):
            px = (i + 0.14 + 0.72 * _hash(i, j, 1.0)) * FLOE_SIZE
            pz = (j + 0.14 + 0.72 * _hash(i, j, 2.0)) * FLOE_SIZE
            best.append((math.hypot(x - px, z - pz), (i, j), x - px, z - pz))
    best.sort()
    return best[0][1], best[1][1], best[1][0] - best[0][0], best[0][2], best[0][3]


def _bump(x: float, z: float, cx: float, cz: float, rx: float, rz: float) -> float:
    return smooth(1.0 - math.hypot((x - cx) / rx, (z - cz) / rz))


def _seam(x: float, z: float) -> bool:
    """Is this in a refrozen lead between two floes?"""
    return _floe(x, z)[2] < 5.6


def _ridge(x: float, z: float) -> float:
    """How high the pressure ridges stand here, over the floes."""
    best = 0.0
    for k, pts in enumerate(RIDGES):
        for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
            dx, dz = x1 - x0, z1 - z0
            f = max(0.0, min(1.0, ((x - x0) * dx + (z - z0) * dz) / (dx * dx + dz * dz)))
            d = math.hypot(x0 + dx * f - x, z0 + dz * f - z)
            if d < 21.0:
                crest = 8.0 + 2.5 * math.sin((x + z) / 9.0 + k)
                best = max(best, crest * (1.0 - d / 21.0))
    return best


def _sea_ice(x: float, z: float) -> float:
    """The frozen sea: floes standing a step or two out of the blue ice that
    froze between them, each tipped a little one way or another."""
    me, _other, gap, dx, dz = _floe(x, z)
    r = _ridge(x, z)
    if gap < 5.6 and r < 2.0:
        return ICE
    k = _hash(me[0], me[1], 3.0)
    tip = (0.0, 1.5, 1.5, 3.0, 3.0)[int(_hash(me[0], me[1], 4.0) * 5.0)]
    along = (dx, -dx, dz, -dz)[int(_hash(me[0], me[1], 5.0) * 4.0)]
    return FLOE + (1.5 if k > 0.7 else 0.0) + tip * max(0.0, min(1.0, along / 38.0 + 0.45)) + r


def _height(x: float, z: float) -> float:
    az = abs(z)
    h = _sea_ice(x, z)
    swell = 1.3 * math.sin(x / 31.0 + z / 47.0 + 0.6) + 1.1 * math.sin(z / 23.0 - x / 41.0 + 1.9)
    # lighthouse hill in the west
    k = _bump(x, z, LIGHT[0] - 6.0, 0.0, 94.0, 100.0)
    h = max(h, ICE + 23.0 * k + swell * 0.5 * k)
    # the west shores: Solvik in the north, the herders' ground in the south
    if x < -225.0:
        k = smooth((-x - 232.0) / 26.0)
        if z < 0:
            h = max(h, ICE + (3.0 + 1.0 * swell) * k * smooth((-z - 163.0) / 8.0))
        else:
            h = max(h, ICE + (5.0 + 1.9 * swell) * k * smooth((z - 168.0) / 18.0))
            h += 5.0 * k * smooth((z - 205.0) / 40.0)
    # the mountains' feet all along the north
    zn = -226.0 if x < -150.0 else (-212.0 if x < 130.0 else -190.0)
    h = max(h, ICE + 13.0 * smooth((zn - z) / (250.0 + zn)) + swell)
    # the ground rises to the east shore
    if x > 108.0:
        rise = _profile(x) + (swell * 0.8 + 0.8) * smooth((x - 130.0) / 40.0)
        if z < 0:                                       # radar hill, and the vault's mountain
            rise = max(rise, _profile(x) + (RADAR_Y - _profile(RADAR[0])) * _bump(x, z, RADAR[0], RADAR[1], 80.0, 80.0))
            rise += 14.0 * smooth((-z - 178.0) / 60.0) * smooth((x - 262.0) / 30.0)
        else:                                           # the springs' slope across from it
            rise += 11.0 * smooth((z - (185.0 if x > 280.0 else 150.0)) / 62.0) * smooth((x - 120.0) / 40.0)
        h = max(h, rise)
    # down to the open lead in the south
    if z > 196.0 and SEA[0] - 14.0 < x < SEA[1] + 14.0:
        h = min(h, ICE + (0.0 if az > 206.0 else 1.0))
    return max(ICE, h)


def _pad(key: str, area: Rect, y: Optional[float], blend: float, land: Land) -> float:
    if y is None:
        cx, cz = (area[0] + area[1]) / 2.0, (area[2] + area[3]) / 2.0
        y = float(round(land.height(cx, cz)))
    land.flatten(area, y, blend)
    PADS[key] = y
    return y


def _land() -> Land:
    hx, hz = HALF
    land = Land(rect(-hx, hx, -hz, hz), cell=CELL, step=1.5)
    land.add(_height)
    # Solvik: the quay, the harbour's ice, the two streets up the hill
    land.flatten(rect(-400.0, -315.0, -205.0, -125.0), QUAY, 12.0)
    land.flatten(rect(-315.0, -235.0, -200.0, -140.0), ICE, 0.0)
    land.flatten(rect(-400.0, -235.0, -225.0, -205.0), 8.0, 0.0)
    land.flatten(rect(-315.0, -235.0, -205.0, -200.0), ICE, 0.0)
    land.flatten(rect(-400.0, -235.0, -250.0, -225.0), 16.0, 0.0)
    land.flatten(rect(-400.0, -315.0, 125.0, 185.0), QUAY, 12.0)
    land.flatten(rect(-225.0, -185.0, -210.0, -90.0), ICE, 4.0)                # the Patience's bed in the ice
    for k in range(8):                                                          # and the drift up her side
        land.flatten(rect(-225.0 - 5.0 * k, -220.0 - 5.0 * k, -190.0, -175.0), 18.0 - 2.0 * k, 0.0)
    for key, area, y, blend in _pads():
        _pad(key, area, y, blend, land)
    common.plan_depots(land, DEPOTS, LANE_OF, YS, BASES)
    common.plan_coal(land, COAL, BASES)
    for path in LANES:
        land.pin_path(path, YS, half=7.0, blend=9.0)
    for i, j, x, z in land.cells():
        if _thin(x, z):
            land.hole[j][i] = True
    land.cut(SEA)
    for area in CUTS:
        land.cut(area)

    def paint(x: float, z: float, h: float) -> Optional[str]:
        if _in(BEACH, x, z):
            k = math.sin(x / 9.0 + math.sin(z / 7.0)) * math.sin(z / 8.0 + 1.0)
            return SNOW if k > 0.66 else (SAND_DARK if k < -0.62 else SAND)
        if _off(x, z) < 7.0 and x < 122.0:
            return ICE_PALE
        if h <= ICE + 0.01 and x < 118.0:
            return SEAM
        if x < 112.0 and z > -212.0 and x > -232.0 and h < FLOE + 4.5:
            me = _floe(x, z)[0]
            return (None, None, SNOW_SHADE, SNOW_GREEN, None, SNOW_LILAC, SNOW_SHADE)[int(_hash(me[0], me[1], 6.0) * 7.0)]
        n = math.sin(x / 27.0 + math.sin(z / 19.0) * 1.5) * math.sin(z / 24.0 + math.sin(x / 33.0) * 1.4)
        if h > FLOE + 5.0 and x < 112.0 and x > -232.0 and z > -205.0:
            return ICE_PALE if n > 0.2 else None          # the ridges: bare ice on their crests
        return SNOW_SHADE if n > 0.6 else None

    land.colour(paint)
    return land


# =================================================================== tracks
def _tracks(b: ArenaArea) -> None:
    """The two lines: laid on the ground, but for the thin ice, where the
    sleepers are frozen into pieces of ice that come and go (``_panes``)."""
    spans = [(s["d0"], s["d1"]) for s in _stretches()["a"]]
    gap = [(_dist_at(244.0), _dist_at(266.0))]                       # (the crevasse: the rails run over on a deck)
    for lane, path in (("a", LANE_A), ("b", LANE_B)):
        start = len(b.parts)
        lay_graded(b, path, YS, ballast="#8f9fd6", sleeper="#6a4030", rail="#d8e0f8", skip=spans + gap, bare=spans, sleeper_every=4.2)
        if lane == "b":
            for part in b.parts[start:]:
                part["p"][1] = round(part["p"][1] + 0.006, 3)


def _panes(b: ArenaArea) -> None:
    """The thin ice.  A rim of clear ice that stays, and down the middle of
    it, under the line, pieces that are switched off when a cart goes
    through them (``ice_<lane>_<stretch>_<piece>``): the ice, and the rails
    and sleepers frozen into it.  A step below lies the slush bed they
    uncover."""
    c = CELL
    v = Vox()
    area = rect(-300.0, 110.0, -170.0, 170.0)
    top = ICE + PANE
    cells = [(i, j, x, z) for i, j, x, z in v.cells(area) if _thin(x, z)]
    rim = {(i, j) for i, j, x, z in cells if _off(x, z) >= BREAK_HALF}
    for i0, i1, j0, j1 in _merge(rim):
        b.box([(i0 + i1 + 1) * c / 2.0, top - 0.8, (j0 + j1 + 1) * c / 2.0],
              [(i1 - i0 + 1) * c, 1.6, (j1 - j0 + 1) * c], CLEAR, material="glass", alpha=0.36)
    bed = {(i, j) for i, j, x, z in cells if (i, j) not in rim}
    for i0, i1, j0, j1 in _merge(bed):
        b.box([(i0 + i1 + 1) * c / 2.0, top - SLUSH - 0.4, (j0 + j1 + 1) * c / 2.0],
              [(i1 - i0 + 1) * c, 0.8, (j1 - j0 + 1) * c], "#bfe6fb", material="glass", alpha=0.2)
    pieces: Dict[str, List[Dict[str, Any]]] = {"a": [], "b": []}
    for lane, path in (("a", LANE_A), ("b", LANE_B)):
        cum = cumulative(path)
        for k, s in enumerate(_stretches()[lane]):
            n = max(1, int(round((s["d1"] - s["d0"]) / PIECE)))
            size = (s["d1"] - s["d0"]) / n
            sets: List[set] = [set() for _ in range(n)]
            for i, j in bed:
                x, z = (i + 0.5) * c, (j + 0.5) * c
                if ((x < 0) == (z < 0)) != (lane == "a"):
                    continue                            # (the other line's)
                d = _along(path, cum, x, z)
                if s["d0"] - 5.0 <= d <= s["d1"] + 5.0:
                    sets[max(0, min(n - 1, int((d - s["d0"]) / size)))].add((i, j))
            for m in range(n):
                d0, d1 = s["d0"] + size * m, s["d0"] + size * (m + 1)
                with b.detached() as parts:
                    for i0, i1, j0, j1 in _merge(sets[m]):
                        b.box([(i0 + i1 + 1) * c / 2.0, top - SLUSH / 2.0, (j0 + j1 + 1) * c / 2.0],
                              [(i1 - i0 + 1) * c, SLUSH, (j1 - j0 + 1) * c], CLEAR, material="glass", alpha=0.3)
                    _frozen_track(b, path, d0, d1, 0.0 if lane == "a" else 0.006)
                key = "ice_%s_%d_%d" % (lane, k, m)
                b.dynamic(key, parts, on=True, group="ice")
                pieces[lane].append({"key": key, "s": k, "d0": round(d0, 2), "d1": round(d1, 2)})
    b.extra["thinice"]["pieces"] = pieces


def _along(path: Sequence[Tuple[float, float]], cum: Sequence[float], x: float, z: float) -> float:
    best, best_d = 0.0, 1e9
    for i in range(len(path) - 1):
        (ax, az), (bx, bz) = path[i], path[i + 1]
        dx, dz = bx - ax, bz - az
        seg = dx * dx + dz * dz
        f = 0.0 if seg <= 0 else max(0.0, min(1.0, ((x - ax) * dx + (z - az) * dz) / seg))
        d = math.hypot(ax + dx * f - x, az + dz * f - z)
        if d < best_d:
            best, best_d = cum[i] + f * math.sqrt(seg), d
    return best


def _frozen_track(b: ArenaArea, path: Sequence[Tuple[float, float]], d0: float, d1: float, rise: float) -> None:
    """The sleepers and rails of one piece of the ice, proud of it."""
    d = d0 + 1.6
    while d < d1 - 0.4:
        x, z, yaw = rails.at(path, d)
        square = abs(math.sin(2.0 * yaw)) < 1e-4
        if square:
            b.box([x, ICE + 0.24 + rise, z], [0.9, 0.14, 4.8], "#6a4030", collide=False)
        else:
            b.box([x, ICE + 0.24 + rise, z], [4.8, 0.14, 0.9], "#6a4030", r=[0.0, yaw, 0.0], collide=False)
        d += 4.1
    pts, _ys = cut_at(path, YS, [d0, d1])
    cum = cumulative(pts)
    for i in range(len(pts) - 1):
        mid = (cum[i] + cum[i + 1]) / 2.0
        if not (d0 <= mid <= d1) or cum[i + 1] - cum[i] < 0.05:
            continue
        (x0, z0), (x1, z1) = pts[i], pts[i + 1]
        yaw = math.atan2(x1 - x0, z1 - z0)
        square = abs(math.sin(2.0 * yaw)) < 1e-4
        rx, rz = math.cos(yaw), -math.sin(yaw)
        seg = cum[i + 1] - cum[i]
        for side in (-1.0, 1.0):
            cx, cz = (x0 + x1) / 2.0 + rx * 1.6 * side, (z0 + z1) / 2.0 + rz * 1.6 * side
            y = ICE + (SLEEPER_TOP + RAIL_TOP) / 2.0 + rise + (0.0 if square else 0.004 * (1 + i % 2))
            if square:
                b.box([cx, y, cz], [seg, RAIL_TOP - SLEEPER_TOP, 0.36], "#d8e0f8", collide=False, material="metal")
            else:
                b.box([cx, y, cz], [0.36, RAIL_TOP - SLEEPER_TOP, seg + 0.4], "#d8e0f8", r=[0.0, yaw, 0.0],
                      collide=False, material="metal")


def _lay_land(b: ArenaArea, land: Land) -> None:
    """Build the land: every run of cells of one height and colour as one
    box.  The bare blue ice has a glaze on it -- the moon runs along it as
    you walk."""
    groups: Dict[Tuple[float, str], set] = {}
    for i, j, _x, _z in land.cells():
        top = land.top(i, j)
        if land.hole[j][i] or top <= 0.01:
            continue
        groups.setdefault((top, land.paint[j][i] or SNOW), set()).add((i, j))
    c = land.cell
    for (top, colour), cells in sorted(groups.items()):
        glazed = colour in (SEAM, ICE_PALE)
        for i0, i1, j0, j1 in _merge(cells):
            b.box([land.x0 + (i0 + i1 + 1) * c / 2.0, top / 2.0, land.z0 + (j0 + j1 + 1) * c / 2.0],
                  [(i1 - i0 + 1) * c, top, (j1 - j0 + 1) * c], colour, studs=True, material="metal" if glazed else "")


# ============================================================ under the ice
BALL = (-112.0, 102.0, 39.0)            # the two big rooms: the Ballroom (z -102), the Mammoth's (z +102)
HOLD = rect(-215.0, -195.0, -140.0, -105.0)      # under the bow of the ship ...
GROTTO = rect(-215.0, -195.0, 105.0, 140.0)      # ... and under the north leg of the arch
GALLERY = rect(-125.0, -105.0, -80.0, 80.0)
TANKS = (rect(-150.0, -125.0, -60.0, 60.0), rect(-105.0, -80.0, -60.0, 60.0))
ICE_STAIRS = (-1.0, 1.0)                # (the north and the south one of each pair)
PILLARS = [(-137.5, 82.5), (-137.5, 122.5), (-87.5, 122.5), (-87.5, 82.5), (-112.5, 72.5), (-112.5, 132.5)]


def _ball(x: float, z: float) -> float:
    return (abs(x - BALL[0]) / BALL[2]) ** 2.6 + (abs(abs(z) - BALL[1]) / BALL[2]) ** 2.6


@functools.lru_cache(maxsize=60000)
def _cave(x: float, z: float) -> Optional[Tuple[float, float]]:
    """(floor, ceiling) of the caves at a cell, or None where there is ice.
    A ceiling of 0 or more: open to what is above (a stair's shaft)."""
    az = abs(z)
    q = _ball(x, z)
    if q < 1.0:
        if any(abs(x - px) < 2.5 and abs(az - pz) < 2.5 for px, pz in PILLARS):
            return None
        floor = CAVE - 1.0 if q < 0.02 else (CAVE + 1.0 if q > 0.62 else CAVE)
        if -105.0 < x or az < 78.0 or (x < -140.0 and 112.0 < az < 132.0):
            floor = CAVE                                 # (level at the ways in)
        return (floor, ROOF if q > 0.5 else 0.0)
    if _in(GALLERY, x, z):
        return (CAVE, ROOF)
    if 115.0 < az < 130.0 and -195.0 < x < -140.0:
        return (CAVE, ROOF - (1.0 if _hash(x, z, 7.0) > 0.6 else 0.0))   # to the hold, to the arch
    if _in(HOLD, x, z):
        return (CAVE, 0.0 if x < -205.0 and -135.0 < z < -115.0 else ROOF)      # (their stairs go up the west side)
    if _in(GROTTO, x, z):
        return (CAVE, 0.0 if x < -205.0 and z < 130.0 else ROOF)
    if -105.0 < x < -45.0 and az < 7.0:
        return (CAVE, ROOF)                              # to the Ice Bar
    if -45.0 < x < 45.0 and az < 25.0:
        return (CAVE, ROOF)
    if 45.0 < x < 95.0 and az < 7.0:
        return (CAVE, ROOF)                              # and on to the glacier
    if abs(x) < 5.0 and 25.0 < az < 60.0:
        return (CAVE, ROOF)                              # the hotel's stair and the garden's
    if abs(x) < 5.0 and 60.0 < az < 90.0:
        return (CAVE - 2.0, 0.0)
    if -75.0 < x < -70.0 and 95.0 < az < 110.0:
        return (CAVE, ROOF)
    if -70.0 < x < -40.0 and 95.0 < az < 105.0:
        return (CAVE - 2.0, 0.0)                         # the big rooms' own stairs up to the floes
    return None


# the land is open over the stairs' shafts
CUTS = [rect(-5.0, 5.0, 60.0, 90.0), rect(-5.0, 5.0, -90.0, -60.0),
        rect(-70.0, -40.0, 95.0, 105.0), rect(-70.0, -40.0, -105.0, -95.0),
        rect(-215.0, -205.0, -135.0, -115.0), CREVASSE, rect(-35.0, -10.0, -160.0, -140.0)]


def _under(b: ArenaArea) -> None:
    """Everything below the ice west of the glacier: the caves, the seals'
    sea either side of the gallery, the water under the thin stretches."""
    v = Vox()
    c = CELL
    area = rect(-300.0, 110.0, -170.0, 170.0)
    glacier = LAND["ice"].col
    rooms: Dict[Tuple[int, int], Tuple[float, float]] = {}
    water = set()
    for i, j, x, z in v.cells(area):
        if (i, j) in glacier:
            continue
        cave = _cave(x, z)
        if cave is not None:
            rooms[(i, j)] = cave
        elif _thin(x, z) or any(_in(t, x, z) for t in TANKS):
            water.add((i, j))
    walls = set()
    for i, j in list(rooms) + list(water):
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                k = (i + di, j + dj)
                if k not in rooms and k not in water and k not in glacier:
                    walls.add(k)
    for (i, j), (floor, ceil) in rooms.items():
        x, z = (i + 0.5) * c, (j + 0.5) * c
        v.col[(i, j)] = [(CAVE - 4.0, floor)]
        if not _thin(x, z) and ceil < 0.0:
            v.col[(i, j)].append((ceil, 0.0))
        elif not _thin(x, z) and ceil == 0.0 and _ball(x, z) < 1.0:
            v.col[(i, j)].append((-0.8, 0.0))
    for i, j in water:
        v.col[(i, j)] = [(CAVE - 4.0, CAVE - 2.0)]
    for i, j in walls:
        v.col[(i, j)] = [(CAVE - 4.0, 0.0)]

    def paint(x: float, z: float, y0: float, y1: float) -> Any:
        key = v.index(x, z)
        n = _hash(round(x / 15.0), round(z / 15.0), round(y0))
        if key in rooms:
            if y1 > -3.0:
                return ICE_PALE
            if _in(HOLD, x, z):
                return TIMBER
            return ("#93dcfb", "#a9e6fd")[int(_hash(key[0] // 2, key[1] // 2, 8.0) * 2.0)]
        if key in water:
            return "#2f8af0"
        if y0 < CAVE + 0.5:
            return "#3f9cf2"
        if y0 < -7.5:
            return ("#57b8fa", "#4aa8f4", ("#2f86cc", GLOWING))[int(n * 3.0)]
        return ("#7cd4fd", "#6cc8fa")[int(n * 2.0)]
    v.build(b, paint, bands=(CAVE, -7.0), studs=True, core_colour="#3f9cf2")
    _gallery(b)
    _cave_stairs(b)


def _gallery(b: ArenaArea) -> None:
    """The seal gallery: a walk under the sea ice with the sea either side
    of it behind glass, ribs of ice every few yards, lights along the
    floor; the seals come and look (the client swims them)."""
    glass0, glass1 = GALLERY[0], GALLERY[1]
    bays = 8
    for side, x in ((-1.0, glass0), (1.0, glass1)):
        for k in range(bays + 1):
            z = -60.0 + 120.0 * k / bays
            if abs(z) < 7.0:
                continue
            b.box([x, (CAVE + ROOF) / 2.0, z], [1.6, ROOF - CAVE, 1.8], "#bfeaff")
            b.box([x - side * 1.2, CAVE + 0.35, z], [0.9, 0.7, 0.9], GLOW, material="neon", collide=False)
        for k in range(bays):
            z0, z1 = -60.0 + 120.0 * k / bays + 0.9, -60.0 + 120.0 * (k + 1) / bays - 0.9
            if side > 0 and -9.0 < (z0 + z1) / 2.0 < 9.0:
                continue                                 # the way through to the Ice Bar
            b.box([x, (CAVE + ROOF) / 2.0, (z0 + z1) / 2.0], [0.5, ROOF - CAVE, z1 - z0], "#8fe0ff", material="glass",
                  alpha=0.16)
        # the water beyond: veils of blue, paler toward the glass
        for d, a in ((8.0, 0.16), (16.0, 0.22)):
            for z0, z1 in (((-59.0, 59.0),) if side < 0 else ((-59.0, -6.0), (6.0, 59.0))):
                b.box([x + side * d, (CAVE + ROOF) / 2.0, (z0 + z1) / 2.0], [0.1, ROOF - CAVE, z1 - z0],
                      "#3f9cf0", material="glass", alpha=a, collide=False)
    # the way through to the bar, glass both sides where it cuts the sea
    for z in (-5.3, 5.3):
        b.box([glass1 + 12.5, (CAVE + ROOF) / 2.0, z], [24.6, ROOF - CAVE, 0.5], "#8fe0ff", material="glass", alpha=0.16)
    for k in range(9):
        z = -70.0 + 17.5 * k
        b.box([-115.0, ROOF - 0.3, z], [18.0, 0.6, 1.4], "#bfeaff", collide=False)
        _hung(b, -115.0, ROOF - 0.6, z, LAMP)


def _cave_stairs(b: ArenaArea) -> None:
    """The stairs between the caves and the ice: the two rooms' own, the
    hotel's and the garden's down to the Ice Bar."""
    for s in ICE_STAIRS:
        y = PADS["cave_n" if s < 0 else "cave_s"]
        flight(b, "x", -70.0, -40.0, min(s * 95.4, s * 104.6), max(s * 95.4, s * 104.6), CAVE, y, "#a5defb",
               fill=CAVE - 1.9, studs=True)
        for k in range(4):
            x = -66.0 + k * 7.6
            yy = CAVE + (y - CAVE) * (x + 70.0) / 30.0
            for zz in (95.2, 104.8):
                if yy + 4.0 < y:
                    b.box([x, yy + 3.4, s * zz], [0.8, 0.8, 0.5], GLOW, material="neon", collide=False)
        flight(b, "z", s * 60.0, s * 90.0, -4.6, 4.6, CAVE, TOWN, "#c9efff", fill=CAVE - 1.9, studs=True)
        for k in range(4):
            z = 64.0 + k * 7.4
            yy = CAVE + (TOWN - CAVE) * (z - 60.0) / 30.0
            for xx in (-4.8, 4.8):
                if yy + 4.0 < TOWN:
                    b.box([xx, yy + 3.4, s * z], [0.5, 0.8, 0.8], GLOW_PINK if s > 0 else GLOW, material="neon", collide=False)


# ================================================ the bergs and the glacier
CROWN = 28.0                # the top of the arch's opening, over the line
NAVE = 20.0                 # half the width of the cathedral
ORGAN = rect(150.0, 190.0, 20.0, 45.0)
LOST = rect(150.0, 190.0, -45.0, -20.0)


def _sister(v: Vox, z0: float, mirror_z: float) -> None:
    """One of the outer Sisters: a tower of ice with a ramp climbing once
    round it from the floes to the high road, a terrace round its spire."""
    order = []                                       # the ramp's cells, two abreast, in climbing order
    for k in range(10):
        order.append([(k - 4.5, -4.5), (k - 4.5, -3.5)])
    for k in range(2, 10):
        order.append([(4.5, k - 4.5), (3.5, k - 4.5)])
    for k in range(2, 10):
        order.append([(4.5 - k, 4.5), (4.5 - k, 3.5)])
    for k in range(2, 10):
        order.append([(-4.5, 4.5 - k), (-3.5, 4.5 - k)])
    n = len(order)
    seen = set()
    for step, pair in enumerate(order):
        y = round(FLOE + (LEDGE - FLOE) * min(1.0, step / float(n - 2)))
        for u, w in pair:
            if (u, w) in seen:
                continue
            seen.add((u, w))
            x, z = SHIP_X + u * CELL, z0 + mirror_z * w * CELL
            v.fill(rect(x - 2.5, x + 2.5, z - 2.5, z + 2.5), 0.0, y)
    v.fill(rect(SHIP_X - 15.0, SHIP_X + 15.0, z0 - 15.0, z0 + 15.0), 0.0, LEDGE)

    v.fill(rect(SHIP_X - 5.0, SHIP_X + 5.0, z0 - 5.0, z0 + 5.0), LEDGE,
           lambda x, z: 46.0 + 4.0 * round(5.0 * _hash(x, abs(z), 1.0)))


def _middle_sister(v: Vox) -> None:
    """The middle Sister: a needle standing astride a tunnel, the high road
    going round her shoulders."""
    def top(x: float, z: float) -> Optional[float]:
        r = max(abs(x - SHIP_X), abs(z))
        if r > 20.0:
            return None if _hash(x, z, 3.0) > 0.55 else 10.0 + round(8.0 * _hash(x, z, 4.0))
        if r > 15.0:
            return 22.0 + 2.0 * round(3.0 * _hash(x, z, 2.0))
        return LEDGE
    v.fill(rect(SHIP_X - 25.0, SHIP_X + 25.0, -25.0, 25.0), 0.0, top)
    v.fill(rect(SHIP_X - 5.0, SHIP_X + 5.0, -5.0, 5.0), LEDGE, lambda x, z: 56.0 + 5.0 * round(5.0 * _hash(x, z, 1.0)))
    v.cut(rect(SHIP_X - 25.0, SHIP_X + 25.0, -10.0, 10.0), FLOE, lambda x, z: 20.0 if abs(z) < 5.0 else 17.0)


def _arch(v: Vox) -> None:
    """The Blue Arch: a berg with the wind's own tunnel through it, wide
    enough for the line; the high road over its crown, a ramp up its south
    leg, two horns."""
    zc = 150.0

    def opening(z: float) -> float:
        d = abs(z - zc)
        return CROWN if d < 5.0 else (26.0 if d < 10.0 else (21.0 if d < 15.0 else (13.0 if d < 20.0 else 0.0)))

    def top(x: float, z: float) -> Optional[float]:
        edge = min(x - ARCH[0], ARCH[1] - x)
        end = min(z - ARCH[2], ARCH[3] - z)
        if x < -195.0:
            return LEDGE
        horn_n = 60.0 - 1.5 * math.hypot(x + 188.0, z - 112.0)
        horn_s = 66.0 - 1.3 * math.hypot(x + 200.0, z - 192.0)
        h = max(horn_n, horn_s, 38.0 - 0.5 * abs(z - zc) * (1.0 if x > -190.0 else 0.0))
        h = 2.0 * round((h + 3.0 * (_hash(x, z, 5.0) - 0.5)) / 2.0)
        if edge < 5.0 or end < 5.0:
            h -= 6.0
        return max(LEDGE - 6.0, h)
    v.fill(ARCH, 0.0, top)
    v.cut(rect(ARCH[0], ARCH[1], 130.0, 170.0), ICE, lambda x, z: opening(z))
    # the lie of the high road: the crown's terrace, and the ramp up from the
    # south-east foot, along the south end and up the west side
    v.level(rect(-230.0, -200.0, 95.0, 175.0), LEDGE)
    for k in range(10):
        x = -182.5 - 5.0 * k
        v.level(rect(x - 2.5, x + 2.5, 205.0, 215.0), 5.0 + k * 1.1)
    for k in range(8):
        z = 202.5 - 5.0 * k
        v.level(rect(-230.0, -220.0, z - 2.5, z + 2.5), min(LEDGE, 17.0 + 2.0 * k + (1.0 if k > 5 else 0.0)))
    v.level(rect(-230.0, -220.0, 205.0, 215.0), 16.0)
    # inside the north leg: a grotto at the line's level, a stair down in it
    v.cut(rect(-220.0, -190.0, 100.0, 130.0), FLOE, 15.0)
    v.cut(rect(-215.0, -205.0, 105.0, 130.0), 0.0, FLOE)
    v.cut(rect(-205.0, -195.0, 130.0, 135.0), FLOE, 13.0)           # (a door into the tunnel)
    v.cut(rect(-190.0, -180.0, 110.0, 120.0), FLOE, 14.0)           # (and one out to the floes)


def _glacier(v: Vox) -> None:
    """The glacier's foot: a cliff of blue ice with the mouth of a cave in
    it, terraces of broken ice either side that a path climbs, a plateau, a
    long slope down to the crevasse.  Inside: the cathedral."""
    x0, x1, z0, z1 = GLACIER

    def path(x: float) -> float:
        return round(min(FLOE + (x - x0) * 0.4, LEDGE + 4.0, END_Y + 1.0 + (x1 - x) * 0.4))

    def top(x: float, z: float) -> float:
        az = abs(z)
        p = path(x)
        if az < 27.0:                                   # the front, over the mouth, and the roof of the nave
            h = 36.0 + 8.0 * smooth((x - 100.0) / 50.0) - 26.0 * smooth((x - 178.0) / 60.0)
            h += 3.0 * math.sin(x / 13.0) * math.cos(z / 9.0)
        elif 30.0 < az < 40.0:
            return p
        else:
            h = p + 6.0 + 5.0 * math.sin(x / 11.0 + az / 7.0) * math.cos(az / 13.0 + x / 29.0)
            h -= 15.0 * smooth((az - 60.0) / 25.0)
        n = _hash(math.floor(x / 10.0), math.floor(z / 10.0), 9.0) if az > 27.0 or x > 110.0 else 0.5
        return max(9.0, 3.0 * round((h + 5.0 * (n - 0.5)) / 3.0))
    v.fill(GLACIER, CAVE - 4.0, top, lambda x, z: _off(x, z) > 16.0)    # (clear of the lines' corners)
    # the nave: the way down from the mouth in the aisles, the caves' way in
    # up the middle, then level to the crevasse

    def floor(x: float, z: float) -> float:
        if abs(z) < 7.0:
            return max(CAVE, min(CREV_Y, CAVE + 2.0 * math.floor((x - 112.5) / 5.0)))
        return max(CREV_Y, FLOE - 2.0 * math.floor((x - 95.0) / 5.0))

    def vault(x: float, z: float) -> float:
        az = abs(z)
        h = 25.0 - 4.0 * smooth((x - 170.0) / 40.0) - 11.0 * smooth((x - 205.0) / 30.0)
        return h - (0.0 if az < 5.0 else (1.0 if az < 10.0 else (4.0 if az < 15.0 else 8.0)))
    v.cut(rect(x0, x1, -NAVE, NAVE), floor, vault)
    v.cut(ORGAN, CREV_Y, 13.0)
    v.cut(LOST, CREV_Y, 13.0)
    # a moulin: a well of light down through the roof into the nave
    v.cut(rect(200.0, 210.0, -5.0, 5.0), 10.0, 60.0)


def _crevasse(v: Vox) -> None:
    """The crevasse, its floor climbing to the snow at both ends, and two
    bridges of ice across it."""
    def floor(x: float, z: float) -> float:
        return max(CREV_Y, min(END_Y, CREV_Y + 2.0 * math.floor((abs(z) - 77.5) / 5.0)))
    v.fill(CREVASSE, CREV_Y - 4.0, floor)
    for side in (rect(240.0, 245.0, 85.0, 135.0), rect(240.0, 245.0, -135.0, -85.0), rect(265.0, 270.0, -135.0, 135.0),
                 rect(245.0, 265.0, 130.0, 135.0), rect(245.0, 265.0, -135.0, -130.0)):
        v.fill(side, CREV_Y - 4.0, 0.0)
    for s in (-1.0, 1.0):
        v.fill(rect(245.0, 265.0, min(s * 30.0, s * 40.0), max(s * 30.0, s * 40.0)),
               lambda x, z: END_Y - (5.0 if abs(x - 255.0) > 5.0 else 3.0), END_Y)


def _vault_rock(v: Vox) -> None:
    """The mountain the seed vault is driven into."""
    def top(x: float, z: float) -> float:
        h = 33.0 + 16.0 * smooth((-z - 190.0) / 50.0) + 5.0 * math.sin(x / 9.0 + z / 13.0)
        edge = min(x - 305.0, 395.0 - x, -180.0 - z)
        return max(END_Y + 4.0, 2.0 * round((h - 12.0 * smooth((12.0 - edge) / 12.0)) / 2.0))
    v.fill(rect(305.0, 395.0, -250.0, -180.0), 0.0, top)
    v.cut(rect(340.0, 355.0, -205.0, -180.0), END_Y, 25.0)
    v.cut(rect(320.0, 375.0, -245.0, -205.0), END_Y, 28.0)


GLOWING = {"material": "neon"}
ICY = {"material": "glass"}


def _ice_masses(b: ArenaArea, land: Land) -> None:
    """Everything that stands on the ice in blocks: made before the land,
    which leaves room for it."""
    berg, rock = Vox(), Vox()
    _sister(berg, SISTER_Z[0], 1.0)
    _middle_sister(berg)
    _sister(berg, SISTER_Z[2], -1.0)
    _arch(berg)
    ice = Vox()
    _glacier(ice)
    _crevasse(ice)
    _vault_rock(rock)
    for v in (berg, ice, rock):
        for i, j, x, z in land.cells():
            if v.index(x, z) in v.col and v.top(x, z) > 0.5:
                land.hole[j][i] = True

    def blue(x: float, z: float, y0: float, y1: float) -> Any:
        n = _hash(round(x / 15.0), round(z / 15.0), round(y0 / 3.0))
        if y1 <= -6.5:
            return "#3f9cf2"
        if y0 < 9.0:                                    # here and there lit from inside, down where the ice is oldest
            return (("#4fb4fa", ICY), ("#2a80c4", GLOWING), ("#45a8f4", ICY), ("#58bcfc", ICY))[int(n * 4.0)]
        if y0 < 21.0:
            return (("#6fd0ff", ICY), ("#82daff", ICY))[int(n * 2.0)]
        return (("#a3e8ff", ICY), ("#b8f0ff", ICY))[int(n * 2.0)]

    def snow(x: float, z: float, y: float) -> str:
        if y < CREV_Y + 0.5:
            return "#93d8fb"
        return SNOW

    def stone(x: float, z: float, y0: float, y1: float) -> str:
        if y0 < END_Y + 0.5 and _in(rect(320.0, 375.0, -245.0, -180.0), x, z):
            return "#8a92b4"
        n = _hash(round(x / 15.0), round(z / 15.0), round(y0 / 4.0))
        return (ROCK, ROCK_DARK, ROCK_LIGHT)[int(n * 3.0)]
    def floors(x: float, z: float, y: float) -> str:
        return ("#a5e2fd", "#93d8fb")[int(_hash(round(x / 10.0), round(z / 10.0), 8.0) * 2.0)]
    berg.build(b, blue, bands=(9.0, 21.0, 46.0), cap=1.0, cap_colour=snow, core_colour="#5fb2f2",
               floor_colour=floors)
    ice.build(b, blue, bands=(-7.0, 9.0, 21.0), cap=1.0, cap_colour=snow, core_colour="#4fa4ee",
              floor_colour=floors)
    rock.build(b, stone, bands=(END_Y, 22.0, 32.0), cap=1.4, cap_colour=SNOW, core_colour=ROCK)
    LAND["berg"], LAND["ice"], LAND["rock"] = berg, ice, rock


# ============================================================ the Patience
# her lines, stern to bow: (from z, to z, half her beam there)
LINES = [(-207.0, -200.0, 10.0), (-200.0, -190.0, 13.0), (-190.0, -125.0, 16.0), (-125.0, -113.0, 14.0),
         (-113.0, -105.0, 11.0), (-105.0, -98.0, 7.0), (-98.0, -93.0, 3.5)]
COPPER = "#38a08e"
PLANK = "#40345a"
STRAKE = "#f4e6c4"
MAIN_TOP = 44.0
FORE_TOP = 41.0
MAIN_Z = -170.0
FORE_Z = -122.0
MIZZEN_Z = -197.0


def _ship(b: ArenaArea) -> None:
    """The *Patience*, a whaler that never got home: beset in the ice a
    hundred and forty winters ago and still standing upright in it.  When the
    railway came it went straight through her.  Astern of the cut there is a
    cafe in her hold and the captain's cabin over it; forward, the bunk room
    and the way down to the caves; above, her decks, her tops and the first
    of the rope bridges."""
    x0 = SHIP_X
    _hull(b)
    _hull_rooms(b)
    _decks(b)
    _masts(b)
    # the drift that climbed her side: snow you can walk up to her rail
    _rope_bridge(b, "z", x0, MAIN_Z + 6.0, FORE_Z - 5.0, MAIN_TOP, FORE_TOP, sag=1.6)
    _rope_bridge(b, "z", x0, FORE_Z + 5.0, SISTER_Z[0] - 15.0, FORE_TOP, LEDGE, sag=1.4)
    b.mark("perch", x0 + 3.4, MAIN_TOP, MAIN_Z - 2.0)
    b.mark("perch", x0 - 3.4, FORE_TOP, FORE_Z + 1.0)
    _keep(rect(SHIP[0] - 3.0, SHIP[1] + 3.0, SHIP[2] - 4.0, SHIP[3] + 4.0))


def _side_strip(b: ArenaArea, z0: float, z1: float, w: float, y0: float, y1: float, colour: str, t: float = 2.0,
                sides: Sequence[float] = (-1.0, 1.0)) -> None:
    if z1 - z0 < 0.05 or y1 - y0 < 0.05:
        return
    if z0 == -190.0 and w == 16.0:
        z0 -= 0.07                                       # (clear of the drift's own face)
    for s in sides:
        b.box([SHIP_X + s * (w - t / 2.0), (y0 + y1) / 2.0, (z0 + z1) / 2.0], [t, y1 - y0, z1 - z0], colour)


def _hull(b: ArenaArea) -> None:
    """Her sides: copper at the waterline, black above it, the broad pale
    strake with its row of ports (lit: somebody lives here), the rail.  The
    line goes through a timbered gap amidships."""
    bands = [(ICE, 6.6, COPPER), (6.6, 12.6, PLANK), (12.6, 16.4, STRAKE), (16.4, 19.0, PLANK)]
    for k, (z0, z1, w) in enumerate(LINES):
        rail_top = 31.6 if z1 <= -190.0 else (26.0 if z0 >= -113.0 else 22.0)
        for y0, y1, colour in bands:
            spans = [(z0, z1)]
            if z0 < -150.0 < z1:                         # the cut, and the doors out onto the ice
                spans = [(z0, -159.0), (-141.0, z1)]
            for a, c in spans:
                for s in (-1.0, 1.0):
                    door = None
                    if s > 0 and a < -180.0 < c:
                        door = (-184.0, -175.5)
                    if s > 0 and a < -132.0 < c:
                        door = (-137.0, -128.5)
                    if door is None or y0 >= 12.6:
                        _side_strip(b, a, c, w, y0, y1, colour, sides=(s,))
                    else:
                        _side_strip(b, a, door[0], w, y0, y1, colour, sides=(s,))
                        _side_strip(b, door[1], c, w, y0, y1, colour, sides=(s,))
        # the bulwark, its cap, and where she narrows the step in
        _side_strip(b, z0, z1, w, 19.0, rail_top, "#8a3448" if k % 2 == 0 else "#8a3449", t=1.2)
        if z0 == -190.0:                                 # ... the gap where the drift comes over the west rail
            b.parts.pop(-2)
            _side_strip(b, -176.0, z1, w, 19.0, rail_top, "#8a3448", t=1.2, sides=(-1.0,))
        for s in (-1.0, 1.0):
            a = -176.0 if z0 == -190.0 and s < 0 else z0
            b.box([SHIP_X + s * (w - 0.6), rail_top + 0.2, (a + z1) / 2.0], [1.7, 0.4, z1 - a - 0.02], GOLD, collide=False)
            b.box([SHIP_X + s * (w - 0.6), rail_top + 0.55, (a + z1) / 2.0], [1.5, 0.3, z1 - a - 0.3], SNOW, collide=False)
        if k + 1 < len(LINES):
            w2 = LINES[k + 1][2]
            lo, hi = min(w, w2), max(w, w2)
            zc = z1 + 1.0 if w2 > w else z1 - 1.0
            if hi - lo > 0.1:
                top = max(rail_top, 31.6 if LINES[k + 1][1] <= -190.0 else (26.0 if z1 >= -113.0 else 22.0))
                for y0, y1, colour in bands + [(19.0, top, "#8a3448")]:
                    for s in (-1.0, 1.0):
                        b.box([SHIP_X + s * (lo + hi - 2.0) / 2.0, (y0 + y1) / 2.0, zc], [hi - lo, y1 - y0, 1.98], colour)
    # the lit ports along the strake
    for z in (-187.0, -171.0, -165.0, -135.0, -129.0, -118.0, -194.0):
        w = next(l[2] for l in LINES if l[0] <= z < l[1])
        for s, facing in ((-1.0, "x-"), (1.0, "x+")):
            _panel(b, SHIP_X + s * w, 14.4, z, 2.6, 2.4, "", facing, WINDOW, neon=True, thick=0.16)
            _panel(b, SHIP_X + s * w, 15.9, z, 3.2, 0.5, "", facing, PLANK, thick=0.4)
            b.box([SHIP_X + s * (w + 0.1), 14.3, z], [0.3, 2.2, 0.24], PLANK, collide=False)
    # over the cut: her side carried across, on frames
    for s in (-1.0, 1.0):
        b.box([SHIP_X + s * 15.0, 18.25, -150.0], [2.0, 1.5, 18.0], PLANK)
        for z in (-158.2, -141.8):
            b.box([SHIP_X + s * 15.4, 10.2, z], [3.2, 14.4, 1.6], TIMBER_LIGHT)
        b.box([SHIP_X + s * 15.4, 16.65, -150.0], [3.2, 1.7, 14.8], TIMBER_LIGHT)
        facing = "x+" if s > 0 else "x-"
        _sign(b, SHIP_X + s * 17.0, 16.7, -150.0, 12.0, 1.6, "MIND YOUR MASTS", facing, "#f2c42a", INK)
        for z in (-155.0, -145.0):
            _hung(b, SHIP_X + s * 15.4, 15.8, z)
        # the torn ends of her planks, either side of the gap
        for k, (y, z, tilt) in enumerate(((8.0, -160.4, 0.2), (12.0, -160.0, -0.25), (5.4, -139.8, -0.2), (10.6, -140.0, 0.22),
                                          (14.0, -160.2, 0.1), (14.6, -139.7, -0.12))):
            b.box([SHIP_X + s * (16.3 + 0.1 * (k % 3)), y, z], [0.4, 1.3, 6.4], (TIMBER, TIMBER_DARK, PLANK)[k % 3],
                  r=[tilt, 0.0, 0.0], collide=False)
    # her stern: the gallery's four lit windows, the gilding, her name
    z = -207.0
    b.box([SHIP_X, 11.0, z + 1.0], [16.0, 16.0, 2.0], PLANK)
    b.box([SHIP_X, 25.3, z + 1.0], [16.0, 12.6, 2.0], "#8a3448")
    for k in range(4):
        _window(b, SHIP_X - 6.0 + k * 4.0, 24.4, z, "z-", k, 2.9, 4.4)
    b.box([SHIP_X, 27.4, z - 0.3], [19.0, 0.6, 0.8], GOLD, collide=False)
    b.box([SHIP_X, 21.4, z - 0.3], [19.0, 0.6, 0.8], GOLD, collide=False)
    b.box([SHIP_X, 31.9, z + 1.0], [20.0, 0.6, 2.4], GOLD)
    _sign(b, SHIP_X, 18.6, z, 15.0, 2.6, "PATIENCE", "z-", PLANK, GOLD)
    b.box([SHIP_X, 8.0, z - 1.2], [0.9, 11.0, 2.4], TIMBER_DARK)
    # and her bow: the stem, the bowsprit, a gilded bear for a figurehead
    b.box([SHIP_X, 14.5, -92.0], [2.0, 23.0, 2.2], PLANK)
    b.cyl([SHIP_X, 28.2, -84.6], [1.7, 17.6, 1.7], TIMBER, r=[math.pi / 2.0 - 0.28, 0.0, 0.0], collide=False)
    for y, zz, w, h, d in ((22.4, -90.2, 2.6, 3.2, 2.6), (24.6, -88.8, 2.0, 1.8, 2.0), (24.2, -87.5, 1.0, 0.8, 0.9)):
        b.box([SHIP_X, y, zz], [w, h, d], GOLD, collide=False, material="metal")
    # the ice thrown up round her
    rng = random.Random(77)
    for k in range(20):
        s = -1.0 if k % 2 else 1.0
        zz = -203.0 + k * 5.6
        if -162.0 < zz < -138.0 or (s < 0 and -194.0 < zz < -172.0) or (s > 0 and (-187.0 < zz < -172.0 or -140.0 < zz < -125.0)):
            continue
        w = next((l[2] for l in LINES if l[0] <= zz < l[1]), 6.0)
        _shard(b, SHIP_X + s * (w + 2.6), zz, ICE + 0.4, rng.uniform(4.0, 6.0), rng.uniform(6.0, 10.0),
               s * math.pi / 2.0 + rng.uniform(-0.5, 0.5), rng.uniform(0.35, 0.7), rng.choice((ICE_PALE, ICE_MID, "#c8f0ff")))


def _hull_rooms(b: ArenaArea) -> None:
    """Below decks: the cafe astern of the line, the bunk room forward."""
    y = ICE + 0.4
    # boards inside her frames
    for z0, z1, w in LINES[:5]:
        for s in (-1.0, 1.0):
            for a, c in (((z0, z1),) if z0 != -190.0 else ((z0, -160.6), (-139.4, z1))):
                a, c = max(a, -200.0), min(c, -105.2)
                gap = (-184.0, -175.5) if s > 0 and a < -180.0 < c else ((-137.0, -128.5) if s > 0 and a < -132.0 < c else None)
                for p0, p1 in (((a, gap[0]), (gap[1], c)) if gap else ((a, c),)):
                    b.box([SHIP_X + s * (w - 2.15), 10.2, (p0 + p1) / 2.0], [0.3, 13.5, p1 - p0 - 0.1], "#c08c5a", collide=False)
    # -- the cafe: x -219..-191, z -190..-160, with the pantry in the run aft
    b.box([SHIP_X, y - 0.2, -174.5], [28.0, 0.4, 31.0], DECK)
    b.box([SHIP_X, y - 0.2, -195.0], [22.0, 0.4, 10.0], DECK)
    holed_wall(b, "x", -159.8, 1.6, -219.0, -191.0, ICE, 17.5, TIMBER, holes=[(-212.0, -204.0, 0.0, y + 9.0)])
    _sign(b, -208.0, 14.6, -159.0, 9.0, 2.4, "CAFE PATIENCE", "z+", "#7a2418", CREAM)
    # the stair up to the deck along her port side
    flight(b, "z", -189.4, -163.8, -218.8, -213.0, y, SHIP_DECK, TIMBER_LIGHT, fill=ICE)
    _rail(b, "z", -212.6, -186.0, -166.0, y, 3.4)
    # the bar: a counter, shelves of bottles behind it, the stove
    b.box([-199.5, y + 1.8, -193.6], [13.0, 3.6, 2.4], TIMBER_DARK)
    b.box([-199.5, y + 3.75, -193.6], [13.6, 0.3, 3.0], DECK)
    for k in range(3):
        b.box([-200.0, y + 3.0 + k * 2.4, -198.7], [15.0, 0.3, 1.4], TIMBER_LIGHT)
        for j in range(7):
            b.box([-206.0 + j * 2.0, y + 3.8 + k * 2.4, -198.7], [0.7, 1.3, 0.7],
                  ("#58b8d8", "#d86a3a", "#6fbf5a", "#e0a048", "#d868b0")[(j * 3 + k) % 5], material="neon", collide=False)
    b.box([-200.0, y + 5.0, -199.6], [16.0, 9.0, 0.5], TIMBER_DARK)
    b.cyl([-193.2, y + 2.0, -186.6], [3.4, 4.0, 3.4], IRON, material="metal")
    b.box([-194.9, y + 1.8, -186.6], [0.2, 1.4, 1.6], "#e0702a", material="neon", collide=False)
    b.cyl([-193.2, y + 9.0, -186.6], [0.9, 10.1, 0.9], IRON, material="metal")
    _panel(b, -191.0, y + 6.6, -168.0, 8.0, 5.0, "pn_menu", "x-", solid=False)
    for tx, tz in ((-207.5, -183.0), (-199.0, -177.0), (-207.5, -171.0), (-198.5, -166.5)):
        b.cyl([tx, y + 2.35, tz], [4.4, 0.3, 4.4], DECK)
        b.cyl([tx, y + 1.1, tz], [0.9, 2.2, 0.9], TIMBER_DARK)
        b.box([tx + 0.4, y + 2.8, tz], [0.5, 0.6, 0.5], "#d86a3a", material="neon", collide=False)
        for a in (0.6, 2.6, 4.4):
            b.box([tx + math.cos(a) * 3.3, y + 0.6, tz + math.sin(a) * 3.3], [1.5, 1.2, 1.5], RED if a < 1.0 else TEAL)
    for x, z in ((-207.0, -178.0), (-199.0, -184.0), (-199.0, -170.0), (-207.0, -165.0)):
        _hung(b, x, 17.5, z)
    for z in (-187.0, -181.0, -175.0, -169.0, -163.0):
        b.box([SHIP_X + 3.0, 17.1, z], [21.8, 0.8, 1.2], TIMBER_DARK, collide=False)
    RIGS["folk"] += [((-207.5, y, -183.0), "table"), ((-199.0, y, -177.0), "table"), ((-198.5, y, -166.5), "table"),
                     ((-200.0, y, -196.4), "barkeep")]
    # -- the bunk room: z -140..-113, the stair down to the caves in it
    for r in (rect(-219.0, -191.0, -140.0, -135.0), rect(-205.0, -191.0, -135.0, -125.0),
              rect(-219.0, -215.0, -135.0, -125.0), rect(-205.0, -193.0, -125.0, -115.0), rect(-217.0, -215.0, -125.0, -115.0),
              rect(-217.0, -193.0, -115.0, -113.0), rect(-214.0, -196.0, -113.0, -105.0)):
        slab(b, r, y, 0.4, DECK)
    holed_wall(b, "x", -140.2, 1.6, -219.0, -191.0, ICE, 17.5, TIMBER, holes=[(-212.0, -204.0, 0.0, y + 9.0)])
    _sign(b, -208.0, 14.6, -141.0, 9.0, 2.0, "TO THE CAVES", "z-", "#1f4a8a", CREAM)
    flight(b, "z", -115.2, -134.8, -214.6, -205.4, CAVE, y, TIMBER_LIGHT, fill=CAVE - 1.9)
    _rail(b, "z", -204.8, -134.0, -115.4, y, 3.4)
    b.box([-210.0, y + 1.6, -114.6], [9.6, 3.2, 0.5], TIMBER_DARK)
    for k in range(3):
        z = -133.5 + k * 8.0
        for lvl in (0.0, 4.6):
            b.box([-193.2 - (0.0 if k < 2 else 1.8), y + 1.2 + lvl, z], [3.4, 0.4, 6.6], TIMBER_LIGHT)
            b.box([-193.2 - (0.0 if k < 2 else 1.8), y + 1.7 + lvl, z], [3.0, 0.6, 6.2], (RED, BLUE, OCHRE)[(k + int(lvl)) % 3])
            b.box([-193.2 - (0.0 if k < 2 else 1.8), y + 2.1 + lvl, z - 2.4], [2.4, 0.5, 1.4], WHITE, collide=False)
        for dz in (-3.4, 3.4):
            b.box([-194.7 - (0.0 if k < 2 else 1.8), y + 3.4, z + dz], [0.5, 6.8, 0.5], TIMBER_DARK)
    for x, z in ((-199.0, -137.5), (-200.0, -122.0), (-205.0, -109.0)):
        _hung(b, x, 17.5, z)
    b.box([-205.0, y + 1.4, -107.4], [7.0, 2.8, 3.0], TIMBER)             # the sea chests in the forepeak
    b.box([-211.5, y + 1.2, -109.0], [3.0, 2.4, 4.4], RED)
    # the lower hold, down on the level of the caves: casks, and a lamp or two
    for k, (x, z) in enumerate(((-197.0, -137.0), (-200.4, -137.4), (-197.2, -133.0), (-203.0, -108.0), (-199.6, -107.6))):
        _drum(b, x, z, CAVE, (TIMBER, TIMBER_LIGHT, "#7a4a30")[k % 3], 4.0)
    for z in (-128.0, -112.0):
        _hung(b, -200.0, ROOF, z)


def _decks(b: ArenaArea) -> None:
    """The main deck, the forecastle, the quarterdeck over the captain's
    cabin; boats, the try-works, a capstan."""
    d = SHIP_DECK
    hatch = rect(-219.0, -212.8, -176.4, -163.6)
    for z0, z1, w in LINES:
        if z1 <= -190.0:
            continue
        for a, c in (((z0, z1),) if z0 != -190.0 else ((-190.0, -158.0), (-158.0, -141.0), (-141.0, z1))):
            plate(b, carve(rect(SHIP_X - w + 2.0, SHIP_X + w - 2.0, a, c), [hatch]), d, 1.5, DECK)
    plate(b, [rect(SHIP_X - 11.0, SHIP_X + 11.0, -200.0, -190.0), rect(SHIP_X - 8.0, SHIP_X + 8.0, -205.0, -200.0)], d, 1.5, DECK)
    for z in range(-180, -114, 6):                       # the seams of the planking
        w = 14.6 if z < -125 else 12.6
        lo = SHIP_X - w if z > -163 or z < -177 else -212.6
        b.box([(lo + SHIP_X + w) / 2.0, d + 0.02, z], [SHIP_X + w - lo, 0.04, 0.2], TIMBER, collide=False)
    _rail(b, "z", -212.4, -176.4, -167.0, d, 3.2)
    b.box([-215.9, d + 1.6, -176.8], [6.6, 3.2, 0.5], TIMBER_DARK)
    # the captain's cabin and the quarterdeck on top of it
    q = QUARTER
    holed_wall(b, "x", -183.8, 1.6, -219.8, -190.2, d, q - 1.0, "#7a3a40",
               holes=[(-208.0, -202.0, 0.0, d + 7.4), (-216.0, -211.0, d + 3.0, d + 6.6)], glass=True)
    plate(b, [rect(-219.8, -190.2, -190.0, -183.0), rect(SHIP_X - 11.8, SHIP_X + 11.8, -200.0, -190.0),
              rect(SHIP_X - 8.8, SHIP_X + 8.8, -205.0, -200.0)], q, 1.0, DECK)
    b.box([-205.0, d + 1.5, -199.8], [9.0, 3.0, 3.6], TIMBER_DARK)                          # his desk, his charts
    b.box([-205.0, d + 3.1, -199.8], [9.4, 0.3, 4.0], CREAM, decal="pn_chart")
    b.box([-205.0, d + 0.6, -196.4], [2.2, 1.2, 2.0], RED)
    b.box([-214.4, d + 1.1, -189.0], [4.0, 2.2, 7.0], TIMBER)                               # his bunk
    b.box([-214.4, d + 2.4, -189.0], [3.6, 0.5, 6.6], BLUE)
    b.box([-194.0, d + 3.4, -193.0], [2.4, 6.8, 7.0], TIMBER_DARK)                          # his books
    for k in range(3):
        b.box([-195.3, d + 1.6 + k * 2.1, -193.0], [0.3, 1.4, 6.2], (RED, TEAL, OCHRE)[k], collide=False)
    for x in (-210.0, -200.0):
        _hung(b, x, q - 1.0, -191.5)
    _sign(b, -205.0, d + 8.0, -183.0, 9.0, 1.2, "THE CAPTAIN IS IN", "z+", "#2a2030", GOLD)
    RIGS["folk"].append(((-205.0, d, -196.4), "captain"))
    # up to the quarterdeck, and from there a ladder of netting to the main top
    flight(b, "z", -167.0, -183.0, -196.0, -191.4, d, q, TIMBER_LIGHT, fill=d)
    _rail(b, "x", -183.4, -219.6, -196.4, q, 3.2)
    flight(b, "z", -192.0, MAIN_Z - 5.0, -202.6, -198.2, q, MAIN_TOP, TIMBER_LIGHT, fill=None)
    b.cyl([-205.0, q + 2.0, -188.0], [0.7, 4.0, 0.7], GOLD, material="metal")               # the wheel, the binnacle
    b.box([-205.0, q + 1.4, -186.0], [1.6, 2.8, 1.6], TIMBER_DARK)
    for a in range(4):
        b.box([-205.0, q + 3.6, -188.5], [4.4, 0.3, 0.3], TIMBER_LIGHT, r=[0.0, 0.0, a * math.pi / 4.0 + 0.01], collide=False)
    # the forecastle: a step up, the anchor windlass
    slab(b, rect(SHIP_X - 9.8, SHIP_X + 9.8, -112.0, -105.0), d + 1.4, 1.4, TIMBER_LIGHT)
    slab(b, rect(SHIP_X - 5.8, SHIP_X + 5.8, -105.0, -98.0), d + 1.4, 1.4, TIMBER_LIGHT)
    b.cyl([SHIP_X, d + 3.0, -107.6], [2.6, 9.0, 2.6], TIMBER_DARK, r=[0.0, 0.0, math.pi / 2.0], collide=False)
    b.box([SHIP_X, d + 2.6, -107.6], [9.4, 2.4, 1.8], TIMBER)
    # the capstan, the try-works with a fire still in them, the whaleboats
    b.cyl([-205.0, d + 1.6, -133.0], [3.0, 3.2, 3.0], TIMBER_DARK)
    b.cyl([-205.0, d + 3.4, -133.0], [4.2, 0.6, 4.2], TIMBER)
    b.box([-197.4, d + 2.0, -146.0], [8.0, 4.0, 6.0], "#9a4a3a")
    b.box([-197.4, d + 1.6, -142.9], [5.0, 1.6, 0.2], "#e0702a", material="neon", collide=False)
    for dx in (-1.9, 1.9):
        b.cyl([-197.4 + dx, d + 4.5, -146.0], [3.2, 1.0, 3.2], IRON, material="metal")
    b.box([-194.6, d + 6.0, -147.6], [1.6, 4.0, 1.6], "#7a3a30")
    RIGS["smoke"].append((-194.6, d + 8.4, -147.6, 0.8))
    for s, z in ((-1.0, -151.0), (1.0, -121.5), (-1.0, -121.5)):
        w = 13.0 if z < -125.0 else 11.0
        x = SHIP_X + s * (w - 2.0)
        b.box([x, d + 2.0, z], [3.4, 1.6, 9.0], WHITE)
        b.box([x, d + 2.95, z], [3.8, 0.3, 9.6], RED)
        b.box([x, d + 3.3, z], [3.0, 0.5, 8.6], SNOW, collide=False)
        for dz in (-3.0, 3.0):
            b.box([x, d + 0.6, z + dz], [2.6, 1.2, 0.8], TIMBER_DARK)
    for x, z in ((-191.4, -156.0), (-218.6, -143.0), (-193.0, -127.0), (-217.0, -127.0)):
        b.box([x, d + 4.4, z], [0.5, 8.8, 0.5], TIMBER_DARK)
        b.box([x, d + 9.2, z], [1.1, 1.4, 1.1], LAMP, material="neon", collide=False)
        b.box([x, d + 10.1, z], [1.5, 0.4, 1.5], IRON, collide=False)


def _masts(b: ArenaArea) -> None:
    """Three masts with their yards and furled sails, the tops you can stand
    in, the shrouds; dressed overall in lights."""
    x = SHIP_X
    d = SHIP_DECK
    for z, foot, tops, yards in ((MAIN_Z, ICE + 0.4, 88.0, ((37.0, 34.0), (54.0, 28.0), (68.0, 21.0), (79.0, 14.0))),
                                 (FORE_Z, d, 78.0, ((34.6, 30.0), (50.0, 25.0), (62.0, 18.0), (71.0, 12.0))),
                                 (MIZZEN_Z, QUARTER, 64.0, ((47.0, 20.0), (57.0, 13.0)))):
        b.cyl([x, (foot + 48.0) / 2.0, z], [3.4, 48.0 - foot, 3.4], TIMBER)
        b.cyl([x, (48.0 + tops) / 2.0, z], [2.2, tops - 48.0, 2.2], TIMBER_LIGHT, collide=False)
        for k in range(3):
            b.cyl([x, 23.0 + k * 7.0 if foot < 25.0 else 34.0 + k * 5.0, z], [3.7, 0.8, 3.7], WHITE, collide=False)
        b.box([x, tops + 0.6, z], [1.6, 1.2, 1.6], GOLD, collide=False)
        for y, w in yards:
            b.box([x, y, z + 2.2], [w, 0.9, 0.9], TIMBER_DARK)
            b.box([x, y - 1.1, z + 2.5], [w - 3.0, 1.7, 1.5], "#efe6d2", collide=False)         # furled canvas ...
            b.box([x, y + 0.6, z + 2.3], [w - 4.0, 0.4, 1.2], SNOW, collide=False)              # ... and what lies on it
            for k in range(int(w // 5)):
                b.box([x - w / 2.0 + 3.0 + k * 5.0, y - 1.1, z + 2.5], [0.3, 1.9, 1.7], TIMBER, collide=False)
    # the tops: platforms round the masts, rails with the bridges' gaps in them
    for z, y, hz in ((MAIN_Z, MAIN_TOP, 5.0), (FORE_Z, FORE_TOP, 5.0)):
        plate(b, carve(rect(x - 6.6, x + 6.6, z - hz, z + hz + (1.0 if z == MAIN_Z else 0.0)), []), y, 0.8, DECK)
        for s in (-1.0, 1.0):
            _rail(b, "z", x + s * 6.3, z - hz, z + hz, y, 3.0)
            b.box([x + s * 4.4, y - 2.0, z], [0.6, 5.4, 0.6], TIMBER_DARK, r=[0.0, 0.0, s * 0.85], collide=False)
        b.box([x + 5.4, y + 0.6, z + 3.6], [1.0, 1.2, 1.0], LAMP, material="neon", collide=False)
    b.box([x, MAIN_TOP + 14.0, MAIN_Z], [6.0, 3.0, 6.0], TIMBER_LIGHT, collide=False)              # the crow's nest
    b.box([x, MAIN_TOP + 15.7, MAIN_Z], [5.2, 0.4, 5.2], SNOW, collide=False)
    # the shrouds: from the rail up to the tops, tarred rope with rungs
    for z, y, w, rail_top in ((MAIN_Z, MAIN_TOP, 15.4, 22.0), (FORE_Z, FORE_TOP, 13.4, 22.0)):
        for s in (-1.0, 1.0):
            run, rise = w - 6.8, y - 0.6 - rail_top
            slant = math.atan2(run, rise)
            for dz in (-4.0, -1.4, 1.4, 4.0):
                if z == MAIN_Z and s < 0 and dz < 0:
                    continue
                b.box([x + s * (6.8 + run / 2.0), rail_top + rise / 2.0, z + dz], [0.16, math.hypot(run, rise), 0.16], TAR,
                      r=[0.0, 0.0, s * slant], collide=False)
            for k in range(8):
                f = (k + 0.7) / 8.4
                lo = 0.0 if z == MAIN_Z and s < 0 else -4.2
                b.box([x + s * (w - run * f), rail_top + rise * f, z + (lo + 4.2) / 2.0], [0.14, 0.14, 4.2 - lo], TAR,
                      r=[0.0, 0.002, 0.0], collide=False)
    RIGS["dress"] = [(x, 30.6, -78.2), (x, 78.4, FORE_Z), (x, 88.4, MAIN_Z), (x, 64.4, MIZZEN_Z), (x, 34.0, -206.0)]
    RIGS["ensign"] = (x, 33.0, -206.2)
    b.box([x, 33.6, -206.2], [0.4, 3.6, 0.4], TIMBER_DARK, collide=False)
    RIGS["rag"] = [(x + 8.0, 35.6, MAIN_Z + 2.6, 9.0, 11.0), (x - 7.0, 33.2, FORE_Z + 2.6, 8.0, 9.0),
                   (x - 6.0, 52.6, MAIN_Z + 2.6, 8.0, 10.0)]


# ================================================== dressing for the ice
def _crystal(b: ArenaArea, x: float, y: float, z: float, h: float, w: float, yaw: float, lean: float,
             colour: str = "#c8f4ff") -> None:
    """One long crystal of clear ice, leaning: out of reach, so only drawn."""
    s, c = math.sin(yaw), math.cos(yaw)
    mx, mz = x + s * math.sin(lean) * h / 2.0, z + c * math.sin(lean) * h / 2.0
    b.box([mx, y + math.cos(lean) * h / 2.0, mz], [w, h, w], colour, r=[lean, yaw, 0.0], collide=False)
    b.box([x + s * math.sin(lean) * h, y + math.cos(lean) * h, z + c * math.sin(lean) * h], [w * 0.72, w * 0.72, w * 0.72],
          WHITE, r=[lean + 0.78, yaw, 0.6], collide=False)


def _crown(b: ArenaArea, x: float, y: float, z: float, n: int, h: float, seed: int, spread: float = 5.4) -> None:
    """A crown of crystals standing out of a spire."""
    for k in range(n):
        a = math.tau * (k + 0.5 * _hash(seed, k)) / n
        _crystal(b, x + math.sin(a) * spread * 0.86, y + 5.0 * _hash(seed, k, 1.0), z + math.cos(a) * spread * 0.86,
                 h * (0.55 + 0.6 * _hash(seed, k, 2.0)), 1.6 + 1.6 * _hash(seed, k, 3.0), a, 0.35 + 0.4 * _hash(seed, k, 4.0),
                 ("#c8f4ff", "#a3e8ff", "#e2faff")[k % 3])


def _backed(x: float, y: float, z: float) -> bool:
    """Is there ice (or rock) at this spot?"""
    for key in ("berg", "ice", "rock"):
        v = LAND.get(key)
        if v is not None and any(lo <= y <= hi for lo, hi in v.col.get(v.index(x, z), [])):
            return True
    return False


def _veins(b: ArenaArea, x: float, z: float, facing: str, y0: float, y1: float, seed: int, colour: str = GLOW,
           reach: float = 99.0) -> None:
    """Light in the ice: a crack in a berg's face with a glow in it,
    forking as it climbs, no further than ``reach`` to either side."""
    ox, oz = OUT[facing]

    def bar(u0: float, u1: float, v0: float, v1: float) -> None:
        if reach > 90.0 and not all(_backed(x + (u if oz else 0.0) - ox * 0.6, v, z + (u if ox else 0.0) - oz * 0.6)
                                    for u in (u0 + 0.3, u1 - 0.3) for v in (v0 + 0.2, v1 - 0.2)):
            return
        u, v = (u0 + u1) / 2.0, (v0 + v1) / 2.0
        b.box([x + (u if oz else 0.0) + ox * 0.03, v, z + (u if ox else 0.0) + oz * 0.03],
              [u1 - u0, v1 - v0, 0.2] if oz else [0.2, v1 - v0, u1 - u0], colour, material="neon", collide=False)
    y, u = y0, 0.0
    k = 0
    while y < y1 - 0.3:
        h = 2.0 + 2.6 * _hash(seed, k, 1.0)
        h = min(h, y1 - y)
        bar(u - 0.25, u + 0.25, y - 0.05, y + h + 0.05)
        step = (0.9 if _hash(seed, k, 2.0) > 0.5 else -0.9) * (0.6 + _hash(seed, k, 3.0))
        if abs(u + step) > reach:
            step = -step
        if y + h < y1 - 0.3:
            bar(min(u, u + step) - 0.25, max(u, u + step) + 0.25, y + h - 0.225, y + h + 0.225)
        y, u, k = y + h, u + step, k + 1


def _icicles(b: ArenaArea, x0: float, z0: float, x1: float, z1: float, y: float, n: int, seed: int, big: float = 1.0) -> None:
    """Icicles along an edge, hanging from ``y``."""
    for k in range(n):
        f = (k + 0.5) / n
        h = big * (1.4 + 3.2 * _hash(seed, k) ** 2)
        b.cone([x0 + (x1 - x0) * f, y - h / 2.0 + 0.05, z0 + (z1 - z0) * f], [0.5 + 0.2 * h * 0.4, h, 0.5 + 0.2 * h * 0.4],
               "#d8f6ff", r=[math.pi, 0.0, 0.0], collide=False)


def _bergs(b: ArenaArea) -> None:
    """What stands and shines on the Sisters and the Arch: crystals on the
    spires, light in the cracks, lanterns round the high road, flags strung
    from one to the next; the candles in the middle one; the Arch's grotto."""
    x = SHIP_X
    for k, zc in enumerate(SISTER_Z):
        _crown(b, x, 47.0 if k != 1 else 56.0, zc, 7, 15.0 if k != 1 else 19.0, 40 + k)
        for s in (-1.0, 1.0):
            _veins(b, x + s * 15.0, zc + 3.0 * s, "x+" if s > 0 else "x-", 20.0, 33.0, 60 + k * 3 + int(s), GLOW)
            _veins(b, x + 4.0 * s, zc + s * 15.0, "z+" if s > 0 else "z-", 24.0, 33.4, 80 + k * 3 + int(s), GLOW_DEEP)
            _veins(b, x + s * 5.0, zc, "x+" if s > 0 else "x-", 36.0, 45.0, 90 + k * 3 + int(s), GLOW)
        for dx, dz in ((-12.6, -12.6), (12.6, -12.6), (-12.6, 12.6), (12.6, 12.6)):
            b.box([x + dx, LEDGE + 2.4, zc + dz], [0.6, 4.8, 0.6], TIMBER_DARK)
            b.box([x + dx, LEDGE + 5.4, zc + dz], [1.1, 1.3, 1.1], LAMP, material="neon", collide=False)
            b.box([x + dx, LEDGE + 6.25, zc + dz], [1.5, 0.4, 1.5], IRON, collide=False)
            _pool(b, x + dx * 0.8, zc + dz * 0.8, LEDGE, 5.0)
        b.mark("perch", x + 11.0, LEDGE, zc)
        if k < 2:
            RIGS["flags"].append(((x - 12.6, LEDGE + 5.0, zc + 12.6), (x - 12.6, LEDGE + 5.0, SISTER_Z[k + 1] - 12.6), 12))
            RIGS["flags"].append(((x + 12.6, LEDGE + 5.0, zc + 12.6), (x + 12.6, LEDGE + 5.0, SISTER_Z[k + 1] - 12.6), 12))
    for z0, z1 in ((SISTER_Z[0] + 15.0, SISTER_Z[1] - 15.0), (SISTER_Z[1] + 15.0, SISTER_Z[2] - 15.0),
                   (SISTER_Z[2] + 15.0, ARCH[2])):
        _rope_bridge(b, "z", x, z0, z1, LEDGE, LEDGE, sag=1.6)
    # the middle Sister's tunnel: hundreds of candles, one for every day the
    # sun has been away
    rng = random.Random(9)
    for k in range(40):
        s = -1.0 if k % 2 else 1.0
        cx = x - 19.0 + 38.0 * rng.random()
        row = rng.choice((0.0, 0.0, 0.7, 1.4))
        h = rng.uniform(0.6, 1.5)
        b.box([cx, FLOE + row + h / 2.0, s * (9.4 - row * 0.4)], [0.36, h, 0.36], CREAM, collide=False)
        b.box([cx, FLOE + row + h + 0.2, s * (9.4 - row * 0.4)], [0.26, 0.42, 0.26], LAMP, material="neon", collide=False)
    for s in (-1.0, 1.0):
        slab(b, rect(x - 20.0, x + 20.0, min(s * 8.8, s * 10.0), max(s * 8.8, s * 10.0)), FLOE + 0.7, 0.7, ICE_PALE)
        slab(b, rect(x - 20.0, x + 20.0, min(s * 9.3, s * 10.0), max(s * 9.3, s * 10.0)), FLOE + 1.4, 0.7, "#c8f4ff")
        _icicles(b, x + s * 25.0, -4.0, x + s * 25.0, 4.0, 20.0, 7, 31 + int(s), 1.4)
    _board(b, x + 28.0, -13.0, FLOE, 9.0, 3.6, "ONE CANDLE FOR EVERY DAY WITHOUT THE SUN", "x+", "#1f2f5a", CREAM)
    for k in range(3):
        _pool(b, x - 12.0 + 12.0 * k, 0.0, FLOE, 9.0)
    # the Arch: icicles in its mouth, light in its walls, the crest's rail
    for s, fx in ((-1.0, ARCH[0]), (1.0, ARCH[1])):
        _icicles(b, fx, 146.0, fx, 154.0, CROWN, 8, 50 + int(s), 2.0)
        _icicles(b, fx, 137.0, fx, 144.0, 21.0, 6, 52 + int(s), 1.4)
        _icicles(b, fx, 156.0, fx, 163.0, 21.0, 6, 54 + int(s), 1.4)
    for k, dx in enumerate((-18.0, -6.0, 6.0, 18.0)):
        for s in (-1.0, 1.0):
            _veins(b, x + dx, 150.0 + s * 20.0, "z-" if s > 0 else "z+", 4.0, 12.4, 100 + k * 2 + int(s),
                   (GLOW, GLOW_GREEN, GLOW, GLOW_DEEP)[k])
            _pool(b, x + dx, 150.0 + s * 14.0, ICE, 7.0, "ice")
    for z in range(100, 176, 15):
        b.box([-196.6, LEDGE + 1.7, float(z)], [0.6, 3.4, 0.6], TIMBER_DARK)
        b.box([-196.6, LEDGE + 4.1, float(z)], [1.1, 1.3, 1.1], LAMP, material="neon", collide=False)
        b.box([-196.6, LEDGE + 4.95, float(z)], [1.5, 0.4, 1.5], IRON, collide=False)
        _pool(b, -201.0, float(z), LEDGE, 6.0)
    b.mark("perch", -210.0, LEDGE, 150.0)
    b.mark("perch", -200.6, LEDGE, 128.0)
    # its grotto, and the stair down to the caves
    slab(b, rect(-220.0, -215.0, 100.0, 130.0), FLOE + 0.3, 0.3, TIMBER_LIGHT)
    slab(b, rect(-205.0, -190.0, 100.0, 130.0), FLOE + 0.3, 0.3, TIMBER_LIGHT)
    slab(b, rect(-215.0, -205.0, 100.0, 105.0), FLOE + 0.3, 0.3, TIMBER_LIGHT)
    flight(b, "z", 129.8, 105.2, -214.6, -205.4, CAVE, FLOE + 0.3, TIMBER_LIGHT, fill=CAVE - 1.9)
    _rail(b, "z", -204.8, 106.0, 129.6, FLOE + 0.3, 3.4)
    _rail(b, "z", -215.2, 106.0, 129.6, FLOE + 0.3, 3.4)
    for cx, cz in ((-198.0, 105.0), (-198.0, 122.0), (-217.4, 115.0)):
        _hung(b, cx, 15.0, cz)
    b.box([-191.4, FLOE + 1.8, 104.0], [2.4, 3.0, 6.0], TIMBER)
    b.box([-191.4, FLOE + 3.6, 104.0], [2.0, 0.6, 5.4], RED)
    _sign(b, -180.0, 16.6, 115.0, 10.8, 2.4, "TO THE CAVES", "x+", "#1f4a8a", CREAM)
    _sign(b, -200.0, 15.0, 135.0, 9.0, 2.0, "TO THE CAVES", "z+", "#1f4a8a", CREAM)
    for z in (-133.0 + 270.0, 118.0):
        _hung(b, -200.0, ROOF, z)


# ================================================================== Solvik
def _boat(b: ArenaArea, x: float, z: float, along: str, colour: str, name: str, y: float = ICE, f: float = 1.0) -> None:
    """A fishing smack frozen in for the winter: a hull you can climb onto,
    a wheelhouse with its light on, a mast."""
    def put(u: float, yy: float, w: float, su: float, sy: float, sw: float, c: str, **kw) -> None:
        if along == "x":
            b.box([x + u * f, y + yy, z + w], [su, sy, sw], c, **kw)
        else:
            b.box([x + w, y + yy, z + u * f], [sw, sy, su], c, **kw)
    put(0.0, 1.2, 0.0, 18.0, 2.4, 6.4, colour)
    put(0.0, 3.0, 0.0, 19.0, 1.2, 7.4, WHITE)
    put(10.4, 2.0, 0.0, 2.8, 3.2, 4.6, colour)
    put(12.4, 2.8, 0.0, 1.4, 2.6, 2.4, WHITE)
    put(0.0, 3.8, 0.0, 17.0, 0.4, 6.0, SNOW, studs=True)
    put(-4.6, 6.8, 0.0, 5.6, 5.6, 5.0, WHITE)
    put(-4.6, 9.9, 0.0, 6.6, 0.6, 6.0, colour)
    put(-4.6, 10.4, 0.0, 6.0, 0.4, 5.4, SNOW, collide=False)
    put(-1.7, 7.6, 0.0, 0.2, 2.0, 3.8, WINDOW, material="neon", collide=False)
    put(4.0, 9.0, 0.0, 0.5, 10.0, 0.5, TIMBER_DARK)
    put(4.0, 12.6, 0.0, 0.3, 0.3, 5.0, TIMBER_DARK, collide=False)
    put(4.0, 14.4, 0.0, 0.9, 0.9, 0.9, LAMP, material="neon", collide=False)
    turn = 0.0 if along == "x" else math.pi / 2.0
    for s in (-1.0, 1.0) if name else ():
        ox, oz = (0.0, s * 3.75) if along == "x" else (s * 3.75, 0.0)
        b.box([x + ox + (6.0 * f if along == "x" else 0.0), y + 3.0, z + oz + (0.0 if along == "x" else 6.0 * f)],
              [5.0, 1.0, 0.1], WHITE, r=[0.0, turn if s > 0 else turn + math.pi, 0.0], collide=False,
              decal=sign_decal(name, WHITE, INK, 5.0))
    r = rect(x - 13.5, x + 13.5, z - 4.5, z + 4.5) if along == "x" else rect(x - 4.5, x + 4.5, z - 13.5, z + 13.5)
    _keep(r)


def _solvik(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """Solvik: the port the Harbour line starts from.  Bright board houses
    in two rows up the hill, cabins on piles over the harbour ice, the
    church with its lit steeple, the shop, the post; fishing boats frozen in
    until spring, racks of drying fish, a fridge plugged in outside."""
    y1, y2 = 8.0, 16.0
    _house(b, rect(-396.0, -374.0, -223.0, -209.0), y1, 10.0, RED, "#4a3a52", "z+", enter=True, sign="POLAR POST", tiers=4,
           seed=1, windows=2, side_windows=0)
    _house(b, rect(-369.0, -344.0, -223.0, -209.0), y1, 10.4, OCHRE, "#5a3a34", "z+", enter=True, sign="SOLVIK HANDEL",
           sign_bg="#1f4a8a", sign_fg=CREAM, seed=2, windows=2, side_windows=0)
    _house(b, rect(-329.0, -317.0, -223.0, -209.0), y1, 9.0, TEAL, "#3a3a52", "z+", seed=3, windows=2)
    _house(b, rect(-311.0, -297.0, -223.0, -209.0), y1, 9.0, RED, "#4a3a52", "z+", enter=True, sign="BAIT & BUNS", seed=0,
           windows=2, side_windows=0)
    _house(b, rect(-293.0, -279.0, -223.0, -209.0), y1, 9.0, OCHRE, "#5a3a34", "z+", seed=1, windows=2)
    _house(b, rect(-265.0, -251.0, -223.0, -209.0), y1, 9.0, BLUE, "#3a3a52", "z+", enter=True, sign="MITTENS", seed=2,
           windows=2, side_windows=0)
    _house(b, rect(-248.5, -237.5, -223.0, -211.0), y1, 8.0, RED, "#4a3a52", "z+", seed=3, windows=2)
    for r, c, roof, s in ((rect(-373.0, -355.0, -247.0, -232.0), BLUE, "#3a3a52", 1), (rect(-328.0, -310.0, -247.0, -232.0), WHITE, "#7a2f2a", 2),
                          (rect(-305.0, -287.0, -247.0, -232.0), PINK, "#4a3a52", 3), (rect(-262.0, -244.0, -247.0, -232.0), TEAL, "#5a3a34", 0)):
        _house(b, r, y2, 10.0, c, roof, "z+", seed=s, windows=4)
    # the church, up at the west end
    building(b, rect(-396.0, -380.0, -247.0, -233.0), y2, 12.0, WHITE, t=1.2, roof_colour="#3a3a52", floor_colour=TIMBER,
             doors={"z+": [(-391.0, -385.0, y2 + 8.4)]}, lights=LAMP, roof_t=0.8, studs_roof=False)
    _snowy(b, rect(-396.0, -380.0, -247.0, -236.5), y2 + 12.8, "#3a3a52", "z", 4, 1.9)
    b.box([-388.0, y2 + 19.8, -234.0], [7.0, 14.0, 4.6], WHITE)
    for k in range(4):
        b.box([-388.0, y2 + 27.6 + k * 2.4, -234.0], [6.6 - k * 1.7, 2.4, 4.8 - k * 1.1], "#3a3a52", collide=False)
    b.box([-388.0, y2 + 38.4, -234.0], [0.4, 3.2, 0.4], GOLD, collide=False)
    b.box([-388.0, y2 + 38.8, -234.0], [1.6, 0.4, 0.4], GOLD, collide=False)
    _panel(b, -388.0, y2 + 23.0, -231.7, 3.4, 3.4, "pn_clock", "z+", "#c8a878", neon=True)
    _sill(b, rect(-396.0, -380.0, -247.0, -233.0), "z+", (-391.0, -385.0), y2, TIMBER, 1.2)
    for s in (-1.0, 1.0):
        _window(b, -388.0 + s * 5.4, y2 + 6.0, -233.0, "z+", 2, 2.4, 5.6)
        for k in range(3):
            b.box([-388.0 + s * 4.4, y2 + 1.2, -236.6 - k * 3.0], [4.6, 0.5, 1.4], TIMBER_LIGHT)
            b.box([-388.0 + s * 4.4, y2 + 0.7, -236.6 - k * 3.0], [4.0, 0.6, 0.8], TIMBER_DARK)
    b.box([-388.0, y2 + 1.7, -245.2], [5.0, 2.6, 1.6], WHITE)
    for dx in (-1.6, 0.0, 1.6):
        b.box([-388.0 + dx, y2 + 3.5, -245.2], [0.4, 1.0, 0.4], LAMP, material="neon", collide=False)
    _keep(rect(-399.0, -378.0, -249.0, -230.0))
    # the ways up from street to street, the rail along the upper one
    for x0, x1 in ((-340.0, -332.0), (-276.0, -268.0)):
        flight(b, "z", -212.0, -225.0, x0, x1, y1, y2, TIMBER_LIGHT, fill=y1)
        for xx in (x0 - 0.3, x1 + 0.3):
            for k in range(3):
                zz = -213.0 - k * 5.4
                yy = y1 + (y2 - y1) * (-212.0 - zz) / 13.0
                b.box([xx, yy + 2.0, zz], [0.5, 4.6, 0.5], TIMBER_DARK)
        _keep(rect(x0 - 2.0, x1 + 2.0, -230.0, -206.0))
    for a, c in ((-377.0, -341.0), (-331.0, -277.0), (-267.0, -236.0)):
        _rail(b, "x", -225.6, a, c, y2, 3.0, WHITE)
    # the boardwalk over the harbour, on its piles
    slab(b, rect(-315.0, -236.0, -205.0, -198.0), y1, 0.8, TIMBER_LIGHT, studs=True)
    for k in range(10):
        x = -313.0 + k * 8.4
        b.box([x, (ICE + y1 - 0.8) / 2.0, -199.0], [1.1, y1 - 0.8 - ICE, 1.1], TAR)
        b.box([x, ICE + 0.5, -199.0], [2.2, 1.0, 2.2], SNOW, collide=False)
    _rail(b, "x", -198.4, -314.6, -290.0, y1, 3.0, WHITE)
    _rail(b, "x", -198.4, -284.0, -236.4, y1, 3.0, WHITE)
    flight(b, "z", -189.6, -198.0, -290.0, -284.0, ICE, y1, TIMBER_LIGHT, fill=ICE)
    slab(b, rect(-315.4, -314.6, -198.0, -141.0), QUAY + 0.5, 3.6, TIMBER_DARK)                   # the quay's edge
    for k in range(4):
        b.box([-314.0, 4.6, -194.0 + k * 10.0], [1.2, 5.6, 1.2], TAR)
    _keep(rect(-317.0, -234.0, -210.0, -196.0))
    _keep(rect(-292.0, -282.0, -198.0, -186.0))
    # frozen in till spring
    _boat(b, -296.0, -178.0, "x", RED, "ODDNY")
    _boat(b, -262.0, -188.0, "x", BLUE, "HOPE II", f=-1.0)
    _boat(b, -303.0, -190.0, "x", "#3f9a4a", "", f=-1.0)
    # the quay: crates, a derrick, the thermometer, the racks of fish
    for k, (x, z, s) in enumerate(((-321.0, -196.0, 4.0), (-325.4, -196.4, 3.2), (-321.2, -191.6, 3.0), (-345.0, -198.0, 4.0),
                                   (-349.4, -198.2, 3.0), (-378.0, -198.0, 3.6))):
        _crate(b, x, z, QUAY, s, (TIMBER_LIGHT, "#c86a3a", "#3a8aa8")[k % 3])
    _crate(b, -345.0, -198.0, QUAY + 4.4, 2.6, "#c86a3a")
    for k, (x, z) in enumerate(((-333.0, -197.0), (-336.4, -197.4), (-334.6, -194.0), (-384.0, -197.0), (-387.2, -197.0))):
        _drum(b, x, z, QUAY, (RED, OCHRE, TEAL)[k % 3])
    b.box([-319.6, QUAY + 8.0, -184.0], [1.4, 16.0, 1.4], TIMBER_DARK)
    b.box([-313.6, QUAY + 16.4, -184.0], [14.0, 1.0, 1.0], TIMBER, collide=False)
    b.box([-307.4, QUAY + 12.6, -184.0], [0.2, 7.0, 0.2], TAR, collide=False)
    b.box([-307.4, QUAY + 8.4, -184.0], [3.0, 2.4, 3.0], "#c86a3a", collide=False)
    b.box([-319.6, QUAY + 0.7, -184.0], [4.0, 1.4, 4.0], TIMBER)
    _panel(b, -354.0, QUAY + 9.0, -201.0, 5.0, 14.0, "pn_thermo", "z+", WHITE, thick=0.8, solid=True)
    b.box([-354.0, QUAY + 1.0, -201.4], [6.4, 2.0, 1.6], TIMBER_DARK)
    for k in range(3):
        x0 = -392.0 + k * 21.0
        for xx in (x0, x0 + 17.0):
            for s in (-1.0, 1.0):
                b.box([xx, QUAY + 4.6, -136.0 + s * 2.4], [0.7, 9.2, 0.7], TIMBER_DARK)
            b.box([xx, QUAY + 9.0, -136.0], [0.6, 0.6, 5.6], TIMBER_DARK, collide=False)
        for s in (-1.0, 1.0):
            b.box([x0 + 8.5, QUAY + 9.4, -136.0 + s * 1.8], [18.6, 0.4, 0.4], TIMBER, collide=False)
            for j in range(14):
                b.box([x0 + 1.4 + j * 1.1, QUAY + 8.2, -136.0 + s * 1.8], [0.5, 2.1, 0.3], ("#d8dcf0", "#e8c89a", "#c8b8a0")[(j + k) % 3],
                      collide=False)
        _keep(rect(x0 - 2.0, x0 + 19.0, -141.0, -131.0))
    # a fridge, plugged in, outside the shop; and why
    b.box([-341.6 - 1.0, y1 + 3.4, -206.4], [3.4, 6.8, 3.0], WHITE)
    b.box([-342.6, y1 + 7.0, -206.4], [3.2, 0.4, 2.8], SNOW, collide=False)
    _sign(b, -344.6, y1 + 5.6, -208.7, 0.1, 0.1, " ", "z+")
    b.parts.pop()
    RIGS["fridge"] = (-342.6, y1, -204.9)
    # the lamps along both streets and the quay
    for x, z, y in ((-358.0, -206.4, y1), (-314.0, -207.4, y1), (-277.6, -206.6, y1), (-240.0, -206.6, y1), (-384.0, -228.0, y2),
                    (-348.0, -228.4, y2), (-306.0, -228.4, y2), (-264.8, -228.4, y2), (-392.0, -190.0, QUAY), (-350.0, -186.0, QUAY),
                    (-326.0, -178.0, QUAY), (-392.0, -147.0, QUAY), (-330.0, -131.0, QUAY)):
        _lamp(b, x, z, y, 9.0, 6.0 if y != QUAY else 9.0)
    RIGS["strings"] = RIGS.get("strings", []) + [
        ((-358.0, y1 + 9.4, -206.4), (-314.0, y1 + 9.4, -207.4)), ((-314.0, y1 + 9.4, -207.4), (-277.6, y1 + 9.4, -206.6)),
        ((-277.6, y1 + 9.4, -206.6), (-240.0, y1 + 9.4, -206.6)), ((-392.0, QUAY + 9.4, -190.0), (-350.0, QUAY + 9.4, -186.0)),
        ((-350.0, QUAY + 9.4, -186.0), (-326.0, QUAY + 9.4, -178.0))]
    # inside: the post's pigeonholes, the shop's shelves, the bun counter, the wool
    for x0, x1, kind in ((-396.0, -374.0, 0), (-369.0, -344.0, 1), (-311.0, -297.0, 2), (-265.0, -251.0, 3)):
        mid = (x0 + x1) / 2.0
        b.box([mid, y1 + 2.1, -218.2], [x1 - x0 - 6.0, 3.4, 2.0], TIMBER_DARK)
        b.box([mid, y1 + 3.95, -218.2], [x1 - x0 - 5.4, 0.3, 2.6], DECK)
        for k in range(3):
            b.box([mid, y1 + 3.2 + k * 2.0, -221.2], [x1 - x0 - 3.4, 0.3, 1.2], TIMBER_LIGHT)
            n = int((x1 - x0 - 4.0) // 1.7)
            for j in range(n):
                c = ((CREAM, "#c86a3a", CREAM, "#d8dcf0"), (RED, TEAL, OCHRE, BLUE), ("#d8a058", "#c8884a", "#e8c078", "#d8a058"),
                     (PINK, TEAL, OCHRE, RED))[kind][(j * 3 + k) % 4]
                b.box([x0 + 2.8 + j * 1.7, y1 + 3.9 + k * 2.0, -221.2], [1.1, 1.0, 0.9], c, collide=False)
        RIGS["folk"].append(((mid, y1 + 0.4, -219.8), "keeper"))
    # the signpost by the platform
    b.box([-318.4, QUAY + 5.0, -156.0], [0.7, 10.0, 0.7], TAR)
    for k, (text, c) in enumerate((("SUNRISE 9 WEEKS", OCHRE), ("SOUTH POLE 20015 KM", TEAL), ("SPARE MITTENS 40 M", RED))):
        b.box([-318.4 + (0.9 if k % 2 else -0.9), QUAY + 9.2 - k * 1.7, -155.5], [8.0, 1.4, 0.3], c, collide=False,
              decal=sign_decal(text, c, WHITE, 8.0 / 1.4), r=[0.0, 0.12 if k % 2 else -0.12, 0.0])
    _keep(rect(-323.0, -314.0, -158.0, -153.0))
    RIGS["folk"] += [((-352.0, QUAY, -192.0), "stroll", (-324.0, QUAY, -172.5)), ((-376.0, y1, -205.6), "stroll", (-344.0, y1, -205.8)),
                     ((-304.0, y1, -202.0), "stroll", (-244.0, y1, -202.0)), ((-296.6, ICE + 4.0, -178.0), "deckhand")]


# ================================================= the light, the dog yard
def _light(b: ArenaArea, land: Land) -> None:
    """Cape Light on its hill: a striped tower of blocks, the lamp turning,
    a timber deck round its foot with a stair at either end; the keeper's
    cottage."""
    y = PADS["light"]
    x, z = -360.0, 0.0
    b.box([x, y + 5.0, z], [12.0, 10.0, 12.0], "#8a92b4")
    for k, c in enumerate((WHITE, RED, WHITE, RED)):
        w = 10.0 - k * 0.7
        b.box([x, y + 10.0 + 4.0 + k * 8.0, z], [w, 8.0, w], c)
    top = y + 42.0
    slab(b, rect(x - 6.0, x + 6.0, z - 6.0, z + 6.0), top + 0.8, 0.8, IRON)
    _rail(b, "x", z - 5.7, x - 6.0, x + 6.0, top + 0.8, 2.6, WHITE)
    _rail(b, "x", z + 5.7, x - 6.0, x + 6.0, top + 0.8, 2.6, WHITE)
    b.box([x, top + 3.6, z], [4.6, 5.6, 4.6], LAMP, material="neon", collide=False)
    for dx in (-2.4, 2.4):
        for dz in (-2.4, 2.4):
            b.box([x + dx, top + 3.6, z + dz], [0.4, 5.6, 0.4], IRON, collide=False)
    for k in range(3):
        b.box([x, top + 7.0 + k * 1.2, z], [7.0 - k * 2.2, 1.2, 7.0 - k * 2.2], RED, collide=False)
    b.box([x, top + 10.3, z], [2.0, 0.5, 2.0], SNOW, collide=False)
    RIGS["beam"] = (x, top + 3.6, z)
    deck = y + 10.0
    for r in carve(rect(x - 12.0, x + 12.0, -10.0, 10.0), [rect(x - 6.0, x + 6.0, -6.0, 6.0)]):
        slab(b, r, deck, 0.8, TIMBER_LIGHT, studs=True)
    for dx in (-11.4, 11.4):
        for dz in (-9.4, 9.4):
            b.box([x + dx, y + 4.6, dz], [0.9, 9.2, 0.9], TIMBER_DARK)
    _rail(b, "x", -9.7, x - 12.0, x + 12.0, deck, 3.0, WHITE)
    _rail(b, "x", 9.7, x - 12.0, x + 12.0, deck, 3.0, WHITE)
    _rail(b, "z", x - 11.7, -9.4, 9.4, deck, 3.0, WHITE)
    _rail(b, "z", x + 11.7, -4.4, 4.4, deck, 3.0, WHITE)
    for s in (-1.0, 1.0):
        flight(b, "x", x + 12.0 + 12.0, x + 12.0, min(s * 4.8, s * 9.8), max(s * 4.8, s * 9.8), y, deck, TIMBER_LIGHT, fill=y)
        _lamp(b, x + 20.0, s * 14.0, y, 9.0, 8.0)
    b.mark("perch", x + 9.0, deck, 0.0)
    _house(b, rect(-392.0, -379.0, -7.0, 7.0), y, 8.6, WHITE, "#7a2f2a", "x+", seed=1, windows=2)
    _keep(rect(x - 14.0, x + 27.0, -13.0, 13.0))
    RIGS["sledges"] = [(-334.0, -22.0), (-318.0, -30.0), (-300.0, -40.0), (-280.0, -48.0), (-256.0, -52.0)]
    for k, (px, pz) in enumerate(RIGS["sledges"][:-1]):
        for s in (-1.0, 1.0):
            gx, gz = px + 4.0 * s * 0.4, pz + 6.5 * s
            g = land.height(gx, gz)
            b.box([gx, g + 2.0, gz], [0.4, 4.0, 0.4], RED if (k + int(s)) % 2 else WHITE)


def _dogyard(b: ArenaArea, land: Land) -> None:
    """The dog yard: the musher's cabin, kennels in rows with a husky on
    every roof (the client's), a sled in its traces."""
    y = PADS["dogs"]
    _house(b, rect(-313.0, -297.0, -11.0, 11.0), y, 9.0, "#a8643a", "#3a3a52", "x+", enter=True, sign="DOGS 14  SLEDS 1", seed=0,
           windows=2, side_windows=0, along="z")
    b.box([-309.0, y + 2.0, -6.0], [5.0, 3.2, 4.0], TIMBER_DARK)
    b.box([-309.0, y + 1.6, 6.0], [4.0, 2.4, 6.6], BLUE)
    b.cyl([-301.4, y + 2.4, 8.2], [3.0, 4.0, 3.0], IRON, material="metal")
    for k in range(8):
        kx, kz = -286.0 + (k % 4) * 7.4, -14.0 if k < 4 else 14.0
        c = (RED, OCHRE, TEAL, BLUE)[(k * 3 + k // 4) % 4]
        b.box([kx, y + 1.5, kz], [4.4, 3.0, 4.4], c)
        b.box([kx, y + 3.2, kz], [5.2, 0.5, 5.2], TIMBER_DARK)
        b.box([kx, y + 3.65, kz], [4.8, 0.4, 4.8], SNOW, collide=False)
        s = 1.0 if kz < 0 else -1.0
        b.box([kx, y + 1.2, kz + s * 2.22], [1.8, 2.0, 0.08], INK, collide=False)
        RIGS["dogs"].append((kx, y + 3.85, kz, 0.0 if s > 0 else math.pi, k))
        _keep(rect(kx - 3.4, kx + 3.4, kz - 3.4, kz + 3.4))
    for dx in (-3.0, 3.0):
        b.box([-280.0 + dx, y + 0.5, 0.0], [0.4, 0.4, 0.4], TIMBER, collide=False)
        b.parts.pop()
    b.box([-284.0, y + 1.5, 0.0], [9.0, 0.4, 3.0], TIMBER_LIGHT)
    for s in (-1.0, 1.0):
        b.box([-283.4, y + 0.2, s * 1.4], [11.0, 0.4, 0.4], TIMBER_DARK)
        for dx in (-3.4, 0.0, 3.4):
            b.box([-284.0 + dx, y + 0.85, s * 1.4], [0.4, 0.9, 0.4], TIMBER_DARK, collide=False)
        b.box([-288.6, y + 3.0, s * 1.2], [0.4, 3.0, 0.4], TIMBER_DARK)
    b.box([-288.6, y + 4.6, 0.0], [0.4, 0.4, 2.9], TIMBER_DARK, collide=False)
    b.box([-284.4, y + 2.3, 0.0], [5.0, 1.2, 2.4], "#c8a07a", collide=False)
    for x, z in ((-294.0, -14.0), (-262.0, -8.0), (-262.0, 8.0)):
        _lamp(b, x, z, y, 8.0, 7.0)
    _keep(rect(-292.0, -276.0, -4.0, 4.0))
    RIGS["folk"].append(((-292.0, y, 6.0), "musher"))


# =================================================================== Siida
def _tent(b: ArenaArea, x: float, z: float, y: float, r: float, h: float, cloth: str, band: str, facing: str = "x+") -> None:
    """A herders' tent, shut: canvas going up in steps to the poles, a
    band of colour round it, the door flap laced."""
    n = 9
    h = 15.0
    lit = ("#c8812e", "#bd7628", "#b06b24", "#a26020", "#93551d", "#83491a", "#723e17", "#603414", "#4e2a12")
    for i in range(n):
        w = 2.0 * r * (1.0 - i / (n + 0.5))
        if i == 2:
            b.box([x, y + h * (i + 0.5) / n, z], [w, h / n, w], band)
        else:
            b.box([x, y + h * (i + 0.5) / n, z], [w, h / n, w], lit[i], material="neon")
    ox, oz = OUT[facing]
    _panel(b, x + ox * r, y + 1.6, z + oz * r, 3.4, 3.2, "", facing, band, thick=0.24)
    for k in range(5):
        a = k * math.tau / 5.0 + 0.3
        b.box([x + math.sin(a) * 0.9, y + h + 0.9, z + math.cos(a) * 0.9], [0.3, 3.6, 0.3], TIMBER_DARK,
              r=[math.cos(a) * 0.45, 0.0, -math.sin(a) * 0.45], collide=False)
    b.box([x, y + 0.3, z], [2.0 * r + 1.6, 0.6, 2.0 * r + 1.6], SNOW)
    RIGS["smoke"].append((x, y + h + 2.0, z, 0.6))
    _keep(rect(x - r - 1.5, x + r + 1.5, z - r - 1.5, z + r + 1.5))


def _big_tent(b: ArenaArea, x: float, z: float, y: float, r: float, h: float) -> None:
    """The great tent, open to anybody: a ring of canvas stepping in to the
    smoke hole, the fire in the middle of it, hides all round."""
    n = 9
    t = 1.6
    lit = ("#c8812e", "#bd7628", "#b06b24", "#a26020", "#93551d", "#83491a", "#723e17", "#603414", "#4e2a12", "#4e2a12")
    for i in range(n):
        half = r * (1.0 - 0.8 * i / n)
        y0, y1 = y + h * i / n, y + h * (i + 1) / n
        colour = RED if i == 2 else (BLUE if i == 5 else lit[i])
        glow = "" if i in (2, 5) else "neon"
        door = (-4.0, 4.0) if i < 4 else None
        step = r * 0.8 / n
        th = max(t, step + 0.3)
        for s in (-1.0, 1.0):
            b.box([x, (y0 + y1) / 2.0, z + s * (half - th / 2.0)], [2.0 * half, y1 - y0, th], colour, material=glow)
        b.box([x - half + th / 2.0, (y0 + y1) / 2.0, z], [th, y1 - y0, 2.0 * (half - th)], colour, material=glow)
        for a, c in ((-(half - th), door[0]), (door[1], half - th)) if door else ((-(half - th), half - th),):
            if c - a > 0.05:
                b.box([x + half - th / 2.0, (y0 + y1) / 2.0, z + (a + c) / 2.0], [th, y1 - y0, c - a], colour, material=glow)
        for sx in (-1.0, 1.0):
            for sz in (-1.0, 1.0):
                b.box([x + sx * half, (y0 + y1) / 2.0, z + sz * half], [0.5, y1 - y0, 0.5], TIMBER_DARK, collide=False)
    for s in (-1.0, 1.0):
        b.box([x + r - 0.4, y + h * 2.0 / n, z + s * 4.4], [1.0, h * 4.0 / n, 0.8], TIMBER_DARK)
    b.box([x + r - 0.4, y + h * 4.0 / n + 0.3, z], [1.2, 0.7, 9.6], TIMBER_DARK)
    for k in range(6):
        a = k * math.tau / 6.0 + 0.2
        b.box([x + math.sin(a) * 1.6, y + h + 1.2, z + math.cos(a) * 1.6], [0.4, 5.0, 0.4], TIMBER_DARK,
              r=[math.cos(a) * 0.45, 0.0, -math.sin(a) * 0.45], collide=False)
    for k in range(8):
        a = k * math.tau / 8.0
        b.box([x + math.sin(a) * 2.2, y + 0.3, z + math.cos(a) * 2.2], [1.0, 0.6, 1.0], "#8a92b4")
    b.box([x, y + 0.2, z], [3.0, 0.3, 3.0], "#d8602a", material="neon", collide=False)
    RIGS["fires"] = RIGS.get("fires", []) + [(x, y + 0.4, z, 1.0)]
    for s in (-1.0, 1.0):
        b.box([x - 1.0, y + 0.6, z + s * (r - 4.0)], [12.0, 1.2, 2.6], "#a87a52")
        b.box([x - 1.0, y + 1.3, z + s * (r - 4.0)], [11.4, 0.3, 2.4], "#e2d6c2", collide=False)
    b.box([x - r + 3.6, y + 0.6, z], [2.6, 1.2, 12.0], "#a87a52")
    b.box([x - r + 3.6, y + 1.3, z], [2.4, 0.3, 11.4], "#e2d6c2", collide=False)
    RIGS["folk"] += [((x - 3.0, y + 1.3, z - r + 4.0), "fireside", 0.0), ((x + 1.6, y + 1.3, z + r - 4.0), "fireside", math.pi),
                     ((x - r + 3.6, y + 1.3, z + 1.5), "fireside", math.pi / 2.0)]
    RIGS["smoke"].append((x, y + h + 0.4, z, 0.9))
    _keep(rect(x - r - 2.0, x + r + 8.0, z - r - 2.0, z + r + 2.0))


def _storehouse(b: ArenaArea, x: float, z: float, y: float, colour: str) -> None:
    """A log store up on one tall stump, where no wolverine can get at the
    dinner."""
    b.box([x, y + 3.6, z], [2.0, 7.2, 2.0], TIMBER_DARK)
    for a in (0.0, math.pi / 2.0):
        b.box([x, y + 0.6, z], [6.0, 1.0, 1.0], TIMBER_DARK, r=[0.0, a, 0.0])
    b.box([x, y + 7.5, z], [8.4, 0.6, 7.0], TIMBER)
    b.box([x, y + 10.2, z], [7.0, 4.8, 5.6], colour)
    b.box([x + 3.6, y + 9.8, z], [0.2, 3.2, 2.4], TIMBER_DARK, collide=False)
    _snowy(b, rect(x - 3.5, x + 3.5, z - 2.8, z + 2.8), y + 12.6, TIMBER_DARK, "x", 3, 1.2, 0.8)
    b.box([x + 5.4, y + 3.6, z], [0.7, 8.6, 1.4], TIMBER, r=[0.0, 0.0, 0.32], collide=False)
    _keep(rect(x - 5.0, x + 8.0, z - 4.5, z + 4.5))


def _siida(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """Siida: the herders' winter camp, where the other line starts.  The
    great tent with its fire, the family tents, stores on stumps, sleds
    drawn up in a string, the corral with the reindeer in it."""
    _big_tent(b, -374.0, 212.0, PADS["tent0"], 13.0, 21.0)
    for k, (x, z, c, band) in enumerate(((-340.0, 205.0, "#f2e2c0", TEAL), (-318.0, 226.0, "#e8d0b0", RED), (-346.0, 232.0, "#f2e2c0", BLUE),
                                         (-300.0, 204.0, "#e8d0b0", OCHRE))):
        _tent(b, x, z, PADS["tent%d" % (k + 1)], 6.4, 13.0, c, band, ("z-", "x-", "z-", "z-")[k])
    _storehouse(b, -388.0, 190.0, land.height(-388.0, 190.0), "#a8643a")
    _storehouse(b, -322.0, 196.0, land.height(-322.0, 196.0), "#8a5a3a")
    # the string of sleds, lashed and ready
    for k in range(4):
        x, z = -388.0 + k * 10.0, 140.0
        g = QUAY
        b.box([x, g + 1.2, z], [7.4, 0.5, 3.0], TIMBER_LIGHT)
        for s in (-1.0, 1.0):
            b.box([x + 0.4, g + 0.25, z + s * 1.4], [8.8, 0.5, 0.4], TIMBER_DARK)
        b.box([x, g + 2.2, z], [6.0, 1.6, 2.6], (RED, TEAL, OCHRE, BLUE)[k])
        b.box([x, g + 3.15, z], [5.6, 0.4, 2.4], SNOW, collide=False)
        _keep(rect(x - 5.0, x + 5.0, z - 2.5, z + 2.5))
    # the corral
    pts = [(-300.0, 238.0), (-300.0, 214.0), (-284.0, 192.0), (-250.0, 190.0), (-242.0, 208.0), (-242.0, 238.0)]
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(bx - ax, bz - az) / 6.0))
        for i in range(n + 1):
            px, pz = ax + (bx - ax) * i / n, az + (bz - az) * i / n
            if i == n and (bx, bz) != pts[-1]:
                continue
            g = land.height(px, pz)
            b.box([px, g + 2.6, pz], [0.8, 5.2, 0.8], TIMBER_DARK)
            if i < n:
                qx, qz = ax + (bx - ax) * (i + 1) / n, az + (bz - az) * (i + 1) / n
                gq = land.height(qx, qz)
                run = math.hypot(qx - px, qz - pz)
                yaw = math.atan2(qx - px, qz - pz)
                for h in (2.0, 4.2):
                    b.box([(px + qx) / 2.0, (g + gq) / 2.0 + h, (pz + qz) / 2.0], [0.4, 0.5, math.hypot(run, gq - g)], TIMBER_LIGHT,
                          r=[-math.atan2(gq - g, run), yaw, 0.0], collide=False)
    RIGS["herd"] = rect(-298.0, -244.0, 194.0, 238.0)
    _keep(rect(-302.0, -240.0, 188.0, 240.0))
    # a cooking fire in the open, hides on a frame, dwarf birches with snow on
    fx, fz = -350.0, 190.0
    g = land.height(fx, fz)
    for k in range(7):
        a = k * math.tau / 7.0
        b.box([fx + math.sin(a) * 2.0, g + 0.3, fz + math.cos(a) * 2.0], [0.9, 0.6, 0.9], "#8a92b4")
    b.box([fx, g + 0.2, fz], [2.6, 0.3, 2.6], "#d8602a", material="neon", collide=False)
    RIGS["fires"].append((fx, g + 0.4, fz, 0.8))
    RIGS["folk"] += [((fx + 4.4, g, fz), "warming", -math.pi / 2.0), ((fx - 4.2, g, fz + 1.0), "warming", math.pi / 2.0),
                     ((-330.0, QUAY, 186.5), "stroll", (-388.0, QUAY, 186.0))]
    _pool(b, fx, fz, g, 9.0)
    _keep(rect(fx - 7.0, fx + 7.0, fz - 5.0, fz + 5.0))
    for x, z in ((-398.0, 176.0), (-360.0, 184.0), (-326.0, 178.0), (-392.0, 128.0), (-330.0, 131.0)):
        _lamp(b, x + 1.0, z, land.height(x + 1.0, z), 8.0, 8.0)
    n = 0
    while n < 11:
        x, z = rng.uniform(-396.0, -238.0), rng.uniform(170.0, 246.0)
        if blocked_by(KEEP, x, z, 2.0) or _off(x, z) < 16.0:
            continue
        n += 1
        _birch(b, x, z, land.height(x, z), 0.8 + 0.5 * rng.random(), rng)
        _keep(rect(x - 2.0, x + 2.0, z - 2.0, z + 2.0))


def _birch(b: ArenaArea, x: float, z: float, y: float, s: float, rng: random.Random) -> None:
    """A dwarf birch: a white trunk, bare boughs carrying snow."""
    h = 7.0 * s
    b.box([x, y + h / 2.0, z], [0.7, h, 0.7], "#e8e2da")
    for k in range(3):
        b.box([x, y + h * (0.3 + 0.2 * k), z], [0.74, 0.3, 0.74], INK, collide=False)
    for k in range(5):
        a = k * 2.4 + rng.random()
        r = 2.4 * s
        yy = y + h * (0.86 + 0.06 * (k % 3)) + 0.4
        b.box([x + math.sin(a) * r * 0.5, yy, z + math.cos(a) * r * 0.5], [0.3, 0.3, r * 1.3], "#c8bcb4", r=[-0.5, a, 0.0], collide=False)
        b.box([x + math.sin(a) * r * 0.7, yy + 0.9 * s, z + math.cos(a) * r * 0.7], [1.5 * s, 0.7 * s, 1.5 * s], SNOW, r=[0.0, a, 0.0], collide=False)


# ============================================================== Hotel Zero
def _letters(b: ArenaArea, x: float, y: float, z: float, text: str, h: float, facing: str, bg: str = "#0f2a5c",
             fg: str = "#cfe8ff", neon: bool = True) -> None:
    """A name in lights: a board to a letter, lit."""
    pitch = h * 0.84
    run = {"z+": (1.0, 0.0), "z-": (-1.0, 0.0), "x+": (0.0, -1.0), "x-": (0.0, 1.0)}[facing]
    ox, oz = OUT[facing]
    widths = [pitch * (0.55 if ch == " " else 1.0) for ch in text]
    along = -sum(widths) / 2.0
    for ch, step in zip(text, widths):
        if ch != " ":
            c = along + step / 2.0
            b.box([x + run[0] * c + ox * 0.25, y, z + run[1] * c + oz * 0.25], [pitch * 0.93, h, 0.5], bg, r=[0.0, TURN[facing], 0.0],
                  decal=sign_decal(ch, bg, fg, 0.9), material="neon" if neon else "")
        along += step


ICE_WALL = ("#8fdcff", "#a5e6ff", "#7ed4fd")


def _course_wall(b: ArenaArea, axis: str, at: float, t: float, lo: float, hi: float, y0: float, y1: float,
                 holes: Sequence[Tuple[float, float, float, float]] = (), seed: int = 0, course: float = 3.6) -> None:
    """A wall of ice blocks: laid in courses of slightly different blue."""
    n = max(1, int(round((y1 - y0) / course)))
    for k in range(n):
        a, c = y0 + (y1 - y0) * k / n, y0 + (y1 - y0) * (k + 1) / n
        cut = [(h0, h1, max(a - 1.0, bot) if bot > a else a - 1.0, min(c, top)) for h0, h1, bot, top in holes if bot < c - 0.05 and top > a + 0.05]
        holed_wall(b, axis, at, t, lo, hi, a, c, ICE_WALL[(k + seed) % 3], holes=cut)


def _hotel(b: ArenaArea, rng: random.Random) -> None:
    """HOTEL ZERO: built new every winter out of the river's ice.  One great
    vaulted hall: columns with light in them, chandeliers, a rose window of
    coloured ice, the reception desk, two show bedrooms, and in the middle
    of the floor the stair down to the bar."""
    y = TOWN
    f = y + 0.4
    x0, x1, z0, z1 = HALL
    eave = y + 15.0
    # the floor, round the stair's well
    well = rect(-5.0, 5.0, -90.0, -60.0)
    for r in carve(rect(x0 + 2.4, x1 - 2.4, z0 + 2.4, z1 - 2.4), [well]):
        slab(b, r, f, 0.4, "#c8f0ff", studs=True)
    slab(b, rect(-7.0, 7.0, z1 - 2.4, z1), f, 0.4, "#c8f0ff")
    slab(b, rect(-7.0, 7.0, z1, z1 + 3.0), y + 0.2, 0.2, "#c8302a")
    # the walls: a great door, tall windows of coloured ice down both sides
    slots = [(z0 + 7.0 + k * 9.6, z0 + 11.4 + k * 9.6, y + 3.6, y + 12.6) for k in range(5)]
    side_door = (-104.0, -97.0, y - 1.0, y + 9.0)
    for s, x in ((-1.0, x0 + 1.2), (1.0, x1 - 1.2)):
        holes = [h for h in slots if not (h[0] < side_door[1] + 1.0 and h[1] > side_door[0] - 1.0)] + [side_door]
        _course_wall(b, "z", x, 2.4, z0, z1, y, eave, holes, seed=1)
        for k, h in enumerate(slots):
            if h[0] < side_door[1] + 1.0 and h[1] > side_door[0] - 1.0:
                continue
            c = (GLOW, GLOW_GREEN, GLOW_PINK, GLOW_DEEP, VIOLET)[k]
            b.box([x, (h[2] + h[3]) / 2.0, (h[0] + h[1]) / 2.0], [0.7, h[3] - h[2], h[1] - h[0]], c, material="neon")
            for yy in (h[2] + 3.0, h[2] + 6.0):
                b.box([x, yy, (h[0] + h[1]) / 2.0], [0.9, 0.3, h[1] - h[0]], "#d8f6ff", collide=False)
            _pool(b, x + s * 5.0, (h[0] + h[1]) / 2.0, y, 5.0, ("ice", "green", "rose", "ice", "rose")[k])
        slab(b, rect(min(x - 1.2, x + 1.2), max(x - 1.2, x + 1.2), side_door[0], side_door[1]), f, 0.4, "#c8f0ff")
    _course_wall(b, "x", z1 - 1.2, 2.4, x0 + 2.4, x1 - 2.4, y, eave, [(-7.0, 7.0, y - 1.0, y + 13.0), (-24.0, -14.0, y + 3.6, y + 11.6),
                                                                      (14.0, 24.0, y + 3.6, y + 11.6)], seed=2)
    for s in (-1.0, 1.0):
        b.box([s * 19.0, y + 7.6, z1 - 1.2], [10.0, 8.0, 0.7], GLOW, material="neon")
        for k in range(4):
            b.box([s * 19.0 - 3.75 + k * 2.5, y + 7.6, z1 - 1.0], [0.4, 8.0, 0.9], "#d8f6ff", collide=False)
    _course_wall(b, "x", z0 + 1.2, 2.4, x0 + 2.4, x1 - 2.4, y, eave, seed=0)
    # the vault, stepping in to the ridge, and the gables that close it
    steps = 6
    wide = (x1 - x0) / 2.0
    for k in range(steps):
        w0, w1 = wide * (1.0 - k / (steps + 0.4)), wide * (1.0 - (k + 1) / (steps + 0.4))
        top = eave + 2.6 * (k + 1)
        for s in (-1.0, 1.0):
            slab(b, rect(min(s * w0, s * w1), max(s * w0, s * w1), z0, z1), top, 2.6, ICE_WALL[k % 3])
            slab(b, rect(min(s * w0, s * (w1 + 0.1)), max(s * w0, s * (w1 + 0.1)), z0 + 0.4, z1 - 0.4), top + 0.4, 0.4, SNOW, studs=True)
        if k:
            for z in (z0 + 1.2, z1 - 1.2):
                b.box([0.0, top - 1.3 - 2.6, z], [2.0 * w0, 2.6, 2.0], ICE_WALL[(k + 1) % 3])
    w = wide * (1.0 - steps / (steps + 0.4))
    slab(b, rect(-w, w, z0, z1), eave + 2.6 * steps + 0.6, 3.2, ICE_WALL[1])
    for z in (z0 + 1.2, z1 - 1.2):
        b.box([0.0, eave + 2.6 * steps - 1.3, z], [2.0 * w, 2.6, 2.0], ICE_WALL[0])
    # the rose window over the desk end, and the name over the door
    _panel(b, 0.0, y + 12.0, z0 + 2.4, 17.0, 17.0, "pn_rose", "z+", "#8ad0e8", neon=True, thick=0.5)
    b.box([0.0, y + 12.0, z0 - 0.2], [15.0, 15.0, 0.4], GLOW_DEEP, material="neon", collide=False)
    _letters(b, 0.0, eave + 3.4, z1, "HOTEL ZERO", 5.0, "z+")
    b.box([0.0, eave + 0.5, z1 + 0.5], [44.0, 0.6, 1.0], "#d8f6ff")
    _icicles(b, -30.0, z1 + 0.4, 30.0, z1 + 0.4, eave + 0.2, 26, 5)
    _sign(b, 0.0, y + 14.0, z1, 13.0, 1.3, "ROOMS FROM MINUS FIVE", "z+", "#1f4a8a", CREAM)
    # the columns, light inside them
    for s in (-1.0, 1.0):
        for k in range(4):
            z = -61.0 - k * 13.0
            b.box([s * 13.5, y + 1.0, z], [4.6, 1.6, 4.6], "#d8f6ff")
            b.box([s * 13.5, y + 12.6, z], [2.8, 21.6, 2.8], "#8fdcff", material="glass", alpha=0.42)
            b.box([s * 13.5, y + 12.0, z], [1.1, 20.4, 1.1], (GLOW, GLOW_PINK, GLOW_GREEN, GLOW)[k], material="neon", collide=False)
            b.box([s * 13.5, y + 23.0, z], [4.4, 1.2, 4.4], "#d8f6ff")
    # three chandeliers
    for z in (-56.5, -75.0, -96.0):
        top = eave + 2.6 * steps - 2.6
        b.box([0.0, top - 2.6, z], [0.3, 5.2, 0.3], STEEL, collide=False)
        for k, (r, dy) in enumerate(((5.2, 6.4), (3.6, 5.0), (2.0, 3.8))):
            b.box([0.0, top - dy, z], [r * 2.0, 0.4, 0.5], "#d8f6ff")
            b.box([0.0, top - dy + 0.01, z], [0.5, 0.4, r * 2.0], "#d8f6ff")
            for a in range(8):
                t = a * math.tau / 8.0
                px, pz = math.sin(t) * r, z + math.cos(t) * r
                if a % 2 == 0:
                    b.box([px, top - dy + 0.7, pz], [0.45, 1.0, 0.45], LAMP, material="neon", collide=False)
                b.cone([px, top - dy - 0.9, pz], [0.6, 1.6, 0.6], "#e2faff", r=[math.pi, 0.0, 0.0], collide=False)
        _pool(b, 9.0, z, f, 5.0, "ice")
        _pool(b, -9.0, z, f, 5.0, "ice")
    # reception, by the door; the porters' trolley
    b.box([-23.0, f + 1.8, -60.0], [11.0, 3.6, 2.6], "#a5e6ff")
    b.box([-23.0, f + 3.75, -60.0], [11.8, 0.3, 3.4], "#e2faff")
    b.box([-26.4, f + 4.2, -60.0], [0.9, 0.6, 0.9], GOLD, material="metal", collide=False)
    b.box([-22.0, f + 4.1, -60.0], [2.2, 0.3, 1.6], "#7a2418", collide=False)
    _panel(b, -29.6, f + 7.0, -64.5, 6.0, 5.0, "pn_keys", "x+", TIMBER)
    _sign(b, -29.6, f + 10.8, -64.5, 8.0, 1.5, "BRING A COAT", "x+", "#1f4a8a", CREAM)
    b.box([22.0, f + 0.7, -57.0], [5.0, 0.4, 3.0], GOLD, material="metal")
    for dx in (-2.2, 2.2):
        b.box([22.0 + dx, f + 3.0, -57.0], [0.3, 5.0, 0.3], GOLD, material="metal")
    b.box([22.0, f + 5.6, -57.0], [4.7, 0.3, 0.3], GOLD, material="metal", collide=False)
    b.box([21.4, f + 1.9, -57.0], [2.6, 2.0, 2.0], "#7a3a2a")
    b.box([22.0, f + 3.6, -57.0], [2.0, 1.4, 1.6], TEAL)
    # the two show bedrooms, at the far end: beds of ice, hides on them
    for s, c in ((-1.0, GLOW_DEEP), (1.0, GLOW_PINK)):
        _course_wall(b, "z", s * 17.0, 1.2, z0 + 2.4, -96.0, y, y + 9.0, seed=2)
        b.box([s * 23.6, f + 1.2, -101.0], [7.0, 2.4, 8.0], "#a5e6ff")
        b.box([s * 23.6, f + 2.8, -101.0], [6.4, 0.8, 7.4], "#e2d6c2")
        b.box([s * 23.6, f + 3.4, -104.0], [5.0, 0.7, 1.6], WHITE, collide=False)
        b.box([s * 23.6, f + 5.6, -105.3], [8.6, 6.4, 0.6], c, material="neon")
        for k in range(5):
            b.box([s * 23.6 - 4.0 + k * 2.0, f + 9.0 + 1.0 * (2 - abs(k - 2)), -105.2], [1.2, 2.4, 0.8], "#d8f6ff", collide=False)
    b.box([22.0, f + 0.8, -76.0], [8.0, 1.6, 3.0], "#a5e6ff")                                    # a sofa of ice
    b.box([26.4, f + 2.0, -76.0], [1.2, 4.0, 5.0], "#a5e6ff")
    b.box([22.0, f + 1.8, -76.0], [7.6, 0.4, 2.8], "#c8302a", collide=False)
    # round the well of the stair: a balustrade, and what is down there
    for s in (-1.0, 1.0):
        for k in range(7):
            b.box([s * 5.5, f + 1.6, -61.0 - k * 4.7], [0.8, 3.2, 0.8], "#d8f6ff")
        b.box([s * 5.5, f + 3.3, -75.0], [1.0, 0.4, 29.4], "#e2faff")
        b.box([s * 5.5, f + 1.4, -75.0], [0.3, 2.2, 28.6], "#8fdcff", material="glass", alpha=0.35)
    b.box([0.0, f + 1.6, -59.4], [10.0, 3.2, 0.8], "#a5e6ff")
    _sign(b, 0.0, f + 1.8, -59.0, 8.0, 1.7, "ICE BAR  -- DOWN", "z+", "#7a1f5a", CREAM)
    RIGS["folk"] += [((-23.0, f, -62.2), "keeper"), ((18.0, f, -55.6), "porter"), ((9.4, f, -88.0), "stroll", (9.4, f, -57.0)),
                     ((23.6, f + 3.2, -101.6), "sleeper"), ((-9.4, f, -56.0), "stroll", (-9.4, f, -94.0))]
    _keep(rect(x0 - 3.0, x1 + 3.0, z0 - 3.0, z1 + 6.0))


def _plaza(b: ArenaArea, land: Land) -> None:
    """The diamond: where the lines cross, in front of the hotel.  Lamps
    round it, a wayside halt's worth of signs, four gateposts of ice."""
    for k in range(8):
        a = math.tau * (k + 0.5) / 8.0
        x, z = math.sin(a) * 36.0, math.cos(a) * 36.0
        if _off(x, z) < 11.0:
            continue
        _lamp(b, x, z, land.height(x, z), 10.0, 10.0)
    for x, z, text, facing, bg in ((-30.0, 0.0, "MARCH THIS WAY", "x-", OCHRE), (31.0, 0.0, "TWO ON THE CART. TWO.", "x+", "#c8302a")):
        _board(b, x, z, land.height(x, z), 11.0, 3.0, text, facing, bg, WHITE if bg != OCHRE else INK, 5.0)
    for s in (-1.0, 1.0):
        for sx in (-1.0, 1.0):
            x, z = sx * 13.0, s * 41.0
            g = land.height(x, z)
            for k in range(4):
                b.box([x, g + 1.75 + k * 3.5, z], [4.4 - k * 0.5, 3.5, 4.4 - k * 0.5], ICE_WALL[k % 3])
            b.box([x, g + 15.2, z], [1.8, 2.4, 1.8], GLOW if s < 0 else GLOW_PINK, material="neon", collide=False)
            b.box([x, g + 14.1, z], [3.2, 0.4, 3.2], SNOW, collide=False)
            _pool(b, x, z - s * 5.0, g, 7.0, "ice" if s < 0 else "rose")
            _keep(rect(x - 3.0, x + 3.0, z - 3.0, z + 3.0))
    RIGS["strings"] += [((-13.0, TOWN + 13.6, -41.0), (13.0, TOWN + 13.6, -41.0)), ((-13.0, TOWN + 13.6, 41.0), (13.0, TOWN + 13.6, 41.0))]


# ---------------------------------------------------------------- the garden
def _ice_bear(b: ArenaArea, x: float, z: float, y: float, s: float = 1.0) -> None:
    """A bear of ice, up on her hind legs."""
    c1, c2 = "#a5e6ff", "#c8f4ff"
    for dx in (-1.5, 1.5):
        b.box([x + dx * s, y + 1.7 * s, z], [1.9 * s, 3.4 * s, 2.2 * s], c1)
        b.box([x + dx * s, y + 0.5 * s, z + 0.9 * s], [1.9 * s, 1.0 * s, 3.2 * s], c1, collide=False)
    b.box([x, y + 6.0 * s, z], [5.0 * s, 5.4 * s, 3.6 * s], c2)
    b.box([x, y + 9.6 * s, z], [4.2 * s, 2.2 * s, 3.2 * s], c1)
    b.box([x, y + 11.8 * s, z + 0.4 * s], [2.6 * s, 2.4 * s, 2.6 * s], c2)
    b.box([x, y + 11.4 * s, z + 2.2 * s], [1.4 * s, 1.2 * s, 1.4 * s], c1, collide=False)
    b.box([x, y + 11.8 * s, z + 2.95 * s], [0.6 * s, 0.4 * s, 0.2 * s], INK, collide=False)
    for dx in (-1.0, 1.0):
        b.box([x + dx * s, y + 13.2 * s, z], [0.7 * s, 0.7 * s, 0.5 * s], c1, collide=False)
        b.box([x + dx * 3.0 * s, y + 9.0 * s, z + 1.8 * s], [1.4 * s, 1.5 * s, 4.4 * s], c2, r=[-0.5, 0.0, 0.0], collide=False)


def _ice_fish(b: ArenaArea, x: float, z: float, y: float) -> None:
    """A cod leaping out of a wave."""
    for k, (dx, w, h) in enumerate(((-3.4, 4.0, 2.6), (0.0, 3.4, 4.0), (3.2, 3.6, 2.8))):
        b.box([x + dx, y + h / 2.0, z], [w, h, 4.4 - k * 0.3], ICE_WALL[k])
    for k in range(5):
        a = -0.9 + k * 0.42
        px, py = x - 3.6 + k * 1.9, y + 5.0 + math.sin((k + 0.4) / 4.6 * math.pi) * 4.6
        b.box([px, py, z], [2.8, 2.6 - abs(k - 2) * 0.35, 1.8], ("#c8f4ff", "#8fdcff")[k % 2], r=[0.0, 0.0, -a * 0.9], collide=False)
    b.box([x - 5.2, y + 5.6, z], [2.4, 3.4, 0.5], "#c8f4ff", r=[0.0, 0.0, 0.5], collide=False)
    b.box([x + 4.8, y + 6.6, z + 0.95], [0.5, 0.5, 0.1], INK, r=[0.0, 0.0, 0.785], collide=False)


def _garden(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The sculpture garden, across the diamond from the hotel: the ones
    that won and the one still being cut, on plinths lit from below; the
    garden's own stair to the Ice Bar; the igloo suites."""
    y = TOWN
    for s in (-1.0, 1.0):
        for k in range(7):
            b.box([s * 5.5, y + 1.6, 61.0 + k * 4.7], [0.8, 3.2, 0.8], "#d8f6ff")
        b.box([s * 5.5, y + 3.3, 75.0], [1.0, 0.4, 29.4], "#e2faff")
        b.box([s * 5.5, y + 1.4, 75.0], [0.3, 2.2, 28.6], "#8fdcff", material="glass", alpha=0.35)
        # the arch over the way in
        b.box([s * 6.8, y + 5.0, 92.0], [2.6, 10.0, 2.6], ICE_WALL[0])
    b.box([0.0, y + 11.0, 92.0], [16.2, 2.0, 2.6], ICE_WALL[1])
    _letters(b, 0.0, y + 13.6, 92.0, "ICE BAR", 3.2, "z+")
    b.box([0.0, y + 13.6, 91.9], [18.0, 3.0, 0.3], ICE_WALL[2])
    b.box([0.0, y + 1.6, 59.4], [10.0, 3.2, 0.8], "#a5e6ff")
    # the plinths
    for k, (x, z, kind, pool) in enumerate(((-22.0, 60.0, "ice", GLOW), (22.0, 84.0, "rose", GLOW_PINK), (-23.0, 86.0, "green", GLOW_GREEN),
                                            (22.0, 60.0, "ice", GLOW))):
        b.box([x, y + 0.8, z], [10.0, 1.6, 8.0], "#d8f6ff")
        for sz in (-1.0, 1.0):
            b.box([x, y + 0.7, z + sz * 4.05], [9.0, 0.5, 0.2], pool, material="neon", collide=False)
        _pool(b, x, z, y, 9.5, kind)
        _keep(rect(x - 6.0, x + 6.0, z - 5.0, z + 5.0))
    _ice_bear(b, -22.0, 60.0, y + 1.6, 0.95)
    _ice_fish(b, 22.0, 84.0, y + 1.6)
    # a little engine of ice, and all its steam
    x, z, g = -23.0, 86.0, y + 1.6
    b.box([x, g + 1.4, z], [8.4, 1.2, 3.4], ICE_WALL[2])
    b.box([x + 1.2, g + 3.2, z], [5.0, 2.6, 2.6], ICE_WALL[0])
    b.box([x - 2.6, g + 3.9, z], [2.8, 4.0, 3.4], ICE_WALL[1])
    b.box([x - 2.6, g + 6.1, z], [3.4, 0.5, 4.0], "#e2faff", collide=False)
    b.box([x + 2.8, g + 5.2, z], [1.0, 1.6, 1.0], ICE_WALL[2])
    for k in range(3):
        b.box([x + 2.4 - k * 1.3, g + 6.8 + k * 1.3, z], [1.4 + k * 0.6, 1.2 + k * 0.4, 1.4 + k * 0.5], "#e2faff", collide=False)
    for dx in (-2.8, 0.0, 2.8):
        for s in (-1.0, 1.0):
            b.cyl([x + dx, g + 0.9, z + s * 1.75], [1.8, 0.4, 1.8], "#c8f4ff", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    RIGS["sculptor"] = (22.0, y + 1.6, 60.0)
    _board(b, 13.4, 52.0, y, 9.0, 2.4, "ARTIST AT WORK  MIND THE CHIPS", "z-", "#1f4a8a", CREAM, 4.6)
    # the igloo suites
    for k, (x, z) in enumerate(((-24.0, 122.0), (-42.0, 126.0), (-58.0, 118.0))):
        g = PADS["igloo%d" % k]
        for i, (r, h) in enumerate(((6.4, 2.6), (6.0, 2.2), (5.0, 1.8), (3.4, 1.4), (1.6, 0.9))):
            y0 = g + (0.0, 2.6, 4.8, 6.6, 8.0)[i]
            b.box([x, y0 + h / 2.0, z], [2.0 * r, h, 2.0 * r], (SNOW, "#c8f0ff", SNOW, "#c8f0ff", SNOW)[i])
        b.box([x, g + 1.8, z - 7.6], [5.0, 3.6, 2.6], "#c8f0ff")
        b.box([x, g + 1.5, z - 8.95], [3.0, 3.0, 0.12], LAMP, material="neon", collide=False)
        _pool(b, x, z - 11.0, g, 5.0)
        _keep(rect(x - 8.0, x + 8.0, z - 12.0, z + 8.0))


# ------------------------------------------------------------- the Ice Bar
def _ice_bar(b: ArenaArea) -> None:
    """The Ice Bar, right under the diamond (you can hear the carts go
    over): a counter of ice with every colour of light in it, booths with
    hides on the seats, a floor that changes colour under the dancers (the
    client's), columns down both sides."""
    y = CAVE
    x0, x1, z0, z1 = BAR
    # the counter, in the bay between the ways in at the north and the west
    for x, z, sx, sz in ((-25.0, -15.0, 22.0, 3.0), (-35.0, -19.6, 3.0, 6.0), (-15.0, -19.6, 3.0, 6.0)):
        b.box([x, y + 1.9, z], [sx, 3.8, sz], "#8fdcff", material="glass", alpha=0.5)
        b.box([x, y + 1.6, z], [sx - 1.2, 2.2, sz - 1.2], GLOW_PINK, material="neon", collide=False)
        b.box([x, y + 3.95, z], [sx + 0.8, 0.3, sz + 0.8], "#e2faff")
    for k in range(4):
        b.box([-25.0, y + 2.6 + k * 2.0, -24.0], [17.0, 0.3, 1.6], "#e2faff")
        for j in range(8):
            b.box([-32.4 + j * 2.1, y + 3.5 + k * 2.0, -24.0], [0.7, 1.4, 0.7],
                  (GLOW, GLOW_PINK, GLOW_GREEN, LAMP, VIOLET, "#d8602a")[(j * 5 + k) % 6], material="neon", collide=False)
    for k in range(5):
        x = -33.0 + k * 4.0
        b.cyl([x, y + 1.2, -11.6], [2.2, 2.4, 2.2], "#c8f4ff")
        b.cyl([x, y + 2.5, -11.6], [2.4, 0.3, 2.4], "#e2d6c2")
    _letters(b, -25.0, y + 10.9, -24.7, "HOTEL BAR", 1.7, "z+")
    # the dance floor (the client lights it), the columns, the booths
    slab(b, rect(-10.0, 14.0, -9.0, 9.0), y + 0.3, 0.3, "#20305a")
    RIGS["floor"] = rect(-10.0, 14.0, -9.0, 9.0)
    for x in (-38.0, -14.0, 18.0, 38.0):
        for z in (-9.0, 9.0) if abs(x) < 20.0 else (-12.0, 12.0):
            b.box([x, y + 6.0, z], [2.6, 12.0, 2.6], "#8fdcff", material="glass", alpha=0.45)
            b.box([x, y + 6.0, z], [1.0, 11.6, 1.0], (GLOW, GLOW_PINK, GLOW_GREEN, VIOLET)[int(abs(x + z)) % 4], material="neon", collide=False)
            b.box([x, y + 0.5, z], [3.8, 1.0, 3.8], "#d8f6ff")
    for x, s in ((-32.0, 1.0), (-20.0, 1.0), (20.0, 1.0), (32.0, 1.0), (22.0, -1.0), (34.0, -1.0)):
        z = s * 20.6
        b.box([x, y + 0.7, z + s * 2.2], [8.6, 1.4, 3.0], "#a5e6ff")
        b.box([x, y + 1.6, z + s * 2.2], [8.2, 0.4, 2.8], "#e2d6c2", collide=False)
        b.box([x, y + 3.0, z + s * 4.0], [8.6, 5.0, 0.8], "#a5e6ff")
        b.cyl([x, y + 2.3, z - s * 1.4], [3.4, 0.4, 3.4], "#e2faff")
        b.cyl([x, y + 1.1, z - s * 1.4], [1.0, 2.2, 1.0], GLOW, material="neon")
        RIGS["folk"].append(((x - 1.8, y + 1.8, z + s * 2.0), "sofa", 0.0 if s < 0 else math.pi))
    for x in (-30.0, 0.0, 30.0):
        for z in (-17.0, 17.0):
            if x == 0.0:
                continue
            _hung(b, x, ROOF, z, GLOW_PINK if x > 0 else LAMP)
    b.box([2.0, ROOF - 0.9, 0.0], [1.6, 1.6, 1.6], "#e2faff", r=[0.6, 0.4, 0.0], collide=False, material="metal")        # the glitterball's core
    RIGS["glitter"] = (2.0, ROOF - 1.6, 0.0)
    _sign(b, -45.0, y + 9.6, 14.0, 12.0, 2.0, "MIND THE CARTS OVERHEAD", "x+", "#1f4a8a", CREAM)
    _sign(b, 45.0, y + 9.6, -14.0, 12.0, 2.0, "THE GLACIER", "x-", "#1f4a8a", CREAM)
    RIGS["folk"] += [((-25.0, y, -20.6), "barkeep"), ((-6.0, y + 0.3, -3.0), "dance"), ((4.0, y + 0.3, 4.0), "dance"), ((9.0, y + 0.3, -4.0), "dance"),
                     ((-2.0, y + 0.3, 5.0), "dance")]


# =============================================================== the caves
def _spikes(b: ArenaArea, x: float, z: float, y: float, seed: int, colours: Sequence[str], s: float = 1.0) -> None:
    """A clump of crystals on a cave floor, light in one of them: solid."""
    for k in range(4):
        a = k * 1.7 + seed
        r = (0.0, 1.5, 1.8, 1.4)[k] * s
        h = (5.4, 3.4, 2.4, 3.0)[k] * s * (0.8 + 0.4 * _hash(seed, k))
        w = (1.5, 1.2, 1.0, 1.1)[k] * s
        px, pz = x + math.sin(a) * r, z + math.cos(a) * r
        if k == 0:
            b.box([px, y + h / 2.0, pz], [w, h, w], colours[0], material="neon")
        else:
            b.box([px, y + h / 2.0 - 0.2, pz], [w, h, w], colours[1 + k % max(1, len(colours) - 1)] if len(colours) > 1 else "#c8f4ff",
                  r=[math.cos(a) * 0.3, 0.0, -math.sin(a) * 0.3], collide=False)
    b.box([x, y + 0.9 * s, z], [2.8 * s, 1.8 * s, 2.8 * s], "#8fdcff")


def _caves(b: ArenaArea, rng: random.Random) -> None:
    """The rooms under the ice: the Ballroom, whose ceiling is the thin ice
    itself -- the carts and everybody's boots go by overhead -- and the one
    across the gallery from it, where a mammoth has been standing in a block
    of ice for thirty thousand years."""
    y = CAVE
    cols = [(GLOW, "#c8f4ff", "#8fdcff"), (GLOW_GREEN, "#c8f4ff", "#a5f0e0"), (GLOW_PINK, "#e2e8ff", "#c8b8ff"), (GLOW_DEEP, "#8fdcff", "#c8f4ff")]
    for s in (-1.0, 1.0):
        zc = s * BALL[1]
        for k in range(16):
            a = math.tau * k / 16.0 + 0.1
            x, z = BALL[0] + math.sin(a) * 34.0, zc + math.cos(a) * 34.0
            if _ball(x, z) > 0.86 or _cave(math.floor(x / 5.0) * 5.0 + 2.5, math.floor(z / 5.0) * 5.0 + 2.5) is None:
                x, z = BALL[0] + math.sin(a) * 31.0, zc + math.cos(a) * 31.0
            if x > -84.0 and abs(abs(z) - 102.0) < 9.0 or abs(z) < 82.0 and -128.0 < x < -102.0 or x < -140.0 and 110.0 < abs(z) < 134.0:
                continue                                     # (the ways in stay clear)
            fl = _cave(math.floor(x / 5.0) * 5.0 + 2.5, math.floor(z / 5.0) * 5.0 + 2.5)
            if fl is None:
                continue
            _spikes(b, x, z, fl[0], k + int(s * 7), cols[k % 4], 0.9 + 0.5 * _hash(k, s))
            if k % 2 == 0:
                _pool(b, x, z, fl[0], 7.0, ("ice", "green", "rose", "ice")[k % 4])
        for px, pz in PILLARS:
            for j, (ox, oz, facing) in enumerate(((0.0, 2.5, "z+"), (0.0, -2.5, "z-"), (2.5, 0.0, "x+"), (-2.5, 0.0, "x-"))):
                if (j + int(px)) % 2 == 0:
                    _veins(b, px + ox, s * pz + oz, facing, CAVE + 1.4, ROOF - 0.8, int(px + pz) + j, (GLOW, GLOW_GREEN, GLOW_PINK)[int(abs(px + pz)) % 3],
                           reach=1.9)
        for k in range(26):
            a = rng.uniform(0.0, math.tau)
            r = rng.uniform(4.0, 33.0)
            x, z = BALL[0] + math.sin(a) * r, zc + math.cos(a) * r
            if _thin(math.floor(x / 5.0) * 5.0 + 2.5, math.floor(z / 5.0) * 5.0 + 2.5) or _ball(x, z) > 0.8:
                continue
            top = ROOF if _ball(math.floor(x / 5.0) * 5.0 + 2.5, math.floor(z / 5.0) * 5.0 + 2.5) > 0.5 else -0.8
            h = rng.uniform(1.6, 4.6)
            b.cone([x, top - h / 2.0 + 0.05, z], [0.9 + h * 0.18, h, 0.9 + h * 0.18], "#c8f4ff", r=[math.pi, 0.0, 0.0], collide=False)
    # the Ballroom's middle: a round of pale ice, a frozen fountain
    b.cyl([BALL[0], y - 0.96, -BALL[1]], [9.0, 0.08, 9.0], "#e2faff", collide=False)
    for k, (r, h) in enumerate(((3.2, 1.4), (2.2, 3.4), (1.2, 5.6))):
        b.box([BALL[0], y - 1.0 + h / 2.0, -BALL[1]], [r * 2.0, h, r * 2.0], ("#a5e6ff", "#8fdcff", "#c8f4ff")[k])
    for k in range(12):
        a = math.tau * k / 12.0
        r = 1.0 if k % 2 else 2.0
        b.cone([BALL[0] + math.sin(a) * r, y + (4.0 if k % 2 else 1.9), -BALL[1] + math.cos(a) * r], [0.5, 1.9, 0.5], "#e2faff",
               r=[math.pi, 0.0, 0.0], collide=False)
    b.box([BALL[0], y + 5.4, -BALL[1]], [0.9, 1.6, 0.9], GLOW, material="neon", collide=False)
    RIGS["folk"] += [((-124.0, y, -96.0), "waltz"), ((-100.0, y, -110.0), "waltz"), ((-120.0, y, -116.0), "waltz")]
    _mammoth(b, BALL[0], BALL[1], y)
    # the tunnels: floor lamps, the boards that say where you are
    for s in (-1.0, 1.0):
        for k in range(5):
            x = -190.0 + k * 11.0
            for z in (115.7, 129.3):
                b.box([x, y + 0.5, s * z], [0.8, 1.0, 0.8], GLOW if s < 0 else GLOW_GREEN, material="neon", collide=False)
        _hung(b, -170.0, ROOF - 1.0, s * 122.5)
        b.box([-170.0, ROOF - 0.55, s * 122.5], [1.0, 1.0, 1.0], TIMBER_DARK, collide=False)
        for k in range(4):
            b.box([-98.0 + k * 14.0, y + 0.4, s * 4.6], [0.8, 0.8, 0.5], GLOW, material="neon", collide=False)
            b.box([54.0 + k * 11.0, y + 0.4, s * 4.6], [0.8, 0.8, 0.5], GLOW, material="neon", collide=False)
    for x in (-60.0, 70.0):
        _hung(b, x, ROOF, 0.0)


def _mammoth(b: ArenaArea, x: float, z: float, y: float) -> None:
    """The mammoth, in its block, ropes and lamps round it."""
    h, d = "#7a5236", "#5a3a28"
    yy = y - 1.0
    b.box([x, yy + 6.6, z], [6.4, 6.4, 9.6], h)
    b.box([x, yy + 10.2, z + 0.8], [5.0, 1.6, 6.0], d)
    b.box([x, yy + 9.4, z + 5.6], [4.4, 5.0, 3.6], h)
    b.box([x, yy + 12.2, z + 5.2], [3.4, 1.4, 2.8], d)
    for dx in (-2.1, 2.1):
        for dz in (-3.0, 3.0):
            b.box([x + dx, yy + 1.9, z + dz], [1.9, 3.8, 2.0], d)
    for k, (dy, dz, s) in enumerate(((7.2, 7.8, 1.5), (5.4, 8.2, 1.3), (3.6, 8.4, 1.1), (2.0, 9.0, 1.0))):
        b.box([x, yy + dy, z + dz], [s, 2.0, s], h, collide=False)
    for sx in (-1.0, 1.0):
        b.box([x + sx * 1.6, yy + 6.6, z + 8.2], [0.7, 0.7, 3.4], CREAM, r=[0.35, sx * 0.3, 0.0], collide=False)
        b.box([x + sx * 2.3, yy + 6.7, z + 10.6], [0.6, 0.6, 2.6], CREAM, r=[-0.5, -sx * 0.4, 0.0], collide=False)
        b.box([x + sx * 2.5, yy + 9.6, z + 5.2], [0.5, 2.6, 2.4], d, r=[0.0, sx * 0.4, 0.0], collide=False)
        b.box([x + sx * 1.3, yy + 10.2, z + 7.45], [0.4, 0.4, 0.1], INK, collide=False)
    b.box([x, yy + 7.0, z + 1.6], [10.0, 13.6, 20.0], "#a5e6ff", material="glass", alpha=0.3)
    for dx in (-7.5, 7.5):
        for dz in (-10.0, 13.0):
            b.box([x + dx, y + 1.5, z + dz], [0.6, 3.0, 0.6], GOLD, material="metal")
        b.box([x + dx, y + 2.7, z + 1.5], [0.2, 0.3, 22.6], "#c8302a")
    for dx, dz, facing in ((-9.0, 0.0, "x+"), (9.0, 4.0, "x-")):
        b.box([x + dx, y + 0.6, z + dz], [1.6, 1.2, 1.6], IRON)
        b.box([x + dx * 0.93, y + 1.5, z + dz], [1.0, 0.7, 1.4], LAMP, material="neon", collide=False)
    _board(b, x, z - 13.6, y, 10.0, 3.0, "MAMMOTH. PLEASE DO NOT THAW", "z-", "#1f4a8a", CREAM, 4.4)
    RIGS["folk"] += [((x - 12.0, y, z + 6.0), "gazer", math.pi / 2.0), ((x + 12.0, y, z - 4.0), "gazer", -math.pi / 2.0)]


# ============================================================ the ice works
def _stack(b: ArenaArea, area: Rect, y: float, courses: int, seed: int, size: Tuple[float, float, float] = (6.0, 3.6, 5.0)) -> float:
    """A stack of harvested blocks, laid like bricks; a lamp inside a few."""
    x0, x1, z0, z1 = area
    nx, nz = max(1, int(round((x1 - x0) / size[0]))), max(1, int(round((z1 - z0) / size[2])))
    w, d = (x1 - x0) / nx, (z1 - z0) / nz
    for c in range(courses):
        for i in range(nx):
            for j in range(nz):
                edge = i in (0, nx - 1) or j in (0, nz - 1) or c == courses - 1
                if not edge:
                    continue
                k = int(_hash(seed + i, j, c) * 10.0)
                colour, neon = (("#8fdcff", False), ("#a5e6ff", False), ("#7ed4fd", False), ("#b8ecff", False), ("#6fccfa", False),
                                ("#a5e6ff", False), ("#8fdcff", False), ("#c8f4ff", False), ("#7ed4fd", False), ("#3a90b4", True))[k]
                b.box([x0 + (i + 0.5) * w, y + (c + 0.5) * size[1], z0 + (j + 0.5) * d], [w - 0.14, size[1] - 0.1, d - 0.14], colour,
                      material="neon" if neon else "glass")
        b.box([(x0 + x1) / 2.0, y + (c + 0.5) * size[1], (z0 + z1) / 2.0], [x1 - x0 - 0.8, size[1], z1 - z0 - 0.8], "#3a90d0")
    top = y + courses * size[1]
    b.box([(x0 + x1) / 2.0, top + 0.15, (z0 + z1) / 2.0], [x1 - x0 - 0.6, 0.3, z1 - z0 - 0.6], SNOW, studs=True)
    _keep(rect(x0 - 2.0, x1 + 2.0, z0 - 2.0, z1 + 2.0))
    return top + 0.3


def _works(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The ice works: where the hotel is quarried every autumn.  Stacks of
    blocks with walks along their tops, the open cut with blocks floating in
    it, the gantry swinging them out (the client's), the saw shed."""
    y = PADS["works"]
    a = _stack(b, rect(-104.0, -80.0, -196.0, -176.0), y, 3, 1)
    c = _stack(b, rect(-104.0, -80.0, -162.0, -147.0), y, 4, 2)
    d = _stack(b, rect(-64.0, -46.0, -196.0, -181.0), y, 5, 3)
    e = _stack(b, rect(-64.0, -46.0, -161.0, -146.0), y, 3, 4)
    # the ways up: steps of half blocks, and planks across between the stacks
    flight(b, "x", -118.0, -104.0, -194.0, -188.0, y, a, "#c8f0ff", fill=y)
    flight(b, "z", -133.4, -147.0, -98.0, -92.0, y, c, "#c8f0ff", fill=y)
    flight(b, "x", -34.0, -46.0, -159.0, -153.0, y, e, "#c8f0ff", fill=y)
    for x0, x1, z, y0, y1 in ((-80.0, -64.0, -189.0, a, d),):
        n = 7
        lift = abs(y1 - y0) / n + 0.5
        for k in range(n):
            yy = y0 + (y1 - y0) * (k + 0.5) / n
            b.box([x0 + (x1 - x0) * (k + 0.5) / n, yy - lift / 2.0, z], [abs(x1 - x0) / n, lift, 6.0], TIMBER_LIGHT if k % 2 else TIMBER)
    for z0, z1, x, y0, y1 in ((-176.0, -162.0, -92.0, a, c), (-181.0, -161.0, -55.0, d, e)):
        n = max(4, int(math.ceil(abs(y1 - y0) / 1.5)))
        lift = abs(y1 - y0) / n + 0.5
        for k in range(n):
            yy = y0 + (y1 - y0) * (k + 0.5) / n
            b.box([x, yy - lift / 2.0, z0 + (z1 - z0) * (k + 0.5) / n], [6.0, lift, abs(z1 - z0) / n], TIMBER_LIGHT if k % 2 else TIMBER)
    b.mark("perch", -55.0, d, -188.0)
    b.mark("perch", -92.0, c, -154.0)
    # the cut: black water with the ice sawn out of it
    cx0, cx1, cz0, cz1 = CUTWATER
    b.water((cx0 + cx1) / 2.0, (cz0 + cz1) / 2.0, cx1 - cx0, cz1 - cz0, 2.6, "#1f6ac0")
    b.box([(cx0 + cx1) / 2.0, 0.06, (cz0 + cz1) / 2.0], [cx1 - cx0, 0.1, cz1 - cz0], "#1f4fa0", collide=False)
    for s in (-1.0, 1.0):
        b.box([(cx0 + cx1) / 2.0, y + 0.25, (cz0 + cz1) / 2.0 + s * ((cz1 - cz0) / 2.0 + 0.6)], [cx1 - cx0 + 2.4, 0.5, 1.2], TIMBER)
        b.box([(cx0 + cx1) / 2.0 + s * ((cx1 - cx0) / 2.0 + 0.6), y + 0.25, (cz0 + cz1) / 2.0], [1.2, 0.5, cz1 - cz0], TIMBER)
    flight(b, "x", cx1 - 6.0, cx1, cz0 + 2.0, cz0 + 7.0, 0.6, y, "#c8f0ff", fill=0.0)
    RIGS["cut"] = (cx0, cx1, cz0, cz1, 2.6)
    # the gantry over it
    for x in (cx0 - 2.6, cx1 + 2.6):
        for z in (cz0 - 3.0, cz1 + 3.0):
            b.box([x, y + 9.0, z], [1.6, 18.0, 1.6], OCHRE)
        b.box([x, y + 18.4, (cz0 + cz1) / 2.0], [1.8, 1.4, cz1 - cz0 + 9.0], OCHRE)
        _keep(rect(x - 1.5, x + 1.5, cz0 - 5.0, cz1 + 5.0))
    RIGS["gantry"] = (cx0 - 2.6, cx1 + 2.6, y + 20.0, (cz0 + cz1) / 2.0, y)
    # the saw shed: open both ends, blocks on the bench
    area = rect(2.0, 34.0, -192.0, -170.0)
    building(b, area, y, 11.0, "#a8643a", t=1.2, roof_colour="#4a3a52", floor_colour=TIMBER, lights=LAMP, roof_t=0.8, studs_roof=False,
             doors={"x-": [(-187.0, -175.0, y + 9.4)], "x+": [(-187.0, -175.0, y + 9.4)], "z+": [(14.0, 22.0, y + 8.6)]})
    _snowy(b, area, y + 11.8, "#4a3a52", "x", 5, 1.7)
    for side, span in (("x-", (-187.0, -175.0)), ("x+", (-187.0, -175.0)), ("z+", (14.0, 22.0))):
        _sill(b, area, side, span, y, TIMBER, 1.2)
    _sign(b, 18.0, y + 10.0, -170.0, 20.0, 2.0, "THE ICE WORKS", "z+", "#1f4a8a", CREAM)
    for k in range(3):
        b.box([10.0 + k * 8.0, y + 1.6, -189.0], [5.0, 2.4, 3.6], ICE_WALL[k], material="glass")
    b.box([18.0, y + 1.7, -172.8], [18.0, 0.4, 2.0], TIMBER_LIGHT)
    b.parts.pop()
    b.box([26.6, y + 1.6, -174.0], [9.0, 2.4, 3.0], TIMBER_DARK)
    b.cyl([26.6, y + 3.6, -174.0], [4.0, 0.2, 4.0], STEEL, material="metal", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    _keep(rect(-2.0, 38.0, -196.0, -164.0))
    for x, z in ((-72.0, -168.0), (-40.0, -178.0), (-10.0, -164.0), (40.0, -168.0), (-110.0, -170.0)):
        _lamp(b, x, z, land.height(x, z), 10.0, 9.0)
    RIGS["folk"] += [((-38.0, y, -168.0), "stroll", (-4.0, y, -166.0)), ((26.6, y + 0.4, -177.0), "sawyer")]


CUTWATER = rect(-35.0, -10.0, -160.0, -140.0)


# ============================================================ the airfield
def _airfield(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """Aurora Field: a runway swept on the sea ice, its lights running away
    down both sides, the ski plane on the apron, a terminal one room big, a
    hangar, a baggage belt that has never once stopped."""
    y = PADS["runway"]
    x0, x1, z0, z1 = RUNWAY
    zc = (z0 + z1) / 2.0
    for k in range(13):
        b.box([x0 + 14.0 + k * 15.8, y + 0.03, zc], [8.0, 0.06, 1.0], WHITE, collide=False)
    for s in (-1.0, 1.0):
        ex = x0 + 5.0 if s < 0 else x1 - 5.0
        for k in range(8):
            b.box([ex, y + 0.03, z0 + 3.0 + k * 2.57], [7.0, 0.06, 1.4], WHITE, collide=False)
        for k in range(16):
            b.box([x0 + 6.0 + k * 15.0, y + 0.4, zc + s * 11.4], [0.9, 0.8, 0.9], (LAMP, GLOW)[k % 2], material="neon", collide=False)
        part = b.box([ex - s * 11.0, y + 0.035, zc], [9.0, 9.0, 0.05], ICE_PALE, r=[-math.pi / 2.0, 0.0, s * math.pi / 2.0], collide=False,
                     decal=sign_decal("33" if s < 0 else "15", ICE_PALE, WHITE, 1.0))
        void = part
        del void
    # the ski plane: you can climb all over it
    px, pz = 70.0, 178.0
    red, white = RED, WHITE
    b.box([px, y + 5.2, pz], [27.0, 4.6, 4.8], white)
    b.box([px, y + 3.4, pz], [25.0, 1.0, 4.0], red)
    b.box([px, y + 5.4, pz], [27.1, 0.9, 4.9], red, collide=False)
    b.box([px + 14.4, y + 4.9, pz], [2.0, 3.4, 3.6], white)
    b.box([px + 9.0, y + 8.2, pz], [5.4, 1.6, 4.0], "#24406a", material="glass")
    b.box([px + 2.0, y + 7.8, pz], [7.0, 0.8, 44.0], white)
    b.box([px + 2.0, y + 8.3, pz], [6.6, 0.3, 43.6], SNOW, collide=False)
    for s in (-1.0, 1.0):
        b.box([px + 2.0, y + 7.9, pz + s * 20.0], [7.2, 0.9, 4.16], red)
        b.box([px + 4.6, y + 6.4, pz + s * 9.0], [7.0, 2.6, 2.8], red)
        b.box([px + 1.0, y + 1.7, pz + s * 5.4], [0.7, 2.8, 0.7], IRON)
        b.box([px + 1.0, y + 3.3, pz + s * 4.2], [0.7, 0.7, 3.0], IRON, collide=False)
        b.box([px + 1.4, y + 0.3, pz + s * 5.4], [11.0, 0.5, 2.0], "#24406a")
        RIGS["props"] = RIGS.get("props", []) + [(px + 8.4, y + 6.4, pz + s * 9.0)]
    b.box([px - 12.0, y + 9.4, pz], [4.4, 7.0, 0.8], red)
    b.box([px - 12.4, y + 7.6, pz], [3.8, 0.6, 13.0], white)
    b.box([px - 11.4, y + 1.5, pz], [0.6, 2.6, 0.6], IRON)
    b.box([px - 11.4, y + 0.3, pz], [3.4, 0.5, 1.4], "#24406a")
    for k in range(5):
        b.box([px - 7.0 + k * 3.0, y + 6.3, pz - 2.44], [1.5, 1.3, 0.1], WINDOW, material="neon", collide=False)
        b.box([px - 7.0 + k * 3.0, y + 6.3, pz + 2.44], [1.5, 1.3, 0.1], WINDOW, material="neon", collide=False)
    b.box([px - 3.0, y + 1.2, pz - 4.6], [4.0, 2.4, 3.4], OCHRE)
    b.box([px - 3.0, y + 2.6, pz - 6.8], [4.0, 0.8, 1.2], OCHRE, collide=False)
    b.parts.pop()
    _keep(rect(px - 16.0, px + 17.0, pz - 24.0, pz + 24.0))
    # the terminal
    area = rect(-15.0, 15.0, 145.0, 160.0)
    g = PADS["terminal"]
    building(b, area, g, 10.0, "#e8e2d0", t=1.2, roof_colour="#2a4a7a", floor_colour="#8a92b4", lights=LAMP, roof_t=0.8,
             doors={"z+": [(-4.0, 4.0, g + 8.4)], "z-": [(-4.0, 4.0, g + 8.4)]},
             windows={"z+": [(-12.0, -6.0, g + 3.0, g + 7.4), (6.0, 12.0, g + 3.0, g + 7.4)]}, glass=True)
    for side in ("z+", "z-"):
        _sill(b, area, side, (-4.0, 4.0), g, "#8a92b4", 1.2)
    b.box([0.0, g + 11.2, 152.5], [31.0, 0.5, 16.0], SNOW, studs=True)
    b.box([10.0, g + 14.6, 151.0], [7.0, 6.6, 7.0], "#e8e2d0")
    b.box([10.0, g + 16.0, 151.0], [7.2, 2.2, 7.2], WINDOW, material="neon", collide=False)
    b.box([10.0, g + 18.2, 151.0], [8.4, 0.6, 8.4], "#2a4a7a")
    b.box([10.0, g + 18.7, 151.0], [7.8, 0.4, 7.8], SNOW, collide=False)
    _letters(b, -4.0, g + 12.8, 160.0, "ARCTIC AIR", 2.4, "z+")
    b.box([-4.0, g + 12.8, 159.8], [24.4, 2.2, 0.3], "#2a4a7a")
    _panel(b, -9.0, g + 6.0, 146.2, 7.6, 5.4, "pn_board", "z+", INK, neon=True)
    for x in (-10.0, 9.0):
        b.box([x, g + 0.9, 152.0], [6.4, 1.8, 2.4], TEAL)
        b.box([x, g + 2.6, 150.9], [6.4, 1.8, 0.4], TEAL)
    _sign(b, 9.0, g + 6.0, 146.2, 7.0, 2.6, "CUSTOMS: IT IS OUR CUSTOM TO WAVE", "z+", "#1f4a8a", CREAM)
    RIGS["folk"] += [((9.0, g + 1.8, 152.2), "waiting", 0.0), ((0.0, g + 0.4, 147.6), "waver", 0.0)]
    _keep(rect(-18.0, 18.0, 142.0, 163.0))
    # the belt, going round and round in the snow
    bx, bz, bg = 34.0, 154.0, PADS["belt"]
    b.box([bx, bg + 0.7, bz], [18.0, 1.4, 8.0], IRON)
    b.box([bx, bg + 1.45, bz], [12.0, 1.0, 2.4], STEEL)
    b.box([bx, bg + 2.05, bz], [11.6, 0.3, 2.0], SNOW, collide=False)
    _board(b, bx, bz + 6.6, bg, 9.0, 2.0, "BAGGAGE FROM: MARCH", "z+", "#1f4a8a", CREAM, 4.4)
    RIGS["belt"] = (bx, bg + 1.4, bz, 6.4, 2.7)
    _keep(rect(bx - 10.0, bx + 10.0, bz - 5.0, bz + 9.0))
    # the hangar: a tin half-barrel with a snow-cat asleep in it
    hx, hz, hg = -62.0, 152.0, PADS["hangar"]
    n = 6
    for k in range(n):
        a0, a1 = math.pi / 2.0 * k / n, math.pi / 2.0 * (k + 1) / n
        w0, w1, h0, h1 = 16.0 * math.cos(a0), 16.0 * math.cos(a1), 15.0 * math.sin(a0), 15.0 * math.sin(a1)
        for s in (-1.0, 1.0):
            t = max(1.2, w0 - w1 + 0.4)
            b.box([hx + s * (w0 - t / 2.0), hg + (h0 + h1) / 2.0, hz], [t, h1 - h0, 24.0], (STEEL, "#8a94bc")[k % 2], material="metal")
        b.box([hx, hg + (h0 + h1) / 2.0, hz - 11.3], [2.0 * w0 - 2.6, h1 - h0, 1.2], "#7a84ac")
    slab(b, rect(hx - 4.6, hx + 4.6, hz - 12.1, hz + 12.1), hg + 15.6, 1.0, SNOW)
    slab(b, rect(hx - 14.6, hx + 14.6, hz - 10.8, hz + 12.0), hg + 0.4, 0.4, "#8a92b4")
    b.box([hx, hg + 4.0, hz - 2.0], [7.0, 4.6, 13.0], OCHRE)                                          # the snow-cat
    b.box([hx, hg + 7.6, hz - 4.4], [6.4, 2.8, 6.6], OCHRE)
    b.box([hx, hg + 7.6, hz - 1.0], [5.4, 2.2, 0.2], WINDOW, material="neon", collide=False)
    for s in (-1.0, 1.0):
        b.box([hx + s * 4.4, hg + 2.0, hz - 2.0], [2.2, 3.2, 14.0], INK)
    b.box([hx, hg + 1.9, hz + 6.2], [11.0, 3.0, 0.8], "#c8302a")
    for z in (hz - 6.0, hz + 6.0):
        _hung(b, hx, hg + 14.6, z)
    b.box([hx, hg + 11.2, hz - 10.7], [12.0, 2.4, 0.3], "#1f4a8a", collide=False, decal=sign_decal("DO NOT WAKE THE CAT", "#1f4a8a", CREAM, 5.0))
    _keep(rect(hx - 18.0, hx + 18.0, hz - 14.0, hz + 16.0))
    # the windsock, drums, a trolley of bags
    b.box([-34.0, y + 6.5, 160.6], [0.5, 13.0, 0.5], WHITE)
    RIGS["sock"] = (-34.0, y + 12.6, 160.6)
    for k, (x, z) in enumerate(((-24.0, 158.0), (-27.4, 158.6), (-25.6, 155.0), (50.0, 160.0), (53.2, 160.4))):
        _drum(b, x, z, land.height(x, z), (RED, "#2a4a7a", OCHRE)[k % 3])
    for x, z in ((22.0, 163.0), (-18.0, 163.4), (-40.0, 164.0), (50.0, 164.0)):
        _lamp(b, x, z, land.height(x, z), 9.0, 8.0)


def _curling(b: ArenaArea, land: Land) -> None:
    """The curling: a sheet of pebbled ice, a house at either end, a match
    that has been level since November (the client plays it)."""
    y = PADS["curling"]
    x0, x1, z0, z1 = CURLING
    zc = (z0 + z1) / 2.0
    slab(b, rect(x0, x1, z0, z1), y + 0.4, 0.4, "#e2faff")
    for s in (-1.0, 1.0):
        b.box([(x0 + x1) / 2.0, y + 0.7, zc + s * (z1 - z0 + 0.8) / 2.0], [x1 - x0 + 1.6, 1.4, 0.8], TIMBER_DARK)
        ex = x0 if s < 0 else x1
        b.box([ex + s * 0.4, y + 0.7, zc], [0.8, 1.4, z1 - z0], TIMBER_DARK)
        hx = ex - s * 7.0
        part = b.cyl([hx, y + 0.43, zc], [9.6, 0.05, 9.6], "#ffffff", collide=False, decal="pn_house")
        part["dw"] = 1
        b.box([hx - s * 7.4, y + 0.42, zc], [0.4, 0.04, z1 - z0 - 0.4], "#c8302a", collide=False)
        for k in range(3):
            b.box([x0 + 9.0 + k * 13.0, y + 0.8, zc + s * ((z1 - z0) / 2.0 + 3.4)], [8.0, 1.6, 2.0], TIMBER_LIGHT)
    b.box([(x0 + x1) / 2.0, y + 0.42, zc], [x1 - x0 - 16.0, 0.03, 0.2], "#7ec0e8", collide=False)
    _panel(b, x1 + 4.0, y + 7.0, zc, 9.0, 5.0, "pn_score", "x-", INK, neon=True, thick=0.6, solid=True)
    for s in (-1.0, 1.0):
        b.box([x1 + 4.0, y + 4.8, zc + s * 4.0], [0.5, 9.6, 0.5], TIMBER_DARK)
    for x in (x0 + 4.0, (x0 + x1) / 2.0, x1 - 4.0):
        for s in (-1.0, 1.0):
            _lamp(b, x, zc + s * 11.0, y, 9.0, 7.0)
    RIGS["curling"] = (x0, x1, zc, y + 0.4)
    _keep(rect(x0 - 4.0, x1 + 8.0, z0 - 7.0, z1 + 7.0))


CURLING = rect(12.0, 58.0, 114.0, 124.0)
SHACKS = ((-140.0, -26.0, RED), (-126.0, 6.0, OCHRE), (-140.0, 27.0, TEAL), (-104.0, -21.0, BLUE), (-101.0, 24.0, PINK), (-152.0, 2.0, "#a8643a"))


def _shacks(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The fishing village: huts on runners dragged out over the seal
    gallery, each over a hole of its own; one of them you can squeeze into."""
    for k, (x, z, c) in enumerate(SHACKS):
        y = PADS["shack%d" % k]
        for s in (-1.0, 1.0):
            b.box([x, y + 0.4, z + s * 2.8], [9.6, 0.8, 0.8], TIMBER_DARK)
        r = rect(x - 3.8, x + 3.8, z - 3.6, z + 3.6)
        b.box([x, y + 1.0, z], [7.6, 0.4, 7.2], TIMBER_LIGHT)
        b.box([x, y + 5.0, z], [7.6, 7.6, 7.2], c)
        _snowy(b, r, y + 8.8, TIMBER_DARK, "x", 3, 1.1, 0.7)
        _panel(b, x + 3.8, y + 4.4, z, 3.0, 5.6, "", "x+", WHITE, thick=0.2)
        _window(b, x, y + 5.4, z + 3.6, "z+", k, 2.8, 2.8)
        _window(b, x, y + 5.4, z - 3.6, "z-", k + 1, 2.8, 2.8)
        b.box([x - 2.4, y + 12.0, z], [0.7, 3.4, 0.7], IRON)
        RIGS["smoke"].append((x - 2.4, y + 14.0, z, 0.5))
        hx, hz = x + 9.0, z + (3.0 if k % 2 else -3.0)
        g = land.height(hx, hz)
        b.cyl([hx, g + 0.05, hz], [3.4, 0.08, 3.4], "#1f5ab0", collide=False)
        for a in range(6):
            t = a * math.tau / 6.0
            b.box([hx + math.sin(t) * 2.1, g + 0.25, hz + math.cos(t) * 2.1], [1.2, 0.5, 0.9], SNOW, r=[0.0, t, 0.0], collide=False)
        b.box([hx + 3.2, g + 0.8, hz], [1.6, 1.6, 1.6], (RED, TEAL, OCHRE, BLUE, PINK, RED)[k])
        if k != 5:
            RIGS["folk"].append(((hx + 3.2, g + 1.6, hz), "fisher", -math.pi / 2.0, (hx, g + 0.1, hz)))
        _keep(rect(x - 6.0, hx + 5.0, z - 5.5, z + 5.5))
        _pool(b, x + 6.0, z, y, 5.0)
    _board(b, -122.0, -36.0, land.height(-122.0, -36.0), 11.0, 2.4, "THE FISH CAN HEAR YOU", "z+", "#1f4a8a", CREAM, 5.0)


# ========================================================== the cathedral
def _cathedral(b: ArenaArea, rng: random.Random) -> None:
    """Inside the glacier: the nave going down from its mouth, pillars with
    light in them, an organ of ice in one chapel and, in the other, the 9:15
    of three winters ago, still in the ice with its headlamp on."""
    f = CREV_Y
    # the way in: two board walks, the caves' stair coming up between them
    for s in (-1.0, 1.0):
        slab(b, rect(66.0, 95.0, min(s * 9.0, s * 15.0), max(s * 9.0, s * 15.0)), FLOE + 0.25, 0.25, TIMBER_LIGHT)
        for k in range(5):
            _post_flag(b, 68.0 + k * 6.4, s * 16.4, FLOE, (RED, OCHRE)[k % 2])
        for k in range(6):                                           # a kerb of ice along the pit, stepping down with the aisle
            x = 97.5 + k * 5.0
            yy = max(CREV_Y, FLOE - 2.0 * k)
            b.box([x, yy + 0.9, s * 5.4], [5.0, 1.8, 0.8], "#d8f6ff")
            b.box([x, yy + 1.0, s * 4.95], [4.0, 0.3, 0.12], GLOW, material="neon", collide=False)
    _letters(b, 95.0, 30.6, 0.0, "CATHEDRAL", 3.6, "x-")
    _board(b, 82.0, 0.0, FLOE, 9.0, 3.4, "QUIET PLEASE. GLACIER ASLEEP", "x-", "#1f4a8a", CREAM, 5.0)
    for zz in (-17.0, 17.0):
        _veins(b, 95.0, zz, "x-", 5.0, 16.0, int(zz), GLOW)
        _veins(b, 95.0, zz * 1.4, "x-", 12.0, 30.0, int(zz) + 3, GLOW_DEEP)
    _icicles(b, 95.4, -14.0, 95.4, 14.0, 24.0, 12, 71, 2.4)
    # the pillars, and light along the floor
    for k in range(7):
        x = 135.0 + k * 15.0
        top = 25.0 - 4.0 * smooth((x - 170.0) / 40.0) - 11.0 * smooth((x - 205.0) / 30.0) - 8.0
        for s in (-1.0, 1.0):
            z = s * 13.6
            b.box([x, f + 0.8, z], [4.6, 1.6, 4.6], "#d8f6ff")
            b.box([x, (f + top) / 2.0 + 1.0, z], [2.8, top - f - 0.4, 2.8], "#8fdcff", material="glass", alpha=0.42)
            b.box([x, (f + top) / 2.0 + 1.0, z], [1.1, top - f - 1.6, 1.1], (GLOW, VIOLET, GLOW_GREEN, GLOW_PINK)[k % 4], material="neon", collide=False)
            b.box([x, top + 0.6, z], [4.6, 2.0, 4.6], "#c8f4ff")
            _pool(b, x + 6.0, s * 9.0, f, 6.0, ("ice", "rose", "green", "rose")[k % 4])
        if k < 6:
            for s in (-1.0, 1.0):
                b.box([x + 7.5, f + 0.12, s * 5.4], [9.0, 0.24, 0.5], GLOW, material="neon", collide=False)
    for k in range(44):
        x = rng.uniform(104.0, 236.0)
        z = rng.uniform(-18.0, 18.0)
        if 198.0 < x < 212.0 and abs(z) < 7.0:
            continue
        cx = math.floor(x / 5.0) * 5.0 + 2.5
        az = abs(math.floor(z / 5.0) * 5.0 + 2.5)
        h0 = 25.0 - 4.0 * smooth((cx - 170.0) / 40.0) - 11.0 * smooth((cx - 205.0) / 30.0)
        top = h0 - (0.0 if az < 5.0 else (1.0 if az < 10.0 else (4.0 if az < 15.0 else 8.0)))
        h = rng.uniform(2.0, 6.0)
        b.cone([x, top - h / 2.0 + 0.05, z], [1.0 + h * 0.2, h, 1.0 + h * 0.2], "#c8f4ff", r=[math.pi, 0.0, 0.0], collide=False)
    # the organ: pipes of ice against the back of the south chapel
    x0, x1, z0, z1 = ORGAN
    for k in range(17):
        x = x0 + 4.0 + k * 2.0
        h = 7.0 + 8.0 * (1.0 - abs(k - 8) / 8.5) + (1.2 if k % 2 else 0.0)
        b.box([x, f + 2.4 + h / 2.0, z1 - 1.4], [1.5, h, 1.5], "#a5e6ff", material="glass", alpha=0.6)
        b.box([x, f + 2.9, z1 - 2.3], [0.9, 0.9, 0.4], INK, collide=False)
    RIGS["organ"] = (x0 + 4.0, f, z1 - 1.4, 17, 2.0)
    b.box([170.0, f + 1.2, z1 - 1.8], [36.0, 2.4, 3.0], "#8fdcff")
    b.box([170.0, f + 1.9, z1 - 8.0], [7.0, 3.8, 2.4], "#c8f4ff")
    b.box([170.0, f + 3.6, z1 - 9.4], [5.6, 0.3, 1.2], WHITE)
    b.box([170.0, f + 0.7, z1 - 12.4], [4.4, 1.4, 1.6], "#a5e6ff")
    RIGS["folk"].append(((170.0, f + 1.4, z1 - 12.4), "organist", 0.0))
    for k in range(3):
        for s in (-1.0, 1.0):
            b.box([170.0 + s * 9.0, f + 0.6, 22.6 + k * 4.0], [11.0, 1.2, 1.4], "#a5e6ff")
            b.box([170.0 + s * 9.0, f + 2.2, 23.6 + k * 4.0], [11.0, 2.0, 0.4], "#a5e6ff")
    for s in (-1.0, 1.0):
        _hung(b, 170.0 + s * 12.0, 13.0, 30.0)
    # the 9:15
    lx0, lx1, lz0, lz1 = LOST
    cx, cz = 172.0, -36.0
    scenery.stub_track(b, 154.0, 186.0, cz, base=f)
    scenery.locomotive(b, cx, cz, "x", -1.0, "#7a2424", GOLD, base=f, name="9:15")
    b.box([cx + 1.0, f + 5.4, cz], [36.0, 10.8, 9.0], "#a5e6ff", material="glass", alpha=0.24)
    b.box([cx - 14.0, f + 4.0, cz - 1.0], [5.0, 13.0, 8.0], "#8fdcff", r=[0.1, 0.3, 0.25], collide=False, material="glass", alpha=0.4)
    b.box([cx + 13.0, f + 4.0, cz + 1.0], [5.0, 12.0, 8.0], "#8fdcff", r=[-0.12, 0.3, -0.25], collide=False, material="glass", alpha=0.4)
    _board(b, 170.0, -24.0, f, 11.0, 2.8, "THE 9:15. RUNNING LATE", "z+", "#1f4a8a", CREAM, 4.6)
    for dx in (-15.0, 15.0):
        _hung(b, 170.0 + dx, 13.0, -26.0)
    RIGS["folk"].append(((160.0, f, -25.4), "gazer", math.pi))
    # over the moulin, up on the ice, stakes to keep you out of it
    for dx, dz in ((-7.5, -7.5), (7.5, -7.5), (-7.5, 7.5), (7.5, 7.5)):
        g = LAND["ice"].top(205.0 + dx, dz) or 30.0
        _post_flag(b, 205.0 + dx, dz, g, OCHRE)
    # the two paths over the top: a stake every few yards
    for s in (-1.0, 1.0):
        for k in range(9):
            x = 107.5 + k * 15.0
            g = LAND["ice"].top(x, s * 32.5)
            if g is not None:
                _post_flag(b, x, s * 31.2, g, RED if k % 2 else OCHRE)


def _post_flag(b: ArenaArea, x: float, z: float, y: float, colour: str, h: float = 5.0) -> None:
    """A stake with a pennant on it (the client flies it)."""
    b.box([x, y + h / 2.0, z], [0.36, h, 0.36], TIMBER_DARK)
    RIGS["warn"].append((x, y + h - 0.2, z, colour))


def _bridges(b: ArenaArea) -> None:
    """The lines' two bridges over the crevasse: timber decks on tall
    frames, a rail either side, a lamp at each end."""
    for s in (-1.0, 1.0):
        z = s * 104.3
        slab(b, rect(244.0, 266.0, z - 8.0, z + 8.0), END_Y + 0.1, 1.4, TIMBER_LIGHT, studs=True)
        for x in (249.0, 261.0):
            for dz in (-6.4, 6.4):
                lo = CREV_Y + 2.0 * math.floor((abs(z + dz) - 77.5) / 5.0) - 0.2
                b.box([x, (lo + END_Y - 1.3) / 2.0, z + dz], [1.2, END_Y - 1.3 - lo, 1.2], TIMBER_DARK)
            b.box([x, END_Y - 2.0, z], [1.4, 1.2, 14.6], TIMBER)
        for dz in (-7.7, 7.7):
            _rail(b, "x", z + dz, 244.2, 265.8, END_Y + 0.1, 3.4)
        for x in (243.0, 267.0):
            for dz in (-9.4, 9.4):
                g = LAND["land"].height(x, z + dz) or END_Y
                b.box([x, g + 4.0, z + dz], [0.6, 8.0, 0.6], TAR)
                b.box([x, g + 8.6, z + dz], [1.3, 1.3, 1.3], LAMP, material="neon", collide=False)
                b.box([x, g + 9.45, z + dz], [1.8, 0.4, 1.8], IRON, collide=False)
        _board(b, 239.0, z - s * 13.0, LAND["land"].height(239.0, z - s * 13.0), 7.0, 2.0, "MIND THE GAP", "x-", "#c8302a", WHITE, 4.6)
        for x in (246.0, 264.0):
            for zz in (30.4, 39.6):
                b.box([x, END_Y + 1.9, s * zz], [0.6, 3.8, 0.6], TIMBER_DARK)
            for zz in (30.4, 39.6):
                b.box([255.0, END_Y + 3.4, s * zz], [18.0, 0.3, 0.3], "#d8c098")
    for k in range(9):
        z = -80.0 + k * 20.0
        _spikes(b, 248.6 if k % 2 else 261.6, z, CREV_Y, k + 90, ((GLOW, "#c8f4ff"), (GLOW_GREEN, "#a5f0e0"), (GLOW_DEEP, "#8fdcff"))[k % 3], 1.2)
        _pool(b, 250.0 if k % 2 else 260.0, z, CREV_Y, 6.0, ("ice", "green", "ice")[k % 3])


# ============================================================== radar hill
def _radar(b: ArenaArea, land: Land) -> None:
    """Radar Hill: three white domes and a dish going round, listening to
    the sky; a hut full of green screens; the best view on the line."""
    y = PADS["radar"]
    for x, z, d, h in ((180.0, -202.0, 18.0, 5.0), (207.0, -205.0, 14.0, 4.0), (214.0, -180.0, 11.0, 3.4)):
        b.box([x, y + h / 2.0, z], [d * 0.72, h, d * 0.72], "#c8d2ec")
        b.box([x, y + h - 0.2, z], [d * 0.8, 0.5, d * 0.8], RED)
        part = b.sphere([x, y + h + d * 0.4, z], [d, d, d], "#eef4ff", decal="pn_dome")
        part["dw"] = 1
        b.box([x, y + h + d * 0.9 + 0.4, z], [0.4, 1.4, 0.4], IRON, collide=False)
        b.box([x, y + h + d * 0.9 + 1.4, z], [0.8, 0.8, 0.8], "#d8302a", material="neon", collide=False)
        _pool(b, x - d * 0.55 - 1.0, z + 2.0, y, 6.0, "ice")
        _keep(rect(x - d / 2.0, x + d / 2.0, z - d / 2.0, z + d / 2.0))
    # the dish on its tower
    tx, tz = 193.0, -186.0
    for dx in (-3.0, 3.0):
        for dz in (-3.0, 3.0):
            b.box([tx + dx, y + 6.0, tz + dz], [0.9, 12.0, 0.9], IRON)
        b.box([tx + dx, y + 6.0, tz], [0.4, 0.5, 6.0], IRON)
    slab(b, rect(tx - 4.4, tx + 4.4, tz - 4.4, tz + 4.4), y + 12.6, 0.8, STEEL)
    flight(b, "z", tz + 17.0, tz + 4.4, tx - 2.4, tx + 2.4, y, y + 12.6, TIMBER_LIGHT, fill=y)
    RIGS["dish"] = (tx, y + 12.6, tz)
    b.mark("perch", tx + 3.0, y + 12.6, tz - 2.6)
    _keep(rect(tx - 6.0, tx + 6.0, tz - 6.0, tz + 19.0))
    # the listening hut
    area = rect(196.0, 212.0, -196.0, -184.0)
    area = rect(173.0, 187.0, -186.0, -174.0)
    building(b, area, y, 9.6, OCHRE, t=1.2, roof_colour="#3a3a52", floor_colour="#8a92b4", lights=LAMP, roof_t=0.8, studs_roof=False,
             doors={"z+": [(177.4, 182.6, y + 8.4)], "x+": [(-183.0, -177.4, y + 8.4)]})
    _sill(b, area, "z+", (177.4, 182.6), y, "#8a92b4", 1.2)
    _sill(b, area, "x+", (-183.0, -177.4), y, "#8a92b4", 1.2)
    b.box([180.0, y + 10.7, -180.0], [15.0, 0.5, 13.0], SNOW, studs=True)
    _sign(b, 180.0, y + 9.4, -174.0, 11.0, 1.4, "SHHH. LISTENING", "z+", "#1f4a8a", CREAM)
    b.box([179.0, y + 1.7, -183.4], [9.6, 2.6, 2.4], IRON)
    for k in range(3):
        _panel(b, 175.4 + k * 3.4, y + 5.0, -184.8, 3.0, 3.0, "pn_scope", "z+", INK, neon=True)
    RIGS["folk"].append(((179.0, y + 0.4, -180.8), "listener", math.pi))
    _keep(rect(170.0, 190.0, -189.0, -170.0))
    for x, z in ((190.0, -169.0), (212.0, -170.0), (173.0, -169.0)):
        _lamp(b, x, z, y, 9.0, 8.0)
    # a string of cairns marks the way up from the line
    for k in range(6):
        t = k / 5.0
        x, z = 150.0 + 30.0 * t, -128.0 - 38.0 * t
        g = land.height(x, z)
        b.box([x, g + 0.8, z], [2.6, 1.6, 2.6], ROCK_LIGHT)
        b.box([x, g + 2.2, z], [1.8, 1.2, 1.8], ROCK)
        b.box([x, g + 3.2, z], [1.0, 0.9, 1.0], ROCK_LIGHT)
        b.box([x, g + 4.0, z], [0.7, 0.7, 0.7], LAMP, material="neon", collide=False)


def _snow_shed(b: ArenaArea, land: Land) -> None:
    """The snow shed: the herders' line climbs to the vault under a roof on
    timber frames, open downhill, boarded uphill but for the gap at the
    halt; you can walk along the top of it."""
    x0, n, size = 140.0, 8, 11.5
    zc = -104.0
    for k in range(n):
        a, c = x0 + k * size, x0 + (k + 1) * size
        mid = (a + c) / 2.0
        g = _profile(a) - 0.3
        top = math.floor((_profile(mid) + 15.2) * 2.0) / 2.0
        for z in (zc - 8.6, zc + 8.6):
            b.box([a + 0.8, (g + top) / 2.0, z], [1.4, top - g, 1.4], TIMBER)
            b.box([a + 2.6, top - 2.2, z], [0.5, 5.0, 0.5], TIMBER_DARK, r=[0.0, 0.0, 0.8], collide=False)
        b.box([a + 0.8, top - 0.7, zc], [1.3, 1.4, 15.8], TIMBER)
        slab(b, rect(a, c, zc - 10.4, zc + 10.4), top + 0.9, 0.9, TIMBER_DARK)
        slab(b, rect(a + 0.3, c, zc - 9.8, zc + 9.8), top + 1.6, 0.7, SNOW, studs=True)
        _hung(b, mid, top, zc, LAMP)
        _pool(b, mid, zc + 9.0, land.height(mid, zc + 9.0), 5.0)
        if not (152.0 < mid < 190.0):
            lo = _profile(c)
            b.box([mid + 0.7, lo + 2.6, zc - 8.6], [size - 1.6, 5.2, 0.7], TIMBER_LIGHT)
            b.box([mid + 0.7, lo + 10.4, zc - 8.6], [size - 1.6, 3.6, 0.7], TIMBER_LIGHT)
        _icicles(b, a + 1.0, zc + 10.3, c - 1.0, zc + 10.3, top, 6, 300 + k)
    # the way up onto it, at the low end
    top = math.floor((_profile(x0 + size / 2.0) + 15.2) * 2.0) / 2.0 + 1.6
    g = land.height(122.0, -121.0)
    flight(b, "x", 114.0, 138.0, -118.6, -113.6, land.height(114.0, -116.0), top, TIMBER_LIGHT, fill=min(g, 3.0))
    slab(b, rect(138.0, 146.0, -118.6, -113.8), top, 0.8, TIMBER_LIGHT)
    for x in (139.0, 145.0):
        b.box([x, (3.0 + top - 0.8) / 2.0, -118.0], [0.9, top - 0.8 - 3.0, 0.9], TIMBER_DARK)
    b.mark("perch", 186.0, math.floor((_profile(186.0) + 15.2) * 2.0) / 2.0 + 1.6, -104.0)
    _sign(b, x0, 17.6, zc, 12.0, 1.8, "SNOW SHED", "x-", "#1f4a8a", CREAM)
    _keep(rect(x0 - 4.0, x0 + n * size + 4.0, zc - 12.0, zc + 12.0))
    _keep(rect(112.0, 148.0, -121.0, -112.0))


def _bath_street(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """Bath Street: the Harbour line climbs between lantern gates past the
    bath house, its terrace, the towels frozen stiff on the line."""
    for k in range(5):
        x = 144.0 + k * 22.0
        g = land.height(x, 104.0)
        for z in (95.4, 112.6):
            b.box([x, g + 8.6, z], [1.5, 18.0, 1.5], RED)
            b.box([x, g + 0.8, z], [2.4, 1.6, 2.4], TAR)
        b.box([x, g + 16.2, 104.0], [1.2, 1.2, 21.0], RED)
        b.box([x, g + 18.2, 104.0], [1.8, 1.0, 25.0], RED)
        b.box([x, g + 18.95, 104.0], [2.2, 0.5, 26.0], SNOW, collide=False)
        for z in (99.0, 104.0, 109.0):
            _hung(b, x, g + 15.6, z, LAMP)
        _pool(b, x + 4.0, 112.0, land.height(x + 4.0, 112.0), 5.0)
    RIGS["strings"] += [((144.0 + k * 22.0, land.height(144.0 + k * 22.0, 104.0) + 16.0, 95.4 if k % 2 else 112.6),
                         (166.0 + k * 22.0, land.height(166.0 + k * 22.0, 104.0) + 16.0, 112.6 if k % 2 else 95.4)) for k in range(4)]
    # the bath house: timber over stone, a roof terrace you can hold
    y = PADS["bath"]
    area = rect(196.0, 226.0, 119.0, 141.0)
    building(b, area, y, 11.0, "#a8643a", t=1.4, roof_colour=TIMBER, floor_colour="#8a92b4", lights=LAMP, roof_t=1.0,
             doors={"z-": [(207.0, 215.0, y + 9.0)], "z+": [(207.0, 215.0, y + 9.0)], "x-": [(127.0, 133.0, y + 9.0)]})
    for side, span in (("z-", (207.0, 215.0)), ("z+", (207.0, 215.0)), ("x-", (127.0, 133.0))):
        _sill(b, area, side, span, y, "#8a92b4", 1.4)
    b.box([211.0, y + 1.0, 119.0], [32.4, 2.0, 0.6], "#7a84ac", collide=False)
    b.parts.pop()
    for x in (199.4, 203.2, 218.8, 222.6):
        _window(b, x, y + 5.0, 119.0, "z-", int(x) % 4, 2.8, 4.2)
    _sign(b, 211.0, y + 10.2, 119.0, 16.0, 1.7, "THE BATH HOUSE", "z-", "#1f4a8a", CREAM)
    roof = y + 12.0
    _rail(b, "x", 119.6, 196.4, 225.6, roof, 3.0, WHITE)
    _rail(b, "z", 225.4, 120.0, 140.6, roof, 3.0, WHITE)
    flight(b, "x", 180.0, 196.0, 134.0, 139.6, land.height(181.0, 137.0), roof, TIMBER_LIGHT, fill=land.height(181.0, 137.0) - 0.5)
    b.mark("perch", 208.0, roof, 124.0)
    b.box([211.0, roof + 1.0, 134.0], [9.0, 2.0, 7.0], "#7a84ac")                                    # the tub on the roof
    b.box([211.0, roof + 2.05, 134.0], [7.6, 0.1, 5.6], "#2aa0a8", material="neon", collide=False)
    RIGS["steam"].append((211.0, roof + 2.2, 134.0, 1.0))
    RIGS["folk"] += [((209.0, roof + 0.7, 134.0), "bather", 0.4), ((213.2, roof + 0.7, 133.0), "bather", -1.2)]
    # inside: the plunge, benches, the stove
    b.box([211.0, y + 0.9, 130.0], [12.0, 1.8, 8.0], "#7a84ac")
    b.box([211.0, y + 1.85, 130.0], [10.4, 0.1, 6.4], "#2aa0a8", material="neon", collide=False)
    RIGS["steam"].append((211.0, y + 2.0, 130.0, 0.7))
    for z in (122.4, 137.6):
        b.box([221.4, y + 1.1, z], [6.0, 1.4, 2.4], TIMBER_LIGHT)
    b.cyl([199.6, y + 2.4, 123.4], [3.4, 4.0, 3.4], IRON, material="metal")
    b.box([199.6, y + 4.8, 123.4], [2.8, 0.9, 2.8], ROCK)
    _panel(b, 224.6, y + 6.2, 130.0, 8.0, 4.0, "pn_rules", "x-", CREAM)
    # the towels
    for x in (184.0, 194.0):
        b.box([x, y + 2.6, 145.0], [0.5, 6.8, 0.5], TIMBER_DARK)
    RIGS["towels"] = (189.0, y + 5.4, 145.0, 9.6)
    _keep(rect(178.0, 228.0, 116.0, 148.0))


# ======================================================== the two termini
SPRINGS = [("a1", rect(355.0, 375.0, 195.0, 205.0), 15.0), ("a2", rect(295.0, 315.0, 195.0, 205.0), 15.0),
           ("b1", rect(325.0, 350.0, 210.0, 225.0), 18.0), ("b2", rect(370.0, 390.0, 215.0, 230.0), 20.0),
           ("c1", rect(300.0, 315.0, 225.0, 235.0), 21.0), ("d1", rect(272.0, 287.0, 165.0, 175.0), 14.0)]


def _spring_house(b: ArenaArea, area: Rect, sz: float, roof: str) -> None:
    """The changing rooms at the end of the Harbour line: through them and
    out to the pools."""
    y = END_Y
    r = rect(322.0, 352.0, 174.0, 188.0)
    building(b, r, y, 10.0, "#a8643a", t=1.2, roof_colour="#4a3a52", floor_colour=TIMBER_LIGHT, lights=LAMP, roof_t=0.8, studs_roof=False,
             doors={"z-": [(332.0, 342.0, y + 8.6)], "z+": [(332.0, 342.0, y + 8.6)]})
    _snowy(b, r, y + 10.8, "#4a3a52", "x", 4, 1.6)
    for side in ("z-", "z+"):
        _sill(b, r, side, (332.0, 342.0), y, TIMBER_LIGHT, 1.2)
    _sign(b, 337.0, y + 9.6, 174.0, 14.0, 1.5, "TOWELS: GOOD LUCK", "z-", "#1f4a8a", CREAM)
    for k, x in enumerate((324.6, 327.2, 346.8, 349.4)):
        _window(b, x, y + 4.8, 174.0, "z-", k, 2.2, 3.6)
    for x, c in ((325.4, TEAL), (348.6, PINK)):
        for k in range(4):
            b.box([x, y + 3.4, 176.8 + k * 2.9], [3.0, 6.0, 2.6], c)
            b.box([x + (1.55 if x < 337.0 else -1.55), y + 4.0, 176.8 + k * 2.9 + 0.8], [0.12, 0.6, 0.3], GOLD, collide=False)
    _keep(rect(320.0, 354.0, 172.0, 192.0))


def _springs(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The hot springs: pools of lit turquoise water stepping up the hill,
    basalt round them, bathers up to their necks with snow on their heads,
    a barrel sauna, and a plank to jump in the snow from."""
    for key, area, y in SPRINGS:
        x0, x1, z0, z1 = area
        for r in ((x0 - 1.4, x1 + 1.4, z0 - 1.4, z0 + 0.08), (x0 - 1.4, x1 + 1.4, z1 - 0.08, z1 + 1.4),
                  (x0 - 1.4, x0 + 0.08, z0 + 0.08, z1 - 0.08), (x1 - 0.08, x1 + 1.4, z0 + 0.08, z1 - 0.08)):
            slab(b, rect(*r), y + 0.4, 0.9, "#5a5f86")
        b.box([(x0 + x1) / 2.0, y - 1.96, (z0 + z1) / 2.0], [x1 - x0, 0.1, z1 - z0], "#22949c", material="neon", collide=False)
        b.box([(x0 + x1) / 2.0, y - 0.55, (z0 + z1) / 2.0], [x1 - x0, 0.3, z1 - z0], "#6ff0f0", material="glass", alpha=0.42, collide=False)
        n = int((x1 - x0 + z1 - z0) / 5.0)
        for k in range(n):
            t = k / float(n)
            px = x0 - 1.6 + (x1 - x0 + 3.2) * ((t * 2.0) % 1.0)
            pz = z0 - 1.8 if t < 0.5 else z1 + 1.8
            s = 1.6 + 1.8 * _hash(k, x0, z0)
            if (z0 < 200.0 and 332.0 < px < 344.0) or s < 2.0:
                continue
            g = land.height(px, pz)
            b.box([px, g + s * 0.4, pz], [s * 1.2, s * 0.8, s], ("#4a4f78", "#5a5f86")[k % 2])
            b.box([px, g + s * 0.8 + 0.15, pz], [s, 0.3, s * 0.8], SNOW, collide=False)
        for k in range(3):
            RIGS["steam"].append((x0 + (x1 - x0) * (k + 0.5) / 3.0, y, (z0 + z1) / 2.0, 1.0))
        for k in range(2 if x1 - x0 < 18.0 else 3):
            RIGS["folk"].append(((x0 + 3.4 + k * 6.0, y - 1.9, (z0 + z1) / 2.0 + (2.0 if k % 2 else -2.0)), "bather", k * 2.1 + x0))
        _pool(b, (x0 + x1) / 2.0, z0 - 6.0, land.height((x0 + x1) / 2.0, z0 - 6.0), 6.0, "ice")
        _keep(rect(x0 - 4.0, x1 + 4.0, z0 - 4.0, z1 + 4.0))
    # the barrel sauna, on its side, a stove pipe through it
    x, z = 362.0, 239.0
    y = land.height(x, z)
    for k, (w, h) in enumerate(((5.0, 1.4), (7.4, 1.6), (8.4, 3.0), (7.4, 1.6), (5.0, 1.4))):
        yy = y + 0.8 + (0.0, 1.4, 3.0, 6.0, 7.6)[k]
        b.box([x, yy + h / 2.0, z], [15.0, h, w], ("#a8643a", "#b8743f")[k % 2])
    for dx in (-5.6, 0.0, 5.6):
        b.box([x + dx, y + 5.3, z], [0.6, 9.2, 8.7], IRON, collide=False)
    b.box([x, y + 9.95, z], [14.4, 0.4, 4.4], SNOW)
    b.box([x + 4.0, y + 12.0, z], [1.0, 4.4, 1.0], IRON)
    RIGS["smoke"].append((x + 4.0, y + 14.4, z, 1.0))
    b.box([x - 7.6, y + 4.4, z], [0.3, 6.0, 3.4], TIMBER_DARK, collide=False)
    b.box([x - 7.8, y + 5.6, z], [0.1, 1.6, 1.6], LAMP, material="neon", collide=False)
    for dx in (-4.6, 4.6):
        b.box([x + dx, y + 0.5, z], [1.4, 1.0, 7.0], TIMBER_DARK)
    _keep(rect(x - 10.0, x + 9.0, z - 6.0, z + 6.0))
    for x, z in ((337.0, 194.0), (318.0, 193.0), (292.0, 190.0), (354.0, 209.0), (320.0, 228.0), (358.0, 226.0), (392.0, 210.0), (268.0, 160.0)):
        if not blocked_by(KEEP, x, z, 0.5):
            _lamp(b, x, z, land.height(x, z), 8.0, 7.0)


def _vault(b: ArenaArea, area: Rect, sz: float, roof: str) -> None:
    """The seed vault: a blade of concrete standing out of the mountain, its
    face a panel of broken light; the long tunnel; the hall with every seed
    there is on its shelves, and one greenhouse, in case of spring."""
    y = END_Y
    con, dark = "#b4bedc", "#8a94b8"
    # the blade
    for s in (-1.0, 1.0):
        b.box([347.5 + s * 6.6, y + 14.0, -177.0], [2.4, 28.0, 8.0], con)
    b.box([347.5, y + 20.6, -177.4], [10.8, 14.8, 7.2], dark)
    b.box([347.5, y + 28.5, -177.0], [16.4, 1.0, 9.0], con)
    b.box([347.5, y + 29.2, -177.0], [15.6, 0.5, 8.4], SNOW)
    b.box([347.5, y + 11.9, -177.0], [10.8, 2.6, 8.0], con)
    _panel(b, 347.5, y + 20.6, -173.8, 10.4, 14.4, "pn_prism", "z+", "#58b8d8", neon=True, thick=0.5)
    RIGS["prism"] = (347.5, y + 20.6, -173.0)
    b.box([347.5, y + 0.2, -177.0], [10.8, 0.4, 8.0], dark)
    b.box([347.5, y + 11.9, -172.8], [10.6, 0.5, 0.4], GLOW, material="neon", collide=False)
    for s in (-1.0, 1.0):
        _pool(b, 347.5 + s * 11.0, -170.0, y, 6.0, "ice")
    # the tunnel, ribbed and lit
    b.box([347.5, y + 0.2, -193.0], [14.0, 0.4, 24.0], "#9aa6cc")
    for k in range(5):
        z = -183.0 - k * 5.0
        for s in (-1.0, 1.0):
            b.box([347.5 + s * 6.9, y + 6.0, z], [1.0, 12.0, 1.2], STEEL, material="metal")
            b.box([347.5 + s * 6.85, y + 3.4, z - 2.4], [0.3, 0.6, 3.6], GLOW, material="neon", collide=False)
        b.box([347.5, y + 11.6, z], [13.0, 0.8, 1.2], STEEL, material="metal")
    b.box([347.5, y + 11.4, -193.0], [2.0, 0.6, 22.0], LAMP, material="neon", collide=False)
    # the hall
    b.box([347.5, y + 0.2, -225.0], [55.0, 0.4, 40.0], "#c8d2ec")
    for k in range(4):
        b.box([326.5 + k * 14.0, y + 14.7, -225.0], [2.0, 0.6, 34.0], LAMP, material="neon", collide=False)
    cols = (RED, OCHRE, TEAL, BLUE, PINK, "#6fbf5a", CREAM, VIOLET)
    for i, x in enumerate((325.0, 334.0, 361.0, 370.0)):
        for half, (za, zc) in enumerate(((-243.0, -229.0), (-221.0, -209.0))):
            mid, run = (za + zc) / 2.0, zc - za
            for s in (-1.0, 1.0):
                b.box([x, y + 5.0, mid + s * (run / 2.0 - 0.2)], [3.0, 9.4, 0.4], IRON)
            for lvl in range(3):
                b.box([x, y + 1.2 + lvl * 3.0, mid], [3.0, 0.3, run - 0.8], IRON)
                n = int(run // 2.4)
                for j in range(n):
                    b.box([x, y + 2.3 + lvl * 3.0, za + 1.5 + j * (run - 1.0) / n], [2.4, 1.8, 1.9], cols[(i * 3 + j * 5 + lvl * 2 + half) % 8])
    # the greenhouse in the middle: the only green thing for a thousand miles
    gx, gz = 347.5, -230.0
    b.box([gx, y + 1.0, gz], [14.0, 1.2, 18.0], "#5a3a2a")
    for k in range(18):
        px, pz = gx - 5.0 + (k % 3) * 5.0, gz - 7.4 + (k // 3) * 2.9
        h = 1.0 + 2.6 * _hash(k, 3.0)
        b.box([px, y + 1.6 + h / 2.0, pz], [0.4, h, 0.4], "#4a9a3a", collide=False)
        b.box([px, y + 1.8 + h, pz], [1.8, 1.0, 1.8], ("#5ac84a", "#7ade5a", "#4ab83a")[k % 3], collide=False)
        if k % 4 == 1:
            b.box([px, y + 2.6 + h, pz], [0.8, 0.8, 0.8], (OCHRE, PINK, RED)[k % 3], collide=False)
    b.box([gx, y + 5.6, gz], [14.4, 9.6, 18.4], "#c8ffd8", material="glass", alpha=0.18)
    for dx in (-7.2, 7.2):
        for dz in (-9.2, 0.0, 9.2):
            b.box([gx + dx, y + 5.6, gz + dz], [0.5, 10.0, 0.5], WHITE)
    b.box([gx, y + 10.7, gz], [15.0, 0.5, 19.0], WHITE)
    b.box([gx, y + 10.2, gz], [10.0, 0.5, 14.0], GLOW_PINK, material="neon", collide=False)
    _board(b, gx, gz + 12.6, y + 0.4, 9.0, 2.4, "IN CASE OF SPRING", "z+", "#2a7a3a", CREAM, 4.4)
    RIGS["folk"] += [((gx + 10.4, y + 0.4, gz - 4.0), "botanist", -math.pi / 2.0), ((340.0, y + 0.4, -214.0), "stroll", (356.0, y + 0.4, -214.0))]
    _keep(rect(303.0, 397.0, -250.0, -172.0))


# ============================================================= March Beach
def _beach(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """March Beach.  It has everything a beach needs but a sun: deck chairs
    in rows facing where it will come up, parasols with snow on them, huts,
    a bar, a lifeguard in a parka, plastic palms -- and at the end of it the
    tin sun, which they hoist every so often to keep in practice."""
    y = END_Y
    hut = [RED, TEAL, OCHRE, BLUE, PINK, "#6fbf5a"]
    for k in range(6):
        x = 292.0 + k * 10.0
        r = rect(x - 3.6, x + 3.6, -54.0, -47.0)
        b.box([x, y + 4.2, -50.5], [7.2, 7.8, 7.0], hut[k])
        for j in range(3):
            b.box([x - 2.4 + j * 2.4, y + 4.2, -46.96], [1.1, 7.8, 0.1], WHITE, collide=False)
        b.box([x, y + 3.6, -46.8], [2.6, 5.6, 0.3], WHITE)
        b.box([x, y + 0.2, -50.5], [8.4, 0.5, 8.4], TIMBER_LIGHT)
        _snowy(b, r, y + 8.1, hut[(k + 3) % 6], "z", 3, 1.3, 0.5)
        _keep(rect(x - 5.0, x + 5.0, -56.0, -43.0))
    # the chairs, all looking east
    seats = []
    for i in range(3):
        for j in range(6):
            if (i, j) in ((1, 2), (2, 5)):
                continue
            x, z = 330.0 + i * 11.0, -26.0 + j * 10.0 + (3.0 if i % 2 else 0.0)
            seats.append((x, z, i, j))
            c = (RED, TEAL, OCHRE, BLUE, PINK)[(i * 2 + j) % 5]
            b.box([x + 0.6, y + 0.9, z], [3.8, 0.5, 2.4], c)
            b.box([x - 1.7, y + 2.0, z], [0.5, 2.6, 2.4], c, r=[0.0, 0.0, 0.0001])
            for s in (-1.0, 1.0):
                b.box([x + 0.4, y + 0.35, z + s * 1.1], [4.4, 0.7, 0.24], TIMBER_LIGHT)
            _keep(rect(x - 3.0, x + 3.6, z - 2.4, z + 2.4))
    for k, (x, z, i, j) in enumerate(seats):
        if k % 3 != 2:
            RIGS["folk"].append(((x + 0.2, y + 1.15, z), "sunbather", math.pi / 2.0))
    for k, (x, z) in enumerate(((335.4, -30.6), (346.4, -5.0), (335.4, 12.0), (357.6, 14.0), (346.4, 32.0))):
        b.box([x, y + 4.4, z], [0.5, 8.8, 0.5], WHITE)
        c = (RED, TEAL, OCHRE, PINK, BLUE)[k]
        for q, w in enumerate((8.6, 6.0, 3.2)):
            b.box([x, y + 8.6 + q * 0.8, z], [w, 0.8, w], c if q % 2 == 0 else WHITE)
        b.box([x, y + 10.9, z], [3.6, 0.6, 3.6], SNOW, collide=False)
        _keep(rect(x - 1.5, x + 1.5, z - 1.5, z + 1.5))
    # the bar
    bx, bz = 306.0, 32.0
    slab(b, rect(bx - 9.0, bx + 9.0, bz - 8.0, bz + 8.0), y + 0.5, 0.5, TIMBER_LIGHT, studs=True)
    for dx in (-8.0, 8.0):
        for dz in (-7.0, 7.0):
            b.box([bx + dx, y + 5.0, bz + dz], [0.9, 9.0, 0.9], TIMBER)
    for q, (w, d) in enumerate(((21.0, 19.0), (16.0, 14.0), (10.0, 8.6))):
        slab(b, rect(bx - w / 2.0, bx + w / 2.0, bz - d / 2.0, bz + d / 2.0), y + 10.6 + q * 1.4, 1.4, ("#d8b060", "#c89c50", "#d8b060")[q])
        slab(b, rect(bx - w / 2.0 + 0.4, bx + w / 2.0 - 0.4, bz - d / 2.0 + 0.4, bz + d / 2.0 - 0.4), y + 10.9 + q * 1.4, 0.3, SNOW)
    b.box([bx, y + 2.2, bz - 1.0], [12.0, 3.4, 2.4], TEAL)
    b.box([bx, y + 4.05, bz - 1.0], [12.8, 0.3, 3.2], DECK)
    for k in range(4):
        b.cyl([bx - 4.5 + k * 3.0, y + 1.6, bz - 4.0], [1.6, 2.2, 1.6], OCHRE)
    for k in range(6):
        b.box([bx - 5.0 + k * 2.0, y + 4.9, bz + 4.8], [0.8, 1.6, 0.8], (GLOW_PINK, GLOW_GREEN, LAMP, GLOW, VIOLET, "#d8602a")[k], material="neon", collide=False)
    b.box([bx, y + 2.3, bz + 4.8], [12.0, 3.6, 1.6], TIMBER)
    _sign(b, bx, y + 9.0, bz - 9.4, 16.0, 1.8, "OPEN IN MARCH", "z-", RED, WHITE)
    _keep(rect(bx - 12.0, bx + 12.0, bz - 11.0, bz + 11.0))
    # the lifeguard's chair
    lx, lz = 371.0, -24.0
    for dx in (-2.4, 2.4):
        for dz in (-2.4, 2.4):
            b.box([lx + dx, y + 4.4, lz + dz], [0.7, 8.8, 0.7], WHITE)
    slab(b, rect(lx - 3.4, lx + 3.4, lz - 3.4, lz + 3.4), y + 9.0, 0.5, RED)
    b.box([lx - 2.4, y + 11.6, lz], [0.5, 4.6, 6.0], WHITE)
    b.box([lx - 1.0, y + 10.0, lz], [2.4, 1.6, 3.0], WHITE)
    flight(b, "z", lz + 14.0, lz + 3.4, lx - 2.6, lx + 2.6, y, y + 9.0, TIMBER_LIGHT, fill=y)
    b.mark("perch", lx + 1.6, y + 9.0, lz + 1.4)
    RIGS["folk"].append(((lx - 0.6, y + 10.8, lz), "lifeguard", math.pi / 2.0))
    _keep(rect(lx - 5.0, lx + 5.0, lz - 5.0, lz + 16.0))
    # palms, of the kind that need no watering
    for k, (x, z) in enumerate(((284.0, 4.0), (322.0, -36.0), (322.0, 46.0), (380.0, 34.0), (284.0, -30.0))):
        for j in range(6):
            b.box([x + 0.14 * j * j * 0.4, y + 1.0 + j * 2.2, z], [1.4 - j * 0.1, 2.2, 1.4 - j * 0.1], ("#a8784a", "#8a5f3a")[j % 2])
        hx = x + 1.6
        for a in range(6):
            t = a * math.tau / 6.0
            b.box([hx + math.sin(t) * 2.4, y + 13.6, z + math.cos(t) * 2.4], [1.5, 0.3, 5.0], "#3ab84a" if a % 2 else "#2a9a3f",
                  r=[0.3, t, 0.0], collide=False)
            b.box([hx + math.sin(t) * 2.0, y + 14.0, z + math.cos(t) * 2.0], [1.0, 0.25, 2.6], SNOW, r=[0.26, t, 0.0], collide=False)
        b.box([hx, y + 13.4, z], [1.8, 1.4, 1.8], "#8a5f3a", collide=False)
        for a in range(4):
            j = a + 1                                    # (a light on each ring of the trunk, as it leans)
            b.box([x + 0.056 * j * j - 0.7 + 0.05 * j - 0.16, y + 1.0 + j * 2.2, z + (0.3 if a % 2 else -0.3)], [0.4, 0.4, 0.4],
                  (GLOW_PINK, LAMP, GLOW_GREEN, GLOW)[a], material="neon", collide=False)
        _pool(b, x, z, y, 7.0)
        _keep(rect(x - 2.0, x + 2.0, z - 2.0, z + 2.0))
    # a sandcastle nobody has knocked down
    sx, sz = 296.0, -14.0
    b.box([sx, y + 1.4, sz], [12.0, 2.8, 12.0], SAND)
    b.box([sx, y + 4.2, sz], [7.0, 2.8, 7.0], SAND_DARK)
    for dx in (-5.0, 5.0):
        for dz in (-5.0, 5.0):
            b.box([sx + dx, y + 2.9, sz + dz], [3.0, 5.8, 3.0], SAND)
            for ddx in (-1.0, 1.0):
                for ddz in (-1.0, 1.0):
                    b.box([sx + dx + ddx, y + 6.2, sz + dz + ddz], [0.9, 0.8, 0.9], SAND, collide=False)
    b.box([sx, y + 7.4, sz], [3.0, 3.6, 3.0], SAND)
    b.box([sx, y + 10.6, sz], [0.3, 2.8, 0.3], TIMBER, collide=False)
    RIGS["warn"].append((sx, y + 11.8, sz, RED))
    _keep(rect(sx - 8.0, sx + 8.0, sz - 8.0, sz + 8.0))
    # a net, an ice-cream cart that is doing no trade, a notice
    for z in (16.0, 28.0):
        b.box([368.0, y + 3.6, z], [0.5, 7.2, 0.5], WHITE)
    b.box([368.0, y + 5.6, 22.0], [0.1, 2.6, 11.6], WHITE, material="glass", alpha=0.35, collide=False)
    b.box([316.0, y + 1.9, -34.0], [5.0, 3.0, 3.2], WHITE)
    b.box([316.0, y + 2.4, -34.0], [5.1, 0.8, 3.3], PINK, collide=False)
    b.box([316.0, y + 6.4, -34.0], [6.0, 0.6, 4.4], PINK, collide=False)
    for dx in (-2.2, 2.2):
        b.box([316.0 + dx, y + 4.8, -34.0], [0.3, 3.0, 0.3], WHITE, collide=False)
    _keep(rect(312.0, 320.0, -37.0, -31.0))
    _board(b, 276.0, 14.0, y, 12.0, 3.4, "MARCH BEACH. NO SWIMMING, NO SUN, NO REFUNDS", "x-", OCHRE, INK, 5.0)
    # the tin sun's gantry, and its winch
    gx = 391.0
    for z in (-15.0, 15.0):
        b.box([gx, y + 22.0, z], [2.0, 44.0, 2.0], TIMBER_DARK)
        for k in range(5):
            b.box([gx, y + 5.0 + k * 9.0, z], [2.6, 0.8, 2.6], IRON, collide=False)
    b.box([gx, y + 44.6, 0.0], [2.4, 1.6, 33.0], TIMBER)
    b.box([gx, y + 45.7, 0.0], [2.2, 0.6, 32.0], SNOW, collide=False)
    b.box([gx - 5.0, y + 1.6, 17.0], [3.4, 3.2, 3.4], IRON)
    RIGS["tinsun"] = (gx, y, 0.0, 34.0)
    RIGS["folk"].append(((gx - 8.4, y, 17.0), "hoister", math.pi / 2.0))
    _keep(rect(gx - 11.0, gx + 9.0, -18.0, 21.0))


# =============================================================== the edges
def _rock_wall(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The mountains round the west, the north and the east, the ledge the
    snowplough works along, the ice cliffs either side of the open lead."""
    def ground_at(x: float, z: float) -> float:
        best = land.height(x, z)
        for v in ("berg", "ice", "rock"):
            t = LAND[v].top(x, z)
            if t is not None and t < 60.0:
                best = max(best, t)
        return best
    rim(b, ground_at, rng, (ROCK_DARK, ROCK, ROCK_LIGHT), cap=SNOW, rise=14.0, spread=20.0, step=24.0, keep=KEEP,
        sides=("x-", "x+"), buttress=0.35)
    hx, hz, m = b.half_x, b.half_z, b.margin
    # the north: rock either side of the plough's ledge
    x = -hx - m
    while x < hx + m - 1.0:
        w = 24.0
        if -152.0 <= x < 130.0:
            x = 130.0
            continue
        x1 = min(hx + m, x + w)
        if x < -152.0 < x1:
            x1 = -152.0
        top = max(ground_at(min(max(u, -hx + 1.0), hx - 1.0), -hz + 3.0) for u in (x - 6.0, x, (x + x1) / 2.0, x1, x1 + 6.0)) + 16.0 + rng.uniform(0.0, 20.0)
        for k, (y0, y1) in enumerate(((0.0, top * 0.5), (top * 0.5, top * 0.82), (top * 0.82, top))):
            b.box([(x + x1) / 2.0, (y0 + y1) / 2.0, -hz - m / 2.0], [x1 - x, y1 - y0, m], (ROCK_DARK, ROCK, ROCK_LIGHT)[k])
        b.box([(x + x1) / 2.0, top + 1.2, -hz - m / 2.0], [(x1 - x) * 0.94, 2.4, m * 0.8], SNOW, collide=False)
        b.box([(x + x1) / 2.0 + 2.0, top * 0.5 + 0.6, -hz + 0.9], [(x1 - x) * 0.7, 1.2, 1.8], SNOW, collide=False)
        x = x1
    # ... which runs in a gallery: rock below, an arcade of lit arches over it
    b.box([-11.0, 17.0, -hz - m / 2.0], [282.0, 34.0, m], ROCK_DARK)
    for k in range(15):
        x = -142.0 + k * 18.7
        b.box([x, 6.0 + 2.0 * (k % 3), -hz + 1.6], [13.0 - k % 4, 15.0 + 4.0 * (k % 3), 3.2], (ROCK, ROCK_LIGHT)[k % 2])
        b.box([x, 14.0 + 4.0 * (k % 3), -hz + 1.6], [12.4 - k % 4, 1.0, 3.0], SNOW, collide=False)
        b.box([x + 9.3, 28.0, -hz + 0.9], [3.0, 11.6, 1.8], ROCK_LIGHT)
        b.box([x, 27.0, -hz + 0.15], [13.4, 9.4, 0.3], "#1c2450", collide=False)
        b.box([x, 32.7, -hz + 0.7], [15.8, 2.2, 1.4], ROCK_LIGHT)
        b.box([x, 29.4, -hz + 0.7], [1.1, 1.5, 1.1], LAMP, material="neon", collide=False)
        b.box([x, 30.9, -hz + 0.7], [0.3, 1.8, 0.3], TAR, collide=False)
    b.box([-11.0, 34.2, -hz - m / 2.0], [282.0, 0.5, m - 0.4], SNOW, collide=False)
    for s in (-1.0, 1.0):
        b.box([-11.0, 34.7, -hz - 9.0 + s * 1.6], [282.0, 0.4, 0.4], "#d8e0f8", collide=False, material="metal")
        px = -152.0 - 3.0 if s < 0 else 130.0 + 3.0
        b.box([px, 40.0, -hz - 9.0], [10.0, 13.0, 13.0], ROCK, collide=False)
        b.box([px + (-s) * 5.06, 40.0, -hz - 9.0], [0.1, 9.4, 7.4], INK, collide=False)
        b.box([px, 47.0, -hz - 9.0], [11.0, 1.4, 14.0], SNOW, collide=False)
    RIGS["plough"] = (-146.0, 124.0, 34.9, -hz - 9.0)
    # the south: ice cliffs up to the lead
    for lo, hi in ((-hx - m, SEA[0]), (SEA[1], hx + m)):
        n = int(round((hi - lo) / 22.0))
        for k in range(n):
            x0, x1 = lo + (hi - lo) * k / n, lo + (hi - lo) * (k + 1) / n
            top = max(ground_at(min(max(u, -hx + 1.0), hx - 1.0), hz - 3.0) for u in (x0 - 6.0, (x0 + x1) / 2.0, x1 + 6.0)) + 14.0 + rng.uniform(0.0, 18.0)
            _ice_cliff(b, x0, x1, top, k + (40 if lo > 0 else 0))
    _frozen_falls(b, -318.0, land)


def _ice_cliff(b: ArenaArea, x0: float, x1: float, top: float, k: int) -> None:
    """A length of the ice front: two buttresses of old blue ice, one proud
    of the other, banded and split, snow on their ledges, and here and there
    a light a long way in."""
    hz, m = b.half_z, b.margin
    mid = x0 + (x1 - x0) * (0.36 + 0.28 * _hash(k, 1.0))
    for j, (a, c) in enumerate(((x0, mid), (mid, x1))):
        out = 0.4 + 3.4 * _hash(k, 2.0 + j)
        t = top - 7.0 * _hash(k, 4.0 + j)
        z = hz - out
        if any(blocked_by(KEEP, x, z, 1.5) for x in (a + 1.0, (a + c) / 2.0, c - 1.0)):
            out, z = 0.0, hz
        cuts = [0.0, t * (0.26 + 0.1 * _hash(k, 6.0 + j)), t * (0.56 + 0.1 * _hash(k, 8.0 + j)), t * 0.82, t]
        for q in range(4):
            back = 0.5 * q
            b.box([(a + c) / 2.0, (cuts[q] + cuts[q + 1]) / 2.0, (z + back + hz + m) / 2.0], [c - a, cuts[q + 1] - cuts[q], hz + m - z - back],
                  ("#2b78d6", "#469ff0", "#74cdfb", "#b4ecff")[q], material="glass")
            if q and _hash(k, j, q) > 0.35:
                b.box([(a + c) / 2.0 + 1.5 * (_hash(k, q) - 0.5), cuts[q] + 0.25, z + back - 0.3], [(c - a) * (0.5 + 0.4 * _hash(j, q, k)), 0.5, 1.6], SNOW, collide=False)
        b.box([(a + c) / 2.0, t + 0.8, (z + 2.2 + hz + m) / 2.0], [(c - a) * 0.94, 1.6, hz + m - z - 2.6], SNOW, collide=False)
        if c - a > 8.0:
            # a split down its face, black at the back of it
            x = a + (c - a) * (0.25 + 0.5 * _hash(k, 9.0 + j))
            b.box([x, cuts[1] * 0.55, z - 0.02], [0.7, cuts[1] * 0.9, 0.3], ABYSS, collide=False)
            b.box([x + 0.8, (cuts[1] + cuts[2]) / 2.0, z + 0.48], [0.5, (cuts[2] - cuts[1]) * 0.9, 0.3], ABYSS, collide=False)
            if (k + j) % 3 == 0:
                _veins(b, a + (c - a) * 0.62, z, "z-", 2.0, cuts[1] - 0.4, k * 7 + j, (GLOW, GLOW_DEEP, GLOW_GREEN)[(k // 3) % 3], reach=(c - a) * 0.3)
            if (k + j) % 2:
                _icicles(b, a + 1.5, z + 0.9, c - 1.5, z + 0.9, cuts[3], 5, k * 3 + j)


def _frozen_falls(b: ArenaArea, x: float, land: Land) -> None:
    """Behind the herders' tents, where the melt came over the ice front all
    summer: a waterfall standing stock still, a light behind it."""
    z = b.half_z - 4.4
    y = land.height(x, z - 3.0)
    for k in range(9):
        w = 2.0 + 1.4 * _hash(k, 31.0)
        h = 33.0 - 1.3 * abs(k - 4) + 3.0 * _hash(k, 32.0)
        px = x - 11.2 + k * 2.8
        b.box([px, y + h / 2.0, z + 0.9 * (k % 2)], [w, h, 1.8 + 0.8 * _hash(k, 33.0)], ("#a5e6ff", "#d8f6ff", "#8fdcff")[k % 3], material="glass")
        b.box([px + 0.3, y + h * 0.34, z - 1.0 + 0.9 * (k % 2)], [w * 0.7, h * 0.62, 1.2], ("#d8f6ff", "#a5e6ff")[k % 2], material="glass")
        if k % 2:
            b.box([px + 1.4, y + h * 0.42, z + 0.1], [0.5, h * 0.7, 0.9], GLOW, material="neon", collide=False)
    for k, (dx, dz, w, h) in enumerate(((-9.0, -3.0, 5.0, 2.0), (-3.4, -3.6, 4.0, 3.0), (2.4, -3.2, 5.4, 1.8), (8.2, -3.4, 4.2, 2.6))):
        b.box([x + dx, y + h / 2.0, z + dz], [w, h, 3.0], (ICE_PALE, "#c8f4ff")[k % 2], studs=True)
        b.box([x + dx, y + h + 0.2, z + dz], [w * 0.7, 0.4, 2.0], SNOW, collide=False)
    b.box([x, y + 34.6, z + 2.0], [26.0, 1.6, 5.0], SNOW, collide=False)
    _pool(b, x, z - 9.0, y, 9.0, "ice")
    _keep(rect(x - 14.0, x + 14.0, z - 6.0, b.half_z))


def _beyond(b: ArenaArea, rng: random.Random) -> None:
    """What lies past the edge: mountains in steps of rock and snow, and to
    the south the pack going away to the horizon."""
    hx, hz = b.half_x, b.half_z

    far_rock, far_snow = ("#3a4a92", "#4456a2"), ("#8ea8ea", "#a3bcf4")

    def peak(x: float, z: float, w: float, h: float, tiers: int) -> None:
        """A mountain in steps, its ridge running off crooked to either side:
        rock at the foot, snow from half way."""
        px, pz = 0.0, 0.0
        for k in range(tiers):
            f = k / float(tiers)
            tw, td = w * (1.0 - f) ** 1.25 + 7.0, w * 0.7 * (1.0 - f) ** 1.25 + 6.0
            px += rng.uniform(-0.05, 0.05) * w * (1.0 - f)
            pz += rng.uniform(-0.03, 0.03) * w * (1.0 - f)
            snow = f > 0.5 or (k % 3 == 2 and f > 0.2)
            b.box([x + px, h * (f + 0.5 / tiers) - 3.0, z + pz], [tw, h / tiers + 0.02 * k, td],
                  (far_snow if snow else far_rock)[k % 2], collide=False, r=[0.0, rng.uniform(0.04, 0.5) * rng.choice((-1.0, 1.0)), 0.0])
    for k in range(15):
        peak(-600.0 + k * 86.0 + rng.uniform(-24.0, 24.0), -hz - 150.0 - rng.uniform(0.0, 80.0), rng.uniform(120.0, 200.0),
             rng.uniform(90.0, 190.0), 11)
    for k in range(9):
        peak(-640.0 + k * 160.0, -hz - 330.0, rng.uniform(230.0, 300.0), rng.uniform(190.0, 300.0), 13)
    for s in (-1.0, 1.0):
        for k in range(7):
            peak(s * (hx + 130.0 + rng.uniform(0.0, 80.0)), -330.0 + k * 96.0, rng.uniform(110.0, 170.0), rng.uniform(60.0, 130.0), 9)
    # the pack
    b.box([0.0, 0.2, hz + 416.0], [1900.0, 1.0, 800.0], "#1f63b8", collide=False)
    for k in range(120):
        x, z = rng.uniform(-820.0, 820.0), hz + 40.0 + 700.0 * rng.random() ** 1.6
        if abs(x) < 90.0 and z < hz + 170.0:
            continue
        w, d = rng.uniform(24.0, 70.0), rng.uniform(16.0, 44.0)
        b.box([x, 1.0 + (k % 7) * 0.06, z], [w, 1.6, d], (SNOW, SNOW_SHADE, SNOW_LILAC)[k % 3], r=[0.0, rng.uniform(0.0, 3.1), 0.0], collide=False)
    for x, z, w, h in ((-260.0, hz + 180.0, 60.0, 34.0), (210.0, hz + 250.0, 90.0, 50.0), (-520.0, hz + 300.0, 120.0, 60.0), (470.0, hz + 160.0, 70.0, 40.0)):
        for q in range(4):
            b.box([x + q * w * 0.1, h * (q + 0.5) / 4.0, z], [w * (1.0 - q * 0.2), h / 4.0, w * 0.6 * (1.0 - q * 0.16)], ("#4fb4fa", "#74d2fd", "#a3e8ff", SNOW)[q],
                  r=[0.0, 0.3, 0.0], collide=False)


def _lead(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The open lead along the south: black water with ice in it, the edge
    where the bear lives, warning boards."""
    x0, x1, z0, z1 = SEA
    m = b.margin
    b.box([0.0, -14.0, (z0 + z1 + m) / 2.0], [x1 - x0, 1.0, z1 + m - z0], "#123a7a", collide=False, r=[0.0, 0.0001, 0.0])
    slab(b, rect(x0, x1, z0, z1 + m), -72.0, 1.0, "#0c1c3c")
    b.water(0.0, (z0 + z1 + m) / 2.0, x1 - x0, z1 + m - z0, WATER, "#1f63c8")
    for side in (rect(x0 - 5.0, x0 + 0.07, z0, z1 + m), rect(x1 - 0.07, x1 + 5.0, z0, z1 + m), rect(x0 - 5.0, x1 + 5.0, z0 - 5.0, z0 + 0.07)):
        b.box([(side[0] + side[1]) / 2.0, -7.0, (side[2] + side[3]) / 2.0], [side[1] - side[0], 13.9, side[3] - side[2]], "#3f94e6")
    for k in range(20):
        x, z = rng.uniform(x0 + 8.0, x1 - 8.0), rng.uniform(z0 + 8.0, z1 + 8.0)
        RIGS["floes"] = RIGS.get("floes", []) + [(x, WATER, z, rng.uniform(4.0, 11.0))]
    for x in (-120.0, -40.0, 40.0, 120.0):
        _board(b, x, 211.0, land.height(x, 211.0), 9.0, 2.4, ("BEAR", "SEA")[int((x + 120.0) / 80.0) % 2], "z-", "#c8302a", WHITE, 4.4)
    RIGS["bear"] = (58.0, land.height(58.0, 203.0), 203.0)


def _scatter(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """What the wind and the ice have left lying about the plain: slabs
    thrown up along the ridges, boulders of snow, the odd sled."""
    for open_ground in (rect(-122.0, 122.0, 163.0, 194.0), rect(-46.0, 46.0, 38.0, 106.0), rect(-46.0, 46.0, -118.0, -36.0),
                        rect(-44.0, 44.0, -40.0, 40.0), rect(4.0, 74.0, 102.0, 136.0), rect(-304.0, -238.0, 186.0, 242.0)):
        _keep(open_ground)
    n = tries = 0
    while n < 46 and tries < 3000:
        tries += 1
        x, z = rng.uniform(-228.0, 232.0), rng.uniform(-204.0, 204.0)
        if _off(x, z) < 17.0 or blocked_by(KEEP, x, z, 4.0) or (96.0 < x < 268.0 and abs(z) < 132.0 and not 88.0 < abs(z)) or abs(_cave_head(x, z)) < 1.0:
            continue
        r = _ridge(x, z)
        if r < 3.0 and rng.random() > 0.25:
            continue
        y = land.height(x, z)
        if y < 0.5:
            continue
        _shard(b, x, z, y, rng.uniform(3.4, 6.4), rng.uniform(6.0, 12.0), rng.uniform(0.0, math.tau), rng.uniform(0.3, 0.75),
               rng.choice((ICE_PALE, "#c8f4ff", ICE_MID, "#8fdcff")))
        _keep(rect(x - 4.0, x + 4.0, z - 4.0, z + 4.0))
        n += 1
    n = tries = 0
    while n < 60 and tries < 3000:
        tries += 1
        x, z = rng.uniform(-392.0, 392.0), rng.uniform(-240.0, 205.0)
        if _off(x, z) < 14.0 or blocked_by(KEEP, x, z, 3.0) or (92.0 < x < 270.0 and abs(z) < 132.0) or abs(_cave_head(x, z)) < 1.0 or _in(BEACH, x, z, 3.0):
            continue
        y = land.height(x, z)
        if y < 0.5 or LAND["berg"].top(x, z) is not None or LAND["rock"].top(x, z) is not None:
            continue
        s = rng.uniform(1.8, 4.4)
        rock = x > 108.0 or x < -240.0
        b.box([x, y + s * 0.4, z], [s * 1.3, s * 0.9, s], (ROCK if rock else ICE_MID) if n % 3 else ROCK_LIGHT if rock else ICE_PALE)
        b.box([x, y + s * 0.85 + 0.25, z], [s * 1.1, 0.5, s * 0.86], SNOW)
        _keep(rect(x - 3.0, x + 3.0, z - 3.0, z + 3.0))
        n += 1


def _cave_head(x: float, z: float) -> float:
    """Small where a stair comes up out of the caves (nothing is left lying
    about there)."""
    if -72.0 < x < -22.0 and 90.0 < abs(z) < 110.0:
        return 0.0
    return 9.0


def _thin_marks(b: ArenaArea, land: Land) -> None:
    """The thin ice's warnings: black and yellow pennants down both sides of
    every stretch, a board at each end, and the sledges of planks."""
    texts = ("THIN ICE", "TWO AT A TIME")
    planks = []
    for lane, path in (("a", LANE_A), ("b", LANE_B)):
        for k, s in enumerate(_stretches()[lane]):
            n = int((s["d1"] - s["d0"]) / 11.0) + 1
            for side in (-1.0, 1.0):
                for i in range(n + 1):
                    x, z, _yaw = _side(path, s["d0"] + (s["d1"] - s["d0"]) * i / n, side * 16.4)
                    if _thin(math.floor(x / 5.0) * 5.0 + 2.5, math.floor(z / 5.0) * 5.0 + 2.5) or blocked_by(KEEP, x, z, 0.4):
                        continue
                    _post_flag(b, x, z, land.height(x, z), OCHRE if i % 2 else INK, 4.4)
            for end, d in ((0, s["d0"] - 6.0), (1, s["d1"] + 6.0)):
                side = 1.0 if end == 0 else -1.0
                x, z, yaw = _side(path, d, side * 11.0)
                facing = ("x-" if end == 0 else "x+") if abs(math.sin(yaw)) > 0.7 else ("z-" if (math.cos(yaw) > 0) == (end == 0) else "z+")
                if not blocked_by(KEEP, x, z, 1.0):
                    _board(b, x, z, land.height(x, z), 6.4, 2.6, texts[end], facing, "#f2c42a", INK, 4.6)
            # a sledge of planks just short of it, on the outside
            for side in (1.0 if (path[0][1] < 0) else -1.0, -1.0 if (path[0][1] < 0) else 1.0):
                x, z, yaw = _side(path, s["d0"] - 13.0, side * 15.0)
                if blocked_by(KEEP, x, z, 3.0) or land.height(x, z) < 0.5:
                    continue
                planks.append((lane, k, x, z))
                break
    for lane, k, x, z in planks:
        y = max(land.height(x + dx, z + dz) for dx in (-3.0, 0.0, 3.0) for dz in (-2.0, 0.0, 2.0))
        b.box([x, y + 0.9, z], [8.0, 0.4, 3.6], TIMBER_LIGHT)
        for s in (-1.0, 1.0):
            b.box([x, y + 0.2, z + s * 1.5], [9.4, 0.4, 0.5], TIMBER_DARK)
            b.box([x + 2.6, y + 0.55, z + s * 1.5], [0.4, 0.4, 0.4], TIMBER_DARK, collide=False)
            b.box([x - 2.6, y + 0.55, z + s * 1.5], [0.4, 0.4, 0.4], TIMBER_DARK, collide=False)
        for j in range(4):
            b.box([x, y + 1.3 + j * 0.42, z + (0.2 if j % 2 else -0.2)], [7.2, 0.36, 2.8], (DECK, TIMBER_LIGHT)[j % 2])
        b.box([x - 4.4, y + 3.0, z], [0.4, 5.6, 0.4], TIMBER_DARK)
        b.box([x - 4.4, y + 6.2, z], [1.0, 1.2, 1.0], LAMP, material="neon", collide=False)
        _pool(b, x, z, y, 7.0)
        b.mark("planks", x, y + 1.0, z, lane=lane, stretch=k)
        _keep(rect(x - 6.0, x + 6.0, z - 3.5, z + 3.5))


# ==================================================================== rigs
def _grid(b: ArenaArea, land: Land, s: float = 10.0) -> Dict[str, Any]:
    """The lie of the land on a coarse grid, for whatever the client blows
    along it (0: open water, a hole)."""
    nx, nz = int(2.0 * HALF[0] / s) + 1, int(2.0 * HALF[1] / s) + 1
    h = []
    for j in range(nz):
        for i in range(nx):
            x, z = -HALF[0] + i * s, -HALF[1] + j * s
            y = land.height(min(x, HALF[0] - 1.0), min(z, HALF[1] - 1.0))
            for v in ("berg", "ice", "rock"):
                t = LAND[v].top(x, z)
                if t is not None and t > 0.5:
                    y = max(y, t)
            if _thin(x, z):
                y = ICE + PANE
            h.append(int(y) if y == int(y) else round(y, 1))
    return {"x0": round(b.ox - HALF[0], 1), "z0": round(b.oz - HALF[1], 1), "s": s, "nx": nx, "nz": nz, "h": h}


def _rigs(b: ArenaArea, land: Land) -> None:
    """Everything that moves (static/js/worlds/rail_rivals/polarnight.js)."""
    def at(p: Sequence[Any]) -> List[Any]:
        return b.at(*p[:3]) + list(p[3:])

    def lay(pts: Sequence[Tuple[float, float]], lift: float = 0.0, every: float = 4.0, loop: bool = False) -> List[List[float]]:
        pts = list(pts) + ([pts[0]] if loop else [])
        out = []
        for x, z in densify(pts, every)[: -1 if loop else None]:
            out.append(b.at(x, land.height(x, z) + lift, z))
        return out
    b.rig("pn_sky", 0.0, 0.0, 0.0)
    b.rig("pn_fox", 0.0, 0.0, 0.0)
    lie = _grid(b, land)
    b.rig("pn_air", 0.0, 0.0, 0.0, g=lie)
    b.rig("pn_sheen", 0.0, 0.0, 0.0, g=lie)
    b.rig("pn_smoke", 0.0, 0.0, 0.0, pts=[at(p) for p in RIGS["smoke"]])
    b.rig("pn_steam", 0.0, 0.0, 0.0, pts=[at(p) for p in RIGS["steam"]])
    b.rig("pn_strings", 0.0, 0.0, 0.0, runs=[[at(p), at(q)] for p, q in RIGS["strings"]])
    b.rig("pn_pennants", 0.0, 0.0, 0.0, pts=[at(p) for p in RIGS["warn"]])
    b.rig("pn_flags", 0.0, 0.0, 0.0, runs=[[at(p), at(q), n] for p, q, n in RIGS["flags"]])
    b.rig("pn_fires", 0.0, 0.0, 0.0, pts=[at(p) for p in RIGS["fires"]])
    b.rig("pn_ship", SHIP_X, 30.0, -150.0, dress=[at(p) for p in RIGS["dress"]], rags=[at(p) for p in RIGS["rag"]],
          ensign=at(RIGS["ensign"]))
    b.rig("pn_beam", *RIGS["beam"])
    b.rig("pn_dogs", -275.0, PADS["dogs"], 0.0, pts=[at(p) for p in RIGS["dogs"]])
    b.rig("pn_team", -262.0, FLOE, -60.0, pts=lay(TEAM, loop=True))
    r = RIGS["herd"]
    b.rig("pn_herd", (r[0] + r[1]) / 2.0, PADS["corral"], (r[2] + r[3]) / 2.0, n=9, seed=4,
          area=[round(r[0] + b.ox, 1), round(r[1] + b.ox, 1), round(r[2] + b.oz, 1), round(r[3] + b.oz, 1)])
    b.rig("pn_sledges", RIGS["sledges"][0][0], 20.0, RIGS["sledges"][0][1], pts=lay(RIGS["sledges"], every=3.0))
    b.rig("pn_bear", *RIGS["bear"], span=34.0)
    b.rig("pn_sealife", -115.0, -7.0, 0.0,
          tanks=[[round(t[0] + b.ox, 1), round(t[1] + b.ox, 1), round(t[2] + b.oz, 1), round(t[3] + b.oz, 1)] for t in TANKS],
          pools=[[round(b.ox + x, 1), round(b.oz + z, 1), w, d] for x, z, w, d in
                 ((-262.0, -150.0, 22.0, 9.0), (-262.0, 150.0, 22.0, 9.0), (82.0, 73.0, 14.0, 13.0), (82.0, -73.0, 14.0, 13.0))])
    b.rig("pn_lead", 0.0, WATER, 232.0, w=130.0, d=26.0, floes=[at(p) for p in RIGS["floes"]])
    b.rig("pn_penguin", 4.0, PADS["terminal"] + 0.4, 154.0, yaw=math.pi)
    x0, x1, y, z = RIGS["plough"]
    b.rig("pn_plough", x0, y, z, l=x1 - x0)
    b.rig("pn_breaker", 0.0, 0.6, 410.0, span=190.0)
    b.rig("pn_dish", *RIGS["dish"])
    b.rig("pn_sculptor", *RIGS["sculptor"])
    b.rig("pn_props", 78.0, 10.0, 178.0, pts=[at(p) for p in RIGS["props"]])
    b.rig("pn_sock", *RIGS["sock"])
    bx, by, bz, half, deep = RIGS["belt"]
    b.rig("pn_belt", bx, by, bz, a=half, b=deep)
    x0, x1, zc, y = RIGS["curling"]
    b.rig("pn_curling", x0, y, zc, l=x1 - x0)
    r = RIGS["floor"]
    b.rig("pn_floor", (r[0] + r[1]) / 2.0, CAVE + 0.3, (r[2] + r[3]) / 2.0, w=r[1] - r[0], d=r[3] - r[2], ball=at(RIGS["glitter"]))
    x0, y, z, n, _step = RIGS["organ"]
    b.rig("pn_organ", x0, y, z, n=n)
    b.rig("pn_prism", *RIGS["prism"])
    x, y, z, _h = RIGS["tinsun"]
    b.rig("pn_tinsun", x, y, z)
    x0, x1, y, z, g = RIGS["gantry"]
    b.rig("pn_gantry", x0, y, z, l=x1 - x0, ground=g, water=RIGS["cut"][4] - 0.4)
    x, y, z, w = RIGS["towels"]
    b.rig("pn_towels", x, y, z, w=w)
    b.rig("pn_fridge", *RIGS["fridge"])
    folk = []
    for entry in RIGS["folk"]:
        p, role = entry[0], entry[1]
        yaw, q, hole = 0.0, None, None
        for extra in entry[2:]:
            if isinstance(extra, (int, float)):
                yaw = round(float(extra), 3)
            elif q is None and role == "stroll":
                q = b.at(*extra)
            else:
                hole = b.at(*extra)
        folk.append(b.at(*p) + [role, yaw, q, hole])
    b.rig("pn_folk", 0.0, 0.0, 0.0, list=folk)


# the dog team's run, out from the yard and round by the Patience's bows
TEAM = [(-252.0, -14.0), (-243.0, -34.0), (-240.0, -62.0), (-244.0, -88.0), (-258.0, -100.0), (-276.0, -96.0), (-290.0, -78.0),
        (-292.0, -56.0), (-282.0, -40.0), (-266.0, -30.0)]


# ================================================================ the build
# where the ground plate is open: the caves, the thin ice, the glacier's
# cathedral, the crevasse, the lead
HOLES = [rect(-300.0, -230.0, -175.0, -125.0), rect(-300.0, -230.0, 125.0, 175.0), rect(-230.0, -60.0, -150.0, 150.0),
         rect(-60.0, 110.0, -110.0, 110.0), rect(110.0, 240.0, -85.0, 85.0), rect(240.0, 270.0, -135.0, 135.0),
         rect(SEA[0], SEA[1], SEA[2], HALF[1] + 16.0)]
BEACH = rect(270.0, 400.0, -58.0, 58.0)


def _pads() -> List[Tuple[str, Rect, Optional[float], float]]:
    """The level ground each place stands on: (name, where, its height or
    None for whatever the middle of it has, how far the snow eases to it)."""
    out = [
        ("light", rect(-395.0, -330.0, -18.0, 18.0), 26.0, 14.0),
        ("dogs", rect(-316.0, -258.0, -20.0, 20.0), None, 8.0),
        ("tent0", rect(-390.0, -355.0, 195.0, 230.0), None, 6.0),
        ("tent1", rect(-348.0, -332.0, 197.0, 213.0), None, 5.0),
        ("tent2", rect(-326.0, -310.0, 218.0, 234.0), None, 5.0),
        ("tent3", rect(-354.0, -338.0, 224.0, 240.0), None, 5.0),
        ("tent4", rect(-308.0, -292.0, 196.0, 212.0), None, 5.0),
        ("corral", rect(-302.0, -240.0, 188.0, 240.0), None, 8.0),
        ("hall", rect(-45.0, 45.0, -120.0, -40.0), TOWN, 6.0),
        ("garden", rect(-45.0, 45.0, 40.0, 104.0), TOWN, 6.0),
        ("diamond", rect(-40.0, 40.0, -40.0, 40.0), TOWN, 6.0),
        ("igloo0", rect(-34.0, -14.0, 110.0, 130.0), FLOE, 5.0),
        ("igloo1", rect(-52.0, -32.0, 114.0, 134.0), FLOE, 5.0),
        ("igloo2", rect(-68.0, -48.0, 106.0, 126.0), FLOE, 5.0),
        ("works", rect(-122.0, 40.0, -200.0, -136.0), FLOE, 6.0),
        ("runway", rect(-122.0, 122.0, 163.0, 193.0), FLOE, 6.0),
        ("terminal", rect(-20.0, 20.0, 140.0, 164.0), FLOE, 5.0),
        ("belt", rect(22.0, 58.0, 146.0, 166.0), FLOE, 5.0),
        ("hangar", rect(-82.0, -42.0, 138.0, 168.0), FLOE, 5.0),
        ("curling", rect(5.0, 72.0, 104.0, 134.0), FLOE, 5.0),
        ("mouth", rect(62.0, 95.0, -20.0, 20.0), FLOE, 6.0),
        ("bath", rect(178.0, 230.0, 114.0, 150.0), 10.0, 6.0),
        ("radar", rect(168.0, 222.0, -216.0, -164.0), RADAR_Y, 6.0),
        ("term_a", rect(300.0, 392.0, 143.0, 192.0), END_Y, 6.0),
        ("term_b", rect(300.0, 392.0, -180.0, -143.0), END_Y, 6.0),
        ("beach", rect(268.0, 400.0, -60.0, 60.0), END_Y, 6.0),
    ]
    out += [("shack%d" % k, rect(x - 6.0, x + 14.0, z - 7.0, z + 7.0), FLOE + (1.5 if k % 2 else 0.0), 5.0)
            for k, (x, z, _c) in enumerate(SHACKS)]
    for key, area, y in SPRINGS:
        out.append((key, rect(area[0] - 5.0, area[1] + 5.0, area[2] - 5.0, area[3] + 5.0), y, 4.0))
        out.append((key + "_bed", area, y - 2.0, 0.0))
    return out


def build(b: ArenaArea) -> None:
    rng = random.Random(0x90A)
    del KEEP[:]
    for store in (BASES, RIGS, PADS, LAND):
        store.clear()
    for key in ("smoke", "folk", "steam", "flags", "warn", "dogs", "strings", "fires", "floes", "props"):
        RIGS[key] = []
    b.extra.update({
        "accent": "#6af0c8", "twist": "thinice",
        "lanes": {"a": world_lane(b, LANE_A, YS), "b": world_lane(b, LANE_B, YS)},
        "names": {"a": "the Harbour line", "b": "the Herders' line"},
        "thinice": {"half": THIN_HALF, "top": ICE + PANE, "slush": SLUSH, "stretches": _stretches()},
        "drown_y": DROWN_Y, "drown_what": "the polar sea",
    })
    land = _land()
    PADS["cave_n"] = PADS["cave_s"] = TOWN
    LAND["land"] = land
    _ice_masses(b, land)
    ground(b, SNOW_SHADE, soil=ICE_DEEP, material="", holes=HOLES)
    _lay_land(b, land)
    _under(b)
    _tracks(b)
    _panes(b)
    start_yard(b, "a", LANE_A, 1.0, "SOLVIK", RED, KEEP, base=QUAY, post=TIMBER_DARK, sign_bg=CREAM, sign_fg=INK)
    start_yard(b, "b", LANE_B, -1.0, "SIIDA", BLUE, KEEP, base=QUAY, post=TIMBER_DARK, sign_bg=CREAM, sign_fg=INK)
    terminus(b, "a", LANE_A, -1.0, "HOT SPRINGS", RED, KEEP, base=END_Y, sign_bg=CREAM, sign_fg=INK, house=_spring_house)
    terminus(b, "b", LANE_B, 1.0, "SEED VAULT", BLUE, KEEP, base=END_Y, sign_bg=CREAM, sign_fg=INK, house=_vault)
    common.place_depots(b, DEPOTS, LANE_OF, BASES, KEEP)
    levers_at(b, land, LANE_OF, LEVER_SPOTS, KEEP)
    common.place_coal(b, COAL, BASES, rng, KEEP)
    _ship(b)
    _bergs(b)
    _solvik(b, rng, land)
    _light(b, land)
    _dogyard(b, land)
    _siida(b, rng, land)
    _hotel(b, rng)
    _plaza(b, land)
    _garden(b, rng, land)
    _ice_bar(b)
    _caves(b, rng)
    _works(b, rng, land)
    _airfield(b, rng, land)
    _curling(b, land)
    _shacks(b, rng, land)
    _cathedral(b, rng)
    _bridges(b)
    _radar(b, land)
    _snow_shed(b, land)
    _bath_street(b, rng, land)
    _springs(b, rng, land)
    _beach(b, rng, land)
    _thin_marks(b, land)
    _lead(b, rng, land)
    _rock_wall(b, rng, land)
    _beyond(b, rng)
    _scatter(b, rng, land)
    telegraph(b, LANE_A, 1.0, ground=land.height, skip=_no_pole, colour=TIMBER_DARK)
    telegraph(b, LANE_B, -1.0, ground=land.height, skip=_no_pole, colour=TIMBER_DARK)
    _rigs(b, land)
    for x, z, name in ((-350, -150, "Solvik"), (-350, 150, "Siida"), (-262, -150, "the harbour ice"), (-262, 150, "the bay"),
                       (-205, -150, "the Patience"), (-205, 150, "the Blue Arch"), (-205, 0, "the Sisters"),
                       (-360, 0, "the lighthouse"), (-285, 0, "the dog yard"), (-388, -240, "the church"),
                       (-374, 212, "the great tent"), (-270, 215, "the corral"), (0, 0, "the diamond"), (0, -80, "Hotel Zero"),
                       (0, 75, "the sculpture garden"), (-72, -170, "the ice works"), (0, 178, "the airfield"),
                       (35, 119, "the curling"), (-125, 0, "the fishing huts"), (130, 0, "the glacier"), (255, 0, "the crevasse"),
                       (196, -186, "Radar Hill"), (186, -104, "the snow shed"), (186, 104, "Bath Street"), (211, 130, "the bath house"),
                       (335, 0, "March Beach"), (350, -150, "the seed vault"), (350, 150, "the hot springs"), (0, 232, "the open lead"),
                       (90, -80, "Glacier Foot"), (90, 80, "Meltwater Reach"), (-112, -102, "Patience Sound"), (-112, 102, "Seal Sound")):
        b.landmark(float(x), float(z), name)
    b.camera(-120.0, 30.0, -110.0, -205.0, 34.0, -150.0)
    b.camera(-112.0, 26.0, 116.0, -205.0, 24.0, 150.0)
    b.camera(34.0, 30.0, 40.0, -10.0, 14.0, -60.0)
    b.camera(-326.0, 26.0, -140.0, -350.0, 10.0, -215.0)
    b.camera(286.0, 34.0, 60.0, 380.0, 20.0, -10.0)


def _no_pole(x: float, z: float) -> bool:
    return blocked_by(KEEP, x, z, 1.0) or _thin(x, z, 6.0) or _in(ARCH, x, z, 3.0) or _in(SHIP, x, z, 3.0) or \
        LAND["land"].height(x, z) < 0.5
