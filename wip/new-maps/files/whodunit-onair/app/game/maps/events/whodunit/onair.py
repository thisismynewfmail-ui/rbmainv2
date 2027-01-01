"""The Midnight Mystery Hour -- radio station WMMH, on top of a New York
skyscraper, midnight, pouring rain, 1938.

Tonight's thriller is going out live when the sound-effects man falls over a
body that is not in the script.  Layout (north is -z; the city front, the
balcony and the great neon letters look south, +z)::

    y 16, THE FORTIETH FLOOR
    z -50 +=======+=========================================+=======+
          | WEST  | DRESSING ROOMS . GREEN ROOM . WARDROBE  | EAST  |   the fire
    z -39 | STAIR |=========================================| STAIR |   stair climbs
          |       |  the artists' corridor                  |       |   the back wall
    z -32 +=======+==================+======+===============+=======+   outside
          | THE   |  STUDIO A        | the  |  STUDIO B     | THE   |
          | RECORD|  (the stage, the | sound|  (the shell,  | SOUND |
          | ARCH- |  haunted stair;  | lock;|  the dance    | EFFECT|
          | IVE   |  raked seats)    | booth|  floor)       | LIBR. |
    z   8 +=======+==================+======+===============+=======+
          |                  THE GRAND CORRIDOR                     |
    z  16 +==================+-- (the gallery over) --+=============+
          | THE NEWSROOM     |  THE LOBBY: the grand  | THE         |
          | (teletypes, the  |  stair, three lifts,   | SPONSOR'S   |
          |  world's clocks) |  the lounge, the globe | KITCHEN     |
    z  46 +==================+======= balcony ========+=============+
        x -66               -26                      26            66

Upstairs (32): the Mural Gallery over the lobby and the corridor along it;
the listeners' gallery and the lighting bridge in Studio A, the organ loft in
Studio B, and between them the CONTROL BOOTH (25) with its glass on both; the
President's office and the EXECUTIVE TERRACE round it (south-west), the
SPONSOR'S ROOF (south-east, its skylight open over the giant jelly: bounce),
the TRANSMITTER ROOM over the library, the back roof (north).  The archive
goes up through both floors with iron galleries at 23.6 and 32.  On top the
studio roofs (43) and the MAST DECK (48): the letters W M M H, the catwalk
behind them (56), the searchlights, the mast.  Under it all THE WORKS (0): the
lift engines, the boiler plant and the big duct, the echo chamber, the mail
room and its pneumatic exchange, the valve store.

Nobody dies of the drop: whoever goes over the edge comes up again in the
third lift (app/game/worlds/area_rules/whodunit/onair.py, which has the twist
too: the ON AIR lamps, the rings of sound, the narrator on the wireless).
"""
from __future__ import annotations

import math
import random
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ..kit import ArenaArea, carve, rect
from ..prop_panic import furniture as fx
from ..prop_panic.catalogue import B, C, K, M, Part, S, place, stamp
from ..prop_panic.catalogue import R as RB
from .common import Walls, clear_spot, rig, room, stair

HALF = (74.0, 64.0)
SKY = {"top": "#141f58", "horizon": "#262b62", "sun": [0.42, 0.62, 0.55], "clouds": 0.3, "tint": "#7a84c8"}
AMBIENT = "#ffe2bc"
GROUND = "#1a2048"
FOG = 900.0

Rect = Tuple[float, float, float, float]
Hole = Tuple[float, float, float, float]

# ------------------------------------------------------------------ palette
HONEY, HONEY_L, HONEY_D = "#e2a254", "#f2bd74", "#b8742c"      # veneer
WALNUT, WALNUT_D = "#6a3c1c", "#442410"
CREAM, IVORY, PAPER = "#f6e8c8", "#fbf4e2", "#f4ecd8"
INK, INK_L = "#14161e", "#2a2e3a"                              # black lacquer
CHROME, STEEL, IRON = "#d6dde6", "#8f98a6", "#3a4050"
GOLD, GOLD_D, BRASS = "#f2bc3c", "#b8842a", "#d8a040"
JADE, JADE_L, JADE_D = "#1fa08e", "#5cd0b8", "#0f5a54"
CORAL, RED, RED_D = "#f2603e", "#e02c2c", "#8a1420"
ROSE, BURGUNDY = "#e87a94", "#7a1a34"
NAVY, NAVY_L, MIDNIGHT = "#223070", "#3a52a8", "#111a44"
VIOLET, VIOLET_D, ULTRA = "#b478ff", "#4a2a8a", "#2a2a8e"
MINT, PINK = "#a8e8cc", "#f8b0c4"
LIME, RASP, ORANGE, LEMON, BLUEB, GRAPE = "#7af03a", "#f42a6a", "#ff8c1a", "#ffe02a", "#4a6aff", "#a03ae0"
STONE, STONE_L, STONE_D = "#dccaa2", "#efe2c0", "#a8946a"      # the limestone of the tower
SLATE, WET = "#5a6480", "#44506e"
AMBER, WARM, REDGLOW, VGLOW, BLUEGLOW = "#ff9c34", "#ffe0a0", "#ff2e1e", "#b070ff", "#62b8ff"
LEAF, LEAF_D = "#3f9a3f", "#2a6a30"

# ------------------------------------------------------------------- levels
W, F, G, R = 0.0, 16.0, 32.0, 48.0          # the Works, the fortieth, upstairs, the mast deck
WC, FC, GC = 14.8, 30.8, 46.8               # their ceilings' undersides
ARC, ARC1, ARC2 = 15.2, 23.6, 32.0          # the archive's floor and its iron galleries
STAGE, PIT = 15.2, 13.6                     # Studio A
SB = 14.6                                   # Studio B's dance floor (within a bot's idea of one floor: 1.5)
LOUNGE = 13.6
BOOTH = 25.0
SC, SR = 42.0, 43.2                         # the studios' ceilings, and their roofs
NT = 45.2                                   # the roofs of the stair towers
OC, OR = 43.6, 44.8                         # the President's office
CAT = 56.4                                  # the catwalk behind the letters

# -------------------------------------------------------------------- plan
X0, X1, Z0, Z1 = -66.0, 66.0, -50.0, 46.0
T, P = 1.2, 0.8
H, HP = T / 2.0, P / 2.0
IX0, IX1, IZ0, IZ1 = X0 + T, X1 - T, Z0 + T, Z1 - T
XA, XB, XC, XD = -42.0, -4.0, 10.0, 46.0    # archive | studio A | lock | studio B | effects
XT = 46.0                                   # the stair towers' inner walls (+-)
ZK, ZN, ZS, ZR = -39.0, -32.0, 8.0, 16.0    # dressing rooms | corridor | studios | corridor | front
XL = 26.0                                   # the lobby's side walls (+-)
SHAFT_X, SHAFT_Z = -32.0, 23.6              # the lift shafts' back and north walls
DOOR = 9.0                                  # a doorway's height

ARCHIVE = (IX0, XA - HP, ZN + HP, ZS - HP)
STUDIO_A = (XA + HP, XB - HP, ZN + HP, ZS - HP)
LOCK = (XB + HP, XC - HP, ZN + HP, ZS - HP)
STUDIO_B = (XC + HP, XD - HP, ZN + HP, ZS - HP)
EFFECTS = (XD + HP, IX1, ZN + HP, ZS - HP)
CORR_W = (IX0, -XL - HP, ZS + HP, ZR - HP)
CORR_E = (XL + HP, IX1, ZS + HP, ZR - HP)
LOBBY = (-XL + HP, XL - HP, ZS + HP, IZ1)
NEWS = (IX0, SHAFT_X - HP, ZR + HP, IZ1)
NEWS_IN = (SHAFT_X - HP, -XL - HP, ZR + HP, SHAFT_Z - HP)      # its way in from the lobby
KITCHEN = (XL + HP, IX1, ZR + HP, IZ1)
ARTISTS = (-XT + HP, XT - HP, ZK + HP, ZN - HP)
TOWER_W = (IX0, -XT - HP, IZ0, ZN - HP)
TOWER_E = (XT + HP, IX1, IZ0, ZN - HP)
OFFICE = (-46.0 + HP, -XL - HP, ZR + HP, 34.0 - HP)
XMTR = EFFECTS

# the stairs
GRAND = (-7.0, 7.0, 16.0, 35.2)             # x0, x1, top z (G), foot z (F)
DOWN = (-3.0, 3.0, 17.5, 35.5)              # under it: top z (F), foot z (W)
DOWN_HOLE = (-3.4, 3.4, 17.5, 28.2)
WELL_X = (50.6, 60.2, 64.8)                 # a stair tower's flights: near, far, the half landing's end
LANE_S, LANE_N = (-43.4, -38.6), (-48.8, -43.8)
LOUNGE_R = (10.4, 24.6, 23.6, 37.8)
SKYLIGHT = (40.0, 52.0, 24.0, 36.0)
FIRE_Z = (-56.0, -50.0)
FIRE_1 = (-36.2, -17.0)                     # x: the Works (0) up to the fortieth (16)
FIRE_2 = (-8.0, 11.2)                       # x: the fortieth (16) up to the back roof (32)
FIRE_3 = (36.0, 23.2)                       # x: the back roof (32) up to the studio roofs (43.2)
XM_STAIR = (58.8, 64.8, 5.0, -13.0)         # the transmitter's: x0, x1, foot z (G), top z (R)
HAUNT = (XA + HP, -36.0, -12.6, -28.2)      # the haunted stair: x0, x1, foot z (stage), top z (G)
BRIDGE_X = (-35.4, -30.0)                   # the lighting bridge
JELLY = (46.0, 30.0)

OUT = {"x+": (1.0, 0.0), "x-": (-1.0, 0.0), "z+": (0.0, 1.0), "z-": (0.0, -1.0)}
TURN = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}
QUARTER = {"z+": 0, "x+": 1, "z-": 2, "x-": 3}


# ================================================================ the pieces
def bx(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, c: str,
       **kw: Any) -> Dict[str, Any]:
    """A box by its corners."""
    return b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0],
                 [abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)], c, **kw)


def ghost(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, c: str,
          **kw: Any) -> Dict[str, Any]:
    """The same, for paint, light and whatever is out of reach."""
    return bx(b, x0, x1, y0, y1, z0, z1, c, collide=False, **kw)


def floor(b: ArenaArea, r: Rect, top: float, t: float, c: str, **kw: Any) -> None:
    bx(b, r[0], r[1], top - t, top, r[2], r[3], c, **kw)


def floors(b: ArenaArea, r: Rect, holes: Sequence[Rect], top: float, t: float, c: str, **kw: Any) -> None:
    for piece in carve(r, list(holes)):
        floor(b, piece, top, t, c, **kw)


def coat(b: ArenaArea, r: Rect, y: float, c: str, dec: str = "", size: float = 8.0,
         skip: Sequence[Rect] = (), t: float = 0.04) -> None:
    """A floor's covering: tiles of about ``size``, each printed with ``dec``."""
    for x0, x1, z0, z1 in (carve(r, list(skip)) if skip else [r]):
        nx = max(1, int(math.ceil((x1 - x0) / size - 0.25))) if dec else 1
        nz = max(1, int(math.ceil((z1 - z0) / size - 0.25))) if dec else 1
        for i in range(nx):
            for j in range(nz):
                part = ghost(b, x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx, y, y + t,
                             z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz, c, decal=dec)
                if dec:
                    part["dw"] = 1


def under(b: ArenaArea, r: Rect, y: float, c: str, dec: str = "", size: float = 9.0,
          skip: Sequence[Rect] = ()) -> None:
    """A ceiling's coat, on the underside of what is over ``y``."""
    coat(b, r, y - 0.04, c, dec, size, skip)


def flat(b: ArenaArea, look: str, at: float, u: float, y: float, w: float, h: float, c: str,
         dec: str = "", t: float = 0.08, off: float = 0.0, **kw: Any) -> Dict[str, Any]:
    """Something flat on a wall whose face is at ``at`` and looks ``look``:
    centred ``u`` along it and ``y`` up, its picture the right way round."""
    ox, oz = OUT[look]
    d = off + t / 2.0
    p = [at + ox * d, y, u] if ox else [u, y, at + oz * d]
    kw.setdefault("collide", False)
    return b.box(p, [w, h, t], c, r=[0.0, TURN[look], 0.0], decal=dec, **kw)


def framed(b: ArenaArea, look: str, at: float, u: float, y: float, w: float, h: float, dec: str,
           frame: str = GOLD_D, c: str = PAPER) -> None:
    """A picture (a poster, a notice) in a slim frame."""
    flat(b, look, at, u, y, w + 0.6, h + 0.6, frame, t=0.09, off=0.05, material="metal")
    flat(b, look, at, u, y, w, h, c, dec, t=0.06, off=0.115)


def _hair(b: ArenaArea, plane: Tuple, u0: float, u1: float, v0: float, v1: float, step: float) -> float:
    """How far proud of its ``plane`` this patch of light lies: a hair more
    than any it overlaps, so that no two share a face."""
    laid = b.__dict__.setdefault("_onair_glows", {}).setdefault(plane, [])
    used = {k for a0, a1, c0, c1, k in laid if a0 < u1 and a1 > u0 and c0 < v1 and c1 > v0}
    k = next(k for k in range(len(laid) + 1) if k not in used)
    laid.append((u0, u1, v0, v1, k))
    return k * step


def pool(b: ArenaArea, x: float, z: float, y: float, w: float, d: float, hue: str = "w") -> None:
    """The light a lamp throws on a floor."""
    up = _hair(b, ("floor", round(y, 2)), x - w / 2.0, x + w / 2.0, z - d / 2.0, z + d / 2.0, 0.012)
    part = b.box([x, y + 0.07 + up, z], [w, 0.01, d], "#ffffff", collide=False, alpha=-1.0, material="neon",
                 decal="onair_pool_" + hue)
    part["dw"] = 1


def wash(b: ArenaArea, look: str, at: float, u: float, y0: float, y1: float, w: float, hue: str = "w",
         off: float = 0.12) -> None:
    """Light down (or up) a wall: brightest at its top edge (``hue`` "u..."
    is brightest at the bottom)."""
    off += _hair(b, (look, round(at, 2), "wash"), u - w / 2.0, u + w / 2.0, y0, y1, 0.009)
    flat(b, look, at, u, (y0 + y1) / 2.0, w, y1 - y0, "#ffffff", "onair_wash_" + hue, t=0.008, off=off,
         alpha=-1.0, material="neon")


def halo(b: ArenaArea, look: str, at: float, u: float, y: float, w: float, h: float, hue: str = "w",
         off: float = 0.14) -> None:
    """The bloom round a light on a wall."""
    off += _hair(b, (look, round(at, 2), "halo"), u - w / 2.0, u + w / 2.0, y - h / 2.0, y + h / 2.0, 0.009)
    flat(b, look, at, u, y, w, h, "#ffffff", "onair_pool_" + hue, t=0.008, off=off, alpha=-1.0, material="neon")


def neon(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, c: str) -> None:
    ghost(b, x0, x1, y0, y1, z0, z1, c, material="neon")


def steps(b: ArenaArea, axis: str, near: float, far: float, lo: float, hi: float, y0: float, y1: float,
          c: str, rise: float = 1.4, th: float = 1.7, solid: Optional[float] = None, low: int = 0,
          nose: str = "", studs: bool = False, tread: str = "") -> int:
    """A flight from its foot (``near``, ``y0``) up to ``far`` at ``y1``,
    ``lo``..``hi`` across.  Each tread is a slab ``th`` thick, so there is
    room under a flight; ``solid`` fills it (all of it, or its first ``low``
    treads) down to that height.  ``nose`` lights the edge of every tread."""
    n = max(1, int(math.ceil((y1 - y0) / rise - 1e-6)))
    dy, run = (y1 - y0) / n, (far - near) / n
    ahead = 1.0 if run > 0 else -1.0
    for i in range(n):
        a, e = near + run * i, near + run * (i + 1)
        top = y0 + dy * (i + 1)
        base = top - th
        if solid is not None and (not low or i < low):
            base = min(base, solid)
        q = sorted((a, e))
        if axis == "x":
            bx(b, q[0], q[1], base, top, lo, hi, c, studs=studs)
        else:
            bx(b, lo, hi, base, top, q[0], q[1], c, studs=studs)
        if tread:
            cover = (q[0], q[1], lo + 0.5, hi - 0.5) if axis == "x" else (lo + 0.5, hi - 0.5, q[0], q[1])
            coat(b, cover, top, tread)
        if nose:
            f0, f1 = sorted((a - ahead * 0.05, a + ahead * 0.22))
            if axis == "x":
                neon(b, f0, f1, top - 0.24, top + 0.05, lo + 0.4, hi - 0.4, nose)
            else:
                neon(b, lo + 0.4, hi - 0.4, top - 0.24, top + 0.05, f0, f1, nose)
    return n


def climb(b: ArenaArea, axis: str, near: float, far: float, at: float, y0: float, y1: float, c: str,
          cap: str = CHROME, rise: float = 1.4, height: float = 3.4, t: float = 0.3, glass: bool = True,
          skip: int = 0) -> None:
    """The banister up the side of a flight: a panel on every tread (solid),
    and one straight handrail along the top of them."""
    n = max(1, int(math.ceil((y1 - y0) / rise - 1e-6)))
    dy, run = (y1 - y0) / n, (far - near) / n
    for i in range(skip, n):
        q = sorted((near + run * i, near + run * (i + 1)))
        top = y0 + dy * (i + 1)
        kw = {"material": "glass", "alpha": 0.26} if glass else {}
        if axis == "x":
            bx(b, q[0], q[1], top, top + height - 0.7, at - t / 2.0, at + t / 2.0, c, **kw)
        else:
            bx(b, at - t / 2.0, at + t / 2.0, top, top + height - 0.7, q[0], q[1], c, **kw)
    a, e = near + run * skip, far
    ya = y0 + dy * (skip + 0.5) + height - 0.35
    yb = y1 + height - 0.35
    length = math.hypot(e - a, yb - ya)
    mid = [(a + e) / 2.0, (ya + yb) / 2.0]
    tilt = math.atan2(yb - ya, e - a)
    if axis == "x":
        b.box([mid[0], mid[1], at], [length, 0.26, t + 0.24], cap, r=[0.0, 0.0, tilt], collide=False, material="metal")
    else:
        b.box([at, mid[1], mid[0]], [t + 0.24, 0.26, length], cap, r=[-tilt, 0.0, 0.0], collide=False, material="metal")


def guard(b: ArenaArea, axis: str, at: float, lo: float, hi: float, y: float, c: str = "#a8c8d8",
          cap: str = CHROME, height: float = 3.4, t: float = 0.3, glass: bool = True, posts: str = "",
          gaps: Sequence[Tuple[float, float]] = ()) -> None:
    """A rail along an edge: a pane (or a panel) under a metal handrail, with
    posts, its ``gaps`` left open."""
    cursor = lo
    spans = []
    for g0, g1 in sorted(gaps):
        spans.append((cursor, g0))
        cursor = g1
    spans.append((cursor, hi))
    for a, e in spans:
        if e - a < 0.1:
            continue
        kw = {"material": "glass", "alpha": 0.26} if glass else {}
        if axis == "x":
            bx(b, a, e, y, y + height - 0.22, at - t / 2.0, at + t / 2.0, c, **kw)
            bx(b, a, e, y + height - 0.22, y + height, at - t / 2.0 - 0.06, at + t / 2.0 + 0.06, cap, material="metal")
        else:
            bx(b, at - t / 2.0, at + t / 2.0, y, y + height - 0.22, a, e, c, **kw)
            bx(b, at - t / 2.0 - 0.06, at + t / 2.0 + 0.06, y + height - 0.22, y + height, a, e, cap, material="metal")
        if posts:
            n = max(1, int((e - a) // 6.0))
            for k in range(n + 1):
                u = a + 0.2 + (e - a - 0.4) * k / n
                if axis == "x":
                    ghost(b, u - 0.16, u + 0.16, y, y + height - 0.22, at - t / 2.0 - 0.05, at + t / 2.0 + 0.05, posts,
                          material="metal")
                else:
                    ghost(b, at - t / 2.0 - 0.05, at + t / 2.0 + 0.05, y, y + height - 0.22, u - 0.16, u + 0.16, posts,
                          material="metal")


def cut(a: float, e: float, y0: float, y1: float, holes: Sequence[Hole]) -> List[Hole]:
    """The rectangles of a wall's face from ``a`` to ``e`` that its holes leave."""
    out: List[Hole] = []
    inside = [(max(a, h[0]), min(e, h[1]), max(y0, h[2]), min(y1, h[3])) for h in holes
              if h[0] < e - 1e-6 and h[1] > a + 1e-6 and h[2] < y1 - 1e-6 and h[3] > y0 + 1e-6]
    cuts = sorted({a, e} | {v for h in inside for v in h[:2]})
    for c0, c1 in zip(cuts, cuts[1:]):
        if c1 - c0 < 1e-6:
            continue
        cursor = y0
        for _, _, lo, hi in sorted((h for h in inside if h[0] < c1 - 1e-6 and h[1] > c0 + 1e-6), key=lambda h: h[2]):
            if lo - cursor > 1e-6:
                out.append((c0, c1, cursor, lo))
            cursor = max(cursor, hi)
        if y1 - cursor > 1e-6:
            out.append((c0, c1, cursor, y1))
    return out


def dress(b: ArenaArea, walls: Walls, r: Rect, y0: float, y1: float, base: str, dec: str = "",
          sides: Sequence[str] = ("x-", "x+", "z-", "z+"), bay: float = 7.0, dado: str = "", dado_h: float = 3.4,
          line: str = "", rib: str = "", crown: str = "", crown_h: float = 1.0, cove: str = "", hue: str = "w",
          fall: float = 6.0, extra: Optional[Dict[str, List[Hole]]] = None, rib_w: float = 0.3,
          tile: float = 0.0) -> None:
    """A room's walls: a dado, a field in bays printed with ``dec``, ribs
    between the bays, a stepped crown along the top and a cove light on it
    washing down the wall.  ``tile`` repeats the print up the wall, about so
    high each.  Doors and windows are left open."""
    holes = walls.holes_for(r, y0, y1)
    for k, v in (extra or {}).items():
        holes.setdefault(k, []).extend(v)
    x0, x1, z0, z1 = r
    faces = {"x-": ("x+", x0, z0, z1), "x+": ("x-", x1, z0, z1), "z-": ("z+", z0, x0, x1), "z+": ("z-", z1, x0, x1)}
    top = y1 - (crown_h if crown else 0.0)
    foot = y0 + (dado_h if dado else 0.0)
    inset = 0.06 if len(sides) > 1 else 0.0
    for side in sides:
        look, at, lo, hi = faces[side]
        if side[0] == "z":
            lo, hi = lo + inset, hi - inset
        mine = holes.get(side, [])

        def sheet(a: float, e: float, ya: float, yb: float, c: str, d: str = "", t: float = 0.05, off: float = 0.0,
                  m: str = "", solid: bool = False) -> None:
            flat(b, look, at, (a + e) / 2.0, (ya + yb) / 2.0, e - a, yb - ya, c, d, t=t, off=off, material=m, collide=solid)

        if dado:
            for a, e, ya, yb in cut(lo, hi, y0, foot, mine):
                sheet(a, e, ya, yb, dado)
            for a, e, ya, yb in cut(lo, hi, foot - 0.14, foot + 0.14, mine):
                if yb - ya > 0.2:
                    sheet(a, e, ya, yb, line or GOLD, t=0.09, off=0.04, m="metal")
        n = max(1, int(round((hi - lo) / bay)))
        for i in range(n):
            a, e = lo + (hi - lo) * i / n, lo + (hi - lo) * (i + 1) / n
            left = cut(a, e, foot, top, mine)
            whole = len(left) == 1 and abs((left[0][3] - left[0][2]) - (top - foot)) < 1e-6 and \
                abs((left[0][1] - left[0][0]) - (e - a)) < 1e-6
            for q in left:
                rows = max(1, int(round((q[3] - q[2]) / tile))) if tile and dec else 1
                big = whole or (q[1] - q[0] > bay * 0.5 and q[3] - q[2] > 4.0)
                for j in range(rows):
                    sheet(q[0], q[1], q[2] + (q[3] - q[2]) * j / rows, q[2] + (q[3] - q[2]) * (j + 1) / rows, base,
                          dec if big else "")
            if rib and i:
                for q in cut(a - rib_w / 2.0, a + rib_w / 2.0, foot + 0.14, top, mine):
                    if q[3] - q[2] > 1.0:
                        sheet(q[0], q[1], q[2], q[3], rib, t=0.12, off=0.05, m="metal")
        if crown:
            for a, e, ya, yb in cut(lo, hi, top, y1, mine):
                sheet(a, e, ya, yb, crown, t=0.5, solid=True)
            for a, e, ya, yb in cut(lo, hi, top - 0.45, top, mine):
                sheet(a, e, ya, yb, crown, t=0.28, solid=True)
        if cove:
            for a, e, ya, yb in cut(lo, hi, top - 0.75, top - 0.45, mine):
                if yb - ya > 0.2:
                    sheet(a, e, ya, yb, cove, t=0.16, off=0.0, m="neon")
            for a, e, ya, yb in cut(lo, hi, top - 0.75 - fall, top - 0.75, mine):
                if yb - ya > fall * 0.4 and e - a > 1.0:
                    k = max(1, int(round((e - a) / 14.0)))
                    for j in range(k):
                        u0, u1 = a + (e - a) * j / k, a + (e - a) * (j + 1) / k
                        wash(b, look, at, (u0 + u1) / 2.0, top - 0.75 - fall, top - 0.75, u1 - u0, hue, off=0.06)


def tray(b: ArenaArea, r: Rect, y: float, c: str, layers: Sequence[Tuple[float, float, str]], glow: str = "") -> None:
    """A stepped ceiling: frames round the edge of ``r`` under ``y``, each
    (how far in, how far down, its colour), a cove light behind the last."""
    for k, (w, d, col) in enumerate(layers):
        x0, x1, z0, z1 = r[0] + 0.02 * k, r[1] - 0.02 * k, r[2] + 0.02 * k, r[3] - 0.02 * k
        for q in ((x0, x1, z0, z0 + w), (x0, x1, z1 - w, z1), (x0, x0 + w, z0 + w, z1 - w),
                  (x1 - w, x1, z0 + w, z1 - w)):
            ghost(b, q[0], q[1], y - d, y - 0.04, q[2], q[3], col)
    x0, x1, z0, z1 = r
    if glow and layers:
        w, d, _ = layers[-1]
        s = 0.3
        for q in ((x0 + w, x1 - w, z0 + w, z0 + w + s), (x0 + w, x1 - w, z1 - w - s, z1 - w),
                  (x0 + w, x0 + w + s, z0 + w + s, z1 - w - s), (x1 - w - s, x1 - w, z0 + w + s, z1 - w - s)):
            neon(b, q[0], q[1], y - d + 0.12, y - d + 0.4, q[2], q[3], glow)


def lamp(b: ArenaArea, x: float, ceil: float, z: float, drop: float = 3.0, w: float = 3.0, c: str = WARM,
         metal: str = CHROME, floor_y: Optional[float] = None, hue: str = "w") -> None:
    """A deco pendant: a rod, three stacked discs, light between them (and
    the pool it throws)."""
    b.cyl([x, ceil - (drop + 1.4) / 2.0, z], [0.2, drop + 1.4, 0.2], metal, collide=False, material="metal")
    for k, (dy, s) in enumerate(((0.0, 0.62), (-0.66, 1.0), (-1.32, 0.62))):
        b.cyl([x, ceil - drop + dy, z], [w * s, 0.16, w * s], metal, collide=False, material="metal")
        if k < 2:
            b.cyl([x, ceil - drop + dy - 0.33, z], [w * 0.56, 0.32, w * 0.56], c, collide=False, material="neon")
    if floor_y is not None:
        pool(b, x, z, floor_y, w * 4.2, w * 4.2, hue)


def sconce(b: ArenaArea, look: str, at: float, u: float, y: float, c: str = WARM, metal: str = CHROME,
           hue: str = "w", up: float = 5.0) -> None:
    """A fan of light on a wall: a bracket, three stepped shades, the glow
    going up from it."""
    flat(b, look, at, u, y, 0.9, 0.5, metal, t=0.5, off=0.05, material="metal")
    flat(b, look, at, u, y + 0.62, 1.6, 0.8, c, t=0.3, off=0.05, material="neon")
    flat(b, look, at, u, y + 1.16, 2.1, 0.22, metal, t=0.44, off=0.05, material="metal")
    halo(b, look, at, u, y + up * 0.42, up * 1.2, up * 1.5, hue, off=0.3)


def sign(text: str, back: str, fore: str, aspect: float) -> str:
    return "t~%s~%s~%s~%.2f" % (text.replace("~", "-"), back, fore, max(0.25, aspect))


def column(b: ArenaArea, x: float, z: float, y0: float, y1: float, w: float = 2.2, c: str = INK,
           band: str = GOLD, glow: str = "") -> None:
    """A square deco column, chamfered by a second box turned inside it,
    with metal rings and a lit capital."""
    bx(b, x - w / 2.0, x + w / 2.0, y0, y1, z - w * 0.36, z + w * 0.36, c)
    ghost(b, x - w * 0.36, x + w * 0.36, y0, y1 - 0.02, z - w / 2.0, z + w / 2.0, c)
    for yy in (y0 + 0.5, y0 + 1.0, y1 - 2.6):
        ghost(b, x - w / 2.0 - 0.08, x + w / 2.0 + 0.08, yy, yy + 0.2, z - w * 0.36 - 0.08, z + w * 0.36 + 0.08, band,
              material="metal")
    for k in range(3):
        s = w / 2.0 + 0.2 + k * 0.3
        ghost(b, x - s, x + s, y1 - 1.5 + k * 0.5, y1 - 1.04 + k * 0.5, z - s, z + s, band if k % 2 else c,
              material="metal" if k % 2 else "")
    if glow:
        s = w / 2.0 + 0.14
        neon(b, x - s, x + s, y1 - 2.1, y1 - 1.6, z - s, z + s, glow)


# ================================================================ the walls
def _walls() -> Walls:
    w = Walls(INK, STEEL)
    w.proud = 0.1
    w.trim_from_door = True

    def add(*args: Any, **kw: Any) -> None:
        kw.setdefault("t", P)
        w.add(*args, **kw)

    def d(a: float, c: float, y: float = F, h: float = DOOR):
        return (a, c, y, y + h, "door")

    def win(a: float, c: float, y0: float, y1: float):
        return (a, c, y0, y1, "win")

    def gap(a: float, c: float, y0: float, y1: float):
        return (a, c, y0, y1, "open")

    fw = (F + 2.6, F + 11.0)                                   # the fortieth's windows
    # ---- the city front: the newsroom, the lobby's tower, the kitchen
    add("x", Z1 - H, IX0, -XL - HP, -1.2, G + 3.2, STONE,
          [win(-62.0, -56.0, *fw), win(-52.0, -46.0, *fw), win(-42.0, -36.0, *fw)], t=T, out=1)
    tall = (F + 2.2, GC - 3.0)
    add("x", Z1 - H, -XL - HP, XL + HP, -1.2, R + 3.2, STONE,
          [win(-24.0, -18.0, *tall), win(-15.4, -9.4, *tall), d(-4.4, 4.4, F, 11.0), win(-4.4, 4.4, F + 13.4, GC - 3.0),
           win(9.4, 15.4, *tall), win(18.0, 24.0, *tall)], t=T, out=1)
    add("x", Z1 - H, XL + HP, IX1, -1.2, G + 3.2, STONE,
          [win(30.0, 36.0, *fw), win(43.0, 49.0, *fw), win(56.0, 62.0, *fw)], t=T, out=1)
    # ---- the back: the towers, the dressing rooms' windows, the fire stair's doors
    for s in (-1.0, 1.0):
        lo, hi = sorted((s * IX1, s * (XT + HP)))
        a, c = sorted((s * 58.5, s * 52.5))
        add("x", Z0 + H, lo, hi, -1.2, NT + 2.4, STONE, [win(a, c, G + 3.0, G + 10.0)], t=T, out=-1)
    sill = (F + 3.4, F + 9.8)
    add("x", Z0 + H, -XT - HP, XT + HP, -1.2, G + 3.2, STONE,
          [win(-41.0, -35.4, *sill), win(-26.0, -21.0, *sill), d(-14.4, -8.6), win(-4.0, 1.0, *sill),
           win(5.0, 10.0, *sill), win(18.6, 24.6, *sill), win(35.4, 41.0, *sill), d(-42.4, -37.0, W),
           gap(11.4, 17.2, G, G + 9.0)], t=T, out=-1)
    # ---- the sides
    for s in (-1.0, 1.0):
        at, out = s * (X1 - H), int(s)
        add("z", at, Z0, ZN, -1.2, NT + 2.4, STONE, [win(-46.4, -41.0, 26.8, 33.2)], t=T, out=out)
        ends = [win(9.6, 14.4, *fw), win(9.6, 14.4, G + 2.6, G + 11.0)]
        if s < 0:
            ends += [win(-27.4, -23.4, 35.0, 44.4), win(-14.0, -10.0, 35.0, 44.4), win(-0.6, 3.4, 35.0, 44.4)]
        else:
            ends += [win(-27.0, -21.0, *fw), win(-14.0, -8.0, *fw), win(-1.0, 5.0, *fw),
                     win(-30.0, -24.4, G + 3.0, G + 11.0), win(-21.0, -15.4, G + 3.0, G + 11.0)]
        add("z", at, ZN, ZR + HP, -1.2, R + 3.2, STONE, ends, t=T, out=out)
        add("z", at, ZR + HP, Z1, -1.2, G + 3.2, STONE,
              [win(20.0, 26.0, *fw), win(31.0, 37.0, *fw)] if s < 0 else [win(20.0, 26.0, *fw), win(34.0, 40.0, *fw)],
              t=T, out=out)
    # ---- the grand corridor's north side: every studio's doors, and a long
    # pane to look in through; upstairs the galleries' doors round the mural
    see = (F + 2.6, F + 10.2)
    add("x", ZS, IX0, IX1, F, FC, CREAM,
          [d(-59.0, -52.0), d(-38.6, -32.6), win(-29.4, -18.4, *see), d(-14.4, -8.4), d(3.7, 9.3),
           d(14.4, 20.4), win(23.4, 34.4, *see), d(37.6, 43.6), d(52.0, 59.0)])
    add("x", ZS, IX0, IX1, G, GC, CREAM,
          [d(-59.0, -52.0, G), d(-38.6, -32.6, G), d(-24.6, -18.6, G), d(18.6, 24.6, G), d(37.6, 43.6, G),
           d(52.0, 59.0, G)])
    # ---- its south side; upstairs the way out onto the terraces
    add("x", ZR, IX0, -XL - HP, F, FC, CREAM, [d(-60.0, -53.0), d(-44.0, -38.0)])
    add("x", ZR, XL + HP, IX1, F, FC, CREAM, [d(38.0, 44.0), d(54.0, 61.0)])
    add("x", ZR, IX0, -XL - HP, G, GC, STONE,
          [d(-60.0, -53.0, G), win(-51.6, -47.6, G + 2.6, G + 10.0), d(-39.0, -33.0, G)])
    add("x", ZR, XL + HP, IX1, G, GC, STONE,
          [d(32.0, 40.0, G, 10.0), win(44.0, 51.0, G + 2.6, G + 10.0), d(55.0, 61.0, G)])
    # ---- the lobby's sides (the third lift's car is a real one)
    add("z", -XL, ZR - HP, IZ1, F, FC, CREAM, [d(17.2, 22.8), d(38.6, 43.8, F, 10.0)])
    add("z", XL, ZR - HP, IZ1, F, FC, CREAM, [d(17.2, 22.8), d(37.8, 43.8)])
    add("z", -XL, ZR - HP, IZ1, G, GC, STONE, [win(37.0, 43.0, G + 3.4, G + 12.4)], out=-1)
    add("z", XL, ZR - HP, IZ1, G, GC, STONE,
          [win(19.0, 25.0, G + 3.4, G + 12.4), win(28.0, 34.0, G + 3.4, G + 12.4), win(37.0, 43.0, G + 3.4, G + 12.4)],
          out=1)
    add("z", SHAFT_X, SHAFT_Z - HP, IZ1, F, FC, CREAM)
    add("x", SHAFT_Z, SHAFT_X + HP, -XL - HP, F, FC, CREAM)
    # ---- between the studios
    add("z", XA, ZN + HP, ZS - HP, F, FC, CREAM, [d(-31.2, -25.6)])
    add("z", XA, ZN + HP, ZS - HP, G, GC, CREAM, [d(1.7, 7.3, G)])
    glass = win(-18.2, -6.4, BOOTH + 2.0, BOOTH + 9.2)
    for x in (XB, XC):
        add("z", x, ZN + HP, ZS - HP, F, GC, CREAM, [d(-17.8, -12.2), glass, d(1.7, 7.3, G)])
    add("z", XD, ZN + HP, ZS - HP, F, FC, CREAM, [d(-12.0, -6.0)])
    add("z", XD, ZN + HP, ZS - HP, G, GC, CREAM, [d(1.7, 7.3, G)])
    # ---- the back of the studios
    add("x", ZN, IX0, IX1, F, FC, CREAM, [d(-59.0, -53.0), d(-14.4, -8.6), d(3.7, 9.3), d(53.0, 59.0)])
    add("x", ZN, IX0, XA + HP, G, GC, STONE, [d(-59.0, -53.0, G)], out=-1)
    add("x", ZN, XA + HP, XB - HP, G, SR + 2.0, STONE, out=-1)
    add("x", ZN, XB - HP, XC + HP, G, GC, STONE, out=-1)
    add("x", ZN, XC + HP, XD - HP, G, SR + 2.0, STONE, [gap(17.4, 23.0, SR, SR + 9.0)], out=-1)
    add("x", ZN, XD - HP, IX1, G, GC, STONE, [d(53.0, 59.0, G)], out=-1)
    # ---- the artists' corridor and what opens off it
    add("x", ZK, -XT + HP, XT - HP, F, FC, CREAM,
          [d(-41.0, -35.4), d(-26.0, -20.4), gap(-14.4, -8.6, F, F + 10.0), d(-5.0, 1.0), d(6.0, 11.6),
           d(18.8, 24.4), d(35.4, 41.0)])
    for x, door in ((-30.0, True), (-15.4, False), (-7.6, False), (13.6, True), (30.0, True)):
        add("z", x, IZ0, ZK - HP, F, FC, CREAM, [d(-47.4, -41.8)] if door else [])
    for s in (-1.0, 1.0):
        add("z", s * XT, IZ0, ZN - HP, F, FC, CREAM, [gap(-38.4, -32.6, F, F + 10.0)])
        add("z", s * XT, IZ0, ZN - HP, G, NT - 1.2, STONE, [d(-38.3, -32.7, G)], out=-int(s))
    # ---- the President's office
    add("z", -46.0, ZR + HP, 34.0 + HP, G, OC, STONE, [d(18.6, 24.6, G), win(27.4, 32.0, G + 2.6, G + 9.0)], out=-1)
    add("x", 34.0, -46.0 + HP, -XL - HP, G, OC, STONE, [d(-42.0, -36.0, G), win(-33.6, -29.0, G + 2.6, G + 9.0)],
          out=1)
    # ---- the Works: the engine hall | the plant | the echo chamber | the mail room | the valve store
    add("x", 12.0, WX0, IX1, W, WC, "#8a8478",
          [d(-36.0, -29.0, W, 10.0), d(-14.0, -8.0, W), d(20.0, 27.0, W, 10.0), d(52.0, 58.0, W)])
    add("z", -8.0, 12.0 + HP, IZ1, W, WC, "#8a8478", [d(15.0, 21.0, W, 10.0), d(37.0, 43.0, W)])
    add("z", 34.0, 12.0 + HP, IZ1, W, WC, "#8a8478", [d(17.0, 23.0, W), d(36.0, 42.0, W)])
    add("z", 10.0, ZN + HP, 12.0 - HP, W, WC, "#8a8478", [d(-28.0, -22.0, W), d(4.0, 10.0, W)])
    add("z", -34.0, IZ0, ZK - HP, W, WC, "#8a8478")
    add("x", 1.4, 10.0 + HP, 40.0 - HP, W, WC, "#8a8478", [d(29.0, 35.0, W)])
    add("z", 40.0, ZN + HP, 12.0 - HP, W, WC, "#8a8478", [d(-24.0, -18.0, W), d(3.6, 9.6, W)])
    add("x", ZN, IX0, -XT - HP, W, WC, "#8a8478")
    add("x", ZN, WX0, IX1, W, WC, "#8a8478", [d(-44.0, -38.0, W), d(-4.0, 2.0, W), d(53.0, 59.0, W)])
    add("z", WX0 - HP, IZ0, IZ1, W, WC, "#8a8478", [d(-38.4, -32.8, W)])
    add("x", ZK, WX0, XT - HP, W, WC, "#8a8478", [d(-42.6, -36.8, W)])
    add("z", XT, IZ0, ZN - HP, W, WC, "#8a8478", [d(-38.4, -32.8, W)])
    return w


WX0 = -46.0 + HP                            # the Works' west wall (beyond it the tower's stair, and rock)


# ================================================================ the slabs
SLAB, SLAB_D = "#6a5c50", "#4c443e"
AISLES = [(1.6, ZS - HP, F), (-1.8, 1.6, 15.2), (-5.2, -1.8, 14.4), (-12.0, -5.2, PIT)]      # studio A, from the back
RISERS = [(1.0, ZS - HP, F), (-1.4, 1.0, 15.2), (-14.0, -1.4, SB), (-19.0, -14.0, 15.8), (-23.6, -19.0, 17.2),
          (-31.6, -23.6, 18.6)]                                                             # studio B
VOID_A = (-59.2, -48.0, -26.0, 2.0)         # the archive's light well
ARC_BRIDGE = (-17.0, -11.4)


def _slabs(b: ArenaArea) -> None:
    whole = (IX0, IX1, IZ0, IZ1)
    wells = [(s0, s1, LANE_N[0], LANE_S[1]) for s0, s1 in ((IX0, -WELL_X[0]), (WELL_X[0], IX1))]
    # ---- the fortieth floor
    floors(b, whole, [ARCHIVE, STUDIO_A, STUDIO_B, LOUNGE_R, DOWN_HOLE] + wells, F, 1.2, SLAB)
    floor(b, ARCHIVE, ARC, 1.2, SLAB)
    floor(b, LOUNGE_R, LOUNGE, 1.2, SLAB_D)
    for z0, z1, top in AISLES:
        bx(b, STUDIO_A[0], STUDIO_A[1], 12.4, top, z0, z1, "#7a3a34")
    bx(b, STUDIO_A[0], STUDIO_A[1], 12.4, STAGE, STUDIO_A[2], -12.0, HONEY_D)
    for z0, z1, top in RISERS:
        bx(b, STUDIO_B[0], STUDIO_B[1], 13.2, top, z0, z1, HONEY_D if z0 > -14.5 else INK_L)
    # the beams that carry the studios' walls down past their low floors
    # (where a wall of the Works stands under them there is no need of one)
    for x in (XA, XB, XD):
        bx(b, x - HP, x + HP, 12.4 if x < 0 else 13.2, 14.8, ZN + HP, ZS + HP, "#6a6256")
    for x0, x1, y in ((XA + HP, XB - HP, 12.4), (XC + HP, XD - HP, 13.2)):
        bx(b, x0, x1, y, 14.8, ZS - HP, ZS + HP, "#6a6256")
    # ---- the booth, between the floors
    floors(b, (LOCK[0], LOCK[1], -19.0, -5.4), [(3.4, LOCK[1], -8.0, -5.4)], BOOTH, 0.6, "#5a4a5e")
    # ---- upstairs
    floor(b, (IX0, -XL - HP, ZS - HP, ZR + HP), G, 1.2, SLAB)
    floor(b, (XL + HP, IX1, ZS - HP, ZR + HP), G, 1.2, SLAB)
    floor(b, (-XL - HP, XL + HP, ZS - HP, ZR - HP), G, 1.2, SLAB)
    floor(b, (-XL + HP, XL - HP, ZR - HP, ZR), G, 1.2, SLAB)
    floor(b, (IX0, -XL + HP, ZR + HP, IZ1), G, 1.2, STONE_D)
    floor(b, (-XL - HP, -XL + HP, ZR - HP, ZR + HP), G, 1.2, SLAB)
    floor(b, (XL - HP, XL + HP, ZR - HP, ZR + HP), G, 1.2, SLAB)
    floors(b, (XL - HP, IX1, ZR + HP, IZ1), [SKYLIGHT], G, 1.2, STONE_D)
    floors(b, (IX0, IX1, IZ0, ZN + HP), wells + [(XB - HP, XC + HP, ZN - HP, ZN + HP)], G, 1.2, SLATE)
    floor(b, (XB - HP, XC + HP, ZN - HP, ZN + HP), G, 1.2, SLATE)
    floor(b, (XD - HP, IX1, ZN + HP, ZS - HP), G, 1.2, SLAB)
    bx(b, XA - HP, XA + HP, FC, G, ZN + HP, ZS - HP, SLAB)
    floor(b, (LOCK[0], LOCK[1], -1.0, LOCK[3]), G, 1.2, SLAB)
    floor(b, (STUDIO_A[0], STUDIO_A[1], 0.0, STUDIO_A[3]), G, 1.0, WALNUT)            # the listeners' gallery
    floor(b, (HAUNT[0], BRIDGE_X[1], STUDIO_A[2], HAUNT[3]), G, 0.6, IRON)            # the haunted stair's landing
    floor(b, (BRIDGE_X[0], BRIDGE_X[1], HAUNT[3], 0.0), G, 0.4, IRON)                 # the lighting bridge
    floor(b, (STUDIO_B[0], STUDIO_B[1], 0.0, STUDIO_B[3]), G, 1.0, WALNUT)            # the organ loft
    # ---- the archive's iron galleries, and the bridge across the well
    x0, x1, z0, z1 = VOID_A
    for y in (ARC1, ARC2):
        for q in ((IX0, x0, z0, z1), (x1, ARCHIVE[1], z0, z1), (IX0, ARCHIVE[1], ARCHIVE[2], z0),
                  (IX0, ARCHIVE[1], z1, ARCHIVE[3])):
            floor(b, q, y, 0.4, "#3a7060")
    floor(b, (x0, x1, ARC_BRIDGE[0], ARC_BRIDGE[1]), ARC1, 0.4, "#3a7060")
    # ---- the roofs
    floor(b, STUDIO_A, SR, 1.2, SLATE)
    floor(b, STUDIO_B, SR, 1.2, SLATE)
    floor(b, (-XL - HP, XL + HP, ZS - HP, IZ1), R, 1.2, SLATE)
    floor(b, (IX0, -XL - HP, ZS - HP, ZR + HP), R, 1.2, SLATE)
    floor(b, (XL + HP, IX1, ZS - HP, ZR + HP), R, 1.2, SLATE)
    floor(b, (XB - HP, XC + HP, ZN - HP, ZS - HP), R, 1.2, SLATE)
    floors(b, (XD - HP, IX1, ZN - HP, ZS - HP), [(XM_STAIR[0] - 0.2, IX1, XM_STAIR[3], -2.0)], R, 1.2, SLATE)
    floors(b, (IX0, XA + HP, ZN - HP, ZS - HP), [LANTERN], R, 1.2, SLATE)
    for s in (-1.0, 1.0):
        lo, hi = sorted((s * IX1, s * (XT - HP)))
        floor(b, (lo, hi, IZ0, ZN - HP), NT, 1.2, SLATE)
    floor(b, (-46.4, -XL - HP, ZR + HP, 34.4), OR, 1.2, SLATE)
    # ---- the Works
    floor(b, (WX0, IX1, IZ0, IZ1), W, 1.2, "#5a5a60")
    floor(b, (IX0, -XT - HP, IZ0, ZN - HP), W, 1.2, "#5a5a60")
    floor(b, (-XT - HP, WX0, IZ0, IZ1), W, 1.2, "#5a5a60")


LANTERN = (-60.0, -47.2, -26.0, 2.0)        # the glass over the archive's well


# ================================================================ the stairs
def _tower(b: ArenaArea, s: float, hue: str, nose: str) -> None:
    """A stair tower at one back corner: up from the Works past the fortieth
    to the back roof, two flights to a floor round an open well."""
    n0, n1, n2 = (s * v for v in WELL_X)
    lx0, lx1 = sorted((n1, n2))
    for y in (W, F):
        steps(b, "x", n0, n1, LANE_S[0], LANE_S[1], y, y + 8.0, hue, solid=W if y == W else None, nose=nose)
        steps(b, "x", n1, n0, LANE_N[0], LANE_N[1], y + 8.0, y + 16.0, hue, nose=nose)
        bx(b, lx0, lx1, W if y == W else y + 6.8, y + 8.0, LANE_N[0], LANE_S[1], hue)
        climb(b, "x", n0, n1, LANE_S[1] + 0.02, y, y + 8.0, CHROME, t=0.2)
        climb(b, "x", n0, n1, LANE_S[0] - 0.1, y, y + 8.0, CHROME, t=0.2)
        climb(b, "x", n1, n0, LANE_N[1] + 0.1, y + 8.0, y + 16.0, CHROME, t=0.18)
        # (on the fortieth the next flight's own banister starts it off)
        lo, hi = sorted((n0 + s * (4.8 if y == W else 0.0), n2))
        guard(b, "x", LANE_S[1] + 0.02, lo, hi, y + 16.0, t=0.2)
    lo, hi = LANE_S
    guard(b, "z", n0 - s * 0.12, lo, hi, G, t=0.2)


def _stairs(b: ArenaArea) -> None:
    # ---- the grand stair, its treads lit, and the way down to the Works under it
    x0, x1, top, foot = GRAND
    steps(b, "z", foot, top, x0, x1, F, G, INK, solid=F, low=6, nose=AMBER, tread="#a02438")
    for x in (x0 - 0.16, x1 + 0.16):
        climb(b, "z", foot, top, x, F, G, "#e8f4ff", GOLD, t=0.24, skip=1)
    for i in range(12):
        z = foot - 1.6 * (i + 0.5)
        y = F + 16.0 * (i + 1) / 12.0
        for x, s in ((x0, -1.0), (x1, 1.0)):
            q = sorted((x + s * 0.02, x + s * 0.09))
            ghost(b, q[0], q[1], y - 0.34, y - 0.06, z - 0.8, z + 0.8, GOLD, material="metal")
            if i < 6 and i % 2:
                flat(b, "x+" if s > 0 else "x-", x, z + 0.8, F + (y - F) * 0.42, 2.6, (y - F) * 0.62, JADE_D, "onair_rays", t=0.06)
    guard(b, "x", 15.84, LOBBY[0], x0 - 0.3, G, "#e8f4ff", GOLD, posts=GOLD)
    guard(b, "x", 15.84, x1 + 0.3, LOBBY[1], G, "#e8f4ff", GOLD, posts=GOLD)
    x0, x1, top, foot = DOWN
    steps(b, "z", foot, top, x0, x1, W, F, "#5e6470", solid=W, low=5, nose=ORANGE)
    for x in (x0 - 0.14, x1 + 0.14):
        climb(b, "z", foot, top, x, W, F, STEEL, STEEL, t=0.2)
        guard(b, "z", x, top, 25.5, F, "#e8f4ff", GOLD, t=0.24)
    # ---- the lock: up to the booth from either end, and from the booth upstairs
    lx = (LOCK[0], 2.8)
    steps(b, "z", 3.0, -5.4, lx[0], lx[1], F, BOOTH, WALNUT, rise=1.5, solid=F, nose=WARM)
    steps(b, "z", -27.4, -19.0, lx[0], lx[1], F, BOOTH, WALNUT, rise=1.5, solid=F, nose=WARM)
    climb(b, "z", 3.0, -5.4, lx[1] + 0.14, F, BOOTH, "#a8c8d8", rise=1.5, t=0.24)
    climb(b, "z", -27.4, -19.0, lx[1] + 0.14, F, BOOTH, "#a8c8d8", rise=1.5, t=0.24)
    steps(b, "z", -8.0, -1.0, 3.4, LOCK[1], BOOTH, G, WALNUT, solid=24.4, nose=WARM)
    climb(b, "z", -8.0, -1.0, 3.24, BOOTH, G, "#a8c8d8", t=0.22)
    guard(b, "x", -0.84, LOCK[0], 3.3, G, t=0.24)
    # ---- the haunted staircase: it does go somewhere
    steps(b, "z", HAUNT[2], HAUNT[3], HAUNT[0], HAUNT[1], STAGE, G, "#4a3a5e", solid=STAGE, low=5, tread="#6a2a4a")
    climb(b, "z", HAUNT[2], HAUNT[3], HAUNT[1] + 0.16, STAGE, G, "#3a2a4a", "#8a6a9a", glass=False, t=0.24)
    guard(b, "x", HAUNT[3] + 0.16, HAUNT[1], BRIDGE_X[0], G, IRON, STEEL, t=0.24, glass=False)
    guard(b, "z", BRIDGE_X[1] - 0.16, STUDIO_A[2], 0.0, G, "#a8c8d8", STEEL, t=0.24)
    guard(b, "z", BRIDGE_X[0] + 0.16, HAUNT[3] + 0.3, 0.0, G, "#a8c8d8", STEEL, t=0.24)
    guard(b, "x", 0.16, STUDIO_A[0], BRIDGE_X[0], G, WALNUT, GOLD, glass=False)
    guard(b, "x", 0.16, BRIDGE_X[1], STUDIO_A[1], G, WALNUT, GOLD, glass=False)
    guard(b, "x", 0.16, STUDIO_B[0], STUDIO_B[1], G, INK, GOLD, glass=False)
    # ---- the archive: up to the bridge across the well, and on up from it
    ax0, ax1, az0, az1 = VOID_A
    steps(b, "z", ARC_BRIDGE[1] + 9.0, ARC_BRIDGE[1], ax0, ax0 + 6.0, ARC, ARC1, "#3a7060", th=0.6, nose=AMBER)
    steps(b, "z", ARC_BRIDGE[0], ARC_BRIDGE[0] - 9.0, ax0, ax0 + 6.0, ARC1, ARC2, "#3a7060", th=0.6, nose=AMBER)
    climb(b, "z", ARC_BRIDGE[1] + 9.0, ARC_BRIDGE[1], ax0 + 6.14, ARC, ARC1, "#8ae0c8", BRASS, t=0.2)
    climb(b, "z", ARC_BRIDGE[1] + 9.0, ARC_BRIDGE[1], ax0 + 0.1, ARC, ARC1, "#8ae0c8", BRASS, t=0.2)
    climb(b, "z", ARC_BRIDGE[0], ARC_BRIDGE[0] - 9.0, ax0 + 6.14, ARC1, ARC2, "#8ae0c8", BRASS, t=0.2)
    rail = dict(c="#8ae0c8", cap=BRASS, t=0.24, posts=BRASS)
    guard(b, "z", ax0 - 0.12, az0, az1, ARC1, gaps=[ARC_BRIDGE], **rail)
    guard(b, "z", ax1 + 0.12, az0, az1, ARC1, gaps=[ARC_BRIDGE], **rail)
    guard(b, "x", az0 - 0.12, ax0, ax1, ARC1, **rail)
    guard(b, "x", az1 + 0.12, ax0, ax1, ARC1, **rail)
    guard(b, "x", ARC_BRIDGE[1] - 0.14, ax0 + 6.3, ax1, ARC1, **rail)
    guard(b, "x", ARC_BRIDGE[0] + 0.14, ax0 + 6.3, ax1, ARC1, **rail)
    guard(b, "z", ax0 - 0.12, az0, az1, ARC2, **rail)
    guard(b, "z", ax1 + 0.12, az0, az1, ARC2, **rail)
    guard(b, "x", az0 - 0.12, ax0 + 6.3, ax1, ARC2, **rail)
    guard(b, "x", az1 + 0.12, ax0, ax1, ARC2, **rail)
    # ---- the two towers
    _tower(b, -1.0, "#2f7a5e", "#7affc0")
    _tower(b, 1.0, "#a03a30", "#ffb08a")
    # ---- out of the transmitter room onto the roof
    x0, x1, foot, top = XM_STAIR
    steps(b, "z", foot, top, x0, x1, G, R, "#4a4a72", solid=G, low=3, nose=VGLOW)
    climb(b, "z", foot, top, x0 - 0.14, G, R, "#b8a8ff", t=0.22)
    guard(b, "z", x0 - 0.12, top, -2.0, R, "#a8c8d8", STEEL, t=0.22)
    guard(b, "x", -1.86, x0 - 0.2, x1, R, "#a8c8d8", STEEL, t=0.22)
    # ---- down off the mast deck onto the studio roofs
    for a, c in ((-15.0, -9.0), (15.0, 21.0)):
        steps(b, "z", 1.2, ZS - HP, a, c, SR, R, "#4a5470", rise=1.2, solid=SR, nose=REDGLOW)
        for x in (a - 0.14, c + 0.14):
            climb(b, "z", 1.2, ZS - HP, x, SR, R, "#a8c8d8", STEEL, rise=1.2, t=0.22)
    # ---- up behind the letters, at either end
    for s in (-1.0, 1.0):
        lo, hi = sorted((s * 19.8, s * 25.4))
        steps(b, "z", 29.3, 38.3, lo, hi, R, CAT, "#3a4056", th=0.6, nose=REDGLOW)
        climb(b, "z", 29.3, 38.3, s * 19.66, R, CAT, "#a8c8d8", STEEL, t=0.22)
        climb(b, "z", 29.3, 38.3, s * 25.5, R, CAT, "#a8c8d8", STEEL, t=0.18)
    # ---- the fire stair up the back wall: the Works, the fortieth, the back
    # roof, and from there the studio roofs
    iron = dict(th=0.5, nose="")
    zf = (FIRE_Z[0] + 0.5, FIRE_Z[1])
    steps(b, "x", FIRE_1[0], FIRE_1[1], zf[0], zf[1], W, F, "#7a3a34", **iron)
    steps(b, "x", FIRE_2[0], FIRE_2[1], zf[0], zf[1], F, G, "#7a3a34", **iron)
    for run, y0 in ((FIRE_1, W), (FIRE_2, F)):
        climb(b, "x", run[0], run[1], FIRE_Z[0] + 0.3, y0, y0 + 16.0, "#8a4a40", "#c8584a", glass=False, t=0.24)
    for x0, x1, y in ((-44.0, FIRE_1[0], W), (FIRE_1[1], FIRE_2[0], F), (FIRE_2[1], 18.0, G)):
        bx(b, x0, x1, y - 0.5, y, FIRE_Z[0], FIRE_Z[1], "#6a322c")
        guard(b, "x", FIRE_Z[0] + 0.3, x0, x1, y, "#8a4a40", "#c8584a", glass=False, t=0.24)
    guard(b, "z", -43.86, FIRE_Z[0] + 0.5, FIRE_Z[1], W, "#8a4a40", "#c8584a", glass=False, t=0.24)
    guard(b, "z", 17.86, FIRE_Z[0] + 0.5, FIRE_Z[1], G, "#8a4a40", "#c8584a", glass=False, t=0.24)
    x0, x1 = FIRE_3
    steps(b, "x", x0, x1, -38.0, ZN - HP, G, SR, "#7a3a34", **iron)
    climb(b, "x", x0, x1, -38.14, G, SR, "#8a4a40", "#c8584a", glass=False, t=0.24)
    bx(b, 17.0, x1, SR - 0.5, SR, -38.3, ZN - HP, "#6a322c")
    guard(b, "x", -38.14, 17.0, x1, SR, "#8a4a40", "#c8584a", glass=False, t=0.24)
    guard(b, "z", 17.14, -38.0, ZN - HP, SR, "#8a4a40", "#c8584a", glass=False, t=0.24)
    for x in (17.4, 22.8):
        b.cyl([x, (G + SR - 0.5) / 2.0, -37.7], [0.7, SR - 0.5 - G, 0.7], "#6a322c", material="metal")


def _shell(b: ArenaArea) -> None:
    """The balcony under the letters, the catwalk behind them, the parapets
    and rails of the roofs."""
    bx(b, -9.0, 9.0, F - 1.2, F, Z1, 54.0, STONE_D, studs=True)
    for s in (-1.0, 1.0):
        lo, hi = sorted((s * 8.2, s * 9.0))
        bx(b, lo, hi, F, F + 3.4, Z1, 54.0, STONE)
    bx(b, -8.2, 8.2, F, F + 3.4, 53.2, 54.0, STONE)
    bx(b, -9.3, 9.3, F + 3.4, F + 3.8, 53.0, 54.2, STONE_L)
    for s in (-1.0, 1.0):
        lo, hi = sorted((s * 8.0, s * 9.3))
        bx(b, lo, hi, F + 3.4, F + 3.8, Z1, 53.0, STONE_L)
    for k, w in enumerate((8.4, 6.6, 4.4)):                   # the corbels under it
        bx(b, -w, w, F - 2.4 - k * 1.4, F - 1.2 - k * 1.4, Z1, 53.0 - k * 2.2, STONE if k % 2 else STONE_L)
    # the mast deck's sides, over the terraces
    for s in (-1.0, 1.0):
        at = s * XL
        bx(b, at - HP, at + HP, R, R + 3.2, ZR + HP, IZ1, STONE)
        bx(b, at - 0.6, at + 0.6, R + 3.2, R + 3.6, ZR + HP, IZ1, STONE_L)
        lo, hi = sorted((s * (XL + HP), s * IX1))
        bx(b, lo, hi, R, R + 3.2, ZR - HP, ZR + HP, STONE)
        bx(b, lo, hi, R + 3.2, R + 3.6, ZR - 0.6, ZR + 0.6, STONE_L)
    # its back edge, over the studio roofs, open at the steps
    edge = dict(c="#a8c8d8", cap=STEEL, t=0.24)
    guard(b, "x", ZS - 0.2, XA + HP, XB - HP, R, gaps=[(-15.2, -8.8)], **edge)
    guard(b, "x", ZS - 0.2, XC + HP, XD - HP, R, gaps=[(14.8, 21.2)], **edge)
    guard(b, "z", XB - 0.2, ZN, ZS - HP, R, **edge)
    guard(b, "z", XC + 0.2, ZN, ZS - HP, R, **edge)
    guard(b, "x", ZN - 0.2, XB - 0.2, XC + 0.2, R, **edge)
    guard(b, "z", XD - 0.2, ZN, ZS - HP, R, **edge)
    guard(b, "x", ZN - 0.2, XD - 0.2, IX1, R, **edge)
    guard(b, "z", XA + 0.2, ZN, ZS - HP, R, **edge)
    guard(b, "x", ZN - 0.2, IX0, XA + 0.2, R, **edge)
    # the catwalk behind the letters
    bx(b, -25.4, 25.4, CAT - 0.5, CAT, 38.3, 43.8, "#4a5470")
    guard(b, "x", 38.46, -19.6, 19.6, CAT, "#a8c8d8", STEEL, t=0.24)
    guard(b, "x", 43.6, -25.4, 25.4, CAT, "#a8c8d8", STEEL, t=0.24)
    for s in (-1.0, 1.0):
        guard(b, "z", s * 25.24, 38.3, 43.4, CAT, "#a8c8d8", STEEL, t=0.24)
    for x in (-18.6, -6.4, 6.4, 18.6):
        for z in (39.0, 43.2):
            b.cyl([x, (R + CAT - 0.5) / 2.0, z], [0.8, CAT - 0.5 - R, 0.8], IRON, material="metal")


# ================================================================ the fortieth floor
SHOWS = [("a", "MURDER ON THE EXPRESS"), ("b", "THE PARAGON GHOST"), ("c", "THE BLUE PARROT"), ("d", "CURSE OF THE TOMB"),
         ("e", "FATHOMS OF FEAR"), ("f", "DEATH IN THE CLOUDS"), ("g", "THE MANOR AT MIDNIGHT"), ("h", "QUIVER HOUR")]


def _on_air(b: ArenaArea, look: str, at: float, u: float, y: float, w: float = 5.0, ears: bool = True) -> None:
    """The lamp over a studio's door: a chrome box; its glass is lit by the
    rules (the ``onair_lamp`` rig draws the face)."""
    h = w * 0.42
    flat(b, look, at, u, y, w + 0.5, h + 0.5, CHROME, t=0.7, off=0.0, material="metal")
    for s in (-1.0, 1.0) if ears else ():
        flat(b, look, at, u + s * (w / 2.0 + 0.55), y, 0.3, h * 0.7, INK, t=0.5, off=0.0)
    ox, oz = OUT[look]
    p = (at + ox * 0.74, y, u) if ox else (u, y, at + oz * 0.74)
    rig(b, "onair_lamp", p[0], p[1], p[2], yaw=TURN[look], w=w, h=h)


def _radio(b: ArenaArea, x: float, y: float, z: float, look: str, name: str, kind: str = "console") -> None:
    """A wireless set, and where the narrator is heard from.  ``kind``: a
    "console" on the floor, a "table" set on something, a "horn" on a wall."""
    n = len(b.points.get("radio") or [])
    q = QUARTER[look]
    if kind == "console":
        stamp(b, [B(0.0, 0.0, 0.0, 3.4, 0.4, 1.9, WALNUT_D), B(0.0, 0.4, -0.05, 3.0, 4.2, 1.6, HONEY_D),
                  B(-1.62, 0.4, 0.0, 0.3, 4.4, 1.8, WALNUT), B(1.62, 0.4, 0.0, 0.3, 4.4, 1.8, WALNUT),
                  B(0.0, 4.6, 0.0, 3.6, 0.3, 1.9, WALNUT), B(0.0, 4.9, 0.0, 2.4, 0.3, 1.5, WALNUT_D),
                  B(0.0, 0.7, 0.76, 2.5, 2.1, 0.06, "#3a2410", dec="onair_cloth", ghost=True)], x, z, y, q)
        top, out = y + 3.75, 0.8
        size = 2.4
    elif kind == "table":
        stamp(b, [B(0.0, 0.0, 0.0, 2.2, 1.9, 1.2, HONEY_D), B(0.0, 1.9, 0.0, 1.6, 0.4, 1.1, HONEY_D),
                  B(0.0, 2.3, 0.0, 0.9, 0.3, 1.0, HONEY_D),
                  B(0.0, 1.0, 0.61, 1.4, 1.1, 0.05, "#3a2410", dec="onair_cloth", ghost=True)], x, z, y, q)
        top, out, size = y + 0.56, 0.62, 1.4
    else:
        stamp(b, [B(0.0, -0.6, 0.0, 1.8, 1.8, 1.2, IRON), M("bell", 0.0, -0.5, 1.2, 3.0, 1.6, 3.0, GOLD_D, ghost=True)][:1],
              x, z, y, q)
        top, out, size = y + 0.3, 0.62, 1.2
    ox, oz = OUT[look]
    rig(b, "onair_radio", x + ox * out, top, z + oz * out, yaw=TURN[look], w=size, i=n, horn=1 if kind == "horn" else 0)
    b.mark("radio", x + ox * 3.0, y if kind == "console" else round(y), z + oz * 3.0, i=n, name=name,
           at=b.at(x, top, z))


def _corridor(b: ArenaArea, walls: Walls) -> None:
    """The grand corridor: walnut below, cream panels above, a ribbon of
    light, the house carpet; the lamps over the studios' doors."""
    for r, doors in ((CORR_W, -1.0), (CORR_E, 1.0)):
        dress(b, walls, r, F, FC, CREAM, "onair_panel", sides=("z-", "z+", "x-" if doors < 0 else "x+"), bay=7.4,
              dado=WALNUT, dado_h=3.6, line=GOLD, crown=WALNUT, crown_h=1.2, cove=AMBER, fall=5.0)
        coat(b, r, F, BURGUNDY, "onair_carpet", 7.2)
        under(b, r, FC, IVORY, "onair_coffer", 7.2)
        lo, hi = r[0], r[1]
        n = 4
        for k in range(n):
            x = lo + (hi - lo) * (k + 0.5) / n
            lamp(b, x, FC, 12.0, 2.6, 3.4, floor_y=F)
        # the arch into the lobby: three stepped frames, gold and black
        s = doors
        for k, (w, h, c) in enumerate(((0.5, 1.3, GOLD), (0.9, 2.1, INK), (1.3, 2.9, GOLD_D))):
            at0, at1 = sorted((s * (XL - 0.5 + k * 0.45), s * (XL - 0.05 + k * 0.45)))
            m = "metal" if c != INK else ""
            bx(b, at0, at1, F, FC - 0.04, ZS + HP, ZS + HP + w * 0.7, c, material=m)
            bx(b, at0, at1, F, FC - 0.04, ZR - HP - w * 0.7, ZR - HP, c, material=m)
            ghost(b, at0, at1, FC - h, FC - 0.04, ZS + HP + w * 0.7, ZR - HP - w * 0.7, c, material=m)
    # upstairs, the same walk: jade and gold
    for r, side in (((IX0, -XL - HP, ZS + HP, ZR - HP), "x-"), ((XL + HP, IX1, ZS + HP, ZR - HP), "x+")):
        dress(b, walls, r, G, GC, "#d8f0e0", "onair_panel", sides=("z-", "z+", side), bay=7.4, dado=JADE_D, dado_h=3.6,
              line=GOLD, crown=JADE_D, crown_h=1.2, cove="#c8ffe8", hue="g", fall=5.0)
        coat(b, r, G, JADE_D, "onair_carpet", 7.2)
        under(b, r, GC, IVORY, "onair_coffer", 7.2)
        for k in range(4):
            lamp(b, r[0] + (r[1] - r[0]) * (k + 0.5) / 4, GC, 12.0, 2.6, 3.4, floor_y=G)
    # the lamps over the studios' doors, on the corridor's side and in the lobby
    for x in (-35.6, -11.4, 17.4, 40.6):
        _on_air(b, "z+", ZS + HP, x, F + DOOR + 2.0, 5.2)
        for dx in (-3.4, 3.4):                                 # pilasters of black glass beside them
            flat(b, "z+", ZS + HP, x + dx, F + 5.4, 0.5, 10.8, INK, t=0.18)
            flat(b, "z+", ZS + HP, x + dx, F + 5.4, 0.12, 10.2, REDGLOW, t=0.06, off=0.18, material="neon")
    for x, y, t in ((-35.6, F, "STUDIO A"), (-11.4, F, "STUDIO A"), (17.4, F, "STUDIO B"), (40.6, F, "STUDIO B")):
        flat(b, "z+", ZS + HP, x, F + DOOR + 0.5 + 3.9, 4.4, 1.0, INK, sign(t, INK, GOLD, 4.4), t=0.12)
    # the shows on the walls: the other places' names are on them
    posters = [("z+", ZS + HP, -48.6, 0), ("z-", ZR - HP, -49.0, 1), ("z-", ZR - HP, -34.6, 2), ("z+", ZS + HP, 47.6, 3),
               ("z-", ZR - HP, 34.4, 4), ("z-", ZR - HP, 49.0, 5)]
    for look, at, u, k in posters:
        framed(b, look, at, u, F + 8.0, 4.0, 5.6, "onair_show_%s" % SHOWS[k][0], GOLD)
        sconce(b, look, at, u + 3.6, F + 8.2)
        sconce(b, look, at, u - 3.6, F + 8.2)
    for x0, x1 in ((-46.0, -42.0), (30.8, 34.8), (45.6, 49.6)):     # benches under them
        stamp(b, _bench(x1 - x0), (x0 + x1) / 2.0, ZR - HP - 0.95, F, 2)
    rig(b, "wd_walker", 0.0, F, 10.4, look="usher", carry="tray", speed=5.0, pause=2.6, seed=2,
        path=[(-59.0, F, 10.6), (-26.0, F, 11.4), (26.0, F, 11.4), (59.0, F, 10.6)])
    rig(b, "wd_walker", 0.0, G, 13.6, look="maid", carry="mop", speed=2.6, pause=3.0, seed=5,
        path=[(-58.0, G, 13.4), (-28.0, G, 13.4)])
    for x in (-62.6, 62.6):
        place(b, "fern", x, 14.4, F, hide=False)
        place(b, "fern", x, 9.6, F, hide=False)


def _bench(w: float, c: str = CORAL) -> List[Part]:
    return [B(0.0, 0.0, 0.0, w, 0.5, 1.5, INK), RB(0.0, 0.5, 0.1, w - 0.1, 1.1, 1.5, c, dec="onair_quilt"),
            B(-w / 2.0 + 0.2, 0.5, 0.0, 0.3, 1.5, 1.6, CHROME, m="metal"),
            B(w / 2.0 - 0.2, 0.5, 0.0, 0.3, 1.5, 1.6, CHROME, m="metal")]


def _armchair(c: str = JADE) -> List[Part]:
    """A round-shouldered club chair, its arms stepped."""
    return [B(0.0, 0.0, 0.0, 3.0, 0.4, 2.7, INK), RB(0.0, 0.4, 0.2, 2.0, 1.2, 2.1, c),
            RB(0.0, 0.4, -1.0, 3.0, 3.2, 0.7, c), RB(-1.25, 0.4, 0.1, 0.6, 2.0, 2.4, c),
            RB(1.25, 0.4, 0.1, 0.6, 2.0, 2.4, c), B(-1.25, 2.4, 0.1, 0.5, 0.12, 2.2, CHROME, m="metal"),
            B(1.25, 2.4, 0.1, 0.5, 0.12, 2.2, CHROME, m="metal")]


def _lobby(b: ArenaArea, walls: Walls) -> None:
    x0, x1, z0, z1 = LOBBY
    # ---- the walls: two storeys of black glass and honey veneer, the gallery's band between
    hall = (x0, x1, ZR, z1)
    dress(b, walls, hall, F, GC, HONEY, "onair_veneer", sides=("x-", "x+", "z+"), bay=6.0, dado=INK, dado_h=4.0,
          line=GOLD, rib=GOLD, crown=INK, crown_h=2.0, cove=AMBER, fall=9.0)
    dress(b, walls, (x0, x1, z0, ZR - HP), F, FC, HONEY, "onair_veneer", sides=("z-",), bay=6.0, dado=INK, dado_h=4.0,
          line=GOLD, crown=INK, crown_h=0.8, cove=AMBER, fall=5.0)
    dress(b, walls, (x0, x1, z0, ZR - HP), G, GC, "#123a44", "", sides=("z-",), bay=6.0, dado=INK, dado_h=1.2, line=GOLD)
    # ---- the mural: the Spirit of the Ether, over the gallery
    mx0, mx1, my0, my1 = -17.4, 17.4, G + 1.3, GC - 0.5
    for i in range(6):
        for j in range(2):
            a, e = mx0 + (mx1 - mx0) * i / 6.0, mx0 + (mx1 - mx0) * (i + 1) / 6.0
            ya, yb = my1 - (my1 - my0) * (j + 1) / 2.0, my1 - (my1 - my0) * j / 2.0
            flat(b, "z+", z0, (a + e) / 2.0, (ya + yb) / 2.0, e - a, yb - ya, "#123a44", "onair_mural_%d_%d" % (i, j),
                 t=0.06, off=0.1)
    for y in (my0, my1):
        flat(b, "z+", z0, 0.0, y, mx1 - mx0 + 0.8, 0.3, GOLD, t=0.18, off=0.0, material="metal")
    for x in (mx0, mx1):
        flat(b, "z+", z0, x, (my0 + my1) / 2.0, 0.3, my1 - my0 - 0.3, GOLD, t=0.18, off=0.0, material="metal")
    # ---- floors: jade terrazzo, a gold star under the globe, the runner from the balcony to the stair
    skip = [(LOUNGE_R[0] - 0.6, LOUNGE_R[1] + 0.6, LOUNGE_R[2] - 0.6, LOUNGE_R[3] + 0.6),
            (DOWN_HOLE[0], DOWN_HOLE[1], DOWN_HOLE[2], 35.2), (GRAND[0], GRAND[1], 25.6, 35.2), (-7.0, 7.0, 35.2, z1)]
    coat(b, (x0, x1, z0, z1), F, JADE, "onair_terrazzo", 5.0, skip=skip)
    coat(b, (-7.0, 7.0, 35.2, z1), F, "#a02438", "onair_carpet", 7.0)
    coat(b, (x0, x1, z0, ZR - HP), G, JADE_D, "onair_carpet", 7.2)
    under(b, (x0, x1, z0, ZR), FC, IVORY, "onair_coffer", 7.4)
    under(b, (x0, x1, z0, z1), GC, MIDNIGHT, "onair_rays", 12.9)
    tray(b, (x0, x1, z0, z1), GC, INK, [(1.4, 1.9, INK), (2.6, 1.3, GOLD_D), (3.8, 0.7, INK)], AMBER)
    # ---- the gallery's edge: a band of black and gold, lamps under it
    for a, e in ((x0, GRAND[0]), (GRAND[1], x1)):
        ghost(b, a, e, FC - 0.5, G - 0.02, ZR + 0.02, ZR + 0.14, INK)
        for y in (FC - 0.2, G - 0.35):
            ghost(b, a, e, y, y + 0.16, ZR + 0.14, ZR + 0.24, GOLD, material="metal")
    for x in (-22.6, -10.6, 10.6, 22.6):
        column(b, x, 17.2 if abs(x) > 20 else 16.9, F, FC, 2.0, INK, GOLD, AMBER)
    for x in (-16.6, 16.6):
        lamp(b, x, FC, 12.0, 2.2, 3.6, floor_y=F)
        lamp(b, x, GC, 12.0, 3.0, 3.6, floor_y=G)
    # ---- between the tall windows, fluted piers with a light at the head
    for x in (-25.0, -16.7, -7.0, 7.0, 16.7, 25.0):
        w = 1.0 if abs(x) > 20 else (1.6 if abs(x) > 10 else 3.2)
        flat(b, "z-", z1, x, (F + GC) / 2.0 - 1.0, w, GC - F - 2.4, GOLD_D, "onair_flute", t=0.18, material="metal")
        flat(b, "z-", z1, x, GC - 4.4, w + 0.4, 1.6, AMBER, t=0.3, material="neon")
        flat(b, "z-", z1, x, F + 0.6, w + 0.5, 1.2, INK, t=0.3)
    # ---- the lifts: two shut, the third open with its boy
    for k, z in enumerate((27.2, 34.2, 41.2)):
        for s in (-1.0, 1.0):                                  # the frame: stepped black glass
            flat(b, "x+", -XL + HP, z + s * 3.1, F + 5.6, 0.7, 11.2, INK, t=0.18)
            flat(b, "x+", -XL + HP, z + s * 2.92, F + 5.0, 0.2, 10.0, GOLD, t=0.08, off=0.14, material="metal")
        flat(b, "x+", -XL + HP, z, F + 10.9, 6.9, 1.6, INK, t=0.42)
        flat(b, "x+", -XL + HP, z, F + 13.3, 4.6, 2.7, GOLD_D, "onair_liftdial", t=0.3, material="metal")
        flat(b, "x+", -XL + HP, z, F + 10.9, 1.8, 1.0, INK, sign("LIFT %d" % (k + 1), INK, GOLD, 1.8), t=0.5)
        rig(b, "onair_dial", -XL + HP + 0.36, F + 12.3, z, yaw=TURN["x+"], i=k, r=1.7)
        if k < 2:
            for s in (-1.0, 1.0):
                flat(b, "x+", -XL + HP, z + s * 1.36, F + 5.0, 2.7, 10.0, BRASS, "onair_liftdoor", t=0.16, material="metal")
    bx(b, -31.2, -26.4, F + 10.0, FC, 38.4, 44.0, INK)            # the car's roof and what is over it
    for q in ((-31.6, -31.2, 38.0, 44.4), (-31.2, -26.4, 38.0, 38.4), (-31.2, -26.4, 44.0, 44.4)):
        bx(b, q[0], q[1], F, FC, q[2], q[3], WALNUT)
    flat(b, "x+", -31.2, 41.2, F + 5.0, 5.6, 9.6, HONEY, "onair_veneer")
    flat(b, "z+", 38.4, -28.8, F + 5.0, 4.6, 9.6, "#c8d8e0", "onair_flute", material="metal")
    flat(b, "z-", 44.0, -28.8, F + 5.0, 4.6, 9.6, "#c8d8e0", "onair_flute", material="metal")
    ghost(b, -30.2, -27.6, F + 9.6, F + 10.0, 39.8, 42.6, WARM, material="neon")
    coat(b, (-31.2, -26.0, 38.4, 44.0), F, BURGUNDY, "onair_carpet", 5.0)
    pool(b, -28.8, 41.2, F, 5.2, 5.4)
    rig(b, "onair_lift", -XL - HP + 0.1, F, 41.2, yaw=TURN["x+"], w=5.0, h=9.6)
    rig(b, "wd_npc", -30.0, F, 39.6, TURN["x+"] + 0.4, act="stand", look="porter", seed=4)
    b.mark("lift", -28.6, F, 41.6)
    # ---- the letter chute between the doors: post falling forty floors
    bx(b, 25.0, 25.6, F, G + 4.0, 24.6, 25.2, BRASS, material="metal")
    ghost(b, 24.9, 25.0, F + 3.0, G + 4.0, 24.7, 25.1, "#cfe8ff", material="glass", alpha=0.5)
    bx(b, 24.0, 25.6, F, F + 3.4, 24.0, 25.8, BRASS, material="metal")
    flat(b, "x-", 24.0, 24.9, F + 2.2, 1.3, 1.0, RED_D, sign("U.S. MAIL", RED_D, GOLD, 1.3), t=0.08)
    rig(b, "onair_chute", 24.9, F + 3.6, 24.9, top=G + 3.4)
    # ---- the lounge: two steps down, a horseshoe of sofas round a lit table
    lx0, lx1, lz0, lz1 = LOUNGE_R
    for k, (y, inset) in enumerate(((LOUNGE + 1.2, 1.5),)):
        for q in carve(LOUNGE_R, [(lx0 + inset, lx1 - inset, lz0 + inset, lz1 - inset)]):
            bx(b, q[0], q[1], LOUNGE, y, q[2], q[3], INK)
            coat(b, q, y, "#a02438")
    coat(b, (lx0 + 1.5, lx1 - 1.5, lz0 + 1.5, lz1 - 1.5), LOUNGE, NAVY, "onair_carpet", 5.6)
    for q in ((lx0 - 0.5, lx0, lz0 - 0.5, lz1 + 0.5), (lx1, lx1 + 0.5, lz0 - 0.5, lz1 + 0.5), (lx0, lx1, lz0 - 0.5, lz0),
              (lx0, lx1, lz1, lz1 + 0.5)):
        coat(b, q, F, GOLD)
    for q in ((lx0 + 0.02, lx0 + 0.1, lz0 + 0.3, lz1 - 0.3), (lx1 - 0.1, lx1 - 0.02, lz0 + 0.3, lz1 - 0.3)):
        neon(b, q[0], q[1], F - 0.5, F - 0.2, q[2], q[3], AMBER)
    for q in ((lx0 + 0.3, lx1 - 0.3, lz0 + 0.02, lz0 + 0.1), (lx0 + 0.3, lx1 - 0.3, lz1 - 0.1, lz1 - 0.02)):
        neon(b, q[0], q[1], F - 0.5, F - 0.2, q[2], q[3], AMBER)
    cx, cz = (lx0 + lx1) / 2.0, (lz0 + lz1) / 2.0
    stamp(b, _armchair(CORAL), cx + 3.6, cz - 3.2, LOUNGE, 3)
    stamp(b, _armchair(CORAL), cx + 3.6, cz + 3.2, LOUNGE, 3)
    stamp(b, _armchair(CORAL), cx - 3.6, cz + 3.4, LOUNGE, 1)
    b.cyl([cx, LOUNGE + 0.9, cz], [3.0, 1.8, 3.0], INK)
    b.cyl([cx, LOUNGE + 1.9, cz], [3.6, 0.2, 3.6], "#ffe8b8", collide=False, material="neon")
    pool(b, cx, cz, LOUNGE, 11.0, 11.0, "a")
    # ---- the desk by the kitchen door, the kiosk in the corner by the windows
    stamp(b, [B(0.0, 0.0, 0.0, 8.4, 3.6, 1.6, INK), B(0.0, 3.6, 0.0, 8.8, 0.3, 2.0, GOLD, m="metal"),
              B(0.0, 0.5, 0.83, 7.6, 2.6, 0.06, HONEY, dec="onair_rays", ghost=True),
              B(0.0, 0.0, 1.0, 8.4, 0.4, 0.5, GOLD_D, m="metal")], 22.6, 30.6, F, 3)
    _phones(b, 22.6, F + 3.9, 28.4)
    place(b, "typewriter", 22.6, 32.4, F + 3.9, 3, hide=False)
    rig(b, "wd_npc", 24.4, F, 30.6, TURN["x-"], act="work", style="write", look="lady", top=3.9, seed=8)
    _kiosk(b, 21.2, F, 41.6)
    _radio(b, -15.6, F, 43.2, "z-", "the lobby")
    for x in (-19.6, -11.6):
        stamp(b, _armchair(JADE), x, 42.8, F, 2)
    for x, z in ((-8.6, 43.4), (8.6, 43.4), (-8.4, 24.0), (8.4, 22.0)):
        _planter(b, x, F, z)
    rig(b, "onair_globe", 0.0, G + 4.0, 33.0, r=5.0)
    rig(b, "wd_walker", -12.0, F, 24.0, look="porter", carry="tray", speed=4.2, pause=3.0,
        path=[(-22.0, F, 13.0), (-13.4, F, 13.0), (-13.4, F, 38.6), (-9.0, F, 40.4), (9.0, F, 40.4)])


def _planter(b: ArenaArea, x: float, y: float, z: float, h: float = 6.4, c: str = INK) -> None:
    """A black lacquer tub with a clipped bay in it."""
    bx(b, x - 0.9, x + 0.9, y, y + 1.8, z - 0.9, z + 0.9, c)
    ghost(b, x - 0.96, x + 0.96, y + 1.3, y + 1.5, z - 0.96, z + 0.96, GOLD, material="metal")
    b.cyl([x, y + 2.6, z], [0.3, 1.8, 0.3], WALNUT, collide=False)
    for k, (dy, s) in enumerate(((3.0, 1.9), (4.2, 1.5), (5.2, 1.0))):
        bx(b, x - s / 2.0, x + s / 2.0, y + dy, y + dy + 1.2 - k * 0.1, z - s / 2.0, z + s / 2.0, LEAF if k % 2 else LEAF_D)


def _phones(b: ArenaArea, x: float, y: float, z: float) -> None:
    for dz, c in ((-0.8, INK), (0.0, CORAL), (0.8, IVORY)):
        ghost(b, x - 0.36, x + 0.36, y, y + 0.34, z + dz - 0.3, z + dz + 0.3, c)
        ghost(b, x - 0.16, x + 0.16, y + 0.4, y + 0.62, z + dz - 0.5, z + dz + 0.5, c)


def _kiosk(b: ArenaArea, x: float, y: float, z: float) -> None:
    """Cigars, candy, the late papers: a drum of a kiosk with a lit canopy."""
    stamp(b, [B(0.0, 0.0, 0.0, 5.0, 3.4, 1.8, CORAL), B(0.0, 3.4, 0.0, 5.3, 0.3, 2.1, CREAM),
              B(0.0, 0.4, 0.92, 4.6, 2.6, 0.06, CREAM, dec="onair_candy", ghost=True)], x, z - 1.4, y, 2)
    for dx in (-2.3, 2.3):
        b.cyl([x + dx, y + 5.4, z - 1.4], [0.3, 3.4, 0.3], CHROME, material="metal")
    for k, s in enumerate((5.8, 4.8, 3.6)):
        bx(b, x - s / 2.0, x + s / 2.0, y + 7.1 + k * 0.5, y + 7.6 + k * 0.5, z - 1.4 - s * 0.26, z - 1.4 + s * 0.26,
           CORAL if k % 2 else CREAM)
    flat(b, "z-", z - 2.95, x, y + 7.3, 4.6, 1.0, LEMON, sign("CANDY & CIGARS", "#ffe9a8", RED_D, 4.6), t=0.1, material="neon")
    for k, c in enumerate((RASP, LIME, LEMON, ORANGE, BLUEB)):
        b.cyl([x - 2.0 + k, y + 4.3, z - 1.5], [0.7, 1.2, 0.7], c, collide=False, material="glass", alpha=0.8)
        b.cyl([x - 2.0 + k, y + 4.98, z - 1.5], [0.5, 0.2, 0.5], CHROME, collide=False, material="metal")
    rig(b, "wd_npc", x, y, z + 0.6, math.pi, act="stand", look="storekeeper", seed=11)


# ================================================================ the studios
TEAL, TEAL_D = "#1a7a86", "#0e4450"


def _row(b: ArenaArea, x0: float, x1: float, z: float, y: float, c: str = "#b02a44") -> None:
    """A row of tip-up seats facing the stage (-z)."""
    bx(b, x0, x1, y, y + 1.3, z - 0.7, z + 0.6, c)
    bx(b, x0, x1, y, y + 3.0, z + 0.6, z + 1.0, WALNUT_D)
    ghost(b, x0, x1, y + 2.98, y + 3.12, z + 0.56, z + 1.04, GOLD, material="metal")
    n = int(round((x1 - x0) / 2.0))
    for k in range(n + 1):
        u = x0 + (x1 - x0) * k / n
        bx(b, u - 0.12, u + 0.12, y, y + 2.0, z - 0.72, z + 0.58, INK)


def _mic(b: ArenaArea, x: float, y: float, z: float, h: float = 4.0, yaw_side: str = "z-") -> None:
    """A ribbon microphone on its stand, the call letters across it."""
    b.cyl([x, y + 0.1, z], [1.5, 0.2, 1.5], INK)
    b.cyl([x, y + h / 2.0, z], [0.16, h, 0.16], CHROME, material="metal")
    ghost(b, x - 0.36, x + 0.36, y + h - 0.1, y + h + 1.1, z - 0.24, z + 0.24, CHROME, material="metal")
    ghost(b, x - 0.44, x + 0.44, y + h + 0.3, y + h + 0.66, z - 0.3, z + 0.3, GOLD, material="metal")


def _studio_a(b: ArenaArea, walls: Walls) -> None:
    r = STUDIO_A
    x0, x1, z0, z1 = r
    dress(b, walls, r, PIT, SC, TEAL, "onair_acoustic", tile=6.2, bay=6.2, dado=WALNUT, dado_h=5.0, line=GOLD, rib=HONEY,
          rib_w=0.7, crown=WALNUT, crown_h=1.4, cove=AMBER, fall=8.0)
    under(b, r, SC, "#123848", "onair_acoustic", 9.4)
    tray(b, r, SC, WALNUT, [(1.6, 1.6, WALNUT), (3.0, 0.8, HONEY_D)], "")
    # ---- floors
    coat(b, (x0, x1, z0, -12.0), STAGE, HONEY, "onair_boards", 7.4)
    for za, zb, top in AISLES:
        coat(b, (x0, x1, za, zb), top, "#8a2438" if top != F else BURGUNDY, "onair_carpet", 6.2)
        if top > PIT:
            neon(b, x0 + 0.4, x1 - 0.4, top - 0.22, top + 0.05, za - 0.05, za + 0.12, AMBER)
    # an apron of boards at the foot of the haunted stair
    bx(b, x0, HAUNT[1] + 0.8, PIT, STAGE, -12.0, -8.6, HONEY_D)
    coat(b, (x0, HAUNT[1] + 0.8, -12.0, -8.6), STAGE, HONEY, "onair_boards", 6.0)
    neon(b, x0 + 0.4, HAUNT[1] + 0.7, STAGE - 0.3, STAGE - 0.1, -8.64, -8.54, AMBER)
    # the footlights along the front of the stage
    bx(b, HAUNT[1] + 0.8, x1, STAGE, STAGE + 0.36, -12.6, -12.0, GOLD_D, material="metal")
    x = HAUNT[1] + 1.4
    while x < x1 - 1.0:
        ghost(b, x - 0.4, x + 0.4, STAGE + 0.36, STAGE + 0.66, -12.56, -12.3, WARM, material="neon")
        x += 2.0
    pool(b, -20.0, -15.4, STAGE, 30.0, 8.0, "a")
    # ---- the set: a haunted house painted on two cloths, its window, its hearth, a door that goes nowhere
    for k in range(2):
        flat(b, "z+", z0, -31.0 + k * 9.6, 23.0, 9.6, 14.4, MIDNIGHT, "onair_set_%d" % k, t=0.2, off=0.1, collide=True)
    for x in (-36.4, -15.6):
        bx(b, x - 0.9, x + 0.9, STAGE, 31.0, z0, z0 + 0.9, TEAL_D)
        flat(b, "z+", z0 + 0.9, x, 23.0, 1.8, 15.6, TEAL, "onair_folds", t=0.06)
    ghost(b, -37.4, -14.6, 30.4, 31.2, z0 + 0.1, z0 + 1.2, GOLD_D, material="metal")
    bx(b, -30.2, -29.6, STAGE, STAGE + 9.6, -23.4, -22.4, WALNUT)              # the door in its frame
    bx(b, -24.4, -23.8, STAGE, STAGE + 9.6, -23.4, -22.4, WALNUT)
    bx(b, -30.2, -23.8, STAGE + 9.0, STAGE + 9.8, -23.4, -22.4, WALNUT)
    rig(b, "onair_door", -29.6, STAGE, -22.9, w=5.2, h=9.0, c="#5a2a6a")
    stamp(b, [B(-2.4, 0.0, 0.0, 1.0, 5.6, 1.2, "#6a6a80", dec="bricks"), B(2.4, 0.0, 0.0, 1.0, 5.6, 1.2, "#6a6a80", dec="bricks"),
              B(0.0, 4.4, 0.0, 3.8, 1.2, 1.2, "#6a6a80", dec="bricks"), B(0.0, 0.0, -0.4, 3.8, 4.4, 0.4, INK),
              B(0.0, 5.6, 0.1, 6.6, 0.4, 1.6, WALNUT)], -18.6, z0 + 1.9, STAGE, 0)
    rig(b, "onair_fakefire", -18.6, STAGE + 0.2, z0 + 1.9)
    place(b, "armour", -21.6, z0 + 2.0, STAGE, hide=False)
    place(b, "candelabra", -18.6, z0 + 2.0, STAGE + 6.0, hide=False)
    # ---- the cast round their microphones, pages in hand
    for x, z in ((-24.0, -15.8), (-19.0, -15.8), (-12.0, -14.8)):
        _mic(b, x, STAGE, z, 3.7)
        pool(b, x, z - 1.4, STAGE, 7.0, 6.0)
    rig(b, "onair_cast", -21.5, STAGE, -17.6, seats=0,
        who_path=[(-26.0, STAGE, -17.4), (-22.6, STAGE, -17.6), (-20.2, STAGE, -17.8), (-17.2, STAGE, -17.0),
                  (-12.0, STAGE, -16.6)])
    rig(b, "onair_boom", -21.5, SC - 1.0, -16.6, low=STAGE + 7.4, high=30.0)
    rig(b, "onair_boom", -12.0, SC - 1.0, -15.6, low=STAGE + 7.4, high=31.5)
    # ---- the sound man's corner: gravel, cobbles, planks, a gate, coconuts, the crash box
    for x, c, d in ((-14.6, "#a8a090", "onair_terrazzo"), (-10.8, "#7a7a88", "onair_brick"), (-7.0, "#b8803c", "onair_boards")):
        bx(b, x - 1.8, x + 1.8, STAGE, STAGE + 0.3, -24.6, -20.6, WALNUT_D)
        coat(b, (x - 1.6, x + 1.6, -24.4, -20.8), STAGE + 0.3, c, d, 3.4)
    stamp(b, fx.table(4.4, 2.0, HONEY_D, WALNUT_D), -8.0, -27.6, STAGE, 0)
    for dx in (-1.4, -0.6):                                                   # half a coconut to each hand
        ghost(b, -8.0 + dx - 0.34, -8.0 + dx + 0.34, STAGE + 3.0, STAGE + 3.4, -27.9, -27.3, "#6a4428")
    place(b, "megaphone", -6.6, -27.6, STAGE + 3.0, 1, hide=False)
    rig(b, "onair_foley", -10.8, STAGE, -22.6, look="z-")
    # ---- and what he fell over: chalk, a chair, pages everywhere, a flag with a question mark
    rig(b, "onair_chalk", -31.8, STAGE, -16.4, yaw=0.5)
    # ---- the sign over the front, the clock, the lamps
    ghost(b, -27.0, -17.0, 27.2, 30.4, -11.8, -11.0, CHROME, material="metal")
    for x in (-26.0, -18.0):
        b.cyl([x, (30.4 + SC) / 2.0, -11.4], [0.16, SC - 30.4, 0.16], STEEL, collide=False, material="metal")
    rig(b, "onair_applause", -22.0, 28.8, -10.96, w=9.4, h=2.8)
    flat(b, "x-", x1, -24.0, 30.0, 5.6, 5.6, INK, "onair_clock", t=0.3)
    rig(b, "onair_clockhands", x1 - 0.34, 30.0, -24.0, yaw=TURN["x-"], r=2.5, red=1)
    _on_air(b, "z+", z0, -11.5, STAGE + 12.0, 4.6)
    _on_air(b, "x-", x1, -15.0, F + 10.6, 3.6)
    for x, z in ((-25.0, -22.0), (-27.4, -14.0), (-20.4, -14.0), (-13.4, -14.0), (-8.4, -20.0)):
        _spot(b, x, SC, z, 6.0 if z < -15 else 7.0)
    # ---- the seats, and who came to listen
    seats = []
    for z, y in ((-0.6, 15.2), (-4.0, 14.4), (-7.6, PIT)):
        for a, e in ((-35.4, -25.4), (-20.2, -10.2)):
            _row(b, a, e, z, y)
            for k in range(5):
                if (k * 7 + int(-z * 3) + (3 if a < -30 else 0)) % 5 not in (1,):
                    seats.append((a + 1.0 + k * 2.0, y + 1.3, z))
    rig(b, "onair_audience", -22.8, 15.0, -4.0, seats_path=seats)
    _radio(b, -39.4, F, 5.4, "x+", "Studio A")
    # ---- a laugh to order: the warm-up man's button
    stamp(b, [B(0.0, 0.0, 0.0, 2.0, 3.2, 1.6, INK), B(0.0, 3.2, 0.0, 2.2, 0.2, 1.8, CHROME, m="metal"),
              C(0.0, 3.4, 0.0, 1.0, 0.4, 1.0, RED, m="neon")], -7.4, -7.6, PIT, 0)
    flat(b, "z+", -6.8, -7.4, PIT + 2.0, 1.7, 1.1, INK, sign("LAUGH", INK, LEMON, 1.6), t=0.06)
    b.mark("toy", -7.4, PIT, -5.6, what="laugh", at=b.at(-7.4, PIT + 3.6, -7.6))
    # ---- the listeners' gallery, over the back rows
    coat(b, (x0, x1, 0.0, z1), G, BURGUNDY, "onair_carpet", 6.4)
    under(b, (x0, x1, 0.2, z1), 31.0, IVORY, "onair_coffer", 7.4)
    ghost(b, x0, x1, 30.9, G + 0.02, -0.12, 0.0, GOLD_D, material="metal")
    for a, e in ((-29.0, -19.0), (-17.0, -8.0)):
        stamp(b, _bench(e - a, "#b02a44"), (a + e) / 2.0, 3.0, G, 2)
    for x in (-31.4, -22.0, -12.0):
        lamp(b, x, 31.0, 4.0, 1.4, 2.6, floor_y=F)
        lamp(b, x, SC, 4.0, 1.0, 3.0, floor_y=G)
    # ---- the lighting bridge: lamps along both rails
    for z in (-24.0, -18.0, -12.0, -6.0):
        for s, at in ((-1.0, BRIDGE_X[0] + 0.1), (1.0, BRIDGE_X[1] - 0.1)):
            if s < 0 and z < -14.0:
                continue                                      # (the haunted stair comes up there)
            ghost(b, at - 0.5 + s * 0.6, at + 0.5 + s * 0.6, G - 0.9, G + 0.6, z - 0.5, z + 0.5, IRON)
            ghost(b, at - 0.36 + s * 0.6, at + 0.36 + s * 0.6, G - 1.06, G - 0.9, z - 0.36, z + 0.36, WARM, material="neon")


def _spot(b: ArenaArea, x: float, ceil: float, z: float, w: float) -> None:
    """A studio lamp hung from the ceiling, and its shaft of light."""
    b.cyl([x, ceil - 1.6, z], [0.2, 3.2, 0.2], STEEL, collide=False, material="metal")
    b.cyl([x, ceil - 4.0, z], [1.8, 1.8, 1.8], IRON, collide=False, material="metal")
    b.cyl([x, ceil - 4.98, z], [1.5, 0.16, 1.5], WARM, collide=False, material="neon")
    rig(b, "onair_beam", x, ceil - 5.1, z, w=w, h=ceil - 5.4 - STAGE)


def _shell_arch(b: ArenaArea, cx: float, cy: float, z0: float, z1: float, r: float, thick: float, c: str, glow: str,
                n: int = 12) -> None:
    """One ring of the orchestra's shell: a half circle of ``n`` staves,
    a lit edge along the front of it."""
    for k in range(n):
        a = math.pi * (k + 0.5) / n
        mid = r + thick / 2.0
        px, py = cx + math.cos(a) * mid, cy + math.sin(a) * mid
        length = 2.0 * (r + thick) * math.tan(math.pi / (2.0 * n)) + 0.04
        b.box([px, py, (z0 + z1) / 2.0], [length, thick, z1 - z0], c, r=[0.0, 0.0, a - math.pi / 2.0], collide=False)
        gx, gy = cx + math.cos(a) * (r + 0.12), cy + math.sin(a) * (r + 0.12)
        b.box([gx, gy, z1 + 0.03], [length * r / (r + thick) + 0.1, 0.3, 0.16], glow, r=[0.0, 0.0, a - math.pi / 2.0],
              collide=False, material="neon")


def _studio_b(b: ArenaArea, walls: Walls) -> None:
    r = STUDIO_B
    x0, x1, z0, z1 = r
    cx = (x0 + x1) / 2.0
    dress(b, walls, r, SB, SC, "#f4c8a4", "onair_panel", bay=6.0, dado=BURGUNDY, dado_h=4.4, line=GOLD, rib=GOLD, rib_w=0.4,
          crown=BURGUNDY, crown_h=1.4, cove="#ff8aa0", hue="p", fall=9.0)
    under(b, r, SC, "#5a1a3a", "onair_rays", 8.9)
    tray(b, r, SC, BURGUNDY, [(1.6, 1.2, BURGUNDY), (3.0, 0.5, GOLD_D)], "#ff8aa0")
    # ---- floors: the back aisle, a step, the dance floor and its star
    coat(b, (x0, x1, 1.0, z1), F, BURGUNDY, "onair_carpet", 6.6)
    coat(b, (x0, x1, -1.4, 1.0), 15.2, BURGUNDY, "onair_carpet", 6.0)
    coat(b, (x0, x1, -14.0, -1.4), SB, HONEY, "onair_parquet", 6.0)
    for y, z in ((F, 1.0), (15.2, -1.4)):
        neon(b, x0 + 0.4, x1 - 0.4, y - 0.22, y + 0.05, z - 0.05, z + 0.12, AMBER)
    for y, za, zb in ((15.8, -19.0, -14.0), (17.2, -23.6, -19.0), (18.6, -31.6, -23.6)):
        coat(b, (x0, x1, za, zb), y, "#3a2a5a", "onair_carpet", 6.0)
        neon(b, x0 + 0.4, x1 - 0.4, y - 0.24, y + 0.05, zb - 0.12, zb + 0.05, "#ff7a9a")
    # ---- the shell: five rings, coral to cream, each a stave deeper
    tones = ["#f2603e", "#f58a5a", "#f8b078", "#fbd29c", "#fdeac4"]
    for k, c in enumerate(tones):
        rad = 16.2 - k * 1.9
        zb = -14.6 - k * 3.2
        _shell_arch(b, cx, 20.0, zb - 3.2, zb, rad, 2.0, c, ("#ff6a4a", "#ff9a4a", "#ffc05a", "#ffe08a", "#fff0c0")[k])
        for s in (-1.0, 1.0):                                  # the ring's feet, solid down to the riser
            lo, hi = sorted((cx + s * rad, cx + s * (rad + 2.0)))
            floor_y = SB if zb > -15 else (15.8 if zb > -19 else (17.2 if zb > -23 else 18.6))
            bx(b, lo, hi, floor_y, 20.0, zb - 3.2, zb, c)
            q = sorted((cx + s * (rad - 0.02), cx + s * (rad + 0.3)))
            neon(b, q[0], q[1], floor_y, 20.1, zb + 0.0, zb + 0.1, ("#ff6a4a", "#ff9a4a", "#ffc05a", "#ffe08a", "#fff0c0")[k])
    bx(b, cx - 9.0, cx + 9.0, 18.6, 30.0, z0, z0 + 1.0, "#7a1a34")
    flat(b, "z+", z0 + 1.0, cx, 24.3, 17.6, 11.4, "#c83a4a", "onair_rays", t=0.1)
    flat(b, "z+", z0 + 1.1, cx, 25.8, 9.0, 3.0, INK, sign("WMMH", INK, GOLD, 3.0), t=0.2)
    # ---- the orchestra
    band = [(21.0, -16.6, 15.8, "violin"), (24.2, -17.2, 15.8, "violin"), (32.0, -17.2, 15.8, "cello"), (35.4, -16.6, 15.8, "cello"),
            (20.6, -21.4, 17.2, "sax"), (24.0, -21.8, 17.2, "sax"), (27.4, -22.0, 17.2, "sax"), (30.8, -21.8, 17.2, "horn"),
            (34.2, -21.4, 17.2, "horn"), (22.6, -26.4, 18.6, "trumpet"), (25.8, -26.8, 18.6, "trumpet"), (29.0, -26.8, 18.6, "drum"),
            (33.4, -26.2, 18.6, "bass")]
    for x, z, y, _ in band:
        if y < 18.0:
            stamp(b, [B(0.0, 0.0, 0.0, 1.7, 1.3, 1.5, INK), B(0.0, 1.3, -0.8, 1.7, 1.9, 0.2, INK)], x, z - 0.2, y, 0)
            stamp(b, [B(0.0, 0.0, 0.0, 0.9, 0.12, 0.7, INK), C(0.0, 0.1, 0.0, 0.14, 2.6, 0.14, INK),
                      B(0.0, 2.6, 0.1, 1.9, 1.3, 0.12, CORAL, dec="onair_stand")], x, z + 1.7, y, 0)
    rig(b, "onair_band", cx, 18.0, -20.0,
        seats_path=[(x, y, z) for x, z, y, _ in band], plays=[t for *_, t in band])
    b.cyl([29.0, 18.6 + 1.0, -24.9], [2.4, 2.0, 2.4], CORAL)
    b.cyl([29.0, 18.6 + 2.04, -24.9], [2.3, 0.1, 2.3], IVORY, collide=False)
    rig(b, "onair_tune", cx, 20.0, -18.0)
    bx(b, cx - 1.8, cx + 1.8, SB, SB + 0.9, -13.2, -10.4, GOLD_D, material="metal")
    rig(b, "wd_npc", cx, SB + 0.9, -11.8, math.pi, act="conduct", look="musician", seed=3)
    # ---- the grand piano, and three sisters round a microphone
    _piano(b, 16.4, SB, -8.4)
    _mic(b, 38.2, SB, -8.2, 3.7)
    rig(b, "onair_trio", 38.2, SB, -10.0)
    pool(b, 38.2, -9.4, SB, 9.0, 8.0, "p")
    pool(b, 16.4, -8.4, SB, 11.0, 10.0)
    pool(b, cx, -7.0, SB, 16.0, 12.0, "a")
    # ---- the guests' tables along the back
    for x in (12.6, 26.0, 30.6, 43.6):
        b.cyl([x, F + 1.4, 3.4], [0.5, 2.8, 0.5], INK)
        b.cyl([x, F + 2.9, 3.4], [2.8, 0.2, 2.8], IVORY)
        bx(b, x - 0.2, x + 0.2, F + 3.0, F + 3.7, 3.2, 3.6, GOLD, material="metal")
        bx(b, x - 0.5, x + 0.5, F + 3.7, F + 4.5, 2.9, 3.9, "#ffa0b4", material="neon")
        place(b, "bar_stool", x, 5.6, F, 2, hide=False)
    _on_air(b, "x+", x0, -15.0, F + 10.6, 3.6)
    _on_air(b, "x-", x1, -9.0, F + 10.6, 3.6)
    _on_air(b, "z-", z1 - 0.0, 29.0, F + 12.6, 4.6)
    _radio(b, 24.0, F, 6.2, "z-", "Studio B")
    # ---- the organ loft
    coat(b, (x0, x1, 0.0, z1), G, BURGUNDY, "onair_carpet", 6.6)
    under(b, (x0, x1, 0.2, z1), 31.0, IVORY, "onair_coffer", 7.4)
    ghost(b, x0, x1, 30.9, G + 0.02, -0.12, 0.0, GOLD_D, material="metal")
    for k in range(12):
        h = 9.0 - abs(k - 5.5) * 0.85
        x = 25.9 + k * 0.94
        b.cyl([x, G + 1.0 + h / 2.0, z1 - 0.6], [0.8, h, 0.8], GOLD, material="metal")
        ghost(b, x - 0.2, x + 0.2, G + 1.5, G + 2.1, z1 - 1.06, z1 - 0.96, INK)
    bx(b, 25.2, 36.8, G, G + 1.0, z1 - 1.2, z1, WALNUT)
    stamp(b, [B(0.0, 0.0, 0.0, 5.4, 2.6, 1.4, WALNUT), B(0.0, 2.6, -0.3, 5.0, 1.4, 0.8, WALNUT, dec="onair_stops"),
              B(0.0, 2.4, 0.9, 4.4, 0.24, 0.9, IVORY), B(0.0, 0.0, 2.6, 3.0, 1.4, 1.0, INK)], 31.0, 4.2, G, 2)
    rig(b, "wd_npc", 31.0, G, 1.6, 0.0, act="play", thing="piano", seat=1.4, top=2.6, look="musician", seed=6)
    for x in (16.0, 28.0, 40.0):
        lamp(b, x, 31.0, 4.0, 1.4, 2.6, floor_y=F)
        if x != 28.0:
            lamp(b, x, SC, 3.4, 1.0, 3.0, floor_y=G)


def _piano(b: ArenaArea, x: float, y: float, z: float) -> None:
    """A concert grand in black lacquer, its lid up, the player at the keys."""
    for dx, dz in ((-2.0, 1.6), (2.0, 1.6), (0.0, -2.6)):
        b.cyl([x + dx, y + 0.9, z + dz], [0.4, 1.8, 0.4], INK)
    bx(b, x - 2.6, x + 2.6, y + 1.8, y + 3.0, z - 1.0, z + 2.4, INK)
    bx(b, x - 2.6, x + 1.4, y + 1.8, y + 3.0, z - 3.2, z - 1.0, INK)
    bx(b, x - 2.6, x + 0.2, y + 1.8, y + 3.0, z - 4.6, z - 3.2, INK)
    bx(b, x - 2.4, x + 2.4, y + 2.4, y + 2.72, z + 2.4, z + 3.2, IVORY)
    bx(b, x - 2.3, x + 2.3, y + 2.72, y + 2.84, z + 2.4, z + 2.8, INK)
    ghost(b, x - 2.3, x + 1.2, y + 3.0, y + 3.06, z - 4.2, z + 1.6, GOLD, material="metal")
    b.box([x - 1.1, y + 5.0, z - 1.2], [5.0, 0.16, 5.4], INK, r=[0.0, 0.0, 0.62], collide=False)
    b.cyl([x + 1.0, y + 4.2, z - 0.6], [0.1, 2.6, 0.1], GOLD, collide=False, material="metal")
    bx(b, x - 1.4, x + 1.4, y, y + 1.4, z + 4.0, z + 5.2, INK)
    rig(b, "wd_npc", x, y, z + 4.6, math.pi, act="play", thing="piano", seat=1.4, top=2.7, look="musician", seed=1)
    b.mark("toy", x + 4.2, y, z + 1.6, what="piano", at=b.at(x, y + 3.0, z))


# ================================================================ the lock and the booth
def _booth(b: ArenaArea, walls: Walls) -> None:
    x0, x1, z0, z1 = LOCK
    # ---- the lock: padded in oxblood, everything hushed
    dress(b, walls, LOCK, F, BOOTH - 0.6, "#8a2a34", "onair_quilt", tile=5.0, bay=5.0, dado=INK, dado_h=1.2, line=GOLD, crown="")
    coat(b, (2.8, x1, z0, z1), F, INK_L, "onair_checker", 6.4)
    coat(b, (x0, 2.8, -19.0, -5.4), F, INK_L, "onair_checker", 6.4)
    coat(b, (x0, 2.8, 3.0, z1), F, INK_L, "onair_checker", 5.6)
    coat(b, (x0, 2.8, z0, -27.4), F, INK_L, "onair_checker", 5.6)
    under(b, (x0, x1, -19.0, -5.4), BOOTH - 0.6, "#4a3a4a", "onair_acoustic", 6.6)
    flat(b, "x-", x1, 0.4, F + 6.4, 5.4, 3.0, INK, sign("SOUND LOCK: ONE DOOR AT A TIME", INK, GOLD, 1.8), t=0.14)
    flat(b, "x-", x1, -24.6, F + 6.4, 5.4, 3.0, INK, sign("QUIET! THE WALLS HAVE MICROPHONES", INK, GOLD, 1.8), t=0.14)
    for za, zb in ((z0 + 0.4, -18.6), (-11.4, z1 - 0.4)):
        neon(b, x1 - 0.13, x1 - 0.03, F + 1.36, F + 1.54, za, zb, REDGLOW)
    for z in (-26.0, -12.0, 1.0):
        pool(b, x1 - 2.6, z, F, 6.4, 10.0, "r")
    # ---- the booth: honey wood, two long windows, a desk of dials under each
    dress(b, walls, LOCK, BOOTH, GC, HONEY, "onair_veneer", bay=6.0, dado=WALNUT, dado_h=2.0, line=CHROME, rib="", crown=WALNUT,
          crown_h=1.4, cove=AMBER, fall=7.0)
    coat(b, (x0, 3.4, -19.0, -5.4), BOOTH, NAVY, "onair_carpet", 6.6)
    coat(b, (3.4, x1, -19.0, -8.0), BOOTH, NAVY, "onair_carpet", 6.2)
    coat(b, (x0, x1, -1.0, z1), G, NAVY, "onair_carpet", 6.6)
    under(b, LOCK, GC, IVORY, "onair_coffer", 6.6)
    bx(b, x0, x1, 36.0, 36.4, -19.0, -9.6, WALNUT)
    under(b, (x0, x1, -19.0, -9.6), 36.0, CREAM, "onair_acoustic", 6.6)
    ghost(b, x0, x1, 35.6, 36.4, -9.6, -9.4, GOLD, material="metal")
    for x, z in ((0.0, -16.4), (6.2, -16.4), (0.0, -12.0), (6.2, -12.0)):
        ghost(b, x - 0.9, x + 0.9, 35.7, 35.96, z - 0.9, z + 0.9, WARM, material="neon")
        pool(b, x, z, BOOTH, 7.4, 7.0, "a")
    for look, x, s in (("x+", x0, 1.0), ("x-", x1, -1.0)):
        lo, hi = -18.4, (-6.6 if s > 0 else -8.6)
        a, e = sorted((x, x + s * 2.2))
        bx(b, a, e, BOOTH, BOOTH + 2.4, lo, hi, INK)
        a, e = sorted((x, x + s * 0.3))
        bx(b, a, e, BOOTH + 2.4, BOOTH + 4.1, lo, hi, INK)          # the meter bridge
        n = 5 if s > 0 else 4
        for k in range(n):
            z = lo + (hi - lo) * (k + 0.5) / n
            w = (hi - lo) / n - 0.16
            # the desk's top slopes to the engineer: a face of dials, a face of knobs
            b.box([x + s * 1.2, BOOTH + 2.72, z], [w, 0.24, 2.1], "#2e3240",
                  r=[0.34, math.pi / 2.0 * s, 0.0], decal="", collide=False)
            flat(b, look, x + s * 1.9, z, BOOTH + 1.3, w, 1.7, "#3a4054", "onair_knobs", t=0.06, off=0.32)
            for d in (-0.55, 0.55):
                flat(b, look, x, z + d * w * 0.42, BOOTH + 3.5, w * 0.4, 1.0, "#fff0c8", "onair_vu", t=0.16, off=0.3,
                     material="neon")
        rig(b, "onair_vu", x + s * 0.48, BOOTH + 3.5, (lo + hi) / 2.0, yaw=TURN[look], span=hi - lo, n=n, w=(hi - lo) / n - 0.16)
        rig(b, "wd_npc", x + s * 4.0, BOOTH, -12.6, TURN["x-" if s > 0 else "x+"], act="work", style="write",
            look="scientist" if s < 0 else "storekeeper", hat="headset", seat=1.4, bench=1, top=2.8, seed=5 if s > 0 else 9)
    # discs being cut, the chimes, the rundown on the wall, the monitor
    stamp(b, [B(0.0, 0.0, 0.0, 5.0, 2.8, 1.8, WALNUT), B(0.0, 2.8, 0.0, 5.2, 0.16, 2.0, CHROME, m="metal")], 6.6, -18.0, BOOTH, 0)
    rig(b, "onair_discs", 6.6, BOOTH + 2.96, -18.0, n=2, gap=2.4)
    stamp(b, [B(0.0, 0.0, 0.0, 1.6, 2.6, 1.0, HONEY_D), B(0.0, 2.6, 0.0, 1.8, 0.14, 1.2, GOLD, m="metal")] +
          [B(-0.54 + k * 0.36, 2.74, 0.0, 0.28, 0.9 + k * 0.16, 0.2, GOLD, m="metal") for k in range(4)], 8.8, -9.4 + 0.2, BOOTH, 3)
    b.mark("toy", 5.4, BOOTH, -10.4, what="chimes", at=b.at(8.8, BOOTH + 3.4, -9.2))
    _radio(b, 1.4, G, 6.2, "z-", "the control booth")
    flat(b, "z-", z1, 5.8, G + 5.4, 6.0, 5.2, "#1e2a24", "onair_rundown", t=0.12)
    lamp(b, 3.0, GC, 3.4, 5.0, 3.2, floor_y=G)


# ================================================================ the record archive
GREEN, GREEN_D = "#2e5a4c", "#1c3a32"


def _spines(b: ArenaArea, look: str, at: float, lo: float, hi: float, y0: float, y1: float, seed: int = 0) -> None:
    """The faces of a run of record shelves: about four units to a bay."""
    n = max(1, int(round((hi - lo) / 4.0)))
    for k in range(n):
        a, e = lo + (hi - lo) * k / n, lo + (hi - lo) * (k + 1) / n
        flat(b, look, at, (a + e) / 2.0, (y0 + y1) / 2.0, e - a - 0.16, y1 - y0, WALNUT_D,
             "onair_spines_" + "abc"[(k * 2 + seed) % 3], t=0.06)


def _stack(b: ArenaArea, x0: float, x1: float, z0: float, z1: float, y: float, h: float, seed: int = 0) -> None:
    """A free-standing run of shelves, records on both its long faces, a lamp
    and a letter at either end."""
    bx(b, x0, x1, y, y + h, z0, z1, WALNUT_D)
    ghost(b, x0 - 0.08, x1 + 0.08, y + h - 0.5, y + h - 0.1, z0 - 0.08, z1 + 0.08, BRASS, material="metal")
    if x1 - x0 > z1 - z0:
        _spines(b, "z+", z1, x0 + 0.2, x1 - 0.2, y + 0.3, y + h - 0.6, seed)
        _spines(b, "z-", z0, x0 + 0.2, x1 - 0.2, y + 0.3, y + h - 0.6, seed + 1)
        ends = (("x+", x1), ("x-", x0))
        u = (z0 + z1) / 2.0
    else:
        _spines(b, "x+", x1, z0 + 0.2, z1 - 0.2, y + 0.3, y + h - 0.6, seed)
        _spines(b, "x-", x0, z0 + 0.2, z1 - 0.2, y + 0.3, y + h - 0.6, seed + 1)
        ends = (("z+", z1), ("z-", z0))
        u = (x0 + x1) / 2.0
    for look, at in ends:
        flat(b, look, at, u, y + 4.6, 1.3, 1.7, CREAM, sign("ABCDEFGHJKLMNPRSTVW"[seed % 19], CREAM, RED_D, 0.8), t=0.08)
        flat(b, look, at, u, y + 6.3, 1.0, 0.5, AMBER, t=0.12, material="neon")


def _archive(b: ArenaArea, walls: Walls) -> None:
    x0, x1, z0, z1 = ARCHIVE
    vx0, vx1, vz0, vz1 = VOID_A
    dress(b, walls, ARCHIVE, ARC, GC, "#7ab8a0", "onair_panel", bay=7.6, tile=7.8, dado="", line=GOLD, crown=GREEN_D,
          crown_h=1.4, cove="#ffe0a0", fall=6.0)
    coat(b, ARCHIVE, ARC, "#b8803c", "onair_parquet", 6.0)
    for y in (ARC1, ARC2):
        for q in ((x0, vx0, vz0, vz1), (vx1, x1, vz0, vz1), (x0, x1, z0, vz0), (x0, x1, vz1, z1)):
            coat(b, q, y, "#5a9a86", "onair_plate", 5.0)
            under(b, q, y - 0.4, "#5a9a86", "onair_coffer", 5.6)
        # a lit edge round the well under each gallery
        for q in ((vx0 - 0.02, vx0 + 0.1, vz0, vz1), (vx1 - 0.1, vx1 + 0.02, vz0, vz1), (vx0, vx1, vz0 - 0.02, vz0 + 0.1),
                  (vx0, vx1, vz1 - 0.1, vz1 + 0.02)):
            neon(b, q[0], q[1], y - 0.36, y - 0.1, q[2], q[3], AMBER)
    # ---- the maze: runs of shelves holding the first gallery up
    h = ARC1 - 0.4 - ARC
    for k, q in enumerate(((x0 + 1.4, -57.2, -25.6, -24.0), (-50.4, x1 - 1.4, -24.2, -22.6), (-57.0, x1 - 1.4, -18.2, -16.6),
                           (-52.9, -48.4, -11.2, -9.6), (-52.9, -48.4, -4.0, -2.4))):
        _stack(b, q[0], q[1], q[2], q[3], ARC, h, k * 3 + 1)
    # ---- shelves against the walls, on all three floors
    for y, top in ((ARC, ARC1 - 0.4), (ARC1, ARC2 - 0.4), (ARC2, ARC2 + 7.2)):
        west = [(-31.4, -12.4), (-1.6, 7.4)] if y == ARC else [(-31.4, 7.4)]
        if y == ARC2:
            west = [(-31.4, -28.2), (-22.6, -14.8), (-9.2, -1.4), (4.2, 7.4)]
        d = 1.4 if y == ARC else 0.5
        for a, e in west:
            bx(b, x0, x0 + d, y, top, a, e, WALNUT_D)
            _spines(b, "x+", x0 + d, a, e, y + 0.3, top - 0.3, int(y + a) % 7)
        east = [(-24.4, 7.4)] if y == ARC else ([(-31.4, 7.4)] if y == ARC1 else [(-31.4, 0.8)])
        for a, e in east:
            bx(b, x1 - d, x1, y, top, a, e, WALNUT_D)
            _spines(b, "x-", x1 - d, a, e, y + 0.3, top - 0.3, int(y + e) % 5)
    bx(b, x0, x0 + 0.3, ARC, ARC1 - 0.4, -12.4, -1.6, WALNUT_D)
    _spines(b, "x+", x0 + 0.3, -12.4, -1.6, ARC + 0.3, ARC1 - 0.7, 2)
    # ---- the ladders on their rails
    for y, z in ((ARC, 2.6), (ARC1, -20.0), (ARC2, -18.6)):
        for dz in (-0.7, 0.7):
            b.box([x1 - 2.2, y + 3.7, z + dz], [0.2, 7.6, 0.24], HONEY, r=[0.0, 0.0, -0.17], collide=False)
        for k in range(6):
            b.box([x1 - 2.9 + k * 0.2, y + 0.9 + k * 1.16, z], [0.16, 0.16, 1.4], HONEY_D, collide=False, r=[0.0, 0.0, -0.17])
    # ---- the listening corner by the south door: the archivist's desk, a gramophone, the cat
    stamp(b, fx.table(5.0, 2.4, HONEY, WALNUT), -47.4, 2.8, ARC, 1)
    place(b, "gramophone", -47.4, 3.8, ARC + 3.0, 3, hide=False)
    stamp(b, _armchair("#c8783a"), -50.6, 3.4, ARC, 1)
    rig(b, "onair_cat", -47.3, ARC + 3.04, 1.4, yaw=-1.9)
    _radio(b, -62.0, ARC, -9.0, "x+", "the Record Archive")
    # ---- the light well: a mobile of glass discs under the lantern
    lx0, lx1, lz0, lz1 = LANTERN
    rig(b, "onair_mobile", -50.4, GC + 1.0, -12.0, r=3.4, drop=17.0, n=16)
    for z in (-22.0, -4.0):
        lamp(b, -50.3, GC, z, 5.6, 3.4)
    pool(b, -50.4, -14.0, ARC, 9.0, 12.0)
    pool(b, -55.0, -28.6, ARC, 15.0, 8.0)
    pool(b, -53.0, 1.0, ARC, 16.0, 10.0)
    # the lantern itself, a ridge of glass on the roof
    for k in range(5):
        z = lz0 + (lz1 - lz0) * k / 4.0
        ghost(b, lx0, lx1, R - 0.9, R - 0.5, z - 0.25, z + 0.25, GREEN_D)
    for s, a, e in ((-1.0, lx0, -53.6), (1.0, -53.6, lx1)):
        w = e - a
        b.box([(a + e) / 2.0, R + 2.0, (lz0 + lz1) / 2.0], [math.hypot(w, 4.0), 0.2, lz1 - lz0], "#ffe8b0",
              r=[0.0, 0.0, 0.0 - s * math.atan2(4.0, w)], collide=False, material="glass", alpha=0.5)
    ghost(b, lx0, lx1, R - 0.4, R - 0.3, lz0, lz1, "#ffe8b0", material="glass", alpha=0.3)
    for q in ((lx0 - 0.4, lx0, lz0 - 0.4, lz1 + 0.4), (lx1, lx1 + 0.4, lz0 - 0.4, lz1 + 0.4), (lx0, lx1, lz0 - 0.4, lz0),
              (lx0, lx1, lz1, lz1 + 0.4)):
        bx(b, q[0], q[1], R, R + 0.8, q[2], q[3], GREEN_D)
    bx(b, -53.8, -53.4, R, R + 4.2, lz0 - 0.2, lz1 + 0.2, GREEN_D)


# ================================================================ the sound effects library
def _horn_lamp(b: ArenaArea, x: float, ceil: float, z: float, c: str) -> None:
    b.cyl([x, ceil - 1.6, z], [0.2, 3.2, 0.2], CHROME, collide=False, material="metal")
    b.add("bell", [x, ceil - 4.4, z], [4.4, 2.8, 4.4], c, collide=False)
    b.sphere([x, ceil - 5.5, z], [1.5, 1.2, 1.5], WARM, collide=False, material="neon")


def _effects(b: ArenaArea, walls: Walls) -> None:
    x0, x1, z0, z1 = EFFECTS
    dress(b, walls, EFFECTS, F, FC, "#ffc83a", "onair_acoustic", bay=6.6, tile=6.4, dado="#1a9aa0", dado_h=3.4, line=CORAL,
          crown=CORAL, crown_h=1.2, cove="#fff0b0", fall=5.0)
    coat(b, EFFECTS, F, "#58c8c0", "onair_checker", 6.4)
    under(b, EFFECTS, FC, "#ffe49a", "onair_acoustic", 6.4)
    for k, (x, z, c) in enumerate(((55.2, -26.0, CORAL), (55.2, -15.0, JADE), (55.2, -4.0, BLUEB), (55.2, 4.4, RASP))):
        _horn_lamp(b, x, FC, z, c)
        pool(b, x, z, F, 12.0, 11.0)
    # ---- the platform by the windows, a step up at either end
    up = F + 1.4
    bx(b, 59.4, x1, F, up, -20.0, -2.0, "#e85a4a")
    coat(b, (59.4, x1, -20.0, -2.0), up, "#ffd878", "onair_boards", 5.6)
    for za, zb in ((-21.8, -20.0), (-2.0, -0.2)):
        bx(b, 59.4, x1, F, F + 0.7, za, zb, "#e85a4a")
        coat(b, (59.4, x1, za, zb), F + 0.7, "#ffd878")
    neon(b, 59.3, 59.42, up - 0.3, up - 0.08, -19.8, -2.2, LEMON)
    # ---- doors, assorted: five in a row, each with its own complaint
    flat(b, "x+", x0, 2.6, F + 11.4, 7.6, 1.4, RASP, sign("DOORS, ASSORTED", RASP, IVORY, 5.4), t=0.12)
    cols = ["#3a7ad8", "#e84a3a", "#5a8a4a", "#8a5ad0"]
    for k, c in enumerate(cols):
        z = -2.6 + k * 2.9
        bx(b, x0, x0 + 1.0, F, F + 8.4, z - 0.2, z + 0.1, WALNUT)
        bx(b, x0, x0 + 1.0, F, F + 8.4, z + 2.5, z + 2.7, WALNUT)
        bx(b, x0, x0 + 1.0, F + 8.0, F + 8.8, z - 0.2, z + 2.7, WALNUT)
        flat(b, "x+", x0, z + 1.3, F + 4.0, 2.3, 8.0, INK, t=0.1, off=0.02)
        rig(b, "onair_smalldoor", x0 + 0.6, F, z + 0.12, w=2.36, h=7.9, c=c, seed=k, yaw=math.pi / 2.0)
    b.mark("toy", 50.0, F, 3.2, what="doors", at=b.at(x0 + 1.0, F + 4.0, 3.2))
    # ---- the thunder sheet: a wall of steel hung from the ceiling
    for z in (-18.8, -13.0):
        bx(b, 48.2, 48.8, F, F + 11.4, z - 0.3, z + 0.3, INK)
    bx(b, 48.1, 48.9, F + 11.4, F + 12.2, -19.2, -12.6, INK)
    rig(b, "onair_thunder", 48.5, F + 11.2, -15.9, w=5.0, h=9.6)
    flat(b, "x+", 48.9, -15.9, F + 11.8, 4.6, 0.66, LEMON, sign("THUNDER", LEMON, INK, 6.6), t=0.1)
    b.mark("toy", 51.4, F, -15.9, what="thunder", at=b.at(48.5, F + 6.0, -15.9))
    # ---- the pantry of noises: tins of screams, gasps, laughter, footsteps, and one of silence
    z = -26.4
    for k in range(4):
        bx(b, x0, x0 + 1.8, F + 0.2 + k * 2.6, F + 0.5 + k * 2.6, z - 4.4, z + 4.4, WALNUT)
    for dz in (-4.5, 0.0, 4.5):
        bx(b, x0, x0 + 1.8, F, F + 10.6, z + dz - 0.12, z + dz + 0.12, WALNUT)
    tins = [(RASP, "SCREAMS"), (ORANGE, "GASPS"), (LEMON, "LAUGHTER"), (LIME, "FOOTSTEPS"), (BLUEB, "OWLS"), (GRAPE, "SILENCE")]
    for row in range(3):
        for k in range(8):
            c, name = tins[(k // 2 + row * 2) % 6]
            u = z - 3.9 + k * 1.1 + (0.12 if k > 3 else 0.0)
            b.cyl([x0 + 0.95, F + 0.5 + row * 2.6 + 0.75, u], [0.94, 1.5, 0.94], c)
            if k % 2 == 0:
                flat(b, "x+", x0 + 1.42, u, F + 0.5 + row * 2.6 + 0.75, 0.86, 0.7, CREAM, sign(name, CREAM, INK, 1.2), t=0.05)
    flat(b, "x+", x0, z, F + 11.4, 8.6, 1.4, JADE_D, sign("PANTRY OF NOISES", JADE_D, LEMON, 6.2), t=0.12)
    b.mark("toy", 50.4, F, z, what="scream", at=b.at(x0 + 1.2, F + 4.0, z))
    # ---- along the windows: wind, rain, marching men, bells, the whistle, the crash box
    stamp(b, [B(-1.7, 0.0, 0.0, 0.4, 4.6, 2.6, HONEY_D), B(1.7, 0.0, 0.0, 0.4, 4.6, 2.6, HONEY_D),
              B(0.0, 0.0, 0.0, 4.2, 0.5, 2.8, WALNUT)], 62.4, 4.6, F, 1)
    rig(b, "onair_wind", 62.4, F + 3.4, 4.6, yaw=math.pi / 2.0)
    b.mark("toy", 58.6, F, 4.6, what="wind", at=b.at(62.4, F + 3.4, 4.6))
    stamp(b, [B(0.0, 0.0, 0.0, 5.6, 1.2, 2.6, "#3a7ad8"), B(-2.6, 1.2, 0.0, 0.4, 4.6, 0.4, INK), B(2.6, 1.2, 0.0, 0.4, 4.6, 0.4, INK),
              B(0.0, 5.6, 0.0, 5.6, 0.4, 0.5, INK)], 62.2, -6.0, up, 1)
    rig(b, "onair_march", 62.2, up + 1.2, -6.0, yaw=math.pi / 2.0)
    b.mark("toy", 58.0, F, -6.0, what="march", at=b.at(62.2, F + 4.0, -6.0))
    bx(b, 63.0, 63.4, up, F + 9.6, -15.0, -14.6, GOLD_D, material="metal")
    bx(b, 63.0, 63.4, up, F + 9.6, -9.0, -8.6, GOLD_D, material="metal")
    bx(b, 63.0, 63.4, F + 9.6, F + 10.0, -15.0, -8.6, GOLD_D, material="metal")
    rig(b, "onair_bells", 63.2, F + 9.6, -11.8, span=5.4)
    b.mark("toy", 58.0, F, -11.8, what="bells", at=b.at(63.2, F + 8.0, -11.8))
    b.cyl([62.2, up + 2.4, -17.4], [2.4, 4.8, 2.4], "#3aa05a")
    b.cyl([62.2, up + 5.6, -17.4], [0.6, 1.6, 0.6], GOLD, material="metal")
    b.cyl([62.2, up + 7.1, -17.4], [1.3, 1.6, 1.3], GOLD, material="metal")
    for q in (0.6, 2.4):
        b.cyl([62.2, up + 0.6 + q, -17.4], [2.6, 0.3, 2.6], GOLD, collide=False, material="metal")
    rig(b, "wd_smoke", 62.2, up + 8.0, -17.4, n=4, rise=3.4, spread=0.5, size=0.9, colour="#ffffff", a=0.4)
    # ---- half a taxi: the front half, coming through the end wall
    _taxi(b, 62.0, F, -27.0)
    b.mark("toy", 57.6, F, -23.6, what="horn", at=b.at(62.0, F + 3.0, -25.0))
    _radio(b, 48.2, F, -21.4, "x+", "the Sound Effects Library")
    rig(b, "wd_npc", 60.4, F, 1.2, TURN["x-"], act="read", hold="clipboard", look="worker", seed=12)


def _taxi(b: ArenaArea, x: float, y: float, z: float) -> None:
    """The front half of a yellow cab, driving out of the wall behind it (+z)."""
    c, d = "#ffc21a", "#1a1a20"
    bx(b, x - 2.4, x + 2.4, y + 0.9, y + 3.0, z - 4.2, z + 3.2, c)
    bx(b, x - 1.9, x + 1.9, y + 3.0, y + 3.5, z - 0.4, z + 3.0, c)
    bx(b, x - 2.2, x + 2.2, y + 3.0, y + 5.4, z - 4.2, z - 1.4, "#9ac8e8", material="glass", alpha=0.6)
    bx(b, x - 2.3, x + 2.3, y + 5.4, y + 5.8, z - 4.4, z - 1.2, c)
    bx(b, x - 1.0, x + 1.0, y + 5.8, y + 6.5, z - 3.4, z - 2.4, "#fff0b8", material="neon")
    flat(b, "z+", z + 3.2, x, y + 2.0, 2.8, 1.7, CHROME, "onair_flute", t=0.2, material="metal", collide=True)
    bx(b, x - 2.7, x + 2.7, y + 0.7, y + 1.3, z + 3.4, z + 3.9, CHROME, material="metal")
    for s in (-1.0, 1.0):
        b.cyl([x + s * 1.9, y + 2.6, z + 3.36], [0.9, 0.4, 0.9], "#fff6d8", r=[math.pi / 2.0, 0.0, 0.0], collide=False,
              material="neon")
        b.cyl([x + s * 2.4, y + 1.1, z + 1.9], [2.2, 0.6, 2.2], d, r=[0.0, 0.0, math.pi / 2.0], collide=False)
        b.cyl([x + s * 2.74, y + 1.1, z + 1.9], [1.0, 0.1, 1.0], CHROME, r=[0.0, 0.0, math.pi / 2.0], collide=False, material="metal")
        flat(b, "x+" if s > 0 else "x-", x + s * 2.4, z - 1.6, y + 2.2, 4.6, 0.7, d, "onair_checker", t=0.05)
    pool(b, x, z + 6.4, y, 7.0, 6.0)


# ================================================================ the newsroom
def _desk(b: ArenaArea, x: float, y: float, z: float, q: int, prop: str = "typewriter", c: str = HONEY_D) -> None:
    stamp(b, [B(0.0, 2.6, 0.0, 5.0, 0.3, 2.6, c), B(-1.8, 0.0, 0.0, 1.2, 2.6, 2.3, WALNUT), B(1.8, 0.0, 0.0, 1.2, 2.6, 2.3, WALNUT),
              B(0.0, 1.0, 1.0, 2.4, 1.6, 0.16, WALNUT), B(1.9, 2.9, -0.5, 0.3, 1.5, 0.3, GOLD_D, m="metal"),
              B(1.9, 4.4, -0.2, 1.5, 0.4, 0.8, "#2a8a5a"), B(1.9, 4.28, -0.2, 1.3, 0.12, 0.6, WARM, m="neon", ghost=True),
              B(-1.6, 2.9, 0.4, 1.1, 0.24, 0.9, PAPER), B(-1.5, 3.14, 0.4, 1.0, 0.1, 0.8, "#ffd878")], x, z, y, q)
    if prop:
        place(b, prop, x, z, y + 2.9, q, hide=False)


def _newsroom(b: ArenaArea, walls: Walls) -> None:
    x0, x1, z0, z1 = NEWS
    lift = F + 1.4
    for r, sides in ((NEWS, ("x-", "x+", "z-", "z+")), (NEWS_IN, ("x+", "z-", "z+"))):
        ex = {"x+": [(z0, SHAFT_Z - HP, F - 1.0, FC + 1.0)]} if r is NEWS else None
        dress(b, walls, r, F, FC, "#dfeacc", "", sides=sides, bay=6.6, dado="#2a7a5a", dado_h=4.0, line=CHROME, rib="",
              crown="#2a7a5a", crown_h=1.0, cove="#c8ff7a", hue="g", fall=5.0, extra=ex)
    coat(b, (x0, x1, z0, 36.2), F, "#8ac8a0", "onair_checker", 7.2)
    coat(b, (x1, NEWS_IN[1], z0, SHAFT_Z - HP), F, "#8ac8a0", "onair_checker", 6.8)
    under(b, NEWS, FC, IVORY, "onair_acoustic", 8.0)
    under(b, NEWS_IN, FC, IVORY, "onair_acoustic", 6.8)
    # ---- the flash desk's platform under the windows
    bx(b, x0, x1, F, lift, 37.2, z1, WALNUT)
    bx(b, x0, x1, F, F + 0.7, 36.2, 37.2, WALNUT)
    coat(b, (x0, x1, 37.2, z1), lift, HONEY, "onair_boards", 7.0)
    coat(b, (x0, x1, 36.2, 37.2), F + 0.7, HONEY)
    neon(b, x0 + 0.4, x1 - 0.4, lift - 0.24, lift + 0.05, 37.15, 37.3, "#aaffcc")
    stamp(b, [B(0.0, 0.0, 0.0, 13.0, 3.2, 2.4, INK), B(0.0, 3.2, 0.0, 13.4, 0.3, 2.8, HONEY),
              B(0.0, 0.5, -1.22, 12.0, 2.2, 0.06, "#2a7a5a", dec="onair_rays", ghost=True)], -53.0, 40.6, lift, 0)
    for k, x in enumerate((-57.6, -53.0, -48.4)):
        _phones(b, x + 1.6, lift + 3.5, 40.6)
        rig(b, "wd_npc", x, lift, 42.6, math.pi, act="work", style="type" if k == 1 else "write", look="storekeeper", top=3.5,
            seat=1.4, bench=1, seed=20 + k)
    place(b, "typewriter", -53.0, 40.4, lift + 3.5, 0, hide=False)
    flat(b, "z-", z1, -53.6, F + 13.2, 14.0, 1.5, INK, sign("THE MIDNIGHT FLASH", INK, REDGLOW, 9.4), t=0.24, material="neon")
    # ---- the copy desk: a horseshoe, eyeshades round it
    cx, cz = -47.6, 27.0
    for q in ((cx - 5.6, cx + 5.6, cz + 2.6, cz + 5.0), (cx - 5.6, cx - 3.2, cz - 3.4, cz + 2.6), (cx + 3.2, cx + 5.6, cz - 3.4, cz + 2.6)):
        bx(b, q[0], q[1], F, F + 2.7, q[2], q[3], WALNUT)
        bx(b, q[0] - 0.2, q[1] + 0.2, F + 2.7, F + 3.0, q[2] - (0.2 if q[2] < cz else 0.0), q[3] + (0.2 if q[3] > cz + 3 else 0.0), HONEY)
    rig(b, "wd_npc", cx, F, cz + 1.0, 0.0, act="work", style="write", look="storekeeper", top=3.0, seed=24)
    rig(b, "onair_papers", cx, F + 3.02, cz + 3.8, w=10.0, d=1.8)
    for x, z in ((-59.0, 26.4), (-37.0, 27.6), (-37.0, 33.4)):
        _desk(b, x, F, z, 1 if x < -50 else 3)
        rig(b, "wd_npc", x + (2.2 if x < -50 else -2.2), F, z, TURN["x-" if x < -50 else "x+"], act="work", style="type", seat=1.4,
            bench=1, top=2.9, look="gent" if z < 30 else "lady", seed=int(z))
    # ---- the teletypes along the west wall, talking to themselves
    for k, z in enumerate((17.8, 21.4, 28.0, 31.6)):
        stamp(b, [B(0.0, 0.0, 0.0, 2.8, 2.8, 2.2, INK), B(0.0, 2.8, 0.0, 2.8, 1.5, 2.0, "#4a5a52", m="metal"),
                  B(0.0, 3.0, 1.02, 2.2, 0.9, 0.06, "#cfe8ff", m="glass", a=0.5, ghost=True),
                  B(0.0, 4.3, -0.3, 2.4, 0.2, 1.2, CHROME, m="metal")], x0 + 1.2, z, F, 1)
        rig(b, "onair_teletype", x0 + 2.4, F + 3.4, z, yaw=TURN["x+"], seed=k)
    b.mark("toy", -60.6, F, 21.0, what="bulletin", at=b.at(x0 + 1.6, F + 4.0, 21.4))
    framed(b, "x+", x0, 40.8, lift + 6.4, 4.6, 5.4, "onair_maybe", RED_D)
    # ---- the world, its clocks, the hour it is in each place (all of them midnight somewhere)
    for k in range(2):
        flat(b, "x-", x1, 38.0 - k * 7.6, F + 7.6, 7.6, 7.2, "#1a5a7a", "onair_world_%d" % k, t=0.06, off=0.05)
    for y in (F + 3.9, F + 11.3):
        flat(b, "x-", x1, 34.2, y, 15.8, 0.24, BRASS, t=0.16, material="metal")
    for k, name in enumerate(("NEW YORK", "LONDON", "CAIRO", "TOKYO", "HONOLULU")):
        z = 41.6 - k * 3.7
        flat(b, "x-", x1, z, F + 13.0, 2.7, 2.7, INK, "onair_clock", t=0.16, off=0.02)
        flat(b, "x-", x1, z, F + 11.76, 3.2, 0.5, INK, sign(name, INK, GOLD, 6.4), t=0.14)
        rig(b, "onair_clockhands", x1 - 0.2, F + 13.0, z, yaw=TURN["x-"], r=1.1, zone=(0, 5, 7, 14, -5)[k])
    # ---- the tube station: brass pipes to every floor
    x, z = -48.2, z0 + 0.7
    bx(b, x - 2.6, x + 2.6, F, F + 4.6, z0, z0 + 1.4, BRASS, material="metal")
    flat(b, "z+", z0 + 1.4, x, F + 2.4, 4.6, 3.6, GOLD_D, "onair_tubes", t=0.06)
    for k in range(4):
        px = x - 1.8 + k * 1.2
        b.cyl([px, F + 4.6 + 3.4, z], [0.8, 6.8, 0.8], "#e8d8a8", collide=False, material="glass", alpha=0.45)
        b.cyl([px, F + 11.5, z], [1.0, 0.3, 1.0], BRASS, collide=False, material="metal")
        b.cyl([px, (F + 11.6 + FC) / 2.0, z], [0.84, FC - F - 11.6, 0.84], BRASS, collide=False, material="metal")
        rig(b, "onair_capsule", px, F + 4.8, z, top=F + 11.4, seed=k)
    _radio(b, -34.4, F, 18.4, "x-", "the newsroom")
    # ---- two telephone booths in the way in from the lobby, papers in bales
    _phone_booth(b, -30.8, F, 21.9)
    for x, z in ((-59.0, 21.0), (-43.0, 21.0), (-59.0, 32.0), (-41.0, 33.0)):
        lamp(b, x, FC, z, 3.0, 3.2, "#f8ffe0", CHROME, F)
    for x in (-60.0, -47.0):
        lamp(b, x, FC, 41.0, 2.6, 3.2, "#f8ffe0", CHROME, lift)
    # ---- the news reader's glass box, in the corner by the windows
    gx = -41.2
    bx(b, gx - 0.15, gx + 0.15, lift, lift + 9.0, 40.4, z1, "#bfe8d8", material="glass", alpha=0.3)
    bx(b, gx, x1, lift + 9.0, lift + 9.4, 37.6, z1, INK)
    for z in (37.8, 40.4):
        bx(b, gx - 0.25, gx + 0.25, lift, lift + 9.0, z - 0.2, z + 0.2, INK)
    bx(b, -35.4, x1, lift, lift + 9.0, 37.65, 37.95, "#bfe8d8", material="glass", alpha=0.3)
    bx(b, -35.6, -35.2, lift, lift + 9.0, 37.6, 38.0, INK)
    stamp(b, fx.table(4.0, 2.2, HONEY, INK), -36.6, 42.2, lift, 0)
    _mic(b, -36.6, lift + 3.0, 42.6, 1.2)
    rig(b, "wd_npc", -36.6, lift, 40.4, 0.0, act="read", hold="clipboard", look="gent", seat=1.4, bench=1, seed=31)
    _on_air(b, "z-", 37.6, -38.3, lift + 10.38, 3.6, ears=False)


def _phone_booth(b: ArenaArea, x: float, y: float, z: float) -> None:
    c = "#c8402e"
    bx(b, x - 1.3, x + 1.3, y, y + 0.2, z - 1.2, z + 1.2, WALNUT)
    for dx in (-1.2, 1.2):
        bx(b, x + dx - 0.1, x + dx + 0.1, y + 0.2, y + 8.0, z - 1.2, z + 1.2, c)
    bx(b, x - 1.1, x + 1.1, y + 0.2, y + 8.0, z + 1.0, z + 1.2, c)
    bx(b, x - 1.4, x + 1.4, y + 8.0, y + 8.8, z - 1.3, z + 1.3, c)
    flat(b, "z-", z - 1.3, x, y + 8.4, 2.4, 0.6, "#fff0c8", sign("TELEPHONE", "#fff0c8", RED_D, 4.0), t=0.06, material="neon")
    bx(b, x - 0.5, x + 0.5, y + 3.6, y + 5.2, z + 0.7, z + 1.0, INK)


# ================================================================ the sponsor's kitchen
FLAVOURS = [("LIME", LIME), ("RASPBERRY", RASP), ("ORANGE", ORANGE), ("LEMON", LEMON), ("BLUEBERRY", BLUEB), ("GRAPE", GRAPE)]
JELLY_TIERS = [(4.8, 3.2), (3.4, 2.8)]      # half width, height, from the stand (18) up


def _kitchen(b: ArenaArea, walls: Walls) -> None:
    x0, x1, z0, z1 = KITCHEN
    jx, jz = JELLY
    dress(b, walls, KITCHEN, F, FC, MINT, "onair_grid", bay=6.4, tile=6.4, dado=PINK, dado_h=3.8, line=CHROME, crown=PINK, crown_h=1.2,
          cove="#ff8ac8", hue="p", fall=5.0)
    coat(b, KITCHEN, F, "#ffc8d8", "onair_checker", 6.4)
    under(b, KITCHEN, FC, "#ffd8ec", "onair_coffer", 6.4, skip=[SKYLIGHT])
    # ---- the stand, like a cake's: two steps and a rim of bulbs
    for half, y0, y1, c in ((8.0, F, F + 1.0, "#ff8ab0"), (6.6, F + 1.0, F + 2.0, IVORY)):
        bx(b, jx - half, jx + half, y0, y1, jz - half, jz + half, c)
        for s in (-1.0, 1.0):
            neon(b, jx - half + 0.3, jx + half - 0.3, y1 - 0.3, y1 - 0.08, jz + s * (half + 0.03) - 0.05, jz + s * (half + 0.03) + 0.05,
                 "#fff0c0")
            neon(b, jx + s * (half + 0.03) - 0.05, jx + s * (half + 0.03) + 0.05, y1 - 0.3, y1 - 0.08, jz - half + 0.3, jz + half - 0.3,
                 "#fff0c0")
    y = F + 2.0
    for half, h in JELLY_TIERS:             # (what you bounce on; the ``onair_jelly`` rig is what you see)
        bx(b, jx - half, jx + half, y, y + h, jz - half, jz + half, LIME, alpha=0.0)
        y += h
    rig(b, "onair_jelly", jx, F + 2.0, jz, tiers=[list(t) for t in JELLY_TIERS], c=LIME)
    pool(b, jx, jz, F, 24.0, 24.0, "g")
    b.mark("toy", jx, F, jz - 10.2, what="jelly", at=b.at(jx, F + 5.0, jz))
    # ---- the skylight's rim, and the light down through it
    sx0, sx1, sz0, sz1 = SKYLIGHT
    for q in ((sx0 - 0.02, sx0 + 0.1, sz0, sz1), (sx1 - 0.1, sx1 + 0.02, sz0, sz1), (sx0, sx1, sz0 - 0.02, sz0 + 0.1), (sx0, sx1, sz1 - 0.1, sz1 + 0.02)):
        neon(b, q[0], q[1], FC + 0.2, FC + 0.6, q[2], q[3], "#ff8ac0")
    # ---- six tanks of syrup along the east wall, bubbling
    for k, (name, c) in enumerate(FLAVOURS):
        z = 18.6 + k * 4.5
        bx(b, 61.8, x1, F, F + 1.4, z - 1.7, z + 1.7, CHROME, material="metal")
        b.cyl([63.2, F + 6.0, z], [2.9, 9.2, 2.9], c, material="glass", alpha=0.72)
        b.cyl([63.2, F + 10.9, z], [3.2, 0.6, 3.2], CHROME, material="metal")
        b.cyl([63.2, (F + 11.2 + FC) / 2.0, z], [0.8, FC - F - 11.2, 0.8], CHROME, collide=False, material="metal")
        flat(b, "x-", 61.8, z, F + 0.7, 3.0, 0.9, INK, sign(name, INK, IVORY, 3.3), t=0.08)
        rig(b, "onair_bubbles", 63.2, F + 1.8, z, h=8.4, r=1.0, seed=k)
    # ---- the setting line: a belt of small ones, shivering by
    bx(b, 56.4, 58.8, F, F + 2.6, 24.0, 40.0, CHROME, material="metal")
    coat(b, (56.6, 58.6, 24.0, 40.0), F + 2.6, INK)
    rig(b, "onair_belt", 57.6, F + 2.64, 32.0, span=16.0)
    # ---- the demonstration counter, the cook at it, the ranges, two great ice boxes
    stamp(b, fx.counter(10.0, 3.2, "#fff4f8", CHROME, "#ff9ac0"), 34.6, 41.4, F, 2)
    rig(b, "wd_npc", 34.6, F, 43.4, math.pi, act="stir", look="chef", top=3.2, pot=1, hold="spoon", seed=40)
    place(b, "mixing_bowl", 37.4, 41.4, F + 3.2, 0, hide=False)
    place(b, "gateau", 31.4, 41.4, F + 3.2, 0, hide=False)
    for x, c in ((29.4, "#ff9ac0"), (33.2, "#8ae0c0")):
        stamp(b, fx.fridge(c, 3.4, 3.0, 8.4), x, z0 + 1.6, F, 0)
    stamp(b, fx.stove(4.4, 3.2), 48.6, z0 + 1.7, F, 0)
    stamp(b, fx.sink_unit(5.0, 3.2), 51.4, z1 - 1.7, F, 2)
    stamp(b, fx.counter(7.0, 3.0, "#fff4f8", CHROME, "#8ae0c0"), 45.0, z1 - 1.6, F, 2)
    rig(b, "onair_jellies", 45.0, F + 3.24, z1 - 1.6, span=6.0, n=4)
    # ---- the moulds on the wall: copper castles, fish, stars
    for k in range(5):
        x = 47.4 + (k - 2) * 2.0
        shapes = ("star", "flower", "gem", "heart", "disc")
        b.add(shapes[k], [x, F + 8.6 + (k % 2) * 1.6, z0 + 0.2], [1.6, 1.6, 0.26], ("#e8884a", GOLD, "#ff9a7a", "#e8884a", GOLD)[k],
              collide=False, material="metal")
    # ---- the sign: a jelly in lights
    flat(b, "x+", x0, 30.4, F + 9.2, 12.4, 5.4, "#2a1030", "onair_quiver", t=0.2, off=0.02)
    for yy in (F + 6.4, F + 12.0):
        flat(b, "x+", x0, 30.4, yy, 12.8, 0.2, RASP, t=0.18, off=0.0, material="neon")
    halo(b, "x+", x0, 30.4, F + 9.2, 20.0, 12.0, "p", off=0.32)
    for x, z in ((33.0, 21.0), (33.0, 35.0), (57.0, 20.0), (57.0, 41.6)):
        lamp(b, x, FC, z, 2.6, 3.2, "#fff0f4", CHROME, F, "p")
    for z in (27.6, 33.2):
        stamp(b, _bench(5.0, RASP), x0 + 1.0, z, F, 1)
    _radio(b, 28.0, F, 24.4, "x+", "the Sponsor's Kitchen")


# ================================================================ backstage
ROOMS = {"drake": (-45.6, -30.4), "vent": (-29.6, -15.8), "fire": (-15.0, -8.0), "green": (-7.2, 13.2), "wardrobe": (14.0, 29.6),
         "announcer": (30.4, 45.6)}


def _vanity(b: ArenaArea, x: float, y: float, z: float, look: str) -> None:
    """A dressing table, its mirror ringed with bulbs, against a wall behind it."""
    q = QUARTER[look]
    parts = [B(0.0, 2.6, 0.0, 6.4, 0.3, 2.0, IVORY), B(-2.4, 0.0, 0.0, 1.4, 2.6, 1.9, ROSE), B(2.4, 0.0, 0.0, 1.4, 2.6, 1.9, ROSE),
             B(0.0, 2.9, -0.86, 5.6, 5.0, 0.2, GOLD, m="metal"), B(0.0, 3.3, -0.74, 4.6, 4.2, 0.06, "#cfe4f0", dec="mirror", ghost=True)]
    for k in range(5):
        parts += [B(-2.5, 3.4 + k * 0.95, -0.7, 0.4, 0.4, 0.24, WARM, m="neon", ghost=True),
                  B(2.5, 3.4 + k * 0.95, -0.7, 0.4, 0.4, 0.24, WARM, m="neon", ghost=True)]
    for k in range(4):
        parts.append(B(-1.5 + k, 7.44, -0.7, 0.4, 0.3, 0.24, WARM, m="neon", ghost=True))
    parts += [C(-1.6, 2.9, 0.2, 0.5, 0.7, 0.5, RASP), C(-0.9, 2.9, 0.4, 0.4, 0.5, 0.4, GOLD), B(1.2, 2.9, 0.3, 0.9, 0.3, 0.7, ROSE),
              C(0.0, 0.0, 2.2, 1.7, 1.3, 1.7, ROSE)]
    stamp(b, parts, x, z, y, q)


def _backstage(b: ArenaArea, walls: Walls) -> None:
    zc = (IZ0, ZK - HP)
    # ---- the corridor of stars
    dress(b, walls, ARTISTS, F, FC, "#c8506a", "onair_fans", sides=("z-", "z+"), bay=6.6, tile=6.6, dado=WALNUT, dado_h=3.6, line=GOLD,
          crown=WALNUT, crown_h=1.0, cove=AMBER, fall=5.0)
    coat(b, (-XT - HP, XT + HP, ZK + HP, ZN - HP), F, BURGUNDY, "onair_carpet", 6.2)
    under(b, ARTISTS, FC, IVORY, "onair_coffer", 6.2)
    for x in (-40.0, -28.0, -11.5, 4.0, 16.0, 30.0, 42.0):
        lamp(b, x, FC, -35.5, 2.6, 3.0, floor_y=F)
    stars = [(-43.6, "MISS VIVIENNE DRAKE"), (-28.4, "THE GREAT ALDO & CHUM"), (3.4, "THE GREEN ROOM"), (26.8, "WARDROBE"),
             (43.4, "MR. REX HALLIDAY")]
    for x, name in stars:
        flat(b, "z+", ZK + HP, x, F + 7.6, 2.2, 2.2, INK, "onair_star", t=0.1)
        flat(b, "z+", ZK + HP, x, F + 5.8, 3.0, 0.9, INK, sign(name, INK, GOLD, 3.3), t=0.1)
    for x, k in ((-30.0, 6), (-2.0, 7), (18.0, 0), (36.0, 2)):
        framed(b, "z-", ZN - HP, x, F + 7.6, 3.4, 4.6, "onair_show_%s" % SHOWS[k][0], GOLD)
    flat(b, "z-", ZN - HP, -19.0, F + 7.4, 5.6, 4.6, "#1e2a24", "onair_rundown", t=0.1)
    _on_air(b, "z-", ZN - HP, -11.5, F + 11.0, 4.6)
    _on_air(b, "z-", ZN - HP, 6.4, F + 11.0, 4.0)
    for x in (-34.0, 24.0):
        stamp(b, _bench(5.0, "#c8963a"), x, ZN - HP - 0.95, F, 2)
    # ---- Miss Drake: roses, bulbs, a screen, more roses
    a, e = ROOMS["drake"]
    r = (a, e) + zc
    dress(b, walls, r, F, FC, "#f8c8d0", "onair_panel", bay=5.4, dado=ROSE, dado_h=3.4, line=GOLD, crown=ROSE, crown_h=1.0, cove=WARM, hue="p", fall=5.0)
    coat(b, r, F, "#e8a0b0", "onair_carpet", 5.2)
    under(b, r, FC, IVORY, "onair_coffer", 5.4)
    _vanity(b, a + 1.2, F, -44.2, "x+")
    rig(b, "wd_npc", a + 4.4, F, -44.2, TURN["x-"], act="stand", look="lady", seed=41)
    stamp(b, fx.sofa("#d8406a", 7.0, 3.0), -35.6, IZ0 + 1.7, F, 0)
    for k in range(3):
        bx(b, -31.6 - k * 0.5, -31.4 - k * 0.5, F, F + 6.6, -41.0 + k * 1.3 - 0.6, -41.0 + k * 1.3 + 0.6, ("#e8a0b0", GOLD, "#e8a0b0")[k])
    for x, z in ((-43.6, -47.6), (-31.4, -47.8), (-44.4, -40.8)):
        place(b, "rose_vase", x, z, F, hide=False)
    framed(b, "z+", IZ0, -43.0, F + 7.4, 2.8, 3.6, "onair_fanletter", GOLD)
    lamp(b, -38.0, FC, -44.4, 2.8, 3.4, "#ffd8e0", GOLD, F, "p")
    # ---- the ventriloquist's room, and who is sitting in his chair
    a, e = ROOMS["vent"]
    r = (a, e) + zc
    dress(b, walls, r, F, FC, "#8a6ad0", "onair_fans", bay=5.4, tile=5.4, dado=VIOLET_D, dado_h=3.4, line=GOLD, crown=VIOLET_D, crown_h=1.0, cove=VGLOW,
          hue="v", fall=5.0)
    coat(b, r, F, HONEY_D, "onair_parquet", 5.2)
    under(b, r, FC, "#4a3a7a", "onair_rays", 6.9)
    stamp(b, _armchair("#c83a4a"), -23.4, -46.4, F, 0)
    rig(b, "onair_dummy", -23.4, F + 1.6, -46.2)
    pool(b, -23.4, -44.6, F, 8.0, 8.0)
    place(b, "school_trunk", -18.0, -46.8, F, hide=False)
    place(b, "school_trunk", -18.2, -43.6, F, 1, hide=False)
    place(b, "top_hat", -18.0, -46.8, F + 1.9, hide=False)
    framed(b, "z+", IZ0, -18.4, F + 7.6, 3.4, 4.6, "onair_aldo", GOLD)
    lamp(b, -22.8, FC, -43.4, 3.4, 3.0, "#e8d0ff", GOLD)
    # ---- the way out to the fire stair
    a, e = ROOMS["fire"]
    r = (a, e) + zc
    dress(b, walls, r, F, FC, "#d8d0b8", "onair_brick", sides=("x-", "x+", "z-"), bay=5.0, tile=4.6, dado=RED_D, dado_h=3.4, line=INK, crown="")
    coat(b, (a, e, zc[0], ZK + HP), F, "#6a6a78", "onair_plate", 5.0)
    under(b, r, FC, "#8a8478")
    ghost(b, -13.2, -9.8, FC - 0.4, FC - 0.04, -44.6, -43.6, WARM, material="neon")
    flat(b, "z+", IZ0, -11.5, F + 11.0, 4.4, 1.5, "#0a2a1a", sign("FIRE STAIR", "#0a2a1a", "#5aff9a", 2.9), t=0.12, material="neon")
    pool(b, -11.5, -44.0, F, 7.0, 9.0, "g")
    # ---- the green room (it is green)
    a, e = ROOMS["green"]
    r = (a, e) + zc
    dress(b, walls, r, F, FC, "#6ac888", "onair_panel", bay=6.2, dado="#1a6a4a", dado_h=3.4, line=GOLD, crown="#1a6a4a", crown_h=1.0, cove="#e8ffc8", hue="g", fall=5.0)
    coat(b, r, F, "#1a6a4a", "onair_carpet", 5.2)
    under(b, r, FC, IVORY, "onair_coffer", 6.8)
    stamp(b, fx.sofa("#2a9a5a", 9.0, 3.4), 3.0, IZ0 + 1.8, F, 0)
    stamp(b, _armchair("#2a9a5a"), -5.0, -45.4, F, 1)
    b.cyl([3.0, F + 0.8, -43.0], [3.0, 1.6, 3.0], WALNUT)
    place(b, "teacups", 3.0, -43.0, F + 1.6, hide=False)
    stamp(b, [B(0.0, 0.0, 0.0, 5.0, 3.2, 2.0, WALNUT), C(-1.4, 3.2, 0.0, 1.3, 2.4, 1.3, CHROME, m="metal"), C(0.6, 3.2, 0.2, 0.5, 0.5, 0.5, IVORY),
              C(1.4, 3.2, -0.2, 0.5, 0.5, 0.5, IVORY)], 11.8, -41.6, F, 3)
    _radio(b, -5.6, F, -47.6, "z+", "the green room")
    for k, (x, z, yaw) in enumerate(((0.8, -46.8, 0.3), (4.6, -46.8, -0.2))):
        rig(b, "wd_npc", x, F, z, yaw, act="read" if k else "sit", seat=1.5, look="gent" if k else "lady", hold="newspaper" if k else "mug", seed=44 + k)
    lamp(b, 3.0, FC, -44.0, 2.6, 3.6, "#f0ffd8", GOLD, F, "g")
    # ---- wardrobe: it is radio, nobody can explain it
    a, e = ROOMS["wardrobe"]
    r = (a, e) + zc
    dress(b, walls, r, F, FC, "#f0a858", "onair_panel", bay=5.4, dado=BURGUNDY, dado_h=3.4, line=GOLD, crown=BURGUNDY, crown_h=1.0, cove=WARM, fall=5.0)
    coat(b, r, F, HONEY, "onair_boards", 5.4)
    under(b, r, FC, IVORY, "onair_coffer", 5.4)
    rng = random.Random(38)
    for z in (-47.4,):
        for dx in (15.4, 28.2):
            b.cyl([dx, F + 3.2, z], [0.24, 6.4, 0.24], CHROME, material="metal")
        bx(b, 15.3, 28.3, F + 6.2, F + 6.4, z - 0.1, z + 0.1, CHROME, material="metal")
        x = 15.8
        while x < 27.8:
            w = rng.uniform(0.3, 0.55)
            h = rng.uniform(3.6, 5.2)
            bx(b, x, x + w, F + 6.1 - h, F + 6.1, z - 0.9, z + 0.9, rng.choice([RASP, JADE, BLUEB, GOLD_D, IVORY, GRAPE, CORAL, NAVY_L, INK_L, ROSE]))
            x += w + 0.08
    flat(b, "z+", IZ0, 21.8, F + 9.4, 9.0, 1.6, INK, sign("IT IS RADIO. NOBODY KNOWS WHY EITHER.", INK, LEMON, 5.6), t=0.1)
    for x, z in ((15.6, -41.4), (27.4, -41.6)):
        place(b, "dress_form", x, z, F, hide=False)
    lamp(b, 21.8, FC, -43.2, 2.8, 3.2, floor_y=F)
    # ---- Mr. Halliday, who says the name of the station four hundred times a week
    a, e = ROOMS["announcer"]
    r = (a, e) + zc
    dress(b, walls, r, F, FC, "#6aa8d8", "onair_panel", bay=5.4, dado=NAVY, dado_h=3.4, line=CHROME, crown=NAVY, crown_h=1.0, cove=WARM, hue="b", fall=5.0)
    coat(b, r, F, NAVY, "onair_carpet", 5.2)
    under(b, r, FC, IVORY, "onair_coffer", 5.4)
    _vanity(b, e - 1.2, F, -44.4, "x-")
    stamp(b, _armchair("#3a6ac8"), 33.4, -46.2, F, 0)
    place(b, "gramophone", 37.6, -47.2, F, hide=False)
    _mic(b, 39.6, F, -42.4, 3.8)
    place(b, "globe", 32.0, -41.0, F, hide=False)
    lamp(b, 38.0, FC, -44.4, 2.8, 3.2, floor_y=F, hue="b")
    # ---- the two stair towers: green tiles and red ones
    for s, r, c, dd, hue in ((-1.0, TOWER_W, "#7ad8a8", "#1a6a4a", "g"), (1.0, TOWER_E, "#f0957a", "#8a2a20", "a")):
        for k, (y0, y1) in enumerate(((W, WC), (F, FC), (G, NT - 1.2))):
            dress(b, walls, r, y0, y1, c, "onair_grid", bay=8.2, tile=6.6, dado=dd, dado_h=2.2, line=CHROME, crown="", cove="")
            flat(b, "z-", ZN - HP, s * 62.0, y0 + 9.0, 3.6, 3.6, INK, sign(("39", "40", "41")[k], INK, IVORY, 1.0), t=0.1)
            sconce(b, "x+" if s > 0 else "x-", s * (XT + HP), -42.6, y0 + 7.0, hue=hue)
            pool(b, s * 48.4, -35.4, y0, 9.0, 8.0, hue)
        q = sorted((s * WELL_X[0], s * (XT + HP)))
        for y in (F, G):
            coat(b, (q[0], q[1], IZ0, LANE_S[1]), y, dd, "onair_checker", 5.0)
            coat(b, (r[0], r[1], LANE_S[1], r[3]), y, dd, "onair_checker", 5.4)
        under(b, r, NT - 1.2, IVORY, "onair_coffer", 6.2)
        lamp(b, s * 55.6, NT - 1.2, -43.6, 5.0, 4.4)


# ================================================================ upstairs
def _office(b: ArenaArea, walls: Walls) -> None:
    x0, x1, z0, z1 = OFFICE
    dress(b, walls, OFFICE, G, OC, "#c87a3a", "onair_veneer", bay=5.6, dado=INK, dado_h=3.0, line=GOLD, rib=GOLD, rib_w=0.24, crown=INK, crown_h=1.2,
          cove=AMBER, fall=6.0)
    coat(b, OFFICE, G, "#1a4a5a", "onair_carpet", 6.4)
    under(b, OFFICE, OC, INK_L, "onair_rays", 9.6)
    tray(b, OFFICE, OC, INK, [(1.0, 0.5, INK), (1.8, 0.25, GOLD_D)], "")
    # the desk on its dais, the chair, the man who is never in it
    bx(b, -33.4, x1, G, G + 0.8, 22.0, 32.2, INK)
    coat(b, (-33.2, x1, 22.2, 32.0), G + 0.8, "#a02438", "onair_carpet", 5.0)
    neon(b, -33.5, -33.38, G + 0.4, G + 0.6, 22.4, 31.8, AMBER)
    stamp(b, [B(0.0, 0.0, 0.0, 8.0, 2.8, 3.0, INK), B(0.0, 2.8, 0.0, 8.6, 0.3, 3.4, "#7a3a1c"), B(0.0, 0.3, 1.52, 7.2, 2.2, 0.06, HONEY, dec="onair_rays", ghost=True)],
          -31.0, 27.0, G + 0.8, 3)
    stamp(b, [B(0.0, 0.0, 0.0, 2.6, 1.4, 2.4, INK), RB(0.0, 1.4, -0.9, 2.8, 4.6, 0.7, "#a8283a", dec="onair_quilt")], -27.9, 27.0, G + 0.8, 3)
    _phones(b, -31.0, G + 3.9, 29.6)
    place(b, "trophy", -31.0, 24.4, G + 3.9, hide=False)
    framed(b, "x-", x1, 27.0, G + 7.6, 5.0, 6.0, "onair_portrait", GOLD)
    sconce(b, "x-", x1, 22.6, G + 7.4)
    sconce(b, "x-", x1, 31.4, G + 7.4)
    # the tower in little, under glass; the fish; the sofa; the bar in the globe
    stamp(b, [B(0.0, 0.0, 0.0, 4.4, 2.4, 3.4, INK), B(0.0, 2.4, 0.0, 3.4, 1.2, 2.4, STONE), B(0.0, 3.6, 0.0, 2.6, 0.9, 1.7, STONE),
              B(0.0, 4.5, 0.0, 1.4, 0.8, 1.0, STONE), B(0.0, 4.9, 0.5, 1.3, 0.3, 0.1, REDGLOW, m="neon", ghost=True), C(0.0, 5.3, 0.0, 0.1, 1.8, 0.1, RED, m="metal"),
              B(0.0, 2.4, 0.0, 4.2, 5.0, 3.2, "#cfe8ff", m="glass", a=0.22)], -42.4, 30.6, G, 0)
    stamp(b, [B(0.0, 0.0, 0.0, 6.4, 2.6, 1.8, INK), B(0.0, 2.6, 0.0, 6.2, 2.6, 1.6, "#5ac8f0", m="glass", a=0.4), B(0.0, 5.2, 0.0, 6.4, 0.3, 1.8, INK),
              B(0.0, 2.6, 0.0, 6.0, 0.4, 1.4, "#f0d8a0", ghost=True)], -42.0, z0 + 1.0, G, 0)
    rig(b, "onair_fish", -42.0, G + 4.0, z0 + 1.0, w=5.4, h=1.7)
    stamp(b, fx.sofa("#a8283a", 6.4, 3.2), -29.8, z0 + 1.8, G, 0)
    _radio(b, -44.4, G, 26.0, "x+", "the President's office")
    lamp(b, -39.0, OC, 25.0, 2.4, 3.8, floor_y=G)


def _transmitter(b: ArenaArea, walls: Walls) -> None:
    x0, x1, z0, z1 = XMTR
    dress(b, walls, XMTR, G, GC, "#5a4ab8", "onair_grid", bay=6.4, tile=6.4, dado="#2a1a5a", dado_h=3.0, line="#e08a4a", crown="#2a1a5a", crown_h=1.4,
          cove=VGLOW, hue="v", fall=8.0)
    coat(b, (x0, x1, z0, z1), G, "#4a3a8a", "onair_checker", 6.4, skip=[(XM_STAIR[0], x1, XM_STAIR[3], 5.0)])
    under(b, (x0, 58.4, z0, z1), GC, "#2a1a5a", "onair_coffer", 6.4)
    under(b, (58.4, x1, z0, -13.2), GC, "#2a1a5a", "onair_coffer", 6.4)
    # ---- three great valves on a black glass island, behind a copper rail
    bx(b, x0, 52.6, G, G + 1.2, -30.0, -3.4, INK)
    neon(b, 52.58, 52.7, G + 0.7, G + 0.96, -29.6, -3.8, VGLOW)
    copper = "#e08a4a"
    for k, z in enumerate((-25.4, -16.8, -8.2)):
        b.cyl([49.4, G + 1.8, z], [5.6, 1.2, 5.6], copper, material="metal")
        b.cyl([49.4, G + 2.7, z], [4.6, 0.6, 4.6], INK)
        b.cyl([49.4, G + 7.0, z], [4.3, 8.0, 4.3], "#d8c0ff", material="glass", alpha=0.3)
        b.sphere([49.4, G + 11.0, z], [4.3, 3.0, 4.3], "#d8c0ff", material="glass", alpha=0.3, collide=False)
        b.cyl([49.4, G + 12.7, z], [1.4, 0.6, 1.4], copper, collide=False, material="metal")
        b.cyl([49.4, (G + 13.0 + GC) / 2.0, z], [0.5, GC - G - 13.0, 0.5], copper, collide=False, material="metal")
        for j in range(3):
            b.cyl([49.4, G + 1.5 + j * 0.34, z], [6.0, 0.16, 6.0], "#ffb070", collide=False, material="metal")
        rig(b, "onair_valve", 49.4, G + 3.0, z, h=8.4, r=1.9, seed=k)
        pool(b, 54.4, z, G, 9.0, 10.0, "v")
    guard(b, "z", 52.5, -30.0, -3.4, G + 1.2, copper, "#ffb070", height=2.6, glass=False, t=0.16)
    # ---- the feeder: copper bars along the ceiling and up through it to the mast
    for dx in (0.0, 1.2):
        ghost(b, 49.0 + dx, 49.4 + dx, GC - 1.4, GC - 1.0, z0, z1, copper, material="metal")
        for z in (-28.0, -12.0, 3.0):
            b.cyl([49.2 + dx, GC - 0.5, z], [0.3, 1.0, 0.3], IVORY, collide=False)
    # ---- the controls along the windows: dials, wheels, a knife switch as long as an arm
    for z in (-29.0, -25.4, -21.8, -18.2):
        stamp(b, [B(0.0, 0.0, 0.0, 3.4, 7.0, 1.6, "#2e2a4a"), B(0.0, 0.5, 0.81, 3.0, 2.6, 0.06, "#4a4470", dec="onair_knobs", ghost=True),
                  B(0.0, 3.6, 0.81, 3.0, 3.0, 0.06, "#fff0c8", dec="onair_gauge", ghost=True, m="neon")], x1 - 0.9, z, G, 3)
    rig(b, "onair_arc", x1 - 1.0, G + 7.0, -23.6, h=4.6)
    flat(b, "z-", z1, 49.4, G + 10.6, 5.6, 3.0, LEMON, "onair_danger", t=0.12)
    flat(b, "z+", z0, 49.8, G + 9.4, 5.6, 3.0, LEMON, "onair_danger", t=0.12)
    rig(b, "wd_npc", 60.6, G, -21.0, TURN["x+"], act="work", style="write", look="engineer", top=3.4, seed=51)
    _radio(b, 57.4, G, -30.2, "z+", "the transmitter room")


def _hedge(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, c: str = LEAF_D) -> None:
    bx(b, x0, x1, y0, y1, z0, z1, c, studs=True)


def _topiary(b: ArenaArea, x: float, y: float, z: float, kind: str) -> None:
    """A box clipped into an animal out of nothing but boxes."""
    a, c = LEAF, LEAF_D

    def p(cx: float, y0: float, cz: float, w: float, h: float, d: float, col: str = a) -> None:
        bx(b, x + cx - w / 2.0, x + cx + w / 2.0, y + y0, y + y0 + h, z + cz - d / 2.0, z + cz + d / 2.0, col)

    if kind == "elephant":
        for dx in (-1.4, 1.4):
            for dz in (-1.0, 1.0):
                p(dx, 0.0, dz, 1.1, 2.2, 1.1, c)
        p(0.0, 2.2, 0.0, 4.4, 2.8, 3.2)
        p(2.9, 3.0, 0.0, 2.0, 2.4, 2.2)
        p(4.1, 1.0, 0.0, 0.7, 3.4, 0.7, c)
        for dz in (-1.5, 1.5):
            p(2.6, 3.0, dz, 0.4, 2.2, 0.9, c)
    elif kind == "giraffe":
        for dx in (-1.1, 1.1):
            for dz in (-0.7, 0.7):
                p(dx, 0.0, dz, 0.7, 3.4, 0.7, c)
        p(0.0, 3.4, 0.0, 3.2, 2.0, 2.0)
        p(1.2, 5.4, 0.0, 1.1, 5.4, 1.1)
        p(1.9, 10.8, 0.0, 2.6, 1.3, 1.2)
        for dz in (-0.35, 0.35):
            p(1.0, 12.1, dz, 0.3, 0.8, 0.3, c)
    elif kind == "swan":
        p(0.0, 0.0, 0.0, 4.2, 1.8, 2.4)
        p(-1.6, 1.8, 0.0, 1.4, 0.9, 1.6, c)
        p(1.6, 1.8, 0.0, 0.8, 3.4, 0.8)
        p(2.1, 5.2, 0.0, 1.6, 0.9, 0.9)
        p(3.1, 5.3, 0.0, 0.5, 0.5, 0.5, ORANGE)
    else:                                   # a microphone, of course
        p(0.0, 0.0, 0.0, 2.6, 0.7, 2.6, c)
        p(0.0, 0.7, 0.0, 0.8, 3.0, 0.8, c)
        p(0.0, 3.7, 0.0, 2.4, 3.6, 1.6)
        for k in range(3):
            p(0.0, 4.2 + k * 1.0, 0.0, 2.6, 0.3, 1.8, c)


def _lamp_post(b: ArenaArea, x: float, y: float, z: float, c: str = WARM, hue: str = "w", h: float = 8.0) -> None:
    b.cyl([x, y + h / 2.0, z], [0.6, h, 0.6], INK, material="metal")
    b.cyl([x, y + 0.4, z], [1.4, 0.8, 1.4], INK, material="metal")
    for k in range(3):
        b.cyl([x, y + h + 0.3 + k * 0.7, z], [1.9 - k * 0.3, 0.5, 1.9 - k * 0.3], c, collide=False, material="neon")
        b.cyl([x, y + h + 0.64 + k * 0.7, z], [2.2 - k * 0.3, 0.2, 2.2 - k * 0.3], CHROME, collide=False, material="metal")
    pool(b, x, z, y, 13.0, 13.0, hue)


def _terraces(b: ArenaArea) -> None:
    # ---- the paving, wet: a dark border, pale squares
    south_west = [(IX0, -46.4, ZR + HP, IZ1), (-46.4, -XL - HP, 34.4, IZ1)]
    for r in south_west:
        coat(b, r, G, "#8a9ac8", "onair_wet", 7.0)
    # ---- the Executive Terrace: lawns a step up, the beasts on them
    beds = [(-64.0, -58.4, 18.0, 29.0), (-54.0, -48.4, 27.0, 32.0), (-45.0, -34.4, 40.6, 44.4), (-64.0, -57.0, 37.0, 44.4)]
    for k, r in enumerate(beds):
        bx(b, r[0], r[1], G, G + 1.2, r[2], r[3], STONE_L)
        bx(b, r[0] + 0.5, r[1] - 0.5, G + 1.2, G + 1.6, r[2] + 0.5, r[3] - 0.5, "#4ab04a", studs=True, material="grass")
    _topiary(b, -61.6, G + 1.6, 21.6, "elephant")
    _topiary(b, -51.4, G + 1.6, 29.6, "giraffe")
    _topiary(b, -42.0, G + 1.6, 42.4, "swan")
    _topiary(b, -36.6, G + 1.6, 42.4, "mic")
    # a fountain in the crook of it, stepped like everything else
    fx0, fz = -51.6, 38.6
    for s, y0, y1, c in ((3.6, G, G + 1.2, STONE_L), (2.9, G + 1.2, G + 1.24, "#4ab8e8"), (1.6, G + 1.2, G + 3.0, STONE), (0.8, G + 3.0, G + 4.6, STONE_L)):
        bx(b, fx0 - s, fx0 + s, y0, y1, fz - s, fz + s, c, **({"material": "glass", "alpha": 0.8} if c == "#4ab8e8" else {}))
    rig(b, "onair_fountain", fx0, G + 4.6, fz, base=G + 1.2)
    pool(b, fx0, fz, G, 16.0, 16.0, "b")
    # a pavilion in the corner to listen to the show from, dry
    px, pz = -60.6, 33.4
    for dx in (-3.6, 3.6):
        for dz in (-2.8, 2.8):
            bx(b, px + dx - 0.35, px + dx + 0.35, G, G + 9.4, pz + dz - 0.35, pz + dz + 0.35, STONE_L)
    for k, s in enumerate((0.0, 1.0, 2.0)):
        bx(b, px - 4.8 + s, px + 4.8 - s, G + 9.4 + k * 0.8, G + 10.2 + k * 0.8, pz - 4.0 + s, pz + 4.0 - s, (JADE, GOLD, JADE)[k])
    ghost(b, px - 1.4, px + 1.4, G + 9.1, G + 9.4, pz - 1.0, pz + 1.0, WARM, material="neon")
    pool(b, px, pz, G, 12.0, 10.0)
    _radio(b, px - 2.6, G, pz - 1.6, "x+", "the Executive Terrace")
    for x, z in ((-56.0, 18.4), (-47.6, 25.4), (-47.6, 36.0), (-30.0, 36.6), (-30.0, 43.6), (-54.6, 43.6)):
        _lamp_post(b, x, G, z)
    stamp(b, _bench(6.0, JADE), -38.0, 35.4, G, 0)
    for x in (-58.6, -50.8, -43.0, -35.2):                      # finials along the parapet
        bx(b, x - 0.9, x + 0.9, G + 3.2, G + 4.4, Z1 - T, Z1, STONE_L)
        bx(b, x - 0.5, x + 0.5, G + 4.4, G + 6.0, Z1 - 1.0, Z1 - 0.2, GOLD, material="metal")
    # ---- the sponsor's roof: the skylight over the jelly, a rim to it, the sign, the mint
    coat(b, (XL + HP, IX1, ZR + HP, IZ1), G, "#c89ab8", "onair_wet", 7.0, skip=[(SKYLIGHT[0] - 0.8, SKYLIGHT[1] + 0.8, SKYLIGHT[2] - 0.8, SKYLIGHT[3] + 0.8)])
    a, e, c0, c1 = SKYLIGHT
    for q in ((a - 0.8, a, c0 - 0.8, c1 + 0.8), (e, e + 0.8, c0 - 0.8, c1 + 0.8), (a, e, c0 - 0.8, c0), (a, e, c1, c1 + 0.8)):
        bx(b, q[0], q[1], G, G + 0.9, q[2], q[3], IVORY)
        ghost(b, q[0] - 0.02, q[1] + 0.02, G + 0.9, G + 1.04, q[2] - 0.02, q[3] + 0.02, "#ff7ab8", material="neon")
    pool(b, (a + e) / 2.0, (c0 + c1) / 2.0, G, 26.0, 26.0, "p")
    flat(b, "z-", c0 - 0.8, (a + e) / 2.0, G + 0.45, 9.0, 0.7, RASP, sign("NO BOUNCING. (OH, GO ON THEN.)", RASP, IVORY, 12.0), t=0.06)
    # raised beds of mint, a glasshouse, deck chairs in the rain
    for r in ((28.0, 37.0, 38.4, 42.4), (28.0, 34.6, 20.6, 24.4)):
        bx(b, r[0], r[1], G, G + 1.4, r[2], r[3], WALNUT)
        n = int((r[1] - r[0]) // 1.8)
        for k in range(n):
            for z in ((r[2] + r[3]) / 2.0 - 0.9, (r[2] + r[3]) / 2.0 + 0.9):
                u = r[0] + 0.9 + k * 1.8
                bx(b, u - 0.7, u + 0.7, G + 1.4, G + 2.4 + (k % 2) * 0.5, z - 0.7, z + 0.7, (LEAF, "#5ac85a")[k % 2])
    gx0, gx1, gz0, gz1 = 55.4, 64.4, 24.0, 35.0
    for x in (gx0, gx1 - 0.3):
        for z in (gz0, (gz0 + gz1) / 2.0 - 0.15, gz1 - 0.3):
            bx(b, x, x + 0.3, G, G + 9.0, z, z + 0.3, IVORY)
    bx(b, gx0, gx1, G + 9.0, G + 9.4, gz0, gz1, IVORY, alpha=0.3, material="glass")
    bx(b, gx0 + 0.06, gx0 + 0.24, G, G + 9.0, gz0 + 0.3, gz0 + 2.4, "#c8f0e0", material="glass", alpha=0.3)
    bx(b, gx0 + 0.06, gx0 + 0.24, G, G + 9.0, gz1 - 2.5, gz1 - 0.3, "#c8f0e0", material="glass", alpha=0.3)
    bx(b, gx0 + 0.3, gx1 - 0.3, G, G + 9.0, gz0 + 0.06, gz0 + 0.24, "#c8f0e0", material="glass", alpha=0.3)
    bx(b, gx0 + 0.3, gx1 - 0.3, G, G + 9.0, gz1 - 0.24, gz1 - 0.06, "#c8f0e0", material="glass", alpha=0.3)
    for z in (gz0 + 1.6, gz1 - 1.8):
        bx(b, gx0 + 3.4, gx1 - 0.4, G, G + 1.8, z - 1.0, z + 1.0, WALNUT)
        for k in range(4):
            b.add("flower", [gx0 + 4.2 + k * 1.3, G + 3.0, z], [1.2, 1.2, 0.2], (RASP, LEMON, ORANGE, GRAPE)[k], collide=False)
            b.cyl([gx0 + 4.2 + k * 1.3, G + 2.3, z], [0.14, 1.0, 0.14], LEAF, collide=False)
    ghost(b, gx0 + 3.0, gx1 - 1.5, G + 8.7, G + 9.0, 28.9, 30.1, "#ffb8f0", material="neon")
    pool(b, 60.0, 29.5, G, 12.0, 12.0, "p")
    for k, x in enumerate((29.6, 33.4)):
        b.box([x, G + 1.5, 30.0], [2.2, 0.2, 5.0], (CORAL, JADE)[k], r=[0.36, 0.0, 0.0], collide=False)
        bx(b, x - 1.1, x + 1.1, G, G + 0.8, 28.4, 31.4, WALNUT)
    flat(b, "x+", XL + HP, 40.4, G + 14.0, 6.0, 1.6, LEMON, sign("SUN DECK", LEMON, CORAL, 3.7), t=0.12)
    for x, z in ((38.0, 22.4), (54.0, 21.6), (38.0, 37.4), (53.6, 38.2)):
        _lamp_post(b, x, G, z, "#ffd0e8", "p")
    # the great jelly in lights, on a scaffold over the parapet
    for x in (43.6, 50.0, 56.4, 62.8):
        bx(b, x - 0.3, x + 0.3, G, G + 18.0, 42.6, 43.2, IRON, material="metal")
        b.box([x, G + 5.0, 41.2], [0.4, 10.4, 0.4], IRON, r=[0.32, 0.0, 0.0], collide=False, material="metal")
    for y in (G + 8.6, G + 13.0, G + 17.6):
        bx(b, 43.2, 63.2, y, y + 0.4, 42.7, 43.1, IRON, material="metal")
    for look, z in (("z+", 43.2), ("z-", 42.6)):
        flat(b, look, z, 53.2, G + 13.6, 19.0, 9.0, "#1a0a24", "onair_quiver", t=0.2)
    rig(b, "onair_signjelly", 53.2, G + 13.4, 43.7, w=17.0, h=8.6)
    halo(b, "z-", 42.6, 53.2, G + 13.6, 21.6, 16.0, "p", off=0.22)
    # ---- the vents of the kitchen, steaming
    for x, z in ((29.4, 17.8), (47.6, 17.8)):
        b.cyl([x, G + 1.4, z], [2.0, 2.8, 2.0], STEEL, material="metal")
        b.cone([x, G + 3.6, z], [3.2, 1.6, 3.2], STEEL, material="metal", collide=False)
        rig(b, "wd_smoke", x, G + 3.2, z, n=6, rise=9.0, spread=1.4, size=1.6, colour="#e8d8f0", a=0.35)


def _back_roof(b: ArenaArea) -> None:
    coat(b, (-XT + HP, XT - HP, IZ0, ZN - HP), G, "#7a88b0", "onair_wet", 7.4)
    # the water tower, on legs over the way through
    wx, wz = -31.0, -41.6
    for dx in (-3.6, 3.6):
        for dz in (-3.6, 3.6):
            bx(b, wx + dx - 0.4, wx + dx + 0.4, G, G + 10.0, wz + dz - 0.4, wz + dz + 0.4, WALNUT_D)
    bx(b, wx - 5.4, wx + 5.4, G + 10.0, G + 10.6, wz - 5.4, wz + 5.4, WALNUT)
    b.cyl([wx, G + 15.4, wz], [10.4, 9.6, 10.4], "#a8683a")
    for k in range(4):
        b.cyl([wx, G + 11.4 + k * 2.6, wz], [10.7, 0.3, 10.7], IRON, material="metal")
    b.cone([wx, G + 22.2, wz], [11.8, 4.0, 11.8], "#5a3a2a", collide=False)
    flat(b, "z+", wz + 5.2, wx, G + 15.6, 6.0, 3.4, IVORY, sign("WMMH", "#8a4a26", IVORY, 1.8), t=0.2, collide=True)
    # ventilators turning, the dressing rooms' skylights, the pigeon loft, the wash
    for k, (x, z) in enumerate(((-18.0, -46.0), (-3.0, -46.6), (27.0, -46.4), (41.0, -36.0))):
        b.cyl([x, G + 1.6, z], [2.0, 3.2, 2.0], STEEL, material="metal")
        rig(b, "onair_ventilator", x, G + 3.2, z, seed=k)
    for x in (-22.0, 5.0, 38.0):
        bx(b, x - 3.0, x + 3.0, G, G + 1.2, -42.6, -39.6, IRON)
        ghost(b, x - 2.7, x + 2.7, G + 1.2, G + 1.34, -42.3, -39.9, "#ffd890", material="neon")
        pool(b, x, -41.1, G, 13.0, 9.0)
    bx(b, -14.6, -9.6, G + 1.0, G + 6.4, -47.6, -43.6, "#4a8a7a")
    for dx in (-14.2, -10.0):
        for dz in (-47.2, -44.0):
            bx(b, dx - 0.2, dx + 0.2, G, G + 1.0, dz - 0.2, dz + 0.2, WALNUT_D)
    bx(b, -15.2, -9.0, G + 6.4, G + 6.9, -48.2, -43.0, WALNUT_D)
    for k in range(3):
        flat(b, "z+", -43.6, -13.4 + k * 1.4, G + 4.4, 0.9, 1.0, INK, t=0.08)
    rig(b, "onair_pigeons", -12.0, G + 6.9, -45.0, n=5, w=5.0)
    for x in (22.6, 34.6):
        b.cyl([x, G + 3.6, -43.6], [0.4, 7.2, 0.4], WALNUT_D)
    rig(b, "onair_washing", 22.6, G + 6.8, -43.6, span=12.0)
    flat(b, "z-", ZN - HP, -1.0, G + 6.0, 8.0, 2.2, LEMON, sign("NO DANCING! MICROPHONES UNDERFOOT", LEMON, INK, 3.6), t=0.14)
    for x in (-40.0, 7.6, 12.0):
        sconce(b, "z-", ZN - HP, x, G + 7.0, c="#cfe4ff", hue="b")
    for s in (-1.0, 1.0):
        sconce(b, "x+" if s < 0 else "x-", s * (XT - HP), -42.0, G + 7.0, c="#cfe4ff", hue="b")


def _ridge(b: ArenaArea, x0: float, x1: float, z: float, y: float) -> None:
    """A saw-tooth skylight, lit from the studio under it."""
    bx(b, x0, x1, y, y + 1.0, z - 1.8, z + 1.8, IRON)
    bx(b, x0, x1, y + 1.0, y + 3.0, z - 1.8, z - 1.4, IRON)
    bx(b, x0, x1, y + 1.0, y + 2.0, z - 1.4, z + 0.4, "#ffc870", material="neon")
    b.box([(x0 + x1) / 2.0, y + 2.0, z + 0.2], [x1 - x0, 0.16, 3.9], "#ffd890", r=[0.52, 0.0, 0.0], collide=False, material="glass", alpha=0.55)
    pool(b, (x0 + x1) / 2.0, z + 3.0, y, x1 - x0 + 6.0, 10.0, "a")


def _roofs(b: ArenaArea) -> None:
    for r in ((STUDIO_A[0], STUDIO_A[1], ZN + HP, ZS - HP), (STUDIO_B[0], STUDIO_B[1], ZN + HP, ZS - HP)):
        coat(b, r, SR, "#5a6894", "onair_wet", 7.6)
    # ---- the studio roofs: skylights, a duct to duck round, fans in their cowls
    for x0, x1, zs in ((-38.0, -22.0, (-26.0, -14.0, -3.0)), (24.0, 42.0, (-24.0, -12.0, -1.6))):
        for z in zs:
            _ridge(b, x0, x1, z, SR)
    bx(b, -18.0, -14.8, SR + 1.2, SR + 4.0, ZN + 0.6, -5.0, CHROME, material="metal")
    for z in (-28.0, -18.0, -8.0):
        bx(b, -18.2, -14.6, SR, SR + 1.2, z - 0.4, z + 0.4, IRON)
        ghost(b, -18.16, -14.64, SR + 1.1, SR + 4.1, z - 0.2, z + 0.2, STEEL, material="metal")
    for x, z in ((-9.6, -24.0), (17.0, -9.0)):
        b.cyl([x, SR + 1.4, z], [6.0, 2.8, 6.0], IRON, material="metal")
        rig(b, "onair_bigfan", x, SR + 2.9, z, r=2.4)
    # ---- the mast deck: riveted plates under your feet, puddles
    for r in ((-XL + HP, XL - HP, ZS + 0.2, IZ1), (IX0, -XL + HP, ZS + 0.2, ZR - HP), (XL - HP, IX1, ZS + 0.2, ZR - HP), (XB, XC, ZN, ZS + 0.2)):
        coat(b, r, R, "#5e6c96", "onair_plate", 6.6)
    floor_b = (XD, IX1, ZN, ZS + 0.2)
    coat(b, floor_b, R, "#5e6c96", "onair_plate", 6.6, skip=[(XM_STAIR[0] - 0.3, IX1, XM_STAIR[3] - 0.1, -1.9)])
    # ---- the mast: four legs, eleven bays, braced and painted in bands
    mx, mz = 0.0, 22.0
    bays = 11
    for k in range(bays):
        y0, y1 = R + k * 9.0, R + (k + 1) * 9.0
        s0, s1 = 5.0 * (1.0 - k / (bays + 1.6)), 5.0 * (1.0 - (k + 1) / (bays + 1.6))
        c = "#e8402e" if k % 2 == 0 else IVORY
        m = (s0 + s1) / 2.0
        w = 0.7 if k < 3 else 0.5
        lean = math.atan2(s0 - s1, 9.0)
        for sx in (-1.0, 1.0):
            for sz in (-1.0, 1.0):
                if k == 0:                                     # the feet, solid and upright
                    bx(b, mx + sx * s0 - 0.5, mx + sx * s0 + 0.5, y0, y1, mz + sz * s0 - 0.5, mz + sz * s0 + 0.5, c)
                else:
                    b.box([mx + sx * m, (y0 + y1) / 2.0, mz + sz * m], [w, 9.1, w], c, r=[-sz * lean, 0.0, sx * lean], collide=False)
        if k == 0:
            s1 = s0
        for a in (0, 1):
            for sg in (-1.0, 1.0):
                y = y1
                if a:
                    b.box([mx, y, mz + sg * s1], [s1 * 2.0, 0.36, 0.36], c, collide=False)
                else:
                    b.box([mx + sg * s1, y, mz], [0.36, 0.36, s1 * 2.0], c, collide=False)
                if k:
                    span = math.hypot(m * 2.0, 9.0)
                    ang = math.atan2(9.0, m * 2.0)
                    for t in (ang, -ang):
                        if a:
                            b.box([mx, (y0 + y1) / 2.0, mz + sg * m], [span, 0.24, 0.24], c, r=[0.0, 0.0, t], collide=False)
                        else:
                            b.box([mx + sg * m, (y0 + y1) / 2.0, mz], [0.24, 0.24, span], c, r=[t, 0.0, 0.0], collide=False)
    for dx in (-5.0, 5.0):
        for dz in (-5.0, 5.0):
            bx(b, mx + dx - 1.0, mx + dx + 1.0, R, R + 1.0, mz + dz - 1.0, mz + dz + 1.0, IRON)
    top = R + bays * 9.0
    ghost(b, mx - 1.0, mx + 1.0, top, top + 0.4, mz - 1.0, mz + 1.0, IVORY)
    b.cyl([mx, top + 6.0, mz], [0.5, 12.0, 0.5], IVORY, collide=False)
    for y, rad in ((R + 45.0, 3.6), (R + 81.0, 2.4)):
        b.add("torus", [mx, y, mz], [rad * 3.4, 0.7, rad * 3.4], GOLD, collide=False, material="metal")
    rig(b, "onair_beacons", mx, R, mz, tops=[[0.0, top + 12.0], [0.0, R + 45.0], [0.0, R + 81.0]])
    flat(b, "z+", mz + 5.5, mx - 5.0, R + 5.2, 2.6, 1.8, LEMON, sign("DO NOT CLIMB (THIS MEANS YOU)", LEMON, RED_D, 1.4), t=0.1)
    # ---- the letters
    rig(b, "onair_letters", 0.0, R + 3.8, 45.1, text="WMMH", w=11.6, h=14.6, gap=1.2)
    for k in range(4):
        x = -19.2 + k * 12.8
        for dx in (-4.4, 4.4):
            bx(b, x + dx - 0.25, x + dx + 0.25, R, R + 18.0, 44.2, 44.7, IRON, material="metal")
        for y in (R + 5.0, R + 11.4, R + 17.4):
            bx(b, x - 5.4, x + 5.4, y, y + 0.36, 44.3, 44.6, IRON, material="metal")
    # ---- what is up there with it: searchlights, the hoist's house, a horn to hear the show by
    for x, z in ((-22.6, 24.4), (22.6, 24.4), (-60.0, 12.0), (61.0, -27.0)):
        b.cyl([x, R + 0.8, z], [2.8, 1.6, 2.8], IRON, material="metal")
        rig(b, "onair_searchlight", x, R + 2.6, z, seed=int(x + z))
    bx(b, 8.6, 15.4, R, R + 8.0, 10.0, 17.0, STONE)
    bx(b, 8.2, 15.8, R + 8.0, R + 8.8, 9.6, 17.4, STONE_L)
    flat(b, "z+", 17.0, 12.0, R + 4.0, 4.0, 7.6, "#3a5a6a", "onair_liftdoor", t=0.1, material="metal")
    flat(b, "x-", 8.6, 13.5, R + 5.6, 5.0, 1.6, INK, sign("LIFT MOTORS", INK, GOLD, 3.1), t=0.1)
    _radio(b, 0.0, R, 42.6, "z-", "the mast deck")
    for x, z in ((-20.0, 12.0), (20.4, 12.0), (-12.0, 32.0), (12.0, 32.0)):
        _lamp_post(b, x, R, z, REDGLOW, "r", 6.5)
    for x, z in ((3.0, -26.0), (3.0, -12.0), (52.0, -8.0), (52.0, -26.0), (-40.0, 12.0), (42.0, 12.0)):
        _lamp_post(b, x, R, z, "#cfe4ff", "b", 6.5)
    for x in (-19.2, -6.4, 6.4, 19.2):
        pool(b, x, 34.0, R, 16.0, 18.0, "r")


# ================================================================ the Works
BRICKS, MACHINE = "#c87a5a", "#2a8a6a"


def _bulkhead_lamp(b: ArenaArea, x: float, ceil: float, z: float, y: float, c: str = WARM, hue: str = "a", w: float = 3.0) -> None:
    """A caged tube on a ceiling, and the light under it."""
    ghost(b, x - w / 2.0 - 0.2, x + w / 2.0 + 0.2, ceil - 0.3, ceil - 0.04, z - 0.6, z + 0.6, IRON)
    neon(b, x - w / 2.0, x + w / 2.0, ceil - 0.62, ceil - 0.3, z - 0.36, z + 0.36, c)
    pool(b, x, z, y, 13.0, 13.0, hue)


def _pipe(b: ArenaArea, x0: float, x1: float, y: float, z0: float, z1: float, d: float, c: str) -> None:
    """A pipe along whichever way it is longer, with flanges."""
    along_x = abs(x1 - x0) > abs(z1 - z0)
    length = abs(x1 - x0) if along_x else abs(z1 - z0)
    mid = [(x0 + x1) / 2.0, y, (z0 + z1) / 2.0]
    r = [0.0, 0.0, math.pi / 2.0] if along_x else [math.pi / 2.0, 0.0, 0.0]
    b.cyl(mid, [d, length, d], c, r=r, collide=False, material="metal")
    n = max(1, int(length // 9.0))
    for k in range(n):
        u = -length / 2.0 + length * (k + 0.5) / n
        p = [mid[0] + u, y, mid[2]] if along_x else [mid[0], y, mid[2] + u]
        b.cyl(p, [d + 0.36, 0.36, d + 0.36], STEEL, r=r, collide=False, material="metal")


def _works(b: ArenaArea, walls: Walls) -> None:
    hall, mail = (WX0, -8.4, 12.4, IZ1), (-7.6, 33.6, 12.4, IZ1)
    cold = (34.4, IX1, 12.4, IZ1)
    plant = (WX0, 9.6, ZN + HP, 11.6)
    echo, cells = (10.4, 39.6, ZN + HP, 1.0), (10.4, 39.6, 1.8, 11.6)
    store, ash = (40.4, IX1, ZN + HP, 11.6), (WX0, XT - HP, ZK + HP, ZN - HP)
    # ---------------------------------------------------- the lift engine hall
    dress(b, walls, hall, W, WC, BRICKS, "onair_brick", bay=9.0, tile=5.6, dado=MACHINE, dado_h=4.0, line=LEMON, crown="", cove="")
    coat(b, hall, W, "#8a92a8", "onair_plate", 7.8)
    under(b, hall, WC, "#c8b8a0", "onair_acoustic", 7.6)
    for k, z in enumerate((20.8, 27.8, 34.8)):
        x = -28.0
        bx(b, x - 6.4, x + 6.4, W, W + 1.0, z - 2.4, z + 2.4, "#6a6e7c")
        for s in (-1.0, 1.0):
            neon(b, x - 6.2, x + 6.2, W + 0.6, W + 0.8, z + s * 2.42 - 0.05, z + s * 2.42 + 0.05, LEMON)
        for dz in (-1.5, 1.5):                                  # the bearings either side of the great sheave
            bx(b, x - 1.0, x + 1.0, W + 1.0, W + 5.4, z + dz - 0.4, z + dz + 0.4, MACHINE)
        bx(b, x + 2.6, x + 6.0, W + 1.0, W + 4.6, z - 1.6, z + 1.6, MACHINE)
        b.cyl([x + 4.3, W + 5.0, z], [2.6, 0.9, 2.6], GOLD, material="metal")
        bx(b, x - 6.0, x - 4.0, W + 1.0, W + 3.4, z - 1.2, z + 1.2, RED)
        flat(b, "x+", x + 6.0, z, W + 3.0, 2.4, 1.8, "#fff0c8", "onair_gauge", t=0.08, material="neon")
        for dx in (-3.0, 3.0):                                  # the ropes go up through the floor
            b.cyl([x + dx, W + 9.8, z], [0.2, 10.0, 0.2], INK, collide=False)
            ghost(b, x + dx - 0.7, x + dx + 0.7, WC - 0.1, WC - 0.04, z - 0.7, z + 0.7, INK)
        rig(b, "onair_sheave", x, W + 5.0, z, r=3.0, seed=k)
        flat(b, "x-", x - 6.0, z, W + 2.4, 1.8, 1.2, INK, sign("LIFT %d" % (k + 1), INK, GOLD, 1.5), t=0.08)
    stamp(b, [B(0.0, 0.0, 0.0, 12.0, 8.0, 0.8, IVORY), B(0.0, 0.0, 0.3, 12.4, 0.6, 1.4, INK)] +
          [B(-4.8 + k * 2.4, 3.0, 0.42, 1.8, 3.4, 0.06, "#e8e4da", dec="onair_gauge" if k % 2 else "onair_switches", ghost=True) for k in range(5)],
          WX0 + 0.5, 28.0, W, 1)
    rig(b, "wd_npc", -41.6, W, 25.0, TURN["x-"], act="work", style="write", look="worker", top=3.6, seed=60)
    rig(b, "wd_npc", -19.0, W, 24.0, TURN["x-"], act="stand", look="engineer", hold="oilcan", seed=61)
    for x, z in ((-42.8, 15.0), (-42.6, 18.2), (-11.4, 42.4)):
        b.cyl([x, W + 1.8, z], [2.6, 3.6, 2.6], (RED, NAVY_L, ORANGE)[int(abs(z)) % 3], material="metal")
    for x, z in ((-40.0, 18.0), (-28.0, 16.0), (-15.0, 18.0), (-40.0, 31.0), (-15.0, 31.0), (-28.0, 41.4), (-13.0, 41.0)):
        _bulkhead_lamp(b, x, WC, z, W)
    _pipe(b, WX0, -8.4, WC - 1.2, 14.0, 14.0, 0.9, RED)
    _pipe(b, -44.0, -44.0, WC - 1.4, 12.4, IZ1, 0.7, LEMON)
    _radio(b, -10.0, W, 24.6, "x-", "the lift engine hall")
    # ---------------------------------------------------- the mail room and the tube exchange
    dress(b, walls, mail, W, WC, "#e8c88a", "onair_brick", bay=9.0, tile=5.6, dado="#2a5a8a", dado_h=4.0, line=GOLD, crown="", cove="")
    coat(b, mail, W, HONEY, "onair_boards", 7.8)
    under(b, mail, WC, "#e8d8b8", "onair_acoustic", 7.6, skip=[DOWN_HOLE, LOUNGE_R])
    under(b, LOUNGE_R, LOUNGE - 1.2, "#e8d8b8", "onair_acoustic", 7.0)
    rng = random.Random(1938)
    for k in range(34):                                          # the letters that came for the murderer
        a = rng.uniform(0.0, 2.0 * math.pi)
        rad = 5.4 * math.sqrt(rng.random())
        x, z = 28.0 + math.cos(a) * rad, 39.6 + math.sin(a) * rad * 0.8
        top = 0.5 + max(0.0, 5.6 - rad) * 0.62 + rng.uniform(0.0, 0.4)
        s = rng.uniform(1.6, 2.8)
        if x + s / 2.0 < mail[1] - 0.1 and z + s / 2.0 < mail[3] - 0.1:
            bx(b, x - s / 2.0, x + s / 2.0, W, W + top + k * 0.013, z - s * 0.36, z + s * 0.36, rng.choice([PAPER, "#f0dcc0", "#e8e0f0", "#ffe0d8", "#d8e8f0"]))
    rig(b, "onair_letters_fall", 28.0, WC - 0.6, 39.6, floor=W + 3.4)
    b.add("bell", [28.0, WC - 1.1, 39.6], [3.4, 2.2, 3.4], BRASS, collide=False, material="metal")
    flat(b, "x-", mail[1], 30.6, W + 8.0, 6.4, 4.2, IVORY, "onair_fanletter", t=0.1)
    sconce(b, "x-", mail[1], 26.4, W + 7.6)
    sconce(b, "x-", mail[1], 34.8, W + 7.6)
    # pigeonholes along the south wall, a sorting table, sacks
    bx(b, 6.4, 20.4, W, W + 8.4, IZ1 - 1.6, IZ1, WALNUT)
    for k in range(4):
        flat(b, "z-", IZ1 - 1.6, 8.2 + k * 3.5, W + 4.4, 3.3, 7.4, HONEY_D, "onair_pigeonholes", t=0.08)
    stamp(b, fx.table(9.0, 3.0, HONEY, WALNUT), 13.4, 37.4, W, 0)
    rig(b, "wd_npc", 11.0, W, 39.4, math.pi, act="work", style="sew", look="storekeeper", top=3.0, seed=62)
    rig(b, "wd_npc", 15.8, W, 39.4, math.pi, act="work", style="sew", look="lady", top=3.0, seed=63)
    for x, z, c in ((6.0, 41.6, "#c8b088"), (5.6, 38.4, "#b8a078"), (21.8, 42.2, "#c8b088")):
        b.add("rbox", [x, W + 1.4, z], [2.6, 2.8, 2.4], c, decal="onair_mailbag")
    # the exchange: a brass organ of pipes, a clerk who plays it
    ex, ez = 17.0, 15.0
    bx(b, ex - 7.0, ex + 7.0, W, W + 3.4, 12.4, 14.6, WALNUT)
    bx(b, ex - 7.2, ex + 7.2, W + 3.4, W + 3.7, 12.4, 15.2, BRASS, material="metal")
    flat(b, "z+", 12.4, ex, W + 7.0, 13.6, 6.0, GOLD_D, "onair_tubes", t=0.06, off=0.06)
    for k in range(9):
        px = ex - 6.0 + k * 1.5
        b.cyl([px, W + 7.2, 13.7], [0.8, 7.0, 0.8], "#e8d8a8", collide=False, material="glass", alpha=0.45)
        b.cyl([px, W + 12.8, 13.7], [0.84, 4.0, 0.84], BRASS, collide=False, material="metal")
        b.cyl([px, W + 3.9, 13.7], [1.1, 0.4, 1.1], BRASS, collide=False, material="metal")
        rig(b, "onair_capsule", px, W + 3.9, 13.7, top=W + 10.6, seed=k * 3 + 1)
    rig(b, "wd_npc", ex, W, 17.4, math.pi, act="work", style="type", look="storekeeper", top=3.7, seat=1.6, bench=1, seed=64)
    # the belt that carries the parcels off to the sponsor
    bx(b, 8.0, 31.4, W, W + 2.2, 24.4, 27.0, IRON)
    coat(b, (8.1, 31.3, 24.6, 26.8), W + 2.2, INK)
    rig(b, "onair_parcels", 19.7, W + 2.26, 25.7, span=22.4)
    for x, z in ((-5.4, 15.0), (8.0, 20.4), (26.0, 19.0), (13.0, 32.0), (27.0, 32.4), (-5.4, 40.0), (6.0, 33.0)):
        _bulkhead_lamp(b, x, WC if not (LOUNGE_R[0] < x < LOUNGE_R[1] and LOUNGE_R[2] < z < LOUNGE_R[3]) else LOUNGE - 1.2, z, W)
    _radio(b, 32.0, W, 14.6, "x-", "the mail room")
    # ---------------------------------------------------- the cold store
    dress(b, walls, cold, W, WC, "#b8e4f4", "onair_grid", bay=8.0, tile=6.4, dado="#4a9ac8", dado_h=3.0, line=CHROME, crown="", cove="")
    coat(b, cold, W, "#a8d8ec", "onair_grid", 7.8)
    under(b, cold, WC, "#d8f0fa", "onair_acoustic", 7.6)
    for k, (x, z0, z1) in enumerate(((41.6, 27.6, 42.0), (49.4, 15.0, 24.0), (49.4, 30.0, 42.0), (57.4, 18.0, 38.0))):
        bx(b, x - 1.0, x + 1.0, W, W + 0.6, z0, z1, CHROME, material="metal")
        for lev in range(3):
            y = W + 0.6 + lev * 2.6
            bx(b, x - 1.0, x + 1.0, y + 2.3, y + 2.6, z0, z1, CHROME, material="metal")
            n = int((z1 - z0) // 2.0)
            for j in range(n):
                z = z0 + (z1 - z0) * (j + 0.5) / n
                c = FLAVOURS[(j + lev * 2 + k) % 6][1]
                if (j * 5 + lev * 3 + k) % 7:
                    b.add("cask", [x, y + 0.7, z], [1.4, 1.3, 1.4], c, material="glass", alpha=0.8, collide=False)
        for z in (z0 + 0.1, z1 - 0.1):
            bx(b, x - 1.0, x + 1.0, W + 0.6, W + 8.4, z - 0.1, z + 0.1, CHROME, material="metal")
        bx(b, x - 0.12, x + 0.12, W + 0.6, W + 8.3, z0 + 0.2, z1 - 0.2, "#d8f4ff", material="glass", alpha=0.2)
    for x, z in ((37.6, 15.6), (61.6, 41.6), (62.0, 15.4), (37.2, 42.8)):
        stamp(b, [B(0.0, 0.0, 0.0, 3.4, 3.0, 3.0, HONEY_L, dec="onair_crate", wrap=True), B(0.3, 3.0, 0.1, 2.4, 2.2, 2.4, HONEY_L, dec="onair_crate", wrap=True)], x, z, W, int(x) % 4)
    for x, z in ((38.0, 21.0), (45.4, 19.6), (53.4, 19.0), (61.4, 24.0), (45.4, 36.0), (53.4, 34.0), (61.4, 36.0)):
        _bulkhead_lamp(b, x, WC, z, W, "#cfeeff", "b")
    rig(b, "wd_weather", 49.0, W + 10.0, 28.0, weather="dust", density=0.5)
    # ---------------------------------------------------- the boiler plant
    dress(b, walls, plant, W, WC, "#d8886a", "onair_brick", bay=9.0, tile=5.6, dado="#5a3a34", dado_h=4.0, line=LEMON, crown="", cove="")
    coat(b, plant, W, "#7a8098", "onair_plate", 7.8)
    under(b, (WX0, -4.4, ZN + HP, 7.6), 12.4, "#a89888", "onair_acoustic", 7.6)
    under(b, (XB + HP, 9.6, ZN + HP, 11.6), WC, "#a89888", "onair_acoustic", 7.6)
    under(b, (WX0, -4.4, 8.4, 11.6), WC, "#a89888")
    for k, x in enumerate((-39.0, -29.4, -19.8)):
        b.cyl([x, W + 4.2, -26.0], [6.4, 9.6, 6.4], (RED, "#d8783a", RED)[k], r=[math.pi / 2.0, 0.0, 0.0], collide=False, material="metal")
        bx(b, x - 2.7, x + 2.7, W + 0.6, W + 7.2, -30.8, -21.2, INK, alpha=0.0)
        bx(b, x - 3.0, x + 3.0, W, W + 1.2, -31.0, -21.0, "#5a3a34")
        for z in (-29.0, -23.4):
            b.cyl([x, W + 4.2, z], [6.7, 0.5, 6.7], IRON, r=[math.pi / 2.0, 0.0, 0.0], collide=False, material="metal")
        flat(b, "z+", -21.2, x, W + 3.4, 2.6, 2.2, ORANGE, "onair_firedoor", t=0.16, material="neon")
        flat(b, "z+", -21.2, x, W + 6.0, 1.7, 1.7, "#fff0c8", "onair_gauge", t=0.14, material="neon")
        b.cyl([x, W + 10.0, -26.0], [1.2, 5.0, 1.2], IRON, collide=False, material="metal")
        pool(b, x, -17.6, W, 9.0, 8.0, "a")
        rig(b, "wd_smoke", x + 2.4, W + 7.4, -22.0, n=4, rise=3.4, spread=0.8, size=0.9, colour="#ffffff", a=0.3, seed=k)
    rig(b, "wd_npc", -29.4, W, -18.4, math.pi, act="stoke", look="worker", seed=65)
    # the compressor that blows the tubes: three pistons and a flywheel
    bx(b, -8.0, 4.0, W, W + 1.0, -29.6, -24.4, "#5a5e6c")
    for k in range(3):
        b.cyl([-6.0 + k * 2.8, W + 3.0, -27.0], [2.2, 4.0, 2.2], "#3a6ac8", material="metal")
        b.cyl([-6.0 + k * 2.8, W + 5.2, -27.0], [2.5, 0.4, 2.5], GOLD, material="metal")
    rig(b, "onair_compressor", -3.2, W + 5.2, -27.0, n=3, gap=2.8)
    flat(b, "z+", -24.4, -2.0, W + 0.5, 10.0, 0.7, LEMON, sign("AIR FOR THE TUBES - 90 LB", LEMON, INK, 14.0), t=0.08)
    # the big duct: seven wide, eight high, the short way through (mind the fan)
    dx0, dx1, dz0, dz1 = -38.0, -2.0, -8.6, -1.2
    duct = "#c8d2dc"
    for za, zb in ((dz0, dz0 + 0.5), (dz1 - 0.5, dz1)):
        for xa, xb in ((dx0, -23.0), (-17.0, dx1)) if za < -5 else ((dx0, dx1),):
            bx(b, xa, xb, W, W + 8.6, za, zb, duct, material="metal")
    bx(b, -23.0, -17.0, W + 8.0, W + 8.6, dz0, dz0 + 0.5, duct, material="metal")
    bx(b, dx0, dx1, W + 8.6, W + 9.1, dz0, dz1, duct, material="metal")
    x = dx0 + 0.3
    while x < dx1:
        ghost(b, x - 0.25, x + 0.25, W + 0.02, W + 9.3, dz1, dz1 + 0.16, STEEL, material="metal")
        if not -24.0 < x < -16.0:
            ghost(b, x - 0.25, x + 0.25, W + 0.02, W + 9.3, dz0 - 0.16, dz0, STEEL, material="metal")
        neon(b, x - 0.2, x + 0.2, W + 8.44, W + 8.6, dz0 + 0.9, dz1 - 0.9, "#8ae8ff")
        x += 5.9
    for xa in (-33.0, -20.0, -8.0):
        pool(b, xa, (dz0 + dz1) / 2.0, W, 12.0, 8.0, "b")
    coat(b, (dx0, dx1, dz0 + 0.5, dz1 - 0.5), W, "#b8c4d0", "onair_plate", 6.0, t=0.05)
    rig(b, "onair_bigfan", dx1 - 1.0, W + 4.3, (dz0 + dz1) / 2.0, r=2.9, side=1)
    flat(b, "z-", dz0, -29.0, W + 6.4, 7.0, 1.6, INK, sign("SHORT CUT (HOLD ON TO YOUR HAT)", INK, LEMON, 4.4), t=0.18)
    for x, z in ((-39.0, 4.6), (-26.0, 4.6), (-12.0, 4.6), (-12.0, -18.0), (5.0, -14.0), (5.0, 2.0), (-42.0, -14.0), (-28.0, -14.0)):
        _bulkhead_lamp(b, x, 12.4 if x < -4.4 else WC, z, W)
    for y, z, c, dd in ((11.2, -14.6, LEMON, 0.8), (10.2, -13.4, RED, 0.6), (11.4, 6.6, "#3a9ad8", 1.0)):
        _pipe(b, WX0, -4.4, y, z, z, dd, c)
    _radio(b, -43.6, W, 5.0, "x+", "the boiler plant")
    # ---------------------------------------------------- the echo chamber: tiles, a horn, a microphone, nothing else (else, else)
    dress(b, walls, echo, W, 13.2, "#3ac8c8", "onair_grid", bay=8.0, tile=6.4, dado="", line=CHROME, crown="", cove="")
    coat(b, echo, W, "#2ab0b8", "onair_grid", 7.8)
    under(b, echo, 13.2, "#58d8d8", "onair_grid", 7.8)
    ex0, ex1, ez0, ez1 = echo
    for k in range(3):                                          # a stepped apse at the north end, and the great horn in it
        bx(b, ex0, ex1, W, W + 1.0 * (k + 1), ez0, ez0 + 5.4 - k * 1.8, ("#2a9aa0", "#36b4ba", "#48ccd0")[k])
        neon(b, ex0 + 0.3, ex1 - 0.3, W + k + 0.74, W + k + 0.94, ez0 + 5.4 - k * 1.8, ez0 + 5.46 - k * 1.8, "#8affff")
    b.cone([25.0, W + 7.4, ez0 + 3.2], [7.6, 5.6, 7.6], GOLD, r=[-math.pi / 2.0, 0.0, 0.0], collide=False, material="metal")
    b.cyl([25.0, W + 7.4, ez0 + 6.02], [6.4, 0.12, 6.4], INK, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    rig(b, "onair_echo", 25.0, W + 7.4, ez0 + 6.2)
    _mic(b, 25.0, W, -8.0, 4.4)
    _radio(b, 13.0, W, ez0 + 7.4, "x+", "the echo chamber")
    for x in (15.0, 35.0):
        for z in (-20.0, -6.0):
            _bulkhead_lamp(b, x, 13.2, z, W, "#a8ffff", "b", 5.0)
    flat(b, "z-", ez1, 20.0, W + 7.6, 9.0, 2.8, "#0e6a70", "onair_echoes", t=0.08)
    for x, z, h in ((14.4, -14.0, 9.0), (35.6, -14.0, 9.0)):
        column(b, x, z, W, 13.2, 2.4, "#1a8a90", CHROME, "#8affff")
    # ---------------------------------------------------- the accumulators, green in their jars
    dress(b, walls, cells, W, WC, "#4a5a4a", "onair_brick", bay=8.0, tile=6.4, dado="#1a3a2a", dado_h=3.0, line="#5aff9a", crown="", cove="")
    coat(b, cells, W, "#3a4a44", "onair_checker", 7.8)
    under(b, cells, WC, "#6a8a78", "onair_acoustic", 7.6)
    for zc, lo, hi in ((2.7, 11.4, 27.4), (10.7, 13.0, 19.0), (10.7, 28.6, 38.6)):
        n = int((hi - lo) // 2.0)
        bx(b, lo, hi, W, W + 1.2, zc - 0.8, zc + 0.8, INK)
        bx(b, lo, hi, W + 4.2, W + 4.6, zc - 0.8, zc + 0.8, INK)
        for k in range(n):
            x = lo + (hi - lo) * (k + 0.5) / n
            for y in (W + 1.2, W + 4.6):
                bx(b, x - 0.75, x + 0.75, y, y + 2.4, zc - 0.62, zc + 0.62, "#7affb0", material="glass", alpha=0.62)
                ghost(b, x - 0.5, x + 0.5, y + 0.2, y + 1.7, zc - 0.36, zc + 0.36, "#2ae07a", material="neon")
        pool(b, (lo + hi) / 2.0, zc + (2.6 if zc < 6 else -2.6), W, hi - lo + 6.0, 8.0, "g")
    # ---------------------------------------------------- the valve store: spares, taller than you are
    dress(b, walls, store, W, WC, "#7a5ac8", "onair_brick", bay=8.0, tile=6.4, dado="#2a1a5a", dado_h=3.4, line=GOLD, crown="", cove="")
    coat(b, store, W, "#5a4a9a", "onair_checker", 7.8)
    under(b, store, WC, "#9a8ad8", "onair_acoustic", 7.6)
    for k, (x, z) in enumerate(((44.4, -28.0), (44.4, -13.0), (62.0, -27.0), (62.0, -20.0), (62.0, -13.0), (62.0, -6.0), (44.4, -0.4), (62.0, 1.0),
                                (52.6, -16.0), (52.6, -8.6), (52.6, 1.0))):
        b.cyl([x, W + 0.7, z], [3.6, 1.4, 3.6], "#e08a4a", material="metal")
        b.cyl([x, W + 4.6, z], [3.0, 6.4, 3.0], "#d8c0ff", material="glass", alpha=0.34)
        b.sphere([x, W + 7.8, z], [3.0, 2.2, 3.0], "#d8c0ff", material="glass", alpha=0.34, collide=False)
        ghost(b, x - 0.5, x + 0.5, W + 1.4, W + 6.4, z - 0.5, z + 0.5, ("#a060ff", "#ff60c8", "#6090ff")[k % 3], material="neon")
        for j in range(3):
            b.cyl([x, W + 2.4 + j * 1.5, z], [1.7, 0.14, 1.7], CHROME, collide=False, material="metal")
        pool(b, x, z, W, 9.0, 9.0, "v")
    stamp(b, [B(0.0, 0.0, 0.0, 4.4, 3.4, 4.0, HONEY_D, dec="onair_fragile", wrap=True)], 56.8, 8.6, W, 0)
    stamp(b, [B(0.0, 0.0, 0.0, 3.6, 3.0, 3.2, HONEY_D, dec="onair_fragile", wrap=True)], 43.4, 9.0, W, 0)
    for x, z in ((48.6, -24.0), (57.4, -10.0), (48.6, 5.0), (57.4, 4.0)):
        _bulkhead_lamp(b, x, WC, z, W, "#e8d0ff", "v")
    # ---------------------------------------------------- the ash passage, from one tower to the other
    dress(b, walls, ash, W, WC, "#b8745a", "onair_brick", sides=("z-", "z+"), bay=9.0, tile=5.6, dado="#3a4a5a", dado_h=3.0, line=LEMON, crown="")
    coat(b, (-XT - HP, XT + HP, ZK + HP, ZN - HP), W, "#6a7088", "onair_plate", 7.8)
    under(b, ash, WC, "#a89888", "onair_acoustic", 7.6)
    rig(b, "wd_walker", 0.0, W, -34.4, look="worker", carry="lamp", speed=4.0, pause=2.4, seed=3,
        path=[(-43.0, W, -34.6), (44.0, W, -34.6)])
    _pipe(b, WX0, XT - HP, WC - 1.0, -37.8, -37.8, 0.8, "#3a9ad8")
    _pipe(b, WX0, XT - HP, WC - 1.8, -36.6, -36.6, 0.6, LEMON)
    for x in (-39.0, -24.0, -9.0, 6.0, 21.0, 36.0):
        _bulkhead_lamp(b, x, WC, -34.6, W)
    porch = (WX0, -34.4, IZ0, ZK - HP)
    dress(b, walls, porch, W, WC, "#b8745a", "onair_brick", bay=8.0, tile=6.4, dado=RED_D, dado_h=3.0, line=LEMON, crown="")
    coat(b, porch, W, "#6a7088", "onair_plate", 7.8)
    under(b, porch, WC, "#a89888")
    _bulkhead_lamp(b, -39.7, WC, -44.0, W, "#b8ffd0", "g")
    flat(b, "z+", IZ0, -39.7, W + 11.0, 4.4, 1.5, "#0a2a1a", sign("FIRE STAIR", "#0a2a1a", "#5aff9a", 2.9), t=0.12, material="neon")


# ================================================================ the city
def _tower_block(b: ArenaArea, x: float, z: float, w: float, d: float, top: float, c: str, dec: str, rng: random.Random,
                 tiers: int = 1, spire: float = 0.0, crown: str = "") -> None:
    """A skyscraper: one to four set-back tiers, each a box that glows with
    its own windows on a dark core, now and then a lit crown and a spire."""
    base, shown = -230.0, -96.0                 # (nobody sees the windows of the bottom third)
    share = [0.62, 0.22, 0.1, 0.06][:tiers]
    y, ww, dd = base, w, d
    b.box([x, (base + top) / 2.0, z], [w * 0.4, top - base, d * 0.4], "#0c1230", collide=False)
    for k, h in enumerate(share):
        y1 = y + (top - base) * h / sum(share)
        lo = max(y, shown)
        if y < shown:
            bx(b, x - ww / 2.0, x + ww / 2.0, y, min(shown, y1), z - dd / 2.0, z + dd / 2.0, "#0e1434", collide=False)
        if y1 > lo + 1.0:
            rows = max(1, int(round((y1 - lo) / 74.0)))
            for j in range(rows):
                part = bx(b, x - ww / 2.0, x + ww / 2.0, lo + (y1 - lo) * j / rows, lo + (y1 - lo) * (j + 1) / rows, z - dd / 2.0,
                          z + dd / 2.0, c, collide=False, material="neon", decal=dec)
                part["dw"] = 1
        if y1 < 62.0:                           # a roof on what can be looked down on
            bx(b, x - ww / 2.0 - 0.4, x + ww / 2.0 + 0.4, y1, y1 + 1.4, z - dd / 2.0 - 0.4, z + dd / 2.0 + 0.4, "#20285a", collide=False)
        y, ww, dd = y1, ww * 0.72, dd * 0.72
    ww, dd = ww / 0.72, dd / 0.72
    if crown:
        ghost(b, x - ww / 2.0 - 0.5, x + ww / 2.0 + 0.5, y - 5.0, y - 3.6, z - dd / 2.0 - 0.5, z + dd / 2.0 + 0.5, crown, material="neon")
    if spire:
        for k in range(4):
            s = ww * (0.62 - k * 0.14)
            bx(b, x - s / 2.0, x + s / 2.0, y - 0.4, y + spire * 0.13, z - s / 2.0, z + s / 2.0, ("#8a94c8", "#a0aada", "#b8c0e8", "#d0d8f4")[k], collide=False)
            neon(b, x - s / 2.0 - 0.1, x + s / 2.0 + 0.1, y + spire * 0.1, y + spire * 0.12, z - s / 2.0 - 0.1, z + s / 2.0 + 0.1, crown or WARM)
            y += spire * 0.13
        b.cyl([x, y + spire * 0.24, z], [1.2, spire * 0.5, 1.2], "#d0d8f4", collide=False)


def _city(b: ArenaArea) -> None:
    """Manhattan in the rain, forty floors down and all round."""
    rng = random.Random(40)
    # ---- our own shaft under the ledge, stone and lit windows, and the lights that wash it
    bx(b, X0 + 0.8, X1 - 0.8, -230.0, -1.2, Z0 + 0.8, Z1 - 0.8, STONE_D, collide=False)
    for look, at, lo, hi in (("z+", Z1 - 0.8, X0 + 0.8, X1 - 0.8), ("z-", Z0 + 0.8, X0 + 0.8, X1 - 0.8), ("x+", X1 - 0.8, Z0 + 0.8, Z1 - 0.8),
                             ("x-", X0 + 0.8, Z0 + 0.8, Z1 - 0.8)):
        n = 8 if look[0] == "z" else 6
        for k in range(n):
            for j in range(3):
                a, e = lo + (hi - lo) * k / n, lo + (hi - lo) * (k + 1) / n
                flat(b, look, at, (a + e) / 2.0, -1.6 - 22.0 * (j + 0.5), e - a, 22.0, STONE_D, "onair_tower", t=0.1)
    # piers and fins on what stands above it, floodlit from the setbacks
    for look, at, spans, y1 in (("z+", Z1, (-65.0, -54.0, -44.0, -34.0, 28.0, 39.5, 52.5, 65.0), G + 3.2), ("x-", X0, (17.0, 28.5, 39.5, 45.0), G + 3.2),
                                ("x+", X1, (17.0, 30.0, 42.5, 45.0), G + 3.2), ("x-", X0, (-31.0, -18.7, -5.3, 6.4), R + 3.2),
                                ("x+", X1, (-31.0, -17.5, -4.6, 7.2), R + 3.2), ("z+", Z1, (-25.4, -16.7, -7.0, 7.0, 16.7, 25.4), R + 3.6)):
        for u in spans:
            flat(b, look, at, u, (y1 - 6.0) / 2.0, 1.5, y1 + 6.0, STONE_L, "onair_flute", t=0.7)
            flat(b, look, at, u, y1 + 0.9, 1.1, 1.9, GOLD, t=0.5, material="metal")
            wash(b, look, at, u, -4.0, 20.0 if y1 < 40 else 30.0, 9.0, "u", off=0.04)
    for u, y0, w in ((-59.0, G - 3.0, 7.0), (-49.0, G - 3.0, 7.0), (-39.0, G - 3.0, 7.0), (33.0, G - 3.0, 7.0), (46.0, G - 3.0, 7.0), (59.0, G - 3.0, 7.0)):
        flat(b, "z+", Z1, u, y0, w, 3.2, JADE_D, "onair_rays", t=0.16)
    # over the great doors, the station's crest and its name down either side
    flat(b, "z+", Z1, 0.0, R + 1.0, 13.0, 4.6, INK, "onair_rays", t=0.17)
    for s in (-1.0, 1.0):
        for k, ch in enumerate("RADIO"):
            flat(b, "z+", Z1, s * 8.0, GC - 3.6 - k * 3.2, 2.5, 2.9, INK, sign(ch, INK, REDGLOW, 0.86), t=0.9, material="neon")
    # ---- the news in lights, running round the front (the ``onair_zipper`` rig moves it)
    bx(b, -26.6, 26.6, R - 3.4, R - 0.6, Z1 + 0.72, Z1 + 1.1, INK, collide=False)
    for s in (-1.0, 1.0):
        q = sorted((s * 20.4, s * 27.2))
        bx(b, q[0], q[1], R - 4.0, R, Z1 + 0.7, Z1 + 2.0, STONE_L, collide=False)
        flat(b, "z+", Z1 + 2.0, s * 23.8, R - 2.0, 5.6, 3.2, GOLD_D, "onair_rays", t=0.1, material="metal")
    rig(b, "onair_zipper", 0.0, R - 2.0, Z1 + 1.36, half=20.4, h=2.3)
    # ---- the streets
    for i in range(-5, 6):
        for j in range(-5, 6):
            if abs(i) < 1 and abs(j) < 1:
                continue
            part = b.box([i * 110.0, -229.0, j * 110.0], [110.0, 1.0, 110.0], "#0c1230", collide=False, decal="onair_streets")
            part["dw"] = 1
    rig(b, "onair_traffic", 0.0, -227.0, 0.0)
    # ---- the towers: near ones low enough to look over, a wall of them behind, three that everybody knows
    cols = ["#141a44", "#181f4c", "#1c2352", "#12173c", "#1e204c"]
    spots = [(-128.0, 262.0, 58.0, 58.0), (176.0, 236.0, 62.0, 50.0), (262.0, -120.0, 60.0, 60.0)]      # (the three)
    for ring, (rad, n, lo, hi) in enumerate(((128.0, 11, -70.0, 10.0), (205.0, 16, -50.0, 66.0), (300.0, 19, -40.0, 104.0), (396.0, 20, -20.0, 96.0))):
        for k in range(n):
            a = 2.0 * math.pi * (k + 0.5 * (ring % 2) + rng.uniform(-0.22, 0.22)) / n
            x, z = math.cos(a) * rad * 1.12, math.sin(a) * rad
            w, d = rng.uniform(34.0, 56.0), rng.uniform(34.0, 56.0)
            if ring == 0:
                w, d = w * 0.8, d * 0.8
            if any(abs(x - u[0]) < (w + u[2]) / 2.0 + 3.0 and abs(z - u[1]) < (d + u[3]) / 2.0 + 3.0 for u in spots):
                continue
            if abs(x) - w / 2.0 < 86.0 and abs(z) - d / 2.0 < 74.0:
                continue
            if abs(x) < 44.0 and 0.0 < z < 260.0 and ring < 2:
                continue                                      # (the view off the balcony, down the avenue)
            spots.append((x, z, w, d))
            _tower_block(b, x, z, w, d, rng.uniform(lo, hi), cols[(k + ring) % 5], "onair_lights_" + "abc"[(k * 2 + ring) % 3], rng,
                         tiers=1 + (k + ring) % 3, crown=rng.choice(["", "", "", "#ff9c34", "#62b8ff", "#ff5a4a", "#7affc8"]))
    _tower_block(b, -128.0, 262.0, 58.0, 58.0, 110.0, "#1c2454", "onair_lights_c", rng, tiers=4, spire=70.0, crown="#fff0c0")
    _tower_block(b, 176.0, 236.0, 62.0, 50.0, 128.0, "#201c4c", "onair_lights_b", rng, tiers=4, spire=96.0, crown="#ff8a4a")
    _tower_block(b, 262.0, -120.0, 60.0, 60.0, 120.0, "#1a2250", "onair_lights_a", rng, tiers=4, spire=54.0, crown="#8ae0ff")
    # ---- down the avenue, the river and its bridge
    b.box([0.0, -228.2, 470.0], [900.0, 1.0, 150.0], "#1a2a6a", collide=False, material="glass", alpha=0.9)
    for x in (-34.0, 34.0):
        bx(b, x - 5.0, x + 5.0, -228.0, -96.0, 398.0, 410.0, "#3a4488", collide=False)
        for y in (-190.0, -150.0, -112.0):
            neon(b, x - 5.2, x + 5.2, y, y + 1.4, 397.4, 398.0, WARM)
    bx(b, -230.0, 230.0, -186.0, -182.0, 400.0, 408.0, "#3a4488", collide=False)
    rig(b, "onair_bridge", 0.0, -96.0, 404.0, towers=[-34.0, 34.0], deck=-182.0, ends=230.0)
    # ---- what flies over it all
    rig(b, "onair_zeppelin", 0.0, 96.0, 170.0)
    rig(b, "onair_storm", 0.0, 0.0, 0.0)


# ================================================================ the rain
def _rain(b: ArenaArea, walls: Walls) -> None:
    """The night itself: rain everywhere there is no roof, running down the
    panes, splashing on whatever lies open to it."""
    dry = [(X0, X1, Z0, Z1, -300.0, G - 0.4), (X0, X1, -32.4, ZR + HP, G - 1.0, GC + 0.6), (-XL - HP, XL + HP, ZR, Z1, G - 1.0, GC + 0.6),
           (-46.4, -XL, ZR, 34.4, G - 1.0, OR - 0.2), (X0, -XT + HP, Z0, ZN, G - 1.0, NT - 0.2), (XT - HP, X1, Z0, ZN, G - 1.0, NT - 0.2)]
    rig(b, "wd_weather", 0.0, 60.0, 0.0, weather="rain", density=1.3, wind=[0.7, 0.5], inside=[list(r) for r in dry])
    wet = [(IX0, -46.4, ZR + HP, IZ1, G), (-46.4, -XL - HP, 34.4, IZ1, G), (XL + HP, IX1, ZR + HP, SKYLIGHT[2] - 0.8, G),
           (XL + HP, SKYLIGHT[0] - 0.8, SKYLIGHT[2] - 0.8, IZ1, G), (SKYLIGHT[1] + 0.8, IX1, SKYLIGHT[2] - 0.8, IZ1, G),
           (SKYLIGHT[0] - 0.8, SKYLIGHT[1] + 0.8, SKYLIGHT[3] + 0.8, IZ1, G), (-XT + HP, XT - HP, IZ0, ZN - HP, G),
           (STUDIO_A[0], STUDIO_A[1], ZN + HP, ZS - HP, SR), (STUDIO_B[0], STUDIO_B[1], ZN + HP, ZS - HP, SR),
           (-XL + HP, XL - HP, ZS + 0.2, IZ1, R), (IX0, -XL + HP, ZS + 0.2, ZR - HP, R), (XL - HP, IX1, ZS + 0.2, ZR - HP, R),
           (XB, XC, ZN, ZS + 0.2, R), (-46.4, -XL - HP, ZR + HP, 34.4, OR), (-8.2, 8.2, Z1, 53.2, F)]
    rig(b, "onair_splash", 0.0, G, 0.0, inside=[list(r) for r in wet])
    panes, sizes = [], []
    for w in walls.walls:
        if w["t"] < T or w["y1"] < F:
            continue
        for a, c, lo, hi, kind in w["holes"]:
            if kind == "win":
                u, off = (a + c) / 2.0, w["at"] + w["out"] * 0.28
                panes.append((u, hi, off) if w["axis"] == "x" else (off, hi, u))
                yaw = (0.0 if w["out"] > 0 else math.pi) if w["axis"] == "x" else math.pi / 2.0 * w["out"]
                sizes.append([round(c - a, 2), round(hi - lo, 2), round(yaw, 3)])
    rig(b, "onair_panes", 0.0, G, 0.0, pts=panes, sizes=sizes)


# ================================================================ the marks
def _marks(b: ArenaArea) -> None:
    """Where everybody starts, what every place is called, where the clues
    may lie, both ends of every stair, and three views for the dead."""
    for x in (-22.0, -18.0, -14.0, -10.0):
        for z in (25.0, 29.0, 33.0, 37.0):
            b.team_spawn("start", x, F, z, yaw=math.pi / 2.0)

    def spot(name: str, x: float, y: float, z: float, clues: Sequence[Tuple[float, ...]] = (), roam: bool = True) -> None:
        room(b, name, x, y, z, clues=[c[:2] for c in clues if len(c) == 2], roam=roam, snap=True)
        for cx, cz, cy in (c for c in clues if len(c) == 3):            # (one on another level of the same room)
            cx, cz = clear_spot(b, cx, cy, cz)
            b.mark("clue", cx, cy, cz)

    # ---- the fortieth floor
    spot("the lobby", 0.0, F, 12.0, [(-22.0, 21.0), (19.0, 20.0), (4.0, 40.0), (0.0, 11.0)])
    spot("the lounge", 17.5, LOUNGE, 26.6, [(21.0, 35.0)])
    spot("the candy kiosk", 16.6, F, 41.0, [(13.0, 42.0)], roam=False)
    spot("the balcony", 0.0, F, 49.6, [(-6.0, 50.6)])
    spot("the west corridor", -46.0, F, 12.0, [(-60.0, 12.0), (-31.0, 12.0)])
    spot("the east corridor", 46.0, F, 12.0, [(60.0, 12.0), (31.0, 12.0)])
    spot("Studio A", -23.0, F, 4.6, [(-12.0, 4.6), (-23.0, -9.4, PIT), (-38.6, -6.6, PIT)])
    spot("the haunted set", -27.0, STAGE, -27.0, [(-33.4, -20.0), (-12.0, -29.0)])
    spot("Studio B", 28.0, SB, -5.0, [(41.0, -5.0), (20.0, -12.0), (18.0, 4.6, F)])
    spot("the bandshell", 28.0, 17.2, -20.0, [(39.6, -21.0), (16.8, -21.0)])
    spot("the sound lock", 6.4, F, -12.0, [(6.4, -28.0), (6.4, 4.0)])
    spot("the control booth", 3.0, BOOTH, -14.6, [(3.0, -17.6)])
    spot("the producer's gallery", 6.0, G, 3.0, [(1.0, 1.0)], roam=False)
    spot("the Record Archive", -60.0, ARC, 3.6, [(-60.6, -21.0), (-46.0, -28.6), (-54.6, -13.8), (-54.0, 4.6)])
    spot("the archive's iron gallery", -62.0, ARC1, -14.2, [(-62.0, -28.0), (-45.0, -18.0), (-54.0, 4.8)])
    spot("the top of the archive", -45.2, ARC2, -12.0, [(-62.0, -18.6), (-58.0, 4.8), (-45.2, -28.6)])
    spot("the Sound Effects Library", 54.4, F, -8.0, [(54.0, -28.4), (61.0, -8.6, F + 1.4), (55.0, 4.6)])
    spot("the newsroom", -53.0, F, 20.4, [(-61.0, 24.6), (-42.0, 33.6), (-36.0, 20.0)])
    spot("the flash desk", -50.0, F + 1.4, 38.6, [(-62.6, 39.6)], roam=False)
    spot("the telephone booths", -28.4, F, 19.6, [])
    spot("the Sponsor's Kitchen", 36.0, F, 32.0, [(34.0, 22.4), (54.0, 41.6), (54.0, 22.0), (30.0, 37.6)])
    spot("the artists' corridor", 0.0, F, -35.5, [(-26.0, -35.5), (30.0, -35.5)])
    spot("Miss Drake's dressing room", -37.6, F, -42.6, [(-33.6, -46.8)])
    spot("the ventriloquist's room", -25.0, F, -42.4, [(-27.6, -47.0)])
    spot("the green room", 3.0, F, -40.6, [(9.4, -46.4)])
    spot("the wardrobe", 22.0, F, -42.0, [(20.0, -44.4)])
    spot("Mr. Halliday's dressing room", 37.6, F, -42.0, [(42.6, -47.4)])
    spot("the fire stair", -12.4, F, -53.0, [(-9.0, -53.0)])
    spot("the west stair", -49.0, F, -35.4, [(-61.6, -35.4)])
    spot("the east stair", 49.0, F, -35.4, [(61.6, -35.4)])
    # ---- upstairs
    spot("the Mural Gallery", 0.0, G, 12.0, [(-17.0, 12.0), (17.0, 12.0)])
    spot("the jade corridor", -46.0, G, 12.0, [(-60.0, 12.0), (-31.0, 12.0)])
    spot("the east landing", 46.0, G, 12.0, [(60.0, 12.0), (31.0, 12.0)])
    spot("the listeners' gallery", -23.0, G, 5.6, [(-38.6, 5.0), (-7.0, 3.0)])
    spot("the lighting bridge", -32.7, G, -10.0, [(-32.7, -18.0)])
    spot("the organ loft", 20.0, G, 4.0, [(40.0, 2.6), (13.0, 4.0)])
    spot("the President's office", -37.4, G, 29.4, [(-43.4, 24.6), (-34.8, 18.8)])
    spot("the Executive Terrace", -55.0, G, 24.0, [(-63.0, 31.0), (-46.6, 43.6), (-32.0, 38.4), (-49.0, 20.6)])
    spot("the Sponsor's Roof", 34.6, G, 34.4, [(60.0, 20.6), (59.6, 29.4), (36.0, 18.4), (46.0, 40.0)])
    spot("the transmitter room", 56.0, G, -16.0, [(56.0, -28.0), (54.0, 3.6)])
    spot("the back roof", 5.0, G, -36.0, [(-26.0, -36.0), (30.0, -38.0), (12.0, -46.4), (-40.0, -45.0)])
    # ---- on top
    spot("the roof of Studio A", -12.0, SR, -14.0, [(-39.0, -20.0), (-26.0, -20.0)])
    spot("the roof of Studio B", 21.0, SR, -18.0, [(43.0, -18.0), (30.0, -7.0)])
    spot("the mast deck", 0.0, R, 13.0, [(-19.0, 20.0), (19.0, 16.0), (0.0, 32.0), (3.0, -20.0)])
    spot("the lantern roof", -45.0, R, -12.0, [(-62.6, -12.0), (-52.0, 12.0)])
    spot("the east roof", 50.0, R, 4.0, [(50.0, -24.0), (36.0, 12.0)])
    spot("the catwalk behind the letters", 0.0, CAT, 41.0, [(-14.0, 41.0), (14.0, 41.0)])
    # ---- the Works
    spot("the lift engine hall", -36.0, W, 42.0, [(-15.0, 20.0), (-40.0, 31.0), (-20.0, 41.6)])
    spot("the mail room", 14.0, W, 20.6, [(-5.6, 30.0), (27.0, 20.6), (18.0, 30.6)])
    spot("the cold store", 53.4, W, 27.0, [(45.4, 41.0), (61.6, 21.0), (37.6, 29.0)])
    spot("the boiler plant", -18.0, W, 3.0, [(-41.0, 6.0), (5.0, -20.0), (-24.6, -14.6)])
    spot("the air duct", -20.0, W, -4.9, [(-31.0, -4.9)])
    spot("the echo chamber", 25.0, W, -5.0, [(14.0, -20.0), (36.0, -6.0)])
    spot("the battery room", 24.0, W, 6.6, [(36.0, 6.6)])
    spot("the valve store", 57.4, W, -16.0, [(47.4, -20.0), (57.0, 5.0), (47.6, -6.0)])
    spot("the ash passage", 6.0, W, -35.5, [(-26.0, -35.5), (34.0, -35.5)])
    spot("the ash yard", -39.6, W, -44.4, [], roam=False)

    # ---- the stairs, both ends of each
    stair(b, (0.0, F, 37.4), (0.0, G, 13.6))
    stair(b, (0.0, W, 37.6), (0.0, F, 15.4))
    for s in (-1.0, 1.0):
        stair(b, (s * 48.4, W, -41.0), (s * 48.4, F, -46.3))
        stair(b, (s * 48.4, F, -41.0), (s * 48.4, G, -46.3))
    stair(b, (-0.3, F, 5.0), (-0.3, BOOTH, -7.2))
    stair(b, (-0.3, F, -29.4), (-0.3, BOOTH, -17.0))
    stair(b, (6.5, BOOTH, -10.0), (6.5, G, 1.0))
    stair(b, (-38.8, STAGE, -10.4), (-38.8, G, -29.9))
    stair(b, (-56.2, ARC, -0.4), (-56.2, ARC1, -13.2))
    stair(b, (-56.2, ARC1, -15.2), (-56.2, ARC2, -28.0))
    stair(b, (61.8, G, 6.3), (61.8, R, -15.0))
    for x in (-12.0, 18.0):
        stair(b, (x, SR, -0.6), (x, R, 9.6))
    for s in (-1.0, 1.0):
        stair(b, (s * 22.6, R, 27.3), (s * 22.6, CAT, 40.3))
    stair(b, (-38.2, W, -53.0), (-15.0, F, -53.0))
    stair(b, (-10.0, F, -53.0), (13.2, G, -53.0))
    stair(b, (38.0, G, -35.2), (21.2, SR, -35.2))
    # the pit and the lounge lie too far under the fortieth floor for the
    # bots to think they are on it: how to get up out of them, whether what
    # they want is over them or (a hair lower, so that it counts as the
    # right way) under
    for low, high in (((-22.8, PIT, -9.6), (-22.8, 4.6)), ((15.0, LOUNGE, 26.4), (15.0, 20.8))):
        b.mark("stair", *low, to=b.at(high[0], F, high[1]))
        b.mark("stair", *low, to=b.at(high[0], low[1] - 0.05, high[1]))

    b.camera(-23.0, F + 15.0, 43.0, 2.0, F + 7.0, 20.0)
    b.camera(-8.0, G + 6.0, 5.6, -27.0, STAGE + 3.0, -24.0)
    b.camera(-34.0, 92.0, 104.0, 2.0, 40.0, 0.0)
    b.camera(28.0, F + 11.0, 43.0, 50.0, F + 4.0, 26.0)


# ================================================================ the build
def build(b: ArenaArea) -> None:
    walls = _walls()
    walls.build(b)
    _slabs(b)
    _stairs(b)
    _shell(b)
    _corridor(b, walls)
    _lobby(b, walls)
    _studio_a(b, walls)
    _studio_b(b, walls)
    _booth(b, walls)
    _archive(b, walls)
    _effects(b, walls)
    _newsroom(b, walls)
    _kitchen(b, walls)
    _backstage(b, walls)
    _office(b, walls)
    _transmitter(b, walls)
    _terraces(b)
    _back_roof(b)
    _roofs(b)
    _works(b, walls)
    _city(b)
    _rain(b, walls)
    _marks(b)
    b.void = True
    b.kill_y = -140.0
    y = F + 2.0                                                  # (how high each tier of the jelly throws from)
    stand = []
    for half, h in JELLY_TIERS:
        y += h
        stand.append([half, round(y, 2)])
    b.extra.update({"twist": "onair", "accent": "#ffb84a", "round_seconds": 190, "onair_jelly": stand})
