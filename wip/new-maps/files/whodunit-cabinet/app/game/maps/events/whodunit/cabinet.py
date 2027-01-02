"""The Vanishing Cabinet -- the clubhouse of a society of conjurers, London, a
foggy night in 1926: the annual dinner, thirteen at table, and one trick too
many.  The whole house is a trick: a wand for a porch, held up by two white
gloves; a top hat for a roof, the rabbit still in it; a pack of cards for a
stage tower.

Layout (north is -z; the square is to the south, +z)::

    z -110 .. -96   the back alley, the dock ramp up to the scene door
          +======================+
          |   THE STAGE HOUSE    |  the boards (7), the wings, the trap room
          |  (the giant PACK OF  |  under it (-4), the fly galleries (32);
          |   CARDS over it)     |  the TOP OF THE DECK (74) over it all
    z -65 +====( proscenium )====+
     west | THE STALLS, the pit  | east     over them the CIRCLE (18) and the
     pass | (4 down to 1.5)      | passage  CABINET GALLERY (32); under them
    z -30 +====+============+====+==+-----+ the CUPS AND BALLS (-12)
    THE   | LI-|  THE HALL  | AUTO- |WIZ- |
    GARDEN|BRARY OF THE 52  | MATON | ARD'S  THE STAGE DOOR MEWS
    OF    |    |   STEPS    |PARLOUR|TOWER|
    RETIR-+----+            +-------+-----+
    ED    |CARD|------------| DINING|
    TRICKS|ROOM| HAT CHECK  | ROOM  |
    z  44 +====+== PORCH ===+=======+
               THE SQUARE: the cab, the kiosk, the park and its hat
    z 110 ================================ the terraces across the way

The hall's 52 steps are a pack of cards: four flights of thirteen, ace to
king, round an open well, the whole pack flying up it -- spades from the
Hat Hall (-10) to the hall (4), hearts to the first floor (18), diamonds to
the second (32), clubs to the roof (46), where they come out inside the hat.

First floor (18): the Members' Bar over the hat check and its balcony on the
wand, the seance room, the library's gallery, the upside-down parlour, the
flea circus.  Second floor (32): the wand workshop, the wardrobe, the Hat
Terrace, the roof garden over the east wing.  The roof (46): the dove loft
in the hat; up the ribbon round the hat to its brim (74) and the rabbit; and
over a bridge of cards to the top of the deck.  Underneath (-10): the Hat
Hall, the burrows (out to the hat in the park and the mausoleum in the
garden), the Hall of Escapes and its strongroom.

Eight vanishing cabinets stand about the place in four pairs, a suit to each:
walk into one and you walk out of its twin.

The twist is the Great Shuffle: a cymbal, a cloud of cards, and every guest
wears another's face and answers to another's name.
"""
from __future__ import annotations

import math
import random
from typing import Dict, List, Optional, Sequence, Tuple

from ..kit import ArenaArea, carve, letters, plate, rect, slab
from ..prop_panic import furniture as fx
from ..prop_panic.catalogue import B, C, K, R, S, stamp
from ..prop_panic.furniture import TABLE_TOP
from ..prop_panic.rooms import covering, tiled
from .common import Walls, candelabra, ceiling, hang, paint_room, rig, room, stair

HALF = (92.0, 110.0)
SKY = {"top": "#2a3290", "horizon": "#6a5aa8", "sun": [0.42, 0.55, 0.62], "clouds": 0.55, "tint": "#c8b8ff"}
AMBIENT = "#f4e8ff"
GROUND = "#4a4a5a"
FOG = 620.0

Rect = Tuple[float, float, float, float]

# ------------------------------------------------------------------ palette
ROYAL = "#2c3f9e"          # the house front: midnight blue stucco
ROYAL_DARK = "#1f2d78"
NIGHT = "#26337f"          # the hall's walls, under their gold stars
NIGHT_DEEP = "#161c4a"
CRIMSON = "#b81c34"
CRIMSON_DARK = "#84122a"
WINE = "#5e1026"
GOLD = "#e8b83a"
GOLD_DARK = "#b08428"
IVORY = "#f6eed8"
CREAM = "#f0e0bc"
WHITE = "#fbf8f0"
JET = "#1c1a26"            # hat silk
JET_SHEEN = "#2c2a3c"
VIOLET = "#5a2f9a"
VIOLET_DARK = "#3a1c6a"
EMERALD = "#178a52"
EMERALD_DARK = "#0e5c38"
TEAL = "#1c8f94"
ORANGE = "#ee7f2c"
WALNUT = "#6a4028"
WALNUT_DARK = "#472a1a"
OAK = "#a8743e"
STONE = "#b8b2c0"
STONE_DARK = "#8a8494"
BRICK = "#9a4a3a"
SLATE = "#4a5070"
COBBLE = "#5c5a6c"
EARTH = "#6a4630"
IRON = "#2a2a34"
LAMP = "#ffe08a"
LIME = "#d8ffb0"           # limelight
SUITS = ("spade", "heart", "diamond", "club")
SUIT_INK = {"spade": "#241f4a", "heart": "#c81e3a", "diamond": "#e8641e", "club": "#0f6a3c"}
RANKS = ("A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K")

# ----------------------------------------------------------------- levels
T, P = 1.2, 0.6            # an outer wall, a partition
H = T / 2.0
WL, G, F1, F2, RF = -10.0, 4.0, 18.0, 32.0, 46.0     # thirteen steps between each
C0, C1, C2, C3 = G - 0.6, F1 - 0.6, F2 - 0.6, RF - 0.6
CUPS, TRAP, BOARDS = -12.0, -4.0, 7.0
LOFT_TOP, BR = 59.4, 74.0  # the dove loft's ceiling, the hat's brim (and the top of the deck)
DOOR = 9.0

# ------------------------------------------------------------------ the plan
X0, X1, Z1 = -60.0, 60.0, 44.0
IX0, IX1, IZ1 = X0 + T, X1 - T, Z1 - T
XW, XE = -27.3, 27.3       # the hall between the wings
ZF = 25.2                  # the hall's front wall, the hat check south of it
ZB = -30.0                 # the house's back wall, the theatre behind it
ZM = 6.5                   # each wing's two rooms
ZS = -23.1                 # the library's north wall and the strip behind it
HALL = (-27.0, 27.0, -29.4, 24.6)
CZ = -2.4                  # the well's middle (its x is 0)
VOID = (-9.0, 9.0, CZ - 9.0, CZ + 9.0)
RING = (-16.0, 16.0, CZ - 16.0, CZ + 16.0)
SPADES = (-9.0, 4.0, 6.6, 13.6)            # the hall floor's hole over the flight down
CLUBS = (9.0, 16.0, -7.4, 6.6)             # the roof's hole over the flight up
NW = (-16.0, -9.0, -18.4, -11.4)           # the landings in the ring, one a floor
NE = (9.0, 16.0, -18.4, -11.4)
FRONT = (-27.0, 27.0, 25.8, IZ1)
WN = (IX0, -27.6, -22.8, 6.2)              # the wings' rooms
WS = (IX0, -27.6, 6.8, IZ1)
EN = (27.6, IX1, -29.4, 6.2)
ES = (27.6, IX1, 6.8, IZ1)
STRIP = (IX0, -27.6, -29.4, -23.4)
STRIP_DN = (-51.4, -34.0)                  # its flight down: top x, foot x (G to WL)
STRIP_UP = (-51.4, -34.0)                  # and up: foot x, top x (F1 to F2)
LIB_VOID = (-52.0, -34.2, -15.0, -1.0)
LIB_STAIR = (-33.6, -27.6, 1.4, -14.6)     # lane x0, x1; foot z, top z
TOWER = (60.0, 76.0, -26.0, -10.0)         # the wizard's tower, inside its walls
# ---- the theatre
TX = 44.0
XA = 32.0                  # the auditorium's side walls (T thick), the passages outside them
ZP = -65.0                 # the proscenium
ZN = -96.0                 # the back of the stage house
AUD = (-31.4, 31.4, -64.4, -30.6)
PASS_W = (-42.8, -32.6, -64.4, -30.6)
PASS_E = (32.6, 42.8, -64.4, -30.6)
STAGE = (-42.8, 42.8, ZN + T, -65.6)
ARCH = (-26.0, 26.0)
ARCH_TOP = 27.4
DECK_X = 27.6              # the pack of cards: half its width
PIT = (-17.4, 17.4, -64.4, -57.6)
DROP = (-3.0, 3.0, -91.0, -85.0)           # the hole in the top of the deck
HAT_R, HAT_IN = 25.0, 22.6
BRIM_R = 33.0
# ---- outside
PODIUM = (-16.0, 16.0, Z1, 50.4)
PARK = (-58.0, 58.0, 74.0, 100.0)
PARK_HAT = (-42.0, 86.0)
KIOSK = (36.0, 60.0)
MAUS = (-90.0, -72.0, -9.0, 5.2)


# ============================================================ small tools
def _bx(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, colour: str, **kw):
    """A box by its bounds."""
    return b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0], [x1 - x0, y1 - y0, z1 - z0], colour, **kw)


def _gx(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, colour: str, **kw):
    """The same, nothing to bump into."""
    return _bx(b, x0, x1, y0, y1, z0, z1, colour, collide=False, **kw)


def _wall_off(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> None:
    """Solid and not seen: what stands in for a balustrade's gaps, or for
    something drawn at a slant."""
    _bx(b, x0, x1, y0, y1, z0, z1, "#ffffff", alpha=0.0)


def _carpet(b: ArenaArea, area: Rect, y: float, colour: str, edge: str = GOLD, w: float = 0.5,
            studs: bool = True) -> None:
    """A studded carpet with a border, flat on the floor whose top is ``y``."""
    x0, x1, z0, z1 = area
    if edge:
        for r in ((x0, x1, z0, z0 + w), (x0, x1, z1 - w, z1), (x0, x0 + w, z0 + w, z1 - w),
                  (x1 - w, x1, z0 + w, z1 - w)):
            _gx(b, r[0], r[1], y, y + 0.09, r[2], r[3], edge)
        x0, x1, z0, z1 = x0 + w, x1 - w, z0 + w, z1 - w
    _gx(b, x0, x1, y, y + 0.09, z0, z1, colour, studs=studs)


YAW = {"z+": 0.0, "x+": math.pi / 2.0, "z-": math.pi, "x-": -math.pi / 2.0}


def _on(face: str, at: float, u: float, y: float, proud: float) -> List[float]:
    """A point ``proud`` of the wall face that looks ``face`` and stands at
    ``at``, ``u`` along it and ``y`` up."""
    return {"z+": [u, y, at + proud], "z-": [u, y, at - proud], "x+": [at + proud, y, u],
            "x-": [at - proud, y, u]}[face]


def _suit(b: ArenaArea, suit: str, p: Sequence[float], size: float, face: str = "z+", colour: str = "",
          depth: float = 0.3, material: str = "") -> None:
    """A suit's pip standing up, flat on whatever is behind it, looking ``face``."""
    c, yaw = colour or SUIT_INK[suit], YAW[face]
    kw = {"collide": False, "material": material}
    x, y, z = p
    if suit == "heart":
        b.add("heart", [x, y, z], [size, size, depth], c, r=[0.0, yaw, 0.0], **kw)
    elif suit == "diamond":
        b.add("tri", [x, y + size * 0.27, z], [size * 0.78, size * 0.54, depth], c, r=[0.0, yaw, 0.0], **kw)
        b.add("tri", [x, y - size * 0.27, z], [size * 0.78, size * 0.54, depth], c, r=[0.0, yaw, math.pi], **kw)
        if depth > 1.0:
            b.box([x, y, z], [size * 0.3, size * 0.3, size * 0.3], c, collide=False)
    elif suit == "club":
        b.add("shamrock", [x, y, z], [size, size, depth], c, r=[0.0, yaw, 0.0], **kw)
    else:
        b.add("heart", [x, y + size * 0.1, z], [size, size * 0.86, depth], c, r=[0.0, yaw, math.pi], **kw)
        b.add("tri", [x, y - size * 0.32, z], [size * 0.44, size * 0.4, depth * 0.9], c, r=[0.0, yaw, 0.0], **kw)


def _stars(b: ArenaArea, face: str, at: float, u0: float, u1: float, y0: float, y1: float, n: int,
           rng: random.Random, colour: str = GOLD, skip: Sequence[Tuple[float, float, float, float]] = (),
           big: float = 1.5) -> None:
    """Gold stars scattered over a wall face, clear of ``skip`` (u0, u1, y0, y1)."""
    done: List[Tuple[float, float]] = []
    for _ in range(n * 6):
        if len(done) >= n:
            break
        u, y = rng.uniform(u0 + 1.0, u1 - 1.0), rng.uniform(y0 + 1.0, y1 - 1.0)
        if any(a - 1.0 < u < c + 1.0 and lo - 1.0 < y < hi + 1.0 for a, c, lo, hi in skip):
            continue
        if any(math.hypot(u - q[0], y - q[1]) < 3.2 for q in done):
            continue
        done.append((u, y))
        s = rng.choice((0.7, 0.9, 1.1, big))
        b.add("star", _on(face, at, u, y, 0.12), [s, s, 0.14], colour, material="metal", collide=False,
              r=[0.0, YAW[face], rng.uniform(-0.5, 0.5)])


def _wand(b: ArenaArea, x: float, z: float, y0: float, y1: float, w: float = 1.8, tip: float = 0.0) -> None:
    """A conjurer's wand for a column: black, its two ends ivory, a gold ring
    at each join."""
    tip = tip or min(3.0, (y1 - y0) * 0.16)
    b.cyl([x, (y0 + y1) / 2.0, z], [w, y1 - y0 - 2 * tip, w], JET)
    b.cyl([x, y0 + tip / 2.0, z], [w + 0.16, tip, w + 0.16], IVORY)
    b.cyl([x, y1 - tip / 2.0, z], [w + 0.16, tip, w + 0.16], IVORY)
    for y in (y0 + tip, y1 - tip):
        b.cyl([x, y, z], [w + 0.5, 0.4, w + 0.5], GOLD, material="metal", collide=False)


def _hat(b: ArenaArea, x: float, z: float, y: float, r: float, h: float, band: str = CRIMSON,
         upside: bool = False, solid: bool = True) -> None:
    """A top hat stood on its brim (or, ``upside``, on its crown, ready)."""
    t = max(0.25, h * 0.08)
    rim, crown = (y + h - t, y) if upside else (y, y + t)
    b.cyl([x, rim + t / 2.0, z], [r * 3.0, t, r * 2.8], JET_SHEEN, collide=solid)
    b.cyl([x, crown + (h - t) / 2.0, z], [r * 2.0, h - t, r * 2.0], JET, collide=solid)
    by = crown + (h - t) - h * 0.16 if upside else crown + h * 0.16
    b.cyl([x, by, z], [r * 2.0 + 0.12, h * 0.26, r * 2.0 + 0.12], band, collide=False)
    if upside:
        b.cyl([x, y + h + 0.03, z], [r * 1.8, 0.06, r * 1.8], CRIMSON_DARK, collide=False)


def _rail(b: ArenaArea, axis: str, at: float, lo: float, hi: float, y: float, colour: str = IVORY,
          cap: str = GOLD, height: float = 3.2, pitch: float = 2.0) -> None:
    """A balustrade along ``axis``: a gold rail on slim balusters, solid from
    end to end (what is between them is drawn as air)."""
    if hi - lo < 0.3:
        return
    t = 0.5

    def bar(a: float, c: float, y0: float, y1: float, w: float, c_: str, **kw) -> None:
        if axis == "x":
            _bx(b, a, c, y0, y1, at - w / 2.0, at + w / 2.0, c_, **kw)
        else:
            _bx(b, at - w / 2.0, at + w / 2.0, y0, y1, a, c, c_, **kw)
    bar(lo, hi, y, y + 0.3, t, cap)
    bar(lo, hi, y + height - 0.35, y + height, t, cap)
    bar(lo, hi, y + 0.3, y + height - 0.35, 0.3, "#ffffff", alpha=0.0)
    n = max(1, int(round((hi - lo) / pitch)))
    for k in range(n):
        m = lo + (k + 0.5) * (hi - lo) / n
        bar(m - 0.16, m + 0.16, y + 0.3, y + height - 0.35, 0.32, colour, collide=False)


def _rail_gaps(b: ArenaArea, axis: str, at: float, lo: float, hi: float, y: float,
               gaps: Sequence[Tuple[float, float]] = (), **kw) -> None:
    cursor = lo
    for g0, g1 in sorted(gaps):
        _rail(b, axis, at, cursor, g0, y, **kw)
        cursor = g1
    _rail(b, axis, at, cursor, hi, y, **kw)


def _treads(near: float, far: float, y0: float, y1: float, n: int):
    """(near edge, far edge, top) of each of a flight's ``n`` steps."""
    for i in range(n):
        yield (near + (far - near) * i / n, near + (far - near) * (i + 1) / n, y0 + (y1 - y0) * (i + 1) / n)


def _flight(b: ArenaArea, axis: str, near: float, far: float, lo: float, hi: float, y0: float, y1: float,
            n: int, colour: str, suit: str = "", nose: str = GOLD, thick: float = 1.6,
            fill: Optional[float] = None, studs: bool = False) -> None:
    """``n`` steps from (near, y0) up to (far, y1), ``lo``..``hi`` across, open
    underneath (or solid down to ``fill``); its nosings, and with ``suit``
    a card on every riser, ace to king."""
    ahead = 1.0 if far > near else -1.0
    rise = (y1 - y0) / n
    for i, (a, c, top) in enumerate(_treads(near, far, y0, y1, n)):
        m0, m1 = min(a, c), max(a, c)
        bottom = fill if fill is not None else top - thick
        if axis == "x":
            _bx(b, m0, m1, bottom, top, lo, hi, colour, studs=studs)
        else:
            _bx(b, lo, hi, bottom, top, m0, m1, colour, studs=studs)
        e0, e1 = sorted((a - ahead * 0.06, a + ahead * 0.2))
        if nose:
            if axis == "x":
                _gx(b, e0, e1, top - 0.2, top + 0.05, lo, hi, nose, material="metal")
            else:
                _gx(b, lo, hi, top - 0.2, top + 0.05, e0, e1, nose, material="metal")
        if not suit:
            continue
        # the riser's cards: one at each side and the step's own in the middle
        face = {("x", 1.0): "x-", ("x", -1.0): "x+", ("z", 1.0): "z-", ("z", -1.0): "z+"}[(axis, ahead)]
        for u, w in ((lo + 1.3, 0.62), ((lo + hi) / 2.0, 0.62), (hi - 1.3, 0.62)):
            b.box(_on(face, a, u, top - 0.2 - (rise - 0.2) / 2.0, 0.03), [w, rise - 0.24, 0.06], SUIT_INK[suit],
                  collide=False, decal="cab_c_" + RANKS[i], r=[0.0, YAW[face], 0.0])


def _flight_rail(b: ArenaArea, axis: str, at: float, near: float, far: float, y0: float, y1: float, n: int,
                 colour: str = IVORY, cap: str = GOLD, first: int = 0) -> None:
    """A banister up the side of a flight: a baluster to a step, a sloping
    rail on them, and what stops a body a step at a time."""
    rows = [r for i, r in enumerate(_treads(near, far, y0, y1, n)) if i >= first]
    for a, c, top in rows:
        m0, m1 = min(a, c), max(a, c)
        m = (m0 + m1) / 2.0
        if axis == "x":
            _bx(b, m0, m1, top, top + 3.0, at - 0.12, at + 0.12, "#ffffff", alpha=0.0)
            _gx(b, m - 0.15, m + 0.15, top, top + 2.75, at - 0.15, at + 0.15, colour)
        else:
            _bx(b, at - 0.12, at + 0.12, top, top + 3.0, m0, m1, "#ffffff", alpha=0.0)
            _gx(b, at - 0.15, at + 0.15, top, top + 2.75, m - 0.15, m + 0.15, colour)
    # the rail: level with every baluster's head
    (a0, c0, t0), (a1, c1, t1) = rows[0], rows[-1]
    p, q = (a0 + c0) / 2.0, (a1 + c1) / 2.0
    run, up = q - p, t1 - t0
    k = (abs(run) + abs(c0 - a0)) / max(1e-6, abs(run))      # out to the first and last treads' ends
    length = math.hypot(run, up) * k
    y = (t0 + t1) / 2.0 + 2.9
    slope = up / run
    if axis == "x":
        b.box([(p + q) / 2.0, y, at], [length, 0.36, 0.5], cap, collide=False, r=[0.0, 0.0, math.atan(slope)])
    else:
        b.box([at, y, (p + q) / 2.0], [0.5, 0.36, length], cap, collide=False, r=[-math.atan(slope), 0.0, 0.0])
    # a newel at each end
    for a, c, top in (rows[0], rows[-1]):
        m = (a + c) / 2.0
        x, z = (m, at) if axis == "x" else (at, m)
        _gx(b, x - 0.28, x + 0.28, top, top + 3.5, z - 0.28, z + 0.28, cap)
        b.add("sph", [x, top + 3.8, z], [0.8, 0.8, 0.8], cap, collide=False, material="metal")


# ---------------------------------------------------- round things in squares
def _disc(cx: float, cz: float, r: float, inner: float = 0.0, cell: float = 2.0,
          clip: Optional[Rect] = None) -> List[Rect]:
    """A disc (or a ring) laid out in blocks, the way a round tower is built
    of square bricks: rows ``cell`` deep, each as wide as the circle is there."""
    out: List[Rect] = []
    n = int(math.ceil(r / cell))
    for k in range(-n, n):
        za, zb = cz + k * cell, cz + (k + 1) * cell
        zm = abs(za + zb - 2 * cz) / 2.0
        if zm >= r:
            continue
        wo = math.floor(math.sqrt(r * r - zm * zm) / (cell / 2.0) + 0.5) * cell / 2.0
        wi = math.floor(math.sqrt(inner * inner - zm * zm) / (cell / 2.0) + 0.5) * cell / 2.0 if zm < inner else 0.0
        if wo <= 0:
            continue
        spans = [(cx - wo, cx - wi), (cx + wi, cx + wo)] if wi > 0 else [(cx - wo, cx + wo)]
        for xa, xb in spans:
            if clip is not None:
                xa, xb = max(xa, clip[0]), min(xb, clip[1])
                a, c = max(za, clip[2]), min(zb, clip[3])
            else:
                a, c = za, zb
            if xb - xa > 1e-6 and c - a > 1e-6:
                out.append((xa, xb, a, c))
    # rows of one width stand as one block
    merged: List[Rect] = []
    for piece in sorted(out):
        if merged and abs(merged[-1][0] - piece[0]) < 1e-6 and abs(merged[-1][1] - piece[1]) < 1e-6 \
                and abs(merged[-1][3] - piece[2]) < 1e-6:
            merged[-1] = (merged[-1][0], merged[-1][1], merged[-1][2], piece[3])
        else:
            merged.append(piece)
    return merged


def _cut(pieces: Sequence[Rect], holes: Sequence[Rect]) -> List[Rect]:
    out: List[Rect] = []
    for piece in pieces:
        out += carve(piece, list(holes))
    return out


# ------------------------------------------------------------- a room's walls
def _bands(b: ArenaArea, walls: Walls, inner: Rect, y0: float, y1: float,
           rows: Sequence[Tuple[float, float, float, str, str]],
           sides: Sequence[str] = ("x-", "x+", "z-", "z+"),
           extra: Optional[Dict[str, list]] = None, solid: bool = False) -> None:
    """Skirting, dado, picture rail, cornice: strips along a room's walls,
    broken at its doors and windows.  Each row is (bottom, top, how proud,
    colour, material); what a body could brush against is solid."""
    from ..prop_panic.rooms import openings
    holes = walls.holes_for(inner, y0, y1)
    for k, v in (extra or {}).items():
        holes.setdefault(k, []).extend(v)
    x0, x1, z0, z1 = inner
    for ya, yb, proud, colour, mat in rows:
        kw = {"collide": ya < y0 + (99.0 if solid else 6.0), "material": mat}
        e = 0.05 + proud
        for side, axis, face, sgn, lo, hi in (("x-", "z", x0, 1, z0, z1), ("x+", "z", x1, -1, z0, z1),
                                              ("z-", "x", z0, 1, x0 + e, x1 - e), ("z+", "x", z1, -1, x0 + e,
                                                                                   x1 - e)):
            if side not in sides:
                continue
            openings(b, axis, face + sgn * (0.05 + proud / 2.0), proud, lo, hi, ya, yb, colour,
                     [h for h in holes.get(side, ()) if h[2] < yb and h[3] > ya], **kw)


def _panelled(b: ArenaArea, walls: Walls, inner: Rect, floor: float, top: float, dado: str, trim: str = GOLD,
              cornice: str = "", sides: Sequence[str] = ("x-", "x+", "z-", "z+"),
              extra: Optional[Dict[str, list]] = None) -> None:
    """The usual dress of a room here: a skirting, a panelled dado with a
    gilt rail on it, and a cornice."""
    rows = [(floor, floor + 0.7, 0.3, trim if trim != GOLD else GOLD_DARK, ""),
            (floor + 0.7, floor + 3.3, 0.16, dado, ""),
            (floor + 3.3, floor + 3.7, 0.36, trim, "metal" if trim in (GOLD, GOLD_DARK) else "")]
    if cornice:
        rows += [(top - 1.3, top - 0.5, 0.3, cornice, ""), (top - 0.5, top, 0.7, cornice, "")]
    _bands(b, walls, inner, floor, top, rows, sides, extra)


def _picture(b: ArenaArea, face: str, at: float, u: float, y: float, w: float, h: float, decal: str,
             colour: str = "#f2f0ea", frame: str = GOLD) -> None:
    """A framed picture on a wall face looking ``face`` (up out of the way
    of anybody walking by, or thin enough to be)."""
    yaw = YAW[face]
    b.box(_on(face, at, u, y, 0.015), [w + 0.7, h + 0.7, 0.04], frame, collide=False, r=[0.0, yaw, 0.0],
          material="metal")
    b.box(_on(face, at, u, y, 0.05), [w, h, 0.08], colour, collide=False, decal=decal, r=[0.0, yaw, 0.0])


def _card(b: ArenaArea, face: str, at: float, u: float, y: float, h: float, rank: str, suit: str,
          proud: float = 0.05, depth: float = 0.08, pip: bool = True) -> None:
    """A playing card as big as a door, hung on a wall face."""
    w = h * 0.7
    yaw = YAW[face]
    b.box(_on(face, at, u, y, proud), [w, h, depth], SUIT_INK[suit], collide=proud + depth / 2.0 > 0.09,
          decal="cab_c_" + rank,
          r=[0.0, yaw, 0.0])
    if pip:
        across = {"z+": (1.0, 0.0), "z-": (-1.0, 0.0), "x+": (0.0, -1.0), "x-": (0.0, 1.0)}[face]
        for s in (-1.0, 1.0):
            p = _on(face, at, u, y - s * h * 0.36, proud + depth / 2.0 + 0.05)
            p[0] += across[0] * s * w * 0.32
            p[2] += across[1] * s * w * 0.32
            _suit(b, suit, p, h * 0.13, face, depth=0.1)


# ================================================== the vanishing cabinets
LACQUER = {"spade": (VIOLET, VIOLET_DARK, "#b48cff"), "heart": (CRIMSON, CRIMSON_DARK, "#ff8a9a"),
           "diamond": ("#e08a24", "#9a5210", "#ffd27a"), "club": (EMERALD, EMERALD_DARK, "#8affc0")}


def _cabinet(b: ArenaArea, x: float, z: float, y: float, face: str, suit: str, key: str, step: float = 7.0) -> None:
    """A vanishing cabinet, its doors open, ``face`` the way they open: seven
    across, five deep and eleven high, lacquered in its suit; the rules carry
    whoever walks in to its twin, ``step`` in front of it (the ``cabinet``
    marks)."""
    lac, dark, glow = LACQUER[suit]
    q = {"z+": 0, "x+": 1, "z-": 2, "x-": 3}[face]
    parts = [
        B(0, 0.0, 0, 7.6, 0.4, 5.6, GOLD_DARK),
        B(0, 0.4, -2.5, 7.2, 10.2, 0.4, dark), B(-3.4, 0.4, 0.2, 0.4, 10.2, 5.0, lac),
        B(3.4, 0.4, 0.2, 0.4, 10.2, 5.0, lac), B(0, 10.6, 0, 7.8, 0.5, 5.8, GOLD, m="metal"),
        B(0, 11.1, 0, 6.6, 0.9, 4.6, lac), B(0, 12.0, 0, 5.0, 0.4, 3.4, GOLD, m="metal"),
        B(0, 0.42, 0.2, 6.3, 0.06, 4.9, "#0c0a18", ghost=True),
        # the black inside, a hair proud of the boards
        B(0, 0.5, -2.26, 6.3, 10.0, 0.06, "#0c0a18", ghost=True, dec="cab_void"),
        B(-3.16, 0.5, 0.2, 0.06, 10.0, 4.8, "#0c0a18", ghost=True),
        B(3.16, 0.5, 0.2, 0.06, 10.0, 4.8, "#0c0a18", ghost=True),
        B(0, 10.5, 0.2, 6.3, 0.06, 4.8, "#0c0a18", ghost=True),
        # the lights round its mouth
        B(-3.4, 0.6, 2.74, 0.3, 9.8, 0.1, glow, m="neon", ghost=True),
        B(3.4, 0.6, 2.74, 0.3, 9.8, 0.1, glow, m="neon", ghost=True),
        B(0, 10.35, 2.74, 6.5, 0.25, 0.1, glow, m="neon", ghost=True),
    ]
    # the doors, folded right back against its sides
    for s in (-1, 1):
        parts += [B(s * 3.85, 0.5, 1.1, 0.3, 9.8, 3.1, lac), B(s * 4.03, 1.2, 1.1, 0.08, 8.4, 2.4, dark, ghost=True)]
    stamp(b, parts, x, z, y, q)
    c, s = {"z+": (1, 0), "x+": (0, 1), "z-": (-1, 0), "x-": (0, -1)}[face]
    ahead = (s, c)
    _suit(b, suit, [x + ahead[0] * 2.36, y + 11.55, z + ahead[1] * 2.36], 1.3, face, GOLD, 0.16, "metal")
    side = {"z+": ("x-", "x+"), "z-": ("x+", "x-"), "x+": ("z+", "z-"), "x-": ("z-", "z+")}[face]
    for k, sf in enumerate(side):
        sx = (-1.0, 1.0)[k]
        # (the door's outside: its suit in gold)
        ox, oz = sx * 4.1, 1.1
        px, pz = x + ox * c + oz * s, z - ox * s + oz * c
        _suit(b, suit, [px, y + 5.6, pz], 1.7, sf, GOLD, 0.1, "metal")
    b.mark("cabinet", x + ahead[0] * 0.3, y + 0.4, z + ahead[1] * 0.3, suit=suit, key=key,
           out=b.at(x + ahead[0] * step, y, z + ahead[1] * step), yaw=round(math.atan2(ahead[0], ahead[1]), 3))
    rig(b, "cabinet_swirl", x, y + 0.5, z, YAW[face], key=key, glow=glow)


# ================================================================ the walls
def _d(a: float, c: float, y: float, head: float = DOOR) -> Tuple[float, float, float, float, str]:
    return (a, c, y, y + head, "door")


def _o(a: float, c: float, y: float, top: float) -> Tuple[float, float, float, float, str]:
    return (a, c, y, top, "open")


def _w(a: float, c: float, y0: float, y1: float) -> Tuple[float, float, float, float, str]:
    return (a, c, y0, y1, "win")


DL = (-21.6, -16.0)        # the doors off the hall's galleries: to the north rooms...
DH = (10.0, 15.8)          # ...to the south rooms...
DV = (31.0, 36.8)          # ...and from the front strip into the wings
DM_W, DM_E = (-46.0, -40.2), (40.0, 45.8)               # each wing's two rooms, one to the other
WIN_W = ((-55.0, -48.6), (-41.0, -34.6))                # the front's windows
WIN_E = ((34.6, 41.0), (48.6, 55.0))


def _house_walls() -> Walls:
    w = Walls(GOLD, GOLD)
    w.proud = 0.1
    w.trim_from_door = True
    # ---- the front: the west wing up to the roof, the middle and the east
    # wing up to the terrace and the garden on them
    front_w = [_w(a, c, y + 3.2, y + 10.6) for y in (G, F1, F2) for a, c in WIN_W]
    front_e = [_w(a, c, y + 3.2, y + 10.6) for y in (G, F1) for a, c in WIN_E]
    middle = [_d(-13.0, -7.0, G, 10.0), _d(-3.4, 3.4, G, 10.0), _d(7.0, 13.0, G, 10.0),
              _d(-16.6, -10.6, F1, 10.0), _d(10.6, 16.6, F1, 10.0), _w(-5.0, 5.0, F1 + 3.2, F1 + 10.8),
              _w(-24.6, -20.0, F1 + 3.2, F1 + 10.0), _w(20.0, 24.6, F1 + 3.2, F1 + 10.0),
              _w(-24.6, -18.0, G + 3.2, G + 10.0), _w(18.0, 24.6, G + 3.2, G + 10.0)]
    w.add("x", Z1 - H, IX0, -27.0, 0.0, RF, ROYAL, front_w, t=T, floor=G, out=1)
    w.add("x", Z1 - H, -27.0, 27.0, 0.0, F2, ROYAL, middle, t=T, floor=G, out=1)
    w.add("x", Z1 - H, 27.0, IX1, 0.0, F2, ROYAL, front_e, t=T, floor=G, out=1)
    # ---- the sides
    west = [_w(z, z + 5.6, y + 3.2, y + 10.6) for y in (G, F1, F2) for z in (14.0, 30.0)]
    west += [_w(-17.0, 0.0, G + 4.4, F1 + 10.0), _w(-18.0, -12.4, F2 + 3.2, F2 + 10.6), _w(-4.0, 1.6, F2 + 3.2,
        F2 + 10.6)]
    w.add("z", X0 + H, ZB - H, Z1, WL - 2.0, RF, ROYAL, west, t=T, floor=G, out=-1)
    door = (TOWER[2] + 10.1, TOWER[2] + 15.9)           # the tower's landing: z -15.9 .. -10.1
    east = [_w(z, z + 5.6, y + 3.2, y + 10.6) for y in (G, F1) for z in (14.0, 30.0)]
    east += [_w(-4.0, 1.6, y + 3.2, y + 10.6) for y in (G, F1)]
    east += [_d(door[0], door[1], y) for y in (WL, G, F1)]
    w.add("z", X1 - H, ZB - H, Z1, WL - 2.0, F2, ROYAL, east, t=T, floor=WL, out=1)
    # ---- the back, shared with the theatre
    back = [_d(-4.0, 4.0, WL), _d(34.0, 39.6, WL), _d(-5.0, 5.0, G, 10.0), _d(34.0, 39.6, G), _d(-5.0, 5.0, F1, 10.0),
            _d(34.0, 39.6, F1), _d(-5.0, 5.0, F2, 10.0), _d(-33.6, -28.0, F2), _d(34.0, 39.6, F2)]
    w.add("x", ZB, IX0, TX, CUPS - 0.6, RF, ROYAL, back, t=T, floor=WL, out=-1)
    w.add("x", ZB, TX, IX1, 0.0, F2, ROYAL, [_w(48.0, 53.6, G + 3.2, G + 10.6), _w(48.0, 53.6, F1 + 3.2, F1 + 10.6)],
          t=T, floor=G, out=-1)
    # ---- the hall between the wings, and what is over the east one
    hall_w = [_d(-5.4, 0.6, WL), _d(-29.2, -23.6, WL, 8.0)]
    hall_e = [_d(-5.4, 0.6, WL)]
    for y in (G, F1):
        hall_w += [_d(DL[0], DL[1], y), _d(DH[0], DH[1], y), _d(DV[0], DV[1], y)]
        hall_e += [_d(DL[0], DL[1], y), _d(DH[0], DH[1], y), _d(DV[0], DV[1], y)]
    hall_w += [_d(DL[0], DL[1], F2), _d(DH[0], DH[1], F2), _d(DV[0], DV[1], F2)]
    w.add("z", XW, ZB + H, IZ1, WL, RF, CREAM, hall_w, t=P, floor=WL)
    w.add("z", XE, ZB + H, IZ1, WL, F2, CREAM, hall_e, t=P, floor=WL)
    w.add("z", 27.6, ZB + H, ZF + H, F2, RF, ROYAL, [_d(DH[0], DH[1], F2), _w(-21.6, -14.4, F2 + 3.2, F2 + 10.6),
                                                   _w(-6.4, 0.8, F2 + 3.2, F2 + 10.6)], t=T, floor=F2, out=1)
    # ---- the hall's front: the hat check, the bar, the terrace beyond it
    w.add("x", ZF, -27.0, 27.0, WL, RF, CREAM,
          [_d(-17.4, -11.4, G), _d(-4.0, 4.0, G, 10.0), _d(11.4, 17.4, G), _d(-17.4, -11.4, F1), _d(11.4, 17.4, F1),
           _d(-17.4, -11.4, F2), _d(11.4, 17.4, F2), _w(-6.0, 6.0, F2 + 3.2, F2 + 10.8)], t=T, floor=WL, out=1)
    # ---- each wing's two rooms
    w.add("x", ZM, IX0, -27.6, C0, C3, CREAM, [_d(DM_W[0], DM_W[1], y) for y in (G, F1, F2)], t=P, floor=G)
    w.add("x", ZM, 27.6, IX1, C0, C2, CREAM, [_d(DM_E[0], DM_E[1], y) for y in (G, F1)], t=P, floor=G)
    # ---- the strip behind the library: the turning bookcase, the portrait
    # over it, and the way out behind the wardrobe's coats
    w.add("x", ZS, IX0, -27.6, WL, C3, CREAM,
          [_o(-58.0, -52.4, G, G + DOOR), _d(-58.0, -52.4, F1), _d(-33.6, -28.0, F2)], t=P, floor=G)
    # ---- the strongroom
    w.add("x", 22.4, 27.6, IX1, WL, C0, CREAM, [_o(38.0, 48.0, WL, WL + 10.0)], t=T, floor=WL)
    return w


def _tower_walls() -> Walls:
    x0, x1, z0, z1 = TOWER
    w = Walls(GOLD, GOLD)
    w.proud = 0.1
    w.trim_from_door = True
    top = 58.0
    nz, sz = z0 - H, z1 + H
    out_n = [_d(60.4, 65.6, 0.5, 8.0)] + [_w(66.0, 70.0, y, y + 5.0) for y in (9.0, 23.0, 38.0)]
    w.add("x", nz, X1, x1 + T, WL - 2.0, top, ROYAL_DARK, out_n, t=T, floor=0.0, out=-1)
    w.add("x", sz, X1, x1 + T, WL - 2.0, top, ROYAL_DARK,
          [_w(66.0, 70.0, y, y + 5.0) for y in (3.0, 16.5, 30.5, 44.0)], t=T, floor=0.0, out=1)
    w.add("z", x1 + H, z0, z1, WL - 2.0, top, ROYAL_DARK,
          [_w(-20.0, -16.0, y, y + 5.0) for y in (5.0, 19.0, 33.0, 46.0)], t=T, floor=0.0, out=1)
    # its fourth side is the house's own up to the garden on the roof
    w.add("z", X1 - H, z0 - T, z1 + T, F2, top, ROYAL_DARK, [_d(z1 - 5.9, z1 - 0.1, F2)], t=T, floor=F2, out=-1)
    return w


BOXES = ((-53.6, -48.0), (-61.4, -55.8))   # the theatre boxes, two a side
AISLE = (-37.8, -32.0)                     # the doors from the passages into the stalls and the circle


def _theatre_walls() -> Walls:
    w = Walls(GOLD, GOLD)
    w.proud = 0.1
    w.trim_from_door = True
    # ---- outside: the passages' and the wings' long walls, the back
    west = [_d(-50.0, -44.2, G), _w(-58.0, -53.0, G + 3.4, G + 10.0), _w(-41.0, -36.0, G + 3.4, G + 10.0)]
    east = [_d(-50.0, -44.2, G), _w(-58.0, -53.0, G + 3.4, G + 10.0), _w(-41.0, -36.0, G + 3.4, G + 10.0)]
    for side in (west, east):
        side += [_w(z, z + 5.0, F1 + 3.4, F1 + 10.0) for z in (-60.0, -50.0, -40.0)]
        side += [_w(z, z + 6.0, F2 + 3.4, F2 + 10.4) for z in (-60.0, -50.0, -40.0)]
        side += [_w(z, z + 6.0, F2 + 3.4, F2 + 10.4) for z in (-90.0, -76.0)]
    w.add("z", -TX + H, ZN, ZB - H, CUPS - 0.6, RF, ROYAL, west, t=T, floor=G, out=-1)
    w.add("z", TX - H, ZN, ZB - H, CUPS - 0.6, RF, ROYAL, east, t=T, floor=G, out=1)
    w.add("x", ZN + H, -TX + T, TX - T, TRAP - 2.0, RF, ROYAL, [_d(30.0, 40.0, BOARDS, 12.0)], t=T, floor=BOARDS,
          out=-1)
    # ---- the auditorium's side walls: the aisle doors, the boxes over them
    for x in (-XA, XA):
        w.add("z", x, ZP + H, ZB - H, CUPS - 0.6, C2, CREAM,
              [_d(AISLE[0], AISLE[1], G), _d(AISLE[0], AISLE[1], F1)] + [_o(a, c, F1, F1 + 10.0) for a, c in BOXES],
              t=T, floor=G)
    # ---- the proscenium
    w.add("x", ZP, -TX + T, TX - T, CUPS - 0.6, RF, CREAM,
          [_o(ARCH[0], ARCH[1], BOARDS, ARCH_TOP), _d(-4.0, 4.0, TRAP), _d(34.0, 39.6, TRAP),
           _d(-41.0, -35.4, BOARDS), _d(35.4, 41.0, BOARDS), _d(-41.0, -35.4, F1), _d(-40.0, -34.4, F2),
           _d(34.4, 40.0, F2)], t=T, floor=TRAP)
    return w


LIB_WELL = (LIB_STAIR[0], LIB_STAIR[1], LIB_STAIR[3], -4.0)     # the floor's hole over the library's stair


# ================================================================ the floors
def _floors(b: ArenaArea) -> None:
    ring_f1 = _cut([RING], [NW])
    ring_f2 = _cut([RING], [NE])
    # ---- the ground floor
    hall_g = carve(HALL, [VOID, SPADES])
    plate(b, hall_g, G, 0.6, WALNUT)
    slab(b, FRONT, G, 0.6, WALNUT)
    for r in (WN, WS, EN, ES):
        slab(b, r, G, 0.6, WALNUT)
    plate(b, carve(STRIP, [rect(STRIP_DN[0], -38.0, STRIP[2], STRIP[3])]), G, 0.6, WALNUT)
    # ---- the first floor: the gallery round the well, the landing on it
    plate(b, _cut([HALL], ring_f1), F1, 0.6, WALNUT)
    slab(b, FRONT, F1, 0.6, WALNUT)
    plate(b, carve(WN, [LIB_VOID, LIB_WELL]), F1, 0.6, WALNUT)
    for r in (WS, EN, ES):
        slab(b, r, F1, 0.6, WALNUT)
    slab(b, STRIP, F1, 0.6, WALNUT)
    # ---- the second: the garden on the east wing, the terrace on the front
    plate(b, _cut([HALL], ring_f2), F2, 0.6, WALNUT)
    slab(b, FRONT, F2, 0.6, SLATE)
    slab(b, WN, F2, 0.6, WALNUT)
    slab(b, WS, F2, 0.6, WALNUT)
    plate(b, carve(STRIP, [rect(-48.0, STRIP_UP[1], STRIP[2], STRIP[3])]), F2, 0.6, WALNUT)
    slab(b, rect(28.2, IX1, ZB + H, ZF + H), F2, 0.6, SLATE)
    slab(b, rect(27.6, IX1, ZF + H, IZ1), F2, 0.6, SLATE)
    # ---- the roof: the west wing's, and the hall's under the hat
    slab(b, rect(IX0, -27.6, ZB + H, IZ1), RF, 0.6, SLATE)
    plate(b, carve(HALL, [VOID, CLUBS]), RF, 0.6, WALNUT)
    # (a doorway's sill is the wall under it, cut off level with the floors)


def _under_floors(b: ArenaArea) -> None:
    """The floors under the house and the theatre."""
    slab(b, HALL, WL, 2.0, "#2a6a44")
    slab(b, rect(IX0, -27.6, ZB + H, IZ1), WL, 2.0, EARTH)
    slab(b, rect(27.6, IX1, ZB + H, IZ1), WL, 2.0, SLATE)
    slab(b, AUD, CUPS, 1.4, "#7a1a34")
    slab(b, PASS_E, WL, 2.0, SLATE)
    slab(b, STAGE, TRAP, 2.0, "#4a3a34")
    # solid under the hat check, behind the hall's front wall
    _bx(b, -27.0, 27.0, WL - 2.0, C0, 25.8, IZ1, EARTH)


def _theatre_floors(b: ArenaArea) -> None:
    # ---- the base over the Cups and Balls, the rake of the stalls on it
    slab(b, AUD, 0.0, 0.6, WALNUT_DARK)
    x0, x1 = AUD[0], AUD[1]
    _bx(b, x0, x1, 0.0, G, AISLE[0] - 0.6, ZB - H, WALNUT)
    for k in range(5):
        z1 = -38.4 - 3.2 * k
        _bx(b, x0, x1, 0.0, 3.5 - 0.5 * k, z1 - 3.2, z1, WALNUT)
    for r in carve(rect(x0, x1, AUD[2], -54.4), [PIT, rect(-25.0, -18.0, AUD[2], -57.6), rect(18.0, 25.0, AUD[2],
        -57.6)]):
        _bx(b, r[0], r[1], 0.0, 1.5, r[2], r[3], WALNUT)
    for a, c in ((-25.0, -18.0), (18.0, 25.0)):
        _flight(b, "z", -57.6, AUD[2], a, c, 1.5, BOARDS, 5, CRIMSON, fill=0.0)
    # ---- the passages, two floors of them, three steps up to the wings
    for r in (PASS_W, PASS_E):
        slab(b, r, G, 0.6, WALNUT)
        slab(b, r, F1, 0.6, WALNUT)
    for a, c in ((-41.0, -35.4), (35.4, 41.0)):
        _flight(b, "z", -60.2, AUD[2], a, c, G, BOARDS, 3, OAK, fill=G)
    # ---- the boards, the trap stairs' holes in them
    plate(b, carve(STAGE, [TRAP_W, TRAP_E]), BOARDS, 0.6, OAK)
    # ---- the circle in its three tiers, over the back of the stalls
    slab(b, rect(x0, x1, -38.4, ZB - H), F1, 0.8, WALNUT)
    slab(b, rect(x0, x1, -42.4, -38.4), F1 - 1.2, 0.8, WALNUT)
    slab(b, rect(x0, x1, -46.4, -42.4), F1 - 2.4, 0.8, WALNUT)
    # ---- the cabinet gallery over the house, the fly galleries over the wings
    slab(b, rect(PASS_W[0], PASS_E[1], AUD[2], ZB - H), F2, 0.6, WALNUT)
    plate(b, carve(rect(STAGE[0], -27.0, STAGE[2], STAGE[3]), [FLY_HOLE]), F2, 0.6, OAK)
    slab(b, rect(27.0, STAGE[1], STAGE[2], STAGE[3]), F2, 0.6, OAK)
    slab(b, rect(-27.0, 27.0, -82.0, -76.0), F2, 0.6, OAK)
    # ---- the backstage stair's landing on the first floor
    slab(b, WING_LAND, F1, 0.6, OAK)
    # ---- the roofs: over the gallery, over the wings (the pack stands up
    # through the middle of the stage house)
    slab(b, rect(PASS_W[0], PASS_E[1], AUD[2], ZB - H), RF, 0.6, SLATE)
    for a, c in ((STAGE[0], -DECK_X), (DECK_X, STAGE[1])):
        slab(b, rect(a, c, STAGE[2], STAGE[3]), RF, 0.6, SLATE)


# the stairs at the back of the theatre (x0, x1, z0, z1 of their holes)
TRAP_W = (-42.8, -36.8, -84.0, -72.0)      # the wings down to the trap room
TRAP_E = (36.8, 42.8, -84.0, -72.0)
WING_UP = (-36.2, -30.2, -90.0, -76.0)     # boards to F1: lane x0, x1; foot z, top z
WING_LAND = (-42.8, -30.2, -76.0, -65.6)
WING_FLY = (-42.8, -36.8, -76.0, -92.0)    # F1 on up to the flies: foot z, top z
FLY_HOLE = (-42.8, -36.8, -92.0, -79.0)


def _stairs(b: ArenaArea) -> None:
    # ---- the fifty-two steps
    vx0, vx1, vz0, vz1 = VOID
    rx0, rx1, rz0, rz1 = RING
    felt = {"spade": "#3a3272", "heart": "#c8243e", "diamond": "#f08a2c", "club": "#1c9a5c"}
    _flight(b, "x", vx1, vx0, vz1, rz1, WL, G, 13, felt["spade"], suit="spade")
    _flight(b, "z", vz1, vz0, rx0, vx0, G, F1, 13, felt["heart"], suit="heart")
    _flight(b, "x", vx0, vx1, rz0, vz0, F1, F2, 13, felt["diamond"], suit="diamond")
    _flight(b, "z", vz0, vz1, vx1, rx1, F2, RF, 13, felt["club"], suit="club")
    # the landings, one at each floor's corner
    # (they are part of the galleries' floors)
    # their banisters: the well's side and the other
    _flight_rail(b, "x", vz1 + 0.3, vx1, vx0, WL, G, 13, first=1)
    _flight_rail(b, "x", rz1 - 0.3, vx1, vx0, WL, G, 13, first=1)
    _flight_rail(b, "z", rx0 + 0.3, vz1, vz0, G, F1, 13, first=1)
    _flight_rail(b, "z", vx0 - 0.3, vz1, vz0, G, F1, 13, first=1)
    _flight_rail(b, "x", vz0 - 0.3, vx0, vx1, F1, F2, 13, first=1)
    _flight_rail(b, "x", rz0 + 0.3, vx0, vx1, F1, F2, 13, first=1)
    _flight_rail(b, "z", vx1 + 0.3, vz0, vz1, F2, RF, 13, first=1)
    _flight_rail(b, "z", rx1 - 0.3, vz0, vz1, F2, RF, 13, first=1)
    # ---- the balustrades round the well on every floor
    e = 0.3
    _rail(b, "z", vx0 - e, vz0, 0.0, G)                                  # the hall: the well...
    _rail(b, "z", vx1 + e, vz0, vz1, G)
    _rail(b, "x", vz0 - e, vx0 - 2 * e, vx1 + 2 * e, G)
    _rail(b, "x", vz1 + e, SPADES[1], vx1 + 2 * e, G)                    # ...and the flight down
    _rail(b, "z", SPADES[1] + e, vz1 + 2 * e, SPADES[3], G)
    _rail(b, "x", SPADES[3] + e, SPADES[0], SPADES[1] + 2 * e, G)
    for y, gap in ((F1, "NW"), (F2, "NE")):
        _rail_gaps(b, "z", rx0 - e, rz0 - 2 * e, rz1 + 2 * e, y, [(rz0 - 2 * e, NW[3])] if gap == "NW" else [])
        _rail_gaps(b, "z", rx1 + e, rz0 - 2 * e, rz1 + 2 * e, y, [(rz0 - 2 * e, NE[3])] if gap == "NE" else [])
        _rail_gaps(b, "x", rz0 - e, rx0, rx1, y, [(rx0, NW[1])] if gap == "NW" else [(NE[0], rx1)])
        _rail(b, "x", rz1 + e, rx0, rx1, y)
    # inside the hat: the well, and the hole the last flight comes up through
    _rail(b, "z", vx0 - e, vz0, vz1, RF)
    _rail(b, "x", vz0 - e, vx0 - 2 * e, vx1 + 2 * e, RF)
    _rail(b, "x", vz1 + e, vx0 - 2 * e, vx1, RF)
    _rail(b, "z", vx1 + e, vz0, CLUBS[2] - 2 * e, RF)
    _rail(b, "x", CLUBS[2] - e, vx1, rx1 + 2 * e, RF)
    _rail(b, "z", rx1 + e, CLUBS[2], CLUBS[3], RF)
    # ---- the library's own stair, and the hidden ones behind it
    lx0, lx1, foot, top = LIB_STAIR
    _flight(b, "z", foot, top, lx0, lx1, G, F1, 13, WALNUT, thick=1.4)
    _flight_rail(b, "z", lx0 + 0.3, foot, top, G, F1, 13, colour=GOLD, first=1)
    _flight(b, "x", STRIP_DN[1], STRIP_DN[0], STRIP[2], STRIP[3], WL, G, 13, OAK, thick=1.4)
    _flight(b, "x", STRIP_UP[0], STRIP_UP[1], STRIP[2], STRIP[3], F1, F2, 13, OAK, thick=1.4)
    _rail(b, "x", LIB_VOID[2] - e, LIB_VOID[0] - 2 * e, LIB_VOID[1] + 2 * e, F1)
    _rail(b, "x", LIB_VOID[3] + e, LIB_VOID[0] - 2 * e, LIB_VOID[1] + 2 * e, F1)
    _rail(b, "x", LIB_WELL[3] + e, LIB_WELL[0], LIB_WELL[1], F1)
    _rail(b, "z", LIB_VOID[0] - e, LIB_VOID[2], LIB_VOID[3], F1)
    _rail(b, "z", LIB_VOID[1] + e, LIB_VOID[2], LIB_VOID[3], F1)
    # ---- the tower: round and round, four sides to a floor
    tx0, tx1, tz0, tz1 = TOWER
    ax, bx_, az, bz = tx0 + 6.0, tx1 - 6.0, tz0 + 6.0, tz1 - 6.0
    for k, y in enumerate((WL, G, F1)):
        c = ("#7a52c8", "#4a6ae0", "#c85a9a")[k]
        _flight(b, "x", ax, bx_, bz, tz1, y, y + 3.5, 3, c, thick=1.6)
        slab(b, rect(bx_, tx1, bz, tz1), y + 3.5, 1.6, c)
        _flight(b, "z", bz, az, bx_, tx1, y + 3.5, y + 7.0, 3, c, thick=1.6)
        slab(b, rect(bx_, tx1, tz0, az), y + 7.0, 1.6, c)
        _flight(b, "x", bx_, ax, tz0, az, y + 7.0, y + 10.5, 3, c, thick=1.6)
        slab(b, rect(tx0, ax, tz0, az), y + 10.5, 1.6, c)
        _flight(b, "z", az, bz, tx0, ax, y + 10.5, y + 14.0, 3, c, thick=1.6)
        slab(b, rect(tx0, ax, bz, tz1), y + 14.0, 1.6, c)
    slab(b, TOWER, WL, 2.0, SLATE)
    _bx(b, ax, bx_, WL, F2 + 6.0, az, bz, IVORY)                         # its newel, a great candle
    _rail(b, "z", ax - 0.3, bz, tz1, F2)
    # ---- the wings': down to the trap room, up to the circle's floor and the flies
    for x0, x1 in ((TRAP_W[0], TRAP_W[1]), (TRAP_E[0], TRAP_E[1])):
        _flight(b, "z", -70.0, TRAP_W[2], x0, x1, TRAP, BOARDS, 10, OAK, thick=1.5)
    # and under the house: from the Hat Hall down to the Cups and Balls, up out
    # of it to the trap room; the pipe tunnel's steps
    _flight(b, "z", -33.4, ZB - H, -4.0, 4.0, CUPS, WL, 2, CRIMSON, fill=CUPS)
    _flight(b, "z", -53.2, AUD[2], -4.0, 4.0, CUPS, TRAP, 8, CRIMSON, fill=CUPS)
    _flight(b, "z", -56.0, AUD[2], 34.0, 39.6, WL, TRAP, 6, SLATE, fill=WL)
    _rail(b, "z", TRAP_W[1] + e, TRAP_W[2], TRAP_W[3] + 2 * e, BOARDS)
    _rail(b, "x", TRAP_W[3] + e, TRAP_W[0], TRAP_W[1], BOARDS)
    _rail(b, "z", TRAP_E[0] - e, TRAP_E[2], TRAP_E[3] + 2 * e, BOARDS)
    _rail(b, "x", TRAP_E[3] + e, TRAP_E[0], TRAP_E[1], BOARDS)
    _flight(b, "z", WING_UP[2], WING_UP[3], WING_UP[0], WING_UP[1], BOARDS, F1, 10, OAK, thick=1.5)
    _flight_rail(b, "z", WING_UP[1] - 0.3, WING_UP[2], WING_UP[3], BOARDS, F1, 10, first=1)
    _flight_rail(b, "z", WING_UP[0] + 0.3, WING_UP[2], WING_UP[3], BOARDS, F1, 10, first=1)
    _flight(b, "z", WING_FLY[2], WING_FLY[3], WING_FLY[0], WING_FLY[1], F1, F2, 13, OAK, thick=1.5)
    _flight_rail(b, "z", WING_FLY[1] - 0.3, WING_FLY[2], WING_FLY[3], F1, F2, 13, first=1)
    _rail(b, "z", WING_LAND[1] - e, WING_LAND[2], WING_LAND[3], F1)
    _rail(b, "z", FLY_HOLE[1] + e, FLY_HOLE[2], FLY_HOLE[3] + 2 * e, F2)
    _rail(b, "x", FLY_HOLE[3] + e, FLY_HOLE[0], FLY_HOLE[1], F2)
    # the fly galleries' and the catwalk's rails
    for s in (-1.0, 1.0):
        _rail_gaps(b, "z", s * 27.3, STAGE[2], STAGE[3], F2, [(-82.0, -76.0)])
    for z in (-82.0 + e, -76.0 - e):
        _rail(b, "x", z, -27.0, 27.0, F2)


# ============================================================== the giants
def _finger(b: ArenaArea, x: float, joints: Sequence[Tuple[float, float]], w: float, colour: str = WHITE) -> None:
    """A gloved finger through ``joints`` ((y, z) points), a fat rounded
    length from each to the next."""
    for (ya, za), (yb, zb) in zip(joints, joints[1:]):
        length = math.hypot(yb - ya, zb - za)
        tilt = math.atan2(zb - za, yb - ya)
        b.add("rbox", [x, (ya + yb) / 2.0, (za + zb) / 2.0], [w, length + w * 0.7, w], colour, collide=False,
              r=[tilt, 0.0, 0.0])


def _porch(b: ArenaArea) -> None:
    """The steps up to the doors, and over them the balcony, which stands on
    a conjurer's wand held up by two white gloves."""
    x0, x1, z0, z1 = PODIUM
    slab(b, PODIUM, G, G, IVORY, studs=True)
    _flight(b, "z", 57.6, z1, x0 + 3.0, x1 - 3.0, 0.0, G, 4, CRIMSON, fill=0.0, studs=True)
    for s in (-1.0, 1.0):
        # a loaded die either side of the steps, six up
        _bx(b, min(s * 13.0, s * 16.0), max(s * 13.0, s * 16.0), 0.0, G + 0.2, z1, 57.6, IVORY)
        dx, dz = s * 14.5, 55.0
        b.add("rbox", [dx, G + 0.2 + 2.0, dz], [4.0, 4.0, 4.0], CRIMSON)
        for ax, az in ((-0.9, -1.2), (-0.9, 0.0), (-0.9, 1.2), (0.9, -1.2), (0.9, 0.0), (0.9, 1.2)):
            b.cyl([dx + ax, G + 4.22, dz + az], [0.8, 0.1, 0.8], WHITE, collide=False)
            b.cyl([dx + ax, G + 2.2 + az, dz + 2.02], [0.8, 0.1, 0.8], WHITE, collide=False, r=[math.pi / 2, 0, 0])
        for ay, az in ((-1.1, -1.1), (1.1, 1.1), (0.0, 0.0), (-1.1, 1.1), (1.1, -1.1)):
            b.cyl([dx + s * 2.02, G + 2.2 + ay, dz + az], [0.8, 0.1, 0.8], WHITE, collide=False, r=[0, 0,
                math.pi / 2])
    # ---- the wand
    wy, wz, wr = 15.2, 51.4, 3.6
    q = [0.0, 0.0, math.pi / 2.0]
    b.cyl([0.0, wy, wz], [wr, 48.0, wr], JET, collide=False, r=q)
    for s in (-1.0, 1.0):
        b.cyl([s * 28.6, wy, wz], [wr + 0.2, 9.2, wr + 0.2], IVORY, collide=False, r=q)
        b.cyl([s * 24.2, wy, wz], [wr + 0.9, 0.8, wr + 0.9], GOLD, collide=False, material="metal", r=q)
        b.box([s * 33.4, wy, wz], [0.6, 1.4, 1.4], GOLD, material="metal")
        b.add("star", [s * 33.8, wy, wz], [5.0, 5.0, 0.8], GOLD, collide=False, material="metal", r=[0, math.pi / 2,
            0])
        # ---- the hand: a sleeve, a cuff with its link, the glove
        hx = s * 19.6
        b.add("rbox", [hx, 2.9, 51.0], [8.4, 5.8, 8.0], JET)
        b.add("rbox", [hx, 7.0, 51.0], [9.4, 2.8, 9.0], WHITE)
        b.cyl([hx, 7.0, 55.6], [1.5, 0.4, 1.5], GOLD, collide=False, material="metal", r=[math.pi / 2, 0, 0])
        b.add("rbox", [hx, 9.4, 50.6], [6.4, 2.6, 5.6], WHITE)
        b.add("rbox", [hx, 11.6, 50.4], [8.6, 3.2, 6.6], WHITE)
        for k, fx_ in enumerate((-3.2, -1.1, 1.1, 3.2)):
            _finger(b, hx + fx_, [(11.4, 53.4), (13.4, 55.0), (16.2, 54.7 - 0.1 * abs(k - 1.5)), (18.0, 53.7)], 1.9)
        _finger(b, hx - s * 3.4, [(11.6, 48.4), (14.0, 47.4), (16.4, 48.0)], 2.1)
        for fx_ in (-1.7, 0.0, 1.7):
            b.box([hx + fx_, 9.9, 53.46], [0.22, 2.4, 0.1], "#c8c4d0", collide=False)
    # ---- the balcony on it
    slab(b, rect(-26.0, 26.0, Z1, 53.4), F1, 1.0, IVORY, studs=True)
    _bx(b, -26.0, 26.0, 16.4, 17.0, 47.6, 53.0, GOLD_DARK, collide=False)
    _rail(b, "x", 53.0, -26.0, 26.0, F1)
    for s in (-1.0, 1.0):
        _rail(b, "z", s * 25.7, Z1, 52.7, F1)
    # the club's name along its edge
    letters(b, 0.0, F1 + 5.0, 52.8, "THE WHITE GLOVE CLUB", 2.5, NIGHT_DEEP, GOLD, "z+", depth=0.3)
    _bx(b, -21.6, 21.6, F1 + 3.2, F1 + 3.6, 52.5, 53.1, GOLD, material="metal")
    _bx(b, -21.6, 21.6, F1 + 6.4, F1 + 6.8, 52.5, 53.1, GOLD, material="metal")
    for x in (-21.4, -7.1, 7.1, 21.4):
        _bx(b, x - 0.2, x + 0.2, F1 + 3.6, F1 + 6.4, 52.45, 52.79, GOLD, material="metal")


def _hat_tower(b: ArenaArea) -> None:
    """The hat on the roof, on its crown with the brim in the air: the dove
    loft inside it, the rabbit's chamber over that, open to the sky."""
    # its wall, in blocks; the ways out north and east, a round window south
    doors = [(-3.0, 3.0, CZ - 30.0, CZ - 15.0, RF + 9.0), (15.0, 30.0, CZ - 3.0, CZ + 3.0, RF + 9.0)]
    # (silk outside, satin in)
    for outer, inner, shades in ((HAT_R, HAT_IN + 0.6, (JET, JET_SHEEN)), (HAT_IN + 0.6, HAT_IN - 0.6, ("#d8344e",
        "#b81c34"))):
        for r in _disc(0.0, CZ, outer, inner):
            base = RF
            for x0, x1, z0, z1, top in doors:
                if r[0] < x1 - 1e-6 and r[1] > x0 + 1e-6 and r[2] < z1 - 1e-6 and r[3] > z0 + 1e-6:
                    for piece in carve(r, [(x0, x1, z0, z1)]):
                        _bx(b, piece[0], piece[1], RF, top, piece[2], piece[3], shades[0])
                    base = top
            _bx(b, r[0], r[1], base, BR, r[2], r[3], shades[int(abs(r[2] - CZ) // 2) % 2])
    # the ribbon round it, under the brim, and its bow
    for r in _disc(0.0, CZ, HAT_R + 1.0, HAT_R):
        _bx(b, r[0], r[1], BR - 9.0, BR - 3.0, r[2], r[3], CRIMSON)
    # the loft's ceiling, the well going on up through it; the chamber's floor
    plate(b, _cut(_disc(0.0, CZ, HAT_IN), [rect(-6.0, 6.0, CZ - 6.0, CZ + 6.0)]), LOFT_TOP + 0.6, 0.6, CRIMSON_DARK)
    # ---- the brim: a ring of felt, curled up at its edge
    notch = rect(-10.4, 8.0, 23.4, 40.0)               # where the ribbon stair comes up through it
    way = rect(-3.4, 3.4, CZ - 40.0, CZ - 30.0)        # where the bridge of cards goes off it
    plate(b, _cut(_disc(0.0, CZ, BRIM_R, HAT_R), [notch]), BR, 1.0, JET, studs=True)
    for r in _cut(_disc(0.0, CZ, BRIM_R, BRIM_R - 2.0), [notch, way]):
        _bx(b, r[0], r[1], BR, BR + 2.8, r[2], r[3], JET_SHEEN)
        _bx(b, r[0], r[1], BR + 2.8, BR + 3.1, r[2], r[3], GOLD, material="metal", collide=False)
    for r in _disc(0.0, CZ, HAT_IN + 1.0, HAT_IN - 0.6):
        _bx(b, r[0], r[1], BR, BR + 2.8, r[2], r[3], CRIMSON)
        _bx(b, r[0], r[1], BR + 2.8, BR + 3.2, r[2], r[3], GOLD, material="metal", collide=False)


RIBBON_W = (-32.0, -26.0, -19.0, 17.0)     # the ribbon stair: up the west side...
RIBBON_L = (-32.0, -18.0, 17.0, 29.6)      # ...the landing at the corner...
RIBBON_S = (-18.0, 8.0, 23.6, 29.6)        # ...and across the front, up through the brim


def _ribbon(b: ArenaArea) -> None:
    """The way up to the brim: a crimson ribbon, two flights of thirteen
    round the outside of the hat, propped on wands."""
    x0, x1, z0, z1 = RIBBON_W
    mid = 60.0
    _flight(b, "z", z0, z1, x0, x1, RF, mid, 13, CRIMSON, thick=1.4, studs=True)
    slab(b, RIBBON_L, mid, 1.4, CRIMSON, studs=True)
    _flight(b, "x", RIBBON_S[0], RIBBON_S[1], RIBBON_S[2], RIBBON_S[3], mid, BR, 13, CRIMSON, thick=1.4, studs=True)
    _flight_rail(b, "z", x0 + 0.3, z0, z1, RF, mid, 13, first=1)
    _flight_rail(b, "z", x1 - 0.3, z0, z1, RF, mid, 13, first=1)
    _flight_rail(b, "x", RIBBON_S[2] + 0.3, RIBBON_S[0], RIBBON_S[1], mid, BR, 13)
    _flight_rail(b, "x", RIBBON_S[3] - 0.3, RIBBON_S[0], RIBBON_S[1], mid, BR, 13)
    e = 0.3
    _rail(b, "z", RIBBON_L[0] + e, z1, RIBBON_L[3], mid)
    _rail(b, "x", RIBBON_L[3] - e, RIBBON_L[0] + 2 * e, RIBBON_L[1], mid)
    _rail(b, "x", RIBBON_L[2] + e, x1, RIBBON_L[1], mid)
    _rail(b, "z", RIBBON_L[1] - e, z1 + 2 * e, RIBBON_S[2], mid)
    # the brim's edges where it lets the ribbon through
    _rail(b, "x", RIBBON_S[2] - e, -10.4, 7.4, BR)
    _rail(b, "z", RIBBON_S[1] - 18.4 - e, 23.4, 29.6, BR)
    for x, z, y in ((-31.0, -8.0, RF), (-27.0, 8.0, RF), (-31.0, 18.2, RF), (-19.4, 28.4, F2), (-31.0, 28.4, RF),
                    (-6.0, 28.4, F2), (5.0, 28.4, F2)):
        top = {(-31.0, -8.0): RF + 14.0 * 11.0 / 36.0, (-27.0, 8.0): RF + 14.0 * 27.0 / 36.0,
               (-6.0, 28.4): mid + 14.0 * 12.0 / 26.0, (5.0, 28.4): mid + 14.0 * 23.0 / 26.0}.get((x, z), mid)
        _wand(b, x, z, y, top - 1.5, 1.6)


def _bridge(b: ArenaArea) -> None:
    """Five cards laid end to end from the brim of the hat to the pack."""
    za, zb = ZP + H, CZ - BRIM_R + 1.0
    for k in range(5):
        a, c = za + (zb - za) * k / 5.0, za + (zb - za) * (k + 1) / 5.0
        _bx(b, -3.3, 3.3, BR - 0.6 - 0.05 * (k % 2), BR, a, c, IVORY if k % 2 else WHITE)
    for s in (-1.0, 1.0):
        _rail(b, "z", s * 3.05, za, zb, BR, pitch=2.9)


def _wizard_hat(b: ArenaArea) -> None:
    """The tower's roof: a conjurer's pointed hat gone soft at the tip."""
    cx, cz = (TOWER[0] + TOWER[1]) / 2.0, (TOWER[2] + TOWER[3]) / 2.0
    y = 58.0
    b.cyl([cx, y + 0.5, cz], [31.0, 1.0, 31.0], VIOLET_DARK)
    b.cyl([cx, y + 1.15, cz], [31.6, 0.3, 31.6], GOLD, collide=False, material="metal")
    b.cyl([cx, y + 2.8, cz], [23.6, 3.0, 23.6], CRIMSON)
    b.cone([cx, y + 1.0 + 17.0, cz], [23.0, 34.0, 23.0], VIOLET, collide=False)
    b.cone([cx + 1.6, y + 33.0, cz], [7.4, 13.0, 7.4], VIOLET, collide=False, r=[0.0, 0.0, -0.42])
    b.cone([cx + 5.6, y + 40.0, cz], [4.4, 9.0, 4.4], "#6a3ab4", collide=False, r=[0.0, 0.0, -1.25])
    b.box([cx + 9.6, y + 41.2, cz], [1.0, 1.0, 0.4], GOLD, collide=False, material="metal")
    b.add("star", [cx + 9.6, y + 41.2, cz], [3.4, 3.4, 0.6], GOLD, collide=False, material="metal")


# ============================================================ the furniture
# (drawn standing at the origin, front to +z, for catalogue.stamp)
def _chair(seat: str = CRIMSON, wood: str = GOLD_DARK) -> List:
    return [B(-0.7, 0, 0.7, 0.26, 1.5, 0.26, wood), B(0.7, 0, 0.7, 0.26, 1.5, 0.26, wood),
            B(-0.7, 0, -0.7, 0.26, 4.2, 0.26, wood), B(0.7, 0, -0.7, 0.26, 4.2, 0.26, wood),
            R(0, 1.5, 0, 1.8, 0.4, 1.8, seat), R(0, 2.2, -0.72, 1.3, 1.8, 0.3, seat)]


def _round_table(r: float, top: str, rim: str = GOLD, leg: str = WALNUT_DARK, h: float = 3.0) -> List:
    return [C(0, 0, 0, r * 1.1, 0.4, r * 1.1, leg), C(0, 0.4, 0, 0.9, h - 0.8, 0.9, leg),
            C(0, h - 0.4, 0, r * 2 + 0.3, 0.3, r * 2 + 0.3, rim), C(0, h - 0.1, 0, r * 2, 0.12, r * 2, top)]


def _armchair(c: str) -> List:
    return [B(0, 0, 0, 3.0, 1.3, 3.0, c), R(0, 1.3, 0.25, 2.0, 0.5, 2.3, c), R(0, 1.3, -1.2, 2.6, 3.2, 0.7, c),
            R(-1.25, 1.3, 0.1, 0.6, 1.2, 2.8, c), R(1.25, 1.3, 0.1, 0.6, 1.2, 2.8, c),
            C(-1.2, 0, 1.2, 0.3, 0.02, 0.3, GOLD)]


def _bust(stone: str = "#efe9f4", hat: bool = True, base: str = NIGHT_DEEP) -> List:
    """A magician of the old days in marble, their hat on."""
    out = [B(0, 0, 0, 2.4, 0.5, 2.4, GOLD, m="metal"), B(0, 0.5, 0, 2.0, 3.2, 2.0, base),
           B(0, 3.7, 0, 2.4, 0.4, 2.4, GOLD, m="metal"), R(0, 4.1, 0, 2.0, 1.1, 1.1, stone),
           C(0, 5.1, 0, 0.7, 0.4, 0.7, stone), S(0, 5.3, 0, 1.3, 1.5, 1.3, stone)]
    if hat:
        out += [C(0, 6.5, 0, 2.0, 0.14, 1.9, JET), C(0, 6.6, 0, 1.3, 1.5, 1.3, JET), C(0, 6.66, 0, 1.36, 0.3, 1.36,
            CRIMSON)]
    return out


def _palm(leaf: str = "#2aa84a") -> List:
    """A potted palm growing out of a top hat."""
    out = [C(0, 0, 0, 2.6, 0.2, 2.6, JET_SHEEN), C(0, 0.2, 0, 1.9, 2.0, 1.9, JET), C(0, 0.5, 0, 1.98, 0.5, 1.98,
        CRIMSON),
           C(0, 2.2, 0, 0.4, 3.9, 0.4, WALNUT)]
    for k in range(6):
        a = k * math.pi / 3.0
        out.append(B(math.sin(a) * 1.0, 5.7 + 0.3 * (k % 2), math.cos(a) * 1.0, 0.5 + abs(math.sin(a)) * 1.6, 0.16,
                     0.5 + abs(math.cos(a)) * 1.6, leaf))
    return out + [K(0, 6.0, 0, 1.4, 1.6, 1.4, leaf, ghost=True)]


def _hat_lamp(drop: float = 4.0, lamp: str = LAMP, band: str = CRIMSON) -> List:
    """A top hat hung upside down from a ceiling at y = 0, lit from inside."""
    return [C(0, -drop, 0, 0.14, drop, 0.14, GOLD, ghost=True), C(0, -drop - 2.4, 0, 2.6, 2.5, 2.6, JET, ghost=True),
            C(0, -drop - 0.9, 0, 2.7, 0.5, 2.7, band, ghost=True), C(0, -drop - 0.25, 0, 4.2, 0.22, 4.0, JET_SHEEN,
                                                                     ghost=True),
            C(0, -drop + 0.05, 0, 2.3, 0.12, 2.3, lamp, m="neon", ghost=True),
            C(0, -drop - 2.55, 0, 2.2, 0.16, 2.2, lamp, m="neon", ghost=True)]


def _lamp_ring(drop: float, r: float, n: int, lamp: str = LAMP, metal: str = GOLD) -> List:
    """A gold hoop of candles hung from a ceiling at y = 0."""
    out = [C(0, -drop + 0.6, 0, 0.16, drop - 0.6, 0.16, metal, ghost=True), S(0, -drop, 0, 1.0, 1.0, 1.0, metal,
                                                                              m="metal", ghost=True)]
    for k in range(n):
        a = k * 2.0 * math.pi / n
        x, z = math.cos(a) * r, math.sin(a) * r
        out += [C(x, -drop + 0.5, z, 0.3, 0.9, 0.3, IVORY, ghost=True), K(x, -drop + 1.4, z, 0.34, 0.6, 0.34, lamp,
                                                                          m="neon", ghost=True)]
    for k in range(4):
        w = [r * 2 + 0.3, 0.2, 0.24] if k % 2 == 0 else [0.24, 0.2, r * 2 + 0.3]
        if k < 2:
            out.append(B(0, -drop + 0.35, 0, w[0], w[1], w[2], metal, m="metal", ghost=True))
    m = r * 0.7071
    for sx in (-1, 1):
        for sz in (-1, 1):
            out.append(B(sx * m, -drop + 0.36, sz * m, 0.5, 0.18, 0.5, metal, m="metal", ghost=True))
    out.append(M_TORUS(0, -drop + 0.3, 0, r))
    return out


def M_TORUS(x: float, y0: float, z: float, r: float, colour: str = GOLD) -> Dict:
    """A gold hoop lying flat (the mesh's ring runs at 0.4 of its box)."""
    from ..prop_panic.catalogue import M
    return M("torus", x, y0, z, r * 2.5, 0.5, r * 2.5, colour, m="metal", ghost=True)


def _sconce(b: ArenaArea, face: str, at: float, u: float, y: float) -> None:
    """A light held out of the wall by a white-gloved hand."""
    q = {"z+": 0, "x+": 1, "z-": 2, "x-": 3}[face]
    x, _, z = _on(face, at, u, y, 0.0)
    stamp(b, [B(0, -0.5, 0.55, 0.95, 0.95, 1.1, JET, ghost=True), B(0, -0.6, 1.3, 1.15, 1.15, 0.5, WHITE, ghost=True),
              R(0, -0.55, 1.95, 1.05, 1.15, 0.9, WHITE, ghost=True), C(0, 0.4, 1.95, 0.42, 1.3, 0.42, IVORY,
                                                                       ghost=True),
              K(0, 1.7, 1.95, 0.46, 0.9, 0.46, LAMP, m="neon", ghost=True)], x, z, y, q)


def _sofa(c: str, w: float = 7.0) -> List:
    return [B(0, 0, 0.1, w, 1.3, 2.8, c), R(-w / 4 + 0.15, 1.3, 0.3, w / 2 - 0.9, 0.5, 2.2, c),
            R(w / 4 - 0.15, 1.3, 0.3, w / 2 - 0.9, 0.5, 2.2, c), R(0, 1.3, -1.1, w - 0.6, 2.8, 0.6, c),
            R(-w / 2 + 0.35, 1.3, 0.1, 0.7, 1.1, 2.7, c), R(w / 2 - 0.35, 1.3, 0.1, 0.7, 1.1, 2.7, c),
            B(0, 4.0, -1.1, w - 1.4, 0.2, 0.5, GOLD, m="metal")]


def _case(w: float, d: float, h: float = 3.0, glass: float = 3.4, body: str = NIGHT_DEEP) -> List:
    """A museum case: a dark plinth, gold edges, a glass box on it."""
    return [B(0, 0, 0, w, h - 0.2, d, body), B(0, h - 0.2, 0, w + 0.3, 0.2, d + 0.3, GOLD, m="metal"),
            B(0, h, 0, w - 0.3, glass, d - 0.3, "#cfe8ff", m="glass", a=0.22),
            B(0, h + glass, 0, w, 0.25, d, GOLD, m="metal")]


def _coffers(b: ArenaArea, area: Rect, y: float, holes: Sequence[Rect] = (), colour: str = IVORY,
             decal: str = "cab_coffer", size: float = 9.0) -> None:
    """A coffered ceiling on the underside of the slab at ``y``, printed a
    square at a time."""
    for r in carve(area, list(holes)) if holes else [area]:
        nx, nz = max(1, int(round((r[1] - r[0]) / size))), max(1, int(round((r[3] - r[2]) / size)))
        for i in range(nx):
            for j in range(nz):
                ceiling(b, (r[0] + (r[1] - r[0]) * i / nx, r[0] + (r[1] - r[0]) * (i + 1) / nx,
                            r[2] + (r[3] - r[2]) * j / nz, r[2] + (r[3] - r[2]) * (j + 1) / nz), y, colour, decal)


def _tiles(b: ArenaArea, area: Rect, y: float, colour: str, decal: str, size: float,
           holes: Sequence[Rect] = ()) -> None:
    for r in carve(area, list(holes)) if holes else [area]:
        tiled(b, r, y, colour, decal, size)


# ================================================================ the hall
def _hall(b: ArenaArea, walls: Walls, rng: random.Random) -> None:
    """The Hall of the Fifty-Two Steps, four storeys round its well."""
    paint_room(b, walls, HALL, G, C3, NIGHT)
    for y, top, dado in ((G, C1, CRIMSON), (F1, C2, VIOLET), (F2, C3, TEAL)):
        _panelled(b, walls, HALL, y, top, dado, cornice=IVORY)
    # ---- the floors: marble squares, the galleries' carpets
    _tiles(b, HALL, G, IVORY, "cab_marble", 9.0, [VOID, SPADES])
    for y, colour in ((F1, CRIMSON), (F2, "#2a62c8")):
        x0, x1, z0, z1 = HALL
        rx0, rx1, rz0, rz1 = RING
        for r in ((x0 + 1.0, x1 - 1.0, z0 + 1.0, rz0 - 1.2), (x0 + 1.0, x1 - 1.0, rz1 + 1.2, z1 - 1.0),
                  (x0 + 1.0, rx0 - 1.2, rz0 - 1.2, rz1 + 1.2), (rx1 + 1.2, x1 - 1.0, rz0 - 1.2, rz1 + 1.2)):
            _carpet(b, r, y, colour, edge="")
    # ---- the undersides of the galleries and of the roof
    _coffers(b, HALL, C1, _cut([RING], [NW]))
    _coffers(b, HALL, C2, _cut([RING], [NE]))
    _coffers(b, HALL, C3, [VOID, CLUBS])
    # ---- four great wands at the corners of the well, a storey to each
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            for y0, y1 in ((G, C1), (F1, C2), (F2, C3)):
                _wand(b, sx * 17.6, CZ + sz * 17.6, y0, y1, 1.9)
    # ---- stars all up the walls
    doors = [DL, DH, DV]
    for y, top in ((G, C1), (F1, C2), (F2, C3)):
        for face, at in (("x+", HALL[0]), ("x-", HALL[1])):
            clear = [(a - 1, c + 1, y, y + 10.4) for a, c in doors[:2]]
            if y == F2 and face == "x-":
                clear.append((-22.0, 1.4, y, y + 11.6))          # the windows on the garden
            _stars(b, face, at, HALL[2], HALL[3], y + 4.4, top - 1.6, 9, rng, skip=clear)
        _stars(b, "z+", HALL[2], HALL[0], HALL[1], y + 4.4, top - 1.6, 8, rng, skip=[(-6.6, 6.6, y, top)])
        _stars(b, "z-", HALL[3], HALL[0], HALL[1], y + 4.4, top - 1.6, 8, rng,
               skip=[(-18.4, -10.4, y, y + 10.4), (10.4, 18.4, y, y + 10.4), (-7.0, 7.0, y, y + 11.6)])
    # ---- hands with candles
    for y in (G, F1, F2):
        for z in (-13.0, -4.0, 6.0):
            for face, at in (("x+", HALL[0]), ("x-", HALL[1])):
                if not (y == F2 and face == "x-"):
                    _sconce(b, face, at + (0.05 if face == "x+" else -0.05), z, y + 8.4)
        for x in (-20.0, -10.0, 10.0, 20.0):
            _sconce(b, "z+", HALL[2] + 0.05, x, y + 8.4)
    # ---- the ground floor: busts, sofas, palms growing out of hats
    for x in (-24.0, 24.0):
        stamp(b, _bust(), x, 21.5, G, 2)
        stamp(b, _bust(base=CRIMSON_DARK), x, -26.6, G, 0)
    for x in (-13.0, 13.0):
        stamp(b, _sofa(CRIMSON, 7.4), x, -27.3, G, 0)
    for x, z in ((-8.0, -27.4), (8.0, -27.4), (-7.6, 22.6), (7.6, 22.6), (-20.4, 22.6), (20.4, 22.6)):
        stamp(b, _palm(), x, z, G)
    # the crystal ball, and across the hall the hat that is never empty
    stamp(b, [B(0, 0, 0, 5.0, 0.6, 5.0, GOLD, m="metal"), B(0, 0.6, 0, 4.2, 2.2, 4.2, VIOLET_DARK),
              B(0, 2.8, 0, 4.8, 0.4, 4.8, GOLD, m="metal"), C(0, 3.2, 0, 2.2, 0.5, 2.2, GOLD_DARK, m="metal"),
              S(0, 3.5, 0, 3.4, 3.4, 3.4, "#bfa8ff", m="glass", a=0.5), S(0, 4.4, 0, 1.6, 1.6, 1.6, "#e8d8ff",
                                                                          m="neon", ghost=True)],
          22.2, -3.0, G)
    rig(b, "cabinet_crystal", 22.2, G + 5.2, -3.0, r=1.6)
    stamp(b, [B(0, 0, 0, 5.0, 0.6, 5.0, GOLD, m="metal"), B(0, 0.6, 0, 4.2, 1.6, 4.2, CRIMSON_DARK),
              B(0, 2.2, 0, 4.8, 0.4, 4.8, GOLD, m="metal")], -22.2, -3.0, G)
    _hat(b, -22.2, -3.0, G + 2.6, 1.5, 3.0, upside=True)
    rig(b, "cabinet_hatpop", -22.2, G + 5.6, -3.0, math.pi / 2, s=0.62, seed=3)
    # the clock over the theatre's door, its hours the cards
    b.cyl([0.0, C1 - 2.5, HALL[2] + 0.35], [4.4, 0.6, 4.4], GOLD, collide=False, material="metal", r=[math.pi / 2, 0,
        0])
    b.box([0.0, C1 - 2.5, HALL[2] + 0.35], [3.5, 3.5, 0.66], IVORY, collide=False, decal="cab_clock")
    rig(b, "wd_clock", 0.0, C1 - 2.5, HALL[2] + 0.68, r=1.5, colour="#241f4a")
    # ---- the first floor: the presidents, faceless and proud of it
    for z, d in ((-10.0, "cab_portrait_a"), (-1.0, "cab_portrait_b")):
        _picture(b, "x+", HALL[0] + 0.05, z, F1 + 6.6, 4.6, 5.8, d)
    for z, d in ((-10.0, "cab_portrait_c"), (-1.0, "cab_empty")):
        _picture(b, "x-", HALL[1] - 0.05, z, F1 + 6.6, 4.6, 5.8, d)
    for x in (-15.0, 15.0):
        _picture(b, "z+", HALL[2] + 0.05, x, F1 + 6.8, 6.4, 4.6, "cab_poster_saw" if x < 0 else "cab_poster_vanish")
    for x, z, q in ((-25.2, 6.0, 1), (25.2, 6.0, 3), (-8.4, 22.8, 2), (8.4, 22.8, 2)):
        stamp(b, _sofa("#2a62c8", 6.0), x, z, F1, q)
    for x, z in ((-25.0, -26.8), (25.0, -26.8), (0.0, 22.8)):
        stamp(b, _bust("#e8b83a" if x == 0 else "#efe9f4", base=VIOLET_DARK), x, z, F1, 2 if z > 0 else 0)
    # ---- the second: the bills of a hundred years
    for x, d in ((-21.0, "cab_poster_dove"), (-13.0, "cab_poster_vanish"), (13.0, "cab_poster_saw"), (21.0,
        "cab_poster_dove")):
        _picture(b, "z+", HALL[2] + 0.05, x, F2 + 7.0, 4.8, 6.4, d)
    for z in (-10.0, -1.0):
        _picture(b, "x+", HALL[0] + 0.05, z, F2 + 7.0, 4.8, 6.4, "cab_poster_saw" if z < -5 else "cab_poster_dove")
    for x, z, q in ((-25.2, 5.6, 1), (25.0, 5.6, 3)):
        stamp(b, _sofa(CRIMSON, 6.0), x, z, F2, q)
    for x, z in ((-25.4, -26.8), (24.6, -26.8), (-8.6, 22.8), (8.6, 22.8)):
        stamp(b, _palm("#38b85a"), x, z, F2)
    # ---- the pack, going up the well for ever
    rig(b, "cabinet_deck", 0.0, WL, CZ, top=LOFT_TOP, r=5.6)
    # ---- names, clues
    room(b, "the hall", 0.0, G, -22.0, [(-20.0, -20.0), (22.0, 5.0), (0.0, 19.0), (-22.0, 14.0)], snap=True)
    room(b, "the first-floor gallery", 0.0, F1, 19.0, [(-22.0, -24.0), (21.0, -14.0), (-20.0, 17.0)], snap=True)
    room(b, "the second-floor gallery", 0.0, F2, 19.0, [(21.0, -24.0), (-21.0, -12.0), (20.0, 14.0)], snap=True)


def wall_sign(b: ArenaArea, face: str, at: float, u: float, y: float, w: float, h: float, text: str,
              back: str, ink: str, proud: float = 0.05, frame: str = GOLD) -> None:
    """A painted board on a wall face, with a gilt frame."""
    from ..kit import sign_decal
    yaw = YAW[face]
    b.box(_on(face, at, u, y, proud / 2.0), [w + 0.5, h + 0.5, proud], frame, collide=False, material="metal", r=[0,
        yaw, 0])
    b.box(_on(face, at, u, y, proud + 0.02), [w, h, 0.04], back, collide=False, r=[0, yaw, 0],
          decal=sign_decal(text, back, ink, w / h))


# ============================================================ the hat check
def _hat_check(b: ArenaArea, walls: Walls) -> None:
    x0, x1, z0, z1 = FRONT
    paint_room(b, walls, FRONT, G, C1, "#c42440")
    _panelled(b, walls, FRONT, G, C1, WINE, cornice=IVORY)
    _tiles(b, FRONT, G, IVORY, "cab_marble", 9.0)
    _coffers(b, FRONT, C1)
    _carpet(b, (-3.2, 3.2, z0 + 0.4, z1 - 0.4), G, CRIMSON)
    # ---- the counter in the west corner, the hats on their shelves behind it
    y = G
    _bx(b, -26.4, -18.6, y, y + 3.0, 29.0, 30.4, WALNUT)
    _bx(b, -26.6, -18.4, y + 3.0, y + 3.3, 28.8, 30.6, GOLD, material="metal")
    _bx(b, -26.7, -18.2, y, y + 11.0, z0 + 0.05, z0 + 0.65, WALNUT_DARK)
    for k in range(4):
        yy = y + 1.4 + k * 2.6
        _bx(b, -26.7, -18.2, yy - 0.2, yy, z0 + 0.65, z0 + 1.95, WALNUT)
        for j in range(4):
            x = -25.7 + j * 2.1
            if (k * 4 + j) % 7 != 3:
                _hat(b, x, z0 + 1.35, yy, 0.52, 1.15, band=(CRIMSON, GOLD, EMERALD, "#2a62c8",
                                                            VIOLET)[(k + j * 2) % 5], solid=False)
    wall_sign(b, "z-", 30.4, -22.5, y + 1.7, 6.6, 1.3, "HATS CHECKED (RABBITS TOO)", CRIMSON_DARK, "#ffe08a")
    rig(b, "wd_npc", -22.4, G, 27.9, 0.0, act="talk", look="usher", seed=4)
    # ---- the porter's desk across from it, the book everybody signs
    _bx(b, 18.6, 26.4, y, y + 3.0, 29.0, 30.4, WALNUT)
    _bx(b, 18.4, 26.6, y + 3.0, y + 3.3, 28.8, 30.6, GOLD, material="metal")
    wall_sign(b, "z-", 30.4, 22.5, y + 1.7, 6.6, 1.3, "MEMBERS: PROVE IT", CRIMSON_DARK, "#ffe08a")
    _bx(b, 21.4, 23.8, y + 3.3, y + 3.55, 29.0, 30.2, "#f6eed8")
    _bx(b, 18.2, 26.7, y, y + 11.0, z0 + 0.05, z0 + 0.65, WALNUT_DARK, decal="cab_keys")
    rig(b, "wd_npc", 22.4, G, 27.9, 0.0, act="stand", look="porter", seed=9)
    # ---- walking sticks and umbrellas in a stand made of a drum; the palms
    for x in (-15.0, 15.0):
        stamp(b, [C(0, 0, 0, 2.0, 2.4, 2.0, CRIMSON), C(0, 0.2, 0, 2.1, 0.3, 2.1, GOLD, m="metal"), C(0, 2.0, 0, 2.1,
            0.3, 2.1, GOLD, m="metal"),
                  C(-0.4, 2.2, 0.2, 0.2, 2.6, 0.2, JET, ghost=True), C(0.3, 2.2, -0.3, 0.2, 2.2, 0.2, WALNUT,
                                                                       ghost=True),
                  C(0.1, 2.2, 0.45, 0.2, 2.9, 0.2, IVORY, ghost=True), S(0.1, 5.0, 0.45, 0.5, 0.5, 0.5, GOLD,
                                                                         m="metal", ghost=True)],
              x, z1 - 1.8, G)
    for x in (-8.0, 8.0):
        stamp(b, _bust("#e8b83a", base=NIGHT_DEEP), x, z0 + 1.6, G)
    for x in (-21.0, -8.6, 8.6, 21.0):
        hang(b, _hat_lamp(3.4), x, C1, 35.4)
    wall_sign(b, "z+", z0 + 0.05, 0.0, G + 11.7, 12.0, 1.2, "NOTHING UP OUR SLEEVES", NIGHT_DEEP, GOLD)
    for x in (-5.2, 5.2):
        _sconce(b, "z-", z1 - 0.05, x, G + 8.2)
    room(b, "the hat check", 0.0, G, 35.0, [(-12.0, 34.0), (12.0, 36.0), (23.0, 39.0)], snap=True)


# ============================================================== the library
def _books(b: ArenaArea, face: str, at: float, u0: float, u1: float, y: float, h: float, d: float = 1.5,
           wood: str = WALNUT_DARK) -> None:
    """Bookcases along a wall face, five feet of books to a panel."""
    n = max(1, int(round((u1 - u0) / 5.2)))
    along_x = face[0] == "z"
    s = 1.0 if face[1] == "+" else -1.0
    lo, hi = sorted((at, at + s * d))
    if along_x:
        _bx(b, u0, u1, y, y + h, lo, hi, wood)
        _bx(b, u0 - 0.1, u1 + 0.1, y + h, y + h + 0.4, lo - (0.15 if s < 0 else 0), hi + (0.15 if s > 0 else 0),
            GOLD_DARK)
    else:
        _bx(b, lo, hi, y, y + h, u0, u1, wood)
        _bx(b, lo - (0.15 if s < 0 else 0), hi + (0.15 if s > 0 else 0), y + h, y + h + 0.4, u0 - 0.1, u1 + 0.1,
            GOLD_DARK)
    for k in range(n):
        a, c = u0 + (u1 - u0) * k / n, u0 + (u1 - u0) * (k + 1) / n
        b.box(_on(face, at + s * d, (a + c) / 2.0, y + h / 2.0 + 0.1, 0.04), [c - a - 0.5, h - 0.9, 0.08], "#7a4a2c",
              collide=False, decal="cab_books", r=[0.0, YAW[face], 0.0])


def _library(b: ArenaArea, walls: Walls) -> None:
    x0, x1, z0, z1 = WN
    green = "#1f7a4c"
    paint_room(b, walls, WN, G, C1, green)
    _coffers(b, WN, C1, [LIB_VOID, LIB_WELL], colour="#e8f4e0", size=7.4)
    paint_room(b, walls, WN, F1, C2, green)
    _coffers(b, WN, C2, colour="#e8f4e0")
    _tiles(b, WN, G, OAK, "cab_parquet", 7.5)
    for y, top in ((G, C1), (F1, C2)):
        _panelled(b, walls, WN, y, top, WALNUT, cornice=WALNUT)
    _carpet(b, (-52.4, -36.0, -17.0, 1.6), G, EMERALD)
    # the gallery's carpet
    for r in ((x0 + 0.6, x1 - 0.6, z0 + 0.6, LIB_VOID[2] - 1.0), (x0 + 0.6, LIB_VOID[0] - 1.0, LIB_VOID[2] - 1.0,
                                                                  LIB_VOID[3] + 1.0),
              (x0 + 0.6, x1 - 0.6, LIB_VOID[3] + 1.0, z1 - 0.6)):
        _carpet(b, r, F1, EMERALD, edge="")
    # ---- the books, both floors
    for y, h in ((G, 10.4), (F1, 9.4)):
        _books(b, "z+", z0 + 0.05, -51.4 if y == G else -51.4, -34.6, y, h)
        _books(b, "z-", z1 - 0.05, x0 + 0.1, -47.2, y, h)
        _books(b, "z-", z1 - 0.05, -39.0, -34.4 if y == G else -28.0, y, h)
    _books(b, "x+", x0 + 0.05, -21.6, -18.4, G, 10.4)
    _books(b, "x+", x0 + 0.05, 0.9, 4.4, F1, 9.4)
    # ---- the great window's four suits, over a window seat
    zc = -8.5
    _bx(b, x0 + 0.05, x0 + 2.2, G, G + 1.4, -16.4, -0.6, WALNUT)
    _bx(b, x0 + 0.05, x0 + 2.2, G + 1.4, G + 1.8, -16.2, -0.8, CRIMSON)
    for k, suit in enumerate(SUITS):
        zz = zc + (k - 1.5) * 4.1
        b.box([X0 + H, G + 14.8, zz], [0.12, 19.0, 3.7], ("#8a5ae0", "#ff5a6a", "#ffb04a", "#4ad08a")[k],
              material="glass",
              alpha=0.62, collide=False)
        for yy in (G + 9.0, G + 14.8, G + 20.6):
            _suit(b, suit, [X0 + H + 0.3, yy, zz], 2.6, "x+", GOLD, 0.2, "metal")
        _bx(b, X0 + 0.2, X0 + 1.0, G + 5.2, G + 24.2, zz - 2.15, zz - 1.95, GOLD_DARK, collide=False)
    for yy in (G + 11.9, G + 17.7):
        _bx(b, X0 + 0.2, X0 + 1.0, yy - 0.1, yy + 0.1, -16.6, -0.4, GOLD_DARK, collide=False)
    # ---- the reading tables, their green lamps
    for zz in (-12.4, -3.0):
        stamp(b, fx.table(8.0, 3.4, WALNUT, WALNUT_DARK), -44.0, zz, G)
        for dx in (-2.4, 2.4):
            stamp(b, [C(0, 0, 0, 0.9, 0.16, 0.9, GOLD, m="metal"), C(0, 0.16, 0, 0.16, 1.2, 0.16, GOLD, m="metal"),
                      B(0, 1.36, 0, 1.7, 0.5, 0.8, "#4aff9a", m="neon")], -44.0 + dx, zz, G + TABLE_TOP)
            b.box([-44.0 + dx * 0.4, G + TABLE_TOP + 0.12, zz + 0.4], [1.3, 0.24, 1.0],
                  CRIMSON if dx < 0 else "#2a62c8")
        for dx in (-2.2, 2.2):
            stamp(b, _chair(EMERALD, WALNUT_DARK), -44.0 + dx, zz + 2.7, G, 2)
            stamp(b, _chair(EMERALD, WALNUT_DARK), -44.0 + dx, zz - 2.7, G, 0)
    # the globe of the night sky, and a book as big as a door on its stand
    stamp(b, [C(0, 0, 0, 2.6, 0.5, 2.6, WALNUT_DARK), C(0, 0.5, 0, 0.5, 1.4, 0.5, GOLD, m="metal"),
              S(0, 1.7, 0, 3.4, 3.4, 3.4, "#2a3f9e", dec="cab_sky", wrap=True), M_TORUS(0, 3.2, 0, 1.95)], -54.6, 2.6,
          G)
    stamp(b, [B(0, 0, 0, 3.0, 2.6, 2.0, WALNUT_DARK), B(0, 2.6, 0.1, 5.2, 0.3, 3.4, CRIMSON_DARK),
              B(-1.25, 2.9, 0.1, 2.4, 0.3, 3.1, "#fbf4e0", dec="cab_spells", wrap=True), B(1.25, 2.9, 0.1, 2.4, 0.3,
                  3.1, "#fbf4e0")],
          -54.8, -19.6 + 3.2, G, 1)
    # ---- the ladder; two armchairs by the window upstairs
    for x in (-49.0, -47.2):
        b.box([x, G + 5.2, z0 + 2.7], [0.24, 10.4, 0.24], GOLD_DARK)
    for k in range(7):
        b.box([-48.1, G + 1.2 + k * 1.4, z0 + 2.7], [1.56, 0.2, 0.2], GOLD_DARK)
    for zz in (-11.0, -5.0):
        stamp(b, _armchair("#1c8f5c"), x0 + 2.0, zz, F1, 1)
    stamp(b, fx.table(2.4, 2.4, WALNUT, WALNUT_DARK), x0 + 1.8, -8.0, F1)
    hang(b, _lamp_ring(6.0, 4.4, 10), -43.0, C2, -8.0)
    rig(b, "cabinet_books", -43.0, G + 10.0, -8.0, n=7, r=8.0)
    # the case that turns: the way behind the shelves
    rig(b, "cabinet_turning", (-58.0 - 52.4) / 2.0, G, ZS, w=5.6, h=DOOR)
    room(b, "the library", -44.0, G, -7.6, [(-55.0, -13.0), (-36.0, 1.0), (-50.0, 3.0)], snap=True)
    room(b, "the library gallery", -43.0, F1, 2.6, [(-55.6, -19.6), (-31.0, -20.0)], snap=True)
    stair(b, (-30.6, G, LIB_STAIR[2] + 2.0), (-30.6, F1, LIB_STAIR[3] - 2.0))


# ============================================================ the card room
def _card_room(b: ArenaArea, walls: Walls) -> None:
    x0, x1, z0, z1 = WS
    paint_room(b, walls, WS, G, C1, "#b81c38")
    _panelled(b, walls, WS, G, C1, JET, cornice=IVORY)
    _coffers(b, WS, C1, colour=CRIMSON, decal="cab_back", size=8.0)
    # ---- the floor: twenty cards dealt face up on green baize
    covering(b, WS, G, "#0f6a3c")
    order = [("A", "spade"), ("K", "heart"), ("7", "club"), ("Q", "diamond"), ("10", "spade"),
             ("3", "heart"), ("J", "spade"), ("9", "diamond"), ("A", "heart"), ("5", "club"),
             ("Q", "spade"), ("8", "heart"), ("A", "club"), ("4", "diamond"), ("K", "club"),
             ("6", "diamond"), ("2", "club"), ("J", "heart"), ("K", "spade"), ("A", "diamond")]
    w, d = (x1 - x0) / 5.0, (z1 - z0) / 4.0
    for k, (rank, suit) in enumerate(order):
        cx, cz = x0 + w * (k % 5 + 0.5), z0 + d * (k // 5 + 0.5)
        part = b.box([cx, G + 0.08, cz], [w - 0.5, 0.06, d - 0.5], SUIT_INK[suit], collide=False,
                     decal="cab_c_" + rank)
        part["dw"] = 1
    # ---- three tables of baize, their chairs
    for tx, tz, k in ((-52.4, 13.4, 0), (-52.4, 36.2, 1), (-34.6, 23.4, 2)):
        stamp(b, _round_table(2.9, "#1a9a58"), tx, tz, G)
        for q, (dx, dz) in enumerate(((0, -4.0), (-4.0, 0), (0, 4.0), (4.0, 0))):
            stamp(b, _chair("#2a62c8" if k == 1 else CRIMSON, JET), tx + dx, tz + dz, G, q)
        for j in range(5):
            a = j * 1.3 + k
            b.box([tx + math.cos(a) * 1.7, G + 3.06, tz + math.sin(a) * 1.7], [0.62, 0.05, 0.9], WHITE, collide=False)
        for j in range(3):
            b.cyl([tx + 0.5 * j - 0.4, G + 3.14 + 0.1 * j, tz + 0.3], [0.5, 0.24 + 0.2 * j, 0.5], (CRIMSON, GOLD,
                NIGHT)[j], collide=False)
        rig(b, "cabinet_players", tx, G, tz, seed=k, seat=1.9, r=4.0)
        hang(b, _hat_lamp(1.9, band=(CRIMSON, EMERALD, GOLD)[k]), tx, C1, tz)
    # ---- the castle of cards that goes up all night, and comes down
    stamp(b, [B(0, 0, 0, 6.4, 0.5, 6.4, GOLD, m="metal"), B(0, 0.5, 0, 5.6, 1.9, 5.6, JET), B(0, 2.4, 0, 6.4, 0.4,
        6.4, GOLD, m="metal"),
              B(0, 2.8, 0, 6.0, 0.06, 6.0, "#1a9a58", ghost=True)], -44.4, 25.4, G)
    rig(b, "cabinet_castle", -44.4, G + 2.86, 25.4)
    # ---- the pack that shuffles itself, on a column by the door
    stamp(b, [C(0, 0, 0, 2.6, 0.4, 2.6, GOLD, m="metal"), C(0, 0.4, 0, 1.4, 2.6, 1.4, IVORY), C(0, 3.0, 0, 2.6, 0.3,
        2.6, GOLD, m="metal")],
          -36.0, 9.6, G)
    rig(b, "cabinet_selfshuffle", -36.0, G + 3.9, 9.6)
    # the cashier's window, in the corner; the big cards on the walls
    _bx(b, x0 + 0.05, x0 + 3.0, G, G + 3.2, 21.4, 28.2, WALNUT)
    _bx(b, x0 + 0.05, x0 + 3.2, G + 3.2, G + 3.5, 21.2, 28.4, GOLD, material="metal")
    for k in range(8):
        b.box([x0 + 2.8, G + 5.4, 21.7 + k * 0.89], [0.16, 3.8, 0.16], GOLD, material="metal")
    _bx(b, x0 + 2.5, x0 + 3.1, G + 7.3, G + 7.9, 21.2, 28.4, GOLD, material="metal")
    _card(b, "z-", z1 - 0.05, -44.8, G + 7.0, 6.6, "Q", "heart")
    for u, r_, s_ in ((-54.4, "K", "spade"), (-33.8, "J", "club")):
        _card(b, "z+", z0 + 0.05, u, G + 7.4, 6.0, r_, s_)
    _card(b, "x-", x1 - 0.05, 23.4, G + 7.4, 6.6, "A", "spade")
    room(b, "the card room", -43.6, G, 17.0, [(-56.0, 20.0), (-30.4, 40.0), (-43.0, 38.6), (-31.0, 8.6)], snap=True)


# ========================================================== the dining room
SEATS = [(39.9, 15.4 + 3.6 * k) for k in range(6)] + [(46.5, 15.4 + 3.6 * k) for k in range(6)]


def _dining(b: ArenaArea, walls: Walls) -> None:
    x0, x1, z0, z1 = ES
    paint_room(b, walls, ES, G, C1, "#6a2f9e")
    _panelled(b, walls, ES, G, C1, WALNUT, cornice=IVORY)
    _coffers(b, ES, C1)
    _tiles(b, ES, G, OAK, "cab_parquet", 7.5)
    _carpet(b, (34.6, 51.8, 11.6, 39.6), G, CRIMSON)
    # ---- the table, laid for thirteen
    _bx(b, 41.0, 45.4, G, G + 2.7, 13.2, 36.0, WHITE)
    _bx(b, 40.8, 45.6, G + 2.7, G + 3.0, 13.0, 36.2, WHITE)
    _gx(b, 42.4, 44.0, G + 3.0, G + 3.05, 13.0, 36.2, CRIMSON)
    for k, (x, z) in enumerate(SEATS):
        stamp(b, _chair("#e8b83a", JET), x, z, G, 1 if x < 43 else 3)
        px = 41.8 if x < 43 else 44.6
        b.cyl([px, G + 3.06, z], [1.3, 0.08, 1.3], "#dfe6f2", collide=False)
        b.cyl([px, G + 3.12, z], [0.9, 0.06, 0.9], GOLD, collide=False, material="metal")
        b.cyl([px + (0.5 if x < 43 else -0.5), G + 3.4, z + 0.9], [0.36, 0.8, 0.36],
              "#ff8a9a" if k % 2 else "#e8f4ff",
              collide=False, material="glass", alpha=0.7)
    # the thirteenth: the cat's, its chair a little taller than the rest
    stamp(b, [B(0, 0, 0, 2.6, 1.9, 2.4, JET), R(0, 1.9, 0, 2.4, 0.4, 2.2, CRIMSON), B(0, 1.9, -1.1, 2.6, 5.0, 0.3,
        JET),
              B(0, 6.9, -1.1, 3.0, 0.5, 0.4, GOLD, m="metal")], 43.2, 38.4, G, 2)
    rig(b, "cabinet_cat", 43.2, G + 2.3, 38.2, math.pi)
    b.cyl([43.2, G + 3.06, 35.2], [1.3, 0.08, 1.3], "#dfe6f2", collide=False)
    b.box([43.2, G + 3.14, 35.2], [0.9, 0.14, 0.4], "#c8d0dc", collide=False)
    # ---- what is on it: the roast that is not there when you look, candles
    for z in (18.6, 30.6):
        stamp(b, [C(0, 0, 0, 2.2, 0.14, 2.2, "#d8dee8", m="metal")], 43.2, z, G + 3.0)
    rig(b, "cabinet_cloche", 43.2, G + 3.14, 18.6, seed=0)
    rig(b, "cabinet_cloche", 43.2, G + 3.14, 30.6, seed=1)
    stamp(b, candelabra(GOLD), 43.2, 24.6, G + 3.0)
    rig(b, "cabinet_candles", 43.2, G + 8.4, 24.6, n=26, w=16.0, d=26.0)
    # ---- the fireplace, its fire blue
    fz = 24.8
    for s in (-1.0, 1.0):
        _bx(b, x1 - 2.4, x1 - 0.05, G, G + 6.0, min(fz + s * 2.4, fz + s * 4.0), max(fz + s * 2.4, fz + s * 4.0),
            IVORY)
    _bx(b, x1 - 2.4, x1 - 0.05, G + 4.6, G + 6.0, fz - 2.4, fz + 2.4, IVORY)
    _bx(b, x1 - 2.8, x1 - 0.05, G + 6.0, G + 6.5, fz - 4.5, fz + 4.5, GOLD, material="metal")
    _bx(b, x1 - 0.6, x1 - 0.05, G, G + 4.6, fz - 2.4, fz + 2.4, "#1a1420")
    _bx(b, x1 - 2.4, x1 - 0.6, G, G + 0.5, fz - 2.4, fz + 2.4, "#3a3040")
    b.cyl([x1 - 1.4, G + 0.8, fz], [0.6, 3.0, 0.6], WALNUT_DARK, collide=False, r=[math.pi / 2, 0, 0])
    rig(b, "cabinet_bluefire", x1 - 1.4, G + 0.9, fz)
    _picture(b, "x-", x1 - 0.05, fz, G + 9.4, 6.0, 4.6, "cab_portrait_b")
    # ---- the sideboards, the wine; the clock that strikes thirteen
    for z in (10.4, 39.6):
        stamp(b, [B(0, 0, 0, 6.4, 3.0, 2.2, WALNUT_DARK), B(0, 3.0, 0, 6.8, 0.3, 2.5, GOLD, m="metal"),
                  C(-1.8, 3.3, 0, 0.7, 1.5, 0.7, EMERALD_DARK), C(-0.6, 3.3, 0.2, 0.7, 1.5, 0.7, CRIMSON_DARK),
                  B(1.6, 3.3, 0, 2.0, 0.9, 1.2, "#f0a0b8"), B(1.6, 4.2, 0, 1.4, 0.6, 0.9, "#ffd0e0")], x1 - 1.4, z, G,
              3)
    stamp(b, [B(0, 0, 0, 2.6, 8.4, 1.6, WALNUT_DARK), B(0, 8.4, 0, 3.2, 0.5, 2.0, GOLD, m="metal"),
              B(0, 5.4, 0.82, 2.2, 2.2, 0.1, IVORY, ghost=True, dec="cab_clock13"), B(0, 0.8, 0.82, 1.6, 4.0, 0.06,
                  JET, ghost=True)],
          31.2, z1 - 0.9, G, 2)
    rig(b, "cabinet_pendulum", 31.2, G + 4.6, z1 - 1.78, math.pi, len=2.8)
    for z in (16.0, 33.2):
        hang(b, _lamp_ring(3.0, 1.9, 6), 43.2, C1, z)
    for z in (19.6, 27.4):
        _sconce(b, "x+", x0 + 0.05, z, G + 8.0)
    room(b, "the dining room", 36.6, G, 25.0, [(30.6, 21.0), (50.4, 17.0), (49.6, 36.0), (36.0, 40.4)], snap=True)


# ==================================================== the automaton parlour
def _automata(b: ArenaArea, walls: Walls) -> None:
    x0, x1, z0, z1 = EN
    paint_room(b, walls, EN, G, C1, "#17868c")
    _panelled(b, walls, EN, G, C1, WALNUT, cornice=GOLD)
    _coffers(b, EN, C1, colour="#dff4f0")
    _tiles(b, EN, G, IVORY, "cab_checker", 8.0)
    # ---- the round stage in the middle, and the clockwork bird on it
    cx, cz = 43.4, -11.0
    b.cyl([cx, G + 0.4, cz], [13.0, 0.8, 13.0], CRIMSON)
    b.cyl([cx, G + 0.72, cz], [13.3, 0.25, 13.3], GOLD, material="metal")
    b.cyl([cx, G + 1.4, cz], [5.0, 1.2, 5.0], WALNUT_DARK)
    b.cyl([cx, G + 2.1, cz], [5.6, 0.3, 5.6], GOLD, material="metal")
    rig(b, "cabinet_peacock", cx, G + 2.25, cz)
    # ---- four more round the walls, each on its own stand
    stamp(b, [B(0, 0, 0, 7.4, 0.8, 6.4, WALNUT_DARK), B(0, 0.8, 1.2, 5.4, 2.6, 2.6, WALNUT), B(0, 3.4, 1.2, 5.8, 0.24,
        3.0, GOLD, m="metal"),
              B(-1.4, 1.3, 2.52, 2.0, 1.6, 0.08, GOLD_DARK, ghost=True), B(1.4, 1.3, 2.52, 2.0, 1.6, 0.08, GOLD_DARK,
                                                                           ghost=True)],
          53.6, -24.4, G, 0)
    rig(b, "cabinet_cardplayer", 53.6, G + 0.8, -26.0, 0.0, top=2.84)
    stamp(b, [B(0, 0, 0, 5.4, 0.8, 5.0, WALNUT_DARK), B(0, 0.8, 1.0, 3.6, 2.0, 1.8, OAK), B(0, 2.8, 1.0, 3.9, 0.2,
        2.1, GOLD, m="metal")],
          54.6, 1.2, G, 3)
    rig(b, "cabinet_writer", 56.0, G + 0.8, 1.2, -math.pi / 2, top=2.2)
    # the fortune teller's booth
    stamp(b, [B(0, 0, 0, 5.4, 3.4, 4.0, CRIMSON), B(0, 3.4, 0, 5.8, 0.3, 4.4, GOLD, m="metal"), B(0, 3.7, -1.7, 5.0,
        5.6, 0.4, VIOLET_DARK),
              B(-2.4, 3.7, 0, 0.3, 5.6, 3.6, GOLD, m="metal"), B(2.4, 3.7, 0, 0.3, 5.6, 3.6, GOLD, m="metal"),
              B(0, 9.3, 0, 5.8, 1.2, 4.4, CRIMSON), B(0, 10.5, 0, 4.6, 0.4, 3.4, GOLD, m="metal"),
              B(0, 3.7, 1.72, 4.5, 5.6, 0.1, "#cfe8ff", m="glass", a=0.2)], 31.6, 2.4, G, 1)
    wall_sign(b, "x+", 33.8, 2.4, G + 9.9, 3.8, 0.9, "ASK MADAME TIK-TOK", CRIMSON_DARK, "#ffe08a")
    rig(b, "cabinet_fortune", 31.2, G + 3.7, 2.4, math.pi / 2)
    # the orchestrion: a whole band in a cupboard
    stamp(b, [B(0, 0, 0, 11.0, 3.0, 3.0, WALNUT_DARK), B(0, 3.0, -0.9, 11.0, 7.6, 1.2, "#8a2a4a"), B(0, 10.6, -0.4,
        11.6, 0.5, 2.4, GOLD, m="metal"),
              B(-5.3, 3.0, 0.4, 0.5, 7.6, 1.8, GOLD, m="metal"), B(5.3, 3.0, 0.4, 0.5, 7.6, 1.8, GOLD, m="metal"),
              B(0, 3.0, 0.2, 10.2, 0.3, 2.2, GOLD_DARK)] +
          [C(-3.6 + k * 0.9, 3.3, -0.1, 0.6, 2.4 + 0.5 * (4 - abs(k - 4)), 0.6, GOLD, m="metal") for k in range(9)],
          x0 + 1.6, -7.0, G, 1)
    rig(b, "cabinet_orchestrion", x0 + 2.2, G, -7.0, math.pi / 2)
    # ---- the wall of wheels they all run off
    rig(b, "cabinet_gears", 51.0, G + 8.6, z1 - 0.3, math.pi)
    _bx(b, 47.4, 57.6, G + 4.4, G + 12.0, z1 - 0.14, z1 - 0.06, NIGHT_DEEP, collide=False)
    for u, d in ((31.0, "cab_poster_dove"), (45.4, "cab_poster_vanish")):
        _picture(b, "z+", z0 + 0.05, u, G + 7.4, 4.4, 5.8, d)
    for x, z in ((36.0, -20.0), (51.0, -4.0)):
        hang(b, _lamp_ring(3.4, 2.4, 8), x, C1, z)
    room(b, "the automaton parlour", 36.0, G, -14.0, [(32.0, -26.0), (56.0, -8.0), (47.0, 3.0), (47.0, -26.6)],
         snap=True)


# =========================================================== the members' bar
def _bar(b: ArenaArea, walls: Walls) -> None:
    x0, x1, z0, z1 = FRONT
    y = F1
    paint_room(b, walls, FRONT, F1, C2, "#d9722c")
    _panelled(b, walls, FRONT, F1, C2, WALNUT, cornice=GOLD)
    _coffers(b, FRONT, C2, colour="#fbe4c0")
    _tiles(b, FRONT, F1, OAK, "cab_parquet", 7.5)
    _carpet(b, (x0 + 3.0, x1 - 3.0, 31.6, 36.4), F1, "#1c8f94")
    # ---- the long counter, brass foot rail, stools
    _bx(b, -9.4, 9.4, y, y + 3.2, 28.4, 30.2, WALNUT)
    _bx(b, -9.8, 9.8, y + 3.2, y + 3.5, 28.0, 30.8, JET)
    _bx(b, -9.8, 9.8, y + 3.0, y + 3.2, 28.2, 30.6, GOLD, material="metal")
    for k in range(6):
        cx = -7.75 + k * 3.1
        _suit(b, SUITS[k % 4], [cx, y + 1.6, 30.24], 1.7, "z+", GOLD, 0.12, "metal")
    for k in range(6):
        stamp(b, [C(0, 0, 0, 1.3, 0.2, 1.3, GOLD, m="metal"), C(0, 0.2, 0, 0.3, 2.0, 0.3, GOLD, m="metal"),
                  C(0, 2.2, 0, 1.6, 0.4, 1.6, CRIMSON)], -7.75 + k * 3.1, 32.2, F1)
    # behind it: a cupboard of bottles lit from behind
    _bx(b, -9.6, 9.6, y, y + 3.0, z0 + 0.06, z0 + 1.0, WALNUT_DARK)
    _bx(b, -9.6, 9.6, y + 3.0, y + 11.0, z0 + 0.06, z0 + 0.3, "#ffd890", material="neon", collide=False)
    for x in (-9.7, -3.3, 3.3, 9.7):
        _bx(b, x - 0.25, x + 0.25, y + 3.0, y + 11.0, z0 + 0.06, z0 + 1.2, WALNUT_DARK)
    for k in range(3):
        yy = y + 3.0 + k * 2.6
        _bx(b, -9.5, 9.5, yy, yy + 0.2, z0 + 0.3, z0 + 1.1, WALNUT)
        for j in range(17):
            x = -8.8 + j * 1.1
            if abs(abs(x) - 3.3) < 0.5:
                continue
            c = ("#2ad08a", "#ff6a4a", "#ffb82a", "#5a8aff", "#c86aff", "#ff5a9a", "#dff0ff")[(j * 3 + k * 5) % 7]
            h = 1.1 + 0.25 * ((j + k) % 3)
            b.cyl([x, yy + 0.2 + h / 2.0, z0 + 0.72], [0.5, h, 0.5], c, collide=False, material="glass", alpha=0.85)
            b.cyl([x, yy + 0.2 + h + 0.25, z0 + 0.72], [0.18, 0.5, 0.18], c, collide=False)
    _bx(b, -10.0, 10.0, y + 11.0, y + 11.4, z0 + 0.06, z0 + 1.3, GOLD, material="metal")
    wall_sign(b, "z+", z0 + 0.05, 0.0, y + 12.0, 12.0, 0.9, "WHAT YOU ARE HAVING HAS GONE", NIGHT_DEEP, GOLD)
    rig(b, "wd_npc", 1.2, F1, 27.0, 0.0, act="shake", look="barman", top=3.5, seed=2)
    rig(b, "cabinet_invisible", 7.75, F1, 32.2, math.pi, seat=2.6, top=3.5)
    # ---- tables by the windows, a card trick at one of them
    for tx in (-22.4, 0.0, 22.4):
        stamp(b, _round_table(2.2, JET, GOLD), tx, 39.2, F1)
        for q, (dx, dz) in ((1, (-3.3, 0)), (3, (3.3, 0))):
            stamp(b, _chair("#1c8f94", GOLD_DARK), tx + dx, 39.2 + dz, F1, q)
        stamp(b, candelabra(GOLD), tx, 39.2, F1 + 3.0)
    rig(b, "cabinet_fan", -22.4, F1 + 3.1, 39.2, seed=1)
    for x in (-13.6, 13.6):
        hang(b, _hat_lamp(2.6, "#ffcf8a", "#1c8f94"), x, C2, 36.0)
    hang(b, _lamp_ring(3.2, 2.8, 8), 0.0, C2, 35.6)
    for u in (-8.2, 8.2):
        _picture(b, "z-", z1 - 0.05, u, y + 7.0, 3.6, 4.8, "cab_portrait_a" if u < 0 else "cab_portrait_c")
    # the upright, playing by itself
    stamp(b, [B(0, 0, 0, 5.6, 4.6, 2.0, JET), B(0, 2.8, 1.3, 5.0, 0.3, 1.0, IVORY), B(0, 4.6, 0, 5.9, 0.3, 2.3, GOLD,
        m="metal"),
              B(0, 0, 3.0, 3.0, 1.5, 1.4, CRIMSON)], 22.6, z0 + 1.2, F1)
    rig(b, "cabinet_pianola", 22.6, F1 + 3.1, z0 + 2.5)
    room(b, "the members' bar", 0.0, F1, 34.6, [(-23.0, 33.4), (24.0, 34.6), (-14.0, 40.4), (13.6, 32.0)], snap=True)
    room(b, "the balcony on the wand", 0.0, F1, 48.4, [(-20.0, 48.0), (20.0, 48.4)], snap=True)


# =========================================================== the seance room
def _seance(b: ArenaArea, walls: Walls) -> None:
    x0, x1, z0, z1 = WS
    y = F1
    paint_room(b, walls, WS, F1, C2, "#4a2a9a")
    _panelled(b, walls, WS, F1, C2, VIOLET_DARK, cornice=GOLD)
    # the ceiling: a night sky with a moon in it
    _coffers(b, WS, C2, colour="#1c2a78", decal="cab_sky", size=10.5)
    _tiles(b, WS, F1, OAK, "cab_parquet", 7.5)
    b.cyl([-43.2, F1 + 0.06, 24.8], [19.0, 0.1, 19.0], GOLD, collide=False)
    b.cyl([-43.2, F1 + 0.1, 24.8], [18.0, 0.1, 18.0], VIOLET, collide=False)
    b.cyl([-43.2, F1 + 0.14, 24.8], [11.0, 0.1, 11.0], NIGHT_DEEP, collide=False)
    # ---- the table: it has opinions
    stamp(b, [C(0, 0, 0, 3.6, 0.4, 3.6, WALNUT_DARK), C(0, 0.4, 0, 1.2, 2.2, 1.2, WALNUT_DARK)], -43.2, 24.8, F1)
    b.cyl([-43.2, F1 + 2.8, 24.8], [7.4, 0.5, 7.4], VIOLET_DARK, alpha=0.0)
    # (the seven sit so as to leave a way through to the cabinet)
    turn = math.pi / 2.0 - 6.0 * math.pi / 7.0
    rig(b, "cabinet_seance", -43.2, F1, 24.8, n=7, r=5.9, top=3.0, turn=round(turn, 4))
    for k in range(7):
        a = turn + k * 2.0 * math.pi / 7.0
        x, z = -43.2 + math.sin(a) * 5.9, 24.8 + math.cos(a) * 5.9
        b.box([x, F1 + 0.95, z], [1.7, 1.9, 1.7], JET)
    # ---- drapes in the corners, tied back with gold
    for x, z in ((x0 + 1.0, z0 + 1.0), (x0 + 1.0, z1 - 1.0), (x1 - 1.0, z1 - 1.0), (x1 - 1.0, z0 + 1.0)):
        b.add("rbox", [x, F1 + 6.6, z], [2.0, 13.0, 2.0], "#7a3ac8")
        b.box([x, F1 + 5.4, z], [2.2, 0.5, 2.2], GOLD, collide=False, material="metal")
    # ---- the slate that writes, on the north wall; planchettes, the trumpet
    _picture(b, "z+", z0 + 0.05, -53.0, F1 + 6.8, 6.0, 4.2, "", "#22302a", frame=WALNUT)
    rig(b, "cabinet_slate", -53.0, F1 + 6.8, z0 + 0.18, w=6.0, h=4.2)
    stamp(b, [B(0, 0, 0, 7.0, 3.0, 2.4, VIOLET_DARK), B(0, 3.0, 0, 7.4, 0.3, 2.8, GOLD, m="metal"),
              S(0, 3.5, 0, 1.9, 1.9, 1.9, "#a8ffe8", m="neon"), C(0, 3.3, 0, 1.3, 0.3, 1.3, GOLD, m="metal"),
              C(-2.4, 3.3, 0, 0.5, 1.5, 0.5, IVORY), K(-2.4, 4.8, 0, 0.4, 0.8, 0.4, "#a8ffe8", m="neon", ghost=True),
              C(2.4, 3.3, 0, 0.5, 1.1, 0.5, IVORY), K(2.4, 4.4, 0, 0.4, 0.8, 0.4, "#a8ffe8", m="neon", ghost=True)],
          -34.4, z0 + 1.5, F1)
    rig(b, "cabinet_floaters", -43.2, F1 + 9.0, 24.8, r=6.4)
    # ---- the medium's couch, a cabinet with its curtains drawn (don't)
    stamp(b, _sofa("#c83a8a", 7.0), -34.0, z1 - 1.7, F1, 2)
    stamp(b, [B(0, 0, 0, 5.4, 0.4, 4.0, GOLD_DARK), B(-2.5, 0.4, 0, 0.4, 9.0, 3.6, JET), B(2.5, 0.4, 0, 0.4, 9.0, 3.6,
        JET),
              B(0, 0.4, -1.6, 4.6, 9.0, 0.4, JET), B(0, 9.4, 0, 5.8, 0.7, 4.4, GOLD, m="metal"),
              B(0, 0.4, 1.5, 4.6, 9.0, 0.3, CRIMSON_DARK)], -31.2, 24.0, F1, 3)
    rig(b, "cabinet_curtains", -33.0, F1 + 0.4, 24.0, -math.pi / 2, w=4.6, h=9.0)
    _cabinet(b, -55.2, 24.8, F1, "x+", "spade", "spade_up", step=5.4)
    _picture(b, "z-", z1 - 0.05, -44.8, F1 + 7.0, 4.4, 5.4, "cab_portrait_b")
    room(b, "the seance room", -36.4, F1, 31.4, [(-54.0, 12.4), (-54.0, 39.0), (-32.0, 13.6), (-46.0, 38.6)],
         snap=True)


# ================================================== the upside-down parlour
def _upside_down(b: ArenaArea, walls: Walls) -> None:
    """Everything in it is where it ought to be, on the ceiling."""
    x0, x1, z0, z1 = ES
    fl, top = F1, C2
    paint_room(b, walls, ES, F1, C2, "#f29ab8")
    # the skirting and the dado run round under the ceiling, the cornice
    # round the floor
    _bands(b, walls, ES, F1, C2,
           [(fl, fl + 0.5, 0.6, IVORY, ""), (fl + 0.5, fl + 1.2, 0.3, IVORY, ""),
            (top - 0.7, top - 0.06, 0.3, WALNUT_DARK, ""), (top - 3.3, top - 0.7, 0.16, WALNUT, ""),
            (top - 3.7, top - 3.3, 0.36, GOLD, "metal")])
    covering(b, ES, fl, "#fbf3e4")
    x_, z_ = 42.4, 25.4
    # ---- the floor is the ceiling: a rose of plaster, the chandelier growing up out of it
    b.cyl([x_, fl + 0.1, z_], [11.0, 0.12, 11.0], "#f3e2c4", collide=False)
    b.cyl([x_, fl + 0.14, z_], [9.6, 0.14, 9.6], IVORY, collide=False)
    for k in range(12):
        a = k * math.pi / 6.0
        b.add("sph", [x_ + math.sin(a) * 4.2, fl + 0.24, z_ + math.cos(a) * 4.2], [1.1, 0.4, 1.1], GOLD,
              collide=False, material="metal")
    stamp(b, [C(0, 0, 0, 2.4, 0.6, 2.4, GOLD, m="metal"), C(0, 0.6, 0, 0.5, 5.0, 0.5, GOLD, m="metal"),
              S(0, 5.2, 0, 1.6, 1.6, 1.6, GOLD, m="metal")], x_, z_, fl)
    b.add("torus", [x_, fl + 6.0, z_], [9.0, 0.7, 9.0], GOLD, collide=False, material="metal")
    for k in range(8):
        a = k * math.pi / 4.0
        px, pz = x_ + math.sin(a) * 3.6, z_ + math.cos(a) * 3.6
        b.cyl([px, fl + 6.0, pz], [0.34, 0.8, 0.34], IVORY, collide=False)
        b.cone([px, fl + 5.3, pz], [0.4, 0.7, 0.4], LAMP, collide=False, material="neon", r=[math.pi, 0, 0])
    for w, d in ((7.4, 0.24), (0.24, 7.4)):
        b.box([x_, fl + 6.0, z_], [w, 0.2 if w > 1 else 0.18, d], GOLD, collide=False, material="metal")
    # ---- and the ceiling is the floor: boards, a rug, the furniture on it
    _coffers(b, ES, top, colour=OAK, decal="cab_parquet", size=7.5)
    _gx(b, 33.0, 51.0, top - 0.14, top - 0.04, 14.0, 36.0, GOLD)
    _gx(b, 33.6, 50.4, top - 0.2, top - 0.1, 14.6, 35.4, "#2a62c8")

    def hung(parts: Sequence, x: float, z: float, q: int = 0) -> None:
        """Furniture stamped the other way up."""
        flipped = []
        for part in parts:
            p = dict(part)
            p["p"] = [part["p"][0], -part["p"][1], part["p"][2]]
            p["ghost"] = 1
            flipped.append(p)
        stamp(b, flipped, x, z, top - 0.2, q)
    hung(_round_table(2.6, WHITE, GOLD), 48.4, 20.4)
    for q, (dx, dz) in enumerate(((0, -4.2), (-4.2, 0), (0, 4.2), (4.2, 0))):
        hung(_chair("#e8743a", WALNUT_DARK), 48.4 + dx, 20.4 + dz, q)
    hung(_armchair("#2aa84a"), 35.6, 32.6, 1)
    hung(_sofa("#c83a5a", 7.4), 38.6, 16.4, 0)
    hung(_palm("#2aa84a"), 34.6, 27.0)
    hung([B(0, 0, 0, 5.6, 3.2, 1.8, WALNUT), B(0, 3.2, 0, 5.9, 0.2, 2.0, GOLD, m="metal"), C(-1.6, 3.4, 0, 0.8, 1.6,
        0.8, "#2a62c8"),
          C(1.5, 3.4, 0, 1.0, 1.0, 1.0, "#e8b83a")], 49.4, 32.0, 3)
    rig(b, "cabinet_sleeper", 35.6, top - 0.2, 32.6, math.pi / 2, seat=1.8)
    rig(b, "cabinet_upcat", 38.6, top - 1.9, 16.6)
    # the pictures hang the wrong way up, of course; so does the door
    for face, at, u, w, h, d in (("z-", z1 - 0.05, 44.8, 4.6, 5.8, "cab_portrait_a"), ("x+", x0 + 0.05, 23.4, 6.0,
        4.6, "cab_poster_saw"),
                                 ("z+", z0 + 0.05, 34.0, 4.6, 5.8, "cab_portrait_c"), ("z+", z0 + 0.05, 52.4, 4.6,
                                     5.8, "cab_empty")):
        yaw = YAW[face]
        b.box(_on(face, at, u, fl + 5.6, 0.015), [w + 0.7, h + 0.7, 0.04], GOLD, collide=False, material="metal",
              r=[0, yaw, 0])
        b.box(_on(face, at, u, fl + 5.6, 0.05), [w, h, 0.08], "#f2f0ea", collide=False, decal=d, r=[0, yaw, math.pi])
    _cabinet(b, 55.2, 24.8, F1, "x-", "diamond", "diamond_up")
    # a flight of steps to nowhere, coming down out of the skirting
    for k in range(5):
        b.box([x1 - 1.4 - 0.0, top - 0.6 - k * 1.1, 38.8 - k * 1.2], [2.6, 1.1, 1.2], CRIMSON, collide=False)
    room(b, "the upside-down parlour", 35.6, F1, 19.0, [(33.0, 38.6), (52.0, 12.0), (50.4, 38.4), (31.6, 27.6)],
         snap=True)


# ============================================================= the flea circus
def _flea_circus(b: ArenaArea, walls: Walls) -> None:
    x0, x1, z0, z1 = EN
    y = F1
    paint_room(b, walls, EN, F1, C2, "#f2b030")
    _panelled(b, walls, EN, F1, C2, CRIMSON, cornice=CRIMSON)
    covering(b, EN, F1, "#2f9a4a")
    _carpet(b, (x0 + 0.6, x1 - 0.6, z0 + 0.6, z1 - 0.6), F1, "#d8a850", edge=CRIMSON, w=0.8)
    # ---- a tent's roof, its stripes running up to the pole
    cx, cz = 43.2, -11.6
    rx, rz, yy = (x1 - x0) / 2.0 - 0.2, (z1 - z0) / 2.0 - 0.2, C2 - 0.12
    for k in range(6):
        t0, t1 = k / 6.0, (k + 1) / 6.0
        a = (cx - rx * (1 - t0), cx + rx * (1 - t0), cz - rz * (1 - t0), cz + rz * (1 - t0))
        c = (cx - rx * (1 - t1), cx + rx * (1 - t1), cz - rz * (1 - t1), cz + rz * (1 - t1))
        for r in carve(a, [c]):
            _gx(b, r[0], r[1], yy - 0.25 * (5 - k) - 0.1, yy, r[2], r[3], CRIMSON if k % 2 == 0 else IVORY)
    # ---- the ring: a table as big as a room, the big top on it
    b.cyl([cx, y + 1.5, cz], [11.0, 3.0, 11.0], "#2a62c8")
    for k in range(12):
        a = k * math.pi / 6.0
        b.add("star", [cx + math.sin(a) * 5.56, y + 1.6, cz + math.cos(a) * 5.56], [1.5, 1.5, 0.16], GOLD,
              collide=False,
              material="metal", r=[0.0, a, 0.0])
    b.cyl([cx, y + 3.1, cz], [11.6, 0.3, 11.6], GOLD, material="metal")
    b.cyl([cx, y + 3.28, cz], [10.8, 0.1, 10.8], "#e8c070", collide=False)
    b.add("torus", [cx, y + 3.4, cz], [9.0, 0.9, 9.0], CRIMSON, collide=False)
    rig(b, "cabinet_fleas", cx, y + 3.35, cz)
    # ---- the glass to see them by, held over it in a white glove
    gx = cx + 3.6
    b.box([gx + 6.2, y + 9.8, cz + 0.4], [9.0, 1.6, 1.6], JET, collide=False)
    b.box([gx + 2.6, y + 9.8, cz + 0.4], [1.4, 2.2, 2.2], WHITE, collide=False)
    b.add("rbox", [gx + 1.0, y + 9.8, cz + 0.4], [2.2, 2.0, 2.4], WHITE, collide=False)
    for k in range(3):
        b.add("rbox", [gx + 0.3, y + 10.5 - k * 0.7, cz + 1.5], [2.0, 0.66, 0.8], WHITE, collide=False)
    b.cyl([cx + 3.2, y + 9.8, cz + 0.4], [0.7, 2.6, 0.7], GOLD, collide=False, material="metal", r=[0, 0,
        math.pi / 2])
    b.add("torus", [cx, y + 9.8, cz + 0.4], [6.6, 1.0, 6.6], GOLD, collide=False, material="metal", r=[math.pi / 2, 0,
        0])
    b.cyl([cx, y + 9.8, cz + 0.4], [5.1, 0.16, 5.1], "#d8f4ff", collide=False, material="glass", alpha=0.3,
          r=[math.pi / 2, 0, 0])
    rig(b, "cabinet_lens", cx, y + 9.8, cz + 0.4, r=2.5)
    # ---- the best seats: benches on all four sides
    for bx_, bz, q in ((cx, 0.0, 2), (cx, -23.4, 0), (32.6, cz + 0.4, 1)):
        stamp(b, [B(0, 0, 0, 9.0, 1.5, 1.8, CRIMSON), B(0, 1.5, 0, 9.4, 0.3, 2.1, GOLD_DARK),
                  B(0, 1.8, -0.9, 9.4, 1.9, 0.3, CRIMSON)], bx_, bz, F1, q)
    # ---- the ticket booth, the posters, bunting
    stamp(b, [B(0, 0, 0, 4.2, 3.2, 3.4, IVORY), B(0, 3.2, 0, 4.6, 0.3, 3.8, CRIMSON), B(-1.9, 3.5, 0, 0.3, 4.6, 3.0,
        GOLD, m="metal"),
              B(1.9, 3.5, 0, 0.3, 4.6, 3.0, GOLD, m="metal"), B(0, 8.1, 0, 5.0, 0.6, 4.2, CRIMSON), K(0, 8.7, 0, 4.4,
                  2.2, 3.8, IVORY)],
          55.6, 2.6, F1, 3)
    wall_sign(b, "x-", 53.9, 2.6, F1 + 1.8, 3.2, 1.7, "FLEAS ONE PENNY DOGS HALF PRICE", CRIMSON_DARK, "#ffe08a")
    for u, d in ((31.0, "cab_poster_flea"), (45.0, "cab_poster_strong"), (54.0, "cab_poster_flea")):
        _picture(b, "z+", z0 + 0.05, u, F1 + 7.4, 4.2, 5.6, d)
    _picture(b, "z-", z1 - 0.05, 34.0, F1 + 7.4, 4.2, 5.6, "cab_poster_strong")
    room(b, "the flea circus", 36.0, F1, -3.4, [(56.0, -24.0), (32.0, -25.6), (54.0, -7.0), (47.4, 2.6)], snap=True)


# ========================================================== the wand workshop
def _workshop(b: ArenaArea, walls: Walls) -> None:
    x0, x1, z0, z1 = WS
    y = F2
    paint_room(b, walls, WS, F2, C3, "#e09a3e")
    _panelled(b, walls, WS, F2, C3, WALNUT, trim=WALNUT_DARK, cornice=WALNUT)
    _tiles(b, WS, F2, OAK, "planks", 12.0)
    ceiling(b, WS, C3, "#f3dcae")
    for z in (14.0, 24.0, 34.0):
        _bx(b, x0, x1, C3 - 1.0, C3 - 0.04, z - 0.7, z + 0.7, WALNUT, collide=False)
    # ---- the big one they are making, on its trestles
    for z in (16.6, 32.0):
        stamp(b, [B(-1.5, 0, 0, 0.5, 2.8, 0.6, WALNUT_DARK), B(1.5, 0, 0, 0.5, 2.8, 0.6, WALNUT_DARK), B(0, 2.6, 0,
            4.0, 0.5, 0.9, WALNUT)],
              -43.2, z, F2)
    q = [math.pi / 2.0, 0.0, 0.0]
    b.cyl([-43.2, y + 4.2, 24.0], [2.2, 17.0, 2.2], JET, collide=False, r=q)
    b.cyl([-43.2, y + 4.2, 34.2], [2.3, 3.6, 2.3], IVORY, collide=False, r=q)
    b.cyl([-43.2, y + 4.2, 14.0], [2.3, 3.4, 2.3], "#caa46a", collide=False, r=q)
    _wall_off(b, -44.3, -42.1, y + 3.1, y + 5.3, 12.4, 36.0)
    rig(b, "cabinet_polish", -40.6, F2, 24.0, -math.pi / 2, len=15.0)
    # ---- the lathe, along the west wall, and what comes off it
    stamp(b, [B(-4.4, 0, 0, 0.8, 3.0, 2.2, IRON), B(4.4, 0, 0, 0.8, 3.0, 2.2, IRON), B(0, 3.0, 0, 10.4, 0.5, 2.4,
        "#3a6a8a", m="metal"),
              B(-4.2, 3.5, 0, 1.6, 1.8, 1.8, "#3a6a8a", m="metal"), B(4.4, 3.5, 0, 0.9, 1.4, 1.2, "#3a6a8a",
                                                                      m="metal")],
          x0 + 1.6, 25.0, F2, 1)
    rig(b, "cabinet_lathe", x0 + 1.6, F2 + 4.4, 25.0, math.pi / 2)
    # ---- racks of finished wands all along the north wall
    _bx(b, -57.6, -47.6, y, y + 10.4, z0 + 0.06, z0 + 0.5, WALNUT_DARK)
    for k in range(3):
        yy = y + 3.0 + k * 3.2
        _bx(b, -57.4, -47.8, yy, yy + 0.3, z0 + 0.5, z0 + 1.3, WALNUT)
        for j in range(12):
            x = -57.0 + j * 0.8
            c = (JET, CRIMSON, "#2a62c8", EMERALD, VIOLET, JET)[(j + k * 2) % 6]
            b.box([x, yy + 1.4, z0 + 0.92], [0.22, 2.2, 0.22], c, collide=False)
            b.box([x, yy + 2.7, z0 + 0.92], [0.26, 0.4, 0.26], IVORY, collide=False)
            b.box([x, yy + 0.4, z0 + 0.92], [0.26, 0.2, 0.26], IVORY, collide=False)
    # ---- the testing range: a target with a hat on it, scorched
    stamp(b, [B(0, 0, 0, 0.5, 4.4, 0.5, WALNUT_DARK), B(0, 0, 0, 3.0, 0.3, 3.0, WALNUT_DARK)], -32.2, 40.0, F2)
    for k, (r, c) in enumerate(((2.3, WHITE), (1.7, CRIMSON), (1.1, WHITE), (0.5, CRIMSON))):
        b.cyl([-32.2, y + 5.8, 39.8 - 0.12 * k], [r * 2, 0.3, r * 2], c, collide=(k == 0), r=q if k else [math.pi / 2,
            0, 0])
    _hat(b, -32.2, 40.0, y + 8.1, 0.9, 1.7)
    rig(b, "cabinet_zap", -32.2, F2 + 5.8, 39.4, seed=0, from_p=[-32.2, F2 + 4.6, 20.4])
    stamp(b, [C(0, 0, 0, 1.6, 0.3, 1.6, WALNUT_DARK), C(0, 0.3, 0, 0.4, 4.0, 0.4, WALNUT_DARK), B(0, 4.2, 0, 1.0, 0.6,
        1.4, GOLD, m="metal")],
          -32.2, 19.6, F2)
    # ---- barrels: stars, sparks, dust; the bench with a pot that stirs itself
    for k, (x, z, c) in enumerate(((-56.4, 14.6, "#ffe08a"), (-53.4, 15.8, "#8affc0"), (-56.6, 17.8, "#c8a0ff"))):
        stamp(b, [C(0, 0, 0, 2.5, 3.0, 2.5, WALNUT), C(0, 0.5, 0, 2.6, 0.3, 2.6, GOLD_DARK, m="metal"), C(0, 2.2, 0,
            2.6, 0.3, 2.6, GOLD_DARK, m="metal"),
                  C(0, 3.0, 0, 2.1, 0.1, 2.1, c, m="neon", ghost=True)], x, z, F2)
        rig(b, "cabinet_dust", x, F2 + 3.1, z, colour=c, seed=k)
    stamp(b, fx.table(8.0, 3.0, WALNUT, WALNUT_DARK), -53.4, 40.4, F2)
    stamp(b, [C(0, 0, 0, 2.0, 1.5, 2.0, IRON), C(0, 1.4, 0, 1.7, 0.12, 1.7, "#5affc8", m="neon", ghost=True)], -55.2,
          40.4, F2 + TABLE_TOP)
    rig(b, "cabinet_stirrer", -55.2, F2 + TABLE_TOP + 1.5, 40.4)
    for dx in (0.6, 1.7, 2.8):
        b.cyl([-53.4 + dx, y + TABLE_TOP + 0.4, 40.6], [0.7, 0.8, 0.7], ("#ff6a4a", "#5a8aff",
                                                                         "#ffd24a")[int(dx) % 3], collide=False,
              material="glass", alpha=0.85)
    hang(b, _hat_lamp(2.6, LAMP, "#e8743a"), -52.0, C3, 24.0)
    hang(b, _hat_lamp(2.6, LAMP, "#e8743a"), -34.6, C3, 26.0)
    room(b, "the wand workshop", -36.6, F2, 27.0, [(-49.0, 20.6), (-49.4, 36.4), (-36.0, 12.0), (-30.4, 34.4)],
         snap=True)


# ================================================================ the wardrobe
def _wardrobe(b: ArenaArea, walls: Walls) -> None:
    """Every robe, cape and trick coat the club ever owned, on rails to
    get lost among."""
    x0, x1, z0, z1 = WN
    y = F2
    paint_room(b, walls, WN, F2, C3, "#2f8fd0")
    _panelled(b, walls, WN, F2, C3, IVORY, cornice=GOLD)
    _coffers(b, WN, C3, colour="#e4f2ff")
    covering(b, WN, F2, "#c8a878")
    _carpet(b, (x0 + 0.8, x1 - 0.8, z0 + 0.8, z1 - 0.8), F2, "#d84a7a", edge=GOLD)
    dyes = [CRIMSON, "#2a3fb0", EMERALD, GOLD, VIOLET, "#e8743a", JET, "#1c8f94", "#f2f0ea", "#c83a8a"]
    for row, (rx, rz) in enumerate(((-51.6, -17.6), (-51.6, -10.8), (-51.6, -4.0), (-37.4, -10.8), (-37.4, -4.0))):
        half = 5.2
        for s in (-1.0, 1.0):
            b.cyl([rx + s * (half + 0.3), y + 3.6, rz], [0.4, 7.2, 0.4], GOLD, material="metal")
        b.cyl([rx, y + 7.0, rz], [0.3, half * 2 + 0.6, 0.3], GOLD, collide=False, material="metal", r=[0, 0,
            math.pi / 2])
        n = 9
        for k in range(n):
            x = rx - half + (k + 0.5) * half * 2 / n
            if (row * 5 + k) % 8 == 6:
                continue
            c = dyes[(row * 3 + k * 7) % len(dyes)]
            h = 4.6 + 0.35 * ((k + row) % 3)
            b.add("rbox", [x, y + 6.6 - h / 2.0, rz], [0.86, h, 2.5], c)
            b.box([x, y + 6.72, rz], [0.12, 0.5, 0.5], IRON, collide=False)
            if (k + row) % 3 == 0:
                b.add("star", [x, y + 4.6, rz + 1.32], [0.6, 0.6, 0.1], GOLD if c != GOLD else CRIMSON, collide=False,
                      material="metal")
            else:
                b.box([x, y + 6.6 - h + 0.3, rz], [0.9, 0.4, 2.56], GOLD_DARK if c != GOLD else CRIMSON_DARK,
                      collide=False)
    # ---- trunks, hat boxes, two dummies dressed for the second act
    for x, z, c in ((-56.6, -20.8, WALNUT), (-52.6, -21.0, "#2a62c8"), (-31.0, 3.2, CRIMSON), (-56.8, 3.6, EMERALD)):
        stamp(b, [B(0, 0, 0, 3.6, 2.2, 2.4, c), B(0, 2.2, 0, 3.8, 0.5, 2.6, c), B(-1.2, 0, 1.22, 0.3, 2.6, 0.06, GOLD,
                                                                                  ghost=True),
                  B(1.2, 0, 1.22, 0.3, 2.6, 0.06, GOLD, ghost=True), B(0, 1.7, 1.26, 0.7, 0.7, 0.12, GOLD, m="metal",
                                                                       ghost=True)], x, z, F2)
    for x, z, c in ((-40.6, -19.6, CRIMSON), (-44.2, -20.6, "#2a3fb0")):
        stamp(b, [C(0, 0, 0, 2.0, 0.3, 2.0, WALNUT_DARK), C(0, 0.3, 0, 0.4, 2.6, 0.4, WALNUT_DARK), K(0, 1.2, 0, 3.0,
            2.8, 2.6, c),
                  R(0, 3.6, 0, 2.0, 2.0, 1.1, c), C(0, 5.6, 0, 0.7, 0.6, 0.7, IVORY)], x, z, F2)
    rig(b, "cabinet_cape", -44.6, F2 + 8.0, -7.4, r=5.0)
    stamp(b, [B(0, 0, 0, 5.0, 9.0, 2.6, WALNUT_DARK), B(-1.25, 0.6, 1.32, 2.2, 7.8, 0.08, WALNUT, ghost=True),
              B(1.25, 0.6, 1.32, 2.2, 7.8, 0.08, WALNUT, ghost=True), B(0, 9.0, 0, 5.4, 0.5, 3.0, GOLD, m="metal")],
          -36.6, z1 - 1.5, F2, 2)
    room(b, "the wardrobe", -44.4, F2, -14.2, [(-33.0, -14.0), (-55.0, 1.0), (-44.6, 3.0), (-31.4, -7.4)], snap=True)


# ========================================================= the cabinet gallery
def _gallery(b: ArenaArea, walls: Walls, rng: random.Random) -> None:
    """A museum of ways to be somewhere else, over the auditorium."""
    area = (PASS_W[0], PASS_E[1], AUD[2], ZB - H)
    x0, x1, z0, z1 = area
    y = F2
    paint_room(b, walls, area, F2, C3, "#2446b8")
    _panelled(b, walls, area, F2, C3, CRIMSON, cornice=GOLD)
    _coffers(b, area, C3, colour="#f4ecff")
    _tiles(b, area, F2, IVORY, "cab_marble", 9.4)
    _carpet(b, (x0 + 8.0, x1 - 8.0, -49.8, -45.2), F2, CRIMSON)
    _carpet(b, (-3.0, 3.0, -45.2, z1 - 0.6), F2, CRIMSON)
    _cabinet(b, -37.6, -54.0, F2, "x+", "heart", "heart_up")
    # ---- the exhibits, down both sides of the carpet
    def rope(x: float, z: float) -> None:
        stamp(b, [C(0, 0, 0, 1.0, 0.2, 1.0, GOLD, m="metal"), C(0, 0.2, 0, 0.3, 2.7, 0.3, GOLD, m="metal"), S(0, 2.9,
            0, 0.6, 0.6, 0.6, GOLD, m="metal")], x, z, F2)
    # the sword cabinet
    stamp(b, [B(0, 0, 0, 5.2, 0.6, 5.2, GOLD_DARK), B(0, 0.6, 0, 4.0, 6.4, 4.0, EMERALD), B(0, 7.0, 0, 4.4, 0.5, 4.4,
        GOLD, m="metal")], -22.0, -57.6, F2)
    for k, (yy, dz) in enumerate(((2.2, -1.0), (3.6, 0.6), (5.0, -0.3), (6.0, 1.1))):
        s = 1 if k % 2 else -1
        tilt = [0.0, 0.0, 0.22 * s]
        b.box([-22.0, y + yy, -57.6 + dz], [9.4, 0.12, 0.4], "#dfe6f2", collide=False, material="metal", r=tilt)
        b.box([-22.0 + s * -4.6, y + yy - 1.02, -57.6 + dz], [0.3, 0.5, 1.6], GOLD, collide=False, material="metal",
              r=tilt)
    # the box, sawn, and the assistant in it, both ends well
    rig(b, "cabinet_sawn", -8.0, F2, -57.4)
    for s in (-1.0, 1.0):
        stamp(b, [B(0, 0, 0, 3.4, 2.4, 2.2, IRON), B(0, 2.4, 0, 3.9, 0.3, 2.8, GOLD, m="metal")], -8.0 + s * 2.9,
              -57.4, F2)
        _wall_off(b, -8.0 + s * 2.9 - 1.9, -8.0 + s * 2.9 + 1.9, y + 2.7, y + 5.2, -58.7, -56.1)
    # the zig-zag: a cupboard with its middle somewhere else
    stamp(b, [B(0, 0, 0, 4.8, 0.6, 4.4, GOLD_DARK), B(0, 0.6, 0, 3.6, 3.0, 3.2, "#e8743a"), B(2.3, 3.6, 0, 3.6, 2.4,
        3.2, "#ffd24a"),
              B(0, 6.0, 0, 3.6, 3.0, 3.2, "#e8743a"), B(0, 9.0, 0, 4.0, 0.4, 3.6, GOLD, m="metal")], 8.0, -57.6, F2)
    rig(b, "cabinet_zigzag", 8.0, F2, -57.6)
    # the bullet catch: a plate, a pistol, a tooth
    stamp(b, _case(5.4, 3.4), 21.6, -57.6, F2)
    stamp(b, [C(0, 0, 0, 2.0, 0.12, 2.0, WHITE), B(-1.3, 0, 0.3, 1.2, 0.3, 0.3, IRON), S(0.3, 0.1, 0.4, 0.3, 0.3, 0.3,
        GOLD, m="metal")], 21.6, -57.6, F2 + 3.0)
    # the substitution trunk, chained; it will not keep still
    b.box([36.4, y + 0.3, -57.4], [7.0, 0.6, 5.4], GOLD_DARK)
    _wall_off(b, 33.8, 39.0, y + 0.6, y + 4.4, -59.0, -55.8)
    rig(b, "cabinet_trunk", 36.4, F2 + 0.6, -57.4)
    # nearer the house: the linking rings, the egg bag, the smallest cabinet in the world
    stamp(b, [C(0, 0, 0, 4.4, 0.5, 4.4, GOLD, m="metal"), C(0, 0.5, 0, 3.6, 2.0, 3.6, VIOLET_DARK), C(0, 2.5, 0, 4.2,
        0.3, 4.2, GOLD, m="metal")],
          -17.0, -38.6, F2)
    rig(b, "cabinet_rings", -17.0, F2 + 7.0, -38.6)
    stamp(b, _case(4.6, 3.6), 17.0, -38.6, F2)
    stamp(b, [B(0, 0, 0, 0.9, 1.5, 0.8, CRIMSON), B(0, 1.5, 0, 1.0, 0.12, 0.9, GOLD, m="metal"), B(0, 0.1, 0.42, 0.7,
        1.3, 0.04, "#0c0a18", ghost=True)],
          17.0, -38.6, F2 + 3.0)
    rig(b, "cabinet_tiny", 17.0, F2 + 3.1, -38.2)
    stamp(b, _case(4.6, 3.6), 28.4, -40.0, F2)
    stamp(b, [K(0, 0, 0, 1.6, 1.9, 1.6, "#c83a8a"), S(1.1, 0, 0.4, 0.7, 0.9, 0.7, IVORY), S(-1.0, 0, 0.5, 0.7, 0.9,
        0.7, IVORY)], 28.4, -40.0, F2 + 3.0)
    # the magician who went in, in 1911
    stamp(b, [B(0, 0, 0, 6.4, 0.5, 5.0, GOLD_DARK), B(0, 0.5, 0, 5.6, 9.4, 4.2, "#4a6a8a"), B(0, 9.9, 0, 6.0, 0.6,
        4.6, GOLD, m="metal"),
              B(0, 0.7, 2.12, 0.14, 9.0, 0.06, JET, ghost=True), B(-0.6, 5.0, 2.2, 0.4, 0.9, 0.2, GOLD, m="metal",
                                                                   ghost=True),
              B(0.6, 5.0, 2.2, 0.4, 0.9, 0.2, GOLD, m="metal", ghost=True), B(0, 3.9, 2.16, 4.4, 0.4, 0.14, IRON,
                                                                              ghost=True)],
          -29.0, -38.4, F2, 0)
    b.box([-29.0 + 1.3, y + 7.0, -36.2], [1.5, 1.9, 0.05], "#fbf4e0", collide=False, decal="cab_help", r=[0.0, 0.0,
        -0.08])
    rig(b, "cabinet_knock", -29.0, F2 + 5.0, -38.4)
    for x in (-26.6, -17.2, -13.2, -2.8, 3.4, 12.6, 17.6, 25.6, 31.2):
        rope(x, -52.8)
    for a, c in ((-26.6, -17.2), (-13.2, -2.8), (3.4, 12.6), (17.6, 25.6)):
        b.box([(a + c) / 2.0, y + 2.5, -52.8], [c - a - 0.6, 0.26, 0.26], CRIMSON, collide=False)
        _wall_off(b, a + 0.4, c - 0.4, y, y + 2.6, -52.9, -52.7)
    for x in (-24.0, 0.0, 24.0):
        hang(b, _lamp_ring(3.4, 3.0, 8), x, C3, -47.5)
    # ---- is this your card?
    wall_sign(b, "z+", z0 + 0.05, 0.0, y + 11.0, 12.0, 1.1, "IS THIS YOUR CARD?", NIGHT_DEEP, GOLD)
    b.box([0.0, y + 6.8, z0 + 0.2], [5.9, 7.7, 0.3], GOLD, collide=False, material="metal")
    rig(b, "cabinet_yourcard", 0.0, F2 + 6.8, z0 + 0.42, h=7.0)
    _stars(b, "z+", z0, x0, x1, y + 4.6, C3 - 1.6, 14, rng, skip=[(-41.0, -33.0, y, y + 11), (33.0, 41.0, y, y + 11),
                                                                  (-8.0, 8.0, y, C3)])
    room(b, "the cabinet gallery", 0.0, F2, -47.4, [(-30.0, -48.0), (14.0, -47.0), (31.0, -48.6), (-9.0, -36.0),
                                                    (40.0, -44.0)], snap=True)


# ================================================== the terrace, the roof garden
def _terrace(b: ArenaArea, walls: Walls) -> None:
    """The Hat Terrace over the front door, the best view of the hat."""
    x0, x1, z0, z1 = FRONT
    y = F2
    _tiles(b, FRONT, F2, IVORY, "cab_checker", 8.6)
    # the parapet, the four suits along it
    _bx(b, -27.0, 27.0, y, y + 3.0, Z1 - T, Z1, IVORY)
    _bx(b, -27.0, 27.0, y + 3.0, y + 3.4, Z1 - T - 0.2, Z1 + 0.2, GOLD, material="metal")
    for k in range(5):
        x = -21.6 + k * 10.8
        _bx(b, x - 1.3, x + 1.3, y + 3.4, y + 4.4, Z1 - 1.5, Z1 + 0.1, IVORY)
        _suit(b, SUITS[k % 4], [x, y + 6.0, Z1 - 0.7], 3.0, "z+", GOLD, 0.7, "metal")
        _suit(b, SUITS[k % 4], [x, y + 6.0, Z1 - 0.72], 3.0, "z-", GOLD, 0.68, "metal")
    # ---- the rope that stands up by itself; nobody has come back down it
    stamp(b, [C(0, 0, 0, 3.6, 0.3, 3.6, OAK), C(0, 0.3, 0, 3.0, 1.6, 3.0, "#c88a3a"), C(0, 0.8, 0, 3.12, 0.3, 3.12,
        WALNUT),
              C(0, 1.5, 0, 3.12, 0.3, 3.12, WALNUT)], 0.0, 36.6, F2)
    rig(b, "cabinet_rope", 0.0, F2 + 1.8, 36.6, h=26.0)
    for x, q in ((-14.0, 0), (14.0, 0)):
        stamp(b, _round_table(1.9, IVORY, GOLD), x, 38.0, F2)
        for q2, (dx, dz) in ((1, (-2.9, 0)), (3, (2.9, 0))):
            stamp(b, _chair("#2aa8a0", GOLD_DARK), x + dx, 38.0 + dz, F2, q2)
        b.cone([x, y + 9.0, 38.0], [8.0, 2.6, 8.0], CRIMSON if x < 0 else VIOLET, collide=False)
        b.cyl([x, y + 6.4, 38.0], [0.3, 6.6, 0.3], GOLD, material="metal")
    for x in (-24.4, -7.0, 7.0, 24.4):
        stamp(b, _palm("#38b85a"), x, z1 - 2.4, F2)
    room(b, "the hat terrace", 0.0, F2, 30.6, [(-22.0, 34.0), (8.4, 32.4), (21.6, 40.0)], snap=True)


LANDING_E = (28.2, 34.2, -5.4, 0.6)        # outside the loft's east door


def _roof_garden(b: ArenaArea, walls: Walls) -> None:
    """The conjurers' kitchen garden, on top of the east wing: silk flowers
    and carrots."""
    y = F2
    x0, x1, z0, z1 = 28.2, IX1, ZB + H, IZ1
    grass = (30.6, 57.0, -26.0, 40.6)
    _gx(b, 28.2, X1 - T, y, y + 0.05, z0, ZF + H, "#8a86a4", studs=True)
    _gx(b, 27.6, X1 - T, y, y + 0.05, ZF + H, IZ1, "#8a86a4", studs=True)
    # the parapet
    for r in ((X1 - T, X1, TOWER[3] + T, Z1), (X1 - T, X1, ZB - H, TOWER[2] - T), (27.0, X1 - T, Z1 - T, Z1), (TX,
        X1 - T, ZB - H, ZB + H)):
        _bx(b, r[0], r[1], y, y + 3.0, r[2], r[3], ROYAL)
        _bx(b, r[0] - 0.15, r[1] + 0.15, y + 3.0, y + 3.4, r[2] - 0.15, r[3] + 0.15, GOLD, material="metal")
    # ---- the beds: wands planted in rows, some of them out
    for k, (bx0, bx1, bz0, bz1) in enumerate(((38.4, 46.0, -20.0, -11.0), (50.0, 57.0, -23.0, -20.0), (38.4, 46.0,
        -5.0, 4.0),
                                              (50.0, 57.0, -5.0, 4.0), (49.0, 57.0, 19.0, 28.0))):
        _bx(b, bx0, bx1, y, y + 1.6, bz0, bz1, IVORY)
        _gx(b, bx0 + 0.5, bx1 - 0.5, y + 1.6, y + 1.7, bz0 + 0.5, bz1 - 0.5, "#5a3a24")
        _bx(b, bx0 - 0.15, bx1 + 0.15, y + 1.2, y + 1.5, bz0 - 0.15, bz1 + 0.15, GOLD, material="metal",
            collide=False)
        if k == 2:
            for i in range(3):
                for j in range(4):
                    b.add("carrot", [bx0 + 1.7 + i * 2.1, y + 1.9, bz0 + 1.5 + j * 2.0], [0.8, 1.5, 0.8], ORANGE,
                          collide=False)
                    b.cone([bx0 + 1.7 + i * 2.1, y + 3.1, bz0 + 1.5 + j * 2.0], [0.8, 1.2, 0.8], "#3ad05a",
                           collide=False, r=[math.pi, 0, 0])
        else:
            rig(b, "cabinet_bouquets", (bx0 + bx1) / 2.0, F2 + 1.7, (bz0 + bz1) / 2.0, w=bx1 - bx0 - 1.6,
                d=bz1 - bz0 - 1.6, seed=k)
    # ---- a pergola of wands with lanterns, a seat under it
    for x in (33.0, 43.0):
        for z in (18.6, 30.4):
            _wand(b, x, z, y, y + 10.0, 1.2)
    for z in (18.6, 24.5, 30.4):
        b.box([38.0, y + 10.25, z], [12.4, 0.5, 0.7], IVORY)
    for x in (33.0, 38.0, 43.0):
        b.box([x, y + 10.7, 24.5], [0.6, 0.4, 14.0], IVORY)
    rig(b, "cabinet_lanterns", 38.0, F2 + 10.0, 24.5, pts=[(35.0, F2 + 10.0, 24.5), (41.0, F2 + 10.0, 24.5), (38.0,
        F2 + 10.0, 18.6), (38.0, F2 + 10.0, 30.4)])
    stamp(b, _sofa("#2aa8a0", 7.0), 38.0, 31.6 - 2.0, F2, 2)
    stamp(b, _round_table(1.7, IVORY, GOLD), 38.0, 24.5, F2)
    # the gold stair up the hall's side to the dove loft's east door
    _flight(b, "z", -23.4, LANDING_E[2], LANDING_E[0], LANDING_E[1], F2, RF, 13, GOLD_DARK, thick=1.2)
    _flight_rail(b, "z", LANDING_E[1] - 0.3, -23.4, LANDING_E[2], F2, RF, 13, first=1)
    slab(b, LANDING_E, RF, 1.0, GOLD_DARK)
    _rail(b, "z", LANDING_E[1] - 0.3, LANDING_E[2], LANDING_E[3], RF)
    _rail(b, "x", LANDING_E[3] - 0.3, LANDING_E[0], LANDING_E[1] - 0.6, RF)
    for z in (LANDING_E[2] + 0.9, LANDING_E[3] - 0.9):
        _wand(b, LANDING_E[1] - 0.9, z, y, RF - 1.0, 1.4)
    # the telescope, trained on the rabbit
    stamp(b, [C(-0.9, 0, 0.5, 0.24, 3.8, 0.24, GOLD, m="metal"), C(0.9, 0, 0.5, 0.24, 3.8, 0.24, GOLD, m="metal"),
              C(0, 0, -0.9, 0.24, 3.8, 0.24, GOLD, m="metal"), B(0, 3.6, 0, 1.2, 0.6, 1.2, GOLD_DARK, m="metal")],
          52.0, 37.0, F2)
    b.cyl([51.3, y + 5.2, 36.4], [1.0, 5.4, 1.0], NIGHT, collide=False, r=[-0.75, 0.62, 0.0])
    for x, z in ((36.4, -26.4), (57.0, 14.6), (45.0, 38.8), (30.4, 38.6)):
        stamp(b, _palm("#38b85a"), x, z, F2)
    room(b, "the roof garden", 44.3, F2, -7.6, [(31.0, 7.6), (57.0, -23.4), (45.0, 12.0), (55.0, 33.0), (30.6,
        -14.0)], snap=True)


# ================================================================== the roof
def _loft(b: ArenaArea) -> None:
    """The dove loft, inside the hat."""
    y = RF
    floor = _cut(_disc(0.0, CZ, HAT_IN - 0.6), [VOID, CLUBS])
    for r in floor:
        _gx(b, r[0], r[1], y, y + 0.06, r[2], r[3], "#d8b060", studs=True)
    for r in _cut(_disc(0.0, CZ, HAT_IN), [rect(-6.0, 6.0, CZ - 6.0, CZ + 6.0)]):
        _gx(b, r[0], r[1], LOFT_TOP - 0.06, LOFT_TOP, r[2], r[3], "#c83248")
    # nest boxes round the wall, a door to each; perches from beam to beam
    for x, z, q in ((-19.6, CZ - 6.0, 1), (-19.6, CZ + 6.0, 1), (0.0, CZ + 19.8, 2)):
        parts = [B(0, 1.6, 0, 7.2, 7.8, 1.8, "#f0d8a0"), B(0, 0, 0, 6.6, 1.6, 1.4, WALNUT)]
        for i in range(3):
            for j in range(3):
                parts.append(B(-2.3 + i * 2.3, 2.2 + j * 2.4, 0.94, 1.5, 1.6, 0.06, "#4a2a14", ghost=True))
                parts.append(B(-2.3 + i * 2.3, 2.0 + j * 2.4, 1.2, 1.9, 0.16, 0.7, OAK))
        stamp(b, parts, x, z, y, q)
    for z in (CZ - 12.6, CZ + 12.6):
        b.box([0.0, y + 9.6, z], [2 * math.sqrt(HAT_IN ** 2 - 12.6 ** 2) - 1.0, 0.4, 0.4], OAK, collide=False)
    rig(b, "cabinet_doves", 0.0, RF, CZ, r=17.0, n=9, perch_path=[(x, RF + 9.8, z) for z in (CZ - 12.6,
        CZ + 12.6) for x in (-9.0, -4.5, 4.5, 9.0)])
    for x, z in ((-17.0, CZ - 14.0), (13.0, CZ + 16.4)):
        stamp(b, [B(0, 0, 0, 2.6, 2.4, 1.8, "#d8c090"), B(0, 2.4, 0, 2.0, 0.5, 1.2, "#f0dca0")], x, z, y)
    for a in range(8):
        if a in (0, 2):
            continue
        an = a * math.pi / 4.0 + math.pi
        x, z = math.sin(an) * (HAT_IN - 1.4), CZ + math.cos(an) * (HAT_IN - 1.4)
        b.box([x, LOFT_TOP - 1.0, z], [1.3, 1.6, 1.3], LAMP, collide=False, material="neon")
        b.box([x, LOFT_TOP - 0.1, z], [1.7, 0.4, 1.7], GOLD, collide=False, material="metal")
    room(b, "the dove loft", -14.0, RF, CZ + 10.6, [(-12.4, CZ - 13.0), (3.0, CZ - 15.4), (14.6, CZ + 13.0)],
         snap=True)


def _roofs(b: ArenaArea, rng: random.Random) -> None:
    y = RF
    # ---- the west wing's: lead and studs, the chimneys, a skylight on the workshop
    _gx(b, IX0, -27.6, y, y + 0.05, ZB + H, IZ1, "#8a86a4", studs=True)
    _gx(b, PASS_W[0], PASS_E[1], y, y + 0.05, AUD[2], ZB - H, "#8a86a4", studs=True)
    for a, c in ((STAGE[0], -DECK_X), (DECK_X, STAGE[1])):
        _gx(b, a, c, y, y + 0.05, STAGE[2], STAGE[3], "#8a86a4", studs=True)
    for r in _cut(carve(HALL, [VOID, CLUBS]), [(-24.0, 24.0, CZ - 24.0, CZ + 24.0)]):
        _gx(b, r[0], r[1], y, y + 0.05, r[2], r[3], "#8a86a4", studs=True)
    for r in ((X0, X0 + T, ZB - H, Z1), (IX0, -27.0, Z1 - T, Z1), (-27.6, -27.0, ZF + H, Z1 - T), (IX0, -TX, ZB - H,
        ZB + H),
              (-TX, -TX + T, ZN, ZB - H), (TX - T, TX, ZN, ZB - H), (28.2, TX - T, ZB - H, ZB + H),
              (-TX + T, -DECK_X, ZN, ZN + T), (DECK_X, TX - T, ZN, ZN + T)):
        _bx(b, r[0], r[1], y, y + 3.0, r[2], r[3], ROYAL)
        _bx(b, r[0] - 0.15, r[1] + 0.15, y + 3.0, y + 3.4, r[2] - 0.15, r[3] + 0.15, GOLD, material="metal")
    _rail(b, "x", ZF + 0.3, -26.0, 27.0, y)
    _rail(b, "z", 27.9, LANDING_E[3], ZF, y)
    _rail(b, "z", 27.9, ZB + H, LANDING_E[2], y)
    for x, z, h in ((-54.0, -22.0, 9.0), (-54.0, 36.0, 8.0), (-36.4, -56.0, 9.0), (36.4, -56.0, 8.0)):
        _bx(b, x - 2.2, x + 2.2, y, y + h, z - 1.6, z + 1.6, BRICK, decal="")
        _bx(b, x - 2.5, x + 2.5, y + h, y + h + 0.6, z - 1.9, z + 1.9, IVORY)
        for dx in (-1.1, 1.1):
            b.cyl([x + dx, y + h + 1.6, z], [1.3, 2.0, 1.3], "#d8743a")
            rig(b, "wd_smoke", x + dx, y + h + 2.6, z, n=5, rise=13.0, spread=1.6, size=1.7, colour="#b8b0d8",
                seed=int(x + dx))
    # the knife thrower's wheel, and who is on it
    stamp(b, [B(-3.4, 0, 0, 0.6, 7.4, 1.6, WALNUT_DARK), B(3.4, 0, 0, 0.6, 7.4, 1.6, WALNUT_DARK), B(0, 0, 0, 8.4,
        0.5, 3.4, WALNUT)], -50.0, 8.0, y, 1)
    _wall_off(b, -50.6, -49.4, y + 0.5, y + 11.0, 4.6, 11.4)
    rig(b, "cabinet_wheel", -50.0, RF + 6.6, 8.0, math.pi / 2, r=4.4)
    stamp(b, fx.table(4.0, 2.4, WALNUT, WALNUT_DARK), -38.0, 8.0, y, 1)
    # the bird on the hall's roof that says which way the wind is
    b.cyl([-55.0, y + 6.0, 20.0], [0.5, 12.0, 0.5], IRON, material="metal")
    b.box([-55.0, y + 0.4, 20.0], [3.0, 0.8, 3.0], IVORY)
    rig(b, "cabinet_vane", -55.0, RF + 12.0, 20.0)
    # skylights
    for x, z, w, d in ((-43.0, 24.0, 9.0, 7.0), (0.0, -47.0, 14.0, 7.0), (-24.0, -47.0, 8.0, 7.0), (24.0, -47.0, 8.0,
        7.0)):
        _bx(b, x - w / 2, x + w / 2, y, y + 1.2, z - d / 2, z + d / 2, IVORY)
        _bx(b, x - w / 2 + 0.5, x + w / 2 - 0.5, y + 1.2, y + 1.4, z - d / 2 + 0.5, z + d / 2 - 0.5, "#ffe9a8",
            material="neon", collide=False)
        for k in range(1, 4):
            _bx(b, x - w / 2 + k * w / 4 - 0.12, x - w / 2 + k * w / 4 + 0.12, y + 1.2, y + 1.6, z - d / 2 + 0.5,
                z + d / 2 - 0.5, GOLD, collide=False,
                material="metal")
        _bx(b, x - w / 2 + 0.5, x + w / 2 - 0.5, y + 1.2, y + 1.5, z - 0.12, z + 0.12, GOLD, collide=False,
            material="metal")
    room(b, "the west roof", -40.0, RF, 0.0, [(-56.0, -8.0), (-34.0, 38.0), (-45.0, -20.0)], snap=True)
    room(b, "the leads", 14.0, RF, -40.0, [(-32.0, -38.0), (30.0, -58.0)], snap=True)


def _brim(b: ArenaArea, rng: random.Random) -> None:
    rig(b, "cabinet_rabbit", 0.0, LOFT_TOP + 0.6, CZ, up=BR, r=HAT_IN - 0.6)
    room(b, "the brim of the hat", -28.0, BR, CZ, [(27.6, -6.4), (-20.0, CZ - 19.4), (20.4, CZ + 18.4)], snap=True)


def _deck_top(b: ArenaArea) -> None:
    """The top of the deck: the edges of fifty-two cards underfoot, three of
    them sticking up out of the pack, a cabinet, and the drop."""
    y = BR
    z0, z1 = ZN + T, ZP + H - T
    x = DECK_X - T
    for k in range(13):
        a, c = z0 + (z1 - z0) * k / 13.0, z0 + (z1 - z0) * (k + 1) / 13.0
        for r in carve((-x, x, a, c), [DROP]):
            _gx(b, r[0], r[1], y, y + 0.05, r[2], r[3], "#fbf6e8" if k % 2 else "#e4d8c4", studs=True)
    e = 0.3
    _rail(b, "x", DROP[2] - e, DROP[0] - 2 * e, DROP[1] + 2 * e, y, colour=CRIMSON)
    _rail(b, "z", DROP[0] - e, DROP[2], DROP[3], y, colour=CRIMSON)
    _rail(b, "z", DROP[1] + e, DROP[2], DROP[3], y, colour=CRIMSON)
    wall_sign(b, "z+", z0, 0.0, y + 2.6, 6.4, 2.4, "THE GREAT DROP PERFECTLY SAFE", CRIMSON_DARK, "#ffe08a")
    # the cards that stand up out of the pack
    for cx, rank, suit, dy in ((-16.0, "A", "spade", 0.0), (16.0, "K", "heart", 1.6)):
        _bx(b, cx - 6.0, cx + 6.0, y, y + 15.0 + dy, z0, z0 + 0.5, WHITE)
        _card(b, "z+", z0 + 0.5, cx, y + 7.6 + dy, 13.6, rank, suit, proud=0.05, depth=0.1)
    _cabinet(b, -19.6, -78.0, BR, "x+", "club", "club_up")
    stamp(b, _sofa(CRIMSON, 7.0), 21.0, -76.0, BR, 3)
    stamp(b, [C(0, 0, 0, 1.0, 0.3, 1.0, GOLD, m="metal"), C(0, 0.3, 0, 0.4, 8.0, 0.4, GOLD, m="metal"),
              B(0, 8.3, 0, 1.6, 2.0, 1.6, LAMP, m="neon", ghost=True), B(0, 10.3, 0, 2.0, 0.3, 2.0, GOLD, m="metal",
                                                                         ghost=True)], 21.6, -70.4, BR)
    stamp(b, [C(0, 0, 0, 1.0, 0.3, 1.0, GOLD, m="metal"), C(0, 0.3, 0, 0.4, 8.0, 0.4, GOLD, m="metal"),
              B(0, 8.3, 0, 1.6, 2.0, 1.6, LAMP, m="neon", ghost=True), B(0, 10.3, 0, 2.0, 0.3, 2.0, GOLD, m="metal",
                                                                         ghost=True)], -21.6, -70.4, BR)
    room(b, "the top of the deck", 0.0, BR, -73.0, [(12.0, -88.0), (-10.0, -90.4), (12.6, -70.6)], snap=True)


# ================================================================ the theatre
def _auditorium(b: ArenaArea, w: Walls, rng: random.Random) -> None:
    """The Great Theatre, which is quite small: five rows and a circle under
    a painted night, two white gloves holding the curtain back."""
    x0, x1, z0, z1 = AUD
    paint_room(b, w, AUD, 1.5, C2, "#a8203c")
    _bands(b, w, AUD, G, C2, [(C2 - 1.6, C2 - 0.7, 0.4, GOLD, "metal"), (C2 - 0.7, C2, 0.8, IVORY, ""),
                              (F1 - 1.6, F1 - 0.6, 0.4, GOLD, "metal")], solid=True)
    # the ceiling: midnight, its stars, a moon with a hat on
    ceiling(b, AUD, C2, "#1c2a80")
    for k in range(46):
        x, z = rng.uniform(x0 + 2, x1 - 2), rng.uniform(z0 + 2, z1 - 2)
        s = rng.choice((0.7, 1.0, 1.4))
        b.add("star", [x, C2 - 0.12, z], [s, s, 0.12], LAMP if k % 3 else WHITE, collide=False, material="neon",
              r=[math.pi / 2, 0.0, rng.uniform(0, 3)])
    b.cyl([-17.0, C2 - 0.2, -52.0], [9.0, 0.3, 9.0], "#fff2c0", collide=False, material="neon")
    b.cyl([-15.0, C2 - 0.3, -51.0], [7.6, 0.3, 7.6], "#1c2a80", collide=False)
    # ---- the carpet down the middle, the rows
    _gx(b, -3.0, 3.0, G, G + 0.08, -38.4, z1 - 0.3, CRIMSON, studs=True)
    for k in range(5):
        za = -38.4 - 3.2 * k
        y = 3.5 - 0.5 * k
        _gx(b, -3.0, 3.0, y, y + 0.08, za - 3.2, za, CRIMSON, studs=True)
        for s in (-1.0, 1.0):
            for j in range(8):
                x = s * (4.6 + j * 2.45)
                b.box([x, y + 0.85, za - 1.0], [2.1, 1.7, 1.5], "#d82a48")
                b.box([x, y + 1.95, za - 0.35 + 0.15], [2.1, 3.9, 0.5], "#b01c36")
                b.box([x, y + 3.98, za - 0.2], [1.5, 0.16, 0.56], GOLD, collide=False, material="metal")
    # the pit: nobody in it, and everything playing
    _rail(b, "x", PIT[3] + 0.3, PIT[0], PIT[1], 1.5, colour=GOLD_DARK)
    for s in (-1.0, 1.0):
        _bx(b, min(s * 17.4, s * 18.0), max(s * 17.4, s * 18.0), 0.0, 4.4, PIT[2], PIT[3], CRIMSON_DARK)
    stamp(b, [B(0, 0, 0, 5.0, 2.8, 5.6, JET), B(0, 2.8, 0.4, 5.2, 0.24, 5.8, SHEEN_B), B(0, 1.6, 3.2, 4.6, 0.3, 1.0,
        IVORY)], -12.0, -61.6, 0.0)
    for x, c in ((-5.0, WALNUT), (0.0, WALNUT), (5.0, WALNUT), (10.0, WALNUT)):
        stamp(b, _chair(CRIMSON, JET), x, -60.4, 0.0, 2)
    rig(b, "cabinet_orchestra", 0.0, 0.0, -60.8, pts=[(-12.0, 0.0, -57.9), (-5.0, 0.0, -60.4), (0.0, 0.0, -60.4),
                                                      (5.0, 0.0, -60.4), (10.0, 0.0, -60.4)])
    # ---- the proscenium: gold, a fan of seven cards over it
    a0, a1, top = ARCH[0], ARCH[1], ARCH_TOP
    zf = ZP + H
    for s in (-1.0, 1.0):
        _bx(b, min(s * 26.0, s * 27.6), max(s * 26.0, s * 27.6), 1.5, top + 1.4, zf, zf + 0.8, GOLD, material="metal")
        for yy in (4.0, 12.0, 20.0):
            b.add("star", [s * 26.8, yy, zf + 0.92], [1.3, 1.3, 0.16], CRIMSON, collide=False)
    _bx(b, -26.0, 26.0, top, top + 1.4, zf, zf + 0.8, GOLD, material="metal")
    for k in range(7):
        t = (k - 3) * 0.24
        px, py = math.sin(t) * 9.6, 21.6 + math.cos(t) * 5.2
        rank, suit = (("9", "club"), ("10", "heart"), ("J", "club"), ("Q", "heart"), ("K", "spade"), ("A", "diamond"),
                      ("2", "spade"))[k]
        front = 0.93 + 0.07 * k
        b.box([px, py, zf + (0.78 + front) / 2.0], [3.9, 5.6, front - 0.78], SUIT_INK[suit], collide=False,
              decal="cab_c_" + rank,
              r=[0.0, 0.0, -t])
    # the footlights along the edge of the boards
    _bx(b, -17.0, 17.0, BOARDS - 0.2, BOARDS + 0.5, zf, zf + 0.7, GOLD_DARK)
    for k in range(9):
        b.add("sph", [-15.2 + k * 3.8, BOARDS + 0.7, zf + 0.3], [1.5, 1.1, 0.9], LIME, collide=False, material="neon")
    # ---- the curtain, and the two white hands that hold it back
    for s in (-1.0, 1.0):
        for k in range(4):
            cx = s * (24.8 - k * 1.7)
            b.add("rbox", [cx, (BOARDS + top) / 2.0 + 1.0, ZP], [2.0, top - BOARDS - 2.0, 1.4 + 0.3 * (k % 2)],
                  CRIMSON if k % 2 else "#d82a48", collide=False)
        _wall_off(b, min(s * 18.6, s * 25.9), max(s * 18.6, s * 25.9), BOARDS, BOARDS + 8.0, ZP - 0.5, ZP + 0.5)
        b.add("rbox", [s * 30.0, 14.6, ZP + 2.0], [4.6, 4.4, 2.8], JET, collide=False)
        b.add("rbox", [s * 27.4, 14.6, ZP + 2.1], [1.8, 5.0, 3.2], WHITE, collide=False)
        b.add("rbox", [s * 24.4, 14.6, ZP + 2.0], [4.4, 4.6, 2.4], WHITE, collide=False)
        for k in range(4):
            b.add("rbox", [s * 20.6, 16.3 - k * 1.2, ZP + 1.7], [4.4, 1.05, 1.5], WHITE, collide=False)
        b.add("rbox", [s * 23.6, 17.6, ZP + 2.2], [1.5, 2.6, 1.6], WHITE, collide=False, r=[0, 0, s * 0.5])
    b.box([0.0, top - 1.6, ZP], [52.0, 3.2, 1.7], "#d82a48", collide=False)
    for k in range(13):
        b.add("sph", [-24.0 + k * 4.0, top - 3.2, ZP], [4.2, 2.6, 1.5], CRIMSON if k % 2 else "#d82a48",
              collide=False)
        b.box([-24.0 + k * 4.0, top - 4.5, ZP], [0.4, 0.9, 0.4], GOLD, collide=False, material="metal")
    # ---- the circle's front, its seats, the boxes
    zr = -46.4
    _rail(b, "x", zr + 0.3, x0, x1, F1 - 2.4, colour=IVORY)
    _bx(b, x0, x1, F1 - 4.6, F1 - 2.4, zr - 0.3, zr, IVORY, collide=False)
    for k in range(9):
        b.add("star", [-26.4 + k * 6.6, F1 - 3.4, zr - 0.38], [1.6, 1.6, 0.14], GOLD, collide=False, material="metal",
              r=[0.0, math.pi, 0.0])
    for row, (zz, yy) in enumerate(((-44.6, F1 - 2.4), (-40.6, F1 - 1.2))):
        for s in (-1.0, 1.0):
            for j in range(8):
                x = s * (4.6 + j * 2.5)
                b.box([x, yy + 0.85, zz + 0.1], [2.1, 1.7, 1.5], "#2a62c8")
                b.box([x, yy + 1.8, zz + 1.1], [2.1, 3.6, 0.5], "#2450a8")
    _gx(b, x0 + 0.3, x1 - 0.3, F1, F1 + 0.08, -38.2, z1 - 0.4, "#2a62c8", studs=True)
    for za, zb, yy in ((-46.1, -42.5, F1 - 2.4), (-42.3, -38.5, F1 - 1.2)):
        _gx(b, x0 + 0.3, x1 - 0.3, yy, yy + 0.08, za, zb, "#2450a8", studs=True)
    rig(b, "cabinet_audience", 0.0, 8.0, -46.0, pts=[(-9.5, 3.0, -42.6), (7.05, 3.0, -42.6), (-4.6, 2.5, -45.8),
                                                     (14.4, 2.5, -45.8), (9.5, 2.0, -49.0), (-14.4, 2.0, -49.0),
                                                      (-9.6, F1 - 2.4, -44.5), (14.6, F1 - 2.4, -44.5), (7.1,
                                                          F1 - 1.2, -40.5), (-17.1, F1 - 1.2, -40.5)])
    ceiling(b, (x0, x1, -38.4, z1), F1 - 0.8, IVORY)
    for x in (-20.0, 0.0, 20.0):
        hang(b, [C(0, -0.4, 0, 3.0, 0.4, 3.0, GOLD, m="metal", ghost=True), S(0, -1.3, 0, 2.2, 1.4, 2.2, LAMP,
                                                                              m="neon", ghost=True)], x, F1 - 0.8,
             -34.4)
    for s in (-1.0, 1.0):
        for k, (za, zb) in enumerate(BOXES):
            # each box bows out over the stalls on the back of a playing card
            xa, xb = sorted((s * 31.4, s * 28.0))
            _bx(b, xa, xb, F1 - 0.8, F1, za - 0.4, zb + 0.4, GOLD_DARK)
            _rail(b, "z", s * 28.3, za - 0.4, zb + 0.4, F1, colour=GOLD_DARK)
            for zz in (za - 0.1, zb + 0.1):
                _rail(b, "x", zz, min(s * 28.6, s * 31.4), max(s * 28.6, s * 31.4), F1, colour=GOLD_DARK)
            face = "x+" if s < 0 else "x-"
            suit = SUITS[k + (0 if s < 0 else 2)]
            b.box([s * 27.9, F1 + 1.6, (za + zb) / 2.0], [4.4, 3.0, 0.16], SUIT_INK[suit], collide=False, r=[0.0,
                YAW[face], 0.0], decal="cab_back")
            _suit(b, suit, [s * 27.76, F1 + 1.6, (za + zb) / 2.0], 1.8, face, GOLD, 0.14, "metal")
    for s, face in ((-1.0, "x+"), (1.0, "x-")):
        for z in (-42.0, -51.0, -61.0):
            _sconce(b, face, s * 31.35, z, 10.4)
    # the chandelier that hangs from nothing, and the hoop that proves it
    rig(b, "cabinet_chandelier", 0.0, 23.0, -50.6)
    room(b, "the stalls", 0.0, G, -34.4, [(-27.6, -34.6), (27.4, -34.6), (0.0, -55.6), (-27.0, -60.0)], snap=True)
    room(b, "the circle", 0.0, F1, -34.0, [(-24.0, -35.0), (24.0, -34.6)], snap=True)


def _passages(b: ArenaArea, w: Walls) -> None:
    """The ways round the auditorium, on two floors."""
    for r, c, s in ((PASS_W, "#1f8a5a", -1.0), (PASS_E, "#c8542a", 1.0)):
        for y, top in ((G, C1), (F1, C2)):
            paint_room(b, w, r, y, top, c if y == G else "#2a62c8", ceil=IVORY)
            _panelled(b, w, r, y, top, WALNUT_DARK if y == G else CRIMSON, trim=GOLD)
            _gx(b, r[0] + 1.0, r[1] - 1.0, y, y + 0.08, r[2] + (4.6 if y == G else 0.8), r[3] - 0.8,
                CRIMSON if y == G else "#3a2a8a", studs=True)
            for z in (-38.0, -52.0):
                hang(b, [C(0, -0.3, 0, 2.4, 0.3, 2.4, GOLD, m="metal", ghost=True), S(0, -1.1, 0, 1.8, 1.2, 1.8, LAMP,
                    m="neon", ghost=True)],
                     (r[0] + r[1]) / 2.0, top, z)
        inner = r[1] if s < 0 else r[0]
        face = "x-" if s < 0 else "x+"
        for z, d in ((-46.0, "cab_poster_vanish"), (-55.0, "cab_poster_saw")):
            _picture(b, face, inner - 0.05 if s < 0 else inner + 0.05, z, G + 7.0, 4.0, 5.4, d)
    # props waiting their turn: a stack of hats, a basket, a drum
    for k in range(3):
        _hat(b, -41.2, -33.4, G + 0.05 + k * 1.1, 0.9, 1.2, band=(CRIMSON, GOLD, "#2a62c8")[k])
    stamp(b, [B(0, 0, 0, 2.6, 2.4, 4.0, WALNUT), B(0, 2.4, 0, 2.8, 0.4, 4.2, GOLD_DARK)], 41.2, -40.0, G)
    stamp(b, [C(0, 0, 0, 3.0, 2.6, 3.0, CRIMSON), C(0, 0.1, 0, 3.1, 0.3, 3.1, GOLD), C(0, 2.3, 0, 3.1, 0.3, 3.1,
        GOLD), C(0, 2.6, 0, 2.8, 0.1, 2.8, IVORY)],
          40.8, -53.0, G)
    wall_sign(b, "x-", TX - T - 0.05, -47.1, G + 11.0, 6.0, 1.1, "THIS WAY YOU CAME IN", CRIMSON_DARK, "#ffe08a")
    wall_sign(b, "x+", -TX + T + 0.05, -47.1, G + 11.0, 6.0, 1.1, "ASSISTANTS (WHOLE)", CRIMSON_DARK, "#ffe08a")
    for y, kind in ((G, "passage"), (F1, "boxes")):
        for r, side in ((PASS_W, "west"), (PASS_E, "east")):
            room(b, "the %s %s" % (side, kind), (r[0] + r[1]) / 2.0, y, -45.0,
                 [((r[0] + r[1]) / 2.0, -56.0 if y == F1 else -40.0)], snap=True)


SHEEN_B = "#3a3650"


def _stage(b: ArenaArea, w: Walls, rng: random.Random) -> None:
    x0, x1, z0, z1 = STAGE
    y = BOARDS
    paint_room(b, w, STAGE, BOARDS, C3, "#4a56b8")
    _tiles(b, STAGE, BOARDS, "#b8803e", "planks", 12.0, [TRAP_W, TRAP_E])
    # ---- the back cloth: midnight, the moon, a hundred stars, the club's own skyline
    zb = z0 + 1.6
    _bx(b, -24.0, 24.0, BOARDS, 31.0, zb - 0.2, zb, "#1b2470")
    b.cyl([13.0, 24.0, zb + 0.06], [9.0, 0.1, 9.0], "#fff2c0", collide=False, material="neon", r=[math.pi / 2, 0, 0])
    b.cyl([15.4, 25.2, zb + 0.12], [7.6, 0.1, 7.6], "#1b2470", collide=False, r=[math.pi / 2, 0, 0])
    for k in range(40):
        x, yy = rng.uniform(-22.6, 22.6), rng.uniform(15.0, 30.0)
        if math.hypot(x - 13.0, yy - 24.0) < 6.0:
            continue
        s = rng.choice((0.5, 0.8, 1.2))
        b.add("star", [x, yy, zb + 0.08], [s, s, 0.1], LAMP if k % 2 else WHITE, collide=False, material="neon", r=[0,
            0, rng.uniform(0, 1)])
    for k in range(12):
        h = 3.0 + (k * 7 % 5) * 1.1
        _gx(b, -24.0 + k * 4.0, -20.4 + k * 4.0, BOARDS, BOARDS + h, zb, zb + 0.1 + 0.02 * (k % 2),
            "#2f3f9e" if k % 2 else "#27337f")
        for j in range(2):
            _gx(b, -23.2 + k * 4.0 + j * 1.4, -22.6 + k * 4.0 + j * 1.4, BOARDS + h - 1.7, BOARDS + h - 0.9,
                zb + 0.12, zb + 0.16, LAMP, material="neon")
    # ---- the wings' legs, dressed as playing cards
    for zz, pair in ((-73.0, (("Q", "spade"), ("K", "diamond"))), (-86.0, (("J", "heart"), ("A", "club")))):
        for s, (rank, suit) in zip((-1.0, 1.0), pair):
            cx = s * 23.4
            _bx(b, cx - 2.9, cx + 2.9, BOARDS, BOARDS + 16.0, zz - 0.15, zz + 0.15, WHITE)
            _card(b, "z+", zz + 0.15, cx, BOARDS + 4.6, 7.9, rank, suit, proud=0.05, depth=0.08)
            _card(b, "z+", zz + 0.15, cx, BOARDS + 12.0, 6.6, rank, suit, proud=0.05, depth=0.08, pip=False)
            b.box([cx, BOARDS + 7.8, zz - 0.2], [5.4, 15.0, 0.1], CRIMSON, collide=False, decal="cab_back", r=[0.0,
                math.pi, 0.0])
    # ---- what is on tonight: the lady on the air, the great saw, the trap in the middle
    rig(b, "cabinet_moon", 9.0, F2 - 2.0, -87.6, len=10.6)
    b.cyl([0.0, y + 0.06, -76.6], [7.4, 0.1, 7.4], GOLD, collide=False)
    b.cyl([0.0, y + 0.1, -76.6], [6.6, 0.1, 6.6], "#2a1c4a", collide=False)
    rig(b, "cabinet_trap", 0.0, BOARDS + 0.16, -76.6, r=3.2)
    stamp(b, [B(0, 0, 0, 9.0, 0.7, 4.4, NIGHT), B(0, 0.7, 0, 9.4, 0.2, 4.8, GOLD, m="metal")], -13.0, -80.4, BOARDS)
    rig(b, "cabinet_levitation", -13.0, BOARDS + 0.9, -80.4)
    stamp(b, [B(0, 0, 0, 8.6, 2.6, 3.0, IRON), B(0, 2.6, 0, 9.0, 0.3, 3.4, GOLD, m="metal"), B(-2.4, 2.9, 0, 4.0, 2.2,
        2.6, "#2aa8a0"),
              B(2.4, 2.9, 0, 4.0, 2.2, 2.6, "#2aa8a0")], 13.0, -80.4, BOARDS)
    rig(b, "cabinet_bigsaw", 13.0, BOARDS + 2.9, -80.4)
    # ---- the wings: ropes, a rack of swords, the property baskets
    for x in (-29.0, 29.0):
        for z in (-93.0, -67.4):
            _hat(b, x, z, BOARDS, 1.2, 1.9, upside=True)
    for x, z in ((31.6, -84.0), (-40.4, -92.6)):
        stamp(b, [B(0, 0, 0, 3.6, 2.4, 2.6, "#c8a060"), B(0, 2.4, 0, 3.8, 0.5, 2.8, "#a88040")], x, z, BOARDS)
    for k in range(5):
        b.cyl([41.6, 20.0, -67.8 - k * 0.9], [0.16, 24.0, 0.16], "#d8c8a0", collide=False)
        b.box([41.6, 9.0, -67.8 - k * 0.9], [0.5, 1.6, 0.5], CRIMSON if k % 2 else GOLD, collide=False)
    _cabinet(b, 31.6, -76.4, BOARDS, "x-", "diamond", "diamond_down")
    for x in (-34.0, 34.0):
        hang(b, [C(0, -0.4, 0, 2.6, 0.4, 2.6, GOLD, m="metal", ghost=True), S(0, -1.4, 0, 2.0, 1.4, 2.0, LAMP,
                                                                              m="neon", ghost=True)], x, C2, -80.0)
    # ---- the limelights: over the stage, on the front of the catwalk
    for k in range(7):
        x = -21.0 + k * 7.0
        b.cyl([x, F2 - 1.5, -75.8], [1.5, 1.8, 1.5], IRON, collide=False, r=[0.7, 0, 0])
        b.cyl([x, F2 - 2.2, -75.1], [1.2, 0.2, 1.2], (LIME, "#ff8a9a", "#8ac8ff")[k % 3], collide=False,
              material="neon", r=[0.7, 0, 0])
        b.box([x, F2 - 0.8, -76.0], [0.24, 0.5, 0.24], IRON, collide=False)
    rig(b, "cabinet_limelight", 0.0, F2 - 2.4, -75.0, xs_=[-14.0, 0.0, 14.0], floor=BOARDS)
    room(b, "the stage", -4.0, BOARDS, -70.6, [(-18.0, -70.0), (18.0, -70.6), (0.0, -88.0)], snap=True)
    room(b, "the west wing", -33.4, BOARDS, -69.4, [(-39.6, -90.0), (-33.0, -94.0)], snap=True)
    room(b, "the east wing", 34.0, BOARDS, -87.4, [(39.6, -90.4), (33.0, -68.6)], snap=True)
    room(b, "the fly gallery", -33.0, F2, -73.0, [(-31.6, -83.6)], snap=True)
    room(b, "the far fly gallery", 34.6, F2, -80.0, [(38.0, -90.0), (36.0, -69.0)], snap=True)
    # ---- the drop's own walls: hung with every cloth the house has flown
    for k, (zz, c) in enumerate(((-92.0, "#2a62c8"), (-68.0, "#c83a5a"))):
        b.box([0.0, 60.0, zz], [46.0, 20.0, 0.3], c, collide=False)
        for s in (-1, 1):
            b.cyl([s * 18.0, 71.6, zz], [0.2, 3.6, 0.2], "#d8c8a0", collide=False)
    # ---- the fly galleries: coils of rope, sandbags
    for x, z in ((-29.0, -92.6), (-29.0, -87.0), (-29.0, -70.0), (29.0, -92.6), (29.0, -87.0), (29.0, -70.0), (40.8,
        -86.0), (40.8, -73.0)):
        b.cyl([x, F2 + 0.5, z], [1.9, 1.0, 1.9], "#d8b878")
        b.cyl([x, F2 + 1.04, z], [1.0, 0.1, 1.0], "#a8885a", collide=False)
    for x in (-40.6, 40.6):
        stamp(b, [B(0, 0, 0, 3.0, 2.2, 2.4, "#c8a060"), B(0, 2.2, 0, 3.2, 0.5, 2.6, "#a88040")],
              x if x > 0 else -35.0, -67.4 if x > 0 else -88.4, F2)


# ============================================================== underneath
def _carrot_lamp(b: ArenaArea, x: float, top: float, z: float, s: float = 1.0) -> None:
    """A carrot hung by its leaves from a ceiling, glowing."""
    b.cone([x, top - 0.7 * s, z], [1.5 * s, 1.5 * s, 1.5 * s], "#3ad05a", collide=False, r=[math.pi, 0.0, 0.0])
    b.cone([x, top - 2.9 * s, z], [1.5 * s, 3.4 * s, 1.5 * s], "#ff9a3a", collide=False, material="neon", r=[math.pi,
        0.0, 0.0])


def _hat_hall(b: ArenaArea, walls: Walls) -> None:
    """The Hat Hall, at the bottom of the well: a thousand hats, not all of
    them empty."""
    y = WL
    paint_room(b, walls, HALL, WL, C0, "#7a3ab8")
    _bands(b, walls, HALL, WL, C0, [(y, y + 0.7, 0.3, GOLD_DARK, ""), (y + 0.7, y + 2.6, 0.16, "#2a1a4a", ""),
                                    (y + 2.6, y + 3.0, 0.36, GOLD, "metal"), (C0 - 0.8, C0, 0.6, GOLD, "")])
    _gx(b, HALL[0] + 0.4, HALL[1] - 0.4, y, y + 0.06, HALL[2] + 0.4, HALL[3] - 0.4, "#2f9a4a", studs=True)
    # the ceiling: the backs of a great many cards
    _coffers(b, HALL, C0, [VOID, SPADES], colour="#8a4ad8", decal="cab_back", size=8.0)
    b.cyl([0.0, y + 0.07, CZ], [24.0, 0.1, 24.0], GOLD, collide=False)
    b.cyl([0.0, y + 0.1, CZ], [23.0, 0.1, 23.0], VIOLET, collide=False)
    # ---- the shelves of hats, from the dado to the cornice
    for face, at, u0, u1, skip in (("z+", HALL[2], HALL[0], HALL[1], [(-5.0, 5.0)]), ("z-", HALL[3], HALL[0], HALL[1],
        []),
                                   ("x+", HALL[0], HALL[2], HALL[3], [(-29.4, -23.0), (-6.4, 1.6)]),
                                   ("x-", HALL[1], HALL[2], HALL[3], [(-6.4, 1.6)])):
        cursor, spans = u0 + 0.8, []
        for a, c in sorted(skip):
            if a - 0.4 - cursor > 3.0:
                spans.append((cursor, a - 0.4))
            cursor = c + 0.4
        spans.append((cursor, u1 - 0.8))
        for a, c in spans:
            n = max(1, int(round((c - a) / 8.4)))
            for k in range(n):
                p, q = a + (c - a) * k / n, a + (c - a) * (k + 1) / n
                b.box(_on(face, at + (0.05 if face[1] == "+" else -0.05), (p + q) / 2.0, y + 7.6, 0.16), [q - p - 0.3,
                    8.6, 0.3],
                      WALNUT_DARK, decal="cab_hats", r=[0.0, YAW[face], 0.0])
    # ---- the columns: hats on hats on hats
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            for k in range(6):
                _hat(b, sx * 17.6, CZ + sz * 17.6, y + k * 2.23, 1.35 - 0.02 * (k % 2), 2.23,
                     band=(CRIMSON, GOLD, "#2aa8d8", "#3ad05a", "#ff7ab8", ORANGE)[(k + int(sx + sz)) % 6])
    # ---- the pack the cards come out of, on its round table under the well
    b.cyl([0.0, y + 0.4, CZ], [17.0, 0.8, 17.0], CRIMSON)
    b.cyl([0.0, y + 0.78, CZ], [17.3, 0.25, 17.3], GOLD, material="metal")
    b.cyl([0.0, y + 1.2, CZ], [12.0, 0.8, 12.0], CRIMSON_DARK)
    b.cyl([0.0, y + 1.58, CZ], [12.3, 0.25, 12.3], GOLD, material="metal")
    stamp(b, [B(0, 0, -1.6, 6.4, 4.6, 0.3, IVORY), B(0, 0, 1.6, 6.4, 4.6, 0.3, IVORY), B(-3.05, 0, 0, 0.3, 4.6, 2.9,
        IVORY),
              B(3.05, 0, 0, 0.3, 4.6, 2.9, IVORY), B(0, 0.4, 1.8, 5.4, 3.8, 0.08, CRIMSON, ghost=True,
                                                     dec="cab_back"),
              B(0, 3.4, 0, 5.8, 0.4, 2.9, "#fbf6e8")], 0.0, CZ, y + 1.6)
    b.box([0.0, y + 7.0, CZ - 2.6], [6.2, 2.0, 0.24], IVORY, collide=False, r=[-0.7, 0.0, 0.0])
    # ---- hats as big as armchairs, and what lives in them
    for k, (x, z) in enumerate(((21.0, 17.6), (-21.6, -19.0), (21.4, -20.4))):
        _hat(b, x, z, y, 2.4, 4.0, band=(GOLD, "#2aa8d8", "#ff7ab8")[k], upside=True)
        rig(b, "cabinet_hatpop", x, y + 4.1, z, (-2.4, 0.8, -0.8)[k], s=1.0, seed=k)
    rig(b, "cabinet_hophats", 0.0, y + 0.06, 0.0, pts=[(-22.0, y, -12.0), (-12.0, y, -23.0), (10.0, y, -24.0), (22.0,
        y, -12.0), (22.6, y, 8.0), (12.0, y, 20.0), (-6.0, y, 20.0), (-22.0, y, 10.0)])
    _cabinet(b, -11.6, 21.0, WL, "z-", "club", "club_down")
    for x, z in ((-22.0, 6.4), (22.0, 6.4), (-12.6, -25.0), (12.6, -25.0), (7.0, 20.6)):
        _carrot_lamp(b, x, C0, z, 1.2)
    room(b, "the hat hall", 13.0, y, -14.0, [(-13.0, -15.0), (12.6, 20.0), (-23.0, 3.0), (23.0, 10.4)], snap=True)


# the rabbits' own club, dug out of the earth under the west wing
WARREN = (IX0, -27.6, -22.8, IZ1)
RUN_A = (IX0, -27.6, -6.4, 1.6)            # from the Hat Hall's door west, and on to the mausoleum
RUN_B = (-46.0, -38.0, -20.0, IZ1)         # north and south, and on under the square
RUN_C = (-35.6, -28.4, 1.6, 14.0)          # round by the larder
DEN_N = (-56.6, -30.0, -20.0, -10.4)       # the smoking room
DEN_W = (-58.0, -46.0, 12.0, 27.0)         # the nursery
DEN_E = (-38.0, -28.4, 14.0, 30.0)         # the larder
CLAY = "#c8683a"


def _burrows(b: ArenaArea, rng: random.Random) -> None:
    y = WL
    runs = [RUN_A, RUN_B, RUN_C, DEN_N, DEN_W, DEN_E]
    for r in carve(WARREN, runs):
        _bx(b, r[0], r[1], y, C0, r[2], r[3], CLAY)
    # what is over the runs: earth, a little lower along the sides
    done: List[Rect] = []
    for k, r in enumerate(runs):
        top = 1.4 if k < 3 else 2.4
        for piece in carve(r, done):
            _bx(b, piece[0], piece[1], top, C0, piece[2], piece[3], CLAY)
        done.append(r)
    # the floor: lawn, brought indoors
    done = []
    for r in runs:
        for piece in carve(r, done):
            _gx(b, piece[0], piece[1], y, y + 0.06, piece[2], piece[3], "#3ab85a", studs=True)
        done.append(r)
    # ---- a gentleman's club for rabbits: a white dado, tiny round doors
    # with their lamps lit, roots for a ceiling
    def door(face: str, at: float, u: float, c: str) -> None:
        q = [math.pi / 2, 0, 0] if face[0] == "z" else [0, 0, math.pi / 2]
        for r, d, col, mat in ((3.5, 0.10, IVORY, ""), (2.9, 0.16, c, "")):
            b.cyl(_on(face, at, u, y + 1.75, d / 2.0), [r, d, r], col, collide=False, r=q, material=mat)
        b.add("sph", _on(face, at, u + 0.8, y + 1.7, 0.18), [0.26, 0.26, 0.26], GOLD, collide=False, material="metal")
        b.box(_on(face, at, u + 2.3, y + 6.2, 0.3), [0.7, 0.9, 0.6] if face[0] == "z" else [0.6, 0.9, 0.7], LAMP,
              collide=False, material="neon")
    for face, at, u, c in (("z+", RUN_A[2], -54.6, "#2a62c8"), ("z-", RUN_A[3], -51.0, CRIMSON), ("z-", RUN_A[3],
        -55.4, VIOLET),
                           ("x+", RUN_B[0], 5.4, EMERALD), ("x+", RUN_B[0], 32.0, "#e8743a"), ("x-", RUN_B[1], 34.0,
                               "#2a62c8"),
                           ("x-", RUN_B[1], 39.0, CRIMSON), ("x-", RUN_B[1], 8.0, "#c83a8a"), ("z+", RUN_A[2], -33.4,
                               "#1c8f94")):
        door(face, at, u, c)
    for x, z in ((-50.0, -2.4), (-32.0, -2.4), (-42.0, 7.0), (-42.0, 20.0), (-42.0, 34.0), (-32.0, 8.0)):
        _carrot_lamp(b, x, 1.4, z, 0.95)
    for x, z in ((-52.0, 19.6), (-33.2, 22.0), (-50.0, -15.2), (-35.6, -15.2)):
        _carrot_lamp(b, x, 2.4, z, 1.1)
    for k in range(16):
        r = runs[k % 6]
        x, z = rng.uniform(r[0] + 1, r[1] - 1), rng.uniform(r[2] + 1, r[3] - 1)
        top = 1.4 if k % 6 < 3 else 2.4
        if any(q[0] < x < q[1] and q[2] < z < q[3] for q in runs[:3]):
            top = 1.4
        b.cyl([x, top - 1.1, z], [0.36, 2.4, 0.36], "#8a5a30", collide=False)
    # ---- the smoking room: armchairs in a row, portraits of the founders
    for x in (-54.4, -50.4, -34.6):
        stamp(b, _armchair("#8a2a4a"), x, -18.0, y, 0)
    for u, d in ((-52.4, "cab_rabbit_a"), (-42.0, "cab_rabbit_b"), (-34.6, "cab_rabbit_a")):
        _picture(b, "z+", DEN_N[2], u, y + 7.6, 3.6, 4.4, d)
    # ---- the nursery: forty little beds; the larder: the winter's carrots
    for i in range(3):
        for j in range(3):
            stamp(b, [B(0, 0, 0, 2.0, 0.7, 2.8, WALNUT), B(0, 0.7, 0.3, 1.8, 0.4, 2.0, ("#ff9ac0", "#8ac8ff",
                "#ffe08a")[(i + j) % 3]),
                      R(0, 0.7, -1.0, 1.4, 0.5, 0.7, WHITE)], DEN_W[0] + 2.0 + i * 3.4, DEN_W[2] + 2.4 + j * 5.0, y)
    for i in range(3):
        stamp(b, [B(0, 0, 0, 3.4, 2.2, 2.4, "#c89a5a"), B(0, 2.2, 0, 3.0, 0.3, 2.0, "#7a5030")], DEN_E[1] - 1.9,
              DEN_E[2] + 3.0 + i * 5.0, y, 1)
        for j in range(4):
            b.add("carrot", [DEN_E[1] - 1.9 + (j % 2 - 0.5) * 1.0, y + 3.0,
                             DEN_E[2] + 3.0 + i * 5.0 + (j // 2 - 0.5) * 1.3], [0.8, 1.5, 0.8], ORANGE,
                  collide=False, r=[0.4 * (j - 1.5), 0.0, 0.3])
    rig(b, "cabinet_rabbits", -42.0, y + 0.06, 0.0, pts=[(-55.0, y, -2.4), (-42.0, y, -2.4), (-42.0, y, 18.0), (-52.0,
        y, 19.6), (-42.0, y, 30.0), (-33.0, y, 21.0), (-32.0, y, 6.0), (-31.0, y, -2.4), (-42.0, y, -15.0), (-51.0, y,
            -13.0)], n=7)
    room(b, "the burrows", -42.0, y, 4.0, [(-55.4, -4.0), (-32.0, 11.0), (-42.0, 26.0), (-42.0, 40.0)], snap=True)
    room(b, "the rabbits' smoking room", -42.0, y, -13.0, [(-54.0, -13.0), (-33.0, -12.6)], snap=True)
    room(b, "the nursery", -48.0, y, 24.8, [(-53.8, 16.8)], snap=True)
    room(b, "the carrot larder", -34.6, y, 27.6, [(-36.0, 17.0)], snap=True)


def _tunnels(b: ArenaArea) -> None:
    """Out under the square to the hat in the park, and under the garden to
    the mausoleum."""
    low = WL - 2.0
    # ---- the square's: two steps down, on to the stairs up inside the hat
    x0, x1, z0, z1 = TUNNEL_P
    _bx(b, x0 - 1.2, x0, low - 1.0, 0.0, Z1, z1 + 1.2, CLAY)
    _bx(b, x1, x1 + 1.2, low - 1.0, 0.0, Z1, z1 + 1.2, CLAY)
    _bx(b, x0, x1, low - 1.0, 0.0, z1, z1 + 1.2, CLAY)
    _bx(b, x0, x1, low - 1.0, low, Z1, z1, "#8a5a30")
    _flight(b, "z", Z1 + 3.4, Z1, x0, x1, low, WL, 2, "#d88a4a", fill=low)
    _gx(b, x0, x1, low, low + 0.06, Z1 + 3.4, 72.0, "#3ab85a", studs=True)
    _bx(b, x0, x1, -1.4, 0.0, Z1, 75.0, CLAY)
    _flight(b, "z", 72.0, 88.0, x0, x1, low, PARK_Y, 13, "#e8a05a", fill=low)
    for z in (50.0, 58.0, 66.0):
        _carrot_lamp(b, (x0 + x1) / 2.0, -1.4, z, 0.95)
    # ---- the garden's
    x0, x1, z0, z1 = TUNNEL_M
    _bx(b, x0, x1, low - 1.0, 0.0, z0 - 1.2, z0, CLAY)
    _bx(b, x0, x1, low - 1.0, 0.0, z1, z1 + 1.2, CLAY)
    _bx(b, x0 - 1.2, x0, low - 1.0, 0.0, z0 - 1.2, z1 + 1.2, CLAY)
    _bx(b, x0, x1, low - 1.0, low, z0, z1, "#8a5a30")
    _flight(b, "x", X0 - 3.4, X0, z0, z1, low, WL, 2, "#d88a4a", fill=low)
    _gx(b, -68.0, X0 - 3.4, low, low + 0.06, z0, z1, "#3ab85a", studs=True)
    _bx(b, -73.4, x1, -1.4, 0.0, z0, z1, CLAY)
    _flight(b, "x", -68.0, -84.0, z0, z1, low, MAUS_Y, 13, "#8a86a4", fill=low)
    _carrot_lamp(b, -66.0, -1.4, (z0 + z1) / 2.0, 0.9)
    room(b, "the burrow under the square", -42.0, low, 57.0, [(-42.0, 65.0)], snap=True)


# ========================================================= the hall of escapes
ESC = (27.6, IX1, ZB + H, 21.8)
SAFE = (27.6, IX1, 23.0, IZ1)
TANK = (43.2, 6.0)


def _escapes(b: ArenaArea, walls: Walls) -> None:
    y = WL
    x0, x1, z0, z1 = ESC
    paint_room(b, walls, ESC, WL, C0, "#1f86a8")
    _bands(b, walls, ESC, WL, C0, [(y, y + 0.7, 0.3, IRON, ""), (y + 0.7, y + 3.6, 0.16, "#e8b83a", ""), (y + 3.6,
        y + 4.0, 0.36, IRON, "metal"),
                                   (C0 - 1.0, C0, 0.5, IRON, "")])
    _tiles(b, ESC, WL, "#dfe8f0", "cab_drain", 8.0)
    ceiling(b, ESC, C0, "#c8e4f0")
    # ---- the water torture cell, a guest of honour in it upside down
    tx, tz = TANK
    b.cyl([tx, y + 0.5, tz], [15.0, 1.0, 15.0], "#e8b83a")
    b.cyl([tx, y + 0.94, tz], [15.4, 0.3, 15.4], CRIMSON)
    _bx(b, tx - 3.4, tx + 3.4, y + 1.0, y + 2.2, tz - 3.4, tz + 3.4, WALNUT_DARK)
    _bx(b, tx - 3.0, tx + 3.0, y + 2.2, y + 10.6, tz - 3.0, tz + 3.0, "#5ac8ff", material="glass", alpha=0.34)
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            _bx(b, tx + sx * 3.2 - 0.25, tx + sx * 3.2 + 0.25, y + 2.2, y + 11.6, tz + sz * 3.2 - 0.25,
                tz + sz * 3.2 + 0.25, GOLD, material="metal")
    for yy in (y + 2.2, y + 6.6, y + 11.0):
        for s in (-1.0, 1.0):
            _bx(b, tx - 2.95, tx + 2.95, yy, yy + 0.5, tz + s * 3.2 - 0.2, tz + s * 3.2 + 0.2, GOLD, material="metal")
            _bx(b, tx + s * 3.2 - 0.2, tx + s * 3.2 + 0.2, yy, yy + 0.5, tz - 2.95, tz + 2.95, GOLD, material="metal")
    _bx(b, tx - 3.6, tx + 3.6, y + 11.5, y + 12.3, tz - 3.6, tz + 3.6, WALNUT_DARK)
    rig(b, "cabinet_tank", tx, y + 2.3, tz, h=8.2, r=2.9)
    # the clock that says how long it has been
    b.cyl([x1 - 0.4, y + 9.6, 6.0], [4.6, 0.5, 4.6], IRON, collide=False, r=[0, 0, math.pi / 2])
    b.cyl([x1 - 0.7, y + 9.6, 6.0], [4.0, 0.2, 4.0], WHITE, collide=False, r=[0, 0, math.pi / 2])
    rig(b, "cabinet_stopwatch", x1 - 0.86, y + 9.6, 6.0, -math.pi / 2, r=1.8)
    # ---- somebody in a straitjacket, hung by the heels; the chains
    rig(b, "cabinet_straitjacket", 36.0, C0, -17.0)
    for x, z, n in ((31.0, -24.0, 5), (54.0, -4.0, 6), (32.0, 16.0, 4), (50.0, -18.0, 5)):
        rig(b, "cabinet_chain", x, C0, z, n=n + 3, seed=int(x))
    # ---- a cell nobody has ever stayed in: its door is open, its bars are bent
    for k in range(3):
        b.cyl([49.6, y + 4.6, -28.6 + k * 0.98], [0.34, 9.2, 0.34], IRON, material="metal")
    for k in range(10):
        if 3 <= k <= 6:
            continue
        b.cyl([50.4 + k * 0.92, y + 4.6, -19.4], [0.34, 9.2, 0.34], IRON, material="metal")
    _bx(b, 49.4, 49.9, y + 9.0, y + 9.6, z0 + 0.06, -19.2, IRON, material="metal")
    _bx(b, 49.9, x1 - 0.06, y + 9.0, y + 9.6, -19.65, -19.15, IRON, material="metal")
    _wall_off(b, 49.45, 49.75, y, y + 9.0, z0 + 0.06, -26.4)
    stamp(b, [B(0, 0, 0, 3.0, 1.5, 6.4, WALNUT_DARK), B(0, 1.5, 0.3, 2.8, 0.5, 5.6, "#c8ccd8"), R(0, 2.0, -2.2, 2.2,
        0.6, 1.2, WHITE)], x1 - 1.7, -25.6, y)
    b.box([54.0, y + 5.4, z0 + 0.1], [5.0, 4.0, 0.08], "#1f86a8", collide=False, decal="cab_tally")
    # ---- a padlock as tall as a door, and the key to it; the milk churn, the trunk
    stamp(b, [B(0, 0, 0, 6.0, 5.4, 2.4, GOLD, m="metal"), B(0, 0.5, 1.24, 5.0, 4.4, 0.1, GOLD_DARK, ghost=True), C(0,
        2.0, 1.32, 1.4, 1.4, 0.1, IRON, ghost=True),
              B(0, 1.0, 1.36, 0.6, 1.6, 0.1, IRON, ghost=True), B(-1.9, 5.4, 0, 0.9, 3.0, 0.9, "#dfe6f2", m="metal"),
              B(1.9, 5.4, 0, 0.9, 3.0, 0.9, "#dfe6f2", m="metal"), B(0, 8.4, 0, 4.7, 0.9, 0.9, "#dfe6f2", m="metal")],
          55.2, 16.2, y, 3)
    stamp(b, [B(0, 0, 0, 7.0, 0.7, 0.8, "#dfe6f2", m="metal"), B(3.0, 0, 1.0, 0.8, 0.7, 1.4, "#dfe6f2", m="metal"),
              B(1.6, 0, 1.0, 0.7, 0.7, 1.2, "#dfe6f2", m="metal"),
              C(-4.4, 0, 0, 2.6, 0.7, 2.6, "#dfe6f2", m="metal")], 33.6, 12.0, y, 1)
    stamp(b, [C(0, 0, 0, 3.0, 3.6, 3.0, "#c8d0dc", m="metal"), C(0, 3.6, 0, 1.9, 1.0, 1.9, "#c8d0dc", m="metal"), C(0,
        4.6, 0, 2.2, 0.3, 2.2, IRON, m="metal")], 31.0, -11.6, y)
    stamp(b, [B(0, 0, 0, 4.4, 2.8, 3.0, CRIMSON), B(0, 2.8, 0, 4.6, 0.6, 3.2, CRIMSON), B(0, 0.4, 1.54, 0.4, 3.0, 0.1,
        IRON, ghost=True),
              B(-1.4, 0.4, 1.54, 0.3, 3.0, 0.1, IRON, ghost=True), B(1.4, 0.4, 1.54, 0.3, 3.0, 0.1, IRON,
                                                                     ghost=True)], 44.0, -26.6, y)
    # handcuffs, by size, on the wall by the door
    b.box([x0 + 0.1, y + 8.0, 9.6], [9.0, 4.4, 0.1], "#1f86a8", collide=False, decal="cab_cuffs", r=[0, math.pi / 2,
        0])
    wall_sign(b, "z+", z0 + 0.05, 44.4, y + 10.4, 9.0, 1.2, "ESCAPED: 212  STILL HERE: 1", IRON, "#ffe08a")
    for x, z in ((36.0, -3.0), (52.0, -10.0), (43.2, 17.4)):
        hang(b, [C(0, -1.4, 0, 0.16, 1.4, 0.16, IRON, ghost=True), K(0, -2.4, 0, 3.6, 1.1, 3.6, "#e8b83a",
                                                                     ghost=True),
                 S(0, -2.9, 0, 1.6, 1.0, 1.6, "#fff2c0", m="neon", ghost=True)], x, C0, z)
    room(b, "the hall of escapes", 34.0, y, 3.0, [(54.0, -13.0), (53.6, -23.0), (38.0, -20.0), (50.0, 18.0)],
         snap=True)

    # ---- the strongroom through its round door, which stands open
    paint_room(b, walls, SAFE, WL, C0, "#8a94b0")
    _bands(b, walls, SAFE, WL, C0, [(y, y + 0.7, 0.3, IRON, "metal"), (C0 - 1.0, C0, 0.5, GOLD, "metal")])
    _tiles(b, SAFE, WL, "#c8a050", "cab_checker", 8.0)
    ceiling(b, SAFE, C0, "#d8def0")
    b.cyl([36.9, y + 5.2, 28.6], [9.8, 1.8, 9.8], "#c8d0dc", collide=False, material="metal", r=[0, 0, math.pi / 2])
    b.cyl([35.9, y + 5.2, 28.6], [8.0, 0.4, 8.0], GOLD, collide=False, material="metal", r=[0, 0, math.pi / 2])
    _wall_off(b, 35.7, 37.9, y, y + 10.2, 23.6, 33.6)
    rig(b, "cabinet_vaultwheel", 35.5, y + 5.2, 28.6, -math.pi / 2)
    for face, at, us in (("x+", SAFE[0], (36.0, 41.0)), ("x-", SAFE[1], (26.6, 40.6)), ("z-", SAFE[3], (31.0, 38.0,
        45.0, 52.0))):
        for u in us:
            b.box(_on(face, at + (0.05 if face[1] == "+" else -0.05), u, y + 5.4, 0.1),
                  [6.6 if face[0] == "z" else 4.6, 9.4, 0.2], "#6a748e",
                  decal="cab_safes", r=[0, YAW[face], 0])
    stamp(b, _case(4.0, 4.0), 44.4, 33.6, y)
    stamp(b, [R(0, 0, 0, 2.6, 0.7, 2.6, CRIMSON), S(-1.2, 0.2, 1.2, 0.4, 0.4, 0.4, GOLD), S(1.2, 0.2, 1.2, 0.4, 0.4,
        0.4, GOLD)], 44.4, 33.6, y + 3.0)
    wall_sign(b, "z-", 31.6, 44.4, y + 1.6, 3.4, 1.5, "THE SECRET", CRIMSON_DARK, "#ffe08a")
    for k, (x, z, n) in enumerate(((30.0, 27.0, 5), (32.4, 25.6, 3), (50.6, 40.8, 6), (52.6, 39.4, 4), (31.0, 41.0,
        4))):
        for j in range(n):
            b.cyl([x + 0.1 * (j % 2), y + 0.25 + j * 0.5, z], [2.2, 0.5, 2.2], GOLD if j % 2 else "#ffd86a",
                  material="metal")
    for x, z in ((57.0, 26.0), (34.0, 40.6)):
        stamp(b, [R(0, 0, 0, 2.6, 2.2, 2.4, "#c8a878"), C(0, 2.1, 0, 1.0, 0.5, 1.0, "#a8885a")], x, z, y)
    _cabinet(b, 55.0, 33.4, WL, "x-", "spade", "spade_down", step=6.2)
    for x in (34.0, 50.0):
        hang(b, _lamp_ring(2.6, 1.8, 6), x, C0, 34.0)
    room(b, "the strongroom", 40.6, y, 38.6, [(40.0, 26.0), (49.6, 27.4), (38.6, 41.0)], snap=True)


# ========================================================== the cups and balls
def _cups(b: ArenaArea, w: Walls) -> None:
    y = CUPS
    top = -0.6
    x0, x1, z0, z1 = AUD
    paint_room(b, w, AUD, CUPS, top, "#1f9a6a")
    _bands(b, w, AUD, CUPS, top, [(y, y + 0.7, 0.3, GOLD_DARK, ""), (y + 0.7, y + 3.0, 0.16, CRIMSON, ""), (y + 3.0,
        y + 3.4, 0.36, GOLD, "metal"),
                                  (top - 0.9, top, 0.6, GOLD, "")])
    _tiles(b, AUD, CUPS, IVORY, "cab_marble", 9.0, [(-4.0, 4.0, -33.4, z1), (-4.0, 4.0, z0, -53.2)])
    _coffers(b, AUD, top)
    # ---- the table, and the three cups on it as tall as a house's door
    ta = (-21.0, 21.0, -47.4, -39.4)
    _bx(b, ta[0], ta[1], y, y + 3.4, ta[2], ta[3], CRIMSON_DARK)
    _bx(b, ta[0] - 0.4, ta[1] + 0.4, y + 3.4, y + 3.9, ta[2] - 0.4, ta[3] + 0.4, GOLD, material="metal")
    _gx(b, ta[0] + 0.2, ta[1] - 0.2, y + 3.9, y + 3.98, ta[2] + 0.2, ta[3] - 0.2, "#1a9a58", studs=True)
    for k in range(8):
        x = ta[0] + 2.6 + k * 5.26
        for zz, face in ((ta[3], "z+"), (ta[2], "z-")):
            _suit(b, SUITS[k % 4], [x, y + 1.8, zz + (0.1 if face == "z+" else -0.1)], 2.0, face, GOLD, 0.12, "metal")
    rig(b, "cabinet_cups", 0.0, y + 3.98, -43.4, h=6.4)
    for u in (-17.0, 17.0):
        wall_sign(b, "z-", z1, u, y + 8.4, 9.0, 1.3, "WHICH ONE IS IT UNDER", CRIMSON_DARK, "#ffe08a")
    # ---- the balls' store: a rack of them down the west side; dice to sit on
    for k in range(4):
        for j in range(2):
            b.add("sph", [x0 + 2.0, y + 1.5 + j * 2.7, -58.0 + k * 3.4 + 0.6 * j], [2.8, 2.8, 2.8], (CRIMSON,
                "#2a62c8", GOLD, "#e8743a")[(k + j) % 4])
    for k, (x, z, c) in enumerate(((26.0, -35.0, CRIMSON), (28.4, -39.0, "#2a62c8"), (25.6, -58.0, IVORY), (-26.0,
        -35.4, "#e8743a"))):
        b.add("rbox", [x, y + 1.4, z], [2.8, 2.8, 2.8], c)
        for dx, dz in ((-0.7, -0.7), (0.7, 0.7), (0, 0), (0.7, -0.7), (-0.7, 0.7))[:2 + k]:
            b.cyl([x + dx, y + 2.82, z + dz], [0.55, 0.06, 0.55], WHITE if c != IVORY else JET, collide=False)
    # dominoes along the east wall, one of them always just about to go
    for k in range(6):
        b.box([x1 - 2.4, y + 2.6, -62.0 + k * 2.5], [2.6, 5.2, 0.8], IVORY if k % 2 else JET)
        for yy in (1.4, 3.8):
            b.cyl([x1 - 2.4, y + yy, -62.0 + k * 2.5 + 0.42], [0.6, 0.06, 0.6], JET if k % 2 else WHITE,
                  collide=False, r=[math.pi / 2, 0, 0])
    for x in (-24.0, 24.0):
        for z in (-37.0, -52.0):
            hang(b, [C(0, -0.5, 0, 3.0, 0.5, 3.0, GOLD, m="metal", ghost=True), S(0, -1.5, 0, 2.4, 1.5, 2.4, LAMP,
                                                                                  m="neon", ghost=True)], x, top, z)
    room(b, "the cups and balls", 0.0, y, -36.2, [(-25.6, -50.0), (24.4, -48.0), (-14.0, -56.0), (14.0, -56.0)],
         snap=True)


def _trap_room(b: ArenaArea, w: Walls) -> None:
    y = TRAP
    top = BOARDS - 0.6
    x0, x1, z0, z1 = STAGE
    paint_room(b, w, STAGE, TRAP, top, "#b85a3a")
    _bands(b, w, STAGE, TRAP, top, [(y, y + 0.7, 0.3, WALNUT_DARK, ""), (top - 0.8, top, 0.4, WALNUT_DARK, "")],
           solid=True)
    _tiles(b, STAGE, TRAP, "#a8703a", "planks", 12.0)
    for r in carve(STAGE, [TRAP_W, TRAP_E]):
        ceiling(b, r, top, "#e8c88a")
    # ---- posts and beams, painted like barbers' poles
    for x in (-24.0, -12.0, 12.0, 24.0):
        for z in (-90.0, -70.6):
            b.cyl([x, (y + top) / 2.0, z], [1.2, top - y, 1.2], CRIMSON if abs(x) > 20 else "#2a62c8")
            for k in range(3):
                b.cyl([x, y + 2.0 + k * 3.2, z], [1.32, 0.8, 1.32], WHITE, collide=False)
    # ---- the star trap's lift: a platform, its ropes over their wheels
    _bx(b, -4.2, 4.2, y, y + 0.5, -80.8, -72.4, WALNUT)
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            _bx(b, sx * 4.0 - 0.3, sx * 4.0 + 0.3, y + 0.5, top, -76.6 + sz * 4.0 - 0.3, -76.6 + sz * 4.0 + 0.3,
                WALNUT_DARK)
    rig(b, "cabinet_lift", 0.0, y + 0.5, -76.6, top=top - y - 0.6)
    stamp(b, [B(-1.8, 0, 0, 0.5, 4.0, 1.6, WALNUT_DARK), B(1.8, 0, 0, 0.5, 4.0, 1.6, WALNUT_DARK), B(0, 0, 0, 4.4,
        0.4, 2.4, WALNUT)], 8.4, -76.6, y, 1)
    rig(b, "cabinet_windlass", 8.4, y + 3.0, -76.6, math.pi / 2)
    # ---- a box as big as a wardrobe with a handle on the side of it
    stamp(b, [B(0, 0, 0, 5.6, 5.0, 5.6, "#2a62c8"), B(0, 0, 0, 6.0, 0.6, 6.0, GOLD, m="metal"), B(0, 4.8, 0, 6.0, 0.4,
        6.0, GOLD, m="metal"),
              B(0, 1.2, 2.86, 3.4, 3.2, 0.1, GOLD, ghost=True), B(3.2, 2.4, 0, 0.8, 0.4, 0.4, GOLD, m="metal",
                                                                  ghost=True)], -18.0, -80.6, y)
    rig(b, "cabinet_jackbox", -18.0, y + 5.2, -80.6)
    # scenery stacked against the walls: a moon, a cloud, a wave, a tree
    for x, dec, c in ((-6.0, "cab_flat_moon", "#26337f"), (1.4, "cab_flat_sea", "#2a62c8"), (17.4, "cab_flat_moon",
        "#5a2f9a"), (24.6, "cab_flat_sea", "#1c8f94")):
        b.box([x, y + 4.4, z0 + 0.7], [6.6, 8.6, 0.5], c, decal=dec)
    for k, (x, z) in enumerate(((20.0, -73.4), (23.4, -77.0), (-28.0, -90.0))):
        stamp(b, [B(0, 0, 0, 3.6, 2.4, 2.6, "#c8a060"), B(0, 2.4, 0, 3.8, 0.5, 2.8, "#a88040")], x, z, y, k)
    for x in (-32.0, -10.0, 14.0, 32.0):
        hang(b, [C(0, -0.4, 0, 2.6, 0.4, 2.6, GOLD, m="metal", ghost=True), S(0, -1.3, 0, 2.0, 1.3, 2.0, LAMP,
                                                                              m="neon", ghost=True)], x, top, -84.0)
    room(b, "the trap room", 0.0, y, -69.0, [(-14.0, -72.6), (16.0, -88.0), (-34.0, -89.6), (33.0, -70.0)], snap=True)
    # ---- the pipe tunnel round from the Hall of Escapes
    r = PASS_E
    paint_room(b, w, r, WL, C0, "#1c8f94", ceil="#dff4f0")
    _tiles(b, r, WL, "#dfe8f0", "cab_drain", 8.0, [(34.0, 39.6, -64.4, -56.0)])
    for k, (yy, c) in enumerate(((WL + 8.0, CRIMSON), (WL + 9.4, GOLD), (WL + 10.8, "#2a62c8"), (WL + 6.6,
        "#e8743a"))):
        b.cyl([r[0] + 0.9, yy, -47.5], [0.9, 33.6, 0.9], c, collide=False, r=[math.pi / 2, 0, 0], material="metal")
        for z in (-60.0, -48.0, -36.0):
            b.cyl([r[0] + 0.9, yy, z], [1.2, 0.6, 1.2], IVORY, collide=False, r=[math.pi / 2, 0, 0])
    for z in (-36.0, -47.0, -57.0):
        hang(b, [C(0, -0.3, 0, 2.4, 0.3, 2.4, IRON, m="metal", ghost=True), S(0, -1.1, 0, 1.8, 1.2, 1.8, "#fff2c0",
                                                                              m="neon", ghost=True)], 38.6, C0, z)
    rig(b, "cabinet_drips", r[0] + 1.4, WL + 6.0, -40.0, floor=WL)
    room(b, "the pipe tunnel", 38.4, WL, -46.0, [(38.4, -40.0)], snap=True)


# =============================================================== the grounds
PARK_Y, MAUS_Y = 1.2, 2.0
TUNNEL_P = (-46.0, -38.0, Z1, 88.0)        # the burrow under the square, to the hat in the park
TUNNEL_M = (-84.0, X0, -6.4, 1.6)          # the one under the garden, to the mausoleum
PAVE = 0.5
FLAG, KERB = "#a49cb8", "#d8d0e4"
GARDEN = [((-92.0, X0, 10.0, Z1), 0.6), ((-92.0, X0, ZB - H, 10.0), MAUS_Y),
          ((-92.0, -TX, -66.0, ZB - H), G), ((-92.0, -TX, ZN, -66.0), 6.0), ((-92.0, 26.0, -110.0, ZN), 6.0)]


def _ground(b: ArenaArea) -> None:
    m = b.margin
    whole = rect(-b.half_x - m, b.half_x + m, -b.half_z - m, b.half_z + m)
    px0, px1, pz0, pz1 = TUNNEL_P
    mx0, mx1, mz0, mz1 = TUNNEL_M
    holes = [rect(X0, X1, ZB - H, Z1), rect(-TX, TX, ZN, ZB - H), rect(X1, TOWER[1] + T, TOWER[2] - T, TOWER[3] + T),
             rect(px0 - 1.2, px1 + 1.2, pz0, pz1 + 1.2), rect(mx0 - 1.2, mx1, mz0 - 1.2, mz1 + 1.2)]
    pieces = carve(whole, holes)
    plate(b, pieces, 0.0, 0.6, GROUND)
    plate(b, pieces, -0.6, 5.4, "#3a3446")


def _lay(b: ArenaArea, laid: List[Rect], area: Rect, top: float, colour: str, decal: str = "", size: float = 8.0,
         studs: bool = False, base: float = 0.0) -> None:
    """A piece of paving or lawn round whatever is laid already."""
    for r in carve(area, laid):
        if r[1] - r[0] < 1e-3 or r[3] - r[2] < 1e-3:
            continue
        _bx(b, r[0], r[1], base, top, r[2], r[3], colour, studs=studs)
        if decal:
            tiled(b, r, top, colour, decal, size)
    laid.append(area)


def _lamp(b: ArenaArea, x: float, z: float, y: float, h: float = 10.0) -> None:
    """A gas lamp."""
    b.cyl([x, y + 0.5, z], [1.6, 1.0, 1.6], JET)
    b.cyl([x, y + h / 2.0, z], [0.5, h, 0.5], JET)
    b.box([x, y + h - 0.8, z], [2.4, 0.2, 0.2], JET, collide=False)
    b.box([x, y + h + 0.1, z], [1.5, 0.3, 1.5], GOLD, collide=False, material="metal")
    b.box([x, y + h + 1.2, z], [1.3, 1.9, 1.3], LAMP, collide=False, material="neon")
    b.box([x, y + h + 2.3, z], [1.9, 0.4, 1.9], JET, collide=False)
    b.cone([x, y + h + 3.0, z], [1.7, 1.1, 1.7], JET, collide=False)


def _tree(b: ArenaArea, x: float, z: float, y: float, s: float = 1.0, leaf: str = "#2f9a5a", k: int = 0) -> None:
    """A plane tree, clipped into blocks the way the square's committee likes."""
    b.cyl([x, y + 4.4 * s, z], [1.6 * s, 8.8 * s, 1.6 * s], "#8a6a4a")
    dark = "#22804a"
    for dx, dy, dz, w, h, c in ((0, 10.0, 0, 8.6, 5.4, leaf), (2.6, 12.6, 1.6, 5.4, 4.4, dark), (-2.4, 13.2, -1.8,
        5.2, 4.6, leaf),
                                (0.4, 15.6, 0.2, 4.6, 3.6, dark if k % 2 else leaf)):
        b.add("rbox", [x + dx * s, y + dy * s, z + dz * s], [w * s, h * s, w * s * 0.94], c, collide=False)


def _square(b: ArenaArea, rng: random.Random) -> None:
    """The square in front: flagstones, the cobbled street, the little park."""
    laid: List[Rect] = [rect(X0, X1, ZB - H, Z1), rect(PODIUM[0], PODIUM[1], Z1, 57.6)]
    for s in (-1.0, 1.0):
        laid.append(rect(s * 19.6 - 4.2, s * 19.6 + 4.2, 47.0, 55.0))
    # a red carpet from the kerb to the steps
    _lay(b, laid, (-9.0, 9.0, 57.6, 61.4), 0.6, CRIMSON, studs=True)
    _lay(b, laid, (-9.8, 9.8, 57.6, 61.4), 0.56, GOLD)
    for k in range(23):
        x = -92.0 + k * 8.0
        _lay(b, laid, (x, x + 8.0, Z1, 61.4), PAVE, FLAG if k % 2 else "#958da8", studs=True)
    _lay(b, laid, (-92.0, 92.0, 61.4, 62.0), PAVE, KERB)
    # the park, and the kerb round it
    px0, px1, pz0, pz1 = PARK
    laid.append(PARK)
    _lay(b, laid, (px0 - 3.0, px1 + 3.0, pz0 - 2.0, pz1 + 3.0), PAVE, FLAG, studs=True)
    # the street round it, and the far pavement
    _lay(b, laid, (-92.0, 92.0, 106.0, 110.0), PAVE, FLAG, studs=True)
    _lay(b, laid, (-92.0, 92.0, 62.0, 106.0), 0.08, COBBLE, "cab_cobble", 9.0)
    # ---- the park: a lawn a step up behind a low wall and gilt railings
    hx, hz = PARK_HAT
    stair_hole = rect(TUNNEL_P[0], TUNNEL_P[1], 75.0, TUNNEL_P[3])
    for r in carve(PARK, [stair_hole]):
        _bx(b, r[0], r[1], 0.0, PARK_Y, r[2], r[3], "#3aa850", studs=True)
    gates = {"z-": [(-4.0, 4.0), (30.0, 37.0)], "z+": [(-4.0, 4.0)], "x-": [], "x+": [(82.0, 89.0)]}
    for side, axis, at, lo, hi in (("z-", "x", pz0 + 0.3, px0, px1), ("z+", "x", pz1 - 0.3, px0, px1),
                                   ("x-", "z", px0 + 0.3, pz0 + 0.6, pz1 - 0.6), ("x+", "z", px1 - 0.3, pz0 + 0.6,
                                                                                  pz1 - 0.6)):
        _rail_gaps(b, axis, at, lo, hi, PARK_Y, gates[side], colour=JET, height=2.8, pitch=2.0)
        for g0, g1 in gates[side]:
            for u in (g0 - 0.5, g1 + 0.5):
                x, z = (u, at) if axis == "x" else (at, u)
                _bx(b, x - 0.8, x + 0.8, PARK_Y, PARK_Y + 4.0, z - 0.8, z + 0.8, IVORY)
                b.add("sph", [x, PARK_Y + 4.8, z], [1.7, 1.7, 1.7], GOLD, collide=False, material="metal")
    # its paths
    for r in ((-3.4, 3.4, pz0 + 0.6, pz1 - 0.6), (3.4, px1 - 0.6, 84.4, 88.0), (-29.0, -3.4, 84.4, 88.0), (31.0, 36.0,
        pz0 + 0.6, 84.4)):
        _gx(b, r[0], r[1], PARK_Y, PARK_Y + 0.07, r[2], r[3], "#e0c890", studs=True)
    # ---- the founder's monument: what was left of them
    _bx(b, -5.6, 5.6, PARK_Y, PARK_Y + 0.9, 80.6, 91.8, IVORY, studs=True)
    _bx(b, -4.2, 4.2, PARK_Y + 0.9, PARK_Y + 1.8, 82.0, 90.4, FLAG, studs=True)
    _bx(b, -2.6, 2.6, PARK_Y + 1.8, PARK_Y + 6.8, 83.6, 88.8, IVORY)
    _bx(b, -3.0, 3.0, PARK_Y + 6.8, PARK_Y + 7.3, 83.2, 89.2, GOLD, material="metal")
    for s in (-1.0, 1.0):
        b.add("rbox", [s * 0.9, PARK_Y + 7.7, 86.4], [1.2, 0.8, 2.4], JET)
        b.add("rbox", [s * 0.9, PARK_Y + 8.7, 85.8], [1.2, 1.6, 1.3], JET)
    rig(b, "cabinet_founder", 0.0, PARK_Y + 7.3, 86.2)
    wall_sign(b, "z-", 83.6, 0.0, PARK_Y + 4.6, 4.4, 2.6, "OBSIDIO THE GREAT 1852-1911 AND A BIT OF 1912", NIGHT_DEEP,
              "#ffe08a")
    # ---- the hat on the lawn, the burrow's front door
    _park_hat(b)
    # ---- trees, benches, lamps
    for k, (x, z) in enumerate(((-22.0, 78.6), (-20.0, 95.0), (18.0, 78.4), (20.0, 95.4), (44.0, 78.6), (50.0,
        95.0))):
        _tree(b, x, z, PARK_Y, 0.95 + 0.1 * (k % 3), k=k, leaf="#38a862" if k % 2 else "#2f9a5a")
    for x, z, q in ((10.0, 90.2, 2), (-14.0, 90.2, 2), (40.0, 90.2, 2), (24.0, 82.0, 0)):
        stamp(b, fx.bench(6.0, "#c83a4a", JET), x, z, PARK_Y, q)
    for x, z, y in ((-10.0, 79.0, PARK_Y), (10.0, 79.0, PARK_Y), (-27.0, 60.0, PAVE), (27.6, 60.0, PAVE), (-56.0,
        60.0, PAVE), (58.0, 60.0, PAVE),
                    (-84.0, 60.0, PAVE), (84.0, 60.0, PAVE), (54.0, 87.0, PARK_Y), (-70.0, 107.0, PAVE), (0.0, 108.0,
                        PAVE), (70.0, 107.0, PAVE)):
        _lamp(b, x, z, y)
    # ---- the red kiosk: rung up from it lately, nobody heard of since
    _kiosk(b, KIOSK[0], KIOSK[1] - 7.6, PAVE)
    # ---- a motor cab at the kerb, its flag down
    _cab(b, -34.0, 64.8)
    # the pillar box, the news stand, a barrow of flowers
    stamp(b, [C(0, 0, 0, 2.2, 0.5, 2.2, JET), C(0, 0.5, 0, 1.9, 4.6, 1.9, CRIMSON), C(0, 5.1, 0, 2.2, 0.5, 2.2,
        CRIMSON), B(0, 3.9, 0.94, 1.0, 0.2, 0.1, JET, ghost=True)],
          46.0, 59.4, PAVE)
    stamp(b, [B(0, 0, 0, 6.0, 3.2, 2.6, "#2a62c8"), B(0, 3.2, 0, 6.4, 0.3, 3.0, IVORY), B(-2.8, 3.5, -0.9, 0.3, 4.4,
        0.3, IVORY), B(2.8, 3.5, -0.9, 0.3, 4.4, 0.3, IVORY),
              B(0, 7.9, 0.2, 7.0, 0.4, 4.0, CRIMSON), B(-1.6, 3.5, 0.2, 2.2, 0.5, 1.4, WHITE), B(1.4, 3.5, 0.2, 2.2,
                  0.8, 1.4, WHITE)], -50.0, 48.6, PAVE)
    wall_sign(b, "z+", 49.9, -50.0, PAVE + 1.7, 5.0, 1.8, "MAGICIAN VANISHES LATEST", WHITE, JET)
    rig(b, "wd_npc", -50.0, PAVE, 46.8, 0.0, act="wave", look="newsboy", seed=5)
    stamp(b, [B(0, 1.4, 0, 6.0, 0.4, 3.4, "#1c8f94"), B(-2.4, 0, 0, 0.3, 1.4, 0.3, WALNUT), C(1.6, 0, 1.8, 2.2, 0.02,
        0.4, WALNUT, ghost=True)] +
          [B(1.8, 0, s * 1.5, 0.4, 1.4, 0.4, WALNUT) for s in (-1, 1)] +
          [S(-2.2 + (k % 5) * 1.1, 1.8, -0.9 + (k // 5) * 1.7, 1.1, 1.3, 1.1, ("#ff7ab8", GOLD, CRIMSON, "#c8a0ff",
                                                                               WHITE)[k % 5]) for k in range(10)],
          52.0, 49.0, PAVE)
    # ---- the doorman, tipping his hat (and what is under it)
    rig(b, "cabinet_doorman", 11.4, G, 47.6, 0.0)
    rig(b, "cabinet_vancab", 0.0, 0.1, 103.6, half=84.0)
    room(b, "the porch", 0.0, G, 47.4, [(-8.0, 47.0)], snap=True)
    room(b, "the square", 0.0, 0.1, 67.0, [(-60.0, 66.0), (62.0, 68.0), (22.0, 68.0), (70.0, 90.0), (-70.0, 88.0)],
         snap=True)
    room(b, "the park", 14.0, PARK_Y, 86.2, [(-14.0, 82.0), (46.0, 86.0), (27.0, 93.0)], snap=True)


def _park_hat(b: ArenaArea) -> None:
    """A top hat twenty-two across on the lawn; the stairs down to the
    burrows are inside it."""
    cx, cz = PARK_HAT
    r, top = 11.0, 17.0
    y = PARK_Y
    door = rect(cx - 3.0, cx + 3.0, cz + 6.0, cz + 14.0)
    way = rect(cx + 6.0, cx + 14.0, cz + 1.0, cz + 7.0)
    for k, piece in enumerate(_disc(cx, cz, r, r - 2.0)):
        base = y
        for d in (door, way):
            if piece[0] < d[1] and piece[1] > d[0] and piece[2] < d[3] and piece[3] > d[2]:
                for q in carve(piece, [d]):
                    _bx(b, q[0], q[1], y, y + 8.6, q[2], q[3], JET)
                base = y + 8.6
        _bx(b, piece[0], piece[1], base, top, piece[2], piece[3], JET if k % 2 else JET_SHEEN)
    for piece in _disc(cx, cz, r):
        _bx(b, piece[0], piece[1], top, top + 0.8, piece[2], piece[3], JET_SHEEN, studs=True)
    for piece in _cut(_disc(cx, cz, r + 0.6, r), [door, way]):
        _bx(b, piece[0], piece[1], y + 1.4, y + 4.6, piece[2], piece[3], CRIMSON)
    # the brim, on the grass
    for piece in _cut(_disc(cx, cz, r + 5.0, r), [rect(-60, 60, 60, PARK[2] + 0.7), rect(-60, 60, PARK[3] - 0.7, 120),
                                                  rect(-80, PARK[0] + 0.7, 60, 120)]):
        _bx(b, piece[0], piece[1], y, y + 0.7, piece[2], piece[3], JET, studs=True)
    for piece in (rect(cx - 3.0, cx + 3.0, cz + 8.0, cz + 11.0),):
        _gx(b, piece[0], piece[1], y, y + 0.06, piece[2], piece[3], CRIMSON)
    e = 0.3
    x0, x1, _z0, z1 = TUNNEL_P
    _rail(b, "z", x0 - e, 76.4, z1, y, colour=IVORY)
    _rail(b, "z", x1 + e, 76.4, z1, y, colour=IVORY)
    for dx, dz in ((-6.8, 5.0), (6.8, -4.0), (-6.8, -4.0)):
        _carrot_lamp(b, cx + dx, top, cz + dz, 1.0)
    rig(b, "cabinet_parkrabbit", cx, top + 0.8, cz)
    room(b, "the hat in the park", cx, y, cz + 5.0, [], roam=True, snap=True)


def _kiosk(b: ArenaArea, x: float, z: float, y: float) -> None:
    """A telephone kiosk that is one of the hearts' two cabinets: nobody has
    ever got through."""
    parts = [B(0, 0, 0, 7.6, 0.4, 5.8, IRON), B(0, 0.4, -2.55, 7.2, 1.6, 0.4, CRIMSON), B(-3.4, 0.4, 0.15, 0.4, 1.6,
        5.0, CRIMSON),
             B(3.4, 0.4, 0.15, 0.4, 1.6, 5.0, CRIMSON), B(0, 10.0, 0, 7.6, 1.4, 5.8, CRIMSON), B(0, 11.4, 0, 6.6, 0.8,
                 4.8, CRIMSON),
             B(0, 12.2, 0, 4.8, 0.5, 3.2, CRIMSON),
             B(0, 2.0, -2.6, 6.4, 8.0, 0.1, "#cfe8ff", m="glass", a=0.35), B(-3.4, 2.0, 0.15, 0.1, 8.0, 4.4,
                                                                             "#cfe8ff", m="glass", a=0.35),
             B(3.4, 2.0, 0.15, 0.1, 8.0, 4.4, "#cfe8ff", m="glass", a=0.35),
             B(0, 0.42, 0.15, 6.2, 0.06, 4.9, "#5a1020", ghost=True), B(0, 9.9, 0, 6.4, 0.1, 4.6, "#fff2c0", m="neon",
                                                                        ghost=True)]
    for sx in (-1, 1):
        for sz in (-2.55, 2.45):
            parts.append(B(sx * 3.4, 2.0, sz, 0.4, 8.0, 0.4, CRIMSON))
    for k in range(5):
        yy = 3.2 + k * 1.4
        parts += [B(0, yy, -2.6, 6.4, 0.16, 0.24, CRIMSON), B(-3.4, yy, 0.15, 0.24, 0.16, 4.6, CRIMSON), B(3.4, yy,
            0.15, 0.24, 0.16, 4.6, CRIMSON)]
    for k in (-1, 1):
        parts += [B(k * 1.3, 2.0, -2.6, 0.16, 8.0, 0.24, CRIMSON), B(-3.4, 2.0, 0.15 + k * 1.1, 0.24, 8.0, 0.16,
                                                                     CRIMSON), B(3.4, 2.0, 0.15 + k * 1.1, 0.24, 8.0,
                                                                                 0.16, CRIMSON)]
    # the telephone, off the hook
    parts += [B(0, 3.6, -2.2, 1.6, 2.0, 0.6, JET), B(0, 4.2, -1.86, 0.8, 0.8, 0.06, IVORY, ghost=True)]
    # the door, open
    parts += [B(3.75, 0.5, 4.0, 0.3, 9.4, 2.8, CRIMSON), B(3.75, 2.2, 4.0, 0.34, 7.0, 2.0, "#cfe8ff", m="glass",
                                                           a=0.35, ghost=True)]
    stamp(b, parts, x, z, y, 0)
    from ..kit import sign_decal
    b.box([x, y + 10.7, z + 2.94], [5.6, 0.9, 0.08], "#fff2c0", collide=False, decal=sign_decal("TELEPHONE",
        "#fff2c0", JET, 5.6 / 0.9))
    _suit(b, "heart", [x, y + 11.8, z + 2.46], 0.9, "z+", GOLD, 0.14, "metal")
    b.mark("cabinet", x, y + 0.4, z + 0.2, suit="heart", key="heart_down", out=b.at(x, y, z + 7.6), yaw=0.0)
    rig(b, "cabinet_swirl", x, y + 0.5, z, 0.0, key="heart_down", glow="#ff8a9a")


def _cab(b: ArenaArea, x: float, z: float) -> None:
    """A motor cab of the day, facing east."""
    y = 0.1
    stamp(b, [B(0, 1.2, 0, 12.0, 0.8, 5.4, JET), B(-1.6, 2.0, 0, 6.6, 3.2, 5.0, JET), B(-1.6, 5.2, 0, 7.0, 3.0, 5.2,
        "#2a62c8"),
              B(-1.6, 8.2, 0, 7.4, 0.4, 5.6, JET), B(4.2, 2.0, 0, 4.4, 2.6, 3.4, "#2a62c8"), B(6.55, 2.0, 0, 0.3, 2.6,
                  3.2, GOLD, m="metal"),
              B(-1.2, 5.6, 2.62, 2.4, 2.2, 0.06, "#ffe9a8", m="neon", ghost=True), B(-4.0, 5.6, 2.62, 1.6, 2.2, 0.06,
                  "#ffe9a8", m="neon", ghost=True),
              B(-1.2, 5.6, -2.62, 2.4, 2.2, 0.06, "#ffe9a8", m="neon", ghost=True), B(-4.0, 5.6, -2.62, 1.6, 2.2,
                  0.06, "#ffe9a8", m="neon", ghost=True),
              B(1.93, 5.6, 0, 0.06, 2.2, 4.2, "#cfe8ff", m="glass", a=0.5, ghost=True),
              S(6.3, 3.4, 2.0, 1.2, 1.2, 1.2, "#fff2c0", m="neon"), S(6.3, 3.4, -2.0, 1.2, 1.2, 1.2, "#fff2c0",
                                                                      m="neon")], x, z, y)
    for dx in (-3.8, 3.9):
        for s in (-1.0, 1.0):
            b.cyl([x + dx, y + 1.4, z + s * 2.7], [2.8, 0.7, 2.8], "#26242e", collide=False, r=[math.pi / 2, 0, 0])
            b.cyl([x + dx, y + 1.4, z + s * 3.08], [1.5, 0.1, 1.5], GOLD, collide=False, material="metal",
                  r=[math.pi / 2, 0, 0])
    b.box([x + 1.0, y + 9.0, z + 2.0], [0.2, 1.2, 0.2], GOLD, collide=False, material="metal")
    b.box([x + 1.0, y + 9.4, z + 2.0], [1.6, 0.7, 0.12], CRIMSON, collide=False)


# ------------------------------------------------------- the garden, the alley
STONES = [("HERE LIES THE EGG BAG IT WAS UP THE SLEEVE", 0), ("BULLET CATCH 1889-1889", 1),
          ("THE CANARY RETIRED BY REQUEST", 2),
          ("PICK A CARD ANY CARD NO NOT THAT ONE", 0), ("SAWING 1st HALF", 1), ("SAWING 2nd HALF", 1),
          ("THREE CARD TRICK GONE TO THE DOGS", 2),
          ("THE FLOATING ASPIDISTRA COME DOWN AT LAST", 0), ("INVISIBLE THREAD LIES HERE SOMEWHERE", 2)]


def _garden(b: ArenaArea, rng: random.Random) -> None:
    """The Garden of Retired Tricks, up the west side in terraces."""
    mx0, mx1, mz0, mz1 = MAUS
    hole = rect(TUNNEL_M[0], -73.4, TUNNEL_M[2], TUNNEL_M[3])
    colours = ["#3aa850", "#349a4a", "#2f8f4a", "#2a8246", "#8a86a4"]
    for k, (r, top) in enumerate(GARDEN):
        for piece in carve(r, [hole]):
            _bx(b, piece[0], piece[1], 0.0, top, piece[2], piece[3], colours[k], studs=True)
    # the walls that hold each terrace up, and the steps between them
    def wallx(x0: float, x1: float, z: float, y0: float, y1: float, gaps: Sequence[Tuple[float, float]]) -> None:
        cursor = x0
        for g0, g1 in list(gaps) + [(x1, x1)]:
            if g0 - cursor > 0.1:
                _bx(b, cursor, g0, y1, y1 + 2.2, z - 1.0, z, BRICK)
                _bx(b, cursor, g0, y1 + 2.2, y1 + 2.6, z - 1.1, z + 0.1, IVORY)
            cursor = g1
    _flight(b, "z", 12.8, 10.0, -76.0, -68.0, 0.6, MAUS_Y, 2, IVORY, fill=0.6, nose="")
    wallx(-92.0, X0, 10.0, 0.6, MAUS_Y, [(-76.0, -68.0)])
    _flight(b, "z", ZB - H + 2.8, ZB - H, -72.0, -64.0, MAUS_Y, G, 2, IVORY, fill=MAUS_Y, nose="")
    wallx(-92.0, X0, ZB - H, MAUS_Y, G, [(-72.0, -64.0)])
    _flight(b, "z", -63.2, -66.0, -60.0, -52.0, G, 6.0, 2, IVORY, fill=G, nose="")
    wallx(-92.0, -TX, -66.0, G, 6.0, [(-60.0, -52.0)])
    # in from the square: a gate of two wands
    _rail_gaps(b, "x", Z1 - 0.3, -92.0, X0, 0.6, [(-80.0, -72.0)], colour=JET, height=3.4, pitch=1.6)
    for x in (-80.6, -71.4):
        _wand(b, x, Z1 - 0.4, 0.6, 10.0, 1.4)
    b.box([-76.0, 10.8, Z1 - 0.4], [12.0, 1.6, 0.6], NIGHT_DEEP)
    wall_sign(b, "z+", Z1 - 0.1, -76.0, 10.8, 10.6, 1.0, "GARDEN OF RETIRED TRICKS", NIGHT_DEEP, "#ffe08a")
    # paths
    for r, y in (((-77.0, -73.0, 12.8, Z1 - 0.8), 0.6), ((-72.0, -68.0, ZB - H + 2.8, 9.0), MAUS_Y), ((-70.0, -66.0,
        -63.0, ZB - H - 1.1), G),
                 ((-66.0, -46.0, -49.2, -45.0), G), ((-58.0, -54.0, ZN - 8.0, -67.1), 6.0), ((-54.0, 24.0, -104.0,
                     -100.0), 6.0)):
        _gx(b, r[0], r[1], y, y + 0.07, r[2], r[3], "#e0c890", studs=True)
    # ---- the stones
    spots = [(-88.0, 36.0, 0.6, 1), (-88.0, 28.0, 0.6, 1), (-88.0, 20.0, 0.6, 1), (-86.0, -20.0, MAUS_Y, 1), (-84.0,
        -40.0, G, 1), (-84.0, -48.0, G, 1),
             (-84.0, -57.0, G, 1), (-78.0, -80.0, 6.0, 1), (-66.0, -90.0, 6.0, 0)]
    for (x, z, y, q), (words, shape) in zip(spots, STONES):
        c = ("#c8c4d8", "#b4b0c8", "#d8d0e0")[shape]
        stamp(b, [B(0, 0, 0, 5.6, 0.5, 2.2, STONE_DARK), B(0, 0.5, 0, 4.6, 4.6, 0.9, c)] +
              ([C(0, 5.0, 0, 4.6, 0.02, 0.9, c, ghost=True), B(0, 5.1, 0, 3.4, 0.6, 0.9, c), B(0, 5.7, 0, 2.0, 0.5,
                  0.9, c)] if shape != 1 else
               [B(0, 5.1, 0, 5.2, 0.4, 1.3, c)]), x, z, y, q)
        face = "x+" if q == 1 else "z+"
        wall_sign(b, face, x + 0.45 if q == 1 else z + 0.45, z if q == 1 else x, y + 3.0, 4.0, 3.2, words, c,
                  "#2a2444", proud=0.02, frame=c)
        for k in range(3):
            fx_ = 1.6
            p = [x + fx_, y + 0.5, z - 1.4 + k * 1.4] if q == 1 else [x - 1.4 + k * 1.4, y + 0.5, z + fx_]
            b.add("sph", p, [0.9, 1.0, 0.9], ("#ff7ab8", GOLD, "#c8a0ff")[k], collide=False)
    # ---- the mausoleum, over the way down to the burrows
    y = MAUS_Y
    w = Walls(GOLD, GOLD)
    w.proud = 0.1
    w.add("z", mx0 + H, mz0, mz1, y, y + 13.0, "#d8d2e6", [], t=T)
    w.add("z", mx1 - H, mz0, mz1, y, y + 13.0, "#d8d2e6", [(-5.0, 0.2, y + 3.0, y + 9.0, "win")], t=T, out=1)
    w.add("x", mz0 + H, mx0 + T, mx1 - T, y, y + 13.0, "#d8d2e6", [], t=T)
    w.add("x", mz1 - H, mx0 + T, mx1 - T, y, y + 13.0, "#d8d2e6", [(-88.4, -82.6, y, y + 9.0, "door")], t=T)
    w.build(b)
    inner = (mx0 + T, mx1 - T, mz0 + T, mz1 - T)
    paint_room(b, w, inner, y, y + 13.0, "#4a3a9a", ceil=IVORY)
    _gx(b, inner[0], TUNNEL_M[0], y, y + 0.06, inner[2], inner[3], CRIMSON, studs=True)
    _bx(b, mx0 - 0.6, mx1 + 0.6, y + 13.0, y + 14.2, mz0 - 0.6, mz1 + 0.6, IVORY)
    for k in range(4):
        _bx(b, mx0 + 1.0 + k * 2.0, mx1 - 1.0 - k * 2.0, y + 14.2 + k * 1.2, y + 15.4 + k * 1.2, mz0 + 0.6 + k * 1.6,
            mz1 - 0.6 - k * 1.6,
            "#d8d2e6" if k % 2 else IVORY)
    b.add("star", [(mx0 + mx1) / 2.0, y + 20.6, (mz0 + mz1) / 2.0], [4.0, 4.0, 0.7], GOLD, collide=False,
          material="metal")
    for x in (mx0 + 0.6, (mx0 + mx1) / 2.0, mx1 - 1.4):
        _wand(b, x, mz1 + 0.9, y, y + 13.0, 1.2)
    wall_sign(b, "z+", mz1, (mx0 + mx1) / 2.0, y + 11.2, 12.0, 1.4, "THE FAMILY OBSIDIO (OUT)", NIGHT_DEEP, "#ffe08a")
    e = 0.3
    _rail(b, "x", TUNNEL_M[2] - e, -84.0, mx1 - T, y)
    _rail(b, "x", TUNNEL_M[3] + e, -84.0, mx1 - T, y)
    _carrot_lamp(b, -78.0, y + 13.0, -2.4, 1.1)
    # ---- yews clipped to playing-card suits, an urn that flowers, lamps
    for x, z, y_, s in ((-66.0, 38.0, 0.6, "heart"), (-66.0, 20.0, 0.6, "spade"), (-64.0, 2.0, MAUS_Y, "club"),
                        (-66.0, -22.0, MAUS_Y, "diamond"),
                        (-88.0, -34.0, G, "heart"), (-50.0, -36.0, G, "club"), (-50.0, -60.0, G, "spade"), (-50.0,
                            -78.0, 6.0, "diamond"), (-86.0, -92.0, 6.0, "club")):
        b.cyl([x, y_ + 1.0, z], [3.0, 2.0, 3.0], "#d8743a")
        b.cyl([x, y_ + 3.0, z], [0.6, 2.4, 0.6], WALNUT)
        _suit(b, s, [x, y_ + 6.8, z], 6.4, "x+", "#2f9a5a", 1.6)
    for x, z, y_ in ((-83.0, 14.6, 0.6), (-63.0, 28.0, 0.6), (-62.6, -12.0, MAUS_Y), (-90.0, 7.4, MAUS_Y), (-78.0,
        -62.0, G), (-47.0, -52.0, G), (-62.0, -72.0, 6.0),
                     (-30.0, -106.6, 6.0), (4.0, -106.6, 6.0)):
        _lamp(b, x, z, y_, 9.0)
    # the sword still in its cabinet, waiting for somebody to pull it out
    stamp(b, [B(0, 0, 0, 4.0, 0.6, 4.0, STONE_DARK), B(0, 0.6, 0, 3.0, 2.4, 3.0, "#d8d2e6"), B(0, 3.0, 0, 0.5, 3.6,
        0.16, "#dfe6f2", m="metal"),
              B(0, 5.6, 0, 1.9, 0.4, 0.4, GOLD, m="metal"), B(0, 6.0, 0, 0.36, 1.2, 0.36, WALNUT)], -74.0, -91.0, 6.0)
    rig(b, "cabinet_ghosts", -76.0, 5.0, -50.0, n=5)
    room(b, "the garden of retired tricks", -74.8, 0.6, 26.0, [(-84.0, 32.0), (-64.0, 14.6), (-86.0, 40.0)],
         snap=True)
    room(b, "the mausoleum", -87.0, MAUS_Y, -2.4, [(-86.6, -6.4)], snap=True)
    room(b, "the upper garden", -68.0, G, -46.4, [(-78.0, -44.0), (-56.0, -38.0), (-88.0, -62.0)], snap=True)
    room(b, "the top terrace", -56.0, 6.0, -84.0, [(-72.0, -72.0), (-86.0, -84.0)], snap=True)


def _mews(b: ArenaArea, rng: random.Random) -> None:
    """The Stage Door Mews down the east side, and the alley round the back."""
    laid: List[Rect] = [rect(X1, TOWER[1] + T, TOWER[2] - T, TOWER[3] + T), rect(-TX, TX, ZN, ZB - H), rect(-92.0,
        26.0, -110.0, ZN)]
    # the dock: a platform at the scene door, steps down to the yard
    _lay(b, laid, (26.0, TX, -110.0, ZN), BOARDS, "#8a86a4", studs=True)
    _flight(b, "x", 60.0, TX, -106.0, -98.0, 0.0, BOARDS, 7, STONE, fill=0.0, nose=GOLD)
    laid.append(rect(TX, 60.0, -106.0, -98.0))
    # the stage door's own steps
    _lay(b, laid, (TX, 49.0, -51.6, -42.6), G, "#8a86a4", studs=True)
    _flight(b, "x", 55.4, 49.0, -51.6, -42.6, 0.0, G, 4, CRIMSON, fill=0.0)
    laid.append(rect(49.0, 55.4, -51.6, -42.6))
    # a pavement along the houses, cobbles, a gutter down the middle
    _lay(b, laid, (86.0, 92.0, -110.0, Z1), PAVE, FLAG, studs=True)
    _lay(b, laid, (68.6, 69.8, -98.0, Z1), 0.05, "#4a4a6a")
    _lay(b, laid, (TX, 86.0, -110.0, ZB - H), 0.1, COBBLE, "cab_cobble", 9.0)
    _lay(b, laid, (X1, 86.0, ZB - H, Z1), 0.1, COBBLE, "cab_cobble", 9.0)
    e = 0.3
    _rail(b, "z", 49.0 - e, -51.6, -51.0, G)
    _rail(b, "x", -51.6 + e, TX, 49.0, G)
    _rail(b, "x", -42.6 - e, TX, 49.0, G)
    _rail(b, "z", TX - e, -110.0, -106.0, BOARDS)
    # the stage door: its awning, its lamp, its sign
    b.box([47.4, G + 11.0, -47.1], [6.6, 0.4, 9.0], CRIMSON, collide=False)
    for k in range(6):
        b.box([50.6, G + 10.5, -50.9 + k * 1.5], [0.2, 0.8, 0.75], WHITE if k % 2 else CRIMSON, collide=False)
    for z in (-51.0, -43.2):
        b.cyl([48.6, G + 5.4, z], [0.3, 10.8, 0.3], GOLD, material="metal")
    wall_sign(b, "x+", TX, -47.1, G + 13.4, 8.4, 1.8, "STAGE DOOR", NIGHT_DEEP, "#ffe08a")
    # ---- the van, the crates: SWORDS, THIS SIDE IN
    stamp(b, [B(0, 1.2, 0, 5.4, 0.8, 13.0, JET), B(0, 2.0, 1.6, 5.4, 6.4, 9.2, "#e8743a"), B(0, 8.4, 1.6, 5.7, 0.4,
        9.6, IVORY), B(0, 2.0, -4.6, 5.0, 4.6, 2.8, "#e8743a"),
              B(0, 4.2, -6.04, 4.2, 1.8, 0.1, "#cfe8ff", m="glass", a=0.5), B(0, 2.0, -6.6, 3.6, 2.4, 1.4, JET),
              S(-1.7, 2.8, -7.2, 1.0, 1.0, 1.0, "#fff2c0", m="neon"), S(1.7, 2.8, -7.2, 1.0, 1.0, 1.0, "#fff2c0",
                                                                        m="neon")], 80.0, -62.0, 0.1)
    for dz in (-4.2, 4.4):
        for s in (-1.0, 1.0):
            b.cyl([80.0 + s * 2.8, 1.5, -62.0 + dz], [2.8, 0.6, 2.8], "#26242e", collide=False, r=[0, 0, math.pi / 2])
    for s, face in ((-1.0, "x-"), (1.0, "x+")):
        wall_sign(b, face, 80.0 + s * 2.7, -60.4, 5.6, 7.4, 3.4, "RABBITS DELIVERED (AND RETURNED)", "#e8743a", WHITE,
                  frame=IVORY)
    for x, z, k in ((58.0, -88.0, 0), (62.4, -87.2, 1), (59.8, -83.6, 2), (56.0, -35.0, 0), (84.0, 20.0, 1), (83.4,
        24.6, 2)):
        s = 3.4 + 0.3 * k
        stamp(b, [B(0, 0, 0, s, s, s, OAK), B(0, 0.1, 0, s + 0.16, 0.5, s + 0.16, WALNUT), B(0, s - 0.6, 0, s + 0.16,
            0.5, s + 0.16, WALNUT)], x, z, 0.1)
        wall_sign(b, "z+", z + s / 2.0, x, 0.1 + s / 2.0, s - 0.8, s - 1.6, ("SWORDS THIS SIDE IN",
                                                                             "DOVES DO NOT BEND",
                                                                             "HALF AN ASSISTANT")[k], OAK, "#2a1a4a",
                  proud=0.13, frame=OAK)
    # ---- silk handkerchiefs on the line, knotted together, without an end
    for (x0, z0), (x1, z1) in (((62.0, 30.0), (90.0, 26.0)), ((62.0, 6.0), (90.0, 10.0))):
        rig(b, "cabinet_silks", x0, 14.0, z0, q=[x1, 15.0, z1], n=18)
        b.box([X1 + 0.4, 14.0, z0], [0.9, 0.5, 0.5], IRON, collide=False)
        b.box([91.7, 15.0, z1], [0.9, 0.5, 0.5], IRON, collide=False)
    # ---- the practice wall: outlines in knives; a pump, a cat, lamps
    stamp(b, [B(0, 0, 0, 7.0, 9.0, 0.6, OAK), B(0, 0, 0.9, 7.4, 0.5, 2.2, WALNUT)], 72.0, -106.4, 0.1)
    b.box([72.0, 5.0, -106.06], [6.4, 7.6, 0.06], OAK, collide=False, decal="cab_knives")
    stamp(b, [B(0, 0, 0, 3.6, 0.5, 3.6, STONE), C(0, 0.5, 0, 1.2, 4.2, 1.2, EMERALD), C(0, 4.7, 0, 1.5, 0.5, 1.5,
        GOLD, m="metal"), B(0, 2.6, 1.0, 0.4, 0.4, 1.4, EMERALD),
              B(0, 0.5, 1.4, 1.6, 1.0, 1.6, IRON)], 84.0, -28.0, 0.1)
    rig(b, "cabinet_alleycat", 58.0, 3.6, -88.0)
    for x, z in ((66.0, 36.0), (66.0, 4.0), (56.0, -70.0), (82.0, -100.0), (82.0, -40.0)):
        _lamp(b, x, z, 0.1, 10.0)
    room(b, "the stage door", 52.0, 0.1, -38.0, [(58.0, -56.0)], snap=True)
    room(b, "the mews", 74.0, 0.1, 14.0, [(64.0, 24.0), (80.0, -8.0), (70.0, 40.0)], snap=True)
    room(b, "the yard", 66.0, 0.1, -74.0, [(50.0, -92.0), (70.0, -94.0), (84.0, -78.0)], snap=True)
    room(b, "the back alley", -8.0, 6.0, -103.0, [(-40.0, -100.0), (14.0, -106.0)], snap=True)
    room(b, "the dock", 34.0, BOARDS, -103.0, [(40.0, -100.0)], snap=True)


# ================================================================== London
def _span(face: str, u0: float, u1: float, y0: float, y1: float, at: float, p0: float, p1: float) -> Tuple:
    """A box on a face: along it u0..u1, from ``p0`` to ``p1`` proud of it."""
    s = 1.0 if face[1] == "+" else -1.0
    a, c = sorted((at + s * p0, at + s * p1))
    return (u0, u1, y0, y1, a, c) if face[0] == "z" else (a, c, y0, y1, u0, u1)


def _sash(b: ArenaArea, face: str, at: float, u: float, y: float, w: float, h: float, glass: str, lit: bool) -> None:
    """A sash window: its frame, bars and curtains printed on the pane."""
    b.box(_on(face, at, u, y, 0.0), [w, h, 0.26], glass, collide=False, material="neon" if lit else "",
          decal="cab_sash",
          r=[0.0, YAW[face], 0.0])


def _terrace_house(b: ArenaArea, face: str, at: float, u0: float, u1: float, h: float, colour: str, trim: str, k: int,
                   rng: random.Random, door: bool = True, floor: float = 0.0, windows: int = 3) -> None:
    """One house of a London terrace, its front on the edge of the world."""
    def box(a: float, c: float, y0: float, y1: float, p0: float, p1: float, col: str, solid: bool = False,
            **kw) -> None:
        _bx(b, *_span(face, a, c, y0, y1, at, p0, p1), col, collide=solid, **kw)
    out = 0.5 * (k % 3)
    box(u0, u1, -1.0, h, -12.0, out, colour, True)
    if door:
        box(u0, u1, floor, floor + 1.6, out - 0.1, out + 0.05, trim)
    box(u0, u1, h - 1.4, h, out, out + 0.6, trim)
    box(u0, u1, h, h + 1.1, -12.0, out + 0.9, trim, True)
    # the mansard, its dormers, the chimneys
    box(u0 + 0.3, u1 - 0.3, h + 1.1, h + 6.4, -11.0, out - 1.6, SLATE, True)
    n = max(2, int((u1 - u0) // 8))
    for j in range(n):
        u = u0 + (u1 - u0) * (j + 0.5) / n
        lit = rng.random() < 0.6
        box(u - 1.6, u + 1.6, h + 1.4, h + 5.4, out - 1.6, out - 0.5, trim, True)
        box(u - 1.1, u + 1.1, h + 1.9, h + 4.6, out - 0.5, out - 0.42, LAMP if lit else "#2a3a7a",
            material="neon" if lit else "glass")
    cu = u0 + 1.6
    box(cu - 1.2, cu + 1.6, h + 6.4, h + 11.0, -6.0, -3.0, BRICK if colour != BRICK else "#7a3a2e")
    for j in range(2):
        c = _on(face, at, cu - 0.5 + j * 1.4, h + 12.0, -4.5)
        b.cyl(c, [0.9, 2.0, 0.9], "#d8743a", collide=False)
    # the windows, floor on floor
    door_at = u0 + (u1 - u0) * (0.5 if windows % 2 else (0.25 if k % 2 else 0.75)) if door else -1e9
    floors = int((h - floor - 2.4) // 9.0)
    for f in range(floors):
        y = floor + 3.2 + f * 9.0
        for j in range(windows):
            u = u0 + (u1 - u0) * (j + 0.5) / windows
            if door and f == 0 and abs(u - door_at) < 3.6:
                continue
            lit = rng.random() < 0.62
            glass = rng.choice((LAMP, "#ffd27a", "#ffe9b8")) if lit else "#2a3a7a"
            _sash(b, face, at + (out - 0.05) * (1.0 if face[1] == "+" else -1.0), u, y + 2.75, 4.2, 6.5, glass, lit)
            box(u - 2.4, u + 2.4, y - 0.9, y - 0.5, out, out + (0.7 if f else 0.09), trim)
    if door:
        c = (CRIMSON, "#2a62c8", EMERALD, VIOLET, GOLD, "#1c8f94")[k % 6]
        box(door_at - 2.3, door_at + 2.3, floor + 0.05, floor + 9.4, out - 0.2, out + 0.04, trim)
        box(door_at - 1.7, door_at + 1.7, floor + 1.0, floor + 7.4, out, out + 0.07, c)
        box(door_at - 1.7, door_at + 1.7, floor + 7.6, floor + 9.0, out, out + 0.07, LAMP, material="neon")
        box(door_at + 1.0, door_at + 1.3, floor + 3.8, floor + 4.1, out, out + 0.09, GOLD, material="metal")
        box(door_at - 2.6, door_at + 2.6, floor, floor + 1.0, out, out + 2.2, STONE, True)


def _london(b: ArenaArea, rng: random.Random) -> None:
    hx, hz = b.half_x, b.half_z
    fronts = [("#d8c8e0", IVORY), (BRICK, IVORY), ("#5a6ac0", IVORY), ("#c87a5a", IVORY), ("#8a6ab8", IVORY),
              ("#e0d0b0", "#fbf4e4"),
              ("#4a8a9a", IVORY), ("#a85a6a", IVORY)]
    # ---- across the square
    cuts = [-104.3, -78.0, -55.0, -33.0, -11.0, 12.0, 35.0, 57.0, 80.0, 104.3]
    for k, (u0, u1) in enumerate(zip(cuts, cuts[1:])):
        c, t = fronts[k % 8]
        _terrace_house(b, "z-", hz, u0, u1, 30.0 + 4.0 * ((k * 5) % 3), c, t, k, rng, floor=PAVE, windows=3)
    # ---- the mews: low houses over their stables
    cuts = [-110.0, -88.0, -66.0, -44.0, -20.0, 2.0, 24.0, 44.0]
    for k, (u0, u1) in enumerate(zip(cuts, cuts[1:])):
        c, t = fronts[(k * 3 + 1) % 8]
        _mews_house(b, u0, u1, 19.0 + 3.0 * (k % 2), c, t, k, rng)
    for k, (u0, u1) in enumerate(((44.0, 66.0), (66.0, 88.0), (88.0, 110.0))):
        c, t = fronts[(k * 3 + 2) % 8]
        _terrace_house(b, "x-", hx, u0, u1, 30.0 + 4.0 * (k % 2), c, t, k + 1, rng, door=k == 1, floor=PAVE)
    # ---- west: houses to the square, a long garden wall, the gardens behind it
    for k, (u0, u1) in enumerate(((44.0, 66.0), (66.0, 88.0), (88.0, 110.0))):
        c, t = fronts[(k * 5 + 4) % 8]
        _terrace_house(b, "x+", -hx, u0, u1, 34.0 - 4.0 * (k % 2), c, t, k, rng, door=k == 1, floor=PAVE)
    _bx(b, -hx - 3.0, -hx, -1.0, 19.0, -110.0, 44.0, BRICK, decal="")
    _bx(b, -hx - 3.4, -hx + 0.4, 19.0, 20.0, -110.0, 44.0, IVORY)
    for k in range(10):
        z = -103.0 + k * 15.6
        _bx(b, -hx, -hx + 0.8, 0.0, 19.0, z - 1.2, z + 1.2, "#8a3e30")
        if k < 9:
            for j in range(3):
                yy = 9.0 + (k * 3 + j * 5) % 7
                b.add("rbox", [-hx + 0.3, yy, z + 4.0 + j * 3.6], [0.9, 7.0 + j, 4.4],
                      "#2f9a5a" if (k + j) % 2 else "#22804a", collide=False)
    # ---- north: the backs of the houses in the next street
    cuts = [-104.3, -80.0, -58.0, -34.0, -10.0, 14.0, 38.0, 60.0, 82.0, 104.3]
    for k, (u0, u1) in enumerate(zip(cuts, cuts[1:])):
        c, t = fronts[(k * 5 + 1) % 8]
        _terrace_house(b, "z+", -hz, u0, u1, 28.0 + 4.0 * ((k * 2) % 3), c, t, k, rng, door=False,
                       floor=6.0 if u1 < 30 else 0.0, windows=3)
    # ---- behind them all: roofs, chimneys, a clock as big as the moon
    roofs = ["#3a4390", "#4a4f9e", "#53489a", "#2f3a80"]
    for k in range(64):
        a = k * 2.0 * math.pi / 64.0 + rng.uniform(-0.03, 0.03)
        for ring_, (rr, base) in enumerate(((168.0, 34.0), (214.0, 46.0))):
            x, z = math.sin(a) * rr * 1.0, math.cos(a) * rr * 1.08
            if ring_ == 0 and abs(x) < 122.0 and abs(z) < 140.0:
                continue
            w, h = rng.uniform(15.0, 25.0), base + rng.uniform(-8.0, 14.0)
            sink = 3.0 + ((k * 7 + ring_ * 3) % 41) * 0.071      # (no two feet on one plane)
            b.box([x, (h - sink) / 2.0, z], [w, h + sink, w * 0.9], roofs[(k + ring_) % 4], collide=False)
            b.box([x, h + 2.4, z], [w * 0.8, 4.8, w * 0.7], "#262f72", collide=False)
            b.box([x + w * 0.25, h + 6.0, z], [2.2, 7.0, 2.2], "#7a3f4a", collide=False)
            for j in range(3):
                if rng.random() < 0.7:
                    toward = (-math.sin(a), -math.cos(a))
                    if abs(toward[0]) > abs(toward[1]):
                        p = [x + math.copysign(w / 2.0 + 0.06, toward[0]), h - 5.0 - j * 7.0, z + rng.uniform(-w / 3,
                            w / 3)]
                        s = [0.12, 3.0, 2.4]
                    else:
                        p = [x + rng.uniform(-w / 3, w / 3), h - 5.0 - j * 7.0, z + math.copysign(w * 0.45 + 0.06,
                            toward[1])]
                        s = [2.4, 3.0, 0.12]
                    b.box(p, s, rng.choice((LAMP, "#ffcf7a", "#ffe9b8")), collide=False, material="neon")
    # the clock tower, east; the great dome, west
    tx, tz = 190.0, -120.0
    b.box([tx, 60.0, tz], [22.0, 130.0, 22.0], "#7a6ab0", collide=False)
    b.box([tx, 128.0, tz], [27.0, 26.0, 27.0], "#8a7ac0", collide=False)
    b.box([tx, 143.0, tz], [30.0, 4.0, 30.0], GOLD, collide=False)
    b.cone([tx, 163.0, tz], [28.0, 36.0, 28.0], "#3a4390", collide=False)
    b.cyl([tx - 13.8, 128.0, tz], [20.0, 0.8, 20.0], "#fff2c0", collide=False, material="neon", r=[0, 0, math.pi / 2])
    b.cyl([tx, 128.0, tz + 13.8], [20.0, 0.8, 20.0], "#fff2c0", collide=False, material="neon", r=[math.pi / 2, 0, 0])
    rig(b, "wd_clock", tx - 14.4, 128.0, tz, -math.pi / 2, r=9.0)
    rig(b, "wd_clock", tx, 128.0, tz + 14.4, 0.0, r=9.0)
    dx, dz = -200.0, -90.0
    b.cyl([dx, 40.0, dz], [64.0, 90.0, 64.0], "#6a62a8", collide=False)
    b.cyl([dx, 92.0, dz], [52.0, 18.0, 52.0], "#8a7ac0", collide=False)
    b.add("sph", [dx, 102.0, dz], [54.0, 60.0, 54.0], "#5a68b8", collide=False)
    b.cyl([dx, 138.0, dz], [9.0, 14.0, 9.0], "#8a7ac0", collide=False)
    b.add("sph", [dx, 147.0, dz], [8.0, 8.0, 8.0], GOLD, collide=False, material="metal")
    # the moon, which has a hat on
    mx, my, mz = -120.0, 210.0, -420.0
    b.cyl([mx, my, mz], [86.0, 2.0, 86.0], "#fff4cc", collide=False, material="neon", r=[math.pi / 2, 0, 0])
    b.box([mx, my + 40.0, mz + 1.4], [64.0, 5.0, 1.0], "#1d2470", collide=False, r=[0, 0, 0.2])
    b.box([mx - 4.0, my + 58.0, mz + 1.4], [40.0, 34.0, 1.0], "#1d2470", collide=False, r=[0, 0, 0.2])
    b.box([mx - 1.0, my + 46.4, mz + 2.2], [41.0, 6.0, 1.0], "#8a3a8a", collide=False, r=[0, 0, 0.2])
    # ground beyond, for the roofs to stand on
    m = b.margin
    for r in carve((-450.0, 450.0, -450.0, 450.0), [(-hx - m, hx + m, -hz - m, hz + m)]):
        _gx(b, r[0], r[1], -2.6, -0.6, r[2], r[3], "#2c3270")


def _mews_house(b: ArenaArea, u0: float, u1: float, h: float, colour: str, trim: str, k: int,
                rng: random.Random) -> None:
    """A stable with a flat over it, on the east side of the mews."""
    at = b.half_x

    def box(a: float, c: float, y0: float, y1: float, p0: float, p1: float, col: str, solid: bool = False,
            **kw) -> None:
        _bx(b, *_span("x-", a, c, y0, y1, at, p0, p1), col, collide=solid, **kw)
    box(u0, u1, -1.0, h, -12.0, 0.0, colour, True)
    box(u0, u1, h, h + 1.1, -12.0, 0.8, trim, True)
    box(u0 + 0.4, u1 - 0.4, h + 1.1, h + 5.0, -11.0, -1.4, SLATE, True)
    mid = (u0 + u1) / 2.0
    c = (CRIMSON, "#2a62c8", EMERALD, "#e8743a", VIOLET)[k % 5]
    # the stable doors, the hay-loft's hoist
    box(mid - 5.0, mid + 5.0, PAVE, PAVE + 9.4, -0.2, 0.03, trim)
    for s in (-1.0, 1.0):
        box(min(mid + s * 0.06, mid + s * 4.4), max(mid + s * 0.06, mid + s * 4.4), PAVE, PAVE + 8.8, 0.0, 0.06, c)
        for z in (2.4, 6.4):
            box(min(mid + s * 0.4, mid + s * 4.0), max(mid + s * 0.4, mid + s * 4.0), PAVE + z, PAVE + z + 0.5, 0.0,
                0.09, trim)
    for u in (u0 + 3.0, u1 - 3.0, mid):
        lit = rng.random() < 0.7
        _sash(b, "x-", at + 0.05, u, 13.8, 3.8, 4.8, LAMP if lit else "#2a3a7a", lit)
        box(u - 2.2, u + 2.2, 10.3, 11.4, 0.0, 1.1, "#d8743a")
        for j in range(3):
            box(u - 1.7 + j * 1.25, u - 0.8 + j * 1.25, 11.4, 12.2, 0.15, 0.95, ("#ff7ab8", GOLD, WHITE,
                                                                                 CRIMSON)[(j + k) % 4])
# ============================================================ the outsides
def _medallion(b: ArenaArea, face: str, at: float, u: float, y: float, suit: str, r: float = 2.6,
               ring: str = GOLD) -> None:
    """A round plaque on an outside wall, a suit on it."""
    q = [math.pi / 2.0, 0.0, 0.0] if face[0] == "z" else [0.0, 0.0, math.pi / 2.0]
    b.cyl(_on(face, at, u, y, 0.15), [r * 2 + 0.9, 0.5, r * 2 + 0.9], ring, collide=False, material="metal", r=q)
    b.cyl(_on(face, at, u, y, 0.25), [r * 2, 0.5, r * 2], IVORY, collide=False, r=q)
    _suit(b, suit, _on(face, at, u, y, 0.56), r * 1.35, face, depth=0.2)


def _dressed(b: ArenaArea, face: str, at: float, u0: float, u1: float, floor: float, k: int,
             blooms: bool = True) -> None:
    """A window's outside: a hood with a suit on it, a box of flowers on the
    sill, curtains held back behind the glass."""
    mid, w = (u0 + u1) / 2.0, u1 - u0
    y0, y1 = floor + 3.2, floor + 10.6

    def box(a: float, c: float, ya: float, yb: float, p0: float, p1: float, colour: str, **kw) -> None:
        _bx(b, *_span(face, a, c, ya, yb, at, p0, p1), colour, collide=False, **kw)
    box(u0 - 0.9, u1 + 0.9, y1 + 0.5, y1 + 1.2, 0.0, 0.8, IVORY)
    box(u0 - 0.5, u1 + 0.5, y1 + 1.2, y1 + 1.5, 0.0, 0.5, GOLD, material="metal")
    _suit(b, SUITS[k % 4], _on(face, at, mid, y1 + 2.5, 0.16), 1.7, face, GOLD, 0.24, "metal")
    c = (CRIMSON, VIOLET, EMERALD, "#e08a24")[k % 4]
    if blooms:
        box(u0, u1, y0 - 1.1, y0 - 0.1, 0.0, 1.0, c)
        for j in range(5):
            b.add("sph", _on(face, at, u0 + w * (j + 0.5) / 5.0, y0 + 0.2, 0.5), [1.2, 1.0, 1.0],
                  ("#ff7ab8", "#ffe08a", "#ffffff", "#c8a0ff", "#ff7a4a")[(j * 2 + k) % 5], collide=False)
    for s in (-1.0, 1.0):
        a = mid + s * (w / 2.0 - 0.72)
        box(a - 0.6, a + 0.6, y0 + 0.1, y1 - 0.1, -0.34, -0.2, c)
    box(u0 + 0.14, u1 - 0.14, y1 - 1.1, y1 - 0.1, -0.2, -0.12, c)


def _facade(b: ArenaArea, rng: random.Random) -> None:
    """The house's front, to the square."""
    for s, x0, x1, top, wins in ((-1.0, X0, -27.3, RF, WIN_W), (1.0, 27.3, X1, F2, WIN_E)):
        floors = (G, F1, F2) if s < 0 else (G, F1)
        # a pale base with the Hat Hall's lamps behind its half-moon windows
        _gx(b, x0, x1, PAVE, 3.4, Z1, Z1 + 0.06, "#d8d0e4")
        _gx(b, x0, x1, 3.4, 4.0, Z1, Z1 + 0.09, GOLD, material="metal")
        for k in range(5):
            x = x0 + (x1 - x0) * (k + 0.5) / 5.0
            b.cyl([x, PAVE + 0.5, Z1 + 0.05], [3.8, 0.1, 3.8], LAMP, collide=False, material="neon", r=[math.pi / 2,
                0, 0])
            for j in (-1, 0, 1):
                _gx(b, x + j * 0.95 - 0.1, x + j * 0.95 + 0.1, PAVE, PAVE + (1.9 if j else 2.4), Z1 + 0.1, Z1 + 0.16,
                    JET)
        # the string courses, the cornice
        for y in floors[1:]:
            _gx(b, x0 - 0.3, x1, y - 0.5, y + 0.4, Z1, Z1 + 0.5, IVORY)
            _gx(b, x0 - 0.3, x1, y + 0.4, y + 0.7, Z1, Z1 + 0.34, GOLD, material="metal")
        _bx(b, x0 - 0.9, x1, top - 1.7, top - 0.2, Z1, Z1 + 1.0, IVORY)
        _gx(b, x0 - 0.5, x1, top - 2.3, top - 1.7, Z1, Z1 + 0.6, GOLD, material="metal")
        # a wand at each end of it, the height of the house
        for x in (x0 + 1.5, x1 - 2.2) if s < 0 else (x0 + 2.2, x1 - 1.5):
            _wand(b, x, Z1 + 0.5, PAVE, top - 1.7, 2.0, tip=3.4)
        for f, y in enumerate(floors):
            for j, (a, c) in enumerate(wins):
                _dressed(b, "z+", Z1, a, c, y, f + j * 2 + (1 if s > 0 else 0))
            rank, suit = (("K", "spade"), ("Q", "heart"), ("A", "club"))[f] if s < 0 else (("J", "diamond"), ("10",
                "heart"))[f]
            _card(b, "z+", Z1, (wins[0][1] + wins[1][0]) / 2.0, y + 7.0, 7.6, rank, suit)
        _stars(b, "z+", Z1, x0 + 3.0, x1 - 3.4, 8.0, top - 2.6, 16, rng,
               skip=[(a - 1.0, c + 1.0, y + 1.0, y + 14.4) for y in floors for a, c in wins] +
                    [(wins[0][1], wins[1][0], y + 2.6, y + 11.6) for y in floors] + [(x0, x1, y - 1.2,
                        y + 1.2) for y in floors[1:]])
    # ---- over the balcony: the windows of the bar, a pair of bills, stars
    for k, (a, c) in enumerate(((-24.6, -20.0), (20.0, 24.6))):
        _dressed(b, "z+", Z1, a, c, F1, k + 1, blooms=False)
    for x, d in ((-7.9, "cab_poster_vanish"), (7.9, "cab_poster_dove")):
        _picture(b, "z+", Z1, x, F1 + 6.6, 3.8, 5.2, d)
    _stars(b, "z+", Z1, -26.0, 26.0, F1 + 11.4, F2 - 0.6, 9, rng, skip=[(-24.9, -19.7, F1 + 10.0, F2), (19.7, 24.9,
        F1 + 10.0, F2)])
    _gx(b, -27.2, 27.2, F2 - 1.6, F2 - 0.4, Z1, Z1 + 0.5, IVORY)
    # ---- the terrace's wall: cards as big as doors, a request to members
    at = ZF + H
    for x, rank, suit in ((-22.4, "J", "heart"), (-8.8, "A", "diamond"), (8.8, "A", "spade"), (22.4, "Q", "club")):
        _card(b, "z+", at, x, F2 + 6.6, 8.0 if abs(x) > 12 else 5.6, rank, suit)
    wall_sign(b, "z+", at, 0.0, F2 + 12.4, 15.0, 1.3, "MEMBERS ARE ASKED NOT TO VANISH THE GLASSES", CRIMSON_DARK,
              "#ffe08a")
    _stars(b, "z+", at, -26.6, 26.6, F2 + 10.8, RF - 0.6, 10, rng, skip=[(-8.4, 8.4, F2, RF)])


def _sides(b: ArenaArea, rng: random.Random) -> None:
    """The house's and the theatre's other walls."""
    # ---- west, over the garden; east, over the mews
    for face, at, top, floors, wins, plaques in (
            ("x-", X0, RF, (G, F1, F2), [(14.0, 19.6, y) for y in (G, F1, F2)] + [(30.0, 35.6, y) for y in (G, F1,
                F2)] +
             [(-18.0, -12.4, F2), (-4.0, 1.6, F2)], [(24.8, G), (24.8, F1), (24.8, F2), (7.6, F1), (7.6, F2), (7.6,
                 G)]),
            ("x+", X1, F2, (G, F1), [(14.0, 19.6, y) for y in (G, F1)] + [(30.0, 35.6, y) for y in (G, F1)] + [(-4.0,
                1.6, y) for y in (G, F1)],
             [(24.8, G), (24.8, F1), (7.8, G), (7.8, F1)])):
        z0 = ZB - H if face == "x-" else TOWER[3] + T
        for y in floors[1:]:
            _gx(b, *_span(face, z0, Z1 + 0.3, y - 0.5, y + 0.4, at, 0.0, 0.5), IVORY)
            _gx(b, *_span(face, z0, Z1 + 0.3, y + 0.4, y + 0.7, at, 0.0, 0.34), GOLD, material="metal")
        _bx(b, *_span(face, z0, Z1 + 0.9, top - 1.7, top - 0.2, at, 0.0, 1.0), IVORY)
        _gx(b, *_span(face, z0, Z1 + 0.5, top - 2.3, top - 1.7, at, 0.0, 0.6), GOLD, material="metal")
        for k, (a, c, y) in enumerate(wins):
            _dressed(b, face, at, a, c, y, k, blooms=y > G)
        for k, (u, y) in enumerate(plaques):
            _medallion(b, face, at, u, y + 7.4, SUITS[k % 4])
        for u in (Z1 - 1.5, z0 + 1.5) if face == "x-" else (Z1 - 1.5,):
            p = _on(face, at, u, 0.0, 0.5)
            _wand(b, p[0], p[2], 0.4, top - 1.7, 2.0, tip=3.4)
    # ---- the theatre's two sides
    for face, at, low in (("x-", -TX, G), ("x+", TX, 0.1)):
        for y in (F1, F2):
            _gx(b, *_span(face, ZN, ZB - H, y - 0.5, y + 0.4, at, 0.0, 0.5), IVORY)
            _gx(b, *_span(face, ZN, ZB - H, y + 0.4, y + 0.7, at, 0.0, 0.34), GOLD, material="metal")
        _bx(b, *_span(face, ZN, ZB - H, RF - 1.7, RF - 0.2, at, 0.0, 1.0), IVORY)
        for u in (-66.6, -94.6):
            p = _on(face, at, u, 0.0, 0.5)
            _wand(b, p[0], p[2], low if u > -66.0 or face == "x+" else 6.0, RF - 1.7, 2.0, tip=3.4)
        for k, (u, y) in enumerate(((-80.0, 19.0), (-72.0, 26.4), (-88.0, 26.4))):
            _medallion(b, face, at, u, y, SUITS[(k + (2 if face == "x+" else 0)) % 4], 3.0 if k == 0 else 2.2)
        _stars(b, face, at, ZN + 2.0, -68.0, 15.0, RF - 3.0, 12, rng, skip=[(-91.0, -69.0, 14.0, 30.6), (-91.0, -69.0,
            F2 + 2.0, F2 + 11.0)])
        for z in (-60.0, -50.0, -40.0):
            _suit(b, SUITS[int(-z / 10) % 4], _on(face, at, z + 2.5, F1 + 11.8, 0.16), 1.7, face, GOLD, 0.24, "metal")
    # ---- the back: a hand as good as they come, over the alley
    for k, rank in enumerate(("10", "J", "Q", "K", "A")):
        _card(b, "z-", ZN, 33.0 - k * 15.4, 31.0, 13.0, rank, "spade", pip=rank != "A")
    wall_sign(b, "z-", ZN, 0.0, 41.4, 34.0, 3.0, "THE WHITE GLOVE CLUB NOTHING UP OUR SLEEVES", NIGHT_DEEP, "#ffe08a",
              proud=0.3)
    for k in range(8):
        _suit(b, SUITS[k % 4], _on("z-", ZN, -36.0 + k * 9.0, 20.4, 0.16), 2.4, "z-", GOLD, 0.24, "metal")
    _gx(b, -TX, TX, 17.5, 18.4, ZN - 0.5, ZN, IVORY)
    _bx(b, -TX, TX, RF - 1.7, RF - 0.2, ZN - 1.0, ZN, IVORY)
    # ---- the wizard's tower: stars all over it
    for face, at, u0, u1 in (("x+", TOWER[1] + T, TOWER[2], TOWER[3]), ("z-", TOWER[2] - T, X1, TOWER[1]), ("z+",
        TOWER[3] + T, X1, TOWER[1])):
        _stars(b, face, at, u0 + 0.5, u1 - 0.5, 9.4, 56.0, 15, rng, big=2.0,
               skip=[((-21.0, -15.0) if face[0] == "x" else (65.0, 71.0)) + (4.0, 52.0)])
        for y in (F1, F2, RF):
            _gx(b, *_span(face, u0 - 1.0, u1 + 1.0, y - 0.3, y + 0.3, at, 0.0, 0.3), GOLD, material="metal")


def _pack(b: ArenaArea) -> None:
    """The stage tower: a pack of cards seventy-eight high, its lid open, the
    top of the deck a place to stand."""
    x = DECK_X
    z0, z1 = ZN, ZP + H
    top = BR + 3.0
    _bx(b, -x, x, RF, BR - 0.6, z1 - T, z1, IVORY)
    _bx(b, -3.6, 3.6, BR - 0.6, BR, z1 - T, z1, IVORY)                  # (where the bridge comes in)
    for s in (-1.0, 1.0):
        a, c = sorted((s * 3.6, s * x))
        _bx(b, a, c, BR - 0.6, top, z1 - T, z1, IVORY)
        _bx(b, a, c, top, top + 0.4, z1 - T - 0.1, z1 + 0.1, GOLD, material="metal")
        a, c = sorted((s * x, s * (x - T)))
        _bx(b, a, c, RF - 0.6, top, z0 + T, z1 - T, IVORY)
        _bx(b, a - 0.1, c + 0.1, top, top + 0.4, z0 + T, z1 - T - 0.1, GOLD, material="metal")
    _bx(b, -x, x, RF, top, z0, z0 + T, IVORY)
    # the deck: every card's edge, and the hole down through all fifty-two
    plate(b, carve(rect(-x + T, x - T, z0 + T, z1 - T), [DROP]), BR, 0.6, IVORY)
    # ---- what is printed on the box.  Its sides: the back of a card
    mid = (z0 + z1) / 2.0
    for face, at, u, w in (("x+", x, mid, 28.0), ("x-", -x, mid, 28.0), ("z-", z0, 0.0, 50.0)):
        _gx(b, *_span(face, u - w / 2.0, u + w / 2.0, RF + 2.4, BR - 1.0, at, 0.0, 0.1), CRIMSON)
        _gx(b, *_span(face, u - w / 2.0 + 0.9, u + w / 2.0 - 0.9, RF + 3.3, BR - 1.9, at, 0.1, 0.2), GOLD,
            material="metal")
        n = 3 if w > 40 else 1
        for k in range(n):
            uu = u + (k - (n - 1) / 2.0) * 15.9
            b.box(_on(face, at, uu, (RF + BR) / 2.0 + 0.7, 0.24), [15.2, 21.0, 0.1], CRIMSON, collide=False,
                  decal="cab_back", r=[0.0, YAW[face], 0.0])
        if n == 1:
            for s in (-1.0, 1.0):
                for j in range(3):
                    _suit(b, SUITS[j if s > 0 else 3 - j], _on(face, at, u + s * 10.4, RF + 8.0 + j * 7.0, 0.3), 3.2,
                          face, CRIMSON, 0.2)
    # ...and its front: the spade, the maker, the promise
    b.cyl([0.0, 61.4, z1 + 0.1], [17.6, 0.5, 17.6], GOLD, collide=False, material="metal", r=[math.pi / 2, 0, 0])
    b.cyl([0.0, 61.4, z1 + 0.2], [16.4, 0.5, 16.4], NIGHT_DEEP, collide=False, r=[math.pi / 2, 0, 0])
    _suit(b, "spade", [0.0, 62.0, z1 + 0.56], 11.0, "z+", IVORY, 0.3)
    _suit(b, "heart", [0.0, 62.4, z1 + 0.8], 3.0, "z+", CRIMSON, 0.2)
    for s in (-1.0, 1.0):
        _card(b, "z+", z1, s * 18.0, 61.4, 17.0, "A" if s < 0 else "K", "diamond" if s < 0 else "club", pip=True)
    wall_sign(b, "z+", z1, 0.0, 50.0, 20.0, 2.4, "52 CARDS  53 BY MORNING", CRIMSON_DARK, "#ffe08a", proud=0.3)
    # ---- the lid, thrown back
    _wall_off(b, -x, x, top, top + 9.0, z0 - 0.5, z0 + 0.2)
    b.box([0.0, top + 5.2, z0 - 2.5], [2 * x - 0.6, 11.0, 0.5], IVORY, collide=False, r=[-0.4, 0.0, 0.0])
    b.box([0.0, top + 5.2, z0 - 2.1], [2 * x - 5.0, 8.2, 0.4], CRIMSON, collide=False, r=[-0.4, 0.0, 0.0])
    b.add("rbox", [0.0, top + 11.0, z0 - 4.9], [2 * x - 9.0, 2.6, 0.5], IVORY, collide=False, r=[-0.4, 0.0, 0.0])


def _hat_dressing(b: ArenaArea, rng: random.Random) -> None:
    """What is stuck in the ribbon of the hat on the roof, and sewn on the
    one on the tower."""
    a = math.pi / 4.0
    for k, (da, rank, suit, tilt, y) in enumerate(((0.0, "10", "heart", 0.14, 60.0), (0.16, "6", "spade", -0.12,
        59.0))):
        an = a + da
        r = HAT_R + 1.3 + 0.5 * k
        b.box([math.sin(an) * r, y, CZ + math.cos(an) * r], [8.0, 11.6, 0.3], SUIT_INK[suit], collide=False,
              decal="cab_c_" + rank, r=[0.0, an, tilt])
    # a pheasant's feather, for the other side
    b.add("feather", [-math.sin(0.9) * 27.0, 64.0, CZ + math.cos(0.9) * 27.0 - 1.0], [7.0, 20.0, 0.6], "#2aa8d8",
          collide=False, r=[0.2, -0.9, 0.5])
    cx, cz, y = (TOWER[0] + TOWER[1]) / 2.0, (TOWER[2] + TOWER[3]) / 2.0, 59.0
    slope = math.atan2(11.5, 34.0)
    for k in range(18):
        an = k * 2.4
        h = 5.0 + (k * 7 % 18) * 1.25
        r = 11.5 * (1.0 - h / 34.0) + 0.1
        s = 1.3 + 0.5 * (k % 3)
        b.add("star", [cx + math.sin(an) * r, y + h, cz + math.cos(an) * r], [s, s, 0.3],
              GOLD if k % 4 else "#ffffff", collide=False, material="metal",
              r=[-slope, an, 0.3 * (k % 4)])
    for an in (0.0, math.pi / 2.0, math.pi, -math.pi / 2.0):
        b.box([cx + math.sin(an) * 11.9, 60.8, cz + math.cos(an) * 11.9], [4.4, 3.4, 0.5], GOLD, collide=False,
              material="metal", r=[0.0, an, 0.0])


def _airs(b: ArenaArea) -> None:
    """What is in the air over it all: fog in the square, lights on the
    clouds, bunting, and the pack coming down again."""
    rig(b, "cabinet_fog", 0.0, 1.0, 60.0, pts=[(-76.0, 1.2, 66.0), (-44.0, 1.0, 104.0), (20.0, 1.2, 67.0), (60.0, 1.2,
        104.0), (84.0, 1.2, 72.0), (-10.0, 2.0, 93.0),
                                              (74.0, 1.2, 12.0), (72.0, 1.2, -62.0), (-76.0, 2.6, -18.0), (-72.0, 7.0,
                                                  -84.0), (36.0, 2.2, 91.0), (-84.0, 1.4, 94.0),
                                              (-20.0, 7.0, -104.0), (78.0, 1.2, -96.0)])
    for s in (-1.0, 1.0):
        _bx(b, s * 39.4 - 1.9, s * 39.4 + 1.9, RF, RF + 1.0, -35.9, -32.9, GOLD_DARK)
        _wall_off(b, s * 39.4 - 1.5, s * 39.4 + 1.5, RF + 1.0, RF + 4.6, -35.9, -32.9)
    rig(b, "cabinet_searchlights", 0.0, RF, -34.4, pts=[(-39.4, RF + 2.8, -34.4), (39.4, RF + 2.8, -34.4)])
    for k, (x0, z0, x1, z1, n) in enumerate(((-88.0, 62.0, 88.0, 108.0, 44), (-90.0, -60.0, -62.0, 42.0, 16), (62.0,
        -4.0, 90.0, 42.0, 10))):
        rig(b, "cabinet_cardfall", (x0 + x1) / 2.0, 62.0 if k == 0 else 44.0, (z0 + z1) / 2.0, n=n, pts=[(x0, 0.0,
            z0), (x1, 0.0, z1)])
    lines = []
    for a, c in (((-30.4, 33.0, 44.8), (-52.0, 27.0, 108.9)), ((-27.0, 34.4, 44.8), (-6.0, 28.0, 108.9)), ((27.0,
        34.4, 44.8), (8.0, 28.0, 108.9)),
                 ((58.0, 31.0, 44.8), (72.0, 26.0, 108.9)), ((60.9, 27.0, 40.0), (91.0, 20.6, 43.0)), ((60.9, 27.0,
                     22.0), (91.0, 20.6, 18.0))):
        lines += [a, c]
    rig(b, "cabinet_bunting", 0.0, 30.0, 76.0, pts=lines)


# ================================================================== the lot
def _marks(b: ArenaArea) -> None:
    """The guests' first places, both ends of every stair, the shots a
    spectator sees."""
    for i in range(8):
        for z in (65.0, 69.2):
            b.team_spawn("start", -15.4 + i * 4.4, 0.1, z, yaw=math.pi)
    vx0, vx1, vz0, vz1 = VOID
    rx0, rx1, rz0, rz1 = RING
    lane = {"s": (vz1 + rz1) / 2.0, "h": (rx0 + vx0) / 2.0, "d": (rz0 + vz0) / 2.0, "c": (vx1 + rx1) / 2.0}
    stair(b, (vx1 + 2.0, WL, lane["s"]), (vx0 - 2.0, G, lane["s"]))
    stair(b, (lane["h"], G, vz1 + 2.0), (lane["h"], F1, vz0 - 2.0))
    stair(b, (vx0 - 2.0, F1, lane["d"]), (vx1 + 2.0, F2, lane["d"]))
    stair(b, (lane["c"], F2, vz0 - 2.0), (lane["c"], RF, vz1 + 2.0))
    # the library's hidden ones
    zs = (STRIP[2] + STRIP[3]) / 2.0
    stair(b, (STRIP_DN[1] + 2.0, WL, zs), (STRIP_DN[0] - 2.0, G, zs))
    stair(b, (STRIP_UP[0] - 2.0, F1, zs), (STRIP_UP[1] + 2.0, F2, zs))
    # the tower: a turn of it to a floor
    tx, tz = TOWER[0] + 3.0, TOWER[3] - 3.0
    for lo, hi in ((WL, G), (G, F1), (F1, F2)):
        stair(b, (tx, lo, tz), (tx, hi, tz))
    # the theatre's
    for x in (-21.5, 21.5):
        stair(b, (x, 1.5, -56.0), (x, BOARDS, -67.4))
    for x in (-39.8, 39.8):
        stair(b, (x, TRAP, -68.0), (x, BOARDS, -86.0))
    stair(b, ((WING_UP[0] + WING_UP[1]) / 2.0, BOARDS, WING_UP[2] - 2.0), ((WING_UP[0] + WING_UP[1]) / 2.0, F1,
                                                                           WING_UP[3] + 2.0))
    stair(b, ((WING_FLY[0] + WING_FLY[1]) / 2.0, F1, WING_FLY[2] + 2.0), ((WING_FLY[0] + WING_FLY[1]) / 2.0, F2,
                                                                          WING_FLY[3] - 1.4))
    stair(b, (0.0, CUPS, -51.6), (0.0, TRAP, -67.4))
    stair(b, (36.8, WL, -54.0), (36.8, TRAP, -67.4))
    # the ones outside: the porch, the loft's gold stair, the ribbon
    stair(b, (0.0, 0.6, 59.4), (0.0, G, 48.6))
    stair(b, (31.2, F2, -25.4), (31.2, RF, -3.4))
    stair(b, (-29.0, RF, RIBBON_W[2] - 2.0), (-29.0, 60.0, RIBBON_W[3] + 3.0))
    stair(b, (-21.0, 60.0, 26.6), (9.6, BR, 24.8))
    stair(b, (57.4, 0.1, -47.1), (47.0, G, -47.1))
    stair(b, (62.0, 0.1, -102.0), (42.0, BOARDS, -102.0))
    # the burrows' two ways up
    stair(b, (-42.0, WL - 2.0, 70.0), (-42.0, PARK_Y, 90.0))
    stair(b, (-66.0, WL - 2.0, -2.4), (-86.0, MAUS_Y, -2.4))
    b.camera(-52.0, 20.0, 98.0, 6.0, 40.0, 8.0)
    b.camera(0.0, 27.0, 23.0, 0.0, 22.0, -12.0)
    b.camera(-58.0, 92.0, 62.0, 4.0, 62.0, -18.0)
    b.camera(-30.0, 22.0, -36.0, 6.0, 12.0, -78.0)
    b.camera(24.0, 1.0, 22.0, -10.0, -4.0, -14.0)
    b.extra.update({"accent": "#e8b83a", "twist": "shuffle", "twist_every": [32.0, 44.0], "twist_for": 28.0,
                    "twist_warn": 5.0,
                    "round_seconds": 190.0})


def build(b: ArenaArea) -> None:
    rng = random.Random(1926)
    walls, tower, theatre = _house_walls(), _tower_walls(), _theatre_walls()
    _ground(b)
    for w in (walls, tower, theatre):
        w.build(b)
    _floors(b)
    _under_floors(b)
    _theatre_floors(b)
    _stairs(b)
    # the giants
    _porch(b)
    _hat_tower(b)
    _ribbon(b)
    _pack(b)
    _bridge(b)
    _wizard_hat(b)
    _facade(b, rng)
    _sides(b, rng)
    _hat_dressing(b, rng)
    _airs(b)
    # the house, from the street up
    _hall(b, walls, rng)
    _hat_check(b, walls)
    _library(b, walls)
    _card_room(b, walls)
    _dining(b, walls)
    _automata(b, walls)
    _bar(b, walls)
    _seance(b, walls)
    _upside_down(b, walls)
    _flea_circus(b, walls)
    _workshop(b, walls)
    _wardrobe(b, walls)
    _gallery(b, theatre, rng)
    _terrace(b, walls)
    _roof_garden(b, walls)
    _loft(b)
    _roofs(b, rng)
    _brim(b, rng)
    _deck_top(b)
    # the theatre, and what is under it all
    _auditorium(b, theatre, rng)
    _passages(b, theatre)
    _stage(b, theatre, rng)
    _hat_hall(b, walls)
    _burrows(b, rng)
    _tunnels(b)
    _escapes(b, walls)
    _cups(b, theatre)
    _trap_room(b, theatre)
    # out of doors
    _square(b, rng)
    _garden(b, rng)
    _mews(b, rng)
    _london(b, rng)
    _marks(b)
