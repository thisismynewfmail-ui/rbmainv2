"""Toadstool Atoll: a ring of mossy land round a glowing lagoon at violet
dusk, and standing on it toadstools as big as cathedrals.  In the middle of
the lagoon is the Queen: five storeys of frills round a stalk, stairs from
one to the next, and high up under her cap, behind a veil of lace, the
idol.  Round her stand the great caps, each a hill you can walk about on:
the two gates either side of the way up from each landing -- the north one
climbed by a stair of little toadstools, the south one so old that a lobe
of it has sagged to the ground and makes a ramp -- the Bell, the Leaner,
and the Funnel at the lagoon's edge, hollow all the way down.  Silk bridges
go from cap to cap.  North is the Tipsy Toadstool, a tavern on three floors
of a hollow stalk; south Snail Harbour, whose houses are the shells of
giant snails; up in the corners the spore mills over their puffball
terraces, down in the others the snail's garden and the fallen log across
the creek.  And underneath it all is the Mycelium: tunnels of white
threads, down through the two Breathing Holes, up again under the Queen, in
the tavern's cellar, at the harbour and inside the Funnels.

Layout (north is -z; the Scarlet Corsairs' ship off the west shore, the
Azure Buccaneers' off the east)::

    z -94   spore mill   puffballs  ( THE TIPSY TOADSTOOL )  puffballs   spore mill
    z -76                 the Bell  ====  the balcony  ====  the Bell
    z -60                              ( the fairy ring )
    z -42   north gate                                              north gate
    z -22        ====    the Funnel == [            ] == the Funnel    ====
   SCARLET  landing  ( the Breathing  [   THE QUEEN  ]  Breathing )  landing    BLUE
    QUEEN               Hole )   ===== [  lagoon    ] =====  ( Hole              MARLIN
    z  44   south gate                 [            ]                south gate
    z  48        the creek  [ fallen log ]        [ fallen log ]  the creek
    z  74                the Leaner == the harbour's lookout == the Leaner
    z  92   snail's garden        ( SNAIL HARBOUR )           snail's garden

The halves are mirror images; the west is the warm half (coral, amber,
rose), the east the cool one (violet, teal, azure), so anybody can see which
side of the lagoon they are on.

Ways across: the root bridges over the lagoon and past the Queen's foot;
the silk bridges, gate to Funnel to the Queen's third storey, or round the
north by the Bell and the tavern's balcony, or round the south by the
Leaner and the harbour's lookout; the shore paths; and the Mycelium.  The
Funnels breathe: step into one, down in the Mycelium or at the door among
the lily pads, and it carries you up to the top of its cap.

The twist is the spore bloom (``extra["twist"] = "spores"``,
app/game/worlds/area_rules/plunder_bay/toadstool.py): the toadstools breathe
in, and out, and for half a minute everybody on the island is as light as
thistledown.  Cap gems grow on the tops of the caps -- the tavern's and the
Queen's own among them, which nobody can climb -- and treasure sails.
"""
from __future__ import annotations

import math
import random
from typing import Callable, Dict, List, Optional, Sequence, Set, Tuple

from ..calamity_coast.town import skirt
from ..kit import ArenaArea, carve, flight, letters, sign_decal, slab
from .common import IRON, SEA_TOP, SEABED, SHIP_X, SHORE_X, Isle, galleon
from .wilds import mirror

Rect = Tuple[float, float, float, float]
Cells = Set[Tuple[int, int]]

HALF = (170.0, 120.0)
SKY = {"top": "#4a28a4", "horizon": "#ff9fc0", "sun": [0.34, 0.56, 0.76], "clouds": 0.5, "tint": "#ffd4b4"}
AMBIENT = "#c4b2f0"
GROUND = "#22b8c4"
FOG = 640.0

# ----------------------------------------------------------------- colours
CREAM = "#fff1dc"
MOSS = ("#52eca0", "#42d890", "#68f8b2", "#4ae298")
MOSS_HI = ("#a2f47c", "#8ee86c", "#b4fc90")            # up on the hills
PATH = ("#ecdcf4", "#e2cfee", "#f4e8f8")               # crushed shell, lilac in this light
SANDS = ("#f8cfe4", "#eec0da", "#fcdcec")              # the beaches
WET = ("#b494d4", "#a686c8")
BED = ("#3a8fc0", "#3484b4", "#4299ca")                # the shallows
DEEP = ("#2a6cb0", "#2560a4", "#2f76ba")               # the lagoon
WATER = "#1fb2c0"
SEA = "#1a94b4"
STALK = ("#fff2e2", "#f6e4d4", "#ead6ca")
EARTH = ("#7562c8", "#6958ba", "#8270d6")              # the ground under it all
SOIL = ("#8c6cc4", "#7e60b6", "#9a78d2")
THREAD = "#f6f2ff"
PALE = ("#efe6ff", "#e2d6f8", "#f8f2ff")               # silk and roots
ROOT = ("#d8c4ec", "#cbb4e2", "#e4d4f4")
GOLD = "#ffc83a"
GLOW = "#5affc8"
WOOD = ("#b87e54", "#a66f48", "#c89066")
DARKWOOD = "#6a4230"
BARK = ("#8a5e52", "#7c5248", "#98695c")
PITH = ("#f0c08c", "#e6b27c", "#f8cc9c")
LAMP = "#ffc46a"

LOOKS: Dict[str, Dict[str, object]] = {
    "coral": {"cap": ("#ff5b4c", "#f44c42", "#ff7062"), "spot": CREAM, "plate": "#ffb09c", "gill": "#ffe0d0", "lit": "#ff8c62"},
    "rose": {"cap": ("#ff4f93", "#f03f86", "#ff6fa8"), "spot": "#fff0f6", "plate": "#ffa6cc", "gill": "#ffdcec", "lit": "#ff6cb0"},
    "amber": {"cap": ("#ffa030", "#f68f28", "#ffb650"), "spot": CREAM, "plate": "#ffd090", "gill": "#fff0d0", "lit": "#ffb034"},
    "violet": {"cap": ("#9a5ef2", "#8a4ee2", "#ae7aff"), "spot": "#ffe58a", "plate": "#d0acff", "gill": "#eee0ff", "lit": "#a86cff"},
    "teal": {"cap": ("#22cfc0", "#1abfb0", "#4ae0d0"), "spot": "#f4fffc", "plate": "#96ecdf", "gill": "#d8fff8", "lit": "#36e0c4"},
    "azure": {"cap": ("#3a8cff", "#2f7cf0", "#5aa4ff"), "spot": "#eaf6ff", "plate": "#a8ccff", "gill": "#dcecff", "lit": "#4aa6ff"},
    "lime": {"cap": ("#b4ee44", "#a2e034", "#c8fa66"), "spot": "#ffffff", "plate": "#e0ffa8", "gill": "#f4ffd8", "lit": "#c4f040"},
    "plum": {"cap": ("#c43ae0", "#b02ecc", "#d65cf0"), "spot": "#ffe58a", "plate": "#f0b0ff", "gill": "#fbe4ff", "lit": "#ff74ec"},
    "queen": {"cap": ("#ff3658", "#ec284c", "#ff5673"), "spot": "#fff4e0", "plate": "#ffa8b0", "gill": "#ffe6e0", "lit": "#ff7a7a"},
}
WARM = ("coral", "amber", "rose")            # the west's small fry
COOL = ("violet", "teal", "azure")           # ... and the east's


def mix(a: str, c: str, t: float) -> str:
    va = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    vc = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(int(round(p + (q - p) * t)) for p, q in zip(va, vc))


# ------------------------------------------------------------------ layout
UNDER = -18.0                                   # the Mycelium's floor
CEIL = -6.0                                     # and the underside of everything over it
LAGOON = (54.0, 48.0)                           # its half sizes
LAGOON_BED = -4.2
COURT = 4.0                                     # the Queen's court, round her foot
STOREYS = ((22.5, 13.6), (17.0, 23.2), (11.5, 32.8))    # her frills: how wide, how high
QUEEN_R = 28.0
QUEEN_PLATE = 44.0                              # the underside of her cap
PIT = (64.0, 92.0, -14.0, 14.0)                 # the Breathing Hole
FUNNEL = (41.0, -22.0)                          # hollow from its cap to the Mycelium
FUNNEL_R = 13.0
FUNNEL_TOP = 21.8
SHAFT = 4.6                                     # the half width of the hollow
TAVERN = (0.0, -88.0)
FLOORS = (4.8, 14.4, 24.0)                      # the tavern's (the cellar is at -6)
CELLAR = -6.0
TAVERN_OUT, TAVERN_IN = 16.0, 13.4              # its stalk's walls
TAVERN_PLATE = 34.5
HARBOUR = (18.0, 96.0)                          # the basin's half width, and its north quay
LOOKOUT = (0.0, 83.0, 16.0)                     # the harbourmaster's roof
MILL = (98.0, -94.0)
MILL_Y = 12.0
LOG = (56.0, 33.0, 63.0, 3.2)                   # the fallen log: x, z0, z1, its floor
CREEK = [(36.0, 30.0), (56.0, 47.0), (74.0, 60.0), (92.0, 66.0), (118.0, 68.0)]
# the great toadstools: name, x, z, radius, top, stalk, look in the east, in the west
GREAT = [
    ("north gate", 88.0, -42.0, 17.0, 24.0, 6.0, "violet", "coral"),
    ("south gate", 86.0, 46.0, 16.0, 22.0, 6.4, "teal", "amber"),
    ("the Bell", 46.0, -76.0, 15.0, 30.0, 5.2, "azure", "rose"),
    ("the Leaner", 48.0, 74.0, 14.0, 25.0, 5.0, "rose", "coral"),
]

CAPS: List[Dict[str, float]] = []               # every cap you can stand on, as it is built
SHADES: List[Tuple[float, float, float, float]] = []    # x, z, R, height: what shades the ground
LAMPS: List[Tuple[float, float, float]] = []    # where the glow bulbs hang


# =============================================================== the raster
def raster(pred: Callable[[float, float], bool], area: Rect, c: float) -> Cells:
    """The cells of ``area``, ``c`` across, whose middles ``pred`` says yes to."""
    x0, x1, z0, z1 = area
    out = set()
    for i in range(int(round((x1 - x0) / c))):
        for j in range(int(round((z1 - z0) / c))):
            if pred(x0 + (i + 0.5) * c, z0 + (j + 0.5) * c):
                out.add((i, j))
    return out


def tiles(cells: Cells, longest: int = 99) -> List[Tuple[int, int, int, int]]:
    """Cells as the few rectangles a greedy sweep makes of them."""
    left = set(cells)
    out = []
    for cell in sorted(cells, key=lambda q: (q[1], q[0])):
        if cell not in left:
            continue
        i, j = cell
        w = 1
        while (i + w, j) in left and w < longest:
            w += 1
        h = 1
        while h < longest and all((i + k, j + h) in left for k in range(w)):
            h += 1
        for a in range(w):
            for d in range(h):
                left.discard((i + a, j + d))
        out.append((i, i + w, j, j + h))
    return out


def fill(b: ArenaArea, cells: Cells, area: Rect, c: float, y0: float, y1: float, colour, studs: bool = True,
         longest: int = 99, **kw) -> None:
    """The cells as solid boxes from y0 to y1; ``colour`` one, or several to
    take in turn."""
    x0, z0 = area[0], area[2]
    for k, (i0, i1, j0, j1) in enumerate(tiles(cells, longest)):
        col = colour if isinstance(colour, str) else colour[k % len(colour)]
        b.box([x0 + (i0 + i1) * c / 2.0, (y0 + y1) / 2.0, z0 + (j0 + j1) * c / 2.0],
              [(i1 - i0) * c, y1 - y0, (j1 - j0) * c], col, studs=studs, **kw)


def around(x: float, z: float, r: float, c: float) -> Rect:
    """A square of whole cells about (x, z) that a disc of radius r fits in."""
    s = math.ceil(r / c - 1e-6) * c
    return (x - s, x + s, z - s, z + s)


def reach(x: float, z: float, cx: float, cz: float, n: float = 2.0) -> float:
    """How far (x, z) is from (cx, cz) as a circle measures it (n = 2), or
    something squarer (n more)."""
    if n == 2.0:
        return math.hypot(x - cx, z - cz)
    return (abs(x - cx) ** n + abs(z - cz) ** n) ** (1.0 / n)


def disc(b: ArenaArea, x: float, z: float, r: float, y0: float, y1: float, colour, c: float = 2.0, n: float = 2.0,
         inner: float = 0.0, keep: Optional[Callable[[float, float], bool]] = None, studs: bool = True, **kw) -> None:
    """A round slab in whole cells (squarer the bigger ``n`` is), a ring if it
    has an ``inner`` radius."""
    area = around(x, z, r, c)
    cells = raster(lambda px, pz: inner <= reach(px, pz, x, z, n) < r and (keep is None or keep(px, pz)), area, c)
    fill(b, cells, area, c, y0, y1, colour, studs=studs, **kw)


def tube(b: ArenaArea, area: Rect, c: float, cells: Cells, bands: Sequence[Tuple[float, float, str]],
         holes: Sequence[Tuple[float, float, float, float, float, float]] = (), studs: bool = False) -> None:
    """Walls: the cells through every band (y0, y1, colour), with openings
    (x0, x1, z0, z1, y0, y1) left in them.  Cells with the same openings are
    cut together, so a plain stretch of wall is one box from band to band."""
    groups: Dict[Tuple[int, ...], Cells] = {}
    for i, j in cells:
        px, pz = area[0] + (i + 0.5) * c, area[2] + (j + 0.5) * c
        key = tuple(k for k, h in enumerate(holes) if h[0] < px < h[1] and h[2] < pz < h[3])
        groups.setdefault(key, set()).add((i, j))
    for key, mine in sorted(groups.items()):
        for ya, yb, colour in bands:
            pieces = [(ya, yb)]
            for k in key:
                h0, h1 = holes[k][4], holes[k][5]
                pieces = [q for lo, hi in pieces for q in ((lo, min(hi, h0)), (max(lo, h1), hi)) if q[1] - q[0] > 1e-6]
            for lo, hi in pieces:
                fill(b, mine, area, c, lo, hi, colour, studs=studs)


def box(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, colour: str, **kw):
    xa, xb = sorted((x0, x1))
    za, zb = sorted((z0, z1))
    return b.box([(xa + xb) / 2.0, (y0 + y1) / 2.0, (za + zb) / 2.0], [xb - xa, y1 - y0, zb - za], colour, **kw)


def rod(b: ArenaArea, a, c, w: float, colour: str, **kw):
    """A thread, a rope or a root from a to c (never solid)."""
    vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    n = math.sqrt(vx * vx + vy * vy + vz * vz) or 1.0
    return b.box([(a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0], [w, n, w], colour, collide=False,
                 r=[math.acos(max(-1.0, min(1.0, vy / n))), math.atan2(vx, vz), 0.0], **kw)


_TOPS: Dict[Tuple[int, int], List[Tuple[float, float, float, float, float]]] = {}
_SEEN = [0]                                     # how many of the parts are filed in it


def floor(b: ArenaArea, x: float, z: float, below: float = 60.0) -> float:
    """The highest solid top under (x, z) at or below ``below`` (the kit's
    surface stops at 0, and looks through every part for it)."""
    for part in b.parts[_SEEN[0]:]:
        if not part.get("col") or "r" in part or part.get("a", 1.0) <= 0.0:
            continue
        px, py, pz = part["p"]
        sx, sy, sz = part["s"]
        k = {"cyl": 0.86, "sph": 0.78}.get(part["t"], 1.0)
        sx, sz = sx * k / 2.0, sz * k / 2.0
        top = py + sy * (0.78 if part["t"] == "sph" else 1.0) / 2.0
        entry = (px - b.ox - sx, px - b.ox + sx, pz - b.oz - sz, pz - b.oz + sz, top)
        for i in range(int(entry[0] // 8), int(entry[1] // 8) + 1):
            for j in range(int(entry[2] // 8), int(entry[3] // 8) + 1):
                _TOPS.setdefault((i, j), []).append(entry)
    _SEEN[0] = len(b.parts)
    best = -40.0
    for x0, x1, z0, z1, top in _TOPS.get((int(x // 8), int(z // 8)), ()):
        if best < top <= below and x0 <= x <= x1 and z0 <= z <= z1:
            best = top
    return best


def lowest(b: ArenaArea, x: float, z: float, r: float, below: float = 60.0) -> float:
    """The lowest ground under a thing ``r`` across its middle."""
    return min(floor(b, x + dx * r, z + dz * r, below) for dx in (-1, 0, 1) for dz in (-1, 0, 1))


# ================================================================ the ground
def _noise(x: float, z: float) -> float:
    return (math.sin(x * 0.17 + z * 0.09) * math.cos(z * 0.13 - x * 0.07)
            + 0.5 * math.sin(x * 0.05 + z * 0.21 + 1.3))


def _smooth(e0: float, e1: float, v: float) -> float:
    k = max(0.0, min(1.0, (v - e0) / (e1 - e0)))
    return k * k * (3.0 - 2.0 * k)


def _to_line(points, x: float, z: float) -> float:
    best = 1e9
    for (ax, az), (cx, cz) in zip(points, points[1:]):
        vx, vz = cx - ax, cz - az
        t = max(0.0, min(1.0, ((x - ax) * vx + (z - az) * vz) / (vx * vx + vz * vz)))
        best = min(best, math.hypot(x - ax - vx * t, z - az - vz * t))
    return best


HILLS = [
    # x, z, rx, rz, height, how much of it is flat on top
    (98.0, -96.0, 46.0, 36.0, 9.6, 0.30),        # the mill's hill
    (0.0, -92.0, 46.0, 28.0, 2.6, 0.50),         # the tavern's rise
    (30.0, -84.0, 13.0, 12.0, 3.4, 0.20),        # moss cushions
    (24.0, -103.0, 11.0, 9.0, 4.0, 0.25),
    (62.0, -74.0, 12.0, 11.0, 3.6, 0.20),
    (66.0, -34.0, 11.0, 9.0, 3.4, 0.25),
    (108.0, -58.0, 12.0, 14.0, 4.6, 0.20),
    (74.0, -58.0, 10.0, 8.0, 3.0, 0.20),
    (104.0, 34.0, 12.0, 9.0, 1.8, 0.30),
    (68.0, 33.0, 10.0, 8.0, 3.6, 0.25),
    (70.0, 76.0, 12.0, 10.0, 3.4, 0.20),
    (92.0, 94.0, 26.0, 18.0, 3.4, 0.45),         # the snail's garden
    (28.0, 62.0, 10.0, 8.0, 3.0, 0.25),
    (60.0, 98.0, 14.0, 12.0, 4.2, 0.20),
    (104.0, 54.0, 10.0, 7.0, 3.0, 0.20),
    (80.0, 102.0, 12.0, 8.0, 4.2, 0.20),
    (34.0, 104.0, 9.0, 6.0, 0.0, 0.20),
    (62.0, -106.0, 9.0, 7.0, 3.4, 0.25),
    (110.0, -36.0, 7.0, 8.0, 2.6, 0.25),
    (46.0, -52.0, 9.0, 5.0, 2.4, 0.25),
    (26.0, 72.0, 9.0, 7.0, 3.2, 0.25),
]
# level ground for what stands on it: rect, height, how far it eases out
LEVEL = [
    ((-18.0, 18.0, -106.0, -70.0), 4.8, 9.0),
    ((86.0, 110.0, -106.0, -82.0), MILL_Y, 12.0),
    ((74.0, 82.0, -108.0, -80.0), 8.8, 3.0),     # the puffballs' terraces
    ((64.0, 73.0, -106.0, -84.0), 6.4, 3.0),
    ((-10.0, 10.0, -70.0, -50.0), 3.2, 6.0),     # the fairy ring's green
    ((-14.0, 14.0, 52.0, 95.0), 2.4, 6.0),
    ((22.0, 50.0, 90.0, 110.0), 2.4, 5.0),       # the quays' shells
    ((58.0, 98.0, -21.0, 21.0), 3.2, 4.0),       # round the Breathing Hole
    ((86.0, 106.0, 86.0, 106.0), 5.6, 6.0),
]
TRAILS = [
    [(112.0, -15.0), (98.0, -17.6), (61.0, -17.6), (58.0, 0.0)],
    [(112.0, 15.0), (98.0, 17.6), (61.0, 17.6), (58.0, 0.0)],
    [(103.0, -16.0), (105.0, -24.0)],
    [(70.0, -18.0), (72.0, -48.0), (58.0, -58.0), (22.0, -60.0), (0.0, -60.0)],
    [(0.0, -50.0), (0.0, -72.0)],
    [(61.0, 18.0), (56.0, 32.0)],
    [(56.0, 64.0), (40.0, 58.0), (12.0, 58.0), (0.0, 51.0)],
    [(-9.0, 52.0), (-9.0, 92.0), (30.0, 92.0)],
    [(66.0, -54.0), (72.0, -76.0), (86.0, -88.0)],
    [(56.0, 64.0), (72.0, 84.0), (92.0, 88.0)],
    [(16.0, -92.0), (40.0, -98.0), (62.0, -96.0)],
]


def land(x: float, z: float) -> Tuple[float, str]:
    """How high the ground is at (x, z), and what it is made of."""
    ax = abs(x)
    n = _noise(ax, z)
    # how far in from the shore (straight where the walkways land)
    quay = _smooth(34.0, 24.0, abs(z))
    d = ((ax / 118.0) ** 5 + (abs(z) / 115.0) ** 5) ** 0.2
    inland = (1.0 - d) * 115.0 + 3.0 * _noise(ax * 1.7 + 9.0, z * 1.7)
    if ax > 80.0:
        # (dry right up to the walkways' ends, then down)
        inland = inland * (1.0 - quay) + (8.0 if ax < SHORE_X else (115.6 - ax) * 1.7) * quay
    h = 2.8 + 1.3 * n
    for cx, cz, rx, rz, top, core in HILLS:
        far = math.hypot((ax - cx) / rx, (z - cz) / rz)
        if far < 1.0:
            h += top * (1.0 if far <= core else _smooth(1.0, core, far))
    level = None
    for (x0, x1, z0, z1), y, ease in LEVEL:
        out = math.hypot(max(x0 - ax, 0.0, ax - x1), max(z0 - z, 0.0, z - z1))
        if out <= 0.0:
            level = y
        elif out < ease:
            k = _smooth(ease, 0.0, out)
            h = h * (1.0 - k) + y * k
    if level is not None:
        h = level
    kind = "moss"
    if min(_to_line(line, ax, z) for line in TRAILS) < 3.4:
        kind = "path"
        if level is None:
            h -= 0.9 * n
    # down to the sea
    shore = SEABED + inland * 0.62
    if shore < h:
        h, kind = shore, "sand"
    # the harbour's basin
    if ax < HARBOUR[0] + 3.0 and z > HARBOUR[1] - 3.0:
        cut = SEABED + max(0.0, ax - HARBOUR[0], HARBOUR[1] - z) * 40.0
        if cut < h:
            return SEABED, "bed"
    # the lagoon, and the Queen's isle in it
    out = (math.hypot(ax / LAGOON[0], z / LAGOON[1]) - 1.0) * 50.0
    r = math.hypot(ax, z)
    if r < 42.0 and out < 0.0:
        isle = LAGOON_BED + (37.5 - r) * 1.15
        if isle > COURT:
            return COURT, "court"
        return max(LAGOON_BED, isle), ("sand" if isle > -2.4 else "deep")
    bank = LAGOON_BED + (out + 5.0) * 0.8
    if bank < h:
        h = max(LAGOON_BED, bank)
        kind = "sand" if h > -2.4 else "deep"
    if ax > 34.0 and z > 20.0:
        cut = SEABED + max(0.0, _to_line(CREEK, ax, z) - 4.4) * 0.9
        if cut < h:
            h = max(cut, LAGOON_BED)
            kind = "sand" if h > -2.4 else "bed"
    return h, kind


def stepped(x: float, z: float) -> float:
    return round(land(x, z)[0] / 0.8) * 0.8


def shade_at(x: float, z: float, y: float) -> float:
    """How much of a great cap stands between here and the sky."""
    best = 0.0
    for cx, cz, R, top in SHADES:
        lift = max(0.0, top - y) * 0.42
        d = math.hypot(x - cx + SKY["sun"][0] * lift, z - cz + SKY["sun"][2] * lift) / R
        best = max(best, 1.0 - _smooth(0.62, 1.08, d))
    return best


def ground_colour(rng: random.Random, x: float, z: float, h: float, kind: str) -> str:
    if kind == "path":
        col = rng.choice(PATH)
    elif kind == "court":
        col = (PATH[0], "#d2bce8")[int(math.hypot(x, z) / 4.2) % 2]
    elif h <= -2.4:
        col = rng.choice(DEEP if kind == "deep" else BED)
    elif h <= -0.4:
        col = rng.choice(WET)
    elif kind == "sand" and h < 2.2:
        col = rng.choice(SANDS)
    elif h > 6.0:
        col = rng.choice(MOSS_HI)
    else:
        col = rng.choice(MOSS)
    s = shade_at(x, z, h)
    return mix(col, "#2c2480", 0.42 * s) if s > 0.05 else col


def rot(r: Rect) -> Rect:
    """A rectangle's twin half a turn round the middle."""
    return (-r[1], -r[0], -r[3], -r[2])


# the ways down: where the bed, the sea and the ground are left open
STAIRWELL = (6.8, 31.2, -21.2, -6.8)            # up from the Root Hall to the Queen's court (north-east; its twin south-west)
NORTH_WAY = (-7.2, 7.2, -75.0, -56.0)           # from the Mycelium up to the tavern's cellar
SOUTH_WELL = (-7.2, 7.2, 52.4, 81.0)            # the stairs down at the harbour
STUMP = (-17.0, 17.0, -105.0, -71.0)            # the tavern's stalk
PIPE = (FUNNEL[0] - SHAFT, FUNNEL[0] + SHAFT, FUNNEL[1] - SHAFT, FUNNEL[1] + SHAFT)
MOUTHS = [PIT, mirror(PIT), STAIRWELL, rot(STAIRWELL), NORTH_WAY, SOUTH_WELL, STUMP, PIPE, mirror(PIPE)]


def _sea(isle: Isle) -> None:
    """The bed under everything (open over the Mycelium's mouths), the sea
    over it, the open sea out past the edge of the world, and a wall
    nobody sees round it all, so that a leap in the bloom ends in the sea."""
    b = isle.b
    hx, hz = HALF
    m = b.margin
    whole = (-hx - m, hx + m, -hz - m, hz + m)
    lagoon = (-60.0, 60.0, -56.0, 52.0)
    for k, piece in enumerate(carve(whole, [lagoon] + MOUTHS)):
        slab(b, piece, SEABED, 3.0, BED[k % 3], studs=True)
    for k, piece in enumerate(carve(lagoon, MOUTHS)):
        slab(b, piece, LAGOON_BED, 1.8, DEEP[k % 3], studs=True)
    for piece in carve(whole, [(r[0] - 0.1, r[1] + 0.1, r[2] - 0.1, r[3] + 0.1) for r in MOUTHS]):
        box(b, piece[0], piece[1], SEA_TOP - 0.12, SEA_TOP, piece[2], piece[3], WATER, material="neon", alpha=0.46, collide=False)
    far = 1500.0
    for r in ((-hx - m - far, -hx - m, -hz - m - far, hz + m + far), (hx + m, hx + m + far, -hz - m - far, hz + m + far),
              (-hx - m, hx + m, -hz - m - far, -hz - m), (-hx - m, hx + m, hz + m, hz + m + far)):
        box(b, r[0], r[1], SEA_TOP - 0.12, SEA_TOP, r[2], r[3], SEA, material="neon", alpha=0.62, collide=False)
    skirt(b, hx, hz, "#1c5aa0", reach=1500.0, top=UNDER - 2.05)
    ex, ez = hx + m - 1.0, hz + m - 1.0
    for r in ((-ex, 2.0 - ex, -ez, ez), (ex - 2.0, ex, -ez, ez), (2.0 - ex, ex - 2.0, -ez, 2.0 - ez), (2.0 - ex, ex - 2.0, ez - 2.0, ez)):
        box(b, r[0], r[1], SEABED, 110.0, r[2], r[3], SEA, alpha=0.0)


def _ground(isle: Isle) -> None:
    """The land in columns, a step at a time, cut round what has a floor of
    its own."""
    b = isle.b
    rng = isle.rng

    def cuts(*at: float) -> List[float]:
        out = [at[0]]
        for a1 in at[1:]:
            while a1 - out[-1] > 6.4:
                out.append(out[-1] + rng.uniform(3.7, 5.1))
            out.append(a1)
        return out

    xs, zs = cuts(0.0, HARBOUR[0], SHORE_X + 0.06, 121.0), cuts(-121.0, HARBOUR[1], 121.0)
    for i in range(len(xs) - 1):
        run: Optional[list] = None               # [z0, z1, h, kind] growing down the file
        columns = []
        for j in range(len(zs) - 1):
            cx, cz = (xs[i] + xs[i + 1]) / 2.0, (zs[j] + zs[j + 1]) / 2.0
            h, kind = land(cx, cz)
            h = round(h / 0.8) * 0.8
            low = LAGOON_BED if cx < 60.0 and -56.0 < cz < 52.0 else SEABED
            if h < low + 0.5:
                run = None
                continue
            if abs(h - SEA_TOP) < 0.05:
                h -= 0.3
            if run is not None and run[2] == h and run[3] == kind and zs[j + 1] - run[0] < 11.0:
                run[1] = zs[j + 1]
                continue
            run = [zs[j], zs[j + 1], h, kind]
            columns.append(run)
        for z0, z1, h, kind in columns:
            for sx in (1.0, -1.0):
                r = (xs[i], xs[i + 1], z0, z1) if sx > 0 else mirror((xs[i], xs[i + 1], z0, z1))
                holes = [k for k in MOUTHS if k[0] < r[1] and k[1] > r[0] and k[2] < r[3] and k[3] > r[2]]
                for piece in (carve(r, holes) if holes else [r]):
                    if piece[1] - piece[0] < 0.1 or piece[3] - piece[2] < 0.1:
                        continue
                    cx, cz = (piece[0] + piece[1]) / 2.0, (piece[2] + piece[3]) / 2.0
                    low = LAGOON_BED if abs(cx) < 60.0 and -56.0 < cz < 52.0 else SEABED
                    box(b, piece[0], piece[1], low, h, piece[2], piece[3], ground_colour(rng, cx, cz, h, kind),
                        studs=True)


# =========================================================== the toadstools
INSETS = (0.0, 2.0, 4.0, 6.2, 9.0, 12.2, 16.0, 20.5)
RISERS = (1.9, 1.8, 1.6, 1.3, 0.9, 0.6, 0.5)
RIM = 1.8                                       # how thick a cap's rim is, and how far it droops
DROOP = 2.0


def profile(R: float, risers: Sequence[float] = RISERS) -> List[Tuple[float, float]]:
    """A dome in steps you can walk up: (radius, how far under the top) of
    each, the innermost first."""
    rings = [R - i for i in INSETS if R - i > 2.9]
    out, drop = [], 0.0
    for k in range(len(rings) - 1, -1, -1):
        out.append((rings[k], drop))
        if k:
            drop += risers[k - 1]
    return out


def dome_at(e: Dict[str, float], px: float, pz: float) -> float:
    d = math.hypot(px - e["x"], pz - e["z"])
    for r, drop in e["steps"]:
        if d < r:
            return e["top"] - drop
    return e["rim"]


def gills(isle: Isle, x: float, z: float, r0: float, r1: float, y: float, h: float, n: int, L,
          hole: Optional[Callable[[float, float], bool]] = None, w: float = 0.5) -> None:
    """The gills, fanned out from the stalk under a cap, every other one lit."""
    b = isle.b
    for g in range(n):
        a = (g + 0.5) * math.tau / n
        c, s = math.cos(a), math.sin(a)
        if hole is not None and any(hole(x + c * (r0 + (r1 - r0) * f), z + s * (r0 + (r1 - r0) * f))
                                    for f in (0.1, 0.5, 0.95)):
            continue
        b.box([x + c * (r0 + r1) / 2.0, y - h / 2.0, z + s * (r0 + r1) / 2.0], [r1 - r0, h, w],
              L["lit"] if g % 2 else L["gill"], r=[0.0, -a, 0.0], collide=False, material="neon" if g % 2 else "")


def cap(isle: Isle, x: float, z: float, R: float, top: float, st: float, look: str, c: float = 2.0,
        hole: Optional[Callable[[float, float], bool]] = None, n: int = 0, warts: int = 9,
        risers: Sequence[float] = RISERS, name: str = "") -> Dict[str, float]:
    """A great cap: a dome in steps, its rim drooping over the gills, cream
    warts on it.  Returns where its parts are."""
    b = isle.b
    L = LOOKS[look]
    steps = profile(R, risers)
    rim = top - steps[-1][1]
    plate = rim - RIM
    e = {"x": x, "z": z, "R": R, "top": top, "rim": rim, "plate": plate, "stalk": st, "look": look, "steps": steps,
         "flat": steps[0][0], "name": name}
    keep = None if hole is None else (lambda px, pz: not hole(px, pz))
    prev = plate
    for k in range(len(steps) - 1, -1, -1):
        r, drop = steps[k]
        disc(b, x, z, r, prev, top - drop, L["cap"][k % 3], c=c, keep=keep)
        prev = top - drop
    disc(b, x, z, R, plate - DROOP, plate, L["cap"][1], c=c, inner=R - c * 1.15, keep=keep)
    disc(b, x, z, R - c * 1.15, plate - 0.4, plate, L["plate"], c=c, keep=keep, studs=False)
    gills(isle, x, z, st + 0.4, R - c * 1.5, plate - 0.4, 1.5, n or int(R * 1.9), L, hole)
    # the warts: chunky cream lumps bedded in the steps
    rng = isle.rng
    spots: List[Tuple[float, float, float]] = []
    for w in range(warts):
        for _ in range(12):
            rr = R * rng.uniform(0.32, 0.88)
            a = w * 2.399 + rng.uniform(-0.3, 0.3)
            px, pz = x + math.cos(a) * rr, z + math.sin(a) * rr
            size = rng.uniform(2.0, 3.6)
            if any(math.hypot(px - q[0], pz - q[1]) < (size + q[2]) * 0.62 + 0.8 for q in spots):
                continue
            if hole is not None and any(hole(px + dx * size, pz + dz * size) for dx in (-0.8, 0.0, 0.8)
                                        for dz in (-0.8, 0.0, 0.8)):
                continue
            spots.append((px, pz, size))
            break
    for px, pz, size in spots:
        lo = min(dome_at(e, px + dx * size * 0.5, pz + dz * size * 0.5) for dx in (-1, 0, 1) for dz in (-1, 0, 1))
        hi = dome_at(e, px, pz)
        box(b, px - size / 2, px + size / 2, lo - 0.3, hi + 0.7, pz - size / 2, pz + size / 2, L["spot"], studs=True)
        box(b, px - size * 0.32, px + size * 0.32, hi + 0.7, hi + 1.05, pz - size * 0.32, pz + size * 0.32, L["spot"])
    CAPS.append(e)
    return e


def stem(isle: Isle, x: float, z: float, r: float, y0: float, y1: float, c: float = 2.0, n: float = 2.2,
         ring: float = 0.0) -> None:
    """A stalk: a swollen foot, the stem, a flare under the cap, and a ragged
    ring of veil round it at ``ring``."""
    b = isle.b
    foot = min(3.0, (y1 - y0) * 0.2)
    disc(b, x, z, r * 1.45, y0, y0 + foot * 0.5, STALK[2], c=c, n=n)
    disc(b, x, z, r * 1.2, y0 + foot * 0.5, y0 + foot, STALK[1], c=c, n=n)
    disc(b, x, z, r, y0 + foot, y1 - 2.4, STALK[0], c=c, n=n)
    disc(b, x, z, r * 1.2, y1 - 2.4, y1 - 1.0, STALK[1], c=c, n=n)
    disc(b, x, z, r * 1.45, y1 - 1.0, y1, STALK[2], c=c, n=n)
    if ring:
        disc(b, x, z, r * 1.7, ring, ring + 0.6, CREAM, c=c, n=n, inner=r)
        disc(b, x, z, r * 1.95, ring - 0.6, ring, STALK[1], c=c, n=n, inner=r * 1.35)


def button(isle: Isle, x: float, z: float, top: float, r: float, look: str, base: Optional[float] = None,
           spots: int = 3, c: float = 1.0) -> None:
    """A little toadstool with a top to stand on."""
    b = isle.b
    L = LOOKS[look]
    y = lowest(b, x, z, r * 0.4, top) if base is None else base
    b.cyl([x, (y + top - 1.4) / 2.0, z], [r * 0.95, top - 1.4 - y, r * 0.95], STALK[0])
    b.cyl([x, y + 0.35, z], [r * 1.35, 0.7, r * 1.35], STALK[2])
    disc(b, x, z, r - 0.4, top - 1.7, top - 1.4, L["plate"], c=c, studs=False)
    disc(b, x, z, r, top - 1.4, top - 0.6, L["cap"][1], c=c)
    disc(b, x, z, r - 1.0, top - 0.6, top, L["cap"][0], c=c)
    for k in range(spots):
        a = k * 2.399 + x * 0.7 + z
        s = 0.75 + 0.25 * (k % 2)
        rr = (r - 1.0) * 0.52
        b.box([x + math.cos(a) * rr, top + 0.05, z + math.sin(a) * rr], [s, 0.12, s], L["spot"], collide=False)


def _greats(isle: Isle) -> None:
    """The gates, the Bell and the Leaner, on both sides."""
    for name, x, z, R, top, st, east, west in GREAT:
        for sx in (1.0, -1.0):
            look = east if sx > 0 else west
            hole = (lambda px, pz, s=sx: _lobe(px * s, pz)[0]) if name == "south gate" else None
            y = stepped(x, z)
            e = cap(isle, sx * x, z, R, top, st, look, hole=hole, name=name)
            stem(isle, sx * x, z, st, y - 1.0, e["plate"] - 0.4, ring=y + (e["plate"] - y) * 0.64)


LOBE = (86.0, 46.0, 0.657, -0.754)              # the south gate's middle, and which way its lobe sags
LOBE_FROM = 4.6
LOBE_FALL = 0.70


def _lobe(px: float, pz: float) -> Tuple[bool, float]:
    """Is (px, pz) (east) on the lobe that sags to the ground, and how far
    down it."""
    dx, dz = px - LOBE[0], pz - LOBE[1]
    along = dx * LOBE[2] + dz * LOBE[3]
    across = abs(-dx * LOBE[3] + dz * LOBE[2])
    return (along > LOBE_FROM and across < 5.7), along


def _sag(isle: Isle) -> None:
    """The south gates' ramp: one lobe of the cap, sagged to the ground, all
    in steps."""
    b = isle.b
    _, x, z, R, top, _, east, west = GREAT[1]
    plate = top - profile(R)[-1][1] - RIM
    area = (x - 4.0, x + 34.0, z - 36.0, z + 8.0)
    c = 2.0
    levels: Dict[float, Cells] = {}
    for i in range(int((area[1] - area[0]) / c)):
        for j in range(int((area[3] - area[2]) / c)):
            px, pz = area[0] + (i + 0.5) * c, area[2] + (j + 0.5) * c
            on, along = _lobe(px, pz)
            if not on:
                continue
            h = round((top - LOBE_FALL * (along - LOBE_FROM)) / 0.7) * 0.7
            if h < stepped(px, pz) + 0.3:
                continue
            levels.setdefault(round(h, 2), set()).add((i, j))
    for sx in (1.0, -1.0):
        L = LOOKS[east if sx > 0 else west]
        for k, h in enumerate(sorted(levels)):
            for i0, i1, j0, j1 in tiles(levels[h]):
                xa, xb = area[0] + i0 * c, area[0] + i1 * c
                za, zb = area[2] + j0 * c, area[2] + j1 * c
                far = math.hypot((xa + xb) / 2.0 - x, (za + zb) / 2.0 - z)
                y0 = plate - 0.4 if far < R - 2.0 else SEABED + 0.4
                box(b, sx * xa, sx * xb, y0, h, za, zb, L["cap"][k % 3], studs=True)
        for along, across, s in ((13.0, 2.6, 2.4), (18.0, -2.8, 2.0), (23.0, 2.2, 2.6), (28.0, -2.4, 1.8)):
            px = x + LOBE[2] * along - LOBE[3] * across
            pz = z + LOBE[3] * along + LOBE[2] * across
            y = max(floor(b, sx * px + dx * s * 0.45, pz + dz * s * 0.45, top) for dx in (-1, 0, 1) for dz in (-1, 0, 1))
            low = min(floor(b, sx * px + dx * s * 0.45, pz + dz * s * 0.45, top) for dx in (-1, 0, 1) for dz in (-1, 0, 1))
            box(b, sx * px - s / 2, sx * px + s / 2, low - 0.4, y + 0.4, pz - s / 2, pz + s / 2, L["spot"], studs=True)


def _stair(isle: Isle) -> None:
    """Up to the north gate's rim: a stair of little toadstools, each a step
    higher than the last, winding round it from the landing."""
    _, x, z, R, top, _, _, _ = GREAT[0]
    rim = top - profile(R)[-1][1]
    n = 8
    for k in range(n):
        f = k / (n - 1.0)
        a = math.radians(46.0 - 120.0 * f)
        r = 25.0 + (R + 3.0 - 25.0) * f
        px, pz = x + math.cos(a) * r, z + math.sin(a) * r
        t = 4.4 + (rim - 1.2 - 4.4) * f
        for sx in (1.0, -1.0):
            looks = COOL if sx > 0 else WARM
            button(isle, sx * px, pz, t, 3.5, looks[k % 3], spots=2)


def _funnels(isle: Isle) -> None:
    """The Funnels at the lagoon's edge: a cap turned up like a cup round a
    hollow that goes all the way down to the Mycelium.  Their breath carries
    whoever steps in up to the top (the rules' and the client's)."""
    b = isle.b
    x, z = FUNNEL
    L = LOOKS["lime"]
    c = 1.5
    for sx in (1.0, -1.0):
        X = sx * x

        def solid(px: float, pz: float) -> bool:
            return not (abs(px - X) < SHAFT and abs(pz - z) < SHAFT)

        area = around(X, z, 9.0, c)
        wall = raster(lambda px, pz: reach(px, pz, X, z, 3.0) < 7.5 and solid(px, pz), area, c)
        tube(b, area, c, wall, [(LAGOON_BED, 14.6, STALK[0])], holes=[(X - 3.0, X + 3.0, z, z + 9.0, -0.4, 8.6)])
        disc(b, X, z, 9.6, LAGOON_BED, -1.8, STALK[2], c=c, n=3.0, inner=0.0,
             keep=lambda px, pz: reach(px, pz, X, z, 3.0) >= 7.5 and not (abs(px - X) < 3.0 and pz > z))
        for y, r in ((2.0, 7.9), (12.0, 7.9)):
            disc(b, X, z, r + 0.7, y, y + 0.5, L["lit"], c=c, n=3.0, inner=7.4, material="neon", studs=False,
                 keep=lambda px, pz: not (y < 8.6 and abs(px - X) < 3.0 and pz > z))
        for r, y0, y1, k, inner in ((9.0, 14.6, 17.0, 1, 0.0), (11.0, 17.0, 19.4, 0, 0.0), (FUNNEL_R, 19.4, 20.6, 2, 7.4),
                                    (FUNNEL_R, 20.6, FUNNEL_TOP, 0, 10.4)):
            disc(b, X, z, r, y0, y1, L["cap"][k], c=c, inner=inner, keep=solid)
        gills(isle, X, z, 9.2, 12.6, 19.4, 1.0, 26, L)
        gills(isle, X, z, 7.6, 10.4, 17.0, 1.0, 22, L)
        CAPS.append({"x": X, "z": z, "R": FUNNEL_R, "top": FUNNEL_TOP, "rim": FUNNEL_TOP, "plate": 17.0, "stalk": 7.5,
                     "look": "lime", "steps": [(7.5, 2.4), (10.4, 1.2), (FUNNEL_R, 0.0)], "flat": FUNNEL_R, "name": "the Funnel"})


# ================================================================ the Queen
QUEEN_RISERS = (2.0, 1.9, 1.9, 1.8, 1.6, 1.3, 1.0)


def climb(b: ArenaArea, axis: str, near: float, far: float, lo: float, hi: float, y0: float, y1: float, colours: Sequence[str],
          thick: float = 2.2, rise: float = 0.8, floor_y: Optional[float] = None) -> None:
    """A flight with nothing under it: every tread a block ``thick`` deep
    (but down to ``floor_y`` where it is near enough), so it hangs from
    storey to storey like a shelf of fungus."""
    steps = max(1, int(math.ceil(abs(y1 - y0) / rise - 1e-6)))
    dy, run = (y1 - y0) / steps, (far - near) / steps
    for k in range(steps):
        y = y0 + dy * (k + 1)
        a, c = near + run * k, near + run * (k + 1)
        low = y - thick
        if floor_y is not None and low < floor_y + 1.2:
            low = floor_y
        col = colours[k % len(colours)]
        if axis == "x":
            box(b, a, c, low, y, lo, hi, col, studs=True)
        else:
            box(b, lo, hi, low, y, a, c, col, studs=True)


def _queen(isle: Isle) -> None:
    """The Queen: the court round her foot, three frills up her stalk with
    stairs from each to the next, the idol's room under her cap, and on top
    of it a crown of gold buttons."""
    b = isle.b
    (r2, y2), (r3, y3), (r4, y4) = STOREYS
    L = LOOKS["queen"]
    disc(b, 0.0, 0.0, 12.0, COURT, COURT + 1.0, STALK[2], c=1.5)
    disc(b, 0.0, 0.0, 10.5, COURT + 1.0, COURT + 2.2, STALK[1], c=1.5)
    disc(b, 0.0, 0.0, 9.0, COURT + 2.2, y2 - 1.6, STALK[0], c=1.5)
    # her pantry, inside the stalk on the second storey: a door each side
    area = around(0.0, 0.0, 7.5, 1.5)
    wall = raster(lambda px, pz: 6.0 <= reach(px, pz, 0.0, 0.0, 2.6) < 7.5, area, 1.5)
    tube(b, area, 1.5, wall, [(y2, y3 - 1.6, STALK[0])], holes=[(-4.4, 4.4, -9.0, 9.0, y2, y2 + 7.2)])
    disc(b, 0.0, 0.0, 6.0, y3, y4 - 1.6, STALK[0], c=1.5)
    # the frills, and the landings the stairs come up to
    for r, y, up in ((r2, y2, 9.0), (r3, y3, 7.5), (r4, y4, 6.0)):
        area = around(0.0, 0.0, r + 6.0, 1.5)

        def shelf(px: float, pz: float) -> bool:
            if reach(px, pz, 0.0, 0.0, 2.6) < r:
                return True
            ax = abs(px)
            if y == y2:
                return 13.5 < ax < 28.5 and -15.0 < pz < -10.5
            if y == y3:
                return 10.5 < ax < 22.5 and 7.5 < pz < 13.5
            return 6.0 < ax < 16.5 and -12.0 < pz < -7.5

        cells = raster(shelf, area, 1.5)
        fill(b, cells, area, 1.5, y - 1.2, y, L["cap"][0 if y == y3 else 2])
        inner = {(i, j) for i, j in cells if all((i + di, j + dj) in cells for di in (-1, 0, 1) for dj in (-1, 0, 1))}
        fill(b, inner, area, 1.5, y - 1.6, y - 1.2, L["plate"], studs=False)
        gills(isle, 0.0, 0.0, up + 0.4, r - 1.8, y - 1.6, 0.9, 28, L, w=0.45)
        # a border of cream along each frill's edge, a hand high
        edge = {(i, j) for i, j in cells if not all((i + di, j + dj) in cells for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
        edge = {(i, j) for i, j in edge if (i + j) % 2 == 0 and reach(area[0] + (i + 0.5) * 1.5, area[2] + (j + 0.5) * 1.5,
                                                                      0.0, 0.0, 2.6) < r}
        fill(b, edge, area, 1.5, y, y + 0.25, L["spot"], studs=False)
    for sx in (1.0, -1.0):
        for x0, x1, za, zb, ya, yb in ((22.5, 28.5, 9.0, -10.5, COURT, y2), (17.0, 22.5, -9.0, 7.5, y2, y3),
                                       (11.5, 16.5, 7.0, -7.5, y3, y4)):
            xa, xb = sorted((sx * x0, sx * x1))
            climb(b, "z", za, zb, xa, xb, ya, yb, (STALK[0], STALK[1]), floor_y=ya)
            # the lights under it, a red runner down the middle
            steps = int(math.ceil((yb - ya) / 0.8 - 1e-6))
            for k in range(0, steps, 1):
                z0, z1 = za + (zb - za) * k / steps, za + (zb - za) * (k + 1) / steps
                y = ya + (yb - ya) * (k + 1) / steps
                mid = (xa + xb) / 2.0
                box(b, mid - 1.3, mid + 1.3, y, y + 0.08, z0 + 0.05, z1 - 0.05, L["cap"][1], collide=False)
                if k % 3 == 1 and y - 2.2 > ya + 1.2:
                    box(b, xa + 0.7, xb - 0.7, y - 2.5, y - 2.2, z0 + 0.3, z1 - 0.3, L["lit"], material="neon", collide=False)
    # the pillars of the idol's room, and the cap over it
    for p in range(8):
        a = (p + 0.5) * math.tau / 8.0
        px, pz = math.cos(a) * 9.8, math.sin(a) * 9.8
        b.cyl([px, (y4 + QUEEN_PLATE - 0.4) / 2.0, pz], [1.5, QUEEN_PLATE - 0.4 - y4, 1.5], STALK[0])
        b.cyl([px, y4 + 0.5, pz], [2.3, 1.0, 2.3], CREAM)
        b.cyl([px, QUEEN_PLATE - 1.4, pz], [2.6, 0.8, 2.6], GOLD, material="metal")
    top = QUEEN_PLATE + RIM + sum(QUEEN_RISERS)
    e = cap(isle, 0.0, 0.0, QUEEN_R, top, 2.0, "queen", n=50, warts=17, risers=QUEEN_RISERS, name="the Queen")
    for p in range(7):
        a = p * math.tau / 7.0 + math.pi / 2.0
        px, pz = math.cos(a) * 5.8, math.sin(a) * 5.8
        b.cyl([px, top + 1.3, pz], [1.2, 2.6, 1.2], CREAM)
        b.cyl([px, top + 3.0, pz], [3.4, 0.9, 3.4], GOLD, material="metal")
        b.cyl([px, top + 3.7, pz], [2.2, 0.6, 2.2], GOLD, material="metal")
    isle.idol(0.0, y4, 0.0, colour=CREAM)
    return e


# ================================================================ bridges
def silk(isle: Isle, a, c, sag: float = 1.0, w: float = 5.8) -> None:
    """A silk bridge from ``a`` to ``c`` (the tops of its ends): pads of web,
    two threads to hold on to, and what hangs the one from the other."""
    b = isle.b
    dx, dz = c[0] - a[0], c[2] - a[2]
    length = math.hypot(dx, dz)
    ux, uz = dx / length, dz / length
    n = max(2, int(round(length / 3.0)))
    line = []
    for k in range(n + 1):
        u = k / float(n)
        y = a[1] + (c[1] - a[1]) * u - sag * 4.0 * u * (1.0 - u) + (0.07 if k % 2 else 0.0)
        line.append((a[0] + dx * u, y, a[2] + dz * u))
    for k, (x, y, z) in enumerate(line):
        b.box([x, y - 0.25, z], [w, 0.5, w], PALE[k % 3], studs=True)
    for side in (-1.0, 1.0):
        ox, oz = -uz * side * (w * 0.62), ux * side * (w * 0.62)
        tops = []
        for k, (x, y, z) in enumerate(line):
            u = k / float(n)
            tops.append((x + ox, y + 3.5 - sag * 1.4 * 4.0 * u * (1.0 - u), z + oz))
        for x, y, z in (line[0], line[-1]):
            b.cyl([x + ox, y + 1.2, z + oz], [0.7, 5.2, 0.7], ROOT[1])
            b.sphere([x + ox, y + 4.0, z + oz], [1.1, 1.1, 1.1], GLOW, material="neon", collide=False)
        marks = list(range(0, n, 2)) + [n]
        for p, q in zip(marks, marks[1:]):
            rod(b, tops[p], tops[q], 0.2, THREAD)
        for k in range(1, n, 2):
            rod(b, (tops[k][0], tops[k][1] - 0.05, tops[k][2]), (line[k][0] + ox * 0.75, line[k][1], line[k][2] + oz * 0.75), 0.1, THREAD)


def _point(e: Dict[str, float], tx: float, tz: float, r: float) -> Tuple[float, float]:
    d = math.hypot(tx - e["x"], tz - e["z"])
    return e["x"] + (tx - e["x"]) / d * r, e["z"] + (tz - e["z"]) / d * r


def _bridges(isle: Isle) -> None:
    """The silk bridges from cap to cap, and the roots over the lagoon."""
    caps = {(e["name"], e["x"] > 0): e for e in CAPS}
    for east in (True, False):
        sx = 1.0 if east else -1.0
        gate, south, bell, leaner, fun = (caps[(n, east)] for n in ("north gate", "south gate", "the Bell", "the Leaner",
                                                                  "the Funnel"))
        for p, q in ((gate, bell), (south, leaner), (gate, fun)):
            ax, az = _point(p, q["x"], q["z"], p["R"] - 1.6)
            cx, cz = _point(q, p["x"], p["z"], q["R"] - 1.6)
            silk(isle, (ax, p["rim"] + 0.1, az), (cx, q["rim"] + 0.1, cz))
        ax, az = _point(fun, 0.0, 0.0, FUNNEL_R - 1.6)
        silk(isle, (ax, FUNNEL_TOP + 0.1, az), (sx * 15.0, STOREYS[1][1] + 0.1, -10.0), sag=0.5)
        ax, az = _point(bell, TAVERN[0], TAVERN[1], bell["R"] - 1.6)
        cx, cz = TAVERN[0] + sx * 18.4, TAVERN[1] + 4.6
        silk(isle, (ax, bell["rim"] + 0.1, az), (cx, FLOORS[2] + 0.1, cz), sag=0.8)
        ax, az = _point(leaner, LOOKOUT[0], LOOKOUT[1], leaner["R"] - 1.6)
        silk(isle, (ax, leaner["rim"] + 0.1, az), (sx * 6.2, LOOKOUT[2] + 0.1, LOOKOUT[1] - 1.4), sag=1.8)
        root(isle, "x", sx * 58.6, sx * 29.0, 0.0, 3.2, COURT, 3.4, 7.0)
    root(isle, "z", -52.6, -29.0, 0.0, 3.2, COURT, 2.6, 7.0)
    root(isle, "z", 52.0, 29.0, -9.0, 2.4, COURT, 2.6, 6.4)


def root(isle: Isle, axis: str, u0: float, u1: float, v: float, y0: float, y1: float, lift: float, w: float) -> None:
    """A root of the Queen's arching over the lagoon: in steps, on legs down
    to the bed, a twist of thread along each edge."""
    b = isle.b
    n = max(4, int(round(abs(u1 - u0) / 2.0)))
    run = (u1 - u0) / n

    def put(ua, ub, ya, yb, va, vb, colour, **kw):
        if axis == "x":
            box(b, ua, ub, ya, yb, va, vb, colour, **kw)
        else:
            box(b, va, vb, ya, yb, ua, ub, colour, **kw)

    for k in range(n):
        u = (k + 0.5) / n
        y = round((y0 + (y1 - y0) * u + lift * 4.0 * u * (1.0 - u)) / 0.2) * 0.2
        ua, ub = u0 + run * k, u0 + run * (k + 1)
        put(ua, ub, y - 1.5, y, v - w / 2.0, v + w / 2.0, ROOT[k % 3], studs=True)
        for side in (-1.0, 1.0):
            e = v + side * (w / 2.0 - 0.4)
            top = y + 0.45 + 0.2 * (k % 2)
            put(ua, ub, y, top, e - 0.4, e + 0.4, PALE[(k + (side > 0)) % 3])
            if k % 3 == 1:
                put(ua + run * 0.3, ub - run * 0.3, top, top + 0.3, e - 0.22, e + 0.22, GLOW, material="neon", collide=False)
        if k in (n // 4, n // 2, n - 1 - n // 4):
            for side in (-1.0, 1.0):
                e = v + side * (w / 2.0 - 1.2)
                px, pz = (((ua + ub) / 2.0), e) if axis == "x" else (e, (ua + ub) / 2.0)
                b.cyl([px, (LAGOON_BED - 0.2 + y - 1.5) / 2.0, pz], [1.7, y - 1.5 - LAGOON_BED + 0.2, 1.7], ROOT[2])


LILIES = [                                      # the pads (east): x, z, r, a flower on it
    (41.0, -11.0, 3.4, 0), (36.0, -6.4, 2.8, 0), (47.6, -9.4, 2.8, 0), (43.0, 13.0, 3.2, 1), (37.4, 17.6, 3.4, 0),
    (31.4, 21.6, 2.8, 0), (27.0, 28.0, 3.2, 1), (19.6, 32.4, 3.0, 0), (17.0, 39.4, 3.4, 0), (29.0, -33.4, 3.2, 1),
    (22.0, -37.0, 3.0, 0), (14.4, -36.0, 2.8, 0), (12.6, -43.0, 3.2, 1), (33.0, 34.0, 2.8, 1),
]


def _lilies(isle: Isle) -> None:
    """Lily pads you can cross the lagoon on, flowers on some."""
    b = isle.b
    for k, (x, z, r, flower) in enumerate(LILIES):
        for sx in (1.0, -1.0):
            X = sx * x
            a = k * 1.7

            def leaf(px: float, pz: float) -> bool:         # a slice out of every leaf
                q = math.atan2(pz - z, (px - X) * sx) - a
                q = (q + math.pi) % math.tau - math.pi
                return abs(q) > 0.42 or math.hypot(px - X, pz - z) < 0.8

            disc(b, X, z, r, -1.0, -0.5, ("#3ad07a", "#54e08a", "#2ec070")[k % 3], c=1.0, keep=leaf)
            b.cyl([X, (LAGOON_BED - 1.0) / 2.0, z], [0.7, -1.0 - LAGOON_BED, 0.7], "#2a9a66")
            if flower:
                fx, fz = X + math.cos(a + 2.6) * r * 0.42, z + math.sin(a + 2.6) * r * 0.42
                col = ("#ffb4dc", "#fff0b0", "#d8c0ff")[k % 3]
                for q in range(6):
                    t = q * math.tau / 6.0
                    b.box([fx + math.cos(t) * 0.62, -0.14, fz + math.sin(t) * 0.62], [0.95, 0.7, 0.42], col,
                          r=[0.0, -t, 0.5], collide=False)
                b.box([fx, -0.05, fz], [0.7, 0.9, 0.7], "#ffe27a", material="neon", collide=False)


# ============================================================ the Mycelium
def under(px: float, pz: float) -> bool:
    """Is (px, pz) open, down in the Mycelium?"""
    ax = abs(px)
    if (ax / 26.0) ** 3 + (abs(pz) / 22.0) ** 3 < 1.0:                       # the Root Hall, under the Queen
        return True
    if PIT[0] < ax < PIT[1] and PIT[2] < pz < PIT[3]:
        return True
    if 22.0 < ax < 66.0 and abs(pz) < 5.4 + 1.3 * math.sin(ax * 0.35):       # hall to Hole
        return True
    if (8.0 < px < 30.0 and -20.0 < pz < -8.0) or (-30.0 < px < -8.0 and 8.0 < pz < 20.0):   # the stairs to the court
        return True
    if math.hypot(ax - FUNNEL[0], pz - FUNNEL[1]) < 10.6 or (36.0 < ax < 46.0 and -14.0 < pz < -3.0):
        return True
    if ax < 6.0 and -56.0 < pz < -20.0:                                       # north, to the tavern
        return True
    if ax < 6.0 and 20.0 < pz < 54.0:                                         # south, to the harbour
        return True
    if 64.0 < ax < 76.0 and 13.0 < pz < 32.0:                                 # the Long Gallery, round by the south
        return True
    return (4.0 < ax < 76.0 and abs(pz - 36.0 - 2.0 * math.sin(ax * 0.12)) < 5.4) or \
        math.hypot(ax - 38.0, pz - 37.0) < 11.6


GLOWS = ("#5affc8", "#7ab0ff", "#ff9ae0", "#c8ff6a")


def _mycelium(isle: Isle) -> None:
    """The tunnels: floor, walls and roof cut out of the rock in cells, the
    white threads over everything, the pools, the roots coming down through
    the hall."""
    b = isle.b
    rng = isle.rng
    c = 2.0
    area = (-96.0, 96.0, -60.0, 58.0)
    x0, z0 = area[0], area[2]
    cells = raster(under, area, c)

    def middle(cell) -> Tuple[float, float]:
        return x0 + (cell[0] + 0.5) * c, z0 + (cell[1] + 0.5) * c

    def open_way(px: float, pz: float) -> bool:              # where a flight goes on through the wall
        return abs(px) < 8.0 and (pz < -56.0 or pz > 54.0)

    shades = [EARTH[0], EARTH[1], EARTH[2], EARTH[0], mix(EARTH[0], "#3a6ab0", 0.25)]
    fill(b, cells, area, c, UNDER - 2.0, UNDER, shades, longest=5)
    above = [PIT, mirror(PIT), PIPE, mirror(PIPE), (8.0, 30.0, -20.0, -8.0), (-30.0, -8.0, 8.0, 20.0)]
    roof = {q for q in cells if not any(r[0] < middle(q)[0] < r[1] and r[2] < middle(q)[1] < r[3] for r in above)}
    fill(b, roof, area, c, CEIL - 0.6, CEIL, (SOIL[1], SOIL[0], SOIL[2]), longest=9, studs=False)
    walls = set()
    for i, j in cells:
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                q = (i + di, j + dj)
                if q not in cells and not open_way(*middle(q)):
                    walls.add(q)
    fill(b, walls, area, c, UNDER - 1.0, CEIL, SOIL, longest=7, studs=False)
    # the threads, in sheets on the walls: along every straight run of wall
    runs: Dict[Tuple[str, int, int], List[int]] = {}
    for i, j in cells:
        for di, dj, face in ((1, 0, "x-"), (-1, 0, "x+"), (0, 1, "z-"), (0, -1, "z+")):
            if (i + di, j + dj) in walls:
                key = (face, i + di, 0) if di else (face, j + dj, 0)
                runs.setdefault(key, []).append(j if di else i)
    k = 0
    for (face, at, _), along in sorted(runs.items()):
        along = sorted(set(along))
        start = along[0]
        for a, nxt in zip(along, along[1:] + [None]):
            if nxt is not None and nxt == a + 1 and a - start < 4:
                continue
            u0, u1 = start, a + 1
            start = nxt
            if u1 - u0 < 2:
                continue
            k += 1
            w = (u1 - u0) * c
            if face[0] == "x":
                X = x0 + (at if face == "x-" else at + 1) * c + (-0.05 if face == "x-" else 0.05)
                pos = [X, (UNDER + CEIL) / 2.0 - 0.2, z0 + (u0 + u1) * c / 2.0]
            else:
                Z = z0 + (at if face == "z-" else at + 1) * c + (-0.05 if face == "z-" else 0.05)
                pos = [x0 + (u0 + u1) * c / 2.0, (UNDER + CEIL) / 2.0 - 0.2, Z]
            turn = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}[face]
            b.box(pos, [w, 11.4, 0.08], THREAD, r=[0.0, turn, 0.0], collide=False, alpha=-1.0,
                  decal="toad_threads%d" % (k % 3))
    # the Queen's root down through the middle of the hall, and the lesser ones
    for r, ya, yb, col in ((9.0, UNDER, -16.6, ROOT[1]), (7.4, -16.6, -14.4, ROOT[2]), (6.0, -14.4, -10.4, ROOT[0]),
                           (7.4, -10.4, -8.2, ROOT[2]), (9.0, -8.2, CEIL - 0.6, ROOT[1])):
        disc(b, 0.0, 0.0, r, ya, yb, col, c=1.5)
    for r, y in ((7.0, -13.0), (7.0, -11.6)):
        disc(b, 0.0, 0.0, r, y, y + 0.35, GLOW, c=1.5, inner=6.0, material="neon", collide=False, studs=False)
    for sx in (1.0, -1.0):
        # (nothing of the sea's bed to be seen from below)
        for x, z, r in ((-10.6, -17.4, 1.2), (-21.6, -9.0, 1.4), (-13.0, -8.4, 1.0)):
            b.cyl([sx * x, (UNDER + CEIL - 0.6) / 2.0, sx * z], [2 * r, CEIL - 0.6 - UNDER, 2 * r], ROOT[0])
            b.cyl([sx * x, UNDER + 0.7, sx * z], [2 * r + 1.6, 1.4, 2 * r + 1.6], ROOT[1])
            b.cyl([sx * x, CEIL - 1.3, sx * z], [2 * r + 1.6, 1.4, 2 * r + 1.6], ROOT[1])
            rod(b, (sx * x, UNDER + 1.0, sx * z), (sx * (x + 2.6), UNDER + 0.1, sx * z + 1.4), 0.6, ROOT[2])
        # the pools: a rim of white stone, the water lit from underneath
        pool(isle, sx * -16.6, sx * -13.6, 3.0, UNDER, GLOWS[2])
        for x, z, r in ((30.0, 38.6, 4.2), (46.0, 35.6, 3.4), (41.0, -29.6, 2.2)):
            pool(isle, sx * x, z, r, UNDER, GLOWS[0 if x < 40 else 1])
        # the way down in the Breathing Hole
        hole(isle, sx)
    # little lights along the ways: toadstools at the foot of the walls, bulbs
    # on threads from the roof
    for k, (x, z) in enumerate(((27.0, 4.0), (33.0, -4.4), (50.0, 4.0), (58.0, -4.4), (66.6, 20.0), (73.4, 26.0), (70.0, 40.0),
                                (59.0, 31.4), (52.0, 41.0), (22.0, 41.4), (13.0, 33.0), (48.6, -17.0), (34.0, -26.0))):
        for sx in (1.0, -1.0):
            glowcap(isle, sx * x, z, UNDER, 1.6 + 0.5 * (k % 3), GLOWS[k % 4])
    for k, z in enumerate((-27.0, -35.0, -43.0, -51.0, 27.0, 34.0, 44.0, 51.0)):
        glowcap(isle, 4.0 if k % 2 else -4.0, z, UNDER, 1.8, GLOWS[k % 4])
    for k, (x, z) in enumerate(((30.0, 0.0), (42.0, 0.0), (55.0, 0.0), (41.0, -13.0), (70.0, 24.0), (62.0, 37.0), (24.0, 37.0),
                                (38.0, 45.0), (13.0, 4.0), (22.0, -3.0), (34.0, 30.0))):
        for sx in (1.0, -1.0):
            bulb(isle, sx * x, CEIL - 0.6, z, 1.6 + 0.5 * (k % 2), GLOWS[(k + 1) % 4])
    for k, z in enumerate((-30.0, -40.0, -50.0, 30.0, 40.0, 50.0)):
        bulb(isle, 0.0, CEIL - 0.6, z, 1.8, GLOWS[k % 4])
    rng.random()


def pool(isle: Isle, x: float, z: float, r: float, y: float, colour: str) -> None:
    b = isle.b
    disc(b, x, z, r + 1.0, y, y + 0.5, PALE[1], c=1.0, inner=r)
    disc(b, x, z, r, y + 0.02, y + 0.12, mix(colour, "#1a3a8a", 0.45), c=1.0, studs=False, collide=False)
    disc(b, x, z, r, y + 0.26, y + 0.32, colour, c=1.0, studs=False, collide=False, material="neon", alpha=0.42)


def glowcap(isle: Isle, x: float, z: float, y: float, h: float, colour: str) -> None:
    """A little toadstool that shines."""
    b = isle.b
    b.cyl([x, y + h * 0.4, z], [h * 0.34, h * 0.8, h * 0.34], CREAM)
    b.cyl([x, y + h * 0.84, z], [h * 1.1, h * 0.22, h * 1.1], colour, material="neon")
    b.cyl([x, y + h * 1.02, z], [h * 0.7, h * 0.18, h * 0.7], colour, material="neon")


def lampcap(isle: Isle, x: float, z: float, y: float, look: str, h: float = 7.0) -> None:
    """A lamp along a path: a slender toadstool, its light under its hat."""
    b = isle.b
    L = LOOKS[look]
    b.cyl([x, y + 0.3, z], [1.3, 0.6, 1.3], STALK[2])
    b.cyl([x, y + (h - 1.4) / 2.0, z], [0.5, h - 1.4, 0.5], STALK[0])
    b.cyl([x, y + h - 1.75, z], [1.0, 0.9, 1.0], LAMP, material="neon")
    b.cyl([x, y + h - 1.15, z], [2.9, 0.4, 2.9], L["cap"][1])
    b.cyl([x, y + h - 0.75, z], [2.2, 0.4, 2.2], L["cap"][0])
    b.cyl([x, y + h - 0.4, z], [1.2, 0.3, 1.2], L["cap"][2])


def bulb(isle: Isle, x: float, y: float, z: float, drop: float, colour: str) -> None:
    """A glowing bulb on a thread."""
    b = isle.b
    b.cyl([x, y - drop / 2.0, z], [0.14, drop, 0.14], THREAD, collide=False)
    b.sphere([x, y - drop - 0.45, z], [1.1, 1.3, 1.1], colour, material="neon", collide=False)


def hole(isle: Isle, sx: float) -> None:
    """The Breathing Hole: down into the Mycelium in three flights round its
    walls, a tall toadstool in the middle of it whose top is a hop from the
    edge, a pool round its foot."""
    b = isle.b
    x0, x1, z0, z1 = PIT
    box(b, sx * x0, sx * 66.0, UNDER, 3.2, z0, -8.0, PATH[1], studs=True)

    def run(axis, a, c, lo, hi, ya, yb):
        lo, hi = sorted((lo, hi))
        flight(b, axis, a, c, lo, hi, ya, yb, ROOT[1], fill=UNDER, rise=0.8, lights=GLOW)

    run("x", sx * 66.0, sx * 86.0, z0, -8.0, 3.2, -6.8)
    box(b, sx * 86.0, sx * x1, UNDER, -6.8, z0, -8.0, ROOT[2], studs=True)
    run("z", -8.0, 8.0, sx * 86.0, sx * x1, -6.8, -14.8)
    box(b, sx * 86.0, sx * x1, UNDER, -14.8, 8.0, z1, ROOT[2], studs=True)
    run("x", sx * 78.8, sx * 86.0, 8.0, z1, UNDER, -14.8)
    # the toadstool in the middle
    X = sx * 75.0
    pool(isle, X, 0.0, 5.0, UNDER, GLOW)
    look = "azure" if sx > 0 else "rose"
    L = LOOKS[look]
    top = 5.0
    b.cyl([X, (UNDER + top - 2.0) / 2.0, 0.0], [3.2, top - 2.0 - UNDER, 3.2], STALK[0])
    for y in (-14.0, -9.0, -4.0):
        b.cyl([X, y, 0.0], [3.9, 0.5, 3.9], L["lit"], material="neon")
    disc(b, X, 0.0, 5.0, top - 2.4, top - 2.0, L["plate"], c=1.0, studs=False)
    disc(b, X, 0.0, 5.4, top - 2.0, top - 0.9, L["cap"][1], c=1.0)
    disc(b, X, 0.0, 4.0, top - 0.9, top, L["cap"][0], c=1.0)
    gills(isle, X, 0.0, 1.9, 4.6, top - 2.4, 0.8, 16, L, w=0.35)
    # the walls in bands of rock, darker the deeper, each a ledge
    for ya, yb, out, col in ((-6.0, -4.4, 0.9, SOIL[1]), (-4.4, -2.4, 0.7, SOIL[0]), (-2.4, -0.2, 0.5, SOIL[2]), (-0.2, 1.8, 0.3, ROOT[1])):
        for r in ((x0, x0 + out, -8.0, z1), (x0 + out, x1, z1 - out, z1), (x1 - out, x1, -8.0, z1 - out)):
            rr = r if sx > 0 else mirror(r)
            box(b, rr[0], rr[1], ya, yb, rr[2], rr[3], col)
    # shelves of fungus on the walls where no stair goes
    for k, (x, y, z, face) in enumerate(((x0, 0.6, 8.0, "x"), (x0, -2.4, 4.0, "x"), (x0, -4.2, 9.4, "x"), (x0, 1.3, 1.0, "x"),
                                         (70.0, 0.2, z1, "z"), (74.0, -3.6, z1, "z"), (69.0, -5.0, z1, "z"), (81.0, 0.8, z1, "z"),
                                         (84.0, -3.4, z1, "z"))):
        w, d = 3.6 - 0.4 * (k % 3), 1.7
        col = LOOKS[COOL[k % 3] if sx > 0 else WARM[k % 3]]
        if face == "x":
            box(b, sx * x, sx * (x + d), y, y + 0.6, z - w / 2, z + w / 2, col["cap"][0])
            box(b, sx * x, sx * (x + d - 0.5), y - 0.3, y, z - w / 2 + 0.4, z + w / 2 - 0.4, col["lit"], material="neon")
        else:
            box(b, sx * x - w / 2, sx * x + w / 2, y, y + 0.6, z - d, z, col["cap"][0])
            box(b, sx * x - w / 2 + 0.4, sx * x + w / 2 - 0.4, y - 0.3, y, z - d + 0.5, z, col["lit"], material="neon")
    # a kerb of white stone round the edge, broken where the stair goes down
    for r in ((x0 - 1.0, x1 + 1.0, z1, z1 + 1.0), (x1, x1 + 1.0, z0, z1), (x0 - 1.0, x0, -6.0, z1), (67.0, x1 + 1.0, z0 - 1.0, z0)):
        rr = r if sx > 0 else mirror(r)
        n = max(1, int((r[1] - r[0] + r[3] - r[2]) // 3.4))
        for k in range(n):
            a, c = k / n, (k + 1.0) / n
            if r[1] - r[0] > r[3] - r[2]:
                box(b, rr[0] + (rr[1] - rr[0]) * a + 0.1, rr[0] + (rr[1] - rr[0]) * c - 0.1, 3.2, 3.8 + 0.3 * (k % 2),
                    rr[2], rr[3], PALE[k % 3])
            else:
                box(b, rr[0], rr[1], 3.2, 3.8 + 0.3 * (k % 2), rr[2] + (rr[3] - rr[2]) * a + 0.1,
                    rr[2] + (rr[3] - rr[2]) * c - 0.1, PALE[k % 3])


def _ways(isle: Isle) -> None:
    """The ways up out of the Mycelium, roofed until they are near the air:
    the two stairs from the Root Hall to the Queen's court, the passage up
    to the tavern's cellar, the stairs at the harbour."""
    b = isle.b
    mid = -7.0                                   # the landing half way up to the court
    for turn in (1.0, -1.0):
        def put(xa, xb, ya, yb, za, zb, colour, **kw):
            q = (xa, xb, za, zb) if turn > 0 else rot((xa, xb, za, zb))
            box(b, q[0], q[1], ya, yb, q[2], q[3], colour, **kw)

        lo, hi = sorted((turn * -14.0, turn * -8.0))
        flight(b, "x", turn * 8.0, turn * 24.0, lo, hi, UNDER, mid, ROOT[1], fill=UNDER, rise=0.8, lights=GLOW)
        put(24.0, 30.0, UNDER, mid, -20.0, -8.0, ROOT[2], studs=True)
        lo, hi = sorted((turn * -20.0, turn * -14.0))
        flight(b, "x", turn * 24.0, turn * 8.0, lo, hi, mid, COURT, ROOT[1], fill=UNDER, rise=0.8, lights=GLOW)
        # its walls, and the roof over the lower flight and the landing
        put(6.8, 31.2, CEIL, COURT, -21.2, -20.0, PALE[1], studs=True)
        put(6.8, 31.2, CEIL, COURT, -8.0, -6.8, PALE[1], studs=True)
        put(30.0, 31.2, CEIL, COURT, -20.0, -8.0, PALE[2], studs=True)
        put(6.8, 8.0, CEIL, COURT, -14.0, -8.0, PALE[0], studs=True)
        put(6.8, 8.0, UNDER, COURT, -20.0, -14.0, PALE[2], studs=True)
        for k in range(4):
            xa, xb = 8.0 + 4.0 * k, 12.0 + 4.0 * k
            y = UNDER + (xb - 8.0) * (mid - UNDER) / 16.0
            put(xa, xb, max(CEIL, y + 9.2), COURT, -14.0, -8.0, PATH[k % 3], studs=True)
        put(24.0, 30.0, 2.6, COURT, -20.0, -8.0, PATH[1], studs=True)
        put(22.0, 24.0, 3.0, COURT, -20.0, -14.0, PATH[2], studs=True)
        # a kerb of little toadstools round the opening
        for k, (x, z) in enumerate([(9.4 + 2.6 * i, -20.7) for i in range(6)] + [(10.0 + 2.6 * i, -13.4) for i in range(5)] +
                                   [(22.7, -18.6), (22.7, -15.6)]):
            q = (turn * x, turn * z)
            b.cyl([q[0], COURT + 0.45, q[1]], [0.7, 0.9, 0.7], CREAM)
            b.cyl([q[0], COURT + 1.05, q[1]], [1.7, 0.5, 1.7], LOOKS[(WARM + COOL)[k % 6]]["cap"][0])
    # the passage to the cellar
    x0, x1, z0, z1 = NORTH_WAY
    flight(b, "z", -54.0, -74.0, -6.0, 6.0, UNDER, CELLAR, ROOT[1], fill=UNDER, rise=0.8, lights=GLOW)
    for side in (-1.0, 1.0):
        box(b, side * 6.0, side * 7.2, UNDER - 1.0, 2.4, z0 + 0.1, z1, SOIL[1])
    for k in range(7):
        za, zb = -56.0 - 3.0 * k, max(z0, -59.0 - 3.0 * k)
        y = min(CELLAR, UNDER + (-54.0 - zb) * 12.0 / 20.0)
        top = 3.2 if zb > -70.0 else 4.8
        low = max(CEIL, min(y + 9.2, top - 0.9))
        if low < 2.4:
            box(b, -6.0, 6.0, low, 2.4, zb, za, SOIL[k % 3])
            box(b, x0, x1, 2.4, top, zb, za, PATH[k % 3], studs=True)
        else:
            box(b, -6.0, 6.0, low, top, zb, za, PATH[k % 3], studs=True)
            for side in (-1.0, 1.0):
                box(b, side * 6.0, side * 7.2, 2.4, top, zb, za, PATH[(k + 1) % 3], studs=True)
        if k % 2 == 0:
            bulb(isle, 0.0, low, (za + zb) / 2.0, 0.8, GLOWS[k % 4])
    # the stairs at the harbour: down one side of a wall and back under the
    # other
    x0, x1, z0, z1 = SOUTH_WELL
    flight(b, "z", 54.0, 74.0, -6.0, -0.5, UNDER, -8.0, ROOT[1], fill=UNDER, rise=0.8, lights=GLOW)
    box(b, -6.0, 6.0, UNDER, -8.0, 74.0, 80.0, ROOT[2], studs=True)
    flight(b, "z", 74.0, 53.6, 0.5, 6.0, -8.0, 2.4, ROOT[1], fill=UNDER, rise=0.8, lights=GLOW)
    box(b, -0.5, 0.5, UNDER, 1.4, 54.0, 74.0, SOIL[2])
    for r in ((x0, -6.0), (6.0, x1)):
        box(b, r[0], r[1], UNDER - 1.0, 1.4, 54.0, z1, SOIL[0])
        box(b, r[0], r[1], CEIL, 1.4, z0, 54.0, SOIL[0])
    box(b, -6.0, 6.0, UNDER - 1.0, 1.4, 80.0, z1, SOIL[1])
    box(b, 0.5, 6.0, UNDER, 1.4, z0, 53.6, SOIL[1])
    box(b, -6.0, 0.5, CEIL, 1.4, z0, 54.0, SOIL[1])
    for k in range(7):
        za, zb = 54.0 + 3.0 * k, min(74.0, 57.0 + 3.0 * k)
        y = UNDER + (zb - 54.0) * 0.5
        box(b, -6.0, -0.5, max(CEIL, min(y + 9.2, 0.6)), 1.4, za, zb, SOIL[k % 3])
    # the ground over it, open over the second flight
    for k, r in enumerate(carve((x0, x1, z0, z1), [(0.0, 6.0, 53.6, 71.6)])):
        box(b, r[0], r[1], 1.4, 2.4, r[2], r[3], PATH[k % 3], studs=True)
    for k, (x, z) in enumerate([(6.6, 55.0 + 3.0 * i) for i in range(6)] + [(-0.6, 55.0 + 3.0 * i) for i in range(6)] +
                               [(1.4, 72.4), (4.6, 72.4)]):
        b.cyl([x, 2.4 + 0.45, z], [0.7, 0.9, 0.7], CREAM)
        b.cyl([x, 2.4 + 1.05, z], [1.7, 0.5, 1.7], LOOKS[(WARM + COOL)[k % 6]]["cap"][0])


# ============================================================== the tavern
def _tavern(isle: Isle) -> None:
    """The Tipsy Toadstool: a hollow stalk with a bar on the ground, a games
    room over it, a snug under the cap with a balcony all round, and a
    cellar the Mycelium comes up into."""
    b = isle.b
    x, z = TAVERN
    c = 1.0
    area = (STUMP[0], STUMP[1], STUMP[2], STUMP[3])
    f0, f1, f2 = FLOORS
    n = 3.2

    def far(px: float, pz: float) -> float:
        return reach(px, pz, x, z, n)

    ring = raster(lambda px, pz: TAVERN_IN <= far(px, pz) < TAVERN_OUT, area, c)
    room = raster(lambda px, pz: far(px, pz) < TAVERN_IN, area, c)
    yard = raster(lambda px, pz: far(px, pz) >= TAVERN_OUT and not (abs(px) < 7.5 and pz > z), area, c)
    fill(b, yard, area, c, CEIL, f0, PATH, longest=6)

    def less(r: Rect) -> Cells:
        return {(i, j) for i, j in room
                if not (r[0] < area[0] + (i + 0.5) * c < r[1] and r[2] < area[2] + (j + 0.5) * c < r[3])}

    way = (-7.2, 7.2, z, area[3] + 1.0, -30.0, f0)            # where the passage comes in under the door
    tube(b, area, c, ring, [(CELLAR - 1.2, f0 - 1.0, SOIL[1])], holes=[way])
    fill(b, room, area, c, CELLAR - 1.2, CELLAR, (EARTH[0], EARTH[1]), longest=5)
    box(b, -6.0, 6.0, CELLAR - 1.2, CELLAR, -75.0, -74.0, EARTH[1], studs=True)
    west, east = (-13.0, -6.0, -96.0, -80.0), (6.0, 13.0, -96.0, -80.0)
    fill(b, less((west[0], west[1], -94.0, -80.0)), area, c, f0 - 1.0, f0, (WOOD[0], WOOD[1]), longest=7)
    # (the openings run on a little past the foot of the stairs, for the head
    # of whoever is on the second step)
    fill(b, less((east[0], east[1], east[2], east[3] + 3.0)), area, c, f1 - 1.2, f1, (WOOD[2], WOOD[0]), longest=7)
    fill(b, less((west[0], west[1], west[2] - 3.0, west[3])), area, c, f2 - 1.2, f2, (WOOD[1], WOOD[0]), longest=7)
    climb(b, "z", -95.0, -80.0, west[0], west[1], CELLAR, f0, (WOOD[1], WOOD[2]), thick=1.0, floor_y=CELLAR)
    climb(b, "z", -80.0, -96.0, east[0], east[1], f0, f1, (WOOD[1], WOOD[2]), thick=1.0, floor_y=f0)
    climb(b, "z", -96.0, -80.0, west[0], west[1], f1, f2, (WOOD[1], WOOD[2]), thick=1.0, floor_y=f1)
    # the walls, with the doors and the windows; every window has a warm pane
    doors = [way, (-4.0, 4.0, z, z + 18.0, f0, f0 + 8.4),
             (x + 8.0, x + 18.0, z + 1.6, z + 7.6, f2, f2 + 8.4), (x - 18.0, x - 8.0, z + 1.6, z + 7.6, f2, f2 + 8.4)]
    panes = []
    for u0, u1, y0, y1, face in ((-9.0, -6.0, f0 + 3.0, f0 + 6.4, "z+"), (6.0, 9.0, f0 + 3.0, f0 + 6.4, "z+"),
                                 (-6.0, -2.0, f1 + 3.0, f1 + 6.4, "z+"),
                                 (2.0, 6.0, f1 + 3.0, f1 + 6.4, "z+"), (-6.0, -2.0, f1 + 3.0, f1 + 6.4, "z-"),
                                 (2.0, 6.0, f1 + 3.0, f1 + 6.4, "z-"), (-4.0, 0.0, f1 + 3.4, f1 + 6.4, "x+"),
                                 (-4.0, 0.0, f1 + 3.4, f1 + 6.4, "x-"), (-5.0, 5.0, f2 + 3.0, f2 + 7.0, "z+"),
                                 (-5.0, -1.0, f2 + 3.0, f2 + 6.6, "z-"), (1.0, 5.0, f2 + 3.0, f2 + 6.6, "z-")):
        if face == "z+":
            doors.append((x + u0, x + u1, z + 8.0, z + 18.0, y0, y1))
            panes.append((x + u0, x + u1, y0, y1, z + 14.6, z + 14.8))
        elif face == "z-":
            doors.append((x + u0, x + u1, z - 18.0, z - 8.0, y0, y1))
            panes.append((x + u0, x + u1, y0, y1, z - 14.8, z - 14.6))
        elif face == "x+":
            doors.append((x + 8.0, x + 18.0, z + u0, z + u1, y0, y1))
            panes.append((x + 14.6, x + 14.8, y0, y1, z + u0, z + u1))
        else:
            doors.append((x - 18.0, x - 8.0, z + u0, z + u1, y0, y1))
            panes.append((x - 14.8, x - 14.6, y0, y1, z + u0, z + u1))
    tube(b, area, c, ring, [(f0 - 1.0, f0 + 2.0, STALK[2]), (f0 + 2.0, f1 - 1.2, STALK[0]), (f1 - 1.2, f1, STALK[2]),
                            (f1, f2 - 1.2, STALK[0]), (f2 - 1.2, f2, STALK[2]), (f2, TAVERN_PLATE - 0.4, STALK[1])], holes=doors)
    for x0, x1, y0, y1, z0, z1 in panes:
        box(b, x0, x1, y0, y1, z0, z1, LAMP, material="glass", alpha=0.72)
        if x1 - x0 > 1.0:
            box(b, (x0 + x1) / 2 - 0.15, (x0 + x1) / 2 + 0.15, y0, y1, z0 - 0.1, z1 + 0.1, DARKWOOD)
        else:
            box(b, x0 - 0.1, x1 + 0.1, y0, y1, (z0 + z1) / 2 - 0.15, (z0 + z1) / 2 + 0.15, DARKWOOD)
    # a swollen foot round the stalk
    disc(b, x, z, 17.6, f0, f0 + 1.2, STALK[2], c=c, n=n, inner=TAVERN_OUT,
         keep=lambda px, pz: not (abs(px) < 5.0 and pz > z) and abs(px) < 17.0 and abs(pz - z) < 17.0)
    # the cap over it, the balcony round it, on brackets
    drops = sum(RISERS[:len(profile(26.0)) - 1])
    e = cap(isle, x, z, 26.0, TAVERN_PLATE + RIM + drops, TAVERN_OUT, "plum", warts=15, n=46, name="the tavern")
    gap = lambda px, pz: far(px, pz) >= TAVERN_OUT                                       # noqa: E731
    disc(b, x, z, 20.6, f2 - 0.8, f2, WOOD[2], c=c, n=2.4, keep=gap)
    disc(b, x, z, 18.6, f2 - 1.6, f2 - 0.8, WOOD[1], c=c, n=2.4, keep=gap)
    disc(b, x, z, 20.6, f2, f2 + 0.9, CREAM, c=c, n=2.4, inner=19.7, studs=False,
         keep=lambda px, pz: not (abs(pz - z - 4.6) < 3.4 and abs(px) > 12.0))
    for k in range(14):
        a = (k + 0.5) * math.tau / 14.0
        px, pz = math.cos(a), math.sin(a)
        rod(b, (x + px * 16.0, f2 - 5.4, z + pz * 16.0), (x + px * 19.2, f2 - 1.2, z + pz * 19.2), 0.6, DARKWOOD)
    # its name over the door, a lamp each side, the crooked chimney
    sign = b.box([x, f0 + 10.6, z + 16.16], [12.0, 2.4, 0.3], "#3a1c4a", decal=sign_decal("THE TIPSY TOADSTOOL", "#3a1c4a", "#ffe07a", 5.0))
    sign["dw"] = 1
    for side in (-1.0, 1.0):
        box(b, side * 5.2 - 0.3, side * 5.2 + 0.3, f0 + 6.8, f0 + 7.2, z + 16.0, z + 17.4, DARKWOOD)
        b.box([side * 5.2, f0 + 6.0, z + 17.0], [0.9, 1.4, 0.9], LAMP, material="neon")
    cx, cz = x + 11.0, z - 12.0
    y = dome_at(e, cx, cz)
    box(b, cx - 1.3, cx + 1.3, y - 1.6, y + 4.0, cz - 1.3, cz + 1.3, "#b06a5a")
    box(b, cx - 0.9, cx + 1.7, y + 4.0, y + 6.6, cz - 1.3, cz + 1.3, "#9c5c4e")
    box(b, cx - 1.3, cx + 2.1, y + 6.6, y + 7.2, cz - 1.7, cz + 1.7, "#c8806e")
    _bar(isle)


def table(isle: Isle, x: float, y: float, z: float, r: float = 1.7, look: str = "coral") -> None:
    """A toadstool of a table, a mug on it."""
    b = isle.b
    b.cyl([x, y + 1.0, z], [r * 0.7, 2.0, r * 0.7], CREAM)
    b.cyl([x, y + 2.2, z], [r * 2.0, 0.5, r * 2.0], LOOKS[look]["cap"][0])
    b.cyl([x + r * 0.35, y + 2.75, z - r * 0.2], [0.5, 0.6, 0.5], "#e8b060", collide=False)
    b.cyl([x - r * 0.3, y + 2.7, z + r * 0.3], [0.45, 0.5, 0.45], "#d8d0c8", collide=False)


def stool(isle: Isle, x: float, y: float, z: float, colour: str = "#ffd090") -> None:
    b = isle.b
    b.cyl([x, y + 0.45, z], [0.7, 0.9, 0.7], CREAM)
    b.cyl([x, y + 1.05, z], [1.6, 0.4, 1.6], colour)


TABLES = ((-2.2, 1.6, "teal"), (2.4, -2.6, "rose"))         # in the bar (from the tavern's middle)


def _bar(isle: Isle) -> None:
    """What is on the tavern's floors."""
    b = isle.b
    x, z = TAVERN
    f0, f1, f2 = FLOORS
    # the bar: the counter, the shelf of bottles behind it, three taps
    box(b, -4.6, 4.6, f0, f0 + 2.8, z - 8.4, z - 7.2, WOOD[1])
    box(b, -5.0, 5.0, f0 + 2.8, f0 + 3.1, z - 8.8, z - 6.8, WOOD[2])
    for k in range(3):
        b.cyl([-2.0 + k * 2.0, f0 + 3.7, z - 7.8], [0.35, 1.2, 0.35], GOLD, material="metal", collide=False)
    box(b, -6.4, 6.4, f0, f0 + 3.4, z - 13.2, z - 12.4, DARKWOOD)
    for row in range(2):
        box(b, -6.4, 6.4, f0 + 3.4 + row * 2.0, f0 + 3.6 + row * 2.0, z - 13.2, z - 12.4, WOOD[0])
    for k in range(9):
        col = ("#5affc8", "#ff6cb0", "#ffb034", "#a86cff", "#c4f040")[k % 5]
        b.cyl([-5.4 + k * 1.35, f0 + 4.2, z - 12.8], [0.5, 1.2, 0.5], col, material="glass", alpha=0.8, collide=False)
        if k % 2:
            b.cyl([-5.4 + k * 1.35, f0 + 6.1, z - 12.8], [0.6, 1.0, 0.6], col, material="neon", collide=False)
    for px, pz, look in TABLES:
        table(isle, x + px, f0, z + pz, look=look)
        for k in range(3):
            a = k * math.tau / 3.0 + px
            stool(isle, x + px + math.cos(a) * 2.7, f0, z + pz + math.sin(a) * 2.7)
    for k in range(3):
        stool(isle, x - 3.2 + 3.2 * k, f0, z - 5.6, "#ff9ac0")
    board = b.box([x + 0.0, f0 + 7.0, z - 13.3], [3.6, 2.4, 0.2], "#2a2434", collide=False,
                  decal=sign_decal("NO CAPS AFTER MIDNIGHT", "#2a2434", "#ffe8c0", 1.2))
    board["dw"] = 1
    # the cellar: barrels on their sides in racks, sacks, a lamp
    for k, (px, pz) in enumerate(((3.0, -10.6), (6.4, -10.6), (9.6, -8.4), (3.0, -6.4), (6.4, -6.4))):
        b.cyl([x + px, CELLAR + 1.7, z + pz], [2.8, 3.4, 2.8], WOOD[k % 3])
        for hy in (0.7, 2.7):
            b.cyl([x + px, CELLAR + hy, z + pz], [2.96, 0.3, 2.96], IRON, material="metal", collide=False)
    for px, pz in ((10.4, 1.0), (10.4, 4.0), (8.0, 8.6)):
        box(b, x + px - 1.2, x + px + 1.2, CELLAR, CELLAR + 1.7, z + pz - 1.0, z + pz + 1.0, "#e8c890")
        box(b, x + px - 0.8, x + px + 0.8, CELLAR + 1.7, CELLAR + 2.4, z + pz - 0.6, z + pz + 0.6, "#dcb87c")
    for px, pz in ((0.0, 2.0), (6.0, -2.0)):
        bulb(isle, x + px, f0 - 1.0, z + pz, 0.7, LAMP)
    # the games room: the snail derby on its long table (the race is still
    # on), a card table, a dartboard
    box(b, x - 4.4, x + 4.4, f1 + 1.8, f1 + 2.3, z - 9.4, z - 5.8, "#3a9a5a")
    for px in (-3.6, 3.6):
        for pz in (-8.8, -6.4):
            b.cyl([x + px, f1 + 0.9, z + pz], [0.7, 1.8, 0.7], CREAM)
    for k in range(4):
        box(b, x - 4.2, x + 4.2, f1 + 2.3, f1 + 2.38, z - 9.1 + k * 1.0, z - 9.0 + k * 1.0, CREAM, collide=False)
    box(b, x + 3.8, x + 4.0, f1 + 2.3, f1 + 2.4, z - 9.4, z - 5.8, "#202020", collide=False)
    table(isle, x - 1.0, f1, z + 2.4, 2.1, "violet")
    for k in range(4):
        a = k * math.tau / 4.0 + 0.4
        stool(isle, x - 1.0 + math.cos(a) * 3.4, f1, z + 2.4 + math.sin(a) * 3.4, "#d0acff")
    dart = b.box([x + 0.0, f1 + 4.6, z + 13.3], [2.6, 2.6, 0.2], "#2a2434", collide=False, r=[0.0, math.pi, 0.0],
                 decal="toad_darts")
    dart["dw"] = 1
    poster = b.box([x + 0.0, f1 + 5.0, z - 13.3], [3.0, 3.8, 0.2], "#f4e0b0", collide=False, decal="toad_derby")
    poster["dw"] = 1
    # the snug: the whole atoll in little on a table, with the Queen on it,
    # and in her pantry a table
    box(b, x - 4.2, x + 4.2, f2 + 2.0, f2 + 2.5, z - 4.6, z + 3.6, WOOD[2])
    for px in (-3.4, 3.4):
        for pz in (-3.8, 2.8):
            b.cyl([x + px, f2 + 1.0, z + pz], [0.8, 2.0, 0.8], CREAM)
    atoll(isle, x, f2 + 2.5, z - 0.5, 1.0 / 32.0)
    for px, pz in ((-9.0, 5.0), (9.6, -6.0)):
        table(isle, x + px * 0.94, f2, z + pz - 2.0, 1.6, "azure" if px > 0 else "coral")
    for k, (px, pz) in enumerate(((5.0, 9.4), (-5.0, 9.4))):
        box(b, x + px - 2.0, x + px + 2.0, f2, f2 + 1.1, z + pz - 0.9, z + pz + 0.9, ("#c83a70", "#3a70c8")[k])
        box(b, x + px - 2.0, x + px + 2.0, f2 + 1.1, f2 + 3.0, z + pz + 0.5, z + pz + 1.1, ("#b02e60", "#2e60b0")[k])
    for px, pz in ((0.0, 6.0), (-6.0, -8.0), (6.0, -8.0)):
        bulb(isle, x + px, TAVERN_PLATE - 0.4, z + pz, 1.0, LAMP)
    for px, pz in ((0.0, 4.6), (0.0, -4.0)):
        bulb(isle, x + px, f1 - 1.2, z + pz, 0.6, LAMP)
        bulb(isle, x + px, f2 - 1.2, z + pz, 0.6, LAMP)


def atoll(isle: Isle, x: float, y: float, z: float, s: float) -> None:
    """The atoll, in little, in a glass case: its sea, its land, every great
    cap, two ships."""
    b = isle.b
    box(b, x - 130 * s, x + 130 * s, y, y + 2.6, z - 124 * s, z + 124 * s, "#cfeaff", material="glass", alpha=0.12)
    box(b, x - 128 * s, x + 128 * s, y, y + 0.08, z - 122 * s, z + 122 * s, "#2ad0d8", material="neon", collide=False)
    c = 14.0
    cells = raster(lambda px, pz: land(px, pz)[0] > 0.4, (-126.0, 126.0, -119.0, 119.0), c)
    for i0, i1, j0, j1 in tiles(cells):
        box(b, x + (-126 + i0 * c) * s, x + (-126 + i1 * c) * s, y + 0.08, y + 0.2, z + (-119 + j0 * c) * s,
            z + (-119 + j1 * c) * s, MOSS[0], collide=False)
    for e in list(CAPS):
        L = LOOKS[e["look"]]
        px, pz, h = x + e["x"] * s, z + e["z"] * s, e["top"] * s * 1.25
        b.cyl([px, y + 0.2 + h * 0.4, pz], [e["R"] * 0.5 * s, h * 0.8, e["R"] * 0.5 * s], CREAM, collide=False)
        b.cyl([px, y + 0.2 + h * 0.86, pz], [2 * e["R"] * s, h * 0.2, 2 * e["R"] * s], L["cap"][0], collide=False)
        b.cyl([px, y + 0.2 + h * 1.0, pz], [1.3 * e["R"] * s, h * 0.12, 1.3 * e["R"] * s], L["cap"][2], collide=False)
    for side, col in ((-1.0, "#c8302a"), (1.0, "#2a6ab8")):
        box(b, x + side * 122 * s - 0.12, x + side * 122 * s + 0.12, y + 0.08, y + 0.32, z - 0.7, z + 0.7, "#5a3a22", collide=False)
        box(b, x + side * 122 * s - 0.03, x + side * 122 * s + 0.03, y + 0.32, y + 1.1, z - 0.3, z + 0.3, col, collide=False)


# ============================================================= the harbour
def shell(isle: Isle, x: float, z: float, R: float, face: str, pal: Sequence[str], turns: Sequence[Tuple[float, float]],
          head: Tuple[float, float], y: float = 2.4, skin: str = "#d8a8c0", hollow: int = 3) -> float:
    """A giant snail with a house for a shell: its turns, one on another and
    each a little off the last, hollow inside, a door on ``face`` and a
    window either side of it; the snail itself drawn half in, its head
    out along ``head``.  Returns the top of the last turn."""
    b = isle.b
    c = 1.0
    fl = y + 0.8
    area = around(x, z, R + 3.0, c)
    disc(b, x, z, R + 0.9, y - 0.7, fl, skin, c=c, n=2.6)
    inner = R - 1.9
    w = {"z+": (x - 3.6, x + 3.6, z, z + R + 4.0), "z-": (x - 3.6, x + 3.6, z - R - 4.0, z),
         "x+": (x, x + R + 4.0, z - 3.0, z + 3.0), "x-": (x - R - 4.0, x, z - 3.0, z + 3.0)}[face]
    holes = [w + (fl, fl + 7.8)]
    for side in (-1.0, 1.0):
        if face[0] == "z":
            holes.append((x + side * 4.0, x + side * (R + 4.0), z - 1.5, z + 1.5, fl + 3.0, fl + 6.0))
        else:
            holes.append((x - 1.5, x + 1.5, z + side * 4.0, z + side * (R + 4.0), fl + 3.0, fl + 6.0))
    holes = [(min(h[0], h[1]), max(h[0], h[1]), min(h[2], h[3]), max(h[2], h[3]), h[4], h[5]) for h in holes]
    yy = fl
    for k, (r, h) in enumerate(turns):
        ox = 0.0 if k < hollow else 0.8 * math.cos(k * 1.15)
        oz = 0.0 if k < hollow else 0.8 * math.sin(k * 1.15)
        ox, oz = round(ox), round(oz)
        for ya, yb, rr, col in ((yy, yy + 0.5, r - 0.8, mix(pal[k % len(pal)], "#5a2a5a", 0.35)), (yy + 0.5, yy + h, r, pal[k % len(pal)])):
            cells = raster(lambda px, pz: math.hypot(px - x - ox, pz - z - oz) < rr and
                           (k >= hollow or math.hypot(px - x, pz - z) >= inner), area, c)
            tube(b, area, c, cells, [(ya, yb, col)], holes=holes if k < hollow else (), studs=True)
        yy += h
        if k == hollow - 1:
            top = yy
    for h in holes[1:]:
        if face[0] == "z":
            X = h[0] + 1.0 if h[0] > x else h[1] - 1.0
            X = x + (R - 1.0) * (1.0 if h[0] > x else -1.0)
            box(b, X - 0.1, X + 0.1, fl + 3.0, fl + 6.0, z - 1.5, z + 1.5, LAMP, material="glass", alpha=0.72)
        else:
            Z = z + (R - 1.0) * (1.0 if h[2] > z else -1.0)
            box(b, x - 1.5, x + 1.5, fl + 3.0, fl + 6.0, Z - 0.1, Z + 0.1, LAMP, material="glass", alpha=0.72)
    disc(b, x, z, inner, fl, fl + 0.12, WOOD[0], c=c, studs=False, collide=False)
    bulb(isle, x, top, z, 1.0, LAMP)
    # the snail: its neck and head on one side, the end of its foot on the other
    dx, dz = head

    def put(u0, u1, half, y0, y1, colour, **kw):
        if dx:
            box(b, x + dx * u0, x + dx * u1, y0, y1, z - half, z + half, colour, **kw)
        else:
            box(b, x - half, x + half, y0, y1, z + dz * u0, z + dz * u1, colour, **kw)

    put(R - 0.6, R + 3.4, 2.6, y - 0.4, y + 2.6, skin, studs=True)
    put(R + 3.4, R + 6.8, 2.2, y - 0.4, y + 4.4, mix(skin, "#ffffff", 0.18), studs=True)
    put(R + 6.8, R + 7.4, 1.5, y + 0.2, y + 1.8, mix(skin, "#8a3a6a", 0.3))
    put(-R - 3.6, -R + 0.6, 2.4, y - 0.4, y + 1.4, skin, studs=True)
    put(-R - 6.4, -R - 3.6, 1.4, y - 0.4, y + 0.7, mix(skin, "#ffffff", 0.12), studs=True)
    b.rig("toad_eyes", x + dx * (R + 5.4), y + 4.4, z + dz * (R + 5.4), yaw=math.atan2(dx, dz), skin=skin, seed=int(abs(x) + z))
    return yy


def _harbour(isle: Isle) -> None:
    """Snail Harbour: the basin and its quays, the harbourmaster's shell with
    the lookout on it, the chandler's and the net loft, jetties, nets and a
    sign for the traffic."""
    b = isle.b
    x, z, top = LOOKOUT
    R = 10.0
    got = shell(isle, x, z, R, "z+", ("#ff9a5a", "#ffc07a", "#ff7a6a", "#ffb060"),
                ((10.0, 3.2), (10.6, 3.2), (9.8, 3.0), (8.8, top - 2.4 - 0.8 - 9.4)), (1.0, 0.0))
    # the lookout: a rail of little posts, the harbour's lantern in the middle
    for k in range(18):
        a = k * math.tau / 18.0
        px, pz = x + math.cos(a) * 7.9, z + math.sin(a) * 7.9
        if abs(px) > 4.6 and abs(pz - z + 1.4) < 3.6:
            continue                                         # where the silk comes in
        b.cyl([px, got + 0.6, pz], [0.7, 1.2, 0.7], CREAM)
        b.cyl([px, got + 1.4, pz], [1.3, 0.45, 1.3], "#ff7a6a")
    b.cyl([x, got + 1.6, z], [3.4, 3.2, 3.4], "#ffc07a")
    b.cyl([x, got + 4.2, z], [2.4, 2.0, 2.4], LAMP, material="neon")
    b.cone([x, got + 6.4, z], [4.0, 2.4, 4.0], "#ff5b4c")
    sign = b.box([x, 2.4 + 0.8 + 8.9, z + 10.86], [6.0, 1.0, 0.3], "#6a3a4a", decal=sign_decal("HARBOURMASTER", "#6a3a4a", "#ffe8c0", 6.0))
    sign["dw"] = 1
    # inside: his desk, the tide table, a cot, the ledger of who is late
    fl = 3.2
    box(b, x - 6.6, x - 3.4, fl + 2.2, fl + 2.6, z - 4.4, z - 1.6, WOOD[1])
    for px, pz in ((-6.2, -4.0), (-3.8, -4.0), (-6.2, -2.0), (-3.8, -2.0)):
        box(b, x + px - 0.2, x + px + 0.2, fl, fl + 2.2, z + pz - 0.2, z + pz + 0.2, DARKWOOD)
    chart = b.box([x - 5.0, fl + 2.63, z - 3.0], [2.6, 0.06, 2.0], "#e8dcb8", collide=False, decal="pb_map")
    chart["dw"] = 1
    box(b, x + 3.0, x + 6.6, fl, fl + 1.2, z - 5.0, z - 2.4, "#7a9ae8")
    box(b, x + 5.4, x + 6.6, fl + 1.2, fl + 1.7, z - 5.0, z - 2.4, CREAM)
    board = b.box([x, fl + 5.4, z - 7.95], [5.0, 3.0, 0.1], "#2a2434", collide=False,
                  decal=sign_decal("NEXT SNAIL: THURSDAY", "#2a2434", "#8affdc", 1.7))
    board["dw"] = 1
    # the chandler's and the net loft, either side
    for sx in (1.0, -1.0):
        pal = ("#7ab0ff", "#a8d0ff", "#5a90f0", "#c8e4ff") if sx > 0 else ("#ff8ab8", "#ffb4d0", "#f06a9c", "#ffd4e4")
        shell(isle, sx * 36.0, 100.0, 8.0, "x-" if sx > 0 else "x+", pal,
              ((8.0, 3.2), (8.6, 3.2), (7.8, 2.8), (6.8, 2.6), (5.2, 2.4), (3.6, 2.2), (1.8, 1.8)), (0.0, -1.0),
              skin="#c8b0e0" if sx > 0 else "#e8b8a8")
        name = "CHANDLER" if sx > 0 else "NET LOFT"
        s = b.box([sx * (36.0 - 8.86), 2.4 + 0.8 + 8.7, 100.0], [4.6, 0.9, 0.3], "#4a3a6a", r=[0.0, -sx * math.pi / 2.0, 0.0],
                  decal=sign_decal(name, "#4a3a6a", "#ffe8c0", 5.1))
        s["dw"] = 1
        for k, (px, pz) in enumerate(((3.0, 3.6), (4.6, -1.6), (1.0, -4.6))):
            y = 3.2
            if k == 0:
                box(b, sx * 36 + px * sx - 1.2, sx * 36 + px * sx + 1.2, y, y + 2.4, 100 + pz - 1.0, 100 + pz + 1.0, WOOD[0], decal="planks")
            else:
                b.cyl([sx * 36 + px * sx, y + 1.1, 100 + pz], [1.9, 2.2, 1.9], WOOD[k])
    # the quay's timber edge, its piles, the jetties, steps down to the water
    hw, qz = HARBOUR
    for sx in (1.0, -1.0):
        for k in range(8):
            za = qz + 2.0 * k
            box(b, sx * (hw - 0.15), sx * (hw + 4.0), 2.0, 2.75, za, za + 1.9, WOOD[k % 3], studs=True)
        for k in range(4):
            b.cyl([sx * (hw + 0.6), (SEABED + 2.0) / 2.0, qz + 1.0 + 4.6 * k], [1.2, 2.0 - SEABED, 1.2], DARKWOOD)
        for k in range(7):
            xa = 4.0 + 2.6 * k
            box(b, sx * xa, sx * (xa + 2.5), 2.0, 2.75, qz - 4.0, qz + 0.15, WOOD[(k + 1) % 3], studs=True)
        for k in range(7):
            za = qz + 2.2 * k
            box(b, sx * 7.0, sx * 12.4, 1.0, 1.6, za, za + 2.1, WOOD[k % 3], studs=True)
        for pz in (qz + 1.0, qz + 7.6, qz + 14.4):
            for px in (7.5, 11.9):
                b.cyl([sx * px, (SEABED + 1.0) / 2.0, pz], [0.9, 1.0 - SEABED, 0.9], DARKWOOD)
                if pz > 105.0:
                    b.cyl([sx * px, 2.3, pz], [0.9, 1.4, 0.9], DARKWOOD)
        lampcap(isle, sx * 20.6, qz + 13.4, 2.75, "amber")
        lampcap(isle, sx * 15.0, qz - 5.0, 2.4, "coral")
        # nets on a rack, pots, crates
        for pz in (90.0, 94.0):
            b.cyl([sx * 25.0, 2.4 + 2.2, pz], [0.4, 4.4, 0.4], WOOD[1])
        box(b, sx * 24.8, sx * 25.2, 6.6, 6.9, 89.8, 94.2, WOOD[2])
        b.box([sx * 25.0, 4.9, 92.0], [0.1, 3.2, 3.6], "#8ad0c0", alpha=0.6, collide=False)
        for k, (px, pz) in enumerate(((22.8, 108.4), (24.8, 107.2), (23.4, 105.6))):
            b.cyl([sx * px, 2.4 + 0.7, pz], [1.7, 1.4, 1.7], ("#e8b070", "#d89a5a", "#c88a4a")[k])
    flight(b, "z", qz + 7.0, qz, -3.4, 3.4, -2.6, 2.4, WOOD[0], fill=SEABED, rise=0.8)
    # the traffic sign, and the crossing painted on the quay for the snails
    b.cyl([-13.4, 2.4 + 2.6, 89.6], [0.4, 5.2, 0.4], "#d8d0e0")
    slow = b.box([-13.4, 2.4 + 5.0, 89.86], [3.0, 3.0, 0.2], "#ffd23a", decal="toad_slow")
    slow["dw"] = 1


# =============================================================== the corners
PUFFS = [                                       # the puffballs on their terraces (east): x, z, how big
    (67.4, -87.0, 4.6), (70.6, -93.6, 3.4), (66.2, -99.0, 5.4), (71.0, -103.4, 3.8), (76.0, -84.0, 5.0),
    (80.0, -90.4, 3.6), (76.4, -96.6, 6.0), (80.6, -103.0, 4.4), (84.6, -80.0, 3.6), (75.4, -105.4, 3.0),
]
SPRINGS = [                                     # the springcaps (east): x, z, how hard they throw
    (69.6, -28.6, 47.0), (67.0, 40.4, 47.0), (31.0, 68.4, 48.0), (23.4, -76.0, 53.0), (13.4, 71.6, 47.0),
    (62.0, -84.0, 53.0), (9.4, 24.4, 45.0), (108.0, -74.0, 47.0),
]


def _mill(isle: Isle) -> None:
    """The spore mills up on their hills: a fat stalk of a tower, four great
    petals for sails, the stones and the sacks inside."""
    b = isle.b
    c = 1.5
    for sx in (1.0, -1.0):
        x, z = sx * MILL[0], MILL[1]
        y = MILL_Y
        area = around(x, z, 9.0, c)
        door = (min(x, x - sx * 12.0), max(x, x - sx * 12.0), z - 3.0, z + 3.0, y, y + 8.4)
        holes = [door, (x - 1.5, x + 1.5, z - 12.0, z, y + 3.4, y + 6.4), (x - 1.5, x + 1.5, z, z + 12.0, y + 10.4, y + 12.8)]
        base = raster(lambda px, pz: 6.0 <= reach(px, pz, x, z, 3.0) < 8.8, area, c)
        tower = raster(lambda px, pz: 6.0 <= reach(px, pz, x, z, 3.0) < 7.5, area, c)
        tube(b, area, c, base, [(y - 1.0, y + 1.6, STALK[2])], holes=[door])
        tube(b, area, c, tower, [(y + 1.6, y + 9.2, STALK[0]), (y + 9.2, y + 16.4, STALK[1])], holes=holes)
        disc(b, x, z, 6.0, y - 0.6, y + 0.1, WOOD[0], c=c, n=3.0)
        disc(b, x, z, 6.0, y + 9.2, y + 10.2, WOOD[1], c=c, n=3.0)
        for hy in (y + 3.0, y + 13.4):
            box(b, x - 1.5, x + 1.5, hy + 0.4 if hy < y + 5 else hy - 3.0, hy + 3.4 if hy < y + 5 else hy - 0.6,
                *((z - 6.8, z - 6.6) if hy < y + 5 else (z + 6.6, z + 6.8)), LAMP, material="glass", alpha=0.72)
        plate = y + 16.8
        drops = sum(RISERS[:len(profile(11.0)) - 1])
        cap(isle, x, z, 11.0, plate + RIM + drops, 7.5, "lime" if sx > 0 else "rose", c=1.5, warts=5, name="the mill")
        # inside: the millstones on their bed, the hopper over them, the sacks
        mx = x + sx * 2.6
        b.cyl([mx, y + 0.8, z], [5.4, 1.4, 5.4], ROOT[1])
        b.cyl([mx, y + 1.8, z], [4.6, 0.7, 4.6], "#b8aec8")
        b.cyl([mx, y + 8.2, z], [2.6, 2.0, 2.6], WOOD[1])
        for k, (px, pz) in enumerate(((3.6, 4.4), (4.1, -4.2), (1.0, 5.0))):
            box(b, x + sx * px - 1.0, x + sx * px + 1.0, y + 0.1, y + 1.9, z + pz - 0.9, z + pz + 0.9, "#ffe08a")
            box(b, x + sx * px - 0.6, x + sx * px + 0.6, y + 1.9, y + 2.5, z + pz - 0.5, z + pz + 0.5, "#f0c860")
        bulb(isle, x + sx * 2.8, y + 9.2, z + 2.8, 0.8, "#ffe08a")
        bulb(isle, x - sx * 2.8, y + 9.2, z - 2.8, 0.8, "#ffe08a")
        s = b.box([x - sx * 7.66, y + 9.4, z], [6.6, 1.1, 0.3], "#6a4230", r=[0.0, -sx * math.pi / 2.0, 0.0],
                  decal=sign_decal("NO SNEEZING", "#6a4230", "#ffe8a0", 6.0))
        s["dw"] = 1
        b.rig("toad_sails", x, y + 14.6, z + 8.4, r=9.4, seed=int(sx + 2))
        # sacks waiting outside, a hand cart, a fence along the drop
        for k, (px, pz) in enumerate(((-10.6, 5.4), (-10.0, -5.6), (-12.2, -4.4))):
            box(b, x + sx * px - 1.0, x + sx * px + 1.0, y, y + 1.7, z + pz - 0.8, z + pz + 0.8, ("#ffe08a", "#f0c860")[k % 2])


def _puffballs(isle: Isle) -> None:
    b = isle.b
    for k, (x, z, d) in enumerate(PUFFS):
        for sx in (1.0, -1.0):
            y = lowest(b, sx * x, z, d * 0.25)
            b.sphere([sx * x, y + d * 0.42, z], [d, d * 0.92, d], ("#fff6ea", "#f4e6da", "#fffaf2")[k % 3])
            b.cyl([sx * x, y + d * 0.88, z], [d * 0.26, 0.3, d * 0.26], "#b89a8a")
            b.rig("toad_puff", sx * x, y + d * 0.9, z, d=d, seed=k)


def _springs(isle: Isle) -> None:
    """The springcaps: step on one and it throws you."""
    b = isle.b
    marks = []
    for k, (x, z, v) in enumerate(SPRINGS):
        for sx in (1.0, -1.0):
            y = lowest(b, sx * x, z, 2.0)
            top = y + 1.7
            b.cyl([sx * x, y + 0.5, z], [2.6, 1.0, 2.6], CREAM)
            disc(b, sx * x, z, 3.0, y + 0.8, top, "#ffe23a", c=1.0)
            disc(b, sx * x, z, 3.4, y + 0.9, y + 1.3, "#ff8a2a", c=1.0, inner=2.6, studs=False)
            swirl = b.box([sx * x, top + 0.05, z], [4.4, 4.4, 0.06], "#ffe23a", r=[-math.pi / 2.0, 0.0, 0.0], collide=False,
                          alpha=-1.0, decal="toad_swirl")
            swirl["dw"] = 0
            marks.append([round(sx * x, 2), round(top, 2), round(z, 2), 2.9, v])
            b.rig("toad_spring", sx * x, top, z, seed=k)
    b.extra["springs"] = marks


def _log(isle: Isle) -> None:
    """The fallen log over the creek: hollow, lit inside, a way through and a
    way over, shelves of fungus up its side."""
    b = isle.b
    x, z0, z1, y = LOG
    n = 6
    L = (z1 - z0) / n
    for sx in (1.0, -1.0):
        X = sx * x
        for k in range(n):
            za, zb = z0 + k * L, z0 + (k + 1) * L
            col = BARK[k % 3]
            box(b, X - 4.6, X + 4.6, y - 1.8, y, za, zb, (PITH[1], PITH[0])[k % 2], studs=True)
            for side in (-1.0, 1.0):
                if k == 3 and side * sx < 0:               # a knot hole to look out of
                    box(b, X + side * 4.6, X + side * 6.4, y - 0.8, y + 2.6, za, zb, col)
                    box(b, X + side * 4.6, X + side * 6.4, y + 6.0, y + 8.2, za, zb, col)
                else:
                    box(b, X + side * 4.6, X + side * 6.4, y - 0.8, y + 8.2, za, zb, col)
                box(b, X + side * 2.8, X + side * 5.4, y + 8.2, y + 9.8, za, zb, BARK[(k + 1) % 3], studs=True)
                box(b, X + side * 6.4, X + side * 6.7, y + 0.6 + (k % 3) * 1.6, y + 1.5 + (k % 3) * 1.6, za + 0.6, zb - 0.4, BARK[1])
            box(b, X - 2.8, X + 2.8, y + 9.2, y + 10.8, za, zb, BARK[(k + 2) % 3], studs=True)
            if k % 2:
                box(b, X - 2.2, X + 1.2, y + 10.8, y + 11.0, za + 0.8, zb - 1.0, MOSS[k % 4], collide=False)
        # the sawn ends: rings of pale wood
        for ze, out in ((z0, -1.0), (z1, 1.0)):
            for xa, xb, ya, yb in ((-4.6, 4.6, y - 1.5, y - 0.3), (4.9, 6.1, y - 0.5, y + 7.9), (-6.1, -4.9, y - 0.5, y + 7.9),
                                   (3.1, 5.1, y + 8.5, y + 9.5), (-5.1, -3.1, y + 8.5, y + 9.5), (-2.5, 2.5, y + 9.5, y + 10.5)):
                box(b, X + xa, X + xb, ya, yb, ze, ze + out * 0.25, PITH[2])
        # up its side: shelves of fungus, each a step
        for k in range(8):
            t = y + 1.2 + 1.15 * k
            za = z1 - 1.6 - 3.0 * k
            col = LOOKS[COOL[k % 3] if sx > 0 else WARM[k % 3]]
            box(b, X - sx * 6.4, X - sx * 11.0, t - 0.6, t, za - 3.0, za, col["cap"][0], studs=True)
            box(b, X - sx * 6.4, X - sx * 10.2, t - 1.0, t - 0.6, za - 2.6, za - 0.4, col["lit"], material="neon")
        for k in range(3):
            bulb(isle, X, y + 9.2, z0 + 5.0 + 10.0 * k, 0.6, GLOWS[k])


GARDEN = (96.0, 97.0)                           # the shell nobody lives in


def _garden(isle: Isle) -> None:
    """The snail's garden: beds of seedling toadstools in rows, a scarecrow
    with a shell on its back -- and the shell that is for sale."""
    b = isle.b
    for sx in (1.0, -1.0):
        x, z = sx * GARDEN[0], GARDEN[1]
        y = 5.6
        pal = ("#b0a0c8", "#c8b8dc", "#a090bc", "#d8c8ea")
        shell(isle, x, z, 7.0, "z-", pal, ((7.0, 3.2), (7.6, 3.2), (6.8, 2.8), (5.6, 2.4), (4.0, 2.2), (2.2, 1.8)), (-sx, 0.0), y=y,
              skin="#c0b0b8")
        s = b.box([x - 4.6, y + 2.6, z - 10.6], [4.4, 2.6, 0.2], CREAM, r=[0.0, math.pi, 0.0],
                  decal=sign_decal("FOR SALE - ONE CAREFUL OWNER", CREAM, "#c8302a", 1.7))
        s["dw"] = 1
        b.cyl([x - 4.6, y + 1.2, z - 10.4], [0.4, 2.4, 0.4], WOOD[1])
        # the beds
        looks = COOL if sx > 0 else WARM
        for bed in range(3):
            zb = 76.0 + bed * 5.0
            xa, xb = sorted((sx * 82.0, sx * 98.0))
            low = min(floor(b, xa + (xb - xa) * i / 6.0, zb + dz) for i in range(7) for dz in (-1.2, 1.2))
            high = max(floor(b, xa + (xb - xa) * i / 6.0, zb + dz) for i in range(7) for dz in (-1.2, 1.2))
            box(b, xa, xb, low - 0.5, high + 0.5, zb - 1.3, zb + 1.3, "#8a5a5a", studs=True)
            for k in range(7):
                px = xa + 1.4 + k * 2.2
                h = 0.7 + 0.35 * bed + 0.2 * (k % 2)
                b.cyl([px, high + 0.5 + h * 0.4, zb], [0.4, h * 0.8, 0.4], CREAM)
                b.cyl([px, high + 0.5 + h * 0.9, zb], [1.2, h * 0.35, 1.2], LOOKS[looks[(bed + k) % 3]]["cap"][0])


# ========================================================== this and that
def _landings(isle: Isle) -> None:
    """Where each ship's crew comes ashore: a gate of two toadstools with the
    island's name hung between them, a post that says which way is which."""
    b = isle.b
    for sx in (1.0, -1.0):
        X = sx * 104.0
        looks = ("violet", "azure") if sx > 0 else ("coral", "amber")
        y = 3.2
        for k, z in enumerate((-8.6, 8.6)):
            g = lowest(b, X, z, 1.4)
            b.cyl([X, g + 0.5, z], [3.6, 1.0, 3.6], STALK[2])
            b.cyl([X, g + 7.5, z], [2.2, 15.0, 2.2], STALK[0])
            b.cyl([X, g + 10.4, z], [3.4, 0.5, 3.4], CREAM)
            L = LOOKS[looks[k]]
            disc(b, X, z, 4.4, g + 14.6, g + 15.0, L["plate"], c=1.0, studs=False)
            disc(b, X, z, 5.2, g + 15.0, g + 16.6, L["cap"][1], c=1.0)
            disc(b, X, z, 4.0, g + 16.6, g + 17.8, L["cap"][0], c=1.0)
            disc(b, X, z, 2.4, g + 17.8, g + 18.6, L["cap"][2], c=1.0)
            gills(isle, X, z, 1.4, 4.2, g + 14.6, 0.8, 14, L, w=0.3)
            y = g
        box(b, X - 0.5, X + 0.5, y + 12.6, y + 13.5, -7.6, 7.6, ROOT[1])
        for z in (-6.6, 6.6):
            box(b, X - 0.12, X + 0.12, y + 11.9, y + 12.6, z - 0.12, z + 0.12, THREAD)
        box(b, X - 0.25, X + 0.25, y + 7.9, y + 11.9, -7.4, 7.4, "#3a1c5a")
        for face, side in (("x+", 1.0), ("x-", -1.0)):
            letters(b, X + side * 0.25, y + 10.75, 0.0, "TOADSTOOL", 1.7, "#3a1c5a", "#ffe07a", facing=face, depth=0.12)
            letters(b, X + side * 0.25, y + 9.0, 0.0, "ATOLL", 1.7, "#3a1c5a", "#8affdc", facing=face, depth=0.12)
        for k in range(8):
            b.sphere([X, y + 7.75, -6.3 + 1.8 * k], [0.5, 0.5, 0.5], GLOWS[k % 4], material="neon", collide=False)
        # the finger post
        px, pz = sx * 97.0, -12.4
        g = lowest(b, px, pz, 0.4)
        b.cyl([px, g + 3.8, pz], [0.6, 7.6, 0.6], WOOD[1])
        b.cyl([px, g + 7.8, pz], [1.8, 0.5, 1.8], LOOKS[looks[0]]["cap"][0])
        for k, (text, lean) in enumerate((("TAVERN", 0.55), ("THE QUEEN", -0.1), ("SNAILS", -0.7), ("DOWN", 0.2))):
            s = b.box([px - sx * 1.5, g + 6.9 - k * 0.95, pz + 0.34 * (1 if k % 2 else -1)], [3.4, 0.75, 0.16], ("#ffe0a0", "#ffb8c8", "#b8f0d8", "#c8c0ff")[k],
                      r=[0.0, lean * sx, 0.0], collide=False, decal=sign_decal(text, ("#ffe0a0", "#ffb8c8", "#b8f0d8", "#c8c0ff")[k], "#3a1c2a", 4.5))
            s["dw"] = 1


def _tops(isle: Isle) -> None:
    """What people have put up on the caps: a flag and a glass on the north
    gates, tea on the south ones, and hung under the Bell a bell, under the
    Leaner a swing."""
    b = isle.b
    caps = {(e["name"], e["x"] > 0): e for e in CAPS}
    for east in (True, False):
        sx = 1.0 if east else -1.0
        gate, south, bell, leaner = (caps[(n, east)] for n in ("north gate", "south gate", "the Bell", "the Leaner"))
        # the north gate: a mast, a bench, a spyglass on its stand looking out to sea
        x, z, y = gate["x"], gate["z"], gate["top"]
        b.cyl([x + sx * 3.4, y + 6.0, z - 2.0], [0.5, 12.0, 0.5], WOOD[1])
        b.sphere([x + sx * 3.4, y + 12.2, z - 2.0], [0.9, 0.9, 0.9], GOLD, material="metal")
        b.rig("toad_flag", x + sx * 3.4, y + 11.6, z - 2.0, colour="#3a8cff" if east else "#ff4a3a", side=sx)
        box(b, x - 1.6, x + 1.6, y + 0.9, y + 1.2, z + 2.6, z + 3.8, WOOD[2])
        for dx in (-1.2, 1.2):
            box(b, x + dx - 0.2, x + dx + 0.2, y, y + 0.9, z + 2.8, z + 3.6, CREAM)
        b.cyl([x - sx * 3.4, y + 1.2, z + 1.0], [0.4, 2.4, 0.4], WOOD[1])
        b.cyl([x - sx * 3.4, y + 2.7, z + 1.0], [0.6, 2.6, 0.6], GOLD, material="metal", r=[0.0, 0.0, math.pi / 2.0 - 0.2], collide=False)
        # the south gate: a table laid for tea, on the high side away from its lobe
        x, z, y = south["x"] - sx * 1.0, south["z"] + 3.6, south["top"]
        y = lowest(b, x, z, 1.6, y + 0.1)
        table(isle, x, y, z, 1.9, "rose")
        for k in range(3):
            a = 2.4 + k * 1.1 + (0.0 if east else 0.6)
            px, pz = x + math.cos(a) * 3.0, z + math.sin(a) * 3.0
            stool(isle, px, lowest(b, px, pz, 0.6, y + 2.0), pz, "#ffe08a")
        b.rig("toad_folk", x, y, z, radius=24, seed=int(21 + sx), people=[
            b.at(x + math.cos(2.4 + (0.0 if east else 0.6)) * 3.0, lowest(b, x + math.cos(2.4 + (0.0 if east else 0.6)) * 3.0,
                                                                           z + math.sin(2.4 + (0.0 if east else 0.6)) * 3.0, 0.6, y + 0.1),
                 z + math.sin(2.4 + (0.0 if east else 0.6)) * 3.0) +
            [round(math.atan2(-math.cos(2.4 + (0.0 if east else 0.6)), -math.sin(2.4 + (0.0 if east else 0.6))), 3), "drinker"]])
        # under the Bell, its bell; under the Leaner, a swing
        bx, bz = bell["x"] + sx * 1.0, bell["z"] + 9.4
        b.rig("toad_bell", bx, bell["plate"] - 0.4, bz, seed=int(sx + 2))
        lx, lz = leaner["x"] - sx * 9.0, leaner["z"] - 1.0
        b.rig("toad_swing", lx, leaner["plate"] - 0.4, lz, drop=leaner["plate"] - 0.4 - floor(b, lx, lz, leaner["plate"] - 6.0) - 1.9, yaw=0.5 * sx)


def _front(isle: Isle) -> None:
    """The tavern's front: a striped awning over the door, its sign on a
    bracket, creepers up the stalk, boxes of seedlings at the windows, a
    terrace with a low wall."""
    b = isle.b
    x, z = TAVERN
    f0, f1, _ = FLOORS
    zf = z + TAVERN_OUT                               # the face of the stalk
    for k in range(9):
        xa = -5.4 + 1.2 * k
        col = ("#ff4f93", "#fff4e8")[k % 2]
        for s in range(3):
            box(b, xa, xa + 1.2, f0 + 9.0 - s * 0.42, f0 + 9.3 - s * 0.42, zf + s * 1.3, zf + (s + 1) * 1.3, col, studs=False)
    for side in (-1.0, 1.0):
        b.cyl([side * 5.2, f0 + 4.1, zf + 3.7], [0.35, 8.2, 0.35], WOOD[1])
    # the sign that hangs out
    box(b, 7.6, 7.9, f0 + 11.9, f0 + 12.2, zf - 0.4, zf + 4.2, DARKWOOD)
    for dz in (1.2, 3.6):
        box(b, 7.69, 7.81, f0 + 11.2, f0 + 11.9, zf + dz - 0.06, zf + dz + 0.06, IRON)
    s = b.box([7.75, f0 + 9.7, zf + 2.4], [3.0, 3.0, 0.3], "#3a1c4a", r=[0.0, math.pi / 2.0, 0.0], decal="toad_mug")
    s["dw"] = 1
    # creepers: stems up the stalk, a leaf or a small light at every joint
    rng = random.Random(7)
    for k, px in enumerate((-10.4, -7.0, 10.0, 12.0, -12.2)):
        py, lean = f0 + 1.2, 0.0
        zz = z + next(r for r in range(20, 0, -1) if reach(px, z + r - 0.5, x, z, 3.2) < TAVERN_OUT)
        top = f1 + 7.0 + 2.0 * (k % 3)
        while py < top:
            h = 1.5 + rng.random()
            box(b, px + lean - 0.14, px + lean + 0.14, py, min(top, py + h), zz, zz + 0.2, "#2ab87a", collide=False)
            side = 1.0 if rng.random() < 0.5 else -1.0
            if rng.random() < 0.34:
                b.box([px + lean + side * 0.34, py + h - 0.3, zz + 0.16], [0.44, 0.5, 0.32], GLOWS[k % 4], material="neon", collide=False)
            else:
                box(b, px + lean + side * 0.1, px + lean + side * 0.95, py + h - 0.5, py + h - 0.1, zz, zz + 0.16, "#52dc9a", collide=False)
            py += h
            step = 0.28 * (1.0 if rng.random() < 0.5 else -1.0)
            lean = max(-0.8, min(0.8, lean + step))
    for px in (-7.5, 7.5):
        box(b, px - 1.7, px + 1.7, f0 + 2.3, f0 + 2.9, zf - 1.0, zf + 0.5, WOOD[1])
        for q in range(4):
            b.cyl([px - 1.2 + 0.8 * q, f0 + 3.2, zf - 0.1], [0.2, 0.6, 0.2], CREAM, collide=False)
            b.cyl([px - 1.2 + 0.8 * q, f0 + 3.55, zf - 0.1], [0.66, 0.24, 0.66], LOOKS[(WARM + COOL)[q]]["cap"][0], collide=False)


def _hoards(isle: Isle) -> None:
    """Down in the Mycelium: heaps of old coin round the Queen's root, clumps
    of crystal at the feet of the walls, her heart in the root itself (a
    rig)."""
    b = isle.b
    rng = random.Random(11)
    for k, a in enumerate((0.5, 1.3, 2.5, 3.64, 4.44, 5.64)):
        x, z = math.cos(a) * 12.2, math.sin(a) * 11.4
        for r, h in ((2.4, 0.35), (1.7, 0.75), (0.9, 1.1)):
            b.cyl([x, UNDER + h / 2.0, z], [2 * r, h, 2 * r], ("#e8b030", "#ffc83a", "#ffd860")[int(h * 2) % 3], material="metal")
        for q in range(5):
            t = q * 1.26 + k
            b.box([x + math.cos(t) * (1.3 + 0.5 * (q % 2)), UNDER + 0.72 + 0.2 * (q % 2), z + math.sin(t) * 1.3], [0.5, 0.5, 0.5],
                  ("#ff5a8a", "#5affc8", "#7ab0ff", "#ffe27a", "#c87aff")[q], material="neon", collide=False, r=[0.6, t, 0.4])
    for x, z, s in ((-24.4, -6.0, 1.0), (25.0, 7.4, 0.9), (31.0, -6.0, 0.8), (57.0, 7.0, 1.0), (47.6, -25.0, 1.1), (35.0, -28.0, 0.9),
                    (29.0, 46.0, 1.2), (47.6, 42.4, 0.9), (64.8, 42.0, 1.0), (20.0, 29.8, 0.8), (-5.0, -47.0, 0.9), (5.2, 31.0, 0.8)):
        for sx in ((1.0, -1.0) if abs(x) > 6.0 else (1.0,)):
            col = GLOWS[int(abs(x) + abs(z)) % 4]
            for q in range(4):
                h = s * (3.4 - 0.7 * q) * rng.uniform(0.85, 1.15)
                px, pz = sx * x + (0.0, 0.9, -0.8, 0.3)[q] * s, z + (0.0, 0.5, 0.4, -0.9)[q] * s
                b.box([px, UNDER + h / 2.0 - 0.2, pz], [0.8 * s, h, 0.8 * s], col, material="neon", alpha=0.62, collide=False,
                      r=[(0.0, 0.28, 0.22, -0.3)[q], 0.5 + q, (0.0, -0.25, 0.3, 0.1)[q]])
    b.rig("toad_heart", 0.0, -12.3, 0.0, r=6.0)


# ================================================================ undergrowth
def _undergrowth(isle: Isle) -> None:
    """Small fry everywhere: clusters of toadstools, tufts of glowing grass,
    stones, reeds at the water, and tall shining toadstools for lamps along
    the paths."""
    b = isle.b
    rng = isle.rng
    taken = [(e["x"], e["z"], e["stalk"] * 1.9 + 1.0) for e in CAPS if e["x"] >= 0.0]
    taken += [(x, z, 4.6) for x, z, _ in SPRINGS] + [(x, z, d * 0.6 + 1.0) for x, z, d in PUFFS]
    taken += [(36.0, 100.0, 12.0), (GARDEN[0], GARDEN[1], 14.0), (90.0, 81.0, 11.0)]
    blocked = [(r[0] - 2.0, r[1] + 2.0, r[2] - 2.0, r[3] + 2.0) for r in MOUTHS] + \
              [(LOG[0] - 12.0, LOG[0] + 9.0, LOG[1] - 4.0, LOG[2] + 4.0), (-24.0, 24.0, 66.0, 120.0), (94.0, 110.0, -14.0, 14.0)]
    for _, x, z, R, top, st, _, _ in GREAT[:1]:
        for k in range(8):
            f = k / 7.0
            a = math.radians(46.0 - 120.0 * f)
            r = 25.0 + (R + 3.0 - 25.0) * f
            taken.append((x + math.cos(a) * r, z + math.sin(a) * r, 4.4))

    def free(x: float, z: float, pad: float) -> bool:
        if any(math.hypot(x - q[0], z - q[1]) < q[2] + pad for q in taken):
            return False
        if any(r[0] - pad < x < r[1] + pad and r[2] - pad < z < r[3] + pad for r in blocked):
            return False
        on, _ = _lobe(x, z)
        return not on

    made = 0
    for _ in range(900):
        if made >= 34:
            break
        x, z = rng.uniform(4.0, 112.0), rng.uniform(-112.0, 110.0)
        h, kind = land(x, z)
        if kind != "moss" or h < 1.0 or not free(x, z, 2.2) or min(_to_line(t, x, z) for t in TRAILS) < 6.0:
            continue
        made += 1
        taken.append((x, z, 3.4))
        n = rng.randint(3, 4)
        for k in range(n):
            a = k * math.tau / n + rng.uniform(-0.3, 0.3)
            d = 0.0 if k == 0 else rng.uniform(1.5, 2.6)
            tall = rng.uniform(2.6, 5.4) if k == 0 else rng.uniform(1.0, 2.4)
            wide = tall * rng.uniform(0.75, 1.05)
            for sx in (1.0, -1.0):
                looks = COOL + ("rose",) if sx > 0 else WARM + ("plum",)
                L = LOOKS[looks[(made + k) % 4]]
                px, pz = sx * (x + math.cos(a) * d), z + math.sin(a) * d
                y = lowest(b, px, pz, 0.4)
                b.cyl([px, y + tall * 0.4, pz], [wide * 0.28, tall * 0.8, wide * 0.28], STALK[k % 3])
                b.cyl([px, y + tall * 0.82, pz], [wide, tall * 0.2, wide], L["cap"][1])
                b.cyl([px, y + tall * 0.97, pz], [wide * 0.66, tall * 0.12, wide * 0.66], L["cap"][0])
                if k == 0:
                    b.cyl([px, y + tall * 0.71, pz], [wide * 0.8, 0.12, wide * 0.8], L["lit"], material="neon", collide=False)
                    for q in range(3):
                        t = q * 2.1 + made
                        b.box([px + math.cos(t) * wide * 0.2, y + tall * 1.04, pz + math.sin(t) * wide * 0.2],
                              [wide * 0.13, 0.1, wide * 0.13], L["spot"], collide=False)
    # tufts of grass that shine at the tips
    made = 0
    for _ in range(700):
        if made >= 54:
            break
        x, z = rng.uniform(4.0, 114.0), rng.uniform(-113.0, 112.0)
        h, kind = land(x, z)
        if kind not in ("moss", "sand") or h < 0.4 or not free(x, z, 0.6) or min(_to_line(t, x, z) for t in TRAILS) < 4.2:
            continue
        made += 1
        for sx in (1.0, -1.0):
            y = lowest(b, sx * x, z, 0.7)
            for k in range(3):
                a = k * 2.2 + made
                px, pz = sx * x + math.cos(a) * 0.5, z + math.sin(a) * 0.5
                tall = 1.3 + 0.55 * ((k + made) % 3)
                lean = [0.16 * math.sin(a), 0.0, -0.16 * math.cos(a)]
                b.box([px, y + tall / 2.0, pz], [0.26, tall, 0.26], "#2ab87a", r=lean, collide=False)
                if k < 2:
                    b.box([px + math.cos(a) * tall * 0.08, y + tall, pz + math.sin(a) * tall * 0.08], [0.34, 0.4, 0.34],
                          GLOWS[made % 4], material="neon", collide=False, r=lean)
    # stones
    made = 0
    for _ in range(300):
        if made >= 18:
            break
        x, z = rng.uniform(20.0, 113.0), rng.uniform(-113.0, 112.0)
        h, kind = land(x, z)
        if h < -2.0 or not free(x, z, 2.6) or min(_to_line(t, x, z) for t in TRAILS) < 6.4:
            continue
        made += 1
        taken.append((x, z, 2.4))
        s = rng.uniform(1.8, 3.6)
        for sx in (1.0, -1.0):
            y = lowest(b, sx * x, z, s * 0.4)
            b.box([sx * x, y + s * 0.3 - 0.2, z], [s, s * 0.6 + 0.4, s * 0.8], ("#a894cc", "#9884be", "#b8a6d8")[made % 3], studs=True)
            b.box([sx * (x + s * 0.2), y + s * 0.7, z - s * 0.1], [s * 0.5, s * 0.24, s * 0.45], "#c4b4e0")
            b.box([sx * (x - s * 0.2), y + s * 0.6 + 0.05, z + s * 0.15], [s * 0.4, 0.1, s * 0.3], MOSS[made % 4], collide=False)
    # the lamps along the paths
    for k, (x, z) in enumerate(((103.0, -21.6), (103.0, 21.6), (92.0, -22.6), (92.0, 22.6), (76.0, -22.6), (76.0, 22.6),
                                (61.0, -23.0), (61.0, 23.0), (60.6, -5.0), (60.6, 5.0), (74.6, -42.0), (64.6, -59.0), (44.0, -56.0),
                                (30.0, -64.0), (13.0, -66.0), (10.0, -52.6), (61.6, 28.4), (42.0, 53.6), (26.0, 53.4), (64.0, 72.0),
                                (76.0, 82.6), (86.0, 84.0), (76.0, -70.0), (82.0, -88.0), (24.0, -97.0), (44.0, -103.0))):
        for sx in (1.0, -1.0):
            y = lowest(b, sx * x, z, 0.5)
            lampcap(isle, sx * x, z, y, (COOL if sx > 0 else WARM)[k % 3])


def _ring(isle: Isle) -> None:
    """The fairy ring on its green before the tavern's door: thirteen little
    toadstools in a circle (they light one after another: a rig)."""
    b = isle.b
    for k in range(13):
        a = k * math.tau / 13.0
        x, z = math.cos(a) * 7.8, -60.0 + math.sin(a) * 7.8
        y = lowest(b, x, z, 0.5)
        b.cyl([x, y + 0.5, z], [0.6, 1.0, 0.6], CREAM)
        b.cyl([x, y + 1.15, z], [1.9, 0.5, 1.9], "#ff5b7a")
        b.cyl([x, y + 1.5, z], [1.2, 0.3, 1.2], "#ff86a0")
    disc(b, 0.0, -60.0, 3.0, 3.2, 3.32, "#ffe6f4", c=1.0, collide=False)


def _reef(isle: Isle) -> None:
    """The outer reef round the edge of the world, awash, corals and stray
    toadstools on it."""
    b = isle.b
    hx, hz = HALF
    rng = isle.rng
    m = b.margin
    rock = ("#8a78c8", "#7a6abc", "#9a88d4", "#6a8ac8")

    def lump(x: float, z: float, w: float, d: float, k: int) -> None:
        h = rng.choice((-1.8, -0.4, 0.6, 1.8, 3.4))
        b.box([x, (SEABED + h) / 2.0, z], [w, h - SEABED, d], rock[k % 4], studs=True)
        if h > 0.0:
            L = LOOKS[(WARM + COOL)[k % 6]]
            tall = rng.uniform(3.0, 8.0)
            b.cyl([x, h + tall * 0.4, z], [tall * 0.24, tall * 0.8, tall * 0.24], STALK[1])
            b.cyl([x, h + tall * 0.84, z], [tall * 1.1, tall * 0.2, tall * 1.1], L["cap"][1])
            b.cyl([x, h + tall, z], [tall * 0.7, tall * 0.14, tall * 0.7], L["cap"][0])
        elif h > -1.0:
            b.box([x + w * 0.2, h + 0.5, z - d * 0.2], [w * 0.2, 1.0, d * 0.16], ("#ff8ab0", "#5ae0d0", "#ffc05a")[k % 3])

    for k in range(18):
        z = -hz - m + 4.0 + (k + 0.5) * (2 * hz + 2 * m - 8.0) / 18.0
        for sgn in (-1.0, 1.0):
            lump(sgn * (hx + 6.0 + rng.uniform(-1.5, 1.5)), z, rng.uniform(5.0, 9.0), rng.uniform(7.0, 11.0), k + (sgn > 0))
    for k in range(24):
        x = -hx + (k + 0.5) * 2 * hx / 24.0
        for sgn in (-1.0, 1.0):
            lump(x, sgn * (hz + 6.0 + rng.uniform(-1.0, 1.5)), rng.uniform(7.0, 11.0), rng.uniform(5.0, 8.0), k + 2 * (sgn > 0))


def _giants(isle: Isle) -> None:
    """Out beyond the reef: other atolls, their toadstools bigger still,
    paler the further off they stand."""
    b = isle.b
    rng = isle.rng
    for k, (x, z, h, look) in enumerate(((-330.0, -210.0, 150.0, "plum"), (290.0, -300.0, 190.0, "azure"), (-120.0, -420.0, 130.0, "teal"),
                                         (420.0, -60.0, 140.0, "violet"), (-440.0, 90.0, 180.0, "rose"), (330.0, 260.0, 160.0, "teal"),
                                         (90.0, 400.0, 120.0, "amber"), (-250.0, 330.0, 170.0, "coral"), (120.0, -560.0, 220.0, "rose"),
                                         (-620.0, -250.0, 230.0, "azure"), (620.0, 330.0, 220.0, "plum"), (20.0, 640.0, 210.0, "violet"))):
        L = LOOKS[look]
        haze = min(0.80, 0.42 + math.hypot(x, z) / 1700.0)
        tone = lambda col: mix(col, SKY["horizon"], haze)                                     # noqa: E731
        R = h * rng.uniform(0.42, 0.56)
        b.cyl([x, h * 0.36 - 6.0, z], [h * 0.13, h * 0.72, h * 0.13], tone(STALK[1]), collide=False)
        b.cyl([x, h * 0.3, z], [h * 0.24, h * 0.02, h * 0.24], tone(CREAM), collide=False)
        for f, y0, y1, c in ((0.96, 0.68, 0.74, 1), (1.0, 0.74, 0.79, 0), (0.93, 0.79, 0.85, 2), (0.79, 0.85, 0.91, 0), (0.58, 0.91, 0.96, 2),
                             (0.32, 0.96, 1.0, 0)):
            b.cyl([x, h * (y0 + y1) / 2.0, z], [2 * R * f, h * (y1 - y0), 2 * R * f], tone(L["cap"][c]), collide=False)
        b.cyl([x, h * 0.675, z], [1.8 * R, h * 0.012, 1.8 * R], tone(L["lit"]), material="neon", collide=False)
        GIANTS.append((x, h * 0.67, z, R, tone(L["lit"])))
        for q in range(5):
            a = q * 1.26 + k
            b.box([x + math.cos(a) * R * 0.66, h * 0.912, z + math.sin(a) * R * 0.66], [R * 0.2, h * 0.02, R * 0.2], tone(CREAM), collide=False)
        # the islet it stands on, and a little one beside it
        for f, y1 in ((0.9, 0.4), (0.66, 3.0), (0.4, 7.0)):
            b.cyl([x, y1 / 2.0 - 2.0, z], [R * f, y1 + 4.0, R * f], tone("#6ac8a0"), collide=False)
        x2, z2, h2 = x + R * 0.8, z + R * 0.5, h * 0.4
        b.cyl([x2, h2 * 0.4 - 3.0, z2], [h2 * 0.14, h2 * 0.9, h2 * 0.14], tone(STALK[1]), collide=False)
        b.cyl([x2, h2 * 0.84, z2], [h2 * 1.0, h2 * 0.14, h2 * 1.0], tone(L["cap"][1]), collide=False)
        b.cyl([x2, h2 * 0.95, z2], [h2 * 0.7, h2 * 0.1, h2 * 0.7], tone(L["cap"][0]), collide=False)


# ============================================================== treasure
def _treasure(isle: Isle) -> None:
    b = isle.b
    for sgn in (1.0, -1.0):
        X = sgn
        for x, z, below, name in ((104.0, -27.0, 30.0, "the foot of the toadstool stair"), (78.0, -97.0, 30.0, "the puffball terraces"),
                                  (106.0, -86.0, 30.0, "behind the spore mill"), (52.0, -92.0, 30.0, "under the Bell"),
                                  (LOG[0], 48.0, 8.0, "inside the fallen log"), (84.0, 90.0, 30.0, "the snail's garden"),
                                  (70.0, 9.0, -10.0, "the bottom of the Breathing Hole"), (18.0, 9.0 * sgn - 2.0, -10.0, "the Root Hall"),
                                  (56.0, 92.0, 30.0, "the harbour sands"), (66.0, 34.0, 30.0, "the cushions by the creek")):
            isle.dig(X * x, floor(b, X * x, z, below), z, name)
        isle.loot(X * 88.0, GREAT[0][4], -42.0, "gem", "the north gate's top")
        isle.loot(X * 86.0, GREAT[1][4], 48.0, "bar", "the south gate's top")
        isle.loot(X * 46.0, GREAT[2][4], -76.0, "gem", "the Bell's top")
        isle.loot(X * 48.0, GREAT[3][4], 74.0, "bar", "the Leaner's top")
        isle.loot(X * 75.0, 5.0, 0.0, "bar", "the toadstool in the Hole")
        isle.loot(X * 41.0, -0.5, -11.0, "any", "a lily pad")
        isle.loot(X * 37.4, -0.5, 17.6, "any", "a lily pad")
        isle.loot(X * 38.0, UNDER, 37.0, "gem", "the Long Gallery")
        isle.loot(X * 41.0, UNDER, -16.0, "any", "under the Funnel")
        isle.loot(X * 95.4, MILL_Y + 0.1, -91.4, "bar", "the spore mill")
        isle.loot(X * 38.0, 3.2, 101.0, "any", "the shell on the quay")
        isle.loot(X * GARDEN[0], 6.4, GARDEN[1] + 2.0, "any", "the shell that is for sale")
        isle.loot(X * 9.0, STOREYS[0][1], 15.0, "any", "the Queen's first frill")
        isle.loot(X * 10.0, 1.6, 108.0, "any", "a jetty")
    isle.dig(0.0, floor(b, 0.0, -60.0, 10.0), -60.0, "the fairy ring")
    isle.loot(0.0, STOREYS[0][1], 0.0, "gem", "the Queen's pantry")
    isle.loot(0.0, CELLAR, TAVERN[1] - 2.0, "bar", "the tavern's cellar")
    isle.loot(3.4, FLOORS[1], TAVERN[1] - 1.0, "any", "the games room")
    isle.loot(0.0, FLOORS[2], TAVERN[1] - 9.4, "gem", "the snug")
    isle.loot(4.8, LOOKOUT[2], LOOKOUT[1] + 2.4, "any", "the harbour's lookout")


# ================================================================== life
THREADS = [                                     # the ways the light runs, down in the Mycelium (east), along the floor
    [(63.0, 5.0), (50.0, 4.0), (38.0, 3.4), (26.0, 4.6), (11.0, 7.0)],
    [(41.0, -28.0), (43.4, -16.0), (39.0, -6.0), (27.0, -3.6), (12.0, -5.0)],
    [(70.0, 12.0), (68.0, 26.0), (72.0, 33.0), (58.0, 39.0), (44.0, 41.6), (30.0, 34.4), (14.0, 38.0), (5.0, 36.0)],
    [(4.0, -52.0), (5.0, -40.0), (3.0, -28.0), (7.0, -13.0)],
    [(4.6, 52.0), (3.4, 40.0), (5.0, 28.0), (7.4, 12.0)],
]
GIANTS: List[Tuple[float, float, float, float, str]] = []


def _life(isle: Isle) -> None:
    """Everything that moves (static/js/worlds/plunder_bay/toadstool.js)."""
    b = isle.b
    rng = isle.rng

    def pts(points) -> list:
        return [b.at(*p) for p in points]

    # the island breathing
    for k, e in enumerate(CAPS):
        L = LOOKS[e["look"]]
        b.rig("toad_breath", e["x"], e["plate"], e["z"], R=e["R"], st=e["stalk"], top=e["top"], rim=e["rim"], cap=L["cap"][1],
              edge=L["cap"][2], lit=L["lit"], funnel=1 if e["name"] == "the Funnel" else 0, seed=k,
              lag=round(math.hypot(e["x"], e["z"]), 1))
    b.rig("toad_veil", 0.0, QUEEN_PLATE, 0.0, r0=20.4, r1=25.0, drop=13.2)
    b.rig("toad_spores", 0.0, 10.0, 0.0)
    b.rig("toad_plume", 0.0, 0.0, 0.0, at=[b.at(x, y, z) + [R, lit] for x, y, z, R, lit in GIANTS])
    for sx in (1.0, -1.0):
        b.rig("toad_lift", sx * FUNNEL[0], UNDER, FUNNEL[1], h=FUNNEL_TOP - UNDER)
    # the water: light on it, box jellyfish in it, frogs on the pads
    for k, (x, z, r) in enumerate(((44.0, 6.0, 12.0), (24.0, 38.0, 14.0), (20.0, -42.0, 12.0), (140.0, -70.0, 40.0), (140.0, 74.0, 40.0),
                                   (60.0, -128.0, 34.0), (0.0, 112.0, 14.0), (64.0, 124.0, 30.0))):
        for sx in ((1.0, -1.0) if x else (1.0,)):
            b.rig("toad_glints", sx * x, SEA_TOP + 0.06, z, r=r, n=12 + int(r / 5), seed=k + (sx > 0))
    for k, (x, z, r, n) in enumerate(((44.0, 9.0, 8.0, 4), (22.0, 41.0, 8.0, 4), (22.0, -44.0, 7.0, 3), (134.0, -56.0, 20.0, 6),
                                      (134.0, 62.0, 20.0, 6), (44.0, -126.0, 20.0, 5), (0.0, 108.0, 9.0, 3))):
        for sx in ((1.0, -1.0) if x else (1.0,)):
            b.rig("toad_jellies", sx * x, SEA_TOP - 0.7, z, r=r, n=n, seed=k * 2 + (sx > 0))
    hop = [((43.0, 13.0), (37.4, 17.6), (31.4, 21.6)), ((27.0, 28.0), (19.6, 32.4), (33.0, 34.0)), ((29.0, -33.4), (22.0, -37.0)),
           ((14.4, -36.0), (12.6, -43.0))]
    for sx in (1.0, -1.0):
        b.rig("toad_frogs", sx * 28.0, -0.5, 0.0, radius=56, frogs=[pts([(sx * x, -0.5, z) for x, z in way]) for way in hop])
    b.rig("toad_boats", 0.0, SEA_TOP, 106.0,
          at=[[b.at(x, 0, 0)[0], b.at(0, 0, z)[2], r] for x, z, r in ((-15.0, 104.0, 0.0), (15.4, 100.6, 0.0), (0.0, 110.0, 4.0), (-4.0, 116.0, 6.0))])
    # mist lying on the lagoon and over the low ground
    b.rig("toad_mist", 0.0, 0.2, 0.0, r=100.0, n=22)
    # out past the reef, the snails on the move
    b.rig("toad_caravan", 0.0, -1.9, 0.0, rx=218.0, rz=158.0, n=3, speed=1.1, at=-1.75)
    b.rig("toad_caravan", 0.0, -1.9, 0.0, rx=236.0, rz=172.0, n=2, speed=0.8, at=1.3)
    # the air: moths about the lamps, dew off the caps
    for k, (x, y, z, r, s) in enumerate(((66.0, 13.0, -50.0, 14.0, 1.0), (0.0, 26.0, -62.0, 18.0, 1.5), (52.0, 11.0, 60.0, 13.0, 0.9),
                                         (30.0, 30.0, 14.0, 26.0, 1.6), (94.0, 24.0, -78.0, 15.0, 1.1), (12.0, 20.0, 84.0, 16.0, 1.2))):
        for sx in ((1.0, -1.0) if x and s < 1.5 else (1.0,)):
            b.rig("toad_moths", sx * x, y, z, r=r, n=2, seed=k * 3 + (sx > 0), s=s)
    drops = []
    for e in CAPS:
        if e["name"] in ("the Funnel", "the mill"):
            continue
        for k in range(3):
            a = 0.7 + k * 2.1 + e["x"] * 0.05
            x, z = e["x"] + math.cos(a) * (e["R"] - 0.8), e["z"] + math.sin(a) * (e["R"] - 0.8)
            y = floor(b, x, z, e["plate"] - 6.0)
            drops.append(b.at(x, e["plate"] - DROOP - 0.1, z) + [round(max(SEA_TOP, y), 2)])
    for x, z in ((36.0, 40.0), (52.0, 34.0), (16.0, 5.0), (-16.0, -6.0), (-44.0, 40.0), (30.0, -2.0), (-30.0, 2.0)):
        drops.append(b.at(x, CEIL - 0.7, z) + [UNDER])
    b.rig("toad_dew", 0.0, 6.0, 0.0, radius=240, at=drops)
    # down in the Mycelium: light along the threads, tendrils
    for sx in (1.0, -1.0):
        ways = []
        for m, way in enumerate(THREADS):
            if m > 2 and sx < 0:
                continue
            line = [(sx * x, UNDER + 0.1, z) for x, z in way]
            ways.append(pts(line))
            for p, q in zip(line, line[1:]):
                rod(b, (p[0], UNDER + 0.03, p[2]), (q[0], UNDER + 0.03, q[2]), 0.34, THREAD)
        b.rig("toad_pulse", sx * 40.0, UNDER, 6.0, radius=110, ways=ways, seed=int(sx + 2))
        b.rig("toad_tendrils", sx * 50.0, UNDER, 6.0, radius=80, at=[b.at(sx * x, y, z) + [n, d] for x, y, z, n, d in (
            (24.6, UNDER, 5.6, 3.4, 1), (46.0, UNDER, -14.6, 4.0, 1), (33.6, UNDER, -18.0, 3.2, 1), (58.0, UNDER, 4.8, 3.0, 1),
            (77.0, UNDER, 5.8, 4.4, 1), (70.6, UNDER, -5.6, 3.6, 1), (34.0, CEIL - 0.6, 3.0, 2.6, -1), (52.0, CEIL - 0.6, -2.6, 2.4, -1),
            (60.0, CEIL - 0.6, 35.0, 2.8, -1), (40.0, CEIL - 0.6, 40.0, 2.6, -1), (48.0, UNDER, 45.0, 4.0, 1), (27.6, UNDER, 44.0, 3.4, 1))])
    # the fairy ring, the small door at the foot of the tavern, the shy one
    b.rig("toad_ring", 0.0, 3.2, -60.0, r=7.8, n=13)
    x, y, z = -7.6, FLOORS[0], TAVERN[1] + 17.0
    for dx, w, h, hy in ((-0.38, 0.14, 1.1, 0.55), (0.38, 0.14, 1.1, 0.55), (0.0, 0.92, 0.14, 1.12)):
        b.box([x + dx, y + hy, z + 0.06], [w, h, 0.14], DARKWOOD)
    b.box([x + 0.78, y + 0.72, z + 0.03], [0.34, 0.34, 0.08], LAMP, material="neon", collide=False)
    b.box([x + 0.32, y + 1.3, z - 0.1], [0.22, 0.5, 0.22], "#b06a5a")
    mat = b.box([x, y + 0.03, z + 0.62], [0.9, 0.6, 0.05], "#b87a4a", r=[-math.pi / 2.0, 0.0, 0.0], collide=False, decal="toad_mat")
    mat["dw"] = 0
    b.rig("toad_door", x, y, z + 0.08, yaw=0.0)
    hides = []
    for _ in range(4000):
        if len(hides) >= 54:
            break
        x, z = rng.uniform(-110.0, 110.0), rng.uniform(-110.0, 110.0)
        h, kind = land(x, z)
        if kind != "moss" or h < 1.6 or any(r[0] - 2 < x < r[1] + 2 and r[2] - 2 < z < r[3] + 2 for r in MOUTHS):
            continue
        y = floor(b, x, z, h + 3.0)
        if abs(y - h) > 0.7 or any(math.hypot(x - q[0], z - q[2]) < 9.0 for q in hides) or \
                any(abs(floor(b, x + dx, z + dz, h + 9.0) - y) > 0.9 for dx in (-1.6, 0.0, 1.6) for dz in (-1.6, 0.0, 1.6)):
            continue
        hides.append((x, y, z))
    hides += [(30.0, UNDER, 4.4), (-30.0, UNDER, 4.4), (4.6, UNDER, -36.0), (-4.6, UNDER, 34.0), (62.0, UNDER, 39.0), (-62.0, UNDER, 39.0)]
    b.rig("toad_shy", 0.0, 0.0, 0.0, spots=pts(hides))
    # the people
    tx, tz = TAVERN
    f0, f1, f2 = FLOORS
    seats = []
    for (px, pz, _), who in zip(TABLES, ((0, 1), (1, 2))):
        for k in who:
            a = k * math.tau / 3.0 + px
            seats.append(b.at(tx + px + math.cos(a) * 2.7, f0, tz + pz + math.sin(a) * 2.7) +
                         [round(math.atan2(-math.cos(a), -math.sin(a)), 3), "drinker"])
    seats.append(b.at(tx + 3.2, f0, tz - 5.6) + [3.14, "drinker"])
    b.rig("toad_folk", tx, f0, tz, radius=30, seed=1, people=[b.at(0.4, f0, tz - 10.4) + [0.0, "keeper"]] + seats)
    b.rig("toad_folk", tx, f1, tz - 7.0, radius=26, seed=4, people=[b.at(-5.8, f1, tz - 7.8) + [1.57, "punter"], b.at(5.8, f1, tz - 7.0) + [-1.57, "punter"],
                                                                   b.at(-1.6, f1, tz - 11.2) + [0.1, "punter"], b.at(2.0, f1, tz - 4.4) + [3.2, "punter"]])
    b.rig("toad_derby", tx, f1 + 2.38, tz - 7.6)
    y = floor(b, 7.6, -68.6, 8.0)
    box(b, 6.4, 8.8, y - 0.4, y + 1.0, -69.8, -67.4, WOOD[0], decal="planks")
    b.rig("toad_folk", 6.0, y, -66.0, radius=36, seed=7, music=1, people=[b.at(7.6, y + 1.0, -68.6) + [-0.4, "fiddler"],
                                                                         b.at(2.6, floor(b, 2.6, -65.4, 8.0), -65.4) + [0.5, "dancer"],
                                                                         b.at(-2.8, floor(b, -2.8, -65.8, 8.0), -65.8) + [2.0, "dancer"]])
    lx, lz, ly = LOOKOUT
    b.rig("toad_folk", lx, ly, lz, radius=30, seed=9, water=SEA_TOP,
          people=[b.at(2.2, ly, lz + 4.6) + [0.2, "lookout"], b.at(-9.7, 1.6, 109.8) + [0.0, "fisher"], b.at(9.7, 1.6, 109.8) + [0.3, "fisher"]])
    for sx in (1.0, -1.0):
        mx, mz = sx * MILL[0], MILL[1]
        b.rig("toad_stone", mx + sx * 2.6, MILL_Y + 2.15, mz)
        b.rig("toad_folk", mx, MILL_Y, mz, radius=22, seed=int(12 + sx), people=[b.at(mx - sx * 0.6, MILL_Y + 0.1, mz - 3.6) + [sx * 0.9, "miller"]])
        gy = floor(b, sx * 90.0, 73.4, 20.0)
        b.rig("toad_folk", sx * 90.0, gy, 73.4, radius=22, seed=int(15 + sx), people=[b.at(sx * 90.0, gy, 73.4) + [0.0, "gardener"]])


# ============================================================== the bloom
# What the rules need for the spore bloom: where cap gems grow, the caps a
# leap off is higher from, and the leaps the bots know -- from mark to mark,
# each flown here against everything solid on the island, so that a bot
# never leaps into the underside of a cap.  (Keep the numbers in step with
# app/game/worlds/area_rules/plunder_bay/toadstool.py.)
LIGHT = 0.34                                    # how hard gravity pulls in the bloom
LEAP = 34.0                                     # a jump's speed off the ground
PULL = 62.0
FALL = 37.0                                     # (a bot that drops further than 40 is fetched back)


def _marks(isle: Isle) -> List[Tuple[float, float, float, str]]:
    """Where there might be a mark to leap from and to (x, how high at most,
    z, what): "cap" up on a cap that can be walked to, "top" on one that
    cannot, "ground" anywhere else."""
    out: List[Tuple[float, float, float, str]] = []
    for e in CAPS:
        x, z, name = e["x"], e["z"], e["name"]
        what = "top" if name in ("the Queen", "the tavern", "the mill") else "cap"
        if name == "the Funnel":
            out += [(x + math.cos(a) * 11.8, 30.0, z + math.sin(a) * 11.8, what) for a in (0.4, 2.0, 3.6, 5.2)]
            continue
        out.append((x, e["top"] + 3.0, z, what))
        if e["R"] > 20.0:
            for k in range(8):
                a = (k + 0.5) * math.tau / 8.0
                out.append((x + math.cos(a) * e["R"] * 0.8, e["top"] + 3.0, z + math.sin(a) * e["R"] * 0.8, what))
    for x, z, below in ((0.0, 14.0, 26.0), (0.0, -14.0, 26.0), (0.0, 20.0, 16.0), (0.0, -20.0, 16.0), (0.0, 27.0, 8.0), (0.0, -26.0, 8.0),
                        (0.0, 89.0, 18.0), (0.0, -51.6, 8.0), (-2.0, 93.0, 8.0)):
        out.append((x, below, z, "ground"))
    for x, z in ((25.0, 17.0), (110.0, -15.0), (110.0, 15.0), (99.0, 0.0), (61.0, 0.0), (77.0, -18.6), (77.0, 18.6), (57.0, -34.0),
                 (56.0, 29.0), (61.0, -58.0), (30.0, -58.0), (12.0, -68.0), (22.0, -92.0), (64.0, -96.0), (84.0, -84.0), (70.0, -74.0),
                 (104.0, -62.0), (103.0, 34.0), (64.0, 66.0), (30.0, 57.0), (22.0, 78.0), (24.0, 104.0), (54.0, 100.0), (74.0, 90.0),
                 (102.0, 78.0), (75.0, 0.0)):
        out += [(sx * x, 30.0, z, "ground") for sx in (1.0, -1.0)]
    return out


def _leaps(isle: Isle) -> None:
    b = isle.b
    boxes = []
    index: Dict[Tuple[int, int], List[int]] = {}
    for part in b.parts[b.start:]:
        if not part.get("col") or part["p"][1] + part["s"][1] / 2.0 < 0.0:
            continue
        if "r" in part and (abs(part["r"][0]) > 1e-3 or abs(part["r"][2]) > 1e-3):
            continue
        k = {"cyl": 0.86, "sph": 0.78, "cone": 0.62}.get(part["t"], 1.0)
        ky = 0.78 if part["t"] == "sph" else 1.0
        (px, py, pz), (sx, sy, sz) = part["p"], part["s"]
        if "r" in part and int(round(part["r"][1] / (math.pi / 2.0))) % 2:
            sx, sz = sz, sx
        q = (px - b.ox - sx * k / 2.0, px - b.ox + sx * k / 2.0, py - sy * ky / 2.0, py + sy * ky / 2.0,
             pz - b.oz - sz * k / 2.0, pz - b.oz + sz * k / 2.0)
        boxes.append(q)
        if q[1] - q[0] > 100.0 and q[3] > 60.0:
            continue
        for i in range(int(q[0] // 8), int(q[1] // 8) + 1):
            for j in range(int(q[4] // 8), int(q[5] // 8) + 1):
                index.setdefault((i, j), []).append(len(boxes) - 1)

    def hit(x: float, y: float, z: float) -> bool:
        x0, x1, z0, z1, y1 = x - 1.4, x + 1.4, z - 1.1, z + 1.1, y + 5.6
        for i in range(int(x0 // 8), int(x1 // 8) + 1):
            for j in range(int(z0 // 8), int(z1 // 8) + 1):
                for n in index.get((i, j), ()):
                    q = boxes[n]
                    if q[1] > x0 and q[0] < x1 and q[5] > z0 and q[4] < z1 and q[3] > y + 0.05 and q[2] < y1:
                        return True
        return False

    def stand(x: float, z: float, below: float) -> Optional[Tuple[float, float, float]]:
        """Somewhere to stand at (x, z), or as near to it as there is room."""
        for r in (0.0, 1.2, 2.2, 3.4):
            for k in range(1 if r == 0.0 else 10):
                a = k * math.tau / 10.0
                px, pz = x + math.cos(a) * r, z + math.sin(a) * r
                y = max(floor(b, px + dx, pz + dz, below) for dx in (-1.2, 0.0, 1.2) for dz in (-0.9, 0.0, 0.9))
                if y > SEA_TOP + 0.5 and not hit(px, y + 0.1, pz):
                    return px, y, pz
        return None

    marks: List[Tuple[float, float, float, str]] = []
    for x, below, z, what in _marks(isle):
        at = stand(x, z, below)
        if at is not None and all(math.hypot(at[0] - m[0], at[2] - m[2]) > 6.0 or abs(at[1] - m[1]) > 6.0 for m in marks):
            marks.append((at[0], at[1], at[2], what))

    def flight_time(dy: float, g: float) -> float:
        root = LEAP * LEAP - 2.0 * g * dy
        return (LEAP + math.sqrt(root)) / g if root > 0.0 else 0.0

    def fly(a, c, g: float, fastest: float) -> float:
        """The seconds a leap from mark a to mark c takes, or 0 if there is
        none to be made."""
        d = math.hypot(c[0] - a[0], c[2] - a[2])
        if d < 9.0:
            return 0.0
        T = flight_time(c[1] - a[1] + 0.8, g)
        if T <= 0.0 or d / T > fastest:
            return 0.0
        n = int(T / 0.06)
        for k in range(2, n - 1):
            t = T * k / n
            f = t / T
            if hit(a[0] + (c[0] - a[0]) * f, a[1] + LEAP * t - 0.5 * g * t * t, a[2] + (c[2] - a[2]) * f):
                return 0.0
        return T

    light, drop = [], []
    for i, a in enumerate(marks):
        for j, c in enumerate(marks):
            if i == j or math.hypot(c[0] - a[0], c[2] - a[2]) > 66.0 or a[1] - c[1] > FALL:
                continue
            T = fly(a, c, PULL * LIGHT, 21.0)
            if T:
                light.append([i, j, round(T, 2)])
            if a[3] == "top" and a[1] - c[1] > 4.0:
                T = fly(a, c, PULL, 21.0)
                if T:
                    drop.append([i, j, round(T, 2)])
    gems = [[round(x, 2), round(y, 2), round(z, 2), 2 if what == "top" else 1] for x, y, z, what in marks if what in ("top", "cap")]
    b.extra["spores"] = {
        "marks": [[round(x, 2), round(y, 2), round(z, 2), {"ground": 0, "cap": 1, "top": 2}[what]] for x, y, z, what in marks],
        "light": light, "drop": drop, "gems": gems,
        "caps": [[round(e["x"], 2), round(e["z"], 2), e["R"], round(e["top"], 2), round(e["rim"], 2)] for e in CAPS],
    }


def _meta(isle: Isle) -> None:
    b = isle.b
    names = [(-SHIP_X, 0.0, "the Scarlet Queen"), (SHIP_X, 0.0, "the Blue Marlin"), (0.0, 0.0, "the Queen Cap"),
             (0.0, TAVERN[1], "the Tipsy Toadstool"), (0.0, LOOKOUT[1], "Snail Harbour"), (0.0, -58.0, "the fairy ring")]
    for sx in (1.0, -1.0):
        names += [(sx * 88.0, -42.0, "the north gate"), (sx * 86.0, 46.0, "the south gate"), (sx * 78.0, 0.0, "the Breathing Hole"),
                  (sx * MILL[0], MILL[1], "the spore mill"), (sx * 72.0, -94.0, "the puffballs"), (sx * 46.0, -76.0, "the Bell"),
                  (sx * 48.0, 74.0, "the Leaner"), (sx * LOG[0], 48.0, "the fallen log"), (sx * GARDEN[0], 92.0, "the snail's garden"),
                  (sx * FUNNEL[0], FUNNEL[1], "the Funnel")]
    for x, z, name in names:
        b.landmark(x, z, name)
    b.camera(150.0, 30.0, 46.0, 0.0, 16.0, -6.0)
    b.camera(0.0, 74.0, 176.0, 0.0, 8.0, -10.0)
    b.camera(60.0, 14.0, 30.0, 0.0, 22.0, 0.0)
    b.camera(114.0, 8.0, 4.0, 40.0, 16.0, 0.0)
    b.extra.update({"twist": "spores", "spores_every": [44.0, 56.0], "spores_for": 28.0, "warn": 6.5, "accent": "#ffd45a",
                    "twist_line": "the toadstools are breathing out"})
    lift = [[sx * FUNNEL[0], FUNNEL[1], SHAFT, UNDER, FUNNEL_TOP + 2.6] for sx in (1.0, -1.0)]
    b.extra["lifts"] = lift
    b.extra["hops"] = [[75.0, 5.0, 0.0], [-75.0, 5.0, 0.0]]
    dry = [[sx * 64.0 if sx > 0 else -92.0, 92.0 if sx > 0 else -64.0, -14.0, 14.0, 3.0] for sx in (1.0, -1.0)]
    dry += [list(STAIRWELL) + [3.8], list(rot(STAIRWELL)) + [3.8], list(NORTH_WAY) + [3.0], list(SOUTH_WELL) + [2.2], list(STUMP) + [4.6]]
    dry += [list(PIPE) + [30.0], list(mirror(PIPE)) + [30.0], [-96.0, 96.0, -60.0, 58.0, -5.0]]
    b.extra["dry"] = [[round(v, 2) for v in r] for r in dry]


def build(b: ArenaArea) -> None:
    rng = random.Random(0x70AD)
    isle = Isle(b, rng)
    CAPS.clear()
    SHADES.clear()
    GIANTS.clear()
    _TOPS.clear()
    _SEEN[0] = len(b.parts)
    for _, x, z, R, top, _, _, _ in GREAT:
        SHADES.extend([(x, z, R, top - 8.0), (-x, z, R, top - 8.0)])
    SHADES.extend([(0.0, 0.0, QUEEN_R, 26.0), (FUNNEL[0], FUNNEL[1], FUNNEL_R, 16.0), (-FUNNEL[0], FUNNEL[1], FUNNEL_R, 16.0),
                   (TAVERN[0], TAVERN[1], 26.0, 30.0)])
    _sea(isle)
    _ground(isle)
    _mycelium(isle)
    _ways(isle)
    _greats(isle)
    _sag(isle)
    _stair(isle)
    _funnels(isle)
    _queen(isle)
    _bridges(isle)
    _lilies(isle)
    _mill(isle)
    _tavern(isle)
    _harbour(isle)
    _puffballs(isle)
    _springs(isle)
    _log(isle)
    _garden(isle)
    _ring(isle)
    _landings(isle)
    _tops(isle)
    _front(isle)
    _hoards(isle)
    _undergrowth(isle)
    _reef(isle)
    _giants(isle)
    galleon(isle, "red", 0.0)
    galleon(isle, "blue", 0.0)
    _treasure(isle)
    _life(isle)
    _leaps(isle)
    _meta(isle)
