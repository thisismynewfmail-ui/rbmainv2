"""Chateau d'Echecs -- a count's chateau on the Loire in the snow of January
1911, and the whole house is a chess set.

The two long wings face each other across the courtyard the way two armies
do: ivory on the west, ebony on the east, and on their roofs the back rank
of each stands forty feet high -- knight, bishop, queen, king, bishop,
knight -- with a tower at every corner for the rooks.  The courtyard is the
Board, eight by eight, and the count's last game is still on it, white to
move: *mate in two*.

Layout (north is -z; every number in this module is measured from the middle
of the Board, which is MID north of the middle of the place)::

    z -94        the north bank ~ the frozen moat runs right round the house ~
    z -78 [ROOK]==== the GREY GALLERY, white to black in nine greys ====[ROOK]
          |    |  the Automaton  |  the GRAND STAIR  | the Hall of     |    |
    z -54 +----+  (the ballroom) |  (white flight,   | Blunders (the   +----+
          | N  |                 |   black flight)   | count's study)  | N  |
          | B  +-----------------+-------------------+-----------------+ B  |
    WHITE | Q  |        a8 . . . THE BOARD . . . (8 x 8 squares        | Q  | BLACK
    WING  | K  |  rank 1              of 12, stepped down to the       | K  | WING
          | B  |                      middle; the PAWNS' KITCHEN       | B  |
          | N  |        h1            under it)                 h8 *   | N  |
    z  54 +----+---- the ORANGERY ---+[ CLOCK ]+--- the PAWNS' HALL ---+----+
    z  72 [ROOK]                     [  gate  ]                        [ROOK]
    z  90   ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~  the bridge  ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~
          the MAZE (the late        the PAWN'S WALK           the STABLES
          count's grave in it)      (eight ranks up)          (L-shaped)

The white wing, north to south: the tilting hall, the bishop's chapel (two
storeys), the porcelain salon, the white throne room (two storeys), the
banqueting hall; over them the ermine bedchamber, the white bath, the pawns'
nursery, the robing room.  The black wing: the smoking room, the queen's
library (two storeys, ladders), the black throne room, the poison cabinet,
the coach room; over them the carver's workshop, the music room, the velvet
bedchamber.  Under it all (-12): the kitchen, the White and Black tunnels,
the counts' crypt, the wine cellar and the Box, where the captured pieces
lie -- the eleven taken in the game on the Board.  Two tunnels go out under
the moat: one comes up in the late count's grave, one in the stables.

Ways up and down: the four towers (all the way from the tunnels to the
battlements), the grand stair, the library's stair, the stair in the hollow
rook on h8 and the open one on a1.

The twist is *castling*: the great double clock over the gate is struck and
every few seconds two guests change places.  And each time it is struck the
count's game plays on by itself: Qb8+, Nxb8, Rd8 mate -- so three of the
great pieces are switchable solids.

There is exactly one scarlet thing in every room.
"""
from __future__ import annotations

import math
import random
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from ..kit import ArenaArea, carve, sign_decal, slab
from ..prop_panic import furniture as fx
from ..prop_panic.catalogue import B, C, R, S, Part, stamp
from ..prop_panic.catalogue import place as _place_kind
from ..prop_panic.rooms import covering, tiled
from .common import Walls, candelabra, ceiling, chandelier, hang, paint_room, rig, room, stair, wall_pic

HALF = (102.0, 121.0)      # the playable half-sizes (x, z)
MID = 19.0                 # the Board's middle is this far north of the place's
SKY = {"top": "#3d82e2", "horizon": "#e2edfb", "sun": [0.55, 0.66, 0.51], "clouds": 0.42, "tint": "#fff0d8"}
AMBIENT = "#fff3e0"          # what the snow throws back
GROUND = "#fffaf0"
FOG = 1200.0

# ------------------------------------------------------------------ palette
IVORY, IVORY_SHADE = "#fff3ea", "#ecdccf"
EBONY, EBONY_SHADE, JET = "#433d4d", "#2e2a36", "#1c1a22"
EBONY_LIGHT = "#625b72"
PEARL, SILVER = "#e8ecf6", "#c6cedb"
SNOW = "#fffdf8"
SCARLET, SCARLET_DARK = "#d01f2e", "#8a1420"
GILT, GILT_DARK = "#e0b84e", "#a8822c"
WALNUT, WALNUT_DARK = "#6a4229", "#43291a"
YEW, YEW_DARK, YEW_LIGHT = "#2f6a42", "#214c31", "#478a58"
STONE, STONE_DARK = "#a9afc2", "#7d849a"
SLATE = "#56627c"
ICE_BLUE, DEEP = "#b4dcf2", "#2a5f8c"
WARM, FLAME = "#ffd48a", "#ff9a3a"
BAIZE = "#2a7a52"
GLASS = "#9fc4d8"

# ----------------------------------------------------------------- levels
T, P = 1.2, 0.6            # an outer wall, a partition
H = P / 2.0
UG, ICE, GF, F1, ROOF, TOP = -12.0, -3.4, 1.5, 14.0, 26.0, 38.0
C0, C1 = F1 - 0.6, ROOF - 0.6
UNDER = -1.2               # the ceiling of everything under the house
DOOR = 8.4                 # a doorway's height
RANK_Y = [2.25, 1.5, 0.75, 0.0, 0.0, 0.75, 1.5, 2.25]    # the Board steps down to its middle

# ------------------------------------------------------------------- plan
SQ = 12.0                  # a square of the Board
BOARD = 48.0               # half of it
COURT = 54.0               # the court's walls (the frame of the Board is in between)
WING = 78.0                # the wings' and the north range's outer faces
SOUTH = 72.0               # the south range's
TOWER = 80.0               # the towers' (they stand proud of the rest)
IN0, IN1 = COURT + T, WING - T             # inside a wing, court side and outer side
CORR = 62.0                # upstairs: the wall between a wing's corridor and its rooms
LANE = 6.0                 # a tower stair's width
N0, N1 = COURT + T, TOWER - T              # inside a tower
GALLERY = 66.0             # the wall behind the Grey Gallery (|z|)
STAIR_X = 18.0             # the stair hall's side walls (|x|)
GATE_X = 15.0              # the clock pavilion's
ARCH_X, ARCH_Y = 6.3, 11.4 # the gate passage's, and its height
MOAT = (-94.0, 94.0, -94.0, 90.0)
HOUSE = (-WING, WING, -WING, SOUTH)
WATER = (80.0, 94.0, -44.0, 10.0)          # where the swans keep the moat open
BRIDGE = (-7.0, 7.0, SOUTH, 90.0)
# the two stairs down from the Board: a1 (open) and h8 (inside the black rook)
TRAP_Z = {-1: (-44.8, -39.2), 1: (41.2, 46.8)}       # their lanes
TRAP_X = (37.5, 52.0)      # top and foot (|x|)
# under the house
TUN = (55.0, 63.0)         # the White and the Black tunnel (|x|)
KITCHEN = (-34.0, 34.0, -16.0, 16.0)
SPOKE = 4.0                # half the width of the kitchen's passages
BOX = (-54.0, 54.0, -77.0, -61.0)
CRYPT = (-77.0, -64.0, -36.0, -18.0)
CELLAR = (64.0, 77.0, -36.0, 0.0)
OUT_X = (56.0, 62.0)       # the tunnels under the moat (|x|)
OUT_Z = (TOWER, 104.0, 116.5)              # from the tower, the stair's foot, its top
# the grand stair
MIDWAY = (GF + F1) / 2.0
FOOT_Z, LAND_Z = -62.0, -70.0
# the library's stair, up its outer wall
LIB = (71.2, IN1, -9.0, -23.0)             # lane x0, x1; foot z, top z
VOID_W = [(-IN1, -CORR - H, -36.0 + H, -18.0 - H), (-IN1, -CORR - H, H, 18.0 - H)]      # chapel, throne
VOID_E = [(CORR + H, LIB[0], -28.6, -H), (LIB[0], IN1, LIB[3], -H), (CORR + H, IN1, H, 18.0 - H)]
LOFT_Z = -24.4             # the organ loft's edge, over the chapel

# the garden
BANK = 102.0
WALK = (-15.0, 15.0, 94.0, 138.0)          # the Pawn's Walk, eight ranks up to the south
MAZE = (-87.0, -39.0, 94.0, 134.0)        # six cells by five, eight across; the stair is in the fourth column
STABLE_A = (40.0, 88.0, 121.0, 137.0)      # the long leg of the L
STABLE_B = (72.0, 88.0, 97.0, 121.0)       # the short one
SUN = tuple(SKY["sun"])


def mix(a: str, c: str, k: float) -> str:
    """The colour ``k`` of the way from one to the other."""
    x = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    y = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(int(round(p + (q - p) * k)) for p, q in zip(x, y))


# white to black in nine, for the ranges that join the two wings
GREYS = [mix("#fbf0e8", "#3f3949", (k / 8.0) ** 1.12) for k in range(9)]


def grey_at(x: float) -> str:
    return GREYS[max(0, min(8, int((x + COURT) / (2 * COURT) * 9)))]


def rank_x(rank: int) -> float:
    return -BOARD + SQ * (rank - 0.5)


def file_z(name: str) -> float:
    return -BOARD + SQ * ("abcdefgh".index(name) + 0.5)


def square(name: str) -> Tuple[float, float, float]:
    """(x, y, z) of the middle of a square: "e4"."""
    rank = int(name[1])
    return rank_x(rank), RANK_Y[rank - 1], file_z(name[0])


# ================================================================= helpers
def bx(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, colour: str,
       **kw: Any) -> Dict[str, Any]:
    """A box by its faces, either way round (so the black half can be the
    white half with its x's turned over)."""
    wrap = kw.pop("dw", 0)
    part = b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0],
                 [abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)], colour, **kw)
    if wrap:
        part["dw"] = 1
    return part


def printed(b: ArenaArea, p: Sequence[float], size: Sequence[float], colour: str, decal: str, **kw: Any) -> None:
    """A box with its picture on every face of it."""
    b.box(p, size, colour, decal=decal, **kw)["dw"] = 1


def span(s: int, a: float, c: float) -> Tuple[float, float]:
    """The interval (a, c) on side ``s`` (-1 or 1) of the middle, in order."""
    return (s * a, s * c) if s > 0 else (s * c, s * a)


def prop(b: ArenaArea, key: str, x: float, z: float, y: float, quarter: int = 0) -> None:
    _place_kind(b, key, x, z, y, quarter, hide=False)


def _door(a: float, c: float, y: float = GF, h: float = DOOR) -> Tuple[float, float, float, float, str]:
    return (min(a, c), max(a, c), y, y + h, "door")


def _win(mid: float, w: float, y0: float, y1: float) -> Tuple[float, float, float, float, str]:
    return (mid - w / 2.0, mid + w / 2.0, y0, y1, "win")


def treads(b: ArenaArea, axis: str, near: float, far: float, lo: float, hi: float, y0: float, y1: float,
           colours: Sequence[str], fill: Optional[float] = None, thick: float = 1.0, rise: float = 1.3) -> None:
    """A flight from ``near`` (at y0) to ``far`` (at y1), its steps in turn in
    ``colours``: solid down to ``fill``, or each only ``thick`` under the one
    below it, for a flight with another underneath."""
    n = max(1, int(math.ceil(abs(y1 - y0) / rise - 1e-6)))
    dy, run = (y1 - y0) / n, (far - near) / n
    for i in range(n):
        top = y0 + dy * (i + 1) if dy > 0 else y0 + dy * i
        if dy < 0 and i == 0:
            top = y0 + dy
        if dy < 0:
            top = y0 + dy * (i + 1)
        bottom = fill if fill is not None else top - abs(dy) - thick
        a, c = near + run * i, near + run * (i + 1)
        if axis == "x":
            bx(b, a, c, bottom, top, lo, hi, colours[i % len(colours)])
        else:
            bx(b, lo, hi, bottom, top, a, c, colours[i % len(colours)])


def balustrade(b: ArenaArea, axis: str, at: float, lo: float, hi: float, y: float, colour: str,
               cap: str = "", height: float = 3.2, t: float = 0.7, screen: float = 0.0) -> None:
    """A rail that reads as stone balusters: a foot, a top, squat posts
    between them -- solid all through.  ``screen`` is a pane of glass on top,
    where somebody could climb over it and drop."""
    if hi - lo < 0.3:
        return
    cap = cap or colour

    def piece(a: float, c: float, y0: float, y1: float, half: float, col: str, **kw: Any) -> None:
        if axis == "x":
            bx(b, a, c, y0, y1, at - half, at + half, col, **kw)
        else:
            bx(b, at - half, at + half, y0, y1, a, c, col, **kw)

    piece(lo, hi, y, y + height - 0.5, t / 2.0 - 0.14, mix(colour, "#8a90a8", 0.35))
    piece(lo, hi, y + height - 0.5, y + height, t / 2.0, cap)
    n = max(1, int(round((hi - lo) / 2.2)))
    for k in range(n):
        m = lo + (hi - lo) * (k + 0.5) / n
        piece(m - 0.42, m + 0.42, y, y + height - 0.5, t / 2.0, colour)
    if screen:
        piece(lo, hi, y + height, y + height + screen, 0.1, GLASS, material="glass", alpha=0.25)


# ================================================================= chessmen
WHITE_MEN = (IVORY, IVORY_SHADE, SILVER)
BLACK_MEN = (EBONY, EBONY_SHADE, SILVER)
YEW_MEN = (YEW, YEW_DARK, YEW_LIGHT)
SNOWY = SNOW


def _taper(y0: float, y1: float, w0: float, w1: float, n: int, colour: str, waist: float = 0.0) -> List[Part]:
    """A turned stem: ``n`` drums from ``w0`` across at y0 to ``w1`` at y1."""
    out = []
    for k in range(n):
        u = (k + 0.5) / n
        w = w0 + (w1 - w0) * (1.0 - (1.0 - u) ** 1.7) - waist * math.sin(u * math.pi)
        out.append(C(0.0, y0 + (y1 - y0) * k / n, 0.0, w, (y1 - y0) / n, w, colour))
    return out


def chessman(kind: str, h: float, w: float, men: Sequence[str], snow: bool = True, fine: int = 1,
             crown: str = "") -> List[Part]:
    """One piece, ``h`` tall on a base ``w`` across, facing +z, its foot at
    the origin.  ``fine`` turns its stem in more drums (the great ones on the
    roofs); ``snow`` lies on whatever is flat on top."""
    main, shade, trim = men
    metal = "metal" if trim in (SILVER, GILT) else ""
    crown = crown or trim
    parts = [C(0.0, 0.0, 0.0, w, 0.045 * h, w, shade),
             C(0.0, 0.045 * h, 0.0, 0.93 * w, 0.04 * h, 0.93 * w, main),
             C(0.0, 0.085 * h, 0.0, 0.78 * w, 0.025 * h, 0.78 * w, trim, m=metal)]
    y = 0.11 * h
    cap = 0.012 * h + 0.06
    if kind == "pawn":
        parts += _taper(y, 0.56 * h, 0.7 * w, 0.34 * w, 4 * fine, main)
        parts += [C(0.0, 0.56 * h, 0.0, 0.6 * w, 0.045 * h, 0.6 * w, trim, m=metal),
                  C(0.0, 0.605 * h, 0.0, 0.34 * w, 0.03 * h, 0.34 * w, shade),
                  S(0.0, 0.615 * h, 0.0, 0.56 * w, 0.385 * h, 0.56 * w, main)]
        if snow:
            parts.append(S(0.0, 0.875 * h, 0.0, 0.42 * w, 0.14 * h, 0.42 * w, SNOWY, ghost=True))
    elif kind == "rook":
        # a stepped octagon, like the towers
        def oct_(y0: float, y1: float, d: float, colour: str) -> List[Part]:
            return [B(0.0, y0, 0.0, d, y1 - y0, 0.7 * d, colour),
                    B(0.0, y0 + 0.02, 0.0, 0.7 * d - 0.02, y1 - y0 - 0.05, d, colour)]
        parts += oct_(y, 0.62 * h, 0.66 * w, main)
        parts += oct_(0.62 * h, 0.66 * h, 0.76 * w, trim)
        parts += oct_(0.66 * h, 0.84 * h, 0.84 * w, main)
        for ax, az in ((1, 0), (-1, 0), (0, 1), (0, -1), (0.68, 0.68), (-0.68, 0.68), (0.68, -0.68), (-0.68, -0.68)):
            parts.append(B(ax * 0.35 * w, 0.84 * h, az * 0.35 * w, 0.13 * w, 0.15 * h, 0.13 * w, main))
            if snow:
                parts.append(B(ax * 0.35 * w, 0.99 * h, az * 0.35 * w, 0.14 * w, cap, 0.14 * w, SNOWY, ghost=True))
        parts.append(B(0.0, 0.84 * h, 0.0, 0.5 * w, 0.02 * h, 0.5 * w, SNOWY if snow else shade))
    elif kind == "knight":
        # a horse's head and neck, all of it blocks
        parts += [B(0.0, y, -0.03 * w, 0.5 * w, 0.13 * h, 0.6 * w, main),
                  B(0.0, 0.24 * h, -0.07 * w, 0.42 * w, 0.17 * h, 0.52 * w, main),
                  B(0.0, 0.41 * h, -0.12 * w, 0.37 * w, 0.17 * h, 0.44 * w, main),
                  B(0.0, 0.58 * h, -0.05 * w, 0.35 * w, 0.19 * h, 0.46 * w, main),
                  B(0.0, 0.70 * h, 0.02 * w, 0.36 * w, 0.17 * h, 0.5 * w, main),
                  B(0.0, 0.585 * h, 0.33 * w, 0.29 * w, 0.17 * h, 0.3 * w, main),
                  B(0.0, 0.535 * h, 0.42 * w, 0.27 * w, 0.13 * h, 0.2 * w, shade),
                  B(-0.11 * w, 0.87 * h, -0.13 * w, 0.09 * w, 0.12 * h, 0.12 * w, shade),
                  B(0.11 * w, 0.87 * h, -0.13 * w, 0.09 * w, 0.12 * h, 0.12 * w, shade)]
        for k in range(4):                                 # the mane, in steps
            parts.append(B(0.0, (0.2 + 0.17 * k) * h, (-0.36 + 0.02 * k) * w, 0.12 * w, 0.2 * h, 0.14 * w, shade))
        parts.append(B(0.0, 0.87 * h, 0.03 * w, 0.12 * w, 0.045 * h, 0.3 * w, SNOWY if snow else shade))
        for sx in (-1, 1):
            parts.append(B(sx * 0.18 * w, 0.75 * h, 0.12 * w, 0.03 * w, 0.045 * h, 0.09 * w, crown, m=metal))
            parts.append(B(sx * 0.1 * w, 0.56 * h, 0.525 * w, 0.05 * w, 0.03 * h, 0.02 * w, JET))
        parts.append(B(0.0, 0.58 * h, 0.25 * w, 0.38 * w, 0.18 * h, 0.05 * w, trim, m=metal))
        parts.append(B(0.0, 0.712 * h, -0.02 * w, 0.385 * w, 0.03 * h, 0.535 * w, trim, m=metal))
    elif kind == "bishop":
        parts += _taper(y, 0.58 * h, 0.7 * w, 0.28 * w, 5 * fine, main)
        parts += [C(0.0, 0.58 * h, 0.0, 0.56 * w, 0.03 * h, 0.56 * w, trim, m=metal),
                  C(0.0, 0.61 * h, 0.0, 0.42 * w, 0.03 * h, 0.42 * w, main)]
        for y0, y1, d in ((0.64, 0.7, 0.38), (0.7, 0.77, 0.47), (0.77, 0.83, 0.46), (0.83, 0.88, 0.37), (0.88, 0.925, 0.23)):
            parts.append(C(0.0, y0 * h, 0.0, d * w, (y1 - y0) * h, d * w, main))
        # the cut in the mitre, a stair of dark blocks
        for k in range(4):
            off = (-0.075 + 0.05 * k) * w
            reach = math.sqrt((0.232 * w) ** 2 - off * off) - 0.02 * w
            for sz in (1, -1):
                parts.append(B(off, (0.735 + 0.028 * k) * h, sz * reach, 0.056 * w, 0.034 * h, 0.05 * w, JET))
        parts.append(S(0.0, 0.915 * h, 0.0, 0.17 * w, 0.085 * h, 0.17 * w, crown, m=metal))
        if snow:
            parts.append(C(0.0, 0.61 * h, 0.0, 0.52 * w, cap, 0.52 * w, SNOWY, ghost=True))
    elif kind in ("queen", "king"):
        k_ = 1.0 if kind == "queen" else 0.92
        parts += _taper(y, 0.66 * h * k_, 0.72 * w, 0.32 * w, 6 * fine, main)
        parts += [C(0.0, 0.66 * h * k_, 0.0, 0.58 * w, 0.025 * h, 0.58 * w, trim, m=metal),
                  C(0.0, 0.685 * h * k_, 0.0, 0.44 * w, 0.03 * h, 0.44 * w, main)]
        y0 = 0.715 * h * k_
        for i, d in enumerate((0.36, 0.42, 0.5, 0.58)):
            parts.append(C(0.0, y0 + 0.032 * h * i, 0.0, d * w, 0.032 * h, d * w, main))
        rim = y0 + 0.128 * h
        parts.append(C(0.0, rim, 0.0, 0.6 * w, 0.018 * h, 0.6 * w, crown, m=metal))
        if kind == "queen":
            for i in range(8):
                a = i * math.pi / 4.0 + math.pi / 8.0
                px, pz = math.cos(a) * 0.255 * w, math.sin(a) * 0.255 * w
                parts.append(B(px, rim + 0.018 * h, pz, 0.075 * w, 0.045 * h, 0.075 * w, crown, m=metal))
            parts += [C(0.0, rim + 0.018 * h, 0.0, 0.36 * w, 0.035 * h, 0.36 * w, main),
                      C(0.0, rim + 0.053 * h, 0.0, 0.22 * w, 0.03 * h, 0.22 * w, main),
                      S(0.0, rim + 0.075 * h, 0.0, 0.16 * w, 0.075 * h, 0.16 * w, crown, m=metal)]
        else:
            parts += [C(0.0, rim + 0.018 * h, 0.0, 0.48 * w, 0.04 * h, 0.48 * w, main),
                      C(0.0, rim + 0.058 * h, 0.0, 0.3 * w, 0.035 * h, 0.3 * w, main),
                      B(0.0, rim + 0.09 * h, 0.0, 0.075 * w, 0.115 * h, 0.075 * w, crown, m=metal),
                      B(0.0, rim + 0.125 * h, 0.0, 0.24 * w, 0.034 * h, 0.073 * w, crown, m=metal)]
        if snow:
            parts.append(C(0.0, rim + 0.018 * h, 0.0, 0.56 * w, cap, 0.56 * w, SNOWY, ghost=True))
    return parts


# the size of each on the Board: (height, base)
MEN = {"pawn": (9.4, 6.4), "rook": (15.0, 9.6), "knight": (15.6, 9.2), "bishop": (18.0, 8.8), "queen": (21.5, 9.2),
       "king": (24.5, 9.6)}
# the count's last game: white to move, and mate in two
STANDING = [("king", "c1", 0), ("bishop", "g5", 0), ("pawn", "a2", 0), ("pawn", "b2", 0), ("pawn", "c2", 0),
            ("pawn", "e4", 0), ("pawn", "f2", 0), ("pawn", "g2", 0), ("pawn", "h2", 0),
            ("queen", "e6", 1), ("bishop", "f8", 1), ("pawn", "a7", 1), ("pawn", "e5", 1),
            ("pawn", "f7", 1), ("pawn", "g7", 1), ("pawn", "h7", 1)]
# the three that move, each where it stands and where it goes: switchable
MOVING = [("wq", "queen", "b3", "b8", 0), ("bn", "knight", "d7", "b8", 1), ("wr", "rook", "d1", "d8", 0)]
# after how many half-moves of the count's game each of them stands there (so
# that no two shadows that are ever out together lie on one another)
WHEN = {"bk_e8": (0, 1, 2), "wr_d1": (0, 1, 2), "bn_b8": (2, 3), "bk_down": (3,), "wq_b3": (0,), "wq_b8": (1,), "bn_d7": (0, 1),
        "wr_d8": (3,)}
# and the ones already taken, lying in the Box
TAKEN = [("bishop", 0), ("knight", 0), ("knight", 0), ("rook", 0), ("pawn", 0),
         ("bishop", 1), ("knight", 1), ("rook", 1), ("pawn", 1), ("pawn", 1), ("pawn", 1)]


def men_of(black: int) -> Sequence[str]:
    return BLACK_MEN if black else WHITE_MEN


def set_on_board(b: ArenaArea, kind: str, name: str, black: int) -> None:
    """A piece on its square: white's look east, black's west."""
    x, y, z = square(name)
    h, w = MEN[kind]
    stamp(b, chessman(kind, h, w, men_of(black)), x, z, y, 3 if black else 1)


# ================================================================ the walls
def _wing_walls(w: Walls, s: int) -> None:
    """The wing on side ``s`` (-1 the white one): its two long walls, its
    partitions on both floors."""
    out = IVORY if s < 0 else EBONY
    inside = "#f7f2e6" if s < 0 else "#453f50"
    # ---- the court side: a great window to a bay, the king's bay and the
    # end ones with doors onto the Board's frame
    court = [_door(5.0, 13.0, h=10.4), _win(-9.0, 6.4, GF + 1.7, 11.8), _win(-27.0, 6.4, GF + 1.7, 11.8)]
    if s < 0:
        court += [_door(-48.0, -42.0), _win(27.0, 6.4, GF + 1.7, 11.8), _door(42.0, 48.0)]
    else:
        court += [_door(-48.0, -42.0), _win(27.0, 6.4, GF + 1.7, 11.8), _door(41.0, 49.0, h=9.6)]
    court += [_win(m, 5.2, F1 + 2.6, F1 + 9.4) for m in (-45.0, -27.0, -9.0, 9.0, 27.0, 45.0)]
    w.add("z", s * (COURT + T / 2.0), -COURT, COURT, GF, C1, out, court, t=T, out=-s)
    outer = [_win(m, 5.2, GF + 2.1, 11.4) for m in (-45.0, -9.0, 27.0, 45.0)]
    if s > 0:
        # shelves all up the library's outer wall but for one window over the stair
        outer = [_win(m, 5.2, GF + 2.1, 11.4) for m in (-45.0, 27.0, 45.0)]
    outer += [_win(m, 5.2, F1 + 2.6, F1 + 9.4) for m in ((-45.0, -9.0, 27.0, 45.0) if s < 0 else (-45.0, 27.0, 45.0))]
    # the two thrones' high windows, the chapel's rose (its glass is its own)
    outer.append((9.0 - 4.0, 9.0 + 4.0, F1 + 1.0, F1 + 9.0, "round"))
    if s < 0:
        outer.append((-27.0 - 4.5, -27.0 + 4.5, F1 - 1.0, F1 + 8.0, "round"))
    w.add("z", s * (WING - T / 2.0), -COURT, COURT, GF, C1, out, outer, t=T, out=s)
    # ---- downstairs: the rooms run one into the next, doors in line
    near, far = (57.0, 62.6), (70.0, 75.6)
    cuts = {-1: {-36.0: [near], -18.0: [near], 0.0: [near, far], 18.0: [near, far]},
            1: {-36.0: [near], 0.0: [near], 18.0: [near, far], 36.0: [near, far]}}[s]
    for z, doors in cuts.items():
        w.add("x", z, *span(s, IN0, IN1), GF, C0, inside, [_door(*span(s, a, c)) for a, c in doors])
    # ---- upstairs: the corridor's wall, open over a balustrade where a room
    # below is two storeys high
    holes = []
    if s < 0:
        holes += [_door(-48.0, -42.4, F1), _door(-11.8, -6.2, F1), _door(24.2, 29.8, F1), _door(42.2, 47.8, F1)]
        holes.append(_door(-24.0, -18.6, F1))
        voids = [(-36.0, LOFT_Z), (0.0, 18.0)]
    else:
        holes += [_door(-48.0, -42.4, F1), _door(24.2, 29.8, F1), _door(42.2, 47.8, F1), _door(-35.4, -30.0, F1)]
        voids = [(-28.6, 0.0), (0.0, 18.0)]
    for a, c in voids:
        holes.append((a + 1.4, c - 1.4, F1 + 3.4, C1 - 1.6, "open"))
    w.add("z", s * CORR, -COURT, COURT, F1, C1, inside, holes)
    # the partitions between the rooms up there, and over the voids' edges
    for z in (-36.0, -18.0, 0.0, 18.0, 36.0):
        if s > 0 and z == -18.0:
            continue
        doors = [_door(*span(s, 66.4, 72.0), y=F1)] if z == 36.0 or (s < 0 and z == -18.0) else []
        w.add("x", z, *span(s, CORR + H, IN1), F1, C1, inside, doors)


def _tower_walls(w: Walls, sx: int, sz: int) -> None:
    out = IVORY if sx < 0 else EBONY
    y1 = TOP - 1.2
    # the wall toward the range (the north one or the south one)
    holes = [_door(*span(sz, 56.5, 62.5)), _door(*span(sz, 56.5, 62.3), y=F1)]
    if sz < 0:
        holes += [_door(*span(sz, 66.8, 72.6), y=UG, h=9.0), _door(*span(sz, 55.6, 61.2), y=ROOF, h=8.0)]
    w.add("z", sx * (COURT + T / 2.0), *span(sz, COURT, TOWER), UG, y1, out, holes, t=T, floor=UG, out=-sx)
    # the wall toward the wing
    holes = [_door(*span(sx, 56.2, 61.8), y=UG, h=9.0), _door(*span(sx, 57.0, 62.6)), _door(*span(sx, 55.9, 61.3), y=F1),
             _door(*span(sx, 70.0, 75.6), y=F1), _door(*span(sx, 55.9, 61.3), y=ROOF, h=8.0)]
    w.add("x", sz * (COURT + T / 2.0), *span(sx, N0, N1), UG, y1, out, holes, t=T, floor=UG, out=-sz)
    # the two outer walls: a slit to every flight
    levels = [GF, F1, ROOF]
    slits = [(sx * 67.0 - 1.2, sx * 67.0 + 1.2, y + 5.4, y + 10.6, "win") for y in levels]
    if sz > 0:
        slits.append(_door(*span(sx, *OUT_X), y=UG, h=9.0))
    w.add("x", sz * (TOWER - T / 2.0), *span(sx, N0, N1), UG, y1, out, slits, t=T, floor=UG, out=sz)
    slits = [(sz * 67.0 - 1.2, sz * 67.0 + 1.2, y + 11.8, y + 16.8, "win") for y in (GF, F1)]
    w.add("z", sx * (TOWER - T / 2.0), *span(sz, COURT, TOWER), UG, y1, out, slits, t=T, floor=UG, out=sx)


def _range_walls(w: Walls) -> None:
    """The north and south ranges, wall by wall in the nine greys: one grey to
    a twelfth of the gallery."""
    step = 2 * COURT / 9.0

    def run(z: float, y0: float, y1: float, holes: Sequence, out: int, lo: float = -COURT, hi: float = COURT) -> None:
        for k in range(9):
            a, c = -COURT + step * k, -COURT + step * (k + 1)
            a, c = max(a, lo), min(c, hi)
            if c - a > 0.05:
                w.add("x", z, a, c, y0, y1, GREYS[k], [h for h in holes if a - 1e-6 <= h[0] and h[1] <= c + 1e-6],
                      t=T, out=out)
    mids = [-48.0, -36.0, -24.0, -12.0, 0.0, 12.0, 24.0, 36.0, 48.0]
    # ---- north, the court side: doors at -36, 0 and 36, windows between
    gf = [_win(m, 5.4, GF + 1.7, 11.8) for m in (-48.0, -24.0, -12.0, 12.0, 24.0, 48.0)]
    gf += [_door(-38.8, -33.2), _door(33.2, 38.8), _door(-4.0, 4.0, h=10.4)]
    f1 = [_win(m, 5.0, F1 + 2.6, F1 + 9.4) for m in mids]
    run(-(COURT + T / 2.0), GF, C1, gf + f1, 1)
    # ---- north, the moat side: the great window over the stair is its own
    gf = [_win(m, 5.0, GF + 2.1, 11.4) for m in (-48.0, -24.0, 24.0, 36.0, 48.0)] + [_door(-38.8, -33.2)]
    f1 = [_win(m, 5.0, F1 + 2.6, F1 + 9.4) for m in (-48.0, -36.0, -24.0, 24.0, 36.0, 48.0)]
    run(-(WING - T / 2.0), GF, C1, gf + f1 + [(-5.4, 5.4, MIDWAY + 3.2, C1 - 2.6, "round")], -1)
    # ---- south: one storey but for the clock over the gate
    gf = [_win(m, 7.0, GF + 0.9, 12.2) for m in (-48.0, -24.0)] + [_door(-38.8, -33.2), _door(33.2, 38.8)]
    gf += [_win(m, 5.0, GF + 2.1, 11.4) for m in (24.0, 48.0)]
    for z, out in ((COURT + T / 2.0, -1), (SOUTH - T / 2.0, 1)):
        holes = list(gf)
        if out > 0:
            holes = [_win(m, 7.0, GF + 0.9, 12.2) for m in (-48.0, -36.0, -24.0)] + \
                [_win(m, 5.0, GF + 2.1, 11.4) for m in (24.0, 36.0, 48.0)]
        run(z, GF, C0, holes, out, hi=-GATE_X)
        run(z, GF, C0, holes, out, lo=GATE_X)
        for s, shade in ((-1, IVORY), (1, EBONY)):
            w.add("x", z, *span(s, 0.0, GATE_X), GF, C1, shade,
                  [(*span(s, 0.0, ARCH_X), GF, ARCH_Y, "open"), (*span(s, 2.3, 12.5), F1 + 0.7, F1 + 10.9, "round")], t=T, out=out)
    # ---- partitions: the back rooms, the stair hall, the lodges, the clock
    for s in (-1, 1):
        shade = GREYS[4 + s * 2]
        w.add("x", -GALLERY, *span(s, STAIR_X + H, COURT), GF, C0, shade,
              [_door(*span(s, 22.0, 28.0)), _door(*span(s, 45.0, 51.0))])
        w.add("z", s * STAIR_X, -IN1, -IN0, GF, C0, GREYS[4 + s], [_door(-65.0, -57.0, h=9.6)])
        w.add("z", s * STAIR_X, -IN1, -IN0, F1, C1, GREYS[4 + s], [_door(-61.6, -55.8, F1)])
        w.add("z", s * GATE_X, IN0, SOUTH - T, GF, C0, shade, [_door(60.0, 65.8)])
        w.add("z", s * ARCH_X, IN0, SOUTH - T, GF, C0, GREYS[4 + s], [_door(60.0, 65.8)])
        w.add("z", s * (GATE_X - T / 2.0), IN0, SOUTH - T, F1, C1, IVORY if s < 0 else EBONY, [_door(59.6, 65.4, F1)], t=T, out=s)


def _walls() -> Dict[int, Walls]:
    """All of them, by the colour of their trim: the white half's (-1), the
    black half's (1), the grey ranges' (0)."""
    w = {-1: Walls("#cdd4e4", "#dfe5f0"), 1: Walls(SILVER, "#aeb6c8"), 0: Walls("#c9b27a", "#d9dfeb")}
    for each in w.values():
        each.proud = 0.1
        each.trim_from_door = True
    for s in (-1, 1):
        _wing_walls(w[s], s)
        for sz in (-1, 1):
            _tower_walls(w[s], s, sz)
    _range_walls(w[0])
    return w


def _everywhere(w: Dict[int, Walls]) -> Walls:
    """One set with every wall in it, for a room between two colours."""
    whole = Walls(SILVER, PEARL)
    whole.walls = [each for s in (-1, 0, 1) for each in w[s].walls]
    return whole


def _glazing(b: ArenaArea, whole: Walls) -> None:
    """The bars of the windows, and a stone hood over each on its outside."""
    for each in whole.walls:
        axis, at = each["axis"], each["at"]
        for a, c, bottom, top, kind in each["holes"]:
            if kind != "win":
                continue
            wide = c - a
            bar = "#eef2fa" if each["colour"] != EBONY else "#9aa2b4"

            def piece(u0: float, u1: float, y0: float, y1: float, d0: float, d1: float, col: str, **kw: Any) -> None:
                if axis == "z":
                    bx(b, at + d0, at + d1, y0, y1, u0, u1, col, **kw)
                else:
                    bx(b, u0, u1, y0, y1, at + d0, at + d1, col, **kw)
            n = max(1, int(round(wide / 1.9)))
            for k in range(1, n):
                u = a + wide * k / n
                piece(u - 0.1, u + 0.1, bottom, top, -0.25, 0.25, bar, collide=False)
            m = max(1, int(round((top - bottom) / 2.4)))
            for k in range(1, m):
                y = bottom + (top - bottom) * k / m
                piece(a, c, y - 0.09, y + 0.09, -0.23, 0.23, bar, collide=False)
            if wide > 3.0:
                d = each["out"] * (each["t"] / 2.0)
                hood = mix(each["colour"], "#ffffff" if each["colour"] != EBONY else "#8a8296", 0.45)
                piece(a - 0.9, c + 0.9, top + 0.5, top + 1.0, min(d, d + each["out"] * 0.7), max(d, d + each["out"] * 0.7), hood)
                piece(a - 0.8, c + 0.8, top + 1.0, top + 1.2, min(d, d + each["out"] * 0.6), max(d, d + each["out"] * 0.6), SNOW)


# ============================================================ floors, ground
def _well(s: int) -> Tuple[float, float, float, float]:
    """The stair down from the Board, on the white side (a1) or the black."""
    return (*span(s, *TRAP_X), *TRAP_Z[s])


def under_rooms() -> List[Tuple[float, float, float, float]]:
    """Everything hollow under the house, in plan."""
    out = [KITCHEN, BOX, CRYPT, CELLAR, (-SPOKE, SPOKE, BOX[3], KITCHEN[2])]
    for s in (-1, 1):
        out += [(*span(s, *TUN), -COURT, COURT), (*span(s, KITCHEN[1], TUN[0]), -SPOKE, SPOKE), _well(s),
                (*span(s, TRAP_X[1], TUN[0]), *TRAP_Z[s])]
    out += [(CRYPT[1], -TUN[1], CRYPT[2], CRYPT[3]), (TUN[1], CELLAR[0], CELLAR[2], CELLAR[3])]
    return out


TOWERS = [(*span(sx, COURT, TOWER), *span(sz, COURT, TOWER)) for sx in (-1, 1) for sz in (-1, 1)]
OUTWAYS = [(*span(s, *OUT_X), OUT_Z[0], OUT_Z[2]) for s in (-1, 1)]
ROCK = "#8b90a6"


def _ground(b: ArenaArea) -> None:
    """The snow, the moat in it, the rock under the house with its rooms cut
    out, the two ways out under the ice."""
    whole = (-BANK - 16.0, BANK + 16.0, -BANK - 16.0, 140.0 + 16.0)
    stairs = [(o[0], o[1], OUT_Z[1] + 2.4, OUT_Z[2]) for o in OUTWAYS]
    for piece in carve(whole, [MOAT] + stairs):
        slab(b, piece, 0.0, 0.6, GROUND, studs=True)
    for piece in carve(whole, [MOAT] + OUTWAYS):
        slab(b, piece, -0.6, 12.4, ROCK)
    for o in OUTWAYS:                                      # the turf's roots, over the tunnels
        slab(b, (o[0], o[1], MOAT[3], OUT_Z[1] + 2.4), -0.6, 1.0, ROCK)
        slab(b, (o[0], o[1], TOWER, OUT_Z[2]), UG, 1.0, "#777c92")
    # ---- the rock the house stands on
    for piece in carve(HOUSE, TOWERS + under_rooms()):
        bx(b, piece[0], piece[1], UG, UNDER, piece[2], piece[3], ROCK)
    slab(b, (-TOWER, TOWER, -TOWER, TOWER), UG, 1.0, "#777c92")
    # ---- the moat: ice, and a stretch the swans keep open.  Over the ways
    # out the ice is clear, and you can see down into them (and up)
    clear = [(o[0], o[1], TOWER, MOAT[3]) for o in OUTWAYS]
    towers = [(max(t[0], MOAT[0]), min(t[1], MOAT[1]), t[2], t[3]) for t in TOWERS]
    for piece in carve(MOAT, [HOUSE, WATER, BRIDGE] + towers + clear):
        slab(b, piece, ICE, 0.4, ICE_BLUE, studs=True)
        slab(b, piece, ICE - 0.4, 2.0, DEEP)
    for c in clear:
        slab(b, c, ICE, 0.4, "#d8f2ff", material="glass", alpha=0.45)
        for s in (0, 1):                                   # the tunnel's walls, out in the moat
            x = c[s] + (-0.5 if s == 0 else 0.5)
            bx(b, x - 0.5, x + 0.5, UG, ICE - 2.4, c[2], c[3], ROCK)
    slab(b, WATER, ICE - 2.0, 1.0, "#1d4668")
    slab(b, WATER, ICE - 0.35, 0.12, "#3a86b4", material="glass", alpha=0.62, collide=False)


def _floors(b: ArenaArea) -> None:
    pale, dark = "#e9e4d8", "#2f2b38"
    # ---- the ground floor's slab under the wings and the ranges
    for s, colour in ((-1, pale), (1, dark)):
        bx(b, s * COURT, s * WING, UNDER, GF, -COURT, COURT, colour)
    step = 2 * COURT / 9.0
    for k in range(9):
        x0 = -COURT + step * k
        bx(b, x0, x0 + step, UNDER, GF, -WING, -COURT, GREYS[k])
        bx(b, x0, x0 + step, UNDER, GF, COURT, SOUTH, GREYS[k])
    # ---- upstairs: the wings, open over the tall rooms
    for s, voids, colour in ((-1, VOID_W, pale), (1, VOID_E, dark)):
        area = (*span(s, IN0, IN1), -COURT, COURT)
        cut = [v for v in voids]
        if s < 0:
            # the organ's loft runs out over the south end of the chapel
            x0, x1, _z0, _z1 = VOID_W[0]
            cut = [(x0, x1, _z0, LOFT_Z)] + cut[1:]
        for piece in carve(area, cut):
            slab(b, piece, F1, 0.6, colour)
        slab(b, (*span(s, COURT, WING), -COURT, COURT), ROOF, 0.6, SLATE if s > 0 else "#aab6cc")
    # ---- the ranges upstairs: the ballroom, the stair's landing, the study
    for x0, x1, colour in ((-COURT, -STAIR_X - H, GREYS[1]), (STAIR_X + H, COURT, GREYS[7])):
        slab(b, (x0, x1, -IN1, -IN0), F1, 0.6, colour)
    slab(b, (-STAIR_X + H + 0.06, STAIR_X - H - 0.06, FOOT_Z, -IN0), F1, 0.6, GREYS[4])
    slab(b, (-COURT, COURT, -WING, -COURT), ROOF, 0.6, "#8492ac")
    slab(b, (GATE_X, COURT, COURT, SOUTH), F1, 0.6, "#8492ac")
    slab(b, (-GATE_X, GATE_X, COURT, SOUTH), ROOF, 0.6, "#8492ac")
    slab(b, (-GATE_X + T, GATE_X - T, IN0, SOUTH - T), F1, 0.6, GREYS[4])
    # the orangery's roof: an iron gangway through the glass
    slab(b, (-COURT, -GATE_X, 59.0, 66.0), F1, 0.6, "#9aa6ba")
    slab(b, (-COURT, -GATE_X, COURT, IN0), F1, 0.6, "#c2cad8")
    slab(b, (-COURT, -GATE_X, SOUTH - T, SOUTH), F1, 0.6, "#c2cad8")
    for z0, z1 in ((IN0, 59.0), (66.0, SOUTH - T)):
        slab(b, (-COURT, -GATE_X, z0, z1), F1 - 0.1, 0.3, "#cfeaf6", material="glass", alpha=0.4)
        for k in range(13):
            x = -COURT + 1.5 + k * 3.0
            bx(b, x - 0.15, x + 0.15, C0, F1 + 0.02, z0, z1, "#7c8aa0", collide=False)


# =============================================================== the towers
def _tower(b: ArenaArea, sx: int, sz: int) -> None:
    """One of the four rooks: a square stair round a solid core, from the
    tunnels to the battlements.  Its two inner sides carry the landings, its
    two outer sides the flights."""
    white = sx < 0
    main, shade = (IVORY, IVORY_SHADE) if white else (EBONY, EBONY_SHADE)
    core = "#e6dcc6" if white else "#464152"
    steps = ("#f7f3ea", "#a9afc0") if white else ("#5a5468", "#2c2833")
    in0, in1, l0, l1 = N0, N1, N0 + LANE, N1 - LANE

    def box(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, c: str, **kw: Any):
        return bx(b, sx * x0, sx * x1, y0, y1, sz * z0, sz * z1, c, **kw)

    box(l0, l1, UG, TOP - 1.2, l0, l1, core)
    levels = [UG, GF, F1, ROOF, TOP]
    for k in range(4):
        y0, y1 = levels[k], levels[k + 1]
        ym = (y0 + y1) / 2.0
        fill = UG if k == 0 else None
        # up along the outer z side, a landing in the corner, up the outer x side
        treads(b, "x", sx * l0, sx * l1, *span(sz, l1, in1), y0, ym, steps, fill=fill)
        box(l1, in1, UG if k == 0 else ym - 1.4, ym, l1, in1, steps[k % 2])
        treads(b, "z", sz * l1, sz * l0, *span(sx, l1, in1), ym, y1, steps, fill=fill)
        if k < 3:
            box(in0, in1, y1 - 0.6, y1, in0, l0, steps[0])
            box(in0, l0, y1 - 0.6, y1, l0, in1, steps[0])
    # ---- the platform, flaring out like a rook's head, its parapet
    r0, r1 = COURT - 1.4, TOWER + 1.4
    ring = (sx * (r0 + 0.7), sx * (r1 - 0.7), sz * (r0 + 0.7), sz * (r1 - 0.7))
    hole_a = (*span(sx, l0, in1), *span(sz, l1, in1))
    hole_b = (*span(sx, l1, in1), *span(sz, l0, l1))
    well = [(*span(sx, COURT, TOWER), *span(sz, COURT, TOWER))]
    for piece in carve((min(ring[:2]), max(ring[:2]), min(ring[2:]), max(ring[2:])), well):
        bx(b, piece[0], piece[1], TOP - 2.6, TOP - 1.2, piece[2], piece[3], shade)
    for piece in carve((*span(sx, r0, r1), *span(sz, r0, r1)), [hole_a, hole_b]):
        bx(b, piece[0], piece[1], TOP - 1.2, TOP, piece[2], piece[3], main, studs=True)
    for a, c, along in ((r0, r1, "x"), (r0 + 1.0, r1 - 1.0, "z")):
        for edge in (r0, r1 - 1.0):
            if along == "x":
                box(a, c, TOP, TOP + 2.6, edge, edge + 1.0, main)
            else:
                box(edge, edge + 1.0, TOP, TOP + 2.6, a, c, main)
    n = 5
    for i in range(n):
        u0 = r0 + 0.2 + (r1 - r0 - 4.2) * i / (n - 1.0)
        for edge in (r0 - 0.15, r1 - 1.15):
            box(u0, u0 + 3.8, TOP + 2.6, TOP + 5.6, edge, edge + 1.3, main)
            box(u0 - 0.1, u0 + 3.9, TOP + 5.6, TOP + 5.9, edge - 0.1, edge + 1.4, SNOW)
            if 0 < i < n - 1:
                box(edge, edge + 1.3, TOP + 2.6, TOP + 5.6, u0, u0 + 3.8, main)
                box(edge - 0.1, edge + 1.4, TOP + 5.6, TOP + 5.9, u0 - 0.1, u0 + 3.9, SNOW)
    # the rails round its stairhead
    cap = SILVER
    balustrade(b, "x", sz * (l1 - 0.35), *span(sx, l0, l1), TOP, main, cap)
    balustrade(b, "z", sx * (l1 - 0.35), *span(sz, l0 + 0.0, l1 - 0.7), TOP, main, cap)
    balustrade(b, "z", sx * (l0 - 0.35), *span(sz, l1, in1), TOP, main, cap)
    # ---- outside: corner buttresses, two string courses, a chequer band
    for ux in (COURT, TOWER):
        for uz in (COURT, TOWER):
            if ux == COURT and uz == COURT:
                continue
            x0, x1 = (ux - 0.5, ux + 2.2) if ux == COURT else (ux - 2.2, ux + 0.5)
            z0, z1 = (uz - 0.5, uz + 2.2) if uz == COURT else (uz - 2.2, uz + 0.5)
            bottom = ICE
            x0, z0 = COURT + 0.02 if ux == COURT else x0, COURT + 0.02 if uz == COURT else z0
            if ux == COURT:
                # it stands against the range: only its outer half shows
                box(x0, x1, bottom, TOP - 2.6, TOWER - 0.02, TOWER + 0.5, shade)
            elif uz == COURT:
                box(TOWER - 0.02, TOWER + 0.5, bottom, TOP - 2.6, z0, z1, shade)
            else:
                box(TOWER - 0.02, TOWER + 0.5, bottom, TOP - 2.6, z0, TOWER + 0.5, shade)
                box(x0, TOWER - 0.02, bottom, TOP - 2.6, TOWER - 0.02, TOWER + 0.5, shade)
    for y, h in ((GF - 0.2, 0.9), (F1 - 0.6, 0.9), (ROOF - 0.5, 0.9)):
        box(TOWER, TOWER + 0.3, y, y + h, COURT + 2.4, TOWER - 2.3, mix(main, "#ffffff", 0.35))
        box(COURT + 2.4, TOWER - 2.3, y, y + h, TOWER, TOWER + 0.3, mix(main, "#ffffff", 0.35))
    for i in range(12):
        for row in (0, 1):
            if (i + row) % 2:
                u = COURT + 2.6 + i * 1.74
                c = EBONY if white else "#d8dce8"
                box(TOWER + 0.02, TOWER + 0.12, TOP - 6.4 + row * 1.7, TOP - 4.7 + row * 1.7, u, u + 1.74, c, collide=False)
                box(u, u + 1.74, TOP - 6.4 + row * 1.7, TOP - 4.7 + row * 1.7, TOWER + 0.02, TOWER + 0.12, c, collide=False)


# ================================================================ the stairs
def _stairs(b: ArenaArea) -> None:
    # ---- the grand stair: one flight in grey to the landing, then white up
    # the west side and black up the east
    grey = (GREYS[3], GREYS[5])
    treads(b, "z", FOOT_Z, LAND_Z, -6.0, 6.0, GF, MIDWAY, grey, fill=GF)
    bx(b, -STAIR_X + H + 0.06, STAIR_X - H - 0.06, GF, MIDWAY, -IN1 + 0.06, LAND_Z, GREYS[4])
    treads(b, "z", LAND_Z, FOOT_Z, -STAIR_X + H + 0.06, -9.9, MIDWAY, F1, ("#f7f3ea", "#dcd3c0"), fill=GF)
    treads(b, "z", LAND_Z, FOOT_Z, 9.9, STAIR_X - H - 0.06, MIDWAY, F1, ("#3d3847", "#2a2632"), fill=GF)
    n = 5
    for s, colour in ((-1, IVORY), (1, EBONY)):
        for i in range(n):
            z0 = LAND_Z + (FOOT_Z - LAND_Z) * i / n
            y = MIDWAY + (F1 - MIDWAY) * (i + 1) / n
            bx(b, *span(s, 9.3, 9.9), GF, y + 3.0, z0, z0 + (FOOT_Z - LAND_Z) / n, colour)
            bx(b, *span(s, 9.25, 9.95), y + 3.0, y + 3.25, z0, z0 + (FOOT_Z - LAND_Z) / n, SILVER, material="metal")
            y = GF + (MIDWAY - GF) * (i + 1) / n
            z1 = FOOT_Z + (LAND_Z - FOOT_Z) * (i + 1) / n
            bx(b, *span(s, 6.0, 6.6), GF, y + 3.0, z1, z1 + (FOOT_Z - LAND_Z) / n, GREYS[4 + s])
            bx(b, *span(s, 5.95, 6.65), y + 3.0, y + 3.25, z1, z1 + (FOOT_Z - LAND_Z) / n, SILVER, material="metal")
        balustrade(b, "x", LAND_Z - 0.35, *span(s, 6.0, 9.9), MIDWAY, GREYS[4 + s], SILVER)
    balustrade(b, "x", FOOT_Z + 0.35, -9.7, 9.7, F1, GREYS[4], SILVER)
    # ---- the library's, up its outer wall
    treads(b, "z", LIB[2], LIB[3], LIB[0], LIB[1], GF, F1, ("#4a4356", "#3a3444"), fill=GF, rise=1.6)
    for i in range(8):
        z1 = LIB[2] + (LIB[3] - LIB[2]) * (i + 1) / 8.0
        y = GF + (F1 - GF) * (i + 1) / 8.0
        bx(b, LIB[0] - 0.5, LIB[0], GF, y + 3.0, z1, z1 + 1.75, EBONY)
        bx(b, LIB[0] - 0.55, LIB[0] + 0.05, y + 3.0, y + 3.25, z1, z1 + 1.75, SILVER, material="metal")
    # ---- down from the Board: a1, open to the sky, and h8, in the rook
    for s, colours in ((-1, ("#efeadf", "#c9c2b2")), (1, ("#4a4556", "#322e3b"))):
        z0, z1 = TRAP_Z[s]
        treads(b, "x", s * TRAP_X[1], s * TRAP_X[0], z0, z1, UG, RANK_Y[0], colours, fill=UG, rise=1.45)
    # ---- the ways out under the moat: up to the grave, up to the stables
    for s in (-1, 1):
        treads(b, "z", OUT_Z[1], OUT_Z[2], *span(s, *OUT_X), UG, 0.0, ("#9a9fb4", "#7f849a"), fill=UG)


# ================================================================ the Board
def _board(b: ArenaArea) -> None:
    """Sixty-four squares of marble, twelve across, stepping down to the
    middle; the walnut frame round them with its letters and numbers; the
    pieces that never move."""
    light, dark = "#fff6e6", "#3d3849"
    for i in range(8):                                     # files, a to h
        for j in range(8):                                 # ranks, 1 to 8
            x0, z0 = -BOARD + SQ * j, -BOARD + SQ * i
            colour = dark if (i + j) % 2 == 0 else light
            area = (x0, x0 + SQ, z0, z0 + SQ)
            holes = [_well(-1)] if (i, j) == (0, 0) else ([_well(1)] if (i, j) == (7, 7) else [])
            for piece in carve(area, holes):
                bx(b, piece[0], piece[1], UNDER, RANK_Y[j], piece[2], piece[3], colour, studs=True)
    # ---- the frame: walnut, a line of brass, the letters and the numbers
    for x0, x1, z0, z1 in ((-COURT, COURT, -COURT, -BOARD), (-COURT, COURT, BOARD, COURT), (-COURT, -BOARD, -BOARD, BOARD),
                           (BOARD, COURT, -BOARD, BOARD)):
        holes = [_well(-1), _well(1)]
        for piece in carve((x0, x1, z0, z1), holes):
            bx(b, piece[0], piece[1], UNDER, GF, piece[2], piece[3], WALNUT, studs=True)
    for s in (-1, 1):                                      # over the two stairs: only a lid
        w = _well(s)
        bx(b, *span(s, BOARD, TRAP_X[1]), GF - 0.6, GF, w[2], w[3], WALNUT, studs=True)
    d = 0.5
    for x0, x1, z0, z1 in ((-COURT + 1, COURT - 1, -COURT + 1, -COURT + 1 + d), (-COURT + 1, COURT - 1, COURT - 1 - d, COURT - 1),
                           (-COURT + 1, -COURT + 1 + d, -COURT + 1 + d, COURT - 1 - d),
                           (COURT - 1 - d, COURT - 1, -COURT + 1 + d, COURT - 1 - d)):
        bx(b, x0, x1, GF, GF + 0.06, z0, z1, GILT, collide=False, material="metal")
    for i, name in enumerate("abcdefgh"):
        z = file_z(name)
        for x in (-50.6, 50.6):
            bx(b, x - 1.7, x + 1.7, GF, GF + 0.07, z - 1.7, z + 1.7, WALNUT_DARK, collide=False,
               decal=sign_decal(name.upper(), WALNUT_DARK, "#f2cc62"), dw=1)
        for zz in (-50.6, 50.6):
            x = rank_x(i + 1)
            bx(b, x - 1.7, x + 1.7, GF, GF + 0.07, zz - 1.7, zz + 1.7, WALNUT_DARK, collide=False,
               decal=sign_decal(str(i + 1), WALNUT_DARK, "#f2cc62"), dw=1)
    for kind, name, black in STANDING:
        set_on_board(b, kind, name, black)
    _black_rook(b)
    # ---- a1's stairhead: a balustrade round the open well
    # (open at the top of its south side, toward b1)
    z0, z1 = TRAP_Z[-1]
    y = RANK_Y[0]
    balustrade(b, "x", z0 - 0.35, -BOARD, -TRAP_X[0], y, IVORY, SILVER)
    balustrade(b, "x", z1 + 0.35, -BOARD, -42.4, y, IVORY, SILVER)
    bx(b, -BOARD - 0.7, -BOARD, GF, y + 3.2, z0 - 0.7, z1 + 0.7, IVORY)


def _black_rook(b: ArenaArea) -> None:
    """The rook on h8, hollow: a door on its north side, toward g8, and
    inside it the stair down to the Black tunnel."""
    main, shade, _t = BLACK_MEN
    y = RANK_Y[7]
    x0, x1, z0, z1 = 36.3, 47.8, 36.3, 47.8
    top = y + 12.0
    lane = TRAP_Z[1]
    door = (37.5, 43.3)
    bx(b, x0, door[0], y, top, z0, z0 + 1.0, main)
    bx(b, door[1], x1, y, top, z0, z0 + 1.0, main)
    bx(b, door[0], door[1], y + 9.0, top, z0, z0 + 1.0, main)
    bx(b, x0, x1, y, top, lane[1], z1, main)
    bx(b, x0, x0 + 1.0, y, top, z0 + 1.0, lane[1], main)
    bx(b, x1 - 1.0, x1, y, top, z0 + 1.0, lane[0], main)
    bx(b, x1 - 1.0, x1, GF, top, lane[0], lane[1], main)
    bx(b, x0 + 1.0, x1 - 1.0, top - 0.8, top, z0 + 1.0, lane[1], shade)
    # its foot, its silver bands, its flared head and the merlons on it
    for (a0, a1, c0, c1) in ((x0 - 0.25, door[0], z0 - 0.25, z0), (door[1], x1 + 0.2, z0 - 0.25, z0), (x0 - 0.25, x1 + 0.2, z1, z1 + 0.2),
                             (x0 - 0.25, x0, z0, z1), (x1, x1 + 0.2, z0, z1)):
        bx(b, a0, a1, y, y + 1.0, c0, c1, shade)
        bx(b, a0, a1, y + 1.0, y + 1.3, c0, c1, SILVER, material="metal")
    bx(b, x0 - 0.5, x1 + 0.5, top, top + 2.2, z0 - 0.5, z1 + 0.5, main)
    bx(b, x0 - 0.7, x1 + 0.7, top - 0.5, top, z0 - 0.7, z0, SILVER, material="metal")
    bx(b, x0 - 0.7, x1 + 0.7, top - 0.5, top, z1, z1 + 0.7, SILVER, material="metal")
    bx(b, x0 - 0.7, x0, top - 0.5, top, z0, z1, SILVER, material="metal")
    bx(b, x1, x1 + 0.7, top - 0.5, top, z0, z1, SILVER, material="metal")
    for i in range(4):
        u = x0 - 0.5 + i * 3.4
        for zz in (z0 - 0.5, z1 - 1.3):
            bx(b, u, u + 2.3, top + 2.2, top + 4.6, zz, zz + 1.8, main)
            bx(b, u - 0.05, u + 2.35, top + 4.6, top + 4.85, zz - 0.05, zz + 1.85, SNOW)
        if 0 < i < 3:
            for xx in (x0 - 0.5, x1 - 1.3):
                bx(b, xx, xx + 1.8, top + 2.2, top + 4.6, u, u + 2.3, main)
                bx(b, xx - 0.05, xx + 1.85, top + 4.6, top + 4.85, u - 0.05, u + 2.35, SNOW)
    # the door's silver frame, a lamp on the wall over the stair
    for x in (door[0] - 0.5, door[1]):
        bx(b, x, x + 0.5, y + 1.3, y + 9.4, z0 - 0.3, z0 - 0.02, SILVER, material="metal")
    bx(b, door[0], door[1], y + 8.9, y + 9.4, z0 - 0.3, z0 - 0.02, SILVER, material="metal")
    bx(b, x1 - 1.4, x1 - 1.0, y + 5.0, y + 6.6, 43.4, 44.6, WARM, material="neon", collide=False)
    b.box([x0 - 0.06, y + 7.0, 42.0], [3.6, 5.4, 0.12], main, r=[0.0, -math.pi / 2.0, 0.0], collide=False, decal="chess_crest_b")


def _switchable(b: ArenaArea, parts: List[Dict[str, Any]]) -> None:
    """Make detached parts ready to be a switchable solid: its boxes collide
    as they are written, so a quarter turn is worked into the size, and round
    parts get a clear box to collide by (their foot's as wide as it is)."""
    clear, foot = [], min(part["p"][1] - part["s"][1] / 2.0 for part in parts)
    for part in parts:
        r = part.pop("r", None)
        if r and int(round(r[1] / (math.pi / 2.0))) % 2:
            part["s"] = [part["s"][2], part["s"][1], part["s"][0]]
        if part.get("col") and part["t"] != "box":
            part.pop("col")
            w, h, d = part["s"]
            k = 1.0 if part["p"][1] - h / 2.0 < foot + 2.6 else 0.86
            clear.append({"t": "box", "p": list(part["p"]), "s": [round(w * k, 3), h, round(d * k, 3)], "c": part["c"],
                          "col": 1, "a": 0.0})
    parts.extend(clear)


def _moving_men(b: ArenaArea) -> None:
    """The pieces the count's game still has to move -- the white queen, the
    black knight, the white rook -- each a switchable solid where it stands
    and another where it goes.  The queen, once taken, turns up in the Box;
    the black king stands until he is mated, and then lies where he fell."""
    for key, kind, start, end, black in MOVING:
        for name, on in ((start, True), (end, False)):
            with b.detached() as parts:
                set_on_board(b, kind, name, black)
            _switchable(b, parts)
            b.dynamic("%s_%s" % (key, name), parts, on=on, group="men")
    with b.detached() as parts:
        set_on_board(b, "king", "e8", 1)
    _switchable(b, parts)
    b.dynamic("bk_e8", parts, on=True, group="men")
    x, y, z = square("e8")
    with b.detached() as parts:
        _lying(b, "king", BLACK_MEN, x - 7.6, y, z, -1, 0.9)
    b.dynamic("bk_down", parts, on=False, group="men")
    with b.detached() as parts:
        _lying(b, "queen", WHITE_MEN, 0.0, UG + 0.3, -72.6, 1, 0.68)
    b.dynamic("wq_box", parts, on=False, group="men")


def _lying(b: ArenaArea, kind: str, men: Sequence[str], x: float, y: float, z: float, way: int = 1,
           scale: float = 0.7) -> None:
    """A captured piece on its side along x, its base to the west (``way`` 1)
    or the east: the same shapes, laid down in blocks (a turned stem on its
    side is a row of square drums: solid, and a body can stand on it)."""
    h, w = MEN[kind]
    h, w = h * scale, w * scale
    for part in chessman(kind, h, w, men, snow=False):
        px, py, pz = part["p"]
        sx, sy, sz = part["s"]
        t = part["t"]
        k = 0.84 if t in ("cyl", "sph") else 1.0
        b.box([x + way * (py - h / 2.0), y + w * 0.46 + pz * 0.98, z + px], [sy, max(0.2, sz * k), max(0.2, sx * k)],
              part["c"], material=part.get("m", ""))


# ================================================================ the roofs
def _facades(b: ArenaArea) -> None:
    """What stands proud of the walls: pilasters between the bays, the string
    course, the cornice, the plinth down to the ice, the parapets."""
    for s in (-1, 1):
        main = IVORY if s < 0 else EBONY
        pale = "#fffaf0" if s < 0 else "#5d576c"
        base = IVORY_SHADE if s < 0 else EBONY_SHADE
        for z in (-53.0, -36.0, -18.0, 0.0, 18.0, 36.0, 53.0):
            for x0, x1 in ((COURT - 0.6, COURT), (WING, WING + 0.6)):
                foot = GF if x1 == COURT else ICE
                bx(b, s * x0, s * x1, foot, C1 - 0.6, z - 0.9, z + 0.9, pale)
                out = -0.25 if x1 == COURT else 0.25
                xa, xb = (x0 + out, x1) if out < 0 else (x0, x1 + out)
                bx(b, s * xa, s * xb, C1 - 0.6, C1 + 0.4, z - 1.2, z + 1.2, SILVER, material="metal")
                bx(b, s * xa, s * xb, foot, foot + 1.4, z - 1.2, z + 1.2, base)
        edges = (-53.0, -36.0, -18.0, 0.0, 18.0, 36.0, 53.0)
        for za, zb in zip(edges, edges[1:]):
            for x0, x1 in ((COURT - 0.35, COURT), (WING, WING + 0.35)):
                bx(b, s * x0, s * x1, F1 - 0.9, F1 + 0.1, za + 0.9, zb - 0.9, pale)
                bx(b, s * x0, s * x1, C1 - 0.6, C1 + 0.2, za + 1.2, zb - 1.2, pale)
        # the plinth, in rough courses, from the ice up
        for za, zb in zip(edges, edges[1:]):
            for r in range(3):
                bx(b, s * WING, s * (WING + 0.5 - r * 0.12), ICE + r * 1.5, ICE + (r + 1) * 1.5, za + 0.9 + 0.35, zb - 1.25,
                   mix(base, "#8b90a6", 0.55 - 0.15 * r))
        # the roof: a court-side parapet with merlons, a plain one outside
        for z0, z1, x in ((-COURT, COURT, COURT), (-COURT, COURT, WING - 1.0)):
            bx(b, s * x, s * (x + 1.0), ROOF, ROOF + 2.4, z0, z1, main)
        for k in range(18):
            z = -COURT + 1.5 + k * 6.0
            bx(b, s * (COURT - 0.1), s * (COURT + 1.1), ROOF + 2.4, ROOF + 4.6, z, z + 3.0, main)
            bx(b, s * (COURT - 0.2), s * (COURT + 1.2), ROOF + 4.6, ROOF + 4.9, z - 0.1, z + 3.1, SNOW)
        bx(b, s * (WING - 1.1), s * (WING + 0.1), ROOF + 2.4, ROOF + 2.7, -COURT, COURT, SNOW)
    step = 2 * COURT / 9.0
    for k in range(9):
        x0 = -COURT + step * k
        c = GREYS[k]
        lift = mix(c, "#ffffff", 0.3)
        # the north range, court side and moat side; the south range's two
        for z, out, top, foot in ((-COURT, 1, ROOF, GF), (-WING, -1, ROOF, ICE)):
            if x0 > -COURT:
                bx(b, x0 - 0.9, x0 + 0.9, foot, C1 - 0.6, z, z + out * 0.6, lift)
                bx(b, x0 - 1.2, x0 + 1.2, C1 - 0.6, C1 + 0.4, z, z + out * 0.85, SILVER, material="metal")
                bx(b, x0 - 1.2, x0 + 1.2, foot, foot + 1.4, z, z + out * 0.85, mix(c, "#50506a", 0.4))
            a0 = x0 + (0.9 if x0 > -COURT else 0.0)
            a1 = x0 + step - (0.9 if k < 8 else 0.0)
            bx(b, a0, a1, F1 - 0.9, F1 + 0.1, z, z + out * 0.35, lift)
            bx(b, a0 + 0.3, a1 - 0.3, C1 - 0.6, C1 + 0.2, z, z + out * 0.35, lift)
            zz = (z, z - out)
            bx(b, x0, x0 + step, ROOF, ROOF + 2.4, zz[0], zz[1], c)
            for m in (1.0, 7.0):
                bx(b, x0 + m, x0 + m + 4.0, ROOF + 2.4, ROOF + 4.6 if out > 0 else ROOF + 2.7, zz[0] + out * 0.1, zz[1] - out * 0.1,
                   c if out > 0 else SNOW)
                if out > 0:
                    bx(b, x0 + m - 0.1, x0 + m + 4.1, ROOF + 4.6, ROOF + 4.9, zz[0] + out * 0.2, zz[1] - out * 0.2, SNOW)
        for z, out, foot in ((COURT, -1, GF), (SOUTH, 1, ICE)):
            a0, a1 = x0, x0 + step
            if -GATE_X < (a0 + a1) / 2.0 < GATE_X:
                continue
            if a1 > -GATE_X and a0 < -GATE_X:
                a1 = -GATE_X
            if a0 < GATE_X < a1:
                a0 = GATE_X
            bx(b, a0, a1, F1 - 0.9, F1 + 0.1, z, z + out * 0.35, lift)
            zz = (z, z - out)
            bx(b, a0, a1, F1, F1 + 2.6, zz[0], zz[1], c)
            bx(b, a0, a1, F1 + 2.6, F1 + 2.9, zz[0] + out * 0.1, zz[1] - out * 0.1, SNOW)
            if x0 > -COURT and abs(x0) > GATE_X:
                bx(b, x0 - 0.9, x0 + 0.9, foot, F1 - 0.9, z, z + out * 0.6, lift)
        for r in range(3):
            bx(b, x0 + (1.25 if x0 > -COURT else 0.0), x0 + step - (1.25 if k < 8 else 0.0), ICE + r * 1.5, ICE + (r + 1) * 1.5,
               -WING, -WING - 0.5 + r * 0.12, mix(c, "#8b90a6", 0.55 - 0.15 * r))


def _bands(b: ArenaArea) -> None:
    """A chequered band under the merlons, right round the house."""
    def tile(x0: float, x1: float, y: float, z0: float, z1: float, h: float = 1.5) -> None:
        bx(b, x0, x1, y, y + h, z0, z1, "#f4f0f4", collide=False, decal="chess_frieze", dw=1)
    for s in (-1, 1):
        for k in range(6):
            for half in (0, 1):
                z0 = -53.0 + k * 17.67 + half * 8.83
                tile(s * COURT, s * (COURT - 0.07), ROOF + 0.5, z0, z0 + 8.83)
                tile(s * WING, s * (WING + 0.07), ROOF + 0.5, z0, z0 + 8.83)
    for k in range(9):
        x0 = -COURT + 12.0 * k
        tile(x0, x0 + 12.0, ROOF + 0.4, -COURT, -COURT + 0.07, 1.7)
        tile(x0, x0 + 12.0, ROOF + 0.4, -WING, -WING - 0.07, 1.7)
    for s in (-1, 1):
        for k in range(3):
            x0, x1 = span(s, GATE_X + 13.0 * k, GATE_X + 13.0 * (k + 1))
            tile(x0, x1, F1 + 0.6, COURT, COURT - 0.07, 1.6)
            tile(x0, x1, F1 + 0.6, SOUTH, SOUTH + 0.07, 1.6)


def _flanks(b: ArenaArea) -> None:
    """The long outer walls, over the ice: a chessman in a niche or a banner
    wherever there is no window, icicles along the string course."""
    for s in (-1, 1):
        men = WHITE_MEN if s < 0 else BLACK_MEN
        dark = IVORY_SHADE if s < 0 else EBONY_SHADE
        pale = "#fffaf4" if s < 0 else EBONY_LIGHT
        niches = (("bishop", -27.0), ("king", 9.0)) if s < 0 else (("rook", -27.0), ("knight", -9.0), ("queen", 9.0))
        for kind, z in niches:
            x = WING
            bx(b, s * x, s * (x + 0.12), GF + 0.4, GF + 10.2, z - 3.0, z + 3.0, mix(dark, "#50648a", 0.25))
            for side in (-1, 1):
                bx(b, s * x, s * (x + 0.9), GF - 0.6, GF + 10.2, z + side * 3.0, z + side * 3.9, pale)
            bx(b, s * x, s * (x + 1.3), GF + 10.2, GF + 11.0, z - 4.3, z + 4.3, pale)
            bx(b, s * x, s * (x + 1.2), GF + 11.0, GF + 11.3, z - 4.1, z + 4.1, SNOW)
            bx(b, s * x, s * (x + 3.4), GF - 0.6, GF + 0.4, z - 2.9, z + 2.9, pale)
            bx(b, s * x, s * (x + 2.2), GF - 1.8, GF - 0.6, z - 2.0, z + 2.0, dark)
            h = {"rook": 7.4, "knight": 7.8, "bishop": 8.6, "queen": 9.0, "king": 9.4}[kind]
            stamp(b, chessman(kind, h, 3.4 if kind == "rook" else 3.2, men), s * (x + 1.75), z, GF + 0.4, 1 if s > 0 else 3)
        # banners from a gilt rod, either side of the thrones' and the rose windows
        hung = (-18.0, 0.0, 18.0, 36.0, -36.0)
        for k, z in enumerate(hung):
            for side in (-1, 1):
                mid = z + side * 2.7
                if abs(mid) > 50.0:
                    continue
                cloth = "r" if (k + side) % 2 else ("w" if s > 0 else "b")
                b.box([s * (WING + 0.18), F1 + 5.3, mid], [2.7, 8.2, 0.14], SCARLET, collide=False, r=[0.0, s * math.pi / 2.0, 0.0],
                      decal="chess_tall_" + cloth)
                bx(b, s * (WING + 0.05), s * (WING + 0.45), F1 + 9.4, F1 + 9.7, mid - 1.6, mid + 1.6, GILT, material="metal")
        for k in range(52):
            z = -51.0 + k * 2.0 + (k * 37 % 7) * 0.12
            if any(abs(z - e) < 1.2 for e in (-36.0, -18.0, 0.0, 18.0, 36.0)):
                continue
            h = 0.7 + (k * 29 % 11) * 0.13
            b.add("icicle", [s * (WING + 0.2), F1 - 0.88 - h / 2.0, z], [0.34, h, 0.34], "#d8f2ff", r=[math.pi, 0.0, 0.0], collide=False,
                  alpha=0.9, material="glass")


def _pavilion(b: ArenaArea) -> None:
    """The gate under the great clock: cut down the middle, half the count's
    white and half his black, and toothed together like the squares of a
    board.  The same on the court's side as on the bridge's."""
    for z, out in ((COURT, -1), (SOUTH, 1)):
        def face(x0: float, x1: float, y0: float, y1: float, d: float, colour: str, **kw: Any) -> Dict[str, Any]:
            return bx(b, x0, x1, y0, y1, z, z + out * d, colour, **kw)
        # the seam, in teeth
        for k in range(9):
            y0 = ARCH_Y + 2.7 + k * 1.28
            left = k % 2 == 0
            face(0.0 if left else -1.5, 1.5 if left else 0.0, y0, y0 + 1.28, 0.16, IVORY if left else EBONY, collide=False)
        # the arch: blocks by turns, a keystone with the count's arms on it
        for s in (-1, 1):
            for k in range(6):
                x0, x1 = span(s, 1.6 + k * 1.0, 2.6 + k * 1.0)
                face(x0, x1, ARCH_Y, ARCH_Y + 2.2, 0.5, (IVORY, EBONY)[(k + (s > 0)) % 2])
            for k in range(6):
                y0 = GF + 0.9 + k * 1.66
                x0, x1 = span(s, ARCH_X, ARCH_X + (1.9 if k % 2 else 1.3))
                face(x0, x1, y0, y0 + 1.66, 0.5, (EBONY, IVORY)[(k + (s > 0)) % 2])
            face(*span(s, ARCH_X, ARCH_X + 2.2), GF - 0.6, GF + 0.9, 0.7, STONE)
            # the corners, and a banner between them and the arch
            x0, x1 = span(s, GATE_X - 2.0, GATE_X)
            face(x0, x1, GF if out < 0 else ICE, C1, 0.5, "#fffaf4" if s < 0 else EBONY_LIGHT)
            face(*span(s, GATE_X - 2.3, GATE_X + 0.1), F1 - 0.6, F1 + 0.2, 0.8, SILVER, material="metal")
            b.box([s * 10.5, (GF + F1 + 0.2) / 2.0, z + out * 0.14], [3.2, F1 - GF - 3.0, 0.16], SCARLET, collide=False,
                  r=[0.0, 0.0 if out > 0 else math.pi, 0.0], decal="chess_tall_r")
            face(*span(s, 8.5, 12.5), F1 - 1.4, F1 - 1.0, 0.5, GILT, material="metal")
            # a line of gilt, a row of gilt teeth under the roof
            face(*span(s, 1.6, GATE_X - 2.0), F1 - 0.12, F1 + 0.12, 0.34, GILT, material="metal")
            face(*span(s, 0.0, GATE_X + 0.3), C1, C1 + 0.5, 1.0, "#fffaf4" if s < 0 else EBONY_LIGHT)
            for k in range(8):
                x0, x1 = span(s, 0.5 + k * 1.84, 1.5 + k * 1.84)
                face(x0, x1, C1 - 0.7, C1, 0.7, GILT, material="metal")
        face(-1.6, 1.6, ARCH_Y - 0.5, ARCH_Y + 2.7, 0.85, "#d8d2dc")
        b.add("shield", [0.0, ARCH_Y + 1.15, z + out * 0.95], [2.3, 2.6, 0.2], GILT, collide=False, material="metal",
              r=[0.0, 0.0 if out > 0 else math.pi, 0.0])
        b.box([0.0, ARCH_Y + 1.3, z + out * 1.0], [1.5, 1.5, 0.14], SCARLET, collide=False, r=[0.0, 0.0 if out > 0 else math.pi, 0.0],
              decal="chess_crest_w")
    # its roof: a parapet in two colours with merlons, the year in the middle
    for s in (-1, 1):
        main = IVORY if s < 0 else EBONY
        for z0, z1 in ((COURT, COURT + 1.0), (SOUTH - 1.0, SOUTH)):
            bx(b, *span(s, 0.0, GATE_X), ROOF, ROOF + 1.5, z0, z1, main)
            for k in range(4):
                x0, x1 = span(s, 1.7 + k * 3.6, 3.9 + k * 3.6)
                bx(b, x0, x1, ROOF + 1.5, ROOF + 3.2, z0 - 0.1, z1 + 0.1, main)
                bx(b, x0 - 0.1, x1 + 0.1, ROOF + 3.2, ROOF + 3.5, z0 - 0.2, z1 + 0.2, SNOW)
        bx(b, *span(s, GATE_X - 1.0, GATE_X), ROOF, ROOF + 1.5, COURT + 1.0, SOUTH - 1.0, main)
        for k in range(4):
            bx(b, *span(s, GATE_X - 1.1, GATE_X + 0.1), ROOF + 1.5, ROOF + 3.2, 56.4 + k * 3.8, 58.6 + k * 3.8, main)
            bx(b, *span(s, GATE_X - 1.2, GATE_X + 0.2), ROOF + 3.2, ROOF + 3.5, 56.3 + k * 3.8, 58.7 + k * 3.8, SNOW)
    # between the two plungers, a little belfry with the bell that strikes it
    for sx in (-1, 1):
        for sz in (-1, 1):
            bx(b, sx * 1.5 - 0.25, sx * 1.5 + 0.25, ROOF, ROOF + 7.0, 63.0 + sz * 1.5 - 0.25, 63.0 + sz * 1.5 + 0.25, GILT, material="metal")
    bx(b, -2.1, 2.1, ROOF + 7.0, ROOF + 7.5, 60.9, 65.1, SCARLET)
    for k in range(4):
        bx(b, -1.8 + k * 0.42, 1.8 - k * 0.42, ROOF + 7.5 + k * 0.8, ROOF + 8.3 + k * 0.8, 61.2 + k * 0.42, 64.8 - k * 0.42, SCARLET if k % 2 else "#fffaf4")
    b.add("sph", [0.0, ROOF + 11.1, 63.0], [1.0, 1.0, 1.0], GILT, material="metal")
    b.add("bell", [0.0, ROOF + 5.3, 63.0], [2.3, 2.5, 2.3], GILT, material="metal")
    b.add("cyl", [0.0, ROOF + 6.75, 63.0], [0.5, 0.6, 0.5], GILT_DARK, material="metal")


def globe(b: ArenaArea, side: str, at: float, u: float, y: float, metal: str = GILT) -> None:
    """A round lamp on a bracket, on a wall's face (``side`` of whatever it lights)."""
    ox, oz = {"x-": (1.0, 0.0), "x+": (-1.0, 0.0), "z-": (0.0, 1.0), "z+": (0.0, -1.0)}[side]
    x, z = (at, u) if side[0] == "x" else (u, at)
    w, d = (0.9, 0.24) if ox else (0.24, 0.9)
    b.box([x + ox * 0.5, y, z + oz * 0.5], [w, 0.24, d], metal, material="metal", collide=False)
    b.sphere([x + ox * 0.95, y + 0.52, z + oz * 0.95], [0.96, 0.96, 0.96], WARM, material="neon", collide=False)


def _tower_inside(b: ArenaArea, sx: int, sz: int) -> None:
    """The stair's core is hung with banners on the landings, lamps all the way up."""
    white = sx < 0
    l0, l1, mid = N0 + LANE, N1 - LANE, (N0 + N1) / 2.0
    metal = GILT if white else SILVER
    near_x, near_z = ("x-", "x+")[sx > 0], ("z-", "z+")[sz > 0]
    far_x, far_z = ("x+", "x-")[sx > 0], ("z+", "z-")[sz > 0]
    levels = [UG, GF, F1, ROOF, TOP]
    for k, (y0, y1) in enumerate(zip(levels, levels[1:])):
        cloth = ("r", "b" if white else "w")[k % 2]
        for along in ("x", "z"):
            if along == "x":
                p, yaw = [sx * mid, y0 + 5.9, sz * (l0 - 0.1)], 0.0 if sz < 0 else math.pi
            else:
                p, yaw = [sx * (l0 - 0.1), y0 + 5.9, sz * mid], -sx * math.pi / 2.0
            b.box(p, [2.6, 7.8, 0.14], SCARLET, collide=False, r=[0.0, yaw, 0.0], decal="chess_tall_" + cloth)
            for d in (-3.7, 3.7):
                if along == "x":
                    globe(b, near_z, sz * l0, sx * (mid + d), y0 + 6.6, metal)
                else:
                    globe(b, near_x, sx * l0, sz * (mid + d), y0 + 6.6, metal)
        ym = (y0 + y1) / 2.0
        globe(b, far_z, sz * l1, sx * mid, (y0 + ym) / 2.0 + 6.4, metal)
        globe(b, far_x, sx * l1, sz * mid, (ym + y1) / 2.0 + 6.4, metal)


def tub(b: ArenaArea, x: float, z: float, y: float, pot: str, tall: float = 4.4) -> None:
    """A clipped yew in a square tub, snow on its head."""
    b.box([x, y + 0.9, z], [2.0, 1.8, 2.0], pot)
    b.box([x, y + 1.7, z], [2.3, 0.3, 2.3], mix(pot, "#ffffff", 0.4))
    b.box([x, y + 1.8 + tall * 0.3, z], [1.9, tall * 0.6, 1.9], YEW)
    b.box([x, y + 1.8 + tall * 0.78, z], [1.2, tall * 0.36, 1.2], YEW_DARK)
    b.box([x, y + 1.8 + tall * 0.99, z], [1.3, 0.26, 1.3], SNOW)


def telescope(b: ArenaArea, x: float, z: float, y: float, yaw: float = 0.0) -> None:
    """A brass telescope on three legs, looking up along ``yaw``."""
    for k in range(3):
        a = k * math.tau / 3.0 + yaw
        b.box([x + math.sin(a) * 0.62, y + 1.7, z + math.cos(a) * 0.62], [0.22, 3.6, 0.22], WALNUT, r=[-0.34, a, 0.0], collide=False)
    b.cyl([x, y + 1.7, z], [0.5, 3.4, 0.5], WALNUT_DARK)
    for d, w, t in ((-1.5, 0.5, 1.4), (-0.2, 0.7, 1.6), (1.5, 0.95, 2.2)):
        b.box([x + math.sin(yaw) * d * 0.88, y + 3.9 + d * 0.48, z + math.cos(yaw) * d * 0.88], [w, w, t], GILT, r=[-0.5, yaw, 0.0], material="metal",
              collide=False)


def _roofs(b: ArenaArea) -> None:
    """The walks on the leads: yews in tubs between the great pieces, the
    north roof's astronomer, a snowman who is a king, and on each rook
    something of its own."""
    for s in (-1, 1):
        pot = IVORY_SHADE if s < 0 else "#5a5468"
        for z in (-36.0, -18.0, 0.0, 18.0, 36.0):
            tub(b, s * 63.2, z, ROOF, pot)
        # a squared path down the middle of the walk
        for k in range(18):
            z = -51.0 + k * 6.0
            printed(b, [s * 58.3, ROOF + 0.03, z], [4.4, 0.06, 4.4], "#f6f8ff" if s < 0 else "#8a92ac", "chess_check", collide=False)
    for k in range(17):
        printed(b, [-48.0 + k * 6.0, ROOF + 0.03, -60.4], [4.4, 0.06, 4.4], mix("#f6f8ff", "#8a92ac", k / 16.0), "chess_check", collide=False)
    # the knight that is a weathervane stands on a drum
    b.cyl([0.0, ROOF + 0.6, -65.0], [4.4, 1.2, 4.4], STONE)
    b.cyl([0.0, ROOF + 1.6, -65.0], [2.8, 0.9, 2.8], STONE_DARK)
    # skylights over the ballroom and the study, lit from below
    for x in (-36.0, 36.0):
        for dx in (-7.4, 7.4):
            bx(b, x + dx - 4.0, x + dx + 4.0, ROOF, ROOF + 1.0, -69.0 + 1.6, -64.0, "#6a7690")
            bx(b, x + dx - 3.6, x + dx + 3.6, ROOF + 1.0, ROOF + 1.5, -67.0, -64.4, "#ffe2a0", material="neon")
            bx(b, x + dx - 3.7, x + dx + 3.7, ROOF + 1.5, ROOF + 2.3, -67.1, -64.3, "#cfeaf6", material="glass", alpha=0.45)
    telescope(b, -22.0, -63.2, ROOF, 2.5)
    b.box([-25.6, ROOF + 1.4, -64.0], [2.6, 2.8, 1.8], WALNUT)
    printed(b, [-25.6, ROOF + 2.84, -64.0], [2.2, 0.08, 1.5], "#f6efdc", "chess_problem", collide=False)
    # a king of snow: three great blocks, a crown of ice, a scarlet scarf
    sx_, sz_ = 22.0, -63.4
    for y, w, t in ((0.0, 3.6, 2.4), (2.4, 2.8, 2.0), (4.4, 2.0, 1.7)):
        b.box([sx_, ROOF + y + t / 2.0, sz_], [w, t, w * 0.92], "#ffffff")
    b.box([sx_, ROOF + 4.3, sz_], [2.9, 0.5, 2.7], SCARLET)
    b.box([sx_ + 0.9, ROOF + 3.4, sz_ + 1.4], [0.6, 1.8, 0.2], SCARLET, collide=False)
    b.box([sx_, ROOF + 5.3, sz_ + 1.2], [0.3, 0.3, 0.9], "#f08a3a", collide=False)
    for d in (-0.42, 0.42):
        b.box([sx_ + d, ROOF + 5.6, sz_ + 0.94], [0.22, 0.22, 0.1], JET, collide=False)
    for k in range(4):
        b.box([sx_ + (k - 1.5) * 0.5, ROOF + 6.4, sz_], [0.3, 0.7 + 0.3 * (k % 2), 0.3], "#bfe6ff", collide=False)
    b.box([sx_, ROOF + 6.1, sz_], [2.0, 0.3, 1.8], "#bfe6ff")
    # ---- the four rooks, each with something of its own in the corner by the walks
    for sx in (-1, 1):
        for sz in (-1, 1):
            bx(b, sx * 65.4, sx * 68.6, TOP, TOP + 1.4, sz * 65.4, sz * 68.6, STONE if sx < 0 else STONE_DARK)
            pawn_lamp(b, sx * 54.9, sz * 78.6, TOP, 5.6, WHITE_MEN if sx < 0 else BLACK_MEN)
            pawn_lamp(b, sx * 78.6, sz * 54.9, TOP, 5.6, WHITE_MEN if sx < 0 else BLACK_MEN)
    telescope(b, -55.6, -55.8, TOP, 2.2)
    # the doves' tower: a round house on a post
    b.cyl([-55.8, TOP + 1.6, 55.8], [1.2, 3.2, 1.2], "#c8b090")
    b.cyl([-55.8, TOP + 5.0, 55.8], [4.2, 3.6, 4.2], "#fffaf2")
    b.cone([-55.8, TOP + 8.1, 55.8], [5.2, 2.6, 5.2], SCARLET)
    b.cyl([-55.8, TOP + 3.3, 55.8], [5.0, 0.3, 5.0], "#c8b090")
    for k in range(8):
        a = k * math.tau / 8.0
        b.box([-55.8 + math.sin(a) * 2.06, TOP + 5.3, 55.8 + math.cos(a) * 2.06], [0.8, 1.0, 0.14], JET, r=[0.0, a, 0.0], collide=False)
    # a brazier, and a game for whoever is on watch
    b.cyl([56.0, TOP + 1.2, -56.0], [1.0, 2.4, 1.0], "#3a3a48", material="metal")
    b.cyl([56.0, TOP + 2.7, -56.0], [2.8, 0.7, 2.8], "#4a4a5a", material="metal")
    b.cyl([56.0, TOP + 3.1, -56.0], [2.3, 0.2, 2.3], FLAME, material="neon")
    round_table(b, 56.4, 56.4, TOP, 3.0, WALNUT, WALNUT_DARK)
    little_set(b, 56.4, 56.4, TOP + 3.0, 2.0, 5)
    for dx, dz in ((-2.9, 0.0), (0.0, -2.9)):
        b.box([56.4 + dx, TOP + 0.9, 56.4 + dz], [1.5, 1.8, 1.5], "#5a5468")


ROOF_MEN = [("knight", -45.0, 25.0, 14.6), ("bishop", -27.0, 28.0, 14.0), ("queen", -9.0, 32.0, 14.8),
            ("king", 9.0, 36.0, 15.2), ("bishop", 27.0, 28.0, 14.0), ("knight", 45.0, 25.0, 14.6)]


def _back_rank(b: ArenaArea) -> None:
    """The great pieces on the wings' roofs, each on its plinth over its own
    bay, white's looking at black's across the court; and the pawns: eight
    chimneys along the north range, white to black."""
    for s in (-1, 1):
        men = WHITE_MEN if s < 0 else BLACK_MEN
        for kind, z, h, w in ROOF_MEN:
            x = s * 69.4
            half = 7.7
            bx(b, x - half, x + half, ROOF, ROOF + 1.5, z - half, z + half, men[1])
            bx(b, x - half + 0.5, x + half - 0.5, ROOF + 1.5, ROOF + 2.4, z - half + 0.5, z + half - 0.5, men[0])
            stamp(b, chessman(kind, h, w, men, fine=2), x, z, ROOF + 2.4, 1 if s < 0 else 3)
    for rank in range(1, 9):
        x = rank_x(rank)
        c = grey_at(x)
        men = (c, mix(c, "#20202a", 0.3), SILVER)
        bx(b, x - 2.6, x + 2.6, ROOF, ROOF + 3.4, -73.6, -68.4, mix(c, "#6a4a3a", 0.35), decal="bricks", dw=1)
        bx(b, x - 2.9, x + 2.9, ROOF + 3.4, ROOF + 4.0, -73.9, -68.1, SNOW)
        stamp(b, chessman("pawn", 8.6, 5.0, men), x, -71.0, ROOF + 4.0, 0)


# ================================================================ the rooms
WHITE_IN, BLACK_IN = (-IN1, -IN0), (IN0, IN1)
WHITE_UP, BLACK_UP = (-IN1, -CORR - H), (CORR + H, IN1)
ORANGERY = (-COURT, -GATE_X - H, IN0, SOUTH - T)
PAWNS = (GATE_X + H, COURT, IN0, SOUTH - T)
CLOCK = (-GATE_X + T, GATE_X - T, IN0, SOUTH - T)
BALLROOM = (-COURT, -STAIR_X - H, -IN1, -IN0)
STUDY = (STAIR_X + H, COURT, -IN1, -IN0)
AUTOMATON = (-COURT, -STAIR_X - H, -IN1, -GALLERY - H)
BLUNDERS = (STAIR_X + H, COURT, -IN1, -GALLERY - H)

# (inner rectangle, floor, ceiling, walls, dado, floor colour, its decal, ceiling
# colour, floor left open, ceiling left open, sides painted)
ALL = ("x-", "x+", "z-", "z+")


def _room_list() -> List[Tuple[Any, ...]]:
    w, k = WHITE_IN, BLACK_IN
    wu, ku = WHITE_UP, BLACK_UP
    pale, inky = "#fffaf0", "#5e5876"
    snowy, coal = "#fff1da", "#6a6484"                     # marble, white and black (a floor takes the sky's blue)
    white_roof, black_roof = "#ffffff", "#8a839e"
    open_w = [VOID_W[0][:2] + (VOID_W[0][2], LOFT_Z)]
    return [
        # ---- the white wing
        ((*w, -COURT, -36.0 - H), GF, C0, "#e4eeff", "#9dbbe2", snowy, "chess_floor_w", white_roof, [], [], ALL),
        ((*w, -36.0 + H, -18.0 - H), GF, C0, "#fffaec", "#ecd9ab", snowy, "chess_floor_w", white_roof, [], open_w, ALL),
        ((*w, -18.0 + H, -H), GF, C0, "#d6eaff", "#ffffff", snowy, "chess_floor_w", white_roof, [], [], ALL),
        ((*w, H, 18.0 - H), GF, C0, "#fff8e4", "#f0d9a0", snowy, "chess_floor_w", white_roof, [], [VOID_W[1]], ALL),
        ((*w, 18.0 + H, COURT), GF, C0, "#fff2d6", "#c89858", "#d8a868", "chess_parquet", white_roof, [], [], ALL),
        ((-CORR + H, -IN0, -COURT, COURT), F1, C1, pale, "#b9cfee", snowy, "chess_floor_w", white_roof, [], [], ALL),
        ((*wu, -COURT, -36.0 - H), F1, C1, "#fff6ec", "#d4e0f4", "#d8a868", "chess_parquet", white_roof, [], [], ALL),
        ((*wu, -18.0 + H, -H), F1, C1, "#dcf6fa", "#7cc4d4", snowy, "chess_floor_w", white_roof, [], [], ALL),
        ((*wu, 18.0 + H, 36.0 - H), F1, C1, "#fff0be", "#7fbcf0", "#e4b678", "chess_parquet", white_roof, [], [], ALL),
        ((*wu, 36.0 + H, COURT), F1, C1, "#f6e8fa", "#c6a8dc", "#d8a868", "chess_parquet", white_roof, [], [], ALL),
        # ---- the black wing
        ((*k, -COURT, -36.0 - H), GF, C0, "#9a6a4a", "#5a3626", "#9a6440", "chess_parquet", "#b89a80", [], [], ALL),
        ((*k, -36.0 + H, -H), GF, C0, "#5f5a86", "#3f3a5c", "#8e5c3c", "chess_parquet", black_roof, [LIB[:2] + (LIB[3], LIB[2])],
         [VOID_E[0], VOID_E[1]], ALL),
        ((*k, H, 18.0 - H), GF, C0, inky, "#8d7fc0", coal, "chess_floor_b", black_roof, [], [VOID_E[2]], ALL),
        ((*k, 18.0 + H, 36.0 - H), GF, C0, "#4f7f86", "#315860", coal, "chess_floor_b", "#86a4a8", [], [], ALL),
        ((*k, 36.0 + H, COURT), GF, C0, "#8a7f9e", "#5a5070", "#8a849c", "chess_floor_b", black_roof, [], [], ALL),
        ((IN0, CORR - H, -COURT, COURT), F1, C1, "#6c6488", "#453f5e", coal, "chess_floor_b", black_roof, [], [], ALL),
        ((*ku, -COURT, -36.0 - H), F1, C1, "#b08a60", "#7a5836", "#a87a4c", "planks", "#c8b090", [], [], ALL),
        ((*ku, 18.0 + H, 36.0 - H), F1, C1, "#6a568a", "#b08a44", "#8e5c3c", "chess_parquet", black_roof, [], [], ALL),
        ((*ku, 36.0 + H, COURT), F1, C1, "#7a4a98", "#4a2c62", "#8e5c3c", "chess_parquet", black_roof, [], [], ALL),
        # ---- the ranges
        (ORANGERY, GF, C0, "#f0fae6", "#8cc88c", "#e8d4b0", "chess_terra", "", [], [], ALL),
        (PAWNS, GF, C0, "#a8a0b0", "#6c6680", "#a09aa4", "chess_floor_g", "#c8c4d0", [], [], ALL),
        ((-GATE_X + H, -ARCH_X - H, IN0, SOUTH - T), GF, C0, "#dcd6cc", "#a49c98", "#c0b8b0", "chess_floor_g", "#e8e4e0", [], [], ALL),
        ((ARCH_X + H, GATE_X - H, IN0, SOUTH - T), GF, C0, "#928ca0", "#625c74", "#a09aa4", "chess_floor_g", "#aca6b8", [], [], ALL),
        (CLOCK, F1, C1, "#c4b49a", "#8a7658", "#a87a4c", "planks", "#e4dccc", [], [], ("x-", "x+")),
        (AUTOMATON, GF, C0, "#f0dfba", "#a8683a", "#c8905a", "chess_parquet", "#fff4e0", [], [], ALL),
        (BLUNDERS, GF, C0, "#6f8098", "#475468", "#9a6440", "chess_parquet", "#a8b2c4", [], [], ALL),
        (BALLROOM, F1, C1, "#fdeac4", "#e4bc58", "#d8a868", "chess_parquet", "#fffaee", [], [], ALL),
        (STUDY, F1, C1, "#5f8070", "#6a452c", "#a06a42", "chess_parquet", "#cccab8", [], [], ALL),
    ]


def _dress(b: ArenaArea, whole: Walls, inner: Sequence[float], y0: float, y1: float, dado: str, sides: Sequence[str],
           tall: float = 3.0, cornice: bool = True) -> None:
    """A room's panelling: a dado with a rail on it round the foot of the
    walls (broken at the doors and the low windows), a cornice at the top."""
    holes = whole.holes_for(tuple(inner), y0, y1)
    x0, x1, z0, z1 = inner
    lift = mix(dado, "#ffffff", 0.35)
    for side in sides:
        axis = "z" if side[0] == "x" else "x"
        face = {"x-": x0, "x+": x1, "z-": z0, "z+": z1}[side]
        out = 1.0 if side[1] == "-" else -1.0
        lo, hi = (z0, z1) if axis == "z" else (x0 + 0.14, x1 - 0.14)
        gaps = sorted((h[0], h[1]) for h in holes[side] if h[2] < y0 + tall + 0.3 and h[3] > y0 + 0.2)
        cursor = lo
        for g0, g1 in gaps + [(hi, hi)]:
            if g0 - cursor > 0.4:
                for ya, yb, d1, colour in ((y0, y0 + tall, 0.12, dado), (y0 + tall, y0 + tall + 0.22, 0.13, lift)):
                    a, c = face + out * 0.05, face + out * d1
                    if axis == "z":
                        bx(b, a, c, ya, yb, cursor, g0, colour, collide=False)
                    else:
                        bx(b, cursor, g0, ya, yb, a, c, colour, collide=False)
            cursor = max(cursor, g1)
        if cornice:
            a, c = face + out * 0.05, face + out * 0.5
            lo2, hi2 = (z0, z1) if axis == "z" else (x0 + 0.5, x1 - 0.5)
            if axis == "z":
                bx(b, a, c, y1 - 0.7, y1 - 0.06, lo2, hi2, lift, collide=False)
            else:
                bx(b, lo2, hi2, y1 - 0.7, y1 - 0.06, a, c, lift, collide=False)


def _rooms(b: ArenaArea, whole: Walls) -> None:
    for inner, y0, y1, walls, dado, floor, decal, ceil, skip, cskip, sides in _room_list():
        paint_room(b, whole, inner, y0, y1, walls, sides=sides, floor=floor, decal=decal, ceil=ceil,
                   floor_skip=skip, ceil_skip=cskip)
        _dress(b, whole, inner, y0, y1, dado, sides, cornice=not cskip)
    # ---- the upper halves of the two-storey rooms
    for (x0, x1, z0, z1), colour, dado in ((VOID_W[0], "#fffaec", "#ecd9ab"), (VOID_W[1], "#fff8e4", "#f0d9a0"),
                                           (VOID_E[2], "#5e5876", "#8d7fc0")):
        s = -1 if x0 < 0 else 1
        outer = "x-" if s < 0 else "x+"
        z1_ = LOFT_Z if (s < 0 and z0 < -30.0) else z1
        paint_room(b, whole, (x0, x1, z0, z1), F1, C1, colour, sides=(outer, "z-", "z+"),
                   ceil="#ffffff" if s < 0 else "#8a839e")
        _dress(b, whole, (x0, x1, z0, z1), F1, C1, dado, (outer, "z-", "z+"), tall=0.6)
        for side, lo, hi in ((outer, z0, z1_), ("z-", x0 + 0.05, x1), ("z+", x0 + 0.05, x1)):
            if side == "z+" and z1_ != z1:
                continue
            # the edge of the storey: a gilt line round the wall
            if side[0] == "x":
                f = x0 if s < 0 else x1
                d = 1.0 if s < 0 else -1.0
                bx(b, f + d * 0.05, f + d * 0.14, C0 - 0.05, F1 + 0.35, lo, hi, GILT if s < 0 else SILVER, collide=False,
                   material="metal")
            else:
                f = z0 if side == "z-" else z1
                d = 1.0 if side == "z-" else -1.0
                bx(b, x0 + 0.14 if s < 0 else x0, x1 if s < 0 else x1 - 0.14, C0 - 0.05, F1 + 0.35, f + d * 0.05, f + d * 0.14,
                   GILT if s < 0 else SILVER, collide=False, material="metal")
    # the loft's floor, and the library's gallery (its walls are its shelves)
    covering(b, (*WHITE_UP, LOFT_Z, -18.0 - H), F1, "#d8ac74")
    lib = (CORR + H, IN1, -36.0 + H, -H)
    paint_room(b, whole, lib, F1, C1, "#5f5a86", sides=("x+", "z-", "z+"), floor="#8e5c3c", decal="chess_parquet",
               ceil="#8a839e", floor_skip=[VOID_E[0], VOID_E[1]])
    _dress(b, whole, lib, F1, C1, "#3f3a5c", ("x+", "z-", "z+"), tall=0.6)
    # ---- the Grey Gallery: walls and floor go from white to black in nine
    step = 2 * COURT / 9.0
    for k in range(9):
        x0, x1 = -COURT + step * k, -COURT + step * (k + 1)
        for a, c in ((x0, min(x1, -STAIR_X - H)), (max(x0, -STAIR_X + H), min(x1, STAIR_X - H)), (max(x0, STAIR_X + H), x1)):
            if c - a < 0.4:
                continue
            centre = -STAIR_X < (a + c) / 2.0 < STAIR_X
            lift = mix(GREYS[k], "#ffffff", 0.28)
            floor = mix(GREYS[k], "#8a93a8", 0.18)
            for z0, z1 in ((-GALLERY + H, -IN0),) if not centre else ((-IN1, LAND_Z), (FOOT_Z, -IN0)):
                y = MIDWAY if centre and z1 < -65.0 else GF
                tiled(b, (a, c, z0, z1), y, floor, "chess_check", 6.0)
            sides = []
            if not centre:
                sides = ["z-", "z+"]
                if a <= -COURT + 1e-6:
                    sides.append("x-")
                if c >= COURT - 1e-6:
                    sides.append("x+")
                for s_, face in ((-1, -STAIR_X - H), (1, STAIR_X + H)):
                    if abs((c if s_ < 0 else a) - face) < 1e-6:
                        sides.append("x+" if s_ < 0 else "x-")
                inner = (a, c, -GALLERY + H, -IN0)
                paint_room(b, whole, inner, GF, C0, lift, sides=sides, ceil=mix(lift, "#ffffff", 0.4))
                _dress(b, whole, inner, GF, C0, mix(GREYS[k], "#50506a", 0.25), sides)
    # the stair hall: grey, two storeys, white to the west and black to the east
    hall = (-STAIR_X + H, STAIR_X - H, -IN1, -IN0)
    for side, colour in (("x-", GREYS[2]), ("x+", GREYS[6])):
        paint_room(b, whole, hall, GF, C1, mix(colour, "#ffffff", 0.15), sides=(side,))
    paint_room(b, whole, (hall[0] + 0.05, hall[1] - 0.05, hall[2], hall[3]), GF, C1, mix(GREYS[4], "#ffffff", 0.22), sides=("z-", "z+"),
               ceil="#f2f2f6")
    tiled(b, (hall[0], hall[1], FOOT_Z, -IN0), F1, GREYS[4], "chess_check", 6.0)
    ceiling(b, (hall[0] + 0.05, hall[1] - 0.05, FOOT_Z, -IN0 - 0.05), C0, "#e8e8ee")
    # the gate's passage
    paint_room(b, whole, (-ARCH_X + H, ARCH_X - H, COURT, SOUTH), GF, C0, "#a8a4a6", sides=("x-", "x+"), floor="#8f8d96",
               decal="chess_cobble", ceil="#c8c6cc")


# ============================================================ small things
def little_set(b: ArenaArea, x: float, z: float, y: float, size: float = 2.0, seed: int = 0, red: bool = False) -> None:
    """A chess set on a table: the board, and a handful of men on it."""
    bx(b, x - size / 2.0, x + size / 2.0, y, y + 0.14, z - size / 2.0, z + size / 2.0, "#e8dcc0", decal="chess_board", dw=1,
       collide=False)
    rng = random.Random(seed * 7 + 3)
    cell = size / 8.0
    for k in range(9):
        i, j = rng.randrange(8), rng.randrange(8)
        h = 0.3 + 0.12 * (k % 4)
        c = "#fff6e2" if k % 2 else "#2a2632"
        if red and k == 4:
            c = SCARLET
        b.cyl([x + (i - 3.5) * cell, y + 0.14 + h / 2.0, z + (j - 3.5) * cell], [cell * 0.62, h, cell * 0.62], c, collide=False)


def round_table(b: ArenaArea, x: float, z: float, y: float, w: float, top: str, leg: str, h: float = 3.0) -> None:
    b.cyl([x, y + h - 0.12, z], [w, 0.24, w], top)
    b.cyl([x, y + (h - 0.24) / 2.0, z], [w * 0.16, h - 0.24, w * 0.16], leg)
    b.cyl([x, y + 0.12, z], [w * 0.5, 0.24, w * 0.5], leg)


def chair(b: ArenaArea, x: float, z: float, y: float, quarter: int, wood: str, seat: str) -> None:
    """A straight-backed chair facing ``quarter``."""
    stamp(b, [B(0.0, 0.0, 0.0, 1.5, 1.5, 1.5, wood), B(0.0, 1.5, 0.05, 1.6, 0.3, 1.6, seat),
              B(0.0, 1.8, -0.7, 1.5, 2.6, 0.24, wood), B(0.0, 4.4, -0.7, 0.5, 0.4, 0.26, wood)], x, z, y, quarter)


def sconce(b: ArenaArea, side: str, at: float, u: float, y: float, metal: str = GILT) -> Tuple[float, float, float]:
    """A candle bracket on a wall face; gives back the wick."""
    out = {"x-": (1.0, 0.0), "x+": (-1.0, 0.0), "z-": (0.0, 1.0), "z+": (0.0, -1.0)}[side]
    x, z = (at, u) if side[0] == "x" else (u, at)
    ox, oz = out
    bx(b, x + ox * 0.06 - (0.3 if not ox else 0), x + ox * 0.26 + (0.3 if not ox else 0), y - 0.6, y + 0.6,
       z + oz * 0.06 - (0.3 if not oz else 0), z + oz * 0.26 + (0.3 if not oz else 0), metal, material="metal", collide=False)
    cx, cz = x + ox * 0.75, z + oz * 0.75
    bx(b, min(x + ox * 0.2, cx) - (0.1 if not ox else 0), max(x + ox * 0.2, cx) + (0.1 if not ox else 0), y - 0.3, y - 0.12,
       min(z + oz * 0.2, cz) - (0.1 if not oz else 0), max(z + oz * 0.2, cz) + (0.1 if not oz else 0), metal, material="metal",
       collide=False)
    b.cyl([cx, y - 0.02, cz], [0.6, 0.2, 0.6], metal, material="metal", collide=False)
    b.cyl([cx, y + 0.38, cz], [0.24, 0.6, 0.24], "#fff6e2", collide=False)
    return cx, y + 0.68, cz


def curtain(b: ArenaArea, axis: str, at: float, out: int, mid: float, w: float, y0: float, y1: float, colour: str) -> None:
    """A pair of curtains either side of a window, on a pole."""
    for s in (-1, 1):
        for k in range(2):
            u = mid + s * (w / 2.0 + 0.2 + k * 0.62)
            d = at + out * (0.32 if k % 2 else 0.24)
            if axis == "z":
                bx(b, d - 0.1, d + 0.1, y0, y1, u - 0.32, u + 0.32, colour if k else mix(colour, "#000000", 0.12), collide=False)
            else:
                bx(b, u - 0.32, u + 0.32, y0, y1, d - 0.1, d + 0.1, colour if k else mix(colour, "#000000", 0.12), collide=False)
    if axis == "z":
        bx(b, at + out * 0.2, at + out * 0.36, y1, y1 + 0.3, mid - w / 2.0 - 1.6, mid + w / 2.0 + 1.6, GILT, collide=False,
           material="metal")
    else:
        bx(b, mid - w / 2.0 - 1.6, mid + w / 2.0 + 1.6, y1, y1 + 0.3, at + out * 0.2, at + out * 0.36, GILT, collide=False,
           material="metal")


def great_chandelier(b: ArenaArea, x: float, z: float, ceil: float, drop: float, r: float, metal: str) -> List[Tuple[float, float, float]]:
    """A crown of light on a chain: two rings of candles (their wicks given back)."""
    y = ceil - drop
    b.cyl([x, (ceil + y) / 2.0, z], [0.24, drop, 0.24], metal, material="metal", collide=False)
    out = []
    for rr, yy, n in ((r, y, 12), (r * 0.55, y + 1.5, 8)):
        b.add("torus", [x, yy, z], [rr * 2.5, 2.2, rr * 2.5], metal, material="metal", collide=False)
        bx(b, x - rr, x + rr, yy - 0.1, yy + 0.06, z - 0.09, z + 0.09, metal, material="metal", collide=False)
        bx(b, x - 0.09, x + 0.09, yy + 0.12, yy + 0.28, z - rr, z + rr, metal, material="metal", collide=False)
        for i in range(n):
            a = (i + 0.5) * math.tau / n
            px, pz = x + math.cos(a) * rr, z + math.sin(a) * rr
            b.cyl([px, yy + 0.5, pz], [0.26, 0.8, 0.26], "#fff6e2", collide=False)
            out.append((px, yy + 0.92, pz))
    b.sphere([x, y - 0.5, z], [1.0, 1.0, 1.0], metal, material="metal", collide=False)
    return out


def portrait(b: ArenaArea, side: str, at: float, u: float, y: float, k: int, w: float = 3.4, h: float = 4.6, frame: str = GILT) -> None:
    """One of the counts, in profile (``k`` even looks one way, odd the other)."""
    wall_pic(b, side, at, u, y, w, h, "chess_count%d" % (k % 4), frame=frame)


def _stained(b: ArenaArea, whole: Walls) -> None:
    """The big round-headed openings: stained glass that glows, or a dial of
    the great clock over the gate."""
    for each in whole.walls:
        at, t, out = each["at"], each["t"], each["out"]
        for a, c, y0, y1, kind in each["holes"]:
            if kind != "round":
                continue
            mid, w, h = (a + c) / 2.0, c - a, y1 - y0
            stone = mix(each["colour"], "#ffffff", 0.35)

            def piece(u0: float, u1: float, v0: float, v1: float, d0: float, d1: float, col: str, **kw: Any) -> None:
                if each["axis"] == "z":
                    bx(b, at + d0, at + d1, v0, v1, u0, u1, col, **kw)
                else:
                    bx(b, u0, u1, v0, v1, at + d0, at + d1, col, **kw)
            d = t / 2.0 + 0.3
            piece(a - 0.7, c + 0.7, y1 - 0.05, y1 + 0.7, -d, d, stone)
            piece(a - 0.7, c + 0.7, y0 - 0.7, y0 + 0.05, -d, d, stone)
            piece(a - 0.7, a + 0.05, y0 + 0.05, y1 - 0.05, -d, d, stone)
            piece(c - 0.05, c + 0.7, y0 + 0.05, y1 - 0.05, -d, d, stone)
            if abs(at) < 75.0 and each["axis"] == "x" and at > 0:
                # the clock: a chequered plate, a gilt rim, the dial, a stud to each hour
                y, face = (y0 + y1) / 2.0, at + out * 0.12
                turn = [0.0, 0.0 if out > 0 else math.pi, 0.0]
                b.box([mid, y, at], [w, h, 0.24], "#8d8494", decal="chess_check")["dw"] = 1
                b.add("disc", [mid, y, face + out * 0.1], [w + 1.3, h + 1.3, 0.5], GILT, collide=False, r=turn, material="metal")
                b.add("disc", [mid, y, face + out * 0.24], [w - 0.5, h - 0.5, 0.4], "#ffffff", collide=False, r=turn,
                      decal="chess_dial_w" if mid < 0 else "chess_dial_b")
                for hour in range(12):
                    u = hour * math.pi / 6.0
                    b.box([mid + math.sin(u) * (w / 2.0 + 0.2), y + math.cos(u) * (h / 2.0 + 0.2), face + out * 0.3], [0.55, 0.55, 0.5],
                          SCARLET if hour % 3 == 0 else "#fff0c0", collide=False, r=[0.0, 0.0, u])
                continue
            if each["axis"] == "x":
                decal = "chess_window"
            else:
                decal = "chess_rose" if mid < 0 else ("chess_rose_w" if at < 0 else "chess_rose_b")
            piece(a, c, y0, y1, -0.12, 0.12, "#ffffff", material="neon", alpha=0.93, decal=decal, dw=1)
            # its tracery
            for k in (1, 2):
                u = a + w * k / 3.0
                piece(u - 0.14, u + 0.14, y0, y1, -0.3, 0.3, stone, collide=False)
                v = y0 + h * k / 3.0
                piece(a, c, v - 0.14, v + 0.14, -0.28, 0.28, stone, collide=False)


# ================================================================ furniture
Wick = Tuple[float, float, float]


def _barded_horse(cloth: str, metal: str, plume: str) -> List[Part]:
    """A knight on an armoured horse, lance down, facing +z: blocks."""
    dark = "#5a4636"
    parts = [B(sx * 0.8, 0.0, sz * 2.1, 0.8, 3.0, 0.9, dark) for sx in (-1, 1) for sz in (-1, 1)]
    parts += [B(0.0, 1.2, -0.1, 2.9, 3.4, 6.4, cloth, dec="chess_check", wrap=True),
              B(0.0, 4.6, 0.1, 2.5, 0.8, 5.6, cloth),
              B(0.0, 4.4, 3.0, 1.5, 2.2, 1.5, metal, m="metal"), B(0.0, 5.8, 3.6, 1.4, 2.0, 1.6, metal, m="metal"),
              B(0.0, 6.4, 4.9, 1.1, 1.1, 1.6, metal, m="metal"), B(0.0, 7.6, 4.0, 0.3, 0.9, 0.3, GILT, m="metal"),
              B(-0.4, 7.8, 3.3, 0.3, 0.6, 0.3, dark), B(0.4, 7.8, 3.3, 0.3, 0.6, 0.3, dark),
              B(0.0, 3.4, -3.6, 0.6, 2.4, 0.6, dark),
              # the rider
              B(-1.4, 3.6, 0.4, 0.7, 2.6, 1.1, metal, m="metal"), B(1.4, 3.6, 0.4, 0.7, 2.6, 1.1, metal, m="metal"),
              B(0.0, 5.4, -0.2, 2.1, 2.7, 1.4, metal, m="metal"), B(0.0, 5.6, 0.52, 1.5, 2.0, 0.08, cloth, dec="chess_check"),
              B(0.0, 8.1, -0.1, 1.4, 1.5, 1.4, metal, m="metal"), B(0.0, 8.7, 0.62, 1.1, 0.16, 0.08, JET),
              B(0.0, 9.6, -0.4, 0.4, 1.3, 0.9, plume),
              B(-1.4, 6.2, 0.3, 0.7, 1.5, 1.6, metal, m="metal"), B(1.4, 6.2, 0.2, 0.7, 1.7, 0.9, metal, m="metal"),
              B(1.95, 5.2, 0.3, 0.2, 2.4, 1.9, cloth, dec="chess_check", wrap=True)]
    # the lance, in bands
    for k in range(6):
        parts.append(B(-1.4, 6.5, 1.8 + k * 1.7, 0.34, 0.34, 1.7, "#ffffff" if k % 2 else mix(cloth, "#20202a", 0.5)))
    parts.append(B(-1.4, 6.3, 1.0, 0.9, 0.9, 0.24, metal, m="metal"))
    return parts


def _throne(men: Sequence[str], cloth: str) -> List[Part]:
    """A king's throne, facing +z: the back is a rook with the king's cross on it."""
    main, shade, trim = men
    parts = [B(0.0, 0.0, 0.0, 4.2, 1.6, 3.6, shade), B(0.0, 1.6, 0.15, 3.0, 0.4, 3.0, cloth),
             B(-1.8, 1.6, 0.1, 0.7, 1.7, 3.4, main), B(1.8, 1.6, 0.1, 0.7, 1.7, 3.4, main),
             B(-1.8, 3.3, 0.1, 0.8, 0.25, 3.6, trim, m="metal"), B(1.8, 3.3, 0.1, 0.8, 0.25, 3.6, trim, m="metal"),
             B(0.0, 1.6, -1.6, 4.6, 7.4, 0.8, main), B(0.0, 2.4, -1.16, 3.2, 5.0, 0.1, cloth),
             B(0.0, 9.0, -1.6, 5.2, 0.9, 1.0, shade)]
    for k in range(-1, 2):
        parts.append(B(k * 1.9, 9.9, -1.6, 1.1, 1.1, 1.0, main))
    parts += [B(0.0, 11.0, -1.6, 0.4, 2.2, 0.4, trim, m="metal"), B(0.0, 11.9, -1.6, 1.4, 0.4, 0.38, trim, m="metal")]
    return parts


def _piano(body: str, keys: str, lid: str) -> List[Part]:
    """A grand piano, its player's side at -z.  (All its keys are one colour.)"""
    parts = [B(0.0, 2.2, 0.9, 5.4, 1.2, 5.0, body), B(0.0, 2.2, -2.3, 5.4, 0.7, 1.4, body),
             B(0.0, 2.9, -2.3, 4.6, 0.12, 0.9, keys), B(0.0, 3.4, -1.2, 3.0, 1.0, 0.16, body),
             B(0.0, 3.6, -1.3, 1.6, 0.9, 0.06, "#ffffff", dec="chess_music"),
             B(-2.6, 3.4, 1.1, 0.2, 3.4, 4.4, lid), B(0.0, 3.4, 1.1, 4.8, 0.06, 4.2, "#c8963a")]
    for px, pz in ((-2.2, -1.9), (2.2, -1.9), (0.0, 2.6)):
        parts.append(B(px, 0.0, pz, 0.5, 2.2, 0.5, body))
    return parts


def _bed_canopy(b: ArenaArea, x: float, z: float, y: float, quarter: int, cloth: str, decal: str, post: str, cover: str) -> None:
    stamp(b, fx.bed(cover, 7.0, 10.0, frame=post), x, z, y, quarter)
    parts = []
    for sx in (-1, 1):
        for sz in (-1, 1):
            parts += [B(sx * 3.9, 0.0, sz * 5.1, 0.5, 9.0, 0.5, post), S(sx * 3.9, 9.5, sz * 5.1, 0.8, 0.8, 0.8, SILVER, m="metal")]
    parts += [B(0.0, 9.0, 0.0, 8.6, 0.5, 11.0, cloth, dec=decal, wrap=True),
              B(-4.2, 8.0, 0.0, 0.14, 1.0, 10.9, cloth), B(4.2, 8.0, 0.0, 0.14, 1.0, 10.9, cloth),
              B(0.0, 8.0, 5.4, 8.6, 1.0, 0.14, cloth), B(0.0, 3.0, -5.36, 7.2, 6.0, 0.14, cloth, dec=decal)]
    stamp(b, parts, x, z, y, quarter)


def _furnish_white(b: ArenaArea) -> List[Wick]:
    wicks: List[Wick] = []
    y = GF
    face = -IN1                            # the wing's outer wall, inside
    # ---- the tilting hall: two knights at the barrier, armour round the walls
    for z0, z1, c in ((-52.4, -48.6, "#ffffff"), (-48.6, -44.8, "#7ab0e0"), (-44.8, -41.0, "#ffffff"), (-41.0, -37.6, "#7ab0e0")):
        bx(b, -69.75, -69.25, y, y + 3.4, z0, z1, c)
    stamp(b, _barded_horse("#e8eefa", "#c6cedb", SCARLET), -73.2, -48.4, y, 0)
    stamp(b, _barded_horse("#a8c8ea", "#aab4c6", "#fff6e2"), -65.8, -42.2, y, 2)
    for x, z, q in ((-56.4, -51.4, 3), (-56.4, -38.6, 3), (-75.6, -39.4, 1)):
        prop(b, "armour", x, z, y, q)
    wall_pic(b, "z-", -COURT, -70.0, y + 7.0, 9.0, 6.4, "chess_tapestry_w", frame=GILT)
    wall_pic(b, "z+", -36.0 - H, -70.0, y + 7.2, 5.0, 6.0, "chess_crest_w", frame=SILVER)
    hang(b, chandelier(3.6, 8, "#8d97a8"), -67.0, C0, -45.0)
    curtain(b, "z", face, 1, -45.0, 5.2, y + 0.4, 12.0, "#8ab4dc")
    # ---- the bishop's chapel: the altar under the rose, two rows of pews
    bx(b, face, -71.4, y, y + 0.7, -34.4, -19.6, "#efe2c2")
    bx(b, face, -72.9, y + 0.7, y + 1.4, -32.6, -21.4, "#fff6e2")
    bx(b, -76.4, -74.0, y + 1.4, y + 4.2, -30.4, -23.6, "#ffffff", decal="lace", dw=1)
    bx(b, -76.5, -73.9, y + 4.2, y + 4.5, -30.6, -23.4, GILT, material="metal")
    stamp(b, chessman("bishop", 7.0, 3.0, (IVORY, IVORY_SHADE, GILT), snow=False), -75.2, -27.0, y + 4.5, 1)
    for z in (-29.6, -24.4):
        stamp(b, candelabra(GILT), -75.2, z, y + 4.5, 1)
        wicks += [(-75.2, y + 4.5 + h, z + dz) for dz, h in ((-0.5, 2.1), (0.0, 2.3), (0.5, 2.1))]
    for x in (-69.2, -66.0):
        for z0, z1 in ((-35.2, -29.4), (-24.0, -18.8)):
            bx(b, x - 0.9, x + 0.6, y, y + 1.5, z0, z1, "#b8925e")
            bx(b, x + 0.6, x + 0.95, y, y + 3.6, z0, z1, "#a87e4a")
            bx(b, x + 0.55, x + 1.0, y + 3.6, y + 3.85, z0, z1, GILT, material="metal")
    for x in (-71.0, -63.0):
        bx(b, x - 0.55, x + 0.55, y, C0, LOFT_Z + 0.1, LOFT_Z + 1.2, "#fff6e2")
        bx(b, x - 0.75, x + 0.75, C0 - 0.8, C0, LOFT_Z - 0.0, LOFT_Z + 1.4, GILT, material="metal")
    # the cardinal's hat, hung from the vault the way they are
    b.cyl([-69.0, 18.2, -30.6], [3.4, 0.2, 3.4], SCARLET, collide=False)
    b.cyl([-69.0, 18.6, -30.6], [1.5, 0.7, 1.5], SCARLET, collide=False)
    b.cyl([-69.0, (18.9 + C1) / 2.0, -30.6], [0.1, C1 - 18.9, 0.1], SCARLET_DARK, collide=False)
    balustrade(b, "x", LOFT_Z + 0.35, -IN1, -CORR - H, F1, "#fff6e2", GILT)
    # the organ on the loft: its case, its pipes in a mitre, the keys
    bx(b, face, -74.8, F1, F1 + 3.6, -23.6, -18.5, "#a87e4a")
    for k in range(9):
        h = 5.0 + 4.6 * (1.0 - abs(k - 4) / 4.0)
        b.cyl([-75.8, F1 + 3.6 + h / 2.0 - 1.4, -23.2 + k * 0.54], [0.5, h - 2.8, 0.5], "#e8ecf6", material="metal")
    bx(b, -74.8, -73.6, F1 + 2.2, F1 + 2.8, -22.8, -19.2, "#8a6438")
    bx(b, -74.6, -73.7, F1 + 2.8, F1 + 2.92, -22.5, -19.5, "#ffffff", collide=False)
    # ---- the porcelain salon: the piano with only white keys, blue and white
    # china, the Porcelain Queen on her plinth
    stamp(b, _piano("#ffffff", "#ffffff", "#f2f6fd"), -66.6, -5.2, y, 0)
    bx(b, -67.6, -65.6, y, y + 1.6, -10.0, -8.6, "#ffffff")
    bx(b, -67.6, -65.6, y + 1.6, y + 1.9, -10.0, -8.6, "#7ab0e0")
    bx(b, -76.6, -64.4, y, y + 9.6, -17.65, -16.2, "#f7fafd")
    bx(b, -76.2, -64.8, y + 0.8, y + 9.0, -16.2, -16.12, "#ffffff", collide=False, decal="chess_plates")
    stamp(b, [B(0.0, 0.0, 0.0, 3.2, 2.2, 3.2, "#ffffff"), B(0.0, 2.2, 0.0, 3.6, 0.3, 3.6, "#3a72c0")], -74.6, -9.0, y)
    stamp(b, chessman("queen", 8.2, 3.0, ("#ffffff", "#3a72c0", "#3a72c0"), snow=False), -74.6, -9.0, y + 2.5, 1)
    for x, z in ((-70.4, -13.4), (-65.2, -13.2)):
        round_table(b, x, z, y, 3.0, "#ffffff", SILVER)
        b.cyl([x, y + 3.5, z], [0.9, 0.9, 0.9], "#3a72c0")
        chair(b, x - 2.2, z, y, 1, "#ffffff", "#7ab0e0")
        chair(b, x + 2.2, z, y, 3, "#ffffff", "#7ab0e0")
    # nineteen white roses, and one that is not
    for k in range(6):
        a = k * 1.05
        c = SCARLET if k == 2 else "#ffffff"
        b.sphere([-65.0 + math.cos(a) * 0.5, y + 5.2 + (k % 2) * 0.3, -3.6 + math.sin(a) * 0.5], [0.56, 0.5, 0.56], c, collide=False)
    b.cyl([-65.0, y + 4.26, -3.6], [0.8, 1.6, 0.8], "#3a72c0")
    hang(b, chandelier(3.6, 8, SILVER, "#e8f4ff"), -66.0, C0, -9.0)
    curtain(b, "z", face, 1, -9.0, 5.2, y + 0.4, 12.0, "#bcd4ee")
    # ---- the white throne
    _throne_room(b, -1)
    # ---- the banqueting hall: one long table, laid for a game of sixteen
    bx(b, -71.4, -66.6, y + 2.6, y + 3.0, 23.6, 48.8, "#ffffff")
    for z in (25.0, 32.4, 40.0, 47.4):
        for x in (-70.6, -67.4):
            bx(b, x - 0.35, x + 0.35, y, y + 2.6, z - 0.35, z + 0.35, "#a87e4a")
    for k in range(6):
        z0 = 23.9 + k * 4.1
        bx(b, -70.0, -68.0, y + 3.0, y + 3.05, z0, z0 + 4.1, "#ffffff", collide=False, decal="chess_board", dw=1)
    for k in range(7):
        z = 25.6 + k * 3.5
        for x, q in ((-73.0, 1), (-65.0, 3)):
            chair(b, x, z, y, q, "#e5d6b6", "#c3cbdc")
        for x in (-70.7, -67.3):
            b.cyl([x, y + 3.05, z], [1.1, 0.1, 1.1], "#dfe8f6", collide=False)
            b.cyl([x + (0.55 if x < -69 else -0.55), y + 3.4, z + 0.8], [0.3, 0.8, 0.3], "#e8f4ff", material="glass", alpha=0.6,
                  collide=False)
    for z in (27.4, 45.0):
        stamp(b, candelabra(SILVER), -69.0, z, y + 3.05, 1)
        wicks += [(-69.0, y + 3.05 + h, z + dz) for dz, h in ((-0.5, 2.1), (0.0, 2.3), (0.5, 2.1))]
    # the sugar chateau, and the lobster
    bx(b, -70.0, -68.0, y + 3.05, y + 4.2, 34.8, 37.6, "#fff8f0")
    for x in (-69.8, -68.2):
        for z in (35.0, 37.4):
            bx(b, x - 0.3, x + 0.3, y + 4.2, y + 5.4, z - 0.3, z + 0.3, "#fff8f0")
    b.cyl([-69.0, y + 3.1, 40.6], [2.0, 0.1, 2.4], SILVER, material="metal", collide=False)
    for dx, dz, w, d, h in ((0.0, 0.0, 0.7, 1.4, 0.5), (0.0, 0.9, 0.6, 0.5, 0.3), (-0.45, -0.95, 0.4, 0.7, 0.3), (0.45, -0.95, 0.4, 0.7, 0.3)):
        bx(b, -69.0 + dx - w / 2, -69.0 + dx + w / 2, y + 3.15, y + 3.15 + h, 40.6 + dz - d / 2, 40.6 + dz + d / 2, SCARLET)
    stamp(b, _throne(WHITE_MEN, "#c3cbdc")[:9], -69.0, 21.4, y, 0)
    stamp(b, _throne(WHITE_MEN, "#c3cbdc")[:9], -69.0, 51.2, y, 2)
    bx(b, face, -75.0, y, y + 3.4, 31.0, 41.0, "#a87e4a")
    bx(b, face, -74.8, y + 3.4, y + 3.7, 30.8, 41.2, "#ffffff")
    for z, key in ((32.4, "cloche"), (35.0, "gateau"), (37.6, "champagne_bucket"), (39.8, "cloche")):
        prop(b, key, -75.7, z, y + 3.7, 1)
    wall_pic(b, "x-", face, 36.0, y + 8.0, 9.0, 5.6, "chess_tapestry_w", frame=GILT)
    for z in (28.0, 45.0):
        hang(b, chandelier(3.6, 8, GILT), -69.0, C0, z)
        curtain(b, "z", face, 1, 27.0 if z < 30 else 45.0, 5.2, y + 0.4, 12.0, "#d8c8a0")
    # ================================================ upstairs
    y = F1
    # ---- the ermine bedchamber
    _bed_canopy(b, -68.4, -41.8, y, 2, "#ffffff", "chess_ermine", "#ffffff", "#ffffff")
    stamp(b, [R(0.0, 2.8, 0.0, 1.8, 0.7, 1.4, SCARLET)], -68.4, -45.6, y)
    stamp(b, fx.wardrobe("#ffffff", 5.4, 8.6, 2.6), -65.3, -COURT + 1.42, y, 0)
    bx(b, face, -74.9, y, y + 3.0, -42.6, -37.6, "#ffffff")
    bx(b, face + 0.06, -76.68, y + 3.4, y + 7.4, -41.8, -38.4, "#dff2ff", decal="mirror", dw=1, collide=False)
    b.box([-73.4, y + 0.9, -40.1], [1.6, 1.8, 1.6], "#c3cbdc")
    covering(b, (-74.0, -63.6, -51.6, -47.8), y + 0.04, "#ffffff", "chess_ermine")
    hang(b, chandelier(3.2, 6, SILVER, "#e8f4ff"), -69.5, C1, -47.0)
    # ---- the white bath: a tub on its island, a scarlet duck afloat in it
    bx(b, face, -68.2, y, y + 1.0, -10.4, -0.4, "#ffffff")
    bx(b, -68.2, -67.2, y, y + 0.5, -10.4, -0.4, "#dfe8f6")
    for x0, x1, z0, z1 in ((-75.8, -69.0, -9.4, -8.6), (-75.8, -69.0, -2.2, -1.4), (-75.8, -75.0, -8.6, -2.2), (-69.8, -69.0, -8.6, -2.2)):
        bx(b, x0, x1, y + 1.0, y + 3.0, z0, z1, "#ffffff")
        bx(b, x0 - 0.05, x1 + 0.05, y + 3.0, y + 3.2, z0 - 0.05, z1 + 0.05, SILVER, material="metal")
    bx(b, -75.0, -69.8, y + 1.0, y + 2.5, -8.6, -2.2, "#8fd4ea")
    bx(b, -72.7, -72.1, y + 2.5, y + 2.9, -5.9, -5.1, SCARLET, collide=False)
    bx(b, -72.6, -72.2, y + 2.9, y + 3.25, -6.0, -5.6, SCARLET, collide=False)
    bx(b, -72.5, -72.3, y + 2.98, y + 3.1, -6.2, -6.0, GILT, collide=False)
    stamp(b, fx.basin(), -75.4, -14.4, y, 1)
    bx(b, face + 0.06, -76.68, y + 4.6, y + 8.0, -15.9, -12.9, "#dff2ff", decal="mirror", dw=1, collide=False)
    for k in range(3):
        bx(b, -64.4 + k * 0.02, -63.0, y + 0.2 + k * 0.7, y + 0.8 + k * 0.7, -4.0, -2.2, ("#ffffff", "#bcd4ee")[k % 2])
    bx(b, -64.6, -62.6, y, y + 0.2, -4.4, -1.8, "#a87e4a")
    hang(b, fx.pendant(3.4, "#ffffff", "#e8f4ff"), -68.0, C1, -12.0)
    # ---- the pawns' nursery: eight little beds, two by two
    for k in range(4):
        x = -74.9 + k * 3.35
        for lift, cloth in ((0.0, "#8fc0e8"), (4.4, "#fdf0c8")):
            bx(b, x - 1.4, x + 1.4, y + lift + 0.6, y + lift + 1.5, 18.5, 23.7, "#ffffff")
            bx(b, x - 1.35, x + 1.35, y + lift + 1.5, y + lift + 1.8, 20.2, 23.6, cloth, decal="xm_quilt", dw=1)
            bx(b, x - 0.9, x + 0.9, y + lift + 1.5, y + lift + 1.9, 18.6, 19.8, "#f2f6fd")
            b.sphere([x, y + lift + 2.3, 19.4], [1.1, 1.0, 1.1], IVORY, collide=False)
        for dx in (-1.55, 1.55):
            for z in (18.6, 23.7):
                bx(b, x + dx - 0.14, x + dx + 0.14, y, y + 7.6, z - 0.14, z + 0.14, "#d8ac74")
    b.cyl([-64.85, y + 7.0, 19.4], [1.0, 0.5, 1.0], GILT, material="metal", collide=False)        # (that one dreams)
    prop(b, "rocking_horse", -74.0, 27.4, y, 1)
    round_table(b, -65.0, 32.8, y, 3.0, "#ffffff", "#8fc0e8", 2.2)
    little_set(b, -65.0, 32.8, y + 2.2, 1.7, 5)
    for key, x, z in (("toy_block", -74.6, 34.0), ("toy_block_b", -72.8, 34.6), ("toy_soldier", -75.4, 30.6)):
        prop(b, key, x, z, y)
    b.sphere([-72.2, y + 0.7, 30.6], [1.4, 1.4, 1.4], SCARLET)
    wall_pic(b, "x+", -CORR - H, 21.0, y + 6.0, 4.4, 3.2, sign_decal("ONE DAY, THE EIGHTH RANK", "#2a4a3a", "#ffffff", 1.4), frame="#d8ac74")
    hang(b, fx.pendant(3.0, "#8fc0e8"), -69.0, C1, 28.0)
    # ---- the robing room: a triple glass, robes on their stands, one of them scarlet
    for k, (x, c, trim_) in enumerate(((-75.0, "#ffffff", "chess_ermine"), (-75.0, SCARLET, "chess_ermine"), (-75.0, "#d8dfec", "chess_ermine"))):
        z = 39.0 + k * 3.6
        stamp(b, [C(0.0, 0.0, 0.0, 1.6, 0.3, 1.6, "#a87e4a"), B(0.0, 0.3, 0.0, 2.6, 2.6, 2.2, c), B(0.0, 2.9, 0.0, 2.1, 2.6, 1.6, c),
                  B(0.0, 4.9, 0.0, 2.7, 0.8, 1.9, "#ffffff", dec=trim_, wrap=True), S(0.0, 5.6, 0.0, 0.8, 0.8, 0.8, "#d8ac74"),
                  B(0.0, 0.3, 1.12, 0.5, 5.0, 0.06, "#ffffff", dec=trim_, wrap=True)], x, z, y, 1)
    for x in (-66.0, -64.0, -68.0):
        bx(b, x - 0.95, x + 0.95, y + 0.4, y + 8.4, 53.4, 53.8, "#a87e4a")
        bx(b, x - 0.8, x + 0.8, y + 0.8, y + 8.0, 53.34, 53.42, "#dff2ff", decal="mirror", dw=1, collide=False)
    prop(b, "hat_stand", -64.0, 38.4, y)
    prop(b, "hatbox", -66.0, 38.0, y)
    b.box([-67.4, y + 0.9, 46.0], [2.6, 1.8, 2.6], "#c8b4d4")
    hang(b, chandelier(3.2, 6, GILT), -69.0, C1, 45.0)
    # ---- the White Gallery: the corridor's console tables, its counts in pairs
    _corridor(b, -1)
    return wicks


def _throne_room(b: ArenaArea, s: int) -> None:
    """The kings' bays face each other across the Board: a throne on three
    steps under a round window, a scarlet carpet to the great door."""
    men, y = (WHITE_MEN if s < 0 else BLACK_MEN), GF
    pale = "#fff6e2" if s < 0 else "#4e485c"
    for k, (x0, z0, z1) in enumerate(((69.4, 2.6, 15.4), (70.9, 4.1, 13.9), (72.4, 5.6, 12.4))):
        bx(b, s * IN1, s * x0, y + 0.8 * k, y + 0.8 * (k + 1), z0, z1, pale if k % 2 == 0 else men[1])
    stamp(b, _throne(men, "#dfe8f6" if s < 0 else "#6a5a8a"), s * 74.6, 9.0, y + 2.4, 1 if s < 0 else 3)
    covering(b, (*span(s, IN0, 69.4), 6.8, 11.2), y + 0.04, SCARLET)
    for z in (6.8, 11.0):
        covering(b, (*span(s, IN0, 69.4), z, z + 0.2), y + 0.08, GILT)
    for k, (x0, x1) in enumerate(((69.4, 70.9), (70.9, 72.4), (72.4, 73.4))):
        covering(b, (*span(s, x0, x1), 6.8, 11.2), y + 0.8 * (k + 1), SCARLET)
    for z in (3.4, 14.6):
        stamp(b, chessman("pawn", 7.0, 3.4, men, snow=False), s * 66.4, z, y, 1 if s < 0 else 3)
    for side, z in (("z-", H), ("z+", 18.0 - H)):
        for u in (65.6, 74.6) if side == "z-" else (66.6,):
            if u > 70.0:
                continue
            wall_pic(b, side, z, s * u, y + 7.0, 3.6, 8.4, "chess_banner_w" if s < 0 else "chess_banner_b", frame=GILT if s < 0 else SILVER)
    # ermine (or sable) falls behind the throne from a gilt pelmet
    cloth = "#ffffff" if s < 0 else "#6a5a9a"
    bx(b, s * IN1, s * (IN1 - 0.09), y + 2.4, 12.4, 5.4, 12.6, cloth, collide=False)
    for z0 in (4.6, 12.6):
        bx(b, s * IN1, s * (IN1 - 0.12), y + 2.4, 12.6, z0, z0 + 0.8, GILT if s < 0 else SILVER, collide=False, material="metal")


def _corridor(b: ArenaArea, s: int) -> None:
    y, side = F1, ("x-" if s < 0 else "x+")
    wall = s * (CORR - H)
    cloth = "#bcd4ee" if s < 0 else "#5a3a6a"
    covering(b, (*span(s, 56.9, 59.9), -53.6, 53.6), y + 0.04, cloth)
    for u0 in (56.9, 59.7):
        covering(b, (*span(s, u0, u0 + 0.2), -53.6, 53.6), y + 0.08, GILT if s < 0 else SILVER)
    spots = (-51.2, -38.6, -14.6, -3.2, 21.2, 33.0, 39.0, 51.0) if s < 0 else (-51.2, -38.4, 21.2, 33.0, 39.0, 51.0)
    for k, u in enumerate(spots):
        portrait(b, side, wall, u, y + 6.0, k, 2.6, 3.8, GILT if s < 0 else SILVER)
    for z in (-36.0, -18.0, 0.0, 18.0, 36.0):
        x = s * (IN0 + 0.62)
        b.box([x, y + 1.4, z], [1.1, 2.8, 1.8], "#ffffff" if s < 0 else "#2a2636")
        b.box([x, y + 2.9, z], [1.24, 0.2, 2.2], GILT if s < 0 else SILVER, material="metal")
        stamp(b, chessman(("pawn", "bishop", "queen", "knight", "rook")[int((z + 36.0) // 18.0)], 2.4, 1.1,
                          WHITE_MEN if s < 0 else BLACK_MEN, snow=False), x, z, y + 3.0, 1 if s < 0 else 3)
    for z in (-45.0, -9.0, 9.0, 45.0):
        hang(b, fx.pendant(3.0, "#ffffff" if s < 0 else "#6a5a8a", "#e8f4ff" if s < 0 else WARM), s * 58.4, C1, z)


def books(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, front: str, wood: str,
          decal: str = "chess_books") -> None:
    """A press of shelves against a wall, its shelves (books, bottles) printed
    on its front in squares, a cornice on top."""
    bx(b, x0, x1, y0, y1, z0, z1, wood)
    along_x = front[0] == "z"
    lo, hi = (x0, x1) if along_x else (z0, z1)
    turn = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}[front]
    face = {"z+": z1, "z-": z0, "x+": x1, "x-": x0}[front]
    d = 0.05 if front[1] == "+" else -0.05
    nu, nv = max(1, int(round((hi - lo) / 4.4))), max(1, int(round((y1 - y0) / 4.6)))
    for i in range(nu):
        for j in range(nv):
            u = lo + (hi - lo) * (i + 0.5) / nu
            v = y0 + 0.3 + (y1 - y0 - 0.5) * (j + 0.5) / nv
            size = [(hi - lo) / nu - 0.24, (y1 - y0 - 0.5) / nv - 0.12, 0.1]
            b.box([u, v, face + d] if along_x else [face + d, v, u], size, "#c8b89a", r=[0.0, turn, 0.0], collide=False,
                  decal=decal)
    over = 0.3
    if along_x:
        bx(b, x0, x1, y1, y1 + 0.35, z0 - (over if front == "z-" else 0), z1 + (over if front == "z+" else 0), wood)
    else:
        bx(b, x0 - (over if front == "x-" else 0), x1 + (over if front == "x+" else 0), y1, y1 + 0.35, z0, z1, wood)


def _coach(b: ArenaArea, x: float, z: float, y: float) -> None:
    """The count's black coach, its pole to the west.  One wheel is scarlet."""
    body, trim_ = "#3a3448", SILVER
    bx(b, x - 3.4, x + 3.4, y + 1.7, y + 2.3, z - 1.9, z + 1.9, "#3a3546")
    bx(b, x - 2.6, x + 2.6, y + 2.3, y + 5.0, z - 2.4, z + 2.4, body)
    bx(b, x - 3.0, x + 3.0, y + 5.0, y + 8.4, z - 2.6, z + 2.6, body)
    bx(b, x - 3.3, x + 3.3, y + 8.4, y + 8.8, z - 2.9, z + 2.9, "#1c1a22")
    bx(b, x - 2.4, x + 2.4, y + 8.8, y + 9.1, z - 2.0, z + 2.0, "#322e3b")
    for sz in (-1, 1):
        bx(b, x - 1.1, x + 1.1, y + 5.4, y + 7.9, z + sz * 2.6, z + sz * 2.68, WARM, collide=False, material="neon", alpha=0.85)
        bx(b, x - 1.0, x + 1.0, y + 2.6, y + 4.8, z + sz * 2.4, z + sz * 2.5, "#3a3546", collide=False, decal="chess_crest_b")
        bx(b, x - 3.05, x + 3.05, y + 4.9, y + 5.1, z + sz * 2.6, z + sz * 2.72, trim_, collide=False, material="metal")
        for dx in (-3.1, 3.1):
            bx(b, x + dx - 0.35, x + dx + 0.35, y + 6.2, y + 7.4, z + sz * 2.75 - 0.3, z + sz * 2.75 + 0.3, WARM, material="neon",
               collide=False)
    bx(b, x - 5.0, x - 3.4, y + 3.6, y + 4.2, z - 1.8, z + 1.8, "#4a2a3a")
    bx(b, x - 3.4, x - 3.0, y + 3.4, y + 5.6, z - 1.8, z + 1.8, body)
    bx(b, x - 5.6, x - 4.8, y + 2.2, y + 2.6, z - 1.8, z + 1.8, body)
    bx(b, x - 5.4, x - 3.4, y + 1.8, y + 2.2, z - 1.0, z + 1.0, body)
    for dx, r in ((-3.9, 2.0), (2.9, 2.6)):
        for sz in (-1, 1):
            c = SCARLET if (dx > 0 and sz < 0) else "#4a4458"
            zz = z + sz * 2.55
            b.cyl([x + dx, y + r, zz], [2 * r, 0.36, 2 * r], c, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
            b.cyl([x + dx, y + r, zz + sz * 0.02], [2 * r - 0.7, 0.4, 2 * r - 0.7], body, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
            for k in range(4):
                b.box([x + dx, y + r, zz + sz * 0.1], [2 * r - 0.5, 0.2, 0.34], c, r=[0.0, 0.0, k * math.pi / 4.0], collide=False)
            b.cyl([x + dx, y + r, zz + sz * 0.1], [0.8, 0.6, 0.8], trim_, r=[math.pi / 2.0, 0.0, 0.0], collide=False, material="metal")
            bx(b, x + dx - r * 0.72, x + dx + r * 0.72, y, y + r * 1.72, zz - 0.18, zz + 0.18, c, alpha=0.0)


def _furnish_black(b: ArenaArea) -> List[Wick]:
    wicks: List[Wick] = []
    y, face = GF, IN1
    # ---- the smoking room: billiards on green baize, the fire, leather
    x, z = 69.4, -48.4
    bx(b, x - 4.8, x + 4.8, y + 1.9, y + 2.9, z - 2.7, z + 2.7, "#5a3422")
    bx(b, x - 4.2, x + 4.2, y + 2.9, y + 3.0, z - 2.1, z + 2.1, BAIZE)
    for x0, x1, z0, z1 in ((x - 4.8, x + 4.8, z - 2.7, z - 2.1), (x - 4.8, x + 4.8, z + 2.1, z + 2.7), (x - 4.8, x - 4.2, z - 2.1, z + 2.1),
                           (x + 4.2, x + 4.8, z - 2.1, z + 2.1)):
        bx(b, x0, x1, y + 2.9, y + 3.3, z0, z1, "#6a4229")
    for dx in (-4.0, 0.0, 4.0):
        for dz in (-2.0, 2.0):
            bx(b, x + dx - 0.35, x + dx + 0.35, y, y + 1.9, z + dz - 0.35, z + dz + 0.35, "#43291a")
    for dx, dz, c in ((-2.4, 0.4, "#fff6e2"), (1.0, -0.9, SCARLET), (2.6, 0.8, "#22202a")):
        b.sphere([x + dx, y + 3.2, z + dz], [0.42, 0.42, 0.42], c, collide=False)
    bx(b, x - 3.4, x + 3.4, C0 - 2.0, C0 - 1.8, z - 0.1, z + 0.1, GILT, collide=False, material="metal")
    for dx in (-2.8, 2.8):
        bx(b, x + dx - 0.06, x + dx + 0.06, C0 - 1.8, C0 - 0.04, z - 0.06, z + 0.06, GILT, collide=False, material="metal")
    for dx in (-2.4, 0.0, 2.4):
        b.cone([x + dx, C0 - 2.5, z], [2.2, 1.0, 2.2], BAIZE, collide=False)
        b.cyl([x + dx, C0 - 3.1, z], [1.7, 0.24, 1.7], WARM, material="neon", collide=False)
    stamp(b, fx.fireplace(8.0, 7.4, 2.4), 70.0, -36.0 - H - 1.25, y, 2)
    portrait(b, "z+", -36.0 - H, 70.0, y + 9.7, 2, 3.0, 3.0, GILT)
    for ax, az, q in ((65.4, -40.6, 1), (74.6, -40.8, 3)):
        stamp(b, fx.sofa("#7a3a24", 4.6, 3.0), ax, az, y, q)
    round_table(b, 68.0, -42.4, y, 2.6, "#5a3422", "#43291a", 2.4)
    little_set(b, 68.0, -42.4, y + 2.4, 1.8, 11)
    books(b, 64.6, 75.4, y, y + 8.6, -COURT + 0.06, -52.7, "z+", "#43291a", "chess_bottles")
    curtain(b, "z", face, -1, -45.0, 5.2, y + 0.4, 12.0, "#6a4a2a")
    # ---- the queen's library: presses of books on both floors, the long
    # table with its green lamps, one scarlet book
    ebony = "#4a3a4e"
    books(b, 63.8, 76.7, y, y + 10.4, -35.64, -34.3, "z+", ebony)
    books(b, 63.8, 76.7, y, y + 10.4, -1.7, -0.36, "z-", ebony)
    books(b, 75.4, 76.74, y, y + 10.4, -34.2, -23.6, "x-", ebony)
    books(b, IN0 + 0.06, 56.5, y, y + 9.8, -22.8, -13.2, "x+", ebony)
    books(b, 63.2, 76.7, F1, F1 + 8.6, -35.64, -34.4, "z+", ebony)
    books(b, 75.5, 76.74, F1, F1 + 8.6, -34.3, -23.4, "x-", ebony)
    balustrade(b, "x", -28.95, CORR + H, LIB[0], F1, "#3a3444", SILVER, screen=0.0)
    balustrade(b, "z", LIB[0] - 0.35, -28.6, LIB[3], F1, "#3a3444", SILVER)
    # the south end of the stair's well, over the reading room
    bx(b, 64.6, 69.0, y + 2.7, y + 3.0, -24.6, -11.4, "#5a3422")
    bx(b, 65.0, 68.6, y + 3.0, y + 3.05, -24.2, -11.8, "#2a5a48", collide=False)
    for zz in (-23.6, -12.4):
        for xx in (65.2, 68.4):
            bx(b, xx - 0.4, xx + 0.4, y, y + 2.7, zz - 0.4, zz + 0.4, "#43291a")
    for zz in (-22.0, -18.0, -14.0):
        b.cyl([66.8, y + 3.6, zz], [0.3, 1.2, 0.3], GILT, material="metal")
        b.box([66.8, y + 4.5, zz], [0.9, 0.7, 1.8], "#3ac07a", material="neon")
        b.box([66.8, y + 4.95, zz], [1.1, 0.2, 2.0], GILT, material="metal")
        chair(b, 63.9, zz, y, 1, "#43291a", "#2a5a48")
    bx(b, 67.4, 68.2, y + 3.05, y + 3.35, -20.6, -19.5, SCARLET, collide=False)
    for zz, c in ((-16.2, "#4a6a9a"), (-15.9, "#c8a040"), (-20.2, "#4a6a4a")):
        bx(b, 65.4, 66.2, y + 3.05, y + 3.3, zz - 0.5, zz + 0.5, c, collide=False)
    prop(b, "globe", 65.0, -5.2, y)
    prop(b, "telescope", 73.8, -25.6, F1, 2)
    wicks += great_chandelier(b, 66.8, -15.0, C1, 8.6, 3.6, SILVER)
    # ---- the black throne
    _throne_room(b, 1)
    # ---- the poison cabinet: the black bishop's laboratory
    books(b, 75.3, 76.74, y, y + 9.0, 21.4, 24.0, "x-", "#38505a", "chess_bottles")
    books(b, 75.3, 76.74, y, y + 9.0, 30.0, 32.8, "x-", "#38505a", "chess_bottles")
    books(b, 63.6, 69.2, y, y + 9.0, 18.36, 19.7, "z+", "#38505a", "chess_bottles")
    bx(b, 65.8, 69.8, y + 2.8, y + 3.2, 22.4, 32.4, "#4a5a60")
    bx(b, 66.2, 69.4, y, y + 2.8, 23.0, 31.8, "#2a363c")
    for zz, key in ((23.6, "alembic"), (26.4, "potion_rack"), (28.6, "yorick_skull"), (31.0, "crystal_ball")):
        prop(b, key, 67.8, zz, y + 3.2, 1)
    for zz, c, h in ((24.9, "#5ae08a", 1.0), (25.3, "#8a5ae0", 0.7), (29.8, SCARLET, 1.2), (30.0, "#5ac8e0", 0.6)):
        b.cyl([66.5, y + 3.2 + h / 2.0, zz], [0.42, h, 0.42], c, material="neon", collide=False)
    prop(b, "cauldron", 73.4, 27.0, y)
    b.cyl([73.4, y + 2.02, 27.0], [1.5, 0.06, 1.5], "#5ae08a", material="neon", collide=False)
    # the crocodile every alchemist has: boxes, on two cords
    croc = "#5a7a4a"
    for dz, w, h in ((-3.2, 0.8, 0.5), (-1.9, 1.3, 0.8), (0.0, 1.9, 1.1), (1.8, 1.5, 0.9), (3.3, 1.2, 0.6)):
        b.box([71.6, 10.6, 27.0 + dz], [w, h, 1.6], croc, collide=False)
        b.box([71.6, 10.6 + h / 2.0 + 0.12, 27.0 + dz], [w * 0.4, 0.24, 1.0], "#46603a", collide=False)
    for dz in (-1.2, 1.4):
        for sx in (-1, 1):
            b.box([71.6 + sx * 1.1, 10.2, 27.0 + dz], [0.8, 0.4, 0.4], croc, collide=False)
        bx(b, 71.55, 71.65, 11.0, C0 - 0.04, 27.0 + dz - 0.05, 27.0 + dz + 0.05, "#8a7a5a", collide=False)
    # one hook in the glass case is empty
    bx(b, IN0 + 0.05, IN0 + 0.4, y + 3.4, y + 7.6, 31.2, 35.0, "#1f2a30")
    b.box([IN0 + 0.45, y + 6.9, 33.1], [3.4, 0.9, 0.06], "#e8dcc0", r=[0.0, math.pi / 2.0, 0.0], collide=False,
          decal=sign_decal("PAPER KNIFE (borrowed)", "#e8dcc0", "#2a1a12", 3.6))
    for k, zz in enumerate((32.0, 34.2)):
        bx(b, IN0 + 0.42, IN0 + 0.56, y + 4.0, y + 6.0, zz - 0.12, zz + 0.12, "#d8dce4", material="metal", collide=False)
        bx(b, IN0 + 0.42, IN0 + 0.6, y + 5.6, y + 5.8, zz - 0.4, zz + 0.4, GILT, material="metal", collide=False)
    bx(b, IN0 + 0.42, IN0 + 0.7, y + 5.8, y + 5.95, 33.0, 33.15, GILT, material="metal", collide=False)
    hang(b, fx.pendant(3.0, "#3a5a5a", "#a8ffd0"), 66.6, C0, 33.0)
    curtain(b, "z", face, -1, 27.0, 5.2, y + 0.4, 12.0, "#2a4a4a")
    # ---- the coach room
    _coach(b, 69.8, 45.2, y)
    wall_pic(b, "z-", 36.0 + H, 66.4, y + 6.4, 5.0, 5.6, "chess_harness", frame="#5a3a24")
    for key, px, pz, q in (("suitcase", 75.4, 39.4, 3), ("school_trunk", 64.6, 51.8, 0), ("log_basket", 75.2, 51.4, 0)):
        prop(b, key, px, pz, y, q)
    prop(b, "lantern", 64.6, 51.8, y + 1.9)
    hang(b, chandelier(3.4, 6, "#4a4458"), 68.0, C0, 45.0)
    # ================================================ upstairs
    y = F1
    # ---- the carver's workshop: where broken pieces come back from the war
    bx(b, 74.0, 76.72, y, y + 3.0, -51.0, -38.4, "#8a6438")
    bx(b, 73.8, 76.72, y + 3.0, y + 3.3, -51.2, -38.2, "#a87e4a")
    for k, (kind, zz) in enumerate((("pawn", -50.0), ("rook", -47.8), ("bishop", -42.0), ("pawn", -40.0))):
        stamp(b, chessman(kind, 2.4, 1.3, WHITE_MEN if k % 2 else ("#c8965a", "#a87e4a", "#8a6438"), snow=False), 75.4, zz, y + 3.3, 3)
    stamp(b, [B(0.0, 0.0, 0.0, 4.6, 2.6, 4.6, "#c8965a"), B(0.3, 2.6, 0.2, 3.6, 1.2, 3.6, "#d8a86a")], 68.4, -44.6, y)
    stamp(b, chessman("knight", 7.4, 4.2, ("#d8a86a", "#c8965a", "#a87e4a"), snow=False), 68.4, -44.6, y + 3.0, 3)
    for k in range(9):
        a = k * 0.7
        b.box([68.4 + math.cos(a) * (3.2 + 0.2 * (k % 3)), y + 0.07, -44.6 + math.sin(a) * 3.2], [0.8, 0.06, 0.5], "#f0d0a0",
              collide=False)
    books(b, 62.36, 63.6, y, y + 8.0, -41.8, -36.8, "x+", "#8a6438", "chess_tools")
    stamp(b, fx.table(5.0, 2.4, "#a87e4a", "#8a6438"), 66.4, -37.7, y)
    for px, c in ((64.8, SCARLET), (66.0, "#fff6e2"), (67.2, "#26222e")):
        b.cyl([px, y + 3.4, -37.7], [0.9, 0.8, 0.9], "#8d97a8", material="metal")
        b.cyl([px, y + 3.82, -37.7], [0.74, 0.05, 0.74], c, collide=False)
    stamp(b, fx.shelf_unit(5.0, 2, 2.0, "#8a6438", metal=False), 66.0, -52.8, y)
    for k in range(5):
        stamp(b, chessman("pawn", 2.0, 1.0, ("#d8a86a", "#c8965a", "#a87e4a"), snow=False), 64.2 + k * 0.9, -52.7, y + 3.7, 0)
    hang(b, fx.pendant(3.0, "#4a6a5a"), 69.0, C1, -45.0)
    # ---- the music room: the piano with only black keys, a harp
    stamp(b, _piano("#1f1c26", "#1f1c26", "#2a2632"), 68.2, 29.4, y, 0)
    bx(b, 67.2, 69.2, y, y + 1.5, 25.0, 26.4, "#1f1c26")
    bx(b, 67.2, 69.2, y + 1.5, y + 1.9, 25.0, 26.4, SCARLET)
    for k in range(9):
        b.box([74.6, y + 1.2 + (6.4 - k * 0.45) / 2.0, 20.4 + k * 0.42], [0.08, 6.4 - k * 0.45, 0.08], "#ffe8b0", collide=False)
    bx(b, 74.2, 75.0, y, y + 1.2, 19.8, 24.6, GILT, material="metal")
    bx(b, 74.3, 74.9, y + 1.2, y + 8.2, 19.7, 20.2, GILT, material="metal")
    bx(b, 74.3, 74.9, y + 7.6, y + 8.2, 20.2, 24.4, GILT, material="metal")
    bx(b, 74.3, 74.9, y + 1.2, y + 7.6, 24.2, 24.6, GILT, material="metal")
    for px, pz in ((65.0, 20.6), (68.0, 20.2), (71.0, 20.6)):
        chair(b, px, pz, y, 0, "#2a2632", "#5a3a6a")
        b.cyl([px, y + 2.0, pz + 2.2], [0.24, 4.0, 0.24], GILT, material="metal")
        b.box([px, y + 4.4, pz + 2.2], [1.6, 1.2, 0.14], "#fff6e2", r=[0.0, math.pi, 0.0], decal="chess_music", collide=False)
    prop(b, "gramophone", 64.0, 33.6, y, 1)
    hang(b, chandelier(3.2, 6, SILVER), 68.0, C1, 24.0)
    curtain(b, "z", face, -1, 27.0, 5.0, y + 0.4, F1 + 9.8, "#5a3a6a")
    # ---- the velvet bedchamber
    _bed_canopy(b, 71.4, 45.4, y, 3, "#5a2a7a", "chess_velvet", "#1f1c26", "#4a2a6a")
    for dz in (0.0, 0.7):
        bx(b, 64.9, 65.9, y + 0.02, y + 0.4, 43.4 + dz, 43.8 + dz, SCARLET, collide=False)
    stamp(b, fx.wardrobe("#2a2430", 5.0, 8.6, 2.6), 65.4, COURT - 1.42, y, 2)
    prop(b, "dress_form", 64.0, 38.4, y, 1)
    covering(b, (63.4, 66.0, 41.0, 50.0), y + 0.04, "#5a2a7a", "chess_velvet")
    hang(b, chandelier(3.2, 6, SILVER), 68.0, C1, 40.0)
    _corridor(b, 1)
    return wicks


def _furnish_ranges(b: ArenaArea) -> List[Wick]:
    wicks: List[Wick] = []
    y = GF
    # ---- the Grey Gallery: the counts, two and two, in profile, looking each
    # other in the face; chessmen on plinths between the windows
    for u0 in (-41.6, -31.2, 32.2, 41.4):
        for k in (0, 1):
            u = u0 + k * 4.3 - (2.1 if u0 > 0 else 0.6)
            portrait(b, "z-", -GALLERY + H, u, y + 6.4, k + (2 if u0 > 0 else 0), 3.6, 4.8, GILT if u0 < 0 else SILVER)
    for x, kind in ((-42.4, "rook"), (-30.0, "knight"), (-18.0 - 1.9, "bishop"), (18.0 + 1.9, "bishop"), (30.0, "knight"), (42.4, "rook")):
        c = grey_at(x)
        men = (mix(c, "#ffffff", 0.2), mix(c, "#50506a", 0.3), SILVER)
        b.box([x, y + 1.3, -IN0 - 1.3], [2.2, 2.6, 2.0], men[1])
        stamp(b, chessman(kind, 4.4, 1.9, men, snow=False), x, -IN0 - 1.3, y + 2.6, 2)
    # an umbrella stand, and one umbrella that is not grey
    b.cyl([-52.4, y + 1.2, -64.4], [1.4, 2.4, 1.4], "#8d97a8", material="metal")
    for dx, c in ((-0.25, "#77727e"), (0.3, SCARLET)):
        b.cyl([-52.4 + dx, y + 2.9, -64.4 + dx * 0.6], [0.3, 1.6, 0.3], c, collide=False)
    for x in (-45.0, -36.0, -27.0, 27.0, 36.0, 45.0):
        hang(b, fx.pendant(3.2, mix(grey_at(x), "#ffffff", 0.4), WARM), x, C0, -60.4)
    # ---- the grand stair: its carpet, the two kings under the flights
    n = 5
    for i in range(n):
        z0 = FOOT_Z + (LAND_Z - FOOT_Z) * i / n
        z1 = FOOT_Z + (LAND_Z - FOOT_Z) * (i + 1) / n
        yy = GF + (MIDWAY - GF) * (i + 1) / n
        bx(b, -3.4, 3.4, yy, yy + 0.05, z1, z0 - 0.02, SCARLET, collide=False)
        bx(b, -3.4, 3.4, yy - 1.25, yy + 0.05, z0, z0 + 0.05, SCARLET, collide=False)
        for x in (-3.5, 3.4):
            bx(b, x, x + 0.1, yy, yy + 0.06, z1, z0 - 0.02, GILT, collide=False)
    covering(b, (-3.4, 3.4, -IN1 + 0.2, LAND_Z), MIDWAY + 0.04, SCARLET)
    for s, men in ((-1, WHITE_MEN), (1, BLACK_MEN)):
        stamp(b, [B(0.0, 0.0, 0.0, 2.6, 1.6, 2.6, GREYS[4 + s * 2])], s * 7.95, -64.2, y)
        stamp(b, chessman("king", 8.4, 2.7, men, snow=False), s * 7.95, -64.2, y + 1.6, 0)
    wicks += great_chandelier(b, 0.0, -65.5, C1, 6.4, 4.6, SILVER)
    # ---- the Automaton's cabinet: the machine, the hats of those it has beaten
    bx(b, -46.8, -41.2, y, y + 3.2, -73.4, -70.4, "#6a4229")
    bx(b, -46.6, -41.4, y + 0.4, y + 2.9, -70.4, -70.32, "#6a4229", collide=False, decal="chess_gears")
    bx(b, -47.0, -41.0, y + 3.2, y + 3.5, -73.6, -70.2, "#43291a")
    bx(b, -45.4, -42.6, y + 3.5, y + 3.66, -72.4, -70.4, "#e8dcc0", decal="chess_board", dw=1, collide=False)
    chair(b, -44.0, -68.4, y, 2, "#8a6438", "#7ab0e0")
    wall_pic(b, "z-", -IN1, -30.6, y + 8.0, 9.4, 1.8, sign_decal("HATS OF THE DEFEATED", "#2a1a12", "#f2cc62", 5.2), frame=GILT)
    bx(b, -35.0 + 0.4, -26.4, y + 5.3, y + 5.6, -IN1 + 0.05, -IN1 + 0.5, "#6a4229")
    for k, (w, h, c) in enumerate(((1.1, 1.4, "#22202a"), (1.4, 0.7, "#5a3a24"), (1.1, 0.9, SCARLET), (1.5, 0.6, "#c8b890"), (1.0, 1.5, "#4a5a7a"))):
        px = -34.0 + k * 1.75
        b.cyl([px, y + 5.68, -IN1 + 0.9], [w + 0.7, 0.14, w + 0.7], c)
        b.cyl([px, y + 5.75 + h / 2.0, -IN1 + 0.9], [w, h, w], c)
        bx(b, px - 0.08, px + 0.08, y + 5.3, y + 5.7, -IN1 + 0.4, -IN1 + 1.0, "#43291a", collide=False)
    for px, key in ((-52.6, "grandfather_clock"), (-20.0, "globe"), (-39.8, "carriage_clock")):
        if key == "carriage_clock":
            continue
        prop(b, key, px, -75.6, y)
    books(b, -27.4, -21.6, y, y + 4.6, -IN1 + 0.06, -75.5, "z+", "#6a4229", "chess_gears")
    hang(b, chandelier(3.4, 6, GILT), -44.0, C0, -71.5)
    # ---- the hall of blunders: each under glass, with its date
    says = ("1887: FORGOT IT WAS A BISHOP", "1891: LET GO OF THE QUEEN", "1899: MOVED THE COFFEE CUP", "1904: RESIGNED A WON GAME")
    for k, text in enumerate(says):
        px = 31.4 + k * 3.9 if k < 3 else 21.4
        px, pz = ((21.6, -73.4), (31.6, -72.0), (38.0, -72.0), (51.4, -73.4))[k]
        stamp(b, fx.display_case(3.8, 3.0, 3.0), px, pz, y)
        little_set(b, px, pz, y + 3.06, 1.9, 20 + k, red=(k == 1))
        b.box([px, y + 2.0, pz + 1.55], [3.4, 1.1, 0.08], "#e8dcc0", collide=False, decal=sign_decal(text, "#e8dcc0", "#2a1a12", 3.1))
    stamp(b, [B(0.0, 0.0, 0.0, 2.6, 2.2, 2.6, "#3c4450")], 44.8, -73.8, y)
    stamp(b, chessman("king", 6.2, 2.4, BLACK_MEN, snow=False), 44.8, -73.8, y + 2.2, 0)
    wall_pic(b, "z-", -IN1, 30.4, y + 7.6, 5.0, 4.0, "chess_problem", frame=SILVER)
    hang(b, chandelier(3.4, 6, SILVER), 35.0, C0, -71.5)
    # ---- the orangery: lemon trees in chequered tubs, a warm fog of green,
    # one scarlet parrot (it moves: see the script)
    for k, (x, z) in enumerate(((-50.4, 58.4), (-44.0, 58.2), (-29.0, 58.2), (-21.6, 58.4), (-50.4, 67.8), (-42.4, 68.0), (-33.8, 68.0), (-24.8, 68.0))):
        printed(b, [x, y + 1.0, z], [2.6, 2.0, 2.6], "#ffffff", "chess_check")
        b.box([x, y + 2.05, z], [2.2, 0.1, 2.2], "#5a3e28", collide=False)
        b.cyl([x, y + 3.6, z], [0.5, 3.2, 0.5], "#7a5a3a")
        for dy, w in ((5.2, 3.6), (6.6, 2.9), (7.8, 1.8)):
            b.box([x, y + dy, z], [w, 1.4, w], ("#3f8f4a", "#4fa657", "#62b868")[int(dy) % 3])
        for i in range(6):
            a = i * 1.05 + k
            b.box([x + math.cos(a) * 1.7, y + 5.0 + (i % 3) * 0.8, z + math.sin(a) * 1.7], [0.5, 0.5, 0.5], "#ffd23a", collide=False)
    # the basin in the middle, unfrozen, and the seats about it
    for x0, x1, z0, z1 in ((-40.0, -32.4, 61.0, 61.8), (-40.0, -32.4, 65.0, 65.8), (-40.0, -39.2, 61.8, 65.0), (-33.2, -32.4, 61.8, 65.0)):
        bx(b, x0, x1, y, y + 1.5, z0, z1, "#e8dcc0")
    bx(b, -39.2, -33.2, y, y + 1.1, 61.8, 65.0, "#5ac0d8")
    b.cyl([-36.2, y + 1.6, 63.4], [1.1, 3.0, 1.1], "#e8dcc0")
    b.cyl([-36.2, y + 3.2, 63.4], [2.6, 0.4, 2.6], "#e8dcc0")
    for x, q in ((-45.6, 1), (-27.6, 3)):
        stamp(b, fx.bench(5.0, "#ffffff", "#7c8aa0"), x, 63.4, y, q)
    prop(b, "bistro_chair", -21.0, 62.8, y, 3)
    b.cyl([-18.4, y + 3.0, 57.0], [0.3, 6.0, 0.3], GILT, material="metal")
    bx(b, -19.6, -17.2, y + 5.9, y + 6.1, 56.9, 57.1, GILT, material="metal")
    # ---- the lodges: the white porter's and the black porter's
    for s, c in ((-1, "#e5d6b6"), (1, "#4a4458")):
        bx(b, *span(s, 11.0, 14.6), y, y + 3.0, 56.4, 58.4, mix(c, "#6a4229", 0.5))
        bx(b, *span(s, 10.8, 14.6), y + 3.0, y + 3.2, 56.2, 58.6, c)
        prop(b, "inkwell", s * 12.4, 57.4, y + 3.2)
        wall_pic(b, "z+", SOUTH - T, s * 10.6, y + 6.0, 3.6, 3.0, "chess_keys", frame=GILT if s < 0 else SILVER)
        hang(b, fx.pendant(3.0, c), s * 10.6, C0, 63.0)
        b.box([s * 13.8, y + 1.1, 68.6], [1.6, 2.2, 1.6], mix(c, "#6a4229", 0.5))
    b.box([12.6, y + 3.35, 57.0], [0.5, 0.3, 0.8], SCARLET, collide=False)
    b.box([-13.6, y + 3.35, 57.6], [0.8, 0.3, 0.5], SCARLET, collide=False)
    # ---- the pawns' hall: the long table, eight white liveries, eight black,
    # and the bells of all sixty-four squares
    bx(b, 22.0, 46.0, y + 2.7, y + 3.0, 61.4, 64.8, "#a87e4a")
    for x in (23.0, 30.6, 37.4, 45.0):
        bx(b, x - 0.35, x + 0.35, y, y + 2.7, 62.7, 63.5, "#6a4229")
    for z in (59.6, 66.6):
        bx(b, 22.6, 45.4, y + 1.3, y + 1.6, z - 0.6, z + 0.6, "#a87e4a")
        for x in (24.0, 34.0, 44.0):
            bx(b, x - 0.3, x + 0.3, y, y + 1.3, z - 0.4, z + 0.4, "#6a4229")
    for k in range(8):
        b.cyl([24.4 + k * 2.8, y + 3.05, 62.3 if k % 2 else 63.9], [1.0, 0.1, 1.0], "#dfe8f6", collide=False)
    little_set(b, 34.2, 63.1, y + 3.0, 1.9, 31)
    for k in range(4):
        for side, z in ((0, IN0 + 0.7), (1, SOUTH - T - 0.7)):
            x = 40.9 + k * 1.75 if side == 0 else 28.6 + k * 1.75
            c = "#f2f6fd" if side == 0 else "#2a2632"
            b.box([x, y + 3.4, z], [1.6, 6.8, 1.3], "#6a4229")
            b.box([x, y + 3.6, z + (0.68 if side == 0 else -0.68)], [1.2, 5.4, 0.08], c, collide=False)
            b.box([x, y + 5.0, z + (0.73 if side == 0 else -0.73)], [0.5, 0.5, 0.08], GILT, collide=False, material="metal")
    b.box([42.65 + 1.75, y + 4.4, IN0 + 1.48], [0.5, 2.6, 0.2], SCARLET, collide=False)      # somebody's scarf
    wall_pic(b, "x+", COURT, 67.6, y + 7.4, 5.0, 4.4, "chess_bells", frame="#6a4229")
    stamp(b, [B(0.0, 0.0, 0.0, 3.2, 3.6, 2.6, "#3a3a44", m="metal"), B(0.0, 0.8, 1.3, 1.6, 1.2, 0.1, FLAME, m="neon", ghost=True),
              C(0.0, 3.6, -0.4, 0.9, C0 - GF - 3.7, 0.9, "#3a3a44", m="metal")], 51.8, 57.2, y)
    for x in (28.0, 40.0):
        hang(b, chandelier(3.2, 6, "#8d97a8"), x, C0, 63.0)
    # ================================================ upstairs
    y = F1
    # ---- the ballroom: the dance floor, gilt chairs, the band's dais
    x0, z0, cell = -45.6, -74.6, 4.8
    for i in range(4):
        for j in range(4):
            covering(b, (x0 + cell * i, x0 + cell * (i + 1), z0 + cell * j, z0 + cell * (j + 1)), y + 0.04, "#fff8ea", "chess_check")
    bx(b, -COURT + 0.06, -48.6, y, y + 1.0, -75.8, -65.0, "#c89a62")
    for k in range(6):
        chair(b, -44.0 + k * 3.4, -56.4, y, 2, GILT, "#ffffff")
    for x, w in ((-42.0, 4.0), (-30.0, 4.0)):
        bx(b, x - w / 2, x + w / 2, y + 1.2, y + 9.0, -IN1 + 0.05, -IN1 + 0.09, "#e8f6ff", collide=False, decal="mirror")
        for dx in (-w / 2 - 0.3, w / 2):
            bx(b, x + dx, x + dx + 0.3, y + 1.0, y + 9.3, -IN1 + 0.05, -IN1 + 0.2, GILT, collide=False, material="metal")
        bx(b, x - w / 2, x + w / 2, y + 9.0, y + 9.3, -IN1 + 0.05, -IN1 + 0.2, GILT, collide=False, material="metal")
    for x in (-43.0, -29.4):
        wicks += great_chandelier(b, x, -65.0, C1, 4.2, 3.2, GILT)
    for x in (-48.0, -36.0, -24.0):
        curtain(b, "x", -IN0, -1, x, 5.0, y + 0.4, F1 + 9.8, "#c8a040")
    # ---- the count's study: forty games by post, and red string between them
    stamp(b, [B(0.0, 2.7, 0.0, 9.0, 0.4, 4.4, "#5a3422"), B(-3.4, 0.0, 0.0, 2.0, 2.7, 3.8, "#6a4229"), B(3.4, 0.0, 0.0, 2.0, 2.7, 3.8, "#6a4229"),
              B(0.0, 1.0, 1.7, 5.0, 1.7, 0.2, "#6a4229")], 43.0, -68.6, y, 0)
    little_set(b, 43.0, -68.6, y + 3.1, 2.6, 41)
    prop(b, "inkwell", 45.6, -69.6, y + 3.1)
    stamp(b, fx.sofa("#4a2a1e", 4.4, 3.0), 43.0, -72.4, y, 0)
    wall_pic(b, "x+", COURT, -70.6, y + 6.2, 10.0, 7.0, "chess_postcards", frame="#43291a")
    books(b, 26.9, 33.2, y, y + 9.0, -IN1 + 0.06, -75.4, "z+", "#43291a")
    books(b, 38.8, 45.2, y, y + 9.0, -IN1 + 0.06, -75.4, "z+", "#43291a")
    for k in range(6):
        x, z = 23.0 + (k % 3) * 5.4, (-70.8, -64.6)[k // 3]
        round_table(b, x, z, y, 2.6, "#6a4229", "#43291a", 2.8)
        little_set(b, x, z, y + 2.8, 1.8, 50 + k)
        b.box([x + 0.4, y + 2.86, z + 1.05], [1.0, 0.06, 0.5], "#fff6e2", collide=False)
    prop(b, "globe", 50.6, -57.6, y)
    prop(b, "typewriter", 40.0, -68.8, y + 3.1, 2)
    wall_pic(b, "x-", STAIR_X + H, -70.6, y + 6.4, 6.4, 6.4, "chess_problem", frame=GILT)
    hang(b, chandelier(3.4, 8, GILT), 43.0, C1, -66.0)
    hang(b, chandelier(3.4, 8, GILT), 28.4, C1, -66.0)
    # ---- the clock chamber: the works of the great double clock
    for s, c in ((-1, "#e5d6b6"), (1, "#4a4458")):
        b.box([s * 7.4, y + 1.4, 63.0], [5.0, 2.8, 4.0], "#7a6a54")
        b.box([s * 7.4, y + 3.0, 63.0], [5.4, 0.4, 4.4], GILT_DARK, material="metal")
        for z in (57.0, 69.0):
            b.box([s * 7.4, y + 3.6, z], [1.4, 7.2, 1.4], "#7a6a54")
        b.box([s * 11.4, y + 2.0, 57.4], [1.8, 4.0, 1.8], c)
    b.box([0.0, C1 - 0.8, 63.0], [27.4, 0.7, 1.0], "#6a4229", collide=False)
    b.box([0.0, y + 0.5, 63.0], [3.0, 1.0, 3.0], "#7a6a54")
    for x in (-10.0, 10.0):
        hang(b, fx.pendant(2.4, GILT_DARK), x, C1, 58.4)
    # ---- the terraces over the ranges: snow, a frozen game nobody finished
    for x0, x1, z0, z1, h in ((17.0, 26.0, COURT + 1.2, 57.4, 0.5), (30.0, 40.0, 68.2, 70.8, 0.7), (46.0, 53.0, 66.0, 70.8, 0.5)):
        bx(b, x0, x1, y, y + h, z0, z1, SNOW)
    round_table(b, 34.0, 61.0, y, 3.4, "#dfe8f6", "#8d97a8")
    little_set(b, 34.0, 61.0, y + 3.0, 2.2, 61, red=True)
    for x, q in ((31.4, 1), (36.6, 3)):
        chair(b, x, 61.0, y, q, "#8d97a8", "#fffdf8")
    return wicks


# ================================================================ below stairs
def _line(b: ArenaArea, r: Sequence[float], others: Sequence[Sequence[float]], y0: float, y1: float, tile: str, wall: str,
          decal: str = "chess_check", tall: float = 3.6) -> None:
    """The faces of a room cut in the rock: tiled to shoulder height, limewash
    over that, left open wherever another room joins it."""
    x0, x1, z0, z1 = r
    for side, face, lo, hi in (("x-", x0, z0, z1), ("x+", x1, z0, z1), ("z-", z0, x0, x1), ("z+", z1, x0, x1)):
        along_z = side[0] == "x"
        gaps = []
        for q in others:
            if q is r or tuple(q) == tuple(r):
                continue
            a0, a1, c0, c1 = (q[0], q[1], q[2], q[3]) if along_z else (q[2], q[3], q[0], q[1])
            if a0 - 1e-6 <= face <= a1 + 1e-6 and c1 > lo + 1e-6 and c0 < hi - 1e-6:
                gaps.append((max(lo, c0), min(hi, c1)))
        d = 1.0 if side[1] == "-" else -1.0
        cursor = lo + (0.0 if along_z else 0.1)
        end = hi - (0.0 if along_z else 0.1)
        turn = {"x-": math.pi / 2.0, "x+": -math.pi / 2.0, "z-": 0.0, "z+": math.pi}[side]
        for g0, g1 in sorted(gaps) + [(end, end)]:
            if g0 - cursor > 0.3:
                n = max(1, int(round((g0 - cursor) / tall)))
                for i in range(n):
                    a, c = cursor + (g0 - cursor) * i / n, cursor + (g0 - cursor) * (i + 1) / n
                    u = (a + c) / 2.0
                    p = [face + d * 0.05, y0 + tall / 2.0, u] if along_z else [u, y0 + tall / 2.0, face + d * 0.05]
                    b.box(p, [c - a, tall, 0.08], tile, r=[0.0, turn, 0.0], collide=False, decal=decal)
                p0, p1 = (face + d * 0.02, face + d * 0.07)
                if along_z:
                    bx(b, p0, p1, y0 + tall, y1, cursor, g0, wall, collide=False)
                    bx(b, face + d * 0.05, face + d * 0.12, y0 + tall, y0 + tall + 0.24, cursor, g0, mix(tile, "#ffffff", 0.3), collide=False)
                else:
                    bx(b, cursor, g0, y0 + tall, y1, p0, p1, wall, collide=False)
                    bx(b, cursor, g0, y0 + tall, y0 + tall + 0.24, face + d * 0.05, face + d * 0.12, mix(tile, "#ffffff", 0.3), collide=False)
            cursor = max(cursor, g1)


def lamp_strip(b: ArenaArea, x: float, z: float, ceil: float, colour: str = WARM, along: str = "x", length: float = 3.0) -> None:
    """A lamp in a cage on a ceiling whose underside is ``ceil``."""
    w, d = (length, 1.1) if along == "x" else (1.1, length)
    b.box([x, ceil - 0.2, z], [w + 0.5, 0.36, d + 0.5], "#5a6072", collide=False, material="metal")
    b.box([x, ceil - 0.56, z], [w, 0.4, d], colour, collide=False, material="neon")


def _undercroft(b: ArenaArea) -> List[Wick]:
    wicks: List[Wick] = []
    rooms = under_rooms()
    kitchen, box, crypt, cellar, spine = rooms[:5]
    y = UG
    doors = [(*span(s, 56.2, 61.8), *span(sz, COURT, N0)) for s in (-1, 1) for sz in (-1, 1)]
    doors += [(*span(s, COURT, N0), -72.6, -66.8) for s in (-1, 1)]
    cover = {}
    for r in rooms:
        cover[r] = ("#dfe6f2", "#eef1f7", "#c9d2e2") if r[1] <= 0 else ("#4a4458", "#77708a", "#5a5468")
    cover[kitchen] = ("#ffffff", "#f6ecd2", "#d8ccb0")
    cover[box] = (BAIZE, "#2f8a5e", "#26704a")
    cover[spine] = ("#9a9aa8", "#c4c4d0", "#a8a8b4")
    cover[crypt] = ("#e5d6b6", "#f0e6cc", "#cfc0a0")
    cover[cellar] = ("#8a4a3a", "#a86450", "#7a4234")
    for r in rooms:
        tile, wall, _roof = cover[r]
        decal = {box: "linen", cellar: "bricks"}.get(r, "chess_check")
        _line(b, r, rooms + doors, y, UNDER, tile, wall, decal)
        floor = {box: "#2a7a52", cellar: "#8a7a6a", kitchen: "#ffffff"}.get(r, "#e4e8f0" if r[1] <= 0 else "#8a869a")
        if r in (_well(-1), _well(1)):
            continue
        tiled(b, r, y, floor, {box: "linen", cellar: "chess_cobble"}.get(r, "chess_check"), 8.0)
        # (a coat on the ceiling, but where a stair comes through it)
        if r[2:] not in (TRAP_Z[-1], TRAP_Z[1]):
            ceiling(b, r, UNDER, mix(wall, "#ffffff", 0.4))
    for s in (-1, 1):
        for z in range(-48, 49, 12):
            lamp_strip(b, s * 59.0, z, UNDER, "#e8f6ff" if s < 0 else WARM, "z", 3.4)
        for x in (40.0, 49.0):
            lamp_strip(b, s * x, 0.0, UNDER, "#e8f6ff" if s < 0 else WARM)
    for z in (-54.0, -44.0, -34.0, -24.0):
        lamp_strip(b, 0.0, z, UNDER, "#fff2d8", "z")
    # ---- signs where the ways part
    for x, z, text, side in ((-55.0, 6.0, "KITCHEN", "x+"), (55.0, 6.0, "KITCHEN", "x-"), (-63.0, 48.0, "TO THE GRAVE", "x-"),
                             (63.0, 48.0, "TO THE STABLES", "x+"), (-63.0, -42.0, "WHITE ROOK", "x-"), (63.0, -42.0, "BLACK ROOK", "x+"),
                             (-55.0, -47.6, "THE BOARD: A1", "x+"), (55.0, 49.6, "THE BOARD: H8", "x-")):
        d = {"x-": 0.12, "x+": -0.12}[side]
        b.box([x + d, y + 6.6, z], [4.4, 1.3, 0.12], "#f2e6c8", r=[0.0, math.pi / 2.0 if side == "x-" else -math.pi / 2.0, 0.0],
              collide=False, decal=sign_decal(text, "#f2e6c8", "#2a1a12", 3.4))
    # ---- what stands about in the tunnels: baskets, crates, a trolley, pipes
    for key, x, z, q in (("laundry_basket", -61.8, -50.0, 0), ("laundry_basket", -61.6, 22.0, 1), ("luggage_cart", -61.2, 12.0, 1),
                         ("box_pallet", -61.2, 40.0, 0), ("wine_crate", 61.8, 8.0, 0), ("wine_barrel", 61.4, 14.0, 0),
                         ("box_pallet", 61.2, 26.0, 0), ("milk_churn", 61.8, -46.0, 0), ("milk_churn", 61.8, -48.0, 0),
                         ("log_basket", 61.8, 36.0, 0)):
        prop(b, key, x, z, y, q)
    for s in (-1, 1):
        for dx, c, r in ((0.7, "#b87a4a", 0.5), (1.4, "#8d97a8", 0.34)):
            b.box([s * (TUN[0] + dx), UNDER - 0.6 - r / 2.0, 0.0], [r, r, 107.6], c, material="metal", collide=False)
        for z in range(-48, 49, 16):
            b.box([s * (TUN[0] + 1.0), UNDER - 0.32, z], [1.8, 0.6, 0.3], "#5a6072", collide=False)
    # ================================================ the pawns' kitchen
    for sx in (-1, 1):
        for x in (12.0, 27.0):
            for z in (-9.6, 9.6):
                men = (IVORY, IVORY_SHADE, SILVER) if sx < 0 else (EBONY_LIGHT, EBONY, SILVER)
                stamp(b, chessman("pawn", 9.9, 3.6, men, snow=False), sx * x, z, y, 0)
                b.box([sx * x, UNDER - 0.5, z], [3.0, 1.0, 3.0], men[1])
    # the range in the middle, under its copper hood
    bx(b, -6.4, 6.4, y, y + 3.2, -2.2, 2.2, "#3a3a44", material="metal")
    bx(b, -6.6, 6.6, y + 3.2, y + 3.5, -2.4, 2.4, "#1f1f28", material="metal")
    for x in (-4.4, 0.0, 4.4):
        for z, d in ((2.2, 0.06), (-2.2, -0.06)):
            b.box([x, y + 1.6, z + d], [3.0, 1.8, 0.1], "#2a2a32", collide=False)
            b.box([x, y + 1.2, z + d * 1.8], [2.4, 0.7, 0.1], FLAME, collide=False, material="neon")
    for x, r, c in ((-4.8, 1.7, "#c87a3a"), (-2.0, 1.3, "#c87a3a"), (1.6, 1.9, "#8d97a8"), (4.8, 1.4, "#c87a3a")):
        b.cyl([x, y + 4.2, 0.0], [r, 1.4, r], c, material="metal")
        b.cyl([x, y + 4.95, 0.0], [r * 1.05, 0.12, r * 1.05], mix(c, "#000000", 0.2), material="metal", collide=False)
    for k, (w, d, y0, y1) in enumerate(((14.0, 5.6, 0.0, 0.8), (11.0, 4.4, 0.8, 1.6), (7.0, 3.0, 1.6, 2.4), (4.0, 2.0, 2.4, 3.2))):
        bx(b, -w / 2, w / 2, y + 7.4 + y0, min(UNDER, y + 7.4 + y1 + (0.2 if k == 3 else 0)), -d / 2, d / 2, "#c87a3a", material="metal")
    # the working tables, what is on them, the shelves of copper
    for x, z in ((-20.0, 0.0), (20.0, 0.0)):
        stamp(b, fx.table(4.4, 11.0, "#d8b880", "#8a6438"), x, z, y)
    for x, z, key in ((-20.0, -4.0, "mixing_bowl"), (-20.4, 3.6, "stock_pot"), (20.0, -4.0, "pie"), (20.4, -1.4, "roast"), (19.8, 3.8, "gateau")):
        prop(b, key, x, z, y + 3.0)
    for k in range(5):
        c = SCARLET if k == 3 else ("#8ac04a", "#e8d08a")[k % 2]
        b.sphere([-20.6 + (k % 3) * 0.7, y + 3.3, 0.2 + (k // 3) * 0.8], [0.6, 0.6, 0.6], c, collide=False)
    for x0, x1 in ((-33.6, -24.0), (-20.0, -7.0), (7.0, 20.0), (24.0, 33.6)):
        bx(b, x0, x1, y, y + 3.0, -15.9, -13.4, "#d8ccb0")
        bx(b, x0, x1, y + 3.0, y + 3.3, -15.9, -13.2, "#8a6438")
        b.box([(x0 + x1) / 2.0, y + 6.6, -15.6], [x1 - x0, 0.3, 0.6], "#8a6438")
        for k in range(int((x1 - x0) / 1.9)):
            xx = x0 + 1.0 + k * 1.9
            r = 0.9 + 0.3 * (k % 3)
            b.cyl([xx, y + 5.7, -15.72], [r, 0.3, r], "#c87a3a", r=[math.pi / 2.0, 0.0, 0.0], material="metal", collide=False)
    for x, w, key in ((-29.0, 4.0, "copper_pan"), (-13.5, 4.0, "knife_block"), (12.0, 4.0, "baguettes"), (29.0, 4.0, "coffee_pot")):
        prop(b, key, x, -14.4, y + 3.3)
    # the south wall: the dresser of plates, the ice chest, the dumb waiter
    for x0, x1 in ((-30.0, -18.0), (18.0, 30.0)):
        books(b, x0, x1, y, y + 8.4, 14.4, 15.9, "z-", "#8a6438", "chess_plates")
    bx(b, -6.0, 6.0, y, y + 0.4, 12.6, 15.9, "#8d97a8")
    for x in (-3.4, 3.4):
        bx(b, x - 2.4, x + 2.4, y + 0.4, y + 3.4, 13.0, 15.9, "#e8ecf6", material="metal")
        bx(b, x - 2.0, x + 2.0, y + 2.9, y + 3.44, 13.4, 15.4, "#5ab0d0")
    for x, key in ((-12.4, "flour_sack"), (-10.6, "seed_sack"), (11.0, "veg_crate"), (13.4, "apple_basket"), (-14.6, "churn")):
        if key == "churn":
            key = "butter_churn"
        prop(b, key, x, 14.4, y)
    # hams from the ceiling
    for k in range(6):
        x = -9.0 + k * 3.6
        bx(b, x - 0.05, x + 0.05, UNDER - 1.6, UNDER - 0.06, 6.95, 7.05, "#8a7a5a", collide=False)
        b.box([x, UNDER - 2.3, 7.0], [0.9, 1.5, 0.7], "#c8705a", collide=False)
    for x in (-27.0, -13.0, 13.0, 27.0):
        lamp_strip(b, x, 0.0 if abs(x) > 20 else 5.0, UNDER, "#fff2d8", "z", 4.0)
    # ================================================ the Box
    for x0, x1, inlay in ((-53.8, -8.0, -1), (8.0, 53.8, 1), (-8.0, 8.0, 0)):
        bx(b, x0, x1, y, y + 0.3, -76.8, -68.2, "#7a5236" if inlay else "#8a5e3e")
        bx(b, x0 + 0.4, x1 - 0.4, y + 0.3, y + 0.34, -76.4, -68.6, "#2f8a5e", collide=False)
    x = -46.8
    for (kind, black), way in zip(TAKEN[:3], (1, -1, 1)):
        h = MEN[kind][0] * 0.7
        _lying(b, kind, men_of(black), x + h / 2.0 - 5.6, y + 0.3, -72.6, way)
        x += h + 1.1
        bx(b, x - 6.0 - 0.2, x - 6.0 + 0.2, y + 0.3, y + 2.6, -76.8, -68.2, "#7a5236")
    stamp(b, chessman("rook", 9.6, 6.4, WHITE_MEN, snow=False), -10.4 - 1.0, -73.0, y + 0.3, 0)
    _lying(b, "pawn", WHITE_MEN, -31.6, y + 5.5, -73.4, 1, 0.55)
    x = 13.4
    for (kind, black), way in zip((TAKEN[5], TAKEN[6]), (-1, 1)):
        h = MEN[kind][0] * 0.7
        _lying(b, kind, men_of(black), x + h / 2.0 - 5.0, y + 0.3, -72.6, way)
        x += h + 1.1
        bx(b, x - 5.4 - 0.2, x - 5.4 + 0.2, y + 0.3, y + 2.6, -76.8, -68.2, "#7a5236")
    stamp(b, chessman("rook", 9.6, 6.4, BLACK_MEN, snow=False), 37.6, -73.0, y + 0.3, 0)
    for px, py, pz, way in ((44.8, y + 0.3, -74.0, 1), (45.4, y + 0.3, -70.2, -1), (17.4, y + 5.4, -73.2, 1)):
        _lying(b, "pawn", BLACK_MEN, px, py, pz, way, 0.62)
    # the proverb over them, the empty place kept in the middle
    b.box([-28.0, y + 8.6, -61.12], [22.0, 1.8, 0.12], "#f2e6c8", r=[0.0, math.pi, 0.0], collide=False,
          decal=sign_decal("AFTER THE GAME THE KING AND THE PAWN", "#f2e6c8", "#2a1a12", 8.0))
    b.box([28.0, y + 8.6, -61.12], [22.0, 1.8, 0.12], "#f2e6c8", r=[0.0, math.pi, 0.0], collide=False,
          decal=sign_decal("GO BACK INTO THE SAME BOX", "#f2e6c8", "#2a1a12", 8.0))
    b.box([0.0, y + 5.0, -76.88], [7.0, 1.4, 0.12], "#f2e6c8", collide=False, decal=sign_decal("RESERVED", "#f2e6c8", SCARLET_DARK, 5.0))
    # ... and the scarlet pawn nobody can account for, behind the white rook
    stamp(b, chessman("pawn", 2.6, 1.7, (SCARLET, SCARLET_DARK, GILT), snow=False), -6.7, -75.6, y + 0.3, 0)
    for px in range(-46, 47, 13):
        lamp_strip(b, px, -64.6, UNDER, "#fff2d8", "x", 4.0)
    # ================================================ the counts' crypt
    for z in (-33.0, -27.0, -21.0):
        bx(b, -76.4, -69.4, y, y + 2.6, z - 1.7, z + 1.7, "#e5d6b6")
        bx(b, -76.6, -69.2, y + 2.6, y + 3.0, z - 1.9, z + 1.9, "#fff6e2")
        _lying(b, "king", ("#f6f0e0", "#d8ccb0", GILT), -72.8, y + 3.0, z, -1, 0.26)
        for dz in (-1.2, 1.2):
            b.cyl([-68.2, y + 0.9, z + dz], [0.4, 1.8, 0.4], "#fff6e2", collide=False)
            wicks.append((-68.2, y + 1.8, z + dz))
    for dx, c in ((0.0, SCARLET), (0.3, YEW)):
        b.box([-70.2 + dx, y + 3.12, -27.9], [0.34, 0.24, 0.34], c, collide=False)
    for z in (-30.0, -24.0):
        bx(b, -64.6, -63.4, y, UNDER, z - 0.6, z + 0.6, "#e5d6b6")
        bx(b, -64.8, -63.2, UNDER - 1.0, UNDER, z - 0.9, z + 0.9, GILT, material="metal")
    lamp_strip(b, -66.6, -27.0, UNDER, "#ffe8b8", "z", 5.0)
    # ================================================ the wine cellar
    for z in (-31.4, -23.4, -15.4, -7.4):
        books(b, 69.6, 76.7, y, y + 7.4, z - 0.8, z + 0.8, "z+", "#5a3a26", "chess_wine")
        for k in range(2):
            u = 69.6 + 7.1 * (k + 0.5) / 2.0
            for j in range(2):
                b.box([u, y + 0.3 + 3.55 * (j + 0.5), z - 0.85], [3.3, 3.4, 0.1], "#5a3a26", r=[0.0, math.pi, 0.0], collide=False,
                      decal="chess_wine")
    for x, z in ((66.0, -34.0), (75.0, -35.0), (75.0, -1.4), (72.2, -1.4), (66.2, -11.4)):
        prop(b, "wine_barrel", x, z, y)
    b.cyl([69.0, y + 0.8, -19.4], [0.5, 1.6, 0.5], SCARLET, material="glass", collide=False)
    for z in (-27.0, -18.0, -9.0):
        bx(b, 63.4, 64.6, y, UNDER, z - 0.6, z + 0.6, "#8a4a3a")
        bx(b, 63.2, 64.8, UNDER - 0.9, UNDER, z - 0.9, z + 0.9, "#c4a48a")
    for z in (-27.4, -19.4, -11.4, -3.4):
        lamp_strip(b, 72.0, z, UNDER, WARM, "x", 3.4)
    # ================================================ the ways out, under the ice
    for s, tile, wall in ((-1, "#dfe6f2", "#eef1f7"), (1, "#4a4458", "#77708a")):
        r = (*span(s, *OUT_X), TOWER, OUT_Z[2])
        for x, d in ((r[0], 1.0), (r[1], -1.0)):
            for z0, z1, top in ((TOWER + 0.02, 90.0, ICE - 0.5), (90.0, 106.4, -1.6)):
                bx(b, x + d * 0.02, x + d * 0.08, UG, UG + 3.0, z0, z1, tile, collide=False)
                bx(b, x + d * 0.02, x + d * 0.08, UG + 3.0, top, z0, z1, wall, collide=False)
                bx(b, x + d * 0.02, x + d * 0.14, UG + 3.0, UG + 3.2, z0, z1, mix(tile, "#ffffff", 0.3), collide=False)
        tiled(b, (r[0], r[1], TOWER, OUT_Z[1]), UG, "#e4e8f0" if s < 0 else "#8a869a", "chess_check", 6.0)
        for z in (93.0, 100.0):
            lamp_strip(b, s * 59.0, z, -1.6, "#e8f6ff" if s < 0 else WARM, "z", 3.0)
        for k in range(7):
            b.add("icicle", [s * (56.8 + (k * 37 % 47) / 10.0), ICE - 0.9, 81.2 + k * 1.24], [0.5, 1.0 + 0.3 * (k % 3), 0.5], "#d8f2ff",
                  r=[math.pi, 0.0, 0.0], collide=False, material="glass", alpha=0.8)
    return wicks


# ================================================================ the grounds
def pine(b: ArenaArea, x: float, z: float, y: float, h: float, seed: int = 0) -> None:
    """A fir in steps, snow on every one of them."""
    b.box([x, y + h * 0.08, z], [h * 0.09, h * 0.16, h * 0.09], "#5a3e28")
    n = 5
    for k in range(n):
        w = h * (0.52 - 0.09 * k)
        y0 = y + h * (0.13 + 0.165 * k)
        c = (YEW, YEW_DARK, "#2a6048")[(k + seed) % 3]
        b.box([x, y0 + h * 0.07, z], [w, h * 0.14, w], c)
        b.box([x, y0 + h * 0.1535, z], [w * 0.86, h * 0.027, w * 0.86], SNOW)
    b.box([x, y + h * 0.98, z], [h * 0.07, h * 0.08, h * 0.07], YEW)


def hedge(b: ArenaArea, x0: float, x1: float, z0: float, z1: float, y: float, h: float, snow: float = 0.4, dark: bool = False) -> None:
    bx(b, x0, x1, y, y + h, z0, z1, YEW_DARK if dark else YEW)
    bx(b, x0 - 0.12, x1 + 0.12, y + h, y + h + snow, z0 - 0.12, z1 + 0.12, SNOW)


def pawn_lamp(b: ArenaArea, x: float, z: float, y: float, h: float = 6.0, men: Sequence[str] = BLACK_MEN) -> None:
    """A garden lamp that is a pawn with a lit head."""
    parts = chessman("pawn", h, h * 0.42, men, snow=False)[:-1]
    stamp(b, parts, x, z, y)
    b.sphere([x, y + h * 0.82, z], [h * 0.26, h * 0.3, h * 0.26], WARM, material="neon")


def _maze_walls() -> List[Tuple[float, float, float, float]]:
    """The maze's hedges: every cell joined up (a walk of a fixed seed), then
    a few gaps more so that there is always another way."""
    rng = random.Random(1909)
    x0, _x1, z0, _z1 = MAZE
    cols, rows, cell, half = 6, 5, 8.0, 0.8
    shut = {(3, 1), (3, 2)}                                # the stair is in there
    opened = set()
    seen, stack = {(3, 3)}, [(3, 3)]
    while stack:
        c, r = stack[-1]
        near = [(c + dc, r + dr) for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1))
                if 0 <= c + dc < cols and 0 <= r + dr < rows and (c + dc, r + dr) not in seen and (c + dc, r + dr) not in shut]
        if not near:
            stack.pop()
            continue
        nxt = rng.choice(near)
        opened.add(frozenset(((c, r), nxt)))
        seen.add(nxt)
        stack.append(nxt)
    spare = [frozenset(((c, r), (c + dc, r + dr))) for c in range(cols) for r in range(rows) for dc, dr in ((1, 0), (0, 1))
             if c + dc < cols and r + dr < rows and not {(c, r), (c + dc, r + dr)} & shut]
    spare = [e for e in spare if e not in opened]
    rng.shuffle(spare)
    opened.update(spare[:6])
    gates = {("z", 0, 5), ("x", 6, 3), ("x", 0, 1), ("z", 5, 1)}        # (line, its number, along it)
    out = []
    for i in range(cols + 1):                              # lines along z
        x = x0 + i * cell
        for r in range(rows):
            if 0 < i < cols and frozenset(((i - 1, r), (i, r))) in opened or ("x", i, r) in gates:
                continue
            out.append((x - half, x + half, z0 + r * cell + half, z0 + (r + 1) * cell - half))
    for j in range(rows + 1):                              # lines along x
        z = z0 + j * cell
        for c in range(cols):
            if 0 < j < rows and frozenset(((c, j - 1), (c, j))) in opened or ("z", j, c) in gates:
                continue
            out.append((x0 + c * cell + half, x0 + (c + 1) * cell - half, z - half, z + half))
    for i in range(cols + 1):                              # the corner posts
        for j in range(rows + 1):
            x, z = x0 + i * cell, z0 + j * cell
            out.append((x - half, x + half, z - half, z + half))
    return out


def _garden(b: ArenaArea) -> None:
    # ---- the bridge: its deck, its parapets, a knight either side of its foot
    x0, x1, z0, z1 = BRIDGE
    bx(b, x0, x1, ICE - 2.2, GF, z0, 87.0, "#c4c8d6", studs=True)
    bx(b, x0, x1, ICE - 2.2, 1.0, 87.0, 88.5, "#b4b9ca")
    bx(b, x0, x1, ICE - 2.2, 0.5, 88.5, z1, "#a4aabe")
    for s in (-1, 1):
        bx(b, s * 7.0, s * 7.7, ICE - 2.2, GF, z0, z1, "#a4aabe")
        balustrade(b, "z", s * 7.35, z0 + 0.7, z1 - 1.6, GF, "#dfe3ec", SILVER)
        for z in (76.6, 83.0):
            # the arches, blind, down to the ice
            bx(b, s * 7.7, s * 7.76, ICE, ICE + 3.0, z - 1.8, z + 1.8, "#3a4664", collide=False)
            bx(b, s * 7.7, s * 7.76, ICE + 3.0, ICE + 3.8, z - 1.2, z + 1.2, "#3a4664", collide=False)
        for z in (z0 + 1.4, 80.0, z1 - 2.6):
            b.box([s * 7.35, GF + 3.6, z], [1.5, 0.8, 1.5], SILVER, material="metal")
            b.sphere([s * 7.35, GF + 4.6, z], [1.4, 1.4, 1.4], WARM, material="neon")
        men = WHITE_MEN if s < 0 else BLACK_MEN
        b.box([s * 11.6, 1.4, 93.4], [6.4, 2.8, 6.4], "#c4c8d6")
        b.box([s * 11.6, 3.0, 93.4], [6.8, 0.4, 6.8], SILVER, material="metal")
        stamp(b, chessman("knight", 11.0, 6.0, men), s * 11.6, 93.4, 3.2, 0)
        # steps down onto the ice, both sides of it
        treads(b, "z", 85.4, 90.0, *span(s, 16.0, 23.0), ICE, 0.0, ("#c4c8d6", "#a4aabe"), fill=ICE - 1.0)
        # and from the banks
        treads(b, "x", s * 89.4, s * 94.0, 26.0, 33.0, ICE, 0.0, ("#c4c8d6", "#a4aabe"), fill=ICE - 1.0)
    treads(b, "z", -89.4, -94.0, -4.0, 4.0, ICE, 0.0, ("#c4c8d6", "#a4aabe"), fill=ICE - 1.0)
    # the postern: a landing under the back door and a stair along the wall
    bx(b, -40.6, -32.0, ICE - 0.6, GF, -84.0, -WING, "#c4c8d6")
    treads(b, "x", -25.6, -32.0, -84.0, -WING, ICE, GF, ("#c4c8d6", "#a4aabe"), fill=ICE - 0.6)
    balustrade(b, "x", -83.65, -40.6, -32.0, GF, "#dfe3ec", SILVER)
    balustrade(b, "z", -40.25, -83.3, -WING, GF, "#dfe3ec", SILVER)
    # ---- the Pawn's Walk: eight ranks up the garden, and at the eighth a
    # pawn that got there, wearing its crown
    x0, x1, z0, _z = WALK
    for k in range(8):
        za, zb = z0 + k * 5.5, z0 + (k + 1) * 5.5
        if k:
            bx(b, x0, x1, 0.0, 0.5 * k, za, zb, "#eceaf0" if k % 2 else "#cfd3e0", studs=True)
        for s in (-1, 1):
            bx(b, s * 15.0, s * 16.4, 0.0, 0.5 * k + 1.0, za, zb, "#c4c8d6")
            bx(b, s * 14.9, s * 16.5, 0.5 * k + 1.0, 0.5 * k + 1.3, za, zb, SNOW)
        printed(b, [-13.4, 0.5 * k + 0.05, za + 1.5], [1.9, 0.07, 1.9], WALNUT_DARK,
                sign_decal(str(k + 1), WALNUT_DARK, "#f2cc62"), collide=False)
    y = 3.5
    b.box([0.0, y + 1.0, 134.6], [7.0, 2.0, 5.6], "#c4c8d6")
    b.box([0.0, y + 2.2, 134.6], [7.4, 0.4, 6.0], SILVER, material="metal")
    stamp(b, chessman("pawn", 11.0, 6.6, WHITE_MEN, snow=False), 0.0, 134.6, y + 2.4, 2)
    b.cyl([0.0, y + 13.2, 134.6], [3.0, 0.9, 3.0], GILT, material="metal")
    for k in range(8):
        a = k * math.pi / 4.0
        b.box([math.cos(a) * 1.25, y + 14.1, 134.6 + math.sin(a) * 1.25], [0.55, 1.1, 0.55], GILT, material="metal", collide=False)
        if k % 2 == 0:
            b.box([math.cos(a) * 1.25, y + 14.85, 134.6 + math.sin(a) * 1.25], [0.4, 0.4, 0.4], SCARLET if k == 2 else SILVER, collide=False,
                  material="metal")
    # the fountain, frozen in the middle of a splash
    y = 0.5 * 3
    for x0, x1, za, zb in ((-5.0, 5.0, 110.7, 111.7), (-5.0, 5.0, 115.7, 116.7), (-5.0, -4.0, 111.7, 115.7), (4.0, 5.0, 111.7, 115.7)):
        bx(b, x0, x1, 0.4, y + 2.2, za, zb, "#dfe3ec")
        bx(b, x0 - 0.1, x1 + 0.1, y + 2.2, y + 2.5, za - 0.1, zb + 0.1, SNOW)
    bx(b, -4.0, 4.0, 0.4, y + 1.6, 111.7, 115.7, "#bfe6f8")
    b.cyl([0.0, y + 3.6, 113.7], [1.4, 4.0, 1.4], "#dfe3ec")
    b.cyl([0.0, y + 5.7, 113.7], [4.0, 0.5, 4.0], "#dfe3ec")
    for k in range(10):
        a = k * math.pi / 5.0
        for u, h in ((0.5, 3.4), (1.0, 2.7), (1.45, 1.8), (1.75, 0.9)):
            b.box([math.cos(a) * u, y + 6.0 + h / 2.0, 113.7 + math.sin(a) * u], [0.34, h, 0.34], "#dff4ff", material="glass", alpha=0.75,
                  collide=False)
    b.box([0.0, y + 7.8, 113.7], [0.7, 4.2, 0.7], "#eefaff", material="glass", alpha=0.8, collide=False)
    # ---- the topiary: two sides in yew, across the Walk from each other
    for s in (-1, 1):
        for k, (kind, h, w) in enumerate((("rook", 9.4, 6.2), ("knight", 10.6, 6.4), ("bishop", 12.0, 6.0), ("queen", 14.0, 6.4),
                                          ("king", 16.0, 6.6))):
            x, z = s * (24.6 + (k % 2) * 6.4), 98.6 + k * 8.6
            bx(b, x - 3.9, x + 3.9, 0.0, 0.7, z - 3.9, z + 3.9, "#c4c8d6")
            bx(b, x - 3.5, x + 3.5, 0.7, 0.8, z - 3.5, z + 3.5, SNOW, collide=False)
            stamp(b, chessman(kind, h, w, YEW_MEN), x, z, 0.7, 3 if s > 0 else 1)
        for z in (103.0, 120.0, 131.0):
            pawn_lamp(b, s * 18.2, z, 0.0, 5.6, WHITE_MEN if s < 0 else BLACK_MEN)
        stamp(b, fx.bench(5.0, "#8a5a3a", "#5a6072"), s * 34.8, 111.0, 0.0, 3 if s > 0 else 1)
        bx(b, s * 34.0, s * 35.6, 1.9, 2.05, 108.7, 113.3, SNOW, collide=False)
    # ---- the maze, and in the middle of it the late count
    for x0, x1, z0, z1 in _maze_walls():
        hedge(b, x0, x1, z0, z1, 0.0, 7.2)
    cx = -59.0
    for x in (-62.6, -56.0 + 0.6):
        bx(b, x - 0.6, x + 0.6, 0.0, 2.0, 103.4, 116.5, "#dfe3ec")
        bx(b, x - 0.7, x + 0.7, 2.0, 2.4, 103.3, 116.6, SNOW)
    bx(b, cx - 3.0, cx + 3.0, 0.0, 2.0, 103.4, 106.4, "#dfe3ec")
    bx(b, cx - 3.6, cx + 3.6, 0.0, 12.0, 102.9, 103.4 + 0.5, "#c4c8d6")
    bx(b, cx - 2.6, cx + 2.6, 12.0, 13.2, 102.95, 103.85, "#c4c8d6")
    b.box([cx, 13.35, 103.4], [5.6, 0.3, 1.3], SNOW, collide=False)
    b.box([cx, 8.0, 103.98], [6.2, 5.0, 0.12], "#e8ebf2", collide=False,
          decal=sign_decal("HERE LIES THE PREVIOUS COUNT: MATE IN TWO", "#e8ebf2", "#2a2632", 1.24))
    stamp(b, chessman("king", 5.2, 2.0, BLACK_MEN), cx, 104.9, 2.0, 0)
    b.box([cx + 1.9, 2.3, 105.4], [0.7, 0.5, 0.7], SCARLET, collide=False)
    # the lid of his tomb, slid aside against the hedge
    bx(b, -62.0, -61.4, 2.4, 6.4, 107.4, 114.6, "#e8ebf2")
    for z in (120.4, 124.8):
        pawn_lamp(b, -61.2 if z < 122 else -56.8, z, 0.0, 5.0, WHITE_MEN)


def _stables(b: ArenaArea) -> None:
    """An L, two squares and one: half-timbered, a loose box to a horse."""
    lime, beam = "#fff6e2", "#3a2a20"
    a, c = STABLE_A, STABLE_B
    top = 10.0
    w = Walls(beam, beam)
    w.proud = 0.1
    w.trim_from_door = True
    t = 1.0
    door = lambda p, q, h=8.2: (p, q, 0.0, h, "door")                                       # noqa: E731
    w.add("x", a[2] + t / 2, a[0], c[0], 0.0, top, lime, [door(45.0, 52.0), door(60.0, 67.0)], t=t, out=-1)
    w.add("x", a[3] - t / 2, a[0], a[1], 0.0, top, lime, [(m - 1.5, m + 1.5, 4.4, 7.4, "win") for m in (48.0, 57.0, 66.0, 75.0)], t=t, out=1)
    w.add("z", a[0] + t / 2, a[2] + t, a[3] - t, 0.0, top, lime, [door(123.0, 129.0)], t=t, out=-1)
    w.add("z", a[1] - t / 2, c[2] + t, a[3] - t, 0.0, top, lime, [(m - 1.5, m + 1.5, 4.4, 7.4, "win") for m in (103.0, 112.0)], t=t, out=1)
    w.add("x", c[2] + t / 2, c[0], c[1], 0.0, top, lime, [door(74.0, 80.0)], t=t, out=-1)
    w.add("z", c[0] + t / 2, c[2] + t, a[2] + t, 0.0, top, lime, [door(104.0, 110.0)], t=t, out=-1)
    w.build(b)
    # the timbers on its outside
    for u in (42.0, 56.0, 69.6):
        bx(b, u - 0.5, u + 0.5, 0.0, top, a[2] - 0.2, a[2], beam)
    for u0, u1 in ((40.4, 44.4), (52.6, 59.4), (67.6, 71.6)):
        bx(b, u0, u1, 5.6, 6.3, a[2] - 0.16, a[2], beam)
    for z in (99.6, 112.6, 118.6):
        bx(b, c[0] - 0.2, c[0], 0.0, top, z - 0.5, z + 0.5, beam)
    for x in (40.6, 43.8, 52.5, 61.5, 70.5, 79.0, 87.4):
        bx(b, x - 0.4, x + 0.4, 0.0, top, a[3], a[3] + 0.2, beam)
    # floors of cobble, straw in the boxes
    tiled(b, (a[0] + t, a[1] - t, a[2] + t, a[3] - t), 0.0, "#b8b4b0", "chess_cobble", 8.0)
    tiled(b, (c[0] + t, c[1] - t, c[2] + t, a[2] + t), 0.0, "#b8b4b0", "chess_cobble", 8.0)
    wood = "#8a5a34"
    for k in range(5):
        x = a[0] + t + 0.2 + k * 7.6
        bx(b, x, x + 0.4, 0.0, 6.4, 129.8, a[3] - t, wood)
        if k < 4:
            covering(b, (x + 0.4, x + 7.6, 129.8, a[3] - t), 0.05, "#e8c86a", "ea_straw")
            bx(b, x + 0.4, x + 1.6, 0.0, 4.2, 129.6, 130.0, wood)
            bx(b, x + 6.4, x + 7.6, 0.0, 4.2, 129.6, 130.0, wood)
            bx(b, x + 1.6, x + 6.4, 2.6, 3.0, 129.65, 129.95, "#c4c8d6", material="metal")
            b.box([x + 4.0, 7.3, 129.6], [3.4, 0.9, 0.14], "#f2e6c8", r=[0.0, math.pi, 0.0],
                  decal=sign_decal(("G1", "B8", "B1", "G8")[k], "#f2e6c8", "#2a1a12", 3.4), collide=False)
            bx(b, x + 0.4, x + 7.6, 6.4, 6.9, 129.6, 130.0, beam)
            bx(b, x + 0.4, x + 7.6, 6.9, 7.74, 129.72, 129.88, wood)
    for k in range(3):
        z = c[2] + t + 1.0 + k * 7.0
        bx(b, 80.4, c[1] - t, 0.0, 6.4, z, z + 0.4, wood)
        if k < 2:
            covering(b, (80.4, c[1] - t, z + 0.4, z + 7.0), 0.05, "#e8c86a", "ea_straw")
            bx(b, 80.2, 80.6, 0.0, 4.2, z + 0.4, z + 1.5, wood)
            bx(b, 80.2, 80.6, 0.0, 4.2, z + 5.9, z + 7.0, wood)
            bx(b, 80.25, 80.55, 2.6, 3.0, z + 1.5, z + 5.9, "#c4c8d6", material="metal")
    # tack, hay, a bucket or two
    for key, x, z in (("hay_bale", 74.6, 134.4), ("hay_bale", 77.8, 134.4), ("hay_bale", 76.2, 134.4), ("milk_pail", 70.6, 128.8),
                      ("seed_sack", 84.8, 134.0), ("seed_sack", 82.6, 134.6), ("lantern", 43.0, 128.6)):
        prop(b, key, x, z, 2.0 if (key, x) == ("hay_bale", 76.2) else 0.0)
    wall_pic(b, "x+", a[1] - t, 128.0, 5.6, 5.0, 5.0, "chess_harness", frame=beam)
    # the roofs: stepped, thatch-dark, snow on every step
    for k in range(5):
        inset = k * 1.7
        y0 = top + k * 1.3
        bx(b, a[0] - 0.8, a[1] + 0.8, y0, y0 + 1.3, a[2] - 0.8 + inset, a[3] + 0.8 - inset, "#6a5a4a" if k % 2 else "#5c4d40")
        bx(b, a[0] - 0.9, a[1] + 0.9, y0 + 1.3, y0 + 1.5, a[2] - 0.7 + inset, a[2] - 0.8 + inset + 1.7, SNOW)
        bx(b, a[0] - 0.9, a[1] + 0.9, y0 + 1.3, y0 + 1.5, a[3] + 0.8 - inset - 1.7, a[3] + 0.7 - inset, SNOW)
        zz = a[2] - 0.8 + inset
        bx(b, c[0] - 0.8 + inset, c[1] + 0.8 - inset, y0, y0 + 1.3, c[2] - 0.8, zz, "#6a5a4a" if k % 2 else "#5c4d40")
        bx(b, c[0] - 0.7 + inset, c[0] - 0.8 + inset + 1.7, y0 + 1.3, y0 + 1.5, c[2] - 0.9, zz, SNOW)
        bx(b, c[1] + 0.8 - inset - 1.7, c[1] + 0.7 - inset, y0 + 1.3, y0 + 1.5, c[2] - 0.9, zz, SNOW)
    # the hay shed over the way up from the tunnel
    for x in (54.4, 63.6):
        for z in (105.6, 111.0, 117.4):
            bx(b, x - 0.3, x + 0.3, 0.0, 9.0, z - 0.3, z + 0.3, beam)
    bx(b, 53.4, 64.6, 9.0, 9.6, 104.6, 118.4, "#6a5a4a")
    bx(b, 53.3, 64.7, 9.6, 9.9, 104.5, 118.5, SNOW)
    for x in (55.4, 62.6):
        bx(b, x - 0.6, x + 0.6, 0.0, 2.4, 105.4, 116.5, wood)
    bx(b, 56.0, 62.0, 0.0, 2.4, 105.4, 106.4, wood)
    for k in range(3):
        prop(b, "hay_bale", 66.6, 106.4 + k * 2.3, 0.0)
    prop(b, "hay_bale", 66.6, 107.6, 2.0)
    # the yard: a trough, the sleigh, its cobbles under the snow
    bx(b, 42.0, 48.0, 0.0, 2.0, 108.0, 110.4, "#a4aabe")
    bx(b, 42.4, 47.6, 2.0, 2.04, 108.4, 110.0, "#bfe6f8", collide=False)
    _sleigh(b, 48.0, 101.6)


def _sleigh(b: ArenaArea, x: float, z: float) -> None:
    for sz in (-1, 1):
        bx(b, x - 4.0, x + 4.4, 0.3, 0.6, z + sz * 1.7 - 0.15, z + sz * 1.7 + 0.15, GILT, material="metal")
        bx(b, x + 4.4, x + 4.8, 0.3, 2.6, z + sz * 1.7 - 0.15, z + sz * 1.7 + 0.15, GILT, material="metal")
        for dx in (-2.6, 1.4):
            bx(b, x + dx - 0.15, x + dx + 0.15, 0.6, 1.6, z + sz * 1.7 - 0.15, z + sz * 1.7 + 0.15, GILT, material="metal")
    bx(b, x - 3.2, x + 2.6, 1.6, 2.1, z - 2.0, z + 2.0, "#f2f6fd")
    bx(b, x - 3.8, x - 3.2, 1.6, 6.0, z - 2.0, z + 2.0, "#f2f6fd")
    bx(b, x + 2.6, x + 3.2, 1.6, 4.2, z - 2.0, z + 2.0, "#f2f6fd")
    for sz in (-1, 1):
        bx(b, x - 3.2, x + 0.4, 2.1, 4.2, z + sz * 1.9 - 0.15, z + sz * 1.9 + 0.15, "#f2f6fd")
    bx(b, x - 3.1, x - 1.2, 2.1, 3.4, z - 1.7, z + 1.7, SCARLET)
    bx(b, x - 3.15, x - 2.7, 3.4, 5.4, z - 1.7, z + 1.7, SCARLET)


def _grounds(b: ArenaArea) -> None:
    """The banks round the moat, the boundary hedge, the drifts."""
    for s in (-1, 1):
        for k, z in enumerate((-86.0, -70.0, -52.0, -34.0, -16.0, 2.0, 16.0, 46.0, 62.0, 80.0)):
            pine(b, s * (98.6 + (k % 2) * 0.8), z, 0.0, 13.0 + (k * 5 % 4) * 1.4, k)
        for z in (-60.0, -24.0, 40.0, 72.0):
            pawn_lamp(b, s * 96.4, z, 0.0, 5.6, WHITE_MEN if s < 0 else BLACK_MEN)
    for k, x in enumerate((-80.0, -64.0, -48.0, -30.0, -14.0, 14.0, 30.0, 48.0, 64.0, 80.0)):
        pine(b, x, -98.8 - (k % 2) * 0.8, 0.0, 13.0 + (k * 3 % 4) * 1.4, k)
    for x in (-39.0, 39.0):
        stamp(b, fx.bench(5.0, "#8a5a3a", "#5a6072"), x, -96.6, 0.0, 0)
    # the corners of the garden
    for k, (x, z) in enumerate(((-96.0, 96.0), (-94.6, 112.0), (-96.0, 128.0), (-90.0, 137.0), (-70.0, 137.4), (-46.0, 137.2), (-34.0, 137.0),
                                (34.4, 137.0), (36.6, 122.0), (94.6, 98.0), (96.0, 114.0), (94.8, 131.0))):
        pine(b, x, z, 0.0, 12.0 + (k * 7 % 5) * 1.3, k)
    # drifts, in low steps, against whatever stops the wind
    for x, z, w, d in ((-90.0, 88.4 + 3.4, 9.0, 3.0), (30.0, 92.2, 8.0, 2.6), (84.0, 93.0, 9.0, 3.4), (-34.0, 92.0, 7.0, 2.6), (98.0, 30.0, 6.0, 5.0),
                       (-98.0, 30.0, 6.0, 4.0), (36.0, 98.0, 5.0, 6.0), (0.0, -99.0, 9.0, 4.0), (70.0, 94.0, 7.0, 3.0)):
        for k in range(3):
            bx(b, x - w / 2 + k * 0.9, x + w / 2 - k * 1.1, 0.0, 0.35 * (k + 1), z - d / 2 + k * 0.5, z + d / 2 - k * 0.45, SNOW)
    # ---- the edge: a clipped yew wall in three steps, snow on it, and (out of
    # reach of any jump) nothing but air you cannot get through
    n, e, w, s_ = -BANK, BANK, -BANK, 140.0
    for x0, x1, z0, z1 in ((w - 16.0, w, n - 16.0, s_ + 16.0), (e, e + 16.0, n - 16.0, s_ + 16.0), (w, e, n - 16.0, n), (w, e, s_, s_ + 16.0)):
        bx(b, x0, x1, 0.0, 12.0, z0, z1, YEW_DARK)
        bx(b, x0, x1, 12.0, 12.6, z0, z1, SNOW)
        bx(b, x0, x1, 12.6, 72.0, z0, z1, "#ffffff", alpha=0.0)
    for k in range(17):
        u = -96.0 + k * 12.0
        for z, out in ((n, 1), (s_, -1)):
            if out < 0 and abs(u) < 8.0:
                continue
            bx(b, u - 1.6, u + 1.6, 0.0, 13.4, z, z + out * 0.9, YEW)
            bx(b, u - 1.7, u + 1.7, 13.4, 13.8, z - out * 0.4, z + out * 1.0, SNOW)
    for k in range(20):
        u = -96.0 + k * 12.0
        for x, out in ((w, 1), (e, -1)):
            bx(b, x, x + out * 0.9, 0.0, 13.4, u - 1.6, u + 1.6, YEW)
            bx(b, x - out * 0.4, x + out * 1.0, 13.4, 13.8, u - 1.7, u + 1.7, SNOW)
    # the gates at the end of the Walk
    for x in (-6.4, 6.4):
        bx(b, x - 1.4, x + 1.4, 0.0, 15.0, 138.6, 140.0, "#c4c8d6")
        bx(b, x - 1.7, x + 1.7, 15.0, 15.8, 138.3, 140.2, SNOW)
    bx(b, -5.0, 5.0, 0.0, 12.4, 139.5, 140.0, "#2a2632")
    for k in range(9):
        bx(b, -4.6 + k * 1.15 - 0.12, -4.6 + k * 1.15 + 0.12, 4.0, 12.6, 139.3, 139.5, GILT, collide=False, material="metal")


def _country(b: ArenaArea) -> None:
    """The country beyond the hedge, ruled off in squares like everything the
    count owned: snowfields and ploughland, firs planted in ranks, vineyards,
    a frozen river -- climbing away to round white hills."""
    rng = random.Random(64)
    cell, reach, river = 60.0, 7, 5
    inner = (-118.0, 118.0, -118.0, 156.0)

    def scene(kind: str, p: Sequence[float], size: Sequence[float], colour: str, **kw: Any) -> None:
        b.add(kind, p, size, colour, collide=False, **kw)

    def fir(x: float, y: float, z: float, t: float, tone: str) -> None:
        scene("cone", [x, y + t * 0.5, z], [t * 0.52, t, t * 0.52], tone)
        scene("cone", [x, y + t * 0.79, z], [t * 0.26, t * 0.46, t * 0.26], "#f4f8ff")

    for i in range(-reach, reach + 1):
        for j in range(-reach, reach + 1):
            x, z = i * cell, j * cell + MID
            x0, x1, z0, z1 = x - cell / 2, x + cell / 2, z - cell / 2, z + cell / 2
            far = max(abs(x) - 118.0, abs(z - MID) - 137.0, 0.0)
            h = 1.0 + (far / 62.0) ** 1.5 * 4.4 + (math.sin(i * 1.7 + j * 0.9) + math.sin(j * 1.3 - i * 0.6)) * (0.8 + far * 0.012)
            h = max(0.5, round(h * 2.0) / 2.0)
            dark, wet = (i + j) % 2 == 0, j == river
            if wet:
                h = 0.5
            pieces = [q for q in carve((x0, x1, z0, z1), [inner]) if q[1] - q[0] > 0.5 and q[3] - q[2] > 0.5]
            for q in pieces:
                bx(b, q[0], q[1], -30.0, h, q[2], q[3], "#a9d4f0" if wet else ("#c3cfea" if dark else "#fbfcff"), collide=False)
            if wet or not dark or not pieces:
                if pieces and not dark and not wet and far < 190.0 and (i * 3 + j) % 6 == 1:
                    for k in range(4):                     # poplars along a field's edge
                        u = x0 + 8.0 + k * 14.0
                        if not (inner[0] - 6.0 < u < inner[1] + 6.0 and inner[2] - 6.0 < z0 + 4.0 < inner[3] + 6.0):
                            scene("cone", [u, h + 11.0, z0 + 4.0], [4.6, 22.0, 4.6], "#7c8fae")
                continue
            tone = ("#2c6a58", "#367a62", "#24604f")[(i * 5 + j * 3) % 3]
            sort = (i * 7 + j * 11) % 5
            if sort == 2 and far < 200.0:                  # a vineyard, in rows
                for k in range(7):
                    u = z0 + 7.0 + k * 7.6
                    if inner[2] - 2.0 < u < inner[3] + 2.0 and x1 > inner[0] and x0 < inner[1]:
                        continue
                    bx(b, x0 + 5.0, x1 - 5.0, h, h + 3.0, u - 0.7, u + 0.7, "#8a6a5a", collide=False)
                    bx(b, x0 + 5.0, x1 - 5.0, h + 3.0, h + 3.6, u - 0.8, u + 0.8, "#ffffff", collide=False)
                continue
            n = 3 if far < 70.0 else 2
            for a in range(n):
                for c in range(n):
                    if n == 2 and far > 130.0 and a != c:
                        continue
                    px, pz = x0 + cell * (a + 0.5) / n + rng.uniform(-3, 3), z0 + cell * (c + 0.5) / n + rng.uniform(-3, 3)
                    if inner[0] - 9.0 < px < inner[1] + 9.0 and inner[2] - 9.0 < pz < inner[3] + 9.0:
                        continue
                    fir(px, h, pz, rng.uniform(20.0, 31.0) * (1.0 if n == 3 else 1.3 if far < 130.0 else 1.8), tone)
    # a village across the river, its church; a windmill; the viaduct to Blois
    vx, vz = -214.0, 3 * cell + MID
    for k in range(9):
        x, z = vx + (k % 3) * 15.0 - 15.0 + (k // 3) * 2.0, vz + (k // 3) * 14.0 - 14.0
        bx(b, x - 4.6, x + 4.6, 0.0, 18.0, z - 3.8, z + 3.8, ("#f0c8b4", "#fbe8c4", "#d8d0ec")[k % 3], collide=False)
        for side in (-1, 1):
            b.box([x, 20.6, z + side * 2.3], [10.2, 0.9, 6.4], "#ffffff", r=[side * 0.72, 0.0, 0.0], collide=False)
        bx(b, x + 2.0, x + 3.2, 18.0, 25.4, z - 0.6, z + 0.6, "#a86a58", collide=False)
    bx(b, vx + 24.0, vx + 32.0, 0.0, 36.0, vz - 4.0, vz + 4.0, "#e4dcec", collide=False)
    scene("cone", [vx + 28.0, 50.0, vz], [11.0, 28.0, 11.0], "#56709c")
    scene("sph", [vx + 28.0, 64.6, vz], [1.8, 1.8, 1.8], GILT, material="metal")
    mx, mz = 196.0, 176.0
    scene("cyl", [mx, 14.0, mz], [12.0, 28.0, 12.0], "#fbf2e6")
    scene("cone", [mx, 32.0, mz], [13.6, 9.0, 13.6], SCARLET)
    for turn in (0.3, 0.3 + math.pi / 2.0):
        b.box([mx - 7.0, 27.0, mz - 2.0], [1.0, 40.0, 3.0], "#9a7664", r=[turn, 0.3, 0.0], collide=False)
    bx(b, -460.0, 460.0, 58.6, 62.0, -333.0, -327.0, "#d9cfe0", collide=False)
    bx(b, -460.0, 460.0, 62.0, 63.4, -333.4, -332.6, "#ffffff", collide=False)
    bx(b, -460.0, 460.0, 62.0, 63.4, -327.4, -326.6, "#ffffff", collide=False)
    for k in range(20):
        x = -437.0 + k * 46.0
        bx(b, x - 3.2, x + 3.2, 0.0, 58.6, -332.0, -328.0, "#c6bcd2", collide=False)
        bx(b, x - 8.0, x + 8.0, 53.0, 58.6, -331.6, -328.4, "#cfc5da", collide=False)
    # a neighbour's chateau on its hill, all turrets
    cx, cz, cy = 262.0, -236.0, 30.0
    bx(b, cx - 34.0, cx + 34.0, 0.0, cy + 26.0, cz - 12.0, cz + 12.0, "#f6ecf4", collide=False)
    bx(b, cx - 30.0, cx + 30.0, cy + 26.0, cy + 36.0, cz - 8.0, cz + 8.0, "#6a80ae", collide=False)
    for u, r, t in ((-36.0, 9.0, 34.0), (36.0, 9.0, 34.0), (-13.0, 7.0, 46.0), (13.0, 7.0, 46.0), (0.0, 8.0, 56.0)):
        scene("cyl", [cx + u, (cy + t) / 2.0, cz + 8.0], [r * 2.0, cy + t, r * 2.0], "#fbf2f6")
        scene("cone", [cx + u, cy + t + 11.0, cz + 8.0], [r * 2.3, 22.0, r * 2.3], "#5a72a6")
    for k in range(18):
        a = k * math.tau / 18.0 + 0.1
        w, h = 210.0 + (k * 37 % 5) * 34.0, 60.0 + (k * 53 % 7) * 14.0
        x, z = math.cos(a) * 560.0, math.sin(a) * 560.0 + MID
        scene("sph", [x, 0.0, z], [w, h * 2.0, w * 0.8], "#c5d3f0" if k % 2 else "#d5dff5")
        if k % 2 == 0:
            scene("sph", [x * 1.13, 0.0, (z - MID) * 1.13 + MID], [w * 0.9, h * 3.0, w * 0.7], "#eef3ff")


# ================================================================= the light
# A winter morning, the sun low in the south-east: long blue shadows on the
# snow and the Board, panes of sun on the floors indoors.  The engine casts no
# shadows, so the map lays them itself: every solid is swept along the sun's
# way onto each floor, on a grid, and the cells it covers (or, indoors, the
# ones nothing covers) are laid as thin panes of colour.
Box6 = Tuple[float, float, float, float, float, float]
SHADE, SUNLIT = "#1d3f8c", "#ffeeb4"


def _casters(parts: Iterable[Dict[str, Any]], ox: float, oz: float) -> List[Box6]:
    out = []
    for part in parts:
        if part.get("a", 1.0) < 0.999 or part.get("m") == "neon":
            continue
        size, r = list(part["s"]), part.get("r")
        if r:
            turns = r[1] / (math.pi / 2.0)
            if abs(r[0]) > 1e-3 or abs(r[2]) > 1e-3 or abs(turns - round(turns)) > 1e-3:
                continue
            if int(round(turns)) % 2:
                size = [size[2], size[1], size[0]]
        if sorted(size)[1] < 0.4:
            continue                                       # a glazing bar, a wire
        k = {"cyl": 0.86, "sph": 0.8, "cone": 0.55}.get(part["t"], 1.0)
        w, d = size[0] * k / 2.0, size[2] * k / 2.0
        x, y, z = part["p"][0] - ox, part["p"][1], part["p"][2] - oz
        out.append((x - w, x + w, y - size[1] / 2.0, y + size[1] / 2.0, z - d, z + d))
    return out


def _shaded(casters: Sequence[Box6], area: Sequence[float], y: float, cell: float) -> List[bytearray]:
    """Which cells of ``area`` (a floor at ``y``) the sun does not reach."""
    x0, x1, z0, z1 = area
    nx, nz = max(1, int(round((x1 - x0) / cell))), max(1, int(round((z1 - z0) / cell)))
    cx, cz = (x1 - x0) / nx, (z1 - z0) / nz
    kx, kz = SUN[0] / SUN[1], SUN[2] / SUN[1]
    rows = [bytearray(nx) for _ in range(nz)]
    for a0, a1, b0, b1, c0, c1 in casters:
        if b1 <= y + 0.3:
            continue
        u0, u1 = max(b0 - y, 0.0), b1 - y
        if a0 - kx * u1 >= x1 or a1 - kx * u0 <= x0 or c0 - kz * u1 >= z1 or c1 - kz * u0 <= z0:
            continue
        j0 = max(0, int((c0 - kz * u1 - z0) / cz))
        j1 = min(nz - 1, int((c1 - kz * u0 - z0) / cz))
        for j in range(j0, j1 + 1):
            zc = z0 + (j + 0.5) * cz
            ua, ub = max(u0, (c0 - zc) / kz), min(u1, (c1 - zc) / kz)
            if ua > ub:
                continue
            i0 = max(0, int(math.ceil((a0 - kx * ub - x0) / cx - 0.5)))
            i1 = min(nx, int(math.floor((a1 - kx * ua - x0) / cx + 0.5)))
            if i1 > i0:
                rows[j][i0:i1] = b"\x01" * (i1 - i0)
    return rows


def _panes(rows: Sequence[bytearray], want: int, area: Sequence[float]) -> List[Tuple[float, float, float, float]]:
    """The cells that are ``want``, as few rectangles."""
    x0, x1, z0, z1 = area
    nz, nx = len(rows), len(rows[0])
    cx, cz = (x1 - x0) / nx, (z1 - z0) / nz
    out, open_ = [], {}
    for j in range(nz + 1):
        runs = set()
        if j < nz:
            row, i = rows[j], 0
            while i < nx:
                if row[i] == want:
                    k = i
                    while k < nx and row[k] == want:
                        k += 1
                    runs.add((i, k))
                    i = k
                else:
                    i += 1
        for run in [r for r in open_ if r not in runs]:
            out.append((x0 + run[0] * cx, x0 + run[1] * cx, z0 + open_.pop(run) * cz, z0 + j * cz))
        for run in runs:
            open_.setdefault(run, j)
    return out


def _open_floors() -> List[Tuple[Tuple[float, float, float, float], float, float]]:
    """Every floor under the sky: (area, height, cell)."""
    out = []
    for j in range(8):
        x = -BOARD + SQ * j
        area = (x, x + SQ, -BOARD, BOARD)
        out += [(p, RANK_Y[j], 1.0) for p in carve(area, [_well(-1), _well(1)])]
    out += [((-COURT, COURT, -COURT, -BOARD), GF, 1.0), ((-COURT, COURT, BOARD, COURT), GF, 1.0),
            ((-COURT, -BOARD, -BOARD, BOARD), GF, 1.0), ((BOARD, COURT, -BOARD, BOARD), GF, 1.0)]
    towers = [(max(t[0], MOAT[0]), min(t[1], MOAT[1]), t[2], t[3]) for t in TOWERS]
    clear = [(o[0], o[1], TOWER, MOAT[3]) for o in OUTWAYS]
    out += [(p, ICE, 2.0) for p in carve(MOAT, [HOUSE, WATER, BRIDGE] + towers + clear)]
    out += [((-BANK, BANK, -BANK, MOAT[2]), 0.0, 1.6), ((-BANK, MOAT[0], MOAT[2], MOAT[3]), 0.0, 1.6),
            ((MOAT[1], BANK, MOAT[2], MOAT[3]), 0.0, 1.6)]
    stairs = [(o[0], o[1], 106.4, OUT_Z[2]) for o in OUTWAYS]
    out += [(p, 0.0, 1.6) for p in carve((-BANK, BANK, MOAT[3], 140.0), [WALK, STABLE_A, STABLE_B] + stairs)]
    out += [((WALK[0], WALK[1], WALK[2] + 5.5 * k, WALK[2] + 5.5 * (k + 1)), 0.5 * k, 1.1) for k in range(8)]
    out.append(((BRIDGE[0], BRIDGE[1], SOUTH, 87.0), GF, 1.0))
    for s in (-1, 1):
        out.append(((*span(s, COURT + 1.0, WING - 1.0), -COURT, COURT), ROOF, 1.4))
        for sz in (-1, 1):
            hole_a = (*span(s, N0 + LANE, N1), *span(sz, N1 - LANE, N1))
            hole_b = (*span(s, N1 - LANE, N1), *span(sz, N0 + LANE, N1 - LANE))
            out += [(p, TOP, 1.4) for p in carve((*span(s, 53.6, 80.4), *span(sz, 53.6, 80.4)), [hole_a, hole_b])]
    out += [((-COURT, COURT, -WING + 1.0, -COURT - 1.0), ROOF, 1.4), ((GATE_X, COURT, COURT + 1.0, SOUTH - 1.0), F1, 1.2),
            ((-COURT, -GATE_X, 59.0, 66.0), F1, 1.2)]
    return out


def _sunny_floors() -> List[Tuple[Tuple[float, float, float, float], float]]:
    """Every floor the sun can get at through a window."""
    out = [(row[0], row[1]) for row in _room_list() if row[1] in (GF, F1)]
    out += [((-COURT, COURT, -GALLERY + H, -IN0), GF), ((-STAIR_X + H, STAIR_X - H, FOOT_Z, -IN0), F1),
            ((-ARCH_X + H, ARCH_X - H, COURT, SOUTH), GF)]
    return out


def _sunlight(b: ArenaArea) -> None:
    casters = _casters(b.parts[b.start:], b.ox, b.oz)
    walls = [c for c in casters if c[3] > UG + 1.0]
    for area, y, cell in _open_floors():
        for x0, x1, z0, z1 in _panes(_shaded(walls, area, y, cell), 1, area):
            bx(b, x0, x1, y + 0.05, y + 0.09, z0, z1, SHADE, collide=False, alpha=0.34)
    for area, y in _sunny_floors():
        for x0, x1, z0, z1 in _panes(_shaded(walls, area, y, 0.8), 0, area):
            if (x1 - x0) * (z1 - z0) > 0.7:
                bx(b, x0, x1, y + 0.085, y + 0.115, z0, z1, SUNLIT, collide=False, alpha=0.34, material="neon")
    # the pieces that move take their own shadows with them
    floors = _open_floors()[:14]
    still = [_shaded(walls, area, y, cell) for area, y, cell in floors]
    cast: Dict[str, List[List[bytearray]]] = {}
    for key, when in WHEN.items():
        spec = b.dynamics[key]
        mine = _casters(spec["parts"], b.ox, b.oz)
        cast[key] = [_shaded(mine, area, y, cell) for area, y, cell in floors]
        others = [still] + [cast[k] for k in cast if k != key and set(WHEN[k]) & set(when)]
        with b.detached() as parts:
            for n, (area, y, _cell) in enumerate(floors):
                rows = cast[key][n]
                for other in others:
                    for row, taken in zip(rows, other[n]):
                        for i, dark in enumerate(taken):
                            if dark:
                                row[i] = 0
                for x0, x1, z0, z1 in _panes(rows, 1, area):
                    bx(b, x0, x1, y + 0.05, y + 0.09, z0, z1, SHADE, collide=False, alpha=0.34)
        spec["parts"].extend(parts)


# ================================================================ what moves
def _rigs(b: ArenaArea, wicks: Sequence[Wick]) -> None:
    """The scenery that moves (static/js/worlds/whodunit/chess.js)."""
    half = math.pi / 2.0
    rig(b, "chess_clock", 0.0, F1 + 5.8, 63.0, 0.0, dx=7.4, dz=9.05, r=5.0, roof=ROOF, floor=F1)
    rig(b, "chess_swans", (WATER[0] + WATER[1]) / 2.0, ICE - 0.3, (WATER[2] + WATER[3]) / 2.0,
        half_x=(WATER[1] - WATER[0]) / 2.0 - 1.6, half_z=(WATER[3] - WATER[2]) / 2.0 - 2.0, n=4)
    rig(b, "chess_peacocks", 0.0, 0.0, 0.0, path=[(21.0, 0.0, 95.0), (34.0, 0.0, 104.0), (33.0, 0.0, 126.0), (21.0, 0.0, 128.0)])
    rig(b, "chess_peacocks", 0.0, 0.0, 0.0, path=[(-21.0, 0.0, 127.0), (-34.0, 0.0, 118.0), (-33.0, 0.0, 100.0), (-20.6, 0.0, 96.0)], seed=2)
    rig(b, "chess_dance", -36.0, F1 + 0.08, -65.0, 0.0, cell=4.8)
    rig(b, "chess_automaton", -44.0, GF, -72.9, 0.0, top=3.66, dz=1.5)
    rig(b, "chess_flags", 0.0, 0.0, 0.0, pts=[(s * 67.0, TOP, sz * 67.0) for s in (-1, 1) for sz in (-1, 1)])
    rig(b, "wd_weather", 0.0, 0.0, 0.0, weather="snow", density=0.8, wind=[-0.5, 0.25])
    rig(b, "chess_glints", 0.0, 0.0, 0.0, pts=[(-87.0, ICE, z) for z in (-60.0, -20.0, 20.0, 60.0)] + [(x, ICE, -86.0) for x in (-50.0, 40.0)] +
        [(87.0, ICE, z) for z in (40.0, 62.0)] + [(0.0, 9.0, 113.7), (-30.0, 0.2, 112.0), (30.0, 0.2, 112.0), (-18.0, RANK_Y[2], -18.0),
                                                 (6.0, 0.0, 18.0), (0.0, 0.5, 99.0)])
    rig(b, "wd_candles", 0.0, 0.0, 0.0, pts=[w for w in wicks if w[1] > 0.0 and w[0] < 0.0 and w[2] > -50.0])
    rig(b, "wd_candles", 0.0, 0.0, 0.0, pts=[w for w in wicks if w[1] > 0.0 and w[0] >= 20.0], seed=3)
    rig(b, "wd_candles", 0.0, 0.0, 0.0, pts=[w for w in wicks if w[1] > 0.0 and w[2] <= -50.0 and w[0] < 20.0], seed=5)
    rig(b, "wd_candles", 0.0, 0.0, 0.0, pts=[w for w in wicks if w[1] < 0.0], seed=7)
    rig(b, "chess_fire", 70.0, GF + 0.8, -37.6, math.pi, w=3.4)
    rig(b, "chess_fire", 51.8, GF + 1.0, 58.7, 0.0, w=1.2)
    rig(b, "chess_horses", 0.0, 0.0, 0.0, pts=[(45.2, 0.0, 132.8), (52.8, 0.0, 132.8), (60.4, 0.0, 132.8), (68.0, 0.0, 132.8), (84.0, 0.0, 102.8),
                                              (84.0, 0.0, 109.8)], ways=[math.pi, math.pi, math.pi, math.pi, -half, -half])
    rig(b, "chess_ravens", 0.0, 0.0, 0.0, pts=[(s * 69.4, ROOF + 4.9, z) for s in (1,) for z in (-37.0, -18.6, 18.6, 37.0)] +
        [(80.4, TOP + 5.9, -70.0), (55.0, ROOF + 4.9, 6.0), (55.0, ROOF + 4.9, -24.0)], n=7)
    rig(b, "chess_doves", 0.0, 0.0, 0.0, pts=[(-55.0, ROOF + 4.9, z) for z in (-30.0, 0.0, 12.0, 36.0)] +
        [(-80.4, TOP + 5.9, 60.0), (-80.4, TOP + 5.9, 72.0)], n=6)
    rig(b, "chess_ladder", 70.0, GF, -33.7, 0.0, run=5.0, h=9.8)
    rig(b, "chess_organ", -72.6, F1, -21.0, -half)
    rig(b, "chess_shafts", -69.4, GF, -27.0, 0.0, q=[-77.0, 17.4, -27.0])
    rig(b, "chess_cat", 0.0, GF + 0.06, 0.0, 0.0, path=[(-59.6, GF, -33.0), (-57.4, GF, -30.8), (-60.8, GF, -27.4), (-58.0, GF, -24.6), (-61.0, GF, -21.6)])
    rig(b, "chess_skaters", 0.0, ICE, 0.0, 0.0,
        path=[(-30.0, ICE, 80.6), (-50.0, ICE, 83.6), (-84.0, ICE, 84.4), (-87.4, ICE, 60.0), (-87.4, ICE, -60.0), (-84.0, ICE, -86.0), (-48.0, ICE, -87.6),
              (30.0, ICE, -86.0), (70.0, ICE, -86.4)])
    rig(b, "chess_smoke", 0.0, 0.0, 0.0, 0.0, pts=[(rank_x(r), ROOF + 12.8, -71.0) for r in range(1, 9)])
    rig(b, "chess_vane", 0.0, ROOF, -65.0, 0.0)
    rig(b, "chess_fire", 56.0, TOP + 3.2, -56.0, 0.0, w=1.6)
    rig(b, "chess_train", 0.0, 0.0, -330.0, 0.0)
    rig(b, "chess_balloon", 0.0, 96.0, 0.0, 0.0, r=170.0)
    rig(b, "chess_balloon", 0.0, 130.0, 0.0, 0.0, r=235.0, seed=3)
    rig(b, "chess_parrot", -18.4, GF + 6.1, 57.0, 0.0)
    rig(b, "chess_basin", -36.2, GF, 63.4, 0.0)
    rig(b, "chess_waiter", 0.0, UG + 3.44, 14.4, 0.0, top=UNDER)
    rig(b, "chess_bells", 53.8, GF + 7.4, 67.6, -half)
    rig(b, "chess_falls", 0.0, 0.0, 0.0, 0.0, pts=[(-62.0, ROOF, -18.0), (-62.0, ROOF, 36.0), (62.0, ROOF, 0.0), (62.0, ROOF, -36.0), (20.0, ROOF, -54.0),
                                                  (-34.0, F1 + 2.8, 54.0), (66.0, 10.0, 120.0)])
    rig(b, "chess_metronome", 69.6, F1 + 3.46, 31.0, math.pi)
    rig(b, "chess_visors", 0.0, 0.0, 0.0, 0.0, pts=[(-56.4, GF, -51.4), (-56.4, GF, -38.6), (-75.6, GF, -39.4)], ways=[-half, -half, half])
    # ---- the household (all of them faceless, all of them busy)
    rig(b, "wd_npc", -66.6, GF, -9.3, 0.0, act="play", thing="piano", look="lady", seat=1.9, top=3.05, seed=1)
    rig(b, "wd_npc", 68.2, F1, 25.7, 0.0, act="play", thing="piano", look="gent", seat=1.9, top=3.05, seed=2)
    rig(b, "wd_npc", 68.0, F1, 20.3, 0.0, act="play", thing="violin", look="musician", seat=1.8, seed=3)
    rig(b, "wd_npc", 71.0, F1, 20.7, 0.0, act="play", thing="cello", look="musician", seat=1.8, seed=4)
    rig(b, "chess_carver", 72.6, F1, -45.2, half)
    rig(b, "wd_npc", -17.4, UG, 0.0, -half, act="chop", look="chef", top=3.0, seed=1)
    rig(b, "wd_npc", 17.4, UG, -2.6, half, act="chop", look="cook", top=3.0, seed=2)
    rig(b, "wd_npc", -4.8, UG, -4.0, 0.0, act="stir", look="chef", top=3.6, seed=3)
    rig(b, "wd_npc", 1.6, UG, 4.0, math.pi, act="stir", look="cook", top=3.6, seed=4)
    rig(b, "wd_npc", -30.0, UG, -11.6, math.pi, act="work", style="sew", look="maid", top=3.3, seed=5)
    rig(b, "wd_npc", 60.8, 0.0, 128.4, 0.0, act="sweep", look="worker", seed=6)
    rig(b, "wd_npc", 30.0, GF, 59.6, 0.0, act="sit", look="waiter", seat=1.6, hold="mug", seed=7)
    rig(b, "wd_npc", 39.0, GF, 66.6, math.pi, act="read", look="maid", seat=1.6, hold="newspaper", seed=8)
    rig(b, "wd_npc", -30.0, GF, 60.4, 0.0, act="water", look="gardener", seed=9)
    rig(b, "wd_npc", 24.0, 0.0, 91.4, math.pi, act="sweep", look="gardener", seed=10)
    rig(b, "wd_npc", 45.0, F1, -59.4, math.pi / 2.0, act="read", look="gent", hold="notebook", seed=11)
    rig(b, "chess_angler", -87.0, ICE, 6.0, 0.4)
    rig(b, "wd_walker", 0.0, 0.0, 0.0, look="waiter", carry="tray", speed=4.6, pause=3.0, seed=1,
        path=[(-59.8, GF, -8.0), (-59.8, GF, 22.0), (-59.8, GF, 50.0)])
    rig(b, "wd_walker", 0.0, 0.0, 0.0, look="maid", carry="lamp", speed=4.0, pause=4.0, seed=2,
        path=[(59.6, UG, -46.0), (59.6, UG, 46.0)])
    rig(b, "wd_walker", 0.0, 0.0, 0.0, look="porter", carry="suitcase", speed=4.2, pause=3.0, seed=3,
        path=[(2.6, GF, 60.0), (2.6, GF, 85.0)])
    rig(b, "wd_walker", 0.0, 0.0, 0.0, look="maid", carry="mop", speed=2.4, pause=3.0, seed=4,
        path=[(-48.0, GF, -58.0), (48.0, GF, -58.0)])
    rig(b, "wd_walker", 0.0, 0.0, 0.0, look="officer", carry="lamp", speed=3.6, pause=3.0, seed=5,
        path=[(58.0, ROOF, -50.0), (58.0, ROOF, 50.0)])
    rig(b, "wd_smoke", 0.0, UG + 5.2, 0.0, n=6, rise=2.6, spread=2.6, size=1.4, colour="#ffffff", a=0.3, seed=2)
    rig(b, "wd_smoke", 73.4, GF + 2.2, 27.0, n=6, rise=5.0, spread=1.0, size=1.0, colour="#8af0b0", a=0.35, seed=4)
    rig(b, "wd_smoke", -72.4, F1 + 2.7, -5.4, n=6, rise=5.0, spread=2.2, size=1.5, colour="#ffffff", a=0.28, seed=5)


# ===================================================================== marks
def _meta(b: ArenaArea) -> None:
    # sixteen guests to a full board: each starts on a square of their own
    half = math.pi / 2.0
    for name in ("a4", "b4", "c4", "d4", "f4", "g4", "h4", "c3", "f3"):
        x, y, z = square(name)
        b.team_spawn("start", x, y, z, yaw=half)
    for name in ("a5", "b5", "c5", "d5", "f5", "h5", "c6"):
        x, y, z = square(name)
        b.team_spawn("start", x, y, z, yaw=-half)
    # the case file can name the very square somebody was seen on
    for f in "abcdefgh":
        for r in range(1, 9):
            x, y, z = square("%s%d" % (f, r))
            b.landmarks.append({"p": b.at(x, y, z), "name": "square %s%d" % (f, r)})
    snap = dict(snap=True)

    def on(name: str, clue: bool = False) -> None:
        x, y, z = square(name)
        b.mark("clue" if clue else "roam", x, y, z)
    for name in ("d4", "g4", "b6", "c7", "f3", "h5", "b1", "a5"):
        on(name)
    for name in ("a4", "c5", "f6", "h3", "g8", "d2", "c8", "e3"):
        on(name, True)
    # ---- the white wing
    room(b, "the tilting hall", -60.0, GF, -45.0, [(-72.0, -40.6), (-66.0, -51.0)], **snap)
    room(b, "the bishop's chapel", -59.6, GF, -27.0, [(-70.2, -27.0), (-59.6, -20.4)], **snap)
    room(b, "the porcelain salon", -60.0, GF, -9.0, [(-73.0, -5.0)], **snap)
    room(b, "the white throne room", -61.0, GF, 9.0, [(-67.6, 9.0), (-59.0, 15.4)], **snap)
    room(b, "the banqueting hall", -60.0, GF, 30.0, [(-60.0, 51.0), (-73.6, 45.0)], **snap)
    room(b, "the White Gallery", -58.4, F1, 27.0, [(-58.4, -30.0), (-58.4, 9.0), (-58.4, 50.0)], **snap)
    room(b, "the ermine bedchamber", -70.0, F1, -49.6, [(-74.4, -46.0)], **snap)
    room(b, "the organ loft", -68.0, F1, -21.2, [(-65.0, -21.2)], **snap)
    room(b, "the white bath", -65.6, F1, -13.0, [(-70.6, -13.6)], **snap)
    room(b, "the pawns' nursery", -68.0, F1, 28.4, [(-64.6, 26.0)], **snap)
    room(b, "the robing room", -70.0, F1, 46.0, [(-65.0, 49.4), (-70.0, 39.6)], **snap)
    # ---- the black wing
    room(b, "the smoking room", 60.6, GF, -45.0, [(72.0, -44.0), (62.0, -40.0)], **snap)
    room(b, "the queen's library", 60.0, GF, -18.0, [(72.8, -5.4), (66.8, -29.6), (60.0, -4.0)], **snap)
    room(b, "the black throne room", 61.0, GF, 9.0, [(67.6, 9.0), (59.0, 15.4)], **snap)
    room(b, "the poison cabinet", 61.0, GF, 27.0, [(72.2, 33.4), (72.0, 22.0)], **snap)
    room(b, "the coach room", 59.6, GF, 45.0, [(73.0, 40.4), (74.8, 47.6)], **snap)
    room(b, "the Black Gallery", 58.4, F1, 33.0, [(58.4, -44.0), (58.4, 9.0), (58.4, 50.0)], **snap)
    room(b, "the library's gallery", 66.0, F1, -31.6, [(73.2, -26.4)], **snap)
    room(b, "the carver's workshop", 65.0, F1, -47.4, [(71.6, -39.4)], **snap)
    room(b, "the music room", 65.0, F1, 26.0, [(73.0, 33.0)], **snap)
    room(b, "the velvet bedchamber", 65.4, F1, 46.6, [(73.6, 39.0)], **snap)
    # ---- the north range
    room(b, "the Grey Gallery", -30.0, GF, -61.0, [(-50.0, -59.0), (30.0, -61.0)], **snap)
    room(b, "the Grey Gallery", 36.0, GF, -61.0, [], **snap)
    room(b, "the grand stair", 0.0, GF, -58.6, [(12.0, -58.4)], **snap)
    room(b, "the Automaton's cabinet", -37.0, GF, -71.0, [(-50.6, -69.0), (-24.4, -72.0)], **snap)
    room(b, "the Hall of Blunders", 27.0, GF, -70.4, [(48.0, -69.4)], **snap)
    room(b, "the landing", 0.0, F1, -58.4, [], **snap)
    room(b, "the ballroom", -36.0, F1, -65.4, [(-22.0, -59.6), (-50.6, -60.0)], **snap)
    room(b, "the count's study", 34.0, F1, -60.0, [(49.6, -62.0), (21.0, -74.0)], **snap)
    # ---- the south range
    room(b, "the orangery", -27.0, GF, 60.8, [(-47.0, 63.0), (-20.0, 66.0)], **snap)
    room(b, "the white porter's lodge", -10.6, GF, 64.0, [(-9.0, 68.4)], **snap)
    room(b, "the black porter's lodge", 10.6, GF, 64.0, [(9.0, 68.4)], **snap)
    room(b, "the gate", 0.0, GF, 62.0, [], **snap)
    room(b, "the pawns' hall", 20.0, GF, 58.4, [(49.0, 64.0), (34.0, 69.0)], **snap)
    room(b, "the clock chamber", 0.0, F1, 58.6, [(0.0, 68.4), (-11.0, 63.0)], **snap)
    room(b, "the orangery's roof", -34.0, F1, 62.4, [(-48.0, 62.4)], **snap)
    room(b, "the frozen terrace", 26.0, F1, 63.0, [(48.0, 59.4)], **snap)
    # ---- the roofs and the four rooks
    room(b, "the white roof", -58.2, ROOF, 0.0, [(-58.2, 36.0)], **snap)
    room(b, "the black roof", 58.2, ROOF, 0.0, [(58.2, -36.0)], **snap)
    room(b, "the pawns' chimneys", 0.0, ROOF, -58.2, [(-36.0, -63.0), (36.0, -58.0)], **snap)
    for sx, colour in ((-1, "White"), (1, "Black")):
        for sz, side in ((-1, "Queen's"), (1, "King's")):
            name = "the %s %s Rook" % (colour, side)
            x, z = sx * 58.2, sz * 58.2
            room(b, name, x, TOP, z, [], **snap)
            for y in (GF, F1, ROOF):
                b.landmarks.append({"p": b.at(sx * 67.0, y, sz * 67.0), "name": name})
            b.mark("clue", x, GF, z)
    # ---- under the house
    room(b, "the Pawns' Kitchen", -13.0, UG, 6.6, [(20.0, 9.0), (-28.0, -9.0), (28.0, -8.0)], **snap)
    room(b, "the Pawns' Kitchen", 13.0, UG, -6.6, [], **snap)
    room(b, "the Box", -24.0, UG, -64.4, [(-48.0, -64.4), (46.0, -64.4)], **snap)
    room(b, "the Box", 24.0, UG, -64.4, [], **snap)
    room(b, "the White tunnel", -59.0, UG, -10.0, [(-59.0, 32.0), (-59.0, -48.0)], **snap)
    room(b, "the Black tunnel", 59.0, UG, 20.0, [(59.0, -44.0), (59.0, 48.0)], **snap)
    room(b, "the counts' crypt", -66.4, UG, -27.0, [(-66.8, -20.0)], **snap)
    room(b, "the wine cellar", 67.0, UG, -27.0, [(73.0, -19.4), (67.0, -4.0)], **snap)
    room(b, "the kitchen passage", 0.0, UG, -38.0, [], **snap)
    room(b, "the tunnel under the moat", -59.0, UG, 92.0, [(-59.0, 98.0)], **snap)
    room(b, "the smugglers' tunnel", 59.0, UG, 92.0, [(59.0, 98.0)], **snap)
    # ---- the grounds
    room(b, "the bridge", 0.0, GF, 81.0, [], **snap)
    room(b, "the Pawn's Walk", 9.0, 1.0, 107.6, [(9.0, 107.6)], **snap)
    b.mark("roam", -9.6, 3.0, 129.4)
    b.mark("clue", 8.0, 3.5, 134.6)
    for x, z in ((26.0, 94.4), (-28.0, 112.0)):
        room(b, "the topiary", x, 0.0, z, [(x + 6.0, 116.0 if x > 0 else 94.6)], **snap)
    room(b, "the late count's grave", -59.0, 0.0, 122.0, [], **snap)
    room(b, "the maze", -75.0, 0.0, 114.0, [(-43.0, 106.0), (-83.0, 130.0)], **snap)
    room(b, "the stables", 56.6, 0.0, 126.0, [(76.4, 116.0), (44.0, 126.0)], **snap)
    room(b, "the stable yard", 56.0, 0.0, 99.6, [(68.6, 114.0)], **snap)
    room(b, "the frozen moat", -87.0, ICE, 40.0, [(-87.0, -70.0), (-30.0, 82.0)], **snap)
    room(b, "the frozen moat", 30.0, ICE, -87.0, [(60.0, -87.0)], **snap)
    room(b, "the frozen moat", 87.0, ICE, 50.0, [(36.0, 82.0)], **snap)
    room(b, "the north bank", 20.0, 0.0, -96.0, [(-40.0, -96.6)], **snap)
    room(b, "the west bank", -96.6, 0.0, 8.0, [(-96.6, -40.0)], **snap)
    room(b, "the east bank", 96.6, 0.0, -8.0, [(96.6, 56.0)], **snap)
    # ---- every way up, both ends of it, for the bots
    for sx in (-1, 1):
        for sz in (-1, 1):
            for y0, y1 in ((UG, GF), (GF, F1), (F1, ROOF), (ROOF, TOP)):
                stair(b, (sx * 58.4, y0, sz * 75.6), (sx * 75.6, y1, sz * 58.4))
        stair(b, (sx * 1.6, GF, FOOT_Z + 2.4), (sx * 13.8, F1, -59.0))
        stair(b, (sx * 59.0, UG, OUT_Z[1] - 1.8), (sx * 59.0, 0.0, OUT_Z[2] + 1.8))
        stair(b, (sx * 19.5, ICE, 83.4), (sx * 19.5, 0.0, 91.8))
        stair(b, (sx * 87.4, ICE, 29.5), (sx * 95.8, 0.0, 29.5))
    stair(b, (74.0, GF, LIB[2] + 1.9), (74.0, F1, LIB[3] - 2.4))
    stair(b, (-53.6, UG, -42.0), (-40.2, RANK_Y[0], -37.4))
    stair(b, (53.6, UG, 44.0), (40.4, RANK_Y[7], 34.0))
    stair(b, (0.0, ICE, -87.4), (0.0, 0.0, -95.8))
    stair(b, (-23.6, ICE, -81.0), (-36.0, GF, -81.0))
    # ---- marks of the twist's own: where the clock is struck, where the
    # Automaton takes on all comers
    for name in ("d5", "f4", "e3", "c5", "f5", "c4", "g4", "d3"):
        b.mark("plain", *square(name))
    b.mark("clock", 0.0, F1, 60.0)
    b.mark("automaton", -44.0, GF, -67.4)
    # ---- the shots a spectator sees with nobody to follow
    b.camera(0.0, 58.0, 150.0, 0.0, 12.0, 0.0)
    b.camera(-34.0, 33.0, 52.0, 34.0, 12.0, -30.0)
    b.camera(50.0, 12.0, 34.0, -40.0, 20.0, 0.0)
    b.camera(0.0, 9.0, 128.0, 0.0, 16.0, 40.0)
    b.camera(-11.0, UG + 9.6, 14.0, 12.0, UG + 2.0, -6.0)
    b.extra.update({
        "accent": SCARLET, "twist": "castling", "twist_every": [30.0, 38.0], "twist_for": 22.0, "twist_warn": 5.0,
        "round_seconds": 190.0,
        # the count's last moves, one to a castling: which solid goes, which
        # comes, from where to where, in how long, and how high it jumps
        "moves": [{"from": "%s_%s" % (key, a), "to": "%s_%s" % (key, z), "a": b.at(*square(a)), "b": b.at(*square(z)),
                   "secs": secs, "hop": hop, "say": said}
                  for (key, _kind, a, z, _black), secs, hop, said in zip(MOVING, (4.6, 1.9, 5.4), (0.0, 15.0, 0.0),
                                                                         ("Queen to b8, check", "Knight takes queen", "Rook to d8: mate"))],
        "board": [b.at(rank_x(1), 0.0, file_z("a")), SQ, list(RANK_Y)],
    })


def build(b: ArenaArea) -> None:
    b.oz -= MID                            # (everything below is measured from the Board)
    w = _walls()
    whole = _everywhere(w)
    for each in w.values():
        each.build(b)
    _glazing(b, whole)
    _stained(b, whole)
    _ground(b)
    _floors(b)
    for sx in (-1, 1):
        for sz in (-1, 1):
            _tower(b, sx, sz)
            _tower_inside(b, sx, sz)
    _stairs(b)
    _board(b)
    _moving_men(b)
    _facades(b)
    _bands(b)
    _flanks(b)
    _pavilion(b)
    _roofs(b)
    _back_rank(b)
    _rooms(b, whole)
    wicks = _furnish_white(b) + _furnish_black(b) + _furnish_ranges(b) + _undercroft(b)
    _garden(b)
    _stables(b)
    _grounds(b)
    _rigs(b, wicks)
    _meta(b)
    _sunlight(b)
    _country(b)
    b.oz += MID
