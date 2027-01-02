"""Redwood Giants -- a logging railway through trees so big that the lines
run THROUGH them, on a morning of gold shafts and mist.

Layout (north is -z; the ground climbs from the yards in the west to the
high plateau in the east, and Fern Canyon is cut down through it)::

    z -250  the Long Sleeper, a fallen    the Great Stump   Cathedral Grove       the falls,   GROVE LANDING
            giant and the camp's bunks    (a square dance)  (nave, Wind Organ)    the grotto   (lane b ends)
            THREADNEEDLE YARD (lane a) =O= \\                                  //====trestle====
            Tallow  | the sawmill, the      \\    UPPER       the elk glade   //       Fern     the Landing: the
    z    0  Camp    | mill pond, the twins   ==( OLD HUSH: the crossing )== == == == ==Canyon==  fire lookout, the
                    | and the High Dive     //  is INSIDE the tree           \\                 spar tree, Bert's Tree
            CINDER NAN YARD (lane b)  =O=  //     STOREY                      \\====trestle====
    z +250  Bigfoot's Bath   the flume     the Burl Garden   the Axe Yard        the beavers    SKYLINE (lane a ends)

    under it all: the Root Caverns, from the pond's shore below Old Hush to
    the canyon's floor, with stairs up into the hall, gullies up to the
    meadow and the garden and mushrooms to climb up into the glade; high
    above it (y 58): the double stair round the inside of Old Hush, the
    treetop street called Upper Storey, and the long rope bridge over the
    canyon to the fire lookout.

(=O= is a tree the line runs through: Threadneedle on lane a, Cinder Nan on
lane b.)

The twist (``timber``, app/game/worlds/area_rules/rail_rivals/redwood.py):
three marked trees stand beside each line with a crosscut saw in the notch.
Whoever does not own the line saws one through and it comes down across the
rails; the line's own company bucks it up, or knocks the wedge out first and
sends it down the other way, into its bed of ferns.

**How the giants are made.**  Only square things collide, so a trunk is
cut out of square cells (:func:`_disc`) and pushed up in layers
(:func:`_extrude`) -- which is also how a doorway, a room or a tunnel gets
into one -- and its bark is a rib on every face of the cut (:func:`_ribs`),
in cinnamon shades, each its own depth and height.  The ground is cut the
same way (:class:`Forest`): a cell of it can have a hollow in it, with a
floor and a roof of its own, which is what the Root Caverns are.
"""
from __future__ import annotations

import math
import random
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Set, Tuple

from ..kit import (WARM, WOOD, WOOD_DARK, WOOD_LIGHT, ArenaArea, building, flight, gable, ground, lantern, rect,
                   room_walls, sign_decal, slab, wall_sign)
from . import common, rails
from .land import Land, densify, world_lane
from .newlines import blocked_by, lay_piece, levers_at, scatter, smooth, start_yard, terminus
from .rails import fillet, mirror

HALF = (400.0, 250.0)
SKY = {"top": "#4f9ae0", "horizon": "#dff0e4", "sun": [0.46, 0.74, 0.30], "clouds": 0.5, "tint": "#fff0c8"}
AMBIENT = "#c49a6c"
GROUND = "#4f9e3e"
FOG = 900.0

Cell = Tuple[int, int]
Rect = Tuple[float, float, float, float]
Point = Tuple[float, float]

# --------------------------------------------------------------- palette
MOSS = "#4fae42"
MOSS_LIGHT = "#6fcb52"
MOSS_DARK = "#3b8f3c"
SUNLIT = "#b4dc52"
DUFF = "#a5623a"            # last year's needles
DUFF_LIGHT = "#bd7646"
TRAIL = "#d9a862"           # bark chip and sawdust
CLAY = "#c0703e"
GRAVEL_BAR = "#a9bab4"
BARK = ("#b5552f", "#c8683a", "#9e4926", "#d67a47")
BARK_DEEP = "#73351e"       # the furrows
CHAR = ("#40291f", "#4d3022", "#33211a", "#5c3826")
CHAR_DEEP = "#241611"
HEART = "#d98a4a"           # heartwood
SAP = "#efc98a"             # sapwood
RING = "#c67c40"
LEAF = ("#2f8a43", "#3da24c", "#27753c", "#4db556")
FERN = ("#3fae3a", "#56c244", "#2f9638", "#74d052")
SULPHUR = "#ffb02e"         # chicken of the woods
SULPHUR_LIP = "#ffe28a"
FUNGUS = "#ff7a3a"
PINK = "#ff6fae"
CREAM = "#f4ead2"
INK = "#2c1d14"
PARK = "#5b3320"            # the brown of a park board, its routed yellow
ROUTED = "#ffd75a"
RED = "#c8362a"
BLUE = "#2f6aa8"
MUSTARD = "#e8b03a"
TEAL = "#2a8f8a"
IRON = "#5a5f66"
IRON_DARK = "#3a3e44"
RUST = "#a4562c"
BRASS = "#d8a83a"
WATER = "#2fb0c4"
FOAM = "#e8fbff"
GLOW = "#6ffff0"
GLOW_GREEN = "#a8ff7a"
AMBER = "#ffa61e"
PLANK = "#b98450"
PLANK_DARK = "#976536"
TIMBER = "#7d5230"
ROPE = "#e6cf9c"
CANVAS = "#f2e6c8"

# ----------------------------------------------------------------- lanes
WAY = [(-372.0, -150.0), (-200.0, -150.0), (-160.0, -92.0), (-108.0, -84.0), (-72.0, -45.0), (72.0, 45.0),
       (126.0, 96.0), (198.0, 96.0), (262.0, 150.0), (372.0, 150.0)]
START_Y = 8.0
HALL_Y = 24.0
END_Y = 38.0
PROFILE_X = [(-400.0, START_Y), (-215.0, START_Y), (-160.0, 12.0), (-108.0, 17.0), (-80.0, 21.0), (-60.0, HALL_Y),
             (60.0, HALL_Y), (100.0, 29.5), (126.0, 33.0), (160.0, 36.0), (188.0, END_Y), (400.0, END_Y)]


def _profile(x: float) -> float:
    for (x0, y0), (x1, y1) in zip(PROFILE_X, PROFILE_X[1:]):
        if x <= x1:
            k = 0.0 if x1 <= x0 else max(0.0, (x - x0) / (x1 - x0))
            return y0 + (y1 - y0) * k
    return PROFILE_X[-1][1]


LANE_A = [(round(x, 4), round(z, 4)) for x, z in densify(fillet(WAY, radius=46.0, step=4.0), 6.0)]
YS = [round(_profile(x), 3) for x, _z in LANE_A]
LANE_B = mirror(LANE_A)
LANES = (LANE_A, LANE_B)
LANE_OF = {"a": LANE_A, "b": LANE_B}
TOTAL = rails.length(LANE_A)

# ------------------------------------------------------------ the places
HUSH_R = 62.0                   # Old Hush: how far out its trunk stands at the foot
HUSH_IN = 44.0                  # and the hall inside it
STOREY_Y = 58.0                 # the high gallery's floor, and the treetop street's
CAVE_Y = 6.0                    # the Root Caverns' floor
KEYHOLES = {"a": (-262.0, -150.0), "b": (-262.0, 150.0)}
KEYHOLE_R = 30.0
POND = (-222.0, 0.0, 62.0, 46.0)        # the mill pond: centre, half sizes
POND_FLOOR = 4.0
POND_TOP = 6.4
CANYON_X = 232.0
FALLS_Z = -222.0                # the lip of the falls; the grotto is behind it
GROTTO = (218.0, 258.0, -246.0, FALLS_Z)
SLEEPER = (-330.0, -118.0, -212.0)      # the fallen giant: from, to, and its middle line
SLEEPER_Y = 13.0
SLEEPER_TOP = 40.0
STUMP = (0.0, -184.0, 30.0)
STUMP_Y = 26.0
STUMP_TOP = 32.0
GLADE = (150.0, 0.0)            # the giant the long bridge rests on
CAVE_POOL = (-29.0, -28.0, 16.0, 10.5)  # the Root Caverns' pool: middle, half sizes
SINK = (106.0, 0.0, 13.0)       # where the mushroom hall's roof fell in
TWINS = (-112.0, 27.0)          # x, and how far either side of z 0
HUB_Z = 112.0                   # the treetop street, north and south of Old Hush
CATWALK_X = -223.83              # over lane a, from the Long Sleeper's back
FLUME_X = -206.0                # over lane b, from the south ridge to the pond
MILL = (-334.0, -290.0, -26.0, 26.0)
LOOKOUT = (300.0, 0.0)
GROVE = (106.0, 186.0, -212.0, -172.0)
GROVE_Y = 40.0
AXES = (104.0, 176.0, 166.0, 216.0)
AXES_Y = 38.0
GARDEN = (-58.0, 58.0, 142.0, 222.0)
GARDEN_Y = 24.0
BATH = (-364.0, 214.0)
BATH_Y = 11.0
LANDING_Y = 40.0

DEPOTS = (("a", 0.25, 1.0, "PONDSIDE", 1, RED), ("a", 0.385, 1.0, "HUSH HALT", 2, TEAL),
          ("a", 0.655, -1.0, "HIGH TRESTLE", 3, MUSTARD),
          ("b", 0.25, -1.0, "SAWDUST SIDING", 1, BLUE), ("b", 0.385, -1.0, "QUIET HALT", 2, TEAL),
          ("b", 0.655, 1.0, "GROVE HALT", 3, MUSTARD))
COAL = ((-222.0, -112.0), (-222.0, 112.0), (126.0, -58.0), (126.0, 58.0))
LEVER_SPOTS = {"a": ((0.285, -1.0), (0.612, 1.0)), "b": ((0.285, 1.0), (0.612, -1.0))}

# the marked trees: (lane, x, which side of the line the tree stands (its
# z beside the line's), its name) -- it falls straight across the line along
# z, or straight back into its bed of ferns
MARK_OFF = 14.0
MARK_LEN = 46.0
MARK_W = 7.0                    # the felled trunk, lying: a step up either side, a step more on top
PI2 = math.pi / 2.0
MARKS = (("a", -134.0, -1.0, "Pondside"), ("a", 160.0, -1.0, "the High Trestle"), ("a", 294.0, -1.0, "Skyline"),
         ("b", -134.0, 1.0, "Sawdust Siding"), ("b", 160.0, 1.0, "Grove Halt"), ("b", 294.0, 1.0, "Grove Landing"))

# the giants standing about: x, z, how far out the trunk stands at the foot
GIANTS = ((-376.0, -224.0, 13.0), (-184.0, -170.0, 10.0), (-104.0, -130.0, 17.0), (-236.0, -84.0, 15.0),
          (-296.0, -66.0, 15.0), (-296.0, 66.0, 15.0), (-236.0, 84.0, 15.0), (-104.0, 130.0, 17.0),
          (-82.0, -178.0, 16.0), (82.0, -146.0, 14.0), (-58.0, -232.0, 14.0), (58.0, -232.0, 14.0),
          (-42.0, -112.0, 12.0), (42.0, -112.0, 12.0), (-42.0, 112.0, 12.0), (42.0, 112.0, 12.0),
          (-84.0, 178.0, 16.0), (82.0, 146.0, 14.0), (-62.0, 236.0, 12.0), (62.0, 236.0, 12.0),
          (-332.0, 238.0, 12.0), (-322.0, 200.0, 9.0), (-262.0, 218.0, 13.0), (-236.0, 238.0, 10.0),
          (192.0, 178.0, 12.0), (192.0, -160.0, 11.0), (322.0, -100.0, 13.0), (322.0, 100.0, 13.0),
          (368.0, 98.0, 14.0), (368.0, -100.0, 14.0), (284.0, 218.0, 15.0), (284.0, -218.0, 15.0),
          (386.0, 230.0, 12.0), (386.0, -230.0, 12.0), (-386.0, 0.0, 12.0),
          (TWINS[0], -TWINS[1], 11.0), (TWINS[0], TWINS[1], 11.0), (GLADE[0], GLADE[1], 12.0))

# the bark-chip trails between the places
TRAILS = (((-318.0, -132.0), (-318.0, -100.0), (-344.0, -40.0), (-344.0, 40.0), (-318.0, 100.0), (-318.0, 132.0)),
          ((-344.0, 0.0), (-334.0, 0.0)),
          ((-300.0, -178.0), (-262.0, -192.0)), ((-196.0, -190.0), (-196.0, -168.0), (-206.0, -154.0)),
          ((-150.0, -8.0), (-150.0, -70.0), (-140.0, -84.0)), ((-150.0, 8.0), (-150.0, 70.0), (-140.0, 84.0)),
          ((-110.0, -206.0), (-60.0, -200.0), (-34.0, -190.0)), ((-60.0, -80.0), (-20.0, -130.0), (0.0, -146.0)),
          ((60.0, -80.0), (20.0, -130.0)), ((34.0, -186.0), (76.0, -192.0), (100.0, -192.0)),
          ((-60.0, 80.0), (-20.0, 130.0), (0.0, 142.0)), ((60.0, 80.0), (20.0, 130.0)),
          ((-100.0, 206.0), (-50.0, 196.0)), ((58.0, 190.0), (100.0, 190.0)),
          ((128.0, 96.0), (138.0, 130.0), (138.0, 160.0)), ((128.0, -96.0), (138.0, -130.0), (138.0, -168.0)),
          ((72.0, 0.0), (90.0, 18.0), (126.0, 18.0), (150.0, 26.0), (190.0, 60.0), (190.0, 86.0)),
          ((72.0, 0.0), (90.0, -18.0), (126.0, -18.0), (150.0, -26.0), (190.0, -60.0), (190.0, -86.0)),
          ((274.0, 88.0), (286.0, 40.0), (286.0, -40.0), (274.0, -88.0)),
          ((310.0, 0.0), (330.0, 0.0), (344.0, 40.0), (344.0, 112.0), (330.0, 138.0)),
          ((330.0, 0.0), (344.0, -40.0), (344.0, -112.0), (330.0, -138.0)), ((344.0, 0.0), (372.0, 0.0)),
          ((-330.0, 176.0), (-348.0, 192.0)), ((-262.0, 188.0), (-300.0, 190.0), (-340.0, 196.0)))

# the trees with brackets to climb or a deck to walk on: nothing else grows on those
CLIMBED = ((-42.0, -112.0), (42.0, -112.0), (-42.0, 112.0), (42.0, 112.0), (TWINS[0], -TWINS[1]), (TWINS[0], TWINS[1]), GLADE,
           (-236.0, -84.0))

KEEP: list = []
BASES: dict = {}
PADS: dict = {}
TREES: dict = {}


# ================================================================ cutting
def _keep(area: Rect) -> None:
    KEEP.append(area)


def _disc(r: float, c: float, odd: bool = False, wobble: Optional[Callable[[float], float]] = None,
          inner: float = -1.0) -> Set[Cell]:
    """The cells of a grid ``c`` wide whose middles lie within ``r`` of the
    middle (``wobble(angle)`` more or less of it, and no nearer than
    ``inner``).  ``odd``: a cell stands on the middle, not a corner."""
    n = int(r / c) + 4
    out = set()
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            x, z = _mid(i, j, c, odd)
            d = math.hypot(x, z)
            if d <= inner:
                continue
            if d <= r + (wobble(math.atan2(z, x)) if wobble else 0.0):
                out.add((i, j))
    return out


def _mid(i: int, j: int, c: float, odd: bool = False) -> Tuple[float, float]:
    return (i * c, j * c) if odd else ((i + 0.5) * c, (j + 0.5) * c)


def _merge(cells: Iterable[Cell]) -> List[Tuple[int, int, int, int]]:
    """Cells as as few rectangles (i0, i1, j0, j1, all inclusive) as a
    sweep along the rows, or one down the columns, finds."""
    cells = set(cells)
    rows = _sweep(cells)
    if len(rows) < 3:
        return rows
    turned = [(i0, i1, j0, j1) for j0, j1, i0, i1 in _sweep({(j, i) for i, j in cells})]
    return rows if len(rows) <= len(turned) else turned


def _sweep(left: Set[Cell]) -> List[Tuple[int, int, int, int]]:
    out = []
    left = set(left)
    for i, j in sorted(left, key=lambda c: (c[1], c[0])):
        if (i, j) not in left:
            continue
        i1 = i
        while (i1 + 1, j) in left:
            i1 += 1
        j1 = j
        while all((k, j1 + 1) in left for k in range(i, i1 + 1)):
            j1 += 1
        for jj in range(j, j1 + 1):
            for ii in range(i, i1 + 1):
                left.discard((ii, jj))
        out.append((i, i1, j, j1))
    return out


def _extent(cells: Iterable[Cell], c: float) -> float:
    """How far a cut-out reaches out along its middle line."""
    return max((i + 1) * c for i, j in cells if j == 0)


def _skin(part: Dict[str, Any], decal: str) -> Dict[str, Any]:
    """A painted pattern (static/js/worlds/rail_rivals/redwood.js) printed
    all over a part instead of on its front."""
    part["dec"] = decal
    part["dw"] = 1
    return part


def _extrude(b: ArenaArea, x: float, z: float, c: float, cells: Iterable[Cell], y0: float, y1: float, colour: str,
             odd: bool = False, skin: str = "", **kw) -> None:
    """Push a cut-out of cells up from ``y0`` to ``y1``."""
    off = 0.5 if odd else 0.0
    if y1 - y0 < 1e-6:
        return
    for i0, i1, j0, j1 in _merge(cells):
        xa, xb = x + (i0 - off) * c, x + (i1 + 1 - off) * c
        za, zb = z + (j0 - off) * c, z + (j1 + 1 - off) * c
        part = b.box([(xa + xb) / 2.0, (y0 + y1) / 2.0, (za + zb) / 2.0], [xb - xa, y1 - y0, zb - za], colour, **kw)
        if skin:
            _skin(part, skin)


def _ribs(b: ArenaArea, x: float, z: float, c: float, cells: Set[Cell], span: Callable[[float, float, float], Optional[
          Tuple[float, float]]], tones: Sequence[str], rng: random.Random, depth: Tuple[float, float] = (0.4, 1.4),
          odd: bool = False, inward: bool = False, width: float = 0.86, skin: str = "rw_bark") -> None:
    """Bark: a rib on every open face of a cut-out (its outside ones, or
    with ``inward`` those round a hollow).  ``span(px, pz, angle)`` says
    how low and high the one there runs, None for none."""
    for i, j in sorted(cells):
        px, pz = _mid(i, j, c, odd)
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (i + dx, j + dz) in cells or (dx * px + dz * pz > 0) == inward:
                continue
            ys = span(px + dx * c / 2.0, pz + dz * c / 2.0, math.atan2(-pz, px))
            if ys is None or ys[1] - ys[0] < 0.5:
                continue
            t = rng.uniform(*depth)
            w = c * width * rng.uniform(0.86, 1.0)
            cx = x + px + dx * (c / 2.0 + t / 2.0 - 0.05)
            cz = z + pz + dz * (c / 2.0 + t / 2.0 - 0.05)
            size = [t + 0.1, ys[1] - ys[0], w] if dx else [w, ys[1] - ys[0], t + 0.1]
            part = b.box([cx, (ys[0] + ys[1]) / 2.0, cz], size, tones[rng.randrange(len(tones))])
            if skin:
                _skin(part, skin)


def _edges(cells: Set[Cell]) -> List[Tuple[str, int, int, int, int]]:
    """The straight runs of a cut-out's outside edge: ("x", j, i0, i1, out)
    runs along x between cell columns i0..i1 on the line z = j (in cells),
    ``out`` the side the open air is on; ("z", i, j0, j1, out) likewise."""
    out = []
    for axis, (da, db) in (("x", (1, 0)), ("z", (0, 1))):
        for side in (-1, 1):
            step = (0, side) if axis == "x" else (side, 0)
            faces = {}
            for i, j in cells:
                if (i + step[0], j + step[1]) in cells:
                    continue
                line = (j if axis == "x" else i) + (1 if side > 0 else 0)
                faces.setdefault(line, []).append(i if axis == "x" else j)
            for line, at in sorted(faces.items()):
                at.sort()
                start = last = at[0]
                for v in at[1:] + [None]:
                    if v is not None and v == last + 1:
                        last = v
                        continue
                    out.append((axis, line, start, last, side))
                    start = last = v
    return out


def _railing(b: ArenaArea, x: float, z: float, c: float, cells: Set[Cell], y: float,
             gap: Callable[[float, float], bool] = lambda px, pz: False, colour: str = TIMBER, odd: bool = False) -> None:
    """A post at every corner of a deck's edge and a rope from one to the
    next, left open wherever ``gap(x, z)`` says something joins on."""
    off = 0.5 if odd else 0.0
    posts = set()
    for axis, line, a0, a1, side in _edges(cells):
        run: List[int] = []
        spans = []
        for a in range(a0, a1 + 1):
            u, v = (a + 0.5 - off) * c, (line - off) * c - side * 0.35
            px, pz = (x + u, z + v) if axis == "x" else (x + v, z + u)
            if gap(px, pz):
                if run:
                    spans.append((run[0], run[-1]))
                run = []
            else:
                run.append(a)
        if run:
            spans.append((run[0], run[-1]))
        for s0, s1 in spans:
            u0, u1 = (s0 - off) * c + 0.35, (s1 + 1 - off) * c - 0.35
            v = (line - off) * c - side * 0.35
            mid, ln = (u0 + u1) / 2.0, u1 - u0
            if axis == "x":
                b.box([x + mid, y + 3.0, z + v], [ln - 0.6, 0.3, 0.24], ROPE)
                ends = ((x + u0, z + v), (x + u1, z + v))
            else:
                b.box([x + v, y + 3.0, z + mid], [0.24, 0.3, ln - 0.6], ROPE)
                ends = ((x + v, z + u0), (x + v, z + u1))
            for p in ends:
                key = (round(p[0], 1), round(p[1], 1))
                if any(abs(key[0] - q[0]) < 1.0 and abs(key[1] - q[1]) < 1.0 for q in posts):
                    continue
                posts.add(key)
                b.box([p[0], y + 1.75, p[1]], [0.6, 3.5, 0.6], colour)


# ============================================================ small joinery
def _shade(hexed: str, k: float) -> str:
    n = int(hexed[1:], 16)
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(round(v * k)))) for v in ((n >> 16) & 255, (n >> 8) & 255, n & 255))


def _beam(b: ArenaArea, p: Sequence[float], q: Sequence[float], w: float, colour: str, h: float = 0.0, **kw) -> None:
    """A timber (or a rope, a cable, a frond) from one point to another."""
    dx, dy, dz = q[0] - p[0], q[1] - p[1], q[2] - p[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    if ln < 0.05:
        return
    kw.setdefault("collide", False)
    b.box([(p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0, (p[2] + q[2]) / 2.0], [w, h or w, ln], colour,
          r=[-math.asin(dy / ln), math.atan2(dx, dz) + 0.0004, 0.0004], **kw)


def _rope(b: ArenaArea, p: Sequence[float], q: Sequence[float], w: float = 0.22, colour: str = ROPE) -> None:
    _beam(b, p, q, w, colour)


def _turn(facing: str) -> float:
    return {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}[facing]


def _board(b: ArenaArea, x: float, y: float, z: float, w: float, h: float, text: str, facing: str, bg: str = PARK,
           fg: str = ROUTED, t: float = 0.5, collide: bool = True) -> None:
    """A board with its words cut into it, facing ``facing``, its back on
    the plane through (x, z)."""
    out = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}[facing]
    b.box([x + out[0] * t / 2.0, y, z + out[1] * t / 2.0], [w, h, t], bg, r=[0.0, _turn(facing), 0.0],
          decal=sign_decal(text, bg, fg, w / h), collide=collide)


def _park_sign(b: ArenaArea, x: float, y: float, z: float, text: str, facing: str, w: float = 9.0, h: float = 2.8,
               up: float = 3.4, both: str = "") -> None:
    """A park board on two posts: brown, its yellow words routed in.
    ``both``: what the back of it says."""
    along = facing in ("z+", "z-")
    for s in (-1.0, 1.0):
        o = s * (w / 2.0 - 0.7)
        b.box([x + (o if along else 0.0), y + (up + h + 0.5) / 2.0 - 0.4, z + (0.0 if along else o)],
              [0.8, up + h + 1.3, 0.8], _shade(PARK, 0.8))
    front = {"z+": (0.0, 0.4), "z-": (0.0, -0.4), "x+": (0.4, 0.0), "x-": (-0.4, 0.0)}[facing]
    _board(b, x + front[0], y + up + h / 2.0, z + front[1], w, h, text, facing)
    if both:
        back = {"z+": "z-", "z-": "z+", "x+": "x-", "x-": "x+"}[facing]
        _board(b, x - front[0], y + up + h / 2.0, z - front[1], w, h, both, back)


def _box(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, colour: str, skin: str = "",
         **kw) -> Dict[str, Any]:
    """A box by its six sides."""
    part = b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0], [abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)],
                 colour, **kw)
    return _skin(part, skin) if skin else part


def _walk(b: ArenaArea, axis: str, a0: float, a1: float, at: float, y: float, width: float = 8.0, sag: float = 0.0,
          posts: bool = True, tones: Sequence[str] = (PLANK, "#c4915c", PLANK_DARK)) -> None:
    """A rope walk from ``a0`` to ``a1`` along ``axis``: planks hanging in a
    shallow curve, a post and two ropes either side.  Every bit of it is
    square to the world, so what you see is what holds you up."""
    lo, hi = min(a0, a1), max(a0, a1)
    n = max(2, int(round((hi - lo) / 3.8)))
    run = (hi - lo) / n
    half = width / 2.0
    rise = []

    def put(u: float, v: float, yy: float, du: float, dv: float, h: float, colour: str, **kw) -> None:
        if axis == "x":
            b.box([u, yy, at + v], [du, h, dv], colour, **kw)
        else:
            b.box([at + v, yy, u], [dv, h, du], colour, **kw)
    for k in range(n):
        u = lo + (k + 0.5) * run
        top = y - sag * math.sin(math.pi * (k + 0.5) / n) - (0.05 if k % 2 else 0.0)
        rise.append(top)
        put(u, 0.0, top - 0.35, run - 0.12, width, 0.7, tones[k % 3])
    if not posts:
        return
    for s in (-1.0, 1.0):
        # the cables the planks hang on, under their ends
        for k in range(0, n, 2):
            last = min(n - 1, k + 1)
            u0, u1 = lo + k * run, lo + (last + 1) * run
            top = min(rise[k:last + 1])
            v = s * (half - 0.35)
            put(u0 + 0.35, v, rise[k] + 1.75, 0.6, 0.6, 3.5, TIMBER)
            put((u0 + u1) / 2.0 + 0.35, v, top + 3.1, u1 - u0 - 0.7, 0.24, 0.3, ROPE)
            put((u0 + u1) / 2.0 + 0.35, v, top + 1.6, u1 - u0 - 0.7, 0.2, 0.24, ROPE)


def _hang_stair(b: ArenaArea, axis: str, a0: float, a1: float, at: float, y0: float, y1: float, width: float = 8.0
                ) -> None:
    """Treads strung on two ropes from (a0, y0) to (a1, y1): open steps, a
    rope either side of them."""
    n = max(2, int(math.ceil(abs(y1 - y0) / 1.55)))
    run, dy = (a1 - a0) / n, (y1 - y0) / n
    half = width / 2.0

    def put(u, v, yy, du, dv, h, colour, **kw):
        if axis == "x":
            b.box([u, yy, at + v], [abs(du), h, dv], colour, **kw)
        else:
            b.box([at + v, yy, u], [dv, h, abs(du)], colour, **kw)
    for k in range(n):
        u, y = a0 + (k + 0.5) * run, y0 + dy * (k + 1)
        over = 0.0 if k == n - 1 else 0.5
        put(u, 0.0, y - 0.45, run + (over if run > 0 else -over), width, 0.9, (PLANK, "#c4915c", PLANK_DARK)[k % 3])
    for s in (-1.0, 1.0):
        prev = None
        for k in list(range(0, n, 3)) + [n - 1]:
            u, y = a0 + (k + 0.5) * run, y0 + dy * (k + 1)
            v = s * (half - 0.35)
            put(u, v, y + 1.6, 0.6, 0.6, 3.2, TIMBER)
            p = (u, y + 3.0, at + v) if axis == "x" else (at + v, y + 3.0, u)
            if prev:
                _rope(b, prev, p, 0.26)
            prev = p
        top = (a0, y0 - 0.9, at + s * (half - 0.35)) if axis == "x" else (at + s * (half - 0.35), y0 - 0.9, a0)
        foot = (a1, y1 - 0.9, at + s * (half - 0.35)) if axis == "x" else (at + s * (half - 0.35), y1 - 0.9, a1)
        _beam(b, top, foot, 0.5, TIMBER, 0.7)


def _arc(r0: float, r1: float, a0: float, a1: float, c: float, odd: bool = False) -> Dict[Cell, float]:
    """The cells between two radii and two bearings, each with how far
    round it is from ``a0`` to ``a1`` (0..1).  A bearing is in degrees: 0
    east, 90 north, 180 west, 270 south."""
    out = {}
    for i, j in _disc(r1, c, odd, inner=r0):
        a = _bearing(*_mid(i, j, c, odd))
        span = a1 - a0
        t = ((a - a0) % 360.0 if span > 0 else (a0 - a) % 360.0) / abs(span)
        if t <= 1.0:
            out[(i, j)] = t
    return out


def _bearing(px: float, pz: float) -> float:
    return math.degrees(math.atan2(-pz, px)) % 360.0


def _spiral(b: ArenaArea, x: float, z: float, r0: float, r1: float, a0: float, a1: float, y0: float, y1: float, c: float,
            colour: str, floor: float, thick: float = 1.4) -> None:
    """A stair winding round between two radii, from bearing ``a0`` at
    ``y0`` to ``a1`` at ``y1``: a step a unit high to every tread, solid
    underneath until there is room to walk below it."""
    n = max(1, int(math.ceil((y1 - y0) / 1.0)))
    treads: Dict[int, Set[Cell]] = {}
    for q, t in _arc(r0, r1, a0, a1, c).items():
        treads.setdefault(min(n, int(t * n) + 1), set()).add(q)
    for k, cells in sorted(treads.items()):
        y = y0 + (y1 - y0) * k / n
        under = floor - 0.4 if y - thick - floor < 9.0 else y - thick
        _extrude(b, x, z, c, cells, under, y, colour if k % 2 else _shade(colour, 0.93))


def _shelves(b: ArenaArea, x: float, z: float, r0: float, r1: float, a0: float, a1: float, y0: float, y1: float,
             c: float, rise: float = 1.7, skip: Callable[[float, float, float], bool] = lambda px, pz, yy: False) -> None:
    """Chicken of the woods: great orange brackets growing round a trunk one
    above another, from bearing ``a0`` at ``y0`` to ``a1`` at ``y1`` (more
    than once round, if they are that far apart) -- a stair, if you are small
    enough.  ``skip(x, z, y)`` leaves out what something else stands in."""
    n = max(1, int(math.ceil((y1 - y0) / rise)))
    treads: Dict[int, Set[Cell]] = {}
    span = a1 - a0
    for i, j in _disc(r1, c, inner=r0):
        a = _bearing(*_mid(i, j, c))
        at = (a - a0) % 360.0 if span > 0 else (a0 - a) % 360.0
        while at <= abs(span):
            treads.setdefault(min(n, int(at / abs(span) * n) + 1), set()).add((i, j))
            at += 360.0
    x, z = x + 0.06, z + 0.05                        # (never quite in line with the roots)
    for k, cells in sorted(treads.items()):
        y = y0 + (y1 - y0) * k / n - (0.07 if k == n else 0.0)
        cells = {q for q in cells if not skip(x + (q[0] + 0.5) * c, z + (q[1] + 0.5) * c, y)}
        _extrude(b, x, z, c, cells, y - 0.55, y, SULPHUR_LIP if k % 2 else "#fff0b8")
        _extrude(b, x, z, c, cells, y - 1.7, y - 0.55, (SULPHUR, FUNGUS, "#ff9424")[k % 3])


def _log(b: ArenaArea, axis: str, a0: float, a1: float, at: float, y: float, w: float, rng: random.Random,
         tones: Sequence[str] = BARK, ends: bool = True, ribs: bool = True) -> None:
    """A felled log lying square to the world on ``y``: broad below,
    narrower above, sawn ends with their rings."""
    lo, hi = min(a0, a1), max(a0, a1)
    h1 = w * 0.6
    tone = tones[rng.randrange(len(tones))]
    dark = _shade(tone, 0.82)

    def put(u0, u1, v0, v1, ya, yb, colour, skin="rw_bark", **kw):
        if axis == "x":
            return _box(b, u0, u1, ya, yb, at + v0, at + v1, colour, skin, **kw)
        return _box(b, at + v0, at + v1, ya, yb, u0, u1, colour, skin, **kw)
    put(lo, hi, -w / 2.0, w / 2.0, y - 0.2, y + h1, dark)
    put(lo + 0.07, hi - 0.07, -w * 0.32, w * 0.32, y + h1, y + w * 0.95, tone)
    if ends:
        for u, s in ((lo, -1.0), (hi, 1.0)):
            facing = ("x+" if s > 0 else "x-") if axis == "x" else ("z+" if s > 0 else "z-")
            px, pz = (u + s * 0.05, at) if axis == "x" else (at, u + s * 0.05)
            b.box([px, y + h1 / 2.0 + 0.1, pz], [w * 0.94, h1 - 0.1, 0.12], SAP, r=[0.0, _turn(facing), 0.0],
                  decal="rw_rings", collide=False)


# ================================================================== plants
def _fern(b: ArenaArea, x: float, y: float, z: float, s: float, rng: random.Random, n: int = 5) -> None:
    """A clump of fronds arching out and up from the ground."""
    a0 = rng.uniform(0.0, 6.28)
    tone = FERN[rng.randrange(len(FERN))]
    for k in range(n):
        a = a0 + k * math.tau / n + rng.uniform(-0.2, 0.2)
        reach, lift = s * rng.uniform(1.7, 2.3), s * rng.uniform(0.9, 1.5)
        _beam(b, (x, y - 0.1, z), (x + math.cos(a) * reach, y + lift, z + math.sin(a) * reach), 0.85 * s,
              tone if k % 2 else FERN[(k + 1) % 4], 0.16)


def _great_fern(b: ArenaArea, x: float, y: float, z: float, s: float, rng: random.Random, n: int = 6) -> None:
    """A fern taller than you are: each frond goes up, over and down."""
    a0 = rng.uniform(0.0, 6.28)
    for k in range(n):
        a = a0 + k * math.tau / n + rng.uniform(-0.18, 0.18)
        tone = FERN[(k + rng.randrange(2)) % 4]
        up = s * rng.uniform(1.5, 2.1)
        p0 = (x, y - 0.2, z)
        p1 = (x + math.cos(a) * s * 1.5, y + up, z + math.sin(a) * s * 1.5)
        p2 = (x + math.cos(a) * s * 3.1, y + up * 0.92, z + math.sin(a) * s * 3.1)
        _beam(b, p0, p1, 0.8 * s, tone, 0.2)
        _beam(b, p1, p2, 0.6 * s, _shade(tone, 1.12), 0.18)


def _mushroom(b: ArenaArea, x: float, y: float, z: float, s: float, cap: str, glow: bool = False, solid: bool = False
              ) -> None:
    """A round-capped mushroom, its cap in two steps."""
    kw = {"material": "neon"} if glow else {}
    turn = [0.0, 0.0 if solid else 0.4, 0.0]
    b.cyl([x, y + 0.55 * s, z], [0.5 * s, 1.1 * s + 0.2, 0.5 * s], CREAM, r=turn, collide=solid)
    b.cyl([x, y + 1.25 * s, z], [1.9 * s, 0.5 * s, 1.9 * s], cap, r=turn, collide=solid, **kw)
    b.cyl([x, y + 1.62 * s, z], [1.2 * s, 0.34 * s, 1.2 * s], _shade(cap, 1.15), r=turn, collide=solid, **kw)


def _rock(b: ArenaArea, x: float, y: float, z: float, s: float, rng: random.Random, moss: bool = True) -> None:
    """A boulder in two blocks with moss on its head."""
    w, d = s * rng.uniform(1.6, 2.4), s * rng.uniform(1.5, 2.2)
    h = s * rng.uniform(0.8, 1.2)
    tone = ("#8f9a94", "#7f8b88", "#9aa6a0")[rng.randrange(3)]
    b.box([x, y + h / 2.0 - 0.25, z], [w, h + 0.5, d], tone)
    b.box([x + w * 0.1, y + h * 1.25, z - d * 0.08], [w * 0.62, h * 0.5, d * 0.66], _shade(tone, 1.08))
    if moss:
        b.box([x + w * 0.1, y + h * 1.5 + 0.12, z - d * 0.08], [w * 0.5, 0.24, d * 0.54], MOSS_LIGHT, studs=True)
        b.box([x - w * 0.27, y + h + 0.09, z + d * 0.12], [w * 0.36, 0.18, d * 0.6], MOSS)


def _flowers(b: ArenaArea, x: float, y: float, z: float, tone: str, rng: random.Random, n: int = 3) -> None:
    for _k in range(n):
        px, pz = x + rng.uniform(-1.6, 1.6), z + rng.uniform(-1.6, 1.6)
        h = rng.uniform(0.7, 1.5)
        a = rng.uniform(0.2, 1.3)
        b.box([px, y + h / 2.0 - 0.1, pz], [0.16, h + 0.2, 0.16], FERN[2], r=[0.0, a, 0.0], collide=False)
        b.box([px, y + h + 0.12, pz], [0.72, 0.26, 0.72], tone, r=[0.0, a, 0.0], collide=False)
        b.box([px, y + h + 0.3, pz], [0.26, 0.14, 0.26], "#ffe060", r=[0.0, a, 0.0], collide=False)


# =================================================================== land
STRATA = ((0.0, "#5f3d28"), (12.0, "#7a4c2e"), (24.0, "#5f3d28"), (36.0, "#86572f"), (48.0, "#6a432a"))
CLIFF = ((0.0, "#2f6350"), (8.0, "#5f5038"), (16.0, "#3f8f4c"), (24.0, "#745a3a"), (32.0, "#4fa252"),
         (42.0, "#684f36"), (52.0, "#4fa252"))
CAVE_WALL = ((0.0, "#4fa886"), (10.0, "#8f6242"), (20.0, "#a5744c"))
CAVE_CEIL = "#c08c5e"
# floors that people have worn: (rectangle, colour)
WORN = ((AXES, "#e0b878"), ((286.0, 394.0, -60.0, 60.0), "#c98d55"), ((-396.0, -338.0, -120.0, -34.0), "#d2a062"),
        ((-396.0, -338.0, 34.0, 118.0), "#d2a062"), ((GROVE[0] - 4.0, GROVE[1] + 2.0, GROVE[2], GROVE[3]), DUFF_LIGHT),
        ((-346.0, -284.0, -36.0, 36.0), "#dcb47a"))


class Forest(Land):
    """The ground, with hollows in it: a cell may have a cave through it --
    a floor and a ceiling -- and stands in as many blocks as it shows
    colours: turf on top, the banded earth of any bank higher than a step,
    the caverns' mossy walls and rooty roofs."""

    def __init__(self, area, cell: float = 5.0, step: float = 1.0):
        super().__init__(area, cell=cell, step=step)
        self.cave: Dict[Cell, Tuple[float, float]] = {}
        self.floor_paint: Dict[Cell, str] = {}
        self.broad: Set[Cell] = set()        # cells on two-unit terraces (away from the lines)

    def top(self, i: int, j: int) -> float:
        if self.pin[j][i] is None and not self.hole[j][i] and (i, j) in self.broad:
            return max(0.0, round(self.h[j][i] / 2.0) * 2.0)
        return super().top(i, j)

    def at(self, x: float, z: float) -> Cell:
        return int((x - self.x0) // self.cell), int((z - self.z0) // self.cell)

    def _bands(self, x: float, y0: float, y1: float, cave: Optional[Tuple[float, float]]) -> List[Tuple]:
        """The blocks a bare face from ``y0`` to ``y1`` is made of."""
        table = CLIFF if 185.0 < x < 285.0 else STRATA
        cuts = {y0, y1}
        cuts.update(y for y, _c in table if y0 < y < y1)
        if cave:
            cuts.update(y for y in (cave[0], cave[1] + 1.4, 10.0) if y0 < y < y1)
        out = []
        ys = sorted(cuts)
        for lo, hi in zip(ys, ys[1:]):
            mid = (lo + hi) / 2.0
            rows = CAVE_WALL if cave and cave[0] <= mid <= cave[1] + 1.4 else table
            out.append((round(lo, 3), round(hi, 3), [c for y, c in rows if y <= mid][-1], False))
        return out

    def _stack(self, i: int, j: int, default: str) -> List[Tuple[float, float, str, bool]]:
        top = self.top(i, j)
        if top <= 0.01 or self.hole[j][i]:
            return []
        paint = self.paint[j][i] or default
        x, _z = self.centre(i, j)
        mine = self.cave.get((i, j))
        lows, hollows = [], []
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ii, jj = i + di, j + dj
            if not (0 <= ii < self.nx and 0 <= jj < self.nz):
                continue
            t2 = 0.0 if self.hole[jj][ii] else self.top(ii, jj)
            if t2 < top:
                lows.append(t2)
            if (ii, jj) in self.cave:
                hollows.append(self.cave[(ii, jj)])
        out: List[Tuple[float, float, str, bool]] = []
        bottom = 0.0
        if mine:
            floor, ceil = mine
            out.append((0.0, round(floor, 3), self.floor_paint.get((i, j), MOSS), True))
            out.append((round(ceil, 3), round(ceil + 1.4, 3), CAVE_CEIL, False))
            bottom = ceil + 1.4
            hollows = []
        low = min(lows + [h[0] for h in hollows] + [top])
        if top - max(low, bottom) <= 2.6:
            out.append((round(bottom, 3), round(top, 3), paint, True))
            return out
        cave = None
        if hollows:
            cave = (min(h[0] for h in hollows), max(h[1] for h in hollows))
        table = CLIFF if 185.0 < x < 285.0 else STRATA
        start = max(bottom, max([y for y, _c in table if y <= low] or [0.0]))
        if start > bottom:
            out.append((round(bottom, 3), round(start, 3), STRATA[0][1], False))
        out += self._bands(x, start, top - 1.0, cave)
        out.append((round(top - 1.0, 3), round(top, 3), paint, True))
        return out

    def _cover(self, cells: Set[Cell], y0: float, y1: float, solid: Dict[Cell, List[Tuple[float, float]]]
               ) -> List[Tuple[int, int, int, int]]:
        """``cells`` of one layer as as few rectangles as a sweep finds.  A
        rectangle may run on through ground that is solid there anyway (the
        inside of a higher terrace) to reach the next cell of its layer, as
        long as none of the sides it gets that way shows."""
        full: Dict[Cell, bool] = {}

        def buried(q: Cell) -> bool:
            known = full.get(q)
            if known is None:
                known = full[q] = any(lo < max(y0, 2e-6) - 1e-6 and hi > y1 + 1e-6 for lo, hi in solid.get(q, ()))
            return known

        def shown(q: Cell, beyond: Cell) -> bool:
            return q not in cells and not (buried(beyond) or beyond in cells)
        left = set(cells)
        out = []
        for i, j in sorted(cells, key=lambda q: (q[1], q[0])):
            if (i, j) not in left:
                continue
            best, best_n = (i, i, j, j), 1
            deep = 40
            i1 = i
            count = [0] * 41                          # of this layer's own cells so far, by how many rows deep
            while i1 - i < 40 and ((i1, j) in left or (i1, j) not in cells and buried((i1, j))):
                n = own = 0
                while n < deep:
                    q = (i1, j + n)
                    if q in left:
                        own += 1
                    elif q in cells or not buried(q):
                        break
                    n += 1
                    count[n] += own
                deep = n
                # the best of this width that ends on a row of its own
                for h in range(deep, 0, -1):
                    if (i1 - i + 1) * h <= best_n:
                        break
                    if count[h] <= best_n:
                        continue
                    if any(shown((a, j), (a, j - 1)) or shown((a, j + h - 1), (a, j + h)) for a in range(i, i1 + 1)):
                        continue
                    if any(shown((i, e), (i - 1, e)) or shown((i1, e), (i1 + 1, e)) for e in range(j, j + h)):
                        continue
                    best, best_n = (i, i1, j, j + h - 1), count[h]
                    break
                i1 += 1
            for a in range(best[0], best[1] + 1):
                for e in range(best[2], best[3] + 1):
                    left.discard((a, e))
            out.append(best)
        return out

    def boxes(self, default: str) -> List[Tuple[int, int, int, int, float, float, str, bool]]:
        layers: Dict[Tuple[float, float, str, bool], Set[Cell]] = {}
        solid: Dict[Cell, List[Tuple[float, float]]] = {}
        for j in range(self.nz):
            for i in range(self.nx):
                spans: List[Tuple[float, float]] = []
                for row in self._stack(i, j, default):
                    if row[1] - row[0] <= 0.01:
                        continue
                    layers.setdefault(row, set()).add((i, j))
                    if spans and abs(spans[-1][1] - row[0]) < 1e-6:
                        spans[-1] = (spans[-1][0], row[1])
                    else:
                        spans.append((row[0], row[1]))
                solid[(i, j)] = spans
        return [box + row for row, cells in sorted(layers.items())
                for box in self._cover(cells, row[0], row[1], solid)]

    def build(self, b: ArenaArea, default: str, studs: bool = True, material: str = "") -> int:
        rows = self.boxes(default)
        for i0, i1, j0, j1, y0, y1, colour, turf in rows:
            xa, xb = self.x0 + i0 * self.cell, self.x0 + (i1 + 1) * self.cell
            za, zb = self.z0 + j0 * self.cell, self.z0 + (j1 + 1) * self.cell
            part = b.box([(xa + xb) / 2.0, (y0 + y1) / 2.0, (za + zb) / 2.0], [xb - xa, y1 - y0, zb - za], colour,
                         studs=turf)
            if not turf and y1 - y0 > 2.0:
                _skin(part, "rw_strata")
        return len(rows)


def _line_near(x: float, z: float) -> Tuple[float, float]:
    """(how far the nearer line is, its height there); lines go one way
    along x, so only the stretch either side of here is looked at."""
    best, best_y = 99.0, _profile(x)
    for path in LANES:
        for (ax, az), (bx, bz), y0, y1 in zip(path, path[1:], YS, YS[1:]):
            if bx < x - 40.0 or ax > x + 40.0:
                continue
            dx, dz = bx - ax, bz - az
            f = max(0.0, min(1.0, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz)))
            d = math.hypot(ax + dx * f - x, az + dz * f - z)
            if d < best:
                best, best_y = d, y0 + (y1 - y0) * f
    return best, best_y


def _canyon(z: float) -> Tuple[float, float]:
    """The canyon's middle line and the half-width of its floor at ``z``."""
    k = smooth((abs(z) - 74.0) / 34.0)
    f = 25.0 - 8.0 * k
    if z < -192.0:
        f += 5.0 * smooth((-192.0 - z) / 14.0)
    return CANYON_X + 7.0 * math.sin(z / 55.0), f


def _creek(z: float) -> float:
    """The height of the canyon's floor at ``z``: it falls southward."""
    return 3.0 + 6.0 * smooth((-z - 120.0) / 80.0) + 1.0 * smooth((40.0 - z) / 120.0)


TRAIL_Z = (4.0, 88.0)           # the canyon's four trails climb its walls between these


def _canyon_floor(x: float, z: float) -> Optional[float]:
    """The canyon's ground at (x, z), or None outside it."""
    cx, f = _canyon(z)
    dx = abs(x - cx)
    floor = _creek(z)
    if z < FALLS_Z:
        return None
    if dx <= f:
        if dx < 4.0 or z < -200.0 and math.hypot(dx, (z + 211.0) * 1.2) < 13.0:
            return floor - 2.0                       # the creek, and the pool under the falls
        if 174.0 < z < 204.0 and dx < f - 3.0:
            return 1.0                               # what the beavers have done
        return floor + (1.0 if dx > f - 6.0 and z < 200.0 else 0.0)
    if dx <= f + 10.0 and TRAIL_Z[0] - 6.0 <= abs(z) <= TRAIL_Z[1]:
        k = max(0.0, (abs(z) - TRAIL_Z[0]) / (TRAIL_Z[1] - TRAIL_Z[0]))
        return floor + 1.0 + (END_Y - 2.0 - floor - 1.0) * k
    return None


def _pond(x: float, z: float) -> float:
    cx, cz, ax, az = POND
    a = math.atan2(z - cz, x - cx)
    k = 1.0 + 0.08 * math.sin(3.0 * a + 0.6) + 0.05 * math.sin(5.0 * a + 2.0)
    return math.hypot((x - cx) / (ax * k), (z - cz) / (az * k))


def _block(x: float, z: float, d: float) -> Tuple[float, float]:
    """The middle of the block of ground (x, z) is in, ``d`` from a line."""
    if d <= 26.0:
        return x, z
    return math.floor(x / 10.0) * 10.0 + 5.0, math.floor(z / 10.0) * 10.0 + 5.0


def _height(x: float, z: float, d: float) -> float:
    az = abs(z)
    h = _profile(x) + 1.0
    away = smooth((d - 14.0) / 46.0)
    h += away * (2.0 * math.sin(x / 57.0 + z / 71.0 + 0.4) + 2.8 * math.sin(x / 97.0 - z / 67.0 + 2.0))
    # the valley's sides
    h += 9.0 * smooth((az - 178.0) / 66.0)
    # the knoll over the caverns' west mouth
    k = (1.0 - smooth((az - 17.0) / 15.0)) * smooth((x + 134.0) / 4.0)
    if x < -56.0:
        h = h + (22.0 - h) * k
    # the pond in its hollow, and the landing between it and the cave
    e = _pond(x, z)
    if e < 1.0:
        return POND_FLOOR
    if e < 1.5 and x < -150.0:
        h = 7.5 + (h - 7.5) * smooth((e - 1.0) / 0.5)
    if -172.0 < x <= -130.0 and az < 23.0:
        h = 7.5
    return max(1.0, h)


def _round_pad(key, x: float, z: float, r: float, y, blend: float, land: Land) -> float:
    if y is None:
        y = float(round(land.height(x, z) / 2.0) * 2.0)
    for i, j, cx, cz in land.cells(rect(x - r - blend, x + r + blend, z - r - blend, z + r + blend)):
        d = math.hypot(cx - x, cz - z)
        if d <= r:
            if land.pin[j][i] is None:
                land.pin[j][i] = y
        elif d < r + blend and land.pin[j][i] is None:
            k = smooth((d - r) / blend)
            land.h[j][i] = y + (land.h[j][i] - y) * k
    PADS[key] = y
    return y


def _land() -> Forest:
    hx, hz = HALF
    land = Forest(rect(-hx, hx, -hz, hz), cell=5.0, step=1.0)
    near = {}
    for i, j, x, z in land.cells():
        d, y = _line_near(x, z)
        near[(i, j)] = (d, y)
        # away from the lines the ground goes in broad flat blocks, two units
        # to a terrace: chunkier, and a great deal less of it to draw
        if d > 8.0:
            land.broad.add((i, j))
        x, z = _block(x, z, d)
        land.h[j][i] = _height(x, z, d)
    # level places
    for sz in (-1.0, 1.0):
        def side(x0, x1, za, zb, _s=sz):
            return rect(x0, x1, _s * za, _s * zb)
        land.flatten(side(-400.0, -308.0, 132.0, 180.0), START_Y, 8.0)
        _round_pad("keyhole%d" % sz, KEYHOLES["a"][0], sz * 150.0, KEYHOLE_R + 8.0, START_Y, 8.0, land)
        land.flatten(side(300.0, 392.0, 157.0, 197.0), END_Y, 8.0)
        land.flatten(side(296.0, 392.0, 143.0, 157.0), END_Y)
        land.flatten(side(-396.0, -336.0, 34.0, 118.0), START_Y, 10.0)
    land.flatten(rect(-396.0, -284.0, -34.0, 34.0), START_Y, 6.0)
    _round_pad("hush", 0.0, 0.0, HUSH_R + 12.0, HALL_Y - 0.25, 12.0, land)
    x0, x1, zs = SLEEPER
    land.flatten(rect(x0 - 16.0, x1 + 8.0, zs - 22.0, zs + 23.0), SLEEPER_Y, 10.0)
    _round_pad("stump", STUMP[0], STUMP[1], STUMP[2] + 11.0, STUMP_Y, 14.0, land)
    for i, j, x, z in land.cells(rect(BATH[0] - 14.0, BATH[0] + 14.0, BATH[1] - 14.0, BATH[1] + 14.0)):
        if math.hypot(x - BATH[0], z - BATH[1]) < 12.6:
            land.pin[j][i] = BATH_Y - 3.0                # somebody's hot tub
    _round_pad("bath", BATH[0], BATH[1], 26.0, BATH_Y, 10.0, land)
    land.flatten(rect(-97.0, -86.0, -220.0, -204.0), 26.0, 8.0)
    land.flatten(rect(GROVE[0] - 6.0, GROVE[1] + 4.0, GROVE[2] - 4.0, GROVE[3] + 6.0), GROVE_Y, 10.0)
    land.flatten(rect(*AXES), AXES_Y, 10.0)
    land.flatten(rect(*GARDEN), GARDEN_Y, 10.0)
    land.flatten(rect(284.0, 394.0, -64.0, 64.0), LANDING_Y, 14.0)
    for sz in (-1.0, 1.0):
        _round_pad("twin%d" % sz, TWINS[0], sz * TWINS[1], 14.0, 22.0, 9.0, land)
    common.plan_depots(land, DEPOTS, LANE_OF, YS, BASES)
    common.plan_coal(land, COAL, BASES)
    # the canyon, and nothing coming up through its trestles
    for i, j, x, z in land.cells(rect(180.0, 290.0, -hz, hz)):
        y = _canyon_floor(x, z)
        if y is not None:
            land.pin[j][i] = float(round(y))
        elif near[(i, j)][0] < 10.0 and 200.0 < x < 274.0:
            land.h[j][i] = min(land.h[j][i], END_Y - 1.0)
        elif z < FALLS_Z and abs(x - _canyon(FALLS_Z)[0]) < 6.0:
            land.pin[j][i] = 44.0                        # the stream above the falls
    # the lines: the ground is brought to the rails
    for (i, j), (d, y) in near.items():
        x, z = land.centre(i, j)
        if _canyon_floor(x, z) is not None:
            continue
        if d <= 8.0:
            q = math.floor(y * 2.0 + 1e-6) / 2.0
            old = land.pin[j][i]
            land.pin[j][i] = q if old is None else min(old, q)
        elif d <= 24.0 and land.pin[j][i] is None:
            k = smooth((d - 8.0) / 16.0)
            land.h[j][i] = y + (land.h[j][i] - y) * k
    # the marked trees' strips: across the line, and their beds of ferns
    for lane, x, side_, _name in MARKS:
        z, y = _mark_line(lane, x)
        base = math.floor(y * 2.0 + 1e-6) / 2.0
        za, zb = sorted((z + side_ * (MARK_OFF + MARK_LEN + 4.0), z - side_ * (MARK_LEN - MARK_OFF + 4.0)))
        for i, j, cx, cz in land.cells(rect(x - 7.6, x + 7.6, za, zb)):
            if near[(i, j)][0] > 8.0:
                land.pin[j][i] = base
        for i, j, cx, cz in land.cells(rect(x - 20.0, x + 20.0, za - 8.0, zb + 8.0)):
            if land.pin[j][i] is None:
                k = smooth((abs(cx - x) - 7.6) / 12.4)
                land.h[j][i] = y + (land.h[j][i] - y) * k
    for k, (x, z, r) in enumerate(GIANTS):
        _round_pad(("giant", k), x, z, r + 3.0, None, 9.0, land)
    # the pond's banks stand clear of its water
    for i, j, x, z in land.cells(rect(-300.0, -140.0, -64.0, 64.0)):
        if _pond(x, z) >= 1.0 and land.top(i, j) < 8.0 and any(
                _pond(x + dx, z + dz) < 1.0 for dx, dz in ((5.0, 0.0), (-5.0, 0.0), (0.0, 5.0), (0.0, -5.0))):
            land.pin[j][i] = 8.0
    _caves(land)
    _paint(land, near)
    return land


def _mark_line(lane: str, x: float) -> Tuple[float, float]:
    """Where the line runs past a marked tree: (z, height) at ``x``."""
    path = LANE_OF[lane]
    for (ax, az), (bx, bz), y0, y1 in zip(path, path[1:], YS, YS[1:]):
        if ax <= x <= bx:
            f = (x - ax) / (bx - ax)
            return az + (bz - az) * f, y0 + (y1 - y0) * f
    raise ValueError("no line at x %.0f" % x)


def _caves(land: Forest) -> None:
    """The Root Caverns: the great chamber under Old Hush, the way in from
    the pond's landing, the way on through the mushroom hall to the canyon's
    floor, two gullies that climb out into the open north and south, and the
    wells of the two stairs up into the hall.  And the grotto behind the
    falls."""
    def dig(i: int, j: int, floor: float, ceil: float) -> None:
        if land.top(i, j) - ceil < 1.6:
            land.pin[j][i] = floor                       # open to the sky
            land.cave.pop((i, j), None)
        else:
            land.cave[(i, j)] = (floor, ceil)
    for i, j, x, z in land.cells(rect(-140.0, 215.0, -128.0, 128.0)):
        if _canyon_floor(x, z) is not None:
            continue
        az = abs(z)
        e = math.hypot(x / 54.0, z / 43.0)
        m = math.hypot((x - SINK[0]) / 27.0, z / 29.0)
        if 45.0 < abs(x) < 60.0 and az < 5.0:
            land.pin[j][i] = CAVE_Y                      # a stair up into the hall
        elif 60.0 < abs(x) < 80.0 and az < 5.0:
            dig(i, j, CAVE_Y, 20.0)
        elif e <= 1.0:
            deep = math.hypot((x - CAVE_POOL[0]) / CAVE_POOL[2], (z - CAVE_POOL[1]) / CAVE_POOL[3]) < 1.0
            dig(i, j, CAVE_Y - 2.0 if deep else CAVE_Y, 19.0 if e < 0.72 else (18.0 if e < 0.88 else 17.0))
        elif math.hypot(x - SINK[0], z) <= SINK[2]:
            land.pin[j][i] = CAVE_Y - 1.0                # where the roof fell in
        elif m <= 1.0:
            dig(i, j, CAVE_Y - 1.0, 21.0 if m < 0.8 else 19.0)
        elif -132.0 < x < 0.0 and az <= 10.0:
            dig(i, j, CAVE_Y, 17.0)
        elif 0.0 < x < 212.0 and abs(z - 5.0 * math.sin(x / 24.0)) <= 10.5:
            f = CAVE_Y - 1.0 if x < 170.0 else CAVE_Y - 2.0
            dig(i, j, f if x > 80.0 else CAVE_Y, f + 11.0)
        elif abs(x) <= 10.0 and az < 124.0:
            f = float(round(CAVE_Y + max(0.0, (az - 74.0) * 0.36)))
            dig(i, j, f, f + 12.0)
    for i, j, x, z in land.cells(rect(*GROTTO)):
        dig(i, j, 10.0, 24.0)


def _trail_cells(land: Forest) -> Set[Cell]:
    out = set()
    for trail in TRAILS:
        for (ax, az), (bx, bz) in zip(trail, trail[1:]):
            n = max(1, int(math.hypot(bx - ax, bz - az) / 2.0))
            for k in range(n + 1):
                x, z = ax + (bx - ax) * k / n, az + (bz - az) * k / n
                out.add(land.at(x - 2.4, z - 2.4))
                out.add(land.at(x + 2.4, z + 2.4))
    return out


def _paint(land: Forest, near: Dict) -> None:
    trails = _trail_cells(land)

    def colour(x: float, z: float, h: float) -> Optional[str]:
        i, j = land.at(x, z)
        d = near[(i, j)][0]
        fx, fz = x, z
        x, z = _block(x, z, d)
        if _canyon_floor(fx, fz) is not None:
            cx, f = _canyon(fz)
            dx = abs(fx - cx)
            if dx < 4.0:
                return "#4d8f9a"
            if dx < 9.0:
                return GRAVEL_BAR
            if dx > f:
                return MOSS_LIGHT
            return MOSS_DARK if math.sin(z / 13.0 + x / 9.0) > -0.2 else MOSS
        if _pond(fx, fz) < 1.0 and h <= POND_FLOOR + 0.1:
            return "#3d7a78"
        if d < 9.5:
            return DUFF if math.sin(x / 19.0 + z / 13.0) > -0.2 else DUFF_LIGHT
        for (xa, xb, za, zb), tone in WORN:
            if xa < fx < xb and za < fz < zb:
                # (ragged at the edges, where the moss is getting back in)
                e = min(fx - xa, xb - fx, fz - za, zb - fz)
                if e > 10.0 or math.sin(fx / 7.0 + fz / 5.0) * 5.0 + 4.0 < e:
                    return tone
        if (i, j) in trails:
            return TRAIL
        n = math.sin(x / 47.0 + math.sin(z / 41.0) * 1.4) * math.sin(z / 39.0 + math.sin(x / 61.0) * 1.2)
        if n > 0.5:
            return MOSS_LIGHT
        return DUFF_LIGHT if n < -0.56 else None
    land.colour(colour)
    for (i, j), (floor, _ceil) in land.cave.items():
        x, z = land.centre(i, j)
        n = math.sin(x / 13.0 + math.sin(z / 9.0) * 1.7) + math.sin(z / 12.0 - x / 23.0)
        land.floor_paint[(i, j)] = "#62cc8c" if n > 0.8 else ("#3f9c7a" if n < -0.7 else "#4fb482")
        if -60.0 < x < 0.0 and floor < CAVE_Y - 1.0:
            land.floor_paint[(i, j)] = "#2f9aa0"
    # the bare floors of the open pits: moss too
    for i, j, x, z in land.cells(rect(-62.0, 122.0, -14.0, 14.0)):
        if land.pin[j][i] is not None and land.pin[j][i] <= CAVE_Y and (i, j) not in land.cave:
            land.paint[j][i] = "#5cc47c"


# ================================================================= tracks
def _tracks(b: ArenaArea) -> None:
    lo, hi = _trestle_span()
    for lane, path in (("a", LANE_A), ("b", LANE_B)):
        lay_piece(b, path, YS, rise=0.0 if lane == "a" else 0.006, ballast="#7a5a44", sleeper="#5a3a26",
                  skip=[(lo, hi)], sleeper_every=3.9)


def _trestle_span() -> Tuple[float, float]:
    """How far along its line a trestle starts and ends."""
    inside = []
    d = 0.0
    while d < TOTAL:
        x, z, _yaw = rails.at(LANE_A, d)
        if x > 150.0 and _canyon_floor(x, z) is not None:
            inside.append(d)
        d += 0.5
    return inside[0] - 5.0, inside[-1] + 5.0


def _trestle(b: ArenaArea, land: Forest, side_z: float) -> None:
    """A curving timber trestle over Fern Canyon: plank deck, stringers,
    posts and ropes along both edges, and under it bent after bent of round
    timber braced across and along, down to the creek.  (The planks follow
    the curve; what holds a body up is a floor of small squares just under
    them, cut to the same edge.)"""
    path = LANE_A if side_z > 0 else LANE_B
    lo, hi = _trestle_span()
    deck = END_Y
    c = 2.5
    # the floor a body stands on
    cells = set()
    for i in range(int(180.0 / c), int(292.0 / c)):
        for j in range(int(70.0 / c), int(170.0 / c)):
            x, z = (i + 0.5) * c, (j + 0.5) * c
            d = _line_near(x, z)[0]
            if d <= 8.2 and land.height(x, side_z / abs(side_z) * z) < deck - 0.8:
                cells.add((i, j if side_z > 0 else -j - 1))
    _extrude(b, 0.0, 0.0, c, cells, deck - 0.9, deck, WOOD, alpha=0.0)
    # the planks
    n = int((hi - lo + 4.0) / 2.1)
    for k in range(n):
        d = lo - 2.0 + (k + 0.5) * (hi - lo + 4.0) / n
        x, z, yaw = rails.at(path, d)
        b.box([x, deck - 0.27 - 0.02 * (k % 2), z], [17.2, 0.5, 1.95], (PLANK, "#a9743f", PLANK_DARK)[k % 3],
              r=[0.0, yaw + 0.0003, 0.0], collide=False)
    # stringers under it, the kerb timbers along its edges
    m = max(2, int((hi - lo) / 6.0))
    for k in range(m):
        d = lo + (k + 0.5) * (hi - lo) / m
        x, z, yaw = rails.at(path, d)
        rx, rz = math.cos(yaw), -math.sin(yaw)
        ln = (hi - lo) / m + 0.5
        for o in (-5.6, 0.0, 5.6):
            b.box([x + rx * o, deck - 1.35, z + rz * o], [1.3, 1.6, ln], TIMBER, r=[0.0, yaw + 0.0003, 0.0],
                  collide=False)
        for o in (-8.2, 8.2):
            b.box([x + rx * o, deck + 0.35, z + rz * o], [0.9, 0.9, ln], "#8a5a34", r=[0.0, yaw + 0.0003, 0.0],
                  collide=False)
    # posts and two ropes along each edge
    posts = max(2, int((hi - lo) / 8.0))
    for o in (-8.2, 8.2):
        prev = None
        for k in range(posts + 1):
            x, z, yaw = rails.at(path, lo + k * (hi - lo) / posts)
            px, pz = x + math.cos(yaw) * o, z - math.sin(yaw) * o
            b.box([px, deck + 1.9, pz], [0.7, 3.8, 0.7], TIMBER)
            if prev:
                for y in (1.9, 3.4):
                    _rope(b, (prev[0], deck + y, prev[1]), (px, deck + y, pz), 0.22)
            prev = (px, pz)
    # the bents
    count = max(3, int(round((hi - lo - 6.0) / 13.0)))
    last = None
    for k in range(count + 1):
        d = lo + 3.0 + k * (hi - lo - 6.0) / count
        x, z, yaw = rails.at(path, d)
        rx, rz = math.cos(yaw), -math.sin(yaw)
        feet = []
        for o in (-7.0, -2.6, 2.6, 7.0):
            wide = o * 1.28
            gx, gz = x + rx * wide, z + rz * wide
            g = min(land.height(gx + e, gz + f) for e in (-0.8, 0.8) for f in (-0.8, 0.8))
            tx, tz = x + rx * o, z + rz * o
            split = g + (deck - 2.2 - g) * 0.46
            if deck - g < 8.0:
                split = g
            else:
                b.box([gx, (g - 1.0 + split) / 2.0, gz], [1.9, split - g + 1.0, 1.9], "#6b4228")
            b.box([tx, (split - 0.6 + deck - 2.15) / 2.0, tz], [1.7, deck - 2.15 - split + 0.6, 1.7], TIMBER)
            feet.append(g)
        g = max(feet)
        b.box([x, deck - 2.65, z], [18.6, 1.0, 1.5], "#6b4228", r=[0.0, yaw + 0.0003, 0.0], collide=False)
        levels = [y for y in (deck - 12.0, deck - 21.0) if y - g > 9.5]
        for y in levels:
            b.box([x, y, z], [19.4, 0.9, 1.3], "#6b4228", r=[0.0, yaw + 0.0003, 0.0], collide=False)
        tops = [deck - 3.2] + levels
        for y1, y0 in zip(tops, tops[1:]):
            _strut(b, x, z, yaw, -7.4, y0, 7.4, y1, "#8a5a34")
            _strut(b, x, z, yaw, 7.4, y0, -7.4, y1, "#8a5a34", 0.7)
        if last is not None:
            for y in levels:
                if y in last[3]:
                    for o in (-7.6, 7.6):
                        a = (last[0] + math.cos(last[2]) * o, y + 0.7, last[1] - math.sin(last[2]) * o)
                        _beam(b, a, (x + rx * o, y + 0.7, z + rz * o), 0.8, "#6b4228")
        last = (x, z, yaw, levels)
    _keep(rect(196.0, 276.0, min(side_z * 0.62, side_z * 1.1), max(side_z * 0.62, side_z * 1.1)))


def _strut(b: ArenaArea, x: float, z: float, yaw: float, o0: float, y0: float, o1: float, y1: float, colour: str,
           push: float = -0.7) -> None:
    """A brace across a bent, from ``o0`` along it at ``y0`` to ``o1`` at
    ``y1``."""
    ln = math.hypot(o1 - o0, y1 - y0)
    ang = math.atan2(y1 - y0, o1 - o0)
    m = (o0 + o1) / 2.0
    b.box([x + math.cos(yaw) * m + math.sin(yaw) * push, (y0 + y1) / 2.0, z - math.sin(yaw) * m + math.cos(yaw) * push],
          [ln, 0.8, 0.5], colour, r=[0.0, yaw, ang], collide=False)


# ================================================================== giants
def _giant(b: ArenaArea, land: Forest, x: float, z: float, r: float, seed: int, *, h1: float = 0.0,
           top: float = 0.0, crown: bool = True, tones: Sequence[str] = BARK, deep: str = BARK_DEEP,
           flare: bool = True) -> float:
    """A redwood: its roots spreading in two steps a body can walk up, the
    ribbed trunk in three lengths, each a little slimmer, and the crown in
    tiers of boughs far overhead.  Returns the ground at its foot."""
    rng = random.Random(seed * 7919)
    key = (x, z)
    x, z = x + 0.17, z + 0.13
    g = land.height(x, z)
    far = abs(x) > 350.0 or abs(z) > 205.0            # (out at the edge a coarser cut will do)
    c = 4.6 if far or r > 17.5 else (3.0 if r <= 11.0 else 4.0)
    h1 = h1 or g + rng.uniform(58.0, 76.0)
    top = top or g + rng.uniform(168.0, 214.0)
    core = _disc(r, c)
    TREES[key] = (x, z, c, core, g, h1)
    if flare:
        n, a = rng.randrange(4, 7), rng.uniform(0.0, 6.28)
        low = _disc(r + c * 0.8, c, wobble=lambda t: c * 1.5 * max(0.0, math.cos(n * t + a)))
        mid = _disc(r + c * 0.1, c, wobble=lambda t: c * 1.3 * max(0.0, math.cos(n * t + a)))
        _extrude(b, x, z, c, low - mid - core, g - 1.3, g + 1.6, MOSS_DARK if seed % 3 else tones[1], studs=True)
        _extrude(b, x, z, c, mid - core, g - 1.2, g + 3.5, tones[2], skin="rw_bark")
    _extrude(b, x, z, c, core, g - 1.5, h1, deep)
    _ribs(b, x, z, c, core, lambda px, pz, _a: (g - 1.4 - rng.random(), h1 - (h1 - g) * rng.random() ** 2 * 0.5), tones,
          rng)
    # the middle length, and the last one up through the crown
    c2 = c * 1.9
    core2 = _disc(r * 0.78, c2)
    h2 = g + (top - g) * 0.62
    _extrude(b, x, z, c2, core2, h1, h2, deep)
    _ribs(b, x, z, c2, core2, lambda px, pz, _a: (h1 - 6.0 * rng.random(), h2 - 16.0 * rng.random()), tones, rng,
          width=0.8)
    s = r * 1.02
    b.box([x, (h2 + top) / 2.0 - 1.0, z], [s, top - h2 + 2.0, s * 0.7], tones[0])
    b.box([x, (h2 + top) / 2.0 - 2.0, z], [s * 0.7, top - h2, s], tones[1])
    if crown:
        _crown(b, x, z, g + (top - g) * 0.52, top + 16.0, r * 3.4 + 16.0, rng, tiers=6)
    # brackets of fungus and cushions of moss up the bark, out of reach
    for _k in range(0 if key in CLIMBED else (3 if r > 11.0 else 2)):
        i, j = rng.choice(sorted(core))
        px, pz = _mid(i, j, c)
        if abs(px) > abs(pz):
            face = max(ii for ii, jj in core if jj == j) + 1 if px > 0 else min(ii for ii, jj in core if jj == j)
            at, size = (x + face * c + (1.6 if px > 0 else -1.6), z + pz), [4.2, 0.9, 5.2]
        else:
            face = max(jj for ii, jj in core if ii == i) + 1 if pz > 0 else min(jj for ii, jj in core if ii == i)
            at, size = (x + px, z + face * c + (1.6 if pz > 0 else -1.6)), [5.2, 0.9, 4.2]
        y = g + rng.uniform(13.0, 36.0)
        tone = (SULPHUR, FUNGUS, "#ffd23a")[rng.randrange(3)]
        b.box([at[0], y, at[1]], size, tone)
        b.box([at[0], y + 0.6, at[1]], [size[0] * 0.8, 0.4, size[2] * 0.8], SULPHUR_LIP)
    _keep(rect(x - r - 5.0, x + r + 5.0, z - r - 5.0, z + r + 5.0))
    return g


def _crown(b: ArenaArea, x: float, z: float, y0: float, y1: float, w: float, rng: random.Random, tiers: int = 7) -> None:
    """The boughs: tier over tier of three crossed limbs of foliage, each
    tier turned from the last and narrower, to a point."""
    turn = rng.uniform(0.0, 3.0)
    for k in range(tiers):
        f = k / float(tiers)
        y = y0 + (y1 - y0) * (k + 0.4) / (tiers + 0.4)
        ww = w * (1.0 - f * 0.82) * rng.uniform(0.9, 1.08)
        for j in range(3):
            a = turn + j * math.pi / 3.0 + k * 0.55
            tone = LEAF[(k + j + rng.randrange(2)) % len(LEAF)]
            b.box([x + math.cos(a) * rng.uniform(-3.0, 3.0), y + j * 1.7 + rng.uniform(-1.0, 1.0), z],
                  [ww * rng.uniform(0.86, 1.05), 4.6 + 2.0 * (1.0 - f), ww * 0.36], tone, collide=False,
                  r=[rng.uniform(-0.09, 0.09), a, rng.uniform(-0.09, 0.09)])
    b.box([x, y1 + 2.0, z], [w * 0.14, 13.0, w * 0.14], LEAF[3], collide=False, r=[0.0, turn, 0.0])


def _tree_deck(b: ArenaArea, tree: Point, r_out: float, y: float, sector: Optional[Tuple[float, float]] = None,
               gap: Callable[[float, float], bool] = lambda px, pz: False, studs: bool = True) -> Set[Cell]:
    """A deck round a giant's trunk (or part of the way round it: from one
    bearing to another), on struts from the bark, with a rope along its
    edge that ``gap`` leaves open."""
    x, z, c, core, _g, _h = TREES[tree]
    cells = _disc(r_out, c) - core
    if sector:
        lo, hi = sector
        cells = {q for q in cells if (_bearing(*_mid(q[0], q[1], c)) - lo) % 360.0 <= hi - lo}
    _extrude(b, x, z, c, cells, y - 0.9, y, PLANK, studs=studs)
    lo, hi = sector or (0.0, 360.0)
    inner = max(math.hypot(*_mid(q[0], q[1], c)) for q in core)
    n = max(3, int((hi - lo) / 45.0))
    for k in range(n):
        a = math.radians(lo + (k + 0.5) * (hi - lo) / n)
        ca, sa = math.cos(a), -math.sin(a)
        _beam(b, (x + ca * (inner - 1.0), y - 10.0, z + sa * (inner - 1.0)),
              (x + ca * (r_out - 2.0), y - 1.2, z + sa * (r_out - 2.0)), 1.0, TIMBER)
    # (its rope stands on the outside edge only, not round the trunk)
    _railing(b, x, z, c, cells | core, y, lambda px, pz: gap(px, pz) or not _on_edge(cells, c, px - x, pz - z))
    return cells


def _on_edge(cells: Set[Cell], c: float, px: float, pz: float) -> bool:
    """Is this spot just inside the edge over one of ``cells``?"""
    return (int(math.floor(px / c)), int(math.floor(pz / c))) in cells


# ================================================== the trees with a line in
def _keyhole(b: ArenaArea, land: Forest, lane: str) -> None:
    """A tree the line runs through: the tunnel cut along x at its foot,
    arched, a room either side of it in the thickness of the trunk, each
    with a door to the tunnel and one out into the ferns."""
    x, z = KEYHOLES[lane]
    g = START_Y
    c = 4.0
    tones, deep = (BARK, BARK_DEEP) if lane == "a" else (CHAR, CHAR_DEEP)
    rng = random.Random(41 if lane == "a" else 43)
    core = _disc(KEYHOLE_R, c, odd=True)
    tunnel = {(i, j) for i, j in core if abs(j) <= 2}
    arch = {(i, j) for i, j in core if abs(j) <= 1}
    rooms = {(i, j) for i, j in core if abs(i) <= 2 and 4 <= abs(j) <= 6}
    doors = {(i, j) for i, j in core if abs(i) <= 0 and abs(j) in (3, 7)} | {(1, 3), (1, -3)}
    low = _disc(KEYHOLE_R + 5.0, c, odd=True, wobble=lambda t: 4.0 * max(0.0, math.cos(6.0 * t + 0.6)))
    mid = _disc(KEYHOLE_R + 1.5, c, odd=True, wobble=lambda t: 4.0 * max(0.0, math.cos(6.0 * t + 0.6)))
    clear = {(i, j) for i, j in low if abs(j) <= 2 or (abs(i) <= 1 and abs(j) >= 7)}
    _extrude(b, x, z, c, low - mid - core - clear, g - 1.3, g + 1.6, MOSS_DARK if lane == "a" else tones[3], odd=True,
             studs=True)
    _extrude(b, x, z, c, mid - core - clear, g - 1.2, g + 3.5, tones[2], odd=True, skin="rw_bark")
    _extrude(b, x, z, c, core - tunnel - rooms - doors, g - 1.5, g + 8.5, deep, odd=True)
    _extrude(b, x, z, c, core - tunnel - rooms, g + 8.5, g + 11.0, deep, odd=True)
    _extrude(b, x, z, c, core - tunnel, g + 11.0, g + 17.0, deep, odd=True)
    _extrude(b, x, z, c, core - arch, g + 17.0, g + 20.0, deep, odd=True)
    h1 = g + 74.0
    _extrude(b, x, z, c, core, g + 20.0, h1, deep, odd=True)

    def span(px: float, pz: float, _a: float):
        lo = g - 1.4 - rng.random()
        if abs(pz) < 10.5:
            lo = g + (20.6 if abs(pz) < 6.5 else 17.6)
        elif abs(px) < 6.5 and abs(pz) > 26.0:
            lo = g + 8.8
        return lo, h1 - 34.0 * rng.random() ** 2
    _ribs(b, x, z, c, core, span, tones, rng, odd=True)
    # the lining of the tunnel, worn smooth and pale
    for s in (-1.0, 1.0):
        for xa, xb in ((x - 27.0, x - 2.0), (x + 6.0, x + 27.0)):
            _box(b, xa, xb, g - 0.2, g + 17.2, z + s * 9.73, z + s * 10.03, HEART if lane == "a" else "#6b4630", "rw_grain")
    # a lamp over each door, either side of the rails, and lanterns down the arch
    for s in (-1.0, 1.0):
        lantern(b, x + 2.0, g + 11.6, z + s * 9.0, WARM)
        for dx in (-18.0, 18.0):
            lantern(b, x + dx, g + 19.85, z + s * 3.6, WARM)
    # the name, over both mouths
    for s, facing in ((-1.0, "x-"), (1.0, "x+")):
        _board(b, x + s * 30.0, g + 24.6, z, 22.0, 4.4, "THREADNEEDLE" if lane == "a" else "CINDER NAN", facing,
               collide=False, t=2.2)
    _keyhole_rooms(b, lane, x, z, g)
    # and on up
    c2 = 6.0
    core2 = _disc(24.0, c2)
    h2 = h1 + 66.0
    _extrude(b, x + 0.13, z + 0.13, c2, core2, h1 - 1.0, h2, deep)
    _ribs(b, x + 0.13, z + 0.13, c2, core2, lambda px, pz, _a: (h1 - 6.0 * rng.random(), h2 - 16.0 * rng.random()),
          tones, rng, width=0.8)
    top = h2 + 62.0
    b.box([x, (h2 + top) / 2.0 - 1.0, z], [30.0, top - h2 + 2.0, 20.0], tones[0])
    b.box([x, (h2 + top) / 2.0 - 2.0, z], [20.0, top - h2, 30.0], tones[1])
    _crown(b, x, z, h1 + 34.0, top + 18.0, 112.0, rng, tiers=8)
    _keep(rect(x - 38.0, x + 38.0, z - 40.0, z + 40.0))


def _keyhole_rooms(b: ArenaArea, lane: str, x: float, z: float, g: float) -> None:
    """What is in them: Threadneedle's mending room and lamp store,
    Cinder Nan's fire crew and toasting kitchen."""
    for s in (-1.0, 1.0):
        z0, z1 = sorted((z + s * 14.0, z + s * 26.0))
        _box(b, x - 10.0, x + 10.0, g - 0.3, g + 0.12, z0, z1, PLANK, "rw_planks", collide=False)
        slab(b, rect(x - 7.0, x + 7.0, (z0 + z1) / 2.0 - 0.8, (z0 + z1) / 2.0 + 0.8), g + 11.05, 0.5, WARM,
             material="neon", collide=False)
        # (the way through is down the middle, x -2 to 2: furniture keeps to the ends)
        ends = (x - 7.6, x + 7.9)
        if lane == "a" and s < 0:                    # the mending room: thread by the barrel, one needle
            for k, tone in enumerate(("#e8443a", "#2f8fd8", "#ffd23a")):
                cz = z0 + 2.4 + k * 3.6
                b.cyl([ends[0], g + 0.35, cz], [3.6, 0.6, 3.6], SAP)
                b.cyl([ends[0], g + 2.1, cz], [2.7, 2.9, 2.7], tone)
                b.cyl([ends[0], g + 3.85, cz], [3.6, 0.6, 3.6], SAP)
            _box(b, ends[1] - 1.6, ends[1] + 1.6, g, g + 2.6, z0 + 1.2, z1 - 1.2, "#8a5a34", "rw_planks")
            _box(b, ends[1] - 1.5, ends[1] + 1.2, g + 2.6, g + 2.95, z0 + 2.4, z1 - 4.0, "#c8362a")
            _beam(b, (ends[1] - 0.2, g + 2.7, z1 - 2.6), (ends[1] + 1.4, g + 9.8, z1 - 2.0), 0.3, "#d8dde4", material="metal")
            _board(b, x - 10.0, g + 7.5, (z0 + z1) / 2.0, 9.6, 3.6, "A STITCH IN PINE", "x+", CREAM, RED, 0.4)
        elif lane == "a":                            # the lamp store
            for k in range(3):
                y = g + 2.6 + k * 2.6
                _box(b, x - 10.0, x - 7.6, y - 0.3, y, z0 + 0.4, z1 - 0.4, "#8a5a34")
                for m in range(4):
                    b.box([x - 8.8, y + 0.7, z0 + 2.0 + m * 2.7], [0.9, 1.4, 0.9],
                          WARM if (m + k) % 3 else "#8fd0ff", material="neon", collide=False)
            _box(b, ends[1] - 1.6, ends[1] + 1.9, g, g + 3.0, z0 + 1.0, z0 + 6.0, "#6a4a30", "rw_planks")
            b.cyl([ends[1], g + 1.6, z1 - 2.6], [3.2, 3.2, 3.2], RUST, material="metal")
            _board(b, x + 10.0, g + 7.4, (z0 + z1) / 2.0, 8.4, 2.8, "LAMPS: BRING IT BACK", "x-", CREAM, INK, 0.3)
        elif s > 0:                                  # Cinder Nan's fire crew: buckets, axes, a hand pump
            for k in range(4):
                b.cyl([ends[0], g + 0.9, z0 + 1.8 + k * 2.8], [1.9, 1.8, 1.9], RED)
            _box(b, x - 10.0, x - 9.5, g + 5.0, g + 5.5, z0 + 0.6, z1 - 0.6, "#8a5a34")
            for k in range(4):
                b.box([x - 9.2, g + 6.4, z0 + 1.8 + k * 2.8], [0.6, 3.0, 0.4], "#d8c090")
                b.box([x - 9.2, g + 7.6, z0 + 2.3 + k * 2.8], [0.5, 0.9, 1.5], "#c8d0d8", material="metal")
            _box(b, ends[1] - 1.7, ends[1] + 1.9, g + 0.6, g + 3.4, z0 + 2.0, z1 - 3.0, RED)
            b.cyl([ends[1], g + 4.4, z0 + 4.0], [1.5, 2.0, 1.5], BRASS, material="metal")
            _box(b, ends[1] - 0.2, ends[1] + 0.2, g + 5.3, g + 5.7, z0 + 1.4, z1 - 3.0, "#d8c090")
            _board(b, x + 10.0, g + 8.4, (z0 + z1) / 2.0, 9.4, 2.4, "STILL SMOKING", "x-", CREAM, RED, 0.3)
        else:                                        # and the toasting kitchen
            _box(b, ends[0] - 2.2, ends[0] + 1.8, g, g + 3.2, z0 + 2.6, z1 - 2.6, "#3a3230")
            _box(b, ends[0] - 1.2, ends[0] + 1.9, g + 0.9, g + 2.4, z0 + 4.0, z1 - 4.0, "#ff7a2a", material="neon",
                 collide=False)
            _box(b, ends[0] - 1.8, ends[0] + 0.2, g + 3.2, g + 11.0, z0 + 4.6, z1 - 4.6, "#4a4038")
            for k in range(3):                       # marshmallows, by the sack
                b.cyl([ends[1] + (k % 2) * 0.5, g + 1.1 + (0.0 if k < 2 else 2.2), z0 + 3.0 + k * 3.0 - (3.0 if k > 1 else 0.0)],
                      [2.6, 2.2, 2.6], "#fff6ea" if k != 1 else "#ffd8e4")
            _board(b, x + 10.0, g + 7.6, (z0 + z1) / 2.0, 9.0, 2.6, "ONE PER CUSTOMER", "x-", CREAM, INK, 0.3)


# =============================================================== Old Hush
def _portal(px: float, pz: float, half: float) -> bool:
    """Is this spot in the way of one of the two lines through the tree?"""
    ux, uz = 72.0 / math.hypot(72.0, 45.0), 45.0 / math.hypot(72.0, 45.0)
    return abs(px * uz - pz * ux) <= half or abs(px * uz + pz * ux) <= half


def _hush(b: ArenaArea, land: Forest) -> None:
    """Old Hush, the biggest tree there is, and hollow: both lines run in
    at one side and out at the other and cross in the hall inside it, under
    a shaft of daylight that comes down the hollow trunk from the sky."""
    rng = random.Random(0x4A5)
    g = HALL_Y
    c = 4.0
    trunk = _disc(HUSH_R, c)
    hall = _disc(HUSH_IN, c)
    ring = trunk - hall
    way = {q for q in _disc(HUSH_R + 16.0, c) if _portal(*_mid(q[0], q[1], c), 10.6)}
    arch1 = {q for q in ring if _portal(*_mid(q[0], q[1], c), 7.6)}
    arch2 = {q for q in ring if _portal(*_mid(q[0], q[1], c), 3.9)}
    # the shops cut into the wall east and west, and the doors to the stairs down
    shops = {q for q in ring - way if 44.0 < abs(_mid(q[0], q[1], c)[0]) < 56.0 and abs(_mid(q[0], q[1], c)[1]) < 16.0}
    sill = {q for q in ring - way if abs(_mid(q[0], q[1], c)[0]) > 56.0 and abs(_mid(q[0], q[1], c)[1]) < 4.0}
    # the roots
    low = _disc(HUSH_R + 5.0, c, wobble=lambda t: 5.0 * max(0.0, math.cos(8.0 * t)))
    mid = _disc(HUSH_R + 1.0, c, wobble=lambda t: 5.0 * max(0.0, math.cos(8.0 * t)))
    _extrude(b, 0.0, 0.0, c, low - mid - trunk - way, g - 2.3, g + 1.6, MOSS_DARK, studs=True)
    _extrude(b, 0.0, 0.0, c, mid - trunk - way, g - 2.2, g + 3.5, BARK[2], skin="rw_bark")
    # the wall of the hall, the four ways through it arched
    _extrude(b, 0.0, 0.0, c, ring - way - shops - sill, g - 2.0, g + 18.0, BARK_DEEP)
    _extrude(b, 0.0, 0.0, c, shops, g + 11.0, g + 18.0, BARK_DEEP)
    _extrude(b, 0.0, 0.0, c, sill, g + 1.0, g + 18.0, BARK_DEEP)
    _extrude(b, 0.0, 0.0, c, ring - arch1, g + 18.0, g + 21.0, BARK_DEEP)
    _extrude(b, 0.0, 0.0, c, ring - arch2, g + 21.0, g + 23.4, BARK_DEEP)
    wall = _disc(HUSH_R - 2.0, c) - hall
    _extrude(b, 0.0, 0.0, c, wall, g + 23.4, STOREY_Y, BARK_DEEP)
    doors = {q for q in wall if min(abs(q[0] + 0.5), abs(q[1] + 0.5)) < 1.0}
    _extrude(b, 0.0, 0.0, c, wall - doors, STOREY_Y, STOREY_Y + 11.0, BARK_DEEP)
    _extrude(b, 0.0, 0.0, c, wall, STOREY_Y + 11.0, STOREY_Y + 14.0, BARK_DEEP)
    # the dome, closing in ring over ring, and the chimney up to the sky
    y = STOREY_Y + 14.0
    for out, hole, h, tone in ((56.0, 38.0, 6.0, "#84412a"), (54.0, 31.0, 6.0, "#96502f"), (52.0, 23.0, 6.0, "#84412a"),
                               (50.0, 15.0, 9.0, "#96502f")):
        _extrude(b, 0.0, 0.0, c, _disc(out, c) - _disc(hole, c), y, y + h, tone)
        y += h
    c3 = 7.0
    flue = _disc(13.0, c3)
    for out, h in ((46.0, 52.0), (40.0, 44.0), (33.0, 22.0)):
        cells = _disc(out, c3) - flue
        _extrude(b, 0.0, 0.0, c3, cells, y, y + h, BARK_DEEP)
        y0, y1 = y, y + h
        _ribs(b, 0.0, 0.0, c3, cells, lambda px, pz, _a: (y0 - 7.0 * rng.random(), y1 - 14.0 * rng.random()), BARK, rng,
              depth=(0.6, 2.2), width=0.84)
        y = y1
    # its broken top: whatever height each splinter was left at
    for i0, i1, j0, j1 in _merge(_disc(30.0, c3) - flue):
        for i in range(i0, i1 + 1, 2):
            for j in range(j0, j1 + 1, 2):
                h = 5.0 + 24.0 * rng.random() ** 2
                ia, ja = min(i1, i + 1), min(j1, j + 1)
                b.box([(i + ia + 1) * c3 / 2.0, y + h / 2.0, (j + ja + 1) * c3 / 2.0],
                      [(ia - i + 1) * c3, h, (ja - j + 1) * c3], BARK[(i + j) % 4], collide=False)

    # the bark
    def span(px: float, pz: float, _a: float):
        lo = g - 2.2 - rng.random()
        if _portal(px, pz, 12.8):
            lo = g + (24.0 if _portal(px, pz, 8.6) else 21.6)
        hi = STOREY_Y + 14.0 - 30.0 * rng.random() ** 2
        if min(abs(px), abs(pz)) < 9.0:
            hi = min(hi, STOREY_Y - 2.0)
        return lo, hi
    _ribs(b, 0.0, 0.0, c, trunk, span, BARK, rng, depth=(0.6, 2.0))

    # inside: old fire has blackened it, in long streaks
    def soot(px: float, pz: float, _a: float):
        if _portal(px, pz, 13.0):
            return None
        return (g + 11.6 if abs(px) > 38.0 else g - 0.5), g + 13.0 + 19.0 * rng.random()
    _ribs(b, 0.0, 0.0, c, ring, soot, CHAR, rng, depth=(0.15, 0.45), inward=True, width=0.96)
    # its living crown: great limbs flung out from the broken trunk, each
    # with a clump of forest of its own
    for k in range(9):
        a = k * math.tau / 9.0 + 0.3
        y = 118.0 + (k * 37) % 84
        reach = 74.0 - (y - 118.0) * 0.34
        p = (math.cos(a) * 30.0, y - 7.0, math.sin(a) * 30.0)
        q = (math.cos(a) * reach, y + 6.0, math.sin(a) * reach)
        _skin_last(b, _beam, p, q, 7.0, BARK[k % 4], 6.0)
        _crown(b, q[0], q[2], y - 2.0, y + 52.0, 54.0, rng, tiers=4)
    # its name, over the four ways in
    yaw = math.atan2(72.0, 45.0)
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            turn = yaw if sx * sz > 0 else math.pi - yaw
            if sx < 0:
                turn += math.pi
            px, pz = sx * 0.848 * 64.6, sz * 0.53 * 64.6
            b.box([px, g + 27.6, pz], [19.0, 4.6, 1.0], PARK, r=[0.0, turn, 0.0], collide=False,
                  decal=sign_decal("OLD HUSH" if sx < 0 else "SSH. IT IS LISTENING", PARK, ROUTED, 19.0 / 4.6))
            b.box([px, g + 30.3, pz], [21.0, 0.8, 1.6], _shade(PARK, 0.8), r=[0.0, turn, 0.0], collide=False)
    _keep(rect(-74.0, 74.0, -74.0, 74.0))
    _hush_inside(b)
    _hush_stairs_down(b)


def _skin_last(b: ArenaArea, make: Callable, *args) -> None:
    make(b, *args)
    _skin(b.parts[-1], "rw_bark")


def _hush_inside(b: ArenaArea) -> None:
    g = HALL_Y
    # the floor is the tree's own rings
    for k, (r, tone) in enumerate(((43.6, SAP), (37.0, "#e2a765"), (30.0, SAP), (23.0, "#e2a765"), (16.0, SAP))):
        b.cyl([0.0, g - 0.25 + 0.03 * (k + 1), 0.0], [2.0 * r, 0.06 * (k + 1), 2.0 * r], tone, collide=False)
    for a0, a1, y0, y1 in ((50.0, 130.0, g, g + 16.0), (140.0, 225.0, g + 16.0, STOREY_Y),
                           (230.0, 310.0, g, g + 16.0), (320.0, 405.0, g + 16.0, STOREY_Y)):
        _spiral(b, 0.0, 0.0, 35.0, 44.0, a0, a1, y0, y1, 4.0, "#c08046", floor=g)
    # the landings between the flights, and the high gallery with its rope
    for a0, a1 in ((130.0, 140.0), (310.0, 320.0)):
        _extrude(b, 0.0, 0.0, 4.0, _arc(35.0, 44.0, a0, a1, 4.0), g + 14.8, g + 16.0, PLANK, studs=True)
    gallery: Set[Cell] = set()
    for a0, a1 in ((45.5, 181.0), (225.5, 361.0)):
        cells = set(_arc(35.0, 44.0, a0, a1, 4.0))
        gallery |= cells
        _extrude(b, 0.0, 0.0, 4.0, cells, STOREY_Y - 1.2, STOREY_Y, PLANK, studs=True)
    inside = _disc(35.0, 4.0)
    for axis, line, a0, a1, side in _edges(inside):
        # (the gallery's inner edge is the hollow's outer one)
        run = []
        for a in range(a0, a1 + 2):
            q = (a, line - (0 if side > 0 else 1)) if axis == "x" else (line - (0 if side > 0 else 1), a)
            if a <= a1 and q in gallery:
                run.append(a)
                continue
            if run:
                u0, u1, v = run[0] * 4.0, (run[-1] + 1) * 4.0, line * 4.0 + side * 0.35
                mid, ln = (u0 + u1) / 2.0, u1 - u0
                at = [mid, STOREY_Y + 3.0, v] if axis == "x" else [v, STOREY_Y + 3.0, mid]
                b.box(at, [ln - 0.7, 0.3, 0.26] if axis == "x" else [0.26, 0.3, ln - 0.7], ROPE)
                for u in (u0 + 0.35,):
                    p = (u, v) if axis == "x" else (v, u)
                    b.box([p[0], STOREY_Y + 1.75, p[1]], [0.6, 3.5, 0.6], TIMBER)
            run = []
    # out of the four high doors: a porch each
    for sx, sz in ((1.0, 0.0), (-1.0, 0.0), (0.0, 1.0), (0.0, -1.0)):
        if sx:
            area = rect(sx * 60.0, sx * 74.0, -8.0, 8.0)
        else:
            area = rect(-8.0, 8.0, sz * 60.0, sz * 74.0)
        slab(b, area, STOREY_Y, 1.0, PLANK, studs=True)
        for o in (-6.5, 6.5):
            p = (sx * 60.5 + (o if sz else 0.0), STOREY_Y - 12.0, sz * 60.5 + (o if sx else 0.0))
            q = (sx * 72.5 + (o if sz else 0.0), STOREY_Y - 1.4, sz * 72.5 + (o if sx else 0.0))
            _beam(b, p, q, 1.3, TIMBER)
            # the porch's rope, either side
            if sx:
                b.box([sx * 67.6, STOREY_Y + 3.0, o * 7.65 / 6.5], [11.4, 0.3, 0.26], ROPE)
                for u in (62.4, 73.6):
                    b.box([sx * u, STOREY_Y + 1.75, o * 7.65 / 6.5], [0.6, 3.5, 0.6], TIMBER)
            else:
                b.box([o * 7.65 / 6.5, STOREY_Y + 3.0, sz * 67.6], [0.26, 0.3, 11.4], ROPE)
                for u in (62.4, 73.6):
                    b.box([o * 7.65 / 6.5, STOREY_Y + 1.75, sz * u], [0.6, 3.5, 0.6], TIMBER)
        # a lantern over the door, inside
        lantern(b, sx * 46.0 + (0.0 if sx else 0.0), STOREY_Y + 10.7, sz * 46.0, WARM)
    _booths(b)
    # the company's colours, over the shops
    for sx in (-1.0, 1.0):
        for sz, tone in ((-1.0, "#2f6a4a"), (1.0, "#8a2f24")):
            x = sx * 43.4
            _box(b, *sorted((x, x + sx * 1.0)), 54.0, 54.8, sz * 9.6 - 4.4, sz * 9.6 + 4.4, BRASS, material="metal")
            for k, (w, y0, y1) in enumerate(((7.4, 42.0, 54.2), (5.0, 40.4, 42.0), (2.4, 39.0, 40.4))):
                _box(b, *sorted((x + sx * 0.2, x + sx * 0.7)), y0, y1, sz * 9.6 - w / 2.0, sz * 9.6 + w / 2.0, tone)
            b.box([x + sx * 0.1, 48.2, sz * 9.6], [7.0, 11.6, 0.2], tone, r=[0.0, -sx * PI2, 0.0], decal="rw_banner")
    # benches and baggage round the foot of the walls, clear of the rails
    for x, z, along in ((0.0, 30.5, "x"), (0.0, -30.5, "x"), (-12.0, 31.0, "x"), (12.0, -31.0, "x")):
        _bench(b, x, g - 0.25, z, along)
    rng = random.Random(77)
    for x, z in ((33.0, 5.5), (-33.0, -5.5), (30.5, -4.5), (-30.0, 6.0)):
        _trunks(b, x, g - 0.25, z, rng)


def _bench(b: ArenaArea, x: float, y: float, z: float, along: str = "x", tone: str = "#a9713c") -> None:
    """A half log on two rounds."""
    w, d = (8.0, 2.4) if along == "x" else (2.4, 8.0)
    b.box([x, y + 1.35, z], [w, 0.7, d], tone, studs=True)
    for s in (-1.0, 1.0):
        px, pz = (x + s * 2.8, z) if along == "x" else (x, z + s * 2.8)
        b.box([px, y + 0.45, pz], [1.5, 1.1, 1.7] if along == "x" else [1.7, 1.1, 1.5], _shade(tone, 0.7))


def _trunks(b: ArenaArea, x: float, y: float, z: float, rng: random.Random) -> None:
    """A heap of somebody's luggage: trunks, naturally."""
    yy = y
    for k in range(3):
        w, h, d = rng.uniform(2.4, 3.6) - k * 0.4, rng.uniform(1.2, 1.7), rng.uniform(1.8, 2.4) - k * 0.2
        tone = ("#8a3a2a", "#2f5f8a", "#a8742f", "#3f7a4a", "#6a3a6a")[rng.randrange(5)]
        dx = rng.uniform(-0.3, 0.3)
        b.box([x + dx, yy + h / 2.0, z], [w, h, d], tone)
        b.box([x + dx, yy + h / 2.0, z], [0.3, h + 0.08, d + 0.08], BRASS, material="metal", collide=False)
        yy += h


def _booths(b: ArenaArea) -> None:
    """The four shops in the wall of the hall, two either side of each door
    to the stairs down."""
    g = HALL_Y - 0.25
    shops = {(1.0, -1.0): ("TRUNK CALLS", "#2f7a6a", "phones"), (1.0, 1.0): ("THE DAILY LOG", "#c8362a", "news"),
             (-1.0, -1.0): ("LEFT LUGGAGE", "#2f6aa8", "bags"), (-1.0, 1.0): ("TICKETS", "#e8a02a", "tickets")}
    for (sx, sz), (name, tone, kind) in shops.items():
        def bx(x0, x1, y0, y1, z0, z1, colour, skin="", _sx=sx, _sz=sz, **kw):
            xa, xb = sorted((_sx * x0, _sx * x1))
            za, zb = sorted((_sz * z0, _sz * z1))
            return _box(b, xa, xb, y0, y1, za, zb, colour, skin, **kw)
        # floor, back wall, the party wall to the stair's side and the far one
        bx(44.0, 56.0, g - 0.2, g + 0.12, 5.0, 15.95, PLANK, "rw_planks", collide=False)
        bx(55.4, 56.1, g - 0.3, g + 11.4, 4.95, 15.95, HEART, "rw_grain")
        bx(44.1, 56.1, g - 0.3, g + 11.4, 4.0, 5.0, HEART, "rw_grain")
        bx(44.1, 48.05, g - 0.3, g + 11.4, 15.0, 16.0, HEART, "rw_grain")
        # the counter, a shelf behind, an awning, the board over it
        bx(45.0, 47.0, g, g + 3.2, 5.0, 12.4, "#8a5a34", "rw_planks")
        bx(44.7, 47.3, g + 3.2, g + 3.6, 5.0, 12.6, tone)
        bx(53.6, 55.4, g + 5.2, g + 5.6, 5.4, 15.4, "#8a5a34")
        bx(53.6, 55.4, g + 2.2, g + 2.6, 5.4, 15.4, "#8a5a34")
        bx(42.6, 44.3, g + 9.0, g + 9.5, 4.4, 15.6, tone)
        bx(41.4, 42.8, g + 8.4, g + 8.9, 4.4, 15.6, CREAM)
        facing = "x-" if sx > 0 else "x+"
        _board(b, sx * 44.0, g + 12.2, sz * 9.6, 11.0, 2.3, name, facing, PARK, ROUTED, 0.6)
        bx(47.0, 54.0, g + 10.95, g + 11.3, 9.4, 10.6, WARM, material="neon", collide=False)
        rng = random.Random(name)
        for k in range(7):
            u = 6.2 + k * 1.35
            if kind == "phones":
                bx(54.4, 55.3, g + 5.6, g + 7.6, u - 0.45, u + 0.45, "#2a2a2e")
                bx(54.2, 54.45, g + 6.6, g + 7.2, u - 0.2, u + 0.2, BRASS, material="metal", collide=False)
            elif kind == "news":
                h = rng.uniform(0.7, 1.6)
                bx(53.9, 55.2, g + 5.6, g + 5.6 + h, u - 0.5, u + 0.5, ("#f4f0e4", "#e8e0c8")[k % 2])
                bx(53.9, 55.2, g + 2.6, g + 3.6, u - 0.5, u + 0.5, ("#f4f0e4", "#e8c84a", "#8fd0ff")[k % 3])
            elif kind == "bags":
                h = rng.uniform(1.1, 2.0)
                bx(53.8, 55.2, g + 5.6, g + 5.6 + h, u - 0.55, u + 0.55, ("#8a3a2a", "#2f5f8a", "#a8742f", "#3f7a4a")[k % 4])
                bx(53.8, 55.2, g + 2.6, g + 2.6 + h, u - 0.55, u + 0.55, ("#6a3a6a", "#a8742f", "#8a3a2a")[k % 3])
            else:
                bx(54.2, 55.3, g + 5.6, g + 7.2, u - 0.5, u + 0.5, ("#ffd23a", "#ff8a5a", "#8fe08a", "#8fd0ff")[k % 4])


def _hush_stairs_down(b: ArenaArea) -> None:
    """East and west, through the wall and down among the roots."""
    top = HALL_Y - 0.25
    for s in (-1.0, 1.0):
        flight(b, "x", s * 45.0, s * 67.5, -4.0, 4.0, top, CAVE_Y, "#a9713c", fill=CAVE_Y - 1.2, rise=1.2)
        for o in (-1.0, 1.0):
            _box(b, min(s * 45.0, s * 60.0), max(s * 45.0, s * 60.0), CAVE_Y - 0.6, top - 0.06, min(o * 4.06, o * 5.0),
                 max(o * 4.06, o * 5.0), "#6a4830", "rw_grain")
        # the lintel, its board, and a light to go down by
        x0, x1 = sorted((s * 44.1, s * 45.3))
        _box(b, x0, x1, top + 8.6, top + 11.4, -4.0, 4.0, HEART, "rw_grain")
        _board(b, s * 44.1, top + 10.0, 0.0, 7.8, 2.2, "DOWN TO THE ROOTS", "x-" if s > 0 else "x+", PARK, GLOW, 0.4)
        lantern(b, s * 52.0, top + 10.95, 0.0, GLOW)
        slab(b, rect(s * 46.6, s * 55.9, -4.0, 4.0), top + 11.45, 0.4, BARK_DEEP, collide=False)


# =========================================================== Upper Storey
def _upper_storey(b: ArenaArea, land: Forest) -> None:
    """The street in the trees, y 58: a walk out of each of Old Hush's high
    doors -- north and south to a hub slung between two giants with a house
    beyond each, west to the café between the Twins and the high dive over
    the pond, east by the long rope bridge to the glade giant and on over the
    canyon to the fire lookout -- and the ways up to it."""
    y = STOREY_Y
    for s in (-1.0, 1.0):
        _hub(b, land, s)
    _cafe(b, land)
    # east: the long bridge
    gx, _gz = GLADE
    _walk(b, "x", 74.0, gx - 19.83, 0.0, y, sag=1.4)
    _tree_deck(b, GLADE, 22.0, y, (-14.0, 194.0), gap=lambda px, pz: abs(pz) < 5.0 or pz > 0.0)
    _shelves(b, GLADE[0] + 0.17, GLADE[1] + 0.13, 13.0, 22.0, 554.0, 196.0, land.height(gx, 18.0), y, 4.0)
    _walk(b, "x", gx + 20.17, LOOKOUT[0] - 14.0, 0.0, y, sag=3.0)
    b.mark("perch", gx, y, -17.0)


def _hub(b: ArenaArea, land: Forest, s: float) -> None:
    """One end of the street: the deck slung between two giants, the walks
    to them, and the stair hanging from it to the ground."""
    y = STOREY_Y
    z = s * HUB_Z
    _walk(b, "z", s * 74.0, s * 103.0, 0.0, y, sag=0.6)
    slab(b, rect(-9.0, 9.0, z - 9.0, z + 9.0), y, 1.0, PLANK, studs=True)
    for o in (-1.0, 1.0):
        _walk(b, "x", o * 9.0, o * 22.0 + 0.17, z, y, posts=False)
        for dz in (-3.65, 3.65):
            b.box([o * 15.5, y + 3.0, z + dz], [12.0, 0.3, 0.26], ROPE)
        # what it hangs by: a cable from each corner up into the giants
        for dz in (-8.0, 8.0):
            _rope(b, (o * 8.5, y - 0.6, z + dz), (o * 30.5, y + 25.0, z + dz * 0.6), 0.4, "#c8a868")
        for dz in (-8.65, 8.65):
            b.box([o * 8.65, y + 1.75, z + dz], [0.6, 3.5, 0.6], TIMBER)
            b.box([o * 6.6, y + 3.0, z + dz], [3.6, 0.3, 0.26], ROPE)
            b.box([o * 4.5, y + 1.75, z + dz], [0.6, 3.5, 0.6], TIMBER)
            b.box([o * 8.65, y + 3.0, z + dz * 0.76], [0.26, 0.3, 3.4], ROPE)
    # the giants either side, a deck round each and a house on its far side
    for o in (-1.0, 1.0):
        tree = (o * 42.0, z)
        _tree_deck(b, tree, 22.0, y, 
                   gap=lambda px, pz, _o=o, _z=z: abs(pz - _z) < (11.5 if (px - _o * 42.0) * _o > 0 else 4.5))
        _house(b, o, s, {(-1.0, -1.0): "post", (1.0, -1.0): "barber", (-1.0, 1.0): "library", (1.0, 1.0): "nest"}[(o, s)])
    # the signpost in the middle of the hub, and a little roof over it
    for dx in (-5.2, 5.2):
        b.box([dx, y + 5.0, z - s * 1.0], [0.8, 10.0, 0.8], TIMBER)
    slab(b, rect(-7.0, 7.0, z - s * 1.0 - 4.5, z - s * 1.0 + 4.5), y + 10.7, 0.7, "#c8482f" if s < 0 else "#2f7a8a")
    slab(b, rect(-4.6, 4.6, z - s * 1.0 - 2.8, z - s * 1.0 + 2.8), y + 12.0, 1.3, "#d8583a" if s < 0 else "#3a8f9f")
    _board(b, 0.0, y + 8.9, z - s * 1.0 - s * 0.0, 10.0, 2.0, "UPPER STOREY" if s < 0 else "MIND THE GAP (ALL OF IT)",
           "z+" if s < 0 else "z-", PARK, ROUTED, 0.5, False)
    lantern(b, 0.0, y + 9.85, z - s * 3.4, WARM)
    # and the stair strung from it, down to the meadow or the garden
    foot = (STUMP_TOP, -154.0) if s < 0 else (GARDEN_Y, 158.0)
    _hang_stair(b, "z", s * 121.0, foot[1], 0.0, y, foot[0])
    b.mark("perch", -42.0, y, z - s * 17.0)


def _house(b: ArenaArea, o: float, s: float, kind: str) -> None:
    """One of the four houses of the street: a cabin on a platform of its own
    at the far side of a giant, its door to the deck."""
    y = STOREY_Y
    z = s * HUB_Z
    x0 = o * 42.0 + 0.17 + o * 20.0                 # the deck's edge
    area = rect(x0, x0 + o * 24.0, z - 11.0, z + 11.0)
    slab(b, area, y, 0.9, PLANK_DARK, studs=True)
    for dz in (-9.0, 9.0):
        for f in (6.0, 20.0):
            _beam(b, (x0 - o * 6.0, y - 14.0, z + dz * 0.5), (x0 + o * f, y - 1.0, z + dz), 1.1, TIMBER)
    xa, xb = sorted((x0 + o * 4.0, x0 + o * 23.0))
    room = rect(xa, xb, z - 10.0, z + 10.0)
    tone, roof, name = {"post": ("#d8a45c", "#c8362a", "BRANCH OFFICE"), "barber": ("#8fc8c0", "#2f6aa8", "A LITTLE OFF THE TOP"),
                        "library": ("#c88a5a", "#3f7a4a", "TURN OVER A NEW LEAF"),
                        "nest": ("#e8c878", "#8a4a7a", "NEST AND BREAKFAST")}[kind]
    front, back = ("x+", "x-") if o < 0 else ("x-", "x+")
    building(b, room, y, 10.0, tone, t=0.9, roof_colour=roof, roof_t=0.8, eave=1.4,
             doors={front: [(z - 3.2, z + 3.2, y + 8.2)]},
             windows={"z-": [(xa + 5.0, xa + 11.0, y + 3.4, y + 7.6)], "z+": [(xa + 5.0, xa + 11.0, y + 3.4, y + 7.6)],
                      back: [(z - 5.0, z + 5.0, y + 3.4, y + 7.6)]}, lights="")
    gable(b, room, y + 10.8, roof, "x", 3, 1.5, 1.0)
    slab(b, rect(xa + 0.9, xb - 0.9, z - 9.1, z + 9.1), y + 0.14, 0.2, "#e0b070", collide=False)
    _skin(b.parts[-1], "rw_planks")
    slab(b, rect((xa + xb) / 2.0 - 5.0, (xa + xb) / 2.0 + 5.0, z - 0.6, z + 0.6), y + 10.05, 0.3, WARM, material="neon",
         collide=False)
    fx = xb if o < 0 else xa                        # the front wall's face
    _board(b, fx, y + 9.05, z, 12.0, 1.7, name, front, PARK, ROUTED, 0.5, False)
    mx = (xa + xb) / 2.0
    far = xa + 0.9 if o < 0 else xb - 0.9            # the inside of the far wall
    if kind == "post":
        for k in range(3):                          # pigeon holes, with pigeons' names on
            yy = y + 0.6 + k * 2.6
            for sz in (-1.0, 1.0):
                _box(b, *sorted((far, far - o * 1.6)), yy, yy + 2.3, *sorted((z + sz * 5.4, z + sz * 9.0)), "#9a6a3a")
                for m in range(3):
                    b.box([far - o * 1.66, yy + 1.15, z + sz * (6.0 + m * 1.2)], [0.1, 1.5, 0.9], INK, collide=False)
        _box(b, mx - 4.5, mx + 4.5, y, y + 3.2, z - 6.6, z - 4.6, "#8a5a34", "rw_planks")
        _board(b, mx, y + 1.7, z - 4.6, 6.0, 1.6, "OWLS THIS SIDE", "z+", CREAM, INK, 0.1, False)
        b.box([mx + 2.0, y + 4.1, z - 5.6], [2.2, 1.8, 1.4], "#c8362a")
        _box(b, mx - 3.0, mx + 3.0, y, y + 1.6, z + 5.4, z + 8.6, "#c8a878")
        _box(b, mx - 1.0, mx + 2.4, y + 1.6, y + 2.8, z + 5.8, z + 8.2, "#d8b888")
    elif kind == "barber":
        for k in (-1.0, 1.0):                       # two chairs facing the mirrors
            _box(b, mx - 1.4 + k * 4.4, mx + 1.4 + k * 4.4, y + 1.3, y + 2.1, z - 6.2, z - 3.8, "#c8362a")
            _box(b, mx - 1.4 + k * 4.4, mx + 1.4 + k * 4.4, y + 2.1, y + 5.0, z - 3.9, z - 3.4, "#c8362a")
            b.cyl([mx + k * 4.4, y + 0.7, z - 5.0], [1.2, 1.4, 1.2], "#d8dde4", material="metal")
            _box(b, mx - 1.8 + k * 4.4, mx + 1.8 + k * 4.4, y + 3.4, y + 7.4, z - 9.1, z - 8.95, "#bfe4ee", material="glass",
                 collide=False)
        _box(b, mx - 7.0, mx + 7.0, y + 2.4, y + 2.9, z - 9.1, z - 7.6, "#e8e4da")
        _box(b, mx - 5.0, mx + 3.0, y, y + 1.6, z + 6.2, z + 8.6, "#8a5a34")
        for k in range(3):                          # the pole outside, in rings
            b.cyl([fx - o * 1.1, y + 2.2 + k * 1.6, z + 6.6], [1.3, 0.8, 1.3], RED)
            b.cyl([fx - o * 1.1, y + 3.0 + k * 1.6, z + 6.6], [1.3, 0.8, 1.3], "#f6f4ee")
        b.cyl([fx - o * 1.1, y + 0.9, z + 6.6], [0.7, 1.8, 0.7], BRASS, material="metal")
    elif kind == "library":
        for sz in (-1.0, 1.0):
            for k in range(3):
                yy = y + 0.3 + k * 2.7
                za, zb = sorted((z + sz * 7.4, z + sz * 9.1))
                # (clear of the window, above the lowest shelf)
                for ua, ub in ((xa + 1.0, xa + 4.6), (xa + 11.4, xb - 1.0)) if k else ((xa + 1.0, xb - 1.0),):
                    _box(b, ua, ub, yy, yy + 0.3, za, zb, "#7a4a2a")
                    _skin(b.box([(ua + ub) / 2.0, yy + 1.3, z + sz * 8.4], [ub - ua - 0.3, 2.0, 1.2], "#8a5a3a"), "rw_books")
        _box(b, mx - 3.6, mx + 3.6, y + 2.3, y + 2.8, z - 2.4, z + 2.4, "#9a6a3a", "rw_planks")
        for dx in (-3.0, 3.0):
            _box(b, mx + dx - 0.4, mx + dx + 0.4, y, y + 2.3, z - 1.8, z + 1.8, "#7a4a2a")
        b.box([mx + 1.0, y + 2.95, z], [2.4, 0.3, 1.8], "#f4f0e4")
    else:                                            # the inn: beds that are nests
        for sz in (-1.0, 1.0):
            cx, cz = mx - o * -3.5, z + sz * 5.8
            for k, (r, h) in enumerate(((3.3, 1.0), (3.0, 0.8))):
                b.cyl([cx, y + 0.5 + k * 0.9, cz], [2.0 * r, h, 2.0 * r], ("#8a6238", "#a87a48")[k])
            b.cyl([cx, y + 1.86, cz], [4.4, 0.2, 4.4], "#f4ead8", collide=False)
            b.sphere([cx + 0.9, y + 2.5, cz - 0.4], [1.5, 1.9, 1.5], "#bfe8ee", collide=False)
            b.sphere([cx - 0.9, y + 2.4, cz + 0.5], [1.4, 1.7, 1.4], "#f4e4c8", collide=False)
        _box(b, mx + o * 5.2 - 1.5, mx + o * 5.2 + 1.5, y, y + 2.6, z - 1.6, z + 1.6, "#8a5a34", "rw_planks")
        b.cyl([mx + o * 5.2, y + 3.0, z], [1.6, 0.8, 1.6], "#f4f0e4")


def _cafe(b: ArenaArea, land: Forest) -> None:
    """Between the Twins, over the caverns' mouth: the Crow's Rest, open on
    every side, and beyond it the High Dive."""
    y = STOREY_Y
    x, dz = TWINS
    x0, x1 = x - 14.0, x + 14.0
    _walk(b, "x", -98.0, -74.0, 0.0, y, sag=0.5)
    slab(b, rect(x0, x1, -15.0, 15.0), y, 1.0, PLANK, studs=True)
    for sx in (-10.0, 10.0):
        for sz in (-1.0, 1.0):
            _beam(b, (x + sx * 0.6, y - 13.0, sz * 17.6), (x + sx, y - 1.0, sz * 6.0), 1.2, TIMBER)
    # its roof on posts, striped, and the crow on top
    for px in (x0 + 0.8, x1 - 0.8):
        for pz in (-14.2, -5.0, 5.0, 14.2):
            b.box([px, y + 5.2, pz], [0.9, 10.4, 0.9], TIMBER)
    for k in range(7):
        _box(b, x0 - 1.0 + k * 30.0 / 7.0, x0 - 1.0 + (k + 1) * 30.0 / 7.0, y + 10.4, y + 11.0, -16.0, 16.0,
             "#2f8f6a" if k % 2 else CREAM)
    gable(b, rect(x0, x1, -12.0, 12.0), y + 11.0, "#2f8f6a", "x", 3, 1.5, 0.0)
    for sx, facing in ((x1 + 1.0, "x+"), (x0 - 1.0, "x-")):
        _board(b, sx, y + 9.6, 0.0, 13.0, 2.2, "THE CROW'S REST", facing, PARK, ROUTED, 0.4, False)
    # the counter along the north side, stools before it; tables along the south
    _box(b, x - 9.0, x + 9.0, y, y + 3.3, -12.0, -10.0, "#8a5a34", "rw_planks")
    _box(b, x - 9.4, x + 9.4, y + 3.3, y + 3.7, -12.3, -9.7, "#e8c890")
    for k in range(5):
        b.cyl([x - 7.6 + k * 3.8, y + 1.0, -8.2], [1.5, 2.0, 1.5], RED)
    _box(b, x + 3.0, x + 8.0, y + 3.7, y + 6.4, -11.9, -10.6, "#c8d0d8", material="metal")
    b.cyl([x + 5.6, y + 7.2, -11.2], [1.0, 1.6, 1.0], BRASS, material="metal")
    _box(b, x - 8.0, x - 3.0, y + 3.7, y + 4.0, -11.7, -10.3, "#f4f0e4")
    for k in range(4):
        b.cyl([x - 7.3 + k * 1.2, y + 4.4, -11.0], [0.9, 0.8, 0.9], ("#ff8ab8", "#ffd23a", "#8fe08a", "#f4ead8")[k])
    for k in (-1.0, 1.0):
        b.cyl([x + k * 7.0, y + 1.3, 10.0], [0.9, 2.6, 0.9], TIMBER)
        b.cyl([x + k * 7.0, y + 2.75, 10.0], [4.6, 0.4, 4.6], "#e8c890")
        for m in (-1.0, 1.0):
            b.cyl([x + k * 7.0 + m * 3.6, y + 0.9, 10.0], [1.5, 1.8, 1.5], "#2f8f6a")
    # ropes along its open sides, where nothing joins on
    for s in (-1.0, 1.0):
        b.box([x - 3.0, y + 3.0, s * 14.6], [20.4, 0.3, 0.26], ROPE)
        b.box([x + 7.6, y + 1.75, s * 14.6], [0.6, 3.5, 0.6], TIMBER)
        lantern(b, x, y + 10.35, s * 6.0, WARM)
        for px in (x0 + 0.8, x1 - 0.8):
            b.box([px, y + 3.0, s * 9.6], [0.26, 0.3, 8.3], ROPE)
        # the brackets of fungus round each Twin, ground to café
        tree = TREES[(x, s * dz)]
        a0, a1 = (353.0, -47.0) if s < 0 else (7.0, 407.0)
        _shelves(b, tree[0], tree[1], 12.6, 21.0, a0, a1, tree[4], y, 4.0,
                 skip=lambda px, pz, yy: abs(pz) < 14.8 and yy > y - 10.0)
    # the High Dive: a tower at the pond's edge, a board out over the water
    _walk(b, "x", -150.0, x0, 0.0, y, sag=0.8)
    slab(b, rect(-166.0, -150.0, -8.0, 8.0), y, 1.0, PLANK, studs=True)
    g = land.height(-158.0, 0.0)
    for px in (-164.6, -151.4):
        for pz in (-6.6, 6.6):
            b.box([px, (g - 1.0 + y - 1.0) / 2.0, pz], [1.8, y - g, 1.8], TIMBER)
    for k in range(3):
        ya, yb = g + 2.0 + k * 16.0, g + 16.0 + k * 16.0
        for pz in (-6.6, 6.6):
            _beam(b, (-164.6, ya, pz), (-151.4, yb, pz), 0.8, "#8a5a34")
            _beam(b, (-151.4, ya, pz + 0.3), (-164.6, yb, pz + 0.3), 0.8, "#8a5a34")
        b.box([-158.0, yb + 0.6, -6.6], [11.4, 0.9, 0.9], TIMBER)
        b.box([-158.0, yb + 0.6, 6.6], [11.4, 0.9, 0.9], TIMBER)
    _box(b, -180.0, -161.0, y, y + 0.5, -1.7, 1.7, "#4fc4e8")
    _box(b, -180.0, -178.6, y + 0.5, y + 0.62, -1.7, 1.7, "#ffffff", collide=False)
    for pz in (-7.65, 7.65):
        b.box([-158.0, y + 3.0, pz], [15.0, 0.3, 0.26], ROPE)
        for px in (-165.6, -150.4):
            b.box([px, y + 1.75, pz], [0.6, 3.5, 0.6], TIMBER)
    for pz in (-5.0, 5.0):
        b.box([-165.65, y + 3.0, pz], [0.26, 0.3, 4.6], ROPE)
        b.box([-165.65, y + 1.75, pz * 0.5], [0.6, 3.5, 0.6], TIMBER)
    _park_sign(b, -154.5, y, 5.6, "HIGH DIVE. POND IS 2 FEET DEEP", "z-", 6.4, 2.6, 3.0)
    b.mark("perch", x - 6.0, y, 6.0)


# ============================================================ the west end
def _gapped(lo: float, hi: float, gaps: Sequence[Tuple[float, float]]) -> List[Tuple[float, float]]:
    """What is left of ``lo``..``hi`` once every gap is cut out of it."""
    out, at = [], lo
    for a, c in sorted(gaps):
        if a > at:
            out.append((at, min(a, hi)))
        at = max(at, c)
    if at < hi:
        out.append((at, hi))
    return [(a, c) for a, c in out if c - a > 0.05]


def _log_face(b: ArenaArea, axis: str, at: float, out: float, u0: float, u1: float, y0: float, y1: float,
              holes: Sequence[Tuple[float, float, float, float]] = (), pitch: float = 1.7, tone: str = "#d9975a") -> None:
    """The outside of a log wall whose face is at ``at``: every other log
    stands proud of it.  ``holes``: (from, to, bottom, top) of whatever is cut
    through."""
    n = max(2, int(round((y1 - y0) / pitch)))
    h = (y1 - y0) / n
    for k in range(0, n, 2):
        ya, yb = y0 + k * h, y0 + (k + 1) * h
        cuts = [(a - 0.02, c + 0.02) for a, c, lo, hi in holes if lo < yb - 0.1 and hi > ya + 0.1]
        for a, c in _gapped(u0 - 0.35, u1 + 0.35, cuts):
            lo, hi = sorted((at - out * 0.06, at + out * 0.34))
            if axis == "x":
                _box(b, a, c, ya + 0.03, yb - 0.03, lo, hi, tone if k % 4 else _shade(tone, 0.93), "rw_log")
            else:
                _box(b, lo, hi, ya + 0.03, yb - 0.03, a, c, tone if k % 4 else _shade(tone, 0.93), "rw_log")


SLEEPER_DOORS = ((-291.0, -281.0), (-201.0, -191.0))
SLEEPER_WINDOWS = {1.0: ((-317.0, -311.0), (-262.0, -256.0), (-239.0, -233.0), (-172.0, -166.0), (-146.0, -140.0)),
                   -1.0: ((-300.0, -294.0), (-268.0, -262.0), (-236.0, -230.0), (-206.0, -200.0), (-176.0, -170.0),
                          (-150.0, -144.0))}


def _sleeper(b: ArenaArea, land: Forest) -> None:
    """The Long Sleeper: a giant that lay down before there were railways,
    hollow from its roots to its broken top.  The camp sleeps in it; a wood
    of its own grows along its back, and a rope walk goes from there over
    lane a."""
    x0, x1, zs = SLEEPER
    y = SLEEPER_Y
    rng = random.Random(0x1066)
    # it tapers: three lengths, each a little slimmer than the last
    lengths = ((x0, -262.0, 1.0), (-262.0, -190.0, 0.0), (-190.0, x1, -1.0))
    rows = ((y - 0.3, y + 5.0, 17.0, 11.0), (y + 5.0, y + 11.0, 19.0, 11.0), (y + 11.0, y + 16.0, 19.0, 9.0),
            (y + 16.0, y + 20.5, 17.0, 0.0), (y + 20.5, y + 24.0, 13.0, 0.0), (y + 24.0, y + 27.0, 8.0, 0.0))
    for la, lb, fat in lengths:
        for k, (ya, yb, wo, wi) in enumerate(rows):
            wo += fat
            if k == 5:
                yb += fat
            tone = HEART if k < 4 else BARK[2]
            for s in (-1.0, 1.0):
                gaps = [g for g in (SLEEPER_DOORS if s > 0 and k < 2 else ())]
                gaps += [g for g in SLEEPER_WINDOWS[s] if k == 1]
                spans = _gapped(la, lb, gaps)
                if wi:
                    for a, c in spans:
                        _box(b, a, c, ya, yb, zs + min(s * wi, s * wo), zs + max(s * wi, s * wo), tone)
                elif s > 0:
                    _box(b, la, lb, ya, yb, zs - wo, zs + wo, tone)
                # its bark, in long plates down either side
                for a, c in spans if k < 5 else ():
                    at = a
                    while at < c - 2.0:
                        ln = min(c - at, rng.uniform(13.0, 32.0))
                        if c - at - ln < 5.0:
                            ln = c - at
                        t = rng.uniform(0.4, 1.4)
                        lo = ya + (0.3 if k else -0.6) + rng.uniform(0.0, 0.5)
                        hi = yb - rng.uniform(0.0, 0.5)
                        _box(b, at + 0.2, at + ln - 0.2, lo, hi, zs + min(s * (wo - 0.05), s * (wo + t)),
                             zs + max(s * (wo - 0.05), s * (wo + t)), BARK[rng.randrange(4)], "rw_barkh")
                        at += ln
    # the wood along its back: moss, saplings, ferns, a path between them
    for k in range(13):
        cx = x0 + 12.0 + k * 16.4 + rng.uniform(-3.0, 3.0)
        top = y + 27.0 + (1.0 if cx < -262.0 else (0.0 if cx < -190.0 else -1.0))
        side = 1.0 if k % 2 else -1.0
        if abs(cx - CATWALK_X) < 9.0 or cx > x1 - 8.0:
            continue
        slab(b, rect(cx - 6.0, cx + 6.0, zs + side * 2.0, zs + side * 7.4), top + 0.3, 0.3, MOSS_LIGHT if k % 3 else MOSS,
             studs=True)
        _sapling(b, cx + rng.uniform(-3.0, 3.0), top + 0.2, zs + side * 5.4, rng.uniform(8.0, 15.0), rng)
        _fern(b, cx - 4.4, top + 0.3, zs + side * 4.6, 1.3, rng)
        if k % 3 == 0:
            _mushroom(b, cx + 4.6, top + 0.3, zs + side * 6.0, 1.2, (PINK, SULPHUR, "#e8443a")[k % 3])
    _roots(b, x0, y, zs, rng)
    # inside: boards underfoot, lamps, a stove, and the bunks
    for k in range(8):
        a, c = x0 + k * (x1 - x0) / 8.0, x0 + (k + 1) * (x1 - x0) / 8.0
        _box(b, a, c, y - 0.2, y + 0.3, zs - 11.0, zs + 11.0, (PLANK, "#c4915c")[k % 2], "rw_planksx")
        lantern(b, (a + c) / 2.0, y + 15.85, zs, WARM)
    blankets = ("#c8362a", "#2f6aa8", "#e8b03a", "#3f7a4a", "#8a4a7a", "#d8713a")
    beds = []
    for s, spots in ((-1.0, (-316.0, -282.0, -250.0, -218.0, -188.0, -161.0, -136.0)),
                     (1.0, (-302.0, -271.0, -248.0, -182.0, -157.0, -133.0))):
        for k, cx in enumerate(spots):
            za, zb = sorted((zs + s * 7.4, zs + s * 10.9))
            for m, h in enumerate((1.5, 6.4)):
                _box(b, cx - 3.6, cx + 3.6, y + 0.3 + h - 0.7, y + 0.3 + h, za, zb, blankets[(k * 2 + m + int(s)) % 6])
                _box(b, cx - 3.4, cx - 1.8, y + 0.3 + h, y + 0.75 + h, za + 0.4, zb - 0.4, "#f4ead8", collide=False)
                beds.append(b.at(cx - 3.0, y + 0.35 + h, (za + zb) / 2.0))
            front = zs + s * 7.55
            for dx in (-3.85, 3.85):
                _box(b, cx + dx - 0.25, cx + dx + 0.25, y + 0.3, y + 8.8, front - 0.25, front + 0.25, TIMBER)
                for h in (1.5, 6.4):
                    _box(b, cx + dx - 0.15, cx + dx + 0.15, y + h - 0.5, y + h + 1.5, za + 0.1, zb, "#a9713c")
            # the way up to the top one
            for m in range(4):
                _box(b, cx + 2.2, cx + 3.6, y + 1.6 + m * 1.3, y + 1.85 + m * 1.3, front - 0.3, front - 0.02, "#a9713c") if s > 0 else \
                    _box(b, cx + 2.2, cx + 3.6, y + 1.6 + m * 1.3, y + 1.85 + m * 1.3, front + 0.02, front + 0.3, "#a9713c")
            # what each keeps at the foot of it
            b.box([cx + (5.6 if k % 2 else -5.6), y + 1.0, zs + s * 9.2], [2.2, 1.4, 1.6], blankets[(k + 3) % 6])
    b.cyl([-206.0, y + 2.3, zs], [4.4, 4.0, 4.4], "#3a3634", material="metal")
    b.cyl([-206.0, y + 4.6, zs], [3.0, 0.8, 3.0], "#3a3634", material="metal")
    b.cyl([-206.0, y + 10.6, zs], [1.2, 11.4, 1.2], "#4a4644", material="metal")
    _box(b, -207.0, -205.0, y + 1.6, y + 2.8, zs + 1.8, zs + 2.3, "#ff8a2a", material="neon")
    for cx in (-230.0, -170.0):                       # somebody's game of cards
        _box(b, cx - 4.0, cx + 4.0, y + 2.5, y + 3.0, zs - 1.8, zs + 1.8, "#a9713c", "rw_planks")
        for dx in (-3.0, 3.0):
            _box(b, cx + dx - 0.4, cx + dx + 0.4, y + 0.3, y + 2.5, zs - 1.2, zs + 1.2, TIMBER)
        for s in (-1.0, 1.0):
            _box(b, cx - 3.4, cx + 3.4, y + 1.2, y + 1.7, zs + s * 2.6, zs + s * 3.8, "#a9713c")
            _box(b, cx - 2.6, cx + 2.6, y + 0.3, y + 1.2, zs + s * 2.9, zs + s * 3.5, TIMBER)
        for m in range(4):
            b.box([cx - 2.2 + m * 1.4, y + 3.04, zs - 0.4 + (m % 2) * 0.9], [0.7, 0.06, 1.0], "#ffffff", r=[0.0, 0.3 * m - 0.4, 0.0],
                  collide=False)
    b.rig("rw_bunks", -224.0, y, zs, beds=beds)
    b.rig("rw_smoke", -206.0, y + 30.0, zs, s=1.0)
    b.cyl([-206.0, y + 28.6, zs], [1.4, 4.0, 1.4], "#4a4644", material="metal")
    # the names over its doors
    for a, c in SLEEPER_DOORS:
        _board(b, (a + c) / 2.0, y + 12.6, zs + (20.2 if a < -262.0 else 19.2), 15.0, 2.6, "THE LONG SLEEPER", "z+", collide=False,
               t=1.6)
    _park_sign(b, -270.0, land.height(-270.0, -186.0), -186.0, "60 BUNKS. ONE SNORE.", "z+", 9.0, 2.8)
    # up onto its back from the hill behind, and the walk over lane a
    _hang_stair(b, "x", -96.0, x1, zs, 26.0, y + 26.0)
    end = -107.87
    _walk(b, "z", zs + 8.0, end, CATWALK_X, SLEEPER_TOP, sag=2.0)
    tree = (-236.0, -84.0)
    cells = _tree_deck(b, tree, 25.0, SLEEPER_TOP, (8.0, 104.0),
                       gap=lambda px, pz: pz < -103.0 and px < -219.0 or px > -218.0 and pz > -92.0)
    tx, tz, c, _core, g, _h = TREES[tree]
    if (3, -6) not in cells:                         # (the corner the walk comes in by)
        _box(b, tx + 12.0, tx + 16.0, SLEEPER_TOP - 0.9, SLEEPER_TOP, end, tz - 20.0, PLANK, studs=True)
    _shelves(b, tx, tz, 16.6, 25.0, -8.0 - 356.0, 4.0, g, SLEEPER_TOP, c)
    b.mark("perch", CATWALK_X, SLEEPER_TOP - 2.0, -152.0)
    b.mark("perch", -250.0, SLEEPER_TOP, zs)


def _sapling(b: ArenaArea, x: float, y: float, z: float, h: float, rng: random.Random, collide: bool = True) -> None:
    """A young redwood: a pole and four crossed tiers."""
    b.box([x, y + h * 0.3, z], [0.9, h * 0.62, 0.9], BARK[1], collide=collide)
    a = rng.uniform(0.0, 1.5)
    for k in range(4):
        f = 1.0 - k * 0.22
        b.box([x, y + h * (0.34 + k * 0.17), z], [h * 0.52 * f, h * 0.15, h * 0.52 * f], LEAF[(k + int(a * 10)) % 4],
              r=[0.0, a + k * 0.7, 0.0], collide=False)
    b.box([x, y + h * 0.97, z], [h * 0.09, h * 0.2, h * 0.09], LEAF[3], r=[0.0, a, 0.0], collide=False)


def _roots(b: ArenaArea, x0: float, y: float, zs: float, rng: random.Random) -> None:
    """The Long Sleeper's root plate, stood on edge where the storm left it:
    a wheel of clay and roots sixty feet high with a way in through the
    middle."""
    c = 4.0
    mid = y + 13.0
    disc = {(a, e) for a, e in _disc(24.0, c) if not (abs((a + 0.5) * c) < 8.0 and (e + 0.5) * c < 0.0)}
    disc = {q for q in disc if mid + (q[1] + 1) * c > y}

    def layer(cells, xa, xb, colour, skin=""):
        for a0, a1, e0, e1 in _merge(cells):
            _box(b, xa, xb, max(y - 0.4, mid + e0 * c), mid + (e1 + 1) * c, zs + a0 * c, zs + (a1 + 1) * c, colour, skin)
    layer(disc, x0 - 7.0, x0, "#7a4a2c", "rw_dirt")
    inner = {q for q in disc if math.hypot((q[0] + 0.5) * c, (q[1] + 0.5) * c) < 17.0}
    layer(inner, x0 - 9.6, x0 - 7.0, "#8c5632", "rw_dirt")
    layer({q for q in inner if rng.random() < 0.34}, x0 - 12.0, x0 - 9.6, "#a4683c", "rw_dirt")
    for k in range(19):
        a = math.radians(-8.0 + k * 196.0 / 18.0) + rng.uniform(-0.07, 0.07)
        r0, r1 = rng.uniform(5.0, 9.0), rng.uniform(26.0, 37.0)
        if abs(math.cos(a) * r0) < 8.0 and math.sin(a) * r0 < 1.0:
            r0 = 11.0
        bend = rng.uniform(-0.16, 0.16)
        p = (x0 - 9.0, mid + math.sin(a) * r0, zs + math.cos(a) * r0)
        q = (x0 - 11.0 - rng.uniform(0.0, 3.0), mid + math.sin(a + bend * 0.5) * (r0 + r1) * 0.55,
             zs + math.cos(a + bend * 0.5) * (r0 + r1) * 0.55)
        e = (x0 - 8.0 - rng.uniform(0.0, 7.0), max(y + 0.6, mid + math.sin(a + bend) * r1), zs + math.cos(a + bend) * r1)
        tone = BARK[k % 4]
        _beam(b, p, q, rng.uniform(1.9, 3.0), tone)
        _beam(b, q, e, rng.uniform(0.9, 1.6), tone)


# --------------------------------------------------------------- the pond
def _pond_cells(land: Forest) -> Set[Cell]:
    return {(i, j) for i, j, x, z in land.cells(rect(-300.0, -150.0, -60.0, 60.0))
            if _pond(x, z) < 1.0 and land.top(i, j) <= POND_FLOOR + 0.1}


def _mill_pond(b: ArenaArea, land: Forest) -> None:
    """The mill pond: brown-green water a body can wade, booms of logs
    waiting for the saw, lily pads, a jackladder up into the mill."""
    rng = random.Random(0x90D)
    _extrude(b, land.x0, land.z0, land.cell, _pond_cells(land), POND_TOP - 0.3, POND_TOP, WATER, alpha=0.62, material="glass",
             collide=False)
    # rafts of logs, tied, their backs just out of the water
    for axis, cx, cz, n in (("x", -240.0, -22.0, 4), ("x", -238.0, 24.0, 4), ("z", -190.0, 3.0, 3)):
        for k in range(n):
            o = (k - (n - 1) / 2.0) * 2.7
            ln = 9.0 + rng.uniform(-1.0, 1.4)
            if axis == "x":
                _log(b, "x", cx - ln, cx + ln, cz + o, POND_FLOOR + 1.3, 2.6, rng)
            else:
                _log(b, "z", cz - ln, cz + ln, cx + o, POND_FLOOR + 1.3, 2.6, rng)
        w = (n - 1) * 2.7 + 2.0
        for u in (-5.5, 5.5):
            b.box([cx + u, POND_FLOOR + 3.86, cz] if axis == "x" else [cx, POND_FLOOR + 3.86, cz + u],
                  [0.5, 0.24, w] if axis == "x" else [w, 0.24, 0.5], ROPE, collide=False)
    for k in range(26):
        a, r = rng.uniform(0.0, 6.28), rng.uniform(0.62, 0.95)
        px, pz = POND[0] + math.cos(a) * POND[2] * r, POND[1] + math.sin(a) * POND[3] * r
        if _pond(px, pz) > 0.92 or abs(pz) < 8.0 and px < -250.0:
            continue
        s = rng.uniform(1.6, 3.4)
        b.cyl([px, POND_TOP + 0.04, pz], [s, 0.12, s], ("#4fc05a", "#3da24c", "#6fcb52")[k % 3], r=[0.0, a, 0.0], collide=False)
        if k % 4 == 0:
            b.box([px + 0.3, POND_TOP + 0.4, pz], [0.9, 0.5, 0.9], (PINK, "#ffffff")[k % 2], r=[0.0, a, 0.0], collide=False)
    # reeds round the shore
    for k in range(30):
        a = k * math.tau / 30.0 + rng.uniform(-0.05, 0.05)
        px, pz = POND[0] + math.cos(a) * POND[2] * 1.02, POND[1] + math.sin(a) * POND[3] * 1.02
        if abs(pz) < 13.0:
            continue
        for m in range(3):
            qx, qz, h = px + rng.uniform(-1.6, 1.6), pz + rng.uniform(-1.6, 1.6), rng.uniform(3.6, 6.4)
            b.box([qx, POND_FLOOR + h / 2.0 + 1.0, qz], [0.22, h, 0.22], FERN[m], r=[rng.uniform(-0.12, 0.12), a, rng.uniform(-0.12, 0.12)],
                  collide=False)
            if m == 0:
                b.box([qx, POND_FLOOR + h + 0.6, qz], [0.55, 1.5, 0.55], "#7a4a24", r=[0.0, a + 0.3, 0.0], collide=False)
    b.rig("rw_pond", POND[0], POND_TOP, POND[1], rx=POND[2], rz=POND[3])
    _park_sign(b, -166.0, 8.0, -26.0, "MILL POND. NO WALKING ON WATER", "x-", 9.0, 2.8)


def _mill(b: ArenaArea, land: Forest) -> None:
    """The sawmill at the pond's west end: posts and planks two floors high,
    open along the saw floor; logs come up the jackladder at one side and go
    out of the other as boards."""
    x0, x1, z0, z1 = MILL
    g, up = START_Y, 18.0
    wall = "#c8854a"
    mx = (x0 + x1) / 2.0
    # the ground floor: log walls with four ways in
    doors = {"x-": [(-19.0, -9.0, g + 8.2), (9.0, 19.0, g + 8.2)], "z-": [(x1 - 14.0, x1 - 5.0, g + 8.2)],
             "z+": [(x1 - 14.0, x1 - 5.0, g + 8.2)]}
    start = len(b.parts)
    room_walls(b, MILL, 1.4, g - 0.2, up - 1.2, wall, doors=doors)
    for part in b.parts[start:]:
        _skin(part, "rw_grain")
    for side, at, out, axis, u0, u1 in (("x-", x0, -1.0, "z", z0, z1), ("x+", x1, 1.0, "z", z0, z1), ("z-", z0, -1.0, "x", x0, x1),
                                        ("z+", z1, 1.0, "x", x0, x1)):
        _log_face(b, axis, at, out, u0, u1, g - 0.2, up - 1.2, [(a, c, g - 1.0, hi) for a, c, hi in doors.get(side, ())])
    _box(b, x0 + 1.4, x1 - 1.4, g - 0.1, g + 0.25, z0 + 1.4, z1 - 1.4, "#c8a070", "rw_planks")
    # the saw floor
    slab(b, rect(x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 1.0), up, 1.2, PLANK)
    _skin(b.parts[-1], "rw_planks")
    # a rail round it, open at the jackladder and where the stairs come up
    for z in (z0 - 0.4, z1 + 0.4):
        for a, c in _gapped(x0 - 0.8, x1 + 0.8, ((x0 + 3.0, x0 + 11.0),)):
            _box(b, a, c, up, up + 3.2, z - 0.4, z + 0.4, "#a9713c", "rw_planks")
    for x, gaps in ((x0 - 0.4, ((-5.0, 5.0),)), (x1 + 0.4, ((-4.0, 4.0),))):
        for a, c in _gapped(z0, z1, gaps):
            _box(b, x - 0.4, x + 0.4, up, up + 3.2, a, c, "#a9713c", "rw_planks")
    # posts and the great roof
    eave = up + 13.0
    for x in (x0 - 0.2, mx, x1 + 0.2):
        for z in (z0 - 0.2, -9.0, 9.0, z1 + 0.2):
            if x == mx and abs(z) < 10.0:
                continue
            b.box([x, (up + eave) / 2.0, z], [1.5, 13.0, 1.5], TIMBER)
    roof = rect(x0 - 4.0, x1 + 4.0, z0 - 4.0, z1 + 4.0)
    for k in range(6):
        inset = k * 4.3
        _box(b, roof[0] + inset, roof[1] - inset, eave + k * 2.1, eave + (k + 1) * 2.1, roof[2], roof[3],
             ("#a83a2a", "#b84430")[k % 2], "rw_shakes")
    # the lantern along the ridge, letting the steam out
    _box(b, mx - 2.4, mx + 2.4, eave + 12.6, eave + 15.4, -14.0, 14.0, "#e8d8b8")
    _box(b, mx - 3.6, mx + 3.6, eave + 15.4, eave + 16.4, -16.0, 16.0, "#a83a2a", "rw_shakes")
    for s, facing in ((x1 + 4.0, "x+"), (x0 - 4.0, "x-")):
        _board(b, s, eave + 2.2, 0.0, 27.0, 3.8, "TALLOW TIMBER", facing, CREAM, RED, 0.7, False)
    for z in (-18.0, 0.0, 18.0):
        lantern(b, mx, eave - 0.15, z, WARM)
        lantern(b, mx, up - 1.35, z, WARM)
    # stairs up either end
    for s in (-1.0, 1.0):
        za, zb = sorted((s * 27.0, s * 33.0))
        flight(b, "x", x1 - 17.0, x0 + 11.0, za, zb, g, up, "#a9713c", fill=g - 0.4, rise=1.25)
        _box(b, x0 + 3.0, x0 + 11.0, up - 1.2, up, za, zb, PLANK)
        _box(b, x0 + 3.4, x0 + 4.4, g - 0.4, up - 1.2, zb - 1.0 if s > 0 else za, zb if s > 0 else za + 1.0, TIMBER)
    # the jackladder: a slip of timber from the pond's floor to the saw floor
    flight(b, "x", -262.0, x1 + 1.0, -3.6, 3.6, POND_FLOOR, up, "#a9713c", fill=POND_FLOOR - 0.5, rise=1.3)
    for s in (-1.0, 1.0):
        _beam(b, (-263.0, POND_FLOOR + 1.0, s * 4.2), (x1 + 1.0, up + 1.6, s * 4.2), 1.0, TIMBER, 1.6)
    # on the saw floor: the carriage's rails, the saw's frame, benches of boards
    for dz in (3.2, 6.8):
        _box(b, x0 + 2.0, x1 - 2.0, up, up + 0.34, dz - 0.2, dz + 0.2, "#8c8a86", material="metal", collide=False)
    _box(b, mx - 4.0, mx + 4.0, up, up + 2.2, -2.6, 0.6, IRON_DARK, material="metal")
    _box(b, mx - 1.2, mx + 1.2, up + 2.2, up + 5.4, -2.6, -1.4, RED, material="metal")
    _box(b, x0 + 4.0, mx - 7.0, up, up + 2.6, -11.0, -6.0, "#a9713c", "rw_planks")
    rng = random.Random(0x5A3)
    for cx, cz, y in ((x0 + 9.0, -8.5, up + 2.6), (x1 - 8.0, -14.0, up), (x1 - 8.0, 16.0, up), (x0 + 8.0, 17.0, up)):
        _lumber(b, cx, y, cz, 10.0, 4.6, 3 if y == up else 1, rng)
    # below: the line shaft's pit, benches, more boards
    _lumber(b, x0 + 12.0, g + 0.25, 0.0, 9.0, 5.0, 4, rng)
    _box(b, x1 - 9.0, x1 - 3.0, g + 0.25, g + 3.2, -7.0, 7.0, IRON_DARK, material="metal")
    for s in (-1.0, 1.0):
        _box(b, mx - 12.0, mx - 4.0, g + 0.25, g + 3.0, s * 12.0 - 1.4, s * 12.0 + 1.4, "#a9713c", "rw_planks")
        _box(b, mx + 6.0, mx + 12.0, g + 0.25, g + 3.0, s * 22.6 - 1.4, s * 22.6 + 1.4, "#8a5a34", "rw_planks")
    _board(b, mx, up - 2.4, z0 + 1.4, 10.0, 1.7, "COUNT YOUR FINGERS", "z+", CREAM, RED, 0.2, False)
    b.rig("rw_mill", mx, up, 0.0, below=g + 0.25, reach=18.0)
    b.rig("rw_jack", -262.0, POND_FLOOR, 0.0, q=[x1 + 1.0, up, 0.0])
    b.rig("rw_wheel", x1 + 3.4, 12.6, 17.0, r=8.4)
    b.rig("rw_wheel", x1 + 3.4, 12.6, -17.0, r=8.4)
    for s in (-17.0, 17.0):
        for dx in (1.4, 5.4):
            _box(b, x1 + dx - 0.5, x1 + dx + 0.5, POND_FLOOR - 0.4, 12.0, s - 0.9, s + 0.9, TIMBER)
    b.mark("perch", x0 + 14.0, up, 14.0)
    _keep(rect(x0 - 8.0, x1 + 10.0, z0 - 10.0, z1 + 10.0))
    _burner(b, land)


def _lumber(b: ArenaArea, x: float, y: float, z: float, ln: float, w: float, tiers: int, rng: random.Random) -> None:
    """Sawn boards, stacked with stickers between: cover you can climb."""
    for k in range(tiers):
        yy = y + k * 1.9
        dx = rng.uniform(-0.5, 0.5)
        _box(b, x - ln / 2.0 + dx, x + ln / 2.0 + dx, yy + 0.3, yy + 1.9, z - w / 2.0, z + w / 2.0,
             ("#e8c088", "#dcb078", "#f0cc98")[(k + int(x)) % 3], "rw_planksx")
        for u in (-0.36, 0.36):
            _box(b, x + u * ln, x + u * ln + 0.6, yy, yy + 0.3, z - w / 2.0 + 0.1, z + w / 2.0 - 0.1, "#8a5a34")


def _burner(b: ArenaArea, land: Forest) -> None:
    """The sawdust burner: a rusty wigwam with a wire dome, never out."""
    x, z, g = -359.0, 0.0, START_Y
    for k in range(6):
        r = 9.6 - k * 1.25
        _extrude(b, x, z, 2.4, _disc(r, 2.4), g + k * 5.2 - (0.3 if k == 0 else 0.0), g + (k + 1) * 5.2,
                 (RUST, "#94502c", "#b0643a")[k % 3], material="metal")
        if k in (1, 3):
            e = _extent(_disc(r, 2.4), 2.4) + 0.06
            for sx, sz in ((1.0, 0.0), (-1.0, 0.0), (0.0, 1.0), (0.0, -1.0)):
                b.box([x + sx * e, g + k * 5.2 + 2.6, z + sz * e], [0.14 if sx else 3.0, 1.6, 0.14 if sz else 3.0], "#ff8a2a",
                      material="neon", collide=False)
    b.cyl([x, g + 32.6, z], [7.0, 2.8, 7.0], "#5a4a44", material="metal")
    b.sphere([x, g + 34.0, z], [6.6, 5.0, 6.6], "#ff9a3a", material="neon", alpha=0.5, collide=False)
    # its mouth, and the chute that feeds it from the mill
    _box(b, x + 9.4, x + 10.2, g, g + 7.4, -3.4, 3.4, "#3a2a24", material="metal")
    _box(b, x + 10.2, x + 10.32, g + 0.6, g + 6.6, -2.6, 2.6, "#ff7a1e", material="neon", collide=False)
    _beam(b, (MILL[0] - 1.0, 27.0, 0.0), (x + 3.4, g + 27.6, 0.0), 2.6, "#7a5230", 1.2)
    b.box([MILL[0] - 8.0, (g + 28.6) / 2.0, 0.0], [1.2, 28.6 - g, 1.2], TIMBER)
    b.rig("rw_burner", x, g + 35.0, z, q=[MILL[0] - 1.0, 27.8, 0.0])
    _keep(rect(x - 12.0, x + 12.0, -12.0, 12.0))


# ------------------------------------------------------------ Tallow Camp
def _camp(b: ArenaArea, land: Forest) -> None:
    """Tallow Camp: the great griddle, greased by cooks who skate on it with
    bacon for blades, a stack of pancakes you can climb, and the
    cookhouse."""
    g = START_Y
    rng = random.Random(0x7A)
    # the griddle: a brick hearth, an iron pan thirty-four across
    x, z = -364.0, -76.0
    c = 2.9
    _extrude(b, x, z, c, _disc(15.0, c), g - 0.3, g + 2.6, "#a8553a", skin="rw_bricks")
    pan = _disc(17.2, c)
    _extrude(b, x, z, c, pan, g + 2.6, g + 3.6, IRON_DARK, material="metal")
    lip = pan - _disc(14.6, c)
    lip = {q for q in lip if abs(_mid(q[0], q[1], c)[1]) > 5.0}
    _extrude(b, x, z, c, lip, g + 3.6, g + 4.6, "#4a4f56", material="metal")
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            _box(b, x + sx * 6.0 - 1.9, x + sx * 6.0 + 1.9, g + 0.5, g + 2.0, z + sz * 13.6 - 0.12 * sz, z + sz * 13.72, "#ff7a1e",
                 material="neon", collide=False)
        e = _extent(pan, c)
        _box(b, x + sx * e, x + sx * (e + 2.6), g - 0.2, g + 1.8, z - 4.6, z + 4.6, "#8a5a34", "rw_planks")
    for k, (dx, dz, r) in enumerate(((-4.6, -4.8, 3.7), (5.0, -4.0, 3.3), (-0.6, 5.4, 3.9))):
        b.cyl([x + dx, g + 3.78, z + dz], [2.0 * r, 0.36, 2.0 * r], ("#e8b060", "#d89a4a", "#f0c078")[k], collide=False)
        b.cyl([x + dx, g + 3.98, z + dz], [1.6 * r, 0.06, 1.6 * r], ("#f4cc88", "#e8b060", "#d89a4a")[k], collide=False)
    b.rig("rw_griddle", x, g + 3.6, z, r=11.6)
    _keep(rect(x - 22.0, x + 22.0, z - 19.0, z + 19.0))
    _park_sign(b, -340.6, g, -64.0, "TALLOW CAMP GRIDDLE. PLEASE SKATE", "x+", 9.0, 3.0, both="MIND THE BACON")
    # a stack of what comes off it
    px, pz = -352.0, -112.0
    for k in range(7):
        r = 9.4 - 0.5 * k
        cz = pz - 0.75 * k
        _extrude(b, px + 0.2 * (k % 2), cz, 2.5, _disc(r, 2.5), g + k * 1.8 - (0.2 if k == 0 else 0.0), g + (k + 1) * 1.8 - 0.35,
                 ("#e0a552", "#eab564", "#d89a48")[k % 3])
        _extrude(b, px + 0.2 * (k % 2), cz, 2.5, _disc(r - 0.6, 2.5), g + (k + 1) * 1.8 - 0.35, g + (k + 1) * 1.8, "#f6d592")
    top = g + 7 * 1.8
    _box(b, px - 2.6, px + 2.0, top, top + 1.3, pz - 7.4, pz - 3.4, "#fff0a0")
    for dx, dz, h in ((-5.0, 2.6, 6.0), (3.4, 2.9, 4.4), (-1.0, 3.2, 8.0), (6.0, -1.0, 5.0)):
        b.box([px + dx, top - h / 2.0 + 0.2, pz - 5.25 + dz * 2.1], [1.3, h, 0.5], AMBER, alpha=0.86, r=[0.0, 0.02, 0.0], collide=False)
    b.mark("perch", px + 3.6, top, pz - 5.0)
    _keep(rect(px - 11.0, px + 11.0, pz - 15.0, pz + 11.0))
    b.rig("rw_flapjack", -386.0, g, -46.0)
    _keep(rect(-396.0, -374.0, -56.0, -36.0))
    _cookhouse(b, land, rng)
    _camp_life(b, g, rng)
    # the syrup tower
    sx, sz = -350.0, 106.0
    for dx in (-3.4, 3.4):
        for dz in (-3.4, 3.4):
            b.box([sx + dx, g + 6.0, sz + dz], [1.1, 12.4, 1.1], TIMBER)
    slab(b, rect(sx - 5.4, sx + 5.4, sz - 5.4, sz + 5.4), g + 13.0, 0.9, PLANK_DARK, studs=True)
    b.cyl([sx, g + 18.0, sz], [9.4, 10.0, 9.4], "#8a4a22")
    for k in range(3):
        b.cyl([sx, g + 14.6 + k * 3.4, sz], [9.7, 0.6, 9.7], BRASS, material="metal")
    b.cone([sx, g + 24.6, sz], [10.6, 3.4, 10.6], "#c8362a", collide=False)
    _board(b, sx, g + 18.4, sz - 4.9, 7.6, 2.6, "SYRUP", "z-", CREAM, "#8a4a22", 0.5)
    _board(b, sx, g + 18.4, sz + 4.9, 7.6, 2.6, "SYRUP", "z+", CREAM, "#8a4a22", 0.5)
    b.box([sx + 5.2, g + 13.6, sz], [1.6, 0.9, 0.9], BRASS, material="metal")
    b.rig("rw_drip", sx + 6.0, g + 13.2, sz, h=12.8)
    b.cyl([sx + 6.0, g + 0.7, sz], [3.0, 1.4, 3.0], "#c8d0d8", material="metal")
    _keep(rect(sx - 7.0, sx + 9.0, sz - 7.0, sz + 7.0))


def _tent(b: ArenaArea, x: float, z: float, y: float, way: float, stripe: str, rng: random.Random) -> None:
    """A wall tent on a board floor, its front open towards ``way`` along z:
    canvas you can stand up in, a cot, a lamp."""
    w, d = 5.4, 6.4
    def zz(a: float, c: float) -> Tuple[float, float]:
        return tuple(sorted((z + way * a, z + way * c)))
    za, zb = zz(-d, d)
    _box(b, x - w, x + w, y - 0.3, y + 0.35, za - 0.4, zb + 0.4, PLANK, "rw_planks")
    for s in (-1.0, 1.0):
        _box(b, x + s * w - 0.25, x + s * w + 0.25, y + 0.2, y + 5.6, za, zb, CANVAS)
        for k in range(4):
            tone = stripe if k % 2 else CANVAS
            xa, xb = sorted((x + s * (w + 0.9 - 1.45 * k), x + s * (w - 0.9 - 1.45 * k)))
            _box(b, xa, xb, y + 5.4 + 1.25 * k, y + 6.75 + 1.25 * k, za - 0.5, zb + 0.5, tone)
        for e in (-1.0, 1.0):                         # the flaps, tied back, and the back wall
            pa, pb = zz(e * d - 0.16, e * d + 0.16)
            xa, xb = sorted((x + s * w, x + s * (2.9 if e > 0 else 0.0)))
            if e > 0:
                _box(b, xa, xb, y + 0.35, y + 6.0, pa, pb, CANVAS)
        px, pz = x + s * (w + 3.2), z + way * (d - 1.0)
        _rope(b, (x + s * (w + 0.8), y + 5.8, pz), (px, y + 0.1, pz), 0.16)
        b.box([px, y + 0.3, pz], [0.3, 1.0, 0.3], TIMBER, r=[0.0, 0.0, s * 0.3], collide=False)
    pa, pb = zz(-d - 0.1, -d + 0.3)
    _box(b, x - w + 0.25, x + w - 0.25, y + 0.35, y + 5.5, pa, pb, CANVAS)
    for k in range(3):
        _box(b, x - w + 0.9 + 1.45 * k, x + w - 0.9 - 1.45 * k, y + 5.5 + 1.25 * k, y + 6.75 + 1.25 * k, pa, pb, stripe if k % 2 else CANVAS)
    _box(b, x - 0.9, x + 0.9, y + 10.2, y + 10.9, za - 1.6, zb + 1.6, TIMBER)
    # a cot, what is under it, a lamp on the pole
    ca, cb = zz(-5.4, 1.2)
    _box(b, x - w + 0.5, x - w + 3.5, y + 1.3, y + 1.9, ca, cb, stripe)
    for e in (-5.0, 0.8):
        ea, eb = zz(e - 0.3, e + 0.3)
        _box(b, x - w + 0.6, x - w + 3.4, y + 0.35, y + 1.3, ea, eb, TIMBER)
    b.box([x + w - 1.8, y + 1.15, z - way * 4.4], [2.2, 1.6, 2.6], ("#2f5f8a", "#8a3a2a", "#3f7a4a")[rng.randrange(3)])
    lantern(b, x, y + 10.2, z + way * 1.5, WARM)
    _keep(rect(x - w - 3.6, x + w + 3.6, za - 2.0, zb + 2.0))


def _cut_stump(b: ArenaArea, x: float, y: float, z: float, r: float, h: float, rng: random.Random) -> None:
    """What they left of one: a stump to sit on, or behind, with its rings."""
    c = r / 2.0
    cells = _disc(r, c)
    _extrude(b, x, z, c, cells, y - 0.3, y + h, BARK_DEEP)
    _ribs(b, x, z, c, cells, lambda px, pz, _a: (y - 0.3, y + h - 0.5 * rng.random() - 0.1), BARK, rng, depth=(0.2, 0.5), width=0.94)
    b.cyl([x, y + h + 0.03, z], [r * 1.86, 0.1, r * 1.86], SAP, r=[0.0, 0.3, 0.0], collide=False)
    b.cyl([x, y + h + 0.06, z], [r * 1.1, 0.1, r * 1.1], RING, r=[0.0, 0.3, 0.0], collide=False)
    b.cyl([x, y + h + 0.09, z], [r * 0.9, 0.1, r * 0.9], SAP, r=[0.0, 0.3, 0.0], collide=False)
    _keep(rect(x - r - 1.0, x + r + 1.0, z - r - 1.0, z + r + 1.0))


def _camp_life(b: ArenaArea, g: float, rng: random.Random) -> None:
    """What makes a camp of it: tents, a fire with logs to sit on, split
    wood, washing, the smallest room with its moon, and Blue the ox."""
    _tent(b, -389.0, -113.0, g, 1.0, "#c8362a", rng)
    _tent(b, -372.6, -114.0, g, 1.0, "#3f7a4a", rng)
    _tent(b, -389.0, 113.0, g, -1.0, "#2f6aa8", rng)
    _tent(b, -372.6, 114.0, g, -1.0, "#e8b03a", rng)
    for z in (-100.0, 99.0):
        # a ring of stones, the fire, and seats
        for k in range(8):
            a = k * math.tau / 8.0
            b.box([-381.0 + math.cos(a) * 2.5, g + 0.35, z + math.sin(a) * 2.5], [1.5, 1.1, 1.3], ("#8f9a94", "#7f8b88")[k % 2], r=[0.0, a + 0.3, 0.0],
                  collide=False)
        for k in range(3):
            _beam(b, (-381.0 + math.cos(k * 2.1) * 1.7, g + 0.2, z + math.sin(k * 2.1) * 1.7), (-381.0 - math.cos(k * 2.1) * 0.3, g + 2.2, z), 0.6, BARK[k])
    for x, z, along in ((-389.0, -99.5, "z"), (-373.0, -100.0, "z"), (-389.0, 99.0, "z"), (-373.0, 99.0, "z")):
        _log(b, along, z - 3.2, z + 3.2, x, g, 2.0, rng, ribs=False)
    b.rig("rw_fire", -381.0, g + 0.3, -100.0)
    b.rig("rw_fire", -381.0, g + 0.3, 99.0)
    # the splitting block and what has come off it, in ricks
    b.cyl([-363.6, g + 1.1, 92.6], [2.9, 2.5, 2.9], BARK[0])
    b.cyl([-363.6, g + 2.37, 92.6], [2.5, 0.08, 2.5], SAP, collide=False)
    b.rig("rw_splitter", -363.6, g + 2.4, 92.6)
    for x, z, n in ((-354.0, 89.6, 3), (-396.0, -84.0, 3), (-396.4, 20.0, 4)):
        for k in range(n):
            _box(b, x - 1.5, x + 1.5, g - 0.2 + k * 1.3, g + 1.06 + k * 1.3, z - 4.6 + k * 0.16, z + 4.6 - k * 0.16, ("#d8a45c", "#c48e4a")[k % 2], "rw_rick")
        for e in (-4.9, 4.9):
            b.box([x, g + n * 0.7, z + e], [0.5, n * 1.5, 0.5], TIMBER)
    # the smallest room, with its moon, and a queue's worth of barrels
    x, z = -394.0, 91.6
    _box(b, x - 2.8, x + 2.8, g - 0.2, g + 9.0, z - 2.8, z + 2.8, "#a9713c", "rw_planks")
    _box(b, x - 3.5, x + 3.5, g + 9.0, g + 9.7, z - 3.5, z + 3.5, "#3f7a4a")
    _box(b, x - 2.6, x + 2.6, g + 9.7, g + 10.6, z - 2.4, z + 2.4, "#478652")
    b.box([x + 2.86, g + 4.1, z], [0.14, 7.6, 3.8], "#8a5a34", collide=False)
    b.box([x + 2.95, g + 6.3, z], [1.3, 1.3, 0.12], "#8a5a34", r=[0.0, PI2, 0.0], decal="rw_moon", collide=False)
    _keep(rect(x - 4.0, x + 5.0, z - 4.0, z + 4.0))
    for k, (x, z) in enumerate(((-346.6, -84.0), (-344.4, -82.2), (-346.2, -80.0), (-342.6, 84.0), (-341.0, 81.6), (-397.0, -62.0), (-397.2, -59.0))):
        b.cyl([x, g + 1.6, z], [2.6, 3.4, 2.6], ("#8a5a34", "#7a4a2e")[k % 2])
        for y in (0.7, 2.6):
            b.cyl([x, g + y, z], [2.72, 0.3, 2.72], IRON_DARK, material="metal", collide=False)
    # stumps, left from when this was all trees
    for x, z, r, h in ((-340.0, -96.0, 4.0, 2.0), (-343.0, 62.0, 4.6, 3.4), (-346.0, -52.0, 3.0, 1.9), (-339.0, 122.0, 3.6, 2.0), (-366.0, 30.0, 3.6, 2.6),
                       (-368.0, -34.0, 3.0, 3.2), (-341.0, 22.0, 3.0, 1.8)):
        _cut_stump(b, x, g, z, r, h, rng)
    # Blue, in a corral that could not hold him if he did not like it here
    x0, x1, z0, z1 = -397.0, -374.0, 15.0, 35.0
    for z in (z0, z1):
        for k in range(4):
            x = x0 + k * (x1 - x0) / 3.0
            b.box([x, g + 1.9, z], [0.9, 4.2, 0.9], TIMBER)
        for y in (1.5, 3.2):
            _box(b, x0, x1, g + y - 0.25, g + y + 0.25, z - 0.2, z + 0.2, "#a9713c")
    for z in (z0 + 6.6, z1 - 6.6):
        b.box([x1, g + 1.9, z], [0.9, 4.2, 0.9], TIMBER)
    for za, zb in ((z0, z0 + 6.6), (z1 - 6.6, z1)):
        for y in (1.5, 3.2):
            _box(b, x1 - 0.2, x1 + 0.2, g + y - 0.25, g + y + 0.25, za, zb, "#a9713c")
    _box(b, x0 + 1.0, x0 + 4.0, g - 0.2, g + 1.9, 20.0, 30.0, "#8a5a34", "rw_planks")
    _box(b, x0 + 1.4, x0 + 3.6, g + 1.9, g + 2.5, 20.4, 29.6, "#e8c84a")
    _park_sign(b, x1 + 3.6, g, 31.4, "THIS IS BLUE. HE IS FINE", "x+", 6.6, 2.5, 2.4)
    b.rig("rw_ox", -386.0, g, 25.0)
    _keep(rect(x0 - 2.0, x1 + 5.0, z0 - 1.0, z1 + 1.0))


def _cookhouse(b: ArenaArea, land: Forest, rng: random.Random) -> None:
    g = START_Y
    area = rect(-394.0, -354.0, 42.0, 80.0)
    x0, x1, z0, z1 = area
    start = len(b.parts)
    doors = {"x+": [(56.0, 66.0, g + 9.0)], "z-": [(-378.0, -369.0, g + 9.0)], "z+": [(-378.0, -369.0, g + 9.0)]}
    windows = {"x+": [(46.0, 52.0, g + 4.0, g + 8.6), (70.0, 76.0, g + 4.0, g + 8.6)],
               "z-": [(-390.0, -383.0, g + 4.0, g + 8.6), (-364.0, -358.0, g + 4.0, g + 8.6)],
               "z+": [(-390.0, -383.0, g + 4.0, g + 8.6), (-364.0, -358.0, g + 4.0, g + 8.6)]}
    building(b, area, g, 13.0, "#c8854a", t=1.4, roof_colour="#7a4a30", eave=2.0, floor_colour="", doors=doors, windows=windows,
             lights="")
    for part in b.parts[start:]:
        if part["c"] == "#c8854a":
            _skin(part, "rw_grain")
    for side, at, out, axis, u0, u1 in (("x-", x0, -1.0, "z", z0, z1), ("x+", x1, 1.0, "z", z0, z1), ("z-", z0, -1.0, "x", x0, x1),
                                        ("z+", z1, 1.0, "x", x0, x1)):
        cut = [(a, c, g - 1.0, hi) for a, c, hi in doors.get(side, ())] + list(windows.get(side, ()))
        if side == "x-":
            cut = [(57.7, 64.3, g - 1.0, g + 13.0)]          # (the chimney)
        _log_face(b, axis, at, out, u0, u1, g, g + 13.0, cut, 1.85)
    for k in range(5):
        inset = 3.7 * (k + 0.2)
        _box(b, x0 - 2.0, x1 + 2.0, g + 14.2 + k * 1.5, g + 15.7 + k * 1.5, z0 - 2.0 + inset, z1 + 2.0 - inset, ("#3f7a4a", "#478652")[k % 2],
             "rw_shakes")
    _box(b, x0 + 1.4, x1 - 1.4, g - 0.2, g + 0.24, z0 + 1.4, z1 - 1.4, "#d8b080", "rw_planks")
    # the range along the west wall, its chimney
    _box(b, x0 + 1.4, x0 + 6.0, g + 0.2, g + 3.8, 50.0, 72.0, IRON_DARK, material="metal")
    for k in range(3):
        _box(b, x0 + 6.0, x0 + 6.1, g + 0.9, g + 2.6, 52.4 + k * 7.0, 56.4 + k * 7.0, "#ff8a2a", material="neon", collide=False)
    for k in range(4):
        b.cyl([x0 + 3.6, g + 4.6, 52.6 + k * 5.6], [3.2, 1.6, 3.2], ("#c8d0d8", "#d8713a", "#c8d0d8", "#5a5f66")[k], material="metal")
    _box(b, x0 - 3.2, x0 + 0.8, g - 0.3, g + 27.0, 58.0, 64.0, "#a8553a", "rw_bricks")
    _box(b, x0 - 3.8, x0 + 1.4, g + 27.0, g + 28.2, 57.4, 64.6, "#8a4430")
    b.rig("rw_smoke", x0 - 1.2, g + 28.6, 61.0, s=1.5)
    # the long tables, benches either side, breakfast on them
    for tz in (52.0, 70.0):
        _box(b, -384.0, -358.0, g + 2.9, g + 3.4, tz - 1.8, tz + 1.8, "#b98450", "rw_planksx")
        for ux in (-381.0, -371.0, -361.0):
            _box(b, ux - 0.6, ux + 0.6, g + 0.24, g + 2.9, tz - 1.3, tz + 1.3, TIMBER)
        for s in (-1.0, 1.0):
            _box(b, -383.0, -359.0, g + 1.4, g + 1.9, tz + s * 3.0 - 0.7, tz + s * 3.0 + 0.7, "#a9713c")
            for ux in (-380.0, -362.0):
                _box(b, ux - 0.5, ux + 0.5, g + 0.24, g + 1.4, tz + s * 3.0 - 0.5, tz + s * 3.0 + 0.5, TIMBER)
        for k in range(5):
            ux = -381.0 + k * 5.0
            b.cyl([ux, g + 3.46, tz - 0.6], [1.9, 0.14, 1.9], "#f4f0e4", collide=False)
            b.cyl([ux, g + 3.64, tz - 0.6], [1.5, 0.3, 1.5], "#e0a552", collide=False)
    lantern(b, -372.0, g + 12.85, 52.0, WARM)
    lantern(b, -372.0, g + 12.85, 70.0, WARM)
    # beans, wall to wall
    for k in range(5):
        for m in range(2 if k % 2 else 3):
            b.cyl([x1 - 3.4 - k * 2.9, g + 1.35 + m * 2.2, z1 - 3.2], [2.6, 2.2, 2.6], ("#c8362a", "#2f6aa8", "#3f7a4a")[(k + m) % 3],
                  material="metal")
    _board(b, x1 - 9.2, g + 9.6, z1 - 1.4, 9.0, 2.2, "BEANS (AGAIN)", "z-", CREAM, RED, 0.2, False)
    _board(b, x1, g + 11.2, 61.0, 16.0, 2.6, "THE COOKHOUSE", "x+", PARK, ROUTED, 0.6, False)
    b.rig("rw_diners", -371.0, g + 0.24, 61.0, dz=9.0)
    b.rig("rw_dinnerbell", x1 + 4.0, g + 9.0, 70.6)
    b.box([x1 + 4.0, g + 5.4, 73.4], [0.9, 11.2, 0.9], TIMBER)
    b.box([x1 + 4.0, g + 10.4, 71.4], [0.7, 0.7, 4.6], TIMBER)
    _keep(rect(x0 - 4.0, x1 + 8.0, z0 - 5.0, z1 + 5.0))


# ---------------------------------------------------------------- the flume
def _flume(b: ArenaArea, land: Forest) -> None:
    """Water in a wooden gutter on stilts, all the way from a tank on the
    south ridge, over lane b, to the pond -- with a log in it whenever
    somebody up there lets one go.  You can walk down it, if you keep to the
    edge."""
    fx = FLUME_X
    pts = [(-98.0, 236.0, 35.4), (fx, 236.0, 30.0), (fx, 140.0, 25.4), (fx, 50.0, 7.6)]
    counts = (10, 8, 16)
    line = []
    for (ax, az, ay), (bx, bz, by), n in zip(pts, pts[1:], counts):
        for k in range(n):
            y = ay + (by - ay) * (k + 0.5) / n
            p = (ax + (bx - ax) * k / n, az + (bz - az) * k / n)
            q = (ax + (bx - ax) * (k + 1) / n, az + (bz - az) * (k + 1) / n)
            along = abs(bx - ax) > 1.0
            if along:
                xa, xb = q[0], p[0]
                turn = k == n - 1                    # (the corner: the near side opens to the north)
                _box(b, xa - (3.2 if turn else 0.0), xb, y - 0.7, y, 232.8, 239.2, PLANK, "rw_planksx")
                _box(b, xa + (3.2 if turn else 0.0), xb, y - 0.9, y + 1.7, 232.0, 232.8, "#a9713c")
                _box(b, xa - (3.2 if turn else 0.0), xb, y - 0.9, y + 1.7, 239.2, 240.0, "#a9713c")
                if turn:
                    _box(b, fx - 4.0, fx - 3.2, y - 0.9, y + 1.7, 232.0, 240.0, "#a9713c")
            else:
                za, zb = q[1], min(p[1], 232.0)
                if k == 0 and az > 200.0:
                    _box(b, fx - 3.2, fx + 3.2, y - 0.7, y, 232.0, 232.8, PLANK)
                _box(b, fx - 3.2, fx + 3.2, y - 0.7, y, za, zb, PLANK, "rw_planksz")
                for x in (fx - 3.6, fx + 3.6):
                    _box(b, x - 0.4, x + 0.4, y - 0.9, y + 1.7, za, zb, "#a9713c")
        for k in range(n + 1):
            f = k / float(n)
            line.append((ax + (bx - ax) * f, ay + (by - ay) * f, az + (bz - az) * f))
    # its stilts
    for (ax, az, ay), (bx, bz, by), n in zip(pts, pts[1:], (5, 6, 5)):
        for k in range(n):
            f = (k + 0.5) / n
            x, z, y = ax + (bx - ax) * f, az + (bz - az) * f, ay + (by - ay) * f
            if rails.distance_to(LANE_B, x, z) < 13.0:
                continue
            along = abs(bx - ax) > 1.0
            for s in (-1.0, 1.0):
                px, pz = (x, z + s * 2.9) if along else (x + s * 2.9, z)
                h = land.height(px, pz)
                if y - 1.6 - h > 0.6:
                    b.box([px, (h - 0.8 + y - 1.4) / 2.0, pz], [1.3, y - 1.4 - h + 0.8, 1.3], TIMBER)
            b.box([x, y - 1.15, z], [1.3, 0.9, 8.4] if along else [8.4, 0.9, 1.3], "#8a5a34")
            h = land.height(x, z)
            if y - h > 8.0:
                p0 = (x, h + 1.0, z - 2.9) if along else (x - 2.9, h + 1.0, z)
                q0 = (x, y - 2.0, z + 2.9) if along else (x + 2.9, y - 2.0, z)
                _beam(b, p0, q0, 0.7, "#8a5a34")
    # the tank it runs from, a deck round it, steps up from the ridge
    tx, tz = -88.0, 236.0
    h = land.height(tx, tz)
    _box(b, tx - 10.0, tx + 10.0, h - 0.6, 35.4, tz - 8.0, tz + 8.0, "#8a5a34", "rw_planks")
    for za, zb in ((tz - 5.4, tz - 4.4), (tz + 4.4, tz + 8.0)):
        for xa, xb in ((tx - 9.8, tx - 4.4), (tx + 4.4, tx + 9.0)) if za < tz else ((tx - 9.8, tx + 9.0),):
            _box(b, xa, xb, 35.4, 37.0, za, zb, "#a9713c", "rw_planks")
    _box(b, tx + 9.0, tx + 10.0, 35.4, 37.0, tz - 5.4, tz + 8.0, "#a9713c", "rw_planks")
    _box(b, tx - 9.8, tx + 8.9, 35.42, 35.85, tz - 4.3, tz + 4.3, WATER, alpha=0.7, material="glass", collide=False)
    hz = land.height(tx, tz - 18.0)
    if 35.4 - hz > 0.4:
        flight(b, "z", tz - 8.0 - (35.4 - hz) * 1.6, tz - 8.0, tx - 4.4, tx + 4.4, hz, 35.4, "#a9713c", fill=hz - 0.8, rise=1.3)
    _park_sign(b, tx - 12.0, land.height(tx - 12.0, tz - 14.0), tz - 14.0, "FLUME. LOGS HAVE RIGHT OF WAY", "z-", 9.0, 2.8)
    b.rig("rw_flume", fx, 25.0, 150.0, pts=[b.at(*p) for p in line])
    b.mark("perch", fx, 25.8, 164.0)


def _bath(b: ArenaArea, land: Forest) -> None:
    """A hot spring nobody owns up to using.  The towel says B.F."""
    x, z = BATH
    y = BATH_Y
    rng = random.Random(0xBF)
    cells = {(i, j) for i, j, px, pz in land.cells(rect(x - 16.0, x + 16.0, z - 16.0, z + 16.0)) if land.top(i, j) < y - 1.0}
    _extrude(b, land.x0, land.z0, land.cell, cells, y - 0.9, y - 0.6, "#5fe0d8", alpha=0.66, material="glass", collide=False)
    for k in range(15):
        a = k * math.tau / 15.0
        if 0.5 < a < 1.2:
            continue
        r = 14.6 + rng.uniform(-0.4, 1.6)
        _rock(b, x + math.cos(a) * r, y, z + math.sin(a) * r, rng.uniform(1.2, 2.0), rng)
    # the washing line, between two posts
    for dx in (-8.0, 8.0):
        b.box([x + dx, y + 4.2, z - 20.4], [0.8, 8.6, 0.8], TIMBER)
    _rope(b, (x - 8.0, y + 8.0, z - 20.4), (x + 8.0, y + 8.0, z - 20.4), 0.16)
    # his back brush: most of a pine
    _beam(b, (x + 17.0, y, z + 3.0), (x + 21.0, y + 13.0, z + 6.0), 0.9, PLANK)
    b.box([x + 21.2, y + 14.4, z + 6.2], [3.0, 6.0, 1.6], LEAF[1], r=[0.0, 0.8, -0.3], collide=False)
    b.rig("rw_bigfoot", x, y - 0.6, z, line_p=[x, y + 8.0, z - 20.4])
    _park_sign(b, x + 19.0, land.height(x + 19.0, z - 13.0), z - 13.0, "OCCUPIED", "x+", 7.0, 2.6)
    # his footprints, coming up from the yard
    for k in range(7):
        fx, fz = -331.0 - k * 4.6, 180.0 + k * 3.4 + (1.5 if k % 2 else -1.5)
        h = land.height(fx, fz)
        if abs(land.height(fx - 2.4, fz) - h) > 0.1 or abs(land.height(fx + 2.4, fz) - h) > 0.1:
            continue
        b.box([fx, h + 0.04, fz], [4.4, 0.08, 1.9], "#5a3a24", r=[0.0, -0.62, 0.0], collide=False)
        for m in range(4):
            b.box([fx - 2.2 + 0.12 * m, h + 0.05, fz + 1.55 - m * 0.62 + (0.9 if m < 1 else 0.6)], [0.7, 0.08, 0.5], "#5a3a24",
                  r=[0.0, -0.62, 0.0], collide=False)
    _keep(rect(x - 27.0, x + 27.0, z - 27.0, z + 27.0))


# ============================================================= the middle
HISTORY = ("A CONE FALLS", "RAIN", "MORE RAIN", "YEAR ONE. QUIET", "1066. STILL QUIET", "1492. NOBODY CAME BY",
           "1666. HOT SUMMER", "1812. AN OWL", "1893. THE RAILWAY", "NOW: YOU")


def _stump(b: ArenaArea, land: Forest) -> None:
    """The Great Stump, in its meadow: a floor sixty across for the camp's
    square dance, its rings labelled with what they saw, out to the last
    one.  And beside it, behind a velvet rope, the smallest redwood in the
    forest."""
    x, z, r = STUMP
    g, top = STUMP_Y, STUMP_TOP
    c = 4.0
    rng = random.Random(0x3600)
    core = _disc(r, c)
    _extrude(b, x, z, c, core, g - 1.0, top - 0.5, BARK_DEEP)
    _extrude(b, x, z, c, core, top - 0.5, top, SAP)
    _ribs(b, x, z, c, core, lambda px, pz, _a: None if abs(pz) < 5.0 else (g - 0.8, top - rng.uniform(0.2, 2.2)), BARK, rng,
          depth=(0.5, 2.0))
    for k, (rr, tone) in enumerate(((27.0, HEART), (24.4, SAP), (20.6, "#e2a765"), (16.4, SAP), (12.0, "#d98a4a"), (7.0, SAP),
                                    (3.0, "#c67c40"))):
        b.cyl([x, top + 0.02 + 0.02 * k, z], [2.0 * rr, 0.05 + 0.02 * k, 2.0 * rr], tone, r=[0.0, 0.13, 0.0], collide=False)
    e = _extent(core, c)
    for s in (-1.0, 1.0):
        flight(b, "x", x + s * (e + 9.0), x + s * e, z - 4.4, z + 4.4, g, top, "#a9713c", fill=g - 0.4, rise=1.25)
    # what the rings saw, from the heart out to the bark
    for k, text in enumerate(HISTORY):
        px = x - 1.0 + k * 2.94
        b.box([px, top + 0.62, z + 8.2], [2.7, 1.5, 0.14], PARK, r=[-1.05, 0.0, 0.0], collide=False,
              decal=sign_decal(text, PARK if k < 9 else RED, ROUTED if k < 9 else "#ffffff", 1.8))
        b.box([px, top + 0.32, z + 8.0], [0.2, 0.7, 0.2], TIMBER, r=[0.0, 0.4, 0.0], collide=False)
    # lamp poles round it, and the band's corner
    poles = []
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            px, pz = x + sx * 21.0, z + sz * 17.6
            b.box([px, top + 6.5, pz], [0.8, 13.0, 0.8], TIMBER)
            poles.append(b.at(px, top + 12.8, pz))
    _box(b, x - 7.0, x + 7.0, top, top + 1.6, z - 26.0, z - 19.0, "#a9713c", "rw_planks")
    for px, pz, h in ((-5.0, -21.0, 2.8), (4.8, -23.6, 2.4), (6.0, -20.4, 1.5)):
        b.cyl([x + px, top + 1.6 + h / 2.0, z + pz], [2.4, h, 2.4], "#8a5a34")
    b.rig("rw_dance", x - 2.0, top + 0.1, z - 5.0, band_p=[x, top + 1.6, z - 22.6], strings=poles)
    _park_sign(b, x - 40.0, land.height(x - 40.0, z + 13.0), z + 13.0, "THE GREAT STUMP. DANCING NIGHTLY", "x-", 9.4, 3.0)
    # the sapling
    sx, sz = 26.0, -214.0
    sg = land.height(sx, sz)
    b.cyl([sx, sg + 0.3, sz], [3.0, 0.7, 3.0], "#8a5a3a")
    b.box([sx, sg + 1.1, sz], [0.14, 1.1, 0.14], BARK[1], r=[0.0, 0.3, 0.0], collide=False)
    for k in range(3):
        b.box([sx, sg + 1.05 + k * 0.33, sz], [0.9 - k * 0.24, 0.16, 0.9 - k * 0.24], LEAF[3], r=[0.0, 0.3 + k * 0.5, 0.0], collide=False)
    corners = ((-4.0, -4.0), (4.0, -4.0), (4.0, 4.0), (-4.0, 4.0))
    for k, (dx, dz) in enumerate(corners):
        b.cyl([sx + dx, sg + 1.4, sz + dz], [0.5, 2.8, 0.5], BRASS, material="metal")
        b.sphere([sx + dx, sg + 3.0, sz + dz], [0.8, 0.8, 0.8], BRASS, material="metal", collide=False)
        nx, nz = corners[(k + 1) % 4]
        mid = (sx + (dx + nx) / 2.0, sg + 1.9, sz + (dz + nz) / 2.0)
        _rope(b, (sx + dx, sg + 2.6, sz + dz), mid, 0.34, "#a8202e")
        _rope(b, mid, (sx + nx, sg + 2.6, sz + nz), 0.34, "#a8202e")
    _park_sign(b, sx, sg, sz + 7.0, "DO NOT RUSH IT", "z+", 7.0, 2.2, 2.4)
    b.rig("rw_sapling", sx, sg + 1.4, sz)
    _keep(rect(x - 40.0, x + 40.0, z - 36.0, z + 40.0))


# a window of amber, one letter to a pane, as you see it from the nave
WINDOW = ("....ooo....",
          "...oYYYo...",
          "..oYYYYYo..",
          "..oYYGYYo..",
          ".oaYGGGYao.",
          ".oaaGGGaao.",
          "oaaGGGGGaao",
          "oaaaGGGaaao",
          "oaaGGGGGaao",
          "obGGGGGGGbo",
          "obbbGRGbbbo",
          "obbGGRGGbbo",
          "obbbbRbbbbo",
          "ogggbRbgggo",
          "ogggggggggo")
PANES = {"o": "#8a3a12", "Y": "#ffe45a", "a": "#ff9a1e", "b": "#ff7a2a", "G": "#5fc83a", "R": "#c8442a", "g": "#e8c02a"}


def _grove(b: ArenaArea, land: Forest) -> None:
    """The Cathedral Grove: two rows of young giants somebody planted eight
    hundred years ago and then, presumably, went to lunch.  Their boughs meet
    overhead; at one end the wind plays the Wind Organ, at the other the
    morning comes through a window of amber."""
    x0, x1, z0, z1 = GROVE
    g = GROVE_Y
    zc = (z0 + z1) / 2.0
    rng = random.Random(0x6A0)
    tall = 46.0
    cols = [x0 + 6.0 + k * 13.6 for k in range(6)]
    _box(b, x0 + 6.0, x1 - 2.0, g - 0.3, g + 0.1, zc - 2.6, zc + 2.6, "#b8323a", collide=False)
    for s in (-1.0, 1.0):
        pz = zc + s * 13.4
        for k, px in enumerate(cols):
            b.box([px, g + 0.9, pz], [6.8, 2.0, 6.8], MOSS_DARK, studs=True)
            b.box([px, g + 2.4, pz], [5.8, 1.2, 5.8], BARK[2])
            b.box([px, g + tall / 2.0, pz], [4.4, tall, 4.4], BARK_DEEP)
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                t = rng.uniform(0.4, 0.9)
                h = tall - rng.uniform(0.0, 9.0)
                _skin(b.box([px + dx * (2.2 + t / 2.0), g + 2.6 + h / 2.0, pz + dz * (2.2 + t / 2.0)],
                            [t if dx else 3.4, h, 3.4 if dx else t], BARK[rng.randrange(4)]), "rw_bark")
            # the vault: over the nave to its twin, and along to the next
            _skin_last(b, _beam, (px, g + tall - 3.0, pz), (px, g + tall + 13.0, zc), 2.6, BARK[k % 4], 2.0)
            if k:
                a = (cols[k - 1], g + tall - 5.0, pz)
                peak = ((px + cols[k - 1]) / 2.0, g + tall + 4.0, pz)
                _beam(b, a, peak, 1.8, BARK[1], 1.6)
                _beam(b, peak, (px, g + tall - 5.0, pz), 1.8, BARK[1], 1.6)
            # boughs beyond, and between the ribs with gaps for the light
            b.box([px + rng.uniform(-2.0, 2.0), g + tall + 3.0 + rng.uniform(-3.0, 4.0), pz + s * 9.0], [19.0, 5.0, 15.0], LEAF[k % 4],
                  r=[0.0, rng.uniform(-0.5, 0.5), s * -0.3], collide=False)
            if k % 2 == (1 if s > 0 else 0):
                b.box([px + 6.8, g + tall + 9.0, zc + s * 6.4], [11.0, 3.4, 9.0], LEAF[(k + 1) % 4], r=[s * 0.5, 0.3 * s, 0.0],
                      collide=False)
    # the window: panes of amber three across, leaded in bark
    px = x1 + 0.4
    w, h = 2.5, 2.6
    n = len(WINDOW[0])
    base = g + 4.0
    for row, line in enumerate(WINDOW):
        y1 = base + (len(WINDOW) - row) * h
        k = 0
        while k < n:
            m = k
            while m + 1 < n and line[m + 1] == line[k]:
                m += 1
            if line[k] != ".":
                za, zb = zc + (k - n / 2.0) * w, zc + (m + 1 - n / 2.0) * w
                lead = line[k] == "o"
                t = 0.7 if lead else 0.3
                _box(b, px - t, px + t, y1 - h, y1, za, zb, PANES[line[k]], "" if not lead else "rw_grain",
                     material="" if lead else "neon")
            k = m + 1
    _box(b, px - 1.4, px + 1.4, g - 0.4, base, zc - 15.0, zc + 15.0, BARK[2], "rw_bark")
    for s in (-1.0, 1.0):
        _box(b, px - 1.2, px + 1.2, g - 0.4, base + 24.0, zc + s * (n * w / 2.0) + min(0.0, s * 1.9), zc + s * (n * w / 2.0) + max(0.0, s * 1.9),
             BARK[0], "rw_bark")
    # pews, and an aisle between them
    for k in range(5):
        for s in (-1.0, 1.0):
            _bench(b, x0 + 25.0 + k * 9.6, g, zc + s * 7.4, "z")
    b.box([x1 - 8.0, g + 1.7, zc], [2.6, 3.4, 2.6], "#a9713c")
    b.box([x1 - 8.0, g + 3.6, zc], [3.6, 0.5, 3.4], HEART)
    # the Wind Organ: hollow logs, stood on end, tallest in the middle
    pipes = []
    for k in range(9):
        pz = zc + (k - 4) * 2.3
        ph = 27.0 - abs(k - 4) * 3.9
        b.cyl([x0 + 1.6, g + 3.4 + ph / 2.0, pz], [2.1, ph, 2.1], (BARK[1], "#e0905a", BARK[3])[k % 3])
        b.cyl([x0 + 1.6, g + 3.4 + ph + 0.15, pz], [2.4, 0.5, 2.4], BRASS, material="metal", collide=False)
        b.box([x0 + 2.72, g + 6.2, pz], [0.12, 1.5, 1.1], INK, collide=False)
        pipes.append(b.at(x0 + 1.6, g + 3.8 + ph, pz))
    _box(b, x0 - 0.6, x0 + 3.8, g - 0.2, g + 3.4, zc - 11.0, zc + 11.0, "#8a5a34", "rw_planks")
    _box(b, x0 + 3.8, x0 + 6.0, g - 0.2, g + 2.6, zc - 3.4, zc + 3.4, "#a9713c", "rw_grain")
    _box(b, x0 + 4.4, x0 + 6.4, g + 2.6, g + 2.85, zc - 3.0, zc + 3.0, "#f6f0e0")
    _box(b, x0 + 9.0, x0 + 10.6, g, g + 1.5, zc - 1.6, zc + 1.6, "#8a5a34")
    b.rig("rw_organ", x0 + 1.6, g, zc, pipes=pipes, seat_p=[x0 + 9.8, g + 1.5, zc], aim_p=[x0 + 5.6, g + 3.0, zc])
    b.rig("rw_lightfall", x1, g + 0.14, zc, h=39.0, reach=46.0)
    _park_sign(b, x0 - 10.0, land.height(x0 - 10.0, zc - 12.0), zc - 12.0, "CATHEDRAL GROVE. HATS OFF, SAWS OFF", "x-", 9.4, 3.0)
    b.mark("perch", x1 - 6.0, g, zc + 16.0)
    _keep(rect(x0 - 8.0, x1 + 8.0, z0 - 4.0, z1 + 4.0))


def _garden(b: ArenaArea, land: Forest) -> None:
    """The Burl Garden: a carver lives in a burl the size of a house, and
    everything he has ever carved stands outside looking at you."""
    g = GARDEN_Y
    rng = random.Random(0xB01)
    x, z = 0.0, 208.0
    c = 3.0
    ring = _disc(15.0, c)
    room = _disc(11.4, c)
    door = {q for q in ring - room if abs(_mid(q[0], q[1], c)[0]) < 3.1 and q[1] < 0}
    panes = {q for q in ring - room if abs(_mid(q[0], q[1], c)[1]) < 3.1}
    _extrude(b, x, z, c, ring - room - door, g - 0.4, g + 3.2, BARK[1], skin="rw_burl")
    _extrude(b, x, z, c, ring - room - door - panes, g + 3.2, g + 7.8, BARK[1], skin="rw_burl")
    _extrude(b, x, z, c, ring - room - door, g + 7.8, g + 9.4, BARK[1], skin="rw_burl")
    _extrude(b, x, z, c, ring - room, g + 9.4, g + 11.6, BARK[0], skin="rw_burl")
    for r, ya, yb, tone in ((13.8, 11.6, 14.4, BARK[3]), (11.0, 14.4, 16.8, BARK[1]), (7.4, 16.8, 18.6, BARK[0])):
        _extrude(b, x, z, c, _disc(r, c), g + ya, g + yb, tone, skin="rw_burl")
    # lumps on it, the way burls have lumps
    for k in range(13):
        a = k * math.tau / 13.0 + 0.2
        if abs(math.cos(a)) < 0.3 and math.sin(a) < 0.0:
            continue
        r, y, s = 14.6, g + rng.uniform(9.0, 13.6), rng.uniform(3.0, 5.6)
        _skin(b.box([x + math.cos(a) * r, y, z + math.sin(a) * r], [s, s * 0.8, s], BARK[k % 4]), "rw_burl")
    b.cyl([x + 6.0, g + 20.6, z + 3.0], [2.2, 5.0, 2.2], "#8f9a94")
    b.rig("rw_smoke", x + 6.0, g + 23.4, z + 3.0, s=0.9)
    _extrude(b, x, z, c, room, g - 0.2, g + 0.12, "#e0b070", skin="rw_planks", collide=False)
    lantern(b, x, g + 11.45, z, WARM)
    lantern(b, x, g + 9.3, z - 13.4, WARM)
    _board(b, x, g + 10.6, z - 15.1, 11.0, 2.2, "BURLS BY APPOINTMENT", "z-", PARK, ROUTED, 0.6, False)
    # his bench, and what he is half way through
    _box(b, x - 7.0, x + 1.0, g + 0.1, g + 3.0, z + 5.6, z + 8.4, "#8a5a34", "rw_planks")
    b.box([x + 5.4, g + 1.2, z + 3.4], [4.4, 2.4, 4.4], "#8a5a34")
    b.box([x + 5.4, g + 3.7, z + 3.4], [3.0, 2.7, 2.8], HEART)
    b.box([x + 5.4, g + 3.3, z + 1.7], [1.5, 1.1, 1.0], SAP)
    for sx in (-1.0, 1.0):
        b.box([x + 5.4 + sx * 1.0, g + 5.3, z + 3.6], [0.9, 0.8, 0.7], HEART)
    for k in range(5):
        b.box([x - 6.2 + k * 1.5, g + 3.9, z + 8.1], [0.2, 1.7, 0.2], "#c8d0d8", r=[0.0, 0.3, 0.12 * (k - 2)], material="metal",
              collide=False)
    for k in range(9):
        a, r = rng.uniform(0.0, 6.28), rng.uniform(2.0, 9.0)
        b.box([x + math.cos(a) * r, g + 0.16, z + math.sin(a) * r], [0.9, 0.08, 0.3], SAP, r=[0.0, a, 0.0], collide=False)
    b.rig("rw_carver", x + 1.6, g + 0.12, z + 3.6, aim_p=[x + 3.9, g + 3.6, z + 3.0])
    # the carvings, on their plinths, in pairs down either side
    heads = []
    for kind, px, pz, face in (("bear", -19.0, 170.0, 1.0), ("owl", 19.0, 170.0, -1.0), ("elk", -38.0, 184.0, 1.0),
                               ("eagle", 38.0, 184.0, -1.0), ("squirrel", -24.0, 194.0, 1.0), ("salmon", 24.0, 194.0, -1.0)):
        heads.append(_carving(b, kind, px, g, pz, face))
    b.rig("rw_heads", 0.0, g + 6.0, 184.0, heads=heads)
    # box hedges, clipped square: cover, if you crouch
    for sx in (-1.0, 1.0):
        for xa, xb, za, zb in ((10.0, 12.6, 160.0, 178.0), (12.6, 28.0, 160.0, 162.6), (30.0, 32.6, 168.0, 180.0),
                               (12.0, 26.0, 184.0, 186.6), (44.0, 46.6, 164.0, 200.0), (28.0, 44.0, 197.4, 200.0)):
            _box(b, min(sx * xa, sx * xb), max(sx * xa, sx * xb), g - 0.2, g + 3.4, za, zb, LEAF[1], studs=True)
        for k in range(4):
            _flowers(b, sx * (17.0 + k * 3.4), g, 165.6, ("#ff6fae", "#ffd23a", "#ffffff", "#ff8a3a")[k], rng)
    for s in (-1.0, 1.0):                            # a gate either side
        px = s * 54.0
        for dz in (-5.0, 5.0):
            b.box([px, g + 5.0, 190.0 + dz], [1.6, 10.6, 1.6], BARK[1])
        b.box([px, g + 10.8, 190.0], [2.0, 1.6, 14.0], BARK[0])
        _board(b, px + s * 1.0, g + 12.8, 190.0, 11.0, 2.4, "THE BURL GARDEN", "x+" if s > 0 else "x-", PARK, ROUTED, 0.5, False)
    _keep(rect(GARDEN[0] - 2.0, GARDEN[1] + 2.0, GARDEN[2], GARDEN[3] + 4.0))


def _carving(b: ArenaArea, kind: str, x: float, g: float, z: float, face: float) -> List[Any]:
    """One of the carver's beasts, bodies in redwood, chisel-flat; its head
    is drawn by the client, and turns when it thinks you are not looking."""
    b.box([x, g + 0.9, z], [6.4, 2.0, 6.4], "#8f9a94")
    b.box([x, g + 2.1, z], [5.4, 0.5, 5.4], "#a9b4ae")
    y = g + 2.35

    def bx(dx, dy, dz, sx, sy, sz, tone=HEART):
        _skin(b.box([x + face * dx, y + dy, z + dz], [sx, sy, sz], tone), "rw_grain")
    if kind == "bear":
        bx(0.0, 2.8, 0.0, 3.6, 5.6, 3.8)
        bx(1.4, 3.6, 1.9, 1.2, 2.8, 1.1, BARK[3])
        bx(1.4, 3.6, -1.9, 1.2, 2.8, 1.1, BARK[3])
        bx(0.68, 0.6, 1.4, 2.4, 1.2, 1.5, BARK[3])
        bx(0.68, 0.6, -1.4, 2.4, 1.2, 1.5, BARK[3])
        return ["bear", b.at(x, y + 6.9, z), face]
    if kind == "owl":
        bx(0.0, 2.6, 0.0, 3.4, 5.2, 4.0)
        bx(-0.3, 2.6, 2.2, 2.6, 4.4, 0.8, BARK[3])
        bx(-0.3, 2.6, -2.2, 2.6, 4.4, 0.8, BARK[3])
        return ["owl", b.at(x, y + 6.6, z), face]
    if kind == "elk":
        for dx in (-1.5, 1.5):
            for dz in (-0.8, 0.8):
                bx(dx, 1.7, dz, 0.7, 3.4, 0.7, BARK[3])
        bx(0.0, 4.5, 0.0, 4.8, 2.6, 2.3)
        bx(2.4, 6.2, 0.0, 1.2, 2.6, 1.3)
        return ["elk", b.at(x + face * 2.9, y + 8.2, z), face]
    if kind == "eagle":
        bx(0.0, 1.6, 0.0, 1.6, 3.2, 1.6, BARK[3])
        bx(0.0, 4.6, 0.0, 2.6, 3.6, 2.4)
        bx(-0.5, 5.8, 3.0, 1.0, 3.4, 3.8, BARK[3])
        bx(-0.5, 5.8, -3.0, 1.0, 3.4, 3.8, BARK[3])
        return ["eagle", b.at(x + face * 0.4, y + 7.5, z), face]
    if kind == "squirrel":
        bx(0.2, 2.0, 0.0, 2.6, 4.0, 2.6)
        bx(-2.0, 3.2, 0.0, 1.4, 6.0, 1.8, BARK[3])
        bx(-1.4, 6.6, 0.0, 2.4, 1.4, 1.8, BARK[3])
        bx(1.9, 2.6, 0.0, 1.1, 1.3, 1.2, "#7a4a24")
        return ["squirrel", b.at(x + face * 0.5, y + 5.1, z), face]
    bx(0.0, 0.8, 0.0, 2.4, 1.6, 2.4, "#6fb8c8")
    bx(0.0, 3.0, 0.0, 1.6, 3.4, 1.4, "#e88a6a")
    bx(0.3, 5.8, 0.0, 1.8, 2.8, 1.5, "#e88a6a")
    bx(-0.6, 1.4, 0.0, 2.4, 1.0, 0.7, "#c86a4a")
    return ["salmon", b.at(x + face * 0.8, y + 7.9, z), face]


def _axe_yard(b: ArenaArea, land: Forest) -> None:
    """The Axe Yard: targets, poles to race up, a crowd on the bank, and the
    Splinter Ward for afterwards."""
    x0, x1, z0, z1 = AXES
    g = AXES_Y
    rng = random.Random(0xA7E)
    # three targets against the west bank, painted ends of the biggest logs
    marks = []
    for k in range(3):
        pz = z0 + 9.0 + k * 11.0
        _box(b, x0 + 2.0, x0 + 4.6, g - 0.3, g + 9.6, pz - 4.2, pz + 4.2, BARK[k], "rw_bark")
        b.box([x0 + 4.7, g + 5.2, pz], [7.6, 7.6, 0.3], SAP, r=[0.0, PI2, 0.0], decal="rw_target")
        marks.append(b.at(x0 + 4.9, g + 5.2, pz))
        _box(b, x0 + 27.4, x0 + 28.2, g, g + 0.3, pz - 3.6, pz + 3.6, "#f4f0e4", collide=False)
    b.rig("rw_axes", x0 + 28.0, g, z0 + 20.0, marks=marks)
    # two poles to climb, a bell on each
    for k, px in enumerate((x0 + 42.0, x0 + 54.0)):
        b.cyl([px, g + 22.0, z0 + 12.0], [2.6, 44.6, 2.6], BARK[3])
        for m in range(4):
            b.cyl([px, g + 8.0 + m * 10.0, z0 + 12.0], [2.8, 0.7, 2.8], RED if k else BLUE)
        b.box([px, g + 45.4, z0 + 12.0], [1.5, 1.6, 1.5], BRASS, material="metal")
    b.rig("rw_climb", x0 + 48.0, g, z0 + 12.0, dx=6.0, h=42.0)
    # the log everybody saws, on its cradle
    _log(b, "x", x0 + 34.0, x0 + 50.0, z0 + 30.0, g + 1.6, 3.6, rng)
    for dx in (37.0, 47.0):
        _box(b, x0 + dx - 0.7, x0 + dx + 0.7, g - 0.2, g + 1.7, z0 + 27.6, z0 + 32.4, TIMBER)
    b.rig("rw_sawduo", x0 + 42.0, g, z0 + 30.0)
    # the bank: five tiers of split logs, and the crowd on them
    seats = []
    for k in range(5):
        za = z1 - 9.6 + k * 3.6
        _box(b, x0 + 12.0, x0 + 60.0, g - 0.3, g + 1.7 * (k + 1), za, za + 3.6, ("#a9713c", "#b98450")[k % 2], "rw_planksx")
        for m in range(9):
            if rng.random() < 0.72:
                seats.append(b.at(x0 + 15.0 + m * 5.2 + rng.uniform(-0.8, 0.8), g + 1.7 * (k + 1), za + 1.9))
    b.rig("rw_crowd", x0 + 36.0, g + 6.0, z1 - 2.0, seats=seats, yaw=PI2 * 2.0)
    # the board over the gate on the line's side
    for dx in (-9.0, 9.0):
        b.box([138.0 + dx, g + 6.6, z0 - 1.0], [1.6, 13.8, 1.6], BARK[1])
    b.box([138.0, g + 13.8, z0 - 1.0], [21.0, 1.5, 2.0], BARK[0])
    _board(b, 138.0, g + 11.5, z0 - 1.0, 15.6, 3.2, "THE AXE YARD", "z-", PARK, ROUTED, 0.5, False)
    _board(b, 138.0, g + 11.5, z0 - 1.0, 15.6, 3.2, "MIND YOUR HAT", "z+", PARK, ROUTED, 0.5, False)
    # the Splinter Ward
    wx, wz = x1 - 7.0, z0 + 28.0
    area = rect(wx - 8.0, wx + 8.0, wz - 9.0, wz + 9.0)
    building(b, area, g, 9.4, "#f2efe6", t=0.9, roof_colour="#c8362a", roof_t=0.8, eave=1.2,
             doors={"x-": [(wz - 3.2, wz + 3.2, g + 8.0)]},
             windows={"z-": [(wx - 3.0, wx + 3.0, g + 3.4, g + 7.4)], "z+": [(wx - 3.0, wx + 3.0, g + 3.4, g + 7.4)]}, lights="")
    gable(b, area, g + 10.2, "#c8362a", "z", 3, 1.4, 0.6)
    _box(b, area[0] + 0.9, area[1] - 0.9, g - 0.2, g + 0.14, area[2] + 0.9, area[3] - 0.9, "#d8e4e0", "rw_planks", collide=False)
    _box(b, wx - 0.6, wx + 0.6, g + 9.1, g + 9.42, wz - 5.0, wz + 5.0, "#f4fff8", material="neon", collide=False)
    _board(b, area[0], g + 8.7, wz, 11.0, 1.6, "THE SPLINTER WARD", "x-", "#f2efe6", RED, 0.4, False)
    _box(b, wx + 1.0, wx + 6.8, g + 1.4, g + 2.2, wz - 7.6, wz - 4.4, "#ffffff")
    _box(b, wx + 1.4, wx + 6.4, g + 0.1, g + 1.4, wz - 7.2, wz - 4.8, "#8fa8b0", material="metal")
    _box(b, wx + 2.0, wx + 7.0, g, g + 3.0, wz + 5.6, wz + 7.9, "#8a5a34", "rw_planks")
    b.cyl([wx + 4.2, g + 3.8, wz + 6.8], [1.5, 1.6, 1.5], "#bfe4ee", alpha=0.6, material="glass", collide=False)
    for k in range(4):
        b.box([wx + 4.0 + k * 0.16, g + 3.6 + k * 0.1, wz + 6.7], [0.1, 1.3, 0.1], HEART, r=[0.3 * k - 0.5, 0.4 * k, 0.4], collide=False)
    # tweezers, for a splinter off one of these
    for s in (-1.0, 1.0):
        _beam(b, (wx + 7.0, g + 8.6, wz + s * 0.2), (wx + 6.8, g + 1.0, wz + s * 1.5), 0.4, "#c8d0d8", 0.8, material="metal")
    _keep(rect(x0 - 2.0, x1 + 4.0, z0 - 3.0, z1 + 12.0))


# ================================================================ below
def _caverns(b: ArenaArea, land: Forest) -> None:
    """The Root Caverns: Old Hush's great root comes down through the middle
    of its chamber with light going slowly up it, a beat at a time; lesser
    roots stand round it like the pillars of a hall; there are mushrooms to
    read by, a pool, crystals; and east of it the mushroom hall, where the
    roof fell in and the biggest of them have grown up to the hole."""
    g = CAVE_Y
    rng = random.Random(0xCA7E)
    # the heart root
    c = 3.0
    for r, y0, y1, tone in ((8.6, g - 0.3, g + 1.6, BARK[2]), (7.0, g + 1.6, g + 3.4, BARK[0]), (5.4, g + 3.4, 15.6, BARK_DEEP),
                            (7.2, 15.6, 19.4, BARK[2])):
        _extrude(b, 0.0, 0.0, c, _disc(r, c), y0, y1, tone)
    _ribs(b, 0.0, 0.0, c, _disc(5.4, c), lambda px, pz, _a: (g + 3.0, 15.8), BARK, rng, depth=(0.3, 0.7))
    # roots running out from it over the floor, low enough to step across
    spokes = []
    for k in range(8):
        a = k * math.tau / 8.0 + 0.22
        ca, sa = math.cos(a), math.sin(a)
        r1 = rng.uniform(24.0, 33.0)
        _beam(b, (ca * 7.0, g + 0.7, sa * 7.0), (ca * r1, g + 0.1, sa * r1 * 0.84), 1.5, BARK[k % 4], 1.0)
        spokes.append(b.at(ca * r1, g + 0.3, sa * r1 * 0.84))
    b.rig("rw_heart", 0.0, g, 0.0, r=5.9, h=13.0, spokes=spokes)
    # the pillars
    for px, pz, w in ((-27.0, -21.0, 5.0), (27.0, -21.0, 4.4), (-27.0, 21.0, 4.4), (27.0, 21.0, 5.0), (-42.0, -10.4, 3.4), (42.0, 10.4, 3.4),
                      (-13.0, 30.0, 3.4), (13.0, -30.0, 3.4), (88.0, -15.0, 4.0), (88.0, 15.0, 4.0), (126.0, 14.4, 3.6), (126.0, -14.4, 3.6)):
        cave = land.cave.get(land.at(px, pz))
        if not cave:
            continue
        f, top = cave
        b.box([px, (f + top) / 2.0, pz], [w, top - f + 0.6, w], BARK_DEEP)
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            t = rng.uniform(0.4, 1.0)
            _skin(b.box([px + dx * (w / 2.0 + t / 2.0), (f + top) / 2.0, pz + dz * (w / 2.0 + t / 2.0)],
                        [t if dx else w * 0.8, top - f + 0.4, w * 0.8 if dx else t], BARK[rng.randrange(4)]), "rw_bark")
        b.box([px, f + 0.5, pz], [w + 3.4, 1.2, w + 3.4], BARK[2])
        b.box([px, top - 0.8, pz], [w + 3.0, 1.8, w + 3.0], BARK[2])
    # light: strips of glowing moss along the feet of the walls, lamps where people hung them
    for px in (-122.0, -104.0, -84.0):
        for s in (-1.0, 1.0):
            _box(b, px - 5.0, px + 5.0, g + 0.02, g + 0.5, s * 9.9 - 0.3, s * 9.9 + 0.12, GLOW_GREEN, material="neon", collide=False)
        lantern(b, px + 8.0, 16.95, 0.0, WARM)
    for px in (72.0, 150.0, 170.0, 188.0):
        cz = 5.0 * math.sin(px / 24.0)
        cave = land.cave.get(land.at(px, cz))
        if cave:
            lantern(b, px, cave[1] - 0.05, cz, WARM)
    for s in (-1.0, 1.0):
        for z in (54.0, 68.0, 82.0, 98.0):
            cave = land.cave.get(land.at(0.0, s * z))
            if cave:
                lantern(b, 2.0, cave[1] - 0.05, s * z, GLOW)
    # mushrooms: small ones to read by, in rings and corners
    spots = [(-34.0, 12.0), (-20.0, -33.0), (20.0, 33.0), (36.0, -11.0), (-48.0, 3.0), (47.0, -4.0), (-8.0, -24.0), (9.0, 24.0),
             (-68.0, -7.0), (-96.0, 7.4), (-118.0, -7.2), (84.0, -20.0), (94.0, 21.0), (120.0, 20.0), (128.0, -4.0), (88.0, 4.0),
             (158.0, -4.0), (178.0, 10.0), (6.0, -60.0), (-6.0, 62.0), (6.6, 90.0), (-6.6, -92.0)]
    for k, (px, pz) in enumerate(spots):
        cell = land.at(px, pz)
        cave = land.cave.get(cell)
        if not cave:
            continue
        s = rng.uniform(1.0, 2.0)
        _mushroom(b, px, cave[0], pz, s, (GLOW, "#ff8ad8", GLOW_GREEN, "#8fa8ff")[k % 4], glow=True)
        _mushroom(b, px + 1.9, cave[0], pz + rng.uniform(-1.6, 1.6), s * 0.56, (GLOW, "#ff8ad8", GLOW_GREEN, "#8fa8ff")[k % 4], glow=True)
    # crystals, where the water comes in
    for px, pz, tone in ((-38.0, -26.0, "#7fe8ff"), (38.0, 26.0, "#c8a0ff"), (112.0, -24.0, "#7fe8ff"), (100.0, 25.0, "#ffd27a"),
                         (0.0, -38.0, "#c8a0ff"), (0.0, 38.5, "#7fe8ff")):
        cave = land.cave.get(land.at(px, pz))
        if not cave:
            continue
        for k in range(4):
            h = rng.uniform(2.4, 5.6)
            a = rng.uniform(0.0, 6.28)
            b.box([px + math.cos(a) * 1.5, cave[0] + h * 0.4, pz + math.sin(a) * 1.5], [1.1, h, 1.1], tone, material="neon",
                  r=[math.sin(a) * 0.34, a, math.cos(a) * -0.34], collide=False)
    # the pool in the north-west corner, and what keeps it full
    pool = {q for q, (floor, _c) in land.cave.items() if floor < CAVE_Y - 1.0 and -60.0 < land.centre(*q)[0] < 0.0}
    _extrude(b, land.x0, land.z0, land.cell, pool, g - 0.85, g - 0.5, "#3fe0d4", alpha=0.58, material="glass", collide=False)
    b.rig("rw_spill", -27.5, 16.4, -34.6, w=3.2, h=10.8)
    b.box([-27.5, 16.3, -34.95], [5.0, 1.8, 0.24], INK, r=[0.0, 0.02, 0.0], collide=False)
    for k, (px, pz) in enumerate(((-12.6, -23.4), (-15.4, -18.4), (-46.0, -19.6), (-20.4, -16.2), (-37.4, -16.0))):
        cave = land.cave.get(land.at(px, pz))
        if cave:
            _rock(b, px, cave[0], pz, 1.3 + 0.2 * (k % 3), rng)
    for px, pz, r in ((-34.0, -24.6, 1.5), (-22.0, -27.0, 1.1), (-25.6, -31.0, 1.3), (-38.4, -29.0, 1.0)):
        b.cyl([px, g - 0.44, pz], [2.0 * r, 0.1, 2.0 * r], GLOW_GREEN, r=[0.0, 0.4, 0.0], material="neon", collide=False)
    # fungus that shines, in steps up the walls over people's heads, and
    # roots come through the roof feeling for the water
    edge = []
    for (i, j), (floor, top) in sorted(land.cave.items()):
        x, z = land.centre(i, j)
        if x > 205.0 or z < -130.0:
            continue
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (i + dx, j + dz)
            if q not in land.cave and land.top(*q) > top:
                edge.append((x, z, dx, dz, floor, top))
    for x, z, dx, dz, floor, top in rng.sample(edge, min(len(edge), 46)):
        tone = (GLOW, GLOW_GREEN, "#ffb0e8", GLOW, "#ffe08a")[rng.randrange(5)]
        y = floor + rng.uniform(5.9, 7.2)
        for k in range(3):
            w, o = rng.uniform(1.0, 2.0), rng.uniform(-1.6, 1.6)
            if y > top - 0.8:
                break
            b.box([x + dx * (2.5 - 0.4) + (o if dz else 0.0), y, z + dz * (2.5 - 0.4) + (o if dx else 0.0)],
                  [0.9 if dx else w, 0.34, w if dx else 0.9], tone, material="neon", r=[0.0, 0.09, 0.0], collide=False)
            y += rng.uniform(1.0, 1.7)
    roofs = sorted(land.cave)
    for _k in range(60):
        i, j = roofs[rng.randrange(len(roofs))]
        x, z = land.centre(i, j)
        floor, top = land.cave[(i, j)]
        if x > 205.0 or z < -130.0 or math.hypot(x, z) < 9.0:
            continue
        x, z = x + rng.uniform(-1.8, 1.8), z + rng.uniform(-1.8, 1.8)
        ln = min(top - floor - 8.6, rng.uniform(1.6, 5.4))
        _beam(b, (x, top + 0.3, z), (x + rng.uniform(-1.3, 1.3), top - ln, z + rng.uniform(-1.3, 1.3)), rng.uniform(0.34, 0.8), BARK[rng.randrange(4)])
    # the mushroom steps, up through the hole into the glade
    sx, sz, _r = SINK
    f = g - 1.0
    top = land.height(sx, sz + 24.0)
    n = 4
    for k, (dx, dz) in enumerate(((5.2, 5.2), (-5.2, 5.2), (-5.2, -5.2), (5.2, -5.2))):
        y = f + (top - f) * (k + 1) / (n + 0.92)
        cap = _disc(5.4, 2.6)
        px, pz = sx + dx, sz + dz
        b.box([px, (f + y) / 2.0 - 1.0, pz], [2.8, y - f - 1.0, 2.8], CREAM)
        _extrude(b, px, pz, 2.6, _disc(3.7, 2.6), y - 2.3, y - 1.3, "#f4d8c8")
        _extrude(b, px, pz, 2.6, cap, y - 1.3, y, ("#e8443a", "#ff7a3a", "#ff6fae", "#e8443a")[k])
        for m in range(4):
            a = m * 1.57 + 0.5
            b.cyl([px + math.cos(a) * 3.0, y + 0.03, pz + math.sin(a) * 3.0], [1.3, 0.08, 1.3], "#fff6ea", collide=False)
        lantern(b, px + (2.2 if dx < 0 else -2.2), y - 2.25, pz + (2.2 if dz < 0 else -2.2), (GLOW, GLOW_GREEN)[k % 2])
    b.rig("rw_worms", 0.0, 19.0, 0.0, spots=_worms(b, land, rng))
    b.rig("rw_moles", -100.0, g, 6.4, q=[-86.0, g, 6.4])
    # the ways in
    _board(b, -130.0, 19.3, 0.0, 17.0, 3.0, "THE ROOT CAVERNS", "x-", PARK, GLOW, 0.8, False)
    for s in (-1.0, 1.0):
        for k in range(3):
            _beam(b, (-132.6, 7.0, s * (10.6 + k * 1.4)), (-131.0, 21.0 + k, s * (7.4 - k * 2.0)), 1.6 - k * 0.3, BARK[k])
        lantern(b, -134.0, 13.0, s * 11.4, GLOW)
        b.box([-134.0, 10.2, s * 11.4], [0.7, 6.0, 0.7], TIMBER)


def _worms(b: ArenaArea, land: Forest, rng: random.Random) -> List[List[float]]:
    """Where glow-worms hang their threads: spots on the caverns' roofs."""
    out = []
    cells = sorted(land.cave)
    for _k in range(74):
        i, j = cells[rng.randrange(len(cells))]
        x, z = land.centre(i, j)
        if x > 200.0 or z < -130.0:
            continue
        out.append(b.at(x + rng.uniform(-2.2, 2.2), land.cave[(i, j)][1], z + rng.uniform(-2.2, 2.2)) + [round(rng.uniform(0.6, 2.6), 2)])
    return out


def _glade(b: ArenaArea, land: Forest) -> None:
    """Between Old Hush and the canyon: a lawn with a hole in it."""
    rng = random.Random(0x61A)
    sx, sz, r = SINK
    # stones and toadstools round the rim, so nobody walks in unwarned
    for k in range(16):
        a = k * math.tau / 16.0
        px, pz = sx + math.cos(a) * (r + 6.4), sz + math.sin(a) * (r + 6.4)
        y = land.height(px, pz)
        if y < 20.0 or abs(math.sin(a)) > 0.86 and math.cos(a) > 0.0:
            continue
        if k % 2:
            _rock(b, px, y, pz, rng.uniform(1.0, 1.5), rng)
        else:
            _mushroom(b, px, y, pz, rng.uniform(1.4, 2.2), ("#e8443a", PINK, SULPHUR)[k % 3], solid=True)
    _park_sign(b, 84.0, land.height(84.0, -24.0), -24.0, "HOLE. IT IS DEEPER THAN IT LOOKS", "z-", 9.0, 2.8,
               both="HOLE. YOU HAVE BEEN TOLD")
    _log(b, "z", 26.0, 48.0, 188.0, land.height(188.0, 37.0), 4.4, rng)
    _log(b, "z", -48.0, -26.0, 188.0, land.height(188.0, -37.0), 4.4, rng)


# ============================================================== the canyon
def _water_on(b: ArenaArea, land: Forest, cells: Iterable[Cell], up: float, colour: str = WATER) -> None:
    """Water ``up`` deep over ground cells, each at its own level."""
    levels: Dict[float, Set[Cell]] = {}
    for q in cells:
        levels.setdefault(land.top(*q), set()).add(q)
    for y, group in sorted(levels.items()):
        _extrude(b, land.x0, land.z0, land.cell, group, y + up - 0.3, y + up, colour, alpha=0.64, material="glass", collide=False)


def _ravine(b: ArenaArea, land: Forest) -> None:
    """Fern Canyon: the creek and its falls, ferns taller than people, a
    giant lying across from wall to wall, a lost locomotive behind the water
    and a dam the beavers will not discuss."""
    rng = random.Random(0xFE4)
    creek, pool, dam = set(), set(), set()
    for i, j, x, z in land.cells(rect(195.0, 275.0, -222.0, 250.0)):
        cx, f = _canyon(z)
        if land.cave.get((i, j)) or land.pin[j][i] is None:
            continue
        low = land.top(i, j)
        if z < -200.0 and low <= _creek(z) - 1.4:
            pool.add((i, j))
        elif 174.0 < z < 204.0 and low < 1.6:
            dam.add((i, j))
        elif abs(x - cx) < 4.0 and z < 200.0:
            creek.add((i, j))
    _water_on(b, land, creek, 1.1)
    _water_on(b, land, pool, 1.6)
    _water_on(b, land, dam, 2.6, "#3f9f8a")
    # the stream that comes over the top
    cx = _canyon(FALLS_Z)[0]
    lip = {(i, j) for i, j, x, z in land.cells(rect(cx - 12.0, cx + 12.0, -250.0, FALLS_Z)) if abs(land.top(i, j) - 44.0) < 0.1}
    _water_on(b, land, lip, 1.3)
    xs = [land.centre(*q)[0] for q in lip]
    xa, xb = min(xs) - 2.5, max(xs) + 2.5
    b.rig("rw_falls", (xa + xb) / 2.0, 45.3, FALLS_Z + 0.5, w=xb - xa - 1.0, foot=9.4)
    for s, px in ((-1.0, xa), (1.0, xb)):            # the rocks it squeezes between
        _rock(b, px + s * 1.4, 44.0, FALLS_Z - 2.0, 3.0, rng)
    # ferns, great ones, down both walls and round the pool
    for k in range(26):
        z = -206.0 + k * 15.6 + rng.uniform(-4.0, 4.0)
        mid, f = _canyon(z)
        s = 1.0 if k % 2 else -1.0
        x = mid + s * (f - rng.uniform(2.0, 5.0))
        if 100.0 < abs(z) < 132.0 or abs(z) < 12.0 or z > 196.0 or 168.0 < z < 206.0 and f < 12.0:
            continue
        _great_fern(b, x, land.height(x, z), z, rng.uniform(1.7, 2.6), rng, 5)
        if k % 3 == 0:
            _rock(b, mid - s * (f - 4.0), land.height(mid - s * (f - 4.0), z + 5.0), z + 5.0, rng.uniform(1.3, 2.2), rng)
    # ferns hanging out of the walls where nobody can reach
    for k in range(18):
        z = rng.uniform(-196.0, 196.0)
        mid, f = _canyon(z)
        s = 1.0 if k % 2 else -1.0
        if 98.0 < abs(z) < 150.0 or abs(z) < 92.0:
            continue
        x, y = mid + s * (f + 0.2), rng.uniform(17.0, 30.0)
        for m in range(3):
            _beam(b, (x, y, z + (m - 1) * 0.8), (x - s * rng.uniform(3.0, 4.6), y - rng.uniform(1.0, 2.6), z + (m - 1) * 2.6), 1.2,
                  FERN[(k + m) % 4], 0.18)
    # ledges with their own gardens, and creeper down the rock
    def wall(z: float, s: float) -> Optional[Tuple[float, float, float]]:
        """The canyon's side at ``z``: (where its face is, its foot, its top)."""
        mid, f = _canyon(z)
        i, j = land.at(mid + s * (f - 3.0), z)
        for _k in range(6):
            here, out_ = land.top(i, j), land.top(i + int(s), j)
            if out_ - here > 11.0:
                return land.x0 + (i + (1 if s > 0 else 0)) * land.cell, here, out_
            i += int(s)
        return None
    for k in range(40):
        z = -214.0 + k * 11.0 + rng.uniform(-3.0, 3.0)
        s = 1.0 if k % 2 else -1.0
        found = wall(z, s)
        if not found or 112.0 < abs(z) < 150.0 or abs(z) < 9.0:
            continue
        x, foot, top = found
        if k % 4 < 2 and top - foot > 20.0:
            y, ln, out_ = foot + rng.uniform(11.0, top - foot - 7.0), rng.uniform(4.0, 8.0), rng.uniform(1.6, 3.0)
            _box(b, *sorted((x - s * out_, x + s * 0.3)), y - 1.7, y, z - ln / 2.0, z + ln / 2.0, ("#8f9a94", "#7f8b88")[k % 2])
            _box(b, *sorted((x - s * (out_ + 0.3), x + s * 0.2)), y, y + 0.5, z - ln / 2.0 + 0.3, z + ln / 2.0 - 0.2, MOSS_LIGHT, studs=True)
            for m in range(3):
                _beam(b, (x - s * out_ * 0.5, y + 0.3, z + (m - 1) * 1.1), (x - s * (out_ + rng.uniform(1.0, 2.4)), y + rng.uniform(0.2, 1.8), z + (m - 1) * 2.4),
                      1.0, FERN[(k + m) % 4], 0.16)
        for m in range(3):
            zz, h, w = z + (m - 1) * 1.9 + rng.uniform(-0.5, 0.5), rng.uniform(4.0, 12.0), rng.uniform(0.7, 1.5)
            if (wall(zz - w, s) or (0.0,))[0] != x or (wall(zz + w, s) or (0.0,))[0] != x:
                continue
            _box(b, *sorted((x - s * 0.09, x + s * 0.2)), top - 1.0 - h, top - 1.03, zz - w / 2.0, zz + w / 2.0, FERN[(k + m) % 4], collide=False)
    # the Old Log: across from the glade to the Landing
    top = END_Y
    w = 9.0
    a0, a1 = 194.0, 272.0
    _log(b, "x", a0, a1, 0.0, top - w * 0.95, w, rng)
    for s in (-1.0, 1.0):
        for k in range(9):
            at = a0 + k * (a1 - a0) / 9.0
            _box(b, at + 0.3, at + (a1 - a0) / 9.0 - 0.3, top - w * 0.95 - rng.uniform(0.0, 0.5), top - w * 0.38, s * (w / 2.0 - 0.05),
                 s * (w / 2.0 + rng.uniform(0.5, 1.2)), BARK[rng.randrange(4)], "rw_barkh")
    for k in range(6):
        px = a0 + 6.0 + k * 13.0
        slab(b, rect(px, px + rng.uniform(4.0, 8.0), -2.8 + (k % 2) * 3.6, -0.6 + (k % 2) * 3.6), top - 0.2, 0.3, MOSS_LIGHT, studs=True)
        _fern(b, px + 2.0, top - 0.4, -2.0 + (k % 2) * 4.0, 1.0, rng, 4)
    gw = land.height(a0 - 8.0, 0.0)
    if top - gw > 0.5:
        flight(b, "x", a0 - 1.0 - (top - gw) * 1.9, a0, -3.4, 3.4, gw, top - 0.45, "#a9713c", fill=gw - 0.6, rise=1.4)
    ge = land.height(a1 + 6.0, 0.0)
    if top - ge > 0.5:
        flight(b, "x", a1 + 1.0 + (top - ge) * 1.9, a1, -3.4, 3.4, ge, top - 0.45, "#a9713c", fill=ge - 0.6, rise=1.4)
    _grotto(b, land, rng)
    _beavers(b, land, rng)
    b.rig("rw_elk", 216.0, 4.0, -38.0)
    b.rig("rw_bears", cx - 6.0, 10.0, -202.0)
    _keep(rect(196.0, 274.0, -250.0, 250.0))


def _grotto(b: ArenaArea, land: Forest, rng: random.Random) -> None:
    """Behind the falls: a dry cave, and Number Seven, which came off the
    trestle in 1903 and was never found."""
    x0, x1, z0, _z1 = GROTTO
    f, ceil = 10.0, 24.0
    z = -238.0
    x = 236.0
    green = "#2f6a4a"
    # the engine, along the back wall, nose to the west
    _box(b, x - 13.0, x + 12.0, f + 1.0, f + 2.2, z - 2.8, z + 2.8, IRON_DARK, material="metal")
    for dx in (-10.0, -5.6, 0.0, 5.0):
        r = 3.4 if dx > -9.0 else 2.2
        for s in (-1.0, 1.0):
            b.cyl([x + dx, f + r / 2.0, z + s * 2.9], [r, 0.6, r], "#2a2826", r=[PI2, 0.0, 0.0], material="metal", collide=False)
    b.cyl([x - 4.4, f + 4.7, z], [4.8, 15.0, 4.8], green, r=[0.0, 0.0, PI2], material="metal", collide=False)
    _box(b, x - 11.8, x + 3.0, f + 2.2, f + 6.6, z - 1.9, z + 1.9, green, material="metal")
    for dx in (-9.4, -4.4, 0.8):
        b.cyl([x + dx, f + 4.7, z], [5.0, 0.6, 5.0], BRASS, r=[0.0, 0.0, PI2], material="metal", collide=False)
    b.cyl([x - 9.6, f + 8.8, z], [1.5, 4.4, 1.5], "#22201e", material="metal")
    b.cyl([x - 9.6, f + 11.2, z], [2.7, 0.9, 2.7], "#22201e", material="metal")
    b.cyl([x - 4.0, f + 7.5, z], [2.2, 1.8, 2.2], BRASS, material="metal")
    _box(b, x + 3.0, x + 3.6, f + 2.2, f + 9.6, z - 2.8, z + 2.8, green)
    for s in (-1.0, 1.0):
        _box(b, x + 3.6, x + 10.4, f + 2.2, f + 5.2, z + s * 2.8 - 0.3, z + s * 2.8 + 0.3, green)
        _box(b, x + 9.8, x + 10.4, f + 5.2, f + 9.6, z + s * 2.8 - 0.3, z + s * 2.8 + 0.3, green)
    _box(b, x + 2.4, x + 11.4, f + 9.6, f + 10.3, z - 3.4, z + 3.4, "#a8362a")
    b.box([x - 12.1, f + 6.4, z], [0.8, 1.5, 1.5], "#fff3c4", material="neon")
    _box(b, x - 12.6, x - 11.7, f + 5.4, f + 5.7, z - 1.0, z + 1.0, IRON_DARK)
    _box(b, x - 15.0, x - 13.0, f - 0.1, f + 1.6, z - 2.6, z + 2.6, RED)
    _board(b, x + 7.0, f + 3.9, z + 3.1, 4.6, 1.8, "No 7", "z+", green, BRASS, 0.12, False)
    for dx, s in ((-7.0, 1.5), (-1.0, 1.9), (6.0, 2.2)):
        b.box([x + dx, f + (10.4 if dx > 5.0 else 7.15), z - 0.3], [2.0 * s, 0.3, 2.6], MOSS_LIGHT, studs=True, r=[0.0, 0.04, 0.0], collide=False)
        _fern(b, x + dx, f + (10.5 if dx > 5.0 else 7.2), z - 0.6, 0.9, rng, 4)
    b.rig("rw_seven", x, f, z)
    # what the cave has besides: crystals, dripstone, a hermit's chair and kettle
    for k in range(11):
        px, pz = rng.uniform(x0 + 3.0, x1 - 3.0), rng.uniform(z0 + 2.0, -232.0 if k % 2 else -226.0)
        if land.cave.get(land.at(px, pz)) is None:
            continue
        h = rng.uniform(1.2, 3.0)
        b.cone([px, ceil - h / 2.0 + 0.05, pz], [1.5, h, 1.5], "#6a8a84", r=[math.pi, 0.0, 0.0], collide=False)
    for px, pz, tone in ((x0 + 3.6, -243.0, "#7fe8ff"), (x1 - 4.4, -243.0, "#c8a0ff"), (x1 - 3.6, -228.0, "#7fe8ff"), (x0 + 3.4, -227.0, "#ffd27a")):
        for k in range(4):
            a, h = k * 1.57 + 0.4, rng.uniform(2.0, 4.6)
            b.box([px + math.cos(a) * 1.2, f + h * 0.4, pz + math.sin(a) * 1.2], [1.0, h, 1.0], tone, material="neon",
                  r=[math.sin(a) * 0.3, a, math.cos(a) * -0.3], collide=False)
    lantern(b, x - 2.0, ceil - 0.05, -230.0, WARM)
    lantern(b, x + 14.0, ceil - 0.05, -231.0, WARM)
    _box(b, x + 15.0, x + 17.6, f, f + 1.5, -231.0, -228.4, "#8a5a34")
    _box(b, x + 17.2, x + 17.8, f + 1.5, f + 4.4, -231.0, -228.4, "#8a5a34")
    _board(b, x - 12.0, f + 11.6, z0 + 0.15, 13.0, 2.4, "LOST PROPERTY: ONE LOCOMOTIVE", "z+", PARK, ROUTED, 0.4, False)


def _beavers(b: ArenaArea, land: Forest, rng: random.Random) -> None:
    """Beaver Works: the dam across the canyon's south end, and the lodge."""
    f = 3.0
    cx = 228.0
    tones = ("#8a6238", "#a87a48", "#7a5230", "#b98a56")
    # the dam, chunk by chunk, three steps up either face, a gap to spill by
    for k in range(9):
        xa = 207.0 + k * 4.8
        if k == 4:
            _box(b, xa, xa + 4.8, f - 2.6, f + 1.6, 205.07, 213.07, tones[k % 4], "rw_sticks")
            continue
        d = rng.uniform(-0.3, 0.3)
        _box(b, xa, xa + 4.8, f - 2.6, f + 1.8 + d, 203.0, 215.0, tones[k % 4], "rw_sticks")
        _box(b, xa, xa + 4.8, f + 1.8 + d, f + 3.6 + d, 205.0, 213.0, tones[(k + 1) % 4], "rw_sticks")
        _box(b, xa, xa + 4.8, f + 3.6 + d, f + 5.4 + d, 207.0, 211.0, tones[(k + 2) % 4], "rw_sticks")
    for k in range(26):
        px = 209.0 + rng.uniform(0.0, 38.0)
        if 225.0 < px < 232.0:
            continue
        s = 1.0 if k % 2 else -1.0
        y = f + rng.uniform(1.6, 5.2)
        _beam(b, (px, y, 209.0 + s * 1.5), (px + rng.uniform(-3.0, 3.0), y + rng.uniform(0.4, 2.6), 209.0 + s * rng.uniform(4.6, 7.4)),
              rng.uniform(0.3, 0.6), tones[k % 4])
    b.rig("rw_spill", 228.6, f + 1.6, 213.2, w=4.2, h=2.4)
    # the lodge: a stack of sticks with a room in it
    x, z, c = 228.0, 233.0, 3.0
    ring, room = _disc(13.6, c), _disc(9.8, c)
    door = {q for q in ring - room if abs(_mid(q[0], q[1], c)[0]) < 3.1 and q[1] < 0}
    _extrude(b, x, z, c, ring - room - door, f - 0.4, f + 8.2, tones[0], skin="rw_sticks")
    _extrude(b, x, z, c, ring - room, f + 8.2, f + 10.0, tones[1], skin="rw_sticks")
    for r, ya, yb, t in ((12.2, 10.0, 12.2, 2), (9.0, 12.2, 14.2, 1), (5.4, 14.2, 15.8, 0)):
        _extrude(b, x, z, c, _disc(r, c), f + ya, f + yb, tones[t], skin="rw_sticks")
    for k in range(22):
        a = k * math.tau / 22.0
        if abs(math.cos(a)) < 0.36 and math.sin(a) < 0.0:
            continue
        r, y = 14.4, f + rng.uniform(6.6, 9.4)
        _beam(b, (x + math.cos(a) * (r - 3.0), y, z + math.sin(a) * (r - 3.0)),
              (x + math.cos(a + 0.2) * (r + 2.6), y - rng.uniform(1.0, 3.4), z + math.sin(a + 0.2) * (r + 2.6)), 0.5, tones[k % 4])
    _extrude(b, x, z, c, room, f - 0.2, f + 0.12, "#c89a62", skin="rw_planks")
    lantern(b, x, f + 9.9, z, WARM)
    _board(b, x, f + 9.4, z - 13.4, 11.0, 2.2, "BEAVER WORKS", "z-", PARK, ROUTED, 0.6, False)
    _box(b, x - 4.4, x + 4.4, f + 0.1, f + 2.2, z + 6.4, z + 8.6, "#8a5a34", "rw_planks")
    b.box([x, f + 4.8, z + 8.86], [8.4, 4.4, 0.3], "#2f5f8a", r=[0.0, math.pi, 0.0], decal="rw_dam")
    for s in (-1.0, 1.0):
        _box(b, x + s * 7.2 - 1.5, x + s * 7.2 + 1.5, f + 0.1, f + 1.0, z - 2.6, z + 2.0, "#c8362a" if s > 0 else "#2f6aa8")
        b.cyl([x + s * 5.4, f + 0.9, z + 4.4], [1.4, 1.6, 1.4], tones[1])
    b.rig("rw_beavers", x, f, 206.0, dam=f + 5.4)


# ============================================================= the Landing
def _landing(b: ArenaArea, land: Forest) -> None:
    """The Landing: where the logs come in off the skyline.  A spar tree and
    its donkey engine, decks of timber to fight round, the fire lookout at
    the end of the long bridge -- and Bert's Tree, which is not to be
    touched."""
    g = LANDING_Y
    rng = random.Random(0x1A9D)
    _lookout(b, land)
    # the spar tree: a giant's worth of pole, topped, limbed and guyed
    sx, sz, st = 352.0, 34.0, g + 92.0
    b.box([sx, g + 1.0, sz], [8.4, 3.0, 8.4], BARK[2])
    b.box([sx, (g + st) / 2.0, sz], [4.4, st - g, 4.4], BARK[0])
    for k in range(5):
        b.box([sx, g + 14.0 + k * 17.0, sz], [4.9, 1.0, 4.9], IRON_DARK, material="metal", collide=False)
    for px, pz in ((387.0, 60.0), (318.0, 59.0), (319.0, 17.0), (388.0, 13.0)):
        gy = land.height(px, pz)
        b.box([px, gy + 0.8, pz], [2.6, 2.4, 2.6], BARK[1])
        _rope(b, (sx, st - 6.0, sz), (px, gy + 1.8, pz), 0.3, "#c8ccd2")
    b.box([sx - 3.4, st - 4.0, sz], [2.6, 3.6, 2.0], RED, material="metal", collide=False)
    # its tail, over on the far side of the canyon, and the skyline between
    tx, tz = 202.0, 46.0
    ty = land.height(tx, tz)
    b.box([tx, ty + 30.0, tz], [3.4, 62.0, 3.4], BARK[1])
    _rope(b, (sx - 3.4, st - 3.0, sz), (tx, ty + 59.0, tz), 0.4, "#5a5f66")
    b.rig("rw_skyline", sx - 4.0, st - 3.0, sz, q=[tx, ty + 59.0, tz], drop=22.0)
    b.rig("rw_topper", sx, st, sz)
    # the donkey engine, on its sled
    dx, dz = 352.0, -30.0
    for s in (-1.0, 1.0):
        _log(b, "x", dx - 10.0, dx + 10.0, dz + s * 3.6, g, 2.2, rng)
    _box(b, dx - 8.0, dx + 8.0, g + 2.0, g + 2.9, dz - 4.6, dz + 4.6, PLANK_DARK, "rw_planks")
    b.cyl([dx + 4.6, g + 7.4, dz], [5.4, 9.0, 5.4], IRON_DARK, material="metal")
    b.cyl([dx + 4.6, g + 12.4, dz], [3.4, 1.4, 3.4], IRON_DARK, material="metal")
    b.cyl([dx + 4.6, g + 15.6, dz], [1.9, 5.4, 1.9], "#22201e", material="metal")
    b.box([dx + 1.8, g + 4.6, dz], [0.3, 1.8, 2.2], "#ff8a2a", material="neon")
    for s in (-1.0, 1.0):
        _box(b, dx - 6.0, dx - 1.4, g + 2.9, g + 6.4, dz + s * 3.2 - 0.5, dz + s * 3.2 + 0.5, RED)
    b.rig("rw_donkey", dx - 3.7, g + 5.2, dz, q=[sx, g + 60.0, sz], stack_p=[dx + 4.6, g + 18.4, dz])
    b.cyl([dx - 14.0, g + 2.4, dz + 7.0], [5.0, 4.8, 5.0], "#8a5a34")
    b.cyl([dx - 14.0, g + 4.9, dz + 7.0], [4.4, 0.2, 4.4], WATER, collide=False)
    # decks of logs, chained, high enough to matter
    for s in (-1.0, 1.0):
        cz = s * 50.0
        for row, n in enumerate((3, 2, 1)):
            for k in range(n):
                _log(b, "x", 326.0 + row * 1.5, 348.0 - row * 1.5, cz + (k - (n - 1) / 2.0) * 4.7, g + row * 4.2, 4.6, rng)
        # and two loaded cars on the siding
        cz = s * 26.0
        for k in (0.0, 13.0):
            cx = 370.0 + k * 0.0
            zz = cz + s * k
            _box(b, cx - 9.0, cx + 9.0, g + 1.4, g + 2.4, zz - 2.7, zz + 2.7, IRON_DARK, material="metal")
            for ddx in (-6.0, 6.0):
                for ds in (-1.0, 1.0):
                    b.cyl([cx + ddx, g + 0.95, zz + ds * 2.0], [1.9, 0.5, 1.9], "#2a2826", r=[PI2, 0.0, 0.0], collide=False)
            _log(b, "x", cx - 8.6, cx + 8.6, zz - 1.35, g + 2.6, 2.5, rng)
            _log(b, "x", cx - 8.2, cx + 8.2, zz + 1.35, g + 2.6, 2.5, rng)
            _log(b, "x", cx - 7.6, cx + 7.6, zz, g + 4.9, 2.4, rng)
            for ds in (-1.0, 1.0):
                b.box([cx - 5.0, g + 4.6, zz + ds * 2.75], [0.5, 4.8, 0.4], TIMBER)
                b.box([cx + 5.0, g + 4.6, zz + ds * 2.75], [0.5, 4.8, 0.4], TIMBER)
    # Bert's Tree
    bx, bz = 385.0, 0.0
    for k in range(11):
        for dz2 in (-6.0, 6.0):
            if abs(k - 5) < 1 and dz2 > 0:
                continue
            _box(b, bx - 6.0 + k * 1.2 - 0.35, bx - 6.0 + k * 1.2 + 0.35, g, g + 2.9, bz + dz2 - 0.14, bz + dz2 + 0.14, "#ffffff")
        for dx2 in (-6.0, 6.0):
            _box(b, bx + dx2 - 0.14, bx + dx2 + 0.14, g, g + 2.9, bz - 6.0 + k * 1.2 - 0.35, bz - 6.0 + k * 1.2 + 0.35, "#ffffff")
    for y in (0.9, 2.1):
        for dz2 in (-5.84, 5.84):
            _box(b, bx - 5.8, bx + 5.8, g + y - 0.18, g + y + 0.18, bz + dz2 - 0.1, bz + dz2 + 0.1, "#f0f0ea", collide=False)
        for dx2 in (-5.84, 5.84):
            _box(b, bx + dx2 - 0.1, bx + dx2 + 0.1, g + y - 0.18, g + y + 0.18, bz - 5.8, bz + 5.8, "#f0f0ea", collide=False)
    b.cyl([bx, g + 4.0, bz], [1.9, 8.2, 1.9], "#7c503a")
    b.sphere([bx, g + 10.6, bz], [8.6, 7.6, 8.6], "#2f9a4a", collide=False)
    b.sphere([bx + 1.8, g + 8.4, bz - 1.4], [5.6, 5.0, 5.6], "#3aa855", collide=False)
    _park_sign(b, bx - 9.4, g, bz - 5.0, "BERT'S TREE. DO NOT.", "x-", 7.6, 2.8)
    b.rig("rw_bert", bx - 9.0, g, bz + 5.6, tree_p=[bx, g + 6.0, bz])
    _keep(rect(282.0, 396.0, -62.0, 62.0))


def _lookout(b: ArenaArea, land: Forest) -> None:
    """The fire lookout: up one side and along another to where the long
    bridge lands, up again to a glass room with a stove, a map and a view of
    both lines' ends."""
    x, z = LOOKOUT
    g, mid, top = LANDING_Y, STOREY_Y, 72.0
    i, o = 8.0, 14.0
    for px in (x - 7.0, x + 7.0):
        for pz in (z - 7.0, z + 7.0):
            b.box([px, (g - 1.0 + top - 1.0) / 2.0, pz], [1.8, top - g, 1.8], TIMBER)
    for y0, y1 in ((g + 3.0, g + 15.0), (g + 17.0, g + 29.0)):
        for pz in (z - 7.0, z + 7.0):
            _beam(b, (x - 7.0, y0, pz), (x + 7.0, y1, pz), 0.9, "#8a5a34")
            _beam(b, (x + 7.0, y0, pz + 0.4), (x - 7.0, y1, pz + 0.4), 0.9, "#8a5a34")
        for px in (x - 7.0, x + 7.0):
            _beam(b, (px, y0, z - 7.0), (px, y1, z + 7.0), 0.9, "#8a5a34")
    stepc = "#b98450"

    def climb(axis, near, far, lo, hi, y0, y1):
        # open treads, so there is air under a flight high up
        n = max(1, int(math.ceil((y1 - y0) / 1.3)))
        run, dy = (far - near) / n, (y1 - y0) / n
        for k in range(n):
            a, c = near + run * k, near + run * (k + 1)
            y = y0 + dy * (k + 1)
            if axis == "x":
                _box(b, min(a, c), max(a, c), y - 1.35, y, lo, hi, stepc if k % 2 else PLANK_DARK)
            else:
                _box(b, lo, hi, y - 1.35, y, min(a, c), max(a, c), stepc if k % 2 else PLANK_DARK)
    half = g + 9.0
    climb("z", z - i, z + i, x + i, x + o, g, half)
    slab(b, rect(x + i, x + o, z + i, z + o), half, 1.0, PLANK)
    climb("x", x + i, x - i, z + i, z + o, half, mid)
    slab(b, rect(x - o, x - i, z - o, z + o), mid, 1.0, PLANK, studs=True)
    climb("x", x - i, x + i, z - o, z - i, mid, top)
    deck = [rect(x - o, x + o, z - i, z + o), rect(x + i, x + o, z - o, z - i)]
    for area in deck:
        slab(b, area, top, 1.0, PLANK, studs=True)
    # rails: posts and two bars, wherever there is an edge to fall off
    def rail(axis, a, c, at, y0, y1, first=0):
        n = max(1, int(round(abs(c - a) / 5.6)))
        for k in range(n + 1):
            u, y = a + (c - a) * k / n, y0 + (y1 - y0) * k / n
            if k >= first:
                b.box([u, y + 1.7, at] if axis == "x" else [at, y + 1.7, u], [0.5, 3.4, 0.5], TIMBER)
            if k < n:
                u2, y2 = a + (c - a) * (k + 1) / n, y0 + (y1 - y0) * (k + 1) / n
                p = (u, y + 3.1, at) if axis == "x" else (at, y + 3.1, u)
                q = (u2, y2 + 3.1, at) if axis == "x" else (at, y2 + 3.1, u2)
                if abs(y2 - y) < 0.01:
                    m = (u + u2) / 2.0
                    b.box([m, y + 3.1, at] if axis == "x" else [at, y + 3.1, m],
                          [abs(u2 - u) - 0.5, 0.36, 0.3] if axis == "x" else [0.3, 0.36, abs(u2 - u) - 0.5], "#a9713c")
                else:
                    _beam(b, p, q, 0.34, "#a9713c")
    rail("z", z - i, z + i, x + o - 0.3, g + 1.3, half)
    rail("z", z + i, z + o - 0.3, x + o - 0.3, half, half)
    rail("x", x + o - 0.6, x + i, z + o - 0.3, half, half)
    rail("x", x + i, x - i, z + o - 0.3, half, mid)
    rail("x", x - i, x - o + 0.3, z + o - 0.3, mid, mid)
    rail("z", z + 4.6, z + o - 0.6, x - o + 0.3, mid, mid)
    rail("z", z - o + 0.3, z - 4.6, x - o + 0.3, mid, mid)
    rail("x", x - o + 0.6, x - i, z - o + 0.3, mid, mid)
    rail("x", x - i, x + i, z - o + 0.3, mid + 1.3, top, 1)
    for a in (("x", x + i, x + o - 0.3, z - o + 0.3), ("z", z - o + 0.6, z + o - 0.3, x + o - 0.3), ("x", x + o - 0.6, x - o + 0.3, z + o - 0.3),
              ("z", z + o - 0.6, z - i + 0.3, x - o + 0.3), ("x", x - o + 0.6, x + i - 0.3, z - i + 0.3)):
        rail(a[0], a[1], a[2], a[3], top, top)
    # the glass room
    room = rect(x - 8.4, x + 8.4, z - 3.0, z + 9.4)
    building(b, room, top, 9.6, "#c8854a", t=0.8, roof_colour="#3f7a4a", roof_t=0.8, eave=2.4,
             doors={"z-": [(x + 1.0, x + 7.0, top + 8.0)]},
             windows={"z-": [(x - 7.0, x - 0.6, top + 3.0, top + 8.0)], "z+": [(x - 7.4, x - 0.3, top + 3.0, top + 8.0), (x + 0.3, x + 7.4, top + 3.0, top + 8.0)],
                      "x-": [(z - 1.8, z + 3.0, top + 3.0, top + 8.0), (z + 3.6, z + 8.2, top + 3.0, top + 8.0)],
                      "x+": [(z - 1.8, z + 3.0, top + 3.0, top + 8.0), (z + 3.6, z + 8.2, top + 3.0, top + 8.0)]}, lights="")
    for k in range(4):
        _box(b, room[0] - 1.6 + k * 2.4, room[1] + 1.6 - k * 2.4, top + 10.4 + k * 1.2, top + 11.6 + k * 1.2, room[2] - 1.6 + k * 1.9,
             room[3] + 1.6 - k * 1.9, ("#3f7a4a", "#478652")[k % 2], "rw_shakes")
    cz = (room[2] + room[3]) / 2.0
    b.cyl([x, top + 17.6, cz], [0.4, 5.6, 0.4], IRON_DARK, material="metal")
    _box(b, x - 2.6, x + 2.6, top + 0.1, top + 2.7, cz - 2.2, cz + 2.2, "#8a5a34", "rw_planks")
    b.box([x, top + 2.78, cz], [4.8, 0.12, 4.0], "#f0e6c8", decal="rw_chart")["dw"] = 1
    b.cyl([x, top + 3.1, cz], [1.9, 0.4, 1.9], BRASS, material="metal")
    _box(b, x - 7.4, x - 4.2, top + 0.1, top + 1.5, z + 2.0, z + 8.2, "#c8362a")
    _box(b, x - 7.2, x - 4.4, top + 1.5, top + 1.9, z + 6.4, z + 8.0, "#f4ead8")
    b.cyl([x + 6.4, top + 1.6, z + 7.4], [2.6, 3.0, 2.6], "#3a3634", material="metal")
    b.cyl([x + 6.4, top + 6.3, z + 7.4], [0.8, 6.6, 0.8], "#4a4644", material="metal")
    lantern(b, x - 4.6, top + 9.55, cz - 2.4, WARM)
    b.rig("rw_lookout", x - 11.4, top, z + 11.0, mast_p=[x, top + 20.4, cz], fly="#c8362a")
    b.mark("perch", x + 11.0, top, z + 4.0)
    b.mark("perch", x - 11.0, top, z - 2.0)


# ========================================================= the marked trees
def _marks(b: ArenaArea, land: Forest) -> None:
    """The trees the twist is about.  Each is three switchable things: the
    tree standing, the tree lying across the line, and the tree lying the
    other way, in its ferns."""
    rows = []
    for i, (lane, x, side, name) in enumerate(MARKS):
        zl, yl = _mark_line(lane, x)
        base = math.floor(yl * 2.0 + 1e-6) / 2.0
        z = zl + side * MARK_OFF
        fall = -side
        rng = random.Random(900 + i)
        # the stump, its cut, a board, a white blaze
        b.box([x, base + 0.5, z], [9.6, 1.8, 9.6], BARK[2])
        b.box([x, base + 1.4, z], [6.4, 3.6, 6.4], BARK_DEEP)
        b.box([x, base + 3.24, z], [6.0, 0.12, 6.0], SAP, decal="rw_rings", collide=False)["dw"] = 1
        for dx in (-1.0, 1.0):
            _skin(b.box([x + dx * 3.5, base + 1.6, z], [0.8, 3.0, 5.2], BARK[1]), "rw_bark")
        _park_sign(b, x + 9.6, base, z + side * 5.0, "MARKED. LOOK UP" if i % 2 else "MARKED. STAND CLEAR", "z+" if side < 0 else "z-", 6.4, 2.6, 2.6,
                   both="TIMBER FALLS THIS WAY")

        def trunk(parts_z0: float, way: float) -> None:
            """The tree on its side, from its butt out along ``way``."""
            def bz(a, c, xa, xb, ya, yb, tone, skin="rw_barkh", **kw):
                _box(b, x + xa, x + xb, base + ya, base + yb, min(parts_z0 + way * a, parts_z0 + way * c),
                     max(parts_z0 + way * a, parts_z0 + way * c), tone, skin, **kw)
            ln = MARK_LEN
            bz(3.4, ln, -MARK_W / 2.0, MARK_W / 2.0, -0.5, 2.0, BARK[2], "rw_barkz")
            bz(3.5, ln - 5.0, -2.3, 2.3, 2.0, 4.0, BARK[0], "rw_barkz")
            b.box([x, base + 1.0, parts_z0 + way * 3.38], [6.6, 1.9, 0.12], SAP, r=[0.0, 0.0 if way < 0 else math.pi, 0.0], decal="rw_rings",
                  collide=False)
            for k in range(9):
                at = 16.0 + k * 3.3
                sx = 1.0 if k % 2 else -1.0
                _beam(b, (x, base + 2.4, parts_z0 + way * at), (x + sx * rng.uniform(4.6, 6.4), base + rng.uniform(1.6, 5.4), parts_z0 + way * (at + 3.0)),
                      0.7, BARK[1])
                b.box([x + sx * rng.uniform(4.0, 5.8), base + rng.uniform(2.4, 4.6), parts_z0 + way * (at + 3.0)], [5.0, 2.4, 5.4], LEAF[k % 4],
                      r=[rng.uniform(-0.3, 0.3), rng.uniform(0.0, 1.5), rng.uniform(-0.3, 0.3)], collide=False)
        with b.detached() as standing:
            y0 = base + 3.3
            b.box([x, y0 + 10.0, z], [5.4, 20.0, 5.4], BARK_DEEP)
            b.box([x, y0 + 28.0, z], [4.0, 16.0, 4.0], BARK[0])
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                for o in (-1.3, 1.3):
                    h = 20.0 - rng.uniform(0.0, 4.0)
                    lift = 3.0 if dz == fall else 0.1
                    b.box([x + dx * 3.0 + (o if dz else 0.0), y0 + lift + (h - lift) / 2.0, z + dz * 3.0 + (o if dx else 0.0)],
                          [0.9 if dx else 2.2, h - lift, 2.2 if dx else 0.9], BARK[rng.randrange(4)], decal="rw_bark")["dw"] = 1
            b.box([x, y0 + 6.4, z], [7.4, 1.8, 7.4], "#ffffff")
            b.box([x, y0 + 6.4, z + fall * 3.75], [3.4, 3.4, 0.2], "#c8362a", decal="rw_mark", r=[0.0, 0.0 if fall > 0 else math.pi, 0.0], collide=False)
            b.box([x, y0 + 1.1, z + fall * 2.0], [5.5, 2.2, 1.6], INK, collide=False)
            for k in range(6):
                a = k * 0.6
                w = 17.0 - k * 2.4
                for m in range(2):
                    b.box([x, y0 + 17.0 + k * 4.4 + m * 1.4, z], [w, 3.0, w * 0.4], LEAF[(k + m) % 4], r=[0.05, a + m * PI2, 0.04], collide=False)
            b.box([x, y0 + 45.0, z], [2.0, 6.0, 2.0], LEAF[3], r=[0.0, 0.4, 0.0], collide=False)
        b.dynamic("tree_%d" % i, standing, on=True, group="tree")
        with b.detached() as lying:
            trunk(z, fall)
        b.dynamic("log_%d" % i, lying, on=False, group="log")
        with b.detached() as spent:
            trunk(z, -fall)
        b.dynamic("bed_%d" % i, spent, on=False, group="bed")
        # the bed of ferns it can be sent into
        for k in range(8):
            fz = z - fall * (9.0 + k * 4.8)
            for s in (-1.0, 1.0):
                if (k + (s > 0)) % 2:
                    _fern(b, x + s * rng.uniform(4.4, 6.4), base, fz + rng.uniform(-1.4, 1.4), rng.uniform(1.2, 1.8), rng, 4)
        d = _dist_at(LANE_OF[lane], x)
        rows.append({"i": i, "lane": lane, "d": round(d, 2), "p": b.at(x, base, z), "line": round(zl + b.oz, 2), "fall": fall,
                     "len": MARK_LEN, "half": MARK_W / 2.0, "name": name,
                     "stand": [b.at(x - 5.9, base, z), b.at(x + 5.9, base, z)], "wedge": b.at(x, base, z - fall * 6.4)})
        for s in (-5.9, 5.9):
            b.mark("saw", x + s, base, z, i=i)
        b.mark("wedge", x, base, z - fall * 6.4, i=i)
        _keep(rect(x - 11.0, x + 11.0, min(z - fall * 50.0, z + fall * 50.0), max(z - fall * 50.0, z + fall * 50.0)))
    b.extra["timber"] = {"marks": rows}


def _dist_at(path: Sequence[Point], x: float) -> float:
    """How far along a line it is at ``x``."""
    d = 0.0
    for (ax, az), (bx, bz) in zip(path, path[1:]):
        ln = math.hypot(bx - ax, bz - az)
        if ax <= x <= bx:
            return d + ln * (x - ax) / (bx - ax)
        d += ln
    return d


# =============================================================== the edges
def _rim(b: ArenaArea, land: Forest) -> None:
    """The edge of the world: the ground heaps up into a bank of earth and
    roots too high to jump, trunks standing shoulder to shoulder in it, and
    behind them the forest going on, row after row, into the mist."""
    rng = random.Random(0x41B)
    hx, hz, m = b.half_x, b.half_z, b.margin
    for side in ("z-", "z+", "x-", "x+"):
        along_x = side[0] == "z"
        s = -1.0 if side[1] == "-" else 1.0
        lo, hi = (-hx - m, hx + m) if along_x else (-hz, hz)
        n = int(round((hi - lo) / 31.0))
        for k in range(n):
            u0, u1 = lo + (hi - lo) * k / n, lo + (hi - lo) * (k + 1) / n
            um = (u0 + u1) / 2.0
            tops = []
            u = u0 - 8.0
            while u <= u1 + 8.0:
                for d in (2.0, 6.0, 9.0):
                    uu = max(lo + 17.0 if along_x else lo + 1.0, min(hi - 17.0 if along_x else hi - 1.0, u))
                    e = s * ((hz if along_x else hx) - d)
                    tops.append(land.height(uu, e) if along_x else land.height(e, uu))
                u += 5.0
            low = max(tops)
            h = low + 13.0 + rng.uniform(0.0, 7.0)
            at = s * ((hz if along_x else hx) + m / 2.0)

            def put(a, c, ya, yb, t0, t1, colour, skin="", **kw):
                e0, e1 = sorted((at + s * t0, at + s * t1))
                if along_x:
                    return _box(b, a, c, ya, yb, e0, e1, colour, skin, **kw)
                return _box(b, e0, e1, ya, yb, a, c, colour, skin, **kw)
            put(u0, u1, 0.0, low + 7.0, -m / 2.0, m / 2.0, ("#6a4830", "#5f3d28", "#764a2e")[k % 3], "rw_strata")
            put(u0, u1, low + 7.0, h, -m / 2.0, m / 2.0, ("#3f8a44", "#357a3c", "#478f48")[k % 3])
            put(u0 + rng.uniform(0.0, 3.0), u1 - rng.uniform(0.0, 3.0), h, h + rng.uniform(1.0, 2.6), -m / 2.0 + 1.0, m / 2.0 - 1.0, MOSS_DARK)
            # a trunk standing in the bank, most of it behind
            w = rng.uniform(14.0, 22.0)
            off = rng.uniform(1.0, 5.0)
            tall = low + rng.uniform(120.0, 190.0)
            tu = um + rng.uniform(-4.0, 4.0)
            put(tu - w / 2.0, tu + w / 2.0, low, tall, off, off + w, BARK_DEEP, collide=False)
            for q in (-0.27, 0.24):
                put(tu + q * w - w * 0.2, tu + q * w + w * 0.2, low - 1.0, tall - rng.uniform(0.0, 40.0), off - rng.uniform(0.4, 1.3), off + 1.0,
                    BARK[rng.randrange(4)], "rw_bark", collide=False)
            for q in range(4):
                f = q / 4.0
                y = tall * 0.62 + (tall * 0.5) * f
                ww = (52.0 - 34.0 * f) * rng.uniform(0.9, 1.1)
                px, pz = (tu, at + s * (off + w / 2.0)) if along_x else (at + s * (off + w / 2.0), tu)
                b.box([px, y, pz], [ww, 8.4, ww * 0.56], LEAF[(k + q) % 4], r=[0.05, q * 0.9 + k, 0.05], collide=False)
    # beyond: slopes with forest on them, a haze between one row and the next
    haze = "#d6ebe6"
    for ring, (dist, base, tall, step) in enumerate(((58.0, 20.0, 150.0, 47.0), (124.0, 34.0, 170.0, 74.0))):
        for side in ("z-", "z+", "x-", "x+"):
            along_x = side[0] == "z"
            s = -1.0 if side[1] == "-" else 1.0
            reach = (hx if along_x else hz) + dist + 10.0
            edge = (hz if along_x else hx) + m
            lift = 14.0 if side[0] == "z" else (13.4 if side == "x+" else 0.0)

            def far(a, c, ya, yb, t0, t1, colour, **kw):
                e0, e1 = sorted((s * t0, s * t1))
                if along_x:
                    return _box(b, a, c, ya, yb, e0, e1, colour, collide=False, **kw)
                return _box(b, e0, e1, ya, yb, a, c, colour, collide=False, **kw)
            far(-reach, reach, (-4.0 if along_x else -3.4) - ring, base + lift, edge + dist - 42.0, edge + dist + 34.0, ("#3f8a48", "#4a9458")[ring])
            far(-reach - 20.0, reach + 20.0, -4.5 - ring, 150.0 + ring * 20.0, edge + dist - 12.5, edge + dist - 12.0, haze, alpha=0.2 + 0.06 * ring,
                material="neon")
            count = int(2 * reach / step)
            for k in range(count):
                u = -reach + (k + 0.5) * 2 * reach / count + rng.uniform(-8.0, 8.0)
                t = edge + dist + rng.uniform(-6.0, 18.0)
                w = rng.uniform(9.0, 15.0)
                h = base + lift + tall * rng.uniform(0.75, 1.1)
                tone = ("#a85a3a", "#96694e")[ring]
                far(u - w / 2.0, u + w / 2.0, base + lift - 2.0, h, t, t + w, tone)
                px, pz = (u, s * (t + w / 2.0)) if along_x else (s * (t + w / 2.0), u)
                for q in range(3 - ring):
                    ww = (46.0 - 13.0 * q) * rng.uniform(0.9, 1.15)
                    b.box([px, h * (0.64 + q * 0.2), pz], [ww, 16.0, ww * 0.6], (("#3c8f4a", "#34804a", "#46985a"), ("#5a9a70", "#548f6a", "#64a67a"))[ring][q],
                          r=[0.04, q * 1.1 + k, 0.04], collide=False)
    # and mountains, when it clears
    for k in range(9):
        a = k * math.tau / 9.0 + 0.3
        px, pz = math.cos(a) * 760.0, math.sin(a) * 640.0
        h = rng.uniform(170.0, 260.0)
        b.box([px, h * 0.3, pz], [rng.uniform(190.0, 280.0), h * 0.6, 150.0], "#8fb4bc", r=[0.0, a, 0.0], collide=False)
        b.box([px, h * 0.7, pz], [rng.uniform(90.0, 140.0), h * 0.5, 90.0], "#a3c4ca", r=[0.0, a + 0.3, 0.0], collide=False)


# =============================================================== the floor
def _floor_wood(b: ArenaArea, land: Forest) -> None:
    """What a forest has lying about between the places: ferns in clumps,
    stumps, windfalls, saplings, toadstools, boulders, flowers in the sun."""
    rng = random.Random(0xF004)
    canyon = [rect(196.0, 276.0, -250.0, 250.0)]

    def ok(x: float, z: float, pad: float = 2.0, line: float = 11.0) -> bool:
        return not blocked_by(KEEP, x, z, pad) and not blocked_by(canyon, x, z, 4.0) and _line_near(x, z)[0] > line + 1.4 \
            and _pond(x, z) > 1.12 and not (abs(x) < 14.0 and 60.0 < abs(z) < 130.0) \
            and math.hypot(x - SINK[0], z - SINK[1]) > SINK[2] + 9.0

    def level(x: float, z: float, r: float) -> Optional[float]:
        y = land.height(x, z)
        if y < 5.0 or any(abs(land.height(x + dx, z + dz) - y) > 0.05 for dx in (-r, r) for dz in (-r, r)):
            return None
        return y
    trails = _trail_cells(land)

    def drop(count: int, r: float, put: Callable[[float, float, float], None], pad: float = 2.0, line: float = 11.0,
             area: Rect = rect(-392.0, 392.0, -242.0, 242.0)) -> None:
        def place(x: float, z: float) -> bool:
            y = level(x, z, r)
            if y is None or land.at(x, z) in trails:
                return False
            put(x, y, z)
            _keep(rect(x - r, x + r, z - r, z + r))
            return True
        scatter(rng, area, count, count * 40, lambda x, z: ok(x, z, pad, line), place)

    def windfall(x, y, z):
        axis = "x" if rng.random() < 0.5 else "z"
        ln, w = rng.uniform(5.0, 8.6), rng.uniform(2.4, 3.8)
        at, over = (x, z) if axis == "x" else (z, x)
        _log(b, axis, at - ln, at + ln, over, y, w, rng)
        if axis == "x":
            _box(b, x - ln * 0.5, x + ln * 0.2, y + w * 0.95, y + w * 0.95 + 0.25, z - w * 0.24, z + w * 0.24, MOSS_LIGHT, studs=True)
        else:
            _box(b, x - w * 0.24, x + w * 0.24, y + w * 0.95, y + w * 0.95 + 0.25, z - ln * 0.5, z + ln * 0.2, MOSS_LIGHT, studs=True)

    def stump(x, y, z):
        s = rng.uniform(3.4, 6.0)
        h = rng.uniform(1.8, 3.6)
        _skin(b.box([x, y + h / 2.0 - 0.2, z], [s, h + 0.4, s], BARK[rng.randrange(4)]), "rw_bark")
        b.box([x, y + 0.4, z], [s * 1.36, 1.4, s * 1.36], BARK_DEEP)
        b.box([x, y + h + 0.05, z], [s * 0.92, 0.12, s * 0.92], SAP, decal="rw_rings")["dw"] = 1

    def clump(x, y, z):
        _fern(b, x, y, z, rng.uniform(1.3, 2.2), rng, 4)
        if rng.random() < 0.4:
            _fern(b, x + rng.uniform(-2.4, 2.4), y, z + rng.uniform(-2.4, 2.4), rng.uniform(0.9, 1.4), rng, 3)

    def ring(x, y, z):
        s = rng.uniform(0.9, 1.7)
        tone = ("#e8443a", PINK, SULPHUR, "#e8443a", "#c88ad8")[rng.randrange(5)]
        _mushroom(b, x, y, z, s, tone, solid=s > 1.4)
        _mushroom(b, x + 1.9 * s, y, z + rng.uniform(-1.4, 1.4), s * 0.6, tone)
    drop(17, 4.6, windfall, 3.0, 13.0)
    drop(20, 3.4, stump, 3.0, 13.0)
    drop(16, 3.0, lambda x, y, z: _rock(b, x, y, z, rng.uniform(1.6, 2.8), rng), 3.0, 13.0)
    drop(26, 2.4, lambda x, y, z: _sapling(b, x, y - 0.2, z, rng.uniform(9.0, 19.0), rng), 3.0, 13.0)
    drop(9, 4.4, lambda x, y, z: _great_fern(b, x, y, z, rng.uniform(1.6, 2.2), rng, 5), 3.0, 13.0)
    drop(74, 1.6, clump, 1.0, 10.0)
    drop(20, 1.4, ring, 1.0, 10.0)
    drop(34, 1.6, lambda x, y, z: _flowers(b, x, y, z, ("#ff6fae", "#ffffff", "#ffd23a", "#ff8a3a", "#b88aff")[rng.randrange(5)], rng, 2), 1.0, 10.0)


def build(b: ArenaArea) -> None:
    rng = random.Random(0x5E90)
    del KEEP[:]
    BASES.clear()
    PADS.clear()
    TREES.clear()
    land = _land()
    b.extra.update({
        "accent": "#e07a3a", "twist": "timber",
        "lanes": {"a": world_lane(b, LANE_A, YS), "b": world_lane(b, LANE_B, YS)},
        "names": {"a": "the Threadneedle line", "b": "the Cinder Nan line"},
    })
    ground(b, "#3a2a1e", soil="#2a1c14", studs=False)
    land.build(b, MOSS)
    _tracks(b)
    start_yard(b, "a", LANE_A, 1.0, "THREADNEEDLE YARD", RED, KEEP, base=START_Y, sign_bg=PARK, sign_fg=ROUTED)
    start_yard(b, "b", LANE_B, -1.0, "CINDER NAN YARD", TEAL, KEEP, base=START_Y, sign_bg=PARK, sign_fg=ROUTED)
    terminus(b, "a", LANE_A, -1.0, "SKYLINE", RED, KEEP, base=END_Y, sign_bg=PARK, sign_fg=ROUTED)
    terminus(b, "b", LANE_B, 1.0, "GROVE LANDING", TEAL, KEEP, base=END_Y, sign_bg=PARK, sign_fg=ROUTED)
    common.place_depots(b, DEPOTS, LANE_OF, BASES, KEEP)
    levers_at(b, land, LANE_OF, LEVER_SPOTS, KEEP)
    common.place_coal(b, COAL, BASES, rng, KEEP)
    for k, (x, z, r) in enumerate(GIANTS):
        _giant(b, land, x, z, r, 100 + k, h1=land.height(x + 0.17, z + 0.13) + 74.0 if abs(x) < 160.0 and abs(z) < 125.0 else 0.0)
    for z in (150.0, -150.0):
        _trestle(b, land, z)
    _hush(b, land)
    for lane in ("a", "b"):
        _keyhole(b, land, lane)
    _upper_storey(b, land)
    _sleeper(b, land)
    _mill_pond(b, land)
    _mill(b, land)
    _camp(b, land)
    _flume(b, land)
    _bath(b, land)
    _stump(b, land)
    _grove(b, land)
    _garden(b, land)
    _axe_yard(b, land)
    _caverns(b, land)
    _glade(b, land)
    _ravine(b, land)
    _landing(b, land)
    _marks(b, land)
    _rim(b, land)
    _floor_wood(b, land)
    _names(b)
    _weather(b, land)


PLACES = ((0.0, 0.0, "Old Hush"), (-350.0, -165.0, "Threadneedle Yard"), (-350.0, 165.0, "Cinder Nan Yard"), (-262.0, -150.0, "Threadneedle"),
          (-262.0, 150.0, "Cinder Nan"), (-224.0, -212.0, "the Long Sleeper"), (-364.0, -84.0, "Tallow Camp"), (-374.0, 62.0, "the Cookhouse"),
          (-312.0, 0.0, "the sawmill"), (-222.0, 0.0, "the mill pond"), (-158.0, -126.0, "Pondside"), (-158.0, 126.0, "Sawdust Siding"),
          (-206.0, 200.0, "the flume"), (-364.0, 214.0, "Bigfoot's Bath"), (-112.0, 0.0, "the Crow's Rest"), (0.0, -184.0, "the Great Stump"),
          (0.0, 200.0, "the Burl Garden"), (0.0, -112.0, "Upper Storey"), (0.0, 112.0, "Upper Storey"), (146.0, -192.0, "the Cathedral Grove"),
          (140.0, 192.0, "the Axe Yard"), (112.0, 0.0, "the glade"), (232.0, 0.0, "Fern Canyon"), (237.0, -226.0, "the falls"),
          (228.0, 226.0, "Beaver Works"), (237.0, 130.0, "the High Trestle"), (237.0, -130.0, "Grove Halt"), (300.0, 0.0, "the fire lookout"),
          (350.0, 20.0, "the Landing"), (346.0, 160.0, "Skyline"), (346.0, -160.0, "Grove Landing"))


def _names(b: ArenaArea) -> None:
    for x, z, name in PLACES:
        b.landmark(x, z, name)
    b.camera(-318.0, 17.0, -139.0, -240.0, 24.0, -154.0)     # out of the yard and into the first tree
    b.camera(-190.0, 34.0, 30.0, -96.0, 44.0, -6.0)          # over the pond: the high dive, the Twins, Old Hush
    b.camera(-30.0, 31.0, 22.0, 34.0, 44.0, -20.0)           # inside Old Hush
    b.camera(20.0, 64.0, -92.0, -44.0, 56.0, -124.0)         # up in Upper Storey
    b.camera(120.0, 44.0, -198.0, 187.0, 62.0, -190.0)       # the Cathedral Grove
    b.camera(196.0, 60.0, 34.0, 262.0, 30.0, 128.0)          # the trestle over Fern Canyon
    b.camera(16.0, 10.0, 22.0, -10.0, 12.0, -8.0)            # the heart root
    b.camera(262.0, 74.0, -40.0, 320.0, 52.0, 10.0)          # the lookout and the Landing


def _weather(b: ArenaArea, land: Forest) -> None:
    """Everything that is only light, air and small lives: shafts of sun
    through the crowns, needles falling, mist on the water, birds."""
    def ground_at(x: float, z: float) -> float:
        return land.height(x, z)
    # ---- inside Old Hush: the shaft down the chimney, lamps, the clock, the owl
    b.rig("rw_beams", 0.0, HALL_Y, 0.0, pts=[b.at(0.0, HALL_Y, 0.0) + [17.0, 196.0]], dir=[0.03, 1.0, 0.02])
    lamps = []
    for k in range(10):
        a = math.radians(18.0 + 36.0 * k)
        y = 39.0 + (k * 7 % 5) * 3.0
        lamps.append(b.at(math.cos(a) * 27.0, y, math.sin(a) * 27.0) + [round(84.0 - y, 1)])
    b.rig("rw_lanterns", 0.0, 44.0, 0.0, pts=lamps)
    b.rig("rw_clock", 0.0, 48.0, 0.0)
    _beam(b, (33.5, 67.0, -33.5), (17.0, 67.4, -17.0), 2.2, BARK[1], 1.8)
    _beam(b, (25.0, 67.3, -25.0), (19.0, 71.0, -28.0), 0.9, BARK[1])
    b.rig("rw_owl", 20.5, 68.3, -20.5, yaw=-math.pi / 4.0)
    b.rig("rw_hall", 0.0, HALL_Y - 0.13, 0.0)
    # the signals that drop when a cart is coming, one each side of the tree for each line
    signals = []
    for lane, path, side in (("a", LANE_A, -1.0), ("b", LANE_B, 1.0)):
        for d, off in ((_dist_at(path, -30.0), 7.4), (_dist_at(path, -92.0), 7.6)):
            x, z, _yaw = rails.beside(path, d, side * off)
            g = land.height(x, z)
            b.box([x, g + 6.0, z], [0.8, 13.0, 0.8], TIMBER)
            b.box([x, g + 12.8, z], [1.3, 0.6, 1.3], RED)
            b.box([x, g + 0.5, z], [2.0, 1.4, 2.0], IRON_DARK)
            _wx, _wz, yaw = rails.at(path, d)
            signals.append({"p": b.at(x, g + 11.2, z), "yaw": round(yaw + math.pi, 4), "lane": lane})
    b.extra["timber"]["signals"] = signals
    # ---- up in the street, the café, the High Dive
    for s in (-1.0, 1.0):
        b.rig("rw_street", 0.0, STOREY_Y, s * HUB_Z, s=s)
    b.rig("rw_cafe", TWINS[0], STOREY_Y, 0.0)
    b.rig("rw_diver", -158.0, STOREY_Y, 0.0, q=[-188.0, POND_TOP, 0.0])
    # ---- sun through the crowns
    spots = ((-330.0, -118.0, 10.0), (-210.0, -128.0, 9.0), (-150.0, -36.0, 11.0), (-246.0, 30.0, 10.0), (-372.0, 24.0, 9.0),
             (-292.0, 186.0, 9.0), (-150.0, 104.0, 8.0), (-34.0, -160.0, 11.0), (26.0, -204.0, 9.0), (-22.0, 176.0, 10.0), (34.0, 156.0, 9.0),
             (SINK[0], SINK[1], 12.0), (176.0, 30.0, 9.0), (182.0, -40.0, 9.0), (224.0, 60.0, 11.0), (236.0, -70.0, 11.0), (316.0, -66.0, 10.0),
             (348.0, 66.0, 11.0), (120.0, 200.0, 10.0), (-118.0, -158.0, 8.0), (328.0, 124.0, 9.0), (330.0, -126.0, 9.0))
    b.rig("rw_beams", 0.0, 30.0, 0.0, pts=[b.at(x, max(0.5, ground_at(x, z)), z) + [w, 130.0] for x, z, w in spots])
    b.rig("rw_needles", 0.0, 40.0, 0.0)
    damp = [(-246.0, 8.0, -14.0, 22.0), (-206.0, 8.0, 16.0, 24.0), (-226.0, 8.4, 30.0, 18.0), (-186.0, 8.4, -22.0, 18.0), (-142.0, 9.6, 0.0, 14.0),
            (236.0, 11.6, -196.0, 20.0), (230.0, 7.0, -150.0, 18.0), (226.0, 6.2, -96.0, 20.0), (230.0, 5.6, -44.0, 24.0), (236.0, 5.2, 24.0, 24.0),
            (238.0, 5.0, 86.0, 20.0), (236.0, 5.0, 146.0, 18.0), (230.0, 5.4, 190.0, 18.0), (0.0, 20.0, -106.0, 12.0), (0.0, 20.0, 106.0, 12.0)]
    b.rig("rw_mist", 0.0, 8.0, 0.0, pts=[b.at(x, y, z) + [s] for x, y, z, s in damp])
    # ---- things that live here
    runs = [(-184.0, -170.0, 10.0), (-104.0, 130.0, 17.0), (82.0, -146.0, 14.0), (82.0, 146.0, 14.0), (322.0, -100.0, 13.0), (322.0, 100.0, 13.0),
            (-296.0, 66.0, 15.0), (-82.0, -178.0, 16.0)]
    b.rig("rw_squirrels", 0.0, 30.0, 0.0, pts=[b.at(x, ground_at(x, z), z) + [r] for x, z, r in runs])
    taps = [(-104.0, 42.0, -111.0, math.pi), (82.0, 52.0, 130.6, 0.0), (-279.4, 30.0, -66.0, -PI2), (322.0, 62.0, -85.4, math.pi)]
    b.rig("rw_pecker", 0.0, 40.0, 0.0, pts=[b.at(x, y, z) + [round(yaw, 4)] for x, y, z, yaw in taps])
    flies = [(0.0, 24.0, 172.0), (-38.0, 24.0, 196.0), (34.0, 26.0, -150.0), (-36.0, 26.0, -156.0), (160.0, 34.0, 40.0), (96.0, 30.0, -40.0),
             (330.0, 40.0, 84.0), (-320.0, 8.0, 104.0)]
    b.rig("rw_butterflies", 0.0, 24.0, 0.0, pts=[b.at(*q) for q in flies])
    b.rig("rw_birds", 40.0, 118.0, 20.0, bird="crow", mode="soar", n=6, r=92.0)
    b.rig("rw_birds", 300.0, 104.0, 40.0, bird="crow", mode="soar", n=4, r=54.0)
    b.rig("rw_birds", -232.0, POND_TOP, 4.0, bird="duck", mode="swim", n=6, r=24.0, water=POND_TOP,
          area=[b.ox - 262.0, b.ox - 204.0, b.oz - 18.0, b.oz + 30.0])
    # ---- a sign, and what it is about
    sx, sz = -60.0, -160.0
    sg = ground_at(sx, sz)
    _park_sign(b, sx, sg, sz, "SLUG CROSSING. TAKE YOUR TIME", "z+", 9.0, 2.8, 3.0)
    b.rig("rw_slug", sx, sg + 6.0, sz + 0.1)
