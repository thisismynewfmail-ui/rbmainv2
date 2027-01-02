"""Wraithwood Halt -- a haunted forest branch line at moonlit midnight, where
it is always very nearly 3:33 and a train that crashed a hundred years ago
still runs.

A hundred years ago tonight the 3:33 went off the middle viaduct into the
tarn.  Nobody told the 3:33.  When the bells toll it comes again, out of the
bricked-up tunnel at the far end of a line and down the whole of it, and
whatever is not standing under one of the lych-gates goes with it.

Layout (north is -z; the moon hangs in the east, over the tarn)::

    z -250  the dead carriages' yard   TERMINAL REST, the hill of tombs   THE GLEN, the      the north shore   the SIGNALMAN'S TOWER
            PLATFORM 3 1/2 (lane a)     the Avenue: carriage mausoleums     ghosts' ball                        OWL'S END (lane b ends)
                                \\                 the MAW \\     vespers     matins ____ the north viaduct ___ /
            WRAITHWOOD HALT        the WRAITHWOOD: lantern    \\    /    \\   /                                   the TOLL HOUSE
    z    0  the clock tower,       trees, tree houses and      THE ABBEY        the broken viaduct,             and its bell,
            waiting room, lost     their bridges, mist         ROUNDHOUSE       the MIRROR TARN, the wreck      the moondial
            property                                          /    \\    /   \\ ____ the south viaduct ___
            PLATFORM 13 (lane b)   LITTLE HOBBLING,   TUNNEL ROW   compline     nones                         \\ PUMPKIN END (lane a ends)
    z +250  the engine shed        its crooked street     the chapel    the LEFT LUGGAGE     the south shore  the WITCH'S KITCHEN GARDEN

Levels, from the bottom: the tarn (8) and the crypt line (10) that runs from
a gothic portal in the wood, under the abbey by way of The Last Stop, to the
landing stage; the wood's floor (10); the Halt (12); the High Street and the
Avenue climbing out of the hollow (10 to 18); the tree houses and the bridges
that cross over both lines (26); the abbey's terrace and the viaducts (28);
the crags the lines tunnel through (37); the toll ridge (39); the summit of
the hill of tombs (47).

The mirror: whatever stands over the tarn is built again upside down under
it, so the black water shows it -- except that the middle viaduct, which
has been broken for a hundred years, is whole in the reflection.

The twist (``ghosttrain``) is app/game/worlds/area_rules/rail_rivals/
ghosttrain.py.  What it needs from the place is in ``extra["ghost"]``: the
ghost line down each lane, the shelters on it (where a cart is safe, and
which side the ghost line swings round it), the seance bell in the abbey,
and The Last Stop, where the people it sweeps up are put off.
"""
from __future__ import annotations

import math
import random
from typing import Dict, List, Optional, Sequence, Tuple

from ..kit import ArenaArea, carve, ground, rect, sign_decal, slab
from . import common, rails
from .land import Land, cumulative, densify, height_at, world_lane
from .newlines import blocked_by, lay_piece, levers_at, rim, scatter, smooth
from .rails import fillet, mirror

Point = Tuple[float, float]
Rect = Tuple[float, float, float, float]
Spot = Tuple[float, float, float]

HALF = (400.0, 250.0)
MOON = (0.84, 0.46, 0.28)       # where the moon hangs: low in the east, over the tarn
SKY = {"top": "#0f1648", "horizon": "#3c66b8", "sun": list(MOON), "clouds": 0.36, "tint": "#7484cc"}
AMBIENT = "#8a92d8"
GROUND = "#2f7f68"
FOG = 1000.0

# --------------------------------------------------------------- palette
MOSS = "#3fa886"                # the forest's floor by moonlight
MOSS_DEEP = "#2f8c88"           # ... down in the hollows
MOSS_HIGH = "#5cc09a"           # ... up on the ridges
LAWN = "#4fbf86"
LAWN_DARK = "#43a878"
HEATH = "#7f66c0"
LITTER = "#c46a34"              # last autumn's leaves, and the autumn's before
LITTER_GOLD = "#c8973a"
LITTER_PLUM = "#8a4a8e"
PATH = "#9a92cc"
PATH_DARK = "#7f78b2"
COBBLE = "#8a86b8"
COBBLE_DARK = "#75719f"
SHINGLE = "#6a70a4"
FLAG = "#a5a2d0"                # the abbey's flagstones
FLAG_DARK = "#8784b4"
STONE = "#9a98c4"
STONE_DARK = "#74729c"
STONE_PALE = "#c6c4e6"
ROCK = "#5d5a86"
ROCK_DARK = "#474670"
SLATE = "#46508e"
SLATE_DARK = "#343a6c"
BARK = "#6e4c66"
BARK_DARK = "#523850"
BARK_PALE = "#8c6880"
TIMBER = "#6e4636"
TIMBER_DARK = "#4a3030"
PLANK = "#a8745a"
PLASTER = ("#f0dcb4", "#e8c8a0", "#d8d0e8", "#c8e0d0", "#f0c8b0")
IRON = "#33334c"
BRASS = "#e8b23a"
CREAM = "#f6ecd2"
INK = "#1a1630"
PUMPKIN = "#ff8a22"
PUMPKIN_DARK = "#e0661a"
VINE = "#4f9f42"
SPECTRE = "#7dffc4"             # everything that is dead and lit
SPECTRE_BLUE = "#7ac8ff"
LAMPLIGHT = "#ffb84a"
GLASS_WARM = "#ffcf6a"
WATER = "#0a1434"
BRICK = "#a05666"
CRIMSON = "#c42c46"
MIDNIGHT = "#3448a8"
LEAVES = {"orange": ("#ff8a2e", "#e8662a", "#ffae3e"), "plum": ("#a04ac0", "#7e3aa4", "#c868d8"),
          "crimson": ("#e0385a", "#b82a50", "#ff5a6a"), "gold": ("#ffc83a", "#e8a02a", "#ffe06a"),
          "teal": ("#2aa8a0", "#1f8a92", "#4accb8")}

# ----------------------------------------------------------------- lanes
WAY = [(-376.0, -150.0), (-304.0, -150.0), (-262.0, -108.0), (-150.0, -108.0), (-96.0, -62.0), (0.0, 0.0),
       (96.0, 62.0), (138.0, 104.0), (300.0, 104.0), (330.0, 150.0), (382.0, 150.0)]
HALT_Y = 12.0
HOLLOW_Y = 10.0
TOP_Y = 28.0                    # the abbey's terrace, and the viaducts
END_Y = 22.0
PROFILE_X = [(-400.0, HALT_Y), (-318.0, HALT_Y), (-286.0, 11.0), (-256.0, HOLLOW_Y), (-182.0, HOLLOW_Y),
             (-150.0, 13.8), (-96.0, 21.5), (-34.0, TOP_Y), (286.0, TOP_Y), (330.0, END_Y), (400.0, END_Y)]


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
CUM = cumulative(LANE_A)
TOTAL = CUM[-1]
SIDE_OF = {"a": 1.0, "b": -1.0}  # lane b is lane a in a mirror: every side swaps over


def _d_at(x: float) -> float:
    """How far along lane a its line is at ``x`` (it never doubles back)."""
    for (x0, _z0), (x1, _z1), d0, d1 in zip(LANE_A, LANE_A[1:], CUM, CUM[1:]):
        if x <= x1:
            return d0 + (d1 - d0) * max(0.0, (x - x0) / (x1 - x0))
    return TOTAL


# ------------------------------------------------------------ the shelters
# (where each lych-gate's middle is along lane a, and which side of the line
# the ghost line swings round it: always the side toward the middle)
SHELTER_HALF = 14.0             # a lych-gate covers this much track either way
LOOP_OFF = 12.5                 # how far aside the ghost line swings
LOOP_EASE = 26.0                # over how much track it swings out, and back
SHELTERS = ((_d_at(-196.0), -1.0), (_d_at(-78.0), -1.0), (_d_at(100.0), 1.0), (_d_at(268.0), 1.0))
SHELTER_NAMES = {"a": ("the Mourners' Gate", "Compline Gate", "Nones Gate", "the Garden Gate"),
                 "b": ("the Village Gate", "Vespers Gate", "Matins Gate", "the Tower Gate")}


def ghost_offset(d: float) -> float:
    """How far to lane a's right the ghost line runs, ``d`` along it."""
    for at, side in SHELTERS:
        away = abs(d - at) - SHELTER_HALF
        if away < LOOP_EASE:
            return side * LOOP_OFF * (1.0 - smooth(max(0.0, away) / LOOP_EASE))
    return 0.0


def _ghost_path() -> List[Spot]:
    """Lane a's ghost line as [(x, z, y)]: the track itself, swung out round
    every shelter, carried on straight into the rock at both ends."""
    out = []
    d = 0.0
    while d <= TOTAL + 1e-6:
        x, z, _yaw = rails.beside(LANE_A, d, ghost_offset(d))
        out.append((x, z, height_at(LANE_A, YS, d)))
        d += 3.0
    x0, z0, y0 = out[0]
    x1, z1, y1 = out[-1]
    return [(x0 - 44.0, z0, y0)] + out + [(x1 + 38.0, z1, y1)]


GHOST_A = _ghost_path()

# -------------------------------------------------------------- the tarn
TARN_X, TARN_HALF, TARN_END = 191.0, 42.0, 186.0
WATER_TOP = 8.0
DROWN_Y = 2.6
DEEP_Y = -72.0
SHORE_Y = 10.0
VIA = (148.0, 236.0)            # the viaducts' decks, west to east
BROKEN = (112.0, 264.0)         # the middle one's, before


def tarn(x: float, z: float) -> float:
    """Under 1 in the tarn, over 1 on land: a long oval with a wandering
    shore."""
    w = TARN_HALF + 2.6 * math.sin(z / 19.0) + 1.8 * math.sin(z / 7.3 + 1.0)
    u, v = abs(x - TARN_X) / w, abs(z + 4.0 * math.sin(x / 15.0)) / TARN_END
    return (u ** 3 + v ** 3) ** (1.0 / 3.0)


TARN_RECT = rect(TARN_X - 50.0, TARN_X + 50.0, -190.0, 190.0)

# ------------------------------------------------------------ the crypt line
CRYPT_Y = 10.0                  # its floor (the platforms stand a step above it)
CRYPT_TOP = 26.0                # the rock over it starts here
PLAT_Y = CRYPT_Y + 1.6
TUNNEL = rect(-112.0, 112.0, -10.0, 10.0)            # (the land's cells meet at x = 4i, z = 4j + 2)
CAVERN = rect(-48.0, 48.0, -26.0, 26.0)
SHAFT_IN, SHAFT_OPEN, SHAFT_TOP = 26.0, 34.0, 66.0      # the stairs' foot, where the sky starts, their head

# ------------------------------------------------------------- the crags
CRAG = (-127.0, 88.5)           # the middle of each tunnel (z either way)
CRAG_T = (0.7612, -0.6485)      # the way the line runs through it (x, |z|)
CRAG_HALF = 20.0                # half the tunnel's length
CRAG_TOP = 37.5
CRAG_CEIL = 34.2

# ------------------------------------------------------------ the places
SPURS = (rect(-112.0, -56.0, -30.0, 30.0), rect(56.0, 112.0, -30.0, 30.0))
WOOD = (-206.0, 0.0, 100.0, 78.0)            # the hollow the Wraithwood stands in: middle, half sizes
AXIS = -196.0                                # the great stair up the hill of tombs
TERRACES = ((rect(-228.0, -132.0, -246.0, -126.0), 18.0), (rect(-252.0, -140.0, -246.0, -142.0), 26.0),
            (rect(-244.0, -148.0, -246.0, -162.0), 33.0), (rect(-232.0, -160.0, -246.0, -178.0), 40.0),
            (rect(-224.0, -168.0, -246.0, -198.0), 47.0))
BASTION = rect(-244.0, -228.0, -146.0, -122.0)
HIGH_Y = 26.0                                # the tree houses' decks, and the bridges'
BRIDGE_X = -236.0
GIANTS = (  # x, z, how thick, how tall, its leaves, which way its face starts, a deck round it
    (-236.0, -62.0, 11.0, 58.0, "plum", 0.6, True), (-236.0, 0.0, 12.0, 66.0, "orange", 1.6, True),
    (-236.0, 62.0, 11.0, 60.0, "crimson", 2.4, True), (-176.0, 0.0, 12.0, 62.0, "gold", 1.57, True),
    (-290.0, -40.0, 9.0, 50.0, "teal", -1.6, False), (-292.0, 36.0, 10.0, 54.0, "plum", -1.6, False),
    (-198.0, -52.0, 9.0, 52.0, "crimson", 0.0, False), (-196.0, 50.0, 10.0, 56.0, "teal", 3.1, False),
    (-146.0, -40.0, 9.0, 48.0, "orange", -0.8, False), (-148.0, 42.0, 9.0, 50.0, "plum", -2.2, False))
GLEN = (22.0, -166.0)                        # the mushroom glen
GLEN_Y = 17.0
HEAP = (26.0, 170.0)                         # the left luggage
HEAP_Y = 22.0
RIDGE = (334.0, 0.0)                         # the toll house
TOWER = (296.0, -212.0)                      # the signalman's
GARDEN = (296.0, 208.0)                      # the witch's
BELL = (-44.0, 0.0)                          # the seance bell

DEPOTS = (("a", 0.386, 1.0, "COMPLINE HALT", 1, CRIMSON),
          ("a", 0.636, -1.0, "NONES HALT", 2, MIDNIGHT),
          ("a", 0.852, -1.0, "GARDEN HALT", 3, CRIMSON),
          ("b", 0.386, -1.0, "VESPERS HALT", 1, MIDNIGHT),
          ("b", 0.636, 1.0, "MATINS HALT", 2, CRIMSON),
          ("b", 0.852, 1.0, "TOWER HALT", 3, MIDNIGHT))
LEVER_SPOTS = {"a": ((_d_at(-156.0) / TOTAL, 1.0), (0.560, -1.0), (0.925, 1.0)),
               "b": ((_d_at(-156.0) / TOTAL, -1.0), (0.560, 1.0), (0.925, -1.0))}
COAL = ((-288.0, -84.0), (-288.0, 84.0), (-100.0, -19.0), (-100.0, 19.0), (88.0, -19.0), (88.0, 19.0),
        (268.0, -62.0), (268.0, 62.0))

KEEP: List[Rect] = []
BASES: Dict = {}
RIGS: Dict[str, list] = {}
PADS: Dict[str, float] = {}


# ============================================================= the tools
def _keep(x0: float, x1: float, z0: float, z1: float, pad: float = 0.0) -> None:
    KEEP.append(rect(min(x0, x1) - pad, max(x0, x1) + pad, min(z0, z1) - pad, max(z0, z1) + pad))


def _blocked(x: float, z: float, pad: float = 2.0) -> bool:
    return blocked_by(KEEP, x, z, pad) or tarn(x, z) < 1.06


def _off_line(x: float, z: float) -> float:
    """How far (x, z) is from the nearest track, the ghost loops too."""
    return min(NEAR_A(x, z)[0], NEAR_A(x, -z)[0], NEAR_GHOST(x, z)[0], NEAR_GHOST(x, -z)[0])


def _mix(a: str, c: str, k: float) -> str:
    """Colour ``a`` taken ``k`` of the way to ``c``."""
    pa = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    pc = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(int(round(u + (v - u) * k)) for u, v in zip(pa, pc))


def _turn(rx: float, ry: float, rz: float) -> List[float]:
    """The renderer's rotation (yaw, then pitch, then roll), row by row."""
    cx, sx, cy, sy, cz, sz = (math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz))
    return [cy * cz + sy * sx * sz, -cy * sz + sy * sx * cz, sy * cx, cx * sz, cx * cz, -sx,
            -sy * cz + cy * sx * sz, sy * sz + cy * sx * cz, cy * cx]


class Turned:
    """Parts laid out in a frame of their own, turned any way at all: what
    leans in this place leans through one of these.  Nothing drawn in one
    collides -- only square things do -- so whatever a body can reach has a
    straight core of its own inside it."""

    def __init__(self, b: ArenaArea, at: Sequence[float], rx: float = 0.0, ry: float = 0.0, rz: float = 0.0,
                 r: Optional[List[float]] = None):
        self.b, self.o, self.r = b, tuple(at), r or _turn(rx, ry, rz)

    def at(self, u: float, v: float, w: float) -> Spot:
        r, (x, y, z) = self.r, self.o
        return (x + r[0] * u + r[1] * v + r[2] * w, y + r[3] * u + r[4] * v + r[5] * w,
                z + r[6] * u + r[7] * v + r[8] * w)

    def spin(self, rx: float, ry: float, rz: float) -> List[float]:
        a, q = self.r, _turn(rx, ry, rz)
        return [sum(a[3 * i + k] * q[3 * k + j] for k in range(3)) for i in range(3) for j in range(3)]

    def child(self, u: float, v: float, w: float, rx: float = 0.0, ry: float = 0.0, rz: float = 0.0) -> "Turned":
        return Turned(self.b, self.at(u, v, w), r=self.spin(rx, ry, rz))

    def part(self, kind: str, p: Sequence[float], s: Sequence[float], c: str, rx: float = 0.0, ry: float = 0.0,
             rz: float = 0.0, wrap: bool = False, **kw):
        m = self.spin(rx, ry, rz)
        ex = math.asin(max(-1.0, min(1.0, -m[5])))
        if abs(math.cos(ex)) < 1e-6:
            e = [ex, math.atan2(-m[6], m[0]), 0.0]
        else:
            e = [ex, math.atan2(m[2], m[8]), math.atan2(m[3], m[4])]
        kw.setdefault("collide", False)
        part = self.b.add(kind, self.at(*p), s, c, r=e, **kw)
        if wrap:
            part["dw"] = 1
        return part

    def box(self, p, s, c, **kw):
        return self.part("box", p, s, c, **kw)


TURN = {"z+": 0.0, "x+": math.pi / 2.0, "z-": math.pi, "x-": -math.pi / 2.0}


class Front(Turned):
    """Something with a front, facing one way square on: u runs to the right
    of whoever stands looking at it, w comes out of it toward them.  Square
    to the world, so everything in it is solid unless it says otherwise."""

    def __init__(self, b: ArenaArea, x: float, y: float, z: float, facing: str = "z+"):
        super().__init__(b, (x, y, z), 0.0, TURN[facing], 0.0)
        self.facing = facing

    def box(self, p, s, c, **kw):
        if not any(kw.get(k) for k in ("rx", "ry", "rz")):
            kw.setdefault("collide", True)
        return self.part("box", p, s, c, **kw)

    def cyl(self, p, s, c, **kw):
        if not any(kw.get(k) for k in ("rx", "ry", "rz")):
            kw.setdefault("collide", True)
        return self.part("cyl", p, s, c, **kw)

    def rect(self, u0: float, u1: float, w0: float, w1: float) -> Rect:
        x0, _y, z0 = self.at(u0, 0.0, w0)
        x1, _y, z1 = self.at(u1, 0.0, w1)
        return rect(min(x0, x1), max(x0, x1), min(z0, z1), max(z0, z1))

    def lean(self, u: float, v: float, w: float, rx: float = 0.0, ry: float = 0.0, rz: float = 0.0) -> Turned:
        return self.child(u, v, w, rx, ry, rz)


def _wrap(part: Dict) -> Dict:
    """Print a part's decal all over it, not just on its front."""
    part["dw"] = 1
    return part


def _limb(b: ArenaArea, p: Sequence[float], yaw: float, pitch: float, length: float, w: float, colour: str,
          decal: str = "") -> Spot:
    """A bough from ``p``, ``length`` long: out along ``yaw``, up by
    ``pitch``.  Returns where it ends."""
    d = (math.sin(yaw) * math.cos(pitch), math.sin(pitch), math.cos(yaw) * math.cos(pitch))
    part = b.box([p[0] + d[0] * length / 2.0, p[1] + d[1] * length / 2.0, p[2] + d[2] * length / 2.0],
                 [w, w, length + w * 0.6], colour, r=[-pitch, yaw, 0.0021], collide=False, decal=decal)
    if decal:
        part["dw"] = 1
    return (p[0] + d[0] * length, p[1] + d[1] * length, p[2] + d[2] * length)


def _rod(b: ArenaArea, p: Sequence[float], q: Sequence[float], w: float, colour: str, **kw) -> None:
    """A thin straight thing from ``p`` to ``q`` (a rope, a stay, a rail)."""
    dx, dy, dz = q[0] - p[0], q[1] - p[1], q[2] - p[2]
    run = math.hypot(dx, dz)
    kw.setdefault("collide", False)
    b.box([(p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0, (p[2] + q[2]) / 2.0], [w, w, math.hypot(run, dy)], colour,
          r=[-math.atan2(dy, run), math.atan2(dx, dz), 0.0021], **kw)


def _lamp(b: ArenaArea, x: float, z: float, y: float, h: float = 9.0, arm: str = "", post: str = IRON) -> None:
    """A gas lamp: a foot, a crooked iron post, the lantern at its top (its
    flame is the client's: it burns blue when the ghost train is coming)."""
    b.box([x, y + 0.4, z], [1.7, 0.8, 1.7], post, material="metal")
    b.box([x, y + h / 2.0, z], [0.6, h, 0.6], post, material="metal")
    b.box([x, y + 1.4, z], [1.0, 1.2, 1.0], post, material="metal")
    ax, az = {"": (0.0, 0.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0), "z+": (0.0, 1.0), "z-": (0.0, -1.0)}[arm]
    lx, lz = x + ax * 2.4, z + az * 2.4
    if arm:
        b.box([x + ax * 1.3, y + h + 0.15, z + az * 1.3], [0.4 + abs(ax) * 2.8, 0.4, 0.4 + abs(az) * 2.8], post,
              material="metal")
        ly = y + h - 1.6
    else:
        ly = y + h + 0.95
    _lantern(b, lx, ly, lz, post, lit=ly - y)


def _lantern(b: ArenaArea, x: float, y: float, z: float, post: str = IRON, size: float = 1.0, lit: float = 0.0) -> None:
    """The lantern itself, its middle at ``y``: a cage with a hat on it.
    ``lit`` is how far under it the ground its light falls on is (0: none)."""
    s = size
    b.box([x, y + 1.0 * s, z], [1.9 * s, 0.35 * s, 1.9 * s], post, material="metal", collide=False)
    b.box([x, y + 1.35 * s, z], [1.0 * s, 0.4 * s, 1.0 * s], post, material="metal", collide=False)
    b.box([x, y - 0.95 * s, z], [1.5 * s, 0.25 * s, 1.5 * s], post, material="metal", collide=False, r=[0.0, 0.0, 0.0021])
    for sx in (-0.72, 0.72):
        for sz in (-0.72, 0.72):
            b.box([x + sx * s, y, z + sz * s], [0.14 * s, 1.8 * s, 0.14 * s], post, material="metal", collide=False)
    _rig("lamps", (x, y, z, s, round(lit, 2)))


def _rig(kind: str, entry) -> None:
    RIGS.setdefault(kind, []).append(entry)


def _hung(x: float, y: float, z: float, drop: float, kind: int = 0) -> None:
    """Something on a rope from (x, y, z), swinging (the client's): 0 a
    lantern, 1 a hollowed pumpkin, 2 a bottle of something that glows, 3 a
    birdcage with nobody in it."""
    _rig("hung", (x, y, z, drop, kind))


def _sign(b: ArenaArea, x: float, y: float, z: float, w: float, h: float, text: str, facing: str,
          bg: str = CREAM, fg: str = INK, frame: str = "", t: float = 0.5) -> None:
    """A painted board flat on a wall, its back on the wall's face."""
    ox, oz = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}[facing]
    if frame:
        b.box([x + ox * (t - 0.12) / 2.0, y, z + oz * (t - 0.12) / 2.0], [w + 0.5, h + 0.5, t - 0.12], frame,
              r=[0.0, TURN[facing], 0.0])
    b.box([x + ox * t / 2.0, y, z + oz * t / 2.0], [w, h, t], bg, r=[0.0, TURN[facing], 0.0],
          decal=sign_decal(text, bg, fg, w / h))


def _panel(b: ArenaArea, x: float, y: float, z: float, w: float, h: float, name: str, facing: str, back: str = INK,
           t: float = 0.16, collide: bool = False, material: str = "") -> None:
    """A painted panel (a window, a poster, a door) flat on a wall."""
    ox, oz = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}[facing]
    b.box([x + ox * t / 2.0, y, z + oz * t / 2.0], [w, h, t], back, r=[0.0, TURN[facing], 0.0], decal=name,
          collide=collide, material=material)


def _sticker(b: ArenaArea, p: Sequence[float], s: Sequence[float], name: str, yaw: float = 0.0, rx: float = 0.0,
             both: bool = True, collide: bool = False) -> Dict:
    """A picture with nothing behind it: a railing, a cobweb, tracery."""
    part = b.box(p, s, "#ffffff", r=[rx, yaw, 0.0], decal=name, collide=collide, alpha=-1.0)
    if both:
        part["dw"] = 1
    return part


def _railing(b: ArenaArea, x0: float, z0: float, x1: float, z1: float, y: float, h: float = 3.4,
             every: float = 6.0) -> None:
    """Iron railings along x or z: posts with a knob on, a rail top and
    bottom, and the bars and spearheads painted on a pane between them."""
    along_x = abs(z1 - z0) < 1e-6
    lo, hi = (min(x0, x1), max(x0, x1)) if along_x else (min(z0, z1), max(z0, z1))
    at = z0 if along_x else x0
    n = max(1, int(round((hi - lo) / every)))
    for k in range(n + 1):
        u = lo + (hi - lo) * k / n
        px, pz = (u, at) if along_x else (at, u)
        b.box([px, y + h / 2.0 + 0.2, pz], [0.5, h + 0.4, 0.5], IRON, material="metal")
        b.box([px, y + h + 0.65, pz], [0.8, 0.5, 0.8], IRON, material="metal", collide=False)
        if k < n:
            mid = lo + (hi - lo) * (k + 0.5) / n
            run = (hi - lo) / n - 0.5
            mx, mz = (mid, at) if along_x else (at, mid)
            size = [run, 0.24, 0.24] if along_x else [0.24, 0.24, run]
            for v in (0.5, h - 0.9):
                b.box([mx, y + v, mz], size, IRON, material="metal", collide=False)
            _sticker(b, [mx, y + h / 2.0, mz], [run, h, 0.1], "gt_railing", 0.0 if along_x else math.pi / 2.0,
                     collide=True)


def _steps(b: ArenaArea, axis: str, near: float, far: float, lo: float, hi: float, y0: float, y1: float, colour: str,
           fill: float, edge: str = "") -> None:
    """A flight from ``near`` (at y0) to ``far`` (at y1), each step a block
    down to ``fill``, a paler nosing on every one."""
    n = max(1, int(math.ceil(abs(y1 - y0) / 1.05)))
    for i in range(n):
        a, c = near + (far - near) * i / n, near + (far - near) * (i + 1) / n
        top = y0 + (y1 - y0) * (i + 1) / n
        x0, x1, z0, z1 = (min(a, c), max(a, c), lo, hi) if axis == "x" else (lo, hi, min(a, c), max(a, c))
        b.box([(x0 + x1) / 2.0, (top + fill) / 2.0, (z0 + z1) / 2.0], [x1 - x0, top - fill, z1 - z0],
              colour if i % 2 == 0 else _mix(colour, "#ffffff", 0.07))
        if edge:
            s = 1.0 if far > near else -1.0
            if axis == "x":
                b.box([a + s * 0.2, top + 0.03, (lo + hi) / 2.0], [0.4, 0.06, hi - lo - 0.6], edge, collide=False)
            else:
                b.box([(lo + hi) / 2.0, top + 0.03, a + s * 0.2], [hi - lo - 0.6, 0.06, 0.4], edge, collide=False)


def _ashlar(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, colour: str,
            tile: float = 16.0, decal: str = "gt_ashlar", **kw) -> None:
    """A mass of dressed stone, cut into blocks of about ``tile`` so the
    courses painted on it stay the size of stones."""
    nx, ny, nz = (max(1, int(round((hi - lo) / tile))) for lo, hi in ((x0, x1), (y0, y1), (z0, z1)))
    for i in range(nx):
        for j in range(ny):
            for k in range(nz):
                xa, xb = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx
                ya, yb = y0 + (y1 - y0) * j / ny, y0 + (y1 - y0) * (j + 1) / ny
                za, zb = z0 + (z1 - z0) * k / nz, z0 + (z1 - z0) * (k + 1) / nz
                _wrap(b.box([(xa + xb) / 2.0, (ya + yb) / 2.0, (za + zb) / 2.0], [xb - xa, yb - ya, zb - za], colour,
                            decal=decal, **kw))


def _roof(t: Turned, w: float, d: float, y: float, rise: float, colour: str, along: str = "u", over: float = 1.0,
          decal: str = "gt_shingle", boards: str = TIMBER_DARK) -> None:
    """A steep roof over ``w`` by ``d`` in ``t``'s frame, its ridge along u
    (or w): two slopes of slates, barge boards, a ridge with a finial at
    each end."""
    if along == "u":
        half, ln = d / 2.0 + over, w + 2.0 * over
        for s in (-1.0, 1.0):
            t.part("wedge", (0.0, y + rise / 2.0, s * half / 2.0), (ln, rise, half), colour,
                   ry=0.0 if s > 0 else math.pi, decal=decal, wrap=True)
            slope = math.hypot(half, rise)
            for e in (-1.0, 1.0):
                t.box((e * (ln / 2.0 + 0.12), y + rise / 2.0 + 0.1, s * half / 2.0), (0.4, 0.7, slope + 0.5), boards,
                      rx=s * math.atan2(rise, half))
        t.box((0.0, y + rise + 0.08, 0.0), (ln + 0.6, 0.5, 0.7), boards)
        for e in (-1.0, 1.0):
            t.box((e * (ln / 2.0 + 0.1), y + rise + 1.1, 0.0), (0.4, 2.0, 0.4), boards)
            t.box((e * (ln / 2.0 + 0.1), y + rise + 1.6, 0.0), (0.9, 0.4, 0.9), boards)
    else:
        half, ln = w / 2.0 + over, d + 2.0 * over
        for s in (-1.0, 1.0):
            t.part("wedge", (s * half / 2.0, y + rise / 2.0, 0.0), (ln, rise, half), colour,
                   ry=s * math.pi / 2.0, decal=decal, wrap=True)
            slope = math.hypot(half, rise)
            for e in (-1.0, 1.0):
                t.box((s * half / 2.0, y + rise / 2.0 + 0.1, e * (ln / 2.0 + 0.12)), (slope + 0.5, 0.7, 0.4), boards,
                      rz=-s * math.atan2(rise, half))
        t.box((0.0, y + rise + 0.08, 0.0), (0.7, 0.5, ln + 0.6), boards)
        for e in (-1.0, 1.0):
            t.box((0.0, y + rise + 1.1, e * (ln / 2.0 + 0.1)), (0.4, 2.0, 0.4), boards)
            t.box((0.0, y + rise + 1.6, e * (ln / 2.0 + 0.1)), (0.9, 0.4, 0.9), boards)


def _roof_core(b: ArenaArea, area: Rect, y: float, rise: float, colour: str, along: str = "x", tiers: int = 3) -> None:
    """What holds a roof up, inside it: steps a body can stand on, out of
    sight under the slates."""
    x0, x1, z0, z1 = area
    for i in range(tiers):
        k = (i + 1.0) / (tiers + 0.35)
        if along == "x":
            inset = (z1 - z0) / 2.0 * k
            r = (x0 + 0.3, x1 - 0.3, z0 + inset, z1 - inset)
        else:
            inset = (x1 - x0) / 2.0 * k
            r = (x0 + inset, x1 - inset, z0 + 0.3, z1 - 0.3)
        ya, yb = y + rise * i / (tiers + 0.35), y + rise * (i + 1) / (tiers + 0.35)
        b.box([(r[0] + r[1]) / 2.0, (ya + yb) / 2.0, (r[2] + r[3]) / 2.0], [r[1] - r[0], yb - ya, r[3] - r[2]], colour)


# ==================================================================== land
# the lamps that stand on the ground: x, z, which way the arm points; the
# ground is painted in their light
LAMPS = [
    # the Halt's forecourt and the road into the wood
    (-322.0, -24.0, ""), (-322.0, 24.0, ""), (-322.0, -72.0, ""), (-322.0, 72.0, ""), (-322.0, -116.0, ""),
    (-322.0, 116.0, ""), (-300.0, -7.0, ""), (-300.0, 7.0, ""), (-266.0, -8.0, "z+"), (-210.0, 8.0, "z-"),
    (-130.0, -11.0, "z+"), (-130.0, 11.0, "z-"),
    # the Avenue
    (-222.0, -122.4, "z+"), (-170.0, -122.4, "z+"), (-146.0, -122.4, "z+"), (-226.0, -86.6, ""), (-166.0, -86.6, ""),
    # the High Street
    (-262.0, 121.4, "z-"), (-213.0, 121.4, "z-"), (-170.0, 121.4, "z-"), (-226.0, 86.6, ""), (-166.0, 86.6, ""),
    (-240.0, 206.0, ""), (-200.0, 206.0, ""), (-262.0, 168.0, ""), (-168.0, 158.0, ""),
    # the great stair, terrace by terrace
    (-205.0, -129.0, ""), (-187.0, -129.0, ""), (-205.0, -145.0, ""), (-187.0, -145.0, ""), (-205.0, -165.0, ""),
    (-187.0, -165.0, ""), (-205.0, -181.0, ""), (-187.0, -181.0, ""), (-214.0, -203.0, ""), (-178.0, -203.0, ""),
    # the abbey's terrace
    (-22.0, -40.0, ""), (22.0, -40.0, ""), (-22.0, 40.0, ""), (22.0, 40.0, ""), (-62.0, -20.0, ""), (-62.0, 20.0, ""),
    (62.0, -20.0, ""), (62.0, 20.0, ""), (60.0, -76.0, ""), (60.0, 76.0, ""), (118.0, -76.0, ""), (118.0, 76.0, ""),
    # the landing stage, and the far shore
    (124.0, -10.0, ""), (124.0, 10.0, ""), (252.0, -9.0, ""), (252.0, 9.0, ""), (276.0, -24.0, ""), (276.0, 24.0, ""),
    (300.0, -20.0, ""), (300.0, 20.0, ""), (362.0, -26.0, ""), (362.0, 26.0, ""),
    # the way to the tower, the way to the garden
    (292.0, -128.0, ""), (292.0, 128.0, ""), (276.0, -180.0, ""), (268.0, 176.0, ""),
    # the left luggage, and the road round to it
    (-24.0, 116.0, ""), (28.0, 118.0, ""), (-40.0, 160.0, ""), (88.0, 150.0, ""), (-24.0, -112.0, ""), (28.0, -108.0, "")]


class Near:
    """A line that answers quickly how far off it a point is: its pieces
    are filed by where they are along x, so a question only meets the few
    that could be nearest (anything over ``REACH`` away is just far)."""

    REACH = 40.0

    def __init__(self, path: Sequence[Point], ys: Sequence[float]):
        self.bins: Dict[int, List[tuple]] = {}
        for (ax, az), (bx, bz), ya, yb in zip(path, path[1:], ys, ys[1:]):
            dx, dz = bx - ax, bz - az
            row = (ax, az, dx, dz, max(1e-9, dx * dx + dz * dz), ya, yb - ya)
            for k in range(int((min(ax, bx) - self.REACH) // 16.0), int((max(ax, bx) + self.REACH) // 16.0) + 1):
                self.bins.setdefault(k, []).append(row)

    def __call__(self, x: float, z: float) -> Tuple[float, float]:
        """(distance from the line, the line's height there)."""
        best, best_y = 1e9, 0.0
        for ax, az, dx, dz, sq, ya, rise in self.bins.get(int(x // 16.0), ()):
            f = ((x - ax) * dx + (z - az) * dz) / sq
            f = 0.0 if f < 0.0 else 1.0 if f > 1.0 else f
            ex, ez = ax + dx * f - x, az + dz * f - z
            d = ex * ex + ez * ez
            if d < best:
                best, best_y = d, ya + rise * f
        return math.sqrt(best), best_y


NEAR_A, NEAR_GHOST = Near(LANE_A, YS), Near([(x, z) for x, z, _y in GHOST_A], [y for _x, _z, y in GHOST_A])


class Ground(Land):
    """The land, with room under it: a cell may be hollow -- a floor, the
    air over it, and the rock over that -- where a line tunnels through a
    crag or the crypt line runs under the abbey.  Where it falls away
    steeply it is turf on bare rock, not turf all the way down."""

    def __init__(self, area: Rect, cell: float = 4.0, step: float = 1.0):
        super().__init__(area, cell=cell, step=step)
        self.over: List[List[Optional[Tuple[float, float]]]] = [[None] * self.nx for _ in range(self.nz)]
        self.under_paint: List[List[Optional[str]]] = [[None] * self.nx for _ in range(self.nz)]

    def cells(self, area: Optional[Rect] = None):
        x0, x1, z0, z1 = area or (self.x0, self.x1, self.z0, self.z1)
        c, half = self.cell, self.cell / 2.0
        i0, i1 = max(0, math.ceil((x0 - self.x0 - half) / c - 1e-9)), min(self.nx - 1, math.floor((x1 - self.x0 - half) / c + 1e-9))
        j0, j1 = max(0, math.ceil((z0 - self.z0 - half) / c - 1e-9)), min(self.nz - 1, math.floor((z1 - self.z0 - half) / c + 1e-9))
        for j in range(j0, j1 + 1):
            for i in range(i0, i1 + 1):
                yield i, j, self.x0 + (i + 0.5) * c, self.z0 + (j + 0.5) * c

    def flatten(self, area: Rect, y: float = 0.0, blend: float = 0.0) -> None:
        x0, x1, z0, z1 = area
        for i, j, x, z in self.cells(rect(x0 - blend, x1 + blend, z0 - blend, z1 + blend)):
            d = math.hypot(max(x0 - x, 0.0, x - x1), max(z0 - z, 0.0, z - z1))
            if d <= 0.0:
                self.pin[j][i] = y
            elif d < blend and self.pin[j][i] is None:
                self.h[j][i] = y + (self.h[j][i] - y) * smooth(d / blend)

    def pin_line(self, near: Near, side: float, half: float, blend: float) -> None:
        """:meth:`pin_path`, for lane a's half of the map or lane b's."""
        for i, j, x, z in self.cells():
            d, y = near(x, side * z)
            if d <= half:
                q = math.floor((y - 0.06) * 4.0) / 4.0
                old = self.pin[j][i]
                self.pin[j][i] = q if old is None else min(old, q)
            elif d <= half + blend and self.pin[j][i] is None:
                self.h[j][i] = y + (self.h[j][i] - y) * smooth((d - half) / blend)

    def dig(self, i: int, j: int, floor: float, ceil: float, paint: str) -> None:
        if self.over[j][i] is None and not self.hole[j][i]:
            self.over[j][i] = (ceil, max(ceil + 1.0, self.top(i, j)))
        self.pin[j][i] = floor
        self.under_paint[j][i] = paint

    def surface_top(self, i: int, j: int) -> float:
        over = self.over[j][i]
        return over[1] if over else self.top(i, j)

    def height(self, x: float, z: float) -> float:
        i, j = int((x - self.x0) // self.cell), int((z - self.z0) // self.cell)
        if 0 <= i < self.nx and 0 <= j < self.nz:
            return self.surface_top(i, j)
        return 0.0

    def floor(self, x: float, z: float) -> float:
        """The lower floor, where there are two."""
        i, j = int((x - self.x0) // self.cell), int((z - self.z0) // self.cell)
        return self.top(i, j) if 0 <= i < self.nx and 0 <= j < self.nz else 0.0

    def colour(self, fn) -> None:
        for i, j, x, z in self.cells():
            self.paint[j][i] = fn(x, z, self.surface_top(i, j))

    def low(self, area: Rect) -> float:
        return min([self.surface_top(i, j) for i, j, _x, _z in self.cells(area)] or [0.0])

    def _drop(self, i: int, j: int, top: float) -> float:
        """How far the ground falls to the lowest cell beside this one."""
        low = top
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, c = i + di, j + dj
            if 0 <= a < self.nx and 0 <= c < self.nz:
                low = min(low, -20.0 if self.hole[c][a] else self.top(a, c))
        return top - low

    def build(self, b: ArenaArea, default: str, studs: bool = True, material: str = "") -> int:
        turf: List[List[Optional[tuple]]] = [[None] * self.nx for _ in range(self.nz)]
        rock: List[List[Optional[tuple]]] = [[None] * self.nx for _ in range(self.nz)]
        lids: List[List[Optional[tuple]]] = [[None] * self.nx for _ in range(self.nz)]
        under: List[List[Optional[tuple]]] = [[None] * self.nx for _ in range(self.nz)]

        def stack(upper, lower, i: int, j: int, bottom: float, top: float, paint: str, steep: bool) -> None:
            if steep and top - bottom > 2.0:
                upper[j][i] = (round(top - 1.3, 3), top, paint)
                lower[j][i] = (bottom, round(top - 1.3, 3), ROCK if int(top // 3.0) % 2 else ROCK_DARK)
            else:
                upper[j][i] = (bottom, top, ROCK_DARK if steep and bottom > 0.0 else paint)
        for j in range(self.nz):
            for i in range(self.nx):
                if self.hole[j][i]:
                    continue
                top, over = self.top(i, j), self.over[j][i]
                paint = self.under_paint[j][i] if over else self.paint[j][i]
                stack(turf, rock, i, j, 0.0, top, paint or default, self._drop(i, j, top) > 3.2)
                if over:
                    stack(lids, under, i, j, over[0], over[1], self.paint[j][i] or default, True)
        return sum(self._merge(b, layer, studs) for layer in (turf, rock, lids, under))

    def _merge(self, b: ArenaArea, keys: List[List[Optional[tuple]]], studs: bool) -> int:
        done = [[False] * self.nx for _ in range(self.nz)]
        count = 0
        for j in range(self.nz):
            for i in range(self.nx):
                key = keys[j][i]
                if done[j][i] or key is None or key[1] - key[0] <= 0.01:
                    continue
                i1, j1 = self._grow(keys, done, i, j, key)
                for jj in range(j, j1 + 1):
                    for ii in range(i, i1 + 1):
                        done[jj][ii] = True
                bottom, top, paint = key
                x0, x1 = self.x0 + i * self.cell, self.x0 + (i1 + 1) * self.cell
                z0, z1 = self.z0 + j * self.cell, self.z0 + (j1 + 1) * self.cell
                b.box([(x0 + x1) / 2.0, (top + bottom) / 2.0, (z0 + z1) / 2.0], [x1 - x0, top - bottom, z1 - z0], paint,
                      studs=studs and paint not in (ROCK, ROCK_DARK))
                count += 1
        return count

    def _grow(self, keys, done, i: int, j: int, key: tuple) -> Tuple[int, int]:
        """How far a box from cell (i, j) can go: along x first and then down
        z, or down z first and then along x, whichever covers more."""
        def same(a: int, c: int) -> bool:
            return a < self.nx and c < self.nz and not done[c][a] and keys[c][a] == key
        i1 = i
        while same(i1 + 1, j):
            i1 += 1
        j1 = j
        while j1 + 1 < self.nz and all(same(k, j1 + 1) for k in range(i, i1 + 1)):
            j1 += 1
        j2 = j
        while same(i, j2 + 1):
            j2 += 1
        i2 = i
        while i2 + 1 < self.nx and all(same(i2 + 1, k) for k in range(j, j2 + 1)):
            i2 += 1
        if (i2 - i + 1) * (j2 - j + 1) > (i1 - i + 1) * (j1 - j + 1):
            return i2, j2
        return i1, j1


def _bowl(x: float, z: float, cx: float, cz: float, rx: float, rz: float) -> float:
    """1 at the middle of an oval, 0 at its rim and beyond."""
    return smooth(1.0 - math.hypot((x - cx) / rx, (z - cz) / rz))


def _dish(x: float, z: float, cx: float, cz: float, rx: float, rz: float, flat_part: float = 0.6) -> float:
    """1 over the flat middle of an oval, easing to 0 at its rim."""
    d = math.hypot((x - cx) / rx, (z - cz) / rz)
    return smooth((1.0 - d) / (1.0 - flat_part))


def _coarse(x: float) -> float:
    """The middle of the eight-unit block ``x`` is in."""
    return math.floor(x / 8.0) * 8.0 + 4.0


def _height(x: float, z: float) -> float:
    """The lie of the land: in blocks of eight where it is gentle, of four
    where it is steep enough for that to make cliffs of it."""
    fine, coarse = _lie(x, z), _lie(_coarse(x), _coarse(z))
    return coarse if abs(fine - coarse) < 1.25 else fine


def _lie(x: float, z: float) -> float:
    az = abs(z)
    h = _profile(x) + 1.0
    # everywhere a little restless
    h += 1.3 * math.sin(x / 31.0 + z / 43.0 + 0.4) + 0.9 * math.sin(z / 19.0 - x / 57.0 + 1.3)
    # away from the lines, longer swells
    out = smooth((az - 118.0) / 40.0)
    h += out * 2.6 * math.sin(x / 47.0 + 1.1) * math.sin(z / 37.0 + x / 90.0)
    # the hollow the Wraithwood stands in
    k = _dish(x, z, WOOD[0], WOOD[1], WOOD[2], WOOD[3], 0.66)
    floor = HOLLOW_Y + 0.7 + 1.1 * math.sin(x / 15.0) * math.sin(z / 12.0 + 0.7)
    h = h * (1.0 - k) + floor * k
    # the village: a green in its dip, and the chapel's knoll above the street
    h -= 2.6 * _bowl(x, z, -220.0, 194.0, 52.0, 34.0)
    h += 18.0 * _bowl(x, z, -104.0, 212.0, 58.0, 54.0)
    # the woods behind the hill of tombs climb with it
    h += 16.0 * _bowl(x, z, -280.0, -236.0, 60.0, 56.0) + 12.0 * _bowl(x, z, -112.0, -214.0, 50.0, 60.0)
    # the mushroom glen, sunk between the abbey and the north wall
    k = _dish(x, z, GLEN[0], GLEN[1], 78.0, 70.0, 0.52)
    h = h * (1.0 - k) + (GLEN_Y + 0.9 * math.sin(x / 11.0 + z / 14.0)) * k
    # the left luggage stands in a dell of its own
    k = _dish(x, z, HEAP[0], HEAP[1], 80.0, 66.0, 0.62)
    h = h * (1.0 - k) + (HEAP_Y + 0.8 * math.sin(x / 12.0 - z / 15.0)) * k
    # the toll ridge between the termini, the signalman's hill, the garden's knoll
    h += 17.0 * _bowl(x, z, RIDGE[0], RIDGE[1], 80.0, 94.0)
    h += 20.0 * _bowl(x, z, TOWER[0], TOWER[1], 66.0, 52.0)
    h += 4.0 * _bowl(x, z, GARDEN[0], GARDEN[1], 60.0, 44.0)
    # down to the tarn's shore, all the way round it
    r = tarn(x, z)
    k = smooth((r - 1.16) / (0.62 if az < 150.0 else 0.30))
    shore = SHORE_Y + 0.8 * smooth((r - 1.0) / 0.2)
    return h * k + shore * (1.0 - k)


def _in_crag(x: float, z: float) -> Tuple[float, float]:
    """(along the tunnel, across it) from the middle of the crag a line runs
    through, north or south."""
    dx, dz = x - CRAG[0], abs(z) - CRAG[1]
    return dx * CRAG_T[0] + dz * CRAG_T[1], dx * -CRAG_T[1] + dz * CRAG_T[0]


def _crag(x: float, z: float) -> float:
    s, q = _in_crag(x, z)
    if abs(s) > CRAG_HALF:
        return 0.0
    if z < 0.0:
        # the Maw: the north crag has a head on it, over its western mouth
        top = CRAG_TOP + 1.2 * math.sin(q / 6.0 + 1.0)
        if s < -7.0 and abs(q) < 18.0:
            top = 47.0 - max(0.0, abs(q) - 11.0) * 0.6
    else:
        top = CRAG_TOP
    return top - max(0.0, abs(q) - 25.0) * 1.05


def _pad(key: str, area: Rect, y: Optional[float], blend: float, land: Land) -> float:
    if y is None:
        y = float(round(land.height((area[0] + area[1]) / 2.0, (area[2] + area[3]) / 2.0)))
    land.flatten(area, y, blend)
    PADS[key] = y
    return y


def _land() -> Ground:
    hx, hz = HALF
    land = Ground(rect(-hx, hx, -hz, hz), cell=4.0, step=1.5)
    land.add(_height)
    # the Halt: one level place from yard to yard
    land.flatten(rect(-400.0, -312.0, -196.0, 196.0), HALT_Y, 18.0)
    # the abbey's terrace over the crypt line, and its two spurs
    land.flatten(rect(-60.0, 60.0, -86.0, 86.0), TOP_Y, 14.0)
    for spur in SPURS:
        land.flatten(spur, TOP_Y, 8.0)
    # the hill of tombs, terrace on terrace
    for area, y in TERRACES:
        land.flatten(area, y, 7.0 if y > 20.0 else 4.0)
    land.flatten(BASTION, HIGH_Y)
    # where the crypt line comes out: the hollow's floor to the west portal,
    # the landing stage to the east one
    land.flatten(rect(-164.0, -112.0, -14.0, 14.0), CRYPT_Y)
    land.flatten(rect(112.0, 160.0, -18.0, 18.0), CRYPT_Y)
    for plan in PLANS:
        plan(land)
    common.plan_depots(land, DEPOTS, LANE_OF, YS, BASES)
    common.plan_coal(land, COAL, BASES)
    for side in (1.0, -1.0):
        land.pin_line(NEAR_A, side, 7.5, 12.0)
    # the crags the lines tunnel through stand right over them
    for i, j, x, z in land.cells():
        c = _crag(x, z)
        if c <= 0.0:
            continue
        d, y = NEAR_A(x, -abs(z))
        if d <= 9.6:
            land.dig(i, j, math.floor((y - 0.06) * 4.0) / 4.0, CRAG_CEIL, "#565078")
            land.over[j][i] = (CRAG_CEIL, max(CRAG_CEIL + 2.0, round(c / land.step) * land.step))
        else:
            land.pin[j][i] = None
            land.h[j][i] = max(land.h[j][i], c)
    for sz in (1.0, -1.0):
        land.pin_line(NEAR_GHOST, sz, 5.4, 7.0)
        land.flatten(rect(320.0, 396.0, sz * 150.0 - 7.0, sz * 150.0 + 7.0), END_Y)
        land.flatten(rect(324.0, 396.0, min(sz * 157.0, sz * 200.0), max(sz * 157.0, sz * 200.0)), END_Y, 8.0)
    # the crypt line under the abbey, and its stairs up
    for area in (TUNNEL, CAVERN):
        for i, j, _x, _z in list(land.cells(area)):
            land.dig(i, j, CRYPT_Y, CRYPT_TOP, "#6e6a9c")
    for s in (1.0, -1.0):
        for i, j, _x, z in list(land.cells(rect(-8.0, 8.0, min(s * SHAFT_IN, s * SHAFT_TOP), max(s * SHAFT_IN, s * SHAFT_TOP)))):
            if abs(z) < SHAFT_OPEN:
                land.dig(i, j, CRYPT_Y, CRYPT_TOP, "#6e6a9c")
            else:
                land.over[j][i] = None
                land.pin[j][i] = CRYPT_Y
                land.under_paint[j][i] = None
    # the tarn, and the viaducts' landings on its shores
    for i, j, x, z in land.cells(TARN_RECT):
        if tarn(x, z) < 1.0:
            land.hole[j][i] = True
    for z in (-104.0, 104.0):
        land.cut(rect(VIA[0], VIA[1], z - 10.0, z + 10.0))
    land.colour(_ground_colour)
    return land


def _ground_colour(x: float, z: float, h: float) -> str:
    u, v = _coarse(x), _coarse(z)
    n = math.sin(u / 23.0 + math.sin(v / 31.0) * 1.4) * math.sin(v / 21.0 + math.sin(u / 37.0) * 1.4)
    fine = math.sin(u / 13.0 + math.sin(v / 17.0) * 1.6) * math.sin(v / 12.0 + math.sin(u / 15.0) * 1.6)
    if tarn(x, z) < 1.10:
        return SHINGLE
    for fn in PAINTS:
        got = fn(x, z, h, n, fine)
        if got:
            return got
    if h < 13.0:
        base = MOSS_DEEP if fine < 0.62 else MOSS
    elif h > 33.0:
        base = MOSS_HIGH if n < 0.5 else HEATH
    else:
        base = HEATH if n > 0.66 else (MOSS_HIGH if fine > 0.8 else MOSS)
    return base


def _check(x: float, z: float, a: str, c: str) -> str:
    """Paving: two colours, eight units to a square."""
    return a if int(math.floor(x / 8.0) + math.floor(z / 8.0)) % 2 else c


# what a place adds to the shape of the land and to its colours: filled in by
# the places below, each beside what it builds
PLANS: list = []
PAINTS: list = []


def _plans(fn):
    PLANS.append(fn)
    return fn


def _paints(fn):
    PAINTS.append(fn)
    return fn


# =================================================================== build
def build(b: ArenaArea) -> None:
    rng = random.Random(0x333)
    del KEEP[:]
    for table in (BASES, RIGS, PADS):
        table.clear()
    land = _land()
    ghost = {lane: [b.at(x, y, z * SIDE_OF[lane]) for x, z, y in GHOST_A] for lane in ("a", "b")}
    b.extra.update({
        "accent": SPECTRE, "twist": "ghosttrain",
        "lanes": {"a": world_lane(b, LANE_A, YS), "b": world_lane(b, LANE_B, YS)},
        "names": {"a": "the Churchyard line", "b": "the Crooked line"},
        "ghost": {"path": ghost, "lead": 44.0,
                  "shelters": {lane: [{"d": round(d, 2), "half": SHELTER_HALF - 1.0, "name": name,
                                       "side": side * SIDE_OF[lane]}
                                      for (d, side), name in zip(SHELTERS, SHELTER_NAMES[lane])]
                               for lane in ("a", "b")},
                  "bell": b.at(BELL[0], TOP_Y + 1.2, BELL[1]), "stops": [b.at(*p) for p in LAST_STOPS],
                  "water": WATER_TOP, "tarn": [b.ox + VIA[0], b.ox + VIA[1]]},
        "drown_y": DROWN_Y, "drown_what": "the tarn",
    })
    ground(b, GROUND, soil="#2a2440", holes=[TARN_RECT])
    land.build(b, MOSS)
    for lane, path in (("a", LANE_A), ("b", LANE_B)):
        lay_piece(b, path, YS, rise=0.0 if lane == "a" else 0.006, ballast="#5a547e", sleeper="#5a3c48", rail="#a4a8c8")
    for x, z, arm in LAMPS:
        _lamp(b, x, z, land.height(x, z), 9.0, arm)
        _keep(x, x, z, z, 1.4)
    for section in SECTIONS:
        section(b, rng, land)
    for x, z, name in LANDMARKS:
        b.landmark(float(x), float(z), name)
    for shot in CAMERAS:
        b.camera(*shot)


SECTIONS: list = []


def _section(fn):
    SECTIONS.append(fn)
    return fn


# ==================================================================== tarn
def _arch(h: float, c: float = 0.8):
    """A pointed arch ``h`` either side of its middle: how high it stands
    over its springing at ``u``, and at its point."""
    radius, off = (1.0 + c) * h, c * h

    def at(u: float) -> float:
        return math.sqrt(max(0.0, radius * radius - (abs(u) + off) ** 2))
    return at, at(0.0)


PIER_W, BAY, ABUT = 5.0, 16.75, 3.0
DECK_T = 1.6


def _bay_starts(x0: float, bays: int) -> List[float]:
    return [x0 + ABUT + k * (BAY + PIER_W) for k in range(bays)]


def _viaduct(b: ArenaArea, z: float, x0: float, bays: int, ground_at=None, gone: Optional[Tuple[float, float]] = None,
             stumps: Optional[Dict[int, float]] = None, lamps: bool = True, fine: bool = True) -> None:
    """A gothic viaduct from ``x0``, ``bays`` lancet arches long: slender
    piers with a pinnacled turret either side of the deck at every one, the
    arches ringed in pale stone, a pierced parapet.  ``gone`` is the stretch
    of it that is not there any more, ``stumps`` how high the piers in it
    still stand; ``ground_at(x)`` is what a pier's foot goes down to."""
    bot = TOP_Y - DECK_T
    h = BAY / 2.0
    curve, apex = _arch(h)
    spring = bot - 0.9 - apex
    x1 = x0 + 2.0 * ABUT + bays * BAY + (bays - 1) * PIER_W
    starts = _bay_starts(x0, bays)
    foot = ground_at or (lambda _x: -4.0)

    def there(xa: float, xb: float) -> bool:
        return gone is None or xb <= gone[0] + 1e-6 or xa >= gone[1] - 1e-6

    # the deck and the string course under it, a length at a time
    cuts = [x0, x1] if gone is None else [x0, gone[0], gone[1], x1]
    for xa, xb in zip(cuts[::2], cuts[1::2]):
        n = max(1, int(round((xb - xa) / 15.0)))
        for k in range(n):
            a, c = xa + (xb - xa) * k / n, xa + (xb - xa) * (k + 1) / n
            _wrap(b.box([(a + c) / 2.0, TOP_Y - DECK_T / 2.0, z], [c - a, DECK_T, 14.4], STONE_DARK, decal="gt_ashlar"))
        b.box([(xa + xb) / 2.0, bot - 0.25, z], [xb - xa - 0.3, 0.5, 15.0], STONE_PALE)
        for side in (-1.0, 1.0):
            pz = z + side * 6.75
            n = max(1, int(round((xb - xa) / 9.0)))
            for k in range(n):
                a, c = xa + (xb - xa) * k / n, xa + (xb - xa) * (k + 1) / n
                _wrap(b.box([(a + c) / 2.0, TOP_Y + 0.85, pz], [c - a, 1.7, 0.8], STONE, decal="gt_quatrefoil"))
            b.box([(xa + xb) / 2.0, TOP_Y + 1.85, pz], [xb - xa + 0.1, 0.3, 1.2], STONE_PALE)
    # the ends, built into the banks
    for a, c in ((x0, x0 + ABUT), (x1 - ABUT, x1)):
        if there(a, c):
            lo = min(foot(a), foot(c)) - 1.0
            b.box([(a + c) / 2.0, (lo + bot) / 2.0, z], [c - a, bot - lo, 11.6], STONE)
    for k, left in enumerate(starts):
        cx = left + h
        # the pier after this bay, its plinth, and its turrets
        if k < bays - 1:
            px = left + BAY + PIER_W / 2.0
            whole = there(px - PIER_W / 2.0, px + PIER_W / 2.0)
            top = bot if whole else (stumps or {}).get(k, 0.0)
            lo = foot(px) - 1.0
            if top > lo:
                _ashlar(b, px - PIER_W / 2.0, px + PIER_W / 2.0, lo, top, z - 5.4, z + 5.4, STONE, tile=11.0)
                base = max(lo + 1.0, WATER_TOP)
                b.box([px, (lo + base + 1.2) / 2.0, z], [PIER_W + 1.4, base + 1.2 - lo, 12.2], STONE_DARK)
            if whole:
                for side in (-1.0, 1.0):
                    tz = z + side * 8.5
                    _ashlar(b, px - 2.0, px + 2.0, lo, TOP_Y + 6.0, tz - 2.0, tz + 2.0, STONE, tile=12.0)
                    b.box([px, TOP_Y + 6.3, tz], [4.8, 0.6, 4.8], STONE_PALE)
                    for t in range(3):
                        s = 3.7 - t * 1.1
                        b.box([px, TOP_Y + 6.6 + 0.6 + t * 1.2, tz], [s, 1.2, s], SLATE if t % 2 == 0 else SLATE_DARK)
                    b.box([px, TOP_Y + 10.7, tz], [0.5, 1.4, 0.5], IRON, material="metal")
                    if not fine:
                        continue
                    # a niche with a light in it, looking onto the line
                    b.box([px, TOP_Y + 3.2, tz - side * 2.04], [1.9, 3.0, 0.1], INK, collide=False)
                    if lamps:
                        _lantern(b, px, TOP_Y + 3.3, tz - side * 2.7, size=0.62)
                        b.box([px, TOP_Y + 2.2, tz - side * 2.5], [1.2, 0.4, 1.0], STONE_PALE, collide=False)
            elif top > lo:
                # broken off: the courses it lost, step by step
                for q, (dx, dz, hh) in enumerate(((-1.4, -3.0, 1.8), (1.0, 2.4, 2.6), (-0.6, 3.6, 1.0))):
                    b.box([px + dx, top + hh / 2.0, z + dz], [2.0, hh, 2.6], STONE if q % 2 else STONE_DARK)
        # the arch, a column at a time, and the ring of stones round it
        cols = 12 if fine else 8
        cw = BAY / cols
        for i in range(cols):
            xa = left + i * cw
            ua, ub = xa - cx, xa + cw - cx
            if not there(xa, xa + cw):
                # the broken ends hang on a little way out from their piers
                keep = gone and ((xa < gone[0] + 5.0 and xa + cw <= gone[0] + 5.0) or (xa > gone[1] - 5.0))
                if not keep:
                    continue
            near = 0.0 if ua < 0.0 < ub else min(abs(ua), abs(ub))
            bottom = spring + curve(near)
            up = bot if there(xa, xa + cw) else bot - 2.0 - 1.3 * (i % 3)
            if up - bottom > 0.05:
                b.box([xa + cw / 2.0, (bottom + up) / 2.0, z], [cw, up - bottom, 10.0], STONE if i % 2 else _mix(STONE, STONE_DARK, 0.25))
        radius = 1.8 * h
        for s in (-1.0, 1.0):
            a0, a1 = 0.0, math.acos(0.8 / 1.8)
            n = 8 if fine else 5
            for i in range(n):
                th = a0 + (a1 - a0) * (i + 0.5) / n
                ux = s * (radius * math.cos(th) - 0.8 * h)
                if not there(cx + ux - 0.9, cx + ux + 0.9):
                    continue
                rr = radius + 0.35
                ux, vy = s * (rr * math.cos(th) - 0.8 * h), rr * math.sin(th)
                b.box([cx + ux, spring + vy, z], [0.8, radius * (a1 - a0) / n + 0.06, 10.5], STONE_PALE, collide=False,
                      r=[0.0, 0.0, s * th])


def _mirrored(b: ArenaArea, parts: Sequence[Dict], tint: float = 0.42, least: float = 0.0) -> None:
    """Build ``parts`` again upside down under the water, darker and bluer,
    the way it shows them."""
    for part in parts:
        y = part["p"][1]
        if y + part["s"][1] / 2.0 <= WATER_TOP or part["s"][1] < least and "r" not in part and part.get("m") != "neon":
            continue
        twin = {k: v for k, v in part.items() if k not in ("col", "st")}
        h = part["s"][1]
        lo, hi = y - h / 2.0, y + h / 2.0
        if lo < WATER_TOP and "r" not in part:
            lo = WATER_TOP
            twin["s"] = [round(part["s"][0] - 0.14, 3), round(hi - lo, 3), round(part["s"][2] - 0.14, 3)]
        mid = (lo + hi) / 2.0 if "r" not in part else y
        twin["p"] = [part["p"][0], round(2.0 * WATER_TOP - mid - 0.9, 3), part["p"][2]]
        if "r" in part:
            rx, ry, rz = part["r"]
            twin["r"] = [round(-rx, 4), ry, round(-rz, 4)]
        if part.get("m") != "neon":
            twin["c"] = _mix(part["c"], "#16276a", tint)
        twin.pop("dw", None) if part.get("dec", "").startswith("t~") else None
        b.parts.append(twin)


@_section
def _tarn(b: ArenaArea, rng: random.Random, land: Ground) -> None:
    """The mirror tarn: black water with the night sky upside down in it,
    the two viaducts and what is left of the third, the island in the
    middle -- and the reflection, where the third is whole."""
    x0, x1, z0, z1 = TARN_RECT
    cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    slab(b, TARN_RECT, DEEP_Y, 2.0, "#050818")
    bands = ((-0.6, -14.0, "#20397c"), (-14.0, -34.0, "#13265c"), (-34.0, DEEP_Y - 2.0, "#0a1438"))
    for hi, lo, colour in bands:
        for px, pz, sx, sz in ((x0 - 0.9, cz, 2.0, z1 - z0 + 3.9), (x1 + 0.9, cz, 2.0, z1 - z0 + 3.9),
                               (cx, z0 - 0.9, x1 - x0, 2.0), (cx, z1 + 0.9, x1 - x0, 2.0)):
            b.box([px, (hi + lo) / 2.0, pz], [sx, hi - lo, sz], colour)
    stars = random.Random(33)
    for _ in range(70):
        s = stars.uniform(0.3, 0.8)
        b.box([stars.uniform(x0 + 4.0, x1 - 4.0), DEEP_Y + 0.2, stars.uniform(z0 + 6.0, z1 - 6.0)], [s, 0.4, s],
              stars.choice(("#ffffff", "#cfe0ff", "#fff0c8")), material="neon", collide=False)
    b.box([cx, WATER_TOP - 0.3, cz], [x1 - x0, 0.6, z1 - z0], WATER, collide=False, material="glass", alpha=0.50)
    shore = lambda x: land.height(x, 0.0) if not (VIA[0] < x < VIA[1]) else -4.0
    for z in (-104.0, 104.0):
        _viaduct(b, z, VIA[0], 4)
        with b.detached() as parts:
            _viaduct(b, z, VIA[0], 4, fine=False)
        _mirrored(b, parts)
    # the middle one, broken a hundred years...
    _viaduct(b, 0.0, BROKEN[0], 7, ground_at=lambda x: shore(x) if x < 148.0 or x > 233.0 else -4.0,
             gone=(163.0, 217.0), stumps={2: 16.0, 3: 20.5})
    for x, side in ((163.0, 1.0), (217.0, -1.0)):
        # the torn end of each deck, and the rails bent down over it
        for k, (w, dz) in enumerate(((3.4, -4.2), (2.0, -0.6), (4.4, 3.4))):
            b.box([x + side * w / 2.0, TOP_Y - DECK_T / 2.0 - 0.01 * k, dz], [w, DECK_T - 0.1, 3.2], STONE_DARK)
        for dz in (-1.6, 1.6):
            p = (x - side * 8.0, TOP_Y + 0.4, dz)
            q = (x + side * 3.0, TOP_Y + 0.35, dz * 1.1)
            _rod(b, p, q, 0.36, "#8a7f98", material="metal")
            _rod(b, q, (q[0] + side * 4.0, TOP_Y - 2.6, dz * 1.5), 0.36, "#8a7f98", material="metal")
        b.box([x - side * 6.0, TOP_Y + 1.2, 0.0], [0.6, 2.4, 9.0], TIMBER)
        _sign(b, x - side * 6.3 if side > 0 else x - side * 5.7 - 0.6, TOP_Y + 3.4, 0.0, 9.0, 2.0,
              "MIND THE GAP", "x-" if side > 0 else "x+", CREAM, CRIMSON)
        b.mark("perch", x - side * 11.0, TOP_Y, 0.0)
    # ... and whole, where the water remembers it
    with b.detached() as parts:
        _viaduct(b, 0.0, BROKEN[0], 7, lamps=False, fine=False)
        for dz in (-1.6, 1.6):
            b.box([(BROKEN[0] + BROKEN[1]) / 2.0, TOP_Y + 0.4, dz], [BROKEN[1] - BROKEN[0], 0.14, 0.36], "#a4a8c8")
    _mirrored(b, [p for p in parts if x0 < p["p"][0] - b.ox < x1])
    _islet(b, land)
    _wreck(b)
    _keep(VIA[0] - 4.0, VIA[1] + 4.0, -114.0, -94.0)
    _keep(VIA[0] - 4.0, VIA[1] + 4.0, 94.0, 114.0)
    _keep(112.0, 270.0, -16.0, 16.0)


WALKS = (rect(143.0, 183.0, 8.0, 15.0), rect(205.0, 241.0, -15.0, -8.0))


def _islet(b: ArenaArea, land: Ground) -> None:
    """The island in the middle, and the boards out to it from either
    shore: the low way over the tarn.  Somebody is waiting there for a
    train.  They have been told."""
    for (x0, x1, z0, z1, top, colour) in ((182.0, 206.0, -16.0, 16.0, 10.0, MOSS), (178.0, 182.0, -9.0, 11.0, 9.0, SHINGLE),
                                          (206.0, 210.0, -6.0, 12.0, 9.0, SHINGLE), (186.0, 202.0, 16.0, 20.0, 9.0, SHINGLE),
                                          (188.0, 204.0, -20.0, -16.0, 9.0, SHINGLE)):
        b.box([(x0 + x1) / 2.0, top - 0.5, (z0 + z1) / 2.0], [x1 - x0, 1.0, z1 - z0], colour, studs=True)
        b.box([(x0 + x1) / 2.0, (top - 1.0 - 9.0) / 2.0, (z0 + z1) / 2.0], [x1 - x0, top - 1.0 + 9.0, z1 - z0], ROCK_DARK)
    for k, (x0, x1, z0, z1) in enumerate(WALKS):
        n = int(round((x1 - x0) / 1.85))
        for i in range(n):
            xa = x0 + (x1 - x0) * i / n
            xb = x0 + (x1 - x0) * (i + 1) / n
            b.box([(xa + xb) / 2.0, 9.55, (z0 + z1) / 2.0], [xb - xa, 0.5, z1 - z0 - 0.3 * ((i * 7 + k) % 3)],
                  (PLANK, _mix(PLANK, TIMBER, 0.35), _mix(PLANK, "#ffffff", 0.12))[(i * 5 + k) % 3])
        for x in (x0 + 5.0, (x0 + x1) / 2.0, x1 - 5.0):
            for z in (z0 + 0.4, z1 - 0.4):
                b.box([x, 4.0, z], [0.9, 16.0, 0.9], TIMBER_DARK)
                b.box([x, 12.2, z], [1.2, 0.5, 1.2], TIMBER)
        for z in (z0 + 0.4, z1 - 0.4):
            for xa, xb in ((x0 + 5.0, (x0 + x1) / 2.0), ((x0 + x1) / 2.0, x1 - 5.0)):
                mid = (xa + xb) / 2.0
                _rod(b, (xa, 11.8, z), (mid, 10.9, z), 0.2, "#c8b48a")
                _rod(b, (mid, 10.9, z), (xb, 11.8, z), 0.2, "#c8b48a")
        _lamp(b, x0 + 1.2 if k else x1 - 1.2, z0 + 0.9 if k else z1 - 0.9, 9.8, 6.0)
    # the request stop
    b.box([190.0, 10.5, 9.0], [9.0, 1.0, 5.0], PLANK, studs=True)
    b.box([188.0, 14.2, 11.0], [0.6, 7.4, 0.6], IRON, material="metal")
    _sign(b, 188.0, 16.8, 10.7, 7.0, 2.4, "REQUEST STOP", "z-", CREAM, MIDNIGHT, IRON)
    _bench(b, 191.4, 11.0, 10.4, "z-")
    b.landmark(194.0, 0.0, "the request stop")


def _bench(b: ArenaArea, x: float, y: float, z: float, facing: str, w: float = 5.0, colour: str = TIMBER) -> None:
    f = Front(b, x, y, z, facing)
    f.box((0.0, 1.05, 0.0), (w, 0.3, 1.5), colour)
    f.box((0.0, 2.3, -0.75), (w, 1.4, 0.25), colour)
    for s in (-1.0, 1.0):
        f.box((s * (w / 2.0 - 0.5), 0.45, 0.0), (0.4, 0.9, 1.3), IRON, material="metal")
        f.box((s * (w / 2.0 - 0.5), 1.9, 0.35), (0.3, 1.4, 0.3), IRON, material="metal", collide=False)


def _wreck(b: ArenaArea) -> None:
    """The first 3:33, where it has been since: the engine on its side, two
    coaches, every window still lit."""
    for x, y, z, rx, ry, rz, kind in ((206.0, -4.0, -46.0, 0.10, 0.5, 0.42, "engine"), (188.0, -2.0, -66.0, 0.22, -0.35, -0.24, "coach"),
                                      (176.0, -5.0, 48.0, -0.16, 0.9, 0.3, "coach")):
        t = Turned(b, (x, y, z), rx, ry, rz)
        if kind == "coach":
            t.box((0.0, 0.0, 0.0), (6.4, 7.0, 24.0), "#2c5a5c", decal="gt_planks", wrap=True)
            t.box((0.0, 3.9, 0.0), (6.9, 0.8, 24.6), "#1c3a44")
            for s in (-1.0, 1.0):
                for k in range(6):
                    t.box((s * 3.24, 1.0, -9.5 + k * 3.8), (0.12, 2.4, 2.4), SPECTRE, material="neon")
            for k in (-1.0, 1.0):
                t.box((0.0, -4.0, k * 7.0), (5.4, 1.6, 5.0), "#142830")
        else:
            t.part("cyl", (0.0, 1.0, 2.0), (6.0, 15.0, 6.0), "#1c3c48", rx=math.pi / 2.0, material="metal")
            t.box((0.0, 1.4, -8.4), (7.0, 8.4, 6.0), "#1a3440")
            t.part("cyl", (0.0, 5.0, 7.0), (1.8, 4.4, 1.8), "#142830")
            t.part("cyl", (0.0, 1.0, 9.6), (4.4, 0.3, 4.4), SPECTRE, rx=math.pi / 2.0, material="neon")
            for s in (-1.0, 1.0):
                t.box((s * 3.54, 2.6, -8.4), (0.12, 2.6, 2.6), SPECTRE, material="neon")
                for k in range(3):
                    t.part("cyl", (s * 3.2, -2.4, -3.0 + k * 5.0), (4.6, 0.7, 4.6), "#142830", rz=math.pi / 2.0)
        _rig("wreck", (x, y + 6.0, z))


# ================================================================ the line
@_paints
def _paint_line(x: float, z: float, h: float, n: float, fine: float) -> Optional[str]:
    """Under every lych-gate the ground is pale and faintly green: whatever
    stands on it is safe."""
    if abs(z) > 128.0 or x < -230.0 or x > 300.0:
        return None
    az = -abs(z)
    for (d, _side) in SHELTERS:
        cx, cz, yaw = rails.at(LANE_A, d)
        dx, dz = x - cx, az - cz
        along, across = dx * math.sin(yaw) + dz * math.cos(yaw), dx * math.cos(yaw) - dz * math.sin(yaw)
        if abs(along) < SHELTER_HALF + 1.0 and abs(across) < 8.0:
            return "#a4e4d2"
    return None


@_section
def _lych_gates(b: ArenaArea, rng: random.Random, land: Ground) -> None:
    """The passing places: the ghost line's old rails swinging aside, and
    over the line itself a lych-gate -- the roofed gate of a churchyard,
    long enough for a cart and its crew to stand under till it has gone by."""
    for lane, path in (("a", LANE_A), ("b", LANE_B)):
        s = SIDE_OF[lane]
        for (d, _side), name in zip(SHELTERS, SHELTER_NAMES[lane]):
            pts, ys = [], []
            q = d - SHELTER_HALF - LOOP_EASE + 1.0
            while q <= d + SHELTER_HALF + LOOP_EASE - 1.0:
                x, z, _yaw = rails.beside(LANE_A, q, ghost_offset(q))
                pts.append((x, z * s))
                ys.append(height_at(LANE_A, YS, q))
                q += 5.2
            lay_piece(b, pts, ys, rise=-0.03, ballast="#4c5a72", sleeper="#4a4458", rail="#8fd8c0", sleeper_every=5.2)
            _lych(b, land, path, d, name)


def _lych(b: ArenaArea, land: Ground, path, d: float, name: str) -> None:
    x, z, yaw = rails.at(path, d)
    y = height_at(path, YS, d)
    t = Turned(b, (x, y, z), 0.0, yaw, 0.0)
    top = 15.6
    for w in (-12.6, -4.2, 4.2, 12.6):
        for u in (-7.9, 7.9):
            px, _py, pz = t.at(u, 0.0, w)
            lo = min(land.height(px + dx, pz + dz) for dx in (-0.8, 0.8) for dz in (-0.8, 0.8)) - 0.4
            b.box([px, (lo + y + top) / 2.0, pz], [1.4, y + top - lo, 1.4], TIMBER_DARK)
            b.box([px, lo + 1.5, pz], [2.0, 2.6, 2.0], STONE)
            s = 1.0 if u > 0 else -1.0
            t.box((u - s * 1.9, top - 2.0, w), (0.7, 5.2, 0.7), TIMBER, rz=-s * 0.75)
        t.box((0.0, top, w), (17.6, 1.1, 1.1), TIMBER_DARK)
        if abs(w) > 5.0:
            for u in (-5.2, 5.2):
                px, py, pz = t.at(u, top - 0.4, w)
                _hung(px, py, pz, 1.4, 0)
    for u in (-7.9, 7.9):
        t.box((u, top + 0.9, 0.0), (1.2, 0.9, 28.6), TIMBER)
    _roof(t, 17.0, 27.6, top + 1.2, 10.5, SLATE, along="w", over=2.0)
    for s in (-1.0, 1.0):
        g = t.child(0.0, 0.0, s * 14.0, 0.0, 0.0 if s > 0 else math.pi, 0.0)
        # the gable: plaster between the barge boards, the name, a brass star
        for k in range(5):
            g.box((0.0, top + 2.1 + k * 1.75, 1.86), (16.6 - k * 3.5, 1.75, 0.2), PLASTER[1])
        for u in (-1.0, 1.0):
            g.box((u * 3.4, top + 5.0, 2.0), (0.7, 7.0, 0.2), TIMBER, rz=u * 0.52)
        g.box((0.0, top + 2.5, 2.1), (15.2, 2.9, 0.3), TIMBER_DARK)
        g.box((0.0, top + 2.5, 2.24), (14.4, 2.3, 0.3), CREAM, decal=sign_decal(name.upper(), CREAM, INK, 14.4 / 2.3))
        g.box((0.0, top + 7.0, 2.04), (2.2, 2.2, 0.3), BRASS, rz=0.785)
        g.box((0.0, top + 7.0, 2.12), (2.0, 2.0, 0.3), BRASS)
        # where the shelter starts, across the rails
        g.box((0.0, 0.42, -1.0), (12.4, 0.26, 0.8), SPECTRE, material="neon", rz=0.0021)
        for u in (-7.4, 7.4):
            g.box((u, 0.7, 1.2), (0.7, 2.6, 0.7), SPECTRE, material="neon", rz=0.0021)
    t.box((0.0, 0.52, 0.0), (9.0, 0.03, 9.0), "#ffffff", decal="gt_spell", wrap=True, alpha=-1.0, material="neon", rz=0.0021)
    for k in range(3):
        px, _py, pz = t.at(0.0, 0.0, (k - 1) * 9.0)
        _keep(px - 9.0, px + 9.0, pz - 9.0, pz + 9.0)


# ------------------------------------------------------------ the two yards
def _canopy(b: ArenaArea, x0: float, x1: float, z0: float, z1: float, y: float, h: float, posts: Sequence[Point],
            roof: str = SLATE, glass: bool = True) -> None:
    """An iron platform canopy: columns with brackets like bats' wings, a
    roof of slate and dirty glass, a valance of pointed boards."""
    top = y + h
    for x, z in posts:
        b.box([x, y + 0.6, z], [1.5, 1.2, 1.5], IRON, material="metal")
        b.box([x, (y + top) / 2.0, z], [0.7, h, 0.7], IRON, material="metal")
        for s in (-1.0, 1.0):
            b.box([x + s * 1.4, top - 1.3, z], [0.34, 3.6, 0.34], IRON, r=[0.0, 0.0, -s * 0.86], collide=False, material="metal")
            b.box([x, top - 1.3, z + s * 1.4], [0.34, 3.6, 0.34], IRON, r=[s * 0.86, 0.0, 0.0], collide=False, material="metal")
    mid = (z0 + z1) / 2.0
    slab(b, rect(x0, x1, z0, z1), top + 0.5, 0.5, roof)
    if glass:
        n = max(2, int((x1 - x0) / 9.0))
        for k in range(n):
            gx = x0 + (x1 - x0) * (k + 0.5) / n
            b.box([gx, top + 0.62, mid], [5.6, 0.24, z1 - z0 - 3.0], "#7ab8d8", material="glass", alpha=0.55, collide=False)
    n = max(1, int(round((x1 - x0) / 9.0)))
    for z in (z0, z1):
        for k in range(n):
            _sticker(b, [x0 + (x1 - x0) * (k + 0.5) / n, top - 0.35, z], [(x1 - x0) / n, 1.7, 0.12], "gt_valance")
    n = max(1, int(round((z1 - z0) / 9.0)))
    for x in (x0, x1):
        for k in range(n):
            _sticker(b, [x, top - 0.35, z0 + (z1 - z0) * (k + 0.5) / n], [(z1 - z0) / n, 1.7, 0.12], "gt_valance", math.pi / 2.0)


def _dial(b: ArenaArea, x: float, y: float, z: float, r: float, facing: str, kind: int = 0) -> None:
    """A clock's face on whatever is behind it; the hands are the client's."""
    ox, oz = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}[facing]
    _sticker(b, [x + ox * 0.13, y, z + oz * 0.13], [r * 2.0, r * 2.0, 0.26], "gt_dial", TURN[facing], both=False)
    _rig("clocks", (x + ox * 0.36, y, z + oz * 0.36, r, TURN[facing], kind))


@_section
def _yards(b: ArenaArea, rng: random.Random, land: Ground) -> None:
    """Where the companies start: Platform 3 1/2 and Platform 13, each under
    its iron canopy in front of its own booking office."""
    for lane, s, name, colour, brick in (("a", -1.0, "PLATFORM 3 1/2", CRIMSON, BRICK), ("b", 1.0, "PLATFORM 13", MIDNIGHT, "#6a6aa8")):
        def z(v: float) -> float:
            return s * v
        out, back = ("z-", "z+") if s > 0 else ("z+", "z-")
        y = HALT_Y
        top = y + 1.4
        x0, x1 = -386.0, -324.0
        # the platform, its edge stones, the white line
        lo, hi = sorted((z(157.2), z(172.0)))
        slab(b, rect(x0, x1, lo, hi), top, 1.7, FLAG_DARK, studs=True)
        a, c = sorted((z(157.0), z(158.4)))
        slab(b, rect(x0 + 0.08, x1 - 0.08, a, c), top + 0.05, 1.7, STONE_PALE)
        b.box([(x0 + x1) / 2.0, top + 0.03, z(159.6)], [x1 - x0 - 2.0, 0.06, 0.5], "#ffffff", collide=False)
        _steps(b, "x", x1 + 2.6, x1, min(z(160.0), z(169.0)), max(z(160.0), z(169.0)), y, top, STONE, y - 0.3)
        posts = [(px, z(pz)) for px in (-380.0, -366.6, -350.0, -333.4) for pz in (160.6, 169.8)]
        za, zc = sorted((z(155.6), z(172.0)))
        _canopy(b, x0 + 2.0, x1 - 3.0, za, zc, top, 11.2, posts)
        # the booking office behind: a long low range of brick, its windows lit
        oa, oc = sorted((z(172.0), z(186.0)))
        _ashlar(b, x0, x1 - 4.0, y, y + 12.6, oa, oc, brick, tile=12.0, decal="gt_brick")
        b.box([(x0 + x1 - 4.0) / 2.0, y + 13.0, z(179.0)], [x1 - 4.0 - x0 + 1.4, 0.8, 15.4], STONE_PALE)
        t = Turned(b, ((x0 + x1 - 4.0) / 2.0, y + 13.4, z(179.0)))
        _roof(t, x1 - 4.0 - x0, 14.0, 0.0, 8.0, SLATE, along="u", over=1.0)
        _roof_core(b, rect(x0, x1 - 4.0, oa, oc), y + 13.4, 8.0, SLATE_DARK)
        for cx in (-380.0, -356.0, -334.0):
            b.box([cx, y + 19.0, z(179.0)], [2.6, 11.0, 2.6], brick)
            b.box([cx, y + 24.9, z(179.0)], [3.4, 0.8, 3.4], STONE_PALE)
            _rig("smoke", (cx, y + 25.4, z(179.0), 0))
        for k in range(9):
            cx = -382.0 + k * 6.1
            if k in (2, 6):
                _panel(b, cx, top + 4.3, z(172.0), 4.4, 8.4, "gt_door", out, TIMBER, collide=True)
                b.box([cx, top + 8.9, z(171.8)], [5.6, 0.7, 0.8], STONE_PALE)
            else:
                b.box([cx, top + 5.2, z(171.95)], [4.6, 5.8, 0.2], STONE_PALE, collide=False)
                _panel(b, cx, top + 5.2, z(171.86), 3.8, 5.0, "gt_win%d" % (1 + (k * 3 + (s > 0)) % 5), out, GLASS_WARM, material="neon")
        for k, cx in enumerate((-375.9, -351.5)):
            _panel(b, cx + 3.05 * 1.5, top + 4.4, z(171.98), 2.5, 3.6, "gt_ad%d" % (1 + (k * 2 + (s > 0)) % 6), out, CREAM, 0.12)
        # the name, hung under the canopy, and the big board at the end
        mid = -354.0
        for px in (mid - 7.0, mid + 7.0):
            b.box([px, top + 10.2, z(163.0)], [0.24, 2.0, 0.24], IRON, material="metal", collide=False)
        b.box([mid, top + 8.1, z(163.0)], [17.0, 2.4, 0.5], CREAM, decal=sign_decal(name, CREAM, INK, 7.1))
        b.box([mid, top + 8.1, z(163.0) + 0.27], [17.0, 2.4, 0.04], CREAM, collide=False, r=[0.0, 0.0, 0.0],
              decal=sign_decal(name, CREAM, INK, 7.1))
        b.box([mid, top + 8.1, z(163.0) - 0.27], [17.0, 2.4, 0.04], CREAM, collide=False, r=[0.0, math.pi, 0.0],
              decal=sign_decal(name, CREAM, INK, 7.1))
        for k in (-1.0, 1.0):
            b.box([-328.4, top + 2.4, z(165.0) + k * 4.4], [0.7, 4.8, 0.7], TIMBER_DARK)
        b.box([-328.4, top + 5.6, z(165.0)], [0.6, 2.6, 10.4], CREAM, r=[0.0, 0.0, 0.0])
        for f, dx in (("x+", 0.3), ("x-", -0.3)):
            _panel(b, -328.4 + dx, top + 5.6, z(165.0), 10.0, 2.2, sign_decal("WRAITHWOOD HALT", CREAM, INK, 4.5), f, CREAM, 0.08)
        # the platform clock, two faces, on a bracket
        b.box([-340.0, top + 8.6, z(163.4)], [3.6, 3.6, 0.9], IRON, material="metal")
        b.box([-340.0, top + 10.7, z(163.4)], [0.3, 1.0, 0.3], IRON, material="metal", collide=False)
        _dial(b, -340.0, top + 8.6, z(163.4) + 0.45, 1.6, "z+")
        _dial(b, -340.0, top + 8.6, z(163.4) - 0.45, 1.6, "z-")
        for px in (-372.6, -344.6):
            _bench(b, px, top, z(170.6), out, 6.0)
        # trunks on a trolley: labelled, unclaimed
        f = Front(b, -357.0, top, z(170.2), out)
        f.box((0.0, 0.9, 0.0), (6.6, 0.4, 3.2), TIMBER)
        for u in (-2.2, 2.2):
            f.cyl((u, 0.5, 1.7), (1.0, 0.3, 1.0), IRON, rx=math.pi / 2.0)
            f.cyl((u, 0.5, -1.7), (1.0, 0.3, 1.0), IRON, rx=math.pi / 2.0)
        _case(f.lean(-1.4, 1.1, 0.0), 3.2, 2.0, 2.4, CRIMSON, "gt_label1")
        _case(f.lean(1.8, 1.1, 0.1), 2.6, 2.8, 1.6, "#3a8a9a", "gt_label2")
        for k in range(6):
            sx = -380.6 + k * 9.3
            for w in (-1.4, 1.4):
                b.team_spawn(lane, sx, top + 0.31, z(165.2) + w, math.pi / 2.0, 0)
        rails.buffer_stop(b, -377.5, z(150.0), math.pi / 2.0, colour, base=y)
        b.mark("start", -366.0, y + 0.5, z(150.0), lane=lane)
        _keep(-390.0, -316.0, z(138.0), z(200.0))
        _portal(b, -400.0, y, z(150.0), "x+")
        _gantry(b, land, -314.0, z(150.0), y, colour)


def _case(t: Turned, w: float, h: float, d: float, colour: str, label: str = "", solid: bool = True) -> None:
    """A suitcase, standing on its long side in ``t``'s frame: hide, two
    straps, brass corners, a handle, a label.  (Square in the world, it is
    solid; leaning on something, it is not.)"""
    square = all(abs(abs(v) - round(abs(v))) < 1e-4 for v in t.r)
    kw = {"collide": solid and square}
    t.box((0.0, h / 2.0, 0.0), (w, h, d), colour, decal="gt_hide", wrap=True, **kw)
    s = max(w, h) * 0.045
    for u in (-0.28, 0.28):
        t.box((u * w, h / 2.0, 0.0), (w * 0.07, h + 2.0 * s, d + 2.0 * s), _mix(colour, INK, 0.55), collide=False)
        t.box((u * w, h * 0.72, d / 2.0 + s * 1.2), (w * 0.09, h * 0.07, s), BRASS, material="metal", collide=False)
    t.box((0.0, h + s * 1.6, 0.0), (w * 0.26, s * 1.4, d * 0.16), _mix(colour, INK, 0.6), collide=False)
    for e in (-1.0, 1.0):
        t.box((e * w * 0.12, h + s * 0.8, 0.0), (s, s * 1.6, d * 0.16), _mix(colour, INK, 0.6), collide=False)
        for v in (0.06, 0.94):
            t.box((e * (w / 2.0 - w * 0.045), h * v, 0.0), (w * 0.10, h * 0.13, d + s * 0.7), BRASS, material="metal", collide=False)
    if label:
        k = min(w, h) * 0.62
        t.box((0.0, h * 0.46, d / 2.0), (k * 1.1, k, 0.16), "#ffffff", decal=label, alpha=-1.0, collide=False)


def _portal(b: ArenaArea, x: float, y: float, z: float, facing: str) -> None:
    """The end of the ghost line: a tunnel mouth in the rock, bricked up
    since 1926, light leaking between the bricks."""
    f = Front(b, x, y, z, facing)
    half, spring = 7.0, 8.0
    curve, apex = _arch(half, 0.5)
    f.box((0.0, 9.0, 0.3), (15.4, 18.4, 0.6), "#7a3f50", decal="gt_brick", wrap=True)
    _s = f.box((0.0, 9.0, 0.66), (15.0, 18.0, 0.06), "#ffffff", decal="gt_cracks", alpha=-1.0, material="neon", collide=False)
    for s in (-1.0, 1.0):
        f.box((s * 8.4, 4.6, 0.9), (2.8, 9.2, 1.8), STONE)
        f.box((s * 8.4, 9.5, 0.95), (3.4, 0.7, 2.1), STONE_PALE)
        f.box((s * 10.6, 10.0, 0.7), (2.0, 20.0, 1.4), STONE_DARK)
        f.box((s * 10.6, 20.8, 0.7), (2.8, 1.6, 2.0), STONE_PALE)
        n = 7
        for i in range(n):
            th = math.acos(0.5 / 1.5) * (i + 0.5) / n
            rr = 1.5 * half + 0.7
            f.box((s * (rr * math.cos(th) - 0.5 * half), spring + rr * math.sin(th), 0.9), (1.9, 1.75, 1.9), STONE_PALE if i % 2 else STONE,
                  rz=s * th, collide=False)
    f.box((0.0, 20.9, 0.55), (23.0, 2.0, 1.1), STONE_DARK)
    _x, _y, _z = f.at(0.0, 20.9, 1.1)
    _sign(b, _x, _y, _z, 13.0, 1.6, "TO YONDER -- DISUSED", facing, STONE_DARK, STONE_PALE, t=0.2)
    _keep(x - 6.0, x + 6.0, z - 12.0, z + 12.0)


def _gantry(b: ArenaArea, land: Ground, x: float, z: float, y: float, colour: str) -> None:
    """A signal gantry over the line: a lattice beam on two legs, its arms
    and lamps (the client's) dropping when the bells toll."""
    for s in (-1.0, 1.0):
        for dx in (-0.8, 0.8):
            b.box([x + dx, y + 8.6, z + s * 7.6], [0.5, 17.2, 0.5], IRON, material="metal")
        for k in range(5):
            b.box([x, y + 2.0 + k * 3.2, z + s * 7.6], [2.1, 0.3, 0.3], IRON, material="metal", collide=False)
            b.box([x, y + 3.6 + k * 3.2, z + s * 7.6], [0.24, 3.4, 0.24], IRON, material="metal", collide=False, r=[0.0, 0.0, 0.5])
    b.box([x, y + 17.4, z], [2.2, 0.4, 17.0], IRON, material="metal")
    b.box([x, y + 15.6, z], [1.6, 0.3, 15.4], IRON, material="metal", collide=False)
    for k in range(6):
        b.box([x, y + 16.4, z - 6.4 + k * 2.56], [0.24, 2.6, 0.24], IRON, material="metal", collide=False, r=[0.7 if k % 2 else -0.7, 0.0, 0.0])
    for s in (-1.0, 1.0):
        b.box([x, y + 20.0, z + s * 3.4], [0.5, 5.0, 0.5], CREAM)
        _rig("signals", (x + 0.5, y + 21.6, z + s * 3.4, math.pi / 2.0))
    _keep(x - 2.0, x + 2.0, z - 9.0, z + 9.0)


# ------------------------------------------------------------ the depots
@_section
def _halts(b: ArenaArea, rng: random.Random, land: Ground) -> None:
    """The little halts down each line, where a company comes back to once
    its cart has gone by: a stone platform, a roof like a folded bat, its
    name both ways."""
    for lane, frac, side, name, stage, accent in DEPOTS:
        path = LANE_OF[lane]
        ox, oz, hx, hz = common.depot_spot(path, frac, side)
        base = BASES[(lane, frac)]
        x, z, _yaw = rails.at(path, TOTAL * frac)
        face = math.atan2(x - ox, z - oz)
        along = hx > hz
        facing = ("z+" if z > oz else "z-") if along else ("x+" if x > ox else "x-")
        f = Front(b, ox, base, oz, facing)
        top = 1.3
        f.box((0.0, top / 2.0 - 0.15, 0.0), (32.0, top + 0.3, 12.0), FLAG_DARK, studs=True)
        for w in (-5.6, 5.6):
            f.box((0.0, top / 2.0 - 0.12, w * 1.0), (32.4, top + 0.36, 0.9), STONE_PALE)
        for s in (-1.0, 1.0):
            f.box((s * 16.8, 0.2, 0.0), (1.6, 0.9, 6.0), STONE)
        for u in (-8.2, 8.2):
            for w in (-3.0, 3.0):
                f.box((u, top + 5.0, w), (0.7, 10.0, 0.7), IRON, material="metal")
                f.box((u, top + 0.5, w), (1.3, 1.0, 1.3), IRON, material="metal")
                f.box((u - math.copysign(1.2, u), top + 8.6, w), (0.3, 3.4, 0.3), IRON, rz=math.copysign(0.8, u), material="metal")
        f.box((0.0, top + 10.2, 0.0), (21.0, 0.5, 10.4), SLATE_DARK)
        _roof(f, 19.0, 8.4, top + 10.4, 5.6, SLATE, along="u", over=1.0)
        for w, ry in ((5.3, 0.0), (-5.3, math.pi)):
            for u in (-5.25, 5.25):
                f.box((u, top + 9.4, w), (10.5, 1.6, 0.12), "#ffffff", decal="gt_valance", wrap=True, alpha=-1.0, collide=False, ry=ry)
            f.box((0.0, top + 12.6, w * 0.74), (13.0, 2.4, 0.4), CREAM, ry=ry, decal=sign_decal(name, CREAM, INK, 13.0 / 2.4), collide=False)
        f.box((0.0, top + 12.6, 0.0), (13.8, 3.0, 7.4), accent, collide=False)
        lx, ly, lz = f.at(0.0, top + 9.9, 0.0)
        _hung(lx, ly, lz, 1.6, 0)
        # (against the back, between the spawns and out of their way)
        bx, _by, bz = f.at(0.0, 0.0, -4.4)
        _bench(b, bx, base + top, bz, facing, 4.6)
        for u in (-13.0, -4.0, 4.0, 13.0):
            for w in (-1.2, 1.2):
                sx, sy, sz = f.at(u, top + 0.31, w)
                b.team_spawn(lane, sx, sy, sz, face, stage)
        b.mark("depot", ox, base + 1.5, oz, lane=lane, fraction=round(frac, 4), name=name)
        _keep(ox - hx - 5.0, ox + hx + 5.0, oz - hz - 3.0, oz + hz + 3.0)


# ----------------------------------------------------------- the other end
@_section
def _ends(b: ArenaArea, rng: random.Random, land: Ground) -> None:
    """Pumpkin End and Owl's End: a platform under a canopy, a buffer stop
    the ghost train has never taken any notice of, and a station house: one
    is a pumpkin, one is an owl."""
    levers_at(b, land, LANE_OF, LEVER_SPOTS, KEEP)
    common.place_coal(b, COAL, BASES, rng, KEEP)
    for lane, s, name, colour in (("a", 1.0, "PUMPKIN END", PUMPKIN), ("b", -1.0, "OWL'S END", "#6a4ab0")):
        def z(v: float) -> float:
            return s * v
        out = "z-" if s > 0 else "z+"
        y, top = END_Y, END_Y + 1.4
        x0, x1 = 328.0, 392.0
        lo, hi = sorted((z(157.2), z(172.0)))
        slab(b, rect(x0, x1, lo, hi), top, 1.7, FLAG_DARK, studs=True)
        a, c = sorted((z(157.0), z(158.4)))
        slab(b, rect(x0 + 0.08, x1 - 0.08, a, c), top + 0.05, 1.7, STONE_PALE)
        b.box([(x0 + x1) / 2.0, top + 0.03, z(159.6)], [x1 - x0 - 2.0, 0.06, 0.5], "#ffffff", collide=False)
        _steps(b, "x", x0 - 2.6, x0, min(z(160.0), z(169.0)), max(z(160.0), z(169.0)), y, top, STONE, y - 0.3)
        za, zc = sorted((z(155.6), z(171.0)))
        _canopy(b, x0 + 3.0, x1 - 2.0, za, zc, top, 10.4, [(px, z(pz)) for px in (334.0, 350.0, 366.0, 382.0) for pz in (161.4, 168.6)],
                roof=_mix(colour, SLATE_DARK, 0.62))
        for dz, ry in ((0.28, 0.0), (-0.28, math.pi)):
            b.box([358.0, top + 8.0, z(164.6) + dz], [17.0, 2.6, 0.08], CREAM, collide=False, r=[0.0, ry, 0.0],
                  decal=sign_decal(name, CREAM, INK, 6.5))
        b.box([358.0, top + 8.0, z(164.6)], [17.6, 3.2, 0.44], colour)
        for px in (351.0, 365.0):
            b.box([px, top + 9.9, z(164.6)], [0.24, 1.0, 0.24], IRON, material="metal", collide=False)
        rails.buffer_stop(b, 383.5, z(150.0), math.pi / 2.0, colour, base=y)
        b.mark("finish", 372.0, y + 0.5, z(150.0), lane=lane)
        _portal(b, 400.0, y, z(150.0), "x-")
        _bench(b, 342.0, top, z(169.8), out, 6.0)
        _keep(322.0, 398.0, z(138.0), z(204.0))
        (_pumpkin_house if s > 0 else _owl_house)(b, land)


def _pumpkin(b: ArenaArea, x: float, y: float, z: float, w: float, h: float, face: str = "", facing: str = "z-",
             colour: str = PUMPKIN, solid: bool = True, lit: bool = True) -> None:
    """A pumpkin of any size, all of blocks: three fat ribs each way, a
    stalk, and whatever somebody has carved in the side of it."""
    dark = _mix(colour, "#8a3010", 0.32)
    for k, (sx, sz, sy, c) in enumerate(((1.0, 0.62, 1.0, colour), (0.62, 1.0, 0.975, colour), (0.86, 0.86, 0.90, dark), (0.36, 1.08, 0.86, dark),
                                         (1.08, 0.36, 0.835, dark))):
        b.box([x, y + h * sy / 2.0 + (0.0 if sy == 1.0 else h * 0.05), z], [w * sx, h * sy, w * sz], c, collide=solid and k < 3)
    b.box([x, y + h + h * 0.09, z], [w * 0.13, h * 0.20, w * 0.13], "#5a7a3a", collide=False)
    b.box([x + w * 0.05, y + h * 1.21, z], [w * 0.10, h * 0.14, w * 0.10], "#4a6a30", collide=False, r=[0.0, 0.3, -0.5])
    if face:
        ox, oz = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}[facing]
        d = w * 0.54 + 0.05
        b.box([x + ox * d, y + h * 0.5, z + oz * d], [w * 0.60, h * 0.72, 0.1], "#ffffff", r=[0.0, TURN[facing], 0.0], collide=False,
              decal=face, alpha=-1.0, material="neon" if lit else "")
        if lit:
            _rig("jacks", (x + ox * d, y + h * 0.5, z + oz * d, w))


def _pumpkin_house(b: ArenaArea, land: Ground) -> None:
    """Pumpkin End's station house: somebody won first prize, and moved in."""
    y = END_Y
    x0, x1, z0, z1 = 342.0, 374.0, 176.0, 198.0
    dark = _mix(PUMPKIN, "#8a3010", 0.30)
    h = 19.0
    f = Front(b, 358.0, y, 176.0, "z-")
    # hollow: the ribs are its walls, a doorway in the front one
    f.box((0.0, 0.2, -11.0), (31.0, 0.4, 21.0), PLANK)
    for u, w in ((-10.2, 11.6), (10.2, 11.6)):
        f.box((u, 9.0, -1.0), (w, 17.2, 2.0), PUMPKIN)
    f.box((0.0, 14.1, -1.0), (8.8, 7.0, 2.0), PUMPKIN)
    f.box((0.0, 9.0, -21.0), (32.0, 17.2, 2.0), dark)
    for s in (-1.0, 1.0):
        f.box((s * 15.0, 9.0, -11.0), (2.0, 17.2, 18.0), PUMPKIN)
        for w in (-5.0, -11.0, -17.0):
            f.box((s * 16.5, 8.4, w), (1.0, 14.6, 4.2), dark)
        for u in (6.6, 12.4):
            f.box((s * u, 8.4, 0.5), (3.6, 14.6, 1.0), dark)
    f.box((0.0, 18.0, -11.0), (30.0, 1.0, 20.0), PUMPKIN, studs=True)
    f.box((0.0, 19.0, -11.0), (24.0, 1.0, 15.0), dark, studs=True)
    f.box((0.0, 20.0, -11.0), (15.0, 1.0, 9.0), PUMPKIN, studs=True)
    f.box((0.0, 22.8, -11.0), (4.0, 4.8, 4.0), "#5a7a3a")
    f.box((1.6, 26.2, -11.0), (3.0, 4.0, 3.0), "#4a6a30", rz=-0.5)
    for s in (-1.0, 1.0):
        f.box((s * 9.6, 11.2, 1.06), (6.0, 6.4, 0.1), "#ffffff", decal="gt_jack1" if s < 0 else "gt_jack3", alpha=-1.0, material="neon", collide=False)
        x, yy, z = f.at(s * 9.6, 11.2, 1.0)
        _rig("jacks", (x, yy, z, 8.0))
    f.box((0.0, 11.4, 0.4), (10.4, 1.2, 1.4), "#5a7a3a")
    for s in (-1.0, 1.0):
        f.box((s * 5.0, 5.4, 0.4), (1.2, 10.8, 1.4), "#5a7a3a")
    f.box((0.0, 3.0, -9.0), (9.0, 6.0, 2.0), TIMBER, decal="gt_planks", wrap=True)
    f.box((0.0, 6.2, -9.0), (10.0, 0.4, 3.0), TIMBER_DARK)
    x, yy, z = f.at(0.0, 13.0, -19.9)
    _sign(b, x, yy, z, 14.0, 2.4, "TICKETS: ONE SMALL SOUL", "z-", CREAM, INK)
    for u in (-9.0, 9.0):
        x, yy, z = f.at(u, 17.4, -11.0)
        _hung(x, yy, z, 3.0, 1)
        f.box((u, 1.4, -17.0), (4.6, 2.8, 2.0), TIMBER)
    b.landmark(358.0, 187.0, "Pumpkin End")


def _owl_house(b: ArenaArea, land: Ground) -> None:
    """Owl's End: the station house looks back at you."""
    y = END_Y
    f = Front(b, 358.0, y, -176.0, "z+")
    body, wing, breast = "#6a5a9e", "#544684", "#c8b8e8"
    f.box((0.0, 0.2, -11.0), (31.0, 0.4, 21.0), PLANK)
    for u, w in ((-10.2, 11.6), (10.2, 11.6)):
        f.box((u, 9.6, -1.0), (w, 18.4, 2.0), breast)
    f.box((0.0, 14.7, -1.0), (8.8, 8.2, 2.0), breast)
    f.box((0.0, 9.6, -21.0), (32.0, 18.4, 2.0), body)
    for s in (-1.0, 1.0):
        f.box((s * 15.0, 9.6, -11.0), (2.0, 18.4, 18.0), body)
        # folded wings: three rows of feathers
        for k in range(3):
            f.box((s * (16.5 + k * 0.25), 13.0 - k * 4.0, -9.0 - k * 1.6), (1.2 + k * 0.5, 5.6, 16.0 - k * 3.0), wing if k % 2 else _mix(wing, body, 0.5))
    f.box((0.0, 19.4, -11.0), (32.0, 1.2, 22.0), body, studs=True)
    # the head: brows, two great round windows, the beak over the door
    f.box((0.0, 26.0, -9.0), (28.0, 12.0, 17.0), body)
    f.box((0.0, 32.6, -9.0), (24.0, 1.2, 14.0), wing, studs=True)
    for s in (-1.0, 1.0):
        f.box((s * 11.0, 34.0, -4.0), (4.4, 6.4, 4.4), wing, rz=-s * 0.34)
        f.box((s * 6.6, 31.4, 0.2), (12.4, 2.2, 2.2), wing, rz=s * 0.22)
        f.cyl((s * 6.4, 26.0, -0.2), (11.0, 0.9, 11.0), breast, rx=math.pi / 2.0)
        f.cyl((s * 6.4, 26.0, 0.1), (8.8, 0.9, 8.8), "#ffc83a", rx=math.pi / 2.0, material="neon")
        x, yy, z = f.at(s * 6.4, 26.0, 0.62)
        _rig("eyes", (x, yy, z, 4.4, TURN["z+"]))
    f.box((0.0, 22.4, 0.9), (3.0, 4.6, 2.6), "#ff9a2e", rx=0.35)
    # feathers down the breast, in scallops
    for r in range(3):
        for k in range(4):
            u = (k - 1.5) * 6.6 + (1.6 if r % 2 else 0.0)
            if abs(u) > 5.6:
                f.box((u, 17.0 - r * 3.0, 0.2), (4.6, 1.2, 0.5), "#a894d0", collide=False)
    for s in (-1.0, 1.0):
        f.box((s * 5.0, 5.4, 0.4), (1.2, 10.8, 1.4), "#ff9a2e")
        for k in range(3):
            f.box((s * 10.0 + (k - 1) * 1.8, 0.6, 1.4), (1.2, 1.2, 2.8), "#ff9a2e")
    f.box((0.0, 11.4, 0.4), (11.2, 1.2, 1.4), "#ff9a2e")
    f.box((0.0, 3.0, -9.0), (9.0, 6.0, 2.0), TIMBER, decal="gt_planks", wrap=True)
    f.box((0.0, 6.2, -9.0), (10.0, 0.4, 3.0), TIMBER_DARK)
    x, yy, z = f.at(0.0, 13.0, -19.9)
    _sign(b, x, yy, z, 14.0, 2.4, "TICKETS: WHO? WHO?", "z+", CREAM, INK)
    for u in (-9.0, 9.0):
        x, yy, z = f.at(u, 18.8, -11.0)
        _hung(x, yy, z, 3.0, 0)
        f.box((u, 1.4, -17.0), (4.6, 2.8, 2.0), TIMBER)
    b.landmark(358.0, -187.0, "Owl's End")


# ==================================================== Terminal Rest, the tombs
@_paints
def _paint_tombs(x: float, z: float, h: float, n: float, fine: float) -> Optional[str]:
    if not (-254.0 < x < -130.0 and z < -124.0):
        return None
    if abs(x - AXIS) < 8.0:
        return _check(x, z, PATH, PATH_DARK)
    for area, y in TERRACES:
        if abs(h - y) < 0.6 and (area[3] - z < 4.0 or x - area[0] < 4.0 or area[1] - x < 4.0):
            return PATH_DARK
    return LAWN if fine < 0.3 else LAWN_DARK


def _wall_face(b: ArenaArea, x0: float, x1: float, z: float, y0: float, y1: float, out: float) -> None:
    """A retaining wall's face, standing just proud of the earth behind it:
    coursed stone, a coping, a buttress every so often."""
    n = max(1, int(round((x1 - x0) / 14.0)))
    for k in range(n):
        a, c = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n
        _wrap(b.box([(a + c) / 2.0, (y0 + y1) / 2.0 - 0.2, z + out * 0.3], [c - a, y1 - y0 + 0.2, 0.6], STONE_DARK, decal="gt_ashlar"))
        if k:
            b.box([a, (y0 + y1) / 2.0 - 0.6, z + out * 0.8], [1.6, y1 - y0 - 0.8, 1.6], STONE)
            b.box([a, y1 - 0.7, z + out * 0.8], [2.0, 0.6, 2.0], STONE_PALE)
    b.box([(x0 + x1) / 2.0, y1 + 0.2, z + out * 0.1], [x1 - x0 + 0.4, 0.6, 1.5], STONE_PALE)


@_section
def _tombs(b: ArenaArea, rng: random.Random, land: Ground) -> None:
    """Terminal Rest: where railway people go when they stop.  Five terraces
    up the hill, a stair straight up the middle, every grand tomb on it a
    carriage off its wheels -- first class higher up -- and at the top, in
    stone, the engine."""
    # the terraces' walls, with the stair's gap in the middle of each
    for k, (area, y) in enumerate(TERRACES):
        x0, x1, _z0, z1 = area
        below = 10.0 if k == 0 else TERRACES[k - 1][1]
        for a, c in ((x0, AXIS - 7.0), (AXIS + 7.0, x1)):
            if k == 1 and a < BASTION[1]:
                a = BASTION[1]
            lo = min(land.height(a + 2.0, z1 + 2.0), land.height(c - 2.0, z1 + 2.0), below) - 0.4 if k == 0 else below
            _wall_face(b, a, c, z1, lo, y, 1.0)
        # the flight up to it
        run = 11.0 if k else 8.6
        foot = below if k else land.height(AXIS, z1 + run - 0.5)
        _steps(b, "z", z1 + run, z1, AXIS - 6.0, AXIS + 6.0, foot, y, STONE, foot - 0.4, edge=STONE_PALE)
        for s in (-1.0, 1.0):
            # its cheek walls, stepping up with it, and an urn at the foot
            for q in range(3):
                zz = z1 + run * (2.5 - q) / 3.0
                hh = foot + (y - foot) * (q + 1) / 3.0 + 1.4
                b.box([AXIS + s * 6.7, (foot + hh) / 2.0, zz], [1.4, hh - foot, run / 3.0], STONE)
                b.box([AXIS + s * 6.7, hh + 0.2, zz], [1.8, 0.4, run / 3.0 + 0.2], STONE_PALE)
            _urn(b, AXIS + s * 6.7, foot + (y - foot) / 3.0 + 1.8, z1 + run * 2.5 / 3.0)
    for s in (-1.0, 1.0):
        x = AXIS + s * 9.6
        _angel(b, x, 18.0, -138.6, "z+", 5.0 + s)
    _bastion(b, land)
    # the carriages, a class to a terrace
    third, second, first = "#7a4a5a", "#3a7a6a", "#a83a5a"
    for x, z, y, w, colour, name in ((-215.0, -134.4, 18.0, 17.0, third, "THIRD CLASS"), (-174.0, -134.4, 18.0, 20.0, third, "THIRD CLASS"),
                                     (-148.0, -134.4, 18.0, 20.0, "#5a5a8a", "LUGGAGE VAN"), (-221.0, -153.0, 26.0, 20.0, second, "SECOND CLASS"),
                                     (-222.0, -170.4, 33.0, 22.0, "#8a6a3a", "THE SLEEPER"), (-168.0, -170.4, 33.0, 22.0, "#4a5aa8", "THE MAIL"),
                                     (-214.0, -188.4, 40.0, 20.0, first, "FIRST CLASS"), (-177.0, -188.4, 40.0, 20.0, first, "FIRST CLASS")):
        _carriage(b, x, y, z, w, colour, name, rng)
    _dining_car(b, land)
    _stone_engine(b)
    # little stones in rows between them, some of them shy (the client's)
    spots = []
    for area, y in TERRACES:
        x0, x1, _z0, z1 = area
        for _ in range(60):
            x, z = rng.uniform(x0 + 3.0, x1 - 3.0), z1 - rng.uniform(3.0, 14.0)
            if abs(x - AXIS) < 11.0 or blocked_by(KEEP, x, z, 1.4) or any(math.hypot(x - q[0], z - q[2]) < 5.0 for q in spots):
                continue
            spots.append((x, y, z))
            if len([1 for q in spots if q[1] == y]) >= 7:
                break
    for k, (x, y, z) in enumerate(spots):
        if k % 3 == 0:
            _rig("shy", (x, y, z, k % 6))
        else:
            _headstone(b, x, y, z, k, rng)
        _keep(x, x, z, z, 2.2)
    # railings along the avenue, a gate in them at the lych-gate
    for x0, x1 in ((-228.0, -209.0), (-183.0, -158.0)):
        _railing(b, x0, -86.4, x1, -86.4, min(land.height(x, -86.4) for x in (x0, (x0 + x1) / 2.0, x1)), 3.6)
    _keep(-254.0, -130.0, -248.0, -122.0)
    b.mark("perch", AXIS, 47.0, -204.0)
    b.mark("perch", BRIDGE_X, HIGH_Y, -132.0)


def _urn(b: ArenaArea, x: float, y: float, z: float) -> None:
    b.box([x, y + 0.5, z], [1.4, 1.0, 1.4], STONE)
    b.box([x, y + 1.7, z], [2.0, 1.4, 2.0], STONE_PALE)
    b.box([x, y + 2.6, z], [1.5, 0.4, 1.5], STONE)
    _rig("flames", (x, y + 2.9, z, 0.9))


def _headstone(b: ArenaArea, x: float, y: float, z: float, k: int, rng: random.Random) -> None:
    c = (STONE, STONE_PALE, STONE_DARK)[k % 3]
    w, h = rng.uniform(2.0, 2.8), rng.uniform(2.6, 3.8)
    lean = rng.uniform(-0.10, 0.10)
    b.box([x, y + 0.25, z], [w + 0.8, 0.5, 1.5], STONE_DARK)
    b.box([x, y + h / 2.0, z], [w * 0.86, h, 0.5], c, collide=True)
    t = Turned(b, (x, y + 0.4, z), lean * 0.7, 0.0, lean)
    t.box((0.0, h / 2.0, 0.0), (w, h, 0.7), c, decal="gt_rip%d" % (1 + k % 6))
    kind = k % 4
    if kind == 0:
        t.part("cyl", (0.0, h, 0.0), (w, 0.7, w), c, rx=math.pi / 2.0)
    elif kind == 1:
        t.box((0.0, h + 0.4, 0.0), (w * 0.6, 0.8, 0.7), c)
        t.box((0.0, h + 1.1, 0.0), (w * 0.24, 1.0, 0.6), c)
    elif kind == 2:
        for u in (-0.3, 0.3):
            t.box((u * w, h + 0.3, 0.0), (w * 0.34, 0.6, 0.7), c)
    if k % 2:
        b.box([x, y + 0.12, z + 2.6], [w, 0.24, 4.0], LAWN_DARK, collide=False)


def _angel(b: ArenaArea, x: float, y: float, z: float, facing: str, h: float) -> None:
    """A stone figure with its wings half open, a lamp held out: a guard,
    waving a train off."""
    f = Front(b, x, y, z, facing)
    k = h / 5.0
    f.box((0.0, 1.0, 0.0), (3.4, 2.0, 3.4), STONE_DARK)
    f.box((0.0, 2.2, 0.0), (2.8, 0.4, 2.8), STONE_PALE)
    f.box((0.0, 2.4 + 1.5 * k, 0.0), (1.9 * k, 3.0 * k, 1.5 * k), STONE_PALE)
    f.box((0.0, 2.4 + 0.5 * k, 0.0), (2.4 * k, 1.0 * k, 1.9 * k), STONE_PALE, collide=False)
    f.box((0.0, 2.4 + 3.6 * k, 0.0), (1.1 * k, 1.1 * k, 1.1 * k), STONE_PALE)
    f.box((0.0, 2.4 + 4.2 * k, 0.1), (1.3 * k, 0.3 * k, 1.4 * k), STONE)
    for s in (-1.0, 1.0):
        w = f.lean(s * 0.7 * k, 2.4 + 2.6 * k, -0.7 * k, 0.0, -s * 0.5, s * -0.34)
        w.box((s * 1.1 * k, 0.3 * k, 0.0), (2.2 * k, 2.8 * k, 0.3 * k), STONE)
        w.box((s * 2.0 * k, 0.9 * k, 0.0), (1.4 * k, 2.2 * k, 0.26 * k), STONE_PALE)
        f.box((s * 1.1 * k, 2.4 + 2.2 * k, 0.6 * k), (0.5 * k, 0.5 * k, 1.9 * k), STONE_PALE, rx=-0.5 if s > 0 else 0.2)
    ax, ay, az = f.at(1.1 * k, 2.4 + 2.4 * k, 1.9 * k)
    _lantern(b, ax, ay, az, size=0.6)


def _carriage(b: ArenaArea, x: float, y: float, z: float, w: float, colour: str, name: str, rng: random.Random) -> None:
    """A railway carriage for a tomb: off its wheels and on a plinth, its
    windows still lit from inside, clerestory, door, class painted on it."""
    f = Front(b, x, y, z, "z+")
    d, h = 7.6, 7.4
    f.box((0.0, 0.7, 0.0), (w + 2.4, 1.4, d + 2.4), STONE_DARK, decal="gt_ashlar", wrap=True)
    f.box((0.0, 1.55, 0.0), (w + 1.4, 0.3, d + 1.4), STONE_PALE)
    f.box((0.0, 1.7 + h / 2.0, 0.0), (w, h, d), colour, decal="gt_planks", wrap=True)
    f.box((0.0, 1.7 + h * 0.36, 0.0), (w + 0.16, 0.4, d + 0.16), BRASS, collide=False)
    f.box((0.0, 1.7 + h + 0.3, 0.0), (w + 1.0, 0.6, d + 1.0), SLATE_DARK)
    f.box((0.0, 1.7 + h + 1.3, 0.0), (w - 2.0, 1.4, d * 0.5), _mix(colour, SLATE_DARK, 0.5))
    f.box((0.0, 1.7 + h + 2.2, 0.0), (w - 1.2, 0.4, d * 0.5 + 0.8), SLATE)
    n = int(w // 3.6)
    for k in range(n):
        u = -w / 2.0 + (k + 0.5) * w / n
        if k == n // 2:
            f.box((u, 1.7 + 2.9, d / 2.0 + 0.1), (2.5, 5.8, 0.24), _mix(colour, INK, 0.35), decal="gt_door", collide=False)
            f.box((u, 1.9, d / 2.0 + 1.0), (3.4, 0.6, 1.6), STONE_PALE)
            continue
        f.box((u, 1.7 + h * 0.64, d / 2.0 + 0.05), (2.5, 2.8, 0.14), BRASS, collide=False)
        f.box((u, 1.7 + h * 0.64, d / 2.0 + 0.11), (2.1, 2.4, 0.14), SPECTRE, decal="gt_win5" if (k + int(x)) % 3 else "gt_win2",
              material="neon", collide=False)
    f.box((0.0, 1.7 + h * 0.94, d / 2.0 + 0.1), (12.0, 0.9, 0.2), CREAM, decal=sign_decal(name, CREAM, INK, 13.3), collide=False)
    for s in (-1.0, 1.0):
        f.box((s * (w / 2.0 + 0.2), 1.7 + 1.0, 1.9), (0.5, 1.3, 1.3), IRON, material="metal", collide=False)
        f.box((s * (w / 2.0 + 0.2), 1.7 + 1.0, -1.9), (0.5, 1.3, 1.3), IRON, material="metal", collide=False)
        f.box((s * (w / 2.0 + 1.0), 1.9 + 0.5, d / 2.0 + 0.4), (1.4, 1.0, 1.4), STONE)
        px, py, pz = f.at(s * (w / 2.0 + 1.0), 2.9, d / 2.0 + 0.4)
        _rig("candles", (px, py, pz, 3))
    _keep(x - w / 2.0 - 2.0, x + w / 2.0 + 2.0, z - d / 2.0 - 2.0, z + d / 2.0 + 3.0)


def _dining_car(b: ArenaArea, land: Ground) -> None:
    """The one you can go into: the dining car, laid for eleven, on the
    second terrace.  Dinner has been very slow."""
    x0, x1, z0, z1 = -180.0, -146.0, -160.0, -149.0
    y = 26.0
    colour, trim = "#2f7a72", BRASS
    f = Front(b, (x0 + x1) / 2.0, y, (z0 + z1) / 2.0, "z+")
    w, d, h = x1 - x0, z1 - z0, 9.4
    f.box((0.0, 0.3, 0.0), (w + 1.6, 0.6, d + 1.6), STONE_DARK)
    f.box((0.0, 0.7, 0.0), (w - 1.0, 0.2, d - 1.0), "#8a2a4a", decal="", collide=True)
    door = 5.6
    # the front: a doorway at either end, windows between
    a = w / 2.0 - 2.0 - door
    f.box((0.0, 0.6 + 1.5, d / 2.0 - 0.4), (2.0 * a, 3.0, 0.8), colour, decal="gt_planks", wrap=True)
    f.box((0.0, 0.6 + h - 0.9, d / 2.0 - 0.4), (2.0 * a, 1.8, 0.8), colour)
    for k in range(6):
        u = -a + (k + 0.0) * 2.0 * a / 5.0
        f.box((u * 0.985, 0.6 + 5.3, d / 2.0 - 0.4), (0.9, 4.6, 0.8), colour)
    f.box((0.0, 0.6 + 5.3, d / 2.0 - 0.4), (2.0 * a - 0.2, 4.4, 0.14), "#9fe8d8", material="glass", alpha=0.25)
    for s in (-1.0, 1.0):
        f.box((s * (w / 2.0 - 1.0), 0.6 + h / 2.0, d / 2.0 - 0.4), (2.0, h, 0.8), colour, decal="gt_planks", wrap=True)
        f.box((s * (a + door / 2.0), 0.6 + h - 0.5, d / 2.0 - 0.4), (door, 1.0, 0.8), colour)
        f.box((s * (w / 2.0 - 0.4), 0.6 + h / 2.0, -0.4), (0.8, h, d - 0.8), colour, decal="gt_planks", wrap=True)
        f.box((s * (a + door / 2.0), 0.25, d / 2.0 + 1.6), (door, 0.5, 1.6), STONE_PALE)
    f.box((0.0, 0.6 + h / 2.0, -d / 2.0 + 0.4), (w - 1.6, h, 0.8), "#6a3048", decal="gt_carpet", wrap=False)
    f.box((0.0, 0.6 + h + 0.3, 0.0), (w + 1.4, 0.6, d + 1.4), SLATE_DARK, studs=True)
    f.box((0.0, 0.6 + h + 1.3, 0.0), (w - 3.0, 1.4, d * 0.5), _mix(colour, SLATE_DARK, 0.5))
    f.box((0.0, 0.6 + h + 2.2, 0.0), (w - 2.2, 0.4, d * 0.5 + 0.8), SLATE)
    f.box((0.0, 0.6 + 3.2, d / 2.0 + 0.06), (2.0 * a, 0.4, 0.2), trim, collide=False)
    f.box((0.0, 0.6 + h - 0.8, d / 2.0 + 0.1), (13.0, 1.4, 0.2), CREAM, decal=sign_decal("THE DINING CAR", CREAM, INK, 9.2), collide=False)
    for k in range(4):
        u = -10.6 + k * 7.0
        f.box((u, 0.8 + 1.5, -2.6), (4.0, 0.3, 3.4), "#f2f2ff")
        f.box((u, 0.8 + 0.7, -2.6), (0.8, 1.4, 0.8), IRON)
        f.box((u, 0.8 + 1.0, -2.6), (4.1, 0.9, 3.5), "#e4e0f8", collide=False)
        px, py, pz = f.at(u, 0.8 + 1.65, -2.6)
        _rig("candles", (px, py, pz, 1))
        _rig("diners", (px, 26.8, pz, k))
    for u in (-8.0, 8.0):
        px, py, pz = f.at(u, 0.6 + h, 0.6)
        _hung(px, py, pz, 1.2, 0)
    _keep(x0 - 3.0, x1 + 3.0, z0 - 3.0, z1 + 6.0)
    b.landmark((x0 + x1) / 2.0, (z0 + z1) / 2.0, "the dining car")


def _stone_engine(b: ArenaArea) -> None:
    """The monument on the summit: the engine of the 3:33, life size, in
    stone, steaming."""
    y, z = 47.0, -221.0
    t = Front(b, AXIS, y, z, "z+")
    t.box((0.0, 0.9, 0.0), (15.0, 1.8, 32.0), STONE_DARK, decal="gt_ashlar", wrap=True)
    t.box((0.0, 2.1, 0.0), (12.4, 0.6, 29.4), STONE_PALE)
    for s in (-1.0, 1.0):
        t.box((s * 2.0, 2.6, 0.0), (0.5, 0.4, 28.0), STONE)
    c, p = STONE, STONE_PALE
    t.box((0.0, 4.2, 0.0), (6.2, 2.4, 24.0), STONE_DARK)
    t.box((0.0, 8.0, 3.4), (5.0, 5.2, 15.0), c)
    t.cyl((0.0, 8.0, 3.6), (6.6, 15.6, 6.6), c, rx=math.pi / 2.0)
    t.cyl((0.0, 8.0, 11.6), (5.8, 0.6, 5.8), p, rx=math.pi / 2.0)
    for w in (-2.0, 3.0, 8.0):
        t.cyl((0.0, 8.0, w), (6.9, 0.5, 6.9), p, rx=math.pi / 2.0)
    t.box((0.0, 13.0, 8.4), (2.2, 4.4, 2.2), c)
    t.box((0.0, 15.4, 8.4), (3.2, 0.9, 3.2), p)
    t.box((0.0, 12.0, 2.0), (2.6, 2.2, 2.6), p)
    t.box((0.0, 9.2, -8.0), (8.2, 9.2, 7.0), c, decal="gt_ashlar", wrap=True)
    t.box((0.0, 14.2, -8.0), (9.4, 0.9, 8.4), p)
    for s in (-1.0, 1.0):
        for k in range(3):
            t.cyl((s * 3.7, 4.6, -4.6 + k * 5.4), (5.0, 0.7, 5.0), p, rz=math.pi / 2.0)
            t.cyl((s * 3.9, 4.6, -4.6 + k * 5.4), (1.6, 0.8, 1.6), STONE_DARK, rz=math.pi / 2.0)
        t.box((s * 4.3, 4.4, 0.8), (0.4, 0.7, 13.0), STONE)
        t.box((s * 4.14, 10.2, -8.0), (0.1, 3.2, 3.6), SPECTRE, material="neon", collide=False)
    t.box((0.0, 4.0, 13.2), (7.6, 1.6, 1.4), p)
    t.box((0.0, 2.9, 14.0), (6.4, 1.2, 2.2), STONE, rx=0.5)
    # a grin somebody carved in the smokebox door, and the lamp over it
    t.box((0.0, 8.0, 11.94), (4.6, 4.6, 0.1), "#ffffff", rz=0.0021, decal="gt_jack1", alpha=-1.0, material="neon", collide=False)
    px, py, pz = t.at(0.0, 12.4, 11.4)
    _lantern(b, px, py, pz, size=1.1)
    px, py, pz = t.at(0.0, 16.0, 8.4)
    _rig("smoke", (px, py, pz, 1))
    px, py, pz = t.at(0.0, 1.0, 16.0)
    _sign(b, px, py, pz, 9.0, 1.3, "ONLY A HUNDRED YEARS LATE", "z+", STONE_PALE, INK, t=0.16)
    for s in (-1.0, 1.0):
        _angel(b, AXIS + s * 14.0, y, -208.0, "z+", 6.6)
    _keep(AXIS - 9.0, AXIS + 9.0, -240.0, -204.0)


def _bastion(b: ArenaArea, land: Ground) -> None:
    """The watchers' bastion: the corner of the second terrace carried out
    to the line's edge, where the bridge to the tree houses starts."""
    x0, x1, z0, z1 = BASTION
    lo = min(land.height(x, z) for x in (x0 - 2.0, x1 + 2.0) for z in (z1 + 2.0, z1 - 4.0) if not (x0 < x < x1 and z < z1)) - 0.4
    lo = min(lo, 10.0)
    y = HIGH_Y
    _ashlar(b, x0 - 0.7, x1 + 0.7, lo, y - 0.6, z1 - 0.1, z1 + 0.7, STONE_DARK, tile=12.0)
    _ashlar(b, x0 - 0.7, x0, lo, y - 0.6, z0 + 2.0, z1 - 0.1, STONE_DARK, tile=12.0)
    _ashlar(b, x1, x1 + 0.7, 17.6, y - 0.6, z0 + 2.0, z1 - 0.1, STONE_DARK, tile=12.0)
    for s, x in ((-1.0, x0), (1.0, x1)):
        b.box([x + s * 0.2, y - 0.24, (z0 + z1) / 2.0 + 1.3], [1.6, 0.6, z1 - z0 - 1.4], STONE_PALE)
        for k in range(4):
            b.box([x + s * 0.2, y + 0.9, z0 + 4.4 + k * 4.6], [1.0, 1.8, 2.4], STONE)
    for x in (x0 + 0.6, x1 - 0.6):
        b.box([x, y + 1.4, z1 + 0.1], [2.6, 2.8, 1.2], STONE)
        _urn(b, x, y + 2.8, z1 + 0.1)
    b.box([(x0 + x1) / 2.0, lo + 6.0, z1 + 0.86], [4.0, 6.4, 0.3], INK, collide=False)
    b.box([(x0 + x1) / 2.0, lo + 6.0, z1 + 1.04], [3.6, 6.0, 0.1], "#ffffff", decal="gt_lancet1", alpha=-1.0, material="neon", collide=False)


# ===================================================== Little Hobbling
GREEN = rect(-256.0, -180.0, 174.0, 214.0)          # the village green
INN = rect(-256.0, -218.0, 124.0, 160.0)
OFFICE = rect(-206.0, -176.0, 124.0, 150.0)
CHAPEL = (-104.0, 212.0)
# the houses you cannot go into: x, z, width, depth, which way the door is
HOUSES = ((-160.0, 131.0, 15.0, 14.0, "z-"), (-290.0, 170.0, 15.0, 15.0, "z+"), (-288.0, 196.0, 16.0, 14.0, "x+"),
          (-282.0, 230.0, 17.0, 15.0, "z-"), (-258.0, 232.0, 15.0, 15.0, "z-"), (-234.0, 230.0, 17.0, 16.0, "z-"),
          (-210.0, 232.0, 15.0, 15.0, "z-"), (-186.0, 230.0, 17.0, 15.0, "z-"), (-160.0, 222.0, 15.0, 16.0, "x-"),
          (-158.0, 194.0, 16.0, 15.0, "x-"), (-162.0, 168.0, 15.0, 15.0, "x-"),
          (-262.0, 76.0, 14.0, 13.0, "z+"), (-176.0, 74.0, 15.0, 13.0, "z+"), (-284.0, 110.0, 14.0, 14.0, "x+"))
ROOFS = (SLATE, "#8a3a5a", "#3a7a7a", "#6a4a9a", "#a8583a")


@_plans
def _plan_village(land: Ground) -> None:
    _pad("inn", rect(INN[0] - 2.0, INN[1] + 2.0, INN[2] - 4.0, INN[3] + 4.0), 11.0, 6.0, land)
    _pad("office", rect(OFFICE[0] - 2.0, OFFICE[1] + 2.0, OFFICE[2] - 4.0, OFFICE[3] + 4.0), 11.0, 6.0, land)
    _pad("green", rect(-240.0, -196.0, 182.0, 206.0), None, 8.0, land)
    for k, (x, z, w, d, _facing) in enumerate(HOUSES):
        w, d = (w, d) if _facing[0] == "z" else (d, w)
        _pad("house%d" % k, rect(x - w / 2.0 - 2.0, x + w / 2.0 + 2.0, z - d / 2.0 - 2.0, z + d / 2.0 + 2.0), None, 5.0, land)
    _pad("chapel", rect(CHAPEL[0] - 15.0, CHAPEL[0] + 15.0, CHAPEL[1] - 21.0, CHAPEL[1] + 17.0), None, 8.0, land)


@_paints
def _paint_village(x: float, z: float, h: float, n: float, fine: float) -> Optional[str]:
    if not (-300.0 < x < -144.0 and 60.0 < z < 246.0):
        return None
    d = NEAR_A(x, -z)[0] if z < 150.0 else 99.0
    if d < 14.5 and x > -270.0:
        return _check(x, z, COBBLE, COBBLE_DARK)
    if z > 118.0 and (-216.0 < x < -206.0 or abs(z - 166.0) < 5.0 or abs(z - 217.0) < 4.5 or (abs(x + 172.0) < 5.0) or
                      (abs(x + 270.0) < 5.0 and z < 222.0)):
        return _check(x, z, PATH, PATH_DARK)
    if GREEN[0] < x < GREEN[1] and GREEN[2] < z < GREEN[3]:
        return LAWN if fine < 0.4 else MOSS_HIGH
    return None


def _window(t: Turned, u: float, v: float, w: float, sw: float, sh: float, kind: int, frame: str = TIMBER_DARK, shutters: str = "",
            tilt: float = 0.0, solid: bool = False) -> None:
    """A lit window on a front (its face ``w`` out in ``t``'s frame): a
    frame, the panes, a sill, shutters hanging off as they please."""
    g = t.child(u, v, w, 0.0, 0.0, tilt) if tilt else t
    o = (0.0, 0.0, 0.0) if tilt else (u, v, w)
    kw = {} if tilt else {"collide": solid}
    g.box((o[0], o[1], o[2] + 0.08), (sw + 0.7, sh + 0.7, 0.2), frame, **kw)
    g.box((o[0], o[1], o[2] + 0.17), (sw, sh, 0.16), GLASS_WARM, decal="gt_win%d" % kind, material="neon", **kw)
    g.box((o[0], o[1] - sh / 2.0 - 0.45, o[2] + 0.35), (sw + 1.2, 0.35, 0.9), frame, **kw)
    if shutters:
        for s in (-1.0, 1.0):
            g.box((o[0] + s * (sw / 2.0 + 0.85), o[1], o[2] + 0.12), (1.2, sh + 0.3, 0.22), shutters, decal="gt_planks", wrap=True,
                  rz=0.06 * s, collide=False)


def _crooked(b: ArenaArea, x: float, y: float, z: float, w: float, d: float, facing: str, wall: str, roof: str, seed: int,
             storeys: int = 2, sign: str = "", swing: str = "") -> None:
    """A house in Little Hobbling: the ground floor stands up straight; the
    floors over it lean whichever way they like (with something straight
    inside them to stand on), and the chimney leans the other way."""
    rng = random.Random(seed * 7919 + 13)
    f = Front(b, x, y, z, facing)
    h0, h1 = rng.uniform(8.2, 9.0), rng.uniform(7.0, 8.0)
    stone = rng.choice((STONE, "#a08ab8", "#8a9ab8"))
    f.box((0.0, 0.4, 0.0), (w + 0.8, 1.2, d + 0.8), STONE_DARK)
    f.box((0.0, h0 / 2.0, 0.0), (w, h0, d), stone, decal="gt_ashlar", wrap=True)
    front = d / 2.0
    du = rng.choice((-1.0, 1.0)) * (w * 0.24)
    f.box((du, 3.9, front + 0.1), (4.6, 7.8, 0.4), TIMBER_DARK)
    f.box((du, 3.7, front + 0.28), (3.5, 6.8, 0.3), rng.choice((TIMBER, CRIMSON, "#3a7a5a", MIDNIGHT)), decal="gt_door")
    f.box((du, 0.3, front + 1.2), (4.8, 0.7, 1.8), STONE_PALE)
    f.box((du, 8.1, front + 0.7), (5.4, 0.5, 1.8), roof)
    _window(f, -du * 1.05, 4.6, front, 4.0, 4.4, 1 + rng.randrange(5), shutters=rng.choice(("#3a7a6a", CRIMSON, "#5a4aa0", "#c8873a")), solid=True)
    lx, ly, lz = f.at(du + (2.9 if du < 0 else -2.9), 6.6, front + 0.9)
    f.box((du + (2.9 if du < 0 else -2.9), 7.7, front + 0.6), (0.3, 0.3, 1.4), IRON, material="metal", collide=False)
    _lantern(b, lx, ly, lz, size=0.55)
    t, lift = f, h0
    lean_z = rng.choice((-1.0, 1.0)) * rng.uniform(0.045, 0.085)
    for k in range(storeys - 1):
        grow = 1.0 + k * 0.9
        t = t.child(0.0, lift if k == 0 else lift, 0.35 if k == 0 else 0.2, rng.uniform(0.015, 0.05), rng.uniform(-0.05, 0.05), lean_z)
        base = h0 + k * h1
        f.box((0.0, base + 0.5 + h1 / 2.0, 0.2), (w - 0.8, h1 - 1.0, d - 0.6), wall)
        t.box((0.0, 0.35, 0.0), (w + grow + 0.9, 0.7, d + grow + 0.9), TIMBER_DARK)
        t.box((0.0, 0.7 + h1 / 2.0, 0.0), (w + grow, h1, d + grow), wall, decal="gt_timber%d" % (1 + (seed + k) % 3), wrap=True)
        if k == 0:
            for u in (-w / 2.0 + 0.6, 0.0, w / 2.0 - 0.6):
                t.box((u, -0.7, d / 2.0 + 0.1), (0.7, 2.4, 0.7), TIMBER_DARK, rx=0.7)
        n = 2 if w < 16.0 else 3
        for i in range(n):
            u = (i - (n - 1) / 2.0) * (w / n)
            _window(t, u, 0.9 + h1 * 0.52, (d + grow) / 2.0, 2.9, 3.6, 1 + (seed * 3 + i + k) % 5, tilt=rng.uniform(-0.07, 0.07) or 0.01,
                    shutters=rng.choice(("", "#3a7a6a", CRIMSON)))
        _window(t.child(0.0, 0.0, 0.0, 0.0, math.pi / 2.0, 0.0), rng.uniform(-1.5, 1.5), 0.9 + h1 * 0.5, (w + grow) / 2.0, 2.6, 3.2, 1 + (seed + k * 2) % 5, tilt=0.03)
        lift = h1 + 0.7
        lean_z = -lean_z * rng.uniform(0.5, 1.3)
    grow = 1.0 + (storeys - 2) * 0.9
    rise = rng.uniform(8.0, 11.0)
    along = "w" if seed % 2 else "u"
    top = t.child(0.0, lift, 0.0, 0.0, 0.0, lean_z * 0.6)
    _roof(top, w + grow, d + grow, 0.0, rise, roof, along=along, over=1.3)
    if along == "w":
        for s in (-1.0, 1.0):
            g = top.child(0.0, 0.0, s * ((d + grow) / 2.0 + 1.36), 0.0, 0.0 if s > 0 else math.pi, 0.0)
            for q in range(3):
                g.box((0.0, 0.7 + q * rise * 0.27, 0.0), ((w + grow) * (0.80 - q * 0.27), rise * 0.27, 0.12), wall)
            _window(g, 0.0, rise * 0.30, 0.05, 2.2, 2.6, 2 + seed % 3, tilt=0.02)
    base = h0 + (storeys - 1) * (h1 + 0.35)
    r = f.rect(-w / 2.0 + 0.6, w / 2.0 - 0.6, -d / 2.0 + 0.6, d / 2.0 - 0.6)
    _roof_core(b, r, y + base, rise * 0.86, wall, along="x" if (along == "u") == (facing[0] == "z") else "z", tiers=3)
    # the chimney, going its own way, in three lengths
    cu = (w * 0.30) * (1.0 if lean_z > 0 else -1.0)
    c = top.child(cu, rise * 0.30, -d * 0.18, 0.0, 0.0, -lean_z * 1.4)
    for k, (ln, s) in enumerate(((rise * 0.62, 2.6), (2.6, 2.3), (2.4, 2.0))):
        c.box((0.0, ln / 2.0, 0.0), (s, ln + 0.3, s), BRICK, decal="gt_brick", wrap=True)
        c = c.child(0.0, ln, 0.0, 0.06, 0.0, (-1.0 if cu > 0 else 1.0) * 0.13)
    c.box((0.0, 0.2, 0.0), (2.9, 0.5, 2.9), STONE_PALE)
    c.part("cyl", (0.0, 1.0, 0.0), (1.1, 1.3, 1.1), "#b8644a")
    if seed % 2 == 0:
        _rig("smoke", (*c.at(0.0, 1.8, 0.0), 0))
    if sign:
        f.box((0.0, h0 - 0.1, front + 0.5), (min(w - 1.0, 13.0), 1.5, 0.3), CREAM, decal=sign_decal(sign, CREAM, INK, min(w - 1.0, 13.0) / 1.5), collide=False)
    if swing:
        ex = w / 2.0 - 0.6
        f.box((ex, 8.6, front + 1.4), (0.3, 0.3, 3.6), IRON, material="metal", collide=False)
        _rig("signs", (*f.at(ex, 8.5, front + 2.0), TURN[facing], swing))
    if seed % 3 == 0:
        _sticker(b, f.at(-du * 0.2, h0 / 2.0, -front - 0.12), [w * 0.8, h0, 0.08], "gt_ivy", TURN[facing] + math.pi, both=False)
    _keep(x - (w if facing[0] == "z" else d) / 2.0 - 2.0, x + (w if facing[0] == "z" else d) / 2.0 + 2.0,
          z - (d if facing[0] == "z" else w) / 2.0 - 2.0, z + (d if facing[0] == "z" else w) / 2.0 + 2.0)


@_section
def _village(b: ArenaArea, rng: random.Random, land: Ground) -> None:
    """Little Hobbling: one crooked street with the line down the middle of
    it, a green, and not one upright wall above the ground floor."""
    signs = {0: ("CRUMB & SONS", "BATS"), 5: ("WICKS", "WICK"), 7: ("COBWEBS", "WEBS")}
    for k, (x, z, w, d, facing) in enumerate(HOUSES):
        sign, swing = signs.get(k, ("", ""))
        _crooked(b, x, PADS["house%d" % k], z, w, d, facing, PLASTER[k % 5], ROOFS[(k * 2 + 1) % 5], k + 1,
                 storeys=3 if k in (0, 5, 8) else 2, sign=sign, swing=swing)
    _inn(b, land)
    _letter_office(b, land)
    _green(b, rng, land)
    _chapel(b, land)
    _market(b, rng, land)


def _hall(b: ArenaArea, area: Rect, y: float, h: float, wall: str, doors: Dict, windows: Dict, floor: str, t: float = 1.4,
          decal: str = "gt_ashlar", lid: bool = True, top: str = TIMBER_DARK, boards: str = "gt_boards") -> None:
    """A room you can go into: a floor, four walls with what is asked for
    cut in them, a ceiling.  Doors are (from, to, head) along their wall,
    windows (from, to, sill, head, which panes); heights over the floor."""
    x0, x1, z0, z1 = area
    if floor:
        n, m = max(1, int(round((x1 - x0) / 10.0))), max(1, int(round((z1 - z0) / 10.0)))
        for i in range(n):
            for j in range(m):
                a, c = x0 + t + (x1 - x0 - 2.0 * t) * i / n, x0 + t + (x1 - x0 - 2.0 * t) * (i + 1) / n
                e, g = z0 + t + (z1 - z0 - 2.0 * t) * j / m, z0 + t + (z1 - z0 - 2.0 * t) * (j + 1) / m
                _wrap(b.box([(a + c) / 2.0, y + 0.05, (e + g) / 2.0], [c - a, 0.7, g - e], floor if (i + j) % 2 else _mix(floor, "#ffffff", 0.08),
                            decal=boards))

    def wall_of(side: str) -> None:
        along_x = side[0] == "z"
        lo, hi = (x0, x1) if along_x else (z0 + t, z1 - t)
        at = {"z-": z0 + t / 2.0, "z+": z1 - t / 2.0, "x-": x0 + t / 2.0, "x+": x1 - t / 2.0}[side]
        out = -1.0 if side[1] == "-" else 1.0
        holes = [(a, c, 0.0, head, 0) for a, c, head in doors.get(side, ())] + list(windows.get(side, ()))

        def piece(a: float, c: float, ya: float, yb: float) -> None:
            if c - a < 0.02 or yb - ya < 0.02:
                return
            n = max(1, int(round((c - a) / 14.0)))
            for k in range(n):
                p, q = a + (c - a) * k / n, a + (c - a) * (k + 1) / n
                pos = [(p + q) / 2.0, y + (ya + yb) / 2.0, at] if along_x else [at, y + (ya + yb) / 2.0, (p + q) / 2.0]
                shape = (yb - ya) / (q - p)
                coat = decal + ("n" if shape > 1.9 else "w" if shape < 0.5 else "") if decal in ("gt_brick", "gt_ashlar") else decal
                _wrap(b.box(pos, [q - p, yb - ya, t] if along_x else [t, yb - ya, q - p], wall, decal=coat))
        cursor = lo
        for a, c, sill, head, kind in sorted(holes):
            piece(cursor, a, 0.0, h)
            piece(a, c, 0.0, sill)
            piece(a, c, head, h)
            cursor = c
            mid, cy = (a + c) / 2.0, y + (sill + head) / 2.0
            if kind < 0:                       # (a window with nothing in it, to see and shoot out of)
                size = [c - a + 0.8, 0.5, t + 0.9] if along_x else [t + 0.9, 0.5, c - a + 0.8]
                b.box([mid, y + sill - 0.19, at] if along_x else [at, y + sill - 0.19, mid], size, TIMBER_DARK)
            elif kind:
                for face, o in ((out, 0.16), (-out, 0.16)):
                    p = [mid, cy, at + face * o] if along_x else [at + face * o, cy, mid]
                    turn = {(True, 1.0): "z+", (True, -1.0): "z-", (False, 1.0): "x+", (False, -1.0): "x-"}[(along_x, face)]
                    b.box(p, [c - a, head - sill, 0.3], GLASS_WARM, r=[0.0, TURN[turn], 0.0], decal="gt_win%d" % kind, material="neon")
                size = [c - a + 0.8, 0.5, t + 0.9] if along_x else [t + 0.9, 0.5, c - a + 0.8]
                b.box([mid, y + sill - 0.19, at] if along_x else [at, y + sill - 0.19, mid], size, TIMBER_DARK)
            else:
                size = [c - a, 0.4, t] if along_x else [t, 0.4, c - a]
                b.box([mid, y + 0.2, at] if along_x else [at, y + 0.2, mid], size, STONE_PALE)
                # (two rooms back to back have their frames in each other's walls)
                lap = 0.05 if out > 0.0 else 0.10
                for e in (a - 0.35 + lap, c + 0.35 - lap):
                    p = [e, y + head / 2.0, at + out * (t / 2.0 + 0.1)] if along_x else [at + out * (t / 2.0 + 0.1), y + head / 2.0, e]
                    b.box(p, [0.7, head, 0.5] if along_x else [0.5, head, 0.7], TIMBER_DARK)
                p = [mid, y + head + 0.35 - lap, at + out * (t / 2.0 + 0.1)] if along_x else [at + out * (t / 2.0 + 0.1), y + head + 0.35 - lap, mid]
                b.box(p, [c - a + 1.8, 0.7, 0.6] if along_x else [0.6, 0.7, c - a + 1.8], TIMBER_DARK)
        piece(cursor, hi, 0.0, h)
    for side in ("z-", "z+", "x-", "x+"):
        wall_of(side)
    if lid:
        slab(b, area, y + h + 0.8, 0.8, top)
        # a boarded ceiling
        n, m = max(1, int(round((x1 - x0) / 13.0))), max(1, int(round((z1 - z0) / 13.0)))
        for i in range(n):
            for j in range(m):
                a, c = x0 + t + (x1 - x0 - 2.0 * t) * i / n, x0 + t + (x1 - x0 - 2.0 * t) * (i + 1) / n
                e, g = z0 + t + (z1 - z0 - 2.0 * t) * j / m, z0 + t + (z1 - z0 - 2.0 * t) * (j + 1) / m
                _wrap(b.box([(a + c) / 2.0, y + h - 0.06, (e + g) / 2.0], [c - a, 0.12, g - e], "#c8a68c" if (i + j) % 2 else "#b8967e", decal="gt_planks",
                            collide=False))


def _table(b: ArenaArea, x: float, y: float, z: float, r: float = 2.0, colour: str = TIMBER) -> None:
    b.cyl([x, y + 2.3, z], [r * 2.0, 0.35, r * 2.0], colour)
    b.box([x, y + 1.1, z], [0.7, 2.2, 0.7], TIMBER_DARK)
    b.box([x, y + 0.15, z], [1.8, 0.3, 1.8], TIMBER_DARK, collide=False)


def _inn(b: ArenaArea, land: Ground) -> None:
    """The Bogie Man Inn: a tall bar with a fire that burns green, a piano
    nobody is playing, a stair up two walls to the top floor -- and a door
    in that, onto the bridge to the tree houses."""
    x0, x1, z0, z1 = INN
    y = PADS["inn"]
    wall = "#e0b8a0"
    # (the top floor's boards are the bar's ceiling, level with the bridge)
    top = HIGH_Y - y                       # 15
    _hall(b, INN, y, top - 0.8, "#a08ab8",
          {"z-": [(x0 + 15.0, x0 + 22.0, 9.4)], "x-": [(z0 + 2.2, z0 + 7.8, 9.0)]},
          {"z-": [(x0 + 4.0, x0 + 10.0, 3.0, 8.4, 1), (x1 - 11.0, x1 - 5.0, 3.0, 8.4, 3)], "x-": [(z0 + 9.4, z0 + 13.4, 3.0, 8.0, 2)],
           "x+": [(z0 + 9.0, z0 + 14.0, 3.0, 8.0, 5), (z0 + 22.0, z0 + 27.0, 3.0, 8.0, 1)]}, PLANK, lid=False)
    # the stair: east wall, a landing in the corner, then along the back
    fl = y + 0.4
    lx0, lx1, lz0 = x1 - 9.0, x1 - 1.4, z1 - 9.0
    _steps(b, "z", z1 - 21.0, lz0, lx0, lx1, fl, fl + 7.4, TIMBER, fl - 0.3)
    slab(b, rect(lx0, lx1, lz0, z1 - 1.4), fl + 7.4, 0.8, PLANK)
    b.box([lx0 + 0.5, (fl + fl + 6.6) / 2.0, lz0 + 0.5], [1.0, 6.6, 1.0], TIMBER_DARK)
    well = rect(x0 + 14.0, lx1, lz0, z1 - 1.4)
    _steps(b, "x", lx0, x0 + 14.6, lz0, z1 - 1.4, fl + 7.4, HIGH_Y, TIMBER, fl - 0.3)
    # the top floor, with the stairwell left open in it
    wz = lz0 - 4.6
    for r in (rect(x0, lx0, z0, lz0), rect(lx0, x1, z0, wz), rect(x0, x0 + 14.0, lz0, z1), rect(lx1, x1, wz, z1),
              rect(x0 + 14.0, lx1, z1 - 1.4, z1)):
        slab(b, r, HIGH_Y, 0.8, PLANK)
    for v, h in ((2.7, 0.4), (1.3, 0.3)):
        b.box([(x0 + 14.0 + lx0) / 2.0, HIGH_Y + v, lz0 - 0.2], [lx0 - x0 - 14.0, h, 0.4], TIMBER)
        b.box([lx0 - 0.2, HIGH_Y + v, (wz + lz0) / 2.0], [0.4, h, lz0 - wz], TIMBER)
        b.box([(lx0 + lx1) / 2.0, HIGH_Y + v, wz - 0.2], [lx1 - lx0, h, 0.4], TIMBER)
    for px, pz in ((x0 + 14.4, lz0 - 0.2), (x0 + 21.0, lz0 - 0.2), (lx0 - 0.2, lz0 - 0.2), (lx0 - 0.2, wz - 0.2), (lx1 - 0.6, wz - 0.2)):
        b.box([px, HIGH_Y + 1.6, pz], [0.6, 3.2, 0.6], TIMBER_DARK)
    bx = BRIDGE_X
    up = rect(x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 1.0)
    _hall(b, up, HIGH_Y - 0.4, 10.2, wall, {"z-": [(bx - 3.6, bx + 3.6, 9.2)]},
          {"z-": [(up[0] + 4.0, up[0] + 9.0, 3.0, 7.6, 4), (up[1] - 9.0, up[1] - 4.0, 3.0, 7.6, 2)],
           "x-": [(z0 + 6.0, z0 + 11.0, 3.0, 7.6, 1), (z0 + 24.0, z0 + 29.0, 3.0, 7.6, 3)],
           "x+": [(z0 + 6.0, z0 + 11.0, 3.0, 7.6, 5), (z0 + 24.0, z0 + 29.0, 3.0, 7.6, 1)],
           "z+": [(x0 + 5.0, x0 + 10.0, 3.0, 7.6, 2)]}, "", decal="gt_timber1")
    # the roof: two crooked gables crossing, a chimney like a bent finger
    cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    t = Turned(b, (cx, HIGH_Y + 10.6, cz), 0.0, 0.0, 0.03)
    _roof(t, x1 - x0 + 2.0, z1 - z0 + 2.0, 0.0, 14.0, ROOFS[1], along="u", over=2.0)
    g = Turned(b, (cx - 4.0, HIGH_Y + 10.4, cz - 10.0), 0.0, 0.0, -0.05)
    _roof(g, 17.0, 20.0, 0.0, 11.0, ROOFS[1], along="w", over=1.2)
    for q in range(4):
        g.box((0.0, 0.9 + q * 2.2, -11.36), (14.6 - q * 3.7, 2.2, 0.16), wall)
    _window(g.child(0.0, 0.0, -11.4, 0.0, math.pi, 0.0), 0.0, 3.4, 0.0, 3.2, 3.8, 3, tilt=0.04)
    _roof_core(b, rect(x0, x1, z0, z1), HIGH_Y + 10.6, 11.6, wall)
    c = Turned(b, (x1 - 7.0, HIGH_Y + 14.0, z1 - 9.0), 0.0, 0.0, 0.05)
    for ln, s in ((9.0, 3.6), (4.0, 3.2), (3.4, 2.8), (2.6, 2.6)):
        c.box((0.0, ln / 2.0, 0.0), (s, ln + 0.4, s), BRICK, decal="gt_brick", wrap=True)
        c = c.child(0.0, ln, 0.0, 0.05, 0.0, -0.17)
    c.box((0.0, 0.2, 0.0), (3.4, 0.6, 3.4), STONE_PALE)
    _rig("smoke", (*c.at(0.0, 1.0, 0.0), 1))
    # over the door
    b.box([x0 + 18.5, y + 11.7, z0 - 0.4], [19.0, 2.6, 0.5], CRIMSON, r=[0.0, math.pi, 0.0], decal=sign_decal("THE BOGIE MAN INN", CRIMSON, "#ffd86a", 7.3))
    b.box([x0 + 26.4, y + 9.8, z0 - 1.6], [0.36, 0.36, 3.4], IRON, material="metal")
    _rig("signs", (x0 + 26.4, y + 9.7, z0 - 2.0, math.pi, "BOGIE"))
    for lx in (x0 + 13.4, x0 + 23.6):
        b.box([lx, y + 8.6, z0 - 0.7], [0.3, 0.3, 1.4], IRON, material="metal", collide=False)
        _lantern(b, lx, y + 7.4, z0 - 1.1, size=0.6)
    # the bar, the fire, the piano, the tables
    b.box([x0 + 7.0, fl + 2.0, z1 - 12.0], [2.4, 4.0, 15.0], TIMBER, decal="gt_planks")
    b.box([x0 + 7.0, fl + 4.2, z1 - 12.0], [3.4, 0.5, 16.0], TIMBER_DARK)
    b.box([x0 + 2.2, fl + 5.0, z1 - 12.0], [1.4, 10.0, 15.0], TIMBER_DARK)
    for k in range(3):
        b.box([x0 + 3.0, fl + 4.6 + k * 2.4, z1 - 12.0], [1.4, 0.3, 14.0], TIMBER, collide=False)
        for q in range(7):
            b.box([x0 + 3.1, fl + 5.4 + k * 2.4, z1 - 17.6 + q * 1.9], [0.6, 1.2, 0.6], (SPECTRE, "#ff8a4a", "#b86ae8", "#ffd86a", "#5ac8ff")[(q + k * 2) % 5],
                  material="glass", collide=False)
    _rig("barkeep", (x0 + 4.9, fl, z1 - 12.0, math.pi / 2.0))
    b.box([x0 + 3.0, fl + 4.4, z0 + 19.0], [3.2, 8.8, 9.0], STONE_DARK, decal="gt_ashlar")
    b.box([x0 + 4.7, fl + 2.6, z0 + 19.0], [0.3, 4.6, 5.4], INK, collide=False)
    b.box([x0 + 4.8, fl + 6.0, z0 + 19.0], [1.8, 0.6, 10.0], TIMBER_DARK)
    _rig("flames", (x0 + 5.4, fl + 0.4, z0 + 19.0, 2.4))
    b.box([x1 - 4.2, fl + 2.2, z0 + 5.0], [4.4, 4.4, 2.4], TIMBER_DARK)
    b.box([x1 - 4.2, fl + 2.7, z0 + 6.7], [4.2, 0.4, 1.4], "#f2f2ff")
    _rig("piano", (x1 - 4.2, fl + 2.95, z0 + 6.9, 0.0))
    for k, (tx, tz) in enumerate(((x0 + 14.0, z0 + 12.0), (x0 + 24.0, z0 + 12.6), (x0 + 15.0, z0 + 21.0))):
        _table(b, tx, fl, tz)
        for a in (0.4, 2.5, 4.6):
            sx, sz = tx + math.cos(a + k) * 3.1, tz + math.sin(a + k) * 3.1
            b.box([sx, fl + 0.7, sz], [1.3, 1.4, 1.3], TIMBER)
        _rig("drinkers", (tx, fl, tz, k))
        _rig("candles", (tx, fl + 2.5, tz, 1))
    _hung((x0 + x1) / 2.0 - 3.0, HIGH_Y - 0.8, z0 + 16.0, 3.4, 3)
    _hung(x0 + 11.0, HIGH_Y - 0.8, z0 + 8.0, 2.4, 0)
    _hung(x1 - 14.0, HIGH_Y - 0.8, z0 + 8.0, 2.4, 0)
    for k in range(4):
        b.box([(x0 + x1) / 2.0, HIGH_Y - 1.2, z0 + 4.0 + k * 7.0], [x1 - x0 - 2.8, 0.8, 1.0], TIMBER_DARK)
    # upstairs: beds nobody has slept in, a chest, a long mirror
    for k, bz in enumerate((z0 + 7.0, z0 + 16.0)):
        b.box([x1 - 5.0, HIGH_Y + 0.9, bz], [8.0, 1.8, 4.6], TIMBER_DARK)
        b.box([x1 - 5.6, HIGH_Y + 2.0, bz], [6.4, 0.6, 4.2], (CRIMSON, MIDNIGHT)[k])
        b.box([x1 - 1.9, HIGH_Y + 2.3, bz], [1.6, 0.7, 3.0], "#f2f2ff")
        b.box([x1 - 0.9, HIGH_Y + 2.4, bz], [0.6, 4.8, 5.0], TIMBER_DARK)
    b.box([x0 + 2.4, HIGH_Y + 1.3, z0 + 20.0], [3.6, 2.6, 6.0], TIMBER, decal="gt_planks")
    b.box([x0 + 2.4, HIGH_Y + 2.7, z0 + 20.0], [3.9, 0.4, 6.3], BRASS, material="metal")
    _hung(cx - 6.0, HIGH_Y + 9.8, z0 + 9.0, 2.0, 0)
    _hung(cx + 8.0, HIGH_Y + 9.8, z0 + 20.0, 2.0, 2)
    _keep(x0 - 4.0, x1 + 4.0, z0 - 6.0, z1 + 5.0)
    b.mark("perch", x0 + 9.0, HIGH_Y, z0 + 5.0)


def _letter_office(b: ArenaArea, land: Ground) -> None:
    """The Dead Letter Office: a hundred years of post for people who had
    moved on, sorting itself."""
    x0, x1, z0, z1 = OFFICE
    y = PADS["office"]
    h = 13.0
    _hall(b, OFFICE, y, h, "#c04a5e", {"z-": [(x0 + 11.5, x0 + 18.5, 9.2)], "x+": [(z1 - 10.0, z1 - 4.0, 9.0)]},
          {"z-": [(x0 + 3.0, x0 + 8.6, 2.6, 8.6, 4), (x1 - 8.6, x1 - 3.0, 2.6, 8.6, 5)], "x-": [(z0 + 8.0, z0 + 13.0, 3.0, 8.4, 2)],
           "z+": [(x0 + 11.0, x0 + 19.0, 5.0, 10.6, 5)]}, PLANK, decal="gt_brick")
    t = Turned(b, ((x0 + x1) / 2.0, y + h + 0.8, (z0 + z1) / 2.0), 0.0, 0.0, -0.045)
    t.box((0.0, 3.2, 0.0), (x1 - x0 + 1.6, 6.4, z1 - z0 + 1.6), PLASTER[1], decal="gt_timber2", wrap=True)
    b.box([(x0 + x1) / 2.0, y + h + 0.8 + 3.0, (z0 + z1) / 2.0], [x1 - x0 - 1.0, 6.0, z1 - z0 - 1.0], PLASTER[1])
    for k in range(4):
        _window(t.child(0.0, 0.0, 0.0, 0.0, math.pi, 0.0), -10.0 + k * 6.7, 3.4, (z1 - z0 + 1.6) / 2.0, 3.0, 3.6, 1 + (k * 2) % 5, tilt=0.02)
    _roof(t, x1 - x0 + 1.6, z1 - z0 + 1.6, 6.4, 10.0, ROOFS[3], along="u", over=1.6)
    _roof_core(b, rect(x0 + 1.0, x1 - 1.0, z0 + 1.0, z1 - 1.0), y + h + 6.8, 8.6, PLASTER[1])
    c = t.child(-11.0, 8.0, 4.0, 0.0, 0.0, 0.10)
    for ln, s in ((7.0, 2.8), (3.0, 2.4), (2.6, 2.2)):
        c.box((0.0, ln / 2.0, 0.0), (s, ln + 0.3, s), BRICK, decal="gt_brick", wrap=True)
        c = c.child(0.0, ln, 0.0, 0.0, 0.0, 0.14)
    c.box((0.0, 0.2, 0.0), (2.8, 0.5, 2.8), STONE_PALE)
    # a paper owl of a post box by the door, and the name
    b.box([x0 + 15.0, y + 11.0, z0 - 0.3], [19.0, 2.2, 0.5], CREAM, r=[0.0, math.pi, 0.0], decal=sign_decal("DEAD LETTER OFFICE", CREAM, CRIMSON, 8.6))
    b.cyl([x0 + 9.8, y + 2.4, z0 - 1.8], [2.2, 4.8, 2.2], CRIMSON)
    b.cyl([x0 + 9.8, y + 5.0, z0 - 1.8], [2.7, 0.5, 2.7], CRIMSON)
    b.box([x0 + 9.8, y + 3.9, z0 - 2.92], [1.3, 0.3, 0.14], INK, collide=False)
    # inside: pigeonholes to the ceiling, the counter, scales, sacks
    fl = y + 0.4
    for a, c2, at in ((x0 + 2.0, x0 + 10.6, z1 - 2.3), (x1 - 10.6, x1 - 2.0, z1 - 2.3)):
        b.box([(a + c2) / 2.0, fl + 5.2, at], [c2 - a, 10.4, 1.6], TIMBER, r=[0.0, math.pi, 0.0], decal="gt_holes")
    b.box([x0 + 2.3, fl + 5.2, z1 - 7.6], [1.6, 10.4, 8.6], TIMBER, collide=True)
    b.box([x0 + 3.14, fl + 5.2, z1 - 7.6], [8.4, 10.2, 0.1], TIMBER, r=[0.0, math.pi / 2.0, 0.0], decal="gt_holes", collide=False)
    b.box([x0 + 12.0, fl + 1.9, z0 + 13.6], [15.0, 3.8, 2.4], TIMBER, decal="gt_planks")
    b.box([x0 + 12.0, fl + 4.0, z0 + 13.6], [16.0, 0.5, 3.4], TIMBER_DARK)
    b.box([x0 + 7.4, fl + 4.9, z0 + 13.6], [1.8, 1.4, 1.4], BRASS, material="metal")
    b.box([x0 + 15.6, fl + 4.6, z0 + 13.6], [2.4, 0.8, 1.8], "#f6ecd2")
    for k, (sx, sz, sh) in enumerate(((x1 - 4.6, z0 + 5.0, 3.4), (x1 - 4.2, z0 + 9.0, 2.6), (x1 - 8.4, z0 + 4.4, 2.4))):
        b.box([sx, fl + sh / 2.0, sz], [3.2, sh, 3.0], ("#c8a878", "#b8986a", "#d8b88a")[k])
        b.box([sx, fl + sh + 0.3, sz], [2.0, 0.7, 1.9], "#8a6a4a")
    _rig("letters", ((x0 + x1) / 2.0 + 1.0, fl + 7.6, (z0 + z1) / 2.0 - 2.0, 6.4))
    _rig("clerk", (x0 + 12.0, fl, z0 + 16.6, math.pi))
    _hung((x0 + x1) / 2.0, y + h, z0 + 7.0, 2.4, 0)
    _keep(x0 - 3.0, x1 + 3.0, z0 - 5.0, z1 + 4.0)


def _green(b: ArenaArea, rng: random.Random, land: Ground) -> None:
    """The green: a pump that weeps, the stocks, a duck pond with nobody's
    reflection in it, a signpost to everywhere you cannot get to."""
    y = PADS["green"]
    # the pond, in a kerb of stones
    px, pz = -226.0, 194.0
    b.box([px, y + 0.2, pz], [16.0, 0.4, 11.0], "#0e1c48", collide=False)
    b.box([px, y + 0.42, pz], [15.4, 0.06, 10.4], "#3a6ab8", collide=False, material="glass", alpha=0.7)
    for k in range(18):
        a = k * math.tau / 18.0
        cx, cz = px + math.cos(a) * 8.6, pz + math.sin(a) * 6.2
        s = 1.6 + (k * 7 % 5) * 0.22
        b.box([cx, y + 0.45, cz], [s, 0.9 + (k % 3) * 0.2, s], (STONE, STONE_DARK, STONE_PALE)[k % 3])
    _rig("ducks", (px, y + 0.5, pz, 5.0))
    # the pump, the stocks, the signpost
    x, z = -206.0, 194.0
    b.box([x, y + 0.4, z], [4.4, 0.8, 4.4], STONE)
    b.box([x, y + 2.8, z], [1.4, 4.4, 1.4], IRON, material="metal")
    b.box([x, y + 5.3, z], [1.9, 0.7, 1.9], IRON, material="metal")
    b.box([x, y + 4.0, z + 1.2], [0.4, 0.4, 1.4], IRON, material="metal", collide=False)
    b.box([x, y + 1.4, z + 2.8], [2.0, 1.4, 1.6], TIMBER)
    b.box([x - 1.2, y + 4.4, z], [0.3, 0.3, 2.8], IRON, material="metal", r=[0.5, 0.0, 0.0], collide=False)
    x, z = -248.0, 208.0
    for s in (-1.0, 1.0):
        b.box([x + s * 3.0, y + 2.6, z], [0.9, 5.2, 0.9], TIMBER_DARK)
    b.box([x, y + 3.6, z], [6.4, 2.6, 0.6], TIMBER, decal="gt_boards")
    for u in (-1.9, 0.0, 1.9):
        for dz in (-0.33, 0.33):
            b.cyl([x + u, y + 3.6, z + dz], [1.3 if u == 0.0 else 0.8, 0.06, 1.3 if u == 0.0 else 0.8], INK, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    _finger_post(b, -214.0, 174.0, land.height(-214.0, 174.0), (("NOWHERE", 0.3), ("YONDER 3 1/2", 2.0), ("BACK AGAIN", 3.7)))
    _keep(px - 11.0, px + 11.0, pz - 9.0, pz + 9.0)
    _keep(-210.0, -202.0, 190.0, 200.0)
    _keep(-253.0, -243.0, 205.0, 211.0)


def _finger_post(b: ArenaArea, x: float, z: float, y: float, fingers) -> None:
    b.box([x, y + 0.4, z], [2.0, 0.8, 2.0], STONE_DARK)
    b.box([x, y + 5.0, z], [0.7, 10.0, 0.7], TIMBER_DARK)
    for k, (text, yaw) in enumerate(fingers):
        t = Turned(b, (x, y + 9.2 - k * 1.5, z), 0.0, yaw, 0.05 if k % 2 else -0.06)
        t.box((2.9, 0.0, 0.0), (5.4, 1.3, 0.24), CREAM)
        for s in (-1.0, 1.0):
            t.box((2.9, 0.0, s * 0.14), (5.4, 1.3, 0.04), CREAM, ry=0.0 if s > 0 else math.pi, decal=sign_decal(text, CREAM, INK, 4.2))
        t.box((5.8, 0.0, 0.0), (0.92, 0.92, 0.24), CREAM, rz=0.785)
    b.box([x, y + 10.4, z], [1.1, 0.8, 1.1], BRASS, material="metal")
    _keep(x, x, z, z, 2.0)


def _chapel(b: ArenaArea, land: Ground) -> None:
    """St. Elsewhere's, on its knoll above the street: a little stone nave
    with coloured windows, pews, a steeple with a bend in it."""
    cx, cz = CHAPEL
    y = PADS["chapel"]
    area = rect(cx - 11.0, cx + 11.0, cz - 13.0, cz + 15.0)
    x0, x1, z0, z1 = area
    h = 12.0
    _hall(b, area, y, h, "#a8a0d0", {"z-": [(cx - 3.2, cx + 3.2, 9.0)], "x+": [(z1 - 9.0, z1 - 3.4, 9.0)]}, {}, FLAG, boards="gt_tile")
    for s, side in ((-1.0, "x-"), (1.0, "x+")):
        for k in range(3 if s < 0 else 2):
            wz = z0 + 5.6 + k * 8.4
            for o, f in ((x0 if s < 0 else x1, side), (x0 + 1.4 if s < 0 else x1 - 1.4, "x+" if s < 0 else "x-")):
                _panel(b, o, y + 6.2, wz, 4.4, 9.0, "gt_lancet%d" % (1 + k % 2), f, INK, 0.1, material="neon")
    t = Turned(b, (cx, y + h + 0.8, (z0 + z1) / 2.0), 0.0, 0.0, 0.02)
    _roof(t, x1 - x0, z1 - z0, 0.0, 12.0, SLATE, along="w", over=1.4)
    _roof_core(b, rect(x0 + 0.6, x1 - 0.6, z0 + 0.6, z1 - 0.6), y + h + 0.8, 10.4, STONE_DARK, along="z")
    for q in range(4):
        t.box((0.0, 1.0 + q * 2.4, -(z1 - z0) / 2.0 - 1.46), (17.6 - q * 4.4, 2.4, 0.14), "#a8a0d0")
    t.box((0.0, 4.8, -(z1 - z0) / 2.0 - 1.56), (6.4, 6.4, 0.1), "#ffffff", ry=math.pi, decal="gt_rose1", alpha=-1.0, material="neon")
    # the steeple: straight as far as the bell, and then it thinks better of it
    # (you go in through the foot of it)
    for s in (-1.0, 1.0):
        _ashlar(b, min(cx + s * 3.2, cx + s * 5.8), max(cx + s * 3.2, cx + s * 5.8), y, y + 9.6, z0 - 8.6, z0, "#a8a0d0", tile=10.0)
        b.box([cx + s * 6.5, y + 3.0, z0 - 7.4], [1.4, 6.0, 2.0], STONE)
    _ashlar(b, cx - 5.8, cx + 5.8, y + 9.6, y + 25.0, z0 - 8.6, z0, "#a8a0d0", tile=10.0)
    b.box([cx, y + 0.2, z0 - 4.3], [6.4, 0.4, 8.6], STONE_PALE)
    b.box([cx, y + 25.4, z0 - 4.3], [12.8, 0.8, 9.8], STONE_PALE)
    _panel(b, cx, y + 17.0, z0 - 8.6, 4.0, 9.0, "gt_lancet2", "z-", INK, 0.1, material="neon")
    for s in (-1.0, 1.0):
        for q in (-1.0, 1.0):
            b.box([cx + s * 3.8, y + 28.6, z0 - 4.3 + q * 3.5], [1.4, 5.8, 1.4], STONE)
    _rig("bells", (cx, y + 30.4, z0 - 4.3, 3.0))
    b.box([cx, y + 31.8, z0 - 4.3], [10.0, 0.8, 9.6], STONE_PALE)
    c = Turned(b, (cx, y + 32.2, z0 - 4.3))
    for k in range(7):
        s = 8.4 - k * 1.12
        c.box((0.0, 1.5, 0.0), (s, 3.2, s * 0.96), SLATE if k % 2 else SLATE_DARK, decal="gt_shingle", wrap=True)
        c = c.child(0.0, 2.9, 0.0, -0.02, 0.0, 0.055 if k < 2 else 0.13)
    c.box((0.0, 1.0, 0.0), (0.3, 2.4, 0.3), BRASS, material="metal")
    _rig("vane", (*c.at(0.0, 2.2, 0.0), 0))
    fl = y + 0.4
    for k in range(4):
        for s in (-1.0, 1.0):
            b.box([cx + s * 5.6, fl + 1.1, z0 + 7.5 + k * 3.8], [6.6, 0.4, 1.6], TIMBER)
            b.box([cx + s * 5.6, fl + 2.1, z0 + 6.6 + k * 3.8], [6.6, 2.2, 0.4], TIMBER)
    b.box([cx, fl + 0.4, z1 - 4.4], [12.0, 0.8, 5.4], FLAG_DARK)
    b.box([cx, fl + 2.4, z1 - 3.6], [5.0, 3.4, 1.8], STONE_PALE)
    _rig("candles", (cx - 1.4, fl + 4.1, z1 - 3.6, 3))
    _rig("candles", (cx + 1.4, fl + 4.1, z1 - 3.6, 3))
    _rig("choir", (cx, fl + 0.8, z1 - 4.4, math.pi))
    _panel(b, cx, y + 7.6, z1 - 1.4, 8.0, 8.0, "gt_rose2", "z-", INK, 0.1, material="neon")
    _hung(cx, y + h, z0 + 13.0, 2.6, 0)
    _keep(x0 - 3.0, x1 + 3.0, z0 - 12.0, z1 + 3.0)


def _market(b: ArenaArea, rng: random.Random, land: Ground) -> None:
    """The midnight market, on the street's north side: what nobody else
    would buy."""
    for k, (x, z, colour, goods) in enumerate(((-212.0, 78.0, CRIMSON, "BOTTLED DARK"), (-198.0, 78.0, "#6a4ab0", "2ND HAND SHROUDS"))):
        y = max(land.height(x + dx, z + dz) for dx in (-4.0, 4.0) for dz in (-3.0, 3.0))
        for u in (-4.6, 4.6):
            for w in (-2.4, 2.4):
                lo = land.height(x + u, z + w) - 0.3
                b.box([x + u, (lo + y + 8.6) / 2.0, z + w], [0.5, y + 8.6 - lo, 0.5], TIMBER_DARK)
        lo = min(land.height(x + dx, z + 1.0) for dx in (-4.0, 0.0, 4.0)) - 0.3
        b.box([x, (lo + y + 3.4) / 2.0, z + 0.9], [8.6, y + 3.4 - lo, 2.4], TIMBER, decal="gt_boards")
        for q in range(4):
            b.box([x - 4.4 + q * 2.94, y + 9.4, z], [2.92, 0.3, 7.6], colour if q % 2 else CREAM, r=[0.16, 0.0, 0.0], collide=False)
        b.box([x, y + 8.4, z + 2.76], [9.6, 1.3, 0.3], CREAM, decal=sign_decal(goods, CREAM, INK, 7.4), collide=False)
        for q in range(6):
            b.box([x - 3.4 + q * 1.35, y + 4.0, z + 1.0], [0.8, 1.2, 0.8], (SPECTRE, "#8a5ae8", "#ff8a4a")[q % 3], material="neon" if k == 0 else "", collide=False)
        _rig("trader", (x, max(land.height(x, z - 1.4), y - 0.5), z - 1.4, 0.0, k))
        _hung(x + 3.0, y + 8.6, z + 2.2, 1.2, 1 if k else 2)
        _keep(x - 6.0, x + 6.0, z - 5.0, z + 5.0)


# ================================================================ the crags
def _crag_frame(b: ArenaArea, s: float, along: float, out: float) -> Turned:
    """A frame on the line in the middle of a tunnel's mouth, ``along`` it
    from the middle, looking out (``out`` -1 west, 1 east): u to the right
    of somebody facing it, w toward them."""
    x, z = CRAG[0] + CRAG_T[0] * along, s * (CRAG[1] + CRAG_T[1] * along)
    y = NEAR_A(x, -abs(z))[1]
    yaw = math.atan2(out * CRAG_T[0], out * s * CRAG_T[1])
    return Turned(b, (x, y, z), 0.0, yaw, 0.0)


def _cores(t: Turned, spots: Sequence[Tuple[float, float]], v0: float, v1: float, size: float) -> None:
    """Something square and solid, out of sight, inside what is turned."""
    for u, w in spots:
        x, y, z = t.at(u, (v0 + v1) / 2.0, w)
        t.b.box([x, y, z], [size, v1 - v0, size], ROCK, alpha=0.0)


def _mouth(t: Turned, half: float, spring: float, stone: str, pale: str, wide: float = 16.0, tall: float = 19.0) -> None:
    """A dressed stone arch over a tunnel's mouth, in ``t``'s frame."""
    curve, apex = _arch(half, 0.34)
    n = 7
    for s in (-1.0, 1.0):
        t.box((s * (half + wide) / 2.0, tall / 2.0 - 0.6, 0.0), (wide - half, tall + 1.2, 2.4), stone, decal="gt_ashlar", wrap=True)
        t.box((s * (half + 0.5), spring / 2.0 - 0.6, 0.5), (1.8, spring + 1.2, 2.8), pale)
        cw = half / 6.0
        for k in range(6):
            ua, ub = k * cw, (k + 1) * cw
            low = spring + curve(ua)
            if tall - low > 0.1:
                t.box((s * (ua + ub) / 2.0, (low + tall) / 2.0, 0.0), (cw, tall - low, 2.4), stone)
        radius = 1.34 * half
        for k in range(n):
            th = math.acos(0.34 / 1.34) * (k + 0.5) / n
            rr = radius + 0.55
            t.box((s * (rr * math.cos(th) - 0.34 * half), spring + rr * math.sin(th), 0.7), (1.6, 1.32 * rr / n, 2.6), pale if k % 2 else stone,
                  rz=s * th)
    t.box((0.0, tall + 0.5, 0.2), (2.0 * wide + 1.4, 1.2, 3.4), pale)
    _cores(t, [(s * (half + 1.6 + k * 2.7), 0.0) for s in (-1.0, 1.0) for k in range(int((wide - half) / 2.7))], 0.0, tall, 2.4)


@_section
def _crags(b: ArenaArea, rng: random.Random, land: Ground) -> None:
    """The two crags the lines go through on their way up out of the hollow.
    The northern one has a face.  The southern one has a street on it."""
    for s in (-1.0, 1.0):
        # the way out on the far side is an honest arch on both
        t = _crag_frame(b, s, CRAG_HALF + 1.6, 1.0)
        _mouth(t, 8.8, 4.2, STONE_DARK, STONE_PALE, wide=15.0, tall=17.4)
        # inside: ribs of stone, a lantern either side on each
        for along in (-11.0, 0.0, 11.0):
            r = _crag_frame(b, s, along, -1.0)
            up = CRAG_CEIL - r.o[1]
            for u in (-1.0, 1.0):
                r.box((u * 8.2, up / 2.0 - 1.0, 0.0), (1.0, up + 2.0, 1.6), STONE_DARK)
                r.box((u * 6.7, up - 2.0, 0.0), (1.0, 4.8, 1.4), STONE_DARK, rz=u * 0.85)
                x, y, z = r.at(u * 7.2, 9.0, 0.0)
                _lantern(b, x, y, z, size=0.8)
                r.box((u * 7.6, 10.4, 0.0), (1.4, 0.3, 0.3), IRON, material="metal")
            r.box((0.0, up - 0.35, 0.0), (13.0, 0.7, 1.4), STONE_DARK)
        # the steps up onto the crag, from the abbey's side
        y0 = land.height(-86.0, s * 114.0)
        _steps(b, "x", -87.0, -107.0, min(s * 110.1, s * 117.9), max(s * 110.1, s * 117.9), y0 + 0.05, CRAG_TOP + 0.05, STONE, y0 - 3.0, edge=STONE_PALE)
        _keep(-112.0, -82.0, s * 106.0, s * 122.0)
        _keep(-150.0, -104.0, s * 74.0, s * 104.0)
        b.mark("perch", -118.0, CRAG_TOP, s * 104.0)
    _maw(b, land)
    _tunnel_row(b, rng, land)


def _maw(b: ArenaArea, land: Ground) -> None:
    """The Maw: whoever cut the northern tunnel was good with a chisel and
    had not been well."""
    t = _crag_frame(b, -1.0, -CRAG_HALF - 2.2, -1.0)
    skin, dark, pale = "#8480b4", "#5a5688", "#a8a4d4"
    # the cheeks either side of the way in, and the lip over it
    for s in (-1.0, 1.0):
        t.box((s * 13.4, 9.0, 0.0), (8.6, 20.0, 5.0), skin, decal="gt_ashlar", wrap=True)
        t.box((s * 11.0, 17.0, 0.6), (5.0, 7.0, 5.4), pale, rz=s * 0.5)
        t.box((s * 18.6, 12.0, -1.2), (4.4, 17.0, 5.0), dark, rz=-s * 0.12)
        t.box((s * 20.4, 25.0, -2.4), (3.6, 10.0, 6.0), skin, rz=-s * 0.30, ry=s * 0.4)       # an ear
        t.box((s * 20.8, 25.0, -0.6), (1.6, 7.0, 4.0), dark, rz=-s * 0.30, ry=s * 0.4)
        # the eyes: sockets, and what is in them (which looks at you)
        t.box((s * 8.2, 28.2, 1.2), (11.0, 8.4, 4.0), dark)
        x, y, z = t.at(s * 8.2, 27.6, 3.3)
        _rig("maw", (x, y, z, math.atan2(-CRAG_T[0], CRAG_T[1]), s))
        t.box((s * 8.4, 33.0, 3.0), (13.0, 3.4, 5.4), pale, rz=s * 0.30)                      # a brow
        t.box((s * 8.4, 23.6, 2.6), (11.4, 1.8, 4.4), skin, rz=-s * 0.10)
        # what is left of its lower teeth, beside the track
        for k, (u, w, h) in enumerate(((9.6, 3.6, 4.2), (11.8, 4.2, 3.0))):
            x, y, z = t.at(s * u, 0.0, w)
            b.box([x, y + h / 2.0 - 0.5, z], [2.0, h + 1.0, 2.0], "#e8e2f6")
            b.box([x, y + h + 0.3, z], [1.2, 0.8, 1.2], "#e8e2f6")
    t.box((0.0, 21.6, 0.4), (25.0, 4.6, 5.6), skin, decal="gt_ashlar", wrap=True)
    t.box((0.0, 19.6, 1.4), (21.0, 1.2, 5.0), "#c04a6a")
    for k in range(7):
        u = (k - 3) * 2.9
        ln = (2.8, 3.7, 3.2, 2.5, 3.4, 3.9, 2.7)[k]
        t.box((u, 19.4 - ln / 2.0, 2.8), (2.3, ln, 1.8), "#e8e2f6")
        t.box((u, 19.4 - ln - 0.3, 2.8), (1.4, 0.9, 1.2), "#e8e2f6")
    # the nose
    t.box((0.0, 26.6, 4.6), (6.6, 6.4, 5.6), pale, rx=-0.16)
    t.box((0.0, 31.4, 3.4), (4.2, 6.0, 3.4), skin, rx=-0.12)
    for s in (-1.0, 1.0):
        t.box((s * 1.7, 24.2, 7.0), (1.7, 1.5, 0.9), INK)
    t.box((0.0, 37.4, -1.0), (30.0, 6.0, 5.4), skin, decal="gt_ashlar", wrap=True)
    for k in range(5):
        t.box(((k - 2) * 6.0, 41.4 + (2.2 if k % 2 == 0 else 0.4), -2.0), (3.4, 6.0, 3.4), dark if k % 2 else skin, rz=(k - 2) * -0.14)
    _cores(t, [(s * u, w) for s in (-1.0, 1.0) for u in (10.6, 13.4, 16.4) for w in (0.0,)], -0.6, 19.0, 4.2)
    x, y, z = t.at(0.0, 17.0, 5.0)
    _rig("breath", (x, t.o[1] + 5.0, z, math.atan2(-CRAG_T[0], CRAG_T[1])))
    # ivy, and a notice
    for s in (-1.0, 1.0):
        t.box((s * 14.0, 13.0, 2.62), (7.0, 10.0, 0.06), "#ffffff", decal="gt_ivy", alpha=-1.0)
    x, y, z = t.at(15.4, 0.0, 4.6)
    b.box([x, y + 2.6, z], [0.6, 6.2, 0.6], TIMBER_DARK)
    g = Turned(b, (x, y + 5.8, z), 0.0, math.atan2(-CRAG_T[0], CRAG_T[1]) + 0.1, 0.05)
    g.box((0.0, 0.0, 0.4), (6.0, 2.6, 0.3), CREAM, decal=sign_decal("DO NOT FEED THE TUNNEL", CREAM, CRIMSON, 2.3))
    b.landmark(-142.0, -101.0, "the Maw")


def _tunnel_row(b: ArenaArea, rng: random.Random, land: Ground) -> None:
    """Tunnel Row: the arch over the bottom of the High Street, and the
    three houses that would not move when the railway came."""
    t = _crag_frame(b, 1.0, -CRAG_HALF - 1.6, -1.0)
    _mouth(t, 8.8, 5.0, "#8a6a7a", STONE_PALE, wide=17.0, tall=20.6)
    for s in (-1.0, 1.0):
        t.box((s * 14.6, 14.0, 1.3), (4.6, 5.0, 0.3), TIMBER_DARK)
        t.box((s * 14.6, 14.0, 1.48), (3.8, 4.2, 0.2), GLASS_WARM, decal="gt_win%d" % (2 if s < 0 else 3), material="neon")
        x, y, z = t.at(s * 10.4, 10.6, 2.6)
        _lantern(b, x, y, z, size=0.9)
        t.box((s * 10.4, 12.2, 1.9), (0.3, 0.3, 2.2), IRON, material="metal")
    t.box((0.0, 19.3, 1.5), (17.0, 2.6, 0.5), CREAM, decal=sign_decal("TUNNEL ROW -- MIND YOUR HAT", CREAM, INK, 6.5))
    for k, (x, z, w, d, facing, storeys) in enumerate(((-144.0, 84.0, 13.0, 12.0, "x-", 2), (-133.0, 98.0, 13.0, 13.0, "x-", 3),
                                                       (-122.0, 111.0, 12.0, 12.0, "x-", 2))):
        y = CRAG_TOP
        _crooked(b, x, y, z, w, d, facing, PLASTER[(k * 2 + 1) % 5], ROOFS[(k + 2) % 5], 40 + k, storeys=storeys)
        # props under whatever of it hangs over the edge
        for dz in (-3.6, 0.0, 3.6):
            t2 = Turned(b, (x - d / 2.0 - 0.6, y - 0.4, z + dz), 0.0, 0.0, 0.62)
            t2.box((0.0, -3.4, 0.0), (0.8, 7.0, 0.8), TIMBER_DARK)
    b.landmark(-134.0, 96.0, "Tunnel Row")


@_paints
def _paint_crags(x: float, z: float, h: float, n: float, fine: float) -> Optional[str]:
    s, q = _in_crag(x, z)
    if abs(s) > CRAG_HALF or abs(q) > 46.0 or h < 27.0:
        return None
    if z > 0.0 and abs(q) < 26.0:
        return _check(x, z, COBBLE, COBBLE_DARK)
    return "#7470a4" if fine > 0.1 else (ROCK if fine > -0.5 else MOSS)


# ================================================================ the wood
DECKS = (rect(-248.0, -224.0, -74.0, -50.0), rect(-262.0, -222.0, -14.0, 14.0), rect(-248.0, -224.0, 50.0, 74.0),
         rect(-190.0, -162.0, -13.0, 21.0))


@_paints
def _paint_wood(x: float, z: float, h: float, n: float, fine: float) -> Optional[str]:
    if not (-314.0 < x < -112.0 and abs(z) < 92.0) or h > 20.0:
        return None
    if abs(z + 2.5 * math.sin(x / 17.0)) < 4.4:
        return _check(x, z, PATH, PATH_DARK)
    # under every giant, its own leaves
    for gx, gz, r, _t, hue, _f, _d in GIANTS:
        d = math.hypot(_coarse(x) - gx, _coarse(z) - gz)
        if d < 22.0 and fine > -0.35:
            litter = {"orange": LITTER, "gold": LITTER_GOLD, "plum": LITTER_PLUM, "crimson": "#a83a50", "teal": "#2f9a98"}[hue]
            return litter if d < 14.0 else _mix(litter, MOSS_DEEP, 0.45)
    return None


def _giant(b: ArenaArea, land: Ground, k: int) -> None:
    """One of the Wraithwood's old ones: roots like knuckles, a trunk that
    has turned round to look at something, boughs with fingers on -- and in
    the trunk, lit from inside, a face (the client's: it watches you)."""
    x, z, r, tall, hue, face, deck = GIANTS[k]
    rng = random.Random(900 + k)
    y = land.low(rect(x - r, x + r, z - r, z + r)) - 0.4
    leaves = LEAVES[hue]
    b.box([x, y + tall * 0.40, z], [r * 0.76, tall * 0.80, r * 0.76], BARK_DARK)
    fy = 4.4
    n = 8
    lean = (rng.uniform(-1.0, 1.0) * 0.14, rng.uniform(-1.0, 1.0) * 0.14)
    seg = tall * 0.80 / n
    for q in range(n):
        w = r * (1.24 - 0.62 * q / n)
        cx, cz = x + lean[0] * q * r * 0.10, z + lean[1] * q * r * 0.10
        if q == 1:
            _wrap(b.cyl([x, y + fy + 4.6, z], [r * 1.24, 9.4, r * 1.24], BARK, decal="gt_bark"))
            continue
        b.box([cx, y + (q + 0.5) * seg, cz], [w, seg + 1.0, w * 0.96], BARK if q % 2 else BARK_PALE, r=[0.0, face + q * 0.24, 0.0021],
              collide=False, decal="gt_bark")["dw"] = 1
    # the knuckles: a root over the ground, a square block inside each
    for q in range(6):
        a = face + 0.5 + q * math.tau / 6.0 + rng.uniform(-0.2, 0.2)
        p = (x + math.sin(a) * r * 0.42, y + 3.6, z + math.cos(a) * r * 0.42)
        p = _limb(b, p, a, -0.42, r * 0.52, r * 0.26, BARK_PALE if q % 2 else BARK, "gt_bark")
        p = _limb(b, p, a + rng.uniform(-0.5, 0.5), -0.20, r * 0.42, r * 0.17, BARK)
        bx, bz = x + math.sin(a) * r * 0.70, z + math.cos(a) * r * 0.70
        b.box([bx, y + 1.2, bz], [r * 0.17, 2.4, r * 0.17], BARK_DARK)
    # the boughs, each forking, each fork ending in leaves
    first = (HIGH_Y + 11.0 - y) if deck else tall * 0.42
    ends = []
    for q in range(6):
        a = face + 0.9 + q * math.tau / 6.0 + rng.uniform(-0.3, 0.3)
        v = first + (tall * 0.80 - first) * (q % 3) / 2.6
        p = (x + math.sin(a) * r * 0.30, y + v, z + math.cos(a) * r * 0.30)
        p = _limb(b, p, a, rng.uniform(0.25, 0.65), tall * 0.17, r * 0.26, BARK, "gt_bark")
        for s in (-1.0, 1.0):
            e = _limb(b, p, a + s * rng.uniform(0.35, 0.8), rng.uniform(0.05, 0.7), tall * rng.uniform(0.11, 0.17), r * 0.13, BARK_DARK)
            ends.append(e)
        if q % 2 == 0:
            _hung(p[0], p[1] - 0.5, p[2], rng.uniform(3.0, 9.0), (q // 2 + k) % 4)
    ends.append((x + lean[0] * r, y + tall * 0.86, z + lean[1] * r))
    for q, (ex, ey, ez) in enumerate(ends):
        s = rng.uniform(0.85, 1.25) * tall / 56.0
        for j, (dx, dy, dz, w, h) in enumerate(((0.0, 1.0, 0.0, 13.0, 5.6), (3.4, 3.8, -2.2, 9.0, 4.6))):
            b.box([ex + dx * s, ey + dy * s, ez + dz * s], [w * s, h * s, w * s * 0.9], leaves[(q + j) % 3],
                  r=[rng.uniform(-0.08, 0.08), rng.uniform(0.0, 1.5), rng.uniform(-0.10, 0.10)], collide=False, decal="gt_leaf")["dw"] = 1
    _rig("faces", (x, y + fy + 4.6, z, r * 0.62, face, k))
    _keep(x, x, z, z, r * 0.9 + 1.0)


@_section
def _wood(b: ArenaArea, rng: random.Random, land: Ground) -> None:
    """The Wraithwood: ten old trees with their lanterns lit, the houses in
    four of them, and the bridges from the hill of tombs clean over both
    lines to the top floor of the inn."""
    for k in range(len(GIANTS)):
        _giant(b, land, k)
    y = HIGH_Y
    for k, deck in enumerate(DECKS):
        x0, x1, z0, z1 = deck
        gx, gz, r = GIANTS[k][0], GIANTS[k][1], GIANTS[k][2]
        hole = rect(gx - r * 0.38, gx + r * 0.38, gz - r * 0.38, gz + r * 0.38)
        for (a0, a1, c0, c1) in carve(deck, [hole]):
            n, m = max(1, int(round((a1 - a0) / 10.0))), max(1, int(round((c1 - c0) / 10.0)))
            for i in range(n):
                for j in range(m):
                    p0, p1 = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
                    q0, q1 = c0 + (c1 - c0) * j / m, c0 + (c1 - c0) * (j + 1) / m
                    _wrap(b.box([(p0 + p1) / 2.0, y - 0.4, (q0 + q1) / 2.0], [p1 - p0, 0.8, q1 - q0], PLANK if (i + j) % 2 else _mix(PLANK, TIMBER, 0.2),
                                decal="gt_boards"))
        cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
        for zz in (z0 + 0.5, z1 - 0.5):
            b.box([cx, y - 1.2, zz], [x1 - x0 + 0.6, 0.8, 1.0], TIMBER_DARK)
        for xx in (x0 + 0.5, x1 - 0.5):
            b.box([xx, y - 1.2, cz], [1.0, 0.8, z1 - z0 - 2.0], TIMBER_DARK)
        for sx in (-1.0, 1.0):
            for sz in (-1.0, 1.0):
                _rod(b, (gx + sx * r * 0.36, y - 11.0, gz + sz * r * 0.36), (cx + sx * (x1 - x0) * 0.42, y - 1.4, cz + sz * (z1 - z0) * 0.42), 0.9, TIMBER)
    # the rails: rope between posts, a gap where a bridge or a stair comes in
    def rail(xa: float, za: float, xb: float, zb: float) -> None:
        ln = math.hypot(xb - xa, zb - za)
        n = max(1, int(round(ln / 5.0)))
        for i in range(n + 1):
            px, pz = xa + (xb - xa) * i / n, za + (zb - za) * i / n
            b.box([px, y + 1.6, pz], [0.6, 3.2, 0.6], TIMBER_DARK)
            if i < n:
                qx, qz = xa + (xb - xa) * (i + 1) / n, za + (zb - za) * (i + 1) / n
                for v in (2.8, 1.5):
                    mid = ((px + qx) / 2.0, y + v - 0.35, (pz + qz) / 2.0)
                    _rod(b, (px, y + v, pz), mid, 0.22, "#c8b48a")
                    _rod(b, mid, (qx, y + v, qz), 0.22, "#c8b48a")
    bx = BRIDGE_X
    for (x0, x1, z0, z1), gaps in ((DECKS[0], "ns"), (DECKS[2], "ns")):
        for zz in (z0 + 0.4, z1 - 0.4):
            rail(x0 + 0.4, zz, bx - 3.9, zz)
            rail(bx + 3.9, zz, x1 - 0.4, zz)
        rail(x0 + 0.4, z0 + 0.4, x0 + 0.4, z1 - 0.4)
        rail(x1 - 0.4, z0 + 0.4, x1 - 0.4, z1 - 0.4)
    x0, x1, z0, z1 = DECKS[1]
    for zz in (z0 + 0.4, z1 - 0.4):
        rail(x0 + 0.4, zz, bx - 3.9, zz)
        rail(bx + 3.9, zz, x1 - 0.4, zz)
    rail(x0 + 0.4, z0 + 0.4, x0 + 0.4, z1 - 0.4)
    rail(x1 - 0.4, z0 + 0.4, x1 - 0.4, -3.9)
    rail(x1 - 0.4, 3.9, x1 - 0.4, z1 - 0.4)
    x0, x1, z0, z1 = DECKS[3]
    rail(x0 + 0.4, z0 + 0.4, x1 - 0.4, z0 + 0.4)
    rail(x0 + 0.4, z1 - 0.4, x1 - 0.4, z1 - 0.4)
    rail(x0 + 0.4, z0 + 0.4, x0 + 0.4, -3.9)
    rail(x0 + 0.4, 3.9, x0 + 0.4, z1 - 0.4)
    rail(x1 - 0.4, z0 + 0.4, x1 - 0.4, -3.9)
    rail(x1 - 0.4, 3.9, x1 - 0.4, 13.2)
    _bridge(b, "z", bx, BASTION[3], DECKS[0][2], y, y)
    _bridge(b, "z", bx, DECKS[0][3], DECKS[1][2], y, y)
    _bridge(b, "z", bx, DECKS[1][3], DECKS[2][2], y, y)
    _bridge(b, "z", bx, DECKS[2][3], INN[2] - 1.0, y, y)
    _bridge(b, "x", 0.0, DECKS[1][1], DECKS[3][0], y, y)
    _bridge(b, "x", 0.0, DECKS[3][1], -112.0, y, TOP_Y)
    # the stair up from the wood's floor to the gold tree's deck
    foot = land.height(-138.0, 17.5)
    n = int(math.ceil((y - foot) / 1.05))
    for i in range(n):
        xa, xb = -136.0 - 26.0 * i / n, -136.0 - 26.0 * (i + 1) / n
        top = foot + (y - foot) * (i + 1) / n
        b.box([(xa + xb) / 2.0, top - 0.4, 17.4], [xa - xb + 0.5, 0.8, 7.0], PLANK if i % 2 else _mix(PLANK, TIMBER, 0.25))
    for zz in (13.7, 21.1):
        _rod(b, (-135.0, foot - 0.6, zz), (-162.4, y - 1.2, zz), 1.0, TIMBER_DARK)
        _rod(b, (-135.6, foot + 3.4, zz), (-162.0, y + 3.0, zz), 0.3, TIMBER)
        for i in range(5):
            px = -137.0 - i * 6.2
            py = foot + (y - foot) * i / 4.2
            b.box([px, (foot - 1.0 + py + 3.4) / 2.0, zz], [0.7, py + 4.4 - foot, 0.7], TIMBER_DARK)
    _keep(-164.0, -130.0, 11.0, 24.0)
    _cabin(b)
    _west_portal(b, land)
    _undergrowth(b, rng, land)
    for x, z in ((bx + 8.0, -62.0), (bx + 8.0, 62.0), (-170.0, -8.0)):
        b.mark("perch", x, y, z)
    _finger_post(b, -262.0, 13.0, land.height(-262.0, 13.0), (("NOWHERE", 0.1), ("THE HALT", 3.2), ("DON'T", 1.6)))


def _bridge(b: ArenaArea, axis: str, at: float, near: float, far: float, y0: float, y1: float) -> None:
    """A rope bridge: planks hung between two high places, sagging a little
    in the middle, lanterns along it."""
    ln = far - near
    n = int(round(ln / 1.7))
    sag = min(1.5, ln * 0.03)

    def top(u: float) -> float:
        return y0 + (y1 - y0) * u - sag * math.sin(math.pi * u)
    rng = random.Random(int(near * 7 + at))
    for i in range(n):
        u = (i + 0.5) / n
        c = near + ln * u
        w = 6.6 - 0.5 * (rng.random() < 0.3)
        size = [ln / n - 0.12, 0.45, w] if axis == "x" else [w, 0.45, ln / n - 0.12]
        pos = [c, top(u) - 0.22, at] if axis == "x" else [at, top(u) - 0.22, c]
        b.box(pos, size, (PLANK, _mix(PLANK, TIMBER, 0.35), _mix(PLANK, "#ffffff", 0.12))[rng.randrange(3)])
    m = max(2, int(round(ln / 8.0)))
    for s in (-1.0, 1.0):
        def spot(u: float, v: float) -> Spot:
            c = near + ln * u
            return (c, top(u) + v, at + s * 3.3) if axis == "x" else (at + s * 3.3, top(u) + v, c)
        for i in range(m):
            for v, w, colour in ((3.0, 0.26, "#d8c49a"), (-0.5, 0.34, "#8a7450")):
                _rod(b, spot(i / m, v), spot((i + 1) / m, v), w, colour)
            if i:
                _rod(b, spot(i / m, -0.5), spot(i / m, 3.0), 0.16, "#c8b48a")
        for u in (0.0, 1.0):
            x, y, z = spot(u, 0.0)
            b.box([x, y + 1.9, z], [0.9, 4.2, 0.9], TIMBER_DARK)
            b.box([x, y + 4.2, z], [1.2, 0.5, 1.2], TIMBER)
    for i in range(1, m):
        if i % 2:
            x, y, z = (near + ln * i / m, top(i / m) - 0.5, at) if axis == "x" else (at, top(i / m) - 0.5, near + ln * i / m)
            _hung(x, y, z, 1.6, 0)


def _cabin(b: ArenaArea) -> None:
    """The Woodwitch's lookout, in the orange tree: one room, a telescope,
    a stove, and a rocking chair that has not stopped."""
    x0, x1, z0, z1 = -262.0, -249.0, -10.0, 10.0
    y = HIGH_Y
    _hall(b, rect(x0, x1, z0, z1), y - 0.4, 10.0, "#a8745a", {"x+": [(-3.2, 3.2, 8.8)]},
          {"x-": [(-3.0, 3.0, 3.0, 7.6, 2)], "z-": [(-258.0, -253.0, 3.0, 7.6, 1)], "z+": [(-258.0, -253.0, 3.0, 7.6, 3)]}, "", t=1.0,
          decal="gt_planks")
    t = Turned(b, (-255.5, y + 10.4, 0.0), 0.05, 0.0, 0.06)
    _roof(t, 13.0, 20.0, 0.0, 10.0, "#6a4a9a", along="w", over=1.8)
    _roof_core(b, rect(x0 + 0.6, x1 - 0.6, z0 + 0.6, z1 - 0.6), y + 10.4, 8.4, TIMBER, along="z")
    for s in (-1.0, 1.0):
        g = t.child(0.0, 0.0, s * 11.86, 0.0, 0.0 if s > 0 else math.pi, 0.0)
        for q in range(3):
            g.box((0.0, 1.2 + q * 2.6, 0.0), (11.4 - q * 3.6, 2.6, 0.14), "#a8745a")
        g.box((0.0, 3.6, 0.1), (2.6, 2.6, 0.1), GLASS_WARM, decal="gt_win3", material="neon")
    c = Turned(b, (-259.4, y + 11.0, -5.0), 0.0, 0.0, 0.12)
    for ln in (7.0, 3.0, 2.6):
        c.part("cyl", (0.0, ln / 2.0, 0.0), (1.5, ln + 0.4, 1.5), IRON, material="metal")
        c = c.child(0.0, ln, 0.0, 0.0, 0.0, 0.30)
    c.part("cone", (0.0, 1.2, 0.0), (2.8, 1.4, 2.8), IRON)
    _rig("smoke", (*c.at(0.0, 0.6, 0.0), 2))
    b.box([-259.4, y + 2.0, -7.0], [3.0, 4.0, 3.0], IRON, material="metal")
    b.box([-257.8, y + 2.0, -7.0], [0.2, 1.6, 1.8], "#ff8a3a", material="neon", collide=False)
    b.box([-259.0, y + 1.0, 7.0], [4.4, 2.0, 3.4], TIMBER)
    b.box([-259.0, y + 2.2, 7.0], [4.2, 0.5, 3.2], "#6a4ab0")
    _table(b, -252.4, y, 6.6, 1.5)
    _rig("candles", (-252.4, y + 2.5, 6.6, 1))
    _rig("telescope", (-252.4, y, -6.4, -math.pi / 2.0))
    _rig("rocker", (-245.4, y, 7.0, 2.2))
    _hung(-255.5, y + 9.6, 0.0, 1.8, 2)
    # stilts, since even it was not sure
    for zz in (-11.6, 11.6):
        b.box([-260.0, (10.0 + y - 1.6) / 2.0, zz], [1.3, y - 11.0, 1.3], TIMBER_DARK)
        _rod(b, (-260.0, 14.0, zz), (-250.0, y - 1.6, zz), 0.7, TIMBER)
    b.landmark(-255.0, 0.0, "the lookout")


def _west_portal(b: ArenaArea, land: Ground) -> None:
    """Where the crypt line goes in under the abbey: a gothic arch in the
    cliff, and over it, in neon that has not been invented yet, the sign."""
    f = Front(b, -112.0, CRYPT_Y, 0.0, "x-")
    _facade(f, 10.0, 6.0, 15.2)
    _roundel(f, 17.6, 12.4)
    x, y, z = f.at(-17.0, 0.0, 3.2)
    _angel(b, x, y, z, "x-", 5.0)
    for s in (-1.0, 1.0):
        x, y, z = f.at(s * 12.2, 9.6, 2.6)
        _lantern(b, x, y, z, size=1.1)
        f.box((s * 12.2, 11.4, 2.0), (0.36, 0.36, 2.2), IRON, material="metal", collide=False)


def _roundel(f: Front, u: float, v: float, text: str = "THE LAST STOP") -> None:
    """The crypt line's sign: a ring and a bar, humming."""
    n = 20
    for k in range(n):
        a = k * math.tau / n
        f.box((u + math.cos(a) * 3.9, v + math.sin(a) * 3.9, 0.8), (1.5, 1.4, 0.6), SPECTRE, rz=a + math.pi / 2.0, material="neon")
    f.box((u, v, 0.45), (9.0, 9.0, 0.5), IRON, collide=False)
    f.box((u, v, 1.0), (12.6, 2.5, 0.8), MIDNIGHT, decal=sign_decal(text, MIDNIGHT, "#ffffff", 5.0), collide=False)


def _facade(f: Front, half: float, spring: float, tall: float) -> None:
    """A gothic front round an opening ``half`` either side: pilasters, a
    pointed arch in three orders, a gable over it with a trefoil."""
    curve, apex = _arch(half - 1.0, 0.25)
    b = f.b
    for s in (-1.0, 1.0):
        f.box((s * (half + 1.4), 9.0, 0.7), (3.4, 18.0, 2.2), STONE, decal="gt_ashlar", wrap=True)
        f.box((s * (half + 1.4), 0.9, 1.0), (4.2, 1.8, 3.0), STONE_DARK)
        f.box((s * (half + 1.4), 18.4, 0.9), (4.2, 0.9, 2.8), STONE_PALE)
        f.box((s * (half + 1.4), 20.6, 0.7), (2.0, 3.6, 2.0), STONE)
        f.box((s * (half + 1.4), 22.8, 0.7), (1.2, 1.4, 1.2), STONE_PALE)
        cw = (half - 1.0) / 6.0
        for k in range(7):
            ua = k * cw
            low = spring + curve(ua)
            if tall + 1.0 - low > 0.1:
                f.box((s * (ua + cw / 2.0), (low + tall + 1.0) / 2.0, 0.4), (cw, tall + 1.0 - low, 1.6), STONE_DARK)
        f.box((s * (half - 0.4), spring / 2.0, 0.5), (1.6, spring, 1.8), STONE_PALE)
        radius = 1.25 * (half - 1.0)
        for k in range(8):
            th = math.acos(0.25 / 1.25) * (k + 0.5) / 8
            rr = radius + 0.6
            f.box((s * (rr * math.cos(th) - 0.25 * (half - 1.0)), spring + rr * math.sin(th), 0.9), (1.4, 1.36 * rr / 8.0, 2.0),
                  STONE_PALE if k % 2 else STONE, rz=s * th)
    f.box((0.0, tall + 1.6, 0.6), (2.0 * half + 1.0, 1.2, 2.0), STONE_PALE)


def _undergrowth(b: ArenaArea, rng: random.Random, land: Ground) -> None:
    """What grows under the giants: toadstools that light your way, stumps,
    fallen boughs, ferns that nobody planted."""
    def free(x: float, z: float) -> bool:
        return not _blocked(x, z, 1.6) and _off_line(x, z) > 9.5 and abs(z + 2.5 * math.sin(x / 17.0)) > 6.0 and land.height(x, z) < 20.0

    def level(x: float, z: float, r: float) -> bool:
        y = land.height(x, z)
        return all(abs(land.height(x + dx, z + dz) - y) < 0.01 for dx in (-r, r) for dz in (-r, r))

    def toadstools(x: float, z: float) -> bool:
        if not level(x, z, 2.4):
            return False
        y = land.height(x, z)
        c = rng.choice((SPECTRE, "#ff7ad8", "#7ac8ff", "#ffb84a"))
        for k in range(rng.randrange(2, 5)):
            s = rng.uniform(0.7, 1.8) if k else rng.uniform(1.6, 2.8)
            dx, dz = (0.0, 0.0) if k == 0 else (rng.uniform(-2.2, 2.2), rng.uniform(-2.2, 2.2))
            _toadstool(b, x + dx, y, z + dz, s, c)
        _keep(x, x, z, z, 2.6)
        return True

    def stump(x: float, z: float) -> bool:
        if not level(x, z, 1.8):
            return False
        y, w = land.height(x, z), rng.uniform(2.4, 4.0)
        b.box([x, y + 1.0, z], [w, 2.0, w], BARK)
        b.box([x, y + 2.05, z], [w - 0.5, 0.12, w - 0.5], "#c8a088", collide=False)
        for k in range(3):
            a = rng.uniform(0.0, math.tau)
            _limb(b, (x + math.sin(a) * w * 0.4, y + 1.1, z + math.cos(a) * w * 0.4), a, -0.5, w * 0.6, w * 0.22, BARK_DARK)
        _keep(x, x, z, z, 2.6)
        return True

    def fern(x: float, z: float) -> bool:
        y = land.height(x, z)
        for k in range(4):
            a = k * 1.6 + rng.uniform(-0.3, 0.3)
            _limb(b, (x, y + 0.1, z), a, 0.75, 1.9, 0.34, rng.choice(("#3fa87a", "#58c08a", "#2f8a78")))
        return True
    area = rect(-306.0, -116.0, -86.0, 86.0)
    scatter(rng, area, 34, 2500, free, toadstools)
    scatter(rng, area, 12, 900, free, stump)
    scatter(rng, area, 40, 900, free, fern)


def _toadstool(b: ArenaArea, x: float, y: float, z: float, s: float, colour: str, solid: Optional[bool] = None) -> None:
    """A luminous toadstool, ``s`` across its stalk's length: blocks, with
    the light coming from under the cap."""
    solid = s > 1.3 if solid is None else solid
    b.box([x, y + s * 0.55, z], [s * 0.34, s * 1.1, s * 0.34], "#e8e4ff", collide=solid)
    b.box([x, y + s * 1.12, z], [s * 1.10, s * 0.10, s * 1.10], _mix(colour, "#ffffff", 0.5), material="neon", collide=False)
    b.box([x, y + s * 1.34, z], [s * 1.30, s * 0.36, s * 1.30], colour, collide=solid)
    b.box([x, y + s * 1.62, z], [s * 0.86, s * 0.22, s * 0.86], _mix(colour, "#ffffff", 0.2), collide=solid)


# =============================================================== the abbey
APSE_Z = 80.0                   # the rose windows' walls, north and south
SEANCE = rect(BELL[0] - 9.0, BELL[0] + 9.0, -9.0, 9.0)
TURNTABLE = (46.0, 0.0)


@_paints
def _paint_abbey(x: float, z: float, h: float, n: float, fine: float) -> Optional[str]:
    if abs(h - TOP_Y) > 0.8 or abs(z) > 88.0 or not (-112.0 < x < 112.0) or (abs(x) > 60.0 and abs(z) > 31.0):
        return None
    if fine > 0.74:
        return MOSS_HIGH
    return _check(x, z, FLAG, FLAG_DARK)


def _bay(b: ArenaArea, x: float, z0: float, z1: float, top: float, side: float, glass: str) -> None:
    """One bay of the apse's side wall, standing at x: a pointed window in
    it if it still reaches so high, its buttress outside."""
    y = TOP_Y
    mid = (z0 + z1) / 2.0
    w = z1 - z0
    if top > 15.0:
        _ashlar(b, x - 1.2, x + 1.2, y, y + 3.4, z0, z1, STONE, tile=11.0)
        for a, c in ((z0, mid - 2.4), (mid + 2.4, z1)):
            _ashlar(b, x - 1.2, x + 1.2, y + 3.4, y + top, a, c, STONE, tile=11.0)
        b.box([x, y + (14.4 + top) / 2.0, mid], [2.4, top - 14.4, 4.8], STONE)
        for f in ("x+", "x-"):
            s = 1.0 if f == "x+" else -1.0
            b.box([x + s * 0.2, y + 8.9, mid], [4.8, 11.0, 0.1], "#ffffff", r=[0.0, TURN[f], 0.0], decal=glass, alpha=-1.0, material="neon", collide=False)
        b.box([x, y + 8.9, mid], [0.3, 11.0, 4.8], INK, alpha=0.55)
    else:
        _ashlar(b, x - 1.2, x + 1.2, y, y + top, z0, z1, STONE, tile=11.0)
        b.box([x, y + top + 0.7, mid - w * 0.22], [2.0, 1.4, w * 0.4], STONE_DARK)
    # the buttress: straight to head height, leaning in above it
    bx = x + side * 3.0
    h = min(top, 15.0)
    b.box([bx, y + h * 0.33, z1 - 0.9], [3.6, h * 0.66, 1.8], STONE_DARK)
    b.box([bx - side * 0.7, y + h * 0.80, z1 - 0.9], [2.2, h * 0.30, 1.6], STONE_DARK)
    b.box([bx, y + h * 0.66 + 0.2, z1 - 0.9], [4.0, 0.5, 2.2], STONE_PALE)


def _apse(b: ArenaArea, s: float, glass: str, rose: str) -> None:
    """The north or the south arm of the abbey: the great wall with its rose
    window, a door under it, side walls crumbling back toward the crossing,
    and in the floor the stair down to the platforms."""
    y = TOP_Y
    zw = s * APSE_Z
    half, door, dh = 24.0, 4.2, 10.0
    z0, z1 = sorted((zw - s * 1.6, zw + s * 1.6))
    out = "z-" if s < 0 else "z+"
    into = "z+" if s < 0 else "z-"
    for a, c in ((-half, -door), (door, half)):
        _ashlar(b, a, c, y, y + dh, z0, z1, STONE, tile=11.0)
    _ashlar(b, -half, half, y + dh, y + 34.0, z0, z1, STONE, tile=12.0)
    # the gable, in steps under a raking coping, a finial like a held-up hand
    for k in range(6):
        w = (half - 2.0) * 2.0 * (1.0 - k / 6.4)
        b.box([0.0, y + 34.0 + 1.4 + k * 2.8, zw], [w, 2.8, 2.8], STONE if k % 2 else _mix(STONE, STONE_DARK, 0.2))
    for e in (-1.0, 1.0):
        b.box([e * 11.2, y + 43.4, zw], [30.0, 1.0, 4.0], STONE_PALE, r=[0.0, 0.0, -e * 0.655], collide=False)
        # corner turrets
        _ashlar(b, min(e * half, e * (half + 5.0)), max(e * half, e * (half + 5.0)), y, y + 40.0, zw - 2.6, zw + 2.6, STONE_DARK, tile=12.0)
        for k in range(4):
            q = 4.6 - k * 1.1
            b.box([e * (half + 2.5), y + 40.0 + 0.9 + k * 1.8, zw], [q, 1.8, q], SLATE if k % 2 else SLATE_DARK)
        b.box([e * (half + 2.5), y + 48.0, zw], [0.4, 2.0, 0.4], IRON, material="metal")
    b.box([0.0, y + 52.6, zw], [1.6, 3.4, 1.6], STONE_PALE)
    b.box([0.0, y + 54.6, zw], [3.6, 1.0, 1.2], STONE_PALE)
    # the rose, lit through from both sides, in its ring of stones
    for f, o in ((out, 1.0), (into, -1.0)):
        zz = zw + s * o * 1.68
        b.box([0.0, y + 23.0, zz], [21.0, 21.0, 0.1], "#ffffff", r=[0.0, TURN[f], 0.0], decal=rose, alpha=-1.0, material="neon", collide=False)
        n = 28
        for k in range(n):
            a = k * math.tau / n
            b.box([math.cos(a) * 11.0, y + 23.0 + math.sin(a) * 11.0, zw + s * o * 1.9], [2.52, 1.5, 0.9], STONE_PALE if k % 2 else STONE_DARK,
                  r=[0.0, 0.0, a + math.pi / 2.0], collide=False)
        for e in (-1.0, 1.0):
            for k in range(2):
                _panel(b, e * (9.0 + k * 8.4), y + 5.6, zw + s * o * 1.6, 4.2, 9.0, glass, f, INK, 0.1, material="neon")
    # the doorway: jambs, a pointed head, two lanterns
    for e in (-1.0, 1.0):
        b.box([e * (door + 0.4), y + 4.6, zw], [1.2, 9.2, 4.4], STONE_PALE)
        for k in range(3):
            b.box([e * (door - 0.6 - k * 1.2), y + 8.6 + k * 0.62, zw], [1.4, 1.2, 4.2], STONE_PALE, r=[0.0, 0.0, -e * 0.45], collide=False)
        _lantern(b, e * (door + 2.6), y + 8.0, zw - s * 2.6, size=0.9)
        b.box([e * (door + 2.6), y + 9.5, zw - s * 2.1], [0.3, 0.3, 1.4], IRON, material="metal", collide=False)
    # the side walls, a bay at a time, falling away toward the middle
    for e, tops in ((-1.0, (30.0, 24.0, 11.0)), (1.0, (28.0, 17.0, 6.0))):
        for k, top in enumerate(tops):
            a, c = sorted((zw - s * (1.6 + k * 10.6), zw - s * (1.6 + (k + 1) * 10.6)))
            _bay(b, e * 22.8, a, c, top, e, glass)
    # the stair down, and what stops you finding it by accident
    edge = STONE_PALE
    _steps(b, "z", s * SHAFT_IN, s * SHAFT_TOP, -8.0, 8.0, PLAT_Y, TOP_Y, STONE, CRYPT_Y - 0.2, edge=edge)
    for x in (-8.7, 8.7):
        _railing(b, x, min(s * SHAFT_OPEN, s * SHAFT_TOP), x, max(s * SHAFT_OPEN, s * SHAFT_TOP), TOP_Y, 3.2, 6.4)
    _railing(b, -8.7, s * (SHAFT_OPEN - 0.7), 8.7, s * (SHAFT_OPEN - 0.7), TOP_Y, 3.2, 5.8)
    for x in (-8.7, 8.7):
        b.box([x, TOP_Y + 2.4, s * (SHAFT_TOP + 0.6)], [1.8, 4.8, 1.8], STONE)
        _urn(b, x, TOP_Y + 4.8, s * (SHAFT_TOP + 0.6))
    # pews that have been waiting for a service
    for k in range(3):
        for e in (-1.0, 1.0):
            _pew(b, e * 15.6, TOP_Y, s * (46.0 + k * 7.0), "z-" if s > 0 else "z+")
    _keep(-30.0, 30.0, s * 30.0, s * 86.0)


def _pew(b: ArenaArea, x: float, y: float, z: float, facing: str, w: float = 9.0) -> None:
    f = Front(b, x, y, z, facing)
    f.box((0.0, 1.05, 0.0), (w, 0.35, 1.9), TIMBER)
    f.box((0.0, 2.3, -0.9), (w, 2.4, 0.35), TIMBER, decal="gt_boards")
    for s in (-1.0, 1.0):
        f.box((s * (w / 2.0 - 0.2), 1.5, -0.1), (0.4, 3.0, 2.2), TIMBER_DARK)


@_section
def _abbey(b: ArenaArea, rng: random.Random, land: Ground) -> None:
    """The abbey roundhouse: both lines cross under its broken tower.  The
    floor round the crossing is a clock's face, every numeral a three, and
    the tracks are its hands."""
    y = TOP_Y
    _apse(b, -1.0, "gt_lancet1", "gt_rose1")
    _apse(b, 1.0, "gt_lancet2", "gt_rose2")
    # the crossing: four piers, an arch from each to the next over a line
    corners = [(0.0, -17.0), (25.0, 0.0), (0.0, 17.0), (-25.0, 0.0)]
    spring = 13.0
    for x, z in corners:
        b.box([x, y + 0.9, z], [8.0, 1.8, 8.0], STONE_DARK)
        _ashlar(b, x - 2.6, x + 2.6, y + 1.8, y + 34.0, z - 2.6, z + 2.6, STONE, tile=11.0)
        for dx, dz in ((3.0, 0.0), (-3.0, 0.0), (0.0, 3.0), (0.0, -3.0)):
            b.box([x + dx, y + 1.8 + (spring - 1.8) / 2.0, z + dz], [1.5, spring - 1.8, 1.5], STONE_PALE)
            b.box([x + dx, y + spring + 0.3, z + dz], [2.1, 0.8, 2.1], STONE)
        _keep(x - 4.0, x + 4.0, z - 4.0, z + 4.0)
    walls = []
    for k in range(4):
        (xa, za), (xb, zb) = corners[k], corners[(k + 1) % 4]
        ln = math.hypot(xb - xa, zb - za)
        yaw = math.atan2(-(zb - za), xb - xa)
        t = Turned(b, ((xa + xb) / 2.0, y, (za + zb) / 2.0), 0.0, yaw, 0.0)
        half = ln / 2.0 - 2.9
        curve, apex = _arch(half, 0.45)
        cols = 9
        cw = half / cols
        for s in (-1.0, 1.0):
            for i in range(cols):
                low = spring + curve(i * cw)
                if 33.0 - low > 0.1:
                    t.box((s * (i + 0.5) * cw, (low + 33.0) / 2.0, 0.0), (cw, 33.0 - low, 2.6), STONE if i % 2 else _mix(STONE, STONE_DARK, 0.22))
            for order, (extra, th0, c) in enumerate(((0.55, 3.6, STONE_PALE), (1.55, 3.0, STONE_DARK))):
                radius = 1.45 * half + extra
                m = 10
                for i in range(m):
                    a = math.acos(0.45 / 1.45) * (i + 0.5) / m
                    t.box((s * (radius * math.cos(a) - 0.45 * half), spring + radius * math.sin(a), 0.0),
                          (1.0, 1.30 * radius / m, th0), c, rz=s * a)
        t.box((0.0, 33.5, 0.0), (ln, 1.2, 3.8), STONE_PALE)
        walls.append((t, ln, k))
    # the tower over it, open to the sky; the north-east corner has kept its height
    for t, ln, k in walls:
        for i in range(4):
            u = (i - 1.5) * ln / 4.0
            up = (15.0, 21.0, 25.0, 17.0, 11.0, 16.0, 9.0, 14.0, 20.0, 26.0, 15.0, 12.0, 17.0, 22.0, 13.0, 10.0)[k * 4 + i]
            t.box((u, 34.0 + up / 2.0, 0.0), (ln / 4.0, up, 2.2), STONE if (i + k) % 2 else STONE_DARK, decal="gt_ashlar", wrap=True)
            if up > 13.5:
                for w, ry in ((1.16, 0.0), (-1.16, math.pi)):
                    t.box((u, 34.0 + 7.6, w), (4.0, 10.0, 0.08), "#ffffff", ry=ry, decal="gt_lancet%d" % (1 + k % 2), alpha=-1.0, material="neon")
            t.box((u - ln / 16.0, 34.0 + up + 0.6, 0.0), (ln / 9.0, 1.4, 2.0), STONE)
        for u in (-ln / 2.0 + 1.6, ln / 2.0 - 1.6):
            t.box((u, 46.0, 0.0), (2.6, 12.0, 3.2), STONE_PALE)
    # the last pinnacle, and who lives on it
    px, pz = 13.0, -9.0
    c = Turned(b, (px, y + 58.0, pz), 0.0, 0.6, 0.0)
    for k in range(6):
        s = 7.0 - k * 1.1
        c.box((0.0, 2.0, 0.0), (s, 4.2, s), SLATE if k % 2 else SLATE_DARK, decal="gt_shingle", wrap=True)
        c = c.child(0.0, 3.9, 0.0, 0.03, 0.10, 0.05)
    c.box((0.0, 1.2, 0.0), (0.4, 3.0, 0.4), BRASS, material="metal")
    _rig("vane", (*c.at(0.0, 2.8, 0.0), 1))
    # the great ring of candles, hung in the tower on four chains
    _rig("chandelier", (0.0, y + 24.0, 0.0, 6.4))
    # the clock in the floor
    for k in range(12):
        a = k * math.tau / 12.0
        if k in (1, 5, 7, 11):
            continue                         # (a line runs over those)
        nx, nz = math.sin(a) * 31.0, -math.cos(a) * 31.0
        if abs(nx) < 9.0 and abs(nz) > 26.0:
            continue
        b.box([nx, y + 0.05, nz], [6.0, 0.04, 6.0], "#ffffff", r=[0.0, -a, 0.0], decal="gt_three", alpha=-1.0, collide=False)["dw"] = 1
    for k in range(56):
        a = (k + 0.5) * math.tau / 56.0
        rx, rz = math.sin(a) * 26.0, -math.cos(a) * 26.0
        if min(NEAR_A(rx, rz)[0], NEAR_A(rx, -rz)[0]) < 4.0 or (abs(rx) > 21.0 and abs(rz) < 5.0):
            continue
        b.box([rx, y + 0.06, rz], [2.6, 0.08, 0.5], BRASS, r=[0.0, -a, 0.0021], collide=False, material="metal")
    _seance(b)
    _turntable(b)
    _cloister(b, rng)


def _seance(b: ArenaArea) -> None:
    """The seance: a table in a ring of marks, chairs that will not stay on
    the floor, and the bell that asks the 3:33 to call on somebody else."""
    x, z = BELL
    y = TOP_Y
    b.box([x, y + 0.3, z], [18.0, 0.6, 18.0], FLAG_DARK, studs=True)
    b.box([x, y + 0.9, z], [14.4, 0.6, 14.4], FLAG, studs=True)
    top = y + 1.2
    b.box([x, top + 0.05, z], [13.8, 0.04, 13.8], "#ffffff", decal="gt_spell", alpha=-1.0, material="neon", collide=False)["dw"] = 1
    b.cyl([x, top + 1.3, z], [5.2, 2.6, 5.2], "#5a2a7a")
    b.cyl([x, top + 2.7, z], [5.8, 0.3, 5.8], "#7a3aa0")
    b.box([x, top + 2.9, z], [3.2, 0.1, 3.2], TIMBER, decal="gt_ouija", collide=False)["dw"] = 1
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            px, pz = x + sx * 7.8, z + sz * 7.8
            b.box([px, y + 7.0, pz], [1.3, 14.0, 1.3], STONE)
            b.box([px, y + 1.2, pz], [2.2, 2.4, 2.2], STONE_DARK)
            b.box([px, y + 14.4, pz], [2.0, 0.8, 2.0], STONE_PALE)
            _rod(b, (px, y + 14.6, pz), (x + sx * 1.0, y + 17.8, z + sz * 1.0), 1.0, STONE_PALE)
            _rod(b, (px, y + 11.0, pz), (x + sx * 4.6, y + 15.4, z + sz * 4.6), 0.7, STONE)
            _rig("candles", (px, y + 14.8, pz, 3))
    b.box([x, y + 17.6, z], [3.2, 1.6, 3.2], STONE_PALE)
    b.box([x, y + 18.9, z], [1.8, 1.2, 1.8], STONE)
    b.box([x, y + 20.0, z], [0.7, 1.4, 0.7], BRASS, material="metal")
    _rig("seance", (x, top, z, y + 16.8))
    _keep(x - 11.0, x + 11.0, z - 11.0, z + 11.0)
    b.landmark(x, z, "the seance bell")


def _turntable(b: ArenaArea) -> None:
    """The roundhouse's turntable: something is still being turned on it."""
    x, z = TURNTABLE
    y = TOP_Y
    b.cyl([x, y + 0.15, z], [21.0, 0.3, 21.0], IRON, material="metal")
    b.cyl([x, y + 0.2, z], [19.4, 0.36, 19.4], FLAG_DARK)
    for k in range(20):
        a = k * math.tau / 20.0
        b.box([x + math.sin(a) * 10.1, y + 0.36, z + math.cos(a) * 10.1], [1.6, 0.1, 0.5], BRASS, r=[0.0, a, 0.0021], collide=False)
    for a in (0.9, 2.3, 4.0, 5.4):
        px, pz = x + math.sin(a) * 11.6, z + math.cos(a) * 9.6
        b.box([px, y + 1.3, pz], [1.0, 2.6, 1.0], IRON, material="metal")
        b.box([px, y + 2.8, pz], [1.4, 0.5, 1.4], BRASS, material="metal")
    _rig("turntable", (x, y + 0.42, z, 9.0))
    _keep(x - 12.0, x + 12.0, z - 11.0, z + 11.0)
    b.landmark(x, z, "the turntable")


def _cloister(b: ArenaArea, rng: random.Random) -> None:
    """What is left of the nave, down both spurs: two rows of columns, some
    still holding hands."""
    y = TOP_Y
    for s in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            heights = (15.0, 15.0, 6.0, 15.0, 9.0) if s * sz > 0 else (15.0, 4.0, 15.0, 15.0, 11.0)
            for k, h in enumerate(heights):
                x, z = s * (66.0 + k * 9.6), sz * 11.4
                b.box([x, y + 0.6, z], [3.0, 1.2, 3.0], STONE_DARK)
                b.cyl([x, y + 1.2 + (h - 1.2) / 2.0, z], [2.2, h - 1.2, 2.2], STONE)
                if h > 14.0:
                    b.box([x, y + h + 0.4, z], [2.9, 0.9, 2.9], STONE_PALE)
                    if k + 1 < len(heights) and heights[k + 1] > 14.0:
                        for e, xx in ((1.0, x), (-1.0, x + s * 9.6)):
                            for q in range(3):
                                b.box([xx + e * s * (1.2 + q * 1.3), y + h + 1.7 + q * 1.35 - q * q * 0.12, z], [1.5, 1.9, 2.2], STONE_PALE if q % 2 else STONE,
                                      r=[0.0, 0.0, -e * s * (0.25 + q * 0.42)], collide=False)
                        b.box([x + s * 4.8, y + h + 6.0, z], [10.4, 1.2, 2.4], STONE)
                else:
                    b.box([x + 0.3, y + h + 0.3, z - 0.2], [1.6, 0.7, 1.4], STONE_DARK)
                    b.box([x + sz * 2.6, y + 0.8, z + sz * 2.4], [2.4, 1.6, 2.0], STONE)
                _keep(x - 2.0, x + 2.0, z - 2.0, z + 2.0)
        for k in range(4):
            x = s * (62.0 + k * 12.6)
            _rig("floaters", (x, y + 9.0, 0.0, k))
    # steps from the terrace's edge down to the glen and the dell are the land's;
    # a pair of stone hounds at each door
    for s in (-1.0, 1.0):
        for e in (-1.0, 1.0):
            _hound(b, e * 8.0, y, s * 85.0, "z-" if s < 0 else "z+")


def _hound(b: ArenaArea, x: float, y: float, z: float, facing: str) -> None:
    """A stone dog sitting up on a block, all square corners."""
    f = Front(b, x, y, z, facing)
    f.box((0.0, 0.9, 0.0), (3.0, 1.8, 3.8), STONE_DARK)
    f.box((0.0, 2.9, -0.5), (1.7, 2.2, 2.0), STONE)
    f.box((0.0, 4.2, 0.2), (1.5, 2.2, 1.3), STONE)
    f.box((0.0, 5.8, 0.6), (1.4, 1.3, 1.5), STONE_PALE)
    f.box((0.0, 5.5, 1.6), (0.8, 0.8, 0.9), STONE_PALE, collide=False)
    for s in (-1.0, 1.0):
        f.box((s * 0.6, 6.7, 0.3), (0.4, 0.9, 0.5), STONE, collide=False)
        f.box((s * 0.5, 2.9, 0.9), (0.5, 2.2, 0.6), STONE_PALE, collide=False)


# =========================================================== The Last Stop
@_section
def _last_stop(b: ArenaArea, rng: random.Random, land: Ground) -> None:
    """The crypt line: through the hill under the abbey from the wood to the
    landing stage, and in the middle of it The Last Stop, all green tiles
    and advertisements, where the ghost train puts off whoever it picked up."""
    y, ceil = CRYPT_Y, CRYPT_TOP
    tile, band, dado = "#c8ece2", "#2f9a8a", "#2a6f78"

    def lining(x0: float, x1: float, z: float, out: float, along_x: bool = True) -> None:
        lo, hi = min(x0, x1), max(x0, x1)
        n = max(1, int(round((hi - lo) / 8.0)))
        for k in range(n):
            a, c = lo + (hi - lo) * k / n, lo + (hi - lo) * (k + 1) / n
            for ya, yb, colour, name in ((y, y + 6.0, dado, "gt_tile"), (y + 6.6, ceil, tile, "gt_tile")):
                p = [(a + c) / 2.0, (ya + yb) / 2.0, z + out * 0.2]
                size = [c - a, yb - ya, 0.4]
                if not along_x:
                    p, size = [p[2], p[1], p[0]], [0.4, yb - ya, c - a]
                _wrap(b.box(p, size, colour, decal=name))
        p, size = [(lo + hi) / 2.0, y + 6.3, z + out * 0.3], [hi - lo, 0.6, 0.6]
        if not along_x:
            p, size = [p[2], p[1], p[0]], [0.6, 0.6, hi - lo]
        b.box(p, size, SPECTRE, material="neon")

    for s in (-1.0, 1.0):
        lining(-112.0, -48.0, s * 10.0, -s)
        lining(48.0, 112.0, s * 10.0, -s)
        lining(-48.0, -8.0, s * 26.0, -s)
        lining(8.0, 48.0, s * 26.0, -s)
        for e in (-1.0, 1.0):
            lining(s * 10.0, s * 26.0, e * 48.0, -e, along_x=False)
            # the stairs' walls
            for k in range(5):
                a, c = s * (26.0 + k * 8.0), s * (34.0 + k * 8.0)
                lo = PLAT_Y - 0.4 + k * 3.28
                top = ceil if k == 0 else TOP_Y - 0.05
                _wrap(b.box([e * 7.8, (lo + top) / 2.0, (a + c) / 2.0], [0.4, top - lo, 8.0], tile, decal="gt_tile"))
        # the platforms: an edge you are asked to mind
        z0, z1 = sorted((s * 10.0, s * 26.0))
        slab(b, rect(-48.0, 48.0, z0, z1), PLAT_Y, 1.9, "#8f9fc8", studs=True)
        b.box([0.0, PLAT_Y + 0.04, s * 11.3], [95.0, 0.08, 0.7], "#ffe07a", collide=False)
        b.box([0.0, PLAT_Y - 0.5, s * 9.9], [95.6, 0.5, 0.3], SPECTRE, material="neon", collide=False)
        for x in (-24.0, 24.0):
            b.box([x, PLAT_Y + 0.05, s * 12.9], [6.8, 0.04, 1.5], CREAM, r=[0.0, 0.0 if s > 0 else math.pi, 0.0], collide=False,
                  decal=sign_decal("MIND THE GAP", CREAM, CRIMSON, 4.5))["dw"] = 1
        # columns, a capital like a ruff on each
        for x in (-36.0, -20.0, 20.0, 36.0):
            b.box([x, PLAT_Y + 0.6, s * 13.4], [2.2, 1.2, 2.2], dado)
            b.box([x, (PLAT_Y + ceil) / 2.0, s * 13.4], [1.4, ceil - PLAT_Y, 1.4], "#e8f6f0")
            for k in range(3):
                b.box([x, ceil - 0.4 - k * 0.7, s * 13.4], [3.8 - k * 0.8, 0.7, 3.8 - k * 0.8], band)
            b.box([x, PLAT_Y + 9.0, s * 13.4], [1.9, 0.5, 1.9], SPECTRE, material="neon")
        # lamps along the ceiling, and the vault's ribs
        b.box([-27.0, ceil - 0.4, s * 19.0], [36.0, 0.4, 1.2], "#e8fff6", material="neon")
        b.box([27.0, ceil - 0.4, s * 19.0], [36.0, 0.4, 1.2], "#e8fff6", material="neon")
        for x in (-44.0, -28.0, -12.0, 12.0, 28.0, 44.0):
            b.box([x, ceil - 3.0, s * 23.6], [1.4, 1.2, 8.4], band, r=[s * 0.75, 0.0, 0.0], collide=False)
        # the walls' business: adverts, the name, the way out
        facing = "z-" if s > 0 else "z+"
        for k, x in enumerate((-42.4, -33.6, -24.8, 24.8, 33.6, 42.4)):
            b.box([x, y + 9.6, s * 25.5], [7.4, 6.6, 0.4], BRASS, material="metal", collide=False)
            _panel(b, x, y + 9.6, s * 25.34, 6.6, 5.9, "gt_ad%d" % (1 + (k + (3 if s > 0 else 0)) % 6), facing, CREAM, 0.14)
        f = Front(b, 0.0, y, s * 25.6, facing)
        for u in (-15.6, 15.6):
            _roundel(f, u, 10.6)
        for u in (-7.0, 7.0):
            f.box((u, 15.7, 0.5), (0.3, 0.9, 0.3), IRON, collide=False, rz=0.0021)
        f.box((0.0, 14.6, 0.5), (15.6, 1.9, 0.5), "#1a1e3a", decal=sign_decal("WAY OUT (YOU HOPE)", "#1a1e3a", "#ffe07a", 8.2))
        for u in (-36.0, 36.0, 0.0):
            if u:
                bx, _y, bz = f.at(u, 0.0, 1.4)
                _bench(b, bx, PLAT_Y, bz, facing, 6.0)
        # a stone box at either end, its lid not quite on
        for e in (-1.0, 1.0):
            g = Front(b, e * 43.6, PLAT_Y, s * 20.4, "x-" if e > 0 else "x+")
            g.box((0.0, 1.3, 0.0), (8.0, 2.6, 4.0), STONE, decal="gt_ashlar", wrap=True)
            g.lean(0.3, 2.9, 0.5, 0.0, 0.10, 0.0).box((0.0, 0.0, 0.0), (8.6, 0.6, 4.4), STONE_PALE)
            _rig("lids", (*g.at(0.0, 2.6, 0.0), TURN[g.facing], e * s))
    # a ceiling of its own, coffered, under the abbey's floor
    for x0, x1, z0, z1 in ((-48.0, 0.0, -26.0, 0.0), (0.0, 48.0, -26.0, 0.0), (-48.0, 0.0, 0.0, 26.0), (0.0, 48.0, 0.0, 26.0),
                           (-112.0, -80.0, -10.0, 10.0), (-80.0, -48.0, -10.0, 10.0), (48.0, 80.0, -10.0, 10.0), (80.0, 112.0, -10.0, 10.0)):
        n, m = max(1, int(round((x1 - x0) / 16.0))), max(1, int(round((z1 - z0) / 13.0)))
        for i in range(n):
            for j in range(m):
                a, c = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
                e, g = z0 + (z1 - z0) * j / m, z0 + (z1 - z0) * (j + 1) / m
                _wrap(b.box([(a + c) / 2.0, ceil - 0.12, (e + g) / 2.0], [c - a, 0.24, g - e], ("#3a5f86", "#33547a")[(i + j) % 2], decal="gt_tile"))
    # the tunnels' ribs, and lanterns down them
    for e in (-1.0, 1.0):
        for k in range(5):
            x = e * (54.0 + k * 13.0)
            for s in (-1.0, 1.0):
                b.box([x, y + 8.0, s * 9.3], [1.4, 16.0, 0.9], band)
                b.box([x, ceil - 2.2, s * 7.6], [1.3, 1.1, 5.4], band, r=[s * 0.8, 0.0, 0.0], collide=False)
                _lantern(b, x, y + 9.4, s * 8.3, size=0.8)
            b.box([x, ceil - 0.3, 0.0], [1.4, 0.6, 12.0], band)
            if k < 4:
                b.box([x + e * 6.5, ceil - 0.36, 0.0], [7.0, 0.3, 1.0], "#e8fff6", material="neon")
        for s in (-1.0, 1.0):
            _panel(b, e * 88.0, y + 10.4, s * 9.55, 6.4, 5.6, "gt_ad%d" % (3 + int(e + s)), "z-" if s > 0 else "z+", CREAM, 0.14)
        b.landmark(e * 80.0, 0.0, "the crypt line")
    lay_piece(b, [(-111.0, 0.0), (111.0, 0.0)], [y, y], ballast="#3f4a66", sleeper="#3a3350", rail="#8fd8c0")
    # the board, the map, the machine that sells regrets
    b.box([0.0, ceil - 2.6, 0.0], [0.5, 5.2, 0.5], IRON, material="metal")
    for facing, dz in (("z+", 0.5), ("z-", -0.5)):
        _panel(b, 0.0, ceil - 7.0, dz, 9.0, 5.4, "gt_board", facing, INK, 0.12)
    b.box([0.0, ceil - 7.0, 0.0], [9.8, 6.2, 1.0], IRON, material="metal")
    for s in (-1.0, 1.0):
        facing = "z-" if s > 0 else "z+"
        f = Front(b, -11.6 * s, PLAT_Y, s * 24.6, facing)
        f.box((0.0, 2.9, 0.0), (3.4, 5.8, 1.9), CRIMSON)
        f.box((0.0, 4.2, 0.98), (2.6, 2.2, 0.1), "#ffe07a", material="neon", collide=False)
        f.box((0.0, 5.3, 1.0), (3.0, 0.8, 0.12), CREAM, decal=sign_decal("REGRETS 1d", CREAM, CRIMSON, 3.7), collide=False)
        f.box((0.0, 1.6, 0.98), (2.2, 0.8, 0.1), INK, collide=False)
        _panel(b, 11.6 * s, PLAT_Y + 4.6, s * 25.55, 5.6, 5.6, "gt_map", facing, CREAM, 0.14)
        _dial(b, -20.0 * s, PLAT_Y + 10.4, s * 13.4 - s * 0.75, 1.5, "z-" if s > 0 else "z+")
        for k, (x, zz, kind) in enumerate(((-36.0, 24.2, 0), (36.0, 24.2, 1), (-28.0, 17.0, 2), (30.0, 16.4, 3), (4.0, 14.6, 4))):
            _rig("commuters", (x, PLAT_Y, s * zz, TURN[facing] if kind < 2 else TURN[facing] + (k - 2) * 0.7, (kind + (5 if s > 0 else 0)) % 10))
    _rig("tube", (0.0, y + 0.44, 0.0, 108.0))
    f = Front(b, 112.0, CRYPT_Y, 0.0, "x+")
    _facade(f, 10.0, 6.0, 15.2)
    _roundel(f, -17.4, 12.4)
    for s in (-1.0, 1.0):
        x, yy, z = f.at(s * 12.2, 9.6, 2.6)
        _lantern(b, x, yy, z, size=1.1)
        f.box((s * 12.2, 11.4, 2.0), (0.36, 0.36, 2.2), IRON, material="metal", collide=False)
    b.landmark(0.0, 18.0, "The Last Stop")
    b.landmark(130.0, 0.0, "the landing stage")
    # the landing stage: bollards, a boat's worth of rope, a very patient bench
    for x, z in ((140.0, -12.0), (140.0, 12.0), (128.0, -15.0)):
        b.cyl([x, CRYPT_Y + 0.9, z], [1.6, 1.8, 1.6], IRON, material="metal")
        b.cyl([x, CRYPT_Y + 1.9, z], [2.2, 0.4, 2.2], IRON, material="metal")
    _bench(b, 118.0, CRYPT_Y, 14.4, "z-", 6.0)
    _case(Turned(b, (122.6, CRYPT_Y, 14.2)), 2.4, 1.9, 1.2, "#7a5a3a", "gt_label2")


# ================================================================ the Halt
STATION = rect(-388.0, -344.0, -46.0, 46.0)
CLOCK = (-352.0, 0.0)


@_paints
def _paint_halt(x: float, z: float, h: float, n: float, fine: float) -> Optional[str]:
    if x > -312.0 or abs(z) > 136.0 or h > 14.0:
        return None
    if x > -344.0 and abs(z) < 132.0:
        return _check(x, z, COBBLE, COBBLE_DARK)
    if x < -344.0 and 50.0 < abs(z) < 134.0:
        return PATH_DARK if abs(abs(z) - 92.0) < 5.0 or abs(x + 366.0) < 5.0 else LAWN
    return PATH


@_section
def _station(b: ArenaArea, rng: random.Random, land: Ground) -> None:
    """Wraithwood Halt itself: a long gothic front between the two yards,
    the clock tower in the middle of it with the time on all four sides --
    the waiting room on its right hand, the lost property office on its
    left, and the ticket hall through the foot of it."""
    x0, x1, z0, z1 = STATION
    y = HALT_Y
    wall, h = "#b8687a", 14.0
    # three rooms in a row: lost property (north), tickets, the waiting room
    for (a, c, name) in ((z0, -10.0, "lost"), (10.0, z1, "wait")):
        area = rect(x0, x1, a, c)
        inner = "z+" if a < 0 else "z-"
        outer = "z-" if a < 0 else "z+"
        mid = (a + c) / 2.0
        doors = {"x+": [(mid - 3.4, mid + 3.4, 9.2)], outer: [(-376.0, -369.0, 9.2)], inner: [(-366.0, -359.0, 9.2)]}
        wins = {"x+": [(a + 3.6, a + 9.6, 3.0, 9.6, 2), (c - 9.6, c - 3.6, 3.0, 9.6, 5 if a < 0 else 3)],
                "x-": [(a + 5.0, a + 11.0, 3.0, 9.6, 1), (c - 11.0, c - 5.0, 3.0, 9.6, 2)]}
        _hall(b, area, y, h, wall, doors, wins, "#8a6a5a" if name == "wait" else PLANK, decal="gt_brick")
        for k in range(4):
            b.box([(x0 + x1) / 2.0, y + h - 0.5, a + 4.5 + k * (c - a - 9.0) / 3.0], [x1 - x0 - 3.0, 1.0, 1.2], TIMBER_DARK)
        t = Turned(b, ((x0 + x1) / 2.0, y + h + 0.8, mid))
        _roof(t, x1 - x0, c - a, 0.0, 13.0, SLATE, along="w", over=1.6)
        _roof_core(b, rect(x0 + 0.6, x1 - 0.6, a + 0.6, c - 0.6), y + h + 0.8, 11.0, SLATE_DARK, along="z")
        for s, zz in ((-1.0, a), (1.0, c)):
            for q in range(4):
                t.box((0.0, 1.2 + q * 2.6, s * ((c - a) / 2.0 + 1.66)), (36.0 - q * 9.0, 2.6, 0.16), wall, decal="gt_brick")
            t.box((0.0, 6.0, s * ((c - a) / 2.0 + 1.78)), (6.0, 6.0, 0.1), "#ffffff", ry=0.0 if s > 0 else math.pi, decal="gt_rose2", alpha=-1.0,
                  material="neon")
        for cz in (a + 6.0, c - 6.0):
            b.box([-379.0, y + h + 11.0, cz], [3.0, 14.0, 3.0], BRICK)
            b.box([-379.0, y + h + 18.4, cz], [4.0, 0.9, 4.0], STONE_PALE)
            for q in (-0.8, 0.8):
                b.cyl([-379.0 + q, y + h + 19.5, cz], [1.0, 1.4, 1.0], "#b8644a")
        _rig("smoke", (-379.8, y + h + 20.4, a + 6.0, 0))
    # the ticket hall: the way through, open at both ends, under the tower
    hall = rect(x0, x1, -10.0, 10.0)
    _hall(b, hall, y, h, wall, {"x+": [(-4.6, 4.6, 10.6)], "x-": [(-4.6, 4.6, 10.6)], "z-": [(-366.0, -359.0, 9.2)], "z+": [(-366.0, -359.0, 9.2)]},
          {}, FLAG, decal="gt_brick", boards="gt_tile")
    _tower(b)
    # the veranda along the front, columns and a valance
    _canopy(b, x1, x1 + 11.0, z0 + 1.0, -9.0, y + 0.2, 11.0, [(x1 + 9.4, zz) for zz in (z0 + 3.0, -34.0, -22.0, -11.0)], glass=False)
    _canopy(b, x1, x1 + 11.0, 9.0, z1 - 1.0, y + 0.2, 11.0, [(x1 + 9.4, zz) for zz in (11.0, 22.0, 34.0, z1 - 3.0)], glass=False)
    for zz, text in ((-28.0, "LOST PROPERTY"), (28.0, "WAITING ROOM")):
        b.box([x1 + 0.5, y + 10.9, zz], [0.5, 1.9, 13.0], CREAM, r=[0.0, 0.0, 0.0])
        _panel(b, x1 + 0.75, y + 10.9, zz, 12.6, 1.6, sign_decal(text, CREAM, INK, 7.9), "x+", CREAM, 0.08)
    for zz in (-40.0, -17.4, 17.4, 40.0):
        _bench(b, x1 + 1.6, y + 0.2, zz, "x+", 5.0)
    _ticket_hall(b, y)
    _waiting_room(b, y)
    _lost_property(b, y, rng)
    _forecourt(b, land, rng)
    _keep(x0 - 6.0, x1 + 13.0, z0 - 3.0, z1 + 3.0)
    b.landmark(-366.0, 28.0, "the waiting room")
    b.landmark(-366.0, -28.0, "the lost property office")
    b.landmark(-352.0, 0.0, "the clock tower")


def _tower(b: ArenaArea) -> None:
    """The clock tower: up out of the ticket hall's roof to four faces, each
    of them very nearly 3:33, and a hat of slates with a weathervane."""
    cx, cz = CLOCK
    y = HALT_Y + 14.8
    half = 8.0
    _ashlar(b, cx - half, cx + half, y, y + 20.0, cz - half, cz + half, "#b8687a", tile=9.0, decal="gt_brick")
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            b.box([cx + sx * half, y + 11.0, cz + sz * half], [2.6, 22.0, 2.6], STONE_PALE, decal="gt_ashlar")["dw"] = 1
    b.box([cx, y + 20.5, cz], [19.0, 1.0, 19.0], STONE_PALE)
    _ashlar(b, cx - 7.4, cx + 7.4, y + 21.0, y + 36.0, cz - 7.4, cz + 7.4, "#a85a70", tile=8.0, decal="gt_brick")
    b.box([cx, y + 36.6, cz], [18.0, 1.2, 18.0], STONE_PALE)
    for f, (ox, oz) in (("x+", (1.0, 0.0)), ("x-", (-1.0, 0.0)), ("z+", (0.0, 1.0)), ("z-", (0.0, -1.0))):
        g = Front(b, cx + ox * 7.4, y + 28.5, cz + oz * 7.4, f)
        n = 24
        for k in range(n):
            a = k * math.tau / n
            g.box((math.cos(a) * 6.3, math.sin(a) * 6.3, 0.4), (1.7, 1.0, 1.0), STONE_PALE, rz=a + math.pi / 2.0)
        _dial(b, cx + ox * 7.4, y + 28.5, cz + oz * 7.4, 6.0, f, 1)
        # a slit of a window under each, and a gargoyle over the corner
        g.box((0.0, -14.0, 0.06), (3.2, 8.0, 0.12), "#ffffff", decal="gt_lancet2", alpha=-1.0, material="neon", collide=False)
        g.box((0.0, 9.2, 1.4), (1.6, 1.5, 3.2), STONE_DARK)
        g.box((0.0, 9.8, 2.9), (1.3, 1.2, 1.2), STONE)
        for s in (-1.0, 1.0):
            g.box((s * 1.2, 9.8, 1.2), (1.6, 1.8, 0.3), STONE, rz=s * 0.5)
    # the hat: steep, two pitches, not quite straight
    c = Turned(b, (cx, y + 37.2, cz))
    s = 17.0
    for k in range(8):
        c.box((0.0, 1.7, 0.0), (s, 3.6, s), SLATE if k % 2 else SLATE_DARK, decal="gt_shingle", wrap=True)
        s *= 0.80 if k < 3 else 0.72
        c = c.child(0.0, 3.3, 0.0, 0.012, 0.0, 0.03 + 0.012 * k)
    c.box((0.0, 1.6, 0.0), (0.5, 4.0, 0.5), BRASS, material="metal")
    _rig("vane", (*c.at(0.0, 3.6, 0.0), 1))
    _rig("circlers", (cx, y + 44.0, cz, 15.0))


def _ticket_hall(b: ArenaArea, y: float) -> None:
    fl = y + 0.4
    # the window with nobody's head in it, the board, the fire bucket
    for s in (-1.0, 1.0):
        x = -376.0
        b.box([x, fl + 2.2, s * 6.6], [9.0, 4.4, 3.6], TIMBER, decal="gt_planks")["dw"] = 1
        b.box([x, fl + 4.6, s * 6.4], [9.6, 0.4, 4.4], TIMBER_DARK)
        b.box([x, fl + 10.0, s * 7.8], [9.0, 3.0, 1.2], TIMBER)
        for q in range(6):
            b.box([x - 3.6 + q * 1.44, fl + 6.6, s * 5.4], [0.2, 3.8, 0.2], BRASS, material="metal")
        _panel(b, x, fl + 10.0, s * 7.2 - (0.0), 7.4, 1.6, sign_decal("SINGLES ONLY", INK, "#ffd86a", 4.6), "z-" if s > 0 else "z+", INK, 0.1)
    _rig("headless", (-376.0, fl, 8.0, math.pi))
    _panel(b, -352.0, y + 7.2, -8.6, 8.4, 7.0, "gt_board", "z+", INK, 0.2)
    _panel(b, -352.0, y + 7.2, 8.6, 7.0, 7.0, "gt_map", "z-", CREAM, 0.2)
    for x in (-383.0, -349.0):
        _hung(x, y + 13.4, 0.0, 2.4, 0)
    b.box([-366.0, fl + 0.02, 0.0], [30.0, 0.04, 6.0], "#8a2a4a", decal="gt_carpet", collide=False)["dw"] = 1


def _waiting_room(b: ArenaArea, y: float) -> None:
    """They have been waiting a hundred years and are being very good about
    it."""
    fl = y + 0.4
    # benches back to back down the middle, a stove, the fire, the notice
    for zz in (20.0, 27.0, 34.0):
        for s in (-1.0, 1.0):
            _pew(b, -372.0 if zz != 27.0 else -371.0, fl, zz + s * 1.6, "z+" if s > 0 else "z-", 11.0)
    for k, (x, zz, facing) in enumerate(((-375.0, 21.7, 0.0), (-370.0, 21.7, 0.0), (-374.0, 18.3, math.pi), (-372.0, 28.7, 0.0),
                                         (-368.4, 25.3, math.pi), (-374.6, 35.7, 0.0), (-370.4, 32.3, math.pi))):
        _rig("waiting", (x, fl + 1.2, zz, facing, k))
    b.box([-386.0, fl + 4.0, 28.0], [2.6, 8.0, 9.0], STONE_DARK, decal="gt_ashlar")["dw"] = 1
    b.box([-384.6, fl + 2.2, 28.0], [0.3, 4.0, 5.0], INK, collide=False)
    b.box([-384.6, fl + 6.0, 28.0], [2.0, 0.6, 10.0], TIMBER_DARK)
    _rig("flames", (-384.2, fl + 0.3, 28.0, 2.0))
    _dial(b, -386.6, fl + 9.9, 28.0, 1.8, "x+")
    b.box([-352.0, fl + 2.0, 42.0], [6.0, 4.0, 3.0], TIMBER, decal="gt_planks")["dw"] = 1
    b.box([-352.0, fl + 4.2, 42.0], [6.6, 0.4, 3.6], TIMBER_DARK)
    for k in range(4):
        b.cyl([-354.0 + k * 1.3, fl + 4.9, 42.0], [0.9, 1.0, 0.9], (CREAM, "#7ac8ff", CREAM, "#ff9ab8")[k])
    _panel(b, -352.0, y + 8.6, 44.6, 12.0, 2.4, sign_decal("TEA (COLD SINCE 1926)", CREAM, INK, 5.0), "z-", CREAM, 0.2)
    _panel(b, -348.4 - 10.0, y + 7.6, 11.4, 9.0, 3.0, sign_decal("PLEASE BE PATIENT", CREAM, CRIMSON, 3.0), "z+", CREAM, 0.2)
    b.box([-349.4, fl + 4.6, 15.0], [2.0, 9.2, 2.6], TIMBER_DARK)
    _dial(b, -350.4, fl + 7.4, 15.0, 1.0, "x-")
    for x, zz in ((-378.0, 16.0), (-360.0, 38.0)):
        _hung(x, y + 13.4, zz, 2.6, 0)
    for x, zz, yaw in ((-386.5, 11.6, 0.0), (-386.5, 44.4, math.pi / 2.0)):
        _sticker(b, [x + 2.6, y + 11.6, zz + (2.0 if yaw == 0.0 else -2.0)], [5.0, 5.0, 0.05], "gt_web", yaw)
    b.box([-366.0, fl + 0.03, 27.0], [9.0, 0.04, 22.0], "#8a2a4a", decal="gt_carpet", collide=False)["dw"] = 1


def _lost_property(b: ArenaArea, y: float, rng: random.Random) -> None:
    """Lost property: umbrellas, a leg, a great many hats, and the heads
    they were on.  The heads look round when you come in."""
    fl = y + 0.4
    # shelves down the long walls, heads on them (the client's: they turn)
    heads = []
    for s, zz in ((-1.0, -43.4), (1.0, -12.6)):
        for a, c in ((-386.0, -378.0), (-357.0 if s > 0 else -367.0, -346.6)):
            for k in range(3):
                b.box([(a + c) / 2.0, fl + 2.4 + k * 2.7, zz], [c - a, 0.35, 2.4], TIMBER)
                n = int((c - a) // 2.4)
                for q in range(n):
                    if rng.random() < 0.72:
                        heads.append((a + (q + 0.5) * (c - a) / n, fl + 2.6 + k * 2.7, zz, rng.randrange(8)))
            for e in (a + 0.2, c - 0.2):
                b.box([e, fl + 4.6, zz], [0.4, 9.2, 2.5], TIMBER_DARK)
    for h in heads:
        _rig("heads", h)
    # the counter, a bell to ring, cases in a heap, an umbrella stand
    b.box([-366.0, fl + 2.0, -28.0], [2.6, 4.0, 14.0], TIMBER, decal="gt_planks")["dw"] = 1
    b.box([-366.0, fl + 4.2, -28.0], [3.4, 0.4, 15.0], TIMBER_DARK)
    b.cyl([-366.0, fl + 4.7, -24.0], [1.0, 0.6, 1.0], BRASS, material="metal")
    _panel(b, -384.6 - 2.0, y + 10.0, -28.0, 12.0, 2.6, sign_decal("IF YOU CAN SEE IT, IT'S YOURS", CREAM, INK, 4.6), "x+", CREAM, 0.2)
    f = Front(b, -352.0, fl, -39.0, "z+")
    _case(f.lean(0.0, 0.0, 0.0), 6.0, 4.0, 3.0, "#8a4a3a", "gt_label1")
    _case(f.lean(0.6, 4.0, 0.0), 4.6, 3.0, 2.6, "#3a7a8a", "gt_label4")
    _case(f.lean(-4.8, 0.0, 0.6), 3.0, 5.0, 3.0, "#6a4a9a", "gt_label2")
    b.cyl([-347.8, fl + 1.4, -16.0], [2.2, 2.8, 2.2], BRASS, material="metal")
    for k in range(4):
        a = k * 1.7
        _rod(b, (-347.8 + math.cos(a) * 0.5, fl + 1.0, -16.0 + math.sin(a) * 0.5), (-347.8 + math.cos(a) * 1.4, fl + 5.4, -16.0 + math.sin(a) * 1.4), 0.4,
             (INK, CRIMSON, "#3a7a6a", MIDNIGHT)[k])
    # a wooden leg, a tuba, a pram: a few of the things people get off without
    b.box([-384.0, fl + 1.6, -20.0], [0.9, 3.2, 0.9], "#c8a088")
    b.box([-383.7, fl + 0.3, -20.0], [1.8, 0.6, 1.0], INK)
    b.box([-383.0, fl + 2.0, -36.0], [4.4, 1.8, 2.8], MIDNIGHT)
    b.box([-384.6, fl + 3.4, -36.0], [1.6, 1.8, 2.8], MIDNIGHT)
    for dx in (-1.6, 1.6):
        for dz in (-1.5, 1.5):
            b.cyl([-383.0 + dx, fl + 0.7, -36.0 + dz], [1.4, 0.2, 1.4], IRON, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    for x, zz in ((-378.0, -36.0), (-358.0, -18.0)):
        _hung(x, y + 13.4, zz, 2.6, 0 if zz < -20 else 3)


def _forecourt(b: ArenaArea, land: Ground, rng: random.Random) -> None:
    """In front: the founder's statue (they never did find the head), a
    hearse of an omnibus, beds of black roses, and a yard each side for
    carriages that have had their last journey."""
    y = HALT_Y
    b.box([-326.0, y + 0.5, 0.0], [9.0, 1.0, 9.0], STONE_DARK)
    b.box([-326.0, y + 1.3, 0.0], [7.0, 0.6, 7.0], STONE)
    b.box([-326.0, y + 3.6, 0.0], [4.4, 4.0, 4.4], STONE_PALE, decal="gt_ashlar")["dw"] = 1
    _panel(b, -323.8, y + 3.6, 0.0, 3.8, 2.6, sign_decal("OUR FOUNDER (MOST OF)", STONE_PALE, INK, 1.4), "x+", STONE_PALE, 0.08)
    f = Front(b, -326.0, y + 5.6, 0.0, "x+")
    for s in (-1.0, 1.0):
        f.box((s * 0.55, 1.2, 0.0), (0.9, 2.4, 1.0), STONE)
        f.box((s * 1.4, 3.6, 0.3), (0.7, 2.2, 0.8), STONE, rx=-0.5 if s > 0 else 0.1)
    f.box((0.0, 3.6, 0.0), (2.1, 2.6, 1.2), STONE_PALE)
    f.box((0.0, 5.05, 0.0), (0.8, 0.4, 0.8), STONE)
    f.box((1.8, 3.0, 1.7), (1.9, 1.9, 1.9), STONE)
    f.box((1.8, 4.4, 1.7), (1.4, 1.3, 1.4), STONE_DARK)
    f.box((1.8, 4.0, 1.7), (2.4, 0.3, 2.4), STONE_DARK)
    for k in range(24):
        a = k * math.tau / 24.0
        b.box([-326.0 + math.cos(a) * 7.0, y + 0.3, math.sin(a) * 7.0], [1.3, 0.6 + 0.3 * (k % 3), 1.3], ("#3a2048", "#5a2a5a", "#2f6a58")[k % 3], collide=False)
    _keep(-335.0, -317.0, -9.0, 9.0)
    # the omnibus: black, plumed, wheels like cobwebs; whatever draws it has gone
    f = Front(b, -322.0, y, 46.0, "x+")
    f.box((0.0, 4.6, 0.0), (12.0, 5.2, 5.4), "#2a2444", decal="gt_planks", wrap=True)
    f.box((0.0, 7.5, 0.0), (13.0, 0.6, 6.2), INK)
    f.box((0.0, 1.9, 0.0), (11.0, 0.5, 4.4), BRASS, material="metal")
    for u in (-3.6, 0.0, 3.6):
        f.box((u, 5.3, 2.72), (2.6, 2.6, 0.1), SPECTRE, decal="gt_win5", material="neon", collide=False)
    for u in (-5.6, 5.6):
        for w in (-2.5, 2.5):
            f.box((u, 8.9, w), (0.5, 2.2, 0.5), "#6a4ab0")
            f.box((u, 10.2, w), (1.0, 1.2, 1.0), "#8a6ad8")
        for w in (-2.9, 2.9):
            f.cyl((u * 0.72, 1.7, w), (3.4, 0.4, 3.4), IRON, rx=math.pi / 2.0)
            f.cyl((u * 0.72, 1.7, w), (1.0, 0.6, 1.0), BRASS, rx=math.pi / 2.0)
    f.box((7.2, 3.4, 0.0), (2.4, 0.5, 4.0), TIMBER_DARK)
    f.box((8.2, 4.4, 0.0), (0.4, 2.0, 4.0), TIMBER_DARK)
    _keep(-326.0, -318.0, 36.0, 57.0)
    # the dead carriages' yard: three old coaches going back to nature
    for x, z, yaw, colour in ((-376.0, -92.0, 0.0, "#5a7a5a"), (-370.0, -108.0, 0.0, "#7a5a4a"), (-372.0, 94.0, 0.0, "#4a5a7a")):
        f = Front(b, x, y, z, "z+")
        f.box((0.0, 1.0, 0.0), (18.0, 1.0, 5.4), IRON, material="metal")
        f.box((0.0, 4.8, 0.0), (19.0, 6.6, 6.4), colour, decal="gt_planks", wrap=True)
        f.box((0.0, 8.4, 0.0), (19.6, 0.7, 7.2), SLATE_DARK)
        for u in (-6.0, -2.0, 2.0, 6.0):
            for w in (-3.25, 3.25):
                f.box((u, 5.8, w), (2.4, 2.6, 0.1), INK, collide=False)
        for w, ry in ((3.33, 0.0), (-3.33, math.pi)):
            f.box((2.0 if w > 0 else -4.0, 5.0, w), (12.0, 6.4, 0.06), "#ffffff", ry=ry, decal="gt_ivy", alpha=-1.0, collide=False)
        b.box([x + 5.0, y + 9.6, z], [5.0, 2.0, 4.0], LEAVES["crimson"][1], decal="gt_leaf")["dw"] = 1
        _keep(x - 12.0, x + 12.0, z - 6.0, z + 6.0)
    # railings and gates along the forecourt's edge
    for s in (-1.0, 1.0):
        _railing(b, -313.0, s * 12.0, -313.0, s * 48.0, y, 3.6, 6.0)
        _railing(b, -313.0, s * 62.0, -313.0, s * 104.0, y, 3.6, 6.0)
        for zz in (12.0, 48.0, 62.0, 104.0):
            b.box([-313.0, y + 3.0, s * zz], [2.0, 6.0, 2.0], STONE)
            _urn(b, -313.0, y + 6.0, s * zz)
    b.box([-313.0, y + 12.6, 0.0], [0.8, 3.0, 22.0], IRON, material="metal")
    for s in (-1.0, 1.0):
        b.box([-313.0, y + 9.0, s * 10.9], [1.6, 12.0, 1.0], STONE)
    for face, dx in (("x-", -0.44), ("x+", 0.44)):
        _panel(b, -313.0 + dx, y + 12.6, 0.0, 19.0, 2.4, sign_decal("NOW LEAVING: PERHAPS" if face == "x-" else "WRAITHWOOD HALT", INK, "#7dffc4", 7.9),
               face, INK, 0.08)
    _keep(-316.0, -310.0, -106.0, 106.0)


# ================================================================= the glen
@_plans
def _plan_glen(land: Ground) -> None:
    _pad("ball", rect(GLEN[0] - 18.0, GLEN[0] + 18.0, GLEN[1] - 16.0, GLEN[1] + 16.0), GLEN_Y, 8.0, land)


@_paints
def _paint_glen(x: float, z: float, h: float, n: float, fine: float) -> Optional[str]:
    d = math.hypot((x - GLEN[0]) / 1.1, z - GLEN[1])
    if d > 62.0 or h > 23.0 or z > -92.0:
        return None
    ring = int(d // 7.0)
    if d < 17.0:
        return _check(x, z, "#6fd8d0", "#58b8c8")
    return ("#2f8f98", "#37a59a")[ring % 2] if fine < 0.55 else "#7f66c0"


@_section
def _glen(b: ArenaArea, rng: random.Random, land: Ground) -> None:
    """The mushroom glen: toadstools as big as bandstands, all of them lit,
    and in the middle of them the ghosts' ball, which was a one-night
    engagement."""
    gx, gz = GLEN
    y = PADS["ball"]
    # the floor: a disc of old marble inlaid with a star
    b.cyl([gx, y + 0.15, gz], [31.0, 0.3, 31.0], "#8fb8e0")
    b.cyl([gx, y + 0.2, gz], [28.6, 0.36, 28.6], "#cfe6ff")
    b.box([gx, y + 0.42, gz], [24.0, 0.04, 24.0], "#ffffff", decal="gt_spell", alpha=-1.0, material="neon", collide=False)["dw"] = 1
    _rig("ball", (gx, y + 0.4, gz, 11.0))
    # the band, on a cap of its own, and the biggest horn in the wood
    _bigcap(b, gx, y, gz - 23.0, 15.0, 3.0, "#ff7ad8")
    _rig("band", (gx, y + 3.0 + 2.2, gz - 23.0, 0.0))
    # great toadstools round it: steps up out of the glen for anybody nimble
    # (how high each one's top is over the floor: a jump at a time up either side)
    ring = ((-30.0, -14.0, 15.0, 7.4, SPECTRE), (-41.0, -1.0, 12.0, 14.6, "#ff7ad8"), (-52.0, -12.0, 13.0, 21.8, "#7ac8ff"), (-50.0, -28.0, 17.0, 29.0, SPECTRE),
            (30.0, -10.0, 16.0, 7.4, "#ffb84a"), (42.0, 3.0, 13.0, 14.6, SPECTRE), (53.0, -8.0, 13.0, 21.8, "#ff7ad8"), (54.0, -25.0, 16.0, 28.6, "#7ac8ff"),
            (-26.0, 17.0, 13.0, 8.0, "#7ac8ff"), (27.0, 19.0, 12.0, 7.6, SPECTRE), (-16.0, -41.0, 12.0, 12.0, "#ffb84a"), (18.0, -43.0, 14.0, 15.6, SPECTRE),
            (0.0, -60.0, 18.0, 25.0, "#ff7ad8"))
    for dx, dz, w, up, colour in ring:
        x, z = gx + dx, gz + dz
        base = land.low(rect(x - 2.0, x + 2.0, z - 2.0, z + 2.0)) - 0.3
        _bigcap(b, x, base, z, w, y + up - base - w * 0.2925, colour)
    # little ones everywhere, seats of them round the floor
    for k in range(10):
        a = (k + 0.5) * math.tau / 10.0
        x, z = gx + math.sin(a) * 18.6, gz + math.cos(a) * 18.6
        if abs(z - (gz - 23.0)) < 8.0 and abs(x - gx) < 9.0:
            continue
        ground_y = land.height(x, z)
        b.box([x, ground_y + 0.7, z], [0.9, 1.4, 0.9], "#e8e4ff")
        b.box([x, ground_y + 1.55, z], [2.6, 0.6, 2.6], ("#ff7ad8", SPECTRE, "#ffb84a", "#7ac8ff")[k % 4])
    _keep(gx - 21.0, gx + 21.0, gz - 32.0, gz + 21.0)

    def free(x: float, z: float) -> bool:
        return not _blocked(x, z, 2.0) and _off_line(x, z) > 10.0 and land.height(x, z) < 23.0

    def little(x: float, z: float) -> bool:
        gy = land.height(x, z)
        if any(abs(land.height(x + dx, z + dz) - gy) > 0.01 for dx in (-1.8, 1.8) for dz in (-1.8, 1.8)):
            return False
        c = rng.choice((SPECTRE, "#ff7ad8", "#7ac8ff", "#ffb84a"))
        for k in range(rng.randrange(2, 5)):
            dx, dz = (0.0, 0.0) if k == 0 else (rng.uniform(-2.0, 2.0), rng.uniform(-2.0, 2.0))
            _toadstool(b, x + dx, gy, z + dz, rng.uniform(0.7, 1.7) if k else rng.uniform(1.6, 3.2), c)
        _keep(x, x, z, z, 2.4)
        return True
    scatter(rng, rect(gx - 66.0, gx + 66.0, -240.0, -100.0), 26, 1800, free, little)
    for k, (x, z) in enumerate(((gx - 24.0, gz - 28.0), (gx + 25.0, gz - 26.0), (gx - 24.0, gz + 26.0), (gx + 23.0, gz + 28.0))):
        gy = land.height(x, z)
        b.box([x, gy + 5.0, z], [0.6, 10.0, 0.6], BARK_DARK)
        b.box([x, gy + 10.2, z], [1.4, 0.6, 1.4], BARK)
        _keep(x, x, z, z, 1.6)
        _rig("strings", (x, gy + 9.8, z, gx, y + 15.0, gz, k))
    b.mark("perch", gx - 50.0, y + 29.0, gz - 28.0)
    b.mark("perch", gx + 54.0, y + 28.6, gz - 25.0)
    b.landmark(gx, gz, "the mushroom glen")


def _bigcap(b: ArenaArea, x: float, y: float, z: float, w: float, h: float, colour: str) -> None:
    """A toadstool you can stand on: a stalk with a frill, gills that glow,
    a cap in three broad steps with pale spots on it."""
    s = w * 0.24
    pale, deep = _mix(colour, "#ffffff", 0.55), _mix(colour, "#2a1450", 0.28)
    b.box([x, y + h / 2.0, z], [s, h, s], "#e8e4ff")
    b.box([x, y + h / 2.0, z], [s * 1.34, h * 0.94, s * 0.6], "#d0c8f4")
    b.box([x, y + h / 2.0, z], [s * 0.6, h * 0.94, s * 1.34], "#d0c8f4")
    b.box([x, y + h * 0.66, z], [s * 1.9, 0.5, s * 1.9], "#f4f0ff")
    t = w * 0.075
    b.box([x, y + h - 0.12, z], [w * 0.86, 0.24, w * 0.86], pale, material="neon", collide=False)
    b.box([x, y + h + t * 0.9, z], [w, t * 1.8, w * 0.78], colour, studs=True)
    b.box([x, y + h + t * 0.86, z], [w * 0.78, t * 1.72, w], colour, studs=True)
    b.box([x, y + h + t * 2.6, z], [w * 0.68, t * 1.6, w * 0.68], deep, studs=True)
    b.box([x, y + h + t * 3.65, z], [w * 0.36, t * 0.5, w * 0.36], colour, studs=True)
    for k in range(5):
        a = k * 1.257 + w
        r = w * 0.40
        b.box([x + math.cos(a) * r * 0.86, y + h + t * 1.86, z + math.sin(a) * r * 0.86], [w * 0.12, 0.14, w * 0.12], pale, collide=False, material="neon")
    _rig("spores", (x, y + h, z, w))
    _keep(x - w / 2.0, x + w / 2.0, z - w / 2.0, z + w / 2.0, 0.6)


# =========================================================== the left luggage
@_plans
def _plan_heap(land: Ground) -> None:
    _pad("heap", rect(HEAP[0] - 34.0, HEAP[0] + 34.0, HEAP[1] - 26.0, HEAP[1] + 26.0), HEAP_Y, 10.0, land)


@_paints
def _paint_heap(x: float, z: float, h: float, n: float, fine: float) -> Optional[str]:
    if abs(h - HEAP_Y) > 0.6 or abs(x - HEAP[0]) > 38.0 or abs(z - HEAP[1]) > 30.0:
        return None
    return _check(x, z, "#b08ac8", "#9474b4")


@_section
def _heap(b: ArenaArea, rng: random.Random, land: Ground) -> None:
    """The Left Luggage: what nobody has called for in a hundred years.  It
    has been growing.  A hill of cases as big as sheds, stairs of hat boxes
    up it two ways, and at the bottom a trunk with its lid open and
    somebody's whole front room inside."""
    x0, z0 = HEAP
    y = PADS["heap"]
    hide = ("#8a4a3a", "#3a6a8a", "#6a4a9a", "#2f7a6a", CRIMSON, "#a8743a", "#4a5a9a")

    def case(dx: float, v: float, dz: float, w: float, h: float, d: float, c: int, label: int, facing: str = "z+") -> None:
        _case(Front(b, x0 + dx, y + v, z0 + dz, facing), w, h, d, hide[c % 7], "gt_label%d" % label if label else "")
    # the heap itself, from the bottom: every top a landing, no rise over eight
    case(-20.0, 0.0, 4.0, 22.0, 7.0, 16.0, 0, 1)
    case(4.0, 0.0, -1.0, 24.0, 7.6, 17.0, 1, 2, "z-")
    case(24.0, 0.0, 8.0, 16.0, 6.6, 15.0, 5, 4)
    case(-8.0, 0.0, 18.0, 20.0, 7.0, 12.0, 3, 3)
    case(12.0, 0.0, 17.0, 14.0, 7.2, 12.0, 6, 1)
    case(-14.0, 7.6, 8.0, 18.0, 7.0, 13.0, 4, 2)
    case(6.0, 7.8, 5.0, 19.0, 7.4, 14.0, 2, 4, "z-")
    case(22.0, 7.2, 11.0, 12.0, 6.8, 12.0, 3, 0)
    case(-3.0, 15.4, 9.0, 18.0, 7.0, 12.0, 5, 1)
    case(12.0, 15.6, 9.0, 11.0, 6.6, 11.0, 0, 3)
    case(3.0, 22.6, 9.6, 13.0, 6.4, 9.0, 1, 2, "z-")
    top = y + 29.4
    b.box([x0 + 3.0, top + 0.2, z0 + 9.6], [8.0, 0.5, 6.0], "#f6ecd2", studs=True)
    # an umbrella up over the summit, somebody's
    _rod(b, (x0 + 6.0, top, z0 + 9.6), (x0 + 7.2, top + 15.0, z0 + 9.6), 0.8, TIMBER_DARK)
    b.box([x0 + 6.0, top + 1.2, z0 + 9.6], [0.8, 2.4, 0.8], TIMBER_DARK)
    c = Turned(b, (x0 + 7.2, top + 14.0, z0 + 9.6), 0.0, 0.0, -0.10)
    for k in range(8):
        a = k * math.tau / 8.0
        g = c.child(0.0, 0.0, 0.0, 0.0, a, 0.0)
        g.box((0.0, -1.5, 5.6), (8.8, 0.3, 11.6), CRIMSON if k % 2 else "#f6ecd2", rx=0.36)
    c.box((0.0, 1.0, 0.0), (0.8, 2.0, 0.8), BRASS, material="metal")
    # hat boxes, a stair each side: round ones west, square ones east
    for k, (dx, dz, h) in enumerate(((-37.0, 4.0, 2.0), (-34.0, 9.0, 4.2), (-28.4, 14.6, 5.6))):
        b.cyl([x0 + dx, y + h / 2.0, z0 + dz], [6.6, h, 6.6], (CREAM, "#ff9ab8", "#8ad0ff")[k])
        b.cyl([x0 + dx, y + h - 0.5, z0 + dz], [7.0, 0.9, 7.0], (CRIMSON, "#6a4ab0", MIDNIGHT)[k])
    for k, (dx, dz, h) in enumerate(((36.0, 6.0, 2.0), (34.4, 12.4, 4.4))):
        b.box([x0 + dx, y + h / 2.0, z0 + dz], [5.4, h, 5.4], ("#8ad0ff", CREAM)[k], decal="gt_hide")["dw"] = 1
        b.box([x0 + dx, y + h - 0.5, z0 + dz], [5.8, 0.9, 5.8], (MIDNIGHT, CRIMSON)[k])
    # steps between the tiers: a crate, a hamper, a cello case
    for dx, v, dz, s, h, c2 in ((-24.6, 7.0, 0.6, 4.4, 2.6, "#c8a070"), (-22.6, 7.0, 5.0, 4.0, 5.0, "#a8743a"), (16.0, 7.6, -3.0, 4.4, 2.8, "#c8a070"),
                                (18.0, 7.2, 3.6, 4.2, 5.2, "#7a5a3a"), (-11.0, 14.6, 4.4, 4.0, 2.4, "#c8a070"), (-8.6, 14.6, 11.0, 4.0, 5.0, "#a8743a"),
                                (14.6, 14.0, 13.6, 4.0, 4.6, "#c8a070"), (-3.4, 22.4, 6.4, 4.0, 2.6, "#a8743a"), (11.4, 22.2, 12.0, 4.0, 3.0, "#7a5a3a")):
        b.box([x0 + dx, y + v + h / 2.0, z0 + dz], [s, h, s], c2, decal="gt_boards")["dw"] = 1
    _trunk_room(b, x0 - 19.0, y, z0 - 17.0)
    # other people's things: a globe, a birdcage, a tuba, a grandfather clock lying down
    gx, gz = x0 + 26.0, z0 - 12.0
    b.box([gx, y + 0.5, gz], [4.0, 1.0, 4.0], TIMBER_DARK)
    b.box([gx, y + 2.0, gz], [0.8, 2.4, 0.8], BRASS, material="metal")
    _rig("globe", (gx, y + 6.4, gz, 7.0))
    b.box([gx, y + 6.4, gz], [4.6, 4.6, 4.6], INK, alpha=0.0)
    f = Front(b, x0 + 14.0, y, z0 - 15.0, "z-")
    f.box((0.0, 1.6, 0.0), (15.0, 3.2, 4.4), TIMBER, decal="gt_planks", wrap=True)
    f.box((-6.0, 1.8, 0.0), (5.0, 3.6, 5.0), TIMBER_DARK)
    f.box((-9.4, 2.0, 0.0), (1.8, 3.0, 4.0), TIMBER_DARK)
    b.box([x0 + 20.0, y + 3.64, z0 - 15.0], [3.6, 0.1, 3.6], "#ffffff", decal="gt_dial", alpha=-1.0, collide=False)["dw"] = 1
    cx, cz = x0 - 34.0, z0 - 10.0
    b.cyl([cx, y + 0.4, cz], [7.0, 0.8, 7.0], BRASS, material="metal")
    for k in range(12):
        a = k * math.tau / 12.0
        _rod(b, (cx + math.cos(a) * 3.0, y + 0.8, cz + math.sin(a) * 3.0), (cx + math.cos(a) * 3.0, y + 7.2, cz + math.sin(a) * 3.0), 0.22, BRASS, material="metal")
        _rod(b, (cx + math.cos(a) * 3.0, y + 7.2, cz + math.sin(a) * 3.0), (cx, y + 10.4, cz), 0.22, BRASS, material="metal")
    b.box([cx, y + 4.0, cz], [5.0, 6.4, 5.0], BRASS, alpha=0.0)
    b.box([cx, y + 10.8, cz], [0.8, 1.0, 0.8], BRASS, material="metal")
    _rig("canary", (cx, y + 4.4, cz))
    _sign(b, x0 + 2.0, y + 9.4, z0 - 9.6 - 0.5, 16.0, 2.8, "LEFT LUGGAGE -- COLLECT BY 1926", "z-", CREAM, CRIMSON, TIMBER_DARK)
    _rig("peepers", (x0 - 14.0, y + 14.6, z0 + 14.6))
    _keep(x0 - 42.0, x0 + 40.0, z0 - 26.0, z0 + 27.0)
    b.mark("perch", x0 + 3.0, top + 0.45, z0 + 8.6)
    b.landmark(x0, z0, "the left luggage")


def _trunk_room(b: ArenaArea, x: float, y: float, z: float) -> None:
    """A cabin trunk stood on end, open like a wardrobe: go in, and it is
    somebody's front room, fire lit, kettle on."""
    w, d, h = 22.0, 15.0, 13.0
    area = rect(x - w / 2.0, x + w / 2.0, z - d / 2.0, z + d / 2.0)
    x0, x1, z0, z1 = area
    hide = "#7a3a4a"
    for a, c, e, g in ((x0, x1, z1 - 1.2, z1), (x0, x0 + 1.2, z0, z1 - 1.2), (x1 - 1.2, x1, z0, z1 - 1.2)):
        _wrap(b.box([(a + c) / 2.0, y + h / 2.0, (e + g) / 2.0], [c - a, h, g - e], hide, decal="gt_hide"))
    # the front: open eight wide, the doors standing back on their hinges
    for a, c in ((x0 + 1.2, x - 4.2), (x + 4.2, x1 - 1.2)):
        _wrap(b.box([(a + c) / 2.0, y + h / 2.0, z0 + 0.6], [c - a, h, 1.2], hide, decal="gt_hide"))
    b.box([x, y + h - 1.2, z0 + 0.6], [8.4, 2.4, 1.2], hide)
    for s in (-1.0, 1.0):
        _wrap(b.box([x + s * 5.4, y + 5.2, z0 - 2.0], [1.0, 10.4, 4.0], hide, decal="gt_hide"))
        for v in (2.0, 8.6):
            b.box([x + s * 4.6, y + v, z0 - 0.3], [1.0, 1.2, 1.0], BRASS, material="metal")
    b.box([x, y + h + 0.5, z], [w + 0.8, 1.0, d + 0.8], hide, decal="gt_hide")["dw"] = 1
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            for v in (0.9, h - 0.1):
                b.box([x + sx * (w / 2.0 - 0.6), y + v, z + sz * (d / 2.0 - 0.6)], [2.4, 2.4, 2.4], BRASS, material="metal")
    b.box([x, y + 0.2, z], [w - 2.4, 0.4, d - 2.4], "#8a5a4a", decal="gt_boards")["dw"] = 1
    fl = y + 0.4
    b.box([x, fl + 0.03, z - 0.4], [9.0, 0.04, 7.0], "#8a2a4a", decal="gt_carpet", collide=False)["dw"] = 1
    # papered walls, a fire, a chair, a lamp, a picture of the trunk
    for k in range(3):
        _panel(b, x - 6.4 + k * 6.4, fl + 6.2, z1 - 1.2, 6.2, 11.6, "gt_timber3", "z-", ("#c8a0d8", "#d8b0e0", "#c8a0d8")[k], 0.12)
    b.box([x + 7.6, fl + 3.0, z1 - 2.4], [4.6, 6.0, 2.2], STONE_DARK, decal="gt_ashlar")["dw"] = 1
    b.box([x + 7.6, fl + 1.8, z1 - 3.55], [2.6, 3.2, 0.2], INK, collide=False)
    _rig("flames", (x + 7.6, fl + 0.3, z1 - 3.9, 1.3))
    _sign(b, x - 1.0, fl + 7.6, z1 - 1.4, 4.4, 3.4, "HOME", "z-", "#ffe8b0", CRIMSON, BRASS, 0.3)
    b.box([x - 7.0, fl + 1.1, z1 - 3.4], [4.6, 2.2, 3.4], CRIMSON)
    b.box([x - 7.0, fl + 3.2, z1 - 2.2], [4.6, 3.0, 1.0], CRIMSON)
    for s in (-1.0, 1.0):
        b.box([x - 7.0 + s * 2.0, fl + 2.4, z1 - 3.6], [0.7, 1.4, 3.0], _mix(CRIMSON, INK, 0.3))
    _table(b, x - 1.6, fl, z1 - 4.0, 1.4)
    _rig("candles", (x - 1.6, fl + 2.5, z1 - 4.0, 1))
    b.box([x - 8.4, fl + 4.6, z0 + 3.2], [2.2, 9.2, 3.4], TIMBER, decal="gt_books")["dw"] = 1
    _hung(x + 2.0, y + h, z, 2.2, 0)
    b.landmark(x, z, "the trunk")


# ============================================================== the far side
TOLL = rect(316.0, 344.0, -14.0, 14.0)
TOLL_HOUSE = rect(346.0, 364.0, -34.0, -16.0)
MOONDIAL = (354.0, 24.0)
BOX = rect(284.0, 308.0, -226.0, -202.0)          # the signal box's floor, balcony and all


@_plans
def _plan_east(land: Ground) -> None:
    _pad("toll", rect(312.0, 368.0, -38.0, 38.0), 39.0, 14.0, land)
    land.flatten(rect(264.0, 276.0, -10.0, 10.0), TOP_Y, 6.0)
    _pad("tower", rect(278.0, 314.0, -230.0, -194.0), 46.0, 8.0, land)
    _pad("garden", rect(264.0, 324.0, 182.0, 234.0), 30.0, 10.0, land)


@_paints
def _paint_east(x: float, z: float, h: float, n: float, fine: float) -> Optional[str]:
    if x < 244.0:
        return None
    if 312.0 < x < 368.0 and abs(z) < 38.0:
        if math.hypot(x - MOONDIAL[0], z - MOONDIAL[1]) < 12.0:
            return "#8fa8e0"
        return PATH if abs(z) < 7.0 else ("#b08a4a" if fine > 0.2 else HEATH)
    if abs(z) < 60.0 and 246.0 < x < 392.0:
        return HEATH if fine < 0.15 else ("#b08a4a" if fine > 0.75 else MOSS_HIGH)
    if 262.0 < x < 326.0 and 180.0 < z < 236.0:
        bed = int(math.floor((z - 2.0) / 8.0)) % 2
        return "#6a4a5a" if bed and 266.0 < x < 322.0 else "#58a05a"
    return None


def _climb(b: ArenaArea, land: Ground, x0: float, x1: float, z0: float, z1: float, y0: float, y1: float) -> None:
    _steps(b, "x", x0, x1, z0 + 0.1, z1 - 0.1, y0 + 0.06, y1 + 0.06, STONE, min(y0, y1) - 6.0, edge=STONE_PALE)
    _keep(min(x0, x1) - 2.0, max(x0, x1) + 2.0, z0 - 1.0, z1 + 1.0)


@_section
def _toll(b: ArenaArea, rng: random.Random, land: Ground) -> None:
    """The toll ridge: the great bell that rings when the 3:33 is on its way,
    in a tower you can see from the station; the keeper's house, with a gate
    across nothing in particular; and a moondial, which is always right."""
    y = PADS["toll"]
    x0, x1, z0, z1 = TOLL
    cx, cz = (x0 + x1) / 2.0, 0.0
    _ashlar(b, x0, x1, y, y + 4.6, z0, z1, STONE_DARK, tile=10.0)
    b.box([cx, y + 4.8, cz], [x1 - x0 + 0.8, 0.5, z1 - z0 + 0.8], STONE_PALE, studs=True)
    top = y + 5.05
    for s in (-1.0, 1.0):
        near = cx + s * ((x1 - x0) / 2.0 + 8.6)
        _steps(b, "x", near, cx + s * (x1 - x0) / 2.0, -5.0, 5.0, y, top, STONE, y - 0.4, edge=STONE_PALE)
        for zz in (-6.0, 6.0):
            b.box([cx + s * ((x1 - x0) / 2.0 + 1.0), y + 3.4, zz], [2.4, 6.8, 2.0], STONE)
            _urn(b, cx + s * ((x1 - x0) / 2.0 + 1.0), y + 6.8, zz)
        for a, c in ((-13.4, -6.4), (6.4, 13.4)):
            b.box([cx + s * 13.4, top + 0.9, (a + c) / 2.0], [0.9, 1.8, c - a], STONE)
        b.box([cx, top + 0.9, s * 13.4], [26.0, 1.8, 0.9], STONE)
    # the frame: four legs leaning in, three rings of braces, the bell
    h = 25.0
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            b.box([cx + sx * 8.6, top + 4.0, cz + sz * 8.6], [2.4, 8.0, 2.4], TIMBER_DARK)
            _rod(b, (cx + sx * 8.8, top + 6.0, cz + sz * 8.8), (cx + sx * 5.4, top + h, cz + sz * 5.4), 2.0, TIMBER_DARK)
            b.box([cx + sx * 8.6, top + 0.7, cz + sz * 8.6], [3.4, 1.4, 3.4], STONE)
    for v, w in ((9.4, 8.2), (17.0, 7.0), (h, 5.8)):
        for s in (-1.0, 1.0):
            b.box([cx, top + v, cz + s * w], [w * 2.0 + 2.0, 1.1, 1.1], TIMBER)
            b.box([cx + s * w, top + v, cz], [1.1, 1.1, w * 2.0 - 1.2], TIMBER)
    for f in ("z+", "z-", "x+", "x-"):
        ox, oz = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}[f]
        g = Front(b, cx + ox * 7.6, top + 9.6, cz + oz * 7.6, f)
        for s in (-1.0, 1.0):
            g.box((s * 3.6, 3.8, 0.0), (0.8, 10.4, 0.8), TIMBER, rz=s * 0.76)
    b.box([cx, top + 20.4, cz], [11.6, 1.4, 1.8], TIMBER_DARK)
    _rig("greatbell", (cx, top + 19.8, cz, 10.4))
    t = Turned(b, (cx, top + h + 0.6, cz), 0.0, 0.0, 0.02)
    s = 16.4
    for k in range(8):
        t.box((0.0, 1.8, 0.0), (s, 3.8, s), "#6a4a9a" if k % 2 else "#553c82", decal="gt_shingle", wrap=True)
        s *= 0.78
        t = t.child(0.0, 3.4, 0.0, -0.01, 0.0, -0.03 - 0.012 * k)
    t.box((0.0, 1.4, 0.0), (0.5, 3.6, 0.5), BRASS, material="metal")
    _rig("vane", (*t.at(0.0, 3.2, 0.0), 1))
    # the keeper's house
    hx0, hx1, hz0, hz1 = TOLL_HOUSE
    _hall(b, TOLL_HOUSE, y, 10.6, "#8a9ac8", {"x-": [(hz0 + 6.0, hz0 + 12.0, 8.8)], "z+": [(hx0 + 6.0, hx0 + 12.0, 8.8)]},
          {"x+": [(hz0 + 6.0, hz0 + 12.0, 3.0, 8.0, 3)], "z-": [(hx0 + 3.0, hx0 + 8.0, 3.0, 8.0, 2), (hx1 - 8.0, hx1 - 3.0, 3.0, 8.0, 5)]}, PLANK)
    t = Turned(b, ((hx0 + hx1) / 2.0, y + 11.4, (hz0 + hz1) / 2.0), 0.03, 0.0, -0.06)
    t.box((0.0, 3.4, 0.0), (20.0, 6.8, 20.0), PLASTER[2], decal="gt_timber1", wrap=True)
    b.box([(hx0 + hx1) / 2.0, y + 14.6, (hz0 + hz1) / 2.0], [17.0, 6.2, 17.0], PLASTER[2])
    for k in range(4):
        g = t.child(0.0, 0.0, 0.0, 0.0, k * math.pi / 2.0, 0.0)
        for u in (-4.6, 4.6):
            _window(g, u, 3.5, 10.0, 2.8, 3.4, 1 + (k + int(u)) % 5, tilt=0.03)
    _roof(t, 20.0, 20.0, 6.8, 13.0, ROOFS[4], along="u", over=1.6)
    _roof_core(b, rect(hx0 + 1.0, hx1 - 1.0, hz0 + 1.0, hz1 - 1.0), y + 17.8, 11.4, PLASTER[2])
    c = t.child(6.0, 10.0, -3.0, 0.0, 0.0, 0.14)
    for ln in (8.0, 3.0, 2.6):
        c.box((0.0, ln / 2.0, 0.0), (2.4, ln + 0.3, 2.4), BRICK, decal="gt_brick", wrap=True)
        c = c.child(0.0, ln, 0.0, 0.0, 0.0, 0.16)
    _rig("smoke", (*c.at(0.0, 0.6, 0.0), 0))
    fl = y + 0.4
    b.box([hx1 - 5.0, fl + 1.9, hz0 + 7.0], [2.6, 3.8, 9.0], TIMBER, decal="gt_planks")["dw"] = 1
    b.box([hx1 - 5.0, fl + 4.0, hz0 + 7.0], [3.4, 0.4, 10.0], TIMBER_DARK)
    for k in range(5):
        b.cyl([hx1 - 5.2 + 0.5 * (k % 2), fl + 4.5 + 0.0 * k, hz0 + 4.0 + k * 1.4], [1.1, 0.5 + 0.4 * (k % 3), 1.1], BRASS, material="metal")
    _rig("keeper", (hx1 - 2.8, fl, hz0 + 7.0, -math.pi / 2.0))
    b.box([hx0 + 3.0, fl + 1.3, hz0 + 3.4], [3.6, 2.6, 3.0], TIMBER, decal="gt_planks")["dw"] = 1
    b.box([hx0 + 3.0, fl + 2.8, hz0 + 3.4], [3.9, 0.5, 3.3], BRASS, material="metal")
    _hung((hx0 + hx1) / 2.0, y + 10.6, (hz0 + hz1) / 2.0, 1.8, 0)
    # the gate: a striped pole across the path, and what it costs
    for s in (-1.0, 1.0):
        b.box([310.0, land.height(310.0, s * 6.0) + 2.6, s * 6.0], [1.4, 5.2, 1.4], STONE_PALE)
    _rig("tollgate", (310.0, land.height(310.0, -6.0) + 4.4, -5.2, 10.4))
    b.box([311.6, y + 3.0, -9.4], [0.6, 7.0, 0.6], TIMBER_DARK)
    _sign(b, 311.2, y + 6.8, -9.4, 6.4, 3.0, "TOLL: ONE SOUL. RETURN 1 1/2", "x-", CREAM, CRIMSON, TIMBER_DARK)
    # the moondial: a ring of stones, a fin, the hours lit one at a time
    mx, mz = MOONDIAL
    b.cyl([mx, y + 0.3, mz], [21.0, 0.6, 21.0], STONE_DARK)
    b.cyl([mx, y + 0.5, mz], [19.0, 0.6, 19.0], STONE_PALE)
    for k in range(12):
        a = k * math.tau / 12.0
        b.box([mx + math.sin(a) * 11.6, y + 1.2, mz - math.cos(a) * 11.6], [1.6, 2.4, 1.6], STONE if k % 3 else STONE_PALE)
    for k in range(5):
        b.box([mx - 3.0 + k * 1.3, y + 0.8 + (k + 1) * 0.9, mz], [1.3, (k + 1) * 1.8, 0.8], BRASS, material="metal")
    _rig("moondial", (mx, y + 0.84, mz, 8.0))
    # down to the tarn: the stair from the boards, the path to the stump
    y0 = land.height(243.0, -18.0)
    _climb(b, land, 244.0, 270.0, -26.0, -18.0, y0, land.height(272.0, -22.0))
    _climb(b, land, 277.0, 289.0, -5.0, 5.0, TOP_Y, land.height(290.0, 0.0))
    _keep(308.0, 370.0, -40.0, 40.0)
    b.mark("perch", cx, top, 0.0)
    b.landmark(cx, 0.0, "the great bell")
    b.landmark((hx0 + hx1) / 2.0, (hz0 + hz1) / 2.0, "the toll house")
    b.landmark(mx, mz, "the moondial")


@_section
def _signal_box(b: ArenaArea, rng: random.Random, land: Ground) -> None:
    """The Signalman's tower: a box on a stalk above Owl's End, lamps in
    every window, its levers pulling themselves.  He is up there.  He has a
    log book.  It is the same page."""
    y = PADS["tower"]
    x0, x1, z0, z1 = BOX
    cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    up = y + 17.0
    # the stalk: a stone foot, brick above it, tapering
    _ashlar(b, cx - 7.0, cx + 7.0, y, y + 7.0, cz - 7.0, cz + 7.0, STONE_DARK, tile=8.0)
    b.box([cx, y + 7.2, cz], [15.0, 0.6, 15.0], STONE_PALE)
    _ashlar(b, cx - 6.0, cx + 6.0, y + 7.5, up - 1.0, cz - 6.0, cz + 6.0, "#6a5aa0", tile=9.0, decal="gt_brick")
    _panel(b, cx, y + 4.0, cz + 7.0, 4.4, 7.6, "gt_door", "z+", TIMBER, 0.3, collide=True)
    for f, (ox, oz) in (("x+", (1.0, 0.0)), ("x-", (-1.0, 0.0)), ("z-", (0.0, -1.0)), ("z+", (0.0, 1.0))):
        _panel(b, cx + ox * 6.0, y + 12.0, cz + oz * 6.0, 3.0, 5.0, "gt_win%d" % (2 if ox else 5), f, GLASS_WARM, 0.2, material="neon")
        g = Front(b, cx + ox * 6.0, up - 1.0, cz + oz * 6.0, f)
        for u in (-4.6, 0.0, 4.6):
            g.box((u, -2.4, 2.6), (0.9, 7.2, 0.9), TIMBER_DARK, rx=0.86)
    slab(b, BOX, up, 1.0, PLANK, studs=False)
    for a, c, e, g in ((x0, x1, z0, z0 + 0.6), (x0, x0 + 0.6, z0 + 0.6, z1 - 0.6), (x1 - 0.6, x1, z0 + 0.6, z1 - 0.6), (x0, x1 - 4.6, z1 - 0.6, z1)):
        b.box([(a + c) / 2.0, up + 2.6, (e + g) / 2.0], [c - a, 0.4, g - e], TIMBER)
        b.box([(a + c) / 2.0, up + 0.8, (e + g) / 2.0], [c - a, 1.6, (g - e) * 0.6 if c - a > 2 else g - e], TIMBER, decal="gt_planks")["dw"] = 1
    for px in (x0 + 0.4, cx, x1 - 0.4):
        for pz in (z0 + 0.4, z1 - 0.4):
            b.box([px, up + 1.6, pz], [0.8, 3.2, 0.8], TIMBER_DARK)
    room = rect(x0 + 4.0, x1 - 4.0, z0 + 4.0, z1 - 4.0)
    r0, r1, q0, q1 = room
    _hall(b, room, up - 0.4, 10.4, "#7a6ab8", {"x+": [(q1 - 7.4, q1 - 1.6, 9.0)]},
          {"x-": [(q0 + 2.0, q0 + 7.0, 3.6, 8.4, -1), (q1 - 7.0, q1 - 2.0, 3.6, 8.4, -1)], "z+": [(r0 + 2.4, r1 - 2.4, 3.6, 8.4, -1)],
           "z-": [(r0 + 2.0, r0 + 6.6, 3.6, 8.4, 2), (r1 - 6.6, r1 - 2.0, 3.6, 8.4, 4)]}, "", t=1.0, decal="gt_planks")
    t = Turned(b, (cx, up + 10.8, cz), 0.0, 0.0, 0.05)
    _roof(t, 17.0, 17.0, 0.0, 12.0, ROOFS[2], along="w", over=2.4)
    _roof_core(b, rect(r0 + 0.6, r1 - 0.6, q0 + 0.6, q1 - 0.6), up + 10.8, 10.0, TIMBER, along="z")
    for s in (-1.0, 1.0):
        g = t.child(0.0, 0.0, s * 10.96, 0.0, 0.0 if s > 0 else math.pi, 0.0)
        for q in range(4):
            g.box((0.0, 1.0 + q * 2.4, 0.0), (15.6 - q * 3.9, 2.4, 0.14), "#7a6ab8")
        g.box((0.0, 4.4, 0.14), (3.6, 3.6, 0.14), GLASS_WARM, decal="gt_win3", material="neon")
    c = t.child(-5.0, 6.0, -4.0, 0.0, 0.0, -0.10)
    for ln in (8.0, 3.0, 2.4):
        c.part("cyl", (0.0, ln / 2.0, 0.0), (1.5, ln + 0.4, 1.5), IRON, material="metal")
        c = c.child(0.0, ln, 0.0, 0.0, 0.0, -0.26)
    c.part("cone", (0.0, 1.0, 0.0), (2.8, 1.4, 2.8), IRON)
    _rig("smoke", (*c.at(0.0, 0.6, 0.0), 0))
    # inside: the frame of levers along the front, his desk, his chair, the owl
    b.box([cx, up + 0.7, q1 - 2.6], [11.0, 1.4, 1.6], IRON, material="metal")
    _rig("levers", (cx, up + 1.4, q1 - 2.6, 11))
    b.box([r0 + 3.4, up + 1.6, q0 + 3.0], [4.6, 3.2, 3.0], TIMBER, decal="gt_planks")["dw"] = 1
    b.box([r0 + 3.4, up + 3.3, q0 + 3.0], [5.0, 0.3, 3.4], TIMBER_DARK)
    b.box([r0 + 3.0, up + 3.55, q0 + 3.2], [1.8, 0.2, 1.3], CREAM, collide=False)
    _rig("candles", (r0 + 4.8, up + 3.5, q0 + 2.6, 1))
    _rig("signalman", (r0 + 7.6, up, q0 + 5.0, math.pi + 0.8))
    _hung(cx, up + 9.8, cz, 1.6, 0)
    _rig("owl", (x1 - 0.4, up + 3.3, z0 + 0.4, 0.6))
    # the stair up the front
    n = 17
    xa, xb = x0 - 5.0, x1 - 5.0
    for i in range(n):
        a, c = xa + (xb - xa) * i / n, xa + (xb - xa) * (i + 1) / n
        ty = y + (up - y) * (i + 1) / n
        b.box([(a + c) / 2.0, ty - 0.4, z1 + 3.2], [c - a + 0.4, 0.8, 6.0], PLANK if i % 2 else _mix(PLANK, TIMBER, 0.25))
    b.box([(xb + x1) / 2.0, up - 0.5, z1 + 3.2], [x1 - xb, 1.0, 6.4], PLANK)
    for zz in (z1 + 0.4, z1 + 6.0):
        _rod(b, (xa - 1.0, y - 0.6, zz), (xb, up - 1.2, zz), 0.9, TIMBER_DARK)
    _rod(b, (xa, y + 3.2, z1 + 6.0), (xb, up + 3.0, z1 + 6.0), 0.3, TIMBER)
    for k in range(5):
        px = xa + (xb - xa) * k / 4.0
        py = y + (up - y) * k / 4.0
        b.box([px, (y - 0.6 + py + 3.0) / 2.0, z1 + 6.0], [0.7, py + 3.6 - y, 0.7], TIMBER_DARK)
    for px, pz in ((x1 - 0.4, z1 + 6.0), (x1 - 0.4, z1 + 0.6)):
        b.box([px, (y + up + 3.0) / 2.0, pz], [0.9, up + 3.0 - y, 0.9], TIMBER_DARK)
    b.box([x1 - 0.4, up + 2.7, z1 + 3.2], [0.4, 0.4, 5.6], TIMBER)
    b.box([(xb + x1) / 2.0, up + 2.7, z1 + 6.0], [x1 - xb, 0.4, 0.4], TIMBER)
    _sign(b, cx, up - 2.2, z1 - 0.02, 13.0, 1.7, "OWL'S END BOX", "z+", CREAM, INK, t=0.4)
    _keep(x0 - 8.0, x1 + 4.0, z0 - 4.0, z1 + 9.0)
    b.mark("perch", cx, up, z1 - 2.4)
    b.landmark(cx, cz, "the signal box")


# --------------------------------------------------- the witch's kitchen garden
@_section
def _garden(b: ArenaArea, rng: random.Random, land: Ground) -> None:
    """The witch's kitchen garden: pumpkins that came first in every show
    there has ever been, a cauldron on, snapdragons that do -- and her
    house, which has gone broody and will not keep still."""
    y = PADS["garden"]
    patch = ((274.0, 226.0, 13.0, 11.0, 1, "z-"), (292.0, 230.0, 9.0, 7.6, 2, "z-"), (308.0, 226.0, 15.0, 12.0, 3, "z-"), (320.0, 212.0, 9.0, 7.0, 1, "x-"),
             (318.0, 196.0, 11.0, 9.0, 2, "x-"), (268.0, 196.0, 8.0, 6.6, 3, "x+"), (302.0, 212.0, 6.0, 5.0, 1, "z-"), (285.0, 210.0, 5.0, 4.2, 2, "z-"),
             (276.0, 184.6, 6.4, 5.2, 1, "z-"), (300.0, 186.0, 5.0, 4.0, 3, "z-"))
    for x, z, w, h, face, facing in patch:
        _pumpkin(b, x, y, z, w, h, "gt_jack%d" % face, facing)
        _keep(x - w / 2.0, x + w / 2.0, z - w / 2.0, z + w / 2.0, 1.0)
        for k in range(3):
            a = rng.uniform(0.0, math.tau)
            p = (x + math.cos(a) * w * 0.5, y + 0.35, z + math.sin(a) * w * 0.5)
            for _ in range(3):
                a += rng.uniform(-0.8, 0.8)
                p = _limb(b, p, a, rng.uniform(-0.05, 0.05), 3.0, 0.45, VINE)
                b.box([p[0], p[1] + 0.6, p[2]], [1.8, 0.2, 1.6], "#5aa84a", r=[0.2, a, 0.12], collide=False)
    # the cauldron, on its fire
    cx, cz = 292.0, 200.0
    for k in range(6):
        a = k * math.tau / 6.0
        _limb(b, (cx + math.cos(a) * 3.4, y + 0.2, cz + math.sin(a) * 3.4), math.pi / 2.0 - a + math.pi, 0.5, 3.4, 0.8, BARK_DARK)
    b.cyl([cx, y + 3.4, cz], [7.4, 4.6, 7.4], INK, material="metal")
    b.cyl([cx, y + 1.4, cz], [5.0, 1.4, 5.0], INK, material="metal")
    b.cyl([cx, y + 5.9, cz], [8.2, 0.7, 8.2], IRON, material="metal")
    b.cyl([cx, y + 6.0, cz], [6.6, 0.6, 6.6], "#8aff5a", material="neon", collide=False)
    for a in (0.8, 2.9, 5.0):
        b.box([cx + math.cos(a) * 3.0, y + 0.8, cz + math.sin(a) * 3.0], [0.9, 1.6, 0.9], IRON, material="metal")
    _rig("cauldron", (cx, y + 6.3, cz, 3.2))
    _keep(cx - 6.0, cx + 6.0, cz - 6.0, cz + 6.0)
    # the hut, on the legs it was born with (it is the client's: it shuffles)
    hx, hz = 280.0, 214.0
    _rig("hut", (hx, y, hz, 0.0))
    for dx, dz in ((-3.0, 0.0), (3.0, 0.0)):
        b.box([hx + dx, y + 3.4, hz + dz], [1.8, 6.8, 1.8], INK, alpha=0.0)
    _keep(hx - 9.0, hx + 9.0, hz - 8.0, hz + 8.0)
    # cabbages in rows, beans up poles, snapdragons in pots, the scarecrow
    for row, z in enumerate((190.0, 206.0, 222.0)):
        for k in range(9):
            x = 297.0 + k * 3.0 if row == 1 else 283.0 + k * 3.4
            if _blocked(x, z, 1.2):
                continue
            b.box([x, y + 0.7, z], [1.9, 1.4, 1.9], "#5ab87a")
            b.box([x, y + 0.9, z], [2.5, 0.7, 1.2], "#7ad08a", collide=False, r=[0.0, 0.5, 0.05])
            b.box([x, y + 0.9, z], [1.2, 0.7, 2.5], "#7ad08a", collide=False, r=[0.0, 0.4, 0.05])
    for k in range(4):
        x, z = 330.0, 190.0 + k * 9.0
        gy = land.height(x, z)
        for s in (-1.0, 1.0):
            _rod(b, (x + s * 1.8, gy - 0.4, z), (x - s * 0.3, gy + 13.0, z), 0.35, TIMBER)
        for q in range(4):
            b.box([x + (0.6 if q % 2 else -0.6), gy + 3.0 + q * 2.6, z], [2.2, 1.6, 2.0], VINE, collide=False, r=[0.0, q * 0.7, 0.1], decal="gt_leaf")["dw"] = 1
        b.box([x, gy + 5.0, z], [0.7, 10.0, 0.7], TIMBER, alpha=0.0)
    for k, (x, z) in enumerate(((266.0, 208.0), (266.0, 214.6), (322.0, 184.0))):
        b.box([x, y + 1.2, z], [3.0, 2.4, 3.0], "#b8644a")
        b.box([x, y + 2.5, z], [3.6, 0.5, 3.6], "#c8745a")
        _rig("snapper", (x, y + 2.7, z, k))
        _keep(x, x, z, z, 2.6)
    x, z = 306.0, 200.0
    b.box([x, y + 4.4, z], [0.8, 8.8, 0.8], TIMBER_DARK)
    b.box([x, y + 7.0, z], [8.0, 0.6, 0.6], TIMBER_DARK)
    b.box([x, y + 6.2, z + 0.1], [3.4, 4.0, 1.6], "#8a5a3a", decal="gt_hide")["dw"] = 1
    for s in (-1.0, 1.0):
        b.box([x + s * 3.0, y + 6.8, z + 0.1], [3.0, 1.7, 1.4], "#8a5a3a", collide=False, r=[0.0, 0.0, s * -0.12])
        b.box([x + s * 4.6, y + 6.3, z], [0.7, 1.2, 0.7], "#e8c45a", collide=False, r=[0.0, 0.0, s * 0.3])
    _pumpkin(b, x, y + 8.6, z, 3.0, 2.6, "gt_jack2", "z-")
    b.box([x, y + 11.4, z], [3.8, 0.4, 3.8], INK)
    b.box([x, y + 12.6, z], [2.0, 2.0, 2.0], INK)
    _keep(x - 5.0, x + 5.0, z - 2.0, z + 2.0)
    _rig("ravens", (x + 2.8, y + 7.4, z, 0))
    # the wall, the gate, the warning
    for a, c in ((262.0, 284.0), (292.0, 326.0)):
        _railing(b, a, 180.0, c, 180.0, y - 0.6, 4.0, 5.6)
    for x in (284.0, 292.0):
        b.box([x, y + 2.6, 180.0], [2.0, 6.4, 2.0], STONE)
        _pumpkin(b, x, y + 5.8, 180.0, 2.6, 2.2, "gt_jack1", "z-", solid=False)
    b.box([297.4, y + 2.4, 178.4], [0.5, 5.4, 0.5], TIMBER_DARK)
    _sign(b, 297.4, y + 5.6, 178.6, 6.4, 2.6, "KEEP OFF THE GRASS. IT BITES", "z-", CREAM, CRIMSON, TIMBER_DARK)
    _rig("broom", (300.0, y, 193.6, 5.0))
    b.mark("perch", 308.0, y + 12.0, 226.0)
    b.landmark(296.0, 208.0, "the witch's garden")


# ==================================================================== woods
def _tree(b: ArenaArea, x: float, y: float, z: float, s: float, hue: str, rng: random.Random) -> None:
    """One of the ordinary trees, if any of them are: a trunk with a kink in
    it, two or three boughs, leaves in a few flat clouds."""
    a = rng.uniform(0.0, math.tau)
    bark = rng.choice((BARK, BARK_DARK, BARK_PALE))
    b.box([x, y + 3.6 * s, z], [1.0 * s, 7.2 * s, 1.0 * s], BARK_DARK)
    p = _limb(b, (x, y - 0.4, z), a, 1.42, 7.0 * s, 1.7 * s, bark, "gt_bark")
    p = _limb(b, p, a + 2.2, 1.18, 5.0 * s, 1.2 * s, bark)
    leaves = LEAVES[hue]
    for k in range(2):
        q = _limb(b, p, a + 1.0 + k * 2.9, rng.uniform(0.2, 0.7), 4.2 * s, 0.7 * s, bark)
        b.box([q[0], q[1] + 0.8 * s, q[2]], [7.4 * s, 3.2 * s, 6.8 * s], leaves[k % 3], r=[0.05, a + k, 0.06], collide=False, decal="gt_leaf")["dw"] = 1
    b.box([p[0], p[1] + 3.0 * s, p[2]], [7.0 * s, 3.8 * s, 7.0 * s], leaves[2], r=[0.04, a + 0.6, -0.05], collide=False, decal="gt_leaf")["dw"] = 1


def _fir(b: ArenaArea, x: float, y: float, z: float, s: float, colour: str) -> None:
    b.box([x, y + 3.0 * s, z], [1.3 * s, 6.4 * s, 1.3 * s], BARK_DARK)
    for k in range(4):
        w = (10.0 - k * 2.3) * s
        b.cone([x, y + (6.8 + k * 3.7) * s, z], [w, 6.2 * s, w], colour if k % 2 else _mix(colour, "#ffffff", 0.08), collide=False)


def _bare(b: ArenaArea, x: float, y: float, z: float, s: float, rng: random.Random) -> None:
    """A dead tree with its hands up."""
    a = rng.uniform(0.0, math.tau)
    b.box([x, y + 3.0 * s, z], [0.9 * s, 6.0 * s, 0.9 * s], BARK_DARK)
    p = _limb(b, (x, y - 0.4, z), a, 1.36, 7.4 * s, 1.5 * s, BARK_DARK, "gt_bark")
    for k in range(3):
        q = _limb(b, p, a + k * 2.1, rng.uniform(0.5, 1.0), 4.6 * s, 0.7 * s, BARK_DARK)
        for e in (-0.6, 0.5):
            _limb(b, q, a + k * 2.1 + e, rng.uniform(0.3, 1.1), 2.6 * s, 0.34 * s, BARK_DARK)


@_section
def _woods(b: ArenaArea, rng: random.Random, land: Ground) -> None:
    """The rest of the forest, and what lies about in it."""
    def free(x: float, z: float) -> bool:
        return (not _blocked(x, z, 3.4) and _off_line(x, z) > 11.0 and tarn(x, z) > 1.16 and abs(x) < HALF[0] - 5.0 and
                abs(z) < HALF[1] - 5.0 and not (abs(x) < 114.0 and abs(z) < 90.0))
    count = [0]

    def tree(x: float, z: float) -> bool:
        y = land.height(x, z)
        if max(abs(land.height(x + d, z + e) - y) for d, e in ((2, 0), (-2, 0), (0, 2), (0, -2))) > 3.1:
            return False
        count[0] += 1
        k = count[0]
        west = x < -120.0
        if k % 4 == 0:
            _fir(b, x, y - 0.3, z, rng.uniform(0.9, 1.5), "#1f6a72" if west else "#2a5a86")
        elif k % 7 == 3:
            _bare(b, x, y, z, rng.uniform(0.9, 1.3), rng)
        else:
            hues = ("plum", "teal", "crimson") if z < -120.0 else (("orange", "gold", "plum") if x > 100.0 else ("teal", "orange", "crimson", "gold"))
            _tree(b, x, y, z, rng.uniform(0.9, 1.35), hues[k % len(hues)], rng)
        _keep(x, x, z, z, 2.4)
        return True
    for area, n in ((rect(-394.0, -256.0, -244.0, -188.0), 15), (rect(-394.0, -300.0, 190.0, 244.0), 8), (rect(-130.0, -60.0, -244.0, -122.0), 12),
                    (rect(-140.0, -40.0, 122.0, 244.0), 10), (rect(84.0, 140.0, -244.0, -118.0), 10), (rect(76.0, 142.0, 122.0, 244.0), 10),
                    (rect(-40.0, 90.0, 204.0, 244.0), 6), (rect(242.0, 280.0, -244.0, -126.0), 6), (rect(246.0, 300.0, 124.0, 176.0), 5),
                    (rect(320.0, 394.0, -132.0, -44.0), 9), (rect(320.0, 394.0, 44.0, 132.0), 9), (rect(250.0, 306.0, -96.0, -40.0), 5),
                    (rect(250.0, 306.0, 40.0, 96.0), 5), (rect(330.0, 394.0, 206.0, 244.0), 4), (rect(-302.0, -262.0, -98.0, -50.0), 4),
                    (rect(114.0, 146.0, -96.0, -30.0), 3), (rect(114.0, 146.0, 30.0, 96.0), 3), (rect(-90.0, 90.0, -118.0, -90.0), 3)):
        scatter(rng, area, n, n * 60, free, tree)

    def clutter(x: float, z: float) -> bool:
        y = land.height(x, z)
        if any(abs(land.height(x + dx, z + dz) - y) > 0.01 for dx in (-2.0, 2.0) for dz in (-2.0, 2.0)):
            return False
        k = rng.randrange(6)
        if k == 0:
            w, h = rng.uniform(2.4, 4.6), rng.uniform(1.6, 3.0)
            b.box([x, y + h / 2.0 - 0.2, z], [w, h, w * 0.8], ROCK if rng.random() < 0.5 else STONE_DARK)
            b.box([x + w * 0.2, y + h + 0.3, z], [w * 0.5, 0.9, w * 0.5], MOSS_HIGH)
        elif k == 1:
            _pumpkin(b, x, y, z, rng.uniform(1.6, 3.4), rng.uniform(1.4, 2.6), "gt_jack%d" % (1 + rng.randrange(3)),
                     rng.choice(("x-", "x-", "z+", "z-")))
        elif k == 2:
            for q in range(3):
                _toadstool(b, x + rng.uniform(-1.6, 1.6), y, z + rng.uniform(-1.6, 1.6), rng.uniform(0.8, 1.9), rng.choice((SPECTRE, "#ff7ad8", "#7ac8ff")))
        elif k == 3:
            for q in range(4):
                _limb(b, (x, y + 0.1, z), q * 1.6 + x, 0.75, 1.9, 0.34, rng.choice(("#3fa87a", "#58c08a", "#2f8a78")))
        elif k == 4:
            _case(Turned(b, (x, y, z), 0.0, rng.uniform(0.0, 3.0), 0.0), 2.6, 1.9, 1.1, rng.choice((CRIMSON, "#3a7a8a", "#6a4a9a", "#a8743a")), "gt_label%d" % (1 + rng.randrange(4)))
            b.box([x, y + 0.9, z], [1.4, 1.8, 1.4], INK, alpha=0.0)
        else:
            a = rng.uniform(0.0, math.tau)
            b.box([x, y + 0.7, z], [2.0, 1.4, 2.0], BARK_DARK)
            _limb(b, (x - math.sin(a) * 4.0, y + 0.8, z - math.cos(a) * 4.0), a, 0.0, 8.0, 1.5, BARK, "gt_bark")
        _keep(x, x, z, z, 2.0)
        return True

    def open_ground(x: float, z: float) -> bool:
        return free(x, z) and not (-300.0 < x < -112.0 and abs(z) < 88.0)
    scatter(rng, rect(-392.0, 392.0, -244.0, 244.0), 78, 5200, open_ground, clutter)


# ===================================================================== edge
@_section
def _edge(b: ArenaArea, rng: random.Random, land: Ground) -> None:
    """The edge of the world: a wall of dark rock with firs on it, and
    beyond that hills, a castle with somebody up late, and more hills."""
    keep = list(KEEP)
    rim(b, land.height, rng, ["#33305e", "#403d72", "#4d4a86"], cap="#2f8f88", trees="#1c4f62", rise=15.0, spread=20.0, step=20.0, keep=keep)
    hx, hz = b.half_x + b.margin, b.half_z + b.margin
    for k in range(34):
        a = k * math.tau / 34.0 + rng.uniform(-0.06, 0.06)
        d = 620.0 + (k % 3) * 70.0
        x, z = math.cos(a) * d * 1.05, math.sin(a) * d * 0.82
        if abs(x) < hx + 40.0 and abs(z) < hz + 40.0:
            continue
        w = rng.uniform(150.0, 240.0)
        h = rng.uniform(90.0, 170.0) * (0.62 if x > 380.0 and abs(z) < 220.0 else 1.0)
        c = ("#263a78", "#2c4488", "#223270")[k % 3]
        b.cone([x, h / 2.0 - 20.0, z], [w, h + 40.0, w * 0.8], c, collide=False)
        b.cone([x + w * 0.3, h * 0.32 - 20.0, z + 12.0], [w * 0.7, h * 0.64 + 40.0, w * 0.6], _mix(c, "#16205a", 0.3), collide=False)
    # the castle, on its crag, north-east
    cx, cz = 430.0, -470.0
    b.cone([cx, 40.0, cz], [260.0, 220.0, 240.0], "#1c2a62", collide=False)
    for dx, dz, w, h, spire in ((0.0, 0.0, 46.0, 74.0, 0), (-34.0, 10.0, 18.0, 104.0, 46), (30.0, 8.0, 20.0, 92.0, 40), (12.0, -10.0, 16.0, 128.0, 56),
                                (-14.0, 16.0, 14.0, 84.0, 34), (52.0, 20.0, 14.0, 66.0, 30)):
        x, z, y0 = cx + dx, cz + dz, 116.0
        b.box([x, y0 + h / 2.0, z], [w, h, w], "#1a2050", collide=False)
        if spire:
            b.cone([x, y0 + h + spire / 2.0 - 2.0, z], [w * 1.4, float(spire), w * 1.4], "#141a44", collide=False)
        for q in range(4):
            b.box([x - w * 0.2 + (q % 2) * w * 0.4, y0 + h * (0.35 + 0.16 * q), z + w / 2.0 + 0.2], [3.0, 5.0, 0.6], "#ffd27a", material="neon", collide=False)
            b.box([x - w / 2.0 - 0.2, y0 + h * (0.3 + 0.15 * q), z - w * 0.2 + (q % 2) * w * 0.4], [0.6, 5.0, 3.0], "#ffd27a", material="neon", collide=False)
    # out on the rim, the last coach of the first 3:33, where it came to rest
    t = Turned(b, (-60.0, land.height(-60.0, -246.0) + 26.0, -258.0), 0.34, 0.5, 0.22)
    t.box((0.0, 0.0, 0.0), (6.4, 7.0, 24.0), "#8a3a4a", decal="gt_planks", wrap=True)
    t.box((0.0, 3.9, 0.0), (6.9, 0.8, 24.6), SLATE_DARK)
    for s in (-1.0, 1.0):
        for k in range(6):
            t.box((s * 3.24, 1.0, -9.5 + k * 3.8), (0.12, 2.4, 2.4), SPECTRE, material="neon")
        for k in (-7.0, 7.0):
            t.part("cyl", (s * 2.6, -4.2, k), (2.8, 0.5, 2.8), IRON, rz=math.pi / 2.0, material="metal")


# ==================================================================== rigs
LAST_STOPS = [(x, PLAT_Y, z) for x in (-30.0, -14.0, 14.0, 30.0) for z in (-18.0, 18.0)]


@_section
def _moving(b: ArenaArea, rng: random.Random, land: Ground) -> None:
    """Everything that moves, handed over to the client: most kinds are one
    rig with a list of places, since there are so many of each."""
    def world(p) -> List[float]:
        return b.at(p[0], p[1], p[2]) + [round(v, 3) if isinstance(v, float) else v for v in p[3:]]

    b.rig("gt_sky", 0.0, 0.0, 0.0, moon=list(MOON), water=WATER_TOP, tarn=[b.ox + TARN_RECT[0], b.ox + TARN_RECT[1], b.oz - 186.0, b.oz + 186.0])
    b.rig("gt_mist", -206.0, 10.0, 0.0, banks=[world(p) for p in MIST])
    b.rig("gt_leaves", 0.0, 0.0, 0.0)
    for kind, name in (("lamps", "gt_lamps"), ("hung", "gt_hung"), ("candles", "gt_candles"), ("flames", "gt_flames"), ("smoke", "gt_smoke"),
                       ("clocks", "gt_clocks"), ("signals", "gt_signals"), ("signs", "gt_signs"), ("jacks", "gt_jacks"), ("vane", "gt_vanes"),
                       ("spores", "gt_spores"), ("heads", "gt_heads"), ("shy", "gt_shy"), ("waiting", "gt_waiting"), ("commuters", "gt_commuters"),
                       ("drinkers", "gt_drinkers"), ("diners", "gt_diners"), ("lids", "gt_lids"), ("floaters", "gt_floaters"), ("snapper", "gt_snappers"),
                       ("eyes", "gt_eyes"), ("trader", "gt_traders")):
        if RIGS.get(kind):
            b.rig(name, 0.0, 0.0, 0.0, pts=[world(p) for p in RIGS[kind]])
    for x, y, z, r, face, k in RIGS["faces"]:
        b.rig("gt_face", x, y, z, r=round(r, 2), face=round(face, 2), seed=k)
    for p in RIGS["maw"]:
        b.rig("gt_maw", *p[:3], yaw=p[3], side=p[4])
    for key, name in (("breath", "gt_breath"), ("letters", "gt_letters"), ("clerk", "gt_clerk"), ("barkeep", "gt_barkeep"), ("piano", "gt_piano"),
                      ("ducks", "gt_ducks"), ("bells", "gt_bell"), ("choir", "gt_choir"), ("chandelier", "gt_chandelier"), ("seance", "gt_seance"),
                      ("turntable", "gt_turntable"), ("tube", "gt_tube"), ("headless", "gt_headless"), ("circlers", "gt_bats"), ("ball", "gt_ball"),
                      ("band", "gt_band"), ("strings", "gt_string"), ("globe", "gt_globe"), ("canary", "gt_canary"), ("peepers", "gt_peepers"),
                      ("greatbell", "gt_greatbell"), ("keeper", "gt_keeper"), ("tollgate", "gt_tollgate"), ("moondial", "gt_moondial"),
                      ("levers", "gt_levers"), ("signalman", "gt_signalman"), ("owl", "gt_owl"), ("cauldron", "gt_cauldron"), ("hut", "gt_hut"),
                      ("broom", "gt_broom"), ("ravens", "gt_raven"), ("rocker", "gt_rocker"), ("telescope", "gt_telescope"), ("wreck", "gt_wreck")):
        for p in RIGS.get(key, ()):
            extra = {"q": list(p[3:6])} if key == "strings" else {}
            rest = p[6:] if key == "strings" else p[3:]
            b.rig(name, p[0], p[1], p[2], a=[round(float(v), 3) for v in rest], **extra)
    # the unbroken bridge's own train, down in the reflection
    b.rig("gt_mirrortrain", 190.0, 2.0 * WATER_TOP - TOP_Y - 1.2, 0.0, x0=b.ox + TARN_RECT[0] + 2.0, x1=b.ox + TARN_RECT[1] - 2.0)
    b.rig("gt_ferry", TARN_X, WATER_TOP, 60.0, r=[17.0, 34.0])
    b.rig("gt_patient", 191.4, 11.0, 10.3, a=[math.pi])
    # wisps along the wood's path, the mist's own; bats; ravens; a cat; spiders
    for k, (x, z) in enumerate(((-284.0, 3.0), (-262.0, -4.0), (-214.0, 5.0), (-196.0, -6.0), (-154.0, 4.0), (-130.0, -2.0), (-270.0, 60.0), (-204.0, -78.0))):
        b.rig("gt_wisp", x, land.height(x, z) + 3.4, z, seed=k)
    for x, y, z, r in ((0.0, 92.0, 0.0, 22.0), (330.0, 84.0, 0.0, 16.0), (-196.0, 74.0, -218.0, 18.0), (-120.0, 52.0, 96.0, 13.0)):
        b.rig("gt_bats", x, y, z, a=[r])
    for x, y, z, face in ((AXIS - 20.0, 26.0 + 14.6, -152.6, 1.0), (-13.0, TOP_Y + 1.8, 33.4 - 9.0, 0.4), (163.0 - 4.0, TOP_Y + 2.0, 6.75, 1.6),
                          (-313.0, HALT_Y + 14.2, 6.0, 1.4), (AXIS + 20.0, 47.0 + 2.6, -204.0, 0.0)):
        b.rig("gt_raven", x, y, z, a=[face])
    b.rig("gt_cat", -222.0, PADS["inn"], 120.6, walk_p=[-180.0, PADS["office"], 120.6])
    for x, y, z, drop in ((-250.0, 25.2, 128.0, 6.0), (-190.0, 24.0, 142.0, 5.0), (-300.0 + 114.0, HIGH_Y - 1.6, 10.0, 9.0), (-370.0, HALT_Y + 13.0, 40.0, 5.0),
                          (-127.0, CRAG_CEIL, -84.0, 7.0), (-127.0, CRAG_CEIL, 84.0, 7.0), (40.0, CRYPT_TOP, -22.0, 5.0)):
        b.rig("gt_spider", x, y, z, drop=drop)


MIST = [(-284.0, 11.0, -60.0, 26.0), (-262.0, 11.0, 30.0, 30.0), (-250.0, 10.6, -24.0, 28.0), (-214.0, 10.6, 28.0, 30.0), (-206.0, 10.6, -34.0, 28.0),
        (-176.0, 10.8, 36.0, 26.0), (-160.0, 10.8, -34.0, 24.0), (-140.0, 10.6, 6.0, 22.0), (-236.0, 10.8, 84.0, 24.0), (-196.0, 10.8, -84.0, 24.0),
        (190.0, 8.8, -140.0, 34.0), (196.0, 8.8, -60.0, 30.0), (184.0, 8.8, 50.0, 30.0), (192.0, 8.8, 140.0, 34.0), (-226.0, 11.0, 194.0, 26.0),
        (22.0, 18.0, -190.0, 30.0), (-4.0, 18.0, -140.0, 26.0), (50.0, 18.0, -150.0, 26.0)]

LANDMARKS = [(-354, -165, "Platform 3 1/2"), (-354, 165, "Platform 13"), (AXIS, -108, "the Mourners' Gate"), (AXIS, 108, "the Village Gate"),
             (AXIS, -150, "Terminal Rest"), (AXIS, -221, "the stone engine"), (BRIDGE_X, -132, "the bastion"), (-236, 0, "the Wraithwood"),
             (-176, 0, "the tree houses"), (-237, 142, "the Bogie Man Inn"), (-191, 137, "the Dead Letter Office"), (-196, 118, "the High Street"),
             (-222, 196, "the green"), (CHAPEL[0], CHAPEL[1], "the chapel"), (0, 0, "the abbey"), (0, -80, "the north rose"), (0, 80, "the south rose"),
             (194, -104, "the north viaduct"), (194, 104, "the south viaduct"), (150, 0, "the broken viaduct"), (TARN_X, -150, "the mirror tarn")]
CAMERAS = [(-60.0, 60.0, 120.0, 0.0, 34.0, 0.0), (120.0, 44.0, 40.0, 250.0, 24.0, -20.0), (-276.0, 34.0, 88.0, -200.0, 20.0, 124.0),
           (-250.0, 40.0, -84.0, -190.0, 34.0, -170.0), (-296.0, 24.0, 20.0, -220.0, 22.0, -10.0), (70.0, 40.0, -118.0, 14.0, 22.0, -172.0)]
