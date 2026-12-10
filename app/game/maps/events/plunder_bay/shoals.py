"""Waterspout Shoals: a wide, shallow sea at hot, hazy noon -- turquoise over
white sand, the thunderheads standing all round the horizon -- and on the
shoals the sandbars, the coral heads, the sea grass, and the wrecks of the
ships that ran aground here.  In the middle the salvagers have built their
platform on piles at the lip of the blue hole: a plank deck with the
derrick leaning out over the hole and the diving bell going down on its
chain, the winch house and the pump house, the salvage master's office up
on its own deck -- and the idol they brought up from the bottom, on its
altar.  North on Wreck Bar a sloop lies capsized, keel to the sky, with a
breach in her side you can climb in through; south on Mangrove Key the
salvagers live in the stern of a great ship that washed up there, the
mangroves round it.  Out on the shoals: a frigate's bow standing up out
of the sea, masts leaning out of the water, limestone rocks undercut by
the sea into mushrooms, beacons on the bars.

Layout (north is -z; the Scarlet Corsairs' ship off the west shore, the
Azure Buccaneers' off the east)::

    z -90            ( Wreck Bar: the capsized sloop )
                 the Anvil                            the Anvil
    z -44   Gull Bar     stones    ( THE BLUE HOLE )    stones     Gull Bar
   SCARLET   landing  the Gut  bow  [ the salvage ]  bow  the Gut  landing  MARLIN
    QUEEN      bar    ford, boardwalk [ platform  ] boardwalk, ford   bar
    z  44   Turtle Bar   the hulk                       the hulk   Turtle Bar
    z  94            ( Mangrove Key: the stern house )

The halves are mirror images, and almost all of it is wading water: the
bars are dry and quick, the shallows slow you down, the Gut (the channel
in front of each landing bar) and the blue hole slow you down more.  Ways
over the Gut: stepping stones in the north, the ford in the middle, the
boardwalk's bridge -- the boardwalk runs from the landing bar to the
platform at the height of its deck, with two gaps in it to jump -- and in
the south a hulk lying across it, keel up.

The twist is the waterspouts (``extra["twist"] = "spouts"``,
app/game/worlds/plunder_twists.py): funnels come down out of the
thunderheads and wander over the shoals from one ``spout`` mark to
another, dragging at everybody near, flinging whoever they reach (and
what they carry), sucking up loose treasure to throw it down somewhere
else and bringing more up off the bottom.  A cannonball through one
breaks it.
"""
from __future__ import annotations

import math
import random

from ..calamity_coast.town import skirt
from ..kit import ArenaArea, carve, flight, gable, holed_wall, sign_decal, slab
from .common import IRON, ROPE, SEA_TOP, SEABED, SHIP_X, SHORE_X, TIMBER, Isle, galleon
from .sirenreef import _noise
from .wilds import mirror

HALF = (170.0, 120.0)
SKY = {"top": "#4f8fd6", "horizon": "#eef2ec", "sun": [0.12, 0.96, 0.24], "clouds": 0.55, "tint": "#fff6e2"}
AMBIENT = "#d8dcd6"
GROUND = "#2e9ab2"
FOG = 620.0

# ----------------------------------------------------------------- colours
SAND = ("#f3e7c6", "#eee0ba", "#f6ecd0")          # dry, up on the bars
BEACH = ("#e9d8aa", "#e3d0a0")                    # just over the water
WET = ("#d6c290", "#cfb986")                      # at the water's edge
SHOAL = ("#e8dfb8", "#e1d6ac", "#ece4c2")         # a little under the water
FLAT = ("#dcd2a8", "#d6cba0", "#e0d8b0")          # the shoals' floor
GUT = ("#6aa0aa", "#5e94a0", "#74a8b0")
DEEP = ("#2e6a84", "#245e7a", "#1e5070", "#184466", "#12385a", "#0e2e4e", "#0a2442", "#081c38", "#06162c",
        "#041024")
RIM = ("#d0c6a2", "#c8be98")
WATER = "#3cc2cc"
SEA = "#2a9ab8"
SEAGRASS = ("#5a9a52", "#68aa5c", "#4e8e4a")
CORAL = ("#f28a8a", "#f4a85a", "#d878b8", "#b890e0", "#f0d060", "#ff9a7a")
REEF = ("#c8b8a4", "#bca892", "#d4c4ae")
LIME = ("#ddd5c0", "#d2c9b2", "#c6bda6")          # the mushroom rocks' limestone
NOTCH = ("#8a8472", "#7a7462")
JUNGLE = ("#3e8a3a", "#4a9a42", "#2e7a32", "#5aa84a")
TIMBERS = ("#8a6a46", "#7a5c3c", "#9a7a52")
BLEACHED = ("#b8aa92", "#a89a82", "#c8bca4")      # sun-bleached wreck wood
HULLS = ("#4a3a2a", "#5a4630", "#3e3024")
PLANKS_IN = "#a08460"
PLANKS_OUT = "#9a8262"
WEED = "#4e6e3a"
BARNACLE = "#e8e4d8"
BRASS = "#c8a040"
RUST = "#8a4a2a"
TIN = ("#9aa2a8", "#a88a6a", "#8a9298")           # corrugated roofs, rusting
CANVAS = ("#ece4cc", "#e0d6b8")
OCHRE = "#c89a3a"

# ------------------------------------------------------------------ layout
DECK = 4.4                                    # the salvage platform's deck (and the boardwalk's)
PLAT = (-20.0, 20.0, 2.0, 26.0)
OFFICE = 10.6                                 # the office's own deck, over the south end of it
BOARD_Z = 14.0                                # the boardwalk's middle line
BOARD_W = 3.2
BOARD_GAPS = ((44.0, 47.0), (62.0, 65.5))
BOARD_END = 99.0
MAST = (0.0, 4.6)                             # the derrick's mast
TIP = (DECK + 20.6, -14.0)                    # its boom's end, over the middle of the hole
HOLE = (0.0, -14.0)                           # the blue hole
HOLE_R = 20.0
HOLE_SQ = (0.0, 22.0, -40.0, 8.0)             # the square its terraces are built in (east half)
HOLE_BASE = -14.4
GUT_X = (78.0, 92.0)                          # the channel in front of each landing bar
GUT_Z = 72.0
GUT_BED = -4.6
SLOOP = (0.0, -90.0)                          # the capsized sloop on Wreck Bar
STERN = (0.0, 94.0)                           # the stern house on Mangrove Key
NORTH = -118.0
SOUTH = 118.0

LAND_P = [(92.0, -2.6), (94.0, -1.4), (96.0, 0.0), (99.0, 1.4), (102.0, 2.4), (106.0, 2.8), (109.0, 2.2),
          (112.0, 1.6)]
# the bars (east half): centre, radii, turn, top, how much of it is flat-topped
BARS = [
    (56.0, -44.0, 23.0, 9.0, 0.32, 2.4, 0.35),      # Gull Bar
    (58.0, 44.0, 22.0, 9.5, -0.28, 2.0, 0.40),      # Turtle Bar
    (64.0, 2.0, 9.0, 5.5, 0.10, 0.8, 0.35),         # the Middle Bar
    (31.0, -24.0, 7.0, 4.5, 0.50, 0.4, 0.30),       # the sand spits off the platform
    (32.0, 27.0, 7.5, 4.5, -0.40, 0.4, 0.30),
    (0.0, -91.0, 34.0, 13.0, 0.00, 1.8, 0.50),      # Wreck Bar (across the middle)
    (0.0, 94.0, 36.0, 15.0, 0.00, 2.0, 0.60),       # Mangrove Key
    (98.0, -78.0, 15.0, 10.0, 0.25, 1.6, 0.35),     # the Anvil's cay
    (96.0, 78.0, 13.0, 9.0, -0.20, 1.4, 0.35),      # the Sisters' cay
]
DUNES = [
    (103.0, -22.0, 4.5, 8.0, 0.10, 1.6), (101.0, 22.0, 5.0, 8.0, -0.15, 2.0), (106.0, -2.0, 3.0, 4.0, 0.0, 0.8),
    (60.0, -46.0, 6.0, 3.0, 0.32, 1.6), (50.0, -46.0, 4.0, 2.4, 0.32, 0.8),
    (55.0, 46.0, 5.5, 3.0, -0.28, 1.2),
    (22.0, -93.0, 7.0, 4.0, 0.0, 1.2), (20.0, 97.0, 8.0, 4.0, 0.0, 1.0),
    (94.0, -75.0, 5.0, 4.0, 0.0, 0.8),
]
# limestone rocks the sea has undercut into mushrooms: (x, z, width, depth, top)
MUSHROOMS = [(104.0, -84.0, 14.0, 12.0, 14.0), (101.0, 84.0, 10.0, 9.0, 12.0), (90.0, 91.0, 7.0, 6.0, 8.6),
             (107.0, 72.0, 6.0, 6.0, 7.0), (24.0, -66.0, 9.0, 8.0, 9.0), (22.0, 66.0, 8.0, 8.0, 8.2)]
CORALS = [(20.0, -46.0, 2.6), (36.0, -76.0, 3.0), (66.0, -66.0, 2.4), (74.0, -24.0, 2.2), (44.0, 4.0, 2.4),
          (70.0, 62.0, 2.6), (80.0, 100.0, 2.8), (40.0, 106.0, 2.4), (106.0, 102.0, 3.0), (108.0, -104.0, 3.0),
          (30.0, -86.0, 2.2), (14.0, 40.0, 2.0)]
GARDENS = [(46.0, -26.0), (36.0, 30.0), (60.0, 76.0)]
MEADOWS = [(40.0, -14.0, 12.0, 7.0), (68.0, 26.0, 9.0, 8.0), (28.0, 52.0, 14.0, 8.0), (54.0, -70.0, 12.0, 8.0),
           (16.0, 74.0, 10.0, 7.0), (70.0, -92.0, 12.0, 7.0), (100.0, 50.0, 7.0, 9.0)]
STONES = [(76.0, -41.0), (79.6, -39.6), (83.2, -41.2), (86.8, -39.4), (90.4, -41.0), (93.8, -39.8)]
FRIGATE = [(38.0, 41.0, 1.0, 4.6), (41.0, 44.0, 2.6, 4.4), (44.0, 47.0, 4.2, 4.0), (47.0, 50.0, 5.8, 3.6),
           (50.0, 53.0, 7.4, 3.0), (53.0, 55.6, 9.0, 2.2), (55.6, 57.4, 10.4, 1.3)]
FRIGATE_Z = -12.0
STERN_STAIRS = (9.0, 12.0)                    # the stern house's outside stairs (east; the west is their mirror)
PALMS = []                                    # where each palm's crown is (for the rigs)


# =============================================================== the shape
def _ell(x: float, z: float, cx: float, cz: float, rx: float, rz: float, a: float = 0.0) -> float:
    dx, dz = x - cx, z - cz
    c, s = math.cos(a), math.sin(a)
    return math.hypot((dx * c + dz * s) / rx, (-dx * s + dz * c) / rz)


def _bump(d: float, top: float, core: float, low: float = SEABED) -> float:
    """A bar's profile: flat on top out to ``core``, then easing down to the
    bed at the rim."""
    if d >= 1.0:
        return low
    if d <= core:
        return top
    k = (d - core) / (1.0 - core)
    k = k * k * (3.0 - 2.0 * k)
    return top + (low - top) * k


def _interp(points, x: float) -> float:
    if x <= points[0][0]:
        return points[0][1]
    for (xa, ya), (xb, yb) in zip(points, points[1:]):
        if x <= xb:
            return ya + (yb - ya) * (x - xa) / (xb - xa)
    return points[-1][1]


def _landing(x: float, z: float) -> float:
    """The landing bar each ship's walkways come ashore on."""
    if x < 90.0:
        return SEABED
    az = abs(z)
    along = 1.0 if az <= 34.0 else max(0.0, 1.0 - (az - 34.0) / 16.0)
    if along <= 0.0:
        return SEABED
    return SEABED + (_interp(LAND_P, x) - SEABED) * along


def _shoal(x: float, z: float) -> float:
    """The bed and the bars east of x = 0 (the west is its mirror)."""
    h = SEABED
    n = _noise(x * 0.7 + 11.0, z * 0.7 - 5.0)
    if n > 0.6:
        h = SEABED + 0.4 + min(1.2, (n - 0.6) * 1.5)
    h = max(h, _landing(x, z))
    for cx, cz, rx, rz, a, top, core in BARS:
        h = max(h, _bump(_ell(x, z, cx, cz, rx, rz, a), top, core))
    if h > SEA_TOP:
        for cx, cz, rx, rz, a, add in DUNES:
            d = _ell(x, z, cx, cz, rx, rz, a)
            if d < 1.0:
                h += add * (1.0 - d * d)
        h += 0.3 * _noise(x * 1.9 + 3.0, z * 1.9)
    return h


def _hole(x: float, z: float) -> float:
    """The blue hole: terraces going down a step at a time into the dark."""
    r = math.hypot(x - HOLE[0], z - HOLE[1])
    if r >= HOLE_R:
        return _shoal(x, z)
    ring = int((HOLE_R - r) / 2.2)
    return SEABED - 1.0 * (ring + 1)


def _gut(x: float, z: float) -> float:
    """The Gut: deep water in front of the landing bar, the ford across it
    in the middle."""
    return _bump(_ell(x, z, 85.0, 0.0, 9.0, 11.0), 0.4, 0.45, low=GUT_BED)


def bed_at(x: float, z: float) -> float:
    """Where the ground is under (x, z), near enough (no jitter)."""
    ax = abs(x)
    if HOLE_SQ[0] <= ax < HOLE_SQ[1] and HOLE_SQ[2] <= z < HOLE_SQ[3]:
        return _hole(ax, z)
    if GUT_X[0] <= ax < GUT_X[1] and abs(z) < GUT_Z:
        return _gut(ax, z)
    return _shoal(ax, z)


def floor(b: ArenaArea, x: float, z: float, below: float = 60.0) -> float:
    """The highest solid top under (x, z) at or below ``below`` -- the sea
    bed included (the kit's surface stops at 0)."""
    wx, wz = x + b.ox, z + b.oz
    best = -40.0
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


def highest(b: ArenaArea, r, below: float = 60.0) -> float:
    """The highest top anywhere over a rectangle."""
    x0, x1, z0, z1 = r
    return max(floor(b, x0 + (x1 - x0) * i / 4.0, z0 + (z1 - z0) * j / 4.0, below)
               for i in range(5) for j in range(5))


# ============================================================== the sands
def _colour(h: float, rng: random.Random) -> str:
    if h >= 1.6:
        return rng.choice(SAND)
    if h >= 0.2:
        return rng.choice(BEACH)
    if h >= -1.6:
        return rng.choice(WET)
    if h >= -2.8:
        return rng.choice(SHOAL)
    return rng.choice(FLAT)


def _hole_colour(h: float, x: float, z: float, rng: random.Random) -> str:
    if math.hypot(x - HOLE[0], z - HOLE[1]) >= HOLE_R:
        return rng.choice(RIM)
    ring = int(round(SEABED - h)) - 1
    return DEEP[min(len(DEEP) - 1, max(0, ring))]


def _gut_colour(h: float, x: float, z: float, rng: random.Random) -> str:
    if h > -1.6:
        return _colour(h, rng)
    return rng.choice(GUT) if h < -4.0 else rng.choice(FLAT)


def _overlaps(r, o) -> bool:
    return r[0] < o[1] and r[1] > o[0] and r[2] < o[3] and r[3] > o[2]


def sands(isle: Isle, area, height, cell, keep=(), base: float = SEABED, quant: float = 0.4,
          lowest: float = 0.3, jitter: float = 0.25, colour=None, caps: bool = True):
    """A field of sand in columns over ``area`` and its mirror across x = 0:
    files and rows of uneven width (``cell``), each column's top
    ``height(x, z)`` stepped to ``quant`` with a little jitter, standing on
    ``base`` -- cut round whatever is in ``keep``, so the sand comes right
    up to it -- some with sea grass, ripples, wrack, tufts of grass or
    shells on top.  Returns each (east) column's (rect, top)."""
    b = isle.b
    rng = isle.rng
    x0, x1, z0, z1 = area

    def cuts(a0, a1):
        out = [a0]
        while a1 - out[-1] > cell[1] * 1.4:
            out.append(out[-1] + rng.uniform(*cell))
        out.append(a1)
        return out

    made = []
    xs, zs = cuts(x0, x1), cuts(z0, z1)
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            r = (xs[i], xs[i + 1], zs[j], zs[j + 1])
            holes = [o for o in keep if _overlaps(r, o)]
            pieces = carve(r, holes) if holes else [r]
            pieces = [p for p in pieces if p[1] - p[0] > 0.3 and p[3] - p[2] > 0.3]
            if not pieces:
                continue
            cx, cz = (r[0] + r[1]) / 2.0, (r[2] + r[3]) / 2.0
            h = height(cx, cz)
            if h is None:
                continue
            h = round((h + rng.uniform(-jitter, jitter)) / quant) * quant
            if abs(h - SEA_TOP) < 0.05:
                h -= quant
            if h < base + lowest:
                continue
            col = colour(h, cx, cz, rng) if colour else _colour(h, rng)
            cap = None
            if caps and not holes:
                roll = rng.random()
                if h < -1.6:
                    if roll < 0.1:
                        cap = ("grass", rng.choice(SEAGRASS))
                    elif roll < 0.15:
                        cap = ("ripples", "")
                elif h < 0.2:
                    if roll < 0.08:
                        cap = ("wrack", WEED)
                elif roll < 0.08:
                    cap = ("tuft", rng.choice(("#9ab86a", "#8aaa5a", "#a8c070")))
                elif roll < 0.11:
                    cap = ("shells", "")
            for piece in pieces:
                for sx in (1.0, -1.0):
                    rr = piece if sx > 0 else mirror(piece)
                    b.box([(rr[0] + rr[1]) / 2.0, (base + h) / 2.0, (rr[2] + rr[3]) / 2.0],
                          [rr[1] - rr[0], h - base, rr[3] - rr[2]], col, studs=True)
                    if cap is not None:
                        _cap(b, rng, rr, h, cap)
                made.append((piece, h))
    return made


def _cap(b: ArenaArea, rng: random.Random, r, h: float, cap) -> None:
    """What lies on a column's top: never more than a hand high (nothing to
    walk through)."""
    kind, colour = cap
    cx, cz = (r[0] + r[1]) / 2.0, (r[2] + r[3]) / 2.0
    w, d = r[1] - r[0], r[3] - r[2]
    if kind == "grass":
        b.box([cx, h + 0.18, cz], [w * 0.7, 0.36, d * 0.6], colour, collide=False)
    elif kind == "ripples":
        b.box([cx, h + 0.08, cz], [w * 0.8, 0.16, 0.5], "#f2eacc", collide=False)
    elif kind == "wrack":
        b.box([cx, h + 0.08, cz], [w * 0.85, 0.16, 0.7], colour, collide=False)
    elif kind == "tuft":
        b.box([cx, h + 0.15, cz], [w * 0.5, 0.3, d * 0.4], colour, collide=False)
    else:
        for k in range(2):
            b.box([cx + rng.uniform(-w * 0.3, w * 0.3), h + 0.1, cz + rng.uniform(-d * 0.3, d * 0.3)],
                  [0.5, 0.2, 0.4], rng.choice(("#f6e0d6", "#efcfc4", "#f9eae2", "#f4b8a0")), collide=False)


# =========================================================== the sea, the bed
def _sea(isle: Isle) -> None:
    """The bed under everything, one sheet of water over all of it, and the
    open sea out past the edge of the world."""
    b = isle.b
    hx, hz = HALF
    m = b.margin
    whole = (-hx - m, hx + m, -hz - m, hz + m)
    lagoon = (-SHORE_X, SHORE_X, -hz - m, hz + m)
    gut = (GUT_X[0], GUT_X[1], -GUT_Z, GUT_Z)
    square = (-HOLE_SQ[1], HOLE_SQ[1], HOLE_SQ[2], HOLE_SQ[3])
    for k, piece in enumerate(carve(lagoon, [gut, mirror(gut), square])):
        slab(b, piece, SEABED, 3.0, FLAT[k % len(FLAT)], studs=True)
    for r in ((SHORE_X, hx + m, -hz - m, hz + m), (-hx - m, -SHORE_X, -hz - m, hz + m)):
        slab(b, r, SEABED, 3.0, "#62a8ae", studs=True)
    for r in (gut, mirror(gut)):
        slab(b, r, GUT_BED, 3.0, GUT[0], studs=True)
    slab(b, square, HOLE_BASE, 3.0, DEEP[-1], studs=True)
    isle.water(whole, HOLE_BASE, colour=WATER, alpha=0.46)
    far = 1500.0
    for x0, x1, z0, z1 in ((-hx - m - far, -hx - m, -hz - m - far, hz + m + far),
                           (hx + m, hx + m + far, -hz - m - far, hz + m + far),
                           (-hx - m, hx + m, -hz - m - far, -hz - m),
                           (-hx - m, hx + m, hz + m, hz + m + far)):
        b.box([(x0 + x1) / 2.0, (HOLE_BASE + SEA_TOP) / 2.0, (z0 + z1) / 2.0],
              [x1 - x0, SEA_TOP - HOLE_BASE, z1 - z0], SEA, material="glass", alpha=0.62, collide=False)


def _edges(isle: Isle) -> None:
    """The outer reef, round the edge of the world: coral rock awash."""
    b = isle.b
    hx, hz = HALF
    rng = isle.rng
    m = b.margin
    for k in range(16):
        z = -hz - m + (k + 0.5) * (2 * hz + 2 * m) / 16.0
        h = rng.choice((-1.8, -1.4, -0.6, 0.2, 0.8))
        d = (2 * hz + 2 * m) / 16.0 - rng.uniform(1.0, 4.0)
        w = rng.uniform(5.0, m - 3.0)
        jit = rng.uniform(-1.5, 1.5)
        for sgn in (-1.0, 1.0):
            b.box([sgn * (hx + m / 2.0 + jit), (SEABED + h) / 2.0, z], [w, h - SEABED, d], REEF[k % 3], studs=True)
    for k in range(20):
        x = -hx + (k + 0.5) * 2 * hx / 20.0
        for sgn in (-1.0, 1.0):
            h = rng.choice((-1.8, -1.4, -0.6, 0.2, 0.6))
            b.box([x, (SEABED + h) / 2.0, sgn * (hz + m / 2.0) + rng.uniform(-1.5, 1.5)],
                  [2 * hx / 20.0 - rng.uniform(1.0, 4.0), h - SEABED, rng.uniform(5.0, m - 3.0)],
                  REEF[(k + 1) % 3], studs=True)
    skirt(b, hx, hz, "#1a5a78", reach=1500.0, top=HOLE_BASE - 3.05)


def _shoals(isle: Isle) -> None:
    """The sand: the bars and the flats, the Gut, the blue hole -- cut round
    the wrecks, the stern house and the rocks that stand in it."""
    keep = [(GUT_X[0], GUT_X[1], -GUT_Z, GUT_Z), HOLE_SQ,
            (0.0, 15.0, SLOOP[1] - 6.0, SLOOP[1] + 6.0), (15.0, 16.2, SLOOP[1] - 0.4, SLOOP[1] + 0.4),
            (0.0, 9.0, STERN[1] - 6.0, STERN[1] + 6.0),
            (STERN_STAIRS[0], STERN_STAIRS[1], STERN[1] - 3.6, STERN[1] + 9.0),
            (FRIGATE[0][0], FRIGATE[-1][1], FRIGATE_Z - FRIGATE[0][3], FRIGATE_Z + FRIGATE[0][3])]
    keep += [(x - w * 0.25, x + w * 0.25, z - d * 0.25, z + d * 0.25) for x, z, w, d, _ in MUSHROOMS]
    sands(isle, (0.0, SHORE_X, NORTH, SOUTH), _shoal, (5.6, 8.0), keep=keep)
    sands(isle, (GUT_X[0], GUT_X[1], -GUT_Z, GUT_Z), _gut, (3.4, 5.0), base=GUT_BED, colour=_gut_colour)
    sands(isle, HOLE_SQ, _hole, (3.2, 4.6), base=HOLE_BASE, quant=0.2, jitter=0.0, colour=_hole_colour,
          caps=False)


# ================================================================= coral
def _corals(isle: Isle) -> None:
    """Coral heads on the bed, most just under the water, a few awash."""
    b = isle.b
    for k, (x, z, s) in enumerate(CORALS):
        for sgn in (1.0, -1.0):
            X = sgn * x
            bed = bed_at(x, z) - 0.4
            top = bed + s * 0.7 + (k % 3) * 0.35
            if abs(top - SEA_TOP) < 0.15:
                top -= 0.3
            b.box([X, (bed + top) / 2.0, z], [s, top - bed, s * 0.9], CORAL[k % 6], studs=True)
            t2 = bed + (top - bed) * 0.65
            b.box([X + sgn * s * 0.55, (bed + t2) / 2.0, z + s * 0.4], [s * 0.6, t2 - bed, s * 0.6],
                  CORAL[(k + 2) % 6], studs=True)
            # a brain coral on top of some
            if k % 2:
                b.cyl([X, top + 0.25, z], [s * 0.7, 0.5, s * 0.7], CORAL[(k + 4) % 6])


def _gardens(isle: Isle) -> None:
    """Coral gardens -- clusters of heads in all their colours just under
    the water -- and meadows of sea grass on the sand."""
    b = isle.b
    rng = isle.rng
    for k, (x, z) in enumerate(GARDENS):
        for j, (dx, dz, s) in enumerate(((0.0, 0.0, 2.4), (2.8, 1.4, 1.8), (-2.4, 1.8, 1.6), (0.6, -2.6, 2.0))):
            for sgn in (1.0, -1.0):
                X = sgn * (x + dx)
                bed = bed_at(x + dx, z + dz) - 0.4
                top = min(SEA_TOP - 0.45, bed + s * 0.8 + (j % 2) * 0.4)
                b.box([X, (bed + top) / 2.0, z + dz], [s, top - bed, s * 0.85], CORAL[(k + j) % 6], studs=True)
                if j % 2 == 0:
                    b.cyl([X, top + 0.2, z + dz], [s * 0.75, 0.4, s * 0.75], CORAL[(k + j + 3) % 6])
    for k, (x, z, w, d) in enumerate(MEADOWS):
        pieces = [(x - w / 2.0, x + w / 2.0, z - d / 2.0, z + d / 2.0),
                  (x + w / 2.0, x + w / 2.0 + w * 0.4, z - d * 0.3, z + d * 0.2),
                  (x - w / 2.0 - w * 0.3, x - w / 2.0, z - d * 0.1, z + d * 0.45)]
        for j, r in enumerate(pieces):
            col = ("#3e8a5e", "#4a9a6a", "#357a52")[(k + j) % 3]
            for sgn in (1.0, -1.0):
                rr = r if sgn > 0 else mirror(r)
                b.box([(rr[0] + rr[1]) / 2.0, SEABED + 0.15, (rr[2] + rr[3]) / 2.0], [rr[1] - rr[0], 0.3, rr[3] - rr[2]],
                      col, collide=False)
        rng.random()


def _ruins(isle: Isle) -> None:
    """Out in the open water: the stumps of an old pier, and a fish weir --
    a fence of stakes in a V, a trap at its point."""
    b = isle.b
    rng = isle.rng
    for sgn in (1.0, -1.0):
        X = sgn
        for k in range(5):
            for dz in (-1.8, 1.8):
                x, z = 54.0 + k * 4.4, 96.0 + dz
                bed = bed_at(x, z) - 0.4
                top = SEA_TOP + (0.6, 2.2, 1.2, 3.0, 0.4)[(k + (dz > 0)) % 5]
                b.cyl([X * x, (bed + top) / 2.0, z], [1.0, top - bed, 1.0], BLEACHED[(k + int(dz > 0)) % 3])
        for k in range(7):
            for e in (-1.0, 1.0):
                x, z = 30.0 + k * 1.5, -96.0 + e * (1.0 + k * 1.1)
                bed = bed_at(x, z) - 0.4
                top = SEA_TOP + 1.6 + rng.uniform(-0.3, 0.3)
                b.cyl([X * x, (bed + top) / 2.0, z], [0.4, top - bed, 0.4], TIMBERS[1])
        bed = bed_at(28.0, -96.0) - 0.4
        b.cyl([X * 28.0, (bed + SEA_TOP + 0.8) / 2.0, -96.0], [2.6, SEA_TOP + 0.8 - bed, 2.6], "#8a7a5a")


# ======================================================== the mushroom rocks
def _mushroom(isle: Isle, x: float, z: float, w: float, d: float, top: float) -> None:
    """A limestone rock the sea has eaten away at the waterline: a narrow
    dark stem, the body overhanging it, jungle on top."""
    b = isle.b
    rng = isle.rng
    bed = SEABED - 0.4
    waist = max(SEA_TOP + 1.0, bed_at(x, z) + 0.8)
    body = waist + 1.4
    b.box([x, (bed + waist) / 2.0, z], [w * 0.5, waist - bed, d * 0.5], NOTCH[0], studs=True)
    b.box([x, (waist + body) / 2.0, z], [w * 0.7, body - waist, d * 0.7], NOTCH[1], studs=True)
    b.box([x, (body + top - 2.2) / 2.0, z], [w, top - 2.2 - body, d], LIME[0], studs=True)
    b.box([x, top - 1.9, z], [w * 1.1, 0.6, d * 1.1], LIME[2], studs=True)
    b.box([x + rng.uniform(-0.6, 0.6), top - 0.8, z + rng.uniform(-0.6, 0.6)], [w * 0.86, 1.6, d * 0.86], LIME[1],
          studs=True)
    # weathering down the faces (thin, but solid: nothing to walk through)
    for k in ((0, 2) if w >= 9.0 else ()):
        u = (k - 1) * w * 0.3
        hi = top - 2.4
        lo = max(body + 0.4, hi - 4.0)
        if hi - lo > 0.6:
            b.box([x + u, (lo + hi) / 2.0, z + d / 2.0 + 0.03], [0.8, hi - lo, 0.06], LIME[2])
            b.box([x - u, (lo + hi) / 2.0 - 0.2, z - d / 2.0 - 0.03], [0.7, hi - lo - 0.4, 0.06], LIME[2])
    # the jungle on top, and its vines over the edge, out of anybody's reach
    for k in range(3):
        a = k * math.tau / 3.0 + rng.uniform(-0.4, 0.4)
        r = min(w, d) * 0.22
        s = min(w, d) * rng.uniform(0.55, 0.72)
        b.sphere([x + math.cos(a) * r, top + s * 0.3, z + math.sin(a) * r], [s, s * 0.7, s], JUNGLE[k % 4],
                 collide=False)
    b.sphere([x, top + min(w, d) * 0.4, z], [min(w, d) * 0.5, min(w, d) * 0.45, min(w, d) * 0.5], JUNGLE[3],
             collide=False)
    for k in range(2):
        vx = x + rng.uniform(-w * 0.4, w * 0.4)
        low = max(top - 6.0, waist + 7.4)
        if low < top - 2.8:
            b.box([vx, (low + top - 2.2) / 2.0, z + d * 0.5 + 0.2], [0.5, top - 2.2 - low, 0.1], JUNGLE[k % 3],
                  collide=False)


def _mushrooms(isle: Isle) -> None:
    for x, z, w, d, top in MUSHROOMS:
        for sgn in (1.0, -1.0):
            _mushroom(isle, sgn * x, z, w, d, top)


# ====================================================== the salvage platform
def _rail(b: ArenaArea, axis: str, at: float, a0: float, a1: float, y: float, step: float = 8.0) -> None:
    """A rope rail on posts along an edge: posts solid, the rope at chest
    height solid too (you jump it, you do not walk through it)."""
    n = max(1, int(math.ceil((a1 - a0) / step)))
    for k in range(n + 1):
        u = a0 + (a1 - a0) * k / n
        x, z = (u, at) if axis == "x" else (at, u)
        b.cyl([x, y + 1.45, z], [0.5, 2.9, 0.5], TIMBERS[1])
    mid = (a0 + a1) / 2.0
    if axis == "x":
        b.box([mid, y + 2.5, at], [a1 - a0, 0.22, 0.22], ROPE)
    else:
        b.box([at, y + 2.5, mid], [0.22, 0.22, a1 - a0], ROPE)


def _rope(b: ArenaArea, a, c, thick: float = 0.16, colour: str = ROPE) -> None:
    """A rope (never solid) from point a to point c."""
    vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    length = math.sqrt(vx * vx + vy * vy + vz * vz)
    b.box([(a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0], [thick, length, thick], colour,
          collide=False, r=[math.acos(max(-1.0, min(1.0, vy / length))), math.atan2(vx, vz), 0.0])


def _platform(isle: Isle) -> None:
    """The salvagers' platform: a plank deck on piles at the lip of the blue
    hole; the derrick at its north edge with its boom out over the hole;
    the winch house and the pump house; the office up on its own deck over
    the south end; the salvage stacked in the corners; the idol."""
    b = isle.b
    x0, x1, z0, z1 = PLAT
    for k, (a, c) in enumerate(((x0, -7.0), (-7.0, 7.0), (7.0, x1))):
        slab(b, (a, c, z0, z1), DECK, 0.6, TIMBERS[(k + 1) % 3], studs=True)
    # the frame along its edges, under the planks
    for r in ((x0 - 0.4, x1 + 0.4, z0 - 0.4, z0), (x0 - 0.4, -4.0, z1, z1 + 0.4), (4.0, x1 + 0.4, z1, z1 + 0.4)):
        b.box([(r[0] + r[1]) / 2.0, DECK - 1.1, (r[2] + r[3]) / 2.0], [r[1] - r[0], 1.0, r[3] - r[2]], HULLS[1])
    for sx in (-1.0, 1.0):
        edge = sx * (x1 + 0.2)
        for za, zb in ((z0, 4.0), (9.0, BOARD_Z - BOARD_W / 2.0), (BOARD_Z + BOARD_W / 2.0, z1)):
            b.box([edge, DECK - 1.1, (za + zb) / 2.0], [0.4, 1.0, zb - za], HULLS[1])
    # the piles, down to whatever is under them, weed at the waterline
    for x in (-19.0, -10.0, 0.0, 10.0, 19.0):
        for z in (3.0, 14.0, 25.0):
            bed = bed_at(x, z) - 0.6
            b.cyl([x, (bed + DECK - 0.6) / 2.0, z], [1.3, DECK - 0.6 - bed, 1.3], HULLS[2])
            b.cyl([x, SEA_TOP - 0.1, z], [1.45, 0.8, 1.45], WEED, collide=False)
    # rails: the north edge over the hole (open in the middle, where the bell
    # comes up), the south edge either side of the water stairs, the east
    # and west edges either side of the water stairs, the boardwalk and the
    # foot of the office stairs
    for a, c in ((x0 + 0.3, -6.0), (6.0, x1 - 0.3)):
        _rail(b, "x", z0 + 0.3, a, c, DECK)
    for a, c in ((x0 + 0.3, -4.2), (4.2, x1 - 0.3)):
        _rail(b, "x", z1 - 0.3, a, c, DECK)
    for sx in (-1.0, 1.0):
        for a, c in ((z0 + 0.6, 4.0), (9.2, BOARD_Z - BOARD_W / 2.0 - 0.2), (21.0, z1 - 0.6)):
            _rail(b, "z", sx * (x1 - 0.3), a, c, DECK)
    # water stairs: east and west off the north corners, south off the middle
    for sx in (-1.0, 1.0):
        flight(b, "x", sx * (x1 + 8.1), sx * x1, 4.2, 8.8, -2.2, DECK, TIMBERS[2], fill=SEABED - 1.2, rise=0.8)
    flight(b, "z", z1 + 8.1, z1, -4.0, 4.0, -2.2, DECK, TIMBERS[2], fill=SEABED - 0.6, rise=0.8)

    # ---- the derrick: its mast on the north edge, the boom out over the hole
    top = DECK + 26.0
    b.cyl([MAST[0], DECK + 0.5, MAST[1]], [2.6, 1.0, 2.6], HULLS[1])
    b.cyl([MAST[0], (DECK + 1.0 + top) / 2.0, MAST[1]], [1.5, top - DECK - 1.0, 1.5], TIMBER)
    b.box([MAST[0], top + 0.4, MAST[1]], [2.2, 0.8, 2.2], IRON, material="metal")
    pivot = (DECK + 7.2, MAST[1] - 0.8)
    dy, dz = TIP[0] - pivot[0], TIP[1] - pivot[1]
    length = math.hypot(dy, dz)
    b.box([0.0, (pivot[0] + TIP[0]) / 2.0, (pivot[1] + TIP[1]) / 2.0], [1.0, length, 1.0], TIMBERS[1],
          collide=False, r=[math.atan2(dz, dy), 0.0, 0.0])
    b.box([0.0, pivot[0], MAST[1] - 0.6], [1.8, 1.0, 1.2], IRON, material="metal", collide=False)
    # the topping lift from the masthead to the boom's end, and the backstays
    _rope(b, (0.0, top, MAST[1]), (0.0, TIP[0], TIP[1]))
    for sx in (-1.0, 1.0):
        _rope(b, (0.0, top, MAST[1]), (sx * (x1 - 0.3), DECK + 2.9, z1 - 0.3), thick=0.14)
    # chain coiled by the bell's landing
    for sx in (-1.0, 1.0):
        b.cyl([sx * 3.4, DECK + 0.25, 6.6], [2.2, 0.5, 2.2], IRON, material="metal")

    # ---- the winch house (west) and the pump house (east)
    h = 5.8
    for sx in (-1.0, 1.0):
        xa, xb = sorted((sx * 8.6, sx * 18.3))
        za, zb = 3.0, 9.4
        b.box([sx * 18.55, DECK + h / 2.0, (za + zb) / 2.0], [0.5, h, zb - za], TIMBERS[0])
        holed_wall(b, "z", sx * 8.85, 0.5, za + 0.5, zb - 0.5, DECK, DECK + h, TIMBERS[2],
                   holes=[(5.0, 8.0, DECK, DECK + 4.8)])
        holed_wall(b, "x", za + 0.25, 0.5, xa, xb, DECK, DECK + h, TIMBERS[1],
                   holes=[(sx * 13.7 - 1.4, sx * 13.7 + 1.4, DECK + 2.6, DECK + 4.4)])
        b.box([(xa + xb) / 2.0, DECK + h / 2.0, zb - 0.25], [xb - xa, h, 0.5], TIMBERS[1])
        # a roof of tin, rusting, stepped
        rx0, rx1 = sorted((sx * 8.0, sx * 19.4))
        slab(b, (rx0, rx1, za - 0.6, zb + 0.6), DECK + h + 0.3, 0.3, TIN[0])
        gable(b, (rx0 + 0.6, rx1 - 0.6, za, zb), DECK + h + 0.3, TIN[1 if sx < 0 else 2], along="x", tiers=3,
              rise=0.7, overhang=0.4)
    # inside the winch house: the boiler and its chimney (the drum is a rig)
    b.cyl([-16.6, DECK + 2.2, 5.6], [2.6, 4.4, 2.6], IRON, material="metal")
    b.cyl([-16.6, DECK + h + 2.6, 5.6], [0.9, 5.0, 0.9], IRON, material="metal")
    b.box([-11.8, DECK + 0.4, 6.2], [4.4, 0.8, 3.4], HULLS[2])
    # inside the pump house: the bench the air pump stands on (the pump is a
    # rig), a coil of hose
    b.box([13.8, DECK + 0.5, 6.4], [4.2, 1.0, 2.4], HULLS[2])
    b.cyl([17.0, DECK + 0.3, 4.6], [2.0, 0.6, 2.0], "#3a3a3a")
    # the air hose, out of the pump house and down into the hole
    b.box([13.8, DECK + 0.12, 2.6], [0.4, 0.24, 1.2], "#2a2a2a", collide=False)
    b.cyl([13.8, (SEA_TOP - 0.4 + DECK) / 2.0, 1.4], [0.4, DECK - SEA_TOP + 0.4, 0.4], "#2a2a2a")

    # ---- the office up on its own deck, and the stairs to it
    ox0, ox1, oz0, oz1 = -12.0, 12.0, 17.0, z1
    slab(b, (ox0, ox1, oz0, oz1), OFFICE, 0.6, TIMBERS[0], studs=True)
    for x, z in ((-11.5, 17.5), (11.5, 17.5), (-11.5, 25.5), (11.5, 25.5), (0.0, 17.5)):
        b.cyl([x, (DECK + OFFICE - 0.6) / 2.0, z], [0.9, OFFICE - 0.6 - DECK, 0.9], TIMBER)
    for sx in (-1.0, 1.0):
        flight(b, "x", sx * 18.6, sx * 12.0, 17.2, 20.2, DECK, OFFICE, TIMBERS[2], fill=DECK, rise=0.8)
    _rail(b, "x", oz0 + 0.3, ox0 + 0.3, ox1 - 0.3, OFFICE, step=6.0)
    for sx in (-1.0, 1.0):
        _rail(b, "z", sx * (ox1 - 0.3), 20.6, oz1 - 0.3, OFFICE, step=6.0)
    # the hut: its door to the north, a window each side
    hx0, hx1, hz0, hz1 = -7.0, 7.0, 21.0, oz1
    hh = 6.4
    holed_wall(b, "x", hz0 + 0.25, 0.5, hx0, hx1, OFFICE, OFFICE + hh, CANVAS[1],
               holes=[(-2.5, 2.5, OFFICE, OFFICE + 5.8)])
    b.box([0.0, OFFICE + hh / 2.0, hz1 - 0.25], [hx1 - hx0, hh, 0.5], CANVAS[0])
    for sx in (-1.0, 1.0):
        holed_wall(b, "z", sx * (hx1 - 0.25), 0.5, hz0 + 0.5, hz1 - 0.5, OFFICE, OFFICE + hh, CANVAS[0],
                   holes=[(22.6, 24.4, OFFICE + 2.6, OFFICE + 4.4)])
    slab(b, (hx0 - 0.8, hx1 + 0.8, hz0 - 0.8, hz1 + 0.4), OFFICE + hh + 0.3, 0.3, TIN[2])
    gable(b, (hx0, hx1, hz0, hz1), OFFICE + hh + 0.3, TIN[1], along="x", tiers=3, rise=0.7, overhang=0.6)
    ridge = OFFICE + hh + 0.3 + 3 * 0.7
    b.cyl([0.0, ridge + 4.0, 24.0], [0.3, 8.0, 0.3], TIMBER)
    b.sphere([0.0, ridge + 8.2, 24.0], [0.5, 0.5, 0.5], BRASS, material="metal")
    sign = b.box([0.0, OFFICE + 5.4, hz0 - 0.06], [5.0, 0.8, 0.12], "#2a4a6a", collide=False,
                 decal=sign_decal("SALVAGE MASTER", "#2a4a6a", "#f2e8c8", 6.25))
    sign["dw"] = 1
    # inside: the desk with the charts of the wrecks, a strongbox, shelves
    b.box([0.0, OFFICE + 1.6, 24.4], [4.6, 0.2, 2.0], "#6a4a2a")
    for dx in (-2.0, 2.0):
        for dz in (-0.8, 0.8):
            b.box([dx, OFFICE + 0.75, 24.4 + dz], [0.2, 1.5, 0.2], "#5a3a1a")
    chart = b.box([0.0, OFFICE + 1.73, 24.4], [4.0, 0.06, 1.6], "#e8dcb8", collide=False, decal="pb_map")
    chart["dw"] = 1
    b.box([-5.2, OFFICE + 0.7, 24.6], [1.8, 1.4, 1.4], "#3a3a40", material="metal")
    b.box([-5.2, OFFICE + 1.45, 24.6], [1.9, 0.1, 1.5], BRASS, material="metal")
    b.box([5.6, OFFICE + 2.4, 25.2], [1.6, 4.8, 1.0], "#6a4a2a")
    for k, col in enumerate(("#2a6a3a", "#c8a040", "#8a3a2a", "#e8e4d8")):
        b.box([5.6 + (k - 1.5) * 0.36, OFFICE + 3.4 + (k % 2) * 0.9, 24.6], [0.3, 0.7, 0.3], col)

    # ---- the idol, in the middle of it all
    isle.idol(0.0, DECK, 12.0, colour=LIME[0])

    # ---- the salvage, stacked in the south corners: crates and a cannon on
    # its sledge (west), crates and a great anchor (east)
    for sx in (-1.0, 1.0):
        X = sx
        b.box([X * 17.6, DECK + 1.3, 24.2], [2.6, 2.6, 2.6], "#8a6a3a", decal="planks")
        b.box([X * 17.6, DECK + 3.4, 24.2], [1.6, 1.6, 1.6], "#a07a52", decal="planks")
        b.box([X * 18.6, DECK + 0.8, 21.2], [1.6, 1.6, 1.6], "#7a5a30", decal="planks")
    b.box([-15.2, DECK + 0.5, 21.6], [3.4, 1.0, 1.6], "#5a3a22")
    b.cyl([-15.2, DECK + 1.5, 21.6], [1.1, 3.8, 1.1], IRON, material="metal", r=[0.0, 0.0, math.pi / 2.0])
    b.cyl([-17.3, DECK + 1.5, 21.6], [1.5, 0.4, 1.5], IRON, material="metal", r=[0.0, 0.0, math.pi / 2.0])
    for k, (x, y, z) in enumerate(((-13.6, 0.4, 24.4), (-12.8, 0.4, 24.4), (-13.2, 1.1, 24.4))):
        b.sphere([x, DECK + y, z], [0.8, 0.8, 0.8], IRON, material="metal")
    b.box([15.0, DECK + 0.4, 24.6], [4.8, 0.8, 0.8], RUST, material="metal")
    b.box([12.9, DECK + 1.2, 24.6], [0.8, 2.4, 2.2], RUST, material="metal")
    b.box([16.9, DECK + 0.9, 24.6], [0.8, 1.4, 1.8], RUST, material="metal")
    b.cyl([15.4, DECK + 0.9, 21.4], [1.5, 1.8, 1.5], "#7a5232")
    b.cyl([15.4, DECK + 0.9, 21.4], [1.62, 0.18, 1.62], IRON, material="metal")


# ============================================================= the boardwalk
def _boardwalk(isle: Isle) -> None:
    """The salvagers' boardwalk: from the platform's east and west edges out
    over the shoals and across the Gut to the landing bars, at the height
    of the deck, on piles, with no rail -- and two gaps where the sea has
    taken the planks, to jump."""
    b = isle.b
    rng = isle.rng
    z0, z1 = BOARD_Z - BOARD_W / 2.0, BOARD_Z + BOARD_W / 2.0
    for sgn in (1.0, -1.0):
        runs = []
        cursor = PLAT[1]
        for g0, g1 in BOARD_GAPS:
            runs.append((cursor, g0))
            cursor = g1
        runs.append((cursor, BOARD_END))
        k = 0
        for a, c in runs:
            n = max(1, int(round((c - a) / 4.6)))
            for i in range(n):
                u0, u1 = a + (c - a) * i / n, a + (c - a) * (i + 1) / n
                xa, xb = sorted((sgn * u0, sgn * u1))
                b.box([(xa + xb) / 2.0, DECK - 0.25, BOARD_Z], [xb - xa, 0.5, BOARD_W], TIMBERS[k % 3], studs=True)
                k += 1
            # the stringers under the planks, a pile pair every few strides
            xa, xb = sorted((sgn * a, sgn * c))
            for z in (z0 + 0.4, z1 - 0.4):
                b.box([(xa + xb) / 2.0, DECK - 0.8, z], [xb - xa, 0.6, 0.5], HULLS[1])
            m = max(1, int(round((c - a) / 6.0)))
            for i in range(m + 1):
                u = a + (c - a) * i / m
                if abs(u - PLAT[1]) < 0.5:
                    continue
                for z in (z0 + 0.4, z1 - 0.4):
                    bed = bed_at(u, z) - 0.6
                    b.cyl([sgn * u, (bed + DECK - 1.1) / 2.0, z], [0.9, DECK - 1.1 - bed, 0.9], HULLS[2])
            # the broken ends of the planks at a gap, splintered
            for u, inward in ((a, 1.0), (c, -1.0)):
                if u in (PLAT[1], BOARD_END):
                    continue
                for j in range(3):
                    zz = z0 + 0.5 + j * (BOARD_W - 1.0) / 2.0
                    hgt = rng.uniform(0.2, 0.42)
                    b.box([sgn * (u + inward * 0.35), DECK + hgt / 2.0, zz], [0.5, hgt, 0.7], BLEACHED[j],
                          collide=False)
    # down off its end onto the landing bar
    for sgn in (1.0, -1.0):
        land = highest(b, (sgn * (BOARD_END + 1.0), sgn * (BOARD_END + 5.0), z0, z1) if sgn > 0 else
                       (sgn * (BOARD_END + 5.0), sgn * (BOARD_END + 1.0), z0, z1), below=DECK)
        y_near = max(land, DECK - 2.6)
        flight(b, "x", sgn * (BOARD_END + 4.0), sgn * BOARD_END, z0, z1, y_near, DECK, TIMBERS[2],
               fill=y_near - 2.0, rise=0.7)


# ============================================================ over the Gut
def _crossings(isle: Isle) -> None:
    """The ways over the Gut besides the boardwalk: stepping stones in the
    north, a hulk lying across it in the south (the ford in the middle is
    sand)."""
    b = isle.b
    for sgn in (1.0, -1.0):
        X = sgn
        for k, (x, z) in enumerate(STONES):
            bed = bed_at(x, z) - 0.4
            top = 0.4 + (k % 2) * 0.4
            s = 3.0 + (k % 3) * 0.3
            b.box([X * x, (bed + top) / 2.0, z], [s, top - bed, s * 0.9], CORAL[(k + 1) % 6], studs=True)
            b.box([X * (x + 0.6), top + 0.15, z - 0.4], [s * 0.5, 0.3, s * 0.4], CORAL[(k + 3) % 6], collide=False)
        # the hulk: an old lugger keel up across the channel, bleached
        for k, (x0, x1, w, y0, y1) in enumerate(((74.0, 96.0, 3.4, GUT_BED - 0.4, -0.6),
                                                 (75.5, 94.5, 2.7, -0.6, 1.0), (77.0, 93.0, 2.0, 1.0, 2.2))):
            xa, xb = sorted((X * x0, X * x1))
            b.box([(xa + xb) / 2.0, (y0 + y1) / 2.0, 40.0], [xb - xa, y1 - y0, 2 * w], HULLS[k], studs=True)
        xa, xb = sorted((X * 78.0, X * 92.0))
        b.box([(xa + xb) / 2.0, 2.4, 40.0], [xb - xa, 0.4, 0.7], BLEACHED[0])
        for x in (79.0, 83.0, 87.0, 91.0):
            b.box([X * x, 0.2, 40.0 + 2.73], [0.5, 1.6, 0.06], HULLS[2], collide=False)
            b.box([X * x, 0.2, 40.0 - 2.73], [0.5, 1.6, 0.06], HULLS[2], collide=False)
        b.box([X * 85.0, -0.9, 40.0 + 3.43], [20.0, 0.3, 0.06], WEED, collide=False)
        b.box([X * 85.0, -0.9, 40.0 - 3.43], [20.0, 0.3, 0.06], WEED, collide=False)


# ================================================================ the wrecks
def _sloop(isle: Isle) -> None:
    """The sloop on Wreck Bar, capsized and keel to the sky, half sunk in the
    sand: her hull in steps you can climb to the keel, a breach in each
    side to climb in through -- and inside, in the dark, a diver who never
    came up."""
    b = isle.b
    cx, cz = SLOOP
    # the floor inside, scooped out
    slab(b, (-14.2, 14.2, cz - 5.2, cz + 5.2), 0.4, 3.4, WET[1], studs=True)
    # T1 and T2: the hull's sides (hollow), a breach through each in the middle
    for (hx, hz, y0, y1, t, col) in ((15.0, 6.0, SEABED, 4.0, 0.8, HULLS[0]), (14.4, 5.4, 4.0, 6.2, 0.8, HULLS[1])):
        ix, iz = hx - t, hz - t
        for sx in (-1.0, 1.0):
            b.box([sx * (hx + ix) / 2.0, (y0 + y1) / 2.0, cz], [t, y1 - y0, 2 * iz], col)
        for sz in (-1.0, 1.0):
            holed_wall(b, "x", cz + sz * (hz - t / 2.0), t, -hx, hx, y0, y1, col,
                       holes=[(-3.0, 3.0, max(y0, 0.4), y1)])
    # T3 to T5 solid: the bottom of her hull, now her roof
    for hx, hz, y0, y1, col in ((13.6, 4.6, 6.2, 8.0, HULLS[2]), (12.4, 3.6, 8.0, 9.4, HULLS[0]),
                                (10.6, 2.4, 9.4, 10.6, HULLS[1])):
        b.box([0.0, (y0 + y1) / 2.0, cz], [2 * hx, y1 - y0, 2 * hz], col, studs=True)
    # the keel, the stem and the sternpost, the rudder still hung
    b.box([0.0, 10.9, cz], [27.6, 0.6, 0.8], TIMBER)
    for sx in (-1.0, 1.0):
        b.box([sx * 13.9, 8.6, cz], [0.8, 4.6, 0.8], TIMBER)
    b.box([-15.6, 6.8, cz], [1.2, 6.0, 0.4], TIMBER)
    # barnacles and weed along her waterline, a green stripe of copper
    for sz in (-1.0, 1.0):
        for x0, x1 in ((-13.0, -3.0), (3.0, 13.0)):
            b.box([(x0 + x1) / 2.0, 3.6, cz + sz * 6.03], [x1 - x0, 0.5, 0.06], "#4a8a72", collide=False)
        for x in (-11.0, -6.0, 6.0, 11.0):
            b.box([x, 2.6, cz + sz * 6.03], [1.2, 0.5, 0.06], BARNACLE, collide=False)
    # her mast, broken off and lying in the sand, the boom, a sail, barrels
    y = highest(b, (-9.0, 13.0, cz - 9.0, cz - 7.8))
    b.cyl([2.0, y + 0.6, cz - 8.4], [1.2, 22.0, 1.2], BLEACHED[0], r=[0.0, 0.0, math.pi / 2.0])
    y = highest(b, (-12.0, 0.0, cz + 7.8, cz + 8.6))
    b.cyl([-6.0, y + 0.4, cz + 8.2], [0.8, 12.0, 0.8], BLEACHED[1], r=[0.0, 0.0, math.pi / 2.0])
    for k, (x, z) in enumerate(((17.5, cz - 8.0), (-17.5, cz + 8.0), (12.0, cz + 8.6))):
        y = highest(b, (x - 0.8, x + 0.8, z - 0.8, z + 0.8))
        b.cyl([x, y + 0.9, z], [1.5, 1.8, 1.5], ("#7a5232", "#6a4a2e", "#8a6040")[k])
    # inside: the diver.  He sits against her stern in his brass helmet with
    # a chest beside him and a gold coin in his glove, his hose trailing out
    # through the breach.
    dx, fy = -12.6, 0.4
    b.box([dx, fy + 0.5, cz], [1.4, 1.0, 1.6], "#b8b098")
    b.box([dx + 0.2, fy + 1.9, cz], [1.2, 1.8, 1.6], "#c8c0a8")
    b.box([dx + 0.2, fy + 2.9, cz], [1.5, 0.4, 1.9], BRASS, material="metal")
    b.sphere([dx + 0.2, fy + 3.7, cz], [1.6, 1.6, 1.6], BRASS, material="metal")
    b.box([dx + 1.0, fy + 3.7, cz], [0.1, 0.8, 0.8], "#1a2a2a", material="glass", collide=False)
    for sz in (-1.0, 1.0):
        b.box([dx + 1.4, fy + 0.4, cz + sz * 0.45], [2.2, 0.7, 0.6], "#c8c0a8")
        b.box([dx + 2.7, fy + 0.45, cz + sz * 0.45], [0.7, 0.9, 0.8], "#3a3a40", material="metal")
    b.box([dx + 1.4, fy + 1.6, cz + 1.1], [1.6, 0.5, 0.5], "#c8c0a8")
    b.box([dx + 1.0, fy + 0.6, cz - 1.9], [1.6, 1.2, 1.2], "#6a4a2a")
    b.box([dx + 1.0, fy + 0.62, cz - 1.9], [1.7, 0.2, 1.3], BRASS, material="metal")
    b.cyl([dx + 2.25, fy + 1.86, cz + 1.1], [0.5, 0.1, 0.5], "#ffd860", material="neon", collide=False)
    b.box([dx + 2.4, fy + 0.15, cz + 3.0], [0.4, 0.3, 4.0], "#2a2a2a", collide=False)
    b.box([dx + 6.0, fy + 0.15, cz + 4.8], [7.6, 0.3, 0.4], "#2a2a2a", collide=False)
    b.box([dx + 0.6, fy + 0.5, cz + 3.6], [0.6, 1.0, 0.6], IRON, material="metal")
    b.box([dx + 0.6, fy + 0.55, cz + 3.6], [0.4, 0.5, 0.4], "#ffcf7a", material="neon", collide=False)


def _stern(isle: Isle) -> None:
    """The stern house on Mangrove Key: the stern of a great ship, the Santa
    Rosa, that washed up here, standing on the sand with its transom to the
    north -- the salvagers cut a door in it under the windows and boarded
    up the broken end; stairs up each side to the old poop deck, their
    lookout."""
    b = isle.b
    cx, cz = STERN
    z0, z1 = cz - 6.0, cz + 6.0
    floor_y = 2.4
    door_top = 8.0
    slab(b, (-8.2, 8.2, z0 + 0.8, z1 - 0.8), floor_y, 5.4, PLANKS_IN, studs=True)
    windows = [(-6.6, -5.2), (-4.0, -2.6), (2.6, 4.0), (5.2, 6.6)]
    for (hx, y0, y1, t, col, inset) in ((9.0, SEABED, 7.0, 0.8, HULLS[0], 0.0), (8.4, 7.0, 10.4, 0.8, HULLS[1], 0.6)):
        za, zb = z0 + inset, z1 - inset
        for sx in (-1.0, 1.0):
            b.box([sx * (hx - t / 2.0), (y0 + y1) / 2.0, cz], [t, y1 - y0, zb - za - 2 * t], col)
        if y0 < 7.0:
            north = [(-6.6, -4.6, 4.4, 5.8), (-2.5, 2.5, floor_y, y1), (4.6, 6.6, 4.4, 5.8)]
            south = [(-2.5, 2.5, floor_y, y1)]
        else:
            north = [(-2.5, 2.5, y0, door_top)] + [(a, c, 8.4, 9.8) for a, c in windows]
            south = [(-2.5, 2.5, y0, door_top)]
        # the transom to the north: the door under the stern windows
        holed_wall(b, "x", za + t / 2.0, t, -hx, hx, y0, y1, col, holes=north)
        # the broken end to the south, boarded up, a door in it too
        holed_wall(b, "x", zb - t / 2.0, t, -hx, hx, y0, y1, PLANKS_OUT if y0 >= 7.0 else col, holes=south)
    # the glass in the stern windows, lamplit
    for a, c in windows:
        b.box([(a + c) / 2.0, 9.1, z0 + 1.0], [c - a, 1.4, 0.1], "#ffe6a0", material="glass", alpha=0.55,
              collide=False)
    for a, c in ((-6.6, -4.6), (4.6, 6.6)):
        b.box([(a + c) / 2.0, 5.1, z0 + 0.4], [c - a, 1.4, 0.1], "#ffe6a0", material="glass", alpha=0.55,
              collide=False)
    # the quarter galleries on her corners, their windows, their little roofs
    for sx in (-1.0, 1.0):
        b.box([sx * 9.6, 8.7, z0 + 1.1], [1.2, 3.4, 2.2], HULLS[1])
        b.box([sx * 9.6, 8.9, z0 - 0.04], [0.8, 1.4, 0.08], "#ffe6a0", material="glass", alpha=0.6, collide=False)
        b.box([sx * 9.75, 10.7, z0 + 1.1], [1.5, 0.6, 2.4], BRASS, material="metal")
        b.box([sx * 9.6, 6.6, z0 + 1.1], [0.8, 0.8, 1.4], BRASS, material="metal")
    # gilding round the transom, the name board over the door
    b.box([0.0, 10.25, z0 + 0.6 - 0.06], [16.8, 0.3, 0.12], BRASS, material="metal", collide=False)
    b.box([0.0, 6.85, z0 - 0.06], [18.0, 0.3, 0.12], BRASS, material="metal", collide=False)
    board = b.box([0.0, 8.3, z0 + 0.6 - 0.08], [4.8, 0.8, 0.12], "#1a2a4a", collide=False,
                  decal=sign_decal("SANTA ROSA", "#1a2a4a", "#e8c860", 6.0))
    board["dw"] = 1
    # the poop deck over it all, with its bulwarks, the wheel, the lantern
    deck = 11.0
    slab(b, (-9.0, 9.0, z0, z1), deck, 0.6, TIMBERS[2], studs=True)
    for sx in (-1.0, 1.0):
        b.box([sx * 8.75, deck + 0.7, (z0 + 5.4 + z1 - 0.5) / 2.0], [0.5, 1.4, z1 - 0.5 - z0 - 5.4], HULLS[1])
    b.box([0.0, deck + 0.7, z0 + 0.25], [18.0, 1.4, 0.5], HULLS[1])
    b.box([0.0, deck + 0.7, z1 - 0.25], [18.0, 1.4, 0.5], HULLS[1])
    # the taffrail over her stern windows, carved and gilded
    b.box([0.0, deck + 2.0, z0 + 0.25], [5.0, 1.2, 0.5], BRASS, material="metal")
    for sx in (-1.0, 1.0):
        b.box([sx * 3.3, deck + 1.7, z0 + 0.25], [1.6, 0.6, 0.5], BRASS, material="metal")
    b.cyl([0.0, deck + 1.4, cz + 2.4], [0.4, 2.8, 0.4], TIMBER)
    b.cyl([0.0, deck + 2.6, cz + 2.0], [2.6, 0.3, 2.6], TIMBERS[1], r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    b.cyl([0.0, deck + 3.1, z0 + 0.25], [0.3, 0.6, 0.3], IRON, material="metal")
    b.box([0.0, deck + 3.9, z0 + 0.25], [1.0, 1.6, 1.0], IRON, material="metal")
    b.box([0.0, deck + 3.9, z0 + 0.25], [0.7, 1.1, 0.7], "#ffd27a", material="neon", collide=False)
    b.cyl([0.0, deck + 4.5, z1 - 1.4], [0.35, 9.0, 0.35], TIMBER)
    b.sphere([0.0, deck + 9.2, z1 - 1.4], [0.55, 0.55, 0.55], BRASS, material="metal")
    # stairs up each side from the sand south of it to the poop deck
    for sx in (-1.0, 1.0):
        xa, xb = sorted((sx * STERN_STAIRS[0], sx * STERN_STAIRS[1]))
        land = floor(b, (xa + xb) / 2.0, cz + 9.6, below=deck)
        flight(b, "z", cz + 9.0, cz - 3.6, xa, xb, land, deck, TIMBERS[0], fill=land - 2.0, rise=0.8)
    # inside: the salvagers' room -- hammocks slung high, a table, a stove, a
    # ship in a bottle on the cabinet
    b.box([0.0, floor_y + 1.5, cz + 1.0], [5.0, 0.3, 2.4], TIMBERS[1])
    for dx in (-2.0, 2.0):
        b.box([dx, floor_y + 0.7, cz + 1.0], [0.4, 1.4, 1.8], TIMBERS[0])
    for sz in (-1.0, 1.0):
        b.box([0.0, floor_y + 0.5, cz + 1.0 + sz * 2.0], [4.4, 1.0, 0.8], TIMBERS[2])
    b.box([-6.4, floor_y + 1.2, cz + 3.6], [2.2, 2.4, 2.2], IRON, material="metal")
    b.cyl([-6.4, (floor_y + 2.4 + deck) / 2.0, cz + 3.6], [0.6, deck - floor_y - 2.4, 0.6], IRON, material="metal")
    b.cyl([-6.4, deck + 1.2, cz + 3.6], [0.7, 2.4, 0.7], IRON, material="metal")
    b.box([7.6, floor_y + 1.15, cz - 2.0], [1.2, 2.3, 4.0], TIMBERS[1])
    b.box([7.6, floor_y + 2.62, cz - 2.0], [0.7, 0.6, 1.6], "#cfe8e8", material="glass", alpha=0.5, collide=False)
    b.box([7.6, floor_y + 2.45, cz - 2.0], [0.2, 0.3, 0.8], "#6a4a2a")
    b.box([7.6, floor_y + 2.75, cz - 2.0], [0.06, 0.4, 0.5], "#f2ece0")
    for k in range(2):
        b.box([-3.0 + k * 6.0, floor_y + 6.2, cz], [0.3, 0.3, 10.4], ROPE)
        b.box([-3.0 + k * 6.0, floor_y + 5.95, cz], [1.6, 0.2, 5.4], CANVAS[k], collide=False)


def _frigate(isle: Isle) -> None:
    """The frigate's bow, standing up out of the shoals where she broke in
    two: her forecastle deck climbs in steps to the stem, the bowsprit
    pointing at the sky, the figurehead under it -- a mermaid, gilded --
    and her masts out on the shoals, leaning out of the water."""
    b = isle.b
    for sgn in (1.0, -1.0):
        X = sgn
        for k, (a, c, top, w) in enumerate(FRIGATE):
            xa, xb = sorted((X * a, X * c))
            bed = SEABED - 0.6
            b.box([(xa + xb) / 2.0, (bed + top) / 2.0, FRIGATE_Z], [xb - xa, top - bed, 2 * w], HULLS[k % 3],
                  studs=True)
            # her ochre band and her gunports, along both sides, weed at the waterline
            for sz in (-1.0, 1.0):
                b.box([(xa + xb) / 2.0, top - 1.0, FRIGATE_Z + sz * (w + 0.03)], [xb - xa, 0.6, 0.06], OCHRE,
                      collide=False)
                if 0 < k < 5:
                    b.box([(xa + xb) / 2.0, top - 2.6, FRIGATE_Z + sz * (w + 0.05)], [1.0, 1.0, 0.1], "#1a1410",
                          collide=False)
            # bulwarks along her deck's edges, where it is wide enough
            if w > 2.5:
                for sz in (-1.0, 1.0):
                    b.box([(xa + xb) / 2.0, top + 0.6, FRIGATE_Z + sz * (w - 0.25)], [xb - xa, 1.2, 0.5], HULLS[1])
        # the broken end: planks splintered off at different heights, a way in
        # between them
        for j, (z, hgt) in enumerate(((-4.1, 3.2), (-3.1, 1.8), (-2.2, 2.6), (2.2, 2.2), (3.1, 3.4), (4.1, 1.6))):
            b.box([X * 38.2, 1.0 + hgt / 2.0, FRIGATE_Z + z], [0.4, hgt, 0.8], BLEACHED[j % 3])
        # the stump of her foremast, to one side
        b.cyl([X * 48.5, 5.8 + 2.2, FRIGATE_Z + 2.0], [1.0, 4.4, 1.0], TIMBER)
        # the bowsprit at the sky, and the mermaid under it
        tip_x, tip_y = FRIGATE[-1][1], FRIGATE[-1][2]
        ang = math.radians(35.0)
        length = 12.0
        cxp, cyp = tip_x + math.cos(ang) * length / 2.0, tip_y + math.sin(ang) * length / 2.0
        b.cyl([X * cxp, cyp, FRIGATE_Z], [0.9, length, 0.9], TIMBER, collide=False,
              r=[0.0, 0.0, -X * (math.pi / 2.0 - ang)])
        b.box([X * (tip_x + 0.5), 6.8, FRIGATE_Z], [1.0, 3.6, 1.0], "#e8dcc8", collide=False)
        b.sphere([X * (tip_x + 0.7), 9.0, FRIGATE_Z], [1.0, 1.1, 1.0], "#e8dcc8", collide=False)
        b.box([X * (tip_x + 0.6), 8.6, FRIGATE_Z], [0.6, 1.4, 1.3], BRASS, material="metal", collide=False)
        b.box([X * (tip_x + 0.95), 4.8, FRIGATE_Z], [0.8, 1.2, 0.7], "#3a8a7a", collide=False)
        # her masts out on the shoals, leaning out of the water, yards askew
        for x, z, h, lean in ((68.0, -28.0, 16.0, 0.12), (40.0, 36.0, 11.0, -0.18)):
            bed = bed_at(x, z) - 0.4
            b.cyl([X * x, bed + h / 2.0, z], [1.0, h, 1.0], BLEACHED[0])
            b.box([X * x, bed + h - 2.4, z], [0.6, 0.6, 9.0], BLEACHED[1], collide=False, r=[lean, 0.0, 0.0])
            b.cyl([X * x, bed + h - 3.6, z], [2.4, 0.5, 2.4], TIMBER, collide=False)
            b.box([X * x, bed + h - 5.6, z + 2.6], [0.12, 4.0, 3.0], CANVAS[0], collide=False, r=[0.0, 0.0, lean])


# ============================================================== the bars
def _palm(isle: Isle, x: float, z: float, h: float) -> None:
    """A coconut palm: its trunk solid and banded, a crown of fronds
    drooping all round, a cluster of coconuts, high out of reach."""
    b = isle.b
    rng = isle.rng
    y = floor(b, x, z)
    b.cyl([x, y + h / 2.0, z], [1.2, h, 1.2], "#7a5a38")
    for k in (0.35, 0.7):
        b.cyl([x, y + h * k, z], [1.32, 0.3, 1.32], "#6a4a2c", collide=False)
    top = y + h
    b.sphere([x, top + 0.2, z], [1.9, 1.4, 1.9], "#5a6a2a", collide=False)
    turn = rng.uniform(0.0, math.tau)
    for a in range(5):
        ang = turn + a * math.tau / 5.0 + rng.uniform(-0.2, 0.2)
        b.sphere([x + math.cos(ang) * 3.3, top - 0.1, z + math.sin(ang) * 3.3], [6.4 if a % 2 else 5.6, 0.8, 2.1],
                 ("#3a8a3a", "#4a9a40")[a % 2], collide=False, r=[0.0, -ang, -0.25])
    b.sphere([x + 0.5, top - 0.7, z + 0.3], [1.3, 0.9, 1.3], "#5a3a1a", collide=False)
    PALMS.append((x, top, z))


def _beacon(isle: Isle, x: float, z: float, colour: str, can: bool) -> None:
    """A beacon on a bar: four legs, braced, a platform, a topmark -- a red
    cone or a green can."""
    b = isle.b
    y = highest(b, (x - 1.6, x + 1.6, z - 1.6, z + 1.6))
    h = 9.0
    for dx in (-1.2, 1.2):
        for dz in (-1.2, 1.2):
            b.cyl([x + dx, y + h / 2.0, z + dz], [0.5, h, 0.5], TIMBERS[1])
    for dx in (-1.2, 1.2):
        b.box([x + dx, y + 7.8, z], [0.3, 0.3, 2.4], TIMBERS[1], collide=False)
    b.box([x, y + h + 0.15, z], [3.2, 0.3, 3.2], TIMBERS[0])
    if can:
        b.cyl([x, y + h + 1.4, z], [1.8, 2.2, 1.8], colour)
    else:
        b.cone([x, y + h + 1.5, z], [2.2, 2.4, 2.2], colour)
    b.box([x, y + h + 0.6, z], [0.5, 0.3, 0.5], "#fff0b0", material="neon")


def _bars(isle: Isle) -> None:
    """Dressing the bars: palms, driftwood, the beacons, the tally shelter
    on each landing bar, the beached boats, Turtle Bar's nests."""
    b = isle.b
    for sgn in (1.0, -1.0):
        X = sgn
        for x, z, h in ((100.0, -36.0, 12.0), (106.0, -30.0, 14.0), (109.0, -6.0, 13.0), (104.0, 32.0, 12.5),
                        (97.0, 30.0, 10.5), (47.0, -46.0, 11.0), (54.0, -46.5, 13.0), (50.0, 47.0, 12.0),
                        (92.0, -76.0, 9.0), (91.0, 80.0, 10.0)):
            _palm(isle, X * x, z, h)
        # the tally shelter on the landing bar: a sailcloth roof on posts, the
        # tally board, a barrel to sit on
        r = (99.5, 108.5, -4.0, 4.0)
        xa, xb = sorted((X * r[0], X * r[1]))
        y = highest(b, (xa, xb, r[2], r[3])) + 0.2
        b.box([(xa + xb) / 2.0, y - 0.25, 0.0], [xb - xa, 0.5, r[3] - r[2]], TIMBERS[0], studs=True)
        for px in (100.0, 108.0):
            for pz in (-3.5, 3.5):
                b.cyl([X * px, y + 3.0, pz], [0.6, 6.0, 0.6], TIMBER)
        b.box([X * 104.0, y + 6.12, 0.0], [10.0, 0.25, 9.0], CANVAS[0])
        b.box([X * 104.0, y + 6.34, 0.0], [10.2, 0.2, 2.0], "#c8402a", collide=False)
        b.box([X * 107.4, y + 2.6, 0.0], [0.3, 2.0, 3.8], TIMBERS[1])
        board = b.box([X * 107.19, y + 2.6, 0.0], [0.12, 1.8, 3.6], "#2a3a2a",
                      decal=sign_decal("TALLY", "#2a3a2a", "#f2f2e8", 2.0))
        board["dw"] = 1
        b.cyl([X * 102.0, y + 0.8, -2.0], [1.4, 1.6, 1.4], "#7a5232")
        b.box([X * 103.4, y + 0.6, 2.0], [2.4, 1.2, 1.6], "#8a6a3a", decal="planks")
        # beached rowboats, upturned
        for x, z, a in ((96.0, -24.0, 0), (108.0, 22.0, 1)):
            yb = highest(b, (X * x - 1.3, X * x + 1.3, z - 2.7, z + 2.7)) - 0.3
            b.box([X * x, yb + 0.5, z], [2.6, 1.0, 5.4], ("#3a6a8a", "#8a3a2a")[a])
            b.box([X * x, yb + 1.15, z], [1.8, 0.3, 4.4], ("#2a5a7a", "#7a2a1a")[a])
        # the beacons: red on Gull Bar, green on Turtle Bar
        _beacon(isle, X * 66.0, -40.0, "#c8302a", False)
        _beacon(isle, X * 68.0, 41.0, "#2a8a4a", True)
        # driftwood on the bars, bleached
        for x, z, ln in ((52.0, -45.0, 6.0), (60.0, -41.0, 4.0), (56.0, 41.0, 5.0), (98.0, 18.0, 5.0),
                         (101.0, -30.0, 4.0)):
            y = highest(b, (X * x - ln / 2.0, X * x + ln / 2.0, z - 0.5, z + 0.5))
            b.cyl([X * x, y + 0.45, z], [0.9, ln, 0.9], BLEACHED[int(x) % 3], r=[0.0, 0.0, math.pi / 2.0])
        # the turtle nests on Turtle Bar, and the tracks up to them out of the sea
        for x, z in ((60.0, 46.0), (66.0, 43.0)):
            y = floor(b, X * x, z)
            b.box([X * x, y + 0.2, z], [2.0, 0.4, 2.0], SAND[2])
            for k in range(3):
                tx, tz = x + 1.0 + k * 1.6, z - 2.0 - k * 1.4
                for dd in (-0.5, 0.5):
                    px, pz = X * (tx + dd * 0.4), tz + dd
                    ty = floor(b, px, pz)
                    if ty < SEA_TOP + 0.2:
                        continue
                    b.box([px, ty + 0.04, pz], [0.6, 0.08, 0.4], WET[0])
        # the rowboat drawn up on Turtle Bar
        yb = highest(b, (X * 63.0 - 1.3, X * 63.0 + 1.3, 36.4, 41.6)) - 0.3
        b.box([X * 63.0, yb + 0.6, 39.0], [2.6, 1.2, 5.2], "#e8e4d8")
        b.box([X * 63.0, yb + 1.25, 39.0], [2.0, 0.1, 4.4], TIMBERS[2])
        b.box([X * 63.0, yb + 1.45, 37.6], [2.2, 0.3, 0.5], TIMBERS[1])
        # a starfish on each spit
        for x, z in ((32.6, -23.0), (34.6, 28.0)):
            y = floor(b, X * x, z)
            b.box([X * x, y + 0.06, z], [1.0, 0.12, 0.3], "#f08a5a")
            b.box([X * x, y + 0.06, z], [0.3, 0.12, 1.0], "#f08a5a")


def _key(isle: Isle) -> None:
    """Mangrove Key round the stern house: the mangroves on their roots in
    the water, the cook fire, the drying rack, a rowboat drawn up -- and
    somebody's sandcastle."""
    b = isle.b
    rng = isle.rng
    for k, (x, z) in enumerate(((24.0, 106.0), (34.0, 96.0), (12.0, 109.0), (31.0, 85.0))):
        for sgn in (1.0, -1.0):
            X = sgn * x
            bed = bed_at(x, z) - 0.4
            b.cyl([X, (bed + 5.0) / 2.0, z], [1.2, 5.0 - bed, 1.2], "#6a5a42")
            for j in range(3):
                a = j * math.tau / 3.0 + k
                rx, rz = X + math.cos(a) * 1.6, z + math.sin(a) * 1.6
                b.cyl([rx, (bed + 2.0) / 2.0, rz], [0.45, 2.0 - bed, 0.45], "#5a4a36")
                if j % 2 == 0:
                    b.box([(rx + X) / 2.0, 2.9, (rz + z) / 2.0], [0.35, 2.0, 0.35], "#5a4a36", collide=False,
                          r=[math.sin(a) * 0.7, 0.0, -math.cos(a) * 0.7])
            for j in range(3):
                a = j * 2.1 + k
                s = rng.uniform(5.0, 7.0)
                b.sphere([X + math.cos(a) * 2.0, 6.8 + j * 0.6, z + math.sin(a) * 2.0], [s, s * 0.55, s],
                         JUNGLE[(j + k) % 3], collide=False)
    # the cook fire in front of the stern house, the drying rack with fish
    y = floor(b, -8.0, 85.0)
    isle.campfire(-8.0, 85.0, y)
    x0 = -15.0
    y = highest(b, (x0 - 2.4, x0 + 2.4, 87.6, 88.4))
    for dx in (-2.2, 2.2):
        b.cyl([x0 + dx, y + 2.4, 88.0], [0.4, 4.8, 0.4], TIMBER)
    b.box([x0, y + 4.6, 88.0], [5.0, 0.24, 0.24], TIMBER)
    for k in range(4):
        b.box([x0 - 1.5 + k, y + 3.9, 88.0], [0.5, 1.2, 0.12], "#a8b8c0")
    # the rowboat drawn up by the fire
    y = highest(b, (6.5, 11.5, 82.8, 85.2)) - 0.3
    b.box([9.0, y + 0.6, 84.0], [5.0, 1.2, 2.4], "#c8a040")
    b.box([9.0, y + 1.25, 84.0], [4.4, 0.1, 1.8], TIMBERS[2])
    # the sandcastle: towers, a keep -- and a flag (a rig) on the keep
    cx, cz = -20.0, 90.0
    y = highest(b, (cx - 1.7, cx + 1.7, cz - 1.7, cz + 1.7))
    b.box([cx, y + 0.3, cz], [3.4, 0.6, 3.4], SAND[2])
    for dx in (-1.4, 1.4):
        for dz in (-1.4, 1.4):
            b.cyl([cx + dx, y + 0.9, cz + dz], [0.9, 1.2, 0.9], SAND[0])
            b.box([cx + dx, y + 1.65, cz + dz], [0.4, 0.3, 0.4], SAND[1])
    b.box([cx, y + 1.3, cz], [1.4, 1.4, 1.4], SAND[1])
    # the palms of the key, two of them holding the hammock (a rig)
    for x, z, h in ((16.0, 87.5, 11.0), (25.0, 87.5, 12.0), (-24.0, 92.0, 13.0), (-18.0, 100.0, 11.0)):
        _palm(isle, x, z, h)


# ============================================================== treasure
def _treasure(isle: Isle) -> None:
    b = isle.b
    for sgn in (1.0, -1.0):
        X = sgn
        for x, z, name in ((104.0, -24.0, "the landing bar's north dune"), (101.0, 24.0, "the landing bar's south dune"),
                           (60.0, -46.0, "Gull Bar"), (55.0, 46.0, "Turtle Bar"), (94.0, -74.0, "the Anvil's cay"),
                           (93.0, 76.0, "the Sisters' cay")):
            isle.dig(X * x, floor(b, X * x, z), z, name)
        isle.loot(X * 56.4, FRIGATE[-1][2], FRIGATE_Z, "gem", "the frigate's bow")
        for x, z in ((31.0, -24.0), (32.0, 27.0)):
            isle.loot(X * x, floor(b, X * x, z), z, "any", "a sand spit")
        isle.loot(X * 61.0, floor(b, X * 61.0, 39.0), 39.0, "any", "the rowboat on Turtle Bar")
        isle.loot(X * 104.0, floor(b, X * 104.0, 0.0, below=8.0), 0.0, "bar", "the tally shelter")
        isle.loot(X * 54.0, DECK, BOARD_Z, "any", "the boardwalk")
    for sgn in (1.0, -1.0):
        isle.dig(sgn * 18.0, floor(b, sgn * 18.0, SLOOP[1] - 8.5), SLOOP[1] - 8.5, "Wreck Bar")
    isle.dig(-20.0, floor(b, -20.0, 94.0), 94.0, "Mangrove Key")
    isle.dig(20.0, floor(b, 20.0, 92.0), 92.0, "Mangrove Key")
    isle.loot(0.0, floor(b, 0.0, HOLE[1] + 0.5), HOLE[1] + 0.5, "gem", "the bottom of the blue hole")
    isle.loot(0.0, 11.2, SLOOP[1], "gem", "the sloop's keel")
    isle.loot(2.0, 0.4, SLOOP[1], "bar", "inside the capsized sloop")
    isle.loot(0.0, OFFICE, 23.0, "bar", "the salvage master's desk")
    isle.loot(0.0, 11.0, STERN[1] + 2.0, "any", "the stern house's poop deck")
    # where the waterspouts wander: out over the shoals
    for sgn in (1.0, -1.0):
        for x, z in ((42.0, -62.0), (70.0, -60.0), (62.0, -20.0), (66.0, 24.0), (42.0, 62.0), (86.0, -52.0),
                     (86.0, 56.0)):
            b.mark("spout", sgn * x, SEA_TOP, z)
    for x, z in ((0.0, -50.0), (0.0, -14.0), (0.0, 56.0)):
        b.mark("spout", x, SEA_TOP, z)


# ================================================================== life
def _life(isle: Isle) -> None:
    b = isle.b
    # the weather: thunderheads all round, rain under some, the sun on the water
    for k, (x, z, s) in enumerate(((-420.0, -230.0, 1.0), (300.0, -390.0, 1.2), (-470.0, 130.0, 0.9),
                                   (450.0, 180.0, 1.1), (80.0, 470.0, 1.0), (-260.0, 400.0, 0.85))):
        b.rig("shoals_thunderheads", x, 0.0, z, s=s, seed=k)
    for k, (x, z) in enumerate(((300.0, -390.0), (450.0, 180.0), (-260.0, 400.0))):
        b.rig("shoals_rain", x, 0.0, z, seed=k, w=90.0)
    for k, (x, z) in enumerate(((-60.0, -40.0), (50.0, 30.0), (-30.0, 70.0), (70.0, -70.0), (0.0, -100.0),
                                (130.0, 80.0))):
        b.rig("shoals_glitter", x, SEA_TOP + 0.05, z, r=30.0, seed=k)
    # the salvage: the bell on its chain, the winch, the air pump, the diver
    b.rig("shoals_bell", 0.0, TIP[0], TIP[1], depth=-11.4, water=SEA_TOP)
    b.rig("shoals_winch", -13.4, DECK, 6.2)
    b.rig("shoals_pump", 13.8, DECK + 1.0, 6.4)
    b.rig("shoals_diver", HOLE[0], SEABED - 10.0, HOLE[1], r=3.6, hose_p=[13.8, SEA_TOP, 1.4])
    # creatures
    for k, (x, z) in enumerate(((66.0, -33.0), (-66.0, -33.0), (0.0, -74.0))):
        b.rig("shoals_flamingos", x, -1.6, z, n=7 if k < 2 else 9, r=7.0, seed=k)
    for k, (x, y, z, r) in enumerate(((0.0, 22.0, 40.0, 60.0), (80.0, 16.0, -64.0, 34.0), (-80.0, 16.0, 64.0, 34.0))):
        b.rig("shoals_pelicans", x, y, z, r=r, n=3 + k % 2, seed=k)
    for k, (x, z, r) in enumerate(((44.0, -30.0, 14.0), (-44.0, -30.0, 14.0), (40.0, 54.0, 12.0), (-40.0, 54.0, 12.0))):
        b.rig("shoals_rays", x, SEABED + 0.9, z, r=r, seed=k)
    for k, (x, z) in enumerate(((22.0, -46.0), (-22.0, -46.0), (66.0, -66.0), (-66.0, -66.0), (46.0, 82.0),
                                (-46.0, 82.0))):
        b.rig("shoals_fish", x, SEABED + 1.0, z, n=12, r=5.0, seed=k)
    for k, (x, z, r) in enumerate(((52.0, 60.0, 12.0), (-52.0, 60.0, 12.0), (0.0, 66.0, 16.0))):
        b.rig("shoals_turtles", x, SEA_TOP - 1.2, z, r=r, seed=k)
    for k, (x, z, red) in enumerate(((80.5, -62.0, 1), (-80.5, -62.0, 1), (89.5, -28.0, 0), (-89.5, -28.0, 0),
                                     (80.5, 62.0, 0), (-80.5, 62.0, 0))):
        b.rig("shoals_buoys", x, SEA_TOP, z, red=red, bell=1 if k < 2 else 0, seed=k)
    for k in range(2):
        b.rig("shoals_fins", HOLE[0], SEA_TOP, HOLE[1], r=12.0 + k * 3.0, seed=k)
    for k, (x, z) in enumerate(((60.0, 92.0), (-60.0, 92.0), (0.0, 40.0))):
        b.rig("shoals_manowar", x, SEA_TOP, z, r=10.0, seed=k)
    b.rig("shoals_frigatebirds", 0.0, 64.0, 0.0, r=110.0, n=3, seed=0)
    b.rig("shoals_frigatebirds", 70.0, 78.0, -40.0, r=80.0, n=2, seed=1)
    # flags: the office's, the stern house's, the sandcastle's, the washing
    b.rig("shoals_flags", 0.0, OFFICE + 6.4 + 2.4, 24.0, style="flag", colour="#2a4a6a", h=8.0)
    b.rig("shoals_flags", 0.0, 11.0, STERN[1] + 4.6, style="flag", colour="#c8a040", h=9.0)
    b.rig("shoals_flags", -20.0, highest(b, (-20.7, -19.3, 89.3, 90.7)), 90.0, style="tiny")
    b.rig("shoals_flags", 15.5, floor(b, 15.5, 100.5), 100.5, style="washing", w=7.0, yaw=math.pi / 2.0)
    # the easter eggs: something in the blue hole, the salvager asleep in his
    # hammock
    b.rig("shoals_tentacle", -9.0, SEA_TOP, HOLE[1] - 7.0, seed=0)
    hy = floor(b, 20.5, 87.5)
    b.rig("shoals_sleeper", 20.5, hy + 3.2, 87.5, w=9.0)
    # shared: the surf on the outer reef, gulls, pelicans on posts, dolphins
    hx, hz = HALF
    for sgn in (1.0, -1.0):
        b.rig("rr_surf", sgn * (hx + 1.0), SEA_TOP + 0.3, 0.0, w=2 * hz, yaw=sgn * math.pi / 2.0)
        b.rig("rr_surf", 0.0, SEA_TOP + 0.3, sgn * (hz + 1.0), w=2 * hx, yaw=0.0 if sgn > 0 else math.pi)
        b.rig("pb_dolphins", sgn * 158.0, SEA_TOP, -70.0 * sgn, r=24.0, n=4, seed=int(sgn + 2))
        b.rig("rr_pelican", sgn * 70.0, DECK, BOARD_Z + BOARD_W / 2.0 - 0.6, s=1.4, seed=int(sgn + 2),
              yaw=math.pi)
    b.rig("rr_gulls", 0.0, 30.0, -60.0, r=50.0, n=5, seed=6)
    b.rig("rr_gulls", 0.0, 26.0, 80.0, r=40.0, n=4, seed=9)


def _meta(isle: Isle) -> None:
    b = isle.b
    for x, z, name in ((-SHIP_X, 0.0, "the Scarlet Queen"), (SHIP_X, 0.0, "the Blue Marlin"),
                       (0.0, 12.0, "the salvage platform"), (0.0, HOLE[1], "the blue hole"),
                       (0.0, SLOOP[1], "Wreck Bar"), (0.0, STERN[1], "Mangrove Key")):
        b.landmark(x, z, name)
    b.camera(150.0, 24.0, 40.0, 10.0, 6.0, -6.0)
    b.camera(0.0, 70.0, 150.0, 0.0, 0.0, -10.0)
    b.camera(64.0, 14.0, -36.0, 0.0, 8.0, 0.0)
    b.camera(34.0, 6.0, 30.0, 0.0, 8.0, 6.0)
    b.extra.update({"twist": "spouts", "spouts_every": [40.0, 54.0], "spouts_for": 30.0, "spouts": 3,
                    "warn": 6.0, "accent": "#8ad0e8", "twist_line": "the waterspouts are coming"})


def build(b: ArenaArea) -> None:
    rng = random.Random(0x5B0A)
    isle = Isle(b, rng)
    PALMS.clear()
    _sea(isle)
    _edges(isle)
    _shoals(isle)
    _corals(isle)
    _gardens(isle)
    _ruins(isle)
    _mushrooms(isle)
    _platform(isle)
    _boardwalk(isle)
    _crossings(isle)
    _sloop(isle)
    _stern(isle)
    _frigate(isle)
    _bars(isle)
    _key(isle)
    _treasure(isle)
    _life(isle)
    galleon(isle, "red", 0.0)
    galleon(isle, "blue", 0.0)
    _meta(isle)
