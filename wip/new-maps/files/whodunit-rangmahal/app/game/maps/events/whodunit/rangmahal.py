"""Rang Mahal, the Palace of Colours -- a maharani's garden palace in
Rajasthan on the day of Holi, 1911.

A river of colour runs through it.  It rises under the Music Pavilion at the
top of the garden, slides down a marble water-stair into the Court of
Colours, falls tier by tier to the pool at the bottom, and goes on under the
Durbar Hall to the lake.  The rest of the year it is only water.  On Holi the
dye engine behind the waterfall is let go and it runs in six colours, the
drums call, powder goes up over the courts, and the white marble is never
quite white again until the case is closed.

Layout (north is -z, up the garden; the lake is south, +z)::

    z -134 ======================== the garden wall, the fort on the hills ===
           ROSE GARDEN   |        MUSIC PAVILION (15)        |  OBSERVATORY
           the drying    |   THE UPPER GARDEN (12): the      |  the Stair of
           ground        |   water axis, four gardens        |  the Sun (to 33)
    z  -36 --------------+======= ( the water-stair ) =======+--- stables ----
           W GARDEN (0)  | robing  |  north ring (6)  |  map | ELEPHANT COURT
           the Monsoon   | room    | THE COURT OF     |  room|  (0): the gate,
           Pavilion      | TULSI   | COLOURS 6, 3, 0  | TRI- |  the elephants
           in its pool,  | PORCH   | and the pool, -11| POLIA|
           the swings    | kitchen |  south ring (6)  | trea-|
           the kitchen   | of      |                  | sury |
           yard          | sweets  |                  |      |
    z   36               +=stairs==+mirrors+ DURBAR +portraits+=stairs=+  the
           flower        |         |       |  HALL  |        |         | MOTOR
    z   58 terraces      +========= the terrace (6), two bastions =====+ HOUSE
    z   66 ............... the ghats, down into the water .................
    z   80 THE LAKE: the island pavilion (SW), the barge, the glass road

Upstairs (19): galleries round the court; the bangle room, the rose bath and
the Zenana Terrace (W); the Maharani's chamber, the Lattice Gallery and the
Maharaja's study (S); the banquet room with its silver train, the toy room
and the Falcon Terrace (E).  The roofs (31): kites to the west, pigeons to the
east, the Moon Tower (43) on the south-west corner.

Below (-11), round the pool, the cool rooms: the Blue Room (W), the Rosewater
Vaults (E, a stair up into the stables), the Water Hall (S) and, behind the
waterfall, the Colour Works (N, its gangways climb to the garden).  From the
Water Hall a gallery (-16) runs out under the lake, under glass, to the
Column of Fish and the stair up to the island.

The twist is Holi (app/game/worlds/area_rules/whodunit/rangmahal.py).
"""
from __future__ import annotations

import math
import random
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ..kit import ArenaArea, carve, ground, rect, slab
from ..prop_panic import furniture as fx
from ..prop_panic.catalogue import B, C, K, R, S, place, stamp
from ..prop_panic.rooms import covering, tiled, trim
from .common import Walls, clear_spot, rail, rig, room, stair

HALF = (124.0, 134.0)
SKY = {"top": "#80bdf8", "horizon": "#ffe2c4", "sun": [-0.52, 0.72, 0.46], "clouds": 0.40, "tint": "#fff3de"}
AMBIENT = "#ffd6b4"
GROUND = "#e6c48c"
FOG = 1050.0

# ------------------------------------------------------------------ palette
ROSE = "#ffa094"           # the palace's walls
ROSE_DEEP = "#e8706a"      # its plinths and shadows
ROSE_PALE = "#ffcfc2"      # the upper storey
WHITE = "#fffaf0"          # the lines painted on it, the trims
MARBLE = "#fff6e8"
MARBLE_SHADE = "#dfe4ee"
MARBLE_WARM = "#f6e6cc"
SANDSTONE = "#dca066"
SAND_DARK = "#c2854e"
GOLD = "#f0b832"
BRASS = "#d8a23a"
COPPER = "#c8703a"
IRON = "#3a3a42"
TEAL = "#1f9a96"
TEAL_DARK = "#12605f"
INDIGO = "#2a4fae"
SKYBLUE = "#7cc0ea"
CRIMSON = "#b81f3a"
MAROON = "#6e1626"
LEAF, LEAF_DARK, LEAF_LIGHT = "#3fa24a", "#2b7a3c", "#7ac74a"
WOOD, WOOD_DARK = "#8a5630", "#5a3520"
WATER, WATER_DEEP = "#3fb6c8", "#1f7f9c"
LAMP = "#ffe0a0"
# the six colours of the day, in the rules' order: saffron, gulal pink,
# turmeric, parrot green, peacock blue, jamun purple
SIX = ["#ff7f11", "#ff2d87", "#ffd21c", "#2fc24b", "#1697e6", "#9436e0"]

# ----------------------------------------------------------------- levels
DEEP, COOL, TIERB, TIERA, GF, UP, F1, ROOF, MOON = -16.0, -11.0, 0.0, 3.0, 6.0, 12.0, 19.0, 31.0, 43.0
BED, LAKE_Y = -3.2, -1.3
T, P = 1.0, 0.8            # an outer wall, a partition
H = P / 2.0
SLAB = 0.6
C0, C1 = F1 - SLAB, ROOF - SLAB    # the ceilings' undersides
HALL_TOP = 37.0            # the Durbar's, a storey and a half over the rest

# -------------------------------------------------------------- the plan
PX, PZ0, PZ1 = 64.0, -36.0, 58.0           # the palace: x -64..64
WX = 42.0                                  # the wings: |x| 42..64
OX, OZ = 34.0, 28.0                        # the court's opening in the ring
AX, AZ = 29.0, 23.0                        # tier A's inner edge
BX, BZ = 22.0, 16.0                        # tier B's: the well
POOL = 11.0
FLX = (17.0, 22.0)                         # the well's flights: |x|
FLZ = (-16.0, -1.0)
SZ = 36.0                                  # the south wing's north wall
DX = 20.0                                  # the Durbar Hall: |x| < 20
MX = 44.0                                  # the mirrors, the portraits: |x| 20..44
CH = 4.0                                   # the river's half width
# the stair halls: lanes A and B, where their flights run, the west one's
LANE_A, LANE_B = (-63.0, -57.2), (-57.2, -51.4)
FLIGHT = (42.0, 52.0)
LAND = (36.4, 42.0)
# below
BLUE = (-62.0, -23.2, -33.0, 16.0)
VAULT = (23.2, 62.0, -33.0, 16.0)
WATERH = (-36.0, 36.0, 17.2, 55.0)
WORKS = (-22.0, 22.0, -66.0, -17.2)
BLUE_ST = (-62.0, -56.0, -28.5, -5.0)      # the Blue Room's stair up to the robing room (x0, x1, top z, foot z)
VAULT_ST = (64.0, 80.0, -32.0, -25.0)      # the vaults' stair up into the stables (foot x, top x, z0, z1)
GALLERY = (-6.0, 6.0, 64.0, 117.0)         # under the lake
BRANCH = (-38.0, -6.0, 106.0, 116.0)
SHAFT = (-55.5, -38.0, 102.0, 119.5)       # the stair round the Column of Fish
ISLE = (-63.0, -30.5, 94.0, 127.0)
LAKEZ = 80.0
STABLE = (64.0, 104.0, -36.0, -20.0)

Rect = Tuple[float, float, float, float]
TURN = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}
OUT = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}


# ================================================================ the kit
def bx(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, c: str,
       **kw: Any) -> Dict[str, Any]:
    """A box from its corners."""
    return b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0], [x1 - x0, y1 - y0, z1 - z0], c, **kw)


def along(b: ArenaArea, axis: str, at: float, t: float, a: float, c: float, y0: float, y1: float, col: str,
          **kw: Any) -> Optional[Dict[str, Any]]:
    """A box in a wall that runs along ``axis``, ``t`` thick at ``at``."""
    if c - a < 1e-6 or y1 - y0 < 1e-6:
        return None
    if axis == "x":
        return bx(b, a, c, y0, y1, at - t / 2.0, at + t / 2.0, col, **kw)
    return bx(b, at - t / 2.0, at + t / 2.0, y0, y1, a, c, col, **kw)


def panel(b: ArenaArea, facing: str, at: float, u: float, y: float, w: float, h: float, colour: str,
          decal: str = "", d: float = 0.12, **kw: Any) -> Dict[str, Any]:
    """A flat panel on the wall face at ``at`` looking ``facing``, centred
    ``u`` along it and ``y`` up, standing ``d`` proud of it."""
    ox, oz = OUT[facing]
    kw.setdefault("collide", False)
    p = [at + ox * d / 2.0, y, u] if ox else [u, y, at + oz * d / 2.0]
    return b.box(p, [w, h, d], colour, r=[0.0, TURN[facing], 0.0], decal=decal, **kw)


def cut(b: ArenaArea, facing: str, at: float, u: float, y: float, w: float, h: float, decal: str,
        d: float = 0.06, both: bool = False) -> None:
    """A cut-out: only what its picture paints shows, the rest is air."""
    part = panel(b, facing, at, u, y, w, h, "#ffffff", decal, d, alpha=-1.0)
    if both:
        part["dw"] = 1


def on_floor(b: ArenaArea, x: float, y: float, z: float, w: float, d: float, decal: str, lift: float = 0.07,
             turn: int = 0) -> None:
    """A cut-out lying on a floor: a splash of powder, a patch of sun, a
    strewing of petals (its picture's top toward -z, turned by quarters)."""
    q = turn % 4
    size = [w, d, 0.02]
    b.box([x, y + lift, z], size, "#ffffff", r=[-math.pi / 2.0, q * math.pi / 2.0, 0.0], decal=decal,
          collide=False, alpha=-1.0)


# a cusped arch's half profile: how far in from the pier (of the opening's
# width) and how far down from the crown (of the arch's height) each step of
# the stone behind its painted face comes.  The painter in the script
# (rangmahal_cusp) cuts the curve these stay behind.
CUSPS = ((0.0, 0.10, 0.54), (0.10, 0.22, 0.28), (0.22, 0.36, 0.09))
CUSP_FACE = {"rose": ("rangmahal_cusp_rose", ROSE), "pale": ("rangmahal_cusp_pale", ROSE_PALE),
             "marble": ("rangmahal_cusp_marble", MARBLE), "gold": ("rangmahal_cusp_gold", CRIMSON),
             "blue": ("rangmahal_cusp_blue", INDIGO)}


def cusp(b: ArenaArea, axis: str, at: float, t: float, a: float, c: float, spring: float, crown: float,
         style: str = "rose", faces: Sequence[int] = (1, -1), solid: bool = True) -> None:
    """A cusped arch in the top of an opening from ``a`` to ``c``: stepped
    stone behind, and on each face the curve itself, cut out of paint."""
    decal, stone = CUSP_FACE[style]
    w, h = c - a, crown - spring
    core = max(0.2, t - 0.1)
    steps = CUSPS if w > 4.4 else ((0.0, 0.14, 0.42), (0.14, 0.32, 0.12))
    for u0, u1, deep in steps if solid else ():
        along(b, axis, at, core, a + u0 * w, a + u1 * w, crown - deep * h, crown, stone)
        along(b, axis, at, core, c - u1 * w, c - u0 * w, crown - deep * h, crown, stone)
    for side in faces:
        facing = ("z+" if side > 0 else "z-") if axis == "x" else ("x+" if side > 0 else "x-")
        cut(b, facing, at + side * (t / 2.0 - 0.02), (a + c) / 2.0, (spring + crown) / 2.0, w + 0.02, h, decal, 0.05)


def pillar(b: ArenaArea, x: float, z: float, y0: float, y1: float, w: float = 1.3, shaft: str = MARBLE,
           cap: str = GOLD, round_: bool = True) -> None:
    """A column: a stepped base, a shaft, a lotus capital."""
    b.box([x, y0 + 0.45, z], [w + 0.8, 0.9, w + 0.8], ROSE_DEEP)
    y = y0 + 0.9
    if round_:
        b.cyl([x, (y + y1 - 1.1) / 2.0, z], [w, y1 - 1.1 - y, w], shaft)
    else:
        b.box([x, (y + y1 - 1.1) / 2.0, z], [w * 0.8, y1 - 1.1 - y, w * 0.8], shaft)
    b.box([x, y1 - 0.85, z], [w + 0.3, 0.5, w + 0.3], cap, material="metal")
    b.box([x, y1 - 0.3, z], [w + 0.7, 0.6, w + 0.7], WHITE)


def arcade(b: ArenaArea, axis: str, at: float, lo: float, hi: float, n: int, y0: float, spring: float, crown: float,
           top: float, style: str = "rose", w: float = 1.3, t: float = 1.2, shaft: str = MARBLE, cap: str = GOLD,
           ends: Tuple[bool, bool] = (True, True), skip: Sequence[int] = (), beam: str = "",
           frieze: str = "rangmahal_frieze", rnd: bool = True) -> List[Tuple[float, float]]:
    """A row of ``n`` cusped arches on columns along ``axis`` at ``at``, a
    painted beam over them up to ``top``.  Gives back the bays."""
    stone = CUSP_FACE[style][1]
    p = (hi - lo) / n
    bays = []
    for k in range(n + 1):
        u = lo + k * p
        if (k == 0 and not ends[0]) or (k == n and not ends[1]):
            continue
        x, z = (u, at) if axis == "x" else (at, u)
        pillar(b, x, z, y0, spring, w, shaft, cap, rnd)
        along(b, axis, at, t, u - w / 2.0, u + w / 2.0, spring, crown, stone)
    for k in range(n):
        a = lo + k * p + (w / 2.0 if k or ends[0] else 0.0)
        c = lo + (k + 1) * p - (w / 2.0 if k + 1 < n or ends[1] else 0.0)
        bays.append((a, c))
        if k not in skip:
            cusp(b, axis, at, t, a, c, spring, crown, style)
    x0 = lo - (w / 2.0 if ends[0] else 0.0)
    x1 = hi + (w / 2.0 if ends[1] else 0.0)
    along(b, axis, at, t, x0, x1, crown, top, beam or stone)
    if frieze:
        m = max(1, int(round((x1 - x0) / 9.0)))
        for k in range(m):
            u = x0 + (x1 - x0) * (k + 0.5) / m
            for f in (("z+", "z-") if axis == "x" else ("x+", "x-")):
                panel(b, f, at + (t / 2.0 if f[1] == "+" else -t / 2.0), u, (crown + top) / 2.0, (x1 - x0) / m,
                      min(1.5, top - crown - 0.3), WHITE, frieze, 0.06)
    return bays


def eave(b: ArenaArea, facing: str, at: float, lo: float, hi: float, y: float, deep: float = 2.6, h: float = 1.0,
         colour: str = WHITE, brackets: float = 0.0, under: str = ROSE_DEEP) -> None:
    """A chhajja: the sloping stone eave that keeps the sun off a wall, its
    lip at ``y``, on brackets every ``brackets``."""
    ox, oz = OUT[facing]
    mid, run = (lo + hi) / 2.0, hi - lo
    # the wedge is full height at its back (-z of its own), nothing at its lip
    p = [at + ox * deep / 2.0, y + 0.25 + h / 2.0, mid] if ox else [mid, y + 0.25 + h / 2.0, at + oz * deep / 2.0]
    b.wedge(p, [run, h, deep], colour, r=[0.0, TURN[facing], 0.0], collide=False)
    q = [at + ox * deep / 2.0, y + 0.125, mid] if ox else [mid, y + 0.125, at + oz * deep / 2.0]
    b.box(q, [run, 0.25, deep], colour, r=[0.0, TURN[facing], 0.0])
    if brackets:
        n = max(1, int(round(run / brackets)))
        for k in range(n + 1):
            u = lo + 0.5 + (run - 1.0) * k / n
            d, bh = deep * 0.55, 0.8
            pp = [at + ox * d / 2.0, y - bh / 2.0, u] if ox else [u, y - bh / 2.0, at + oz * d / 2.0]
            b.box(pp, [0.6, bh, d], under, r=[0.0, TURN[facing], 0.0])


def crest(b: ArenaArea, axis: str, at: float, lo: float, hi: float, y: float, h: float = 1.9,
          decal: str = "rangmahal_crest") -> None:
    """The kanguras: a row of leaf-shaped merlons along a parapet's top."""
    n = max(1, int(round((hi - lo) / 7.6)))
    for k in range(n):
        u = lo + (hi - lo) * (k + 0.5) / n
        cut(b, "z+" if axis == "x" else "x+", at - 0.01, u, y + h / 2.0 - 0.04, (hi - lo) / n, h, decal, 0.02, both=True)


def parapet(b: ArenaArea, axis: str, at: float, lo: float, hi: float, y: float, colour: str = ROSE_PALE,
            h: float = 3.0, t: float = 0.8, leaves: bool = True) -> None:
    """A roof's edge: the solid wall (nobody walks off it), its white cap,
    its row of leaves."""
    if hi - lo < 0.05:
        return
    along(b, axis, at, t, lo, hi, y, y + h, colour)
    along(b, axis, at, t + 0.3, lo, hi, y + h, y + h + 0.3, WHITE)
    n = max(1, int(round((hi - lo) / 7.0)))
    for k in range(n if h > 2.0 else 0):
        for f in (("z+", "z-") if axis == "x" else ("x+", "x-")):
            panel(b, f, at + (t / 2.0 if f[1] == "+" else -t / 2.0), lo + (hi - lo) * (k + 0.5) / n, y + h / 2.0, (hi - lo) / n, h - 0.16, colour,
                  "rangmahal_blind", 0.05)
    if leaves:
        crest(b, axis, at, lo, hi, y + h + 0.3)


def balustrade(b: ArenaArea, axis: str, at: float, lo: float, hi: float, y: float, colour: str = MARBLE,
               h: float = 3.0, t: float = 0.6, gaps: Sequence[Tuple[float, float]] = ()) -> None:
    """A marble rail, pierced in stars, posts at its ends and between."""
    cursor = lo
    for g0, g1 in sorted(gaps) + [(hi, hi)]:
        if g0 - cursor > 0.4:
            run = g0 - cursor
            along(b, axis, at, t * 0.6, cursor, g0, y, y + h - 0.35, colour)
            along(b, axis, at, t, cursor, g0, y + h - 0.35, y + h, WHITE)
            n = max(1, int(round(run / 6.0)))
            for k in range(n):
                u = cursor + run * (k + 0.5) / n
                for f in (("z+", "z-") if axis == "x" else ("x+", "x-")):
                    panel(b, f, at + (t * 0.3 if f[1] == "+" else -t * 0.3), u, y + (h - 0.35) / 2.0, run / n - 0.5,
                          h - 0.95, colour, "rangmahal_pierced", 0.05)
        cursor = g1


def lattice(b: ArenaArea, axis: str, at: float, a: float, c: float, y0: float, y1: float, colour: str = MARBLE,
            decal: str = "rangmahal_jali", pane: float = 4.4, mullion: float = 2.3) -> None:
    """A jali: stone lace to look through and not be seen behind.  The
    mullions are solid and too close together for a body; the lace between
    them is only seen, so a look (or a bullet) goes through it."""
    n = max(1, int(math.ceil((c - a) / mullion)))
    for k in range(n + 1):
        u = a + (c - a) * k / n
        u = min(max(u, a + 0.13), c - 0.13)
        along(b, axis, at, 0.34, u - 0.13, u + 0.13, y0, y1, colour)
    along(b, axis, at, 0.44, a, c, y0, y0 + 0.3, colour)
    along(b, axis, at, 0.44, a, c, y1 - 0.3, y1, colour)
    nx, ny = max(1, int(round((c - a) / pane))), max(1, int(round((y1 - y0) / pane)))
    for i in range(nx):
        for j in range(ny):
            cut(b, "z+" if axis == "x" else "x+", at - 0.02, a + (c - a) * (i + 0.5) / nx,
                y0 + (y1 - y0) * (j + 0.5) / ny, (c - a) / nx, (y1 - y0) / ny, decal, 0.04, both=True)


def finial(b: ArenaArea, x: float, y: float, z: float, s: float = 1.0) -> None:
    """The kalash on a dome: a gold pot, a ball, a spike."""
    b.cyl([x, y + 0.25 * s, z], [0.9 * s, 0.5 * s, 0.9 * s], GOLD, material="metal")
    b.sphere([x, y + 0.95 * s, z], [1.0 * s, 1.0 * s, 1.0 * s], GOLD, material="metal", collide=False)
    b.cone([x, y + 2.2 * s, z], [0.44 * s, 1.8 * s, 0.44 * s], GOLD, material="metal", collide=False)


def dome(b: ArenaArea, x: float, y: float, z: float, w: float, colour: str = WHITE, onion: bool = False,
         decal: str = "rangmahal_ribs", solid: bool = False) -> None:
    """A ribbed dome on a drum with its lotus collar and its finial."""
    b.cyl([x, y + w * 0.05, z], [w, w * 0.1, w], ROSE_DEEP)
    b.cyl([x, y + w * 0.13, z], [w * 0.92, w * 0.06, w * 0.92], WHITE)
    if solid:                              # (somebody can walk up to it: a block or two inside it)
        b.box([x, y + w * 0.29, z], [w * 0.7, w * 0.26, w * 0.7], colour, alpha=0.0)
        b.box([x, y + w * 0.5, z], [w * 0.46, w * 0.22, w * 0.46], colour, alpha=0.0)
    if onion:
        part = b.add("teardrop", [x, y + w * 0.12 + w * 0.52, z], [w * 0.98, w * 1.04, w * 0.98], colour, collide=False,
                     decal=decal)
        top = y + w * 1.12
    else:
        part = b.add("hemi", [x, y + w * 0.15 + w * 0.29, z], [w * 0.92, w * 0.58, w * 0.92], colour, collide=False,
                     decal=decal)
        top = y + w * 0.70
    if decal:
        part["dw"] = 1
    finial(b, x, top, z, max(0.7, w / 9.0))


def chhatri(b: ArenaArea, x: float, z: float, y: float, w: float = 7.0, h: float = 6.6, colour: str = WHITE,
            shaft: str = MARBLE, beam: str = ROSE, onion: bool = False, base: float = 0.0, posts: float = 0.6,
            style: str = "") -> None:
    """A domed kiosk on four slim columns, its eave all round.  ``base``
    lifts it on a plinth (a step)."""
    e = w / 2.0 - posts
    if base:
        b.box([x, y + base / 2.0, z], [w, base, w], MARBLE)
        y += base
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            b.box([x + sx * e, y + 0.35, z + sz * e], [posts + 0.5, 0.7, posts + 0.5], ROSE_DEEP)
            b.box([x + sx * e, y + 0.7 + (h - 1.5) / 2.0, z + sz * e], [posts, h - 1.5, posts], shaft)
    r0 = w / 2.0 - posts / 2.0
    for sgn in (-1.0, 1.0):
        bx(b, x - w / 2.0, x + w / 2.0, y + h - 0.8, y + h, z + sgn * r0 - posts / 2.0, z + sgn * r0 + posts / 2.0, beam)
        bx(b, x + sgn * r0 - posts / 2.0, x + sgn * r0 + posts / 2.0, y + h - 0.8, y + h, z - w / 2.0 + posts,
           z + w / 2.0 - posts, beam)
    if style:
        decal = CUSP_FACE[style][0]
        for f in ("z+", "z-", "x+", "x-"):
            sg = 1.0 if f[1] == "+" else -1.0
            cut(b, f, (z if f[0] == "z" else x) + sg * (w / 2.0 - 0.3), x if f[0] == "z" else z, y + h - 1.9,
                w - 2.0 * posts - 0.7, 2.3, decal, 0.06, both=True)
    b.box([x, y + h + 0.2, z], [w + 2.6, 0.4, w + 2.6], WHITE)
    b.box([x, y + h + 0.6, z], [w + 0.6, 0.4, w + 0.6], beam)
    dome(b, x, y + h + 0.8, z, w * 0.94, colour, onion)


def bangla(b: ArenaArea, x: float, z: float, y: float, w: float, d: float, rise: float = 2.4, droop: float = 1.6,
           axis: str = "x", colour: str = WHITE, spikes: int = 3) -> None:
    """A bangla roof: the curved one, its ridge a bow and its corners drawn
    down, in slabs; ``w`` along ``axis``."""
    n = 5
    for k in range(n):
        u = (k + 0.5) / n * 2.0 - 1.0
        lift = rise * (1.0 - u * u) - droop * u * u
        for j, (inset, up, th) in enumerate(((0.0, 0.0, 0.5), (d * 0.18, 0.5, 0.7), (d * 0.34, 1.2, 0.8))):
            half = d / 2.0 - inset
            u0, u1 = -w / 2.0 + w * k / n, -w / 2.0 + w * (k + 1) / n
            y0 = y + lift + up
            if axis == "x":
                bx(b, x + u0, x + u1, y0, y0 + th, z - half, z + half, colour)
            else:
                bx(b, x - half, x + half, y0, y0 + th, z + u0, z + u1, colour)
    for k in range(spikes):
        u = (k - (spikes - 1) / 2.0) / max(1.0, spikes) * 1.2
        top = y + rise * (1.0 - u * u) - droop * u * u + 2.0
        finial(b, x + (u * w / 2.0 if axis == "x" else 0.0), top - 0.05, z + (0.0 if axis == "x" else u * w / 2.0), 0.75)


def jharokha(b: ArenaArea, facing: str, at: float, u: float, y: float, w: float = 7.0, h: float = 7.0,
             deep: float = 2.4, colour: str = ROSE_PALE, screen: str = "rangmahal_jali", roof: str = "bangla") -> None:
    """A balcony window hung on a wall: corbels under it, columns and stone
    lace in front, a curved roof over it.  Scenery: the window behind it is
    the wall's."""
    ox, oz = OUT[facing]

    def q(du: float, y0: float, y1: float, d0: float, d1: float, dw: float, c: str, **kw: Any) -> None:
        a, e = u + du - dw / 2.0, u + du + dw / 2.0
        n0, n1 = sorted((at + (ox + oz) * d0, at + (ox + oz) * d1))
        if ox:
            bx(b, n0, n1, y0, y1, a, e, c, **kw)
        else:
            bx(b, a, e, y0, y1, n0, n1, c, **kw)
    for k in range(4):
        q(0.0, y - 0.7 * (k + 1), y - 0.7 * k, 0.0, deep * (1.0 - 0.24 * k), w * (1.0 - 0.13 * k),
          (WHITE, colour, ROSE_DEEP, colour)[k])
    q(0.0, y, y + 0.4, 0.0, deep + 0.2, w + 0.4, WHITE)
    q(0.0, y + 0.4, y + 2.4, deep - 0.3, deep, w, colour)
    for du in (-w / 2.0 + 0.3, w / 2.0 - 0.3):
        q(du, y + 0.4, y + 2.4, 0.0, deep - 0.3, 0.3, colour)
    for k in range(4):
        q(-w / 2.0 + 0.3 + (w - 0.6) * k / 3.0, y + 2.4, y + h, deep - 0.5, deep, 0.5, WHITE)
    q(0.0, y + h, y + h + 0.6, 0.0, deep, w, colour)
    face = at + (ox + oz) * (deep - 0.2)
    for k in range(3):
        cut(b, facing, face, u - (w - 0.6) / 3.0 + (w - 0.6) * k / 3.0, y + 2.4 + (h - 2.4) / 2.0, (w - 0.6) / 3.0 - 0.4,
            h - 2.4, screen, 0.08, both=True)
        panel(b, facing, at + (ox + oz) * deep, u - (w - 0.6) / 3.0 + (w - 0.6) * k / 3.0, y + 1.4, (w - 0.6) / 3.0 - 0.3,
              1.6, colour, "rangmahal_vase", 0.05)
    cx, cz = (at + ox * deep / 2.0, u) if ox else (u, at + oz * deep / 2.0)
    if roof == "bangla":
        bangla(b, cx + ox * 0.3, cz + oz * 0.3, y + h + 0.6 + 0.8, w + 2.0, deep + 1.6, 1.2, 0.8, "z" if ox else "x")
    else:
        q(0.0, y + h + 0.6, y + h + 1.0, 0.0, deep + 0.9, w + 1.8, WHITE)
        b.add("hemi", [cx, y + h + 1.0 + w * 0.2, cz], [w * 0.8, w * 0.4, deep * 1.2], WHITE, collide=False)
        finial(b, cx, y + h + 1.0 + w * 0.38, cz, 0.7)


def treads(b: ArenaArea, axis: str, near: float, far: float, lo: float, hi: float, y_near: float, y_far: float,
           colour: str = MARBLE, thick: float = 0.0, base: float = 0.0, rise: float = 1.6, nose: str = "",
           **kw: Any) -> None:
    """A flight from ``near`` to ``far`` along ``axis`` (either end the
    higher), ``lo``..``hi`` across, its last tread flush with ``far``'s
    floor.  Solid down to ``base``, or ``thick`` slabs when there is a room
    under it.  ``nose`` paints the edge of every tread."""
    drop = abs(y_far - y_near)
    n = max(1, int(math.ceil(drop / rise - 1e-6)))
    dy, run = (y_far - y_near) / n, (far - near) / n
    for i in range(n):
        a, c = sorted((near + run * i, near + run * (i + 1)))
        top = y_near + dy * (i + 1)
        bottom = top - thick if thick else base
        if top - bottom < 1e-3:
            continue                       # (the last tread down is the floor itself)
        if axis == "x":
            bx(b, a, c, bottom, top, lo, hi, colour, **kw)
        else:
            bx(b, lo, hi, bottom, top, a, c, colour, **kw)
        if nose:
            # the lip of the tread: on the side you come up from
            up = dy > 0
            edge = near + run * i if up else near + run * (i + 1)
            s = (1.0 if run > 0 else -1.0) * (1.0 if up else -1.0)
            e0, e1 = sorted((edge - s * 0.05, edge + s * 0.35))
            if axis == "x":
                bx(b, e0, e1, top - 0.22, top + 0.04, lo + 0.1, hi - 0.1, nose, collide=False)
            else:
                bx(b, lo + 0.1, hi - 0.1, top - 0.22, top + 0.04, e0, e1, nose, collide=False)


def pot(b: ArenaArea, x: float, z: float, y: float, bloom: str = "#ff9a1a", s: float = 1.0) -> None:
    """A brass-banded clay pot of flowers, square leaves, square blooms."""
    b.box([x, y + 0.8 * s, z], [2.0 * s, 1.6 * s, 2.0 * s], "#c8643a")
    b.box([x, y + 1.7 * s, z], [2.4 * s, 0.3 * s, 2.4 * s], BRASS, material="metal")
    b.box([x, y + 2.5 * s, z], [2.2 * s, 1.4 * s, 2.2 * s], LEAF_DARK)
    for dx, dz, h in ((-0.6, -0.5, 0.3), (0.6, 0.4, 0.5), (0.1, -0.7, 0.6), (-0.5, 0.6, 0.45), (0.0, 0.0, 0.8)):
        b.box([x + dx * s, y + (3.2 + h * 0.5) * s, z + dz * s], [0.8 * s, (h + 0.2) * s, 0.8 * s], bloom)


def thali(b: ArenaArea, x: float, z: float, y: float, k: int, h: float = 2.6, w: float = 3.0) -> None:
    """A brass dish on a stand, heaped with powder of colour ``k``."""
    b.cyl([x, y + 0.2, z], [w * 0.7, 0.4, w * 0.7], BRASS, material="metal")
    b.cyl([x, y + h * 0.45, z], [0.6, h * 0.7, 0.6], BRASS, material="metal")
    b.cyl([x, y + h - 0.2, z], [w, 0.5, w], BRASS, material="metal")
    b.cyl([x, y + h + 0.1, z], [w * 1.08, 0.16, w * 1.08], GOLD, material="metal", collide=False)
    b.cone([x, y + h + 0.1 + w * 0.22, z], [w * 0.92, w * 0.46, w * 0.92], SIX[k], collide=False)


def heap(b: ArenaArea, x: float, z: float, y: float, k: int, w: float = 4.6) -> None:
    """A great heap of powder in a marble dish."""
    b.cyl([x, y + 0.35, z], [w + 1.0, 0.7, w + 1.0], MARBLE)
    b.cyl([x, y + 0.75, z], [w + 1.2, 0.14, w + 1.2], GOLD, material="metal", collide=False)
    b.cone([x, y + 0.75 + w * 0.4, z], [w, w * 0.8, w], SIX[k])
    b.cone([x + w * 0.26, y + 0.75 + w * 0.17, z + w * 0.2], [w * 0.55, w * 0.34, w * 0.55], SIX[k], collide=False)


def tree(b: ArenaArea, x: float, z: float, y: float, s: float = 1.0, bloom: str = "", leaf: str = LEAF) -> None:
    """A garden tree in blocks: a trunk, a stepped crown, its blossom."""
    b.box([x, y + 3.2 * s, z], [1.3 * s, 6.4 * s, 1.3 * s], WOOD)
    for (w, h, yy, c) in ((7.0, 2.4, 7.4, leaf), (8.4, 2.6, 9.6, bloom or LEAF_LIGHT), (5.6, 2.2, 11.9, leaf),
                          (3.0, 1.6, 13.6, bloom or LEAF_LIGHT)):
        b.box([x, y + yy * s, z], [w * s, h * s, w * s], c, studs=True)


def cypress(b: ArenaArea, x: float, z: float, y: float, s: float = 1.0) -> None:
    b.box([x, y + 0.8 * s, z], [0.9 * s, 1.6 * s, 0.9 * s], WOOD)
    for w, h, yy in ((2.8, 3.4, 3.2), (2.4, 3.4, 6.4), (1.8, 3.0, 9.5), (1.0, 2.2, 12.0)):
        b.box([x, y + yy * s, z], [w * s, h * s, w * s], LEAF_DARK if yy < 6 or yy > 11 else LEAF)


def palm(b: ArenaArea, x: float, z: float, y: float, s: float = 1.0) -> None:
    """A palm in blocks: a ringed trunk, eight blades in two tiers."""
    for k in range(5):
        b.box([x, y + (1.3 + k * 2.6) * s, z], [(1.4 - k * 0.1) * s, 2.6 * s, (1.4 - k * 0.1) * s],
              WOOD if k % 2 else "#a06a3c")
    top = y + 13.0 * s
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for j, (reach, drop) in enumerate(((2.0, 0.0), (4.2, -0.5), (6.2, -1.1))):
            size = [2.7 * s if dx else 1.3 * s, 0.75 * s, 2.7 * s if dz else 1.3 * s]
            b.box([x + dx * reach * s, top + (0.8 + drop) * s, z + dz * reach * s], size, (LEAF, LEAF_LIGHT, LEAF)[j],
                  )
    b.box([x, top + 0.9 * s, z], [2.0 * s, 1.2 * s, 2.0 * s], LEAF_DARK)


def lamp_niche(b: ArenaArea, facing: str, at: float, u: float, y: float) -> Tuple[float, float, float]:
    """An oil lamp in a little niche on a wall; gives back its wick."""
    panel(b, facing, at, u, y + 0.6, 1.5, 2.2, TEAL_DARK, "", 0.34)
    ox, oz = OUT[facing]
    p = [at + ox * 0.7, y - 0.2, u] if ox else [u, y - 0.2, at + oz * 0.7]
    b.box(p, [0.8, 0.3, 0.8], BRASS, material="metal", collide=False)
    return (p[0], y, p[2])


# =============================================================== the ground
def _terrain(b: ArenaArea) -> None:
    """The plain, the lake, the garden's great terrace, the walls round it
    all."""
    hx, hz, m = HALF[0], HALF[1], b.margin
    ox, oz = hx + m, hz + m
    pal = rect(-PX, PX, PZ0, 80.0)
    north = rect(-PX, PX, -70.0, PZ0)
    lake = rect(-ox, ox, LAKEZ, oz)
    tunnel = rect(PX, 80.0, -33.2, -23.8)
    monsoon = rect(-117.0, -81.0, -12.0, 24.0)
    ground(b, GROUND, soil="#b88a5a", material="", holes=[pal, north, lake, tunnel, monsoon])
    # ---- the lake: its bed (glass where the gallery runs under it) and the
    # water over it, in as far as the ghats' last steps
    glass = [rect(GALLERY[0], GALLERY[1], 84.0, GALLERY[3]), rect(BRANCH[0] + 6.0, BRANCH[1], BRANCH[2], BRANCH[3])]
    for piece in carve(lake, glass + [rect(SHAFT[0] - 1.2, SHAFT[1] + 1.2, SHAFT[2] - 1.2, SHAFT[3] + 1.2)]):
        slab(b, piece, BED, 1.0, "#8a9a86")
    bx(b, -ox, ox, LAKE_Y - 0.1, LAKE_Y, LAKEZ - 5.6, oz, WATER, collide=False, material="glass", alpha=0.62)
    bx(b, -ox - 260.0, ox + 260.0, LAKE_Y - 0.1, LAKE_Y, oz, oz + 330.0, WATER, collide=False, material="glass", alpha=0.62)
    # (deep water past the lamps: a dark floor far down)
    bx(b, -ox - 260.0, ox + 260.0, -9.0, -4.0, oz + 0.05, oz + 330.0, WATER_DEEP, collide=False)
    # ---- the plain and the hills' feet beyond the walls, out of reach
    for sx in (-1.0, 1.0):
        x0, x1 = sorted((sx * ox, sx * (ox + 260.0)))
        bx(b, x0, x1, -2.1, -0.1, -oz - 260.0, oz, "#d8b478", collide=False)
    bx(b, -ox, ox, -2.1, -0.1, -oz - 260.0, -oz, "#d8b478", collide=False)
    # ---- the upper garden: one great terrace, the Colour Works' hall and
    # the stairs cut out of it
    cuts = [rect(WORKS[0] - 1.2, WORKS[1] + 1.2, WORKS[2] - 1.2, PZ0), rect(-52.2, -45.8, -46.0, PZ0),
            rect(45.8, 52.2, -46.0, PZ0), rect(-CH, CH, -90.0, WORKS[2] - 1.2)]
    whole = rect(-ox, ox, -oz, PZ0)
    for piece in carve(whole, cuts):
        slab(b, piece, UP - 0.6, UP - 0.6, ROSE_DEEP)
        slab(b, piece, UP, 0.6, "#5cb04c", studs=True, material="grass")
    # ---- the wall round it: high to the north, the lake left open
    for sx in (-1.0, 1.0):
        x0, x1 = sorted((sx * hx, sx * (ox + 0.4)))
        bx(b, x0, x1, -4.6, 15.0, PZ0 + 18.0, oz + 0.4, ROSE)
        bx(b, x0, x1, -0.4, UP + 13.0, -oz - 0.4, PZ0 + 18.0, ROSE)
    bx(b, -hx, hx, -0.4, UP + 13.0, -oz - 0.4, -hz, ROSE)
    # past the lamps on the lake nobody goes: nothing to see, but solid
    bx(b, -hx, hx, -4.0, 60.0, hz, hz + 1.0, WATER, alpha=0.0)


def _precinct(b: ArenaArea, rng: random.Random) -> None:
    """The precinct wall's inside: painted niches, pilasters, its cap and its
    leaves, the corner turrets."""
    hx, hz = HALF
    for sx, facing in ((-1.0, "x+"), (1.0, "x-")):
        at = sx * hx
        for z0, z1, y0, y1 in ((PZ0 + 18.0, LAKEZ, 0.0, 15.0), (LAKEZ, hz, LAKE_Y, 15.0), (PZ0, PZ0 + 18.0, 0.0, UP + 13.0),
                               (-hz, PZ0, UP, UP + 13.0)):
            n = int((z1 - z0) // 11.0)
            gate = (-6.0, 26.0) if sx > 0 and y0 == 0.0 else None
            for k in range(n):
                z = z0 + (z1 - z0) * (k + 0.5) / n
                if gate and gate[0] < z < gate[1]:
                    continue
                panel(b, facing, at, z, y0 + 6.4, 6.4, 8.6, ROSE, "rangmahal_niche")
                zz = z0 + (z1 - z0) * k / n
                if not gate or not gate[0] - 1.0 < zz < gate[1] + 1.0:
                    panel(b, facing, at, zz + 0.9, (max(y0, 0.0) + y1) / 2.0, 1.6, y1 - max(y0, 0.0), ROSE_PALE, "", 0.4,
                          collide=True)
            along(b, "z", at - sx * 0.35, 0.7, z0, z1, y0 - 0.2 if y0 > 0 else y0, y0 + 1.6, ROSE_DEEP)
            along(b, "z", at + sx * 0.4, 1.8, z0, z1, y1, y1 + 0.7, WHITE)
            crest(b, "z", at + sx * 0.4, z0, z1, y1 + 0.7, 2.6)
    n = 22
    for k in range(n):
        x = -hx + 2 * hx * (k + 0.5) / n
        panel(b, "z+", -hz, x, UP + 6.4, 6.4, 8.6, ROSE, "rangmahal_niche")
        panel(b, "z+", -hz, -hx + 2 * hx * k / n + 0.9, UP + 6.5, 1.6, 13.0, ROSE_PALE, "", 0.4, collide=True)
    along(b, "x", -hz + 0.35, 0.7, -hx, hx, UP - 0.2, UP + 1.6, ROSE_DEEP)
    along(b, "x", -hz - 0.4, 1.8, -hx, hx, UP + 13.0, UP + 13.7, WHITE)
    crest(b, "x", -hz - 0.4, -hx, hx, UP + 13.7, 2.6)
    for sx in (-1.0, 1.0):
        chhatri(b, sx * (hx + 7.0), -hz - 7.0, UP + 13.0, 11.0, 8.0, onion=True)
        chhatri(b, sx * (hx + 7.0), PZ0 + 10.0, UP + 13.0, 11.0, 8.0, onion=True)
        chhatri(b, sx * (hx + 7.0), 74.0, 15.0, 10.0, 7.6, onion=True)


# ================================================================ below
def _lids(x: float, z: float) -> float:
    """The underside of what is over the cool rooms at (x, z)."""
    ax, az = abs(x), abs(z)
    if z < PZ0:
        return UP - 1.5
    if ax < AX and az < AZ:
        return TIERB - 1.2
    if ax < OX and az < OZ:
        return TIERA - 3.2
    return GF - 4.0


def _under_wall(b: ArenaArea, axis: str, at: float, t: float, lo: float, hi: float, floor: float, colour: str,
                holes: Sequence[Tuple[float, float, float, str]] = ()) -> None:
    """A wall of the cool rooms, up to whatever is over it, with cusped
    openings: (start, end, head, arch style)."""
    marks = [-OX, -AX, AX, OX, -OZ, -AZ, AZ, OZ, PZ0]
    cuts = sorted({lo, hi} | {m for m in marks if lo < m < hi} | {v for h in holes for v in h[:2] if lo < v < hi})
    for a, c in zip(cuts, cuts[1:]):
        mid = (a + c) / 2.0
        top = min(_lids(mid, at - t / 2.0) if axis == "x" else _lids(at - t / 2.0, mid),
                  _lids(mid, at + t / 2.0) if axis == "x" else _lids(at + t / 2.0, mid))
        y0 = floor - 1.0
        for h0, h1, head, _style in holes:
            if h0 < mid < h1:
                y0 = head
        along(b, axis, at, t, a, c, y0, top, colour)
    for h0, h1, head, style in holes:
        along(b, axis, at, t, h0, h1, floor - 1.0, floor, MARBLE)
        cusp(b, axis, at, t, h0, h1, head - 2.8, head, style)
        trim(b, axis, at, t, h0, h1, floor, head, WHITE, 0.45, 0.12)


def _below(b: ArenaArea) -> None:
    """The cool rooms round the pool, the gallery under the lake, the stairs
    between them and up."""
    f = COOL
    sky, rose, sand = "#8fc8ea", "#f0b8a8", "#d8a878"
    # ---- floors
    x0, x1, z0, z1 = WORKS
    slab(b, rect(x0, x1, z0, z1), f, 1.0, "#6a5a58")
    slab(b, rect(*WATERH), f, 1.0, "#dfe6ee")
    slab(b, rect(*BLUE), f, 1.0, "#e6ecf4")
    slab(b, rect(*VAULT), f, 1.0, "#e2c6a8")
    # ---- the well's own walls: three arches a side but on the north, where
    # the water comes down over the only one
    head = -1.6
    west = [(2.0, 8.0, head, "marble"), (9.4, 15.4, head, "marble")]
    for sx in (-1.0, 1.0):
        _under_wall(b, "z", sx * (BX + 0.6), 1.2, -BZ - 1.2, BZ + 1.2, f, MARBLE, west)
    _under_wall(b, "x", BZ + 0.6, 1.2, -BX, BX, f, MARBLE,
                [(-16.0, -8.0, head, "marble"), (-4.0, 4.0, head, "marble"), (8.0, 16.0, head, "marble")])
    _under_wall(b, "x", -BZ - 0.6, 1.2, -BX, BX, f, MARBLE, [(-3.4, 3.4, head, "marble")])
    # ---- between the cool rooms, corner to corner
    for sx in (-1.0, 1.0):
        _under_wall(b, "z", sx * (BX + 0.6), 1.2, WORKS[2] - 1.2, -BZ - 1.2, f, sky, [(-31.0, -24.0, f + 9.0, "blue")])
        lo, hi = sorted((sx * (BX + 1.2), sx * (WATERH[1] + 1.2)))
        a, c = sorted((sx * 26.0, sx * 33.0))
        _under_wall(b, "x", BZ + 0.6, 1.2, lo, hi, f, sky, [(a, c, f + 9.0, "blue")])
        # the outside walls: the Blue Room's and the Vaults', the Water Hall's
        far = sx * (BLUE[0] - 0.6) * -1.0
        lo, hi = sorted((sx * (WATERH[1] + 1.2), sx * 63.2))
        _under_wall(b, "x", BZ + 0.6, 1.2, lo, hi, f, sky if sx < 0 else sand)
        lo, hi = sorted((sx * (BX + 1.2), sx * 63.2))
        _under_wall(b, "x", BLUE[2] - 0.6, 1.2, lo, hi, f, sky if sx < 0 else sand)
        door = [] if sx < 0 else [(VAULT_ST[2] + 0.4, VAULT_ST[3] - 0.4, f + 8.6, "rose")]
        _under_wall(b, "z", far, 1.2, BLUE[2], BZ, f, sky if sx < 0 else sand, door)
        _under_wall(b, "z", sx * (WATERH[1] + 0.6), 1.2, BZ + 1.2, 56.2, f, sky)
    _under_wall(b, "x", 55.6, 1.2, WATERH[0], WATERH[1], f, sky, [(-4.5, 4.5, f + 10.0, "blue")])
    _under_wall(b, "x", WORKS[2] - 0.6, 1.2, WORKS[0], WORKS[1], f, "#a8685a")
    # ---- the gallery under the lake: five steps down, then the glass road
    d = DEEP
    treads(b, "z", 56.2, GALLERY[2], -4.5, 4.5, f, d, MARBLE, base=d - 1.0, rise=1.0, nose=TEAL)
    for sx in (-1.0, 1.0):
        lo, hi = sorted((sx * 4.5, sx * 7.2))
        bx(b, lo, hi, d - 1.0, GF - 4.0, 56.2, GALLERY[2], sky)
        lo, hi = sorted((sx * GALLERY[1], sx * (GALLERY[1] + 1.2)))
        for z0, z1 in (((GALLERY[2], GALLERY[3] + 1.2),) if sx > 0 else
                       ((GALLERY[2], BRANCH[2]), (BRANCH[3], GALLERY[3] + 1.2))):
            bx(b, lo, hi, d - 1.0, BED - 1.0, z0, z1, sky)
    bx(b, -7.2, 7.2, BED - 1.0, GF - 4.0, 66.0, 67.0, sky)
    bx(b, -7.2, 7.2, GF - 4.0 - 0.01, GF - 4.0, 56.2, 66.0, sky, collide=False)
    slab(b, rect(GALLERY[0], GALLERY[1], GALLERY[2], GALLERY[3]), d, 1.0, "#e8eef4")
    bx(b, GALLERY[0], GALLERY[1], d - 1.0, BED - 1.0, GALLERY[3], GALLERY[3] + 1.2, sky)
    bx(b, GALLERY[0], GALLERY[1], BED - 1.06, BED - 1.0, 67.0, 84.0, sky, collide=False)
    slab(b, rect(SHAFT[1], BRANCH[1], BRANCH[2], BRANCH[3]), d, 1.0, "#e8eef4")
    for z0, z1 in ((BRANCH[2] - 1.2, BRANCH[2]), (BRANCH[3], BRANCH[3] + 1.2)):
        bx(b, SHAFT[1] + 1.2, GALLERY[0] - 1.2 if z0 < 110 else GALLERY[0] - 1.2, d - 1.0, BED - 1.0, z0, z1, sky)
    # the glass itself, in its stone ribs
    for r in (rect(GALLERY[0], GALLERY[1], 84.0, GALLERY[3]), rect(BRANCH[0] + 6.0, BRANCH[1], BRANCH[2], BRANCH[3])):
        slab(b, r, BED, 0.5, "#9fe0f0", material="glass", alpha=0.3)
    for k in range(7):
        z = 84.0 + 33.0 * k / 6.0
        z = min(max(z, 84.4), GALLERY[3] - 0.4)
        bx(b, GALLERY[0], GALLERY[1], BED - 1.1, BED + 0.1, z - 0.4, z + 0.4, MARBLE)
    for k in range(5):
        x = BRANCH[0] + 6.4 + (BRANCH[1] - BRANCH[0] - 7.4) * k / 4.0
        bx(b, x - 0.4, x + 0.4, BED - 1.1, BED + 0.1, BRANCH[2], BRANCH[3], MARBLE)
    bx(b, SHAFT[1] + 1.2, BRANCH[0] + 6.0, BED - 1.06, BED - 1.0, BRANCH[2], BRANCH[3], sky, collide=False)
    # ---- the shaft: its walls up to the island, the stair going round
    x0, x1, z0, z1 = SHAFT
    slab(b, rect(x0, x1, z0, z1), d, 1.0, "#e8eef4")
    top = 2.0
    bx(b, x0 - 1.2, x0, d - 1.0, top, z0 - 1.2, z1 + 1.2, sky)
    bx(b, x0, x1, d - 1.0, top, z0 - 1.2, z0, sky)
    bx(b, x0, x1, d - 1.0, top, z1, z1 + 1.2, sky)
    for za, zb in ((z0 - 1.2, BRANCH[2]), (BRANCH[3], z1 + 1.2)):
        bx(b, x1, x1 + 1.2, d - 1.0, top, za, zb, sky)
    bx(b, x1, x1 + 1.2, d + 11.0, top, BRANCH[2], BRANCH[3], sky)
    cusp(b, "z", x1 + 0.6, 1.2, BRANCH[2], BRANCH[3], d + 7.6, d + 11.0, "blue")
    w = 5.5
    lo = d
    e = (top - d) / 4.0
    # in at the north-east, round by the north, the west, the south, the east
    corners = [(x1 - w, x1, z0, z0 + w), (x0, x0 + w, z0, z0 + w), (x0, x0 + w, z1 - w, z1), (x1 - w, x1, z1 - w, z1)]
    treads(b, "x", x1 - w, x0 + w, z0, z0 + w, lo, lo + e, MARBLE, base=d, nose=TEAL)
    bx(b, *corners[1][:2], d, lo + e, *corners[1][2:], MARBLE)
    treads(b, "z", z0 + w, z1 - w, x0, x0 + w, lo + e, lo + 2 * e, MARBLE, base=d, nose=TEAL)
    bx(b, *corners[2][:2], lo + 2 * e - 1.0, lo + 2 * e, *corners[2][2:], MARBLE)
    treads(b, "x", x0 + w, x1 - w, z1 - w, z1, lo + 2 * e, lo + 3 * e, MARBLE, thick=1.0, nose=TEAL)
    bx(b, *corners[3][:2], lo + 3 * e - 1.0, lo + 3 * e, *corners[3][2:], MARBLE)
    treads(b, "z", z1 - w, z0 + w, x1 - w, x1, lo + 3 * e, top, MARBLE, thick=1.0, nose=TEAL)
    # the Column of Fish: a tank from the floor to the pavilion's lamp
    cx, cz, r = (x0 + x1) / 2.0, (z0 + z1) / 2.0, 3.0
    bx(b, cx - r, cx + r, d, d + 1.4, cz - r, cz + r, MARBLE)
    bx(b, cx - r + 0.2, cx + r - 0.2, d + 1.4, top + 5.4, cz - r + 0.2, cz + r - 0.2, "#7fdcf0", material="glass", alpha=0.34)
    bx(b, cx - r, cx + r, top + 5.4, top + 6.2, cz - r, cz + r, GOLD, material="metal")
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            bx(b, cx + sx * r - 0.2, cx + sx * r + 0.2, d + 1.4, top + 5.4, cz + sz * r - 0.2, cz + sz * r + 0.2, BRASS,
               material="metal")
    # ---- the Blue Room's stair, up along its west wall to the robing room
    x0, x1, zt, zf = BLUE_ST
    treads(b, "z", zf, zt, x0, x1, f, GF, MARBLE, base=f, nose=INDIGO)
    bx(b, x1, x1 + 0.5, f, GF - 4.0, zt, zf, sky)
    # ---- the vaults' stair, up into the stables
    x0, x1, z0, z1 = VAULT_ST
    treads(b, "x", x0, x1, z0, z1, f, 0.0, SANDSTONE, base=f - 1.0, nose=ROSE_DEEP)
    for za, zb in ((z0 - 1.2, z0), (z1, z1 + 1.2)):
        bx(b, PX - 0.8, 80.0, f - 1.0, 0.0, za, zb, sand)
    slab(b, rect(62.0, PX, z0, z1), f, 1.0, SANDSTONE)
    bx(b, PX - 0.8, PX + 1.6, -1.4, 0.0, z0, z1, sand)


def _well(b: ArenaArea) -> None:
    """The Court of Colours: the tiers, the river down them, the well and
    its pool, the lotus in the middle."""
    # ---- tier A (3) and tier B (0): the river's own channel cut through
    # their north side, a pace deep
    a_n = carve(rect(-OX, OX, -OZ, OZ), [rect(-AX, AX, -AZ, AZ), rect(-CH, CH, -OZ, -AZ)])
    for piece in a_n:
        slab(b, piece, TIERA, 3.2, MARBLE)
    slab(b, rect(-CH, CH, -OZ, -AZ), TIERA - 1.0, 2.2, MARBLE_SHADE)
    for piece in carve(rect(-AX, AX, -AZ, AZ), [rect(-BX, BX, -BZ, BZ), rect(-CH, CH, -AZ, -BZ)]):
        slab(b, piece, TIERB, 1.2, MARBLE)
    slab(b, rect(-CH, CH, -AZ, -BZ), TIERB - 0.8, 0.4, MARBLE_SHADE)
    # ---- the half steps between them, in the middle of every side and at
    # the ends of the long ones
    for y, ex, ez in ((GF - 1.5, OX, OZ), (TIERA - 1.5, AX, AZ)):
        low = y - 1.5
        for sz in (-1.0, 1.0):
            z0, z1 = sorted((sz * ez, sz * (ez - 2.0)))
            spans = ((-13.0, 13.0),) if sz > 0 else ((-16.0, -CH - 1.0), (CH + 1.0, 16.0))
            for xa, xb in spans:
                bx(b, xa, xb, low, y, z0, z1, MARBLE_WARM)
        for sx in (-1.0, 1.0):
            x0, x1 = sorted((sx * ex, sx * (ex - 2.0)))
            bx(b, x0, x1, low, y, -10.0, 10.0, MARBLE_WARM)
    # ---- the well: the pool walk, the pool, the two flights down
    f = COOL
    for piece in carve(rect(-BX, BX, -BZ, BZ), [rect(-POOL, POOL, -POOL, POOL), rect(-CH, CH, -BZ, -POOL)]):
        slab(b, piece, f, 1.0, MARBLE)
    slab(b, rect(-CH, CH, -BZ, -POOL), f - 1.0, 1.2, "#5cc8d8")
    slab(b, rect(-POOL, POOL, -POOL, POOL), f - 1.6, 0.6, "#48b4cc")
    for sx in (-1.0, 1.0):
        lo, hi = sorted((sx * FLX[0], sx * FLX[1]))
        treads(b, "z", FLZ[0], FLZ[1], lo, hi, TIERB, f, MARBLE, base=f, rise=1.4, nose=SIX[1] if sx < 0 else SIX[4])
        # its rail, on the pool's side, a post to every step
        inner = sx * FLX[0]
        n = 8
        for k in range(n):
            z0 = FLZ[0] + (FLZ[1] - FLZ[0]) * k / n
            z1 = FLZ[0] + (FLZ[1] - FLZ[0]) * (k + 1) / n
            top = TIERB + (f - TIERB) * (k + 1) / n
            x0, x1 = sorted((inner, inner + sx * 0.45))
            bx(b, x0, x1, top - 0.05, top + 3.0, z0, z1, MARBLE)
            bx(b, x0 - 0.1, x1 + 0.1, top + 3.0, top + 3.25, z0, z1, GOLD, material="metal")
    # the edge of the well: a low rail, open at the flights and where the
    # river goes over
    for sx in (-1.0, 1.0):
        balustrade(b, "z", sx * (BX + 0.35), -BZ, BZ, TIERB, h=2.6, gaps=[(FLZ[0] - 0.2, FLZ[0] + 0.0)])
        lo, hi = sorted((sx * (CH + 0.3), sx * FLX[0]))
        balustrade(b, "x", -BZ - 0.35, lo, hi, TIERB, h=2.6)
    balustrade(b, "x", BZ + 0.35, -BX, BX, TIERB, h=2.6)
    # ---- the lotus: bowls of marble on a stem up out of the pool
    b.cyl([0.0, f - 0.9, 0.0], [7.0, 1.4, 7.0], MARBLE)
    b.cyl([0.0, f + 2.4, 0.0], [2.2, 5.4, 2.2], ROSE)
    b.add("bowl", [0.0, f + 6.2, 0.0], [9.6, 2.4, 9.6], MARBLE)
    b.cyl([0.0, f + 7.44, 0.0], [8.8, 0.12, 8.8], WATER, collide=False, material="glass", alpha=0.8)
    b.cyl([0.0, f + 9.2, 0.0], [1.6, 4.0, 1.6], ROSE)
    b.add("bowl", [0.0, f + 12.0, 0.0], [6.2, 1.8, 6.2], MARBLE)
    b.cyl([0.0, f + 12.9, 0.0], [5.6, 0.12, 5.6], WATER, collide=False, material="glass", alpha=0.8)
    b.cyl([0.0, f + 14.0, 0.0], [1.0, 2.4, 1.0], ROSE)
    b.add("petalcup", [0.0, f + 16.2, 0.0], [3.0, 2.6, 3.0], GOLD, material="metal")
    # ---- the pool's water and the plunge under the fall
    bx(b, -POOL, POOL, f - 0.62, f - 0.5, -POOL, POOL, WATER, collide=False, material="glass", alpha=0.6)
    bx(b, -CH, CH, f - 0.62, f - 0.5, -BZ, -POOL, WATER, collide=False, material="glass", alpha=0.6)



# ============================================================ the palace
SEE = ("jali", "jali_rose")
ARCHED = ("rose", "pale", "marble", "gold", "blue")


def _d(a: float, c: float, y: float, head: float, style: str = "rose") -> Tuple[float, float, float, float, str]:
    """A cusped doorway from ``a`` to ``c`` standing on the floor ``y``."""
    return (a, c, y, y + head, style)


def _walls() -> Walls:
    """Every wall of the palace above its plinth, its openings by the kind of
    stonework in them (see ``_stonework``)."""
    w = Walls(WHITE, WHITE)
    g, u = GF, F1
    X, Z0, Z1 = PX - T / 2.0, PZ0 + T / 2.0, PZ1 - T / 2.0
    ix = PX - T
    # ---- the front, on the terrace and the lake
    front = [_d(-17.6, -10.4, g, 10.4), _d(-4.4, 4.4, g, 11.8), _d(10.4, 17.6, g, 10.4)]
    up = [(-16.6, -11.4, u + 2.0, u + 9.0, "jali"), (-3.6, 3.6, u + 1.6, u + 9.6, "jali"), (11.4, 16.6, u + 2.0, u + 9.0, "jali")]
    for sx in (-1.0, 1.0):
        def m(a: float, c: float, *rest: Any) -> Tuple[Any, ...]:
            lo, hi = sorted((sx * a, sx * c))
            return (lo, hi) + rest
        front += [m(23.6, 28.4, g + 3.0, g + 10.0, "jali_rose"), m(35.6, 40.4, g + 3.0, g + 10.0, "jali_rose"),
                  m(45.3, 50.9, g, g + 9.2, "rose"), m(55.0, 60.0, g + 3.0, g + 10.0, "jali_rose")]
        up += [m(22.4, 26.0, u + 2.4, u + 9.0, "jali"), m(29.2, 34.8, u + 0.4, u + 8.4, "jali"),
               m(38.0, 41.6, u + 2.4, u + 9.0, "jali"), m(46.0, 50.0, u + 2.4, u + 9.0, "jali"),
               m(55.5, 59.5, u + 2.4, u + 9.0, "jali")]
    w.add("x", Z1, -ix, ix, -0.6, u, ROSE, front, t=T, floor=g, out=1)
    w.add("x", Z1, -ix, ix, u, ROOF, ROSE_PALE, up, t=T, floor=u, out=1)
    w.add("x", Z1, -DX - H, DX + H, ROOF, HALL_TOP, ROSE, [], t=T, floor=u, out=1)
    # ---- the south wing's back, on the ring: the peacock doors, and over
    # them the lace between the Lattice Gallery and the hall
    back = [_d(-16.6, -9.6, g, 9.8, "gold"), _d(-4.0, 4.0, g, 11.0, "gold"), _d(9.6, 16.6, g, 9.8, "gold")]
    top = [(-18.0, -10.0, u + 2.0, u + 9.4, "jali"), (-7.0, 7.0, u + 2.0, u + 9.4, "jali"), (10.0, 18.0, u + 2.0, u + 9.4, "jali")]
    for sx in (-1.0, 1.0):
        for a, c, y, hd, k in ((29.0, 35.0, g, 9.2, "rose"), (45.3, 50.9, g, 9.2, "rose")):
            lo, hi = sorted((sx * a, sx * c))
            back.append(_d(lo, hi, y, hd, k))
        for a, c in ((35.0, 40.6), (45.3, 50.9)):
            lo, hi = sorted((sx * a, sx * c))
            top.append(_d(lo, hi, u, 9.0, "pale"))
    w.add("x", SZ, -ix, ix, g, C0, ROSE, back, t=P, floor=g)
    w.add("x", SZ, -ix, ix, u, C1, ROSE_PALE, top, t=P, floor=u)
    w.add("x", SZ, -DX - H, DX + H, ROOF, HALL_TOP, ROSE, [], t=P, floor=u, out=-1)
    for sx in (-1.0, 1.0):
        # the south wing's cross walls
        w.add("z", sx * MX, SZ + H, Z1 - T / 2.0, g, C0, ROSE, [_d(44.6, 50.6, g, 9.2)], t=P, floor=g)
        w.add("z", sx * MX, SZ + H, Z1 - T / 2.0, u, C1, ROSE_PALE, [_d(44.6, 50.6, u, 9.0, "pale")], t=P, floor=u)
        w.add("z", sx * DX, SZ + H, Z1 - T / 2.0, g, HALL_TOP, ROSE,
              [_d(37.0, 42.8, g, 9.8, "gold") if sx < 0 else _d(43.6, 50.4, g, 9.8, "gold"),
               (42.0, 52.0, u + 2.0, u + 9.0, "jali")], t=P, floor=g)
        # the outsides, west and east
        if sx < 0:
            low = [_d(24.0, 29.6, g, 9.0), (12.0, 16.0, g + 3.0, g + 10.0, "jali_rose"), (44.0, 49.0, g + 6.0, g + 11.6, "jali_rose"),
                   (-14.6, -10.8, g + 3.4, g + 10.0, "jali_rose"), (-33.6, -30.2, g + 3.4, g + 10.0, "jali_rose")]
            high = [(14.8, 18.4, u + 2.4, u + 9.0, "jali"), (21.0, 27.0, u + 0.4, u + 8.4, "jali"), (29.6, 33.2, u + 2.4, u + 9.0, "jali"),
                    (-10.6, -6.6, u + 2.4, u + 9.0, "jali"), (-3.0, 3.0, u + 0.4, u + 8.4, "jali"), (6.6, 10.0, u + 2.4, u + 9.0, "jali"),
                    (44.0, 49.0, u + 3.0, u + 9.0, "jali")]
        else:
            low = [(12.0, 16.0, g + 4.0, g + 10.0, "jali_rose"), (20.0, 24.0, g + 4.0, g + 10.0, "jali_rose"),
                   (28.0, 32.0, g + 4.0, g + 10.0, "jali_rose"), (44.0, 49.0, g + 6.0, g + 11.6, "jali_rose"),
                   (-14.6, -10.8, g + 3.4, g + 10.0, "jali_rose"), (-24.0, -20.0, g + 3.4, g + 10.0, "jali_rose"),
                   (-33.0, -29.0, g + 3.4, g + 10.0, "jali_rose")]
            high = [(8.0, 11.6, u + 2.4, u + 9.0, "jali"), (17.0, 23.0, u + 0.4, u + 8.4, "jali"), (28.4, 32.0, u + 2.4, u + 9.0, "jali"),
                    (-11.0, -7.0, u + 2.4, u + 9.0, "jali"), (-3.0, 1.0, u + 2.4, u + 9.0, "jali"), (44.0, 49.0, u + 3.0, u + 9.0, "jali")]
        low += [_d(-7.2, -3.0, g, 9.4), _d(-2.1, 2.1, g, 9.4), _d(3.0, 7.2, g, 9.4)]
        w.add("z", sx * X, PZ0, PZ1, -0.6, u, ROSE, low, t=T, floor=g, out=int(sx))
        w.add("z", sx * X, -14.0, PZ1, u, ROOF, ROSE_PALE, high, t=T, floor=u, out=int(sx))
        # the wings' insides, on the ring and its galleries
        w.add("z", sx * WX, PZ0 + T, SZ - H, g, C0, ROSE,
              [_d(18.0, 24.0, g, 9.2), _d(-7.2, -3.0, g, 9.4), _d(-2.1, 2.1, g, 9.4), _d(3.0, 7.2, g, 9.4), _d(-22.0, -16.0, g, 9.2)],
              t=P, floor=g)
        doors = [_d(20.0, 25.6, u, 9.0, "pale"), _d(-4.0, 1.6, u, 9.0, "pale")] if sx < 0 else \
            [_d(14.0, 19.6, u, 9.0, "pale"), _d(-8.0, -2.4, u, 9.0, "pale")]
        w.add("z", sx * WX, -13.2, SZ - H, u, C1, ROSE_PALE, doors, t=P, floor=u)
        # the wings' north ends (a gardener's stair cut into the terrace) and
        # their cross walls
        lo, hi = sorted((sx * (WX - H), sx * (PX - T)))
        a, c = sorted((sx * 46.2, sx * 51.8))
        w.add("x", Z0, lo, hi, -0.6, u, ROSE, [_d(a, c, g, 9.0)], t=T, floor=g, out=-1)
        lo, hi = sorted((sx * (WX + H), sx * (PX - T)))
        a, c = sorted((sx * 49.0, sx * 55.0))
        w.add("x", 8.0, lo, hi, g, C0, ROSE, [_d(a, c, g, 9.0)], t=P, floor=g)
        a, c = sorted((sx * 46.0, sx * 52.0))
        w.add("x", -8.0, lo, hi, g, C0, ROSE, [_d(a, c, g, 9.0)], t=P, floor=g)
        a, c = sorted((sx * 50.0, sx * 55.8))
        w.add("x", 12.0 if sx < 0 else 4.0, lo, hi, u, C1, ROSE_PALE, [_d(a, c, u, 9.0, "pale")], t=P, floor=u)
        lo2, hi2 = sorted((sx * (WX - H), sx * (PX - T)))
        w.add("x", -13.6, lo2, hi2, u, C1, ROSE_PALE, [_d(a, c, u, 9.0, "pale")], t=P, floor=u, out=-1)
    return w


def _stonework(b: ArenaArea, w: Walls) -> None:
    """What the openings are filled with: cusped heads and white frames in the
    doorways, stone lace and sills in the windows."""
    for wall in w.walls:
        axis, at, t = wall["axis"], wall["at"], wall["t"]
        for a, c, bottom, top, kind in wall["holes"]:
            if kind in ARCHED:
                h = min(4.2, (c - a) * 0.52)
                cusp(b, axis, at, t, a, c, top - h, top, kind)
                trim(b, axis, at, t, a, c, bottom, top, GOLD if kind == "gold" else WHITE, 0.45, 0.14)
            elif kind in SEE:
                h = min(2.6, (c - a) * 0.5)
                cusp(b, axis, at, t, a, c, top - h, top, "rose" if kind == "jali_rose" else "pale", solid=False)
                trim(b, axis, at, t, a, c, bottom, top, WHITE, 0.4, 0.14)
                along(b, axis, at, t + 0.7, a - 0.6, c + 0.6, bottom - 0.34, bottom + 0.06, WHITE)
                lattice(b, axis, at, a, c, bottom, top, MARBLE if kind == "jali" else ROSE_PALE, "rangmahal_" + kind,
                        pane=max(2.2, (c - a) / max(1, round((c - a) / 3.4))))


def _slabs(b: ArenaArea) -> None:
    """The floors: the plinth's top, the upper floor, the roofs."""
    ix = PX - T
    court = rect(-OX, OX, -OZ - 0.0, OZ)
    river = rect(-CH, CH, PZ0, -OZ)
    stair_hole = rect(BLUE_ST[0], BLUE_ST[1], BLUE_ST[2], -15.0)
    # ---- the ground floor, four thick over the cool rooms
    whole = [rect(-ix, ix, PZ0 + T, PZ1 - T), rect(-WX + H, WX - H, PZ0, PZ0 + T)]
    for r in whole:
        for piece in carve(r, [court, river, stair_hole]):
            slab(b, piece, GF, 4.0, MARBLE_WARM)
    slab(b, river, GF - 1.0, 3.0, MARBLE_SHADE)
    # ---- the terrace on the lake, and its two bastions
    slab(b, rect(-PX, PX, PZ1, 66.0), GF, 4.0, SANDSTONE)
    for x0, x1 in ((-PX, -7.2), (7.2, PX)):
        bx(b, x0, x1, -4.2, GF - 4.0, 65.0, 66.0, SAND_DARK)
        bx(b, x0, x1, -4.2, -0.6, PZ1 - 1.0, PZ1, SAND_DARK)
    # ---- upstairs
    halls = [rect(-DX - H, DX + H, SZ + H, PZ1 - T)]
    wells = [rect(-ix, LANE_B[1], SZ + H, FLIGHT[1]), rect(-LANE_B[1], ix, SZ + H, FLIGHT[1])]
    for r in (rect(-ix, -OX, PZ0 + T, PZ1 - T), rect(OX, ix, PZ0 + T, PZ1 - T), rect(-OX, OX, OZ, PZ1 - T)):
        for piece in carve(r, halls + wells):
            slab(b, piece, F1, SLAB, MARBLE_WARM)
    for sx in (-1.0, 1.0):
        lo, hi = sorted((sx * OX, sx * (WX - H)))
        slab(b, rect(lo, hi, PZ0, PZ0 + T), F1, SLAB, MARBLE_WARM)
    # ---- the roofs: over everything but the hall, and the wings' north ends
    top = [rect(-DX - H, DX + H, SZ - H, PZ1)]
    wells = [rect(-ix, LANE_B[1], SZ + H, FLIGHT[1]), rect(-LANE_B[1], ix, SZ + H, FLIGHT[1])]
    for r in (rect(-ix, -OX, -14.0, PZ1 - T), rect(OX, ix, -14.0, PZ1 - T), rect(-OX, OX, OZ, PZ1 - T)):
        for piece in carve(r, top + wells):
            slab(b, piece, ROOF, SLAB, "#e8b48c", studs=True)
    slab(b, rect(-DX - H, DX + H, SZ - H, PZ1), HALL_TOP + 0.6, 0.6, "#e8b48c", studs=True)


def _ring(b: ArenaArea) -> None:
    """The arcades round the court, two storeys of them: open galleries west
    and east, the Lattice Gallery's stone lace to the south."""
    for sx in (-1.0, 1.0):
        at = sx * (OX + 0.7)
        arcade(b, "z", at, -35.3, OZ + 0.7, 8, GF, 12.6, 16.3, C0, "rose")
        bays = arcade(b, "z", at, -35.3, OZ + 0.7, 8, F1, 25.2, 28.4, C1, "pale", w=1.0, shaft=(TEAL, "#2f8f4a")[sx > 0], frieze="")
        for a, c in bays:
            balustrade(b, "z", at, a, c, F1)
        f = "x+" if sx < 0 else "x-"
        eave(b, f, at + (0.6 if sx < 0 else -0.6), -35.9, OZ + 0.1, 17.7, 2.6, 1.0, brackets=8.0)
        eave(b, f, at + (0.6 if sx < 0 else -0.6), -35.9, OZ + 0.1, 29.6, 2.8, 1.2, brackets=8.0)
        # awnings over the galleries' arches, a colour to each
        for k, (a, c) in enumerate(bays):
            x = at + (0.6 if sx < 0 else -0.6) + (1.5 if sx < 0 else -1.5)
            b.box([x, 26.9, (a + c) / 2.0], [0.14, 3.8, c - a - 0.5], SIX[(k + (0 if sx < 0 else 3)) % 6],
                  r=[0.0, 0.0, (-0.95 if sx < 0 else 0.95)], collide=False)
    at = OZ + 0.7
    arcade(b, "x", at, -OX - 0.05, OX + 0.05, 8, GF, 12.6, 16.3, C0, "rose", ends=(False, False))
    bays = arcade(b, "x", at, -OX - 0.05, OX + 0.05, 8, F1, 25.2, 28.4, C1, "pale", w=1.0, shaft="#2f7fc0", ends=(False, False), frieze="")
    for a, c in bays:
        along(b, "x", at, 0.7, a, c, F1, F1 + 2.0, ROSE_PALE)
        panel(b, "z-", at - 0.35, (a + c) / 2.0, F1 + 1.05, c - a - 0.8, 1.6, ROSE_PALE, "rangmahal_pierced", 0.06)
        lattice(b, "x", at, a, c, F1 + 2.0, 25.2, MARBLE, "rangmahal_jali", pane=3.8)
    eave(b, "z-", at - 0.6, -OX + 2.5, OX - 2.5, 17.7, 2.6, 1.0, brackets=8.5)
    eave(b, "z-", at - 0.6, -OX + 2.7, OX - 2.7, 29.6, 2.8, 1.2, brackets=8.5)


def _landings(b: ArenaArea) -> None:
    """The stair halls: up in two lanes with a landing at the north wall, floor
    over floor; the west one goes on up the Moon Tower."""
    for sx in (-1.0, 1.0):
        def lane(l: Tuple[float, float]) -> Tuple[float, float]:
            return tuple(sorted((sx * -l[0], sx * -l[1])))     # type: ignore[return-value]
        a0, a1 = lane(LANE_A)
        b0, b1 = lane(LANE_B)
        storeys = [(GF, F1), (F1, ROOF)] + ([(ROOF, MOON)] if sx < 0 else [])
        for y0, y1 in storeys:
            mid = (y0 + y1) / 2.0
            thick = 0.0 if y0 == GF else 1.1
            nose = SIX[int(y0) % 6]
            treads(b, "z", FLIGHT[1], FLIGHT[0], a0, a1, y0, mid, MARBLE, thick=thick, base=GF, rise=1.4, nose=nose)
            lo, hi = min(a0, b0), max(a1, b1)
            bx(b, lo, hi, mid - (1.1 if thick else mid - GF), mid, LAND[0], LAND[1], MARBLE)
            treads(b, "z", FLIGHT[0], FLIGHT[1], b0, b1, mid, y1, MARBLE, thick=1.1, rise=1.4, nose=nose)
            # between the lanes a wall of pierced marble, on the room's side a
            # rail up the second flight
            n = 5
            inner = b1 if sx < 0 else b0
            for k in range(n):
                z0, z1 = FLIGHT[0] + 2.0 * k, FLIGHT[0] + 2.0 * (k + 1)
                top = mid + (y1 - mid) * (k + 1) / n
                x0, x1 = sorted((inner, inner - sx * 0.4 * -1.0))
                bx(b, inner - 0.2, inner + 0.2, top - 1.1, top + 2.9, z0, z1, MARBLE)
                bx(b, inner - 0.3, inner + 0.3, top + 2.9, top + 3.15, z0, z1, GOLD, material="metal")
            bx(b, inner - 0.2, inner + 0.2, mid - 1.0, mid + 3.0, LAND[0], LAND[1], MARBLE)
            bx(b, inner - 0.3, inner + 0.3, mid + 3.0, mid + 3.25, LAND[0], LAND[1], GOLD, material="metal")
        # round the wells: a rail on the room's side, and at the head of the
        # first lane on the last floor
        inner = b1 if sx < 0 else b0
        last = MOON if sx < 0 else ROOF
        for y in [F1, ROOF] + ([MOON] if sx < 0 else []):
            balustrade(b, "z", inner + (0.35 if sx < 0 else -0.35), LAND[0], FLIGHT[1] + 0.3, y)
        balustrade(b, "x", FLIGHT[1] + 0.35, a0, a1, last)



# ================================================================= outside
def _free(lo: float, hi: float, holes: Sequence[Tuple[float, float]], gap: float) -> List[Tuple[float, float]]:
    """The stretches of lo..hi at least ``gap`` clear of every hole."""
    out, cursor = [], lo
    for a, c in sorted(holes) + [(hi + gap, hi + gap)]:
        if a - gap > cursor:
            out.append((cursor, min(hi, a - gap)))
        cursor = max(cursor, c + gap)
    return out


def dress(b: ArenaArea, w: Walls, facing: str, at: float, lo: float, hi: float, y0: float, y1: float, colour: str,
          mid: float = 0.0, pw: float = 4.0, ph: float = 6.4, k0: int = 0, posts: bool = True) -> None:
    """Paint a wall's outside between its openings: vases of flowers and blind
    arches by turns, a pilaster at every opening's side."""
    axis = "z" if facing[0] == "x" else "x"
    holes = []
    for wall in w.walls:
        if wall["axis"] == axis and abs(abs(wall["at"] - at) - wall["t"] / 2.0) < 0.06 and wall["y1"] > y0 + 0.5 and wall["y0"] < y1 - 0.5:
            holes += [(a, c) for a, c, bottom, top, _k in wall["holes"] if top > y0 and bottom < y1 and c > lo and a < hi]
    mid = mid or (y0 + y1) / 2.0
    k = k0
    for a, c in _free(lo + 0.5, hi - 0.5, holes, 1.15):
        run = c - a
        if run < 1.9:
            continue
        n = max(1, int((run + 0.9) // (pw + 0.9)))
        wide = min(pw, run / n - 0.5)
        for i in range(n):
            u = a + run * (i + 0.5) / n
            tall = min(ph, wide * 1.75)
            panel(b, facing, at, u, mid, wide, tall, colour, "rangmahal_vase" if (k + i) % 2 == 0 or wide < 3.0 else "rangmahal_niche", 0.08)
        k += n


def band(b: ArenaArea, facing: str, at: float, lo: float, hi: float, y0: float, y1: float, colour: str = WHITE,
         d: float = 0.35, **kw: Any) -> None:
    """A string course along a wall."""
    kw.setdefault("collide", True)
    panel(b, facing, at, (lo + hi) / 2.0, (y0 + y1) / 2.0, hi - lo, y1 - y0, colour, "", d, **kw)


def _facades(b: ArenaArea, w: Walls) -> None:
    """The palace's outsides: painted, banded, eaved, hung with balconies."""
    g, u = GF, F1
    X = PX
    # ---- the front, to the lake
    dress(b, w, "z+", PZ1, -X, X, g, C0, ROSE, g + 5.6)
    dress(b, w, "z+", PZ1, -X, X, u, C1, ROSE_PALE, u + 5.6, 3.4, 5.6)
    dress(b, w, "z+", PZ1, -DX, DX, ROOF, HALL_TOP, ROSE, ROOF + 3.0, 3.6, 4.6)
    band(b, "z+", PZ1, -X, X, u - 0.3, u + 0.6)
    for sx in (-1.0, 1.0):
        lo, hi = sorted((sx * DX, sx * X))
        eave(b, "z+", PZ1, lo + (1.6 if sx > 0 else 0.0), hi - (1.6 if sx < 0 else 0.0), u - 1.6, 2.4, 1.0, brackets=6.0)
        eave(b, "z+", PZ1, lo + (1.6 if sx > 0 else 0.0), hi - (1.6 if sx < 0 else 0.0), ROOF - 1.4, 2.6, 1.1, brackets=6.0)
    eave(b, "z+", PZ1, -DX + 0.6, DX - 0.6, u - 0.6, 3.4, 1.3, brackets=5.0)
    eave(b, "z+", PZ1, -DX - 0.6, DX + 0.6, HALL_TOP - 1.0, 3.0, 1.3, brackets=5.0)
    for x in (-DX, DX):
        for y0, y1 in ((g, u - 0.6), (u + 1.0, HALL_TOP - 1.0)):
            panel(b, "z+", PZ1, x, (y0 + y1) / 2.0, 1.5, y1 - y0, WHITE, "", 0.6, collide=True)
    for x in (-MX, MX):
        panel(b, "z+", PZ1, x, (g + u - 1.6) / 2.0, 1.2, u - 1.6 - g, WHITE, "", 0.5, collide=True)
        panel(b, "z+", PZ1, x, (u + ROOF - 1.4) / 2.0 + 0.3, 1.2, ROOF - 2.2 - u, WHITE, "", 0.5, collide=True)
    # balconies: over the great door, on the two chambers, up the sides
    jharokha(b, "z+", PZ1, 0.0, u + 1.2, 9.0, 8.4, 3.0, WHITE)
    for sx in (-1.0, 1.0):
        jharokha(b, "z+", PZ1, sx * 32.0, u + 0.0, 7.4, 8.4, 2.8, ROSE)
        jharokha(b, "x+" if sx > 0 else "x-", sx * X, 24.0 if sx < 0 else 20.0, u + 0.0, 7.4, 8.4, 2.6, ROSE)
        if sx < 0:
            jharokha(b, "x-", -X, 0.0, u, 7.4, 8.4, 2.6, ROSE)
        f = "x+" if sx > 0 else "x-"
        # ---- the sides: the wings, west and east
        dress(b, w, f, sx * X, PZ0, PZ1, g, C0, ROSE, g + 5.6)
        dress(b, w, f, sx * X, -14.0, PZ1, u, C1, ROSE_PALE, u + 5.6, 3.4, 5.6)
        band(b, f, sx * X, PZ0, PZ1, u - 0.3, u + 0.6)
        eave(b, f, sx * X, PZ0, PZ1, u - 1.6, 2.4, 1.0, brackets=6.0)
        eave(b, f, sx * X, -14.0, PZ1, ROOF - 1.4, 2.6, 1.1, brackets=6.0)
        for z in (PZ0 + 0.8, -8.0, 8.0, SZ, PZ1 - 0.8):
            panel(b, f, sx * X, z, (0.0 + u - 1.6) / 2.0, 1.4, u - 1.6, WHITE, "", 0.5, collide=True)
        band(b, f, sx * X, PZ0, PZ1, -0.2, 1.6, ROSE_DEEP, 0.7, collide=True)
        # ---- under the arcades: the walls behind the ring, both storeys
        f = "x+" if sx < 0 else "x-"
        dress(b, w, f, sx * (WX - H), PZ0, OZ, g, C0, ROSE, g + 5.6)
        dress(b, w, f, sx * (WX - H), -13.0, OZ, u, C1, ROSE_PALE, u + 5.6, 3.4, 5.6)
    dress(b, w, "z-", SZ - H, -WX, WX, g, C0, ROSE, g + 5.6)
    dress(b, w, "z-", SZ - H, -WX, WX, u, C1, ROSE_PALE, u + 5.6, 3.4, 5.6)
    band(b, "z+", 66.0, -38.0, 38.0, GF - 0.9, GF - 0.05, WHITE, 0.3)


def _roofs(b: ArenaArea) -> None:
    """What stands against the sky: parapets and their leaves, the hall's dome,
    the Moon Tower, kiosks at every corner."""
    r = ROOF
    for sx in (-1.0, 1.0):
        out, inn = sx * (PX - 0.4), sx * (OX + 0.5)
        parapet(b, "z", out, -14.0, SZ - H, r)
        lo, hi = sorted((sx * (PX - 0.8), sx * (WX + 0.4)))
        parapet(b, "x", -13.6, lo, hi, r)
        parapet(b, "z", inn, PZ0 + 0.8, OZ + 0.1, r)
        parapet(b, "z", sx * WX, PZ0 + 0.8, -13.2, r)
        lo, hi = sorted((sx * (WX + 0.4), sx * (OX + 0.1)))
        parapet(b, "x", PZ0 + 0.4, lo, hi, r)
        lo, hi = sorted((sx * MX, sx * (DX + H)))
        parapet(b, "x", PZ1 - 0.46, lo, hi, r)
        # the galleries' roofs run on north to a kiosk that looks up the garden
        lo, hi = sorted((sx * OX, sx * (WX + H)))
        slab(b, rect(lo, hi, PZ0, -14.0), r, SLAB, "#e8b48c", studs=True)
        arcade(b, "z", sx * WX, PZ0 + 0.7, -14.0, 3, F1, 25.2, 28.4, C1, "pale", w=1.0, t=0.8, shaft=(TEAL, "#2f8f4a")[sx > 0],
               ends=(True, False), frieze="")
        chhatri(b, sx * 38.2, -31.0, r, 6.6, 6.4, style="pale")
        chhatri(b, sx * (PX - 5.4), -8.6, r, 6.6, 6.4, onion=True, style="pale")
        # the terraces on the wings' north ends, and their stairs to the garden
        parapet(b, "z", out, PZ0, -14.0, F1)
        for a, c in ((-PX + 0.8, -61.4), (-54.6, -WX - 0.5)):
            lo, hi = sorted((sx * -a, sx * -c))
            parapet(b, "x", PZ0 + 0.4, lo, hi, F1)
        lo, hi = sorted((sx * 55.0, sx * 61.0))
        treads(b, "z", -46.6, PZ0, lo, hi, UP, F1, MARBLE, base=UP - 0.1, rise=1.4, nose=SIX[0 if sx < 0 else 3])
        for x in (lo - 0.3, hi + 0.3):
            for k in range(5):
                z0, z1 = -46.6 + 2.12 * k, -46.6 + 2.12 * (k + 1)
                top = UP + 1.4 * (k + 1)
                bx(b, x - 0.3, x + 0.3, UP - 0.1, top + 2.6, z0, z1, ROSE_PALE)
                bx(b, x - 0.4, x + 0.4, top + 2.6, top + 2.85, z0, z1, WHITE)
    parapet(b, "x", OZ + 0.4, -OX + 0.1 - 0.2, OX + 0.1, r)
    # ---- the hall's own roof: its great dome, four kiosks
    t = HALL_TOP + 0.6
    for z in (SZ, PZ1 - 0.4):
        parapet(b, "x", z, -DX - H, DX + H, t, ROSE, 2.2)
    for x in (-DX, DX):
        parapet(b, "z", x, SZ + 0.4, PZ1 - 0.8, t, ROSE, 2.2)
    dome(b, 0.0, t, 47.0, 19.0, solid=True)
    for sx in (-1.0, 1.0):
        for z in (40.4, 53.4):
            chhatri(b, sx * 15.6, z, t, 5.6, 5.8, onion=True)
    # its flanks over the roof walk
    for sx in (-1.0, 1.0):
        f = "x+" if sx > 0 else "x-"
        for z in (41.0, 47.0, 53.0):
            panel(b, f, sx * (DX + H), z, r + 3.0, 3.6, 4.8, ROSE, "rangmahal_niche", 0.08)
        eave(b, f, sx * (DX + H), SZ - H, PZ1, HALL_TOP - 1.0, 1.8, 0.9)
    for x in (-15.0, -9.0, -3.0, 3.0, 9.0, 15.0):
        panel(b, "z-", SZ - H, x, r + 3.0, 3.6, 4.8, ROSE, "rangmahal_vase", 0.08)
    eave(b, "z-", SZ - H, -DX - H, DX + H, HALL_TOP - 1.0, 1.8, 0.9)


def _moon_tower(b: ArenaArea) -> None:
    """The south-west tower: a room at the roofs' level, an open pavilion on
    top of it with the whole kingdom to look at; and its low twin."""
    w = Walls(WHITE, WHITE)
    x0, x1, z0, z1 = -PX, -MX, SZ, PZ1
    r, top = ROOF, MOON - 0.6
    w.add("z", x0 + T / 2.0, z0 - H, z1, r, top, ROSE, [(43.0, 51.0, r + 2.6, r + 9.4, "jali")], t=T, floor=r, out=-1)
    w.add("z", x1, z0 - H, z1, r, top, ROSE, [_d(44.6, 50.6, r, 9.0)], t=P, floor=r)
    w.add("x", z0, x0 + T, x1 - H, r, top, ROSE, [_d(-50.9, -45.3, r, 9.0)], t=P, floor=r, out=-1)
    w.add("x", z1 - T / 2.0, x0 + T, x1 - H, r, top, ROSE, [(-61.0, -56.0, r + 2.6, r + 9.4, "jali"), (-51.0, -46.0, r + 2.6, r + 9.4, "jali")],
          t=T, floor=r)
    w.build(b)
    _stonework(b, w)
    for piece in carve(rect(x0, x1 + H, z0 - H, z1), [rect(x0 + T, LANE_B[1], z0 + H, FLIGHT[1])]):
        slab(b, piece, MOON, 0.6, "#e8b48c", studs=True)
    for f, at, lo, hi in (("x-", x0, z0 - H, z1), ("x+", x1 + H, z0 - H, z1), ("z-", z0 - H, x0, x1 + H), ("z+", z1, x0, x1 + H)):
        dress(b, w, f, at, lo, hi, r, top, ROSE, r + 5.4, 3.4, 5.6)
        eave(b, f, at, lo, hi, MOON - 1.2, 2.2, 1.0, brackets=5.0)
    for axis, at, lo, hi in (("z", x0 + 0.4, z0 - H, z1), ("z", x1 + H - 0.4, z0 - H, z1), ("x", z0 - H + 0.4, x0 + 0.8, x1 + H - 0.8),
                             ("x", z1 - 0.4, x0 + 0.8, x1 + H - 0.8)):
        parapet(b, axis, at, lo, hi, MOON, ROSE_PALE, 2.8, leaves=False)
    # the pavilion on top: eight piers, cusped heads, a bangla roof, a dome
    y, h = MOON, 9.4
    for z in (z0 + 0.4, z1 - 0.9):
        arcade(b, "x", z, x0 + 0.9, x1 - 0.5, 3, y + 2.8, y + 6.6, y + h - 1.6, y + h, "pale", w=1.0, t=1.0, shaft=MARBLE, rnd=False,
               frieze="")
    for x in (x0 + 0.9, x1 - 0.5):
        arcade(b, "z", x, z0 + 0.4, z1 - 0.9, 3, y + 2.8, y + 6.6, y + h - 1.6, y + h, "pale", w=1.0, t=1.0, shaft=MARBLE, rnd=False,
               ends=(False, False), frieze="")
    cx, cz = (x0 + x1) / 2.0 + 0.2, (z0 + z1) / 2.0 - 0.25
    b.box([cx, y + h + 0.25, cz], [23.4, 0.5, 25.4], WHITE)
    b.box([cx, y + h + 0.9, cz], [20.6, 0.8, 22.4], ROSE)
    dome(b, cx, y + h + 1.3, cz, 15.0, onion=True)
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            chhatri(b, cx + sx * 8.4, cz + sz * 9.4, y + h + 1.3, 3.2, 3.4, posts=0.4)
    # ---- the twin: only a pavilion over the east stair's head
    x0, x1 = MX, PX
    y, h = ROOF, 9.0
    for z in (z0 + 0.4, z1 - 0.9):
        arcade(b, "x", z, x0 + 0.5, x1 - 0.9, 3, y, y + 6.2, y + h - 1.4, y + h, "pale", w=1.1, t=1.0, shaft=MARBLE, rnd=False, frieze="")
    for x in (x0 + 0.5, x1 - 0.9):
        arcade(b, "z", x, z0 + 0.4, z1 - 0.9, 3, y, y + 6.2, y + h - 1.4, y + h, "pale", w=1.1, t=1.0, shaft=MARBLE, rnd=False,
               ends=(False, False), frieze="")
    cx = (x0 + x1) / 2.0 - 0.2
    b.box([cx, y + h + 0.25, cz], [22.6, 0.5, 25.0], WHITE)
    bangla(b, cx, cz, y + h + 1.6, 21.0, 20.0, 3.2, 1.4, "z", WHITE, 5)
    for a, c in ((x0 + 1.4, x0 + 6.2), (x0 + 7.0, x1 - 1.6)):
        balustrade(b, "x", z1 - 0.9, a, c, y)
    balustrade(b, "z", x1 - 0.9, z0 + 1.0, z1 - 1.5, y)


# ============================================================= the river
SLUICE = (16.0, 22.0, -57.0, -43.0)        # where the Colour Works' stair comes up


def _river(b: ArenaArea) -> None:
    """The garden over the Colour Works, the water-stair down from it, the
    stairs either side, the retaining wall with its lamp niches."""
    x0, x1 = WORKS[0] - 1.2, WORKS[1] + 1.2
    z0 = WORKS[2] - 1.2
    top = rect(x0, x1, z0, PZ0)
    holes = [rect(-16.0, 16.0, -46.0, PZ0), rect(*SLUICE), rect(-CH, CH, z0, -46.0), rect(-SLUICE[1], -SLUICE[0], -56.0, -44.0)]
    for piece in carve(top, holes):
        slab(b, piece, UP, 1.5, "#5cb04c", studs=True, material="grass")
    # (its twin to the west: a glass floor to look down on the great wheel by)
    slab(b, rect(-SLUICE[1], -SLUICE[0], -56.0, -44.0), UP, 0.6, "#bfeaf6", material="glass", alpha=0.34)
    for a, c in ((-56.0, -55.4), (-50.3, -49.7), (-44.6, -44.0)):
        bx(b, -SLUICE[1], -SLUICE[0], UP - 0.9, UP + 0.06, a, c, BRASS, material="metal")
    slab(b, rect(-CH, CH, z0, -46.0), UP - 1.0, 0.5, "#7fd4e4")
    slab(b, rect(-CH, CH, -90.0, z0), UP - 1.0, UP - 1.0, "#7fd4e4")
    # ---- the water-stair: eight low marble steps, a stair on each side
    treads(b, "z", PZ0, -46.0, -CH, CH, GF - 1.0, UP - 1.0, MARBLE, base=3.0, rise=0.76)
    for sx in (-1.0, 1.0):
        lo, hi = sorted((sx * (CH + 0.8), sx * 16.0))
        treads(b, "z", PZ0, -46.0, lo, hi, GF, UP, MARBLE, base=3.0, rise=1.5, nose=SIX[2])
        lo, hi = sorted((sx * CH, sx * (CH + 0.8)))
        for k in range(4):
            za, zb = PZ0 - 2.5 * k, PZ0 - 2.5 * (k + 1)
            y = GF + 1.5 * (k + 1)
            bx(b, lo, hi, 3.0, y + 1.0, zb, za, WHITE)
        # the garden's edge over the court: its wall, its rail
        lo, hi = sorted((sx * 16.0, sx * WORKS[1]))
        bx(b, lo, hi if sx > 0 else hi, 2.0, UP - 1.5, PZ0 - 1.2, PZ0, ROSE_DEEP)
        lo, hi = sorted((sx * 16.0, sx * WX))
        balustrade(b, "x", PZ0 - 0.4, lo, hi, UP)
        balustrade(b, "z", sx * 16.3, -46.0, PZ0 - 0.7, UP)
        for k in range(4):
            x = sx * (19.4 + k * 6.2)
            panel(b, "z+", PZ0, x, GF + 3.0, 4.6, 5.0, ROSE, "rangmahal_niche", 0.08)
        band(b, "z+", PZ0, lo, hi, UP - 0.7, UP - 0.05, WHITE, 0.3)
        # the river's marble banks across the ring and over the tiers
        for z_0, z_1, y in ((PZ0, -OZ, GF), (-OZ, -AZ, TIERA), (-AZ, -BZ, TIERB)):
            lo, hi = sorted((sx * CH, sx * (CH + 0.5)))
            panel(b, "x+" if sx < 0 else "x-", sx * CH, (z_0 + z_1) / 2.0, y - 0.35, z_1 - z_0, 0.6, TEAL, "", 0.05)
    # ---- the water: still in the garden, a sheet on the steps and the falls
    w = dict(collide=False, material="glass", alpha=0.62)
    bx(b, -CH + 0.02, CH - 0.02, UP - 0.5, UP - 0.42, -90.0, -46.0, WATER, **w)
    bx(b, -CH, CH, GF - 0.5, GF - 0.42, PZ0, -OZ, WATER, **w)
    bx(b, -CH, CH, TIERA - 0.5, TIERA - 0.42, -OZ + 0.3, -AZ, WATER, **w)
    bx(b, -CH, CH, TIERB - 0.36, TIERB - 0.28, -AZ + 0.3, -BZ, WATER, **w)


def _garden(b: ArenaArea, rng: random.Random) -> None:
    """The upper garden: the marble walks along the water, four plots of
    flowers in steps, the two little houses, the Music Pavilion."""
    y = UP
    marble = MARBLE_WARM
    for sx in (-1.0, 1.0):
        lo, hi = sorted((sx * CH, sx * 10.0))
        tiled(b, rect(lo, hi, -90.0, -46.0), y, marble, "rangmahal_inlay", 6.0)
        lo, hi = sorted((sx * 10.0, sx * 60.0))
        tiled(b, rect(lo, hi, -73.0, -67.5), y, marble, "rangmahal_check", 6.0)
        # the plots: a kerb, a bed, a higher bed, and something tall in the middle
        for px0, px1, pz0, pz1, k in ((12.0, 44.0, -92.0, -75.0, 0), (27.0, 44.0, -65.5, -49.0, 1)):
            c1, c2, c3 = [SIX[(k * 2 + j + (0 if sx < 0 else 3)) % 6] for j in range(3)]
            x0, x1 = sorted((sx * px0, sx * px1))
            bx(b, x0, x1, y, y + 0.5, pz0, pz1, WHITE)
            for inset, h, c in ((0.6, 1.0, c1), (3.0, 1.7, LEAF), (3.6, 2.0, c2), (6.0, 2.8, LEAF_DARK), (6.4, 3.2, c3)):
                if x1 - x0 > 2 * inset + 1.0 and pz1 - pz0 > 2 * inset + 1.0:
                    bx(b, x0 + inset, x1 - inset, y + (0.5 if inset < 1 else h - 0.72), y + h, pz0 + inset, pz1 - inset, c, studs=True)
            for x in (x0 + 1.9, x1 - 1.9):
                for z in (pz0 + 1.9, pz1 - 1.9):
                    cypress(b, x, z, y + 1.0, 0.9)
            tree(b, (x0 + x1) / 2.0, (pz0 + pz1) / 2.0, y + 3.2, 0.9, c1)
        # orange trees in tubs along the water
        for z in (-86.0, -78.0, -62.0, -54.0):
            b.box([sx * 8.6, y + 0.9, z], [2.2, 1.8, 2.2], TEAL)
            b.box([sx * 8.6, y + 2.6, z], [0.5, 1.8, 0.5], WOOD)
            b.box([sx * 8.6, y + 4.6, z], [3.0, 2.6, 3.0], LEAF, studs=True)
            for dx, dy, dz in ((1.5, 4.4, 0.6), (-1.5, 5.0, -0.5), (0.5, 4.2, 1.5), (-0.6, 5.2, -1.5)):
                b.box([sx * 8.6 + dx, y + dy, z + dz], [0.6, 0.6, 0.6], "#ff9a1a", collide=False)
    # ---- the Sluice House over the works' stair, and its twin over the glass
    for sx in (-1.0, 1.0):
        cx = sx * 19.0
        z0, z1 = -59.0, -41.6
        for x in (cx - 4.4, cx + 4.4):
            arcade(b, "z", x, z0, z1, 3, y, y + 5.8, y + 8.4, y + 9.8, "marble", w=1.0, t=0.9, shaft=ROSE, frieze="")
        arcade(b, "x", z0, cx - 4.4, cx + 4.4, 1, y, y + 5.8, y + 8.4, y + 9.8, "marble", w=1.0, t=0.9, ends=(False, False), frieze="")
        arcade(b, "x", z1, cx - 4.4, cx + 4.4, 1, y, y + 5.8, y + 8.4, y + 9.8, "marble", w=1.0, t=0.9, ends=(False, False), frieze="")
        b.box([cx, y + 10.05, (z0 + z1) / 2.0], [11.4, 0.5, z1 - z0 + 2.6], WHITE)
        bangla(b, cx, (z0 + z1) / 2.0, y + 11.2, z1 - z0 + 1.0, 9.0, 1.8, 1.0, "z", WHITE, 3)
        x0, x1 = sorted((sx * SLUICE[0], sx * SLUICE[1]))
        for x in (x0 - 0.35, x1 + 0.35):
            balustrade(b, "z", x, -57.4, SLUICE[3], y)
        balustrade(b, "x", -57.35, x0 - 0.65, x1 + 0.65, y)
        if sx < 0:
            balustrade(b, "x", -43.65, x0 - 0.65, x1 + 0.65, y)
    # ---- the Music Pavilion: a plinth, its steps, twelve arches, the roof
    bx(b, -26.0, 26.0, y, y + 3.0, -124.0, -95.0, MARBLE)
    band(b, "z+", -95.0, -26.0, -9.0, y + 2.3, y + 3.0, GOLD, 0.2)
    band(b, "z+", -95.0, 9.0, 26.0, y + 2.3, y + 3.0, GOLD, 0.2)
    for sx in (-1.0, 1.0):
        lo, hi = sorted((sx * 5.0, sx * 17.0))
        bx(b, lo, hi, y, y + 1.5, -95.0, -92.4, MARBLE_WARM)
        for x in (12.0, 21.5):
            panel(b, "z+", -95.0, sx * x, y + 1.2, 4.6, 2.0, MARBLE, "rangmahal_frieze", 0.06) if x > 17 else None
    # the spring: a marble mouth in the plinth's front, the river starting
    bx(b, -CH, CH, y - 1.0, y + 1.4, -95.0, -91.6, MARBLE)
    bx(b, -CH, CH, y - 1.1, y + 0.2, -91.6, -89.96, MARBLE)
    b.add("petalcup", [0.0, y + 4.4, -97.2], [4.6, 3.0, 4.6], GOLD, material="metal")
    b.cyl([0.0, y + 3.2, -97.2], [5.6, 0.5, 5.6], ROSE)
    p = y + 3.0
    tiled(b, rect(-25.6, 25.6, -123.6, -95.4), p, MARBLE, "rangmahal_inlay", 8.6)
    x0, x1, z0, z1 = -18.0, 18.0, -121.0, -101.0
    for z in (z0, z1):
        arcade(b, "x", z, x0, x1, 5, p, p + 6.8, p + 10.2, p + 12.2, "marble", w=1.2, t=1.1, shaft=ROSE)
    for x in (x0, x1):
        arcade(b, "z", x, z0, z1, 3, p, p + 6.8, p + 10.2, p + 12.2, "marble", w=1.2, t=1.1, shaft=ROSE, ends=(False, False))
    b.box([0.0, p + 12.5, (z0 + z1) / 2.0], [x1 - x0 + 5.4, 0.6, z1 - z0 + 5.4], WHITE)
    b.box([0.0, p + 13.1, (z0 + z1) / 2.0], [x1 - x0 + 1.6, 0.6, z1 - z0 + 1.6], ROSE)
    bangla(b, 0.0, (z0 + z1) / 2.0, p + 14.8, 24.0, 15.0, 4.0, 1.4, "x", WHITE, 5)
    for sx in (-1.0, 1.0):
        for z in (z0 + 1.6, z1 - 1.6):
            chhatri(b, sx * (x1 - 1.4), z, p + 13.4, 4.6, 5.0, onion=True, posts=0.5)
        # little kiosks at the plinth's own corners, a tree behind each
        chhatri(b, sx * 22.6, -98.6, p, 5.0, 5.6, style="marble")
        for z in (-114.0, -104.0):
            pot(b, sx * 23.6, z, p, SIX[(int(z) + int(sx)) % 6], 1.1)
        palm(b, sx * 31.0, -98.0, y, 1.15)
        palm(b, sx * 34.0, -112.0, y, 1.3)
        tree(b, sx * 42.0, -104.0, y, 1.2, SIX[1] if sx < 0 else SIX[0])


# ================================================================= the lake
def _ghats(b: ArenaArea) -> None:
    """The terrace on the lake, two bastions, and the steps down between them
    into the water; the shore either side."""
    stone, dark = "#f2c08a", SAND_DARK
    n = 6
    drop = (GF - BED) / n
    for k in range(n - 1):
        z0, z1 = 66.0 + 14.0 / n * k, 66.0 + 14.0 / n * (k + 1)
        top = GF - drop * (k + 1)
        bx(b, -38.0, 38.0, -4.2, top, z0, z1, stone if k % 2 else "#f8d2a4")
        bx(b, -38.0, 38.0, top - 0.3, top + 0.03, z1 - 0.4, z1 + 0.03, WHITE, collide=False)
    bx(b, -38.0, 38.0, -4.2, BED, 66.0 + 14.0 / n * (n - 1), LAKEZ, stone)
    # little shrine-like platforms standing out of the steps
    for x in (-24.0, 24.0):
        bx(b, x - 3.4, x + 3.4, -4.1, 2.2, 69.6, 76.4, dark)
        bx(b, x - 3.7, x + 3.7, 2.2, 2.6, 69.3, 76.7, WHITE)
        chhatri(b, x, 73.0, 2.6, 6.2, 6.6, style="rose")
    for sx in (-1.0, 1.0):
        x0, x1 = sorted((sx * 38.0, sx * PX))
        slab(b, rect(x0, x1, 66.0, LAKEZ), GF, GF + 4.2, dark)
        # the bastion's face: arches blind in the stone, a band, leaves
        for k in range(3):
            panel(b, "z+", LAKEZ, sx * (42.6 + k * 8.4), 2.2, 6.6, 6.2, ROSE, "rangmahal_niche", 0.12)
        band(b, "z+", LAKEZ, x0, x1, GF - 0.9, GF - 0.1, WHITE, 0.4)
        tiled(b, rect(x0 + 0.6, x1 - 0.6, PZ1 + 0.4, LAKEZ - 1.0), GF, MARBLE_WARM, "rangmahal_check", 8.0)
        f = "x-" if sx < 0 else "x+"
        band(b, f, sx * PX, PZ1, LAKEZ, GF - 0.9, GF - 0.1, WHITE, 0.4)
        balustrade(b, "z", sx * (PX - 0.4), PZ1 + 0.2, LAKEZ - 0.8, GF)
        balustrade(b, "z", sx * 38.4, 68.0, LAKEZ - 0.8, GF)
        gaps = [(-50.0, -43.0)] if sx < 0 else [(46.0, 53.0)]
        balustrade(b, "x", LAKEZ - 0.4, x0, x1, GF, gaps=gaps)
        chhatri(b, sx * 57.4, 72.6, GF, 9.4, 8.6, onion=False, style="rose", base=0.8)
        # ---- the shore beyond the palace: two broad steps into the water
        x0, x1 = sorted((sx * PX, sx * HALF[0]))
        bx(b, x0, x1, -4.0, -1.6, LAKEZ, LAKEZ + 2.4, stone)
        band(b, "z+", LAKEZ, x0, x1, -0.4, 0.03, WHITE, 0.1)
    tiled(b, rect(-37.4, 37.4, PZ1 + 0.4, 65.6), GF, MARBLE_WARM, "rangmahal_inlay", 7.2)
    # the way down from the west bastion to the causeway, and the causeway
    treads(b, "z", LAKEZ, 88.0, -50.0, -43.0, GF, 1.0, stone, base=-4.0, rise=1.3, nose=WHITE)
    bx(b, -50.0, -43.0, 0.0, 1.0, 88.0, ISLE[2], stone)
    bx(b, -49.0, -44.0, -4.0, 0.0, 89.6, 91.4, dark)
    for x in (-49.7, -43.3):
        for k in range(4):
            z0, z1 = LAKEZ + 2.0 * k, LAKEZ + 2.0 * (k + 1)
            y = GF - 1.25 * (k + 1)
            bx(b, x - 0.33, x + 0.33, y - 1.2, y + 2.4, z0, z1, WHITE)
        balustrade(b, "z", x, 88.0, ISLE[2] - 0.2, 1.0)
    # and from the east one to the landing stage
    treads(b, "z", LAKEZ, 87.0, 46.0, 53.0, GF, 0.0, stone, base=-4.0, rise=1.3, nose=WHITE)
    bx(b, 40.0, 59.0, -0.6, 0.0, 87.0, 93.0, WOOD, decal="planks")["dw"] = 1
    for x in (41.0, 49.5, 58.0):
        for z in (88.0, 92.0):
            if x == 49.5 or z < 90:
                b.cyl([x, -1.9, z], [0.9, 2.6, 0.9], WOOD_DARK)
            else:
                b.cyl([x + (0.45 if x > 50 else -0.45), -0.7, z + 1.4], [0.9, 5.0, 0.9], WOOD_DARK)


def _island(b: ArenaArea) -> None:
    """The Lake Pavilion: a white terrace, a ring of arches round the head of
    the stair and the Column of Fish, a dome over them."""
    x0, x1, z0, z1 = ISLE
    sx0, sx1, sz0, sz1 = SHAFT
    w = 5.5
    walls_ = [rect(sx0 - 1.2, sx1 + 1.2, sz0 - 1.2, sz1 + 1.2)]
    for piece in carve(rect(x0, x1, z0, z1), walls_):
        slab(b, piece, 2.0, 6.0, MARBLE)
    slab(b, rect(sx1 - w, sx1, sz0, sz0 + w), 2.0, 0.8, MARBLE)
    for f, at, lo, hi in (("z+", z1, x0, x1), ("z-", z0, x0, x1), ("x+", x1, z0, z1), ("x-", x0, z0, z1)):
        band(b, f, at, lo, hi, 1.1, 1.96, GOLD, 0.2)
        n = 5
        for k in range(n):
            panel(b, f, at, lo + (hi - lo) * (k + 0.5) / n, -0.1, (hi - lo) / n - 0.8, 1.9, TEAL_DARK, "rangmahal_frieze", 0.1)
    # steps down into the water on the south, the causeway's step on the north
    for k in range(3):
        bx(b, -53.0, -40.5, -4.0, 0.6 - 1.4 * k, z1 + 1.8 * k, z1 + 1.8 * (k + 1), "#f8d2a4")
    ring = rect(x0 + 0.5, x1 - 0.5, z0 + 0.5, z1 - 0.5)
    for piece in carve(ring, walls_):
        tiled(b, piece, 2.0, MARBLE, "rangmahal_inlay", 8.0)
    # the arches: a square of them round the stair, four on a side
    ax0, ax1, az0, az1 = sx0 - 0.6, sx1 + 0.6, sz0 - 0.6, sz1 + 0.6
    y = 2.0
    for z in (az0, az1):
        arcade(b, "x", z, ax0, ax1, 3, y, y + 6.4, y + 9.6, y + 11.4, "marble", w=1.2, t=1.1, shaft="#8fd0e8")
    for x in (ax0, ax1):
        arcade(b, "z", x, az0, az1, 3, y, y + 6.4, y + 9.6, y + 11.4, "marble", w=1.2, t=1.1, shaft="#8fd0e8", ends=(False, False))
    # rails between them, but at the corner the stair comes out at
    p = (ax1 - ax0) / 3.0
    for k in range(3):
        a, c = ax0 + p * k + 0.6, ax0 + p * (k + 1) - 0.6
        balustrade(b, "x", az1, a, c, y)
        if k < 2:
            balustrade(b, "x", az0, a, c, y)
        a, c = az0 + p * k + 0.6, az0 + p * (k + 1) - 0.6
        balustrade(b, "z", ax0, a, c, y)
        if k > 0:
            balustrade(b, "z", ax1, a, c, y)
    # a rail from the landing's open sides over the well
    balustrade(b, "z", sx1 - w - 0.3, sz0, sz0 + w, y)
    cx, cz = (ax0 + ax1) / 2.0, (az0 + az1) / 2.0
    b.box([cx, y + 11.7, cz], [ax1 - ax0 + 5.6, 0.6, az1 - az0 + 5.6], WHITE)
    b.box([cx, y + 12.4, cz], [ax1 - ax0 + 1.6, 0.8, az1 - az0 + 1.6], ROSE)
    dome(b, cx, y + 12.8, cz, 15.0, onion=True)
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            chhatri(b, cx + sx * 8.4, cz + sz * 8.4, y + 12.8, 3.8, 4.2, posts=0.45, onion=True)
            chhatri(b, (x0 + x1) / 2.0 + sx * 13.2, (z0 + z1) / 2.0 + sz * 13.4, y, 5.0, 5.8, posts=0.5)



# ============================================================ the grounds
MONSOON = (-99.0, 6.0)                     # the middle of the pavilion where it always rains
MPOOL = (-117.0, -81.0, -12.0, 24.0)
MOTOR = (90.0, 121.0, 42.0, 65.0)
ELEPHANTS = [(86.0, 14.0, -math.pi / 2.0, 0), (99.0, 28.0, 0.0, 1), (95.0, -27.6, math.pi / 2.0, 2)]


def bed(b: ArenaArea, x0: float, x1: float, z0: float, z1: float, y: float, colours: Sequence[str], h: float = 1.2) -> None:
    """A bed of flowers in a marble kerb: studs for blossoms, in stripes."""
    bx(b, x0, x1, y, y + h - 0.4, z0, z1, WHITE)
    n = len(colours)
    longways = x1 - x0 >= z1 - z0
    for k, c in enumerate(colours):
        if longways:
            a, e = x0 + 0.4 + (x1 - x0 - 0.8) * k / n, x0 + 0.4 + (x1 - x0 - 0.8) * (k + 1) / n
            bx(b, a, e, y + h - 0.4, y + h + (k % 2) * 0.35, z0 + 0.4, z1 - 0.4, c, studs=True)
        else:
            a, e = z0 + 0.4 + (z1 - z0 - 0.8) * k / n, z0 + 0.4 + (z1 - z0 - 0.8) * (k + 1) / n
            bx(b, x0 + 0.4, x1 - 0.4, y + h - 0.4, y + h + (k % 2) * 0.35, a, e, c, studs=True)


def _west_garden(b: ArenaArea) -> None:
    """Under the west front: the pavilion where it always rains, the swings
    under the banyan, the kitchen's yard, beds of flowers."""
    X = -PX
    # ---- the steps down from the Tulsi Porch
    treads(b, "x", -74.0, X, -8.0, 8.0, 0.0, GF, "#f8d2a4", base=0.0, rise=1.5, nose=WHITE)
    for z in (-8.6, 8.6):
        for k in range(4):
            bx(b, -74.0 + 2.5 * k, -71.5 + 2.5 * k, 0.0, 1.5 * (k + 1) + 1.0, z - 0.6, z + 0.6, ROSE)
        pot(b, -72.8, z, 2.5, SIX[1], 0.8)
        chhatri(b, -76.2, z * 1.4, 0.0, 4.8, 6.4, base=1.0, style="rose")
    # ---- the pool, its kerb, two ways over it to the pavilion
    x0, x1, z0, z1 = MPOOL
    cx, cz = MONSOON
    slab(b, rect(x0, x1, z0, z1), -2.8, 1.0, "#2f9fb4")
    for r in (rect(x0 - 1.6, x1 + 1.6, z0 - 1.6, z0), rect(x0 - 1.6, cx - 3.4, z1, z1 + 1.6), rect(cx + 3.4, x1 + 1.6, z1, z1 + 1.6),
              rect(x0 - 1.6, x0, z0, z1), rect(x1, x1 + 1.6, z0, cz - 3.4), rect(x1, x1 + 1.6, cz + 3.4, z1)):
        slab(b, r, 0.9, 0.9, WHITE)
    for f, at, lo, hi in (("x+", x0, z0, z1), ("x-", x1, z0, z1), ("z+", z0, x0, x1), ("z-", z1, x0, x1)):
        band(b, f, at, lo, hi, -1.8, 0.0, TEAL, 0.08, collide=False)
    bx(b, x0 + 0.1, x1 - 0.1, -1.0, -0.9, z0 + 0.1, z1 - 0.1, WATER, collide=False, material="glass", alpha=0.62)
    for r in (rect(cx + 9.0, x1, cz - 3.0, cz + 3.0), rect(cx - 3.0, cx + 3.0, cz + 9.0, z1)):
        slab(b, r, 0.5, 3.3, MARBLE)
        for piece in (r,):
            tiled(b, piece, 0.5, MARBLE, "rangmahal_star", 6.0)
    # ---- the Monsoon Pavilion: night blue and white, its roof a stone
    # channel for the thunder, its eave a lip the rain comes off
    y = 1.6
    slab(b, rect(cx - 9.0, cx + 9.0, cz - 9.0, cz + 9.0), y, 4.4, "#dfeaf6")
    band(b, "z+", cz + 9.0, cx - 9.0, cx - 3.2, y - 0.7, y - 0.04, INDIGO, 0.16)
    band(b, "z+", cz + 9.0, cx + 3.2, cx + 9.0, y - 0.7, y - 0.04, INDIGO, 0.16)
    tiled(b, rect(cx - 8.4, cx + 8.4, cz - 8.4, cz + 8.4), y, "#ffffff", "rangmahal_tile", 5.6)
    for z in (cz - 7.4, cz + 7.4):
        arcade(b, "x", z, cx - 7.4, cx + 7.4, 3, y, y + 6.0, y + 9.0, y + 10.6, "blue", w=1.0, t=1.0, shaft="#eaf4ff", cap="#dfe8f4", frieze="rangmahal_clouds")
    for x in (cx - 7.4, cx + 7.4):
        arcade(b, "z", x, cz - 7.4, cz + 7.4, 3, y, y + 6.0, y + 9.0, y + 10.6, "blue", w=1.0, t=1.0, shaft="#eaf4ff", cap="#dfe8f4",
               ends=(False, False), frieze="rangmahal_clouds")
    t = y + 10.6
    b.box([cx, t + 0.35, cz], [21.6, 0.7, 21.6], "#eaf2fb")
    b.box([cx, t + 0.35, cz], [21.9, 0.36, 21.9], INDIGO)
    for a0, a1, c0, c1 in ((-10.4, 10.4, -10.4, -9.9), (-10.4, 10.4, 9.9, 10.4), (-10.4, -9.9, -9.9, 9.9), (9.9, 10.4, -9.9, 9.9),
                           (-6.4, 6.4, -6.4, -5.9), (-6.4, 6.4, 5.9, 6.4), (-6.4, -5.9, -5.9, 5.9), (5.9, 6.4, -5.9, 5.9)):
        bx(b, cx + a0, cx + a1, t + 0.7, t + 2.0, cz + c0, cz + c1, "#eaf2fb")
    part = b.box([cx, y + 10.58, cz], [13.6, 0.04, 13.6], INDIGO, collide=False, decal="rangmahal_night")
    part["dw"] = 1
    chhatri(b, cx, cz, t + 0.7, 8.6, 6.4, "#c8dcf4", "#eaf4ff", INDIGO, onion=True, style="blue")
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            b.box([cx + sx * 9.6, t + 2.6, cz + sz * 9.6], [2.2, 1.6, 2.2], INDIGO)
            finial(b, cx + sx * 9.6, t + 3.4, cz + sz * 9.6, 0.8)
    # a divan to lie on and listen, a game of pachisi left half played
    stamp(b, [B(0, 0, 0, 6.0, 1.2, 3.4, INDIGO), R(0, 1.2, 0, 5.6, 0.7, 3.0, "#eef4ff"), R(-2.2, 1.9, 0, 1.0, 1.1, 2.6, SIX[1]),
              R(2.2, 1.9, 0, 1.0, 1.1, 2.6, SIX[2])], cx - 3.0, cz - 4.4, y)
    b.box([cx + 3.4, y + 0.07, cz - 0.4], [1.6, 0.06, 5.2], CRIMSON, collide=False)
    b.box([cx + 3.4, y + 0.09, cz - 0.4], [5.2, 0.06, 1.6], CRIMSON, collide=False)
    for dx, dz, c in ((-1.8, 0.2, 0), (1.6, -0.3, 2), (0.3, 1.7, 3), (-0.2, -2.0, 4)):
        b.cyl([cx + 3.4 + dx, y + 0.3, cz - 0.4 + dz], [0.4, 0.36, 0.4], SIX[c])
    # ---- the kitchen's back door: its landing, the steps, the yard
    bx(b, -70.0, X, 0.0, GF, 20.4, 33.0, "#f8d2a4")
    tiled(b, rect(-69.6, X - 0.6, 20.8, 32.6), GF, MARBLE_WARM, "rangmahal_check", 6.0)
    treads(b, "x", -80.0, -70.0, 23.6, 30.2, 0.0, GF, "#f8d2a4", base=0.0, rise=1.5, nose=WHITE)
    for a, c in ((20.4, 23.6), (30.2, 33.0)):
        balustrade(b, "z", -69.7, a, c, GF)
    for z in (20.7, 32.7):
        balustrade(b, "x", z, -69.4, X - 0.5, GF)
    for x, z, h, w_ in ((-67.0, 21.9, 1.7, 2.2), (-66.0, 31.4, 1.4, 1.8), (-68.0, 31.5, 1.9, 1.9)):
        b.cyl([x, GF + h / 2.0, z], [w_, h, w_], COPPER, material="metal")
        b.cyl([x, GF + h + 0.12, z], [w_ * 0.7, 0.24, w_ * 0.7], BRASS, material="metal")
    # wood for the fires, the ovens, spices drying on their cloths, the well
    for k in range(3):
        for j in range(4 - k):
            b.cyl([-75.6, 0.55 + k * 0.92, 36.0 + (j + k * 0.5) * 1.06], [1.1, 5.0, 1.1], WOOD if (j + k) % 2 else "#a06a3c",
                  r=[0.0, 0.0, math.pi / 2.0], collide=False)
    b.box([-75.6, 1.5, 37.6], [4.9, 2.9, 4.0], WOOD_DARK, alpha=0.0)
    for x in (-84.0, -89.0):
        b.cyl([x, 1.3, 35.0], [3.6, 2.6, 3.6], "#c06a40")
        b.cyl([x, 2.75, 35.0], [2.4, 0.3, 2.4], "#3a2018")
    for k, (x, z) in enumerate(((-84.0, 28.0), (-88.4, 28.0), (-84.0, 31.4), (-88.4, 31.4))):
        b.box([x, 0.06, z], [3.8, 0.1, 2.8], WHITE, collide=False)
        b.box([x, 0.2, z], [3.0, 0.3, 2.0], (CRIMSON, SIX[2], "#8a4a1a", LEAF)[k])
    bx(b, -96.6, -92.0, 0.0, 1.8, 29.6, 34.2, WHITE)
    bx(b, -96.0, -92.6, 1.8, 1.84, 30.2, 33.6, WATER_DEEP, collide=False)
    for x in (-96.3, -92.3):
        bx(b, x - 0.3, x + 0.3, 1.8, 7.6, 31.6, 32.2, WOOD)
    bx(b, -96.8, -91.8, 7.6, 8.2, 31.5, 32.3, WOOD_DARK)
    # ---- the swing court: the banyan in its seat, two swing frames, a gate
    # of flowers
    bx(b, -114.0, -100.0, 0.0, 1.4, 46.0, 60.0, ROSE)
    bx(b, -114.3, -99.7, 1.4, 1.7, 45.7, 60.3, WHITE)
    tx, tz = -107.0, 53.0
    for w_, h, yy in ((6.0, 3.0, 3.2), (4.6, 8.0, 8.7)):
        b.box([tx, yy, tz], [w_, h, w_], WOOD)
    for dx, dz, h in ((-4.6, 2.6, 11.0), (4.4, -3.4, 11.4), (3.8, 4.6, 11.0), (-3.6, -4.8, 11.6), (6.2, 0.6, 11.2)):
        b.box([tx + dx, 1.7 + h / 2.0, tz + dz], [0.8, h, 0.8], "#a87c50")
    for w_, d_, h, yy, c in ((24.0, 22.0, 2.6, 13.8, LEAF_DARK), (28.0, 25.0, 2.8, 16.4, LEAF), (22.0, 20.0, 2.6, 19.0, LEAF_LIGHT),
                             (13.0, 13.0, 2.4, 21.4, LEAF)):
        b.box([tx, yy, tz], [w_, h, d_], c, studs=True)
    for k, x in enumerate((-90.0, -78.0)):
        z = 50.0 + k * 5.0
        for sx in (-1.0, 1.0):
            for sz in (-1.0, 1.0):
                b.box([x + sx * 4.6, 7.4, z + sz * 1.6], [0.8, 14.8, 0.8], SIX[(k * 2 + 1) % 6])
                b.box([x + sx * 4.6, 0.3, z + sz * 1.6], [1.6, 0.6, 1.6], WHITE)
            b.box([x + sx * 4.6, 10.6, z], [0.6, 0.6, 2.4], GOLD, material="metal")
        b.box([x, 15.1, z], [11.6, 0.9, 1.4], CRIMSON)
        for sx in (-1.0, 1.0):
            b.box([x + sx * 4.6, 15.1, z], [1.3, 1.2, 4.4], GOLD, material="metal")
            finial(b, x + sx * 5.2, 15.7, z, 0.8)
    for x, z, c in ((-122.0, 34.0, 1), (-70.0, 44.0, 0), (-70.0, 62.0, 4), (-120.0, 68.0, 2)):
        pot(b, x, z, 0.0, SIX[c], 1.3)
    # ---- beds along the walls, palms over them
    bed(b, -123.2, -119.0, -16.0, 30.0, 0.0, [SIX[1], SIX[2], SIX[5], SIX[0], WHITE, SIX[1], SIX[4]], 1.4)
    bed(b, -123.2, -119.0, 38.0, 64.0, 0.0, [SIX[0], SIX[2], SIX[1], SIX[5]], 1.4)
    bed(b, -86.0, -69.0, 68.6, 73.4, 0.0, [SIX[2], SIX[0], SIX[1], WHITE, SIX[5]], 1.2)
    bed(b, -116.0, -98.0, 68.6, 73.4, 0.0, [SIX[4], WHITE, SIX[5], SIX[1]], 1.2)
    for x, z, k in ((-121.0, -10.0, 1.2), (-121.0, 12.0, 1.35), (-121.0, 46.0, 1.25), (-94.0, 72.0, 1.3), (-67.4, 13.6, 1.0)):
        palm(b, x, z, 0.8 if x < -120 else 0.0, k)
    # ---- up to the garden terrace, against its painted wall
    treads(b, "z", -17.0, PZ0, -92.0, -84.0, 0.0, UP, "#f8d2a4", base=0.0, rise=1.5, nose=WHITE)
    for x in (-92.5, -83.5):
        for k in range(8):
            z1_, z0_ = -17.0 - 2.375 * k, -17.0 - 2.375 * (k + 1)
            bx(b, x - 0.5, x + 0.5, 0.0, 1.5 * (k + 1) + 2.4, z0_, z1_, ROSE)
            bx(b, x - 0.62, x + 0.62, 1.5 * (k + 1) + 2.4, 1.5 * (k + 1) + 2.7, z0_, z1_, WHITE)
    _retaining(b, -123.6, -93.0)
    _retaining(b, -83.0, X)


def _retaining(b: ArenaArea, lo: float, hi: float) -> None:
    """The garden terrace's wall seen from the low courts: niches, a band, the
    rail along its top."""
    n = max(1, int((hi - lo) // 8.0))
    for k in range(n):
        panel(b, "z+", PZ0, lo + (hi - lo) * (k + 0.5) / n, 5.6, 5.6, 8.0, ROSE, "rangmahal_niche", 0.12)
    band(b, "z+", PZ0, lo, hi, 0.0, 1.0, ROSE_DEEP, 0.5)
    band(b, "z+", PZ0, lo, hi, UP - 0.9, UP - 0.05, WHITE, 0.4)
    balustrade(b, "x", PZ0 - 0.4, lo, hi, UP)


def _elephant_court(b: ArenaArea) -> None:
    """Under the east front: the great gate, the elephants, their stables
    under the terrace, the Maharaja's motor house."""
    X = PX
    treads(b, "x", 74.0, X, -8.0, 8.0, 0.0, GF, "#f8d2a4", base=0.0, rise=1.5, nose=WHITE)
    for z in (-8.6, 8.6):
        for k in range(4):
            bx(b, 71.5 - 2.5 * k, 74.0 - 2.5 * k, 0.0, 1.5 * (k + 1) + 1.0, z - 0.6, z + 0.6, ROSE)
        # stone elephants either side of the steps
        s = 1.0 if z > 0 else -1.0
        cz = z + s * 3.6
        for x0, x1, y0, y1, z0, z1, c in ((74.0, 82.0, 0.0, 1.4, -2.2, 2.2, WHITE), (75.0, 80.0, 3.4, 7.2, -1.6, 1.6, "#d8c4b8"),
                                          (75.2, 76.6, 1.4, 3.4, -1.5, -0.3, "#d8c4b8"), (75.2, 76.6, 1.4, 3.4, 0.3, 1.5, "#d8c4b8"),
                                          (78.4, 79.8, 1.4, 3.4, -1.5, -0.3, "#d8c4b8"), (78.4, 79.8, 1.4, 3.4, 0.3, 1.5, "#d8c4b8"),
                                          (80.0, 82.0, 4.4, 7.8, -1.3, 1.3, "#d8c4b8"), (82.0, 82.8, 2.0, 6.0, -0.5, 0.5, "#d8c4b8"),
                                          (75.6, 79.0, 7.2, 7.6, -1.8, 1.8, CRIMSON), (80.2, 81.4, 3.8, 7.2, -2.0, -1.3, "#c8b0a4"),
                                          (80.2, 81.4, 3.8, 7.2, 1.3, 2.0, "#c8b0a4")):
            bx(b, x0, x1, y0, y1, cz + z0, cz + z1, c)
    # ---- the stables: four great arches under the terrace's edge, the
    # terrace carried on over them
    x0, x1, z0, z1 = STABLE
    for piece in carve(rect(x0, x1, z0, z1), []):
        slab(b, piece, UP, 1.5, "#e8c89c", studs=True)
    arcade(b, "x", z1 - 0.7, x0 + 0.65, x1 - 0.65, 4, 0.0, 6.4, 9.6, UP - 1.5, "rose", w=1.5, t=1.4, shaft=ROSE_PALE, rnd=False)
    bx(b, x1 - 1.2, x1, 0.0, UP - 1.5, z0, z1 - 1.4, ROSE)
    band(b, "z+", z1, x0, x1, UP - 1.4, UP - 0.1, WHITE, 0.3)
    balustrade(b, "x", z1 - 0.5, x0, x1 - 0.2, UP)
    balustrade(b, "z", x1 - 0.4, z0, z1 - 0.8, UP)
    tiled(b, rect(VAULT_ST[1] + 0.3, x1 - 1.2, z0, z1 - 1.5), 0.0, "#d8a868", "rangmahal_straw", 7.0)
    ribbed(b, rect(x0, x1 - 1.2, z0, z1 - 1.4), UP - 1.5, 9.6, "#f0c8a0", "rangmahal_rosette", ROSE_DEEP, 0.7, 0.9)
    for k in range(5):
        panel(b, "z+", z0, x0 + 4.0 + k * 7.7, 5.4, 6.4, 7.0, "#fff0dc", ("rangmahal_grove", "rangmahal_niche")[k % 2], 0.1)
    for z in (-31.0, -25.0):
        panel(b, "x-", x1 - 1.2, z, 5.4, 5.0, 7.0, "#fff0dc", "rangmahal_grove", 0.1)
    # the well of the vaults' stair, its rail
    vx0, vx1, vz0, vz1 = PX + 1.6, VAULT_ST[1], VAULT_ST[2], VAULT_ST[3]
    for z in (vz0 - 0.9, vz1 + 0.9):
        balustrade(b, "x", z, PX + 0.1, vx1, 0.0, ROSE_PALE)
    balustrade(b, "z", vx0 - 0.4, vz0 - 0.6, vz1 + 0.6, 0.0, ROSE_PALE)
    # hay, sugar cane, the trough, saddle cloths on their rail
    for k, (x, z, w_) in enumerate(((86.0, -33.6, 4.0), (89.6, -34.0, 3.0), (87.6, -33.8, 3.4))):
        b.box([x, 1.2 if k < 2 else 3.4, z], [w_, 2.4 if k < 2 else 2.0, 3.4], "#e8c04a", studs=True)
    for k in range(3):
        b.box([102.0, 5.0, -33.0 + k * 3.6], [0.5, 4.6, 3.0], SIX[(k * 2 + 1) % 6], decal="rangmahal_jhul")
    _retaining(b, x1, 107.4)
    _retaining(b, 116.6, 123.6)
    treads(b, "z", -17.0, PZ0, 108.0, 116.0, 0.0, UP, "#f8d2a4", base=0.0, rise=1.5, nose=WHITE)
    for x in (107.5, 116.5):
        for k in range(8):
            z1_, z0_ = -17.0 - 2.375 * k, -17.0 - 2.375 * (k + 1)
            bx(b, x - 0.5, x + 0.5, 0.0, 1.5 * (k + 1) + 2.4, z0_, z1_, ROSE)
            bx(b, x - 0.62, x + 0.62, 1.5 * (k + 1) + 2.4, 1.5 * (k + 1) + 2.7, z0_, z1_, WHITE)
    # ---- Hathi Pol, the Elephant Gate
    gx, cz = 124.0, 10.0
    for s in (-1.0, 1.0):
        z = cz + s * 13.0
        b.cyl([gx - 2.0, 13.0, z], [12.0, 26.0, 12.0], ROSE)
        for y in (0.7, 9.0, 18.0, 25.6):
            b.cyl([gx - 2.0, y, z], [12.5 if y > 1 else 13.2, 1.0 if y > 1 else 1.4, 12.5 if y > 1 else 13.2], WHITE if y > 1 else ROSE_DEEP)
        chhatri(b, gx - 1.8, z, 26.1, 9.0, 7.0, style="rose")
        panel(b, "x-", gx - 6.2, cz + s * 13.0, 5.6, 5.2, 6.0, ROSE, "rangmahal_niche", 0.5)
        panel(b, "x-", gx - 6.2, cz + s * 13.0, 13.6, 4.6, 6.4, ROSE, "rangmahal_vase", 0.5)
    bx(b, gx - 5.0, gx + 6.0, 16.6, 24.0, cz - 8.4, cz + 8.4, ROSE)
    for s in (-1.0, 1.0):
        lo, hi = sorted((cz + s * 6.4, cz + s * 8.4))
        bx(b, gx - 5.0, gx + 0.2, 0.0, 16.6, lo, hi, ROSE_PALE)
    cusp(b, "z", gx - 3.6, 2.8, cz - 6.4, cz + 6.4, 9.6, 16.6, "rose")
    panel(b, "x-", gx - 0.0, cz - 3.2, 8.3, 6.4, 16.6, WOOD, "rangmahal_door", 0.8, collide=True)
    panel(b, "x-", gx - 0.0, cz + 3.2, 8.3, 6.4, 16.6, WOOD, "rangmahal_door", 0.8, collide=True)
    for k in range(3):
        for j in range(4):
            b.cone([gx - 1.3, 9.0 + k * 2.2, cz - 4.8 + j * 3.2], [0.7, 1.0, 0.7], GOLD, material="metal", r=[0.0, 0.0, math.pi / 2.0],
                   collide=False)
    # the drum gallery over the arch
    arcade(b, "z", gx - 4.4, cz - 7.6, cz + 7.6, 5, 24.0, 28.2, 30.2, 31.4, "pale", w=0.8, t=0.8, rnd=False, frieze="")
    bx(b, gx - 5.6, gx + 6.0, 31.4, 32.0, cz - 9.0, cz + 9.0, WHITE)
    crest(b, "z", gx - 5.2, cz - 9.0, cz + 9.0, 32.0, 2.4)
    for z in (cz - 6.0, cz, cz + 6.0):
        chhatri(b, gx + 0.6, z, 32.0, 3.3, 4.4, onion=True, posts=0.4)
    eave(b, "x-", gx - 5.0, cz - 8.4, cz + 8.4, 22.4, 2.4, 1.0, brackets=4.0)
    for s in (-1.0, 1.0):
        panel(b, "x-", gx - 5.0, cz + s * 4.2, 19.6, 6.8, 3.6, "#f8dcb0", "rangmahal_procession", 0.1)
    # ---- the elephants themselves are the script's: here is their bulk
    for x, z, yaw, k in ELEPHANTS:
        along_x = abs(math.sin(yaw)) > 0.5
        w_, d_ = (9.6, 4.6) if along_x else (4.6, 9.6)
        b.box([x, 4.9, z], [w_, 9.8, d_], "#8d8f9c", alpha=0.0)
    # the mounting block, and the painter's steps beside the second one
    bx(b, 80.0, 84.0, 0.0, 5.0, 19.0, 26.0, WHITE)
    for f, at, u, w_ in (("x-", 80.0, 22.5, 7.0), ("x+", 84.0, 22.5, 7.0), ("z-", 19.0, 82.0, 4.0)):
        panel(b, f, at, u, 4.3, w_, 1.2, WHITE, "rangmahal_procession", 0.08)
        panel(b, f, at, u, 1.9, w_ - 0.6, 3.2, ROSE, "rangmahal_niche" if w_ < 5 else "rangmahal_blind", 0.08)
    treads(b, "z", 34.0, 26.0, 80.0, 84.0, 0.0, 5.0, "#f8d2a4", base=0.0, rise=1.3, nose=CRIMSON)
    for z in (19.3, 25.7):
        b.box([80.4, 7.6, z], [0.5, 5.2, 0.5], GOLD, material="metal")
        b.box([83.6, 7.6, z], [0.5, 5.2, 0.5], GOLD, material="metal")
    b.box([82.0, 10.4, 22.5], [5.0, 0.4, 7.8], SIX[1])
    b.box([82.0, 10.8, 22.5], [4.0, 0.4, 6.6], GOLD, material="metal")
    for k in range(3):
        bx(b, 103.6, 106.4, 1.5 * k, 1.5 * (k + 1), 26.0, 30.0 - k * 1.2, WOOD if k % 2 else "#a06a3c")
    for k in range(4):
        b.cyl([107.6, 0.5, 25.4 + k * 1.5], [1.2, 1.0, 1.2], SIX[(k + 2) % 6])
    # ---- the motor house
    x0, x1, z0, z1 = MOTOR
    w = Walls(WHITE, WHITE)
    w.add("z", x0 + 0.5, z0, z1, 0.0, 12.0, SANDSTONE, [_d(44.4, 52.4, 0.0, 9.6), _d(54.6, 62.6, 0.0, 9.6)], t=1.0, floor=0.0, out=-1)
    w.add("z", x1 - 0.5, z0, z1, 0.0, 12.0, SANDSTONE, [(49.0, 58.0, 4.0, 9.0, "jali_rose")], t=1.0, floor=0.0)
    w.add("x", z0 + 0.5, x0 + 1.0, x1 - 1.0, 0.0, 12.0, SANDSTONE, [_d(110.0, 116.0, 0.0, 8.6), (97.0, 103.0, 4.0, 9.0, "jali_rose")], t=1.0,
          floor=0.0, out=-1)
    w.add("x", z1 - 0.5, x0 + 1.0, x1 - 1.0, 0.0, 12.0, SANDSTONE, [(97.0, 103.0, 4.0, 9.0, "jali_rose"), (108.0, 114.0, 4.0, 9.0, "jali_rose")],
          t=1.0, floor=0.0)
    w.build(b)
    _stonework(b, w)
    slab(b, rect(x0, x1, z0, z1), 12.8, 0.8, "#e8b48c", studs=True)
    for axis, at, lo, hi in (("z", x0 + 0.4, z0, z1), ("z", x1 - 0.4, z0, z1), ("x", z0 + 0.4, x0 + 0.8, x1 - 0.8), ("x", z1 - 0.4, x0 + 0.8, x1 - 0.8)):
        parapet(b, axis, at, lo, hi, 12.8, SANDSTONE, 2.0)
    for f, at, lo, hi in (("x-", x0, z0, z1), ("z-", z0, x0, x1), ("z+", z1, x0, x1)):
        dress(b, w, f, at, lo, hi, 0.0, 12.0, SANDSTONE, 5.6, 3.6, 5.6)
        eave(b, f, at, lo, hi, 10.8, 2.2, 0.9, brackets=5.0)
    tiled(b, rect(x0 + 1.0, x1 - 1.0, z0 + 1.0, z1 - 1.0), 0.0, "#f7ece2", "rangmahal_check", 7.0)
    covering(b, rect(96.0, 117.0, 48.0, 59.0), 0.05, CRIMSON)
    # (the car's own bulk, too: the script draws it)
    b.box([106.6, 2.4, 53.5], [17.0, 4.6, 6.0], "#c8ccd4", alpha=0.0)
    stamp(b, fx.counter(9.0, 2.8, "#6a4a30", "#8a5a3a", "#a0703c"), 104.0, z1 - 2.6, 0.0, 2)
    for k, (x, c) in enumerate(((92.6, SIX[0]), (94.6, SIX[4]))):
        b.cyl([x, 1.4, z1 - 2.6], [1.7, 2.8, 1.7], c, material="metal")
    for k in range(3):
        b.cyl([118.4, 0.5 + k * 0.96, 45.0], [3.6, 0.9, 3.6], "#2a2a30")
    panel(b, "x-", x1 - 1.0, 45.6, 7.6, 4.6, 6.0, "#ffffff", "rangmahal_swan", 0.1)
    # ---- colour carts, tubs, palms
    for x, z, k in ((80.0, -14.0, 1), (97.0, 6.0, 0), (84.0, 40.0, 3)):
        b.box([x, 2.0, z], [5.0, 0.5, 3.6], WOOD)
        for dz in (-2.0, 2.0):
            b.cyl([x, 1.5, z + dz], [3.0, 0.4, 3.0], WOOD_DARK, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
            b.cyl([x, 1.5, z + dz], [0.8, 0.6, 0.8], GOLD, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        b.box([x, 1.0, z], [4.4, 2.0, 3.8], WOOD, alpha=0.0)
        for j in range(3):
            b.cone([x - 1.6 + j * 1.6, 3.2, z], [1.9, 1.9, 1.9], SIX[(k + j * 2) % 6])
        b.box([x + 3.2, 2.0, z], [1.6, 0.3, 0.3], WOOD, collide=False)
    for x, z, k in ((68.0, 13.6, 1.0), (120.0, 36.0, 1.25), (86.0, 72.0, 1.3), (118.0, 72.0, 1.2), (67.6, 34.0, 1.1)):
        palm(b, x, z, 0.0, k)
    bed(b, 66.0, 80.0, 68.6, 73.4, 0.0, [SIX[1], SIX[0], WHITE, SIX[3]], 1.2)
    bed(b, 92.0, 112.0, 68.6, 73.4, 0.0, [SIX[5], SIX[2], SIX[1], SIX[4], SIX[0]], 1.2)


def _observatory(b: ArenaArea) -> None:
    """The garden's north-east: the Stair of the Sun -- a stair to nowhere
    whose edge throws the hour on two marble arcs -- the sunken bowl of the
    sky, a dial you can walk on."""
    y, c = UP, "#ffd45c"
    # ---- the gnomon: a flight between two walls, due north
    x0, x1 = 88.0, 95.0
    z0, z1, h = -52.0, -82.0, 21.0
    n = 14
    treads(b, "z", z0, z1, x0 + 0.9, x1 - 0.9, y, y + h, WHITE, base=y - 0.1, rise=1.5, nose=CRIMSON)
    bx(b, x0, x1, y - 0.1, y + h, z1 - 6.6, z1, c)
    for x in (x0, x1 - 0.9):
        for k in range(n):
            a = z0 + (z1 - z0) * k / n
            e = z0 + (z1 - z0) * (k + 1) / n
            top = y + h * (k + 1) / n + 2.4
            bx(b, x, x + 0.9, y - 0.1, top, e, a, c)
            bx(b, x - 0.1, x + 1.0, top, top + 0.25, e, a, WHITE)
    # arched windows through the wall, painted
    for f, at in (("x-", x0), ("x+", x1)):
        for z, yy, w_, hh in ((-64.0, y + 3.0, 4.0, 5.0), (-71.0, y + 5.4, 4.6, 9.0), (-79.0, y + 7.0, 5.4, 12.0)):
            panel(b, f, at, z, yy, w_, hh, c, "rangmahal_niche", 0.08)
    for x in (x0 + 0.3, x1 - 0.3):
        balustrade(b, "z", x, z1 - 6.4, z1, y + h)
    balustrade(b, "x", z1 - 6.3, x0 + 0.6, x1 - 0.6, y + h)
    chhatri(b, (x0 + x1) / 2.0, z1 - 3.4, y + h, 6.0, 7.0, WHITE, c, CRIMSON, posts=0.5)
    # ---- the arcs, west and east: a quarter of a wheel each, in steps, the
    # hours marked on them
    for s in (-1.0, 1.0):
        base = x0 if s < 0 else x1
        for k in range(8):
            a = math.pi / 2.0 * (k + 0.5) / 8.0
            x = base + s * (2.2 + 15.0 * math.sin(a))
            top = y + 0.8 + 13.0 * (1.0 - math.cos(a))
            wide = 15.0 * (math.sin(math.pi / 2.0 * (k + 1) / 8.0) - math.sin(math.pi / 2.0 * k / 8.0)) + 0.05
            bx(b, x - wide / 2.0, x + wide / 2.0, y - 0.1, top, -70.5, -64.5, WHITE)
            panel(b, "z+", -64.5, x, top - 0.5, wide - 0.04, 0.9, CRIMSON if k % 2 else c, "", 0.08)
    for s in (-1.0, 1.0):
        base = x0 if s < 0 else x1
        panel(b, "z+", -64.42, base + s * 7.0, y + 0.45, 9.6, 0.8, WHITE, "rangmahal_hours", 0.06)
    # ---- the bowl of the sky: a square pit in steps, marble leaves in it
    # with the heavens cut on them (you can walk down into it)
    cx, cz = 108.0, -108.0
    for k in range(4):
        r = 11.0 - k * 2.2
        ring = carve(rect(cx - r, cx + r, cz - r, cz + r), [rect(cx - r + 2.2, cx + r - 2.2, cz - r + 2.2, cz + r - 2.2)])
        for piece in ring:
            slab(b, piece, y + 3.6 - 1.2 * k, 3.7 - 1.2 * k, (WHITE, c)[k % 2])
    for dx, dz in ((-1.0, 0.0), (1.0, 0.0), (0.0, -1.0), (0.0, 1.0)):
        b.box([cx + dx * 8.0, y + 4.8, cz + dz * 8.0], [0.5 if dz else 2.0, 2.4, 0.5 if dx else 2.0], GOLD, material="metal")
    b.box([cx, y + 0.1, cz], [4.4, 0.3, 4.4], INDIGO, decal="rangmahal_night")["dw"] = 1
    for k in range(3):
        bx(b, cx - 3.0, cx + 3.0, y, y + 1.2 * (k + 1), cz + 11.0 + 1.6 * (2 - k), cz + 11.0 + 1.6 * (3 - k), MARBLE_WARM)
    # ---- the great ring dial on its stand, and a dial underfoot
    bx(b, 71.0, 79.0, y, y + 1.2, -110.0, -102.0, c)
    bx(b, 71.4, 78.6, y + 1.2, y + 1.5, -109.6, -102.4, WHITE)
    for z in (-108.8, -103.2):
        b.box([75.0, y + 5.4, z], [1.4, 8.0, 1.0], ROSE)
    for k, (w_, d_) in enumerate(((13.0, 13.0), (10.0, 10.0), (6.4, 6.4))):
        b.cyl([110.0, y + 0.15 + k * 0.3, -56.0], [w_, 0.3 + k * 0.6, d_], (c, WHITE, CRIMSON)[k])
    b.box([110.0, y + 2.6, -56.0], [0.4, 3.0, 2.4], GOLD, material="metal")
    for x, z, sc in ((70.0, -48.0, 0.9), (118.0, -44.0, 1.0), (70.0, -122.0, 1.1), (118.0, -124.0, 1.0), (70.0, -88.0, 1.0)):
        cypress(b, x, z, y, 1.4 * sc)
    tiled(b, rect(60.0, 84.0, -73.0, -67.5), y, MARBLE_WARM, "rangmahal_check", 6.0)


def _rose_garden(b: ArenaArea) -> None:
    """The garden's north-west: roses in rows for the stills below, the
    laundry's lines and its tank, a summer house."""
    y = UP
    tiled(b, rect(-84.0, -60.0, -73.0, -67.5), y, MARBLE_WARM, "rangmahal_check", 6.0)
    for k in range(6):
        z = -122.0 + k * 7.0
        for x0, x1 in ((-120.0, -102.0), (-96.0, -78.0)):
            bx(b, x0, x1, y, y + 0.7, z, z + 2.8, "#9a5a34")
            bx(b, x0 + 0.3, x1 - 0.3, y + 0.7, y + 2.0, z + 0.4, z + 2.4, LEAF_DARK)
            n = 6
            for j in range(n):
                x = x0 + 1.6 + (x1 - x0 - 3.2) * j / (n - 1)
                b.box([x, y + 2.35, z + 1.4 + (0.3 if j % 2 else -0.3)], [1.5, 0.9, 1.5], ("#ff4f86", "#ff9ab8", CRIMSON)[(j + k) % 3], studs=True)
    # baskets of petals on their way to the chute, a hand cart
    for x, z in ((-74.0, -118.0), (-72.0, -114.6), (-75.0, -111.0)):
        b.cyl([x, y + 0.9, z], [2.6, 1.8, 2.6], "#c8964e")
        b.cone([x, y + 2.3, z], [2.3, 1.2, 2.3], "#ff5a90", collide=False)
    # ---- the drying ground: posts for the lines, the marble wash tank
    for x in (-116.0, -100.0, -84.0):
        for z in (-62.0, -50.0):
            b.box([x, y + 4.2, z], [0.6, 8.4, 0.6], WOOD)
        b.box([x, y + 8.6, -56.0], [0.5, 0.5, 13.4], WOOD_DARK)
    bx(b, -78.0, -68.0, y, y + 1.4, -62.0, -52.0, WHITE)
    bx(b, -77.2, -68.8, y + 1.4, y + 1.44, -61.2, -52.8, "#dff4ff", collide=False)
    for x in (-79.4, -66.6):
        b.cyl([x, y + 0.9, -57.0], [1.9, 1.8, 1.9], COPPER, material="metal")
    # ---- the summer house in the far corner
    chhatri(b, -110.0, -80.0, y, 10.0, 8.4, style="pale", base=1.0)
    for dx, dz in ((-7.6, 0.0), (7.6, 0.0)):
        pot(b, -110.0 + dx, -80.0 + dz, y, SIX[1], 1.1)
    for x, z in ((-121.0, -44.0), (-66.0, -46.0), (-121.0, -72.0), (-64.0, -126.0)):
        cypress(b, x, z, y, 1.4)
    tree(b, -92.0, -82.0, y, 1.1, "#ff9ab8")


# ================================================================== rooms
def coat(b: ArenaArea, w: Walls, r: Rect, y0: float, y1: float, wall: str, dado: str = "", floor: Sequence[Any] = (),
         ceil: Sequence[Any] = (), skip: Sequence[Rect] = (), over: Sequence[Rect] = (), dado_h: float = 3.2, line: str = GOLD,
         top: str = "", sides: Sequence[str] = ("x-", "x+", "z-", "z+")) -> None:
    """Dress a room's inside: its walls painted round their openings, a dado
    and a gold line, a painted band under the ceiling, a floor and a ceiling
    in squares (colour, decal, how big a square; ``skip`` / ``over`` are the
    holes in them)."""
    from ..prop_panic.rooms import interior, openings
    holes = w.holes_for(r, y0, y1)
    interior(b, r, y0, y1, wall, holes=holes, sides=list(sides))
    x0, x1, z0, z1 = r
    for side in sides:
        axis = "z" if side[0] == "x" else "x"
        face = {"x-": x0, "x+": x1, "z-": z0, "z+": z1}[side]
        sg = 1.0 if side[1] == "-" else -1.0
        lo, hi = (z0, z1) if axis == "z" else (x0 + 0.1, x1 - 0.1)
        gaps = [(a - 0.5, c + 0.5, y0 - 1.0, y1 + 1.0) for a, c, bottom, tp in holes.get(side, ()) if bottom < y0 + dado_h + 0.3]
        if dado:
            openings(b, axis, face + sg * 0.09, 0.08, lo, hi, y0, y0 + dado_h, dado, gaps, collide=False)
            openings(b, axis, face + sg * 0.09, 0.1, lo, hi, y0 + dado_h, y0 + dado_h + 0.22, line, gaps, collide=False)
        if top:
            m = max(1, int(round((hi - lo) / 11.0)))
            facing = {"x-": "x+", "x+": "x-", "z-": "z+", "z+": "z-"}[side]
            for k in range(m):
                panel(b, facing, face + sg * 0.05, lo + (hi - lo) * (k + 0.5) / m, y1 - 0.95, (hi - lo) / m, 1.5, WHITE, top, 0.07)
    if floor:
        colour, decal, size = floor
        for piece in carve(r, list(skip)) if skip else [r]:
            tiled(b, piece, y0, colour, decal, size)
    if ceil:
        colour, decal, size = ceil
        for piece in carve(r, list(over)) if over else [r]:
            nx = max(1, int(math.ceil((piece[1] - piece[0]) / size - 1e-6)))
            nz = max(1, int(math.ceil((piece[3] - piece[2]) / size - 1e-6)))
            for i in range(nx):
                for j in range(nz):
                    a0, a1 = piece[0] + (piece[1] - piece[0]) * i / nx, piece[0] + (piece[1] - piece[0]) * (i + 1) / nx
                    c0, c1 = piece[2] + (piece[3] - piece[2]) * j / nz, piece[2] + (piece[3] - piece[2]) * (j + 1) / nz
                    bx(b, a0, a1, y1 - 0.05, y1, c0, c1, colour, collide=False, decal=decal)["dw"] = 1


def picture(b: ArenaArea, facing: str, at: float, u: float, y: float, w: float, h: float, decal: str, frame: str = GOLD) -> None:
    panel(b, facing, at, u, y, w + 0.7, h + 0.7, frame, "", 0.18, material="metal")
    sg = 1.0 if facing[1] == "+" else -1.0
    panel(b, facing, at + sg * 0.18, u, y, w, h, WHITE, decal, 0.05)


def divan(w: float, d: float, cloth: str, bolster: str, base: str = GOLD) -> List[Any]:
    """A low seat with bolsters, its back to -z."""
    return [B(0, 0, 0, w, 0.7, d, base), B(0, 0.7, 0, w - 0.3, 0.7, d - 0.3, cloth, dec="rangmahal_bandhani", wrap=True),
            R(-w / 2.0 + 0.7, 1.4, 0, 1.0, 1.1, d - 0.7, bolster), R(w / 2.0 - 0.7, 1.4, 0, 1.0, 1.1, d - 0.7, bolster),
            R(0, 1.4, -d / 2.0 + 0.6, w - 2.8, 1.3, 0.9, bolster)]


def lustre(b: ArenaArea, x: float, y: float, z: float, drop: float, s: float = 1.0, glow: str = LAMP) -> None:
    """A Belgian chandelier, much too big: three rings of lamps on a chain
    from the ceiling at ``y``."""
    b.box([x, y - drop / 2.0, z], [0.16, drop, 0.16], GOLD, material="metal", collide=False)
    for k, (r, dy) in enumerate(((2.6, 0.0), (1.8, 1.5), (1.0, 2.8))):
        yy = y - drop + dy * s
        b.add("torus", [x, yy, z], [2.5 * r * s, 1.6 * s, 2.5 * r * s], GOLD, material="metal", collide=False)
        n = 8 - 2 * k
        for j in range(n):
            a = 2 * math.pi * j / n
            b.box([x + math.cos(a) * r * s * 0.94, yy + 0.45 * s, z + math.sin(a) * r * s * 0.94], [0.34 * s, 0.7 * s, 0.34 * s], glow,
                  material="neon", collide=False)
    b.add("gem", [x, y - drop - 0.9 * s, z], [1.6 * s, 1.8 * s, 1.6 * s], "#dff2ff", material="glass", alpha=0.7, collide=False)


def _rooms(b: ArenaArea, w: Walls) -> List[Tuple[float, float, float]]:
    """Every room of the palace, painted and furnished.  Gives back the
    wicks of the oil lamps, for their flames."""
    wicks: List[Tuple[float, float, float]] = []
    g, u = GF, F1
    ix, wx0 = PX - T, WX + H               # the wings' inner faces: |x| 42.4..63
    s0, s1 = SZ + H, PZ1 - T               # the south wing's: z 36.4..57
    st = (rect(BLUE_ST[0], BLUE_ST[1], BLUE_ST[2], -15.0),)
    # ---------------------------------------------------- the ground floor
    kitchen = rect(-ix, -wx0, 8.4, SZ - H)
    coat(b, w, kitchen, g, C0, "#ffdf9a", TEAL, (MARBLE_WARM, "rangmahal_check", 7.0), ("#fff0d0", "rangmahal_rosette", 10.0))
    x0 = kitchen[0]
    b.box([x0 + 1.7, g + 1.5, 15.6], [3.4, 3.0, 12.4], "#c8643a", decal="bricks")["dw"] = 1
    b.box([x0 + 1.7, g + 3.1, 15.6], [3.7, 0.3, 12.8], ROSE_DEEP)
    for z in (11.4, 15.6, 19.8):
        b.cyl([x0 + 1.8, g + 3.6, z], [3.2, 0.9, 3.2], "#4a4a52", material="metal")
        b.box([x0 + 3.45, g + 1.0, z], [0.1, 1.3, 1.6], "#ff8a2a", material="neon", collide=False)
    b.box([-53.6, g + 1.5, 15.4], [3.2, 3.0, 9.0], WHITE, decal="rangmahal_pierced")
    b.box([-53.6, g + 3.1, 15.4], [3.8, 0.24, 9.6], MARBLE)
    for k, z in enumerate((12.0, 15.0, 18.0)):
        c = ("#ffb01c", "#ff8a1a", "#ffd86a")[k]
        b.cyl([-53.6, g + 3.36, z], [2.6, 0.24, 2.6], BRASS, material="metal")
        for j, (r_, yy) in enumerate(((0.85, 0.35), (0.45, 1.0), (0.0, 1.6))):
            for i in range(4 if r_ > 0.5 else (3 if r_ else 1)):
                a = i * 2 * math.pi / (4 if r_ > 0.5 else 3) + j
                b.sphere([-53.6 + math.cos(a) * r_, g + 3.4 + yy, z + math.sin(a) * r_], [0.95, 0.9, 0.95], c, collide=False)
    stamp(b, fx.shelf_unit(5.4, 3, 1.8, "#a86a3a", metal=False), -45.6, 9.4, g, 0)
    for k in range(8):
        b.cyl([-47.4 + (k % 4) * 1.2, g + 0.3 + 3.4 * (k // 4) + 0.7, 9.4], [0.9, 1.4, 0.9], SIX[(k * 5 + 2) % 6])
    for z, c in ((32.0, BRASS), (34.0, COPPER)):
        b.cyl([x0 + 1.4, g + 1.2, z], [2.2, 2.4, 2.2], c, material="metal")
    b.box([-56.4, g + 1.1, 33.6], [6.0, 2.2, 3.0], "#e8d4a8")
    for k in range(3):
        b.box([-58.2 + k * 1.8, g + 2.5, 33.6], [1.5, 0.6, 2.2], (WHITE, "#ffd21c", "#ffb8c8")[k], studs=True)
    # ---- the Tulsi Porch: the holy basil on its painted pedestal
    porch = rect(-ix, -wx0, -7.6, 7.6)
    coat(b, w, porch, g, C0, ROSE, ROSE_DEEP, ("#f6f8fc", "rangmahal_star", 7.6), ("#fff0d0", "rangmahal_rosette", 10.4), top="rangmahal_frieze")
    bx(b, -54.6, -51.4, g, g + 0.6, -1.6, 1.6, WHITE)
    b.box([-53.0, g + 2.2, 0.0], [2.2, 3.2, 2.2], SIX[4], decal="rangmahal_vase")["dw"] = 1
    b.box([-53.0, g + 3.95, 0.0], [2.8, 0.4, 2.8], GOLD, material="metal")
    for w_, yy in ((2.0, 4.8), (2.6, 5.8), (1.7, 6.8)):
        b.box([-53.0, g + yy, 0.0], [w_, 1.2, w_], LEAF, studs=True)
    # ---- the robing room: everybody's best whites, for now
    robing = rect(-ix, -wx0, PZ0 + T, -8.4)
    coat(b, w, robing, g, C0, "#dff0fa", "#7cc0ea", ("#f6f8fc", "rangmahal_tile", 7.0), ("#ffffff", "rangmahal_rosette", 10.0), skip=st)
    balustrade(b, "z", BLUE_ST[1] + 0.35, BLUE_ST[2], -14.6, g)
    balustrade(b, "x", -14.7, BLUE_ST[0], BLUE_ST[1] + 0.05, g)
    for z0_, z1_ in ((-34.4, -24.0),):
        for z in (z0_, (z0_ + z1_) / 2.0, z1_):
            b.box([-44.0, g + 3.4, z], [0.3, 6.8, 0.3], GOLD, material="metal")
        b.box([-44.0, g + 6.7, (z0_ + z1_) / 2.0], [0.24, 0.24, z1_ - z0_], GOLD, material="metal")
        for k in range(9):
            b.box([-44.0, g + 4.5, z0_ + 0.8 + k * 1.1], [1.9, 4.0, 0.72], WHITE if k != 5 else "#fff8d8")
    b.box([-58.4, g + 1.1, -10.4], [7.6, 2.2, 3.0], WOOD, decal="rangmahal_door")
    b.box([-58.4, g + 2.3, -10.4], [8.0, 0.24, 3.4], GOLD, material="metal")
    for k in range(6):
        b.cyl([-61.4 + k * 1.2, g + 2.85, -10.8], [1.0, 0.86, 1.0], SIX[k])
    panel(b, "z-", -8.4, -58.6, g + 6.4, 5.0, 7.4, "#cfe4f4", "mirror", 0.12)
    # ---- the Hall of Mirrors
    mirrors = rect(-MX + H, -DX - H, s0, s1)
    coat(b, w, mirrors, g, C0, "#e8d8b8", "", (MARBLE, "rangmahal_inlay", 7.0), ("#2a3f86", "rangmahal_mirrorstar", 7.0))
    holes = w.holes_for(mirrors, g, C0)
    for side, facing in (("x-", "x+"), ("x+", "x-"), ("z-", "z+"), ("z+", "z-")):
        at = {"x-": mirrors[0], "x+": mirrors[1], "z-": mirrors[2], "z+": mirrors[3]}[side]
        lo, hi = (mirrors[2], mirrors[3]) if side[0] == "x" else (mirrors[0], mirrors[1])
        for a, c in _free(lo + 0.2, hi - 0.2, [(h[0], h[1]) for h in holes.get(side, ())], 0.6):
            n = max(1, int(round((c - a) / 4.0)))
            for k in range(n):
                for j in range(3):
                    panel(b, facing, at + (0.05 if facing[1] == "+" else -0.05), a + (c - a) * (k + 0.5) / n, g + 2.1 + j * 4.1, (c - a) / n - 0.16, 3.94,
                          WHITE, "rangmahal_mirror", 0.08)
    for x in (-37.6, -26.4):
        for z in (42.6, 51.4):
            b.box([x, g + 0.4, z], [2.9, 0.8, 2.9], WHITE)
            b.box([x, g + 6.2, z], [2.1, 10.8, 2.1], WHITE, decal="rangmahal_mirror")["dw"] = 1
            b.box([x, g + 11.95, z], [2.9, 0.7, 2.9], GOLD, material="metal")
    lustre(b, -32.0, C0, 47.0, 5.0, 1.0, "#fff2c8")
    b.cyl([-32.0, g + 0.4, 47.0], [5.6, 0.8, 5.6], WHITE)
    b.cyl([-32.0, g + 0.84, 47.0], [4.8, 0.1, 4.8], WATER, collide=False)
    for x, z in ((-42.4, 38.2), (-21.8, 46.0), (-42.4, 55.6), (-21.8, 55.6)):
        b.cyl([x, g + 1.9, z], [0.8, 3.8, 0.8], GOLD, material="metal")
        b.cyl([x, g + 3.95, z], [1.8, 0.3, 1.8], GOLD, material="metal")
        wicks += [(x + dx, g + 4.5, z + dz) for dx, dz in ((-0.5, 0.0), (0.5, 0.0), (0.0, 0.5))]
        for dx, dz in ((-0.5, 0.0), (0.5, 0.0), (0.0, 0.5)):
            b.cyl([x + dx, g + 4.25, z + dz], [0.24, 0.4, 0.24], WHITE, collide=False)
    _durbar(b, w, wicks)
    # ---- the portrait gallery
    r = rect(DX + H, MX - H, s0, s1)
    coat(b, w, r, g, C0, "#a02238", MAROON, ("#e8c890", "rangmahal_star", 7.0), ("#fff0d0", "rangmahal_rosette", 11.0), top="rangmahal_procession")
    picture(b, "z-", s1, 32.0, g + 6.4, 4.6, 6.0, "rangmahal_stern")
    picture(b, "z-", s1, 22.0, g + 6.4, 1.9, 2.6, "rangmahal_queen")
    picture(b, "z+", s0, 25.0, g + 6.4, 4.4, 5.8, "rangmahal_king")
    picture(b, "z+", s0, 39.8, g + 6.4, 4.4, 5.8, "rangmahal_grandfather")
    picture(b, "x-", r[1], 41.0, g + 6.4, 4.4, 5.8, "rangmahal_queen")
    picture(b, "x-", r[1], 54.0, g + 6.4, 4.4, 5.8, "rangmahal_peacock")
    picture(b, "x+", r[0], 39.8, g + 6.4, 4.4, 5.8, "rangmahal_queen")
    picture(b, "x+", r[0], 54.0, g + 6.4, 4.4, 5.8, "rangmahal_king")
    for x, c in ((27.0, "#e8e4dc"), (37.0, "#d8b86a")):
        b.box([x, g + 1.7, 47.0], [2.4, 3.4, 2.4], WHITE)
        b.box([x, g + 4.4, 47.0], [1.7, 2.0, 1.2], c)
        b.box([x, g + 6.1, 47.0], [1.3, 1.4, 1.3], c)
        b.box([x, g + 7.0, 47.0], [1.8, 0.7, 1.8], c)
    stamp(b, divan(7.0, 3.2, CRIMSON, SIX[2]), 32.0, 47.0, g)
    # ---- the treasury
    r = rect(wx0, ix, 8.4, SZ - H)
    coat(b, w, r, g, C0, TEAL_DARK, MAROON, ("#f6f8fc", "rangmahal_star", 7.0), ("#1d3f8f", "rangmahal_night", 10.4), top="rangmahal_frieze")
    for x, z, k in ((60.6, 14.0, 0), (60.6, 20.6, 1), (60.6, 27.2, 2)):
        stamp(b, [B(0, 0, 0, 4.4, 2.2, 2.6, WOOD, dec="rangmahal_door"), B(0, 2.2, -1.1, 4.4, 2.0, 0.5, WOOD_DARK), B(0, 1.9, 0, 3.9, 0.8, 2.0, GOLD, m="metal")],
              x, z, g, 3)
        b.add("gem", [x - 0.3, g + 3.1, z + 0.7], [0.9, 0.9, 0.9], SIX[(k * 2 + 1) % 6], material="glass", alpha=0.9, collide=False)
    for z, thing in ((13.6, 0), (22.0, 1), (30.4, 2)):
        stamp(b, fx.display_case(3.6, 3.0, 3.0), 52.0, z, g, 1)
        if thing == 0:
            b.cyl([52.0, g + 3.6, z], [1.4, 0.9, 1.4], GOLD, material="metal", collide=False)
            b.add("spikecrown", [52.0, g + 4.3, z], [1.5, 0.9, 1.5], GOLD, material="metal", collide=False)
        elif thing == 1:
            b.box([52.0, g + 3.2, z], [2.0, 0.3, 1.4], WHITE, collide=False, decal=_sign("OUT FOR|CLEANING|1907", "#fffaf0", "#6e1626", 1.4))["dw"] = 1
        else:
            b.box([52.0, g + 3.5, z], [0.3, 0.4, 2.4], "#dfe4ee", material="metal", collide=False)
            b.box([52.0, g + 3.5, z - 0.9], [1.2, 0.4, 0.3], GOLD, material="metal", collide=False)
    b.cyl([56.4, g + 3.0, 33.6], [0.5, 6.0, 0.5], GOLD, material="metal")
    b.box([56.4, g + 6.0, 33.6], [5.0, 0.4, 0.4], GOLD, material="metal")
    for sx in (-2.2, 2.2):
        b.box([56.4 + sx, g + 4.6, 33.6], [0.1, 2.6, 0.1], GOLD, collide=False)
        b.cyl([56.4 + sx, g + 3.4, 33.6], [1.8, 0.3, 1.8], GOLD, material="metal")
    # ---- the Tripolia: the way in from the elephants, the palanquin in it
    r = rect(wx0, ix, -7.6, 7.6)
    coat(b, w, r, g, C0, ROSE, ROSE_DEEP, ("#f6f8fc", "rangmahal_star", 7.6), ("#fff0d0", "rangmahal_rosette", 10.4), top="rangmahal_procession")
    b.box([53.0, g + 2.0, 0.0], [5.0, 0.5, 3.4], GOLD, material="metal")
    b.box([53.0, g + 0.9, 0.0], [4.2, 1.8, 2.6], CRIMSON, decal="rangmahal_jhul")["dw"] = 1
    for sx in (-2.3, 2.3):
        for sz in (-1.5, 1.5):
            b.box([53.0 + sx, g + 4.2, sz], [0.3, 4.0, 0.3], GOLD, material="metal")
    b.box([53.0, g + 6.4, 0.0], [5.6, 0.5, 4.0], SIX[1])
    b.box([53.0, g + 6.9, 0.0], [4.0, 0.6, 2.6], GOLD, material="metal")
    b.box([53.0, g + 2.35, 0.0], [12.0, 0.36, 0.36], WOOD_DARK)
    # ---- the map room: the palace itself on the table, in miniature
    r = rect(wx0, ix, PZ0 + T, -8.4)
    coat(b, w, r, g, C0, "#3f8a5a", "#1f5a3a", ("#d8a868", "rangmahal_star", 7.0), ("#1d3f8f", "rangmahal_night", 10.4))
    picture(b, "z-", -8.4, 58.6, g + 6.2, 6.4, 6.4, "rangmahal_kingdom")
    b.box([53.0, g + 1.5, -21.6], [9.0, 3.0, 11.0], WOOD, decal="rangmahal_lace_screen")["dw"] = 1
    b.box([53.0, g + 3.1, -21.6], [9.6, 0.24, 11.6], "#e8d8a8")
    m, mz, my = 53.0, -21.6, g + 3.22
    k = 0.052
    for x0_, x1_, y1_, z0_, z1_, c in ((-64, -36, 24, -36, 58, ROSE), (36, 64, 24, -36, 58, ROSE), (-36, 36, 23, 30, 57, ROSE), (-36, 36, 5, -35, 30, WHITE),
                                       (-64, 64, 9, -90, -36.5, LEAF), (-20, 20, 31, 35, 59, ROSE_PALE), (-66, -43, 40, 34.6, 59.6, ROSE_PALE), (-15, 15, 24, -86, -70, WHITE),
                                       (-90, 90, 2, 60, 100, WATER)):
        bx(b, m + x0_ * k, m + x1_ * k, my, my + y1_ * k, mz + z0_ * k, mz + z1_ * k, c)
    b.add("hemi", [m, my + 1.9, mz + 47 * k], [1.0, 0.6, 1.0], WHITE, collide=False)
    b.add("teardrop", [m - 54 * k, my + 2.5, mz + 47 * k], [0.8, 0.9, 0.8], WHITE, collide=False)
    stamp(b, fx.bookcase(6.0, 8.6, 1.8, WOOD_DARK, seed=5), 61.9, -27.0, g, 3)
    stamp(b, fx.bookcase(6.0, 8.6, 1.8, WOOD_DARK, seed=9), 61.9, -17.0, g, 3)
    b.cyl([45.0, g + 1.0, -32.0], [0.7, 2.0, 0.7], GOLD, material="metal")
    b.sphere([45.0, g + 3.4, -32.0], [3.2, 3.2, 3.2], "#3a8ac0")
    b.add("torus", [45.0, g + 3.4, -32.0], [4.2, 0.3, 4.2], GOLD, material="metal", collide=False)
    # ---- the stair halls, all the way up
    for sx in (-1.0, 1.0):
        lo, hi = sorted((sx * ix, sx * (MX + H)))
        r = rect(lo, hi, s0, s1)
        lane = rect(-ix, LANE_B[1], s0, FLIGHT[1]) if sx < 0 else rect(-LANE_B[1], ix, s0, FLIGHT[1])
        coat(b, w, r, g, C0, ROSE_PALE, ROSE_DEEP, (MARBLE, "rangmahal_check", 7.0), ("#fff0d0", "rangmahal_rosette", 11.0), skip=[lane], over=[lane])
        coat(b, w, r, u, C1, "#fff0dc", TEAL, (MARBLE, "rangmahal_check", 7.0), ("#fff0d0", "rangmahal_rosette", 11.0), skip=[lane], over=[lane])
        pot(b, sx * 45.6, 55.8, u, SIX[1 if sx < 0 else 2], 0.9)
    _upstairs(b, w, wicks)
    _cool_rooms(b, wicks)
    return wicks


def _sign(text: str, back: str, ink: str, aspect: float) -> str:
    from ..kit import sign_decal
    return sign_decal(text.replace("|", " "), back, ink, aspect)


def _durbar(b: ArenaArea, w: Walls, wicks: List[Tuple[float, float, float]]) -> None:
    """The Durbar Hall: two storeys and a half high, its four great columns,
    the throne under a peacock's tail (the tail is the script's)."""
    g = GF
    r = rect(-DX + H, DX - H, SZ + H, PZ1 - T)
    top = HALL_TOP
    coat(b, w, r, g, top, "#c8243e", MAROON, ("#fff6e8", "rangmahal_inlay", 6.6), ("#fff0d0", "rangmahal_rosette", 8.0), dado_h=3.6)
    for k in range(4):
        for f, at in (("z+", SZ + H), ("z-", PZ1 - T)):
            panel(b, f, at + (0.05 if f == "z+" else -0.05), -14.7 + k * 9.8, F1 - 0.9, 9.8, 1.9, WHITE, "rangmahal_frieze", 0.1)
    for f, at in (("x+", -DX + H), ("x-", DX - H)):
        for k in range(2):
            panel(b, f, at + (0.05 if f == "x+" else -0.05), SZ + H + 5.15 + k * 10.3, F1 - 0.9, 10.3, 1.9, WHITE, "rangmahal_frieze", 0.1)
    for x in (-7.0, 7.0):
        for z in (41.4, 52.4):
            pillar(b, x, z, g, 28.6, 2.2, CRIMSON, GOLD)
            b.box([x, 30.4, z], [2.4, 3.6, 2.4], GOLD, material="metal")
            for y in (14.0, 21.0):
                b.cyl([x, y, z], [2.5, 0.5, 2.5], GOLD, material="metal", collide=False)
    for z in (41.4, 52.4):
        bx(b, -DX + H, DX - H, 32.2, 34.0, z - 0.8, z + 0.8, "#e8b04a")
    # the throne: three steps, the seat, a canopy's posts either side
    x0, zc = -DX + H, 50.2
    for k, (dx, dz) in enumerate(((8.6, 12.0), (7.0, 10.0), (5.4, 8.0))):
        bx(b, x0, x0 + dx, g + 0.8 * k, g + 0.8 * (k + 1), zc - dz / 2.0, zc + dz / 2.0, (WHITE, CRIMSON, WHITE)[k])
    y = g + 2.4
    b.box([x0 + 2.6, y + 0.9, zc], [3.2, 1.8, 4.6], GOLD, material="metal")
    b.box([x0 + 2.7, y + 2.0, zc], [2.8, 0.5, 4.0], SIX[4])
    b.box([x0 + 1.2, y + 3.4, zc], [0.8, 4.8, 4.6], GOLD, material="metal")
    for dz in (-2.5, 2.5):
        b.box([x0 + 2.6, y + 2.5, zc + dz], [3.2, 1.6, 0.6], TEAL)
        b.box([x0 + 4.0, y + 3.7, zc + dz], [0.8, 0.9, 0.8], "#1b55b8")
    covering(b, rect(x0 + 8.8, DX - H - 0.4, zc - 2.4, zc + 2.4), g + 0.05, "#a8182e", "rangmahal_carpet")
    covering(b, rect(-3.4, 3.4, SZ + H + 0.4, zc - 2.6), g + 0.05, "#a8182e", "rangmahal_carpet")
    # low seats for the nobles down both sides, banners in the six colours
    for z in (39.8, 53.9):
        stamp(b, divan(4.0, 2.6, SIX[3 if z < 47 else 0], SIX[1 if z < 47 else 4]), DX - H - 1.6, z, g, 3)
    for k in range(6):
        x = (-13.0, 0.0, 13.0)[k % 3]
        z = SZ + H + 0.3 if k < 3 else PZ1 - T - 0.3
        b.box([x + 4.6, 24.6, z], [2.2, 9.0, 0.12], SIX[k], collide=False, decal="rangmahal_bandhani")
        b.box([x + 4.6, 29.2, z], [2.8, 0.3, 0.3], GOLD, material="metal", collide=False)
    for x in (-6.8, 6.8):
        b.box([x, g + 1.4, 38.1], [2.6, 2.8, 2.8], WHITE, alpha=0.0)
    lustre(b, 0.0, top - 0.05, 47.0, 10.0, 1.9)
    for x, z in ((-7.4, 55.7), (7.4, 55.7)):
        b.cyl([x, g + 2.2, z], [0.7, 4.4, 0.7], GOLD, material="metal")
        b.cyl([x, g + 4.55, z], [2.0, 0.3, 2.0], GOLD, material="metal")
        for dx, dz in ((-0.6, 0.0), (0.6, 0.0), (0.0, 0.6), (0.0, -0.6)):
            b.cyl([x + dx, g + 4.9, z + dz], [0.24, 0.4, 0.24], WHITE, collide=False)
            wicks.append((x + dx, g + 5.15, z + dz))


STILLS = (-18.4, -8.4, 1.6)                # the rose-water stills, down the vaults
TABLE = (50.2, 57.8, 10.0, 30.6)            # the banquet table (the train runs round its edge)


def _upstairs(b: ArenaArea, w: Walls, wicks: List[Tuple[float, float, float]]) -> None:
    """The upper floor: the Maharani's rooms, the bath, the banquet and its
    train, the toys, the study, the lace-walled gallery."""
    u, top = F1, C1
    ix, wx0 = PX - T, WX + H
    s0, s1 = SZ + H, PZ1 - T
    plain = ("#fff0d0", "rangmahal_rosette", 11.0)
    # ---- the bangle room: rods and rods of glass bangles
    r = rect(-ix, -wx0, 12.4, SZ - H)
    coat(b, w, r, u, top, "#ffc8d8", SIX[1], (MARBLE_WARM, "rangmahal_check", 7.0), plain, top="rangmahal_frieze")
    for i, z in enumerate((19.4, 25.0, 30.6)):
        for x in (-57.0, -51.4):
            b.box([x, u + 3.0, z], [0.3, 6.0, 0.3], GOLD, material="metal")
        b.box([-54.2, u + 0.3, z], [6.2, 0.6, 1.6], WOOD_DARK)
        for j in range(3):
            b.box([-54.2, u + 2.2 + j * 1.7, z], [5.6, 0.14, 0.14], GOLD, material="metal", collide=False)
            for k in range(4):
                b.cyl([-56.0 + k * 1.24, u + 2.2 + j * 1.7, z], [1.05, 1.0, 1.05], SIX[(i * 2 + j + k) % 6], r=[0.0, 0.0, math.pi / 2.0], material="glass",
                      alpha=0.93, collide=False)
        b.box([-54.2, u + 3.6, z], [5.4, 5.0, 1.0], WHITE, alpha=0.0)
    stamp(b, fx.counter(5.0, 2.4, "#7a2a4a", GOLD, "#a03a5a"), -59.8, 34.2, u, 2)
    # ---- the rose bath
    r = rect(-ix, -wx0, -13.2, 11.6)
    coat(b, w, r, u, top, "#bfe8f0", TEAL, ("#f6f8fc", "rangmahal_tile", 7.0), ("#ffffff", "rangmahal_rosette", 11.0), top="rangmahal_frieze")
    bx(b, -60.0, -50.0, u, u + 1.6, -8.0, 6.4, WHITE)
    bx(b, -59.2, -50.8, u + 1.6, u + 1.66, -7.2, 5.6, "#ff9ac0", collide=False)
    bx(b, -50.0, -48.8, u, u + 0.8, -3.0, 1.4, WHITE)
    for x, z in ((-61.6, -11.6), (-61.6, -3.0), (-61.6, 10.0), (-44.0, 10.0)):
        b.cyl([x, u + 1.6, z], [1.6, 3.2, 1.6], BRASS if z > 0 else COPPER, material="metal")
    for x in (-60.0, -50.0):
        for z in (-8.0, 6.4):
            pillar(b, x, z, u + 1.6, top, 0.9, SIX[4], GOLD)
    for k in range(5):
        b.cyl([-43.5, u + 4.6, -11.2 + k * 1.3], [0.7, 1.3, 0.7], SIX[(k + 1) % 6], material="glass", alpha=0.9)
    b.box([-43.5, u + 2.0, -8.6], [2.0, 4.0, 7.4], WOOD, decal="rangmahal_lace_screen")["dw"] = 1
    # ---- the banquet room: the table the silver train goes round
    r = rect(wx0, ix, 4.4, SZ - H)
    coat(b, w, r, u, top, "#ffd8b0", CRIMSON, ("#d8a868", "rangmahal_star", 7.0), plain, top="rangmahal_procession")
    bx(b, TABLE[0] + 0.8, TABLE[1] - 0.8, u, u + 2.2, TABLE[2] + 0.8, TABLE[3] - 0.8, WOOD)
    bx(b, TABLE[0], TABLE[1], u + 2.2, u + 2.6, TABLE[2], TABLE[3], WHITE)
    for k in range(6):
        z = 13.4 + k * 2.9
        for x in (52.6, 55.4):
            b.cyl([x, u + 2.72, z], [1.6, 0.14, 1.6], GOLD, material="metal", collide=False)
            b.box([x, u + 3.0, z], [0.9, 0.44, 0.9], SIX[(k + int(x)) % 6], studs=True)
        if k < 5:
            b.cyl([54.0, u + 3.3, z + 1.45], [0.5, 1.4, 0.5], GOLD, material="metal", collide=False)
            wicks.append((54.0, u + 4.05, z + 1.45))
    for x, q in ((48.8, 1), (59.4, 3)):
        for k in range(5):
            z = 12.2 + k * 4.0
            stamp(b, [R(0, 0, 0, 2.4, 0.8, 2.4, SIX[(k + q) % 6]), R(0, 0.8, -0.8, 2.2, 1.6, 0.6, SIX[(k + q + 3) % 6])], x, z, u, q)
    for z in (13.0, 27.0):
        lustre(b, 54.0, top, z, 3.4, 0.8)
    # ---- the toy room
    r = rect(wx0, ix, -13.2, 3.6)
    coat(b, w, r, u, top, "#c8e8ff", SIX[2], ("#fff6e8", "rangmahal_check", 7.0), ("#7cc0ea", "rangmahal_night", 10.4))
    bx(b, 57.4, 62.4, u, u + 0.6, -12.4, -7.0, CRIMSON)
    for x in (57.7, 62.1):
        b.box([x, u + 4.4, -7.4], [0.5, 7.6, 0.5], GOLD, material="metal")
    b.box([59.9, u + 8.0, -7.4], [5.4, 1.2, 0.7], CRIMSON, decal=_sign("PUPPETS", "#b81f3a", "#ffd21c", 4.4))
    for k, (x, z, w_, h) in enumerate(((46.0, -10.6, 2.0, 2.0), (48.2, -10.8, 1.6, 1.6), (46.6, -10.4, 1.5, 3.4), (45.0, 1.4, 2.2, 1.2), (47.0, 1.8, 1.4, 1.4))):
        b.box([x, u + (h / 2.0 if k != 2 else 2.75), z], [w_, h if k != 2 else 1.5, w_], SIX[k], studs=True)
    for x, z, s_ in ((59.4, 0.6, 1.0),):           # an elephant on wheels, for riding
        stamp(b, [B(0, 1.0, 0, 1.8, 1.8, 3.2, "#8d8f9c"), B(0, 1.6, 2.0, 1.5, 1.6, 1.4, "#8d8f9c"), B(0, 0.7, 2.8, 0.5, 1.8, 0.5, "#8d8f9c"),
                  B(0, 2.8, 0, 2.0, 0.24, 2.0, CRIMSON), B(-1.0, 1.7, 1.9, 0.24, 1.3, 1.1, "#a8a8b4"), B(1.0, 1.7, 1.9, 0.24, 1.3, 1.1, "#a8a8b4"),
                  B(0, 0.6, 0, 2.4, 0.4, 3.8, WOOD), B(-1.0, 0, 1.3, 0.3, 0.9, 0.9, GOLD), B(1.0, 0, 1.3, 0.3, 0.9, 0.9, GOLD),
                  B(-1.0, 0, -1.3, 0.3, 0.9, 0.9, GOLD), B(1.0, 0, -1.3, 0.3, 0.9, 0.9, GOLD)], x, z, u, 1)
    # ---- the Maharani's chamber
    r = rect(-MX + H, -DX - H, s0, s1)
    coat(b, w, r, u, top, "#8fdcd4", TEAL_DARK, ("#fff6e8", "rangmahal_inlay", 7.0), ("#1d3f8f", "rangmahal_night", 10.4), top="rangmahal_frieze")
    covering(b, rect(-38.6, -25.4, 41.0, 53.0), u + 0.05, "#a8182e", "rangmahal_carpet")
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            b.box([-32.0 + sx * 4.6, u + 5.7, 47.0 + sz * 3.2], [0.5, 11.4, 0.5], "#dfe4ee", material="metal")
    b.box([-32.0, u + 2.3, 47.0], [7.6, 1.7, 5.2], "#dfe4ee", alpha=0.0)
    stamp(b, [B(0, 0, 0, 5.0, 2.8, 1.8, GOLD, m="metal"), B(0, 2.8, -0.6, 3.8, 5.0, 0.4, GOLD, m="metal"), B(0, 3.1, -0.38, 3.2, 4.4, 0.06, "#dff0fa", dec="mirror", ghost=True)],
          -24.6, 38.0, u, 0)
    for k in range(4):
        b.cyl([-26.0 + k * 0.9, u + 3.2, 38.4], [0.5, 0.8, 0.5], SIX[k], material="glass", alpha=0.92)
    stamp(b, divan(5.6, 2.8, SIX[1], SIX[2]), -32.0, 55.0, u, 2)
    # ---- the Maharaja's study
    r = rect(DX + H, MX - H, s0, s1)
    coat(b, w, r, u, top, "#2f6a4a", "#5a2a1a", ("#c88a50", "rangmahal_star", 7.0), ("#fff0d0", "rangmahal_rosette", 11.0), top="rangmahal_procession")
    stamp(b, [B(0, 0, 0, 7.6, 2.9, 3.6, WOOD_DARK), B(0, 2.9, 0, 8.2, 0.3, 4.2, "#7a3a24"), B(-2.4, 3.2, 0.2, 1.6, 0.1, 1.2, WHITE, ghost=True),
              B(2.4, 3.2, 0, 1.1, 0.5, 1.1, BLACK_), B(2.4, 3.7, 0, 1.8, 0.4, 0.5, BLACK_), C(0.4, 3.2, 0.6, 0.6, 1.0, 0.6, GOLD, m="metal")], 32.0, 49.0, u, 2)
    stamp(b, [R(0, 0, 0, 3.4, 1.7, 3.0, CRIMSON), R(0, 1.7, -1.1, 3.4, 3.4, 0.8, CRIMSON), R(-1.4, 1.7, 0.2, 0.6, 1.0, 2.2, CRIMSON), R(1.4, 1.7, 0.2, 0.6, 1.0, 2.2, CRIMSON)],
          32.0, 53.4, u, 2)
    stamp(b, fx.bookcase(6.0, 9.0, 1.8, WOOD_DARK, seed=3), 25.0, 38.0, u, 0)
    stamp(b, fx.bookcase(6.0, 9.0, 1.8, WOOD_DARK, seed=11), 31.4, 38.0, u, 0)
    b.cyl([41.6, u + 1.5, 54.8], [2.6, 3.0, 2.6], WOOD)
    b.box([41.6, u + 3.4, 54.8], [2.2, 0.8, 2.2], WOOD_DARK)
    b.add("trumpet", [41.6, u + 5.6, 54.8], [3.0, 3.6, 3.0], GOLD, material="metal", collide=False)
    # a tiger for a rug -- a toy one: it has buttons for eyes
    b.box([28.0, u + 0.1, 45.0], [6.6, 0.14, 4.0], "#ff9a2a", collide=False)
    for k in range(5):
        b.box([25.6 + k * 1.2, u + 0.19, 45.0], [0.4, 0.06, 3.4], "#2a1a14", collide=False)
    b.box([24.2, u + 0.55, 45.0], [1.6, 0.9, 1.8], "#ff9a2a")
    for dz in (-0.45, 0.45):
        b.box([23.6, u + 1.06, 45.0 + dz], [0.36, 0.14, 0.36], WHITE, collide=False)
    # ---- the Lattice Gallery: a seat all along under the lace
    r = rect(-OX, OX, OZ + 1.3, SZ - H)
    tiled(b, r, u, "#f6f8fc", "rangmahal_star", 6.8)
    for k in range(9):
        a0, a1 = -OX + 2 * OX * k / 9.0, -OX + 2 * OX * (k + 1) / 9.0
        bx(b, a0, a1, top - 0.05, top, OZ + 1.3, SZ - H, "#fff0d0", collide=False, decal="rangmahal_rosette")["dw"] = 1
    for x0, x1 in ((-30.0, -21.0), (-17.4, -8.6), (-4.4, 4.4), (8.6, 17.4), (21.0, 30.0)):
        bx(b, x0, x1, u, u + 1.0, OZ + 1.35, OZ + 3.2, WOOD)
        bx(b, x0 + 0.1, x1 - 0.1, u + 1.0, u + 1.4, OZ + 1.4, OZ + 3.1, SIX[int(x0 + 40) % 6], decal="rangmahal_bandhani")["dw"] = 1
    for x in (-27.0, -13.0, 13.0, 27.0):
        if abs(x) > 20:
            wicks.append(lamp_niche(b, "z-", SZ - H - 0.05, x, u + 6.2))
    # ---- the galleries over the court, and the terraces
    for sx in (-1.0, 1.0):
        lo, hi = sorted((sx * (OX + 1.3), sx * (WX - H)))
        tiled(b, rect(lo, hi, PZ0 + 0.4, SZ - H), u, "#fff6e8", "rangmahal_check", 6.3)
        for k in range(11):
            z0, z1 = PZ0 + 0.4 + 6.5 * k, PZ0 + 0.4 + 6.5 * (k + 1)
            bx(b, lo, hi, top - 0.05, top, z0, z1, ("#1d3f8f", "#2a7a5a")[sx > 0], collide=False, decal="rangmahal_night")["dw"] = 1
        lo, hi = sorted((sx * (WX + H + 0.2), sx * (PX - 0.9)))
        tiled(b, rect(lo, hi, PZ0 + 0.9, -14.1), u, "#f7ece2", ("rangmahal_tile", "rangmahal_star")[sx > 0], 7.0)
        for k in range(3):
            pot(b, sx * (61.8 if k < 1 else (52.6, 44.4)[k - 1]), (-16.4, -33.9, -33.8)[k], u, SIX[(k * 2 + (0 if sx < 0 else 1)) % 6], 1.0)
    # low seats and an awning on the west one, the falcons' perches on the east
    stamp(b, divan(7.0, 3.0, SIX[5], SIX[2]), -61.2, -24.6, u, 1)
    for x in (-62.4, -56.8):
        for z in (-29.6, -19.6):
            b.box([x, u + 4.0, z], [0.4, 8.0, 0.4], GOLD, material="metal")
    b.box([-59.6, u + 8.1, -24.6], [6.8, 0.2, 11.6], SIX[0], decal="rangmahal_stripes")["dw"] = 1
    for k in range(3):
        x = 49.6 + k * 4.4
        b.cyl([x, u + 1.9, -20.0], [0.4, 3.8, 0.4], WOOD)
        b.box([x, u + 3.9, -20.0], [2.0, 0.4, 0.5], (SIX[1], SIX[3], SIX[4])[k])
    # ---- the Moon Room, up in the tower: the night sky for a ceiling
    for r in (rect(LANE_B[1] + 0.1, -MX - H, s0, s1), rect(-ix, LANE_B[1] + 0.1, FLIGHT[1] + 0.1, s1)):
        ribbed(b, r, MOON - 0.6, 7.0, "#1d3f8f", "rangmahal_night", GOLD, 0.4, 0.5)
    tiled(b, rect(LANE_B[1] + 0.1, -MX - H, s0, s1), ROOF, "#f6f8fc", "rangmahal_star", 6.4)
    panel(b, "x-", -MX - H, 39.6, ROOF + 5.6, 5.6, 5.6, "#1d3f8f", "rangmahal_night", 0.1)
    b.cyl([-46.2, ROOF + 1.6, 55.2], [1.8, 3.2, 1.8], WOOD_DARK)
    b.cyl([-46.2, ROOF + 3.3, 55.2], [3.2, 0.24, 3.2], GOLD, material="metal")


BLACK_ = "#22222a"


def _cool_rooms(b: ArenaArea, wicks: List[Tuple[float, float, float]]) -> None:
    """Below: the Blue Room, the Water Hall, the Rosewater Vaults, the Colour
    Works, the gallery under the lake -- light, high, and none of them dark."""
    f = COOL
    # ---- floors and the band of tiles round the walls
    for r, c, decal in ((BLUE, "#f6f8fc", "rangmahal_star"), (VAULT, "#f6dcc0", "rangmahal_check"), (WORKS, "#c8a898", "rangmahal_ashlar")):
        skip = []
        if r is BLUE:
            skip = [rect(BLUE_ST[0], BLUE_ST[1] + 0.5, BLUE_ST[2], BLUE_ST[3])]
        if r is WORKS:
            skip = [rect(-22.0, -15.6, -60.0, -26.0), rect(-22.0, 22.0, -66.0, -60.0), rect(15.6, 22.0, -60.0, -37.0), rect(-5.0, 5.0, -62.0, -44.0)]
        for piece in carve(rect(*r), skip):
            tiled(b, piece, f, c, decal, 8.0)
    ditch = rect(-2.6, 2.6, 24.0, 46.0)
    for piece in carve(rect(*WATERH), [ditch]):
        tiled(b, piece, f, "#f6f8fc", "rangmahal_tile", 8.0)
    # the walk round the pool
    for piece in carve(rect(-FLX[1], FLX[1], -BZ, BZ), [rect(-POOL - 0.1, POOL + 0.1, -POOL - 0.1, POOL + 0.1), rect(-CH - 0.1, CH + 0.1, -BZ, -POOL),
                                                       rect(-FLX[1], -FLX[0], -BZ, FLZ[1]), rect(FLX[0], FLX[1], -BZ, FLZ[1])]):
        tiled(b, piece, f, "#fff6e8", "rangmahal_inlay", 5.6)
    # ---- the Water Hall: a still tank down the middle, eight columns
    x0, x1, z0, z1 = ditch
    bx(b, x0, x1, f, f + 0.06, z0, z1, "#2f9fb4", collide=False)
    for r in (rect(x0 - 0.8, x0, z0 - 0.8, z1 + 0.8), rect(x1, x1 + 0.8, z0 - 0.8, z1 + 0.8), rect(x0, x1, z0 - 0.8, z0), rect(x0, x1, z1, z1 + 0.8)):
        slab(b, r, f + 0.9, 0.9, MARBLE)
    bx(b, x0, x1, f + 0.6, f + 0.68, z0, z1, WATER, collide=False, material="glass", alpha=0.62)
    for sx in (-1.0, 1.0):
        for z in (31.0, 41.0, 51.0):
            for x in (12.0, 25.0):
                pillar(b, sx * x, z, f, GF - 4.0, 1.7, "#eaf4ff", INDIGO if x < 20 else TEAL)
        wicks += [lamp_niche(b, "x-" if sx > 0 else "x+", sx * WATERH[1], z, f + 6.0) for z in (24.0, 36.0, 48.0)]
        stamp(b, divan(6.0, 3.0, "#eef4ff", INDIGO, WHITE), sx * 32.0, 52.6, f, 2)
    # ---- the Blue Room
    x0, x1, z0, z1 = BLUE
    for x in (-44.0,):
        for z in (-24.0, -10.0, 4.0):
            pillar(b, x, z, f, GF - 4.0, 1.8, INDIGO, "#ffffff")
    for z in (-20.0, 0.0):
        # a swing seat on brass rods, the bed itself the script's
        for sz in (-3.4, 3.4):
            b.box([-50.6, 1.7, z + sz], [2.8, 0.5, 0.5], GOLD, material="metal", collide=False)
        b.box([-50.6, f + 2.0, z], [3.6, 1.6, 6.2], INDIGO, alpha=0.0)
    for x, z in ((-30.0, -31.0), (-36.0, -31.4), (-60.0, 13.6), (-54.6, 14.0), (-38.0, 14.0)):
        b.cyl([x, f + 1.7, z], [2.8, 3.4, 2.8], "#c8784a")
        b.cyl([x, f + 3.6, z], [1.7, 0.5, 1.7], "#a85a34")
        b.cyl([x, f + 1.9, z], [2.95, 0.5, 2.95], WHITE, collide=False)
    stamp(b, divan(6.0, 3.0, "#eef4ff", SIX[4], WHITE), -34.6, -20.0, f, 3)
    wicks += [lamp_niche(b, "z-", BLUE[3], x, f + 6.0) for x in (-58.0, -46.0, -38.0)] + [lamp_niche(b, "z+", BLUE[2], x, f + 6.0) for x in (-52.0, -40.0)]
    # light wells: a square of daylight in the ceiling, its lace of iron
    for x, z in ((-50.0, -12.0), (-38.0, 8.0), (50.0, -12.0), (38.0, 8.0), (-18.0, 44.0), (18.0, 44.0)):
        b.box([x, GF - 4.06, z], [6.0, 0.12, 6.0], "#fff6d8", material="neon", collide=False)
        for k in range(3):
            b.box([x, GF - 4.2, z - 2.0 + k * 2.0], [6.4, 0.2, 0.24], IRON, collide=False)
            b.box([x - 2.0 + k * 2.0, GF - 4.2, z], [0.24, 0.2, 6.4], IRON, collide=False)
    # ---- the Rosewater Vaults: three copper stills, the petals under their
    # chute, bottles of everything that ever smelt sweet
    for k, z in enumerate(STILLS):
        x = 56.4
        b.cyl([x, f + 1.0, z], [5.4, 2.0, 5.4], "#a8583a")
        b.cyl([x, f + 3.4, z], [4.6, 3.0, 4.6], COPPER, material="metal")
        b.add("hemi", [x, f + 5.9, z], [4.6, 2.2, 4.6], COPPER, material="metal")
        b.cyl([x, f + 7.4, z], [1.0, 1.4, 1.0], COPPER, material="metal")
        b.box([x - 2.4, f + 7.9, z], [5.4, 0.6, 0.6], COPPER, material="metal")
        b.box([x - 4.9, f + 5.4, z], [0.6, 5.4, 0.6], COPPER, material="metal")
        b.cyl([x - 4.9, f + 1.4, z], [2.6, 2.8, 2.6], WOOD, material="")
        b.box([x - 2.66, f + 0.9, z], [0.12, 1.2, 1.6], "#ff8a2a", material="neon", collide=False)
    b.box([44.0, f + 1.5, -16.0], [4.0, 3.0, 12.0], WOOD_DARK)
    b.box([44.0, f + 3.1, -16.0], [4.4, 0.2, 12.4], WOOD)
    for k in range(9):
        b.cyl([43.0 + (k % 2) * 1.8, f + 3.9, -21.0 + k * 1.24], [0.7, 1.4 - (k % 3) * 0.2, 0.7], SIX[(k * 5) % 6], material="glass", alpha=0.9)
    b.cone([30.0, f + 1.7, -25.0], [9.0, 3.4, 9.0], "#ff5a90")
    b.box([30.0, f + 0.5, -25.0], [9.4, 1.0, 9.4], WOOD)
    bx(b, 28.4, 31.6, TIERA - 5.4, TIERA - 3.2, -26.6, -23.4, WOOD_DARK)
    stamp(b, fx.shelf_unit(9.0, 2, 2.0, WOOD, metal=False), 42.0, 14.6, f, 2)
    for k in range(12):
        b.cyl([38.4 + (k % 6) * 1.44, f + 1.1 + (k // 6) * 3.4, 14.6], [0.8, 1.6, 0.8], SIX[(k * 2 + k // 6) % 6], material="glass", alpha=0.9)
    for x, z in ((26.0, 12.6), (29.6, 13.4), (58.0, 12.8), (54.4, 13.6)):
        b.cyl([x, f + 1.5, z], [2.6, 3.0, 2.6], WOOD)
        b.cyl([x, f + 1.5, z], [2.72, 0.4, 2.72], GOLD, collide=False)
    wicks += [lamp_niche(b, "z-", VAULT[3], x, f + 6.0) for x in (50.0,)] + [lamp_niche(b, "z+", VAULT[2], x, f + 6.0) for x in (42.0, 52.0)]
    for z in (-24.0, -10.0, 4.0):
        pillar(b, 37.0, z, f, GF - 4.0, 1.8, "#f0c8a0", ROSE_DEEP)
    _colour_works(b, wicks)
    # ---- the gallery under the lake: benches, lamps low on the walls
    d = DEEP
    for k in range(5):
        z = 70.0 + k * 9.4
        for sx in (-1.0, 1.0):
            if sx < 0 and z > 100:
                continue
            wicks.append(lamp_niche(b, "x-" if sx > 0 else "x+", sx * GALLERY[1], z, d + 6.0))
    tiled(b, rect(GALLERY[0], GALLERY[1], GALLERY[2], GALLERY[3]), d, "#f6f8fc", "rangmahal_tile", 6.0)
    tiled(b, rect(SHAFT[1], BRANCH[1], BRANCH[2], BRANCH[3]), d, "#f6f8fc", "rangmahal_tile", 6.0)
    for z in (78.0, 96.0):
        stamp(b, [B(0, 0, 0, 5.0, 1.2, 1.8, WHITE), B(0, 1.2, 0, 4.8, 0.4, 1.7, TEAL)], 4.9, z, d, 1)


def ribbed(b: ArenaArea, r: Rect, y: float, size: float, colour: str, decal: str, rib: str, deep: float = 0.5, wide: float = 0.7,
           holes: Sequence[Rect] = ()) -> None:
    """A painted ceiling under ``y``: squares of picture between stone ribs."""
    x0, x1, z0, z1 = r
    nx, nz = max(1, int(round((x1 - x0) / size))), max(1, int(round((z1 - z0) / size)))
    dx, dz = (x1 - x0) / nx, (z1 - z0) / nz
    for i in range(nx):
        for j in range(nz):
            for a0, a1, c0, c1 in carve(rect(x0 + dx * i, x0 + dx * (i + 1), z0 + dz * j, z0 + dz * (j + 1)), list(holes)):
                if a1 - a0 > 0.4 and c1 - c0 > 0.4:
                    bx(b, a0, a1, y - 0.05, y, c0, c1, colour, collide=False, decal=decal)["dw"] = 1
    for i in range(nx + 1):
        x = min(max(x0 + dx * i, x0 + wide / 2.0), x1 - wide / 2.0)
        for a0, a1, c0, c1 in carve(rect(x - wide / 2.0, x + wide / 2.0, z0, z1), list(holes)):
            bx(b, a0, a1, y - deep, y, c0, c1, rib, collide=False)
    for j in range(nz + 1):
        z = min(max(z0 + dz * j, z0 + wide / 2.0), z1 - wide / 2.0)
        for a0, a1, c0, c1 in carve(rect(x0, x1, z - wide / 2.0, z + wide / 2.0), list(holes)):
            bx(b, a0, a1, y - deep + 0.07, y, c0, c1, rib, collide=False)


def bays(b: ArenaArea, facing: str, at: float, lo: float, hi: float, y0: float, y1: float, holes: Sequence[Tuple[float, float]], dado: str,
         pictures: Sequence[str], ground_: str, pier: str, step: float = 8.0, dado_h: float = 3.4, tile: str = "#ffffff", cornice: str = "rangmahal_frieze") -> None:
    """A wall of the cool rooms, dressed: a dado of tiles, a gold line, a
    picture to every bay between flat piers, a painted cornice."""
    for a, c in _free(lo, hi, holes, 0.7):
        if c - a < 1.2:
            continue
        n = max(1, int(round((c - a) / step)))
        w = (c - a) / n
        for k in range(n):
            u = a + w * (k + 0.5)
            panel(b, facing, at, u, y0 + dado_h / 2.0, w, dado_h, tile, dado, 0.08)
            h = y1 - y0 - dado_h - 2.6
            if w > 3.0 and h > 2.4:
                panel(b, facing, at, u, y0 + dado_h + 0.7 + h / 2.0, min(w - 1.5, h * 1.25), h, ground_, pictures[(k + int(abs(at))) % len(pictures)], 0.1)
        for k in range(n + 1):
            u = min(max(a + w * k, a + 0.45), c - 0.45)
            panel(b, facing, at, u, (y0 + dado_h + y1) / 2.0, 0.9, y1 - y0 - dado_h, pier, "", 0.2)
        panel(b, facing, at, (a + c) / 2.0, y0 + dado_h + 0.1, c - a, 0.24, GOLD, "", 0.16, material="metal")
    n = max(1, int(round((hi - lo) / 11.0)))
    for k in range(n):
        panel(b, facing, at, lo + (hi - lo) * (k + 0.5) / n, y1 - 0.8, (hi - lo) / n, 1.5, WHITE, cornice, 0.27)


def _cool_finery(b: ArenaArea) -> None:
    """The cool rooms' walls and ceilings: night skies and blue pottery in the
    west, light on water in the south, bottles and roses in the east, a mosaic
    of fish all the way out under the lake."""
    f, hi = COOL, GF - 4.0
    wells = [rect(x - 3.2, x + 3.2, z - 3.2, z + 3.2) for x, z in ((-50.0, -12.0), (-38.0, 8.0), (50.0, -12.0), (38.0, 8.0), (-18.0, 44.0), (18.0, 44.0))]
    for sx in (-1.0, 1.0):
        x0, x1, z0, z1 = BLUE if sx < 0 else VAULT
        look = ("#1d3f8f", "rangmahal_night", "#dfeaf6") if sx < 0 else ("#ffe2c0", "rangmahal_rosette", "#d8806a")
        lo, up = sorted((sx * 62.0, sx * OX))
        skip = wells + ([rect(BLUE_ST[0], BLUE_ST[1] + 0.5, BLUE_ST[2], -15.0)] if sx < 0 else [])
        ribbed(b, rect(lo, up, z0, z1), hi, 9.4, look[0], look[1], look[2], holes=skip)
        lo, up = sorted((sx * OX, sx * AX))
        ribbed(b, rect(lo, up, -OZ, z1), TIERA - 3.2, 7.4, look[0], look[1], look[2])
        lo, up = sorted((sx * OX, sx * (BX + 1.2)))
        ribbed(b, rect(lo, up, z0, -OZ), hi, 6.0, look[0], look[1], look[2])
        lo, up = sorted((sx * AX, sx * (BX + 1.2)))
        ribbed(b, rect(lo, up, -AZ, z1), TIERB - 1.2, 7.0, look[0], look[1], look[2])
        ribbed(b, rect(lo, up, -OZ, -AZ), TIERA - 3.2, 6.0, look[0], look[1], look[2])
        # the walls
        pics = (("rangmahal_vase", "rangmahal_grove"), ("rangmahal_bottles", "rangmahal_vase"))[sx > 0]
        g_, pier, dado, tile = (("#a8dcf4", "#f4faff", "rangmahal_tile", "#ffffff"), ("#f4cfa0", "#b85a48", "rangmahal_inlay", "#ffe8cc"))[sx > 0]
        out, inn = ("x+", "x-") if sx < 0 else ("x-", "x+")
        outer = [(BLUE_ST[2] - 1.0, BLUE_ST[3] + 0.4)] if sx < 0 else [(VAULT_ST[2] + 0.4, VAULT_ST[3] - 0.4)]
        bays(b, out, sx * 62.0, z0, z1, f, hi, outer, dado, pics, g_, pier, tile=tile)
        bays(b, inn, sx * (BX + 1.2), z0, z1, f, TIERB - 1.3, [(-31.0, -24.0), (2.0, 8.0), (9.4, 15.4)], dado, pics, g_, pier, tile=tile)
        lo, up = sorted((sx * 62.0, sx * (BX + 1.2)))
        bays(b, "z+", z0, lo, up, f, hi, [], dado, pics, g_, pier, tile=tile)
        a, c = sorted((sx * 26.0, sx * 33.0))
        lo2, up2 = sorted((sx * 62.0, sx * (AX + 0.1)))
        bays(b, "z-", z1, lo2, up2, f, hi - 2.3, [(a, c)], dado, pics, g_, pier, tile=tile)
        # ---- the Water Hall's: light off the tank all over its ceiling
        bays(b, "x-" if sx > 0 else "x+", sx * WATERH[1], WATERH[2], WATERH[3], f, hi, [], "rangmahal_tile", ("rangmahal_pond", "rangmahal_vase"), "#a8dcf4", "#f4faff")
    ribbed(b, rect(WATERH[0], WATERH[1], OZ, WATERH[3]), hi, 9.0, "#8fd8ec", "rangmahal_ripple", "#f4faff", holes=wells)
    for a0, a1, c0, c1, y in ((-OX, OX, AZ, OZ, TIERA - 3.2), (-AX, AX, BZ + 1.2, AZ, TIERB - 1.2), (-OX, -AX, BZ + 1.2, AZ, TIERA - 3.2), (AX, OX, BZ + 1.2, AZ, TIERA - 3.2),
                              (WATERH[0], -OX, BZ + 1.2, OZ, hi), (OX, WATERH[1], BZ + 1.2, OZ, hi)):
        ribbed(b, rect(a0, a1, c0, c1), y, 8.0, "#8fd8ec", "rangmahal_ripple", "#f4faff")
    bays(b, "z-", WATERH[3], WATERH[0], WATERH[1], f, hi, [(-4.5, 4.5)], "rangmahal_tile", ("rangmahal_vase", "rangmahal_pond"), "#a8dcf4", "#f4faff")
    bays(b, "z+", WATERH[2], -BX, BX, f, TIERB - 1.3, [(-16.0, -8.0), (-4.0, 4.0), (8.0, 16.0)], "rangmahal_tile", ("rangmahal_vase",), "#a8dcf4", "#f4faff")
    # ---- the Colour Works: boards and beams under the garden, red brick, racks
    # of finished powder
    x0, x1, z0, z1 = WORKS
    lid = UP - 1.5
    open_ = [rect(SLUICE[0] - 0.2, SLUICE[1] + 0.2, SLUICE[2] - 0.2, SLUICE[3] + 0.2), rect(-SLUICE[1] - 0.2, -SLUICE[0] + 0.2, -56.2, -43.8)]
    for piece in carve(rect(x0, x1, z0, PZ0 - 10.0), open_ + [rect(-CH, CH, z0, -46.0)]):
        bx(b, piece[0], piece[1], lid - 0.14, lid, piece[2], piece[3], "#a8683e", collide=False, decal="planks")["dw"] = 1
    for z in (-64.0, -59.4, -50.0, -42.4):
        for a, c in (((x0, x1),) if z < -58 or z > -43 else ((-15.6, 15.6),)):
            bx(b, a, c, lid - 0.9, lid - 0.2, z - 0.45, z + 0.45, WOOD_DARK, collide=False)
    for sx in (-1.0, 1.0):
        lo, up = sorted((sx * 16.0, sx * x1))
        for piece in carve(rect(lo, up, PZ0 - 10.0, PZ0), open_):
            bx(b, piece[0], piece[1], lid - 0.14, lid, piece[2], piece[3], "#a8683e", collide=False, decal="planks")["dw"] = 1
    for r, y in ((rect(-16.0, 16.0, PZ0 - 10.0, PZ0), 3.0), (rect(x0, x1, PZ0, -OZ), hi), (rect(x0, x1, -OZ, -AZ), TIERA - 3.2), (rect(x0, x1, -AZ, z1), TIERB - 1.2)):
        ribbed(b, r, y, 7.4, "#e8a888", "bricks", "#8a5038")
    for f_, at, lo, up, y0, y1, hs in (("x+", x0, -25.6, z1, f, TIERB - 1.4, [(-31.0, -24.0)]), ("x-", x1, -58.0, z1, f, TIERB - 1.4, [(-31.0, -24.0)]),
                                      ("z+", z0, x0, x1, 0.0, lid, []), ("x+", x0, z0, -44.0, 0.0, lid, []), ("x-", x1, z0, -60.4, 0.0, lid, [])):
        if y0 < 0.0:
            hs = hs + ([(z0, -37.0)] if f_ == "x-" else [])
        for a, c in _free(lo, up, hs, 0.7):
            n = max(1, int(round((c - a) / 7.0)))
            w = (c - a) / n
            for k in range(n):
                panel(b, f_, at, a + w * (k + 0.5), (y0 + y1) / 2.0, w, y1 - y0, "#c87a60", "bricks", 0.06)
                if w > 4.0:
                    panel(b, f_, at, a + w * (k + 0.5), y0 + 5.0, 4.4, 5.4, "#f0c8a0", "rangmahal_bottles", 0.14)
    # ---- the gallery: a picture of fish, a picture of lotuses, out to the glass
    d, top = DEEP, BED - 1.0
    for sx in (-1.0, 1.0):
        side = "x-" if sx > 0 else "x+"
        gaps = [(BRANCH[2], BRANCH[3])] if sx < 0 else []
        bays(b, side, sx * GALLERY[1], GALLERY[2], GALLERY[3], d, top, gaps, "rangmahal_tile", ("rangmahal_fishes", "rangmahal_pond"), "#ffffff", "#f4faff", step=4.7,
             cornice="rangmahal_frieze")
    bays(b, "z-", GALLERY[3], GALLERY[0], GALLERY[1], d, top, [], "rangmahal_tile", ("rangmahal_fishes",), "#ffffff", "#f4faff", step=6.0)
    for side, z, a, c in (("z+", BRANCH[2], SHAFT[1] + 1.2, GALLERY[0] - 1.2), ("z-", BRANCH[3], SHAFT[1] + 1.2, GALLERY[0])):
        bays(b, side, z, a, c, d, top, [], "rangmahal_tile", ("rangmahal_pond", "rangmahal_fishes"), "#ffffff", "#f4faff", step=5.0)
    ribbed(b, rect(GALLERY[0], GALLERY[1], 67.0, 84.0), top - 0.06, 5.8, "#6fc8e4", "rangmahal_ripple", "#f4faff", deep=0.5)
    ribbed(b, rect(SHAFT[1] + 1.2, BRANCH[0] + 6.0, BRANCH[2], BRANCH[3]), top - 0.06, 5.0, "#6fc8e4", "rangmahal_ripple", "#f4faff", deep=0.5)
    ribbed(b, rect(-4.5, 4.5, 56.2, GALLERY[2]), hi - 0.02, 4.4, "#8fd8ec", "rangmahal_ripple", "#f4faff", deep=0.4)
    # ---- the shaft: fish scales from the floor to the daylight
    sx0, sx1, sz0, sz1 = SHAFT
    for k in range(3):
        for j in range(3):
            y = d + 3.0 + 6.0 * j
            u, v = sx0 + 17.5 * (k + 0.5) / 3.0, sz0 + 17.5 * (k + 0.5) / 3.0
            panel(b, "z+", sz0, u, y, 17.5 / 3.0, 6.0, "#ffffff", "rangmahal_scales", 0.06)
            panel(b, "z-", sz1, u, y, 17.5 / 3.0, 6.0, "#ffffff", "rangmahal_scales", 0.06)
            panel(b, "x+", sx0, v, y, 17.5 / 3.0, 6.0, "#ffffff", "rangmahal_scales", 0.06)
    for j in range(3):
        y = d + 3.0 + 6.0 * j
        for a, c in ((sz0, BRANCH[2]), (BRANCH[3], sz1)):
            panel(b, "x-", sx1, (a + c) / 2.0, y, c - a, 6.0, "#ffffff", "rangmahal_scales", 0.06)
    for k in range(2):
        panel(b, "x-", sx1, BRANCH[2] + 2.5 + 5.0 * k, d + 14.5, 5.0, 7.0, "#ffffff", "rangmahal_scales", 0.06)
    # ---- the two stairs up out of them
    for k in range(4):
        z = BLUE_ST[3] - 1.0 - 5.6 * k
        panel(b, "x+", BLUE_ST[0], z - 2.0, f + 6.0 + 3.9 * k, 4.4, 5.2, "#a8dcf4", "rangmahal_vase", 0.08)


def _colour_works(b: ArenaArea, wicks: List[Tuple[float, float, float]]) -> None:
    """The dye engine: six vats, the pit of the great wheel, the gangways up
    past it to the garden."""
    f = COOL
    x0, x1, z0, z1 = WORKS
    # the wheel's pit and its two bearings (the wheel is the script's)
    for r in (rect(-5.0, -3.6, -62.0, -44.0), rect(3.6, 5.0, -62.0, -44.0), rect(-3.6, 3.6, -45.4, -44.0), rect(-3.6, 3.6, -62.0, -60.6)):
        slab(b, r, f + 2.2, 2.2, "#c8785a")
    bx(b, -3.6, 3.6, f, f + 1.2, -60.6, -45.4, WATER_DEEP, collide=False)
    b.box([0.0, -2.4, -53.0], [3.4, 15.0, 15.0], WOOD, alpha=0.0)
    for x in (-4.3, 4.3):
        b.box([x, (f + 2.2 - 1.4) / 2.0, -53.0], [1.4, -1.4 - (f + 2.2), 3.0], "#8a5a3a")
        b.box([x, -1.6, -53.0], [2.0, 1.6, 4.0], IRON, material="metal")
    # up the west wall, along the north, up the east
    treads(b, "z", -26.0, -43.0, x0, x0 + 6.0, f, 0.0, "#b87a54", base=f, rise=1.5, nose=GOLD)
    bx(b, x0, x0 + 6.0, -1.0, 0.0, -66.0, -43.0, "#b87a54")
    bx(b, x0 + 6.0, x1, -1.0, 0.0, -66.0, -60.0, "#b87a54")
    treads(b, "z", -60.0, -43.0, x1 - 6.0, x1, 0.0, UP, "#b87a54", thick=1.2, rise=1.5, nose=GOLD)
    for k in range(8):
        a, c = -60.0 + 17.0 / 8 * k, -60.0 + 17.0 / 8 * (k + 1)
        top = 1.5 * (k + 1)
        bx(b, x1 - 6.5, x1 - 6.04, top - 1.2, top + 3.0, a, c, IRON)
        a, c = -26.0 - 17.0 / 8 * k, -26.0 - 17.0 / 8 * (k + 1)
        top = f + 11.0 / 8 * (k + 1)
        bx(b, x0 + 6.0, x0 + 6.4, max(f, top - 1.2), top + 3.0, c, a, IRON)
    along(b, "z", x0 + 6.2, 0.4, -59.6, -43.0, -1.0, 3.0, IRON)
    along(b, "x", -59.8, 0.4, x0 + 6.4, x1 - 6.4, -1.0, 3.0, IRON)
    for x in (x0 + 5.0, -8.0, 8.0):
        b.box([x, (f - 1.0) / 2.0, -61.0], [1.0, -1.0 - f, 1.0], "#8a5a3a")
    # ---- the vats: a colour each, its pipe to the river, its wheel to turn
    spots = [(-10.6, -21.0), (10.6, -21.0), (-10.6, -30.0), (10.6, -30.0), (-10.6, -39.0), (10.6, -39.0)]
    for k, (x, z) in enumerate(spots):
        b.cyl([x, f + 2.0, z], [6.4, 4.0, 6.4], WOOD)
        for y in (0.7, 3.3):
            b.cyl([x, f + y, z], [6.7, 0.5, 6.7], IRON, material="metal")
        b.cyl([x, f + 4.02, z], [5.6, 0.1, 5.6], SIX[k], collide=False)
        top = -1.2 if z > -23 else (GF - 4.0 if z > PZ0 else 3.0)
        s = 1.0 if x > 0 else -1.0
        b.box([x - s * 4.2, (f + top) / 2.0, z], [0.9, top - f, 0.9], SIX[k])
        b.box([x - s * 3.6, f + 3.2, z], [1.6, 0.6, 0.6], SIX[k])
        for y in (f + 2.0, f + 6.4):
            b.box([x - s * 4.2, y, z], [1.3, 0.4, 1.3], BRASS, material="metal")
    # daylight from the glass floor in the garden, a lamp on every pier
    for x, z in ((x0, -62.5), (x1, -62.5)):
        facing = "x+" if x < 0 else "x-"
        wicks.append(lamp_niche(b, facing, x, z, 6.2))
    for x in (x0, x1):
        for z in (-21.0, -40.0):
            facing = "x+" if x < 0 else "x-"
            if x > 0 or z > -26:
                wicks.append(lamp_niche(b, facing, x, z, f + 6.4))
    for z in (-30.0, -52.0):
        for x in (-7.6, 7.6):
            y = GF - 4.0 if z > PZ0 else UP - 1.5
            drop = 1.7 if z > PZ0 else 9.0
            b.box([x, y - drop / 2.0, z], [0.14, drop, 0.14], IRON, collide=False)
            b.box([x, y - drop - 0.7, z], [1.2, 1.5, 1.2], LAMP, material="neon", collide=False)
            b.box([x, y - drop + 0.2, z], [1.7, 0.3, 1.7], BRASS, material="metal", collide=False)


# ================================================================ far off
def _hill(b: ArenaArea, x: float, z: float, w: float, d: float, h: float, c: Sequence[str], rng: random.Random, fort: bool = False) -> None:
    """A hill in courses, each narrower than the last, thorn trees on its
    ledges; an old fort along the top of some."""
    n = 6
    for k in range(n):
        f = 1.0 - 0.125 * k
        ox, oz = rng.uniform(-0.035, 0.035) * w, rng.uniform(-0.035, 0.035) * d
        y0, y1 = -3.0 - k * 0.13 - rng.uniform(0.0, 0.1), h * (1.0 - (1.0 - (k + 1) / n) ** 1.35)
        part = b.box([x + ox, (y0 + y1) / 2.0, z + oz], [w * f, y1 - y0, d * f], c[k % len(c)], collide=False, decal="rangmahal_hills")
        part["dw"] = 1
        if k < 5:
            for j in range(3):
                side = rng.choice((-1.0, 1.0))
                tx = x + ox + rng.uniform(-0.4, 0.4) * w * f
                tz = z + oz + side * d * f * 0.46
                s_ = rng.uniform(5.0, 9.0)
                b.box([tx, y1 + s_ * 0.4 - j * 0.14, tz], [s_, s_ * 0.8 + 0.2, s_], rng.choice(("#7a9a4a", "#93a850", "#5f8a44")), collide=False)
    if fort:
        f = 1.0 - 0.125 * (n - 1)
        fw, fd = w * f * 0.84, d * f * 0.84
        for sz in (-1.0, 1.0):
            b.box([x, h + 5.0, z + sz * fd / 2.0], [fw, 12.0, 4.0], "#f4bc98", collide=False)
        for sx in (-1.0, 1.0):
            b.box([x + sx * fw / 2.0, h + 5.0, z], [4.0, 12.4, fd - 4.0], "#f0b088", collide=False)
            for sz in (-1.0, 0.0, 1.0):
                b.cyl([x + sx * fw / 2.0, h + 6.0, z + sz * fd / 2.0], [12.0, 18.0, 12.0], ROSE, collide=False)
                b.add("hemi", [x + sx * fw / 2.0, h + 17.8, z + sz * fd / 2.0], [11.0, 6.0, 11.0], WHITE, collide=False)
        b.box([x, h + 9.0, z], [fw * 0.4, 22.0, fd * 0.44], ROSE_PALE, collide=False)
        b.box([x + fw * 0.3, h + 6.0, z], [fw * 0.24, 14.0, fd * 0.3], WHITE, collide=False)
        b.add("hemi", [x, h + 26.0, z], [fw * 0.26, 13.0, fw * 0.26], WHITE, collide=False)


def _backdrop(b: ArenaArea, rng: random.Random) -> None:
    """The Aravalli hills round the valley with old forts along their backs,
    the pink town past the gate, the far shore."""
    near = ["#e2b088", "#d8a07a", "#dcb27e", "#cfa070", "#e6bc94", "#d8a884"]
    far = ["#e4c2ac", "#dcb8a8", "#e0c4aa", "#d8b8a4", "#e8ccb8", "#dcbeac"]
    for x, z, w, d, h, fort in ((-200.0, -270.0, 170.0, 100.0, 62.0, False), (-62.0, -286.0, 170.0, 90.0, 48.0, False),
                                (76.0, -282.0, 200.0, 100.0, 78.0, True), (232.0, -250.0, 160.0, 120.0, 54.0, False),
                                (-262.0, -120.0, 100.0, 160.0, 50.0, False), (-276.0, 36.0, 110.0, 170.0, 70.0, True),
                                (-256.0, 190.0, 100.0, 120.0, 38.0, False), (330.0, -100.0, 110.0, 150.0, 60.0, False)):
        _hill(b, x, z, w, d, h, near, rng, fort)
    for x, z, w, d, h in ((-370.0, -210.0, 160.0, 200.0, 104.0), (400.0, 80.0, 120.0, 240.0, 96.0), (0.0, -400.0, 420.0, 90.0, 108.0),
                          (-130.0, 440.0, 260.0, 90.0, 52.0), (100.0, 450.0, 300.0, 90.0, 74.0), (-350.0, 350.0, 170.0, 150.0, 60.0),
                          (350.0, 350.0, 170.0, 170.0, 66.0)):
        _hill(b, x, z, w, d, h, far, rng)
    # ---- the town past the gate
    for i in range(44):
        col, row = i % 8, i // 8
        x = 160.0 + row * 17.0 + rng.uniform(-2.0, 2.0)
        z = -58.0 + col * 18.0 + rng.uniform(-2.0, 2.0)
        w, d, h = rng.uniform(10.0, 13.0), rng.uniform(10.0, 13.0), rng.uniform(12.0, 24.0) + row * 2.6
        c = rng.choice([ROSE, ROSE_PALE, "#ffb8a0", "#f8d8c0", ROSE_DEEP, "#ffd0a8"])
        part = b.box([x, h / 2.0 - 1.5, z], [w, h + 3.0, d], c, collide=False, decal="rangmahal_house")
        part["dw"] = 1
        b.box([x, h + 0.4, z], [w + 0.8, 0.8, d + 0.8], WHITE, collide=False)
        if i % 5 == 0:
            b.add("hemi", [x, h + 3.4, z], [6.4, 5.4, 6.4], WHITE, collide=False)
        elif i % 7 == 3:
            for k in range(4):
                b.box([x, h + 2.0 + k * 3.4, z], [7.0 - k * 1.7, 3.6, 7.0 - k * 1.7], "#fff0d8" if k % 2 else SIX[0], collide=False)
    # ---- across the lake: white houses, palms, a temple's steps
    for i in range(14):
        x = -230.0 + i * 34.0 + rng.uniform(-5.0, 5.0)
        w, h = rng.uniform(14.0, 24.0), rng.uniform(9.0, 20.0)
        part = b.box([x, h / 2.0 - 2.5, 368.0], [w, h + 3.0, 12.0], WHITE if i % 3 else ROSE_PALE, collide=False, decal="rangmahal_house")
        part["dw"] = 1
        if i % 4 == 1:
            b.add("hemi", [x, h + 1.4, 368.0], [9.0, 7.0, 9.0], WHITE, collide=False)
    b.box([0.0, -1.4, 372.0], [560.0, 3.0, 24.0], "#e2c08c", collide=False)


def _pavings(b: ArenaArea) -> None:
    """What is underfoot out of doors: the great rangoli drawn for the
    elephants, brick paths, low mounds of flowers; the powder already thrown."""
    # ---- the rangoli: a flower of powder forty across, in quarters
    cx, cz = 98.0, 10.0
    for k, (sx, sz) in enumerate(((-1.0, -1.0), (1.0, -1.0), (1.0, 1.0), (-1.0, 1.0))):
        turn = (0, 1, 2, 3)[k]
        part = b.box([cx + sx * 8.0, 0.03, cz + sz * 8.0], [16.0, 0.05, 16.0], "#f6e2c0", r=[0.0, -turn * math.pi / 2.0, 0.0],
                     collide=False, decal="rangmahal_rangoli")
        part["dw"] = 1
    # ---- paths of rose brick with white kerbs
    for x0, x1, z0, z1, way in ((-79.4, -74.0, 0.6, 7.4, "x"), (-102.6, -95.4, 25.6, 45.6, "z"), (74.0, 82.0, 0.0, 8.0, "x"),
                                (108.0, 116.0, -17.0, -6.0, "z"), (-99.6, -68.0, 62.0, 67.0, "x"), (84.0, 90.0, 45.0, 62.0, "z")):
        tiled(b, rect(x0, x1, z0, z1), 0.0, MARBLE_WARM, "rangmahal_check", 7.0)
        for f, at, lo, hi in ((("z+", z1, x0, x1), ("z-", z0, x0, x1)) if way == "x" else (("x+", x1, z0, z1), ("x-", x0, z0, z1))):
            ox, oz = OUT[f]
            p = [at + ox * 0.3, 0.18, (lo + hi) / 2.0] if ox else [(lo + hi) / 2.0, 0.18, at + oz * 0.3]
            b.box(p, [0.6, 0.36, hi - lo] if ox else [hi - lo, 0.36, 0.6], WHITE)
    # ---- mounds, so that no lawn or yard lies flat
    for x, z, y, r, c in ((-72.0, 52.0, 0.0, 5.0, SIX[2]), (70.0, 48.0, 0.0, 6.0, SIX[5]),
                          (72.0, 60.0, 0.0, 5.0, SIX[1]), (104.0, 37.0, 0.0, 3.6, SIX[0]), (-52.0, -58.0, UP, 6.0, SIX[4]), (-52.0, -84.0, UP, 6.4, SIX[2]),
                          (53.0, -84.0, UP, 6.4, SIX[1]), (54.0, -58.0, UP, 6.0, SIX[5]), (-104.0, -44.0, UP, 4.0, SIX[1]), (104.0, -88.0, UP, 6.0, SIX[0]),
                          (78.0, -90.0, UP, 5.4, SIX[2]), (76.0, -58.0, UP, 5.0, SIX[4])):
        for k in range(3):
            q = r * (1.0 - 0.3 * k)
            b.box([x, y + 0.45 + k * 0.9, z], [2 * q, 0.9, 2 * q], ("#4aa84a", "#63bc55", c)[k], studs=True)


# ================================================================== marks
# the bowls a guest can dip their hands in: (x, floor, z, colour)
BOWLS = [(-39.4, GF, 33.0, 1), (39.4, GF, 33.0, 4), (-29.0, GF, -33.6, 0), (29.0, GF, -33.6, 3), (-45.6, GF, 26.6, 2), (45.0, GF, -12.0, 5),
         (-38.4, F1, -28.6, 5), (38.4, F1, -28.6, 2), (-27.0, COOL, -4.0, 4), (27.4, COOL, 0.0, 1), (-7.4, UP, -89.2, 0), (84.6, UP, -47.0, 3),
         (-88.0, UP, -76.4, 1), (-75.6, 0.0, 15.6, 5), (-84.0, 0.0, 57.6, 2), (77.6, 0.0, 30.0, 0), (105.0, 0.0, -10.4, 4), (-20.0, GF, 63.6, 3),
         (20.0, GF, 63.6, 2), (-33.2, 2.0, 98.0, 5), (-55.0, ROOF, 4.0, 1), (55.0, ROOF, 4.0, 3)]
VATS = [(-10.6, -21.0), (10.6, -21.0), (-10.6, -30.0), (10.6, -30.0), (-10.6, -39.0), (10.6, -39.0)]
# where a cloud of powder can go up: (x, floor, z, how wide)
CLOUDS = [(-25.6, 0.0, 6.0, 8.0), (25.6, 0.0, -6.0, 8.0), (0.0, 0.0, 19.6, 8.0), (-12.0, GF, -32.0, 7.5), (12.0, GF, -32.0, 7.5), (0.0, COOL, 12.6, 7.0),
          (-38.4, GF, 8.0, 7.0), (38.4, GF, 8.0, 7.0), (0.0, GF, 32.4, 7.5), (-22.0, GF, 62.0, 8.0), (22.0, GF, 62.0, 8.0), (-52.0, GF, 66.0, 8.0),
          (52.0, GF, 66.0, 8.0), (-52.0, F1, -25.0, 7.5), (52.0, F1, -25.0, 7.5), (-50.0, ROOF, 14.0, 8.5), (50.0, ROOF, 14.0, 8.5), (0.0, ROOF, 32.0, 7.0),
          (-72.6, 0.0, 22.0, 8.0), (-99.0, 1.6, 6.0, 8.5), (-84.0, 0.0, 47.0, 9.0), (-94.0, 0.0, -20.0, 8.0), (92.0, 0.0, 4.0, 9.0), (104.0, 0.0, 14.0, 9.0),
          (84.0, 0.0, 52.0, 8.0), (80.0, 0.0, -14.0, 8.0), (-7.0, UP, -70.0, 8.0), (7.0, UP, -54.0, 8.0), (0.0, UP + 3.0, -110.0, 9.0), (-36.0, UP, -70.0, 8.0),
          (36.0, UP, -70.0, 8.0), (-84.0, UP, -70.0, 9.0), (-99.0, UP, -100.0, 9.0), (80.0, UP, -70.0, 9.0), (100.0, UP, -92.0, 9.0), (-46.7, 2.0, 97.4, 7.0)]


def _spot(b: ArenaArea, x: float, y: float, z: float) -> Tuple[float, float]:
    return clear_spot(b, x, y, z)


def _marks(b: ArenaArea) -> None:
    g, u, r = GF, F1, ROOF
    # the guests start round the south arcade and down the tiers, the pool
    # below them, the water-stair before them
    for i in range(8):
        x = -17.5 + i * 5.0
        b.team_spawn("start", x, 0.0, 19.6, yaw=math.pi)
        b.team_spawn("start", (-30.6, -26.0, -21.4, -4.4, 4.4, 21.4, 26.0, 30.6)[i], g, 32.6, yaw=math.pi)
    # ---- the bowls: somebody stands beside one to dip
    for x, y, z, k in BOWLS:
        thali(b, x, z, y, k)
    for x, y, z, k in BOWLS:
        sx, sz = _spot(b, x + (2.9 if x < 0 else -2.9), y, z)
        b.mark("bowl", sx, y, sz, c=k, at=b.at(x, y + 2.6, z))
    for k, (x, z) in enumerate(VATS):
        sx, sz = _spot(b, x + (5.6 if x < 0 else -5.6), COOL, z)
        b.mark("bowl", sx, COOL, sz, c=k, at=b.at(x, COOL + 4.0, z), r=6.6)
    for x, y, z, wide in CLOUDS:
        cx, cz = _spot(b, x, y, z)
        b.mark("cloud", cx, y, cz, r=wide)
    rooms: List[Tuple[str, float, float, float, List[Tuple[float, float]]]] = [
        # the court and its ring
        ("the Court of Colours", 0.0, 0.0, 19.6, [(-25.6, 12.0), (25.6, 12.0), (-25.6, -14.0), (25.6, -14.0)]),
        ("the lotus pool", 0.0, COOL, 13.4, [(-14.0, 6.0), (14.0, 6.0), (0.0, -13.4)]),
        ("the south arcade", 0.0, g, 32.4, [(-24.0, 32.4), (24.0, 32.4)]),
        ("the west arcade", -38.4, g, -2.0, [(-38.4, 14.0), (-38.4, -28.0)]),
        ("the east arcade", 38.4, g, -2.0, [(38.4, 14.0), (38.4, -28.0)]),
        ("the river steps", 0.0, g, -31.8, [(-18.0, -31.8), (18.0, -31.8)]),
        # the ground floor
        ("the Durbar Hall", 3.0, g, 44.0, [(16.6, 42.0), (-10.0, 41.0), (13.0, 51.0)]),
        ("the Hall of Mirrors", -32.0, g, 41.4, [(-41.0, 47.0), (-23.0, 54.0)]),
        ("the portrait gallery", 32.0, g, 41.4, [(41.0, 47.0), (23.0, 54.0)]),
        ("the kitchen of sweets", -48.4, g, 21.0, [(-57.0, 28.0), (-46.0, 13.0)]),
        ("the Tulsi Porch", -47.0, g, 0.0, [(-59.0, 5.0)]),
        ("the robing room", -49.6, g, -20.0, [(-47.0, -16.4), (-54.0, -32.0)]),
        ("the treasury", 47.6, g, 21.0, [(56.4, 31.6), (56.4, 11.6)]),
        ("the Tripolia", 45.4, g, 4.4, [(59.6, -5.0)]),
        ("the map room", 46.0, g, -20.0, [(59.4, -32.0), (59.4, -11.4)]),
        ("the west stair", -48.0, g, 47.6, [(-48.0, 39.6)]),
        ("the east stair", 48.0, g, 47.6, [(48.0, 39.6)]),
        # upstairs
        ("the bangle room", -46.4, u, 21.0, [(-60.4, 14.6), (-60.4, 33.0)]),
        ("the rose bath", -45.8, u, 1.0, [(-56.0, 9.2), (-55.0, -11.0)]),
        ("the Zenana Terrace", -52.0, u, -27.0, [(-46.0, -17.0), (-59.6, -23.0)]),
        ("the west gallery", -38.4, u, 2.0, [(-38.4, 18.0), (-38.4, -20.0)]),
        ("the Lattice Gallery", 0.0, u, 34.0, [(-19.0, 34.0), (19.0, 34.0)]),
        ("the east gallery", 38.4, u, 2.0, [(38.4, 18.0), (38.4, -20.0)]),
        ("the Maharani's chamber", -39.4, u, 41.0, [(-41.0, 54.0), (-23.4, 53.0)]),
        ("the Maharaja's study", 38.0, u, 45.0, [(41.0, 54.0), (23.4, 53.0)]),
        ("the banquet room", 45.2, u, 22.0, [(45.2, 32.0), (45.0, 7.4)]),
        ("the toy room", 49.0, u, -4.0, [(54.0, 1.0), (54.4, -10.6)]),
        ("the Falcon Terrace", 52.0, u, -27.0, [(46.0, -31.0), (59.6, -23.0)]),
        ("the west landing", -48.0, u, 47.6, [(-48.0, 39.0)]),
        ("the east landing", 48.0, u, 47.6, [(48.0, 39.0)]),
        # the roofs
        ("the Kite Terrace", -48.0, r, 12.0, [(-59.0, 30.0), (-38.6, -20.0)]),
        ("the Pigeon Terrace", 48.0, r, 12.0, [(59.0, 30.0), (38.6, -20.0)]),
        ("the roof walk", 0.0, r, 32.2, [(-26.0, 47.0), (26.0, 47.0)]),
        ("the Moon Room", -47.6, r, 47.6, [(-48.4, 39.6)]),
        ("the top of the Moon Tower", -47.4, MOON, 47.0, [(-47.4, 39.6)]),
        # below
        ("the Blue Room", -38.0, COOL, -14.0, [(-30.0, 8.0), (-56.0, 8.0), (-48.0, -30.0)]),
        ("the Water Hall", 7.4, COOL, 36.0, [(-31.0, 25.0), (31.0, 25.0), (-18.0, 51.0)]),
        ("the Rosewater Vaults", 48.6, COOL, 4.0, [(31.0, 6.0), (47.6, -28.6), (34.0, -14.0)]),
        ("the Colour Works", 0.0, COOL, -34.0, [(0.0, -21.0), (17.6, -31.0)]),
        ("the gangway", 0.0, 0.0, -63.0, [(-12.0, -63.0)]),
        ("the gallery under the lake", 0.0, DEEP, 88.0, [(0.0, 72.0), (0.0, 111.0)]),
        ("the Column of Fish", -30.0, DEEP, 111.0, [(-40.8, 113.0)]),
        # the lake side
        ("the terrace", 0.0, g, 62.2, [(-30.0, 62.2), (30.0, 62.2)]),
        ("the west bastion", -52.0, g, 63.0, [(-42.0, 74.0)]),
        ("the east bastion", 52.0, g, 63.0, [(42.0, 74.0)]),
        ("the Lake Pavilion", -46.8, 2.0, 97.4, [(-46.8, 123.8), (-60.4, 110.6), (-33.4, 111.0)]),
        ("the landing stage", 46.0, 0.0, 90.0, [(56.0, 90.0)]),
        # the west garden
        ("the Monsoon Pavilion", -97.0, 1.6, 8.6, [(-103.6, 10.0)]),
        ("the swing court", -84.0, 0.0, 45.4, [(-70.0, 57.0), (-97.0, 58.0)]),
        ("the kitchen yard", -79.0, 0.0, 41.6, [(-91.0, 26.8)]),
        ("the west garden", -73.0, 0.0, -14.0, [(-78.0, -27.0), (-108.0, -22.0), (-120.6, 33.6)]),
        # the elephant court
        ("the elephant court", 91.0, 0.0, 6.0, [(84.0, -14.6), (113.0, 33.0)]),
        ("the stables", 84.6, 0.0, -28.0, [(84.0, -22.6)]),
        ("the Elephant Gate", 112.0, 0.0, 10.0, [(113.0, -9.0)]),
        ("the motor house", 94.4, 0.0, 61.6, [(118.0, 50.0), (100.0, 44.4)]),
        ("the palm shore", 84.0, 0.0, 76.0, [(118.0, 76.0)]),
        ("the flower shore", -84.0, 0.0, 76.4, [(-118.0, 76.4)]),
        # the upper garden
        ("the upper garden", -7.0, UP, -70.0, [(7.0, -84.0), (-36.0, -70.0), (36.0, -70.0)]),
        ("the Sluice House", 11.4, UP, -44.0, [(28.0, -45.6)]),
        ("the Music Pavilion", 0.0, UP + 3.0, -98.6, [(-12.0, -104.0), (12.0, -104.0), (-22.0, -120.6)]),
        ("the rose garden", -99.0, UP, -99.0, [(-99.0, -119.0), (-73.6, -99.0)]),
        ("the drying ground", -92.0, UP, -56.0, [(-108.0, -48.0), (-108.0, -66.0)]),
        ("the observatory", 81.0, UP, -84.0, [(102.0, -80.0), (72.0, -62.0), (84.0, -120.0)]),
        ("the Stair of the Sun", 91.5, UP + 21.0, -84.4, []),
        ("the bowl of the sky", 108.0, UP + 0.25, -108.0, []),
        ("the stable roof", 84.0, UP, -28.0, [(98.0, -28.0)]),
    ]
    for name, x, y, z, clues in rooms:
        room(b, name, x, y, z, clues, snap=True)
    for name, x, y, z in (("the ghats", 0.0, 0.0, 73.0), ("the causeway", -46.5, 1.0, 91.0), ("the lake", 20.0, BED, 104.0), ("the lake", -100.0, BED, 104.0),
                          ("the lake", 96.0, BED, 104.0), ("the hidden arch", 0.0, COOL, -17.0)):
        b.landmarks.append({"p": b.at(x, y, z), "name": name})
    # ---- every way between floors
    ways = [((0.0, 0.0, 20.4), (0.0, g, 31.4)), ((-26.4, 0.0, 0.0), (-37.6, g, 0.0)), ((26.4, 0.0, 0.0), (37.6, g, 0.0)),
            ((-10.0, 0.0, -20.0), (-10.0, g, -31.4)), ((10.0, 0.0, -20.0), (10.0, g, -31.4)),
            ((-19.5, COOL, 1.4), (-19.5, 0.0, -18.2)), ((19.5, COOL, 1.4), (19.5, 0.0, -18.2)),
            ((-59.0, COOL, -2.6), (-59.0, g, -31.0)), ((60.0, COOL, -28.5), (82.2, 0.0, -28.5)),
            ((0.0, DEEP, 66.4), (0.0, COOL, 53.4)), ((-40.8, DEEP, 110.0), (-40.8, 2.0, 105.0)),
            ((-19.0, COOL, -23.6), (-19.0, 0.0, -45.4)), ((19.0, 0.0, -62.6), (19.0, UP, -39.8)),
            ((-10.4, g, -33.6), (-10.4, UP, -48.4)), ((10.4, g, -33.6), (10.4, UP, -48.4)),
            ((-49.0, g, -33.4), (-49.0, UP, -48.2)), ((49.0, g, -33.4), (49.0, UP, -48.2)),
            ((-58.0, UP, -48.8), (-58.0, u, -33.6)), ((58.0, UP, -48.8), (58.0, u, -33.6)),
            ((-76.4, 0.0, 0.0), (-61.4, g, 0.0)), ((76.4, 0.0, 0.0), (61.4, g, 0.0)), ((-82.0, 0.0, 26.9), (-67.4, g, 26.9)),
            ((-88.0, 0.0, -14.8), (-88.0, UP, -38.4)), ((112.0, 0.0, -14.8), (112.0, UP, -38.4)),
            ((0.0, BED, 82.4), (0.0, g, 64.0)), ((-46.5, 1.0, 90.0), (-46.5, g, 77.6)), ((49.5, 0.0, 88.6), (49.5, g, 77.6)),
            ((91.5, UP, -49.8), (91.5, UP + 21.0, -84.0))]
    for sx in (-1.0, 1.0):
        a, c = sx * 60.1, sx * 54.3
        ways += [((a, g, 54.4), (c, u, 54.4)), ((a, u, 54.4), (c, r, 54.4))]
    ways.append(((-60.1, r, 54.4), (-54.3, MOON, 54.4)))
    for low, high in ways:
        lx, lz = _spot(b, low[0], low[1], low[2])
        hx, hz = _spot(b, high[0], high[1], high[2])
        stair(b, (lx, low[1], lz), (hx, high[1], hz))
    b.camera(0.0, 46.0, 118.0, 0.0, 16.0, 20.0)
    b.camera(-26.0, 24.0, -46.0, 12.0, 4.0, 22.0)
    b.camera(-64.0, 14.0, 34.0, -104.0, 5.0, 0.0)
    b.camera(60.0, 24.0, 36.0, 108.0, 8.0, 0.0)
    b.extra.update({"accent": SIX[1], "twist": "powder", "round_seconds": 190.0})


# =================================================================== rigs
def _rigs(b: ArenaArea, wicks: Sequence[Tuple[float, float, float]], rng: random.Random) -> None:
    """Everything that moves.  Those drawn from the middle of the map take
    their places in its own coordinates (see the script)."""
    def r(kind: str, x: float = 0.0, y: float = 0.0, z: float = 0.0, yaw: float = 0.0, **kw: Any) -> None:
        rig(b, "rangmahal_" + kind, x, y, z, yaw, **kw)
    r("river", 0.0, 0.0, -20.0)
    r("lotus", 0.0, COOL, 0.0)
    r("works", 0.0, -2.4, -53.0, vats=[[x, z] for x, z in VATS], f=COOL)
    r("rain", MONSOON[0], 1.6 + 10.6, MONSOON[1], w=-0.9)
    for x, z, yaw, k in ELEPHANTS:
        r("elephant", x, 0.0, z, yaw, k=k)
    for x, y, z, yaw, k in ((-14.0, UP, -80.0, 0.4, 0), (47.0, UP, -80.0, 2.0, 1), (-70.0, 0.0, -20.0, 1.2, 2), (-24.0, UP + 3.0, -108.0, 0.0, 3), (100.0, UP, -58.0, 2.6, 4)):
        r("peacock", x, y, z, yaw, k=k)
    r("throne", -DX + H + 0.8, GF + 6.0, 50.2)
    r("monkeys", -63.6, ROOF + 3.3, 20.0, path=[(-63.6, ROOF + 3.3, -12.0), (-63.6, ROOF + 3.3, 34.0)], q=(-67.0, GF, 29.0))
    r("swan", 106.6, 0.0, 53.5, -math.pi / 2.0)
    r("train", (TABLE[0] + TABLE[1]) / 2.0, F1 + 2.6, (TABLE[2] + TABLE[3]) / 2.0, w=(TABLE[1] - TABLE[0]) / 2.0 - 0.7, d=(TABLE[3] - TABLE[2]) / 2.0 - 0.7)
    r("dancers", 0.0, UP + 3.0, -110.6, n=7, r=6.6)
    for x, z, yaw, k in ((-6.6, -118.4, 0.3, 0), (-2.2, -118.8, 0.1, 1), (2.2, -118.8, -0.1, 2), (6.6, -118.4, -0.3, 3)):
        r("musician", x, UP + 3.0, z, yaw, k=k)
    for x, y, z, yaw, k in ((-24.4, GF, 34.6, math.pi, 0), (24.4, GF, 34.6, math.pi, 1), (119.6, 24.0, 6.6, -math.pi / 2.0, 2), (119.6, 24.0, 13.4, -math.pi / 2.0, 3)):
        r("drummer", x, y, z, yaw, k=k)
    r("swing", -90.0, 14.6, 50.0, k=0)
    r("swing", -78.0, 14.6, 55.0, k=1)
    r("washing", -100.0, UP + 8.3, -56.0, xs=[-116.0, -100.0, -84.0])
    for x, y, z, yaw, w_, seat in ((-8.6, 34.0, 47.0, 0.0, 9.0, (-6.8, GF, 37.9)), (9.4, 34.0, 47.0, 0.0, 9.0, (6.8, GF, 37.9)),
                                   (-32.0, C1, 50.0, 0.0, 7.0, (-41.6, F1, 38.4)), (32.0, C1, 48.0, 0.0, 7.0, (22.4, F1, 47.4)),
                                   (-50.6, GF - 4.0, -20.0, math.pi / 2.0, 7.0, (-54.0, COOL, -30.6)), (-50.6, GF - 4.0, 0.0, math.pi / 2.0, 7.0, (-54.0, COOL, 10.6))):
        r("punkah", x, y, z, yaw, w=w_, seat_p=seat)
    r("bed", -32.0, F1 + 11.2, 47.0, silver=1, drop=9.4, w=7.2, d=4.8)
    r("bed", -50.6, 1.6, -20.0, silver=0, drop=10.0, w=3.2, d=5.8)
    r("bed", -50.6, 1.6, 0.0, silver=0, drop=10.0, w=3.2, d=5.8)
    for x, z, k in ((-58.6, 24.0, 0), (-52.0, -9.0 + 13.0, 1), (-60.0, 8.0, 2), (-46.0, 32.0, 3)):
        r("kite", x, ROOF, z, k=k)
    r("pigeons", 52.0, ROOF, 22.0, n=26)
    r("dove", 0.0, 0.0, 0.0, path=[(0.0, COOL + 17.8, 0.0), (-34.7, ROOF + 3.6, 0.0), (-46.8, 34.0, 110.7), (0.0, 58.0, 47.0), (-99.0, 31.0, 6.0), (0.0, UP + 24.0, -111.0),
                                   (91.5, UP + 34.0, -85.4), (34.7, ROOF + 3.6, 10.0)])
    r("fish", 0.0, 0.0, 100.0)
    r("column", (SHAFT[0] + SHAFT[1]) / 2.0, DEEP + 1.4, (SHAFT[2] + SHAFT[3]) / 2.0, h=22.0)
    r("koi", 0.0, COOL + 0.4, 35.0, w=2.2, d=10.0, n=7)
    r("koi", MONSOON[0], -1.4, MONSOON[1], w=16.0, d=16.0, n=9, keep=9.4)
    r("lotuses", MONSOON[0], -0.9, MONSOON[1], pts=[(MONSOON[0] + dx, -0.9, MONSOON[1] + dz) for dx, dz in
      ((-14.0, -14.0), (-12.0, -15.6), (13.6, 14.4), (-14.8, 9.0), (-13.4, 12.6), (12.0, -14.0), (-15.0, -4.0), (14.6, -10.8))])
    r("lotuses", -12.0, LAKE_Y, 90.0, pts=[(-20.0 + k * 5.4, LAKE_Y, 88.0 + (k * 37 % 11)) for k in range(4)])
    r("lotuses", 85.0, LAKE_Y, 94.0, pts=[(70.0 + k * 6.0, LAKE_Y, 90.0 + (k * 29 % 13)) for k in range(6)])
    r("lotuses", -94.0, LAKE_Y, 92.0, pts=[(-110.0 + k * 6.6, LAKE_Y, 88.0 + (k * 31 % 12)) for k in range(6)])
    r("tank", 0.0, COOL + 0.68, 34.0, pts=[(0.0, COOL + 0.68, 27.0), (0.8, COOL + 0.68, 33.0), (-0.8, COOL + 0.68, 40.0)])
    r("barge", 32.0, LAKE_Y, 92.0, 0.12)
    r("boats", 20.0, LAKE_Y, 122.0, span=130.0)
    r("sweets", -61.2, GF + 4.05, 15.6, pts=[(-61.2, GF + 4.05, z) for z in (11.4, 15.6, 19.8)])
    r("stills", 56.4, COOL, -8.4, pts=[(56.4, COOL, z) for z in STILLS], chute_p=(30.0, TIERA - 5.4, -25.0))
    r("garlands", 0.0, 0.0, 0.0, runs=[[-34.0, 27.4, z, 34.0, 27.4, z] for z in (-26.0, -13.0, 0.0, 13.0, 24.0)])
    r("mirrors", -32.0, GF, 46.7, w=11.4, d=10.1, h=12.2)
    r("sundial", 91.5, UP, -67.5, w=3.5)
    r("guard", 59.0, GF, 5.6, math.pi / 2.0)
    r("portrait", 32.0, GF + 6.4, PZ1 - T - 0.3)
    r("crowd", 0.0, 0.0, 0.0, pts=[(-34.0 + 1.6 - 5.0, ROOF, z) for z in (-10.0, 6.0, 20.0)] + [(34.0 + 3.4, ROOF, z) for z in (-12.0, 4.0, 18.0)]
      + [(x, ROOF, 30.6) for x in (-22.0, -9.0, 9.0, 22.0)], look=[0.0, 0.0])
    r("shafts", 0.0, 0.0, 0.0, pts=[(x, GF - 4.1, z) for x, z in ((-50.0, -12.0), (-38.0, 8.0), (50.0, -12.0), (38.0, 8.0), (-18.0, 44.0), (18.0, 44.0))]
      + [(-19.0, UP - 1.4, -50.0)], f=COOL)
    r("puppets", 59.9, F1 + 0.6, -9.6)
    r("parrots", -107.0, 17.0, 53.0, n=7)
    r("banners", 0.0, 0.0, 0.0, pts=[(0.0, 58.4, 47.0), (-53.6, 74.0, 46.8), (124.6, 44.6, 10.0), (-46.8, 34.6, 110.7), (0.0, UP + 23.0, -111.0)])
    r("farside", 0.0, 0.0, 330.0)
    r("butterflies", 0.0, UP, -70.0, pts=[(-28.0, UP + 4.0, -83.0), (28.0, UP + 4.0, -83.0), (-35.0, UP + 4.0, -57.0), (35.0, UP + 4.0, -57.0), (-87.0, UP + 3.0, -108.0)])
    r("hookah", 21.0, F1, 53.6)
    r("falcons", 54.0, F1 + 4.1, -20.0, pts=[(49.6 + k * 4.4, F1 + 4.1, -20.0) for k in range(3)])
    r("bath", -55.0, F1 + 1.7, -0.8, w=3.9, d=6.0)
    r("glints", 58.0, GF + 3.0, 21.0, pts=[(60.3, GF + 2.9, z) for z in (14.0, 20.6, 27.2)] + [(52.0, GF + 3.6, z) for z in (13.6, 30.4)])
    # ---- the world's own people and lights
    r("flames", 0.0, 0.0, 0.0, pts=list(wicks))
    rig(b, "wd_npc", -58.2, GF, 11.4, -math.pi / 2.0, act="stir", look="cook", top=4.0, seed=1)
    rig(b, "wd_npc", -58.2, GF, 19.8, -math.pi / 2.0, act="stir", look="cook", top=4.0, seed=4)
    rig(b, "wd_npc", 41.6, COOL, -19.0, math.pi / 2.0, act="work", style="sew", look="fellah", top=3.2, seed=2)
    rig(b, "wd_npc", 7.0, COOL, -44.0, -2.4, act="sweep", look="fellah", seed=5)
    rig(b, "wd_npc", -73.4, UP, -57.0, 0.0, act="mop", look="fellah", seed=3)
    rig(b, "wd_npc", 103.6, 4.5, 26.6, -1.9, act="wave", look="fellah", seed=6)
    rig(b, "wd_npc", 104.0, 0.0, 59.4, 0.0, act="work", style="sew", look="worker", top=3.2, seed=7)
    rig(b, "wd_npc", 32.0, F1, 45.6, 0.0, act="read", look="gent", seed=8)
    rig(b, "wd_npc", -49.4, ROOF, 55.0, 0.0, act="watch", look="scientist", seed=9)
    rig(b, "wd_walker", 0.0, 0.0, 0.0, path=[(-38.4, F1, -30.0), (-38.4, F1, 32.6), (38.4, F1, 32.6), (38.4, F1, -30.0)], look="maid", carry="tray", speed=4.2, seed=2)
    rig(b, "wd_walker", 0.0, 0.0, 0.0, path=[(-30.0, GF, 62.4), (30.0, GF, 62.4)], look="guard", carry="stick", speed=3.6, seed=5)
    rig(b, "wd_walker", 0.0, 0.0, 0.0, path=[(-60.0, UP, -70.0), (-12.0, UP, -70.0)], look="gardener", carry=None, speed=3.4, seed=7)
    rig(b, "wd_smoke", -86.5, 2.9, 35.0, n=6, rise=10.0, spread=1.4, size=1.2, colour="#e8e0d8", a=0.3)
    rig(b, "wd_birds", 0.0, 74.0, 0.0, n=9, r=70.0, colour="#5a4a44", seed=4, speed=0.16)
    rig(b, "wd_weather", 0.0, 0.0, 0.0, weather="petals", density=0.8, wind=[0.5, -0.3],
        inside=[[-PX, PX, SZ, PZ1, -20.0, HALL_TOP], [-PX, -WX, PZ0, PZ1, -20.0, F1 - 0.5], [WX, PX, PZ0, PZ1, -20.0, F1 - 0.5], [-PX, -OX, -14.0, PZ1, -20.0, ROOF - 0.5],
                [OX, PX, -14.0, PZ1, -20.0, ROOF - 0.5], [-108.0, -90.0, -3.0, 15.0, 0.0, 13.0], [-70.0, 70.0, 56.0, 130.0, -20.0, -4.0]])
    # ---- where the palace gets stained: a third of these at every Holi
    pts, sizes, faces, hues = [], [], [], []

    def stain(x: float, y: float, z: float, f: int, size: float) -> None:
        pts.append((x, y, z))
        sizes.append(round(size, 1))
        faces.append(f)
        hues.append(rng.randrange(6))
    for _ in range(26):
        side = rng.randrange(4)
        a = rng.uniform(-1.0, 1.0)
        if side < 2:
            stain((-1 if side else 1) * rng.uniform(23.8, 27.4), 0.0, a * 20.0, 0, rng.uniform(3.4, 6.6))
        else:
            stain(a * 27.0, 0.0, rng.uniform(17.6, 21.4) * (1 if side == 2 else -1) if abs(a * 27.0) > 6 else 19.6, 0, rng.uniform(3.4, 6.6))
    for _ in range(18):
        sx = rng.choice((-1.0, 1.0))
        stain(sx * rng.uniform(36.6, 40.6), GF, rng.uniform(-34.0, 26.0), 0, rng.uniform(3.4, 6.0))
    for _ in range(10):
        stain(rng.uniform(-24.0, 24.0), GF, rng.uniform(30.6, 34.4), 0, rng.uniform(3.0, 5.0))
    for _ in range(16):
        sx = rng.choice((-1, 1))
        z = rng.choice((-31.0, -26.0, -12.0, 11.4, 14.4, 27.4))
        stain(sx * (WX - H - 0.16), GF + rng.uniform(3.0, 8.0), z + rng.uniform(-0.8, 0.8), 1 if sx < 0 else 2, rng.uniform(3.0, 5.4))
    for _ in range(12):
        stain(rng.choice((-26.0, -22.4, -7.0, 7.0, 22.4, 26.0)) + rng.uniform(-0.5, 0.5), GF + rng.uniform(3.0, 8.0), SZ - H - 0.16, 3, rng.uniform(2.6, 4.6))
    for _ in range(14):
        stain(rng.uniform(-34.0, 34.0), GF, rng.uniform(60.0, 64.0), 0, rng.uniform(3.0, 6.0))
    for x, z in ((-76.0, -6.0), (-72.0, 18.0), (-84.0, 46.0), (92.0, 4.0), (104.0, 16.0), (86.0, 36.0)):
        stain(x, 0.0, z, 0, 7.0)
    for _ in range(12):
        sx = rng.choice((-1.0, 1.0))
        stain(sx * rng.uniform(5.6, 9.0), UP, rng.uniform(-88.0, -48.0), 0, rng.uniform(3.0, 5.6))
    r("stains", 0.0, 0.0, 0.0, pts=pts, s=sizes, f=faces, c=hues)


def _finery(b: ArenaArea, rng: random.Random) -> None:
    """The court as the morning finds it: inlaid marble on the tiers, great
    heaps of powder, pots, petals strewn, the sun through the arches -- and a
    splash or two, because somebody could not wait."""
    # ---- the tiers' marble
    for r in (rect(-AX, -BX - 0.8, -AZ, AZ), rect(BX + 0.8, AX, -AZ, AZ), rect(-BX - 0.8, BX + 0.8, BZ + 0.8, AZ), rect(-BX - 0.8, -CH - 0.3, -AZ, -BZ - 0.8),
              rect(CH + 0.3, BX + 0.8, -AZ, -BZ - 0.8)):
        tiled(b, r, TIERB, "#fff6e8", "rangmahal_inlay", 6.6)
    for r in (rect(-OX, -AX, -OZ, OZ), rect(AX, OX, -OZ, OZ), rect(-AX, AX, AZ, OZ), rect(-AX, -CH - 0.3, -OZ, -AZ), rect(CH + 0.3, AX, -OZ, -AZ)):
        tiled(b, r, TIERA, "#fff0dc", "rangmahal_check", 5.0)
    # ---- the ring
    for sx in (-1.0, 1.0):
        lo, hi = sorted((sx * (OX + 0.1), sx * (WX - H)))
        tiled(b, rect(lo, hi, PZ0 + 0.1, SZ - H), GF, "#fff6e8", "rangmahal_star", 7.4)
        lo, hi = sorted((sx * (CH + 0.1), sx * (OX + 0.1)))
        tiled(b, rect(lo, hi, PZ0 + 0.1, -OZ - 0.1), GF, "#fff6e8", "rangmahal_star", 7.6)
        for k in range(6):
            z0, z1 = PZ0 + 0.4 + 12.0 * k, PZ0 + 0.4 + 12.0 * (k + 1)
            lo, hi = sorted((sx * (OX + 1.3), sx * (WX - H)))
            bx(b, lo, hi, C0 - 0.05, C0, z0, min(z1, SZ - H), "#1d3f8f", collide=False, decal="rangmahal_night")["dw"] = 1
    tiled(b, rect(-OX - 0.1, OX + 0.1, OZ + 0.1, SZ - H), GF, "#fff6e8", "rangmahal_star", 7.6)
    for k in range(6):
        a0, a1 = -OX - 1.3 + (2 * OX + 2.6) * k / 6.0, -OX - 1.3 + (2 * OX + 2.6) * (k + 1) / 6.0
        bx(b, a0, a1, C0 - 0.05, C0, OZ + 1.3, SZ - H, "#1d3f8f", collide=False, decal="rangmahal_night")["dw"] = 1
    # ---- the great heaps at the tiers' corners, smaller ones by the water
    for x, z, k in ((-31.4, 25.4, 1), (31.4, 25.4, 0), (-31.4, -25.4, 4), (31.4, -25.4, 2)):
        heap(b, x, z, TIERA, k, 4.0)
    for x, z, k in ((-20.0, 25.4, 5), (20.0, 25.4, 3), (-20.6, -25.4, 3), (20.6, -25.4, 5)):
        heap(b, x, z, TIERA, k, 3.0)
    for sx in (-1.0, 1.0):
        for z, k in ((-20.6, 0), (20.6, 1), (13.0, 2), (-13.4, 1)):
            pot(b, sx * 31.6, z * 1.0, TIERA, SIX[k if sx < 0 else (k + 2) % 6], 0.9)
    # ---- petals and the first splashes
    for x, y, z, w_ in ((-8.0, 0.0, 19.4, 5.0), (11.0, 0.0, 20.0, 5.4), (-25.4, 0.0, -4.0, 5.0), (25.4, 0.0, 9.0, 5.0), (-14.0, GF, -31.6, 5.0), (15.6, GF, -32.4, 5.4),
                        (-38.6, GF, 20.0, 5.0), (38.2, GF, -14.0, 5.0), (0.0, GF, 61.6, 6.0), (-14.0, GF, 63.0, 5.0), (7.0, UP, -62.0, 4.6), (-7.0, UP, -80.0, 4.6),
                        (3.0, GF, 40.6, 5.0), (-38.4, F1, 10.0, 5.0), (38.4, F1, -8.0, 5.0), (-72.0, 0.0, 4.6, 5.0), (-46.6, 2.0, 98.0, 5.4), (13.6, COOL, 13.4, 4.4)):
        on_floor(b, x, y, z, w_, w_, "rangmahal_petals", 0.075, rng.randrange(4))
    for x, y, z, w_, k in ((-24.6, 0.0, 15.6, 5.0, 1), (16.0, 0.0, 19.0, 4.4, 0), (-30.0, GF, -31.4, 5.6, 4), (30.6, GF, -31.0, 5.0, 2), (39.0, GF, 27.0, 4.6, 4),
                           (-39.0, GF, 28.0, 5.0, 1), (104.0, 0.0, 20.0, 7.0, 5), (-77.0, 0.0, 12.0, 6.0, 5), (6.6, UP, -87.0, 4.4, 0), (-18.0, GF, 60.6, 4.6, 3)):
        on_floor(b, x, y, z, w_, w_, "rangmahal_splash%d" % k, 0.085, rng.randrange(4))
    for f, at, u, y, w_, k in (("x+", -WX + H, 12.2, GF + 5.0, 4.2, 1), ("x-", WX - H, -12.0, GF + 6.4, 4.6, 4), ("z-", SZ - H, 7.0, GF + 4.0, 3.6, 0)):
        cut(b, f, at + (0.1 if f[1] == "+" else -0.1), u, y, w_, w_, "rangmahal_splash%d" % k, 0.04)
    # ---- the sun: through the east arcades' arches, the terrace doors, the
    # lace of the western windows
    p = (OZ + 0.7 + 35.3) / 8.0
    for k in range(8):
        z = -35.3 + p * (k + 0.5) - 2.6
        for y in (GF, F1):
            on_floor(b, 38.6, y, max(z, -31.6), p - 1.6, 5.4, "rangmahal_sun", 0.065, 3)
    for x, w_ in ((-14.0, 6.4), (0.0, 8.0), (14.0, 6.4)):
        on_floor(b, x + 2.6, GF, 53.2, w_, 6.0, "rangmahal_sun", 0.09, 0)
    for x in (-38.0, -26.0, 26.0, 38.0):
        on_floor(b, x + 2.4, GF, 53.6, 4.6, 5.2, "rangmahal_sunlace", 0.065, 0)
    for x in (-40.0, -32.0, -24.0, 24.0, 32.0, 40.0):
        on_floor(b, x + 2.0, F1, 53.4, 3.8, 5.4, "rangmahal_sunlace", 0.095, 0)
    for z in (16.6, 24.0, 31.4, 0.0, 8.3):
        on_floor(b, -58.6, F1, z - 2.0, 3.6, 5.0, "rangmahal_sunlace", 0.065, 3)


def build(b: ArenaArea) -> None:
    rng = random.Random(1911)
    _terrain(b)
    _precinct(b, rng)
    _below(b)
    _well(b)
    walls = _walls()
    walls.build(b)
    _stonework(b, walls)
    _slabs(b)
    _ring(b)
    _landings(b)
    _facades(b, walls)
    _roofs(b)
    _moon_tower(b)
    _river(b)
    _garden(b, rng)
    _ghats(b)
    _island(b)
    _west_garden(b)
    _elephant_court(b)
    _observatory(b)
    _rose_garden(b)
    wicks = _rooms(b, walls)
    _cool_finery(b)
    _finery(b, rng)
    _pavings(b)
    _backdrop(b, rng)
    _marks(b)
    _rigs(b, wicks, rng)
