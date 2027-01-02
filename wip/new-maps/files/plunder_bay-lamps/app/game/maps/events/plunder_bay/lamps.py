"""Hundred Lamps Key: a wreckers' key at dead of night, under a moon and a
warm wind.  Nobody lives here but lightkeepers, and no two of them ever
agreed on what a lighthouse is: thirteen of them stand on it, and a hundred
lamps between them.  In the middle, in a ring canal where the plankton
glows, is what is left of the Pharos -- four terraces of old stone and on
top of them a colossal stone hand that still holds the fire, the idol's
altar at its wrist; inside it a hall with a floor of glass, and under the
glass the smugglers' lamp store, every shelf of it alight.

Layout (north is -z; the Scarlet Corsairs' ship off the west shore, the
Azure Buccaneers' off the east; y in brackets)::

    z -108   Barber's Pole  [ LENS HOUSE ][ FOGHORN CHAPEL ][ LENS HOUSE ]  Bumblebee    the bluff (20)
    z  -80  ==============  funicular |  the bridge of lanterns  | steps  ==============
             keepers' rows   ( the TEAPOT )   the lamp     ( the SAMOVAR )  keepers' rows   (14.4)
    z  -58   and the          on its table     market       on its table    and the
             Hundred Steps                                                  Hundred Steps   (8.8)
    z  -36   ----------------+  ~~~~~~~~ the glow canal ~~~~~~~~  +----------------
   SCARLET   the Snuffed Wick |~|  T H E   P H A R O S            |~|  the Snuffed Wick    BLUE
    QUEEN  = Lamp Street ===== gate  8.8 / 14.4 / 20 / 25.6 fire  gate ===== Lamp Street = MARLIN
    z   22   the oil works    |~~~~~~ the south door ~~~~~~|     the oil works      (3.2)
             the WINDMILL       the plaza, the tide pools        the CUCKOO
    z   56   the moth gardens  Shrimp Light  cave  Candle Light   the moth gardens   (3.2)
    z   90   the LEANING Light     the JONAH Light (a whale)      the UPSIDE-DOWN Light
    z  104   ~~~~~ wreckers' beach ~~~~ the surf ~~~~ wreckers' beach ~~~~~            (1.6)
    z  120        the west reef                       the east reef

The halves are mirror images as far as feet go; the lighthouses of a pair
are only the same size.  Five heights 5.6 apart, seven risers to a flight.
Ways across: the street and through the Pharos's hall; high, up the
Hundred Steps, through the lens houses and the chapel and over the bridge
to the third terrace, or across the giants' tea tables; low, along the
beach and through the whale; and under it all, down the cellar stairs of
the oil works, past the oil cisterns, through the lamp store and the
smugglers' grotto and out of the cave mouth among the tide pools.

It is really dark.  Every lamp says where it is, what colour it burns and
how far it carries, every room says how dark it is, and when the island is
built :class:`Night` paints each part of it with the light that falls
there, cutting big floors and walls into tiles wherever the light changes
across them (what they stand on and bump into stays in one piece, unseen).
Glows, beams, moths and flames are the client's
(static/js/worlds/plunder_bay/lamps.js).

The twist is the merchantman (``extra["twist"] = "merchantman"``,
app/game/worlds/area_rules/plunder_bay/lamps.py): the Prudence is sighted,
steering by the lights.  Nine of the lamps -- the ``lamp`` marks -- can be
lit in a crew's colour; the crew with the most of them brings her aground
on the reef off its own half, a hulk (a switchable solid) for a while, and
her cargo all over that half's beach.
"""
from __future__ import annotations

import math
import random
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ..kit import ArenaArea, carve, letters, sign_decal
from .common import SEA_TOP, SEABED, SHIP_X, Isle, galleon

Rect = Tuple[float, float, float, float]
RGB = Tuple[float, float, float]
Gap = Tuple[float, float, float, float]

HALF = (170.0, 128.0)
# (the light falls from high in the south, where the moon stands: the moon
# itself, big and low over the sea, is drawn by the client)
SKY = {"top": "#070d2c", "horizon": "#22397a", "sun": [0.24, 0.80, 0.55], "clouds": 0.05, "tint": "#24305c"}
AMBIENT = "#3a4c86"
GROUND = "#0c1d42"
FOG = 900.0

# ----------------------------------------------------------------- colours
# (by daylight: the night and the lamps do the rest)
STONE = ("#d6cfbe", "#cbc3b0", "#dfd8c9", "#c2baa8")        # the Pharos
STONE_DARK = ("#98917f", "#a29a87", "#8d8675")
PAVING = ("#bdb9b4", "#aeaaa5", "#c8c4be", "#a4a09b")       # the streets
SETT = ("#8f8c90", "#9b989c", "#848186")
TURF = ("#79a852", "#86b45c", "#6b9a48", "#91bd66")
SAND = ("#f0e0ac", "#e8d69e", "#f5e8bd")
WET_SAND = ("#c9b683", "#c0ac78")
CLIFF = ("#938f9e", "#85818f", "#a19cab", "#7a7686")
BRICK = ("#c0603f", "#b05338", "#cc6c48")
PLASTER = ("#f6eedc", "#eee2c8", "#f3e7da")
TIMBER = "#7a5233"
TIMBERS = ("#9a7048", "#8b633e", "#a67c52")
PLANKS = ("#bc9466", "#b08a5c", "#c8a072")
IRON = "#3a3c44"
BRASS = "#e2b040"
COPPER = "#d07a40"
VERDIGRIS = "#62ac94"
SLATE = ("#586684", "#4e5b77", "#637293")
TILE = ("#cc5c3e", "#bc5035", "#d86a4a")
THATCH = ("#d0b060", "#c4a250")
CREAM = "#f8eed6"
WHITE = "#f8f5ee"
RED = "#d6362e"
YELLOW = "#f6c52e"
BLACK = "#26252e"
GLASS = "#a8dcea"
WATER = "#0f3f6e"
SEA = "#2c5c94"
OIL = "#ffa826"
BONE = ("#f4ebd4", "#e9dfc6", "#faf3e2")
HEDGE = ("#3f7f3c", "#4a8c44", "#357034")

# ------------------------------------------------------------------ lamps
FLAME: RGB = (1.0, 0.74, 0.40)            # an oil flame: most of the island
CANDLE: RGB = (1.0, 0.62, 0.28)
GLOBE: RGB = (1.0, 0.89, 0.70)
AMBER: RGB = (1.0, 0.58, 0.18)
RUBY: RGB = (1.0, 0.22, 0.18)
EMERALD: RGB = (0.22, 1.0, 0.45)
SAPPHIRE: RGB = (0.32, 0.55, 1.0)
PLANKTON: RGB = (0.10, 0.95, 1.0)
VIOLET: RGB = (0.72, 0.36, 1.0)
ROSE: RGB = (1.0, 0.42, 0.62)
# what a lamp's glass looks like lit (what shines is drawn a quarter brighter
# than it is painted), and what colour of light it gives (the letter is which
# glow the client draws on it)
GLOWS = {"g": ("#dcae68", FLAME), "a": ("#dc8c30", AMBER), "w": ("#d8caa8", GLOBE), "r": ("#d8402e", RUBY),
         "n": ("#48d080", EMERALD), "b": ("#5a8ce0", SAPPHIRE), "c": ("#50ccd8", PLANKTON),
         "v": ("#a468dc", VIOLET), "p": ("#d8789c", ROSE)}
RAINBOW = "ragncbvp"

# ------------------------------------------------------------------ layout
L0, L1, L2, L3, L4, L5 = 1.6, 3.2, 8.8, 14.4, 20.0, 25.6
RISE = 0.8
UNDER = -14.4                               # the lamp store's floor (and the cisterns')
GROTTO = -11.2                              # the smugglers' grotto's
CROWN = SEABED                              # the underside of the island: the roof of what is under it
VAULT = -4.0                                # the ceiling down there

T1: Rect = (-42.0, 42.0, -48.0, 26.0)       # the Pharos, terrace by terrace
T2: Rect = (-33.0, 33.0, -46.0, 15.0)
T3: Rect = (-25.0, 25.0, -40.0, 4.0)
T4: Rect = (-17.0, 17.0, -33.0, -7.0)
HALL: Rect = (-30.0, 30.0, -38.0, 8.0)
NAVE: Rect = (-14.0, 14.0, -30.0, 2.0)      # under the third terrace: half as high again
AISLE_Y, NAVE_Y = 13.0, 18.6                # the hall's ceilings
GLASS_FLOOR: Rect = (-7.0, 7.0, -21.0, -7.0)
WELL: Rect = (-24.0, 24.0, -38.0, -32.0)    # the stairs down to the lamp store
GATE = (-9.0, 1.0)                          # the gates, west and east (z)
DOOR = (-6.0, 6.0)                          # the south door (x)
MOAT = (42.0, 49.0, -55.0, 33.0)            # the glow canal: x of its east arm, z of its ends
MOAT_BED = 1.2
MOAT_TOP = 2.6

STORE: Rect = (-28.0, 28.0, -31.0, 12.0)    # the lamp store
CISTERN: Rect = (32.0, 64.0, -14.0, 14.0)   # an oil cistern (east; its twin west)
LOBBY: Rect = (66.0, 74.0, 2.0, 14.0)       # beside it, the foot of the cellar stairs
CELLAR: Rect = (66.0, 74.0, 14.0, 40.4)     # the stairs up into the oil works
PASSAGE: Rect = (-5.0, 5.0, 12.0, 34.0)
DEN: Rect = (-16.0, 16.0, 34.0, 56.0)       # the smugglers' grotto
MOUTH: Rect = (-5.0, 5.0, 56.0, 72.0)       # the cave mouth's stairs

BLUFF: Rect = (-104.0, 104.0, -108.0, -80.0)
ROW3: Rect = (60.0, 106.0, -80.0, -58.0)
ROW2: Rect = (60.0, 108.0, -58.0, -36.0)
STEPS_X = (78.0, 86.0)                      # the Hundred Steps
TABLE: Rect = (24.0, 48.0, -72.0, -52.0)
WORKS: Rect = (64.0, 100.0, 22.0, 50.0)     # the oil works
KNOLL: Rect = (42.0, 61.0, 36.0, 58.0)      # the windmill's (and the cuckoo's)
KNOLL_X, KNOLL_Y = 51.5, 6.8
CHAPEL: Rect = (-13.0, 13.0, -107.0, -86.0)
LENS: Rect = (20.0, 62.0, -106.0, -89.0)
TAVERN: Rect = (56.0, 76.0, -35.8, -13.0)
WHALE_Z = 90.0
TOWER = (93.0, -96.0)                       # the Barber's Pole's (and the Bumblebee's)
CORNER = (91.0, 90.0)                       # the Leaning Light's (and the Upside-Down Light's)

# the nine Great Lamps: where a hand lights each (x, y, z), its name
GREAT = [(0.0, L5, -18.0, "the Pharos"), (0.0, L4, -98.4, "the Foghorn Chapel"), (0.0, L0, WHALE_Z, "the Jonah Light"),
         (-88.0, L4, -84.5, "the Barber's Pole"), (88.0, L4, -84.5, "the Bumblebee"),
         (-36.0, L3, -55.0, "the Teapot"), (36.0, L3, -55.0, "the Samovar"),
         (-KNOLL_X, KNOLL_Y, 53.4, "the Windmill"), (KNOLL_X, KNOLL_Y, 53.4, "the Cuckoo")]
# ... and where its stand is, from there
STANDS = [(0.0, -3.4), (0.0, -3.0), (0.0, -3.0), (0.0, -3.0), (0.0, -3.0), (0.0, -3.0), (0.0, -3.0), (0.0, -2.8), (0.0, -2.8)]


def mirror(r: Rect) -> Rect:
    return (-r[1], -r[0], r[2], r[3])


def grow(r: Rect, by: float) -> Rect:
    return (r[0] - by, r[1] + by, r[2] - by, r[3] + by)


# =================================================================== the night
def _rgb(hex_colour: str) -> RGB:
    n = int(hex_colour[1:], 16)
    return ((n >> 16) & 255) / 255.0, ((n >> 8) & 255) / 255.0, (n & 255) / 255.0


def _hex(r: float, g: float, b: float) -> str:
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(v * 255.0 + 0.5))) for v in (r, g, b))


def _noise(x: float, y: float, z: float) -> float:
    """The same number for the same place, 0..1."""
    v = math.sin(x * 12.9898 + z * 78.233 + y * 37.719) * 43758.5453
    return v - math.floor(v)


FACES = {"x+": (0, 1), "x-": (0, -1), "y+": (1, 1), "y-": (1, -1), "z+": (2, 1), "z-": (2, -1)}


class Night:
    """The dark, and every light in it.

    Lights are ``(x, y, z, colour, power, reach)``; a light in a ``room``
    (a box with its own darkness) stays in it, and one out of doors stays
    out, unless it is by a door (``spill``).  :meth:`bake` goes over
    everything the island is built of once it is all there: each part is
    painted with the light that falls on it, and a big floor or wall is cut
    into tiles (on even units, so the studs still line up) where the light
    changes across it.  A part that is cut stays whole as what a body
    stands on and bumps into: one unseen box a hair inside its tiles."""

    OUT: RGB = (0.35, 0.44, 0.76)           # moonlight and starlight
    CELL = 12.0
    SMALL = 5.2                             # tiles are cut no finer than this
    EDGE = 0.24                             # ... and only where the light changes this much

    def __init__(self) -> None:
        self.lights: List[Tuple[float, float, float, RGB, float, float, bool]] = []
        self.rooms: List[Tuple[Rect, float, float, RGB]] = []
        self.halos: List[List[Any]] = []
        self.moths: List[List[float]] = []
        self.fires: List[List[float]] = []
        self.pools: List[Tuple[float, float, float, str, float]] = []
        self.lamps = 0                      # how many lamps there are to count
        self.unseen = 0

    def light(self, x: float, y: float, z: float, colour: RGB, power: float = 3.2, reach: float = 17.0,
              spill: bool = False) -> None:
        self.lights.append((x, y, z, colour, power, reach, spill))

    def room(self, r: Rect, y0: float, y1: float, dark: RGB = (0.34, 0.30, 0.34)) -> None:
        self.rooms.append((r, y0, y1, dark))

    # -------------------------------------------------------------- the light
    def room_of(self, x: float, y: float, z: float) -> int:
        for k, (r, y0, y1, _) in enumerate(self.rooms):
            if r[0] - 0.05 <= x <= r[1] + 0.05 and r[2] - 0.05 <= z <= r[3] + 0.05 and y0 - 0.05 <= y <= y1 + 0.05:
                return k
        return -1

    def _index(self) -> None:
        self.grid: Dict[Tuple[int, int, int], list] = {}
        for x, y, z, colour, power, reach, spill in self.lights:
            home = self.room_of(x, y, z)
            where = [home]
            if spill:
                where = [-1] + [k for k, (r, y0, y1, _) in enumerate(self.rooms)
                                if r[0] - reach < x < r[1] + reach and r[2] - reach < z < r[3] + reach
                                and y0 - reach < y < y1 + reach]
            entry = (x, y, z, colour[0] * power, colour[1] * power, colour[2] * power, reach, reach * reach)
            for cx in range(int(math.floor((x - reach) / self.CELL)), int(math.floor((x + reach) / self.CELL)) + 1):
                for cz in range(int(math.floor((z - reach) / self.CELL)), int(math.floor((z + reach) / self.CELL)) + 1):
                    for room in where:
                        self.grid.setdefault((room, cx, cz), []).append(entry)

    def at(self, x: float, y: float, z: float, room: int, face: Optional[Tuple[int, int]] = None) -> RGB:
        """The light at a point -- on a surface facing ``face``, if it has one."""
        r, g, b = self.OUT if room < 0 else self.rooms[room][3]
        for lx, ly, lz, lr, lg, lb, reach, reach2 in self.grid.get(
                (room, int(math.floor(x / self.CELL)), int(math.floor(z / self.CELL))), ()):
            d3 = (lx - x, ly - y, lz - z)
            d2 = d3[0] * d3[0] + d3[1] * d3[1] + d3[2] * d3[2]
            if d2 >= reach2:
                continue
            d = math.sqrt(d2)
            k = 1.0 - d / reach
            k *= k
            if face is not None:            # a surface takes the light from the side it faces
                k *= 0.22 + 0.78 * max(0.0, d3[face[0]] * face[1] / (d + 0.01))
            r += lr * k
            g += lg * k
            b += lb * k
        return r, g, b

    # --------------------------------------------------------------- the paint
    def bake(self, b: ArenaArea, ground: "Ground") -> None:
        ground.sync()
        self._index()
        out: List[Dict[str, Any]] = []
        for part in b.parts[b.start:]:
            self._part(part, b.ox, b.oz, out)
        self._pools(b, ground, out)
        b.parts[b.start:] = out

    def tint(self, x: float, y: float, z: float) -> List[float]:
        """The light somewhere, for the client to paint what moves there."""
        light = self.at(x, y, z, self.room_of(x, y, z))
        m = max(light)
        return [round(v * (1.0 - math.exp(-1.25 * m)) / m, 2) for v in light]

    @staticmethod
    def _shade(c: RGB, light: RGB, k: float = 1.0) -> str:
        """``c`` in that light: however bright it gets under a lamp, it keeps
        the lamp's own colour rather than burning out to yellow."""
        m = max(light)
        k *= (1.0 - math.exp(-1.25 * m)) / m if m > 1e-6 else 0.0
        return _hex(c[0] * light[0] * k, c[1] * light[1] * k, c[2] * light[2] * k)

    def _part(self, part: Dict[str, Any], ox: float, oz: float, out: List[Dict[str, Any]]) -> None:
        mix = part.pop("_mix", None)
        cell = part.pop("_cell", 0.0)
        facing = part.pop("_face", None)
        if part.pop("_raw", None) or part.get("m") == "neon" or part.get("a", 1.0) < 0.999:
            out.append(part)
            return
        x, y, z = part["p"][0] - ox, part["p"][1], part["p"][2] - oz
        w, h, d = part["s"]
        base = _rgb(part["c"])
        face = FACES[facing] if facing else ((1, 1) if h <= 2.6 and min(w, d) > 1.6 and part["t"] == "box"
                                             and "r" not in part else None)
        half = (w / 2.0, h / 2.0, d / 2.0)
        if part["t"] != "box" or "r" in part or part.get("dec") or max(w, h, d) <= self.SMALL and not mix:
            at = [x, y, z]
            if face is not None:
                at[face[0]] += face[1] * (half[face[0]] + 0.2)
            part["c"] = self._shade(base, self.at(at[0], at[1], at[2], self.room_of(*at), face))
            out.append(part)
            return
        lo = [x - half[0], y - half[1], z - half[2]]
        hi = [x + half[0], y + half[1], z + half[2]]
        if face is not None:
            axes = tuple(k for k in range(3) if k != face[0])
        else:
            axes = (0, 1) if w >= d else (2, 1)
        palette = [_rgb(c) for c in mix] if mix else [base]
        tiles: List[Dict[str, Any]] = []
        self._cut(part, lo, hi, axes, face, palette, cell, ox, oz, tiles)
        if len(tiles) > 1 and part.get("col"):
            for tile in tiles:
                tile.pop("col", None)
            self.unseen += 1
            inset = 0.01 + 0.002 * (self.unseen % 10)
            out.append({"t": "box", "p": list(part["p"]), "s": [round(v - inset, 3) for v in part["s"]],
                        "c": "#101830", "col": 1, "a": 0.0})
        out.extend(tiles)

    def _cut(self, part: Dict[str, Any], lo: List[float], hi: List[float], axes: Tuple[int, int],
             face: Optional[Tuple[int, int]], palette: List[RGB], cell: float, ox: float, oz: float,
             out: List[Dict[str, Any]]) -> None:
        a, c = axes
        la, lc = hi[a] - lo[a], hi[c] - lo[c]
        at = [(lo[k] + hi[k]) / 2.0 for k in range(3)]
        if face is not None:
            at[face[0]] = (hi if face[1] > 0 else lo)[face[0]] + face[1] * 0.2
        room = self.room_of(at[0], at[1], at[2])
        mid = self.at(at[0], at[1], at[2], room, face)
        longer = max(la, lc)
        if longer > self.SMALL:
            split = cell and longer > cell * 1.5
            if not split:
                bright = (mid[0] * 2.0 + mid[1] * 3.0 + mid[2]) / 6.0
                for fa, fc in ((0.12, 0.12), (0.88, 0.12), (0.12, 0.88), (0.88, 0.88)):
                    q = list(at)
                    q[a], q[c] = lo[a] + la * fa, lo[c] + lc * fc
                    s = self.at(q[0], q[1], q[2], room, face)
                    if abs((s[0] * 2.0 + s[1] * 3.0 + s[2]) / 6.0 - bright) > self.EDGE * (0.6 + min(1.4, bright)):
                        split = True
                        break
            if split:
                k = a if la >= lc else c
                size = hi[k] - lo[k]
                first = max(2.0, round(size / 4.0) * 2.0)
                if size - first >= 1.0:
                    m = lo[k] + first
                    lo2, hi1 = list(lo), list(hi)
                    lo2[k] = hi1[k] = m
                    self._cut(part, lo, hi1, axes, face, palette, cell, ox, oz, out)
                    self._cut(part, lo2, hi, axes, face, palette, cell, ox, oz, out)
                    return
        roll = _noise(at[0], at[1], at[2])
        colour = palette[int(roll * len(palette)) % len(palette)]
        tile = dict(part)
        tile["p"] = [round((lo[0] + hi[0]) / 2.0 + ox, 3), round((lo[1] + hi[1]) / 2.0, 3), round((lo[2] + hi[2]) / 2.0 + oz, 3)]
        tile["s"] = [round(hi[k] - lo[k], 3) for k in range(3)]
        tile["c"] = self._shade(colour, mid, 0.97 + 0.06 * _noise(at[2], at[0], 3.1))
        out.append(tile)

    def _pools(self, b: ArenaArea, ground: "Ground", out: List[Dict[str, Any]]) -> None:
        """The pool of light under each lamp: a soft round glow lying on the
        floor (nothing but a decal), as wide as the floor is level there."""
        ring = [(math.cos(k * math.tau / 12.0), math.sin(k * math.tau / 12.0)) for k in range(12)]
        for x, y, z, glow, size in self.pools:
            tops = sorted(ground.top(x + 2.4 * c, z + 2.4 * s, y - 0.4) for c, s in ring)
            level = tops[len(tops) // 2]
            if y - level > 16.0:
                continue
            for k in (1.0, 0.8, 0.62, 0.46):
                r = size * k
                if all(ground.top(x + r * 0.4 * f * c, z + r * 0.4 * f * s, y - 0.4) > level - 0.12
                       for c, s in ring for f in (0.55, 1.0)):
                    out.append({"t": "box", "p": [round(x + b.ox, 2), round(level + 0.07, 3), round(z + b.oz, 2)],
                                "s": [round(r, 2), round(r, 2), 0.02], "c": "#ffffff", "r": [-1.5708, 0.0, 0.0],
                                "m": "neon", "a": -1.0, "dec": "hl_pool_" + glow})
                    break


class Ground:
    """What is underfoot anywhere on the key, however high or deep: the
    solids so far, filed by where they are."""

    CELL = 8.0

    def __init__(self, b: ArenaArea):
        self.b = b
        self.n = b.start
        self.grid: Dict[Tuple[int, int], List[Tuple[float, float, float, float, float]]] = {}

    def sync(self) -> None:
        parts = self.b.parts
        while self.n < len(parts):
            part = parts[self.n]
            self.n += 1
            if not part.get("col") or "r" in part and any(abs(v) > 1e-3 for v in part["r"]):
                continue
            k = {"cyl": 0.86, "sph": 0.78, "cone": 0.62}.get(part["t"], 1.0)
            x, z = part["p"][0] - self.b.ox, part["p"][2] - self.b.oz
            hw, hd = part["s"][0] * k / 2.0, part["s"][2] * k / 2.0
            top = part["p"][1] + part["s"][1] * (k if part["t"] == "sph" else 1.0) / 2.0
            entry = (x - hw, x + hw, z - hd, z + hd, top)
            for cx in range(int(math.floor((x - hw) / self.CELL)), int(math.floor((x + hw) / self.CELL)) + 1):
                for cz in range(int(math.floor((z - hd) / self.CELL)), int(math.floor((z + hd) / self.CELL)) + 1):
                    self.grid.setdefault((cx, cz), []).append(entry)

    def top(self, x: float, z: float, below: float = 80.0) -> float:
        """The highest solid top under (x, z) at or below ``below``."""
        self.sync()
        best = -60.0
        for x0, x1, z0, z1, top in self.grid.get((int(math.floor(x / self.CELL)), int(math.floor(z / self.CELL))), ()):
            if best < top <= below and x0 <= x <= x1 and z0 <= z <= z1:
                best = top
        return best


# ================================================================== the hand
class Put:
    """Building in one half of the key: x counts outward from the middle
    (``sx`` +1 for the east, -1 for the west), so what is written once
    stands on both sides."""

    def __init__(self, isle: Isle, night: Night, ground: Ground, sx: float = 1.0):
        self.isle, self.b, self.n, self.g, self.sx = isle, isle.b, night, ground, sx

    def face(self, face: str) -> str:
        if self.sx < 0 and face and face[0] == "x":
            return "x-" if face == "x+" else "x+"
        return face

    def top(self, x: float, z: float, below: float = 80.0) -> float:
        return self.g.top(self.sx * x, z, below)

    def _tag(self, part: Dict[str, Any], mix: Sequence[str], cell: float, raw: bool, dw: bool, face: str) -> Dict[str, Any]:
        if mix:
            part["_mix"] = tuple(mix)
        if cell:
            part["_cell"] = cell
        if raw:
            part["_raw"] = True
        if dw:
            part["dw"] = 1
        if face:
            part["_face"] = self.face(face)
        return part

    def box(self, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, colour: str,
            mix: Sequence[str] = (), cell: float = 0.0, raw: bool = False, dw: bool = False, face: str = "",
            **kw) -> Dict[str, Any]:
        xa, xb = sorted((self.sx * x0, self.sx * x1))
        part = self.b.box([(xa + xb) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0], [xb - xa, abs(y1 - y0), abs(z1 - z0)],
                          colour, **kw)
        return self._tag(part, mix, cell, raw, dw, face)

    def slab(self, r: Rect, top: float, thick: float, colour: str, **kw) -> Dict[str, Any]:
        return self.box(r[0], r[1], top - thick, top, r[2], r[3], colour, **kw)

    def round(self, kind: str, x: float, y0: float, y1: float, z: float, d: float, colour: str, raw: bool = False,
              dw: bool = False, depth: float = 0.0, face: str = "", **kw) -> Dict[str, Any]:
        """Something upright and round (or any of the sculpted shapes)."""
        part = self.b.add(kind, [self.sx * x, (y0 + y1) / 2.0, z], [d, y1 - y0, depth or d], colour, **kw)
        return self._tag(part, (), 0.0, raw, dw, face)

    def cyl(self, x: float, y0: float, y1: float, z: float, d: float, colour: str, **kw) -> Dict[str, Any]:
        return self.round("cyl", x, y0, y1, z, d, colour, **kw)

    def bar(self, a: Sequence[float], c: Sequence[float], w: float, colour: str, kind: str = "box", **kw) -> Dict[str, Any]:
        """A rope, a rod or a strut from a to c (never solid)."""
        ax, cx = self.sx * a[0], self.sx * c[0]
        vx, vy, vz = cx - ax, c[1] - a[1], c[2] - a[2]
        n = math.sqrt(vx * vx + vy * vy + vz * vz)
        return self.b.add(kind, [(ax + cx) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0], [w, n, w], colour,
                          collide=False, r=[math.acos(max(-1.0, min(1.0, vy / n))), math.atan2(vx, vz), 0.0], **kw)

    def flight(self, axis: str, near: float, far: float, lo: float, hi: float, y0: float, y1: float,
               colours: Sequence[str], cheeks: Tuple[float, float] = (0.0, 0.0), cheek: Sequence[str] = STONE,
               solid: bool = False, rise: float = RISE, curb: float = 1.2) -> None:
        """Stairs from ``near`` (at y0, the lower floor) up to ``far`` (y1),
        ``lo``..``hi`` across; ``cheeks`` are walls this thick up the low and
        the high side, stepping with them, ``curb`` over the treads."""
        n = max(1, int(math.ceil((y1 - y0) / rise - 1e-6)))
        dy, run = (y1 - y0) / n, (far - near) / n

        def put(a: float, c: float, u: float, v: float, ya: float, yb: float, colour: str, **kw) -> None:
            a, c = sorted((a, c))
            if axis == "x":
                self.box(a, c, ya, yb, u, v, colour, **kw)
            else:
                self.box(u, v, ya, yb, a, c, colour, **kw)
        for i in range(n):
            top = y0 + dy * (i + 1)
            base = y0 - 0.4 if solid else max(y0 - 0.4, top - 1.9)
            put(near + run * i, near + run * (i + 1), lo, hi, base, top, colours[i % len(colours)], studs=True, face="y+")
        for t, at in ((cheeks[0], lo), (cheeks[1], hi)):
            if not t:
                continue
            u, v = (at - t, at) if at == lo else (at, at + t)
            k = 0
            while k < n:
                m = min(n, k + 2)
                put(near + run * k, near + run * m, u, v, y0 - 0.4, y0 + dy * m + curb, cheek[(k // 2) % len(cheek)])
                k = m

    def wall(self, axis: str, a0: float, a1: float, lo: float, hi: float, y0: float, y1: float, colour: str,
             gaps: Sequence[Gap] = (), **kw) -> None:
        """A wall along ``axis`` from ``lo`` to ``hi``, between ``a0`` and
        ``a1`` across, with openings (start, end, bottom, top)."""
        def put(u: float, v: float, ya: float, yb: float) -> None:
            if v - u < 0.02 or yb - ya < 0.02:
                return
            if axis == "x":
                self.box(u, v, ya, yb, a0, a1, colour, **kw)
            else:
                self.box(a0, a1, ya, yb, u, v, colour, **kw)
        at = lo
        for g0, g1, low, high in sorted(gaps):
            g0, g1 = max(lo, g0), min(hi, g1)
            if g1 - g0 < 0.02:
                continue
            put(at, g0, y0, y1)
            put(g0, g1, y0, max(y0, low))
            put(g0, g1, min(y1, high), y1)
            at = max(at, g1)
        put(at, hi, y0, y1)

    def walls(self, r: Rect, y0: float, y1: float, outer: Sequence[str], inner: Sequence[str], t: float = 1.0,
              gaps: Optional[Dict[str, Sequence[Gap]]] = None, skip: Sequence[str] = (), cell: float = 7.0) -> None:
        """The four walls of a building on ``r``: a skin outside, painted with
        the light out there, and a lining inside with the light in here.
        Sides are x- (toward the middle of the key), x+, z- and z+."""
        gaps = gaps or {}
        x0, x1, z0, z1 = r
        ti = min(0.4, t / 2.0)
        to = t - ti
        q0, q1, w0, w1 = x0 + to, x1 - to, z0 + to, z1 - to
        for side, axis, a0, a1, lo, hi, b0, b1, li, hj in (
                ("z-", "x", z0, w0, x0, x1, w0, w0 + ti, q0, q1), ("z+", "x", w1, z1, x0, x1, w1 - ti, w1, q0, q1),
                ("x-", "z", x0, q0, w0, w1, q0, q0 + ti, w0 + ti, w1 - ti),
                ("x+", "z", q1, x1, w0, w1, q1 - ti, q1, w0 + ti, w1 - ti)):
            if side in skip:
                continue
            back = {"z-": "z+", "z+": "z-", "x-": "x+", "x+": "x-"}[side]
            g = gaps.get(side, ())
            if outer:
                self.wall(axis, a0, a1, lo, hi, y0, y1, outer[0], g, mix=outer, cell=cell, face=side)
            if inner:
                self.wall(axis, b0, b1, li, hj, y0, y1, inner[0], g, mix=inner, cell=cell, face=back)

    def lining(self, r: Rect, y0: float, y1: float, colours: Sequence[str], gaps: Optional[Dict[str, Sequence[Gap]]] = None,
               t: float = 0.4, cell: float = 7.0, skip: Sequence[str] = ()) -> None:
        """The inside faces of a room on ``r`` cut out of something solid."""
        self.walls(grow(r, t), y0, y1, (), colours, t=2.0 * t, gaps=gaps, cell=cell, skip=skip)

    def ceiling(self, r: Rect, y: float, colours: Sequence[str], t: float = 0.4, holes: Sequence[Rect] = (),
                cell: float = 8.0) -> None:
        for q in carve(r, list(holes)):
            self.box(q[0], q[1], y, y + t, q[2], q[3], colours[0], mix=colours, cell=cell, face="y-")

    def floor(self, r: Rect, y: float, colours: Sequence[str], t: float = 0.3, holes: Sequence[Rect] = (),
              cell: float = 6.0, studs: bool = True) -> None:
        """A floor laid over the ground: its top is ``y``."""
        for q in carve(r, list(holes)):
            self.box(q[0], q[1], y - t, y, q[2], q[3], colours[0], mix=colours, cell=cell, studs=studs, face="y+")

    def checker(self, r: Rect, y: float, size: float, one: str, two: str, t: float = 0.1, studs: bool = True) -> None:
        """Squares of two colours laid on a floor (which is what is stood on)."""
        nx, nz = max(1, int(round((r[1] - r[0]) / size))), max(1, int(round((r[3] - r[2]) / size)))
        for i in range(nx):
            for k in range(nz):
                self.box(r[0] + (r[1] - r[0]) * i / nx, r[0] + (r[1] - r[0]) * (i + 1) / nx, y - t, y,
                         r[2] + (r[3] - r[2]) * k / nz, r[2] + (r[3] - r[2]) * (k + 1) / nz, two if (i + k) % 2 else one,
                         studs=studs, face="y+", collide=False)

    def window(self, x: float, y: float, z: float, w: float, h: float, face: str, glow: str = "g", frame: str = TIMBER,
               deep: bool = False, bars: Tuple[int, int] = (1, 1), sill: str = "") -> None:
        """A lit window on a wall whose face is at (x, z), its middle at y:
        flat enough at head height that nobody walks into it, ``deep`` where
        nobody can reach."""
        d = (0.12, 0.15, 0.18) if not deep else (0.3, 0.36, 0.5)
        pane = "#1a2348" if glow == "o" else GLOWS[glow][0]
        ox, oz = {"x+": (1.0, 0.0), "x-": (-1.0, 0.0), "z+": (0.0, 1.0), "z-": (0.0, -1.0)}[face]
        flat = ox != 0.0

        def put(u0: float, u1: float, y0: float, y1: float, t: float, colour: str, **kw) -> None:
            e = t * 0.1
            kw.setdefault("collide", False)
            if flat:
                self.box(min(x + ox * e, x + ox * t), max(x + ox * e, x + ox * t), y0, y1, z + u0, z + u1, colour, **kw)
            else:
                self.box(x + u0, x + u1, y0, y1, min(z + oz * e, z + oz * t), max(z + oz * e, z + oz * t), colour, **kw)
        put(-w / 2.0 - 0.35, w / 2.0 + 0.35, y - h / 2.0 - 0.35, y + h / 2.0 + 0.35, d[0], frame)
        put(-w / 2.0, w / 2.0, y - h / 2.0, y + h / 2.0, d[1], pane, material="neon")
        for k in range(bars[0]):
            u = -w / 2.0 + w * (k + 1) / (bars[0] + 1)
            put(u - 0.09, u + 0.09, y - h / 2.0, y + h / 2.0, d[2], frame)
        for k in range(bars[1]):
            v = y - h / 2.0 + h * (k + 1) / (bars[1] + 1)
            put(-w / 2.0, w / 2.0, v - 0.09, v + 0.09, d[2] - 0.02, frame)
        if sill:
            put(-w / 2.0 - 0.6, w / 2.0 + 0.6, y - h / 2.0 - 0.75, y - h / 2.0 - 0.35, d[2] if not deep else 0.9, sill, collide=deep)

    def door(self, x: float, y: float, z: float, w: float, h: float, face: str, colour: str, frame: str = TIMBER) -> None:
        """A shut door: a frame, four panels and a knob, flat on the wall."""
        ox, oz = {"x+": (1.0, 0.0), "x-": (-1.0, 0.0), "z+": (0.0, 1.0), "z-": (0.0, -1.0)}[face]

        def put(u0: float, u1: float, y0: float, y1: float, t: float, c: str, **kw) -> None:
            e = t * 0.1
            if ox:
                self.box(min(x + ox * e, x + ox * t), max(x + ox * e, x + ox * t), y0, y1, z + u0, z + u1, c, collide=False, **kw)
            else:
                self.box(x + u0, x + u1, y0, y1, min(z + oz * e, z + oz * t), max(z + oz * e, z + oz * t), c, collide=False, **kw)
        put(-w / 2.0 - 0.4, w / 2.0 + 0.4, y, y + h + 0.4, 0.1, frame)
        put(-w / 2.0, w / 2.0, y, y + h, 0.14, colour)
        for u in (-w / 4.0, w / 4.0):
            for v0, v1 in ((0.10, 0.45), (0.54, 0.92)):
                put(u - w * 0.16, u + w * 0.16, y + h * v0, y + h * v1, 0.17, _hex(*[c * 0.8 for c in _rgb(colour)]))
        put(w * 0.36, w * 0.36 + 0.3, y + h * 0.48, y + h * 0.48 + 0.3, 0.18, BRASS, material="metal")

    def board(self, x: float, y: float, z: float, w: float, h: float, text: str, face: str = "z+",
              ground: str = "#2a2440", ink: str = "#ffd98a", t: float = 0.3, **kw) -> Dict[str, Any]:
        """A board (its middle at x, y, z) facing ``face``, lettered in
        paint that shines in the dark."""
        face = self.face(face)
        turn = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}[face]
        kw.setdefault("collide", False)
        ink = _hex(*[v * 0.78 for v in _rgb(ink)])
        return self.b.box([self.sx * x, y, z], [w, h, t], ground, r=[0.0, turn, 0.0], material="neon",
                          decal=text if text.startswith("hl_") else sign_decal(text, ground, ink, w / h), **kw)

    def post_sign(self, x: float, z: float, text: str, face: str = "z+", w: float = 5.0, h: float = 2.2,
                  ground: str = "#2a2440", ink: str = "#ffd98a", y: Optional[float] = None, post: float = 3.4) -> None:
        """A board on two posts, solid: you go round it."""
        y = self.top(x, z) if y is None else y
        ox, oz = {"x+": (1.0, 0.0), "x-": (-1.0, 0.0), "z+": (0.0, 1.0), "z-": (0.0, -1.0)}[face]
        for u in (-w / 2.0 + 0.4, w / 2.0 - 0.4):
            px, pz = (x, z + u) if ox else (x + u, z)
            self.box(px - 0.2, px + 0.2, y, y + post + h + 0.3, pz - 0.2, pz + 0.2, TIMBER)
        self.board(x + ox * 0.36, y + post + h / 2.0, z + oz * 0.36, w, h, text, face, ground, ink, collide=True)

    def light(self, x: float, y: float, z: float, colour: RGB, power: float = 3.2, reach: float = 17.0,
              spill: bool = False) -> None:
        self.n.light(self.sx * x, y, z, colour, power, reach, spill)

    def room(self, r: Rect, y0: float, y1: float, dark: RGB = (0.34, 0.30, 0.34)) -> None:
        self.n.room(r if self.sx > 0 else mirror(r), y0, y1, dark)

    # ------------------------------------------------------------ the lamps
    def flame(self, x: float, y: float, z: float, glow: str = "g", power: float = 3.4, reach: float = 18.0,
              size: float = 7.0, moth: bool = False, count: bool = True, pool: float = 1.0, spill: bool = False) -> None:
        """What makes a lamp a lamp: its light, its glow, the pool under it,
        its place in the census of the hundred -- and whether the moths have
        found it."""
        self.n.light(self.sx * x, y, z, GLOWS[glow][1], power, reach, spill)
        self.n.halos.append([round(self.sx * x, 2), round(y, 2), round(z, 2), glow, round(size, 1)])
        if pool:
            self.n.pools.append((self.sx * x, y, z, glow, reach * 1.15 * pool))
        if moth:
            self.n.moths.append([round(self.sx * x, 2), round(y, 2), round(z, 2)])
        if count:
            self.n.lamps += 1

    def core(self, x: float, z: float, r: float, y0: float, y1: float) -> None:
        """What a body bumps into where something big and round stands (a
        round part's own collision is a box well inside it)."""
        for a, c, e in ((0.97, 0.40, 0.0), (0.72, 0.72, 0.02), (0.40, 0.97, 0.04)):
            self.box(x - r * a, x + r * a, y0 + e, y1 - e, z - r * c, z + r * c, "#101830", alpha=0.0)

    def lantern(self, x: float, y: float, z: float, s: float = 1.0, glow: str = "g", metal: str = IRON,
                solid: bool = True) -> None:
        """A lantern whose foot is at y: base, glass, frame and cap."""
        self.box(x - 0.6 * s, x + 0.6 * s, y, y + 0.2 * s, z - 0.6 * s, z + 0.6 * s, metal, material="metal", collide=False)
        self.box(x - 0.42 * s, x + 0.42 * s, y + 0.2 * s, y + 1.4 * s, z - 0.42 * s, z + 0.42 * s, GLOWS[glow][0],
                 material="neon", collide=solid)
        for dx in (-0.47, 0.47):
            for dz in (-0.47, 0.47):
                self.box(x + (dx - 0.07) * s, x + (dx + 0.07) * s, y + 0.2 * s, y + 1.4 * s, z + (dz - 0.07) * s,
                         z + (dz + 0.07) * s, metal, material="metal", collide=False)
        self.box(x - 0.66 * s, x + 0.66 * s, y + 1.4 * s, y + 1.6 * s, z - 0.66 * s, z + 0.66 * s, metal,
                 material="metal", collide=False)
        self.box(x - 0.36 * s, x + 0.36 * s, y + 1.6 * s, y + 1.9 * s, z - 0.36 * s, z + 0.36 * s, metal,
                 material="metal", collide=solid)

    def street_lamp(self, x: float, z: float, y: Optional[float] = None, h: float = 6.6, glow: str = "g", metal: str = IRON,
                    reach: float = 19.0, moth: bool = True) -> None:
        y = self.top(x, z) if y is None else y
        self.cyl(x, y, y + 0.7, z, 1.5, metal, material="metal")
        self.cyl(x, y + 0.7, y + h, z, 0.6, metal, material="metal")
        self.box(x - 1.0, x + 1.0, y + h * 0.84, y + h * 0.84 + 0.16, z - 0.1, z + 0.1, metal, material="metal", collide=False)
        self.lantern(x, y + h, z, 1.15, glow, metal)
        self.flame(x, y + h + 0.95, z, glow, 3.8, reach, 8.5, moth)

    def crook(self, x: float, z: float, y: Optional[float] = None, h: float = 6.6, glow: str = "g", way: float = 1.0,
              wood: str = TIMBER) -> None:
        """A shepherd's crook of a post with a lantern hung off its end."""
        y = self.top(x, z) if y is None else y
        self.cyl(x, y, y + h + 1.4, z, 0.6, wood)
        self.box(min(x, x + 1.9 * way), max(x, x + 1.9 * way), y + h + 1.1, y + h + 1.4, z - 0.15, z + 0.15, wood, collide=False)
        self.box(x + 1.6 * way - 0.06, x + 1.6 * way + 0.06, y + h + 0.75, y + h + 1.1, z - 0.06, z + 0.06, IRON,
                 material="metal", collide=False)
        self.lantern(x + 1.6 * way, y + h - 1.14, z, 1.0, glow)
        self.flame(x + 1.6 * way, y + h - 0.4, z, glow, 3.2, 17.0, 7.0, True)

    def wall_lamp(self, x: float, y: float, z: float, face: str, glow: str = "g", reach: float = 15.0,
                  count: bool = True, s: float = 0.85) -> None:
        """A lantern on a bracket off a wall whose face is at (x, z); y is
        the lantern's foot."""
        ox, oz = {"x+": (1.0, 0.0), "x-": (-1.0, 0.0), "z+": (0.0, 1.0), "z-": (0.0, -1.0)}[face]
        cx, cz = x + ox * 0.95, z + oz * 0.95
        self.box(min(x, cx) - 0.1 * abs(oz), max(x, cx) + 0.1, y + 1.95 * s, y + 1.95 * s + 0.2, min(z, cz) - 0.1 * abs(ox),
                 max(z, cz) + 0.1, IRON, material="metal", collide=False)
        self.lantern(cx, y, cz, s, glow, solid=False)
        self.flame(cx, y + 0.7, cz, glow, 3.0, reach, 6.5, count=count)

    def hung(self, x: float, z: float, ceiling: float, drop: float, glow: str = "g", s: float = 1.0,
             reach: float = 17.0, power: float = 3.2, count: bool = True, pool: float = 1.0) -> None:
        """A lantern on a chain from a ceiling."""
        self.box(x - 0.07, x + 0.07, ceiling - drop, ceiling, z - 0.07, z + 0.07, IRON, material="metal", collide=False)
        self.lantern(x, ceiling - drop - 1.9 * s, z, s, glow, solid=False)
        self.flame(x, ceiling - drop - 1.1 * s, z, glow, power, reach, 7.0 * s, count=count, pool=pool)

    def jar(self, x: float, z: float, y: float, glow: str = "a", s: float = 1.0, count: bool = True) -> None:
        """A candle in a jar, set down anywhere."""
        self.cyl(x, y, y + 0.2 * s, z, 1.3 * s, IRON, material="metal")
        self.cyl(x, y + 0.2 * s, y + 0.9 * s, z, 0.6 * s, GLOWS[glow][0], material="neon", collide=False)
        self.cyl(x, y + 0.2 * s, y + 1.7 * s, z, 1.2 * s, GLASS, material="glass", alpha=0.3)
        self.flame(x, y + 1.0 * s, z, glow, 2.4, 10.0 * s, 5.0 * s, count=count, pool=0.7)

    def candles(self, x: float, z: float, y: float, n: int = 3, wax: str = CREAM, count: bool = True) -> None:
        """A clump of fat candles, burnt down to different heights."""
        spots = ((0.0, 0.0, 2.6), (1.1, 0.5, 1.7), (-0.8, 0.9, 1.2), (0.3, -1.1, 2.0), (-1.2, -0.4, 0.9))
        for dx, dz, h in spots[:n]:
            self.cyl(x + dx, y, y + h, z + dz, 0.9, wax)
            self.round("teardrop", x + dx, y + h, y + h + 0.8, z + dz, 0.36, GLOWS["a"][0], material="neon", collide=False)
        self.flame(x, y + 3.0, z, "a", 2.6, 13.0, 6.0, count=count, pool=0.8)

    def globe(self, x: float, z: float, y: Optional[float] = None, h: float = 5.6, glow: str = "w") -> None:
        """A milk-glass globe on a stone post."""
        y = self.top(x, z) if y is None else y
        self.box(x - 0.8, x + 0.8, y, y + 0.8, z - 0.8, z + 0.8, STONE_DARK[0])
        self.box(x - 0.5, x + 0.5, y + 0.8, y + h, z - 0.5, z + 0.5, STONE[2])
        self.box(x - 0.75, x + 0.75, y + h, y + h + 0.3, z - 0.75, z + 0.75, BRASS, material="metal")
        self.round("sph", x, y + h + 0.25, y + h + 2.25, z, 2.0, GLOWS[glow][0], material="neon", collide=False)
        self.flame(x, y + h + 1.3, z, glow, 3.6, 18.0, 9.0, True)

    def sidelight(self, x: float, z: float, y: float, glow: str, h: float = 5.8) -> None:
        """A ship's side lamp -- red for port, green for starboard -- on a post."""
        self.box(x - 0.35, x + 0.35, y, y + h, z - 0.35, z + 0.35, TIMBERS[1])
        self.box(x - 0.9, x + 0.9, y + h, y + h + 0.3, z - 0.9, z + 0.9, COPPER, material="metal", collide=False)
        self.cyl(x, y + h + 0.3, y + h + 1.7, z, 1.3, GLOWS[glow][0], material="neon")
        self.round("hemi", x, y + h + 1.7, y + h + 2.5, z, 1.8, COPPER, material="metal", collide=False)
        self.flame(x, y + h + 1.0, z, glow, 3.4, 16.0, 8.0, True)

    def parlour(self, x: float, z: float, y: Optional[float] = None, glow: str = "g", h: float = 8.4, d: float = 6.0) -> None:
        """Somebody's parlour lamp, stood out of doors and as tall as a
        house: a leaded glass shade on a brass stalk."""
        y = self.top(x, z) if y is None else y
        self.cyl(x, y, y + 0.5, z, 3.4, BRASS, material="metal")
        self.cyl(x, y + 0.5, y + 0.9, z, 2.2, BRASS, material="metal")
        self.cyl(x, y + 0.9, y + h, z, 0.6, BRASS, material="metal")
        shade = self.round("hemi", x, y + h - 0.2, y + h + d * 0.42, z, d, "#c8a468", raw=True, collide=False,
                           decal="hl_leaded", material="neon")
        shade["dw"] = 1
        self.cyl(x, y + h - 0.45, y + h - 0.2, z, d * 0.72, GLOWS[glow][0], material="neon", collide=False)
        self.round("sph", x, y + h + d * 0.4, y + h + d * 0.4 + 0.9, z, 0.9, BRASS, material="metal", collide=False)
        self.flame(x, y + h - 0.6, z, glow, 4.2, 22.0, 10.0, True)

    def brazier(self, x: float, z: float, y: Optional[float] = None, s: float = 1.0, h: float = 3.0) -> None:
        """An iron fire basket on a stone foot; the fire in it is the client's."""
        y = self.top(x, z) if y is None else y
        self.box(x - 1.1 * s, x + 1.1 * s, y, y + 0.7, z - 1.1 * s, z + 1.1 * s, STONE_DARK[1])
        self.cyl(x, y + 0.7, y + h, z, 0.8 * s, IRON, material="metal")
        self.round("bowl", x, y + h, y + h + 1.2 * s, z, 2.8 * s, IRON, material="metal")
        self.n.fires.append([round(self.sx * x, 2), round(y + h + 0.9 * s, 2), round(z, 2), s])
        self.flame(x, y + h + 2.2 * s, z, "a", 4.2, 21.0 * s, 10.0 * s)

    # ------------------------------------------------------------- the props
    def crate(self, x: float, z: float, s: float = 2.6, y: Optional[float] = None, colour: str = TIMBERS[2]) -> float:
        y = self.top(x, z) if y is None else y
        self.box(x - s / 2.0, x + s / 2.0, y, y + s, z - s / 2.0, z + s / 2.0, colour)
        for v in (0.12, s - 0.42):
            self.box(x - s / 2.0 - 0.06, x + s / 2.0 + 0.06, y + v, y + v + 0.3, z - s / 2.0 - 0.06, z + s / 2.0 + 0.06,
                     TIMBERS[1], collide=False)
        return y + s

    def barrel(self, x: float, z: float, y: Optional[float] = None, colour: str = TIMBERS[1], d: float = 2.6) -> None:
        y = self.top(x, z) if y is None else y
        self.cyl(x, y, y + d * 1.2, z, d, colour)
        for v in (0.18, 0.78):
            self.cyl(x, y + d * v, y + d * v + 0.3, z, d + 0.12, IRON, material="metal", collide=False)

    def oilcan(self, x: float, z: float, y: float, colour: str = COPPER, s: float = 1.0) -> None:
        self.cyl(x, y, y + 1.4 * s, z, 1.2 * s, colour, material="metal")
        self.round("cone", x, y + 1.4 * s, y + 2.1 * s, z, 1.2 * s, colour, material="metal", collide=False)


# ==================================================================== the land
def land(p: Put, r: Rect, top: float, colours: Sequence[str], side: Sequence[str], base: float = CROWN,
         holes: Sequence[Rect] = (), lip: float = 1.4, cell: float = 12.0, thin: Sequence[Tuple[Rect, float]] = ()) -> None:
    """A piece of the key: studded ground at ``top`` over a body of
    ``side`` down to ``base``, ``holes`` left open; over the rectangles in
    ``thin`` the body stops at the height given with them (there is somebody
    walking underneath)."""
    for piece in carve(r, list(holes)):
        p.box(piece[0], piece[1], top - lip, top, piece[2], piece[3], colours[0], mix=colours, cell=cell, studs=True)
    if top - lip <= base + 0.01:
        return
    for piece in carve(r, list(holes) + [t[0] for t in thin]):
        p.box(piece[0], piece[1], base, top - lip, piece[2], piece[3], side[0], mix=side, cell=14.0)
    for t, low in thin:
        q = (max(r[0], t[0]), min(r[1], t[1]), max(r[2], t[2]), min(r[3], t[3]))
        if q[1] - q[0] > 0.01 and q[3] - q[2] > 0.01 and low < top - lip - 0.01:
            for piece in carve(q, list(holes)):
                p.box(piece[0], piece[1], low, top - lip, piece[2], piece[3], side[0], mix=side, cell=14.0)


def coping(p: Put, axis: str, at: float, lo: float, hi: float, top: float, out: float, colour: str = STONE[2],
           h: float = 0.5, w: float = 1.0) -> None:
    """A dressed edge along a terrace: it stands a hair proud of the wall
    below and a hand over the ground behind."""
    a, c = (at - w + 0.15, at + 0.15) if out > 0 else (at - 0.15, at + w - 0.15)
    if axis == "x":
        p.box(lo, hi, top - 0.5, top + h, a, c, colour)
    else:
        p.box(a, c, top - 0.5, top + h, lo, hi, colour)


def rail(p: Put, axis: str, at: float, lo: float, hi: float, y: float, h: float = 3.0, colour: str = STONE[2],
         post: float = 6.0, t: float = 0.8) -> None:
    """A balustrade: a rail along the top and a plinth, solid, with posts
    and balusters between them; too low to hide behind, too high to stumble
    over."""
    n = max(1, int(round((hi - lo) / post)))

    def put(u0: float, u1: float, y0: float, y1: float, w: float, c: str, solid: bool = False) -> None:
        if axis == "x":
            p.box(u0, u1, y0, y1, at - w / 2.0, at + w / 2.0, c, collide=solid)
        else:
            p.box(at - w / 2.0, at + w / 2.0, y0, y1, u0, u1, c, collide=solid)
    for k in range(n + 1):
        u = lo + (hi - lo) * k / n
        u = max(lo + t / 2.0 + 0.1, min(hi - t / 2.0 - 0.1, u))
        put(u - t / 2.0 - 0.1, u + t / 2.0 + 0.1, y, y + h + 0.3, t + 0.2, colour)
    put(lo, hi, y + h - 0.5, y + h, t, colour, True)
    put(lo, hi, y, y + 0.6, t, colour, True)
    m = max(1, int((hi - lo) / 2.2))
    for k in range(m):
        u = lo + (hi - lo) * (k + 0.5) / m
        put(u - 0.22, u + 0.22, y + 0.6, y + h - 0.5, 0.44, STONE[1])


def _thick(p: Put, r: Rect, y0: float, y1: float, wall: Sequence[str], t: float, gaps: Dict[str, Sequence[Gap]],
           skip: Sequence[str]) -> None:
    x0, x1, z0, z1 = r
    for side, axis, a0, a1, lo, hi in (("z-", "x", z0 - t, z0, x0 - t, x1 + t), ("z+", "x", z1, z1 + t, x0 - t, x1 + t),
                                       ("x-", "z", x0 - t, x0, z0, z1), ("x+", "z", x1, x1 + t, z0, z1)):
        if side in skip:
            continue
        back = {"z-": "z+", "z+": "z-", "x-": "x+", "x+": "x-"}[side]
        p.wall(axis, a0, a1, lo, hi, y0, y1, wall[0], gaps.get(side, ()), mix=wall, cell=6.0, face=back)


class Key:
    """The key under construction, and the three hands building it: the
    middle, and one for each half."""

    def __init__(self, isle: Isle):
        self.isle, self.b = isle, isle.b
        self.night = Night()
        self.ground = Ground(isle.b)
        self.c = Put(isle, self.night, self.ground)
        self.sides = (Put(isle, self.night, self.ground, 1.0), Put(isle, self.night, self.ground, -1.0))
        self.rng = isle.rng
        self.lit: List[Tuple[Dict[str, Any], float, float, float]] = []

    def pick(self, p: Put, east: Any, west: Any) -> Any:
        return east if p.sx > 0 else west

    def rig(self, p: Put, kind: str, x: float, y: float, z: float, yaw: float = 0.0, lit: Optional[float] = None,
            **kw: Any) -> None:
        """Something that moves, in one half: a point ``q``, and the places
        in ``spots`` (x, y, z, yaw, what...), are turned over with it.  With
        ``lit`` it is told the light that falls on it, that far above it."""
        if kw.get("q"):
            kw["q"] = (p.sx * kw["q"][0], kw["q"][1], kw["q"][2])
        if "spots" in kw:
            kw["spots"] = [[round(p.sx * (s[0] - x), 2), round(s[1] - y, 2), round(s[2] - z, 2), round(p.sx * s[3], 3)] + list(s[4:])
                           for s in kw["spots"]]
        self.b.rig(kind, p.sx * x, y, z, yaw=p.sx * yaw, **kw)
        if lit is not None:
            self.lit.append((self.b.extra["rigs"][-1], p.sx * x, y + lit, z))

    def paint(self) -> None:
        """The night falls: everything is there, so light it."""
        self.night.bake(self.b, self.ground)
        for entry, x, y, z in self.lit:
            entry["lt"] = self.night.tint(x, y, z)
        for kind, kw in (("lamps_sky", {}), ("lamps_glows", {"h": self.night.halos}), ("lamps_fires", {"f": self.night.fires}),
                         ("lamps_moths", {"m": self.night.moths})):
            self.b.rig(kind, 0.0, 0.0, 0.0, **kw)


# ================================================================ sea and land
def _sea(k: Key) -> None:
    """The bed under everything but the rooms under the key, the sea over
    it, and the open sea out to where the eye gives up."""
    isle, p = k.isle, k.c
    hx, hz = HALF
    m = isle.b.margin
    whole = (-hx - m, hx + m, -hz - m, hz + m)
    under = [(-33.0, 33.0, -40.0, 13.0), (-18.0, 18.0, 13.0, 74.0)]
    for r in ((33.0, 76.0, -16.0, 16.0), (64.0, 76.0, 16.0, 43.0)):
        under += [r, mirror(r)]
    for piece in carve(whole, under):
        p.slab(piece, SEABED, 3.0, "#7f9aa2", mix=("#7f9aa2", "#768f97", "#88a4ac"), cell=30.0, studs=True)
    dry = [(-103.0, 103.0, -106.0, 82.0)]
    for piece in carve(whole, dry):
        isle.b.box([(piece[0] + piece[1]) / 2.0, (SEABED + SEA_TOP) / 2.0, (piece[2] + piece[3]) / 2.0],
                   [piece[1] - piece[0], SEA_TOP - SEABED, piece[3] - piece[2]], SEA, alpha=0.78, collide=False)
    far = 1500.0
    for x0, x1, z0, z1 in ((-hx - m - far, -hx - m, -hz - m - far, hz + m + far),
                           (hx + m, hx + m + far, -hz - m - far, hz + m + far),
                           (-hx - m, hx + m, -hz - m - far, -hz - m), (-hx - m, hx + m, hz + m, hz + m + far)):
        isle.b.box([(x0 + x1) / 2.0, SEABED - 0.5, (z0 + z1) / 2.0], [x1 - x0, 0.98, z1 - z0], "#7f9aa2", collide=False)
        isle.b.box([(x0 + x1) / 2.0, (SEABED + SEA_TOP) / 2.0, (z0 + z1) / 2.0], [x1 - x0, SEA_TOP - SEABED, z1 - z0], SEA,
                   alpha=0.78, collide=False)
    # nobody swims off the edge of the world
    for x0, x1, z0, z1 in ((-hx - m + 0.1, -hx - m + 2.0, -hz - m + 0.1, hz + m - 0.1), (hx + m - 2.0, hx + m - 0.1, -hz - m + 0.1, hz + m - 0.1),
                           (-hx - m + 2.0, hx + m - 2.0, -hz - m + 0.1, -hz - m + 2.0),
                           (-hx - m + 2.0, hx + m - 2.0, hz + m - 2.0, hz + m - 0.1)):
        isle.b.box([(x0 + x1) / 2.0, 22.0, (z0 + z1) / 2.0], [x1 - x0, 50.0, z1 - z0], "#0c1d42", alpha=0.0)


CANAL_BED = ("#4c6f7a", "#456570", "#547884")
POOL: Rect = (17.0, 37.0, 57.0, 75.0)       # a tide pool (east; its twin west)
POOL_BED = 0.2


def _land(k: Key) -> None:
    """The key itself: the bluff along the north, two terraces of the
    keepers' rows stepping down to the street, the valley between them, the
    street and the plaza, the gardens and the tide pools, the beach."""
    c = k.c
    den = [(DEN, L1 - 1.4)]
    land(c, (BLUFF[0], BLUFF[1], BLUFF[2], -89.0), L4, TURF, CLIFF)
    land(c, (BLUFF[0], BLUFF[1], -89.0, BLUFF[3]), L4, PAVING, CLIFF, cell=8.0)
    # the valley under the high bridge, between the rows' retaining walls
    land(c, (-60.0, 60.0, -80.0, MOAT[2]), L1, SETT, STONE_DARK, cell=8.0)
    # the plaza before the south door, over the grotto; the tide pools below it
    land(c, (-MOAT[0], MOAT[0], MOAT[3], 50.0), L1, PAVING, STONE_DARK, thin=den, cell=8.0)
    land(c, (-MOAT[0], MOAT[0], 50.0, 80.0), L0, ("#a09d96", "#94918b", "#aaa69e"), STONE_DARK,
         holes=[MOUTH, POOL, mirror(POOL)], thin=den, cell=9.0)
    for p in k.sides:
        land(p, ROW3, L3, TURF, STONE)
        land(p, ROW2, L2, TURF, STONE)
        for r, z, y in ((ROW3, -58.0, L3), (ROW2, -36.0, L2)):
            for lo, hi in ((r[0], STEPS_X[0] - 1.0), (STEPS_X[1] + 1.0, r[1])):
                coping(p, "x", z, lo, hi, y, 1.0)
        # the street and what lies along it, out to the harbour
        well = (CELLAR[0], CELLAR[1], WORKS[2] + 2.0, CELLAR[3])
        land(p, (MOAT[1], 100.0, -36.0, 54.0), L1, PAVING, STONE_DARK, holes=[well],
             thin=[((CELLAR[0], CELLAR[1], CELLAR[2], WORKS[2] + 2.0), L1 - 1.4)], cell=8.0)
        land(p, (MOAT[0], MOAT[1], MOAT[3], 54.0), L1, PAVING, STONE_DARK, cell=8.0)
        land(p, (MOAT[1], 60.0, MOAT[2], -36.0), L1, SETT, STONE_DARK, cell=8.0)
        # the gardens, and the ground the windmill's knoll runs down to
        land(p, (64.0, 104.0, 54.0, 80.0), L1, TURF, CLIFF)
        land(p, (MOAT[0], 64.0, 54.0, 80.0), 2.4, TURF, CLIFF)
        land(p, POOL, POOL_BED, CANAL_BED, STONE_DARK, lip=1.0)
        k.isle.water(POOL if p.sx > 0 else mirror(POOL), POOL_BED, top=1.1, colour="#1c9ab4", alpha=0.45)
        p.light(27.0, 1.0, 60.0, PLANKTON, 1.7, 12.0)
        p.light(22.0, 1.0, 72.0, PLANKTON, 1.7, 12.0)
        p.light(33.0, 1.0, 71.0, PLANKTON, 1.4, 11.0)
        # the harbour front, a step at a time
        p.box(100.0, 101.2, CROWN, 2.4, -36.0, 34.0, SETT[1], studs=True)
        land(p, (101.2, 112.0, -34.0, 34.0), L0, SETT, STONE_DARK, cell=7.0)
        land(p, (100.0, 106.0, 34.0, 54.0), 2.4, SAND, CLIFF)
        # the beach, going down into the sea
        for z0, z1, x1, y, sand in ((80.0, 98.0, 106.0, L0, SAND), (98.0, 103.0, 108.0, 0.4, SAND),
                                    (103.0, 108.0, 110.0, -0.8, WET_SAND), (108.0, 113.0, 111.0, -2.0, WET_SAND)):
            land(p, (0.0, x1, z0, z1), y, sand, sand, cell=7.0, lip=1.0)
        # the glow canal: its bed, the kerbs either side of it, the light in it
        for r in ((MOAT[0], MOAT[1], MOAT[2], GATE[0]), (MOAT[0], MOAT[1], GATE[1], MOAT[3]),
                  (0.0, MOAT[0], MOAT[2], T1[2]), (17.0, MOAT[0], T1[3], MOAT[3])):
            land(p, r, MOAT_BED, CANAL_BED, STONE_DARK, lip=1.0)
            k.isle.water(r if p.sx > 0 else mirror(r), MOAT_BED, top=MOAT_TOP, colour="#1fb8cc", alpha=0.42)
        for r in ((MOAT[1], MOAT[1] + 1.0, MOAT[2], GATE[0]), (MOAT[1], MOAT[1] + 1.0, GATE[1], MOAT[3] + 1.0),
                  (0.0, 23.0, MOAT[2] - 1.0, MOAT[2]), (17.0, MOAT[1], MOAT[3], MOAT[3] + 1.0)):
            p.box(r[0], r[1], L1, L1 + 0.5, r[2], r[3], STONE[2])
        for x, z in ((45.5, -50.0), (45.5, -38.0), (45.5, -26.0), (45.5, -15.0), (45.5, 8.0), (45.5, 19.0), (45.5, 29.5),
                     (34.0, -51.5), (23.0, -51.5), (12.0, -51.5), (3.0, -51.5), (34.0, 29.5), (22.0, 29.5)):
            p.light(x, MOAT_TOP - 0.2, z, PLANKTON, 1.8, 11.5)
        # the street's causeway over the canal, to the gate
        land(p, (MOAT[0], MOAT[1], GATE[0], GATE[1]), L1, SETT, STONE_DARK, cell=7.0)
        for z in (GATE[0], GATE[1]):
            p.box(MOAT[0] + 1.0, MOAT[1] + 1.0, L1, L1 + 1.4, z - 0.4, z + 0.4, STONE[2])
        # the Hundred Steps
        for z0, y0, y1 in ((-28.0, L1, L2), (-50.0, L2, L3), (-72.0, L3, L4)):
            p.flight("z", z0, z0 - 8.0, STEPS_X[0], STEPS_X[1], y0, y1, STONE, cheeks=(1.0, 1.0))
        # the cliff steps up out of the valley beside the funicular
        p.flight("z", -59.0, -80.0, 14.0, 21.5, L1, L4, CLIFF, cheeks=(1.0, 1.0), cheek=CLIFF, curb=1.6)
    # the causeway to the south door
    land(c, (-17.0, 17.0, T1[3], MOAT[3]), L1, SETT, STONE_DARK, cell=7.0)


def _cliffs(k: Key) -> None:
    """The edges of the key: broken rock down to the sea along the north and
    the two sides of the high ground, never the same twice; the reef round
    the edge of the world."""
    rng = k.rng
    for p in k.sides:
        x = 0.0
        while x < 104.0:
            w = rng.uniform(6.0, 11.0)
            x1 = min(104.0, x + w)
            d = rng.uniform(2.0, 6.5)
            h = rng.choice((8.0, 12.0, 15.0, 17.5, 21.2))
            p.box(x, x1, SEABED, h, -108.0 - d, -108.0, CLIFF[int(w * 7) % 4], mix=CLIFF, cell=9.0, studs=True)
            if rng.random() < 0.7:
                p.box(x + 1.0, x1 - 0.8, SEABED, h * rng.uniform(0.2, 0.55), -108.0 - d - rng.uniform(2.0, 5.0), -108.0 - d,
                      CLIFF[1], mix=CLIFF, cell=9.0, studs=True)
            x = x1
        for x0, z0, z1, top in ((104.0, -108.0, -80.0, L4), (106.0, -80.0, -58.0, L3), (108.0, -58.0, -36.0, L2)):
            z = z0
            while z < z1 - 0.1:
                w = rng.uniform(5.0, 9.0)
                z2 = min(z1, z + w)
                if z1 - z2 < 2.0:
                    z2 = z1
                d = rng.uniform(1.5, 5.5)
                h = top - rng.choice((0.0, 2.0, 4.0, 6.0)) if top > L2 else rng.uniform(2.0, 7.0)
                p.box(x0, x0 + d, SEABED, h, z, z2, CLIFF[int(w * 5) % 4], mix=CLIFF, cell=9.0, studs=True)
                p.box(x0 + d, x0 + d + rng.uniform(1.5, 4.0), SEABED, rng.uniform(-0.4, min(4.0, h - 1.0)), z + 0.6, z2 - 0.4,
                      CLIFF[2], mix=CLIFF, cell=9.0, studs=True)
                z = z2
        # boulders along the shore of the gardens
        for z, h, d in ((56.0, 2.6, 4.0), (63.0, 3.8, 5.0), (71.0, 2.2, 4.4), (78.0, 3.2, 5.6)):
            p.box(104.0, 104.0 + d, SEABED, h, z - 3.2, z + 3.2, CLIFF[int(z) % 4], mix=CLIFF, cell=9.0, studs=True)
            p.box(104.0 + d, 104.0 + d + 3.0, SEABED, h - 3.4, z - 2.4, z + 2.0, CLIFF[1], studs=True)
        for i in range(17):
            z = -HALF[1] - 10.0 + i * 16.0
            h = rng.choice((-1.6, -0.6, 0.6, 2.2, 3.6))
            w, d = rng.uniform(5.0, 11.0), rng.uniform(6.0, 13.0)
            p.box(HALF[0] + 5.0 - w / 2.0, HALF[0] + 5.0 + w / 2.0, SEABED, h, z - d / 2.0, z + d / 2.0, CLIFF[i % 4], studs=True)
        for i in range(10):
            xx = 8.0 + i * 17.0
            for z in (-HALF[1] - 5.0, HALF[1] + 5.0):
                if z > 0 and xx < 80.0:
                    continue                    # (where the Prudence comes in)
                h = rng.choice((-1.8, -0.8, 0.4, 1.8, 3.2))
                w, d = rng.uniform(6.0, 13.0), rng.uniform(5.0, 10.0)
                p.box(xx - w / 2.0, xx + w / 2.0, SEABED, h, z - d / 2.0, z + d / 2.0, CLIFF[(i + 1) % 4], studs=True)


# =================================================================== the Pharos
def pilasters(p: Put, axis: str, at: float, lo: float, hi: float, y0: float, y1: float, face: str, every: float = 6.5,
              colours: Sequence[str] = STONE) -> None:
    """A terrace's wall dressed: a plinth, shallow piers and a cornice."""
    out = 1.0 if face[1] == "+" else -1.0

    def put(u0: float, u1: float, ya: float, yb: float, t: float, c: str) -> None:
        a, d = sorted((at, at + out * t))
        if axis == "x":
            p.box(u0, u1, ya, yb, a, d, c, face=face)
        else:
            p.box(a, d, ya, yb, u0, u1, c, face=face)
    n = max(1, int(round((hi - lo) / every)))
    put(lo, hi, y0, y0 + 0.9, 0.5, colours[3])
    put(lo, hi, y1 - 0.8, y1 - 0.1, 0.6, colours[2])
    for i in range(n + 1):
        u = min(hi - 0.7, max(lo + 0.7, lo + (hi - lo) * i / n))
        put(u - 0.7, u + 0.7, y0 + 0.9, y1 - 0.8, 0.36, colours[i % 3])


MARBLE = ("#e6dfcf", "#dbd3c1", "#efe9dc")
PORPHYRY = "#8a4a52"
SERPENTINE = "#4f7f74"
LAPIS = "#3f5f9e"


def _pharos(k: Key) -> None:
    """What is left of the Pharos: four terraces, the hall in them, stairs
    up every side, and the hand on the top that holds the fire."""
    c = k.c
    # ---- the floor of the hall and of the ways into it
    land(c, HALL, L1, MARBLE, STONE_DARK, holes=[WELL, GLASS_FLOOR], cell=5.0)
    land(c, (DOOR[0], DOOR[1], HALL[3], T1[3]), L1, MARBLE, STONE_DARK, cell=5.0)
    gates = [(30.0, 42.0, GATE[0], GATE[1]), (-42.0, -30.0, GATE[0], GATE[1])]
    south = (DOOR[0], DOOR[1], HALL[3], T1[3])
    # ---- the second terrace is the hall's walls and its roof; the third the nave's
    land(c, T2, L3, STONE, STONE, holes=[T3], thin=[(HALL, AISLE_Y)] + [(g, AISLE_Y) for g in gates] + [(south, AISLE_Y)])
    c.box(T3[0], T3[1], CROWN, AISLE_Y, T3[2], HALL[2], STONE_DARK[0])
    land(c, T3, L4, STONE, STONE, base=AISLE_Y, thin=[(NAVE, NAVE_Y)])
    notch = (8.5, 17.0, T4[2], T4[2] + 8.0)
    land(c, T4, L5, STONE, STONE, base=L4, holes=[notch, mirror(notch)])
    # ---- the first terrace, round it
    for p in k.sides:
        land(p, (T2[1], T1[1], -17.0, GATE[1] + 8.0), L1, MARBLE, STONE_DARK, cell=6.0)
        land(p, (HALL[1], T2[1], GATE[0], GATE[1]), L1, MARBLE, STONE_DARK, cell=5.0)
        land(p, (T2[1], T1[1], -41.0, -17.0), L2, STONE, STONE)
        land(p, (T2[1], T1[1], T1[2], -41.0), L3, STONE, STONE)
        land(p, (T2[1], T1[1], GATE[1] + 8.0, T1[3]), L2, STONE, STONE)
        land(p, (DOOR[1] + 1.0, T2[1], T2[3], T1[3]), L2, STONE, STONE)
        land(p, (0.0, T2[1], T1[2], T2[2]), L2, STONE, STONE)
        # the way up from the gate to either end of it, and on up to the second
        p.flight("z", GATE[1], GATE[1] + 8.0, T2[1], T1[1] - 1.0, L1, L2, STONE, cheeks=(0.0, 1.0))
        p.flight("z", GATE[0], GATE[0] - 8.0, T2[1], T1[1] - 1.0, L1, L2, STONE, cheeks=(0.0, 1.0))
        p.flight("z", -33.0, -41.0, T2[1], T1[1] - 1.0, L2, L3, STONE, cheeks=(0.0, 1.0))
        # the twin stairs either side of the south door
        p.flight("z", 34.0, 26.0, 7.0, 16.0, L1, L2, STONE, cheeks=(1.0, 1.0))
        p.flight("z", 23.0, 15.0, 7.0, 16.0, L2, L3, STONE, cheeks=(1.0, 1.0))
        # up the sides: second to third, third to the fire
        p.flight("z", -14.0, -6.0, T3[1], T2[1] - 1.0, L3, L4, STONE, cheeks=(0.0, 1.0))
        land(p, (T3[1], T2[1], -6.0, 0.0), L4, STONE, STONE, base=L3)
        p.flight("z", -8.0, -16.0, T4[1], T3[1] - 1.0, L4, L5, STONE, cheeks=(0.0, 1.0))
        land(p, (T4[1], T3[1], -22.0, -16.0), L5, STONE, STONE, base=L4)
        # and off the bridge, two flights cut into the north of the fourth
        p.flight("z", notch[2], notch[3], notch[0], notch[1] - 1.0, L4, L5, STONE, cheeks=(0.0, 1.0))
    c.flight("z", 12.0, 4.0, -8.0, 8.0, L3, L4, STONE, cheeks=(1.0, 1.0))
    c.flight("z", 1.0, -7.0, -8.0, 8.0, L4, L5, STONE, cheeks=(1.0, 1.0))
    _facade(k)
    _hall(k)
    _hand(k)


def _facade(k: Key) -> None:
    """The Pharos from outside: every terrace's wall dressed, balustrades
    along the edges, braziers marching up beside the stairs, the south door."""
    c = k.c
    # the long relief the bridge of lanterns comes up to: the hand-over of
    # the fire, every keeper there has been
    c.box(-7.6, 7.6, L4 + 0.5, L5 - 0.3, T4[2] - 0.16, T4[2], STONE_DARK[0], collide=False)
    c.board(0.0, (L4 + L5) / 2.0 + 0.1, T4[2] - 0.22, 14.6, 4.5, "hl_frieze", "z-", t=0.12)
    for p in k.sides:
        p.wall_lamp(8.0, L4 + 4.0, T4[2], "z-", "a", 13.0)
        # walls: east, south and north faces, terrace by terrace
        pilasters(p, "z", T1[1], GATE[1] + 8.4, T1[3], MOAT_BED, L2, "x+")
        pilasters(p, "z", T1[1], T1[2], GATE[0] - 8.4, MOAT_BED, L2, "x+")
        pilasters(p, "x", T1[3], 17.0, T1[1], MOAT_BED, L2, "z+")
        pilasters(p, "x", T1[2], 0.0, T1[1], MOAT_BED, L2, "z-")
        pilasters(p, "z", T2[1], GATE[1] + 8.4, T2[3], L2, L3, "x+")
        pilasters(p, "z", T2[1], -33.0, -17.4, L2, L3, "x+")
        pilasters(p, "x", T2[3], 17.0, T2[1], L2, L3, "z+")
        pilasters(p, "z", T3[1], 0.4, T3[3], L3, L4, "x+")
        pilasters(p, "z", T3[1], T3[2], -14.4, L3, L4, "x+")
        pilasters(p, "x", T3[3], 9.0, T3[1], L3, L4, "z+")
        pilasters(p, "z", T4[1], T4[2], -22.4, L4, L5, "x+")
        pilasters(p, "x", T4[3], 9.0, T4[1], L4, L5, "z+")
        # balustrades
        rail(p, "z", T1[1] - 0.5, GATE[1] + 8.4, T1[3], L2)
        rail(p, "x", T1[3] - 0.5, 17.6, T1[1] - 1.2, L2)
        rail(p, "z", T1[1] - 0.5, -32.6, -17.4, L2)
        rail(p, "z", T1[1] - 0.5, T1[2], -41.4, L3)
        rail(p, "x", T1[2] + 0.5, T2[1] + 1.0, T1[1] - 1.2, L3)
        rail(p, "x", T2[2] + 0.5, 0.4, 25.6, L3)
        rail(p, "z", T2[1] - 0.5, 0.6, T2[3], L3)
        rail(p, "z", T2[1] - 0.5, -32.6, -14.4, L3)
        rail(p, "x", T2[3] - 0.5, 17.4, T2[1] - 1.2, L3)
        rail(p, "z", T3[1] - 0.5, T3[2] + 1.0, -22.4, L4)
        rail(p, "x", T3[2] + 0.5, 6.0, T3[1], L4)
        rail(p, "z", T2[1] - 0.5, -5.6, 0.0, L4)
        rail(p, "x", -0.5, T3[1] + 0.4, T2[1] - 1.2, L4)
        rail(p, "z", T3[1] - 0.5, 0.4, T3[3], L4)
        rail(p, "x", T3[3] - 0.5, 9.4, T3[1] - 1.2, L4)
        rail(p, "z", T3[1] - 0.5, -21.6, -16.4, L5)
        rail(p, "x", -21.5, T4[1] + 0.4, T3[1] - 1.2, L5)
        rail(p, "z", T4[1] - 0.5, T4[2] + 8.4, -22.4, L5)
        rail(p, "z", T4[1] - 0.5, -15.6, T4[3], L5)
        rail(p, "x", T4[3] - 0.5, 9.4, T4[1] - 1.2, L5)
        # fire beside every flight, all the way up
        for x, z, y in ((19.0, 35.6, L1), (18.6, 23.4, L2), (11.0, 13.2, L3), (11.0, 2.2, L4)):
            p.brazier(x, z, y)
        for x, z, y in ((22.4, -43.4, L3), (39.6, -44.6, L3), (28.8, -2.8, L4), (21.0, -36.4, L4)):
            p.brazier(x, z, y, 0.8, 2.6)
        p.brazier(37.6, -24.0, L2, 0.9)
        p.brazier(37.6, 13.0, L2, 0.9)
        # planters of night stock along the terraces, and stone gone from the walls
        for x, z, y in ((24.0, 24.0, L2), (31.0, 24.0, L2), (37.0, 20.0, L2), (27.0, 13.0, L3), (18.0, 13.0, L3), (19.6, 1.8, L4)):
            p.box(x - 1.6, x + 1.6, y, y + 1.3, z - 0.9, z + 0.9, STONE_DARK[0])
            p.box(x - 1.3, x + 1.3, y + 1.3, y + 2.0, z - 0.6, z + 0.6, HEDGE[0])
            for u in (-0.8, 0.0, 0.8):
                p.round("sph", x + u, y + 1.9, y + 2.6, z, 0.7, ("#f4d8ff", "#ffffff", "#ffd0e8")[int(x + u) % 3], collide=False)
        # the gate: the way through the second terrace's wall, a stepped arch over it
        for u0, u1, v in ((0.0, 1.4, 1.8), (1.4, 2.8, 1.1)):
            p.box(T2[1] - 3.0, T2[1] + 0.5, AISLE_Y - v, AISLE_Y, GATE[0] + u0, GATE[0] + u1, STONE[2])
            p.box(T2[1] - 3.0, T2[1] + 0.5, AISLE_Y - v, AISLE_Y, GATE[1] - u1, GATE[1] - u0, STONE[2])
        p.box(T2[1], T2[1] + 0.7, AISLE_Y, L3 - 0.1, GATE[0] - 1.0, GATE[1] + 1.0, STONE[2])
        for z in (GATE[0] - 0.7, GATE[1] + 0.7):
            p.box(T2[1], T2[1] + 0.8, L1, AISLE_Y, z - 0.7, z + 0.7, STONE[0])
            p.wall_lamp(T2[1] + 0.8, L1 + 6.6, z, "x+", "a", 16.0)
    # the south door
    for sx in (1.0, -1.0):
        for u0, u1, v in ((0.0, 1.6, 2.0), (1.6, 3.2, 1.2)):
            c.box(sx * (DOOR[1] - u1), sx * (DOOR[1] - u0), AISLE_Y - v, AISLE_Y, HALL[3], T2[3] + 0.5, STONE[2])
        c.box(sx * (DOOR[1] + 0.08), sx * (DOOR[1] + 0.94), CROWN, L2 + 1.3, T2[3], T1[3], STONE[1], mix=STONE, cell=6.0)
        c.box(sx * (DOOR[1] - 0.05), sx * (DOOR[1] + 1.3), L1, L3 + 2.6, T2[3], T2[3] + 1.2, STONE[2])
        c.box(sx * (DOOR[1] - 0.3), sx * (DOOR[1] + 1.6), L3 + 2.6, L3 + 3.3, T2[3] - 0.3, T2[3] + 1.5, STONE[0])
        c.wall_lamp(sx * (DOOR[1] - 0.05), L1 + 6.4, T2[3] + 0.6, "x-" if sx > 0 else "x+", "a", 16.0)
    c.box(-DOOR[1], DOOR[1], L3 - 0.1, L3 + 2.0, T2[3] - 0.4, T2[3] + 1.0, STONE[2])
    c.box(-DOOR[1], DOOR[1], AISLE_Y, L3 - 0.1, T2[3], T2[3] + 0.9, STONE[0])
    letters(k.b, 0.0, L3 + 0.95, T2[3] + 1.0, "PHAROS", 1.6, "#a89c88", "#3a2c20", depth=0.2, pitch=1.75)


def _hall(k: Key) -> None:
    """Inside the Pharos: a nave half as high again as its aisles, a floor of
    glass in the middle of it with the lamp store shining up through it, the
    stairs down behind."""
    c = k.c
    dark = (0.26, 0.23, 0.30)
    c.room(NAVE, L1 - 0.4, NAVE_Y + 0.2, dark)
    c.room(HALL, L1 - 0.4, AISLE_Y + 0.2, dark)
    c.room((WELL[0], WELL[1], WELL[2], WELL[3]), UNDER - 0.4, L1 - 0.4, (0.22, 0.19, 0.26))
    c.room(GLASS_FLOOR, VAULT - 0.2, L1 - 0.4, (0.40, 0.34, 0.40))
    for p in k.sides:
        p.room((30.0, 33.0, GATE[0], GATE[1]), L1 - 0.4, AISLE_Y + 0.2, (0.28, 0.26, 0.36))
    c.room((DOOR[0], DOOR[1], 8.0, 15.0), L1 - 0.4, AISLE_Y + 0.2, (0.28, 0.26, 0.36))
    ways = {"x-": [(GATE[0], GATE[1], L1, AISLE_Y)], "x+": [(GATE[0], GATE[1], L1, AISLE_Y)], "z+": [(DOOR[0], DOOR[1], L1, AISLE_Y)]}
    c.lining(HALL, L1, AISLE_Y, STONE, ways)
    c.ceiling(HALL, AISLE_Y - 0.4, ("#a89a86", "#9c8e7a", "#b4a692"), holes=[NAVE])
    c.lining(NAVE, AISLE_Y - 0.4, NAVE_Y, MARBLE)
    c.ceiling(NAVE, NAVE_Y - 0.4, ("#5a6a9a", "#50608e", "#6474a4"))
    # beams across the nave's ceiling, gilt stars between them
    for z in (-26.0, -20.0, -14.0, -8.0, -2.0):
        c.box(-13.6, 13.6, NAVE_Y - 1.4, NAVE_Y - 0.4, z - 0.5, z + 0.5, TIMBERS[1])
    for x in (-9.0, -3.0, 3.0, 9.0):
        for z in (-28.0, -23.0, -17.0, -11.0, -5.0, 0.0):
            c.round("star", x, NAVE_Y - 0.62, NAVE_Y - 0.4, z, 1.3, BRASS, depth=0.2, collide=False, material="metal")
    # the pavement: squares in the aisles, a compass of coloured stone round the glass
    for r in ((-30.0, -14.0, -32.0, 8.0), (14.0, 30.0, -32.0, 8.0), (-14.0, 14.0, 0.0, 8.0)):
        c.checker(r, L1 + 0.05, 4.0, MARBLE[0], "#b9ae9c", t=0.1, studs=True)
    ring = [(-14.0, 14.0, -32.0, 0.0)]
    for r in ring:
        for q in carve(r, [grow(GLASS_FLOOR, 1.0)]):
            c.floor(q, L1 + 0.05, (LAPIS, "#38568f", "#4668aa"), t=0.1, cell=3.0)
    for q in carve(grow(GLASS_FLOOR, 1.0), [grow(GLASS_FLOOR, -0.05)]):
        c.box(q[0], q[1], L1 - 0.2, L1 + 0.12, q[2], q[3], BRASS, material="metal")
    for sx in (1.0, -1.0):
        for z0, z1 in ((-30.0, -24.0), (-4.0, -0.6)):
            c.box(sx * 2.0, sx * 4.0, L1 - 0.1, L1 + 0.09, z0, z1, PORPHYRY)
        for z in (-26.0, -18.5, -9.5):
            c.box(sx * 9.4, sx * 12.4, L1 - 0.1, L1 + 0.09, z - 1.5, z + 1.5, SERPENTINE)
            c.box(sx * 10.2, sx * 11.6, L1 - 0.1, L1 + 0.12, z - 0.7, z + 0.7, BRASS, material="metal")
    # the glass: panes in a brass lattice, solid underfoot
    gx0, gx1, gz0, gz1 = GLASS_FLOOR
    c.box(gx0, gx1, L1 - 0.6, L1, gz0, gz1, "#bfe8f4", material="glass", alpha=0.22)
    for i in range(1, 4):
        u = gx0 + (gx1 - gx0) * i / 4.0
        v = gz0 + (gz1 - gz0) * i / 4.0
        c.box(u - 0.16, u + 0.16, L1 - 0.7, L1 + 0.06, gz0, gz1, BRASS, material="metal")
        c.box(gx0, gx1, L1 - 0.7, L1 + 0.05, v - 0.16, v + 0.16, BRASS, material="metal")
    c.lining(GLASS_FLOOR, VAULT, L1 - 0.6, ("#c8a060", "#bc9454"), cell=5.0)
    # the columns
    for p in k.sides:
        for z in (-29.0, -20.0, -11.4, 3.4):
            p.box(13.6, 17.2, L1, L1 + 1.0, z - 1.8, z + 1.8, STONE_DARK[0])
            p.cyl(15.4, L1 + 1.0, AISLE_Y - 1.7, z, 2.9, MARBLE[0])
            for v in (3.4, 5.6):
                p.cyl(15.4, L1 + v, L1 + v + 0.3, z, 3.1, BRASS, material="metal", collide=False)
            p.box(13.9, 16.9, AISLE_Y - 1.7, AISLE_Y - 1.1, z - 1.5, z + 1.5, STONE[2])
            p.box(13.5, 17.3, AISLE_Y - 1.1, AISLE_Y - 0.4, z - 1.9, z + 1.9, STONE[0])
            p.wall_lamp(16.9, L1 + 6.6, z, "x+", "g", 14.0)
        # keepers in stone along the walls, a light in the hand of each
        for z in (-25.0, 4.6):
            _keeper(p, 26.6, z, "x-")
        for z in (-32.6, -20.0, -13.0):
            p.wall_lamp(29.6, L1 + 6.4, z, "x-", "a", 15.0)
        for z in (-26.0, -14.0):
            p.board(13.55, 15.6, z, 9.0, 3.4, "hl_frieze", "x-", t=0.2)
        # the parapet round the stairs down, a lamp at each end of it
        rail(p, "x", WELL[3] + 0.5, 4.0, WELL[1] - 0.4, L1, 3.0, MARBLE[0])
        p.globe(25.2, WELL[3] + 1.4, L1, 5.0, "a")
        p.flight("x", 4.0, 24.0, WELL[2], WELL[3], UNDER, L1, STONE_DARK, solid=False)
        p.light(14.0, -2.0, -35.0, FLAME, 3.0, 17.0)
    c.wall("x", WELL[2] - 0.6, WELL[2] + 0.1, WELL[0], WELL[1], UNDER, L1, STONE_DARK[1], mix=STONE_DARK, cell=6.0, face="z+")
    c.wall("x", WELL[3] - 0.1, WELL[3] + 0.5, WELL[0], WELL[1], UNDER, L1 - 1.4, STONE_DARK[1], [(-4.0, 4.0, UNDER, VAULT - 0.6)],
           mix=STONE_DARK, cell=6.0, face="z-")
    c.box(-4.0, 4.0, UNDER - 2.0, UNDER, WELL[2], WELL[3], STONE_DARK[0], mix=STONE_DARK, cell=4.0, studs=True)
    for x in (-12.0, 0.0, 12.0):
        c.wall_lamp(x, (-0.8 if x else -7.4), WELL[2], "z+", "g", 17.0)
    c.light(0.0, 9.0, -35.0, FLAME, 2.6, 18.0)
    # the census
    c.board(0.0, L1 + 6.0, HALL[2] + 0.62, 13.0, 3.6, "LAMPS LIT TONIGHT 99 (OF 100)", "z+", "#20283f", "#ffd98a", t=0.4)
    # the great wheel of lamps over the glass (the client turns it)
    c.cyl(0.0, NAVE_Y - 3.4, NAVE_Y - 0.4, -14.0, 0.3, IRON, material="metal", collide=False)
    k.rig(c, "lamps_wheel", 0.0, NAVE_Y - 4.6, -14.0, r=6.2, n=12)
    c.light(0.0, 13.2, -14.0, FLAME, 4.6, 27.0)
    c.light(0.0, 1.0, -14.0, ROSE, 2.2, 14.0)
    for x, glow in ((-4.0, RUBY), (0.0, EMERALD), (4.0, SAPPHIRE)):
        c.light(x, VAULT + 1.0, -14.0, glow, 2.0, 12.0)


def _keeper(p: Put, x: float, z: float, face: str) -> None:
    """One of the old lightkeepers, in stone, twice life size, a lamp held
    up that nobody has let go out."""
    s = STONE
    w = {"x+": 1.0, "x-": -1.0}[face]
    p.box(x - 1.9, x + 1.9, L1, L1 + 1.4, z - 1.9, z + 1.9, STONE_DARK[0])
    y = L1 + 1.4
    p.box(x - 1.0, x + 1.0, y, y + 3.6, z - 1.5, z + 1.5, s[1])                       # the robe
    p.box(x - 0.8, x + 0.8, y + 3.6, y + 6.0, z - 1.3, z + 1.3, s[0])                 # the chest
    p.box(x - 0.6, x + 0.6, y + 6.2, y + 7.5, z - 0.65, z + 0.65, s[2])               # the head
    p.box(x - 0.75, x + 0.75, y + 7.3, y + 7.8, z - 0.8, z + 0.8, s[3], collide=False)
    p.box(min(x, x + w * 2.0), max(x, x + w * 2.0), y + 4.9, y + 5.6, z - 2.0, z - 1.3, s[0])
    p.box(x - 0.4, x + 0.4, y + 2.6, y + 5.8, z + 1.3, z + 2.0, s[0], collide=False)
    p.lantern(x + w * 1.9, y + 2.9, z - 1.65, 0.95, "g", BRASS)
    p.flame(x + w * 1.9, y + 3.7, z - 1.65, "g", 2.8, 14.0, 6.0)


def _hand(k: Key) -> None:
    """The hand: all there is left of the giant that stood here.  It has not
    let go of the fire in two thousand years; one of its fingertips lies
    where it fell.  The altar stands before its wrist."""
    c = k.c
    y = L5
    s = ("#e2dac8", "#d8cfbb", "#ebe4d5")
    c.box(-7.6, 7.6, y, y + 1.4, -33.0, -20.6, STONE_DARK[0], studs=True)
    c.box(-5.6, 5.6, y + 1.4, y + 3.0, -31.6, -22.6, s[1])
    c.box(-4.8, 4.8, y + 3.0, y + 8.6, -31.0, -23.4, s[0], mix=s, cell=5.0)
    # the palm, and the ball of the thumb
    c.box(-7.4, 7.4, y + 8.6, y + 13.0, -33.0, -20.4, s[0], mix=s, cell=6.0)
    c.box(5.4, 8.6, y + 9.6, y + 14.2, -28.4, -22.4, s[1])
    # four fingers along the back, curling in over the fire
    for i, (x, h) in enumerate(((-5.9, 0.80), (-2.0, 1.0), (2.0, 1.06), (5.9, 0.94))):
        w = 1.45
        y0 = y + 13.0
        a, b1, d = 7.0 * h, 6.2 * h, 4.6 * h
        c.box(x - w, x + w, y0, y0 + a, -33.8, -30.9, s[i % 3])
        c.box(x - w + 0.1, x + w - 0.1, y0 + a, y0 + a + b1, -33.2, -30.5, s[(i + 1) % 3])
        c.box(x - w - 0.14, x + w + 0.14, y0 + a - 0.4, y0 + a + 0.4, -34.0, -30.7, STONE_DARK[1])
        if i == 3:
            c.box(x - w + 0.5, x + w - 0.6, y0 + a + b1, y0 + a + b1 + 0.8, -32.8, -31.0, STONE_DARK[2])
            continue                        # (the one that lost its tip)
        c.box(x - w + 0.2, x + w - 0.2, y0 + a + b1, y0 + a + b1 + d, -31.9, -29.0, s[(i + 2) % 3])
        c.box(x - w + 0.05, x + w - 0.05, y0 + a + b1 - 0.35, y0 + a + b1 + 0.35, -33.4, -29.8, STONE_DARK[1])
        c.box(x - 0.8, x + 0.8, y0 + a + b1 + d - 2.4, y0 + a + b1 + d - 0.3, -32.06, -31.9, "#f6f0e2", collide=False)
    # the thumb, bent across the front
    c.box(7.4, 10.4, y + 12.4, y + 18.0, -27.8, -24.6, s[2])
    c.box(7.0, 9.8, y + 18.0, y + 22.6, -27.4, -24.8, s[0])
    c.box(7.2, 10.2, y + 17.6, y + 18.4, -28.0, -24.4, STONE_DARK[1])
    # the fallen fingertip, on the third terrace
    c.box(9.6, 13.0, L4, L4 + 3.0, -3.8, 0.2, s[1])
    c.box(13.0, 13.16, L4 + 0.7, L4 + 2.3, -3.0, -0.6, "#f6f0e2", collide=False)
    # the bowl, and the fire in it (the client's: it burns in the colour of whoever lit it)
    c.round("bowl", 0.0, y + 13.0, y + 16.4, -27.2, 9.0, VERDIGRIS, material="metal", collide=False)
    c.cyl(0.0, y + 13.0, y + 15.0, -27.2, 7.0, BRASS, material="metal")
    k.rig(c, "lamps_fire", 0.0, y + 16.0, -27.2, s=4.2, great=0)
    c.light(0.0, y + 21.0, -26.0, AMBER, 6.5, 62.0)
    c.light(0.0, y + 5.0, -19.0, FLAME, 2.6, 22.0)
    # blocks of broken stone to climb up to the palm by
    for sx in (1.0, -1.0):
        c.box(sx * 4.8, sx * 8.4, y, y + 5.4, -20.2, -16.8, STONE[1])
        c.box(sx * 8.4, sx * 11.0, y, y + 2.6, -19.6, -17.0, STONE[0])
    k.isle.idol(0.0, y, -12.0, colour=MARBLE[0])


# ================================================================== the village
def _street(k: Key) -> None:
    """Lamp Street, from each harbour to the Pharos's gate: setts between
    kerbs, no two lamps in a row alike; the lamplighters' yard and the night
    market on its south side; the harbour front."""
    for p in k.sides:
        p.floor((MOAT[1] + 1.0, 100.0, -10.4, 2.4), L1 + 0.06, SETT, t=0.1, cell=3.4)
        for z in (-10.8, 2.8):
            for lo, hi in ((MOAT[1] + 1.0, 62.0), (62.0, 78.0) if z > 0 else (62.0, 77.0), (78.0, 100.0) if z > 0 else (87.0, 100.0)):
                p.box(lo, hi, L1, L1 + 0.34, z - 0.4, z + 0.4, STONE[2])
        star, port = k.pick(p, "n", "r"), k.pick(p, "SAILORS WELCOME", "NO SMOKING NEAR MOTHS")
        p.street_lamp(54.0, -12.4, L1, 7.2, "g")
        p.globe(75.4, -12.2, L1, 5.8, "w")
        p.parlour(91.5, -12.6, L1, "g", 8.6)
        p.sidelight(99.0, -11.6, L1, star, 6.2)
        p.crook(58.0, 4.2, L1, 7.0, "a", 1.0)
        p.street_lamp(71.0, 4.2, L1, 7.2, "g")
        p.globe(84.6, 3.9, L1, 5.8, "w")
        p.sidelight(99.0, 3.6, L1, star, 6.2)
        # little lanterns strung over the street, from posts either side
        for x, hues in ((62.0, "rgabv"), (80.6, "nwpac")):
            for z in (-12.6, 4.6):
                p.cyl(x, L1, L1 + 11.6, z, 0.5, TIMBERS[1])
                p.round("sph", x, L1 + 11.5, L1 + 12.1, z, 0.6, BRASS, material="metal", collide=False)
            k.rig(p, "lamps_string", x, L1 + 11.4, -12.6, q=(x, L1 + 11.4, 4.6), hues=hues, sag=2.2)
            for i, h in enumerate(hues):
                z = -12.6 + 17.2 * (i + 0.5) / len(hues)
                p.light(x, L1 + 9.0, z, GLOWS[h][1], 1.5, 11.0)
        # ---- the lamplighters' yard: ladders, cans, three matches in case
        r = (51.5, 62.0, 6.0, 20.5)
        for axis, at, lo, hi in (("x", r[3], r[0], r[1]), ("z", r[1], 9.0, r[3] - 0.5)):
            for u in range(int(lo * 2), int(hi * 2), 5):
                a, b = u / 2.0, min(hi, u / 2.0 + 2.3)
                y = L1 + 2.0 + 0.5 * ((u // 5) % 2)
                if axis == "x":
                    p.box(a, b, L1, y, at - 0.5, at + 0.5, BRICK[(u // 5) % 3])
                else:
                    p.box(at - 0.5, at + 0.5, L1, y, a, b, BRICK[(u // 5) % 3])
        p.box(53.0, 60.4, L1, L1 + 2.4, 15.6, 18.8, "#c8b07a")                     # the block the matches stand in
        p.box(52.9, 60.5, L1 + 0.5, L1 + 1.5, 18.8, 18.98, "#7a4030", collide=False)
        for i, (x, h) in enumerate(((54.6, 10.4), (56.9, 12.0), (59.0, 9.2))):
            p.box(x - 0.55, x + 0.55, L1 + 2.4, L1 + h, 16.6, 17.7, "#e8d2a0")
            p.box(x - 0.85, x + 0.85, L1 + h, L1 + h + 2.4, 16.3, 18.0, (RED, "#3a70c8", RED)[i])
        p.board(56.7, L1 + 1.4, 15.53, 6.8, 1.5, "IN CASE OF DARKNESS STRIKE MATCH", "z-", "#7a2a22", "#ffe6b0", t=0.14)
        for z, h in ((8.0, 9.0), (9.6, 8.0)):
            p.bar((61.2, L1, z - 0.6), (61.4, L1 + h, z - 0.6), 0.22, TIMBERS[2])
            p.bar((61.2, L1, z + 0.6), (61.4, L1 + h, z + 0.6), 0.22, TIMBERS[2])
        for i in range(5):
            p.oilcan(53.2 + (i % 3) * 1.7, 7.4 + (i // 3) * 1.8, L1, (COPPER, BRASS, VERDIGRIS)[i % 3], 1.0)
        k.rig(p, "lamps_lighter", 56.5, L1, 11.5, lit=3.0, seed=int(p.sx + 2), w=3.2)
        # ---- the night market
        stalls = k.pick(p, (("SECOND-HAND STARS", "stars", "#2a3a7a"), ("MOONLIGHT BY THE JAR", "jars", "#5a3a7a"),
                            ("WICKS WICKS WICKS", "wicks", "#7a3a2a")),
                        (("SHADOWS MENDED", "wicks", "#3a5a4a"), ("GLOW-WORMS 2 A PENNY", "jars", "#7a5a2a"),
                         ("STARS, SLIGHTLY FALLEN", "stars", "#2a3a7a")))
        for i, (text, kind, cloth) in enumerate(stalls):
            _stall(p, 67.6 + i * 12.0, 9.8, L1, text, kind, cloth)
        p.box(64.6, 66.4, L1, L1 + 1.4, 17.4, 20.4, TIMBERS[2])
        for x, z in ((72.6, 19.4), (75.6, 18.6), (96.4, 18.6), (98.0, 15.4)):
            p.barrel(x, z, L1)
        p.crate(90.0, 18.8, 2.8, L1)
        p.crate(92.9, 19.2, 2.2, L1)
        p.jar(90.0, 18.8, L1 + 2.8, "a", 0.9)
        p.post_sign(75.4, 5.6, port, "z-", 5.4, 1.9, post=3.6, y=L1)
        # ---- the harbour front
        for z in (-31.0, -22.0, -8.0, 8.0, 22.0, 31.0):
            p.cyl(110.6, L0, L0 + 1.7, z, 1.5, IRON, material="metal")
            p.cyl(110.6, L0 + 1.7, L0 + 2.1, z, 2.0, IRON, material="metal")
        for z in (-9.4, 9.4):
            p.crook(103.0, z, L0, 7.4, "g", 1.0)
        p.brazier(109.0, 0.0, L0, 0.9)
        for x, z, s in ((103.4, -27.0, 3.0), (106.6, -28.0, 2.4), (103.6, -23.6, 2.4), (104.0, 27.4, 3.0), (107.0, 26.0, 2.2)):
            p.crate(x, z, s, L0)
        p.crate(103.4, -27.0, 2.2, L0 + 3.0, TIMBERS[0])
        for x, z in ((108.0, 29.6), (105.0, 31.4), (109.0, -31.6)):
            p.barrel(x, z, L0)
        # nets hung up to dry, glass floats in them alight
        for z in (-3.6, 3.6):
            p.cyl(105.4, L0, L0 + 6.6, z, 0.5, TIMBER)
        p.box(105.3, 105.5, L0 + 6.0, L0 + 6.3, -3.6, 3.6, TIMBER, collide=False)
        for i, h in enumerate("cbngc"):
            p.round("sph", 105.4, L0 + 4.6 - (i % 2), L0 + 5.8 - (i % 2), -2.6 + i * 1.3, 1.2, GLOWS[h][0], material="neon", collide=False)
            p.bar((105.4, L0 + 5.8 - (i % 2), -2.6 + i * 1.3), (105.4, L0 + 6.2, -2.6 + i * 1.3), 0.08, "#c8b088")
        p.flame(105.4, L0 + 5.0, 0.0, "c", 2.4, 14.0, 7.0)
        p.post_sign(104.6, -17.2 if p.sx > 0 else 17.2, "MIND THE GLOW", "x+", 4.6, 1.8, y=L0)


def _stall(p: Put, x: float, z: float, y: float, text: str, kind: str, cloth: str) -> None:
    """One of the night market's stalls, its counter to the street."""
    w, d = 3.6, 2.0
    for u in (-w, w):
        for v in (-d, d):
            p.cyl(x + u, y, y + (8.62 if v < 0 else 8.02), z + v, 0.4, TIMBERS[1])
    pale = "#efe6d2"
    for i in range(6):
        u0, u1 = x - w - 0.6 + i * (2.0 * w + 1.2) / 6.0, x - w - 0.6 + (i + 1) * (2.0 * w + 1.2) / 6.0
        p.box(u0, u1, y + 8.7, y + 9.0, z - d - 1.4, z - 0.4, cloth if i % 2 else pale, collide=False)
        p.box(u0, u1, y + 8.1, y + 8.7, z - 0.4, z + d + 0.6, cloth if i % 2 else pale, collide=False)
        p.box(u0, u1, y + 7.9, y + 8.7, z - d - 1.5, z - d - 1.4, pale if i % 2 else cloth, collide=False)
    p.box(x - w, x + w, y, y + 2.6, z - d + 0.2, z - d + 1.8, TIMBERS[0])
    p.box(x - w - 0.2, x + w + 0.2, y + 2.6, y + 2.9, z - d, z - d + 2.0, PLANKS[0])
    p.board(x, y + 1.5, z - d + 0.12, 6.4, 1.6, text, "z-", "#20283f", "#ffd98a", t=0.16)
    top = y + 2.9
    zz = z - d + 1.0
    if kind == "stars":
        for i in range(9):
            u = x - 3.0 + i * 0.75
            c = ("#e8d890", "#d8e0f8", "#e8b060")[i % 3]
            part = p.round("star", u, top + 0.05 + (i % 2) * 0.35, top + 0.95 + (i % 2) * 0.35, zz + (0.35 if i % 2 else -0.25), 0.95, c,
                           depth=0.24, material="neon", collide=False)
            part["r"] = [0.0, 0.3 * (i % 3 - 1), 0.2 * (i % 2)]
        p.flame(x, y + 5.6, z - 0.2, "w", 2.8, 13.0, 6.0, count=False)
    elif kind == "jars":
        for i in range(6):
            u = x - 2.9 + i * 1.16
            g = ("b", "v", "c", "b", "n", "c")[i]
            p.cyl(u, top, top + 0.7, zz, 0.42, GLOWS[g][0], material="neon", collide=False)
            p.cyl(u, top, top + 1.3, zz, 0.84, GLASS, material="glass", alpha=0.32, collide=False)
            p.cyl(u, top + 1.3, top + 1.5, zz, 0.7, IRON, material="metal", collide=False)
        p.flame(x, y + 5.2, z - 0.2, "b", 2.8, 13.0, 6.0, count=False)
    else:
        for i in range(8):
            u = x - 3.0 + i * 0.86
            h = 0.7 + 0.45 * ((i * 5) % 4)
            p.cyl(u, top, top + h, zz + 0.3 * (i % 2), 0.5, ("#f8eed6", RED, "#5a8ad8", YELLOW, "#c86ab0")[i % 5], collide=False)
            p.round("teardrop", u, top + h, top + h + 0.5, zz + 0.3 * (i % 2), 0.24, GLOWS["a"][0], material="neon", collide=False)
        p.flame(x, y + 5.2, z - 0.2, "a", 2.8, 13.0, 6.0, count=False)
    p.hung(x, z + 0.9, y + 8.1, 0.6, "g", 0.8, 13.0, 2.6)


def _tavern(k: Key) -> None:
    """The Snuffed Wick (and over the water the Trimmed Wick): where the
    keepers drink by day.  By night it is nearly dark in there, and that is
    how they like it."""
    x0, x1, z0, z1 = TAVERN
    y, top = L1, 12.8
    for p in k.sides:
        inside = (x0 + 1.0, x1 - 1.0, z0 + 1.0, z1 - 1.0)
        p.room(inside, y - 0.2, top, (0.30, 0.24, 0.30))
        gaps = {"z+": [(62.0, 70.0, y, y + 8.6), (57.6, 60.6, y + 2.6, y + 6.6), (71.6, 74.6, y + 2.6, y + 6.6)],
                "x+": [(-28.0, -20.0, y, y + 8.6)], "x-": [(-31.0, -27.0, y + 2.6, y + 6.6), (-21.0, -17.0, y + 2.6, y + 6.6)]}
        p.walls(TAVERN, y, top, PLASTER, ("#a07850", "#94703c", "#ac8458"), gaps=gaps)
        p.floor(inside, y + 0.25, PLANKS, cell=3.0)
        p.floor((62.0, 70.0, z1 - 1.0, z1 + 0.6), y + 0.25, STONE)
        p.floor((x1 - 1.0, x1 + 0.6, -28.0, -20.0), y + 0.25, STONE)
        p.ceiling(inside, top - 0.4, TIMBERS)
        for z in (-31.0, -26.0, -21.0, -16.0):
            p.box(inside[0], inside[1], top - 1.1, top - 0.4, z - 0.35, z + 0.35, TIMBER)
        # panes, and timbers on the face of it
        for a, c in ((57.6, 60.6), (71.6, 74.6)):
            p.box(a, c, y + 2.6, y + 6.6, z1 - 0.6, z1 - 0.4, "#ffce84", material="glass", alpha=0.4)
            p.box((a + c) / 2.0 - 0.12, (a + c) / 2.0 + 0.12, y + 2.6, y + 6.6, z1 - 0.66, z1 - 0.34, TIMBER, collide=False)
            p.box(a - 0.4, c + 0.4, y + 2.1, y + 2.6, z1, z1 + 0.18, TIMBER, collide=False)
        for a, c in ((-31.0, -27.0), (-21.0, -17.0)):
            p.box(x0 + 0.4, x0 + 0.6, y + 2.6, y + 6.6, a, c, "#ffce84", material="glass", alpha=0.4)
        for x in (56.6, 61.4, 70.6, 75.4):
            p.box(x - 0.4, x + 0.4, y, top, z1, z1 + 0.18, TIMBER, collide=False)
        for x in (61.4, 70.6):
            p.box(x - 0.5, x + 0.5, y, y + 9.0, z1, z1 + 0.6, TIMBER)
        p.box(60.9, 71.1, y + 9.0, y + 9.7, z1, z1 + 0.6, TIMBER)
        # upstairs: jettied out over the street, every window but one alight
        p.walls((x0 - 0.7, x1 + 0.7, z0, z1 + 0.9), top, top + 6.4, PLASTER, (), t=1.0)
        for x in (56.0, 61.0, 66.0, 71.0, 76.0):
            p.box(x - 0.35, x + 0.35, top, top + 6.4, z1 + 0.9, z1 + 1.15, TIMBER, collide=False)
        for y1 in (top, top + 5.8):
            p.box(x0 - 0.9, x1 + 0.9, y1, y1 + 0.6, z1 + 0.9, z1 + 1.2, TIMBER, collide=False)
        for i, x in enumerate((58.5, 63.5, 68.5, 73.5)):
            p.window(x, top + 3.3, z1 + 0.9, 2.4, 3.0, "z+", "o" if i == 1 else "ggag"[i], deep=True, sill=TIMBER)
        for z in (-30.0, -23.0, -17.0):
            p.window(x1 + 0.7, top + 3.3, z, 2.4, 3.0, "x+", "g" if z < -20 else "a", deep=True, sill=TIMBER)
            p.window(x0 - 0.7, top + 3.3, z, 2.4, 3.0, "x-", "a", deep=True, sill=TIMBER)
        p.slab((x0 - 1.4, x1 + 1.4, z0, z1 + 1.6), top + 6.9, 0.5, SLATE[1])
        for i in range(5):
            f = i * 1.9
            p.box(x0 - 1.0 + f, x1 + 1.0 - f, top + 6.9 + i * 1.3, top + 8.2 + i * 1.3, z0 + 0.4 + f * 1.1, z1 + 1.2 - f * 1.1,
                  SLATE[i % 3], mix=SLATE, cell=5.0)
        p.box(59.0, 61.6, top + 6.9, top + 15.4, -31.4, -28.8, BRICK[0], mix=BRICK, cell=3.0)
        p.box(58.7, 61.9, top + 15.4, top + 16.0, -31.7, -28.5, BRICK[1])
        k.rig(p, "lamps_smoke", 60.3, top + 16.0, -30.1, lit=2.0, s=1.2, seed=int(p.sx + 3))
        # the sign over the door: a snuffer coming down on a candle
        p.board(66.0, y + 10.9, z1 + 0.5, 9.6, 2.0, k.pick(p, "THE TRIMMED WICK", "THE SNUFFED WICK"), "z+", "#2a1c2c", "#ffcf7a", t=0.5)
        p.box(71.8, 72.1, y + 11.6, y + 11.9, z1 + 0.9, z1 + 4.4, IRON, material="metal", collide=False)
        p.cyl(71.95, y + 7.0, y + 8.8, z1 + 3.4, 0.9, CREAM, collide=False)
        p.round("teardrop", 71.95, y + 8.8, y + 9.7, z1 + 3.4, 0.5, GLOWS["a"][0], material="neon", collide=False)
        p.cyl(71.95, y + 6.8, y + 7.0, z1 + 3.4, 1.5, BRASS, material="metal", collide=False)
        p.box(71.88, 72.02, y + 9.8, y + 11.52, z1 + 3.33, z1 + 3.47, IRON, material="metal", collide=False)
        p.round("cone", 71.95, y + 9.6, y + 11.2, z1 + 3.4, 1.5, BRASS, material="metal", collide=False)
        p.box(71.88, 72.02, y + 7.0, y + 11.52, z1 + 2.55, z1 + 2.69, IRON, material="metal", collide=False)
        p.box(71.88, 72.02, y + 6.7, y + 6.84, z1 + 2.55, z1 + 3.6, IRON, material="metal", collide=False)
        p.flame(71.95, y + 9.2, z1 + 3.4, "a", 2.8, 14.0, 6.5, True)
        p.wall_lamp(61.4, y + 6.2, z1 + 0.6, "z+", "g", 15.0)
        # ---- inside: the bar along the west, bottles alight behind it
        p.box(59.4, 61.0, y + 0.25, y + 3.5, -32.0, -18.4, TIMBERS[1])
        p.box(59.1, 61.3, y + 3.5, y + 3.8, -32.4, -18.0, PLANKS[2])
        p.box(57.0, 57.8, y + 0.25, y + 8.4, -32.0, -19.0, TIMBER)
        for i, v in enumerate((3.6, 5.4, 7.2)):
            p.box(57.8, 58.3, y + v - 0.16, y + v, -31.8, -19.2, PLANKS[1], collide=False)
            for j in range(9):
                g = "nagrbvpca"[(i * 4 + j) % 9]
                p.cyl(58.05, y + v, y + v + 0.9 + 0.2 * (j % 2), -31.2 + j * 1.36, 0.4, GLOWS[g][0], material="neon", collide=False)
        p.light(58.6, y + 5.6, -25.4, ROSE, 1.6, 10.0)
        for z in (-29.6, -26.0, -22.4):
            p.cyl(62.3, y + 0.25, y + 2.2, z, 1.2, TIMBERS[2])
        for i, z in enumerate((-31.0, -20.6)):
            p.candles(60.2, z, y + 3.8, 2, count=True)
        # tables, a candle on each, and the fire
        for x, z in ((66.2, -31.6), (72.2, -31.8), (65.6, -26.0)):
            p.cyl(x, y + 0.25, y + 2.6, z, 0.8, TIMBER)
            p.cyl(x, y + 2.6, y + 2.9, z, 3.6, PLANKS[0])
            p.jar(x, z, y + 2.9, "a", 0.8)
            for dx in (-2.4, 2.4):
                p.cyl(x + dx, y + 0.25, y + 1.8, z, 1.3, TIMBERS[0])
        p.hung(68.4, -24.0, top - 0.4, 0.9, "a", 1.1, 16.0, 3.0)
        p.hung(68.4, -17.4, top - 0.4, 0.9, "g", 1.0, 15.0, 2.8)
        p.board(74.96, y + 5.4, -17.0, 4.6, 2.6, "LIGHTS OUT MEANS LIGHTS OUT", "x-", "#2a1c2c", "#ffcf7a", t=0.16)
        half = math.pi / 2.0
        k.rig(p, "lamps_drinkers", 66.2, y + 0.25, -31.6, lit=3.4, seed=int(p.sx + 2), spots=[
            (63.8, y + 0.25, -31.6, half, "sit"), (68.6, y + 0.25, -31.6, -half, "sit"), (74.6, y + 0.25, -31.8, -half, "sit"),
            (62.3, y + 0.25, -26.0, -half, "stool"), (58.9, y + 0.25, -25.0, half, "bar")])
        # ---- next door: the chandlers
        _chandlers(k, p)


def _chandlers(k: Key, p: Put) -> None:
    y = L1
    r = (88.0, 99.0, -35.8, -15.0)
    inside = (89.0, 98.0, -25.0, -16.0)
    p.room((88.8, 98.2, -25.0, -15.0), y - 0.2, y + 9.4, (0.30, 0.26, 0.36))
    p.walls((r[0], r[1], -26.0, r[3]), y, y + 9.6, BRICK, PLASTER, gaps={"z+": [(89.5, 97.5, y, y + 8.6)]})
    p.box(r[0], r[1], y, y + 9.6, r[2], -26.0, BRICK[0], mix=BRICK, cell=5.0)
    p.floor((r[0] + 1.0, r[1] - 1.0, -25.0, -15.4), y + 0.25, ("#8a5a4a", "#7e5040"), cell=2.4)
    p.ceiling((r[0] + 1.0, r[1] - 1.0, -25.0, -16.0), y + 9.2, PLASTER)
    p.slab((r[0] - 0.5, r[1] + 0.5, r[2], r[3] + 0.5), y + 10.2, 0.6, STONE[1])
    p.walls((r[0] - 0.2, r[1] + 0.2, r[2] + 0.2, r[3] + 0.2), y + 10.2, y + 11.4, BRICK, (), t=0.8)
    # candles all round the walls, a rainbow of them
    for i, v in enumerate((3.0, 5.2)):
        p.box(89.2, 97.8, y + v - 0.2, y + v, -24.8, -23.6, PLANKS[0])
        for j in range(10):
            g = RAINBOW[j % 8]
            h = 0.9 + 0.4 * ((i + j) % 3)
            p.cyl(89.7 + j * 0.84, y + v, y + v + h, -24.2, 0.5, GLOWS[g][0], material="neon", collide=False)
    p.box(94.6, 97.6, y + 0.25, y + 3.2, -22.6, -18.4, TIMBERS[0])
    p.candles(96.0, -20.6, y + 3.2, 5)
    p.box(89.2, 90.4, y + 0.25, y + 3.0, -22.8, -18.0, TIMBERS[2])
    p.candles(89.8, -20.4, y + 3.0, 3, RED)
    p.hung(93.4, -19.6, y + 9.2, 0.9, "w", 1.0, 15.0, 3.0)
    p.light(93.4, y + 5.0, -23.0, VIOLET, 1.4, 9.0)
    # the biggest candle they ever made, over the door
    p.board(93.5, y + 10.2, r[3] + 0.6, 10.4, 1.5, k.pick(p, "WICKS & DAUGHTER, CHANDLERS", "DIP & SONS, CHANDLERS"), "z+", "#7a2a22", "#ffe6b0")
    p.cyl(93.5, y + 11.4, y + 17.2, -20.0, 3.2, CREAM)
    p.round("teardrop", 93.5, y + 17.3, y + 20.3, -20.0, 1.7, GLOWS["a"][0], material="neon", collide=False)
    p.cyl(93.5, y + 17.0, y + 17.5, -20.0, 0.3, BLACK, collide=False)
    p.flame(93.5, y + 18.8, -20.0, "a", 3.8, 24.0, 12.0, True)


def _rows(k: Key) -> None:
    """The keepers' rows: on each terrace two houses, and nobody who lives
    in them can think of anything but lamps."""
    for p in k.sides:
        # ---- the lower row: a lampshade, and a box of matches
        for x in (64.0, 73.6, 90.6, 104.0):
            p.crook(x, -37.6, L2, 6.6, "g" if x < 80 else "a", -1.0 if x > 100 else 1.0)
        p.floor((60.0, 77.0, -45.0, -40.0), L2 + 0.08, SETT, t=0.14, cell=3.4)
        p.floor((87.0, 107.0, -45.0, -40.0), L2 + 0.08, SETT, t=0.14, cell=3.4)
        _lampshade_house(k, p)
        _matchbox_house(k, p)
        # ---- the upper row: a storm lantern, and the house of the keeper who is afraid of the dark
        for x in (63.6, 74.0, 91.0, 103.0):
            p.crook(x, -59.6, L3, 6.6, "a" if x < 80 else "g", -1.0 if x > 100 else 1.0)
        p.floor((60.0, 77.0, -66.0, -61.4), L3 + 0.08, SETT, t=0.14, cell=3.4)
        p.floor((87.0, 105.0, -66.0, -61.4), L3 + 0.08, SETT, t=0.14, cell=3.4)
        _storm_lantern_house(k, p)
        _night_light_house(k, p)
        # gardens between them, washing on a line
        for r, y in (((61.0, 62.6, -57.0, -47.0), L2), ((106.4, 107.8, -57.0, -47.0), L2)):
            p.box(r[0], r[1], y, y + 1.8, r[2], r[3], HEDGE[0], mix=HEDGE, cell=2.6)


def _lampshade_house(k: Key, p: Put) -> None:
    """A round little house under a great pleated lampshade, fringe and all."""
    x, z, y = 68.6, -50.7, L2
    p.cyl(x, y, y + 0.6, z, 13.4, STONE_DARK[0])
    p.box(x - 5.0, x + 5.0, y + 0.6, y + 8.0, z - 4.6, z + 4.6, PLASTER[0], mix=PLASTER, cell=4.0)
    for dx in (-5.0, 5.0):
        for dz in (-4.6, 4.6):
            p.box(x + dx - 0.4, x + dx + 0.4, y + 0.6, y + 8.0, z + dz - 0.4, z + dz + 0.4, BRASS, material="metal")
    p.door(x, y + 0.6, z + 4.6, 3.0, 5.6, "z+", k.pick(p, "#3f6fb0", "#b0483f"))
    for dx in (-3.4, 3.4):
        p.window(x + dx, y + 4.2, z + 4.6, 1.8, 2.6, "z+", "g")
    for s in ("x+", "x-"):
        w = 1.0 if s == "x+" else -1.0
        p.window(x + w * 5.0, y + 4.4, z, 2.6, 2.6, s, "a")
    # the shade, tier by tier, alight from inside, its fringe hanging
    cols = k.pick(p, ("#c98f55", "#c08650", "#b27a48", "#a26d40", "#8e5e38", "#7a4f30"),
                  ("#c4786c", "#ba6e64", "#ab635b", "#9a5852", "#874c48", "#73403e"))
    for i in range(6):
        w = 8.4 - i * 0.86
        p.box(x - w, x + w, y + 7.6 + i * 1.3, y + 8.9 + i * 1.3, z - w * 0.84, z + w * 0.84, cols[i], material="neon")
        p.box(x - w - 0.08, x + w + 0.08, y + 7.5 + i * 1.3, y + 7.66 + i * 1.3, z - w * 0.84 - 0.08, z + w * 0.84 + 0.08, "#8a5a34")
    p.box(x - 8.6, x + 8.6, y + 7.3, y + 7.5, z - 7.2, z + 7.2, BRASS, material="metal")
    for i in range(12):
        u = -8.2 + i * 16.4 / 11.0
        for v in (-7.1, 7.1):
            p.box(x + u - 0.16, x + u + 0.16, y + 6.5, y + 7.3, z + v - 0.1, z + v + 0.1, "#e8c070", collide=False)
    for i in range(10):
        v = -6.4 + i * 12.8 / 9.0
        for u in (-8.5, 8.5):
            p.box(x + u - 0.1, x + u + 0.1, y + 6.5, y + 7.3, z + v - 0.16, z + v + 0.16, "#e8c070", collide=False)
    p.cyl(x, y + 15.4, y + 16.4, z, 1.2, BRASS, material="metal")
    p.round("sph", x, y + 16.2, y + 17.8, z, 1.6, BRASS, material="metal", collide=False)
    p.flame(x, y + 6.0, z + 6.4, "g", 4.2, 21.0, 12.0, pool=0.9)
    p.light(x + 7.0, y + 6.0, z, FLAME, 2.6, 14.0)
    p.light(x - 7.0, y + 6.0, z, FLAME, 2.6, 14.0)


def _matchbox_house(k: Key, p: Put) -> None:
    """Somebody's home in a matchbox: the drawer half open for a balcony,
    matches for beams."""
    x0, x1, z0, z1, y = 90.0, 105.4, -57.6, -47.0, L2
    top = y + 10.2
    p.room((x0 + 0.8, x1 - 0.8, z0 + 0.8, z1 - 0.8), y - 0.2, top, (0.30, 0.26, 0.32))
    p.walls((x0, x1, z0, z1), y, top, ("#c0a068", "#b89860"), ("#d8c090", "#d0b888"), t=0.8,
            gaps={"z+": [(98.4, 104.0, y, y + 8.2)], "x-": [(-54.6, -50.4, y + 2.8, y + 6.4)]})
    p.floor((x0 + 0.8, x1 - 0.8, z0 + 0.8, z1 - 0.3), y + 0.25, PLANKS, cell=3.0)
    p.ceiling((x0 + 0.8, x1 - 0.8, z0 + 0.8, z1 - 0.8), top - 0.4, ("#d8c090",))
    p.slab((x0, x1, z0, z1), top + 0.7, 0.7, "#c0a068")
    p.box(x0 + 0.38, x0 + 0.5, y + 2.8, y + 6.4, -54.6, -50.4, "#ffce84", material="glass", alpha=0.4)
    # the striker down each side, the label on the front and the top
    p.box(x1, x1 + 0.16, y + 1.2, top - 1.2, z0 + 0.8, z1 - 0.8, "#6a3a30", collide=False)
    p.box(x0 - 0.16, x0, y + 7.4, top - 0.6, z0 + 0.8, z1 - 0.8, "#6a3a30", collide=False)
    p.board(93.6, y + 5.6, z1 + 0.08, 7.0, 6.6, "hl_matchbox", "z+", "#c0a068", t=0.16)
    # the drawer, slid out over the west end for a balcony with a bed on it
    p.box(x0 - 0.2, x1 - 3.0, top + 0.7, top + 1.0, z0 + 0.6, z1 - 0.6, "#e8dcc0", mix=("#e8dcc0", "#ded2b6"), cell=5.0, studs=True)
    for a, c, d, e in ((x0 - 0.2, x1 - 3.0, z0 + 0.6, z0 + 1.0), (x0 - 0.2, x1 - 3.0, z1 - 1.0, z1 - 0.6), (x1 - 3.4, x1 - 3.0, z0 + 1.0, z1 - 1.0)):
        p.box(a, c, top + 1.0, top + 3.2, d, e, "#d8cba8")
    for i in range(4):
        z = z0 + 2.2 + i * 1.5
        p.box(93.0 + 0.3 * i, 100.0 + 0.3 * i, top + 1.0, top + 1.8, z - 0.4, z + 0.4, "#e8d2a0")
        p.box(100.0 + 0.3 * i, 101.6 + 0.3 * i, top + 0.95, top + 1.95, z - 0.55, z + 0.55, (RED, "#3a70c8")[i % 2])
    p.jar(91.6, -51.0, top + 1.0, "g", 1.1)
    # indoors: match-beams, a cotton-reel table, a bed in a smaller matchbox
    for x in (94.0, 98.0, 102.0):
        p.box(x - 0.3, x + 0.3, top - 1.1, top - 0.5, z0 + 0.8, z1 - 1.8, "#e8d2a0", collide=False)
        p.box(x - 0.42, x + 0.42, top - 1.2, top - 0.42, z1 - 1.8, z1 - 0.9, RED, collide=False)
    p.box(91.2, 96.4, y + 0.25, y + 1.9, -56.4, -53.0, "#b89860")
    p.box(91.5, 96.1, y + 1.9, y + 2.4, -56.1, -53.3, "#5a7ab8")
    p.box(91.6, 92.8, y + 2.4, y + 2.8, -55.8, -53.6, WHITE)
    p.cyl(100.4, y + 0.25, y + 0.7, -54.2, 3.0, TIMBERS[2])
    p.cyl(100.4, y + 0.7, y + 2.1, -54.2, 2.0, "#c84a5a")
    p.cyl(100.4, y + 2.1, y + 2.6, -54.2, 3.0, TIMBERS[2])
    p.jar(100.4, -54.2, y + 2.6, "a", 0.9)
    p.hung(97.0, -51.4, top - 0.4, 0.8, "g", 0.9, 15.0, 3.0)
    p.wall_lamp(97.6, y + 6.0, z1, "z+", "g", 14.0)


def _storm_lantern_house(k: Key, p: Put) -> None:
    """A house in a storm lantern, as tall as the terrace above it."""
    x, z, y = 68.6, -73.4, L3
    p.box(x - 6.0, x + 6.0, y, y + 1.0, z - 5.8, z + 5.8, IRON, material="metal")
    p.cyl(x, y + 1.0, y + 7.4, z, 11.0, k.pick(p, "#3f7f86", "#8a4a3a"), material="metal")
    p.box(x - 4.4, x + 4.4, y + 1.0, y + 7.0, z - 4.4, z + 4.4, IRON, material="metal")
    p.box(x - 1.9, x + 1.9, y + 1.0, y + 7.0, z + 4.4, z + 5.6, TIMBERS[0])
    p.door(x, y + 1.0, z + 5.6, 2.6, 5.2, "z+", YELLOW)
    p.cyl(x, y + 7.4, y + 8.2, z, 8.4, BRASS, material="metal")
    p.cyl(x, y + 8.2, y + 17.6, z, 7.4, GLASS, material="glass", alpha=0.26)
    p.cyl(x, y + 8.2, y + 9.6, z, 2.2, BRASS, material="metal")
    p.round("teardrop", x, y + 9.6, y + 15.4, z, 3.2, GLOWS["g"][0], material="neon", collide=False)
    # the wire cage round the chimney
    for dx, dz in ((-4.3, -4.3), (4.3, -4.3), (-4.3, 4.3), (4.3, 4.3)):
        p.box(x + dx - 0.28, x + dx + 0.28, y + 7.4, y + 20.4, z + dz - 0.28, z + dz + 0.28, IRON, material="metal")
    for v in (11.2, 14.6):
        for a, c, d, e in ((-4.3, 4.3, -4.42, -4.18), (-4.3, 4.3, 4.18, 4.42), (-4.42, -4.18, -4.3, 4.3), (4.18, 4.42, -4.3, 4.3)):
            p.box(x + a, x + c, y + v, y + v + 0.24, z + d, z + e, IRON, material="metal")
    p.cyl(x, y + 17.6, y + 18.6, z, 9.6, k.pick(p, "#3f7f86", "#8a4a3a"), material="metal")
    p.round("hemi", x, y + 18.6, y + 21.2, z, 7.4, k.pick(p, "#4a8f96", "#9a5a48"), material="metal", collide=False)
    p.cyl(x, y + 21.0, y + 22.6, z, 2.6, IRON, material="metal")
    p.bar((x - 4.6, y + 20.0, z), (x, y + 26.0, z), 0.3, IRON, material="metal")
    p.bar((x + 4.6, y + 20.0, z), (x, y + 26.0, z), 0.3, IRON, material="metal")
    p.flame(x, y + 12.4, z, "g", 5.6, 36.0, 19.0, True, pool=0.0)
    p.light(x, y + 5.0, z + 8.6, FLAME, 2.4, 15.0)


def _night_light_house(k: Key, p: Put) -> None:
    """The keeper in this one is afraid of the dark.  It is the brightest
    room on the key, and there is still a night light."""
    x0, x1, z0, z1, y = 89.6, 104.4, -79.6, -67.4, L3
    top = y + 9.8
    p.room((x0 + 0.9, x1 - 0.9, z0 + 0.9, z1 - 0.9), y - 0.2, top, (0.66, 0.54, 0.44))
    p.walls((x0, x1, z0, z1), y, top, STONE, ("#e8c8c0", "#e2beb6"), t=0.9,
            gaps={"z+": [(94.0, 100.0, y, y + 8.2), (90.8, 93.0, y + 2.8, y + 6.0), (101.0, 103.2, y + 2.8, y + 6.0)],
                  "x-": [(-76.4, -73.4, y + 2.8, y + 6.0)]})
    p.floor((x0 + 0.9, x1 - 0.9, z0 + 0.9, z1 - 0.3), y + 0.25, PLANKS, cell=3.0)
    p.ceiling((x0 + 0.9, x1 - 0.9, z0 + 0.9, z1 - 0.9), top - 0.4, ("#4a5a9a",))
    for i in range(9):
        p.round("star", x0 + 2.0 + (i * 5.3) % 11.0, top - 0.62, top - 0.4, z0 + 1.8 + (i * 3.7) % 8.6, 0.9, "#d8cc80", depth=0.14,
                material="neon", collide=False)
    for a, c in ((90.8, 93.0), (101.0, 103.2)):
        p.box(a, c, y + 2.8, y + 6.0, z1 - 0.5, z1 - 0.36, "#ffdf9c", material="glass", alpha=0.45)
        p.box((a + c) / 2.0 - 0.1, (a + c) / 2.0 + 0.1, y + 2.8, y + 6.0, z1 - 0.56, z1 - 0.3, TIMBER, collide=False)
    p.box(x0 + 0.36, x0 + 0.5, y + 2.8, y + 6.0, -76.4, -73.4, "#ffdf9c", material="glass", alpha=0.45)
    # a snuffer for a roof (it has never been used)
    p.slab((x0 - 0.8, x1 + 0.8, z0, z1 + 0.8), top + 0.6, 0.6, SLATE[1])
    for i in range(6):
        f = i * 1.08
        p.box(x0 - 0.2 + f, x1 + 0.2 - f, top + 0.6 + i * 1.5, top + 2.1 + i * 1.5, z0 + 0.4 + f * 0.86, z1 + 0.2 - f * 0.86,
              ("#c89a3c", "#d6a844")[i % 2], material="metal")
    p.round("sph", 97.0, top + 9.4, top + 10.9, (z0 + z1) / 2.0, 1.5, BRASS, material="metal", collide=False)
    # the bed, somebody under the blanket; a bear; the night light by it
    p.box(91.2, 95.0, y + 0.25, y + 1.8, -78.4, -72.0, TIMBERS[0])
    p.box(91.2, 95.0, y + 1.8, y + 4.6, -78.7, -78.2, TIMBERS[1])
    p.box(91.4, 94.8, y + 1.8, y + 2.4, -78.2, -72.2, WHITE)
    k.rig(p, "lamps_afraid", 93.1, y + 2.4, -75.0, lit=1.0, seed=int(p.sx + 2))
    p.box(96.0, 97.8, y + 0.25, y + 2.4, -78.4, -76.6, TIMBERS[2])
    p.cyl(96.9, y + 2.4, y + 4.2, -77.5, 0.9, WHITE)
    p.cyl(96.9, y + 2.9, y + 3.3, -77.5, 0.94, RED, collide=False)
    p.cyl(96.9, y + 4.2, y + 4.8, -77.5, 0.7, GLOWS["g"][0], material="neon", collide=False)
    p.round("cone", 96.9, y + 4.8, y + 5.4, -77.5, 0.9, RED, collide=False)
    p.flame(96.9, y + 4.5, -77.5, "g", 2.6, 12.0, 5.0)
    for i, (x, z, g) in enumerate(((91.8, -69.4, "w"), (102.6, -77.6, "p"), (102.8, -73.4, "g"), (102.6, -69.8, "a"))):
        p.box(x - 0.9, x + 0.9, y + 0.25, y + 2.2, z - 0.9, z + 0.9, TIMBERS[i % 3])
        p.jar(x, z, y + 2.2, g, 1.0)
    p.hung(97.0, -72.0, top - 0.4, 0.8, "w", 1.0, 16.0, 3.2)
    # the bear
    bx, bz = 101.2, -76.0
    p.box(bx - 0.7, bx + 0.7, y + 0.25, y + 1.7, bz - 0.5, bz + 0.5, "#a87040")
    p.box(bx - 0.55, bx + 0.55, y + 1.7, y + 2.7, bz - 0.5, bz + 0.5, "#a87040")
    for dx in (-0.5, 0.5):
        p.box(bx + dx - 0.2, bx + dx + 0.2, y + 2.6, y + 3.0, bz - 0.2, bz + 0.2, "#a87040", collide=False)
        p.box(bx + dx - 0.25, bx + dx + 0.25, y + 0.25, y + 0.75, bz + 0.5, bz + 1.2, "#a87040", collide=False)
    p.board(97.0, y + 9.05, z1 + 0.1, 5.6, 1.1, "PLEASE LEAVE THE LIGHT ON", "z+", "#20283f", "#ffd98a", t=0.2)
    p.wall_lamp(93.6, y + 6.0, z1, "z+", "g", 14.0)
    p.wall_lamp(100.4, y + 6.0, z1, "z+", "w", 14.0)


# ================================================ the valley and the giants' tea
def _valley(k: Key) -> None:
    """Between the rows' walls and under the giants' tea tables: the lamp
    market, the foot of the cliff steps and of the funicular, the bridge of
    lanterns going over it all."""
    c = k.c
    # ---- the bridge: from the chapel to the Pharos's third terrace
    z0, z1 = -80.0, T3[2]
    for i in range(10):
        a, b = z0 + (z1 - z0) * i / 10.0, z0 + (z1 - z0) * (i + 1) / 10.0
        c.box(-5.0, 5.0, L4 - 1.0, L4, a, b, STONE[i % 4], studs=True, face="y+")
    for sx in (1.0, -1.0):
        c.box(sx * 3.4, sx * 5.0, L4 - 2.2, L4 - 1.0, z0, z1, STONE_DARK[0])
    for z in (-73.0, -58.6):
        for sx in (1.0, -1.0):
            c.box(sx * 2.8, sx * 5.2, L1, L4 - 2.2, z - 1.5, z + 1.5, STONE[1], mix=STONE, cell=5.0)
            c.box(sx * 2.4, sx * 5.6, L1, L1 + 1.4, z - 1.9, z + 1.9, STONE_DARK[0])
            c.box(sx * 1.6, sx * 2.8, L4 - 5.0, L4 - 2.2, z - 1.2, z + 1.2, STONE[2])
            c.box(sx * 0.0, sx * 1.6, L4 - 3.4, L4 - 2.2, z - 1.2, z + 1.2, STONE[3])
    for p in k.sides:
        rail(p, "z", 4.6, z0 + 0.2, z1, L4, 2.8, STONE[2], 8.0)
        for i, z in enumerate((-76.2, -68.2, -60.2, -52.2, -44.2)):
            p.lantern(4.6, L4 + 3.1, z, 1.0, RAINBOW[(i * 2 + (p.sx > 0)) % 8])
            p.flame(4.6, L4 + 3.9, z, RAINBOW[(i * 2 + (p.sx > 0)) % 8], 3.0, 15.0, 7.0, i % 2 == 0)
        # lanterns hung under it on long chains, over the market
        for i, (z, drop) in enumerate(((-77.0, 2.4), (-69.0, 4.4), (-65.4, 2.6), (-62.2, 4.8), (-54.0, 3.0), (-50.0, 5.0))):
            g = RAINBOW[(i * 3 + 1 + (p.sx < 0)) % 8]
            p.hung(4.2, z, L4 - 2.2, drop, g, 1.0, 14.0, 2.6, pool=0.0)
    # ---- a genie's lamp on a cushion, and nobody in
    c.box(-3.4, 3.4, L1, L1 + 1.0, -79.4, -75.4, STONE[2])
    c.box(-1.6, 1.6, L1 + 1.0, L1 + 3.4, -78.6, -76.2, PORPHYRY)
    c.box(-1.9, 1.9, L1 + 3.4, L1 + 4.1, -78.8, -76.0, "#8a3a8a")
    c.box(-2.0, 2.4, L1 + 4.1, L1 + 6.8, -78.7, -76.1, "#101830", alpha=0.0)
    gy = L1 + 4.1
    c.round("bowl", 0.0, gy + 0.3, gy + 1.5, -77.4, 2.4, BRASS, material="metal", collide=False)
    c.cyl(0.0, gy, gy + 0.4, -77.4, 1.3, BRASS, material="metal", collide=False)
    c.round("hemi", 0.0, gy + 1.5, gy + 2.2, -77.4, 1.9, BRASS, material="metal", collide=False)
    c.round("sph", 0.0, gy + 2.1, gy + 2.6, -77.4, 0.5, RED, collide=False)
    c.box(1.0, 2.2, gy + 0.9, gy + 1.3, -77.6, -77.2, BRASS, material="metal", collide=False)
    c.box(2.0, 2.4, gy + 1.0, gy + 1.7, -77.6, -77.2, BRASS, material="metal", collide=False)
    c.box(-1.9, -1.1, gy + 0.6, gy + 1.6, -77.5, -77.3, BRASS, material="metal", collide=False)
    c.board(0.0, L1 + 2.2, -76.08, 2.9, 1.7, "OUT TO LUNCH BACK IN 1000 YEARS", "z+", "#2a1c3c", "#e8b0ff", t=0.18)
    k.rig(c, "lamps_genie", 2.2, gy + 1.7, -77.4)
    c.light(0.0, L1 + 7.0, -75.0, VIOLET, 3.0, 15.0)
    c.board(0.0, L1 + 10.4, -79.86, 9.0, 2.2, "LAMPS RUBBED WHILE YOU WAIT", "z+", "#2a1c3c", "#e8b0ff", t=0.2)
    # a well of light in the middle of the market
    c.cyl(0.0, L1, L1 + 1.5, -65.8, 6.4, STONE[1])
    c.cyl(0.0, L1 + 1.5, L1 + 1.8, -65.8, 6.8, STONE[2])
    c.cyl(0.0, L1 + 1.8, L1 + 1.9, -65.8, 5.2, GLOWS["c"][0], material="neon", collide=False)
    k.rig(c, "lamps_fountain", 0.0, L1 + 1.9, -65.8)
    c.flame(0.0, L1 + 3.6, -65.8, "c", 3.2, 17.0, 8.0)
    for p in k.sides:
        _table(k, p)
        _market(k, p)
        # the funicular's way up the cliff: its cars pass in the middle
        for i in range(6):
            p.box(6.8, 12.6, L1, L1 + 2.8 * (i + 1), -80.0 if i == 5 else -65.3 - 2.9 * i, -62.4 - 2.9 * i, CLIFF[i % 4], mix=CLIFF, cell=6.0)
        for u in (7.9, 11.5):
            p.bar((u, L1 + 0.5, -59.4), (u, L4 + 0.7, -77.4), 0.34, IRON, material="metal")
        for i in range(6):
            p.box(7.2, 12.2, L1 + 2.8 * (i + 1), L1 + 2.8 * (i + 1) + 0.4, -63.4 - 2.9 * i, -62.6 - 2.9 * i, TIMBER)
        p.box(7.2, 12.2, L1, L1 + 0.5, -60.4, -59.4, TIMBER)
        k.rig(p, "lamps_funicular", 9.7, L1 + 1.0, -60.4, lit=2.5, q=(9.7, L4 + 1.0, -78.2), up=1 if p.sx > 0 else 0)
        for z, y in ((-59.4, L1), (-82.4, L4)):
            p.sidelight(6.4, z, y, "n" if p.sx > 0 else "r", 5.4)


def _table(k: Key, p: Put) -> None:
    """A table laid for giants, its cloth hanging over the market: the
    Teapot on the west one, the Samovar on the east, both of them on duty."""
    x0, x1, z0, z1 = TABLE
    y = L3
    red = k.pick(p, "#3f68b8", "#c8443c")
    p.box(x0, x1, y - 1.0, y - 0.02, z0, z1, PLANKS[0])
    p.checker(TABLE, y + 0.03, 4.0, "#f6f2e8", red)
    p.ceiling(TABLE, y - 1.1, TIMBERS, t=0.1)
    # the cloth's hem, scalloped
    for a, c, d, e, n, along in ((x0, x1, z1, z1 + 0.24, 8, "x"), (x0, x1, z0 - 0.24, z0, 8, "x"),
                                 (x0 - 0.24, x0, z0, z1, 7, "z"), (x1, x1 + 0.24, z0, z1, 7, "z")):
        for i in range(n):
            u0, u1 = (a + (c - a) * i / n, a + (c - a) * (i + 1) / n) if along == "x" else (d + (e - d) * i / n, d + (e - d) * (i + 1) / n)
            low = y - (3.0 if i % 2 else 2.3)
            if along == "x":
                p.box(u0, u1, low, y - 0.02, d, e, red if i % 2 else "#f6f2e8", collide=False)
            else:
                p.box(a, c, low, y - 0.02, u0, u1, red if i % 2 else "#f6f2e8", collide=False)
    for x in (26.4, 45.6):
        for z in (-70.0, -57.6):
            p.box(x - 1.5, x + 1.5, L1, L1 + 1.2, z - 1.5, z + 1.5, TIMBERS[1])
            p.cyl(x, L1 + 1.2, L1 + 7.4, z, 2.6, TIMBERS[0])
            p.cyl(x, L1 + 4.0, L1 + 4.6, z, 3.2, TIMBERS[2], collide=False)
            p.box(x - 1.4, x + 1.4, L1 + 7.4, y - 1.1, z - 1.4, z + 1.4, TIMBERS[1])
    # a ruler for a bridge to the keepers' row; a biscuit for one to the Pharos
    p.box(x1, 60.0, y - 0.7, y, -66.0, -59.0, "#e2c078", mix=("#e2c078", "#dab86e"), cell=6.0, studs=True, face="y+")
    for i in range(13):
        d = 2.2 if i % 6 == 0 else (1.5 if i % 2 == 0 else 0.9)
        p.box(x1 + 0.4 + i * 0.93, x1 + 0.56 + i * 0.93, y, y + 0.05, -66.0, -66.0 + d, BLACK, collide=False)
    p.box(26.0, 32.0, y - 0.9, y, z1, T2[2], "#dcb070", studs=True)
    p.box(26.4, 31.6, y - 1.3, y - 0.9, z1, T2[2], "#c89a58")
    # ---- the pot
    x, z = 35.0, -65.2
    if p.sx < 0:
        _teapot(k, p, x, z, y)
    else:
        _samovar(k, p, x, z, y)
    # the rest of the service: a cup, sugar, a spoon
    p.cyl(43.8, y, y + 0.5, -69.0, 5.6, "#f4f2ee")
    p.cyl(43.8, y + 0.5, y + 3.4, -69.0, 4.0, "#f4f2ee")
    p.cyl(43.8, y + 3.4, y + 3.5, -69.0, 3.5, GLOWS["a"][0], material="neon", collide=False)
    p.cyl(43.8, y + 2.0, y + 2.4, -69.0, 4.1, red, collide=False)
    p.flame(43.8, y + 5.2, -69.0, "a", 2.6, 13.0, 6.5)
    for dx, dz, dy in ((0.0, 0.0, 0.0), (2.3, 0.5, 0.0), (0.9, 0.2, 2.0)):
        p.box(24.6 + dx, 26.6 + dx, y + dy, y + dy + 2.0, -71.4 + dz, -69.4 + dz, "#fbf9f4")
    p.box(24.8, 25.6, y, y + 0.5, -66.4, -57.6, "#c8ccd4", material="metal")
    p.round("sph", 25.2, y - 0.4, y + 0.9, -55.6, 2.6, "#c8ccd4", depth=4.0, material="metal")
    p.light(35.0, y + 6.0, -54.4, FLAME, 2.8, 17.0)


def _teapot(k: Key, p: Put, x: float, z: float, y: float) -> None:
    """The Teapot: a lamp in its lid, its light and its steam out of the spout."""
    china, blue = "#f6f6f4", "#3a62b4"
    p.cyl(x, y, y + 0.9, z, 7.6, blue)
    p.round("sph", x, y + 0.5, y + 10.1, z, 11.4, china, collide=False)
    p.core(x, z, 5.5, y, y + 9.8)
    p.cyl(x, y + 3.6, y + 6.6, z, 11.44, china, decal="hl_willow", raw=True, material="neon", dw=True)
    for v, d in ((3.3, 11.3), (6.7, 11.3)):
        p.cyl(x, y + v - 0.2, y + v + 0.2, z, d + 0.3, blue)
    p.cyl(x, y + 9.2, y + 9.9, z, 6.6, blue)
    p.round("hemi", x, y + 9.9, y + 11.7, z, 5.8, china, collide=False)
    # the lantern room for a knob
    p.cyl(x, y + 11.5, y + 12.1, z, 3.8, BRASS, material="metal")
    p.cyl(x, y + 12.1, y + 14.9, z, 2.4, GLOWS["g"][0], material="neon")
    for a in range(4):
        dx, dz = math.cos(a * math.pi / 2.0 + 0.78) * 1.5, math.sin(a * math.pi / 2.0 + 0.78) * 1.5
        p.box(x + dx - 0.14, x + dx + 0.14, y + 12.1, y + 14.9, z + dz - 0.14, z + dz + 0.14, BRASS, material="metal", collide=False)
    p.round("cone", x, y + 14.9, y + 16.9, z, 4.2, blue, collide=False)
    p.round("sph", x, y + 16.7, y + 17.7, z, 1.0, BRASS, material="metal", collide=False)
    # the spout, toward the Pharos, and the handle
    for a, c, b0, b1, w in ((-7.6, -4.6, 2.6, 5.4, 1.5), (-9.2, -6.8, 4.6, 8.2, 1.25), (-10.8, -8.6, 7.6, 10.2, 1.05)):
        p.box(x + a, x + c, y + b0, y + b1, z - w, z + w, china)
    p.box(x - 11.2, x - 8.4, y + 10.2, y + 10.6, z - 1.3, z + 1.3, blue)
    for a, c, b0, b1 in ((4.4, 8.6, 7.4, 8.8), (7.4, 8.9, 3.6, 7.4), (4.6, 7.4, 2.4, 3.8)):
        p.box(x + a, x + c, y + b0, y + b1, z - 0.8, z + 0.8, china)
    p.flame(x, y + 13.5, z, "g", 5.0, 34.0, 13.0, True, pool=0.0)
    p.light(x, y + 5.0, z + 8.0, FLAME, 2.0, 12.0)
    k.rig(p, "lamps_steam", x - 9.8, y + 10.8, z, s=1.4, seed=1, glow=1)
    k.rig(p, "lamps_beam", x, y + 13.5, z, great=5, sp=0.42, n=1, len=150.0, seed=5)
    p.post_sign(44.4, -53.4, "BREWING UP FROM THE WEST", "z+", 5.0, 1.8, y=y, post=2.4)


def _samovar(k: Key, p: Put, x: float, z: float, y: float) -> None:
    """The Samovar: brass and copper, a little pot kept warm on its crown and
    the lamp under that."""
    p.box(x - 3.8, x + 3.8, y, y + 0.9, z - 3.8, z + 3.8, COPPER, material="metal")
    p.cyl(x, y + 0.9, y + 2.4, z, 5.0, BRASS, material="metal")
    p.cyl(x, y + 2.4, y + 3.2, z, 8.0, COPPER, material="metal")
    p.cyl(x, y + 3.2, y + 8.8, z, 11.0, BRASS, material="metal")
    p.core(x, z, 5.6, y + 0.9, y + 9.0)
    for v in (3.7, 6.0, 8.3):
        p.cyl(x, y + v - 0.2, y + v + 0.2, z, 11.5, COPPER, material="metal")
    p.cyl(x, y + 4.4, y + 5.6, z, 11.06, BRASS, decal="hl_chased", raw=True, material="neon", dw=True)
    p.cyl(x, y + 8.8, y + 10.0, z, 8.2, COPPER, material="metal")
    p.round("hemi", x, y + 10.0, y + 11.6, z, 6.4, BRASS, material="metal", collide=False)
    p.cyl(x, y + 11.5, y + 12.1, z, 3.8, COPPER, material="metal")
    p.cyl(x, y + 12.1, y + 14.9, z, 2.4, GLOWS["g"][0], material="neon")
    for a in range(4):
        dx, dz = math.cos(a * math.pi / 2.0 + 0.78) * 1.5, math.sin(a * math.pi / 2.0 + 0.78) * 1.5
        p.box(x + dx - 0.14, x + dx + 0.14, y + 12.1, y + 14.9, z + dz - 0.14, z + dz + 0.14, COPPER, material="metal", collide=False)
    p.cyl(x, y + 14.9, y + 15.4, z, 3.6, BRASS, material="metal")
    p.round("sph", x, y + 15.2, y + 17.6, z, 3.0, "#c84a3c", collide=False)
    p.box(x - 2.2, x - 1.2, y + 16.0, y + 16.8, z - 0.3, z + 0.3, "#c84a3c", collide=False)
    p.round("sph", x, y + 17.5, y + 18.1, z, 0.7, BRASS, material="metal", collide=False)
    # the tap, and a handle either side
    p.box(x - 0.6, x + 0.6, y + 4.0, y + 5.0, z + 5.0, z + 7.4, COPPER, material="metal")
    p.box(x - 0.5, x + 0.5, y + 3.0, y + 4.0, z + 6.6, z + 7.5, COPPER, material="metal")
    p.box(x - 1.3, x + 1.3, y + 5.0, y + 5.5, z + 6.0, z + 6.4, BRASS, material="metal")
    for w in (-1.0, 1.0):
        p.box(x + w * 5.2, x + w * 7.6, y + 7.4, y + 8.3, z - 0.7, z + 0.7, COPPER, material="metal")
        p.box(x + w * 6.8, x + w * 7.8, y + 5.0, y + 7.4, z - 0.7, z + 0.7, COPPER, material="metal")
    p.flame(x, y + 13.5, z, "g", 5.0, 34.0, 13.0, True, pool=0.0)
    p.light(x, y + 5.0, z + 9.0, FLAME, 2.0, 12.0)
    k.rig(p, "lamps_steam", x, y + 18.0, z, s=0.9, seed=2)
    k.rig(p, "lamps_beam", x, y + 13.5, z, great=6, sp=-0.38, n=1, len=150.0, seed=6)
    p.post_sign(44.4, -53.4, "ALWAYS ON THE BOIL", "z+", 5.0, 1.8, y=y, post=2.4)


def _market(k: Key, p: Put) -> None:
    """The lamp market, under the table: every kind of lamp there is, hung
    from the underside of it as thick as fruit."""
    roof = L3 - 1.1
    hues = "gprcvanbwgrpcavngbwp"
    n = 0
    for i, x in enumerate((28.4, 31.9, 35.4, 38.9, 42.4)):
        for j, z in enumerate((-68.0, -64.6, -61.2, -56.0)):
            g = hues[(i * 7 + j * 3 + (p.sx > 0)) % len(hues)]
            d = 1.5 + 0.5 * ((i + j) % 3) / 2.0
            y = roof - 0.5 - 0.35 * ((i * 3 + j * 2) % 3)
            p.box(x - 0.05, x + 0.05, y, roof, z - 0.05, z + 0.05, IRON, collide=False)
            p.round(("sph", "teardrop", "gem")[(i + j) % 3], x, y - d * 1.1, y, z, d, GLOWS[g][0], material="neon", collide=False)
            p.cyl(x, y - 0.1, y + 0.1, z, d * 0.55, BRASS, material="metal", collide=False)
            p.n.halos.append([round(p.sx * x, 2), round(y - d * 0.55, 2), z, g, 4.6])
            p.n.lamps += 1
            n += 1
    for x, z, g in ((29.0, -66.0, "p"), (41.6, -66.6, "a"), (35.4, -60.4, "g"), (29.4, -57.4, "c"), (42.0, -58.6, "v")):
        p.light(x, roof - 1.6, z, GLOWS[g][1], 3.4, 15.0)
        p.n.pools.append((p.sx * x, roof - 1.6, z, g, 15.0))
    # the pitches: rugs with lamps set out on them, a counter along the back
    p.box(29.4, 42.6, L1, L1 + 2.8, -71.4, -69.6, TIMBERS[0])
    p.box(29.2, 42.8, L1 + 2.8, L1 + 3.1, -71.6, -69.4, PLANKS[1])
    for i in range(7):
        g = RAINBOW[(i * 3 + 2) % 8]
        p.cyl(30.4 + i * 1.86, L1 + 3.1, L1 + 3.4, -70.5, 0.9, BRASS, material="metal", collide=False)
        p.round(("teardrop", "sph")[i % 2], 30.4 + i * 1.86, L1 + 3.4, L1 + 4.7, -70.5, 0.9, GLOWS[g][0], material="neon", collide=False)
    for x, z, a, b in ((31.4, -58.6, "#8a3a4a", "#d8a040"), (40.4, -58.8, "#3a4a8a", "#e0d0a0")):
        p.box(x - 2.8, x + 2.8, L1, L1 + 0.12, z - 1.8, z + 1.8, a, collide=False)
        p.box(x - 2.3, x + 2.3, L1 + 0.12, L1 + 0.2, z - 1.3, z + 1.3, b, collide=False)
        for u, v, g in ((-1.6, 0.3, "g"), (0.0, -0.4, "r"), (1.6, 0.4, "n")):
            p.jar(x + u, z + v, L1 + 0.2, g, 0.8, count=True)
    p.board(35.4, roof - 0.4, TABLE[3] + 0.34, 9.0, 1.6, k.pick(p, "LAMP MARKET -- ALL TRADES WICKED", "LAMP MARKET -- WAX AND WANE & CO"), "z+",
            "#2a1c3c", "#ffd98a", t=0.2)
    k.rig(p, "lamps_seller", 36.0, L1, -73.4, lit=3.4, seed=int(p.sx + 2), spots=[(33.0, L1, -73.0, 0.0, "talk"), (39.6, L1, -73.0, 0.0, "hold")])



# =================================================================== the bluff
def _chapel(k: Key) -> None:
    """The Foghorn Chapel: services in thick weather.  Its organ is every
    foghorn that was ever retired, its steeple a horn with a lamp in it."""
    c = k.c
    x0, x1, z0, z1 = CHAPEL
    y, top = L4, 34.4
    inside = (x0 + 1.2, x1 - 1.2, z0 + 1.2, z1 - 1.2)
    c.room(inside, y - 0.3, top, (0.30, 0.26, 0.36))
    way = [(-100.6, -92.6, y, y + 9.4)]
    lights = [(-105.0, -102.4, y + 3.4, y + 11.0), (-91.4, -88.8, y + 3.4, y + 11.0)]
    c.walls(CHAPEL, y, top, STONE, PLASTER, t=1.2, cell=6.0,
            gaps={"z+": [(-4.5, 4.5, y, y + 10.4), (-10.2, -7.2, y + 3.4, y + 11.0), (7.2, 10.2, y + 3.4, y + 11.0)],
                  "x-": way + lights, "x+": way + lights})
    c.checker((inside[0], inside[1], inside[2], inside[3]), y + 0.05, 3.2, "#ece6da", "#4a5470")
    for r in ((-4.5, 4.5, z1 - 1.2, z1 + 0.4), (x0 - 0.4, x0 + 1.2, -100.6, -92.6), (x1 - 1.2, x1 + 0.4, -100.6, -92.6)):
        c.box(r[0], r[1], y - 0.2, y + 0.12, r[2], r[3], STONE[2], studs=True)
    c.ceiling(inside, top - 0.4, ("#3a4a80", "#42528a"))
    for z in (-102.0, -96.6, -91.2):
        c.box(inside[0], inside[1], top - 1.6, top - 0.4, z - 0.4, z + 0.4, TIMBERS[1])
    # stained glass, lit from both sides
    for i, (a, b) in enumerate(((-105.0, -102.4), (-91.4, -88.8))):
        for sx in (1.0, -1.0):
            c.board(sx * (x1 - 0.5), y + 7.2, (a + b) / 2.0, 2.6, 7.6, "hl_glass_%d" % (i % 2), "x+" if sx > 0 else "x-", "#2a3a6a", t=0.3, collide=True)
            c.board(sx * (x1 - 0.75), y + 7.2, (a + b) / 2.0, 2.6, 7.6, "hl_glass_%d" % (i % 2), "x-" if sx > 0 else "x+", "#2a3a6a", t=0.16)
    for i, x in enumerate((-8.7, 8.7)):
        c.board(x, y + 7.2, z1 - 0.5, 3.0, 7.6, "hl_glass_%d" % i, "z+", "#2a3a6a", t=0.3, collide=True)
        c.board(x, y + 7.2, z1 - 0.75, 3.0, 7.6, "hl_glass_%d" % i, "z-", "#2a3a6a", t=0.16)
    # the front: buttresses, a porch lamp each side, a rose over the door
    for x in (-12.4, -5.6, 5.6, 12.4):
        c.box(x - 0.7, x + 0.7, y, top - 1.0, z1, z1 + 1.0, STONE[1])
        c.box(x - 0.9, x + 0.9, y, y + 1.6, z1, z1 + 1.4, STONE_DARK[0])
    c.box(-4.9, 4.9, y + 10.4, y + 11.4, z1, z1 + 0.8, STONE[2])
    c.board(0.0, y + 12.4, z1 + 0.16, 9.6, 1.5, "SERVICES IN THICK WEATHER", "z+", "#20283f", "#ffd98a", t=0.3)
    for sx in (1.0, -1.0):
        c.wall_lamp(sx * 5.6, y + 6.2, z1 + 1.0, "z+", "g", 16.0)
        for z in (-106.2, -101.5, -92.0, -87.5):
            c.box(sx * x1, sx * (x1 + 0.9), y, top - 2.0, z - 0.6, z + 0.6, STONE[1])
    # the roof: slates in steps, the gable ends following them
    c.slab((x0 - 0.8, x1 + 0.8, z0 - 0.4, z1 + 0.8), top + 0.6, 0.6, SLATE[1], mix=SLATE, cell=6.0)
    for i in range(6):
        f = 1.0 + i * 2.05
        c.box(x0 - 0.4 + f, x1 + 0.4 - f, top + 0.6 + i * 1.5, top + 2.1 + i * 1.5, z0, z1 + 0.4, SLATE[i % 3], mix=SLATE, cell=6.0)
    c.board(0.0, top + 4.0, z1 + 0.5, 6.0, 6.0, "hl_rose", "z+", "#2a3a6a", t=0.3, collide=True)
    c.light(0.0, top + 4.0, z1 + 5.0, ROSE, 2.0, 14.0)
    # the steeple: a foghorn stood on end, its bell to the sky, the lamp in its mouth
    t = top + 9.6
    c.box(-2.6, 2.6, top + 6.0, t + 1.6, -91.6, -86.8, STONE[0])
    c.box(-3.0, 3.0, t + 1.6, t + 2.2, -92.0, -86.4, STONE[2])
    for i, (d, h) in enumerate(((2.6, 3.4), (3.2, 2.4), (4.2, 1.8), (5.6, 1.3), (7.2, 1.1))):
        yy = t + 2.2 + (0.0, 3.4, 5.8, 7.6, 8.9)[i]
        c.cyl(0.0, yy, yy + h, -89.2, d, BRASS if i % 2 == 0 else "#c89a34", material="metal")
    c.cyl(0.0, t + 11.8, t + 14.2, -89.2, 2.4, GLOWS["g"][0], material="neon")
    c.round("cone", 0.0, t + 14.2, t + 16.0, -89.2, 3.6, VERDIGRIS, material="metal", collide=False)
    for a in range(4):
        dx, dz = math.cos(a * math.pi / 2.0) * 1.35, math.sin(a * math.pi / 2.0) * 1.35
        c.box(dx - 0.12, dx + 0.12, t + 11.6, t + 14.3, -89.2 + dz - 0.12, -89.2 + dz + 0.12, BRASS, material="metal", collide=False)
    c.flame(0.0, t + 13.0, -89.2, "g", 4.6, 40.0, 15.0, pool=0.0)
    k.rig(c, "lamps_beam", 0.0, t + 13.0, -89.2, great=1, sp=0.33, n=2, len=190.0, seed=1)
    # ---- inside: the organ of horns, its keys, pews
    c.box(-9.4, 9.4, y, y + 3.0, -105.8, -103.2, TIMBERS[1])
    c.box(-9.4, 9.4, y + 3.0, y + 6.4, -105.8, -104.4, TIMBERS[0])
    c.box(-3.4, 3.4, y + 3.0, y + 3.4, -104.4, -102.8, CREAM)
    for i in range(9):
        c.box(-3.1 + i * 0.7, -2.8 + i * 0.7, y + 3.4, y + 3.52, -104.3, -103.4, BLACK, collide=False)
    horns = []
    for i, (x, h, d) in enumerate(((0.0, 11.0, 4.4), (3.6, 9.4, 3.6), (-3.6, 9.4, 3.6), (6.6, 7.6, 3.0), (-6.6, 7.6, 3.0), (9.0, 5.6, 2.2), (-9.0, 5.6, 2.2))):
        c.cyl(x, y + 6.4, y + h, -105.0, 0.9, BRASS, material="metal")
        horns.append([x, h, d])
    k.rig(c, "lamps_horns", 0.0, y, -104.6, lit=6.0, horns=horns)
    c.light(0.0, y + 9.0, -101.0, FLAME, 3.4, 18.0)
    for sx in (1.0, -1.0):
        c.box(sx * 5.2, sx * 11.0, y, y + 1.7, -91.4, -90.1, TIMBERS[0])
        c.box(sx * 5.2, sx * 11.0, y + 1.7, y + 3.6, -90.4, -90.0, TIMBERS[1])
        c.candles(sx * 10.4, -103.0, y, 5)
        c.hung(sx * 6.4, -96.6, top - 0.4, 3.4, "a", 1.2, 18.0, 3.4)
    c.hung(0.0, -91.2, top - 1.6, 2.6, "g", 1.2, 17.0, 3.0)


def _lens_house(k: Key, p: Put) -> None:
    """Where the lenses are ground: a hall of brass and glass, the lenses
    waiting in it as tall as doors, and a way between them that is mostly
    rainbows."""
    x0, x1, z0, z1 = LENS
    y, eave = L4, 31.4
    inside = (x0 + 0.8, x1 - 0.8, z0 + 0.8, z1 - 0.8)
    p.room(inside, y - 0.3, eave + 6.0, (0.42, 0.44, 0.60))
    doors = {"x-": [(-101.0, -93.0)], "x+": [(-101.0, -93.0)], "z+": [(37.0, 45.0)], "z-": []}
    head = y + 9.2
    for side, axis, a0, a1, lo, hi in (("z-", "x", z0, z0 + 0.8, x0, x1), ("z+", "x", z1 - 0.8, z1, x0, x1),
                                       ("x-", "z", x0, x0 + 0.8, z0 + 0.8, z1 - 0.8), ("x+", "z", x1 - 0.8, x1, z0 + 0.8, z1 - 0.8)):
        gaps = [(g0, g1, y, head) for g0, g1 in doors[side]]
        p.wall(axis, a0, a1, lo, hi, y, y + 2.2, BRICK[1], gaps, mix=BRICK, cell=5.0)
        mid = (a0 + a1) / 2.0
        p.wall(axis, mid - 0.12, mid + 0.12, lo + (0.8 if axis == "x" else 0.07), hi - (0.8 if axis == "x" else 0.07), y + 2.2, eave, "#bfe4f2",
               gaps, material="glass", alpha=0.2)
        n = int(round((hi - lo) / 4.2))
        for i in range(n + 1):
            u = lo + (hi - lo) * i / n
            u = min(hi - 0.3, max(lo + 0.3, u))
            if any(g0 - 1.2 < u < g1 + 1.2 for g0, g1 in doors[side]):
                continue
            r = (u - 0.3, u + 0.3, a0 + 0.1, a1 - 0.1) if axis == "x" else (a0 + 0.1, a1 - 0.1, u - 0.3, u + 0.3)
            p.box(r[0], r[1], y + 2.2, eave, r[2], r[3], BRASS, material="metal")
        for v in (y + 6.4, eave):
            gg = [(g0, g1, y, head) for g0, g1 in doors[side]] if v < head else []
            p.wall(axis, a0 + 0.05, a1 - 0.05, lo + (0.0 if axis == "x" else 0.0), hi, v, v + (0.4 if v < eave else 0.7), BRASS, gg, material="metal")
        for g0, g1 in doors[side]:
            for u in (g0 - 0.35, g1 + 0.35):
                r = (u - 0.45, u + 0.45, a0 - 0.1, a1 + 0.1) if axis == "x" else (a0 - 0.1, a1 + 0.1, u - 0.45, u + 0.45)
                p.box(r[0], r[1], y, head + 0.4, r[2], r[3], VERDIGRIS, material="metal")
            r = (g0 - 0.8, g1 + 0.8, a0 - 0.1, a1 + 0.1) if axis == "x" else (a0 - 0.1, a1 + 0.1, g0 - 0.8, g1 + 0.8)
            p.box(r[0], r[1], head + 0.4, head + 1.2, r[2], r[3], VERDIGRIS, material="metal")
    # the roof: a vault of glass in steps between brass hoops
    for i in range(4):
        f = 1.0 + i * 2.2
        p.box(x0 + 0.5, x1 - 0.5, eave + 0.74 + i * 1.35, eave + 1.0 + i * 1.35, z0 + f - 0.95, z1 - f + 0.95, "#bfe4f2", material="glass", alpha=0.16)
        for sgn in (-1.0, 1.0):
            zz = (z0 + z1) / 2.0 + sgn * ((z1 - z0) / 2.0 - f + 0.85)
            p.box(x0 + 0.4, x1 - 0.4, eave + 0.7 + i * 1.35, eave + 2.05 + i * 1.35, zz - 0.15, zz + 0.15, BRASS, material="metal")
    p.box(x0 + 0.2, x1 - 0.2, eave + 6.1, eave + 6.8, (z0 + z1) / 2.0 - 1.4, (z0 + z1) / 2.0 + 1.4, VERDIGRIS, material="metal")
    for i in range(7):
        x = x0 + 2.0 + i * (x1 - x0 - 4.0) / 6.0
        p.box(x - 0.2, x + 0.2, eave + 0.7, eave + 1.07, z0 + 0.4, z1 - 0.4, BRASS, material="metal", collide=False)
    p.checker(inside, y + 0.05, 4.05, "#dfe6ee", "#9fb0c8")
    # the lenses: two bays either side of the middle one, you weave between them
    for i, (x, lo, hi) in enumerate(((27.6, z0 + 0.8, -98.2), (36.2, -97.2, z1 - 0.8), (45.8, -97.2, z1 - 0.8), (54.4, z0 + 0.8, -98.2))):
        mid = (lo + hi) / 2.0
        d = hi - lo
        p.box(x - 0.6, x + 0.6, y, y + 0.7, lo, hi, VERDIGRIS, material="metal")
        p.box(x - 0.16, x + 0.16, y + 0.7, y + 9.2, lo + 0.3, hi - 0.3, "#cfeaf6", material="glass", alpha=0.24)
        for u in (lo + 0.2, hi - 0.2):
            p.box(x - 0.45, x + 0.45, y + 0.7, y + 9.6, u - 0.2, u + 0.2, BRASS, material="metal")
        p.box(x - 0.45, x + 0.45, y + 9.2, y + 9.7, lo, hi, BRASS, material="metal")
        for f in ("x+", "x-"):
            w = 0.24 if f == "x+" else -0.24
            part = p.board(x + w, y + 4.9, mid, d - 0.8, 7.8, "hl_fresnel", f, "#ffffff", t=0.02)
            part["a"] = -1.0
        g = "cvpb"[i]
        p.light(x, y + 5.0, mid, GLOWS[g][1], 2.6, 12.0, spill=True)
        k.rig(p, "lamps_rainbow", x, y + 0.14, mid, w=d, seed=i)
    # the best of them, finished, turning on its stand
    p.cyl(41.0, y, y + 1.6, -102.6, 5.4, IRON, material="metal")
    p.cyl(41.0, y + 1.6, y + 2.4, -102.6, 4.2, BRASS, material="metal")
    k.rig(p, "lamps_lens", 41.0, y + 2.4, -102.6, seed=int(p.sx + 2))
    p.flame(41.0, y + 6.0, -102.6, "w", 4.6, 26.0, 11.0, pool=0.7, spill=True)
    # a bench along the back, the grinding wheel, blanks waiting
    for a, b in ((29.4, 35.0), (47.0, 52.6)):
        p.box(a, b, y, y + 2.8, z0 + 0.9, z0 + 3.0, TIMBERS[0])
        for i in range(4):
            p.cyl(a + 0.9 + i * 1.3, y + 2.8, y + 3.2 + 0.2 * (i % 3), z0 + 1.9, 1.0, "#bfe4f2", material="glass", alpha=0.6, collide=False)
    k.rig(p, "lamps_grinder", 32.2, y, z0 + 4.6, lit=3.0, seed=int(p.sx + 2))
    for x, z, g in ((24.0, -90.8, "p"), (58.0, -90.8, "b"), (41.0, -91.2, "w")):
        p.hung(x, z - 1.4, eave + 0.7, 1.0, g, 1.0, 16.0, 2.8)
    p.board(41.0, head + 0.8, z1 + 0.16, 8.4, 1.3, k.pick(p, "LENS HOUSE -- MIND YOUR EYES", "LENS HOUSE -- GLASS TO GO"), "z+", "#20283f", "#ffd98a", t=0.2)
    p.light(41.0, y + 8.0, z1 + 5.0, GLOBE, 2.6, 18.0)
    p.light(27.0, y + 8.0, z1 + 5.0, SAPPHIRE, 2.0, 15.0)
    p.light(55.0, y + 8.0, z1 + 5.0, ROSE, 2.0, 15.0)


def _towers(k: Key) -> None:
    """The two tall ones at the ends of the bluff: the Barber's Pole, which
    turns (a shave and a signal, tuppence), and the Bumblebee, which hums."""
    x, z = TOWER
    y = L4
    for p in k.sides:
        p.cyl(x, y, y + 1.0, z, 19.0, STONE_DARK[0])
        p.cyl(x, y + 1.0, y + 2.0, z, 16.6, STONE[1])
        h = y + 2.0
        ds = [12.6, 12.2, 11.8, 11.4, 11.0, 10.6, 10.2, 9.8, 9.4]
        for i, d in enumerate(ds):
            colour = WHITE if p.sx < 0 else (YELLOW, BLACK)[i % 2]
            p.cyl(x, h + i * 4.4, h + (i + 1) * 4.4, z, d - (0.5 if p.sx < 0 else 0.0), colour)
        top = h + len(ds) * 4.4
        p.core(x, z, 6.1, y + 1.0, h + 13.2)
        # the gallery, the lantern room, the cap
        cap = (VERDIGRIS, RED)[p.sx < 0]
        p.cyl(x, top - 1.2, top, z, 11.4, STONE_DARK[0])
        p.cyl(x, top, top + 0.7, z, 13.6, IRON, material="metal")
        for i in range(12):
            a = i * math.tau / 12.0
            p.box(x + math.cos(a) * 6.2 - 0.12, x + math.cos(a) * 6.2 + 0.12, top + 0.7, top + 3.2, z + math.sin(a) * 6.2 - 0.12,
                  z + math.sin(a) * 6.2 + 0.12, IRON, material="metal", collide=False)
        p.round("ring", x, top + 2.9, top + 3.3, z, 12.8, IRON, material="metal", collide=False)
        p.cyl(x, top + 0.7, top + 2.2, z, 7.6, cap)
        p.cyl(x, top + 2.2, top + 8.0, z, 4.6, GLOWS["g"][0], material="neon")
        p.cyl(x, top + 2.2, top + 8.0, z, 6.8, GLASS, material="glass", alpha=0.22, collide=False)
        for i in range(8):
            a = i * math.tau / 8.0
            p.box(x + math.cos(a) * 3.4 - 0.14, x + math.cos(a) * 3.4 + 0.14, top + 2.2, top + 8.0, z + math.sin(a) * 3.4 - 0.14,
                  z + math.sin(a) * 3.4 + 0.14, IRON, material="metal", collide=False)
        p.cyl(x, top + 8.0, top + 9.05, z, 8.6, cap)
        p.round("hemi", x, top + 8.8, top + 12.4, z, 7.4, cap, collide=False)
        p.round("sph", x, top + 12.2, top + 13.6, z, 1.4, BRASS, material="metal", collide=False)
        p.flame(x, top + 5.0, z, "g", 6.0, 46.0, 20.0, pool=0.0)
        great = 4 if p.sx > 0 else 3
        k.rig(p, "lamps_beam", x, top + 5.0, z, great=great, sp=0.5 * p.sx, n=2, len=230.0, seed=great)
        if p.sx < 0:
            k.rig(p, "lamps_barber", x, h, z, ds=ds, seg=4.4)
        else:
            k.rig(p, "lamps_bee", x, h, z, top=top - h, lit=20.0)
        # at the foot: the door, a bench, a garden with a fence
        p.box(x - 2.4, x + 2.4, y + 2.0, y + 9.0, z + 5.2, z + 7.0, STONE[0])
        p.door(x, y + 2.0, z + 7.0, 3.0, 5.6, "z+", (YELLOW, RED)[p.sx < 0])
        p.wall_lamp(x + 2.0, y + 7.6, z + 7.0, "z+", "g", 15.0)
        p.post_sign(x - 7.4, z + 9.2, k.pick(p, "BEWARE OF THE BUZZ", "SHAVE & A SIGNAL 2d"), "z+", 5.2, 1.9, y=y)
        for i in range(5):
            p.box(x - 9.0 + i * 4.6, x - 8.6 + i * 4.6, y, y + 2.4, -107.6, -107.2, WHITE)
        p.box(70.0, 82.0, y, y + 2.2, -92.4, -90.6, HEDGE[0], mix=HEDGE, cell=4.0)
        p.box(70.0, 72.0, y, y + 2.2, -106.0, -92.4, HEDGE[1], mix=HEDGE, cell=4.0)
        for dx, dz, g in ((75.0, -97.0, "v"), (78.6, -101.4, "p"), (74.6, -104.0, "c")):
            _moonflower(p, dx, dz, y, g, 5.0 + (dx % 3.0))
        p.brazier(68.0, -91.6, y, 0.9)
        # along the promenade
        for u, g in ((27.0, "g"), (55.0, "g"), (72.0, "a"), (99.0, "a")):
            p.crook(u, -81.6, y, 6.8, g, 1.0 if u < 90 else -1.0)
        rail(p, "x", -80.5, 23.5, 47.0, y, 2.8, STONE[2], 8.0)
        rail(p, "x", -80.5, 60.0, 76.6, y, 2.8, STONE[2], 8.0)
        rail(p, "x", -80.5, 87.4, 104.0, y, 2.8, STONE[2], 8.0)


def _moonflower(p: Put, x: float, z: float, y: float, glow: str, h: float = 6.4, count: bool = True) -> None:
    """A flower that only opens at night, and lights the way to itself."""
    p.cyl(x, y, y + h, z, 0.5, "#4a8a4e")
    for i, a in enumerate((0.4, 2.5, 4.6)):
        yy = y + h * (0.3 + 0.18 * i)
        leaf = p.b.add("leaf", [p.sx * x + math.cos(a) * 0.9, yy, z + math.sin(a) * 0.9], [0.9, 2.4, 0.2], "#5aa05a", collide=False,
                       r=[0.9, -a + math.pi / 2.0, 0.0])
        leaf["_face"] = "y+"
    p.round("petalcup", x, y + h - 0.2, y + h + 1.7, z, 2.6, GLOWS[glow][0], material="neon", collide=False)
    p.round("sph", x, y + h + 0.5, y + h + 1.3, z, 0.8, "#d8cc90", material="neon", collide=False)
    p.flame(x, y + h + 1.2, z, glow, 2.8, 14.0, 7.0, True, count=count)


# =================================================================== the south
def _works(k: Key) -> None:
    """The oil works: olive oil, no whales harmed, no naked flames (they are
    everywhere).  An engine, vats, a line filling lamps -- and stairs down
    to the cisterns."""
    x0, x1, z0, z1 = WORKS
    y, top = L1, 15.6
    for p in k.sides:
        inside = (x0 + 1.0, x1 - 1.0, z0 + 1.0, z1 - 1.0)
        p.room(inside, y - 0.3, top, (0.34, 0.27, 0.27))
        gaps = {"z-": [(78.0, 86.0, y, y + 9.0), (88.6, 94.6, y + 4.0, y + 9.0)], "x-": [(41.6, 49.0, y, y + 9.0), (26.0, 32.0, y + 4.0, y + 9.0)],
                "z+": [(84.0, 92.0, y, y + 9.0), (68.0, 74.0, y + 4.0, y + 9.0)], "x+": [(27.0, 33.0, y + 4.0, y + 9.0), (39.0, 45.0, y + 4.0, y + 9.0)]}
        p.walls(WORKS, y, top, BRICK, ("#d8b890", "#ceae86"), gaps=gaps)
        hole = (CELLAR[0], CELLAR[1], z0 + 2.0, CELLAR[3])
        p.floor(inside, y + 0.06, ("#a89884", "#9c8c78", "#b2a28e"), t=0.1, holes=[hole], cell=5.0)
        # iron windows, alight
        for side, gs in gaps.items():
            for g0, g1, b0, b1 in gs:
                if b0 < y + 1.0:
                    continue
                at = {"z-": z0 + 0.4, "z+": z1 - 0.4, "x-": x0 + 0.4, "x+": x1 - 0.4}[side]
                if side[0] == "z":
                    p.box(g0, g1, b0, b1, at - 0.06, at + 0.06, "#ffc878", material="glass", alpha=0.42)
                    for i in range(1, 4):
                        u = g0 + (g1 - g0) * i / 4.0
                        p.box(u - 0.1, u + 0.1, b0, b1, at - 0.12, at + 0.12, IRON, material="metal", collide=False)
                    p.box(g0, g1, (b0 + b1) / 2.0 - 0.1, (b0 + b1) / 2.0 + 0.1, at - 0.12, at + 0.12, IRON, material="metal", collide=False)
                else:
                    p.box(at - 0.06, at + 0.06, b0, b1, g0, g1, "#ffc878", material="glass", alpha=0.42)
                    for i in range(1, 4):
                        u = g0 + (g1 - g0) * i / 4.0
                        p.box(at - 0.12, at + 0.12, b0, b1, u - 0.1, u + 0.1, IRON, material="metal", collide=False)
                    p.box(at - 0.12, at + 0.12, (b0 + b1) / 2.0 - 0.1, (b0 + b1) / 2.0 + 0.1, g0, g1, IRON, material="metal", collide=False)
        # the roof, a saw's teeth, a row of lights in each
        p.ceiling(inside, top - 0.3, ("#8a6a4a", "#806040"), t=0.3)
        p.slab((x0 - 0.5, x1 + 0.5, z0 - 0.5, z1 + 0.5), top + 0.8, 0.8, SLATE[1], mix=SLATE, cell=7.0)
        for i in range(3):
            a = z0 + 0.4 + i * 9.4
            for j in range(3):
                p.box(x0 + 0.4, x1 - 0.4, top + 0.8 + j * 1.5, top + 2.3 + j * 1.5, a + j * 2.9, a + 8.6, SLATE[(i + j) % 3], mix=SLATE, cell=9.0)
            for j in range(6):
                p.box(x0 + 2.4 + j * 5.8, x0 + 6.8 + j * 5.8, top + 1.6, top + 4.6, a + 8.6, a + 8.72, GLOWS["a"][0], material="neon", collide=False)
            p.light(82.0, top + 3.6, a + 11.0, AMBER, 1.8, 14.0)
        # the chimney; the lamp on it has been trying to tell you something
        p.box(95.3, 99.3, top + 0.8, top + 17.0, 23.0, 27.0, BRICK[0], mix=BRICK, cell=4.0)
        p.box(94.9, 99.7, top + 17.0, top + 18.2, 22.6, 27.4, STONE_DARK[0])
        k.rig(p, "lamps_smoke", 97.6, top + 18.4, 25.0, lit=2.0, s=2.2, seed=int(p.sx + 5))
        k.rig(p, "lamps_morse", 99.4, top + 18.8, 27.0, seed=int(p.sx + 2))
        # ---- the stairs down, a rail round them
        rail(p, "z", CELLAR[1] + 0.6, z0 + 2.0, CELLAR[3], y, 3.0, IRON, 5.0, 0.4)
        rail(p, "x", z0 + 1.6, CELLAR[0], CELLAR[1] + 0.6, y, 3.0, IRON, 4.0, 0.4)
        p.board(69.0, y + 6.6, z0 + 1.1, 6.4, 1.7, "CISTERNS -- NO LAMPS PAST THIS LAMP", "z+", "#7a2a22", "#ffe6b0", t=0.16)
        # ---- the engine
        p.box(88.6, 97.4, y, y + 1.2, 24.4, 28.8, STONE_DARK[0])
        p.cyl(94.6, y + 1.2, y + 5.8, 26.6, 3.8, "#3f7f6a", material="metal")
        p.cyl(94.6, y + 5.8, y + 6.4, 26.6, 4.2, BRASS, material="metal")
        p.box(88.8, 90.0, y + 1.2, y + 5.0, 25.2, 25.8, IRON, material="metal")
        p.box(88.8, 90.0, y + 1.2, y + 5.0, 27.4, 28.0, IRON, material="metal")
        k.rig(p, "lamps_engine", 89.4, y + 5.0, 26.6, lit=1.0, q=(94.6, y + 6.4, 26.6))
        # ---- the vats, brim full, and the pipes between them
        for i, z in enumerate((33.6, 40.2, 46.0)):
            d = (6.0, 6.0, 5.0)[i]
            p.cyl(95.6, y, y + 0.7, z, d + 0.5, STONE_DARK[1])
            p.cyl(95.6, y + 0.7, y + 6.0, z, d, (COPPER, BRASS, COPPER)[i], material="metal")
            p.cyl(95.6, y + 6.0, y + 6.12, z, d - 0.7, "#c87a1c", material="neon", collide=False)
            for v in (2.0, 4.6):
                p.cyl(95.6, y + v, y + v + 0.3, z, d + 0.16, IRON, material="metal", collide=False)
            p.light(95.6, y + 7.6, z, AMBER, 2.0, 9.0)
        p.box(95.3, 95.9, y + 7.6, y + 8.2, 26.6, 47.0, COPPER, material="metal")
        for z in (33.6, 40.2, 46.0):
            p.box(95.4, 95.8, y + 6.4, y + 7.6, z - 0.2, z + 0.2, COPPER, material="metal", collide=False)
        p.box(94.3, 94.9, y + 6.4, y + 8.2, 26.3, 26.9, COPPER, material="metal", collide=False)
        # ---- the filling line
        p.box(77.4, 80.6, y, y + 2.4, 27.0, 40.0, IRON, material="metal")
        p.box(77.2, 80.8, y + 2.4, y + 2.7, 26.8, 40.2, "#5a4636")
        p.box(77.6, 80.4, y + 6.4, y + 7.4, 32.4, 34.6, COPPER, material="metal")
        for x in (77.0, 81.0):
            p.box(x - 0.25, x + 0.25, y, y + 7.4, 33.2, 33.8, IRON, material="metal")
        p.box(77.0, 81.0, y + 7.4, y + 7.9, 33.0, 34.0, IRON, material="metal")
        k.rig(p, "lamps_filling", 79.0, y + 2.7, 27.4, lit=2.0, run=12.2)
        for x, z in ((76.6, 44.0), (79.8, 45.4), (77.8, 47.2)):
            p.barrel(x, z, y + 0.06, COPPER)
        for x, z, drop, g in ((82.0, 26.0, 2.0, "a"), (84.6, 35.0, 2.0, "g"), (87.6, 44.6, 2.0, "a"), (69.8, 45.6, 2.0, "g")):
            p.hung(x, z, top - 0.3, drop, g, 1.2, 18.0, 3.4)
        # outside
        p.board(82.0, y + 10.4, z0 - 0.2, 11.0, 1.7, k.pick(p, "OIL WORKS -- NO WHALES HARMED", "OIL WORKS -- NO NAKED FLAMES"), "z-", "#2a1c2c", "#ffcf7a", t=0.4)
        p.wall_lamp(77.2, y + 6.4, z0, "z-", "a", 15.0)
        p.wall_lamp(86.8, y + 6.4, z0, "z-", "a", 15.0)
        p.wall_lamp(x0, y + 7.0, 40.6, "x-", "a", 15.0)
        p.wall_lamp(83.2, y + 6.4, z1, "z+", "a", 15.0)
        p.wall_lamp(92.8, y + 6.4, z1, "z+", "a", 15.0)
        for x, z in ((102.6, 38.0), (103.4, 41.2), (102.8, 47.0)):
            p.barrel(x, z, 2.4, COPPER)


def _knolls(k: Key) -> None:
    """The Windmill and the Cuckoo, each on its knoll: a lamp that has to
    shine through a mill's sails, and one that comes out on the hour."""
    x0, x1, z0, z1 = KNOLL
    y = KNOLL_Y
    for p in k.sides:
        for i, (r, top, low) in enumerate((((x0 + 0.08, x1, z0, z1), 4.4, 1.0), ((x0 + 1.5, x1 - 1.5, z0 + 1.2, z1 - 1.0), 5.6, 4.4),
                                           ((x0 + 2.8, x1 - 2.8, z0 + 2.6, z1 - 2.2), y, 5.6))):
            p.box(r[0], r[1], low, top, r[2], r[3], TURF[i], mix=TURF, cell=5.0, studs=True, face="y+")
        p.floor((KNOLL_X - 3.4, KNOLL_X + 3.4, 49.6, z1 - 2.2), y + 0.06, SETT, t=0.1, cell=3.4)
        for u in (-5.6, 5.6):
            _moonflower(p, KNOLL_X + u, 53.8, y, k.pick(p, "p", "v"), 4.2)
        if p.sx < 0:
            _windmill(k, p, KNOLL_X, 45.2, y)
        else:
            _cuckoo(k, p, KNOLL_X, 45.2, y)


def _windmill(k: Key, p: Put, x: float, z: float, y: float) -> None:
    p.box(x - 4.7, x + 4.7, y, y + 2.2, z - 4.4, z + 4.4, STONE_DARK[0], mix=STONE_DARK, cell=3.0)
    for i in range(4):
        w = 4.3 - i * 0.42
        p.box(x - w, x + w, y + 2.2 + i * 5.0, y + 7.2 + i * 5.0, z - w * 0.98, z + w * 0.98, (WHITE, "#eae4d6")[i % 2], mix=(WHITE, "#eee8da"), cell=5.0)
        p.box(x - w - 0.12, x + w + 0.12, y + 7.0 + i * 5.0, y + 7.3 + i * 5.0, z - w - 0.1, z + w + 0.1, TIMBERS[1], collide=False)
    p.door(x, y + 2.2, z + 4.22, 2.8, 5.2, "z+", "#3f6fb0")
    p.window(x, y + 10.6, z + 3.8, 1.8, 2.4, "z+", "a")
    p.window(x, y + 15.4, z + 3.39, 1.6, 2.0, "z+", "g")
    top = y + 22.2
    # the cap, and the lamp in it that shines out through the sails
    p.cyl(x, top, top + 0.8, z, 8.0, TIMBERS[1])
    p.box(x - 2.8, x + 2.8, top + 0.8, top + 5.2, z - 2.8, z + 2.2, "#b8553a", mix=TILE, cell=4.0)
    p.round("hemi", x, top + 5.2, top + 7.6, z - 0.3, 6.4, TILE[0], collide=False)
    p.box(x - 1.9, x + 1.9, top + 1.2, top + 4.8, z + 2.2, z + 2.5, GLOWS["g"][0], material="neon")
    p.cyl(x, top + 2.4, top + 3.6, z + 3.0, 1.2, IRON, material="metal")
    k.rig(p, "lamps_sails", x, top + 3.0, z + 4.4, lit=-2.0, r=13.0)
    p.flame(x, top + 3.2, z + 3.4, "g", 5.0, 36.0, 15.0, True, pool=0.0)
    k.rig(p, "lamps_beam", x, top + 3.2, z + 3.0, great=7, sp=0.46, n=1, len=170.0, seed=7)


def _cuckoo(k: Key, p: Put, x: float, z: float, y: float) -> None:
    wood, dark = "#a86a3c", "#7a4826"
    p.box(x - 4.7, x + 4.7, y, y + 2.2, z - 4.4, z + 4.4, STONE_DARK[0], mix=STONE_DARK, cell=3.0)
    p.box(x - 4.3, x + 4.3, y + 2.2, y + 9.6, z - 4.2, z + 4.2, wood, mix=(wood, "#b07244", "#9e6236"), cell=3.4)
    p.box(x - 5.4, x + 5.4, y + 9.6, y + 10.4, z - 5.0, z + 5.0, dark)
    p.box(x - 5.0, x + 5.0, y + 10.4, y + 22.2, z - 4.2, z + 4.2, wood, mix=(wood, "#b07244", "#9e6236"), cell=4.0)
    p.door(x, y + 2.2, z + 4.2, 2.8, 5.2, "z+", "#4a7a4a")
    # the face, its numbers, the little door over it
    p.cyl(x, y + 12.6, y + 12.7, z, 0.2, dark, collide=False)
    p.board(x, y + 14.8, z + 4.4, 7.0, 7.0, "hl_clock", "z+", "#f2e8d0", t=0.3, collide=True)
    p.box(x - 1.7, x + 1.7, y + 19.0, y + 22.0, z + 4.2, z + 4.34, "#2a1810", collide=False)
    k.rig(p, "lamps_cuckoo", x, y + 14.8, z + 4.6, lit=0.0, door=5.4)
    for i in range(6):
        f = i * 1.02
        p.box(x - 6.6 + f, x + 6.6 - f, y + 22.2 + i * 1.3, y + 23.5 + i * 1.3, z - 5.0, z + 5.6, (dark, "#8a5630")[i % 2])
    # carved leaves along the eaves, fir cones for weights
    for u in (-5.6, -3.4, 3.4, 5.6):
        leaf = p.round("leaf", x + u, y + 20.4 + (5.6 - abs(u)) * 0.9, y + 23.4 + (5.6 - abs(u)) * 0.9, z + 5.7, 1.4, "#5a8a46", depth=0.3, collide=False)
        leaf["r"] = [0.0, 0.0, 0.5 if u * p.sx > 0 else -0.5]
    top = y + 30.0
    p.cyl(x, top, top + 0.8, z, 4.4, BRASS, material="metal")
    p.cyl(x, top + 0.8, top + 3.8, z, 2.6, GLOWS["g"][0], material="neon")
    p.round("cone", x, top + 3.8, top + 6.2, z, 4.6, "#4a7a4a", collide=False)
    p.flame(x, top + 2.4, z, "g", 5.0, 36.0, 15.0, True, pool=0.0)
    p.light(x, y + 14.0, z + 8.5, FLAME, 2.6, 13.0)
    k.rig(p, "lamps_beam", x, top + 2.4, z, great=8, sp=-0.46, n=1, len=170.0, seed=8)


def _gardens(k: Key) -> None:
    """The moth gardens: beds of flowers that open at night, hedges, and in
    the middle the lamp the Queen of them all has come to."""
    y = L1
    for p in k.sides:
        for r in ((64.6, 82.0, 54.6, 56.4), (94.0, 103.4, 54.6, 56.4), (64.6, 66.4, 56.4, 63.0), (64.6, 66.4, 71.0, 79.4),
                  (66.4, 79.6, 77.6, 79.4), (90.4, 103.4, 77.6, 79.4), (101.6, 103.4, 56.4, 77.6)):
            p.box(r[0], r[1], y, y + 3.4, r[2], r[3], HEDGE[0], mix=HEDGE, cell=4.0)
            p.box(r[0] + 0.3, r[1] - 0.3, y + 3.4, y + 4.0, r[2] + 0.3, r[3] - 0.3, HEDGE[1], mix=HEDGE, cell=6.0)
        for r in ((82.0, 94.0, 54.0, 61.0), (79.6, 90.4, 73.0, 80.0), (64.0, 78.0, 63.0, 71.0), (78.0, 92.0, 61.0, 73.0)):
            p.floor(r, y + 0.06, ("#d8c8a0", "#ccbc94", "#e0d2ac"), t=0.1, cell=3.6)
        # the Queen's lamp
        x, z = 85.0, 67.0
        p.cyl(x, y, y + 1.0, z, 6.4, STONE[1])
        p.cyl(x, y + 1.0, y + 1.8, z, 4.4, STONE[2])
        p.cyl(x, y + 1.8, y + 13.0, z, 1.0, IRON, material="metal")
        p.box(x - 1.8, x + 1.8, y + 13.0, y + 13.5, z - 1.8, z + 1.8, IRON, material="metal")
        p.box(x - 1.3, x + 1.3, y + 13.5, y + 17.0, z - 1.3, z + 1.3, GLOWS["w"][0], material="neon")
        for u in (-1.5, 1.5):
            for v in (-1.5, 1.5):
                p.box(x + u - 0.16, x + u + 0.16, y + 13.5, y + 17.0, z + v - 0.16, z + v + 0.16, IRON, material="metal", collide=False)
        p.box(x - 2.0, x + 2.0, y + 17.0, y + 17.6, z - 2.0, z + 2.0, IRON, material="metal")
        p.round("cone", x, y + 17.6, y + 19.6, z, 3.4, IRON, material="metal", collide=False)
        p.flame(x, y + 15.2, z, "w", 5.6, 34.0, 17.0, True)
        k.rig(p, "lamps_queen", x, y + 15.0, z, seed=int(p.sx + 2))
        # beds
        for i, (bx, bz, w, d) in enumerate(((73.6, 59.8, 11.0, 4.4), (72.4, 74.4, 9.0, 4.4), (97.0, 60.6, 6.4, 6.0), (96.4, 72.8, 7.6, 6.0))):
            p.box(bx - w / 2.0, bx + w / 2.0, y, y + 1.0, bz - d / 2.0, bz + d / 2.0, STONE[i % 4])
            p.box(bx - w / 2.0 + 0.5, bx + w / 2.0 - 0.5, y + 1.0, y + 1.3, bz - d / 2.0 + 0.5, bz + d / 2.0 - 0.5, "#5a4436")
            for j in range(3):
                u = (j - 1.0) * w * 0.32
                _moonflower(p, bx + u, bz + (0.8 if j % 2 else -0.7), y + 1.3, "vpcwbnvp"[(i * 3 + j) % 8], 4.6 + ((i * 5 + j * 3) % 4) * 0.8)
            for j in range(7):
                u, v = (j - 3.0) * w * 0.13, ((j * 37) % 10 - 4.5) * d * 0.075
                p.round("sph", bx + u, y + 1.25, y + 2.1, bz + v, 1.0, ("#4a8f4a", "#e8b0e0", "#b8c8ff")[j % 3], collide=False)
        # a moth in box and a lamp in box, clipped
        for bx, bz, kind in ((68.8, 73.2, 0), (99.4, 66.8, 1)):
            p.box(bx - 1.1, bx + 1.1, y, y + 1.2, bz - 1.1, bz + 1.1, STONE_DARK[0])
            if kind:
                for a, c, d, e in ((1.2, 2.2, 1.5, 1.5), (2.2, 5.4, 1.1, 1.1), (5.4, 6.0, 1.6, 1.6), (6.0, 7.0, 0.7, 0.7)):
                    p.box(bx - d, bx + d, y + a, y + c, bz - e, bz + e, HEDGE[int(a) % 3])
            else:
                p.box(bx - 0.6, bx + 0.6, y + 1.2, y + 6.0, bz - 0.6, bz + 0.6, HEDGE[0])
                for u in (-1.0, 1.0):
                    p.box(bx + u * 0.6, bx + u * 3.2, y + 3.4, y + 6.8, bz - 0.4, bz + 0.4, HEDGE[1])
                    p.box(bx + u * 0.6, bx + u * 2.4, y + 1.8, y + 3.4, bz - 0.4, bz + 0.4, HEDGE[2])
        p.post_sign(80.0, 58.4, k.pick(p, "PLEASE DO NOT WEAR WOOL", "MOTHS: DO NOT FEED (JUMPERS)"), "z-", 5.4, 1.9, y=y)
        for bx, bz, w in ((78.4, 72.4, 1.0), (92.4, 63.6, -1.0)):
            p.box(bx - 2.2, bx + 2.2, y + 1.5, y + 1.9, bz - 0.8, bz + 0.8, PLANKS[0])
            for u in (-1.7, 1.7):
                p.box(bx + u - 0.25, bx + u + 0.25, y, y + 1.5, bz - 0.7, bz + 0.7, IRON, material="metal")
        # trees between the gardens and the plaza, strung with jars
        for bx, bz, h in ((58.6, 63.0, 11.0), (50.4, 72.0, 12.6), (59.0, 76.4, 10.0)):
            _jar_tree(p, bx, bz, 2.4, h)


def _jar_tree(p: Put, x: float, z: float, y: float, h: float) -> None:
    """A pine the wind has bent flat, with fireflies in jars hung in it."""
    p.box(x - 0.8, x + 0.8, y, y + h, z - 0.8, z + 0.8, TIMBERS[1])
    for i, (dx, dz, w, d, t) in enumerate(((0.8, 0.0, 5.0, 4.4, 1.7), (2.6, -0.8, 3.8, 3.2, 1.5), (-2.0, 1.0, 3.0, 2.8, 1.3))):
        yy = y + h - 0.6 + (0.0, 1.5, -1.8)[i]
        p.box(x + dx - w, x + dx + w, yy, yy + t, z + dz - d, z + dz + d, HEDGE[i], mix=HEDGE, cell=4.0)
    for i, (dx, dz) in enumerate(((3.6, 1.6), (-2.6, -1.8), (4.4, -2.4))):
        g = "nac"[i]
        yy = y + h - 1.6 - 0.7 * (i % 2) - (1.6 if dx < 0 else 0.0)
        p.box(x + dx - 0.05, x + dx + 0.05, yy, y + h + 0.6, z + dz - 0.05, z + dz + 0.05, "#b8a070", collide=False)
        p.cyl(x + dx, yy - 1.4, yy, z + dz, 1.0, GLASS, material="glass", alpha=0.35, collide=False)
        p.cyl(x + dx, yy - 1.2, yy - 0.5, z + dz, 0.5, GLOWS[g][0], material="neon", collide=False)
        p.flame(x + dx, yy - 0.8, z + dz, g, 2.4, 13.0, 5.5, i == 0)


def _pools(k: Key) -> None:
    """The tide pools below the plaza: the Shrimp Light on its rock in one,
    the Candle Light standing in the other, and between them the cave mouth
    that nobody has ever seen anything go into."""
    y = L0
    for p in k.sides:
        x, z = 27.0, 66.0
        for r, h in (((16.0, 38.0, 56.0, 57.0), 0.5), ((16.0, 38.0, 75.0, 76.0), 0.5), ((16.0, 17.0, 57.0, 75.0), 0.5), ((37.0, 38.0, 57.0, 75.0), 0.5)):
            n = 5
            for i in range(n):
                a = (r[0] + (r[1] - r[0]) * i / n, r[0] + (r[1] - r[0]) * (i + 1) / n) if r[1] - r[0] > 2.0 else (r[0], r[1])
                b = (r[2] + (r[3] - r[2]) * i / n, r[2] + (r[3] - r[2]) * (i + 1) / n) if r[3] - r[2] > 2.0 else (r[2], r[3])
                p.box(a[0], a[1], y, y + h + 0.25 * ((i * 3) % 4), b[0], b[1], CLIFF[i % 4])
        if p.sx < 0:
            _shrimp_light(k, p, x, z)
        else:
            _candle_light(k, p, x, z)
        # starfish, anemones, shells that somebody has put lamps in
        for i, (u, v) in enumerate(((19.6, 59.4), (34.6, 60.4), (20.4, 73.0), (34.0, 73.4))):
            p.round("star", u, POOL_BED, POOL_BED + 0.24, v, 1.7, ("#e8683a", "#d84a8a", "#e8a83a", "#8a5ad8")[i], depth=1.7, collide=False)
            for j in range(4):
                a = j * 1.57 + i
                p.cyl(u + 2.4 * math.cos(a) * 0.4 + 1.8, POOL_BED, POOL_BED + 0.7 + 0.2 * (j % 2), v + 2.4 * math.sin(a) * 0.4, 0.34,
                      GLOWS["pcvn"[i]][0], material="neon", collide=False)
        for u, v, g in ((9.0, 53.6, "c"), (40.4, 66.0, "p"), (12.6, 77.4, "b")):
            p.round("bowl", u, y, y + 1.0, v, 2.6, "#e8d0c8", collide=False)
            p.round("sph", u, y + 0.6, y + 1.6, v, 1.2, GLOWS[g][0], material="neon", collide=False)
            p.flame(u, y + 1.6, v, g, 2.6, 12.0, 6.0)
        # the way down: rocks shouldered round the mouth of it, a lamp each side
        x1 = MOUTH[1]
        for i, (a, c, b0, b1, h) in enumerate(((x1, x1 + 2.6, 56.0, 61.0, 4.4), (x1, x1 + 2.0, 61.0, 66.0, 2.6), (x1, x1 + 2.8, 66.0, 70.0, 1.6))):
            p.box(a, c, y - 0.6, y + h, b0, b1, CLIFF[i], mix=CLIFF, cell=4.0)
        p.sidelight(8.6, 72.6, y, "r" if p.sx < 0 else "n", 5.4)
        for u, v, h in ((30.0, 52.6, 7.0), (13.4, 69.8, 6.6)):
            p.crook(u, v, y, h, "g", 1.0)
    c = k.c
    c.box(-8.0, 8.0, 4.4, 6.6, 54.0, 57.4, CLIFF[1], mix=CLIFF, cell=4.0)
    c.box(-6.6, 6.6, 6.6, 7.8, 54.6, 57.0, CLIFF[3], mix=CLIFF, cell=4.0)
    for sx in (1.0, -1.0):
        c.box(sx * 5.06, sx * 8.0, L1, 4.4, 54.0, 57.4, CLIFF[2], mix=CLIFF, cell=4.0)
    c.box(-5.0, 5.0, L1, 4.4, 54.0, 55.0, CLIFF[0])
    c.board(0.0, 5.5, 57.56, 8.6, 1.5, "NO SMUGGLERS DOWN HERE", "z+", "#20283f", "#ffd98a", t=0.3)


def _shrimp_light(k: Key, p: Put, x: float, z: float) -> None:
    """The smallest lighthouse on the key.  Its keeper is a shrimp, and so is
    everybody it is for."""
    for i, (w, d, h0, h1) in enumerate(((4.6, 4.2, POOL_BED, 1.8), (3.6, 3.3, 1.8, 2.8), (2.4, 2.2, 2.8, 3.8))):
        p.box(x - w, x + w, h0, h1, z - d, z + d, CLIFF[i], mix=CLIFF, cell=3.4, studs=True)
    y = 3.8
    for i in range(5):
        p.cyl(x, y + i * 0.8, y + (i + 1) * 0.8, z - 0.4, 1.7 - i * 0.12, (WHITE, "#e8604a")[i % 2])
    p.cyl(x, y + 4.0, y + 4.16, z - 0.4, 1.8, IRON, material="metal", collide=False)
    p.cyl(x, y + 4.16, y + 4.9, z - 0.4, 0.8, GLOWS["p"][0], material="neon")
    p.round("cone", x, y + 4.9, y + 5.5, z - 0.4, 1.3, "#e8604a", collide=False)
    p.box(x + 1.1, x + 2.1, y, y + 0.9, z + 0.4, z + 1.3, PLASTER[0])
    p.round("cone", x + 1.6, y + 0.9, y + 1.5, z + 0.85, 1.5, TILE[0], collide=False)
    p.box(x + 1.45, x + 1.75, y, y + 0.5, z + 1.3, z + 1.36, TIMBER, collide=False)
    p.post_sign(x - 2.6, z + 2.6, "SHRIMPS KEEP LEFT", "z+", 2.6, 1.0, y=1.8, post=0.8)
    p.flame(x, y + 4.5, z - 0.4, "p", 3.6, 20.0, 7.0, True)
    k.rig(p, "lamps_shrimp", x, y, z - 0.4, lit=2.0)
    k.rig(p, "lamps_beam", x, y + 4.5, z - 0.4, sp=1.3, n=1, len=24.0, w=2.2, hue="w", seed=11)


def _candle_light(k: Key, p: Put, x: float, z: float) -> None:
    """The Candle Light: a candle.  It is as big as a church and it has been
    burning since Tuesday."""
    p.cyl(x, POOL_BED, 1.8, z, 14.0, BRASS, material="metal")
    p.cyl(x, 1.8, 2.8, z, 10.4, COPPER, material="metal")
    p.cyl(x, 2.8, 3.8, z, 8.6, BRASS, material="metal")
    p.box(x + 6.0, x + 9.0, 1.0, 1.8, z - 0.7, z + 0.7, BRASS, material="metal")
    p.box(x + 8.2, x + 9.0, 1.8, 4.4, z - 0.7, z + 0.7, BRASS, material="metal")
    p.box(x + 6.4, x + 8.2, 3.6, 4.4, z - 0.7, z + 0.7, BRASS, material="metal")
    y = 3.8
    for i in range(5):
        p.cyl(x, y + i * 4.2, y + (i + 1) * 4.2, z, 7.2 - 0.12 * i, CREAM)
    top = y + 21.0
    p.core(x, z, 3.6, 2.8, y + 20.9)
    p.cyl(x, top, top + 1.0, z, 7.6, "#fff6e0")
    # wax, run down the side of it
    for i, (a, l0, l1) in enumerate(((0.3, 8.0, 21.4), (1.3, 13.0, 21.2), (2.2, 9.0, 21.4), (3.1, 15.0, 21.0), (4.0, 9.0, 21.4), (4.9, 12.0, 21.2), (5.7, 8.6, 21.4))):
        dx, dz = math.cos(a) * 3.5, math.sin(a) * 3.5
        p.box(x + dx - 0.6, x + dx + 0.6, y + l0, y + l1, z + dz - 0.6, z + dz + 0.6, "#fff4dc", collide=False)
        p.round("sph", x + dx, y + l0 - 0.9, y + l0 + 0.7, z + dz, 1.6, "#fff4dc", collide=False)
    p.cyl(x, top + 1.0, top + 2.4, z, 0.5, BLACK, collide=False)
    k.rig(p, "lamps_fire", x, top + 2.2, z, s=2.6)
    p.flame(x, top + 5.0, z, "a", 5.6, 44.0, 17.0, True, pool=0.0)
    p.light(x, y + 14.0, z + 9.0, GLOBE, 2.4, 18.0)
    p.light(x, y + 14.0, z - 9.0, GLOBE, 2.4, 18.0)
    p.post_sign(x - 8.6, z + 7.2, "DO NOT BLOW", "z+", 3.6, 1.6, y=POOL_BED, post=2.6)


def _beach(k: Key) -> None:
    """The wreckers' beach: false lights in a row, a signpost that has sunk
    more ships than the reef, what is left of the last one -- and at either
    end a lighthouse that is not quite right."""
    rng = random.Random(77)
    for p in k.sides:
        # dunes
        for x, z, w, d, n in ((20.0, 82.6, 9.0, 4.0, 2), (36.0, 84.0, 13.0, 6.0, 3), (54.0, 82.4, 12.0, 4.0, 2), (72.0, 85.0, 13.0, 7.0, 3),
                              (47.0, 93.4, 8.0, 4.6, 1), (66.0, 95.0, 9.0, 3.6, 1), (103.0, 88.0, 5.0, 9.0, 2)):
            for i in range(n):
                f = i * 1.5
                p.box(x - w / 2.0 + f, x + w / 2.0 - f, L0 + i * 0.9, L0 + (i + 1) * 0.9, z - d / 2.0 + f * 0.6, z + d / 2.0 - f * 0.6,
                      SAND[(i + 1) % 3], mix=SAND, cell=6.0, studs=True)
            for j in range(4):
                u, v = x + (rng.random() - 0.5) * (w - 4.0), z + (rng.random() - 0.5) * 1.2
                yy = p.top(u, v)
                for s in (-0.3, 0.0, 0.3):
                    p.bar((u, yy, v), (u + s * 1.5 + 0.4, yy + 1.9, v + s), 0.12, "#a8b070")
        # the false lights: a lamp on a pole, a lamp on a pole, a lamp on a pole
        for i, x in enumerate((28.0, 40.0, 80.0)):
            z = 97.0 if i % 2 else 95.4
            p.cyl(x, L0, L0 + 9.6, z, 0.5, TIMBERS[0])
            p.box(x - 1.7, x + 0.3, L0 + 9.2, L0 + 9.5, z - 0.12, z + 0.12, TIMBERS[0], collide=False)
            g = "rn"[(i + (p.sx > 0)) % 2]
            p.lantern(x - 1.5, L0 + 6.6, z, 1.2, g)
            p.box(x - 1.56, x - 1.44, L0 + 8.8, L0 + 9.2, z - 0.06, z + 0.06, IRON, collide=False)
            p.flame(x - 1.5, L0 + 7.6, z, g, 3.4, 18.0, 9.0, True)
        p.post_sign(24.0, 101.0, "SAFE HARBOUR THIS WAY" if p.sx > 0 else "PILOT CLUB: ALL WRECKS WELCOME", "z+", 6.4, 2.2, "#3a1a24", "#ffb0a0", post=3.6, y=0.4)
        # ribs of the one before last, and what she carried
        for i in range(5):
            x = 72.0 + i * 3.6
            for s in (-1.0, 1.0):
                h = 4.6 - abs(i - 2) * 0.7
                p.box(x - 0.45, x + 0.45, -2.0, h, 101.0 + s * 3.6 - 0.45, 101.0 + s * 3.6 + 0.45, TIMBERS[1])
                p.box(x - 0.4, x + 0.4, h - 0.2, h + 1.6, 101.0 + s * 3.0 - 0.4, 101.0 + s * 3.0 + 0.4, TIMBERS[0], collide=False)
        p.box(70.6, 87.6, -1.4, 0.9, 100.5, 101.5, TIMBER)
        for x, z, s in ((68.4, 99.6, 2.2), (90.0, 98.4, 2.6)):
            p.crate(x, z, s, 0.4 if z > 98 else L0)
        # a fire of driftwood, logs round it
        p.cyl(55.6, L0, L0 + 0.5, 89.0, 4.4, STONE_DARK[0])
        for a in range(5):
            p.bar((55.6 + math.cos(a * 1.26) * 1.6, L0 + 0.4, 89.0 + math.sin(a * 1.26) * 1.6), (55.6, L0 + 2.2, 89.0), 0.4, TIMBERS[1])
        p.n.fires.append([round(p.sx * 55.6, 2), L0 + 1.0, 89.0, 1.5])
        p.flame(55.6, L0 + 3.0, 89.0, "a", 4.4, 24.0, 12.0)
        for x, z, a in ((51.4, 89.0, 0), (59.8, 89.6, 0), (55.4, 92.8, 1)):
            p.box(x - (2.2 if a else 0.6), x + (2.2 if a else 0.6), L0, L0 + 1.2, z - (0.6 if a else 2.2), z + (0.6 if a else 2.2), TIMBERS[1])
        half = math.pi / 2.0
        k.rig(p, "lamps_wreckers", 55.6, L0, 89.0, lit=2.0, seed=int(p.sx + 2), spots=[(51.4, L0 + 1.2, 88.4, half, "log"), (59.8, L0 + 1.2, 90.2, -half, "log"),
              (55.0, L0 + 1.2, 92.8, math.pi, "log"), (47.0, L0 + 0.9, 96.0, 0.2, "glass")])
        # rocks along the water's edge, and the reef off it
        for x, z, w, d, h in ((16.0, 105.0, 5.0, 4.0, 1.6), (33.0, 107.0, 6.0, 4.0, 0.9), (92.0, 106.0, 7.0, 5.0, 2.6), (103.0, 101.0, 6.0, 6.0, 4.0),
                              (108.0, 94.0, 5.0, 8.0, 3.4)):
            p.box(x - w / 2.0, x + w / 2.0, SEABED, h, z - d / 2.0, z + d / 2.0, CLIFF[int(x) % 4], mix=CLIFF, cell=5.0, studs=True)
            p.box(x - w / 2.0 + 1.0, x + w / 2.0 - 1.4, h, h + 1.3, z - d / 2.0 + 0.8, z + d / 2.0 - 0.9, CLIFF[(int(x) + 1) % 4])
        for i, (x, z, w, d, h) in enumerate(((40.0, 121.0, 5.0, 6.0, 0.6), (44.0, 127.0, 4.0, 5.0, 2.4), (76.0, 119.0, 5.0, 5.0, 1.0), (73.0, 126.0, 6.0, 6.0, 3.0),
                                             (88.0, 123.0, 8.0, 6.0, 1.4), (26.0, 125.0, 7.0, 5.0, 1.2), (102.0, 117.0, 6.0, 7.0, 2.2))):
            p.box(x - w / 2.0, x + w / 2.0, SEABED, h, z - d / 2.0, z + d / 2.0, CLIFF[i % 4], studs=True)
        if p.sx < 0:
            _leaning_light(k, p)
        else:
            _upside_down_light(k, p)


def _leaning_light(k: Key, p: Put) -> None:
    """The Leaning Light.  It is the island that is crooked."""
    x, z = CORNER
    y = L0
    p.box(x - 7.6, x + 7.6, y, y + 1.2, z - 7.4, z + 7.4, STONE_DARK[0], mix=STONE_DARK, cell=5.0, studs=True)
    p.box(x - 6.2, x + 6.2, y + 1.2, y + 2.4, z - 6.0, z + 6.0, STONE[1], mix=STONE, cell=5.0, studs=True)
    b = y + 2.4
    for i in range(10):
        w = 4.5 - i * 0.16
        sx = -0.62 * i * (1.0 + i * 0.03)
        p.box(x + sx - w, x + sx + w, b + i * 3.6, b + (i + 1) * 3.6, z - w, z + w, (WHITE, "#3f72b8")[i % 2],
              mix=((WHITE, "#efeade") if i % 2 == 0 else ("#3f72b8", "#386aae")), cell=5.0)
        p.box(x + sx - w - 0.16, x + sx + w + 0.16, b + (i + 1) * 3.6 - 0.36, b + (i + 1) * 3.6 + 0.07, z - w - 0.16, z + w + 0.16, STONE[2], collide=False)
    top = b + 36.0
    sx = -0.62 * 10.0 * 1.3
    p.box(x + sx - 4.6, x + sx + 4.6, top, top + 0.7, z - 4.6, z + 4.6, IRON, material="metal")
    p.box(x + sx - 1.7, x + sx + 1.7, top + 0.7, top + 5.0, z - 1.7, z + 1.7, GLOWS["g"][0], material="neon")
    for u in (-2.0, 2.0):
        for v in (-2.0, 2.0):
            p.box(x + sx + u - 0.2, x + sx + u + 0.2, top + 0.7, top + 5.0, z + v - 0.2, z + v + 0.2, IRON, material="metal", collide=False)
    p.box(x + sx - 2.8, x + sx + 2.8, top + 5.0, top + 5.7, z - 2.8, z + 2.8, "#3f72b8")
    p.box(x + sx - 1.6, x + sx + 1.6, top + 5.7, top + 7.0, z - 1.6, z + 1.6, "#3f72b8")
    # the props somebody has put under it, and the plumb line that gave up
    for v in (-3.0, 0.0, 3.0):
        p.bar((x - 9.6, y, z + v), (x - 4.6, b + 14.0, z + v * 0.6), 0.7, TIMBERS[1])
        p.box(x - 10.3, x - 8.9, y, y + 1.0, z + v - 0.7, z + v + 0.7, TIMBER)
    p.door(x, b, z + 4.5, 2.6, 3.2, "z+", YELLOW)
    p.wall_lamp(x + 2.6, b + 6.0, z + 4.34, "z+", "g", 15.0)
    p.post_sign(x + 0.6, z + 9.2, "IT IS THE ISLAND THAT IS CROOKED", "z+", 6.4, 2.0, y=y)
    p.flame(x + sx, top + 2.8, z, "g", 5.6, 44.0, 18.0, pool=0.0)
    k.rig(p, "lamps_beam", x + sx, top + 2.8, z, sp=0.4, n=1, len=190.0, tilt=-0.13, seed=9)


def _upside_down_light(k: Key, p: Put) -> None:
    """The Upside-Down Light, built exactly to the drawing: its dome in the
    sand, its lamp at your ankles, its door in the sky and the front path
    with it."""
    x, z = CORNER
    y = L0
    p.box(x - 7.6, x + 7.6, y, y + 1.2, z - 7.4, z + 7.4, STONE_DARK[0], mix=STONE_DARK, cell=5.0, studs=True)
    p.box(x - 1.5, x + 1.5, y + 1.2, y + 2.0, z - 1.5, z + 1.5, BRASS, material="metal")
    b = y + 2.0
    p.box(x - 2.8, x + 2.8, b, b + 1.0, z - 2.8, z + 2.8, "#c8443c")
    p.box(x - 1.9, x + 1.9, b + 1.0, b + 5.2, z - 1.9, z + 1.9, GLOWS["g"][0], material="neon")
    for u in (-2.3, 2.3):
        for v in (-2.3, 2.3):
            p.box(x + u - 0.24, x + u + 0.24, b + 1.0, b + 5.2, z + v - 0.24, z + v + 0.24, IRON, material="metal")
    p.box(x - 4.6, x + 4.6, b + 5.2, b + 6.0, z - 4.6, z + 4.6, IRON, material="metal")
    for i in range(12):
        u = -4.3 + (i % 6) * 1.72
        v = -4.4 if i < 6 else 4.4
        p.box(x + u - 0.1, x + u + 0.1, b + 3.4, b + 5.2, z + v - 0.1, z + v + 0.1, IRON, material="metal", collide=False)
    for i in range(9):
        w = 3.0 + i * 0.18
        p.box(x - w, x + w, b + 6.0 + i * 3.6, b + 9.6 + i * 3.6, z - w, z + w, (WHITE, "#c8443c")[i % 2],
              mix=((WHITE, "#efeade") if i % 2 == 0 else ("#c8443c", "#ba3c34")), cell=5.0)
    top = b + 6.0 + 9 * 3.6
    # the ground it stands on, up there: turf, the path, a gate, a tree -- all hanging down but the turf
    p.box(x - 6.4, x + 6.4, top, top + 1.2, z - 6.0, z + 6.0, TURF[1], mix=TURF, cell=5.0)
    p.box(x - 7.0, x + 7.0, top + 1.2, top + 2.6, z - 6.6, z + 6.6, "#6a5040", mix=("#6a5040", "#5e4636"), cell=5.0)
    p.box(x - 1.2, x + 1.2, top - 0.1, top, z + 4.4, z + 6.0, SETT[0], collide=False)
    p.box(x - 1.5, x + 1.5, top - 5.4, top, z + 4.44, z + 4.6, TIMBER, collide=False)
    p.box(x - 1.2, x + 1.2, top - 5.0, top, z + 4.5, z + 4.7, "#3f8a5a", collide=False)
    for u, h in ((-4.8, 2.0), (-3.4, 2.4), (3.4, 2.4), (4.8, 2.0)):
        p.box(x + u - 0.2, x + u + 0.2, top - h, top, z + 5.4, z + 5.8, WHITE, collide=False)
    p.box(x + 5.0, x + 5.6, top - 3.4, top, z - 4.4, z - 3.8, TIMBERS[1], collide=False)
    p.box(x + 3.9, x + 6.7, top - 6.2, top - 3.2, z - 5.5, z - 2.7, HEDGE[1], collide=False)
    p.post_sign(x - 0.6, z + 9.2, "BUILT TO THE DRAWING. NO COMPLAINTS", "z+", 6.4, 2.0, y=y)
    p.board(x, top - 7.4, z + 4.62, 3.4, 1.3, "THIS WAY UP", "z+", "#2a1a30", "#ffd98a", t=0.16)["r"] = [0.0, 0.0, math.pi]
    p.flame(x, b + 3.1, z, "g", 5.0, 32.0, 15.0)
    p.light(x, b + 26.0, z + 8.0, FLAME, 1.8, 24.0)
    k.rig(p, "lamps_beam", x, b + 3.1, z, sp=-0.55, n=2, len=90.0, w=9.0, seed=10)


def _whale(k: Key) -> None:
    """The Jonah Light: a whale that came in to look at the lamps in 1702 and
    was made into one.  You walk in at the tail and out at the teeth."""
    c = k.c
    z, y = WHALE_Z, L0

    def back(x: float) -> float:
        """The height of the backbone: an arch, down to the sand at the tail."""
        return y + max(1.2, 12.2 - 0.0135 * (x + 5.0) ** 2)

    # the backbone, every joint of it with its wings and its fin
    xs = [-20.4 + i * 2.5 for i in range(21)]
    for i, x in enumerate(xs):
        y0, y1 = back(x), back(x + 2.5)
        fat = 2.1 - max(0.0, x - 4.0) * 0.045
        c.bar((x + 0.15, y0, z), (x + 2.3, y1, z), fat, BONE[i % 3])
        c.bar((x + 1.2, (y0 + y1) / 2 + fat * 0.4, z), (x + 2.2, (y0 + y1) / 2 + fat * 0.4 + max(0.9, 2.9 - abs(x) * 0.07), z), 0.6, BONE[(i + 1) % 3])
        if x > -18.0:
            reach = max(1.3, 3.0 - max(0.0, x) * 0.08)
            c.bar((x + 1.2, (y0 + y1) / 2, z - reach), (x + 1.2, (y0 + y1) / 2, z + reach), 0.5, BONE[(i + 2) % 3])
        if y0 - y < 9.6:
            c.box(x + 0.1, x + 2.4, y, max(y0, y1) + fat / 2, z - 1.05, z + 1.05, "#101830", alpha=0.0)
    # the ribs: nine pairs, each bowed out from the back and in again at the foot
    for i in range(9):
        x = -17.0 + i * 3.7
        w = 7.5 * (1.0 - ((x + 3.0) / 27.0) ** 2 * 0.8)
        h = back(x) - y - 0.4
        mid = 3.8 * min(1.0, h / 11.0)
        for s in (-1.0, 1.0):
            path = []
            for q in (-0.55, -0.15, 0.28, 0.7, 1.08, 1.38, 1.5708):
                up = mid * (1.0 + q / 0.55) if q < 0 else mid + (h - mid) * math.sin(q)
                path.append((x + 0.9 * math.sin(max(0.0, q)) - 0.5, y + up, z + s * (0.5 + w * math.cos(q))))
            for j in range(6):
                c.bar(path[j], path[j + 1], (0.8, 1.0, 1.05, 1.0, 0.9, 0.8)[j], BONE[(i + j) % 3])
            c.box(x - 0.95, x + 0.1, y, y + min(7.4, h), z + s * (0.9 + w * 0.84), z + s * (1.15 + w), "#101830", alpha=0.0)
    # the flukes, flat on the sand
    for s in (-1.0, 1.0):
        for j, (x0, x1, za, zb, top) in enumerate(((29.6, 35.2, 0.9, 3.4, 1.5), (30.6, 36.4, 3.4, 6.2, 1.35), (32.2, 37.4, 6.2, 8.8, 1.2), (34.2, 38.2, 8.8, 10.8, 1.05))):
            c.box(x0, x1, y - 0.1, y + top, z + s * za, z + s * zb, BONE[j % 3])
    c.box(30.4, 36.0, y - 0.1, y + 1.7, z - 0.9, z + 0.9, BONE[1])
    # the flippers: a blade, an arm and four long fingers each, spread on the beach
    for s in (-1.0, 1.0):
        for j in range(4):
            c.bar((-18.6 + j * 1.3, y + 8.6 - j * 0.2, z + s * 7.0), (-16.6, y + 4.4, z + s * 8.5), 0.55, BONE[j % 3])
        c.bar((-16.6, y + 4.6, z + s * 8.4), (-13.2, y + 0.5, z + s * 9.9), 1.1, BONE[0])
        c.box(-17.4, -12.6, y, y + 4.2, z + s * 8.7, z + s * 10.2, "#101830", alpha=0.0)
        for f in range(4):
            px, pz = -12.9, 10.0 + f * 0.15
            for j in range(4 - (f == 3)):
                a = 0.12 + f * 0.24 - j * 0.07
                n = (2.3, 2.0, 1.7, 1.3)[j]
                qx, qz = px + n * math.cos(a), pz + n * math.sin(a)
                c.bar((px, y + 0.3, z + s * pz), (qx - 0.2, y + 0.3, z + s * qz), 0.55 - j * 0.07, BONE[(f + j) % 3])
                px, pz = qx, qz
    # the skull at the west end: a brow, two sockets, the long arch of the jaw
    for x0, x1, ya, yb, w in ((-24.8, -20.2, 8.4, 13.4, 3.6), (-27.4, -22.0, 8.3, 14.4, 5.0), (-30.2, -26.4, 8.4, 13.2, 4.4)):
        c.box(x0, x1, y + ya, y + yb, z - w, z + w, BONE[int(w) % 3], mix=BONE, cell=3.6)
    arch = [(-29.6, 11.6, 3.5), (-33.4, 12.2, 3.0), (-37.2, 12.0, 2.4), (-41.0, 11.2, 1.8), (-44.6, 9.9, 1.2), (-47.4, 8.9, 0.8)]
    for j in range(5):
        (xa, ya, wa), (xb, yb, wb) = arch[j], arch[j + 1]
        for e in (-0.5, 0.0, 0.5):
            c.bar((xa, y + ya - abs(e), z + e * wa), (xb, y + yb - abs(e), z + e * wb), 1.5 - j * 0.14, BONE[(j + int(e * 2)) % 3])
        c.box(xb, xa, y + min(ya, yb) - 1.0, y + max(ya, yb) + 0.5, z - wb * 0.5 - 0.5, z + wb * 0.5 + 0.5, "#101830", alpha=0.0)
        # what it sieved the sea with
        for q in range(4):
            u = (q + 0.5) / 4.0
            x, top, w = xa + (xb - xa) * u, ya + (yb - ya) * u, wa + (wb - wa) * u
            for s in (-1.0, 1.0):
                c.box(x - 0.08, x + 0.08, y + max(8.3, top - 2.9 + j * 0.3), y + top - 0.5, z + s * (w * 0.5 - 0.1), z + s * (w * 0.5 + 0.8), ("#5a4a3c", "#6e5c48")[q % 2], collide=False)
    for s in (-1.0, 1.0):
        c.box(-28.2, -24.8, y + 9.4, y + 12.2, z + s * 4.9, z + s * 5.12, "#1a1626", collide=False)
        c.box(-27.2, -25.8, y + 10.1, y + 11.5, z + s * 5.12, z + s * 5.24, GLOWS["c"][0], material="neon", collide=False)
        # the lower jaw, bowed out like a pair of oars
        jaw = [(-22.4, 8.6, 5.2), (-24.0, 4.2, 6.1), (-28.0, 1.9, 7.0), (-33.0, 1.2, 7.3), (-38.0, 1.1, 6.8), (-42.6, 1.3, 5.7), (-46.4, 1.9, 4.5)]
        for j in range(6):
            (xa, ya, za), (xb, yb, zb) = jaw[j], jaw[j + 1]
            c.bar((xa, y + ya, z + s * za), (xb, y + yb, z + s * zb), 1.7 - abs(j - 2) * 0.14, BONE[j % 3])
            if j:
                lo, hi = min(za, zb), max(za, zb)
                c.box(xb, xa, y, y + max(ya, yb) + 0.8, z + s * (lo - 0.7), z + s * (hi + 0.7), "#101830", alpha=0.0)
        c.box(-24.3, -21.9, y, y + 8.2, z + s * 5.0, z + s * 6.5, "#101830", alpha=0.0)
        c.light(-28.0, y + 10.0, z + s * 8.0, PLANKTON, 1.6, 10.0)
    # on its back, the lantern room somebody has built
    t = y + 15.0
    c.box(-3.4, 3.4, t - 0.4, t + 0.4, z - 3.4, z + 3.4, PLANKS[0], studs=True)
    for dx in (-2.9, 2.9):
        for dz in (-2.9, 2.9):
            c.bar((dx, t - 0.4, z + dz), (dx * 0.8, back(dx) - 0.2, z + dz * 0.5), 0.45, TIMBERS[1])
    for dx in (-3.0, 3.0):
        for dz in (-3.0, 3.0):
            c.box(dx - 0.25, dx + 0.25, t + 0.4, t + 6.0, z + dz - 0.25, z + dz + 0.25, TIMBERS[1])
    c.box(-1.6, 1.6, t + 0.4, t + 5.0, z - 1.6, z + 1.6, GLOWS["g"][0], material="neon")
    c.box(-3.8, 3.8, t + 6.0, t + 6.6, z - 3.8, z + 3.8, TILE[0])
    c.box(-2.6, 2.6, t + 6.6, t + 7.8, z - 2.6, z + 2.6, TILE[1])
    c.box(-1.2, 1.2, t + 7.8, t + 9.0, z - 1.2, z + 1.2, TILE[2])
    c.flame(0.0, t + 2.8, z, "g", 5.4, 40.0, 16.0, pool=0.0)
    k.rig(c, "lamps_beam", 0.0, t + 2.8, z, great=2, sp=-0.36, n=2, len=190.0, seed=2)
    for x, g in ((-13.0, "c"), (-6.0, "a"), (3.4, "g"), (9.4, "c")):
        c.hung(x, z, back(x) - 0.7, 1.2, g, 1.0, 15.0, 3.0)
    c.post_sign(29.0, z + 8.4, "THE JONAH LIGHT -- NO RE-ADMISSION", "z+", 6.4, 2.0, y=y)
    for sx, z0 in ((1.0, 84.0), (-1.0, 97.0)):
        c.crook(sx * 19.6, z0, y, 7.0, "g", 1.0)


# ================================================================== underneath
def _under(k: Key) -> None:
    """What nobody talks about: the smugglers' lamp store under the glass
    floor, the oil cisterns either side of it, the passage to the grotto and
    the stairs out of the cave mouth."""
    c = k.c
    # ---- the lamp store
    door = [(-4.0, 4.0, UNDER, UNDER + 9.4)]
    c.room(STORE, UNDER - 0.3, VAULT + 0.2, (0.26, 0.20, 0.32))
    c.box(STORE[0], STORE[1], UNDER - 2.0, UNDER, STORE[2] - 0.9, STORE[3] + 1.0, STONE_DARK[0], mix=("#8a6a8a", "#7e6080", "#94749a"), cell=5.0,
          studs=True, face="y+")
    vault = ("#8a7a9a", "#7e6e8e", "#9686a6")
    c.wall("x", STORE[2] - 0.5, STORE[2], STORE[0], STORE[1], UNDER, VAULT + 0.4, vault[0], [(-4.0, 4.0, UNDER, VAULT - 0.6)], mix=vault, cell=6.0, face="z+")
    c.wall("x", STORE[3], STORE[3] + 1.0, STORE[0], STORE[1], UNDER, VAULT + 0.4, vault[0], [(PASSAGE[0], PASSAGE[1], UNDER, VAULT - 0.6)], mix=vault, cell=6.0, face="z-")
    c.ceiling(STORE, VAULT, ("#5a4a6a", "#524262", "#625272"), holes=[GLASS_FLOOR])
    # a heap of lamps right under the glass, every colour there is
    x, z = 0.0, -14.0
    rings = (("r", 5.4), ("a", 4.2), ("n", 3.0), ("b", 1.8))
    for i, (g, w) in enumerate(rings):
        y0 = UNDER + i * 1.1
        c.box(x - w, x + w, y0, y0 + 1.1, z - w, z + w, TIMBERS[i % 3], mix=TIMBERS, cell=3.0)
        n = (5, 4, 3, 2)[i]
        for j in range(n):
            u = -w + 0.6 + (2.0 * w - 1.2) * j / n
            for a, b in ((u, -w + 0.6), (w - 0.6, u), (-u, w - 0.6), (-w + 0.6, -u)):
                h = 1.0 + 0.24 * ((i + j) % 3)
                kind = ("box", "cyl", "sph", "teardrop")[(i + j) % 4]
                c.round(kind, x + a, y0 + 1.1, y0 + 1.1 + h, z + b, 0.72, GLOWS[g if j % 2 else "gpcv"[i]][0], material="neon", collide=False)
        c.light(x, y0 + 3.0, z + 7.0, GLOWS[g][1], 1.6, 12.0)
        c.light(x, y0 + 3.0, z - 7.0, GLOWS[g][1], 1.6, 12.0)
    c.lantern(x, UNDER + 4.4, z, 1.4, "v", BRASS)
    c.flame(x, UNDER + 6.0, z, "v", 3.6, 18.0, 11.0)
    k.rig(c, "lamps_twinkle", 0.0, UNDER + 3.0, z, w=6.0, h=5.0, d=6.0, n=26, seed=1)
    for p in k.sides:
        # racks of them: along the walls and in rows between
        for i, (r, face, hues) in enumerate((((7.0, 26.0, -30.6, -29.2), "z+", "gawgpg"), ((11.0, 24.0, -21.2, -19.8), "", "cbncbc"),
                                             ((11.0, 24.0, -11.8, -10.4), "", "rpvrpa"), ((8.0, 26.0, 10.2, 11.6), "z-", "agrgaw"))):
            _rack(k, p, r, UNDER, hues, i)
        p.room((28.0, 32.0, -4.0, 4.0), UNDER - 0.3, UNDER + 9.6, (0.30, 0.22, 0.24))
        p.wall("z", 28.0, 29.0, STORE[2] - 0.9, STORE[3] + 1.0, UNDER, VAULT + 0.4, vault[0], door, mix=vault, cell=6.0, face="x-")
        p.box(28.0, 31.0, UNDER - 2.0, UNDER, -4.0, 4.0, STONE_DARK[1], mix=STONE_DARK, cell=4.0, studs=True, face="y+")
        for v in (-4.6, 4.0):
            p.box(28.9, 31.0, UNDER, UNDER + 9.8, v, v + 0.6, STONE_DARK[2], mix=STONE_DARK, cell=5.0)
        p.box(28.9, 31.0, UNDER + 9.4, UNDER + 9.8, -4.0, 4.0, TIMBERS[1], face="y-")
        p.light(30.0, UNDER + 6.0, 0.0, AMBER, 2.4, 12.0, spill=True)
        for x, z, s in ((8.6, 3.2, 2.6), (11.4, 4.2, 2.2), (25.8, -25.0, 2.4)):
            p.crate(x, z, s, UNDER)
        p.jar(8.6, 3.2, UNDER + 2.6, "g", 1.1)
        p.hung(17.0, 0.0, VAULT, 1.6, "g", 1.2, 18.0, 3.4)
        p.hung(17.0, -15.8, VAULT, 1.6, "p", 1.1, 16.0, 3.0)
        p.hung(17.0, -25.4, VAULT, 1.6, "a", 1.1, 16.0, 3.0)
        p.hung(7.6, -25.4, VAULT, 1.6, "g", 1.0, 15.0, 2.8)
        _cistern(k, p)
    k.rig(c, "lamps_storekeeper", 0.0, UNDER, 6.0, lit=3.0, w=11.0)
    # ---- the passage
    c.room((PASSAGE[0], PASSAGE[1], 13.0, 34.0), UNDER - 0.3, VAULT + 0.2, (0.28, 0.22, 0.30))
    c.box(PASSAGE[0], PASSAGE[1], UNDER - 2.0, UNDER, 13.0, 39.0, CLIFF[1], mix=CLIFF, cell=5.0, studs=True, face="y+")
    for sx in (1.0, -1.0):
        for i in range(6):
            a = 13.0 + i * 3.5
            c.box(sx * (5.0 - 0.35 * ((i * 5) % 3)), sx * 6.4, UNDER - 0.2, VAULT + 0.4, a, a + 3.5, CLIFF[i % 4], mix=CLIFF, cell=5.0, face="x-" if sx > 0 else "x+")
        for z in (17.0, 24.0, 31.0):
            c.box(sx * 3.9, sx * 4.6, UNDER, VAULT, z - 0.35, z + 0.35, TIMBERS[1])
    for z in (17.0, 24.0, 31.0):
        c.box(-4.6, 4.6, VAULT - 0.9, VAULT, z - 0.4, z + 0.4, TIMBERS[0])
        c.hung(0.0, z, VAULT - 0.9, 0.5, "g" if z != 24.0 else "a", 0.9, 14.0, 3.0)
    c.ceiling((PASSAGE[0], PASSAGE[1], 13.0, 34.0), VAULT, CLIFF, t=0.3)
    _den(k)


def _rack(k: Key, p: Put, r: Rect, y: float, hues: str, seed: int) -> None:
    """A rack of stored lanterns: posts, three shelves, and no two the same."""
    x0, x1, z0, z1 = r
    zm = (z0 + z1) / 2.0
    for x in (x0 + 0.2, (x0 + x1) / 2.0, x1 - 0.2):
        p.box(x - 0.2, x + 0.2, y, y + 8.4, z0, z1, TIMBER)
    n = int((x1 - x0) / 1.7)
    for i, v in enumerate((0.5, 3.1, 5.7)):
        p.box(x0, x1, y + v, y + v + 0.3, z0, z1, PLANKS[i % 3], collide=(i == 0))
        for j in range(n):
            u = x0 + 0.9 + (x1 - x0 - 1.8) * j / (n - 1.0)
            if abs(u - (x0 + x1) / 2.0) < 0.5:
                continue
            g = hues[(i * 5 + j * 3 + seed) % len(hues)]
            q = (i * 7 + j * 5 + seed * 3) % 11
            h = 1.0 + 0.12 * (q % 7)
            p.round(("box", "cyl", "teardrop", "sph", "gem", "cyl", "box")[q % 7], u, y + v + 0.3, y + v + 0.3 + h, zm, 0.8 + 0.05 * (q % 4),
                    GLOWS[g][0], material="neon", collide=False)
    p.box(x0 + 0.4, x1 - 0.4, y + 0.85, y + 8.2, zm - 0.3, zm + 0.3, "#000000", alpha=0.0)
    for i, u in enumerate((x0 + (x1 - x0) * 0.25, x0 + (x1 - x0) * 0.75)):
        g = hues[(i * 3 + 1) % len(hues)]
        for s in (-1.6, 1.6):
            if (seed == 0 and s < 0) or (seed == 3 and s > 0):
                continue
            p.light(u, y + 4.6, zm + s, GLOWS[g][1], 2.2, 12.0)
        p.n.halos.append([round(p.sx * u, 2), round(y + 4.4, 2), round(zm, 2), g, 11.0])
    p.n.lamps += 3 * n
    k.rig(p, "lamps_twinkle", (x0 + x1) / 2.0, y + 4.6, zm, w=(x1 - x0) / 2.0, h=4.0, d=0.9, n=16, seed=seed * 7 + 3)


def _cistern(k: Key, p: Put) -> None:
    """An oil cistern: a pool of the best, glowing by its own light, a
    causeway through the middle of it, brass everywhere."""
    x0, x1, z0, z1 = CISTERN
    y = UNDER
    wall = ("#b08a5a", "#a47e50", "#bc9664")
    p.room(CISTERN, y - 2.4, VAULT + 0.2, (0.30, 0.22, 0.20))
    pools = [(38.0, 58.0, -9.0, -3.0), (38.0, 58.0, 3.0, 9.0)]
    for q in carve(grow(CISTERN, 1.0), pools):
        p.box(q[0], q[1], y - 2.0, y, q[2], q[3], STONE_DARK[1], mix=("#a08868", "#94805f", "#ac9474"), cell=5.0, studs=True, face="y+")
    for q in pools:
        p.box(q[0], q[1], y - 3.0, y - 1.6, q[2], q[3], "#6a4a2a", mix=("#6a4a2a", "#5e4024"), cell=6.0, face="y+")
        p.box(q[0], q[1], y - 1.6, y - 0.5, q[2], q[3], "#b8681c", material="glass", alpha=0.62, collide=False)
        for a, b, d, e in ((q[0] - 0.5, q[1] + 0.5, q[2] - 0.5, q[2]), (q[0] - 0.5, q[1] + 0.5, q[3], q[3] + 0.5), (q[0] - 0.5, q[0], q[2], q[3]), (q[1], q[1] + 0.5, q[2], q[3])):
            p.box(a, b, y, y + 0.4, d, e, BRASS, material="metal")
        for u in (42.0, 48.0, 54.0):
            p.light(u, y + 0.4, (q[2] + q[3]) / 2.0, AMBER, 2.8, 12.0)
    _thick(p, CISTERN, y, VAULT + 0.4, wall, 1.0, {"x-": [(-4.0, 4.0, y, y + 9.4)], "x+": [(4.0, 12.0, y, y + 9.4)]}, ())
    p.ceiling(CISTERN, VAULT, ("#7a5a3e", "#6e5036", "#866446"))
    for x in (36.2, 48.0, 59.8):
        for z in (-10.8, 10.8):
            p.box(x - 1.1, x + 1.1, y, VAULT, z - 1.1, z + 1.1, wall[0], mix=wall, cell=4.0)
            p.box(x - 1.4, x + 1.4, y, y + 1.0, z - 1.4, z + 1.4, STONE_DARK[0])
            p.box(x - 1.4, x + 1.4, VAULT - 1.0, VAULT, z - 1.4, z + 1.4, BRASS, material="metal")
            if x != 48.0:
                p.wall_lamp(x, y + 6.4, z + (1.1 if z < 0 else -1.1), "z+" if z < 0 else "z-", "a", 15.0)
    # pipes along the walls, a gauge, wheels to turn
    for v, d in ((8.6, 0.9), (7.2, 0.6)):
        p.box(x0 + 0.2, x1 - 0.2, y + v - d / 2.0, y + v + d / 2.0, z0 + 0.1, z0 + 0.1 + d, COPPER, material="metal", collide=False)
        p.box(x0 + 0.2, x1 - 0.2, y + v - d / 2.0, y + v + d / 2.0, z1 - 0.1 - d, z1 - 0.1, COPPER, material="metal", collide=False)
    for x in (42.0, 54.0):
        p.cyl(x, y, y + 8.2, z0 + 0.6, 0.8, COPPER, material="metal")
        wheel = p.round("cog", x, y + 3.6, y + 5.8, z0 + 1.2, 2.2, RED, depth=0.3, material="metal", collide=False)
        wheel["_face"] = "z+"
    p.board(48.0, y + 6.8, z0 + 0.12, 8.0, 2.4, k.pick(p, "BEST BURNING OIL -- DO NOT PADDLE", "SECOND BEST OIL -- ALSO DO NOT PADDLE"), "z+", "#4a2a14", "#ffcf7a", t=0.16)
    k.rig(p, "lamps_oil", 48.0, y - 0.45, 0.0, w=10.0, d=9.0, seed=int(p.sx + 2))
    p.hung(48.0, 0.0, VAULT, 2.0, "g", 1.4, 20.0, 3.6)
    # ---- beside it, the foot of the cellar stairs, and up
    p.room(LOBBY, y - 0.3, VAULT + 0.2, (0.28, 0.22, 0.26))
    p.room((CELLAR[0], CELLAR[1], CELLAR[2], CELLAR[3]), y - 0.3, L1 - 0.3, (0.30, 0.25, 0.30))
    p.box(65.0, 74.9, y - 2.0, y, 1.1, 14.0, STONE_DARK[1], mix=STONE_DARK, cell=4.0, studs=True, face="y+")
    p.wall("x", 1.0, 2.0, 64.9, 75.0, y, VAULT + 0.4, BRICK[1], mix=BRICK, cell=5.0, face="z+")
    p.wall("z", 64.9, 66.0, 2.0, 14.0, y, VAULT + 0.4, BRICK[1], [(4.0, 12.0, y, y + 9.4)], mix=BRICK, cell=5.0, face="x+")
    p.ceiling(LOBBY, VAULT, TIMBERS)
    p.box(73.94, 75.0, y - 1.0, L1 - 0.1, 2.0, CELLAR[3] + 0.6, BRICK[1], mix=BRICK, cell=6.0, face="x-")
    p.box(65.04, 66.06, y - 1.0, L1 - 0.1, 14.0, CELLAR[3] + 0.6, BRICK[1], mix=BRICK, cell=6.0, face="x+")
    p.box(66.0, 74.0, VAULT, L1 - 1.4, 14.0, 14.12, BRICK[2], face="z+")
    p.ceiling((66.0, 74.0, 14.12, 24.0), L1 - 1.7, TIMBERS, t=0.3)
    p.flight("z", CELLAR[2], CELLAR[3], CELLAR[0], CELLAR[1], UNDER, L1, STONE_DARK)
    for z, yy in ((8.0, y + 6.4), (19.0, -4.6), (28.0, 1.0)):
        p.wall_lamp(74.0, yy, z, "x-", "g", 16.0)
    p.light(70.0, 1.0, 34.0, FLAME, 2.6, 14.0, spill=True)
    for x, z in ((72.6, 4.0), (72.4, 6.6)):
        p.barrel(x, z, y, COPPER, 2.2)


def _den(k: Key) -> None:
    """The smugglers' grotto: a roof of glow-worms, a boat that has come in
    further than boats do, and everything nobody paid duty on."""
    c = k.c
    x0, x1, z0, z1 = DEN
    y = GROTTO
    c.room(DEN, y - 3.4, 1.7, (0.20, 0.26, 0.38))
    steps = (-5.0, 5.0, z0, z0 + 4.6)
    for q in carve((x0 - 0.9, x1 + 0.9, z0 - 0.9, z1 + 0.9), [(steps[0], steps[1], z0 - 0.9, steps[3])]):
        c.box(q[0], q[1], y - 2.0, y, q[2], q[3], SAND[0], mix=("#c8b888", "#bcac7c", "#d2c294"), cell=5.0, studs=True, face="y+")
    c.flight("z", steps[2], steps[3], steps[0], steps[1], UNDER, GROTTO, CLIFF)
    # walls of rough rock, in and out
    gap = [(-5.0, 5.0, UNDER, VAULT - 0.4)]
    c.wall("x", z0 - 1.0, z0 + 0.06, x0 - 1.0, x1 + 1.0, UNDER, 1.8, CLIFF[1], gap, mix=CLIFF, cell=5.0, face="z+")
    c.wall("x", z1 - 0.06, z1 + 1.0, x0 - 1.0, x1 + 1.0, y, 0.2, CLIFF[1], [(MOUTH[0], MOUTH[1], y, 0.2)], mix=CLIFF, cell=5.0, face="z-")
    for sx in (1.0, -1.0):
        c.box(sx * (x1 - 0.06), sx * (x1 + 1.0), y, 1.8, z0, z1, CLIFF[2], mix=CLIFF, cell=5.0, face="x-" if sx > 0 else "x+")
        for i in range(6):
            a = z0 + 0.2 + i * 3.6
            d = (1.6, 0.8, 2.4, 1.2, 2.0, 0.9)[i]
            h = (9.0, 5.0, 7.4, 10.6, 4.0, 8.0)[i]
            c.box(sx * (x1 - d), sx * x1, y, y + h, a, a + 3.6, CLIFF[(i + 1) % 4], mix=CLIFF, cell=4.0)
        for x, z, h, d in ((7.0, 37.0, 3.4, 1.8), (12.4, 42.0, 2.6, 1.5), (6.6, 46.8, 3.8, 1.9), (11.6, 48.6, 2.2, 1.3), (3.0, 41.6, 2.4, 1.4)):
            tip = c.b.add("cone", [sx * x, 1.4 - h / 2.0, z], [d, h, d], CLIFF[int(x) % 4], collide=False, r=[math.pi, 0.0, 0.0])
            tip["_face"] = None
        c.wall_lamp(sx * 13.8, y + 8.0, z0 + 9.0, "x-" if sx > 0 else "x+", "g", 15.0)
        c.jar(sx * 9.0, 54.4, y, "a", 1.4)
        c.crook(sx * 6.4, 40.0, y, 6.7, "c" if sx > 0 else "p", sx * 1.0)
    c.ceiling((x0, x1, z0, 50.0), 1.4, CLIFF, t=0.4)
    c.ceiling((x0, x1, 50.0, z1), -0.2, CLIFF, t=0.4)
    c.box(x0, x1, -0.2, 1.4, 49.88, 50.0, CLIFF[2], face="z-")
    k.rig(c, "lamps_glowworms", 0.0, 1.3, 42.0, w=15.0, d=7.6)
    for x, z in ((-9.0, 38.0), (0.0, 43.0), (9.0, 47.0), (-10.0, 46.0), (10.0, 38.0)):
        c.light(x, -0.4, z, PLANKTON, 1.8, 13.0)
    # the boat, hauled up on rollers, a lamp at her bow; the chart table; the goods
    bx, bz = -9.6, 46.6
    c.box(bx - 1.9, bx + 1.9, y + 0.5, y + 1.1, bz - 5.0, bz + 4.4, "#3f6f9a")
    for s in (-1.0, 1.0):
        c.box(bx + s * 1.9 - 0.2, bx + s * 1.9 + 0.2, y + 1.1, y + 2.5, bz - 5.0, bz + 4.4, "#3f6f9a")
    c.box(bx - 1.7, bx + 1.7, y + 1.1, y + 2.5, bz + 4.0, bz + 4.4, "#376390")
    c.box(bx - 1.2, bx + 1.2, y + 0.8, y + 2.8, bz - 6.2, bz - 5.0, "#376390")
    for v in (-2.4, 1.0):
        c.box(bx - 1.7, bx + 1.7, y + 1.7, y + 2.0, bz + v, bz + v + 0.9, PLANKS[0])
    for v in (-3.4, 2.6):
        c.box(bx - 2.6, bx + 2.6, y, y + 0.5, bz + v - 0.4, bz + v + 0.4, TIMBER)
    c.lantern(bx, y + 2.8, bz - 5.6, 1.0, "r")
    c.flame(bx, y + 3.6, bz - 5.6, "r", 3.0, 14.0, 7.0)
    c.box(8.0, 13.4, y, y + 2.6, 50.0, 52.8, TIMBERS[0])
    c.box(7.7, 13.7, y + 2.6, y + 2.9, 49.7, 53.1, PLANKS[1])
    c.candles(12.6, 51.4, y + 2.9, 3)
    c.board(0.0, y + 9.4, z0 + 0.12, 9.0, 1.6, "ALL GOODS STRICTLY UNDECLARED", "z+", "#20283f", "#ffd98a", t=0.16)
    for x, z, s in ((13.0, 41.6, 2.6), (12.6, 44.4, 2.2), (10.4, 42.2, 2.0)):
        c.crate(x, z, s, y)
    c.crate(13.0, 41.6, 1.8, y + 2.6, TIMBERS[0])
    for x, z in ((-13.0, 38.4), (-12.4, 41.0), (12.8, 47.6)):
        c.barrel(x, z, y)
    k.rig(c, "lamps_smugglers", 10.6, y, 48.0, lit=3.0, spots=[(10.6, y, 48.4, 0.0, "table"), (6.2, y, 51.6, 1.4, "lamp")])
    # ---- up and out
    c.room((MOUTH[0], MOUTH[1], 56.0, 72.0), y - 0.4, L0 - 0.1, (0.28, 0.32, 0.50))
    c.flight("z", 56.0, 72.0, MOUTH[0], MOUTH[1], GROTTO, L0, CLIFF)
    for sx in (1.0, -1.0):
        c.box(sx * 4.7, sx * 6.0, y - 1.0, L0 - 0.02, 56.04, 72.2, CLIFF[1], mix=CLIFF, cell=5.0, face="x-" if sx > 0 else "x+")
        c.wall_lamp(sx * 4.7, y + 8.6, 59.0, "x-" if sx > 0 else "x+", "g", 15.0)
        c.light(sx * 3.0, y + 13.0, 67.0, FLAME, 2.2, 13.0, spill=True)


# ============================================================= lamps and treasure
def _great(k: Key) -> None:
    """The nine Great Lamps: a stand by each, the same everywhere so that it
    is known for what it is, with the lever on it (the glass, and whose
    colour it burns in, are the client's)."""
    c = k.c
    for i, ((x, y, z, name), (dx, dz)) in enumerate(zip(GREAT, STANDS)):
        sx, sz = x + dx, z + dz
        yy = c.top(sx, sz, y + 2.4)
        c.box(sx - 1.0, sx + 1.0, yy, yy + 0.8, sz - 1.0, sz + 1.0, STONE[2])
        c.box(sx - 0.65, sx + 0.65, yy + 0.8, yy + 2.6, sz - 0.65, sz + 0.65, VERDIGRIS, material="metal")
        c.box(sx - 0.9, sx + 0.9, yy + 2.6, yy + 2.9, sz - 0.9, sz + 0.9, BRASS, material="metal")
        c.box(sx - 0.7, sx + 0.7, yy + 2.9, yy + 4.9, sz - 0.7, sz + 0.7, "#ffffff", alpha=0.0)
        k.b.mark("lamp", x, y, z, i=i, name=name)
        k.rig(c, "lamps_great", sx, yy + 2.9, sz, i=i, floor=round(y - yy - 2.9, 2), dx=-dx, dz=-dz)
        c.light(sx, yy + 4.4, sz + 0.4, GLOBE, 2.2, 12.0)


def _treasure(k: Key) -> None:
    isle = k.isle
    for p in k.sides:
        side = "east" if p.sx > 0 else "west"
        for x, y, z, name in ((41.0, L4, -95.6, "the %s lens house" % side), (97.4, L3 + 0.25, -72.6, "the house of the keeper who is afraid of the dark"),
                              (48.0, UNDER, 0.0, "the %s cistern" % side), (37.4, L2, -24.6, "the Pharos's %s terrace" % side),
                              (35.4, L1, -64.2, "the lamp market"), (18.0, UNDER, -16.0, "the smugglers' lamp store"),
                              (78.0, L0, 89.6, "the wreckers' beach"), (92.8, L1 + 0.06, 68.4, "the moth gardens"),
                              (88.4, L1 + 0.06, 36.0, "the oil works"), (21.0, L4, -29.0, "the back of the great hand")):
            isle.dig(p.sx * x, y, z, name)
    isle.dig(0.0, GROTTO, 46.4, "the smugglers' grotto")
    for p in k.sides:
        for x, y, z, what in ((61.0, L1 + 0.06, -4.0, "any"), (54.6, L1, 12.6, "bar"), (71.6, L1 + 0.25, -22.4, "bar"),
                              (96.6, L2 + 0.25, -50.0, "gem"), (74.0, L4, -84.6, "any"), (24.2, L4, -94.6, "gem"),
                              (45.8, L3, -62.4, "bar"), (25.0, L2, 19.6, "any"), (5.0, L5 + 13.0, -22.2, "gem"), (18.0, UNDER, 5.2, "any"),
                              (35.0, UNDER, -11.4, "gem"), (84.0, L1 + 0.06, 41.0, "any"), (71.0, L1 + 0.06, 67.0, "any"),
                              (22.0, POOL_BED, 61.0, "gem"), (45.0, L0, 88.6, "bar")):
            isle.loot(p.sx * x, y, z, what)
    for y, z in ((L4, -62.0), (L4, -46.0), (UNDER, 24.0), (L1, 20.0)):
        isle.loot(0.0, y, z, "any")


WRECK = (58.0, 121.0)                       # where the Prudence strikes (x, z of her middle)


def _wreck(k: Key) -> None:
    """Where the merchantman runs aground, one place on either beach: what
    there is of her to climb on while she lies there (the client draws her),
    a stair of her own crates at her side, and where her cargo comes ashore."""
    b = k.b
    x, z = WRECK
    for p in k.sides:
        side = int(p.sx)
        with b.detached() as parts:
            # (she lies with her bows up and heeled over, so her deck is
            # three strakes across and three steps long)
            deck = [(x0, x1, SEABED, round(5.3 + lean - 0.055 * (z0 + z1) / 2.0, 2), z0, z1)
                    for x0, x1, lean in ((-5.2, -1.8, 0.56), (-1.8, 1.8, 0.0), (1.8, 5.2, -0.56)) for z0, z1 in ((-11.0, -4.0), (-4.0, 3.0), (3.0, 9.0))]
            for x0, x1, y0, y1, z0, z1 in deck + [
                    (-3.4, 3.4, SEABED, 6.6, -15.4, -11.0), (-1.4, 1.4, SEABED, 7.2, -17.4, -15.4), (-5.2, 5.2, SEABED, 9.2, 9.0, 17.0),
                    (-5.2, -4.8, 6.0, 7.9, -8.0, 9.0), (4.8, 5.2, 4.4, 6.6, -11.0, 9.0), (-0.7, 0.7, 5.0, 30.0, -6.9, -5.5),
                    (-0.7, 0.7, 5.0, 32.0, 1.3, 2.7), (-9.2, -5.6, SEABED, 0.6, -15.2, -11.6), (-8.8, -5.6, SEABED, 3.0, -11.5, -7.9)]:
                p.box(x + x0, x + x1, y0, y1, z + z0, z + z1, "#101830", alpha=0.0)
        b.dynamic("hulk_e" if side > 0 else "hulk_w", parts, on=False, group="hulk")
        b.mark("wreck", p.sx * x, SEA_TOP, z, side=side)
        for cx, cz in ((44.0, 97.0), (50.6, 96.0), (57.6, 97.4), (64.6, 98.8), (71.0, 97.2), (77.0, 93.4), (60.8, 86.4), (43.0, 90.0),
                       (84.0, 95.6)):
            b.mark("cargo", p.sx * cx, p.top(cx, cz), cz, side=side)
    b.extra["hulks"] = {"-1": "hulk_w", "1": "hulk_e"}


def _life(k: Key) -> None:
    """Whatever else moves on the key, and round it."""
    c = k.c
    # keepers going their rounds with a can and a ladder: (x, y, z) to walk through and back
    for p in k.sides:
        k.rig(p, "lamps_keeper", 82.0, L1, -14.0, lit=3.0, seed=int(p.sx + 2),
              spots=[(82.0, L1, -14.0, 0.0), (82.0, L1, -28.0, 0.0), (82.0, L2, -36.0, 0.0), (82.0, L2, -50.0, 0.0), (82.0, L3, -58.0, 0.0),
                     (82.0, L3, -62.0, 0.0), (70.0, L3, -62.0, 0.0)])
        k.rig(p, "lamps_cat", 66.0, L1 + 0.06, -2.0, lit=3.0, seed=int(p.sx + 2))
        k.rig(p, "lamps_donkey", 29.0, 0.4, 100.4, lit=2.0, seed=int(p.sx + 2), q=(45.0, 0.4, 100.4))
        k.rig(p, "lamps_flags", 76.6, L3 + 10.4, -71.0, lit=0.0, q=(88.6, L3 + 10.4, -71.0), seed=int(p.sx + 2))
        for x, z, g in ((122.0, 62.0, "r"), (136.0, 88.0, "n"), (34.0, 134.0, "a")):
            k.rig(p, "lamps_buoy", x, SEA_TOP, z, g=g, seed=int(x))
        k.rig(p, "lamps_surf", 58.0, SEA_TOP + 0.06, 107.0, w=100.0)
        k.rig(p, "lamps_surf", 112.6, SEA_TOP + 0.06, 0.0, w=60.0, side=int(p.sx))
        k.rig(p, "lamps_fish", 60.0, SEA_TOP, 132.0, seed=int(p.sx + 2))
        k.rig(p, "lamps_plankton", 45.5, MOAT_TOP, -11.0, w=3.0, d=43.0, seed=int(p.sx + 2))
        k.rig(p, "lamps_plankton", 27.0, 1.1, 66.0, w=9.4, d=8.4, seed=int(p.sx + 6))
        for x, z in ((76.6, -71.0), (88.6, -71.0)):
            p.cyl(x, L3, L3 + 6.8, z, 0.4, TIMBERS[1])
    k.rig(c, "lamps_plankton", 0.0, MOAT_TOP, -51.5, w=41.0, d=3.0, seed=9)
    k.rig(c, "lamps_prudence", 0.0, SEA_TOP, 0.0)
def _ships(k: Key) -> None:
    """The two galleons, lit for the night: lanterns on their masts, the
    sails bright over them, a lamp of the crew's own colour at every corner
    of the pier."""
    for p in k.sides:
        own = k.pick(p, "b", "r")
        for v, y in ((-21.0, 20.4), (7.0, 14.4), (21.0, 17.4)):
            for face, e in (("x-", -0.8), ("x+", 0.8)):
                p.wall_lamp(SHIP_X + e, y, v, face, "g", 20.0)
            # what the sails throw back
            p.light(SHIP_X - 5.0, y + 2.0, v + 5.0, FLAME, 2.6, 17.0)
            p.light(SHIP_X + 5.0, y + 2.0, v + 5.0, FLAME, 2.6, 17.0)
            p.light(SHIP_X, y + 9.0, v + 6.0, FLAME, 2.2, 15.0)
        for e in (-7.6, 7.6):
            p.flame(SHIP_X + e, 14.8, -28.0, "g", 3.0, 16.0, 8.0, pool=0.0)
        p.light(SHIP_X, 10.4, -20.5, FLAME, 3.0, 13.0)
        for z in (-16.6, 16.6):
            p.crook(133.3, z, 1.6, 6.6, own, 1.0)
        for z in (-20.0, 2.0, 24.0):
            p.light(131.0, 5.0, z, GLOWS[own][1], 1.7, 17.0)




def _meta(k: Key) -> None:
    b = k.b
    for x, z, name in ((-SHIP_X, 0.0, "the Scarlet Queen"), (SHIP_X, 0.0, "the Blue Marlin"), (0.0, -14.0, "the Pharos"), (0.0, 64.0, "the cave mouth"),
                       (0.0, WHALE_Z, "the Jonah Light"), (0.0, -97.0, "the Foghorn Chapel"), (0.0, -64.0, "the lamp market"),
                       (-36.0, -62.0, "the teapot"), (36.0, -62.0, "the samovar"), (-93.0, -96.0, "the Barber's Pole"), (93.0, -96.0, "the Bumblebee"),
                       (-91.0, 90.0, "the Leaning Light"), (91.0, 90.0, "the Upside-Down Light"), (-82.0, -48.0, "the western Hundred Steps"),
                       (82.0, -48.0, "the eastern Hundred Steps"), (-41.0, -97.0, "the western lens house"), (41.0, -97.0, "the eastern lens house"),
                       (-66.0, -24.0, "the western Snuffed Wick"), (66.0, -24.0, "the eastern Snuffed Wick"), (-82.0, 36.0, "the western oil works"),
                       (82.0, 36.0, "the eastern oil works"), (-KNOLL_X, 47.0, "the windmill"), (KNOLL_X, 47.0, "the cuckoo"),
                       (-26.0, 66.0, "the Shrimp Light"), (26.0, 66.0, "the Candle Light"), (-58.0, 102.0, "the west reef"), (58.0, 102.0, "the east reef")):
        b.landmark(x, z, name)
    for eye, to in (((-120.0, 16.0, 22.0), (0.0, 16.0, -10.0)), ((120.0, 16.0, 22.0), (0.0, 16.0, -10.0)), ((0.0, 30.0, 148.0), (0.0, 14.0, 0.0)),
                    ((27.0, 9.5, 41.0), (-6.0, 26.0, -18.0)), ((-7.0, 29.0, -76.0), (1.0, 27.0, -20.0)), ((0.0, 15.5, 1.0), (0.0, 6.0, -18.0)),
                    ((13.0, -6.0, 52.0), (-12.0, -9.0, 38.0))):
        b.camera(*eye, *to)
    b.extra.update({
        "twist": "merchantman", "merchantman_every": [27.0, 35.0], "merchantman_for": 40.0, "lamps_for": 30.0, "warn": 6.0,
        "accent": "#ffc24a", "twist_line": "the merchantman is sighted, steering by the lamps",
        # the lamp store and the grotto, and the cisterns with the cellar
        # stairs either side: under the sea's level, and dry
        "dry": [[-33.0, 33.0, -40.0, 13.0, 0.0], [-17.0, 17.0, 13.0, 73.0, 0.0], [31.0, 76.0, -16.0, 42.0, 0.0], [-76.0, -31.0, -16.0, 42.0, 0.0]]})


def build(b: ArenaArea) -> None:
    rng = random.Random(0x1A3B5)
    isle = Isle(b, rng)
    k = Key(isle)
    _sea(k)
    _land(k)
    _cliffs(k)
    _pharos(k)
    _street(k)
    _tavern(k)
    _rows(k)
    _valley(k)
    _chapel(k)
    for p in k.sides:
        _lens_house(k, p)
    _towers(k)
    _works(k)
    _knolls(k)
    _gardens(k)
    _pools(k)
    _beach(k)
    _whale(k)
    _under(k)
    _great(k)
    _treasure(k)
    _wreck(k)
    _life(k)
    galleon(isle, "red", 0.0)
    galleon(isle, "blue", 0.0)
    _ships(k)
    _meta(k)
    k.paint()
