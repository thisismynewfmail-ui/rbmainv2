"""Powderkeg Point: the island is a bank.  On a red rock in the middle of a
gunpowder works stands a treasure chest as big as a castle -- iron plates,
gold bands, a glow along the seam under its lid -- and that is the vault of
the Powderkeg Bank: a round iron door eleven units across, everything the
overseer has ever been paid behind it, and on the roof, on top of the lid,
the cursed idol's altar.  Somebody has laid a fuse to the door.  Somebody
has in fact laid three.

Round the rock are the works that made it all.  West the Wheel Mill, its
waterwheel twenty-four units high under an aqueduct, its trip hammers and
its edge runner; above it the charcoal kilns on their black terrace.  East
the cooperage of ten thousand kegs, a tun as big as the wheel being turned
on its rollers, a run of kegs rolling down off its roof to the wharf; above
it the Fuse House, its spools and its vats of coloured wax.  North, between
the two, the Brimstone Basin, acid-yellow terraces of bubbling pools.
Under the rock the saltpetre cathedral: a white nave twenty high, a
gallery, windows of coloured crystal, an organ.  South the fort steps down
in shot-pocked terraces to the Proving Ground and its two ridiculous guns,
the skittle alley and the sea.  The Old Works (three craters: the first
mill, the second mill, the third) lie south-west, and south-east the
overseer lives in a house wrapped in mattresses, with ducks on what used to
be the fourth, the fifth and the sixth.  Everything that can be padded is:
the roads are quilts, the landings are mattresses, and the whole works goes
about in slippers.

Layout (north is -z; the Scarlet Corsairs' ship off the west shore, the
Azure Buccaneers' off the east)::

    z -118          red cliffs, the head of the aqueduct, the volcano beyond
    z  -82   charcoal kilns  |  BRIMSTONE BASIN  |  fuse house       16
    z  -48   wheel mill =====[   THE STRONGBOX  ]===== cooperage     9.6 / 24
   SCARLET   magazine yard --( saltpetre cathedral )-- pepper yard   3.2   BLUE
    QUEEN    wharf, the gate |  the fort, 24    |   the gate, wharf  1.6  MARLIN
    z   27             terraces, the grand stair, terraces
    z   46   the old works  |  THE PROVING GROUND  |  mattress house
    z   84             the skittles, the beach, the sea

The two halves are the same rock (every terrace, stair, tunnel and crater
is mirrored); only what the works do on them differs.  Ways across: the
nave under the rock, straight through, or its gallery halfway up; the roofs
-- mill, trestle, fort, trestle, cooperage; the south shore and the range;
and the kilns, the basin and the fuse house in the north.  Out of the vault
there is one more: the night exit, a hole in its floor that drops onto a
mattress in the cathedral.  And there are the volunteers' mortars, two that
throw a body from the range up to the fort and two that throw it from the
fort home to the wharf.

The twist is the fuse (``extra["twist"] = "fuse"``, app/game/worlds/
area_rules/plunder_bay/powderkeg.py): a spark runs one of the fuse lines to
the vault door.  Stamp it out (hold E) and it leaves you a wet purse; let
it arrive, and the door comes off, rolls down the grand stair and bowls
over the skittles, and the bank is open.
"""
from __future__ import annotations

import math
import random
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ..calamity_coast.town import skirt
from ..kit import ArenaArea, carve, flight, holed_wall, letters, sign_decal, slab
from .common import DECK, IRON, ROPE, SEA_TOP, SEABED, SHIP_X, Isle, galleon

Rect = Tuple[float, float, float, float]

HALF = (170.0, 120.0)
SKY = {"top": "#4388ee", "horizon": "#fff0d0", "sun": [-0.42, 0.72, 0.55], "clouds": 0.24, "tint": "#fff2dc"}
AMBIENT = "#fff0dc"
GROUND = "#1f6fae"
FOG = 760.0

# ------------------------------------------------------------------ levels
QUAY = 1.6                    # the wharves, flush with the ships' walkways
YARD = 3.2                    # the lower yards, the range
MID = 9.6                     # the mill's terrace and the cooperage's
HIGH = 16.0                   # the kilns' terrace and the Fuse House's
FORT = 24.0                   # the top of the rock; the mill's and the cooperage's roofs
RIM = 38.6                    # the ledge round the strongbox's lid
LID = 45.0                    # the top of its lid
CAVE = 0.8                    # the cathedral's floor
CEIL = 21.0                   # ... and the rock over it
SEA = "#1f6fae"

# ------------------------------------------------------------------ places
# (given for the east half: ax, the distance out from the middle; the west
# half is its mirror)
HALL = (60.0, 90.0, -62.0, -36.0)         # the wheel mill, the cooperage
HATCH = (70.0, 80.0, -60.3, -54.7)        # the stairs up through its roof
PIT = (90.0, 100.0, -62.0, -35.0)         # where the wheel turns, and the tun
WHEEL = (95.5, 11.5, -48.5)               # the wheel's middle, twelve in radius
CHEST = (-28.0, 28.0, -46.0, -10.0)
VAULT = (-24.0, 24.0, -42.0, -14.0)       # the inside of it
CHUTE = (-4.0, 4.0, -38.0, -31.0)         # the night exit
WELL = (8.0, 26.0, -8.0, 4.0)             # the stairs up out of the cathedral
MAGAZINE = (74.0, 90.0, -7.0, 8.0)        # the powder magazine, the pepper store
HOUSE = (85.0, 99.0, 23.0, 37.0)          # the first mill's ruin, the overseer's house
WHARF = (100.0, 112.0, -35.0, 26.0)

# ----------------------------------------------------------------- colours
# the rock, band by band from the sea up (a height, then its shades)
BANDS: List[Tuple[float, Tuple[str, ...]]] = [
    (0.2, ("#5a2824", "#642c26", "#52231f")),
    (3.2, ("#93382a", "#873224", "#9d3e2e")),
    (6.4, ("#c24a2e", "#b8442a", "#cc5234")),
    (9.6, ("#dc6a3e", "#d26238", "#e47244")),
    (11.2, ("#f6cb90", "#efc182", "#fad49c")),
    (16.0, ("#b2402c", "#bc4630", "#a83a28")),
    (18.4, ("#e07842", "#d66e3a", "#e8804c")),
    (24.0, ("#96362a", "#a03c2e", "#8c3026")),
    (26.4, ("#f6ce94", "#eec486", "#fad69e")),
    (31.2, ("#cc5632", "#c24e2c", "#d65e3a")),
    (36.8, ("#a0382a", "#aa3e2e", "#963226")),
    (39.2, ("#eeae6c", "#e6a462", "#f6b878")),
    (60.0, ("#c04c30", "#b6462c", "#ca5438")),
]
EARTH = ("#d4865a", "#cc7e52", "#dc8e62")            # the yards: red earth, trodden
TERRA = ("#e49662", "#dc8e5a", "#ec9e6a")            # the mill's terrace
SHAVING = ("#f2d084", "#eac678", "#f8d88e")          # the cooperage's: shavings
SOOT = ("#403c46", "#38343e", "#484450")             # the kilns' terrace
CHALK = ("#f6e4c8", "#eedaba", "#faecd4")            # the Fuse House's
FLAGS = ("#e2d6c0", "#d8ccb4", "#eaded0")            # the fort's flagstones
BRICKTOP = ("#d2683e", "#c86038", "#da7046")         # the fort's terraces
GRAVEL = ("#e6c298", "#dcb88c", "#eecca4")           # the Proving Ground
SCORCH = ("#6e4c42", "#62423a", "#7a564a")           # the Old Works
LAWN = ("#5eb44e", "#56aa48", "#68be58")             # the overseer's garden
SAND = ("#f8e0ac", "#f0d6a0", "#fce8b8")
WET = ("#dcc08c", "#d4b682")
SULPHUR = ("#fae630", "#f2da20", "#feee4c")
ORANGE = ("#f8a03a", "#f0942c", "#fcaa48")
SALT = ("#f8faff", "#eef4fc", "#ffffff")
SALT_DIM = ("#d6e4f4", "#c8daee", "#e2ecf8")
STONE = ("#cec6ba", "#c4bcae", "#d8d0c4")            # dressed stone: wharves, kerbs
STONE_DARK = "#948c80"
BRICK = ("#c04c30", "#b6442a", "#ca543a")
BLACK = "#1e1e24"
PLATE = ("#30303c", "#2a2a34", "#383844")            # the strongbox's iron
STEEL = "#6a7078"
GOLD = "#f4ba2e"
GOLD_HI = "#ffdc60"
GLOW = "#ffd050"
WOOD = ("#a47044", "#96643c", "#b27c4e")
WOOD_DARK = "#5c3c24"
COBALT = "#2458d0"
WHITE = "#faf4e8"
RED = "#dc3c26"
CRIMSON = "#b8222a"
GREEN = "#3f9a4a"
QUILTS = {-1.0: ("#d8443a", "#f2e6cc", "#eda43a", "#b02a30", "#f0b8a0", "#f2e6cc"),
          1.0: ("#2a62d0", "#f2e6cc", "#eda43a", "#1c3f94", "#9cc4f0", "#f2e6cc")}
CORDS = ("#e23a2a", "#2a62d8", "#f4c62e", "#3aa858", "#f2f0e6")

SIDES = (-1.0, 1.0)


# ================================================================ helpers
def box(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, colour: str, **kw):
    xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
    za, zb = (z0, z1) if z0 <= z1 else (z1, z0)
    return b.box([(xa + xb) / 2.0, (y0 + y1) / 2.0, (za + zb) / 2.0], [xb - xa, y1 - y0, zb - za], colour, **kw)


def pair(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, colour: str, **kw) -> None:
    """The same box on both halves of the island."""
    for sx in SIDES:
        box(b, sx * x0, sx * x1, y0, y1, z0, z1, colour, **kw)


def cyl(b: ArenaArea, x: float, z: float, y0: float, y1: float, d: float, colour: str, **kw):
    return b.cyl([x, (y0 + y1) / 2.0, z], [d, y1 - y0, d], colour, **kw)


def lying(b: ArenaArea, axis: str, x: float, y: float, z: float, length: float, d: float, colour: str, **kw):
    """A cylinder lying along x or z: drawn only."""
    kw.setdefault("collide", False)
    r = [0.0, 0.0, math.pi / 2.0] if axis == "x" else [math.pi / 2.0, 0.0, 0.0]
    return b.cyl([x, y, z], [d, length, d], colour, r=r, **kw)


def rod(b: ArenaArea, a: Sequence[float], c: Sequence[float], w: float, colour: str, **kw):
    """A rope, a brace or a spar from a to c: drawn, never solid."""
    vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    n = math.sqrt(vx * vx + vy * vy + vz * vz)
    return b.box([(a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0], [w, n, w], colour, collide=False,
                 r=[math.acos(max(-1.0, min(1.0, vy / n))), math.atan2(vx, vz), 0.0], **kw)


TURN = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}


def outward(sx: float) -> str:
    """The way a wall faces that looks out from the middle of the island."""
    return "x+" if sx > 0 else "x-"


def inward(sx: float) -> str:
    return "x-" if sx > 0 else "x+"


def plaque(b: ArenaArea, x: float, y: float, z: float, w: float, h: float, facing: str, decal: str,
           colour: str = WHITE, t: float = 0.14, wrap: bool = False, **kw):
    """A board flat on a wall, facing out along ``facing``; (x, y, z) is the
    middle of the wall's face behind it."""
    dx, dz = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}[facing]
    kw.setdefault("collide", t > 0.15)
    part = b.box([x + dx * t / 2.0, y, z + dz * t / 2.0], [w, h, t], colour, r=[0.0, TURN[facing], 0.0], decal=decal,
                 **kw)
    if wrap:
        part["dw"] = 1
    return part


def words(b: ArenaArea, x: float, y: float, z: float, w: float, h: float, facing: str, text: str,
          board: str = WHITE, ink: str = "#2a1a12", **kw):
    return plaque(b, x, y, z, w, h, facing, sign_decal(text, board, ink, w / h), board, **kw)


def enamel(b: ArenaArea, x: float, y: float, z: float, text: str, h: float, facing: str, depth: float = 0.3) -> None:
    """A name in the works' own letters, black enamel and gilt, a board to a
    letter.  (Every one on the island is the same few boards, so that all of
    them together cost no more than an alphabet.)"""
    letters(b, x, y, z, text, h, PLATE[1], GOLD_HI, facing, depth=depth, pitch=h * 0.87)


def printed(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, colour: str, decal: str,
            **kw):
    """A box with a pattern printed over every face of it."""
    part = box(b, x0, x1, y0, y1, z0, z1, colour, decal=decal, **kw)
    part["dw"] = 1
    return part


def stair(b: ArenaArea, axis: str, near: float, far: float, lo: float, hi: float, y0: float, y1: float, colour: Any,
          sx: float = 1.0, rise: float = 0.9, fill: Optional[float] = None, **kw) -> None:
    """A flight on one half of the island, solid down to the lower of the
    floors it joins (or to ``fill``), no riser over ``rise``; given several
    colours its steps take turns in them."""
    base = min(y0, y1) if fill is None else fill
    if not isinstance(colour, str):
        n = max(1, int(math.ceil(abs(y1 - y0) / rise - 1e-6)))
        for k in range(n):
            a, c = near + (far - near) * k / n, near + (far - near) * (k + 1) / n
            top = y0 + (y1 - y0) * (k + 1) / n if y1 > y0 else y0 + (y1 - y0) * k / n
            if axis == "x":
                box(b, sx * a, sx * c, base, top, lo, hi, colour[k % len(colour)], **kw)
            else:
                box(b, sx * lo, sx * hi, base, top, a, c, colour[k % len(colour)], **kw)
        return
    if axis == "x":
        flight(b, "x", sx * near, sx * far, lo, hi, y0, y1, colour, fill=base, rise=rise, **kw)
    else:
        a, c = sorted((sx * lo, sx * hi))
        flight(b, "z", near, far, a, c, y0, y1, colour, fill=base, rise=rise, **kw)


def gangway(b: ArenaArea, axis: str, near: float, far: float, lo: float, hi: float, y0: float, y1: float,
            colours: Sequence[str], sx: float = 1.0, t: float = 0.9, rise: float = 0.8, kerb: str = "") -> None:
    """A stepped ramp of planks in the air: each tread only ``t`` thick, a
    low kerb along both edges."""
    n = max(1, int(math.ceil(abs(y1 - y0) / rise - 1e-6)))
    for i in range(n):
        a, c = near + (far - near) * i / n, near + (far - near) * (i + 1) / n
        y = y0 + (y1 - y0) * (i + 1) / n if y1 > y0 else y0 + (y1 - y0) * i / n
        colour = colours[i % len(colours)]
        if axis == "x":
            box(b, sx * a, sx * c, y - t, y, lo, hi, colour, studs=True)
            if kerb:
                for z0, z1 in ((lo - 0.5, lo), (hi, hi + 0.5)):
                    box(b, sx * a, sx * c, y - t - 0.2, y + 0.6, z0, z1, kerb)
        else:
            box(b, sx * lo, sx * hi, y - t, y, a, c, colour, studs=True)
            if kerb:
                for x0, x1 in ((lo - 0.5, lo), (hi, hi + 0.5)):
                    box(b, sx * x0, sx * x1, y - t - 0.2, y + 0.6, a, c, kerb)


def way(b: ArenaArea, points: Sequence[Sequence[float]]) -> List[List[float]]:
    """A walk, a rope or a row of spots for a rig: places in the world, not
    on the island (the kit only moves a rig's own place, and ``q``)."""
    return [b.at(*p) for p in points]


def floor(b: ArenaArea, x: float, z: float, below: float = 80.0) -> float:
    """The highest solid top under (x, z) at or below ``below``."""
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


def _hash(i: int, j: int, s: int = 0) -> float:
    n = (i * 374761393 + j * 668265263 + s * 982451653) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def noise(x: float, z: float, s: int = 0) -> float:
    """Smooth value noise, 0 to 1."""
    i, j = math.floor(x), math.floor(z)
    fx, fz = x - i, z - j
    fx, fz = fx * fx * (3.0 - 2.0 * fx), fz * fz * (3.0 - 2.0 * fz)
    a, c = _hash(i, j, s), _hash(i, j + 1, s)
    a += (_hash(i + 1, j, s) - a) * fx
    c += (_hash(i + 1, j + 1, s) - c) * fx
    return a + (c - a) * fz


def within(r: Rect, x: float, z: float, pad: float = 0.0) -> bool:
    return r[0] - pad <= x < r[1] + pad and r[2] - pad <= z < r[3] + pad


# =============================================================== the rock
# Everything of the island that is ground is one block model: columns on an
# uneven grid, each a stack of solid spans, sliced into the rock's bands and
# merged into as few slabs as they will go into.  A cave is a gap in a
# column.  The two halves come out the same.
Span = Tuple[float, float, Optional[Tuple[str, ...]]]     # from, to, what its top is laid with

SKIN = 0.5
XS = [0.0, 4.0, 8.0, 12.0, 17.0, 22.0, 26.0, 30.0, 34.0, 38.0, 41.0, 44.0, 46.0, 48.0, 50.0, 53.0, 57.0, 60.0, 62.0,
      65.5, 69.0, 72.0, 75.0, 78.0, 82.0, 85.0, 89.0, 90.0, 93.0, 96.0, 98.0, 100.0, 102.0, 104.0, 106.0, 108.0, 110.0,
      112.0, 115.0]
ZS = [-135.6, -130.0, -125.0, -120.0, -116.0, -112.0, -108.0, -104.0, -101.0, -98.0, -95.0, -92.0, -89.0, -86.0, -83.0,
      -80.0, -77.0, -74.0, -70.0, -67.0, -64.5, -62.0, -59.0, -56.0, -53.0, -50.0, -47.0, -44.0, -41.0, -38.0, -35.0,
      -31.0, -30.0, -29.0, -26.0, -23.0, -22.0, -20.0, -17.0, -14.0, -11.0, -8.0, -5.0, -2.0, 2.0, 4.0, 8.0, 11.0, 14.0,
      17.0, 20.0, 24.0, 28.0, 31.0, 34.0, 38.0, 42.0, 45.0, 48.0, 51.0, 54.0, 57.0, 60.0, 63.0, 66.0, 69.0, 72.0, 75.0,
      78.0, 81.0, 84.0, 87.0, 90.0, 93.0, 96.0, 99.0, 102.0, 105.0, 108.0]

# the craters: middle, how wide, how deep (the works' first three mills in the
# west; in the east the overseer has had them made into duck ponds)
CRATERS = [(74.0, 47.0, 9.0, 3.2), (85.0, 68.0, 12.0, 4.8), (62.0, 74.0, 9.5, 4.8)]
# the stairs cut into the terraces: where, and the floor they start from
NOTCHES = [((62.0, 69.0, -30.0, -22.0), YARD), ((82.0, 89.0, -30.0, -22.0), YARD), ((50.0, 57.0, -70.0, -62.0), MID),
           ((41.0, 50.0, -62.0, -56.0), 2.0)]


# the Brimstone Basin's pools, each with a level shelf of its own
POOLS = [((22.0, 34.0, -62.0, -56.0), 2.0), ((12.0, 22.0, -70.0, -64.5), 3.6), ((26.0, 38.0, -70.0, -64.5), 3.6),
         ((8.0, 17.0, -80.0, -74.0), 5.2), ((22.0, 34.0, -80.0, -74.0), 5.2), ((12.0, 22.0, -89.0, -83.0), 8.4),
         ((26.0, 38.0, -89.0, -83.0), 8.4), ((8.0, 17.0, -98.0, -92.0), 11.6), ((22.0, 30.0, -95.0, -89.0), 10.0)]


def coast_x(z: float) -> float:
    """How far out the land runs, east and west."""
    if -35.0 <= z <= 28.0:
        return 100.0
    if z < 0.0:
        return 103.0 + 5.0 * noise(z * 0.13, 5.0, 3)
    return 99.0 + 5.0 * noise(z * 0.11, 9.0, 4) - max(0.0, z - 66.0) * 0.32


def coast_z(ax: float) -> float:
    """How far south it runs."""
    if ax < 14.0:
        return 91.0
    return 88.0 + 5.0 * noise(ax * 0.09, 2.0, 5) - max(0.0, ax - 66.0) * 0.26


def crater(ax: float, z: float) -> Tuple[float, float]:
    """What the craters do to the ground at a place: how much it is raised
    (the rims) or dug (the bowls), and how near the middle of one it is."""
    add, near = 0.0, 0.0
    for cx, cz, r, depth in CRATERS:
        d = math.hypot(ax - cx, z - cz) / r
        d *= 0.9 + 0.2 * noise(ax * 0.3, z * 0.3, 8)
        if d < 0.86:
            k = max(0.0, 1.0 - d / 0.86)
            add -= depth * min(1.0, k * 1.7)
            near = max(near, 0.5 + 0.5 * k)
        elif d < 1.2:
            add += 1.6
            near = max(near, 0.4)
        elif d < 1.45:
            near = max(near, 0.2)
    return add, near


def basin(ax: float, z: float) -> float:
    """The Brimstone Basin's terraces, a step higher every few strides north."""
    for r, y in POOLS:
        if within(r, ax, z):
            return y
    if z >= -62.0:
        return 2.0
    if z < -95.0:
        return 11.6
    k = (-62.0 - z + 3.4 * math.sin(ax * 0.19 + 0.4) + 1.8 * math.sin(ax * 0.47 + 1.0)) / 6.6
    return 3.6 + 1.6 * max(0.0, min(5.0, math.floor(k)))


def land(x: float, z: float) -> List[Span]:
    """What stands at (x, z): spans of rock from the bottom up."""
    ax, west = abs(x), x < 0.0
    # ---- the cliffs along the north, stepping back and up
    front = -101.0 - 4.0 * noise(ax * 0.10, 1.0, 21)
    if z < front:
        back = front - z
        if ax > 107.0 + 5.0 * noise(z * 0.1, 3.0, 22):
            return [(SEABED, -0.2, None)] if ax < 112.0 else []
        h = 22.4 + 5.6 * noise(ax * 0.13, z * 0.09, 23) + back * 0.42 + 6.0 * noise(ax * 0.055, 7.0, 24)
        h -= max(0.0, ax - 88.0) * 0.36
        return [(SEABED, round(h / 1.6) * 1.6, None)]
    if ax >= PIT[0] and PIT[2] <= z < PIT[3]:
        return []                                        # the wheel's pit, open to the sea
    cx, cz = coast_x(z), coast_z(ax)
    out = max(ax - cx, z - cz)
    if out > 0.0:
        if -35.0 <= z < 28.0 and z - cz <= 0.0:
            return []                                    # the wharf's own
        if z < 0.0:
            return [(SEABED, 1.6, None)] if out < 3.4 else ([(SEABED, -0.2, None)] if out < 5.6 else [])
        if out < 3.6:
            return [(SEABED, 1.6, SAND)]
        if out < 7.0:
            return [(SEABED, 0.2, SAND)]
        return [(SEABED, -1.6, WET)] if out < 10.6 else []
    for r, y in NOTCHES:
        if within(r, ax, z):
            return [(SEABED, y, BRICKTOP)]
    # ---- the rock in the middle, hollow
    if -56.0 <= z < 20.0 and ax < 48.0:
        return rock(ax, z)
    if 20.0 <= z < 34.0 and ax < 46.0:
        return [(SEABED, HIGH, BRICKTOP)]
    if 34.0 <= z < 48.0 and ax < 50.0:
        return [(SEABED, MID, BRICKTOP)]
    # ---- the terraces
    if z < -62.0 and ax >= 41.0:
        return [(SEABED, HIGH, SOOT if west else CHALK)]
    if z < -56.0 and ax < 50.0:
        h = basin(ax, z)
        return [(SEABED, h, SULPHUR if noise(ax * 0.3, z * 0.3, 12) < 0.72 or h > 10.0 else ORANGE)]
    if z < -22.0:
        return [(SEABED, MID, TERRA if west else SHAVING)]
    if z < 28.0 or ax < 50.0 or within(HOUSE, ax, z, 1.0):
        return [(SEABED, YARD, GRAVEL if z >= 48.0 else EARTH)]
    # ---- the Old Works (west) and the overseer's garden (east)
    add, near = crater(ax, z)
    h = YARD + 0.8 * math.floor(2.4 * noise(ax * 0.10, z * 0.10, 41)) * (1.0 if near < 0.15 and ax > 62.0 else 0.0)
    h = YARD + round(add / 1.6) * 1.6 if add else h
    if west:
        skin = ("#4e3a34", "#46342e", "#563e38") if near > 0.35 else (SCORCH if near > 0.1 else EARTH)
    else:
        skin = ("#6ec45e", "#66ba56", "#78cc68") if near > 0.35 else LAWN
    return [(SEABED, h, skin)]


def rock(ax: float, z: float) -> List[Span]:
    """The rock under the fort, with the saltpetre cathedral out of it."""
    if within(WELL, ax, z):
        return [(SEABED, CAVE, SALT_DIM)]                # the stairs come up here, open to the sky
    if -30.0 <= z < 2.0 and ax < 44.0:
        return [(SEABED, CAVE, SALT_DIM), (CEIL, FORT, FLAGS)]
    if ax >= 44.0:
        if -20.0 <= z < -8.0:
            return [(SEABED, CAVE, SALT_DIM), (14.4, FORT, FLAGS)]     # the west and the east mouths
        if -29.0 <= z < -23.0:
            return [(SEABED, MID, SALT_DIM), (18.4, FORT, FLAGS)]      # the gallery's doors
    if ax < 8.0 and -56.0 <= z < -30.0:
        if ax < CHUTE[1] and CHUTE[2] <= z < CHUTE[3]:
            return [(SEABED, CAVE, SALT_DIM)]            # the night exit comes down here
        return [(SEABED, CAVE, SALT_DIM), (16.0, FORT, FLAGS)]
    if ax < 8.0 and 2.0 <= z < 14.0:
        return [(SEABED, CAVE, SALT_DIM), (18.4, FORT, FLAGS)]         # the apse
    return [(SEABED, FORT, FLAGS)]


def _strata(b: ArenaArea) -> int:
    """Lay the whole island: slice every column into the bands, merge."""
    xs = [-v for v in reversed(XS[1:])] + XS
    zs = ZS
    nx, nz = len(xs) - 1, len(zs) - 1
    cols = [[land((xs[i] + xs[i + 1]) / 2.0, (zs[j] + zs[j + 1]) / 2.0) for j in range(nz)] for i in range(nx)]
    laid = 0

    def merge(keys: Dict[Tuple[int, int], object]):
        """Greedy rectangles over cells that share a key."""
        done = set()
        for i in range(nx):
            for j in range(nz):
                key = keys.get((i, j))
                if key is None or (i, j) in done:
                    continue
                j1 = j + 1
                while j1 < nz and keys.get((i, j1)) == key and (i, j1) not in done:
                    j1 += 1
                i1 = i + 1
                while i1 < nx and all(keys.get((i1, q)) == key and (i1, q) not in done for q in range(j, j1)):
                    i1 += 1
                for p in range(i, i1):
                    for q in range(j, j1):
                        done.add((p, q))
                yield (xs[i], xs[i1], zs[j], zs[j1]), key

    # the rock, band by band
    below = SEABED
    for n, (above, shades) in enumerate(BANDS):
        keys: Dict[Tuple[int, int], object] = {}
        extra: Dict[Tuple[int, int], object] = {}
        for i in range(nx):
            for j in range(nz):
                for lo, hi, skin in cols[i][j]:
                    top = hi - SKIN if skin else hi
                    y0, y1 = max(lo, below), min(top, above)
                    if y1 - y0 > 0.01:
                        (extra if (i, j) in keys else keys)[(i, j)] = (round(y0, 3), round(y1, 3))
        for some in (keys, extra):
            for (x0, x1, z0, z1), (y0, y1) in merge(some):
                shade = shades[int(_hash(int(abs(x0 + x1)), int(z0 * 3 + z1), n) * 2.999)]
                box(b, x0, x1, y0, y1, z0, z1, shade, studs=True)
                laid += 1
        below = above
    # what its tops are laid with, in patches
    keys = {}
    more: Dict[Tuple[int, int], object] = {}
    for i in range(nx):
        for j in range(nz):
            for lo, hi, skin in cols[i][j]:
                if not skin:
                    continue
                cx, cz = abs(xs[i] + xs[i + 1]) / 2.0, (zs[j] + zs[j + 1]) / 2.0
                tone = skin[int(noise(cx * 0.055, cz * 0.055, 51) * (len(skin) - 0.001))]
                (more if (i, j) in keys else keys)[(i, j)] = (round(hi, 3), tone)
    for some in (keys, more):
        for (x0, x1, z0, z1), (top, tone) in merge(some):
            box(b, x0, x1, top - SKIN, top, z0, z1, tone, studs=True)
            laid += 1
    return laid


# ================================================================= the sea
def _sea(isle: Isle) -> None:
    b = isle.b
    hx, hz = HALF
    m = b.margin
    whole = (-hx - m, hx + m, -hz - m, hz + m)
    for k, piece in enumerate(carve(whole, [(-60.0, 60.0, 100.0, hz + m)])):
        slab(b, piece, SEABED, 3.0, ("#4a8a96", "#42808e")[k % 2], studs=True)
    slab(b, (-60.0, 60.0, 100.0, hz + m), SEABED, 3.0, "#3a7688", studs=True)
    isle.water(whole, SEABED, colour=SEA, alpha=0.6)
    far = 1500.0
    for x0, x1, z0, z1 in ((-hx - m - far, -hx - m, -hz - m - far, hz + m + far),
                           (hx + m, hx + m + far, -hz - m - far, hz + m + far),
                           (-hx - m, hx + m, -hz - m - far, -hz - m),
                           (-hx - m, hx + m, hz + m, hz + m + far)):
        b.box([(x0 + x1) / 2.0, (SEABED + SEA_TOP) / 2.0, (z0 + z1) / 2.0], [x1 - x0, SEA_TOP - SEABED, z1 - z0], SEA,
              material="glass", alpha=0.66, collide=False)
    skirt(b, hx, hz, "#174f78", reach=1500.0, top=SEABED - 3.05)


def _reefs(isle: Isle) -> None:
    """The edge of the world: red rocks standing out of the sea."""
    b = isle.b
    rng = isle.rng
    hx, hz = HALF
    m = b.margin
    for k in range(15):
        z = -hz + 26.0 + (k + 0.5) * (2 * hz + m - 26.0) / 15.0
        h = rng.choice((-1.8, 0.4, 2.4, 5.0, 8.0))
        d = (2 * hz + m - 26.0) / 15.0 - rng.uniform(1.0, 6.0)
        w = rng.uniform(5.0, m - 3.0)
        for sgn in (-1.0, 1.0):
            x = sgn * (hx + m / 2.0 + rng.uniform(-1.5, 1.5))
            _stack(b, x, z, w, d, h, k)
    for k in range(20):
        x = -hx + (k + 0.5) * 2 * hx / 20.0
        h = rng.choice((-1.8, 0.4, 1.6, 3.4))
        _stack(b, x, hz + m / 2.0 + rng.uniform(-1.5, 1.5), 2 * hx / 20.0 - rng.uniform(2.0, 7.0), rng.uniform(5.0, m - 3.0),
               h, k)


def _stack(b: ArenaArea, x: float, z: float, w: float, d: float, top: float, k: int, base: float = SEABED,
           collide: bool = True) -> None:
    """A rock standing in the sea, banded like the island."""
    y0, n = base, 0
    for above, shades in BANDS:
        y1 = min(top, above)
        if y1 - y0 < 0.05:
            if above < y0:
                continue
            break
        inset = 0.35 * n
        if w - 2 * inset < 1.5 or d - 2 * inset < 1.5:
            break
        b.box([x, (y0 + y1) / 2.0, z], [w - 2 * inset, y1 - y0, d - 2 * inset], shades[k % 3], studs=True,
              collide=collide)
        y0 = y1
        n += 1


# ================================================================== props
def keg(b: ArenaArea, x: float, z: float, y: Optional[float] = None, s: float = 1.0, colour: str = "",
        band: str = IRON) -> float:
    """A powder keg stood on its end; returns its top."""
    y = floor(b, x, z) if y is None else y
    cyl(b, x, z, y, y + 3.2 * s, 2.6 * s, colour or WOOD[0])
    for h in (0.45, 2.45):
        cyl(b, x, z, y + h * s, y + (h + 0.3) * s, 2.72 * s, band, material="metal", collide=False)
    return y + 3.2 * s


def kegwall(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, k: int = 0) -> None:
    """Kegs stacked on their sides, heads out: blocks printed with them, as
    near to six units a side as they will go."""
    xa, xb = min(x0, x1), max(x0, x1)
    nx, ny, nz = (max(1, int(round(v / 5.6))) for v in (xb - xa, y1 - y0, z1 - z0))
    for i in range(nx):
        for j in range(ny):
            for q in range(nz):
                printed(b, xa + (xb - xa) * i / nx, xa + (xb - xa) * (i + 1) / nx, y0 + (y1 - y0) * j / ny,
                        y0 + (y1 - y0) * (j + 1) / ny, z0 + (z1 - z0) * q / nz, z0 + (z1 - z0) * (q + 1) / nz,
                        ("#b8824e", "#ac7644", "#c28c56")[(i + j * 2 + q + k) % 3], "pk_kegwall")


def mattress(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, colour: str = "#eef2f8",
             **kw):
    """Anything that can be padded is."""
    return printed(b, x0, x1, y0, y1, z0, z1, colour, "pk_tick", **kw)


def quilt(b: ArenaArea, sx: float, x0: float, x1: float, z0: float, z1: float, y: float, seed: int = 0) -> None:
    """A road: quilted pads in the crew's colours, four units a side."""
    nx, nz = max(1, int(round((x1 - x0) / 4.0))), max(1, int(round((z1 - z0) / 4.0)))
    colours = QUILTS[sx]
    for i in range(nx):
        for j in range(nz):
            a, c = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx
            e, f = z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz
            colour = colours[(i * 2 + j * 3 + seed + int(_hash(i, j, seed) * 2.99)) % len(colours)]
            printed(b, sx * (a + 0.07), sx * (c - 0.07), y, y + 0.34, e + 0.07, f - 0.07, colour, "pk_quilt")


def safety_lamp(b: ArenaArea, x: float, z: float, y: Optional[float] = None, h: float = 7.0) -> None:
    """A lamp nobody can light a fuse at: the flame shut in a glass, the
    post padded as high as anybody can walk into it."""
    y = floor(b, x, z) if y is None else y
    cyl(b, x, z, y, y + h, 0.7, IRON, material="metal")
    mattress(b, x - 0.65, x + 0.65, y, y + 2.6, z - 0.65, z + 0.65)
    box(b, x - 0.8, x + 0.8, y + h, y + h + 0.3, z - 0.8, z + 0.8, IRON, material="metal")
    box(b, x - 0.55, x + 0.55, y + h + 0.3, y + h + 1.9, z - 0.55, z + 0.55, "#ffd27a", material="neon")
    box(b, x - 0.9, x + 0.9, y + h + 1.9, y + h + 2.3, z - 0.9, z + 0.9, IRON, material="metal")


def shot_pile(b: ArenaArea, x: float, z: float, y: Optional[float] = None, n: int = 3) -> None:
    """Round shot in a pyramid, each layer on the one below."""
    y = floor(b, x, z) if y is None else y
    d = 1.3
    for k in range(n):
        m = n - k
        for i in range(m):
            for j in range(m):
                b.sphere([x + (i - (m - 1) / 2.0) * d, y + d * 0.5 + k * d * 0.72, z + (j - (m - 1) / 2.0) * d], [d, d, d],
                         "#2c2c34", material="metal", collide=False)
    s = n * d * 0.92
    box(b, x - s / 2.0, x + s / 2.0, y, y + d * 0.72 * n, z - s / 2.0, z + s / 2.0, "#2c2c34", alpha=0.0)


def sacks(b: ArenaArea, x: float, z: float, y: float, along: str = "x", n: int = 3, colour: str = "#e2d2a8") -> None:
    """Sacks piled up, a row less each layer."""
    for k in range(3):
        m = n - k
        for i in range(max(0, m)):
            u = (i - (m - 1) / 2.0) * 2.5
            cx, cz = (x + u, z) if along == "x" else (x, z + u)
            w, d = (2.36, 1.9) if along == "x" else (1.9, 2.36)
            box(b, cx - w / 2.0, cx + w / 2.0, y + k * 1.1, y + (k + 1) * 1.1, cz - d / 2.0, cz + d / 2.0,
                (colour, "#d8c69a")[(i + k) % 2])


def flagpole(b: ArenaArea, x: float, z: float, y: float, h: float, colour: str, seed: int = 0) -> None:
    cyl(b, x, z, y, y + h, 0.6, WHITE)
    b.sphere([x, y + h + 0.35, z], [0.9, 0.9, 0.9], GOLD, material="metal", collide=False)
    b.rig("pk_flag", x, y + h - 0.4, z, colour=colour, seed=seed)


# ============================================================= the wharves
def _wharf(isle: Isle) -> None:
    """The landing on each shore: stone, a kerb between the walkways, kegs
    waiting for a ship, a crane, the foot of the rope railway; the works'
    gates over the two roads in."""
    b = isle.b
    x0, x1, z0, z1 = WHARF
    for sx in SIDES:
        crew = CRIMSON if sx < 0 else COBALT
        box(b, sx * x0, sx * x1, SEABED, QUAY - 0.5, z0, z1, STONE_DARK, studs=True)
        for k in range(4):
            for j in range(5):
                za, zb = z0 + (z1 - z0) * j / 5.0, z0 + (z1 - z0) * (j + 1) / 5.0
                box(b, sx * (x0 + 3 * k), sx * (x0 + 3 * k + 3), QUAY - 0.5, QUAY, za, zb,
                    STONE[(k + j * 2) % 3], studs=True)
        for za, zb in ((-35.0, -18.6), (-11.4, 11.4), (18.6, 26.0)):
            box(b, sx * 111.1, sx * 112.0, QUAY, QUAY + 0.5, za, zb, STONE_DARK)
        for z in (-31.0, -22.0, -6.0, 6.0, 22.0):
            cyl(b, sx * 109.8, z, QUAY, QUAY + 1.3, 1.2, IRON, material="metal")
        # kegs waiting for a ship, stowed under the run
        kegwall(b, sx * 102.2, sx * 105.8, QUAY, QUAY + 5.0, -34.4, -29.6)
        for k, (x, z) in enumerate(((108.6, -33.6), (108.2, -27.4), (102.0, -4.6))):
            keg(b, sx * x, z, QUAY, 1.0, WOOD[k % 3])
        flagpole(b, sx * 110.4, 25.2, QUAY, 17.0, crew, seed=3 if sx > 0 else 1)
        # the rope railway's stage, on a pier of its own past the landing
        box(b, sx * 101.4, sx * 107.8, SEABED, QUAY, 26.0, 31.0, STONE_DARK, studs=True)
        kegwall(b, sx * 106.2, sx * 107.8, QUAY, QUAY + 2.6, 26.4, 30.8, 1)
        safety_lamp(b, sx * 101.4, -8.4, QUAY)
        safety_lamp(b, sx * 101.4, 10.0, QUAY)
        # the crane: its post, its jib over the water side, the brace
        cx, cz = sx * 109.6, 0.0
        box(b, cx - 1.4, cx + 1.4, QUAY, QUAY + 1.0, cz - 1.4, cz + 1.4, STONE_DARK)
        cyl(b, cx, cz, QUAY + 1.0, QUAY + 15.0, 1.3, WOOD_DARK)
        box(b, cx - sx * 9.0, cx + sx * 2.0, QUAY + 14.0, QUAY + 15.0, cz - 0.5, cz + 0.5, WOOD[1])
        rod(b, (cx, QUAY + 9.0, cz), (cx - sx * 6.0, QUAY + 14.0, cz), 0.6, WOOD_DARK)
        b.rig("pk_crane", cx - sx * 8.0, QUAY + 14.0, cz, drop=10.6, seed=2 if sx > 0 else 1)
        # the works' gates
        for z, text in ((-14.0, ("POWDERKEG", "WORKS")), (15.0, ("WIPE YOUR", "FEET"))):
            for e in (-1.0, 1.0):
                zc = z + e * 6.0
                box(b, sx * 96.6, sx * 98.4, YARD, YARD + 9.4, zc - 0.8, zc + 0.8, BRICK[0], studs=True)
                for k in range(3):
                    box(b, sx * 96.45, sx * 98.55, YARD + 1.4 + k * 2.8, YARD + 2.0 + k * 2.8, zc - 0.95, zc + 0.95,
                        STONE[2])
                box(b, sx * 96.2, sx * 98.8, YARD + 9.4, YARD + 10.0, zc - 1.2, zc + 1.2, STONE[0])
                b.sphere([sx * 97.5, YARD + 11.2, zc], [2.5, 2.5, 2.5], BLACK, material="metal")
                cyl(b, sx * 97.5, zc, YARD + 12.3, YARD + 12.9, 0.7, GOLD, material="metal", collide=False)
                b.rig("pk_glint", sx * 97.5, YARD + 13.1, zc, seed=int(z + e * 3 + sx))
            box(b, sx * 97.0, sx * 98.0, YARD + 8.3, YARD + 11.1, z - 5.2, z + 5.2, crew)
            for side, facing, rows in ((98.0, outward(sx), text), (97.0, inward(sx), ("MIND HOW", "YOU GO"))):
                for k, row in enumerate(rows):
                    enamel(b, sx * side, YARD + 10.35 - 1.3 * k, z, row, 1.15, facing, depth=0.14)


def _roads(isle: Isle) -> None:
    """The quilts: from the wharf to the cathedral's mouth, from the wharf
    round to the Proving Ground, over the terraces."""
    b = isle.b
    for sx in SIDES:
        s = 1 if sx > 0 else 5
        quilt(b, sx, 48.0, 96.0, -18.0, -10.0, YARD, s)
        quilt(b, sx, 61.0, 96.0, 11.0, 19.0, YARD, s + 3)
        quilt(b, sx, 53.0, 61.0, 11.0, 56.0, YARD, s + 7)
        quilt(b, sx, 9.0, 61.0, 56.0, 64.0, YARD, s + 11)
        quilt(b, sx, 48.0, 90.0, -34.0, -30.0, MID, s + 17)
        quilt(b, sx, 50.0, 58.0, -62.0, -34.0, MID, s + 23)
        quilt(b, sx, 50.0, 58.0, -78.0, -70.0, HIGH, s + 29)
        quilt(b, sx, 58.0, 90.0, -78.0, -74.0, HIGH, s + 31)


# ========================================================= the lower yards
def _yards(isle: Isle) -> None:
    """Between the two roads: the magazine under its turf, with a door on
    each; the works' square with the founder's monument; the board on the
    cliff."""
    b = isle.b
    for sx in SIDES:
        west = sx < 0
        turf = ("#8a9a4a", "#7e8e42", "#96a656") if west else LAWN
        x0, x1, z0, z1 = MAGAZINE
        mid = (x0 + x1) / 2.0
        # the room: brick, a door to each road
        top = YARD + 8.4
        for z, face in ((z0 + 0.6, "z-"), (z1 - 0.6, "z+")):
            holed_wall(b, "x", z, 1.2, *sorted((sx * x0, sx * x1)), YARD, top, BRICK[1],
                       holes=[(*sorted((sx * (mid - 3.2), sx * (mid + 3.2))), YARD, YARD + 7.8)])
            zf = z0 if face == "z-" else z1
            e = -1.0 if face == "z-" else 1.0
            for x in (mid - 4.2, mid + 4.2):
                box(b, sx * (x - 0.8), sx * (x + 0.8), YARD, top + 1.0, zf, zf + e * 0.8, STONE[2])
            box(b, sx * (mid - 5.4), sx * (mid + 5.4), top + 1.0, top + 2.4, zf - e * 0.6, zf + e * 1.0, STONE[0])
            enamel(b, sx * mid, top + 1.7, zf + e * 1.0, "MAGAZINE" if west else "PEPPER", 1.15, face, depth=0.14)
        for x in (x0 + 0.6, x1 - 0.6):
            box(b, sx * (x - 0.6), sx * (x + 0.6), YARD, top, z0 + 1.2, z1 - 1.2, BRICK[2])
        box(b, sx * x0, sx * x1, top, top + 1.0, z0, z1, STONE_DARK)
        box(b, sx * (x0 + 0.4), sx * (x1 - 0.4), top + 1.0, top + 1.6, z0 + 0.6, z1 - 0.6, turf[0], studs=True)
        # the blast banks, a stride a step
        for k in range(5):
            box(b, sx * (x0 - 10.0 + 2 * k), sx * (x0 - 8.0 + 2 * k), YARD, YARD + 1.8 * (k + 1), z0, z1, turf[k % 3],
                studs=True)
        for k in range(4):
            box(b, sx * (x1 + 2 * (3 - k)), sx * (x1 + 2 * (4 - k)), YARD, YARD + 2.0 * (k + 1), z0, z1,
                turf[(k + 1) % 3], studs=True)
        # ... held up at both ends by a wall of brick, coped with stone
        for k, (xa, xb, h) in enumerate([(x0 - 10.0 + 2 * k, x0 - 8.0 + 2 * k, 1.8 * (k + 1)) for k in range(5)] +
                                        [(x1 + 2 * (3 - k), x1 + 2 * (4 - k), 2.0 * (k + 1)) for k in range(4)]):
            for za, zb in ((z0 - 0.5, z0), (z1, z1 + 0.5)):
                box(b, sx * xa, sx * xb, YARD, YARD + h - 0.1, za, zb, BRICK[k % 3])
                box(b, sx * xa, sx * xb, YARD + h - 0.1, YARD + h + 0.4, za - 0.15, zb + 0.15, STONE[k % 3])
        # inside: a copper floor, kegs in racks down both sides, one lamp
        # behind glass
        box(b, sx * (x0 + 1.2), sx * (x1 - 1.2), YARD, YARD + 0.14, z0 + 1.2, z1 - 1.2, "#d07a3a", material="metal")
        for x in (x0 + 2.4, x1 - 2.4):
            for y in (0.14, 3.6):
                box(b, sx * (x - 1.2), sx * (x + 1.2), YARD + y, YARD + y + 0.5, z0 + 1.6, z1 - 1.6, WOOD_DARK)
                printed(b, sx * (x - 1.1), sx * (x + 1.1), YARD + y + 0.5, YARD + y + 3.0, z0 + 1.8, 0.4,
                        WOOD[1], "pk_kegwall")
                printed(b, sx * (x - 1.1), sx * (x + 1.1), YARD + y + 0.5, YARD + y + 3.0, 0.6, z1 - 1.8,
                        WOOD[2], "pk_kegwall")
        box(b, sx * (mid - 0.8), sx * (mid + 0.8), top - 0.3, top, -0.3, 1.3, IRON, material="metal", collide=False)
        box(b, sx * (mid - 0.5), sx * (mid + 0.5), top - 1.5, top - 0.3, 0.0, 1.0, "#ffd27a", material="neon",
            collide=False)
        # ... and on the magazine's roof, of all places, somebody flying a kite
        cyl(b, sx * (mid + 4.0), 5.0, top + 1.6, top + 3.2, 0.8, WOOD_DARK)
        b.rig("pk_kite", sx * (mid + 4.0), top + 3.0, 5.0, side=sx, seed=2 if west else 5)
        # the founder's monument: a pair of boots, smoking
        mx, mz = 57.0, -1.0
        for w, y0, y1, c in ((7.0, 0.0, 0.7, STONE[1]), (5.6, 0.7, 1.4, STONE[0]), (4.0, 1.4, 5.2, STONE[2]),
                             (4.6, 5.2, 5.8, STONE[0])):
            box(b, sx * (mx - w / 2.0), sx * (mx + w / 2.0), YARD + y0, YARD + y1, mz - w / 2.0, mz + w / 2.0, c)
        for face, dx, dz in (("z+", 0.0, 2.0), ("z-", 0.0, -2.0)):
            words(b, sx * mx + dx, YARD + 3.4, mz + dz, 3.4, 2.6, face, "OUR FOUNDER WENT FAR", "#c8963c", "#2a1a08",
                  material="metal")
        words(b, sx * (mx + 2.0), YARD + 3.4, mz, 3.4, 2.6, outward(sx), "OUR FOUNDER WENT FAR", "#c8963c",
              "#2a1a08", material="metal")
        for e in (-0.8, 0.8):
            box(b, sx * mx + e - 0.55, sx * mx + e + 0.55, YARD + 5.8, YARD + 6.6, mz - 0.7, mz + 1.5, "#a8702c",
                material="metal")
            box(b, sx * mx + e - 0.5, sx * mx + e + 0.5, YARD + 6.6, YARD + 8.6, mz - 0.7, mz + 0.4, "#b87c34",
                material="metal")
        b.rig("pk_smoke", sx * mx, YARD + 8.7, mz - 0.1, seed=4 if west else 9, thin=1)
        # NO SMOKING, and a rack for the pipes of everybody who came to read it
        px, pz = 51.0, 7.0
        for x in (px - 2.0, px + 2.0):
            cyl(b, sx * x, pz, YARD, YARD + 6.6, 0.5, WOOD_DARK)
        box(b, sx * (px - 2.4), sx * (px + 2.4), YARD + 3.0, YARD + 6.4, pz - 0.2, pz + 0.2, WHITE)
        for face, e in (("z+", 0.2), ("z-", -0.2)):
            plaque(b, sx * px, YARD + 4.7, pz + e, 4.6, 3.2, face, "pk_nosmoking")
        box(b, sx * (px - 2.2), sx * (px + 2.2), YARD + 1.6, YARD + 2.0, pz - 0.5, pz + 0.5, WOOD[1])
        for k in range(5):
            x = sx * (px - 1.6 + k * 0.8)
            box(b, x - 0.12, x + 0.12, YARD + 2.0, YARD + 2.5, pz - 0.12, pz + 0.12, "#5a2a14", collide=False)
            box(b, x - 0.2, x + 0.2, YARD + 2.3, YARD + 2.75, pz + 0.1, pz + 0.5, "#7a3a1c", collide=False)
        b.rig("pk_smoke", sx * (px + 0.8), YARD + 2.8, pz + 0.3, seed=11, wisp=1)
        for x, z in ((49.4, -6.4), (62.6, 8.8), (92.6, -20.6), (71.0, 21.4), (92.0, 21.6)):
            safety_lamp(b, sx * x, z, YARD)
        for k, (x, z) in enumerate(((66.6, 23.6), (69.6, 24.4), (72.4, 23.8), (68.0, 26.6))):
            keg(b, sx * x, z, YARD, 1.0, WOOD[(k + 1) % 3])
        # ---- on the cliff over the cathedral's mouth, for the ships to read
        f, out = sx * 48.0, outward(sx)
        box(b, f, f + sx * 0.7, 15.4, 23.4, -24.0, -4.0, WOOD_DARK)
        box(b, f + sx * 0.7, f + sx * 0.9, 15.9, 22.9, -23.5, -4.5, "#1e1e26")
        enamel(b, f + sx * 0.9, 21.9, -14.0, "DAYS SINCE LAST", 1.5, out, depth=0.12)
        enamel(b, f + sx * 0.9, 20.2, -14.0, "EXPLOSION", 1.5, out, depth=0.12)
        plaque(b, f + sx * 0.9, 17.7, -14.0, 3.6, 3.2, out, sign_decal("0", "#fdf6e4", "#c02418", 1.1), "#fdf6e4",
               t=0.3)
        for dz in (-6.4, 6.4):
            plaque(b, f + sx * 0.9, 17.7, -14.0 + dz, 3.2, 3.2, out, "pk_boom", "#1e1e26")
        b.rig("pk_signwriter", f + sx * 2.4, 15.6, -14.0, side=sx, seed=int(sx + 2))


# ======================================================== the two great halls
def _halls(isle: Isle) -> None:
    """The Wheel Mill in the west and the cooperage in the east: the same
    walls, the same stairs up through the same roof; the trestle over to the
    fort, and the keg run (in the west the wash from the wheel) down from
    the roof to the wharf."""
    b = isle.b
    x0, x1, z0, z1 = HALL
    y0, y1 = MID, FORT - 1.2
    for sx in SIDES:
        west = sx < 0
        lower = STONE if west else BRICK
        upper = ("#fbf5e6", "#f6eedc") if west else ("#e2a350", "#d89846")
        beam = COBALT if west else "#8c4a22"
        mid = YARD + 10.6
        t = 1.5
        front = [(71.0, 79.0, y0, y0 + 9.2), (62.8, 67.6, y0 + 4.2, y0 + 9.6), (82.4, 87.2, y0 + 4.2, y0 + 9.6)]
        inner = [(-50.6, -43.4, y0, y0 + 8.8), (-41.0, -38.4, y0 + 4.2, y0 + 9.6)]
        outer = [(-53.0, -44.0, y0 + 3.4, y0 + 10.4)]

        def holes(hs):
            return [(*sorted((sx * a, sx * c)), lo, hi) for a, c, lo, hi in hs]

        # the walls: stone (brick) below, plaster (plank) above
        for lo, hi, colour in ((y0, mid, lower[0]), (mid, y1, upper[0])):
            holed_wall(b, "x", z1 - t / 2.0, t, *sorted((sx * x0, sx * x1)), lo, hi, colour, holes=holes(front))
            box(b, sx * x0, sx * x1, lo, hi, z0, z0 + t, colour)
            holed_wall(b, "z", sx * (x0 + t / 2.0), t, z0 + t, z1 - t, lo, hi, colour, holes=inner)
            holed_wall(b, "z", sx * (x1 - t / 2.0), t, z0 + t, z1 - t, lo, hi, colour, holes=outer)
        # the frame on the face of it: posts, rails, braces
        for x in (60.2, 69.4, 80.6, 89.8):
            box(b, sx * (x - 0.5), sx * (x + 0.5), y0, y1, z1, z1 + 0.35, beam)
        for y in (mid, y1 - 0.9):
            box(b, sx * (x0 - 0.3), sx * (x1 + 0.3), y, y + 0.8, z1, z1 + 0.5, beam)
        for xa, xb in ((62.0, 68.6), (81.4, 88.0)):
            rod(b, (sx * xa, mid + 0.8, z1 + 0.16), (sx * xb, y1 - 0.9, z1 + 0.16), 0.55, beam)
        for z in (-61.0, -52.0, -42.0, -36.6):
            box(b, sx * (x0 - 0.35), sx * x0, y0, y1, z - 0.5, z + 0.5, beam)
        for y in (mid, y1 - 0.9):
            box(b, sx * (x0 - 0.5), sx * x0, y, y + 0.8, z0, z1, beam)
        # its windows: panes, sills, shutters
        for a, c, lo, hi in front[1:]:
            box(b, sx * a, sx * c, lo, hi, z1 - 0.9, z1 - 0.7, "#a8d8e8", material="glass", alpha=0.45)
            box(b, sx * (a - 0.4), sx * (c + 0.4), lo - 0.4, lo, z1, z1 + 0.7, STONE[2])
            box(b, sx * ((a + c) / 2.0 - 0.12), sx * ((a + c) / 2.0 + 0.12), lo, hi, z1 - 0.95, z1 - 0.65, beam)
        for a, c, lo, hi in inner[1:]:
            box(b, sx * (x0 + 0.7), sx * (x0 + 0.9), lo, hi, a, c, "#a8d8e8", material="glass", alpha=0.45)
        for a, c, lo, hi in outer:
            box(b, sx * (x1 - 0.9), sx * (x1 - 0.7), lo, hi, a, c, "#c8e8f0", material="glass", alpha=0.3)
            for z in (-50.0, -47.0):
                box(b, sx * (x1 - 1.0), sx * (x1 - 0.6), lo, hi, z - 0.15, z + 0.15, beam)
        # the floor, the thresholds; the stairs up inside, their hatch
        box(b, sx * (x0 + t), sx * (x1 - t), y0, y0 + 0.4, z0 + t, z1 - t, WOOD[0] if west else "#d8b070", studs=True)
        box(b, sx * 71.0, sx * 79.0, y0, y0 + 0.4, z1 - t, z1, STONE[1])
        box(b, sx * x0, sx * (x0 + t), y0, y0 + 0.4, -50.6, -43.4, STONE[1])
        hx0, hx1, hz0, hz1 = HATCH
        stair(b, "x", 64.0, 80.0, hz0 - 0.1, hz1, y0 + 0.4, FORT, WOOD, sx, rise=0.88, fill=y0 + 0.4, studs=True)
        outer_r = (*sorted((sx * (x0 - 0.8), sx * (x1 + 0.8))), z0, z1 + 0.8)
        for piece in carve(outer_r, [(*sorted((sx * hx0, sx * hx1)), hz0, hz1)]):
            slab(b, piece, FORT, 1.2, "#b85a34" if west else "#a8713c", studs=True)
        # a rail round the hatch, open where the stairs come up
        for za, zb in ((hz0 - 0.5, hz0), (hz1, hz1 + 0.5)):
            box(b, sx * (hx0 - 0.5), sx * hx1, FORT, FORT + 1.3, za, zb, beam)
        box(b, sx * (hx0 - 0.5), sx * hx0, FORT, FORT + 1.3, hz0, hz1, beam)
        # the roof's edge, open to the trestle, to the stair behind and to the run
        for xa, xb in ((x0 - 0.8, 72.6), (79.4, 83.6), (90.4, x1 + 0.8)):
            box(b, sx * xa, sx * xb, FORT, FORT + 1.5, z1, z1 + 0.8, beam)
        for za, zb in ((z0, -51.0), (-43.0, z1)):
            box(b, sx * (x0 - 0.8), sx * x0, FORT, FORT + 1.5, za, zb, beam)
        box(b, sx * x1, sx * (x1 + 0.8), FORT, FORT + 1.5, z0, z1, beam)
        for xa, xb in ((x0, 72.6), (79.4, x1)):
            box(b, sx * xa, sx * xb, FORT, FORT + 1.5, z0, z0 + 0.8, beam)
        box(b, sx * 72.6, sx * 79.4, FORT, FORT + 1.5, z1, z1 + 0.8, beam)
        # the lantern on the roof: louvres, a cap, a weathercock
        lx, lz = 82.5, -48.5
        for k, (w, ya, yb, c) in enumerate(((6.6, 0.0, 0.8, beam), (5.6, 0.8, 4.4, upper[1]), (7.2, 4.4, 5.0, beam),
                                            (5.2, 5.0, 5.8, "#b85a34"), (3.2, 5.8, 6.6, "#b85a34"))):
            box(b, sx * (lx - w / 2.0), sx * (lx + w / 2.0), FORT + ya, FORT + yb, lz - w / 2.0, lz + w / 2.0, c)
        for y in (1.4, 2.2, 3.0, 3.8):
            box(b, sx * (lx - 2.9), sx * (lx + 2.9), FORT + y, FORT + y + 0.3, lz - 2.9, lz + 2.9, beam)
        cyl(b, sx * lx, lz, FORT + 6.6, FORT + 9.4, 0.4, IRON, material="metal")
        b.rig("pk_vane", sx * lx, FORT + 9.4, lz, what="keg" if not west else "boot", seed=int(sx + 2))
        # its name along the front
        name = "THE WHEEL MILL" if west else "TEN THOUSAND KEGS"
        enamel(b, sx * 75.0, y1 + 3.6, z1 + 0.5, name, 2.3 if west else 2.0, "z+")
        # the way up behind it, from the terrace above onto the roof
        stair(b, "x", 62.6, 72.0, -68.0, -62.0, HIGH, FORT, STONE[1], sx, rise=0.9)
        box(b, sx * 72.0, sx * 79.4, HIGH, FORT, -68.0, -62.0, STONE[0], studs=True)
        box(b, sx * 79.0, sx * 79.4, FORT, FORT + 1.3, -68.0, -62.0, beam)
        box(b, sx * 72.0, sx * 79.0, FORT, FORT + 1.3, -68.0, -67.6, beam)
        _trestle(b, sx)
        _run(b, sx)
    _mill(isle)
    _cooperage(isle)
    _roofs(b)


def _roofs(b: ArenaArea) -> None:
    """Up on the halls.  On the mill, powder out to dry where the sun is, and
    somebody under a parasol with the afternoon off; on the cooperage a game
    of draughts, a keg to a man."""
    y = FORT
    # ---- the mill's
    for k, x in enumerate((-63.6, -70.4)):
        for dx in (-2.6, 2.6):
            box(b, x + dx - 0.25, x + dx + 0.25, y, y + 1.5, -39.4, -36.8, WOOD_DARK)
        box(b, x - 3.2, x + 3.2, y + 1.5, y + 1.8, -39.8, -36.4, WOOD[2])
        box(b, x - 2.9, x + 2.9, y + 1.8, y + 1.95, -39.5, -36.7, (SULPHUR[0], "#2a2830")[k], studs=True)
    for k, (x, z) in enumerate(((-64.0, -57.6), (-67.2, -57.6))):
        mattress(b, x - 1.1, x + 1.1, y, y + 0.9, z - 2.6, z + 2.6, ("#f4d8a0", "#cfe0f6")[k])
    b.rig("pk_sunbather", -64.0, y + 0.9, -57.6, seed=1)
    cyl(b, -65.6, -59.6, y, y + 8.0, 0.4, WHITE)
    for k, (w, h) in enumerate(((7.0, 0.0), (5.2, 0.5), (3.2, 1.0), (1.2, 1.5))):
        box(b, -65.6 - w / 2.0, -65.6 + w / 2.0, y + 7.0 + h, y + 7.5 + h, -59.6 - w / 2.0, -59.6 + w / 2.0,
            (CRIMSON, WHITE)[k % 2])
    words(b, -69.9, y + 0.75, -57.4, 3.6, 0.9, "x+", "BACK AT TWO", "#fdf6e4", "#a01c14")
    sacks(b, -61.0, -53.8, y, "z", 2)
    keg(b, -88.6, -58.8, y, 1.0, WOOD[1])
    keg(b, -87.4, -56.0, y, 1.0, WOOD[2])
    # ---- the cooperage's
    printed(b, 60.4, 68.8, y, y + 0.24, -61.0, -52.6, "#f2e0b8", "pk_draughts")
    for i, j, c in ((0, 1, 0), (2, 1, 0), (1, 2, 0), (4, 1, 0), (3, 4, 0), (0, 5, 0), (5, 2, 1), (7, 2, 1), (4, 5, 1), (6, 5, 1),
                    (7, 6, 1), (5, 6, 1)):
        x, z = 60.4 + 1.05 * (i + 0.5), -61.0 + 1.05 * (j + 0.5)
        cyl(b, x, z, y + 0.24, y + 1.0, 0.92, (CRIMSON, COBALT)[c])
        if (i, j) in ((3, 4), (4, 5)):                  # crowned: another on top of it
            cyl(b, x, z, y + 1.0, y + 1.76, 0.92, (CRIMSON, COBALT)[c])
            cyl(b, x, z, y + 1.76, y + 1.9, 0.6, GOLD, material="metal")
    for x in (62.8, 66.4):
        keg(b, x, -51.3, y, 0.6, WOOD[0])
    b.rig("pk_players", 64.6, y, -51.3, seed=1)
    kegwall(b, 60.4, 66.0, y, y + 1.9, -40.0, -36.0, 1)
    kegwall(b, 60.4, 63.2, y + 1.9, y + 3.8, -40.0, -36.0, 2)
    for k, (x, z) in enumerate(((69.0, -37.4), (71.0, -38.8), (88.6, -58.8), (87.4, -56.0))):
        keg(b, x, z, y, 1.0, WOOD[k % 3])


def _trestle(b: ArenaArea, sx: float) -> None:
    """From the hall's roof over the lane to the fort: planks on beams on
    crossed timbers, rails a powder cart runs on."""
    z0, z1 = -50.6, -43.4
    for k in range(6):
        box(b, sx * (48.0 + k * 1.87), sx * (48.0 + (k + 1) * 1.87 - 0.08), FORT - 0.5, FORT, z0, z1, WOOD[k % 3],
            studs=True)
    for z in (z0 + 0.6, z1 - 0.6):
        box(b, sx * 48.0, sx * 59.2, FORT - 1.4, FORT - 0.5, z - 0.5, z + 0.5, WOOD_DARK)
        box(b, sx * 48.0, sx * 59.2, FORT + 1.0, FORT + 1.35, z + (-0.8 if z < -47 else 0.5), z + (-0.5 if z < -47 else 0.8),
            WOOD_DARK)
        for x in (48.3, 53.6, 58.9):
            zz = z + (-0.65 if z < -47 else 0.65)
            box(b, sx * (x - 0.3), sx * (x + 0.3), FORT - 0.5, FORT + 1.0, zz - 0.3, zz + 0.3, WOOD_DARK)
    for z in (-51.6, -42.4):
        box(b, sx * 53.0, sx * 54.2, MID, FORT - 2.4, z - 0.6, z + 0.6, WOOD_DARK)
    box(b, sx * 52.8, sx * 54.4, FORT - 2.4, FORT - 1.4, -52.2, -41.8, WOOD_DARK)
    rod(b, (sx * 53.6, MID + 5.0, -51.6), (sx * 53.6, FORT - 2.6, -47.0), 0.6, WOOD_DARK)
    rod(b, (sx * 53.6, MID + 5.0, -42.4), (sx * 53.6, FORT - 2.6, -47.0), 0.6, WOOD_DARK)


def _run(b: ArenaArea, sx: float) -> None:
    """Down off the roof to the wharf: a stepped chute on trestles, wide
    enough to run.  In the west the mill's wash goes down it, in the east
    kegs do, all day long."""
    west = sx < 0
    boards = ("#7ab8d8", "#6cacd0") if west else (WOOD[0], WOOD[2])
    kerb = COBALT if west else "#8c4a22"
    box(b, sx * 83.6, sx * 90.4, FORT - 0.9, FORT, -35.2, -29.0, boards[0], studs=True)
    gangway(b, "x", 90.4, 101.0, -35.0, -29.0, FORT, 18.8, boards, sx, kerb=kerb)
    box(b, sx * 101.0, sx * 107.0, 17.9, 18.8, -35.0, -29.0, boards[1], studs=True)
    gangway(b, "z", -29.0, 8.0, 101.0, 107.0, 18.8, QUAY + 0.8, boards, sx, kerb=kerb)
    # the corners' kerbs, the trestles under it all
    box(b, sx * 83.1, sx * 83.6, FORT - 1.1, FORT + 0.6, -35.2, -28.5, kerb)
    box(b, sx * 83.6, sx * 90.4, FORT - 1.1, FORT + 0.6, -29.0, -28.5, kerb)
    box(b, sx * 107.0, sx * 107.5, 17.7, 19.4, -35.5, -29.0, kerb)
    box(b, sx * 101.0, sx * 107.0, 17.7, 19.4, -35.5, -35.0, kerb)
    for x, z, top, base in ((84.4, -29.8, FORT - 0.9, MID), (89.4, -29.8, FORT - 0.9, MID), (97.6, -29.8, 19.8, MID),
                            (101.6, -34.4, 17.9, QUAY), (106.4, -34.4, 17.9, QUAY), (101.6, -29.6, 17.9, QUAY),
                            (106.4, -29.6, 17.9, QUAY)):
        box(b, sx * (x - 0.5), sx * (x + 0.5), base, top, z - 0.5, z + 0.5, WOOD_DARK)
    for z in (-20.0, -9.0):
        top = 18.8 - (18.8 - QUAY - 0.8) * (z + 29.0) / 37.0 - 1.9
        for x in (101.6, 106.4):
            box(b, sx * (x - 0.5), sx * (x + 0.5), QUAY, top, z - 0.5, z + 0.5, WOOD_DARK)
        box(b, sx * 101.0, sx * 107.0, top, top + 0.7, z - 0.6, z + 0.6, WOOD_DARK)
    # what stops a keg at the bottom of it
    mattress(b, sx * 101.0, sx * 107.0, QUAY, QUAY + 1.3, 10.2, 11.6)
    path = [(87.0, FORT, -32.0), (90.4, FORT, -32.0), (101.0, 18.8, -32.0), (104.0, 18.8, -32.0), (104.0, 18.8, -29.0),
            (104.0, QUAY + 0.8, 8.0), (104.0, QUAY, 9.4)]
    b.rig("pk_wash" if west else "pk_kegrun", sx * 104.0, 10.0, -14.0, run_path=way(b, [(sx * x, y, z) for x, y, z in path]),
          side=sx)


def _mill(isle: Isle) -> None:
    """Inside the Wheel Mill: three trip hammers off the wheel's own shaft,
    the edge runner going round its bed, sacks, slippers by the door; the
    front yard with the powder out to dry."""
    b = isle.b
    y = MID + 0.4
    # the shaft in from the wheel, along the wall to the hammers
    lying(b, "x", -88.0, WHEEL[1] + 0.4, -41.0, 6.0, 1.3, WOOD_DARK)
    b.rig("pk_hammers", -65.4, y, -40.4, seed=1)
    box(b, -69.4, -61.6, y, y + 0.9, -42.6, -38.0, STONE_DARK)
    for k in range(3):
        x = -68.2 + k * 2.8
        box(b, x - 0.9, x + 0.9, y + 0.9, y + 2.0, -41.6, -39.6, IRON, material="metal")
    box(b, -69.4, -61.6, y + 5.6, y + 6.3, -38.6, -37.7, WOOD_DARK)
    for x in (-69.0, -62.0):
        box(b, x - 0.4, x + 0.4, y, y + 5.6, -38.5, -37.7, WOOD_DARK)
    # the edge runner's bed
    cx, cz = -82.5, -48.5
    cyl(b, cx, cz, y, y + 1.0, 10.4, STONE[0])
    cyl(b, cx, cz, y + 1.0, y + 1.3, 9.4, "#34303a", collide=False)
    cyl(b, cx, cz, y + 1.0, FORT - 1.2, 1.2, WOOD_DARK)
    b.rig("pk_runner", cx, y + 1.3, cz)
    sacks(b, -85.6, -38.9, y, "x", 2)
    sacks(b, -87.4, -56.8, y, "z", 2)
    # ... and overhead what they are all driven by: gears up the wall from
    # the wheel's shaft, a line shaft under the beams, belts off it
    for x in (-84.4, -73.0, -63.6):
        box(b, x - 0.3, x + 0.3, 20.0, FORT - 1.2, -43.0, -42.2, IRON, material="metal")
    b.rig("pk_lineshaft", -75.0, 20.6, -42.6)
    # the mill cat, asleep on the sacks, slippers on
    b.rig("pk_cat", -85.6, y + 2.2, -38.9, seed=1)
    # the rules
    words(b, -88.5, y + 7.6, -57.4, 5.4, 4.0, "x+", "RULES 1 TO 9 NO SPARKS RULE 10 RUN", "#fdf6e4", "#a01c14")
    plaque(b, -84.4, y + 7.0, -60.5, 4.6, 4.6, "z+", "pk_boom", "#1d3a2c")
    words(b, -84.4, y + 3.4, -60.5, 4.8, 2.0, "z+", "THIS IS WHAT WE DO NOT WANT", "#1d3a2c", "#fff6dc")
    words(b, -61.5, y + 7.2, -53.6, 3.6, 2.6, "x-", "WANTED STEADY HANDS", "#f2e6cc", "#3a1a14")
    for k, (x, z) in enumerate(((-81.4, -39.2), (-70.6, -52.8), (-62.9, -53.0))):
        keg(b, x, z, y, 1.0, BLACK if k == 0 else WOOD[k], GOLD)
    # slippers, a pair to a hook, by both doors
    for x, z, face in ((-69.6, -37.5, "z-"), (-80.4, -37.5, "z-")):
        plaque(b, x, y + 4.6, z, 2.2, 2.2, face, "pk_slippers", "#f2e6cc")
    words(b, -75.0, y + 10.5, -37.5, 7.0, 2.3, "z-", "SLIPPERS ON THANK YOU", COBALT, WHITE)
    words(b, -75.0, MID + 10.7, -36.0, 7.0, 2.3, "z+", "SLIPPERS MUST BE WORN", WHITE, "#a01c14", t=0.2)
    for z in (-52.0, -44.0):
        box(b, -75.6, -74.4, FORT - 1.6, FORT - 1.2, z - 0.6, z + 0.6, IRON, material="metal", collide=False)
        box(b, -75.4, -74.6, FORT - 2.9, FORT - 1.6, z - 0.4, z + 0.4, "#ffd27a", material="neon", collide=False)
    # out in front: powder drying on its racks, sacks
    for k, (x, z) in enumerate(((-93.6, -26.4), (-76.0, -25.4))):
        for dx in (-2.8, 2.8):
            box(b, x + dx - 0.25, x + dx + 0.25, MID, MID + 1.6, z - 1.4, z + 1.4, WOOD_DARK)
        box(b, x - 3.4, x + 3.4, MID + 1.6, MID + 1.9, z - 1.8, z + 1.8, WOOD[2])
        box(b, x - 3.1, x + 3.1, MID + 1.9, MID + 2.05, z - 1.5, z + 1.5, ("#2a2830", SULPHUR[0])[k], studs=True)
    sacks(b, -57.0, -25.0, MID, "x", 3)
    for k, (x, z) in enumerate(((-52.2, -24.2), (-49.6, -31.9), (-96.8, -31.4))):
        keg(b, x, z, MID, 1.0, WOOD[k])
    words(b, -65.2, MID + 2.2, -36.0, 3.6, 2.4, "z+", "SSSHHH POWDER ASLEEP", "#f2e6cc", "#3a2a1a")


def _cooperage(isle: Isle) -> None:
    """Inside the cooperage: a cask being trussed over its fire, the
    coopers at their blocks, kegs up every wall; kegs in stepped stacks all
    over the front yard, one of them pepper."""
    b = isle.b
    y = MID + 0.4
    cx, cz = 82.5, -48.5
    cyl(b, cx, cz, y, y + 0.5, 9.0, STONE_DARK)
    cyl(b, cx, cz, y + 0.5, y + 0.8, 3.0, "#ff8a2a", material="neon", collide=False)
    box(b, cx - 2.6, cx + 2.6, y + 0.5, y + 7.4, cz - 2.6, cz + 2.6, WOOD[0], alpha=0.0)
    b.rig("pk_cask", cx, y + 0.5, cz)
    box(b, 61.6, 69.4, y, y + 0.9, -42.6, -38.0, STONE_DARK)
    for k in range(3):
        x = 62.8 + k * 2.8
        cyl(b, x, -40.4, y + 0.9, y + 2.3, 1.7, WOOD_DARK)
    b.rig("pk_coopers", 65.4, y, -40.4, seed=2)
    box(b, 61.6, 69.4, y + 5.6, y + 6.3, -38.6, -37.7, WOOD_DARK)
    for x in (69.0, 62.0):
        box(b, x - 0.4, x + 0.4, y, y + 5.6, -38.5, -37.7, WOOD_DARK)
    kegwall(b, 80.4, 88.4, y, y + 5.4, -40.8, -37.6, 1)
    kegwall(b, 84.6, 88.4, y, y + 5.4, -60.4, -55.0, 2)
    for k, (x, z) in enumerate(((70.6, -52.8), (62.9, -53.0))):
        keg(b, x, z, y, 1.0, WOOD[k])
    words(b, 88.5, y + 7.6, -57.4, 5.4, 4.0, "x-", "DAYS SINCE LAST SPLINTER 0", "#fdf6e4", "#a01c14")
    plaque(b, 84.4, y + 9.0, -60.5, 4.0, 4.0, "z+", "pk_nosmoking", WHITE)
    words(b, 61.5, y + 7.2, -53.6, 3.6, 2.6, "x+", "WANTED ROUND THINGS", "#f2e6cc", "#3a1a14")
    words(b, 75.0, y + 10.5, -37.5, 7.0, 2.3, "z-", "IF IT ROLLS LET IT", "#8c4a22", WHITE)
    words(b, 75.0, MID + 10.7, -36.0, 7.0, 2.3, "z+", "ONE OF THEM IS PEPPER", WHITE, "#a01c14", t=0.2)
    for z in (-52.0, -44.0):
        box(b, 74.4, 75.6, FORT - 1.6, FORT - 1.2, z - 0.6, z + 0.6, IRON, material="metal", collide=False)
        box(b, 74.6, 75.4, FORT - 2.9, FORT - 1.6, z - 0.4, z + 0.4, "#ffd27a", material="neon", collide=False)
    # stacks in the front yard, a stride a step
    kegwall(b, 90.6, 98.6, MID, MID + 1.9, -29.8, -23.0, 0)
    kegwall(b, 93.0, 98.6, MID + 1.9, MID + 3.8, -28.4, -23.6, 1)
    kegwall(b, 95.4, 98.6, MID + 3.8, MID + 5.7, -27.0, -24.2, 2)
    kegwall(b, 72.6, 79.4, MID, MID + 1.9, -28.0, -23.0, 2)
    kegwall(b, 74.4, 79.0, MID + 1.9, MID + 3.8, -26.6, -23.4, 0)
    kegwall(b, 54.0, 60.0, MID, MID + 1.9, -27.6, -23.2, 1)
    for k, (x, z) in enumerate(((52.0, -24.4), (49.6, -31.9), (70.6, -24.2))):
        keg(b, x, z, MID, 1.0, WOOD[k])
    # the one that is pepper
    keg(b, 80.8, -24.6, MID, 1.0, CRIMSON, GOLD)
    plaque(b, 80.8, MID + 1.7, -23.4, 1.9, 1.3, "z+", sign_decal("PEPPER", "#fdf6e4", "#b01a1a", 1.45), "#fdf6e4", t=0.12)
    b.rig("pk_pepper", 80.8, MID + 3.2, -24.6)


# ==================================================== the wheel and the tun
def _wheels(isle: Isle) -> None:
    """The two great rounds the ships see first: in the west the
    waterwheel, twenty-four units high, under the end of its aqueduct; in
    the east the Great Tun on its rollers.  Both turn, so both are drawn by
    rigs; what a body meets is a stack of boxes the shape of them."""
    b = isle.b
    wx, wy, wz = WHEEL
    for sx in SIDES:
        west = sx < 0
        for y0, y1, half in ((wy - 12.0, wy - 9.0, 6.4), (wy - 9.0, wy - 5.0, 9.6), (wy - 5.0, wy + 5.0, 11.6),
                             (wy + 5.0, wy + 9.0, 9.6), (wy + 9.0, wy + 12.0, 6.4)):
            box(b, sx * 92.6, sx * 98.4, y0, y1, wz - half, wz + half, WOOD_DARK, alpha=0.0)
        # its bearings, in the hall's wall and on a pier in the water
        box(b, sx * 98.8, sx * 101.0, SEABED, wy - 1.4, wz - 2.0, wz + 2.0, STONE[0], studs=True)
        box(b, sx * 98.8, sx * 101.0, wy - 1.4, wy + 0.2, wz - 1.4, wz + 1.4, IRON, material="metal")
        box(b, sx * 90.0, sx * 91.6, wy - 2.4, wy - 1.0, wz - 1.4, wz + 1.4, STONE_DARK)
        b.rig("pk_wheel" if west else "pk_tun", sx * wx, wy, wz, side=sx, r=12.0)
        # what comes down to it from the cliffs: water, or kegs
        trough = STONE if west else WOOD
        for k in range(11):
            za, zb = -104.0 + k * 5.0, -99.0 + k * 5.0
            box(b, sx * 93.5, sx * 97.5, 25.0, 25.8, za, min(zb, -50.0), trough[k % 3], studs=True)
            for xa, xb in ((93.0, 93.6), (97.4, 98.0)):
                box(b, sx * xa, sx * xb, 24.8, 27.2, za, min(zb, -50.0), trough[(k + 1) % 3])
        for z in (-98.0, -87.0, -76.0, -65.0):
            box(b, sx * 93.4, sx * 97.6, HIGH, 24.0, z - 1.2, z + 1.2, STONE[1] if west else WOOD_DARK, studs=west)
            box(b, sx * 92.8, sx * 98.2, 24.0, 25.0, z - 1.8, z + 1.8, STONE[0] if west else WOOD_DARK)
        for x in (93.8, 97.2):
            rod(b, (sx * x, 17.0, -62.6), (sx * x, 24.9, -54.0), 0.8, WOOD_DARK)
        b.rig("pk_flume" if west else "pk_kegrail", sx * 95.5, 25.8, -77.0, side=sx,
              run_path=way(b, [(sx * 95.5, 25.8, -103.0), (sx * 95.5, 25.8, -50.0)]))
        # a rail along the pit's edges
        for x in (91.0, 94.0, 97.0):
            box(b, sx * (x - 0.2), sx * (x + 0.2), MID, MID + 1.6, -34.9, -34.5, IRON, material="metal")
        box(b, sx * 90.2, sx * 99.8, MID + 1.6, MID + 1.9, -34.95, -34.45, IRON, material="metal")
        for x in (90.4, 94.6, 98.8):
            box(b, sx * (x - 0.2), sx * (x + 0.2), HIGH, HIGH + 1.6, -62.5, -62.1, IRON, material="metal")
        box(b, sx * 90.2, sx * 99.8, HIGH + 1.6, HIGH + 1.9, -62.55, -62.05, IRON, material="metal")


# ===================================================== the terraces in the north
def _kilns(isle: Isle) -> None:
    """The charcoal kilns: three beehives of black brick, one of them out
    and swept, so there is a way in; cordwood in ricks, charcoal in heaps."""
    b = isle.b
    y = HIGH
    coal = ("#4a424c", "#403842", "#544c56")

    def hive(cx: float, cz: float, r: float, h: float, lit: bool) -> None:
        for k, (f, a, c) in enumerate(((1.0, 0.0, 0.36), (0.88, 0.36, 0.62), (0.68, 0.62, 0.82), (0.42, 0.82, 1.0))):
            w = r * f
            box(b, cx - w, cx + w, y + h * a, y + h * c, cz - w, cz + w, coal[k % 3], studs=True)
            box(b, cx - w - 0.2, cx + w + 0.2, y + h * c - 0.5, y + h * c - 0.1, cz - w - 0.2, cz + w + 0.2, "#6a4a40")
        # its mouth, bricked up but for the glow
        box(b, cx - 2.2, cx + 2.2, y, y + h * 0.36 - 0.5, cz + r, cz + r + 0.7, "#6a4a40", studs=True)
        box(b, cx - 1.3, cx + 1.3, y + 0.5, y + h * 0.36 - 1.2, cz + r + 0.7, cz + r + 0.8,
            "#ff7a1e" if lit else "#241e26", material="neon" if lit else "", collide=False)
        cyl(b, cx, cz, y + h, y + h + 0.8, r * 0.5, "#6a4a40")
        cyl(b, cx, cz, y + h + 0.8, y + h + 0.95, r * 0.34, "#ff9a3a" if lit else "#241e26",
            material="neon" if lit else "", collide=False)
        b.rig("pk_smoke", cx, y + h + 1.0, cz, seed=int(cx) % 17, big=1 if lit else 0, dark=1)

    hive(-60.0, -86.0, 6.6, 10.0, True)
    hive(-46.4, -87.0, 4.6, 8.0, True)
    # the one that is out: walls two thick, a door, the roof stepping in
    x0, x1, z0, z1 = -90.0, -74.0, -97.0, -82.0
    for lo, hi, inset, colour in ((0.0, 4.4, 0.0, coal[0]), (4.4, 8.6, 0.0, coal[1])):
        holed_wall(b, "x", z1 - 1.0, 2.0, x0, x1, y + lo, y + hi, colour, holes=[(-85.2, -78.8, y, y + 8.0)], studs=True)
        box(b, x0, x1, y + lo, y + hi, z0, z0 + 2.0, colour, studs=True)
        holed_wall(b, "z", x1 - 1.0, 2.0, z0 + 2.0, z1 - 2.0, y + lo, y + hi, colour, holes=[(-92.6, -86.4, y, y + 8.0)],
                   studs=True)
        box(b, x0, x0 + 2.0, y + lo, y + hi, z0 + 2.0, z1 - 2.0, colour, studs=True)
    for k, inset in enumerate((0.0, 1.8, 3.8, 5.6)):
        box(b, x0 + inset, x1 - inset, y + 8.6 + k * 1.5, y + 8.6 + (k + 1) * 1.5, z0 + inset, z1 - inset, coal[k % 3],
            studs=True)
    for lo in (4.0, 8.2):
        for za, zb, xa, xb in ((z1, z1 + 0.25, x0 - 0.2, -85.4), (z1, z1 + 0.25, -78.6, x1 + 0.2)):
            box(b, xa, xb, y + lo, y + lo + 0.5, za, zb, "#6a4a40")
    cyl(b, -82.0, -89.5, y + 14.6, y + 15.4, 2.6, "#6a4a40")
    box(b, x0 + 2.0, x1 - 2.0, y, y + 0.2, z0 + 2.0, z1 - 2.0, "#2c2630", studs=True)
    _parlour(b, x0 + 2.0, x1 - 2.0, z0 + 2.0, z1 - 2.0, y + 0.2)
    words(b, -82.0, y + 9.9, z1, 6.8, 2.3, "z+", "COLLIERS TEA ROOM KNOCK SOFTLY", "#f2e6cc", "#3a1a14", t=0.3)
    # cordwood in ricks, charcoal, a barrow
    for x, z, n in ((-69.6, -98.0, 3), (-46.0, -74.4, 2), (-98.8, -73.0, 3)):
        for k in range(n):
            printed(b, x - 3.0, x + 3.0, y + k * 1.7, y + (k + 1) * 1.7, z - 1.6, z + 1.6, ("#a8764a", "#9a6a42")[k % 2],
                    "pk_logs")
    for x, z in ((-71.6, -90.2), (-98.6, -80.6)):
        box(b, x - 2.0, x + 2.0, y, y + 1.0, z - 1.8, z + 1.8, "#262029", studs=True)
        box(b, x - 1.1, x + 1.1, y + 1.0, y + 1.9, z - 1.0, z + 1.0, "#322a36", studs=True)
    b.rig("pk_colliers", -66.0, y, -80.0, seed=4)
    b.rig("pk_ash", -66.0, y + 6.0, -86.0, r=22.0)


def _parlour(b: ArenaArea, x0: float, x1: float, z0: float, z1: float, y: float) -> None:
    """Inside the kiln that is out: the charcoal burners' tea room.  White-
    washed as high as anybody can reach, a stove, a dresser, an armchair with
    somebody asleep in it."""
    wash = "#f2e4cc"
    for xa, xb, za, zb in ((x0, x1, z0, z0 + 0.14), (x0, x0 + 0.14, z0 + 0.14, z1), (x0 + 0.14, -85.4, z1 - 0.14, z1),
                           (-78.6, x1, z1 - 0.14, z1), (x1 - 0.14, x1, z0 + 0.14, -92.8), (x1 - 0.14, x1, -86.2, z1 - 0.14)):
        box(b, xa, xb, y, y + 5.8, za, zb, wash, collide=False)
        box(b, xa, xb, y + 5.8, y + 6.1, za, zb, CRIMSON, collide=False)
    printed(b, -84.4, -78.4, y, y + 0.12, -92.4, -86.4, "#d8443a", "pk_quilt", collide=False)
    # the stove, its pipe, the kettle that is always on
    cyl(b, -86.4, -93.4, y, y + 0.5, 2.6, IRON, material="metal")
    cyl(b, -86.4, -93.4, y + 0.5, y + 3.2, 2.2, "#2c2c36", material="metal")
    box(b, -86.9, -85.9, y + 1.1, y + 2.1, -92.5, -92.2, "#ff8a2a", material="neon", collide=False)
    cyl(b, -86.4, -93.4, y + 3.2, y + 3.5, 2.6, IRON, material="metal")
    cyl(b, -87.0, -94.1, y + 3.5, HIGH + 8.6, 0.7, IRON, material="metal")
    b.rig("pk_kettle", -86.2, y + 3.5, -93.2)
    # the armchair: two mattresses and a sack
    mattress(b, -87.8, -85.0, y, y + 1.2, -89.6, -86.8, "#f4d8a0")
    mattress(b, -87.86, -87.1, y + 1.2, y + 3.8, -89.6, -86.8, "#f4d8a0")
    for z in (-89.9, -86.9):
        box(b, -87.8, -85.0, y, y + 1.9, z, z + 0.4, WOOD[0])
    b.rig("pk_dozer", -86.1, y, -88.2, math.pi / 2.0, seed=1)
    # the dresser, its plates and mugs; what goes in the tea
    box(b, -83.4, -77.6, y, y + 2.6, z0 + 0.14, z0 + 1.5, WOOD[0])
    box(b, -83.6, -77.4, y + 2.6, y + 2.9, z0 + 0.14, z0 + 1.7, WOOD[2])
    for yy in (4.2, 5.6):
        box(b, -83.2, -77.8, y + yy, y + yy + 0.2, z0 + 0.14, z0 + 0.9, WOOD[2])
    for k in range(6):
        x = -82.8 + k * 0.92
        box(b, x - 0.3, x + 0.3, y + 4.4, y + 5.1, z0 + 0.3, z0 + 0.44, ("#3a78d0", "#fdf6e4", "#d8443a")[k % 3], collide=False)
        box(b, x - 0.2, x + 0.2, y + 2.9, y + 3.35, z0 + 0.8, z0 + 1.2, ("#eda43a", "#3aa858", "#fdf6e4")[k % 3], collide=False)
    words(b, -80.5, y + 7.0, z0, 5.0, 1.2, "z+", "ONE LUMP OR TWO", "#1d3a2c", "#fff6dc")
    for k, (dx, dz) in enumerate(((0.0, 0.0), (0.5, 0.2), (0.2, -0.3))):
        box(b, -79.0 + dx - 0.2, -79.0 + dx + 0.2, y + 2.9, y + 3.2 + k * 0.1, z0 + 0.5 + dz * 0.5, z0 + 0.9 + dz * 0.5, "#1e1a22",
            collide=False)
    # lanterns off the roof, and bunting from wall to wall
    for x, z in ((-79.0, -91.0), (-84.6, -85.6)):
        box(b, x - 0.08, x + 0.08, y + 7.2, HIGH + 8.6, z - 0.08, z + 0.08, IRON, collide=False)
        box(b, x - 0.45, x + 0.45, y + 5.9, y + 7.2, z - 0.45, z + 0.45, "#ffc24a", material="neon", collide=False)
    box(b, x0, x1, y + 7.74, y + 7.84, -89.55, -89.45, ROPE, collide=False)
    for k in range(11):
        x = x0 + 0.8 + k * 1.04
        box(b, x - 0.3, x + 0.3, y + 6.9 + 0.2 * (k % 2), y + 7.76, -89.54, -89.46, CORDS[k % 5], collide=False)


def _fusehouse(isle: Isle) -> None:
    """The Fuse House: a long white house where the cord is spun, dipped in
    coloured wax and wound; spools of it outside as big as cottages."""
    b = isle.b
    y = HIGH
    x0, x1, z0, z1 = 74.0, 90.0, -97.0, -82.0
    h = 8.6
    holed_wall(b, "x", z1 - 0.6, 1.2, x0, x1, y, y + h, WHITE, holes=[(78.8, 85.2, y, y + 8.0)])
    box(b, x0, x1, y, y + h, z0, z0 + 1.2, WHITE)
    holed_wall(b, "z", x0 + 0.6, 1.2, z0 + 1.2, z1 - 1.2, y, y + h, WHITE, holes=[(-92.6, -86.4, y, y + 8.0)])
    holed_wall(b, "z", x1 - 0.6, 1.2, z0 + 1.2, z1 - 1.2, y, y + h, WHITE, holes=[(-93.0, -86.0, y + 3.0, y + 7.0)])
    box(b, x1 - 0.7, x1 - 0.5, y + 3.0, y + 7.0, -93.0, -86.0, "#a8d8e8", material="glass", alpha=0.45)
    slab(b, (x0 - 0.8, x1 + 0.8, z0 - 0.4, z1 + 0.8), y + h + 0.6, 0.6, COBALT, studs=True)
    for k, inset in enumerate((1.4, 3.6, 5.8)):
        box(b, x0 - 0.8, x1 + 0.8, y + h + 0.6 + k * 1.4, y + h + 0.6 + (k + 1) * 1.4, z0 + inset, z1 - inset + 0.4,
            ("#3a6ee0", "#2f60d4", "#3a6ee0")[k], studs=True)
    # posts at its corners with cord wound round them, a cobalt foot
    for x, za, zb in ((x0, z1 - 0.3, z1 + 0.3), (x1, z1 - 0.3, z1 + 0.3), (x0, z0 - 0.1, z0 + 0.5)):
        box(b, x - 0.3, x + 0.3, y, y + h, za, zb, "#f0b43a")
        for k in range(5):
            box(b, x - 0.42, x + 0.42, y + 1.2 + k * 1.5, y + 1.7 + k * 1.5, za - 0.12, zb + 0.12, CORDS[k])
    for r in ((x0 + 0.3, 78.8, z1, z1 + 0.2), (85.2, x1 - 0.3, z1, z1 + 0.2), (x0 - 0.2, x0, z0 + 0.5, -92.6), (x0 - 0.2, x0, -86.4, z1 - 0.3)):
        box(b, r[0], r[1], y, y + 1.4, r[2], r[3], COBALT)
    for za, zb in ((-92.9, -92.6), (-86.4, -86.1)):
        box(b, x0 - 0.25, x0, y, y + 8.0, za, zb, "#f0b43a")
    box(b, x0 - 0.25, x0, y + 8.0, y + 8.3, -92.9, -86.1, "#f0b43a")
    for k in range(5):                     # its colours run down the front
        x = 86.4 + k * 0.7
        box(b, x - 0.25, x + 0.25, y + 1.0 + (k * 7 % 5) * 0.8, y + h, z1, z1 + 0.12, CORDS[k], collide=False)
    enamel(b, 82.0, y + h + 0.9, z1 + 0.8, "THE FUSE HOUSE", 1.25, "z+", depth=0.24)
    # inside: the vats, the spinning wheel's bench, bobbins on the wall
    box(b, x0 + 1.2, x1 - 1.2, y, y + 0.2, z0 + 1.2, z1 - 1.2, "#e8d8b8", studs=True)
    for k, (x, z) in enumerate(((77.6, -94.0), (82.0, -94.4), (86.4, -94.0))):
        cyl(b, x, z, y + 0.2, y + 2.8, 3.4, STONE_DARK)
        cyl(b, x, z, y + 2.8, y + 2.95, 2.9, CORDS[k], material="neon", collide=False)
        b.rig("pk_vat", x, y + 2.95, z, colour=CORDS[k], seed=k)
    # bobbins up the back wall, a colour to a place; hanks of cord hung up
    # to dry under the roof
    for j in range(3):
        yy = y + 3.6 + j * 1.5
        box(b, 76.0, 88.0, yy - 0.2, yy, z0 + 1.2, z0 + 2.1, WOOD[j])
        for i in range(9):
            if (i * 7 + j * 5) % 11 == 3:
                continue
            x = 76.9 + i * 1.28
            box(b, x - 0.36, x + 0.36, yy, yy + 0.95, z0 + 1.35, z0 + 2.0, CORDS[(i * 2 + j) % 5], collide=False)
            box(b, x - 0.44, x + 0.44, yy + 0.95, yy + 1.1, z0 + 1.28, z0 + 2.07, WOOD[2], collide=False)
    for i in range(7):
        x = 77.4 + i * 1.5
        zz = -89.4 if i % 2 else -88.6
        rod(b, (x, y + h, zz - 1.1), (x, y + 6.2 + (i % 3) * 0.4, zz - 0.3), 0.22, CORDS[i % 5])
        rod(b, (x, y + h, zz + 1.1), (x, y + 6.2 + (i % 3) * 0.4, zz + 0.3), 0.22, CORDS[i % 5])
        rod(b, (x, y + 6.25 + (i % 3) * 0.4, zz - 0.36), (x, y + 6.25 + (i % 3) * 0.4, zz + 0.36), 0.22, CORDS[i % 5])
    words(b, 88.8, y + 1.9, -87.2, 3.0, 1.0, "x-", "WIND GENTLY", "#fdf6e4", "#2458d0")
    box(b, 85.6, 88.4, y + 0.2, y + 2.4, -90.6, -83.8, WOOD[1])
    b.rig("pk_spinner", 84.0, y + 0.2, -87.2, seed=3)
    for k in range(5):
        cyl(b, 87.0, -90.0 + k * 1.4, y + 2.4, y + 3.6, 1.0, CORDS[k])
    # the spools: drum and flanges, wound in cord
    for cx, cz, r, hh, c in ((60.0, -86.0, 6.6, 10.0, CORDS[0]), (46.4, -87.0, 4.6, 8.0, CORDS[2])):
        cyl(b, cx, cz, y, y + 1.1, r * 2.2, WOOD[1])
        part = cyl(b, cx, cz, y + 1.1, y + hh - 1.1, r * 1.75, c, decal="pk_cord")
        part["dw"] = 1
        cyl(b, cx, cz, y + hh - 1.1, y + hh, r * 2.2, WOOD[2])
        cyl(b, cx, cz, y + hh, y + hh + 0.5, r * 0.5, WOOD_DARK)
    for x, z, k in ((69.6, -98.0, 1), (46.0, -74.4, 3), (98.8, -73.0, 0), (98.6, -80.6, 4), (71.6, -80.0, 2)):
        cyl(b, x, z, y, y + 0.5, 4.4, WOOD[1])
        part = cyl(b, x, z, y + 0.5, y + 2.7, 3.6, CORDS[k], decal="pk_cord")
        part["dw"] = 1
        cyl(b, x, z, y + 2.7, y + 3.2, 4.4, WOOD[2])
    b.rig("pk_cordwalk", 66.0, y, -78.0, seed=2, q=[92.0, y, -78.0])
    b.rig("pk_flies", 66.0, y + 5.0, -86.0, r=20.0)


def _basin(isle: Isle) -> None:
    """The Brimstone Basin: terraces of yellow crust with pools let into
    them, a hot fall down the cliff at the back, half steps up the middle for
    the fuse and everybody else, and the ways up out of it at the sides."""
    b = isle.b
    rng = isle.rng
    # the middle walk: a half step at every riser
    last = None
    z = -100.6
    while z < -56.4:
        y = floor(b, 0.0, z)
        if last is not None and last - y > 0.9:
            box(b, -5.0, 5.0, y, (last + y) / 2.0, z - 0.6, z + 1.2, "#fdf2a0", studs=True)
        last = y
        z += 0.6
    # the pools
    acid = ("#3fe0c8", "#9af03a", "#ff9a2a", "#46c8f0")
    taken: List[Rect] = [(-6.0, 6.0, -102.0, -55.0), (32.0, 50.0, -101.0, -94.0), (39.0, 50.0, -63.0, -55.0)]
    for k, ((x0, x1, z0, z1), y) in enumerate(POOLS):
        taken.append((x0, x1, z0, z1))
        xa, xb, za, zb = x0 + 0.5, x1 - 0.5, z0 + 0.5, z1 - 0.5
        for sx in SIDES:
            c = acid[(k + (1 if sx > 0 else 0)) % 4]
            for rr in ((xa, xb, za, za + 0.8), (xa, xb, zb - 0.8, zb), (xa, xa + 0.8, za + 0.8, zb - 0.8),
                       (xb - 0.8, xb, za + 0.8, zb - 0.8)):
                box(b, sx * rr[0], sx * rr[1], y, y + 0.7, rr[2], rr[3], ("#fff8c8", "#fdf2a0")[k % 2], studs=True)
            box(b, sx * (xa + 0.8), sx * (xb - 0.8), y, y + 0.36, za + 0.8, zb - 0.8, c, material="neon", alpha=0.86)
            b.rig("pk_bubbles", sx * (xa + xb) / 2.0, y + 0.4, (za + zb) / 2.0, w=(xb - xa) - 2.4, d=(zb - za) - 2.4,
                  colour=c, seed=k * 3 + int(sx))
            if k % 2 == 0:
                b.rig("pk_steam", sx * (xa + 2.0), y + 0.4, za + 1.6, seed=k + int(sx * 2))
    # crystals of it, in clumps
    for k in range(13):
        for _try in range(20):
            x, z = rng.uniform(7.0, 39.0), rng.uniform(-99.0, -58.0)
            if any(t[0] - 1.6 < x < t[1] + 1.6 and t[2] - 1.6 < z < t[3] + 1.6 for t in taken):
                continue
            taken.append((x - 1.2, x + 1.2, z - 1.2, z + 1.2))
            y = land(x, z)[0][1]
            if any(abs(land(x + dx, z + dz)[0][1] - y) > 0.01 for dx in (-1.3, 1.3) for dz in (-1.3, 1.3)):
                continue
            for sx in SIDES:
                for dx, dz, w, h in ((0.0, 0.0, 1.1, rng.uniform(2.2, 4.4)), (0.9, 0.4, 0.8, rng.uniform(1.0, 2.2)),
                                     (-0.5, 0.8, 0.7, rng.uniform(0.8, 1.8))):
                    box(b, sx * (x + dx) - w / 2.0, sx * (x + dx) + w / 2.0, y, y + h, z + dz - w / 2.0, z + dz + w / 2.0,
                        SULPHUR[k % 3] if k % 3 else ORANGE[0])
            break
    # out of it at the sides: up to the kilns and the fuse house, up to the lane
    for sx in SIDES:
        stair(b, "x", 34.0, 41.0, -101.0, -95.0, 11.6, HIGH, "#fdf2a0", sx, rise=0.9)
        stair(b, "x", 41.0, 50.0, -62.0, -56.0, 2.0, MID, "#f6cb90", sx, rise=0.9)
    # the hot fall off the cliff behind, into its own pool
    box(b, -7.0, 7.0, 11.6, 12.4, -101.6, -100.6, "#fff8c8", studs=True)
    b.rig("pk_hotfall", 0.0, 26.0, -101.4, drop=14.0, w=9.0)
    b.rig("pk_goats", 0.0, 0.0, -104.0, spots=[b.at(x, floor(b, x, z), z) + [yaw, what] for x, z, yaw, what in (
        (-26.0, -106.5, 0.3, "chew"), (18.0, -107.5, -0.5, "look"), (34.0, -106.0, 0.2, "chew"),
        (-12.5, -105.8, 0.0, "glow"))])
    for sx in SIDES:
        b.rig("pk_lizards", sx * 22.0, 11.6, -98.6, seed=int(sx + 3),
              spots=[b.at(sx * x, floor(b, sx * x, z), z) for x, z in ((12.0, -98.4), (28.0, -98.0), (8.4, -58.4))])


# ================================================================== the fort
def rampart(b: ArenaArea, axis: str, at0: float, at1: float, lo: float, hi: float, y: float, colour: str,
            gaps: Sequence[Tuple[float, float]] = (), cap: str = "", every: float = 5.0) -> None:
    """A parapet from lo to hi, at0..at1 thick, open at ``gaps``, merlons
    along the top of it."""
    cursor = lo
    runs = []
    for a, c in sorted(gaps):
        if a > cursor + 0.2:
            runs.append((cursor, a))
        cursor = max(cursor, c)
    if hi > cursor + 0.2:
        runs.append((cursor, hi))
    for a, c in runs:
        if axis == "x":
            box(b, a, c, y, y + 2.0, at0, at1, colour, studs=True)
        else:
            box(b, at0, at1, y, y + 2.0, a, c, colour, studs=True)
        n = max(1, int(round((c - a) / every)))
        w = (c - a) / n
        for i in range(n):
            m0, m1 = a + w * i + w * 0.22, a + w * i + w * 0.78
            if axis == "x":
                box(b, m0, m1, y + 2.0, y + 3.6, at0, at1, cap or colour, studs=True)
            else:
                box(b, at0, at1, y + 2.0, y + 3.6, m0, m1, cap or colour, studs=True)


def _fort(isle: Isle) -> None:
    """The top of the rock: ramparts, two towers over the grand stair, guns
    at the embrasures, the red carpet up to the bank's door between the two
    light wells, the volunteers' way home."""
    b = isle.b
    y = FORT
    for sx in SIDES:
        crew = CRIMSON if sx < 0 else COBALT
        a0, a1 = sorted((sx * 46.5, sx * 48.0))
        rampart(b, "z", a0, a1, -56.0, 12.0, y, BRICK[0], gaps=[(-50.6, -43.4)], cap=BRICK[2])
        lo, hi = sorted((sx * 8.0, sx * 40.0))
        g = sorted((sx * 26.0, sx * 33.0))
        rampart(b, "x", 18.5, 20.0, lo, hi, y, BRICK[0], gaps=[tuple(g)], cap=BRICK[2])
        lo, hi = sorted((0.0, sx * 46.5))
        rampart(b, "x", -56.0, -54.5, lo, hi, y, BRICK[1], cap=BRICK[2], every=5.8)
        # the towers: banded brick, a batter at the foot, crenels, the pylon of
        # the rope railway standing on each
        tx0, tx1, tz0, tz1 = 40.0, 48.0, 12.0, 20.0
        for k, (ya, yb, c) in enumerate(((0.0, 3.0, BRICK[1]), (3.0, 3.7, STONE[2]), (3.7, 8.4, BRICK[0]),
                                         (8.4, 9.2, STONE[2]))):
            o = 0.3 if c in STONE else 0.0
            box(b, sx * (tx0 - o), sx * (tx1 + o), y + ya, y + yb, tz0 - o, tz1 + o, c, studs=True)
        for x in (40.6, 44.0, 47.4):
            for z in (12.6, 16.0, 19.4):
                if x == 44.0 and z == 16.0:
                    continue
                box(b, sx * (x - 0.9), sx * (x + 0.9), y + 9.2, y + 11.0, z - 0.9, z + 0.9, BRICK[2], studs=True)
        plaque(b, sx * 44.0, y + 6.0, 20.0, 3.8, 3.8, "z+", "pk_bullseye", WHITE)
        plaque(b, sx * 48.0, y + 6.0, 16.0, 3.8, 3.8, outward(sx), "pk_bullseye", WHITE)
        box(b, sx * 41.0, sx * 47.0, y + 4.2, y + 8.0, 11.86, 12.0, crew, collide=False)
        plaque(b, sx * 44.0, y + 6.1, 11.86, 3.2, 3.2, "z-", "skull", BLACK)
        # guns at the embrasures over the terraces
        for x in (13.5, 21.5):
            box(b, sx * x - 1.0, sx * x + 1.0, y, y + 1.3, 14.4, 17.8, WOOD_DARK)
            box(b, sx * x - 0.8, sx * x + 0.8, y + 1.3, y + 2.9, 14.0, 18.2, BLACK, material="metal", alpha=0.0)
            lying(b, "z", sx * x, y + 2.1, 16.6, 5.4, 1.5, BLACK, material="metal")
            lying(b, "z", sx * x, y + 2.1, 19.4, 0.6, 1.9, BLACK, material="metal")
        shot_pile(b, sx * 17.5, 15.4, y)
        shot_pile(b, sx * 37.6, 15.6, y)
        # the alley beside the strongbox: a padded bench, kegs, lamps
        mattress(b, sx * 44.4, sx * 46.4, y, y + 1.3, -34.0, -26.0, "#f2e6cc")
        mattress(b, sx * 45.8, sx * 46.4, y + 1.3, y + 3.4, -34.0, -26.0, "#f2e6cc")
        for k, (x, z) in enumerate(((44.8, -22.0), (44.6, -18.8), (45.0, -38.4))):
            keg(b, sx * x, z, y, 1.0, WOOD[k])
        for x, z in ((38.0, -50.6), (37.4, -9.0), (24.4, 13.6)):
            safety_lamp(b, sx * x, z, y, 6.0)
        # the light wells' walls
        wx0, wx1, wz0, wz1 = WELL
        for r in ((wx0, wx1, wz0 - 0.7, wz0), (wx0, wx1, wz1, wz1 + 0.7), (wx1, wx1 + 0.7, wz0 - 0.7, wz1 + 0.7),
                  (wx0 - 0.7, wx0, wz0 - 0.7, -2.0)):
            box(b, sx * r[0], sx * r[1], y, y + 1.5, r[2], r[3], SALT[1])
        for x in (12.0, 17.0, 22.0):
            words(b, sx * x, y + 0.8, wz1 + 0.7, 3.6, 1.0, "z+", ("MIND THE GAP", "CATHEDRAL BELOW", "NO JUMPING")[
                (int(x) - 12) // 5], SALT[1], "#2a4a8a")
    # the red carpet, up to the door from the stair's head
    box(b, -3.4, 3.4, y, y + 0.12, -9.4, 20.0, CRIMSON, collide=False)
    for e in (-1.0, 1.0):
        box(b, e * 3.4, e * 3.9, y, y + 0.1, -9.4, 20.0, GOLD, collide=False, material="metal")
        for z in (-6.0, 6.0, 12.0):
            cyl(b, e * 5.4, z, y, y + 3.0, 0.5, GOLD, material="metal")
            b.sphere([e * 5.4, y + 3.2, z], [0.8, 0.8, 0.8], GOLD, material="metal", collide=False)


def _strongbox(isle: Isle) -> None:
    """The bank itself: a treasure chest fifty-seven units long.  Iron
    plates, gold bands and corners, the seam under the lid glowing with what
    is inside; the lid steps up to the idol; the hasp hangs over a round door
    in the front, and stairs climb both its sides."""
    b = isle.b
    x0, x1, z0, z1 = CHEST
    vx0, vx1, vz0, vz1 = VAULT
    y = FORT
    top = 36.2
    # the walls, plate by plate
    def plates(xa: float, xb: float, za: float, zb: float, ya: float = y, yb: float = top) -> None:
        along_x = (xb - xa) >= (zb - za)
        n = max(1, int(round(((xb - xa) if along_x else (zb - za)) / 6.0)))
        rows = max(1, int(round((yb - ya) / 6.1)))
        for i in range(n):
            for j in range(rows):
                if along_x:
                    a, c = xa + (xb - xa) * i / n, xa + (xb - xa) * (i + 1) / n
                    r = (a, c, za, zb)
                else:
                    a, c = za + (zb - za) * i / n, za + (zb - za) * (i + 1) / n
                    r = (xa, xb, a, c)
                printed(b, r[0], r[1], ya + (yb - ya) * j / rows, ya + (yb - ya) * (j + 1) / rows, r[2], r[3],
                        PLATE[(i + j * 2) % 3], "pk_plate", material="metal")

    plates(x0, -4.5, vz1, z1)
    plates(4.5, x1, vz1, z1)
    plates(-4.5, 4.5, vz1, z1, 34.0, top)
    plates(x0, x1, z0, vz0)
    plates(x0, vx0, vz0, vz1)
    plates(vx1, x1, vz0, vz1)
    # the trim, the glow along the seam, the ledge
    box(b, x0 - 0.5, x1 + 0.5, top, 36.8, z0 - 0.5, z1 + 0.5, GOLD, material="metal")
    box(b, x0 + 0.6, x1 - 0.6, 36.8, 37.6, z0 + 0.6, z1 - 0.6, GLOW, material="neon")
    box(b, x0 - 0.5, x1 + 0.5, 37.6, RIM, z0 - 0.5, z1 + 0.5, PLATE[0], material="metal")
    for za, zb in ((z0 - 0.75, z0 - 0.5), (z1 + 0.5, z1 + 0.75)):
        box(b, x0 - 0.75, x1 + 0.75, 37.7, 38.5, za, zb, GOLD, material="metal")
    # the foot: a gold plinth all round, broken at the door
    for xa, xb in ((x0 - 0.5, -6.4), (6.4, x1 + 0.5)):
        box(b, xa, xb, y, y + 1.1, z1, z1 + 0.6, GOLD, material="metal")
    box(b, x0 - 0.5, x1 + 0.5, y, y + 1.1, z0 - 0.6, z0, GOLD, material="metal")
    # straps up the front and the back, irons at the corners
    for x in (-12.4, 12.4):
        box(b, x - 1.0, x + 1.0, y + 1.1, top, z1, z1 + 0.45, GOLD, material="metal")
    for x in (-24.0, -12.4, 12.4, 24.0):
        box(b, x - 1.0, x + 1.0, y + 1.1, top, z0 - 0.45, z0, GOLD, material="metal")
    for e in (-1.0, 1.0):
        box(b, e * (x1 - 2.6), e * (x1 + 0.45), y, top, z1, z1 + 0.45, GOLD, material="metal")
        for x in (12.4, 26.8):
            for yy in (26.8, 30.2, 33.6):
                for d in (-0.55, 0.55):
                    b.sphere([e * x + d, yy, z1 + 0.5], [0.5, 0.5, 0.36], GOLD_HI, material="metal", collide=False)
    # the lid: four tiers, planked, banded where the straps are
    half = (15.4, 12.8, 9.4, 5.2)
    mid = (z0 + z1) / 2.0
    for k, h in enumerate(half):
        ya, yb = RIM + 1.6 * k, RIM + 1.6 * (k + 1)
        n = 8
        for i in range(n):
            a, c = -27.6 + 55.2 * i / n, -27.6 + 55.2 * (i + 1) / n
            box(b, a, c, ya, yb, mid - h, mid + h, ("#404050", "#363644", "#494958")[(i + k) % 3], material="metal",
                studs=True)
        inner = half[k + 1] if k + 1 < len(half) else 0.0
        for x, w in ((-26.7, 0.9), (-12.4, 1.0), (12.4, 1.0), (26.7, 0.9)):
            for e in (-1.0, 1.0):
                box(b, x - w, x + w, ya, yb + 0.1, mid + e * h, mid + e * (h + 0.3), GOLD, material="metal")
            for e in ((-1.0, 1.0) if inner else (1.0,)):
                za, zb = (mid + e * (inner + 0.3), mid + e * h) if inner else (mid - h, mid + h)
                box(b, x - w, x + w, yb, yb + 0.1, za, zb, GOLD, material="metal")
    # the hasp, its padlock's plate and the keyhole
    box(b, -3.6, 3.6, 35.6, 41.4, z1 + 0.75, z1 + 1.35, GOLD, material="metal")
    plaque(b, 0.0, 38.0, z1 + 1.35, 4.6, 4.6, "z+", "keyhole", GOLD, t=0.3, material="metal")
    box(b, -3.6, 3.6, 41.0, 41.4, mid + half[1] + 0.3, z1 + 0.75, GOLD, material="metal")
    # the name of the bank
    for x, rows in ((-19.4, ("POWDER", "KEG")), (19.4, ("BANK", "1704"))):
        for k, text in enumerate(rows):
            enamel(b, x, 34.0 - k * 2.5, z1 + 0.02, text, 2.3, "z+", depth=0.2)
    words(b, 19.4, 28.0, z1, 9.4, 2.6, "z+", "OPEN BY APPOINTMENT OR EXPLOSION", "#fdf6e4", "#8a1a14")
    words(b, -19.4, 28.0, z1, 9.4, 2.6, "z+", "PLEASE KNOCK BUT NOT TOO HARD", "#fdf6e4", "#8a1a14")
    # the round door's frame: a square of steel, a ring of gold segments
    dy = y + 5.4
    for xa, xb, ya, yb in ((-7.0, -4.5, y, y + 10.8), (4.5, 7.0, y, y + 10.8)):
        box(b, xa, xb, ya, yb, z1, z1 + 0.5, STEEL, material="metal")
    for k in range(20):
        a = k * math.tau / 20.0
        px, py = math.sin(a) * 6.0, dy + math.cos(a) * 6.0
        if py < y + 0.6:
            continue
        b.box([px, py, z1 + 0.8], [2.0, 0.9, 0.6], GOLD if k % 2 else GOLD_HI, collide=k % 5 == 0, material="metal",
              r=[0.0, 0.0, -a])
    # guns stood on end for pillars, one either side of it
    for e in (-1.0, 1.0):
        cyl(b, e * 9.2, z1 + 1.9, y, y + 1.2, 3.4, STONE[2])
        cyl(b, e * 9.2, z1 + 1.9, y + 1.2, y + 9.6, 2.3, BLACK, material="metal")
        for yy in (1.6, 5.0, 8.4):
            cyl(b, e * 9.2, z1 + 1.9, y + yy, y + yy + 0.6, 2.7, GOLD, material="metal", collide=False)
        cyl(b, e * 9.2, z1 + 1.9, y + 9.6, y + 10.6, 3.1, BLACK, material="metal")
        b.rig("pk_brazier", e * 9.2, y + 10.6, z1 + 1.9, seed=int(e + 2))
    # ---- the stairs up its sides, onto the ledge: iron like the rest of it,
    # hung on brackets, so the strongbox's own end shows under and over them
    for sx in SIDES:
        xa, xb = x1 + 0.5, x1 + 7.0
        gangway(b, "z", -12.0, -40.0, xa, xb, y, RIM, (PLATE[2], "#454554"), sx, t=0.7, rise=0.9)
        box(b, sx * xa, sx * xb, RIM - 0.7, RIM, z0 - 0.5, -40.0, PLATE[2], material="metal", studs=True)
        for k in range(8):
            za, zb = -12.0 - k * 3.5, -12.0 - (k + 1) * 3.5
            ya, yy = y + (RIM - y) * k / 8.0, y + (RIM - y) * (k + 1) / 8.0
            box(b, sx * xb, sx * (xb + 0.35), max(y, ya - 1.2), yy + 0.9, zb, za, GOLD, material="metal")
        box(b, sx * xb, sx * (xb + 0.35), RIM - 1.0, RIM + 1.3, z0 - 0.85, -40.0, GOLD, material="metal")
        box(b, sx * xa, sx * xb, RIM - 1.0, RIM + 1.3, z0 - 0.85, z0 - 0.5, GOLD, material="metal")
        for z, yy in ((-19.0, 26.6), (-26.0, 30.2), (-33.0, 33.8), (-40.2, RIM - 0.7), (-45.6, RIM - 0.7)):
            box(b, sx * (xb - 1.0), sx * (xb - 0.3), y, yy, z - 0.35, z + 0.35, IRON, material="metal")
            box(b, sx * xa, sx * (xb - 0.3), yy - 0.7, yy, z - 0.35, z + 0.35, IRON, material="metal")
        # its end: the lid's curve picked out in gold, a great boss in the middle
        for k, h in enumerate(half):
            for e in (-1.0, 1.0):
                box(b, sx * 27.6, sx * 27.9, RIM + 1.6 * k, RIM + 1.6 * (k + 1), mid + e * h, mid + e * (h - 1.4), GOLD,
                    material="metal")
            nxt = half[k + 1] - 1.4 if k + 1 < len(half) else h
            if h - 1.4 > nxt + 1.5:
                for e in (-1.0, 1.0):
                    box(b, sx * 27.6, sx * 27.9, RIM + 1.6 * (k + 1) - 0.5, RIM + 1.6 * (k + 1), mid + e * (h - 1.4),
                        mid + e * nxt, GOLD, material="metal")
        plaque(b, sx * x1, 30.6, mid, 8.4, 8.4, outward(sx), "pk_boss", GOLD, t=0.3, material="metal")
    # ---- the door as it stands shut (a switchable solid: the fuse takes it
    # off, and the iron shutter drops in its place)
    with b.detached() as door:
        box(b, -4.5, 4.5, y, 34.0, z1 - 1.6, z1 - 0.2, STEEL, material="metal")
        b.cyl([0.0, dy, z1 + 0.75], [10.8, 1.6, 10.8], "#7a828c", material="metal", collide=False,
              r=[math.pi / 2.0, 0.0, 0.0])
        b.cyl([0.0, dy, z1 + 0.7], [11.3, 1.1, 11.3], GOLD, material="metal", collide=False, r=[math.pi / 2.0, 0.0, 0.0])
        box(b, -4.8, 4.8, y, 34.4, z1 - 0.2, z1 + 1.5, STEEL, alpha=0.0)
        b.box([0.0, dy, z1 + 1.58], [10.0, 10.0, 0.1], "#8a929c", collide=False, decal="pk_vaultdoor", alpha=-1.0)
        for k in range(3):
            b.box([0.0, dy, z1 + 2.05], [0.5, 5.2, 0.4], GOLD, collide=False, material="metal",
                  r=[0.0, 0.0, k * math.pi / 3.0 + 0.2])
        b.cyl([0.0, dy, z1 + 2.1], [1.7, 0.8, 1.7], GOLD_HI, material="metal", collide=False, r=[math.pi / 2.0, 0.0, 0.0])
    b.dynamic("vault_door", door, on=True)
    with b.detached() as shutter:
        for k in range(7):
            box(b, -4.5, 4.5, y + 10.0 * k / 7.0, y + 10.0 * (k + 1) / 7.0 - 0.08, z1 - 1.4, z1 - 0.6,
                ("#6a727a", "#5e666e")[k % 2], material="metal")
        plaque(b, 0.0, y + 5.6, z1 - 0.6, 6.0, 3.0, "z+", sign_decal("BACK IN 5 MINUTES", "#fdf6e4", "#a01c14", 2.0),
               "#fdf6e4", t=0.12)
    b.dynamic("vault_shutter", shutter, on=False)


def _vault(isle: Isle) -> None:
    """Inside the strongbox: gold in heaps either side of the aisle, chests,
    a wall of deposit boxes, and at the back the night exit."""
    b = isle.b
    x0, x1, z0, z1 = VAULT
    y = FORT
    floor_t = 0.16
    for piece in carve((x0, x1, z0, z1), [CHUTE]):
        box(b, piece[0], piece[1], y, y + floor_t, piece[2], piece[3], "#d8a83a", studs=True)
    y += floor_t
    box(b, -3.0, 3.0, y, y + 0.08, -30.2, z1, CRIMSON, collide=False)
    for e in (-1.0, 1.0):
        box(b, e * 3.0, e * 3.5, y, y + 0.1, -30.2, z1, GOLD_HI, collide=False, material="metal")
    # girders under the lid, lamps off them
    for z in (-37.0, -28.0, -19.0):
        box(b, x0, x1, 35.4, 36.2, z - 0.5, z + 0.5, STEEL, material="metal")
        for x in (-16.0, 16.0):
            box(b, x - 0.1, x + 0.1, 33.6, 35.4, z - 0.1, z + 0.1, IRON, collide=False)
            box(b, x - 0.8, x + 0.8, 32.8, 33.6, z - 0.8, z + 0.8, "#ffe08a", material="neon", collide=False)
            box(b, x - 1.0, x + 1.0, 33.6, 33.8, z - 1.0, z + 1.0, IRON, material="metal", collide=False)
    for x in (-8.0, 0.0, 8.0):
        box(b, x - 0.4, x + 0.4, 35.7, 36.2, z0, z1, IRON, material="metal")
    for e, art, title in ((-1.0, "pk_before", "BEFORE"), (1.0, "pk_after", "AFTER")):
        box(b, e * 13.0 - 3.9, e * 13.0 + 3.9, y + 3.6, y + 9.4, z0, z0 + 0.3, GOLD_HI, material="metal")
        plaque(b, e * 13.0, y + 6.5, z0 + 0.3, 6.8, 4.8, "z+", art, "#f2e6cc", t=0.14)
        words(b, e * 13.0, y + 2.9, z0, 3.0, 0.9, "z+", title, "#2a2a32", "#ffd75a")
    for e in (-1.0, 1.0):
        # deposit boxes up the side walls
        for i in range(4):
            for j in range(2):
                plaque(b, e * (x1 if e > 0 else -x0), y + 3.0 + j * 5.6, z0 + 3.5 + i * 7.0, 6.8, 5.4, inward(e),
                       "pk_deposit", "#a8b0ba", t=0.2, material="metal")
        # the heaps
        for k, (w, d, h) in enumerate(((15.0, 20.0, 1.7), (11.6, 15.0, 1.7), (8.0, 10.0, 1.7), (4.4, 5.6, 1.6))):
            yy = y + 1.7 * k
            printed(b, e * 14.8 - w / 2.0, e * 14.8 + w / 2.0, yy, yy + h, -28.0 - d / 2.0, -28.0 + d / 2.0,
                    (GOLD, GOLD_HI)[k % 2], "pk_coins", material="metal")
        for x, z, yy, w in ((10.0, -20.4, 1.7, 2.4), (18.8, -35.0, 1.7, 2.6), (12.0, -34.2, 1.7, 2.2)):
            box(b, e * x - w / 2.0, e * x + w / 2.0, y + yy, y + yy + 1.3, z - 0.9, z + 0.9, WOOD[1])
            box(b, e * x - w / 2.0 - 0.1, e * x + w / 2.0 + 0.1, y + yy + 1.3, y + yy + 1.8, z - 1.0, z + 1.0, GOLD,
                material="metal")
        # bars stacked by the door
        for k in range(4):
            for i in range(4 - k):
                xx = e * (19.0 - (4 - k) * 0.9 + i * 1.9)
                box(b, xx - 0.85, xx + 0.85, y + k * 0.7, y + (k + 1) * 0.7 - 0.04, z1 - 3.4, z1 - 0.8, GOLD_HI,
                    material="metal")
        cyl(b, e * 14.8, -28.0, y + 6.7, y + 7.3, 2.6, GOLD, material="metal")
        for k in range(5):
            a = k * math.tau / 5.0
            box(b, e * 14.8 + math.sin(a) * 1.0 - 0.2, e * 14.8 + math.sin(a) * 1.0 + 0.2, y + 7.3, y + 8.3,
                -28.0 + math.cos(a) * 1.0 - 0.2, -28.0 + math.cos(a) * 1.0 + 0.2, GOLD_HI, material="metal")
        b.rig("pk_glitter", e * 14.8, y + 4.0, -28.0, r=8.0, seed=int(e + 2))
    # the night exit: a lip round it, a sign over it
    cx0, cx1, cz0, cz1 = CHUTE
    for r in ((cx0 - 0.6, cx1 + 0.6, cz0 - 0.6, cz0), (cx0 - 0.6, cx1 + 0.6, cz1, cz1 + 0.6),
              (cx0 - 0.6, cx0, cz0, cz1), (cx1, cx1 + 0.6, cz0, cz1)):
        printed(b, r[0], r[1], y, y + 0.4, r[2], r[3], "#f2b01e", "hazard")
    words(b, 0.0, y + 7.4, z0, 7.6, 2.4, "z+", "NIGHT EXIT MIND THE DROP", "#1d6a3a", "#f4fff0", t=0.2)
    box(b, -0.5, 0.5, y + 5.0, y + 6.0, z0, z0 + 0.2, "#7aff8a", material="neon", collide=False)
    # inside the chute, down through the rock
    for za, zb in ((cz0, cz0 + 0.3), (cz1 - 0.3, cz1)):
        box(b, cx0, cx1, 16.0, FORT, za, zb, STEEL, material="metal")
    for xa, xb in ((cx0, cx0 + 0.3), (cx1 - 0.3, cx1)):
        box(b, xa, xb, 16.0, FORT, cz0 + 0.3, cz1 - 0.3, STEEL, material="metal")


# ============================================================ the cathedral
CRYSTAL = ("#6ad8ff", "#ff9ad0", "#ffd86a", "#8af0b8", "#b8a0ff")


def _banner(b: ArenaArea, x: float, top: float, z: float, w: float, h: float, facing: str, colour: str) -> None:
    """A long flag flat against a wall that looks east or west (or, for a
    wall across, north or south), its tails cut, a keg sewn on it."""
    e = 1.0 if facing[1] == "+" else -1.0

    def piece(u0: float, u1: float, y0: float, y1: float, d0: float, d1: float, c: str, **kw) -> None:
        if facing[0] == "x":
            box(b, x + e * d0, x + e * d1, y0, y1, z + u0, z + u1, c, collide=False, **kw)
        else:
            box(b, x + u0, x + u1, y0, y1, z + e * d0, z + e * d1, c, collide=False, **kw)

    piece(-w / 2.0 - 0.3, w / 2.0 + 0.3, top, top + 0.3, 0.0, 0.34, GOLD, material="metal")
    piece(-w / 2.0, w / 2.0, top - h, top, 0.0, 0.12, colour)
    for k in (-1.0, 0.0, 1.0):
        piece(k * w / 3.0 - w / 6.0 + 0.12, k * w / 3.0 + w / 6.0 - 0.12, top - h - (0.9 if k else 0.5), top - h, 0.0, 0.12, colour)
    piece(-w / 2.0 + 0.2, w / 2.0 - 0.2, top - h + 0.5, top - h + 0.8, 0.0, 0.15, GOLD)
    plaque(b, x, top - h * 0.42, z, w * 0.8, w * 0.8, facing, "pk_boss", GOLD, t=0.15, material="metal")


def _glow_worms(b: ArenaArea, x: float, y: float, z: float, facing: str, seed: int) -> None:
    """What the faithful light instead of candles: three shelves of jars, a
    glow-worm to a jar, against a wall that looks out east or west."""
    e = 1.0 if facing == "x+" else -1.0
    for k in range(3):
        d, yy = 2.1 - 0.7 * k, y + 1.1 * k
        box(b, x, x + e * d, yy, yy + 1.1, z - 2.5, z + 2.5, (WOOD[0], WOOD[2], WOOD[1])[k])
        for i in range(4):
            zz = z - 1.8 + i * 1.2
            xx = x + e * (d - 0.35)
            box(b, xx - 0.26, xx + 0.26, yy + 1.1, yy + 1.85, zz - 0.26, zz + 0.26, "#d8f4ff", material="glass", alpha=0.45,
                collide=False)
            if (i * 5 + k * 3 + seed) % 7:
                box(b, xx - 0.12, xx + 0.12, yy + 1.1, yy + 1.3 + 0.12 * ((i + k + seed) % 3), zz - 0.12, zz + 0.12,
                    ("#b8ff5a", "#7affa0", "#e8ff7a")[(i + k) % 3], material="neon", collide=False)
    words(b, x, y + 4.8, z, 3.8, 1.5, facing, "NO CANDLES THANK YOU", "#fdf6e4", "#a01c14")


def _cathedral(isle: Isle) -> None:
    """The saltpetre cathedral: the rock's red faced with white, ribs over
    the nave, a gallery along its north side, windows of coloured crystal, a
    rose window behind the organ in the apse; stairs on both sides up into
    the daylight of the court, the mattress under the night exit."""
    b = isle.b
    y, roof = CAVE, CEIL - 0.5
    wall, dim = SALT, SALT_DIM

    def face(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, k: int = 0, **kw) -> None:
        box(b, x0, x1, y0, y1, z0, z1, wall[k % 3], **kw)

    # ---- the walls, in bays
    for sx in SIDES:
        for k, (xa, xb) in enumerate(((8.0, 17.0), (17.0, 26.0), (26.0, 35.0), (35.0, 44.0))):
            for j, (ya, yb) in enumerate(((y, MID - 0.8), (MID, 15.4), (15.4, roof))):
                face(sx * xa, sx * xb, ya, yb, -30.0, -29.4, k + j)
            if xa >= 26.0:
                for j, (ya, yb) in enumerate(((y, 8.0), (8.0, 14.4), (14.4, roof))):
                    face(sx * xa, sx * xb, ya, yb, 1.4, 2.0, k + j + 1)
        # the ends, over and beside the mouth and the gallery's door
        for za, zb, ya, yb, k in ((-29.4, -20.0, y, MID - 0.8, 0), (-23.0, -20.0, MID, roof, 1), (-29.4, -23.0, 18.4, roof, 2),
                                  (-20.0, -8.0, 14.4, roof, 0), (-8.0, 1.4, y, 9.0, 1), (-8.0, 1.4, 9.0, roof, 2),
                                  (-29.4, -29.0, MID, 18.4, 0)):
            face(sx * 43.4, sx * 44.0, ya, yb, za, zb, k)
        # the mouth's walls and its steps, the gallery's door
        for za, zb in ((-20.0, -19.4), (-8.6, -8.0)):
            face(sx * 44.0, sx * 48.05, y, 14.4, za, zb, 1)
        box(b, sx * 44.0, sx * 48.05, 13.9, 14.4, -19.4, -8.6, dim[0])
        box(b, sx * 46.8, sx * 48.0, y, 2.4, -19.4, -8.6, dim[2], studs=True)
        box(b, sx * 45.6, sx * 46.8, y, 1.6, -19.4, -8.6, dim[0], studs=True)
        for za, zb in ((-29.0, -28.6), (-23.4, -23.0)):
            face(sx * 44.0, sx * 48.05, MID, 18.4, za, zb, 2)
        # the portal outside: piers, a stepped arch, crystals round its foot
        f = 48.0
        for za, zb in ((-21.6, -20.0), (-8.0, -6.4)):
            face(sx * f, sx * (f + 1.3), YARD, 14.4, za, zb, 0, studs=True)
        face(sx * f, sx * (f + 1.6), 14.4, 15.4, -22.0, -6.0, 1, studs=True)
        for w, ya in ((3.4, 13.4), (2.0, 12.0), (1.0, 10.4)):
            for za, zb in ((-20.0, -20.0 + w), (-8.0 - w, -8.0)):
                face(sx * f, sx * (f + 0.9), ya, ya + (1.0 if w > 3 else (1.4 if w > 1.5 else 1.6)), za, zb, 2)
        for za, zb in ((-30.4, -29.0), (-23.0, -21.6)):
            face(sx * f, sx * (f + 0.8), MID, 18.4, za, zb, 0, studs=True)
        face(sx * f, sx * (f + 1.0), 18.4, 19.4, -30.8, -21.2, 1, studs=True)
        for k, (z, h, w) in enumerate(((-23.6, 3.2, 1.2), (-24.8, 1.8, 0.9), (-4.6, 4.0, 1.3), (-3.2, 2.2, 1.0))):
            box(b, sx * (f + 0.1), sx * (f + 0.1 + w), YARD, YARD + h, z - w / 2.0, z + w / 2.0, CRYSTAL[k], material="glass",
                alpha=0.92)
        # ---- the gallery, its stair, its parapet, the piers under it
        box(b, 0.0, sx * 44.0, MID - 0.8, MID, -29.4, -24.0, dim[1], studs=True)
        stair(b, "x", 12.0, 22.0, -24.0, -18.0, y, MID, wall[1], sx, rise=0.89)
        box(b, sx * 22.0, sx * 28.0, y, MID, -24.0, -18.0, wall[0], studs=True)
        for xa, xb in ((0.0, 22.0), (28.0, 43.4)):
            face(sx * xa, sx * xb, MID, MID + 1.5, -24.5, -24.0, 2)
        box(b, sx * 27.5, sx * 28.0, MID, MID + 1.5, -24.0, -18.0, wall[2])
        box(b, sx * 22.0, sx * 27.5, MID, MID + 1.5, -18.5, -18.0, wall[2])
        # (striped like sticks of rock: white, and the blue of a clear crystal)
        for x in (9.4, 31.0, 37.2):
            for ya, yb, w in ((y, y + 1.2, 1.1), (roof - 1.8, roof - 1.2, 1.0), (roof - 1.2, roof, 1.2)):
                box(b, sx * (x - w), sx * (x + w), ya, yb, -23.2 - w, -23.2 + w, GOLD if yb == roof - 1.2 else wall[0],
                    material="metal" if yb == roof - 1.2 else "")
            n = 9
            for k in range(n):
                ya, yb = y + 1.2 + (roof - 3.0 - y) * k / n, y + 1.2 + (roof - 3.0 - y) * (k + 1) / n
                box(b, sx * (x - 0.75), sx * (x + 0.75), ya, yb, -23.95, -22.45, (wall[0], "#7ab8f0")[k % 2])
        # ---- up into the court: two flights and a landing, the shaft's walls
        wx0, wx1, wz0, wz1 = WELL
        stair(b, "x", wx0, 22.0, wz0, -2.0, y, 12.4, wall[0], sx, rise=0.9)
        box(b, sx * 22.0, sx * wx1, y, 12.4, wz0, wz1, wall[1], studs=True)
        stair(b, "x", 22.0, wx0, -2.0, wz1, 12.4, FORT, wall[2], sx, rise=0.9, fill=y)
        for k, (ya, yb) in enumerate(((12.4, 16.0), (16.0, 18.4))):
            face(sx * (wx1 - 0.5), sx * wx1, ya, yb, wz0, wz1, k)
        # its rail on the nave's side, a stride a piece, and its end: a
        # window of its own over a rack of glow-worms (candles, in a powder
        # works, were tried once: it is the second crater on the left)
        for k in range(7):
            xa, xb = wx0 + 2.0 * k, wx0 + 2.0 * (k + 1)
            yy = y + 11.6 * (k + 1) / 7.0
            box(b, sx * xa, sx * xb, max(y, yy - 2.4), yy + 1.0, wz0 - 0.5, wz0, wall[k % 2])
            box(b, sx * xa, sx * xb, yy + 1.0, yy + 1.25, wz0 - 0.6, wz0 + 0.1, GOLD, material="metal")
        plaque(b, sx * wx1, 11.6, -3.0, 6.4, 9.6, outward(sx), "pk_glass%d" % (2 if sx < 0 else 4), CRYSTAL[3 if sx < 0 else 0],
               t=0.2, material="neon")
        _glow_worms(b, sx * wx1, y, -3.0, outward(sx), 5 if sx < 0 else 8)
        _glow_worms(b, sx * 28.0, y, -21.0, outward(sx), 2 if sx < 0 else 3)
        words(b, sx * 25.0, 6.2, -18.0, 4.8, 3.4, "z+", "HYMNS 17 0 1704 HUM THEM SOFTLY", "#1d3a5c", "#fff6dc")
        # ---- windows of crystal, lit from outside, and what falls in of it:
        # one to a bay, so that the ribs come down between them
        for k, (x, w) in enumerate(((16.5, 5.4), (25.5, 5.4), (34.3, 5.4))):
            plaque(b, sx * x, 14.6, -29.4, w, 9.4, "z+", "pk_glass%d" % (1 + (k + (0 if sx < 0 else 2)) % 4), CRYSTAL[k],
                   t=0.2, material="neon")
        for k, (x, w) in enumerate(((34.3, 5.6), (41.1, 3.9))):
            plaque(b, sx * x, 12.0, 1.4, w, 13.0, "z-", "pk_glass%d" % (1 + (k + (3 if sx < 0 else 1)) % 4),
                   CRYSTAL[k + 2], t=0.2, material="neon")
            b.box([sx * x, 7.6, -4.4], [w * 0.9, 16.0, 0.3], CRYSTAL[k + 2], material="neon", alpha=0.10, collide=False,
                  r=[0.72, 0.0, 0.0])
        # ---- the ribs under the roof, gilt along the edge, corbels at both walls
        for x in (4.0, 12.0, 21.0, 30.0, 38.6):
            z1 = 1.4 if x > 26.5 or x < 8.0 else -8.0
            if x < 8.0:
                z1 = 1.8
            box(b, sx * (x - 0.6), sx * (x + 0.6), roof - 1.0, roof, -29.4, z1, wall[1])
            box(b, sx * (x - 0.25), sx * (x + 0.25), roof - 1.14, roof - 0.94, -25.5, (z1 - 3.9) if x > 26.5 else z1 - 0.1, GOLD,
                material="metal")
            for d0, d, h in ((0.0, 1.2, 2.4), (1.2, 2.4, 1.2), (2.4, 3.8, 0.5)):
                box(b, sx * (x - 0.5), sx * (x + 0.5), roof - 1.0 - h, roof - 1.0, -29.4 + d0, -29.4 + d, wall[2])
                if x > 26.5:
                    box(b, sx * (x - 0.5), sx * (x + 0.5), roof - 1.0 - h, roof - 1.0, z1 - d, z1 - d0, wall[2])
        # ---- the foot of the walls, blue under a gilt line; the gallery's
        # edge, lit
        for xa, xb in ((8.3, 16.4), (17.6, 25.4), (26.6, 32.6), (36.4, 43.0)):
            box(b, sx * xa, sx * xb, y, y + 3.0, -29.4, -29.28, "#7ab0ec", collide=False)
            box(b, sx * xa, sx * xb, y + 3.0, y + 3.3, -29.4, -29.26, GOLD, collide=False, material="metal")
        for xa, xb in ((26.6, 31.2), (37.4, 38.6)):
            box(b, sx * xa, sx * xb, y, y + 3.0, 1.28, 1.4, "#7ab0ec", collide=False)
            box(b, sx * xa, sx * xb, y + 3.0, y + 3.3, 1.26, 1.4, GOLD, collide=False, material="metal")
        for xa, xb in ((0.0, 22.0), (28.0, 43.4)):
            box(b, sx * xa, sx * xb, MID - 0.6, MID - 0.3, -24.0, -23.9, "#8af0ff", material="neon", collide=False)
        # ---- saltpetre grows down as well as up: icicles of it in the corners
        rng = random.Random(41)
        for x, z in ((41.8, -21.4), (26.0, -10.2), (34.6, -20.2), (17.0, -20.4), (42.0, -0.8), (34.4, -9.4)):
            for k in range(4):
                h = rng.uniform(1.6, 5.2) * (1.0 if k else 1.2)
                dx, dz = rng.uniform(-1.5, 1.5), rng.uniform(-1.1, 1.1)
                w = rng.uniform(0.5, 1.0)
                b.box([sx * (x + dx * 0.8), roof - h / 2.0 + 0.3, z + dz * 0.8], [w, h, w], ("#e8f6ff", CRYSTAL[(k + int(x)) % 5])[k % 2],
                      material="neon" if k % 2 else "glass", alpha=0.9, collide=False,
                      r=[rng.uniform(-0.16, 0.16), rng.uniform(0.3, 1.2), rng.uniform(-0.16, 0.16)])
        # ---- the chapel of Saint Barbara, who minds gunners and miners: her
        # bomb on its plinth, lamps, two padded benches
        for w, ya, yb in ((4.4, y, y + 0.8), (3.0, y + 0.8, y + 3.4), (3.6, y + 3.4, y + 3.9)):
            box(b, sx * 41.0 - w / 2.0, sx * 41.0 + w / 2.0, ya, yb, -1.6 - w / 2.0, min(1.4, -1.6 + w / 2.0), wall[int(w) % 3])
        b.sphere([sx * 41.0, y + 5.4, -1.6], [3.0, 3.0, 3.0], BLACK, material="metal")
        cyl(b, sx * 41.0, -1.6, y + 6.5, y + 7.4, 0.9, GOLD, material="metal")
        b.rig("pk_glint", sx * 41.0, y + 7.6, -1.6, seed=int(sx * 5))
        words(b, sx * 41.0, y + 2.1, -3.1, 2.6, 1.6, "z-", "SAINT BARBARA HOLD YOUR EARS", "#c8963c", "#2a1a08",
              material="metal")
        for x in (29.0, 33.4):
            mattress(b, sx * (x - 1.8), sx * (x + 1.8), y, y + 1.2, -5.4, -3.6, "#cfe0f6")
        for x, z in ((28.0, -0.2), (36.6, -0.2), (42.0, -10.0 + 3.4)):
            safety_lamp(b, sx * x, z, y, 4.6)
        # crystals grown up out of the aisle under the gallery
        for k, (x, z, w, h) in enumerate(((17.0, -27.6, 1.5, 4.8), (18.4, -28.2, 1.1, 3.0), (34.2, -28.0, 1.4, 5.4),
                                          (35.6, -28.4, 1.0, 3.2), (33.2, -28.6, 0.9, 2.2))):
            box(b, sx * x - w / 2.0, sx * x + w / 2.0, y, y + h, z - w / 2.0, z + w / 2.0, CRYSTAL[(k + (1 if sx > 0 else 0)) % 5],
                material="neon")
        # tiles down the nave, the runner on them
        for k in range(4):
            printed(b, sx * (8.0 + 9.0 * k), sx * (17.0 + 9.0 * k), y, y + 0.06, -18.0, -8.6, ("#f4f8ff", "#e6f0fc")[k % 2],
                    "pk_tiles", collide=False)
        box(b, sx * 8.0, sx * 45.6, y, y + 0.14, -15.8, -12.2, COBALT, collide=False)
        for z in (-16.2, -12.2):
            box(b, sx * 8.0, sx * 45.6, y, y + 0.11, z, z + 0.4, GOLD, collide=False)
    # ---- the roof over it all, bay by bay, painted with the night sky; the
    # wells left open
    wx0, wx1, wz0, wz1 = WELL
    bays = [-43.4, -38.6, -30.0, -21.0, -12.0, -4.0, 4.0, 12.0, 21.0, 30.0, 38.6, 43.4]
    south = [-43.4, -38.6, -30.0, -wx1, -wx0, -4.0, 4.0, wx0, wx1, 30.0, 38.6, 43.4]
    for za, zb, edges in ((-29.4, -19.0, bays), (-19.0, wz0, bays), (wz0, 1.4, south)):
        for k, (xa, xb) in enumerate(zip(edges, edges[1:])):
            if edges is south and wx0 <= abs((xa + xb) / 2.0) <= wx1:
                continue
            printed(b, xa, xb, roof, CEIL, za, zb, ("#2c4cb8", "#2843a8")[k % 2], "pk_stars")
    # ---- the arm to the basin, under the night exit
    cx0, cx1, cz0, cz1 = CHUTE
    for sx in SIDES:
        for k in range(3):
            za, zb = -56.0 + k * 8.7, -56.0 + (k + 1) * 8.7
            face(sx * 7.4, sx * 8.0, y, 15.5, za, min(zb, -30.0), k)
        for x in (7.4,):
            for z in (-52.0, -44.0, -30.6):
                box(b, sx * (x - 0.9), sx * x, y, 15.5, z - 0.6, z + 0.6, wall[1])
        face(sx * 7.4, sx * 9.0, 2.0, 16.0, -57.0, -56.0, 1, studs=True)
        box(b, sx * 7.0, sx * 7.4, y + 8.0, y + 9.4, -48.6, -47.4, "#ffd27a", material="neon", collide=False)
        box(b, sx * 6.8, sx * 7.4, y + 9.4, y + 9.8, -48.9, -47.1, IRON, material="metal", collide=False)
    face(-9.6, 9.6, 16.0, 17.2, -57.2, -56.0, 0, studs=True)
    for piece in carve((-7.4, 7.4, -56.0, -30.0), [(cx0, cx1, cz0, cz1)]):
        n = max(1, int(round((piece[3] - piece[2]) / 9.0)))
        for k in range(n):
            za, zb = piece[2] + (piece[3] - piece[2]) * k / n, piece[2] + (piece[3] - piece[2]) * (k + 1) / n
            printed(b, piece[0], piece[1], 15.5, 16.0, za, zb, ("#2c4cb8", "#2843a8")[k % 2], "pk_stars")
    for sx in SIDES:
        for za, zb in ((-51.2, -44.8), (-43.2, -31.4)):
            box(b, sx * 7.28, sx * 7.4, y, y + 3.0, za, zb, "#7ab0ec", collide=False)
            box(b, sx * 7.26, sx * 7.4, y + 3.0, y + 3.3, za, zb, GOLD, collide=False, material="metal")
        # the crews' colours, hung where nobody can knock them
        for z, w in ((-41.0, 3.0), (-35.2, 3.0)):
            _banner(b, sx * 7.4, 14.6, z, w, 8.6, inward(sx), CRIMSON if sx < 0 else COBALT)
    face(-8.0, 8.0, 16.0, roof, -30.0, -29.4, 1)
    mattress(b, -3.4, 3.4, y, y + 1.4, -37.8, -31.2)
    words(b, 0.0, 18.2, -29.4, 6.2, 2.2, "z+", "NIGHT EXIT LANDS HERE", "#1d6a3a", "#f4fff0")
    enamel(b, 0.0, 16.6, -57.2, "SALTPETRE CATHEDRAL", 1.0, "z-", depth=0.12)
    # ---- over the apse's arch, and the far walls of the wells: faced like
    # the rest of the church
    box(b, -7.0, 7.0, 18.5, 20.2, 1.1, 1.4, "#2843a8")
    enamel(b, 0.0, 19.35, 1.1, "QUIETLY NOW", 1.25, "z-", depth=0.12)
    for sx in SIDES:
        for k, (ya, yb) in enumerate(((y, 6.6), (6.6, 12.4), (12.4, 18.2), (18.2, FORT - 0.1))):
            box(b, sx * 8.0, sx * 26.0, ya, yb, 3.88, 4.0, (wall[0], "#cfe4fa")[k % 2], collide=False)
        for ya in (12.25, 18.05):
            box(b, sx * 8.0, sx * 26.0, ya, ya + 0.3, 3.86, 4.0, GOLD, collide=False, material="metal")
        for x, w, h in ((24.0, 3.0, 8.0), (18.8, 3.0, 4.6)):
            _banner(b, sx * x, 23.2, 3.88, w, h, "z-", CRIMSON if sx < 0 else COBALT)
    # ---- the apse: a dais, the organ, the rose window
    for sx in SIDES:
        face(sx * 7.4, sx * 8.0, y, 17.9, 4.0, 13.4, 2)
        for k in range(5):
            x = 2.9 + k * 1.05
            h = (13.4, 11.4, 9.6, 8.0, 6.6)[k]
            cyl(b, sx * x, 12.5, y + 1.2, y + 1.2 + h, 0.95, (GOLD, WHITE)[k % 2], material="metal" if k % 2 == 0 else "")
            cyl(b, sx * x, 12.5, y + 1.2 + h, y + 1.4 + h, 1.15, GOLD, material="metal", collide=False)
    face(-8.0, 8.0, y, 17.9, 13.4, 14.0, 0)
    box(b, -8.0, 8.0, 17.9, 18.4, 1.4, 14.0, dim[1])
    box(b, -7.4, 7.4, y, y + 0.6, 4.0, 5.2, dim[2], studs=True)
    box(b, -7.4, 7.4, y, y + 1.2, 5.2, 13.4, dim[0], studs=True)
    plaque(b, 0.0, 12.6, 13.4, 8.6, 8.6, "z-", "pk_rose", "#ffd86a", t=0.2, material="neon")
    box(b, -2.4, 2.4, y + 1.2, y + 4.2, 11.0, 12.4, WOOD[1])
    box(b, -2.2, 2.2, y + 3.0, y + 3.4, 10.0, 11.0, WHITE)
    box(b, -1.6, 1.6, y + 1.2, y + 2.4, 8.0, 9.0, WOOD_DARK)
    b.rig("pk_organ", 0.0, y + 2.4, 8.5, pipes_path=[[sx * (2.9 + k * 1.05), y + 2.6 + (13.4, 11.4, 9.6, 8.0, 6.6)[k], 12.5]
                                                     for sx in SIDES for k in range(5)])
    # the crossing: the medallion in the floor, the chandelier over it
    printed(b, -5.0, 5.0, y, y + 0.12, -19.0, -9.0, "#dbe8f8", "pk_medal", collide=False)
    b.rig("pk_chandelier", 0.0, roof, -14.0, drop=5.4)
    b.rig("pk_motes", 0.0, y, -14.0, r=30.0)


# ==================================================== the terraces in the south
def _south(isle: Isle) -> None:
    """The fort's south face: the grand stair down the middle of three
    terraces, a flight each side that doubles back, shot-pocked walls with
    the shot still in them, planters made of mortars."""
    b = isle.b
    rng = isle.rng
    for y0, y1, near, far in ((HIGH, FORT, 30.0, 20.0), (MID, HIGH, 42.0, 34.0), (YARD, MID, 56.0, 48.0)):
        steps = int(math.ceil((y1 - y0) / 0.9 - 1e-6))
        for k in range(steps):
            za, zb = near + (far - near) * k / steps, near + (far - near) * (k + 1) / steps
            yy = y0 + (y1 - y0) * (k + 1) / steps
            for xa, xb in ((-8.0, -3.6), (3.6, 8.0)):
                box(b, xa, xb, y0, yy, zb, za, ("#efe4cf", "#e2d5bc")[k % 2], studs=True)
            # ... and has worn a trough down the middle, black with it
            box(b, -3.6, 3.6, y0, yy - 0.16, zb, za, ("#6a5852", "#5c4c48")[k % 2], studs=True)
            for e in (-1.0, 1.0):
                w = 0.35 + 0.75 * _hash(k, int(near), int(e + 3))
                box(b, e * 3.6, e * (3.6 - w), y0, yy - 0.05, zb + 0.1, za - 0.15 - 0.5 * _hash(k, 7, int(near)), "#a8988a")
        n = 4
        for sx in SIDES:
            for k in range(n):
                za, zb = near + (far - near) * k / n, near + (far - near) * (k + 1) / n
                yy = y0 + (y1 - y0) * (k + 1) / n
                box(b, sx * 8.0, sx * 9.3, y0, yy + 0.9, min(za, zb), max(za, zb), BRICK[2])
            box(b, sx * 7.8, sx * 9.8, y0, y0 + 2.6, near, near + 2.0, STONE[2])
            b.sphere([sx * 8.8, y0 + 3.7, near + 1.0], [2.3, 2.3, 2.3], BLACK, material="metal")
            b.rig("pk_glint", sx * 8.8, y0 + 5.2, near + 1.0, seed=int(near + sx))
    for sx in SIDES:
        stair(b, "z", 30.0, 20.0, 26.0, 33.0, HIGH, FORT, BRICK[2], sx, rise=0.9, studs=True)
        stair(b, "z", 42.0, 34.0, 36.0, 43.0, MID, HIGH, BRICK[2], sx, rise=0.9, studs=True)
        stair(b, "z", 56.0, 48.0, 26.0, 33.0, YARD, MID, BRICK[2], sx, rise=0.9, studs=True)
        # a kerb along each terrace's edge, open at the stairs
        for y, z, gaps, end in ((HIGH, 34.0, ((36.0, 43.0),), 46.0), (MID, 48.0, ((26.0, 33.0),), 50.0)):
            cursor = 9.8
            for a, c in tuple(gaps) + ((end, end),):
                if a - cursor > 0.4:
                    box(b, sx * cursor, sx * a, y, y + 1.2, z - 0.9, z, BRICK[1], studs=True)
                cursor = c
        for x, y, za, zb in ((46.0, HIGH, 20.0, 33.1), (50.0, MID, 34.0, 47.1)):
            box(b, sx * (x - 0.9), sx * x, y, y + 1.2, za, zb, BRICK[1], studs=True)
        # what has been shot at: rings painted on the walls, the shot in them
        for x, y, z, s in ((17.4, 20.2, 20.0, 5.6), (22.6, 12.8, 34.0, 5.0), (17.6, 6.4, 48.0, 5.0), (42.0, 6.4, 48.0, 5.0)):
            plaque(b, sx * x, y, z, s, s, "z+", "pk_bullseye", WHITE)
        for _k in range(9):
            x, (z, y0, y1) = rng.uniform(10.5, 45.0), rng.choice(((20.0, 17.6, 22.8), (34.0, 11.2, 15.0), (48.0, 4.6, 8.8)))
            if any(a - 1.4 < x < c + 1.4 for a, c in {20.0: ((26, 33), (40, 48)), 34.0: ((36, 43),), 48.0: ((26, 33),)}[z]):
                continue
            yy = rng.uniform(y0, y1)
            plaque(b, sx * x, yy, z, 3.0, 3.0, "z+", "pk_shot", "#ffffff", t=0.06, alpha=-1.0)
            b.sphere([sx * x, yy, z + 0.15], [1.2, 1.2, 1.2], "#26262e", material="metal", collide=False)
        for x, y, z in ((14.0, HIGH, 23.0), (22.4, HIGH, 31.0), (40.0, HIGH, 23.4), (14.0, MID, 37.0), (31.0, MID, 45.0),
                        (47.2, MID, 38.0)):
            _planter(b, sx * x, z, y, rng)
        for x, z, y in ((12.6, 31.4, HIGH), (44.0, 31.0, HIGH), (12.4, 45.4, MID), (24.6, 36.6, MID)):
            safety_lamp(b, sx * x, z, y, 5.6)
        for k, (x, z, y) in enumerate(((36.4, 22.4, HIGH), (38.6, 21.6, HIGH), (20.0, 37.0, MID), (17.6, 36.2, MID),
                                       (45.6, 45.2, MID))):
            keg(b, sx * x, z, y, 1.0, WOOD[k % 3])
        mattress(b, sx * 34.4, sx * 35.6, HIGH, HIGH + 2.6, 24.0, 30.0, "#f2e6cc")
        mattress(b, sx * 21.4, sx * 27.0, MID, MID + 2.4, 40.0, 41.4, "#f2e6cc")
    floor_words(b, 0.0, HIGH + 0.02, 32.0, 11.0, 2.4, "MIND THE DOOR", "#f2b01e", "#1b1b1b")
    floor_words(b, 0.0, MID + 0.02, 45.0, 11.0, 2.4, "NO REALLY", "#f2b01e", "#1b1b1b")


def floor_words(b: ArenaArea, x: float, y: float, z: float, w: float, h: float, text: str, board: str, ink: str) -> None:
    """Something painted on the ground, to be read by whoever is coming up
    from the south."""
    b.box([x, y + 0.04, z], [w, h, 0.08], board, collide=False, r=[-math.pi / 2.0, 0.0, 0.0],
          decal=sign_decal(text, board, ink, w / h))


def _planter(b: ArenaArea, x: float, z: float, y: float, rng: random.Random) -> None:
    """An old mortar with geraniums in it."""
    cyl(b, x, z, y, y + 1.9, 2.8, "#2c2c34", material="metal")
    cyl(b, x, z, y + 1.9, y + 2.3, 3.2, "#2c2c34", material="metal")
    cyl(b, x, z, y + 2.3, y + 2.5, 2.4, "#5a3a22", collide=False)
    for k in range(5):
        a = k * math.tau / 5.0 + rng.uniform(-0.3, 0.3)
        px, pz = x + math.sin(a) * 0.75, z + math.cos(a) * 0.75
        h = rng.uniform(0.7, 1.3)
        box(b, px - 0.1, px + 0.1, y + 2.4, y + 2.5 + h, pz - 0.1, pz + 0.1, GREEN, collide=False)
        box(b, px - 0.36, px + 0.36, y + 2.5 + h, y + 3.1 + h, pz - 0.36, pz + 0.36, ("#ff4a5a", "#ff8ac0", "#fff0f4")[k % 3],
            collide=False)


# =========================================================== the Proving Ground
SKITTLES = [(0.0, 78.0), (-2.3, 81.2), (2.3, 81.2), (-4.6, 84.4), (0.0, 84.4), (4.6, 84.4), (-6.9, 87.6), (-2.3, 87.6),
            (2.3, 87.6), (6.9, 87.6)]
GUN = (27.0, 63.0, 92.0)                 # how far out, the breech, the muzzle


def _range(isle: Isle) -> None:
    """The Proving Ground: the two ridiculous guns on their plinths looking
    out to sea, the skittle alley between them (the vault door has bowled
    it four hundred times), walls of mattresses to stand behind."""
    b = isle.b
    y = YARD
    gx, g0, g1 = GUN
    for sx in SIDES:
        west = sx < 0
        box(b, sx * (gx - 5.6), sx * (gx + 5.6), y, y + 0.8, g0 + 1.0, 80.0, STONE[0], studs=True)
        # (the guns are drawn by a rig, so they can jump back when they fire;
        # these are what a body meets of them)
        box(b, sx * (gx - 3.6), sx * (gx + 3.6), y + 0.8, y + 4.4, g0 + 2.0, 78.0, WOOD_DARK, alpha=0.0)
        box(b, sx * (gx - 2.7), sx * (gx + 2.7), y + 4.4, y + 9.2, g0, g1, BLACK, alpha=0.0)
        b.rig("pk_grumble" if west else "pk_argument", sx * gx, y + 6.8, g0, side=sx, length=g1 - g0,
              barge_p=(sx * 34.0, SEA_TOP, 176.0), seed=1 if west else 2)
        for k, h in enumerate((1.2, 2.4)):
            box(b, sx * (gx + 5.6 + (1 - k) * 1.4), sx * (gx + 7.0 + (1 - k) * 1.4), y, y + h, 68.0, 74.0, WOOD[k])
        for x in (gx - 7.4, gx + 7.4):
            cyl(b, sx * x, 65.6, y, y + 4.2, 0.4, WOOD_DARK)
        for facing, e in (("z-", -0.25), ("z+", 0.25)):
            words(b, sx * (gx - 7.4), y + 4.4, 65.6 + e * 0.8, 4.6, 2.2, facing, "OLD GRUMBLE" if west else "THE ARGUMENT",
                  "#2a2a32", "#ffd75a")
            words(b, sx * (gx + 7.4), y + 4.4, 65.6 + e * 0.8, 4.6, 2.2, facing, "HOLD YOUR OWN EARS", "#fdf6e4", "#a01c14")
        shot_pile(b, sx * (gx - 8.6), 74.0, y, 4)
        shot_pile(b, sx * (gx + 9.8), 79.0, y, 3)
        for k, (x, z) in enumerate(((gx - 8.8, 69.4), (gx - 9.2, 80.4), (gx + 9.0, 66.4))):
            keg(b, sx * x, z, y, 1.0, BLACK if k == 1 else WOOD[k], GOLD if k == 1 else IRON)
        # mattresses to stand behind, sandbagged
        for x0, x1, z0, z1, h in ((41.0, 48.0, 80.6, 82.0, 3.6), (41.0, 42.4, 74.6, 80.6, 3.6), (12.4, 17.6, 71.6, 72.8, 3.0)):
            mattress(b, sx * x0, sx * x1, y, y + h, z0, z1, "#f2e6cc")
        # a pair of ears for hire
        cyl(b, sx * 45.6, 71.2, y, y + 5.0, 0.5, WOOD_DARK)
        for e in (-1.0, 1.0):
            b.sphere([sx * 45.6 + e * 1.3, y + 4.4, 71.2], [1.5, 1.9, 1.5], CRIMSON if west else COBALT, collide=False)
        box(b, sx * 45.6 - 1.3, sx * 45.6 + 1.3, y + 5.0, y + 5.4, 70.9, 71.5, IRON, material="metal")
        flagpole(b, sx * 48.6, 90.0, y, 18.0, CRIMSON if west else COBALT, seed=5)
    # the skittle alley: a boarded lane with gutters, the pins on their spots
    for k in range(9):
        for i in range(3):
            box(b, -5.4 + i * 3.6, -5.4 + (i + 1) * 3.6, y, y + 0.3, 64.0 + k * 3.0, 67.0 + k * 3.0,
                ("#f0c078", "#e6b46c", "#f6ca86")[(k + i) % 3], studs=True)
    for sx in SIDES:
        box(b, sx * 5.4, sx * 6.4, y, y + 0.12, 64.0, 75.0, "#3a2c24")
        box(b, sx * 6.4, sx * 7.2, y, y + 0.7, 64.0, 75.0, WOOD_DARK)
        for k in range(3):
            floor_words(b, sx * (1.6 + k * 1.3), y + 0.31, 69.6 + k * 1.6, 0.9, 1.6, "^", "#e6b46c", "#7a3a1c")
        box(b, sx * 5.4, sx * 9.4, y, y + 0.3, 75.0, 91.0, "#e6b46c", studs=True)
    with b.detached() as pins:
        for x, z in SKITTLES:
            cyl(b, x, z, y + 0.3, y + 3.0, 2.3, "#fbf6ea")
            cyl(b, x, z, y + 3.0, y + 4.6, 1.7, "#fbf6ea")
            cyl(b, x, z, y + 4.6, y + 5.0, 1.8, CRIMSON, collide=False)
            cyl(b, x, z, y + 4.6, y + 5.6, 1.3, "#fbf6ea")
            b.sphere([x, y + 6.4, z], [1.9, 1.9, 1.9], "#fbf6ea")
    b.dynamic("skittles", pins, on=True)
    # the score
    for x in (-14.6, -9.8):
        cyl(b, x, 89.4, y, y + 7.4, 0.5, WOOD_DARK)
    box(b, -15.4, -9.0, y + 4.0, y + 8.6, 89.2, 89.6, "#1d3a2c")
    words(b, -12.2, y + 6.9, 89.2, 5.8, 2.6, "z-", "DOOR 412 SKITTLES 0", "#1d3a2c", "#fff6dc")
    words(b, -12.2, y + 4.9, 89.2, 5.8, 1.2, "z-", "BEST OF 413", "#1d3a2c", "#ffd75a")
    words(b, -12.2, y + 6.3, 89.6, 5.8, 3.6, "z+", "FOUND A DOOR PLEASE RETURN IT TO THE BANK", "#1d3a2c", "#fff6dc")


# =============================================== the Old Works, and the garden
def _oldworks(isle: Isle) -> None:
    """South-west: the first three mills, each with the date it opened,
    which is also the date it shut.  A few walls of the first one's
    counting house are still up."""
    b = isle.b
    rng = random.Random(5)
    y = YARD
    x0, x1, z0, z1 = -HOUSE[1], -HOUSE[0], HOUSE[2], HOUSE[3]
    char = ("#5a4038", "#4e3630", "#684a40")
    # broken walls: each length its own height
    def ragged(axis: str, at: float, lo: float, hi: float, gaps: Sequence[Tuple[float, float]]) -> None:
        u = lo
        k = 0
        while u < hi - 0.2:
            w = min(2.0, hi - u)
            if not any(a - 0.01 < u + w / 2.0 < c + 0.01 for a, c in gaps):
                h = rng.choice((2.4, 3.6, 4.8, 6.0, 7.6, 5.4))
                r = (u, u + w, at - 0.7, at + 0.7) if axis == "x" else (at - 0.7, at + 0.7, u, u + w)
                box(b, r[0], r[1], y, y + h, r[2], r[3], (BRICK + char)[(k * 3) % 6], studs=True)
            u += w
            k += 1

    ragged("x", z0 + 0.7, x0, x1, [(-95.0, -89.0)])
    ragged("x", z1 - 0.7, x0, x1, [])
    ragged("z", x1 - 0.7, z0 + 1.4, z1 - 1.4, [(27.0, 33.0)])
    ragged("z", x0 + 0.7, z0 + 1.4, z1 - 1.4, [])
    # its chimney, what is left of it
    for k, (w, ya, yb) in enumerate(((4.6, 0.0, 4.0), (4.0, 4.0, 9.0), (3.4, 9.0, 13.0))):
        box(b, x0 + 4.4 - w / 2.0, x0 + 4.4 + w / 2.0, y + ya, y + yb, z1 - 4.6 - w / 2.0, z1 - 4.6 + w / 2.0,
            BRICK[k], studs=True)
    for dx, dz, h in ((-1.0, -1.0, 2.2), (1.0, -1.0, 1.2), (-1.0, 1.0, 0.8)):
        box(b, x0 + 4.4 + dx - 0.7, x0 + 4.4 + dx + 0.7, y + 13.0, y + 13.0 + h, z1 - 4.6 + dz - 0.7, z1 - 4.6 + dz + 0.7,
            BRICK[1])
    b.rig("pk_smoke", x0 + 4.4, y + 14.0, z1 - 4.6, seed=8, thin=1)
    box(b, x0 + 1.4, x1 - 1.4, y, y + 0.1, z0 + 1.4, z1 - 1.4, "#4a3630", collide=False)
    box(b, -91.0, -88.0, y, y + 2.4, 31.6, 33.2, WOOD_DARK)              # the counter, still open
    words(b, -89.5, y + 1.4, 31.6, 2.6, 1.4, "z-", "BACK SOON", "#f2e6cc", "#3a1a14")
    # a sign to each crater
    for k, ((cx, cz, r, _d), text) in enumerate(zip(CRATERS, ("MILL No 1  1701 - 1701", "MILL No 2  1702 - 1702",
                                                             "MILL No 3  1703 - TEATIME"))):
        sx, sz = -(cx - r * 1.02), cz + (r * 1.12 if k == 0 else -r * 1.12)
        yy = floor(b, sx, sz)
        for e in (-1.7, 1.7):
            box(b, sx + e - 0.2, sx + e + 0.2, yy, yy + 4.4, sz - 0.2, sz + 0.2, WOOD_DARK)
        box(b, sx - 2.6, sx + 2.6, yy + 2.0, yy + 4.6, sz - 0.12, sz + 0.12, "#2a2a32")
        for facing, e in (("z-", -0.12), ("z+", 0.12)):
            words(b, sx, yy + 3.3, sz + e, 5.0, 2.4, facing, text, "#2a2a32", "#ffd75a")
        b.rig("pk_smoke", -cx + 1.5, floor(b, -cx + 1.5, cz) + 0.2, cz, seed=k * 5 + 2, thin=1, dark=1)
    # charred posts, a wheel with no mill, bits of number two
    for k, (ax, z, h) in enumerate(((66.0, 34.0, 5.0), (80.4, 41.0, 3.2), (55.6, 66.0, 4.0), (70.6, 60.4, 6.0), (96.0, 52.0, 3.4),
                                    (73.4, 84.0, 4.4), (52.4, 83.0, 2.8))):
        yy = floor(b, -ax, z)
        box(b, -ax - 0.6, -ax + 0.6, yy, yy + h, z - 0.6, z + 0.6, ("#2c2226", "#382a2e")[k % 2])
        box(b, -ax - 0.35, -ax + 0.35, yy + h, yy + h + 0.7, z - 0.35, z + 0.35, "#1e181c")
    b.rig("pk_ember", -74.0, floor(b, -74.0, 47.0), 47.0, r=6.0, seed=1)
    b.rig("pk_ember", -85.0, SEA_TOP, 68.0, r=9.0, seed=2)
    b.rig("pk_crows", -92.0, y + 9.0, 30.0, seed=3)


def _garden(isle: Isle) -> None:
    """South-east: where the overseer lives, in a house with mattresses
    roped all over it; flower beds, a washing line of slippers, and the
    ducks on what used to be mills four, five and six."""
    b = isle.b
    y = YARD
    x0, x1, z0, z1 = HOUSE
    h = 9.4
    t = 1.4
    north = [(89.0, 95.0, y, y + 8.2)]
    west = [(27.0, 33.0, y, y + 8.2)]
    tick = ("#f4f6fb", "#e6eefa", "#fdf4e4")

    def padded(axis: str, at: float, lo: float, hi: float, doors: Sequence[Tuple[float, float, float, float]]) -> None:
        """A wall of mattresses: panels as near four units a side as will go,
        cut round the doors."""
        cuts = sorted({lo, hi} | {v for d in doors for v in d[:2]})
        k = 0
        for a, c in zip(cuts, cuts[1:]):
            n = max(1, int(round((c - a) / 4.0)))
            door = next((d for d in doors if d[0] - 0.01 <= a and c <= d[1] + 0.01), None)
            for i in range(n):
                u0, u1 = a + (c - a) * i / n, a + (c - a) * (i + 1) / n
                for ya, yb in (((door[3], y + h),) if door else ((y, y + h / 2.0), (y + h / 2.0, y + h))):
                    r = (u0, u1, at - t / 2.0, at + t / 2.0) if axis == "x" else (at - t / 2.0, at + t / 2.0, u0, u1)
                    mattress(b, r[0], r[1], ya, yb, r[2], r[3], tick[k % 3])
                    k += 1

    padded("x", z0 + t / 2.0, x0, x1, north)
    padded("x", z1 - t / 2.0, x0, x1, [])
    padded("z", x0 + t / 2.0, z0 + t, z1 - t, west)
    padded("z", x1 - t / 2.0, z0 + t, z1 - t, [])
    # ropes round it, the roof of eiderdowns, a chimney with a cork in it
    for yy in (y + 2.6, y + 7.0):
        for rr in ((x0 - 0.12, 89.0, z0 - 0.12, z0), (95.0, x1 + 0.12, z0 - 0.12, z0), (x0 - 0.12, x1 + 0.12, z1, z1 + 0.12),
                   (x1, x1 + 0.12, z0, z1), (x0 - 0.12, x0, z0, 27.0), (x0 - 0.12, x0, 33.0, z1)):
            box(b, rr[0], rr[1], yy, yy + 0.35, rr[2], rr[3], ROPE, collide=False)
    for k, (inset, c) in enumerate(((-0.8, "#e8564a"), (1.6, "#f2a0a8"), (3.8, "#e8564a"), (5.6, "#f2e6cc"))):
        printed(b, x0 + inset, x1 - inset, y + h + k * 1.2, y + h + (k + 1) * 1.2, z0 + inset, z1 - inset, c, "pk_quilt")
    cyl(b, 96.0, 34.0, y + h + 1.2, y + h + 5.4, 1.8, BRICK[0])
    cyl(b, 96.0, 34.0, y + h + 5.4, y + h + 6.4, 1.4, "#c8a070")
    # inside: a quilted floor, the bath the overseer sleeps in, papers, hats
    printed(b, x0 + t, x1 - t, y, y + 0.3, z0 + t, z1 - t, "#cfe0f6", "pk_quilt")
    box(b, 87.4, 92.6, y + 0.3, y + 2.4, 33.4, 35.4, WHITE)
    box(b, 87.8, 92.2, y + 2.4, y + 2.45, 33.7, 35.1, "#7ad0f0", material="glass", alpha=0.7, collide=False)
    box(b, 95.0, 97.4, y + 0.3, y + 2.8, 27.4, 31.0, WOOD[1])
    box(b, 95.4, 96.6, y + 2.8, y + 3.0, 28.0, 29.6, "#fdf6e4", collide=False)
    b.rig("pk_overseer", 93.0, y + 0.3, 29.4, seed=1)
    words(b, 97.6, y + 6.0, 30.0, 4.6, 2.2, "x-", "QUIET PLEASE", "#fdf6e4", "#a01c14")
    words(b, 92.0, y + 8.85, z0, 4.2, 1.1, "z-", "DUNBLASTIN", "#2f8a4a", "#fff6dc")
    # beds of flowers, a fence along the road, the washing out
    rng = random.Random(9)
    for x, z, w, d in ((80.4, 30.0, 3.0, 9.0), (92.0, 41.0, 11.0, 2.8), (66.4, 33.4, 7.0, 3.0), (71.6, 61.6, 3.0, 5.0)):
        yy = floor(b, x, z)
        box(b, x - w / 2.0, x + w / 2.0, yy, yy + 0.6, z - d / 2.0, z + d / 2.0, "#7a4a2a")
        for k in range(int(w * d / 3.2)):
            px, pz = x + rng.uniform(-w / 2.0 + 0.5, w / 2.0 - 0.5), z + rng.uniform(-d / 2.0 + 0.5, d / 2.0 - 0.5)
            hh = rng.uniform(0.8, 2.0)
            box(b, px - 0.09, px + 0.09, yy + 0.6, yy + 0.6 + hh, pz - 0.09, pz + 0.09, GREEN, collide=False)
            box(b, px - 0.36, px + 0.36, yy + 0.6 + hh, yy + 1.1 + hh, pz - 0.36, pz + 0.36,
                ("#ff5a6a", "#ffd23a", "#ff9ad0", "#ffffff", "#7a8aff")[k % 5], collide=False)
    for k in range(6):
        x = 65.0 + k * 2.4
        if 71.0 < x < 77.0:
            continue
        box(b, x - 0.9, x + 0.9, y, y + 2.2, 24.6, 24.9, WHITE)
    for e, z in ((0, 42.6), (1, 54.0)):
        xx = 97.4
        yy = floor(b, xx, z)
        cyl(b, xx, z, yy, YARD + 7.0, 0.5, WOOD_DARK)
    b.rig("pk_washing", 97.4, YARD + 6.6, 42.6, q=[97.4, YARD + 6.6, 54.0])
    # the ponds, and a sign to each
    for k, ((cx, cz, r, _d), text) in enumerate(zip(CRATERS, ("FORMERLY MILL No 4", "FORMERLY MILL No 5", "FORMERLY MILL No 6"))):
        sx, sz = cx - r * 1.02, cz + (r * 1.12 if k == 0 else -r * 1.12)
        yy = floor(b, sx, sz)
        for e in (-1.7, 1.7):
            box(b, sx + e - 0.2, sx + e + 0.2, yy, yy + 4.4, sz - 0.2, sz + 0.2, WHITE)
        box(b, sx - 2.6, sx + 2.6, yy + 2.0, yy + 4.6, sz - 0.12, sz + 0.12, "#2f8a4a")
        for facing, e in (("z-", -0.12), ("z+", 0.12)):
            words(b, sx, yy + 3.3, sz + e, 5.0, 2.4, facing, text, "#2f8a4a", "#fff6dc")
    b.rig("pk_ducks", 85.0, SEA_TOP + 0.1, 68.0, r=7.0, n=5, seed=1)
    b.rig("pk_ducks", 62.0, SEA_TOP + 0.1, 74.0, r=5.0, n=3, seed=7)
    for x, z, s in ((80.4, 56.6, 1.0), (96.4, 62.4, 1.2), (52.6, 66.4, 0.9), (75.0, 82.0, 1.1)):
        yy = floor(b, x, z)
        cyl(b, x, z, yy, yy + 5.0 * s, 1.5 * s, WOOD[0])
        for k, (w, ya) in enumerate(((6.4, 4.2), (5.0, 6.6), (3.0, 8.8))):
            box(b, x - w * s / 2.0, x + w * s / 2.0, yy + ya * s, yy + (ya + 2.4) * s, z - w * s / 2.0, z + w * s / 2.0,
                ("#4aa83e", "#56b84a", "#64c858")[k])


# ================================================================= the shores
def _shore(isle: Isle) -> None:
    """The south beach: every door the bank has had, lying where it stopped
    rolling; palms, rocks, a rowing boat full of kegs."""
    b = isle.b
    rng = isle.rng
    doors = [(-7.6, 95.0, 0.0), (6.8, 97.4, 1.0), (-3.2, 100.8, 0.0), (12.0, 101.6, 1.0), (-14.0, 100.4, 1.0)]
    for k, (x, z, _t) in enumerate(doors):
        yy = max(floor(b, x + dx, z + dz) for dx in (-2.0, 2.0) for dz in (-2.0, 2.0))
        cyl(b, x, z, yy - 0.8, yy + 0.55, 9.6, ("#8a7a5a", "#7a828c", "#94663a")[k % 3], material="metal")
        cyl(b, x, z, yy + 0.55, yy + 0.7, 7.0, ("#6a5c44", "#5e666e", "#7a5230")[k % 3], material="metal", collide=False)
        for q in range(3):
            b.box([x, yy + 0.8, z], [0.5, 0.3, 5.0], GOLD if k < 2 else "#a8843a", collide=False, material="metal",
                  r=[0.0, q * math.pi / 3.0 + k, 0.0])
        for q in range(4):
            a = q * 1.7 + k
            b.box([x + math.sin(a) * 3.8, yy + 0.7, z + math.cos(a) * 3.8], [0.6, 0.35, 0.6], "#e8f0e0", collide=False,
                  r=[0.0, a, 0.0])
    # ... and all the ones before those, on the bottom, where it is shallow
    # enough to walk on them
    for k, (x, z) in enumerate(((-19.0, 107.0), (-8.0, 107.6), (4.0, 107.0), (15.6, 108.2), (-13.4, 116.8), (-1.6, 117.4), (10.0, 117.0),
                                (26.0, 112.6), (-28.6, 113.4))):
        h = 0.9 + 0.07 * (k % 4)
        cyl(b, x, z, SEABED, SEABED + h, 9.6, ("#6a7a72", "#5e6e78", "#7a7058")[k % 3], material="metal")
        for q in range(3):
            b.box([x, SEABED + h + 0.1, z], [0.5, 0.3, 5.0], "#a8903a", collide=False, material="metal", r=[0.0, q * math.pi / 3.0 + k, 0.0])
    for sx in SIDES:
        for x, z in ((24.0, 94.0), (46.0, 95.0), (66.0, 92.0), (84.0, 88.4)):
            isle.palm(sx * x, z, floor(b, sx * x, z), rng.uniform(12.0, 16.0))
        for x, z, w in ((33.0, 98.5, 4.6), (56.0, 96.0, 5.4), (76.0, 90.4, 4.4), (100.4, 47.0, 4.2), (101.6, 62.0, 4.8)):
            yy = floor(b, sx * x, z)
            _stack(b, sx * x, z, w, w * 0.8, yy + rng.uniform(2.0, 4.6), int(x) % 3, base=yy)
        b.rig("pb_crabs", sx * 30.0, 1.6, 93.4, q=[sx * 52.0, 1.6, 93.0], n=3, seed=int(sx + 4), colour="#ff7a3a")
    # a boat drawn up, with kegs in it
    bx, bz = 38.4, 96.4
    yy = floor(b, bx, bz)
    box(b, bx - 1.8, bx + 1.8, yy, yy + 1.5, bz - 4.4, bz + 4.4, COBALT)
    box(b, bx - 1.5, bx + 1.5, yy + 1.5, yy + 1.6, bz - 4.0, bz + 4.0, WOOD[2], collide=False)
    for z in (-2.4, 0.2, 2.6):
        keg(b, bx, bz + z, yy + 1.5, 0.8, WOOD[1])
    box(b, -bx - 1.8, -bx + 1.8, yy, yy + 1.5, bz - 4.4, bz + 4.4, CRIMSON)
    box(b, -bx - 1.5, -bx + 1.5, yy + 1.5, yy + 1.6, bz - 4.0, bz + 4.0, WOOD[2], collide=False)
    for z in (-2.4, 0.2, 2.6):
        keg(b, -bx, bz + z, yy + 1.5, 0.8, WOOD[1])


def _ropeway(isle: Isle) -> None:
    """The overseer's rope railway: from a stage on each wharf over a pylon
    in the yard to the towers of the fort, buckets of powder going round it
    all day over everybody's heads."""
    b = isle.b
    stops = []
    for sx in SIDES:
        for (x, z), base, top, w in (((104.2, 28.6), QUAY, 21.0, 0.0), ((78.0, 22.4), YARD, 33.0, 2.2),
                                     ((44.0, 16.0), FORT + 9.2, 40.0, 1.3)):
            cx = sx * x
            if w > 0:
                for e in (-1.0, 1.0):
                    for f in (-1.0, 1.0):
                        rod(b, (cx + e * w, base, z + f * w), (cx + e * 0.5, top - 1.0, z + f * 0.5), 0.55, WOOD_DARK)
                box(b, cx - 0.5, cx + 0.5, base, top - 1.0, z - 0.5, z + 0.5, WOOD_DARK)
                if w > 2.0:
                    box(b, cx - w - 0.4, cx + w + 0.4, base, base + 1.0, z - w - 0.4, z + w + 0.4, STONE[1], studs=True)
                    mattress(b, cx - 0.9, cx + 0.9, base + 1.0, base + 4.0, z - 0.9, z + 0.9)
            else:
                box(b, cx - 0.7, cx + 0.7, base, top - 1.0, z - 0.7, z + 0.7, WOOD_DARK)
            box(b, cx - 0.6, cx + 0.6, top - 1.0, top - 0.3, z - 3.0, z + 3.0, WOOD[1])
            for e in (-2.4, 2.4):
                b.cyl([cx, top + 0.1, z + e], [1.5, 0.5, 1.5], IRON, material="metal", collide=False,
                      r=[math.pi / 2.0, 0.0, 0.0])
            stops.append((sx * x, top + 0.9, z))
    stops.sort()
    b.rig("pk_ropeway", 0.0, 34.0, 18.0, stops_path=way(b, stops), gap=4.8)


def _backdrop(isle: Isle) -> None:
    """Out of reach: the volcano the whole point is a splinter of, other
    red islands, the rocks off the cliffs."""
    b = isle.b
    rng = random.Random(77)
    # the volcano: three slopes, each steeper than the one under it, a
    # broken rim, runnels of lava down the side that faces the island
    vx, vz = 34.0, -430.0
    for r, h, colour in ((250.0, 96.0, "#8a3a2c"), (168.0, 150.0, "#a24632"), (104.0, 186.0, "#7a2f26")):
        b.cone([vx, h / 2.0 - 8.0, vz], [r * 2.0, h, r * 2.0], colour, collide=False)
    top = 150.0
    for k in range(9):
        a = k * math.tau / 9.0 + 0.2
        h = 16.0 + (k * 5 % 4) * 4.0
        b.box([vx + math.sin(a) * 19.0, top + h / 2.0 - 12.0, vz + math.cos(a) * 19.0], [15.0, h, 11.0],
              ("#6a2a22", "#7a3228", "#5e241e")[k % 3], collide=False, r=[0.0, a, 0.0])
    b.cyl([vx, top + 0.0, vz], [36.0, 14.0, 36.0], "#5e241e", collide=False)
    b.cyl([vx, top + 7.2, vz], [30.0, 1.0, 30.0], "#ff8a2a", material="neon", collide=False)
    for k, (dx, y0, y1, w) in enumerate(((-9.0, 60.0, 146.0, 4.0), (4.0, 34.0, 148.0, 5.4), (15.0, 78.0, 144.0, 3.4))):
        lean = math.atan2(104.0, 186.0)
        length = (y1 - y0) / math.cos(lean)
        mid = (y0 + y1) / 2.0
        out = 104.0 * (1.0 - (mid + 8.0) / 186.0) + 0.6
        b.box([vx + dx, mid, vz + out], [w, length, 1.6], "#ff7a1e", material="neon", collide=False, r=[-lean, 0.0, 0.0])
    lean = math.atan2(168.0, 150.0)
    for k, (dx, y0, y1, w, c) in enumerate(((-11.0, 84.0, 108.0, 5.0, "#ff6a1a"), (-14.0, 62.0, 86.0, 4.0, "#e04a1c"),
                                            (5.0, 76.0, 108.0, 6.6, "#ff6a1a"), (9.0, 48.0, 78.0, 6.0, "#e04a1c"),
                                            (17.0, 92.0, 108.0, 4.2, "#ff6a1a"))):
        mid = (y0 + y1) / 2.0
        b.box([vx + dx, mid, vz + 168.0 * (1.0 - (mid + 8.0) / 150.0) + 0.6], [w, (y1 - y0) / math.cos(lean), 1.6], c,
              material="neon", collide=False, r=[-lean, 0.0, 0.0])
    b.rig("pk_volcano", vx, top + 6.0, vz, r=16.0)
    for k in range(9):
        a = math.pi + k * 0.33 - 1.3
        d = 300.0 + rng.uniform(0.0, 260.0)
        x, z = math.sin(a) * d * 1.3, math.cos(a) * d
        if abs(x - vx) < 220.0 and z < -240.0:
            continue
        w, top = rng.uniform(60.0, 150.0), rng.uniform(14.0, 44.0)
        _far(b, x, z, w, w * rng.uniform(0.5, 0.8), top, k)
    for x, z, w, top in ((-420.0, 60.0, 120.0, 34.0), (460.0, -40.0, 140.0, 46.0), (380.0, 330.0, 90.0, 22.0),
                         (-330.0, 380.0, 110.0, 30.0), (-60.0, 560.0, 90.0, 18.0)):
        _far(b, x, z, w, w * 0.6, top, int(top))


def _far(b: ArenaArea, x: float, z: float, w: float, d: float, top: float, k: int) -> None:
    y = -5.0
    n = 4
    for j in range(n):
        h = (top + 5.0) / n
        s = 1.0 - j * 0.17
        b.box([x + j * 2.0, y + h / 2.0, z], [w * s, h, d * s], ("#a83c2c", "#c85a36", "#f0c088", "#98362a")[(j + k) % 4],
              collide=False)
        y += h


# ================================================================= the fuses
class Tops:
    """The solid tops of everything laid so far, in buckets: many heights
    asked for at once (the fuse lines, the door's way down) come out of it."""

    def __init__(self, b: ArenaArea):
        self.cells: Dict[Tuple[int, int], List[Tuple[float, float, float, float, float]]] = {}
        for part in b.parts[b.start:]:
            if not part.get("col") or "r" in part:
                continue
            px, py, pz = part["p"][0] - b.ox, part["p"][1], part["p"][2] - b.oz
            sx, sy, sz = part["s"]
            if part.get("t") == "cyl":
                sx, sz = sx * 0.86, sz * 0.86
            entry = (px - sx / 2.0, px + sx / 2.0, pz - sz / 2.0, pz + sz / 2.0, py + sy / 2.0)
            for i in range(int(math.floor(entry[0] / 8.0)), int(math.floor(entry[1] / 8.0)) + 1):
                for j in range(int(math.floor(entry[2] / 8.0)), int(math.floor(entry[3] / 8.0)) + 1):
                    self.cells.setdefault((i, j), []).append(entry)

    def at(self, x: float, z: float, below: float) -> float:
        best = SEA_TOP
        for x0, x1, z0, z1, top in self.cells.get((int(math.floor(x / 8.0)), int(math.floor(z / 8.0))), ()):
            if x0 <= x <= x1 and z0 <= z <= z1 and best < top <= below:
                best = top
        return best


def trace(tops: Tops, points: Sequence[Sequence[float]], lift: float = 0.22) -> List[List[float]]:
    """A line over the ground through ``points`` (each [x, about how high,
    z]): up every step it meets, with only the corners kept."""
    raw: List[List[float]] = []
    for (ax, ay, az), (cx, cy, cz) in zip(points, points[1:]):
        length = math.hypot(cx - ax, cz - az)
        n = max(1, int(length / 0.5))
        ux, uz = (cx - ax) / max(length, 1e-6), (cz - az) / max(length, 1e-6)
        for i in range(n + (1 if (cx, cz) == (points[-1][0], points[-1][2]) else 0)):
            f = i / float(n)
            x, z, about = ax + (cx - ax) * f, az + (cz - az) * f, ay + (cy - ay) * f
            y = max(tops.at(x + ux * d, z + uz * d, about + 2.2) for d in (-0.45, 0.0, 0.45))
            raw.append([x, y + lift, z])

    def keep(lo: int, hi: int, out: List[int]) -> None:
        """The points that a straight line from lo to hi misses."""
        a, c = raw[lo], raw[hi]
        n = math.dist(a, c) or 1e-6
        worst, at = 0.0, -1
        for i in range(lo + 1, hi):
            f = max(0.0, min(1.0, sum((raw[i][q] - a[q]) * (c[q] - a[q]) for q in range(3)) / (n * n)))
            d = math.dist(raw[i], [a[q] + (c[q] - a[q]) * f for q in range(3)])
            if d > worst:
                worst, at = d, i
        if worst > 0.42:
            keep(lo, at, out)
            out.append(at)
            keep(at, hi, out)

    out: List[int] = [0]
    keep(0, len(raw) - 1, out)
    out.append(len(raw) - 1)
    return [[round(v, 2) for v in raw[i]] for i in out]


def _fuse_keg(b: ArenaArea, key: str, x: float, y: float, z: float) -> None:
    """One of the kegs along a line: a switchable solid, so it can go up."""
    with b.detached() as parts:
        cyl(b, x, z, y, y + 3.2, 2.6, "#23232b")
        for h in (0.4, 2.5):
            cyl(b, x, z, y + h, y + h + 0.34, 2.74, GOLD, material="metal", collide=False)
        cyl(b, x, z, y + 1.25, y + 2.1, 2.68, CRIMSON, collide=False)
        cyl(b, x, z, y + 3.2, y + 3.34, 1.9, "#3a3a44", collide=False)
    b.dynamic(key, parts, on=True, group="kegs")


def _brazier(b: ArenaArea, x: float, z: float, y: float) -> None:
    """Where the slow-match burns: a tripod with an iron basket."""
    cyl(b, x, z, y, y + 0.5, 3.0, STONE_DARK)
    cyl(b, x, z, y + 0.5, y + 3.0, 0.7, IRON, material="metal")
    cyl(b, x, z, y + 3.0, y + 3.9, 2.0, IRON, material="metal")


def _mortar(b: ArenaArea, x: float, z: float, y: float, sx: float, text: str, other: str) -> None:
    """A mortar for volunteers: a bowl to step into, open on its south side."""
    iron = "#2c2c36"
    box(b, x - 4.2, x + 4.2, y, y + 0.5, z - 4.2, z + 4.2, STONE[0], studs=True)
    cyl(b, x, z, y + 0.5, y + 0.62, 5.6, "#4a4a56", material="metal", collide=False)
    for r in ((x - 4.0, x - 2.9, z - 4.0, z + 3.2), (x + 2.9, x + 4.0, z - 4.0, z + 3.2), (x - 2.9, x + 2.9, z - 4.0, z - 2.9)):
        box(b, r[0], r[1], y + 0.5, y + 3.3, r[2], r[3], iron, material="metal")
        box(b, r[0] - 0.15, r[1] + 0.15, y + 3.3, y + 3.8, r[2] - 0.15, r[3] + 0.15, GOLD, material="metal")
    for e in (-1.0, 1.0):
        box(b, x + e * 3.45 - 0.75, x + e * 3.45 + 0.75, y + 0.5, y + 4.3, z + 3.2, z + 4.2, iron, material="metal")
    box(b, x - 3.0, x + 3.0, y + 5.4, y + 7.8, z - 3.7, z - 3.3, "#fdf6e4")
    for e in (-2.6, 2.6):
        box(b, x + e - 0.2, x + e + 0.2, y + 3.8, y + 5.4, z - 3.7, z - 3.3, WOOD_DARK)
    words(b, x, y + 6.6, z - 3.3, 5.8, 2.2, "z+", text, "#fdf6e4", "#a01c14")
    words(b, x, y + 6.6, z - 3.7, 5.8, 2.2, "z-", other, "#fdf6e4", "#a01c14")


# where each line starts, which way it goes, and the kegs beside it: given
# for the east half as (x, about how high, z)
YARD_LINE = [(90.0, YARD, 20.4), (90.0, YARD, 15.0), (57.0, YARD, 15.0), (57.0, YARD, 60.0), (0.0, YARD, 60.0),
             (0.0, YARD, 56.0), (0.0, MID, 48.0), (0.0, MID, 42.0), (0.0, HIGH, 34.0), (0.0, HIGH, 30.0), (0.0, FORT, 20.0),
             (0.0, FORT, -8.0)]
YARD_KEGS = [(85.0, YARD, 21.0), (67.0, YARD, 9.4), (62.8, YARD, 27.4), (51.6, YARD, 41.4), (62.8, YARD, 53.6),
             (41.6, YARD, 54.4), (15.4, YARD, 53.8), (6.6, FORT, 15.4)]
CAVE_LINE = [(0.0, 11.6, -98.4), (0.0, 11.6, -95.0), (0.0, 2.0, -62.0), (0.0, 2.0, -58.0), (5.3, CAVE, -52.0),
             (5.3, CAVE, -31.0), (4.0, CAVE, -14.0), (5.8, CAVE, -5.0), (8.0, CAVE, -5.0), (22.0, 12.4, -5.0),
             (24.0, 12.4, -5.0), (24.0, 12.4, 1.0), (22.0, 12.4, 1.0), (8.0, FORT, 1.0), (0.0, FORT, 1.0), (0.0, FORT, -8.0)]
CAVE_KEGS = [(6.8, 8.0, -80.0), (6.8, 4.0, -64.0), (-5.8, CAVE, -47.0), (9.8, CAVE, -10.0), (6.6, FORT, 8.8)]


def _fuses(isle: Isle) -> None:
    """The three fuse lines (the one from the basin divides under the
    rock, so it is laid twice), their kegs, their braziers; the mortars; and
    everything the rules want to know of the vault."""
    b = isle.b
    tops = Tops(b)
    lines = []
    n = 0
    for name, sx, points, kegs in (("the west line", -1.0, YARD_LINE, YARD_KEGS), ("the east line", 1.0, YARD_LINE, YARD_KEGS),
                                   ("the basin line", -1.0, CAVE_LINE, CAVE_KEGS), ("the basin line", 1.0, CAVE_LINE, CAVE_KEGS)):
        path = trace(tops, [(sx * x, y, z) for x, y, z in points])
        mine = []
        for x, about, z in kegs:
            y = tops.at(sx * x, z, about + 2.2)
            _fuse_keg(b, "keg_%d" % n, sx * x, y, z)
            mine.append([round(sx * x, 2), round(y, 2), z, n])
            n += 1
        lines.append({"name": name, "side": "red" if sx < 0 else "blue", "pts": path, "kegs": mine})
    braziers = []
    for x, about, z in ((-93.6, YARD, 20.8), (93.6, YARD, 20.8), (-7.4, 11.6, -98.0), (7.4, 11.6, -98.0)):
        y = tops.at(x, z, about + 2.2)
        _brazier(b, x, z, y)
        braziers.append([x, round(y, 2), z, (0, 1, 2, 3)[len(braziers)]])
    mortars = []
    for sx in SIDES:
        # up from the range to the court, home from the court to the wharf
        for (x, y, z), (tx, ty, tz), seconds, text, other, kind in (
                ((43.0, YARD, 69.0), (31.0, FORT + 1.2, 10.0), 2.05, "VOLUNTEERS THIS WAY UP", "NOT THIS SIDE", "up"),
                ((40.6, FORT, 2.0), (105.4, QUAY + 1.2, 22.0), 2.2, "VOLUNTEERS THIS WAY HOME", "NOT THIS SIDE", "home")):
            _mortar(b, sx * x, z, y, sx, text, other)
            mattress(b, sx * tx - 3.8, sx * tx + 3.8, ty - 1.2, ty, tz - 3.4, tz + 3.4)
            plaque_down(b, sx * tx, ty, tz, 5.6, "pk_bullseye")
            mortars.append({"p": [sx * x, y + 0.5, z], "to": [sx * tx, ty, tz], "t": seconds, "kind": kind,
                            "side": "red" if sx < 0 else "blue"})
    b.rig("pk_mortars", 0.0, FORT, 30.0, bowls=[b.at(*m["p"]) + [m["kind"]] for m in mortars])
    roll = trace(tops, [(0.0, FORT, -8.0), (0.0, FORT, 20.0), (0.0, HIGH, 30.0), (0.0, HIGH, 34.0), (0.0, MID, 42.0),
                        (0.0, MID, 48.0), (0.0, YARD, 56.0), (0.0, YARD, 90.0), (0.0, 1.6, 93.0), (0.0, 0.2, 97.0),
                        (0.0, SEA_TOP, 102.0), (0.0, SEA_TOP, 118.0)], lift=0.0)
    y = FORT + 0.16
    b.extra["fuse"] = {
        "lines": lines, "braziers": braziers, "mortars": mortars, "roll": roll,
        "door": [0.0, FORT + 5.4, CHEST[3] + 0.7], "front": CHEST[3],
        "vault": [VAULT[0], VAULT[1], VAULT[2], CHEST[3], FORT - 0.5, 36.2],
        "inside": [[0.0, y, -19.0], [-4.6, y, -22.0], [4.6, y, -22.0], [0.0, y, -25.6], [-4.8, y, -27.6], [4.8, y, -27.6]],
        "rain": [[x * s, z] for s in (-1.0, 1.0) for x, z in (
            (12.0, 9.0), (18.0, 7.0), (36.0, 9.0), (39.0, -10.0), (14.0, 26.0), (30.0, 32.0), (42.0, 26.0), (20.0, 44.0),
            (33.0, 38.0), (45.0, 43.0), (14.0, 59.0), (34.0, 59.0), (58.0, 24.0), (55.0, 3.0), (54.0, -28.0), (68.0, -32.6))],
        "wait": [[x * s, FORT, z] for s in (-1.0, 1.0) for x, z in ((12.0, 9.0), (17.0, 8.0), (22.0, 9.0), (30.0, 3.0))],
    }


def plaque_down(b: ArenaArea, x: float, y: float, z: float, w: float, decal: str) -> None:
    """A decal lying on top of something, facing the sky."""
    b.box([x, y + 0.04, z], [w, w, 0.08], WHITE, collide=False, r=[-math.pi / 2.0, 0.0, 0.0], decal=decal)


# ================================================================== treasure
def _treasure(isle: Isle) -> None:
    b = isle.b
    names = {-1.0: ("the first crater", "the second crater", "behind the kilns", "Saint Barbara's chapel", "the fort's alley",
                    "the beach", "under the trestle", "the hot springs", "the works' square"),
             1.0: ("the small pond", "the big pond", "behind the Fuse House", "Saint Barbara's chapel", "the fort's alley",
                   "the beach", "under the trestle", "the hot springs", "the works' square")}
    for sx in SIDES:
        for (x, z, below), name in zip(((74.0, 47.0, 9.0), (85.0, 68.0, 9.0), (66.0, -98.6, 17.0), (37.0, -6.6, 3.0),
                                        (39.6, -26.0, 25.0), (21.0, 95.4, 3.0), (55.6, -39.0, 11.0), (23.0, -98.0, 13.0),
                                        (62.4, -4.4, 5.0)), names[sx]):
            isle.dig(sx * x, floor(b, sx * x, z, below), z, name)
    isle.dig(0.0, floor(b, 0.0, 6.6, 3.0), 6.6, "before the organ")
    for sx in SIDES:
        west = sx < 0
        for x, z, below, kind, name in (
                (74.0, -50.0, 11.0, "bar", "the mill floor" if west else "the cooperage"),
                (74.6, -41.0, 25.0, "any", "the mill's roof" if west else "the cooperage roof"),
                (87.0, -58.6, 25.0, "any", "the mill's roof" if west else "the cooperage roof"),
                (82.0, -89.6, 17.0, "bar", "the cold kiln" if west else "the Fuse House"),
                (60.0, -76.0, 17.0, "any", "the kilns" if west else "the spools"),
                (95.4, -90.0, 17.0, "any", "the aqueduct" if west else "the keg rail"),
                (34.0, -26.8, 10.0, "bar", "the gallery"),
                (14.0, -26.8, 10.0, "any", "the gallery"),
                (26.0, -13.0, 2.0, "any", "the nave"),
                (40.0, -27.0, 2.0, "gem", "the north aisle"),
                (24.0, -1.0, 13.0, "any", "the cathedral stairs"),
                (82.0, 0.4, 4.0, "bar", "the magazine" if west else "the pepper store"),
                (80.0, -3.0, 14.0, "any", "the magazine's roof" if west else "the pepper store's roof"),
                (56.0, -13.8, 5.0, "any", "the works' road"),
                (104.0, 14.6, 3.0, "any", "the wharf"),
                (40.0, -50.6, 25.0, "any", "behind the strongbox"),
                (17.0, 31.0, 17.0, "any", "the upper terrace"),
                (40.0, 45.0, 11.0, "any", "the lower terrace"),
                (33.0, 71.0, 13.5, "bar", "the big gun"),
                (44.4, 78.0, 4.0, "any", "behind the mattresses"),
                (62.0, 74.0, 9.0, "gem", "the third crater" if west else "the far pond"),
                (92.0, 28.6, 4.0, "bar", "the ruin" if west else "the mattress house"),
                (54.0, 91.0, 3.0, "any", "the beach"),
                (30.0, -78.0, 13.0, "any", "the brimstone"),
                (17.0, -58.0, 4.0, "any", "the brimstone")):
            isle.loot(sx * x, floor(b, sx * x, z, below), z, kind, name)
    isle.loot(0.0, floor(b, 0.0, 88.9, 4.0), 90.2, "any", "the skittle alley")
    isle.loot(0.0, RIM + 6.4, -24.0, "bar", "the lid of the strongbox")


# ====================================================================== life
def _life(isle: Isle) -> None:
    """Everybody in slippers: kegs rolled along the quilts, the tiptoers,
    the sweepers; the volunteers going over; gulls, the surf, the wind."""
    b = isle.b
    # the wind goes round in circles over the craters, and over the garden
    b.rig("pk_devil", -78.0, YARD + 0.4, 62.0, what="dust", r=17.0, seed=1)
    b.rig("pk_devil", 78.0, YARD + 0.4, 56.0, what="petals", r=15.0, seed=3)
    # customers of the bank, waiting for it to open
    b.rig("pk_queue", -9.6, FORT, 6.2, seed=1)
    for sx in SIDES:
        s = 0 if sx < 0 else 10
        b.rig("pk_roller", sx * 88.0, YARD + 0.35, -12.0, seed=s + 1,
              walk_path=way(b, [(sx * 94.0, YARD + 0.35, -12.0), (sx * 53.0, YARD + 0.35, -12.0), (sx * 53.0, YARD + 0.35, -16.0),
                                (sx * 94.0, YARD + 0.35, -16.0)]))
        b.rig("pk_roller", sx * 60.0, YARD + 0.35, 40.0, seed=s + 4,
              walk_path=way(b, [(sx * 59.0, YARD + 0.35, 22.0), (sx * 59.0, YARD + 0.35, 58.0), (sx * 55.0, YARD + 0.35, 58.0),
                                (sx * 55.0, YARD + 0.35, 22.0)]))
        b.rig("pk_tiptoe", sx * 70.0, MID + 0.35, -32.0, seed=s + 2,
              walk_path=way(b, [(sx * 52.0, MID + 0.35, -32.0), (sx * 88.0, MID + 0.35, -32.0)]))
        b.rig("pk_tiptoe", sx * 44.0, FORT, -20.0, seed=s + 6,
              walk_path=way(b, [(sx * 41.4, FORT, -50.0), (sx * 41.4, FORT, -8.0)]))
        b.rig("pk_sweeper", sx * 106.0, QUAY, -4.0, seed=s + 3, face=-sx * math.pi / 2.0)
        b.rig("rr_surf", sx * 66.0, SEA_TOP + 0.3, 102.0, w=90.0, yaw=0.0)
        b.rig("pk_windsock", sx * 86.0, YARD + 10.0, 4.0, seed=s)
    box(b, -48.4, -44.6, YARD, YARD + 2.6, 85.0, 89.2, WOOD_DARK, alpha=0.0)
    b.rig("pk_volunteer", -46.5, YARD, 87.0, down_p=[-30.0, SEA_TOP, 176.0], seed=1)
    b.rig("rr_gulls", 0.0, 44.0, 96.0, r=46.0, n=6, seed=3)
    b.rig("rr_gulls", -120.0, 30.0, -30.0, r=30.0, n=4, seed=8)
    b.rig("rr_gulls", 120.0, 30.0, -30.0, r=30.0, n=4, seed=12)
    b.rig("pb_whale", 120.0, SEA_TOP, 330.0, r=50.0, seed=2)


def _meta(isle: Isle) -> None:
    b = isle.b
    for x, z, name in ((-SHIP_X, 0.0, "the Scarlet Queen"), (SHIP_X, 0.0, "the Blue Marlin"), (0.0, -28.0, "the strongbox"),
                       (0.0, 6.0, "the fort"), (-75.0, -48.0, "the wheel mill"), (75.0, -48.0, "the cooperage"),
                       (-66.0, -86.0, "the kilns"), (66.0, -86.0, "the Fuse House"), (0.0, -78.0, "the Brimstone Basin"),
                       (0.0, 70.0, "the Proving Ground"), (-78.0, 60.0, "the Old Works"), (78.0, 60.0, "the overseer's garden"),
                       (-82.0, 0.0, "the magazine"), (82.0, 0.0, "the pepper store"), (0.0, 94.0, "the beach")):
        b.landmark(x, z, name)
    b.camera(-132.0, 24.0, 46.0, -30.0, 18.0, -20.0)
    b.camera(0.0, 34.0, 112.0, 0.0, 22.0, -10.0)
    b.camera(126.0, 34.0, 60.0, 40.0, 14.0, -20.0)
    b.camera(-38.0, 13.0, -6.0, 30.0, 8.0, -18.0)
    b.extra.update({"twist": "fuse", "fuse_every": [40.0, 54.0], "fuse_for": 60.0, "warn": 6.0, "accent": "#ffb52a",
                    "twist_line": "the lit fuse"})


def build(b: ArenaArea) -> None:
    rng = random.Random(0x9A17)
    isle = Isle(b, rng)
    _sea(isle)
    _reefs(isle)
    _strata(b)
    _wharf(isle)
    _roads(isle)
    _yards(isle)
    _halls(isle)
    _wheels(isle)
    _kilns(isle)
    _fusehouse(isle)
    _basin(isle)
    _fort(isle)
    _strongbox(isle)
    _vault(isle)
    _cathedral(isle)
    _south(isle)
    _range(isle)
    _oldworks(isle)
    _garden(isle)
    _shore(isle)
    _ropeway(isle)
    _backdrop(isle)
    isle.idol(0.0, LID, -28.0, colour=PLATE[2])
    _fuses(isle)
    _treasure(isle)
    _life(isle)
    galleon(isle, "red", 0.0)
    galleon(isle, "blue", 0.0)
    _meta(isle)
