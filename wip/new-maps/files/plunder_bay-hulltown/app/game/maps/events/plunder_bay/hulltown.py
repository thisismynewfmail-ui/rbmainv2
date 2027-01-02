"""Hulltown: a pirate city built entirely out of wrecked ships.  A century of
storms threw them onto one rock, wreck on wreck, and people moved into
every one: hulls on their keels are houses, their decks the streets on top
of them; hulls on their heads are roofs; a hull stood on her stern is a
tower; sterns with their windows lit are shops and town halls; bows jut out
over the alleys, masts are bridges.  It is the blue hour, the rain has just
gone, every plank is wet and a thousand lanterns are swaying.

Layout (north is -z; the Scarlet Corsairs' ship off the west quay, the
Azure Buccaneers' off the east).  The city is a stack of ships four decks
high on the quays, with the bilges of the lowest ones joined up below::

    y  52  the great ship's crow's nest
    y  42  the court's galleries, the STERN WALK and the PLANK; the MAST
           FOREST's yards out to the Sisters' tops and the UPRIGHT CITIZENS
    y  32  the poop, the COURT OF PIRATES in the great stern (the idol on
           the judge's bench under the stained glass), the terrace round the
           Drop; the decks of the TWO SISTERS, their bows out over the quays
    y  22  the SAIL LOFT round the market's well; the Sisters' holds, which
           the streets run through; Washing Row, the balcony
    y  12  KEEL ALLEY west and east; FIGUREHEAD SQUARE; the ROPE MARKET and
           the ropewalk inside; the tattooist, the wig shop for one-eyed
           parrots, the notary, the hook and leg maker
    y   2  the quays, the Strand; the UPSIDE-DOWN TAVERN (west) and the
           CANNON FOUNDRY (east) under two capsized galleons
    y  -1  the BILGES: the Great Bilge and its Moon Pool, two holds a side,
           Ballast Row, the water gate south, the keelson walk north
    y  -8  the floors of the dry docks, a culvert from each into the Bilges

    z -118         the careening beach: THE RIBS
    z  -74  [dry dock] | tower  washing row  tower | [dry dock]
   SCARLET             |   ropewalk   ropewalk     |              BLUE
    QUEEN   great stair > K.A. > MARKET ( DROP ) MARKET < K.A. < great stair  MARLIN
    z  +36  [ tavern ] |  the balcony, the stairs  | [ foundry ]
    z  +64             |    FIGUREHEAD SQUARE      |
    z  +80  ~~~~~~~~~~~~~ the Strand, the water gate ~~~~~~~~~~~~
    z +102  shot tower ===  THE PRISON HULK  === harbour light

The halves are mirror images in everything solid; whose shop it is, whose
colours a wreck still flies and what is on the slates is not.

The Drop is the quick way home for whoever dares it: a hatch in the terrace
under the Plank, straight down through the market into the Moon Pool.

The twist is the Black Spot (``extra["twist"] = "blackspot"``,
app/game/worlds/area_rules/plunder_bay/hulltown.py).

The light is baked: every lantern hung here also warms the colour of the
planks and the hulls round it as the map is built (:func:`_lamplight`), so
the streets have pools of amber between their teal shadows.
"""
from __future__ import annotations

import math
import random
from collections import defaultdict
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ..kit import ArenaArea, carve, sign_decal
from .common import IRON, SEA_TOP, SEABED, SHIP_X, Isle, galleon

Rect = Tuple[float, float, float, float]

HALF = (170.0, 128.0)
SKY = {"top": "#0f2750", "horizon": "#2f7686", "sun": [0.28, 0.44, 0.85], "clouds": 0.30, "tint": "#a9c8dc"}
AMBIENT = "#86a2bc"
GROUND = "#1d4654"
FOG = 560.0

# ----------------------------------------------------------------- colours
OAK = ("#c2925f", "#b28350", "#cfa06d", "#a77747")            # deck planks, indoors
WET = ("#9c8a78", "#8f7d6c", "#a89684", "#857464")            # weathered ones, out in the rain
QUAYWOOD = ("#ab8d6e", "#9e8062", "#b69a7c", "#917356")
SETTS = ("#8a949e", "#7d8791", "#969fa7", "#737d88")          # the quays' stones
SAND = ("#c0ae86", "#b3a17a", "#ccbb94")
SEAM = "#33261f"                                              # what shows between two planks
TAR = "#3d302a"
TIMBER = "#7a583e"
BEAM = "#604430"
RIB = "#8a6546"
INNER = ("#96704c", "#8a6543", "#a17a55")                     # the planking of a hold's inside
GOLD = "#ffb63e"
BRASS = "#dc963c"
ROCK = ("#5a6472", "#505a68", "#66707e")
ROPE = "#d2b684"
CANVAS = ("#efe2c0", "#e4d5ae", "#f6ecd0")
GLOW = "#ffc56a"
GLOWS = ("#ffc56a", "#ffb04a", "#ffd78a", "#ff9c3e")
BILGE_GREEN = "#2fe59a"
VERDIGRIS = "#58a08e"
BLACK = "#241f20"

# a wreck's paint: her bottom, her topsides, the wale along her side, the
# stripe over it, her trim
PAINT: Dict[str, Tuple[str, str, str, str, str]] = {
    "oxblood": ("#8a2f2a", "#c8443a", "#332523", "#f0c864", "#f0e2be"),
    "cream": ("#d8c69a", "#f4e8c6", "#42495a", "#35899e", "#a03a32"),
    "navy": ("#284878", "#3862a0", "#efe0ba", "#eca838", "#f0e2be"),
    "bottle": ("#286549", "#368660", "#2a2521", "#eedda6", "#d69a48"),
    "ochre": ("#c98630", "#eead44", "#332824", "#a03a32", "#f6ecd0"),
    "tar": ("#332d30", "#47403f", "#efe0ba", "#c8443a", "#d69a48"),
    "teal": ("#247e84", "#36a8ac", "#2a2f34", "#fad066", "#f6ecd0"),
    "rose": ("#b2586c", "#de8092", "#3d3038", "#f6ecd0", "#35899e"),
    "violet": ("#58448a", "#7d62ac", "#efe0ba", "#f0c864", "#332523"),
    "copper": ("#489080", "#64b8a2", "#3a2d23", "#f0c864", "#f0e2be"),
    "grey": ("#67727e", "#87949e", "#30353c", "#de7a48", "#f0e2be"),
}

# ------------------------------------------------------------------ layout
QUAY = 2.0                                       # the quays
BILGE = -0.6                                     # the bilges' walks (a hair above the sea)
BED = -2.6                                       # their channels' beds (a step down from the walks)
DOCKF = -8.0                                     # the dry docks' floors
POOLBED = -1.9                                   # the Moon Pool's
L2, L3, L4, L5, L6 = 12.0, 22.0, 32.0, 42.0, 52.0
SHORE = 112.0
T1: Rect = (-78.0, 78.0, -74.0, 64.0)            # each tier's footprint
T2: Rect = (-58.0, 58.0, -44.0, 36.0)            # (its north part is narrower: T2N)
T2N: Rect = (-50.0, 50.0, -56.0, -44.0)
T3: Rect = (-38.0, 38.0, -40.0, 20.0)
COURT: Rect = (-20.0, 20.0, -28.0, 2.0)
DROP: Rect = (-5.0, 5.0, 7.0, 17.0)              # the hatch in the terrace the Plank looks down
ATRIUM: Rect = (-18.0, 18.0, -10.0, 18.0)        # the market's well through the sail loft's floor
WELL: Rect = (-8.0, 8.0, 4.0, 20.0)              # the hatch in the market's floor under it
POOL: Rect = (-13.0, 13.0, 0.0, 23.0)            # the Moon Pool under that
GREAT: Rect = (-27.0, 27.0, -24.0, 30.0)         # the Great Bilge
GATE: Rect = (-11.0, 11.0, 30.0, 64.0)           # the water gate, out to the Strand
KEELSON: Rect = (-9.0, 9.0, -74.0, -24.0)        # the keelson walk, out to the beach
HOLD_N: Rect = (27.0, 78.0, -24.0, -10.0)        # the holds (east; the west are their mirrors)
HOLD_S: Rect = (27.0, 78.0, 12.0, 28.0)
BALLAST: Rect = (44.0, 58.0, -10.0, 12.0)        # Ballast Row between them
CULVERT: Rect = (62.0, 88.0, -57.0, -49.0)       # out of the dry dock's head ...
CULVERT_N: Rect = (62.0, 70.0, -49.0, -24.0)     # ... and up into the north hold
HATCH: Rect = (19.5, 26.5, 0.8, 19.6)            # the hatch stairs from the Bilges into the market
SHOP_1: Rect = (45.0, 56.0, -38.0, -14.0)        # Keel Alley's shops (east)
SHOP_2: Rect = (45.0, 56.0, 12.0, 33.0)
SHOP_Q: Rect = (46.0, 76.0, 44.0, 62.0)          # the Strand's shops
MARKET: Rect = (-37.0, 37.0, -28.0, 34.0)
ROPEWALK: Rect = (-48.0, 48.0, -54.0, -42.0)
LOFT: Rect = (-36.4, 36.4, -38.4, 18.4)          # the sail loft
SISTER: Rect = (38.0, 78.0, -11.0, 11.0)         # the Sister's straight part (her bow runs on to 92)
BOW_X = 92.0
SPLIT = 55.0                                     # where her deck's hatch starts
DOCK: Rect = (84.0, 112.0, -68.0, -38.0)         # the dry dock (east)
CAPSIZED: Rect = (84.0, 110.0, 30.0, 78.0)       # the capsized galleon (east: the foundry)
TOWER: Rect = (64.0, 80.0, -76.0, -60.0)         # the upright ship at the corner (east)
STRAND = 80.0                                    # the Strand's edge
HULK: Rect = (-36.0, 36.0, 94.0, 110.0)          # the prison hulk
HULK_DECK = 9.0
MOLE_TOWER: Rect = (88.0, 106.0, 96.0, 114.0)    # the harbour light (east), the shot tower (west)

# what the bake reads: every lantern's light, which parts are floors (lit
# from above only), ceilings (from below only) and walls (from in front)
LAMPS: List[Tuple[float, ...]] = []
HOOKS: List[List[float]] = []
FLOORS: set = set()
CEILINGS: set = set()
WALLS: Dict[int, Tuple[int, float]] = {}
INDOOR: List[Tuple[Rect, float, float, Tuple[float, float, float]]] = []
AMBER = (1.0, 0.66, 0.30)
GREEN = (0.22, 1.0, 0.56)
ROSE = (1.0, 0.42, 0.45)
WHITE_L = (0.85, 0.95, 1.0)
FLOOR_LEVELS = (DOCKF, BILGE, QUAY, L2, L3, L4, L5, L6)

TURN = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}
OUT = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}
FACE = {"z+": (2, 1.0), "z-": (2, -1.0), "x+": (0, 1.0), "x-": (0, -1.0)}


# ================================================================== the kit
def mirror(r: Rect) -> Rect:
    return (-r[1], -r[0], r[2], r[3])


def side_of(r: Rect, X: float) -> Rect:
    return r if X > 0 else mirror(r)


def fx(X: float) -> str:
    """The wall that faces out from the middle on this side."""
    return "x+" if X > 0 else "x-"


def span(X: float, a: float, c: float) -> Tuple[float, float]:
    """(a, c) along x on the east, and its mirror image on the west."""
    return (a, c) if X > 0 else (-c, -a)


def box(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, colour: str, **kw):
    xa, xb = (x0, x1) if x0 < x1 else (x1, x0)
    za, zb = (z0, z1) if z0 < z1 else (z1, z0)
    return b.box([(xa + xb) / 2.0, (y0 + y1) / 2.0, (za + zb) / 2.0], [xb - xa, y1 - y0, zb - za], colour, **kw)


def ghost(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> None:
    """Something solid that is not drawn: a hull's planks bulge and curve,
    and what a body leans on is this, a hair inside the furthest of them."""
    e = 0.013
    (x0, x1), (z0, z1) = sorted((x0, x1)), sorted((z0, z1))
    box(b, x0 + e, x1 - e, y0 + e, y1 - e, z0 + e, z1 - e, "#000000", alpha=0.0)


def rod(b: ArenaArea, a, c, w: float, colour: str, kind: str = "box", **kw):
    """A rope or a spar from a to c (never solid)."""
    vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    n = math.sqrt(vx * vx + vy * vy + vz * vz) or 1e-6
    return b.add(kind, [(a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0], [w, n, w], colour,
                 collide=False, r=[math.acos(max(-1.0, min(1.0, vy / n))), math.atan2(vx, vz), 0.0], **kw)


def on(b: ArenaArea, side: str, at: float, u0: float, u1: float, y0: float, y1: float, d0: float, d1: float,
       colour: str, **kw):
    """A box on a wall facing ``side`` whose face is the plane ``at``: from
    u0 to u1 along it, d0 to d1 out from it."""
    if side == "x+":
        p = box(b, at + d0, at + d1, y0, y1, u0, u1, colour, **kw)
    elif side == "x-":
        p = box(b, at - d1, at - d0, y0, y1, u0, u1, colour, **kw)
    elif side == "z+":
        p = box(b, u0, u1, y0, y1, at + d0, at + d1, colour, **kw)
    else:
        p = box(b, u0, u1, y0, y1, at - d1, at - d0, colour, **kw)
    WALLS[id(p)] = FACE[side]
    return p


def spot(side: str, at: float, u: float, d: float) -> Tuple[float, float]:
    """(x, z) of a point ``u`` along a wall and ``d`` out from it."""
    if side == "x+":
        return at + d, u
    if side == "x-":
        return at - d, u
    if side == "z+":
        return u, at + d
    return u, at - d


def panel(b: ArenaArea, side: str, at: float, u: float, y: float, w: float, h: float, d0: float, d1: float,
          colour: str, decal: str = "", **kw):
    """A board on a wall with its picture facing out."""
    x, z = spot(side, at, u, (d0 + d1) / 2.0)
    p = b.box([x, y, z], [w, h, d1 - d0], colour, r=[0.0, TURN[side], 0.0], decal=decal, **kw)
    WALLS[id(p)] = FACE[side]
    return p


def sign(b: ArenaArea, side: str, at: float, u: float, y: float, w: float, h: float, text: str,
         board: str = "#4a2e1e", ink: str = "#ffe09a", d: float = 0.0, frame: str = GOLD) -> None:
    """A painted name board in its frame."""
    panel(b, side, at, u, y, w + 0.5, h + 0.5, d, d + 0.14, frame, collide=False)
    panel(b, side, at, u, y, w, h, d + 0.05, d + 0.19, board, decal=sign_decal(text, board, ink, w / h),
          collide=False)


RUN = {"z+": (1.0, 0.0), "z-": (-1.0, 0.0), "x+": (0.0, -1.0), "x-": (0.0, 1.0)}
BOARD, INK = "#26343e", "#ffe09a"


def words(b: ArenaArea, face: str, at: float, u: float, y: float, h: float, text: str, d: float = 0.0,
          frame: str = GOLD, fit: float = 0.0) -> float:
    """A name in letters a board each, on one long board in its frame: a
    name squeezed on a single board blurs, letters stay crisp at any size,
    and every sign in town shares the one alphabet.  ``fit``: the most room
    there is for it.  Returns its width."""
    step = {" ": 0.5, "I": 0.52, ".": 0.4, "'": 0.4, ",": 0.4, "1": 0.6, "M": 0.92, "W": 0.96}
    total = sum(step.get(ch, 0.76) for ch in text) * h
    if fit and total + h > fit:
        h *= fit / (total + h)
        total = sum(step.get(ch, 0.76) for ch in text) * h
    w = total + h * 0.8
    panel(b, face, at, u, y, w + h * 0.36, h * 1.62, d - 0.1, d + 0.12, frame, collide=False)
    panel(b, face, at, u, y, w, h * 1.28, d, d + 0.18, BOARD, collide=False)
    cx, cz = spot(face, at, u, d + 0.2)
    rx, rz = RUN[face]
    along = -total / 2.0
    for ch in text:
        k = step.get(ch, 0.76) * h
        if ch != " ":
            x, z = cx + rx * (along + k / 2.0), cz + rz * (along + k / 2.0)
            p = b.box([x, y, z], [k * 0.98, h, 0.08], BOARD, r=[0.0, TURN[face], 0.0], collide=False,
                      decal=sign_decal(ch, BOARD, INK, 0.76 if k > 0.6 * h else 0.5))
            WALLS[id(p)] = FACE[face]
        along += k
    return w


def prism(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, cx: float, cz: float,
          colour: str, **kw):
    """An upright three-cornered block filling half of a rectangle: its
    square corner at (cx, cz), each -1 or 1 -- a bow's cheek.  Not solid."""
    if cz < 0:
        r = [0.0, 0.0, math.pi / 2.0 if cx > 0 else -math.pi / 2.0]
    else:
        r = [0.0, math.pi, math.pi / 2.0 if cx < 0 else -math.pi / 2.0]
    return b.wedge([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0], [y1 - y0, x1 - x0, z1 - z0], colour, r=r,
                   collide=False, **kw)


def slope(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, high: str, colour: str,
          under: bool = False, **kw):
    """A slope filling a box, as high as it on the ``high`` side and nothing
    on the other; ``under`` hangs it upside down (a hull's bilge).  Not solid."""
    turn = {"z-": 0.0, "z+": math.pi, "x-": math.pi / 2.0, "x+": -math.pi / 2.0}[high]
    along, deep = (x1 - x0, z1 - z0) if high[0] == "z" else (z1 - z0, x1 - x0)
    return b.wedge([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0], [along, y1 - y0, deep], colour,
                   r=[0.0, turn, math.pi if under else 0.0], collide=False, **kw)


class Rel:
    """A little frame to build something in that faces any way at all: x to
    its left, y up, z ahead, scaled by ``s``.  Turned by anything but a
    quarter turn it is not solid, as nothing turned is."""

    def __init__(self, b: ArenaArea, x: float, y: float, z: float, yaw: float = 0.0, s: float = 1.0):
        self.b, self.x, self.y, self.z, self.yaw, self.s = b, x, y, z, yaw, s
        self.c, self.n = math.cos(yaw), math.sin(yaw)
        quarter = yaw / (math.pi / 2.0)
        self.square = abs(quarter - round(quarter)) < 1e-3

    def at(self, p) -> List[float]:
        lx, ly, lz = p[0] * self.s, p[1] * self.s, p[2] * self.s
        return [self.x + lx * self.c + lz * self.n, self.y + ly, self.z - lx * self.n + lz * self.c]

    def part(self, t: str, p, size, colour: str, r=(0.0, 0.0, 0.0), solid: bool = False, **kw):
        return self.b.add(t, self.at(p), [v * self.s for v in size], colour,
                          r=[r[0], self.yaw + r[1], r[2]], collide=solid and self.square, **kw)

    def box(self, p, size, colour, r=(0.0, 0.0, 0.0), **kw):
        return self.part("box", p, size, colour, r, **kw)

    def rod(self, a, c, w: float, colour: str, kind: str = "box", **kw):
        return rod(self.b, self.at(a), self.at(c), w * self.s, colour, kind, **kw)


# ----------------------------------------------------------------- lanterns
def light(x: float, y: float, z: float, r: float = 18.0, s: float = 1.0, colour=AMBER,
          floor: Optional[float] = None) -> None:
    """Light for the bake alone (a window, a fire, a glowing pool).  It
    stays on the storey it hangs in: ``floor`` is what it shines down on."""
    if floor is None:
        floor = max((v for v in FLOOR_LEVELS if v <= y - 1.2), default=-9.0)
    LAMPS.append((x, y, z, r, s, colour[0], colour[1], colour[2], floor))


def pool(b: ArenaArea, x: float, y: float, z: float, w: float, d: Optional[float] = None, colour: str = "amber",
         k: float = 1.0) -> None:
    """The light a lantern throws on the floor under it: a soft round glow
    laid on the planks."""
    b.box([x, y + 0.15, z], [w, d if d is not None else w, 0.02], "#ffffff", r=[-math.pi / 2.0, 0.0, 0.0],
          decal="hulltown_glow_%s" % colour, collide=False, alpha=-1.0, material="neon")


def puddle(b: ArenaArea, x: float, y: float, z: float, w: float, d: float, k: int = 0) -> None:
    """What the rain left: the evening sky lying on the planks."""
    b.box([x, y + 0.11, z], [w, d, 0.02], "#ffffff", r=[-math.pi / 2.0, 0.0, 0.0], decal="hulltown_puddle%d" % (k % 3),
          collide=False, alpha=-1.0)


def halo(b: ArenaArea, side: str, at: float, u: float, y: float, w: float, h: Optional[float] = None,
         d: float = 0.97, colour: str = "amber") -> None:
    """... and on the wall behind it."""
    x, z = spot(side, at, u, d)
    b.box([x, y, z], [w, h if h is not None else w, 0.02], "#ffffff", r=[0.0, TURN[side], 0.0],
          decal="hulltown_glow_%s" % colour, collide=False, alpha=-1.0, material="neon")


def lantern(b: ArenaArea, x: float, y: float, z: float, drop: float = 1.0, kind: int = 0, r: float = 19.0,
            s: float = 1.15, floor: Optional[float] = None, spread: float = 11.0) -> None:
    """A lantern swinging from a hook at (x, y, z): the lantern is a rig
    (hulltown_lanterns), its light goes into the bake and onto the floor.
    ``kind``: 0 amber, 1 green (the bilges'), 2 red glass, 3 a big ship's
    lantern."""
    HOOKS.append([round(x, 2), round(y, 2), round(z, 2), drop, kind])
    ly = y - drop - 0.8
    if floor is None:
        floor = max((v for v in FLOOR_LEVELS if v <= ly - 1.2), default=-9.0)
    light(x, ly, z, r, s, GREEN if kind == 1 else ROSE if kind == 2 else AMBER, floor)
    if spread:
        pool(b, x, floor, z, spread, colour={1: "green", 2: "rose"}.get(kind, "amber"))


def wall_lamp(b: ArenaArea, side: str, at: float, u: float, y: float, reach: float = 1.9, drop: float = 0.5,
              kind: int = 0, **kw) -> None:
    """A lantern on an iron bracket out from a wall."""
    on(b, side, at, u - 0.12, u + 0.12, y - 0.12, y + 0.12, 0.0, reach + 0.2, IRON, material="metal", collide=False)
    x, z = spot(side, at, u, reach)
    halo(b, side, at, u, y - drop - 0.9, 8.5, colour={1: "green", 2: "rose"}.get(kind, "amber"))
    lantern(b, x, y - 0.12, z, drop, kind, **kw)


def lamp_post(b: ArenaArea, x: float, z: float, y: float, h: float = 9.0, arm: str = "", kind: int = 0,
              colour: str = BEAM, **kw) -> None:
    """A mast stump with a lantern on a cross-tree (``arm``: which way, or
    both ways along x or z)."""
    b.cyl([x, y + h / 2.0, z], [0.8, h, 0.8], colour)
    b.cyl([x, y + 0.3, z], [1.5, 0.6, 1.5], TAR)
    arms = {"": ("x+",), "x": ("x-", "x+"), "z": ("z-", "z+")}.get(arm, (arm,))
    for a in arms:
        dx, dz = OUT[a]
        b.box([x + dx * 1.1, y + h - 0.5, z + dz * 1.1], [2.4 if dx else 0.3, 0.3, 0.3 if dx else 2.4], colour,
              collide=False)
        lantern(b, x + dx * 1.9, y + h - 0.65, z + dz * 1.9, 0.3, kind, **kw)


def post_lantern(b: ArenaArea, x: float, y: float, z: float, kind: int = 0, big: float = 1.0,
                 r: float = 17.0, floor: Optional[float] = None, spread: float = 0.0) -> None:
    """A lantern fixed on the top of a post (it does not swing)."""
    glow = {0: GLOW, 1: BILGE_GREEN, 2: "#ff5a4a"}.get(kind, GLOW)
    b.box([x, y + 0.14 * big, z], [1.0 * big, 0.28 * big, 1.0 * big], IRON, material="metal", collide=False)
    b.box([x, y + 0.75 * big, z], [0.8 * big, 1.0 * big, 0.8 * big], glow, material="neon")
    b.cone([x, y + 1.55 * big, z], [1.35 * big, 0.62 * big, 1.35 * big], IRON, material="metal", collide=False)
    if floor is None:
        floor = max((v for v in FLOOR_LEVELS if v <= y - 1.2), default=-9.0)
    light(x, y + 0.7, z, r, 1.0, GREEN if kind == 1 else ROSE if kind == 2 else AMBER, floor)
    if spread:
        pool(b, x, floor, z, spread, colour={1: "green", 2: "rose"}.get(kind, "amber"))


# ----------------------------------------------------------------- planking
def slabs(b: ArenaArea, area: Rect, y: float, t: float = 1.0, colour: str = SEAM, holes: Sequence[Rect] = (),
          **kw) -> None:
    """A deck's own solid boards (what shows between the planks laid on it,
    and the ceiling of what is under it)."""
    for x0, x1, z0, z1 in (carve(area, list(holes)) if holes else [area]):
        if x1 - x0 < 1e-3 or z1 - z0 < 1e-3:
            continue
        p = box(b, x0, x1, y - t, y, z0, z1, colour, **kw)
        CEILINGS.add(id(p))


def planks(b: ArenaArea, area: Rect, y: float, axis: str = "x", tones: Sequence[str] = OAK,
           holes: Sequence[Rect] = (), width: float = 3.2, seed: int = 0, studs: bool = True,
           plain: bool = False) -> None:
    """Planks laid on a floor that is already there: in lengths three boards
    wide along ``axis`` (the seams between the three are painted), butted at
    staggered joints with a dark seam round each."""
    x0, x1, z0, z1 = area
    a0, a1, c0, c1 = (x0, x1, z0, z1) if axis == "x" else (z0, z1, x0, x1)
    n = max(1, int(round((c1 - c0) / (width * 3.0))))
    w = (c1 - c0) / n
    boards = max(1, min(3, int(round(w / width))))
    for k in range(n):
        r0, r1 = c0 + k * w, c0 + (k + 1) * w
        strip = (a0, a1, r0, r1) if axis == "x" else (r0, r1, a0, a1)
        pieces = carve(strip, list(holes)) if holes else [strip]
        for q, (px0, px1, pz0, pz1) in enumerate(pieces):
            u0, u1, v0, v1 = (px0, px1, pz0, pz1) if axis == "x" else (pz0, pz1, px0, px1)
            if v1 - v0 < 0.5 or u1 - u0 < 0.3:
                continue
            m = max(1, int(round((u1 - u0) / 13.0)))
            shift = (0.0, 0.5, 0.25)[(k + seed) % 3] if m > 1 else 0.0
            step = (u1 - u0) / m
            cuts = [u0] + [u for u in (u0 + step * (j + shift) for j in range(m + 1)) if u0 + 2.5 < u < u1 - 2.5] + [u1]
            for j, (a, c) in enumerate(zip(cuts, cuts[1:])):
                tone = tones[(k * 5 + j * 3 + (k * j) % 3 + seed + q) % len(tones)]
                dec = "" if plain or boards < 2 or v1 - v0 < 2.4 else "hulltown_deck%s%d" % (axis, (k + j * 2 + seed) % 3)
                if axis == "x":
                    p = box(b, a + 0.07, c - 0.07, y - 0.05, y + 0.06, v0 + 0.07, v1 - 0.07, tone, studs=studs,
                            collide=False, decal=dec)
                else:
                    p = box(b, v0 + 0.07, v1 - 0.07, y - 0.05, y + 0.06, a + 0.07, c - 0.07, tone, studs=studs,
                            collide=False, decal=dec)
                if dec:
                    p["dw"] = 1
                FLOORS.add(id(p))


def ceiling(b: ArenaArea, area: Rect, y: float, axis: str = "x", holes: Sequence[Rect] = (), every: float = 11.0,
            tones: Sequence[str] = INNER, seed: int = 0, beams: bool = True) -> None:
    """The underside of a deck from the room below it (its boards at y):
    wide boards, and the deck's beams across them."""
    x0, x1, z0, z1 = area
    a0, a1, c0, c1 = (x0, x1, z0, z1) if axis == "x" else (z0, z1, x0, x1)
    n = max(1, int(round((c1 - c0) / 8.4)))
    w = (c1 - c0) / n
    for k in range(n):
        r0, r1 = c0 + k * w, c0 + (k + 1) * w
        strip = (a0, a1, r0, r1) if axis == "x" else (r0, r1, a0, a1)
        for px0, px1, pz0, pz1 in (carve(strip, list(holes)) if holes else [strip]):
            u0, u1, v0, v1 = (px0, px1, pz0, pz1) if axis == "x" else (pz0, pz1, px0, px1)
            if v1 - v0 < 0.5 or u1 - u0 < 0.5:
                continue
            m = max(1, int(round((u1 - u0) / 17.0)))
            for j in range(m):
                p0, p1 = u0 + (u1 - u0) * j / m, u0 + (u1 - u0) * (j + 1) / m
                tone = tones[(k * 2 + j + seed) % len(tones)]
                q = (p0 + 0.06, p1 - 0.06, v0 + 0.06, v1 - 0.06)
                dec = "hulltown_deck%s%d" % (axis, (k + j + seed) % 3)
                if axis == "x":
                    p = box(b, q[0], q[1], y - 0.12, y + 0.04, q[2], q[3], tone, collide=False, decal=dec)
                else:
                    p = box(b, q[2], q[3], y - 0.12, y + 0.04, q[0], q[1], tone, collide=False, decal=dec)
                p["dw"] = 1
                CEILINGS.add(id(p))
    if not beams:
        return
    m = max(1, int(round((a1 - a0) / every)))
    for j in range(m + 1):
        u = a0 + 0.5 + (a1 - a0 - 1.0) * j / m
        strip = (u - 0.45, u + 0.45, c0, c1) if axis == "x" else (c0, c1, u - 0.45, u + 0.45)
        for px0, px1, pz0, pz1 in (carve(strip, list(holes)) if holes else [strip]):
            if (px1 - px0) < 0.5 or (pz1 - pz0) < 0.5:
                continue
            p = box(b, px0, px1, y - 0.85, y - 0.12, pz0, pz1, BEAM, collide=False)
            CEILINGS.add(id(p))


def setts(b: ArenaArea, area: Rect, y: float, holes: Sequence[Rect] = (), tones: Sequence[str] = SETTS,
          size: Tuple[float, float] = (9.0, 6.6), seed: int = 0) -> None:
    """Big wet paving stones on a quay, laid in courses."""
    x0, x1, z0, z1 = area
    rows = max(1, int(round((z1 - z0) / size[1])))
    d = (z1 - z0) / rows
    for k in range(rows):
        strip = (x0, x1, z0 + k * d, z0 + (k + 1) * d)
        for q, (px0, px1, pz0, pz1) in enumerate(carve(strip, list(holes)) if holes else [strip]):
            if pz1 - pz0 < 0.6 or px1 - px0 < 0.6:
                continue
            n = max(1, int(round((px1 - px0) / size[0])))
            w = (px1 - px0) / n
            cut = (0.0, 0.5)[(k + seed) % 2] if n > 1 else 0.0
            edges = [px0] + [px0 + (i + cut) * w for i in range(0 if cut else 1, n)] + [px1]
            edges = sorted({round(e, 4) for e in edges})
            for i, (a, c) in enumerate(zip(edges, edges[1:])):
                tone = tones[(k * 7 + i * 3 + (i * k) % 4 + seed + q) % len(tones)]
                lift = ((k * 5 + i * 11 + seed) % 3) * 0.03
                p = box(b, a + 0.07, c - 0.07, y - 0.05, y + 0.05 + lift, pz0 + 0.07, pz1 - 0.07, tone, studs=True,
                        collide=False)
                FLOORS.add(id(p))


# ------------------------------------------------------------ stairs, rails
def stairs(b: ArenaArea, axis: str, a0: float, a1: float, lo: float, hi: float, y0: float, y1: float,
           tones: Sequence[str] = OAK, fill: Optional[float] = None, rise: float = 1.0,
           open_: bool = False) -> None:
    """A flight from its foot at a0 (the floor there at y0) up to a1 (y1),
    solid down to ``fill`` -- or, ``open_``, only its treads -- its last
    tread flush with the deck it reaches."""
    n = max(1, int(math.ceil((y1 - y0) / rise - 1e-6)))
    dy, run = (y1 - y0) / n, (a1 - a0) / n
    base = fill if fill is not None else y0 - 0.4
    for i in range(n):
        top = y0 + dy * (i + 1)
        a, c = a0 + run * i, a0 + run * (i + 1)
        bottom = max(base, top - dy - 0.45) if open_ else base
        tone = tones[i % len(tones)]
        if axis == "x":
            p = box(b, a, c, bottom, top, lo, hi, tone, studs=True)
        else:
            p = box(b, lo, hi, bottom, top, a, c, tone, studs=True)
        del p


def parapet(b: ArenaArea, axis: str, a0: float, a1: float, at: float, y0: float, y1: float, colour: str,
            cap: str = BRASS, t: float = 0.6, h: float = 2.6, base: Optional[float] = None, every: int = 3,
            rise: float = 1.0) -> None:
    """A stepped side to a flight (the same arithmetic as :func:`stairs`):
    blocks of ``every`` treads, each as tall as its highest tread and a
    rail's height over it."""
    n = max(1, int(math.ceil((y1 - y0) / rise - 1e-6)))
    dy, run = (y1 - y0) / n, (a1 - a0) / n
    for i in range(0, n, every):
        j = min(n, i + every)
        top = y0 + dy * j + h
        a, c = a0 + run * i, a0 + run * j
        bottom = base if base is not None else y0 + dy * i - 0.5
        if axis == "x":
            box(b, a, c, bottom, top, at - t / 2.0, at + t / 2.0, colour)
            box(b, a, c, top, top + 0.25, at - t / 2.0 - 0.15, at + t / 2.0 + 0.15, cap)
        else:
            box(b, at - t / 2.0, at + t / 2.0, bottom, top, a, c, colour)
            box(b, at - t / 2.0 - 0.15, at + t / 2.0 + 0.15, top, top + 0.25, a, c, cap)


def bulwark(b: ArenaArea, axis: str, at: float, lo: float, hi: float, y: float, paint: str,
            gaps: Sequence[Tuple[float, float]] = (), h: float = 2.5, t: float = 0.6, lamps: float = 0.0,
            kind: int = 0, spread: float = 0.0) -> None:
    """A ship's side along the edge of a street: a low planked side, posts
    and a cap rail, open at ``gaps``; a post lantern every ``lamps``."""
    _, upper, wale, stripe, trim = PAINT[paint]
    cursor = lo
    runs = []
    for g0, g1 in sorted(gaps):
        if g0 > cursor:
            runs.append((cursor, g0))
        cursor = max(cursor, g1)
    if cursor < hi:
        runs.append((cursor, hi))

    def put(a: float, c: float, y0: float, y1: float, w: float, colour: str, **kw) -> None:
        if axis == "x":
            box(b, a, c, y0, y1, at - w / 2.0, at + w / 2.0, colour, **kw)
        else:
            box(b, at - w / 2.0, at + w / 2.0, y0, y1, a, c, colour, **kw)

    for a, c in runs:
        if c - a < 0.4:
            continue
        m = max(1, int(round((c - a) / 20.0)))
        for k in range(m):
            p0, p1 = a + (c - a) * k / m, a + (c - a) * (k + 1) / m
            put(p0, p1, y, y + 1.05, t, upper, collide=False)
            if y < L4:
                put(p0, p1, y + 1.05, y + 1.3, t + 0.2, stripe, collide=False)
            put(p0, p1, y + h - 0.3, y + h, t + 0.35, trim, collide=False)
        n = max(1, int(round((c - a) / 9.0)))
        for k in range(n + 1):
            u = a + 0.3 + (c - a - 0.6) * k / n
            put(u - 0.28, u + 0.28, y + 1.3, y + h - 0.3, 0.56, wale, collide=False)
        # one solid for the whole run: what a body leans on
        if axis == "x":
            ghost(b, a + 0.02, c - 0.02, y, y + h - 0.02, at - 0.29, at + 0.29)
        else:
            ghost(b, at - 0.29, at + 0.29, y, y + h - 0.02, a + 0.02, c - 0.02)
        if lamps:
            m = max(1, int((c - a) // lamps))
            for k in range(m):
                u = a + (c - a) * (k + 0.5) / m
                x, z = (u, at) if axis == "x" else (at, u)
                b.cyl([x, y + h + 1.9, z], [0.5, 3.8, 0.5], BEAM)
                post_lantern(b, x, y + h + 3.8, z, kind, spread=spread)


def rail(b: ArenaArea, axis: str, at: float, lo: float, hi: float, y: float, colour: str = BEAM, h: float = 2.6,
         every: float = 8.0, rope: str = ROPE, gaps: Sequence[Tuple[float, float]] = ()) -> None:
    """Posts and two ropes along an edge: solid as a rail is."""
    cursor = lo
    runs = []
    for g0, g1 in sorted(gaps):
        if g0 > cursor:
            runs.append((cursor, g0))
        cursor = max(cursor, g1)
    if cursor < hi:
        runs.append((cursor, hi))
    for a, c in runs:
        if c - a < 0.8:
            continue
        n = max(1, int(round((c - a) / every)))
        for k in range(n + 1):
            u = a + 0.25 + (c - a - 0.5) * k / n
            x, z = (u, at) if axis == "x" else (at, u)
            b.box([x, y + h / 2.0, z], [0.5, h, 0.5], colour, collide=False)
        for ry in (y + h * 0.52, y + h - 0.2):
            if axis == "x":
                box(b, a, c, ry - 0.11, ry + 0.11, at - 0.11, at + 0.11, rope, collide=False)
            else:
                box(b, at - 0.11, at + 0.11, ry - 0.11, ry + 0.11, a, c, rope, collide=False)
        if axis == "x":
            ghost(b, a, c, y, y + h, at - 0.26, at + 0.26)
        else:
            ghost(b, at - 0.26, at + 0.26, y, y + h, a, c)


# --------------------------------------------------------------- the wrecks
# a ship's side in section, bottom to top: (from, to, how far out, which paint)
SECTION = ((0.0, 0.30, 0.26, 0), (0.30, 0.40, 0.70, 2), (0.40, 0.66, 0.46, 1),
           (0.66, 0.74, 0.62, 3), (0.74, 1.0, 0.24, 1))
PROUD = 0.72                                     # how far her planks stand out at the most


def bulge(k: float) -> float:
    """How far a ship's side stands out at ``k`` of its height."""
    for a, c, d, _ in SECTION:
        if a <= k <= c:
            return d
    return 0.0


def side(b: ArenaArea, face: str, at: float, lo: float, hi: float, y0: float, y1: float, paint: str,
         doors: Sequence[Tuple[float, float, float]] = (), solid: bool = True, posts: str = "both",
         seed: int = 0, back: float = 0.4, section=SECTION, lift: float = 0.0) -> None:
    """A wreck's side as a wall: strakes bulging out to the wale and
    tumbling home over it, butted at staggered joints, a post at each end.
    ``doors`` are (from, to, head) openings.  What is behind it (to ``at``)
    is somebody else's; the planks themselves are not solid, a ghost just
    inside the furthest of them is."""
    colours = PAINT[paint]
    holes = [(d0, d1, y0 - 1.0, head) for d0, d1, head in doors]
    for n, (a, c, out, which) in enumerate(section):
        ya, yb = y0 + (y1 - y0) * a, y0 + (y1 - y0) * c
        seams = max(1, min(3, int(round((yb - ya) / 1.25))))
        m = max(1, int(round((hi - lo) / 21.0)))
        step = (hi - lo) / m if m > 1 else 1e9
        shift = step * (0.0, 0.45, 0.2, 0.65, 0.35)[(n + seed) % 5]
        cuts = [lo] + [u for u in (lo + shift + step * k for k in range(m + 1)) if lo + 2.5 < u < hi - 2.5] + [hi]
        for u0, u1 in zip(cuts, cuts[1:]):
            for p0, p1, q0, q1 in (carve((u0, u1, ya, yb), holes) if holes else [(u0, u1, ya, yb)]):
                if p1 - p0 < 0.2 or q1 - q0 < 0.1:
                    continue
                on(b, face, at, p0, p1, q0, q1, -back, out, colours[which], decal="hulltown_seam%d" % seams,
                   collide=False)["dw"] = 1
    for u, which in ((lo, "lo"), (hi, "hi")):
        if posts in ("both", which):
            on(b, face, at, u - 0.45, u + 0.45, y0, y1 + 0.5, -0.4, 0.92, colours[2], collide=False)
    if solid:
        # (``lift`` carries it on up past a rail on top, so that there is no
        # ledge outside it to stand on)
        e0 = lo - (0.4 if posts in ("both", "lo") else 0.0)
        e1 = hi + (0.4 if posts in ("both", "hi") else 0.0)
        for p0, p1, q0, q1 in (carve((e0, e1, y0, y1 + lift), holes) if holes else [(e0, e1, y0, y1 + lift)]):
            if p1 - p0 > 0.3 and q1 - q0 > 0.3:
                x0, z0 = spot(face, at, p0, -back + 0.03)
                x1, z1 = spot(face, at, p1, PROUD)
                ghost(b, x0, x1, q0, q1, z0, z1)
    for d0, d1, head in doors:
        doorway(b, face, at, d0, d1, y0, head, colours[4], colours[2])


def doorway(b: ArenaArea, face: str, at: float, d0: float, d1: float, y: float, head: float, trim: str,
            wale: str, back: float = 0.4, out: float = 0.84) -> None:
    """The frame round an opening in a hull: two posts and a lintel, a lamp
    over it."""
    for u in (d0, d1):
        a, c = (u - 0.45, u + 0.05) if u == d0 else (u - 0.05, u + 0.45)
        on(b, face, at, a, c, y, head + 0.5, -back - 0.05, out, trim, collide=False)
    on(b, face, at, d0 - 0.45, d1 + 0.45, head + 0.5, head + 1.1, -back - 0.07, out + 0.06, wale, collide=False)
    on(b, face, at, d0 + 0.05, d1 - 0.05, head - 0.06, head + 0.5, -back - 0.03, out - 0.05, trim, collide=False)


def window(b: ArenaArea, face: str, at: float, u: float, y: float, w: float = 2.2, h: float = 2.6, d: float = 0.0,
           pane: str = "hulltown_lattice", frame: str = GOLD, glow: str = "", lit: float = 0.55, k: int = 0,
           sill: bool = True) -> None:
    """A lit window: its frame, the glowing panes, a sill."""
    panel(b, face, at, u, y, w + 0.5, h + 0.5, d - 0.1, d + 0.10, frame, collide=False)
    panel(b, face, at, u, y, w, h, d, d + 0.17, glow or GLOWS[k % 4], decal=pane, material="neon", collide=False)
    if sill:
        on(b, face, at, u - w / 2.0 - 0.45, u + w / 2.0 + 0.45, y - h / 2.0 - 0.55, y - h / 2.0 - 0.25, d - 0.1, d + 0.42,
           frame, collide=False)
    if lit:
        x, z = spot(face, at, u, d + 1.6)
        light(x, y, z, 11.0, lit)


def gunport(b: ArenaArea, face: str, at: float, u: float, y: float, d: float, lid: str = "#a03a32", lit: bool = True,
            size: float = 1.7, k: int = 0) -> None:
    """A gunport, its lid propped up on a rope: light behind most of them."""
    panel(b, face, at, u, y, size + 0.4, size + 0.4, d - 0.1, d + 0.12, GLOWS[k % 4] if lit else "#1d1820",
          material="neon" if lit else "", collide=False, decal="hulltown_port")
    x, z = spot(face, at, u, d + 0.1 + size * 0.49)
    b.box([x, y + size / 2.0 + size * 0.09, z], [size + 0.3, size, 0.16], lid, collide=False,
          r=[-1.75, TURN[face], 0.0])
    if lit:
        x, z = spot(face, at, u, d + 1.5)
        light(x, y, z, 7.5, 0.4)


def broadside(b: ArenaArea, face: str, at: float, lo: float, hi: float, y0: float, y1: float, paint: str,
              doors: Sequence[Tuple[float, float, float]] = (), ports: float = 5.0, seed: int = 0, lit: float = 0.7,
              lids: str = "", name: str = "", solid: bool = True, size: float = 1.7, clear: Sequence[Tuple[float, float]] = (),
              posts: str = "both", lift: float = 0.0) -> None:
    """A whole ship's side: her planks, a row of gunports with the lamps lit
    behind them, her name."""
    side(b, face, at, lo, hi, y0, y1, paint, doors=doors, solid=solid, seed=seed, posts=posts, lift=lift)
    h = y1 - y0
    y = y0 + h * 0.53
    n = int((hi - lo - 3.0) // ports) if ports else 0
    busy = [(d0 - 1.6, d1 + 1.6) for d0, d1, _ in doors] + list(clear)
    for k in range(n):
        u = lo + (hi - lo) * (k + 0.5) / n
        if any(a < u < c for a, c in busy):
            continue
        gunport(b, face, at, u, y, bulge(0.53), lids or PAINT[paint][4], lit=((k * 7 + seed * 3) % 10) / 10.0 < lit,
                size=size, k=k + seed)
    if name:
        # her name, up under the rail
        u = (lo + hi) / 2.0
        if any(a < u < c for a, c in busy):
            u = lo + (hi - lo) * 0.25
        words(b, face, at, u, y0 + h * 0.87, 1.0, name, d=bulge(0.9), fit=hi - lo - 2.0)


def transom(b: ArenaArea, face: str, at: float, lo: float, hi: float, y0: float, y1: float, paint: str,
            name: str = "", door: Optional[Tuple[float, float, float]] = None, rows: int = 1, top: float = 3.0,
            seed: int = 0, solid: bool = True, lamps: bool = True, back: float = 0.4, lift: float = 0.0) -> None:
    """A ship's stern as a house front: the counter, a gallery of lit windows
    between gilded pilasters, her name under them, a carved taffrail
    stepping up over the deck and the great lanterns on it."""
    lower, upper, wale, stripe, trim = PAINT[paint]
    w, h, cx = hi - lo, y1 - y0, (lo + hi) / 2.0
    holes = [(door[0], door[1], y0 - 1.0, door[2])] if door else []

    def skin(u0: float, u1: float, a: float, c: float, d: float, colour: str, seams: int = 0) -> None:
        for p0, p1, q0, q1 in (carve((u0, u1, a, c), holes) if holes else [(u0, u1, a, c)]):
            if p1 - p0 < 0.15 or q1 - q0 < 0.1:
                continue
            p = on(b, face, at, p0, p1, q0, q1, -back, d, colour, collide=False,
                   decal="hulltown_seam%d" % seams if seams else "")
            if seams:
                p["dw"] = 1

    skin(lo, hi, y0, y0 + h * 0.20, 0.30, lower, 2)
    skin(lo, cx, y0 + h * 0.20, y1, 0.12, upper, 3)
    skin(cx, hi, y0 + h * 0.20, y1, 0.12, upper, 3)
    skin(lo, hi, y0 + h * 0.20, y0 + h * 0.255, 0.62, GOLD)
    skin(lo - 0.2, hi + 0.2, y1 - 0.45, y1 + 0.05, 0.70, GOLD)
    ry0, ry1 = y0 + h * 0.36, y1 - 1.0
    n = max(2, int(round((w - 1.5) / 3.7)))
    pitch = (w - 1.2) / n
    rh = (ry1 - ry0) / rows
    for r in range(rows):
        cy = ry0 + rh * (r + 0.5)
        wh = min(rh - 1.0, 4.4)
        for k in range(n):
            u = lo + 0.6 + pitch * (k + 0.5)
            if door and door[0] - 1.6 < u < door[1] + 1.6 and cy - wh / 2.0 < door[2] + 1.2:
                continue
            window(b, face, at, u, cy, pitch - 1.35, wh, 0.12, frame=GOLD, k=k + r + seed,
                   lit=0.75 if k % 2 == 0 else 0.0, sill=False)
    for k in range(n + 1):
        u = lo + 0.6 + pitch * k
        a = max(y0 + h * 0.255, door[2] + 1.1) if door and door[0] - 0.8 < u < door[1] + 0.8 else y0 + h * 0.255
        if y1 - 0.45 - a > 1.0:
            on(b, face, at, u - 0.24, u + 0.24, a, y1 - 0.45, 0.0, 0.52, trim, collide=False)
    if name:
        ny = y1 + 1.25 if top else y0 + h * 0.305
        if door and not top:
            ny = y1 - 1.15
        words(b, face, at, cx, ny, 1.15 if top else 1.0, name, d=0.62, fit=w - 0.6)
    if solid:
        for p0, p1, q0, q1 in (carve((lo, hi, y0, y1 + lift), holes) if holes else [(lo, hi, y0, y1 + lift)]):
            x0, z0 = spot(face, at, p0, -back + 0.03)
            x1, z1 = spot(face, at, p1, 0.72)
            ghost(b, x0, x1, q0, q1, z0, z1)
    if door:
        doorway(b, face, at, door[0], door[1], y0, door[2], trim, wale)
    if top:
        # the taffrail: steps of carved and gilded board, a shell in the middle
        for k, (f, rise) in enumerate(((1.0, 0.42), (0.72, 0.74), (0.40, 1.0))):
            y2 = y1 + 0.05 + top * (0.0 if k == 0 else (0.42, 0.74)[k - 1])
            on(b, face, at, cx - w / 2.0 * f, cx + w / 2.0 * f, y2, y1 + 0.05 + top * rise, -0.5, 0.18 + 0.05 * k,
               (upper, stripe, upper)[k], collide=False)
            on(b, face, at, cx - w / 2.0 * f - 0.15, cx + w / 2.0 * f + 0.15, y1 + 0.05 + top * rise,
               y1 + 0.33 + top * rise, -0.62, 0.42 + 0.05 * k, GOLD, collide=False)
            if 0.33 + top * rise > lift:
                x0, z0 = spot(face, at, cx - w / 2.0 * f + 0.05, -0.56 - 0.02 * k)
                x1, z1 = spot(face, at, cx + w / 2.0 * f - 0.05, 0.68 + 0.02 * k)
                ghost(b, x0, x1, max(y2, y1 + lift), y1 + 0.33 + top * rise, z0, z1)
        x, z = spot(face, at, cx, 0.4)
        b.add("shield", [x, y1 + top * 0.52, z], [2.0, 2.2, 0.5], GOLD, r=[0.0, TURN[face], 0.0], collide=False,
              material="metal")
        if lamps:
            for f in (-0.86, 0.86):
                x, z = spot(face, at, cx + w / 2.0 * f, -0.1)
                b.box([x, y1 + top * 0.42 + 0.9, z], [0.4, 1.3, 0.4], IRON, material="metal", collide=False)
                post_lantern(b, x, y1 + top * 0.42 + 1.5, z, big=1.25, r=20.0)


def stem(b: ArenaArea, axis: str, way: float, at: float, c: float, half: float, length: float, y0: float, y1: float,
         paint: str, keel: bool = True, solid: bool = True, deck_y: Optional[float] = None, rails: float = 0.0,
         section=SECTION, under: float = 0.0) -> None:
    """A ship's bow: from her full beam at ``at`` she draws in to her stem
    ``length`` further on (``way``: +1 or -1 along ``axis``), each cheek in
    two flat facets.  ``deck_y`` planks a deck on it, ``rails`` is how high
    her bulwark stands over that."""
    lower, upper, wale, stripe, trim = PAINT[paint]
    colours = PAINT[paint]
    mid, neck = at + way * length * 0.46, half * 0.60
    tip = at + way * length

    def cheek(a: float, z: float, w0: float, w1: float, ya: float, yb: float, colour: str, dec: str) -> None:
        # the two cheeks between a (half beam w0) and z (w1), and the block between them
        for s in (-1.0, 1.0):
            v0, v1 = sorted((c + s * w1, c + s * w0))
            u0, u1 = sorted((a, z))
            if axis == "x":
                p = prism(b, u0, u1, ya, yb, v0, v1, -way, -s, colour, decal=dec)
            else:
                p = prism(b, v0, v1, ya, yb, u0, u1, -s, -way, colour, decal=dec)
            if dec:
                p["dw"] = 1

    def core(a: float, z: float, w: float, ya: float, yb: float, colour: str, **kw) -> None:
        if axis == "x":
            box(b, a, z, ya, yb, c - w, c + w, colour, **kw)
        else:
            box(b, c - w, c + w, ya, yb, a, z, colour, **kw)

    for a, k, out, which in section:
        ya, yb = y0 + (y1 - y0) * a, y0 + (y1 - y0) * k
        dec = "hulltown_seam%d" % max(1, min(3, int(round((yb - ya) / 1.25))))
        cheek(at, mid, half + out, neck + out, ya, yb, colours[which], dec)
        cheek(mid, tip, neck + out, 0.25, ya, yb, colours[which], dec)
    core(at, mid, neck - 0.02, y0, y1, lower, collide=False)
    if solid:
        # what a body meets: four steps of block inside her cheeks
        for k0, k1, f in ((0.0, 0.24, 0.86), (0.24, 0.48, 0.66), (0.48, 0.74, 0.42), (0.74, 0.97, 0.18)):
            a, z = at + way * length * k0, at + way * length * k1
            u0, u1 = (a, z)
            if axis == "x":
                ghost(b, u0, u1, y0 + 0.02, y1, c - half * f, c + half * f)
            else:
                ghost(b, c - half * f, c + half * f, y0 + 0.02, y1, u0, u1)
    if keel:
        core(tip - way * 0.5, tip + way * 0.7, 0.42, y0 - 0.3, y1 + max(rails, 0.6) + 0.5, wale, collide=False)
    if deck_y is not None:
        for k, (k0, k1, f) in enumerate(((0.0, 0.24, 0.84), (0.24, 0.46, 0.64), (0.46, 0.72, 0.40), (0.72, 0.95, 0.17))):
            a, z = at + way * length * k0, at + way * length * k1
            u0, u1 = sorted((a, z))
            r = (u0, u1, c - half * f, c + half * f) if axis == "x" else (c - half * f, c + half * f, u0, u1)
            p = box(b, r[0] + 0.05, r[1] - 0.05, deck_y - 0.4, deck_y + 0.06, r[2] + 0.05, r[3] - 0.05, OAK[k % 4],
                    studs=True, collide=False)
            FLOORS.add(id(p))
    if rails:
        for f0, f1, k0, k1 in ((1.0, 0.60, 0.0, 0.46), (0.60, 0.05, 0.46, 1.0)):
            for s in (-1.0, 1.0):
                a = at + way * length * k0
                z = at + way * length * k1
                p0 = (a, y1 + rails * 0.5, c + s * half * f0) if axis == "x" else (c + s * half * f0, y1 + rails * 0.5, a)
                p1 = (z, y1 + rails * 0.5, c + s * half * f1) if axis == "x" else (c + s * half * f1, y1 + rails * 0.5, z)
                _plank(b, p0, p1, rails, 0.55, upper)
                q0 = (p0[0], y1 + rails + 0.1, p0[2])
                q1 = (p1[0], y1 + rails + 0.1, p1[2])
                _plank(b, q0, q1, 0.28, 0.95, trim)


def _plank(b: ArenaArea, a, c, h: float, t: float, colour: str) -> None:
    """A board on edge between two points at one height (not solid)."""
    dx, dz = c[0] - a[0], c[2] - a[2]
    n = math.hypot(dx, dz)
    b.box([(a[0] + c[0]) / 2.0, a[1], (a[2] + c[2]) / 2.0], [t, h, n + t * 0.5], colour, collide=False,
          r=[0.0, math.atan2(dx, dz), 0.0])


def capsize(b: ArenaArea, area: Rect, y: float, h: float, paint: str, axis: str = "z", way: float = 1.0,
            taper: float = 0.26, wall: float = 0.36, t: float = 0.0, solid: bool = True, keel: bool = True,
            steps: int = 5, seams: int = 2, small: bool = False,
            cut: Optional[Tuple[float, float, float]] = None) -> List[Tuple[float, float]]:
    """A hull upside down on ``area`` as a roof (or a whole house): her
    topsides standing up from her rail, her bottom curving over to the keel
    in facets, drawn in to the stem at her ``way`` end.  ``t`` > 0 leaves her
    hollow with sides that thick (doors are cut by whoever wants them).
    Returns the (height, half beam) of her section."""
    lower, upper, wale, stripe, trim = PAINT[paint]
    x0, x1, z0, z1 = area
    if axis == "z":
        a0, a1, c, w = z0, z1, (x0 + x1) / 2.0, (x1 - x0) / 2.0
    else:
        a0, a1, c, w = x0, x1, (z0 + z1) / 2.0, (z1 - z0) / 2.0
    length = a1 - a0
    straight = length * (1.0 - taper)
    s0 = a0 if way > 0 else a1                     # her transom
    s1 = s0 + way * straight                       # where she starts to draw in
    s2 = s0 + way * length                         # her stem

    # her section: (height, half beam) from the rail up
    profile = [(0.0, w), (h * wall, w * 0.985)]
    for k in range(1, steps + 1):
        a = math.pi / 2.0 * k / steps
        profile.append((h * (wall + (1.0 - wall) * math.sin(a) ** 0.92), w * 0.985 * math.cos(a) ** 0.72 if k < steps else 0.5))

    def put(p0: float, p1: float, v0: float, v1: float, ya: float, yb: float, colour: str, **kw):
        if axis == "z":
            return box(b, v0, v1, ya, yb, p0, p1, colour, **kw)
        return box(b, p0, p1, ya, yb, v0, v1, colour, **kw)

    def hollow(p0: float, p1: float, v0: float, v1: float, ya: float, yb: float) -> None:
        if axis == "z":
            ghost(b, v0, v1, ya, yb, p0, p1)
        else:
            ghost(b, p0, p1, ya, yb, v0, v1)

    def sl(p0: float, p1: float, v0: float, v1: float, ya: float, yb: float, s: float, colour: str) -> None:
        # a facet leaning in to the middle: high on its inner side
        u0, u1 = sorted((p0, p1))
        q0, q1 = sorted((v0, v1))
        if axis == "z":
            p = slope(b, q0, q1, ya, yb, u0, u1, "x-" if s > 0 else "x+", colour, decal="hulltown_seam%d" % seams)
        else:
            p = slope(b, u0, u1, ya, yb, q0, q1, "z-" if s > 0 else "z+", colour, decal="hulltown_seam%d" % seams)
        p["dw"] = 1

    cuts = max(1, int(round(straight / 13.0)))
    bands = [(0.0, 0.62, upper, 0.10), (0.62, 1.0, stripe, 0.26)] if small else \
        [(0.0, 0.30, upper, 0.10), (0.30, 0.52, stripe, 0.30), (0.52, 1.0, wale, 0.16)]
    for s in (-1.0, 1.0):
        for k in range(cuts):
            p0, p1 = s0 + way * straight * k / cuts, s0 + way * straight * (k + 1) / cuts
            for f0, f1, colour, out in bands:
                ya, yb = y + h * wall * f0, y + h * wall * f1
                inner = w - (t if t else 1.2)
                runs = [tuple(sorted((p0, p1)))]
                if cut and cut[0] == s:
                    runs = [(max(runs[0][0], e0), min(runs[0][1], e1)) for e0, e1 in ((-1e9, cut[1]), (cut[2], 1e9))]
                for e0, e1 in runs:
                    if e1 - e0 > 0.2:
                        put(e0, e1, c + s * inner, c + s * (w + out), ya, yb, colour, decal="hulltown_seam1",
                            collide=False)["dw"] = 1
            for (ha, wa), (hb, wb) in zip(profile[1:], profile[2:]):
                sl(p0, p1, c + s * wb, c + s * wa, y + ha, y + hb, s, lower)
        # the rail she lies on
        runs = [tuple(sorted((s0 - way * 0.3, s1)))]
        if cut and cut[0] == s:
            runs = [(runs[0][0], cut[1]), (cut[2], runs[0][1])]
        for e0, e1 in runs:
            put(e0, e1, c + s * (w - 0.5), c + s * (w + 0.55), y, y + 0.5, trim, collide=False)
    # her bow: each band of her section drawn in, in two facets
    mid = s1 + way * length * taper * 0.5
    for (ha, wa), (hb, wb) in zip(profile, profile[1:]):
        ww = (wa + wb) / 2.0
        colour = upper if ha < h * wall - 0.01 else lower
        for a, z, f0, f1 in (((s1, s2, 0.999, 0.10),) if small else ((s1, mid, 1.0, 0.62), (mid, s2, 0.62, 0.04))):
            for s in (-1.0, 1.0):
                v0, v1 = sorted((c + s * ww * f1, c + s * ww * f0))
                u0, u1 = sorted((a, z))
                if axis == "x":
                    p = prism(b, u0, u1, y + ha, y + hb, v0, v1, -way, -s, colour, decal="hulltown_seam%d" % seams)
                else:
                    p = prism(b, v0, v1, y + ha, y + hb, u0, u1, -s, -way, colour, decal="hulltown_seam%d" % seams)
                p["dw"] = 1
            if f0 == 1.0:
                put(a, z, c - ww * f1 + 0.02, c + ww * f1 - 0.02, y + ha, y + hb, colour, collide=False)
    if keel:
        put(s0, s2, c - 0.42, c + 0.42, y + h - 0.35, y + h + 0.7, wale)
        put(s2 - way * 0.4, s2 + way * 0.5, c - 0.4, c + 0.4, y, y + h + 0.66, wale)
    if solid:
        # her sides, then blocks up her curve a step high each (so whoever
        # gets up on her can walk over her)
        hw = h * wall
        if t:
            for s in (-1.0, 1.0):
                g0, g1 = sorted((c + s * (w - t + 0.02), c + s * (w + 0.28)))
                hollow(s0, s1, g0, g1, y, y + hw)
        else:
            hollow(s0, s1, c - w - 0.28, c + w + 0.28, y, y + hw)
        rows = max(2, int(math.ceil(h * (1.0 - wall) / 1.95)))
        low = y + hw
        for k in range(rows):
            top = y + hw + h * (1.0 - wall) * (k + 1) / rows
            rel = (hw + h * (1.0 - wall) * (k + 0.62) / rows)
            half = 0.6
            for (ha, wa), (hb, wb) in zip(profile[1:], profile[2:]):
                if ha <= rel <= hb:
                    half = wa + (wb - wa) * (rel - ha) / max(1e-6, hb - ha)
                    break
            hollow(s0, s1, c - half, c + half, low, top - 0.02 * (k + 1))
            low = top - 0.02 * (k + 1)
        for f0, f1, k in ((0.0, 0.5, 0.80), (0.5, 0.92, 0.34)):
            a, z = s1 + way * length * taper * f0, s1 + way * length * taper * f1
            hollow(a, z, c - w * k, c + w * k, y, y + h - 0.02)
    return [(y + p, v) for p, v in profile]


def dinghy(b: ArenaArea, x: float, y: float, z: float, axis: str = "x", way: float = 1.0, length: float = 7.0,
           beam: float = 2.8, h: float = 1.4, paint: str = "teal", over: bool = False, solid: bool = False,
           fill: str = "", tall: float = 0.0) -> None:
    """A ship's boat: right way up (a planter, a bath, a bench) or ``over``
    on her gunwales (a porch roof, a kennel)."""
    lower, upper, wale, stripe, trim = PAINT[paint]
    s0, s1 = -way * length / 2.0, way * length * 0.18
    tip = way * length / 2.0
    half = beam / 2.0

    def put(u0, u1, v0, v1, ya, yb, colour, **kw):
        if axis == "x":
            return box(b, x + u0, x + u1, y + ya, y + yb, z + v0, z + v1, colour, collide=False, **kw)
        return box(b, x + v0, x + v1, y + ya, y + yb, z + u0, z + u1, colour, collide=False, **kw)

    def cheeks(ya: float, yb: float, w: float, colour: str) -> None:
        for s in (-1.0, 1.0):
            u0, u1 = sorted((s1, tip))
            v0, v1 = sorted((0.0, s * w))
            if axis == "x":
                prism(b, x + u0, x + u1, y + ya, y + yb, z + v0, z + v1, -way, -s, colour)
            else:
                prism(b, x + v0, x + v1, y + ya, y + yb, z + u0, z + u1, -s, -way, colour)

    if over:
        rows = ((0.0, 0.42, 1.0, upper), (0.42, 0.78, 0.80, lower), (0.78, 1.0, 0.44, lower))
    else:
        rows = ((0.0, 0.34, 0.62, lower), (0.34, 1.0, 1.0, upper))
    for a, c, f, colour in rows:
        put(s0, s1, -half * f, half * f, h * a, h * c, colour)
        cheeks(h * a, h * c, half * f, colour)
    ty = 0.0 if over else h
    for s in (-1.0, 1.0):
        put(s0, s1, s * half - 0.12, s * half + 0.12, ty - 0.02, ty + 0.18, trim)
    put(s0 - way * 0.1, s0 + way * 0.14, -half, half, ty - 0.02, ty + 0.18, trim)
    if over:
        put(s0, tip, -0.12, 0.12, h, h + 0.22, wale)
    elif fill:
        put(s0 + way * 0.3, s1 - way * 0.06, -half + 0.25, half - 0.25, h * 0.4, h + 0.10, fill)
    else:
        put(s0 + way * 0.3, s1 - way * 0.06, -half + 0.25, half - 0.25, h * 0.4, h + 0.03, "#4a372a")
        put(s0 + way * length * 0.28, s0 + way * length * 0.40, -half, half, h - 0.12, h + 0.14, trim)
    if solid:
        for u0, u1, f in ((s0, s1, 1.0), (s1, tip, 0.5)):
            if axis == "x":
                ghost(b, x + u0, x + u1, y, y + h + 0.06 + tall, z - half * f, z + half * f)
            else:
                ghost(b, x - half * f, x + half * f, y, y + h + 0.06 + tall, z + u0, z + u1)


def mast(b: ArenaArea, x: float, z: float, y0: float, y1: float, d: float = 1.6, colour: str = TIMBER,
         hoops: float = 7.0, base: bool = True, band: str = "", wide: float = 0.35) -> None:
    """A mast: solid, banded with iron (or painted in ``band``s ``wide``, for
    the ones that hold a shop up), a coat at its foot."""
    b.cyl([x, (y0 + y1) / 2.0, z], [d, y1 - y0, d], colour)
    n = int((y1 - y0) // hoops)
    for k in range(1, n + 1):
        b.cyl([x, y0 + k * hoops - 1.0, z], [d + (0.10 if band else 0.16), wide, d + (0.10 if band else 0.16)], band or IRON,
              material="" if band else "metal", collide=False)
    if base:
        b.cyl([x, y0 + 0.45, z], [d + 0.9, 0.9, d + 0.9], TAR)


def yard(b: ArenaArea, x: float, y: float, z: float, half: float, axis: str = "x", d: float = 0.7,
         sail: str = "", drop: float = 2.2, colour: str = TIMBER) -> None:
    """A yard across a mast, its sail furled along it in gaskets."""
    r = [0.0, 0.0, math.pi / 2.0] if axis == "x" else [math.pi / 2.0, 0.0, 0.0]
    b.cyl([x, y, z], [d, half * 2.0, d], colour, collide=False, r=r)
    if sail:
        n = max(2, int(half // 3.6))
        for s in (-1.0, 1.0):
            for k in range(n):
                u = s * (1.1 + (half - 2.0) * (k + 0.5) / n)
                w = (half - 2.0) / n
                f = drop * (0.55 + 0.45 * math.sin(math.pi * (k + 0.8) / (n + 0.8)))
                px, pz = (x + u, z) if axis == "x" else (x, z + u)
                b.box([px, y - d * 0.35 - f * 0.28, pz], [w - 0.18, f * 0.72, 1.15] if axis == "x" else [1.15, f * 0.72, w - 0.18],
                      sail, collide=False)
                gx, gz = (px + s * w / 2.0, pz) if axis == "x" else (px, pz + s * w / 2.0)
                b.box([gx, y - d * 0.3 - f * 0.26, gz], [0.2, f * 0.78, 1.3] if axis == "x" else [1.3, f * 0.78, 0.2],
                      ROPE, collide=False)


def shrouds(b: ArenaArea, x: float, z: float, top: float, foot: float, out: float, axis: str = "z",
            n: int = 3, wide: float = 4.0, w: float = 0.14, sides: Sequence[float] = (-1.0, 1.0),
            rungs: int = 6) -> None:
    """The shrouds down from a mast to either side, ratlines across them."""
    for s in sides:
        ends = []
        for k in range(n):
            u = (k - (n - 1) / 2.0) * wide / max(1, n - 1)
            a = (x, top, z)
            c = (x + u, foot, z + s * out) if axis == "z" else (x + s * out, foot, z + u)
            rod(b, a, c, w, ROPE)
            ends.append(c)
        for r in range(1, rungs + 1):
            f = r / (rungs + 1.0) * 0.8
            p = [ends[0][i] + ((x, top, z)[i] - ends[0][i]) * f for i in range(3)]
            q = [ends[-1][i] + ((x, top, z)[i] - ends[-1][i]) * f for i in range(3)]
            rod(b, p, q, w * 0.8, ROPE)


# ------------------------------------------------------------ small things
def barrel(b: ArenaArea, x: float, z: float, y: float, colour: str = "#9a6a42", s: float = 1.0, hoop: str = IRON) -> None:
    b.cyl([x, y + 1.5 * s, z], [2.5 * s, 3.0 * s, 2.5 * s], colour)
    for hy in (0.6, 2.4):
        b.cyl([x, y + hy * s, z], [2.62 * s, 0.26 * s, 2.62 * s], hoop, material="metal", collide=False)


def crate(b: ArenaArea, x: float, z: float, y: float, s: float = 2.6, colour: str = "#b98a5a") -> float:
    p = b.box([x, y + s / 2.0, z], [s, s, s], colour, decal="planks")
    p["dw"] = 1
    return y + s


def coil(b: ArenaArea, x: float, z: float, y: float, d: float = 3.0, n: int = 3, colour: str = ROPE,
         solid: bool = True) -> None:
    """A coil of rope on the floor (or a great pile of one)."""
    for k in range(n):
        w = d * (1.0 - 0.06 * (k % 2))
        b.cyl([x, y + 0.25 + k * 0.5, z], [w, 0.46, w], (colour, "#bfa06c")[k % 2], collide=False)
    b.cyl([x, y + n * 0.5 + 0.02, z], [d * 0.45, 0.06, d * 0.45], "#6a5236", collide=False)
    if solid:
        ghost(b, x - d * 0.42, x + d * 0.42, y, y + n * 0.5 - 0.02, z - d * 0.42, z + d * 0.42)


def bench(b: ArenaArea, x: float, z: float, y: float, axis: str = "x", length: float = 5.0, colour: str = OAK[1]) -> None:
    lx, lz = (length, 1.2) if axis == "x" else (1.2, length)
    b.box([x, y + 1.25, z], [lx, 0.3, lz], colour)
    for s in (-0.38, 0.38):
        dx, dz = (length * s, 0.0) if axis == "x" else (0.0, length * s)
        b.box([x + dx, y + 0.55, z + dz], [0.4 if axis == "x" else 1.0, 1.1, 1.0 if axis == "x" else 0.4], BEAM)


def table(b: ArenaArea, x: float, z: float, y: float, w: float = 4.0, d: float = 2.6, h: float = 2.6,
          colour: str = OAK[3]) -> None:
    b.box([x, y + h - 0.15, z], [w, 0.3, d], colour)
    b.box([x, y + (h - 0.3) / 2.0, z], [w * 0.7, h - 0.3, d * 0.55], BEAM)


def net(b: ArenaArea, a, c, h: float, colour: str = "#8fa07e") -> None:
    """A fishing net hung out along a line between two points."""
    dx, dz = c[0] - a[0], c[2] - a[2]
    n = math.hypot(dx, dz)
    b.box([(a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0 - h / 2.0, (a[2] + c[2]) / 2.0], [n, h, 0.08], colour,
          r=[0.0, math.atan2(-dz, dx), 0.0], decal="hulltown_net", collide=False, alpha=-1.0)


# ========================================================== the rock and the sea
def _sea(isle: Isle) -> None:
    b = isle.b
    hx, hz = HALF
    m = b.margin
    whole = (-hx - m, hx + m, -hz - m, hz + m)
    docks = [side_of((60.0, 114.0, -72.0, -22.0), X) for X in (1.0, -1.0)]
    pits = [side_of(r, X) for r in (DOCK, (CULVERT[0], DOCK[0], CULVERT[2], CULVERT[3]), CULVERT_N) for X in (1.0, -1.0)]
    beds = ("#3f7480", "#39697a", "#467c86")
    for k, piece in enumerate(carve(whole, docks)):
        # in big studded squares, so the moon's path shows on it
        x0, x1, z0, z1 = piece
        nx, nz = max(1, int(round((x1 - x0) / 46.0))), max(1, int(round((z1 - z0) / 46.0)))
        for i in range(nx):
            for j in range(nz):
                box(b, x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx, SEABED - 3.0, SEABED,
                    z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz, beds[(i + j * 2 + k) % 3], studs=True)
    for r in docks:
        for piece in carve(r, pits):
            box(b, piece[0], piece[1], SEABED - 8.0, SEABED, piece[2], piece[3], beds[0], studs=True)
    # (no sea inside the rock: the bilges' channels have their own)
    rock = [(-111.4, 111.4, -81.4, 63.5)] + [side_of((78.6, 111.4, 63.5, 119.4), X) for X in (1.0, -1.0)]
    for piece in carve(whole, pits + rock):
        isle.water(piece, SEABED, colour="#1c6f8a", alpha=0.62)
    far = 1500.0
    for x0, x1, z0, z1 in ((-hx - m - far, -hx - m, -hz - m - far, hz + m + far),
                           (hx + m, hx + m + far, -hz - m - far, hz + m + far),
                           (-hx - m, hx + m, -hz - m - far, -hz - m),
                           (-hx - m, hx + m, hz + m, hz + m + far)):
        b.box([(x0 + x1) / 2.0, (SEABED + SEA_TOP) / 2.0, (z0 + z1) / 2.0], [x1 - x0, SEA_TOP - SEABED, z1 - z0],
              "#1c6f8a", material="glass", alpha=0.7, collide=False)
        # (and the bottom of it, under the scenery out there)
        box(b, x0, x1, SEABED - 2.0, SEABED - 0.06, z0, z1, "#1f5468", collide=False)


def _quays(isle: Isle) -> None:
    """The rock the city stands on, faced in stone: a quay down each side
    and out along the harbour moles, the Strand in the south, the boardwalk
    and the careening beach in the north."""
    b = isle.b
    rng = isle.rng
    base = SEABED
    for X in (1.0, -1.0):
        quay = (78.0, SHORE, -82.0, 120.0)
        holes = [DOCK, (78.0, DOCK[0], CULVERT[2], CULVERT[3])]
        for k, piece in enumerate(carve(quay, holes)):
            r = side_of(piece, X)
            box(b, r[0], r[1], base, QUAY, r[2], r[3], ROCK[k % 3])
        # the lane over the culvert
        r = side_of(holes[1], X)
        box(b, r[0], r[1], 1.0, QUAY, r[2], r[3], ROCK[1])
        stood = [DOCK, (78.0, 101.0, -8.0, 8.0), CAPSIZED, (78.0, 80.0, -76.0, -60.0), MOLE_TOWER]
        setts(b, side_of((78.0, SHORE, -82.0, 120.0), X), QUAY, holes=[side_of(h, X) for h in stood], seed=3)
        # the kerb along the water's edge, iron rings and bollards on it
        for z0, z1 in ((-82.0, -68.0), (-38.0, -18.6), (-11.4, 11.4), (18.6, 120.0)):
            n = max(1, int(round((z1 - z0) / 9.0)))
            for k in range(n):
                a, c = z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n
                xa, xb = span(X, SHORE - 1.1, SHORE + 0.35)
                box(b, xa, xb, QUAY - 1.6, QUAY + 0.55, a + 0.05, c - 0.05, SETTS[(k * 3 + 1) % 4])
        for z in (-77.0, -28.0, -21.0, 26.0, 44.0, 62.0, 88.0, 116.0):
            _bollard(b, X * (SHORE - 2.6), z, QUAY)
        # rocks and weed at the foot of the quay, steps up out of the sea
        for z in (-30.0, 36.0, 70.0, 104.0):
            _sea_steps(b, X, z)
        for k in range(16):
            z = -80.0 + k * 13.0 + rng.uniform(-3.0, 3.0)
            if any(abs(z - q) < 7.0 for q in (-30.0, 36.0, 70.0, 104.0)) or -22.0 < z < 22.0 or -70.0 < z < -36.0:
                continue
            w, d, h = rng.uniform(2.6, 5.0), rng.uniform(3.0, 6.5), rng.uniform(1.4, 3.6)
            box(b, X * (SHORE + 0.3), X * (SHORE + 0.3 + w), base, base + h, z - d / 2.0, z + d / 2.0,
                ("#46525c", "#3f4a54", "#525e66")[k % 3], studs=True)
    # the moles' ends and the harbour's sides
    for X in (1.0, -1.0):
        for k in range(5):
            a, c = 80.0 + 40.0 * k / 5.0, 80.0 + 40.0 * (k + 1) / 5.0
            xa, xb = span(X, 77.65, 79.1)
            box(b, xa, xb, QUAY - 1.6, QUAY + 0.55, a + 0.05, c - 0.05, SETTS[(k * 3) % 4])
        xa, xb = span(X, 79.1, 110.9)
        for k in range(4):
            box(b, xa + (xb - xa) * k / 4 + 0.05, xa + (xb - xa) * (k + 1) / 4 - 0.05, QUAY - 1.6, QUAY + 0.55, 118.9,
                120.35, SETTS[(k * 3 + 2) % 4])
        for z in (90.0, 108.0):
            _bollard(b, X * 80.6, z, QUAY)
    # the Strand: planked over the water, the canal's cut through it
    for X in (1.0, -1.0):
        r = side_of((4.0, 78.0, 64.0, STRAND), X)
        box(b, r[0], r[1], base, QUAY, r[2], r[3], ROCK[2])
        planks(b, side_of((4.0, 78.0, 64.0, STRAND), X), QUAY, "x", QUAYWOOD, holes=[side_of((0.0, 44.0, 64.0, 71.0), X)],
               seed=2 if X > 0 else 5)
        for k in range(8):
            a, c = 4.0 + 73.6 * k / 8.0, 4.0 + 73.6 * (k + 1) / 8.0
            xa, xb = span(X, a + 0.05, c - 0.05)
            box(b, xa, xb, QUAY - 0.5, QUAY + 0.5, STRAND - 0.5, STRAND + 0.4, QUAYWOOD[(k * 3) % 4])
            b.cyl([X * (a + 0.8), (base + QUAY - 0.5) / 2.0, STRAND + 0.9], [1.3, QUAY - 0.5 - base, 1.3], TIMBER)
        for x in (14.0, 34.0, 54.0, 70.0):
            _bollard(b, X * x, STRAND - 2.0, QUAY)
    box(b, -4.0, 4.0, QUAY - 0.8, QUAY, 69.0, STRAND, ROCK[0])
    planks(b, (-4.0, 4.0, 69.0, STRAND), QUAY, "z", QUAYWOOD, seed=1)
    box(b, -4.0, 4.0, QUAY - 0.5, QUAY + 0.5, STRAND - 0.5, STRAND + 0.4, QUAYWOOD[1])
    box(b, -4.0, 4.0, base, BED, 63.5, STRAND, "#2f5f62")
    # the boardwalk in the north, and the beach going down from it in steps
    box(b, -78.0, 78.0, base, QUAY, -82.0, -74.0, ROCK[1])
    planks(b, (-78.0, 78.0, -82.0, -74.0), QUAY, "x", QUAYWOOD,
           holes=[side_of((20.0, 50.0, -81.0, -74.0), X) for X in (1.0, -1.0)] +
           [side_of((64.0, 78.0, -76.0, -74.0), X) for X in (1.0, -1.0)], seed=4)
    for k, (z0, z1, y) in enumerate(((-91.0, -82.0, 1.2), (-100.0, -91.0, 0.4), (-108.0, -100.0, -0.4),
                                     (-114.0, -108.0, -1.4), (-118.5, -114.0, -2.2))):
        half = (108.0, 104.0, 98.0, 90.0, 80.0)[k]
        n = int(half * 2 // 15)
        for i in range(n):
            a, c = -half + 2 * half * i / n, -half + 2 * half * (i + 1) / n
            p = box(b, a, c, base, y, z0, z1, SAND[(i * 2 + k) % 3], studs=True)
            FLOORS.add(id(p))


def _bollard(b: ArenaArea, x: float, z: float, y: float) -> None:
    b.cyl([x, y + 0.8, z], [1.3, 1.6, 1.3], IRON, material="metal")
    b.cyl([x, y + 1.7, z], [1.8, 0.4, 1.8], IRON, material="metal", collide=False)
    b.cyl([x, y + 0.75, z], [1.75, 0.5, 1.75], ROPE, collide=False)


def _sea_steps(b: ArenaArea, X: float, z: float) -> None:
    """Weedy steps up out of the sea onto the quay."""
    for k, (d, y) in enumerate(((0.0, 1.0), (2.2, -0.2), (4.4, -1.6))):
        xa, xb = span(X, SHORE + 0.35 + d, SHORE + 2.55 + d)
        box(b, xa, xb, SEABED, y, z - 4.0, z + 4.0, (SETTS[1], "#56706a", "#466058")[k], studs=True)


# ================================================================== the bilges
def _mass(isle: Isle) -> None:
    """The lowest tier of wrecks, jammed together: a solid, with the holds
    that were broken through into each other hollowed out of it."""
    b = isle.b
    body = (-77.6, 77.6, -73.6, 63.6)
    rooms = [GREAT, (GATE[0], GATE[1], 30.0, 63.6), (KEELSON[0], KEELSON[1], -73.6, -24.0)]
    for X in (1.0, -1.0):
        rooms += [side_of(r, X) for r in ((27.0, 77.6, HOLD_N[2], HOLD_N[3]), (27.0, 77.6, HOLD_S[2], HOLD_S[3]), BALLAST,
                                          (CULVERT[0], 77.6, CULVERT[2], CULVERT[3]), CULVERT_N, SHOP_Q)]
    for k, piece in enumerate(carve(body, rooms)):
        box(b, piece[0], piece[1], SEABED, 11.0, piece[2], piece[3], ("#4a3a30", "#443529", "#4f3e33")[k % 3])
    for X in (1.0, -1.0):
        # over the culvert, over its flight, the shops' floors
        r = side_of((CULVERT[0], 77.6, CULVERT[2], CULVERT[3]), X)
        box(b, r[0], r[1], 3.4, 11.0, r[2], r[3], "#4a3a30")
        r = side_of(CULVERT_N, X)
        box(b, r[0], r[1], 9.0, 11.0, r[2], r[3], "#4a3a30")
        r = side_of(SHOP_Q, X)
        box(b, r[0], r[1], SEABED, QUAY, r[2], r[3], "#4a3a30")
        # the tower's foot
        for r in ((77.6, 80.0, -76.0, -60.0), (64.0, 77.6, -76.0, -73.6)):
            r = side_of(r, X)
            box(b, r[0], r[1], SEABED, 11.0, r[2], r[3], ROCK[1])
        for r in ((78.0, 80.0, -76.0, -60.0), (64.0, 78.0, -76.0, -74.0)):
            r = side_of(r, X)
            box(b, r[0], r[1], 11.0, L2, r[2], r[3], ROCK[0])


def _walk(b: ArenaArea, r: Rect, axis: str, seed: int = 0) -> None:
    box(b, r[0], r[1], SEABED, BILGE, r[2], r[3], "#3a2e26")
    planks(b, r, BILGE, axis, WET, seed=seed)


def _channel(b: ArenaArea, r: Rect, bed: float = BED) -> None:
    """A run of the harbour's own water, bilge green, glowing a little."""
    box(b, r[0], r[1], SEABED, bed, r[2], r[3], "#2c5a52", studs=True)
    box(b, r[0] + 0.02, r[1] - 0.02, bed, SEA_TOP, r[2] + 0.02, r[3] - 0.02, "#1f8a86", material="glass", alpha=0.55, collide=False)
    box(b, r[0], r[1], SEA_TOP - 0.5, SEA_TOP - 0.42, r[2], r[3], BILGE_GREEN, material="neon", alpha=0.26,
        collide=False)
    w, d = r[1] - r[0], r[3] - r[2]
    n = max(1, int(round(max(w, d) / 13.0)))
    for k in range(n):
        f = (k + 0.5) / n
        x, z = (r[0] + w * f, (r[2] + r[3]) / 2.0) if w > d else ((r[0] + r[1]) / 2.0, r[2] + d * f)
        light(x, SEA_TOP + 0.6, z, 13.0, 0.75, GREEN, floor=-3.0)


def lining(b: ArenaArea, face: str, at: float, lo: float, hi: float, y0: float, y1: float, every: float = 9.5,
           tones: Sequence[str] = INNER, rib: str = RIB, seed: int = 0, knees: bool = False, ribs: bool = True) -> None:
    """The inside of a hull: lengths of planking, a rib every so often and a
    knee from each up under the deck beams."""
    if hi - lo < 0.8:
        return
    n = max(1, int(round((y1 - y0) / 6.0)))
    h = (y1 - y0) / n
    m = max(1, int(round((hi - lo) / 10.0)))
    for r in range(n):
        for k in range(m):
            a, c = lo + (hi - lo) * k / m, lo + (hi - lo) * (k + 1) / m
            on(b, face, at, a, c, y0 + h * r, y0 + h * (r + 1), -0.1, 0.12 + 0.05 * (r % 2), tones[(r * 2 + k + seed) % len(tones)],
               decal="hulltown_seam3" if h < 7.0 else "hulltown_seam5", collide=False)["dw"] = 1
    if not ribs:
        return
    # one solid for the wall, as deep as its ribs
    x0, z0 = spot(face, at, lo + 0.05, 0.0)
    x1, z1 = spot(face, at, hi - 0.05, 0.73)
    ghost(b, x0, x1, y0, y1 - 0.04, z0, z1)
    k = max(1, int(round((hi - lo) / every)))
    for i in range(k + 1):
        u = lo + 0.6 + (hi - lo - 1.2) * i / k
        on(b, face, at, u - 0.45, u + 0.45, y0, y1 - 0.02, 0.0, 0.75, rib, collide=False)
        if knees and y1 - y0 > 7.5:
            x0, z0 = spot(face, at, u - 0.4, 0.75)
            x1, z1 = spot(face, at, u + 0.4, 3.2)
            high = {"x+": "x-", "x-": "x+", "z+": "z-", "z-": "z+"}[face]
            slope(b, min(x0, x1), max(x0, x1), y1 - 2.9, y1 - 0.85, min(z0, z1), max(z0, z1), high, rib, under=True)


def _bilges(isle: Isle) -> None:
    """The Bilges: the lowest holds of the lowest wrecks, broken through into
    one another, the harbour in their channels: the Great Bilge with the Moon
    Pool in the middle, two holds out to either quay, Ballast Row between
    them, the water gate south and the keelson walk north."""
    b = isle.b
    # ---- the floors: walks a step over the water, and the channels
    for k, r in enumerate(carve(GREAT, [POOL])):
        _walk(b, r, "x" if r[1] - r[0] > r[3] - r[2] else "z", seed=k)
    _channel(b, POOL, POOLBED)
    _channel(b, (-4.0, 4.0, 30.0, 63.5))
    for X in (1.0, -1.0):
        _walk(b, side_of((4.0, 11.0, 30.0, 57.0), X), "z", seed=1)
        stairs(b, "z", 57.0, 63.6, *span(X, 4.0, 11.0), BILGE, QUAY, SETTS, fill=SEABED, rise=0.87)
        # the keelson walk: the great timber down the middle, water either side
        _channel(b, side_of((5.5, 9.0, -67.0, -24.0), X))
        _walk(b, side_of((5.5, 9.0, -68.0, -67.0), X), "x")
        # the north hold
        _channel(b, side_of((27.0, 60.0, -24.0, -20.5), X))
        _walk(b, side_of((27.0, 60.0, -20.5, -10.0), X), "x", seed=2)
        _walk(b, side_of((60.0, 71.6, -24.0, -10.0), X), "x", seed=3)
        a0, a1 = X * 71.6, X * 77.6
        stairs(b, "x", a0, a1, -24.0, -10.0, BILGE, QUAY, SETTS, fill=SEABED, rise=0.87)
        # the south hold
        _channel(b, side_of((27.0, 66.0, 24.5, 28.0), X))
        _walk(b, side_of((27.0, 66.0, 12.0, 24.5), X), "x", seed=4)
        _walk(b, side_of((66.0, 71.6, 12.0, 28.0), X), "x", seed=5)
        stairs(b, "x", a0, a1, 12.0, 28.0, BILGE, QUAY, SETTS, fill=SEABED, rise=0.87)
        _walk(b, side_of(BALLAST, X), "x", seed=6)
        # the culvert: from the dry dock's floor, and up its flight
        r = side_of((CULVERT[0], DOCK[0], CULVERT[2], CULVERT[3]), X)
        box(b, r[0], r[1], DOCKF - 1.0, DOCKF, r[2], r[3], "#39505a", studs=True)
        r = side_of((CULVERT_N[0], CULVERT_N[1], -49.0, -46.0), X)
        box(b, r[0], r[1], DOCKF - 1.0, DOCKF, r[2], r[3], "#39505a", studs=True)
        lo, hi = span(X, CULVERT_N[0], CULVERT_N[1])
        stairs(b, "z", -46.0, -31.0, lo, hi, DOCKF, BILGE, SETTS, fill=DOCKF - 1.0, rise=1.0)
        r = side_of((CULVERT_N[0], CULVERT_N[1], -31.0, -24.0), X)
        box(b, r[0], r[1], DOCKF - 1.0, BILGE, r[2], r[3], "#3a2e26")
        planks(b, r, BILGE, "z", WET, seed=7)
        for z in (-49.0, -57.0):
            f = "z-" if z > -53.0 else "z+"
            u0, u1 = span(X, 70.0 if z > -53.0 else CULVERT[0], DOCK[0])
            _stonework(b, f, z, u0, u1, DOCKF, 1.0, seed=int(-z))
        _stonework(b, "x+" if X > 0 else "x-", X * CULVERT[0], -57.0, -24.0, DOCKF, 3.0, seed=2)
        _stonework(b, "x-" if X > 0 else "x+", X * CULVERT_N[1], -49.0, -24.0, DOCKF, 3.0, seed=5)
        for z in (-42.0, -33.0):
            wall_lamp(b, "x+" if X > 0 else "x-", X * CULVERT[0], z, 4.6 + (z + 42.0) * 0.35, reach=1.4, kind=0,
                      floor=DOCKF - 1.0, spread=0.0)
        lantern(b, X * 70.0, 3.3, -53.0, 1.2, 1, floor=DOCKF, spread=10.0)
        lantern(b, X * 80.0, 0.95, -53.0, 0.5, 0, floor=DOCKF, spread=10.0)
    r = (-5.5, 5.5, -68.0, -24.0)
    _walk(b, r, "z", seed=8)
    stairs(b, "z", -68.0, -73.6, -9.0, 9.0, BILGE, QUAY, SETTS, fill=SEABED, rise=0.87)
    # ---- the walls: the insides of hulls
    n = 0
    for X in (1.0, -1.0):
        inn, out = ("x-", "x+") if X > 0 else ("x+", "x-")
        lining(b, inn, X * 9.0, -73.6, -24.0, BILGE, 11.0, seed=n, knees=True)
        lining(b, inn, X * 11.0, 30.0, 63.6, BILGE, 11.0, seed=1, knees=True)
        lining(b, inn, X * 27.0, -10.0, 12.0, BILGE, 11.0, seed=2, knees=True)
        lining(b, inn, X * 27.0, 28.0, 30.0, BILGE, 11.0, seed=2, ribs=False)
        lining(b, "z+", -24.0, *span(X, 9.0, 27.0), BILGE, 11.0, seed=3, knees=True)
        lining(b, "z-", 30.0, *span(X, 11.0, 27.0), BILGE, 11.0, seed=4, knees=True)
        lining(b, "z+", -24.0, *span(X, 27.0, 62.0), BILGE, 11.0, seed=5, knees=True)
        lining(b, "z+", -24.0, *span(X, 70.0, 77.6), BILGE, 11.0, seed=5, knees=True)
        lining(b, "z-", -10.0, *span(X, 27.0, 44.0), BILGE, 11.0, seed=6, knees=True)
        lining(b, "z-", -10.0, *span(X, 58.0, 77.6), BILGE, 11.0, seed=7, knees=True)
        lining(b, "z+", 12.0, *span(X, 27.0, 44.0), BILGE, 11.0, seed=8, knees=True)
        lining(b, "z+", 12.0, *span(X, 58.0, 77.6), BILGE, 11.0, seed=9, knees=True)
        lining(b, "z-", 28.0, *span(X, 27.0, 77.6), BILGE, 11.0, seed=10, knees=True)
        lining(b, out, X * 44.0, -10.0, 12.0, BILGE, 11.0, seed=11, every=11.0)
        lining(b, inn, X * 58.0, -10.0, 12.0, BILGE, 11.0, seed=12, every=5.5)
        for area in ((27.0, 77.6, -24.0, -10.0), (27.0, 77.6, 12.0, 28.0), BALLAST):
            ceiling(b, side_of(area, X), 11.0, "x", seed=n)
        n += 1
    ceiling(b, GREAT, 11.0, "x", holes=[WELL, HATCH, mirror(HATCH)], seed=2)
    ceiling(b, (-11.0, 11.0, 30.0, 63.6), 11.0, "z", seed=1)
    ceiling(b, (-9.0, 9.0, -73.6, -24.0), 11.0, "z", seed=3)
    # ---- the lamps: amber along the walks, green over the water
    for X in (1.0, -1.0):
        for x, z, k in ((20.0, -17.0, 0), (20.0, 26.5, 0), (16.0, -3.0, 1), (34.0, -14.0, 0), (48.0, -17.0, 0), (66.0, -17.0, 0),
                        (36.0, 18.0, 0), (51.0, 18.0, 0), (66.0, 20.0, 0), (51.0, 1.0, 1), (7.5, 40.0, 0), (7.5, 53.0, 0)):
            lantern(b, X * x, 10.15, z, 1.9, k, r=20.0, s=1.25, floor=BILGE, spread=13.0)
        for x, z in ((42.0, -22.4), (56.0, -22.4), (44.0, 26.3), (60.0, 26.3)):
            lantern(b, X * x, 10.15, z, 3.4, 1, r=15.0, floor=BED, spread=0.0)
    for z in (-34.0, -47.0, -60.0):
        lantern(b, 0.0, 10.15, z, 1.9, 0, r=20.0, s=1.25, floor=BILGE, spread=13.0)
    lantern(b, 0.0, 10.15, -15.0, 1.9, 0, r=20.0, floor=BILGE, spread=13.0)
    light(0.0, 1.5, 12.0, 30.0, 1.2, GREEN, floor=-3.0)


def _stonework(b: ArenaArea, face: str, at: float, lo: float, hi: float, y0: float, y1: float, seed: int = 0) -> None:
    """A wall of big wet stones, in courses."""
    n = max(1, int(round((y1 - y0) / 2.8)))
    h = (y1 - y0) / n
    for r in range(n):
        m = max(1, int(round((hi - lo) / 8.0)))
        cut = 0.5 if (r + seed) % 2 and m > 1 else 0.0
        edges = sorted({round(e, 3) for e in [lo] + [lo + (hi - lo) * (k + cut) / m for k in range(0 if cut else 1, m)] + [hi]})
        for k, (a, c) in enumerate(zip(edges, edges[1:])):
            on(b, face, at, a + 0.05, c - 0.05, y0 + h * r + 0.05, y0 + h * (r + 1) - 0.05, -0.1,
               0.06 + 0.04 * ((r * 3 + k * 5 + seed) % 3), ("#6b7882", "#616e78", "#76838c", "#5c7670")[(r * 5 + k * 3 + seed) % 4],
               collide=False, decal="hulltown_stone%d" % ((r + k * 2 + seed) % 3))["dw"] = 1


# ==================================================== the first tier: the quayside
# whose wreck is whose: (west, east) of each pair
WRECKS = {
    "quay_n": (("FORTUNE'S FOOL", "teal"), ("SAFE RETURN", "rose")),
    "quay_s": (("MISS TAKE", "cream"), ("NEVER AGAIN", "ochre")),
    "strand": (("THE CORK SCREW", "bottle"), ("LEGLESS", "oxblood")),
    "north": (("SECOND BEST", "violet"), ("PROBABLY FINE", "copper")),
    "alley_n": (("KNOT GUILTY", "oxblood"), ("PIER PRESSURE", "navy")),
    "alley_s": (("SEAS THE DAY", "ochre"), ("AYE CARUMBA", "teal")),
    "square": (("OLD CONTENTMENT", "navy"), ("OLD CONTENTMENT", "navy")),
    "loft": (("PATIENCE", "copper"), ("PRUDENCE", "rose")),
    "sister": (("MERRY WIDOW", "oxblood"), ("SORRY BRIDE", "navy")),
    "tower": (("UPRIGHT CITIZEN", "bottle"), ("STERN LETTER", "violet")),
    "capsized": (("BOTTOMS UP", "oxblood"), ("KEEL OVER", "tar")),
}


def wreck(which: str, X: float) -> Tuple[str, str]:
    return WRECKS[which][0 if X < 0 else 1]


def _mouth(b: ArenaArea, face: str, at: float, lo: float, hi: float, d0: float, d1: float, y0: float, y1: float,
           head: float, paint: str, text: str, seed: int = 0) -> None:
    """A way into the bilges: a wreck's side with a great hole stove in it,
    knees in its corners, words over it, a lantern either side."""
    side(b, face, at, lo, hi, y0, y1, paint, doors=[(d0, d1, head)], seed=seed)
    for u, w, k in ((d0, 2.6, 1.0), (d1, 2.6, -1.0)):
        a, c = sorted((u, u + k * w))
        x0, z0 = spot(face, at, a, -0.4)
        x1, z1 = spot(face, at, c, 0.7)
        if face[0] == "x":
            high = "z-" if k > 0 else "z+"
        else:
            high = "x-" if k > 0 else "x+"
        slope(b, min(x0, x1), max(x0, x1), head - 2.0, head, min(z0, z1), max(z0, z1), high, PAINT[paint][2], under=True)
    words(b, face, at, (d0 + d1) / 2.0, head + 1.2, 0.95, text, d=1.0, fit=d1 - d0)
    for u in (d0 - 1.5, d1 + 1.5):
        wall_lamp(b, face, at, u, head - 0.6, reach=2.2, drop=0.4)


def _tier1(isle: Isle) -> None:
    """The first tier seen from the quays: the wrecks that came first, side
    by side round the rock, their decks the streets above; the ways into the
    Bilges between them, and the great stairs."""
    b = isle.b
    slabs(b, T1, L2, 1.0, holes=[HATCH, mirror(HATCH), WELL])
    for X in (1.0, -1.0):
        f = fx(X)
        at = X * 78.0
        name, paint = wreck("quay_n", X)
        broadside(b, f, at, -60.0, -26.5, QUAY, L2, paint, name=name, seed=1, posts="both")
        _mouth(b, f, at, -26.5, -8.0, -22.5, -11.5, QUAY, L2, QUAY + 7.6, "tar", "THE BILGES", seed=2)
        _mouth(b, f, at, 8.0, 30.0, 13.5, 25.5, QUAY, L2, QUAY + 7.6, "grey", "THE BILGES", seed=3)
        name, paint = wreck("quay_s", X)
        transom(b, f, at, 30.0, 47.0, QUAY, L2, paint, name=name, top=0.0, seed=2, lamps=False)
        broadside(b, f, at, 47.0, 64.0, QUAY, L2, paint, seed=4)
        # the great stair up to Keel Alley
        stairs(b, "x", X * 100.0, X * 78.0, -8.0, 8.0, QUAY, L2, SETTS, fill=QUAY)
        for z in (-8.6, 8.6):
            parapet(b, "x", X * 100.0, X * 78.0, z, QUAY, L2, "#6d7780", cap=SETTS[2], t=1.2, h=1.9, base=QUAY, every=2)
            for x, y in ((99.0, 4.9), (89.0, 9.9)):
                b.cyl([X * x, y + 2.2, z], [0.5, 4.4, 0.5], BEAM)
                post_lantern(b, X * x, y + 4.4, z, big=1.2, r=19.0, floor=QUAY)
        for x, y in ((97.0, 3.0), (89.0, 7.0), (81.0, 11.0)):
            pool(b, X * x, y + 0.4, 0.0, 9.0)
        # the Strand's front: a stern with a shop in it
        lo, hi = span(X, 44.0, 78.0)
        name, paint = wreck("strand", X)
        d0, d1 = span(X, 58.2, 65.0)
        transom(b, "z+", 64.0, lo, hi, QUAY, L2, paint, name=name, door=(d0, d1, QUAY + 7.4), top=0.0, seed=3, lamps=False)
        for u in (d0 - 2.0, d1 + 2.0):
            wall_lamp(b, "z+", 64.0, u, QUAY + 8.0, reach=2.4, drop=0.4)
        # the north front: the boardwalk
        name, paint = wreck("north", X)
        lo, hi = span(X, 20.0, 64.0)
        broadside(b, "z-", -74.0, lo, hi, QUAY, L2, paint, seed=5, clear=[span(X, 20.0, 44.0)])
        # the stairs up from the beach
        stairs(b, "x", X * 50.0, X * 28.0, -81.0, -74.95, QUAY, L2, WET, fill=QUAY)
        parapet(b, "x", X * 50.0, X * 28.0, -81.4, QUAY, L2, PAINT[paint][1], base=QUAY, every=2, h=2.2)
        r = side_of((20.0, 28.0, -81.7, -74.95), X)
        box(b, r[0], r[1], QUAY, 11.0, r[2], r[3], TIMBER)
        slabs(b, side_of((20.0, 28.0, -81.7, -74.0), X), L2)
        planks(b, side_of((20.0, 28.0, -81.7, -74.0), X), L2, "x", WET)
        bulwark(b, "x", -81.4, *span(X, 20.0, 28.0), L2, paint)
        bulwark(b, "z", X * 20.3, -81.7, -74.0, L2, paint)
        # the wreck behind the double stair up from the Strand to the square
        broadside(b, "z+", 64.0, *span(X, 11.0, 44.0), QUAY, L2, "grey" if X > 0 else "tar", seed=3, posts="none", ports=6.6,
                  clear=[span(X, 11.0, 24.0)])
        # the double stair itself
        stairs(b, "x", X * 44.0, X * 20.0, 64.95, 71.0, QUAY, L2, SETTS, fill=QUAY)
        parapet(b, "x", X * 44.0, X * 20.0, 71.4, QUAY, L2, "#6d7780", cap=SETTS[2], t=0.9, h=2.0, base=QUAY, every=2)
        r = side_of((11.0, 20.0, 64.95, 71.8), X)
        box(b, r[0], r[1], QUAY, 11.0, r[2], r[3], "#58626c")
        _stonework(b, "z+", 71.8, *span(X, 11.0, 20.0), QUAY, 11.0, seed=1)
        _stonework(b, "x-" if X > 0 else "x+", X * 11.0, 64.95, 71.8, QUAY, 11.0, seed=2)
        wall_lamp(b, "z+", 71.9, X * 15.5, QUAY + 8.0, reach=2.2, drop=0.6, spread=13.0)
        # under the flight: the wall it stands on, portholes in it, planters along its foot
        for k, x in enumerate((23.4, 28.4, 33.4)):
            top = QUAY + (44.0 - x) / 2.4
            _stonework(b, "z+", 71.85, *span(X, x - 2.5, x + 2.5), QUAY, top - 0.6, seed=k + 3)
            if k < 2:
                b.cyl([X * x, QUAY + 4.0, 72.0], [2.6, 0.4, 2.6], GOLD, collide=False, r=[math.pi / 2.0, 0.0, 0.0])
                b.cyl([X * x, QUAY + 4.0, 72.1], [2.0, 0.34, 2.0], GLOWS[k], collide=False, material="neon", r=[math.pi / 2.0, 0.0, 0.0])
                light(X * x, QUAY + 4.0, 74.0, 12.0, 0.8)
        dinghy(b, X * 30.0, QUAY, 73.6, "x", X, 8.0, 2.4, 1.6, "oxblood" if X < 0 else "navy", fill="#3c6a44", solid=True, tall=1.9)
        for k in range(6):
            b.box([X * (27.0 + k * 1.0), QUAY + 2.3, 73.6], [0.85, 1.2, 0.9], ("#4f9a4a", "#3f8a44")[k % 2], collide=False)
            b.box([X * (27.0 + k * 1.0), QUAY + 3.0, 73.7], [0.5, 0.5, 0.5], ("#e8542e", "#ffd84a", "#de8092")[k % 3], collide=False)
        b.cyl([X * 43.2, QUAY + 2.6, 72.4], [0.6, 5.2, 0.6], BEAM)
        post_lantern(b, X * 43.2, QUAY + 5.2, 72.4, big=1.3, spread=12.0)
    # the keelson walk's mouth
    _mouth(b, "z-", -74.0, -20.0, 20.0, -7.0, 7.0, QUAY, L2, QUAY + 7.6, "tar", "THE KEELSON WALK", seed=6)
    # the landing over the water gate
    slabs(b, (-20.0, 20.0, 64.0, 71.8), L2)
    planks(b, (-20.0, 20.0, 64.0, 71.8), L2, "x", WET, seed=4)
    bulwark(b, "x", 71.5, -20.0, 20.0, L2, "tar", lamps=13.0, spread=11.0)
    side(b, "z+", 64.0, -11.0, 11.0, 9.4, 11.0, "tar", posts="none", solid=False)
    words(b, "z+", 71.8, 0.0, 10.7, 2.5, "HULLTOWN", d=0.2)
    words(b, "z+", 71.8, 0.0, 8.05, 0.75, "FOUNDED BY ACCIDENT", d=0.1)


def _streets1(isle: Isle) -> None:
    """The decks of the first tier, planked: Keel Alley down each side, the
    corners, Washing Row's foot in the north, Figurehead Square's floor."""
    b = isle.b
    for X in (1.0, -1.0):
        s = 1 if X > 0 else 3
        planks(b, side_of((58.0, 78.0, -44.0, 36.0), X), L2, "z", WET, seed=s, holes=[side_of((71.0, 78.0, 18.0, 34.0), X)])
        planks(b, side_of((50.0, 78.0, -60.0, -44.0), X), L2, "z", WET, seed=s + 1)
        planks(b, side_of((50.0, 64.0, -74.0, -60.0), X), L2, "z", WET, seed=s + 2)
        name, paint = wreck("quay_n", X)
        bulwark(b, "z", X * 77.6, -60.0, -8.6, L2, paint, lamps=17.0, spread=10.0)
        name, paint = wreck("quay_s", X)
        bulwark(b, "z", X * 77.6, 8.6, 64.0, L2, paint, gaps=[(39.0, 46.0)], lamps=17.0, spread=10.0)
        name, paint = wreck("strand", X)
        bulwark(b, "x", 63.6, *span(X, 20.0, 77.3), L2, paint, lamps=14.0, spread=10.0)
        name, paint = wreck("north", X)
        bulwark(b, "x", -73.6, *span(X, 28.0, 64.0), L2, paint, lamps=17.0, spread=10.0)
        # "the leap": a gap in the rail, a heap of old sails on the quay below
        for k, (w, d, h) in enumerate(((7.0, 6.4, 1.0), (6.0, 5.4, 0.8), (4.6, 4.0, 0.6))):
            y = QUAY + (0.0, 1.0, 1.8)[k]
            xa, xb = span(X, 78.9 + k * 0.4, 78.9 + w - k * 0.4 - 2.4)
            box(b, xa, xb, y, y + h, 42.5 - d / 2.0, 42.5 + d / 2.0, CANVAS[k])
        for z in (38.7, 46.3):
            b.box([X * 77.6, L2 + 2.0, z], [0.7, 4.0, 0.7], PAINT["tar"][2], collide=False)
    planks(b, (-50.0, 50.0, -74.0, -56.0), L2, "x", WET, seed=2)
    bulwark(b, "x", -73.6, -20.0, 20.0, L2, "tar", lamps=16.0, spread=10.0)
    # the square: a border of dark wood, a compass laid in the middle
    planks(b, (-78.0, 78.0, 36.0, 42.0), L2, "x", WET, seed=5)
    planks(b, (-78.0, 78.0, 58.0, 64.0), L2, "x", WET, seed=6)
    ring = (-12.0, 12.0, 42.0, 58.0)
    planks(b, (-78.0, 78.0, 42.0, 58.0), L2, "x", OAK, holes=[ring], seed=1)
    for i in range(6):
        for j in range(4):
            a, c = ring[0] + 4.0 * i, ring[2] + 4.0 * j
            tone = ("#2f7686", "#efe2c0", "#a03a32")[(i + j) % 2 if 0 < i < 5 and 0 < j < 3 else 2]
            p = box(b, a + 0.06, a + 3.94, L2 - 0.05, L2 + 0.06, c + 0.06, c + 3.94, tone, studs=True, collide=False)
            FLOORS.add(id(p))


# ==================================================== the second tier: Keel Alley
GATE_E: Rect = (37.0, 57.6, -6.2, 6.2)           # from Keel Alley into the market (east)
DOOR_1 = (-32.1, -25.9)                          # the shops' doors on the alley
DOOR_2 = (19.4, 25.6)
DOOR_R = (-52.1, -45.9)                          # the ropewalk's, at the corners
PASS_N: Rect = (10.0, 17.4, -42.0, -28.0)        # from the ropewalk into the market
STAIR_3: Rect = (22.0, 28.6, -7.0, 10.0)         # the hatch from the sail loft up to the poop
BOSUN: Rect = (71.0, 78.0, 18.0, 36.0)           # the bosun's stair, Keel Alley up to the Sister's side


def _tier2(isle: Isle) -> None:
    """The second tier, from its streets: the shops and gates along Keel
    Alley, the Old Contentment's broadside over the square, the flights up;
    and the solid of it round the market, the ropewalk and the shops."""
    b = isle.b
    rooms = [MARKET, ROPEWALK, (-9.0, 9.0, 34.0, 35.6)]
    for X in (1.0, -1.0):
        rooms += [side_of(r, X) for r in (GATE_E, PASS_N, SHOP_1, SHOP_2, (56.0, 57.6) + DOOR_1, (56.0, 57.6) + DOOR_2,
                                          (48.0, 49.6) + DOOR_R)]
    k = 0
    for body in ((-57.6, 57.6, -43.6, 35.6), (-49.6, 49.6, -55.6, -43.6)):
        for piece in carve(body, rooms):
            box(b, piece[0], piece[1], L2, 21.0, piece[2], piece[3], ("#7a5a40", "#735438", "#816046")[k % 3])
            k += 1
    box(b, -9.0, 9.0, 20.6, 21.0, 34.0, 35.6, BEAM)
    for X in (1.0, -1.0):
        for r, head in ((GATE_E, 20.6), (PASS_N, 20.4), ((56.0, 57.6) + DOOR_1, 19.8), ((56.0, 57.6) + DOOR_2, 19.8),
                        ((48.0, 49.6) + DOOR_R, 20.0)):
            r = side_of(r, X)
            box(b, r[0], r[1], head, 21.0, r[2], r[3], BEAM)
        f, at = fx(X), X * 58.0
        # ---- Keel Alley, north to south
        name, paint = wreck("alley_n", X)
        broadside(b, f, at, -44.0, -38.4, L2, L3, paint, ports=0, seed=1, lift=2.4)
        transom(b, f, at, -38.4, -14.0, L2, L3, paint, name=name, door=(DOOR_1[0], DOOR_1[1], 19.8), top=3.4, seed=1, lift=2.4)
        side(b, f, at, -14.0, 12.0, L2, 21.0, "tar", doors=[(-6.2, 6.2, 20.0)], seed=2)
        name, paint = wreck("alley_s", X)
        transom(b, f, at, 12.0, 36.0, L2, L3, paint, name=name, door=(DOOR_2[0], DOOR_2[1], 19.8), top=3.4, seed=4, lift=2.4)
        for u in (DOOR_1[0] - 1.9, DOOR_1[1] + 1.9, DOOR_2[0] - 1.9, DOOR_2[1] + 1.9):
            wall_lamp(b, f, at, u, L2 + 8.2, reach=2.4, drop=0.4, spread=10.0)
        for u in (-8.2, 8.2):
            wall_lamp(b, f, at, u, L2 + 7.4, reach=2.4, drop=0.6, kind=2 if X < 0 else 0, spread=11.0)
        words(b, f, at, 0.0, 20.75, 0.95, "ROPE MARKET", d=1.05)
        # the corner by the ropewalk's end
        side(b, "z-", -44.0, *span(X, 50.0, 58.0), L2, L3, paint, seed=3)
        side(b, f, X * 50.0, -56.0, -44.0, L2, L3, "ochre", doors=[(DOOR_R[0], DOOR_R[1], 20.0)], seed=2, posts="lo")
        wall_lamp(b, f, X * 50.0, -54.2, L2 + 8.0, reach=2.2, drop=0.4)
        words(b, f, X * 50.0, -49.0, 21.2, 0.8, "ROPEWALK", d=1.0)
        # the north front and the flight up to Washing Row
        name, paint = wreck("loft", X)
        broadside(b, "z-", -56.0, *span(X, 0.0, 50.0), L2, L3, paint, seed=6, name=name, posts="lo" if X < 0 else "hi")
        stairs(b, "x", X * 45.0, X * 24.0, -62.6, -56.95, L2, L3, WET, open_=True)
        for x in (43.0, 36.0, 29.0):
            y = L2 + (45.0 - x) / 21.0 * 10.0 - 0.9
            if y > L2 + 1.0:
                b.box([X * x, (L2 + y) / 2.0, -62.2], [0.8, y - L2, 0.8], BEAM)
        parapet(b, "x", X * 45.0, X * 24.0, -62.9, L2, L3, PAINT[paint][1], every=2, h=2.2)
        r = side_of((14.0, 24.0, -63.2, -56.0), X)
        slabs(b, (r[0], r[1], r[2], -56.3), L3)
        planks(b, r, L3, "x", WET)
        for x in (14.8, 23.2):
            box(b, X * x - 0.5, X * x + 0.5, L2, L3 - 1.0, -62.6, -61.6, BEAM)
        bulwark(b, "x", -62.9, *span(X, 14.0, 24.0), L3, paint)
        bulwark(b, "z", X * 14.3, -63.2, -56.0, L3, paint)
        # the square's front, with the flight up to the balcony against it
        lo, hi = span(X, 9.0, 58.0)
        broadside(b, "z+", 36.0, lo, hi, L2, L3, "navy", seed=7 if X > 0 else 8, posts="hi" if X > 0 else "lo", ports=5.6,
                  name="OLD CONTENTMENT" if X > 0 else "STILL AFLOAT, SORT OF")
        stairs(b, "x", X * 13.6, X * 34.0, 36.95, 42.4, L2, L3, OAK, open_=True)
        parapet(b, "x", X * 13.6, X * 34.0, 42.7, L2, L3, "#c8443a", cap=GOLD, every=2, h=2.2)
        for x in (20.0, 27.0):
            y = L2 + (x - 13.6) / 20.4 * 10.0 - 0.9
            b.box([X * x, (L2 + y) / 2.0, 42.0], [0.8, y - L2, 0.8], BEAM)
        r = side_of((34.0, 41.6, 36.0, 43.0), X)
        slabs(b, r, L3)
        planks(b, r, L3, "x", OAK)
        bulwark(b, "x", 42.7, *span(X, 34.0, 41.6), L3, "oxblood")
        bulwark(b, "z", X * 41.3, 36.0, 43.0, L3, "oxblood")
        for x in (34.8, 40.8):
            box(b, X * x - 0.5, X * x + 0.5, L2, L3 - 1.0, 41.6, 42.6, BEAM)
        # the bosun's stair to the Sister's entry port
        stairs(b, "z", 36.0, 18.0, *span(X, 71.6, 77.3), L2, L3, WET, open_=True)
        parapet(b, "z", 36.0, 18.0, X * 71.3, L2, L3, PAINT["copper" if X < 0 else "rose"][1], cap=GOLD, every=2, h=2.2)
        r = side_of((71.0, 78.4, 11.9, 18.0), X)
        slabs(b, r, L3)
        planks(b, r, L3, "x", WET)
        bulwark(b, "z", X * 78.1, 11.9, 18.0, L3, "tar")
        bulwark(b, "z", X * 71.3, 13.6, 18.0, L3, "tar")
        for z in (24.0, 30.0):
            y = L2 + (36.0 - z) / 18.0 * 10.0 - 0.9
            b.box([X * 71.7, (L2 + y) / 2.0, z], [0.8, y - L2, 0.8], BEAM)
        b.box([X * 71.7, (L2 + 21.0) / 2.0, 17.4], [0.8, 9.0, 0.8], BEAM)
    # the market's great door on the square
    for u in (-9.0, 9.0):
        a, c = (u - 0.9, u + 0.06) if u < 0 else (u - 0.06, u + 0.9)
        on(b, "z+", 36.0, a, c, L2, 20.6, -0.5, 1.3, GOLD)
    on(b, "z+", 36.0, -9.9, 9.9, 20.6, L3, -0.4, 1.1, "#a03a32")
    words(b, "z+", 36.0, 0.0, 21.5, 1.35, "THE ROPE MARKET", d=1.15)
    for u in (-3.4, 3.4):
        mast(b, u, 35.4, L2, 20.6, d=1.1, colour="#a03a32", hoops=3.0)


def _tier2_roof(isle: Isle) -> None:
    """The decks of the second tier: the streets round the third, planked --
    Washing Row in the north, the balcony over the square in the south --
    and the sail loft's floor inside it."""
    b = isle.b
    slabs(b, T2, L3, holes=[ATRIUM])
    slabs(b, T2N, L3)
    for X in (1.0, -1.0):
        planks(b, side_of((38.0, 58.0, -44.0, 36.0), X), L3, "z", WET, seed=2 if X > 0 else 4,
               holes=[side_of((38.0, 58.0, -9.4, 9.4), X)])
        for (lo, hi, gaps), paint in (((-43.7, -11.8, []), wreck("alley_n", X)[1]), ((11.8, 35.4, []), wreck("alley_s", X)[1])):
            bulwark(b, "z", X * 57.6, lo, hi, L3, paint, gaps=gaps, lamps=14.0, spread=9.0)
        bulwark(b, "x", 35.6, *span(X, 0.0, 58.0), L3, "navy", gaps=[span(X, 34.6, 41.0)], lamps=15.0, spread=9.0)
        bulwark(b, "x", -43.7, *span(X, 50.0, 58.0), L3, wreck("alley_n", X)[1])
        bulwark(b, "z", X * 49.6, -56.0, -43.7, L3, wreck("loft", X)[1])
        bulwark(b, "x", -55.6, *span(X, 0.0, 50.0), L3, wreck("loft", X)[1], gaps=[span(X, 14.6, 23.6)], lamps=16.0,
                spread=9.0)
    planks(b, (-50.0, 50.0, -56.0, -44.0), L3, "x", WET, seed=3)
    planks(b, (-38.0, 38.0, -44.0, -40.0), L3, "x", WET, seed=7)
    planks(b, (-38.0, 38.0, 20.0, 36.0), L3, "x", WET, seed=1)
    planks(b, LOFT, L3, "z", OAK, holes=[ATRIUM], seed=2)


# ================================================= the third tier: the loft, the poop
def _tier3(isle: Isle) -> None:
    b = isle.b
    door_e = (36.4, 37.6, -4.2, 4.2)
    rooms = [LOFT, (-3.6, 3.6, -39.6, -38.4), door_e, mirror(door_e)]
    for k, piece in enumerate(carve((-37.6, 37.6, -39.6, 19.6), rooms)):
        box(b, piece[0], piece[1], L3, 31.0, piece[2], piece[3], ("#80603f", "#775838")[k % 2])
    box(b, -3.6, 3.6, 30.4, 31.0, -39.6, -38.4, BEAM)
    for r in (door_e, mirror(door_e)):
        box(b, r[0], r[1], 30.4, 31.0, r[2], r[3], BEAM)
    holes = [DROP, STAIR_3, mirror(STAIR_3)]
    slabs(b, T3, L4, holes=holes)
    # the north front: the sail loft's door
    transom(b, "z-", -40.0, -14.0, 14.0, L3, L4, "bottle", name="THE SAIL LOFT", door=(-3.6, 3.6, 30.0), top=0.0, seed=2, lamps=False)
    for u in (-5.6, 5.6):
        wall_lamp(b, "z-", -40.0, u, L3 + 8.0, reach=2.4, drop=0.4, spread=10.0)
    for X in (1.0, -1.0):
        broadside(b, "z-", -40.0, *span(X, 14.0, 38.0), L3, L4, "cream", seed=3, posts="both")
        broadside(b, fx(X), X * 38.0, -40.0, -11.7, L3, L4, "teal" if X > 0 else "ochre", seed=5)
        broadside(b, fx(X), X * 38.0, 11.7, 20.0, L3, L4, "teal" if X > 0 else "ochre", seed=6, ports=4.0)
        # the south front under the terrace stairs
        broadside(b, "z+", 20.0, *span(X, 17.0, 38.0), L3, L4, "oxblood", seed=2, ports=5.0)
        stairs(b, "x", X * 38.0, X * 18.0, 20.95, 26.4, L3, L4, OAK, open_=True)
        parapet(b, "x", X * 38.0, X * 18.0, 26.7, L3, L4, "#c8443a", cap=GOLD, every=2, h=2.2)
        for x in (31.0, 24.5):
            y = L3 + (38.0 - x) / 20.0 * 10.0 - 0.9
            b.box([X * x, (L3 + y) / 2.0, 26.0], [0.8, y - L3, 0.8], BEAM)
        for x in (17.3, 6.5):
            mast(b, X * x, 26.0, L3, 31.0, d=1.2, colour="#a03a32", hoops=3.0)
    # the terrace's lip over the balcony, on its posts; the market's great windows under it
    r = (-18.0, 18.0, 20.0, 27.0)
    slabs(b, r, L4)
    side(b, "z+", 20.0, -17.0, 17.0, L3, 24.2, "oxblood", posts="none", section=((0.0, 1.0, 0.3, 0),))
    side(b, "z+", 20.0, -17.0, 17.0, 30.0, 31.0, "oxblood", posts="none", solid=False, section=((0.0, 1.0, 0.3, 1),))
    for u in (-11.4, 0.0, 11.4):
        window(b, "z+", 20.0, u, 27.0, 9.6, 5.4, 0.1, lit=0.9, k=int(u) % 4)
    ghost(b, -17.0, 17.0, 24.2, 31.0, 19.65, 20.6)
    for X in (1.0, -1.0):
        planks(b, side_of((20.0, 38.0, -40.0, 20.0), X), L4, "z", WET, holes=[side_of(STAIR_3, X)], seed=3)
        paint = "teal" if X > 0 else "ochre"
        bulwark(b, "z", X * 37.6, -40.0, -11.6, L4, paint, lamps=14.0, spread=9.0)
        bulwark(b, "z", X * 37.6, 11.6, 20.0, L4, paint)
        bulwark(b, "x", 19.6, *span(X, 18.0, 37.3), L4, "oxblood")
        bulwark(b, "x", 26.6, *span(X, 0.0, 18.0), L4, "oxblood", lamps=9.0, spread=9.0)
        # the hatch up from the loft
        x0, x1 = span(X, STAIR_3[0], STAIR_3[1])
        rail(b, "x", STAIR_3[2] - 0.2, x0, x1, L4)
        rail(b, "z", x0 - 0.2, STAIR_3[2], STAIR_3[3], L4)
        rail(b, "z", x1 + 0.2, STAIR_3[2], STAIR_3[3], L4)
        stairs(b, "z", -10.0, 10.0, x0, x1, L3, L4, OAK, open_=True)
    planks(b, (-20.0, 20.0, -40.0, -28.0), L4, "x", WET, seed=1)
    bulwark(b, "x", -39.6, -37.3, 37.3, L4, "bottle", lamps=18.0, spread=9.0)
    # the terrace: a checked deck round the Drop
    x0, x1, z0, z1 = -20.0, 20.0, 2.0, 27.0
    hole = DROP
    for piece in carve((x0, x1, z0, 20.0), [hole]) + [(-18.0, 18.0, 20.0, z1)]:
        planks(b, piece, L4, "x", OAK, seed=int(piece[2]) % 5)
    # the Drop's coaming, open to the south where the Plank points
    for a, c, d0, d1 in ((DROP[0] - 0.7, DROP[0], DROP[2] - 0.7, DROP[3]), (DROP[1], DROP[1] + 0.7, DROP[2] - 0.7, DROP[3]),
                         (DROP[0], DROP[1], DROP[2] - 0.7, DROP[2])):
        box(b, a, c, L4, L4 + 0.7, d0, d1, "#a03a32")
        box(b, a - 0.1, c + 0.1, L4 + 0.7, L4 + 0.85, d0 - 0.1, d1 + 0.1, GOLD, collide=False)


# ============================================================ the Two Sisters
def _sisters(isle: Isle) -> None:
    """The Two Sisters: a wreck jammed right through each flank of the city,
    her stern in the sail loft's wall, her bow out over the great stair.
    The streets of the second tier run through her hold."""
    b = isle.b
    for X in (1.0, -1.0):
        name, paint = wreck("sister", X)
        lower, upper, wale, stripe, trim = PAINT[paint]
        x0, x1 = span(X, 38.0, 78.0)
        ring = span(X, 44.0, 51.0)
        port = span(X, 71.2, 77.6)
        for f, s in (("z+", 1.0), ("z-", -1.0)):
            doors = [(ring[0], ring[1], 30.0)] + ([(port[0], port[1], 30.0)] if s > 0 else [])
            broadside(b, f, s * 11.0, x0, x1, 20.4, L4, paint, doors=sorted(doors), seed=3 + int(s), posts="none", ports=5.4,
                      name=name)
            z0, z1 = sorted((s * 9.4, s * 10.62))
            for p in carve((x0, x1, L3, 31.0), [(d[0], d[1], L3 - 1.0, d[2]) for d in doors]):
                box(b, p[0], p[1], p[2], p[3], z0, z1, "#8a6543")
            lo, hi = x0, x1
            inner = "z-" if s > 0 else "z+"
            cuts = [lo] + [v for d in sorted(doors) for v in d[:2]] + [hi]
            for a, c in zip(cuts[::2], cuts[1::2]):
                lining(b, inner, s * 9.4, a, c, L3, 31.0, seed=int(s) + 3, every=7.5)
        # her floor beyond the second tier's deck, her belly under it
        r = side_of((58.0, 78.0, -11.0, 11.0), X)
        slabs(b, r, L3)
        planks(b, side_of((38.0, 77.0, -9.4, 9.4), X), L3, "x", OAK, seed=2)
        bx0, bx1 = span(X, 58.0, 78.0)
        for k in range(2):
            a, c = bx0 + 10.0 * k, bx0 + 10.0 * (k + 1)
            p = box(b, a, c, 19.6, 21.0, -7.4, 7.4, lower, decal="hulltown_seam3")
            p["dw"] = 1
            CEILINGS.add(id(p))
            for s in (-1.0, 1.0):
                z0, z1 = sorted((s * 7.4, s * 11.0))
                slope(b, a, c, 19.6, 21.6, z0, z1, "z-" if s > 0 else "z+", lower, under=True)
        box(b, bx0, bx1, 19.0, 19.6, -0.5, 0.5, wale, collide=False)
        box(b, X * 77.0, X * 78.0, L3, 31.0, -9.4, 9.4, "#8a6543")
        # her deck, the hatch in it
        hatch = side_of((SPLIT, 70.0, -9.4, -3.0), X)
        slabs(b, (x0, x1, -11.0, 11.0), L4, holes=[hatch])
        planks(b, (x0, x1, -11.0, 11.0), L4, "x", WET, holes=[hatch], seed=4)
        stairs(b, "x", X * 51.6, X * 70.0, -9.4, -3.0, L3, L4, OAK, open_=True)
        rail(b, "x", -2.8, hatch[0], hatch[1], L4)
        rail(b, "z", X * (SPLIT - 0.2), -9.4, -2.7, L4)
        for s in (-1.0, 1.0):
            bulwark(b, "x", s * 10.7, x0, x1, L4, paint, lamps=13.0, spread=9.0)
        # her bow, out over the great stair, open at the very stem
        stem(b, "x", X, X * 78.0, 0.0, 11.0, 14.0, 20.4, L4, paint, deck_y=L4, rails=2.4)
        for k0, k1, f, g in ((0.0, 0.24, 0.86, 0.66), (0.24, 0.48, 0.66, 0.42), (0.48, 0.74, 0.42, 0.0)):
            a, c = X * (78.0 + 14.0 * k0), X * (78.0 + 14.0 * k1)
            for s in (-1.0, 1.0):
                z0, z1 = sorted((s * 11.0 * f, s * (11.0 * f - 0.6)))
                ghost(b, a, c, L4, L4 + 2.4, z0, z1)
                if g:
                    z0, z1 = sorted((s * 11.0 * f - s * 0.62, s * 11.0 * g))
                    ghost(b, c - X * 0.6, c, L4, L4 + 2.4, z0, z1)
        rod(b, (X * 88.0, 33.4, 0.0), (X * 105.0, 41.5, 0.0), 1.0, TIMBER, "cyl")
        rod(b, (X * 100.0, 39.4, 0.0), (X * 112.0, 45.6, 0.0), 0.6, TIMBER, "cyl")
        rod(b, (X * 103.0, 40.3, 0.0), (X * 93.2, 27.0, 0.0), 0.2, IRON)
        for s in (-1.0, 1.0):
            # her hawse holes, an anchor hung at each cathead
            b.cyl([X * 84.6, 28.6, s * 8.2], [1.1, 0.5, 1.1], BLACK, collide=False, r=[math.pi / 2.0, X * s * 0.62, 0.0])
            _anchor(b, X * 83.0, 31.0, s * 11.4, 0.9)


def _anchor(b: ArenaArea, x: float, y: float, z: float, s: float = 1.0, yaw: float = 0.0, colour: str = "#4a5058") -> None:
    """An anchor hanging by its ring from (x, y, z)."""
    r = Rel(b, x, y, z, yaw, s)
    r.part("torus", (0.0, -0.4, 0.0), (1.1, 1.0, 1.1), colour, r=(math.pi / 2.0, 0.0, 0.0), material="metal")
    r.box((0.0, -3.4, 0.0), (0.5, 5.4, 0.5), colour, material="metal")
    r.box((0.0, -1.3, 0.0), (0.42, 0.42, 3.8), TIMBER)
    for e in (-1.0, 1.0):
        r.box((e * 1.1, -5.7, 0.0), (2.4, 0.55, 0.55), colour, r=(0.0, 0.0, e * 0.5), material="metal")
        r.box((e * 2.15, -5.0, 0.0), (0.8, 0.8, 0.8), colour, r=(0.0, 0.0, e * 0.8), material="metal")


# ============================================================ the Upright Citizens
def _uprights(isle: Isle) -> None:
    """The Upright Citizens: at each north corner a whole ship stood on her
    stern by the storm that brought her, her deck a wall, her masts sticking
    out over the city -- with a cabin in her, and her mainmast for a bridge."""
    b = isle.b
    for X in (1.0, -1.0):
        name, paint = wreck("tower", X)
        lower, upper, wale, stripe, trim = PAINT[paint]
        x0, x1, z0, z1 = TOWER
        cx = X * (x0 + x1) / 2.0
        top = 62.0
        # the solid of her, the cabin hollowed out of it
        r = side_of((x0 + 0.4, x1 - 0.4, z0 + 0.4, z1 - 0.4), X)
        cab = side_of((x0 + 1.6, x1 - 1.6, z0 + 2.6, z1 - 1.6), X)
        door = (cx - 3.4, cx + 3.4, z1 - 1.6, z1 - 0.4)
        # (out to the furthest of her strakes: nobody climbs her by them)
        for f0, f1 in ((x0 - 0.58, x0 + 0.5), (x1 - 0.5, x1 + 0.58)):
            a, c = span(X, f0, f1)
            ghost(b, a, c, L2, top, z0 + 0.1, z1 - 0.1)
        ghost(b, cx - 8.0, cx + 8.0, L2, top, z0 - 0.1, z0 + 0.5)
        for p in carve((cx - 8.0, cx + 8.0, L2, top), [(door[0], door[1], L5 - 0.01, 50.0)]):
            ghost(b, p[0], p[1], p[2], p[3], z1 - 0.5, z1 + 0.52)
        box(b, r[0], r[1], L2, L5, r[2], r[3], "#5a4636")
        for piece in carve(r, [cab, door]):
            box(b, piece[0], piece[1], L5, 51.0, piece[2], piece[3], "#5a4636")
        box(b, door[0], door[1], 50.0, 51.0, door[2], door[3], BEAM)
        box(b, r[0], r[1], 51.0, top, r[2], r[3], "#5a4636")
        # her sides: strakes that run up to the sky
        for f, at in ((fx(X), X * x1), (fx(-X), X * x0)):
            for a, c, out, which in SECTION:
                za, zb = z0 + (z1 - z0) * a, z0 + (z1 - z0) * c
                for k in range(4):
                    y0, y1 = L2 + 12.5 * k, L2 + 12.5 * (k + 1)
                    on(b, f, at, za, zb, y0, y1, -0.4, out * 0.8, PAINT[paint][which],
                       decal="hulltown_vseam", collide=False)["dw"] = 1
            for k in range(7):
                if k != 4:
                    gunport(b, f, at, z0 + 16.0 * 0.53, L2 + 5.0 + k * 6.8, 0.36, trim, lit=k % 3 != 1, k=k)
        # her bottom, to the north, and the keel down it
        for k in range(4):
            y0, y1 = L2 + 12.5 * k, L2 + 12.5 * (k + 1)
            on(b, "z-", z0, *span(X, x0 + 0.1, x1 - 0.1), y0, y1, -0.4, 0.05, lower, decal="hulltown_vseam", collide=False)["dw"] = 1
        on(b, "z-", z0, cx - 0.5, cx + 0.5, L2, top, 0.0, 0.8, wale)
        # her deck, to the south: planks standing on end, hatches, her rails
        n = 6
        for k in range(n):
            a, c = cx - 8.0 + 16.0 * k / n, cx - 8.0 + 16.0 * (k + 1) / n
            for j in range(4):
                y0, y1 = L2 + 12.5 * j + (k % 3) * 1.6 * (j > 0), L2 + 12.5 * (j + 1) + (k % 3) * 1.6 * (j < 3)
                for p in carve((a, c, y0, y1), [(door[0], door[1], L5 - 0.01, 50.0)]):
                    if p[3] - p[2] > 0.3 and p[1] - p[0] > 0.3:
                        on(b, "z+", z1, p[0] + 0.05, p[1] - 0.05, p[2] + 0.03, p[3] - 0.03, -0.4, 0.05, OAK[(k * 2 + j) % 4],
                           collide=False)
        for s in (-1.0, 1.0):
            a, c = sorted((cx + s * 8.0, cx + s * 7.4))
            box(b, a, c, L2, top + 2.0, z1, z1 + 2.2, upper)
            box(b, a - 0.15, c + 0.15, L2, top + 2.02, z1 + 2.2, z1 + 2.55, trim)
        # hatches for windows, the capstan, the companion for a porch
        for y, w, h in ((L2 + 21.0, 5.0, 4.0), (57.0, 4.6, 3.6)):
            panel(b, "z+", z1, cx, y, w + 0.8, h + 0.8, -0.1, 0.5, BEAM, collide=False)
            panel(b, "z+", z1, cx, y, w, h, 0.1, 0.56, GLOW, decal="hulltown_grate", material="neon", collide=False)
            light(cx, y, z1 + 3.0, 14.0, 0.8, floor=L2)
        b.cyl([cx + X * 5.4, 30.0, z1 + 0.9], [1.6, 1.8, 1.6], OAK[3], collide=False, r=[math.pi / 2.0, 0.0, 0.0])
        b.cyl([cx + X * 5.4, 30.0, z1 + 1.9], [2.2, 0.5, 2.2], BEAM, collide=False, r=[math.pi / 2.0, 0.0, 0.0])
        doorway(b, "z+", z1, door[0], door[1], L5, 50.0, trim, wale)
        words(b, "z+", z1, cx, 52.6, 1.1, name, d=0.4, fit=14.0)
        # her stern on the street: windows at the ground, a front door
        panel(b, "z+", z1, cx, L2 + 4.2, 4.0, 7.4, 0.0, 0.4, PAINT[paint][4], collide=False)
        panel(b, "z+", z1, cx, L2 + 4.0, 3.2, 6.8, 0.1, 0.5, "#4a2e1e", decal="hulltown_door", collide=False)
        for s in (-1.0, 1.0):
            window(b, "z+", z1, cx + s * 4.6, L2 + 5.0, 2.6, 3.4, 0.1, k=int(s) + 1)
        wall_lamp(b, "z+", z1, cx, L2 + 9.4, reach=2.2, drop=0.4)
        # her bow, up against the stars
        for k, (y0, y1, f0, f1) in enumerate(((top, top + 5.0, 1.0, 0.66), (top + 5.0, top + 10.0, 0.66, 0.14))):
            ax0, ax1 = cx - 8.0 * f1, cx + 8.0 * f1
            deep0, deep1 = z1 - 16.0 * (1.0 if k == 0 else 0.80), z1
            box(b, ax0, ax1, y0, y1, deep0 + 1.6 * k, deep1, upper if k else lower, decal="hulltown_vseam", collide=False)["dw"] = 1
            for s in (-1.0, 1.0):
                a, c = sorted((cx + s * 8.0 * f1, cx + s * 8.0 * f0))
                slope(b, a, c, y0, y1, deep0 + 1.6 * k, deep1, "x-" if s > 0 else "x+", lower)
        box(b, cx - 0.5, cx + 0.5, top, top + 11.0, z1 - 0.4, z1 + 0.8, wale, collide=False)
        ghost(b, cx - 5.2, cx + 5.2, top, top + 5.0, z0 + 1.0, z1 - 0.1)
        rod(b, (cx, top + 9.0, z1 - 1.0), (cx, top + 22.0, z1 + 5.0), 0.8, TIMBER, "cyl")
        # her masts, straight out over the city: the main one is planked for a
        # bridge, with a yard hung either side of it like a barn door
        b.cyl([cx, L5 - 1.35, (z1 - 7.0) / 2.0], [1.7, -7.0 - z1, 1.7], TIMBER, collide=False, r=[math.pi / 2.0, 0.0, 0.0])
        r = (cx - 3.7, cx + 3.7, z1, -7.0)
        slabs(b, r, L5, 0.5, colour=TIMBER)
        planks(b, r, L5, "x", WET, width=2.4, seed=3)
        for s in (-1.0, 1.0):
            rail(b, "z", cx + s * 3.45, z1 + 0.3, -7.0, L5, every=5.2, gaps=[(-14.3, -8.1)] if s == -X else [])
            for z in (-50.0, -34.0, -20.0):
                b.cyl([cx + s * 4.0, 41.0, z], [0.7, 21.0 - abs(z + 34.0) * 0.12, 0.7], TIMBER, collide=False)
        for z in (-52.0, -32.0, -14.0):
            lantern(b, cx, L5 - 2.1, z, 1.4, 0, floor=L2, spread=0.0, r=22.0)
        for z in (-44.0, -24.0):
            for s in (-1.0, 1.0):
                b.cyl([cx + s * 3.45, L5 + 4.4, z], [0.4, 3.8, 0.4], BEAM, collide=False)
                post_lantern(b, cx + s * 3.45, L5 + 6.2, z, r=14.0, floor=L5)
        y = 57.0
        b.cyl([cx, y, z1 + 13.0], [1.2, 26.0, 1.2], TIMBER, collide=False, r=[math.pi / 2.0, 0.0, 0.0])
        for z, h in ((z1 + 9.0, 16.0), (z1 + 19.0, 12.0)):
            b.cyl([cx, y, z], [0.6, h, 0.6], TIMBER, collide=False)
        b.box([cx, y + 0.2, z1 + 14.0], [0.18, 9.0, 10.6], CANVAS[0], collide=False)


# ================================================================ the Court
WALK_1: Tuple[float, float] = (-14.3, -8.1)      # the yard from the court's gallery out to the Sister's top (z)
ROOF = 63.0                                      # the court's
NEST: Rect = (-5.2, 5.2, -39.4, -28.6)
# the great window, a pane to a letter: a crowned skull over two cutlasses,
# the sea under it
GLASS = (".....RROOYYYOORR.....",
         "...RROOBBYYYBBOORR...",
         "..ROOBBBYBYBYBBBOOR..",
         ".ROBBTBBYYYYYBBTBBOR.",
         "ROBBTBBWWWWWWWBBTBBOR",
         "ROBTBBWWWWWWWWWBBTBOR",
         "ROBTBBWKKKWKKKWBBTBOR",
         "OBTBBBWKRKWKRKWBBBTBO",
         "OBTSBBWWWWKWWWWBBSTBO",
         "OBBSSBBWWWWWWWBBSSBBO",
         "OBTBSSBWKWKWKWBSSBTBO",
         "OBBTBSSBWWWWWBSSBTBBO",
         "OTTBBBSSBYYYBSSBBBTTO",
         "OGGTTBBYSSYSSYBBTTGGO",
         "GTGGTTGGBSSSBGGTTGGTG",
         "TGTTGGTTGGTGGTTGGTTGT")
PANES = {"R": "#e8382e", "O": "#ff9a2e", "Y": "#ffdb52", "B": "#2c58d0", "T": "#2fbfe0", "W": "#fff4da", "K": "#35194e",
         "S": "#bfe6f4", "G": "#22b070"}


def _court(isle: Isle) -> None:
    """The Court of Pirates: the after end of the Unsinkable, the greatest
    ship ever wrecked, sawn across behind the mizzen and set on top of
    everything.  You come in where she is sawn, up the red carpet, or by the
    doors under her stern; the judge sits in front of the great window."""
    b = isle.b
    low = [(-23.1, -16.9, 40.5)]
    high = [(WALK_1[0], WALK_1[1], 50.0)]
    core = "#7a4a34"
    for X in (1.0, -1.0):
        at, f = X * 20.0, fx(X)
        # her sides: two decks of them
        xa, xb = span(X, 18.4, 19.6)
        for y0, y1, doors in ((L4, 41.2, low), (41.2, ROOF - 1.0, high)):
            for p in carve((-28.0, 0.4, y0, y1), [(d[0], d[1], y0 - 1.0, d[2]) for d in doors]):
                box(b, xa, xb, p[2], p[3], p[0], p[1], core)
        broadside(b, f, at, -28.0, 2.0, L4, L5, "oxblood", doors=low, seed=1, ports=5.0, lids=GOLD, posts="lo")
        side(b, f, at, -28.0, 2.0, L5, ROOF - 1.0, "oxblood", doors=high, seed=2, posts="lo")
        for k, z in enumerate((-25.0, -20.0, -4.0)):
            window(b, f, at, z, 52.0, 2.6, 5.0, 0.34, k=k, lit=0.7)
        for z in (-24.5, -15.5):
            wall_lamp(b, f, at, z, 40.0, reach=2.2, drop=0.5, spread=9.0)
        # inside: ribs, planks, tall windows between them, the gallery
        inn = "x-" if X > 0 else "x+"
        for a, c, y0, y1 in ((-28.0, -23.1, L4, 41.0), (-16.9, 0.4, L4, 41.0), (-28.0, WALK_1[0], L5, ROOF - 1.4),
                             (WALK_1[1], 0.4, L5, ROOF - 1.4)):
            lining(b, inn, X * 18.4, a, c, y0, y1, every=6.4, tones=("#a0633f", "#955a38", "#aa6c48"), rib="#c08a4a", seed=1)
        gal = side_of((11.2, 18.4, -28.0, 0.4), X)
        slabs(b, gal, L5, 0.8, colour="#5a3a28")
        planks(b, gal, L5, "z", OAK, seed=3)
        on(b, "x-" if X > 0 else "x+", X * 11.2, -28.0, 0.4, 40.9, L5 + 0.1, -0.1, 0.35, GOLD, collide=False)
        rail(b, "z", X * 11.5, -28.0, 0.4, L5, colour=GOLD, rope="#a03a32", every=3.2)
        rail(b, "x", -27.7, *span(X, 11.5, 18.4), L5, colour=GOLD, rope="#a03a32", every=3.2)
        for z in (-27.2, -15.6, -8.0, -0.4):
            b.cyl([X * 11.7, (L4 + 41.2) / 2.0, z], [0.9, 9.2, 0.9], "#c08a4a")
            b.cyl([X * 11.7, L4 + 0.5, z], [1.4, 1.0, 1.4], GOLD, material="metal")
    # the roof, and where she was sawn
    slabs(b, (-19.6, 19.6, -28.0, 1.9), ROOF, 1.0, colour="#5a3a28")
    planks(b, (-19.6, 19.6, -28.0, 0.5), ROOF, "z", OAK, seed=1)
    ceiling(b, (-18.4, 18.4, -28.0, 0.4), ROOF - 1.0, "z", tones=("#8a5a3c", "#7f5236", "#946244"), every=6.0, seed=1)
    for X in (1.0, -1.0):
        bulwark(b, "z", X * 19.3, -28.0, 0.4, ROOF, "oxblood")
        on(b, "z-", -28.0, *span(X, 17.2, 20.3), L4, ROOF - 0.4, -0.6, 0.5, "#c08a4a")
        rng = random.Random(7)
        for k in range(11):
            y = 43.0 + k * 1.75
            ln = rng.uniform(0.8, 3.6)
            box(b, X * 18.5, X * 19.5, y, y + 1.4, -28.0 - ln, -27.8, OAK[k % 4])
    for k in range(12):
        x = -17.6 + k * 3.2
        ln = random.Random(k).uniform(0.6, 3.2)
        box(b, x - 1.2, x + 1.2, ROOF - 0.95, ROOF - 0.05, -28.0 - ln, -27.9, OAK[k % 4])
    on(b, "z-", -28.0, -17.2, 17.2, ROOF - 4.0, ROOF - 1.0, -0.5, 0.4, "#c08a4a")
    words(b, "z-", -28.0, 0.0, ROOF - 2.5, 1.7, "THE COURT OF PIRATES", d=0.5)
    # the floor: a red carpet from the saw cut to the bench
    planks(b, (-18.4, -3.6, -28.0, 0.4), L4, "z", OAK, seed=4)
    planks(b, (3.6, 18.4, -28.0, 0.4), L4, "z", OAK, seed=6)
    planks(b, (-3.6, 3.6, -28.0, 0.4), L4, "z", ("#b03a34", "#a3332e"), plain=True, seed=1)
    for r, y0, y1 in (((-9.4, 9.4, -10.4, 0.4), L4, L4 + 1.0), ((-7.8, 7.8, -9.0, 0.4), L4 + 1.0, L4 + 2.0)):
        box(b, r[0], r[1], y0, y1 - 0.2, r[2], r[3], "#8e2f28")
        box(b, r[0] - 0.1, r[1] + 0.1, y1 - 0.2, y1, r[2] - 0.1, r[3], GOLD)
        planks(b, (r[0], r[1], r[2], r[3]), y1, "x", ("#b03a34", "#a3332e"), plain=True, seed=int(y1))
    isle.idol(0.0, L4 + 2.0, -5.0, colour="#7a4a34")
    INDOOR.append(((-18.4, 18.4, -28.0, 0.4), L4 - 0.2, ROOF - 1.0, (0.60, 0.52, 0.50)))


def _great_stern(isle: Isle) -> None:
    """The Unsinkable's stern, over the terrace: the doors under her counter,
    the stern walk and the Plank, the great window, her name, three lanterns
    the size of cottages."""
    b = isle.b
    red, deep, blue = "#c8443a", "#8a2f2a", "#284878"
    doors = [(-17.3, -10.6, L4 - 1.0, 40.2), (10.6, 17.3, L4 - 1.0, 40.2), (-18.3, -11.7, L5, 49.6), (11.7, 18.3, L5, 49.6)]
    glass = (-11.2, 11.2, 43.6, 61.6)
    for p in carve((-19.6, 19.6, L4, ROOF - 1.0), doors + [glass]):
        box(b, p[0], p[1], p[2], p[3], 0.4, 1.95, "#7a4a34")
    ghost(b, glass[0], glass[1], glass[2], glass[3], 0.9, 1.7)

    def skin(x0, x1, y0, y1, d, colour, dec="hulltown_seam2", z=2.0):
        for p in carve((x0, x1, y0, y1), doors + [glass]):
            if p[1] - p[0] > 0.2 and p[3] - p[2] > 0.15:
                part = box(b, p[0], p[1], p[2], p[3], z - 0.1, z + d, colour, collide=False, decal=dec)
                WALLS[id(part)] = FACE["z+"]
                if dec:
                    part["dw"] = 1

    for x0, x1 in ((-20.6, -6.0), (-6.0, 6.0), (6.0, 20.6)):
        skin(x0, x1, L4, 34.4, 0.10, deep, "hulltown_seam2")
        skin(x0, x1, 34.4, 41.2, 0.06, red, "hulltown_seam3")
    for X in (1.0, -1.0):
        for y0, y1, colour, dec in ((L5, 46.0, blue, "hulltown_seam3"), (46.0, 53.0, red, "hulltown_seam3"),
                                    (53.0, 59.0, blue, "hulltown_seam3")):
            skin(*span(X, 11.2, 20.6), y0, y1, 0.06, colour, dec)
    for y0, y1, w, d in ((34.2, 34.7, 20.8, 0.5), (59.0, 59.7, 20.4, 0.75), (61.6, 62.0, 18.8, 0.7)):
        skin(-w, w, y0, y1, d, GOLD, "")
    # gilded pilasters between everything
    for X in (1.0, -1.0):
        for x, y0, y1 in ((10.0, 34.7, 41.2), (17.9, 34.7, 41.2), (11.9, 50.6, 59.0), (18.7, 50.6, 59.0), (20.3, L4, 59.0)):
            on(b, "z+", 2.0, X * x - 0.34, X * x + 0.34, y0, y1, 0.0, 0.62, GOLD, collide=False)
        for y in (47.0, 53.0):
            b.sphere([X * 11.9, y + 4.0, 2.7], [1.3, 1.3, 1.0], GOLD, material="metal", collide=False)
        window(b, "z+", 2.0, X * 15.3, 54.8, 4.4, 6.2, 0.1, k=1, lit=0.8, sill=False)
        doorway(b, "z+", 2.0, *span(X, 10.6, 17.3), L4, 40.2, GOLD, deep, back=0.2)
        doorway(b, "z+", 2.0, *span(X, 11.7, 18.3), L5, 49.0, GOLD, deep, back=0.2)
        wall_lamp(b, "z+", 2.0, X * 8.9, 39.6, reach=2.6, drop=0.5, spread=11.0)
        wall_lamp(b, "z+", 2.0, X * 18.9, 39.6, reach=2.6, drop=0.5, spread=11.0)
    # the row of little windows under the stern walk
    for k, x in enumerate((-6.6, -2.2, 2.2, 6.6)):
        window(b, "z+", 2.0, x, 37.9, 2.9, 4.4, 0.08, k=k, lit=0.8)
    # ---- the great window: a dark plate, the panes standing through it
    cell, tall = 1.05, 1.1
    x0, y1 = -len(GLASS[0]) * cell / 2.0, 61.3
    b.box([0.0, (glass[2] + glass[3]) / 2.0, 1.3], [22.4, 18.0, 0.12], "#1c1624", collide=False)
    for r, row in enumerate(GLASS):
        c = 0
        while c < len(row):
            ch = row[c]
            run = 1
            while c + run < len(row) and row[c + run] == ch and run < 2:
                run += 1
            y = y1 - tall * (r + 0.5)
            if ch != ".":
                b.box([x0 + cell * (c + run / 2.0), y, 1.3], [cell * run - 0.13, tall - 0.13, 0.62], PANES[ch], material="neon",
                      collide=False)
            else:
                b.box([x0 + cell * (c + run / 2.0), y, 1.3], [cell * run + 0.02, tall + 0.02, 0.9], red, collide=False)
            c += run
    for k, (x, colour) in enumerate(((-8.0, (1.0, 0.62, 0.4)), (0.0, (0.8, 0.85, 1.0)), (8.0, (1.0, 0.62, 0.4)))):
        light(x, 47.0, 8.0, 26.0, 0.9, colour, floor=L4)
        light(x, 40.0, -6.0, 24.0, 0.8, colour, floor=L4)
        pool(b, x, L4, 21.5, 13.0, colour="glass")
    for s in (-1.0, 1.0):
        on(b, "z+", 2.0, s * 11.2 - 0.36, s * 11.2 + 0.36, 43.5, 62.0, -1.68, 0.5, GOLD)
    on(b, "z+", 2.0, -11.64, 11.64, 43.0, 43.66, -1.7, 0.7, GOLD)
    # one solid over the carving, doors left in it
    for p in carve((-20.9, 20.9, L4, 59.6), doors + [(glass[0], glass[1], 43.0, 62.0), (-19.6, 19.6, 41.0, L5 + 0.02)]):
        ghost(b, p[0], p[1], p[2], p[3], 1.5, 2.66)
    # ---- the stern walk under it, and the Plank
    walk = (-19.4, 19.4, 2.0, 7.0)
    slabs(b, walk, L5, 0.8, colour="#5a3a28")
    planks(b, walk, L5, "x", OAK, width=2.5, seed=2)
    on(b, "z+", 7.0, -19.4, 19.4, 41.06, L5 + 0.1, -0.1, 0.25, GOLD)
    for X in (1.0, -1.0):
        rail(b, "x", 6.75, *span(X, 1.7, 19.4), L5, colour=GOLD, rope="#c8443a", every=1.9)
        rail(b, "z", X * 19.15, 2.0, 7.0, L5, colour=GOLD, rope="#c8443a", every=1.9)
        for x in (3.0, 9.0, 18.9):
            slope(b, X * x - 0.5, X * x + 0.5, 38.4, 41.2, 2.0, 5.6, "z-", GOLD, under=True)
        post_lantern(b, X * 1.7, L5 + 2.6, 6.75, big=1.1, r=15.0, spread=8.0)
    box(b, -1.5, 1.5, L5 - 0.4, L5, 7.0, 14.5, OAK[2])
    for k in range(5):
        box(b, -1.46, 1.46, L5 - 0.03, L5 + 0.05, 7.1 + k * 1.5, 8.5 + k * 1.5, OAK[(k * 3) % 4], studs=True, collide=False)
    box(b, -1.1, 1.1, L5 - 0.88, L5 - 0.4, 3.0, 9.5, BEAM, collide=False)
    # ---- the taffrail: her name, the carving, the lanterns
    for w, y0, y2, colour, d in ((18.6, 59.7, 61.6, red, 0.2), (16.4, 62.0, 65.2, blue, 0.24), (12.4, 65.2, 67.2, red, 0.28),
                                 (7.4, 67.2, 68.8, blue, 0.32)):
        for p in carve((-w, w, y0, y2), [glass]):
            if p[1] - p[0] > 0.2 and p[3] - p[2] > 0.2:
                box(b, p[0], p[1], p[2], p[3], 0.62 if y0 > ROOF - 1.1 else 1.96, 2.0 + d, colour)
                if y0 < 60.0:
                    ghost(b, p[0] - 0.2, p[1] + 0.2, y0 - 0.1, ROOF - 0.9, 1.5, 2.75)
        if y2 > 62.0:
            box(b, -w - 0.3, w + 0.3, y2, y2 + 0.4, 0.4, 2.0 + d + 0.35, GOLD)
    words(b, "z+", 2.2, 0.0, 63.6, 2.0, "UNSINKABLE", d=0.15)
    b.add("shield", [0.0, 67.0, 2.7], [3.6, 3.8, 0.8], GOLD, collide=False, material="metal")
    b.add("skullface", [0.0, 67.2, 3.2], [2.0, 2.2, 0.5], "#fff4da", collide=False)
    for s in (-1.0, 1.0):
        for k, (x, y, w, h) in enumerate(((15.0, 66.2, 3.4, 1.0), (13.6, 67.0, 2.6, 0.9), (10.6, 68.2, 3.0, 0.9))):
            b.sphere([s * x, y, 1.6], [w, h, 1.0], GOLD, material="metal", collide=False)
    for x, y, big in ((0.0, 69.2, 2.7), (-11.6, 67.6, 2.1), (11.6, 67.6, 2.1)):
        b.cyl([x, y + 0.5, 1.3], [0.8, 2.0, 0.8], IRON, material="metal", collide=False)
        post_lantern(b, x, y + 1.3, 1.3, big=big, r=34.0, floor=L4)
    # ---- the quarter galleries: a turret at each corner
    for X in (1.0, -1.0):
        cx, cz = X * 21.6, -2.2
        for k, (y0, y2, w) in enumerate(((38.6, 40.0, 2.4), (40.0, 41.6, 3.8), (41.6, 47.6, 5.2), (47.6, 53.6, 5.0), (53.6, 58.6, 4.6))):
            colour = (deep, GOLD, red, blue, red)[k]
            box(b, cx - w / 2.0, cx + w / 2.0, y0, y2 - (0.4 if k > 1 else 0.0), cz - w * 0.9, cz + w * 0.9, colour)
            if k > 1:
                box(b, cx - w / 2.0 - 0.3, cx + w / 2.0 + 0.3, y2 - 0.4, y2, cz - w * 0.9 - 0.3, cz + w * 0.9 + 0.3, GOLD)
                cy = (y0 + y2) / 2.0 - 0.1
                window(b, "z+", cz + w * 0.9, cx, cy, w - 1.9, 3.6, 0.05, k=k, lit=0.6, sill=False)
                for dz in (-2.2, 2.2):
                    window(b, fx(X), cx + X * w / 2.0, cz + dz, cy, 2.6, 3.6, 0.05, k=k, lit=0.6, sill=False)
        b.add("hemi", [cx, 59.9, cz], [5.6, 2.8, 8.4], VERDIGRIS, collide=False)
        b.cone([cx, 62.0, cz], [1.2, 2.6, 1.2], GOLD, material="metal", collide=False)


# ============================================================ the Mast Forest
def _masts(isle: Isle) -> None:
    """The Mast Forest: every wreck kept her masts, and their yards and tops
    are the highest streets in town."""
    b = isle.b
    # the Unsinkable's mainmast, and the crow's nest on it
    mast(b, 0.0, -34.0, L4, 104.0, d=2.6, hoops=9.0)
    for y, half in ((72.0, 21.0), (86.0, 15.0), (97.0, 9.0)):
        yard(b, 0.0, y, -35.8, half, "x", 1.0, sail=CANVAS[0], drop=3.4)
    # the collar the salvage crane's boom goes round on (the boom is a rig)
    b.cyl([0.0, 60.6, -34.0], [4.6, 1.2, 4.6], IRON, material="metal", collide=False)
    b.cyl([0.0, 62.0, -34.0], [3.8, 1.6, 3.8], "#a03a32", collide=False)
    b.cyl([0.0, 63.2, -34.0], [4.4, 0.8, 4.4], GOLD, material="metal", collide=False)
    r = NEST
    slabs(b, r, L6, 0.8, colour=TIMBER)
    planks(b, r, L6, "x", WET, width=2.7)
    for s in (-1.0, 1.0):
        bulwark(b, "x", (r[2] + 0.3) if s < 0 else (r[3] - 0.3), r[0], r[1], L6, "tar")
        bulwark(b, "z", s * 4.9, r[2], r[3], L6, "tar", gaps=[(-37.4, -30.8)])
    for s in (-1.0, 1.0):
        for z in (r[2] + 1.0, r[3] - 1.0):
            rod(b, (s * 4.6, 51.4, z), (0.0, 46.4, -34.0), 0.5, BEAM)
    for s in (-1.0, 1.0):
        post_lantern(b, s * 4.6, L6 + 2.5, r[2] + 0.5, big=1.3, r=20.0)
    for X in (1.0, -1.0):
        # the yard walk from the court's gallery out over Keel Alley
        cx = X * 72.0
        walk = side_of((20.0, 68.3, WALK_1[0], WALK_1[1]), X)
        slabs(b, walk, L5, 0.5, colour=TIMBER)
        planks(b, walk, L5, "z", WET, width=2.6, seed=1)
        lo, hi = walk[0], walk[1]
        up = span(X, 31.0, 38.0)
        w2 = span(X, 23.6, 30.8)
        rail(b, "x", WALK_1[0] + 0.25, lo, hi, L5, every=5.0, gaps=sorted([up, w2]))
        rail(b, "x", WALK_1[1] - 0.25, lo, hi, L5, every=5.0)
        for z in (WALK_1[0] - 0.1, WALK_1[1] + 0.1):
            b.cyl([X * 44.0, L5 - 1.1, z], [1.1, 49.0, 1.1], TIMBER, collide=False, r=[0.0, 0.0, math.pi / 2.0])
        # the ratlines up to it from the poop
        stairs(b, "z", -34.0, WALK_1[0], up[0], up[1], L4, L5, WET, open_=True)
        for x in (up[0] + 0.2, up[1] - 0.2):
            rod(b, (x, L4 + 2.6, -34.0), (x, L5 + 2.6, WALK_1[0]), 0.16, ROPE)
        # the way on up to the crow's nest
        r = (w2[0], w2[1], -31.0, WALK_1[0])
        slabs(b, r, L5, 0.5, colour=TIMBER)
        planks(b, r, L5, "x", WET, width=2.6, seed=2)
        rail(b, "z", w2[0] + 0.25, r[2], r[3], L5, every=5.0)
        rail(b, "z", w2[1] - 0.25, r[2], r[3], L5, every=5.0)
        r = side_of((25.0, 33.0, -37.4, -31.0), X)
        slabs(b, r, L5, 0.5, colour=TIMBER)
        planks(b, r, L5, "x", WET, width=2.6, seed=3)
        rail(b, "x", -37.15, r[0], r[1], L5)
        rail(b, "z", X * 32.75, -37.4, -31.0, L5)
        a, c = span(X, 30.8, 33.0)
        rail(b, "x", -31.25, a, c, L5)
        stairs(b, "x", X * 25.0, X * 5.2, -37.4, -31.0, L5, L6, WET, open_=True)
        for z in (-37.2, -31.2):
            rod(b, (X * 25.0, L5 + 2.6, z), (X * 5.2, L6 + 2.6, z), 0.16, ROPE)
        # its masts: beside the walk, not in it
        for x, z, y0, y1 in ((29.0, -16.6, L4, 78.0), (44.0, -16.4, L3, 70.0), (42.0, 26.0, L3, 66.0), (24.0, -50.0, L3, 62.0)):
            mast(b, X * x, z, y0, y1, d=1.7)
        mast(b, X * 72.0, 0.0, L4, 84.0, d=2.0)
        for x, z, y, half, ax in ((29.0, -17.8, 62.0, 12.0, "x"), (29.0, -17.8, 72.0, 8.0, "x"), (44.0, -17.6, 60.0, 11.0, "x"),
                                  (72.0, -1.6, 60.0, 14.0, "z"), (72.0, -1.6, 72.0, 10.0, "z"), (42.0, 27.2, 48.0, 13.0, "x"),
                                  (42.0, 27.2, 58.0, 9.0, "x"), (24.0, -51.2, 46.0, 11.0, "x"), (24.0, -51.2, 55.0, 8.0, "x")):
            px = X * x + (X * 1.6 if ax == "z" else 0.0)
            yard(b, px, y, z if ax == "x" else 0.0, half, ax, 0.8, sail=CANVAS[int(y) % 3], drop=2.8)
        shrouds(b, X * 72.0, 0.0, 70.0, L4 + 2.4, 10.7, "z", n=4, wide=6.0)
        shrouds(b, X * 42.0, 26.0, 54.0, L3 + 0.2, 7.0, "x", n=3, wide=3.0, sides=(1.0,))
        # the Sister's top: a platform round her mast at the end of the bridges
        r = side_of((65.0, 79.0, -7.0, 7.0), X)
        slabs(b, r, L5, 0.6, colour=TIMBER)
        planks(b, r, L5, "x", WET, width=2.8, seed=4)
        for z in (-6.7, 6.7):
            gaps = [(cx - 3.6, cx + 3.6)] if z < 0 else []
            bulwark(b, "x", z, r[0], r[1], L5, "tar", gaps=gaps)
        for x in (r[0] + 0.3, r[1] - 0.3):
            bulwark(b, "z", x, -7.0, 7.0, L5, "tar")
        for sx in (-1.0, 1.0):
            for sz in (-1.0, 1.0):
                rod(b, (cx + sx * 6.0, 41.3, sz * 6.0), (cx, 36.0, 0.0), 0.5, BEAM)
        post_lantern(b, r[0] + 0.5 if X > 0 else r[1] - 0.5, L5 + 2.6, 6.4, big=1.2, r=18.0)
        post_lantern(b, r[1] - 0.5 if X > 0 else r[0] + 0.5, L5 + 2.6, 6.4, big=1.2, r=18.0)


# ================================================================ the dry docks
def _docks(isle: Isle) -> None:
    """The dry docks: stone pits by the quays with a wreck on the blocks in
    each being broken up for houses, the sea held out by a pair of gates --
    and at their heads the culverts into the Bilges."""
    b = isle.b
    for X in (1.0, -1.0):
        x0, x1, z0, z1 = DOCK
        r = side_of(DOCK, X)
        box(b, r[0], r[1], DOCKF - 1.0, DOCKF, r[2], r[3], "#3a4a52")
        setts(b, side_of((x0 + 0.1, x1 - 2.0, z0 + 6.2, z1 - 6.2), X), DOCKF, tones=("#5c6a74", "#54626c", "#647280", "#4c6462"),
              size=(6.0, 5.0), seed=2)
        inn, out = ("x-", "x+") if X > 0 else ("x+", "x-")
        # the walls, in courses; a ledge half way up either side
        lo, hi = span(X, x0, x1 - 2.0)
        _stonework(b, "z+", z0, lo, hi, DOCKF, QUAY, seed=1)
        _stonework(b, "z-", z1, lo, hi, DOCKF, QUAY, seed=2)
        for z in ((z0, CULVERT[2]), (CULVERT[3], z1)):
            _stonework(b, out, X * x0, z[0], z[1], DOCKF, QUAY, seed=3)
        _stonework(b, out, X * x0, CULVERT[2], CULVERT[3], 1.0, QUAY, seed=4)
        # the flights down, one along each side
        for a, c in ((z0, z0 + 6.0), (z1 - 6.0, z1)):
            stairs(b, "x", X * (x1 - 3.0), X * (x0 + 1.4), a, c, DOCKF, QUAY, SETTS, fill=DOCKF - 0.4)
            xa, xb = span(X, x0, x0 + 1.4)
            box(b, xa, xb, DOCKF - 0.4, QUAY, a, c, SETTS[1], studs=True)
        for z, s in ((z0 + 6.25, 1.0), (z1 - 6.25, -1.0)):
            parapet(b, "x", X * (x1 - 3.0), X * (x0 + 1.4), z, DOCKF, QUAY, "#6d7780", cap=SETTS[2], t=0.5, h=1.6,
                    base=DOCKF - 0.4, every=2)
        # the gates, the sea behind them
        ga, gb = span(X, x1 - 2.0, x1 - 0.6)
        for k in range(4):
            box(b, ga, gb, DOCKF - 0.4 + k * 2.75, DOCKF - 0.4 + (k + 1) * 2.75, z0, z1, QUAYWOOD[(k * 3) % 4])
        for z in (z0 + 1.0, z0 + 8.0, z0 + 14.0, z1 - 14.0, z1 - 8.0, z1 - 1.0):
            on(b, inn, X * (x1 - 2.0), z - 0.5, z + 0.5, DOCKF, QUAY + 1.4, 0.0, 0.5, TIMBER, collide=False)
        box(b, ga - 0.3, gb + 0.3, 3.0 - 0.4, 3.4, z0, z1, BEAM)
        box(b, X * (x1 - 0.6), X * x1, SEABED - 5.0, QUAY, z0, z1, ROCK[0])
        # a rail round the edge
        rail(b, "x", z0 - 0.4, *span(X, x0 + 3.0, x1 - 0.6), QUAY)
        rail(b, "x", z1 + 0.4, *span(X, x0 + 3.0, x1 - 0.6), QUAY)
        rail(b, "z", X * (x0 - 0.35), z0 + 5.8, z1 - 5.8, QUAY)
        # the wreck on the blocks: her keel, her frames, some of her planking
        cz = (z0 + z1) / 2.0
        name, paint = (("THE WRECK OF THE WEEK", "teal") if X < 0 else ("SOLD (AS SEEN)", "rose"))
        lower, upper, wale, stripe, trim = PAINT[paint]
        for x in (90.0, 95.0, 100.0, 105.0):
            box(b, X * x - 0.7, X * x + 0.7, DOCKF, DOCKF + 1.2, cz - 1.6, cz + 1.6, TIMBER)
        xa, xb = span(X, 87.6, 108.0)
        box(b, xa, xb, DOCKF + 1.2, DOCKF + 2.0, cz - 0.8, cz + 0.8, BEAM)
        for k in range(8):
            x = X * (89.0 + k * 2.5)
            h = (4.2, 5.6, 6.8, 7.4, 7.4, 7.0, 6.0, 4.6)[k]
            half = (2.6, 3.8, 4.6, 5.0, 5.0, 4.6, 3.6, 2.2)[k]
            for s in (-1.0, 1.0):
                if k in (2, 5) and s > 0:
                    continue
                box(b, x - 0.35, x + 0.35, DOCKF + 1.6, DOCKF + 2.3, cz + s * 0.8, cz + s * (half - 0.7), RIB)
                box(b, x - 0.4, x + 0.4, DOCKF + 1.6, DOCKF + 2.0 + h, cz + s * (half - 0.7), cz + s * half, RIB)
                if k < 7:
                    for j in range(3 if s < 0 else 2):
                        y = DOCKF + 2.6 + j * 1.5
                        if (k + j) % 5 == 3:
                            continue
                        z = cz + s * (half + 0.12)
                        b.box([x + X * 1.25, y + 0.6, z], [2.4, 1.3, 0.24], (lower, upper, stripe)[j], collide=False)
        rod(b, (X * 107.6, DOCKF + 1.6, cz), (X * 110.0, DOCKF + 10.5, cz), 0.9, BEAM)
        # shores from the dock's sides, lamps, the breaker's sign
        for x in (92.0, 99.0, 104.0):
            for s in (-1.0, 1.0):
                rod(b, (X * x, DOCKF + 7.8, cz + s * 4.8), (X * x, DOCKF + 6.4, cz + s * 8.9), 0.5, TIMBER)
        lamp_post(b, X * 88.2, cz - 7.2, DOCKF, 7.0, "x+" if X > 0 else "x-", spread=11.0)
        lamp_post(b, X * 88.2, cz + 7.2, DOCKF, 7.0, "x+" if X > 0 else "x-", spread=11.0)
        lamp_post(b, X * 107.2, cz, DOCKF, 8.0, "z", spread=11.0)
        words(b, out, X * x0, -53.0, 1.0, 0.72, "TO THE BILGES", d=0.25, fit=8.0)
        x = X * 81.2
        for z in (-66.0, -40.0):
            lamp_post(b, x, z, QUAY, 9.0, "z", spread=12.0)
        for x in (84.6, 91.0):
            b.cyl([X * x, QUAY + 3.7, z1 + 2.4], [0.5, 7.4, 0.5], BEAM)
        words(b, "z+", z1 + 2.7, X * 87.8, QUAY + 6.7, 0.7, name, d=0.1, fit=9.0)


# ========================================================= the capsized galleons
def _capsized(isle: Isle) -> None:
    """The two galleons that came ashore on their heads: hollow, a street
    door in each upside-down stern.  West, the Upside-Down Tavern; east, the
    cannon foundry."""
    b = isle.b
    for X in (1.0, -1.0):
        name, paint = wreck("capsized", X)
        lower, upper, wale, stripe, trim = PAINT[paint]
        area = side_of(CAPSIZED, X)
        x0, x1, z0, z1 = area
        door = (47.0, 53.4)                              # the side door, on the lane (z)
        h, wall, t = 19.0, 0.42, 1.6
        shape = _shell(b, area, QUAY, h, paint, X, door, wall, t)
        cx = (x0 + x1) / 2.0
        # her stern, which is upside down too
        d0, d1 = cx - 4.6, cx + 4.6
        head = QUAY + 9.4
        for k, ((ya, wa), (yb, wb)) in enumerate(zip(shape, shape[1:])):
            half = (wa + wb) / 2.0
            for p in carve((cx - half, cx + half, ya, yb), [(d0, d1, QUAY - 1.0, head)]):
                if p[1] - p[0] < 0.2:
                    continue
                colour = upper if k == 0 else lower
                part = box(b, p[0], p[1], p[2], p[3], z0 - 0.4, z0 + 1.2, colour, decal="hulltown_seam3")
                part["dw"] = 1
                WALLS[id(part)] = FACE["z-"]
        doorway(b, "z-", z0 - 0.4, d0, d1, QUAY, head, trim, wale, back=0.0, out=0.17)
        for s in (-1.0, 1.0):
            window(b, "z-", z0 - 0.4, cx + s * 8.2, QUAY + 4.6, 3.4, 4.0, 0.05, k=int(s) + 1, lit=0.8, sill=False)
            wall_lamp(b, "z-", z0 - 0.4, cx + s * 5.9, QUAY + 9.0, reach=2.6, drop=0.4, spread=12.0)
        for s in (-1.0, 0.0, 1.0):
            window(b, "z-", z0 - 0.4, cx + s * 4.4, QUAY + 14.0, 3.0, 2.6, 0.05, k=int(s) + 2, lit=0.6, sill=False)
        # her name, as she would have it read
        w = 13.0
        panel(b, "z-", z0 - 0.4, cx, head + 1.95, w + 0.5, 1.9, 0.0, 0.12, GOLD, collide=False)
        x, z = cx, z0 - 0.4 - 0.10
        b.box([x, head + 1.95, z], [w, 1.4, 0.16], wale, collide=False, r=[0.0, math.pi, math.pi],
              decal=sign_decal(name, wale, "#ffe09a", w / 1.4))


def _shell(b: ArenaArea, area: Rect, y: float, h: float, paint: str, X: float, door: Tuple[float, float], wall: float,
           t: float) -> List[Tuple[float, float]]:
    """The hollow hull itself: :func:`capsize` with a door cut in the side
    that faces the city."""
    x0, x1, z0, z1 = area
    c, w = (x0 + x1) / 2.0, (x1 - x0) / 2.0
    shape = capsize(b, area, y, h, paint, "z", 1.0, taper=0.25, wall=wall, t=t, solid=False, steps=5,
                    cut=(-X, door[0], door[1]))
    box(b, (x0 + x1) / 2.0 - 1.1, (x0 + x1) / 2.0 + 1.1, y + h - 1.9, y + h - 0.3, z0 + 0.5, z0 + (z1 - z0) * 0.745, BEAM, collide=False)
    lower, upper, wale, stripe, trim = PAINT[paint]
    s1 = z0 + (z1 - z0) * 0.75
    hw = h * wall
    city = -X                                             # which side the city is on
    for s in (-1.0, 1.0):
        g0, g1 = sorted((c + s * (w - t), c + s * (w + 0.28)))
        runs = [(z0 + 1.2, s1)]
        if s == city:
            runs = [(z0 + 1.2, door[0]), (door[1], s1)]
        for a, z in runs:
            ghost(b, g0, g1, y, y + hw, a, z)
    # blocks up her curve, a step high each: her roof is walked on from Keel Alley
    rows = 5
    low = y + hw
    for k in range(rows):
        top = y + hw + h * (1.0 - wall) * (k + 1) / rows
        rel = y + hw + h * (1.0 - wall) * (k + 0.55) / rows
        half = 0.6
        for (ha, wa), (hb, wb) in zip(shape, shape[1:]):
            if ha <= rel <= hb:
                half = wa + (wb - wa) * (rel - ha) / max(1e-6, hb - ha)
        inner = 0.0 if k >= 3 else max(0.0, half - 2.6)
        for s in ((-1.0, 1.0) if inner > 0.0 else (0.0,)):
            if s:
                g0, g1 = sorted((c + s * inner, c + s * half))
            else:
                g0, g1 = c - half, c + half
            ghost(b, g0, g1, low if inner else low + 0.3, top - 0.03, z0 + 1.2, s1)
        low = top - 0.03
    for f0, f1, k in ((0.0, 0.5, 0.80), (0.5, 0.92, 0.34)):
        a, z = s1 + (z1 - s1) * f0, s1 + (z1 - s1) * f1
        ghost(b, c - w * k, c + w * k, y, y + h, a, z)
    # the frame round the side door, cut through the strakes with a porch
    f = "x-" if X > 0 else "x+"
    at = c + city * w
    for u in door:
        a, z = (u - 0.6, u + 0.06) if u == door[0] else (u - 0.06, u + 0.6)
        on(b, f, at, a, z, y, y + hw + 0.2, -t - 0.06, 0.9, trim)
    on(b, f, at, door[0] - 0.6, door[1] + 0.6, y + hw + 0.2, y + hw + 1.0, -t - 0.08, 1.0, wale)
    return shape


# ============================================================ the harbour
def _moles(isle: Isle) -> None:
    """The towers on the harbour's moles: the shot tower (west) and the
    harbour light (east), each built of whatever ships were left."""
    b = isle.b
    for X in (1.0, -1.0):
        r = side_of(MOLE_TOWER, X)
        cx, cz = (r[0] + r[1]) / 2.0, (r[2] + r[3]) / 2.0
        door = (cx - 3.5, cx + 3.5)
        # a round-shouldered stack: five hulls' waists one on another, drawing in
        y = QUAY
        paints = ("cream", "oxblood", "cream", "oxblood", "cream") if X > 0 else ("grey", "tar", "grey", "tar", "grey")
        for k in range(5):
            half = 9.0 - k * 0.9
            h = (10.0, 9.0, 8.4, 8.0, 7.4)[k]
            lower, upper, wale, stripe, trim = PAINT[paints[k]]
            for f in ("z-", "z+", "x-", "x+"):
                at = {"z-": cz - half, "z+": cz + half, "x-": cx - half, "x+": cx + half}[f]
                lo, hi = (cx - half + 2.4, cx + half - 2.4) if f[0] == "z" else (cz - half + 2.4, cz + half - 2.4)
                holes = [(door[0], door[1], y - 1.0, y + 8.0)] if k == 0 and f == "z-" else []
                for j in range(3):
                    ya, yb = y + (h - 0.8) * j / 3.0, y + (h - 0.8) * (j + 1) / 3.0
                    for p in carve((lo, hi, ya, yb), holes):
                        if p[1] - p[0] > 0.2 and p[3] - p[2] > 0.2:
                            on(b, f, at, p[0], p[1], p[2], p[3], -1.4, (0.0, 0.25, 0.1)[j], (lower, upper, upper)[j],
                               decal="hulltown_seam2", collide=False)["dw"] = 1
                    if j == 1 and k > 0:
                        window(b, f, at, (lo + hi) / 2.0, (ya + yb) / 2.0, 2.4, 2.2, 0.27, k=k, lit=0.6, sill=False)
            for sx in (-1.0, 1.0):
                for sz in (-1.0, 1.0):
                    a0, a1 = sorted((cx + sx * half, cx + sx * (half - 2.4)))
                    c0, c1 = sorted((cz + sz * half, cz + sz * (half - 2.4)))
                    p = prism(b, a0, a1, y, y + h - 0.8, c0, c1, -sx, -sz, wale, decal="hulltown_seam3")
                    p["dw"] = 1
            box(b, cx - half - 0.5, cx + half + 0.5, y + h - 0.8, y + h, cz - half + 1.6, cz + half - 1.6, trim, collide=False)
            box(b, cx - half + 1.6, cx + half - 1.6, y + h - 0.82, y + h - 0.02, cz - half - 0.5, cz + half + 0.5, trim, collide=False)
            # solid: the ground floor hollow, the rest of it not worth climbing
            if k == 0:
                for p in carve((cx - half - 0.35, cx + half + 0.35, cz - half - 0.35, cz + half + 0.35),
                               [(cx - half + 1.4, cx + half - 1.4, cz - half + 1.4, cz + half - 1.4),
                                (door[0], door[1], cz - half - 1.0, cz - half + 2.0)]):
                    ghost(b, p[0], p[1], y, y + h + 0.03, p[2], p[3])
                ghost(b, door[0], door[1], y + 8.0, y + h + 0.03, cz - half - 0.35, cz - half + 1.38)
            else:
                for p in carve((cx - half - 0.55, cx + half + 0.55, cz - half - 0.55, cz + half + 0.55),
                               [(cx - 3.4, cx + 3.4, cz - 3.4, cz + 3.4)]):
                    ghost(b, p[0], p[1], y - 0.8, y + h, p[2], p[3])
            y += h
        doorway(b, "z-", cz - 9.0, door[0], door[1], QUAY, QUAY + 8.0, GOLD, PAINT[paints[0]][2], back=1.45, out=0.5)
        words(b, "z-", cz - 9.0, cx, QUAY + 9.5, 1.0, "HARBOUR LIGHT" if X > 0 else "SHOT TOWER", d=0.46, fit=12.0)
        for u in (door[0] - 2.0, door[1] + 2.0):
            wall_lamp(b, "z-", cz - 9.0, u, QUAY + 8.0, reach=2.4, drop=0.4, spread=11.0)
        # the head of it
        half = 5.4
        box(b, cx - half - 1.6, cx + half + 1.6, y, y + 0.7, cz - half - 1.6, cz + half + 1.6, BEAM)
        ghost(b, cx - half - 1.5, cx + half + 1.5, y + 0.7, y + 10.2, cz - half - 1.5, cz + half + 1.5)
        rail(b, "x", cz - half - 1.3, cx - half - 1.4, cx + half + 1.4, y + 0.7, colour=GOLD)
        rail(b, "x", cz + half + 1.3, cx - half - 1.4, cx + half + 1.4, y + 0.7, colour=GOLD)
        rail(b, "z", cx - half - 1.3, cz - half - 1.2, cz + half + 1.2, y + 0.7, colour=GOLD)
        rail(b, "z", cx + half + 1.3, cz - half - 1.2, cz + half + 1.2, y + 0.7, colour=GOLD)
        glow = "#ffe9a8" if X > 0 else "#ff8a3a"
        box(b, cx - 3.2, cx + 3.2, y + 0.7, y + 6.0, cz - 3.2, cz + 3.2, glow, material="neon", collide=False)
        for sx in (-1.0, 1.0):
            for sz in (-1.0, 1.0):
                box(b, cx + sx * 3.3 - 0.35, cx + sx * 3.3 + 0.35, y + 0.7, y + 6.0, cz + sz * 3.3 - 0.35, cz + sz * 3.3 + 0.35, IRON)
        dinghy(b, cx, y + 6.0, cz, "x", X, 12.0, 8.4, 3.4, "teal" if X > 0 else "tar", over=True)
        light(cx, y + 3.0, cz, 46.0, 1.5, AMBER, floor=QUAY - 1.0)


def _hulk(isle: Isle) -> None:
    """The Prison Hulk in the middle of the harbour: an old line-of-battle
    ship with her masts out, a village of huts on her deck, her gun deck all
    cells; gangways to her from the Strand and either mole."""
    b = isle.b
    x0, x1, z0, z1 = HULK
    cz = (z0 + z1) / 2.0
    paint = "grey"
    low = BILGE
    ports = [span(X, 15.4, 22.6) for X in (1.0, -1.0)]
    # her hull: hollow, a floor in her a hair above the sea
    box(b, x0, x1, SEABED, low, z0 + 0.4, z1 - 0.4, "#3a2e26")
    planks(b, (x0 + 1.4, x1 - 1.4, z0 + 1.4, z1 - 1.4), low, "x", WET, seed=3)
    for f, at in (("z-", z0), ("z+", z1)):
        broadside(b, f, at, x0, x1, SEA_TOP - 0.4, HULK_DECK - 0.04, paint, seed=4, ports=4.6, lids="#c8443a", lit=0.8,
                  name="H.M. HULK  LESSON LEARNED" if f == "z+" else "", posts="none")
        zz = sorted((at, at + (1.0 if f == "z-" else -1.0) * 1.2))
        box(b, x0, x1, low, 8.2, zz[0] + (0.1 if f == "z-" else 0.0), zz[1] - (0.1 if f == "z+" else 0.0), "#6d5a4a")
    for X in (1.0, -1.0):
        stem(b, "x", X, X * 36.0, cz, 8.0, 9.0, SEA_TOP - 0.4, HULK_DECK, paint, deck_y=HULK_DECK, rails=1.8)
        box(b, X * 34.8, X * 36.0, low, 8.2, z0 + 1.2, z1 - 1.2, "#6d5a4a")
        for k0, k1, f in ((0.0, 0.24, 0.86), (0.24, 0.48, 0.66), (0.48, 0.74, 0.42)):
            a, c = X * (36.0 + 9.0 * k0), X * (36.0 + 9.0 * k1)
            for s in (-1.0, 1.0):
                if k0 == 0.0:
                    continue
                g0, g1 = sorted((cz + s * 8.0 * f, cz + s * (8.0 * f - 0.6)))
                ghost(b, a, c, HULK_DECK, HULK_DECK + 1.8, g0, g1)
    # her deck, the hatches in it, the rails
    hatch = [side_of((8.0, 26.0, cz - 3.4, cz + 3.4), X) for X in (1.0, -1.0)]
    slabs(b, (x0, x1, z0, z1), HULK_DECK, 0.8, holes=hatch)
    planks(b, (x0, x1, z0, z1), HULK_DECK, "x", WET, holes=hatch, seed=5)
    ceiling(b, (x0 + 1.4, x1 - 1.4, z0 + 1.4, z1 - 1.4), 8.2, "x", holes=hatch)
    for X in (1.0, -1.0):
        stairs(b, "x", X * 26.0, X * 8.0, cz - 3.4, cz + 3.4, low, HULK_DECK, WET, open_=True)
        h = side_of((8.0, 26.0, cz - 3.4, cz + 3.4), X)
        for s in (-1.0, 1.0):
            rail(b, "x", cz + s * 3.6, h[0], h[1], HULK_DECK)
        rail(b, "z", X * 26.2, cz - 3.6, cz + 3.6, HULK_DECK)
        # the gangways: from the mole, and from the Strand
        for k in range(6):
            a, c = X * (78.0 - k * 1.8), X * (78.0 - (k + 1) * 1.8)
            box(b, a, c, QUAY + (k + 1) * 7.0 / 6.0 - 0.7, QUAY + (k + 1) * 7.0 / 6.0, cz - 3.2, cz + 3.2, WET[k % 4], studs=True)
        a, c = span(X, 40.0, 67.2)
        slabs(b, (a, c, cz - 3.2, cz + 3.2), HULK_DECK, 0.6, colour=TIMBER)
        planks(b, (a, c, cz - 3.2, cz + 3.2), HULK_DECK + 0.05, "z", WET, width=2.5, seed=2)
        for s in (-1.0, 1.0):
            rail(b, "x", cz + s * 3.0, *span(X, 42.6, 67.2), HULK_DECK, every=6.0)
        for x in (47.0, 57.0, 66.0):
            for s in (-1.0, 1.0):
                b.cyl([X * x, (SEABED + HULK_DECK - 0.6) / 2.0, cz + s * 2.6], [1.1, HULK_DECK - 0.6 - SEABED, 1.1], TIMBER)
        lo, hi = ports[0 if X > 0 else 1]
        stairs(b, "z", STRAND, z0, lo, hi, QUAY, HULK_DECK, WET, open_=True)
        for xx in (lo, hi):
            for z, y in ((85.0, 4.6), (90.0, 7.1)):
                b.cyl([xx + (0.5 if xx == lo else -0.5), (SEABED + y - 1.5) / 2.0, z], [1.0, y - 1.5 - SEABED, 1.0], TIMBER)
            rod(b, (xx, QUAY + 3.0, STRAND + 0.4), (xx, HULK_DECK + 2.6, z0), 0.18, ROPE)
        bulwark(b, "x", z0 + 0.3, *span(X, 0.0, 36.0), HULK_DECK, paint, gaps=[(lo + 0.2, hi - 0.2)])
        bulwark(b, "x", z1 - 0.3, *span(X, 0.0, 36.0), HULK_DECK, paint, lamps=17.0, spread=9.0)


# ============================================================ the careening beach
def _beach(isle: Isle) -> None:
    """The beach where the city began: the Ribs -- the first wreck of all,
    nothing left of her but her bones -- and boats hauled up to be scraped."""
    b = isle.b
    rng = isle.rng
    cz = -100.0
    box(b, -46.0, 46.0, -0.6, 1.7, cz - 1.3, cz + 1.3, "#7f6a55")
    planks(b, (-46.0, 46.0, cz - 1.3, cz + 1.3), 1.7, "x", ("#a08a70", "#927d65"), width=2.6)
    n = 9
    for k in range(n):
        x = -40.0 + 80.0 * k / (n - 1)
        u = abs(x) / 46.0
        half = 15.0 * math.sqrt(max(0.05, 1.0 - u * u * 0.86))
        h = 13.0 + 5.0 * u
        for s in (-1.0, 1.0):
            if (k, s) in ((2, 1.0), (6, 1.0)):
                h2 = 5.0                                  # a pair snapped short
            else:
                h2 = h
            pts = [(1.2, 0.5), (half * 0.62, 1.0), (half * 0.95, 3.6), (half, h2 * 0.62), (half * 0.86, h2)]
            for (da, ya), (dc, yc) in zip(pts, pts[1:]):
                rod(b, (x, ya, cz + s * da), (x, yc, cz + s * dc), 1.25 if ya < 4.0 else 1.05, ("#b8a486", "#ab9779")[k % 2])
            y0 = isle.top(x, cz + s * half * 0.97, 3.0)
            ghost(b, x - 0.6, x + 0.6, min(y0, -0.6), h2 * 0.62, cz + s * half * 0.95 - 0.7, cz + s * half * 0.95 + 0.7)
    for X in (1.0, -1.0):
        rod(b, (X * 45.0, 1.0, cz), (X * 53.0, 17.0, cz), 1.5, "#ab9779")
        ghost(b, X * 45.4, X * 48.0, -1.0, 6.0, cz - 0.7, cz + 0.7)
        # a cutter hove down to have her bottom scraped
        name = "teal" if X < 0 else "rose"
        x, z = X * 74.0, -98.0
        lower, upper, wale, stripe, trim = PAINT[name]
        y = 0.2
        box(b, x - 9.0, x + 5.0, y, y + 2.6, z - 3.2, z + 3.2, upper)
        slope(b, x - 9.0, x + 5.0, y + 2.6, y + 6.4, z - 3.2, z + 3.2, "z+", lower, decal="hulltown_seam3")["dw"] = 1
        ghost(b, x - 8.9, x + 4.9, y + 2.6, y + 4.6, z + 0.2, z + 3.1)
        for s in (-1.0, 1.0):
            prism(b, x + 5.0, x + 10.0, y, y + 2.6, *sorted((z, z + s * 3.2)), -1.0, -s, upper)
        box(b, x - 9.2, x + 5.0, y + 1.0, y + 1.5, z - 3.4, z - 3.15, stripe, collide=False)
        b.cyl([x - 1.0, y + 1.4, z - 12.0], [0.7, 18.0, 0.7], TIMBER, collide=False, r=[math.pi / 2.0, 0.0, 0.0])
        ghost(b, x - 1.3, x - 0.7, y + 0.9, y + 1.8, z - 20.0, z - 3.4)
        for u in (-6.0, 2.0):
            rod(b, (x + u, y, z + 5.6), (x + u, y + 4.8, z + 3.0), 0.5, TIMBER)
        isle.campfire(X * 58.0, -87.0)
        light(X * 58.0, 3.4, -87.0, 24.0, 1.5, (1.0, 0.55, 0.22), floor=-3.0)
        pool(b, X * 58.0, 1.25, -87.0, 15.0, 8.0)
        for x, z in ((30.0, -86.0), (92.0, -88.0), (18.0, -107.0), (98.0, -106.0)):
            y = isle.top(X * x, z, 3.0)
            isle.torch(X * x, z, y, 6.5)
            light(X * x, y + 7.8, z, 22.0, 1.3, (1.0, 0.6, 0.25), floor=-3.0)
            pool(b, X * x, y, z, 7.4)
        for k in range(7):
            x, z = X * rng.uniform(14.0, 100.0), rng.uniform(-112.0, -86.0)
            if abs(z - cz) < 18.0 and abs(x) < 52.0 or abs(abs(x) - 74.0) < 13.0 or abs(abs(x) - 58.0) < 7.0:
                continue
            y = isle.top(x, z, 3.0)
            s = rng.uniform(1.6, 3.4)
            box(b, x - s, x + s, min(y, 0.0) - 1.0, y + s * 0.8, z - s * 0.8, z + s * 0.8, ("#5a6672", "#4f5a66")[k % 2], studs=True)


# ============================================================ the edge of the world
def _edges(isle: Isle) -> None:
    """Rocks round the bay with older wrecks on them, their lamps lit too;
    beyond them a graveyard of ships on the horizon."""
    b = isle.b
    rng = random.Random(0x5EA)
    hx, hz = HALF
    m = b.margin
    tones = ("#3d4a58", "#36424f", "#445260")
    n = 18
    for k in range(n):
        z = -hz - m + (k + 0.5) * (2 * hz + 2 * m) / n
        d = (2 * hz + 2 * m) / n - rng.uniform(0.6, 3.0)
        for s in (-1.0, 1.0):
            h = rng.uniform(1.0, 7.0) if abs(z) > 34.0 else rng.uniform(-1.6, 1.0)
            w = rng.uniform(7.0, m - 2.0)
            box(b, s * (hx + 1.0), s * (hx + 1.0 + w), SEABED, h, z - d / 2.0, z + d / 2.0, tones[k % 3], studs=True)
            if h > 4.0:
                box(b, s * (hx + 4.0), s * (hx + 3.0 + w), h, h + rng.uniform(2.0, 6.0), z - d / 3.0, z + d / 3.0, tones[(k + 1) % 3],
                    studs=True)
    n = 24
    for k in range(n):
        x = -hx + (k + 0.5) * 2 * hx / n
        d = 2 * hx / n - rng.uniform(0.6, 3.0)
        for s in (-1.0, 1.0):
            h = rng.uniform(0.0, 6.0) if s < 0 or abs(x) > 46.0 else rng.uniform(-1.8, -0.4)
            w = rng.uniform(6.0, m - 2.0)
            box(b, x - d / 2.0, x + d / 2.0, SEABED, h, s * (hz + 1.0), s * (hz + 1.0 + w), tones[(k + 1) % 3], studs=True)
    # the ones still out there: hulls on the rocks, lit from inside
    def far(x: float, z: float, y: float, yaw: float, s: float, paint: str, lean: float = 0.0, over: bool = False) -> None:
        r = Rel(b, x, y, z, yaw, s)
        lower, upper, wale, stripe, trim = PAINT[paint]
        rr = (0.0, 0.0, lean)
        for x0, w, h, dy in ((0.0, 24.0, 9.0, 4.0), (15.0, 8.0, 8.4, 4.4), (20.6, 4.0, 7.4, 5.0)):
            r.box((x0, dy, 0.0), (w, h, 9.0 - abs(x0) * 0.33), lower if over else upper, r=rr)
        r.box((0.0, 7.0 if not over else 9.4, 0.0), (24.4, 1.0, 9.6 if not over else 5.0), stripe if not over else lower, r=rr)
        if not over:
            r.box((-9.0, 10.6, 0.0), (7.0, 4.6, 8.0), upper, r=rr)
            for xm, hm in ((-7.0, 17.0), (2.0, 25.0), (11.0, 19.0)):
                r.rod((xm - lean * 6.0, 8.0, 0.0), (xm - lean * (hm + 8.0), 8.0 + hm, 0.0), 0.9, "#4d3b30")
                r.box((xm - lean * (hm * 0.6 + 8.0), 8.0 + hm * 0.62, 0.0), (0.6, 0.6, 11.0), "#4d3b30", r=rr)
        e = 1.0 if -(x * math.sin(yaw) + z * math.cos(yaw)) > 0.0 else -1.0
        for k in range(5):
            r.box((-9.0 + k * 4.6, 4.8, e * 4.56), (1.5, 1.4, 0.2), GLOWS[k % 4], r=rr, material="neon")
    for x, z, y, yaw, s, paint, lean, over in (
            (-250.0, -150.0, 2.0, 0.6, 2.2, "teal", 0.22, False), (-120.0, -235.0, 1.0, 0.1, 2.4, "oxblood", -0.16, False),
            (30.0, -262.0, 0.0, 2.9, 2.8, "navy", 0.12, False), (165.0, -222.0, 1.0, 0.5, 2.3, "ochre", 0.0, True),
            (262.0, -120.0, 2.0, 2.3, 2.4, "violet", -0.2, False), (268.0, 60.0, 0.0, 1.4, 2.2, "rose", 0.18, False),
            (-272.0, 40.0, 0.0, 1.8, 2.5, "copper", 0.0, True), (-240.0, 178.0, 0.0, 2.6, 2.3, "cream", -0.18, False),
            (232.0, 190.0, 0.0, 0.8, 2.6, "oxblood", 0.14, False), (-110.0, 262.0, -1.0, 0.2, 2.2, "tar", 0.1, False),
            (118.0, 276.0, -1.0, 3.0, 2.4, "teal", -0.12, False)):
        w = 30.0 * s
        for k in range(3):
            f = 1.0 - k * 0.26
            box(b, x - w * 0.6 * f, x + w * 0.6 * f, -4.0 + k * 3.4 - (3.0 if k == 0 else 0.0), -0.6 + k * 3.4, z - w * 0.42 * f,
                z + w * 0.42 * f, tones[k], collide=False)
        far(x, z, y + 6.4, yaw, s, paint, lean, over)
    for k in range(18):
        a = math.tau * (k + rng.uniform(-0.3, 0.3)) / 18.0
        d = rng.uniform(330.0, 470.0)
        w, h = rng.uniform(40.0, 100.0), rng.uniform(18.0, 62.0)
        x, z = math.sin(a) * d * 1.15, math.cos(a) * d
        if math.cos(a) > 0.86:
            h *= 0.3
        for j in range(3):
            f = 1.0 - 0.27 * j
            b.box([x, -4.0 + h * (j + 0.5) / 3.0, z], [w * f, h / 3.0, w * 0.7 * f], ("#20405a", "#1c3a53", "#254861")[j], collide=False,
                  r=[0.0, a, 0.0])


# ================================================================ the figureheads
# what each is carved as, bottom to top: (where, size, which colour, turn)
CARVED: Dict[str, Tuple[Tuple[Tuple[float, float, float], Tuple[float, float, float], int, Tuple[float, float, float]], ...]] = {
    "mermaid": (((0.0, 0.7, 0.3), (1.0, 1.4, 1.0), 0, (0.5, 0.0, 0.0)), ((0.0, 1.9, 0.1), (1.5, 1.5, 1.2), 0, (0.0, 0.0, 0.0)),
                ((0.0, 0.0, 0.9), (2.4, 0.4, 0.9), 0, (0.3, 0.0, 0.0)), ((0.0, 3.4, 0.0), (1.5, 1.6, 0.95), 1, (0.0, 0.0, 0.0)),
                ((0.0, 5.0, 0.1), (1.15, 1.2, 1.1), 1, (0.0, 0.0, 0.0)), ((0.0, 4.7, -0.55), (1.6, 2.6, 0.6), 2, (0.0, 0.0, 0.0)),
                ((0.0, 5.75, 0.05), (1.3, 0.4, 1.25), 3, (0.0, 0.0, 0.0)), ((-1.0, 3.4, -0.4), (0.45, 1.9, 0.5), 1, (0.6, 0.0, -0.2)),
                ((1.0, 3.4, -0.4), (0.45, 1.9, 0.5), 1, (0.6, 0.0, 0.2))),
    "lion": (((0.0, 1.6, 0.0), (1.9, 2.8, 1.7), 0, (0.0, 0.0, 0.0)), ((0.0, 3.9, 0.2), (2.7, 2.7, 1.5), 1, (0.0, 0.0, 0.0)),
             ((0.0, 3.9, 1.0), (1.5, 1.6, 1.2), 0, (0.0, 0.0, 0.0)), ((0.0, 3.5, 1.75), (0.95, 0.8, 0.7), 2, (0.0, 0.0, 0.0)),
             ((0.0, 5.5, 0.4), (1.5, 0.6, 1.2), 3, (0.0, 0.0, 0.0)), ((-0.6, 1.9, 1.1), (0.6, 0.6, 1.8), 0, (-0.35, 0.0, 0.0)),
             ((0.6, 1.9, 1.1), (0.6, 0.6, 1.8), 0, (-0.35, 0.0, 0.0))),
    "admiral": (((0.0, 1.0, 0.0), (1.4, 2.0, 1.1), 2, (0.0, 0.0, 0.0)), ((0.0, 2.9, 0.0), (1.9, 2.0, 1.15), 0, (0.0, 0.0, 0.0)),
                ((0.0, 2.9, 0.55), (0.5, 1.9, 0.2), 2, (0.0, 0.0, 0.0)), ((-1.0, 3.75, 0.0), (0.8, 0.35, 1.0), 3, (0.0, 0.0, 0.0)),
                ((1.0, 3.75, 0.0), (0.8, 0.35, 1.0), 3, (0.0, 0.0, 0.0)), ((0.0, 4.6, 0.0), (1.1, 1.2, 1.05), 1, (0.0, 0.0, 0.0)),
                ((0.0, 5.45, 0.0), (2.5, 0.6, 1.1), 0, (0.0, 0.0, 0.0)), ((0.95, 3.2, 1.0), (0.5, 0.5, 2.2), 0, (-0.25, 0.0, 0.0)),
                ((-1.15, 2.8, 0.0), (0.5, 1.9, 0.6), 0, (0.0, 0.0, 0.0))),
    "queen": (((0.0, 1.3, 0.0), (2.2, 2.6, 1.7), 0, (0.0, 0.0, 0.0)), ((0.0, 3.3, 0.0), (1.4, 1.6, 1.0), 0, (0.0, 0.0, 0.0)),
              ((0.0, 2.55, 0.0), (1.55, 0.3, 1.15), 3, (0.0, 0.0, 0.0)), ((0.0, 4.75, 0.05), (1.1, 1.2, 1.05), 1, (0.0, 0.0, 0.0)),
              ((0.0, 4.6, -0.5), (1.5, 1.9, 0.5), 2, (0.0, 0.0, 0.0)), ((0.0, 5.65, 0.0), (1.3, 0.6, 1.2), 3, (0.0, 0.0, 0.0)),
              ((0.75, 3.2, 0.9), (0.4, 0.4, 1.6), 1, (0.0, -0.3, 0.0)), ((-0.75, 3.2, 0.9), (0.4, 0.4, 1.6), 1, (0.0, 0.3, 0.0)),
              ((0.0, 3.2, 1.7), (0.8, 0.8, 0.5), 3, (0.0, 0.0, 0.8))),
    "parrot": (((0.0, 1.7, 0.0), (1.8, 3.0, 1.5), 0, (0.0, 0.0, 0.0)), ((0.0, 1.9, 0.72), (1.2, 2.0, 0.2), 1, (0.0, 0.0, 0.0)),
               ((0.0, 4.0, 0.1), (1.7, 1.7, 1.6), 0, (0.0, 0.0, 0.0)), ((0.0, 4.0, 1.25), (0.8, 0.9, 1.0), 3, (0.3, 0.0, 0.0)),
               ((-1.1, 2.2, -0.2), (0.4, 2.5, 1.4), 2, (0.2, 0.0, -0.15)), ((1.1, 2.2, -0.2), (0.4, 2.5, 1.4), 2, (0.2, 0.0, 0.15)),
               ((0.0, 5.2, -0.3), (0.5, 1.2, 0.5), 1, (-0.4, 0.0, 0.0)), ((0.86, 4.4, 0.35), (0.12, 0.5, 0.5), 4, (0.0, 0.0, 0.0))),
    "unicorn": (((0.0, 1.5, 0.0), (1.8, 2.8, 1.5), 0, (0.0, 0.0, 0.0)), ((0.0, 3.5, 0.35), (1.15, 2.4, 1.2), 0, (0.35, 0.0, 0.0)),
                ((0.0, 4.8, 1.15), (1.0, 1.1, 2.1), 0, (0.45, 0.0, 0.0)), ((0.0, 4.2, -0.5), (0.5, 3.2, 0.6), 1, (0.3, 0.0, 0.0)),
                ((0.0, 6.1, 1.1), (0.3, 1.9, 0.3), 3, (0.5, 0.0, 0.0)), ((-0.6, 1.9, 1.3), (0.5, 0.5, 1.8), 0, (-0.6, 0.0, 0.0)),
                ((0.6, 1.9, 1.3), (0.5, 0.5, 1.8), 0, (-0.6, 0.0, 0.0))),
    "swan": (((0.0, 1.3, 0.0), (2.0, 2.4, 1.9), 0, (0.0, 0.0, 0.0)), ((0.0, 3.0, 0.55), (0.75, 2.2, 0.75), 0, (0.25, 0.0, 0.0)),
             ((0.0, 4.3, 0.55), (0.7, 1.6, 0.7), 0, (-0.3, 0.0, 0.0)), ((0.0, 5.1, 0.75), (0.95, 0.85, 1.3), 0, (0.0, 0.0, 0.0)),
             ((0.0, 5.0, 1.65), (0.55, 0.4, 0.7), 2, (0.0, 0.0, 0.0)), ((-1.25, 1.9, -0.2), (0.4, 2.0, 2.2), 1, (0.25, 0.0, -0.2)),
             ((1.25, 1.9, -0.2), (0.4, 2.0, 2.2), 1, (0.25, 0.0, 0.2)), ((0.0, 5.7, 0.55), (0.9, 0.4, 0.9), 3, (0.0, 0.0, 0.0))),
    "dragon": (((0.0, 1.5, 0.0), (1.8, 2.8, 1.5), 0, (0.0, 0.0, 0.0)), ((0.0, 1.6, 0.74), (1.1, 2.6, 0.2), 1, (0.0, 0.0, 0.0)),
               ((0.0, 3.6, 0.4), (1.2, 2.0, 1.2), 0, (0.3, 0.0, 0.0)), ((0.0, 5.0, 1.0), (1.4, 0.75, 2.3), 0, (-0.15, 0.0, 0.0)),
               ((0.0, 4.25, 0.95), (1.2, 0.4, 1.9), 2, (0.25, 0.0, 0.0)), ((-0.5, 5.7, -0.1), (0.3, 1.2, 0.3), 3, (-0.5, 0.0, 0.0)),
               ((0.5, 5.7, -0.1), (0.3, 1.2, 0.3), 3, (-0.5, 0.0, 0.0)), ((-1.3, 2.8, -0.5), (1.6, 1.9, 0.2), 2, (0.0, 0.5, 0.3)),
               ((1.3, 2.8, -0.5), (1.6, 1.9, 0.2), 2, (0.0, -0.5, -0.3))),
}
DYES: Dict[str, Tuple[Tuple[str, ...], ...]] = {
    "mermaid": (("#36a8ac", "#e8c49a", "#d8542e", GOLD, BLACK), ("#4f9a5a", "#c98f62", "#2a2521", "#f4e8c6", BLACK)),
    "lion": ((GOLD, "#c8642e", "#f0e2be", "#c8443a", BLACK), ("#f4e8c6", "#a03a32", "#35899e", GOLD, BLACK)),
    "admiral": (("#3862a0", "#e8c49a", "#f4e8c6", GOLD, BLACK), ("#c8443a", "#c98f62", "#f4e8c6", GOLD, BLACK)),
    "queen": (("#f4e8c6", "#e8c49a", "#8a3a22", GOLD, BLACK), ("#7d62ac", "#c98f62", "#2a2521", GOLD, BLACK)),
    "parrot": (("#c8443a", "#fad066", "#3862a0", "#332523", BLACK), ("#368660", "#fad066", "#36a8ac", "#332523", BLACK)),
    "unicorn": (("#f6ecd0", "#de8092", "#f6ecd0", GOLD, BLACK), ("#87949e", "#3862a0", "#87949e", GOLD, BLACK)),
    "swan": (("#f6f0e0", "#e4dcc4", "#eca838", GOLD, BLACK), ("#3a3436", "#2a2628", "#c8443a", GOLD, BLACK)),
    "dragon": (("#368660", "#eead44", "#c8443a", "#f0e2be", BLACK), ("#b2586c", "#f0c864", "#58448a", "#f0e2be", BLACK)),
}
KINDS = ("mermaid", "admiral", "parrot", "lion", "queen", "unicorn", "swan", "dragon")
# where a kind's eyes are, for when they light up: (how far apart, height, how far out)
EYES: Dict[str, Tuple[float, float, float]] = {
    "mermaid": (0.28, 5.1, 0.68), "admiral": (0.26, 4.7, 0.55), "parrot": (0.44, 4.4, 0.92), "lion": (0.36, 4.3, 1.62),
    "queen": (0.27, 4.85, 0.60), "unicorn": (0.54, 5.0, 1.30), "swan": (0.49, 5.2, 1.05), "dragon": (0.5, 5.3, 1.75)}
STATUES: List[List[Any]] = []                    # the ones in the square: [x, y, z, yaw, kind, dye]


def figurehead(b: ArenaArea, x: float, y: float, z: float, yaw: float, kind: str, dye: int = 0, s: float = 1.0,
               lean: float = 0.30) -> None:
    """A ship's figurehead, breasting forward the way she did under her
    bowsprit: carved in blocks, painted like a fairground."""
    r = Rel(b, x, y, z, yaw, s)
    c, n = math.cos(lean), math.sin(lean)
    colours = DYES[kind][dye % 2]
    for (px, py, pz), size, which, turn in CARVED[kind]:
        r.box((px, py * c - pz * n, py * n + pz * c), size, colours[which], r=(lean + turn[0], turn[1], turn[2]))


def _square(isle: Isle) -> None:
    """Figurehead Square: forty figureheads off forty wrecks on their posts
    in two rows, lanterns strung between them, and in the middle the
    monument to the Unknown Stowaway: a barrel, with somebody in it.  (The
    figureheads are a rig: they turn to look at whoever has the Black Spot.)"""
    b = isle.b
    n = 0
    for row, z in enumerate((46.4, 60.2)):
        for k in range(12):
            x = -49.5 + 9.0 * k
            _plinth(b, x, z, n, [0.0] if row == 0 else [0.0, math.pi])
            n += 1
        for k in range(4):
            a, c = -49.9 + 25.0 * k, -49.9 + 25.0 * (k + 1)
            box(b, a, min(c, 50.0), L2 + 13.0, L2 + 13.7, z - 0.4, z + 0.4, "#a03a32")
        for k in range(11):
            lantern(b, -45.0 + 9.0 * k, L2 + 13.0, z, 1.2 + 0.5 * ((k * 3 + row) % 3), 2 if (k + row) % 5 == 2 else 0,
                    spread=12.0, r=17.0)
    for X in (1.0, -1.0):
        for z in (46.4, 60.2):
            _plinth(b, X * 60.0, z, n, [-X * math.pi / 2.0])
            n += 1
    # the monument
    for k, (w, y0, y1) in enumerate(((8.0, 0.0, 0.7), (6.0, 0.7, 1.4), (4.2, 1.4, 4.0))):
        box(b, -w / 2.0, w / 2.0, L2 + y0, L2 + y1, 50.0 - w / 2.0, 50.0 + w / 2.0, SETTS[(k * 2) % 4], studs=k < 2)
    box(b, -2.3, 2.3, L2 + 4.0, L2 + 4.3, 47.7, 52.3, GOLD)
    barrel(b, 0.0, 50.0, L2 + 4.3, s=1.25)
    ghost(b, -1.4, 1.4, L2 + 4.3, L2 + 8.0, 48.6, 51.4)
    for f, at in (("z+", 52.1), ("z-", 47.9)):
        panel(b, f, at, 0.0, L2 + 2.7, 3.6, 1.7, -0.05, 0.14, GOLD, decal=sign_decal("TO THE UNKNOWN STOWAWAY", GOLD, "#4a2e1e", 2.1),
              collide=False)


def _plinth(b: ArenaArea, x: float, z: float, n: int, yaws: Sequence[float]) -> None:
    """A figurehead's place in the square: a block of an old keel in her own
    ship's colours, the stem post she was cut off with behind her."""
    wide = 2.0 if len(yaws) == 1 else 2.8
    paint = PAINT[("oxblood", "navy", "bottle", "ochre", "violet", "teal")[n % 6]]
    box(b, x - 1.15, x + 1.15, L2, L2 + 0.5, z - wide / 2.0 - 0.15, z + wide / 2.0 + 0.15, TAR)
    box(b, x - 0.95, x + 0.95, L2 + 0.5, L2 + 2.7, z - wide / 2.0, z + wide / 2.0, paint[1])
    box(b, x - 1.15, x + 1.15, L2 + 2.7, L2 + 3.1, z - wide / 2.0 - 0.15, z + wide / 2.0 + 0.15, GOLD)
    ghost(b, x - 1.1, x + 1.1, L2 + 3.1, L2 + 13.0, z - wide / 2.0 - 0.1, z + wide / 2.0 + 0.1)
    for j, yaw in enumerate(yaws):
        dx, dz = math.sin(yaw), math.cos(yaw)
        off = -0.3 if len(yaws) == 1 else 0.45
        STATUES.append([x + dx * off, L2 + 3.0, z + dz * off, round(yaw, 4), (n * 3 + j * 4 + n // 8) % 8, (n + j) % 2])
        if n % 3 == 0:
            panel(b, {0.0: "z+", math.pi: "z-"}.get(yaw, "x+" if dx > 0 else "x-"), z + dz * wide / 2.0 if abs(dz) > 0.5 else x + dx * 0.95,
                  x if abs(dz) > 0.5 else z, L2 + 1.6, 1.5, 1.2, -0.05, 0.12, GOLD, decal="hulltown_crest", collide=False)
    back = 0.0 if len(yaws) == 2 else -1.0
    dx, dz = math.sin(yaws[0]) * back, math.cos(yaws[0]) * back
    b.cyl([x + dx * 0.9, L2 + 8.0, z + dz * 0.9], [0.7, 10.0, 0.7], TIMBER, collide=False)


# ================================================================ the streets' dressing
def _poke(b: ArenaArea, face: str, at: float, u: float, y: float, paint: str, kind: str = "", n: int = 0) -> None:
    """The bow of some small wreck jutting out of a wall over the street,
    well over everybody's heads, a figurehead under her bowsprit."""
    axis = face[0]
    way = 1.0 if face[1] == "+" else -1.0
    stem(b, axis, way, at + way * 0.2, u, 3.6, 6.4, y, y + 4.6, paint, rails=0.9)
    p = lambda d, yy: (at + way * d, yy, u) if axis == "x" else (u, yy, at + way * d)   # noqa: E731
    rod(b, p(5.6, y + 4.8), p(11.5, y + 7.4), 0.5, TIMBER, "cyl")
    if kind:
        yaw = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}[face]
        x, _, z = p(6.6, 0.0)
        figurehead(b, x, y + 0.9, z, yaw, kind, n, 0.95, lean=0.53)


def _kiosk(b: ArenaArea, area: Rect, y: float, h: float, paint: str, face: str, axis: str = "z", way: float = 1.0, n: int = 0) -> None:
    """An upturned boat with a front door: somebody's house."""
    capsize(b, area, y, h, paint, axis, way, taper=0.3, wall=0.46, steps=3, seams=1, small=True)
    x0, x1, z0, z1 = area
    if face[0] == "x":
        at = x1 if face == "x+" else x0
        lo, hi = z0, z1
    else:
        at = z1 if face == "z+" else z0
        lo, hi = x0, x1
    mid = lo + (hi - lo) * (0.36 if way > 0 else 0.64)
    panel(b, face, at, mid, y + 2.9, 3.2, 5.8, 0.2, 0.38, PAINT[paint][4], collide=False)
    panel(b, face, at, mid, y + 2.75, 2.6, 5.3, 0.3, 0.45, "#4a2e1e", decal="hulltown_door", collide=False)
    window(b, face, at, mid + (2.9 if way > 0 else -2.9), y + 3.2, 1.5, 1.7, 0.28, k=n, lit=0.8, sill=False)
    cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    px, pz = (cx, cz - way * (z1 - z0) * 0.22) if axis == "z" else (cx - way * (x1 - x0) * 0.22, cz)
    b.cyl([px, y + h + 0.9, pz], [0.8, 2.6, 0.8], IRON, material="metal")
    b.cone([px, y + h + 2.5, pz], [1.5, 0.7, 1.5], IRON, material="metal", collide=False)


def _alleys(isle: Isle) -> None:
    """Keel Alley: bows over the street, upturned boats along its edge,
    barrels, crates, awnings, planters, washing."""
    b = isle.b
    for X in (1.0, -1.0):
        f, back = fx(X), fx(-X)
        _poke(b, f, X * 58.0, -41.0, L2 + 9.6, "ochre" if X > 0 else "rose", "parrot" if X > 0 else "mermaid", 0)
        _poke(b, f, X * 58.0, 14.6, L2 + 9.6, "violet" if X > 0 else "copper", "dragon" if X > 0 else "lion", 1)
        _kiosk(b, side_of((70.6, 77.0, -43.5, -31.0), X), L2, 6.6, "copper" if X > 0 else "ochre", back, "z", 1.0, 1)
        _kiosk(b, side_of((70.6, 77.0, -27.5, -14.5), X), L2, 6.6, "rose" if X > 0 else "bottle", back, "z", -1.0, 2)
        # what is left out in the street
        for x, z in ((60.2, -23.0), (60.2, -20.2), (60.0, 9.6), (60.0, 34.0)):
            barrel(b, X * x, z, L2, ("#9a6a42", "#7e5a3c", "#a87a4e")[int(abs(z)) % 3])
        crate(b, X * 60.2, -35.8, L2, 2.8)
        crate(b, X * 60.4, 16.4, L2, 2.4)
        crate(b, X * 60.4, 16.4, L2 + 2.4, 1.8, "#a07848")
        dinghy(b, X * 60.2, L2, 30.2, "z", 1.0, 6.4, 2.6, 1.7, "teal" if X > 0 else "oxblood", fill="#3c6a44", solid=True, tall=1.7)
        for k in range(5):
            b.box([X * 60.2, L2 + 2.4, 27.8 + k * 1.0], [0.9, 1.2, 0.8], ("#4f9a4a", "#3f8a44")[k % 2], collide=False)
            b.box([X * 60.2 + 0.2, L2 + 3.1, 27.8 + k * 1.0], [0.5, 0.5, 0.5], ("#e8542e", "#ffd84a", "#de8092")[k % 3], collide=False)
        # the corner by the ropewalk: a capstan, spars, a heap of anchors
        cx, cz = X * 58.0, -66.0
        b.cyl([cx, L2 + 0.3, cz], [6.4, 0.6, 6.4], TAR)
        b.cyl([cx, L2 + 2.0, cz], [2.4, 2.8, 2.4], OAK[3])
        b.cyl([cx, L2 + 3.8, cz], [3.4, 0.9, 3.4], BEAM)
        for k in range(4):
            a = k * math.pi / 4.0
            b.box([cx, L2 + 3.8, cz], [8.6, 0.35, 0.35], OAK[0], r=[0.0, a, 0.0], collide=k % 2 == 0)
        ghost(b, cx - 4.2, cx + 4.2, L2 + 3.5, L2 + 4.1, cz - 4.2, cz + 4.2)
        _anchor(b, X * 77.0, L2 + 6.4, -57.8, 1.0, math.pi / 2.0)
        box(b, X * 76.4, X * 77.2, L2, L2 + 6.6, -58.2, -57.4, BEAM)
        # the south corner: tables on the terrace over the Strand
        for x, z in ((66.0, 40.0), (73.0, 52.0), (66.0, 56.5)):
            b.cyl([X * x, L2 + 1.25, z], [2.3, 2.5, 2.3], "#8a6040")
            b.cyl([X * x, L2 + 2.6, z], [4.4, 0.3, 4.4], OAK[0])
            for a in (0.5, 2.6, 4.7):
                b.cyl([X * x + math.cos(a) * 3.4, L2 + 0.8, z + math.sin(a) * 3.4], [1.5, 1.6, 1.5], OAK[2])
            b.box([X * x, L2 + 3.1, z], [0.5, 0.7, 0.5], GLOW, material="neon", collide=False)
            light(X * x, L2 + 3.6, z, 10.0, 0.7)
        # the awnings over the shop doors: halves of boats
        for z in (DOOR_1, DOOR_2):
            mid = (z[0] + z[1]) / 2.0
            dinghy(b, X * 59.4, L2 + 8.95, mid, "z", 1.0, 10.0, 3.4, 1.3, "bottle" if z is DOOR_1 else "rose", over=True, solid=True)
        # posters
        for z, k in ((-9.6, 0), (9.6, 1), (13.2, 2), (-12.6, 3)):
            panel(b, f, X * 58.0, z, L2 + 4.6, 2.2, 2.9, 0.66, 0.78, "#efe2c0", decal="hulltown_wanted%d" % ((k + (2 if X < 0 else 0)) % 4),
                  collide=False)
    # washing row, and the street under it: chimneys, tubs, huts on the roofs
    for X in (1.0, -1.0):
        for x, z, y, h in ((44.0, -51.0, L3, 5.0), (52.0, -30.0, L3, 6.0), (42.0, 15.0, L3, 6.4), (30.0, -46.6, L3, 4.6)):
            b.box([X * x, y + h / 2.0, z], [2.2, h, 2.2], "#7d5a50")
            b.box([X * x, y + h + 0.2, z], [2.8, 0.5, 2.8], "#5a4440")
            b.cyl([X * x, y + h + 1.1, z], [1.1, 1.4, 1.1], "#c86a3a")
        _kiosk(b, side_of((41.0, 55.0, -40.5, -34.4), X), L3, 5.6, "teal" if X > 0 else "violet", "z+", "x", X, 3)
        _kiosk(b, side_of((40.0, 47.0, 28.6, 34.6), X), L3, 5.2, "ochre" if X > 0 else "teal", "z-", "x", -X, 4)
        for x, z in ((55.4, -22.0), (55.4, -19.0), (40.2, -17.0), (55.6, 22.0), (10.0, -54.0)):
            barrel(b, X * x, z, L3, "#8a6a4c")
        crate(b, X * 55.0, -14.6, L3, 2.6)
        crate(b, X * 21.0, 33.6, L3, 2.4)
        dinghy(b, X * 12.0, L3, 34.0, "x", X, 7.0, 2.4, 1.6, "oxblood", fill="#3c6a44", solid=True, tall=1.7)
        for k in range(5):
            b.box([X * (9.6 + k * 1.1), L3 + 2.3, 34.0], [0.9, 1.2, 0.9], ("#4f9a4a", "#3f8a44")[k % 2], collide=False)
        # on the poop and the Sister's deck: a gun, a skylight, lockers
        x0, x1 = span(X, 40.4, 46.4)
        box(b, x0, x1, L4, L4 + 1.5, -9.8, -6.8, "#8a6040")
        box(b, x0 + 0.3, x1 - 0.3, L4 + 1.5, L4 + 1.8, -9.5, -7.1, GLOW, material="neon")
        light((x0 + x1) / 2.0, L4 + 2.6, -8.3, 12.0, 0.8)
        for z in (-7.6, 7.6):
            _gun(b, X * 75.0, z, L4, 0.0 if z > 0 else math.pi)
        coil(b, X * 73.0, 3.6, L4, 3.0)
        crate(b, X * 35.6, 6.4, L4, 2.6)
        crate(b, X * 35.6, 3.4, L4, 2.2)
        barrel(b, X * 35.8, -36.8, L4)


def _gun(b: ArenaArea, x: float, z: float, y: float, yaw: float, colour: str = "#3a4048") -> None:
    """A ship's gun on her carriage (solid when she stands square)."""
    r = Rel(b, x, y, z, yaw)
    r.box((0.0, 0.75, -0.2), (1.9, 0.9, 3.2), "#8a4a34", solid=True)
    r.box((0.0, 1.45, -0.9), (1.4, 0.5, 1.6), "#8a4a34")
    for e in (-1.0, 1.0):
        for dz in (-1.1, 0.8):
            r.part("cyl", (e * 1.05, 0.45, dz), (0.9, 0.35, 0.9), IRON, r=(0.0, 0.0, math.pi / 2.0), material="metal")
    r.part("cyl", (0.0, 1.85, 0.9), (1.1, 4.6, 1.1), colour, r=(math.pi / 2.0, 0.0, 0.0), material="metal")
    r.part("cyl", (0.0, 1.85, 3.1), (1.35, 0.4, 1.35), colour, r=(math.pi / 2.0, 0.0, 0.0), material="metal")
    r.part("sph", (0.0, 1.85, -1.6), (0.7, 0.7, 0.7), colour, material="metal")


# ================================================================ inside: the shops
def shelf(b: ArenaArea, face: str, at: float, u: float, y: float, w: float, h: float, decal: str, d: float = 0.0,
          deep: float = 1.0) -> None:
    """A cupboard of things: its carcass, and what is in it painted."""
    on(b, face, at, u - w / 2.0 - 0.25, u + w / 2.0 + 0.25, y - 0.25, y + h + 0.25, d - 0.1, d + deep, BEAM)
    panel(b, face, at, u, y + h / 2.0, w, h, d + deep - 0.05, d + deep + 0.07, "#e0c89c", decal=decal, collide=False)


def _shops(isle: Isle) -> None:
    b = isle.b
    for X in (1.0, -1.0):
        for r, y0, y1 in ((SHOP_1, L2, 21.0), (SHOP_2, L2, 21.0)):
            r = side_of(r, X)
            planks(b, r, L2, "x", OAK, seed=int(r[2]) % 5)
            ceiling(b, r, y1, "x")
            for f, at, lo, hi in (("z+", r[2], r[0], r[1]), ("z-", r[3], r[0], r[1]),
                                  ("x+" if X > 0 else "x-", r[0] if X > 0 else r[1], r[2], r[3])):
                lining(b, f, at, lo, hi, y0, y1, seed=2)
            INDOOR.append((r, y0 - 0.2, y1, (0.62, 0.56, 0.54)))
            for z in (r[2] + 5.0, r[3] - 5.0):
                lantern(b, (r[0] + r[1]) / 2.0, y1 - 0.85, z, 1.2, 0, r=16.0, s=1.3, spread=10.0)
        r = side_of(SHOP_Q, X)
        planks(b, r, QUAY, "x", OAK, seed=3)
        ceiling(b, r, 11.0, "z")
        for f, at, lo, hi in (("z+", r[2], r[0], r[1]), ("x+", r[0], r[2], r[3]), ("x-", r[1], r[2], r[3])):
            lining(b, f, at, lo, hi, QUAY, 11.0, seed=4)
        for a, c in (span(X, 46.0, 58.2), span(X, 65.0, 76.0)):
            lining(b, "z-", r[3], a, c, QUAY, 11.0, seed=1)
        INDOOR.append((r, QUAY - 0.2, 11.0, (0.62, 0.56, 0.54)))
        for x in (52.0, 61.0, 70.0):
            lantern(b, X * x, 10.15, 53.0, 1.4, 0, r=17.0, s=1.3, spread=11.0)
    # ---- west, north: the tattooist.  INK AND REGRET
    X = -1.0
    x_in = -45.0                                               # the shop's back wall
    for z, w, d in ((-35.0, 4.6, 0), (-28.0, 5.4, 1), (-19.0, 7.0, 0)):
        panel(b, "x-", x_in, z, L2 + 5.0, w, 4.8, 0.6, 0.78, "#efe2c0", decal="hulltown_flash%d" % d, collide=False)
    words(b, "x-", x_in, -26.0, L2 + 8.1, 0.62, "INK AND REGRET", d=0.75, fit=10.0)
    r = Rel(b, -48.8, L2, -20.0, -math.pi / 2.0)
    r.box((0.0, 1.2, 0.0), (2.6, 0.5, 2.8), "#a03a32", solid=True)
    r.box((0.0, 2.6, -1.3), (2.6, 3.2, 0.5), "#a03a32", solid=True)
    r.box((0.0, 0.5, 0.0), (1.0, 1.0, 1.0), IRON, solid=True)
    table(b, -48.2, -16.0, L2, 3.4, 2.4)
    ghost(b, -49.9, -46.5, L2 + 2.6, L2 + 4.6, -17.2, -14.8)
    for k in range(5):
        b.cyl([-49.4 + k * 0.6, L2 + 2.95, -16.0 + (k % 2) * 0.7], [0.42, 0.6, 0.42],
              ("#2a55c8", "#c8443a", "#2a2521", "#368660", "#7d62ac")[k], collide=False)
    shelf(b, "z+", -38.0, -51.0, L2 + 1.0, 7.0, 6.0, "hulltown_jars")
    # ---- west, south: wigs for one-eyed parrots
    words(b, "x-", x_in, 22.5, L2 + 8.1, 0.56, "WIGS FOR ONE-EYED PARROTS", d=0.75, fit=17.0)
    shelf(b, "x-", x_in, 17.0, L2 + 1.0, 7.0, 6.0, "hulltown_wigs")
    shelf(b, "x-", x_in, 28.0, L2 + 1.0, 7.0, 6.0, "hulltown_wigs")
    box(b, -53.4, -48.6, L2, L2 + 2.6, 29.0, 31.0, OAK[3])
    box(b, -53.6, -48.4, L2 + 2.6, L2 + 2.9, 28.8, 31.2, OAK[0])
    for k, (x, z) in enumerate(((-47.6, 13.6), (-50.4, 13.6), (-53.2, 13.6))):
        b.cyl([x, L2 + 2.0, z], [0.3, 4.0, 0.3], BRASS, material="metal")
        b.box([x, L2 + 4.0, z], [1.8, 0.24, 0.24], BRASS, material="metal", collide=False)
        _parrot(b, x, L2 + 4.1, z, 0.0, k)
    # ---- east, north: the notary.  A will is being read
    X = 1.0
    words(b, "x+", 45.0, -26.0, L2 + 8.1, 0.6, "WILLS READ ALOUD", d=0.75, fit=12.0)
    panel(b, "x+", 45.0, -26.0, L2 + 4.9, 4.2, 4.8, 0.5, 0.74, GOLD, collide=False)
    panel(b, "x+", 45.0, -26.0, L2 + 4.9, 3.6, 4.2, 0.6, 0.80, "#efe2c0", decal="hulltown_portrait", collide=False)
    shelf(b, "x+", 45.0, -34.0, L2 + 1.0, 5.4, 6.4, "hulltown_books")
    shelf(b, "x+", 45.0, -18.6, L2 + 1.0, 5.4, 6.4, "hulltown_books")
    box(b, 47.0, 48.8, L2, L2 + 3.0, -23.2, -18.4, "#6a3a2a")
    box(b, 46.8, 49.0, L2 + 3.0, L2 + 3.3, -23.4, -18.2, OAK[2])
    for z in (-36.0, -16.4):
        bench(b, 51.6, z, L2, "x", 5.6)
    # ---- east, south: spectacles, half price (one lens)
    words(b, "x+", 45.0, 22.5, L2 + 8.1, 0.56, "EYES TESTED. EYE PATCHES", d=0.75, fit=17.0)
    panel(b, "x+", 45.0, 22.5, L2 + 4.7, 4.0, 5.4, 0.6, 0.80, "#f6f0dc", decal="hulltown_chart", collide=False)
    shelf(b, "x+", 45.0, 15.6, L2 + 1.0, 5.4, 6.0, "hulltown_patches")
    shelf(b, "x+", 45.0, 29.4, L2 + 1.0, 5.4, 6.0, "hulltown_hooks")
    box(b, 48.6, 53.4, L2, L2 + 2.6, 29.0, 31.0, OAK[3])
    box(b, 48.4, 53.6, L2 + 2.6, L2 + 2.9, 28.8, 31.2, OAK[0])
    # ---- the Strand, west: ships in bottles, and the smallest of them
    words(b, "z+", 44.0, -61.0, QUAY + 8.0, 0.8, "SHIPS IN BOTTLES", d=0.75, fit=16.0)
    for x in (-71.0, -61.0, -51.0):
        shelf(b, "z+", 44.0, x, QUAY + 0.9, 8.4, 6.0, "hulltown_bottles")
    for x in (-68.0, -53.0):
        box(b, x - 2.6, x + 2.6, QUAY, QUAY + 2.4, 51.0, 54.0, OAK[3])
        box(b, x - 2.8, x + 2.8, QUAY + 2.4, QUAY + 2.65, 50.8, 54.2, OAK[0])
        ghost(b, x - 2.6, x + 2.6, QUAY + 2.65, QUAY + 4.9, 51.2, 53.8)
        _bottle(b, x, QUAY + 3.65, 52.5, 1.0, "oxblood" if x < -60 else "navy")
    box(b, -62.0, -60.0, QUAY, QUAY + 3.4, 46.6, 48.6, "#6a3a2a")
    box(b, -62.3, -59.7, QUAY + 3.4, QUAY + 3.7, 46.3, 48.9, GOLD)
    _tiny_town(b, -61.0, QUAY + 3.75, 47.6)
    ghost(b, -62.2, -59.0, QUAY + 3.7, QUAY + 6.2, 46.5, 49.1)
    # ---- the Strand, east: LEGLESS, and the lost-leg cupboard
    words(b, "z+", 44.0, 61.0, QUAY + 8.0, 0.8, "THE LOST LEG CUPBOARD", d=0.75, fit=20.0)
    for x in (51.0, 61.0, 71.0):
        shelf(b, "z+", 44.0, x, QUAY + 0.9, 8.4, 6.0, "hulltown_legs")
    box(b, 49.0, 56.0, QUAY, QUAY + 2.4, 53.4, 55.6, OAK[3])
    box(b, 48.8, 56.2, QUAY + 2.4, QUAY + 2.65, 53.2, 55.8, OAK[0])
    ghost(b, 49.0, 56.0, QUAY + 2.65, QUAY + 4.9, 53.4, 55.6)
    for k in range(5):
        x = 50.0 + k * 1.2
        b.cyl([x, QUAY + 3.65, 54.5], [0.36, 2.0, 0.36], OAK[k % 4], collide=False)
        b.cyl([x, QUAY + 4.65, 54.5], [0.9, 0.4, 0.9], ("#c8443a", "#3862a0")[k % 2], collide=False)
    bench(b, 71.0, 55.0, QUAY, "x", 6.0)
    barrel(b, 74.4, 58.4, QUAY, "#7e5a3c")


def _parrot(b: ArenaArea, x: float, y: float, z: float, yaw: float, k: int) -> None:
    """A customer: a parrot in blocks, one eye, one wig."""
    r = Rel(b, x, y, z, yaw)
    body, wing, wig = (("#368660", "#fad066", "#f4e8c6"), ("#c8443a", "#3862a0", "#eead44"), ("#3862a0", "#fad066", "#d8542e"))[k % 3]
    r.box((0.0, 0.75, 0.0), (0.8, 1.2, 0.8), body)
    r.box((0.0, 1.55, 0.08), (0.72, 0.64, 0.72), body)
    r.box((0.0, 1.5, 0.56), (0.3, 0.34, 0.36), "#332523")
    for e in (-1.0, 1.0):
        r.box((e * 0.46, 0.75, -0.06), (0.16, 1.0, 0.66), wing)
    r.box((0.2, 1.62, 0.45), (0.2, 0.2, 0.04), "#fff8e0")
    r.box((-0.2, 1.62, 0.46), (0.3, 0.28, 0.05), BLACK)
    r.box((0.0, 0.1, -0.5), (0.4, 0.9, 0.16), wing, r=(0.5, 0.0, 0.0))
    r.box((0.0, 1.98, 0.0), (0.94, 0.34, 0.92), wig)
    for e in (-1.0, 1.0):
        r.box((e * 0.46, 1.62, -0.12), (0.2, 0.8, 0.6), wig)


def _bottle(b: ArenaArea, x: float, y: float, z: float, s: float, paint: str) -> None:
    """A ship in a bottle, on its stand."""
    for e in (-1.0, 1.0):
        b.box([x + e * 0.9 * s, y - 0.75 * s, z], [0.25 * s, 0.6 * s, 1.1 * s], BEAM, collide=False)
    b.cyl([x, y, z], [1.7 * s, 3.4 * s, 1.7 * s], "#bfe6d8", material="glass", alpha=0.32, collide=False, r=[0.0, 0.0, math.pi / 2.0])
    b.cyl([x + 2.2 * s, y, z], [0.6 * s, 1.2 * s, 0.6 * s], "#bfe6d8", material="glass", alpha=0.45, collide=False, r=[0.0, 0.0, math.pi / 2.0])
    b.cyl([x + 2.9 * s, y, z], [0.5 * s, 0.4 * s, 0.5 * s], "#a8784a", collide=False, r=[0.0, 0.0, math.pi / 2.0])
    b.box([x, y - 0.42 * s, z], [2.6 * s, 0.16 * s, 1.1 * s], "#2f86a8", collide=False)
    b.box([x, y - 0.24 * s, z], [1.5 * s, 0.3 * s, 0.42 * s], PAINT[paint][1], collide=False)
    for dx in (-0.4, 0.1, 0.55):
        b.box([x + dx * s, y + 0.2 * s, z], [0.06 * s, 0.8 * s, 0.06 * s], BEAM, collide=False)
        b.box([x + dx * s, y + 0.26 * s, z + 0.05 * s], [0.34 * s, 0.5 * s, 0.05 * s], CANVAS[0], collide=False)


def _tiny_town(b: ArenaArea, x: float, y: float, z: float) -> None:
    """The smallest bottle in the shop, and what is in it, under a reading
    glass: Hulltown, to scale, its lamps lit."""
    b.cyl([x, y + 0.72, z], [1.3, 2.4, 1.3], "#cfeee2", material="glass", alpha=0.28, collide=False, r=[0.0, 0.0, math.pi / 2.0])
    b.cyl([x + 1.45, y + 0.72, z], [0.46, 0.6, 0.46], "#cfeee2", material="glass", alpha=0.4, collide=False, r=[0.0, 0.0, math.pi / 2.0])
    b.cyl([x + 1.85, y + 0.72, z], [0.4, 0.3, 0.4], "#a8784a", collide=False, r=[0.0, 0.0, math.pi / 2.0])
    b.box([x, y + 0.42, z], [1.9, 0.10, 0.86], "#2f86a8", collide=False)
    for k, (w, d, h, colour) in enumerate(((1.24, 0.72, 0.12, "#8f7d6c"), (0.94, 0.56, 0.12, "#3862a0"), (0.64, 0.40, 0.12, "#c8443a"),
                                           (0.32, 0.22, 0.24, "#a03a32"))):
        b.box([x, y + 0.53 + k * 0.12 + (0.06 if k == 3 else 0.0), z], [w, h, d], colour, collide=False)
    b.box([x, y + 0.96, z + 0.12], [0.16, 0.14, 0.03], "#ffdb52", material="neon", collide=False)
    for dx in (-0.4, -0.2, 0.2, 0.4):
        b.box([x + dx, y + 0.66, z + 0.29], [0.05, 0.05, 0.03], GLOW, material="neon", collide=False)
        b.box([x + dx, y + 0.95, z], [0.02, 0.5, 0.02], BEAM, collide=False)
    b.add("torus", [x - 0.1, y + 1.0, z + 1.05], [1.5, 1.2, 1.5], BRASS, r=[math.pi / 2.0 - 0.3, 0.0, 0.0], collide=False, material="metal")
    b.cyl([x - 0.1, y + 1.0, z + 1.05], [1.3, 0.06, 1.3], "#dff4ff", r=[math.pi / 2.0 - 0.3, 0.0, 0.0], collide=False, material="glass",
          alpha=0.18)
    b.box([x - 0.1, y + 0.16, z + 1.1], [0.14, 0.6, 0.14], BRASS, collide=False, material="metal")
    light(x, y + 1.0, z + 1.4, 9.0, 1.1)


# ================================================================ the Rope Market
def _market(isle: Isle) -> None:
    """The Rope Market: two decks high round an open well, the great hawsers
    going up through it to the poop, stalls under halves of boats, the hatch
    down to the Bilges in the middle; the sail loft for its gallery."""
    b = isle.b
    holes = [WELL, HATCH, mirror(HATCH)]
    planks(b, MARKET, L2, "z", OAK, holes=holes, seed=3)
    planks(b, (-9.0, 9.0, 34.0, 36.0), L2, "x", OAK)
    ceiling(b, MARKET, 21.0, "x", holes=[ATRIUM])
    ceiling(b, LOFT, 31.0, "x", holes=[DROP, STAIR_3, mirror(STAIR_3)], tones=("#9a7450", "#8f6a48", "#a57e58"))
    INDOOR.append(((-37.0, 37.0, -28.0, 34.0), L2 - 0.2, 21.4, (0.62, 0.56, 0.54)))
    INDOOR.append((LOFT, 21.4, 31.0, (0.64, 0.60, 0.60)))
    for X in (1.0, -1.0):
        inn = "x-" if X > 0 else "x+"
        # the walls of the hall and of the loft over it
        for a, c in ((-28.0, -6.2), (6.2, 34.0)):
            lining(b, inn, X * 37.0, a, c, L2, 21.0, seed=1)
        lining(b, "z+", -28.0, *span(X, 0.0, 10.0), L2, 21.0, seed=2)
        lining(b, "z+", -28.0, *span(X, 17.4, 37.0), L2, 21.0, seed=2)
        lining(b, "z-", 34.0, *span(X, 9.0, 37.0), L2, 21.0, seed=3)
        for a, c in ((-38.4, -4.2), (4.2, 18.4)):
            lining(b, inn, X * 36.4, a, c, L3, 31.0, seed=4)
        lining(b, "z+", -38.4, *span(X, 3.6, 36.4), L3, 31.0, seed=5)
        lining(b, "z-", 18.4, *span(X, 17.0, 36.4), L3, 31.0, seed=6)
        # the gate from Keel Alley
        r = side_of(GATE_E, X)
        planks(b, r, L2, "x", OAK, seed=4)
        for f, at in (("z+", GATE_E[2]), ("z-", GATE_E[3])):
            lining(b, f, at, r[0], r[1], L2, 20.6, seed=7)
        lantern(b, X * 47.0, 20.5, 0.0, 1.6, 0, r=18.0, spread=12.0)
        INDOOR.append((r, L2 - 0.2, 21.0, (0.62, 0.56, 0.54)))
        r = side_of(PASS_N, X)
        planks(b, r, L2, "z", OAK, seed=2)
        for f, at in (("x+", r[0]), ("x-", r[1])):
            lining(b, f, at, r[2], r[3], L2, 20.4, seed=8)
        lantern(b, (r[0] + r[1]) / 2.0, 20.3, -35.0, 1.4, 0, r=16.0, spread=10.0)
        INDOOR.append((r, L2 - 0.2, 21.0, (0.62, 0.56, 0.54)))
        # the hatches to the bilges
        h = side_of(HATCH, X)
        rail(b, "z", h[0] - 0.2, h[2], h[3], L2)
        rail(b, "z", h[1] + 0.2, h[2], h[3], L2)
        rail(b, "x", h[3] + 0.2, h[0] - 0.4, h[1] + 0.4, L2)
        stairs(b, "z", h[3], h[2], h[0], h[1], BILGE, L2, WET, open_=True, rise=1.05)
        # the flights up to the loft, along the well
        stairs(b, "z", 10.0, -10.0, *span(X, 11.0, 17.6), L2, L3, OAK, open_=True)
        parapet(b, "z", 10.0, -10.0, X * 10.8, L2, L3, "#35899e", cap=GOLD, every=2, h=2.1)
        # the loft's rail round the well
        rail(b, "z", X * 18.3, -10.0, 18.0, L3, rope="#c8443a")
        rail(b, "x", -10.3, *span(X, 0.0, 10.6), L3, rope="#c8443a")
        # the posts: masts, painted like barber's poles
        for k, (x, z) in enumerate(((19.6, -11.4), (19.6, 4.6), (31.0, -14.0), (31.0, 12.0), (30.6, 25.0), (9.0, -20.0))):
            mast(b, X * x, z, L2, 21.0, d=1.3, colour=("#c8443a", "#35899e", "#eead44")[k % 3], hoops=2.9, band="#f4e8c6", wide=1.3)
        for k, (x, z) in enumerate(((30.0, -20.0), (19.8, -11.8))):
            mast(b, X * x, z, L3, 31.0, d=1.3, colour=("#368660", "#c8443a")[k], hoops=2.9, band="#f4e8c6", wide=1.3)
        # the great hawsers: up out of their coils, through the well, to the beams
        coil(b, X * 14.4, 14.6, L2, 5.4, 6, "#d8b982")
        rod(b, (X * 14.4, L2 + 3.0, 14.6), (X * 13.4, 31.2, 15.2), 0.9, "#d2b684", "cyl")
        rod(b, (X * 15.6, L2 + 3.0, 15.8), (X * 15.2, 31.2, 16.6), 0.7, "#bfa06c", "cyl")
        # the lamps: a ring of them round the well, more over the stalls
        for x, z, y, drop in ((18.0, -4.0, 30.3, 3.0), (18.0, 13.0, 30.3, 4.0), (8.0, -10.4, 30.3, 5.0)):
            lantern(b, X * x, y, z, drop, 0, r=22.0, s=1.2, spread=0.0, floor=L2)
        for x, z in ((28.0, -20.0), (28.0, -3.0), (32.0, 18.0), (24.0, 27.0), (5.0, -21.0)):
            lantern(b, X * x, 20.15, z, 1.8, 2 if x == 24.0 else 0, r=18.0, spread=12.0)
        for x, z in ((28.0, -32.0), (12.0, -30.0), (29.0, 14.0), (27.0, -12.0)):
            lantern(b, X * x, 30.15, z, 1.6, 0, r=19.0, spread=11.0)
        # the stalls
        for k, (x, z, f, paint) in enumerate(((33.2, -21.0, inn, "oxblood"), (33.2, 25.0, inn, "teal"), (20.0, -25.0, "z+", "ochre"),
                                              (18.0, 31.0, "z-", "bottle"))):
            _stall(b, X * x, z, L2, f, paint, k + (4 if X < 0 else 0))
    # over the well, between the hawsers: the board of the day's prices
    panel(b, "z+", -28.0, 0.0, L2 + 5.4, 8.6, 5.0, 0.5, 0.74, GOLD, collide=False)
    panel(b, "z+", -28.0, 0.0, L2 + 5.4, 8.0, 4.4, 0.6, 0.80, "#26343e", decal="hulltown_prices", collide=False)
    # the well's coaming, open north and south
    for a, c, d0, d1 in ((WELL[0] - 0.7, WELL[0], WELL[2], WELL[3]), (WELL[1], WELL[1] + 0.7, WELL[2], WELL[3])):
        box(b, a, c, L2, L2 + 1.4, d0, d1, "#a03a32")
        box(b, a - 0.12, c + 0.12, L2 + 1.4, L2 + 1.6, d0, d1, GOLD, collide=False)
    # ---- the sail loft: the great sail on the floor, bolts of canvas, benches
    b.box([0.0, L3 + 0.10, -24.0], [26.0, 0.08, 13.0], CANVAS[2], decal="hulltown_sail", collide=False)["dw"] = 1
    for X in (1.0, -1.0):
        for k in range(3):
            b.cyl([X * 33.6, L3 + 0.9 + (k // 2) * 1.5, -34.0 + (k % 2) * 2.0 + (k // 2) * 1.0], [1.7, 7.0, 1.7], CANVAS[k],
                  r=[0.0, 0.0, math.pi / 2.0], collide=False)
        ghost(b, X * 30.0, X * 36.4, L3, L3 + 2.6, -35.0, -31.0)
        bench(b, X * 17.6, -24.0, L3, "z", 9.0, CANVAS[1])
        table(b, X * 33.0, 15.0, L3, 5.0, 3.0)
        b.box([X * 33.0, L3 + 2.75, 15.0], [3.6, 0.2, 2.2], CANVAS[0], collide=False)
        crate(b, X * 21.0, -36.0, L3, 2.6)
        words(b, "x-" if X > 0 else "x+", X * 36.4, -11.6, L3 + 7.2, 0.5, "TO THE MERRY WIDOW" if X < 0 else "TO THE SORRY BRIDE", d=0.8, fit=12.0)


def _stall(b: ArenaArea, x: float, z: float, y: float, face: str, paint: str, k: int) -> None:
    """A market stall under half a boat, its counter toward ``face``."""
    dx, dz = OUT[face]
    ax = "z" if dx else "x"
    w = 7.0
    for s in (-1.0, 1.0):
        for t in (-1.5, 1.5):
            px, pz = (x + dx * t, z + s * w / 2.0) if dx else (x + s * w / 2.0, z + dz * t)
            b.box([px, y + 3.4, pz], [0.35, 6.8, 0.35], BEAM, collide=False)
    dinghy(b, x, y + 6.8, z, ax, 1.0 if k % 2 else -1.0, 9.4, 4.4, 1.6, paint, over=True, solid=True)
    cx, cz = x + dx * 1.0, z + dz * 1.0
    sx, sz = (1.6, w - 0.8) if dx else (w - 0.8, 1.6)
    b.box([cx, y + 1.3, cz], [sx, 2.6, sz], PAINT[paint][0], decal="hulltown_seam2")
    b.box([cx, y + 2.72, cz], [sx + 0.5, 0.24, sz + 0.5], OAK[0])
    ghost(b, cx - sx / 2.0, cx + sx / 2.0, y + 2.84, y + 5.0, cz - sz / 2.0, cz + sz / 2.0)
    goods = ("lamps", "coils", "fruit", "blocks", "fish", "hats", "anchors", "bottles")[k % 8]
    for j in range(5):
        u = (j - 2) * (w - 1.6) / 5.0
        px, pz = (cx, cz + u) if dx else (cx + u, cz)
        yy = y + 2.84
        if goods == "lamps":
            b.box([px, yy + 0.5, pz], [0.6, 0.9, 0.6], (GLOW, "#ff6a5a", BILGE_GREEN)[j % 3], material="neon", collide=False)
            b.box([px, yy + 1.0, pz], [0.8, 0.2, 0.8], IRON, collide=False)
        elif goods == "coils":
            b.cyl([px, yy + 0.35, pz], [1.0, 0.7, 1.0], (ROPE, "#b8965e", "#c8443a")[j % 3], collide=False)
            b.cyl([px, yy + 0.72, pz], [0.4, 0.06, 0.4], "#5a4430", collide=False)
        elif goods == "fruit":
            for q in range(3):
                b.sphere([px + (q - 1) * 0.3, yy + 0.3 + (q == 1) * 0.3, pz + (q % 2) * 0.3], [0.55, 0.55, 0.55],
                         ("#ff9a2e", "#8ac84a", "#e8382e", "#ffdb52", "#a85ac8")[j], collide=False)
        elif goods == "blocks":
            b.box([px, yy + 0.45, pz], [0.7, 0.9, 0.5], OAK[j % 4], collide=False)
            b.cyl([px, yy + 0.5, pz], [0.5, 0.56, 0.5], IRON, collide=False, r=[math.pi / 2.0, 0.0, 0.0])
        elif goods == "fish":
            b.box([px, yy + 0.16, pz], [0.5, 0.3, 1.3] if not dx else [1.3, 0.3, 0.5], ("#9ab8c8", "#e8a08a", "#b8c8a0")[j % 3], collide=False)
            b.box([px + (0.75 if dx else 0.0), yy + 0.16, pz + (0.0 if dx else 0.75)], [0.12, 0.44, 0.5] if dx else [0.5, 0.44, 0.12],
                  "#7a98a8", collide=False)
        elif goods == "hats":
            b.cyl([px, yy + 0.1, pz], [1.1, 0.12, 1.1], ("#2a2521", "#a03a32", "#28487a")[j % 3], collide=False)
            b.cyl([px, yy + 0.4, pz], [0.62, 0.6, 0.62], ("#2a2521", "#a03a32", "#28487a")[j % 3], collide=False)
        elif goods == "anchors":
            _anchor(b, px, yy + 1.7, pz, 0.26, 0.0 if dx else math.pi / 2.0)
        else:
            b.cyl([px, yy + 0.5, pz], [0.5, 1.0, 0.5], ("#4a9a6a", "#8a5a2a", "#5a8ab8")[j % 3], material="glass", alpha=0.8, collide=False)
            b.cyl([px, yy + 1.15, pz], [0.2, 0.4, 0.2], "#a8784a", collide=False)


def _ropewalk(isle: Isle) -> None:
    """The ropewalk: a hundred feet of new rope between the strand jack and
    the top cart, hemp in bales, hackling boards."""
    b = isle.b
    planks(b, ROPEWALK, L2, "x", OAK, seed=2)
    ceiling(b, ROPEWALK, 21.0, "x", seed=1)
    INDOOR.append((ROPEWALK, L2 - 0.2, 21.0, (0.62, 0.56, 0.54)))
    lining(b, "z+", -54.0, -48.0, 48.0, L2, 21.0, seed=2)
    lining(b, "z-", -42.0, -10.0, 10.0, L2, 21.0, seed=3)
    for X in (1.0, -1.0):
        lining(b, "z-", -42.0, *span(X, 17.4, 48.0), L2, 21.0, seed=4)
        r = side_of((48.0, 49.6) + DOOR_R, X)
        planks(b, r, L2, "x", OAK)
        for x in (12.0, 28.0, 42.0):
            lantern(b, X * x, 20.15, -48.0, 1.8, 0, r=19.0, s=1.2, spread=12.0)
        # hemp in bales, a hackling board, spare hawsers
        for x, z in ((24.0, -44.0), (27.6, -44.2), (38.0, -44.0)):
            box(b, X * x - 1.6, X * x + 1.6, L2, L2 + 2.4, z - 1.3, z + 1.3, "#c8a86a")
            box(b, X * x - 1.7, X * x + 1.7, L2 + 0.9, L2 + 1.2, z - 1.4, z + 1.4, "#7a5a3a", collide=False)
        box(b, X * 24.0 - 1.5, X * 24.0 + 1.5, L2 + 2.4, L2 + 4.6, -45.2, -42.9, "#d2b474")
        shelf(b, "z+", -54.0, X * 36.0, L2 + 1.4, 9.0, 5.4, "hulltown_coils", d=0.7, deep=0.5)
        shelf(b, "z+", -54.0, X * 14.0, L2 + 1.4, 9.0, 5.4, "hulltown_coils", d=0.7, deep=0.5)


# ================================================================ the Court's furniture
def _courtroom(isle: Isle) -> None:
    """The judge's chair, the jury box, the prisoner's cage, benches for the
    public, the rules on the wall, a wheel of lanterns overhead."""
    b = isle.b
    y = L4
    # the judge's chair, high enough to be seen from
    box(b, -1.7, 1.7, y + 2.0, y + 4.8, -1.4, 0.3, "#8e2f28")
    box(b, -1.9, 1.9, y + 4.8, y + 5.2, -1.5, 0.3, GOLD)
    box(b, -1.9, 1.9, y + 5.2, y + 10.4, -0.2, 0.3, "#8e2f28")
    box(b, -2.3, 2.3, y + 10.4, y + 10.9, -0.4, 0.35, GOLD)
    for s in (-1.0, 1.0):
        b.sphere([s * 2.0, y + 11.4, 0.0], [1.0, 1.0, 1.0], GOLD, material="metal", collide=False)
        box(b, s * 1.9 - 0.2, s * 1.9 + 0.2, y + 5.2, y + 6.4, -1.4, 0.2, GOLD, collide=False)
    panel(b, "z-", -7.55, 0.0, y + 3.7, 4.9, 2.6, -0.06, 0.12, "#6e1f1c", decal="hulltown_bench", collide=False)
    # the jury box, west; the cage, east; both under the galleries
    for k in range(2):
        box(b, -18.2, -15.6 - k * 1.3, y + k * 1.2, y + (k + 1) * 1.2, -15.6, -9.0, OAK[k * 2 + 1], studs=True)
    box(b, -13.2, -12.7, y, y + 2.4, -15.8, -9.0, "#8e2f28")
    box(b, -13.4, -12.5, y + 2.4, y + 2.7, -15.9, -8.9, GOLD)
    words(b, "x+", -12.7, -12.4, y + 1.3, 0.5, "THE JURY", d=0.0)
    cx, cz = 15.0, -12.2
    box(b, cx - 2.2, cx + 2.2, y, y + 0.6, cz - 2.2, cz + 2.2, IRON)
    for k in range(5):
        for s in (-1.0, 1.0):
            u = -2.0 + k * 1.0
            b.box([cx + u, y + 3.6, cz + s * 2.0], [0.2, 6.0, 0.2], IRON, collide=False)
            b.box([cx + s * 2.0, y + 3.6, cz + u], [0.2, 6.0, 0.2], IRON, collide=False)
    box(b, cx - 2.3, cx + 2.3, y + 6.6, y + 7.0, cz - 2.3, cz + 2.3, IRON)
    ghost(b, cx - 2.1, cx + 2.1, y + 0.6, y + 6.6, cz - 2.1, cz + 2.1)
    # benches down the nave
    for X in (1.0, -1.0):
        for z in (-25.4, -21.6, -17.8, -14.0):
            bench(b, X * 7.6, z, y, "x", 6.4, "#8a5a3c")
        panel(b, "x-" if X > 0 else "x+", X * 18.4, -4.6, y + 5.0, 5.0, 6.0, 0.5, 0.74, GOLD, collide=False)
        panel(b, "x-" if X > 0 else "x+", X * 18.4, -4.6, y + 5.0, 4.4, 5.4, 0.6, 0.80, "#efe2c0",
              decal="hulltown_rules" if X > 0 else "hulltown_portrait", collide=False)
        for z in (-26.0, -13.0):
            lantern(b, X * 14.6, 41.1, z, 1.0, 0, r=15.0, spread=9.0)
        # colours taken from everybody who came to arrest them
        for k, z in enumerate((-24.0, -17.6, -11.2)):
            b.box([X * 9.6, 51.0, z], [0.14, 9.0, 4.2], ("#c8443a", "#28487a", "#efe2c0")[(k + (X > 0)) % 3], collide=False)
            b.box([X * 9.6, 55.8, z], [0.3, 0.3, 5.2], GOLD, collide=False)
            b.box([X * 9.6, (55.9 + ROOF - 1.0) / 2.0, z], [0.1, ROOF - 56.9, 0.1], ROPE, collide=False)
            b.box([X * 9.6, 51.4, z], [0.2, 3.0, 2.0], ("#efe2c0", GOLD, "#c8443a")[(k + (X > 0)) % 3], collide=False)
    # the wheel of lanterns
    b.cyl([0.0, (50.6 + ROOF - 1.0) / 2.0, -16.0], [0.24, ROOF - 51.6, 0.24], IRON, material="metal", collide=False)
    b.add("torus", [0.0, 50.6, -16.0], [9.0, 5.0, 9.0], "#8a5a3c", collide=False)
    for k in range(4):
        b.box([0.0, 50.7, -16.0], [8.2, 0.34, 0.34], "#8a5a3c", r=[0.0, k * math.pi / 4.0, 0.0], collide=False)
    for k in range(8):
        a = k * math.pi / 4.0
        b.box([math.cos(a) * 4.1, 51.5, -16.0 + math.sin(a) * 4.1], [0.5, 0.9, 0.5], GLOW, material="neon", collide=False)
    light(0.0, 50.0, -16.0, 30.0, 1.5, floor=L4 - 0.5)
    pool(b, 0.0, L4, -18.0, 20.0)


# ======================================================== the tavern and the foundry
def _tavern(isle: Isle) -> None:
    """The Upside-Down Tavern: a careened galleon, and nobody ever moved the
    furniture.  Her floor is her old deckhead, beams and all; the tables,
    the benches and some of the regulars are still on the ceiling."""
    b = isle.b
    r = side_of(CAPSIZED, -1.0)
    x0, x1, z0 = r[0] + 1.7, r[1] - 1.7, r[2] + 1.3
    cx = (r[0] + r[1]) / 2.0
    y = QUAY
    _inside(b, x0, x1, z0, 66.0, y, (0.60, 0.50, 0.46))
    # her deck beams underfoot, and the hooks lanterns used to hang from
    for z in (37.0, 43.0, 56.0, 62.0):
        box(b, x0, x1, y, y + 0.5, z - 0.5, z + 0.5, BEAM)
    # the chandeliers, standing up out of the floor on their chains
    for z in (40.0, 59.0):
        b.cyl([cx, y + 1.6, z], [0.3, 3.2, 0.3], IRON, material="metal")
        b.cyl([cx, y + 0.1, z], [1.4, 0.2, 1.4], IRON, material="metal", collide=False)
        for k in range(3):
            b.box([cx, y + 3.3, z], [5.6, 0.3, 0.3], BRASS, r=[0.0, k * math.pi / 3.0, 0.0], collide=k == 0, material="metal")
        for k in range(6):
            a = k * math.pi / 3.0
            px, pz = cx + math.cos(a) * 2.7, z + math.sin(a) * 2.7
            b.box([px, y + 3.9, pz], [0.36, 0.9, 0.36], "#f6ecd0", collide=False)
            b.box([px, y + 4.5, pz], [0.3, 0.42, 0.3], GLOW, material="neon", collide=False)
        ghost(b, cx - 2.8, cx + 2.8, y + 3.1, y + 4.9, z - 2.6, z + 2.6)
        light(cx, y + 4.6, z, 24.0, 1.5)
        pool(b, cx, y, z, 15.0)
    # the bar, the right way up (they tried it the other way)
    bx = x0 + 3.6
    box(b, bx - 0.8, bx + 0.8, y, y + 3.0, 47.0, 60.0, "#8a4a34")
    box(b, bx - 1.1, bx + 1.1, y + 3.0, y + 3.3, 46.7, 60.3, OAK[0])
    for k in range(4):
        z = 48.6 + k * 3.4
        b.cyl([x0 + 1.0, y + 1.9, z], [2.8, 2.2, 2.8], ("#9a6a42", "#7e5a3c")[k % 2], r=[0.0, 0.0, math.pi / 2.0], collide=False)
        b.cyl([x0 + 2.3, y + 1.4, z], [0.3, 0.7, 0.3], BRASS, r=[0.0, 0.0, math.pi / 2.0], collide=False)
        b.cyl([bx + 0.3, y + 3.7, z - 0.6], [0.5, 0.8, 0.5], "#d2a050", collide=False)
    ghost(b, x0, x0 + 1.9, y, y + 3.4, 47.0, 60.0)
    shelf(b, "x+", r[0] + 1.6, 53.5, y + 4.4, 12.0, 3.2, "hulltown_jars", d=0.3, deep=0.4)
    # two tables on the floor, for beginners
    for x, z in ((cx + 5.6, 48.4), (cx + 5.6, 58.2)):
        table(b, x, z, y, 4.4, 2.8)
        for s in (-1.0, 1.0):
            bench(b, x, z + s * 2.6, y, "x", 4.2)
        b.cyl([x - 1.0, y + 3.0, z], [0.5, 0.8, 0.5], "#d2a050", collide=False)
        b.cyl([x + 1.1, y + 3.0, z + 0.5], [0.5, 0.8, 0.5], "#8a9aa8", collide=False)
    # ---- the ceiling: everything else, bolted where it always was
    top = y + 15.9
    for x, z in ((cx - 3.0, 38.6), (cx + 3.2, 45.4), (cx - 3.0, 52.6), (cx + 3.2, 60.4)):
        b.box([x, top - 2.45, z], [4.4, 0.3, 2.8], OAK[3], collide=False)
        b.box([x, top - 1.15, z], [3.0, 2.3, 1.5], BEAM, collide=False)
        for s in (-1.0, 1.0):
            b.box([x, top - 1.25, z + s * 2.6], [4.2, 0.3, 1.2], OAK[1], collide=False)
            for t in (-1.6, 1.6):
                b.box([x + t, top - 0.55, z + s * 2.6], [0.4, 1.1, 1.0], BEAM, collide=False)
        b.cyl([x + 1.0, top - 2.95, z], [0.5, 0.7, 0.5], "#d2a050", collide=False)
    b.box([cx, top - 0.08, 49.0], [7.0, 0.12, 5.0], "#8e2f28", collide=False, decal="hulltown_rug")["dw"] = 1
    b.box([cx, top - 1.6, 65.0], [6.4, 3.2, 1.6], "#8a4a34", collide=False)
    b.box([cx, top - 3.3, 65.0], [7.0, 0.3, 2.0], OAK[0], collide=False)
    # a staircase that goes nowhere any more
    for k in range(6):
        b.box([cx - 8.6, y + 9.6 + k * 0.95, 36.0 + k * 1.0], [2.4, 0.3, 1.2], OAK[k % 4], collide=False)
        b.box([cx - 9.6, y + 9.2 + k * 0.95, 36.0 + k * 1.0], [0.3, 1.6, 1.2], BEAM, collide=False)
        b.box([cx - 7.6, y + 9.2 + k * 0.95, 36.0 + k * 1.0], [0.3, 1.6, 1.2], BEAM, collide=False)
    # the bill of fare, the way the cook reads it
    b.box([x1 - 0.2, y + 5.2, 44.0], [5.2, 3.8, 0.2], "#26343e", r=[0.0, -math.pi / 2.0, math.pi], decal="hulltown_menu", collide=False)
    b.box([x1 - 0.08, y + 5.2, 44.0], [5.8, 4.4, 0.16], GOLD, r=[0.0, -math.pi / 2.0, 0.0])
    for z in (36.0, 64.0):
        wall_lamp(b, "x-", x1, z, y + 7.6, reach=1.4, drop=0.4, spread=9.0)


def _inside(b: ArenaArea, x0: float, x1: float, z0: float, z1: float, y: float, tone) -> None:
    """The floor and the frames of a capsized hull from inside."""
    planks(b, (x0, x1, z0, z1), y, "x", OAK, seed=4)
    INDOOR.append(((x0 - 0.4, x1 + 0.4, z0 - 0.4, z1 + 6.0), y - 0.2, y + 17.0, tone))
    cx = (x0 + x1) / 2.0
    n = 6
    for k in range(n + 1):
        z = z0 + 0.7 + (z1 - z0 - 1.4) * k / n
        for s in (-1.0, 1.0):
            e = x1 if s > 0 else x0
            if not (46.2 < z < 54.2 and (e > 0) == (s < 0)):
                box(b, e - s * 0.8, e, y, y + 8.0, z - 0.4, z + 0.4, RIB)
            pts = [(11.2, 8.0), (10.0, 11.2), (7.6, 14.2), (4.0, 16.2), (0.0, 16.9)]
            for (a, ya), (c, yc) in zip(pts, pts[1:]):
                rod(b, (cx + s * a, y + ya, z), (cx + s * c, y + yc, z), 0.8, RIB)
    # her end wall, a hair this side of where she draws in to the bow
    box(b, x0 - 0.2, x1 + 0.2, y, y + 9.6, z1 - 0.05, z1 + 0.8, "#7a5a40")
    lining(b, "z-", z1, x0, x1, y, y + 9.6, seed=3)
    box(b, cx - 8.6, cx + 8.6, y + 9.6, y + 13.0, z1 - 0.05, z1 + 0.8, "#7a5a40", collide=False)
    box(b, cx - 5.6, cx + 5.6, y + 13.0, y + 16.4, z1 - 0.05, z1 + 0.8, "#7a5a40", collide=False)
    for s in (-1.0, 1.0):
        f, at = ("x-", x1) if s > 0 else ("x+", x0)
        door = (at > 0) == (s < 0)
        for a, c in (((z0, 46.4), (54.0, z1)) if door else ((z0, z1),)):
            lining(b, f, at + s * 0.1, a, c, y, y + 8.0, ribs=False, seed=5)


def _foundry(isle: Isle) -> None:
    """The cannon foundry: the furnace in the galleon's bow, the crucible on
    its crane, moulds glowing in the sand, guns cooling on their racks."""
    b = isle.b
    r = side_of(CAPSIZED, 1.0)
    x0, x1, z0 = r[0] + 1.7, r[1] - 1.7, r[2] + 1.3
    cx = (r[0] + r[1]) / 2.0
    y = QUAY
    _inside(b, x0, x1, z0, 66.0, y, (0.58, 0.48, 0.46))
    # the furnace against the end wall
    for k, (w, h) in enumerate(((11.0, 5.0), (8.6, 4.0), (6.0, 4.0))):
        yy = y + (0.0, 5.0, 9.0)[k]
        box(b, cx - w / 2.0, cx + w / 2.0, yy, yy + h, 66.0 - 4.4 + k * 0.7, 66.0, ("#8a4a3a", "#7d4335", "#8a4a3a")[k], decal="hulltown_brick")
    box(b, cx - 2.2, cx + 2.2, y + 0.8, y + 3.8, 61.45, 61.7, "#ff8a2a", material="neon", collide=False)
    box(b, cx - 1.4, cx + 1.4, y + 1.0, y + 3.0, 61.38, 61.5, "#ffe08a", material="neon", collide=False)
    b.cyl([cx, y + 15.0, 64.2], [2.6, 5.0, 2.6], IRON, material="metal", collide=False)
    light(cx, y + 3.0, 58.0, 30.0, 1.9, (1.0, 0.5, 0.2))
    pool(b, cx, y, 57.0, 17.0, 10.0)
    # the casting bed: a sand pit, five moulds, two of them just poured
    box(b, cx - 6.0, cx + 6.0, y, y + 0.9, 42.4, 54.6, "#8a6a4a")
    box(b, cx - 5.6, cx + 5.6, y + 0.6, y + 0.98, 42.8, 54.2, "#4a3c34", studs=True)
    for k in range(4):
        z = 44.2 + k * 2.9
        hot = k in (1, 2)
        box(b, cx - 4.6, cx + 4.6, y + 0.9, y + 1.12, z - 0.9, z + 0.9, "#2a2422", collide=False)
        box(b, cx - 4.2, cx + 4.2, y + 0.95, y + 1.18, z - 0.5, z + 0.5, "#ff9a3a" if hot else "#7a2e1e", material="neon" if hot else "",
            collide=False)
        if hot:
            light(cx, y + 2.0, z, 12.0, 1.0, (1.0, 0.5, 0.2))
    # guns on their racks down the side away from the door
    for k in range(4):
        z = 37.0 + k * 6.4
        box(b, x1 - 3.4, x1 - 0.9, y, y + 0.7, z - 1.6, z + 1.6, BEAM)
        for j in range(2):
            b.cyl([x1 - 2.8 + j * 1.3, y + 1.3, z], [1.1, 4.8, 1.1], "#4a5058", material="metal", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
            b.cyl([x1 - 2.8 + j * 1.3, y + 1.3, z - 2.3], [1.4, 0.4, 1.4], "#4a5058", material="metal", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        ghost(b, x1 - 3.5, x1 - 0.8, y + 0.7, y + 1.9, z - 2.4, z + 2.4)
    # the crane, its post and jib (the crucible swings from it: a rig)
    b.cyl([cx - 8.6, y + 5.6, 57.6], [1.1, 11.2, 1.1], TIMBER)
    rod(b, (cx - 8.6, y + 10.8, 57.6), (cx - 0.4, y + 11.6, 53.0), 0.7, TIMBER)
    rod(b, (cx - 8.6, y + 7.0, 57.6), (cx - 4.4, y + 11.0, 55.2), 0.5, TIMBER)
    # shot in pyramids, the pattern board, tongs, a trough
    for px, pz in ((x0 + 2.4, 36.6), (x0 + 2.4, 61.6)):
        for dx, dz, dy in ((-0.6, -0.6, 0.5), (0.6, -0.6, 0.5), (-0.6, 0.6, 0.5), (0.6, 0.6, 0.5), (0.0, 0.0, 1.35)):
            b.sphere([px + dx, y + dy, pz + dz], [1.15, 1.15, 1.15], "#3a4048", material="metal", collide=False)
        ghost(b, px - 1.1, px + 1.1, y, y + 1.4, pz - 1.1, pz + 1.1)
    panel(b, "x+", x0, 41.6, y + 5.0, 5.4, 4.0, 0.0, 0.2, "#efe2c0", decal="hulltown_gunplan")
    box(b, x0 + 0.6, x0 + 3.0, y, y + 1.8, 55.6, 59.6, OAK[3])
    box(b, x0 + 0.9, x0 + 2.7, y + 1.5, y + 1.86, 55.9, 59.3, "#2f86a8", collide=False)
    for z in (36.0, 47.0, 64.0):
        wall_lamp(b, "x-", x1, z, y + 7.6, reach=1.4, drop=0.4, spread=9.0)


# ================================================================ the rest of the rooms
def _rooms(isle: Isle) -> None:
    b = isle.b
    for X in (1.0, -1.0):
        # ---- the towers on the moles: a hollow all the way up
        r = side_of(MOLE_TOWER, X)
        cx, cz = (r[0] + r[1]) / 2.0, (r[2] + r[3]) / 2.0
        planks(b, (cx - 7.6, cx + 7.6, cz - 7.6, cz + 7.6), QUAY, "x", OAK, seed=1)
        INDOOR.append(((cx - 7.7, cx + 7.7, cz - 7.7, cz + 7.7), QUAY - 0.2, 40.0, (0.60, 0.52, 0.50)))
        for f, at, lo, hi in (("x+", cx - 7.6, cz - 7.6, cz + 7.6), ("x-", cx + 7.6, cz - 7.6, cz + 7.6), ("z-", cz + 7.6, cx - 7.6, cx + 7.6)):
            lining(b, f, at, lo, hi, QUAY, 11.0, seed=2, knees=False)
        for k in range(8):
            a = k * math.pi / 4.0
            b.box([cx + math.cos(a) * 3.0, 14.0 + k * 1.5, cz + math.sin(a) * 3.0], [2.6, 0.3, 1.4], OAK[k % 4], r=[0.0, -a, 0.0], collide=False)
        for x in (cx - 5.6, cx + 5.6):
            lantern(b, x, 10.8, cz - 5.0, 1.0, 0, r=16.0, spread=9.0, s=1.3)
        if X < 0:
            # the shot tower: a tub for the lead to fall into, shot in heaps
            b.cyl([cx, QUAY + 1.2, cz], [5.2, 2.4, 5.2], OAK[3])
            b.cyl([cx, QUAY + 2.42, cz], [4.7, 0.06, 4.7], "#7fd0e0", collide=False)
            for y in (0.5, 1.9):
                b.cyl([cx, QUAY + y, cz], [5.36, 0.3, 5.36], IRON, material="metal", collide=False)
            for px, pz in ((cx - 5.6, cz + 5.0), (cx + 5.6, cz + 5.0)):
                b.box([px, QUAY + 0.5, pz], [2.6, 1.0, 2.6], BEAM)
                b.box([px, QUAY + 1.1, pz], [2.2, 0.4, 2.2], "#5a636c", material="metal", collide=False)
        else:
            # the harbour light: the clock that turns her, barrels of oil
            b.box([cx, QUAY + 2.0, cz], [3.6, 4.0, 3.0], BRASS, material="metal")
            panel(b, "z-", cz - 1.5, cx, QUAY + 2.2, 2.8, 2.8, 0.0, 0.14, "#f6f0dc", decal="hulltown_clock", collide=False)
            for px, pz in ((cx - 5.6, cz + 5.0), (cx + 5.6, cz + 5.0), (cx + 5.6, cz + 2.0)):
                barrel(b, px, pz, QUAY, "#8a4a34", 0.9)
        # ---- the hulk's gun deck: cells down both sides, their doors open
        for s in (-1.0, 1.0):
            cz2 = 102.0 + s * 4.4
            for x in (4.0, 13.0, 27.6, 34.0):
                for k in range(4):
                    b.box([X * x, 3.8, cz2 + s * k * 0.62], [0.24, 8.4, 0.24], IRON, collide=False)
                ghost(b, X * x - 0.2, X * x + 0.2, BILGE, 8.0, cz2 - 0.2 * s, 102.0 + s * 6.8)
            for a, c in ((4.0, 6.4), (10.6, 13.0), (27.6, 34.0)):
                n = max(2, int((c - a) / 0.8))
                for k in range(n):
                    b.box([X * (a + (c - a) * (k + 0.5) / n), 3.8, cz2], [0.24, 8.4, 0.24], IRON, collide=False)
                xa, xb = span(X, a, c)
                ghost(b, xa, xb, BILGE, 8.0, cz2 - 0.2, cz2 + 0.2)
            bench(b, X * 8.6, 102.0 + s * 6.2, BILGE, "x", 4.0)
        for x in (30.0, 8.0):
            lantern(b, X * x, 7.4, 102.0, 1.2, 0, r=17.0, s=1.4, floor=BILGE, spread=12.0)
        INDOOR.append((side_of((0.0, 36.0, 94.0, 110.0), X), BILGE - 0.2, 8.2, (0.60, 0.54, 0.54)))
        # her huts
        _kiosk(b, side_of((25.6, 35.0, 104.4, 109.4), X), HULK_DECK, 5.4, "bottle" if X > 0 else "rose", "z-", "x", X, 5)
        box(b, X * 1.6, X * 6.4, HULK_DECK, HULK_DECK + 6.4, 105.4, 109.4, "#87949e" if X > 0 else "#a07848", decal="hulltown_seam3")
        barrel(b, X * 33.6, 97.2, HULK_DECK)
        crate(b, X * 11.0, 96.4, HULK_DECK, 2.6)
        # ---- the Sisters' holds
        for x, z in ((41.0, 6.6), (56.0, 6.6), (66.0, 6.6), (74.0, -6.0), (47.6, 0.0), (61.0, 0.0)):
            lantern(b, X * x, 30.15, z, 1.5, 0, r=16.0, s=1.25, spread=10.0)
        INDOOR.append((side_of((38.0, 77.0, -9.4, 9.4), X), L3 - 0.2, 31.0, (0.62, 0.56, 0.54)))
        ceiling(b, side_of((38.0, 77.0, -9.4, 9.4), X), 31.0, "x", holes=[side_of((SPLIT, 70.0, -9.4, -3.0), X)], seed=2)
        lining(b, "x-" if X > 0 else "x+", X * 77.0, -9.4, 9.4, L3, 31.0, seed=1)
        # ---- the Upright Citizen's cabin: she stood up, the furniture did not
        cx = X * 72.0
        r = (cx - 6.4, cx + 6.4, -73.4, -61.6)
        planks(b, r, L5, "x", OAK, seed=2)
        INDOOR.append((r, L5 - 0.2, 51.0, (0.62, 0.56, 0.54)))
        for f, at, lo, hi in (("z+", r[2], r[0], r[1]), ("x+", r[0], r[2], r[3]), ("x-", r[1], r[2], r[3])):
            lining(b, f, at, lo, hi, L5, 51.0, seed=3)
        # the bunk on the wall with its blanket, the table on the wall, the stove
        b.box([cx - 3.0, L5 + 4.4, r[2] + 1.3], [3.4, 6.4, 1.2], "#8a6040", collide=False)
        b.box([cx - 3.0, L5 + 3.8, r[2] + 1.96], [3.0, 4.6, 0.2], "#3862a0", collide=False)
        b.box([cx - 3.0, L5 + 6.8, r[2] + 1.96], [2.4, 1.2, 0.3], CANVAS[2], collide=False)
        ghost(b, cx - 4.7, cx - 1.3, L5 + 0.4, L5 + 7.6, r[2], r[2] + 1.9)
        b.box([cx + 3.0, L5 + 5.8, r[2] + 3.3], [3.0, 4.4, 0.3], OAK[3], collide=False)
        b.box([cx + 3.0, L5 + 5.8, r[2] + 1.9], [1.8, 2.6, 2.6], BEAM, collide=False)
        ghost(b, cx + 1.45, cx + 4.55, L5 + 3.5, L5 + 8.1, r[2], r[2] + 3.5)
        b.cyl([cx + 3.6, L5 + 6.6, r[2] + 3.8], [0.6, 0.7, 0.6], "#d2a050", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        lantern(b, cx, 50.8, -66.0, 1.4, 0, r=17.0, s=1.4, spread=11.0)
        window(b, "x-" if X > 0 else "x+", r[1] if X > 0 else r[0], -68.0, L5 + 5.0, 3.0, 2.6, 0.74, lit=0.6, sill=False)
    # ---- west: the Merry Widow's hold is a doss house; hammocks, sea chests
    for k, x in enumerate((-55.0, -60.0, -65.0)):
        rod(b, (x, 29.4, 1.4), (x, 26.9, 3.2), 0.12, ROPE)
        rod(b, (x, 29.4, 9.3), (x, 26.9, 7.4), 0.12, ROPE)
        b.box([x, 26.4, 5.3], [2.0, 0.7, 4.8], ("#c8443a", "#efe2c0", "#35899e")[k], collide=False)
        b.box([x, 26.0, 5.3], [1.3, 0.5, 3.6], ("#a03a32", "#dccba2", "#2f7686")[k], collide=False)
        ghost(b, x - 1.0, x + 1.0, 25.6, 27.0, 2.9, 7.8)
        crate(b, x - 2.4, 8.0, L3, 1.8, "#8a4a34")
    # ---- east: the Sorry Bride's: the wedding breakfast, never touched
    box(b, 54.0, 69.0, L3 + 2.3, L3 + 2.6, 3.6, 7.2, "#f6f0e0")
    for x in (55.4, 61.5, 67.6):
        box(b, x - 0.5, x + 0.5, L3, L3 + 2.3, 4.4, 6.4, BEAM)
    ghost(b, 54.1, 68.9, L3 + 0.1, L3 + 2.2, 3.8, 7.0)
    for k, (w, h) in enumerate(((3.4, 1.0), (2.5, 0.9), (1.7, 0.8), (0.9, 0.7))):
        yy = L3 + 2.6 + (0.0, 1.0, 1.9, 2.7)[k]
        b.box([61.5, yy + h / 2.0, 5.4], [w, h, w], ("#fff6f0", "#f6d0d8")[k % 2], collide=False)
        b.box([61.5, yy + h - 0.08, 5.4], [w + 0.14, 0.16, w + 0.14], "#de8092", collide=False)
    ghost(b, 59.7, 63.3, L3 + 2.62, L3 + 6.4, 3.65, 7.15)
    for k in range(6):
        x = 55.4 + k * 2.45 + (0.6 if k > 2 else 0.0)
        b.cyl([x, L3 + 2.66, 6.6], [0.9, 0.1, 0.9], "#d8e0e4", collide=False)
        b.cyl([x + 0.6, L3 + 3.0, 4.5], [0.3, 0.8, 0.3], "#d2a050", collide=False)
        if k % 2 == 0:
            bench(b, x, 8.6, L3, "x", 1.8, "#de8092")


def _bilge_things(isle: Isle) -> None:
    """What washes about at the bottom of a city: the great pump, casks,
    crab pots, mushrooms, the drains of everything above."""
    b = isle.b
    for X in (1.0, -1.0):
        for x, z, k in ((24.8, -21.6, 0), (24.6, -18.8, 1), (24.6, 24.4, 0), (40.0, 13.6, 1), (43.0, 13.4, 0), (72.0, 14.0, 1), (45.6, -8.0, 0)):
            barrel(b, X * x, z, BILGE, ("#7e5a3c", "#5e6a4a")[k])
        crate(b, X * 69.8, -11.8, BILGE, 2.4)
        crate(b, X * 46.0, 10.4, BILGE, 2.6)
        crate(b, X * 24.8, -5.0, BILGE, 2.2, "#7a6a48")
        coil(b, X * 30.0, -12.6, BILGE, 3.0)
        # mushrooms that light the corners
        for x, z in ((25.6, -9.0), (30.4, 13.0), (57.0, 11.0), (45.0, -5.6), (60.0, -11.2), (10.8, -23.0), (63.0, -25.6)):
            for j in range(3):
                h = 0.7 + 0.5 * ((j * 7 + int(z)) % 3)
                px, pz = X * x + (j - 1) * 0.55 * X, z + (j % 2) * 0.5
                b.cyl([px, BILGE + h / 2.0, pz], [0.22, h, 0.22], "#e8e0c8", collide=False)
                b.cyl([px, BILGE + h + 0.12, pz], [0.9, 0.3, 0.9], BILGE_GREEN, material="neon", collide=False)
            ghost(b, X * x - 1.0, X * x + 1.0, BILGE, BILGE + 2.1, z - 0.4, z + 0.9)
            light(X * x, BILGE + 2.6, z, 9.0, 0.8, GREEN)
        # cells down Ballast Row, for whoever will not pay their round
        for z in (-9.6, -2.6, 4.4, 11.6):
            for k in range(3):
                b.box([X * (56.0 + k * 0.7), 4.6, z], [0.24, 10.4, 0.24], IRON, collide=False)
            ghost(b, X * 55.6, X * 57.9, BILGE, 9.8, z - 0.2, z + 0.2)
        # pipes: everything upstairs comes down here
        for x, z, w in ((26.2, 14.0, 1.4), (43.2, 13.2, 1.1), (76.6, 26.8, 1.3), (10.0, 34.0, 1.0)):
            b.cyl([X * x, 5.2, z], [w, 11.6, w], VERDIGRIS, material="metal")
            b.cyl([X * x, 2.0, z], [w + 0.3, 0.5, w + 0.3], "#3f7a6c", material="metal", collide=False)
    # the great pump, north of the pool: two cylinders and a beam (a rig)
    box(b, -5.6, 5.6, BILGE, BILGE + 1.0, -9.0, -3.6, "#4a5058")
    for s in (-1.0, 1.0):
        b.cyl([s * 3.6, BILGE + 3.0, -6.3], [2.6, 4.0, 2.6], BRASS, material="metal")
        b.cyl([s * 3.6, BILGE + 5.1, -6.3], [3.0, 0.4, 3.0], "#8a6428", material="metal", collide=False)
    box(b, -0.7, 0.7, BILGE + 1.0, BILGE + 7.0, -7.0, -5.6, BEAM)
    b.cyl([5.0, BILGE + 1.6, -2.4], [1.0, 3.4, 1.0], BRASS, material="metal", r=[math.pi / 2.0, 0.0, 0.0], collide=False)


def _strand_things(isle: Isle) -> None:
    b = isle.b
    for X in (1.0, -1.0):
        for x in (26.0, 48.0, 68.0):
            lamp_post(b, X * x, 77.4, QUAY, 9.4, "x", spread=13.0)
        # nets on racks, pots, fish boxes, a boat on trestles
        for x0, x1 in ((31.0, 41.0), (56.0, 64.0)):
            for x in (x0, x1):
                b.box([X * x, QUAY + 2.9, 78.0], [0.4, 5.8, 0.4], BEAM)
            net(b, (X * x0, QUAY + 5.6, 78.0), (X * x1, QUAY + 5.6, 78.0), 4.6)
            box(b, X * x0, X * x1, QUAY + 5.6, QUAY + 5.9, 77.8, 78.2, BEAM)
        for x, z, n in ((71.0, 66.6, 2), (74.2, 66.4, 1), (72.8, 69.4, 1), (46.4, 73.6, 1), (8.0, 77.6, 2)):
            for k in range(n):
                b.box([X * x, QUAY + 0.55 + k * 1.1, z], [2.6, 1.1, 2.0], OAK[(k + int(x)) % 4], decal="planks")
                b.box([X * x, QUAY + 1.12 + k * 1.1, z], [2.2, 0.12, 1.6], ("#9ab8c8", "#c8d8e0")[k % 2], collide=False)
        dinghy(b, X * 55.0, QUAY + 1.2, 74.4, "x", X, 8.0, 3.2, 1.8, "ochre" if X > 0 else "teal", solid=True)
        for x in (52.6, 56.8):
            box(b, X * x - 0.3, X * x + 0.3, QUAY, QUAY + 1.2, 73.0, 75.8, BEAM)
        # the quays: lamps, barrels, guns looking out to sea, a chandler's heap
        for z in (-79.0, -24.0, 24.0, 60.0, 84.0):
            lamp_post(b, X * 108.6, z, QUAY, 9.4, "z", spread=13.0)
        lamp_post(b, X * 80.4, 26.6, QUAY, 9.4, "x+" if X > 0 else "x-", spread=12.0)
        lamp_post(b, X * 80.4, 78.0, QUAY, 9.4, "z", spread=12.0)
        for x, z in ((104.0, -30.0), (106.4, -28.6), (104.8, 26.0), (82.0, -30.0), (101.0, 82.0), (103.4, 83.0), (81.0, -80.0)):
            barrel(b, X * x, z, QUAY, ("#9a6a42", "#7e5a3c", "#35608a")[int(abs(x + z)) % 3])
        for x, z, s in ((107.0, 80.6, 2.8), (106.8, 77.4, 2.4), (103.0, 21.0, 2.6), (92.0, -24.4, 2.8), (95.0, -24.0, 2.2), (100.0, -78.0, 2.8)):
            crate(b, X * x, z, QUAY, s)
        crate(b, X * 92.0, -24.4, QUAY + 2.8, 2.0, "#a07848")
        coil(b, X * 100.6, 24.4, QUAY, 3.2)
        coil(b, X * 84.0, 82.0, QUAY, 3.2)
        _gun(b, X * 108.4, 90.0, QUAY, X * math.pi / 2.0)
        _gun(b, X * 108.4, 115.6, QUAY, X * math.pi / 2.0)


def _puddles(isle: Isle) -> None:
    """It has only just stopped raining."""
    for X in (1.0, -1.0):
        for k, (x, y, z, w, d) in enumerate((
                (92.0, QUAY, -18.6, 9.0, 5.0), (104.4, QUAY, 3.0, 5.0, 8.0), (91.0, QUAY, 22.4, 8.0, 5.0), (99.0, QUAY, 85.0, 9.0, 6.0),
                (86.0, QUAY, 89.0, 6.0, 7.0), (81.2, QUAY, 60.0, 3.6, 8.0), (20.0, QUAY, 76.0, 8.0, 3.8), (46.0, QUAY, 76.0, 7.0, 3.4),
                (63.0, QUAY, 73.4, 9.0, 4.0), (66.4, L2, -37.0, 6.0, 8.0), (64.0, L2, -11.6, 7.0, 4.6), (68.0, L2, 3.4, 9.0, 5.0),
                (65.0, L2, 23.0, 6.0, 9.0), (70.0, L2, 45.4, 8.0, 5.0), (57.0, L2, 53.4, 7.0, 4.4), (8.6, L2, 43.0, 7.0, 3.8),
                (23.0, L2, 54.0, 9.0, 4.4), (38.0, L2, 52.6, 6.0, 5.0), (5.6, L2, 61.6, 7.0, 3.0), (47.6, L3, -22.0, 7.0, 5.0),
                (21.0, L3, 31.0, 9.0, 5.0), (47.0, L3, 22.0, 6.0, 7.0), (36.0, L3, -49.6, 8.0, 4.4), (29.0, L4, -24.0, 6.0, 8.0),
                (31.4, L4, 11.6, 6.0, 5.0), (10.6, L4, 23.6, 7.0, 3.6), (62.0, L4, 4.8, 8.0, 4.0), (46.0, L4, 1.0, 6.0, 5.0),
                (55.0, L2, -66.8, 6.0, 5.0), (36.0, L2, -67.6, 9.0, 4.6), (12.0, L2, -65.0, 8.0, 5.0), (69.6, 1.2, -85.6, 8.0, 3.6),
                (36.0, 0.4, -96.0, 9.0, 4.0))):
            puddle(isle.b, X * x, y, z, w, d, k + (1 if X > 0 else 0))


# ================================================================== what moves
def _life(isle: Isle) -> None:
    """Everything that moves, as data for static/js/worlds/plunder_bay/
    hulltown.js: the lanterns, the people, the animals, the machines, the
    weather."""
    b = isle.b
    at = b.at
    # ---- the lanterns, in bunches, so the far ones cost nothing
    bunch: Dict[Tuple[int, int, int], List[List[float]]] = defaultdict(list)
    for h in HOOKS:
        bunch[(int(h[0] // 48), int(h[1] // 30), int(h[2] // 48))].append(h)
    for hooks in bunch.values():
        n = float(len(hooks))
        c = [sum(h[i] for h in hooks) / n for i in range(3)]
        b.rig("hulltown_lanterns", c[0], c[1], c[2], r=round(max(math.dist(h[:3], c) for h in hooks) + 6.0, 1),
              hooks=[at(h[0], h[1], h[2]) + [round(h[3], 2), h[4]] for h in hooks])
    b.rig("hulltown_sky", 0.0, 60.0, 0.0, dir=SKY["sun"])
    # ---- the forty figureheads of the square, as they are carved
    b.rig("hulltown_figures", 0.0, L2 + 5.0, 53.0, r=66.0, statues=[at(*s[:3]) + s[3:] for s in STATUES], lean=0.2,
          carved=[[[list(p), list(size), which, list(turn)] for p, size, which, turn in CARVED[k]] for k in KINDS],
          dyes=[[list(d) for d in DYES[k]] for k in KINDS], eyes=[list(EYES[k]) for k in KINDS], watcher=17)
    b.rig("hulltown_weather", 0.0, 0.0, 0.0)
    b.rig("hulltown_salvage", 0.0, 62.0, -34.0, reach=46.0, rise=15.0, swing=0.78, drop=25.0)
    cloths = []
    for X in (1.0, -1.0):
        cloths += [(X * 27.0, 20.9, -7.4, 0.0, 3.3, 0), (X * 27.0, 20.9, 7.6, 0.0, 3.3, 1), (X * 27.0, 20.9, 20.6, 0.0, 3.3, 2), (X * 27.0, 20.9, -15.0, 0.0, 3.3, 3),
                   (X * 12.6, 20.9, -16.4, 0.0, 3.3, 4), (X * 11.4, 20.9, 26.6, 0.0, 3.3, 5), (X * 24.6, 30.9, -24.0, X * math.pi / 2.0, 3.3, 2),
                   (X * 24.6, 30.9, -31.6, X * math.pi / 2.0, 3.3, 0), (X * 31.0, 30.9, -8.0, 0.0, 3.3, 1)]
    cloths += [(0.0, 20.9, -17.6, 0.0, 3.3, 0), (0.0, 20.9, 29.6, 0.0, 3.3, 3)]
    b.rig("hulltown_cloths", 0.0, 22.0, 0.0, r=50.0, at=[at(x, y, z) + [round(yaw, 3), h, c] for x, y, z, yaw, h, c in cloths])
    # ---- the water: the lamps lying in it, its light on the beams, the drips
    gleams = [(X * x, z) for X in (1.0, -1.0) for x, z in ((14.0, 81.6), (26.0, 81.6), (48.0, 81.6), (68.0, 81.6), (76.0, 96.0), (76.0, 112.0),
                                                           (9.0, 92.0), (28.0, 92.4), (28.0, 111.8), (9.0, 111.8), (114.0, -24.0), (114.0, 24.0),
                                                           (114.0, 60.0), (114.0, 84.0), (114.0, -79.0))]
    b.rig("hulltown_gleams", 0.0, 0.0, 60.0, r=170.0, lamps=[[at(x, 0.0, z)[0], at(x, 0.0, z)[2], "#ffb860"] for x, z in gleams])
    spots = [(-6.0, 10.84, 6.0, 9.0), (7.0, 10.84, 17.0, 9.0), (0.0, 10.84, 40.0, 8.0), (0.0, 10.84, 53.0, 8.0)]
    for X in (1.0, -1.0):
        spots += [(X * 36.0, 10.84, -20.0, 8.0), (X * 50.0, 10.84, -20.0, 8.0), (X * 40.0, 10.84, 24.0, 8.0), (X * 56.0, 10.84, 24.0, 8.0),
                  (X * 6.0, 10.84, -34.0, 7.0), (X * 6.0, 10.84, -52.0, 7.0)]
    b.rig("hulltown_caustics", 0.0, 6.0, 0.0, r=90.0, at=[at(x, y, z) + [s] for x, y, z, s in spots])
    drops = []
    for X in (1.0, -1.0):
        drops += [(X * 59.6, 20.6, -40.0 + k * 9.4, L2) for k in range(3)] + [(X * 59.7, 20.4, 16.0 + k * 8.0, L2) for k in range(3)]
        drops += [(X * (60.0 + k * 6.0), 19.0, 7.4 - (k % 2) * 14.0, L2) for k in range(3)]
        drops += [(X * (12.0 + k * 9.0), 30.9, 26.9, L3) for k in range(3)] + [(X * 18.0, 40.9, 6.9 - k * 2.2, L4) for k in range(2)]
        drops += [(X * (22.0 + k * 13.0), 41.4, -11.0, L4 if k < 1 else L3) for k in range(3)] + [(X * 40.0, 10.7, -13.0, BILGE), (X * 17.0, 10.7, -12.0, BILGE)]
        drops += [(X * 84.0, 19.6, 4.0, 9.0), (X * 87.0, 19.6, -5.0, 7.0), (X * 78.0, 0.9, -51.0, DOCKF)]
    b.rig("hulltown_drips", 0.0, 20.0, 0.0, r=100.0, at=[at(x, y, z) + [f + 0.02] for x, y, z, f in drops])
    b.rig("hulltown_motes", 0.0, 31.0, 12.0, h=32.0, r=4.4)
    # ---- strung across: washing over the alleys, pennants from mast to mast
    for X in (1.0, -1.0):
        for k, (p, q) in enumerate((((58.6, 21.0, -34.6), (76.6, 18.4, -36.0)), ((58.6, 21.4, -18.0), (76.6, 18.4, -20.4)),
                                    ((58.6, 20.6, 28.0), (71.4, 22.6, 28.0)), ((44.0, 28.0, -51.0), (24.0, 30.0, -50.0)),
                                    ((46.0, 25.6, -46.4), (30.0, 26.4, -46.6)), ((52.0, 28.0, -29.0), (44.0, 30.0, -17.4)),
                                    ((38.6, 29.0, -26.0), (56.0, 26.0, -34.0)))):
            b.rig("hulltown_washing", X * p[0], p[1], p[2], q=[X * q[0], q[1], q[2]], seed=k + (3 if X > 0 else 0))
        b.rig("pb_bunting", X * 29.0, 60.0, -16.6, q=[X * 72.0, 56.0, 0.0], sag=4.0, size=1.3)
        b.rig("pb_bunting", X * 42.0, 46.0, 27.0, q=[X * 14.0, 58.0, 4.0], sag=3.0, size=1.2)
        b.rig("pb_bunting", X * 42.0, 40.0, 27.0, q=[X * 72.0, 45.0, 6.0], sag=3.0, size=1.2)
    # ---- the flags
    b.cyl([0.0, 77.0, 0.9], [0.5, 15.0, 0.5], TIMBER, collide=False)
    b.sphere([0.0, 84.8, 0.9], [1.0, 1.0, 1.0], GOLD, material="metal", collide=False)
    b.rig("hulltown_ensign", 0.0, 84.0, 0.9, yaw=0.15, w=15.0, h=8.4, n=10)
    for k, (x, y, z, colour, w) in enumerate(((0.0, 104.0, -34.0, "#a03a32", 9.0), (29.0, 78.0, -16.6, "#28487a", 6.0), (-29.0, 78.0, -16.6, "#a03a32", 6.0),
                                              (72.0, 84.0, 0.0, "#28487a", 8.0), (-72.0, 84.0, 0.0, "#a03a32", 8.0), (42.0, 66.0, 26.0, "#eead44", 5.0),
                                              (-42.0, 66.0, 26.0, "#368660", 5.0))):
        b.rig("hulltown_ensign", x, y, z, yaw=0.15 + 0.05 * k, w=w, h=w * 0.5, n=6, seed=k * 2, colour=colour, plain=1)
    # ---- the hanging signs, on their irons
    signs = []
    for X, faces in ((1.0, ("will", "rope", "eye", "gun")), (-1.0, ("ink", "rope", "wig", "beer"))):
        for (z, kind) in zip((-24.0, -7.6, 27.4), faces[:3]):
            b.box([X * 60.6, L2 + 10.2, z], [4.6, 0.2, 0.2], IRON, material="metal", collide=False)
            signs.append(at(X * 61.6, L2 + 10.1, z) + [0.0, "hulltown_sign_" + kind])
        b.box([X * 97.0 - 6.4 * X, 13.4, 28.0], [0.2, 0.2, 4.0], IRON, material="metal", collide=False)
        signs.append(at(X * 97.0 - 6.4 * X, 13.3, 27.4) + [math.pi / 2.0, "hulltown_sign_" + faces[3]])
        b.box([X * 56.0, QUAY + 9.4, 66.0], [0.2, 0.2, 4.4], IRON, material="metal", collide=False)
        signs.append(at(X * 56.0, QUAY + 9.3, 67.0) + [math.pi / 2.0, "hulltown_sign_leg" if X > 0 else "hulltown_sign_bottle"])
    b.rig("hulltown_signs", 0.0, 20.0, 20.0, r=120.0, at=signs)
    # ---- the people: (x, y, z, yaw, what they are about, seed)
    half = math.pi / 2.0
    tavern, foundry, market, court, deck_, strand, hulk = [], [], [], [], [], [], []
    cx = -97.0
    top = QUAY + 15.9
    for k, (x, z, yaw, act) in enumerate((
            (-107.0, 52.0, half, "tend"), (-91.4, 45.6, 0.0, "seat"), (-91.4, 50.9, math.pi, "seat"), (-90.6, 60.8, math.pi, "seat"),
            (-102.4, 50.0, -half, "drink"), (-102.4, 56.4, -half, "talk"), (-100.0, 41.0, 0.6, "cheer"))):
        tavern.append(at(x, QUAY, z) + [round(yaw, 3), act, k + 1])
    for k, (x, z, s) in enumerate(((cx - 3.0, 38.6, 1.0), (cx - 3.0, 38.6, -1.0), (cx + 3.2, 45.4, 1.0), (cx - 3.0, 52.6, -1.0), (cx - 3.0, 52.6, 1.0),
                                   (cx + 3.2, 60.4, -1.0))):
        tavern.append(at(x + 0.4, top, z + s * 2.75) + [0.0 if s < 0 else round(math.pi, 3), "^seat" if k % 2 else "^sit", k + 11])
    for k, (x, z, yaw, act) in enumerate(((92.0, 58.0, 0.5, "smith"), (90.0, 45.0, half, "tend"), (103.4, 58.6, -0.6, "talk"), (103.6, 47.6, -half, "tend"))):
        foundry.append(at(x, QUAY, z) + [round(yaw, 3), act, k + 20])
    for X in (1.0, -1.0):
        inn = -X * half
        for k, (x, z, yaw, act) in enumerate(((35.2, -21.0, inn, "sell"), (35.2, 25.0, inn, "sell"), (20.0, -26.8, 0.0, "sell"), (18.0, 32.8, math.pi, "sell"),
                                              (29.6, -19.4, -inn, "talk"), (24.0, 22.0, 2.4, "idle"), (21.8, -20.4, math.pi, "talk"), (7.4, -23.0, math.pi, "idle"))):
            market.append(at(X * x, L2, z) + [round(yaw, 3), act, k + (30 if X > 0 else 40)])
        for k, (x, z, yaw, act) in enumerate(((11.0, -20.4, X * -1.8, "sew"), (8.0, -28.4, X * -1.0, "sew"), (17.6, -26.0, inn, "sit"), (33.0, 12.6, 0.0, "tend"))):
            market.append(at(X * x, L3 + (0.0 if act != "sew" else 0.12), z) + [round(yaw, 3), act, k + (50 if X > 0 else 56)])
        for k, (x, z, yaw) in enumerate(((5.8, -25.0, 0.0), (9.4, -21.2, 0.0), (6.6, -17.4, 0.0), (8.6, -13.6, 0.0))):
            court.append(at(X * x, L4, z) + [round(yaw, 3), "listen" if k % 2 else "sit", k + (60 if X > 0 else 66)])
        # up on the streets
        for k, (x, y, z, yaw, act) in enumerate(((68.6, L2, 41.6, X * 2.0, "drink"), (75.4, L2, 53.4, -X * 2.0, "drink"), (63.6, L2, 57.6, X * 1.2, "talk"),
                                                 (62.6, L2, -10.2, X * half, "talk"), (65.2, L2, -10.0, -X * half, "talk"), (75.6, L2, 6.6, X * half, "idle"),
                                                 (40.4, L3, 31.0, 0.0, "idle"), (52.0, L3, 30.0, 0.2, "idle"), (24.0, L3, -52.6, 0.4, "tend"),
                                                 (12.0, L4, 24.4, 0.0, "idle"), (74.6, L4, -9.2, X * half, "sleep"), (17.4, L5, 4.4, 0.1, "idle"),
                                                 (77.0, L5, -5.0, X * half, "idle"))):
            deck_.append(at(X * x, y, z) + [round(yaw, 3), act, k + (70 if X > 0 else 84)])
        for k, (x, y, z, yaw, act) in enumerate(((38.0, QUAY + 0.5, 79.6, 0.0, "fish"), (60.6, QUAY + 0.5, 79.6, 0.1, "fish"), (72.6, QUAY, 72.0, -X * 0.8, "talk"),
                                                 (70.2, QUAY, 71.0, X * 2.2, "talk"), (22.0, QUAY, 75.6, 0.0, "idle"), (104.0, QUAY, 18.8, -X * half, "talk"),
                                                 (101.0, QUAY, 17.6, X * half, "talk"), (98.0, QUAY, 88.6, math.pi, "idle"), (56.0, 1.2, -87.0, X * 2.4, "sit"),
                                                 (81.4, 0.4, -96.0, -X * half, "smith"))):
            strand.append(at(X * x, y, z) + [round(yaw, 3), act, k + (100 if X > 0 else 112)])
        for k, (x, y, z, yaw, act) in enumerate(((8.6, BILGE, 107.6, math.pi, "bars"), (10.4, BILGE, 96.4, 0.0, "cower"), (30.6, BILGE, 107.4, math.pi, "bars"),
                                                 (31.0, BILGE, 96.6, 0.0, "bars"), (16.0, HULK_DECK, 107.4, math.pi, "drink"), (29.0, HULK_DECK, 102.2, X * half, "sleep"))):
            hulk.append(at(X * x, y, z) + [round(yaw, 3), act, k + (130 if X > 0 else 137)])
    court.append(at(0.0, L4 + 4.0, -0.5) + [round(math.pi, 3), "judge", 3])
    shops = [at(-49.8, L2, -17.6) + [2.9, "smith", 151], at(-51.0, L2, 31.8) + [round(math.pi, 3), "sell", 152], at(46.0, L2, -20.8) + [round(half, 3), "read", 153],
             at(50.4, L2, -36.8) + [0.0, "listen", 154], at(52.8, L2, -36.8) + [0.2, "listen", 155], at(51.6, L2, -15.6) + [round(math.pi, 3), "listen", 156],
             at(51.0, L2, 31.8) + [round(math.pi, 3), "sell", 157], at(-68.0, QUAY, 50.0) + [0.0, "tend", 158], at(-53.0, QUAY, 50.0) + [0.0, "sell", 159],
             at(52.6, QUAY, 52.4) + [0.0, "sell", 160], at(71.0, QUAY, 54.6) + [0.0, "listen", 161], at(-62.0, L3, 0.0) + [round(-half, 3), "idle", 162]]
    for name, group, r in (("tavern", tavern, 30.0), ("foundry", foundry, 30.0), ("market", market, 60.0), ("court", court, 30.0), ("decks", deck_, 110.0),
                           ("strand", strand, 150.0), ("hulk", hulk, 50.0), ("shops", shops, 100.0)):
        c = [sum(s[i] for s in group) / len(group) for i in range(3)]
        b.rig("hulltown_folk", c[0] - b.ox, c[1], c[2] - b.oz, r=r, at=group, who=name)
    for k, path in enumerate(([(-46.0, L2, 53.4), (-14.0, L2, 53.4), (14.0, L2, 53.4), (46.0, L2, 53.4)], [(64.0, L2, 12.0), (64.0, L2, -20.0), (66.0, L2, -44.0), (60.0, L2, -58.0)],
                              [(-64.0, L2, -50.0), (-66.0, L2, -24.0), (-64.0, L2, 12.0), (-66.0, L2, 34.0)], [(-54.0, L3, 24.0), (-20.0, L3, 31.0), (20.0, L3, 31.0), (54.0, L3, 24.0)],
                              [(12.0, QUAY, 74.6), (40.0, QUAY, 75.4), (74.0, QUAY, 74.6)], [(-12.0, QUAY, 74.6), (-40.0, QUAY, 75.4), (-74.0, QUAY, 74.6)],
                              [(18.0, BILGE, -12.0), (18.0, BILGE, -20.0), (-18.0, BILGE, -20.0), (-18.0, BILGE, -12.0)])):
        c = path[len(path) // 2]
        b.rig("hulltown_stroll", c[0], c[1], c[2], walk_path=[at(*p) for p in path], seed=k + 1)
    # ---- music and dancing in the tavern; a rope dancer over the market
    b.rig("pb_band", cx, QUAY, 63.0, spots=[at(-100.4, QUAY, 63.4) + [round(math.pi, 3), "fiddle"], at(-96.6, QUAY, 64.0) + [round(math.pi, 3), "squeeze"],
                                             at(-93.0, QUAY, 63.4) + [round(math.pi, 3), "drum"]])
    b.rig("pb_notes", cx, QUAY + 7.0, 62.0, n=6)
    b.rig("hulltown_dance", cx, QUAY, 49.0, at=[at(-97.6, QUAY, 47.6) + [0], at(-96.4, QUAY, 54.6) + [0], at(-97.6, top - 0.1, 48.4) + [1]])
    b.rig("hulltown_acrobat", -17.6, L3 + 3.2, 14.6, q=[17.6, L3 + 3.2, 14.6])
    b.rig("hulltown_stowaway", 0.0, L2 + 4.3, 50.0)
    # ---- the animals
    cats = [(-59.4, L2 + 10.3, 12.4, half, 0), (59.6, L2 + 2.8, -35.8, half, 0), (-60.2, L2 + 3.0, -20.2, -half, 1), (0.0, L4 + 11.4, 0.0, math.pi, 1), (-107.0, QUAY + 3.4, 47.6, half, 0),
            (30.0, L3 + 2.6, -34.0, 0.4, 1), (-20.0, L4 + 2.5, 19.6, 0.0, 0), (20.0, L4 + 2.5, 19.6, 0.4, 0), (12.6, L2 + 3.0, 14.6, 1.0, 1), (-26.6, QUAY + 1.7, 73.6, 0.0, 0),
            (46.0, BILGE + 2.6, 10.4, -0.5, 0), (-83.0, QUAY + 0.6, 119.6, 0.0, 0), (75.0, L5 + 2.5, 6.6, 0.0, 0), (55.0, L3 + 2.6, -14.6, half, 0), (-7.0, HULK_DECK + 6.4, 107.0, math.pi, 0),
            (-34.0, L3 + 2.75, 15.0, 0.3, 1), (92.0, QUAY + 4.8, -24.4, 1.2, 0), (-103.0, QUAY + 21.4, 50.0, -half, 0), (61.5, L3 + 6.0, 5.4, math.pi, 1)]
    b.rig("hulltown_cats", 0.0, 20.0, 10.0, r=150.0, at=[at(x, y, z) + [round(yaw, 3), z2] for x, y, z, yaw, z2 in cats])
    b.rig("hulltown_gulls", 0.0, 66.0, 0.0, r=62.0, n=11, seed=2)
    b.rig("hulltown_gulls", 0.0, 24.0, 104.0, r=58.0, n=7, seed=9)
    b.rig("hulltown_seal", 0.0, 0.0, 87.0, w=60.0, d=6.0)
    b.rig("hulltown_rats", 0.0, BILGE, 0.0, walk_path=[at(*p) for p in ((24.6, BILGE, 27.0), (-24.6, BILGE, 27.0), (-24.6, BILGE, -2.0), (-20.0, BILGE, -22.0), (20.0, BILGE, -22.0),
                                                                      (24.4, BILGE, -2.0), (24.6, BILGE, 27.0))])
    b.rig("hulltown_court", 0.0, L4, -12.0, jury=[at(-15.8 - 1.3 * (k % 2), L4 + 1.2 + 1.2 * (k % 2), -14.6 + k * 1.05) + [round(half, 3)] for k in range(6)],
          goat=at(15.0, L4 + 0.6, -12.2) + [round(-half, 3)])
    b.rig("hulltown_gibbet", 0.0, L2 + 12.9, 69.2, h=2.6)
    box(b, -0.2, 0.2, L2 + 12.9, L2 + 13.3, 60.6, 69.6, BEAM, collide=False)
    # ---- the machines
    b.rig("hulltown_ropewalk", -40.0, L2 + 3.0, -49.6, q=[44.0, L2 + 3.0, -49.6])
    b.rig("hulltown_crucible", 97.0, QUAY + 7.0, 57.0, q=[101.0, QUAY + 5.6, 48.6], top=QUAY + 12.0, floor=QUAY + 1.1)
    b.rig("hulltown_shot", -97.0, QUAY + 2.4, 105.0, h=27.0)
    b.rig("hulltown_beam", 97.0, QUAY + 45.6, 105.0)
    b.rig("hulltown_pump", 0.0, BILGE + 7.4, -6.3, q=[5.0, BILGE + 1.6, -0.8])
    b.rig("hulltown_scales", 0.0, 56.0, -10.4, h=ROOF - 57.0)
    for X in (1.0, -1.0):
        b.rig("hulltown_hoist", X * 79.4, QUAY + 0.6, 34.6, yaw=half, h=20.4)
        box(b, X * 77.0, X * 79.7, L2 + 10.6, L2 + 11.1, 34.3, 34.9, BEAM, collide=False)
        box(b, X * 76.6, X * 77.4, L2, L2 + 11.1, 34.2, 35.0, BEAM)
        b.rig("rr_smoke", X * 44.0, L3 + 7.2, -51.0, h=16.0, n=6, size=1.5, colour="#6f7f90", wind=[0.6, 0.3])
        b.rig("rr_smoke", X * 52.0, L3 + 8.2, -30.0, h=18.0, n=6, size=1.6, colour="#6f7f90", wind=[0.6, 0.3])
        b.rig("rr_smoke", X * 42.0, L3 + 8.6, 15.0, h=18.0, n=6, size=1.6, colour="#6f7f90", wind=[0.6, 0.3])
        b.rig("rr_smoke", X * 73.8, L2 + 9.4, -39.9, h=10.0, n=5, size=0.9, colour="#7f8fa0", wind=[0.5, 0.3])
        b.rig("rr_smoke", X * 73.8, L2 + 9.4, -18.1, h=10.0, n=5, size=0.9, colour="#7f8fa0", wind=[0.5, 0.3])
        b.rig("rr_surf", X * 40.0, SEA_TOP + 0.25, -114.6, w=76.0, yaw=math.pi)
    b.rig("rr_smoke", 97.0, QUAY + 20.0, 64.2, h=26.0, n=9, size=2.6, colour="#7a6a66", wind=[0.7, 0.3])
    for k, path in enumerate(([(-66.0, 0.0, 86.0), (-26.0, 0.0, 87.0), (-26.0, 0.0, 90.0), (-66.0, 0.0, 90.0), (-66.0, 0.0, 86.0)],
                              [(30.0, 0.0, 86.0), (66.0, 0.0, 86.0), (66.0, 0.0, 92.0), (30.0, 0.0, 91.0), (30.0, 0.0, 86.0)],
                              [(-60.0, 0.0, 118.0), (60.0, 0.0, 118.0), (60.0, 0.0, 123.0), (-60.0, 0.0, 123.0), (-60.0, 0.0, 118.0)])):
        c = path[1]
        b.rig("hulltown_punts", c[0] * 0.5, 0.0, c[2], walk_path=[at(*p) for p in path], seed=k)
    # the fireworks barge, out past the hulk
    dinghy(b, 0.0, -1.4, 136.0, "x", 1.0, 17.0, 7.0, 2.6, "oxblood", solid=True)
    for x in (-5.0, -2.0, 1.0):
        b.cyl([x, 2.4, 136.0], [1.2, 3.0, 1.2], IRON, material="metal")
    b.rig("hulltown_fireworks", -2.0, 3.9, 136.0, every=9.0, h=56.0)
    b.rig("pb_whale", -150.0, -1.0, 190.0, r=40.0, s=1.3)


# ================================================================= the light
MOON = (0.70, 0.76, 0.94)                        # what the sky gives, out of doors
GILT = (1.02, 0.84, 0.66)                        # ... and what gilding keeps of it


def _lamplight(b: ArenaArea) -> None:
    """Bake the lanterns into the colours of the place.  Every part's colour
    is a little of the blue hour plus whatever lamps are near it, on its own
    storey and on the side they shine on: warm pools round every lantern,
    teal shadow between them."""
    cell = 20.0
    grid: Dict[Tuple[int, int], List[Tuple[float, ...]]] = defaultdict(list)
    for lamp in LAMPS:
        x, _, z, r = lamp[:4]
        for i in range(int((x - r) // cell), int((x + r) // cell) + 1):
            for j in range(int((z - r) // cell), int((z + r) // cell) + 1):
                grid[(i, j)].append(lamp)
    shades: Dict[str, Tuple[float, float, float]] = {}
    for part in b.parts[b.start:]:
        if part.get("m") in ("neon", "glass") or part.get("a", 1.0) < 0.999:
            continue
        colour = part["c"]
        if colour not in shades:
            n = int(colour[1:], 16)
            shades[colour] = ((n >> 16) / 255.0, ((n >> 8) & 255) / 255.0, (n & 255) / 255.0)
        px, py, pz = part["p"][0] - b.ox, part["p"][1], part["p"][2] - b.oz
        sx, sy, sz = part["s"]
        rr = part.get("r")
        if rr:
            q = abs(rr[1] / (math.pi / 2.0))
            if abs(rr[0]) < 1e-3 and abs(rr[2]) < 1e-3 and abs(q - round(q)) < 1e-3:
                if int(round(q)) % 2:
                    sx, sz = sz, sx
            else:
                sx = sy = sz = min(max(sx, sy, sz), 6.0) * 0.6
        key = id(part)
        floor, ceil, wall = key in FLOORS, key in CEILINGS, WALLS.get(key)
        amb = MOON
        for area, y0, y1, tone in INDOOR:
            if area[0] <= px <= area[1] and area[2] <= pz <= area[3] and y0 <= py <= y1:
                amb = tone
                break
        lr, lg, lb = GILT if colour in (GOLD, BRASS) else amb
        hx, hy, hz = sx * 0.28, sy * 0.28, sz * 0.28
        top = py + sy / 2.0
        for lx, ly, lz, r, s, cr, cg, cb, under in grid.get((int(px // cell), int(pz // cell)), ()):
            if top < under - 0.3 or py - sy / 2.0 > ly + 11.0:
                continue
            if floor and ly < top or ceil and ly > py:
                continue
            dx = max(0.0, abs(lx - px) - hx)
            dy = max(0.0, abs(ly - py) - hy)
            dz = max(0.0, abs(lz - pz) - hz)
            d2 = dx * dx + dy * dy + dz * dz
            if d2 >= r * r:
                continue
            f = 1.0 - math.sqrt(d2) / r
            f *= f
            if wall:
                axis, way = wall
                front = (lx - px if axis == 0 else lz - pz) * way
                if front < 0.0:
                    continue
                f *= min(1.0, 0.35 + front / 4.0)
            f *= s * 1.25
            lr += f * cr
            lg += f * cg
            lb += f * cb
        c = shades[colour]
        out = [v * min(k, 1.5) for v, k in zip(c, (lr, lg, lb))]
        # (what is brighter than bright keeps its colour, not just its light)
        most = max(1.0, max(out))
        part["c"] = "#%02x%02x%02x" % tuple(max(0, min(255, int(255.0 * v / most + 0.5))) for v in out)


# ================================================================== treasure
def _treasure(isle: Isle) -> None:
    for X in (1.0, -1.0):
        for x, y, z, name in ((22.0, 0.4, -104.0, "the Ribs"), (88.0, 1.2, -88.0, "the careening beach"),
                              (98.0, DOCKF, -53.0, "the dry dock"), (64.0, L2, 48.0, "the end of the square"),
                              (28.0, L2, 50.0, "Figurehead Square"), (66.0, L2, -38.0, "Keel Alley"),
                              (66.0, BILGE, 19.0, "the south hold"), (97.0, QUAY, 57.0, "the capsized galleon"),
                              (84.0, QUAY, 90.0, "the harbour mole"), (48.0, L3, 28.0, "the balcony"),
                              (30.0, L4, 14.0, "the terrace")):
            isle.dig(X * x, y + 0.06, z, name)
        for x, y, z, kind, name in ((52.0, BILGE, 1.0, "bar", "Ballast Row"), (18.0, BILGE, -18.0, "any", "the Great Bilge"),
                                    (66.0, BILGE, -40.0, "any", "the culvert"), (50.0, L2, -26.0, "bar", "Keel Alley's shops"),
                                    (50.0, L2, 22.0, "bar", "Keel Alley's shops"), (28.0, L2, -20.0, "any", "the Rope Market"),
                                    (30.0, L2, 26.0, "any", "the Rope Market"), (30.0, L2, -48.0, "any", "the ropewalk"),
                                    (62.0, QUAY, 53.0, "any", "the Strand's shops"), (97.0, QUAY, 104.0, "gem", "the mole's tower"),
                                    (30.0, HULK_DECK, 97.0, "any", "the prison hulk"), (30.0, BILGE, 102.0, "gem", "the hulk's cells"),
                                    (47.0, L3, -26.0, "any", "Washing Row"), (30.0, L3, -30.0, "any", "the sail loft"),
                                    (61.0, L3, 0.4, "bar", "the Sister's hold"), (74.0, L4, 6.0, "any", "the Sister's deck"),
                                    (29.0, L4, -36.0, "any", "the poop"), (15.0, L4, -22.0, "bar", "the Court"),
                                    (72.0, L5, -66.4, "gem", "the Upright Citizen's cabin"), (15.0, L5, -20.0, "bar", "the court's gallery"),
                                    (75.0, L5, 4.0, "gem", "the Sister's top"), (70.0, QUAY, 75.0, "any", "the Strand"),
                                    (106.0, QUAY, -78.0, "any", "the north quay")):
            isle.loot(X * x, y + 0.06, z, kind, name)
    isle.loot(0.0, L6 + 0.06, -37.0, "gem", "the crow's nest")
    isle.loot(0.0, HULK_DECK + 0.06, 102.0, "gem", "the prison hulk")


# ================================================================ the rest of it
def _meta(isle: Isle) -> None:
    b = isle.b
    for x, z, name in ((-SHIP_X, 0.0, "the Scarlet Queen"), (SHIP_X, 0.0, "the Blue Marlin"), (0.0, -12.0, "the Court of Pirates"),
                       (0.0, 50.0, "Figurehead Square"), (0.0, 12.0, "the Rope Market"), (-68.0, -20.0, "Keel Alley"),
                       (68.0, -20.0, "Keel Alley"), (-97.0, 52.0, "the Upside-Down Tavern"), (97.0, 52.0, "the cannon foundry"),
                       (-98.0, -53.0, "the dry dock"), (98.0, -53.0, "the dry dock"), (0.0, 102.0, "the prison hulk"),
                       (0.0, -100.0, "the Ribs"), (0.0, 72.0, "the Strand"), (-97.0, 105.0, "the shot tower"),
                       (97.0, 105.0, "the harbour light"), (0.0, -50.0, "the ropewalk")):
        b.landmark(x, z, name)
    b.camera(46.0, 30.0, 122.0, 0.0, 30.0, 0.0)
    b.camera(-126.0, 24.0, 40.0, -30.0, 20.0, -6.0)
    b.camera(17.0, L2 + 7.0, 58.0, -20.0, L2 + 5.0, 34.0)
    b.camera(0.0, L4 + 17.0, -27.0, 0.0, L4 + 8.0, 2.0)
    b.camera(24.0, BILGE + 7.0, -20.0, -6.0, BILGE + 2.0, 14.0)
    b.camera(120.0, 60.0, -96.0, 0.0, 24.0, 0.0)
    dry = []
    for X in (1.0, -1.0):
        dry += [list(side_of((DOCK[0], DOCK[1], DOCK[2], DOCK[3]), X)) + [1.9],
                list(side_of((CULVERT[0], DOCK[0], CULVERT[2], CULVERT[3]), X)) + [1.9],
                list(side_of((CULVERT_N[0], CULVERT_N[1], -49.0, -24.0), X)) + [1.9]]
    b.extra.update({"twist": "blackspot", "water": SEA_TOP, "blackspot_every": [44.0, 58.0], "blackspot_for": 66.0,
                    "warn": 6.0, "accent": "#ffb04a", "twist_line": "the Black Spot", "dry": dry})


def build(b: ArenaArea) -> None:
    isle = Isle(b, random.Random(0x4A11))
    for store in (LAMPS, HOOKS, FLOORS, CEILINGS, WALLS, INDOOR, STATUES):
        store.clear()
    _sea(isle)
    _quays(isle)
    _mass(isle)
    _bilges(isle)
    _tier1(isle)
    _streets1(isle)
    _tier2(isle)
    _tier2_roof(isle)
    _tier3(isle)
    _sisters(isle)
    _uprights(isle)
    _court(isle)
    _great_stern(isle)
    _masts(isle)
    _docks(isle)
    _capsized(isle)
    _moles(isle)
    _hulk(isle)
    _beach(isle)
    _edges(isle)
    _square(isle)
    _alleys(isle)
    _shops(isle)
    _market(isle)
    _ropewalk(isle)
    _courtroom(isle)
    _tavern(isle)
    _foundry(isle)
    _rooms(isle)
    _bilge_things(isle)
    _strand_things(isle)
    _puddles(isle)
    _treasure(isle)
    _life(isle)
    _lamplight(b)
    galleon(isle, "red", 0.0)
    galleon(isle, "blue", 0.0)
    _meta(isle)
