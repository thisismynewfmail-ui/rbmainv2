"""Windwagon Flats -- a railway with sails across a mirror.

A salt flat at nine in the morning, a finger of water lying on it from here
to the horizon, and the whole sky lying in the water.  Dry salt stands up out
of the mirror in isles of six-sided plates, stepped like terraces; the line
goes from isle to isle on low causeways, and every cart on it carries a mast.

Layout (north is -z; x runs west to east, the way the carts go)::

    z -250   SAIL LOFT       CARDON ISLAND: coral rock,       HARP GROVE       THE GRAND SALINE: a hotel      LANDFALL
             WINDWARD YARD   giant cacti, the Coral Hall      the Great        carved from salt, lane b       (lane b ends)
             (lane a)====\\___(lane a goes under the hill)__   Whistle, the     /==down the middle of its===\\====
                                                         \\\\  Bottled Winds  //   lobby, its baths below
    z    0   the FLAG GARDEN     the open mirror, the      X MIRROR STATION X     the lagoon, and THE WINDWAGON:
             (forty countries    dinosaur, salt pyramids   //  (half a globe \\\\   a ship on four wheels, stranded
              that never were)                            //    of glass)     \\\\
             (lane b)====\\___THE ENGINES' REST: a yard of___  SALT VILLAGE:    \\==the DRYING GALLERY, the====/====
             LEEWARD YARD    dead engines painted by          a chapel, the       windmill, THE STAIRCASE:      FAIRWIND
    z +250   the WEIGH HOUSE artists, the Behemoth's boiler   weaver, a market    pools of every colour        (lane a ends)

    y  -14   THE BLUE GALLERIES: an old salt working under the crust -- the Crystal Hall below the station, a whale
             in the west wall, a canal of brine to the east -- up into the island, the engines, the hotel and the mill

The water is y = 0: you walk on the flat under it, ankle deep.  It is a true
mirror (static/js/worlds/rail_rivals/windwagon.js draws the world in it), so
everything here is built to be seen twice.

The twist (``sails``, app/game/worlds/area_rules/rail_rivals/windwagon.py):
the wind blows from one quarter for half a minute or so and then swings.
With its sail set and the wind behind it a cart runs fast, and creeps along
by itself; with the sail set and the wind ahead it is dragged back.  Hold E
by a cart to set or furl its sail -- your own, or theirs.
"""
from __future__ import annotations

import math
import random
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

from ..kit import (ArenaArea, carve, flight, holed_wall, lantern, letters, plate, rect, sign_decal, slab, strip_light,
                   wall_sign)
from . import rails
from .land import densify, lay_graded, world_lane
from .newlines import smooth
from .rails import beside, coal_heap, fillet, lever, mirror

Rect = Tuple[float, float, float, float]

HALF = (400.0, 250.0)
SKY = {"top": "#2a7fe0", "horizon": "#e6f1f8", "sun": [0.60, 0.36, 0.20], "clouds": 0.8, "tint": "#fff0d8"}
AMBIENT = "#c4cfe0"
GROUND = "#f2f0ea"
FOG = 1200.0

# --------------------------------------------------------------- palette
SALT = "#fbf8f0"
CREAM = "#f3eadb"
IVORY = "#efe6d6"
BLUSH = "#f6dcd4"
FROST = "#e6eef5"
ICE = "#cfe2ee"
RIM = "#ffffff"
WHITE = "#fdfcf8"
MARIGOLD = "#f2a62e"          # lane a's kerbs, the Windward line
TEAL = "#18b0a6"              # lane b's, the Leeward line
CORAL = "#ee6a50"
ROSE = "#f08fa8"
CRIMSON = "#c4281c"
AZURE = "#2f6aa8"
SKYBLUE = "#58b4ea"
TURQUOISE = "#2cc4c0"
INK = "#26364a"
TIMBER = "#b98a5c"
TIMBER_PALE = "#d8b487"
TIMBER_DARK = "#7a5236"
THATCH = "#e2b75a"
GOLD = "#e8b23a"
BRASS = "#c8963a"
IRON = "#5a6470"
RUST = "#a8552e"
RUST_DARK = "#7c3c22"
RUST_LIGHT = "#cc7a44"
CACTUS = "#4a9a4e"
CACTUS_DARK = "#357a3e"
GRASS = "#d8c25c"
ROCK = "#b98450"              # the island's coral rock
ROCK_DARK = "#96643c"
ROCK_LIGHT = "#d2a36c"
# the brine pools, from the cold ones by the lake up to the hot ones on top
BRINE = ("#dff4f2", "#8fe0dc", "#3cc4c4", "#f6c6c8", "#f28ea0", "#f07a5a", "#f2a03c", "#d8582e")
# the salt under the crust, from the floor up
DEEP = ("#2a62a8", "#3d80c4", "#66a6dc", "#9cc9ea", "#cfe6f4")
LIT = "#e8fbff"               # daylight through the crust
WARM = "#ffd890"

# ----------------------------------------------------------------- lanes
WAY = [(-372.0, -150.0), (-290.0, -150.0), (-232.0, -192.0), (-140.0, -192.0), (-92.0, -132.0), (-92.0, -70.0),
       (0.0, 0.0), (92.0, 70.0), (92.0, 132.0), (140.0, 192.0), (232.0, 192.0), (290.0, 150.0), (372.0, 150.0)]
LAKE = 1.5                      # the line's height over the water in the middle
END_Y = 4.0                     # where it ends
HOUSE_Y = 9.0                   # the floor of the hotel's lobby and of the drying gallery
PROFILE = [(0.0, 2.0), (0.075, 2.0), (0.14, 4.6), (0.17, 6.0), (0.235, 7.0), (0.30, 4.6), (0.352, 2.5), (0.375, 2.5),
           (0.40, LAKE), (0.60, LAKE), (0.64, 2.6), (0.70, 5.8), (0.758, HOUSE_Y), (0.852, HOUSE_Y), (0.925, END_Y), (1.0, END_Y)]


def _profile(f: float) -> float:
    for (f0, y0), (f1, y1) in zip(PROFILE, PROFILE[1:]):
        if f <= f1:
            return y0 + (y1 - y0) * (0.0 if f1 <= f0 else (f - f0) / (f1 - f0))
    return PROFILE[-1][1]


LANE_A = [(round(x, 4), round(z, 4)) for x, z in densify(fillet(WAY, radius=46.0, step=4.0), 6.0)]
TOTAL = rails.length(LANE_A)


def _heights() -> List[float]:
    out, d = [], 0.0
    for i, (x, z) in enumerate(LANE_A):
        if i:
            d += math.hypot(x - LANE_A[i - 1][0], z - LANE_A[i - 1][1])
        out.append(round(_profile(d / TOTAL), 3))
    return out


YS = _heights()
LANE_B = mirror(LANE_A)
LANES = (LANE_A, LANE_B)
LANE_OF = {"a": LANE_A, "b": LANE_B}
KERB_OF = {"a": MARIGOLD, "b": TEAL}
BED = 7.0                       # half the causeway's width
LEVER_SPOTS = {"a": ((0.27, 1.0), (0.735, -1.0)), "b": ((0.27, -1.0), (0.735, 1.0))}
DEPOTS = (("a", 0.348, -1.0, "CORAL LANDING", 1), ("b", 0.348, 1.0, "RUST LANDING", 1),
          ("a", 0.652, 1.0, "BRINE STEPS", 2), ("b", 0.652, -1.0, "HOTEL STEPS", 2))

# ------------------------------------------------------------ the places
# (each a rectangle x0, x1, z0, z1 and the height of its floor)
LOFT, LOFT_Y = rect(-392.0, -336.0, -240.0, -196.0), 3.0
WEIGH, WEIGH_Y = rect(-392.0, -336.0, 196.0, 240.0), 3.0
HOTEL, HOTEL_Y = rect(150.0, 230.0, -238.0, -150.0), HOUSE_Y
GALLERY, GALLERY_Y = rect(156.0, 226.0, 178.0, 206.0), HOUSE_Y
MILL, MILL_Y = rect(240.0, 270.0, 210.0, 240.0), 13.0
MUSEUM, MUSEUM_Y = rect(-46.0, -14.0, -236.0, -208.0), 6.0
WHISTLE = (0.0, -150.0)         # the Great Whistle's valve
WHISTLE_PAD, WHISTLE_Y = rect(-13.0, 13.0, -168.0, -142.0), 6.0
CHAPEL, CHAPEL_Y = rect(-15.0, 15.0, 200.0, 240.0), 5.0
SHIP = (206.0, 0.0)             # the Windwagon: the middle of its hull
STATION_PLATFORMS = (rect(-20.0, 20.0, -42.0, -26.0), rect(-20.0, 20.0, 26.0, 42.0),
                     rect(31.0, 44.0, -13.0, 13.0), rect(-44.0, -31.0, -13.0, 13.0))


# ============================================================= the crust
S = 12.0                        # a salt plate's side
APO = S * math.sqrt(3.0) / 2.0
DX, DZ = 1.5 * S, 2.0 * APO     # between columns of plates, between plates in one
CX, CZ = S * 3.0 / 16.0, APO / 4.0   # the cells a plate is solid in: eight rows of them, ten, eight or six long
ROWS = ((-4, 3), (-3, 4), (-2, 4), (-1, 5), (0, 5), (1, 4), (2, 4), (3, 3))
Plate = Tuple[int, int]


class Line:
    """The two tracks, and how far anything is from them (asked a great many
    times: the segments are filed by where they are)."""

    CELL = 24.0

    def __init__(self):
        self.grid: Dict[Tuple[int, int], List[Tuple[float, ...]]] = {}
        for path in LANES:
            for i in range(len(path) - 1):
                (ax, az), (bx, bz) = path[i], path[i + 1]
                seg = (ax, az, bx, bz, YS[i], YS[i + 1])
                for cx in range(int(min(ax, bx) // self.CELL) - 2, int(max(ax, bx) // self.CELL) + 3):
                    for cz in range(int(min(az, bz) // self.CELL) - 2, int(max(az, bz) // self.CELL) + 3):
                        self.grid.setdefault((cx, cz), []).append(seg)

    def _segs(self, x: float, z: float):
        return self.grid.get((int(x // self.CELL), int(z // self.CELL)), ())

    def near(self, x: float, z: float) -> Tuple[float, float]:
        """(distance from the nearest line, its height there); far off, a
        big number."""
        best, y = 999.0, 0.0
        for ax, az, bx, bz, y0, y1 in self._segs(x, z):
            dx, dz = bx - ax, bz - az
            seg = dx * dx + dz * dz
            f = max(0.0, min(1.0, ((x - ax) * dx + (z - az) * dz) / seg)) if seg > 0 else 0.0
            d = math.hypot(ax + dx * f - x, az + dz * f - z)
            if d < best:
                best, y = d, y0 + (y1 - y0) * f
        return best, y

    def low(self, x: float, z: float, r: float) -> Optional[float]:
        """The lowest a line runs within ``r`` of (x, z), or None if none
        comes that near."""
        out = None
        for ax, az, bx, bz, y0, y1 in self._segs(x, z):
            for k in range(5):
                f = k / 4.0
                if math.hypot(ax + (bx - ax) * f - x, az + (bz - az) * f - z) <= r:
                    y = y0 + (y1 - y0) * f
                    out = y if out is None else min(out, y)
        return out


LINE = Line()


def _hash(a: float, b: float) -> float:
    v = math.sin(a * 127.1 + b * 311.7) * 43758.5453
    return v - math.floor(v)


def centre(q: int, r: int) -> Tuple[float, float]:
    return q * DX, (r + (q & 1) * 0.5) * DZ


def beside_plates(q: int, r: int) -> Tuple[Plate, ...]:
    """The six plates round one: north, south, then the four at the slants."""
    k = q & 1
    return ((q, r - 1), (q, r + 1), (q - 1, r - 1 + k), (q - 1, r + k), (q + 1, r - 1 + k), (q + 1, r + k))


def plate_at(x: float, z: float) -> Plate:
    """The plate of the crust (x, z) is on."""
    best, bd = (0, 0), 1e9
    q0 = int(round(x / DX))
    for q in (q0 - 1, q0, q0 + 1):
        r = int(round(z / DZ - (q & 1) * 0.5))
        cx, cz = centre(q, r)
        d = max(abs(z - cz), abs(z - cz) * 0.5 + abs(x - cx) * 0.8660254)
        if d < bd:
            best, bd = (q, r), d
    return best


def isle(x: float, z: float, cx: float, cz: float, rx: float, rz: float, shore: float = 0.35) -> float:
    """0 out on the water .. 1 well up on a dry isle (its outline a rounded
    rectangle)."""
    d = ((abs(x - cx) / rx) ** 3 + (abs(z - cz) / rz) ** 3) ** (1.0 / 3.0)
    return smooth((1.0 - d) / shore) if d < 1.0 else 0.0


# a family of plates: what a step between two of them may be, the colours of
# their blocks, the ridge round them
FAMILY: Dict[str, Tuple[float, Tuple[str, ...], str]] = {
    "salt": (1.5, (SALT, "#f5efe3", CREAM, FROST, BLUSH, SALT), RIM),
    "frost": (1.5, (FROST, "#eef4f9", ICE, SALT, "#dfe9f4"), RIM),
    "cream": (1.5, ("#faf0dc", "#f3e4c8", SALT, "#f7ead6", "#efdcc2"), "#fff9ea"),
    "rust": (1.5, ("#f1dfcd", "#e8c9ae", "#f5e8da", "#e2bb9c", "#eed3bc"), "#d49a72"),
    "coral": (4.6, (ROCK, ROCK_LIGHT, "#c08f5a", ROCK_DARK, "#b07a48", "#c9a24e", "#d4a878", "#a9763e"), "#e8c48c"),
    "pool": (1.8, ("#f6e6d2", SALT, "#f1dcc4", BLUSH), "#fffaf0"),
}


FACES = {"salt": ("ww_salt1", "ww_salt2", "ww_salt1", "ww_salt3"), "coral": ("ww_fossil1", "ww_rock", "ww_rock", "ww_fossil2", "ww_rock"),
         "rust": ("ww_stain", "ww_salt2"), "pool": ("ww_salt1",)}


def _rise(x: float, z: float) -> Tuple[float, str]:
    """How high the salt stands at (x, z) before anything is built on it (0
    is the water), and what kind it is."""
    n = 0.8 * math.sin(x / 31.0 + z / 47.0) + 0.7 * math.sin(z / 23.0 - x / 53.0 + 1.1)
    best, kind = 0.0, "salt"

    def put(h: float, k: str) -> None:
        nonlocal best, kind
        if h > best:
            best, kind = h, k
    # the yards at the west end
    put(isle(x, z, -356.0, -186.0, 64.0, 80.0) * (2.4 + 0.5 * n + 4.0 * smooth((-z - 214.0) / 40.0)), "salt")
    put(isle(x, z, -356.0, 186.0, 64.0, 80.0) * (2.4 + 0.5 * n + 4.0 * smooth((z - 214.0) / 40.0)), "salt")
    # Cardon Island: a hill of coral from when all this was a sea
    top = 26.5 - 0.010 * (x + 182.0) ** 2 * 0.35 + 1.6 * math.sin(x / 17.0) + 1.2 * math.sin(z / 13.0 + 1.0)
    put(isle(x, z, -182.0, -170.0, 92.0, 92.0, 0.75) * max(3.0, top), "coral")
    # the engines' graveyard, the harp grove, the village
    put(isle(x, z, -186.0, 186.0, 90.0, 82.0) * (6.2 + 0.6 * n), "rust")
    put(isle(x, z, 0.0, -182.0, 74.0, 84.0) * (6.2 + n + 3.0 * smooth((-z - 200.0) / 50.0)), "frost")
    put(isle(x, z, 0.0, 182.0, 76.0, 86.0) * (4.6 + n + 2.0 * smooth((z - 220.0) / 30.0)), "cream")
    # the hotel's grounds; the Staircase, pool above pool from the lake up to the mill
    put(isle(x, z, 192.0, -192.0, 92.0, 88.0) * (8.6 + 0.4 * n), "salt")
    put(isle(x, z, 192.0, 190.0, 92.0, 92.0, 0.2) * (1.2 + 7.4 * smooth((z - 106.0) / 70.0) + 11.0 * smooth((z - 200.0) / 46.0)
                                                    + 0.4 * n), "pool")
    # the far ends
    put(isle(x, z, 352.0, -170.0, 66.0, 78.0) * (4.2 + 0.7 * n + 3.0 * smooth((-z - 206.0) / 40.0)), "salt")
    put(isle(x, z, 352.0, 170.0, 66.0, 78.0) * (4.2 + 0.7 * n + 3.0 * smooth((z - 206.0) / 40.0)), "salt")
    # islets in the water: the flag garden, the dinosaur's, the ship's
    put(isle(x, z, -322.0, 0.0, 46.0, 40.0, 0.8) * 4.4, "cream")
    put(isle(x, z, -176.0, 14.0, 30.0, 24.0, 0.8) * 1.4, "salt")
    put(isle(x, z, 206.0, 0.0, 72.0, 40.0, 0.5) * 1.3, "salt")
    return best, kind


KEEP: List[Rect] = []                      # where something is built: no clutter there
PADS: List[Tuple[Rect, float]] = []        # rectangles the plates under and round them make way for, and how high
WELLS: List[Rect] = []                     # holes in the water, down to the galleries
RIGS: Dict[str, list] = {}


class Crust:
    """The salt crust: six-sided plates on one lattice, each at a height of
    its own (steps of a half), drawn as prisms with a ridge round them and
    solid as rows of boxes underneath the picture."""

    def __init__(self):
        self.clear()

    def clear(self) -> None:
        self.h: Dict[Plate, float] = {}
        self.kind: Dict[Plate, str] = {}
        self.pinned: Dict[Plate, float] = {}
        self.under: Dict[Plate, float] = {}      # a plate held up in the air: its underside
        self.pool: Dict[Plate, str] = {}
        self.look: Dict[Plate, Tuple[str, str]] = {}
        self.roof: Dict[Plate, Tuple[float, float]] = {}

    # ------------------------------------------------------------ shaping
    def lay(self) -> None:
        for q in range(-23, 24):
            for r in range(-13, 14):
                x, z = centre(q, r)
                if abs(x) > 416.0 or abs(z) > 264.0:
                    continue
                h, kind = _rise(x, z)
                if h < 0.35:
                    continue
                key = (q, r)
                self.kind[key] = kind
                h += (_hash(q, r) - 0.5) * (1.0 if kind != "coral" else 2.2)
                d, y = LINE.near(x, z)
                if d < 60.0 and kind != "coral":
                    k = smooth((d - 20.0) / 40.0)
                    h = (y - 0.6) * (1.0 - k) + h * k
                self.h[key] = max(0.5, h)
                low = LINE.low(x, z, BED + S + 1.0)
                if low is not None:
                    self.pinned[key] = max(0.5, math.floor((low - 0.3) * 2.0) / 2.0)
        for key in list(self.h):
            x, z = centre(*key)
            for area, y in PADS:
                if area[0] - 10.0 < x < area[1] + 10.0 and area[2] - 9.0 < z < area[3] + 9.0:
                    self.pinned[key] = min(self.pinned.get(key, 1e9), y)
        self.settle()

    def _spread(self) -> None:
        """Where something built stands high over the water's edge, a plate
        or two more of shore in front of it, lower and lower."""
        for _ in range(2):
            for key in sorted(self.h):
                h = self.h[key]
                if h < 3.2:
                    continue
                for n in beside_plates(*key):
                    x, z = centre(*n)
                    if n in self.h or abs(x) > 410.0 or abs(z) > 256.0 or LINE.near(x, z)[0] < 24.0:
                        continue
                    self.h[n] = max(0.5, h - 2.4 + 0.6 * _hash(n[0], n[1]))
                    self.kind[n] = self.kind[key]

    def settle(self) -> None:
        """Bring the plates to within a step of one another, whatever is
        pinned (under the line, round a building) staying where it is."""
        for key, y in self.pinned.items():
            self.h[key] = y
        self._spread()
        free = [k for k in sorted(self.h) if k not in self.pinned]
        for _ in range(80):
            moved = 0.0
            for key in free:
                step = FAMILY[self.kind[key]][0]
                lo, hi = -1e9, 1e9
                for n in beside_plates(*key):
                    other = self.h.get(n)
                    if other is None:
                        x, z = centre(*n)
                        if abs(x) > 410.0 or abs(z) > 256.0:
                            continue                     # (nobody walks in from out there)
                        s = max(step, 2.0)
                    else:
                        s = step if self.kind[n] == self.kind[key] else max(1.7, min(step, FAMILY[self.kind[n]][0]))
                    lo, hi = max(lo, (other or 0.0) - s), min(hi, (other or 0.0) + s)
                h = self.h[key]
                want = (lo + hi) / 2.0 if lo > hi else min(hi, max(lo, h))
                moved = max(moved, abs(want - h))
                self.h[key] = want
            if moved < 0.02:
                break
        for key in free:
            self.h[key] = max(0.5, round(self.h[key] * 2.0) / 2.0)

    def set(self, q: int, r: int, h: float, kind: str = "") -> None:
        self.h[(q, r)] = h
        if kind or (q, r) not in self.kind:
            self.kind[(q, r)] = kind or "salt"

    def top(self, x: float, z: float) -> float:
        return self.h.get(plate_at(x, z), 0.0)

    def colours(self, key: Plate) -> Tuple[str, str]:
        if key in self.look:
            return self.look[key]
        _step, bodies, rim = FAMILY[self.kind[key]]
        return bodies[int(_hash(key[0] * 3 + 1, key[1] * 5 + 2) * len(bodies) * 0.999)], rim

    def face(self, key: Plate) -> str:
        """What is printed on a plate: cracks, crystals, a rake's furrows;
        fossils on the island, rust round the engines."""
        faces = FACES.get(self.kind[key], FACES["salt"])
        return faces[int(_hash(key[0] * 7 + 3, key[1] * 11 + 5) * len(faces) * 0.999)]

    # ------------------------------------------------------------ building
    def build(self, b: ArenaArea) -> None:
        for key, h in self.h.items():
            x, z = centre(*key)
            body, rim = self.colours(key)
            part = b.add("ww_hex", [x, h / 2.0, z], [2.0 * S, h, DZ], body, studs=True, collide=False,
                         decal=self.face(key))
            part["dw"] = 1                       # (printed over the whole plate)
            water = self.pool.get(key)
            if water:
                b.add("ww_rim", [x, h + 0.34, z], [2.0 * S, 0.7, DZ], rim, collide=False)
                b.add("ww_hex", [x, h + 0.2, z], [1.82 * S, 0.4, DZ * 0.91], water, collide=False, material="glass", alpha=0.86)
            else:
                b.add("ww_rim", [x, h + 0.08, z], [2.0 * S, 0.26, DZ], rim, collide=False)
        for key, (y0, y1) in self.roof.items():
            x, z = centre(*key)
            body, rim = self.colours(key)
            b.add("ww_hex", [x, (y0 + y1) / 2.0, z], [2.0 * S, y1 - y0, DZ], body, studs=True, collide=False,
                  decal=self.face(key))["dw"] = 1
            b.add("ww_rim", [x, y1 + 0.08, z], [2.0 * S, 0.26, DZ], rim, collide=False)
        self._solid(b, {k: (0.0, h) for k, h in self.h.items()})
        self._solid(b, self.roof)

    @staticmethod
    def _solid(b: ArenaArea, spans: Dict[Plate, Tuple[float, float]]) -> None:
        cells: Dict[Tuple[int, int], Tuple[float, float]] = {}
        for (q, r), span in spans.items():
            i0, j0 = q * 8, r * 8 + (q & 1) * 4
            for k, half in ROWS:
                for i in range(i0 - half, i0 + half):
                    cells[(i, j0 + k)] = span
        merge(b, cells)


def merge(b: ArenaArea, cells: Dict[Tuple[int, int], Tuple[float, float]], colour: str = SALT) -> int:
    """Rows of cells of one height as few boxes as they will go into:
    solid, and never drawn (what is drawn is the plates)."""
    done = set()
    count = 0
    for key in sorted(cells):
        if key in done:
            continue
        i, j = key
        span = cells[key]
        i1 = i
        while (i1 + 1, j) not in done and cells.get((i1 + 1, j)) == span:
            i1 += 1
        j1 = j
        while all((k, j1 + 1) not in done and cells.get((k, j1 + 1)) == span for k in range(i, i1 + 1)):
            j1 += 1
        for jj in range(j, j1 + 1):
            for ii in range(i, i1 + 1):
                done.add((ii, jj))
        x0, x1, z0, z1 = i * CX, (i1 + 1) * CX, j * CZ, (j1 + 1) * CZ
        b.box([(x0 + x1) / 2.0, (span[0] + span[1]) / 2.0, (z0 + z1) / 2.0], [x1 - x0, span[1] - span[0], z1 - z0],
              colour, alpha=0.0)
        count += 1
    return count


CRUST = Crust()


def ground_at(x: float, z: float) -> float:
    """The height of whatever is underfoot at (x, z): the causeway, a plate
    of the crust, or the water."""
    d, y = LINE.near(x, z)
    if d <= BED:
        return math.floor((y - 0.06) * 4.0) / 4.0
    return CRUST.top(x, z)


# ============================================================= building bits
def bx(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, colour: str, **kw):
    """A box by where its faces are."""
    return b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0], [abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)], colour, **kw)


def beam(b: ArenaArea, p: Sequence[float], q: Sequence[float], w: float, h: float, colour: str, **kw) -> None:
    """A box laid from point ``p`` to point ``q``: drawn, never solid."""
    dx, dy, dz = q[0] - p[0], q[1] - p[1], q[2] - p[2]
    run = math.hypot(dx, dz)
    b.box([(p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0, (p[2] + q[2]) / 2.0], [w, h, math.hypot(run, dy)], colour,
          r=[-math.atan2(dy, run), math.atan2(dx, dz), 0.0], collide=False, **kw)


def note(kind: str, *row: Any) -> None:
    """Something for the client to move: gathered here, handed over at the
    end (_rigs)."""
    RIGS.setdefault(kind, []).append(row if len(row) != 1 else row[0])


def keep(x0: float, x1: float, z0: float, z1: float) -> None:
    KEEP.append(rect(x0, x1, z0, z1))


def free(x: float, z: float, pad: float = 3.0, line: float = 12.0) -> bool:
    """Is there nothing built at (x, z), and no track beside it?"""
    return LINE.near(x, z)[0] >= line and not any(
        k[0] - pad < x < k[1] + pad and k[2] - pad < z < k[3] + pad for k in KEEP)


# the courses salt is laid in: cut from the flat in blocks, a year of mud in
# every seam
COURSES = (SALT, CREAM, "#f8f3ea", BLUSH, FROST, SALT, IVORY)


def strata(b: ArenaArea, axis: str, at: float, t: float, lo: float, hi: float, y0: float, y1: float,
           holes: Sequence[Tuple[float, float, float, float]] = (), band: float = 2.6, colours: Sequence[str] = COURSES,
           relief: float = 0.24, phase: int = 0, **kw) -> None:
    """A wall of salt blocks along ``axis`` ("x" stands at z = ``at``), laid
    in courses of ``band``, every other course a hand proud; ``holes`` are
    (start, end, sill, lintel)."""
    cuts = {y0, y1}
    y = y0
    while y < y1 - 1e-6:
        cuts.add(round(min(y1, y), 4))
        y += band
    for a, c, sill, top in holes:
        for v in (sill, top):
            if y0 < v < y1:
                cuts.add(v)
    ys = sorted(cuts)
    for ya, yb in zip(ys, ys[1:]):
        if yb - ya < 1e-4:
            continue
        k = int(((ya + yb) / 2.0 - y0) / band)
        thick = t + (relief if (k + phase) % 2 else 0.0)
        colour = colours[(k + phase) % len(colours)]
        cursor = lo
        spans = sorted((max(lo, a), min(hi, c)) for a, c, sill, top in holes if sill < (ya + yb) / 2.0 < top)
        for a, c in spans + [(hi, hi)]:
            if a - cursor > 1e-4:
                if axis == "x":
                    bx(b, cursor, a, ya, yb, at - thick / 2.0, at + thick / 2.0, colour, **kw)
                else:
                    bx(b, at - thick / 2.0, at + thick / 2.0, ya, yb, cursor, a, colour, **kw)
            cursor = max(cursor, c)


def pane(b: ArenaArea, axis: str, at: float, a: float, c: float, y0: float, y1: float, colour: str = "#bfe6f2",
         alpha: float = 0.4, t: float = 0.3) -> None:
    """Glass in a window, solid."""
    if axis == "x":
        bx(b, a, c, y0, y1, at - t / 2.0, at + t / 2.0, colour, material="glass", alpha=alpha)
    else:
        bx(b, at - t / 2.0, at + t / 2.0, y0, y1, a, c, colour, material="glass", alpha=alpha)


def salt_house(b: ArenaArea, area: Rect, y0: float, h: float, *, t: float = 2.0, floor: str = CREAM, accent: str = TEAL,
               doors: Optional[Dict[str, Sequence[Tuple[float, float, float]]]] = None,
               windows: Optional[Dict[str, Sequence[Tuple[float, float, float, float]]]] = None,
               colours: Sequence[str] = COURSES, roof: str = IVORY, ceiling: bool = True, phase: int = 0,
               lights: str = WARM, shutters: bool = True, parapet: float = 0.0, glass: str = "#bfe6f2",
               band: float = 2.6, roof_holes: Sequence[Rect] = ()) -> None:
    """A house of salt blocks: floor, four walls in courses, glazed windows
    with painted sills and shutters, door frames, a flat roof with a cornice
    (and a parapet to crouch behind).  ``doors`` are {side: [(start, end,
    head)]}, ``windows`` {side: [(start, end, sill, lintel)]}, heights
    absolute."""
    x0, x1, z0, z1 = area
    y1 = y0 + h
    doors, windows = doors or {}, windows or {}
    slab(b, rect(x0 + t, x1 - t, z0 + t, z1 - t), y0 + 0.4, 0.4, floor, studs=True)
    for side in ("x-", "x+", "z-", "z+"):
        axis = "z" if side[0] == "x" else "x"
        out = -1.0 if side[1] == "-" else 1.0
        face = {"x-": x0, "x+": x1, "z-": z0, "z+": z1}[side]
        at = face - out * t / 2.0
        lo, hi = (z0, z1) if axis == "z" else (x0 + t, x1 - t)
        holes = [(a, c, y0 - 1.0, head) for a, c, head in doors.get(side, ())] + list(windows.get(side, ()))
        strata(b, axis, at, t, lo, hi, y0, y1, holes, colours=colours, phase=phase, band=band)
        for a, c, head in doors.get(side, ()):
            # the threshold, a painted frame proud of the wall both ways
            if axis == "z":
                slab(b, rect(at - t / 2.0, at + t / 2.0, a, c), y0 + 0.4, 0.4, accent)
            else:
                slab(b, rect(a, c, at - t / 2.0, at + t / 2.0), y0 + 0.4, 0.4, accent)
            _frame(b, axis, at, t + 0.8, a, c, y0, head, accent)
        for a, c, sill, top in windows.get(side, ()):
            pane(b, axis, at, a, c, sill, top, glass)
            _sill(b, axis, face, out, a, c, sill, top, accent, shutters)
    if ceiling:
        pieces = carve(rect(x0 - 0.8, x1 + 0.8, z0 - 0.8, z1 + 0.8), list(roof_holes)) if roof_holes else \
            [rect(x0 - 0.8, x1 + 0.8, z0 - 0.8, z1 + 0.8)]
        plate(b, pieces, y1 + 1.0, 1.0, roof, studs=True)
        if parapet > 0:
            for side, at, axis in (("x-", x0, "z"), ("x+", x1, "z"), ("z-", z0, "x"), ("z+", z1, "x")):
                lo, hi = (z0 - 0.8, z1 + 0.8) if axis == "z" else (x0 + 0.4, x1 - 0.4)
                n = max(1, int((hi - lo) / 6.0))
                for k in range(n):
                    a, c = lo + (hi - lo) * k / n, lo + (hi - lo) * (k + 1) / n
                    top = y1 + 1.0 + (parapet if k % 2 == 0 else parapet * 0.6)
                    if axis == "z":
                        bx(b, at - 0.4, at + 0.4, y1 + 1.0, top, a, c, colours[k % 2])
                    else:
                        bx(b, a, c, y1 + 1.0, top, at - 0.4, at + 0.4, colours[k % 2])
        if lights:
            along = (x1 - x0) >= (z1 - z0)
            strip_light(b, (x0 + x1) / 2.0, (z0 + z1) / 2.0, y1, (x1 - x0 if along else z1 - z0) - 2 * t - 6.0,
                        "x" if along else "z", lights)


def _frame(b: ArenaArea, axis: str, at: float, t: float, a: float, c: float, y0: float, head: float, colour: str) -> None:
    """Jambs and a lintel round a doorway, set in the opening's edges and
    standing proud of the wall."""
    w, e = 0.7, 0.07            # (a hair into the opening, over the ends of the courses)
    if axis == "z":
        bx(b, at - t / 2.0, at + t / 2.0, y0 + 0.4, head, a - w, a + e, colour)
        bx(b, at - t / 2.0, at + t / 2.0, y0 + 0.4, head, c - e, c + w, colour)
        bx(b, at - t / 2.0 - 0.1, at + t / 2.0 + 0.1, head - e, head + 0.9, a - w - 0.4, c + w + 0.4, colour)
    else:
        bx(b, a - w, a + e, y0 + 0.4, head, at - t / 2.0, at + t / 2.0, colour)
        bx(b, c - e, c + w, y0 + 0.4, head, at - t / 2.0, at + t / 2.0, colour)
        bx(b, a - w - 0.4, c + w + 0.4, head - e, head + 0.9, at - t / 2.0 - 0.1, at + t / 2.0 + 0.1, colour)


def _sill(b: ArenaArea, axis: str, face: float, out: float, a: float, c: float, sill: float, top: float, colour: str,
          shutters: bool) -> None:
    """A window's sill, its lintel and (if it has them) shutters thrown open
    against the wall."""
    def put(u0: float, u1: float, y0: float, y1: float, d0: float, d1: float, col: str) -> None:
        w0, w1 = sorted((face + out * d0, face + out * d1))
        if axis == "z":
            bx(b, w0, w1, y0, y1, u0, u1, col)
        else:
            bx(b, u0, u1, y0, y1, w0, w1, col)
    put(a - 0.5, c + 0.5, sill - 0.5, sill + 0.07, -0.2, 0.9, colour)
    put(a - 0.5, c + 0.5, top - 0.07, top + 0.5, -0.2, 0.7, colour)
    if shutters:
        w = min(2.0, (c - a) * 0.42)
        for u0, u1 in ((a - w - 0.1, a - 0.1), (c + 0.1, c + w + 0.1)):
            put(u0, u1, sill, top, 0.12, 0.5, colour)
            for k in range(3):
                y = sill + (top - sill) * (k + 0.5) / 3.0
                put(u0 + 0.25, u1 - 0.25, y - 0.3, y + 0.3, 0.5, 0.62, WHITE)


def awning(b: ArenaArea, x0: float, x1: float, z0: float, z1: float, y: float, colours: Sequence[str], along: str = "x",
           stripe: float = 3.0, sag: float = 0.0) -> None:
    """A striped canvas roof, solid: strips across ``along``."""
    lo, hi = (x0, x1) if along == "x" else (z0, z1)
    n = max(2, int(round((hi - lo) / stripe)))
    for k in range(n):
        a, c = lo + (hi - lo) * k / n, lo + (hi - lo) * (k + 1) / n
        lift = 0.0 if k % 2 else 0.12
        if along == "x":
            bx(b, a, c, y + lift - 0.4, y + lift, z0, z1, colours[k % len(colours)])
        else:
            bx(b, x0, x1, y + lift - 0.4, y + lift, a, c, colours[k % len(colours)])


def quay(b: ArenaArea, area: Rect, base: float, top: float, stone: str, edge: str) -> None:
    """A platform of salt blocks: a course proud at its foot, coping stones
    round the edge, a painted line."""
    x0, x1, z0, z1 = area
    bx(b, x0, x1, 0.0, top - 0.5, z0, z1, IVORY)
    bx(b, x0 - 0.3, x1 + 0.3, top - 0.5, top, z0 - 0.3, z1 + 0.3, stone, studs=True)
    for zz in (z0 + 0.5, z1 - 0.5):
        b.box([(x0 + x1) / 2.0, top + 0.02, zz], [x1 - x0 - 1.4, 0.04, 0.5], edge, collide=False)
    for xx in (x0 + 0.5, x1 - 0.5):
        b.box([xx, top + 0.02, (z0 + z1) / 2.0], [0.5, 0.04, z1 - z0 - 2.0], edge, collide=False)


def steps(b: ArenaArea, axis: str, near: float, far: float, lo: float, hi: float, y0: float, y1: float, colour: str = SALT,
          rise: float = 1.5, fill: float = 0.0, **kw) -> None:
    """A flight of salt steps from ``near`` (at y0) to ``far`` (at y1), solid
    down to ``fill``."""
    flight(b, axis, near, far, lo, hi, y0, y1, colour, fill=fill, rise=rise, **kw)


def board(b: ArenaArea, x: float, y: float, z: float, w: float, h: float, text: str, facing: str, back: str = WHITE,
          ink: str = INK) -> None:
    """A painted board, flat on a wall or a post."""
    wall_sign(b, x, y, z, w, h, sign_decal(text, back, ink, w / h), facing, back)


def signpost(b: ArenaArea, x: float, z: float, text: str, facing: str, w: float = 7.0, h: float = 2.6, y: Optional[float] = None,
             back: str = WHITE, ink: str = INK, post: float = 3.6) -> None:
    """A board on two legs."""
    y = ground_at(x, z) if y is None else y
    for k in (-1, 1):
        dx, dz = (k * (w / 2.0 - 0.6), 0.0) if facing[0] == "z" else (0.0, k * (w / 2.0 - 0.6))
        b.box([x + dx, y + post / 2.0, z + dz], [0.5, post, 0.5], TIMBER_DARK)
    board(b, x, y + post + h / 2.0, z, w, h, text, facing, back, ink)


def painted(b: ArenaArea, x: float, y: float, z: float, w: float, h: float, decal: str, facing: str, colour: str = WHITE,
            depth: float = 0.3) -> None:
    """A picture (one of the script's own painters) on a wall."""
    turn = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}[facing]
    b.box([x, y, z], [w, h, depth], colour, r=[0.0, turn, 0.0], decal=decal)


def barrel(b: ArenaArea, x: float, y: float, z: float, colour: str = TIMBER, h: float = 3.0, w: float = 2.4) -> None:
    b.cyl([x, y + h / 2.0, z], [w, h, w], colour)
    for k in (0.18, 0.82):
        b.cyl([x, y + h * k, z], [w + 0.14, 0.26, w + 0.14], IRON, collide=False, material="metal")


def sack(b: ArenaArea, x: float, y: float, z: float, colour: str = "#efe2c8", s: float = 1.0) -> None:
    """A sack of salt, tied at the neck."""
    b.box([x, y + 0.9 * s, z], [2.0 * s, 1.8 * s, 1.5 * s], colour)
    b.box([x, y + 1.95 * s, z], [0.8 * s, 0.4 * s, 0.7 * s], colour, collide=False)


def salt_cone(b: ArenaArea, x: float, z: float, w: float, h: float, y: float = 0.0, colour: str = WHITE) -> None:
    """A pile of raked salt: a cone, solid the way a pile is (three blocks,
    each smaller, inside it)."""
    b.cone([x, y + h / 2.0, z], [w, h, w], colour, collide=False)
    for k in range(3):
        f = 1.0 - (k + 0.72) / 3.4
        s = w * f * 0.72
        b.box([x, y + h * (k + 0.5) / 3.3, z], [s, h / 3.3, s], colour, alpha=0.0)


# ============================================================ the causeways
def _runs(path, ys):
    """The line in straight pieces of one grade: (start, end, heading)."""
    out = []
    for i in range(len(path) - 1):
        (x0, z0), (x1, z1) = path[i], path[i + 1]
        seg = math.hypot(x1 - x0, z1 - z0)
        yaw, grade = math.atan2(x1 - x0, z1 - z0), (ys[i + 1] - ys[i]) / seg
        if out and abs(out[-1][2] - yaw) < 1e-5 and abs(out[-1][3] - grade) < 1e-5:
            out[-1][1] = (x1, ys[i + 1], z1)
            continue
        out.append([(x0, ys[i], z0), (x1, ys[i + 1], z1), yaw, grade])
    return out


# where the line runs over a floor somebody else has built
INDOORS = (rect(148.0, 232.0, -240.0, -148.0), rect(154.0, 228.0, 176.0, 208.0))


def _indoors(x: float, z: float) -> bool:
    return any(r[0] < x < r[1] and r[2] < z < r[3] for r in INDOORS)


def _causeway(b: ArenaArea, lane: str, path) -> None:
    """The line's bed: a bank of salt blocks from the water up to the rails
    with a kerb down each side in the lane's own colour, following every
    curve; solid as rows of boxes under the picture."""
    accent = KERB_OF[lane]
    for k, (p, q, yaw, grade) in enumerate(_runs(path, YS)):
        run = math.hypot(q[0] - p[0], q[2] - p[2])
        length = math.hypot(run, q[1] - p[1]) + 0.9
        pitch = -math.atan2(q[1] - p[1], run)
        mx, my, mz = (p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0, (p[2] + q[2]) / 2.0
        lift = 0.004 * (k % 2)
        rx, rz = math.cos(yaw), -math.sin(yaw)
        inside = _indoors(mx, mz)
        if not inside:
            # the bank, a paler course along its foot
            b.box([mx, my / 2.0 - 0.03 + lift, mz], [2.0 * BED, my, length], IVORY if k % 4 < 2 else CREAM, r=[pitch, yaw, 0.0],
                  collide=False, studs=True)
            b.box([mx, 0.3 + lift, mz], [2.0 * BED + 2.6, 0.6, length + 0.3], SALT, r=[0.0, yaw, 0.0], collide=False)
        n = max(1, int(round(run / 4.0)))
        for side in (-1.0, 1.0):
            for i in range(n):
                f = (i + 0.5) / n
                x, y, z = p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f, p[2] + (q[2] - p[2]) * f
                b.box([x + rx * side * (BED - 0.35), y + 0.12, z + rz * side * (BED - 0.35)], [0.9, 0.42, length / n - 0.12],
                      accent if i % 2 else WHITE, r=[pitch, yaw, 0.0], collide=False)
    lay_graded(b, path, YS, ballast="#cfd8dd", sleeper=TIMBER_DARK, rail="#8c98a4")


def _causeway_solid(b: ArenaArea) -> None:
    cells: Dict[Tuple[int, int], Tuple[float, float]] = {}
    for i in range(int(-400 / CX), int(400 / CX) + 1):
        for j in range(int(-216 / CZ), int(216 / CZ) + 1):
            x, z = (i + 0.5) * CX, (j + 0.5) * CZ
            d, y = LINE.near(x, z)
            if d <= BED - 0.2 and not _indoors(x, z):
                cells[(i, j)] = (0.0, math.floor((y - 0.06) * 4.0) / 4.0)
    merge(b, cells)


# ================================================================== depots
def _sails(b: ArenaArea, x0: float, x1: float, z0: float, z1: float, y: float, h: float, colours: Sequence[str],
           along: str = "x") -> None:
    """A platform's roof: a striped canvas on posts, the way a boat is
    rigged -- a spar at each end, a ridge between."""
    for px in (x0 + 0.6, x1 - 0.6):
        for pz in (z0 + 0.6, z1 - 0.6):
            b.box([px, y + h / 2.0, pz], [0.9, h, 0.9], TIMBER_PALE)
    awning(b, x0 - 1.4, x1 + 1.4, z0 - 1.4, z1 + 1.4, y + h + 0.4, colours, along)
    if along == "x":
        bx(b, x0 - 1.8, x1 + 1.8, y + h + 0.52, y + h + 1.1, (z0 + z1) / 2.0 - 0.35, (z0 + z1) / 2.0 + 0.35, TIMBER_DARK)
    else:
        bx(b, (x0 + x1) / 2.0 - 0.35, (x0 + x1) / 2.0 + 0.35, y + h + 0.52, y + h + 1.1, z0 - 1.8, z1 + 1.8, TIMBER_DARK)


def _depot_at(lane: str, f: float, side: float) -> Tuple[float, float, float, float]:
    """(centre x, centre z, the yaw that faces the line, the line's height)
    of a depot: its platform lies along the line, which runs north-south
    past both of them."""
    path = LANE_OF[lane]
    x, z, _yaw = beside(path, TOTAL * f, side * 15.5)
    y = LINE.near(*rails.at(path, TOTAL * f)[:2])[1]
    return round(x * 2.0) / 2.0, round(z), math.pi / 2.0 if x < 0 else -math.pi / 2.0, y


def _depot(b: ArenaArea, lane: str, f: float, side: float, name: str, stage: int) -> None:
    """Where a company comes back once its cart is by: a quay of salt, a
    striped canvas over it, its name, a water butt."""
    x, z, face, y = _depot_at(lane, f, side)
    base = math.floor((y - 0.3) * 2.0) / 2.0
    top = base + 1.4
    hx, hz = 6.0, 16.0
    accent = KERB_OF[lane]
    quay(b, rect(x - hx, x + hx, z - hz, z + hz), base, top, CREAM, accent)
    steps(b, "z", z - hz - 3.4, z - hz - 0.3, x - 3.5, x + 3.5, base, top, IVORY)
    steps(b, "z", z + hz + 3.4, z + hz + 0.3, x - 3.5, x + 3.5, base, top, IVORY)
    _sails(b, x - 4.2, x + 4.2, z - 8.5, z + 8.5, top, 9.0, (accent, WHITE), "z")
    out = 1.0 if face > 0 else -1.0
    board(b, x + out * 4.6, top + 8.2, z, 13.0, 2.0, name, "x+" if out > 0 else "x-", INK, "#ffe9b8")
    bx(b, x - out * 5.2, x - out * 4.0, top, top + 1.5, z - 6.0, z + 6.0, TIMBER, studs=True)      # a bench along the back
    barrel(b, x - out * 4.6, top, z - 13.5, accent)
    for u in (-13.0, -4.0, 4.0, 13.0):
        for w in (-0.6, 2.2):
            b.team_spawn(lane, x + out * w, top + 0.31, z + u * (0.86 if abs(u) > 10 else 1.0), face, stage)
    b.mark("depot", x, top + 0.3, z, lane=lane, fraction=round(f, 4), name=name)
    keep(x - hx - 1.0, x + hx + 1.0, z - hz - 5.0, z + hz + 5.0)
    note("socks", x - out * 5.0, top, z + 14.4, 15.0, accent)


def _start(b: ArenaArea, lane: str) -> None:
    """Where a company starts: a long quay beside the first of its line, a
    canvas over it in the lane's colours, the buffer stop."""
    side = -1.0 if lane == "a" else 1.0
    z = side * 150.0
    pz = z + side * 15.5
    y, top = 2.0, 3.4
    accent = KERB_OF[lane]
    area = rect(-380.0, -318.0, pz - 6.5, pz + 6.5)
    quay(b, area, y, top, CREAM, accent)
    steps(b, "x", -314.2, -317.7, pz - 4.0, pz + 4.0, 1.4, top, IVORY)
    _sails(b, -372.0, -334.0, pz - 4.4, pz + 4.4, top, 10.0, (accent, WHITE), "x")
    board(b, -353.0, top + 9.0, pz - side * 5.9, 26.0, 2.4, "WINDWARD YARD" if lane == "a" else "LEEWARD YARD",
          "z+" if side < 0 else "z-", INK, "#ffe9b8")
    for px in (-365.6, -340.4):
        bx(b, px - 0.3, px + 0.3, top + 9.4, top + 10.4, pz - side * 5.6 - 0.25, pz - side * 5.6 + 0.25, TIMBER_DARK)
    rails.buffer_stop(b, -374.0, z, math.pi / 2.0, accent, base=y - 0.1)
    for k in range(6):
        for w in (-1.6, 1.6):
            b.team_spawn(lane, -376.0 + k * 10.6, top + 0.31, pz + w, math.pi / 2.0, 0)
    bx(b, -366.0, -340.0, top, top + 1.5, pz + side * 5.0, pz + side * 6.0, TIMBER, studs=True)
    for px, c in ((-329.0, accent), (-326.0, TIMBER), (-327.4, TIMBER_PALE)):
        barrel(b, px, top, pz + side * (4.4 if px > -328 else 1.8), c)
    b.mark("start", -362.0, y + 0.5, z, lane=lane)
    keep(-384.0, -311.0, pz - 8.0, pz + 8.0)
    note("socks", -315.0, 1.5, pz + side * 6.0, 18.0, accent)


def _terminus(b: ArenaArea, lane: str) -> None:
    """Where a line ends: the quay, its canvas, the harbour master's house
    behind it with a beacon on the roof."""
    side = 1.0 if lane == "a" else -1.0
    z = side * 150.0
    pz = z + side * 15.5
    y, top = END_Y, END_Y + 1.4
    accent = KERB_OF[lane]
    quay(b, rect(312.0, 382.0, pz - 6.5, pz + 6.5), y, top, CREAM, accent)
    steps(b, "x", 308.2, 311.7, pz - 4.0, pz + 4.0, y - 0.5, top, IVORY)
    _sails(b, 322.0, 374.0, pz - 4.4, pz + 4.4, top, 10.0, (accent, WHITE), "x")
    name = "FAIRWIND" if lane == "a" else "LANDFALL"
    board(b, 348.0, top + 9.0, pz - side * 5.9, 24.0, 2.8, name, "z-" if side > 0 else "z+", GOLD, INK)
    for px in (337.6, 358.4):
        bx(b, px - 0.3, px + 0.3, top + 9.4, top + 10.4, pz - side * 5.6 - 0.25, pz - side * 5.6 + 0.25, TIMBER_DARK)
    rails.buffer_stop(b, 374.0, z, math.pi / 2.0, accent, base=y - 0.1)
    b.mark("finish", 362.0, y + 0.5, z, lane=lane)
    # the house: you walk in from the quay and out at the back
    lo, hi = sorted((pz + side * 6.8, pz + side * 32.0))
    house = rect(326.0, 370.0, lo, hi)
    front, back = ("z-", "z+") if side > 0 else ("z+", "z-")
    base = top - 0.4
    bx(b, 324.0, 372.0, 0.0, base, lo - 0.0, hi + 0.0, IVORY)
    salt_house(b, house, base, 13.0, accent=accent, phase=2,
               doors={front: [(343.0, 353.0, base + 9.6)], "x-": [((lo + hi) / 2.0 - 4.0, (lo + hi) / 2.0 + 4.0, base + 9.6)]},
               windows={front: [(330.0, 338.0, base + 3.4, base + 8.6), (358.0, 366.0, base + 3.4, base + 8.6)],
                        back: [(332.0, 342.0, base + 3.4, base + 9.0), (354.0, 364.0, base + 3.4, base + 9.0)],
                        "x+": [((lo + hi) / 2.0 - 5.0, (lo + hi) / 2.0 + 5.0, base + 3.4, base + 9.0)]}, parapet=2.4)
    steps(b, "x", 320.0, 324.0, (lo + hi) / 2.0 - 4.0, (lo + hi) / 2.0 + 4.0, y - 0.5, base, IVORY)
    # inside: the counter where a cart is signed for, the tide table, a globe
    mid = (lo + hi) / 2.0
    fy = base + 0.4
    bx(b, 332.0, 344.0, fy, fy + 3.2, mid + side * 4.0, mid + side * 6.4, TIMBER)
    bx(b, 331.6, 344.4, fy + 3.2, fy + 3.6, mid + side * 3.8, mid + side * 6.6, TIMBER_PALE)
    bx(b, 356.0, 366.0, fy, fy + 1.6, mid + side * 7.2, mid + side * 9.4, TIMBER, studs=True)
    b.cyl([352.0, fy + 1.4, mid + side * 5.0], [0.8, 2.8, 0.8], BRASS, material="metal")
    note("globe", 352.0, fy + 4.4, mid + side * 5.0, 3.2)
    for k in range(3):
        sack(b, 360.0 + k * 2.6, fy, mid - side * 7.6, (IVORY, "#e8d4b0", IVORY)[k])
    painted(b, 338.0, fy + 7.0, hi - 2.16 if side > 0 else lo + 2.16, 7.0, 4.6, "ww_tides", "z-" if side > 0 else "z+")
    # the beacon: a lantern on the roof the cart steers for
    ry = base + 14.0
    for k, (w, h) in enumerate(((10.0, 5.0), (8.0, 5.0), (6.0, 5.0))):
        bx(b, 348.0 - w / 2.0, 348.0 + w / 2.0, ry + k * 5.0, ry + k * 5.0 + h, mid - w / 2.0, mid + w / 2.0, (WHITE, accent, WHITE)[k])
    bx(b, 343.6, 352.4, ry + 15.0, ry + 15.6, mid - 4.4, mid + 4.4, INK)
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.box([348.0 + sx * 2.6, ry + 17.6, mid + sz * 2.6], [0.5, 4.0, 0.5], INK)
    bx(b, 344.4, 351.6, ry + 19.6, ry + 20.6, mid - 3.6, mid + 3.6, accent)
    note("beacon", 348.0, ry + 17.6, mid, accent)
    keep(306.0, 384.0, min(pz - 8.0, lo - 3.0), max(pz + 8.0, hi + 3.0))
    note("socks", 316.0, y, pz + side * 6.0, 18.0, accent)


# ================================================================== jobs
def _levers(b: ArenaArea) -> None:
    for lane, rows in LEVER_SPOTS.items():
        for index, (f, side) in enumerate(rows):
            x, z, _yaw = beside(LANE_OF[lane], TOTAL * f, side * 6.5)
            lever(b, lane, LANE_OF[lane], f, side, index, base=ground_at(x, z), plate=False)
            keep(x - 4.0, x + 4.0, z - 4.0, z + 4.0)


COAL = ((-128.0, -52.0), (-128.0, 52.0), (126.0, -46.0), (126.0, 46.0))


def _coal(b: ArenaArea, rng: random.Random) -> None:
    """Coal for the little engines, landed on rafts in the middle of
    nowhere by somebody who had not been told about the wind."""
    for x, z in COAL:
        y = 1.2
        bx(b, x - 6.0, x + 6.0, 0.0, y, z - 6.0, z + 6.0, TIMBER, studs=True)
        for k in (-1, 1):
            bx(b, x - 6.6, x + 6.6, 0.2, 0.9, z + k * 6.0 - 0.5, z + k * 6.0 + 0.5, TIMBER_DARK)
        coal_heap(b, x, z, rng, base=y)
        keep(x - 8.0, x + 8.0, z - 8.0, z + 8.0)


def _plan() -> None:
    """The rectangles the crust makes way for, and how high the plates
    stand round each."""
    def pad(area: Rect, skirt: float, grow: float = 0.0) -> None:
        PADS.append((rect(area[0] - grow, area[1] + grow, area[2] - grow, area[3] + grow), skirt))
    for sz in (-1.0, 1.0):
        pad(rect(-380.0, -312.0, sz * 157.0, sz * 174.0), 1.5)
        pad(rect(306.0, 384.0, sz * 157.0, sz * 200.0), END_Y - 0.5)
    pad(LOFT, LOFT_Y - 0.5, 2.0)
    pad(WEIGH, WEIGH_Y - 0.5, 2.0)
    pad(HOTEL, HOTEL_Y - 0.5, 4.0)
    pad(GALLERY, GALLERY_Y - 0.5, 1.0)
    pad(MILL, MILL_Y - 0.5, 3.0)
    pad(MUSEUM, MUSEUM_Y - 0.5, 1.0)
    pad(WHISTLE_PAD, WHISTLE_Y - 0.5)
    pad(rect(CHAPEL[0] - 2.0, CHAPEL[1] + 2.0, CHAPEL[2] - 6.0, CHAPEL[3] + 2.0), CHAPEL_Y - 0.5)
    pad(rect(WEATHER[0] - 2.0, WEATHER[1] + 2.0, WEATHER[2] - 2.0, WEATHER[3] + 9.0), WEATHER_Y - 0.5)
    pad(rect(-65.0, -39.0, 159.0, 183.0), 3.0)
    for area in (rect(37.0, 63.0, 159.0, 183.0), rect(-63.0, -37.0, 201.0, 225.0), rect(37.0, 63.0, 201.0, 227.0)):
        pad(area, 2.5)
    pad(rect(-262.0, -140.0, 150.0, 172.0), 5.0)
    pad(rect(-266.0, -126.0, 205.0, 249.0), 5.5)
    for lane, f, side, _name, _stage in DEPOTS:
        x, z, _face, y = _depot_at(lane, f, side)
        pad(rect(x - 6.0, x + 6.0, z - 20.0, z + 20.0), math.floor((y - 0.3) * 2.0) / 2.0)


# ======================================================== mirror station
GLOBE = 50.0
RIBS = [0.0, 25.0, 49.5, 70.0, 90.0, 110.0, 130.5, 155.0, 180.0, 205.0, 229.5, 250.0, 270.0, 290.0, 310.5, 335.0]
BANDS = [0.0, 15.0, 31.0, 47.0, 62.0, 76.0, 87.0]
GATES = (1, 6, 9, 14)            # the bays the lines come in by: open up to the second band
STAINED = (CORAL, MARIGOLD, TEAL, "#8a6ad8", ROSE, SKYBLUE)
RING_Y = 17.0                   # the gallery's floor: a cart and its mast go under
RING_OUT, RING_IN = 30.0, 21.0


def _on_globe(az: float, el: float, radius: float = GLOBE) -> Tuple[float, float, float]:
    a, e = math.radians(az), math.radians(el)
    return radius * math.cos(e) * math.cos(a), radius * math.sin(e), radius * math.cos(e) * math.sin(a)


def _balustrade(b: ArenaArea, axis: str, at: float, lo: float, hi: float, y: float = RING_Y, h: float = 2.8,
                rail: str = GOLD, glass: str = "#c8ecf4") -> None:
    """Glass between a white kerb and a rail: you can see (and be seen)
    through it, and lean on it."""
    for y0, y1, t, colour, kw in ((y, y + 0.5, 0.6, WHITE, {}), (y + 0.5, y + h, 0.24, glass, {"material": "glass", "alpha": 0.34}),
                                  (y + h, y + h + 0.36, 0.5, rail, {"material": "metal"})):
        if axis == "x":
            bx(b, lo, hi, y0, y1, at - t / 2.0, at + t / 2.0, colour, **kw)
        else:
            bx(b, at - t / 2.0, at + t / 2.0, y0, y1, lo, hi, colour, **kw)
    n = max(1, int((hi - lo) / 5.0))
    for k in range(n + 1):
        u = lo + 0.3 + (hi - lo - 0.6) * k / n
        b.box([u, y + h / 2.0 + 0.25, at] if axis == "x" else [at, y + h / 2.0 + 0.25, u], [0.42, h - 0.5, 0.42], WHITE)


def _globe(b: ArenaArea) -> None:
    """Half a globe of glass and white iron over the crossing.  The water
    has the other half."""
    for i, az in enumerate(RIBS):
        nxt = RIBS[(i + 1) % len(RIBS)] + (360.0 if i == len(RIBS) - 1 else 0.0)
        for j in range(1, len(BANDS) - 1):
            p, q = _on_globe(az, BANDS[j]), _on_globe(az, BANDS[j + 1])
            beam(b, p, q, 1.0, 1.4, WHITE)
            # the panes: clear low down, coloured in a fan toward the top
            if j == 1 and i in GATES:
                continue
            mid, el = (az + nxt) / 2.0, (BANDS[j] + BANDS[j + 1]) / 2.0
            c = _on_globe(mid, el, GLOBE - 0.4)
            w = 2.0 * GLOBE * math.cos(math.radians(el)) * math.sin(math.radians((nxt - az) / 2.0))
            h = 2.0 * GLOBE * math.sin(math.radians((BANDS[j + 1] - BANDS[j]) / 2.0))
            tint = STAINED[(i + j) % len(STAINED)] if j >= 3 else "#a8e0ee"
            b.box(list(c), [w * 1.02, h, 0.2], tint, alpha=0.46 if j >= 3 else 0.14, collide=False, material="glass",
                  r=[-math.radians(el), math.atan2(c[0], c[2]), 0.0])
        for j in range(1, len(BANDS)):
            p, q = _on_globe(az, BANDS[j]), _on_globe(nxt, BANDS[j])
            if j > 1 or i not in GATES:
                beam(b, p, q, 0.9, 0.9, WHITE if j != 1 else GOLD)
            elif j == 1:                         # (a gate: gold up both sides of it and over the top)
                for a in (az, nxt):
                    beam(b, _on_globe(a, 14.0, GLOBE + 0.75), _on_globe(a, 31.0, GLOBE + 0.75), 0.9, 0.5, GOLD, material="metal")
                beam(b, _on_globe(az, 31.0, GLOBE + 0.75), _on_globe(nxt, 31.0, GLOBE + 0.75), 0.5, 0.9, GOLD, material="metal")
            if j < len(BANDS) - 1:
                b.sphere(list(p), [2.0, 2.0, 2.0], GOLD, collide=False, material="metal")
        # the feet it stands on, a lamp on each
        x, _y, z = _on_globe(az, 0.0)
        b.box([x, 6.5, z], [1.8, 13.0, 1.8], WHITE)
        b.box([x, 0.9, z], [3.0, 1.8, 3.0], TEAL if i % 2 else MARIGOLD)
        b.box([x, 13.2, z], [2.6, 0.8, 2.6], GOLD, material="metal")
    # the crown, and the mast the Great Vane turns on (the client draws it:
    # the wind that is blowing above, and in the water the wind to come)
    b.cyl([0.0, GLOBE + 0.2, 0.0], [9.0, 1.2, 9.0], WHITE, collide=False)
    b.sphere([0.0, GLOBE + 1.6, 0.0], [5.0, 3.4, 5.0], GOLD, collide=False, material="metal")
    b.cyl([0.0, GLOBE + 9.0, 0.0], [0.9, 14.0, 0.9], GOLD, collide=False, material="metal")
    note("vane", 0.0, GLOBE + 16.0, 0.0)


def _station(b: ArenaArea) -> None:
    """Mirror Station: four quays between the arms of the crossing, a
    gallery hung in the globe that both companies can climb to, a tea
    counter, a ticket window, stairs down into the Blue Galleries."""
    _globe(b)
    top = LAKE + 1.4
    north, south, east, west = STATION_PLATFORMS
    for area in (north, south):
        side = -1.0 if area[2] < 0 else 1.0
        well = rect(-14.0, 12.0, side * 30.0, side * 38.0)
        for piece in carve(area, [well]):
            bx(b, piece[0], piece[1], 0.0, top - 0.5, piece[2], piece[3], IVORY)
            bx(b, piece[0], piece[1], top - 0.5, top, piece[2], piece[3], CREAM, studs=True)
        for zz in (area[2] + 0.5, area[3] - 0.5):
            b.box([0.0, top + 0.02, zz], [38.6, 0.04, 0.5], MARIGOLD if side < 0 else TEAL, collide=False)
        # glass round the stairs down: open at the west end
        for zz in (side * 38.5, side * 29.5):
            _balustrade(b, "x", zz, -14.0, 12.8, top, 2.8, MARIGOLD if side < 0 else TEAL)
        _balustrade(b, "z", 12.5, *sorted((side * 30.0, side * 38.0)), top, 2.8, MARIGOLD if side < 0 else TEAL)
        steps(b, "z", side * 45.2, side * 42.0, -5.0, 5.0, 0.0, top, IVORY)
        for xx in (-1.0, 1.0):
            steps(b, "x", xx * 23.2, xx * 20.0, side * 40.6 - 1.4, side * 40.6 + 1.4, 0.0, top, IVORY)
    # the tea counter on the north quay's east end, the ticket window on the south's
    for side, colours, words in ((-1.0, (MARIGOLD, WHITE), "TEA & SALT"), (1.0, (TEAL, WHITE), "TICKETS")):
        z = side * 34.0
        bx(b, 15.0, 16.2, top, top + 3.4, z - 4.0, z + 4.0, TIMBER)
        for s in (-1.0, 1.0):
            bx(b, 16.2, 19.4, top, top + 3.4, *sorted((z + s * 4.0, z + s * 2.9)), TIMBER)
            bx(b, 16.5, 19.7, top + 3.4, top + 3.8, *sorted((z + s * 4.3, z + s * 2.6)), TIMBER_PALE)
        bx(b, 14.7, 16.5, top + 3.4, top + 3.8, z - 4.3, z + 4.3, TIMBER_PALE)
        for zz in (z - 4.0, z + 4.0):
            b.box([18.7, top + 6.2, zz], [0.5, 4.8, 0.5], TIMBER_DARK)
            b.box([15.0, top + 6.2, zz], [0.5, 4.8, 0.5], TIMBER_DARK)
        awning(b, 13.8, 20.0, z - 5.0, z + 5.0, top + 9.0, colours, "z", 2.0)
        board(b, 14.5, top + 7.4, z, 7.6, 1.7, words, "x-", INK, "#ffe9b8")
    # benches back to back at the other end
    for side in (-1.0, 1.0):
        bx(b, -19.0, -17.0, top, top + 1.5, side * 34.0 - 5.0, side * 34.0 + 5.0, TIMBER, studs=True)
        bx(b, -19.4, -19.0, top, top + 3.4, side * 34.0 - 5.0, side * 34.0 + 5.0, TIMBER_DARK)
    # east and west: the quays the stairs to the gallery go up from
    for area, out in ((east, 1.0), (west, -1.0)):
        quay(b, area, 0.0, top, CREAM, SKYBLUE)
        xa, xb = sorted((out * 33.0, out * 39.0))
        steps(b, "z", out * 11.6, out * -8.4, xa, xb, top, RING_Y, WHITE, fill=top - 0.6)
        la, lb = sorted((out * 30.0, out * 39.0))
        za, zb = sorted((out * -8.4, out * -15.6))
        bx(b, la, lb, RING_Y - 1.0, RING_Y, za, zb, CREAM, studs=True)
        for zz in (za + 0.6, zb - 0.6):
            b.box([out * 38.2, (top + RING_Y - 1.0) / 2.0 + (0.0 if abs(zz) < 13.0 else -top / 2.0), zz],
                  [1.2, RING_Y - 1.0 - (top if abs(zz) < 13.0 else 0.0), 1.2], WHITE)
        # its rail, on the outside of the flight and round the landing
        _balustrade(b, "z", out * 38.7, za, zb)
        _balustrade(b, "x", out * -15.3, la + 0.4, lb - 0.6)
        steps(b, "x", out * 47.4, out * 44.3, out * 4.0 - 3.0, out * 4.0 + 3.0, 0.0, top, IVORY)
    # the gallery: a square walk hung in the round of the globe
    o, i = RING_OUT, RING_IN
    for piece in carve(rect(-o, o, -o, o), [rect(-i, i, -i, i)]):
        slab(b, piece, RING_Y, 1.0, CREAM, studs=True)
    for s in (-1.0, 1.0):
        # balustrades of glass under a gold rail: an inner one all round, the
        # outer with gates to the stairs
        _balustrade(b, "x", s * (i + 0.5), -i, i)
        _balustrade(b, "z", s * (i + 0.5), -i - 0.8, i + 0.8)
        _balustrade(b, "x", s * (o - 0.4), -o, o)
        gate = sorted((s * -8.6, s * -15.4))
        for a, c in ((-o + 0.7, gate[0]), (gate[1], o - 0.7)):
            _balustrade(b, "z", s * (o - 0.4), a, c)
        for t in (-24.0, -8.0, 8.0, 24.0):
            b.box([t, RING_Y + 3.2, s * (o - 0.4)], [1.2, 0.8, 1.2], GOLD, material="metal")
        # hangers up to the globe's ribs
        for t in (-1.0, 1.0):
            p = [t * (o - 0.4), RING_Y + 2.6, s * (o - 0.4)]
            beam(b, p, [t * 25.4, 36.0, s * 25.4], 0.5, 0.5, GOLD, material="metal")
            for p, q in (([t * 11.0, RING_Y + 2.6, s * (o - 0.4)], _on_globe(s * (90.0 - t * 20.0), 47.0)),
                         ([t * (o - 0.4), RING_Y + 2.6, s * 11.0], _on_globe((0.0 if t > 0 else 180.0) + s * t * 25.0, 47.0))):
                beam(b, p, list(q), 0.36, 0.36, GOLD, material="metal")
    # telescopes on the gallery, trained on the horizon
    for x, z, out in ((0.0, -26.8, -1.0), (0.0, 26.8, 1.0)):
        b.cyl([x, RING_Y + 1.6, z], [0.9, 3.2, 0.9], BRASS, material="metal")
        b.box([x, RING_Y + 3.9, z + out * 0.8], [0.9, 0.9, 4.0], BRASS, r=[-0.12 * out, 0.0, 0.0], collide=False, material="metal")
    b.mark("perch", 25.5, RING_Y, 22.0)
    b.mark("perch", -25.5, RING_Y, -22.0)
    # the name over each quay -- and under it the name again for the water
    # to read out: painted upside down, it comes right in the mirror
    for s, facing in ((-1.0, "z-"), (1.0, "z+")):
        for k, (dry, wet) in enumerate((("ww_sign_m", "ww_sign_mw"), ("ww_sign_s", "ww_sign_sw"))):
            x = s * (-7.7 + 15.4 * k)            # (read from outside, left to right)
            painted(b, x, 15.6, s * 49.4, 15.0, 3.8, dry, facing, INK, 0.5)
            painted(b, -x, 15.6, s * 48.9, 15.0, 3.8, dry, "z+" if s < 0 else "z-", INK, 0.4)
            painted(b, x, 10.8, s * 49.4, 15.0, 3.8, wet, facing, INK, 0.5)
            for xx in (x - 6.0, x + 6.0):
                b.box([xx, 13.2, s * 49.4], [0.4, 1.4, 0.4], GOLD, material="metal", collide=False)
    board(b, -15.0, top + 6.4, -29.0, 8.0, 2.2, "THE WATER KNOWS FIRST", "z+", WHITE, "#2a6a9a")
    b.box([-15.0, top + 2.6, -29.0], [0.6, 5.2, 0.6], TIMBER_DARK)
    note("orrery", 0.0, 34.0, 0.0)
    note("clock", 0.0, RING_Y + 1.3, -RING_IN + 0.12)
    keep(-50.0, 50.0, -50.0, 50.0)


# ========================================================= cardon island
# The chart of the island, column by column: row -> how high the coral
# stands.  The line goes through the middle of it under a roof of its own.
ISLAND: Dict[int, Dict[int, float]] = {
    -14: {-11: 2.5, -7: 4.0, -6: 3.0, -5: 1.0},
    -13: {-12: 7.0, -11: 9.0, -8: 9.0, -7: 7.5, -6: 4.0, -5: 1.5},
    -12: {-12: 14.0, -11: 22.5, -8: 19.0, -7: 13.0, -6: 8.0, -5: 4.0, -4: 1.5},
    -11: {-12: 19.0, -11: 25.0, -8: 11.0, -7: 7.0, -6: 4.0, -5: 1.5},
    -10: {-12: 18.0, -11: 26.0, -8: 22.5, -7: 17.5, -6: 12.5, -5: 7.5, -4: 3.0, -3: 1.0},
    -9: {-12: 15.0, -11: 24.0, -8: 20.0, -7: 15.0, -6: 9.0, -5: 4.0, -4: 1.5},
    -8: {-12: 8.0, -11: 14.0, -7: 10.0, -6: 5.5, -5: 2.0},
    -7: {-12: 3.0, -11: 7.0, -7: 5.0, -6: 2.0},
    -6: {-11: 3.0, -10: 2.5},
}
HALL_UNDER = 22.0               # the underside of the roof: a cart's mast and a bit over the rails
HALL = {(-12, -10): 25.0, (-12, -9): 24.5, (-11, -10): 26.5, (-11, -9): 26.0, (-10, -9): 27.5,
        (-9, -10): 26.0, (-9, -9): 25.0, (-11, -8): 26.0}
SKYLIGHT = (-10, -10)           # the plate that is not there: the old cactus has it
TRAILS = ([(-10, -3), (-10, -4), (-10, -5), (-10, -6), (-10, -7), (-10, -8), (-10, -9)],
          [(-7, -6), (-8, -6), (-8, -7), (-9, -7), (-9, -8), (-9, -9)],
          [(-14, -6), (-13, -7), (-12, -7), (-12, -8), (-12, -9)],
          [(-11, -5), (-11, -6), (-11, -7), (-11, -8), (-11, -9)],
          [(-10, -9), (-11, -9), (-11, -10), (-11, -11), (-10, -11)], [(-9, -9), (-10, -9)], [(-9, -10), (-9, -11)])


def _island_shape() -> None:
    for key in [k for k, kind in CRUST.kind.items() if kind == "coral" and k not in CRUST.pinned]:
        del CRUST.h[key]
        del CRUST.kind[key]
    for q, rows in ISLAND.items():
        for r, h in rows.items():
            if (q, r) not in CRUST.pinned:
                CRUST.set(q, r, h, "coral")
    for key in CRUST.pinned:
        x, z = centre(*key)
        if -262.0 < x < -100.0 and z < -90.0 and key in CRUST.kind:
            CRUST.kind[key] = "coral"
    for key, top in HALL.items():
        CRUST.roof[key] = (HALL_UNDER, top)
        CRUST.kind.setdefault(key, "coral")


def _plate_top(key: Plate) -> float:
    return CRUST.roof[key][1] if key in CRUST.roof else CRUST.h.get(key, 0.0)


def rock_steps(b: ArenaArea, a: Plate, c: Plate, colour: str = ROCK_LIGHT, w: float = 7.0, run: float = 2.3) -> None:
    """Blocks of rock against the higher of two neighbouring plates, each a
    step up from the last, so that you can walk where you would have had
    to climb."""
    ha, hc = _plate_top(a), _plate_top(c)
    if abs(ha - hc) <= 2.0:
        return
    if ha > hc:
        a, c, ha, hc = c, a, hc, ha
    (ax, az), (cx, cz) = centre(*a), centre(*c)
    d = math.hypot(cx - ax, cz - az)
    ux, uz = (cx - ax) / d, (cz - az) / d
    n = int(math.ceil((hc - ha) / 1.8)) - 1
    for k in range(n):
        off = d / 2.0 - run * (k + 0.5) + 0.15            # from the lower plate's middle toward the edge
        top = hc - (hc - ha) * (k + 1) / (n + 1.0)
        x, z = ax + ux * off, az + uz * off
        sx, sz = (w, run + 0.5) if abs(uz) > 0.9 else (run + 3.0, w - 1.6)
        bx(b, x - sx / 2.0, x + sx / 2.0, ha, top, z - sz / 2.0, z + sz / 2.0, colour if k % 2 else ROCK, studs=True)


def cardon(b: ArenaArea, x: float, y: float, z: float, h: float, arms: Sequence[Tuple[float, float, float]] = (),
           w: float = 2.0, bloom: bool = True) -> None:
    """One of the island's great cacti: a ribbed column, arms bent up at the
    elbow -- (compass quarter 0..3, how high up, how long) -- and in the
    wet year flowers on every crown."""
    def column(px: float, pz: float, y0: float, y1: float, t: float) -> None:
        bx(b, px - t / 2.0, px + t / 2.0, y0, y1, pz - t / 2.0, pz + t / 2.0, CACTUS)
        for s in (-1.0, 1.0):
            for off in ((-0.27, 0.27) if t > 1.5 else (0.0,)):
                bx(b, px + t * off - 0.16, px + t * off + 0.16, y0, y1 - 0.25, pz + s * t / 2.0, pz + s * (t / 2.0 + 0.2), CACTUS_DARK)
                bx(b, px + s * t / 2.0, px + s * (t / 2.0 + 0.2), y0, y1 - 0.25, pz + t * off - 0.16, pz + t * off + 0.16, CACTUS_DARK)
        bx(b, px - t * 0.36, px + t * 0.36, y1, y1 + 0.35, pz - t * 0.36, pz + t * 0.36, CACTUS)
        if bloom:
            for k in range(4):
                a = k * math.pi / 2.0 + 0.6
                b.box([px + math.cos(a) * t * 0.3, y1 + 0.55, pz + math.sin(a) * t * 0.3], [0.5, 0.42, 0.5],
                      WHITE if k % 2 else ROSE, collide=False)
    column(x, z, y, y + h, w)
    for side, f, up in arms:
        dx, dz = ((1, 0), (0, 1), (-1, 0), (0, -1))[int(side) % 4]
        ay, t = y + h * f, w * 0.68
        reach = w * 0.5 + t * 0.5 + max(1.0, w * 0.3)
        ex, ez = x + dx * reach, z + dz * reach
        bx(b, min(x + dx * w / 2.0, ex + dx * t / 2.0) if dx else x - t / 2.0, max(x + dx * w / 2.0, ex + dx * t / 2.0) if dx else x + t / 2.0,
           ay, ay + t, min(z + dz * w / 2.0, ez + dz * t / 2.0) if dz else z - t / 2.0,
           max(z + dz * w / 2.0, ez + dz * t / 2.0) if dz else z + t / 2.0, CACTUS)
        column(ex, ez, ay + t, ay + t + up, t)


def tuft(b: ArenaArea, x: float, y: float, z: float, s: float = 1.0, colour: str = GRASS) -> None:
    """Dry grass."""
    for k in range(4):
        a = k * 1.7 + x
        b.cone([x + math.cos(a) * 0.4 * s, y + 0.6 * s, z + math.sin(a) * 0.4 * s], [0.5 * s, 1.5 * s, 0.5 * s], colour,
               r=[math.sin(a) * 0.35, 0.0, -math.cos(a) * 0.35], collide=False)


def coral_head(b: ArenaArea, x: float, y: float, z: float, s: float, colour: str = ROCK_LIGHT) -> None:
    """A boulder of old coral: two blocks and a knob."""
    bx(b, x - 1.6 * s, x + 1.6 * s, y, y + 1.7 * s, z - 1.4 * s, z + 1.4 * s, colour)
    bx(b, x - 1.0 * s, x + 1.2 * s, y + 1.7 * s, y + 2.7 * s, z - 0.9 * s, z + 1.0 * s, ROCK)


def _island(b: ArenaArea, rng: random.Random) -> None:
    """Cardon Island: a hill of coral from when the flat was a sea, its
    cacti older than the railway.  The line goes through it: the Coral
    Hall, a great cave with a hole in its roof and a cactus out through the
    hole.  Four ways up: from the lake, from both of the line's ends, and
    in at the Window half way up the south side."""
    for trail in TRAILS:
        for a, c in zip(trail, trail[1:]):
            rock_steps(b, a, c)
    # the two mouths: piers and a stepped arch over the line
    for x, inner in ((-227.0, 1.0), (-151.5, -1.0)):
        z = -192.0 if x < -200 else -189.6
        floor = LINE.near(x, z)[1] - 0.6
        for s in (-1.0, 1.0):
            bx(b, x - 2.2, x + 2.2, floor - 1.0, HALL_UNDER - 2.0, z + s * 11.0 - 2.0, z + s * 11.0 + 2.0, ROCK_DARK)
            bx(b, x - 2.6, x + 2.6, floor - 1.0, floor + 2.6, z + s * 11.0 - 2.5, z + s * 11.0 + 2.5, ROCK)
            bx(b, x - 2.0, x + 2.0, HALL_UNDER - 2.0, HALL_UNDER + 0.6, z + s * 11.0 - 3.6, z + s * 11.0 + 3.6, ROCK)
            bx(b, x - 1.8, x + 1.8, HALL_UNDER - 1.0, HALL_UNDER + 0.6, z + s * 5.4 - 2.0, z + s * 5.4 + 2.0, ROCK_LIGHT)
        bx(b, x - 2.4, x + 2.4, HALL_UNDER - 0.2, HALL_UNDER + 2.8, z - 15.0, z + 15.0, ROCK_LIGHT)
        painted(b, x - inner * 2.5, HALL_UNDER + 1.3, z, 15.0, 2.4, "ww_coralhall", "x-" if inner > 0 else "x+", ROCK_DARK)
    # the Coral Hall: lanterns on lines across it, benches, a wall of shells
    for k, x in enumerate((-212.0, -196.0, -164.0)):
        for z in (-207.0 if k != 0 else -205.0, -172.0):
            y = HALL_UNDER - (4.4 if k % 2 else 3.6)
            b.box([x, (y + 0.6 + HALL_UNDER) / 2.0, z], [0.16, HALL_UNDER - y - 0.6, 0.16], TIMBER_DARK, collide=False)
            b.box([x, y + 0.45, z], [1.7, 0.4, 1.7], TIMBER_DARK, collide=False)
            b.box([x, y - 0.75, z], [1.3, 2.0, 1.3], WARM, collide=False, material="neon")
    for x, z, w in ((-206.0, -211.5, 9.0), (-168.0, -170.5, 9.0)):
        y = CRUST.top(x, z)
        bx(b, x - w / 2.0, x + w / 2.0, y, y + 1.5, z - 1.1, z + 1.1, ROCK_LIGHT, studs=True)
        keep(x - w / 2.0, x + w / 2.0, z - 1.5, z + 1.5)
    painted(b, -198.0, 13.5, -207.2, 15.0, 11.0, "ww_ammonite", "z+", ROCK_DARK, 0.5)
    for k in range(9):                              # stone icicles, well clear of the line
        x = -222.0 + k * 8.6
        z = (-215.0, -170.0, -209.0)[k % 3]
        if abs(x + 180.0) < 13.0 and z < -190.0:
            continue
        h = 2.2 + _hash(k, 3.0) * 3.2
        b.cone([x, HALL_UNDER - h / 2.0, z], [2.2, h, 2.2], ROCK_LIGHT, r=[math.pi, 0.0, 0.0], collide=False)
    # the Old Man: he was here first, and went on growing
    gx, gz = centre(*SKYLIGHT)
    gy = CRUST.top(gx, gz)
    cardon(b, gx, gy, gz - 1.5, 43.0 - gy, ((0, 0.72, 7.0), (2, 0.62, 11.0)), w=3.8)
    for k in range(5):
        a = k / 5.0 * 2.0 * math.pi + 0.3
        coral_head(b, gx + math.cos(a) * 5.0, gy, gz - 1.5 + math.sin(a) * 3.6, 0.7)
    note("shaft", gx, HALL_UNDER, gz, gy)
    keep(gx - 8.0, gx + 8.0, gz - 8.0, gz + 6.0)
    # the others, wherever there is a plate to stand on
    for q, r, dx, dz, h, arms in (
            (-10, -8, 6.5, 2.0, 15.0, ((0, 0.42, 5.0), (3, 0.55, 3.6))), (-9, -8, -5.5, -3.0, 12.0, ((2, 0.4, 4.0),)),
            (-12, -11, -3.0, 2.0, 16.0, ((1, 0.4, 6.0), (2, 0.5, 4.0))), (-10, -11, 6.5, -4.0, 18.0, ((0, 0.35, 7.0), (2, 0.5, 5.0), (3, 0.6, 3.0))),
            (-9, -11, 4.0, 4.0, 13.0, ((1, 0.45, 4.0),)), (-9, -12, -2.0, 1.0, 14.0, ((0, 0.4, 5.0),)), (-11, -12, 3.0, 0.0, 12.0, ((2, 0.5, 4.0),)),
            (-12, -7, -5.0, -3.0, 11.0, ((0, 0.5, 3.0),)), (-13, -8, 2.0, 0.0, 13.0, ((2, 0.4, 5.0), (3, 0.55, 3.0))), (-10, -7, -6.0, 0.0, 10.0, ()),
            (-10, -6, 7.0, 1.0, 12.0, ((0, 0.4, 4.0),)), (-9, -7, 5.0, 4.0, 9.0, ((1, 0.5, 3.0),)), (-8, -7, 5.0, -2.0, 11.0, ((0, 0.45, 4.0),)),
            (-9, -6, -4.0, 3.0, 8.0, ()), (-11, -6, 5.5, 2.0, 9.0, ((2, 0.5, 3.0),)), (-12, -6, -4.0, 0.0, 9.0, ((0, 0.45, 3.4),)),
            (-13, -12, 0.0, 6.0, 12.0, ((1, 0.4, 4.0),)), (-8, -11, 1.0, 2.0, 14.0, ((2, 0.4, 5.0), (0, 0.55, 4.0))), (-7, -11, -2.0, -2.0, 9.0, ()),
            (-14, -7, -3.0, 2.0, 8.0, ((0, 0.5, 2.6),)), (-9, -10, 7.0, -4.0, 11.0, ((3, 0.4, 4.0),)), (-12, -10, -6.0, 3.0, 10.0, ((2, 0.5, 3.0),))):
        x, z = centre(q, r)
        cardon(b, x + dx, _plate_top((q, r)), z + dz, h, arms, w=1.5 + h * 0.045)
        keep(x + dx - 2.0, x + dx + 2.0, z + dz - 2.0, z + dz + 2.0)
    for n in range(46):
        key = rng.choice([k for k in CRUST.h if CRUST.kind[k] == "coral" and k not in CRUST.pinned] + list(HALL))
        x, z = centre(*key)
        x, z = x + rng.uniform(-7.5, 7.5), z + rng.uniform(-7.0, 7.0)
        if key in HALL or free(x, z, 1.5):
            if n % 4:
                tuft(b, x, _plate_top(key), z, rng.uniform(0.9, 1.5))
            elif key not in HALL and not any(key in t for t in TRAILS):
                coral_head(b, x, _plate_top(key), z, rng.uniform(0.7, 1.1), rng.choice((ROCK_LIGHT, ROCK_DARK)))
    _keeper(b)
    signpost(b, -168.0, -76.0, "CARDON ISLAND ~ POP. 1", "z+", 13.0, 2.4)
    signpost(b, -133.5, -112.0, "MIND THE CACTI. THEY DO NOT MIND YOU", "x+", 11.0, 2.4)


def _keeper(b: ArenaArea) -> None:
    """The top of the island: the keeper's hut of coral blocks under a roof
    of thatch, a stove, a bunk, the visitors' book -- and outside the
    lookout, with the whole of the flat to look at."""
    y = _plate_top((-11, -11))
    x, z = centre(-11, -11)
    house = rect(x - 9.0, x + 9.0, z - 8.0, z + 6.0)
    coral = (ROCK, ROCK_LIGHT, "#c08f5a", ROCK_DARK)
    slab(b, rect(x - 10.0, x + 10.0, z - 9.0, z + 7.0), y + 0.4, 0.6, ROCK_DARK)
    salt_house(b, house, y + 0.4, 9.6, floor=TIMBER, accent=CORAL, colours=coral, ceiling=True, roof=TIMBER_DARK, lights=WARM,
               t=1.4, band=1.7, doors={"z+": [(x - 3.0, x + 3.0, y + 8.8)]},
               windows={"x+": [(z - 4.0, z + 2.0, y + 3.6, y + 7.6)], "x-": [(z - 4.0, z + 2.0, y + 3.6, y + 7.6)]})
    for k in range(4):
        slab(b, rect(x - 10.6 + k * 2.4, x + 10.6 - k * 2.4, z - 9.8 + k * 1.9, z + 7.8 - k * 1.9), y + 12.2 + k * 1.3, 1.3,
             THATCH if k % 2 else "#d0a24a")
    fy = y + 0.8
    bx(b, x - 7.4, x - 4.2, fy, fy + 1.5, z - 6.2, z + 0.4, TIMBER_DARK)                 # the bunk
    bx(b, x - 7.2, x - 4.4, fy + 1.5, fy + 2.1, z - 6.0, z + 0.2, "#e84a6a", studs=True)
    bx(b, x - 7.0, x - 4.6, fy + 2.1, fy + 2.5, z - 6.0, z - 4.4, WHITE)
    bx(b, x + 3.6, x + 7.0, fy, fy + 2.6, z - 6.2, z - 3.4, IRON, material="metal")          # the stove and its pipe
    b.cyl([x + 5.3, fy + 8.6, z - 4.8], [0.9, 12.0, 0.9], IRON, material="metal")
    note("smoke", x + 5.3, fy + 14.8, z - 4.8)
    bx(b, x + 2.4, x + 5.6, fy + 2.4, fy + 2.8, z + 0.6, z + 3.8, TIMBER)                   # the table and the book
    bx(b, x + 3.6, x + 4.4, fy, fy + 2.4, z + 1.8, z + 2.6, TIMBER_DARK)
    b.box([x + 4.0, fy + 2.86, z + 2.2], [1.8, 0.12, 1.3], WHITE, collide=False)
    # the lookout: a rail of cactus wood, a telescope, the flag of the island
    lx, lz = centre(-9, -9)
    ly = _plate_top((-9, -9))
    for k in range(4):
        b.box([lx - 7.0 + k * 4.4, ly + 1.7, lz + 9.0], [0.7, 3.4, 0.7], TIMBER_PALE)
    bx(b, lx - 7.4, lx + 6.6, ly + 2.9, ly + 3.4, lz + 8.75, lz + 9.25, TIMBER_PALE)
    b.cyl([lx, ly + 1.7, lz + 6.4], [0.9, 3.4, 0.9], BRASS, material="metal")
    b.box([lx, ly + 4.0, lz + 7.2], [0.9, 0.9, 4.0], BRASS, r=[0.08, 0.0, 0.0], collide=False, material="metal")
    b.mark("perch", lx, ly, lz + 4.0)
    px, pz = centre(-11, -9)
    b.cyl([px, _plate_top((-11, -9)) + 9.0, pz], [0.6, 18.0, 0.6], TIMBER_PALE)
    note("flags", px, _plate_top((-11, -9)) + 16.0, pz, 7.0, 4.0, 0, CACTUS)
    b.landmark(-182.0, -186.0, "Cardon Island")
    b.landmark(x, z, "the keeper's hut")


# ===================================================== the engines' rest
NORTH_ROAD, NORTH_Y = rect(-262.0, -140.0, 150.0, 172.0), 5.5
SOUTH_ROAD, SOUTH_Y = rect(-266.0, -126.0, 205.0, 249.0), 6.0
BEHEMOTH = (-262.0, -194.0, 226.0)       # the great boiler: from, to, and the middle of it across


def _wheel(b: ArenaArea, x: float, y: float, z: float, d: float, colour: str, hub: str, t: float = 0.5) -> None:
    """A driving wheel on its edge: tyre, spokes, hub (looking along z)."""
    turn = [math.pi / 2.0, 0.0, 0.0]
    b.cyl([x, y, z], [d, t, d], colour, r=turn, collide=False, material="metal")
    b.cyl([x, y, z], [d * 0.8, t + 0.12, d * 0.8], RUST_DARK, r=turn, collide=False)
    for k in range(4):
        b.box([x, y, z], [d * 0.84, 0.34, t + 0.3], colour, r=[0.0, 0.0, k * math.pi / 4.0 + 0.2], collide=False, material="metal")
    b.cyl([x, y, z], [d * 0.24, t + 0.5, d * 0.24], hub, r=turn, collide=False, material="metal")


def _road(b: ArenaArea, x0: float, x1: float, z: float, y: float) -> None:
    """A siding: sleepers gone grey, two rusty rails."""
    n = int((x1 - x0) / 3.4)
    for k in range(n):
        b.box([x0 + (k + 0.5) * (x1 - x0) / n, y + 0.12, z], [1.0, 0.24, 5.0], "#a08a78", collide=False)
    for s in (-1, 1):
        bx(b, x0, x1, y + 0.2, y + 0.45, z + s * 1.7 - 0.2, z + s * 1.7 + 0.2, RUST_LIGHT, collide=False, material="metal")


def _dead_engine(b: ArenaArea, x: float, z: float, y: float, f: float, body: str, tank: str, mural: str, number: str,
                 wheels: Sequence[float] = (-6.4, -1.4, 3.6), stack: float = 4.4) -> None:
    """A tank engine that will not run again: frame, drivers, a boiler with
    planks laid along the top of it, side tanks somebody has painted, an
    open cab you can stand in.  ``f`` is the way it faces along x."""
    def at(u0: float, u1: float) -> Tuple[float, float]:
        return tuple(sorted((x + f * u0, x + f * u1)))
    y0 = y + 0.45
    a, c = at(-12.0, 11.0)
    bx(b, a, c, y0 + 1.5, y0 + 2.7, z - 2.2, z + 2.2, RUST_DARK)
    a, c = at(-9.6, 8.6)
    bx(b, a, c, y0, y0 + 1.5, z - 1.9, z + 1.9, "#5a2c1a")                       # what the wheels hang from
    for u in wheels:
        for s in (-1, 1):
            _wheel(b, x + f * u, y0 + 2.1, z + s * 2.6, 4.2, body, tank)
    for s in (-1, 1):
        b.box([x + f * (wheels[0] + wheels[-1]) / 2.0, y0 + 1.5, z + s * 3.05], [abs(wheels[-1] - wheels[0]) + 1.4, 0.4, 0.2], IRON,
              collide=False, material="metal")
        _wheel(b, x + f * 8.4, y0 + 1.2, z + s * 2.4, 2.4, body, tank)
    # the boiler, solid inside its round; its bands; the smokebox and door
    lay = [0.0, 0.0, math.pi / 2.0]
    b.cyl([x + f * 1.6, y0 + 5.2, z], [5.0, 14.4, 5.0], body, r=lay, collide=False, material="metal")
    a, c = at(-5.4, 11.4)
    bx(b, a, c, y0 + 2.7, y0 + 7.4, z - 1.9, z + 1.9, RUST_DARK)
    for u in (-4.0, 0.4, 4.8):
        b.cyl([x + f * u, y0 + 5.2, z], [5.2, 0.4, 5.2], RUST_LIGHT, r=lay, collide=False, material="metal")
    b.cyl([x + f * 10.2, y0 + 5.2, z], [5.3, 3.0, 5.3], "#4a3a34", r=lay, collide=False, material="metal")
    b.cyl([x + f * 11.8, y0 + 5.2, z], [3.8, 0.4, 3.8], RUST_LIGHT, r=lay, collide=False, material="metal")
    b.box([x + f * 12.05, y0 + 5.2, z], [0.2, 0.5, 3.4], IRON, collide=False, material="metal")
    b.box([x + f * 11.9, y0 + 8.3, z], [1.1, 1.3, 1.3], IRON, collide=False, material="metal")
    # the planks along the top: the way everybody goes who does not want to be seen from the line
    a, c = at(-5.2, 8.0)
    bx(b, a, c, y0 + 7.4, y0 + 7.9, z - 1.4, z + 1.4, TIMBER_PALE, studs=True)
    b.cyl([x + f * 9.8, y0 + 7.4 + stack / 2.0, z], [1.9, stack, 1.9], "#4a3a34", material="metal")
    b.cyl([x + f * 9.8, y0 + 7.4 + stack, z], [2.6, 0.5, 2.6], RUST_LIGHT, material="metal")
    # side tanks, and what became of them
    for s in (-1, 1):
        a, c = at(-5.6, 6.4)
        z0, z1 = sorted((z + s * 1.9, z + s * 3.6))
        bx(b, a, c, y0 + 2.7, y0 + 6.9, z0, z1, tank)
        painted(b, x + f * 0.4, y0 + 4.8, z + s * 3.68, 11.0, 3.8, mural, "z+" if s > 0 else "z-", tank, 0.2)
    # the cab: two sides with a hole to lean out of, a roof, no doors
    a, c = at(-12.0, -5.6)
    for s in (-1, 1):
        z0, z1 = sorted((z + s * 2.9, z + s * 3.5))
        u0, u1 = at(-10.6, -7.2)
        bx(b, a, c, y0 + 2.7, y0 + 5.0, z0, z1, body)
        bx(b, a, c, y0 + 8.4, y0 + 9.8, z0, z1, body)
        for p, q in ((a, u0), (u1, c)):
            bx(b, p, q, y0 + 5.0, y0 + 8.4, z0, z1, body)
    bx(b, a - 0.8, c + 0.4, y0 + 9.8, y0 + 10.4, z - 4.1, z + 4.1, RUST_LIGHT, studs=True)
    ca, cc = at(-6.2, -5.6)
    bx(b, ca, cc, y0 + 2.7, y0 + 9.8, z - 2.9, z + 2.9, RUST_DARK)
    b.box([x - f * 5.9 - f * 0.45, y0 + 5.0, z], [0.3, 2.2, 2.6], "#2a1a14", collide=False)
    b.box([x - f * 11.6, y0 + 9.0, z + 3.62], [2.2, 1.0, 0.1], BRASS, collide=False, decal=sign_decal(number, BRASS, INK, 2.2))
    bx(b, x + f * 11.0 - 0.5, x + f * 11.0 + 0.5, y0 + 1.3, y0 + 3.0, z - 3.0, z + 3.0, RUST_LIGHT)    # the buffer beam
    keep(x - 14.0, x + 14.0, z - 5.0, z + 5.0)


def _behemoth(b: ArenaArea) -> None:
    """The Behemoth: the boiler of the biggest engine ever sent out here,
    too heavy for the salt.  Somebody cut doors in both its ends.  You can
    walk through it, or along the top of it."""
    x0, x1, z = BEHEMOTH
    y = SOUTH_Y
    bands = (RUST, "#b5623a", RUST, "#9c4e2c")
    n = 8
    for k in range(n):
        a, c = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n
        colour = bands[k % 4]
        for s in (-1.0, 1.0):
            holes = [(a + 2.0, c - 2.2, y + 4.0, y + 8.0)] if k in (1, 4, 6) else ([(a + 3.0, c - 2.8, y + 3.2, y + 5.6)] if k == 3 else [])
            z0, z1 = z + s * 6.6, z + s * 7.8
            strata(b, "x", (z0 + z1) / 2.0, 1.2, a, c, y, y + 9.4, holes, band=9.4, colours=(colour,), relief=0.0, material="metal")
            # the belly of it, a skin proud of the side
            for p, q in ((y + 0.6, y + 2.8), (y + 8.2, y + 9.2)):
                w0, w1 = sorted((z + s * 7.8, z + s * 8.5))
                bx(b, a, c, p, q, w0, w1, colour, material="metal")
            w0, w1 = sorted((z + s * 4.2, z + s * 7.2))
            bx(b, a, c, y + 9.4, y + 10.8, w0, w1, colour, material="metal")
        bx(b, a, c, y + 10.8, y + 12.2, z - 4.6, z + 4.6, bands[(k + 1) % 4], studs=True, material="metal")
        # the bands riveted round it
        for s in (-1.0, 1.0):
            w0, w1 = sorted((z + s * 7.8, z + s * 8.9))
            bx(b, a - 0.4, a + 0.4, y, y + 9.8, w0, w1, RUST_LIGHT, material="metal")
            for q in range(4):
                b.box([a, y + 1.4 + q * 2.4, z + s * 9.0], [0.5, 0.5, 0.3], RUST_DARK, collide=False, material="metal")
        bx(b, a - 0.4, a + 0.4, y + 12.2, y + 12.5, z - 4.8, z + 4.8, RUST_LIGHT, material="metal")
    slab(b, rect(x0 + 0.2, x1 - 0.2, z - 6.6, z + 6.6), y + 0.5, 0.5, "#c89a78", studs=True)
    # its ends: the firebox door, the smokebox door swung open on its hinge
    for x, out in ((x0, -1.0), (x1, 1.0)):
        w0, w1 = sorted((x, x + out * 1.4))
        strata(b, "z", (w0 + w1) / 2.0, 1.4, z - 7.8, z + 7.8, y, y + 10.8, [(z - 4.2, z + 4.2, y - 1.0, y + 9.0)], band=11.0,
               colours=("#6a3a26",), relief=0.0, material="metal")
        for s in (-1.0, 1.0):
            for q in range(5):
                b.box([x + out * 1.5, y + 1.2 + q * 2.0, z + s * 6.2], [0.3, 0.6, 0.6], RUST_LIGHT, collide=False, material="metal")
    b.cyl([x1 + 4.4, y + 5.0, z - 7.4], [9.6, 0.7, 9.6], RUST, r=[math.pi / 2.0, 0.35, 0.0], collide=False, material="metal")
    b.cyl([x1 + 4.4, y + 5.0, z - 7.2], [3.0, 1.0, 3.0], BRASS, r=[math.pi / 2.0, 0.35, 0.0], collide=False, material="metal")
    bx(b, x1 + 1.4, x1 + 7.6, y, y + 8.6, z - 8.6, z - 6.6, RUST, alpha=0.0)
    steps(b, "x", x1 + 3.6, x1 + 1.4, z - 4.2, z + 4.2, y, y + 0.5, RUST_LIGHT, fill=y - 0.3)
    steps(b, "x", x0 - 3.6, x0 - 1.4, z - 4.2, z + 4.2, y, y + 0.5, RUST_LIGHT, fill=y - 0.3)
    # chimney, dome, the wheels it never turned
    b.cyl([x1 - 8.0, y + 16.4, z], [5.6, 8.4, 5.6], "#4a3a34", material="metal")
    b.cyl([x1 - 8.0, y + 20.8, z], [7.4, 1.2, 7.4], RUST_LIGHT, material="metal")
    b.cyl([x0 + 26.0, y + 13.6, z], [5.0, 2.8, 5.0], BRASS, material="metal")
    b.sphere([x0 + 26.0, y + 15.0, z], [5.0, 3.4, 5.0], BRASS, material="metal")
    for u in (x0 + 9.0, x0 + 22.0, x0 + 35.0):
        _wheel(b, u, y + 5.4, z + 9.9, 10.6, RUST_LIGHT, BRASS, 0.9)
    bx(b, x0 + 3.0, x0 + 41.0, y, y + 1.0, z + 9.0, z + 10.8, RUST_DARK)
    bx(b, x0 + 3.0, x0 + 41.0, y + 1.0, y + 10.6, z + 9.3, z + 10.5, RUST, alpha=0.0)
    board(b, x0 + 34.0, y + 8.7, z - 8.9, 16.0, 2.6, "BEHEMOTH", "z-", BRASS, "#3a1c10")
    # up on top: steps from the yard at its west end, a rope rail
    top = y + 12.2
    steps(b, "x", x0 - 1.6, x0 + 18.4, z - 14.4, z - 9.4, y, top, TIMBER_PALE, rise=1.4, fill=y)
    slab(b, rect(x0 + 18.4, x0 + 23.6, z - 14.4, z - 4.6), top, 1.0, TIMBER_PALE, studs=True)
    b.mark("perch", x0 + 40.0, top, z)
    # inside: lamps on a wire, somebody's pictures, a camp chair
    for k in range(5):
        u = x0 + 7.0 + k * 13.4
        b.box([u, y + 10.4, z], [0.16, 0.8, 0.16], IRON, collide=False)
        b.box([u, y + 9.7, z], [1.0, 0.9, 1.0], WARM, collide=False, material="neon")
    for k, dec in enumerate(("ww_mural2", "ww_mural4", "ww_mural1")):
        painted(b, x0 + 13.0 + k * 21.0, y + 5.6, z + 6.45, 7.0, 6.2, dec, "z-", WHITE, 0.3)
        painted(b, x0 + 21.6 + k * 17.0, y + 5.6, z - 6.45, 6.0, 6.2, ("ww_mural3", "ww_mural5", "ww_mural2")[k], "z+", WHITE, 0.3)
    keep(x0 - 6.0, x1 + 9.0, z - 15.0, z + 12.0)


def _crane(b: ArenaArea) -> None:
    """The yard's travelling crane, seized for good astride the line: up a
    stair on the north leg, over the rails in the open, down onto the
    Behemoth."""
    x, y = -178.0, 23.0
    for z, foot in ((177.0, NORTH_Y), (207.0, SOUTH_Y)):
        for s in (-1.0, 1.0):
            bx(b, x + s * 4.4 - 0.7, x + s * 4.4 + 0.7, foot - 0.4, y - 1.2, z - 0.9, z + 0.9, RUST)
            for k in range(3):
                a = foot + 1.0 + k * 5.0
                beam(b, [x - s * 4.4, a, z], [x + s * 4.4, a + 5.0, z], 0.5, 0.5, RUST_LIGHT, material="metal")
        bx(b, x - 5.4, x + 5.4, foot - 0.4, foot + 1.2, z - 1.8, z + 1.8, IRON, material="metal")
    bx(b, x - 3.0, x + 3.0, y - 1.2, y, 166.0, 219.0, RUST_LIGHT, studs=True)
    for s in (-1.0, 1.0):
        # the girders, and a rail you can shoot over
        bx(b, x + s * 3.3 - 0.4, x + s * 3.3 + 0.4, y - 2.2, y + 1.0, 166.0, 219.0, RUST)
        for k in range(12):
            z0 = 167.0 + k * 4.4
            b.box([x + s * 3.3, y + 2.1, z0], [0.4, 2.4, 0.4], RUST_DARK, material="metal")
        bx(b, x + s * 3.3 - 0.25, x + s * 3.3 + 0.25, y + 3.2, y + 3.6, 166.6, 216.0, YELLOW, material="metal")
    # the stair up the north side, along the lake
    steps(b, "x", x - 28.4, x - 3.0, 160.6, 166.0, NORTH_Y, y, RUST_LIGHT, rise=1.45, fill=NORTH_Y)
    slab(b, rect(x - 3.0, x + 3.0, 160.6, 166.0), y, 1.2, RUST_LIGHT, studs=True)
    bx(b, x + 3.0, x + 3.5, y - 0.6, y + 3.0, 160.6, 166.0, YELLOW, material="metal")
    bx(b, x - 3.0, x + 3.5, y - 0.6, y + 3.0, 160.1, 160.6, YELLOW, material="metal")
    # and down again on the south, by way of the Behemoth's back
    steps(b, "x", BEHEMOTH[1] - 5.0, x - 3.6, 219.0, 224.6, SOUTH_Y + 12.2, y, RUST_LIGHT, rise=1.4, fill=SOUTH_Y + 11.4)
    slab(b, rect(x - 3.6, x + 3.6, 219.0, 224.6), y, 1.2, RUST_LIGHT, studs=True)
    bx(b, x + 2.8, x + 3.6, SOUTH_Y, y - 1.2, 222.6, 223.4, RUST)
    bx(b, x - 3.6, x + 3.6, y, y + 3.0, 224.1, 224.6, YELLOW, material="metal")
    bx(b, x + 3.1, x + 3.6, y, y + 3.0, 219.4, 224.1, YELLOW, material="metal")
    note("hook", x, y - 2.2, 200.6 + 9.4)
    b.mark("perch", x, y, 178.0)
    keep(x - 30.0, x + 6.0, 158.0, 168.0)
    keep(x - 7.0, x + 7.0, 172.0, 180.0)
    keep(x - 7.0, x + 7.0, 203.0, 226.0)


YELLOW = "#f2c230"


def _coach(b: ArenaArea) -> None:
    """A dining car that never served a second sitting: walk in at one end
    and out at the other, the tables laid under the dust."""
    x0, x1, z, y = -171.0, -131.0, 238.0, SOUTH_Y + 1.6
    for u in (x0 + 6.0, x1 - 6.0):
        for s in (-1, 1):
            for d in (-2.0, 2.0):
                _wheel(b, u + d, SOUTH_Y + 1.5, z + s * 3.4, 2.7, RUST, IRON)
        bx(b, u - 4.0, u + 4.0, SOUTH_Y + 0.4, y - 0.4, z - 3.0, z + 3.0, RUST_DARK)
    bx(b, x0 - 3.0, x1 + 3.0, y - 0.4, y + 0.4, z - 4.8, z + 4.8, TIMBER_DARK, studs=True)
    wins = [(x0 + 3.0 + k * 7.2, x0 + 8.2 + k * 7.2, y + 3.6, y + 7.2) for k in range(5)]
    for s in (-1.0, 1.0):
        strata(b, "x", z + s * 4.4, 0.8, x0, x1, y + 0.4, y + 9.4, wins, band=3.2, colours=("#2f7a72", "#e8dcc0", "#2f7a72"), relief=0.0)
        for a, c, p, q in wins:
            if (a + s) % 3 > 1.0:
                pane(b, "x", z + s * 4.4, a, c, p, q)
    for x in (x0, x1):
        strata(b, "z", x + (0.4 if x == x0 else -0.4), 0.8, z - 4.0, z + 4.0, y + 0.4, y + 9.4, [(z - 2.6, z + 2.6, y, y + 8.8)], band=9.4,
               colours=("#2f7a72",), relief=0.0)
    bx(b, x0 - 2.4, x1 + 2.4, y + 9.4, y + 10.0, z - 5.0, z + 5.0, RUST_LIGHT, studs=True)
    bx(b, x0 + 2.0, x1 - 2.0, y + 10.0, y + 11.0, z - 2.6, z + 2.6, RUST, studs=True)
    for k in range(5):
        u = x0 + 5.6 + k * 7.2
        bx(b, u - 1.3, u + 1.3, y + 0.4, y + 3.0, z - 4.0, z - 1.9, TIMBER)
        b.box([u, y + 3.06, z - 2.9], [2.9, 0.14, 2.3], WHITE, collide=False)
        b.cyl([u, y + 3.3, z - 2.9], [0.8, 0.3, 0.8], "#cfe2ee", collide=False)
        b.box([u, y + 9.1, z], [1.0, 0.6, 1.0], WARM, collide=False, material="neon")
    for x, out in ((x0 - 3.0, -1.0), (x1 + 3.0, 1.0)):
        steps(b, "x", x + out * 3.2, x, z - 3.0, z + 3.0, SOUTH_Y, y + 0.4, TIMBER_PALE, fill=SOUTH_Y - 0.2)
    board(b, (x0 + x1) / 2.0, y + 8.3, z - 5.0, 15.0, 1.5, "DINING CAR ~ SECOND SITTING", "z-", "#e8dcc0", "#2f5a54")
    keep(x0 - 8.0, x1 + 8.0, z - 6.0, z + 6.0)


def _engines(b: ArenaArea, rng: random.Random) -> None:
    """The Engines' Rest: where the company left what the salt had eaten.
    Two roads of dead engines either side of the line, painted by whoever
    came by with a brush."""
    for area, y in ((NORTH_ROAD, NORTH_Y), (SOUTH_ROAD, SOUTH_Y)):
        bx(b, area[0], area[1], 0.0, y - 0.5, area[2], area[3], "#d9b596")
        bx(b, area[0] + 0.2, area[1] - 0.2, y - 0.5, y, area[2] + 0.2, area[3] - 0.2, "#e9cdb4", studs=True)
    _road(b, -260.0, -142.0, 157.0, NORTH_Y)
    _road(b, -166.0, -128.0, 214.0, SOUTH_Y)
    _road(b, -175.0, -128.0, 238.0, SOUTH_Y)
    _dead_engine(b, -243.0, 157.0, NORTH_Y, 1.0, RUST, "#c9a24a", "ww_mural2", "No 3")
    _dead_engine(b, -152.0, 157.0, NORTH_Y, -1.0, "#a34a30", "#3a8a86", "ww_mural3", "No 7", stack=2.6)
    _dead_engine(b, -145.0, 214.0, SOUTH_Y, 1.0, "#8e4a2c", "#4a7ab0", "ww_mural1", "No 11")
    _behemoth(b)
    _crane(b)
    _coach(b)
    # a tender on its own, and planks from roof to roof
    x, z, y = -219.0, 157.0, NORTH_Y
    bx(b, x - 7.0, x + 7.0, y + 1.6, y + 6.6, z - 3.2, z + 3.2, "#b5623a")
    bx(b, x - 7.4, x + 7.4, y + 6.6, y + 7.2, z - 3.6, z + 3.6, RUST_LIGHT, studs=True)
    bx(b, x - 6.0, x + 6.0, y + 0.4, y + 1.6, z - 2.2, z + 2.2, RUST_DARK)
    for u in (-4.4, 0.0, 4.4):
        for s in (-1, 1):
            _wheel(b, x + u, y + 1.6, z + s * 2.9, 2.8, RUST, IRON)
    painted(b, x, y + 4.1, z - 3.3, 12.0, 4.4, "ww_mural5", "z-", WHITE, 0.2)
    painted(b, x, y + 4.1, z + 3.3, 12.0, 4.4, "ww_mural5", "z+", WHITE, 0.2)
    bx(b, -236.0, -226.2, y + 7.95, y + 8.35, z - 1.3, z + 1.3, TIMBER_PALE, studs=True)
    keep(x - 8.0, x + 8.0, z - 4.0, z + 4.0)
    # boxes to climb up by, wheels leaning, a signal that says stop
    for bxx, bz, h, yy in ((-254.5, 163.4, 3.4, NORTH_Y), (-250.6, 163.8, 6.4, NORTH_Y), (-160.0, 164.4, 3.6, NORTH_Y), (-131.0, 220.0, 3.4, SOUTH_Y),
                           (-131.4, 216.0, 6.2, SOUTH_Y)):
        bx(b, bxx - 1.9, bxx + 1.9, yy, yy + h, bz - 1.9, bz + 1.9, TIMBER if h < 4 else TIMBER_PALE, studs=True)
    for wx, wz, d in ((-268.0, 188.0, 7.0), (-141.0, 206.8, 5.0), (-120.0, 160.0, 6.0)):
        wy = SOUTH_Y if wz > 205.0 else ground_at(wx, wz)
        _wheel(b, wx, wy + d / 2.0, wz, d, RUST_LIGHT, RUST, 0.8)
        bx(b, wx - d * 0.36, wx + d * 0.36, wy, wy + d, wz - 0.4, wz + 0.4, RUST, alpha=0.0)
        keep(wx - 4.0, wx + 4.0, wz - 3.0, wz + 3.0)
    b.cyl([-206.0, ground_at(-206.0, 178.0) + 8.0, 178.0], [0.9, 16.0, 0.9], IRON, material="metal")
    note("signal", -206.0, ground_at(-206.0, 178.0) + 14.6, 178.0)
    signpost(b, -128.0, 196.5, "THE ENGINES' REST ~ PLEASE LET THEM", "z-", 13.0, 2.6)
    signpost(b, -196.0, 146.0, "NEXT TRAIN: 1947", "z-", 10.0, 2.4)
    note("artist", -204.0, NORTH_Y, 163.2, math.pi)
    b.landmark(-190.0, 186.0, "the Engines' Rest")
    b.landmark(-228.0, 226.0, "the Behemoth")


# ===================================================== the grand saline
F1 = 25.0                       # the first floor (and the walks over the nave)
F2 = 36.0                       # the roofs of the two wings
NAVE = (-209.0, -175.0)         # the walls either side of the nave
MIDLINE = -192.0
STAIR_N = rect(202.0, 224.0, -236.0, -229.0)       # up, in the north wing
STAIR_S = rect(202.0, 224.0, -159.0, -152.0)       # up, in the south wing
ROOF_N = rect(176.0, 192.0, -236.0, -230.0)        # the first floor to the roof
ROOF_S = rect(170.0, 186.0, -158.0, -152.0)
BATH_STAIR = rect(192.0, 224.0, -228.0, -220.0)    # down to the baths
BATH_HOLE = rect(207.0, 224.0, -228.0, -220.0)     # ... as much of it as the floor is cut away for
SALTY = (SALT, "#f4ead9", "#fdfaf4", BLUSH, "#f8f1e4", FROST)


def _stair_open(b: ArenaArea, axis: str, near: float, far: float, lo: float, hi: float, y0: float, y1: float, colour: str,
                rise: float = 1.5, thick: float = 1.6) -> None:
    """A stair with air under it: treads as thick as a step and a bit."""
    n = max(1, int(math.ceil(abs(y1 - y0) / rise - 1e-6)))
    for k in range(n):
        a, c = near + (far - near) * k / n, near + (far - near) * (k + 1) / n
        top = y0 + (y1 - y0) * (k + 1) / n
        low = max(min(y0, y1) - 0.2, top - thick - abs(y1 - y0) / n)
        if axis == "x":
            bx(b, a, c, low, top, lo, hi, colour, studs=True)
        else:
            bx(b, lo, hi, low, top, a, c, colour, studs=True)


def _arch(b: ArenaArea, axis: str, at: float, t: float, mid: float, half: float, top: float, colours: Sequence[str],
          steps_: int = 4, drop: float = 6.0) -> None:
    """The stepped haunches that turn a square opening into an arch, and the
    painted stones round it."""
    for k in range(steps_):
        w = half * (0.44 - 0.11 * k)
        y1, y0 = top - drop * k / steps_, top - drop * (k + 1) / steps_
        for s in (-1.0, 1.0):
            a, c = sorted((mid + s * half, mid + s * (half - w)))
            if axis == "z":
                bx(b, at - t / 2.0 + 0.1, at + t / 2.0 - 0.1, y0, y1, a, c, colours[0])
            else:
                bx(b, a, c, y0, y1, at - t / 2.0 + 0.1, at + t / 2.0 - 0.1, colours[0])


def _voussoirs(b: ArenaArea, x: float, out: float, y0: float, top: float, half: float, colours: Sequence[str]) -> None:
    """Coloured stones round the great arch the line goes in by, proud of
    the wall."""
    n = 7
    for k in range(n):
        a, c = y0 + (top - y0) * k / n, y0 + (top - y0) * (k + 1) / n
        for s in (-1.0, 1.0):
            z0, z1 = sorted((MIDLINE + s * half, MIDLINE + s * (half + (2.6 if k % 2 else 1.9))))
            w0, w1 = sorted((x, x + out * 0.7))
            bx(b, w0, w1, a, c, z0, z1, colours[k % 2])
    m = 9
    for k in range(m):
        a, c = MIDLINE - half - 2.6 + (2 * half + 5.2) * k / m, MIDLINE - half - 2.6 + (2 * half + 5.2) * (k + 1) / m
        w0, w1 = sorted((x, x + out * (0.9 if k == m // 2 else 0.7)))
        bx(b, w0, w1, top, top + (3.0 if k == m // 2 else 2.2), a, c, colours[k % 2])


def _shell(b: ArenaArea) -> None:
    """The hotel's walls, floors and roofs."""
    x0, x1, z0, z1 = HOTEL
    y = HOTEL_Y
    zn, zs = NAVE
    # what it stands on, cut away for the stair to the baths
    WELLS.append(BATH_STAIR)
    pad = rect(x0 - 5.0, x1 + 5.0, z0 - 5.0, z1 + 5.0)
    for piece in carve(pad, [BATH_STAIR]):
        bx(b, piece[0], piece[1], 0.0, y - 0.5, piece[2], piece[3], IVORY)
    for piece in carve(pad, [BATH_HOLE]):
        slab(b, piece, y, 0.5, CREAM, studs=True)
    for hole in carve(BATH_STAIR, [BATH_HOLE]):
        bx(b, hole[0], hole[1], y - 1.4, y - 0.5, hole[2], hole[3], IVORY)
    # the ends, each with its great arch, the rose window over it
    for x, face in ((x0 + 1.0, -1.0), (x1 - 1.0, 1.0)):
        holes = [(MIDLINE - 10.0, MIDLINE + 10.0, y - 1.0, 23.6), (MIDLINE - 6.5, MIDLINE + 6.5, 29.6, 40.6)]
        for a in (-233.0, -221.0):
            holes += [(a, a + 7.0, 13.6, 20.6), (a, a + 7.0, 28.6, 33.4)]
        for a in ((-171.0, -161.0) if face > 0 else (-172.5,)):
            holes += [(a, a + 7.0, 13.6, 20.6), (a, a + 7.0, 28.6, 33.4)]
        strata(b, "z", x, 2.0, z0, z1, y, 35.0, [h for h in holes], colours=SALTY, band=2.9)
        strata(b, "z", x, 2.0, zn - 1.0, zs + 1.0, 35.0, 44.6, holes, colours=SALTY, band=2.9, phase=3)
        out = x + face * 1.0
        for a, c, sill, top in holes[2:]:
            pane(b, "z", x, a, c, sill, top, "#9fe0e6", 0.5)
            _sill(b, "z", out, face, a, c, sill, top, TURQUOISE, sill < 20.0)
        _voussoirs(b, out, face, y, 23.6, 10.0, (TURQUOISE, WHITE))
        _arch(b, "z", x, 2.0, MIDLINE, 10.0, 23.6, (CREAM,), 4, 6.4)
        for f2, off in (("x-", -0.25), ("x+", 0.25)):
            painted(b, x + off, 35.1, MIDLINE, 13.0, 11.0, "ww_rose", f2, "#ffe9b8", 0.4)
        letters(b, out, 27.3, MIDLINE, "THE GRAND SALINE", 2.35, "#1d3a5c", "#ffe9b8", "x-" if face < 0 else "x+", 0.5)
        # pilasters running the height of it, a cornice
        for zz in (z0 + 1.2, zn - 1.6, zs + 1.6, z1 - 1.2):
            w0, w1 = sorted((out, out + face * 0.8))
            bx(b, w0, w1, y, 35.0, zz - 1.2, zz + 1.2, WHITE)
        w0, w1 = sorted((out, out + face * 1.1))
        for a, c in ((z0, zn - 3.0), (zs + 3.0, z1)):
            bx(b, w0, w1, 23.8, 24.8, a, c, TURQUOISE)
        note("banner", out + face * 1.3, 22.0, MIDLINE - 14.6, 12.0, 3.4, face, "ww_banner")
        note("banner", out + face * 1.3, 22.0, MIDLINE + 14.6, 12.0, 3.4, face, "ww_banner")
    # the long sides
    for z, face, doors in ((z0 + 1.0, -1.0, ()), (z1 - 1.0, 1.0, ((180.0, 192.0),))):
        holes = [(a, c, y - 1.0, 21.0) for a, c in doors]
        lows = (168.4, 186.0, 196.0) if face < 0 else (168.0, 195.0)
        for a in lows:
            holes.append((a, a + 8.0, 13.0, 20.6))
        for a in ((155.0, 166.0, 184.0, 196.0) if face < 0 else (156.0, 189.0, 196.0)):
            holes.append((a, a + 6.0, 28.6, 33.4))
        strata(b, "x", z, 2.0, x0 + 2.0, x1 - 2.0, y, 35.0, holes, colours=SALTY, band=2.9, phase=1)
        out = z + face * 1.0
        for a, c, sill, top in holes[len(doors):]:
            pane(b, "x", z, a, c, sill, top, "#9fe0e6", 0.5)
            _sill(b, "x", out, face, a, c, sill, top, TURQUOISE, True)
        for a, c in doors:
            _frame(b, "x", z, 2.8, a, c, y, 21.0, TURQUOISE)
            slab(b, rect(a, c, z - 1.0, z + 1.0), y + 0.4, 0.4, TURQUOISE)
        for xx in (x0 + 1.2, 178.0, 204.0, x1 - 1.2):
            w0, w1 = sorted((out, out + face * 0.8))
            bx(b, xx - 1.2, xx + 1.2, y, 35.0, w0, w1, WHITE)
        w0, w1 = sorted((out, out + face * 1.1))
        bx(b, x0, x1, 23.8, 24.8, w0, w1, TURQUOISE)
    # the walls of the nave, below the walks and above them, and over the roofs
    low_n = [(155.0, 174.0, y - 1.0, 20.0), (185.0, 195.0, y - 1.0, 19.0), (206.0, 226.0, y - 1.0, 20.0)]
    low_s = [(155.0, 162.0, y - 1.0, 18.0), (170.0, 180.0, y - 1.0, 19.0), (190.0, 200.0, y - 1.0, 19.0), (206.0, 226.0, y - 1.0, 20.0)]
    up_n = [(161.0, 167.0, F1 - 1.0, 34.0), (187.0, 193.0, F1 - 1.0, 34.0), (208.0, 222.0, F1 - 1.0, 33.6)]
    up_s = [(159.0, 165.0, F1 - 1.0, 34.0), (189.0, 195.0, F1 - 1.0, 34.0), (208.0, 222.0, F1 - 1.0, 33.6)]
    clear = [(156.0 + k * 9.0, 161.0 + k * 9.0, 37.6, 40.4) for k in range(8)]
    for z, low, up in ((zn, low_n, up_n), (zs, low_s, up_s)):
        strata(b, "x", z, 1.6, x0 + 2.0, x1 - 2.0, y, 24.0, low, colours=SALTY, band=2.5, phase=2)
        strata(b, "x", z, 1.6, x0 + 2.0, x1 - 2.0, F1, 35.0, up, colours=SALTY, band=2.5, phase=4)
        strata(b, "x", z, 1.6, x0 + 2.0, x1 - 2.0, 35.0, 41.0, clear, colours=SALTY, band=3.0, phase=1)
        for a, c, sill, top in low:
            _frame(b, "x", z, 2.2, a, c, y - 0.4, top, TURQUOISE if c - a < 12 else WHITE)
        for a, c, sill, top in up:
            _frame(b, "x", z, 2.2, a, c, F1 - 0.4, top, CORAL if c - a < 8 else WHITE)
        for a, c, sill, top in clear:
            pane(b, "x", z, a, c, sill, top, "#ffe2a0", 0.55)
    # first floors: the wings and the walks over the nave's sides, a bridge at each end
    n_floor = carve(rect(x0 + 2.0, x1 - 2.0, z0 + 2.0, MIDLINE - 11.0), [STAIR_N])
    s_floor = carve(rect(x0 + 2.0, x1 - 2.0, MIDLINE + 11.0, z1 - 2.0), [STAIR_S])
    for piece in n_floor + s_floor + [rect(x0 + 2.0, x0 + 8.0, MIDLINE - 11.0, MIDLINE + 11.0), rect(x1 - 8.0, x1 - 2.0, MIDLINE - 11.0, MIDLINE + 11.0)]:
        slab(b, piece, F1, 1.0, "#f0e2cc", studs=True)
    for s in (-1.0, 1.0):
        _balustrade(b, "x", MIDLINE + s * 11.2, x0 + 8.0, x1 - 8.0, F1, 2.8, TURQUOISE)
        for xx in (x0 + 8.0, x1 - 8.0):
            pass
    _balustrade(b, "z", x0 + 7.8, MIDLINE - 11.0, MIDLINE + 11.0, F1, 2.8, TURQUOISE)
    _balustrade(b, "z", x1 - 7.8, MIDLINE - 11.0, MIDLINE + 11.0, F1, 2.8, TURQUOISE)
    # the columns that carry the walks
    for k in range(6):
        xx = 160.0 + k * 12.0
        for s in (-1.0, 1.0):
            zz = MIDLINE + s * 12.2
            bx(b, xx - 1.5, xx + 1.5, y, y + 1.0, zz - 1.5, zz + 1.5, TURQUOISE)
            for j in range(4):
                w = 1.0 if j % 2 else 0.85
                bx(b, xx - w, xx + w, y + 1.0 + j * 3.2, y + 1.0 + (j + 1) * 3.2, zz - w, zz + w, SALTY[(j + k) % 6])
            bx(b, xx - 1.5, xx + 1.5, y + 13.8, y + 15.0, zz - 1.5, zz + 1.5, WHITE)
    # roofs: the two wings flat and walked on, the nave a vault of salt with a ridge of glass
    for piece in carve(rect(x0 - 0.8, x1 + 0.8, z0 - 0.8, zn + 0.8), [ROOF_N]) + carve(rect(x0 - 0.8, x1 + 0.8, zs - 0.8, z1 + 0.8), [ROOF_S]):
        inside = piece
        slab(b, inside, F2, 1.0, "#f3e8d6", studs=True)
    for k, (w, h0) in enumerate(((17.8, 41.0), (13.6, 42.4), (9.2, 43.8))):
        inner = (13.0, 8.6, 0.0)[k]
        for s in (-1.0, 1.0):
            if k < 2:
                a, c = sorted((MIDLINE + s * inner, MIDLINE + s * w))
                bx(b, x0 + 2.0, x1 - 2.0, h0, h0 + 1.4, a, c, SALTY[k])
        if k == 2:
            bx(b, x0 + 2.0, x1 - 2.0, h0, h0 + 0.6, MIDLINE - w, MIDLINE + w, "#bfeaf0", material="glass", alpha=0.42)
    for k in range(9):
        xx = x0 + 6.0 + k * 8.5
        bx(b, xx - 0.4, xx + 0.4, 43.6, 44.8, MIDLINE - 9.4, MIDLINE + 9.4, TURQUOISE)
    # parapets, low enough to shoot over, and a turret with a dome at each corner but the tower's
    for z, face in ((z0, -1.0), (z1, 1.0)):
        for k in range(20):
            a = x0 + k * 4.0
            bx(b, a, a + 4.0, F2, F2 + (2.8 if k % 2 else 1.6), z - 0.5, z + 0.5, SALTY[k % 6])
    for x in (x0, x1):
        for lo, hi in ((z0 + 0.5, zn - 1.0), (zs + 1.0, z1 - 0.5)):
            n = int((hi - lo) / 4.0)
            for k in range(n):
                a, c = lo + (hi - lo) * k / n, lo + (hi - lo) * (k + 1) / n
                bx(b, x - 0.5, x + 0.5, F2, F2 + (2.8 if k % 2 else 1.6), a, c, SALTY[k % 6])
    for x, z in ((x0 + 5.0, z0 + 5.0), (x1 - 5.0, z0 + 5.0), (x1 - 5.0, z1 - 5.0)):
        bx(b, x - 4.6, x + 4.6, F2, F2 + 7.0, z - 4.6, z + 4.6, SALTY[2])
        bx(b, x - 5.2, x + 5.2, F2 + 7.0, F2 + 7.8, z - 5.2, z + 5.2, TURQUOISE)
        for s in (-1, 1):
            b.box([x, F2 + 3.8, z + s * 4.62], [3.2, 4.2, 0.1], "#2a6a8a", collide=False)
            b.box([x + s * 4.62, F2 + 3.8, z], [0.1, 4.2, 3.2], "#2a6a8a", collide=False)
        b.add("hemi", [x, F2 + 10.5, z], [9.6, 5.4, 9.6], TURQUOISE, collide=False)
        b.cone([x, F2 + 15.0, z], [1.2, 4.0, 1.2], GOLD, collide=False, material="metal")
    # the tower on the lake side, a clock on each face, its belvedere, its dome
    tx, tz = x0 + 8.0, z1 - 8.0
    strata(b, "x", tz - 7.0, 2.0, tx - 8.0, tx + 8.0, F2, 54.0, [(tx - 3.0, tx + 3.0, F2, F2 + 9.0)], colours=SALTY, band=2.9)
    strata(b, "x", tz + 7.0, 2.0, tx - 8.0, tx + 8.0, F2, 54.0, [], colours=SALTY, band=2.9)
    strata(b, "z", tx - 7.0, 2.0, tz - 6.0, tz + 6.0, F2, 54.0, [], colours=SALTY, band=2.9)
    strata(b, "z", tx + 7.0, 2.0, tz - 6.0, tz + 6.0, F2, 54.0, [], colours=SALTY, band=2.9)
    bx(b, tx - 8.8, tx + 8.8, 54.0, 55.2, tz - 8.8, tz + 8.8, TURQUOISE)
    for sx in (-1, 1):
        for sz in (-1, 1):
            bx(b, tx + sx * 6.6 - 1.2, tx + sx * 6.6 + 1.2, 55.2, 62.0, tz + sz * 6.6 - 1.2, tz + sz * 6.6 + 1.2, WHITE)
    bx(b, tx - 8.4, tx + 8.4, 62.0, 63.4, tz - 8.4, tz + 8.4, TURQUOISE)
    b.add("hemi", [tx, 67.6, tz], [15.6, 8.4, 15.6], CORAL, collide=False)
    b.cone([tx, 74.4, tz], [1.8, 6.0, 1.8], GOLD, collide=False, material="metal")
    b.sphere([tx, 58.4, tz], [5.0, 4.4, 5.0], BRASS, collide=False, material="metal")
    for facing, dx, dz in (("z+", 0.0, 8.1), ("x-", -8.1, 0.0), ("x+", 8.1, 0.0), ("z-", 0.0, -8.1)):
        painted(b, tx + dx, 49.6, tz + dz, 6.4, 6.4, "ww_clock", facing, WHITE, 0.3)
        note("hands", tx + dx * 1.03, 49.6, tz + dz * 1.03, {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2, "x-": -math.pi / 2}[facing], 2.6)


def _hotel_stairs(b: ArenaArea) -> None:
    x0, x1, z0, z1 = HOTEL
    y = HOTEL_Y + 0.4
    # up from the hall in each wing, and on up to the roof
    for well, lo, hi in ((STAIR_N, -236.0, -229.0), (STAIR_S, -159.0, -152.0)):
        _stair_open(b, "x", well[0], well[1], lo, hi, y, F1, "#f7eee0")
        edge = hi if lo < -200 else lo
        out = 1.0 if lo < -200 else -1.0
        _balustrade(b, "x", edge + out * 0.4, well[0], well[1] - 0.4, F1, 2.8, TURQUOISE)
        _balustrade(b, "z", well[0] - 0.4, lo + 0.2, hi - 0.2, F1, 2.8, TURQUOISE)
        for k in range(8):                      # the string and the rail beside the flight
            u = well[0] + 1.0 + k * 2.75
            h = y + (F1 - y) * (u - well[0]) / (well[1] - well[0])
            b.box([u, h + 2.4, edge + out * 0.4], [0.4, 3.6, 0.4], WHITE)
    for well, lo, hi, flip in ((ROOF_N, -236.0, -230.0, 1.0), (ROOF_S, -158.0, -152.0, 1.0)):
        _stair_open(b, "x", well[1], well[0], lo, hi, F1, F2, "#f7eee0")
        edge = hi if lo < -200 else lo
        out = 1.0 if lo < -200 else -1.0
        _balustrade(b, "x", edge + out * 0.4, well[0] + 0.2, well[1], F2, 2.8, TURQUOISE)
        _balustrade(b, "z", well[1] + 0.4, lo + 0.2, hi - 0.2, F2, 2.8, TURQUOISE)
    # and down to the baths, a parapet round the hole
    steps(b, "x", 224.0, 192.0, -228.0, -220.0, y, -14.0, "#cfe2ee", rise=1.5, fill=-15.0)
    slab(b, rect(224.0, 228.0, -228.0, -220.0), y, 0.4, "#f0e2cc")
    for z in (-228.5, -219.5):
        _balustrade(b, "x", z, 206.6, 224.0, y, 2.8, TURQUOISE)
    _balustrade(b, "z", 206.4, -228.0, -220.0, y, 2.8, TURQUOISE)
    for zz in (-228.0, -220.0):                 # its walls, from the floor of the baths to the hall's
        s = -1.0 if zz < -224 else 1.0
        w0, w1 = sorted((zz, zz + s * 1.2))
        for k in range(8):
            bx(b, 194.0, 225.2, -15.0 + k * 3.0, min(8.5, -15.0 + (k + 1) * 3.0), w0, w1, DEEP[min(4, k // 2)] if k < 6 else IVORY)
    bx(b, 224.0, 225.2, -15.0, 8.5, -228.0, -220.0, ICE)


def _bed(b: ArenaArea, x: float, y: float, z: float, f: float, blanket: str) -> None:
    """A bed carved from salt, head against z -+: the block, a mattress, a
    woven blanket, two pillows, a headboard."""
    bx(b, x - 3.6, x + 3.6, y, y + 1.3, z - 4.8, z + 4.8, WHITE)
    bx(b, x - 3.3, x + 3.3, y + 1.3, y + 2.0, z - 4.6, z + 4.6, "#fff6ea")
    a, c = sorted((z + f * 1.6, z - f * 4.7))
    bx(b, x - 3.4, x + 3.4, y + 2.0, y + 2.24, a, c, blanket, studs=True)
    for s in (-1, 1):
        b.box([x + s * 1.6, y + 2.3, z + f * 3.4], [2.4, 0.6, 1.7], WHITE)
    a, c = sorted((z + f * 4.8, z + f * 5.6))
    bx(b, x - 4.2, x + 4.2, y, y + 5.0, a, c, SALTY[1])
    bx(b, x - 2.6, x + 2.6, y + 5.0, y + 6.0, a, c, SALTY[3])


def _rug(b: ArenaArea, x: float, y: float, z: float, w: float, d: float, dec: str = "ww_rug") -> None:
    """A rug laid flat, its pattern up."""
    b.box([x, y + 0.05, z], [w, d, 0.1], WHITE, r=[-math.pi / 2.0, 0.0, 0.0], collide=False, decal=dec)


def _table(b: ArenaArea, x: float, y: float, z: float, cloth: str = WHITE) -> None:
    b.cyl([x, y + 1.3, z], [1.6, 2.6, 1.6], SALTY[3])
    b.cyl([x, y + 2.8, z], [5.4, 0.4, 5.4], cloth)
    for k in range(4):
        a = k * math.pi / 2.0 + math.pi / 4.0
        b.box([x + math.cos(a) * 3.9, y + 0.8, z + math.sin(a) * 3.9], [1.7, 1.6, 1.7], SALTY[1])
    b.box([x + 0.8, y + 3.15, z - 0.4], [0.5, 0.35, 0.5], CORAL, collide=False)
    b.box([x - 0.7, y + 3.2, z + 0.5], [0.3, 0.44, 0.3], WHITE, collide=False)


def _hotel(b: ArenaArea, rng: random.Random) -> None:
    """The Grand Saline: a hotel carved from salt, floors, walls, beds and
    chandeliers, with the Leeward line down the middle of its lobby because
    the salt was firmest there and nobody would move."""
    x0, x1, z0, z1 = HOTEL
    y = HOTEL_Y
    _shell(b)
    _hotel_stairs(b)
    # carpets down both sides of the line
    for s in (-1.0, 1.0):
        a, c = sorted((MIDLINE + s * 7.6, MIDLINE + s * 10.4))
        bx(b, x0 - 3.0, x1 + 3.0, y, y + 0.1, a, c, CRIMSON, collide=False)
        for zz in (a + 0.2, c - 0.2):
            bx(b, x0 - 3.0, x1 + 3.0, y + 0.1, y + 0.14, zz - 0.1, zz + 0.1, GOLD, collide=False)
    for x in (166.0, 190.0, 214.0):
        note("chandelier", x, 41.6, MIDLINE)
    # floors of the rooms off the nave
    f = y + 0.4
    for area in carve(rect(x0 + 2.0, x1 - 2.0, z0 + 2.0, NAVE[0] - 0.8), [BATH_HOLE]):
        slab(b, area, f, 0.4, "#ecdcc4", studs=True)
    slab(b, rect(x0 + 2.0, x1 - 2.0, NAVE[1] + 0.8, z1 - 2.0), f, 0.4, "#ecdcc4", studs=True)
    for z, rows in ((NAVE[0], ((155.0, 174.0), (185.0, 195.0), (206.0, 226.0))), (NAVE[1], ((155.0, 162.0), (170.0, 180.0), (190.0, 200.0), (206.0, 226.0)))):
        for a, c in rows:
            slab(b, rect(a, c, z - 0.8, z + 0.8), f, 0.4, TURQUOISE)
    # partitions, ground floor and first
    zn0, zn1, zs0, zs1 = z0 + 2.0, NAVE[0] - 0.8, NAVE[1] + 0.8, z1 - 2.0
    for x, lo, hi, gap in ((177.0, zn0, zn1, (-226.0, -219.0)), (204.0, zn0, zn1, None), (166.0, zs0, zs1, None), (204.0, zs0, zs1, (-168.0, -161.0))):
        holes = [(gap[0], gap[1], y, 18.0)] if gap else []
        strata(b, "z", x, 1.2, lo, hi, f, 24.0, holes, colours=SALTY, band=2.9, phase=1)
        if gap:
            _frame(b, "z", x, 1.8, gap[0], gap[1], y, 18.0, CORAL)
    for x, lo, hi, gap in ((174.4, zn0, zn1, (-220.0, -214.0)), (200.0, zn0, zn1, None), (168.0, zs0, zs1, None), (200.0, zs0, zs1, None)):
        holes = [(gap[0], gap[1], F1, 33.6)] if gap else []
        strata(b, "z", x, 1.2, lo, hi, F1, 35.0, holes, colours=SALTY, band=2.5, phase=3)
        if gap:
            _frame(b, "z", x, 1.8, gap[0], gap[1], F1 - 0.4, 33.6, CORAL)
    # ---- the desk: keys on the wall, a bell, luggage nobody has come for
    bx(b, 156.0, 170.0, f, f + 3.4, -222.0, -219.0, SALTY[0])
    bx(b, 155.6, 170.4, f + 3.4, f + 3.9, -222.4, -218.6, TURQUOISE)
    bx(b, 156.0, 158.6, f, f + 3.4, -227.0, -222.0, SALTY[3])
    painted(b, 160.4, f + 7.4, -235.7, 13.0, 6.6, "ww_keys", "z+", TIMBER_DARK, 0.4)
    b.cyl([160.4, f + 4.2, -220.4], [0.9, 0.5, 0.9], GOLD, material="metal")
    note("deskbell", 160.4, f + 4.4, -220.4)
    for k, (dx, w, h, c) in enumerate(((0.0, 3.4, 2.4, CRIMSON), (0.4, 2.6, 1.6, "#3a6a5a"), (-0.3, 2.0, 1.4, MARIGOLD))):
        yy = f + (0.0, 2.4, 4.0)[k]
        b.box([172.4 + dx, yy + h / 2.0, -213.6], [w, h, 1.8], c)
        b.box([172.4 + dx, yy + h + 0.1, -213.6], [0.9, 0.2, 0.3], TIMBER_DARK, collide=False)
    for x, z, facing in ((180.0, NAVE[0] + 1.2, "z+"), (199.6, NAVE[0] + 1.2, "z+"), (185.0, NAVE[1] - 1.2, "z-")):
        board(b, x, y + 7.0, z, 8.4, 2.6, "PLEASE DO NOT LICK THE WALLS", facing, WHITE, CRIMSON)
    # (the wall says otherwise)
    painted(b, 201.6, y + 4.6, NAVE[0] + 0.98, 3.0, 2.4, "ww_licked", "z+", SALTY[1], 0.12)
    # ---- the Saltcellar: a bar, a piano, bottles
    bx(b, 180.0, 199.0, f, f + 3.6, -230.0, -227.0, SALTY[3])
    bx(b, 179.6, 199.4, f + 3.6, f + 4.1, -230.4, -226.4, TIMBER_DARK)
    for k in range(3):
        bx(b, 180.0, 199.0, f + 4.4 + k * 2.6, f + 4.7 + k * 2.6, -236.0, -234.6, TIMBER)
        for j in range(9):
            c = (CORAL, TEAL, MARIGOLD, ROSE, SKYBLUE, "#8a6ad8", WHITE)[(j * 3 + k) % 7]
            h = 1.0 + _hash(j, k) * 0.9
            b.box([181.2 + j * 2.06, f + 4.7 + k * 2.6 + h / 2.0, -235.3], [0.6, h, 0.6], c, collide=False)
    for k in range(5):
        b.cyl([182.0 + k * 3.7, f + 1.1, -224.6], [1.5, 2.2, 1.5], SALTY[k % 6])
    for x, z in ((183.0, -216.0), (196.6, -216.6)):
        _table(b, x, f, z, "#ffe9b8")
    bx(b, 200.4, 203.2, f, f + 4.4, -224.0, -217.0, INK)
    bx(b, 199.2, 200.4, f + 2.2, f + 2.8, -223.6, -217.4, WHITE)
    note("pianist", 197.4, f, -220.5)
    board(b, 190.0, 20.7, NAVE[0] + 1.2, 11.0, 1.9, "THE SALTCELLAR", "z+", INK, "#ffd95e")
    # ---- the dining room, open to the terrace
    for x, z in ((174.0, -168.0), (184.0, -160.0), (195.0, -167.0)):
        _table(b, x, f, z)
    note("chandelier_small", 185.0, 23.4, -164.0)
    b.box([171.0, f + 1.0, -155.4], [3.0, 2.0, 3.0], WHITE)
    note("sculpture", 171.0, f + 2.0, -155.4)
    # ---- gifts, at the foot of the tower
    for k in range(3):
        bx(b, 153.0, 164.6, f + 1.6 + k * 2.6, f + 1.9 + k * 2.6, -154.0, -152.0, TIMBER)
        for j in range(6):
            b.box([154.4 + j * 1.8, f + 2.5 + k * 2.6, -153.0], [0.8, 1.2, 0.8], (WHITE, BLUSH, ICE)[(j + k) % 3], collide=False)
            b.box([154.4 + j * 1.8, f + 3.2 + k * 2.6, -153.0], [0.6, 0.24, 0.6], IRON, collide=False, material="metal")
    bx(b, 153.0, 157.0, f, f + 3.2, -166.0, -160.0, TIMBER, studs=True)
    board(b, 158.5, 19.6, NAVE[1] - 1.2, 8.0, 1.8, "GIFTS (SALT)", "z-", INK, "#ffe9b8")
    # ---- upstairs: rooms, each with its own idea
    _bed(b, 158.0, F1, -229.0, -1.0, CRIMSON)
    _rug(b, 164.8, F1, -220.0, 8.0, 5.6)
    bx(b, 169.6, 173.4, F1, F1 + 7.0, -236.0, -233.4, SALTY[3])
    _bed(b, 182.0, F1, -220.0, -1.0, "#2f7a9a")
    _rug(b, 192.0, F1, -219.0, 8.0, 5.6, "ww_rug2")
    bx(b, 195.6, 199.2, F1, F1 + 3.0, -235.6, -228.0, TIMBER)
    # Room 12 1/2: everything in it is on the ceiling
    bx(b, 171.2, 178.4, 33.7, 35.0, -170.4 - 3.0, -160.8 - 1.0, WHITE)
    bx(b, 171.5, 178.1, 33.0, 33.7, -173.2, -162.0, "#fff6ea")
    bx(b, 171.4, 178.2, 32.76, 33.0, -169.0, -162.0, MARIGOLD, studs=True)
    for s in (-1, 1):
        b.box([174.8 + s * 1.6, 32.7, -171.8], [2.4, 0.6, 1.7], WHITE)
    b.cyl([184.0, 33.0, -168.0], [0.8, 4.0, 0.8], TIMBER_DARK)
    b.cyl([184.0, 31.0, -168.0], [5.4, 0.4, 5.4], WHITE)
    b.box([184.6, 30.5, -167.6], [0.6, 0.9, 0.6], CORAL, collide=False)
    b.box([193.4, 34.95, -164.0], [9.0, 6.0, 0.1], WHITE, r=[math.pi / 2.0, 0.0, 0.0], collide=False, decal="ww_rug")
    note("sleeper", 174.8, 32.4, -166.0)
    b.cyl([190.0, F1 + 1.6, -160.0], [0.3, 3.2, 0.3], GOLD, material="metal")
    b.box([190.0, F1 + 3.6, -160.0], [1.6, 1.4, 1.6], WARM, material="neon", collide=False)
    board(b, 192.0, 34.9, NAVE[1] - 1.2 + 0.0, 9.0, 1.0, "ROOM 12 1/2 ~ THE MIRROR SUITE", "z-", INK, "#ffe9b8")
    # the tower's room: a desk, and the best window on the flat
    _bed(b, 157.0, F1, -166.0, -1.0, TEAL)
    bx(b, 160.0, 166.0, F1, F1 + 3.0, -154.6, -152.4, TIMBER)
    # ---- the roofs: a pool with nothing in it but sky; a cafe
    for k, x in enumerate((197.0, 206.0, 215.0)):
        _lounger(b, x, F2, -216.0, 1.0, (CORAL, MARIGOLD, TEAL)[k])
    bx(b, 196.0, 220.0, F2, F2 + 1.0, -234.0, -222.0, WHITE)
    for a, c, d, e in ((196.0, 197.0, -234.0, -222.0), (219.0, 220.0, -234.0, -222.0), (197.0, 219.0, -234.0, -233.0), (197.0, 219.0, -223.0, -222.0)):
        bx(b, a, c, F2 + 1.0, F2 + 2.0, d, e, TURQUOISE, studs=True)
    b.box([208.0, F2 + 1.5, -228.0], [21.98, 0.3, 9.98], "#46d4e4", material="glass", alpha=0.75, collide=False)
    note("duck", 208.0, F2 + 1.7, -228.0)
    for x, z, c in ((193.0, -214.0, (CRIMSON, WHITE)), (200.0, -166.0, (TEAL, WHITE)), (212.0, -164.0, (MARIGOLD, WHITE))):
        _parasol(b, x, F2, z, c)
    _table(b, 200.0, F2, -166.0)
    _table(b, 212.0, F2, -164.0)
    b.mark("perch", 160.0, F2, -216.0)
    b.mark("perch", 218.0, F2, -156.5)
    # ---- outside: the terrace down to the lake
    for k in range(5):
        x = 172.0 + k * 11.0
        yy = ground_at(x, -134.0)
        _parasol(b, x + 3.6, yy, -134.0, ((CRIMSON, WHITE), (TEAL, WHITE), (MARIGOLD, WHITE))[k % 3])
        _lounger(b, x, yy, -134.0, 1.0, (CORAL, SKYBLUE, ROSE)[k % 3])
    board(b, 186.0, 22.4, z1 + 0.5, 12.0, 1.8, "TO THE SEA ~ 480 KM", "z+", INK, "#ffe9b8")
    keep(x0 - 8.0, x1 + 8.0, z0 - 8.0, z1 + 8.0)
    b.landmark(190.0, -192.0, "the Grand Saline")
    b.landmark(158.0, -158.0, "the hotel tower")


def _parasol(b: ArenaArea, x: float, y: float, z: float, colours: Sequence[str], h: float = 8.0, w: float = 8.4) -> None:
    b.cyl([x, y + h / 2.0, z], [0.5, h, 0.5], WHITE)
    b.cone([x, y + h + 0.9, z], [w, 2.2, w], colours[0], collide=False)
    b.cone([x, y + h + 1.36, z], [w * 0.66, 1.9, w * 0.66], colours[1], collide=False)
    b.cone([x, y + h + 1.9, z], [w * 0.34, 1.5, w * 0.34], colours[0], collide=False)
    b.sphere([x, y + h + 2.8, z], [0.7, 0.7, 0.7], GOLD, collide=False)


def _lounger(b: ArenaArea, x: float, y: float, z: float, f: float, colour: str) -> None:
    bx(b, x - 1.4, x + 1.4, y, y + 1.1, z - 3.0, z + 2.0, WHITE)
    bx(b, x - 1.3, x + 1.3, y + 1.1, y + 1.4, z - 3.0, z + 2.0, colour, studs=True)
    b.box([x, y + 2.0, z + f * 2.5], [2.6, 0.4, 2.4], colour, r=[-f * 0.9, 0.0, 0.0], collide=False)
    bx(b, x - 1.3, x + 1.3, y, y + 2.4, z + 2.0, z + 3.2, WHITE)


# ================================================== the staircase, the mill
# Pool above pool, from the lake up the hill behind the line: column -> row
# -> how high, for the ones above the line (below it they fall into step by
# themselves)
TERRACE: Dict[int, Dict[int, float]] = {
    7: {10: 8.0, 11: 10.0, 12: 12.0},
    8: {11: 11.5, 12: 14.0},
    9: {10: 10.5, 11: 13.5, 12: 16.5},
    10: {11: 12.5, 12: 16.0},
    11: {10: 10.5, 11: 14.5, 12: 18.0},
    12: {11: 12.5, 12: 16.0},
    13: {12: 14.5},
}
UP = 25.0                       # the drying gallery's upper walk, and the mill's stone floor


def _terraces() -> None:
    for q, rows in TERRACE.items():
        for r, h in rows.items():
            CRUST.set(q, r, h, "pool")
    for (q, r), h in CRUST.h.items():
        x, z = centre(q, r)
        if not (CRUST.kind[(q, r)] == "pool" and 100.0 < x < 236.0) or (q, r) in CRUST.pinned:
            continue
        if _hash(q * 5, r * 3) < 0.16:
            continue                              # (some have dried right out)
        tier = min(7, int((h + 0.2) / 2.3)) if z < 200.0 else min(7, 3 + int((h - 8.0) / 2.0))
        CRUST.pool[(q, r)] = BRINE[max(0, tier)]


def _spills(b: ArenaArea) -> None:
    """Where one pool runs over into the next below it."""
    n = 0
    for (q, r), h in sorted(CRUST.h.items()):
        low = (q, r - 1)
        if (q, r) in CRUST.pool and low in CRUST.pool and CRUST.h[low] < h - 0.8:
            x, z = centre(q, r)
            note("spills", x + (_hash(q, r) - 0.5) * 4.0, z - APO, h + 0.5, CRUST.h[low] + 0.4, 3.0 + _hash(r, q) * 3.0, CRUST.pool[(q, r)])
            n += 1


def _drying_gallery(b: ArenaArea) -> None:
    """The Drying Gallery: a long timber hall open at the sides for the wind
    to blow through, racks of salt either side of the line, a walk all
    round upstairs with a slot down its middle to look down on the carts,
    and a roof of old sails."""
    x0, x1, z0, z1 = GALLERY
    y = GALLERY_Y
    slab(b, GALLERY, y, 0.5, "#eadcc6", studs=True)
    bx(b, x0, x1, 0.0, y - 0.5, z0, z1, IVORY)
    bays = 7
    step = (x1 - x0) / bays
    for k in range(bays + 1):
        x = x0 + 0.7 + k * (x1 - x0 - 1.4) / bays
        for z in (z0 + 0.7, z1 - 0.7):
            bx(b, x - 0.7, x + 0.7, y, 37.0, z - 0.7, z + 0.7, TIMBER)
        for z in (185.4, 198.6):
            bx(b, x - 0.6, x + 0.6, y, UP - 1.0, z - 0.6, z + 0.6, TIMBER_PALE)
        for z, s in ((z0 + 0.7, 1.0), (z1 - 0.7, -1.0)):
            beam(b, [x, UP - 6.0, z], [x, UP - 1.2, z + s * 5.4], 0.6, 0.6, TIMBER_DARK)
        bx(b, x - 0.5, x + 0.5, 36.0, 37.0, z0 + 1.4, z1 - 1.4, TIMBER_DARK)
    # upstairs: a walk down each side, a bridge across at the ends and the middle
    well_n, well_s = rect(162.0, 182.0, 178.6, 184.4), rect(200.0, 220.0, 199.6, 205.4)
    for area in (rect(x0, x1, z0, 186.0), rect(x0, x1, 198.0, z1), rect(x0, x0 + 6.0, 186.0, 198.0), rect(188.0, 194.0, 186.0, 198.0),
                 rect(x1 - 6.0, x1, 186.0, 198.0)):
        for piece in carve(area, [well_n, well_s]):
            slab(b, piece, UP, 1.0, TIMBER_PALE, studs=True)
    for a, c in ((x0 + 6.0, 188.0), (194.0, x1 - 6.0)):
        for z in (185.7, 198.3):
            _balustrade(b, "x", z, a, c, UP, 2.8, CRIMSON, "#ffe9c8")
        for x in (a - 0.3, c + 0.3):
            _balustrade(b, "z", x, 186.0, 198.0, UP, 2.8, CRIMSON, "#ffe9c8")
    for z, gate in ((z0 + 0.4, None), (z1 - 0.4, (212.0, 225.0))):
        spans = ((x0 + 1.4, x1 - 1.4),) if gate is None else ((x0 + 1.4, x1 - 6.8),)
        for a, c in spans:
            _balustrade(b, "x", z, a, c, UP, 2.8, CRIMSON, "#ffe9c8")
    for x in (x0 + 0.4, x1 - 0.4):
        _balustrade(b, "z", x, z0 + 1.4, z1 - 1.4 if x < 200.0 else 199.0, UP, 2.8, CRIMSON, "#ffe9c8")
    _stair_open(b, "x", 162.0, 182.0, 178.6, 184.4, y, UP, TIMBER_PALE, 1.5)
    _stair_open(b, "x", 220.0, 200.0, 199.6, 205.4, y, UP, TIMBER_PALE, 1.5)
    for x, z, a, c in ((161.6, None, 178.6, 184.4), (220.4, None, 199.6, 205.4)):
        _balustrade(b, "z", x, a, c, UP, 2.8, CRIMSON, "#ffe9c8")
    # the roof: old sails, bay by bay, every other one a little lower
    for k in range(bays):
        a, c = x0 + k * step - (0.6 if k == 0 else 0.0), x0 + (k + 1) * step + (0.6 if k == bays - 1 else 0.0)
        top = 38.2 if k % 2 else 40.0
        cloth = ((CRIMSON, WHITE), (AZURE, WHITE))[k % 2]
        awning(b, a, c, z0 - 1.6, z1 + 1.6, top, cloth, "z", 3.2)
        for z in (z0 + 0.7, z1 - 0.7):
            bx(b, a + 0.4, c - 0.4, 37.0, top - 0.4, z - 0.4, z + 0.4, TIMBER_DARK)
    for k in range(3):
        note("chandelier_small", 172.0 + k * 19.0, 36.0, 192.0)
    # racks of salt: blush, white, grey, by the shelf
    for z, s, spans in ((180.0, 1.0, ((186.0, 222.0),)), (204.0, -1.0, ((160.0, 196.0),))):
        for a, c in spans:
            for lvl, col in ((1.6, SALT), (4.6, BLUSH), (7.6, FROST)):
                bx(b, a, c, y + lvl, y + lvl + 0.3, z - 1.3, z + 1.3, TIMBER_DARK)
                n = int((c - a) / 3.0)
                for k in range(n):
                    if _hash(k, lvl * 7.0 + z) < 0.2:
                        continue
                    h = 1.0 + _hash(k, lvl + z) * 0.8
                    b.box([a + 1.5 + k * 3.0, y + lvl + 0.3 + h / 2.0, z], [2.2, h, 2.0], col, collide=False)
            for x in (a, (a + c) / 2.0, c):
                bx(b, x - 0.25, x + 0.25, y, y + 9.0, z - 1.4, z + 1.4, TIMBER)
    # hanging from the walk: hams of salt in nets; on it: barrels, a rake or two
    for k in range(6):
        x = 164.0 + k * 11.0
        b.box([x, UP - 1.9, 183.4 if k % 2 else 200.6], [0.12, 1.8, 0.12], TIMBER_DARK, collide=False)
        b.box([x, UP - 3.5, 183.4 if k % 2 else 200.6], [1.5, 1.8, 1.5], WHITE, collide=False)
    for x, z, c in ((190.0, 180.2, TEAL), (193.2, 180.4, MARIGOLD), (172.0, 204.0, CORAL), (175.0, 203.8, TIMBER)):
        barrel(b, x, UP, z, c)
        keep(x - 1.5, x + 1.5, z - 1.5, z + 1.5)
    for x, face in ((x0, "x-"), (x1, "x+")):
        out = -1.0 if face == "x-" else 1.0
        letters(b, x + out * 0.1, 34.4, 192.0, "THE DRYING GALLERY", 1.9, CRIMSON, "#fff3d6", face, 0.4)
        bx(b, *sorted((x, x + out * 0.1)), 33.2, 35.7, 177.0, 207.0, TIMBER_DARK)
    b.mark("perch", 191.0, UP, 192.0)
    keep(x0 - 3.0, x1 + 3.0, z0 - 3.0, z1 + 3.0)


def _mill(b: ArenaArea) -> None:
    """The salt mill, the tallest thing on the south side: stones on the
    ground floor, the hopper and a door to the footbridge on the floor
    above, a white tower, a crimson cap, four sails that go round whenever
    there is a wind, which is always."""
    x0, x1, z0, z1 = MILL
    y = MILL_Y
    bx(b, x0 - 3.0, x1 + 3.0, 0.0, y - 0.5, z0 - 3.0, z1 + 3.0, IVORY)
    slab(b, rect(x0 - 3.0, x1 + 3.0, z0 - 3.0, z1 + 3.0), y, 0.5, CREAM, studs=True)
    f = y + 0.4
    slab(b, rect(x0 + 2.0, x1 - 2.0, z0 + 2.0, z1 - 2.0), f, 0.4, "#e2c9a4", studs=True)
    low = {"x-": [(221.0, 229.0, y - 1.0, 22.6)], "z-": [(250.0, 258.0, y - 1.0, 22.6)], "x+": [(215.0, 222.0, y - 1.0, 22.6)], "z+": [(251.0, 259.0, 16.6, 21.6)]}
    high = {"x-": [(214.0, 219.0, 28.0, 33.0)], "z-": [(244.0, 250.0, UP - 1.0, 34.0)], "x+": [(222.0, 230.0, 28.0, 33.0)], "z+": [(245.0, 250.0, 28.0, 33.0), (260.0, 265.0, 28.0, 33.0)]}
    for (ya, yb), rows, ph in (((y, 24.0), low, 0), ((UP, 36.0), high, 2)):
        for side, holes in rows.items():
            axis = "z" if side[0] == "x" else "x"
            out = -1.0 if side[1] == "-" else 1.0
            face = {"x-": x0, "x+": x1, "z-": z0, "z+": z1}[side]
            lo, hi = (z0, z1) if axis == "z" else (x0 + 2.0, x1 - 2.0)
            strata(b, axis, face - out, 2.0, lo, hi, ya, yb, holes, colours=(SALT, "#fdfaf4", CREAM), band=2.8, phase=ph)
            for a, c, sill, top in holes:
                if sill < ya:
                    _frame(b, axis, face - out, 2.8, a, c, ya, top, CRIMSON)
                    slab(b, rect(face - 2.0 if out > 0 else face, face if out > 0 else face + 2.0, a, c) if axis == "z" else
                         rect(a, c, face - 2.0 if out > 0 else face, face if out > 0 else face + 2.0), ya + (0.4 if ya == y else 0.0), 0.4, CRIMSON)
                else:
                    pane(b, axis, face - out, a, c, sill, top, "#bfe6f2")
                    _sill(b, axis, face, out, a, c, sill, top, CRIMSON, True)
    well = rect(242.6, 248.6, 214.0, 232.0)
    for piece in carve(rect(x0, x1, z0, z1), [well]):
        slab(b, piece, UP, 1.0, TIMBER_PALE, studs=True)
    _stair_open(b, "z", 232.0, 214.0, 242.6, 248.6, f, UP, TIMBER_PALE, 1.5)
    _balustrade(b, "z", 248.9, 214.0, 232.0, UP, 2.8, CRIMSON, "#ffe9c8")
    _balustrade(b, "x", 232.3, 242.0, 248.6, UP, 2.8, CRIMSON, "#ffe9c8")
    # the stones (the top one turns), the shaft up through the floor, the chute, sacks
    cx, cz = 260.0, 228.0
    b.cyl([cx, f + 0.8, cz], [11.0, 1.6, 11.0], "#b8b2a8")
    note("stones", cx, f + 1.6, cz)
    b.box([cx, 21.0, cz], [3.0, 5.0, 3.0], TIMBER)
    b.cone([cx, 27.6, cz], [7.0, 5.0, 7.0], TIMBER, r=[math.pi, 0.0, 0.0], collide=False)
    bx(b, cx - 3.4, cx + 3.4, UP, UP + 4.6, cz - 3.4, cz + 3.4, TIMBER, alpha=0.0)
    for k, (dx, dz) in enumerate(((-12.0, -13.0), (-9.6, -13.4), (-7.2, -13.0), (-10.8, -10.8), (5.0, -14.0), (7.4, -13.6))):
        sack(b, cx + dx, f, cz + dz, (IVORY, "#e8d4b0", "#f4ead6")[k % 3])
    for k in range(3):
        sack(b, 254.0 + k * 2.6, UP, 236.0, IVORY)
    barrel(b, 266.0, UP, 214.0, TEAL)
    # the tower above, stepping in; the cap; the sails' hub (the client turns them)
    slab(b, rect(x0 - 0.8, x1 + 0.8, z0 - 0.8, z1 + 0.8), 37.0, 1.0, IVORY, studs=True)
    mx, mz = 255.0, 225.0
    for k, (w, a, c) in enumerate(((22.0, 37.0, 42.0), (19.6, 42.0, 47.0), (17.2, 47.0, 52.0))):
        for j in range(2):
            m = (a + c) / 2.0
            p, q = (a, m) if j == 0 else (m, c)
            t = 0.2 if j else 0.0
            bx(b, mx - w / 2.0 - t, mx + w / 2.0 + t, p, q, mz - w / 2.0 - t, mz + w / 2.0 + t, (SALT, CREAM, "#fdfaf4", BLUSH)[(k * 2 + j) % 4])
        for s in (-1, 1):
            b.box([mx, (a + c) / 2.0, mz + s * (w / 2.0 + 0.3)], [2.6, 3.0, 0.2], "#2a6a8a", collide=False)
            b.box([mx + s * (w / 2.0 + 0.3), (a + c) / 2.0, mz], [0.2, 3.0, 2.6], "#2a6a8a", collide=False)
    bx(b, mx - 10.4, mx + 10.4, 52.0, 53.0, mz - 10.4, mz + 10.4, CRIMSON)
    for k in range(4):
        w = 18.0 - k * 4.4
        bx(b, mx - w / 2.0, mx + w / 2.0, 53.0 + k * 2.0, 55.0 + k * 2.0, mz - w / 2.0, mz + w / 2.0, CRIMSON if k % 2 == 0 else "#a81e14")
    b.box([mx - 10.6, 49.0, mz], [7.0, 1.6, 1.6], TIMBER_DARK, collide=False)
    note("millsails", mx - 14.6, 49.0, mz, 23.0)
    # the footbridge to the drying gallery's upper walk
    for area in (rect(226.0, 251.0, 199.4, 205.4), rect(243.6, 251.0, 205.4, 210.0)):
        slab(b, area, UP, 1.0, TIMBER_PALE, studs=True)
    _balustrade(b, "x", 199.8, 226.4, 251.0, UP, 2.8, CRIMSON, "#ffe9c8")
    _balustrade(b, "x", 205.0, 226.4, 243.4, UP, 2.8, CRIMSON, "#ffe9c8")
    _balustrade(b, "z", 250.6, 200.2, 209.8, UP, 2.8, CRIMSON, "#ffe9c8")
    _balustrade(b, "z", 244.0, 205.4, 209.8, UP, 2.8, CRIMSON, "#ffe9c8")
    yy = ground_at(238.0, 202.4)
    for z in (200.4, 204.4):
        bx(b, 237.4, 238.6, yy, UP - 1.0, z - 0.6, z + 0.6, TIMBER)
    # the yard behind: raked heaps waiting for the belt up into the hopper
    for x, z, w in ((292.0, 226.0, 13.0), (304.0, 214.0, 10.0), (306.0, 236.0, 11.0), (286.0, 208.0, 8.0)):
        salt_cone(b, x, z, w, w * 0.62, CRUST.top(x, z), (WHITE, "#fbeee8", WHITE, "#eef4f8")[int(x) % 4])
        keep(x - w / 2.0, x + w / 2.0, z - w / 2.0, z + w / 2.0)
    by = CRUST.top(290.0, 226.0)
    beam(b, [288.0, by + 1.4, 226.0], [269.0, 29.4, 226.0], 3.4, 0.6, TIMBER_DARK)
    for s in (-1.0, 1.0):
        beam(b, [288.0, by + 1.9, 226.0 + s * 1.7], [269.0, 29.9, 226.0 + s * 1.7], 0.4, 1.0, TIMBER)
    for f_ in (0.3, 0.62):
        xx, yy = 288.0 - 19.0 * f_, by + 1.4 + (28.0 - by) * f_
        g = CRUST.top(xx, 226.0) if xx > 273.0 else y
        for s in (-1.0, 1.0):
            bx(b, xx - 0.5, xx + 0.5, g, yy - 0.4, 226.0 + s * 1.8 - 0.5, 226.0 + s * 1.8 + 0.5, TIMBER)
    note("belt", 288.0, by + 1.8, 226.0, 269.0, 29.8, 226.0)
    keep(x0 - 5.0, x1 + 22.0, z0 - 12.0, z1 + 5.0)
    b.mark("perch", 262.0, UP, 216.0)
    b.landmark(255.0, 225.0, "the salt mill")


def _staircase(b: ArenaArea, rng: random.Random) -> None:
    """The Staircase: brine let down the hill from pool to pool, drying as
    it goes and changing colour with it."""
    _spills(b)
    _drying_gallery(b)
    _mill(b)
    for x, z in ((166.0, 128.0), (212.0, 146.0), (128.0, 214.0)):
        yy = CRUST.top(x, z)
        salt_cone(b, x, z, 6.0, 3.8, yy)
        keep(x - 3.0, x + 3.0, z - 3.0, z + 3.0)
    signpost(b, 146.0, 108.0, "THE STAIRCASE ~ KEEP TO THE RIMS", "z-", 12.0, 2.4, post=3.0)
    signpost(b, 118.0, 226.0, "NOT SOUP", "x-", 6.0, 2.2)
    b.landmark(190.0, 140.0, "the Staircase")
    b.landmark(191.0, 192.0, "the Drying Gallery")


# ======================================================= the harp grove
def _harp(b: ArenaArea, x: float, y: float, z: float, yaw: float, s: float, accent: str) -> None:
    """A wind harp, three times as tall as anybody who could play it: a
    plinth of salt, a pillar, a sound box leaning back, a neck curving down
    and up between them.  The client strings it (and the wind plays it)."""
    ux, uz = math.sin(yaw), math.cos(yaw)

    def at(u: float, h: float) -> Tuple[float, float, float]:
        return (x + ux * (u - 5.0) * s, y + h * s, z + uz * (u - 5.0) * s)
    long, wide = 13.0 * s, 4.2
    b.box([x, y + 0.5, z], [wide, 1.0, long], WHITE, r=[0.0, yaw, 0.0], collide=False)
    b.box([x, y + 1.2, z], [wide - 1.2, 0.5, long - 1.4], accent, r=[0.0, yaw, 0.0], collide=False)
    for k in range(5):                            # (what you bump into: blocks square to the world inside the slanted plinth)
        u = -5.2 + 2.6 * k
        bx(b, x + ux * u * s - 1.6, x + ux * u * s + 1.6, y, y + 1.3, z + uz * u * s - 1.6, z + uz * u * s + 1.6, WHITE, alpha=0.0)
    pillar = [at(-0.4, 1.4), at(-0.9, 6.0), at(-0.6, 11.0), at(0.4, 15.6), at(2.0, 18.6)]
    for p, q in zip(pillar, pillar[1:]):
        beam(b, p, q, 0.95 * s, 0.95 * s, WHITE)
    for p in pillar[1:-1]:
        b.sphere(list(p), [1.5 * s, 1.5 * s, 1.5 * s], GOLD, collide=False, material="metal")
    neck = [at(2.0, 18.6), at(3.6, 17.2), at(5.6, 15.4), at(8.0, 15.0), at(10.6, 16.6)]
    for p, q in zip(neck, neck[1:]):
        beam(b, p, q, 0.8 * s, 1.2 * s, GOLD, material="metal")
    beam(b, at(0.2, 1.2), at(10.6, 16.4), 1.7 * s, 1.3 * s, accent)
    b.sphere(list(at(2.0, 19.2)), [2.0 * s, 2.0 * s, 2.0 * s], accent, collide=False)
    b.box([at(-0.6, 0)[0], y + 8.0 * s, at(-0.6, 0)[2]], [1.1 * s, 13.4 * s, 1.1 * s], WHITE, alpha=0.0)
    for k in range(4):
        px, py, pz = at(1.6 + 2.2 * k, 3.4 + 3.0 * k)
        b.box([px, py - 0.4 * s, pz], [1.5, 2.6 * s, 1.5], WHITE, alpha=0.0)
    note("harps", x, y, z, yaw, s, accent)
    keep(x - 7.0 * s, x + 7.0 * s, z - 7.0 * s, z + 7.0 * s)


def _whistle_organ(b: ArenaArea) -> None:
    """The Great Whistle: eleven pipes of salt over a wind chest, a pair of
    bellows, and the wheel that lets go of it."""
    x, z = WHISTLE
    y = WHISTLE_Y
    area = WHISTLE_PAD
    bx(b, area[0], area[1], 0.0, y - 0.5, area[2], area[3], IVORY)
    slab(b, area, y, 0.5, FROST, studs=True)
    for k in range(3):                            # rings let into the floor, to say this is somewhere
        r = 10.6 - k * 2.6
        b.cyl([x, y + 0.02 + k * 0.03, z - 1.0], [r, 0.04, r], (SKYBLUE, WHITE, MARIGOLD)[k], collide=False)
    bx(b, x - 11.0, x + 11.0, y, y + 3.0, -167.0, -161.6, TEAL)
    bx(b, x - 11.4, x + 11.4, y + 3.0, y + 3.6, -167.2, -161.2, GOLD, material="metal")
    for k in range(11):
        u = (k - 5) * 2.0
        h = 17.0 - abs(k - 5) * 2.1 + (0.8 if k % 2 else 0.0)
        w = 1.7 - abs(k - 5) * 0.08
        b.cyl([x + u, y + 3.6 + h / 2.0, -164.4], [w, h, w], (WHITE, SALT)[k % 2])
        b.box([x + u, y + 5.6, -164.4 + w / 2.0], [w * 0.7, 0.9, 0.3], INK, collide=False)
        b.cyl([x + u, y + 3.6 + h, -164.4], [w + 0.3, 0.5, w + 0.3], GOLD, collide=False, material="metal")
        note("pipes", x + u, y + 3.6 + h + 0.4, -164.4)
    for s in (-1.0, 1.0):
        bx(b, x + s * 9.6 - 2.0, x + s * 9.6 + 2.0, y, y + 1.0, -160.6, -154.0, TIMBER)
        note("bellows", x + s * 9.6, y + 1.0, -157.3, s)
    b.cyl([x, y + 1.2, z - 3.4], [2.2, 2.4, 2.2], WHITE)
    b.cyl([x, y + 2.6, z - 3.4], [1.0, 0.8, 1.0], BRASS, material="metal")
    note("wheel", x, y + 3.2, z - 3.4)
    b.mark("whistle", x, y + 0.3, z)
    board(b, x, y + 23.6, -165.6, 15.0, 2.6, "WHISTLE UP A WIND", "z+", INK, "#ffe9b8")
    for s in (-1.0, 1.0):
        b.box([x + s * 6.6, y + 13.4, -166.1], [0.6, 19.6, 0.6], TIMBER_DARK)
    keep(area[0] - 1.0, area[1] + 1.0, area[2] - 1.0, area[3] + 1.0)


def _bottled_winds(b: ArenaArea) -> None:
    """The Bottled Winds: a museum of winds, each in its own bottle.  The
    big one in the middle is a tornado.  Only a small one."""
    y = MUSEUM_Y
    x0, x1, z0, z1 = MUSEUM
    bx(b, x0 - 1.0, x1 + 1.0, 0.0, y, z0 - 1.0, z1 + 1.0, IVORY, studs=True)
    salt_house(b, MUSEUM, y, 13.0, accent=SKYBLUE, floor="#dfe9f2", phase=4, parapet=2.4, t=1.6,
               doors={"z+": [(x0 + 12.0, x0 + 20.0, y + 9.6)], "x+": [(z0 + 9.0, z0 + 16.0, y + 9.6)]},
               windows={"z+": [(x0 + 3.0, x0 + 9.0, y + 3.6, y + 8.6), (x0 + 23.0, x0 + 29.0, y + 3.6, y + 8.6)],
                        "x-": [(z0 + 4.0, z0 + 10.0, y + 3.6, y + 8.6), (z0 + 16.0, z0 + 22.0, y + 3.6, y + 8.6)]})
    f = y + 0.4
    board(b, x0 + 16.0, y + 11.6, z1 + 0.5, 20.0, 2.2, "THE BOTTLED WINDS", "z+", INK, "#ffe9b8")
    cols = (SKYBLUE, "#8ee0d8", ROSE, MARIGOLD, "#b9a4ee", "#cfeaf6", CORAL)
    for lvl in range(4):
        h = f + 1.2 + lvl * 2.6
        bx(b, x0 + 2.0, x1 - 2.0, h, h + 0.3, z0 + 1.8, z0 + 3.4, TIMBER)
        for k in range(12):
            if _hash(k * 3, lvl) < 0.14:
                continue
            c = cols[(k * 5 + lvl * 3) % 7]
            w = 1.0 + _hash(k, lvl) * 0.6
            hh = 1.1 + _hash(lvl, k) * 0.7
            xx = x0 + 3.6 + k * 2.24
            b.cyl([xx, h + 0.3 + hh / 2.0, z0 + 2.7], [w, hh, w], c, collide=False, material="glass", alpha=0.72)
            b.cyl([xx, h + 0.3 + hh + 0.12, z0 + 2.7], [w * 0.4, 0.4, w * 0.4], TIMBER_DARK, collide=False)
    note("bottles", (x0 + x1) / 2.0, f + 5.0, z0 + 2.7, x1 - x0 - 6.0)
    labels = ("NORTH WIND ~ DRY ~ 1911", "A SNEEZE, NOT MINE", "THE LAST GASP OF A BALLOON", "DRAUGHT, UNDER DOOR", "WIND FROM A WILLOW")
    for k, text in enumerate(labels):
        board(b, x0 + 6.0 + k * 5.2, f + 0.62, z0 + 3.8, 4.8, 0.9, text, "z+", WHITE, INK)
    # the tornado, under a bell jar
    cx, cz = x0 + 16.0, z0 + 13.0
    b.cyl([cx, f + 1.0, cz], [6.0, 2.0, 6.0], TIMBER_DARK)
    b.cyl([cx, f + 2.2, cz], [6.4, 0.4, 6.4], GOLD, material="metal")
    b.cyl([cx, f + 5.4, cz], [5.2, 6.0, 5.2], "#cfeef6", material="glass", alpha=0.26)
    b.add("hemi", [cx, f + 9.2, cz], [5.2, 1.9, 5.2], "#cfeef6", collide=False, material="glass", alpha=0.3)
    note("tornado", cx, f + 2.4, cz, 5.8)
    board(b, cx, f + 1.0, cz + 3.4, 4.6, 1.2, "DO NOT TAP THE GLASS", "z+", WHITE, CRIMSON)
    # the desk with nobody at it, a bench, prints of famous gusts
    bx(b, x1 - 9.0, x1 - 4.0, f, f + 3.0, z1 - 8.0, z1 - 5.6, TIMBER)
    bx(b, x1 - 9.2, x1 - 3.8, f + 3.0, f + 3.4, z1 - 8.2, z1 - 5.4, TIMBER_PALE)
    bx(b, x0 + 3.0, x0 + 5.0, f, f + 1.5, z1 - 9.0, z1 - 3.0, TIMBER, studs=True)
    keep(x0 - 3.0, x1 + 3.0, z0 - 3.0, z1 + 3.0)
    b.landmark((x0 + x1) / 2.0, (z0 + z1) / 2.0, "the Bottled Winds")


def _weather_house(b: ArenaArea) -> None:
    """The Weather House: the toy off somebody's grandmother's wall, big
    enough to walk into.  One of its two people comes out for the wind
    that is blowing, the other for the one that is on its way."""
    x0, x1, z0, z1 = WEATHER
    y = WEATHER_Y
    bx(b, x0 - 2.0, x1 + 2.0, 0.0, y, z0 - 2.0, z1 + 9.0, IVORY, studs=True)
    wood = ("#d8a05a", "#c88e4a", "#dfab68")
    salt_house(b, WEATHER, y, 13.0, accent=CRIMSON, floor=TIMBER_PALE, colours=wood, t=1.6, band=1.9, roof=TIMBER_DARK,
               doors={"z+": [(x0 + 3.0, x0 + 9.0, y + 9.4), (x1 - 9.0, x1 - 3.0, y + 9.4)], "z-": [(x0 + 9.0, x1 - 9.0, y + 9.4)]},
               windows={"x-": [(z0 + 7.0, z0 + 13.0, y + 4.0, y + 9.0)], "x+": [(z0 + 7.0, z0 + 13.0, y + 4.0, y + 9.0)]})
    mid = (x0 + x1) / 2.0
    for k in range(6):
        w = (x1 - x0) / 2.0 + 3.0 - k * 2.6
        bx(b, mid - w, mid + w, y + 14.0 + k * 1.9, y + 15.9 + k * 1.9, z0 - 2.0, z1 + 3.0, (CRIMSON, "#a81e14")[k % 2])
    bx(b, mid - 4.4, mid + 4.4, y + 14.4, y + 22.0, z1 + 3.0, z1 + 3.4, wood[0])
    painted(b, mid, y + 17.6, z1 + 3.55, 6.4, 6.4, "ww_heart", "z+", CRIMSON, 0.2)
    b.cyl([mid + 7.0, y + 24.4, (z0 + z1) / 2.0], [2.4, 9.0, 2.4], WHITE)
    # the beam the two of them ride on, out in front
    b.cyl([mid, y + 5.6, z1 + 3.4], [0.7, 9.6, 0.7], TIMBER_DARK)
    note("weatherfolk", mid, y, z1 + 3.4)
    # inside: glasses, dials, a cog as big as a cart, the bench under the window
    f = y + 0.4
    note("cog", mid - 4.4, f + 5.0, z0 + 2.6, 4.2)
    note("cog", mid + 1.9, f + 6.6, z0 + 2.6, 2.6)
    b.cyl([mid - 4.4, f + 2.4, z0 + 2.4], [0.9, 4.8, 0.9], IRON, material="metal")
    b.cyl([mid + 1.9, f + 3.2, z0 + 2.4], [0.7, 6.4, 0.7], IRON, material="metal")
    painted(b, x1 - 1.75, f + 6.0, z1 - 4.6, 5.0, 5.0, "ww_barometer", "x-", TIMBER_DARK, 0.2)
    painted(b, x0 + 1.75, f + 6.0, z1 - 4.6, 5.0, 5.0, "ww_barometer", "x+", TIMBER_DARK, 0.2)
    bx(b, x1 - 4.0, x1 - 1.8, f, f + 1.5, z0 + 6.0, z0 + 14.0, TIMBER, studs=True)
    board(b, mid, y + 11.4, z1 + 0.5, 15.0, 1.8, "THE WEATHER HOUSE", "z+", INK, "#ffe9b8")
    keep(x0 - 4.0, x1 + 4.0, z0 - 4.0, z1 + 10.0)
    b.landmark(mid, z0 + 10.0, "the Weather House")


WEATHER, WEATHER_Y = rect(18.0, 44.0, -234.0, -212.0), 6.0


def _grove(b: ArenaArea, rng: random.Random) -> None:
    """The Harp Grove: seven wind harps round the Great Whistle.  They sing
    before the wind turns; they always have, and nobody has asked them how
    they know."""
    _whistle_organ(b)
    _bottled_winds(b)
    _weather_house(b)
    for x, z, yaw, s, c in ((-26.0, -150.0, 0.5, 1.0, TEAL), (26.0, -150.0, -0.5, 1.0, CORAL), (-34.0, -176.0, 1.1, 1.15, MARIGOLD),
                            (34.0, -176.0, -1.1, 1.15, SKYBLUE), (-17.0, -190.0, 1.75, 1.25, ROSE), (17.0, -190.0, -1.75, 1.25, "#8a6ad8"),
                            (0.0, -197.0, math.pi / 2.0, 1.4, CRIMSON)):
        _harp(b, x, CRUST.top(x, z), z, yaw, s, c)
    # a field of paper windmills down both shores of the isle
    n = 0
    for row in range(5):
        for k in range(9):
            for s in (-1.0, 1.0):
                x, z = s * (48.0 + row * 4.4), -204.0 + k * 7.0 + (row % 2) * 3.5
                if free(x, z, 1.0, 11.0) and CRUST.top(x, z) > 0.4:
                    note("pinwheels", x, CRUST.top(x, z), z, 3.0 + _hash(x, z) * 1.8, n)
                    n += 1
    for x, z in ((-8.0, -136.0), (8.0, -136.0)):
        yy = CRUST.top(x, z)
        bx(b, x - 3.6, x + 3.6, yy, yy + 1.5, z - 1.0, z + 1.0, WHITE, studs=True)
        keep(x - 4.0, x + 4.0, z - 1.5, z + 1.5)
    signpost(b, -20.0, -112.0, "HARP GROVE ~ LISTEN", "z+", 10.0, 2.4)
    note("socks", 46.0, CRUST.top(46.0, -140.0), -140.0, 16.0, SKYBLUE)
    note("socks", -46.0, CRUST.top(-46.0, -140.0), -140.0, 16.0, SKYBLUE)
    b.landmark(0.0, -178.0, "the Harp Grove")
    b.landmark(WHISTLE[0], WHISTLE[1], "the Great Whistle")


# ======================================================= the salt village
def _gable(b: ArenaArea, area: Rect, y: float, along: str, tiers: int, rise: float, colours: Sequence[str], over: float = 1.4) -> None:
    """A stepped roof, thatch or tile, two shades of it."""
    x0, x1, z0, z1 = area[0] - over, area[1] + over, area[2] - over, area[3] + over
    for k in range(tiers):
        if along == "x":
            inset = (z1 - z0) / 2.0 * k / (tiers + 0.4)
            r = rect(x0, x1, z0 + inset, z1 - inset)
        else:
            inset = (x1 - x0) / 2.0 * k / (tiers + 0.4)
            r = rect(x0 + inset, x1 - inset, z0, z1)
        slab(b, r, y + rise * (k + 1), rise, colours[k % len(colours)])


def _cottage(b: ArenaArea, area: Rect, y: float, accent: str, name: str, side: str, doors: Dict, windows: Dict,
             thatch: bool = True, phase: int = 0, h: float = 11.0) -> float:
    """A house of the village: salt walls, coloured woodwork, a thatched
    roof, its name over the door.  Returns its floor."""
    bx(b, area[0] - 1.0, area[1] + 1.0, 0.0, y, area[2] - 1.0, area[3] + 1.0, "#eadfc8", studs=True)
    salt_house(b, area, y, h, accent=accent, floor=TIMBER_PALE, phase=phase, t=1.6, doors=doors, windows=windows,
               colours=("#fdf5e2", "#f6e8cc", "#fbf0dc", "#f1dcc0"), roof=TIMBER_DARK)
    if thatch:
        along = "x" if area[1] - area[0] >= area[3] - area[2] else "z"
        _gable(b, area, y + h + 1.0, along, 5, 1.5, (THATCH, "#d3a246"))
    mx, mz = (area[0] + area[1]) / 2.0, (area[2] + area[3]) / 2.0
    fx, fz = {"z-": (mx, area[2] - 0.5), "z+": (mx, area[3] + 0.5), "x-": (area[0] - 0.5, mz), "x+": (area[1] + 0.5, mz)}[side]
    board(b, fx, y + h - 0.6, fz, 12.0, 1.8, name, side, INK, "#ffe9b8")
    keep(area[0] - 2.0, area[1] + 2.0, area[2] - 2.0, area[3] + 2.0)
    return y + 0.4


def _chapel(b: ArenaArea) -> None:
    """The chapel of the village, all salt and blue tile: a bell tower you
    walk in under, its rope hanging where anybody can reach it (it calls
    the wind just as well as the Whistle does), pews, and a sun behind the
    altar instead of anything else."""
    x0, x1, z0, z1 = CHAPEL
    y = CHAPEL_Y
    bx(b, x0 - 2.0, x1 + 2.0, 0.0, y, z0 - 6.0, z1 + 2.0, "#eadfc8", studs=True)
    walls = (SALT, "#fdfaf4", CREAM, "#f8f1e4")
    f = y + 0.4
    # the nave
    nave = rect(x0, x1, z0 + 11.0, z1)
    salt_house(b, nave, y, 14.0, accent=AZURE, floor="#dfe6ee", colours=walls, t=1.8, roof=AZURE, shutters=False,
               doors={"z-": [(-3.6, 3.6, y + 10.0)], "x+": [(z1 - 9.0, z1 - 3.0, y + 9.0)]},
               windows={"x-": [(z0 + 14.0 + k * 8.0, z0 + 18.0 + k * 8.0, y + 4.0, y + 11.0) for k in range(3)],
                        "x+": [(z0 + 14.0 + k * 8.0, z0 + 18.0 + k * 8.0, y + 4.0, y + 11.0) for k in range(2)]}, glass=ROSE)
    _gable(b, nave, y + 15.0, "z", 6, 1.5, (AZURE, "#2a5f98"))
    # the tower: a porch below, the bell above
    tw = 6.4
    tz = z0 + 5.4
    for s in (-1.0, 1.0):
        strata(b, "z", s * (tw - 0.8), 1.6, tz - tw, tz + 5.6, y, 29.0, [(tz - 2.6, tz + 2.6, y + 4.0, y + 9.0)], colours=walls, band=2.9)
        pane(b, "z", s * (tw - 0.8), tz - 2.6, tz + 2.6, y + 4.0, y + 9.0, SKYBLUE, 0.5)
    strata(b, "x", tz - tw + 0.8, 1.6, -tw + 1.6, tw - 1.6, y, 29.0, [(-3.4, 3.4, y - 1.0, y + 10.0)], colours=walls, band=2.9)
    _frame(b, "x", tz - tw + 0.8, 2.4, -3.4, 3.4, y, y + 10.0, AZURE)
    strata(b, "x", tz + 4.8, 1.6, -tw + 1.6, tw - 1.6, y + 14.0, 29.0, [], colours=walls, band=2.9)
    slab(b, rect(-tw + 1.6, tw - 1.6, tz - tw, tz + 5.6), f, 0.4, "#dfe6ee", studs=True)
    bx(b, -tw - 0.6, tw + 0.6, 29.0, 30.0, tz - tw - 0.6, tz + 6.2, AZURE)
    for sx in (-1, 1):
        for sz in (-1, 1):
            bx(b, sx * (tw - 1.0) - 1.0, sx * (tw - 1.0) + 1.0, 30.0, 37.0, tz - 0.4 + sz * (tw - 1.4) - 1.0, tz - 0.4 + sz * (tw - 1.4) + 1.0, WHITE)
    bx(b, -tw - 0.6, tw + 0.6, 37.0, 38.0, tz - tw - 0.6, tz + 6.2, AZURE)
    b.add("hemi", [0.0, 41.0, tz - 0.4], [12.4, 6.4, 12.4], AZURE, collide=False)
    b.cone([0.0, 46.4, tz - 0.4], [1.4, 5.0, 1.4], GOLD, collide=False, material="metal")
    note("bell", 0.0, 36.4, tz - 0.4)
    b.box([0.0, 23.6, tz - 0.4], [0.22, 25.6, 0.22], "#d8c08a", collide=False)
    b.box([0.0, f + 5.6, tz - 0.4], [0.7, 2.6, 0.7], CRIMSON, collide=False)
    b.mark("whistle", 0.0, f + 0.3, tz - 0.4)
    board(b, 0.0, y + 12.4, tz - tw - 0.4, 9.0, 1.8, "RING FOR WIND", "z-", INK, "#ffe9b8")
    # inside
    for k in range(4):
        z = z0 + 16.0 + k * 4.6
        for s in (-1.0, 1.0):
            bx(b, s * 7.6 - 4.4, s * 7.6 + 4.4, f, f + 1.4, z - 0.9, z + 0.9, SALTY[k % 6])
            bx(b, s * 7.6 - 4.4, s * 7.6 + 4.4, f + 1.4, f + 3.2, z + 0.9, z + 1.4, WHITE)
    bx(b, -5.0, 5.0, f, f + 0.7, z1 - 6.6, z1 - 1.8, WHITE, studs=True)
    bx(b, -2.6, 2.6, f + 0.7, f + 3.6, z1 - 5.0, z1 - 3.0, BLUSH)
    painted(b, 0.0, f + 9.0, z1 - 2.0, 7.4, 7.4, "ww_sun", "z-", WHITE, 0.3)
    note("candles", 0.0, f + 3.6, z1 - 4.0)
    keep(x0 - 3.0, x1 + 3.0, z0 - 7.0, z1 + 3.0)
    b.landmark(0.0, 218.0, "the chapel")


def _stall(b: ArenaArea, x: float, z: float, y: float, colours: Sequence[str], goods: str, f: float = 1.0) -> None:
    """A market stall under a striped cloth, its counter to ``f`` (+1: +z)."""
    for dx in (-3.6, 3.6):
        for dz in (-2.4, 2.4):
            b.box([x + dx, y + 4.0, z + dz], [0.4, 8.0, 0.4], TIMBER_DARK)
    awning(b, x - 4.4, x + 4.4, z - 3.2, z + 3.2, y + 8.4, colours, "x", 1.5)
    bx(b, x - 3.4, x + 3.4, y, y + 3.0, z + f * 1.0 - 1.1, z + f * 1.0 + 1.1, TIMBER)
    cols = {"cloth": (CRIMSON, MARIGOLD, TEAL, ROSE, "#8a6ad8", AZURE), "lamps": ("#ffb27a", "#ff9a8a", "#ffd0a0"),
            "hats": (CREAM, TIMBER_PALE, "#6a4a30"), "fruit": (MARIGOLD, "#8ac84a", CRIMSON, "#e8d84a")}[goods]
    for k in range(9):
        c = cols[k % len(cols)]
        gx, gz = x - 2.8 + (k % 5) * 1.4, z + f * (0.6 + (k // 5) * 0.9)
        if goods == "cloth":
            b.box([gx, y + 3.3 + (k // 5) * 0.3, gz], [1.2, 0.6, 0.9], c, collide=False)
        elif goods == "lamps":
            b.box([gx, y + 3.7, gz], [0.8, 1.4, 0.8], c, collide=False, material="neon")
        elif goods == "hats":
            b.cyl([gx, y + 3.08, gz], [1.4, 0.16, 1.4], c, collide=False)
            b.cyl([gx, y + 3.4, gz], [0.8, 0.6, 0.8], c, collide=False)
        else:
            b.box([gx, y + 3.35, gz], [0.9, 0.7, 0.8], c, collide=False)
    if goods == "cloth":
        for k in range(3):
            b.box([x - 2.4 + k * 2.4, y + 5.6, z - f * 2.5], [2.2, 4.4, 0.16], WHITE, collide=False, decal=("ww_rug", "ww_rug3", "ww_rug2")[k],
                  r=[0.0, math.pi if f < 0 else 0.0, 0.0])
            b.box([x - 2.4 + k * 2.4, y + 5.6, z - f * 2.62], [2.2, 4.4, 0.08], WHITE, collide=False, decal=("ww_rug", "ww_rug3", "ww_rug2")[k],
                  r=[0.0, 0.0 if f < 0 else math.pi, 0.0])
    keep(x - 5.0, x + 5.0, z - 4.0, z + 4.0)
    note("seller", x, y, z - f * 1.2, 0.0 if f > 0 else math.pi, goods)


def _village(b: ArenaArea, rng: random.Random) -> None:
    """The salt village: a square, a market, a chapel, a weaver, a baker, a
    wireless station with the smallest audience in the world."""
    _chapel(b)
    # the weaver: a loom that is always half way through something
    area = rect(-64.0, -40.0, 160.0, 182.0)
    y = 3.5
    f = _cottage(b, area, y, ROSE, "THE WEAVER", "x+", {"x+": [(167.0, 175.0, y + 9.0)], "z+": [(-56.0, -50.0, y + 9.0)]},
                 {"x-": [(165.0, 170.0, y + 3.6, y + 8.0), (173.0, 178.0, y + 3.6, y + 8.0)], "z-": [(-58.0, -46.0, y + 3.6, y + 8.4)]})
    note("loom", -56.0, f, 171.0)
    for k, dec in enumerate(("ww_rug", "ww_rug2", "ww_rug3")):
        painted(b, -62.1, f + 5.2, 163.6 + k * 0.0 + (0.0 if k == 0 else 8.2 * k - 0.6), 3.4, 6.0, dec, "x+", WHITE, 0.2)
        painted(b, -48.6 + k * 3.7, f + 5.4, 180.2, 3.2, 5.4, dec, "z-", WHITE, 0.2)
    for k in range(5):
        b.cyl([-44.0 - (k % 3) * 1.9, f + 0.9 + (k // 3) * 1.7, 163.4], [1.7, 1.8, 1.7], (CRIMSON, TEAL, MARIGOLD, ROSE, AZURE)[k])
    # the baker: an oven, a counter of loaves, smoke from the chimney
    area = rect(38.0, 62.0, 160.0, 182.0)
    y = 3.0
    f = _cottage(b, area, y, MARIGOLD, "BREAD (SALTED)", "x-", {"x-": [(167.0, 175.0, y + 9.0)], "z-": [(48.0, 54.0, y + 9.0)]},
                 {"x+": [(165.0, 170.0, y + 3.6, y + 8.0), (173.0, 178.0, y + 3.6, y + 8.0)], "z+": [(44.0, 56.0, y + 3.6, y + 8.4)]}, phase=1)
    bx(b, 55.0, 60.2, f, f + 5.0, 161.8, 166.4, "#c87a50")
    b.box([54.9, f + 2.2, 164.0], [0.2, 2.2, 2.4], "#ff9a3a", collide=False, material="neon")
    b.cyl([58.0, y + 16.6, 164.0], [2.0, 14.0, 2.0], "#c87a50")
    note("smoke", 58.0, y + 24.0, 164.0)
    bx(b, 44.0, 52.0, f, f + 3.0, 176.0, 178.4, TIMBER)
    for k in range(7):
        b.box([44.8 + k * 1.1, f + 3.4, 177.0 + (k % 2) * 0.7], [0.9, 0.7, 0.6], "#d8964a", collide=False)
    # Radio Flat: an aerial, a microphone, one record
    area = rect(-62.0, -38.0, 202.0, 224.0)
    y = 3.0
    f = _cottage(b, area, y, AZURE, "RADIO FLAT ~ 0.0 FM", "x+", {"x+": [(209.0, 217.0, y + 9.0)]},
                 {"x-": [(207.0, 219.0, y + 3.6, y + 8.4)], "z-": [(-56.0, -46.0, y + 3.6, y + 8.4)]}, thatch=False, phase=2)
    bx(b, -58.0, -55.0, f, f + 2.8, 207.0, 219.0, TIMBER)
    for k in range(4):
        b.box([-57.0, f + 3.7, 208.4 + k * 2.9], [1.6, 1.8, 2.2], (IRON, "#3a4654")[k % 2])
        b.box([-56.15, f + 3.9, 208.4 + k * 2.9], [0.1, 0.8, 1.2], (MARIGOLD, TEAL, CORAL, MARIGOLD)[k], collide=False, material="neon")
    note("dj", -53.0, f, 213.0)
    b.cyl([-50.0, y + 27.0, 213.0], [0.8, 30.0, 0.8], CRIMSON, material="metal")
    for k in range(4):
        b.cyl([-50.0, y + 16.0 + k * 7.4, 213.0], [1.0, 2.6, 1.0], WHITE, collide=False)
    note("aerial", -50.0, y + 42.0, 213.0)
    # the tall house: two floors and a roof, the village's eyes on the lake
    area = rect(38.0, 62.0, 202.0, 226.0)
    y = 3.0
    bx(b, 37.0, 63.0, 0.0, y, 201.0, 227.0, "#eadfc8", studs=True)
    walls = ("#fdf5e2", "#f6e8cc", "#fbf0dc", "#f1dcc0")
    salt_house(b, area, y, 11.6, accent=TEAL, floor=TIMBER_PALE, t=1.6, colours=walls, ceiling=False,
               doors={"x-": [(210.0, 218.0, y + 9.0)], "z-": [(52.0, 58.0, y + 9.0)]},
               windows={"x+": [(207.0, 213.0, y + 3.6, y + 8.2), (216.0, 222.0, y + 3.6, y + 8.2)], "z+": [(44.0, 54.0, y + 3.6, y + 8.4)]})
    f1, f2 = y + 12.6, y + 25.2
    w1, w2 = rect(40.0, 58.0, 219.4, 224.4), rect(42.0, 60.0, 203.6, 208.6)
    for piece in carve(rect(38.0, 62.0, 202.0, 226.0), [w1]):
        slab(b, piece, f1, 1.0, TIMBER_PALE, studs=True)
    _stair_open(b, "x", 58.0, 40.0, 219.4, 224.4, y + 0.4, f1, TIMBER, 1.5)
    for side, holes in {"x-": [(208.0, 214.0, f1 + 3.4, f1 + 8.0)], "x+": [(211.0, 217.0, f1 + 3.4, f1 + 8.0)],
                        "z-": [(44.0, 50.0, f1 + 3.4, f1 + 8.0)], "z+": [(50.0, 56.0, f1 + 3.4, f1 + 8.0)]}.items():
        axis, out = ("z" if side[0] == "x" else "x"), (-1.0 if side[1] == "-" else 1.0)
        face = {"x-": 38.0, "x+": 62.0, "z-": 202.0, "z+": 226.0}[side]
        lo, hi = (202.0, 226.0) if axis == "z" else (39.6, 60.4)
        strata(b, axis, face - out * 0.8, 1.6, lo, hi, f1, f2 - 1.0, holes, colours=walls, band=2.6)
        for a, c, sill, top in holes:
            pane(b, axis, face - out * 0.8, a, c, sill, top)
            _sill(b, axis, face, out, a, c, sill, top, TEAL, True)
    for piece in carve(rect(37.2, 62.8, 201.2, 226.8), [w2]):
        slab(b, piece, f2, 1.0, IVORY, studs=True)
    _stair_open(b, "x", 42.0, 60.0, 203.6, 208.6, f1, f2, TIMBER, 1.5)
    _balustrade(b, "x", 219.0, 40.4, 58.0, f1, 2.6, TEAL)
    _balustrade(b, "x", 209.0, 42.0, 60.0, f2, 2.6, TEAL)
    _balustrade(b, "z", 41.6, 203.4, 208.8, f2, 2.6, TEAL)
    for z in (201.6, 226.4):
        _balustrade(b, "x", z, 37.6, 62.4, f2, 2.6, TEAL)
    for x in (37.6, 62.4):
        _balustrade(b, "z", x, 202.0, 226.0, f2, 2.6, TEAL)
    _table(b, 48.0, y + 0.4, 211.0, "#ffe9b8")
    _bed(b, 44.0, f1, 209.0, -1.0, TEAL)
    _parasol(b, 54.0, f2, 217.0, (TEAL, WHITE))
    _lounger(b, 46.0, f2, 217.0, 1.0, CORAL)
    b.mark("perch", 50.0, f2, 214.0)
    keep(35.0, 65.0, 199.0, 229.0)
    # the square and its market; somebody's entry for the sculpture prize
    for k, (x, z, c, g, d) in enumerate(((-24.0, 150.0, (CRIMSON, WHITE), "cloth", 1.0), (-10.0, 146.0, (MARIGOLD, WHITE), "lamps", 1.0),
                                         (8.0, 146.0, (TEAL, WHITE), "hats", 1.0), (22.0, 150.0, (AZURE, WHITE), "fruit", 1.0),
                                         (-24.0, 176.0, (ROSE, WHITE), "cloth", -1.0))):
        _stall(b, x, z, CRUST.top(x, z), c, g, d)
    sx, sz = 16.0, 174.0
    sy = CRUST.top(sx, sz)
    b.cyl([sx, sy + 0.8, sz], [5.6, 1.6, 5.6], WHITE)
    note("pillar", sx, sy + 1.6, sz)
    b.box([sx, sy + 4.2, sz], [1.8, 5.2, 1.4], WHITE, alpha=0.0)
    board(b, sx, sy + 0.8, sz - 2.9, 4.4, 1.1, "PILLAR OF SALT ~ DO NOT LOOK BACK", "z-", INK, "#ffe9b8")
    keep(sx - 4.0, sx + 4.0, sz - 4.0, sz + 4.0)
    for x, z in ((-34.0, 128.0), (30.0, 126.0), (54.0, 142.0)):
        note("vicunas", x, CRUST.top(x, z), z)
    signpost(b, 0.0, 118.0, "ALTITUDE: YES ~ POP. 41 AND A GOAT", "z-", 13.0, 2.6)
    b.landmark(0.0, 165.0, "the salt village")
    b.landmark(0.0, 148.0, "the market")


# ========================================================= the windwagon
DECK = 23.0                     # the Windwagon's deck
HOLD = 11.0                     # the floor of its hold
SHIP_X = (162.0, 252.0)         # stem to stern


def _windwagon(b: ArenaArea, rng: random.Random) -> None:
    """The Windwagon: a ship on four wheels.  She was built inland by
    somebody who had read about the sea, sailed out here on the first good
    wind, and stopped.  Up the ramps on either side into her hold, up the
    companionway to the deck, up again to the poop and the captain's
    cabin: the high road across the east lake, and the best shade on it."""
    a, c = SHIP_X
    # the ground under her: three plates of salt, ruts where the wheels sank
    hull = (("#8a2a1e", CRIMSON), ("#f4e7cf", "#e8d6b4"), (TIMBER, "#a87a4c"))
    # her sides, strake over strake, wider as they go up, drawn in at the bow
    strakes = ((9.0, HOLD, 7.4, 172.0, 248.0), (HOLD, 14.0, 9.6, 169.0, 250.0), (14.0, 17.0, 11.0, 166.5, 251.0), (17.0, 20.0, 12.2, 164.0, 252.0),
               (20.0, DECK - 1.0, 13.0, 162.5, 252.0))
    door = (197.0, 205.0)
    for k, (y0, y1, half, x0, x1) in enumerate(strakes):
        colour = (hull[0][0], hull[0][1], WHITE, hull[2][0], hull[2][1])[k]
        if k == 0:
            bx(b, x0, x1, y0, y1 - 0.0, -half, half, colour)
            continue
        inner = 8.6
        for s in (-1.0, 1.0):
            z0, z1 = sorted((s * inner, s * half))
            spans = [(x0 + 8.0, x1 - 2.0)]
            if y0 < 20.0:
                spans = [(x0 + 8.0, door[0]), (door[1], x1 - 2.0)]
            ports = [(178.0, 181.0), (188.0, 191.0), (212.0, 215.0), (222.0, 225.0), (232.0, 235.0)] if k == 2 else []
            for u0, u1 in spans:
                cur = u0
                for p, q in [w for w in ports if u0 < w[0] < u1] + [(u1, u1)]:
                    if p - cur > 0.05:
                        bx(b, cur, p, y0, y1, z0, z1, colour)
                    cur = max(cur, q)
            for p, q in ports:
                pane(b, "x", s * (half - 0.5), p, q, y0, y1, "#ffe2a0", 0.6)
        # the bow, stepping in to a point; the stern, square
        for j, (w, d) in enumerate(((0.80, 4.0), (0.52, 2.4), (0.24, 1.6))):
            z = half * w
            bx(b, x0 + 8.0 - sum((4.0, 2.4, 1.6)[:j + 1]), x0 + 8.0 - sum((4.0, 2.4, 1.6)[:j]), y0, y1, -z, z, colour)
        bx(b, x1 - 2.0, x1, y0, y1, -half, half, colour)
        for s in (-1.0, 1.0):                    # a wale along the join, gilded
            z0, z1 = sorted((s * half, s * (half + 0.4)))
            for u0, u1 in (((x0 + 8.0, door[0]), (door[1], x1)) if y0 < 20.0 else ((x0 + 8.0, x1),)):
                bx(b, u0, u1, y1 - 0.35, y1, z0, z1, GOLD if k in (1, 4) else TIMBER_DARK)
    slab(b, rect(170.0, 248.0, -8.6, 8.6), HOLD + 0.3, 0.3, TIMBER_PALE, studs=True)
    for x in (177.0, 191.0, 211.0, 229.0, 241.0):         # her ribs
        for s in (-1.0, 1.0):
            bx(b, x - 0.5, x + 0.5, HOLD + 0.3, DECK - 1.0, s * 8.6 - 0.35, s * 8.6 + 0.35, TIMBER_DARK)
        bx(b, x - 0.5, x + 0.5, DECK - 1.7, DECK - 1.0, -8.25, 8.25, TIMBER_DARK)
    # wheels, axles, and what they stand in
    for x in (182.0, 236.0):
        b.cyl([x, 11.0, 0.0], [2.0, 38.0, 2.0], TIMBER_DARK, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        for s in (-1.0, 1.0):
            z = s * 17.4
            turn = [math.pi / 2.0, 0.0, 0.0]
            b.cyl([x, 11.0, z], [22.0, 2.6, 22.0], TIMBER_DARK, r=turn, collide=False)
            b.cyl([x, 11.0, z], [18.6, 2.9, 18.6], TIMBER_PALE, r=turn, collide=False)
            for k in range(6):
                b.box([x, 11.0, z], [18.8, 1.3, 3.3], TIMBER, r=[0.0, 0.0, k * math.pi / 6.0 + 0.2], collide=False)
            b.cyl([x, 11.0, z], [5.2, 4.6, 5.2], CRIMSON, r=turn, collide=False)
            b.cyl([x, 11.0, z], [2.2, 5.2, 2.2], GOLD, r=turn, collide=False, material="metal")
            for w, y0, y1 in ((10.0, 0.0, 2.6), (16.0, 2.6, 6.0), (21.0, 6.0, 16.0), (16.0, 16.0, 19.4), (10.0, 19.4, 22.0)):
                bx(b, x - w / 2.0, x + w / 2.0, y0, y1, z - 1.3, z + 1.3, TIMBER, alpha=0.0)
            bx(b, x - 1.0, x + 1.0, 10.0, 12.0, *sorted((s * 13.0, s * 16.1)), TIMBER_DARK)
    # the ramps up into the hold
    for s in (-1.0, 1.0):
        _stair_open(b, "z", s * 30.0, s * 12.2, door[0] + 0.6, door[1] - 0.6, 0.0, HOLD + 0.3, TIMBER_PALE, 1.4)
        z0, z1 = sorted((s * 8.6, s * 12.2))
        slab(b, rect(door[0], door[1], z0, z1), HOLD + 0.3, 1.0, TIMBER_PALE, studs=True)
        for x in door:
            z0, z1 = sorted((s * 8.6, s * 12.8))
            bx(b, x - 0.4, x + 0.4, HOLD + 0.3, 20.0, z0, z1, TIMBER_DARK)
            for k in range(6):
                f = (k + 0.5) / 6.0
                b.box([x, HOLD * (1.0 - f) + 1.8, s * (12.6 + 17.4 * f)], [0.3, 2.8, 0.3], GOLD)
    # the deck, its hatch, the bulwarks
    hatch = rect(214.0, 230.0, -8.2, -2.2)
    for piece in carve(rect(170.0, 252.0, -13.0, 13.0), [hatch]) + [rect(166.5, 170.0, -10.0, 10.0), rect(163.6, 166.5, -6.6, 6.6)]:
        slab(b, piece, DECK, 1.0, TIMBER_PALE, studs=True)
    _stair_open(b, "x", 214.0, 230.0, -8.2, -2.2, HOLD + 0.3, DECK, TIMBER, 1.5)
    _balustrade(b, "x", -1.8, 214.0, 230.0, DECK, 2.6, GOLD, "#ffe9c8")
    _balustrade(b, "z", 213.6, -8.4, -1.6, DECK, 2.6, GOLD, "#ffe9c8")
    for s in (-1.0, 1.0):
        n = 14
        for k in range(n):
            u0, u1 = 170.0 + (232.0 - 170.0) * k / n, 170.0 + (232.0 - 170.0) * (k + 1) / n
            bx(b, u0, u1, DECK, DECK + (3.0 if k % 3 else 1.6), *sorted((s * 12.4, s * 13.0)), (WHITE, CRIMSON)[k % 2])
        bx(b, 166.5, 170.0, DECK, DECK + 3.0, *sorted((s * 9.4, s * 10.0)), WHITE)
        bx(b, 163.6, 166.5, DECK, DECK + 3.0, *sorted((s * 6.0, s * 6.6)), WHITE)
    bx(b, 163.0, 163.6, DECK, DECK + 3.0, -6.6, 6.6, WHITE)
    beam(b, [165.0, DECK + 0.8, 0.0], [140.0, DECK + 9.0, 0.0], 1.3, 1.3, TIMBER_DARK)
    # the poop: the captain's cabin and the deck over it
    px0, px1, py = 234.0, 252.0, DECK
    wins = [(-9.0, -4.4, py + 4.0, py + 8.0), (-2.3, 2.3, py + 4.0, py + 8.0), (4.4, 9.0, py + 4.0, py + 8.0)]
    strata(b, "z", px1 - 0.8, 1.6, -13.0, 13.0, py, py + 10.0, wins, band=2.5, colours=(TIMBER, "#a87a4c", TIMBER_PALE), relief=0.2)
    strata(b, "z", px0 + 0.8, 1.6, -13.0, 7.0, py, py + 10.0, [(-4.0, 3.0, py - 1.0, py + 8.8)], band=2.5, colours=(TIMBER, "#a87a4c", TIMBER_PALE), relief=0.2)
    for s in (-1.0, 1.0):
        strata(b, "x", s * 12.2 if s < 0 else 6.2, 1.6, px0 + 1.6, px1 - 1.6, py, py + 10.0, [(240.0, 246.0, py + 4.0, py + 8.0)], band=2.5,
               colours=(TIMBER, "#a87a4c", TIMBER_PALE), relief=0.2)
        pane(b, "x", s * 12.2 if s < 0 else 6.2, 240.0, 246.0, py + 4.0, py + 8.0, "#ffe2a0", 0.5)
    for p, q, y0, y1 in wins:
        pane(b, "z", px1 - 0.8, p, q, y0, y1, "#ffe2a0", 0.5)
        _sill(b, "z", px1, 1.0, p, q, y0, y1, GOLD, False)
    _frame(b, "z", px0 + 0.8, 2.4, -4.0, 3.0, py - 0.4, py + 8.8, GOLD)
    roof = py + 11.0
    slab(b, rect(px0 - 0.6, px1, -13.0, 7.0), roof, 1.0, TIMBER_PALE, studs=True)
    slab(b, rect(px0 + 2.0, px1, 7.0, 13.0), roof, 1.0, TIMBER_PALE, studs=True)
    _stair_open(b, "x", px0 - 14.0, px0 + 2.0, 7.0, 12.3, py, roof, TIMBER, 1.45)
    for ax, at, lo, hi in (("x", -12.6, px0 - 0.6, px1), ("x", 12.6, px0 + 2.0, px1), ("z", px1 - 0.4, -12.2, 12.2), ("z", px0 - 0.2, -12.2, 7.0)):
        _balustrade(b, ax, at, lo, hi, roof, 2.6, GOLD, "#ffe9c8")
    b.cyl([244.0, roof + 1.6, 3.0], [0.8, 3.2, 0.8], TIMBER_DARK)
    note("helm", 243.2, roof + 3.6, 3.0)
    letters(b, px1 + 0.1, 20.6, 0.0, "SALT OF THE EARTH", 1.7, CRIMSON, "#fff3d6", "x+", 0.35)
    for s in (-1.0, 1.0):
        b.box([px1 + 0.4, py + 9.0, s * 11.6], [1.4, 2.0, 1.4], WARM, collide=False, material="neon")
        b.box([px1 + 0.4, py + 10.3, s * 11.6], [1.8, 0.6, 1.8], GOLD, collide=False, material="metal")
    # inside the cabin: a chart of the flat with nothing on it, a bunk, a globe, a ship in a bottle in a ship
    bx(b, 243.0, 248.6, py, py + 2.8, -4.0, 2.0, TIMBER_DARK)
    b.box([245.8, py + 2.86, -1.0], [5.0, 5.4, 0.1], WHITE, r=[-math.pi / 2.0, 0.0, 0.0], collide=False, decal="ww_chart")
    bx(b, 236.0, 243.0, py, py + 1.8, -11.2, -8.0, TIMBER)
    bx(b, 236.2, 242.8, py + 1.8, py + 2.3, -11.0, -8.2, AZURE, studs=True)
    b.cyl([249.0, py + 1.4, 4.0], [1.0, 2.8, 1.0], BRASS, material="metal")
    note("globe", 249.0, py + 4.2, 4.0, 2.6)
    b.cyl([248.6, py + 4.4, -9.6], [1.6, 3.4, 1.6], "#cfeef6", r=[0.0, 0.0, math.pi / 2.0], collide=False, material="glass", alpha=0.5)
    bx(b, 247.0, 250.2, py, py + 3.5, -11.0, -8.4, TIMBER_DARK)
    b.box([248.6, py + 4.3, -9.6], [1.4, 0.5, 0.5], CRIMSON, collide=False)
    b.box([248.6, py + 4.9, -9.6], [0.1, 0.9, 0.7], WHITE, collide=False)
    # in the hold: cargo (salt), hammocks, a stove, lamps
    y = HOLD + 0.3
    for k, (x, z, w, h, col) in enumerate(((173.0, -5.8, 4.6, 4.6, TIMBER), (173.4, -1.0, 3.6, 3.6, TIMBER_PALE), (173.0, -5.6, 3.4, 8.0, TIMBER_PALE),
                                           (185.0, 6.2, 3.8, 3.8, TIMBER), (189.0, 6.2, 3.6, 6.8, TIMBER_PALE), (244.0, -5.6, 5.0, 5.0, TIMBER),
                                           (239.4, -6.2, 3.6, 3.6, TIMBER_PALE))):
        bx(b, x - w / 2.0, x + w / 2.0, y if k != 2 else y + 4.6, y + h, z - w / 2.0, z + w / 2.0, col, studs=True)
    for x, z, col in ((184.0, -6.4, CORAL), (187.0, -6.6, TIMBER), (209.0, 6.6, TEAL), (212.4, 6.4, TIMBER), (243.0, 6.2, MARIGOLD)):
        barrel(b, x, y, z, col)
    for x, z in ((224.0, 6.4), (232.0, 6.4)):
        b.box([x, y + 3.6, z], [5.4, 0.3, 2.2], (ROSE, SKYBLUE)[int(x) % 2], collide=False, r=[0.0, 0.0, 0.03])
        for s in (-1, 1):
            b.box([x + s * 3.6, y + 4.6, z], [2.4, 0.14, 0.14], TIMBER_PALE, r=[0.0, 0.0, s * 0.8], collide=False)
    for x in (184.0, 201.0, 220.0, 236.0):
        b.box([x, DECK - 2.0, 0.0 if x != 220.0 else 4.0], [0.2, 0.8, 0.2], IRON, collide=False)
        b.box([x, DECK - 3.0, 0.0 if x != 220.0 else 4.0], [1.2, 1.4, 1.2], WARM, collide=False, material="neon")
    # masts: the client hangs their sails and trims them to the wind
    for x, top, foot in ((184.0, 66.0, DECK), (208.0, 74.0, DECK), (242.0, 58.0, roof)):
        bx(b, x - 1.0, x + 1.0, foot, top, -1.0, 1.0, TIMBER)
        for k in range(3):
            u = foot + 2.0 + (top - foot) * k * 0.3
            bx(b, x - 1.25, x + 1.25, u, u + 0.8, -1.25, 1.25, GOLD, material="metal")
    bx(b, 208.0 - 3.4, 208.0 + 3.4, 58.0, 59.0, -3.4, 3.4, TIMBER_DARK)
    for s in (-1.0, 1.0):
        bx(b, 204.6, 211.4, 59.0, 61.4, *sorted((s * 3.0, s * 3.4)), CRIMSON)
        bx(b, *sorted((208.0 + s * 3.0, 208.0 + s * 3.4)), 59.0, 61.4, -3.0, 3.0, CRIMSON)
    note("shipsails", 0.0, 0.0, 0.0)
    note("figurehead", 159.6, 20.0, 0.0)
    for x, z in ((196.0, 10.6), (180.0, -10.4)):
        bx(b, x - 1.5, x + 1.5, DECK, DECK + 2.6, z - 1.5, z + 1.5, TIMBER, studs=True)
    b.mark("perch", 200.0, DECK, 9.6)
    b.mark("perch", 246.0, roof, -6.0)
    # under her, out of the sun: somebody has moved in
    bx(b, 214.0, 219.0, 0.4, 1.4, -4.0, 4.0, CORAL, studs=True)
    note("camper", 209.0, CRUST.top(209.0, 0.0), 0.0)
    signpost(b, 158.0, 22.0, "NO ANCHORING", "x-", 7.0, 2.2)
    keep(158.0, 254.0, -20.0, 20.0)
    keep(195.0, 207.0, -32.0, 32.0)
    b.landmark(206.0, 0.0, "the Windwagon")


def _lagoon(b: ArenaArea, rng: random.Random) -> None:
    """The rose lagoon round her wheels: flamingos, and the warm springs."""
    for k, (x, z) in enumerate(((150.0, -12.0), (158.0, 34.0), (262.0, -26.0), (268.0, 22.0), (174.0, -36.0), (246.0, 40.0), (276.0, -4.0))):
        note("flamingos", x, z, 5 + k % 3)
    for x, z in ((140.0, 26.0), (276.0, -40.0)):
        b.cyl([x, 0.35, z], [7.0, 0.7, 7.0], WHITE)
        b.cyl([x, 0.8, z], [4.6, 0.5, 4.6], TURQUOISE, collide=False)
        note("springs", x, 1.0, z)
        keep(x - 4.0, x + 4.0, z - 4.0, z + 4.0)
    b.landmark(268.0, 0.0, "the rose lagoon")


# ========================================================== the west end
def _shed(b: ArenaArea, area: Rect, y: float, h: float, colours: Sequence[str], accent: str, doors, windows, roof: Sequence[str],
          floor: str = TIMBER_PALE) -> None:
    """A big boarded shed: walls in bands of board, a stepped roof along x
    that is open to its beams inside."""
    x0, x1, z0, z1 = area
    bx(b, x0 - 2.0, x1 + 2.0, 0.0, y, z0 - 2.0, z1 + 2.0, "#e6d9c4", studs=True)
    slab(b, rect(x0 + 1.6, x1 - 1.6, z0 + 1.6, z1 - 1.6), y + 0.4, 0.4, floor, studs=True)
    for side in ("x-", "x+", "z-", "z+"):
        axis, out = ("z" if side[0] == "x" else "x"), (-1.0 if side[1] == "-" else 1.0)
        face = {"x-": x0, "x+": x1, "z-": z0, "z+": z1}[side]
        lo, hi = (z0, z1) if axis == "z" else (x0 + 1.6, x1 - 1.6)
        holes = [(a, c, y - 1.0, head) for a, c, head in doors.get(side, ())] + list(windows.get(side, ()))
        strata(b, axis, face - out * 0.8, 1.6, lo, hi, y, y + h, holes, band=1.6, colours=colours, relief=0.16)
        for a, c, head in doors.get(side, ()):
            _frame(b, axis, face - out * 0.8, 2.4, a, c, y, head, accent)
            at = (face - 1.6, face) if out > 0 else (face, face + 1.6)
            slab(b, rect(at[0], at[1], a, c) if axis == "z" else rect(a, c, at[0], at[1]), y + 0.4, 0.4, accent)
        for a, c, sill, top in windows.get(side, ()):
            pane(b, axis, face - out * 0.8, a, c, sill, top)
            _sill(b, axis, face, out, a, c, sill, top, accent, False)
    # beams across, then tiers of roof closing over them; gables filled in
    n = 5
    for k in range(n):
        x = x0 + 4.0 + k * (x1 - x0 - 8.0) / (n - 1)
        bx(b, x - 0.6, x + 0.6, y + h - 1.2, y + h, z0 + 1.6, z1 - 1.6, TIMBER_DARK)
    tiers, deep = 6, (z1 - z0) / 2.0 + 1.8
    mid = (z0 + z1) / 2.0
    for k in range(tiers):
        w0, w1 = deep * (1.0 - k / tiers), deep * (1.0 - (k + 1) / tiers)
        yy = y + h + k * 1.7
        for s in (-1.0, 1.0):
            a, c = sorted((mid + s * w0, mid + s * max(0.0, w1 - 0.8)))
            bx(b, x0 - 1.6, x1 + 1.6, yy, yy + 1.7, a, c, roof[k % len(roof)], studs=True)
        for x in (x0 + 0.8, x1 - 0.8):
            if w1 > 1.0 and k > 0:
                bx(b, x - 0.7, x + 0.7, yy - 0.0, yy + 1.7, mid - w1 + 0.8, mid + w1 - 0.8, colours[k % len(colours)])
            elif k == 0:
                bx(b, x - 0.7, x + 0.7, yy, yy + 1.7, mid - w1 + 0.8, mid + w1 - 0.8, colours[0])


def _land_yacht(b: ArenaArea, x: float, y: float, z: float, f: float, cloth: str, n: int = 0) -> None:
    """A land yacht drawn up on her three wheels, bow to ``f`` along x: a
    hull to crouch behind, a mast; the client keeps her sail."""
    bx(b, x - 5.0, x + 5.0, y + 1.3, y + 2.9, z - 1.5, z + 1.5, cloth)
    bx(b, *sorted((x + f * 5.0, x + f * 7.4)), y + 1.4, y + 2.6, z - 0.9, z + 0.9, WHITE)
    bx(b, *sorted((x - f * 1.0, x - f * 4.4)), y + 2.9, y + 3.5, z - 1.7, z + 1.7, WHITE)
    bx(b, *sorted((x - f * 3.6, x - f * 4.6)), y + 0.9, y + 1.5, z - 5.6, z + 5.6, IRON, material="metal")
    for px, pz in ((x + f * 6.6, z), (x - f * 4.1, z - 5.8), (x - f * 4.1, z + 5.8)):
        b.cyl([px, y + 1.3, pz], [2.6, 0.6, 2.6], INK, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        b.cyl([px, y + 1.3, pz], [1.1, 0.8, 1.1], GOLD, r=[math.pi / 2.0, 0.0, 0.0], collide=False, material="metal")
        bx(b, px - 0.9, px + 0.9, y, y + 2.4, pz - 0.4, pz + 0.4, INK, alpha=0.0)
    b.cyl([x + f * 1.4, y + 9.4, z], [0.5, 13.0, 0.5], TIMBER_PALE)
    note("yachtsail", x + f * 1.4, y + 3.6, z, f, cloth, n)
    keep(x - 8.0, x + 8.0, z - 7.0, z + 7.0)


def _sail_loft(b: ArenaArea) -> None:
    """The Sail Loft: every sail on the flat was cut on this floor.  One is
    being sewn now, and has been for some time; the rest hang from the
    beams.  A gallery round two sides, a slip out to the lake."""
    x0, x1, z0, z1 = LOFT
    y = LOFT_Y
    _shed(b, LOFT, y, 17.0, (CREAM, "#f7efdf", "#e9dcc2"), CRIMSON,
          {"z+": [(x0 + 20.0, x0 + 34.0, y + 12.6)], "x+": [(z0 + 14.0, z0 + 26.0, y + 12.6)]},
          {"x-": [(z0 + 8.0, z0 + 18.0, y + 5.0, y + 11.0), (z0 + 26.0, z0 + 36.0, y + 5.0, y + 11.0)],
           "z-": [(x0 + 8.0, x0 + 18.0, y + 5.0, y + 11.0), (x0 + 38.0, x0 + 48.0, y + 5.0, y + 11.0)],
           "z+": [(x0 + 6.0, x0 + 14.0, y + 5.0, y + 11.0), (x0 + 41.0, x0 + 50.0, y + 5.0, y + 11.0)]}, (CRIMSON, "#a81e14"))
    f = y + 0.4
    # the gallery: along the north and west walls, up a stair in the corner
    g = y + 12.4
    for piece in (rect(x0 + 1.6, x1 - 1.6, z0 + 1.6, z0 + 11.0), rect(x0 + 1.6, x0 + 10.0, z0 + 11.0, z1 - 1.6)):
        slab(b, piece, g, 0.8, TIMBER, studs=True)
    _stair_open(b, "x", x1 - 6.0, x1 - 22.0, z0 + 11.0, z0 + 16.6, f, g, TIMBER, 1.5)
    slab(b, rect(x1 - 27.4, x1 - 22.0, z0 + 11.0, z0 + 16.6), g, 0.8, TIMBER, studs=True)
    _balustrade(b, "x", z0 + 11.3, x1 - 21.6, x1 - 1.6, g, 2.6, CRIMSON, "#ffe9c8")
    _balustrade(b, "x", z0 + 11.3, x0 + 10.0, x1 - 27.6, g, 2.6, CRIMSON, "#ffe9c8")
    _balustrade(b, "x", z0 + 16.9, x1 - 27.6, x1 - 21.6, g, 2.6, CRIMSON, "#ffe9c8")
    _balustrade(b, "z", x1 - 27.7, z0 + 11.6, z0 + 16.6, g, 2.6, CRIMSON, "#ffe9c8")
    _balustrade(b, "z", x0 + 10.3, z0 + 11.6, z1 - 1.8, g, 2.6, CRIMSON, "#ffe9c8")
    for x, z in ((x0 + 10.0, z0 + 11.0), (x0 + 10.0, z1 - 6.0), (x0 + 28.0, z0 + 11.0), (x1 - 4.0, z0 + 11.0)):
        bx(b, x - 0.6, x + 0.6, f, g - 0.8, z - 0.6, z + 0.6, TIMBER_DARK)
    # the floor: a crimson sail spread out, the machine, bolts of cloth, benches
    b.box([x0 + 27.0, f + 0.04, z0 + 28.0], [26.0, 16.0, 0.08], WHITE, r=[-math.pi / 2.0, 0.0, 0.0], collide=False, decal="ww_crest_red")
    bx(b, x0 + 13.0, x0 + 17.4, f, f + 2.8, z0 + 24.0, z0 + 26.4, TIMBER_DARK)
    note("sewer", x0 + 15.2, f, z0 + 25.2)
    for k in range(6):
        b.cyl([x1 - 5.0, f + 0.9 + (k // 3) * 1.7, z0 + 30.0 + (k % 3) * 2.0], [1.7, 8.0, 1.7],
              (CRIMSON, WHITE, AZURE, MARIGOLD, TEAL, ROSE)[k], r=[0.0, 0.0, math.pi / 2.0], collide=False)
    bx(b, x1 - 9.0, x1 - 1.8, f, f + 3.2, z0 + 29.0, z0 + 35.0, WHITE, alpha=0.0)
    for k, c in enumerate((AZURE, MARIGOLD, CRIMSON, TEAL)):
        note("hungsail", x0 + 20.0 + k * 8.4, y + 16.0, z0 + 22.0 + (k % 2) * 9.0, c)
    note("chandelier_small", x0 + 27.0, y + 15.4, z0 + 28.0)
    board(b, x0 + 27.0, y + 15.0, z1 + 0.5, 20.0, 2.6, "SAIL LOFT", "z+", INK, "#ffe9b8")
    keep(x0 - 3.0, x1 + 3.0, z0 - 3.0, z1 + 3.0)
    b.landmark(-364.0, -218.0, "the Sail Loft")


def _weigh_house(b: ArenaArea) -> None:
    """The Weigh House: the salt comes in here by the barrow and goes out
    by the sack, and a very large pair of scales says who is owed what."""
    x0, x1, z0, z1 = WEIGH
    y = WEIGH_Y
    _shed(b, WEIGH, y, 17.0, (SALT, "#e6eef2", "#f6f1e6"), TEAL,
          {"z-": [(x0 + 20.0, x0 + 34.0, y + 12.6)], "x+": [(z0 + 18.0, z0 + 30.0, y + 12.6)]},
          {"x-": [(z0 + 8.0, z0 + 18.0, y + 5.0, y + 11.0), (z0 + 26.0, z0 + 36.0, y + 5.0, y + 11.0)],
           "z+": [(x0 + 8.0, x0 + 18.0, y + 5.0, y + 11.0), (x0 + 38.0, x0 + 48.0, y + 5.0, y + 11.0)],
           "z-": [(x0 + 6.0, x0 + 14.0, y + 5.0, y + 11.0), (x0 + 41.0, x0 + 50.0, y + 5.0, y + 11.0)]}, (TEAL, "#128a82"))
    f = y + 0.4
    g = y + 12.4
    for piece in (rect(x0 + 1.6, x1 - 1.6, z1 - 11.0, z1 - 1.6), rect(x0 + 1.6, x0 + 10.0, z0 + 1.6, z1 - 11.0)):
        slab(b, piece, g, 0.8, TIMBER, studs=True)
    _stair_open(b, "x", x1 - 6.0, x1 - 22.0, z1 - 16.6, z1 - 11.0, f, g, TIMBER, 1.5)
    slab(b, rect(x1 - 27.4, x1 - 22.0, z1 - 16.6, z1 - 11.0), g, 0.8, TIMBER, studs=True)
    _balustrade(b, "x", z1 - 11.3, x1 - 21.6, x1 - 1.6, g, 2.6, TEAL)
    _balustrade(b, "x", z1 - 11.3, x0 + 10.0, x1 - 27.6, g, 2.6, TEAL)
    _balustrade(b, "x", z1 - 16.9, x1 - 27.6, x1 - 21.6, g, 2.6, TEAL)
    _balustrade(b, "z", x1 - 27.7, z1 - 16.6, z1 - 11.6, g, 2.6, TEAL)
    _balustrade(b, "z", x0 + 10.3, z0 + 1.8, z1 - 11.6, g, 2.6, TEAL)
    for x, z in ((x0 + 10.0, z1 - 11.0), (x0 + 10.0, z0 + 6.0), (x0 + 28.0, z1 - 11.0), (x1 - 4.0, z1 - 11.0)):
        bx(b, x - 0.6, x + 0.6, f, g - 0.8, z - 0.6, z + 0.6, TIMBER_DARK)
    # the heap, against the west wall under the gallery; the scales; sacks, barrows
    for k, (w, h) in enumerate(((13.0, 2.0), (10.0, 4.0), (7.0, 6.0), (4.0, 7.6))):
        bx(b, x0 + 16.0 - w / 2.0, x0 + 16.0 + w / 2.0, f + (0.0 if k == 0 else (2.0, 4.0, 6.0)[k - 1]), f + h, z0 + 12.0 - w / 2.0, z0 + 12.0 + w / 2.0,
           WHITE, studs=True)
    b.cyl([x0 + 36.0, f + 0.5, z0 + 22.0], [5.0, 1.0, 5.0], TIMBER_DARK)
    b.cyl([x0 + 36.0, f + 5.4, z0 + 22.0], [0.9, 9.0, 0.9], BRASS, material="metal")
    note("scales", x0 + 36.0, f + 9.8, z0 + 22.0)
    for k in range(9):
        sack(b, x1 - 4.4 - (k % 3) * 2.4, f + (k // 6) * 2.0, z0 + 5.0 + ((k // 3) % 2) * 2.0, (IVORY, "#e8d4b0", "#f4ead6")[k % 3], 1.0)
    for k in range(4):
        sack(b, x0 + 5.0, g, z0 + 6.0 + k * 2.6, IVORY)
    note("chandelier_small", x0 + 27.0, y + 15.4, z0 + 20.0)
    board(b, x0 + 27.0, y + 15.0, z0 - 0.5, 20.0, 2.6, "WEIGH HOUSE", "z-", INK, "#ffe9b8")
    keep(x0 - 3.0, x1 + 3.0, z0 - 3.0, z1 + 3.0)
    b.landmark(-364.0, 218.0, "the Weigh House")


def _cellars(b: ArenaArea) -> None:
    """The world's biggest salt cellar, and the pepper that came to see it."""
    x, z = -306.0, 204.0
    y = CRUST.top(x, z)
    b.cyl([x, y + 1.2, z], [15.0, 2.4, 15.0], "#dfe6ec", material="metal")
    b.cyl([x, y + 9.4, z], [11.4, 14.0, 11.4], WHITE, collide=False)
    b.cyl([x, y + 12.4, z], [13.0, 20.0, 13.0], "#cfeaf6", material="glass", alpha=0.3)
    b.cyl([x, y + 23.8, z], [14.0, 3.0, 14.0], "#c8d2da", material="metal")
    b.add("hemi", [x, y + 27.4, z], [13.4, 4.4, 13.4], "#dfe6ec", collide=False, material="metal")
    for k in range(7):
        a = k * math.pi / 3.0
        r = 0.0 if k == 6 else 3.0
        b.cyl([x + math.cos(a) * r, y + 29.4 - (0.0 if k == 6 else 0.5), z + math.sin(a) * r], [1.0, 0.5, 1.0], INK, collide=False)
    for k in range(4):
        a = k * math.pi / 2.0 + math.pi / 4.0
        beam(b, [x + math.cos(a) * 6.7, y + 2.4, z + math.sin(a) * 6.7], [x + math.cos(a) * 6.7, y + 22.4, z + math.sin(a) * 6.7], 0.6, 0.6, WHITE)
    painted(b, x, y + 12.6, z - 6.9, 7.0, 7.0, "ww_s", "z-", WHITE, 0.3)
    keep(x - 8.0, x + 8.0, z - 8.0, z + 8.0)
    x, z = -306.0, -204.0
    y = CRUST.top(x, z)
    for k, (w, h, c) in enumerate(((13.0, 3.0, TIMBER_DARK), (10.0, 3.0, TIMBER), (8.0, 9.0, TIMBER_DARK), (10.6, 2.4, TIMBER), (12.0, 5.0, TIMBER_DARK), (9.0, 3.0, TIMBER))):
        base = y + sum((3.0, 3.0, 9.0, 2.4, 5.0, 3.0)[:k])
        b.cyl([x, base + h / 2.0, z], [w, h, w], c)
    b.sphere([x, y + 27.0, z], [5.0, 4.4, 5.0], BRASS, collide=False, material="metal")
    painted(b, x, y + 10.4, z + 4.4, 5.0, 5.0, "ww_p", "z+", TIMBER_DARK, 0.3)
    board(b, x, y + 4.6, z + 5.6, 8.0, 1.6, "PEPPER ~ VISITING", "z+", WHITE, INK)
    keep(x - 8.0, x + 8.0, z - 8.0, z + 8.0)
    b.landmark(-306.0, 204.0, "the salt cellar")
    b.landmark(-306.0, -204.0, "the pepper mill")


def _flag_garden(b: ArenaArea) -> None:
    """The Flag Garden: everybody who comes this far plants a flag.  None
    of these countries can be found on a map, though several have written
    to ask."""
    n = 0
    for (q, r), h in sorted(CRUST.h.items()):
        x, z = centre(q, r)
        if not (-372.0 < x < -270.0 and abs(z) < 46.0):
            continue
        for k in range(3 if h > 1.6 else 2):
            a = k * 2.1 + _hash(q, r) * 6.0
            fx, fz = x + math.cos(a) * 6.4, z + math.sin(a) * 6.0
            tall = 11.0 + _hash(q + k, r) * 7.0
            b.cyl([fx, h + tall / 2.0, fz], [0.44, tall, 0.44], WHITE)
            b.sphere([fx, h + tall + 0.2, fz], [0.8, 0.8, 0.8], GOLD, collide=False, material="metal")
            note("flags", fx, h + tall - 1.5, fz, 4.4, 2.7, n % 8, (CRIMSON, TEAL, AZURE, MARIGOLD, "#8a6ad8", "#2f8a4e", CORAL, INK, ROSE)[(n * 4 + n // 8) % 9])
            n += 1
            keep(fx - 0.8, fx + 0.8, fz - 0.8, fz + 0.8)
    x, z = -320.0, 0.0
    y = CRUST.top(x, z)
    b.cyl([x, y + 0.5, z], [9.0, 1.0, 9.0], WHITE)
    b.cyl([x, y + 1.3, z], [6.0, 0.6, 6.0], BLUSH)
    for k, (ny, facing) in enumerate(((4.4, "z+"), (4.4, "z-"))):
        board(b, x, y + ny, z + (0.4 if facing == "z+" else -0.4), 9.6, 4.4,
              ("REPUBLIC OF TUESDAY ~ DUCHY OF SOCKS ~ UPPER ELBOW", "NORTH NORTH ~ THE UNITED PUDDLES ~ GREATER GRAVY")[k], facing, WHITE, INK)
    b.box([x, y + 4.4, z], [10.2, 5.0, 0.5], TIMBER_DARK)
    for s in (-1, 1):
        b.box([x + s * 4.4, y + 1.9, z], [0.6, 1.4, 0.6], TIMBER_DARK)
    keep(x - 5.5, x + 5.5, z - 5.0, z + 5.0)
    signpost(b, -286.0, 4.0, "PLANT YOURS. MIND THE OTHERS", "x+", 10.0, 2.4)
    b.landmark(-320.0, 0.0, "the Flag Garden")


def _on_the_mirror(b: ArenaArea, rng: random.Random) -> None:
    """What stands out on the open water: raked salt in rows, yachts drawn
    up, blocks cut and left, the photographer and the dinosaur."""
    for k in range(4):
        for j in range(2):
            for s in (-1.0, 1.0):
                x, z = -206.0 + k * 17.0 + (j % 2) * 8.0, s * (52.0 + j * 15.0)
                if CRUST.top(x, z) > 0.1 or not free(x, z, 1.0):
                    continue
                w = 9.0 + _hash(k, j) * 2.5
                salt_cone(b, x, z, w, w * 0.62, 0.0)
                keep(x - w / 2.0, x + w / 2.0, z - w / 2.0, z + w / 2.0)
    for n, (x, z, f, c) in enumerate(((-262.0, -62.0, 1.0, CRIMSON), (-262.0, 62.0, 1.0, AZURE), (-296.0, -84.0, 1.0, MARIGOLD), (-296.0, 84.0, 1.0, TEAL),
                                      (112.0, -14.0, -1.0, CORAL), (112.0, 14.0, -1.0, "#8a6ad8"), (300.0, -62.0, -1.0, SKYBLUE), (300.0, 62.0, -1.0, ROSE))):
        _land_yacht(b, x, CRUST.top(x, z), z, f, c, n)
    # ice-house blocks: salt cut from the flat and stood on its edge to dry
    for x, z, rows in ((-84.0, -18.0, 3), (-84.0, 18.0, 3), (84.0, -14.0, 3), (84.0, 14.0, 3), (-70.0, 96.0, 2), (-70.0, -92.0, 2), (68.0, -96.0, 2),
                       (68.0, 96.0, 2), (118.0, -84.0, 2), (118.0, 78.0, 2), (-238.0, 34.0, 2), (-238.0, -30.0, 2), (298.0, 28.0, 2), (298.0, -28.0, 2)):
        if not free(x, z, 2.0, 12.0):
            continue
        y = CRUST.top(x, z)
        for r in range(rows):
            for k in range(rows - r):
                u = x - (rows - r - 1) * 2.2 + k * 4.4
                bx(b, u - 2.1, u + 2.1, y + r * 2.6, y + (r + 1) * 2.6, z - 1.5, z + 1.5, (SALT, BLUSH, FROST, CREAM)[(k + r * 2 + int(abs(x))) % 4], studs=True)
        keep(x - 7.0, x + 7.0, z - 2.5, z + 2.5)
    # the dinosaur: twenty paces off it is the size of a house
    x, z = -176.0, 12.0
    y = CRUST.top(x, z)
    note("dinosaur", x, y, z)
    for x0, x1, y0, y1, z0, z1 in ((-3.0, 2.6, 0.0, 9.6, -2.6, 2.6), (2.6, 6.8, 7.0, 13.4, -1.8, 1.8), (-7.6, -3.0, 2.6, 6.6, -1.3, 1.3), (-11.4, -7.6, 1.2, 4.0, -0.9, 0.9)):
        bx(b, x + x0, x + x1, y + y0, y + y1, z + z0, z + z1, CACTUS, alpha=0.0)
    keep(x - 13.0, x + 9.0, z - 5.0, z + 5.0)
    note("photographer", x + 34.0, 0.0, z + 1.0)
    signpost(b, x + 40.0, z - 9.0, "STAND HERE. LIE DOWN. LAUGH", "x+", 10.0, 2.4)
    b.landmark(x, z, "the dinosaur")


def _west(b: ArenaArea, rng: random.Random) -> None:
    _sail_loft(b)
    _weigh_house(b)
    _cellars(b)
    _flag_garden(b)
    _on_the_mirror(b, rng)


# =================================================== the blue galleries
FLOOR_Y, CEIL_Y = -14.0, -2.0
CELL = 2.0
HALL_ROOM = rect(-20.0, 24.0, -26.0, 26.0)
STATION_WELLS = (rect(-14.0, 12.0, -38.0, -30.0), rect(-14.0, 12.0, 30.0, 38.0))
PIT_HEADS = (rect(-160.0, -152.0, -56.0, -30.0), rect(-160.0, -152.0, 30.0, 56.0), rect(132.0, 140.0, 30.0, 56.0))
WINDOWS = (rect(-6.0, 6.0, -25.0, -15.0), rect(-6.0, 6.0, 15.0, 25.0))
CANAL = rect(28.0, 126.0, -2.0, 2.0)
ROOMS = (HALL_ROOM, rect(12.0, 24.0, -38.0, -26.0), rect(12.0, 24.0, 26.0, 38.0), STATION_WELLS[0], STATION_WELLS[1],
         rect(-146.0, -20.0, -8.0, 8.0), rect(-168.0, -146.0, -20.0, 20.0), rect(-160.0, -152.0, -56.0, -20.0), rect(-160.0, -152.0, 20.0, 56.0),
         rect(24.0, 126.0, -8.0, 8.0), rect(126.0, 146.0, -20.0, 20.0), rect(132.0, 140.0, 20.0, 56.0),
         rect(130.0, 142.0, -214.0, -20.0), rect(130.0, 152.0, -228.0, -214.0), rect(152.0, 192.0, -238.0, -206.0),
         # niches off the long gallery, and the two side chambers of the canal
         rect(142.0, 148.0, -60.0, -50.0), rect(124.0, 130.0, -92.0, -82.0), rect(142.0, 148.0, -124.0, -114.0), rect(124.0, 130.0, -156.0, -146.0),
         rect(142.0, 148.0, -188.0, -178.0), rect(60.0, 78.0, 8.0, 18.0), rect(60.0, 78.0, -18.0, -8.0), rect(-90.0, -76.0, 8.0, 16.0), rect(-90.0, -76.0, -16.0, -8.0))


# the walls from the foot up: a year's blue, a wet winter's white, a dust storm's rose
SEAMS = ((3.4, DEEP[0]), (0.35, "#cfe6f4"), (2.25, DEEP[1]), (0.25, "#f4c4cf"), (2.15, DEEP[2]), (0.45, WHITE), (2.15, DEEP[3]), (0.2, "#f4c4cf"),
         (3.0, DEEP[4]))


def _cells(area: Rect) -> Iterable[Tuple[int, int]]:
    for i in range(int(round(area[0] / CELL)), int(round(area[1] / CELL))):
        for j in range(int(round(area[2] / CELL)), int(round(area[3] / CELL))):
            yield i, j


def _boxes(cells) -> List[Rect]:
    """A set of cells as few rectangles as they will go into."""
    left = set(cells)
    out = []
    for key in sorted(left):
        if key not in left:
            continue
        i, j = key
        j1 = j
        while (i, j1 + 1) in left:
            j1 += 1
        i1 = i
        while all((i1 + 1, k) in left for k in range(j, j1 + 1)):
            i1 += 1
        for a in range(i, i1 + 1):
            for c in range(j, j1 + 1):
                left.discard((a, c))
        out.append(rect(i * CELL, (i1 + 1) * CELL, j * CELL, (j1 + 1) * CELL))
    return out


def _collar(b: ArenaArea, well: Rect, y0: float, y1: float, colour: str) -> None:
    """The sides of a hole through the crust."""
    a, c, d, e = well
    i, o = 0.16, 0.7
    bx(b, a - o, a + i, y0, y1, d - o, e + o, colour)
    bx(b, c - i, c + o, y0, y1, d - o, e + o, colour)
    bx(b, a + i, c - i, y0, y1, d - o, d + i, colour)
    bx(b, a + i, c - i, y0, y1, e - i, e + o, colour)


def _galleries(b: ArenaArea, rng: random.Random) -> None:
    """The Blue Galleries: the old working under the crust, twelve high,
    cut through salt that goes from white at the roof to the blue of deep
    ice underfoot, and lit by the day coming down through it."""
    dug = set()
    for area in ROOMS:
        dug.update(_cells(area))
    canal = set(_cells(CANAL))
    for r in _boxes(dug - canal):
        slab(b, r, FLOOR_Y, 1.0, "#d6e9f5", studs=True)
    slab(b, CANAL, FLOOR_Y - 1.0, 1.0, "#1b8f9a")
    wells = list(STATION_WELLS) + list(PIT_HEADS)
    WELLS.extend(wells + list(WINDOWS))
    open_ = set()
    for well in wells:
        open_.update(_cells(well))
    lids = [p for r in _boxes(dug - open_) for p in carve(r, list(WINDOWS))]
    for r in lids:
        slab(b, r, CEIL_Y + 1.2, 1.2, "#bcdcf0")
    # the walls, round every cell of it, laid blue at the foot and white at the top
    stair = set(_cells(rect(190.0, 226.0, -230.0, -218.0)))
    walls = set()
    for i, j in dug:
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                n = (i + di, j + dj)
                if n not in dug and n not in stair:
                    walls.add(n)
    for r in _boxes(walls):
        y0 = FLOOR_Y - 1.0
        for high, colour in SEAMS:
            bx(b, r[0], r[1], y0, y0 + high, r[2], r[3], colour)
            y0 += high
    for well in STATION_WELLS:
        _collar(b, well, CEIL_Y, LAKE + 0.85, ICE)
        z0, z1 = well[2] + 0.16, well[3] - 0.16
        steps(b, "x", well[0] + 0.2, well[1] - 2.4, z0, z1, LAKE + 1.4, FLOOR_Y, "#eaf4fa", rise=1.45, fill=FLOOR_Y - 0.6)
    for well in WINDOWS:
        _collar(b, well, CEIL_Y, 0.05, WHITE)
        slab(b, rect(well[0] + 0.16, well[1] - 0.16, well[2] + 0.16, well[3] - 0.16), 0.0, 0.5, "#c8f0fa", material="glass", alpha=0.3)
        for k in range(1, 3):
            u = well[0] + (well[1] - well[0]) * k / 3.0
            bx(b, u - 0.2, u + 0.2, -0.6, 0.07, well[2] + 0.16, well[3] - 0.16, GOLD, material="metal")
        keep(well[0] - 1.0, well[1] + 1.0, well[2] - 1.0, well[3] + 1.0)
    # daylight: thin places in the crust, six-sided like everything here
    n = 0
    for i, j in sorted(dug - open_):
        if i % 7 or j % 6:
            continue
        x, z = i * CELL + 1.0, j * CELL + 1.0
        if any(w[0] - 7.0 < x < w[1] + 7.0 and w[2] - 6.0 < z < w[3] + 6.0 for w in list(WINDOWS) + wells):
            continue
        if not all((i + di, j + dj) in dug for di in (-2, 2) for dj in (-1, 1)):
            continue
        b.add("ww_hex", [x, CEIL_Y - 0.03, z], [7.4, 0.3, 6.4], "#bfe6f4", collide=False, material="neon")
        b.add("ww_rim", [x, CEIL_Y - 0.1, z], [8.8, 0.5, 7.6], "#e8f6fc", collide=False)
        n += 1
        if n % 3 == 0:
            note("shaft", x, CEIL_Y, z, FLOOR_Y)
    _pit_heads(b)
    _crystal_hall(b)
    _whale(b)
    _canal(b)
    _long_gallery(b)
    _baths(b)


def _pit_heads(b: ArenaArea) -> None:
    """The ways down out on the flat: a parapet, a timber headframe, a
    winding wheel that still turns when nobody is winding."""
    for n, well in enumerate(PIT_HEADS):
        s = -1.0 if well[2] < 0 else 1.0
        x = (well[0] + well[1]) / 2.0
        near, far = (well[3], well[2]) if s < 0 else (well[2], well[3])         # near: the bottom of the stair, toward the middle
        _collar(b, well, CEIL_Y, 0.06, WHITE)
        steps(b, "z", near + s * 0.2, far, well[0] + 0.16, well[1] - 0.16, FLOOR_Y, 0.0, "#eaf4fa", rise=1.4, fill=FLOOR_Y - 0.6)
        for xx in (well[0] - 0.7, well[1] + 0.7):
            _balustrade(b, "z", xx, min(near, far) - (0.8 if s > 0 else 0.0), max(near, far) + (0.8 if s < 0 else 0.0), 0.0, 3.0, (MARIGOLD, TEAL, CORAL)[n], "#d8f2f8")
        _balustrade(b, "x", near - s * 0.7, well[0] - 0.4, well[1] + 0.4, 0.0, 3.0, (MARIGOLD, TEAL, CORAL)[n], "#d8f2f8")
        top = 17.0
        for sx in (-1.0, 1.0):
            for zz in (near + s * 3.0, near + s * 15.0):
                bx(b, x + sx * 6.4 - 0.7, x + sx * 6.4 + 0.7, 0.0, 14.0, zz - 0.7, zz + 0.7, TIMBER)
            beam(b, [x + sx * 6.4, 14.0, near + s * 3.0], [x + sx * 1.6, top, near + s * 9.0], 0.9, 0.9, TIMBER_DARK)
            beam(b, [x + sx * 6.4, 14.0, near + s * 15.0], [x + sx * 1.6, top, near + s * 9.0], 0.9, 0.9, TIMBER_DARK)
            bx(b, x + sx * 6.4 - 0.5, x + sx * 6.4 + 0.5, 13.0, 14.0, *sorted((near + s * 3.7, near + s * 14.3)), TIMBER_DARK)
        for zz in (near + s * 3.0, near + s * 15.0):
            bx(b, x - 5.7, x + 5.7, 13.0, 14.0, zz - 0.5, zz + 0.5, TIMBER_DARK)
        note("pitwheel", x, top + 1.0, near + s * 9.0, 8.0, (MARIGOLD, TEAL, CORAL)[n])
        board(b, x, 11.6, far + s * 0.0 - s * 11.0 + s * 0.0, 9.0, 2.2, "THE BLUE GALLERIES", "z-" if s < 0 else "z+", INK, "#ffe9b8")
        keep(well[0] - 8.0, well[1] + 8.0, min(near, far) - 4.0, max(near, far) + 4.0)
    b.landmark(-156.0, -44.0, "the north pit head")
    b.landmark(-156.0, 44.0, "the south pit head")
    b.landmark(136.0, 44.0, "the east pit head")


def _crystal(b: ArenaArea, x: float, y: float, z: float, h: float, w: float, lean: float, turn: float, colour: str, up: float = 1.0) -> None:
    """One big crystal of salt, leaning; a block inside it to bump into."""
    b.box([x, y + up * h * 0.46, z], [w, h, w], colour, r=[lean * math.cos(turn), turn, lean * math.sin(turn)], collide=False, material="glass", alpha=0.62)
    b.box([x, y + up * h * 0.46, z], [w * 0.5, h * 0.9, w * 0.5], WHITE, r=[lean * math.cos(turn), turn, lean * math.sin(turn)], collide=False,
          material="glass", alpha=0.5)
    if up > 0 and w > 1.0:
        bx(b, x - w * 0.42, x + w * 0.42, y, y + h * 0.7, z - w * 0.42, z + w * 0.42, WHITE, alpha=0.0)


def _crystal_hall(b: ArenaArea) -> None:
    """The Crystal Hall, right under the crossing: two windows in its roof
    up through the water to the station, crystals as tall as the room --
    and, hung from the ceiling, the other platform: bench, clock, ticket
    window and a passenger, all the right way up for somebody."""
    y = FLOOR_Y
    cols = ("#9fdcf4", "#cfeefc", "#f8c8d4", "#8fd0f0", "#e4f6ff")
    n = 0
    for cx, cz in ((-16.0, -21.0), (-16.0, 21.0), (20.0, -20.0), (20.0, 20.0)):
        for k in range(5):
            a = k * 1.26 + cx
            r = 0.0 if k == 0 else 3.0
            h = 10.6 if k == 0 else 5.0 + _hash(k, cx + cz) * 3.6
            _crystal(b, cx + math.cos(a) * r, y, cz + math.sin(a) * r, h, 3.2 if k == 0 else 1.7, 0.10 if k == 0 else 0.42, a, cols[(n + k) % 5])
        n += 1
        note("glitter", cx, y + 4.0, cz)
        keep(cx - 5.0, cx + 5.0, cz - 5.0, cz + 5.0)
    # the other platform
    c = CEIL_Y
    bx(b, -14.0, -2.0, c - 0.9, c, -8.0, 8.0, CREAM, studs=True)
    for zz in (-7.5, 7.5):
        b.box([-8.0, c - 0.92, zz], [11.0, 0.04, 0.5], MARIGOLD if zz < 0 else TEAL, collide=False)
    bx(b, -12.0, -10.0, c - 2.4, c - 0.9, -5.0, 1.0, TIMBER)
    bx(b, -12.4, -12.0, c - 4.3, c - 0.9, -5.0, 1.0, TIMBER_DARK)
    b.cyl([-4.0, c - 3.0, 5.4], [0.5, 4.2, 0.5], INK)
    b.cyl([-4.0, c - 4.0, 5.4], [3.0, 0.7, 3.0], WHITE, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    note("waiting", -10.6, c - 0.9, -2.4)
    painted(b, -8.0, c - 3.0, -8.2, 9.0, 2.2, "ww_sign_mw", "z-", INK, 0.3)
    board(b, -19.75, y + 6.6, 0.0 + 12.0, 9.0, 2.0, "OTHER PLATFORM ~ LOOK UP", "x+", WHITE, INK)
    b.landmark(2.0, 1.0, "the Crystal Hall")


def _whale(b: ArenaArea) -> None:
    """In the west gallery's walls, a whale.  It took the wrong turning when
    the sea went.  You walk in at its mouth and out past its tail."""
    bone, shade = "#fbf4e2", "#e8dcc0"
    x0, x1 = -128.0, -36.0
    n = 22
    for k in range(n):
        x = x0 + (x1 - x0) * k / (n - 1)
        s = math.sin(math.pi * (0.16 + 0.80 * k / (n - 1)))
        b.box([x, CEIL_Y - 1.1, 0.0], [2.6, 1.7, 2.0 + s], bone, collide=False)
        b.box([x, CEIL_Y - 2.2, 0.0], [1.0, 1.4, 0.7], shade, collide=False)
        if 1 <= k <= 16 and k % 1 == 0:
            for sz in (-1.0, 1.0):
                p = [[x, CEIL_Y - 1.4, sz * 1.0], [x + 0.6, CEIL_Y - 2.8, sz * 4.6], [x + 1.0, CEIL_Y - 6.0, sz * 7.0], [x + 0.8, FLOOR_Y + 1.8 + 5.0 * (1.0 - s), sz * 7.3]]
                for a, c in zip(p, p[1:]):
                    beam(b, a, c, 0.75, 0.75, bone)
    # the flippers' bones, the tail
    for sz in (-1.0, 1.0):
        for k in range(3):
            beam(b, [-104.0 + k * 1.4, -8.0, sz * 7.4], [-97.0 + k * 2.6, FLOOR_Y + 1.2, sz * (6.6 + 0.3 * k)], 0.6, 0.6, shade)
    # the skull, over and either side of the way in
    bx(b, -145.0, -131.0, CEIL_Y - 3.0, CEIL_Y, -5.4, 5.4, bone)
    bx(b, -148.5, -145.0, CEIL_Y - 2.2, CEIL_Y, -3.2, 3.2, bone)
    for sz in (-1.0, 1.0):
        bx(b, -146.0, -130.0, FLOOR_Y, FLOOR_Y + 1.7, *sorted((sz * 6.4, sz * 7.9)), bone)
        bx(b, -133.0, -130.0, FLOOR_Y + 1.7, CEIL_Y - 3.0, *sorted((sz * 6.4, sz * 7.9)), shade)
        bx(b, -139.0, -135.4, CEIL_Y - 4.6, CEIL_Y - 3.0, *sorted((sz * 3.4, sz * 6.4)), bone)
        b.box([-137.2, CEIL_Y - 2.4, sz * 5.48], [2.6, 2.0, 0.2], INK, collide=False)
    board(b, -147.75, -6.6, 13.0, 9.0, 2.4, "HE WAS IN A HURRY TOO", "x-", WHITE, INK)
    # the miners' mess in the end chamber
    y = FLOOR_Y
    bx(b, -166.0, -162.0, y, y + 2.6, -15.0, -4.0, TIMBER)
    for xx in (-168.0 + 0.6, -160.6):
        bx(b, xx, xx + 1.4, y, y + 1.4, -15.0, -4.0, TIMBER_DARK)
    for k in range(4):
        b.cyl([-164.0, y + 3.0, -13.6 + k * 2.8], [0.8, 0.8, 0.8], (WHITE, SKYBLUE)[k % 2], collide=False)
    for k in range(6):
        b.box([-167.8, y + 7.0, 4.0 + k * 2.2], [0.3, 1.8, 1.2], MARIGOLD, collide=False)
        b.box([-167.55, y + 6.8, 4.0 + k * 2.2], [0.3, 0.7, 0.6], WARM, collide=False, material="neon")
    note("miner", -163.4, y, 11.0)
    b.landmark(-82.0, 0.0, "the whale")
    # the side chambers: a shrine to a boot; a heap of blue salt in a cart
    bx(b, -86.0, -80.0, y, y + 1.6, 12.6, 15.4, WHITE, studs=True)
    b.box([-83.4, y + 2.6, 14.0], [1.0, 2.0, 1.2], TIMBER_DARK)
    b.box([-82.6, y + 1.95, 14.0], [2.4, 0.7, 1.2], TIMBER_DARK)
    for s in (-1, 1):
        b.box([-83.0 + s * 2.4, y + 2.1, 13.6], [0.4, 1.0, 0.4], WHITE, collide=False)
        b.box([-83.0 + s * 2.4, y + 2.8, 13.6], [0.3, 0.5, 0.3], WARM, collide=False, material="neon")
    board(b, -83.0, y + 6.4, 15.75, 8.0, 1.6, "THE FOUNDER'S BOOT", "z-", INK, "#ffe9b8")
    bx(b, -87.0, -79.0, y + 0.9, y + 3.4, -15.0, -11.4, IRON, material="metal")
    bx(b, -86.4, -79.6, y + 3.4, y + 4.4, -14.6, -11.8, DEEP[1], studs=True)
    for u in (-85.4, -80.6):
        for zz in (-15.2, -11.2):
            b.cyl([u, y + 0.9, zz], [1.8, 0.4, 1.8], INK, r=[math.pi / 2.0, 0.0, 0.0], collide=False)


def _canal(b: ArenaArea) -> None:
    """The east gallery: a canal of brine down the middle that shines by
    itself, bridges across it, a gondola nobody remembers ordering."""
    y = FLOOR_Y
    x0, x1, z0, z1 = CANAL
    b.box([(x0 + x1) / 2.0, y - 0.5, 0.0], [x1 - x0, 0.6, z1 - z0], "#2ad8dc", collide=False, material="glass", alpha=0.72)
    note("brine", x0, y - 0.16, x1, z1 - z0)
    for zz in (z0, z1):
        s = -1.0 if zz < 0 else 1.0
        w0, w1 = sorted((zz, zz + s * 0.8))
        bx(b, x0, x1, y, y + 0.5, w0, w1, WHITE)
    for k in range(5):
        x = 38.0 + k * 19.4
        bx(b, x - 3.0, x + 3.0, y - 0.1, y + 0.9, z0 - 0.9, z1 + 0.9, WHITE, studs=True)
        for zz in (z0 - 2.3, z1 + 0.9):
            bx(b, x - 3.0, x + 3.0, y, y + 0.45, zz, zz + 1.4, WHITE)
    gx = 87.0
    bx(b, gx - 5.0, gx + 5.0, y - 0.9, y + 0.7, -1.3, 1.3, INK)
    for s in (-1.0, 1.0):
        bx(b, *sorted((gx + s * 5.0, gx + s * 6.6)), y - 0.5, y + 1.8, -0.8, 0.8, INK)
        b.box([gx + s * 6.9, y + 2.4, 0.0], [0.5, 1.8, 0.4], GOLD, collide=False, material="metal")
    bx(b, gx - 2.0, gx + 1.0, y + 0.7, y + 1.3, -1.0, 1.0, CRIMSON)
    note("gondolier", gx + 3.4, y + 0.7, 0.0)
    # the side chambers: a garden of crystals; an organ of icicles
    for k in range(7):
        _crystal(b, 62.6 + k * 2.2, y, 15.0 - (k % 2) * 2.2, 3.0 + _hash(k, 9.0) * 5.0, 1.5, 0.28, k * 1.1, ("#9fdcf4", "#f8c8d4", "#cfeefc")[k % 3])
    note("glitter", 69.0, y + 4.0, 14.0)
    for k in range(13):
        h = 2.6 + abs(6 - k) * 0.62
        b.cone([62.4 + k * 1.1, CEIL_Y - h / 2.0, -15.6], [1.0, h, 1.0], ("#e4f6ff", "#9fdcf4")[k % 2], r=[math.pi, 0.0, 0.0], collide=False)
    bx(b, 66.0, 72.0, y, y + 1.5, -13.2, -11.6, WHITE, studs=True)
    board(b, 69.0, y + 7.6, -17.75, 8.0, 1.6, "PLEASE PLAY QUIETLY", "z+", INK, "#ffe9b8")
    b.landmark(76.0, 0.0, "the canal")


def _long_gallery(b: ArenaArea) -> None:
    """North to the hotel: a long gallery with people of salt in its
    niches, each doing something they were very good at."""
    y = FLOOR_Y
    for k, (x, z, face, name) in enumerate(((146.0, -55.0, -1.0, "CHAMPION SLEEPER"), (126.0, -87.0, 1.0, "FIRST OVER THE FLAT (WRONG WAY)"),
                                            (146.0, -119.0, -1.0, "NEVER ONCE LICKED A WALL"), (126.0, -151.0, 1.0, "LONGEST QUEUE, 1931"),
                                            (146.0, -183.0, -1.0, "SAW A BOAT"))):
        bx(b, x - 1.8, x + 1.8, y, y + 1.4, z - 2.2, z + 2.2, WHITE, studs=True)
        note("statues", x, y + 1.4, z, -face * math.pi / 2.0 * -1.0, k)
        bx(b, x - 0.9, x + 0.9, y + 1.4, y + 6.4, z - 1.1, z + 1.1, WHITE, alpha=0.0)
        board(b, x + face * 2.0, y + 0.8, z, 4.0, 1.0, name, "x+" if face > 0 else "x-", INK, "#ffe9b8")
        keep(x - 2.0, x + 2.0, z - 3.0, z + 3.0)
    for k in range(6):                       # a carpet of the hotel's, sent out to meet you
        z = -36.0 - k * 30.0
        bx(b, 133.4, 138.6, y, y + 0.08, z - 13.0, z + 13.0, CRIMSON, collide=False)
        for xx in (133.8, 138.2):
            bx(b, xx - 0.12, xx + 0.12, y + 0.08, y + 0.12, z - 13.0, z + 13.0, GOLD, collide=False)
    board(b, 136.0, y + 9.4, -20.25 + 0.0, 9.0, 1.8, "TO THE BATHS", "z+", INK, "#ffe9b8")
    b.landmark(136.0, -120.0, "the long gallery")


def _baths(b: ArenaArea) -> None:
    """The baths under the Grand Saline: three pools, warm, warmer and no.
    Columns of salt, towels, steam, a duck."""
    y = FLOOR_Y
    for k, (x0, x1, z0, z1, c, name) in enumerate(((156.0, 168.0, -236.0, -224.0, "#2ad8dc", "WARM"), (156.0, 168.0, -218.0, -208.0, "#f29ab0", "WARMER"),
                                                   (174.0, 188.0, -216.0, -208.0, "#f2a03c", "NO"))):
        for r in carve(rect(x0 - 1.2, x1 + 1.2, z0 - 1.2, z1 + 1.2), [rect(x0, x1, z0, z1)]):
            bx(b, r[0], r[1], y, y + 1.3, r[2], r[3], WHITE, studs=True)
        b.box([(x0 + x1) / 2.0, y + 0.55, (z0 + z1) / 2.0], [x1 - x0 - 0.02, 0.7, z1 - z0 - 0.02], c, collide=False, material="glass", alpha=0.78)
        note("steam", (x0 + x1) / 2.0, y + 1.0, (z0 + z1) / 2.0, (x1 - x0) * 0.4)
        board(b, (x0 + x1) / 2.0, y + 8.2, -206.25 if k else -237.75, 6.0, 1.7, name, "z-" if k else "z+", INK, "#ffe9b8")
    note("duck", 162.0, y + 0.95, -230.0)
    for x, z in ((172.0, -229.0), (184.0, -229.0), (172.0, -212.0)):
        for k in range(4):
            w = 1.3 if k % 2 else 1.0
            bx(b, x - w, x + w, y + k * 3.0, y + (k + 1) * 3.0, z - w, z + w, SALTY[(k + int(x)) % 6])
    for k in range(3):
        _lounger(b, 177.0 + k * 4.6, y, -233.6, 1.0, (CORAL, TEAL, MARIGOLD)[k])
    bx(b, 189.6, 191.6, y, y + 4.6, -216.0, -209.0, TIMBER)
    for k in range(4):
        b.box([189.5, y + 1.2 + (k // 2) * 2.0, -214.4 + (k % 2) * 3.4], [0.3, 1.2, 2.4], (WHITE, ROSE, SKYBLUE, WHITE)[k], collide=False)
    b.landmark(172.0, -222.0, "the baths")


# ================================================================= people
FOLK: List[List[Any]] = []
W_, N_, E_, S_ = -math.pi / 2.0, math.pi, math.pi / 2.0, 0.0       # which way somebody is looking
WAITS, TEA, TALKS, SITS, SPIES, CHEERS = range(6)


def folk(b: ArenaArea, x: float, y: float, z: float, yaw: float, job: str, k: float = 0, seat: float = 1.5, solid: bool = True) -> None:
    """Somebody at ``job``, and (if they stand about where people walk) a
    block the shape of them, so that nobody walks through them."""
    FOLK.append([x, y, z, job, yaw, k, seat])
    if solid:
        bx(b, x - 0.9, x + 0.9, y, y + 5.2, z - 0.9, z + 0.9, WHITE, alpha=0.0)


def _people(b: ArenaArea, rng: random.Random) -> None:
    """Who is about.  Everybody here has something to do, or is waiting for
    somebody who has."""
    def out(x: float, z: float, yaw: float, job: str, k: float = 0, **kw: Any) -> None:
        folk(b, x, CRUST.top(x, z), z, yaw, job, k, **kw)

    q = LAKE + 1.4
    # the station: the two behind the counters, the two on the benches, the two at the telescopes
    folk(b, 17.7, q, -34.0, W_, "waits", TEA, solid=False)
    folk(b, 17.7, q, 34.0, W_, "clerk", solid=False)
    folk(b, -18.0, q, -31.6, E_, "waits", SITS, 1.5, solid=False)
    folk(b, -18.0, q, 36.2, E_, "waits", SITS, 1.5, solid=False)
    folk(b, 2.6, RING_Y, -28.0, N_, "waits", SPIES)
    folk(b, -2.6, RING_Y, 28.0, S_, "waits", SPIES)
    folk(b, 42.6, q, 10.8, W_, "waits", WAITS)
    folk(b, -42.6, q, -10.8, E_, "waits", TALKS)
    # the hotel
    y = HOTEL_Y + 0.4
    folk(b, 163.4, y, -225.4, S_, "clerk", solid=False)
    folk(b, 189.6, y, -232.6, S_, "waits", TEA, solid=False)
    folk(b, 201.6, HOTEL_Y, NAVE[0] + 2.7, N_, "licker", solid=False)
    folk(b, 153.2, HOTEL_Y, -206.6, W_, "bellhop")
    for x, z, n, off in ((174.0, -168.0, 0, 0.0), (184.0, -160.0, 2, 0.0), (195.0, -167.0, 1, 0.0), (195.0, -167.0, 3, 0.0), (183.0, -216.0, 1, 0.0), (196.6, -216.6, 2, 0.0)):
        a = n * math.pi / 2.0 + math.pi / 4.0
        folk(b, x + math.cos(a) * 3.9, y, z + math.sin(a) * 3.9, math.atan2(-math.cos(a), -math.sin(a)), "waits", SITS, 1.6, solid=False)
    for k, x in enumerate((197.0, 215.0)):
        folk(b, x, F2 + 1.4, -216.4, N_, "suns", k, solid=False)
    for k in (0, 2, 3):
        x = 172.0 + k * 11.0
        folk(b, x, ground_at(x, -134.0) + 1.4, -134.4, N_, "suns", k + 2, solid=False)
    # the pools, the heaps: raking
    for x, z, yaw in ((-188.0, -60.0, W_), (-170.0, 60.0, W_), (-154.0, -62.0, E_)):
        out(x, z, yaw, "raker")
    for x, z, yaw in ((150.0, 106.0, N_), (190.0, 130.0, E_), (222.0, 112.0, W_)):
        out(x, z, yaw, "raker")
    folk(b, 197.0, UP, 183.2, E_, "raker", solid=False)
    folk(b, 207.0, GALLERY_Y, 200.6, W_, "waits", TEA)
    # the island: the keeper, who waters them anyway; two who have climbed up for the view
    hx, hz = centre(-11, -11)
    out(hx - 5.0, hz + 8.3, W_, "keeper")
    lx, lz = centre(-9, -9)
    folk(b, lx - 4.6, _plate_top((-9, -9)), lz + 6.6, S_, "waits", SPIES)
    folk(b, lx + 4.4, _plate_top((-9, -9)), lz + 6.4, S_, "waits", TALKS)
    # the village
    for x, z, yaw, k in ((-19.0, 158.0, N_, TALKS), (13.6, 155.0, N_, WAITS), (4.0, 170.0, N_, SPIES), (-12.0, 190.0, E_, TEA)):
        out(x, z, yaw, "waits", k)
    # the grove: somebody listening
    folk(b, 8.0, CRUST.top(8.0, -136.0), -136.1, N_, "waits", SITS, 1.5, solid=False)
    folk(b, -38.0, 6.4, -214.0, E_, "waits", TALKS)
    # the ship: her captain, the watch below, the boy in the top
    folk(b, 245.6, DECK + 11.0, 3.0, W_, "captain")
    folk(b, 166.4, DECK, 3.4, W_, "waits", SPIES)
    folk(b, 206.4, 59.0, 1.9, W_, "waits", SPIES, solid=False)
    folk(b, 190.0, DECK, -10.6, N_, "waits", TALKS)
    # the west end: two at the loft, one at the scales, one who has come to plant a flag
    folk(b, -350.0, LOFT_Y + 0.4, -232.0, E_, "waits", TALKS)
    folk(b, -350.6, WEIGH_Y + 0.4, 220.0, W_, "clerk")
    out(-322.0, 10.0, W_, "waits", CHEERS)
    # the two ends of the line: whoever has come to see the carts in
    for side in (1.0, -1.0):
        pz = side * 165.5
        for k, x in enumerate((333.0, 341.0, 369.0)):
            folk(b, x, END_Y + 1.4, pz + side * 4.6, N_ if side > 0 else S_, "waits", (CHEERS, TALKS, CHEERS)[k])
        folk(b, 338.0, END_Y + 1.4, side * 165.5 + side * (19.4 + 8.6), N_ if side > 0 else S_, "clerk", solid=False)
        folk(b, -336.0, 3.4, side * 165.5 + side * 4.2, N_ if side > 0 else S_, "waits", CHEERS)
    b.mark("perch", 0.0, q, -40.0)


def _herd_plates() -> List[List[float]]:
    """Level plates with nothing on them, for one animal each."""
    out = []
    for (c, r), h in sorted(CRUST.h.items()):
        x, z = centre(c, r)
        if h > 9.0 or h < 0.4 or (c, r) in CRUST.pool or CRUST.kind[(c, r)] in ("coral", "pinned", "way"):
            continue
        if not (-130.0 < x < 130.0 and (96.0 < z < 200.0 or -140.0 < z < -92.0)) or not free(x, z, 7.0, 10.0):
            continue
        if _hash(c * 3, r * 11) < 0.34:
            out.append([x, CRUST.top(x, z), z])
    return out[:9]


def _wading() -> List[List[float]]:
    """Where there is open water round the ship for flamingos: x, z, how
    many, how far either way."""
    out = []
    for k, (x, z) in enumerate(((140.0, -58.0), (168.0, 56.0), (262.0, -34.0), (276.0, 34.0), (172.0, -52.0), (236.0, 62.0), (284.0, 2.0), (236.0, -60.0))):
        best = None
        for dx in range(-16, 17, 4):
            for dz in range(-16, 17, 4):
                for half in (9.0, 7.0, 5.0):
                    pts = [(x + dx + i * half / 2.0, z + dz + j * half / 2.0) for i in (-2, -1, 0, 1, 2) for j in (-2, -1, 0, 1, 2)]
                    if all(CRUST.top(a, c) < 0.05 and free(a, c, 1.0) for a, c in pts):
                        score = half * 3.0 - math.hypot(dx, dz) * 0.3
                        if best is None or score > best[0]:
                            best = (score, x + dx, z + dz, half)
                        break
        if best:
            out.append([best[1], best[2], 4 + k % 3, best[3]])
    return out


def _rigs(b: ArenaArea) -> None:
    """Hand the client everything that moves, the small things in lists."""
    def at(row: Sequence[Any]) -> List[Any]:
        return list(b.at(float(row[0]), float(row[1]), float(row[2]))) + list(row[3:])

    def many(kind: str, *names: str, **kw: Any) -> None:
        rows = [at(r) for n in names for r in RIGS.get(n, [])]
        if rows:
            b.rig(kind, 0.0, 0.0, 0.0, list=rows, **kw)

    for kind, name in (("ww_vane", "vane"), ("ww_orrery", "orrery"), ("ww_dinosaur", "dinosaur"), ("ww_figurehead", "figurehead"), ("ww_pillar", "pillar"),
                       ("ww_weatherfolk", "weatherfolk"), ("ww_bell", "bell"), ("ww_shipsails", "shipsails")):
        for x, y, z in RIGS.get(name, []):
            b.rig(kind, x, y, z)
    for kind, name in (("ww_socks", "socks"), ("ww_flags", "flags"), ("ww_banners", "banner"), ("ww_harps", "harps"), ("ww_pinwheels", "pinwheels"),
                       ("ww_yachtsails", "yachtsail"), ("ww_stones", "stones"), ("ww_pitwheels", "pitwheel"), ("ww_cogs", "cog"), ("ww_smokes", "smoke"),
                       ("ww_looms", "loom"), ("ww_aerials", "aerial"), ("ww_globes", "globe"), ("ww_helms", "helm"), ("ww_hands", "hands"),
                       ("ww_signals", "signal"), ("ww_hooks", "hook"), ("ww_beacons", "beacon"), ("ww_scales", "scales"), ("ww_hungsails", "hungsail"),
                       ("ww_candles", "candles"), ("ww_ducks", "duck"), ("ww_deskbells", "deskbell"), ("ww_sculptures", "sculpture"), ("ww_steams", "steam"),
                       ("ww_glitters", "glitter"), ("ww_shafts", "shaft"), ("ww_bottles", "bottles"), ("ww_tornados", "tornado"), ("ww_statues", "statues"),
                       ("ww_buoys", "buoys"), ("ww_springs", "springs")):
        many(kind, name)
    b.rig("ww_clocks", 0.0, 0.0, 0.0, list=[at((0.0, RING_Y + 0.9, s * (RING_IN + 0.5), 0.0, 4.4)) for s in (-1.0, 1.0)])
    b.rig("ww_chandeliers", 0.0, 0.0, 0.0, list=[at((x, y, z, 1.25, 4.0, 3)) for x, y, z in RIGS.get("chandelier", [])] +
          [at((x, y, z, 0.62, 2.0, 2)) for x, y, z in RIGS.get("chandelier_small", [])])
    b.rig("ww_belts", 0.0, 0.0, 0.0, list=[at(r[:3]) + at(r[3:6]) for r in RIGS.get("belt", [])])
    b.rig("ww_brines", 0.0, 0.0, 0.0, list=[at((r[0], r[1], 0.0)) + [r[2] + b.ox, r[3]] for r in RIGS.get("brine", [])])
    b.rig("ww_spills", 0.0, 0.0, 0.0, list=[[r[0] + b.ox, r[1] + b.oz] + list(r[2:]) for r in RIGS.get("spills", [])])
    for x, y, z, r in RIGS.get("millsails", []):
        b.rig("ww_millsails", x, y, z, r=r)
    wx, wy, wz = RIGS["wheel"][0]
    b.rig("ww_organ", wx, wy, wz, pipes=[at(r) for r in RIGS["pipes"]], bellows=[at(r[:3]) for r in RIGS["bellows"]], wheel=at((wx, wy, wz)))
    people = [at((r[0], r[1], r[2])) + list(r[3:]) for r in FOLK]
    for name, yaw in (("dj", W_), ("sleeper", 0.0), ("waiting", E_), ("miner", W_), ("gondolier", 0.0), ("sewer", E_), ("camper", W_), ("photographer", W_), ("pianist", E_)):
        people += [at(r[:3]) + [name, yaw, 0, 0] for r in RIGS.get(name, [])]
    people += [at(r[:3]) + ["artist", r[3], 0, 0] for r in RIGS.get("artist", [])]
    people += [at(r[:3]) + ["seller", r[3], 0, 0] for r in RIGS.get("seller", [])]
    dx, dy, dz = RIGS["dinosaur"][0]
    people.append(at((dx + 5.4, dy + 13.3, dz)) + ["tiny", E_, 0, 0])
    b.rig("ww_people", 0.0, 0.0, 0.0, list=people)
    b.rig("ww_vicunas", 0.0, 0.0, 0.0, list=[at(r) for r in _herd_plates()])
    b.rig("ww_flamingos", 0.0, 0.0, 0.0, list=[[r[0] + b.ox, r[1] + b.oz, r[2], r[3]] for r in _wading()])
    b.rig("ww_gulls", 0.0, 0.0, 0.0, list=[at((206.0, 88.0, 0.0, 34.0, 5)), at((-190.0, 74.0, -190.0, 30.0, 4)), at((0.0, 64.0, 150.0, 40.0, 4))])
    b.rig("ww_otherside", 0.0, 0.0, 0.0, list=[at((-6.0, LAKE + 1.4, -41.2, N_)), at((7.0, LAKE + 1.4, 41.2, S_)), at((43.2, LAKE + 1.4, -6.0, E_)), at((-43.2, LAKE + 1.4, 6.0, W_))])
    kites = [(-72.0, 124.0, CRIMSON, 0), (70.0, 128.0, TEAL, 1), (-300.0, 22.0, MARIGOLD, 2), (96.0, -58.0, ROSE, 1), (-96.0, -62.0, AZURE, 0), (304.0, 96.0, CORAL, 2), (-60.0, -118.0, "#8a6ad8", 0)]
    b.rig("ww_kites", 0.0, 0.0, 0.0, list=[at((x, CRUST.top(x, z), z, c, k)) for x, z, c, k in kites])
    b.rig("ww_devils", 0.0, 0.0, 0.0, list=[[x + b.ox, z + b.oz, ax, az] for x, z, ax, az in ((-110.0, -72.0, 120.0, 12.0), (130.0, -68.0, 110.0, 12.0), (-120.0, 76.0, 120.0, 12.0), (120.0, 78.0, 110.0, 12.0))])
    b.rig("ww_ghosttrain", 0.0, 0.0, 0.0, off=78.0)
    b.rig("ww_regatta", 0.0, 0.0, 0.0, rx=b.half_x + 44.0, rz=b.half_z + 44.0)
    b.rig("ww_far", 0.0, 0.0, 0.0)
    b.rig("ww_mirage", 0.0, 0.0, 0.0)


# ================================================================= edge
def _edge(b: ArenaArea) -> None:
    """No wall round the world: the mirror runs on to the horizon.  A course
    rope between buoys marks where the regatta sails and the mirages start,
    and nobody gets past it."""
    hx, hz, m = b.half_x, b.half_z, b.margin
    for side in (-1.0, 1.0):
        b.box([side * (hx + m / 2.0), 30.0, 0.0], [m, 60.0, 2.0 * (hz + m)], WHITE, alpha=0.0)
        b.box([0.0, 30.0, side * (hz + m / 2.0)], [2.0 * hx, 60.0, m], WHITE, alpha=0.0)
    spots = []
    for k in range(-9, 10):
        spots += [(k * 43.0, -hz + 0.9), (k * 43.0, hz - 0.9)]
    for k in range(-5, 6):
        spots += [(-hx + 0.9, k * 44.0), (hx - 0.9, k * 44.0)]
    for n, (x, z) in enumerate(spots):
        y = CRUST.top(x, z)
        c = CORAL if n % 2 else TEAL
        b.cyl([x, y + 0.9, z], [1.5, 1.8, 1.5], WHITE)
        b.cyl([x, y + 2.3, z], [1.1, 1.0, 1.1], c)
        b.cyl([x, y + 4.7, z], [0.24, 4.0, 0.24], TIMBER_PALE, collide=False)
        note("buoys", x, y, z)
    for axis, at, lo, hi, step in (("x", -hz + 0.9, -387.0, 387.0, 43.0), ("x", hz - 0.9, -387.0, 387.0, 43.0), ("z", -hx + 0.9, -220.0, 220.0, 44.0), ("z", hx - 0.9, -220.0, 220.0, 44.0)):
        u = lo
        while u < hi - 1.0:
            p = [u, 0.0, at] if axis == "x" else [at, 0.0, u]
            q = [u + step, 0.0, at] if axis == "x" else [at, 0.0, u + step]
            p[1], q[1] = CRUST.top(p[0], p[2]) + 2.2, CRUST.top(q[0], q[2]) + 2.2
            beam(b, p, q, 0.22, 0.22, "#f4e6c0")
            u += step


def _water(b: ArenaArea) -> None:
    """The water: a floor as clear as glass over nothing at all, so that all
    there is to see in it is the sky."""
    hx, hz, m = b.half_x, b.half_z, b.margin
    whole = rect(-hx - m, hx + m, -hz - m, hz + m)
    plate(b, carve(whole, WELLS), 0.0, 0.8, "#cfeaf6", alpha=0.05)
    far = 5000.0
    sheets = [[-far, far, -far, -hz - m], [-far, far, hz + m, far], [-far, -hx - m, -hz - m, hz + m], [hx + m, far, -hz - m, hz + m]]
    sheets += [list(r) for r in carve(whole, WELLS)]
    b.rig("ww_mirror", 0.0, 0.0, 0.0, plane=0.0, tints=TINTS,
          sheets=[[s[0] + b.ox, s[1] + b.ox, s[2] + b.oz, s[3] + b.oz] for s in sheets])


# where the brine stains the mirror: x, z, how far, colour
TINTS = [[206.0, 4.0, 74.0, "#ff9ab0"], [186.0, 84.0, 46.0, "#4ad8d0"], [-176.0, 40.0, 60.0, "#7ad8e8"], [-20.0, 120.0, 40.0, "#8ae0d8"]]


def build(b: ArenaArea) -> None:
    rng = random.Random(0x5A17)
    del KEEP[:], PADS[:], WELLS[:]
    RIGS.clear()
    del FOLK[:]
    CRUST.clear()
    _plan()
    CRUST.lay()
    _island_shape()
    _terraces()
    b.extra.update({
        "accent": "#4ac0f0", "twist": "sails",
        "lanes": {"a": world_lane(b, LANE_A, YS), "b": world_lane(b, LANE_B, YS)},
        "names": {"a": "the Windward line", "b": "the Leeward line"},
    })
    for lane in ("a", "b"):
        _causeway(b, lane, LANE_OF[lane])
    _causeway_solid(b)
    for lane in ("a", "b"):
        _start(b, lane)
        _terminus(b, lane)
    for row in DEPOTS:
        _depot(b, *row)
    _levers(b)
    _coal(b, rng)
    _station(b)
    for fn in PLACES:
        fn(b, rng)
    CRUST.build(b)
    _water(b)
    _edge(b)
    _rigs(b)
    # where the pictures are taken from: over the lake to the globe; the ship
    # and her water; down the hotel's lobby; over the village to the mill
    b.camera(-118.0, 15.0, 86.0, 6.0, 20.0, -6.0)
    b.camera(128.0, 30.0, 74.0, 212.0, 26.0, -8.0)
    b.camera(146.0, 20.0, -182.0, 232.0, 22.0, -196.0)
    b.camera(96.0, 40.0, 96.0, 250.0, 26.0, 226.0)
    b.camera(-96.0, 46.0, -96.0, -196.0, 24.0, -190.0)
    b.landmark(0.0, 0.0, "Mirror Station")
    b.landmark(-350.0, -165.0, "the Windward Yard")
    b.landmark(-350.0, 165.0, "the Leeward Yard")
    b.landmark(350.0, 165.0, "Fairwind")
    b.landmark(350.0, -165.0, "Landfall")


PLACES: Tuple[Callable[[ArenaArea, random.Random], None], ...] = (_galleries, _island, _engines, _hotel, _staircase, _grove, _village, _windwagon, _lagoon, _west, _people)
