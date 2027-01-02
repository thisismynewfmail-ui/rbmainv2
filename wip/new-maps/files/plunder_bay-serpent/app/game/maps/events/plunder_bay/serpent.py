"""Serpent's Coil: nine islets in a storm-green sea, and lying coiled through
all of them, asleep, a sea serpent as long as a street.  The islets are
joined by her back.  Humps of her come up out of the sea all the way round
the ring of them -- emerald and turquoise, gold underneath, a coral crest
down either edge -- and two more over Fang Pass; that is how anybody gets
from one islet to the next.  Her neck climbs out of Skald's Rock and over
the channel, and her head lies on the Pillow in the middle of it all with
one eye half open, nose to nose with her grandmother's skull.  Every so
often she moves.

Norse people came here a long time ago in the wrong direction, and liked it.
North, on Skald's Rock, their hall is roofed with a longship turned keel up;
in the west the Scale Gardens, where they plant the scales she sheds, as big
as doors and coloured like church windows; in the east the Kelp Terraces.
South, the lighthouse stands among the ribs of the grandmother, whose
backbone is a bridge to the Pillow; beside it in the west lies the Slough,
the skin she wriggled out of last spring, with a road through it; and in the
east the Saddlery, where a hopeful soul has made a saddle.  Either side of the
middle is Fang Pass: a bar of sand between the teeth she has lost.  And
under the Pillow, down the holes she wore smooth, is the Egg Grotto, warm and
glowing -- her nose lies over the hole in its roof, breathing on the eggs.

Layout (north is -z; the Scarlet Corsairs' ship off the west shore, the
Azure Buccaneers' off the east; ``~8~`` is a hump of hers, ``=`` a tunnel)::

    z -128                    ( Skald's Rock: the )
          ( the Scale )~~2~~~~(    Keel Hall     )~~~3~~~( the Kelp  )
          (  Gardens  )            |her neck|            ( Terraces  )
    z  -62     =  1~                  |  |                 ~4  =
   SCARLET  (Longship)  fangs   ( the Pillow:  )   fangs  ( Drift )  MARLIN
    QUEEN   ( Strand )~~~~9~~~~ ( head, grotto )~~~10~~~~ (Strand )
    z   62     =  8~                 |bones|                ~5  =
          (    the    )            |her elder's|          (   the     )
          (  Slough   )~~7~~~~(   Ribs and the   )~~~6~~~( Saddlery  )
    z  128                    (    lighthouse    )

The halves are mirror images underfoot, whatever stands on them.  Everything
between the islets is water you can wade -- slowly -- with a way out of it on
every shore.

The twist is the coils (``extra["twist"] = "coils"``, app/game/worlds/
area_rules/plunder_bay/serpent.py): THE SERPENT STIRS.  Her humps are
switchable solids, in mirrored pairs; some sink and others rise, and the
islets are joined up differently until the next time.  Each hump has a key of
its own (``hump_1``... with her scales on it, ``extra["humps"]`` says where and
what shape) and one more for the low ridge left when it is down.  All ten are
up as the map is laid out, which is what the bots' graph is made from; the
twist keeps a graph of its own for the way they lie.
"""
from __future__ import annotations

import math
import random
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from ..kit import ArenaArea, carve, flight, sign_decal, slab
from .common import IRON, ROPE, SEA_TOP, SHORE_X, TIMBER, Isle, galleon

Rect = Tuple[float, float, float, float]

HALF = (170.0, 132.0)
SKY = {"top": "#1b7f9e", "horizon": "#ffeebc", "sun": [0.46, 0.60, 0.50], "clouds": 0.5, "tint": "#fff0c0"}
AMBIENT = "#dcdccc"
GROUND = "#1f6a5c"
FOG = 620.0

# ----------------------------------------------------------------- colours
TURF = ("#58b347", "#64bd4e", "#4da63f", "#5fb84a", "#6fc455")
LUSH = ("#3fae58", "#4ab862", "#36a04e", "#58c06a", "#45b25c")            # the Scale Gardens'
OLIVE = ("#7fae4a", "#8ab852", "#73a242", "#93bf58", "#86b34e")           # the Kelp Terraces'
SALT = ("#a4c46a", "#b0cc74", "#98ba60", "#a9c86e", "#b8d27c")            # the Slough's
MEADOW = ("#74bd4a", "#80c653", "#69b041", "#8acb5c", "#7ac14e")          # the Saddlery's
ROCK = ("#b9a88c", "#ab9a7f", "#c6b698", "#a08f76", "#b2a184")            # warm stone
ROCK_WET = ("#6f6d5c", "#7b7866", "#646352")                              # below the tide
ROCK_DARK = "#575649"
SAND = ("#f2e2b4", "#ead8a6", "#f6e8c0", "#e6d29c")
SAND_WET = ("#cfc394", "#c4b988", "#d6cb9e")
SHALLOW = ("#86b48c", "#79a882", "#91bd96")
BED = ("#27705f", "#226756", "#2c7866", "#1f604f")
WATER = "#21907a"
FOAM = "#f4fbf6"
MOSS = "#93cf52"
PAVE = ("#c9bda2", "#bcb094", "#d4c9b0", "#b2a68b")                       # flagstones
HEATHER = ("#c070d0", "#a85cc0", "#d48ae0")
FLOWER = ("#ff7a5a", "#ffd24a", "#ff9ac8", "#f4f0ff")

EMERALD = ("#0f7a5a", "#148a60", "#1a9b66", "#22ad6e", "#2bbd78")   # her sides, from the water up
JADE = ("#0f938f", "#15a39c", "#1cb3a9", "#27c4b6", "#38d6c4")      # her back, the same way
GOLD = ("#e9bd4e", "#dba93e", "#f5d06c")                      # her belly
CREST = ("#f0623e", "#f7944a", "#ffc85a", "#e0482f")          # her fins, root to tip
BONE = ("#efe6cc", "#e4d9ba", "#f6efda", "#d8ccaa")
SMOOTH = ("#2f7768", "#398877", "#296a5c")                    # the caves, worn smooth
GLOW = "#6affd0"                                              # scale-light
WARM = "#ffb65a"                                              # the eggs' light

OAK = ("#8a5e38", "#7a5230", "#9a6c42")
OAK_DARK = "#523620"
PLANK = "#b08a58"
RED = "#c8382c"
BLUE = "#2c6cb4"
YOLK = "#f0c040"
WHITE = "#f2ecdc"

# ------------------------------------------------------------------ levels
BED_Y = -5.2                 # the bed in the channels: deep water
HARBOUR = -2.9               # ... and where the ships lie
LAND = 4.2                   # every shore one of her humps comes to
CAVE = -16.6                 # the floor of the caves
CAVE_TOP = -6.2              # their ceiling: a unit of rock under the bed
PILLOW = 14.0                # the top of the Pillow, where her chin is
YARD = 7.2                   # Skald's Rock, round the hall
SKULL = 26.0                 # the top of her head

# ------------------------------------------------------------------ layout
STRAND_Z = 30.0                                 # the landing islets' ends
WING_X = (57.0, 104.0)                          # the four corner islets
WING_Z = (62.0, 108.0)
MID_X = 27.0                                    # Skald's Rock and the Ribs
MID_Z = (80.0, 128.0)
HUMP_X = 93.0                                   # the middle of humps 1, 4, 5, 8
HUMP_Z = 93.0                                   # ... of 2, 3, 6, 7
PASS_Z = 13.0                                   # ... and of 9 and 10, over Fang Pass
BACK = 5.0                                      # half of her back, where you walk
BODY = 6.2                                      # half of her, across
THICK = 7.4                                     # and how deep she is
GAP = 1.6                                       # between a hump's end and the rock: mind it

GROTTO = (-22.0, 22.0, -20.0, 20.0)             # the Egg Grotto, inside its walls
GROTTO_OUT = (-24.0, 24.0, -22.0, 22.0)
STAIR_Z = (-20.0, -12.5)                        # its two stairs, down from the east and the west
STAIR_X = (5.0, 32.0)
BLOWHOLE = (-3.5, 3.5, 11.0, 18.0)              # the hole in its roof, under her nose
NEST = (0.0, 14.5)                              # the largest nest, under the hole
EAST_DOOR = (-11.0, -3.0)                       # where the tunnels leave it: by the side walls ...
SOUTH_DOOR = (10.0, 18.0)                       # ... and by the south one
TURN_X = (58.0, 66.0)                           # the northern tunnels' leg under the sea
TURN_Z = (66.0, 74.0)                           # and the southern ones'
UP_N = (-62.0, -88.0)                           # the stairs up inside the northern islets (z)
UP_S = (57.0, 83.0)                             # and inside the southern ones (x)
WALL = 1.2                                      # how thick the tunnels' walls are

# windows in the tunnels' roofs, looking up into the sea (east half)
WINDOWS = ((59.6, 64.4, -28.0, -23.2), (59.6, 64.4, -38.6, -33.8), (59.6, 64.4, -48.8, -44.0), (11.6, 16.4, 47.4, 52.0),
           (11.6, 16.4, 54.8, 59.4), (39.4, 44.2, 67.6, 72.4))
NECK_Z = (-98.0, -26.0)                         # her neck, from the yard to the back of her head
SKULL_PAD = (-9.0, 9.0, 24.0, 35.0)             # the rock her grandmother's skull lies on
SPINE_Z = (39.0, 99.0)                          # her grandmother's backbone, skull to lighthouse
HALL = (-10.6, 10.6, -126.0, -104.0)            # the Keel Hall, outside its walls
TOWER = (-9.6, 9.6, 103.0, 125.0)               # the lighthouse, the same
GROUND_S = 5.4                                  # the ground round it
UPSTAIRS = 14.4                                 # its first floor, and the balcony the backbone comes to
DECK_S = 24.0                                   # the gallery round its lamp
WORKS = (56.0, 74.8, -88.8, -61.2)              # the scale house in the west, the kelp works in the east
LOOKOUT = 13.4                                  # the decks up on the strands
FORD_Z = (-17.0, 3.0)                           # the bar of sand through Fang Pass
FORD_X = (36.0, 86.0)


# =============================================================== the shapes
def ell(cx: float, cz: float, rx: float, rz: float, p: float = 3.0) -> Tuple:
    """A rounded shape (a squared-off ellipse; the higher ``p`` the squarer)."""
    return ("e", cx, cz, rx, rz, p)


def rec(x0: float, x1: float, z0: float, z1: float) -> Tuple:
    return ("r", x0, x1, z0, z1)


def depth_in(shape: Tuple, x: float, z: float) -> float:
    """How far inside a shape (x, z) is, near enough (negative: outside)."""
    if shape[0] == "r":
        _, x0, x1, z0, z1 = shape
        dx, dz = max(x0 - x, x - x1), max(z0 - z, z - z1)
        if dx <= 0.0 and dz <= 0.0:
            return -max(dx, dz)
        return -math.hypot(max(dx, 0.0), max(dz, 0.0))
    _, cx, cz, rx, rz, p = shape
    k = ((abs(x - cx) / rx) ** p + (abs(z - cz) / rz) ** p) ** (1.0 / p)
    return (1.0 - k) * min(rx, rz)


def within(shapes: Sequence[Tuple], x: float, z: float) -> float:
    return max(depth_in(s, x, z) for s in shapes)


def noise(x: float, z: float) -> float:
    """Low hills and hollows, -1 to 1: the same every time."""
    return max(-1.0, min(1.0, 0.62 * math.sin(x * 0.29 + z * 0.13 + 0.7) * math.cos(z * 0.25 - x * 0.09)
                         + 0.38 * math.sin(x * 0.11 - z * 0.34 + 2.1)
                         + 0.22 * math.sin(x * 0.61 + z * 0.53)))


def turned(r: Rect, sx: float, sz: float = 1.0) -> Rect:
    x0, x1 = sorted((sx * r[0], sx * r[1]))
    z0, z1 = sorted((sz * r[2], sz * r[3]))
    return (x0, x1, z0, z1)


def grown(r: Rect, by: float) -> Rect:
    return (r[0] - by, r[1] + by, r[2] - by, r[3] + by)


def touches(r: Rect, o: Rect) -> bool:
    return r[0] < o[1] - 1e-6 and r[1] > o[0] + 1e-6 and r[2] < o[3] - 1e-6 and r[3] > o[2] + 1e-6


def floor(b: ArenaArea, x: float, z: float, below: float = 60.0) -> float:
    """The highest solid top under (x, z) at or below ``below`` -- the caves
    and the sea bed included (the kit's surface stops at 0)."""
    wx, wz = x + b.ox, z + b.oz
    best = -60.0
    for part in b.parts[b.start:]:
        if not part.get("col") or "r" in part:
            continue
        px, py, pz = part["p"]
        sx, sy, sz = part["s"]
        if part.get("t") == "cyl":
            sx, sz = sx * 0.86, sz * 0.86
        if abs(wx - px) > sx / 2.0 or abs(wz - pz) > sz / 2.0:
            continue
        top = py + sy / 2.0
        if best < top <= below:
            best = top
    return best


class Half:
    """Builds in the east half's coordinates -- on the east of the island, on
    the west (seen in a mirror), or on both at once.  Boxes are given by their
    bounds: x0, x1, y0, y1, z0, z1."""

    def __init__(self, isle: Isle, sides: Sequence[float] = (1.0, -1.0)):
        self.isle = isle
        self.b = isle.b
        self.sides = sides

    def box(self, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, colour: str,
            wrap: bool = False, **kw) -> List[Dict]:
        out = []
        for s in self.sides:
            xa, xb = sorted((s * x0, s * x1))
            part = self.b.box([(xa + xb) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0], [xb - xa, y1 - y0, z1 - z0],
                              colour, **kw)
            if wrap:
                part["dw"] = 1
            out.append(part)
        return out

    def cyl(self, x: float, z: float, y0: float, y1: float, d: float, colour: str, **kw) -> None:
        for s in self.sides:
            self.b.cyl([s * x, (y0 + y1) / 2.0, z], [d, y1 - y0, d], colour, **kw)

    def rig(self, kind: str, x: float, y: float, z: float, yaw: float = 0.0, **kw) -> None:
        for s in self.sides:
            self.b.rig(kind, s * x, y, z, yaw * s, side=int(s), **kw)


# ============================================================= the country
# how a shore goes down into the sea: so far out from its edge, the ledge there
SHORE = ((2.6, 2.2), (5.4, 0.3), (8.4, -1.6), (11.4, -3.3))
TONES = {
    "turf": (TURF, SAND), "lush": (LUSH, SAND), "olive": (OLIVE, SAND), "salt": (SALT, SAND),
    "meadow": (MEADOW, SAND),
}


class Country:
    """One piece of country: its outline, the terraces on it (each a shape and
    its top), and what is left out of it for something else to stand in."""

    def __init__(self, shapes: Sequence[Tuple], rim: float = LAND, layers: Sequence[Tuple[Tuple, float]] = (),
                 paths: Sequence[Rect] = (), wave: float = 1.5, shore: Sequence[Tuple[float, float]] = SHORE,
                 soft: float = 1.6, bare: Sequence[Tuple] = ()):
        self.shapes = shapes
        self.rim = rim
        self.layers = layers
        self.paths = paths
        self.wave = wave
        self.shore = shore
        self.soft = soft
        self.bare = bare                  # where the rock shows

    def at(self, x: float, z: float) -> Optional[Tuple[float, str]]:
        """How high the ground is at (x, z) and what it is, or None: sea."""
        n = noise(x, z)
        d = within(self.shapes, x, z) + n * self.wave
        if d <= 0.0:
            for reach, top in self.shore:
                if d > -reach:
                    return top, "ledge"
            return None
        h = self.rim
        for shape, top in self.layers:
            if top > h and depth_in(shape, x, z) + n * self.soft > 0.0:
                h = top
        kind = "turf"
        if any(p[0] <= x <= p[1] and p[2] <= z <= p[3] for p in self.paths):
            kind = "path"
        elif self.bare and within(self.bare, x, z) + n * 1.5 > 0.0:
            kind = "rock"
        return h, kind


def cuts(rng: random.Random, a0: float, a1: float, lo: float, hi: float) -> List[float]:
    out = [a0]
    while a1 - out[-1] > hi * 1.45:
        out.append(out[-1] + rng.uniform(lo, hi))
    if a1 - out[-1] > hi * 1.02:
        out.append((out[-1] + a1) / 2.0)
    out.append(a1)
    return out


def raise_land(isle: Isle, area: Rect, land: Country, tones: Tuple[str, str], keep: Sequence[Rect] = (),
               cell: Tuple[float, float] = (3.4, 5.0), sod: float = 0.8,
               base: Optional[Callable[[float, float], float]] = None, mirrored: bool = True) -> List[Tuple]:
    """A piece of country as columns of uneven width, each standing on the
    bed (or on ``base(x, z)``: the ceiling of a cave), cut round ``keep`` --
    the same underfoot on both sides of the island, coloured by ``tones``
    (east, west).  Of a column only what shows is built: its turf, and its
    rock as far down as the lowest ground beside it.  Returns each east
    column's (rect, top, kind)."""
    b = isle.b
    rng = isle.rng
    xs, zs = cuts(rng, area[0], area[1], *cell), cuts(rng, area[2], area[3], *cell)
    nx, nz = len(xs) - 1, len(zs) - 1
    tops: List[List[Optional[Tuple[float, str]]]] = []
    for i in range(nx):
        row: List[Optional[Tuple[float, str]]] = []
        for j in range(nz):
            got = land.at((xs[i] + xs[i + 1]) / 2.0, (zs[j] + zs[j + 1]) / 2.0)
            if got is not None:
                h, kind = got
                if kind == "turf" and h > 3.0:
                    h += rng.choice((0.0, 0.0, 0.25, -0.2, 0.45))
                elif kind == "ledge":
                    h += rng.choice((0.0, 0.2, -0.15))
                got = (h, kind)
            row.append(got)
        tops.append(row)
    made = []
    for i in range(nx):
        for j in range(nz):
            got = tops[i][j]
            if got is None:
                continue
            r = (xs[i], xs[i + 1], zs[j], zs[j + 1])
            h, kind = got
            holes = [o for o in keep if touches(r, o)]
            pieces = carve(r, holes) if holes else [r]
            # the lowest ground beside it: that is how far down its sides show
            low = BED_Y
            if not any(touches(grown(r, 0.3), o) for o in keep):
                beside = [tops[a][c] if 0 <= a < nx and 0 <= c < nz else None
                          for a, c in ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1))]
                if i == 0 and area[0] == 0.0 and mirrored:
                    beside[0] = got                      # (its own mirror image)
                if all(o is not None for o in beside):
                    low = min(o[0] for o in beside)
            y0 = (BED_Y if low <= BED_Y else max(BED_Y, low - 1.2)) if base is None else \
                base((r[0] + r[1]) / 2.0, (r[2] + r[3]) / 2.0)
            pick = [rng.random() for _ in range(3)]
            for piece in pieces:
                if piece[1] - piece[0] < 0.06 or piece[3] - piece[2] < 0.06:
                    continue
                for k, sx in enumerate((1.0, -1.0) if mirrored else (1.0,)):
                    _column(b, turned(piece, sx), y0, h, kind, TONES[tones[k]], sod, pick)
                made.append((piece, h, kind))
    return made


def _of(colours: Sequence[str], f: float) -> str:
    return colours[int(f * 0.9999 * len(colours))]


def _column(b: ArenaArea, r: Rect, y0: float, h: float, kind: str, tone, sod: float, pick: Sequence[float]) -> None:
    turf, sand = tone
    x, z, w, d = (r[0] + r[1]) / 2.0, (r[2] + r[3]) / 2.0, r[1] - r[0], r[3] - r[2]

    def box(a: float, c: float, colour: str, studs: bool = True) -> None:
        if c - a > 1e-3:
            b.box([x, (a + c) / 2.0, z], [w, c - a, d], colour, studs=studs)

    if kind == "ledge":
        colour = _of(sand, pick[0]) if h > 1.2 else _of(SAND_WET, pick[0]) if h > -0.9 else \
            _of(SHALLOW, pick[0]) if h > -2.6 else _of(ROCK_WET, pick[0])
        box(y0, h, colour)
        return
    face = _of(turf if kind == "turf" else PAVE if kind == "path" else ROCK, pick[0])
    top = h - sod
    if y0 >= top - 0.45:
        box(min(y0, top), h, face)                # nothing but its turf shows
        return
    # the rock: wet and dark up to the tide line, warm above it
    tide = 0.4 + pick[1] * 0.9
    if y0 < tide - 0.3 < top - 0.5:
        box(y0, tide, _of(ROCK_WET, pick[2]), studs=False)
        box(tide, top, _of(ROCK, pick[1]), studs=False)
    else:
        box(y0, top, _of(ROCK, pick[1]), studs=False)
    box(top, h, face)


def pave(isle: Isle, area: Rect, top: float, colours: Sequence[str] = PAVE, base: float = BED_Y,
         size: Tuple[float, float] = (3.2, 4.6), sides: Sequence[float] = (1.0, -1.0), slab_t: float = 0.7,
         under: str = ROCK[1], jitter: float = 0.0) -> None:
    """A level floor of flagstones on solid rock."""
    b = isle.b
    rng = isle.rng
    for s in sides:
        r = turned(area, s)
        b.box([(r[0] + r[1]) / 2.0, (base + top - slab_t) / 2.0, (r[2] + r[3]) / 2.0],
              [r[1] - r[0], top - slab_t - base, r[3] - r[2]], under)
        xs, zs = cuts(rng, r[0], r[1], *size), cuts(rng, r[2], r[3], *size)
        for i in range(len(xs) - 1):
            for j in range(len(zs) - 1):
                t = top + (rng.choice((0.0, 0.0, 0.1, -0.1)) if jitter else 0.0)
                b.box([(xs[i] + xs[i + 1]) / 2.0, (top - slab_t + t) / 2.0, (zs[j] + zs[j + 1]) / 2.0],
                      [xs[i + 1] - xs[i], t - top + slab_t, zs[j + 1] - zs[j]], rng.choice(colours), studs=True)


# ================================================================== the sea
def _tunnel_rects() -> List[Rect]:
    """The outsides of everything under the bed: its roof there is the bed's."""
    out = []
    for s in (1.0, -1.0):
        out += [turned((GROTTO_OUT[1], TURN_X[1] + WALL, EAST_DOOR[0] - WALL, EAST_DOOR[1] + WALL), s),
                turned((TURN_X[0] - WALL, TURN_X[1] + WALL, UP_N[0], EAST_DOOR[0] - WALL), s),
                turned((SOUTH_DOOR[0] - WALL, SOUTH_DOOR[1] + WALL, GROTTO_OUT[3], TURN_Z[1] + WALL), s),
                turned((SOUTH_DOOR[1] + WALL, UP_S[0], TURN_Z[0] - WALL, TURN_Z[1] + WALL), s)]
    return out


def _shafts() -> List[Rect]:
    """The stairs up out of the tunnels, inside the corner islets."""
    out = []
    for s in (1.0, -1.0):
        out += [turned((TURN_X[0] - WALL, TURN_X[1] + WALL, UP_N[1], UP_N[0]), s),
                turned((UP_S[0], UP_S[1], TURN_Z[0] - WALL, TURN_Z[1] + WALL), s)]
    return out


def _trenches() -> List[Rect]:
    """Where the grotto's stairs cut into the Pillow's sides."""
    return [turned((GROTTO_OUT[1], STAIR_X[1], STAIR_Z[0], STAIR_Z[1]), s) for s in (1.0, -1.0)]


def _sea(isle: Isle) -> None:
    """The bed, one sheet of green water over all of it, and the open sea out
    past the edge of the world."""
    b = isle.b
    rng = isle.rng
    hx, hz = HALF
    m = b.margin
    whole = (-hx - m, hx + m, -hz - m, hz + m)
    ports = [turned((SHORE_X, hx + m, -52.0, 52.0), s) for s in (1.0, -1.0)]
    caves = _tunnel_rects() + _shafts() + [GROTTO_OUT] + _trenches()
    xs, zs = cuts(rng, whole[0], whole[1], 22.0, 34.0), cuts(rng, whole[2], whole[3], 22.0, 34.0)
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            for piece in carve((xs[i], xs[i + 1], zs[j], zs[j + 1]), caves + ports):
                slab(b, piece, BED_Y, 3.0, BED[(i * 3 + j * 5) % len(BED)], studs=True)
    for r in ports:
        slab(b, r, HARBOUR, 4.0, "#4f917a", studs=True)
    for r in carve(whole, [GROTTO_OUT] + _shafts() + _trenches()):
        b.box([(r[0] + r[1]) / 2.0, SEA_TOP - 0.06, (r[2] + r[3]) / 2.0], [r[1] - r[0], 0.12, r[3] - r[2]], WATER,
              material="glass", alpha=0.6, collide=False)
    # the open sea, in pieces (one sheet a mile long draws badly)
    for a, c in ((0.0, 150.0), (150.0, 420.0), (420.0, 1500.0)):
        inner, outer = grown(whole, a), grown(whole, c)
        for r in carve(outer, [inner]):
            nx = max(1, int(math.ceil((r[1] - r[0]) / 420.0)))
            nz = max(1, int(math.ceil((r[3] - r[2]) / 420.0)))
            w, d = (r[1] - r[0]) / nx, (r[3] - r[2]) / nz
            for i in range(nx):
                for j in range(nz):
                    x, z = r[0] + w * (i + 0.5), r[2] + d * (j + 0.5)
                    b.box([x, BED_Y - 1.0, z], [w, 2.0, d], BED[(i + j) % 2], collide=False)
                    b.box([x, SEA_TOP - 0.06, z], [w, 0.12, d], WATER, material="glass", alpha=0.6, collide=False)


# ============================================================== her humps
def _curve(half: float, height: float, x: float) -> float:
    """An arch over the bed, ``half`` either way and ``height`` high."""
    k = abs(x) / half
    return BED_Y if k >= 1.0 else BED_Y + height * math.sqrt(1.0 - k * k)


def _hump_list() -> List[Dict]:
    """The ten of them: 1 to 8 clockwise round the ring from the west, 9 and
    10 over Fang Pass.  The axis each lies along, its middle line across,
    its two ends, how high it stands, and which pair it moves with."""
    z0, z1 = STRAND_Z + GAP, WING_Z[0] - GAP
    x0, x1 = MID_X + GAP, WING_X[0] - GAP
    p0, p1 = 38.0 + GAP, 84.0 - GAP
    return [
        {"i": 1, "axis": "z", "c": -HUMP_X, "a": -z1, "b": -z0, "pair": 0, "crown": 12.6, "n": 16},
        {"i": 2, "axis": "x", "c": -HUMP_Z, "a": -x1, "b": -x0, "pair": 1, "crown": 12.2, "n": 15},
        {"i": 3, "axis": "x", "c": -HUMP_Z, "a": x0, "b": x1, "pair": 1, "crown": 12.2, "n": 15},
        {"i": 4, "axis": "z", "c": HUMP_X, "a": -z1, "b": -z0, "pair": 0, "crown": 12.6, "n": 16},
        {"i": 5, "axis": "z", "c": HUMP_X, "a": z0, "b": z1, "pair": 2, "crown": 12.6, "n": 16},
        {"i": 6, "axis": "x", "c": HUMP_Z, "a": x0, "b": x1, "pair": 3, "crown": 12.2, "n": 15},
        {"i": 7, "axis": "x", "c": HUMP_Z, "a": -x1, "b": -x0, "pair": 3, "crown": 12.2, "n": 15},
        {"i": 8, "axis": "z", "c": -HUMP_X, "a": z0, "b": z1, "pair": 2, "crown": 12.6, "n": 16},
        {"i": 9, "axis": "x", "c": PASS_Z, "a": -p1, "b": -p0, "pair": 4, "crown": 17.0, "n": 24},
        {"i": 10, "axis": "x", "c": PASS_Z, "a": p0, "b": p1, "pair": 4, "crown": 17.0, "n": 24},
    ]


FOOT = 4.7                    # how high she is where a hump goes into the rock


def hump_slices(h: Dict) -> List[Tuple[float, float, float, float, float]]:
    """A hump, end to end: (from, to, her back, where her side turns to gold,
    her underside) for each slice -- three arches one inside the other."""
    n, half, mid = h["n"], (h["b"] - h["a"]) / 2.0, (h["a"] + h["b"]) / 2.0
    step = 2.0 * half / n
    out = []
    for k in range(n):
        u = h["a"] + step * (k + 0.5) - mid
        top = FOOT + (h["crown"] - FOOT) * (1.0 - (u / half) ** 2)
        side = _curve(half - 3.6, h["crown"] - 4.9 - BED_Y, u)
        low = _curve(half - 5.6, h["crown"] - THICK - BED_Y, u)
        out.append((h["a"] + step * k, h["a"] + step * (k + 1), round(top, 2), round(min(side, top - 1.6), 2),
                    round(low, 2)))
    return out


def along(b: ArenaArea, axis: str, a0: float, a1: float, v0: float, v1: float, y0: float, y1: float, colour: str,
          wrap: bool = False, **kw) -> Dict:
    """A box ``a0``..``a1`` along an axis and ``v0``..``v1`` across it."""
    if axis == "x":
        part = b.box([(a0 + a1) / 2.0, (y0 + y1) / 2.0, (v0 + v1) / 2.0], [a1 - a0, y1 - y0, v1 - v0], colour, **kw)
    else:
        part = b.box([(v0 + v1) / 2.0, (y0 + y1) / 2.0, (a0 + a1) / 2.0], [v1 - v0, y1 - y0, a1 - a0], colour, **kw)
    if wrap:
        part["dw"] = 1
    return part


def fin(b: ArenaArea, axis: str, u: float, v: float, y: float, tall: float, long: float = 2.6, lean: float = 1.0,
        thick: float = 1.0) -> None:
    """One fin of her crest: a sail of three blocks raked back along her."""
    for k, (y0, y1, a, c, w, colour) in enumerate(((0.0, 0.42, -0.5, 0.5, 1.0, CREST[0]),
                                                   (0.42, 0.76, -0.24, 0.52, 0.74, CREST[1]),
                                                   (0.76, 1.0, 0.1, 0.56, 0.5, CREST[2]))):
        e0, e1 = sorted((u + lean * a * long, u + lean * c * long))
        along(b, axis, e0, e1, v - thick * w / 2.0, v + thick * w / 2.0, y + tall * y0, y + tall * y1, colour)


def shade_of(colours: Sequence[str], y: float, lo: float = 0.0, hi: float = 15.0) -> str:
    """The deeper the darker: her colours go from the sea's to the sun's."""
    f = max(0.0, min(0.999, (y - lo) / (hi - lo)))
    return colours[int(f * len(colours))]


def slice_of_her(b: ArenaArea, axis: str, u0: float, u1: float, c: float, top: float, side: float, low: float,
                 k: int, half: float = BACK, body: float = BODY, sky: float = 15.0) -> None:
    """One slice of her: her back in jade, her emerald sides, her gold belly."""
    long = u1 - u0
    along(b, axis, u0, u1, c - half, c + half, top - 1.5, top, shade_of(JADE, top + (k % 2) * 1.2, 4.0, sky),
          wrap=True, decal="serp_back_%s%d" % (axis, k % 2))
    tall = top - 1.5 - side
    if tall > 0.05:
        rows = max(1, int(round(tall / long / 1.35)))
        for j in range(rows):
            y0, y1 = side + tall * j / rows, side + tall * (j + 1) / rows
            along(b, axis, u0, u1, c - body, c + body, y0, y1, shade_of(EMERALD, y1 + (k % 2) * 0.8, -3.0, sky),
                  wrap=True, decal="serp_side%d" % ((j + k) % 2))
    if side - low > 0.05:
        along(b, axis, u0, u1, c - body * 0.8, c + body * 0.8, low, side, GOLD[k % 3], wrap=True, decal="serp_belly")


def _humps(isle: Isle) -> List[Dict]:
    """Her ten humps, each a switchable solid (all of them up: that is how
    the bots' map of the place is made), with the ridge it leaves when it is
    down."""
    b = isle.b
    humps = _hump_list()
    for h in humps:
        slices = hump_slices(h)
        crown = max(s[2] for s in slices)
        with b.detached() as parts:
            for k, (u0, u1, top, side, low) in enumerate(slices):
                slice_of_her(b, h["axis"], u0, u1, h["c"], top, side, low, k)
                if k % 2:
                    u = abs((k + 0.5) / len(slices) - 0.5) * 2.0
                    for sgn in (-1.0, 1.0):
                        fin(b, h["axis"], (u0 + u1) / 2.0, h["c"] + sgn * (BACK - 0.6), top - 0.06, 3.4 - u * 1.3,
                            long=(u1 - u0) * 1.5, lean=1.0 if (u0 + u1) / 2.0 < (h["a"] + h["b"]) / 2.0 else -1.0)
        key = "hump_%d" % h["i"]
        boxes: List = []

        def solid(u0: float, u1: float, half: float, y0: float, y1: float) -> List:
            if h["axis"] == "x":
                lo, hi = [u0, y0, h["c"] - half], [u1, y1, h["c"] + half]
            else:
                lo, hi = [h["c"] - half, y0, u0], [h["c"] + half, y1, u1]
            return [[round(lo[0] + b.ox, 3), round(lo[1], 3), round(lo[2] + b.oz, 3)],
                    [round(hi[0] + b.ox, 3), round(hi[1], 3), round(hi[2] + b.oz, 3)]]

        b.dynamic(key, parts, on=True, group="humps")
        down = round(crown - (BED_Y + 1.1), 3)             # how far she goes: her crown a hand over the bed
        for u0, u1, top, _side, _low in slices:
            if top - down > BED_Y + 0.05:
                boxes.append(solid(u0, u1, BODY, BED_Y - 0.5, top - down))
        b.dynamics[key + "_low"] = {"parts": [], "boxes": boxes, "on": False, "group": "humps_low"}
        h.update({"key": key, "down": down, "crown": round(crown, 2), "body": BODY, "back": BACK,
                  "slices": [[round(v, 3) for v in s] for s in slices]})
    return humps


# ===================================================== her neck and her head
def _neck_top(z: float) -> float:
    u = (z - NECK_Z[0]) / (NECK_Z[1] - NECK_Z[0])
    return YARD + (SKULL - YARD) * math.sin(math.pi / 2.0 * max(0.0, min(1.0, u)))


def _neck(isle: Isle) -> None:
    """Her neck: out of the rock of the yard, over the channel and up onto
    the back of her head."""
    b = isle.b
    z0, z1 = NECK_Z
    n = 26
    for k in range(n):
        u0, u1 = z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n
        top = round(_neck_top((u0 + u1) / 2.0), 2)
        thick = 7.6 + 1.6 * k / n
        slice_of_her(b, "z", u0, u1, 0.0, top, top - thick * 0.62, max(BED_Y, top - thick), k, half=5.4, body=6.8,
                     sky=28.0)
        if k % 2:
            for sgn in (-1.0, 1.0):
                fin(b, "z", (u0 + u1) / 2.0, sgn * 4.8, top - 0.06, 2.6 + 1.6 * k / n, long=4.0, lean=-1.0)


def _head(isle: Isle) -> None:
    """Her head, asleep on the Pillow with its chin on the rock: the jaw with
    its row of teeth, the long snout, the sockets of her eyes (the eyes are a
    rig), the brows, the horns raked back over her neck."""
    m = Half(isle)
    one = Half(isle, (1.0,))
    y = PILLOW

    def mid(x: float, y0: float, y1: float, z0: float, z1: float, colour: str, **kw) -> None:
        one.box(-x, x, y0, y1, z0, z1, colour, **kw)

    # the lower jaw, gold underneath
    for x, z0, z1 in ((10.4, -22.0, -10.0), (9.4, -10.0, -2.0), (8.0, -2.0, 4.0), (6.0, 4.0, 7.4)):
        mid(x, y, y + 1.4, z0, z1, GOLD[0], wrap=True, decal="serp_belly")
        mid(x + 0.5, y + 1.4, y + 3.4, z0, z1, EMERALD[2], wrap=True, decal="serp_side0")
    # the dark line of her mouth, and the teeth over the lip
    for x, z0, z1 in ((10.2, -21.0, -10.0), (9.2, -10.0, -2.0), (7.8, -2.0, 4.0), (5.8, 4.0, 7.2)):
        mid(x, y + 3.4, y + 4.2, z0, z1, "#5a1f2e")
    for x, z, tall in ((9.95, -8.6, 1.5), (9.95, -6.2, 1.2), (9.95, -3.8, 1.7), (8.55, -0.8, 1.3), (8.55, 1.6, 2.0),
                       (6.55, 5.2, 2.6)):
        m.box(x - 0.1, x + 0.5, y + 4.2 - tall, y + 4.4, z - 0.45, z + 0.45, BONE[2])
    m.box(3.4, 4.6, y + 1.4, y + 4.4, 7.4, 8.0, BONE[2])                 # the two big ones in front
    # the snout, stepping up to the brow
    for x, z0, z1, top, c in ((6.6, 4.0, 8.6, 20.4, 2), (8.2, -1.0, 4.0, 21.6, 3), (9.4, -5.5, -1.0, 22.8, 4)):
        mid(x, y + 4.2, top - 1.4, z0, z1, EMERALD[c], wrap=True, decal="serp_side0")
        mid(x - 1.0, top - 1.4, top, z0, z1, JADE[c], wrap=True, decal="serp_big")
    # the brow and the skull, with a socket either side for the eyes
    mid(8.4, y + 4.2, 23.0, -14.0, -5.5, EMERALD[0], wrap=True, decal="serp_side0")
    m.box(8.4, 12.2, y + 4.2, 18.0, -14.0, -5.5, EMERALD[2], wrap=True, decal="serp_side0")
    m.box(8.4, 12.2, 18.0, 23.0, -14.0, -13.0, EMERALD[1])
    mid(8.6, 23.0, 24.4, -14.0, -5.5, JADE[1], wrap=True, decal="serp_big")
    mid(10.6, y + 1.0, 24.4, -26.0, -14.0, EMERALD[1], wrap=True, decal="serp_big")
    mid(8.6, 24.4, SKULL, -26.0, -14.0, JADE[0], wrap=True, decal="serp_big")
    # cheeks
    m.box(10.6, 12.6, y + 0.8, y + 7.6, -24.0, -14.0, EMERALD[2], wrap=True, decal="serp_big")
    m.box(12.6, 13.8, y + 1.8, y + 6.0, -22.0, -15.4, JADE[2], wrap=True, decal="serp_side0")
    # her eyes' cores (the rig draws the eye round them)
    m.box(9.2, 12.8, 18.6, 22.4, -11.4, -7.4, "#f0dc8a")
    # the brow ridges, gold, hooding the eyes
    m.box(8.6, 13.4, 23.0, 24.2, -14.4, -5.0, GOLD[1], material="metal")
    m.box(9.2, 12.8, 24.2, 25.4, -13.4, -6.6, GOLD[2], material="metal")
    # nostrils on the end of her nose
    m.box(1.9, 4.7, 20.4, 21.2, 4.8, 8.0, GOLD[1], material="metal")
    m.box(2.6, 4.0, 21.2, 21.28, 5.6, 7.4, "#14302c", collide=False)
    m.box(2.4, 4.2, 18.8, 20.0, 8.6, 8.68, "#14302c", collide=False)
    # the horns: raked back and out over her neck, ringed with gold
    for k in range(6):
        m.box(5.8 + k * 0.75, 8.2 + k * 0.5, 24.4 + k * 2.0, 26.6 + k * 2.0, -20.0 - k * 2.4, -16.6 - k * 2.0,
              BONE[k % 3] if k % 2 == 0 else BONE[3])
    for k in (1, 3):
        m.box(5.7 + k * 0.75, 8.3 + k * 0.5, 25.6 + k * 2.0, 26.0 + k * 2.0, -20.1 - k * 2.4, -16.5 - k * 2.0, GOLD[2],
              material="metal")
    # a fin down the middle of her crown (either side of it is the way up)
    for k, (z, tall) in enumerate(((-16.4, 2.4), (-19.6, 3.6), (-23.0, 4.4))):
        fin(isle.b, "z", z, 0.0, SKULL - 0.06, tall, long=3.4, lean=-1.0, thick=1.2)


# =============================================================== the islets
STRAND = [ell(98.0, 0.0, 14.0, STRAND_Z, 5.0)]
WING_N = [ell(80.5, -85.0, 23.5, 23.0, 3.4), rec(86.0, 100.2, -72.0, -62.0), rec(57.0, 74.0, -100.0, -61.0)]
WING_S = [ell(80.5, 85.0, 23.5, 23.0, 3.4), rec(85.8, 100.2, 62.0, 72.0), rec(57.0, 84.0, 64.0, 100.2)]
ROCK_N = [ell(0.0, -104.0, 27.0, 24.0, 3.6), rec(-27.0, 27.0, -100.2, -85.8)]
RIBS_S = [ell(0.0, 104.0, 27.0, 24.0, 3.6), rec(-27.0, 27.0, 85.8, 100.2)]
PILLOWS = [ell(0.0, 0.0, 38.0, 28.0, 3.6)]


def _notches() -> List[Rect]:
    """Where her body goes into the rock: nothing else stands there."""
    out = []
    for h in _hump_list():
        w = BODY + 0.4
        if h["axis"] == "z":
            out.append((h["c"] - w, h["c"] + w, h["a"] - GAP, h["b"] + GAP))
        else:
            out.append((h["a"] - GAP, h["b"] + GAP, h["c"] - w, h["c"] + w))
    return out


def grotto_stair(x: float) -> float:
    """How high the grotto's stairs are at |x|."""
    k = (abs(x) - STAIR_X[0]) / (STAIR_X[1] - STAIR_X[0])
    return CAVE + (LAND - CAVE) * max(0.0, min(1.0, k))


def grotto_roof(x: float, z: float) -> float:
    """The grotto's ceiling: a rough dome, higher over the stairs."""
    e = min(GROTTO_OUT[1] - abs(x), GROTTO_OUT[3] - abs(z))
    y = 1.6 + 6.0 * max(0.0, min(1.0, e / 11.0)) ** 0.8 + 0.9 * noise(x * 2.3, z * 2.3)
    if STAIR_Z[0] - 1.0 < z < STAIR_Z[1] + 1.0 and abs(x) > 3.0:
        y = max(y, grotto_stair(abs(x) + 2.5) + 10.4)
    return round(min(y, 9.2), 2)


def _pillow_land() -> Country:
    return Country(PILLOWS, layers=[
        (rec(-34.0, 34.0, -24.0, 24.0), 5.6), (rec(-31.5, 31.5, -24.4, 24.0), 7.2), (rec(-29.0, 29.0, -24.6, 24.0), 8.9),
        (rec(-26.6, 26.6, -25.0, 24.2), 10.6), (rec(-25.0, 25.0, -25.4, 24.4), 12.3),
        (rec(-20.0, 20.0, -26.5, 24.6), PILLOW)],
        paths=[(-6.0, 6.0, 8.0, 26.0)], wave=1.0, soft=0.5, bare=[rec(-15.0, 15.0, -28.0, 9.0)])


def _islets(isle: Isle) -> List[Tuple[List[Tuple], str, str]]:
    """The country itself: the landing strands, the four corner islets,
    Skald's Rock and the Ribs, and the Pillow over the grotto.  Returns each
    field of columns and its look, east and west."""
    fields = []
    notch = _notches()
    shafts = _shafts()
    # ---- the landing strands: a beach up from the ships, dunes, meadow
    strand = Country(STRAND, rim=1.6, wave=0.9, soft=1.2, layers=[
        (rec(84.0, 108.6, -31.0, 31.0), 2.9), (rec(83.0, 105.0, -31.0, 31.0), LAND),
        (rec(98.0, 107.0, -28.0, -20.0), 5.8), (rec(100.0, 105.4, -27.0, -21.4), 7.2),
        (rec(98.0, 107.0, 20.0, 28.0), 5.8), (rec(100.0, 105.4, 21.4, 27.0), 7.2)],
        paths=[(84.0, 112.0, -17.5, -12.5), (84.0, 112.0, 12.5, 17.5), (90.0, 96.0, -31.0, 31.0)])
    walks = [turned((SHORE_X, 126.0, z - 3.2, z + 3.2), sx) for z in (-15.0, 15.0) for sx in (1.0, -1.0)]
    fields.append((raise_land(isle, (72.0, 124.0, -42.0, 42.0), strand, ("turf", "turf"), notch + walks, cell=(3.8, 5.8)),
                   "turf", "turf"))
    # ---- the northern corners: terraces climbing to the far one
    north = Country(WING_N, layers=[
        (rec(72.0, 103.0, -107.0, -74.0), 5.4), (rec(77.0, 103.0, -107.0, -79.0), 6.6),
        (rec(80.5, 103.0, -107.0, -84.0), 7.8), (rec(84.0, 103.0, -107.0, -88.5), 9.0),
        (rec(87.0, 103.0, -107.0, -92.5), 10.2), (rec(89.5, 102.0, -106.0, -95.5), 11.4)],
        paths=[(90.0, 96.0, -76.0, -62.0), (68.0, 96.0, -76.0, -70.5), (57.0, 72.0, -98.0, -88.0)])
    fields.append((raise_land(isle, (44.0, 118.0, -122.0, -48.0), north, ("olive", "lush"), notch + shafts + [WORKS],
                              cell=(3.9, 5.9)), "olive", "lush"))
    # ---- the southern corners
    south = Country(WING_S, layers=[
        (rec(60.0, 84.0, 77.0, 85.6), 5.4), (rec(65.0, 80.0, 78.0, 85.0), 6.8), (rec(69.0, 77.0, 79.0, 84.6), 8.2),
        (rec(62.0, 103.0, 100.8, 108.0), 5.6), (rec(100.6, 104.0, 70.0, 108.0), 5.6), (rec(72.0, 102.0, 102.4, 107.0), 7.0),
        (rec(84.0, 102.0, 101.4, 107.0), 8.4)],
        paths=[(56.0, 100.0, 87.5, 98.5), (87.5, 98.5, 62.0, 98.0)])
    fields.append((raise_land(isle, (44.0, 118.0, 48.0, 122.0), south, ("meadow", "salt"), notch + shafts, cell=(3.9, 5.9)),
                   "meadow", "salt"))
    # ---- Skald's Rock
    rock = Country(ROCK_N, layers=[(rec(-23.6, 23.6, -127.0, -85.0), 5.7), (rec(-20.4, 20.4, -127.0, -87.0), YARD)],
                   paths=[(-27.0, 27.0, -98.5, -87.5)])
    fields.append((raise_land(isle, (0.0, 41.0, -142.0, -66.0), rock, ("turf", "turf"),
                              notch + [(-7.0, 7.0, NECK_Z[0], NECK_Z[1]), HALL], cell=(3.9, 5.9)), "turf", "turf"))
    # ---- the Ribs
    ribs = Country(RIBS_S, layers=[(rec(-16.6, 16.6, 100.6, 127.0), GROUND_S)], paths=[(-27.0, 27.0, 87.5, 98.5)])
    fields.append((raise_land(isle, (0.0, 41.0, 66.0, 142.0), ribs, ("turf", "turf"), notch + [TOWER], cell=(3.9, 5.9)),
                   "turf", "turf"))
    # ---- the Pillow, and the roof of the grotto under it
    pillow = _pillow_land()
    keep = notch + _trenches() + [BLOWHOLE, SKULL_PAD]
    fields.append((raise_land(isle, (0.0, 52.0, -42.0, 42.0), pillow, ("turf", "turf"), keep + [GROTTO_OUT],
                              cell=(2.8, 4.2)), "turf", "turf"))
    fields.append((raise_land(isle, (0.0, GROTTO_OUT[1], GROTTO_OUT[2], GROTTO_OUT[3]), pillow, ("turf", "turf"), keep,
                              cell=(2.7, 3.9), base=grotto_roof), "turf", "turf"))
    # ---- the bar of sand through Fang Pass
    bar = Country([rec(FORD_X[0], FORD_X[1], FORD_Z[0] + 3.0, FORD_Z[1] - 3.0)], rim=-1.37, wave=2.2, soft=1.5,
                  shore=((3.6, -2.43), (7.0, -3.93)),
                  layers=[(ell(47.0, -11.0, 5.0, 3.4), 0.57), (ell(61.0, -2.0, 6.0, 3.6), 0.66),
                          (ell(74.0, -11.5, 6.0, 3.4), 0.57)])
    _ford(isle, bar)
    return fields


def _ford(isle: Isle, bar: Country) -> None:
    """The bar: sand just awash (nobody is slowed on it) and drier knolls."""
    b, rng = isle.b, isle.rng
    xs = cuts(rng, FORD_X[0] - 2.0, FORD_X[1] + 2.0, 3.6, 5.2)
    zs = cuts(rng, FORD_Z[0] - 6.0, FORD_Z[1] + 6.0, 3.0, 4.4)
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            r = (xs[i], xs[i + 1], zs[j], zs[j + 1])
            cx, cz = (r[0] + r[1]) / 2.0, (r[2] + r[3]) / 2.0
            got = bar.at(cx, cz)
            # (the shores either end have ledges of their own)
            if got is None or within(PILLOWS, cx, cz) > -11.0 or within(STRAND, cx, cz) > -11.0:
                got = got if got is not None and got[0] > -2.0 else None
            if got is None:
                continue
            h = got[0]
            for s in (1.0, -1.0):
                q = turned(r, s)
                holes = []
                for piece in carve(q, holes):
                    b.box([(piece[0] + piece[1]) / 2.0, (BED_Y + h) / 2.0, (piece[2] + piece[3]) / 2.0],
                          [piece[1] - piece[0], h - BED_Y, piece[3] - piece[2]],
                          rng.choice(SAND if h > 0 else SAND_WET if h > -2 else SHALLOW), studs=True)


# ================================================================ the caves
def _tunnels(isle: Isle) -> None:
    """The caves she wore smooth: from the grotto's side walls east and west
    and up inside the northern islets, from its south wall down under the
    channel and up inside the southern ones."""
    m = Half(isle)

    def run(area: Rect, axis: str, near: Tuple[float, float] = (0.0, 0.0)) -> None:
        """A length of tunnel: ``area`` is its inside, ``near`` how much of its
        first wall is another's at either end."""
        x0, x1, z0, z1 = area
        m.box(x0, x1, CAVE - 1.4, CAVE, z0, z1, SMOOTH[1])
        if axis == "x":
            m.box(x0 + near[0], x1 - near[1], CAVE - 1.4, CAVE_TOP, z0 - WALL, z0, SMOOTH[0])
            m.box(x0, x1, CAVE - 1.4, CAVE_TOP, z1, z1 + WALL, SMOOTH[2])
        else:
            m.box(x0 - WALL, x0, CAVE - 1.4, CAVE_TOP, z0, z1, SMOOTH[0])
            m.box(x1, x1 + WALL, CAVE - 1.4, CAVE_TOP, z0, z1, SMOOTH[2])
        # her scales have printed themselves on the rock, either side
        long, across = (x1 - x0, z1 - z0) if axis == "x" else (z1 - z0, x1 - x0)
        n = max(1, int(round(long / 8.0)))
        for k in range(n):
            a, c = long * k / n + 1.0, long * (k + 1) / n - 1.0
            for v0, v1 in ((0.0, 0.1), (across - 0.1, across)):
                r = (x0 + a, x0 + c, z0 + v0, z0 + v1) if axis == "x" else (x0 + v0, x0 + v1, z0 + a, z0 + c)
                m.box(r[0], r[1], CAVE + 1.2, CAVE_TOP - 2.0, r[2], r[3], SMOOTH[1], wrap=True, decal="serp_worn",
                      collide=False)

    e, s = EAST_DOOR, SOUTH_DOOR
    # ---- the northern pair
    run((GROTTO_OUT[1], TURN_X[0], e[0], e[1]), "x", (0.0, WALL))
    m.box(TURN_X[0], TURN_X[1], CAVE - 1.4, CAVE, e[0], e[1], SMOOTH[1])                     # the corner
    m.box(TURN_X[0], TURN_X[1] + WALL, CAVE - 1.4, CAVE_TOP, e[1], e[1] + WALL, SMOOTH[2])
    m.box(TURN_X[1], TURN_X[1] + WALL, CAVE - 1.4, CAVE_TOP, e[0], e[1], SMOOTH[0])
    run((TURN_X[0], TURN_X[1], UP_N[0], e[0]), "z")
    # ---- the southern pair
    run((s[0], s[1], GROTTO_OUT[3], TURN_Z[0]), "z")
    m.box(s[0], s[1], CAVE - 1.4, CAVE, TURN_Z[0], TURN_Z[1], SMOOTH[1])
    m.box(s[0] - WALL, s[1], CAVE - 1.4, CAVE_TOP, TURN_Z[1], TURN_Z[1] + WALL, SMOOTH[2])
    m.box(s[0] - WALL, s[0], CAVE - 1.4, CAVE_TOP, TURN_Z[0], TURN_Z[1], SMOOTH[0])
    run((s[1], UP_S[0], TURN_Z[0], TURN_Z[1]), "x", (WALL, 0.0))
    # ---- the roof of all of it is the sea bed, with windows of her scale let in
    panes = [turned(w, sx) for w in WINDOWS for sx in (1.0, -1.0)]
    for k, r in enumerate(_tunnel_rects()):
        for j, piece in enumerate(carve(r, [w for w in panes if touches(w, r)])):
            slab(isle.b, piece, BED_Y, BED_Y - CAVE_TOP, BED[(k + j) % len(BED)], studs=True)
    for w0, w1, w2, w3 in WINDOWS:
        m.box(w0 + 0.5, w1 - 0.5, BED_Y - 0.75, BED_Y - 0.2, w2 + 0.5, w3 - 0.5, "#9af0dc", material="glass", alpha=0.34)
        for a, c, z0, z1 in ((w0, w1, w2, w2 + 0.5), (w0, w1, w3 - 0.5, w3), (w0, w0 + 0.5, w2 + 0.5, w3 - 0.5),
                             (w1 - 0.5, w1, w2 + 0.5, w3 - 0.5)):
            m.box(a, c, CAVE_TOP - 0.12, BED_Y + 0.14, z0, z1, GOLD[1], material="metal")
    # ---- the stairs up inside the islets
    x0, x1 = TURN_X
    for a, c in ((x0 - WALL, x0), (x1, x1 + WALL)):
        m.box(a, c, CAVE - 1.4, LAND, UP_N[1], UP_N[0], SMOOTH[0])
    for sx in (1.0, -1.0):
        xa, xb = sorted((sx * x0, sx * x1))
        flight(isle.b, "z", UP_N[0], UP_N[1], xa, xb, CAVE, LAND, SMOOTH[1], fill=CAVE - 1.4, rise=1.05)
    for z0, z1, y in ((-66.0, -62.0, -3.2), (-70.0, -66.0, 0.0), (-74.0, -70.0, 2.9)):
        m.box(x0, x1, y, LAND, z0, z1, ROCK[1])
    z0, z1 = TURN_Z
    for a, c in ((z0 - WALL, z0), (z1, z1 + WALL)):
        m.box(UP_S[0], UP_S[1], CAVE - 1.4, LAND, a, c, SMOOTH[0])
    for sx in (1.0, -1.0):
        flight(isle.b, "x", sx * UP_S[0], sx * UP_S[1], z0, z1, CAVE, LAND, SMOOTH[1], fill=CAVE - 1.4, rise=1.05)
    for xa, xb, y in ((57.0, 61.0, -3.2), (61.0, 65.0, 0.0), (65.0, 69.0, 2.9)):
        m.box(xa, xb, y, LAND, z0, z1, ROCK[1])
    # ---- dry down here, whatever the sea is doing
    dry = [[GROTTO_OUT[0], GROTTO_OUT[1], GROTTO_OUT[2], GROTTO_OUT[3], 12.0]]
    dry += [[r[0], r[1], r[2], r[3], CAVE_TOP] for r in _tunnel_rects()]
    dry += [[r[0], r[1], r[2], r[3], LAND + 0.1] for r in _shafts() + _trenches()]
    isle.b.extra["dry"] = dry


def _grotto(isle: Isle) -> None:
    """The Egg Grotto: a great round-shouldered room under the Pillow, a hole
    in its roof, stairs down along its north wall from both sides."""
    m = Half(isle)
    one = Half(isle, (1.0,))
    x1, z0, z1 = GROTTO[1], GROTTO[2], GROTTO[3]
    X1, Z0, Z1 = GROTTO_OUT[1], GROTTO_OUT[2], GROTTO_OUT[3]
    top = 4.0
    one.box(-X1, X1, CAVE - 1.4, CAVE, Z0, Z1, SMOOTH[1], studs=True)
    # ---- the walls: north whole, south with the two tunnels' doors, the sides
    # with a tunnel's door and the stairs coming through
    one.box(-X1, X1, CAVE, top, Z0, z0, SMOOTH[0])
    a, c = SOUTH_DOOR
    one.box(-a, a, CAVE, top, z1, Z1, SMOOTH[0])
    m.box(c, X1, CAVE, top, z1, Z1, SMOOTH[2])
    m.box(a, c, CAVE_TOP, top, z1, Z1, SMOOTH[2])
    e0, e1 = EAST_DOOR
    m.box(x1, X1, CAVE, top, e1, z1, SMOOTH[0])
    m.box(x1, X1, CAVE_TOP, top, e0, e1, SMOOTH[2])
    m.box(x1, X1, CAVE, grotto_roof(23.0, STAIR_Z[1] + 1.4) + 1.0, STAIR_Z[1], e0, SMOOTH[0])
    # ---- the stairs
    for s in (1.0, -1.0):
        flight(isle.b, "x", s * STAIR_X[0], s * STAIR_X[1], STAIR_Z[0], STAIR_Z[1], CAVE, LAND, SMOOTH[2],
               fill=CAVE - 0.7, rise=1.05)
    isle.idol(NEST[0], CAVE + 1.0, NEST[1])


# ============================================== where a hump meets the shore
def dragon_post(m: Half, x: float, z: float, y: float, tall: float, face: Tuple[float, float], colour: str) -> None:
    """A carved post with a dragon's head looking along ``face``."""
    m.box(x - 1.0, x + 1.0, y - 1.37, y + 0.9, z - 1.0, z + 1.0, ROCK[2])
    m.box(x - 0.6, x + 0.6, y + 0.9, y + tall, z - 0.6, z + 0.6, OAK[1], wrap=True, decal="serp_knot")
    for h in (0.34, 0.68):
        m.box(x - 0.72, x + 0.72, y + tall * h, y + tall * h + 0.4, z - 0.72, z + 0.72, colour)
    fx, fz = face
    top = y + tall
    ax, az = abs(fx), abs(fz)

    def part(a0: float, a1: float, half: float, y0: float, y1: float, c: str) -> None:
        m.box(x + min(fx * a0, fx * a1) - az * half, x + max(fx * a0, fx * a1) + az * half, top + y0, top + y1,
              z + min(fz * a0, fz * a1) - ax * half, z + max(fz * a0, fz * a1) + ax * half, c)
    part(-0.75, 0.75, 0.62, 0.0, 1.0, OAK[2])
    part(-0.7, 1.2, 0.66, 1.0, 1.9, OAK[0])
    part(0.9, 2.3, 0.48, 0.9, 1.5, OAK[2])
    part(0.9, 2.1, 0.4, 0.45, 0.8, RED)
    part(-1.1, -0.7, 0.3, 0.7, 2.7, colour)


def _landings(isle: Isle, humps: Sequence[Dict]) -> None:
    """At either end of every hump: a dragon post on one side of the way and
    on the other a rune stone, whose runes say how the hump lies (the rig
    lights them) -- and underneath, MIND THE GAP."""
    b = isle.b
    m = Half(isle, (1.0,))
    for h in humps:
        for end, out in ((h["a"] - GAP, -1.0), (h["b"] + GAP, 1.0)):
            for sgn in (-1.0, 1.0):
                u, v = end + out * 1.9, h["c"] + sgn * 7.7
                x, z = (u, v) if h["axis"] == "x" else (v, u)
                y = floor(b, x, z, 9.0)
                face = (-out, 0.0) if h["axis"] == "x" else (0.0, -out)
                if sgn * out > 0:
                    dragon_post(m, x, z, y, 6.4, face, (RED, YOLK, BLUE)[h["i"] % 3])
                    continue
                w, d = (0.7, 2.6) if h["axis"] == "x" else (2.6, 0.7)
                m.box(x - w / 2 - 0.5, x + w / 2 + 0.5, y - 1.43, y + 0.5, z - d / 2 - 0.5, z + d / 2 + 0.5, ROCK[3])
                m.box(x - w / 2, x + w / 2, y + 0.5, y + 4.6, z - d / 2, z + d / 2, ROCK_DARK)
                m.box(x - w * 0.42, x + w * 0.42, y + 4.6, y + 5.5, z - d * 0.32, z + d * 0.32, ROCK_DARK)
                b.rig("serp_runes", x, y + 2.6, z, i=h["i"], ax=h["axis"], w=2.6, seed=h["i"] * 2 + (1 if out > 0 else 0))


# ========================================== her grandmother: skull and bones
def somebody(isle: Isle, job: str, x: float, y: float, z: float, yaw: float, solid: bool = True) -> None:
    """One of the islanders at work (a rig), and what a body meets of them."""
    isle.b.rig("serp_folk", x, y, z, yaw=yaw, job=job)
    if solid:
        isle.b.box([x, y + 2.6, z], [2.2, 5.2, 1.8], "#ffffff", alpha=0.0)


def _skull(isle: Isle) -> None:
    """Her grandmother's skull, nose to nose with her: in at the back of it
    off the backbone, out between the jaws onto the Pillow."""
    b = isle.b
    y = PILLOW
    x0, x1, z0, z1 = SKULL_PAD
    dark = "#cbbd94"

    def bone(x_0: float, x_1: float, ya: float, yb: float, za: float, zb: float, colour: str = BONE[0],
             both: bool = True) -> None:
        for s in ((1.0, -1.0) if both else (1.0,)):
            xa, xb = sorted((s * x_0, s * x_1))
            b.box([(xa + xb) / 2.0, y + (ya + yb) / 2.0, (za + zb) / 2.0], [xb - xa, yb - ya, zb - za], colour,
                  decal="serp_bone")["dw"] = 1

    def mid(half: float, ya: float, yb: float, za: float, zb: float, colour: str = BONE[0]) -> None:
        bone(-half, half, ya, yb, za, zb, colour, both=False)

    m = Half(isle)
    one = Half(isle, (1.0,))
    one.box(x0, x1, BED_Y, y - 0.8, z0, z1, ROCK[1])
    one.box(x0, x1, y - 0.8, y, z0, z1, BONE[3], studs=True)
    m.box(9.0, 11.5, BED_Y, 7.0, 25.5, 33.0, ROCK[0])
    m.box(6.0, 9.6, BED_Y, 3.4, 35.0, 38.5, ROCK[2])
    one.box(-5.2, 5.2, y - 2.6, y, z1, SPINE_Z[0], BONE[1])
    # ---- the lower jaw, lying open either side of the way out
    for za, zb, h, xo, c in ((17.6, 20.0, 1.3, 6.4, 2), (20.0, 24.0, 1.7, 7.0, 0), (24.0, 28.4, 2.1, 7.4, 1),
                             (28.4, 32.4, 2.7, 7.8, 0)):
        bone(5.1, xo, 0.0, h, za, zb, BONE[c])
    bone(6.2, 7.8, 2.7, 5.2, 30.2, 32.2, dark)
    for z, h, t, w in ((18.4, 1.3, 4.2, 0.62), (21.4, 1.7, 1.9, 0.5), (23.4, 1.7, 2.3, 0.5), (25.8, 2.1, 1.7, 0.46),
                       (27.8, 2.1, 1.4, 0.42)):
        bone(5.75 - w, 5.75 + w, h, h + t * 0.6, z - w, z + w, BONE[2])
        bone(5.75 - w * 0.6, 5.75 + w * 0.6, h + t * 0.6, h + t, z - w * 0.6, z + w * 0.6, "#fffbee")
    # ---- the upper jaw over the way, stepping up to the brow, its teeth hanging
    mid(4.6, 9.0, 10.4, 19.6, 21.6, BONE[2])
    mid(5.8, 8.8, 11.2, 21.6, 25.0, BONE[0])
    mid(6.8, 8.8, 12.2, 25.0, 28.6, BONE[1])
    mid(7.6, 9.0, 13.2, 28.6, 31.8, BONE[0])
    bone(4.9, 6.6, 7.0, 8.8, 20.6, 25.0, BONE[1])
    bone(5.2, 7.4, 6.8, 8.8, 25.0, 31.8, BONE[2])
    for z, h, t, w in ((21.2, 7.0, 4.0, 0.66), (23.6, 7.0, 1.8, 0.5), (26.0, 6.8, 2.6, 0.54), (28.4, 6.8, 1.9, 0.46),
                       (30.6, 6.8, 1.5, 0.42)):
        bone(5.95 - w, 5.95 + w, h - t * 0.55, h, z - w, z + w, BONE[2])
        bone(5.95 - w * 0.6, 5.95 + w * 0.6, h - t, h - t * 0.55, z - w * 0.6, z + w * 0.6, "#fffbee")
    # her nose: two hollows on top of it, dark
    bone(1.0, 3.2, 11.2, 11.7, 21.8, 24.6, BONE[3])
    m.box(1.4, 2.8, y + 11.7, y + 11.78, 22.2, 24.2, "#2e281e", collide=False)
    m.box(1.2, 2.8, y + 9.6, y + 10.2, 19.52, 19.6, "#2e281e", collide=False)
    # ---- the eyes: round hollows, a cheekbone under them and a brow over them
    za, zb = 31.8, 37.8
    bone(6.0, 8.6, 0.0, 13.0, za, za + 1.2, BONE[1])
    bone(6.0, 8.6, 0.0, 13.0, zb, zb + 1.2, BONE[1])
    bone(6.0, 8.6, 0.0, 2.8, za + 1.2, zb, BONE[0])
    bone(8.6, 10.2, 1.2, 3.6, za - 1.4, zb + 0.8, BONE[2])
    bone(6.0, 8.6, 10.2, 13.0, za + 1.2, zb, BONE[0])
    for z in (za + 1.2, zb - 1.3):
        bone(6.3, 8.4, 2.8, 4.2, z, z + 1.3, dark)
        bone(6.3, 8.4, 8.8, 10.2, z, z + 1.3, dark)
    bone(8.6, 10.8, 9.6, 12.0, za - 1.8, zb + 0.4, BONE[2])
    bone(8.6, 9.8, 12.0, 12.9, za - 0.8, zb - 0.6, BONE[0])
    # ---- the top of her head, the crest down it, the horns
    mid(8.2, 13.0, 14.6, za - 0.6, zb + 1.2, BONE[0])
    mid(6.0, 14.6, 15.8, za + 0.8, zb + 1.0, BONE[2])
    mid(3.6, 15.8, 16.6, za + 1.8, zb + 0.6, BONE[1])
    for k, z in enumerate((za + 2.4, za + 4.0, za + 5.6)):
        mid(0.5, 16.6, 17.8 + k * 0.5, z - 0.6, z + 0.7, dark)
    for k in range(6):
        for s, n in ((1.0, 6), (-1.0, 2)):
            if k < n:
                w = 2.5 - k * 0.3
                b.box([s * (7.6 + k * 0.9), y + 14.4 + k * 1.7, zb - 0.6 + k * 2.0], [w, 2.2, w + 0.5],
                      dark if k % 2 else BONE[1], decal="serp_bone")["dw"] = 1
    # ---- what people leave her: candles along the jaw, a rune painted on her
    # nose, a garland
    for z, h, base in CANDLES:
        m.box(6.5, 7.0, y + base, y + base + h, z - 0.25, z + 0.25, WHITE)
        m.box(6.62, 6.88, y + base + h, y + base + h + 0.3, z - 0.12, z + 0.12, "#ffd27a", material="neon", collide=False)
    one.box(-4.0, 4.0, y + 9.1, y + 10.3, 19.44, 19.52, BONE[2], decal="serp_hush", collide=False)
    b.parts[-1]["r"] = [0.0, round(math.pi, 4), 0.0]
    b.rig("serp_candles", 0.0, y, 26.0, spots=[[s * 6.75, base + h + 0.3, round(z - 26.0, 2)] for s in (1.0, -1.0)
                                               for z, h, base in CANDLES])


# candles on her grandmother's jaw: z, how tall, how high the bone is there
CANDLES = ((20.8, 0.9, 1.7), (22.4, 0.6, 1.7), (25.0, 1.1, 2.1), (27.0, 0.7, 2.1), (29.2, 1.0, 2.7))


def spine_top(z: float) -> float:
    """The backbone's way over the channel: it sags a little in the middle."""
    k = (z - SPINE_Z[0]) / (SPINE_Z[1] - SPINE_Z[0])
    return PILLOW + (UPSTAIRS - PILLOW) * k - 1.5 * math.sin(math.pi * k)


def _bones(isle: Isle) -> None:
    """The backbone, vertebra by vertebra, and the ribs going down either side
    of it into the sea and the ground: a nave to walk (or swim) through."""
    m = Half(isle)
    one = Half(isle, (1.0,))
    z0, z1 = SPINE_Z
    n = 17
    long = (z1 - z0) / n
    for k in range(n):
        a = z0 + long * k
        top = round(spine_top(a + long / 2.0), 2)
        c = BONE[k % 3]
        one.box(-3.4, 3.4, top - 2.2, top, a + 0.15, a + long - 0.15, c, wrap=True, decal="serp_bone")
        one.box(-1.7, 1.7, top - 3.3, top - 2.2, a, a + long, BONE[3])
        one.box(-3.0, 3.0, top - 1.3, top - 0.35, a - 0.15 if k else a, a + 0.15, BONE[3])
        mid = a + long / 2.0
        m.box(3.4, 4.4, top - 1.6, top + (1.9 if k % 2 else 1.1), mid - 0.9, mid + 0.9, BONE[(k + 1) % 3])
        m.box(4.4, 6.6, top - 1.5, top - 0.7, mid - 0.7, mid + 0.7, BONE[(k + 2) % 3])
    # the ribs
    for j, z in enumerate((46.0, 53.4, 60.8, 68.2, 75.6, 82.8, 100.8)):
        y = spine_top(z) - 1.0
        big = 1.0 + 0.10 * math.sin(math.pi * j / 6.0)
        for xa, xb, ya, yb, t, c in ((1.7, 8.2, -1.7, -0.2, 0.80, 0), (7.4, 11.6, -3.7, -0.9, 0.74, 1),
                                     (10.8, 14.0, -7.4, -2.6, 0.84, 2), (13.0, 15.4, -12.6, -6.2, 0.77, 0),
                                     (14.0, 15.9, -30.0, -11.2, 0.86, 1)):
            m.box(xa * big, xb * big, max(BED_Y, y + ya), y + yb, z - t, z + t, BONE[c], wrap=True, decal="serp_bone")


def _lighthouse(isle: Isle) -> None:
    """The lighthouse, built among the ribs where they are thickest: a room
    at the bottom with the stairs up out of it, the keeper's parlour over it
    where the backbone comes in, and stairs up the outside either way to the
    gallery round the lamp."""
    b = isle.b
    m = Half(isle)
    one = Half(isle, (1.0,))
    x1, z0, z1 = TOWER[1], TOWER[2], TOWER[3]
    t = 1.2
    g, f, d = GROUND_S, UPSTAIRS, DECK_S
    lime, red, stone = "#f4efe2", "#c8443a", ROCK[2]
    pave(isle, (0.0, x1, z0, z1), g, colours=(OAK[2], OAK[0], PLANK), size=(3.0, 4.2))

    def wall(y0: float, y1: float, colour: str, holes_x=(), holes_z0=(), holes_z1=()) -> None:
        """One course of the tower: holes are (from, to, bottom, top)."""
        for s in (1.0, -1.0):
            _holed(b, "z", s * (x1 - t / 2.0), t, z0, z1, y0, y1, colour, holes_x)
        _holed(b, "x", z0 + t / 2.0, t, -x1 + t, x1 - t, y0, y1, colour, holes_z0)
        _holed(b, "x", z1 - t / 2.0, t, -x1 + t, x1 - t, y0, y1, colour, holes_z1)

    doors = [(110.0, 116.5, g, g + 8.0)]
    wall(g, 8.6, stone, holes_x=doors)
    wall(8.6, f, lime, holes_x=doors, holes_z1=[(-5.6, -2.6, 9.4, 12.2), (2.6, 5.6, 9.4, 12.2)])
    wall(f, 17.0, lime, holes_z0=[(-3.2, 3.2, f, f + 8.0)], holes_x=[(111.0, 115.0, f + 3.0, f + 6.6)],
         holes_z1=[(-5.4, -2.2, f + 3.0, f + 6.4), (2.2, 5.4, f + 3.0, f + 6.4)])
    wall(17.0, 20.2, red, holes_z0=[(-3.2, 3.2, f, f + 8.0)], holes_x=[(111.0, 115.0, f + 3.0, f + 6.6)],
         holes_z1=[(-5.4, -2.2, f + 3.0, f + 6.4), (2.2, 5.4, f + 3.0, f + 6.4)])
    wall(20.2, d - 1.0, lime, holes_z0=[(-3.2, 3.2, f, f + 8.0)], holes_x=[(111.0, 115.0, f + 3.0, f + 6.6)],
         holes_z1=[(-5.4, -2.2, f + 3.0, f + 6.4), (2.2, 5.4, f + 3.0, f + 6.4)])
    for xa, xb, za, zb, ya, yb in ((2.2, 5.4, z1 - 0.7, z1 - 0.5, f + 3.0, f + 6.4), (2.6, 5.6, z1 - 0.7, z1 - 0.5, 9.4, 12.2),
                                   (x1 - 0.7, x1 - 0.5, 111.0, 115.0, f + 3.0, f + 6.6)):
        m.box(xa, xb, ya, yb, za, zb, "#bfe8e0", material="glass", alpha=0.4)
    # door frames, of bone
    m.box(x1, x1 + 0.5, g, g + 8.0, 109.2, 110.0, BONE[0])
    m.box(x1, x1 + 0.5, g, g + 8.0, 116.5, 117.3, BONE[0])
    m.box(x1, x1 + 0.6, g + 8.0, g + 9.0, 109.0, 117.5, BONE[1])
    # ---- the floors, open over the stairs
    hole = (-3.0, 3.0, 109.0, 119.0)
    inner = (-x1 + t, x1 - t, z0 + t, z1 - t)
    for k, r in enumerate(carve(inner, [hole])):
        slab(b, r, f, 1.0, OAK[k % 3], studs=True)
    flight(b, "z", hole[2], hole[3], hole[0], hole[1], g, f, OAK[1], fill=g, rise=0.9)
    m.box(3.0, 3.35, f, f + 2.4, 109.0, 119.0, OAK_DARK)
    slab(b, inner, d, 1.0, OAK[0], studs=True)
    # ---- the balcony on the north side, and the stairs up the outside
    one.box(-14.6, 14.6, f - 1.0, f, SPINE_Z[1], z0, BONE[3], studs=True)
    m.box(6.8, 14.6, f, f + 1.9, SPINE_Z[1], SPINE_Z[1] + 0.6, BONE[0])
    m.box(14.0, 14.6, f, f + 1.9, SPINE_Z[1] + 0.6, z0, BONE[1])
    steps = 12
    for k in range(steps):
        za, zb = z0 + 16.0 * k / steps, z0 + 16.0 * (k + 1) / steps
        y = f + (d - f) * (k + 1) / steps
        m.box(x1, 14.6, y - 1.5, y, za, zb, BONE[k % 2])
        m.box(14.6, 15.1, y - 1.5, y + (2.0 if k % 2 else 1.4), za, zb, BONE[2])
    m.box(x1, 15.1, d - 1.0, d, z0 + 16.0, z1 + 0.6, BONE[3], studs=True)
    m.box(14.5, 15.1, d, d + 1.9, z0 + 16.0, z1 + 0.6, BONE[0])
    one.box(-15.1, 15.1, d, d + 1.9, z1 + 0.6, z1 + 1.2, BONE[0])
    one.box(-15.1, 15.1, d - 1.0, d, z1 + 0.6, z1 + 1.2, BONE[1])
    one.box(-x1, x1, d - 1.0, d, z1, z1 + 0.6, BONE[3])
    m.box(x1 - t, x1, d - 1.0, d, z0, z1, OAK[2])
    one.box(-x1 + t, x1 - t, d - 1.0, d, z0, z0 + t, OAK[2])
    one.box(-x1 + t, x1 - t, d - 1.0, d, z1 - t, z1, OAK[2])
    m.box(x1 - 0.6, x1, d, d + 1.9, z0, z0 + 15.4, BONE[0])
    one.box(-x1 + 0.6, x1 - 0.6, d, d + 1.9, z0, z0 + 0.6, BONE[0])
    # the ribs it stands among, meeting high over the lamp
    for j, z in enumerate((105.6, 112.4, 119.2, 126.4)):
        up = (0.0, 1.6, 1.0, -2.4)[j]
        for k, (xa, xb, ya, yb, w) in enumerate((
                (17.0, 19.4, BED_Y, 8.4, 0.95), (17.6, 20.0, 7.6, 16.4, 0.88), (16.9, 19.5, 15.6, 23.6, 0.93),
                (15.2, 18.2, 22.8, 29.4, 0.85), (12.2, 16.2, 28.6, 33.6, 0.9), (8.2, 13.2, 32.4, 36.0, 0.8),
                (4.6, 9.0, 34.8, 37.2, 0.7))):
            lift = up if k > 2 else 0.0
            m.box(xa, xb, ya + (up if k > 3 else 0.0), yb + lift, z - w, z + w, BONE[(k + j) % 3], wrap=True, decal="serp_bone")
    # ---- the lamp room
    lx, la, lb = 4.6, 109.6, 118.8
    for s in (1.0, -1.0):
        b.box([s * (lx - 0.3), d + 1.1, (la + lb) / 2.0], [0.6, 2.2, lb - la], red)
        b.box([s * (lx - 0.3), d + 5.4, (la + lb) / 2.0], [0.16, 6.4, lb - la - 1.0], "#d8fff0", material="glass", alpha=0.22)
    for z in (la + 0.3, lb - 0.3):
        one.box(-lx + 0.6, lx - 0.6, d, d + 2.2, z - 0.3, z + 0.3, red)
        one.box(-lx + 0.6, lx - 0.6, d + 2.2, d + 8.6, z - 0.08, z + 0.08, "#d8fff0", material="glass", alpha=0.22)
        m.box(lx - 0.6, lx, d + 2.2, d + 8.6, z - 0.3, z + 0.3, IRON, material="metal")
    one.box(-1.4, 1.4, d, d + 3.0, 112.8, 115.6, IRON, material="metal")
    one.box(-1.1, 1.1, d + 3.0, d + 6.6, 113.1, 115.3, "#fff2c0", material="neon")
    for k, (r, y0, y1) in enumerate(((lx + 0.9, 8.6, 9.4), (lx, 9.4, 10.8), (lx - 1.3, 10.8, 12.2), (lx - 2.6, 12.2, 13.8),
                                     (lx - 3.8, 13.8, 15.8))):
        one.box(-r, r, d + y0, d + y1, 114.2 - r, 114.2 + r, (JADE[1], JADE[2], JADE[3], JADE[4], GOLD[0])[k])
    b.rig("serp_lamp", 0.0, d + 4.8, 114.2)
    b.rig("serp_vane", 0.0, d + 15.8, 114.2)
    # ---- the room at the bottom: ropes, a boat under repair, lobster pots
    m.box(5.4, 8.2, g, g + 2.6, 119.6, 123.4, OAK[1], decal="planks")
    m.box(5.8, 7.8, g + 2.6, g + 4.4, 120.2, 122.4, OAK[2], decal="planks")
    m.cyl(5.6, 106.4, g, g + 3.2, 2.6, "#7a5232")
    m.cyl(5.6, 106.4, g + 3.2, g + 3.5, 2.8, ROPE)
    for x, z in ((6.6, 117.8), (6.6, 108.0)):
        m.box(x - 0.45, x + 0.45, f - 1.6, f - 1.0, z - 0.45, z + 0.45, IRON, material="metal", collide=False)
        m.box(x - 0.35, x + 0.35, f - 2.5, f - 1.6, z - 0.35, z + 0.35, "#ffcf7a", material="neon", collide=False)
    # ---- the parlour: a bunk, a stove, the chart of her comings and goings
    b.box([-6.6, f + 1.0, 121.2], [3.2, 2.0, 4.6], OAK[1])
    b.box([-6.6, f + 2.2, 121.2], [3.0, 0.4, 4.4], "#4a8ab8")
    b.box([-6.6, f + 2.7, 122.8], [2.4, 0.6, 1.0], WHITE)
    b.box([6.4, f + 1.4, 121.8], [2.6, 2.8, 2.6], IRON, material="metal")
    b.box([6.4, f + 1.3, 120.42], [1.4, 1.0, 0.16], "#ff8a3a", material="neon", collide=False)
    b.cyl([6.4, f + 5.6, 122.0], [0.9, 5.6, 0.9], IRON, material="metal")
    b.box([-6.8, f + 1.4, 107.2], [2.6, 2.8, 4.4], OAK[2])
    b.box([-6.8, f + 2.83, 107.2], [2.4, 0.06, 3.8], "#e8dcb8", collide=False, decal="serp_chart")["dw"] = 1
    b.box([x1 - t - 0.1, f + 4.6, 107.4], [0.2, 4.6, 4.4], "#e8dcb8", decal="serp_chart")["dw"] = 1
    for x in (-6.6, 6.6):
        b.box([x, d - 1.3, 114.0], [0.9, 0.6, 0.9], IRON, material="metal", collide=False)
        b.box([x, d - 2.1, 114.0], [0.7, 1.0, 0.7], "#ffcf7a", material="neon", collide=False)
    somebody(isle, "watch", 12.4, d, 121.4, math.pi + 0.1)


def _holed(b: ArenaArea, axis: str, at: float, thick: float, lo: float, hi: float, y0: float, y1: float, colour: str,
           holes: Sequence[Tuple[float, float, float, float]] = (), **kw) -> None:
    """A course of wall from y0 to y1 with whatever of the holes crosses it."""
    cuts_ = sorted((a, c, max(y0, ya), min(y1, yb)) for a, c, ya, yb in holes if ya < y1 - 1e-6 and yb > y0 + 1e-6)

    def piece(a: float, c: float, ya: float, yb: float) -> None:
        if c - a > 1e-4 and yb - ya > 1e-4:
            along(b, axis, a, c, at - thick / 2.0, at + thick / 2.0, ya, yb, colour, **kw)
    cursor = lo
    for a, c, ya, yb in cuts_:
        piece(cursor, a, y0, y1)
        piece(a, c, y0, ya)
        piece(a, c, yb, y1)
        cursor = c
    piece(cursor, hi, y0, y1)


# ==================================================== Skald's Rock: the hall
def _hull(t: float) -> Tuple[float, float]:
    """The upturned longship, ``t`` from -1 (stern) to 1 (prow): how far out
    her gunwale is, and how high her keel stands over it."""
    k = abs(t)
    return max(0.7, 13.6 * (1.0 - k ** 3.6)), 10.4 - 5.2 * k ** 4


def shield(b: ArenaArea, axis: str, at: float, y: float, u: float, size: float, k: int) -> None:
    """A round shield hung flat on a wall that runs along ``axis``: only its
    painting shows (a part with a negative alpha is a sticker)."""
    part = along(b, axis, u - size / 2.0, u + size / 2.0, at - 0.14, at + 0.14, y - size / 2.0, y + size / 2.0, WHITE,
                 wrap=True, decal="serp_shield%d" % k, collide=False)
    part["a"] = -1.0


def _hall(isle: Isle) -> None:
    """The Keel Hall: walls of oak, and for a roof a longship turned keel up,
    her dragon hanging head down over the door.  A long fire down the middle,
    boards either side of it, the high seat at the end."""
    b = isle.b
    m = Half(isle)
    one = Half(isle, (1.0,))
    x1, z0, z1 = HALL[1], HALL[2], HALL[3]
    t, y, eave = 1.2, YARD, YARD + 9.2
    pave(isle, (0.0, x1, z0, z1), y, colours=(OAK[2], PLANK, OAK[0]), size=(2.6, 3.8))
    # ---- the walls: doors to the yard and to both landings
    doors_z = [(-3.4, 3.4, y, y + 8.0)]
    side = [(-110.6, -105.0, y, y + 8.0)]
    for k in range(3):
        ya, yb = y + 8.7 * k / 3.0, y + 8.7 * (k + 1) / 3.0
        c = (OAK_DARK, OAK[1], OAK[0])[k]
        for s in (1.0, -1.0):
            _holed(b, "z", s * (x1 - t / 2.0), t, z0, z1, ya, yb, c, side)
        _holed(b, "x", z1 - t / 2.0, t, -x1 + t, x1 - t, ya, yb, c, doors_z)
        _holed(b, "x", z0 + t / 2.0, t, -x1 + t, x1 - t, ya, yb, c)
    # posts along the outside, the painted rail over them, shields on it
    for z in (-125.4, -120.0, -114.6, -111.6, -104.6):
        m.box(x1, x1 + 0.7, y - 0.6, eave - 0.5, z - 0.6, z + 0.6, OAK_DARK)
    m.box(4.0, 5.2, y - 0.2, eave - 0.06, z1, z1 + 0.8, OAK_DARK, wrap=True, decal="serp_knot")
    m.box(9.4, 10.6, y - 0.2, eave - 0.5, z1, z1 + 0.8, OAK_DARK)
    one.box(-x1 + t, x1 - t, eave - 0.5, eave, z1 - t, z1, OAK_DARK)
    one.box(-x1 + t, x1 - t, eave - 0.5, eave, z0, z0 + t, OAK_DARK)
    for k, z in enumerate((-123.0, -117.4)):
        for s in (1.0, -1.0):
            shield(b, "z", s * (x1 + 0.19), y + 5.2, z, 3.6, (k + (s > 0)) % 3)
    # ---- the ship over it: strakes in steps from the gunwale up to the keel
    n, cz, half = 14, -115.4, 20.6
    long = 2.0 * half / n
    rows = 6
    for k in range(n):
        za, zb = cz - half + long * k, cz - half + long * (k + 1)
        w, high = _hull(((za + zb) / 2.0 - cz) / half)
        xs = [w * math.sqrt(max(0.0, 1.0 - (j / float(rows)) ** 2.2)) for j in range(rows + 1)]
        for j in range(rows):
            ya, yb = eave + high * j / rows, eave + high * (j + 1) / rows
            inner = max(0.0, xs[j + 1] - 0.9)
            if xs[j] - inner < 0.3:
                inner = max(0.0, xs[j] - 0.6)
            c = (OAK_DARK, "#5e4128", "#6a4a2e")[(j + k // 3) % 3]
            if j == 1:
                c = (RED, WHITE)[k % 2]
            if inner <= 0.02:
                one.box(-xs[j], xs[j], ya, yb, za, zb, c)
            else:
                m.box(inner, xs[j], ya, yb, za, zb, c)
        # the gunwale lies on the walls: a sill closes the gap to them
        if za < z1 + 0.2 and zb > z0 - 0.2 and w > x1:
            m.box(x1 - t, w - 0.06, eave - 0.5, eave, max(za, z0), min(zb, z1), OAK_DARK)
        one.box(-0.7, 0.7, eave + high - 0.02, eave + high + 1.2, za, zb, OAK_DARK)
        if k % 2 and z0 + t < za and zb < z1 - t:
            # her frames, seen from inside
            zc = (za + zb) / 2.0
            for j in range(rows - 1):
                ya, yb = eave + high * j / rows, eave + high * (j + 1) / rows
                inner = max(0.0, xs[j + 1] - 0.9)
                if inner > 0.8:
                    m.box(max(0.0, inner - 0.5), inner, ya, yb, zc - 0.35, zc + 0.35, OAK[2])
    # the gables under her, closed with boards
    for z, zo in ((z1 - t / 2.0, 1), (z0 + t / 2.0, -1)):
        w, high = _hull((z - cz) / half)
        for j in range(rows - 1):
            r = w * math.sqrt(max(0.0, 1.0 - ((j + 1) / float(rows)) ** 2.2)) - 0.9
            if r > 0.6:
                one.box(-r, r, eave + high * j / rows, eave + high * (j + 1) / rows, z - 0.4, z + 0.4, OAK[(j + 1) % 3])
    # ---- her dragon, head down over the way in
    z = cz + half
    one.box(-0.7, 0.7, eave - 1.2, eave + 5.6, z, z + 1.2, OAK[1])
    one.box(-0.9, 0.9, eave - 2.2, eave + 0.6, z + 1.2, z + 2.4, OAK[0], wrap=True, decal="serp_knot")
    one.box(-1.1, 1.1, eave - 2.6, eave - 0.6, z + 2.4, z + 5.0, OAK[2])
    one.box(-0.8, 0.8, eave - 1.9, eave - 0.9, z + 5.0, z + 6.8, OAK[0])
    one.box(-0.7, 0.7, eave - 0.6, eave - 0.3, z + 3.4, z + 6.4, RED)
    m.box(1.1, 1.24, eave - 2.1, eave - 1.5, z + 3.2, z + 4.0, "#ffd24a", material="neon", collide=False)
    m.box(0.6, 1.0, eave - 3.6, eave - 2.6, z + 2.6, z + 3.2, YOLK)
    # ---- inside: the long fire, the boards and benches, the high seat
    for xa, xb, za, zb in ((-2.0, 2.0, -118.2, -117.4), (-2.0, 2.0, -110.8, -110.0), (-2.0, -1.2, -117.4, -110.8),
                           (1.2, 2.0, -117.4, -110.8)):
        one.box(xa, xb, y, y + 0.8, za, zb, ROCK[3])
    one.box(-1.2, 1.2, y + 0.02, y + 0.35, -117.4, -110.8, "#2a1a14", collide=False)
    one.box(-0.9, 0.9, y + 0.35, y + 0.6, -116.8, -111.4, "#ff7a2a", material="neon", collide=False)
    b.rig("serp_fire", 0.0, y + 0.6, -114.1, long=5.6)
    m.box(6.2, 7.9, y + 2.4, y + 2.8, -121.6, -112.0, PLANK)
    m.box(6.7, 7.4, y, y + 2.4, -120.8, -120.0, OAK_DARK)
    m.box(6.7, 7.4, y, y + 2.4, -113.6, -112.8, OAK_DARK)
    m.box(8.4, 9.4, y, y + 1.5, -122.0, -111.6, OAK[1])
    for z, c in ((-120.6, "#e8d8a8"), (-118.0, "#c87a3a"), (-115.4, "#e8d8a8"), (-113.4, "#b8482e")):
        m.box(6.6, 7.4, y + 2.8, y + 3.1, z - 0.4, z + 0.4, c)
    one.box(-4.6, 4.6, y, y + 0.9, z0 + t, -121.4, OAK[1], studs=True)
    one.box(-1.7, 1.7, y + 0.9, y + 2.6, z0 + t, -122.6, OAK_DARK)
    one.box(-1.7, 1.7, y + 2.6, y + 6.2, z0 + t, z0 + t + 0.6, OAK[0], decal="serp_knot")
    m.box(1.7, 2.3, y + 0.9, y + 7.2, z0 + t, z0 + t + 1.0, OAK_DARK, wrap=True, decal="serp_knot")
    m.box(1.6, 2.4, y + 7.2, y + 8.0, z0 + t - 0.05, z0 + t + 1.1, GOLD[0], material="metal")
    m.box(3.0, 8.0, y + 3.4, y + 8.0, z0 + t, z0 + t + 0.14, RED, decal="serp_raven", collide=False)
    for z in (-120.0, -114.6):
        m.box(5.0, 5.6, eave - 0.6, eave, z - 0.3, z + 0.3, IRON, material="metal", collide=False)
        m.box(4.9, 5.7, eave - 1.6, eave - 0.6, z - 0.4, z + 0.4, "#ffb84a", material="neon", collide=False)
        m.box(5.0, x1 - t, eave - 0.3, eave, z - 0.2, z + 0.2, OAK_DARK, collide=False)
    b.rig("serp_feast", 0.0, y, -116.0)
    b.box([3.6, y + 2.6, -120.4], [2.2, 5.2, 2.0], "#ffffff", alpha=0.0)
    # ---- the yard: the war drums either side of the neck
    for s in (1.0, -1.0):
        b.box([s * 11.4, y + 0.25, -94.4], [5.0, 0.5, 5.0], OAK[1])
        b.cyl([s * 11.4, y + 1.6, -94.4], [5.2, 2.2, 5.2], RED)
        b.cyl([s * 11.4, y + 2.8, -94.4], [5.5, 0.3, 5.5], YOLK)
        b.cyl([s * 11.4, y + 2.99, -94.4], [5.0, 0.12, 5.0], "#efe0b8")
        b.box([s * 11.4, y + 2.6, -98.1], [2.2, 5.2, 1.8], "#ffffff", alpha=0.0)
    b.rig("serp_drums", 0.0, y, -94.4)
    one.box(-3.6, 3.6, y + 9.5, y + 10.9, z1 - 0.1, z1 + 0.3, OAK[1], decal=sign_decal("KEEL HALL", OAK[1], "#f6d878", 5.1))


# ============================ the northern corners: scales in the west, kelp in the east
PANES = ("#e8485a", "#f7a43a", "#ffd84a", "#4ad07a", "#3ab8e8", "#8a6af0", "#f078c8")     # stained glass
KELP = ("#6a7a2a", "#7d8c32", "#5a6a26", "#8f9a3c")


def _pane(b: ArenaArea, axis: str, u: float, v: float, y: float, w: float, tall: float, k: int, t: float = 0.7) -> None:
    """One of her scales, planted on end: a shield of glass in a gold rim."""
    y -= 0.5
    rows = ((0.62, 0.0, 0.16), (0.92, 0.16, 0.44), (1.0, 0.44, 0.76), (0.78, 0.76, 0.92), (0.4, 0.92, 1.0))
    for j, (f, a, c) in enumerate(rows):
        along(b, axis, u - w * f / 2.0, u + w * f / 2.0, v - t / 2.0, v + t / 2.0, y + tall * a, y + tall * c,
              PANES[(k + j // 2) % len(PANES)], wrap=True, material="glass", alpha=0.84, decal="serp_pane%d" % ((k + j) % 3))
    along(b, axis, u - w * 0.36, u + w * 0.36, v - t * 0.75, v + t * 0.75, y, y + 0.9, GOLD[1])


def _curtain(b: ArenaArea, axis: str, u: float, v: float, y: float, w: float, tall: float, k: int, t: float = 0.7) -> None:
    """Kelp hung up to dry on a frame, as big as a planted scale."""
    y -= 0.5
    for s in (-1.0, 1.0):
        along(b, axis, u + s * (w / 2.0 - 0.25) - 0.25, u + s * (w / 2.0 - 0.25) + 0.25, v - 0.25, v + 0.25, y,
              y + tall, TIMBER)
    along(b, axis, u - w / 2.0 - 0.3, u + w / 2.0 + 0.3, v - 0.3, v + 0.3, y + tall, y + tall + 0.5, TIMBER)
    n = max(3, int(w / 0.75))
    along(b, axis, u - w / 2.0 + 0.5, u + w / 2.0 - 0.5, v - 0.16, v + 0.16, y + 1.3, y + tall, KELP[2], wrap=True,
          decal="serp_kelp")
    for j in range(n):
        a = u - w / 2.0 + 0.55 + (w - 1.1) * j / n
        low = y + 0.7 + ((j * 7 + k * 3) % 5) * 0.28
        along(b, axis, a, a + (w - 1.1) / n - 0.12, v - 0.3 + 0.1 * (j % 2), v + 0.3 - 0.1 * (j % 2), low, y + tall,
              KELP[(j + k) % 4], wrap=True, decal="serp_kelp")


# where the planted scales (and the kelp's frames) stand on the terraces, east half: along which axis, x, z, size
HEDGES = (("x", 79.0, -79.6, 4.0, 6.0), ("x", 84.4, -79.6, 4.0, 6.8), ("x", 99.0, -79.0, 3.8, 6.0),
          ("z", 77.6, -84.0, 4.0, 6.4), ("z", 77.6, -89.4, 4.0, 7.2), ("x", 86.0, -87.4, 4.2, 7.0),
          ("x", 96.6, -86.6, 4.2, 6.4), ("z", 81.6, -96.0, 4.2, 7.0), ("z", 81.6, -102.0, 4.0, 6.0),
          ("x", 73.6, -101.6, 4.0, 5.6), ("z", 70.4, -83.0, 3.8, 5.4), ("x", 100.6, -92.0, 3.4, 6.0))


def _terraces(isle: Isle) -> None:
    """The terraces' hedges -- her old scales planted on edge in the west,
    racks of kelp in the east -- and on the top terrace the great window, and
    the great drying loft."""
    b = isle.b
    for k, (axis, x, z, w, tall) in enumerate(HEDGES):
        y = floor(b, x, z, 20.0)
        _pane(b, axis, -x if axis == "x" else z, z if axis == "x" else -x, y, w, tall, k)
        _curtain(b, axis, x if axis == "x" else z, z if axis == "x" else x, y, w, tall, k)
    y, z = 11.4, -96.4
    # ---- west: the Rose Window, one great scale standing on two feet
    for s in (-1.0, 1.0):
        along(b, "x", -95.6 + s * 4.9 - 1.5, -95.6 + s * 4.9 + 1.5, z - 1.5, z + 1.5, y - 1.0, y + 8.6, ROCK[2])
        along(b, "x", -95.6 + s * 4.9 - 1.8, -95.6 + s * 4.9 + 1.8, z - 1.8, z + 1.8, y + 8.6, y + 9.4, GOLD[1],
              material="metal")
    rows = ((5.6, 9.4, 11.0), (6.6, 11.0, 13.4), (7.0, 13.4, 16.4), (6.4, 16.4, 18.8), (5.0, 18.8, 20.8), (3.0, 20.8, 22.2),
            (1.2, 22.2, 23.2))
    for j, (r, ya, yb) in enumerate(rows):
        for i in range(3):
            w = 2.0 * r / 3.0
            along(b, "x", -95.6 - r + w * i, -95.6 - r + w * (i + 1), z - 0.45, z + 0.45, y + ya, y + yb,
                  PANES[(i * 2 + j * 3) % len(PANES)], wrap=True, material="glass", alpha=0.8,
                  decal="serp_pane%d" % ((i + j) % 3))
        for s in (-1.0, 1.0):
            along(b, "x", -95.6 + s * (r + 0.25) - 0.25, -95.6 + s * (r + 0.25) + 0.25, z - 0.6, z + 0.6, y + ya, y + yb,
                  GOLD[j % 3], material="metal")
    b.rig("serp_window", -95.6, y + 15.0, z, seed=1)
    # ---- east: the drying loft, the same size in timber and weed
    for s in (-1.0, 1.0):
        along(b, "x", 95.6 + s * 4.9 - 1.5, 95.6 + s * 4.9 + 1.5, z - 1.5, z + 1.5, y - 1.0, y + 8.6, OAK_DARK, wrap=True,
              decal="planks")
        along(b, "x", 95.6 + s * 4.9 - 1.8, 95.6 + s * 4.9 + 1.8, z - 1.8, z + 1.8, y + 8.6, y + 9.4, TIMBER)
    for j, (r, ya, yb) in enumerate(rows):
        along(b, "x", 95.6 - r, 95.6 + r, z - 0.2, z + 0.2, y + ya, y + yb - 0.2, KELP[(j + 2) % 4], wrap=True,
              decal="serp_kelp")
        if j < 5:
            along(b, "x", 95.6 - r - 0.4, 95.6 + r + 0.4, z - 0.6, z + 0.6, y + yb - 0.4, y + yb, OAK[j % 3])
        for s in (-1.0, 1.0):
            along(b, "x", 95.6 + s * (r + 0.05) - 0.3, 95.6 + s * (r + 0.05) + 0.3, z - 0.5, z + 0.5, y + ya, y + yb, TIMBER)
    b.rig("serp_kelpwind", 95.6, y + 14.0, z, seed=2)


def _works(isle: Isle) -> None:
    """The house over the northern tunnels' stairs: in the west the Scale
    House, all glass and gold, where the little ones are brought on in pots;
    in the east the Kelp Works, boards and steam."""
    b = isle.b
    both = Half(isle)
    x0, x1, z0, z1 = WORKS
    y, t, top = LAND, 0.8, LAND + 9.2
    well = (TURN_X[0] - WALL, TURN_X[1] + WALL, UP_N[1], UP_N[0])
    for k, r in enumerate(carve(WORKS, [well])):
        both.box(r[0], r[1], BED_Y, y, r[2], r[3], (PAVE[1], PAVE[3], PAVE[0])[k % 3], studs=True)
    # a kerb round the open well
    both.box(TURN_X[1], TURN_X[1] + WALL, y, y + 1.6, UP_N[1] + 0.2, -74.0, GOLD[1])
    both.box(TURN_X[0], TURN_X[1], y, y + 1.6, -74.0, -73.2, GOLD[1])
    for s, glassy in ((-1.0, True), (1.0, False)):
        m = Half(isle, (s,))
        frame = GOLD[1] if glassy else OAK_DARK

        def panel(axis: str, at: float, lo: float, hi: float, k: int, ya: float = y, yb: float = top) -> None:
            """A bay of wall: a stone or board foot, scales or slats over it."""
            foot = ya + 2.2
            if yb <= foot:
                foot = ya
            def bx(a: float, c: float, y0: float, y1: float, thick: float, colour: str, **kw) -> None:
                if axis == "z":
                    m.box(at - thick / 2, at + thick / 2, y0, y1, a, c, colour, **kw)
                else:
                    m.box(a, c, y0, y1, at - thick / 2, at + thick / 2, colour, **kw)
            if foot > ya:
                bx(lo, hi, ya, foot, t, ROCK[2] if glassy else OAK[1])
            n = max(1, int(round((hi - lo) / 2.6)))
            for i in range(n):
                a, c = lo + (hi - lo) * i / n, lo + (hi - lo) * (i + 1) / n
                if glassy:
                    for r in range(2):
                        ym = foot + (yb - foot) * r / 2.0
                        bx(a, c, ym, ym + (yb - foot) / 2.0, 0.3, PANES[(i * 2 + r * 3 + k) % len(PANES)], wrap=True,
                           material="glass", alpha=0.6, decal="serp_pane%d" % ((i + r + k) % 3))
                else:
                    bx(a, c, foot, yb, 0.5, OAK[(i + k) % 3], wrap=True, decal="planks")
            bx(lo - 0.02, lo + 0.5, ya, yb, t + 0.1, frame)
            bx(hi - 0.5, hi + 0.02, ya, yb, t + 0.1, frame)
        xm0, xm1, zm0, zm1 = x0 + t / 2, x1 - t / 2, z0 + t / 2, z1 - t / 2
        # west wall whole; south whole; east with a door; north with the stairs' mouth and a door
        for k, (a, c) in enumerate(((z0, z0 + 9.0), (z0 + 9.0, z0 + 18.4), (z0 + 18.4, z1))):
            panel("z", xm0, a, c, k)
        for k, (a, c) in enumerate(((x0 + t, 62.4), (62.4, 68.6), (68.6, x1 - t))):
            panel("x", zm1, a, c, k + 2)
        panel("z", xm1, z0, -82.6, 1)
        panel("z", xm1, -82.6, -76.6, 3)
        panel("z", xm1, -70.2, z1, 4)
        panel("z", xm1, -76.6, -70.2, 5, ya=y + 8.0)
        panel("x", zm0, x0 + t, 57.8, 0)
        panel("x", zm0, 57.8, 66.4, 1, ya=y + 8.0)
        panel("x", zm0, 66.4, 67.8, 2)
        panel("x", zm0, 67.8, 73.0, 3, ya=y + 8.0)
        panel("x", zm0, 73.0, x1 - t, 5)
        # the roof, in steps up to a ridge
        steps = ((x0 - 0.8, x0 + 2.6, 0.0), (x0 + 2.6, x0 + 5.6, 1.5), (x0 + 5.6, x0 + 8.0, 3.0))
        nz = 6
        for i in range(nz):
            za, zb = z0 - 0.8 + (z1 - z0 + 1.6) * i / nz, z0 - 0.8 + (z1 - z0 + 1.6) * (i + 1) / nz
            for j, (xa, xb, dy) in enumerate(steps):
                for a, c in ((xa, xb), (x0 + x1 - xb, x0 + x1 - xa)):
                    kw = {"material": "glass", "alpha": 0.62, "decal": "serp_pane%d" % ((i + j) % 3), "wrap": True} \
                        if glassy else {"decal": "planks", "wrap": True}
                    m.box(a, c, top + dy, top + dy + (0.5 if glassy else 0.7), za, zb,
                          PANES[(i * 3 + j * 2 + int(a)) % len(PANES)] if glassy else (KELP[2], "#5e6a34", "#6e7a3c")[(i + j) % 3],
                          **kw)
            for xa, dy in ((x0 + 2.6, 0.5), (x0 + 5.6, 2.0)):
                for a in (xa, x0 + x1 - xa):
                    m.box(a - 0.2, a + 0.2, top + dy - 0.02, top + dy + 1.0, za, zb, frame)
        m.box(x0 + 8.0, x1 - 8.0, top + 3.0, top + 4.6, z0 - 0.8, z1 + 0.8, frame)
        for za in (z0 + t, (z0 + z1) / 2.0 - 0.3, z1 - t - 0.6):
            m.box(x0 + t, x1 - t, top - 0.5, top, za, za + 0.6, frame)
        # lamps on the tie beams
        for za in ((z0 + z1) / 2.0,):
            m.box(70.6, 71.2, top - 1.1, top - 0.5, za - 0.3, za + 0.3, IRON, material="metal", collide=False)
            m.box(70.5, 71.3, top - 2.0, top - 1.1, za - 0.4, za + 0.4, GLOW if glassy else "#ffcf7a", material="neon",
                  collide=False)
    # ---- west: benches of seedlings, the nursery's rule on the wall
    w = Half(isle, (-1.0,))
    for k, z in enumerate((-68.4, -65.4)):
        w.box(70.4, 73.8, y + 2.2, y + 2.6, z - 1.3, z + 1.3, PLANK)
        for dx in (70.8, 73.0):
            w.box(dx, dx + 0.5, y, y + 2.2, z - 1.0, z - 0.5, OAK_DARK)
            w.box(dx, dx + 0.5, y, y + 2.2, z + 0.5, z + 1.0, OAK_DARK)
        for j in range(3):
            xp = 71.0 + j * 1.2
            w.box(xp - 0.35, xp + 0.35, y + 2.6, y + 3.2, z - 0.35, z + 0.35, "#b8583a")
            w.box(xp - 0.28, xp + 0.28, y + 3.2, y + 4.0 + (j % 2) * 0.3, z - 0.1, z + 0.1, PANES[(j + k * 3) % 7],
                  material="glass", alpha=0.85)
    w.box(60.0, 66.0, y, y + 3.0, -64.6, -62.2, ROCK[2])
    w.box(60.4, 65.6, y + 3.0, y + 3.4, -64.2, -62.6, "#5a4030")
    for j in range(5):
        w.box(60.8 + j * 1.0, 61.4 + j * 1.0, y + 3.4, y + 4.6 + (j % 3) * 0.5, -63.6, -63.3, PANES[(j * 2) % 7],
              material="glass", alpha=0.85)
    somebody(isle, "water", -72.0, y, -72.4, 0.0)
    # ---- east: the vat, bales, the press
    e = Half(isle, (1.0,))
    e.cyl(71.8, -66.0, y, y + 3.2, 4.6, "#7a5232")
    e.cyl(71.8, -66.0, y + 0.8, y + 1.1, 4.8, IRON, material="metal")
    e.cyl(71.8, -66.0, y + 3.2, y + 3.3, 3.9, "#7a9a3a", material="glass", alpha=0.85, collide=False)
    for j, (xb, zb, h) in enumerate(((61.0, -63.6, 2.6), (64.2, -63.6, 2.6), (62.6, -63.6, 5.0))):
        e.box(xb - 1.5, xb + 1.5, y + h - 2.6, y + h - 0.1, zb - 1.3, zb + 1.3, KELP[j], wrap=True, decal="serp_kelp")
    b.rig("serp_steam", 71.8, y + 3.4, -66.0, seed=3)
    somebody(isle, "stir", 71.8, y, -70.4, 0.0)


# ============================== the southern corners: her old skin, and the Saddlery
def _long_halls(isle: Isle) -> None:
    """The road from hump to hump through each southern islet, roofed: in the
    west by the skin she wriggled out of, pale and light as paper, in the
    east by the Saddlery's long shop."""
    b = isle.b
    y = LAND
    c = HUMP_X
    # each bay: which axis it runs along, from where to where, what is open in it
    bays: List[Tuple[str, float, float, str]] = []
    for k in range(7):
        u, w = 58.6 + 27.6 * k / 7.0, 27.6 / 7.0
        bays.append(("x", u, u + w, "in" if 72.0 < u + w / 2.0 < 80.0 else ""))
    for k in range(6):
        u, w = 63.4 + 22.8 * k / 6.0, 22.8 / 6.0
        bays.append(("z", u, u + w, "in" if 63.0 < u + w / 2.0 < 77.0 else ""))
    for s, skin in ((-1.0, True), (1.0, False)):
        def cross(axis: str, a0: float, a1: float, v0: float, v1: float, y0: float, y1: float, k: int, kind: str) -> None:
            """Part of a bay's section, ``v`` measured out from the road's middle
            (towards the inside of the bend is minus)."""
            if skin:
                colour = ("#efe9c8", "#e4dcb4", "#f6f1d8")[k % 3]
                kw = {"material": "glass", "alpha": 0.62 if kind != "rib" else 0.95, "decal": "serp_skin", "wrap": True}
            else:
                colour = {"wall": OAK[k % 3], "roof": ("#a8583a", "#b8643f", "#9a4e34")[k % 3], "rib": OAK_DARK}[kind]
                kw = {"decal": "planks", "wrap": True} if kind == "wall" else {}
            if axis == "x":
                r = (s * a0, s * a1, c + v0, c + v1)
            else:
                r = (s * (c + v0), s * (c + v1), a0, a1)
            xa, xb = sorted(r[:2])
            part = b.box([(xa + xb) / 2.0, (y0 + y1) / 2.0, (r[2] + r[3]) / 2.0], [xb - xa, y1 - y0, r[3] - r[2]], colour,
                         **{q: v for q, v in kw.items() if q != "wrap"})
            if kw.get("wrap"):
                part["dw"] = 1
        for k, (axis, a0, a1, gap) in enumerate(bays):
            f = 0.35 if skin else 0.0
            for sg in (-1.0, 1.0):
                inner = sg < 0
                if inner and gap:
                    cross(axis, a0 + f, a1 - f, sg * 6.9 if sg < 0 else 6.1, sg * 6.1 if sg < 0 else 6.9, y + 8.4, y + 9.4,
                          k, "roof" if not skin else "wall")
                else:
                    va, vb = (-6.9, -6.1) if inner else (6.1, 6.9)
                    if skin:
                        cross(axis, a0 + f, a1 - f, va, vb, y - 0.4, y + 5.0, k, "wall")
                        cross(axis, a0 + f, a1 - f, va + 0.12, vb - 0.12, y + 5.0, y + 9.4, k + 1, "wall")
                    else:
                        cross(axis, a0, a1, va, vb, y - 0.4, y + 3.0, k, "wall")
                        if k % 2:
                            cross(axis, a0, a1, va, vb, y + 7.0, y + 9.4, k + 1, "wall")
                        else:
                            cross(axis, a0, a1, va, vb, y + 3.0, y + 9.4, k + 1, "wall")
                va, vb = (-6.6, -3.4) if inner else (3.4, 6.6)
                cross(axis, a0 + f * 0.6, a1 - f * 0.6, va, vb, y + 9.4, y + 10.2, k, "roof" if not skin else "wall")
                va, vb = (-4.2, -1.4) if inner else (1.4, 4.2)
                cross(axis, a0 + f * 0.6, a1 - f * 0.6, va, vb, y + 10.8, y + 11.6, k + 1, "roof" if not skin else "wall")
                va, vb = (-3.8, -3.4) if inner else (3.4, 3.8)
                cross(axis, a0 + f * 0.6, a1 - f * 0.6, va, vb, y + 10.2, y + 10.8, k, "rib")
            cross(axis, a0 + f * 0.6, a1 - f * 0.6, -1.8, 1.8, y + 11.6, y + 12.4, k + 2, "roof" if not skin else "wall")
            # her ribs of thicker skin (and the shop's posts) between the bays
            for sg in (-1.0, 1.0):
                va, vb = (-7.2, -5.9) if sg < 0 else (5.9, 7.2)
                if not (sg < 0 and gap):
                    cross(axis, a0 - 0.3, a0 + 0.3, va, vb, y - 0.4, y + 9.6, k, "rib")
        # the corner: roofed square, open to both legs
        for k, (xa, xb, za, zb) in enumerate(((86.2, 99.9, 86.2, 90.0), (86.2, 99.9, 90.0, 96.0), (86.2, 99.9, 96.0, 99.9))):
            m = Half(isle, (s,))
            kw = {"material": "glass", "alpha": 0.62, "decal": "serp_skin", "wrap": True} if skin else {}
            m.box(xa, xb, y + 11.4, y + 12.2, za, zb, ("#efe9c8", "#e4dcb4", "#f6f1d8")[k] if skin else "#a8583a", **kw)
        m = Half(isle, (s,))
        kw = {"material": "glass", "alpha": 0.62, "decal": "serp_skin", "wrap": True} if skin else {}
        cols = ("#efe9c8", "#e4dcb4") if skin else (OAK[0], OAK[2])
        for k in range(3):
            a, w = 86.6 + k * 4.2, 4.2 if k < 2 else 4.1
            m.box(a, a + w, y - 0.4, y + 11.4, 99.1, 99.9, cols[k % 2], **kw)
            m.box(99.1, 99.9, y - 0.4, y + 11.4, a, a + w, cols[(k + 1) % 2], **kw)
        for x, z in ((86.3, 99.5), (99.5, 86.3)):
            m.box(x - 0.42, x + 0.42, y - 0.4, y + 11.4, z - 0.55, z + 0.55, BONE[3] if skin else OAK_DARK)
    # ---- the edge round the open stairs
    both = Half(isle)
    for z0, z1 in ((TURN_Z[0] - WALL, TURN_Z[0]), (TURN_Z[1], TURN_Z[1] + WALL)):
        both.box(69.0, UP_S[1], y, y + 1.6, z0, z1, ROCK[2])
    both.box(68.0, 69.0, y, y + 1.6, TURN_Z[0] - WALL, TURN_Z[1] + WALL, ROCK[2])
    # ---- along the outside wall: benches and stacks -- of leather in the shop,
    # of her old scales and rolls of skin in the Slough
    for s, skin in ((-1.0, True), (1.0, False)):
        m = Half(isle, (s,))
        hide = ("#8e4a2c", "#a85c34", "#7a3a24")
        for axis, a, w, h in (("x", 61.4, 6.2, 2.7), ("x", 72.4, 4.4, 3.4), ("x", 81.0, 3.2, 2.2), ("z", 67.6, 6.0, 2.7),
                              ("z", 78.6, 4.0, 3.4)):
            def put(u0: float, u1: float, v0: float, v1: float, y0: float, y1: float, colour: str, **kw) -> None:
                if axis == "x":
                    m.box(u0, u1, y0, y1, v0, v1, colour, **kw)
                else:
                    m.box(v0, v1, y0, y1, u0, u1, colour, **kw)
            v0, v1 = 96.8, 99.0
            if skin:
                put(a, a + w, v0, v1, y - 0.2, y + h * 0.5, BONE[3], wrap=True, decal="serp_skin")
                put(a + 0.4, a + w - 0.5, v0 + 0.2, v1, y + h * 0.5, y + h, "#efe9c8", wrap=True, decal="serp_skin")
                for j in range(int(w / 1.5)):
                    u = a + 0.5 + j * 1.5
                    put(u, u + 0.24, v0 + 0.3, v1 - 0.3, y + h, y + h + 1.1 + 0.3 * (j % 2), PANES[(j * 3 + int(a)) % 7],
                        material="glass", alpha=0.85, wrap=True, decal="serp_pane%d" % (j % 3))
            elif h < 3.0:
                put(a, a + w, v0, v1, y + h - 0.5, y + h, PLANK)
                for u in (a + 0.3, a + w - 0.9):
                    put(u, u + 0.6, v0 + 0.2, v1 - 0.2, y - 0.2, y + h - 0.5, OAK_DARK)
                put(a + 0.8, a + 2.6, v0 + 0.4, v1 - 0.4, y + h, y + h + 0.3, hide[0])
                put(a + w - 1.9, a + w - 1.2, v0 + 0.5, v0 + 1.2, y + h, y + h + 0.9, IRON, material="metal")
            else:
                put(a, a + w, v0, v1, y - 0.2, y + 0.5, OAK_DARK)
                for j in range(3):
                    put(a + 0.3 + j * w / 3.0, a + (j + 1) * w / 3.0, v0 + 0.3, v1 - 0.1, y + 0.5, y + h - 0.4 * j, hide[j])
    # hides hung from the shop's rafters, and stirrups big enough to sleep in
    e = Half(isle, (1.0,))
    for x, z, c2 in ((66.0, 93.4, "#8e4a2c"), (69.4, 92.0, "#c88a52"), (78.6, 93.6, "#7a3a24"), (93.4, 73.0, "#a85c34"),
                     (92.0, 80.0, "#c88a52")):
        e.box(x - 0.1 if z > 86 else x - 1.6, x + 0.1 if z > 86 else x + 1.6, y + 8.0, y + 11.7,
              z - 1.6 if z > 86 else z - 0.1, z + 1.6 if z > 86 else z + 0.1, c2, collide=False)
    for x, z in ((95.6, 96.4),):
        e.box(x - 2.6, x + 2.6, y - 0.2, y + 0.7, z - 1.0, z + 1.0, GOLD[1], material="metal")
        for sg in (-1.0, 1.0):
            e.box(x + sg * 2.2 - 0.45, x + sg * 2.2 + 0.45, y + 0.7, y + 4.4, z - 0.45, z + 0.45, GOLD[0], material="metal")
        e.box(x - 2.2, x + 2.2, y + 4.4, y + 5.4, z - 0.55, z + 0.55, GOLD[2], material="metal")
    w_ = Half(isle, (-1.0,))
    w_.box(93.0, 98.2, y - 0.2, y + 1.5, 95.4, 97.4, BONE[3], wrap=True, decal="serp_skin")
    w_.box(93.6, 97.6, y + 1.5, y + 5.4, 95.8, 97.0, "#efe9c8", material="glass", alpha=0.8, wrap=True, decal="serp_skin")
    for x, z in ((64.0, 93.0), (76.0, 93.0), (93.0, 90.0), (93.0, 71.0)):
        e.box(x - 0.4, x + 0.4, y + 10.9, y + 11.65, z - 0.4, z + 0.4, IRON, material="metal", collide=False)
        e.box(x - 0.5, x + 0.5, y + 9.7, y + 10.9, z - 0.5, z + 0.5, "#ffcf7a", material="neon", collide=False)
    b.rig("serp_skinwind", -c, y + 6.0, c, seed=1)
    somebody(isle, "stitch", 64.4, y, 95.4, 0.0)
    b.rig("serp_baby", 84.4, y, 97.4, yaw=math.pi)
    b.box([84.4, y + 0.9, 97.4], [2.4, 2.2, 2.4], "#ffffff", alpha=0.0)
    _hall_signs(isle)
    _saddle(isle)


def _hall_signs(isle: Isle) -> None:
    """What it says over the ways in."""
    b = isle.b
    y = LAND
    for s, words, board, ink in ((1.0, "SADDLERY  ONE SIZE FITS ONE", "#5a2e1c", "#f6d878"),
                                 (-1.0, "THE SLOUGH  PLEASE DO NOT TRY IT ON", "#e8e0bc", "#5a4a20")):
        b.box([s * HUMP_X, y + 10.8, 63.3], [9.0, 1.7, 0.3], board, r=[0.0, math.pi, 0.0], decal=sign_decal(words, board, ink, 5.3))
        b.box([s * 58.5, y + 10.8, HUMP_Z], [9.0, 1.7, 0.3], board, r=[0.0, -s * math.pi / 2.0, 0.0],
              decal=sign_decal(words, board, ink, 5.3))


def _saddle(isle: Isle) -> None:
    """On the mound over the bend: in the east the saddle, finished and
    waiting for somebody to try it; in the west the face of her old skin,
    just as she left it."""
    b = isle.b
    y = 8.4
    e = Half(isle, (1.0,))
    x, z = 93.0, 104.4
    # the trestle, the girth hanging, the saddle, a stirrup either side
    e.box(x - 5.0, x + 5.0, y - 1.5, y + 3.4, z - 1.7, z + 1.7, OAK[1], wrap=True, decal="planks")
    e.box(x - 5.6, x + 5.6, y + 3.4, y + 4.4, z - 2.3, z + 2.3, "#7a3a24")
    e.box(x - 4.6, x + 4.6, y + 4.4, y + 5.2, z - 2.0, z + 2.0, "#8e4a2c")
    e.box(x - 5.6, x - 3.4, y + 5.2, y + 7.6, z - 1.9, z + 1.9, "#7a3a24")
    e.box(x - 5.9, x - 4.2, y + 7.6, y + 8.6, z - 1.5, z + 1.5, GOLD[1], material="metal")
    e.box(x + 3.8, x + 5.4, y + 5.2, y + 7.2, z - 1.2, z + 1.2, "#7a3a24")
    e.box(x + 4.2, x + 5.0, y + 7.2, y + 9.2, z - 0.6, z + 0.6, GOLD[2], material="metal")
    for sg in (-1.0, 1.0):
        zz = z + sg * 2.55
        e.box(x - 1.2, x + 1.2, y - 0.2, y + 3.6, min(zz - 0.2, zz + 0.2), max(zz - 0.2, zz + 0.2), "#8e4a2c")
    # her face: the brow, the eye holes, the lip, thin as paper
    w = Half(isle, (-1.0,))
    pale = ("#efe9c8", "#e4dcb4", "#f6f1d8")
    kw = {"material": "glass", "alpha": 0.8, "wrap": True, "decal": "serp_skin"}
    w.box(x - 5.0, x + 5.0, y - 1.5, y + 3.4, z - 1.7, z + 1.7, pale[1], **kw)
    w.box(x - 5.6, x + 5.6, y + 3.4, y + 4.4, z - 2.3, z + 2.3, pale[0], **kw)
    w.box(x - 4.6, x + 4.6, y + 4.4, y + 5.2, z - 2.0, z + 2.0, pale[2], **kw)
    w.box(x - 5.6, x - 3.4, y + 5.2, y + 8.6, z - 1.9, z + 1.9, pale[0], **kw)
    w.box(x + 3.8, x + 5.4, y + 5.2, y + 9.2, z - 1.2, z + 1.2, pale[1], **kw)
    for sg in (-1.0, 1.0):
        w.box(x - 3.0, x - 0.6, y + 0.8, y + 2.6, z + sg * 1.78 - 0.1, z + sg * 1.78 + 0.1, "#3a5a50")


# =============================================================== the strands
def _strands(isle: Isle) -> None:
    """The landing islets' lookouts, up on trestles over the road: in the west
    a longship, set up there by the first to land, in the east a whale built
    of driftwood by somebody with a great deal of time."""
    b = isle.b
    d, y = LOOKOUT, LAND
    both = Half(isle)
    # ---- what they share: the trestles, the deck, the stairs up behind
    for x in (86.6, 98.6):
        for z in (-3.6, 3.6):
            both.box(x - 0.7, x + 0.7, y - 1.53, d - 1.6, z - 0.7, z + 0.7, OAK_DARK)
        both.box(x - 0.6, x + 0.6, d - 2.6, d - 1.6, -5.0, 5.0, OAK[1])
    for x in (104.8,):
        for z in (-3.6, 3.6):
            both.box(x - 0.7, x + 0.7, 1.2, d - 1.6, z - 0.7, z + 0.7, OAK_DARK)
        both.box(x - 0.6, x + 0.6, d - 2.6, d - 1.6, -5.0, 5.0, OAK[1])
    both.box(84.0, 107.0, d - 0.6, d, -3.4, 3.4, PLANK, studs=True)
    for sx in (1.0, -1.0):
        flight(b, "x", sx * 108.6, sx * 98.6, 3.8, 8.8, 1.7, d, OAK[2], fill=1.0, rise=1.05)
    both.box(94.0, 98.6, d - 0.7, d, 3.4, 8.8, PLANK, studs=True)
    both.box(94.0, 94.5, d, d + 1.7, 3.4, 8.8, OAK_DARK)
    both.box(94.5, 98.6, d, d + 1.7, 8.3, 8.8, OAK_DARK)
    for x in (94.6, 97.8):
        both.box(x - 0.5, x + 0.5, y - 1.4, d - 0.7, 7.6, 8.6, OAK_DARK)
    # ---- west: the longship's sides, stem and stern, her shields, her mast
    w = Half(isle, (-1.0,))
    for z0, z1, gate in ((-4.2, -3.4, False), (3.4, 4.2, True)):
        for k in range(6):
            a, c = 84.0 + k * 23.0 / 6.0, 84.0 + (k + 1) * 23.0 / 6.0
            for ya, yb, col in ((d - 1.6, d - 0.6, OAK_DARK), (d - 0.6, d + 0.7, OAK[1]), (d + 0.7, d + 1.8, OAK[0])):
                if gate and yb > d - 0.6 and a < 98.6 and c > 94.0:
                    for p, q in ((a, 94.0), (98.6, c)):
                        if q - p > 0.1:
                            w.box(p, q, ya, yb, z0, z1, col)
                    continue
                w.box(a, c, ya, yb, z0, z1, col)
            if not (gate and a < 98.6 and c > 94.0):
                zs = z0 - 0.19 if z0 < 0 else z1 + 0.19
                shield(b, "x", zs, d + 0.7, -(a + 1.9), 2.9, k % 3)
    w.box(84.0, 107.0, d - 2.6 + 1.0, d - 0.6, -3.4, 3.4, OAK_DARK)
    for k, (a, c, half, y0, y1) in enumerate(((81.6, 84.0, 2.8, d - 1.2, d + 2.2), (80.0, 81.6, 1.6, d - 0.6, d + 4.0),
                                              (78.8, 80.4, 0.8, d + 2.4, d + 7.4), (107.0, 109.2, 2.8, d - 1.2, d + 2.4),
                                              (109.2, 110.6, 1.4, d - 0.4, d + 4.6), (110.0, 111.2, 0.7, d + 3.4, d + 8.0))):
        w.box(a, c, y0, y1, -half, half, OAK[k % 3] if half > 1 else OAK[2], **({} if half > 1 else
                                                                               {"wrap": True, "decal": "serp_knot"}))
    w.box(77.2, 80.2, d + 7.4, d + 9.0, -0.9, 0.9, OAK[0])                        # the dragon's head
    w.box(75.2, 77.2, d + 7.5, d + 8.4, -0.65, 0.65, OAK[2])
    w.box(75.4, 77.4, d + 6.9, d + 7.3, -0.5, 0.5, RED)
    w.box(79.8, 80.8, d + 8.4, d + 10.4, -0.4, 0.4, YOLK)
    for zz in (-0.95, 0.95):
        w.box(77.8, 78.4, d + 8.2, d + 8.7, zz - 0.06, zz + 0.06, "#ffd24a", material="neon", collide=False)
    w.box(110.6, 112.4, d + 7.6, d + 8.6, -0.6, 0.6, OAK[0])
    w.cyl(90.6, 0.0, d, d + 17.0, 1.1, TIMBER)
    b.rig("serp_sail", -90.6, d + 15.6, 0.0, kind2="ship", w=13.0, h=9.0)
    # ---- east: the driftwood whale: a head of stacked logs, ribs of branches, flukes
    e = Half(isle, (1.0,))
    logs = ("#c8b89a", "#b8a686", "#d6c8ac", "#a89474")
    for z0, z1, gate in ((-4.2, -3.4, False), (3.4, 4.2, True)):
        for k in range(8):
            a, c = 84.0 + k * 23.0 / 8.0, 84.0 + (k + 1) * 23.0 / 8.0 - 0.3
            hi = d + 1.8 + 0.5 * math.sin(k * 0.9)
            for ya, yb, col in ((d - 1.6, d - 0.6, logs[3]), (d - 0.6, d + 0.6, logs[k % 4]), (d + 0.6, hi, logs[(k + 2) % 4])):
                if gate and yb > d - 0.6 and a < 98.6 and c > 94.0:
                    for p, q in ((a, 94.0), (98.6, c)):
                        if q - p > 0.1:
                            e.box(p, q, ya, yb, z0, z1, col)
                    continue
                e.box(a, c, ya, yb, z0, z1, col)
    e.box(84.0, 107.0, d - 1.6, d - 0.6, -3.4, 3.4, logs[3])
    for k, (a, c, half, y0, y1) in enumerate(((81.6, 84.0, 4.6, d - 1.6, d + 3.4), (79.2, 81.6, 4.2, d - 1.2, d + 3.0),
                                              (77.6, 79.2, 3.2, d - 0.6, d + 2.2), (107.0, 109.2, 2.8, d - 1.2, d + 2.4),
                                              (109.2, 110.6, 1.4, d - 0.4, d + 4.6), (110.0, 111.2, 0.9, d + 3.4, d + 7.0))):
        e.box(a, c, y0, y1, -half, half, logs[k % 4], wrap=True, decal="serp_grain")
    e.box(78.4, 83.6, d - 0.4, d + 0.2, -4.75, 4.75, "#6a5a48")
    for zz in (-1.0, 1.0):
        e.box(82.0, 83.2, d + 1.6, d + 2.6, zz * 4.68 - 0.1, zz * 4.68 + 0.1, "#2a241e")
        e.box(109.6, 112.6, d + 7.0, d + 7.9, min(zz * 0.4, zz * 4.4), max(zz * 0.4, zz * 4.4), logs[1])
        e.box(111.4, 113.4, d + 7.2, d + 8.1, min(zz * 3.4, zz * 6.0), max(zz * 3.4, zz * 6.0), logs[2])
    e.cyl(90.6, 0.0, d, d + 17.0, 1.1, logs[1])
    b.rig("serp_sail", 90.6, d + 15.6, 0.0, kind2="patch", w=13.0, h=9.0)
    b.rig("serp_chimes", 90.6, d + 5.6, 0.0)
    # ---- under them, in the shade
    for x, z, h in ((89.6, -5.8, 2.6), (101.4, -5.6, 2.7), (102.0, -2.4, 2.2)):
        both.box(x - 1.3, x + 1.3, y - 0.6, y + h, z - 1.3, z + 1.3, "#a07a52", decal="planks")


# ============================================================== Fang Pass
# the teeth she has lost: x, z, how tall, how thick, which way it leans
FANGS = ((44.0, -20.4, 15.0, 4.6, (0.25, 0.5)), (51.6, 4.2, 9.0, 3.4, (0.3, -0.4)), (54.6, -19.0, 10.0, 3.8, (-0.4, 0.4)),
         (64.6, -19.8, 17.0, 5.0, (0.3, 0.6)), (71.4, 3.2, 11.0, 3.8, (-0.5, -0.3)), (77.6, -19.4, 12.0, 4.0, (0.5, 0.3)),
         (57.6, -8.8, 6.4, 2.8, (0.0, 0.6)), (50.0, 26.4, 13.0, 4.4, (0.4, -0.5)), (71.0, 27.0, 9.0, 3.6, (-0.4, -0.3)))


def _fangs(isle: Isle) -> None:
    """Teeth as big as trees, standing in the bar where they fell."""
    b = isle.b
    m = Half(isle)
    for j, (x, z, tall, w, (lx, lz)) in enumerate(FANGS):
        n = 7
        y0 = BED_Y
        for k in range(n):
            f0, f1 = k / float(n), (k + 1) / float(n)
            half = w / 2.0 * (1.0 - f0) ** 0.62 + 0.18
            bend = tall * 0.34 * f0 ** 1.9
            ya, yb = y0 + (tall - y0) * f0, y0 + (tall - y0) * f1
            cx, cz = x + lx * bend, z + lz * bend
            m.box(cx - half, cx + half, ya - (0.4 if k else 0.0), yb, cz - half * 0.92, cz + half * 0.92,
                  BONE[2] if k > 3 else BONE[0] if k > 1 else BONE[3])
        for s in (1.0, -1.0):
            for a, (dx, dz, sz) in enumerate(((w * 0.5, 0.3, 1.0), (-w * 0.42, w * 0.3, 0.8), (0.2, -w * 0.5, 0.9))):
                b.box([s * (x + dx), -0.6 + a * 0.35, z + dz], [sz, 1.0, sz], ("#8a8a7a", "#6e8a6a", "#a8a08a")[a])
    # the dentist (west), and the scrimshander (east)
    x, z, tall, w, _ = FANGS[3]
    bed = SEA_TOP + 0.6
    for s in (1.0, -1.0):
        for dx in (-3.4, 3.4):
            b.box([s * (x + dx), (BED_Y + 9.0) / 2.0, z + 4.4], [0.6, 9.0 - BED_Y, 0.6], TIMBER)
        b.box([s * x, 9.2, z + 3.9], [8.0, 0.4, 2.6], PLANK)
        for k in range(7):
            b.box([s * (x + 3.4), bed + k * 1.35, z + 5.0], [2.0, 0.3, 0.4], TIMBER)
        for dx in (2.5, 4.3):
            b.box([s * (x + dx), (BED_Y + 9.0) / 2.0, z + 5.0], [0.24, 9.0 - BED_Y, 0.36], TIMBER)
    somebody(isle, "scrub", -x + 1.4, 9.4, z + 4.2, math.pi, solid=False)
    somebody(isle, "chisel", x - 1.4, 9.4, z + 4.2, math.pi, solid=False)
    b.box([-x - 0.4, 5.6, z + 4.86], [5.4, 2.4, 0.3], WHITE, decal=sign_decal("HALFDAN  DENTIST  BY APPOINTMENT (HERS)", WHITE,
                                                                              "#7a2a1e", 2.25), collide=False)
    b.box([x + 0.4, 5.6, z + 4.86], [5.4, 2.4, 0.3], "#c8a878", decal=sign_decal("SCRIMSHAW  LARGE SIZES", "#c8a878", "#3a2010",
                                                                                2.25), collide=False)


# ============================================================== the Pillow
def _pillow_top(isle: Isle) -> None:
    """Round her head: the kerb of the hole she breathes down, the scaffolds
    up to her nose, what people have left for her -- and on the end of her
    nose somebody's feather, as tall as a mast."""
    b = isle.b
    m = Half(isle)
    one = Half(isle, (1.0,))
    y = PILLOW
    x1, z0, z1 = BLOWHOLE[1], BLOWHOLE[2], BLOWHOLE[3]
    m.box(x1, x1 + 1.2, y, y + 1.0, z0 - 1.2, z1 + 1.2, ROCK[2])
    one.box(-x1, x1, y, y + 1.0, z0 - 1.2, z0, ROCK[0])
    one.box(-x1, x1, y, y + 1.0, z1, z1 + 1.2, ROCK[0])
    for z in (z0 - 1.2, z1):
        m.box(x1, x1 + 1.2, y + 1.0, y + 2.6, z, z + 1.2, ROCK[4], wrap=True, decal="serp_knot")
        m.box(x1 + 0.2, x1 + 1.0, y + 2.6, y + 3.2, z + 0.2, z + 1.0, WARM, material="neon")
    # ---- the scaffolds, one for the toothbrush and one for the barnacles
    for s in (1.0, -1.0):
        xa, xb = sorted((s * 9.8, s * 14.8))
        steps = 8
        for k in range(steps):
            za, zb = 12.0 - 9.6 * k / steps, 12.0 - 9.6 * (k + 1) / steps
            top = y + (21.6 - y) * (k + 1) / steps
            b.box([(xa + xb) / 2.0, top - 0.3, (za + zb) / 2.0], [xb - xa, 0.6, za - zb], (PLANK, "#c09a66")[k % 2],
                  studs=True)
            for xs in (xa + 0.35, xb - 0.35):
                b.box([xs, top - 1.05, (za + zb) / 2.0], [0.5, 0.9, za - zb], "#8a6238")
        b.box([(xa + xb) / 2.0, y + 1.4, 3.4], [xb - xa - 1.6, 4.8, 0.3], "#a87e4e", decal="planks")
    m.box(7.3, 14.8, 21.0, 21.6, -0.8, 2.4, PLANK, studs=True)
    m.box(14.0, 14.8, y - 1.0, 21.0, -0.8, 0.0, OAK_DARK)
    m.box(14.3, 14.8, 21.6, 23.2, -0.8, 2.4, OAK_DARK)
    m.box(9.2, 14.3, 21.6, 23.2, -0.8, -0.4, OAK_DARK)
    for k in range(5):
        z = 11.0 - k * 1.92
        m.box(14.8, 15.2, y - 0.4, y + 3.2 + k * 1.52, z - 0.3, z + 0.3, "#8a6238")
    somebody(isle, "brush", -12.8, 21.6, 0.6, math.pi / 2.0)
    somebody(isle, "scrape", 12.8, 21.6, 0.6, -math.pi / 2.0)
    vx, vz = 23.4, -2.0
    somebody(isle, "snap", vx, floor(b, vx, vz, 30.0), vz, math.pi / 2.0)
    b.box([vx + 0.6, floor(b, vx, vz, 30.0) + 2.6, vz + 3.2], [1.8, 5.2, 2.2], "#ffffff", alpha=0.0)
    # ---- the feather, in a pot of sand between her nostrils
    one.box(-1.1, 1.1, 20.4, 21.5, 5.6, 7.6, "#b8583a")
    one.box(-0.9, 0.9, 21.5, 21.56, 5.8, 7.4, SAND[1], collide=False)
    b.rig("serp_feather", 0.0, 21.5, 6.6)
    b.mark("tickle", 0.0, 20.4, 5.2, r=5.6)
    # where what she sneezes out comes down
    for x, z in ((24.0, 94.0), (21.0, 105.0), (66.0, 81.5), (78.0, 82.0), (28.0, 13.0), (47.0, -11.0), (61.0, -3.0),
                 (88.0, 26.0), (100.0, 16.0), (12.0, 92.0)):
        for s in (1.0, -1.0):
            b.mark("sneezed", s * x, floor(b, s * x, z, 12.0), z)
    # ---- left for her: fish in barrels, shields, a very large bowl of milk
    m.cyl(17.2, -2.0, y - 0.4, y + 1.0, 4.4, "#e8e0cc")
    m.cyl(17.2, -2.0, y + 1.0, y + 1.06, 3.8, "#fbfaf2", collide=False)
    for x, z in ((16.6, -8.0), (18.0, -11.4)):
        m.cyl(x, z, y - 0.4, y + 2.8, 2.6, "#7a5232")
        m.cyl(x, z, y + 0.4, y + 0.7, 2.7, IRON, material="metal", collide=False)
        m.cyl(x, z, y + 2.1, y + 2.4, 2.7, IRON, material="metal", collide=False)
        m.box(x - 0.2, x + 0.2, y + 2.8, y + 4.0, z - 0.7, z + 0.5, "#a8c0c8", collide=False)
        m.box(x + 0.3, x + 0.6, y + 2.8, y + 3.6, z - 0.4, z + 0.6, "#88a8b8", collide=False)
    # ---- the caves' mouths: two carved serpents and what they say
    for s in (1.0, -1.0):
        for z in (STAIR_Z[0] - 1.3, STAIR_Z[1] + 0.1):
            b.box([s * 31.6, 7.6, z + 0.6], [1.6, 14.0, 1.2], ROCK_DARK, decal="serp_knot")["dw"] = 1
        b.box([s * 31.6, 15.3, (STAIR_Z[0] + STAIR_Z[1]) / 2.0], [1.9, 1.6, 10.6], ROCK_DARK, decal="serp_knot")["dw"] = 1
        turn = math.pi / 2.0 * s
        b.box([s * 32.66, 15.3, (STAIR_Z[0] + STAIR_Z[1]) / 2.0], [8.0, 1.3, 0.2], "#2a3a34", r=[0.0, turn, 0.0],
              decal=sign_decal("EGG GROTTO  -  SHH!", "#2a3a34", GLOW, 6.2), collide=False)
        b.box([s * 31.6, 16.5, (STAIR_Z[0] + STAIR_Z[1]) / 2.0], [1.2, 0.8, 4.0], GOLD[1], material="metal")
    # ---- her neck's scales gleam as she breathes; her eyes; her whiskers
    b.rig("serp_eyes", 0.0, 20.5, -9.4, out=11.2, r=2.9)
    b.rig("serp_breath", 0.0, 20.0, 9.0, hole_p=[0.0, y, 14.5])
    b.rig("serp_frill", 0.0, 21.4, -24.6, out=11.4)
    b.rig("serp_whiskers", 0.0, 19.2, 3.0, out=8.4)
    # (all of it from where the rig is: the neck's length, and the top of each slice of it)
    long = NECK_Z[1] - NECK_Z[0]
    b.rig("serp_gleam", 0.0, 0.0, NECK_Z[0], long=long,
          tops=[round(_neck_top(NECK_Z[0] + long * (k + 0.5) / 26.0), 2) for k in range(26)])


# =============================================================== the grotto
EGG_HUES = ("#ffb45a", "#ff8a7a", "#ffd86a", "#8af0c0", "#8ad0ff", "#d8a0ff")
# her eggs: x, height over the floor, z, size (both sides of the middle but for the last few)
EGGS = ((3.9, 1.0, 9.6, 1.0), (5.2, 1.0, 13.0, 1.15), (4.8, 1.0, 17.6, 1.05), (2.2, 1.0, 18.6, 0.8),
        (13.6, 0.5, 11.6, 0.9), (17.4, 0.5, 11.0, 1.05), (17.2, 0.5, 6.6, 0.85), (13.4, 0.5, 7.2, 0.8),
        (20.8, 3.4, 4.0, 0.8), (20.8, 5.8, 8.6, 0.9), (20.8, 3.4, 13.6, 1.0), (20.8, 5.8, 17.6, 0.8),
        (20.6, 1.6, 1.4, 0.7))


def _grotto_dress(isle: Isle) -> None:
    """The Egg Grotto's nests and ledges, its warm spring, its light."""
    b = isle.b
    m = Half(isle)
    one = Half(isle, (1.0,))
    y = CAVE
    # ---- the stairs' parapet
    n = 9
    for k in range(n):
        xa, xb = STAIR_X[0] + 17.0 * k / n, STAIR_X[0] + 17.0 * (k + 1) / n
        top = grotto_stair(xb) + 1.5
        m.box(xa, xb, y, top, STAIR_Z[1], STAIR_Z[1] + 0.7, SMOOTH[k % 2])
        if k % 2:
            m.box(xa + 0.5, xb - 0.5, top, top + 0.35, STAIR_Z[1] + 0.05, STAIR_Z[1] + 0.65, GLOW, material="neon")
    # ---- the largest nest: a step up, a ring of driftwood round it
    one.box(-8.0, 8.0, y, y + 1.0, 7.4, 20.0, "#8a7a5a", studs=True)
    logs = ("#c8b088", "#b89c72", "#d8c29c", "#a88a60")
    ring = [(-7.6, -3.2, 6.9, 8.1), (3.2, 7.6, 6.9, 8.1)]
    for k, (xa, xb, za, zb) in enumerate(ring):
        one.box(xa, xb, y, y + 2.1, za, zb, logs[k])
        one.box(xa + 0.8, xb - 0.6, y + 2.1, y + 2.8, za + 0.2, zb - 0.2, logs[k + 2])
    m.box(7.4, 8.6, y, y + 2.2, 7.6, 11.4, logs[1])
    m.box(7.5, 8.5, y, y + 2.6, 16.6, 20.0, logs[0])
    m.box(7.7, 8.4, y + 2.2, y + 3.0, 8.4, 10.8, logs[2])
    for x, z, a in ((8.6, 9.0, 0.5), (8.4, 18.0, -0.6), (5.0, 7.0, 0.3)):
        for s in (1.0, -1.0):
            b.box([s * x, y + 2.7, z], [4.6, 0.5, 0.5], logs[3], r=[0.0, a * s, 0.25 * s], collide=False)
    # ---- a nest either side, on its own low step, and the ledges of eggs
    m.box(11.6, 19.4, y, y + 0.5, 4.8, 13.4, "#7a6c50", studs=True)
    for xa, xb, za, zb in ((12.0, 18.6, 12.6, 13.6), (18.6, 19.6, 5.2, 13.6), (14.6, 18.6, 4.6, 5.6), (11.2, 12.2, 8.6, 13.0)):
        m.box(xa, xb, y, y + 1.7, za, zb, logs[int(xa) % 4])
    for za, zb, h in ((0.2, 2.8, 1.6), (2.8, 5.4, 3.4), (5.4, 11.4, 5.8), (11.4, 15.8, 3.4), (15.8, 20.0, 5.8)):
        m.box(19.6 if h < 5 else 19.9, 22.0, y, y + h, za, zb, SMOOTH[int(h) % 3])
    for x, z, w in ((14.2, 0.8, 2.6), (9.4, -9.4, 2.0)):
        top = grotto_roof(x, z) + 0.8
        m.box(x - w / 2, x + w / 2, y, top, z - w / 2, z + w / 2, SMOOTH[2])
        m.box(x - w / 2 - 0.6, x + w / 2 + 0.6, y, y + 1.4, z - w / 2 - 0.6, z + w / 2 + 0.6, SMOOTH[0])
        m.box(x - w / 2 - 0.6, x + w / 2 + 0.6, top - 3.4, top - 0.12, z - w / 2 - 0.6, z + w / 2 + 0.6, SMOOTH[1])
        m.box(x - w / 2 - 0.08, x + w / 2 + 0.08, y + 5.0, y + 5.6, z - w / 2 - 0.08, z + w / 2 + 0.08, GLOW, material="neon")
    # rough shoulders along the walls
    for z, d, h in ((-1.6, 1.6, 9.0), (18.6, 1.2, 13.0)):
        m.box(22.0 - d, 22.0, y + 6.0 if z > 0 else y, y + h, z - 1.2, z + 1.4, SMOOTH[1])
    # ---- the warm spring between the feet of the stairs
    one.box(-4.4, 4.4, y, y + 0.9, -13.6, -12.8, ROCK_DARK)
    m.box(4.0, 4.8, y, y + 0.9, -20.0, -13.6, ROCK_DARK)
    one.box(-4.0, 4.0, y + 0.02, y + 0.6, -20.0, -13.6, "#7affe0", material="glass", alpha=0.75, collide=False)
    b.rig("serp_spring", 0.0, y + 0.6, -16.8)
    # ---- what is written on the wall over the nest
    one.box(-8.6, 8.6, -9.4, -5.0, 19.86, 20.0, SMOOTH[1], decal="serp_mother", collide=False)
    b.parts[-1]["r"] = [0.0, round(math.pi, 4), 0.0]
    # ---- scale-light on the walls
    for x, yy, z in ((22.0, -8.6, -1.0), (22.0, -2.6, 9.0), (22.0, -3.4, 17.0)):
        m.box(x - 0.2, x, yy - 1.2, yy + 1.2, z - 0.9, z + 0.9, GLOW, material="neon", collide=False)
    for x, yy, z0, z1 in ((12.0, -5.0, -20.0, -19.8), (18.6, 1.0, -20.0, -19.8), (2.6, -6.6, -20.0, -19.8),
                          (20.4, -8.0, 19.8, 20.0)):
        m.box(x - 0.9, x + 0.9, yy - 1.2, yy + 1.2, z0, z1, GLOW, material="neon", collide=False)
    # ---- the eggs: the rig draws them, this is what a body meets
    eggs = []
    for k, (x, h, z, size) in enumerate(EGGS):
        for s in (1.0, -1.0):
            hue = EGG_HUES[(k * 2 + (s < 0)) % len(EGG_HUES)]
            eggs.append([round(s * x, 2), h, round(z - 8.0, 2), size, hue, k * 2 + int(s > 0)])
            if h < 2.0:
                r = 1.05 * size
                b.box([s * x, y + h + 1.6 * size, z], [2 * r, 3.2 * size, 2 * r], "#ffffff", alpha=0.0)
    b.rig("serp_eggs", 0.0, y, 8.0, eggs=eggs)
    b.rig("serp_hatch", -2.2, y + 1.0, 9.0)
    b.rig("serp_shaft", 0.0, PILLOW, 14.5, low=y + 1.0)
    # an egg somebody has painted, behind the pillar where the hens are not looking
    one.box(-19.6, -18.2, y, y + 0.4, -10.4, -9.0, logs[2])
    b.rig("serp_easter", -18.9, y + 0.4, -9.7)


def _tunnel_dress(isle: Isle) -> None:
    """The tunnels' round shoulders, their light, what lies about in them."""
    b = isle.b
    m = Half(isle)
    e, s_, tx, tz = EAST_DOOR, SOUTH_DOOR, TURN_X, TURN_Z
    top = CAVE_TOP
    runs = (("x", GROTTO_OUT[1], tx[0], e[0], e[1]), ("z", UP_N[0], e[0], tx[0], tx[1]),
            ("z", GROTTO_OUT[3], tz[0], s_[0], s_[1]), ("x", s_[1], UP_S[0], tz[0], tz[1]))
    for axis, a0, a1, v0, v1 in runs:
        def put(a: float, c: float, va: float, vb: float, y0: float, y1: float, colour: str, **kw) -> None:
            if axis == "x":
                m.box(a, c, y0, y1, va, vb, colour, **kw)
            else:
                m.box(va, vb, y0, y1, a, c, colour, **kw)
        put(a0, a1, v0, v0 + 1.1, top - 1.7, top, SMOOTH[1])
        put(a0, a1, v1 - 1.1, v1, top - 1.7, top, SMOOTH[1])
        put(a0, a1, v0, v0 + 0.8, CAVE, CAVE + 0.5, SMOOTH[2])
        put(a0, a1, v1 - 0.8, v1, CAVE, CAVE + 0.5, SMOOTH[2])
        n = max(2, int((a1 - a0) / 8.0))
        for k in range(n):
            u = a0 + (a1 - a0) * (k + 0.5) / n
            # a ring where she has worn a shoulder, and a shed scale glowing in it
            put(u - 0.7, u + 0.7, v0, v0 + 0.35, CAVE + 0.5, top - 1.7, SMOOTH[(k + 1) % 3])
            put(u - 0.7, u + 0.7, v1 - 0.35, v1, CAVE + 0.5, top - 1.7, SMOOTH[(k + 2) % 3])
            va, vb = (v0 + 0.35, v0 + 0.5) if k % 2 else (v1 - 0.5, v1 - 0.35)
            put(u - 0.6, u + 0.6, va, vb, CAVE + 4.6, CAVE + 7.0, GLOW if k % 3 else WARM, material="neon", collide=False)
            put(u - 3.4, u - 1.4, v0 + 2.0, v1 - 2.0, CAVE, CAVE + 0.06, "#4aa890", material="glass", alpha=0.5, collide=False)
    # somebody who sat down to wait for her to move
    y = CAVE
    for sx in (1.0, -1.0):
        x, z = sx * 64.4, -4.4
        for dx, dy, dz, w, h, d, c in ((0.0, 0.9, 0.0, 1.5, 1.8, 0.7, BONE[1]), (0.0, 2.6, 0.0, 1.1, 1.0, 1.0, BONE[2]),
                                       (0.0, 3.2, 0.0, 1.3, 0.4, 1.2, "#8a8e96"), (-0.4, 0.25, -1.3, 0.4, 0.4, 2.2, BONE[0]),
                                       (0.4, 0.25, -1.3, 0.4, 0.4, 2.2, BONE[0])):
            b.box([x + dx, y + dy, z + dz], [w, h, d], c)
        b.box([x, y + 5.8, z + 1.24], [3.6, 1.8, 0.2], "#c8a878", r=[0.0, math.pi, 0.0], collide=False,
              decal=sign_decal("SHE WILL MOVE ANY MINUTE" if sx > 0 else "BACK IN FIVE CENTURIES", "#c8a878", "#3a2010", 2.0))


# =========================================================== rocks and edges
# low rocks in the channels: x, z, width, depth, top (east half)
ROCKS = ((46.0, -45.0, 7.0, 5.0, 0.6), (50.4, -46.6, 3.4, 3.0, 1.9), (73.0, -46.0, 5.0, 4.0, 0.4), (33.0, -68.0, 5.0, 6.0, 0.8),
         (30.4, -71.0, 3.0, 3.0, 2.0), (45.0, 44.0, 6.0, 5.0, 0.5), (48.0, 47.0, 3.4, 3.4, 1.8), (29.0, 56.0, 5.0, 5.0, 0.7),
         (68.0, 47.0, 5.0, 4.4, 0.5), (124.0, -66.0, 9.0, 7.0, 1.0), (128.6, -62.0, 5.0, 5.0, 3.0), (122.0, 70.0, 8.0, 7.0, 0.8),
         (36.0, -122.0, 6.0, 5.0, 1.2), (40.0, 118.0, 6.0, 5.0, 0.8), (126.0, 112.0, 9.0, 8.0, 1.4), (127.0, -112.0, 10.0, 9.0, 1.6))
# stacks at the corners of the sea, where the puffins are: x, z, width, height
STACKS = ((150.0, -112.0, 15.0, 20.0), (138.0, -124.0, 10.0, 12.0), (156.0, -94.0, 9.0, 9.0), (152.0, 112.0, 14.0, 16.0),
          (140.0, 122.0, 9.0, 9.0), (52.0, -127.0, 8.0, 7.0), (56.0, 126.0, 8.0, 6.0))


def _rocks(isle: Isle) -> None:
    b, rng = isle.b, isle.rng
    m = Half(isle)
    for k, (x, z, w, d, top) in enumerate(ROCKS):
        m.box(x - w / 2, x + w / 2, BED_Y, top, z - d / 2, z + d / 2, ROCK_WET[k % 3], studs=True)
        if top > 0.9:
            m.box(x - w / 2 + 0.4, x + w / 2 - 0.4, top, top + 0.35, z - d / 2 + 0.4, z + d / 2 - 0.4, MOSS)
    for k, (x, z, w, h) in enumerate(STACKS):
        y, r = BED_Y, w
        for j in range(4):
            y1 = BED_Y + (h - BED_Y) * (0.34, 0.62, 0.86, 1.0)[j]
            ox, oz = rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6)
            m.box(x + ox - r / 2, x + ox + r / 2, y, y1, z + oz - r / 2, z + oz + r / 2, ROCK[(k + j) % 5])
            y, r = y1, r * 0.82
        m.box(x + ox - r / 1.64, x + ox + r / 1.64, h, h + 0.8, z + oz - r / 1.64, z + oz + r / 1.64, TURF[k % 5], studs=True)
        for j in range(3):
            yy = BED_Y + (h - BED_Y) * (0.44 + 0.17 * j)
            m.box(x - w * 0.62, x + w * 0.62, yy, yy + 0.7, z + w * 0.30, z + w * 0.56, ROCK[(k + j + 2) % 5])



def _edges(isle: Isle) -> None:
    """The outer skerries, all round the edge of the world, and what keeps
    anybody from wading over it; past them the sea stacks on the horizon."""
    b, rng = isle.b, isle.rng
    hx, hz = HALF
    m = b.margin
    for axis, half, long in (("z", hx, hz + m), ("x", hz, hx + m)):
        n = int(2 * long / 11.0)
        for k in range(n):
            a, c = -long + 2 * long * k / n, -long + 2 * long * (k + 1) / n
            for s in (1.0, -1.0):
                h = rng.choice((-2.2, -1.7, -0.6, 0.4, 0.9, 1.8, 2.6, 4.2)) + rng.uniform(0.0, 0.3)
                v0 = half + rng.uniform(4.0, 8.0)
                v1 = half + m - rng.uniform(1.2, 3.0)
                va, vb = sorted((s * v0, s * v1))
                along(b, axis, a + rng.uniform(0.2, 1.6), c - rng.uniform(0.2, 1.6), va, vb, BED_Y, h,
                      ROCK_WET[k % 3] if h < 1.0 else ROCK[k % 5], studs=True)
    for s in (1.0, -1.0):
        b.box([s * (hx + m - 0.45), 18.0, 0.0], [0.8, 48.0, 2 * (hz + m) - 0.2], "#ffffff", alpha=0.0)
        b.box([0.0, 18.0, s * (hz + m - 0.45)], [2 * (hx + m) - 2.0, 48.0, 0.8], "#ffffff", alpha=0.0)
    for k, (x, z, w, h) in enumerate(((-330.0, -250.0, 46.0, 58.0), (-290.0, -300.0, 26.0, 36.0), (360.0, -200.0, 52.0, 44.0),
                                      (300.0, -330.0, 30.0, 70.0), (-380.0, 160.0, 60.0, 40.0), (340.0, 260.0, 44.0, 52.0),
                                      (-240.0, 330.0, 36.0, 34.0), (120.0, 380.0, 50.0, 28.0), (390.0, 60.0, 34.0, 64.0),
                                      (-410.0, -40.0, 40.0, 50.0))):
        y, r = BED_Y, w
        for j in range(4):
            y1 = h * (0.4, 0.7, 0.9, 1.0)[j]
            b.box([x + (j % 2) * 2.0, (y + y1) / 2.0, z], [r, y1 - y, r * 0.8], ROCK[(k + j) % 5], collide=False)
            y, r = y1, r * 0.8
        b.box([x + 2.0, h + 1.0, z], [r * 1.3, 2.0, r * 1.05], TURF[k % 5], collide=False)
        b.box([x + 2.0, SEA_TOP + 0.3, z], [w * 1.12, 0.7, w * 0.92], FOAM, collide=False)


# ============================================================== what grows
def _plants(isle: Isle, fields: Sequence[Tuple[List[Tuple], str, str]]) -> None:
    """Tufts, flowers and heather on the terraces' tops, shells on the sand:
    nothing higher than a hand.  And the palms, which nobody asked for."""
    b, rng = isle.b, isle.rng
    for made, east, west in fields:
        for piece, h, kind in made:
            w, d = piece[1] - piece[0], piece[3] - piece[2]
            if w < 2.2 or d < 2.2:
                continue
            for s, look in ((1.0, east), (-1.0, west)):
                r = turned(piece, s)
                cx, cz = (r[0] + r[1]) / 2.0, (r[2] + r[3]) / 2.0
                roll = rng.random()
                if kind == "turf":
                    if roll < 0.16:
                        c = {"lush": "#2f9a4a", "olive": "#6a8a34", "salt": "#d8dc9a"}.get(look, "#3f9a34")
                        b.box([cx, h + 0.14, cz], [w * 0.6, 0.28, d * 0.5], c, collide=False)
                    elif roll < 0.30:
                        c = HEATHER if look in ("turf", "meadow") and rng.random() < 0.55 else FLOWER
                        for _ in range(3):
                            x, z = cx + rng.uniform(-w, w) * 0.36, cz + rng.uniform(-d, d) * 0.36
                            b.box([x, h + 0.17, z], [0.34, 0.34, 0.34], rng.choice(c), collide=False)
                    elif roll < 0.35:
                        t = rng.uniform(0.9, 1.7)
                        b.box([cx, h + t * 0.3, cz], [t * 1.2, t * 0.6, t], ROCK[int(roll * 97) % 5])
                elif kind == "ledge" and h > -0.6 and roll < 0.14:
                    for _ in range(2):
                        x, z = cx + rng.uniform(-w, w) * 0.34, cz + rng.uniform(-d, d) * 0.34
                        b.box([x, h + 0.1, z], [0.5, 0.2, 0.42], rng.choice(("#f6d8cc", "#f2b8a8", "#ffffff", "#a8d8c8")),
                              collide=False)


PALMS = ((107.4, -24.0, 13.0), (108.0, 25.4, 15.0), (86.4, 23.0, 12.0), (70.6, -106.0, 13.0), (61.6, -104.6, 11.0),
         (102.4, 77.0, 14.0), (62.0, 104.0, 12.0), (22.6, -118.0, 12.0), (24.0, -108.6, 14.0), (22.4, 117.0, 12.0),
         (24.6, 82.6, 13.0), (33.0, 9.0, 11.0), (31.6, -4.6, 13.0), (86.2, -23.4, 11.0))


def _juniper(b: ArenaArea, x: float, y: float, z: float, k: int) -> None:
    """A juniper, bent by the wind: dark, close, solid to the top."""
    tall = 4.2 + (k % 4) * 0.8
    for j in range(4):
        f = j / 4.0
        w = (2.6 - 1.9 * f) * (1.0 + 0.1 * (k % 3))
        b.box([x + f * 0.7, y + tall * (f + 0.125) - 0.2, z + f * 0.3], [w, tall / 4.0 + 0.3, w * 0.94],
              ("#2f7a46", "#38894f", "#276a3c", "#429a5a")[(j + k) % 4])


def _rowan(b: ArenaArea, x: float, y: float, z: float, k: int) -> None:
    """A rowan, its crown in blocks over your head, red with berries."""
    tall = 7.4 + (k % 3) * 0.7
    b.box([x, y + tall / 2.0 - 0.2, z], [0.95, tall + 0.4, 0.95], "#8a7a66")
    for j, (dx, dz, w, h, c) in enumerate(((0.0, 0.0, 6.0, 2.0, "#4f9a3a"), (0.9, 0.7, 4.6, 1.8, "#62ad44"),
                                           (-0.6, -0.5, 3.0, 1.4, "#78bf50"))):
        b.box([x + dx, y + tall + 0.9 + j * 1.55, z + dz], [w, h, w * 0.92], c, collide=False)
    for j in range(7):
        a = j * 0.9 + k
        b.box([x + math.sin(a) * 3.0, y + tall + 0.5 + (j % 3) * 0.7, z + math.cos(a) * 2.76], [0.62, 0.62, 0.62], "#e8402e",
              collide=False)


def _groves(isle: Isle, fields: Sequence[Tuple[List[Tuple], str, str]]) -> None:
    """Junipers, rowans and cushions of thrift on the terraces, clear of the
    roads, of each other and of whatever is buried there."""
    b, rng = isle.b, isle.rng
    taken: List[Tuple[float, float, float]] = [(abs(x), z, 4.6) for x, z, *_ in DIGS + LOOT] + \
        [(x, z, 4.0) for x, z, _ in PALMS] + [(x, z, 3.4) for _a, x, z, *_ in HEDGES] + \
        [(0.0, 91.0, 6.0), (23.4, -2.0, 6.0), (11.4, -94.4, 7.5), (108.4, -9.4, 5.0)]
    roads = ((84.0, 112.0, -19.0, -11.0), (84.0, 112.0, 11.0, 19.0), (87.0, 99.0, -32.0, 32.0), (80.0, 112.0, -8.0, 9.0),
             (88.0, 98.5, -78.0, -60.0), (66.0, 98.0, -78.0, -68.5), (55.0, 76.0, -101.0, -60.0), (55.0, 101.0, 86.0, 101.0),
             (86.0, 101.0, 60.0, 101.0), (55.0, 86.0, 63.0, 77.0), (-27.0, 27.0, -100.0, -86.0), (-14.0, 14.0, -130.0, -86.0),
             (-27.0, 27.0, 86.0, 100.0), (-20.0, 20.0, 99.0, 128.0), (-16.0, 16.0, -28.0, 28.0), (22.0, 38.0, -22.0, -10.5),
             (30.0, 40.0, 5.0, 21.0), (88.0, 103.0, -107.0, -93.0), (28.0, 40.0, -10.0, 3.0))
    n = 0
    for made, _east, _west in fields:
        for piece, h, kind in made:
            w, d = piece[1] - piece[0], piece[3] - piece[2]
            x, z = (piece[0] + piece[1]) / 2.0, (piece[2] + piece[3]) / 2.0
            if kind != "turf" or h < 3.6 or w < 2.8 or d < 2.8 or x < 5.0 or rng.random() > 0.34:
                continue
            if any(r[0] <= x <= r[1] and r[2] <= z <= r[3] for r in roads) or \
                    any(math.hypot(x - tx, z - tz) < r for tx, tz, r in taken):
                continue
            if floor(b, x, z, 40.0) > h + 0.1:
                continue                                  # something stands there already
            what = rng.random()
            taken.append((x, z, 6.4 if what < 0.3 else 4.6))
            n += 1
            for s in (1.0, -1.0):
                if what < 0.3:
                    _rowan(b, s * x, h, z, n)
                elif what < 0.7:
                    _juniper(b, s * x, h, z, n)
                else:
                    for j, (dx, dz, t) in enumerate(((0.0, 0.0, 1.5), (1.2, 0.5, 1.0), (-0.9, 0.9, 1.1))):
                        b.box([s * (x + dx), h + t * 0.4 - 0.1, z + dz], [t * 1.3, t * 0.9, t * 1.2],
                              ("#5aa84a", "#6cba56", "#4c9840")[j])
                        b.box([s * (x + dx), h + t * 0.85 - 0.05, z + dz], [t, 0.22, t * 0.9],
                              ("#ff8ac0", "#f6a0d0", "#ffb0d8")[(j + n) % 3], collide=False)


# ================================================================ the marks
# where X marks the spot, both sides: x, z, the floor it is on is under this, east's name, west's
DIGS = ((95.6, -101.6, 30.0, "the Drying Loft", "the Rose Window"),
        (73.0, 81.8, 30.0, "the Saddlery's yard", "the Slough"),
        (102.8, -24.2, 30.0, "the Driftwood Strand", "the Longship Strand"),
        (61.6, -2.0, 10.0, "Fang Pass", "Fang Pass"),
        (15.4, 9.2, -10.0, "a nest in the Egg Grotto", "a nest in the Egg Grotto"),
        (62.0, -8.4, -10.0, "the Bend, under the sea", "the Bend, under the sea"))
# loose treasure, both sides: x, z, under what height, which kind
LOOT = ((106.0, -10.0, 9.0, "any"), (88.0, 26.0, 9.0, "any"), (102.6, 24.0, 20.0, "bar"), (101.0, 0.0, 30.0, "gem"),
        (92.0, 0.0, 9.0, "any"), (99.0, -72.0, 30.0, "any"), (87.0, -84.0, 30.0, "any"), (71.4, -80.0, 9.0, "any"),
        (62.0, -93.0, 9.0, "any"), (100.6, -99.0, 30.0, "bar"), (72.0, 93.0, 9.0, "any"), (93.0, 78.0, 9.0, "any"),
        (92.0, 94.0, 9.0, "bar"), (72.0, 104.4, 12.0, "any"), (62.0, 80.6, 12.0, "any"), (47.0, -11.0, 6.0, "any"),
        (74.0, -11.6, 6.0, "any"), (30.0, 6.0, 30.0, "any"), (20.0, 18.0, 30.0, "any"), (62.0, -36.0, -10.0, "any"),
        (14.0, 44.0, -10.0, "any"), (40.0, 70.0, -10.0, "bar"), (12.0, -4.6, -10.0, "any"), (24.0, -92.0, 9.0, "any"),
        (5.6, -113.0, 9.0, "any"), (23.0, 92.0, 9.0, "any"), (12.2, 121.8, 12.0, "any"), (6.0, 107.0, 9.0, "any"),
        (6.4, 116.0, 20.0, "bar"))
# and down the middle: on her head, her neck, in the skull, along the backbone
LOOT_MID = ((0.0, -20.6, 60.0, "gem"), (0.0, -8.4, 60.0, "bar"), (0.0, -60.0, 60.0, "any"), (0.0, 34.6, 16.0, "bar"),
            (0.0, 68.0, 60.0, "any"), (0.0, 105.8, 30.0, "bar"), (0.0, -101.0, 9.0, "any"), (0.0, 1.0, -10.0, "bar"))


def _marks(isle: Isle) -> None:
    b = isle.b

    def top(x: float, z: float, below: float = 60.0) -> float:
        return floor(b, x, z, below)

    for x, z, below, east, west in DIGS:
        for s, name in ((1.0, east), (-1.0, west)):
            isle.dig(s * x, top(s * x, z, below), z, name)
    isle.dig(0.0, YARD, -120.2, "the high seat of the Keel Hall")
    isle.dig(0.0, top(0.0, 91.0, 9.0), 91.0, "the nave of ribs")
    isle.dig(0.0, DECK_S, 122.6, "the lighthouse gallery")
    for x, z, below, kind in LOOT:
        for s in (1.0, -1.0):
            isle.loot(s * x, top(s * x, z, below), z, kind)
    for x, z, below, kind in LOOT_MID:
        isle.loot(x, top(x + 0.6, z, below), z, kind)
    for x, z, name in ((0.0, -112.0, "the Keel Hall"), (0.0, -60.0, "her neck"), (0.0, -12.0, "her head"),
                       (0.0, 15.0, "the Egg Grotto"), (0.0, 32.0, "the skull"), (0.0, 66.0, "the backbone"),
                       (0.0, 114.0, "the lighthouse"), (-85.0, -90.0, "the Scale Gardens"), (85.0, -90.0, "the Kelp Terraces"),
                       (-66.0, -75.0, "the Scale House"), (66.0, -75.0, "the Kelp Works"), (-85.0, 88.0, "the Slough"),
                       (85.0, 88.0, "the Saddlery"), (-98.0, 0.0, "the Longship Strand"), (98.0, 0.0, "the Driftwood Strand"),
                       (-61.0, -6.0, "Fang Pass"), (61.0, -6.0, "Fang Pass")):
        b.landmark(x, z, name)


def _life(isle: Isle, humps: Sequence[Dict]) -> None:
    """Everything that moves and belongs to no one place: the rest of her, the
    sea, what lives in it, the weather."""
    b = isle.b
    b.rig("serp_coils", 0.0, 0.0, 0.0, humps=humps)
    b.rig("serp_far", 0.0, SEA_TOP, -270.0)
    b.rig("serp_tail", -124.0, SEA_TOP, -66.0)
    isles = [[s * 98.0, 0.0, 14.0, STRAND_Z, 5.0] for s in (1.0, -1.0)] + \
        [[s * 80.5, t * 85.0, 23.5, 23.0, 3.4] for s in (1.0, -1.0) for t in (1.0, -1.0)] + \
        [[0.0, t * 104.0, 27.0, 24.0, 3.6] for t in (1.0, -1.0)] + [[0.0, 0.0, 38.0, 28.0, 3.6]]
    b.rig("serp_surf", 0.0, SEA_TOP, 0.0, isles=isles)
    for k in (0, 3, 5):
        x, z, w, h = STACKS[k]
        for s in (1.0, -1.0):
            b.rig("serp_puffins", s * x, h + 0.8, z, n=7 if k == 0 else 5, r=w * 0.2, sweep=w + 8.0, dip=h * 0.55)
    for x, z, y, n in ((46.0, -45.0, 0.6, 2), (45.0, 44.0, 0.5, 2), (124.0, -66.0, 1.35, 2), (122.0, 70.0, 0.8, 1), (68.0, 47.0, 0.5, 1)):
        for s in (1.0, -1.0):
            b.rig("serp_seals", s * x, y, z, yaw=s * 0.8 + z * 0.02, n=n)
    b.rig("serp_orcas", 0.0, SEA_TOP, 0.0, r=292.0, seed=0.9)
    b.rig("serp_boat", 0.0, SEA_TOP, -54.0, rx=41.0, rz=9.0)
    for k, (x, z) in enumerate(((62.0, -31.0), (62.0, -46.5), (14.0, 53.4), (42.0, 58.0), (30.0, -45.0))):
        for s in (1.0, -1.0):
            b.rig("serp_fish", s * x, -3.2, z, seed=k * 2 + int(s > 0))
    b.rig("serp_birds", 0.0, 46.0, 112.0, of="gulls", n=7, r=30.0)
    keel = YARD + 9.2 + 10.4 + 1.2
    b.rig("serp_birds", 0.0, keel, -114.0, of="ravens", perch_p=[0.0, keel, -112.0])
    b.rig("serp_sky", 0.0, 0.0, 0.0)
    # pennants, on the poles that are there for them
    for x, z, tall, c in ((22.0, -90.0, 14.0, ["#c8382c", "#f0c040"]), (107.0, -20.6, 13.0, ["#2c6cb4", "#f2ecdc"]),
                          (76.0, -104.0, 13.0, ["#1f9a6a", "#f0c040"]), (24.0, 104.0, 13.0, ["#f2ecdc", "#c8382c"])):
        for s in (1.0, -1.0):
            y = floor(b, s * x, z, 14.0)
            b.box([s * x, y + tall / 2.0 - 0.6, z], [0.7, tall + 1.2, 0.7], OAK_DARK)
            b.box([s * x, y + tall + 0.3, z], [1.0, 0.6, 1.0], GOLD[0], material="metal")
            b.rig("serp_banner", s * x, y + tall - 1.2, z, colours=c)
    # ---- the notice boards by the landings
    for s in (1.0, -1.0):
        x, z = s * 108.4, -9.4
        y = floor(b, x, z, 6.0)
        face = math.pi / 2.0 * s
        for dz in (-3.6, 3.6):
            b.box([x, y + 3.2, z + dz], [0.7, 8.0, 0.7], OAK_DARK)
        b.box([x, y + 6.0, z], [0.5, 1.6, 7.6], "#e8dcb8")
        b.box([x + s * 0.3, y + 6.0, z], [7.4, 1.4, 0.12], "#e8dcb8", r=[0.0, face, 0.0], collide=False,
              decal=sign_decal("DAYS SINCE SHE LAST MOVED", "#e8dcb8", "#5a2a14", 5.3))
        b.box([x, y + 4.2, z], [0.5, 2.0, 7.6], "#1a2a28")
        b.rig("serp_board", x + s * 0.32, y + 4.2, z, yaw=face)


def build(b: ArenaArea) -> None:
    rng = random.Random(0x5E47)
    isle = Isle(b, rng)
    _sea(isle)
    fields = _islets(isle)
    _tunnels(isle)
    _grotto(isle)
    humps = _humps(isle)
    _neck(isle)
    _head(isle)
    _skull(isle)
    _bones(isle)
    _lighthouse(isle)
    _hall(isle)
    _terraces(isle)
    _works(isle)
    _long_halls(isle)
    _strands(isle)
    _fangs(isle)
    _pillow_top(isle)
    _grotto_dress(isle)
    _tunnel_dress(isle)
    _rocks(isle)
    _edges(isle)
    _landings(isle, humps)
    for x, z, tall in PALMS:
        for s in (1.0, -1.0):
            y = floor(b, s * x, z, 30.0)
            if y > 0.0:
                isle.palm(s * x, z, y - 0.3, tall)
    _groves(isle, fields)
    _plants(isle, fields)
    galleon(isle, "red", 0.0)
    galleon(isle, "blue", 0.0)
    _marks(isle)
    _life(isle, humps)
    b.camera(150.0, 60.0, 120.0, 0.0, 4.0, 0.0)
    b.camera(30.0, 30.0, 52.0, 0.0, 18.0, -6.0)
    b.camera(-118.0, 20.0, -30.0, -40.0, 8.0, -20.0)
    b.camera(56.0, 26.0, 86.0, 0.0, 14.0, 40.0)
    b.extra.update({"twist": "coils", "coils_every": [42.0, 56.0], "coils_for": 26.0, "warn": 6.0, "water": SEA_TOP,
                    "humps": humps, "nose": [0.0, 19.0, 9.6], "accent": "#3fe0b4",
                    "twist_line": "The serpent's stirring! Her humps are moving -- get off the ones that shake, or ride "
                                  "one up!"})

