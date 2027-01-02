"""Hotel Edelweiss -- New Year's Eve 1927 in a palace hotel in the Alps.

The pass is shut, the band is playing, and the mountain is about to decide
who spends midnight with whom.  The hotel stands on a shelf cut out of the
mountainside: its cellars are level with the lower garden, its guest floors
with the ski lodge up behind it.

Layout (north is -z, the mountain; south is the garden and the valley)::

    z -104  +- the track -+- THE SKI LODGE -+- the slide -+- the frozen falls -+
            |  up to the  |  (26), its deck |  the ECHO   |  THE ICE GROTTO    |
            |  glacier    |  and the bridge |  POINT (28) |  behind them       |
    z  -50  +-------------+----- steps -----+--- the service yard (13) --------+
            |             | CUCKOO |  smoking | the grand | the    | EAST     | T
    z  -34  |  THE        | TOWER  |  room    | stair     | kitchen| TOWER    | H
            |  FUNICULAR  +--------+----------+-----------+--------+---+      | E
    z  -10  |  STATION    | the    | THE      | THE       | the    | WINTER   |
            |             | west   | BALLROOM | GREAT     | dining | GARDEN   | C
    z   20  |             | lane   |          | HALL      | room   |          | HAPEL
            +-------------+--------+== the arcade, the grand terrace (13) ====+
    z   36  |  (rocks,    |  down  |  garden terraces (9, 4) either side      |
            |   igloo)    |  to    |  of the fountain court (0)               | east
    z   58  |             |  the garden: THE LAKE (curling, skaters), the     | lane,
            |  skate hut  |  snow garden, the chestnut kiosk, the sleigh      | down
    z  104  +-------------+------- the parapet, and the valley below --------+

First floor (26): the ballroom's balcony, the library (its door is the
covered bridge to the lodge), the galleries round the hall, the playroom,
rooms 7 and 8, the veranda all along the front.  Second floor (38): rooms 9
to 16 -- there is no way into 13 -- the Royal Suite, the Alpine Club, the
long balcony.  The attic (50): the trunk room, the carillon loft, the maids'
dormitory.  The lookout (64) under the east tower's onion.  Underneath, level
with the garden (0): the wine cellar, the thermal baths dug into the mountain,
the staff hall and its furnace, the laundry, the cheese cellar, and the staff
tunnel to the chapel's crypt and the ice cave.

The twist is the avalanche (app/game/worlds/area_rules/whodunit/edelweiss.py):
five of the twelve openings marked ``plug`` here fill with snow, never so that
a room is cut off, and whoever is out in the slide's lanes is swept down to
the garden.  ``extra["avalanche"]`` tells the rules how the rooms join up.
"""
from __future__ import annotations

import math
import random
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ..kit import ArenaArea, carve, ground, letters, rect, sign_decal
from ..prop_panic import furniture as fx
from ..prop_panic.catalogue import B, C, K, M, R, S, stamp
from ..prop_panic.furniture import COUNTER_TOP, TABLE_TOP
from ..prop_panic.rooms import covering, interior, openings
from .common import Walls, clear_spot, rig, room, stair

Rect = Tuple[float, float, float, float]

HALF = (122.0, 104.0)
SKY = {"top": "#7f98ec", "horizon": "#ffc6a4", "sun": [-0.56, 0.5, 0.66], "clouds": 0.42,
       "tint": "#ffe0c8"}
AMBIENT = "#f0c4c4"
GROUND = "#fbeef0"
FOG = 900.0

# ------------------------------------------------------------------ palette
SNOW = "#fff3ee"           # where the last of the sun is on it
SNOW_COOL = "#dfe0f6"      # and where it is not
SNOW_DEEP = "#c4c9ee"
ROCK = "#9088ac"
ROCK_DARK = "#6c6488"
ROCK_WARM = "#b094a4"
STONE = "#b8aebc"
STONE_PALE = "#d8cfd2"
PLASTER = "#fff4de"
CREAM = "#f6e4c4"
TIMBER = "#8a5230"
TIMBER_DARK = "#5a3220"
TIMBER_LIGHT = "#b87c48"
HONEY = "#d89c58"
PINE = "#1f6b4a"           # forest green: shutters, doors, stoves
PINE_DARK = "#164c38"
CRANBERRY = "#b3243c"
CRANBERRY_DARK = "#7e162c"
GOLD = "#f0b840"
BRASS = "#d8a040"
IRON = "#33303e"
ICE = "#a6e2ff"
GLOW = "#ff9c58"           # lamplight on a wall, a ceiling
ICE_DEEP = "#5cbcf0"
LAMP = "#ffa04c"
AMBER = "#ee8434"
CREAM_PAINT = "#fff8ea"
COPPER = "#3f9a84"         # the verdigris of the onions
FIRS = ("#1e6246", "#27744f", "#17523c")
BARK = "#5a3a2a"
MARBLE = "#f2e8e4"
TURQUOISE = "#2ab4b8"

# ----------------------------------------------------------------- levels
T, P = 1.2, 0.6
H, PH = T / 2.0, P / 2.0
L0, L1, L2 = 0.0, 4.5, 9.0     # the lower garden and the cellars; two garden terraces
YARD = 13.5                    # the shelf
G = 14.4                       # the ground floor
F1, F2, AT = 26.4, 38.4, 50.4
C0, C1, C2, C3 = G - 1.2, F1 - 0.6, F2 - 0.6, AT - 0.6
EAVE = 56.4                    # the top of the attic's knee walls
RIDGE_Z = -7.0
PITCH = 0.85
RIDGE = EAVE + 27.0 * PITCH    # 79.35
LOOK = 64.4                    # the lookout's floor, up the east tower
X0, X1, Z0, Z1 = -56.0, 56.0, -34.0, 20.0
IX0, IX1, IZ0, IZ1 = X0 + T, X1 - T, Z0 + T, Z1 - T
XW, XE = -18.0, 18.0           # the hall's side walls
ZH = -10.0                     # the arcade between the hall and the stair
ZB = -18.0                     # the ballroom's back wall
DOOR = 8.6

# the voids and the stairs
HALL_VOID = (-11.0, 11.0, -3.0, 13.0)
BALL_VOID = (-48.5, -25.0, -11.5, 13.0)
WELL = (-8.0, 8.0, -27.6, -12.0)            # the bath stair's, in the ground floor
LAND_Y = 20.4                               # the grand stair's landing
TOWER_DOOR = (-31.6, -26.2)

# the terraces and lanes
TERRACE = (-71.0, 85.0, 20.0, 36.0)
LANE_W = (-86.0, -71.0)
LANE_E = (84.6, 95.0)
DECK = (-104.0, -36.0, -64.0, -50.0)        # the lodge's
LODGE = (-100.0, -66.0, -90.0, -64.0)
GARDEN = (56.0, 84.6, -12.0, 20.0)          # the winter garden
CHAPEL = (100.0, 121.0, -14.0, 14.0)
CH_Y = 17.0
STATION = (-104.0, -87.0, -16.0, 18.0)
LAKE = (-66.0, -14.0, 64.0, 98.0)

# what is hollow under the shelf, at garden level
CAVES: List[Rect] = [
    (X0, X1, Z0, Z1), (-70.0, X0, -34.0, -20.0), (X1, 70.0, -34.0, -20.0),
    (-20.0, 20.0, -60.0, Z0),               # the thermal baths
    (-5.0, 5.0, Z1, 36.0),                  # the cellar gate's passage
    (X1, 100.0, 2.0, 10.0),                 # the staff tunnel
    (88.0, 96.0, -58.0, 2.0),               # the ice way
    CHAPEL,                                 # the crypt
    (76.0, 104.0, -98.0, -58.0),            # the ice cave
]
ICE_WELL = (84.0, 100.0, -96.0, -88.0)      # the ice stair, up into the grotto
SKYLIGHT = (-6.0, 6.0, -48.0, -42.0)        # over the baths
TRUNK = (-46.0, -40.0, -22.0, -16.0)        # the trunk with no bottom to it, over room thirteen


# ============================================================ small helpers
def bx(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, c: str,
       **kw: Any) -> Dict[str, Any]:
    """A box by its extents."""
    return b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0], [x1 - x0, y1 - y0, z1 - z0], c, **kw)


def wrapped(part: Dict[str, Any]) -> Dict[str, Any]:
    """The part's decal all over it, not only on its front."""
    part["dw"] = 1
    return part


def snow(b: ArenaArea, x0: float, x1: float, z0: float, z1: float, y: float, t: float = 0.3,
         c: str = SNOW, **kw: Any) -> None:
    """Snow lying on top of something."""
    bx(b, x0, x1, y, y + t, z0, z1, c, collide=False, **kw)


def lay(b: ArenaArea, done: List[Rect], area: Rect, y0: float, y1: float, c: str, **kw: Any) -> None:
    """A surface from ``y0`` up to ``y1`` over ``area``, round whatever is
    already laid (``done`` keeps count)."""
    for x0, x1, z0, z1 in carve(area, done):
        if x1 - x0 > 1e-3 and z1 - z0 > 1e-3:
            bx(b, x0, x1, y0, y1, z0, z1, c, **kw)
    done.append(area)


def treads(b: ArenaArea, axis: str, near: float, far: float, lo: float, hi: float, y0: float, y1: float,
           colour: str, soffit: float = 1.5, fill: Optional[float] = None, rise: float = 1.3,
           runner: str = "", inset: float = 1.4, cap: str = "", **kw: Any) -> List[Tuple[float, float, float]]:
    """A flight from ``near`` at ``y0`` to ``far`` at ``y1``, the last tread
    flush with the floor it arrives at.  Its underside is stepped
    (``soffit`` under each tread) unless it is filled down to ``fill``.
    Returns each tread: (start, end, top)."""
    n = max(1, int(math.ceil(abs(y1 - y0) / rise - 1e-6)))
    dy, run = (y1 - y0) / n, (far - near) / n
    out = []
    for i in range(n):
        a, c = sorted((near + run * i, near + run * (i + 1)))
        top = y0 + dy * (i + 1)
        base = fill if fill is not None else top - soffit
        if axis == "x":
            bx(b, a, c, base, top, lo, hi, colour, **kw)
        else:
            bx(b, lo, hi, base, top, a, c, colour, **kw)
        if runner:
            if axis == "x":
                bx(b, a, c, top, top + 0.06, lo + inset, hi - inset, runner, collide=False)
            else:
                bx(b, lo + inset, hi - inset, top, top + 0.06, a, c, runner, collide=False)
        if cap and i < n - 1 or cap and dy < 0:
            if axis == "x":
                bx(b, a, c, top, top + 0.22, lo + 0.2, hi - 0.2, cap, collide=False)
            else:
                bx(b, lo + 0.2, hi - 0.2, top, top + 0.22, a, c, cap, collide=False)
        out.append((a, c, top))
    return out


def rail(b: ArenaArea, axis: str, at: float, lo: float, hi: float, y: float, colour: str = TIMBER_LIGHT,
         cap: str = TIMBER_DARK, h: float = 3.0, t: float = 0.4, decal: str = "edel_rail",
         white: bool = False, panel: float = 4.0) -> None:
    """A carved balustrade: boards sawn out with hearts and edelweiss, a
    solid cap over them (snow on it, out of doors)."""
    if hi - lo < 0.1:
        return
    n = max(1, int(round((hi - lo) / panel)))
    for i in range(n):
        a, c = lo + (hi - lo) * i / n, lo + (hi - lo) * (i + 1) / n
        if axis == "x":
            part = bx(b, a, c, y, y + h - 0.3, at - t / 2.0, at + t / 2.0, colour, decal=decal)
        else:
            part = bx(b, at - t / 2.0, at + t / 2.0, y, y + h - 0.3, a, c, colour, decal=decal)
        if decal:
            wrapped(part)
    w = t / 2.0 + 0.1
    if axis == "x":
        bx(b, lo, hi, y + h - 0.3, y + h, at - w, at + w, cap)
        if white:
            snow(b, lo + 0.1, hi - 0.1, at - w + 0.05, at + w - 0.05, y + h, 0.22)
    else:
        bx(b, at - w, at + w, y + h - 0.3, y + h, lo, hi, cap)
        if white:
            snow(b, at - w + 0.05, at + w - 0.05, lo + 0.1, hi - 0.1, y + h, 0.22)


def rails(b: ArenaArea, axis: str, at: float, lo: float, hi: float, y: float,
          gaps: Sequence[Tuple[float, float]] = (), **kw: Any) -> None:
    cursor = lo
    for g0, g1 in sorted(gaps):
        rail(b, axis, at, cursor, g0, y, **kw)
        cursor = g1
    rail(b, axis, at, cursor, hi, y, **kw)


def step_rail(b: ArenaArea, axis: str, at: float, steps: Sequence[Tuple[float, float, float]], colour: str,
              cap: str = TIMBER_DARK, h: float = 2.8, t: float = 0.4, base: float = 0.0,
              lift: float = 0.0) -> None:
    """A banister up a flight, one post-and-board to a tread.  ``base`` is
    how far under the tread its foot reaches (beside a stair rather than on
    it)."""
    for a, c, top in steps:
        y = top + lift
        if axis == "x":
            bx(b, a, c, y - base, y + h, at - t / 2.0, at + t / 2.0, colour)
            bx(b, a, c, y + h, y + h + 0.25, at - t / 2.0 - 0.08, at + t / 2.0 + 0.08, cap)
        else:
            bx(b, at - t / 2.0, at + t / 2.0, y - base, y + h, a, c, colour)
            bx(b, at - t / 2.0 - 0.08, at + t / 2.0 + 0.08, y + h, y + h + 0.25, a, c, cap)


def slope(b: ArenaArea, axis: str, lo: float, hi: float, u0: float, y0: float, u1: float, y1: float,
          t: float, colour: str, lift: float = 0.0, **kw: Any) -> None:
    """A slab leaning from (u0, y0) to (u1, y1): ``axis`` "x" is a roof whose
    ridge runs along x (u is z), "z" one whose ridge runs along z (u is x).
    ``lift`` is how far its underside is off that line.  Never solid (a
    turned part has no collision: see _roof_solids)."""
    du, dy = u1 - u0, y1 - y0
    if du < 0:
        u0, y0, u1, y1, du, dy = u1, y1, u0, y0, -du, -dy
    length = math.hypot(du, dy)
    angle = math.atan2(-dy, du)                  # nose down towards +u
    off = lift + t / 2.0
    cu = (u0 + u1) / 2.0 + math.sin(angle) * off
    cy = (y0 + y1) / 2.0 + math.cos(angle) * off
    if axis == "x":
        b.box([(lo + hi) / 2.0, cy, cu], [hi - lo, t, length], colour, r=[angle, 0.0, 0.0], collide=False, **kw)
    else:
        b.box([cu, cy, (lo + hi) / 2.0], [length, t, hi - lo], colour, r=[0.0, 0.0, -angle], collide=False,
              **kw)


def gable_roof(b: ArenaArea, area: Rect, y: float, h: float, along: str, colour: str, over: float = 1.2,
               snowy: float = 0.7, solid: bool = False) -> None:
    """A little pitched roof of two wedges, its ridge along ``along``, and
    the snow on it."""
    x0, x1, z0, z1 = area
    x0, x1, z0, z1 = x0 - over, x1 + over, z0 - over, z1 + over
    cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    for lift, grow, c in ((0.0, 0.0, colour), (snowy, -0.5, SNOW)):
        if c == SNOW and not snowy:
            continue
        if along == "x":
            d = (z1 - z0) / 2.0 + grow
            w = x1 - x0 + 2.0 * grow
            b.wedge([cx, y + h / 2.0 + lift, cz + d / 2.0], [w, h, d], c, collide=solid and not lift)
            b.wedge([cx, y + h / 2.0 + lift, cz - d / 2.0], [w, h, d], c, r=[0.0, math.pi, 0.0],
                    collide=solid and not lift)
        else:
            d = (x1 - x0) / 2.0 + grow
            w = z1 - z0 + 2.0 * grow
            b.wedge([cx + d / 2.0, y + h / 2.0 + lift, cz], [w, h, d], c, r=[0.0, math.pi / 2.0, 0.0],
                    collide=solid and not lift)
            b.wedge([cx - d / 2.0, y + h / 2.0 + lift, cz], [w, h, d], c, r=[0.0, -math.pi / 2.0, 0.0],
                    collide=solid and not lift)


def fir(b: ArenaArea, x: float, y: float, z: float, s: float = 1.0, tiers: int = 3, white: bool = True,
        solid: bool = True) -> None:
    """A fir with the snow on its boughs."""
    b.cyl([x, y + 1.7 * s, z], [1.3 * s, 3.4 * s, 1.3 * s], BARK, collide=solid)
    for k in range(tiers):
        w, hh = (8.8 - 2.2 * k * 3.0 / tiers) * s, 5.6 * s
        yy = y + (3.0 + 3.3 * k) * s + hh / 2.0
        b.cone([x, yy, z], [w, hh, w], FIRS[k % 3], collide=False)
        if white:
            b.cone([x, yy + 0.75 * s, z], [w * 0.84, hh * 0.86, w * 0.84], SNOW if k else SNOW_COOL,
                   collide=False)


def far_fir(b: ArenaArea, x: float, y: float, z: float, s: float, tone: int) -> None:
    b.cone([x, y + 7.0 * s, z], [7.6 * s, 15.0 * s, 7.6 * s], FIRS[tone % 3], collide=False)
    b.cone([x, y + 10.6 * s, z], [4.7 * s, 9.2 * s, 4.7 * s], SNOW_COOL, collide=False)


def lamp_post(b: ArenaArea, x: float, y: float, z: float, h: float = 9.0, pool: float = 9.0,
              glow: str = LAMP, base: float = 0.05) -> None:
    """An iron lamp with snow on its hat, and the light it throws on the
    snow."""
    b.box([x, y + 0.5, z], [1.4, 1.0, 1.4], IRON)
    b.cyl([x, y + h / 2.0 + 0.5, z], [0.5, h - 1.0, 0.5], IRON)
    b.box([x, y + h + 0.15, z], [1.7, 0.3, 1.7], IRON)
    b.box([x, y + h + 1.2, z], [1.25, 1.8, 1.25], glow, material="neon")
    b.box([x, y + h + 2.25, z], [1.9, 0.3, 1.9], IRON)
    b.box([x, y + h + 2.5, z], [1.7, 0.2, 1.7], SNOW, collide=False)
    if pool:
        b.cyl([x, y + base, z], [pool * 2.0, 0.04, pool * 2.0], AMBER, material="neon", alpha=0.16,
              collide=False)


def sconce(b: ArenaArea, face: str, at: float, u: float, y: float, glow: str = LAMP) -> None:
    """A lamp on the wall face ``face`` ("x-" is the face at x = ``at`` that
    looks +x)."""
    out = 1.0 if face[1] == "-" else -1.0
    # (the pool of light it throws on the wall)
    turn = {"x-": math.pi / 2.0, "x+": -math.pi / 2.0, "z-": 0.0, "z+": math.pi}[face]
    at_ = [at + out * 0.05, y + 0.6, u] if face[0] == "x" else [u, y + 0.6, at + out * 0.05]
    b.add("disc", at_, [5.6, 5.6, 0.05], GLOW if glow == LAMP else glow, r=[0.0, turn, 0.0], material="neon", alpha=0.2, collide=False)
    for d, size, c, m in ((0.07, (0.7, 1.3), BRASS, "metal"), (0.42, (0.8, 1.0), glow, "neon")):
        dy = 0.0 if m == "metal" else 0.35
        t = 0.14 if m == "metal" else 0.56
        if face[0] == "x":
            b.box([at + out * d, y + dy, u], [t, size[1], size[0]], c, material=m, collide=False)
        else:
            b.box([u, y + dy, at + out * d], [size[0], size[1], t], c, material=m, collide=False)


def picture(b: ArenaArea, face: str, at: float, u: float, y: float, w: float, h: float, decal: str,
            frame: str = GOLD, colour: str = "#f2f0ea") -> None:
    """A framed picture (or a poster, a plate, a dial) on a wall face."""
    out = {"x-": (1.0, 0.0), "x+": (-1.0, 0.0), "z-": (0.0, 1.0), "z+": (0.0, -1.0)}[face]
    turn = {"z-": 0.0, "z+": math.pi, "x-": math.pi / 2.0, "x+": -math.pi / 2.0}[face]
    rows = [(0.09, (w, h), colour, decal, 0.06)]
    if frame:
        rows.insert(0, (0.06, (w + 0.6, h + 0.6), frame, "", 0.05))
    for d, size, c, dec, t in rows:
        p = [at + out[0] * d, y, u] if face[0] == "x" else [u, y, at + out[1] * d]
        b.box(p, [size[0], size[1], t], c, collide=False, decal=dec, r=[0.0, turn, 0.0])


def beams(b: ArenaArea, area: Rect, y: float, axis: str, step: float = 6.0, colour: str = TIMBER_DARK,
          w: float = 0.8, h: float = 0.6) -> None:
    """Beams under a ceiling whose underside is ``y``, running along
    ``axis``."""
    x0, x1, z0, z1 = area
    span = (z1 - z0) if axis == "x" else (x1 - x0)
    n = max(1, int(span // step))
    for i in range(n):
        u = (z0 if axis == "x" else x0) + span * (i + 0.5) / n
        if axis == "x":
            bx(b, x0, x1, y - h, y, u - w / 2.0, u + w / 2.0, colour)
        else:
            bx(b, u - w / 2.0, u + w / 2.0, y - h, y, z0, z1, colour)


def floor(b: ArenaArea, area: Rect, y: float, colour: str, decal: str = "", size: float = 10.0,
          skip: Sequence[Rect] = ()) -> None:
    """A floor covering, a pattern laid in squares of about ``size``."""
    for x0, x1, z0, z1 in (carve(area, list(skip)) if skip else [area]):
        if not decal:
            covering(b, (x0, x1, z0, z1), y, colour)
            continue
        nx, nz = max(1, int(round((x1 - x0) / size))), max(1, int(round((z1 - z0) / size)))
        for i in range(nx):
            for j in range(nz):
                covering(b, (x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx,
                             z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz), y, colour, decal)


def rug(b: ArenaArea, x0: float, x1: float, z0: float, z1: float, y: float, colour: str, decal: str = "",
        edge: str = GOLD) -> None:
    """A rug on a floor covering: its border, then its middle."""
    bx(b, x0, x1, y + 0.05, y + 0.1, z0, z1, edge, collide=False)
    part = bx(b, x0 + 0.5, x1 - 0.5, y + 0.1, y + 0.16, z0 + 0.5, z1 - 0.5, colour, collide=False, decal=decal)
    if decal:
        wrapped(part)


def coat(b: ArenaArea, w: "AlpWalls", inner: Rect, y0: float, y1: float, paper: str, dado: str = "",
         dado_h: float = 3.4, ceil: str = "", ground_c: str = "", decal: str = "", size: float = 10.0,
         skip: Sequence[Rect] = (), ceil_skip: Sequence[Rect] = (), moulding: str = GOLD,
         sides: Sequence[str] = ("x-", "x+", "z-", "z+"), glow: str = GLOW) -> None:
    """A room's paper over its panelling, its floor and its ceiling."""
    if dado:
        interior(b, inner, y0, y0 + dado_h, dado, w.holes_for(inner, y0, y0 + dado_h), sides=sides)
        interior(b, inner, y0 + dado_h, y1, paper, w.holes_for(inner, y0 + dado_h, y1), sides=sides)
        x0, x1, z0, z1 = inner
        holes = w.holes_for(inner, y0 + dado_h - 0.2, y0 + dado_h + 0.1)
        for side in sides:
            along, at, out = {"x-": ("z", x0, 1.0), "x+": ("z", x1, -1.0), "z-": ("x", z0, 1.0),
                              "z+": ("x", z1, -1.0)}[side]
            lo, hi = (z0, z1) if along == "z" else (x0 + 0.06, x1 - 0.06)
            openings(b, along, at + out * 0.075, 0.15, lo, hi, y0 + dado_h - 0.12, y0 + dado_h + 0.12, moulding,
                     [(a, c, y0 - 1.0, y1 + 1.0) for a, c, _, _ in holes.get(side, ())], collide=False)
    else:
        interior(b, inner, y0, y1, paper, w.holes_for(inner, y0, y1), sides=sides)
    if ground_c:
        floor(b, inner, y0, ground_c, decal, size, skip)
    if ceil:
        ceiling_(b, inner, y1, ceil, ceil_skip, glow)


def ceiling_(b: ArenaArea, area: Rect, y: float, colour: str, skip: Sequence[Rect] = (), glow: str = GLOW) -> None:
    """A ceiling whose underside is at ``y``, with the lamps' light on it."""
    for x0, x1, z0, z1 in (carve(area, list(skip)) if skip else [area]):
        bx(b, x0, x1, y - 0.04, y, z0, z1, colour, collide=False)
        if glow:
            bx(b, x0 + 0.01, x1 - 0.01, y - 0.09, y - 0.05, z0 + 0.01, z1 - 0.01, glow, material="neon", alpha=0.3, collide=False)


# ================================================================ the walls
class AlpWalls(Walls):
    """Walls whose windows glow: lamplight behind old glass."""

    def build(self, b: ArenaArea) -> None:
        first = len(b.parts)
        super().build(b)
        for part in b.parts[first:]:
            if part.get("m") == "glass":
                part["c"], part["a"], part["m"] = AMBER, 0.2, "neon"


def door_at(y: float):
    def make(a: float, c: float, h: float = DOOR):
        return (a, c, y, y + h, "door")
    return make


def win(a: float, c: float, y0: float, y1: float):
    return (a, c, y0, y1, "win")


def gap(a: float, c: float, y0: float, y1: float):
    return (a, c, y0, y1, "open")


def _walls() -> AlpWalls:
    w = AlpWalls(TIMBER_DARK, TIMBER)
    w.proud = 0.1
    w.trim_from_door = True
    d0, dg, d1, d2, d3 = (door_at(y) for y in (L0, G, F1, F2, AT))
    tower = TOWER_DOOR
    # ---- the front (south): the cellar gate; the french doors of the
    # ballroom, the great door, the dining room's; the doors onto the
    # veranda, onto the long balcony
    w.add("x", Z1 - H, IX0, IX1, 0.0, YARD, ROCK, [gap(-5.0, 5.0, 0.0, 10.4)], t=T)
    w.add("x", Z1 - H, IX0, IX1, YARD, F1, PLASTER,
          [win(-53.0, -47.5, G + 1.2, G + 9.4), dg(-45.0, -39.6, 9.0), win(-35.5, -29.5, G + 1.2, G + 9.4),
           dg(-26.0, -20.6, 9.0), win(-16.0, -10.0, G + 2.2, G + 9.0), dg(-5.0, 5.0, 9.8),
           win(10.0, 16.0, G + 2.2, G + 9.0), win(21.0, 27.0, G + 2.2, G + 9.0), dg(31.0, 36.4, 9.0),
           win(41.0, 47.0, G + 2.2, G + 9.0), win(49.6, 53.6, G + 2.2, G + 9.0)], t=T, floor=G)
    w.add("x", Z1 - H, IX0, IX1, F1, F2, PLASTER,
          [win(-52.5, -47.0, F1 + 2.0, F1 + 9.0), d1(-42.0, -36.6), win(-32.0, -26.0, F1 + 2.0, F1 + 9.0),
           d1(-4.0, 4.0, 9.0), win(20.4, 24.4, F1 + 2.4, F1 + 8.6), d1(27.0, 32.4), d1(41.0, 46.4),
           win(49.0, 53.0, F1 + 2.4, F1 + 8.6)], t=T)
    w.add("x", Z1 - H, IX0, IX1, F2, AT, TIMBER,
          [d2(-50.0, -44.6), win(-42.4, -38.4, F2 + 2.4, F2 + 8.6), d2(-31.0, -25.6),
           win(-23.6, -19.6, F2 + 2.4, F2 + 8.6), d2(-4.0, 4.0, 9.0), win(19.6, 23.6, F2 + 2.4, F2 + 8.6),
           d2(25.6, 31.0), win(38.4, 42.4, F2 + 2.4, F2 + 8.6), d2(44.6, 50.0)], t=T)
    w.add("x", Z1 - H, IX0, IX1, AT, EAVE, TIMBER_DARK, [], t=T)
    # ---- the back (north): the baths' arch, the yard's doors, the great
    # window over the grand stair's landing, the library's onto the bridge
    zn = Z0 + H
    w.add("x", zn, IX0, IX1, 0.0, YARD, ROCK, [gap(-8.0, 8.0, 0.0, 11.0)], t=T, out=-1)
    w.add("x", zn, IX0, XW, YARD, F1, PLASTER,
          [win(-52.0, -46.0, G + 2.4, G + 8.8), dg(-28.0, -22.6)], t=T, floor=G, out=-1)
    w.add("x", zn, XW, XE, YARD, F2, PLASTER, [win(-10.0, 10.0, 22.4, 36.2)], t=T, floor=G, out=-1)
    w.add("x", zn, XE, IX1, YARD, F1, PLASTER,
          [win(22.0, 28.0, G + 4.4, G + 9.0), win(31.0, 37.0, G + 4.4, G + 9.0), dg(40.6, 46.6)], t=T, floor=G,
          out=-1)
    w.add("x", zn, IX0, XW, F1, F2, PLASTER,
          [d1(-46.0, -40.0), win(-36.0, -30.0, F1 + 2.4, F1 + 8.8), win(-26.0, -21.0, F1 + 2.4, F1 + 8.8)],
          t=T, out=-1)
    w.add("x", zn, XE, IX1, F1, F2, PLASTER,
          [win(21.6, 27.6, F1 + 2.4, F1 + 8.8), win(35.0, 41.0, F1 + 2.4, F1 + 8.8)], t=T, out=-1)
    w.add("x", zn, IX0, IX1, F2, AT, TIMBER,
          [win(-53.2, -48.8, F2 + 2.4, F2 + 8.6), gap(-44.0, -38.6, F2 + 1.0, F2 + 8.4), win(-30.0, -24.0, F2 + 2.4, F2 + 8.6),
           win(-13.4, -7.4, F2 + 2.4, F2 + 8.6), win(-3.0, 3.0, F2 + 2.4, F2 + 8.6),
           win(7.4, 13.4, F2 + 2.4, F2 + 8.6), win(22.0, 28.0, F2 + 2.4, F2 + 8.6),
           win(35.0, 41.0, F2 + 2.4, F2 + 8.6), win(48.8, 53.2, F2 + 2.4, F2 + 8.6)], t=T, out=-1)
    w.add("x", zn, IX0, IX1, AT, EAVE, TIMBER_DARK, [], t=T, out=-1)
    # ---- the ends: the towers' doors on every floor
    for x, out in ((X0 + H, -1), (X1 - H, 1)):
        west = x < 0
        cellar = [d0(*tower)] if west else [d0(*tower), d0(3.0, 9.0, 9.4)]
        w.add("z", x, Z0, Z1, 0.0, YARD, ROCK, cellar, t=T, out=out)
        low = [dg(*tower)]
        low += [win(z, z + 6.0, G + 1.2, G + 9.4) for z in (-14.0, -3.0, 8.0)] if west else \
            [dg(1.0, 9.0, 9.8)]
        w.add("z", x, Z0, Z1, YARD, F1, PLASTER, low, t=T, floor=G, out=out)
        mid = [d1(*tower)]
        mid += [win(z, z + 6.0, F1 + 2.0, F1 + 9.0) for z in (-14.0, -3.0, 8.0)] if west else \
            [win(5.0, 11.0, F1 + 2.4, F1 + 8.6)]
        w.add("z", x, Z0, Z1, F1, F2, PLASTER, mid, t=T, out=out)
        w.add("z", x, Z0, Z1, F2, AT, TIMBER,
              [d2(*tower), win(-9.0, -4.4, F2 + 2.4, F2 + 8.6), win(5.0, 11.0, F2 + 2.4, F2 + 8.6)], t=T, out=out)
        w.add("z", x, Z0 + 1.6, Z1 - 1.6, AT, EAVE + 2.0, TIMBER_DARK,
              [(TOWER_DOOR[0], TOWER_DOOR[1], AT, AT + 7.6, "door"), win(-10.0, -4.0, AT + 1.8, AT + 6.8)],
              t=T, out=out)
        for z0, z1 in ((Z0, Z0 + 1.6), (Z1 - 1.6, Z1)):
            w.add("z", x, z0, z1, AT, EAVE, TIMBER_DARK, [], t=T, out=out)
        # the towers' own three walls, a slit of a window to each floor
        far = x + (-14.0 if west else 14.0)
        side = PLASTER if west else STONE_PALE
        top = 61.0 if west else LOOK
        slits = [win(-28.4, -25.6, y + 5.0, y + 9.0) for y in (G, F1, F2, AT)]
        w.add("z", far, Z0, -20.0, 0.0, top, side, slits, t=T, out=out)
        lo, hi = (far + H, X0) if west else (X1, far - H)
        for z, o in ((Z0 + H, -1), (-20.0 - H, 1)):
            mids = (lo + hi) / 2.0
            holes = [win(mids - 1.4, mids + 1.4, y + 6.4, y + 10.2) for y in (G, F1, F2)]
            w.add("x", z, lo, hi, 0.0, top, side, holes, t=T, out=o)
    # ---- the cellars
    for x in (-19.0, 19.0):
        w.add("z", x, IZ0, IZ1, 0.0, C0, STONE, [d0(3.0, 9.0), d0(-26.0, -20.0)], t=T)
    w.add("x", -8.0, -19.0 + H, 19.0 - H, 0.0, C0, STONE, [d0(-4.0, 4.0, 9.4)], t=T)
    w.add("x", -7.0, 19.0 + H, IX1, 0.0, C0, STONE, [d0(34.0, 40.0)], t=T)
    # ---- the ground floor
    w.add("z", XW, IZ0, IZ1, G, C1, CREAM, [dg(1.0, 9.0, 9.8)])
    w.add("z", XE, IZ0, IZ1, G, C1, CREAM, [dg(1.0, 9.0, 9.8)])
    w.add("x", ZB, IX0, XW - PH, G, C1, CREAM, [dg(-50.0, -44.6)])
    w.add("x", ZH, XE + PH, IX1, G, C1, CREAM, [dg(23.0, 28.4), dg(45.6, 51.0)])
    w.add("x", ZH, XW + PH, XE - PH, G, C1, CREAM,
          [gap(-17.2, -9.4, G, G + 9.6), gap(-7.6, 7.6, G, G + 9.6), gap(9.4, 17.2, G, G + 9.6)], t=T)
    # ---- the first floor
    w.add("z", XW, IZ0, IZ1, F1, C2, CREAM, [d1(3.0, 8.4)])
    w.add("z", XE, IZ0, IZ1, F1, C2, CREAM, [d1(-9.4, -3.8)])
    w.add("x", ZB, IX0, XW - PH, F1, C2, CREAM, [d1(-50.0, -44.6), d1(-30.0, -24.6)])
    w.add("x", ZH, XW + PH, XE - PH, F1, C2, CREAM,
          [gap(-17.2, -9.4, F1 + 3.0, F1 + 9.4), gap(-6.0, 6.0, F1, F1 + 9.4),
           gap(9.4, 17.2, F1 + 3.0, F1 + 9.4)], t=T)
    w.add("x", ZH, XE + PH, 47.0 - PH, F1, C2, CREAM, [d1(29.0, 34.4)])
    w.add("x", -3.0, XE + PH, IX1, F1, C2, CREAM, [d1(23.0, 28.4), d1(46.0, 51.4)])
    w.add("z", 37.0, -3.0 + PH, IZ1, F1, C2, CREAM)
    w.add("z", 47.0, IZ0, ZH + PH, F1, C2, CREAM, [d1(-24.0, -18.6)])
    # ---- the second floor: the two wings are each other's mirror image,
    # but for the door of thirteen
    w.add("z", XW, IZ0, IZ1, F2, C3, CREAM, [d2(-9.4, -3.8)])
    w.add("z", XE, IZ0, IZ1, F2, C3, CREAM, [d2(-9.4, -3.8)])
    w.add("x", ZH, XW + PH, XE - PH, F2, C3, CREAM, [gap(-5.0, 5.0, F2, F2 + 9.4)])
    for sx in (-1.0, 1.0):
        def span(a: float, c: float) -> Tuple[float, float]:
            return (a, c) if sx > 0 else (-c, -a)
        lo, hi = span(XE + PH, 47.0 - PH)
        w.add("x", ZH, lo, hi, F2, C3, CREAM, [d2(*span(29.0, 34.4))])
        lo, hi = span(XE + PH, IX1)
        w.add("x", -3.0, lo, hi, F2, C3, CREAM, [d2(*span(23.0, 28.4)), d2(*span(46.0, 51.4))])
        w.add("z", sx * 37.0, -3.0 + PH, IZ1, F2, C3, CREAM)
        w.add("z", sx * 47.0, IZ0, ZH + PH, F2, C3, CREAM, [d2(-24.0, -18.6)] if sx > 0 else [])
    w.add("z", -36.0, IZ0, ZH - PH, F2, C3, CREAM)                # room 13 | room 12
    return w


# ================================================================ the shell
def _shell(b: ArenaArea, w: AlpWalls) -> None:
    w.build(b)
    inside = rect(IX0, IX1, IZ0, IZ1)
    for x0, x1, z0, z1 in carve(inside, [(WELL[0] - 1.0, WELL[1] + 1.0, WELL[2], WELL[3])]):
        bx(b, x0, x1, C0, G, z0, z1, TIMBER)
    stairwell = (XW + PH, XE - PH, IZ0, -12.0)
    for y, holes in ((F1, [stairwell, HALL_VOID, BALL_VOID]), (F2, [HALL_VOID]), (AT, [TRUNK])):
        for x0, x1, z0, z1 in carve(inside, holes) if holes else [inside]:
            bx(b, x0, x1, y - 0.6, y, z0, z1, TIMBER)
    # the arcade's floor along the front, a step up from the terrace
    bx(b, X0, X1, YARD, G, Z1, 28.0, STONE_PALE)


def _spiral(b: ArenaArea, side: float, floors: Sequence[float], colour: str, core: str) -> None:
    """The stair up a tower (``side`` -1 the west one): round a square
    newel, a landing at the door on every floor."""
    def put(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, c: str, **kw: Any) -> None:
        if side > 0:
            x0, x1 = -x1, -x0
        bx(b, x0, x1, y0, y1, z0, z1, c, **kw)
    top = floors[-1]
    put(-63.4, -61.4, 0.0, top + 3.2, -28.4, -25.6, core)
    put(-63.7, -61.1, top + 3.2, top + 3.6, -28.7, -25.3, TIMBER_DARK)
    for y0, y1 in zip(floors, floors[1:]):
        dy = (y1 - y0) / 10.0
        flight = [(-61.4, -56.0, -25.6, -21.2), (-62.4, -61.4, -25.6, -21.2), (-63.4, -62.4, -25.6, -21.2),
                  (-68.8, -63.4, -25.6, -21.2), (-68.8, -63.4, -27.0, -25.6), (-68.8, -63.4, -28.4, -27.0),
                  (-68.8, -63.4, -32.8, -28.4), (-63.4, -62.4, -32.8, -28.4), (-62.4, -61.4, -32.8, -28.4)]
        for i, (x0, x1, z0, z1) in enumerate(flight):
            y = y0 + dy * (i + 1)
            put(x0, x1, y - dy - 0.5, y, z0, z1, colour)
            put(x0 + 0.02, x1 - 0.02, y, y + 0.05, z0 + (1.0 if z1 - z0 > 4 else 0.02),
                z1 - (1.0 if z1 - z0 > 4 else 0.02), CRANBERRY, collide=False)
        put(-61.4, -56.0, y1 - 0.9, y1, -32.8, -25.6, colour)
    for y in floors:
        x = -58.7
        px = x if side < 0 else -x
        b.box([px, y + 0.03, -29.2], [4.4, 0.06, 5.6], CRANBERRY_DARK, collide=False)
        # a lantern on the newel, facing the landing
        lx = -61.4 if side < 0 else 61.4
        if y < floors[-1]:
            b.box([lx - side * 0.2, y + 6.6, -27.0], [0.4, 1.5, 0.9], LAMP, material="neon", collide=False)
    for y0, y1 in zip(floors, floors[1:]):
        for z, yy in ((-23.4, y0 + 7.4), (-30.6, y0 + 12.4)):
            lx = 68.8 * side
            b.box([lx - side * 0.2, yy, z], [0.4, 1.5, 0.9], LAMP, material="neon", collide=False)


def _grand_stair(b: ArenaArea) -> None:
    """Two flights up the sides to the landing under the great window, one
    back over the middle to the gallery; and between them, down, the marble
    stair to the baths."""
    red, gold = CRANBERRY, GOLD
    sides = []
    for sx in (-1.0, 1.0):
        lo, hi = (XW + PH, -9.0) if sx < 0 else (9.0, XE - PH)
        steps = treads(b, "z", -12.0, -22.0, lo, hi, G, LAND_Y, HONEY, fill=G, rise=1.2, runner=red, inset=1.6)
        sides.append(steps)
        # the string wall between the flight and the bath stair's well
        x0, x1 = (-9.0, -8.0) if sx < 0 else (8.0, 9.0)
        for a, c, top in steps:
            bx(b, x0, x1, 0.0, top + 2.8, a, c, CREAM)
            bx(b, x0 - 0.1, x1 + 0.1, top + 2.8, top + 3.1, a, c, TIMBER_DARK)
        bx(b, x0, x1, 0.0, LAND_Y - 1.0, WELL[2], -22.0, CREAM)
        # the newel at the foot, an iron edelweiss of lamps on it
        x = sx * 8.5
        bx(b, x - 0.9, x + 0.9, G, G + 4.4, -12.0, -10.7, TIMBER_DARK)
        b.box([x, G + 4.7, -11.35], [2.2, 0.6, 1.7], gold, material="metal")
        b.box([x, G + 5.9, -11.35], [0.9, 1.8, 0.9], LAMP, material="neon")
    # the landing, filled down to the floor either side of the well
    bx(b, XW + PH, XE - PH, LAND_Y - 1.0, LAND_Y, IZ0, -22.0, HONEY)
    for x0, x1 in ((XW + PH, WELL[0] - 1.0), (WELL[1] + 1.0, XE - PH)):
        bx(b, x0, x1, G, LAND_Y - 1.0, IZ0, -22.0, CREAM)
    bx(b, WELL[0] - 1.0, WELL[1] + 1.0, G, LAND_Y - 1.0, IZ0, WELL[2], CREAM)
    rug(b, -16.0, 16.0, -31.6, -23.4, LAND_Y - 0.05, red, "edel_carpet", gold)
    # back over the well to the gallery
    mid = treads(b, "z", -22.0, -12.0, -6.0, 6.0, LAND_Y, F1, HONEY, soffit=1.7, rise=1.2, runner=red, inset=1.6)
    for x in (-5.8, 5.8):
        step_rail(b, "z", x, mid, CREAM, base=0.0)
    for x0, x1 in ((-8.0, -6.0), (6.0, 8.0)):
        rail(b, "x", -22.25, x0, x1, LAND_Y, CREAM, decal="", panel=2.0)
    # down to the baths, white marble, the handrails brass
    down = treads(b, "z", WELL[3], WELL[2], WELL[0], WELL[1], G, L0, MARBLE, fill=L0, rise=1.2,
                  runner=TURQUOISE, inset=4.0)
    for x in (-7.9, 7.9):
        for a, c, top in down:
            bx(b, x - 0.12, x + 0.12, top + 2.6, top + 2.9, a, c, BRASS, material="metal", collide=False)
    # the great window's bars and its seat
    z = Z0 + H
    for x in (-6.0, -2.0, 2.0, 6.0):
        bx(b, x - 0.16, x + 0.16, 22.4, 36.2, z - 0.3, z + 0.3, TIMBER)
    for y in (27.0, 31.6):
        bx(b, -10.0, 10.0, y - 0.16, y + 0.16, z - 0.28, z + 0.28, TIMBER)
    bx(b, -10.6, 10.6, LAND_Y, LAND_Y + 1.7, IZ0, IZ0 + 1.8, TIMBER_DARK)
    bx(b, -10.4, 10.4, LAND_Y + 1.7, LAND_Y + 2.0, IZ0, IZ0 + 1.9, PINE)


def _hall_rails(b: ArenaArea) -> None:
    x0, x1, z0, z1 = HALL_VOID
    for y in (F1, F2):
        for x in (x0 - 0.2, x1 + 0.2):
            rail(b, "z", x, z0 - 0.4, z1 + 0.4, y)
        for z in (z0 - 0.2, z1 + 0.2):
            rail(b, "x", z, x0, x1, y)
    # the posts that carry the galleries, carved, a lantern on each side
    for x in (x0 - 0.9, x1 + 0.9):
        for z in (z0 - 0.9, z1 + 0.9):
            for lo, hi in ((G, C1), (F1, C2), (F2, C3)):
                bx(b, x - 0.6, x + 0.6, lo, hi, z - 0.6, z + 0.6, TIMBER)
                bx(b, x - 0.9, x + 0.9, hi - 1.2, hi, z - 0.9, z + 0.9, TIMBER_DARK, collide=False)
                bx(b, x - 0.8, x + 0.8, lo, lo + 1.0, z - 0.8, z + 0.8, TIMBER_DARK)
    x0, x1, z0, z1 = BALL_VOID
    for x in (x0 - 0.2, x1 + 0.2):
        rail(b, "z", x, z0 - 0.4, z1 + 0.4, F1, CREAM_PAINT, GOLD, decal="edel_rail_gilt")
    for z in (z0 - 0.2, z1 + 0.2):
        rail(b, "x", z, x0, x1, F1, CREAM_PAINT, GOLD, decal="edel_rail_gilt")


# ================================================================= the site
def _site(b: ArenaArea) -> None:
    """The shelf the hotel stands on, hollow where the cellars, the baths,
    the tunnel and the caves are; the ground above and below it."""
    m = b.margin
    hx, hz = HALF[0] + m, HALF[1] + m
    shelf = rect(-hx, hx, -hz, 36.0)
    for x0, x1, z0, z1 in carve(shelf, CAVES):
        bx(b, x0, x1, 0.0, 12.0, z0, z1, ROCK)
    done: List[Rect] = [(X0, X1, Z0, Z1), (-70.0, X0, -34.0, -20.0), (X1, 70.0, -34.0, -20.0), CHAPEL,
                        ICE_WELL, SKYLIGHT]
    # ---- the mountain behind, standing on the shelf: (rect, top)
    masses: List[Tuple[Rect, float, str]] = [
        ((-104.0, -36.0, -104.0, -50.0), F1, ROCK),                  # the lodge's plateau
        ((-104.0, -36.0, -hz, -104.0), 46.0, ROCK),
        ((-36.0, -14.0, -62.0, -50.0), F1, ROCK),                    # the ledge
        ((-14.0, 8.0, -64.0, -50.0), 27.6, ROCK),                    # the echo point
    ]
    for (x0, x1, front), tops in (((-36.0, -14.0, -62.0), (38.0, 48.0, 58.5, 69.0, 82.0)),
                                  ((-14.0, 8.0, -64.0), (40.0, 50.0, 60.0, 71.5, 84.0)),
                                  ((8.0, 44.0, -58.0), (36.0, 47.0, 59.0, 72.0, 85.0))):
        edges = [front, -73.0, -83.0, -93.0, -104.0, -hz]
        for k, top in enumerate(tops):
            masses.append(((x0, x1, edges[k + 1], edges[k]), top, ROCK if k < 3 else ROCK_WARM))
    # the cliff the falls hang from, round the grotto
    for area in ((44.0, 52.0, -hz, -58.0), (100.0, 104.0, -hz, -58.0), (52.0, 100.0, -hz, -98.0)):
        masses.append((area, 50.0, ROCK_WARM))
    # the east side, up behind the chapel
    for area, top in (((104.0, 122.0, -hz, -72.0), 57.0), ((104.0, 122.0, -72.0, -44.0), 38.0),
                      ((104.0, 122.0, -44.0, -20.0), 27.0), ((122.0, hx, -hz, -60.0), 62.0),
                      ((122.0, hx, -60.0, -14.0), 41.0), ((122.0, hx, -14.0, 36.0), 24.0)):
        masses.append((area, top, ROCK_WARM if top > 45 else ROCK))
    # the west side, round the station; the railway climbs along it
    for area, top in (((-hx, -122.0, -hz, -60.0), 58.0), ((-hx, -122.0, -60.0, -16.0), 36.0),
                      ((-hx, -122.0, -16.0, 36.0), 23.0)):
        masses.append((area, top, ROCK))
    for k in range(11):
        z1 = -16.0 - k * 9.5
        z0 = z1 - 9.5 if k < 10 else -hz
        masses.append(((-122.0, -104.0, z0, z1), 15.0 + (k + 0.4) * 6.9, ROCK))
    for area, top, colour in masses:
        done.append(area)
        x0, x1, z0, z1 = area
        cap = 0.8 if top < 29.0 else 3.6
        bx(b, x0, x1, 12.0, top - cap, z0, z1, colour)
        bx(b, x0, x1, top - cap, top, z0, z1, SNOW if top < 60 else "#ffe4da", studs=top < 29.0)
    # the grotto's roof, and its front with the mouth in it
    bx(b, 52.0, 100.0, 30.0, 50.0, -98.0, -58.0, ROCK_WARM)
    snow(b, 52.0, 100.0, -98.0, -58.0, 50.0, 0.4, "#ffe2d8")
    openings(b, "x", -59.0, 2.0, 52.0, 100.0, 12.0, 30.0, ROCK_WARM, [(68.0, 77.0, 12.0, 25.0)])
    done.append((52.0, 68.0, -60.0, -58.0))
    done.append((77.0, 100.0, -60.0, -58.0))
    # ---- the top of the shelf, by place
    lay(b, done, TERRACE, 12.0, YARD, STONE_PALE, studs=True)
    lay(b, done, (LANE_W[0], LANE_W[1], -50.0, 36.0), 12.0, YARD, SNOW_COOL, studs=True)
    lay(b, done, (LANE_E[0], LANE_E[1], -58.0, 36.0), 12.0, YARD, SNOW_COOL, studs=True)
    lay(b, done, (52.0, 100.0, -98.0, -58.0), 12.0, YARD, "#bfe4f6", studs=True)
    lay(b, done, (-104.0, LANE_W[0], -16.0, 24.0), 12.0, YARD, "#c9b8b0", studs=True)
    lay(b, done, shelf, 12.0, YARD, SNOW, studs=True)
    # ---- the garden: two terraces either side of the fountain court
    for sx in (-1.0, 1.0):
        def r(a: float, c: float, z0: float, z1: float) -> Rect:
            return (a, c, z0, z1) if sx > 0 else (-c, -a, z0, z1)
        for (x0, x1, z0, z1), top in ((r(9.0, 60.0, 36.0, 46.0), L2), (r(9.0, 60.0, 46.0, 58.0), L1)):
            bx(b, x0, x1, 0.0, top - 0.8, z0, z1, STONE)
            bx(b, x0, x1, top - 0.8, top, z0, z1, SNOW, studs=True)
    # the lanes run on down to the garden: the toboggan runs
    for x0, x1 in (LANE_W, LANE_E):
        n = 14
        for i in range(n):
            z = 36.0 + i * 1.9
            top = YARD - (i + 1) * YARD / n
            if top > 0.2:
                bx(b, x0, x1, 0.0, top - 0.5, z, z + 1.9, ROCK)
                bx(b, x0, x1, top - 0.5, top, z, z + 1.9, SNOW if i % 2 else SNOW_COOL)
    # ---- the edges
    bx(b, -hx, -122.0, 0.0, 16.0, 36.0, 66.0, ROCK)
    bx(b, -hx, -122.0, 0.0, 9.0, 66.0, hz, ROCK)
    bx(b, 122.0, hx, 0.0, 17.0, 36.0, 70.0, ROCK)
    bx(b, 122.0, hx, 0.0, 9.5, 70.0, hz, ROCK)
    bx(b, -hx, -122.0, 16.0, 16.0 + 2.0, 36.0, 66.0, SNOW)
    bx(b, -hx, -122.0, 9.0, 9.0 + 2.0, 66.0, hz, SNOW)
    bx(b, 122.0, hx, 17.0, 17.0 + 2.0, 36.0, 70.0, SNOW)
    bx(b, 122.0, hx, 9.5, 9.5 + 2.0, 70.0, hz, SNOW)
    # the parapet over the valley, piers along it, and nobody over it
    bx(b, -122.0, 122.0, 0.0, 3.0, 102.4, 104.0, STONE)
    bx(b, -122.0, 122.0, 3.0, 3.4, 102.2, 104.2, STONE_PALE)
    snow(b, -121.8, 121.8, 102.3, 104.1, 3.4, 0.3)
    for i in range(16):
        x = -120.0 + i * 16.0
        bx(b, x - 1.2, x + 1.2, 0.0, 4.4, 102.0, 104.4, STONE_PALE)
        snow(b, x - 1.3, x + 1.3, 101.9, 104.5, 4.4, 0.4)
    bx(b, -122.0, 122.0, 3.4, 95.0, 103.0, 104.0, "#ffffff", alpha=0.0)
    for x0, x1 in ((-123.4, -122.4), (122.4, 123.4)):
        bx(b, x0, x1, 8.0, 95.0, -103.9, 103.9, "#ffffff", alpha=0.0)


def _height(x: float, z: float) -> float:
    """How high the mountains stand at (x, z), outside the place itself: the
    valley falls away to the south, its sides rise, and the peaks stand over
    everything."""
    h = max(16.0 - 0.33 * (z + 50.0), -128.0)
    side = abs(x) - 160.0
    if side > 0:
        h += side * (0.5 if z < 60 else 0.4)
    for px, pz, top, k in ((112.0, -400.0, 300.0, 1.12), (-70.0, -400.0, 262.0, 1.05), (-330.0, -260.0, 270.0, 1.0),
                           (360.0, -200.0, 300.0, 1.1), (-450.0, 60.0, 190.0, 0.8), (460.0, 130.0, 210.0, 0.85),
                           (-250.0, 590.0, 150.0, 0.95), (-60.0, 640.0, 96.0, 0.9), (110.0, 620.0, 176.0, 1.05),
                           (330.0, 560.0, 140.0, 0.9)):
        d = math.hypot(x - px, z - pz)
        h = max(h, top - k * d)
    return h


def _mix(a: str, c: str, k: float) -> str:
    k = max(0.0, min(1.0, k))
    x = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    y = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join("%02x" % int(round(p + (q - p) * k)) for p, q in zip(x, y))


def _horn(b: ArenaArea, rng: random.Random, x: float, z: float, y0: float, y1: float, half: float,
          n: int) -> None:
    """A peak, in slabs that narrow and lean as they climb: its west side in
    the sun, its east side in the blue, snow on every ledge."""
    lean = half * 0.34
    for k in range(n):
        f, g = k / float(n), (k + 1) / float(n)
        w = half * (1.0 - f) ** 1.12 + 7.0
        ya, yb = y0 + (y1 - y0) * f, y0 + (y1 - y0) * g
        cx = x - lean * f * f + rng.uniform(-0.05, 0.05) * w
        cz = z + rng.uniform(-0.05, 0.05) * w
        d = w * rng.uniform(0.86, 1.0)
        t = (yb - ya)
        bare = k % 3 == 1
        sun, shade = _mix("#ffe6dc", "#ffc2ae", f), _mix("#cccdf2", "#dcc6e8", f)
        rock_s, rock_c = "#c49a9e", "#9c92c0"
        ledge = t * (0.72 if not bare else 0.3)
        for x0, x1, warm in ((cx - w, cx - w * 0.12, True), (cx - w * 0.12, cx + w, False)):
            lift = 0.0 if warm else -t * 0.16
            deep = d if warm else d * 0.93
            foot = ya - (16.0 if k else 150.0)
            bx(b, x0, x1, foot, yb - ledge + lift, cz - deep, cz + deep, rock_s if warm else rock_c, collide=False)
            bx(b, x0 - 1.2, x1 + 1.2, yb - ledge + lift, yb + lift, cz - deep - 1.2, cz + deep + 1.2, sun if warm else shade,
               collide=False)
        # a buttress on the side you see
        if k < n - 2:
            bw = w * rng.uniform(0.24, 0.4)
            ox = rng.uniform(-0.6, 0.6) * w
            hh = t * rng.uniform(0.5, 0.95)
            bx(b, cx + ox - bw, cx + ox + bw, ya - (17.3 if k else 121.0), ya + hh * 0.5, cz + d - 6.0, cz + d + bw * 0.8, rock_s if ox < 0 else rock_c,
               collide=False)
            bx(b, cx + ox - bw - 1.0, cx + ox + bw + 1.0, ya + hh * 0.5, ya + hh, cz + d - 6.0, cz + d + bw * 0.8 + 1.0,
               sun if ox < 0 else shade, collide=False)


def _alps(b: ArenaArea, rng: random.Random) -> None:
    """The mountains, in blocks: snow on top, rock down the sides, the last
    of the sun on whatever is high enough to catch it, firs on the lower
    slopes, and a village with its lamps lit at the bottom of the valley."""
    hx, hz = HALF[0] + b.margin, HALF[1] + b.margin
    cells: List[Tuple[float, float, float]] = []
    inner: Rect = (-hx, hx, -hz, hz)
    for size, reach in ((31.0, 62.0), (54.0, 216.0), (92.0, 620.0)):
        x0, x1, z0, z1 = inner
        nx, nz = int(math.ceil(reach / size)), int(math.ceil(reach / size))
        outer = (x0 - nx * size, x1 + nx * size, z0 - nz * size, z1 + nz * size)
        for area in (rect(outer[0], outer[1], outer[2], z0), rect(outer[0], outer[1], z1, outer[3]),
                     rect(outer[0], x0, z0, z1), rect(x1, outer[1], z0, z1)):
            cx, cz = max(1, int(round((area[1] - area[0]) / size))), max(1, int(round((area[3] - area[2]) / size)))
            for i in range(cx):
                for j in range(cz):
                    cells.append((area[0] + (area[1] - area[0]) * i / cx, area[0] + (area[1] - area[0]) * (i + 1) / cx,
                                  area[2] + (area[3] - area[2]) * j / cz, area[2] + (area[3] - area[2]) * (j + 1) / cz,
                                  size))
        inner = outer
        if inner[3] - inner[2] > 1300:
            break
    for x0, x1, z0, z1, size in cells:
        cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
        far = math.hypot(cx, cz)
        if far > 660.0:
            continue
        h = _height(cx, cz) + rng.uniform(-0.22, 0.22) * size * (1.0 if cz < 330 or abs(cx) > 230 else 0.1)
        if cz > 120.0 and abs(cx) < 160.0 and size < 40.0:
            h = min(h, -14.0 - (cz - 120.0) * 0.5)
        h = max(h, -128.0) + rng.uniform(0.0, 0.9)
        glow = (h - 60.0) / 210.0
        top = _mix(SNOW_COOL if h < 60 else "#fbeaf0", "#ffd0bc", glow * 1.15)
        side = _mix("#d2d6f6", "#ffc6b8", glow * 1.1)
        wall = _mix(ROCK, "#c09aa4", glow)
        # snow half way down each step of it, rock under that; here and
        # there a face too steep to hold any
        cap = (0.5 if rng.random() < 0.72 else 0.16) * (size if size < 60 else 56.0)
        deep, g = 30.0 + size * 1.5, rng.uniform(0.3, 1.1)
        bx(b, x0, x1, h - deep, h - cap, z0, z1, wall, collide=False)
        bx(b, x0 - g, x1 + g, h - cap, h, z0 - g, z1 + g, _mix(top, side, 0.35), collide=False)
        # firs, thinning out towards the snow line
        if size < 60.0 and h < 84.0:
            for _ in range(rng.choice((1, 2, 2, 3)) if size < 40 else rng.choice((1, 2, 2))):
                far_fir(b, cx + rng.uniform(-0.42, 0.42) * (x1 - x0), h - 0.4, cz + rng.uniform(-0.42, 0.42) * (z1 - z0),
                        rng.uniform(1.2, 2.2), rng.randrange(3))
    _horn(b, rng, 118.0, -392.0, 150.0, 505.0, 150.0, 19)
    _horn(b, rng, -78.0, -404.0, 150.0, 372.0, 130.0, 13)
    _horn(b, rng, -350.0, -250.0, 150.0, 330.0, 120.0, 10)
    _horn(b, rng, 372.0, -190.0, 160.0, 352.0, 120.0, 10)
    # ---- the village, the lake frozen beside it, the road with its lamps
    vy = -126.6
    bx(b, -190.0, -40.0, vy, vy + 0.8, 300.0, 400.0, ICE, collide=False)
    bx(b, -176.0, -60.0, vy + 0.8, vy + 1.0, 312.0, 388.0, "#d6f2ff", collide=False)
    for i in range(22):
        x = -20.0 + (i % 6) * 26.0 + rng.uniform(-5.0, 5.0)
        z = 292.0 + (i // 6) * 30.0 + rng.uniform(-6.0, 6.0)
        w, d, hh = rng.uniform(11.0, 16.0), rng.uniform(10.0, 13.0), rng.uniform(8.0, 12.0)
        bx(b, x - w / 2, x + w / 2, vy - 2.0, vy + hh, z - d / 2, z + d / 2,
           rng.choice((PLASTER, "#e8c8a0", TIMBER, "#d8a878")), collide=False)
        gable_roof(b, (x - w / 2, x + w / 2, z - d / 2, z + d / 2), vy + hh, 6.0, "x" if i % 2 else "z", TIMBER_DARK,
                   1.6, 0.9)
        for dx in (-0.25, 0.25):
            b.box([x + dx * w, vy + hh * 0.55, z - d / 2 - 0.15], [2.6, 3.0, 0.3], AMBER, material="neon", collide=False)
    # its church, a spire over the roofs
    bx(b, 62.0, 78.0, vy - 2.0, vy + 16.0, 372.0, 400.0, PLASTER, collide=False)
    bx(b, 64.0, 76.0, vy - 2.0, vy + 38.0, 360.0, 372.0, PLASTER, collide=False)
    b.cone([70.0, vy + 53.0, 366.0], [15.0, 30.0, 15.0], CRANBERRY, collide=False)
    gable_roof(b, (62.0, 78.0, 372.0, 400.0), vy + 16.0, 8.0, "z", CRANBERRY_DARK, 1.0, 0.9)
    b.box([70.0, vy + 28.0, 359.85], [5.0, 5.0, 0.3], LAMP, material="neon", collide=False)


# ================================================================ the roofs
def _roof_solids(b: ArenaArea) -> None:
    """The big roof as bodies meet it, from under it and from above: a step
    to every stride, out of sight in the thickness of the slope."""
    n = 14
    for sign, edge in ((1.0, Z1), (-1.0, Z0)):
        run = abs(edge - RIDGE_Z)
        for i in range(n):
            u0, u1 = run * i / n, run * (i + 1) / n
            z0, z1 = sorted((RIDGE_Z + sign * u0, RIDGE_Z + sign * u1))
            y = RIDGE - PITCH * u1                 # the underside, at its lower edge
            bx(b, X0 + 0.4, X1 - 0.4, y + 0.5, y + 2.9, z0, z1, "#ffffff", alpha=0.0)


def _main_roof(b: ArenaArea, rng: random.Random) -> None:
    x0, x1 = X0 - 3.0, X1 + 3.0
    over = 3.8
    for sign, edge in ((1.0, Z1), (-1.0, Z0)):
        zr, ze = RIDGE_Z - sign * 0.4, edge + sign * over
        yr, ye = RIDGE + 0.4 * PITCH, EAVE - over * PITCH
        # the boards you see from the attic, the shingles, the snow
        slope(b, "x", x0 + 3.0, x1 - 3.0, zr, yr, edge, EAVE, 0.3, TIMBER, lift=0.0)
        slope(b, "x", x0, x1, zr, yr, ze, ye, 0.8, CRANBERRY_DARK, lift=0.35, decal="")
        slope(b, "x", x0 + 0.5, x1 - 0.5, zr, yr, ze - sign * 0.9, ye + 0.9 * PITCH, 1.5, SNOW, lift=1.15)
        # the snow has slid here and there, and shows the shingles
        for k in range(6):
            x = x0 + 8.0 + (k + rng.uniform(0.2, 0.8)) * (x1 - x0 - 16.0) / 6.0
            if abs(x) < 24.0 and sign > 0:
                continue
            w = rng.uniform(5.0, 9.0)
            z = edge + sign * (over - 1.6)
            y = EAVE - (over - 1.6) * PITCH
            slope(b, "x", x - w / 2, x + w / 2, z - sign * 3.6, y + 3.6 * PITCH, z + sign * 1.7, y - 1.7 * PITCH, 0.5,
                  CRANBERRY, lift=2.3)
            slope(b, "x", x - w / 2 + 0.6, x + w / 2 - 0.6, z - sign * 6.2, y + 6.2 * PITCH, z - sign * 2.6,
                  y + 2.6 * PITCH, 0.8, SNOW, lift=2.45)
        # rafters, inside
        for k in range(13):
            x = X0 + T + 2.0 + k * (X1 - X0 - 2 * T - 4.0) / 12.0
            slope(b, "x", x - 0.4, x + 0.4, zr, yr - 0.55, edge - sign * T, EAVE + T * PITCH - 0.55, 0.6, TIMBER_DARK)
        # the eaves' board, scalloped, and its icicles
        z = edge + sign * (over + 0.05)
        zz = sorted((z, z + sign * 0.3))
        bx(b, x0, x1, ye - 1.3, ye + 0.35, zz[0], zz[1], TIMBER_LIGHT)
        for k in range(18):
            x = x0 + 2.0 + k * (x1 - x0 - 4.0) / 17.0 + rng.uniform(-0.9, 0.9)
            h = rng.uniform(1.4, 4.2)
            if sign > 0 and abs(x) < 23.0:
                continue
            b.cone([x, ye - 0.9 - h / 2.0, z - sign * 0.2], [0.55, h, 0.55], ICE, r=[math.pi, 0.0, 0.0],
                   material="glass", alpha=0.85, collide=False)
    bx(b, x0, x1, RIDGE + 1.2, RIDGE + 3.4, RIDGE_Z - 1.6, RIDGE_Z + 1.6, SNOW)
    # the gable ends: boards in steps, behind their bargeboards
    n = 9
    for x, sx in ((X0 + H, -1.0), (X1 - H, 1.0)):
        for k in range(n):
            y0 = EAVE + 2.0 + (RIDGE - EAVE - 2.0) * k / n
            y1 = EAVE + 2.0 + (RIDGE - EAVE - 2.0) * (k + 1) / n
            half = (RIDGE - y0) / PITCH - 0.4
            bx(b, x - H, x + H, y0, y1, RIDGE_Z - half, RIDGE_Z + half, TIMBER_DARK if k % 2 else TIMBER)
        for sign, edge in ((1.0, Z1), (-1.0, Z0)):
            xx = x + sx * 3.0
            slope(b, "x", xx - 0.35, xx + 0.35, RIDGE_Z, RIDGE + 0.4, edge + sign * over, EAVE - over * PITCH + 0.4, 1.5,
                  HONEY, lift=-0.6)
        # a painted sun up in the gable, two lit windows under it
        face = x + sx * (H + 0.08)
        b.box([face, 69.5, RIDGE_Z], [0.14, 6.6, 6.6], CREAM, collide=False, decal="edel_sundial",
              r=None)["dw"] = 1
        for dz in (-6.4, 6.4):
            b.box([face, 63.6, RIDGE_Z + dz], [0.14, 4.4, 3.6], AMBER, material="neon", collide=False)
            for (dy, dd, sy, sd) in ((0.0, 0.0, 4.4, 0.3), (0.0, 0.0, 0.3, 3.6), (2.35, 0.0, 0.5, 4.4), (-2.35, 0.0, 0.5, 4.4)):
                b.box([face + sx * 0.1, 63.6 + dy, RIDGE_Z + dz + dd], [0.16, sy, sd], TIMBER_LIGHT, collide=False)


def _dormer(b: ArenaArea, x: float, sign: float, w: float = 6.0) -> None:
    """A dormer in the big roof (``sign`` +1 the front): built up in steps
    from the slope, so nothing of it hangs in the attic."""
    edge = Z1 if sign > 0 else Z0
    zf = edge - sign * 3.0                       # its face
    top = EAVE + 3.0 * PITCH + 7.4
    n = 5
    depth = 7.4 / PITCH
    for i in range(n):
        za, zb = zf - sign * depth * i / n, zf - sign * depth * (i + 1) / n
        y = EAVE + (abs(edge - za)) * PITCH + 2.2
        lo, hi = sorted((za, zb))
        bx(b, x - w / 2, x + w / 2, y, top + 0.2, lo, hi, TIMBER if i else PLASTER)
    out = zf + sign * 0.1
    lo, hi = sorted((zf - sign * 0.05, out))
    bx(b, x - 1.8, x + 1.8, top - 4.6, top - 0.8, lo, hi, AMBER, material="neon", collide=False)
    lo, hi = sorted((zf, zf + sign * 0.22))
    for dx, sx in ((-2.1, 0.6), (2.1, 0.6), (0.0, 0.24)):
        bx(b, x + dx - sx / 2, x + dx + sx / 2, top - 4.8, top - 0.6, lo, hi, CREAM_PAINT, collide=False)
    bx(b, x - 2.6, x + 2.6, top - 5.2, top - 4.7, lo, hi + (0.5 if sign > 0 else 0.0), CREAM_PAINT, collide=False)
    for dx in (-3.0 + 0.55, 3.0 - 0.55):
        bx(b, x + dx * 1.02 - 0.45, x + dx * 1.02 + 0.45, top - 4.6, top - 0.8, lo - 0.04, hi + 0.04, PINE, collide=False)
    a, c = sorted((zf + sign * 1.4, zf - sign * (depth + 2.0)))
    gable_roof(b, (x - w / 2, x + w / 2, a, c), top + 0.2, 3.6, "z", CRANBERRY_DARK, 0.9, 0.8)


def _front_gable(b: ArenaArea) -> None:
    """The great gable over the front door: its painted wall, the carillon's
    stage, the clock that is counting down to midnight."""
    half, top = 20.0, 75.4
    k = (top - EAVE) / half
    n = 10
    for i in range(n):
        y0, y1 = EAVE + (top - EAVE) * i / n, EAVE + (top - EAVE) * (i + 1) / n
        w = (top - y0) / k - 0.7
        bx(b, -w, w, y0, y1, Z1 - T, Z1, CREAM if i % 2 else PLASTER, collide=False)
    # the roof of it, in strips that stop where they meet the big slope
    m, over = 8, 5.0
    for sx in (-1.0, 1.0):
        for i in range(m):
            u0, u1 = (half + 2.8) * i / m, (half + 2.8) * (i + 1) / m
            y0, y1 = top - k * u0, top - k * u1
            back = RIDGE_Z + (RIDGE - (y0 + y1) / 2.0) / PITCH - 1.0
            z1 = Z1 + over
            slope(b, "z", max(-2.0, min(z1 - 1.0, back)), z1, sx * u0, y0, sx * u1, y1, 0.9, CRANBERRY_DARK, lift=0.2)
            slope(b, "z", max(-2.0, min(z1 - 1.0, back - 1.0)), z1 - 0.7, sx * u0, y0, sx * min(u1, half + 2.0),
                  top - k * min(u1, half + 2.0), 1.5, SNOW, lift=1.1)
        # the bargeboards, carved, and the finial
        slope(b, "z", Z1 + over - 0.1, Z1 + over + 0.6, 0.0, top + 0.6, sx * (half + 2.8), top + 0.6 - k * (half + 2.8),
              2.0, HONEY, lift=-1.1)
        slope(b, "z", Z1 + over + 0.6, Z1 + over + 0.9, 0.0, top - 0.6, sx * (half + 2.8), top - 0.6 - k * (half + 2.8),
              0.7, CRANBERRY, lift=-1.0)
        # a brace under each side of it
        slope(b, "z", Z1 + 0.2, Z1 + 1.2, sx * 17.0, EAVE - 1.5, sx * 9.0, EAVE + 6.6, 0.9, TIMBER_DARK)
    bx(b, -1.0, 1.0, top - 6.0, top + 4.4, Z1 + over - 0.4, Z1 + over + 0.5, TIMBER_DARK, collide=False)
    b.add("star", [0.0, top + 6.6, Z1 + over], [4.6, 4.6, 0.8], GOLD, collide=False, material="neon")
    # painted boughs either side of the clock, the year it still is
    for sx in (-1.0, 1.0):
        b.box([sx * 9.6, 62.0, Z1 + 0.07], [6.4, 8.0, 0.14], CREAM_PAINT, decal="edel_bough", collide=False)
    # the carillon's stage: a carved bay under the clock, its doors either
    # side, a roof of its own
    y0, y1 = 50.7, 56.9
    bx(b, -10.0, 10.0, y0 - 1.0, y0, Z1, Z1 + 5.0, TIMBER_DARK)
    bx(b, -10.4, 10.4, y0 - 2.2, y0 - 1.0, Z1, Z1 + 4.4, HONEY)
    for x0, x1 in ((-10.0, -7.6), (7.6, 10.0)):
        bx(b, x0, x1, y0, y1, Z1, Z1 + 4.6, TIMBER)
        b.box([(x0 + x1) / 2.0, y0 + 2.8, Z1 + 4.68], [1.9, 5.0, 0.16], PINE, decal="edel_bough", collide=False)
    bx(b, -7.6, 7.6, y0, y1, Z1 + 0.01, Z1 + 0.35, "#243a78", collide=False, decal="edel_night")
    # (nobody climbs in with the dancers)
    bx(b, -7.6, 7.6, y0 + 0.02, y1, Z1 + 0.4, Z1 + 4.4, "#ffffff", alpha=0.0)
    rail(b, "x", Z1 + 4.75, -10.0, 10.0, y0, h=1.5, decal="edel_rail_gilt", colour=CREAM_PAINT, cap=GOLD)
    bx(b, -10.8, 10.8, y1, y1 + 0.6, Z1, Z1 + 5.4, HONEY)
    snow(b, -10.9, 10.9, Z1, Z1 + 5.5, y1 + 0.6, 0.4)


def _west_top(b: ArenaArea) -> None:
    """The cuckoo tower's head: the biggest cuckoo clock in the Alps, a
    chalet with a dial, the bird's door over it, pine cones for weights."""
    x0, x1, z0, z1 = -73.0, -54.6, -36.0, -18.6
    y0, y1 = 61.0, 75.0
    bx(b, x0, x1, y0, y1, z0, z1, TIMBER)
    bx(b, x0 - 0.8, x1 + 0.8, y0 - 1.2, y0, z0 - 0.8, z1 + 0.8, HONEY)
    cx = (x0 + x1) / 2.0
    for dx in (-7.6, 7.6):
        bx(b, cx + dx - 0.9, cx + dx + 0.9, y0, y1, z1, z1 + 0.9, HONEY)
        b.box([cx + dx, y0 + 7.0, z1 + 0.98], [1.7, 12.0, 0.16], PINE, collide=False, decal="edel_bough")
    # the gable over the dial, in steps, leaves up its edges
    for i in range(6):
        w = 9.2 - i * 1.55
        bx(b, cx - w, cx + w, y1 + i * 1.9, y1 + (i + 1) * 1.9, z0 + 1.0, z1, TIMBER_LIGHT if i % 2 else TIMBER,
           collide=False)
    for sx in (-1.0, 1.0):
        for lift, t, c, g in ((0.0, 0.9, CRANBERRY_DARK, 0.0), (0.9, 1.6, SNOW, 0.8)):
            slope(b, "z", z0 - 2.0 + g, z1 + 3.0 - g, cx, y1 + 12.4, cx + sx * (12.2 - g), y1 - 2.2 + g * 1.2, t, c, lift=lift)
        slope(b, "z", z1 + 2.9, z1 + 3.5, cx, y1 + 12.8, cx + sx * 12.4, y1 - 2.0, 1.8, HONEY, lift=-1.0)
        for i in range(4):
            u = 2.4 + i * 2.8
            b.add("leaf", [cx + sx * u, y1 + 12.0 - u * 1.18, z1 + 3.9], [2.0, 4.4, 0.6], PINE if i % 2 else "#3a8a4a",
                  r=[0.0, 0.0, -sx * 0.86], collide=False)
    # the dial's board and the bird's doorway
    b.cyl([cx, y0 + 6.2, z1 + 0.3], [11.6, 0.6, 11.6], TIMBER_DARK, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    b.add("disc", [cx, y0 + 6.2, z1 + 0.4], [9.6, 9.6, 0.9], CREAM_PAINT, collide=False, decal="edel_dial")
    bx(b, cx - 2.3, cx + 2.3, y1 + 0.4, y1 + 5.6, z1, z1 + 0.31, "#2a1a18", collide=False)
    for a, c in ((cx - 2.9, cx - 2.3), (cx + 2.3, cx + 2.9)):
        bx(b, a, c, y1 - 0.2, y1 + 6.2, z1, z1 + 0.8, HONEY, collide=False)
    bx(b, cx - 3.0, cx + 3.0, y1 + 5.6, y1 + 6.4, z1, z1 + 1.0, HONEY, collide=False)
    bx(b, cx - 3.0, cx + 3.0, y1 - 0.4, y1 + 0.4, z1, z1 + 2.2, HONEY, collide=False)
    bx(b, cx - 0.4, cx + 0.4, y1 + 8.0, y1 + 13.4, z1 + 2.7, z1 + 3.5, TIMBER_DARK, collide=False)
    b.add("star", [cx, y1 + 14.6, z1 + 3.2], [3.4, 3.4, 0.7], GOLD, collide=False, material="neon")


def _east_top(b: ArenaArea) -> None:
    """The east tower's lookout, glazed all round, under a copper onion."""
    x0, x1, z0, z1 = X1, 70.0, Z0, -20.0
    top = 76.4
    for x in (x0 + 0.6, x1 - 0.6):
        for z in (z0 + 0.6, z1 - 0.6):
            bx(b, x - 0.6, x + 0.6, LOOK, top, z - 0.6, z + 0.6, STONE_PALE)
    for axis, at, lo, hi in (("x", z0 + 0.6, x0 + 1.2, x1 - 1.2), ("x", z1 - 0.6, x0 + 1.2, x1 - 1.2),
                             ("z", x0 + 0.6, z0 + 1.2, z1 - 1.2), ("z", x1 - 0.6, z0 + 1.2, z1 - 1.2)):
        mid = (lo + hi) / 2.0
        rows = [(lo, hi, LOOK, LOOK + 2.8, STONE_PALE, {}), (lo, hi, LOOK + 2.8, top - 1.4, "#bfe0f4",
                 {"material": "glass", "alpha": 0.22}), (lo, hi, top - 1.4, top, STONE_PALE, {})]
        for a, c, ya, yb, colour, kw in rows:
            t = 0.5 if not kw else 0.16
            if axis == "x":
                bx(b, a, c, ya, yb, at - t, at + t, colour, **kw)
            else:
                bx(b, at - t, at + t, ya, yb, a, c, colour, **kw)
        for u in (mid - 1.9, mid + 1.9):
            if axis == "x":
                bx(b, u - 0.2, u + 0.2, LOOK + 2.8, top - 1.4, at - 0.3, at + 0.3, TIMBER_LIGHT)
            else:
                bx(b, at - 0.3, at + 0.3, LOOK + 2.8, top - 1.4, u - 0.2, u + 0.2, TIMBER_LIGHT)
    bx(b, x0 - 1.0, x1 + 1.0, top, top + 1.2, z0 - 1.0, z1 + 1.0, STONE_PALE)
    bx(b, x0 - 1.4, x1 + 1.4, top + 1.2, top + 1.7, z0 - 1.4, z1 + 1.4, COPPER)
    snow(b, x0 - 1.2, x1 + 1.2, z0 - 1.2, z1 + 1.2, top + 1.7, 0.5)
    cx, cz, y = (x0 + x1) / 2.0, (z0 + z1) / 2.0, top + 1.8
    b.sphere([cx, y + 4.6, cz], [15.6, 11.6, 15.6], COPPER, collide=False)
    b.sphere([cx, y + 7.6, cz], [13.0, 8.0, 13.0], SNOW, collide=False)
    b.cyl([cx, y + 11.6, cz], [4.2, 4.0, 4.2], STONE_PALE, collide=False)
    b.sphere([cx, y + 15.0, cz], [7.0, 5.6, 7.0], COPPER, collide=False)
    b.cone([cx, y + 20.6, cz], [4.0, 9.0, 4.0], COPPER, collide=False)
    b.sphere([cx, y + 25.6, cz], [1.7, 1.7, 1.7], GOLD, collide=False, material="metal")
    # the corners of the tower, quoins from the yard up
    for k in range(8):
        y0 = YARD + k * 6.4
        bx(b, 70.0 - 0.6, 70.18, y0, y0 + 3.2, z1 - 1.8, z1 + 0.18, STONE)
        bx(b, 70.0 - 0.6, 70.18, y0, y0 + 3.2, z0 - 0.18, z0 + 1.8, STONE)
    for y in (F1 - 0.4, F2 - 0.4, AT - 0.4, LOOK - 1.0):
        bx(b, X1, 70.4, y, y + 0.9, z1, z1 + 0.4, STONE)
        bx(b, X1, 70.4, y, y + 0.9, z0 - 0.4, z0, STONE)
        bx(b, 70.0, 70.4, y, y + 0.9, z0, z1, STONE)


def _chimneys(b: ArenaArea) -> None:
    for x, z, h in ((-38.0, -27.4, 86.0), (-24.0, 6.0, 88.0), (28.0, -27.4, 86.0), (46.0, 4.0, 88.0)):
        for k in range(int((h - AT) // 4.0) + 1):
            y0, y1 = AT + k * 4.0, min(h, AT + (k + 1) * 4.0)
            if y1 - y0 > 0.1:
                wrapped(bx(b, x - 2.0, x + 2.0, y0, y1, z - 1.5, z + 1.5, "#b8644c", decal="bricks"))
        bx(b, x - 2.4, x + 2.4, h, h + 0.9, z - 1.9, z + 1.9, STONE)
        for dx in (-1.1, 1.1):
            b.cyl([x + dx, h + 1.9, z], [1.1, 2.0, 1.1], "#8a4438", collide=False)
        snow(b, x - 2.3, x + 2.3, z - 1.8, z + 1.8, h + 0.9, 0.4)


def _roofs(b: ArenaArea, rng: random.Random) -> None:
    _roof_solids(b)
    _main_roof(b, rng)
    for x in (-46.0, -31.0, 31.0, 46.0):
        _dormer(b, x, 1.0)
    for x in (-42.0, -14.0, 14.0, 42.0):
        _dormer(b, x, -1.0)
    _front_gable(b)
    _west_top(b)
    _east_top(b)
    _chimneys(b)


# ================================================================ the front
VERANDA = (X0, X1, Z1, 28.0)
BALCONY = (X0, X1, Z1, 26.0)
ARCHES = (-20.0, 20.0)                      # across the veranda: where it can be snowed shut
POSTS = (-55.3, -46.2, -37.6, -28.0, -18.6, -7.2, 7.2, 18.6, 28.8, 38.8, 47.6, 55.3)


def _dress_windows(b: ArenaArea, w: AlpWalls) -> None:
    """Every window of the house from outside: shutters with a heart sawn in
    them, a painted scroll over it, a box of fir and berries under it with
    the snow on."""
    wins: List[List[float]] = []
    b.extra["windows"] = wins          # (where the slide is seen going by)
    for wall in w.walls:
        if wall["t"] < 1.0 or wall["y0"] < 13.0 or wall["y0"] >= AT:
            continue
        at, axis, out = wall["at"], wall["axis"], wall["out"]
        outer = (axis == "x" and at in (Z0 + H, Z1 - H)) or (axis == "z" and at in (X0 + H, X1 - H))
        if not outer:
            continue
        face = at + out * H
        holes = sorted(wall["holes"])
        timber = wall["y0"] >= F2
        lo_end, hi_end = wall["lo"], wall["hi"]
        for k, (a, c, sill, top, kind) in enumerate(holes):
            if kind != "win" or top - sill > 11.0:
                continue
            if axis == "z" and at > 0 and sill < F2 and a > 0:
                continue                    # over the winter garden's roof

            def put(u0: float, u1: float, y0: float, y1: float, d0: float, d1: float, colour: str, **kw: Any):
                e0, e1 = sorted((face + out * d0, face + out * d1))
                if axis == "x":
                    return bx(b, u0, u1, y0, y1, e0, e1, colour, **kw)
                return bx(b, e0, e1, y0, y1, u0, u1, colour, **kw)
            turn = {("x", 1): 0.0, ("x", -1): math.pi, ("z", 1): math.pi / 2.0, ("z", -1): -math.pi / 2.0}[(axis, out)]
            before = [h for h in holes if h[1] <= a]
            after = [h for h in holes if h[0] >= c]
            left = a - (max(h[1] for h in before) + 0.5 if before else lo_end)
            right = (min(h[0] for h in after) - 0.5 if after else hi_end) - c
            # (between two windows the wall is shared)
            left = left / 2.0 + 0.4 if before and before[-1][4] == "win" else left
            right = right / 2.0 + 0.4 if after and after[0][4] == "win" else right
            for room_, edge, sgn in ((left - 0.6, a - 0.55, -1.0), (right - 0.6, c + 0.55, 1.0)):
                sw = min(1.8, (c - a) / 2.0 - 0.3, room_ - 0.15)
                if sw < 0.9:
                    continue
                u0, u1 = sorted((edge, edge + sgn * sw))
                p = [0.0, (sill + top) / 2.0, 0.0]
                p[0 if axis == "x" else 2] = (u0 + u1) / 2.0
                p[2 if axis == "x" else 0] = face + out * 0.13
                b.box(p, [u1 - u0, top - sill + 0.4, 0.26], PINE if not timber else CREAM_PAINT, r=[0.0, turn, 0.0],
                      decal="edel_shutter" if not timber else "edel_shutter_white")
            # the bars, white
            mid = (a + c) / 2.0
            wins.append([round(v, 1) for v in ((mid, (sill + top) / 2.0, face) if axis == "x" else (face, (sill + top) / 2.0, mid))]
                        + [0 if axis == "x" else 1, int(out), round(c - a, 1), round(top - sill, 1)])
            put(mid - 0.13, mid + 0.13, sill + 0.05, top - 0.05, -T / 2.0 - 0.2, -T / 2.0 + 0.2, CREAM_PAINT)
            put(a, c, sill + (top - sill) * 0.62 - 0.12, sill + (top - sill) * 0.62 + 0.12, -T / 2.0 - 0.18, -T / 2.0 + 0.18,
                CREAM_PAINT)
            # over it a painted scroll, under it the box
            if not timber and top + 2.4 < wall["y1"] + 0.2:
                p = [mid, top + 1.5, face + out * 0.05] if axis == "x" else [face + out * 0.05, top + 1.5, mid]
                b.box(p, [c - a + 1.6, 1.8, 0.1], PLASTER, collide=False, decal="edel_scroll", r=[0.0, turn, 0.0])
            put(a - 0.3, c + 0.3, sill - 1.45, sill - 0.5, 0.0, 0.9, TIMBER)
            put(a - 0.15, c + 0.15, sill - 0.5, sill + 0.1, 0.14, 0.78, "#27744f")
            for f in (0.25, 0.75):
                u = a + (c - a) * f
                put(u - 0.4, u + 0.4, sill - 0.42, sill + 0.02, 0.76, 0.98, CRANBERRY, collide=False)
            put(a - 0.05, c + 0.05, sill + 0.1, sill + 0.32, 0.18, 0.74, SNOW, collide=False)


def _bands(b: ArenaArea) -> None:
    """The storeys marked round the sides and the back: carved bands, corner
    stones, a stone foot to the walls."""
    for y in (F1 - 0.45, F2 - 0.45):
        # (the great window interrupts the lower one)
        for x0, x1 in (((X0, X1),) if y > F1 + 5 else ((X0, -10.8), (10.8, X1))):
            bx(b, x0, x1, y, y + 0.9, Z0 - 0.34, Z0, TIMBER_LIGHT)
        bx(b, X0 - 0.35, X0, y, y + 0.9, -20.0, Z1, TIMBER_LIGHT)
        if y > F1 + 5:
            bx(b, X1, X1 + 0.35, y, y + 0.9, -20.0, Z1, TIMBER_LIGHT)
        else:
            bx(b, X1, X1 + 0.35, y, y + 0.9, -20.0, -12.0, TIMBER_LIGHT)
    for x, sx in ((X0, -1.0), (X1, 1.0)):
        for k in range(8):
            y0 = YARD + 0.05 + k * 3.0
            if sx > 0 and y0 < F1 + 1.0:
                continue
            d = 1.9 if k % 2 else 1.2
            a, c = sorted((x + sx * 0.2, x - sx * d))
            bx(b, a, c, y0, y0 + 1.5, Z1 - 0.01, Z1 + 0.2, STONE)
            a, c = sorted((x, x + sx * 0.2))
            bx(b, a, c, y0, y0 + 1.5, Z1 - d, Z1 - 0.01, STONE)
    # the stone foot, along the yard and the lane
    for x0, x1 in ((X0, -28.6), (-22.0, 40.0), (47.2, X1)):
        bx(b, x0, x1, YARD, G + 0.6, Z0 - 0.5, Z0, STONE)
        snow(b, x0, x1, Z0 - 0.5, Z0 - 0.02, G + 0.6, 0.2)
    bx(b, X0 - 0.5, X0, YARD, G + 0.6, -20.0, Z1, STONE)
    snow(b, X0 - 0.5, X0 - 0.02, -20.0, Z1, G + 0.6, 0.2)


def _veranda(b: ArenaArea) -> None:
    # ---- its deck, over the arcade
    bx(b, X0, X1, F1 - 0.7, F1, Z1, 28.0, TIMBER)
    bx(b, X0, X1, F1 - 1.5, F1 - 0.7, 27.3, 28.0, HONEY)
    for i in range(28):
        x = X0 + 2.0 + i * 4.0
        bx(b, x - 1.98, x + 1.98, F1, F1 + 0.05, Z1 + 0.02, 27.4, TIMBER_LIGHT if i % 2 else "#a86c40", collide=False)
    # shovelled banks of snow along the rail, cut where the doors are
    for x in POSTS:
        bx(b, x - 0.75, x + 0.75, G, G + 1.4, 26.4, 27.9, STONE)
        bx(b, x - 0.45, x + 0.45, G + 1.4, F1 - 1.5, 26.7, 27.6, TIMBER_DARK)
        bx(b, x - 1.5, x + 1.5, F1 - 2.3, F1 - 1.5, 26.8, 27.5, TIMBER_DARK)
        bx(b, x - 0.4, x + 0.4, F1, F2 - 0.7, 25.1, 25.9, TIMBER_DARK)
        bx(b, x - 1.3, x + 1.3, F2 - 1.5, F2 - 0.7, 25.2, 25.8, TIMBER_DARK)
    rails(b, "x", 27.65, X0, X1, F1, white=True)
    rail(b, "z", X1 - 0.25, Z1, 27.4, F1, white=True, panel=3.7)
    # ---- the long balcony over it, the hotel's name along its edge
    bx(b, X0, X1, F2 - 0.7, F2, Z1, 26.0, TIMBER)
    bx(b, X0, X1, F2 - 1.6, F2 - 0.7, 26.0, 26.3, HONEY, collide=False)
    for i in range(28):
        x = X0 + 2.0 + i * 4.0
        bx(b, x - 1.98, x + 1.98, F2, F2 + 0.05, Z1 + 0.02, 25.4, "#7a4a2c" if i % 2 else TIMBER, collide=False)
    rails(b, "x", 25.7, X0, X1, F2, white=True)
    for x in (X0 + 0.25, X1 - 0.25):
        rail(b, "z", x, Z1, 25.4, F2, white=True, panel=2.8)
    bx(b, -21.0, 21.0, F2 - 3.6, F2 - 0.2, 26.3, 26.7, PINE_DARK, collide=False)
    bx(b, -21.4, 21.4, F2 - 0.2, F2 + 0.2, 26.25, 26.9, GOLD, collide=False)
    letters(b, 0.0, F2 - 1.9, 26.7, "HOTEL EDELWEISS", 2.5, PINE_DARK, "#ffe9b0", "z+", depth=0.12, pitch=2.62)
    for x in (-19.4, 19.4):
        b.add("star", [x, F2 - 1.9, 26.85], [2.0, 2.0, 0.24], GOLD, collide=False, material="neon")
    # ---- the two arches across the veranda, a lantern in each
    for x in ARCHES:
        for z0, z1 in ((Z1, 20.7), (26.9, 28.0)):
            bx(b, x - 0.5, x + 0.5, F1, F2 - 1.6, z0, z1, TIMBER)
        bx(b, x - 0.5, x + 0.5, F1 + 9.0, F2 - 1.6, 20.7, 26.9, TIMBER)
        for z0, z1, y in ((20.7, 22.2, F1 + 8.2), (25.4, 26.9, F1 + 8.2)):
            bx(b, x - 0.36, x + 0.36, y, F1 + 9.0, z0, z1, TIMBER_LIGHT)
        for sx in (-1.0, 1.0):
            b.add("heart", [x + sx * 0.6, F1 + 10.1, 23.8], [1.1, 1.1, 0.16], CRANBERRY, collide=False,
                  r=[0.0, sx * math.pi / 2.0, 0.0])
        b.box([x, F1 + 8.3, 23.8], [0.8, 1.2, 0.8], LAMP, material="neon", collide=False)
        b.box([x, F1 + 8.95, 23.8], [1.0, 0.12, 1.0], IRON, collide=False)
    # ---- the stair off its west end, down to the lane
    steps = treads(b, "x", X0, -71.4, 21.2, 27.4, F1, YARD, TIMBER, fill=YARD, rise=1.35, cap=SNOW)
    for z in (21.0, 27.6):
        step_rail(b, "x", z, steps, TIMBER_LIGHT, base=1.0)
    bx(b, X0 - 0.6, X0 + 0.02, YARD, F1 - 0.05, 20.9, 27.7, STONE)


def _arcade(b: ArenaArea) -> None:
    """Under the veranda: the flags, lanterns, benches, skis against the
    wall, the bell-pull, tonight's bill."""
    for i in range(14):
        for j in range(2):
            x, z = -52.0 + i * 8.0, 22.0 + j * 4.0
            bx(b, x - 3.95, x + 3.95, G, G + 0.05, z - 1.95, z + 1.95, STONE if (i + j) % 2 else STONE_PALE, collide=False)
    for x in (-50.2, -32.4, -23.2, -8.6, 8.6, 18.6, 38.8, 48.4):
        b.box([x, G + 9.8, 24.0], [0.9, 1.4, 0.9], LAMP, material="neon", collide=False)
        b.box([x, G + 10.65, 24.0], [1.2, 0.3, 1.2], IRON, collide=False)
        b.box([x, G + 11.05, 24.0], [0.16, 0.5, 0.16], IRON, collide=False)
        b.cyl([x, G + 0.09, 24.0], [9.0, 0.04, 6.6], AMBER, material="neon", alpha=0.16, collide=False)
    for x in (-37.6, 38.9):
        stamp(b, fx.bench(5.0, TIMBER_LIGHT, IRON), x, 21.2, G, 0)
    # a rack of skis by the ballroom, a toboggan by the dining room
    for i in range(6):
        x = -18.4 + i * 1.1
        b.box([x, G + 3.6, 20.35], [0.42, 7.2, 0.3], (CRANBERRY, HONEY, PINE, "#3a6ac8", HONEY, CRANBERRY)[i])
    b.box([19.0, G + 2.4, 20.5], [3.2, 4.8, 0.6], HONEY)
    for dx in (-1.2, 1.2):
        b.box([19.0 + dx, G + 2.6, 20.95], [0.3, 5.2, 0.3], IRON)
    picture(b, "z-", Z1, 7.9, G + 5.2, 3.6, 5.2, "edel_poster_ball", TIMBER_DARK)
    picture(b, "z-", Z1, -7.9, G + 5.2, 3.6, 5.2, "edel_poster_closed", TIMBER_DARK)
    # the great door's own: a canopy of carved boards, two firs in tubs
    bx(b, -6.2, 6.2, G + 10.3, G + 11.0, Z1, Z1 + 1.6, CRANBERRY)
    for x in (-6.6, 6.6):
        stamp(b, [B(0.0, 0.0, 0.0, 2.2, 2.2, 2.2, PINE), B(0.0, 2.2, 0.0, 2.5, 0.3, 2.5, GOLD)], x, 21.4, G)
        b.cone([x, G + 5.0, 21.4], [2.6, 5.4, 2.2], FIRS[1], collide=False)
        b.cone([x, G + 5.9, 21.4], [1.9, 4.0, 1.6], SNOW, collide=False)


def _terrace(b: ArenaArea) -> None:
    """The grand terrace: a balustrade over the garden, tables with rugs on
    the chairs, braziers, an ice swan, champagne in the snow."""
    y = YARD
    gaps = [(-20.4, -11.6), (11.6, 20.4)]
    x0, x1 = LANE_W[1], LANE_E[0]
    cursor = x0
    for g0, g1 in gaps + [(x1, x1)]:
        # stone balusters
        bx(b, cursor, g0, y, y + 0.7, 35.0, 36.0, STONE)
        n = int((g0 - cursor) // 3.2)
        for i in range(n):
            x = cursor + (g0 - cursor) * (i + 0.5) / n
            b.box([x, y + 1.6, 35.5], [0.8, 1.8, 0.6], STONE_PALE)
        bx(b, cursor, g0, y + 2.5, y + 3.0, 34.9, 36.1, STONE)
        snow(b, cursor + 0.1, g0 - 0.1, 35.0, 36.0, y + 3.0, 0.4)
        bx(b, cursor, g0, y + 0.7, y + 2.5, 35.42, 35.58, STONE, alpha=0.0)
        cursor = g1
    for x in (x0 + 0.9, -54.0, -37.6, -20.4, -11.6, 0.0, 11.6, 20.4, 37.6, 54.0, 70.0, x1 - 0.9):
        bx(b, x - 1.0, x + 1.0, y, y + 4.0, 34.5, 36.4, STONE_PALE)
        b.box([x, y + 4.9, 35.45], [0.5, 1.8, 0.5], IRON)
        b.sphere([x, y + 6.4, 35.45], [1.7, 1.7, 1.7], LAMP, material="neon")
        b.box([x, y + 7.35, 35.45], [1.0, 0.3, 1.0], SNOW, collide=False)
        b.cyl([x, y + 0.06, 32.4], [11.0, 0.04, 7.0], AMBER, material="neon", alpha=0.14, collide=False)
    # paving borders
    for z0, z1, c in ((28.02, 28.9, CRANBERRY_DARK), (33.6, 34.4, CRANBERRY_DARK)):
        bx(b, x0, x1, y, y + 0.06, z0, z1, c, collide=False)
    # tables, two chairs to each, a rug over one, a bottle in a bucket of snow
    for k, (x, z) in enumerate(((-62.0, 31.2), (-46.0, 31.4), (-29.0, 31.2), (29.0, 31.4), (46.0, 31.2), (62.0, 31.4),
                                (77.0, 31.2))):
        stamp(b, [C(0.0, 0.0, 0.0, 0.5, TABLE_TOP, 0.5, IRON), C(0.0, TABLE_TOP, 0.0, 3.2, 0.2, 3.2, CREAM_PAINT),
                  C(0.3, TABLE_TOP + 0.2, 0.4, 0.8, 0.9, 0.8, "#c8d4e4", m="metal"),
                  C(0.3, TABLE_TOP + 0.9, 0.4, 0.34, 1.2, 0.34, PINE),
                  C(-0.7, TABLE_TOP + 0.2, -0.4, 0.3, 0.7, 0.3, "#ffe9a8", m="glass", a=0.8, ghost=True)], x, z, y)
        for sx in (-1.0, 1.0):
            _garden_chair(b, x + sx * 2.9, z, y, 1 if sx < 0 else 3, CRANBERRY if (k + (sx > 0)) % 2 else PINE)
    # braziers
    for x in (-54.0, -21.0, 21.0, 54.0):
        stamp(b, [C(0.0, 0.0, 0.0, 0.5, 2.0, 0.5, IRON), C(0.0, 2.0, 0.0, 2.4, 1.0, 2.4, IRON),
                  C(0.0, 2.9, 0.0, 2.0, 0.24, 2.0, "#ff8a3a", m="neon")], x, 30.6, y)
        b.cyl([x, y + 0.075, 30.6], [8.0, 0.04, 6.0], "#ff9a4a", material="neon", alpha=0.2, collide=False)
    # an ice swan on a plinth either side of the door's walk
    for x, sx in ((-9.4, 1.0), (9.4, -1.0)):
        bx(b, x - 1.7, x + 1.7, y, y + 2.4, 29.9, 32.3, STONE)
        snow(b, x - 1.8, x + 1.8, 29.8, 32.4, y + 2.4, 0.2)
        b.box([x, y + 3.5, 31.1], [2.6, 1.6, 1.5], ICE, material="glass", alpha=0.8)
        b.box([x + sx * 1.1, y + 4.9, 31.1], [0.5, 2.2, 0.5], ICE, material="glass", alpha=0.8)
        b.box([x + sx * 1.5, y + 6.0, 31.1], [1.3, 0.6, 0.6], ICE, material="glass", alpha=0.85)
        for dz in (-0.85, 0.85):
            b.box([x - sx * 0.3, y + 4.2, 31.1 + dz], [2.4, 1.7, 0.3], "#d8f2ff", material="glass", alpha=0.8,
                  collide=False)


def _garden_chair(b: ArenaArea, x: float, z: float, y: float, quarter: int, rug_c: str) -> None:
    stamp(b, [B(-0.75, 0.0, 0.7, 0.24, 1.8, 0.24, IRON), B(0.75, 0.0, 0.7, 0.24, 1.8, 0.24, IRON),
              B(-0.75, 0.0, -0.7, 0.24, 3.9, 0.24, IRON), B(0.75, 0.0, -0.7, 0.24, 3.9, 0.24, IRON),
              B(0.0, 1.8, 0.0, 1.8, 0.24, 1.8, CREAM_PAINT), B(0.0, 2.6, -0.7, 1.4, 1.1, 0.16, CREAM_PAINT),
              B(0.0, 2.04, 0.1, 1.86, 0.2, 1.3, rug_c), B(0.0, 1.3, 0.92, 1.86, 0.74, 0.12, rug_c)], x, z, y, quarter)


def _gardens(b: ArenaArea) -> None:
    """The garden under snow: the two terraces either side of the fountain
    court and their stairs; roses in sacking; clipped yews."""
    for sx in (-1.0, 1.0):
        def r(a: float, c: float) -> Tuple[float, float]:
            return (a, c) if sx > 0 else (-c, -a)
        lo, hi = r(12.0, 20.0)
        for z0, z1, y0, y1 in ((36.0, 41.6, YARD, L2), (46.0, 51.6, L2, L1), (58.0, 63.6, L1, L0)):
            a, c = (lo, hi) if z0 != 46.0 else r(40.0, 48.0)
            st = treads(b, "z", z0, z1, a, c, y0, y1, STONE_PALE, fill=y1, rise=1.2, cap=SNOW)
            for x in (a - 0.35, c + 0.35):
                for q0, q1, top in st:
                    bx(b, x - 0.35, x + 0.35, y1, top + 2.6, q0, q1, STONE)
                    snow(b, x - 0.35, x + 0.35, q0, q1, top + 2.6, 0.25)
        # walls along the edges, low, snow on them; open where the stairs are
        a, c = r(9.0, 60.0)
        s0, s1 = r(39.3, 48.7)
        rest = [(a, s0), (s1, c)]
        for q0, q1 in rest:
            bx(b, q0, q1, L2, L2 + 2.0, 45.0, 46.0, STONE)
            snow(b, q0, q1, 44.9, 46.1, L2 + 2.0, 0.4)
        s0, s1 = r(11.3, 20.7)
        for q0, q1 in [(a, s0), (s1, c)]:
            if q1 - q0 > 0.2:
                bx(b, q0, q1, L1, L1 + 2.0, 57.0, 58.0, STONE)
                snow(b, q0, q1, 56.9, 58.1, L1 + 2.0, 0.4)
        ix = sx * 9.5
        bx(b, ix - 0.5, ix + 0.5, L2, L2 + 2.6, 36.0, 45.0, STONE)
        snow(b, ix - 0.6, ix + 0.6, 36.0, 45.0, L2 + 2.6, 0.4)
        bx(b, ix - 0.5, ix + 0.5, L1, L1 + 2.6, 46.0, 57.0, STONE)
        snow(b, ix - 0.6, ix + 0.6, 46.0, 57.0, L1 + 2.6, 0.4)
        ox = sx * 59.5
        bx(b, ox - 0.5, ox + 0.5, L2, L2 + 2.0, 36.0, 45.0, STONE)
        snow(b, ox - 0.6, ox + 0.6, 36.0, 45.0, L2 + 2.0, 0.4)
        bx(b, ox - 0.5, ox + 0.5, L1, L1 + 2.0, 46.0, 57.0, STONE)
        snow(b, ox - 0.6, ox + 0.6, 46.0, 57.0, L1 + 2.0, 0.4)
        # upper terrace: roses put to bed in sacking, tied with red ribbon
        for i in range(5):
            x = sx * (25.0 + i * 6.6)
            if 38.6 < abs(x) < 49.4:
                x = sx * (52.0 + (i % 2) * 3.4)
            z = 38.6 + (i % 2) * 2.2
            b.cone([x, L2 + 2.7, z], [2.6, 5.4, 2.6], "#c8a070")
            b.box([x, L2 + 2.5, z], [1.7, 0.36, 1.7], CRANBERRY, collide=False)
            b.cone([x, L2 + 4.6, z], [1.7, 2.6, 1.7], SNOW, collide=False)
        # lower: clipped yews, balls on blocks, a white hat on each
        for x, z in ((25.4, 49.6), (31.0, 54.2), (36.0, 49.6), (54.0, 54.0)):
            x *= sx
            bx(b, x - 1.7, x + 1.7, L1, L1 + 3.4, z - 1.7, z + 1.7, FIRS[0])
            snow(b, x - 1.8, x + 1.8, z - 1.8, z + 1.8, L1 + 3.4, 0.4)
            b.sphere([x, L1 + 5.4, z], [3.4, 3.4, 3.4], FIRS[1])
            b.sphere([x, L1 + 6.2, z], [2.9, 2.2, 2.9], SNOW, collide=False)
        for x, z, yy in ((sx * 24.0, 43.2, L2), (sx * 55.0, 43.4, L2), (sx * 32.0, 49.0, L1), (sx * 56.0, 51.0, L1)):
            lamp_post(b, x, yy, z, 8.0, 7.0)


def _court(b: ArenaArea) -> None:
    """The fountain court, sunk between the terraces: the cellar gate at the
    back of it, the fountain frozen solid as it played."""
    for i in range(3):
        for j in range(4):
            x, z = -6.0 + i * 6.0, 39.0 + j * 5.5
            bx(b, x - 2.9, x + 2.9, 0.0, 0.06, z - 2.65, z + 2.65, STONE_PALE if (i + j) % 2 else "#cbbfd2", collide=False)
    # the gate: rusticated stone, the hotel's flower over it, two lanterns
    for sx in (-1.0, 1.0):
        for k in range(5):
            w = 2.4 if k % 2 else 1.8
            a, c = sorted((sx * 5.0, sx * (5.0 + w)))
            bx(b, a, c, k * 2.1, k * 2.1 + 2.0, 36.0, 36.5, STONE_PALE)
        b.box([sx * 8.0, 7.2, 36.35], [0.9, 1.5, 0.7], LAMP, material="neon", collide=False)
        b.box([sx * 8.0, 8.1, 36.35], [1.2, 0.3, 0.7], IRON, collide=False)
        b.cyl([sx * 7.2, 0.1, 38.0], [6.0, 0.05, 6.0], AMBER, material="neon", alpha=0.16, collide=False)
    bx(b, -7.4, 7.4, 10.5, 12.4, 36.0, 36.7, STONE_PALE)
    b.box([0.0, 11.4, 36.76], [9.0, 1.5, 0.1], PINE_DARK, collide=False,
          decal=sign_decal("KELLER - CELLARS", PINE_DARK, "#ffe9b0", 6.0))
    # the fountain, stopped by the frost
    b.cyl([0.0, 0.9, 49.0], [8.6, 1.8, 8.6], STONE)
    b.cyl([0.0, 1.86, 49.0], [7.4, 0.14, 7.4], ICE, material="glass", alpha=0.9, collide=False)
    b.cyl([0.0, 3.2, 49.0], [1.6, 3.0, 1.6], STONE_PALE)
    b.cyl([0.0, 4.9, 49.0], [4.6, 0.6, 4.6], STONE)
    b.cyl([0.0, 6.4, 49.0], [0.8, 2.6, 0.8], ICE, material="glass", alpha=0.85)
    for k in range(10):
        a = k * math.pi / 5.0
        b.cone([math.sin(a) * 2.0, 3.4, 49.0 + math.cos(a) * 2.0], [0.6, 2.8, 0.6], ICE, r=[math.pi, 0.0, 0.0],
               material="glass", alpha=0.85, collide=False)
        b.cone([math.sin(a) * 0.9, 7.2, 49.0 + math.cos(a) * 0.9], [0.5, 2.6, 0.5], "#d8f2ff", material="glass", alpha=0.85,
               collide=False)
    b.cyl([0.0, 5.3, 49.0], [4.2, 0.2, 4.2], SNOW, collide=False)


# ============================================================ the back and sides
def _yard(b: ArenaArea) -> None:
    """The service yard behind the hotel: the skylight of the baths steaming
    in the snow, the woodpile, the coal, the kennel, washing frozen on the
    line, a sledge half unloaded."""
    y = YARD
    # the skylight: a stone kerb, iron and glass in two slopes
    x0, x1, z0, z1 = SKYLIGHT
    for a, c, d, e in ((x0 - 1.0, x1 + 1.0, z0 - 1.0, z0), (x0 - 1.0, x1 + 1.0, z1, z1 + 1.0), (x0 - 1.0, x0, z0, z1),
                       (x1, x1 + 1.0, z0, z1)):
        bx(b, a, c, y, y + 2.2, d, e, STONE)
    bx(b, x0, x1, y + 1.4, y + 1.7, z0, z1, TURQUOISE, material="glass", alpha=0.42)
    bx(b, x0, x1, y + 1.7, y + 6.0, z0, z1, "#ffffff", alpha=0.0)
    for x in (-4.0, 0.0, 4.0):
        bx(b, x - 0.15, x + 0.15, y + 1.7, y + 2.1, z0, z1, IRON, collide=False)
    # the woodpile under its lean-to
    bx(b, -56.0, -50.4, y, y + 5.0, -49.6, -46.6, HONEY)
    for i in range(9):
        for j in range(4):
            b.cyl([-55.4 + i * 0.62, y + 0.7 + j * 1.2, -46.55], [0.56, 0.2, 0.56], "#e8b878" if (i + j) % 3 else TIMBER_LIGHT,
                  r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    bx(b, -57.0, -49.4, y + 7.6, y + 8.1, -50.0, -44.6, TIMBER_DARK)
    snow(b, -57.2, -49.2, -50.0, -44.4, y + 8.1, 0.4)
    for x in (-56.6, -49.8):
        bx(b, x - 0.3, x + 0.3, y, y + 7.6, -45.4, -44.8, TIMBER)
    # barrels, crates of oranges and champagne on a sledge
    for x, z in ((33.0, -36.0), (35.6, -36.4), (34.2, -38.2)):
        stamp(b, [C(0.0, 0.0, 0.0, 2.2, 3.0, 2.2, TIMBER_LIGHT), C(0.0, 0.5, 0.0, 2.34, 0.3, 2.34, IRON),
                  C(0.0, 2.1, 0.0, 2.34, 0.3, 2.34, IRON)], x, z, y)
    bx(b, 50.0, 55.0, y + 0.6, y + 1.0, -47.0, -40.0, TIMBER_LIGHT)
    for x in (50.6, 54.4):
        bx(b, x - 0.2, x + 0.2, y, y + 0.6, -48.0, -39.6, CRANBERRY)
    for x, z, h, c in ((51.4, -45.4, 2.2, HONEY), (53.6, -45.2, 2.0, "#e8a040"), (52.4, -42.0, 2.4, HONEY)):
        bx(b, x - 1.0, x + 1.0, y + 1.0, y + 1.0 + h, z - 1.2, z + 1.2, c)
        snow(b, x - 1.0, x + 1.0, z - 1.2, z + 1.2, y + 1.0 + h, 0.25)
    # the washing, frozen stiff on its line
    for x in (-24.0, -11.0):
        bx(b, x - 0.25, x + 0.25, y, y + 7.6, -44.0, -43.5, TIMBER)
        bx(b, x - 1.3, x + 1.3, y + 7.1, y + 7.5, -43.95, -43.55, TIMBER)
    bx(b, -24.0, -11.0, y + 6.9, y + 7.02, -43.8, -43.7, CREAM_PAINT, collide=False)
    for x, w, h, c in ((-21.6, 2.6, 4.4, "#eef0fa"), (-18.6, 1.7, 3.6, CRANBERRY), (-16.2, 2.0, 4.0, "#eef0fa"),
                       (-13.6, 1.8, 3.0, "#d8e4f8")):
        bx(b, x - w / 2, x + w / 2, y + 6.9 - h, y + 6.9, -43.9, -43.6, c)
    # the coal chute's hatch, a snow shovel stuck in the bank
    bx(b, 24.0, 29.0, y, y + 1.2, Z0 - 3.4, Z0 - 0.5, IRON)
    bx(b, 14.6, 15.0, y, y + 6.0, -36.2, -35.8, TIMBER_LIGHT)
    bx(b, 13.8, 15.8, y, y + 1.8, -36.4, -36.1, "#8a9ab8")
    # drifts against the bank
    for x, w, h in ((-46.0, 9.0, 2.6), (-30.0, 7.0, 1.7), (12.0, 8.0, 2.2), (30.0, 9.0, 1.8)):
        bx(b, x - w / 2, x + w / 2, y, y + h, -50.0, -47.6, SNOW)
        bx(b, x - w / 2 + 1.4, x + w / 2 - 1.2, y + h, y + h + 1.2, -50.0, -48.8, SNOW_COOL)
    # St Bernard's kennel, for when they are not by the fire
    bx(b, -37.0, -32.0, y, y + 3.8, -49.4, -45.0, TIMBER)
    b.box([-34.5, y + 1.6, -44.94], [2.4, 3.2, 0.12], "#2a1a18", collide=False)
    b.box([-34.5, y + 3.3, -44.93], [3.4, 0.8, 0.12], CREAM_PAINT, collide=False, decal=sign_decal("BARRY", CREAM_PAINT, TIMBER_DARK, 4.0))
    gable_roof(b, (-37.0, -32.0, -49.4, -45.0), y + 3.8, 2.2, "z", CRANBERRY_DARK, 0.7, 0.6)
    for x in (-62.0, -26.0, 8.0, 38.0, 58.0):
        lamp_post(b, x, y, -36.6 if x not in (-62.0, 58.0) else -40.0, 8.5, 8.0)


# ======================================================= the winter garden
def _palm(b: ArenaArea, x: float, y: float, z: float, h: float, seed: int = 0) -> None:
    """A palm in blocks: a ringed trunk, fronds that bend twice."""
    n = max(3, int(h // 2.6))
    for k in range(n):
        yy = y + h * (k + 0.5) / n
        w = 1.25 - 0.45 * k / n
        b.box([x, yy, z], [w, h / n - 0.02, w], "#a87a50" if k % 2 else "#8e6440")
    for k in range(8):
        a = k * math.pi / 4.0 + seed * 0.7
        dx, dz = math.sin(a), math.cos(a)
        c = "#3aa04a" if k % 2 else "#2c8a46"
        b.box([x + dx * 1.6, y + h + 0.5, z + dz * 1.6], [0.9, 0.16, 3.2], c, r=[-0.3, a, 0.0], collide=False)
        b.box([x + dx * 4.0, y + h + 0.35, z + dz * 4.0], [0.8, 0.14, 2.6], c, r=[0.5, a, 0.0], collide=False)
    b.box([x, y + h + 0.2, z], [1.3, 0.9, 1.3], "#2c8a46")


def _winter_garden(b: ArenaArea, rng: random.Random) -> None:
    """Palms against the snow: a glasshouse on the end of the hotel, a warm
    stream under a little bridge, orchids, wicker, a parrot."""
    x0, x1, z0, z1 = GARDEN
    y, eave, mid, top = G, 27.0, 33.0, 38.0
    white = "#f4fbf6"
    # its floor, tiled, round the stream
    stream = (61.0, 63.8, -7.0, 15.0)
    for a, c, d, e in carve((x0, x1 - 1.0, z0 + 1.0, z1 - 1.0), [stream]):
        bx(b, a, c, YARD, y, d, e, "#e8dcc8")
    bx(b, stream[0], stream[1], YARD, YARD + 0.3, stream[2], stream[3], "#2a7a8a")
    bx(b, stream[0], stream[1], YARD + 0.3, YARD + 0.62, stream[2], stream[3], TURQUOISE, material="glass", alpha=0.6,
       collide=False)
    # the walls: a stone foot, iron ribs, glass
    doors = {"z+": (67.0, 73.0), "z-": (66.0, 72.0), "x+": (1.0, 7.0)}

    def side(axis: str, at: float, lo: float, hi: float, door: Tuple[float, float], out: float) -> None:
        def put(u0: float, u1: float, ya: float, yb: float, t: float, c: str, **kw: Any) -> None:
            if u1 - u0 < 0.02:
                return
            if axis == "x":
                bx(b, u0, u1, ya, yb, at - t, at + t, c, **kw)
            else:
                bx(b, at - t, at + t, ya, yb, u0, u1, c, **kw)
        for a, c in ((lo, door[0]), (door[1], hi)):
            put(a, c, YARD, y + 1.8, 0.5, STONE_PALE)
            put(a, c, y + 1.8, eave - 0.6, 0.12, "#c8f0f0", material="glass", alpha=0.2)
            n = max(1, int(round((c - a) / 4.4)))
            for i in range(n + 1):
                u = a + (c - a) * i / n
                put(max(a, u - 0.25) + 0.02, min(c, u + 0.25) - 0.02, y + 1.8, eave - 0.6, 0.3, white)
            put(a, c, y + 7.0, y + 7.3, 0.24, white)
        put(door[0], door[1], YARD, y, 0.5, "#e8dcc8")
        put(door[0], door[1], y + 9.0, eave - 0.6, 0.12, "#c8f0f0", material="glass", alpha=0.2)
        put(door[0] - 0.4, door[1] + 0.4, y + 8.6, y + 9.0, 0.34, white)
        put(lo, hi, eave - 0.6, eave, 0.5, white)
    side("x", z1 - 0.5, x0, x1, doors["z+"], 1.0)
    side("x", z0 + 0.5, x0, x1, doors["z-"], -1.0)
    side("z", x1 - 0.5, z0 + 1.0, z1 - 1.0, doors["x+"], 1.0)
    # the roof: three tiers of glass, each on its ribs, white finials
    inner = (x0, x1, z0, z1)
    for k, (d, ya, yb) in enumerate(((0.0, eave, eave + 0.4), (5.0, mid, mid + 0.4), (9.6, top, top + 0.4))):
        a0, a1, c0, c1 = inner[0] + (d if k else 0.0), inner[1] - d, inner[2] + d, inner[3] - d
        nxt = (inner[0] + (5.0 if k == 0 else 9.6), inner[1] - (5.0 if k == 0 else 9.6), inner[2] + (5.0 if k == 0 else 9.6),
               inner[3] - (5.0 if k == 0 else 9.6))
        holes = [nxt] if k < 2 else []
        for p0, p1, q0, q1 in carve((a0, a1, c0, c1), holes) if holes else [(a0, a1, c0, c1)]:
            bx(b, p0, p1, ya, ya + 0.2, q0, q1, "#d8f4f6", material="glass", alpha=0.26)
        if k:
            h0 = (eave, mid)[k - 1] + 0.2
            for axis, at, lo, hi in (("x", c0, a0, a1), ("x", c1, a0, a1), ("z", a0, c0, c1), ("z", a1, c0, c1)):
                if axis == "x":
                    bx(b, lo, hi, h0, ya, at - 0.1, at + 0.1, "#d8f4f6", material="glass", alpha=0.22)
                    bx(b, lo, hi, ya - 0.1, ya + 0.35, at - 0.3, at + 0.3, white)
                    bx(b, lo, hi, h0 - 0.1, h0 + 0.3, at - 0.25, at + 0.25, white, collide=False)
                    for i in range(6):
                        u = lo + (hi - lo) * i / 5.0
                        bx(b, u - 0.18, u + 0.18, h0, ya, at - 0.2, at + 0.2, white, collide=False)
                else:
                    bx(b, at - 0.29, at + 0.29, ya - 0.09, ya + 0.34, lo, hi, white)
                    bx(b, at - 0.24, at + 0.24, h0 - 0.09, h0 + 0.29, lo, hi, white, collide=False)
                    for i in range(1, 5):
                        u = lo + (hi - lo) * i / 5.0
                        bx(b, at - 0.19, at + 0.19, h0, ya, u - 0.18, u + 0.18, white, collide=False)
    for x in (a0 + 0.3, a1 - 0.3):
        for z in (c0 + 0.3, c1 - 0.3):
            b.cone([x, top + 2.0, z], [1.0, 3.4, 1.0], white, collide=False)
    # snow in the corners of the panes
    for p0, p1, q0, q1 in ((61.2, 66.0, -11.6, -7.4), (76.0, 83.6, 15.4, 19.6), (57.0, 60.4, 15.6, 19.6),
                           (79.4, 83.6, -11.6, -4.0)):
        snow(b, p0, p1, q0, q1, eave + 0.2, 0.4)
    # beds of green round the walls; the path between them stays clear
    beds = [(68.8, 71.2, 11.2, 13.6), (56.0, 60.4, -10.6, -2.0), (56.0, 60.4, 11.6, 18.8), (64.6, 66.6, 11.0, 18.8), (75.0, 82.8, 13.0, 18.8),
            (74.0, 82.8, -10.8, -4.0), (76.4, 82.8, 9.0, 13.0)]
    for i, (p0, p1, q0, q1) in enumerate(beds):
        bx(b, p0, p1, y, y + 1.3, q0, q1, STONE_PALE)
        bx(b, p0 + 0.3, p1 - 0.3, y + 1.3, y + 1.5, q0 + 0.3, q1 - 0.3, "#5a3a2a", collide=False)
        for k in range(max(2, int((p1 - p0) * (q1 - q0) / 6.0))):
            u, v = rng.uniform(p0 + 0.9, p1 - 0.9), rng.uniform(q0 + 0.9, q1 - 0.9)
            c = rng.choice(("#3aa04a", "#2c8a46", "#58b84e"))
            hh = rng.uniform(1.0, 2.6)
            b.box([u, y + 1.4 + hh / 2.0, v], [1.3, hh, 1.3], c)
            if k % 2:
                b.box([u, y + 1.6 + hh, v], [0.9, 0.5, 0.9], rng.choice(("#ff6aa8", "#ffd23a", "#ff8a3a", "#f4f0ff", "#c86aff")))
    for x, z, h, s in ((58.4, -7.0, 7.6, 0), (58.6, 15.2, 6.4, 1), (78.6, 15.8, 7.4, 2), (78.2, -7.4, 8.0, 3), (80.4, 11.0, 5.4, 4), (70.0, 12.4, 15.0, 5)):
        _palm(b, x, y + 1.3, z, h, s)
    # the bridge over the stream
    for z0_, z1_, h in ((3.0, 9.0, 0.0),):
        bx(b, stream[0] - 0.2, stream[1] + 0.2, y - 0.3, y + 0.1, z0_ - 1.0, z1_, CRANBERRY)
        for z in (z0_ - 1.2, z1_ + 0.2):
            bx(b, stream[0] - 0.4, stream[1] + 0.4, y + 0.1, y + 2.4, z - 0.15, z + 0.15, CRANBERRY)
    # wicker round a table, a cage on a stand with somebody green in it
    for x, z, q in ((70.0, 8.6, 2), (66.6, 5.4, 1), (73.2, 5.2, 3)):
        stamp(b, [B(0.0, 0.0, 0.1, 2.6, 1.5, 2.2, "#e0b878"), B(0.0, 1.5, 0.2, 2.2, 0.4, 1.8, PINE),
                  B(0.0, 1.5, -1.0, 2.6, 2.4, 0.4, "#e0b878"), B(-1.2, 1.5, 0.1, 0.3, 1.0, 2.0, "#d0a868"),
                  B(1.2, 1.5, 0.1, 0.3, 1.0, 2.0, "#d0a868")], x, z, y, q)
    stamp(b, [C(0.0, 0.0, 0.0, 1.6, 2.4, 1.6, "#e0b878"), C(0.0, 2.4, 0.0, 3.0, 0.24, 3.0, "#f0d098"),
              S(-0.4, 2.64, 0.2, 0.9, 0.8, 0.9, CREAM_PAINT), C(0.7, 2.64, -0.4, 0.5, 0.5, 0.5, CREAM_PAINT)], 70.0, 4.8, y)
    # lanterns hung from the ribs
    for x, z in ((66.0, -4.0), (74.0, -1.0), (66.0, 13.0), (72.0, 15.6)):
        b.box([x, 26.0, z], [0.14, 2.0, 0.14], IRON, collide=False)
        b.box([x, 24.4, z], [1.1, 1.3, 1.1], "#ffcf7a", material="neon", collide=False)
    bx(b, 65.8, 66.2, 26.9, 27.0, z0, z1, white, collide=False)
    bx(b, 73.8, 74.2, 26.9, 27.0, z0, z1, white, collide=False)
    bx(b, 71.8, 72.2, 26.88, 27.0, z0, z1, white, collide=False)
    # steps down to the terrace, the lane, the tower court
    for p0, p1, q0, q1 in ((66.4, 73.6, 20.0, 21.4), (84.6, 85.6, 0.4, 7.6), (65.4, 72.6, -13.4, -12.0)):
        bx(b, p0, p1, YARD, YARD + 0.45, q0, q1, STONE)


# ================================================================ the lodge
def _lodge(b: ArenaArea) -> None:
    """The ski lodge up on its plateau: logs, a bar for the hot wine, drying
    boots, skis from floor to rafters; and the deck before it, the covered
    bridge to the library, the steps down to the lane."""
    x0, x1, z0, z1 = LODGE
    y, top = F1, F1 + 12.0
    t = 1.2
    doors = {"z+": [(-86.0, -80.0, y, y + DOOR)], "x+": [(-80.6, -75.0, y, y + DOOR)]}
    wins = {"z+": [(-97.0, -91.0, y + 2.4, y + 8.0), (-75.0, -69.0, y + 2.4, y + 8.0)],
            "x-": [(-80.0, -74.0, y + 2.4, y + 8.0)], "z-": [], "x+": []}
    for sd, axis, at, lo, hi in (("x-", "z", x0 + t / 2, z0, z1), ("x+", "z", x1 - t / 2, z0, z1),
                                 ("z-", "x", z0 + t / 2, x0 + t, x1 - t), ("z+", "x", z1 - t / 2, x0 + t, x1 - t)):
        openings(b, axis, at, t, lo, hi, y, top, TIMBER, doors.get(sd, []) + wins[sd])
        for a, c, s0, s1 in wins[sd]:
            if axis == "x":
                bx(b, a, c, s0, s1, at - 0.15, at + 0.15, AMBER, material="neon", alpha=0.3)
                bx(b, (a + c) / 2 - 0.15, (a + c) / 2 + 0.15, s0, s1, at - 0.4, at + 0.4, CREAM_PAINT)
            else:
                bx(b, at - 0.15, at + 0.15, s0, s1, a, c, AMBER, material="neon", alpha=0.3)
                bx(b, at - 0.4, at + 0.4, s0, s1, (a + c) / 2 - 0.15, (a + c) / 2 + 0.15, CREAM_PAINT)
    # the logs, their ends crossing at the corners
    for k in range(6):
        yy = y + 1.0 + k * 2.0
        for z, s in ((z1, 1.0), (z0, -1.0)):
            for a, c in ([(x0 - 1.0, -86.6), (-79.4, x1 + 1.0)] if s > 0 and yy < y + 9.0 else [(x0 - 1.0, x1 + 1.0)]):
                segs = [(a, c)]
                if s > 0 and y + 2.0 < yy < y + 8.6:
                    segs = [(x0 - 1.0, -97.6), (-90.4, -86.6), (-79.4, -75.6), (-68.4, x1 + 1.0)]
                    if a != x0 - 1.0:
                        segs = []
                for p0, p1 in segs:
                    zz = sorted((z, z + s * 0.35))
                    bx(b, p0, p1, yy - 0.7, yy + 0.7, zz[0], zz[1], TIMBER_LIGHT if k % 2 else HONEY)
    gable_roof(b, (x0, x1, z0, z1), top, 13.0, "x", TIMBER_DARK, 2.6, 1.6)
    # its floor, its ceiling with the beams, its great chimney
    bx(b, x0 + t, x1 - t, y, y + 0.05, z0 + t, z1 - t, HONEY, collide=False)
    floor(b, (x0 + t, x1 - t, z0 + t, z1 - t), y + 0.02, HONEY, "planks", 12.0)
    bx(b, x0 + t, x1 - t, top - 0.5, top - 0.02, z0 + t, z1 - t, TIMBER_LIGHT)
    beams(b, (x0 + t, x1 - t, z0 + t, z1 - t), top - 0.5, "z", 6.0)
    bx(b, -76.0, -70.0, y, top + 17.0, z0 - 2.4, z0, STONE)
    snow(b, -76.2, -69.8, z0 - 2.6, z0 + 0.2, top + 17.0, 0.6)
    bx(b, -77.0, -69.0, y, y + 1.0, z0 + t, z0 + 5.0, STONE)
    for a, c in ((-77.0, -75.0), (-71.0, -69.0)):
        bx(b, a, c, y + 1.0, y + 6.4, z0 + t, z0 + 4.4, STONE)
    bx(b, -77.4, -68.6, y + 6.4, y + 7.4, z0 + t, z0 + 4.8, TIMBER_DARK)
    bx(b, -76.4, -69.6, y + 7.4, top - 0.5, z0 + t, z0 + 3.4, STONE)
    bx(b, -75.0, -71.0, y + 1.0, y + 6.4, z0 + t, z0 + t + 0.4, "#2a1a18", collide=False)
    stamp(b, [C(-0.6, 0.0, 0.0, 0.6, 2.6, 0.6, BARK), B(0.4, 0.2, 0.3, 2.6, 0.6, 0.6, BARK),
              K(0.0, 0.6, 0.0, 1.6, 2.6, 1.2, "#ff9a3a", m="neon", ghost=True),
              K(0.3, 0.6, 0.3, 0.9, 1.7, 0.7, "#ffe07a", m="neon", ghost=True)], -73.0, z0 + 2.9, y + 1.0)
    # the bar: hot wine in a copper, mugs, bottles behind
    bx(b, -98.0, -88.0, y, y + 3.6, -83.4, -81.0, TIMBER_DARK)
    bx(b, -98.3, -87.7, y + 3.6, y + 4.0, -83.7, -80.7, HONEY)
    stamp(b, [C(0.0, 0.0, 0.0, 2.2, 1.6, 2.2, "#d07a4a", m="metal"), C(0.0, 1.6, 0.0, 1.9, 0.1, 1.9, CRANBERRY_DARK)], -95.6, -82.2, y + 4.0)
    for k in range(4):
        stamp(b, [C(0.0, 0.0, 0.0, 0.5, 0.6, 0.5, CREAM_PAINT)], -92.6 + k * 1.1, -81.8, y + 4.0)
    bx(b, -98.2, -87.8, y + 4.6, y + 5.0, z0 + t, z0 + t + 1.2, TIMBER_DARK)
    bx(b, -98.2, -87.8, y + 7.2, y + 7.6, z0 + t, z0 + t + 1.2, TIMBER_DARK)
    for k in range(14):
        c = (CRANBERRY, PINE, "#e8c060", "#7a4ac8", "#3a8ac8")[k % 5]
        b.box([-97.4 + (k % 7) * 1.4, y + (5.7 if k < 7 else 8.3), z0 + t + 0.6], [0.5, 1.4, 0.5], c, collide=False)
    for x in (-96.0, -92.6, -89.4):
        stamp(b, [C(0.0, 0.0, 0.0, 0.4, 2.4, 0.4, IRON), C(0.0, 2.4, 0.0, 1.7, 0.4, 1.7, CRANBERRY)], x, -78.8, y)
    picture(b, "z-", z0 + t, -84.0, y + 6.8, 5.0, 3.0, "edel_wine", TIMBER_DARK)
    # tables on barrels, a stove-bench, boots drying in rows, skis on the wall
    for x, z in ((-94.0, -70.0), (-74.6, -70.4)):
        stamp(b, [C(0.0, 0.0, 0.0, 2.4, 3.0, 2.4, TIMBER_LIGHT), C(0.0, 0.7, 0.0, 2.54, 0.3, 2.54, IRON),
                  C(0.0, 3.0, 0.0, 4.4, 0.3, 4.4, HONEY)], x, z, y)
        for dx, dz in ((-3.0, 0.0), (3.0, 0.0), (0.0, 3.0)):
            stamp(b, [C(0.0, 0.0, 0.0, 1.5, 1.9, 1.5, TIMBER_DARK), C(0.0, 1.9, 0.0, 1.7, 0.26, 1.7, CRANBERRY)], x + dx, z + dz, y)
    for i in range(9):
        c = (CRANBERRY, "#3a8ac8", HONEY, PINE, "#e8b040")[i % 5]
        b.box([x0 + t + 0.25, y + 5.0, -72.0 + i * 0.95], [0.3, 8.6, 0.5], c)
    for i in range(6):
        stamp(b, [B(0.0, 0.0, 0.2, 0.8, 0.5, 1.5, TIMBER_DARK), B(0.0, 0.5, -0.2, 0.7, 1.0, 0.7, TIMBER_DARK)], -67.9, -72.6 + i * 1.3, y, 3)
    # the wax bench by the side door, a pair on it upside down
    stamp(b, [B(0.0, 2.8, 0.0, 6.0, 0.4, 2.2, HONEY), B(-2.4, 0.0, 0.0, 0.4, 2.8, 1.8, TIMBER_DARK),
              B(2.4, 0.0, 0.0, 0.4, 2.8, 1.8, TIMBER_DARK), B(0.0, 3.2, -0.4, 7.6, 0.24, 0.5, CRANBERRY),
              B(0.0, 3.2, 0.4, 7.6, 0.24, 0.5, CRANBERRY)], -69.0, -84.2, y, 1)
    for x, z in ((-94.0, -76.4), (-83.0, -69.4), (-73.0, -78.0)):
        stamp(b, fx.pendant(3.0, CRANBERRY, "#ffd890"), x, z, top - 0.5)
    b.box([-83.0, y + 9.9, z1 + 0.42], [11.0, 1.9, 0.14], CRANBERRY_DARK, collide=False,
          decal=sign_decal("SKI LODGE", CRANBERRY_DARK, "#ffe9b0", 5.8))
    # ---- the deck: a rail round it, the steps down, benches, a rack of
    # sleds, a finger-post
    for z in (-50.25,):
        rails(b, "x", z, DECK[0], DECK[1], F1, [(-84.0, -76.0), (-46.8, -39.2)], white=True)
    rail(b, "z", -103.7, -64.0, -50.5, F1, white=True)
    steps = treads(b, "z", -50.0, -35.6, -84.0, -76.0, F1, YARD, STONE_PALE, fill=YARD, rise=1.3, cap=SNOW)
    for x in (-84.3, -75.7):
        step_rail(b, "z", x, steps, TIMBER_LIGHT, base=1.0)
    for x in (-97.0, -70.0, -58.0):
        lamp_post(b, x, F1, -52.6, 8.0, 7.5)
    for x, c in ((-63.4, CRANBERRY), (-60.6, HONEY), (-66.2, PINE)):
        bx(b, x - 0.9, x + 0.9, F1 + 0.5, F1 + 0.8, -63.6, -59.4, c)
        for dx in (-0.7, 0.7):
            bx(b, x + dx - 0.1, x + dx + 0.1, F1, F1 + 0.5, -63.9, -58.8, IRON)
    for x, z, s in ((-55.0, -66.0, 1.1), (-46.0, -70.0, 1.4), (-60.0, -74.0, 1.6), (-50.0, -80.0, 1.8), (-40.0, -66.0, 1.0),
                    (-41.0, -78.0, 1.5), (-60.0, -88.0, 1.7), (-48.0, -92.0, 1.6), (-102.0, -98.0, 1.4), (-84.0, -98.0, 1.7),
                    (-70.0, -99.0, 1.5)):
        fir(b, x, F1, z, s)
    # ---- the covered bridge to the library
    zb0, zb1 = -50.0, Z0
    bx(b, -46.8, -39.2, F1 - 1.0, F1, zb0, zb1, TIMBER)
    for i in range(8):
        z = zb0 + 1.0 + i * 2.0
        bx(b, -46.2, -39.8, F1, F1 + 0.05, z - 0.98, z + 0.98, TIMBER_LIGHT if i % 2 else HONEY, collide=False)
    head = F1 + 8.8
    for x in (-46.5, -39.5):
        rail(b, "z", x, zb0, zb1, F1, panel=4.0)
        for z in (zb0 + 0.56, (zb0 + zb1) / 2.0, zb1 - 0.56):
            bx(b, x - 0.4, x + 0.4, F1, head, z - 0.4, z + 0.4, TIMBER_DARK)
        bx(b, x - 0.4, x + 0.4, head, head + 0.6, zb0, zb1, TIMBER_DARK)
        bx(b, x - 0.12, x + 0.12, F1 + 3.0, head, zb0 + 0.3, zb1 - 0.3, "#ffffff", alpha=0.0)
    gable_roof(b, (-46.8, -39.2, zb0 + 0.6, zb1 - 0.8), head + 0.6, 2.4, "z", CRANBERRY_DARK, 0.9, 0.7)
    # (the snow on it bears: somebody has been out of that window)
    for x0_, x1_, y_ in ((-47.7, -46.2, head + 1.1), (-46.2, -44.6, head + 2.0), (-44.6, -41.4, head + 3.1), (-41.4, -39.8, head + 2.0), (-39.8, -38.3, head + 1.1)):
        bx(b, x0_, x1_, head + 0.6, y_, zb0, zb1, "#ffffff", alpha=0.0)
    for z in (-46.0, -38.0):
        b.box([-43.0, F1 + 7.6, z], [0.9, 1.2, 0.9], LAMP, material="neon", collide=False)
        b.box([-43.0, F1 + 8.8, z], [0.16, 1.2, 0.16], IRON, collide=False)
    # its trestle, down in the yard
    for x in (-45.6, -40.4):
        for z in (-47.4, -36.4):
            bx(b, x - 0.6, x + 0.6, YARD, F1 - 1.0, z - 0.6, z + 0.6, TIMBER_DARK)


def _echo_point(b: ArenaArea) -> None:
    """The ledge along the foot of the slide, and the platform where the
    mountain answers back.  The notice asks you not to."""
    y = 27.6
    bx(b, -14.0, 7.4, y, y + 0.07, -63.4, -50.6, "#d8c8cc", collide=False)
    rail(b, "x", -50.25, -36.0, -14.0, F1, white=True)
    rail(b, "x", -50.25, -14.0, 8.0, y, white=True)
    # the horn it is played on, on trestles, pointing at the mountain
    for k in range(6):
        w = 0.5 + k * 0.12
        b.box([-10.0, y + 3.6 - k * 0.5, -52.8 - k * 1.7], [w, w, 1.72], HONEY if k % 2 else TIMBER_LIGHT, r=[0.28, 0.0, 0.0],
              collide=False)
    for z, h in ((-54.0, 3.0), (-60.0, 1.3)):
        bx(b, -10.8, -9.2, y, y + h - 0.6, z - 0.2, z + 0.2, TIMBER_DARK)
    bx(b, -10.7, -9.3, y, y + 1.0, -62.6, -61.6, TIMBER_DARK)
    b.cone([-10.0, y + 1.3, -62.6], [2.4, 2.6, 2.4], HONEY, r=[math.pi / 2.0 + 0.2, 0.0, 0.0], collide=False)
    # the notice, and a bell-shaped ear trumpet to hear the answer with
    for x in (-3.4, 3.4):
        bx(b, x - 0.25, x + 0.25, y, y + 7.6, -62.9, -62.4, TIMBER)
    b.box([0.0, y + 6.0, -62.3], [8.0, 3.4, 0.3], PINE_DARK, decal="edel_echo")
    snow(b, -4.0, 4.0, -62.7, -62.0, y + 7.75, 0.4)
    bx(b, -4.1, 4.1, y + 7.5, y + 7.75, -62.8, -61.9, TIMBER)
    # the steps on down to the falls
    st = treads(b, "x", 8.0, 34.0, -57.6, -50.4, y, YARD, STONE_PALE, fill=YARD, rise=1.2, cap=SNOW)
    step_rail(b, "x", -50.2, st, TIMBER_LIGHT, base=1.0)
    lamp_post(b, -30.0, F1, -60.4, 7.0, 7.0)
    lamp_post(b, 5.6, y, -52.6, 7.0, 7.0)
    # snow fences up the slide, a few firs that have stood it so far
    for x0, x1, z, yy in ((-34.0, -18.0, -76.0, 48.0), (-10.0, 6.0, -77.0, 50.0), (12.0, 40.0, -76.0, 47.0),
                          (-32.0, -16.0, -96.0, 69.0), (14.0, 38.0, -96.0, 72.0)):
        n = 5
        for i in range(n):
            x = x0 + (x1 - x0) * i / (n - 1)
            bx(b, x - 0.3, x + 0.3, yy, yy + 5.0, z - 0.3, z + 0.3, TIMBER_DARK)
        for h in (1.6, 3.2, 4.6):
            bx(b, x0, x1, yy + h, yy + h + 0.5, z - 0.2, z + 0.2, TIMBER)
    for x, yy, z, s in ((-20.0, 38.0, -68.0, 1.1), (-29.0, 58.5, -88.0, 1.3), (30.0, 36.0, -66.0, 1.2), (38.0, 59.0, -88.0, 1.3),
                        (2.0, 60.0, -89.0, 1.1), (24.0, 47.0, -79.6, 1.0), (40.0, 36.0, -70.0, 1.0)):
        fir(b, x, yy, z, s)


# ============================================================ the frozen falls
def _ice_column(b: ArenaArea, x: float, z: float, y0: float, y1: float, w: float, c: str = ICE, solid: bool = True) -> None:
    b.box([x, (y0 + y1) / 2.0, z], [w, y1 - y0, w * 0.8], c, material="glass", alpha=0.72, collide=solid)
    b.box([x + w * 0.2, y0 + (y1 - y0) * 0.35 + 0.1, z + w * 0.12], [w * 0.8, (y1 - y0) * 0.7, w * 0.8], "#dff6ff", material="glass",
          alpha=0.6, collide=False)


def _falls(b: ArenaArea) -> None:
    """The waterfall, stopped in mid-air; the pool before it; the way in
    behind it."""
    y = YARD
    # the pool, frozen, its stones
    b.box([72.0, y + 0.04, -49.6], [34.0, 0.08, 14.0], "#bfeaff", collide=False)
    b.box([72.5, y + 0.1, -50.2], [27.0, 0.06, 10.0], "#e4f8ff", collide=False)
    for x, z, s in ((54.0, -46.4, 2.6), (57.4, -43.0, 1.8), (90.6, -45.0, 2.4), (91.4, -52.0, 3.0), (53.6, -53.6, 3.2)):
        b.box([x, y + s * 0.4, z], [s * 1.3, s * 0.8, s], ROCK)
        snow(b, x - s * 0.65, x + s * 0.65, z - s * 0.5, z + s * 0.5, y + s * 0.8, 0.35)
    # the curtain: columns of ice from the lip of the cliff to the pool,
    # parted over the mouth of the grotto
    x = 57.0
    k = 0
    while x < 92.0:
        w = 2.2 + (k * 7 % 5) * 0.45
        mouth = 66.8 < x + w * 0.5 and x - w * 0.5 < 78.2
        z = -56.9 + (k % 3) * 0.55
        c = (ICE, "#8ed8fa", ICE_DEEP, "#c8f0ff")[k % 4]
        top = 50.0 + (k % 3) * 0.7
        _ice_column(b, x, z, (25.6 + (k % 3) * 1.2) if mouth else y, top, w, c)
        if mouth:
            h = 2.6 + (k * 5 % 4)
            b.cone([x, 25.6 + (k % 3) * 1.2 - h / 2.0, z], [w * 0.8, h, w * 0.7], ICE, r=[math.pi, 0.0, 0.0], material="glass",
                   alpha=0.8, collide=False)
        else:
            b.box([x, y + 1.0 + (k % 4) * 0.13, z + 1.2], [w * 1.3, 2.0 + (k % 4) * 0.26, 1.6], "#e4f8ff", material="glass", alpha=0.85)
        x += w * 0.92
        k += 1
    for i in range(12):
        xx = 56.0 + i * 3.1
        bx(b, xx, xx + 3.0, 50.6 + (i % 2) * 0.4, 51.8 + (i % 2) * 0.4, -58.6, -56.0 + (i % 3) * 0.5, "#ffe8e0")
    # blue light in the mouth
    b.cyl([72.5, y + 0.16, -58.0], [16.0, 0.04, 12.0], "#4ac8ff", material="neon", alpha=0.2, collide=False)


def _grotto(b: ArenaArea, rng: random.Random) -> None:
    """The ice grotto: halls the hotel had carved for its guests.  An ice
    bar, a frozen organ, sculptures lit from inside, somebody large asleep
    in the wall; and the ice stair down to the cave and the staff's way."""
    y, top = YARD, 30.0
    x0, x1, z0, z1 = 52.0, 100.0, -98.0, -60.0
    # ribs of ice along the walls and across the roof
    for i in range(7):
        x = x0 + 3.4 + i * 6.9
        for z, s in ((z0 + 0.7, 1.0), (z1 - 0.7, -1.0)):
            if s < 0 and 65.0 < x < 80.0:
                continue
            b.box([x, (y + top) / 2.0, z], [2.0 + (i % 2) * 0.7, top - y, 1.4], (ICE, "#8ed8fa")[i % 2], material="glass", alpha=0.7)
        b.box([x, top - 0.6, (z0 + z1) / 2.0], [1.3, 1.2, z1 - z0], "#8ed8fa", material="glass", alpha=0.55, collide=False)
    for i in range(5):
        z = z0 + 4.0 + i * 7.4
        for x, s in ((x0 + 0.7, 1.0), (x1 - 0.7, -1.0)):
            b.box([x, (y + top) / 2.0, z], [1.4, top - y, 2.2], (ICE, "#c8f0ff")[i % 2], material="glass", alpha=0.7)
    for i in range(34):
        x, z = rng.uniform(x0 + 3.0, x1 - 3.0), rng.uniform(z0 + 3.0, z1 - 3.0)
        h = rng.uniform(1.6, 5.0)
        b.cone([x, top - h / 2.0, z], [0.9, h, 0.9], rng.choice((ICE, "#dff6ff", "#8ed8fa")), r=[math.pi, 0.0, 0.0],
               material="glass", alpha=0.85, collide=False)
    # lamps sunk in the floor and the walls, blue, green and rose
    for x, z, c in ((58.0, -64.0, "#4ac8ff"), (58.0, -80.0, "#5affd8"), (58.0, -94.0, "#4a8aff"), (74.0, -96.0, "#c88aff"),
                    (82.0, -66.0, "#5affd8"), (96.0, -66.0, "#4ac8ff"), (96.0, -82.0, "#ff9ad8")):
        b.cyl([x, y + 0.05, z], [3.2, 0.1, 3.2], c, material="neon", collide=False)
        b.cyl([x, y + 0.14, z], [12.0, 0.04, 12.0], c, material="neon", alpha=0.18, collide=False)
        b.box([x, y + 2.2, z], [1.5, 4.4, 1.5], "#dff6ff", material="glass", alpha=0.6)
    # the ice bar: a counter, stools with a fleece on, coupes of ice
    bx(b, 54.6, 57.0, y, y + 3.6, -76.0, -67.0, ICE, material="glass", alpha=0.85)
    bx(b, 54.3, 57.3, y + 3.6, y + 3.9, -76.3, -66.7, "#e8faff")
    for z in (-74.0, -71.5, -69.0):
        stamp(b, [C(0.0, 0.0, 0.0, 1.5, 2.2, 1.5, "#8ed8fa"), C(0.0, 2.2, 0.0, 1.9, 0.4, 1.9, CREAM_PAINT)], 59.6, z, y)
        b.box([55.8, y + 4.3, z + 0.4], [0.5, 0.8, 0.5], "#ffe9a8", material="glass", alpha=0.8, collide=False)
    # the frozen organ against the back wall
    for i in range(9):
        h = 5.0 + 6.0 * math.sin((i + 0.5) * math.pi / 9.0)
        b.cyl([64.6 + i * 1.15, y + 2.4 + h / 2.0, z0 + 1.4], [0.95, h, 0.95], ("#dff6ff", ICE)[i % 2], material="glass", alpha=0.9)
    bx(b, 63.8, 75.0, y, y + 2.6, z0 + 0.6, z0 + 3.0, "#8ed8fa", material="glass", alpha=0.85)
    bx(b, 66.4, 72.4, y + 2.6, y + 2.9, z0 + 1.9, z0 + 3.6, CREAM_PAINT)
    bx(b, 67.4, 71.4, y, y + 1.7, z0 + 5.0, z0 + 6.4, "#e8faff")
    # sculptures: a stag, a sledge, an edelweiss as big as a cartwheel
    sx, sz = 70.0, -78.0
    b.cyl([sx, y + 0.7, sz], [9.0, 1.4, 9.0], "#dff6ff")
    b.box([sx, y + 4.6, sz], [2.0, 2.2, 4.4], ICE, material="glass", alpha=0.85)
    for dx in (-0.65, 0.65):
        for dz in (-1.6, 1.6):
            b.box([sx + dx, y + 2.5, sz + dz], [0.5, 2.4, 0.5], ICE, material="glass", alpha=0.85)
    b.box([sx, y + 6.6, sz + 2.2], [1.0, 2.6, 1.0], ICE, material="glass", alpha=0.85)
    b.box([sx, y + 8.2, sz + 2.9], [1.0, 1.0, 2.0], ICE, material="glass", alpha=0.9)
    for s in (-1.0, 1.0):
        for dy, dx in ((9.2, 0.6), (10.2, 1.2), (11.0, 2.0)):
            b.box([sx + s * dx, y + dy, sz + 2.3], [1.2, 0.24, 0.24], "#e8faff", collide=False)
            b.box([sx + s * (dx + 0.5), y + dy + 0.6, sz + 2.3], [0.24, 1.2, 0.24], "#e8faff", collide=False)
    # somebody large, asleep in a block of blue ice (the rig opens an eye)
    bx(b, 92.6, 99.3, y, y + 12.6, -79.2, -70.4, ICE_DEEP, material="glass", alpha=0.42)
    # the ice stair down, rails of ice round its well
    x0w, x1w, z0w, z1w = ICE_WELL
    treads(b, "x", x0w, x1w, z0w, z1w, YARD, L0, "#c8ecfa", fill=0.0, rise=1.3, runner="#8ed8fa", inset=2.0)
    for a, c, d, e in ((x0w, x1w, z1w, z1w + 0.6), (x1w, x1w + 0.0, z0w, z1w)):
        if c - a > 0.1:
            bx(b, a, c, YARD, YARD + 3.0, d, e, "#dff6ff", material="glass", alpha=0.7)
    bx(b, x0w, x1w, YARD, YARD + 3.0, z0w - 0.6, z0w, "#dff6ff", material="glass", alpha=0.7)


def _ice_cave(b: ArenaArea, rng: random.Random) -> None:
    """Under the grotto: the cave where the kitchens keep their ice, the
    hotel's own glacier at the back of it, and the way back to the tunnel."""
    x0, x1, z0, z1 = 76.0, 104.0, -98.0, -58.0
    bx(b, x0, x1, 0.0, 0.06, z0, z1, "#bfe4f6", collide=False)
    top = 12.0
    for i in range(6):
        z = z1 - 4.0 - i * 6.0
        for x, s in ((x0 + 0.6, 1.0), (x1 - 0.6, -1.0)):
            if s < 0 and z < -86.0:
                continue
            b.box([x, top / 2.0, z], [1.2, top, 2.6], (ICE, "#8ed8fa", "#c8f0ff")[i % 3], material="glass", alpha=0.72)
    for x, z, c in ((79.0, -62.0, "#4ac8ff"), (79.0, -76.0, "#5affd8"), (101.0, -66.0, "#4ac8ff"), (79.6, -90.0, "#4a8aff"),
                    (101.0, -80.0, "#c88aff")):
        b.box([x, 1.6, z], [1.4, 3.2, 1.4], c, material="neon")
        b.cyl([x, 0.1, z], [12.0, 0.04, 12.0], c, material="neon", alpha=0.2, collide=False)
    # blocks cut and stacked, a saw left in one, tongs on the wall
    for x, z, n in ((99.4, -73.0, 3), (99.0, -60.8, 2), (78.4, -69.4, 2), (78.6, -84.0, 3)):
        for k in range(n):
            b.box([x, 1.1 + k * 2.2, z], [3.0 - 0.1 * k, 2.16, 3.0 - 0.1 * k], ("#c8f0ff", ICE)[k % 2], material="glass", alpha=0.88)
    b.box([96.0, 2.4, -61.0], [0.14, 3.6, 2.6], "#a8b4c4", material="metal")
    for i in range(16):
        x, z, h = rng.uniform(x0 + 2.0, x1 - 2.0), rng.uniform(z0 + 12.0, z1 - 2.0), rng.uniform(1.0, 2.8)
        b.cone([x, top - h / 2.0, z], [0.7, h, 0.7], ICE, r=[math.pi, 0.0, 0.0], material="glass", alpha=0.85, collide=False)


# ================================================================ the chapel
def _chapel(b: ArenaArea) -> None:
    """The chapel on its knoll: white walls, a cranberry spire, six pews, an
    edelweiss in the east window; behind the altar a stair to the crypt."""
    x0, x1, z0, z1 = CHAPEL
    t, y, top = 1.2, CH_Y, 31.0
    white = "#fdf6ee"
    # the crypt's walls and the chapel's are one
    openings(b, "z", x0 + t / 2, t, z0, z1, 0.0, y - 1.2, STONE, [(3.0, 9.0, 0.0, 9.4)])
    openings(b, "z", x0 + t / 2, t, z0, z1, y - 1.2, top, white, [(-3.0, 3.0, y, y + DOOR), (-11.0, -8.0, y + 3.0, y + 10.0),
                                                              (8.0, 11.0, y + 3.0, y + 10.0)])
    openings(b, "z", x1 - t / 2, t, z0, z1, 0.0, top, white, [(-3.4, 3.4, y + 3.4, y + 11.0)])
    for z in (z0 + t / 2, z1 - t / 2):
        openings(b, "x", z, t, x0 + t, x1 - t, 0.0, top, white, [])
    for a, c in ((-11.0, -8.0), (8.0, 11.0)):
        bx(b, x0 + 0.45, x0 + 0.75, y + 3.0, y + 10.0, a, c, "#ffb45a", material="neon", alpha=0.5)
    b.box([x1 - 0.6, y + 7.2, 0.0], [0.3, 7.6, 6.8], "#ffe2b0", material="neon", decal="edel_glass")["dw"] = 1
    # the floor, over the crypt, round the stair
    well = (113.6, 119.4, -7.6, 8.6)
    for a, c, d, e in carve((x0 + t, x1 - t, z0 + t, z1 - t), [well]):
        bx(b, a, c, y - 1.2, y, d, e, STONE)
        bx(b, a, c, y, y + 0.05, d, e, "#c89a8a", collide=False)
    gable_roof(b, (x0, x1, z0, z1), top, 9.0, "x", CRANBERRY_DARK, 1.4, 1.1)
    bx(b, x0 + t, x1 - t, top - 0.4, top, z0 + t, z1 - t, TIMBER, collide=False)
    beams(b, (x0 + t, x1 - t, z0 + t, z1 - t), top - 0.4, "z", 5.0)
    # the tower and its spire, over the door
    tx0, tx1, tz0, tz1 = 100.0, 107.0, -3.5, 3.5
    bx(b, tx0, tx1, top + 0.01, 45.0, tz0, tz0 + 1.0, white)
    bx(b, tx0, tx1, top + 0.01, 45.0, tz1 - 1.0, tz1, white)
    for a, c in ((tx0, tx0 + 1.0), (tx1 - 1.0, tx1)):
        bx(b, a, c, top + 0.01, 38.6, tz0 + 1.0, tz1 - 1.0, white)
        bx(b, a, c, 43.6, 45.0, tz0 + 1.0, tz1 - 1.0, white)
    bx(b, tx0 - 0.5, tx1 + 0.5, 45.0, 45.9, tz0 - 0.5, tz1 + 0.5, STONE)
    b.cone([(tx0 + tx1) / 2, 56.0, 0.0], [9.6, 20.4, 9.6], CRANBERRY, collide=False)
    b.cone([(tx0 + tx1) / 2, 60.0, 0.0], [6.2, 13.6, 6.2], SNOW, collide=False)
    b.box([(tx0 + tx1) / 2, 67.8, 0.0], [0.3, 2.8, 0.3], GOLD, material="metal", collide=False)
    b.box([(tx0 + tx1) / 2, 68.2, 0.0], [0.3, 0.3, 1.6], GOLD, material="metal", collide=False)
    b.cyl([x0 - 0.08, 35.4, 0.0], [3.6, 0.16, 3.6], CREAM_PAINT, r=[0.0, 0.0, math.pi / 2.0], collide=False)
    # the steps up from the lane
    treads(b, "x", LANE_E[1], x0, -4.0, 4.0, YARD, y, STONE_PALE, fill=YARD, rise=1.2, cap=SNOW)
    for z in (-4.4, 4.4):
        bx(b, 95.2, x0, YARD, y + 1.6, z - 0.4, z + 0.4, STONE)
        snow(b, 95.1, x0, z - 0.5, z + 0.5, y + 1.6, 0.35)
    # pews either side of the aisle, a rail, the altar, candles on it
    for x in (103.4, 106.6, 109.8):
        for zc, w in ((-8.2, 7.0), (7.6, 5.6)):
            stamp(b, [B(0.0, 0.0, 0.2, w, 1.7, 1.3, TIMBER_LIGHT), B(0.0, 0.0, -0.7, w, 3.6, 0.4, TIMBER)], x, zc, y, 3)
    bx(b, 104.0, 112.0, y + 0.05, y + 0.1, -1.7, 1.7, CRANBERRY, collide=False)
    bx(b, 115.4, 118.6, y, y + 3.4, -12.4, -8.6, STONE_PALE)
    bx(b, 115.1, 118.9, y + 3.4, y + 3.8, -12.7, -8.3, CREAM_PAINT)
    stamp(b, [C(-1.2, 0.0, 0.0, 0.3, 1.3, 0.3, CREAM_PAINT), C(1.2, 0.0, 0.0, 0.3, 1.3, 0.3, CREAM_PAINT),
              B(0.0, 0.0, 0.0, 0.9, 0.3, 0.9, GOLD, m="metal"), B(0.0, 0.3, 0.0, 0.24, 2.4, 0.24, GOLD, m="metal"),
              B(0.0, 1.7, 0.0, 1.3, 0.24, 0.24, GOLD, m="metal")], 117.0, -10.4, y + 3.8, 3)
    for z in (-12.2, 12.2):
        stamp(b, [C(0.0, 0.0, 0.0, 0.8, 3.0, 0.8, STONE), C(0.0, 3.0, 0.0, 2.0, 0.5, 2.0, STONE_PALE),
                  C(0.0, 3.4, 0.0, 1.5, 0.12, 1.5, "#bfeaff", ghost=True)] if z > 0 else
              [B(0.0, 0.0, 0.0, 2.4, 4.0, 1.6, TIMBER_DARK), B(0.0, 4.0, 0.0, 2.8, 0.3, 2.0, GOLD)], 103.2, z, y)
    # the bell-rope by the door, its sally striped
    b.box([102.6, y + 9.2, 3.6], [0.16, 9.2, 0.16], "#e8d8b8", collide=False)
    for k in range(4):
        b.box([102.6, y + 4.9 + k * 0.5, 3.6], [0.4, 0.5, 0.4], CRANBERRY if k % 2 else CREAM_PAINT, collide=False)
    # the stair down behind the pews, railed
    x0w, x1w, z0w, z1w = well
    treads(b, "z", z1w, z0w, x0w, x1w, y, L0, STONE, fill=L0, rise=1.35)
    rail(b, "z", x0w - 0.25, z0w - 0.5, z1w, y, TIMBER_LIGHT)
    rail(b, "x", z0w - 0.25, x0w, x1w, y, TIMBER_LIGHT)
    for z in (-6.0, 6.0):
        b.box([104.0, y + 10.6, z], [1.0, 1.4, 1.0], LAMP, material="neon", collide=False)
        b.box([104.0, y + 12.45, z], [0.16, 2.4, 0.16], IRON, collide=False)
    # ---- the crypt: vaulted ribs, niches with lamps, the founders' tombs
    for i in range(4):
        z = z0 + 3.4 + i * 6.8
        bx(b, x0 + t, 113.0, 14.6, 15.8, z - 0.5, z + 0.5, STONE_PALE, collide=False)
    bx(b, x0 + t, x1 - t, 0.0, 0.05, z0 + t, z1 - t, "#a89ab0", collide=False)
    for x, z in ((104.4, -10.4), (109.6, -10.4)):
        bx(b, x - 1.7, x + 1.7, 0.0, 2.6, z - 2.2, z + 1.8, STONE_PALE)
        bx(b, x - 2.0, x + 2.0, 2.6, 3.1, z - 2.5, z + 2.1, MARBLE)
        b.box([x, 3.5, z], [1.3, 0.8, 3.0], MARBLE)
    for z in (-6.4, 12.2):
        sconce(b, "x-", x0 + t, z, 7.6)
    for x in (103.6, 110.4):
        sconce(b, "z+", z1 - t, x, 7.6)
        sconce(b, "z-", z0 + t, x, 7.6)
    # the graves on the knoll, each with its lantern
    for x, z in ((97.6, -17.8), (101.6, -18.4), (105.6, -17.6), (109.8, -18.2)):
        bx(b, x - 1.0, x + 1.0, YARD, YARD + 2.8, z - 0.3, z + 0.3, STONE)
        snow(b, x - 1.1, x + 1.1, z - 0.4, z + 0.4, YARD + 2.8, 0.3)
        b.box([x + 0.4, YARD + 0.5, z + 0.9], [0.6, 1.0, 0.6], "#ff6a4a", material="neon")


# ============================================================== the station
def _station(b: ArenaArea) -> None:
    """The funicular's upper station: a timber hall open to the track, the
    platform in steps the way the car stands, a waiting room with a stove."""
    x0, x1, z0, z1 = STATION
    y = YARD
    # the track's bed, stepping up out of the station and away north
    bx(b, -122.0, -104.0, y, y + 0.5, -16.0, 24.0, ROCK_DARK)
    for i in range(16):
        z = 22.0 - i * 2.4
        bx(b, -119.0, -107.0, y + 0.5, y + 0.85, z - 0.5, z + 0.5, TIMBER_DARK, collide=False)
    for x in (-116.6, -109.4):
        bx(b, x - 0.25, x + 0.25, y + 0.85, y + 1.25, -16.0, 23.6, "#8a90a4", material="metal")
    # the rails go on up the mountain, on trestles
    ry0, rz0, ry1, rz1 = y + 0.6, -16.0, 208.0, -290.0
    for x in (-116.6, -109.4):
        slope(b, "x", x - 0.3, x + 0.3, rz1, ry1, rz0, ry0, 0.6, "#a8aec0", lift=0.6)
    slope(b, "x", -119.4, -106.6, rz1, ry1, rz0, ry0, 0.6, TIMBER_DARK, lift=0.0)
    slope(b, "x", -118.6, -107.4, rz1, ry1, rz0, ry0, 0.3, SNOW, lift=0.62)
    n = 13
    for i in range(1, n):
        z = rz0 + (rz1 - rz0) * i / n
        yy = ry0 + (ry1 - ry0) * i / n
        for x in (-118.4, -107.6):
            bx(b, x - 0.8, x + 0.8, yy - 44.0, yy - 0.2, z - 0.8, z + 0.8, TIMBER, collide=False)
        bx(b, -118.4, -107.6, yy - 9.0, yy - 8.0, z - 0.4, z + 0.4, TIMBER_DARK, collide=False)
    # the glacier's hut at the top of it, lit
    bx(b, -126.0, -100.0, ry1 - 30.0, ry1 + 10.0, rz1 - 24.0, rz1, TIMBER, collide=False)
    gable_roof(b, (-126.0, -100.0, rz1 - 24.0, rz1), ry1 + 10.0, 9.0, "z", CRANBERRY_DARK, 2.0, 1.4)
    for x in (-121.0, -105.0):
        b.box([x, ry1 + 4.0, rz1 + 0.15], [5.0, 5.0, 0.3], AMBER, material="neon", collide=False)
    # the hall: posts, a big snowy roof, open both ends
    for x in (-121.4, -104.6, x1 - 0.6):
        for z in (z0 + 0.6, z0 + 11.8, z0 + 22.6, z1 - 0.6):
            if x > -90.0 and -3.0 < z < 4.0:
                continue
            bx(b, x - 0.6, x + 0.6, y, y + 15.0, z - 0.6, z + 0.6, TIMBER)
            bx(b, x - 1.4, x + 1.4, y + 13.4, y + 15.0, z - 0.45, z + 0.45, TIMBER_DARK)
    bx(b, -122.0, x1, y + 15.0, y + 16.0, z0, z1, TIMBER)
    beams(b, (-122.0, x1, z0, z1), y + 15.0, "x", 7.0, TIMBER_DARK)
    gable_roof(b, (-122.0, x1, z0, z1), y + 16.0, 9.0, "z", CRANBERRY_DARK, 2.2, 1.5)
    bx(b, x0 - 0.02, x0 + 0.8, y, y + 0.16, z0, z1, "#f2c84a", collide=False)
    # a rail along the platform's edge but for where the car stands, and a
    # chain that is up tonight
    rails(b, "z", x0 + 0.3, z0, z1, y, [], colour=TIMBER_LIGHT)
    # the waiting room, in the east half
    wx0, wx1, wz0, wz1 = -97.4, x1 - 0.1, 4.0, z1 - 0.1
    openings(b, "x", wz0 + 0.3, 0.6, wx0, wx1, y, y + 15.0, HONEY, [(-95.6, -90.2, y, y + DOOR)])
    openings(b, "z", wx0 + 0.3, 0.6, wz0 + 0.6, wz1, y, y + 15.0, HONEY, [(7.6, 13.0, y + 2.6, y + 8.4)])
    openings(b, "x", wz1 - 0.3, 0.6, wx0 + 0.6, wx1, y, y + 15.0, HONEY, [(-94.6, -89.6, y + 2.6, y + 8.4)])
    openings(b, "z", wx1 - 0.3, 0.6, wz0 + 0.6, wz1 - 0.6, y, y + 15.0, HONEY, [(8.0, 13.4, y, y + DOOR)])
    for p in ((wx0 + 0.3, 10.3, "z", 5.4), (-92.1, wz1 - 0.3, "x", 5.0)):
        if p[2] == "z":
            bx(b, p[0] - 0.1, p[0] + 0.1, y + 2.6, y + 8.4, 7.6, 13.0, AMBER, material="neon", alpha=0.25)
        else:
            bx(b, -94.6, -89.6, y + 2.6, y + 8.4, p[1] - 0.1, p[1] + 0.1, AMBER, material="neon", alpha=0.25)
    floor(b, (wx0 + 0.6, wx1 - 0.6, wz0 + 0.6, wz1 - 0.6), y, HONEY, "planks", 9.0)
    stamp(b, fx.bench(4.6, TIMBER_LIGHT, IRON), -95.9, 15.4, y, 1)
    stamp(b, [C(0.0, 0.0, 0.0, 2.2, 3.6, 2.2, PINE), C(0.0, 3.6, 0.0, 2.6, 0.3, 2.6, PINE_DARK), C(0.0, 3.9, 0.0, 0.7, 11.0, 0.7, IRON),
              B(0.0, 1.0, 1.0, 1.0, 1.0, 0.3, "#ff9a3a", m="neon", ghost=True)], -89.6, 15.8, y, 2)
    picture(b, "z-", wz0 + 0.6, -88.6, y + 6.0, 2.6, 3.8, "edel_poster_funi", TIMBER_DARK)
    # the board that says so
    b.box([-94.0, y + 11.6, wz0 - 0.16], [12.0, 2.8, 0.3], PINE_DARK, collide=False, decal="edel_board")
    # luggage nobody is coming for, a brass trolley, milk churns
    for k, (x, z, w, h, d, c) in enumerate(((-100.8, -12.4, 3.0, 2.0, 1.8, "#7a4a2a"), (-101.0, -12.2, 2.4, 1.4, 1.5, CRANBERRY_DARK),
                                            (-97.6, -13.4, 2.0, 3.0, 2.0, "#3a5a8a"))):
        b.box([x, y + h / 2.0 + (2.0 if k == 1 else 0.0), z], [w, h, d], c)
    for x, z in ((-91.0, -13.6), (-89.2, -12.0), (-91.6, -11.2)):
        stamp(b, [C(0.0, 0.0, 0.0, 1.5, 2.4, 1.5, "#b8c0d0", m="metal"), C(0.0, 2.4, 0.0, 0.9, 0.7, 0.9, "#a8b0c0", m="metal")], x, z, y)
    # the signal and the bell on the platform
    bx(b, -103.0, -102.4, y, y + 11.0, -4.3, -3.7, IRON)
    b.box([-102.7, y + 10.2, -3.6], [1.6, 2.6, 0.5], "#1a1a24", collide=False)
    b.box([-102.7, y + 10.8, -3.3], [0.8, 0.8, 0.2], "#ff4a3a", material="neon", collide=False)
    lamp_post(b, -89.0, y, 21.4, 8.0, 7.0)


# ================================================================ the garden floor
def _lake(b: ArenaArea) -> None:
    """The lake at the bottom of the garden: curling at one end, skaters at
    the other, lanterns round it, a hut to hire skates from."""
    x0, x1, z0, z1 = LAKE
    bx(b, x0, x1, 0.0, 0.12, z0, z1, "#cfeeff", collide=False)
    bx(b, x0 + 1.4, x1 - 1.4, 0.12, 0.18, z0 + 1.4, z1 - 1.4, "#e4f7ff", collide=False)
    # skated curves, drawn on the ice
    for i in range(3):
        for j in range(2):
            wrapped(bx(b, -37.0 + i * 7.4, -29.7 + i * 7.4, 0.18, 0.21, 67.0 + j * 13.4, 80.3 + j * 13.4, "#e4f7ff", collide=False,
                       decal="edel_skates"))
    # two sheets for the curling: rings at each end, lines
    for x in (-58.0, -48.0):
        bx(b, x - 4.0, x + 4.0, 0.18, 0.22, 66.0, 96.0, "#f2fbff", collide=False)
        for z in (70.0, 92.0):
            for w, c, yy in ((7.2, "#3a78d8", 0.24), (4.8, "#f6fbff", 0.27), (2.8, CRANBERRY, 0.3), (0.9, "#f6fbff", 0.33)):
                b.cyl([x, yy - 0.015, z], [w, 0.03, w], c, collide=False)
        for z in (76.0, 86.0):
            bx(b, x - 4.0, x + 4.0, 0.22, 0.25, z - 0.12, z + 0.12, CRANBERRY, collide=False)
    # a bank of swept snow round it, open at the paths; lanterns on it
    def bank(p0: float, p1: float, q0: float, q1: float, h: float) -> None:
        bx(b, p0, p1, 0.0, h, q0, q1, SNOW_COOL)
        bx(b, p0 + 0.3, p1 - 0.3, h, h + 0.4, q0 + 0.3, q1 - 0.3, SNOW, collide=False)
    for p0, p1, q0, q1 in ((x0 - 2.4, -44.0, z0 - 2.4, z0), (-36.0, x1 + 2.4, z0 - 2.4, z0), (x0 - 2.4, -44.0, z1, z1 + 2.4),
                           (-36.0, x1 + 2.4, z1, z1 + 2.4), (x0 - 2.4, x0, z0, 76.0), (x0 - 2.4, x0, 84.0, z1),
                           (x1, x1 + 2.4, z0, 76.0), (x1, x1 + 2.4, 84.0, z1)):
        bank(p0, p1, q0, q1, 1.5)
    for x, z in ((x0 - 1.2, z0 - 1.2), (-45.0, z0 - 1.2), (-35.0, z0 - 1.2), (x1 + 1.2, z0 - 1.2), (x0 - 1.2, z1 + 1.2),
                 (-45.0, z1 + 1.2), (-35.0, z1 + 1.2), (x1 + 1.2, z1 + 1.2), (x0 - 1.2, 75.0), (x0 - 1.2, 85.0), (x1 + 1.2, 75.0),
                 (x1 + 1.2, 85.0)):
        bx(b, x - 0.3, x + 0.3, 1.5, 6.4, z - 0.3, z + 0.3, TIMBER_DARK)
        b.box([x, 7.2, z], [1.2, 1.6, 1.2], ("#ff8a5a", "#ffd484", "#ff9ab8")[int(abs(x + z)) % 3], material="neon")
        b.box([x, 8.15, z], [1.6, 0.3, 1.6], IRON, collide=False)
        b.cyl([x, 0.225, z], [11.0, 0.03, 11.0], AMBER, material="neon", alpha=0.13, collide=False)
    # the scoreboard, the spare stones, a bench for whoever is losing
    for z in (78.0, 82.0):
        bx(b, x0 - 6.4, x0 - 6.0, 0.0, 7.4, z - 0.2, z + 0.2, TIMBER)
    b.box([x0 - 6.0, 5.4, 80.0], [0.3, 3.6, 5.6], PINE_DARK, decal="edel_score", r=None)["dw"] = 1
    for k in range(5):
        stamp(b, [C(0.0, 0.0, 0.0, 1.3, 0.7, 1.3, "#8a90a4"), B(0.0, 0.7, 0.0, 0.2, 0.4, 0.8, CRANBERRY if k % 2 else "#f2c84a")],
              x0 + 1.6, 68.0 + k * 1.7, 0.18)
    # ---- the skate hut
    hx0, hx1, hz0, hz1 = -88.0, -74.0, 70.0, 90.0
    t = 0.8
    openings(b, "z", hx1 - t / 2, t, hz0, hz1, 0.0, 10.0, CRANBERRY_DARK, [(77.0, 83.0, 0.0, 8.2), (71.6, 75.0, 2.6, 7.0), (85.0, 88.4, 2.6, 7.0)])
    openings(b, "z", hx0 + t / 2, t, hz0, hz1, 0.0, 10.0, CRANBERRY_DARK, [(74.0, 79.4, 0.0, 8.2)])
    for z in (hz0 + t / 2, hz1 - t / 2):
        openings(b, "x", z, t, hx0 + t, hx1 - t, 0.0, 10.0, CRANBERRY_DARK, [])
    for a, c in ((71.6, 75.0), (85.0, 88.4)):
        bx(b, hx1 - 0.5, hx1 - 0.3, 2.6, 7.0, a, c, AMBER, material="neon", alpha=0.4)
        for z in ((a + c) / 2,):
            bx(b, hx1 - 0.7, hx1 - 0.1, 2.6, 7.0, z - 0.14, z + 0.14, CREAM_PAINT)
    for z, c in ((77.0, CREAM_PAINT), (83.0, CREAM_PAINT)):
        s = -1.0 if z < 80 else 1.0
        a, d = sorted((z - s * 0.05, z + s * 0.6))
        bx(b, hx1 - t - 0.1, hx1 + 0.12, 0.0, 8.8, a, d, c)
    bx(b, hx1 - t - 0.1, hx1 + 0.12, 8.14, 8.8, 77.0, 83.0, CREAM_PAINT)
    gable_roof(b, (hx0, hx1, hz0, hz1), 10.0, 6.0, "z", TIMBER_DARK, 1.6, 1.2)
    bx(b, hx0 + t, hx1 - t, 0.0, 0.08, hz0 + t, hz1 - t, HONEY, collide=False)
    bx(b, hx0 + t, hx1 - t, 9.6, 10.0, hz0 + t, hz1 - t, TIMBER_LIGHT)
    b.box([hx1 + 0.16, 9.4, 80.0], [0.12, 1.1, 7.0], CREAM_PAINT, collide=False,
          decal=sign_decal("SKATES", CREAM_PAINT, CRANBERRY_DARK, 6.4), r=None)["dw"] = 1
    # a wall of skates by size, the counter, a stove going
    for i in range(6):
        for j in range(3):
            bx(b, -87.0 + i * 1.0, -86.3 + i * 1.0, 1.4 + j * 2.2, 2.4 + j * 2.2, hz0 + t, hz0 + t + 0.8, ("#5a3220", "#f4f0e8")[(i + j) % 2])
    for j in range(3):
        bx(b, -87.2, -81.0, 1.1 + j * 2.2, 1.4 + j * 2.2, hz0 + t, hz0 + t + 1.2, TIMBER_LIGHT)
    bx(b, -87.0, -80.4, 0.08, 3.4, 73.4, 75.0, TIMBER)
    bx(b, -87.1, -80.3, 3.4, 3.8, 73.2, 75.2, HONEY)
    stamp(b, [C(0.0, 0.0, 0.0, 2.4, 3.4, 2.4, IRON), C(0.0, 3.4, 0.0, 0.7, 6.4, 0.7, IRON), B(0.0, 1.0, 1.1, 1.0, 1.0, 0.3, "#ff9a3a", m="neon", ghost=True)],
          -84.6, 86.6, 0.0, 2)
    stamp(b, fx.bench(5.0, TIMBER_LIGHT, IRON), -78.0, 88.2, 0.0, 2)
    b.box([-81.0, 8.7, 80.0], [1.2, 1.4, 1.2], LAMP, material="neon", collide=False)
    b.box([-81.0, 9.5, 80.0], [0.16, 0.3, 0.16], IRON, collide=False)


def _igloo(b: ArenaArea) -> None:
    """What the guests' children built, with a good deal of help: an igloo,
    lit from inside, big enough to hide in."""
    cx, cz = -106.0, 56.0
    for k, (r, y0, y1) in enumerate(((8.6, 0.0, 3.0), (8.6, 3.0, 6.0), (7.4, 6.0, 8.4), (5.2, 8.4, 10.2))):
        c = SNOW if k % 2 else SNOW_COOL
        t = 1.6
        if k < 2:
            # its courses, the way in left open towards the lake
            for a, d, e, f in ((cx - r, cx + r, cz - r, cz - r + t), (cx - r, cx + r, cz + r - t, cz + r), (cx - r, cx - r + t, cz - r + t, cz + r - t)):
                bx(b, a, d, y0, y1, e, f, c)
            bx(b, cx + r - t, cx + r, y0, y1, cz - r + t, cz - 3.0, c)
            bx(b, cx + r - t, cx + r, y0, y1, cz + 3.0, cz + r - t, c)
        elif k == 2:
            for a, d, e, f in ((cx - r, cx + r + 1.0, cz - r, cz - r + t), (cx - r, cx + r + 1.0, cz + r - t, cz + r), (cx - r, cx - r + t, cz - r + t, cz + r - t),
                               (cx + r - t + 1.0, cx + r + 1.0, cz - r + t, cz - 3.0), (cx + r - t + 1.0, cx + r + 1.0, cz + 3.0, cz + r - t)):
                bx(b, a, d, y0, y1, e, f, c)
        else:
            bx(b, cx - 6.6, cx + 7.4, 8.4, 9.6, cz - 6.6, cz + 6.6, c)
            bx(b, cx - 4.4, cx + 5.0, 9.6, 10.8, cz - 4.4, cz + 4.4, SNOW)
    bx(b, cx + 6.99, cx + 12.4, 0.0, 9.4, cz - 4.4, cz - 2.94, SNOW_COOL)
    bx(b, cx + 6.99, cx + 12.4, 0.0, 9.4, cz + 2.94, cz + 4.4, SNOW_COOL)
    bx(b, cx + 7.4, cx + 12.4, 9.4, 10.6, cz - 4.4, cz + 4.4, SNOW)
    bx(b, cx - 6.9, cx + 6.9, 0.0, 0.08, cz - 6.9, cz + 6.9, "#cfe6ff", collide=False)
    b.box([cx, 0.7, cz], [1.2, 1.4, 1.2], "#ffb45a", material="neon")
    b.cyl([cx, 0.12, cz], [12.0, 0.04, 12.0], "#ffb45a", material="neon", alpha=0.3, collide=False)
    for dx, dz, c in ((-4.6, -4.4, CRANBERRY), (-4.8, 4.2, "#3a78d8"), (3.4, -4.8, HONEY)):
        b.box([cx + dx, 0.5, cz + dz], [2.6, 1.0, 1.8], c)
    b.box([cx + 12.45, 10.0, cz], [0.14, 1.1, 6.0], TIMBER_LIGHT, collide=False, decal=sign_decal("NO GROWN-UPS", TIMBER_LIGHT, "#fff8ea", 4.4), r=None)["dw"] = 1


def _snow_garden(b: ArenaArea) -> None:
    """The east half of the garden: hedges with their hats on, a snowman of
    quality and his family, the chestnut kiosk, a bandstand of ice."""
    def hedge(p0: float, p1: float, q0: float, q1: float, h: float = 4.4) -> None:
        bx(b, p0, p1, 0.0, h, q0, q1, FIRS[(int(p0) + int(q0)) % 3])
        bx(b, p0 - 0.15, p1 + 0.15, h, h + 0.7, q0 - 0.15, q1 + 0.15, SNOW)
    # a little maze of it, always two ways out
    for p in ((62.0, 82.0, 66.0, 67.6), (62.0, 63.6, 67.6, 78.0), (70.0, 71.6, 73.6, 86.0), (71.6, 82.0, 84.4, 86.0),
              (62.0, 70.0, 91.0, 92.6), (78.0, 79.6, 73.6, 79.0), (79.6, 88.0, 73.6, 75.2), (88.0, 89.6, 67.0, 82.0),
              (88.0, 89.6, 88.0, 97.0), (76.0, 88.0, 92.6, 94.2)):
        hedge(*p)
    # the snowman of quality: a top hat, a monocle, a holster (empty)
    x, z = 44.0, 79.0
    for r, yy in ((6.0, 2.4), (4.4, 6.2), (3.0, 9.0)):
        b.sphere([x, yy, z], [r, r * 0.92, r], SNOW)
    b.cyl([x, 10.75, z], [3.6, 0.3, 3.6], "#1e1a24")
    b.cyl([x, 12.0, z], [2.2, 2.3, 2.2], "#1e1a24")
    b.cyl([x, 11.2, z], [2.3, 0.5, 2.3], CRANBERRY)
    b.cone([x, 9.0, z + 2.0], [0.6, 2.0, 0.6], "#ff8a2a", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    for dx in (-0.55, 0.55):
        b.box([x + dx, 9.6, z + 1.36], [0.34, 0.34, 0.3], "#1e1a24", collide=False)
    b.add("torus", [x + 0.55, 9.6, z + 1.5], [1.1, 0.3, 1.1], GOLD, r=[math.pi / 2.0, 0.0, 0.0], collide=False, material="metal")
    b.box([x + 1.1, 8.7, z + 1.35], [0.08, 1.4, 0.08], GOLD, collide=False)
    b.cyl([x, 7.9, z], [3.2, 0.7, 3.2], CRANBERRY, collide=False)
    b.box([x + 0.9, 6.6, z + 1.9], [0.8, 2.6, 0.3], CRANBERRY, collide=False)
    b.cyl([x, 3.9, z], [5.3, 0.5, 5.3], TIMBER_DARK, collide=False)
    b.box([x + 2.6, 3.0, z + 0.6], [0.5, 2.0, 1.1], TIMBER_DARK, collide=False)
    for dy in (5.4, 6.4):
        b.sphere([x, dy, z + 2.1], [0.5, 0.5, 0.5], "#1e1a24", collide=False)
    for s in (-1.0, 1.0):
        b.box([x + s * 3.4, 6.8, z], [3.2, 0.24, 0.24], BARK, r=[0.0, 0.0, s * 0.4], collide=False)
    b.box([x, 0.9, z + 4.0], [3.6, 1.6, 0.3], CREAM_PAINT, decal=sign_decal("COLONEL FROST", CREAM_PAINT, TIMBER_DARK, 2.3))
    for (px, pz, s, c) in ((37.6, 81.4, 0.6, "#3a78d8"), (50.4, 81.0, 0.52, PINE)):
        for r, yy in ((6.0, 2.4), (4.4, 6.0), (3.0, 8.6)):
            b.sphere([px, yy * s, pz], [r * s, r * 0.92 * s, r * s], SNOW)
        b.cyl([px, 7.4 * s, pz], [3.2 * s, 0.8 * s, 3.2 * s], c, collide=False)
        b.cone([px, 11.0 * s, pz], [2.6 * s, 2.6 * s, 2.6 * s], c, collide=False)
        b.cone([px, 8.6 * s, pz + 2.0 * s], [0.5 * s, 1.6 * s, 0.5 * s], "#ff8a2a", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    # ---- the kiosk: hot chestnuts, eight sides more or less
    kx, kz = 26.0, 92.0
    bx(b, kx - 4.6, kx + 4.6, 0.0, 0.4, kz - 4.6, kz + 4.6, STONE)
    for (a, d, e, f) in ((kx - 4.2, kx + 4.2, kz + 3.4, kz + 4.2), (kx - 4.2, kx - 3.4, kz - 4.2, kz + 3.4), (kx + 3.4, kx + 4.2, kz - 4.2, kz + 3.4)):
        bx(b, a, d, 0.4, 3.6, e, f, PINE)
        bx(b, a - 0.2, d + 0.2, 3.6, 3.9, e - 0.2, f + 0.2, HONEY)
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            bx(b, kx + sx * 3.8 - 0.35, kx + sx * 3.8 + 0.35, 3.9, 9.0, kz + sz * 3.8 - 0.35, kz + sz * 3.8 + 0.35, CREAM_PAINT)
    bx(b, kx - 5.4, kx + 5.4, 9.0, 9.6, kz - 5.4, kz + 5.4, HONEY)
    for i in range(8):
        w = 5.4
        a = kx - w + i * 1.35
        for zz in (kz + w, kz - w - 0.2):
            bx(b, a, a + 1.35, 8.0, 9.2, zz, zz + 0.2, CRANBERRY if i % 2 else CREAM_PAINT, collide=False)
    b.cone([kx, 12.2, kz], [13.6, 5.2, 13.6], CRANBERRY_DARK, collide=False)
    b.cone([kx, 13.2, kz], [11.0, 4.6, 11.0], SNOW, collide=False)
    b.sphere([kx, 15.8, kz], [1.2, 1.2, 1.2], GOLD, collide=False)
    stamp(b, [C(0.0, 0.0, 0.0, 2.6, 3.0, 2.6, IRON), C(0.0, 3.0, 0.0, 3.0, 0.4, 3.0, IRON), C(0.0, 3.36, 0.0, 2.4, 0.2, 2.4, "#ff8a3a", m="neon", ghost=True),
              S(-0.5, 3.5, 0.3, 0.6, 0.4, 0.5, TIMBER_DARK), S(0.5, 3.5, -0.2, 0.6, 0.4, 0.5, TIMBER_DARK), S(0.1, 3.5, 0.5, 0.6, 0.4, 0.5, "#8a4a24")],
          kx + 1.4, kz + 1.6, 0.4)
    b.box([kx, 9.95, kz + 5.5], [9.0, 1.7, 0.2], CREAM_PAINT, collide=False, decal=sign_decal("HOT CHESTNUTS", CREAM_PAINT, CRANBERRY_DARK, 5.0))
    b.box([kx, 8.3, kz], [1.0, 1.4, 1.0], LAMP, material="neon", collide=False)
    b.cyl([kx, 0.46, kz + 7.4], [14.0, 0.04, 8.0], AMBER, material="neon", alpha=0.18, collide=False)
    # ---- the bandstand of ice, for the midnight band
    ix, iz = 106.0, 88.0
    b.cyl([ix, 0.6, iz], [17.0, 1.2, 17.0], "#dff6ff")
    b.cyl([ix, 1.24, iz], [15.4, 0.08, 15.4], ICE, collide=False)
    for k in range(6):
        a = k * math.pi / 3.0 + 0.5
        px, pz = ix + math.sin(a) * 6.6, iz + math.cos(a) * 6.6
        b.cyl([px, 5.6, pz], [1.2, 8.8, 1.2], ("#c8f0ff", ICE)[k % 2], material="glass", alpha=0.85)
    b.cyl([ix, 10.4, iz], [16.4, 0.8, 16.4], "#dff6ff", material="glass", alpha=0.8, collide=False)
    b.cone([ix, 13.0, iz], [15.0, 4.6, 15.0], ICE, material="glass", alpha=0.7, collide=False)
    b.add("star", [ix, 16.4, iz], [2.6, 2.6, 0.5], GOLD, material="neon", collide=False)
    # firs and lamps about the garden, drifts, the sleigh's track round it
    for x, z, s in ((100.0, 66.0, 1.5), (110.0, 70.0, 1.2), (116.0, 64.0, 1.6), (117.0, 78.0, 1.3), (96.0, 99.0, 1.1), (118.0, 98.0, 1.4),
                    (54.0, 98.0, 1.0), (74.0, 62.0, 1.0), (80.0, 48.0, 1.3), (68.0, 42.0, 1.1), (74.0, 54.0, 1.2), (64.6, 54.0, 0.9),
                    (110.0, 42.0, 1.4), (104.0, 50.0, 1.1), (116.0, 52.0, 1.5), (100.0, 40.0, 1.0)):
        fir(b, x, 0.0, z, s)
    for x, z in ((14.0, 70.0), (34.0, 72.0), (56.0, 70.0), (54.0, 88.0), (14.0, 98.0), (96.0, 80.0), (99.0, 71.0)):
        lamp_post(b, x, 0.0, z, 8.4, 8.0)
    for x, z, w, d, h in ((57.0, 100.0, 9.0, 3.0, 1.4), (84.0, 99.8, 12.0, 3.4, 1.8), (118.0, 88.0, 5.0, 9.0, 1.6), (66.0, 38.6, 9.0, 4.0, 2.4)):
        bx(b, x - w / 2, x + w / 2, 0.0, h, z - d / 2, z + d / 2, SNOW_COOL)
        bx(b, x - w / 2 + 1.0, x + w / 2 - 1.0, h, h + 0.9, z - d / 2 + 0.6, z + d / 2 - 0.6, SNOW)


def _corners(b: ArenaArea) -> None:
    """Firs, rocks and drifts wherever the plan had nothing to say."""
    for x, y, z, s in ((-64.6, 0.0, 42.0, 1.0), (-66.0, 0.0, 52.0, 1.2), (-92.0, 0.0, 40.0, 1.2), (-100.0, 0.0, 41.0, 1.5), (-114.0, 0.0, 40.0, 1.3),
                       (-118.0, 0.0, 72.0, 1.5), (-112.0, 0.0, 80.0, 1.2), (-119.0, 0.0, 92.0, 1.4), (-104.0, 0.0, 96.0, 1.3), (-94.0, 0.0, 84.0, 1.1),
                       (-96.0, 0.0, 99.0, 1.0), (-112.0, YARD, 30.0, 1.4), (-100.0, YARD, 31.0, 1.1), (-90.6, YARD, 30.0, 1.0), (-118.6, YARD, 27.6, 1.2),
                       (-92.0, YARD, -24.0, 1.3), (-100.0, YARD, -34.0, 1.5), (-90.0, YARD, -42.0, 1.4), (-98.0, YARD, -46.0, 1.2), (76.0, YARD, -28.0, 1.1),
                       (80.4, YARD, -22.0, 0.9), (79.0, YARD, -35.0, 1.2), (102.0, YARD, 22.0, 1.3), (112.0, YARD, 20.0, 1.5), (108.0, YARD, 30.0, 1.2),
                       (119.0, YARD, 28.0, 1.4), (100.0, YARD, -30.0, 1.0), (100.0, YARD, -40.0, 1.3), (110.0, 27.0, -30.0, 1.3), (116.0, 27.0, -38.0, 1.5),
                       (112.0, 38.0, -58.0, 1.4), (118.0, 38.0, -50.0, 1.2), (110.0, 38.0, -68.0, 1.3), (60.0, 50.6, -70.0, 1.4), (84.0, 50.6, -76.0, 1.6),
                       (94.0, 50.6, -66.0, 1.2), (70.0, 50.6, -88.0, 1.5), (-130.0, 23.0, 0.0, 1.5), (-131.0, 23.0, 20.0, 1.3), (-130.0, 36.0, -36.0, 1.6),
                       (130.0, 24.0, 6.0, 1.5), (130.0, 24.0, 24.0, 1.3), (130.0, 41.0, -36.0, 1.6), (130.0, 19.0, 50.0, 1.4), (131.0, 11.5, 84.0, 1.5),
                       (-130.0, 18.0, 50.0, 1.5), (-130.0, 11.0, 84.0, 1.4)):
        fir(b, x, y, z, s)
    for x, y, z, w, h in ((-108.0, 0.0, 88.0, 5.0, 3.4), (-90.0, 0.0, 64.0, 4.0, 2.6), (-64.0, 0.0, 37.6, 5.0, 3.0), (79.0, 0.0, 38.6, 5.0, 3.4),
                          (-94.0, YARD, 26.0, 4.0, 2.4), (106.0, YARD, 17.0, 4.4, 2.8), (98.0, YARD, 33.6, 4.0, 2.2), (75.0, YARD, -17.0, 3.6, 2.4)):
        b.box([x, y + h / 2.0, z], [w, h, w * 0.8], ROCK)
        b.box([x + 0.7, y + h * 0.75, z + 0.52], [w * 0.7, h * 0.5 + 0.8, w * 0.6], ROCK_WARM)
        snow(b, x + 0.7 - w * 0.36, x + 0.7 + w * 0.36, z + 0.52 - w * 0.31, z + 0.52 + w * 0.31, y + h + 0.4, 0.4)


# ================================================================ furniture
def _chair(b: ArenaArea, x: float, z: float, y: float, quarter: int, seat: str = CRANBERRY, wood: str = TIMBER_LIGHT) -> None:
    """An Alpine chair: splayed legs, a board for a back with a heart sawn
    out of it."""
    stamp(b, [B(-0.7, 0.0, 0.0, 0.26, 1.8, 1.5, wood), B(0.7, 0.0, 0.0, 0.26, 1.8, 1.5, wood), B(0.0, 1.8, 0.0, 1.8, 0.26, 1.8, wood),
              B(0.0, 2.06, 0.08, 1.5, 0.18, 1.4, seat),
              B(0.0, 2.06, -0.76, 1.5, 2.2, 0.22, wood, dec="edel_chairback")], x, z, y, quarter)


def _armchair(b: ArenaArea, x: float, z: float, y: float, quarter: int, c: str = CRANBERRY) -> None:
    stamp(b, [B(0.0, 0.0, 0.0, 3.0, 0.4, 2.8, TIMBER_DARK), B(0.0, 0.4, 0.1, 2.2, 1.2, 2.4, c), R(0.0, 1.6, 0.25, 2.1, 0.5, 2.0, c),
              B(-1.3, 0.4, 0.0, 0.5, 2.2, 2.8, c), B(1.3, 0.4, 0.0, 0.5, 2.2, 2.8, c), B(0.0, 0.4, -1.2, 3.0, 4.0, 0.6, c),
              B(0.0, 4.4, -1.2, 3.1, 0.2, 0.7, GOLD)], x, z, y, quarter)


def _round_table(b: ArenaArea, x: float, z: float, y: float, w: float = 4.6, cloth: str = CREAM_PAINT, over: str = CRANBERRY) -> None:
    stamp(b, [C(0.0, 0.0, 0.0, 1.0, TABLE_TOP - 0.1, 1.0, TIMBER_DARK), C(0.0, TABLE_TOP - 1.0, 0.0, w + 0.3, 1.0, w + 0.3, cloth),
              C(0.0, TABLE_TOP, 0.0, w * 0.72, 0.08, w * 0.72, over), C(0.0, TABLE_TOP + 0.08, 0.0, 0.7, 0.16, 0.7, GOLD, m="metal"),
              C(0.0, TABLE_TOP + 0.24, 0.0, 0.3, 1.1, 0.3, CREAM_PAINT), K(0.0, TABLE_TOP + 1.34, 0.0, 0.26, 0.5, 0.26, "#ffb040", m="neon", ghost=True)],
          x, z, y)


def _hearth(b: ArenaArea, face: str, at: float, u: float, y: float, top: float, w: float = 9.0, stone: str = STONE_PALE,
            mantel: str = TIMBER_DARK) -> None:
    """A hearth against the wall face ``face``: a raised slab, stone cheeks,
    a mantel, the breast up to the ceiling, logs and embers (the flames are
    a rig's)."""
    out = 1.0 if face[1] == "-" else -1.0

    def put(u0: float, u1: float, y0: float, y1: float, d0: float, d1: float, c: str, **kw: Any) -> None:
        e0, e1 = sorted((at + out * d0, at + out * d1))
        if face[0] == "x":
            bx(b, e0, e1, y0, y1, u + u0, u + u1, c, **kw)
        else:
            bx(b, u + u0, u + u1, y0, y1, e0, e1, c, **kw)
    h = w / 2.0
    put(-h - 0.6, h + 0.6, y, y + 0.7, 0.0, 5.0, STONE)
    put(-h, -h + 2.0, y + 0.7, y + 6.0, 0.0, 3.2, stone)
    put(h - 2.0, h, y + 0.7, y + 6.0, 0.0, 3.2, stone)
    put(-h - 0.5, h + 0.5, y + 6.0, y + 6.9, 0.0, 3.7, mantel)
    put(-h + 0.8, h - 0.8, y + 6.9, top, 0.0, 2.4, stone)
    put(-h + 2.0, h - 2.0, y + 0.7, y + 6.0, 0.0, 0.3, "#3a2220", collide=False)
    put(-1.9, 1.9, y + 0.7, y + 1.3, 1.1, 1.8, BARK)
    put(-1.5, 1.5, y + 1.3, y + 1.9, 1.3, 2.0, BARK)
    put(-1.7, 1.7, y + 0.7, y + 0.95, 1.8, 2.3, "#ff7a2a", material="neon", collide=False)
    # what stands on the mantel: two candlesticks, a clock
    for du in (-h + 1.2, h - 1.2):
        put(du - 0.2, du + 0.2, y + 6.9, y + 8.5, 1.4, 1.8, BRASS, material="metal")
        put(du - 0.14, du + 0.14, y + 8.5, y + 9.1, 1.46, 1.74, CREAM_PAINT)


def _garland(b: ArenaArea, axis: str, at: float, lo: float, hi: float, y: float, out: float, n: int = 0) -> None:
    """Fir and red ribbon along a rail or a beam, in swags."""
    n = n or max(1, int((hi - lo) // 4.0))
    w = (hi - lo) / n
    for i in range(n):
        for k, (f, drop) in enumerate(((0.18, 0.36), (0.5, 0.74), (0.82, 0.36))):
            u = lo + (i + f) * w
            p = [u, y - drop, at + out * 0.3] if axis == "x" else [at + out * 0.3, y - drop, u]
            s = [w * 0.36, 0.7, 0.5] if axis == "x" else [0.5, 0.7, w * 0.36]
            b.box(p, s, FIRS[k % 3], collide=False)
        u = lo + i * w
        p = [u, y - 0.3, at + out * 0.36] if axis == "x" else [at + out * 0.36, y - 0.3, u]
        b.box(p, [0.7, 0.9, 0.7], CRANBERRY, collide=False)


def _chest(b: ArenaArea, x: float, z: float, y: float, quarter: int, c: str = PINE, w: float = 5.0, h: float = 3.4) -> None:
    """A painted farmhouse chest."""
    stamp(b, [B(0.0, 0.0, 0.0, w, h - 0.3, 2.2, c), B(0.0, h - 0.3, 0.0, w + 0.3, 0.3, 2.5, TIMBER_DARK),
              B(-w * 0.24, 0.5, 1.1, w * 0.4, h - 1.2, 0.08, CREAM_PAINT, dec="edel_bough"),
              B(w * 0.24, 0.5, 1.1, w * 0.4, h - 1.2, 0.08, CREAM_PAINT, dec="edel_bough")], x, z, y, quarter)


def _cupboard(b: ArenaArea, x: float, z: float, y: float, quarter: int, c: str = "#2f6ea8", h: float = 8.6) -> None:
    stamp(b, [B(0.0, 0.0, 0.0, 6.0, h, 2.4, c), B(0.0, h, 0.0, 6.6, 0.6, 2.9, TIMBER_DARK), B(0.0, h + 0.6, -0.2, 4.4, 0.8, 1.8, c),
              B(-1.45, 0.8, 1.2, 2.5, h - 1.6, 0.1, CREAM_PAINT, dec="edel_bough"), B(1.45, 0.8, 1.2, 2.5, h - 1.6, 0.1, CREAM_PAINT, dec="edel_bough"),
              B(0.0, h * 0.5, 1.26, 0.24, 0.9, 0.14, BRASS, m="metal", ghost=True)], x, z, y, quarter)


# ============================================================ the great hall
def _great_hall(b: ArenaArea, w: AlpWalls) -> None:
    inner = (XW + PH, XE - PH, ZH + H, IZ1)
    # ---- its three storeys of paper and panelling
    coat(b, w, inner, G, C1, "#fbeccb", TIMBER, 4.0, "", HONEY, "edel_parquet", 9.0)
    ring = [HALL_VOID]
    coat(b, w, inner, F1, C2, "#f6dcb0", TIMBER, 3.2)
    upper = (inner[0], inner[1], ZH + PH, inner[3])          # (a thinner wall, up there)
    coat(b, w, upper, F2, C3, "#f0d0a0", TIMBER, 3.2, "#e8d0a8")
    floor(b, inner, F1, CRANBERRY, "edel_carpet", 7.0, ring)
    floor(b, upper, F2, CRANBERRY, "edel_carpet", 7.0, ring)
    for y in (C1, C2):
        ceiling_(b, inner, y, "#f0c48c", ring)
        for z in (-6.0, 16.6):                               # (painted beams under the galleries)
            bx(b, inner[0], inner[1], y - 0.7, y - 0.1, z - 0.35, z + 0.35, TIMBER)
        for x in (-14.2, 14.2):
            for z in (-0.4, 5.2, 10.8):
                a, c = sorted((math.copysign(11.2, x), math.copysign(17.2, x)))
                bx(b, a, c, y - 0.7, y - 0.1, z - 0.35, z + 0.35, TIMBER)
    beams(b, (inner[0], inner[1], inner[2], inner[3]), C3 - 0.04, "z", 6.0, TIMBER, 0.9, 0.9)
    rug(b, -4.4, 4.4, 10.4, 18.4, G, CRANBERRY, "edel_carpet")
    rug(b, -16.4, -10.0, 8.6, 17.0, G, PINE, "edel_carpet_green")
    # the arcade between the hall and the stair: caps, keystones, boughs
    for x in (-8.5, 8.5):
        for y0, y1 in ((G, G + 9.6), (F1, F1 + 9.4)):
            bx(b, x - 1.1, x + 1.1, y1 - 1.0, y1, ZH - H - 0.3, ZH + H + 0.3, TIMBER_DARK)
            bx(b, x - 1.05, x + 1.05, y0, y0 + 1.4, ZH - H - 0.2, ZH + H + 0.2, TIMBER_DARK)
    for y in (F1 + 9.4, G + 9.6):
        for a, c in ((-17.2, -9.6), (-7.4, 7.4), (9.6, 17.2)):
            _garland(b, "x", ZH + H, a, c, y + 0.7, 1.0, 1 if c - a < 9 else 2)
    # ---- the tree: planted in the hall, lit to the second gallery
    tx, tz = 0.0, 5.0
    bx(b, tx - 3.4, tx + 3.4, G, G + 2.2, tz - 3.4, tz + 3.4, PINE)
    bx(b, tx - 3.6, tx + 3.6, G + 2.2, G + 2.6, tz - 3.6, tz + 3.6, GOLD)
    for sx, sz, turn in ((0.0, 1.0, 0.0), (0.0, -1.0, math.pi), (1.0, 0.0, math.pi / 2), (-1.0, 0.0, -math.pi / 2)):
        b.box([tx + sx * 3.44, G + 1.1, tz + sz * 3.44], [6.0, 1.7, 0.08], CREAM_PAINT, collide=False, decal="edel_bough", r=[0.0, turn, 0.0])
    b.cyl([tx, G + 6.0, tz], [1.7, 7.0, 1.7], BARK)
    n = 9
    for k in range(n):
        f = k / float(n - 1)
        r = 6.8 * (1.0 - f) ** 0.85 + 1.0
        y = G + 6.4 + k * 2.95
        hh = 5.6 - 1.6 * f
        b.cone([tx, y + hh / 2.0, tz], [r * 2.0, hh, r * 2.0], ("#2f8a5a", "#37996a", "#287a4e")[k % 3], collide=False)
        # tinsel round the skirts of each tier
        b.add("torus", [tx, y + 0.22, tz], [r * 2.34, 0.5, r * 2.34], (GOLD, "#ffe2b0", CRANBERRY)[k % 3], material="metal", collide=False)
        m = max(4, int(r * 1.6))
        for i in range(m):
            a = i * 2.0 * math.pi / m + k * 0.7
            px, pz = tx + math.sin(a) * r * 0.86, tz + math.cos(a) * r * 0.86
            if (i + k) % 3 == 0:
                b.box([px, y + 0.8, pz], [0.24, 0.7, 0.24], CREAM_PAINT, collide=False)
                b.cone([px, y + 1.45, pz], [0.26, 0.6, 0.26], "#ffa838", material="neon", collide=False)
            else:
                b.add("gem", [px, y + 0.25, pz], [1.0, 1.1, 1.0], (CRANBERRY, GOLD, "#e8f0ff", "#3a78d8")[(i * 5 + k) % 4], collide=False)
    b.add("star", [tx, G + 6.4 + n * 2.95 + 2.6, tz], [3.4, 3.4, 0.7], GOLD, material="neon", collide=False)
    # presents round the trunk
    for dx, dz, s, c, rib in ((-2.2, 1.9, 1.7, CRANBERRY, GOLD), (2.0, 2.1, 1.5, "#3a78d8", CREAM_PAINT), (2.3, -1.9, 1.8, GOLD, CRANBERRY),
                              (-2.0, -2.1, 1.4, PINE, GOLD), (0.2, 2.5, 1.2, "#8a4ac8", GOLD)):
        b.box([tx + dx, G + 2.6 + s / 2.0, tz + dz], [s, s, s], c)
        b.box([tx + dx, G + 2.6 + s / 2.0, tz + dz], [s + 0.06, s + 0.06, s * 0.24], rib, collide=False)
        b.box([tx + dx, G + 2.6 + s + 0.2, tz + dz], [s * 0.5, 0.3, s * 0.3], rib, collide=False)
    # ---- the hearth on the west wall, two chairs drawn up to it
    _hearth(b, "x-", inner[0], 14.0, G, C1, 8.4)
    _armchair(b, -12.6, 10.8, G, 2, PINE)
    picture(b, "x-", inner[0] + 2.4, 14.0, G + 8.6, 3.4, 3.0, "edel_founder", GOLD)
    # (Barry's own piece of floor)
    b.box([-11.4, G + 1.3, 14.6], [3.4, 2.6, 5.6], "#ffffff", alpha=0.0)
    # ---- the desk in the corner by the great door: pigeonholes, keys (one
    # hook with nothing on it), a brass bell, the register
    bx(b, 9.0, 10.4, G, G + 3.6, 10.8, 17.2, TIMBER_DARK)
    bx(b, 10.4, 16.0, G, G + 3.6, 10.8, 12.4, TIMBER_DARK)
    bx(b, 8.8, 10.6, G + 3.6, G + 3.95, 10.6, 17.4, HONEY)
    bx(b, 10.6, 16.0, G + 3.6, G + 3.95, 10.6, 12.6, HONEY)
    for z in (12.4, 15.4):
        b.box([8.96, G + 1.8, z], [0.08, 2.6, 2.4], CREAM_PAINT, collide=False, decal="edel_bough", r=[0.0, -math.pi / 2, 0.0])
    bx(b, inner[1] - 1.0, inner[1], G + 0.6, G + 10.4, 12.6, 18.4, TIMBER)
    b.box([inner[1] - 1.06, G + 6.2, 15.5], [0.1, 7.4, 5.2], CREAM_PAINT, collide=False, decal="edel_keys", r=None)["dw"] = 1
    stamp(b, [C(0.0, 0.0, 0.0, 0.9, 0.14, 0.9, TIMBER_DARK), S(0.0, 0.1, 0.0, 0.7, 0.5, 0.7, GOLD, m="metal"), C(0.0, 0.56, 0.0, 0.14, 0.18, 0.14, BRASS)],
          9.7, 16.2, G + 3.95)
    b.box([9.7, G + 4.12, 13.6], [1.5, 0.3, 2.2], "#7a2030")
    b.box([9.7, G + 4.3, 13.6], [1.36, 0.06, 2.0], "#f6ecd6", collide=False, decal="edel_register", r=None)["dw"] = 1
    stamp(b, [C(0.0, 0.0, 0.0, 0.8, 0.2, 0.8, BRASS), C(0.0, 0.2, 0.0, 0.2, 1.2, 0.2, BRASS), K(0.0, 1.3, 0.0, 1.8, 1.1, 1.8, PINE),
              S(0.0, 1.1, 0.0, 0.5, 0.4, 0.5, "#ffc060", m="neon", ghost=True)], 13.4, 11.5, G + 3.95)
    # a luggage trolley loaded for a train that is not running
    stamp(b, [B(0.0, 0.5, 0.0, 5.0, 0.3, 2.6, CRANBERRY), C(-2.3, 0.0, 1.0, 0.7, 0.5, 0.4, IRON), C(2.3, 0.0, 1.0, 0.7, 0.5, 0.4, IRON),
              C(-2.3, 0.0, -1.0, 0.7, 0.5, 0.4, IRON), C(2.3, 0.0, -1.0, 0.7, 0.5, 0.4, IRON), C(-2.3, 0.8, 0.0, 0.24, 5.4, 0.24, BRASS, m="metal"),
              C(2.3, 0.8, 0.0, 0.24, 5.4, 0.24, BRASS, m="metal"), B(0.0, 6.1, 0.0, 4.9, 0.24, 0.24, BRASS, m="metal"),
              B(-0.9, 0.8, 0.0, 2.6, 1.7, 2.0, "#7a4a2a"), B(1.2, 0.8, 0.0, 1.5, 2.5, 2.0, "#2f5a86"), B(-0.9, 2.5, 0.0, 2.2, 1.2, 1.6, CRANBERRY_DARK)],
          -16.0, -2.6, G, 1)
    # ---- the model of the hotel, on its table by the arcade (the lamps on
    # it are a rig's: they go out where the snow is)
    bx(b, 14.3, 17.5, G, G + 2.6, -4.3, 0.3, TIMBER_DARK)
    bx(b, 14.1, 17.6, G + 2.6, G + 2.9, -4.5, 0.4, HONEY)
    b.box([14.25, G + 1.4, -2.0], [4.2, 1.4, 0.08], CREAM_PAINT, collide=False, decal=sign_decal("WHERE THE SNOW IS", CREAM_PAINT, PINE_DARK, 3.0),
          r=[0.0, -math.pi / 2, 0.0])
    # lanterns on the gallery posts, sconces round the walls
    for z in (-7.0, 11.4):
        for sx, face, at in ((-1.0, "x-", inner[0]), (1.0, "x+", inner[1])):
            if z > 0 and sx < 0:
                continue
            sconce(b, face, at + (0.06 if sx < 0 else -0.06), z, G + 7.4)
    for y in (F1, F2):
        for z in (-7.4, 0.6 if y == F1 else 5.4, 15.4):
            sconce(b, "x-", inner[0] + 0.06, z, y + 7.0)
            sconce(b, "x+", inner[1] - 0.06, z, y + 7.0)
        for x in (-14.0, 14.0):
            sconce(b, "z+", inner[3] - 0.06, x, y + 7.0)
    # ---- the galleries: benches, chests, ferns, paintings between the doors
    for x, z, q in ((-15.9, 15.6, 1), (15.9, 11.0, 3)):
        stamp(b, fx.bench(4.4, TIMBER_LIGHT, TIMBER_DARK), x, z, F1, q)
    _chest(b, -8.6, 17.4, F1, 2, "#2f6ea8")
    _chest(b, 8.6, 17.4, F1, 2, PINE)
    _chest(b, 9.0, 17.4, F2, 2, CRANBERRY_DARK)
    _chest(b, -9.0, 17.4, F2, 2, "#2f6ea8")
    for x, y in ((-9.0, F2 + 3.4), (8.6, F1 + 3.4), (-8.6, F1 + 3.4)):
        stamp(b, [C(0.0, 0.0, 0.0, 1.1, 1.0, 1.1, CREAM_PAINT), S(0.0, 0.8, 0.0, 2.0, 1.7, 2.0, "#3a9a4a")], x, 17.4, y)
    picture(b, "x+", inner[1] - 0.06, 6.4, F1 + 6.4, 5.4, 4.0, "edel_horn")
    picture(b, "x-", inner[0] + 0.06, -1.4, F1 + 6.4, 4.4, 3.6, "edel_stag")
    picture(b, "x-", inner[0] + 0.06, 10.6, F2 + 6.4, 5.0, 3.8, "edel_lake")
    picture(b, "x+", inner[1] - 0.06, 0.6, F2 + 6.4, 5.0, 3.8, "edel_portrait_1")
    # fir and ribbon round the galleries' rails
    x0, x1, z0, z1 = HALL_VOID
    for y in (F1, F2):
        _garland(b, "z", x0, z0, z1, y + 1.9, 1.0, 4)
        _garland(b, "z", x1, z0, z1, y + 1.9, -1.0, 4)
        _garland(b, "x", z1, x0, x1, y + 1.9, -1.0, 5)
        _garland(b, "x", z0, x0, x1, y + 1.9, 1.0, 5)


def _stair_hall(b: ArenaArea, w: AlpWalls) -> None:
    inner = (XW + PH, XE - PH, IZ0, ZH - H)
    coat(b, w, inner, G, C2, "#f3dcae", "", 0.0, "#e8d0a8")
    beams(b, inner, C2 - 0.04, "z", 7.0, TIMBER)
    # what the well shows of the cellar's walls is stone already; portraits
    # climb with the stairs, a banner of the four cantons over the window
    for k, (z, y) in enumerate(((-14.0, 25.4), (-18.4, 28.0), (-23.4, 30.4))):
        picture(b, "x-", inner[0] + 0.05, z, y, 3.0, 3.8, "edel_portrait_%d" % (k % 3 + 1))
        picture(b, "x+", inner[1] - 0.05, z, y, 3.0, 3.8, "edel_portrait_%d" % ((k + 1) % 3 + 1))
    for x in (-14.2, 14.2):
        sconce(b, "z-", inner[2] + 0.05, x, LAND_Y + 6.6)
        bx(b, x - 1.7, x + 1.7, LAND_Y + 8.0, LAND_Y + 15.0, IZ0 + 0.06, IZ0 + 0.16, CRANBERRY, collide=False, decal="edel_banner")
    # curtains gathered either side of the great window
    for sx in (-1.0, 1.0):
        a, c = sorted((sx * 10.6, sx * 12.2))
        bx(b, a, c, LAND_Y + 0.1, 37.2, IZ0 + 0.02, IZ0 + 0.7, CRANBERRY)
        a, c = sorted((sx * 10.4, sx * 12.4))
        bx(b, a, c, LAND_Y + 7.4, LAND_Y + 8.0, IZ0 + 0.02, IZ0 + 0.8, GOLD, collide=False)
    bx(b, -12.8, 12.8, 36.9, 37.5, IZ0 + 0.02, IZ0 + 0.9, TIMBER_DARK, collide=False)


# ============================================================== the ballroom
def _ballroom(b: ArenaArea, w: AlpWalls) -> None:
    inner = (IX0, XW - PH, ZB + PH, IZ1)
    ring = [BALL_VOID]
    ivory, rose = "#fff2d8", "#f6cfc4"
    coat(b, w, inner, G, C1, rose, ivory, 3.6, "", HONEY, "edel_ballfloor", 9.2)
    coat(b, w, inner, F1, C2, rose, ivory, 3.2, "#f8e6cc")
    floor(b, inner, F1, "#8a2c44", "edel_carpet", 7.0, ring)
    for x0, x1, z0, z1 in carve(inner, ring):
        bx(b, x0, x1, C1 - 0.04, C1, z0, z1, ivory, collide=False)
    x0, x1, z0, z1 = BALL_VOID
    # gilded columns under the balcony, their capitals like opened flowers
    for x in (x0 - 0.9, (x0 + x1) / 2.0, x1 + 0.9):
        for z in (z0 - 0.9, z1 + 0.9):
            if x == (x0 + x1) / 2.0 and z < 0:
                continue
            b.box([x, G + 0.6, z], [2.0, 1.2, 2.0], GOLD)
            b.cyl([x, G + 5.6, z], [1.4, 9.0, 1.4], ivory)
            b.box([x, C1 - 0.75, z], [2.2, 1.4, 2.2], GOLD)
            b.cyl([x, F1 + 6.8, z], [0.9, 9.2, 0.9], ivory)
            b.box([x, C2 - 0.5, z], [1.8, 1.0, 1.8], GOLD, collide=False)
    # pilasters and mirrors between the windows on the inner walls
    for z in (-8.0, -3.0, 14.0):
        picture(b, "x+", inner[1] - 0.05, z, G + 6.6, 3.2, 5.6, "", GOLD, "#dcecf8")
        sconce(b, "x+", inner[1] - 0.12, z, G + 7.0)
    for x in (-40.6, -33.0, -24.0):
        picture(b, "z-", inner[2] + 0.05, x, G + 6.6 if x > -30 else G + 7.6, 3.2, 5.0, "", GOLD, "#dcecf8")
    for x in (-52.0, -40.0, -33.0, -22.0):
        sconce(b, "z-", inner[2] + 0.06, x, F1 + 7.0)
    for z in (-10.0, 2.0, 12.0):
        sconce(b, "x-", inner[0] + 0.06, z if z != 12.0 else 5.4, F1 + 7.4)
    # ---- the bandstand under the north balcony, its front a painted shell
    bx(b, -44.0, -30.0, G, G + 1.9, inner[2], z0 + 0.4, "#8a2c44")
    bx(b, -44.3, -29.7, G + 1.9, G + 2.1, inner[2], z0 + 0.7, GOLD)
    for i in range(7):
        b.box([-43.0 + i * 2.0, G + 1.0, z0 + 0.46], [1.7, 1.5, 0.1], ivory, collide=False, decal="edel_bough")
    treads(b, "x", -45.9, -44.3, -16.6, -12.4, G, G + 2.1, HONEY, fill=G, rise=1.05)
    # the piano on it, stands, a drum
    stamp(b, [B(0.0, 1.9, 0.0, 5.2, 1.2, 3.6, "#241a20"), B(0.0, 3.1, -0.4, 5.2, 0.16, 2.8, "#2e2228"), B(0.0, 2.3, 1.9, 5.0, 0.3, 0.8, CREAM_PAINT),
              B(-2.2, 0.0, 1.2, 0.4, 1.9, 0.4, "#241a20"), B(2.2, 0.0, 1.2, 0.4, 1.9, 0.4, "#241a20"), B(0.0, 0.0, -1.3, 0.4, 1.9, 0.4, "#241a20")],
          -33.4, -15.0, G + 2.1)
    # ---- the champagne: a tower of glasses on a table in the middle
    cx, cz = -36.75, 1.0
    b.cyl([cx, G + 1.6, cz], [6.4, 3.2, 6.4], ivory)
    b.cyl([cx, G + 3.3, cz], [7.0, 0.24, 7.0], GOLD)
    for k, n in enumerate((16, 12, 8, 5, 1)):
        r = 2.7 - k * 0.62
        y = G + 3.42 + k * 1.25
        for i in range(n):
            a = i * 2.0 * math.pi / n + k * 0.3
            px, pz = (cx + math.sin(a) * r, cz + math.cos(a) * r) if n > 1 else (cx, cz)
            b.cyl([px, y + 0.35, pz], [0.18, 0.7, 0.18], "#fff8e8", material="glass", alpha=0.75, collide=False)
            b.cyl([px, y + 0.95, pz], [1.0, 0.5, 1.0], "#ffe08a", material="glass", alpha=0.72, collide=k < 3)
    # ---- the supper table along the west windows: a swan of ice, jellies,
    # a boar's head with an apple, a mountain of profiteroles
    bx(b, -54.6, -51.6, G, G + 2.9, -5.0, 16.0, ivory)
    bx(b, -54.7, -51.4, G + 2.9, G + 3.1, -5.2, 16.2, CRANBERRY)
    bx(b, -54.5, -51.8, G + 3.1, G + 3.16, -5.0, 16.0, CREAM_PAINT, collide=False)
    y = G + 3.16
    for z, item in ((-3.4, "jelly"), (0.2, "tower"), (4.4, "swan"), (8.6, "boar"), (12.0, "jelly2"), (14.6, "bowl")):
        x = -53.0
        if item.startswith("jelly"):
            c = "#e83a5a" if item == "jelly" else "#4ab84a"
            for k, s in enumerate((1.9, 1.5, 1.0)):
                b.cyl([x, y + 0.35 + k * 0.6, z], [s, 0.62, s], c, material="glass", alpha=0.82)
        elif item == "tower":
            for k in range(5):
                m = 6 - k
                for i in range(m):
                    a = i * 2 * math.pi / m + k
                    r = 0.95 - k * 0.2
                    b.sphere([x + math.sin(a) * r, y + 0.35 + k * 0.55, z + math.cos(a) * r], [0.7, 0.62, 0.7], "#d89a50" if (i + k) % 3 else "#6a3a24",
                             collide=k == 0)
        elif item == "swan":
            b.box([x, y + 0.7, z], [1.4, 1.2, 2.4], ICE, material="glass", alpha=0.85)
            b.box([x, y + 1.9, z + 1.0], [0.4, 2.0, 0.4], ICE, material="glass", alpha=0.85)
            b.box([x, y + 2.8, z + 1.4], [0.5, 0.5, 1.1], ICE, material="glass", alpha=0.9)
        elif item == "boar":
            b.cyl([x, y + 0.08, z], [2.6, 0.16, 2.6], "#c8d0dc", material="metal")
            b.box([x, y + 0.9, z], [1.5, 1.4, 1.7], "#9a5a3a")
            b.box([x + 1.0, y + 0.7, z], [0.7, 0.8, 0.9], "#b87050")
            b.sphere([x + 1.5, y + 0.6, z], [0.5, 0.5, 0.5], "#e8322a", collide=False)
        else:
            b.cyl([x, y + 0.6, z], [2.0, 1.2, 2.0], "#e8f0ff", material="glass", alpha=0.7)
            b.cyl([x, y + 0.7, z], [1.8, 0.9, 1.8], "#ff7a4a", material="glass", alpha=0.8, collide=False)
    # small gilt chairs along the walls, for whoever is not dancing
    for z in (-14.4, -11.6):
        _chair(b, -20.0, z, G, 3, "#8a2c44", GOLD)
    for x in (-33.4, -36.6):
        _chair(b, x, 17.4, G, 2, "#8a2c44", GOLD)
    # the balcony: gilt tables, chairs, opera glasses left on the rail
    for x, z in ((-52.0, -6.0), (-52.0, 7.6), (-21.4, -14.6)):
        _round_table(b, x, z, F1, 2.6, ivory, "#8a2c44")
    for x, z, q in ((-52.2, -9.4, 0), (-52.2, -2.6, 2), (-52.2, 4.2, 0), (-52.2, 11.0, 2), (-21.4, -11.4, 2)):
        _chair(b, x, z, F1, q, "#8a2c44", GOLD)
    _garland(b, "x", z1, x0, x1, F1 + 2.0, -1.0, 6)
    _garland(b, "x", z0, x0, x1, F1 + 2.0, 1.0, 6)
    _garland(b, "z", x0, z0, z1, F1 + 2.0, 1.0, 6)
    _garland(b, "z", x1, z0, z1, F1 + 2.0, -1.0, 6)
    # the ceiling, painted: a ring of gentians and edelweiss round the lustre
    b.box([cx, C2 - 0.07, cz], [18.0, 0.06, 18.0], ivory, collide=False, decal="edel_ceiling", r=None)["dw"] = 1
    for a, c, d, e in ((x0, x1, z0 - 0.1, z0 + 0.3), (x0, x1, z1 - 0.3, z1 + 0.1), (x0 - 0.1, x0 + 0.3, z0 + 0.3, z1 - 0.3), (x1 - 0.3, x1 + 0.1, z0 + 0.3, z1 - 0.3)):
        bx(b, a, c, C2 - 0.5, C2, d, e, GOLD, collide=False)


# =========================================================== the smoking room
def _smoking_room(b: ArenaArea, w: AlpWalls) -> None:
    inner = (IX0, XW - PH, IZ0, ZB - PH)
    coat(b, w, inner, G, C1, "#2f5a48", TIMBER_DARK, 5.0, TIMBER, TIMBER, "planks", 12.0)
    beams(b, inner, C1 - 0.04, "z", 6.0)
    rug(b, -45.0, -31.0, -30.0, -20.6, G, CRANBERRY, "edel_carpet")
    _hearth(b, "z-", inner[2], -38.0, G, C1, 9.4, "#a89ab0")
    # antlers over the mantel, more along the walls, a boar, an eagle
    def antlers(x: float, y: float, z: float, out: float, s: float = 1.0) -> None:
        b.box([x, y, z + out * 0.1], [1.5 * s, 1.9 * s, 0.2], TIMBER_DARK, collide=False)
        b.box([x, y + 0.4 * s, z + out * 0.45], [0.7 * s, 0.7 * s, 0.6], "#f0e4c8", collide=False)
        for sx in (-1.0, 1.0):
            for k, (dx, dy, l, a) in enumerate(((0.7, 1.0, 1.5, 0.9), (1.4, 1.9, 1.5, 0.35), (1.9, 1.7, 1.1, 1.2), (1.1, 2.5, 1.0, 0.5))):
                b.box([x + sx * dx * s, y + dy * s, z + out * 0.45], [0.24 * s, l * s, 0.24], "#e0c8a0", r=[0.0, 0.0, -sx * a], collide=False)
    antlers(-38.0, G + 8.4, inner[2] + 2.4, 1.0, 1.25)
    for x in (-30.4, -20.6):
        antlers(x, G + 8.2, inner[2] + 0.05, 1.0, 0.8)
    for x in (-40.0, -34.0, -28.0, -22.0):
        antlers(x, G + 8.4, inner[3] - 0.05, -1.0, 0.75)
    # deep chairs in a ring, low tables with ashtrays, one cigar still lit
    for x, z, q, c in ((-43.4, -26.4, 1, "#7a3a20"), (-32.6, -26.4, 3, "#7a3a20"), (-41.4, -21.4, 2, CRANBERRY_DARK), (-34.6, -21.4, 2, CRANBERRY_DARK)):
        _armchair(b, x, z, G, q, c)
    stamp(b, [C(0.0, 0.0, 0.0, 0.8, 1.7, 0.8, TIMBER_DARK), C(0.0, 1.7, 0.0, 3.4, 0.24, 3.4, HONEY), C(0.5, 1.94, 0.4, 0.9, 0.2, 0.9, "#c8d0dc", m="metal"),
              B(-0.6, 1.94, -0.5, 1.2, 0.12, 0.8, "#e8dcc0"), C(0.7, 2.1, 0.4, 0.16, 0.12, 0.16, "#ff6a2a", m="neon", ghost=True)], -38.0, -24.4, G)
    # billiards at the far end
    bx(b, -28.6, -20.8, G + 1.9, G + 3.1, -25.6, -21.4, TIMBER)
    bx(b, -28.2, -21.2, G + 3.1, G + 3.2, -25.2, -21.8, "#2a8a52", collide=False)
    for x in (-28.0, -21.4):
        for z in (-25.0, -22.0):
            bx(b, x - 0.4, x + 0.4, G, G + 1.9, z - 0.4, z + 0.4, TIMBER_DARK)
    for dx, dz, c in ((1.0, 0.8, "#f6f0e0"), (3.6, 1.6, CRANBERRY), (4.6, 2.4, "#f6f0e0")):
        b.sphere([-28.2 + dx, G + 3.42, -25.2 + dz], [0.44, 0.44, 0.44], c, collide=False)
    b.box([-24.7, C1 - 1.4, -23.5], [5.6, 0.8, 1.4], PINE, collide=False)
    b.box([-24.7, C1 - 1.84, -23.5], [5.0, 0.12, 1.0], "#ffc470", material="neon", collide=False)
    for dx in (-2.0, 2.0):
        b.box([-24.7 + dx, C1 - 0.5, -23.5], [0.12, 1.0, 0.12], IRON, collide=False)
    # the bar in the corner by the ballroom's door, the map of the slides
    for z in (-20.4,):
        stamp(b, [B(0.0, 0.0, 0.0, 2.2, 3.2, 1.6, TIMBER_DARK), B(0.0, 3.2, 0.0, 2.5, 0.2, 1.9, GOLD), C(-0.5, 3.4, 0.0, 0.5, 1.4, 0.5, "#c87a2a", m="glass", a=0.85),
                  C(0.4, 3.4, 0.2, 0.5, 1.1, 0.5, "#e8f0f8", m="glass", a=0.8)], -52.6, z, G, 2)
    for x in (-52.8, -29.8):
        sconce(b, "z-", inner[2] + 0.06, x, G + 7.0)


# ============================================================ the dining room
def _dining_room(b: ArenaArea, w: AlpWalls) -> None:
    inner = (XE + PH, IX1, ZH + PH, IZ1)
    coat(b, w, inner, G, C1, "#f8dca0", TIMBER_LIGHT, 4.4, TIMBER_LIGHT, HONEY, "edel_parquet", 9.0)
    beams(b, inner, C1 - 0.04, "z", 6.0, TIMBER)
    for x, z in ((25.4, 13.6), (36.8, 11.6), (47.6, 14.2), (25.4, -4.2), (36.8, -4.4), (48.2, -5.0)):
        _round_table(b, x, z, G, 4.4, CREAM_PAINT, (CRANBERRY, PINE, "#2f6ea8")[int(x + z) % 3])
        for a in range(4):
            q = a * math.pi / 2.0
            _chair(b, x + math.sin(q) * 3.7, z + math.cos(q) * 3.7, G, (a + 2) % 4, (PINE, CRANBERRY)[a % 2])
        for a in range(3):
            q = a * 2.1 + 0.4
            stamp(b, [C(0.0, 0.0, 0.0, 1.0, 0.1, 1.0, "#f8f8ff")], x + math.sin(q) * 1.4, z + math.cos(q) * 1.4, G + TABLE_TOP + 0.08)
    # the green tiled stove in the corner, a bench round it
    for y0, y1, d in ((1.4, 5.8, 1.6), (6.3, 9.3, 1.25)):
        wrapped(bx(b, 20.9 - d, 20.9 + d, G + y0, G + y1, 11.5 + 5.5 - d, 11.5 + 5.5 + d, "#2a9a78", decal="edel_stove"))
    for y0, y1, d, c in ((0.0, 1.4, 1.9, STONE), (5.8, 6.3, 1.85, GOLD), (9.3, 9.7, 1.5, GOLD)):
        bx(b, 20.9 - d, 20.9 + d, G + y0, G + y1, 17.0 - d, 17.0 + d - (0.1 if d > 1.8 else 0.0), c)
    bx(b, 22.5, 22.6, G + 2.4, G + 3.8, 16.3, 17.7, "#ff8a3a", material="neon", collide=False)
    _cupboard(b, 36.9, inner[2] + 1.3, G, 0, "#2f6ea8")
    # the long sideboard: cheeses, a Pretzel tree, a ham
    for x in (22.0, 33.0, 42.0, 53.0):
        sconce(b, "z-", inner[2] + 0.07, x if x != 22.0 else 21.0, G + 7.4)
    for z in (-6.8, 14.0):
        sconce(b, "x+", inner[1] - 0.07, z, G + 7.4)
        sconce(b, "x-", inner[0] + 0.07, z, G + 7.4)
    # wheels of candles overhead
    for x, z in ((31.0, 5.0), (43.0, 5.0)):
        b.add("torus", [x, C1 - 3.2, z], [6.4, 0.9, 6.4], TIMBER_DARK, collide=False)
        for k in range(8):
            a = k * math.pi / 4.0
            px, pz = x + math.sin(a) * 2.6, z + math.cos(a) * 2.6
            b.box([px, C1 - 2.75, pz], [0.24, 0.7, 0.24], CREAM_PAINT, collide=False)
            b.cone([px, C1 - 2.15, pz], [0.24, 0.5, 0.24], "#ffa838", material="neon", collide=False)
        for dx, dz in ((-2.4, 0.0), (2.4, 0.0)):
            b.box([x + dx, C1 - 1.7, z + dz], [0.12, 3.4, 0.12], IRON, collide=False)
    # tonight's supper, chalked up by the door
    picture(b, "x-", inner[0] + 0.06, 12.0, G + 7.0, 3.6, 4.4, "edel_menu", TIMBER_DARK)


# ================================================================ the kitchen
def _kitchen(b: ArenaArea, w: AlpWalls) -> None:
    inner = (XE + PH, IX1, IZ0, ZH - PH)
    coat(b, w, inner, G, C1, "#eaf4f0", "#3a9ab8", 4.6, "#f4f0e4", "#f6f0e2", "edel_kitchen", 8.0, moulding=CREAM_PAINT, glow="#ffc890")
    # the range in the middle under its copper hood
    bx(b, 27.4, 38.6, G, G + 3.4, -25.0, -20.6, IRON)
    bx(b, 27.2, 38.8, G + 3.4, G + 3.7, -25.2, -20.4, "#6a6e80")
    for x in (28.9, 32.0, 35.1):
        for z in (-25.04, -20.56):
            b.box([x + 0.9, G + 1.8, z], [2.4, 2.0, 0.1], "#4a4654", collide=False)
            b.box([x + 0.9, G + 1.3, z], [1.5, 0.3, 0.14], "#ff8a3a", material="neon", collide=False)
    bx(b, 27.8, 38.2, C1 - 2.6, C1 - 0.6, -24.6, -21.0, "#d88a5a", material="metal")
    bx(b, 26.8, 39.2, C1 - 3.2, C1 - 2.6, -25.4, -20.2, "#c87a4a", material="metal")
    bx(b, 31.0, 35.0, C1 - 0.6, C1, -23.8, -21.8, "#c87a4a", material="metal")
    for i, x in enumerate((28.6, 30.4, 35.8, 37.6)):
        b.box([x, C1 - 3.7, -20.4], [0.1, 1.0, 0.1], IRON, collide=False)
        b.cyl([x, C1 - 4.4, -20.4], [1.2 + (i % 2) * 0.4, 0.4, 1.2 + (i % 2) * 0.4], "#d88a5a", r=[math.pi / 2, 0.0, 0.0], material="metal", collide=False)
    for x, z, s in ((29.2, -22.0, 1.9), (32.4, -23.8, 1.5), (36.6, -22.2, 2.1)):
        stamp(b, [C(0.0, 0.0, 0.0, s, s * 0.7, s, "#c87a4a", m="metal"), C(0.0, s * 0.7, 0.0, s * 0.9, 0.06, s * 0.9, "#e8c88a", ghost=True)], x, z, G + 3.7)
    # ---- the cake: the hotel itself, in sponge, for midnight
    kx, kz = 45.4, -21.4
    bx(b, kx - 4.2, kx + 4.2, G, G + 2.8, kz - 3.0, kz + 3.0, CREAM_PAINT)
    bx(b, kx - 4.4, kx + 4.4, G + 2.8, G + 3.0, kz - 3.2, kz + 3.2, "#8ab8c8")
    y = G + 3.0
    for (hw, hd, hh, c) in ((3.4, 2.3, 1.5, "#fff0f4"), (3.0, 1.9, 1.3, "#ffd8e0"), (2.6, 1.5, 1.2, "#b87048")):
        bx(b, kx - hw, kx + hw, y, y + hh, kz - hd, kz + hd, c)
        bx(b, kx - hw - 0.12, kx + hw + 0.12, y + hh - 0.26, y + hh + 0.02, kz - hd - 0.12, kz + hd + 0.12, "#ffffff", collide=False)
        n = int(hw * 1.6)
        for i in range(n):
            u = kx - hw + (i + 0.5) * 2 * hw / n
            b.box([u, y + hh * 0.42, kz + hd + 0.05], [0.4, 0.55, 0.1], "#ffb040", material="neon", collide=False)
        y += hh
    b.wedge([kx, y + 0.8, kz + 0.9], [5.6, 1.6, 1.9], "#fff8fa", collide=False)
    b.wedge([kx, y + 0.8, kz - 0.9], [5.6, 1.6, 1.9], "#fff8fa", r=[0.0, math.pi, 0.0], collide=False)
    b.cyl([kx + 3.0, y + 0.4, kz - 1.3], [1.1, 3.0, 1.1], "#ffd8e0")
    b.cone([kx + 3.0, y + 2.8, kz - 1.3], [1.4, 1.8, 1.4], "#4ab88a", collide=False)
    b.sphere([kx - 3.4, G + 3.4, kz + 2.4], [0.8, 0.8, 0.8], "#e8324a", collide=False)
    # counters round the walls, a sink, dressers of blue plates
    for x0, x1, z0, z1 in ((inner[0], 20.8, -30.0, -14.6), (48.6 + 0.0, 54.0, -13.0, inner[3])):
        if z1 - z0 < 1.0:
            continue
        bx(b, x0, x1, G, G + 3.2, z0, z1, "#3a9ab8")
        bx(b, x0, x1 + (0.2 if x0 < 30 else 0.0), G + 3.2, G + 3.5, z0 - 0.1, z1 + 0.1, HONEY)
    bx(b, 29.6, 39.4, G, G + 3.2, inner[2], inner[2] + 2.4, "#3a9ab8")
    bx(b, 29.4, 39.6, G + 3.2, G + 3.5, inner[2], inner[2] + 2.6, HONEY)
    for i, (z, c, h) in enumerate(((-28.4, "#e8c040", 0.8), (-26.2, "#d84a3a", 1.0), (-23.6, "#8ab84a", 0.9), (-20.6, "#f6e8c8", 1.3), (-17.4, "#b87048", 0.9))):
        b.box([19.8, G + 3.5 + h / 2.0, z], [1.1, h, 1.4], c)
    for i in range(3):
        bx(b, inner[0], inner[0] + 0.9, G + 5.6 + i * 1.7, G + 5.8 + i * 1.7, -29.6, -15.0, TIMBER)
        for k in range(8):
            b.cyl([inner[0] + 0.3, G + 6.5 + i * 1.7, -28.6 + k * 1.75], [1.3, 0.12, 1.3], "#f8f8ff" if (i + k) % 2 else "#4a8ad8", r=[0.0, 0.0, math.pi / 2.0],
                  collide=False)
    for i, x in enumerate((31.0, 33.2, 36.0, 38.0)):
        b.cyl([x, G + 4.0, inner[2] + 1.2], [1.2, 1.0, 1.2], ("#e8f0f8", "#d88a5a")[i % 2], material="metal")
    # the dumbwaiter's hatch down to the ice, hams and garlic on hooks
    bx(b, 52.0, IX1, G, G + 9.0, -22.6, -17.4, "#c8d8dc")
    b.box([51.94, G + 4.6, -20.0], [0.1, 4.0, 3.6], "#4a4654", collide=False)
    for a, c in ((-22.0, -21.8), (-18.2, -18.0)):
        bx(b, 51.8, 52.0, G + 2.4, G + 7.0, a, c, IRON, collide=False)
    bx(b, 22.0, 26.4, C1 - 1.0, C1 - 0.8, -13.4, -13.2, IRON, collide=False)
    for x in (22.2, 26.2):
        bx(b, x - 0.06, x + 0.06, C1 - 1.0, C1 - 0.02, -13.36, -13.24, IRON, collide=False)
    for i, (x, h, c) in enumerate(((22.6, 2.4, "#c86a4a"), (23.9, 1.8, "#f0e4c8"), (25.2, 2.6, "#b85a40"), (26.1, 1.6, "#f0e4c8"))):
        bx(b, x - 0.45, x + 0.45, C1 - 1.0 - h, C1 - 1.0, -13.75, -12.85, c, collide=False)
    for x, z in ((24.0, -30.0), (47.0, -29.0), (34.0, -14.4), (47.0, -14.6)):
        stamp(b, fx.pendant(2.6, "#3a9ab8", "#ffd9a0"), x, z, C1)


# ============================================================ upstairs
def _bed(b: ArenaArea, x: float, z: float, y: float, quarter: int, quilt: str, w: float = 6.6, canopy: str = "") -> None:
    """A box bed: a carved head, a feather quilt as high as a drift."""
    parts = [B(0.0, 0.0, 0.0, w, 1.5, 9.4, TIMBER), B(0.0, 0.0, -4.7, w + 0.6, 5.0, 0.6, TIMBER_DARK),
             M("heart", 0.0, 3.6, -4.36, 1.1, 1.1, 0.1, CRANBERRY, ghost=True), B(0.0, 0.0, 4.7, w + 0.4, 2.6, 0.5, TIMBER_DARK),
             B(0.0, 1.5, 0.0, w - 0.4, 0.6, 8.8, CREAM_PAINT), R(0.0, 2.1, 1.0, w - 0.1, 1.3, 6.6, quilt),
             B(0.0, 2.7, 1.0, w * 0.5, 0.74, 3.4, CREAM_PAINT, dec="edel_quilt", wrap=1, ghost=True),
             R(-w * 0.23, 2.1, -3.2, w * 0.4, 0.9, 1.8, CREAM_PAINT), R(w * 0.23, 2.1, -3.2, w * 0.4, 0.9, 1.8, CREAM_PAINT)]
    if canopy:
        for sx in (-1.0, 1.0):
            for sz in (-1.0, 1.0):
                parts.append(B(sx * (w / 2.0 + 0.1), 0.0, sz * 4.6, 0.5, 9.4, 0.5, GOLD))
        parts += [B(0.0, 9.4, 0.0, w + 1.2, 0.8, 10.2, canopy), B(0.0, 10.2, 0.0, w - 0.4, 0.5, 8.6, GOLD),
                  B(0.0, 2.6, -4.36, w - 0.2, 6.8, 0.14, canopy, ghost=True)]
    stamp(b, parts, x, z, y, quarter)


def _washstand(b: ArenaArea, x: float, z: float, y: float, quarter: int) -> None:
    stamp(b, [B(0.0, 0.0, 0.0, 3.0, 2.8, 1.8, CREAM_PAINT), B(0.0, 2.8, 0.0, 3.3, 0.24, 2.1, MARBLE), C(-0.3, 3.04, 0.1, 1.6, 0.6, 1.6, "#d8e8ff"),
              C(0.9, 3.04, -0.3, 0.7, 1.2, 0.7, "#d8e8ff"), B(0.0, 4.2, -0.86, 2.4, 3.0, 0.16, GOLD), B(0.0, 4.4, -0.76, 2.0, 2.6, 0.06, "#dcecf8", ghost=True)],
          x, z, y, quarter)


def _nightstand(b: ArenaArea, x: float, z: float, y: float) -> None:
    stamp(b, [B(0.0, 0.0, 0.0, 1.7, 2.4, 1.7, TIMBER_LIGHT), C(0.0, 2.4, 0.0, 0.7, 0.2, 0.7, BRASS, m="metal"), C(0.0, 2.6, 0.0, 0.2, 0.7, 0.2, BRASS, m="metal"),
              K(0.0, 3.2, 0.0, 1.4, 1.0, 1.4, "#ffc070", m="neon")], x, z, y)


def _bedroom(b: ArenaArea, w: AlpWalls, inner: Rect, y: float, top: float, paper: str, dado: str, carpet: str, number: str,
             plate: Tuple[str, float, float]) -> None:
    """A guest's room: paper, panelling, a carpet, a lamp, its number by the
    door outside."""
    coat(b, w, inner, y, top, paper, dado, 3.4, CREAM, HONEY, "planks", 10.0)
    cx, cz = (inner[0] + inner[1]) / 2.0, (inner[2] + inner[3]) / 2.0
    rug(b, cx - 5.0, cx + 5.0, cz + 0.4, cz + 7.4, y, carpet, "edel_carpet" if carpet == CRANBERRY else "")
    stamp(b, fx.pendant(2.8, carpet, "#ffd9a0"), cx, cz + 2.0, top)
    face, at, u = plate
    picture(b, face, at, u, y + 7.0, 1.5, 1.5, sign_decal(number, CREAM_PAINT, CRANBERRY_DARK, 1.0), GOLD)


def _corridor(b: ArenaArea, w: AlpWalls, sx: float, y: float, top: float, colour: str, runner: str) -> None:
    """The L of a wing's corridor: along from the gallery, up to the tower."""
    a = (XE + PH, IX1, ZH + PH, -3.0 - PH)
    c = (47.0 + PH, IX1, IZ0, ZH + PH)
    for k, r in enumerate((a, c)):
        if sx < 0:
            r = (-r[1], -r[0], r[2], r[3])
        sides = ["x-", "x+", "z-", "z+"]
        if k == 0:
            # the wing's own back wall stops where the corridor turns
            sides.remove("z-")
            lo, hi = (r[0], 47.0 - PH) if sx > 0 else (-47.0 + PH, r[1])
            part = (lo, hi, r[2], r[3])
            coat(b, w, part, y, top, colour, TIMBER, 3.4, sides=("z-",))
        else:
            sides.remove("z+")
        coat(b, w, r, y, top, colour, TIMBER, 3.4, CREAM, HONEY, "planks", 8.0, sides=sides)
    z0, z1 = a[2] + 1.1, a[3] - 1.1
    x0, x1 = (a[0], a[1] - 1.2) if sx > 0 else (-a[1] + 1.2, -a[0])
    bx(b, x0, x1, y + 0.05, y + 0.11, z0, z1, runner, collide=False)
    x0, x1 = (c[0] + 1.2, c[1] - 1.2) if sx > 0 else (-c[1] + 1.2, -c[0] - 1.2)
    bx(b, x0, x1, y + 0.05, y + 0.11, c[2] + 0.6, z0, runner, collide=False)
    for x in (24.4, 38.6, 51.0):
        b.box([sx * x, top - 0.5, -6.5], [1.5, 1.0, 1.5], LAMP, material="neon", collide=False)
    b.box([sx * 51.0, top - 0.5, -22.0], [1.5, 1.0, 1.5], LAMP, material="neon", collide=False)


def _library(b: ArenaArea, w: AlpWalls) -> None:
    inner = (IX0, XW - PH, IZ0, ZB - PH)
    coat(b, w, inner, F1, C2, "#8a2c3c", TIMBER_DARK, 3.4, TIMBER, TIMBER, "planks", 12.0)
    beams(b, inner, C2 - 0.04, "z", 6.0)
    rug(b, -41.0, -27.0, -28.6, -21.6, F1, PINE, "edel_carpet_green")
    # shelves up the walls, a gallery's worth of spines
    for x, z, q, wd in ((-38.3, inner[2] + 0.95, 0, 4.0), (-28.0, inner[2] + 0.95, 0, 3.2), (-19.3, -26.0, 3, 9.0), (-39.6, inner[3] - 0.95, 2, 8.0)):
        stamp(b, fx.bookcase(wd, 9.4, 1.9, TIMBER_DARK, int(x)), x, z, F1, q)
    # the ladder on its rail, a globe, a desk with a letter not finished
    bx(b, -21.1, -20.2, F1 + 8.6, F1 + 8.9, -30.4, -21.6, BRASS, material="metal", collide=False)
    for z in (-24.6, -23.2):
        b.box([-21.0, F1 + 4.4, z], [0.24, 8.9, 0.24], TIMBER_LIGHT)
    for k in range(6):
        b.box([-21.0, F1 + 1.0 + k * 1.35, -23.9], [0.2, 0.2, 1.3], TIMBER_LIGHT, collide=False)
    stamp(b, [C(0.0, 0.0, 0.0, 1.8, 0.3, 1.8, TIMBER_DARK), C(0.0, 0.3, 0.0, 0.4, 1.9, 0.4, TIMBER_DARK), S(0.0, 2.0, 0.0, 2.8, 2.8, 2.8, "#3a8ac8"),
              B(0.4, 2.7, 0.9, 1.3, 0.9, 0.8, "#4a9a4a", ghost=True), B(-0.6, 3.5, 0.5, 0.9, 0.7, 1.0, "#c8a860", ghost=True)], -26.4, -30.4, F1)
    stamp(b, [B(0.0, 2.8, 0.0, 6.0, 0.3, 3.0, TIMBER), B(-2.3, 0.0, 0.0, 1.2, 2.8, 2.6, TIMBER_DARK), B(2.3, 0.0, 0.0, 1.2, 2.8, 2.6, TIMBER_DARK),
              B(0.0, 3.1, 0.3, 3.0, 0.04, 1.9, PINE, ghost=True), B(-0.3, 3.14, 0.3, 1.1, 0.05, 1.5, CREAM_PAINT, ghost=True), C(1.8, 3.1, -0.7, 0.8, 0.2, 0.8, BRASS),
              C(1.8, 3.3, -0.7, 0.16, 1.2, 0.16, BRASS), B(1.8, 4.4, -0.5, 1.5, 0.6, 0.8, "#4ac88a", m="neon")], -34.0, -25.2, F1, 2)
    _chair(b, -34.0, -22.6, F1, 2, PINE)
    for x, z, q in ((-52.4, -23.6, 1), (-46.6, -20.8, 2), (-24.4, -21.0, 3)):
        _armchair(b, x, z, F1, q, PINE if x < -50 else "#7a3a20")
    stamp(b, [C(0.0, 0.0, 0.0, 0.6, 2.2, 0.6, TIMBER_DARK), C(0.0, 2.2, 0.0, 2.2, 0.2, 2.2, TIMBER), B(0.0, 2.4, 0.0, 1.0, 0.5, 1.4, CRANBERRY)], -52.4, -20.2, F1)
    sconce(b, "z-", inner[2] + 0.07, -50.6, F1 + 7.4)
    sconce(b, "z+", inner[3] - 0.07, -33.6, F1 + 7.4)
    sconce(b, "z+", inner[3] - 0.07, -53.0, F1 + 7.4)


def _playroom(b: ArenaArea, w: AlpWalls) -> None:
    """The nursery: a model railway round a papier-mache mountain, a puppet
    theatre, a rocking horse, blocks that have been left saying something."""
    inner = (XE + PH, 47.0 - PH, IZ0, ZH - PH)
    coat(b, w, inner, F1, C2, "#8ad0ea", "#f2c84a", 3.4, "#fff4d8", HONEY, "planks", 10.0, moulding=CRANBERRY)
    rug(b, 21.0, 31.0, -20.4, -12.2, F1, "#4ab86a", "edel_road", CRANBERRY)
    # ---- the railway table (the train is a rig's)
    tx0, tx1, tz0, tz1 = 31.6, 44.0, -30.6, -21.0
    bx(b, tx0, tx1, F1 + 2.2, F1 + 2.7, tz0, tz1, TIMBER_LIGHT)
    for x in (tx0 + 0.6, tx1 - 0.6):
        for z in (tz0 + 0.6, tz1 - 0.6):
            bx(b, x - 0.35, x + 0.35, F1, F1 + 2.2, z - 0.35, z + 0.35, TIMBER_DARK)
    bx(b, tx0 + 0.2, tx1 - 0.2, F1 + 2.7, F1 + 2.8, tz0 + 0.2, tz1 - 0.2, "#eef2ff", collide=False)
    cx, cz = (tx0 + tx1) / 2.0, (tz0 + tz1) / 2.0
    for k, s in enumerate((4.6, 3.4, 2.2, 1.1)):
        bx(b, cx - s, cx + s, F1 + 2.8 + k * 0.9, F1 + 3.7 + k * 0.9, cz - s * 0.62, cz + s * 0.62, (ROCK, ROCK_WARM, "#d8d0e8", SNOW)[k])
    for z in (tz0 + 1.0, tz1 - 1.0):
        bx(b, tx0 + 1.0, tx1 - 1.0, F1 + 2.8, F1 + 2.88, z - 0.35, z + 0.35, "#5a5668", collide=False)
    for x in (tx0 + 1.0, tx1 - 1.0):
        bx(b, x - 0.35, x + 0.35, F1 + 2.8, F1 + 2.87, tz0 + 1.35, tz1 - 1.35, "#5a5668", collide=False)
    for x, z, s in ((tx0 + 2.4, tz0 + 2.2, 0.6), (tx1 - 2.2, tz1 - 2.2, 0.7), (tx0 + 2.2, tz1 - 2.4, 0.5)):
        b.cone([x, F1 + 2.8 + s * 1.2, z], [s * 1.3, s * 2.4, s * 1.3], FIRS[0], collide=False)
    # ---- the puppet theatre against the west wall
    bx(b, inner[0], inner[0] + 2.0, F1, F1 + 3.6, -28.6, -21.4, CRANBERRY)
    for a, c in ((-28.6, -27.6), (-22.4, -21.4)):
        bx(b, inner[0], inner[0] + 2.0, F1 + 3.6, F1 + 9.0, a, c, CRANBERRY)
    bx(b, inner[0], inner[0] + 2.2, F1 + 9.0, F1 + 10.4, -29.0, -21.0, GOLD)
    b.box([inner[0] + 0.14, F1 + 6.3, -25.0], [0.2, 5.4, 5.2], "#2a3a7a", collide=False, decal="edel_night", r=[0.0, math.pi / 2, 0.0])
    b.box([inner[0] + 2.08, F1 + 1.8, -25.0], [6.4, 2.6, 0.12], CREAM_PAINT, collide=False, decal="edel_bough", r=[0.0, math.pi / 2, 0.0])
    # little benches before it, a rocking horse, a drum, a jack out of its box
    for x in (24.4, 27.2):
        bx(b, x - 0.6, x + 0.6, F1, F1 + 1.4, -28.0, -22.4, HONEY)
    stamp(b, [B(0.0, 0.0, 0.7, 0.3, 0.4, 0.3, TIMBER_DARK), B(-0.8, 0.1, 0.0, 0.24, 0.3, 4.6, CRANBERRY), B(0.8, 0.1, 0.0, 0.24, 0.3, 4.6, CRANBERRY),
              B(-0.7, 0.4, 1.2, 0.3, 2.0, 0.3, CREAM_PAINT), B(0.7, 0.4, 1.2, 0.3, 2.0, 0.3, CREAM_PAINT), B(-0.7, 0.4, -1.2, 0.3, 2.0, 0.3, CREAM_PAINT),
              B(0.7, 0.4, -1.2, 0.3, 2.0, 0.3, CREAM_PAINT), B(0.0, 2.3, 0.0, 1.4, 1.4, 3.2, CREAM_PAINT, dec="edel_dapple", wrap=1), B(0.0, 3.4, 1.6, 0.8, 1.6, 0.9, CREAM_PAINT),
              B(0.0, 4.6, 2.1, 0.8, 0.9, 1.6, CREAM_PAINT), B(0.0, 3.7, 0.0, 1.5, 0.3, 1.3, CRANBERRY), B(0.0, 4.0, 1.1, 0.3, 1.6, 0.4, TIMBER_DARK)], 42.4, -14.4, F1, 3)
    for i, (x, z, ch, c) in enumerate(((22.6, -13.6, "W", CRANBERRY), (24.2, -13.4, "H", "#3a78d8"), (25.8, -13.7, "O", PINE))):
        stamp(b, [B(0.0, 0.0, 0.0, 1.4, 1.4, 1.4, c, dec=sign_decal(ch, c, "#ffffff", 1.0), wrap=1)], x, z, F1 + 0.1)
    stamp(b, [C(0.0, 0.0, 0.0, 1.8, 1.4, 1.8, CRANBERRY), C(0.0, 1.4, 0.0, 1.9, 0.2, 1.9, GOLD)], 36.6, -13.0, F1)
    for x, z in ((25.4, -17.0), (38.0, -25.8)):
        stamp(b, fx.pendant(2.6, "#f2c84a", "#ffd9a0"), x, z, C2)


def _rooms_seven_eight(b: ArenaArea, w: AlpWalls) -> None:
    y, top = F1, C2
    # ---- seven: the honeymooners. Hearts; petals; two pairs of skis tied
    # together with ribbon
    inner = (XE + PH, 37.0 - PH, -3.0 + PH, IZ1)
    _bedroom(b, w, inner, y, top, "#ffc9cf", CREAM_PAINT, CRANBERRY, "7", ("z+", -3.0 - PH - 0.06, 29.8))
    _bed(b, 33.0, 2.4, y, 0, CRANBERRY)
    _washstand(b, 19.4, 10.6, y, 1)
    for i in range(16):
        pass
    stamp(b, [C(0.0, 0.0, 0.0, 0.5, TABLE_TOP, 0.5, GOLD), C(0.0, TABLE_TOP, 0.0, 2.6, 0.2, 2.6, CREAM_PAINT), C(0.0, TABLE_TOP + 0.2, 0.0, 1.0, 1.0, 1.0, "#c8d4e4", m="metal"),
              C(0.0, TABLE_TOP + 1.0, 0.0, 0.4, 1.2, 0.4, PINE), C(0.8, TABLE_TOP + 0.2, 0.4, 0.3, 0.7, 0.3, "#ffe08a", m="glass", a=0.8, ghost=True),
              C(-0.8, TABLE_TOP + 0.2, 0.4, 0.3, 0.7, 0.3, "#ffe08a", m="glass", a=0.8, ghost=True)], 34.4, 14.6, y)
    for dx, c in ((0.0, CRANBERRY), (0.6, CRANBERRY), (1.3, "#ff7a9a"), (1.9, "#ff7a9a")):
        b.box([19.0, y + 3.6, 4.0 + dx], [0.3, 7.2, 0.42], c)
    b.box([19.05, y + 4.0, 5.0], [0.5, 0.6, 2.6], CREAM_PAINT, collide=False)
    b.add("heart", [33.0, y + 7.6, -2.55], [3.0, 3.0, 0.2], CRANBERRY, collide=False)
    # ---- eight: the novelist. A typewriter, the last page in it, and all
    # the pages before the last one on the floor
    inner = (37.0 + PH, IX1, -3.0 + PH, IZ1)
    _bedroom(b, w, inner, y, top, "#c9d8a8", TIMBER_LIGHT, PINE, "8", ("z+", -3.0 - PH - 0.06, 44.4))
    _bed(b, 40.9, 2.4, y, 0, "#5a7a3a")
    stamp(b, [B(0.0, 2.7, 0.0, 5.0, 0.3, 2.6, TIMBER), B(-2.0, 0.0, 0.0, 0.6, 2.7, 2.2, TIMBER_DARK), B(2.0, 0.0, 0.0, 0.6, 2.7, 2.2, TIMBER_DARK),
              B(0.0, 3.0, 0.0, 1.7, 0.7, 1.4, "#22222c"), B(0.0, 3.7, -0.3, 1.9, 0.3, 0.5, "#3a3a46"), B(0.0, 4.0, -0.3, 1.2, 1.0, 0.06, CREAM_PAINT, dec="edel_page"),
              B(1.8, 3.0, 0.2, 1.0, 0.9, 1.2, CREAM_PAINT), C(-1.7, 3.0, 0.3, 0.6, 0.6, 0.6, CRANBERRY)], 53.2, 1.6, y, 3)
    _chair(b, 50.4, 1.6, y, 1, PINE)
    for i in range(7):
        a = i * 0.9
        b.sphere([49.0 + math.sin(a) * (1.6 + i * 0.2), y + 0.32, 8.4 + math.cos(a) * 2.6], [0.8, 0.62, 0.8], CREAM_PAINT, collide=False)
    picture(b, "x-", inner[0] + 0.06, 13.2, y + 6.2, 5.0, 3.6, "edel_plot", TIMBER_DARK)
    stamp(b, fx.wardrobe(TIMBER, 4.6, 8.4, 2.4), 39.0, 16.6, y, 1)


def _second_floor(b: ArenaArea, w: AlpWalls) -> None:
    y, top = F2, C3
    # ---- nine: the Contessa. Hats, hat boxes, more hats
    inner = (IX0, -37.0 - PH, -3.0 + PH, IZ1)
    _bedroom(b, w, inner, y, top, "#d8b8e8", CREAM_PAINT, "#7a3a8a", "9", ("z+", -3.0 - PH - 0.06, -44.4))
    _bed(b, -40.9, 2.4, y, 0, "#9a4aa8")
    for i, (x, z, s, c) in enumerate(((-53.4, 1.6, 2.4, CRANBERRY), (-53.6, 1.6, 2.0, "#f2c84a"), (-53.4, 1.7, 1.6, "#4ab8b0"), (-53.2, 14.4, 2.4, "#ff8ab0"),
                                      (-53.3, 14.4, 2.0, "#7a4ac8"))):
        yy = y + (0.0, 1.5, 2.8, 0.0, 1.5)[i]
        b.cyl([x, yy + 0.7, z], [s, 1.4, s], c)
        b.cyl([x, yy + 1.32, z], [s + 0.2, 0.3, s + 0.2], CREAM_PAINT)
    for i, z in enumerate((13.4, 15.2, 17.0)):
        b.box([-37.8, y + 6.4 - (i % 2) * 0.6, z], [0.9, 0.16, 0.16], BRASS, collide=False)
        b.cyl([-38.3, y + 6.6 - (i % 2) * 0.6, z], [1.9, 0.14, 1.9], (CRANBERRY, "#1e1a24", PINE)[i])
        b.cyl([-38.3, y + 7.0 - (i % 2) * 0.6, z], [1.1, 0.8, 1.1], (CRANBERRY, "#1e1a24", PINE)[i])
    _washstand(b, -54.0 + 0.1, 8.0, y, 1)
    # ---- ten: the twins. Everything twice, the wrong way round
    inner = (-37.0 + PH, XW - PH, -3.0 + PH, IZ1)
    _bedroom(b, w, inner, y, top, "#ffdf8a", "#3a8ab8", "#3a8ab8", "10", ("z+", -3.0 - PH - 0.06, -30.0))
    for x, c in ((-34.5, CRANBERRY), (-34.5, "#3a78d8")):
        zz = 2.4 if c == CRANBERRY else 13.6
        _bed(b, x + 1.0, zz, y, 1, c, 4.0)
    _nightstand(b, -35.4, 8.0, y)
    for z in (4.6, 11.4):
        _washstand(b, -19.4, z, y, 3)
    for z, s in ((6.9, 1.0), (9.1, -1.0)):
        stamp(b, [B(0.0, 0.0, 0.0, 1.0, 1.3, 0.7, "#c88a50"), B(0.0, 1.3, 0.05, 1.0, 0.9, 0.8, "#c88a50"), B(-0.35, 2.1, 0.0, 0.3, 0.3, 0.2, "#c88a50"),
                  B(0.35, 2.1, 0.0, 0.3, 0.3, 0.2, "#c88a50"), B(0.0, 1.5, 0.48, 0.5, 0.4, 0.2, CREAM_PAINT)], -19.4, z - s * 0.0 + (0.6 if s > 0 else -0.6), y, 3)
    # ---- twelve: the clockmaker, come to mend the tower. Cuckoo clocks in
    # every stage of undress
    inner = (-36.0 + PH, XW - PH, IZ0, ZH - PH)
    _bedroom(b, w, inner, y, top, "#b8d8c8", TIMBER, "#2f6ea8", "12", ("z-", ZH + PH + 0.06, -26.8))
    _bed(b, -23.4, -26.4, y, 3, "#2f6ea8", 6.0)
    stamp(b, [B(0.0, 2.8, 0.0, 8.0, 0.4, 2.8, HONEY), B(-3.4, 0.0, 0.0, 0.7, 2.8, 2.4, TIMBER_DARK), B(3.4, 0.0, 0.0, 0.7, 2.8, 2.4, TIMBER_DARK),
              M("cog", -2.0, 3.24, 0.2, 1.7, 1.7, 0.2, BRASS, m="metal"), M("cog", 0.4, 3.24, -0.3, 1.2, 1.2, 0.2, GOLD, m="metal"), B(2.4, 3.2, 0.0, 1.6, 1.8, 1.2, TIMBER)],
          -34.0, -22.0, y, 1)
    for i, (z, h) in enumerate(((-29.6, 7.4), (-26.6, 8.2), (-23.4, 7.0), (-20.4, 8.0), (-17.4, 7.4))):
        b.box([-35.5, y + h, z], [0.8, 2.0, 1.6], (TIMBER, TIMBER_DARK, HONEY)[i % 3], collide=False)
        b.wedge([-35.5, y + h + 1.4, z + 0.55], [0.9, 0.8, 1.1], PINE, collide=False)
        b.wedge([-35.5, y + h + 1.4, z - 0.55], [0.9, 0.8, 1.1], PINE, r=[0.0, math.pi, 0.0], collide=False)
        b.box([-35.06, y + h - 0.1, z], [0.1, 1.0, 1.0], CREAM_PAINT, collide=False, decal="edel_dial", r=None)["dw"] = 1
        for dz in (-0.35, 0.35):
            b.box([-35.3, y + h - 1.9 - (i % 2) * 0.5, z + dz], [0.06, 1.9, 0.06], IRON, collide=False)
            b.box([-35.3, y + h - 3.0 - (i % 2) * 0.5, z + dz], [0.24, 0.6, 0.24], TIMBER_DARK, collide=False)
    # ---- thirteen: the door is bricked up, and there is a light under it
    x0, x1 = -44.0, -38.6
    z = ZH + PH
    bx(b, x0, x1, y, y + 8.4, z, z + 0.12, "#a85a48", collide=False, decal="bricks")
    for a, c, y0, y1 in ((x0 - 0.5, x0, y, y + 8.9), (x1, x1 + 0.5, y, y + 8.9), (x0, x1, y + 8.4, y + 8.9)):
        bx(b, a, c, y0, y1, z, z + 0.15, TIMBER_DARK, collide=False)
    bx(b, x0, x1, y + 0.05, y + 0.3, z + 0.02, z + 0.16, "#ffcf6a", material="neon", collide=False)
    bx(b, x0 + 0.3, x1 - 0.3, y + 0.12, y + 0.14, z + 0.2, z + 2.8, "#ffcf6a", material="neon", alpha=0.35, collide=False)
    picture(b, "z-", ZH + PH + 0.06, -36.9, y + 7.0, 1.5, 1.5, sign_decal("13", CREAM_PAINT, CRANBERRY_DARK, 1.0), GOLD)
    # what is behind it, if you find the way in: a table laid for two, and
    # a wall of photographs joined with red thread
    inner = (-47.0 + PH, -36.0 - PH, IZ0, ZH - PH)
    coat(b, w, inner, y, top, "#6a4a5a", TIMBER_DARK, 3.4, "#8a6a7a", TIMBER_DARK, "planks", 9.0)
    b.box([inner[1] - 0.09, y + 5.6, -20.6], [9.0, 6.0, 0.14], "#c8a878", collide=False, decal="edel_threads", r=[0.0, -math.pi / 2, 0.0])
    _round_table(b, -41.8, -13.4, y, 3.2, "#e8dcc0", "#8a2c44")
    _chair(b, -44.8, -13.4, y, 1, "#8a2c44", GOLD)
    _chair(b, -38.8, -13.4, y, 3, "#8a2c44", GOLD)
    # the boards that were over its window, and are not any more
    for x_, h_, a_ in ((-43.2, 9.2, 0.0), (-40.4, 5.0, 0.3)):
        b.box([x_, y + h_ - 1.0, Z0 - 0.12], [2.6 if a_ else 6.6, 0.9, 0.2], TIMBER_LIGHT, r=[0.0, 0.0, a_], collide=False)
    stamp(b, [C(0.0, 0.0, 0.0, 0.8, 0.16, 0.8, BRASS), B(0.0, 0.16, 0.0, 1.9, 1.2, 1.9, TIMBER), M("horn", 0.5, 1.4, 0.4, 1.8, 2.0, 1.8, GOLD)], -45.4, -24.0, y + 2.4)
    bx(b, -46.7, -44.4, y, y + 2.4, -25.2, -22.8, TIMBER_DARK)
    for (x, z_) in ((-37.6, -12.0), (-45.8, -20.0), (-37.4, -29.4)):
        stamp(b, [C(0.0, 0.0, 0.0, 0.7, 0.14, 0.7, BRASS), C(0.0, 0.14, 0.0, 0.3, 1.2, 0.3, CREAM_PAINT), K(0.0, 1.34, 0.0, 0.3, 0.6, 0.3, "#ffa838", m="neon")], x, z_, y)
    # ---- fourteen: the painter. The mountain on an easel, somebody small
    # and dark on it who was not there yesterday
    inner = (XE + PH, 37.0 - PH, -3.0 + PH, IZ1)
    _bedroom(b, w, inner, y, top, "#a8d8f0", CREAM_PAINT, "#e8783a", "14", ("z+", -3.0 - PH - 0.06, 29.8))
    _bed(b, 33.0, 2.4, y, 0, "#e8783a")
    stamp(b, [B(-1.6, 0.0, 0.0, 0.24, 6.4, 0.24, HONEY), B(1.6, 0.0, 0.0, 0.24, 6.4, 0.24, HONEY), B(0.0, 0.0, -1.4, 0.24, 6.0, 0.24, HONEY), B(0.0, 2.2, 0.2, 4.0, 0.24, 0.6, HONEY),
              B(0.0, 2.5, 0.16, 4.4, 3.6, 0.2, CREAM_PAINT, dec="edel_easel")], 33.6, 13.8, y, 3)
    for i, (x, z, c) in enumerate(((19.0, 4.0, "#e8b0a0"), (19.0, 8.6, "#8ab8e8"), (19.0, 13.2, "#f2d08a"))):
        b.box([x, y + 2.2, z], [0.3, 3.2, 3.6], c, decal=("edel_lake", "edel_stag", "edel_horn")[i], r=None)["dw"] = 1
    for i in range(5):
        b.cyl([31.0 + (i % 3) * 0.7, y + 0.14, 11.2 + i * 0.6], [0.6, 0.06, 0.6], (CRANBERRY, "#3a78d8", "#f2c84a", PINE, "#ffffff")[i], collide=False)
    # ---- fifteen: the mountaineer, who has pitched a tent on the carpet
    inner = (37.0 + PH, IX1, -3.0 + PH, IZ1)
    _bedroom(b, w, inner, y, top, "#c8d0e8", TIMBER, "#5a6a9a", "15", ("z+", -3.0 - PH - 0.06, 44.4))
    b.wedge([42.6, y + 2.6, 4.9], [8.4, 5.2, 3.6], "#e88a3a")
    b.wedge([42.6, y + 2.6, 1.3], [8.4, 5.2, 3.6], "#d87a2a", r=[0.0, math.pi, 0.0])
    b.box([46.9, y + 1.7, 3.1], [0.1, 3.4, 2.4], "#3a2220", collide=False)
    b.box([46.96, y + 0.4, 3.1], [0.1, 0.6, 1.4], "#ffcf6a", material="neon", collide=False)
    b.box([40.0, y + 0.7, 13.0], [2.4, 1.4, 1.8], CRANBERRY)
    b.box([40.0, y + 1.7, 13.0], [2.0, 0.6, 1.4], "#5a6a9a")
    for i, z in enumerate((-1.6, -0.6)):
        b.box([54.3, y + 4.4, 13.0 + i * 1.6], [0.3, 4.6, 0.3], HONEY, collide=False)
        b.box([54.3, y + 6.7, 13.0 + i * 1.6], [0.3, 0.34, 2.0], "#c8d0dc", material="metal", collide=False)
    b.add("torus", [54.2, y + 6.2, 2.0], [2.6, 0.7, 2.6], "#f2c84a", r=[0.0, 0.0, math.pi / 2], collide=False)
    _washstand(b, 38.6, 9.6, y, 1)
    # ---- the Royal Suite
    inner = (XE + PH, 47.0 - PH, IZ0, ZH - PH)
    coat(b, w, inner, y, top, "#f2d68a", "#8a2c44", 3.4, "#fff0d0", "#7a2a40", "", 10.0, moulding=GOLD)
    rug(b, 21.0, 43.0, -29.0, -15.0, y, "#8a2c44", "edel_carpet")
    _bed(b, 24.0, -26.6, y, 0, "#d8a040", 8.0, "#8a2c44")
    for x in (18.9, 30.0):
        _nightstand(b, x + (0.6 if x < 20 else 0.0), -30.8, y)
    stamp(b, fx.sofa("#8a2c44", 8.0, 3.4), 40.4, -13.2, y, 2)
    stamp(b, [C(0.0, 0.0, 0.0, 1.4, 3.2, 1.4, MARBLE), B(0.0, 3.2, 0.0, 2.2, 0.6, 2.2, "#8a2c44"), C(0.0, 3.8, 0.0, 1.5, 0.5, 1.5, GOLD, m="metal"),
              B(0.0, 4.3, 0.0, 0.24, 0.6, 0.24, GOLD, m="metal"), B(0.6, 4.3, 0.0, 0.24, 0.4, 0.24, GOLD, m="metal"), B(-0.6, 4.3, 0.0, 0.24, 0.4, 0.24, GOLD, m="metal"),
              B(0.0, 0.0, 0.0, 2.8, 0.4, 2.8, GOLD)], 37.4, -17.6, y)
    stamp(b, [B(0.0, 0.5, 0.0, 3.6, 0.4, 7.0, CREAM_PAINT), B(-1.7, 0.9, 0.0, 0.4, 2.2, 7.0, CREAM_PAINT), B(1.7, 0.9, 0.0, 0.4, 2.2, 7.0, CREAM_PAINT),
              B(0.0, 0.9, -3.4, 3.0, 2.6, 0.4, CREAM_PAINT), B(0.0, 0.9, 3.4, 3.0, 2.2, 0.4, CREAM_PAINT), B(0.0, 1.6, 0.0, 2.98, 0.9, 6.38, "#e8f8ff", ghost=True),
              B(-1.3, 0.0, -2.8, 0.5, 0.5, 0.5, GOLD), B(1.3, 0.0, -2.8, 0.5, 0.5, 0.5, GOLD), B(-1.3, 0.0, 2.8, 0.5, 0.5, 0.5, GOLD), B(1.3, 0.0, 2.8, 0.5, 0.5, 0.5, GOLD)],
          43.6, -28.4, y, 0)
    for i in range(3):
        bx(b, 38.4 + i * 0.02, 38.7 + i * 0.02, y, y + 7.0, -32.6 + i * 2.6, -30.1 + i * 2.6, ("#d8a040", "#e8c070")[i % 2])
    hang = [C(0.0, -3.0, 0.0, 0.16, 3.0, 0.16, BRASS, ghost=True), C(0.0, -3.4, 0.0, 4.0, 0.3, 4.0, GOLD, m="metal", ghost=True)]
    for k in range(6):
        a = k * math.pi / 3.0
        hang += [C(math.cos(a) * 1.8, -3.1, math.sin(a) * 1.8, 0.24, 0.6, 0.24, CREAM_PAINT, ghost=True),
                 K(math.cos(a) * 1.8, -2.5, math.sin(a) * 1.8, 0.24, 0.45, 0.24, "#ffa838", m="neon", ghost=True)]
    stamp(b, hang, 32.0, -22.0, top)
    picture(b, "x+", inner[1] - 0.06, -14.6, y + 6.4, 4.0, 3.4, "edel_portrait_3")
    picture(b, "z-", ZH + PH + 0.06, 26.6, y + 7.0, 3.6, 1.2, sign_decal("ROYAL SUITE", CREAM_PAINT, CRANBERRY_DARK, 3.0), GOLD)
    _alpine_club(b, w)


def _alpine_club(b: ArenaArea, w: AlpWalls) -> None:
    """The Alpine Club's room over the grand stair: the mountain in relief
    on a table, every route up it in red, the ones nobody came back from in
    black; ropes, axes, a barometer that has given up."""
    y, top = F2, C3
    inner = (XW + PH, XE - PH, IZ0, ZH - PH)
    coat(b, w, inner, y, top, "#d8c4a0", TIMBER_DARK, 4.0, TIMBER_LIGHT, TIMBER, "planks", 12.0)
    beams(b, inner, top - 0.04, "x", 7.0, TIMBER_DARK)
    rug(b, -9.0, 9.0, -26.0, -14.6, y, "#2f6ea8", "")
    bx(b, -5.6, 5.6, y, y + 2.4, -24.4, -17.0, TIMBER_DARK)
    bx(b, -6.0, 6.0, y + 2.4, y + 2.8, -24.8, -16.6, HONEY)
    for k in range(8):
        f = k / 8.0
        hw, hd = 5.4 * (1.0 - f) ** 1.1 + 0.4, 3.7 * (1.0 - f) ** 1.1 + 0.3
        ox = -1.2 * f
        bx(b, ox - hw, ox + hw, y + 2.8 + k * 0.62, y + 3.42 + k * 0.62, -20.7 - hd, -20.7 + hd, (ROCK, ROCK_WARM, "#e8e0f4", SNOW)[min(3, k // 2)])
    for i, (x, z, yy) in enumerate(((3.6, -17.4, 3.44), (2.8, -17.9, 4.06), (2.2, -18.2, 4.68), (1.2, -18.6, 5.3), (0.6, -19.0, 5.9), (0.0, -19.4, 6.5), (-0.6, -19.9, 7.1))):
        b.box([x, y + yy + 0.1, z], [0.36, 0.3, 0.36], CRANBERRY, collide=False)
    b.box([-1.2, y + 8.5, -20.7], [0.1, 1.4, 0.1], IRON, collide=False)
    b.box([-0.8, y + 8.9, -20.7], [0.8, 0.5, 0.06], CRANBERRY, collide=False)
    # coils of rope and crossed axes on the walls, snowshoes, photographs
    for z in (-28.6, -13.4):
        for sx, face in ((-1.0, "x-"), (1.0, "x+")):
            x = sx * (17.7 - 0.24)
            b.add("torus", [x, y + 6.8, z], [2.6, 0.9, 2.6], "#f2d08a" if sx < 0 else CRANBERRY, r=[0.0, 0.0, math.pi / 2], collide=False)
    for sx in (-1.0, 1.0):
        x = sx * 17.55
        for s in (-1.0, 1.0):
            b.box([x, y + 7.0, -21.0], [0.2, 5.4, 0.3], HONEY, r=[s * 0.6, 0.0, 0.0], collide=False)
        picture(b, "x-" if sx < 0 else "x+", sx * 17.65, -24.8 if sx < 0 else -17.2, y + 7.2, 3.6, 2.8, "edel_rope" if sx < 0 else "edel_slides", TIMBER_DARK)
    for x in (-10.4, 10.4, 5.2, -5.2):
        z = -30.9
        if abs(x) > 6:
            _armchair(b, x, -30.6 + 0.6, y, 0, "#7a3a20" if x > 0 else PINE)
    for x, z, q in ((-13.6, -21.0, 1), (13.6, -21.0, 3)):
        stamp(b, fx.bench(5.0, HONEY, TIMBER_DARK), x, z, y, q)
    picture(b, "z+", inner[3] - 0.06, -11.4, y + 6.4, 5.0, 3.6, "edel_barometer", TIMBER_DARK)
    picture(b, "z+", inner[3] - 0.06, 11.4, y + 6.4, 5.0, 3.6, "edel_sign_danger", TIMBER_DARK)
    for x in (-5.2, 5.2):
        sconce(b, "z-", inner[2] + 0.06, x, y + 6.6)


# ================================================================ the attic
def _attic(b: ArenaArea, w: AlpWalls, rng: random.Random) -> None:
    y = AT
    # the partitions, up to the slope, their doors
    for x in (XW, XE):
        n = 14
        step = (IZ1 - IZ0) / n
        for i in range(n):
            za, zb = IZ0 + i * step, IZ0 + (i + 1) * step
            h = EAVE + min(abs(Z0 - za) if za < RIDGE_Z else abs(Z1 - zb), abs(Z0 - zb) if zb < RIDGE_Z else abs(Z1 - za)) * PITCH - 0.4
            lo = y
            if -12.4 < (za + zb) / 2.0 < -4.6:
                lo = y + DOOR
            bx(b, x - PH, x + PH, lo, h, za, zb, TIMBER if i % 2 else "#7c4828")
    floor(b, (IX0, XW - PH, IZ0, IZ1), y, TIMBER_LIGHT, "planks", 12.0, [TRUNK])
    floor(b, (XW + PH, XE - PH, IZ0, IZ1), y, TIMBER_LIGHT, "planks", 12.0)
    floor(b, (XE + PH, IX1, IZ0, IZ1), y, HONEY, "planks", 12.0)
    # tie beams overhead, lanterns on them
    for x in (-46.0, -33.0, -8.0, 8.0, 33.0, 46.0):
        bx(b, x - 0.6, x + 0.6, y + 14.0, y + 15.2, -23.4, 9.4, TIMBER_DARK, collide=False)
        b.box([x, y + 12.7, -7.0], [1.0, 1.5, 1.0], LAMP, material="neon", collide=False)
        b.box([x, y + 13.7, -7.0], [0.16, 0.6, 0.16], IRON, collide=False)
    # ---- the trunk room: what forty winters of guests left behind them
    down: List[Tuple[float, float]] = []
    for i in range(20):
        x = rng.uniform(-53.0, -21.0)
        z = rng.choice((rng.uniform(-31.0, -27.0), rng.uniform(9.0, 17.0), rng.uniform(9.0, 17.0)))
        if z < -20 and x < -47.0:
            z = 14.0
        ww, hh, dd = rng.uniform(3.0, 5.0), rng.uniform(1.8, 3.0), rng.uniform(2.0, 2.8)
        if any(abs(x - q[0]) < 4.8 and abs(z - q[1]) < 2.9 for q in down):
            continue
        down.append((x, z))
        c = rng.choice(("#7a4a2a", CRANBERRY_DARK, "#2f5a86", PINE_DARK, "#8a6a3a", "#5a3a5a"))
        bx(b, x - ww / 2, x + ww / 2, y, y + hh, z - dd / 2, z + dd / 2, c)
        for f in (-0.36, 0.36):
            bx(b, x + f * ww - 0.16, x + f * ww + 0.16, y - 0.01, y + hh + 0.05, z - dd / 2 - 0.05, z + dd / 2 + 0.05, BRASS, collide=False)
        if i % 3 == 0:
            b.box([x, y + hh * 0.55, z + dd / 2 + 0.03], [1.3, 1.0, 0.05], CREAM_PAINT, collide=False, decal="edel_label")
    # the wardrobe trunk stood open over the hole: walls, and no bottom
    x0, x1, z0, z1 = TRUNK
    bx(b, x0 - 0.7, x0, y, y + 7.6, z0 - 0.7, z1 + 0.7, CRANBERRY_DARK)
    bx(b, x0, x1, y, y + 7.6, z0 - 0.7, z0, CRANBERRY_DARK)
    bx(b, x0, x1, y, y + 7.6, z1, z1 + 0.7, CRANBERRY_DARK)
    b.box([x0 + 0.05, y + 4.4, (z0 + z1) / 2.0], [0.1, 4.4, 5.0], "#f0d8b0", collide=False, decal="edel_label", r=None)["dw"] = 1
    b.box([x1 + 3.0, y + 0.8, z1 + 2.4], [2.4, 1.6, 1.8], "#7a4a2a")
    # a dressmaker's dummy, a sledge, a cello case, a stuffed owl
    stamp(b, [C(0.0, 0.0, 0.0, 1.6, 0.3, 1.6, TIMBER_DARK), C(0.0, 0.3, 0.0, 0.3, 2.2, 0.3, TIMBER_DARK), C(0.0, 2.4, 0.0, 1.8, 0.9, 1.4, CREAM_PAINT), C(0.0, 3.3, 0.0, 1.3, 0.7, 1.0, CREAM_PAINT),
              C(0.0, 4.0, 0.0, 1.9, 1.3, 1.3, CREAM_PAINT), C(0.0, 5.3, 0.0, 0.5, 0.5, 0.5, CREAM_PAINT)], -23.6, -20.6, y)
    stamp(b, [B(0.0, 0.0, 0.0, 2.4, 6.0, 1.3, "#2a2230"), B(0.0, 6.0, 0.0, 1.0, 2.0, 0.9, "#2a2230")], -20.0, -27.6, y, 3)
    bx(b, -36.4, -31.0, y + 1.0, y + 1.4, 3.0, 5.6, CRANBERRY)
    for z in (3.2, 5.4):
        bx(b, -37.0, -30.4, y, y + 1.0, z - 0.12, z + 0.12, IRON)
    # ---- the carillon loft: the drum with its pins, bells in a row, the
    # frames the dancers ride out on (the works turn: a rig)
    bx(b, -7.0, 7.0, y, y + 1.2, 4.0, 11.0, TIMBER_DARK)
    for x in (-6.4, 6.4):
        bx(b, x - 0.5, x + 0.5, y + 1.2, y + 7.6, 6.4, 8.6, TIMBER)
    bx(b, -7.4, 7.4, y + 9.2, y + 9.9, 12.4, 13.2, TIMBER_DARK)
    for x in (-7.0, 7.0):
        bx(b, x - 0.4, x + 0.4, y, y + 9.2, 12.4, 13.2, TIMBER_DARK)
    for i in range(7):
        s = 2.2 - i * 0.2
        b.add("bell", [-5.4 + i * 1.8, y + 9.2 - s / 2.0 + 0.02, 12.8], [s, s, s], GOLD, collide=False, material="metal")
    stamp(b, [B(0.0, 0.0, 0.0, 4.0, 2.8, 2.0, TIMBER), B(0.0, 2.8, 0.0, 4.3, 0.3, 2.3, HONEY), C(-1.2, 3.1, 0.0, 0.8, 1.4, 0.8, "#c8c0b0"), M("cog", 0.8, 3.14, 0.0, 1.4, 1.4, 0.2, BRASS, m="metal")],
          -13.4, 14.6, y, 2)
    stamp(b, fx.bench(5.0, TIMBER_LIGHT, TIMBER_DARK), 12.6, -28.6, y, 0)
    # ---- the maids' dormitory: six iron beds, six pegs, one that is not
    # made and is still warm
    for i in range(6):
        x = 24.0 + (i % 3) * 10.6
        z = -26.6 if i < 3 else 12.6
        _bed(b, x, z, y, 0 if i < 3 else 2, ("#5a8ab8", CRANBERRY, "#5a8ab8", PINE, "#5a8ab8", CRANBERRY)[i], 4.4)
        _nightstand(b, x + 3.6, -31.0 if i < 3 else 17.0, y)
    for x in (30.0, 42.0):
        bx(b, x - 3.0, x + 3.0, y, y + 0.1, -10.4, -3.6, "#5a8ab8", collide=False)
    bx(b, 34.0, 38.0, y, y + 2.8, -8.6, -5.4, HONEY)
    for x, z, q in ((32.4, -7.0, 1), (39.6, -7.0, 3)):
        _chair(b, x, z, y, q, "#5a8ab8")


def _lookout(b: ArenaArea) -> None:
    y = LOOK
    # the floor round the stairhead: the flight arrives by the west side
    bx(b, X1 + 1.2, 61.4, y - 0.8, y, -25.6, -21.2, STONE_PALE)
    bx(b, 63.4, 68.8, y - 0.8, y, -25.6, -21.2, STONE_PALE)
    bx(b, 61.4, 63.4, y - 0.8, y, -25.6, -21.2, STONE_PALE)
    rail(b, "x", -25.8, 63.5, 68.8, y, TIMBER_LIGHT, panel=2.7)


def _towers(b: ArenaArea, w: AlpWalls) -> None:
    """Inside the two stair towers: lime-wash, and something to look at on
    the way up -- a print to every landing."""
    for sx, floors, c in ((-1.0, (L0, G, F1, F2, AT), "#fbe8c8"), (1.0, (L0, G, F1, F2, AT), "#d8e4ec")):
        lo, hi = (-68.8, X0) if sx < 0 else (X1, 68.8)
        top = 60.4 if sx < 0 else LOOK - 1.0
        interior(b, (lo, hi, IZ0, -21.2), 0.02, top, c, w.holes_for((lo, hi, IZ0, -21.2), 0.02, top),
                 sides=("x-", "z-", "z+") if sx < 0 else ("x+", "z-", "z+"))
        if sx < 0:
            bx(b, lo, hi, 60.4, 61.0, IZ0, -21.2, TIMBER)
        for k, y in enumerate(floors):
            face = "x-" if sx < 0 else "x+"
            if y + 11.0 >= top:
                continue
            picture(b, face, sx * (68.8 - 0.06), -27.0, y + 12.0 if y + 14.0 < top else y + 9.0, 3.0, 2.4,
                    ("edel_horn", "edel_stag", "edel_lake", "edel_rope", "edel_portrait_1")[k], TIMBER_DARK)


# ============================================================ underneath
def _lining(b: ArenaArea, area: Rect, y0: float, y1: float, dado: str, wall: str, h: float = 4.0, sides: Sequence[str] = ("x-", "x+", "z-", "z+"),
            holes: Optional[Dict[str, List]] = None) -> None:
    """Lime-wash over a coloured dado, for a passage cut in the rock."""
    interior(b, area, y0, y0 + h, dado, holes or {}, sides=sides)
    interior(b, area, y0 + h, y1, wall, holes or {}, sides=sides)


def _barrel(b: ArenaArea, x: float, y: float, z: float, r: float, length: float, axis: str, c: str = TIMBER_LIGHT) -> None:
    """A cask lying on its side (its body is the block of it that is under
    the staves)."""
    turn = [0.0, 0.0, math.pi / 2.0] if axis == "x" else [math.pi / 2.0, 0.0, 0.0]
    b.cyl([x, y + r, z], [r * 2.0, length, r * 2.0], c, r=turn, collide=False)
    for f in (-0.36, 0.36):
        p = [x + f * length, y + r, z] if axis == "x" else [x, y + r, z + f * length]
        b.cyl(p, [r * 2.0 + 0.16, length * 0.07, r * 2.0 + 0.16], IRON, r=turn, collide=False)
    s = [length - 0.02, r * 1.86, r * 1.7] if axis == "x" else [r * 1.7, r * 1.86, length - 0.02]
    b.box([x, y + r * 0.95, z], s, c)


def _vaults(b: ArenaArea, xs: Sequence[float], zs: Sequence[float], top: float, c: str = STONE, cap: str = STONE_PALE) -> None:
    for x in xs:
        for z in zs:
            b.box([x, 0.6, z], [2.6, 1.2, 2.6], cap)
            b.box([x, (1.2 + top - 1.6) / 2.0, z], [1.7, top - 2.8, 1.7], c)
            b.box([x, top - 0.8, z], [2.8, 1.6, 2.8], cap)


def _cellars(b: ArenaArea, w: AlpWalls, rng: random.Random) -> None:
    # ---- the wine cellar
    inner = (IX0, -19.0 - H, IZ0, IZ1)
    coat(b, w, inner, L0, C0, "#c8b8c0", "#8a6a70", 3.6, "#b8a8b4", "#8a7a8c", "edel_flags", 9.0, moulding=TIMBER)
    _vaults(b, (-44.0, -31.0), (-15.0, 0.0, 13.0), C0)
    for z in (-15.0, 0.0, 13.0):
        bx(b, inner[0], inner[1], C0 - 0.9, C0, z - 0.7, z + 0.7, STONE_PALE, collide=False)
    # the great tuns along the west wall, carved ends, taps
    for i, z in enumerate((-18.6, -9.4, 5.6, 14.4)):
        _barrel(b, -50.8, 0.5, z, 3.4, 7.4, "x", HONEY if i % 2 else TIMBER_LIGHT)
        b.box([-47.04, 3.9, z], [0.1, 4.2, 4.2], TIMBER, collide=False, decal="edel_tun", r=None)["dw"] = 1
        b.box([-46.9, 2.1, z], [0.9, 0.3, 0.3], BRASS, material="metal", collide=False)
        bx(b, -53.4, -48.2, 0.0, 0.5, z - 2.2, z + 2.2, TIMBER_DARK)
    # racks of bottles, back to back down the middle; one bay stands empty
    for x, z0, z1 in ((-37.5, -13.0, -2.2), (-37.5, 2.2, 11.4)):
        bx(b, x - 1.0, x + 1.0, 0.0, 7.6, z0, z1, TIMBER_DARK)
        n = max(1, int(round((z1 - z0) / 3.4)))
        for i in range(n):
            for s in (-1.0, 1.0):
                bx(b, x + s * 1.0 - 0.06, x + s * 1.0 + 0.06, 0.4, 7.2, z0 + 0.3 + (z1 - z0 - 0.6) * i / n, z0 + 0.3 + (z1 - z0 - 0.6) * (i + 1) / n, HONEY,
                   collide=False, decal="edel_bottles")["dw"] = 1
    # little casks stacked by the door, a table for tasting, a candle in a
    # bottle, the great year in a niche with a chain across it
    for x, z, yy in ((-23.0, -14.6, 0.0), (-23.0, -11.4, 0.0), (-23.0, -13.0, 2.5), (-27.0, 16.6, 0.0), (-23.6, 16.6, 0.0), (-25.3, 16.6, 2.5)):
        _barrel(b, x, yy, z, 1.35, 3.0, "x" if z < 0 else "z", TIMBER_LIGHT)
    stamp(b, [C(0.0, 0.0, 0.0, 2.2, 2.9, 2.2, TIMBER_LIGHT), C(0.0, 2.9, 0.0, 3.6, 0.24, 3.6, HONEY), C(0.3, 3.14, 0.2, 0.5, 1.2, 0.5, PINE), K(0.3, 4.34, 0.2, 0.26, 0.5, 0.26, "#ffa838", m="neon"),
              C(-0.8, 3.14, -0.3, 0.4, 0.7, 0.4, "#f0d8e0", m="glass", a=0.7, ghost=True)], -25.0, -3.0, L0)
    for dx in (-2.8, 2.8):
        stamp(b, [C(0.0, 0.0, 0.0, 1.5, 2.0, 1.5, TIMBER)], -25.0 + dx, -3.0, L0)
    bx(b, -34.0, -29.0, 0.0, 6.4, IZ0, IZ0 + 1.4, STONE_PALE)
    b.box([-31.5, 4.0, IZ0 + 1.44], [3.4, 3.6, 0.1], "#2a1a20", collide=False)
    b.box([-31.5, 4.0, IZ0 + 1.5], [0.7, 2.4, 0.3], PINE, collide=False)
    b.box([-31.5, 1.6, IZ0 + 1.5], [4.4, 1.0, 0.1], GOLD, collide=False, decal=sign_decal("1793 - NEVER OPEN", GOLD, "#3a1a1a", 4.4))
    for x, z in ((-44.0, -24.0), (-25.0, -20.0), (-25.0, 6.0), (-42.0, 6.5), (-44.0, -7.5)):
        stamp(b, fx.pendant(3.4, IRON, "#ffc470"), x, z, C0)
    # ---- the staff hall: the furnace that heats it all, the long table,
    # the bell-board, boots to be blacked
    inner = (-19.0 + H, 19.0 - H, -8.0 + H, IZ1)
    coat(b, w, inner, L0, C0, "#f0e4d0", "#3a7a6a", 4.2, "#d8ccc0", "#a8705a", "tiles", 8.0, moulding=TIMBER_DARK)
    bx(b, -17.6, -10.4, 0.0, 9.0, 11.2, 18.2, "#4a4458")
    bx(b, -17.9, -10.1, 9.0, 9.8, 10.9, 18.4, "#5e586e")
    for zz in (13.0, 16.0):
        b.cyl([-14.0, 11.4, zz], [2.0, 3.4, 2.0], "#5e586e", material="metal")
    b.box([-10.34, 3.2, 14.7], [0.14, 3.0, 3.4], "#ff8a3a", material="neon", collide=False)
    for dz in (-1.2, -0.4, 0.4, 1.2):
        b.box([-10.22, 3.2, 14.7 + dz], [0.14, 3.0, 0.16], IRON, collide=False)
    b.box([-10.3, 6.9, 14.7], [0.16, 1.5, 3.6], BRASS, material="metal", collide=False, decal="edel_gauge", r=None)["dw"] = 1
    for z, y in ((-4.6, 11.0), (-2.6, 11.4)):
        b.cyl([0.0, y, z], [0.9, 36.4, 0.9], "#c87a4a" if y < 11.2 else "#b8c0cc", r=[0.0, 0.0, math.pi / 2.0], material="metal", collide=False)
    for x, w_ in ((-8.0, 2.4), (-6.2, 1.8)):
        b.box([x, 0.6, 16.8], [w_, 1.2, 2.6], "#2a2632")
    bx(b, 8.0, 14.0, 2.5, 2.8, -3.6, 13.6, TIMBER_LIGHT)
    for x in (8.6, 13.4):
        for z in (-3.0, 5.0, 13.0):
            bx(b, x - 0.3, x + 0.3, 0.0, 2.5, z - 0.3, z + 0.3, TIMBER)
    for x in (6.6, 15.4):
        bx(b, x - 0.7, x + 0.7, 0.0, 1.6, -3.0, 13.0, TIMBER)
    for i in range(6):
        b.cyl([11.0 + (0.9 if i % 2 else -0.9), 2.86, -1.6 + i * 2.8], [1.2, 0.12, 1.2], "#e8eef8")
        b.cyl([11.0 - (0.9 if i % 2 else -0.9), 3.1, -1.6 + i * 2.8], [0.6, 0.6, 0.6], CREAM_PAINT)
    b.cyl([11.0, 3.4, 5.6], [2.2, 1.2, 2.2], "#c87a4a", material="metal")
    b.box([9.4, 8.0, inner[2] + 0.12], [9.6, 3.4, 0.24], TIMBER_DARK, collide=False, decal="edel_bells")
    for i in range(7):
        stamp(b, [B(0.0, 0.0, 0.2, 0.7, 0.45, 1.4, "#2a2028"), B(0.0, 0.45, -0.2, 0.6, 1.0, 0.7, "#2a2028")], -16.8 + i * 1.1, -6.6, L0)
    for x, z in ((0.0, 0.0), (0.0, 12.0), (-12.6, 3.0)):
        stamp(b, fx.pendant(3.0, "#3a7a6a", "#ffc470"), x, z, C0)
    # ---- the laundry: coppers, a mangle, sheets hung to dry in rows
    inner = (19.0 + H, IX1, IZ0, -7.0 - H)
    coat(b, w, inner, L0, C0, "#e4f0f8", "#4a9ac8", 4.2, "#d8e4f0", "#e8f0f4", "tiles", 8.0, moulding=CREAM_PAINT)
    for i, x in enumerate((25.0, 31.4)):
        b.cyl([x, 2.0, -30.0], [5.0, 4.0, 4.6], "#c87a4a", material="metal")
        b.cyl([x, 4.1, -30.0], [4.4, 0.24, 4.0], "#f4faff")
        b.box([x, 0.5, -27.4], [1.6, 0.8, 0.5], "#ff8a3a", material="neon")
    stamp(b, [B(0.0, 0.0, 0.0, 5.0, 2.6, 1.8, PINE), C(0.0, 2.6, 0.0, 0.1, 0.1, 0.1, IRON), B(0.0, 2.6, 0.0, 4.6, 1.0, 1.0, CREAM_PAINT), B(0.0, 3.8, 0.0, 4.6, 1.0, 1.0, CREAM_PAINT),
              B(-2.4, 2.6, 0.0, 0.4, 3.0, 1.4, PINE), B(2.4, 2.6, 0.0, 0.4, 3.0, 1.4, PINE)], 39.4, -30.8, L0)
    for z, xs in ((-22.4, ((27.0, 3.4), (31.6, 3.6), (36.4, 3.4), (41.6, 3.8))), (-17.6, ((25.0, 3.6), (30.0, 3.4), (39.0, 3.6), (44.0, 3.4)))):
        for x in (22.6, 47.0):
            bx(b, x - 0.25, x + 0.25, 0.0, 9.4, z - 0.25, z + 0.25, TIMBER)
        bx(b, 22.6, 47.0, 9.1, 9.24, z - 0.07, z + 0.07, CREAM_PAINT)
        for i, (x, wd) in enumerate(xs):
            bx(b, x - wd / 2, x + wd / 2, 1.0 + (i % 2) * 0.5, 9.1, z - 0.06, z + 0.06, ("#fbfcff", "#f0f4ff", "#ffe6ec")[i % 3], alpha=0.97, collide=False)
    for x, z in ((49.6, -12.0), (52.4, -12.4), (50.8, -14.6)):
        stamp(b, [B(0.0, 0.0, 0.0, 2.4, 1.8, 2.0, "#e0b878"), R(0.0, 1.8, 0.0, 2.0, 0.8, 1.6, "#fbfcff")], x, z, L0)
    bx(b, 20.0, 23.4, 0.0, 3.0, -15.0, -9.0, "#4a9ac8")
    bx(b, 19.9, 23.6, 3.0, 3.3, -15.2, -8.8, CREAM_PAINT)
    for z in (-13.6, -10.6):
        b.box([21.6, 3.7, z], [2.2, 0.8, 1.8], "#fbfcff")
    for x, z in ((29.0, -26.0), (46.0, -25.0), (35.0, -11.4)):
        stamp(b, fx.pendant(3.0, "#4a9ac8", "#ffe0b0"), x, z, C0)
    # ---- the cheese cellar: wheels to the roof, a trolley of them, one
    # big enough to need its own arch
    inner = (19.0 + H, IX1, -7.0 + H, IZ1)
    coat(b, w, inner, L0, C0, "#e8d4b0", "#8a6a4a", 3.6, "#d0bc9c", "#9a8078", "edel_flags", 9.0, moulding=TIMBER_DARK)
    _vaults(b, (37.0,), (6.0,), C0, "#b8a088", "#d0bca0")
    for x0, x1, z0, z1 in ((22.0, 34.0, 15.6, 18.4), (40.0, 53.0, 15.6, 18.4), (41.6, 53.0, -6.4, -4.2), (21.0, 32.4, -6.4, -4.2)):
        for k in range(4):
            yy = 0.4 + k * 2.5
            bx(b, x0, x1, yy, yy + 0.3, z0, z1, TIMBER)
            n = int((x1 - x0) / 2.3)
            for i in range(n):
                if rng.random() < 0.12:
                    continue
                xx = x0 + 1.2 + i * (x1 - x0 - 0.4) / n
                b.cyl([xx, yy + 0.8, (z0 + z1) / 2.0], [2.0, 1.0, min(2.0, z1 - z0 - 0.2)], rng.choice(("#f2c860", "#e8b04a", "#d89a3a", "#f6dc90", "#c8503a")), collide=k == 0)
        for x in (x0, x1):
            bx(b, x - 0.2, x + 0.2, 0.0, 9.6, z0, z1, TIMBER_DARK)
    b.cyl([29.0, 3.4, 6.0], [6.0, 1.8, 6.0], "#f2c860", r=[0.0, 0.0, math.pi / 2.0], collide=False)
    bx(b, 28.1, 29.9, 0.4, 6.2, 3.4, 8.6, "#f2c860")
    bx(b, 27.6, 30.4, 0.0, 1.0, 2.8, 9.2, TIMBER_DARK)
    for (dy, dz) in ((4.6, 1.0), (2.6, -1.2), (3.4, 1.8), (4.8, -1.0)):
        b.cyl([29.93, dy, 6.0 + dz], [0.9, 0.1, 0.9], "#c89a3a", r=[0.0, 0.0, math.pi / 2.0], collide=False)
    stamp(b, [B(0.0, 0.6, 0.0, 4.4, 0.3, 2.6, TIMBER_LIGHT), C(-0.9, 0.9, 0.0, 2.0, 1.0, 2.0, "#e8b04a"), C(-0.9, 1.9, 0.0, 2.0, 1.0, 2.0, "#f6dc90"), C(1.2, 0.9, 0.0, 2.0, 1.0, 2.0, "#d89a3a"),
              B(-1.8, 0.0, 0.9, 0.6, 0.6, 0.3, IRON), B(1.8, 0.0, 0.9, 0.6, 0.6, 0.3, IRON), B(-1.8, 0.0, -0.9, 0.6, 0.6, 0.3, IRON), B(1.8, 0.0, -0.9, 0.6, 0.6, 0.3, IRON)], 45.0, 10.4, L0)
    for x, z in ((26.0, 11.6), (46.0, 5.4), (30.0, 0.0), (46.0, -0.6)):
        stamp(b, fx.pendant(3.0, "#8a6a4a", "#ffc470"), x, z, C0)


def _baths(b: ArenaArea, w: AlpWalls) -> None:
    """The thermal baths: down the marble stair to a hall cut in the rock,
    where the mountain's own hot water comes in through a lion's mouth."""
    # ---- the vestibule round the foot of the stair: cabins with striped
    # curtains, towels, a weighing machine that flatters
    inner = (-19.0 + H, 19.0 - H, IZ0, -8.0 - H)
    coat(b, w, inner, L0, C0, "#d4f2ee", "#2a9aa8", 4.6, "#e8f8f4", "#e8f4f0", "edel_majolica", 7.0, [(-9.0, 9.0, WELL[2], WELL[3])],
         [(-9.0, 9.0, WELL[2], WELL[3])], moulding=GOLD)
    for sx in (-1.0, 1.0):
        for k, z in enumerate((-11.6, -15.6)):
            x = sx * 11.4
            a, c = sorted((sx * 9.1, sx * 13.6))
            if k == 0:
                bx(b, a, c, 0.0, 8.0, z + 1.9, z + 2.1, CREAM_PAINT)
            bx(b, a, c, 0.0, 8.0, z - 2.1, z - 1.9, CREAM_PAINT)
            bx(b, a, c, 8.0, 8.4, z - 2.1, z + (2.1 if k == 0 else 1.9), "#2a9aa8")
            for i in range(6):
                bx(b, sx * 13.6 - 0.05, sx * 13.6 + 0.05, 1.0, 7.6, z - 1.8 + i * 0.6, z - 1.2 + i * 0.6, "#ff8a7a" if i % 2 else CREAM_PAINT, alpha=0.97, collide=False)
            b.box([x - sx * 2.0, 0.8, z], [1.6, 1.6, 3.4], HONEY)
    for sx in (-1.0, 1.0):
        sconce(b, "x-" if sx < 0 else "x+", sx * (18.4 - 0.06), -30.0, 7.4, "#aef0ff")
        stamp(b, [C(0.0, 0.0, 0.0, 1.8, 2.2, 1.8, MARBLE), S(0.0, 2.0, 0.0, 3.0, 2.6, 3.0, "#3a9a4a")], sx * 12.0, -31.0, L0)
    # ---- the hall itself
    x0, x1, z0, z1 = -20.0, 20.0, -60.0, Z0
    top, deck, water = 12.0, 1.3, 0.95
    _lining(b, (x0, x1, z0, z1), 0.0, top, "#2a9aa8", "#c8ecec", 7.0, ("x-", "x+", "z-", "z+"), {"z+": [(-8.0, 8.0, -1.0, 11.0)]})
    pool = (-13.0, 13.0, -56.0, -40.0)
    for a, c, d, e in carve((x0, x1, z0, z1 - 2.4), [pool]):
        bx(b, a, c, 0.0, deck, d, e, MARBLE)
        floor(b, (a, c, d, e), deck, "#e8f4f0", "edel_majolica", 7.0)
    bx(b, x0, x1, 0.0, 0.65, z1 - 2.4, z1 - 1.2, MARBLE)
    bx(b, x0, x1, 0.0, 0.05, z1 - 1.2, z1, "#d8ecec", collide=False)
    # the pool: a step round it under the water, a flower in mosaic on its
    # floor, light coming up through it
    px0, px1, pz0, pz1 = pool
    for a, c, d, e in ((px0, px1, pz0, pz0 + 1.6), (px0, px1, pz1 - 1.6, pz1), (px0, px0 + 1.6, pz0 + 1.6, pz1 - 1.6), (px1 - 1.6, px1, pz0 + 1.6, pz1 - 1.6)):
        bx(b, a, c, 0.0, 0.62, d, e, "#7adcd8")
    bx(b, px0 + 1.6, px1 - 1.6, 0.0, 0.1, pz0 + 1.6, pz1 - 1.6, "#4ad8dc", material="neon", collide=False)
    b.box([0.0, 0.14, -48.0], [9.6, 0.06, 9.6], "#f8fffc", collide=False, decal="edel_mosaic", r=None)["dw"] = 1
    bx(b, px0, px1, water - 0.06, water, pz0, pz1, TURQUOISE, material="glass", alpha=0.42, collide=False)
    # columns down each side, majolica, gilt caps; benches of warm stone
    for sx in (-1.0, 1.0):
        for z in (-57.6, -50.8, -45.0, -38.2):
            x = sx * 15.0
            b.box([x, deck + 0.5, z], [2.0, 1.0, 2.0], GOLD)
            b.cyl([x, deck + 5.2, z], [1.5, 8.6, 1.5], "#2a9aa8")
            b.box([x, top - 0.6, z], [2.2, 1.2, 2.2], GOLD)
        bx(b, sx * 18.0 - 1.4, sx * 18.0 + 1.4, deck, deck + 1.5, -54.0, -42.0, "#7adcd8")
        for z in (-47.9,):
            sconce(b, "x-" if sx < 0 else "x+", sx * 19.94, z, deck + 6.4, "#ffe0a0")
        for z in (-56.6, -39.4):
            sconce(b, "x-" if sx < 0 else "x+", sx * 19.94, z, deck + 6.4, "#ffe0a0")
        for k in range(3):
            b.box([sx * 18.0, deck + 1.72, -52.0 + k * 1.0], [1.6, 0.44, 0.8], (CREAM_PAINT, "#ff8a7a", CREAM_PAINT)[k])
    # the back wall is the mountain, and the lion the water comes from
    for i in range(9):
        x = x0 + 2.2 + i * 4.45
        h = 4.6 + (i * 37 % 5) * 1.2
        if abs(x) < 4.5:
            continue
        b.box([x, h / 2.0 + deck, z0 + 0.9], [4.3, h, 1.8 + (i % 3) * 0.5], ROCK if i % 2 else ROCK_WARM)
    bx(b, -4.6, 4.6, deck, top, z0, z0 + 1.4, STONE_PALE)
    b.box([0.0, 7.4, z0 + 1.9], [3.4, 3.4, 1.0], GOLD, material="metal")
    b.box([0.0, 7.2, z0 + 2.7], [1.9, 1.7, 0.9], GOLD, material="metal")
    b.box([0.0, 6.5, z0 + 3.0], [1.1, 0.5, 0.8], "#5a3a1a")
    for dx in (-0.8, 0.8):
        b.box([dx, 8.1, z0 + 2.45], [0.4, 0.4, 0.2], "#2ab4b8", material="neon", collide=False)
    for k in range(8):
        a = k * math.pi / 4.0
        b.box([math.sin(a) * 2.2, 7.4 + math.cos(a) * 2.2, z0 + 1.7], [1.1, 1.1, 0.5], "#d89a30", r=[0.0, 0.0, -a], collide=False)
    bx(b, -2.6, 2.6, deck, deck + 0.9, z0 + 1.4, -56.0, "#7adcd8")


def _ways_under(b: ArenaArea) -> None:
    """The cellar gate's passage, the staff's tunnel to the chapel, and the
    ice way off it."""
    # ---- the passage out to the fountain court
    area = (-5.0, 5.0, Z1, 36.0)
    _lining(b, area, 0.0, 12.0, "#8a6a70", "#e0d0cc", 4.0, ("x-", "x+"))
    floor(b, (-5.0, 5.0, Z1 - T, 36.0), 0.0, "#a898a8", "edel_flags", 8.0)
    for z in (24.0, 31.0):
        bx(b, -4.95, -4.2, 0.0, 12.0, z - 0.6, z + 0.6, STONE_PALE)
        bx(b, 4.2, 4.95, 0.0, 12.0, z - 0.6, z + 0.6, STONE_PALE)
        bx(b, -4.2, 4.2, 10.9, 12.0, z - 0.55, z + 0.55, STONE_PALE, collide=False)
        b.box([0.0, 10.2, z], [1.0, 1.4, 1.0], LAMP, material="neon", collide=False)
    # ---- the tunnel
    x0, x1, z0, z1 = X1, 100.0, 2.0, 10.0
    _lining(b, (x0, x1, z0, z1), 0.0, 12.0, "#3a7a6a", "#f0e8dc", 4.4, ("z-", "z+"), {"z-": [(88.0, 96.0, -1.0, 13.0)]})
    floor(b, (x0, x1, z0, z1), 0.0, "#b89a8a", "tiles", 8.0)
    for i in range(5):
        x = 60.0 + i * 9.0
        if x > 86.0:
            continue
        for z, s in ((z0, 1.0), (z1, -1.0)):
            a, c = sorted((z, z + s * 0.7))
            bx(b, x - 0.6, x + 0.6, 0.0, 12.0, a, c, STONE_PALE)
        bx(b, x - 0.55, x + 0.55, 11.0, 12.0, z0 + 0.7, z1 - 0.7, STONE_PALE, collide=False)
        b.box([x, 10.3, 6.0], [1.0, 1.4, 1.0], LAMP, material="neon", collide=False)
    b.box([92.0, 11.4, 6.0], [1.0, 1.2, 1.0], LAMP, material="neon", collide=False)
    # pipes, a trolley of clean napkins, the finger-boards
    for y, c in ((9.4, "#c87a4a"), (8.4, "#b8c0cc")):
        b.cyl([72.0, y, z1 - 0.5], [0.7, 31.6, 0.7], c, r=[0.0, 0.0, math.pi / 2.0], material="metal", collide=False)
    stamp(b, [B(0.0, 0.6, 0.0, 4.4, 0.3, 2.0, IRON), B(0.0, 3.0, 0.0, 4.4, 0.3, 2.0, IRON), B(-2.0, 0.0, 0.0, 0.3, 4.6, 1.8, IRON), B(2.0, 0.0, 0.0, 0.3, 4.6, 1.8, IRON),
              B(-0.6, 0.9, 0.0, 2.0, 0.9, 1.6, CREAM_PAINT), B(0.5, 3.3, 0.0, 2.2, 0.7, 1.6, CREAM_PAINT)], 66.0, 8.4, L0)
    b.box([78.0, 7.4, z0 + 0.06], [7.6, 1.6, 0.12], PINE_DARK, collide=False, decal=sign_decal("CHAPEL - ICE CAVE", PINE_DARK, "#ffe9b0", 4.7))
    b.box([59.0 + 4.6, 7.4, z0 + 0.06], [5.4, 1.6, 0.12], CREAM_PAINT, collide=False, decal=sign_decal("STAFF ONLY", CREAM_PAINT, CRANBERRY_DARK, 3.4))
    # ---- the ice way: brick to begin with, then the glacier takes over
    x0, x1, z0, z1 = 88.0, 96.0, -58.0, 2.0
    _lining(b, (x0, x1, -18.0, z1), 0.0, 12.0, "#3a7a6a", "#f0e8dc", 4.4, ("x-", "x+"))
    floor(b, (x0, x1, -18.0, z1), 0.0, "#b89a8a", "tiles", 8.0)
    bx(b, x0, x1, 0.0, 0.05, z0, -18.0, "#cfeaf8", collide=False)
    for i in range(10):
        z = -20.0 - i * 4.0
        c = (ICE, "#8ed8fa", "#c8f0ff")[i % 3]
        for x, s in ((x0, 1.0), (x1, -1.0)):
            d = 0.5 + (i * 7 % 3) * 0.25
            a, e = sorted((x, x + s * d))
            bx(b, a, e, 0.0, 12.0, z - 1.95, z + 1.95, c, material="glass", alpha=0.7)
        if i % 2 == 0:
            b.box([(x0 + x1) / 2.0, 11.7, z], [6.4, 0.6, 1.6], "#8ed8fa", material="glass", alpha=0.6, collide=False)
            b.box([x0 + 1.5, 0.5, z + 1.0], [0.8, 1.0, 0.8], "#4ac8ff", material="neon")
            b.cyl([x0 + 3.0, 0.1, z + 1.0], [7.0, 0.04, 7.0], "#4ac8ff", material="neon", alpha=0.2, collide=False)
    for z in (-4.0, -14.0):
        b.box([92.0, 11.2, z], [1.0, 1.6, 1.0], LAMP, material="neon", collide=False)


# ================================================================ the snow
# the openings an avalanche can fill: (key, what it is called, the way the
# wall runs, where it stands, from, to, foot, head, the side the snow is on)
PLUGS: List[Tuple[str, str, str, float, float, float, float, float, float]] = [
    ("ball", "the ballroom doors", "z", XW, 1.0, 9.0, G, G + 9.8, -1.0),
    ("dining", "the dining-room doors", "z", XE, 1.0, 9.0, G, G + 9.8, 1.0),
    ("front", "the front door", "x", Z1 - H, -5.0, 5.0, G, G + 9.8, 1.0),
    ("winter", "the winter-garden door", "z", X1 - H, 1.0, 9.0, G, G + 9.8, 1.0),
    ("yard", "the kitchen's back door", "x", Z0 + H, 40.6, 46.6, G, G + DOOR, -1.0),
    ("arch_w", "the veranda's west arch", "z", -20.0, 20.7, 26.9, F1, F1 + 9.0, 1.0),
    ("arch_e", "the veranda's east arch", "z", 20.0, 20.7, 26.9, F1, F1 + 9.0, 1.0),
    ("bridge", "the bridge to the lodge", "x", Z0 + H, -46.0, -40.0, F1, F1 + DOOR, -1.0),
    ("east", "the east corridor", "z", XE, -9.4, -3.8, F1, F1 + DOOR, 1.0),
    ("west", "the west corridor", "z", XW, -9.4, -3.8, F2, F2 + DOOR, -1.0),
    ("gate", "the cellar gate", "x", 34.6, -5.0, 5.0, L0, 12.0, 1.0),
    ("grotto", "the mouth of the grotto", "x", -59.0, 68.0, 77.0, YARD, 25.0, 1.0),
]


def _plugs(b: ArenaArea) -> None:
    rng = random.Random(28)
    for key, label, axis, at, a, c, y0, y1, side in PLUGS:
        with b.detached() as parts:
            t = 2.6 if key not in ("gate", "grotto") else 3.0

            def put(u0: float, u1: float, ya: float, yb: float, d0: float, d1: float, colour: str, **kw: Any) -> None:
                if axis == "x":
                    bx(b, u0, u1, ya, yb, at + d0, at + d1, colour, **kw)
                else:
                    bx(b, at + d0, at + d1, ya, yb, u0, u1, colour, **kw)
            # the body of it, in three lifts, no two of a thickness
            h = (y1 - y0) / 3.0
            for k in range(3):
                g = t / 2.0 - k * 0.11
                put(a, c, y0 + h * k, y0 + h * (k + 1), -g, g, (SNOW_COOL, SNOW, "#fff8f4")[k])
            # what spilled through: heaps at its foot on both sides, lumps in
            # its face, a branch and a shutter it brought along
            n = max(3, int((c - a) / 1.7))
            for s in (-1.0, 1.0):
                far = 3.2 if s == side else 2.4
                for i in range(n):
                    u0, u1 = a + (c - a) * i / n, a + (c - a) * (i + 1) / n
                    hh = rng.uniform(0.9, 2.6) * (1.25 if s == side else 1.0)
                    d = rng.uniform(1.0, far)
                    e0, e1 = sorted((s * (t / 2.0 - 0.3), s * (t / 2.0 + d * 0.62)))
                    put(u0 + 0.02, u1 - 0.02, y0 + 0.01, y0 + hh, e0, e1, rng.choice((SNOW, SNOW_COOL, SNOW_DEEP)), collide=False)
                for i in range(4):
                    u = rng.uniform(a + 0.9, c - 0.9)
                    yy = rng.uniform(y0 + 3.0, y1 - 1.0)
                    w = rng.uniform(1.0, 2.2)
                    e0, e1 = sorted((s * (t / 2.0 - 0.6), s * (t / 2.0 + rng.uniform(0.25, 0.7))))
                    put(max(a, u - w / 2), min(c, u + w / 2), yy - w * 0.4, min(y1, yy + w * 0.4), e0, e1, rng.choice((SNOW, SNOW_COOL)), collide=False)
            s = side
            u = a + (c - a) * 0.3
            e0, e1 = sorted((s * (t / 2.0), s * (t / 2.0 + 1.5)))
            put(u - 0.2, u + 0.2, y0 + 3.0, y0 + 3.4, e0, e1, BARK, collide=False)
            e0, e1 = sorted((s * (t / 2.0 + 0.6), s * (t / 2.0 + 1.6)))
            put(u - 0.9, u + 0.9, y0 + 2.8, y0 + 3.7, e0, e1, FIRS[1], collide=False)
        b.dynamic("snow_" + key, parts, on=False, group="snow")
    marks = []
    for i, (key, label, axis, at, a, c, y0, y1, side) in enumerate(PLUGS):
        u = (a + c) / 2.0
        for s in (-1.0, 1.0):
            d = 3.4
            p = (u, y0, at + s * d) if axis == "x" else (at + s * d, y0, u)
            b.mark("dig", *p, key="snow_" + key, i=i, side=int(s))
        marks.append({"key": "snow_" + key, "label": label, "p": b.at(u, y0, at) if axis == "x" else b.at(at, y0, u),
                      "m": [round(q, 1) for q in ((u, y0, at) if axis == "x" else (at, y0, u))], "axis": axis, "w": round(c - a, 2), "h": round(y1 - y0, 2), "side": int(side)})
    b.extra["plugs"] = marks


# ================================================================ what moves
def _rigs(b: ArenaArea) -> None:
    """Everything that moves (static/js/worlds/whodunit/edelweiss.js, and
    the world's own kinds in whodunit_rigs.js)."""
    # ---- the front of the house
    rig(b, "edel_cuckoo", -63.8, 67.2, -17.86, r=4.5, door_p=(-63.8, 78.0, -18.2), drop=26.0)
    rig(b, "edel_carillon", 0.0, 50.72, Z1 + 2.5, w=15.0)
    rig(b, "edel_midnight", 0.0, 63.8, Z1 + 0.5, r=4.7)
    rig(b, "edel_bulbs", 0.0, 0.0, 0.0, runs=[
        [b.at(X0 + 1.0, F1 - 1.4, 28.3), b.at(X1 - 1.0, F1 - 1.4, 28.3), 46], [b.at(X0 + 1.0, F2 - 1.7, 26.6), b.at(-21.6, F2 - 1.7, 26.6), 16],
        [b.at(21.6, F2 - 1.7, 26.6), b.at(X1 - 1.0, F2 - 1.7, 26.6), 16], [b.at(-57.0, 51.6, 24.4), b.at(-24.0, 51.6, 24.4), 18],
        [b.at(24.0, 51.6, 24.4), b.at(57.0, 51.6, 24.4), 18], [b.at(-21.6, 55.4, 25.9), b.at(0.0, 75.0, 25.9), 14], [b.at(0.0, 75.0, 25.9), b.at(21.6, 55.4, 25.9), 14]])
    rig(b, "edel_flags", 0.0, 0.0, 0.0, pts=[(x, YARD + 4.0, 35.45) for x in (-46.0, 46.0)] + [(-37.0, 0.0, 62.0), (12.0, 0.0, 62.0)], h=15.0)
    rig(b, "edel_cock", 63.0, 103.6, -27.0)
    # ---- the hall
    rig(b, "edel_fires", 0.0, G, 0.0, pts=[(-16.0, G + 1.2, 14.0), (-38.0, G + 1.2, -31.2), (-73.0, F1 + 1.4, -87.0)], s=2.2)
    rig(b, "edel_barry", -11.4, G + 0.02, 14.6, -0.5)
    rig(b, "edel_model", 15.8, G + 2.9, -2.05, -math.pi / 2.0)
    rig(b, "edel_cuckoos", 0.0, F1, 18.75, math.pi, pts=[(-13.8, F1 + 6.4, 18.72), (-11.0, F1 + 7.6, 18.72), (-8.4, F1 + 6.0, 18.72), (7.6, F1 + 7.4, 18.72), (10.2, F1 + 6.2, 18.72), (13.2, F1 + 7.8, 18.72)])
    rig(b, "edel_treelights", 0.0, G + 6.4, 5.0, h=27.0, r=6.6)
    rig(b, "wd_npc", 13.2, G, 14.6, -math.pi / 2.0, act="work", style="write", top=3.95, look="usher", seed=4)
    rig(b, "wd_walker", 0.0, G, -1.0, path=[(-13.6, G, -7.6), (-13.6, G, 7.4), (0.0, G, 10.6), (8.0, G, 7.4), (12.6, G, 3.4)], speed=3.6, look="usher", carry="suitcase", seed=2)
    # ---- the ballroom
    rig(b, "edel_waltz", -36.75, G, 1.0, n=7, r=8.4, rz=9.2)
    rig(b, "edel_lustre", -36.75, C2 - 0.5, 1.0, drop=6.4, r=4.6)
    rig(b, "edel_fizz", -36.75, G + 3.4, 1.0, h=6.6)
    rig(b, "wd_npc", -33.4, G + 2.1, -12.2, math.pi, act="play", thing="piano", seat=1.6, top=2.6, bench=2.2, look="musician", seed=1)
    for k, (x, thing) in enumerate(((-42.4, "violin"), (-39.8, "cello"), (-37.4, "horn"))):
        rig(b, "wd_npc", x, G + 2.1, -14.6, 0.0, act="play", thing=thing, seed=k + 2, look="musician")
    rig(b, "wd_walker", -50.0, G, 10.0, path=[(-49.0, G, -8.0), (-49.0, G, 15.0)], speed=3.2, look="waiter", carry="tray", seed=5)
    # ---- the other rooms downstairs
    rig(b, "edel_bear", -24.4, G, -20.4, pts=[(-20.8, G, -31.4), (-31.0, G, -31.6), (-54.0, G, -22.6), (-20.4, G, -27.6)], yaws=[-0.6, 0.0, 1.2, -1.2])
    rig(b, "wd_smoke", -37.5, G + 2.2, -24.0, n=4, rise=3.4, spread=0.6, size=0.6, colour="#d8d8e0", a=0.3, seed=3, wind=[0.0, 0.0])
    rig(b, "wd_npc", 30.0, G, -19.4, math.pi, act="stir", look="chef", top=3.7, seed=1)
    rig(b, "wd_npc", 35.8, G, -19.4, math.pi, act="chop", look="cook", top=3.7, seed=2)
    rig(b, "edel_icer", 45.4, G, -17.2, math.pi, top=7.0)
    rig(b, "edel_dumbwaiter", 51.7, G + 2.4, -20.0, h=4.6)
    rig(b, "wd_smoke", 32.6, G + 5.0, -22.8, n=6, rise=4.2, spread=0.7, size=0.9, colour="#f0f4f8", a=0.34, seed=5, wind=[0.0, 0.0])
    rig(b, "wd_walker", 31.0, G, 4.6, path=[(21.6, G, 5.0), (52.6, G, 5.0)], speed=3.4, look="waiter", carry="tray", seed=7)
    rig(b, "edel_diners", 0.0, G, 0.0, pts=[(25.4, G, 13.6), (47.6, G, 14.2), (36.8, G, -4.4)])
    rig(b, "edel_parrot", 74.6, G, 8.6)
    rig(b, "edel_koi", 62.4, YARD + 0.45, 4.0, rx=1.0, rz=9.6)
    rig(b, "edel_butterflies", 72.0, G + 4.0, 3.0, n=9, rx=9.0, rz=12.0)
    # ---- upstairs
    rig(b, "edel_train", 37.8, F1 + 2.88, -25.8, rx=5.2, rz=3.8)
    rig(b, "edel_puppets", XE + PH + 1.4, F1 + 3.7, -25.0, math.pi / 2.0)
    rig(b, "edel_thirteen", -41.3, F2, ZH + PH + 0.2)
    rig(b, "edel_works", 0.0, AT + 5.2, 7.5)
    rig(b, "edel_owl", -33.0, AT + 15.2, -7.0)
    # ---- underneath
    rig(b, "edel_furnace", -14.0, 0.0, 14.7, pts=[(-10.2, 3.2, 14.7)])
    rig(b, "edel_bells", 9.4, 7.7, -7.4 + 0.26)
    rig(b, "edel_bathers", 0.0, 0.62, -48.0, pts=[(-10.8, 0.62, -44.0), (10.9, 0.62, -52.6), (6.0, 0.62, -54.9)])
    rig(b, "edel_spout", 0.0, 6.4, -57.0, pts=[(0.0, 0.95, -55.6)])
    for x, z, s in ((-6.0, -50.0, 1), (6.0, -46.0, 2), (0.0, -53.0, 3)):
        rig(b, "wd_smoke", x, 1.0, z, n=6, rise=8.0, spread=2.6, size=3.0, colour="#f4ffff", a=0.17, rate=0.12, seed=s, wind=[0.0, 0.0])
    rig(b, "wd_smoke", 0.0, YARD + 2.0, -45.0, n=6, rise=16.0, spread=3.0, size=3.2, colour="#ffffff", a=0.24, rate=0.14, seed=7)
    rig(b, "edel_mangle", 39.4, 3.6, -30.8)
    rig(b, "wd_npc", 28.0, 0.0, -26.2, math.pi, act="stir", look="maid", top=4.2, seed=6)
    # ---- out of doors
    lake = 0.2
    rig(b, "edel_curlers", -53.0, lake, 81.0, pts=[(-58.0, lake, 70.0), (-58.0, lake, 92.0)])
    rig(b, "edel_skaters", -29.0, lake, 80.6, n=5, rx=11.0, rz=12.6)
    rig(b, "edel_sleigh", 60.0, 0.05, 82.0, path=[(18.0, 0.05, 66.4), (58.0, 0.05, 62.8), (96.0, 0.05, 72.0), (94.0, 0.05, 86.0), (92.0, 0.05, 99.4), (58.0, 0.05, 96.0), (36.0, 0.05, 99.0),
                                                      (16.6, 0.05, 86.0), (18.0, 0.05, 66.4)], speed=8.0)
    rig(b, "wd_npc", 27.4, 0.4, 91.2, 0.0, act="stir", look="storekeeper", top=3.4, seed=9)
    rig(b, "wd_smoke", 27.4, 4.2, 93.6, n=5, rise=4.0, spread=0.6, size=0.8, colour="#e8e8f0", a=0.35, seed=4)
    rig(b, "edel_cars", -113.0, YARD + 1.3, -2.0, low=[YARD + 1.2, -16.0], high=[208.0, -290.0], dock=[YARD + 1.3, 4.0])
    rig(b, "edel_jumper", 0.0, 0.0, 0.0, pts=[(176.0, 104.0, 40.0), (188.0, 62.0, 96.0), (196.0, 52.0, 118.0), (206.0, 6.0, 210.0), (208.0, 0.0, 236.0)])
    rig(b, "edel_falls", 74.0, YARD, -55.6, w=30.0, h=36.0)
    rig(b, "edel_yeti", 96.0, YARD, -74.8)
    rig(b, "wd_npc", 55.8 - 2.0, YARD, -71.4, math.pi / 2.0, act="shake", look="barman", top=3.9, seed=3)
    rig(b, "wd_npc", -93.0, F1, -85.2, 0.0, act="shake", look="barman", top=4.0, seed=2)
    rig(b, "wd_npc", -102.0, YARD, 1.6, -math.pi / 2.0, act="watch", look="officer", seed=8)
    rig(b, "wd_walker", 0.0, YARD, 30.0, path=[(-50.0, YARD, 29.4), (50.0, YARD, 29.4)], speed=3.4, look="waiter", carry="tray", seed=3)
    rig(b, "edel_shoveller", 30.0, YARD, -40.6, 0.4)
    rig(b, "edel_bell", 103.5, 41.4, 0.0)
    rig(b, "wd_birds", 40.0, 96.0, -60.0, n=8, r=44.0, colour="#1a1a22", seed=3, size=1.2)
    rig(b, "wd_birds", -60.0, 70.0, 60.0, n=5, r=30.0, colour="#1a1a22", seed=9, size=1.1)
    for x, z, h in ((-38.0, -27.4, 89.6), (-24.0, 6.0, 91.6), (28.0, -27.4, 89.6), (46.0, 4.0, 91.6), (-73.0, -91.0, F1 + 29.8)):
        rig(b, "wd_smoke", x, h, z, n=7, rise=18.0, size=2.4, colour="#e8e4f0", a=0.4, seed=int(x), wind=[0.7, 0.1])
    wicks = []
    for x, z in ((-1.2, 0.0), (1.2, 0.0)):
        wicks.append((117.0, CH_Y + 5.4, -10.4 + x))
    rig(b, "wd_candles", 0.0, 0.0, 0.0, pts=wicks)
    rig(b, "edel_ibex", 66.0, 50.8, -64.0, pts=[(66.0, 50.6, -62.6), (88.0, 50.6, -63.0), (20.0, 36.0, -62.0)])
    rig(b, "edel_avalanche", 0.0, 0.0, -104.0, top_p=(-30.0, 300.0, -380.0), foot_p=(-6.0, 50.0, -84.0))
    rig(b, "edel_fireworks", 0.0, 120.0, 60.0, pts=[(-60.0, 130.0, 40.0), (0.0, 150.0, 20.0), (70.0, 125.0, 60.0), (30.0, 160.0, -60.0)], far=[b.at(70.0, -40.0, 340.0), b.at(10.0, -50.0, 380.0)])
    inside = [[X0, X1, Z0, Z1, -20.0, 60.0], [X0, X1, Z1, 28.0, 0.0, F1 - 0.4], [X0, X1, Z1, 26.0, F1, F2 - 0.4], [-70.0, X0, -34.0, -20.0, -5.0, 62.0],
              [X1, 70.0, -34.0, -20.0, -5.0, 76.0], [X1, 85.0, -12.0, 20.0, -5.0, 27.0], [LODGE[0], LODGE[1], LODGE[2], LODGE[3], F1 - 1.0, F1 + 12.0],
              [CHAPEL[0], CHAPEL[1], CHAPEL[2], CHAPEL[3], -5.0, 31.0], [52.0, 100.0, -98.0, -58.0, -5.0, 30.0], [-122.0, STATION[1], STATION[2], STATION[3], 10.0, 29.0],
              [-88.0, -74.0, 70.0, 90.0, -5.0, 10.0], [-20.0, 20.0, -60.0, -34.0, -5.0, 12.5], [-46.8, -39.2, -50.0, -34.0, F1 - 1.0, F1 + 9.0], [X1, 122.0, -100.0, 12.0, -5.0, 12.5],
              [-113.0, -94.0, 48.0, 64.0, -5.0, 9.0], [-5.0, 5.0, Z1, 36.0, -5.0, 12.5]]
    rig(b, "wd_weather", 0.0, 0.0, 0.0, weather="snow", wind=[0.35, 0.2], inside=inside, storm="avalanche", density=0.85)


# ================================================================ the marks
def _marks(b: ArenaArea) -> None:
    # the guests arrive together on the terrace, before the front door
    for x in (0.0, -4.6, 4.6, -15.4, 15.4, -37.5, 37.5, 69.5):
        b.team_spawn("start", x, YARD, 31.2, yaw=math.pi)
    for x in (-12.5, 12.5, -23.3, 23.3, -31.4, 31.4, -44.5, 44.5, -50.6, 50.6):
        b.team_spawn("start", x, G, 23.7, yaw=math.pi)
    # ---- under the house
    room(b, "the wine cellar", -41.0, L0, -8.0, [(-50.0, -24.0), (-28.0, 8.0), (-41.0, 15.0)], snap=True)
    room(b, "the staff hall", 2.0, L0, 6.0, [(-14.0, 0.0), (17.0, 16.0)], snap=True)
    room(b, "the laundry", 34.0, L0, -20.0, [(46.0, -29.0), (25.0, -10.0)], snap=True)
    room(b, "the cheese cellar", 42.0, L0, 1.0, [(24.0, 1.0), (50.0, 13.0)], snap=True)
    room(b, "the thermal baths", 0.0, 0.1, -48.0, [], snap=False)
    b.mark("clue", 17.6, 1.3, -40.6)
    b.mark("clue", -11.0, 1.3, -38.3)
    room(b, "the changing cabins", -14.0, L0, -26.0, [(16.0, -12.6), (-16.0, -20.6)], snap=True)
    room(b, "the staff tunnel", 76.0, L0, 6.0, [(62.0, 5.0)], snap=True)
    room(b, "the ice way", 92.0, L0, -30.0, [(93.0, -50.0)], snap=True)
    room(b, "the ice cave", 88.0, L0, -74.0, [(82.0, -92.0), (98.0, -84.0)], snap=True)
    room(b, "the crypt", 108.0, L0, 4.0, [(104.0, -4.0)], snap=True)
    # ---- the ground floor
    room(b, "the great hall", 7.4, G, 5.0, [(-8.0, -6.0), (6.0, 15.6), (-7.6, 17.0)], snap=True)
    room(b, "the ballroom", -28.0, G, 8.0, [(-50.6, 1.0), (-22.0, -14.6), (-46.0, 14.6)], snap=True)
    room(b, "the smoking room", -46.0, G, -23.6, [(-52.6, -26.0), (-20.4, -20.4), (-33.0, -30.6)], snap=True)
    room(b, "the dining room", 31.0, G, 5.2, [(42.6, 9.6), (52.6, 0.4), (20.8, 1.0)], snap=True)
    room(b, "the kitchen", 43.0, G, -13.4, [(24.0, -23.0), (50.4, -29.4)], snap=True)
    room(b, "the winter garden", 69.6, G, 1.0, [(80.0, 2.0), (74.0, 17.0), (60.0, 5.0)], snap=True)
    # ---- the first floor
    room(b, "the first gallery", 0.0, F1, -6.4, [(-14.4, 6.0), (4.4, 16.0)], snap=True)
    room(b, "the ballroom balcony", -38.0, F1, -14.6, [(-21.8, 10.0), (-52.0, 16.0)], snap=True)
    room(b, "the library", -44.0, F1, -25.6, [(-53.4, -30.6), (-23.6, -26.4)], snap=True)
    room(b, "the playroom", 28.0, F1, -18.6, [(44.6, -18.0), (21.6, -31.0)], snap=True)
    room(b, "the east corridor", 40.0, F1, -6.5, [(51.0, -20.0)], snap=True)
    room(b, "room seven", 25.0, F1, 11.6, [(21.0, 15.6)], snap=True)
    room(b, "room eight", 48.0, F1, 12.6, [(42.0, 11.4)], snap=True)
    room(b, "the veranda", 0.0, F1, 24.0, [(-34.0, 23.6), (36.0, 23.6)], snap=True)
    room(b, "the west end of the veranda", -49.0, F1, 24.0, [], snap=True)
    room(b, "the covered bridge", -43.0, F1, -42.0, [], snap=True)
    # ---- the second floor
    room(b, "the second gallery", 0.0, F2, 15.8, [(14.4, 6.0), (-14.4, -1.0)], snap=True)
    room(b, "the Alpine Club", 9.6, F2, -20.6, [(-10.6, -27.0), (12.4, -13.0)], snap=True)
    room(b, "the west corridor", -40.0, F2, -6.5, [(-50.8, -20.0)], snap=True)
    room(b, "room nine", -48.0, F2, 12.4, [(-42.0, 11.0)], snap=True)
    room(b, "room ten", -26.0, F2, 9.0, [(-22.6, 16.0)], snap=True)
    room(b, "room twelve", -28.6, F2, -16.0, [(-30.0, -30.0)], snap=True)
    room(b, "the upstairs corridor", 40.0, F2, -6.5, [(51.0, -20.0)], snap=True)
    room(b, "the Royal Suite", 34.0, F2, -16.6, [(33.6, -29.6)], snap=True)
    room(b, "room fourteen", 25.0, F2, 11.0, [(21.6, 16.4)], snap=True)
    room(b, "room fifteen", 48.0, F2, 12.0, [(43.0, 16.4)], snap=True)
    room(b, "the long balcony", 14.0, F2, 22.8, [(-36.0, 22.8), (39.0, 22.8)], snap=True)
    # ---- the top of the house
    room(b, "the trunk room", -32.0, AT, -8.0, [(-50.0, -8.0), (-24.0, 2.0)], snap=True)
    room(b, "the carillon loft", 0.0, AT, -8.0, [(-13.0, -24.0), (13.0, 2.0)], snap=True)
    room(b, "the maids' dormitory", 45.0, AT, -7.0, [(24.0, -16.0), (52.0, 4.0)], snap=True)
    room(b, "the lookout", 66.0, LOOK, -23.4, [], snap=True)
    b.landmarks.append({"p": b.at(-41.0, F2, -21.0), "name": "room thirteen"})
    b.mark("clue", -41.4, F2, -26.4)
    # ---- out of doors
    room(b, "the grand terrace", 0.0, YARD, 31.0, [(-66.0, 25.0), (78.0, 24.0), (34.0, 32.6)], snap=True)
    room(b, "the service yard", -4.0, YARD, -38.4, [(20.0, -44.0), (-52.0, -40.0)], snap=True)
    room(b, "the west lane", -78.6, YARD, 4.0, [(-78.0, -26.0)], snap=True)
    room(b, "the east lane", 89.8, YARD, 16.0, [(89.6, -20.0)], snap=True)
    room(b, "the funicular station", -94.0, YARD, -8.0, [(-92.6, 11.0), (-100.0, 1.0)], snap=True)
    room(b, "the ski lodge", -84.0, F1, -76.0, [(-92.0, -86.6), (-70.0, -67.0)], snap=True)
    room(b, "the lodge deck", -66.0, F1, -55.0, [(-98.0, -57.0), (-40.0, -57.0)], snap=True)
    b.landmarks.append({"p": b.at(-3.0, 27.6, -57.0), "name": "the echo point"})
    x, z = clear_spot(b, -2.0, 27.6, -56.4)
    b.mark("roam", x, 27.6, z)
    x, z = clear_spot(b, -26.0, F1, -55.6)
    b.mark("clue", x, F1, z)
    b.mark("echo", 0.0, 27.6, -57.6)
    b.mark("desk", 6.9, G, 16.0)
    b.mark("barry", -8.2, G, 14.6)
    b.mark("rope", 103.6, CH_Y, 1.9)
    room(b, "the frozen falls", 72.0, YARD, -47.4, [(60.0, -52.0), (86.0, -52.4)], snap=True)
    room(b, "the ice grotto", 80.0, YARD, -72.0, [(61.0, -86.0), (94.0, -64.0)], snap=True)
    room(b, "the chapel", 106.0, CH_Y, 1.0, [(111.4, -11.4)], snap=True)
    room(b, "the fountain court", 0.0, L0, 41.0, [(5.8, 54.0)], snap=True)
    room(b, "the garden terraces", -32.0, L2, 41.4, [], snap=True)
    b.mark("clue", *_spot(b, 33.6, L2, 43.0))
    b.mark("clue", *_spot(b, 26.0, L1, 53.6))
    b.mark("clue", *_spot(b, -26.0, L1, 53.6))
    room(b, "the lake", -39.0, 0.0, 81.0, [(-20.0, 68.0), (-63.6, 95.0)], snap=True)
    room(b, "the skate hut", -80.0, 0.0, 80.0, [(-85.6, 81.6)], snap=True)
    room(b, "the igloo", -104.0, 0.0, 57.6, [], snap=True)
    room(b, "the chestnut kiosk", 26.0, 0.0, 100.6, [(12.0, 90.0)], snap=True)
    room(b, "the snow garden", 60.0, 0.0, 84.0, [(66.0, 88.0), (84.0, 80.0)], snap=True)
    room(b, "the ice bandstand", 96.6, 0.0, 92.0, [(108.0, 100.6)], snap=True)
    b.mark("clue", *_spot(b, 10.0, 0.0, 78.0))
    # ---- every staircase, for the bots
    stair(b, (116.5, L0, -10.2), (116.5, CH_Y, 10.8))
    for sx in (-1.0, 1.0):
        x = sx * 58.8
        floors = [L0, G, F1, F2, AT] + ([LOOK] if sx > 0 else [])
        for y0, y1 in zip(floors, floors[1:]):
            top = (x, y1, -29.4) if y1 != LOOK else (66.0, LOOK, -23.4)
            stair(b, (x, y0, -29.4), top)
        stair(b, (sx * 13.4, G, ZH + 2.4), (sx * 4.0, F1, ZH + 2.6))
        # the garden's
        stair(b, (sx * 16.0, L2, 43.4), (sx * 16.0, YARD, 32.4))
        stair(b, (sx * 44.0, L1, 54.0), (sx * 44.0, L2, 43.6))
        stair(b, (sx * 16.0, 0.0, 65.6), (sx * 16.0, L1, 55.6))
    stair(b, (0.0, L0, -30.2), (0.0, G, ZH + 2.6))
    stair(b, (-73.6, YARD, 24.3), (-53.6, F1, 24.0))
    stair(b, (-80.0, YARD, -33.4), (-80.0, F1, -52.6))
    stair(b, (36.4, YARD, -54.0), (5.4, 27.6, -55.6))
    stair(b, (-78.5, 0.0, 65.0), (-78.5, YARD, 33.4))
    stair(b, (89.8, 0.0, 65.0), (89.8, YARD, 33.4))
    stair(b, (102.0, L0, -92.0), (81.6, YARD, -92.0))
    b.camera(-64.0, 34.0, 98.0, 4.0, 34.0, 0.0)
    b.camera(-2.0, 32.0, 17.0, -30.0, 20.0, -14.0)
    b.camera(100.0, 58.0, 70.0, 0.0, 26.0, 0.0)
    b.camera(12.0, G + 21.0, 16.0, -6.0, G + 8.0, -10.0)


def _spot(b: ArenaArea, x: float, y: float, z: float) -> Tuple[float, float, float]:
    cx, cz = clear_spot(b, x, y, z)
    return cx, y, cz


def _extra(b: ArenaArea) -> None:
    def zone(x0: float, x1: float, z0: float, z1: float, y0: float, y1: float, way: Sequence[Tuple[float, float, float]]) -> Dict[str, Any]:
        return {"box": [round(x0 + b.ox, 2), round(x1 + b.ox, 2), round(z0 + b.oz, 2), round(z1 + b.oz, 2), y0, y1], "way": [b.at(*p) for p in way]}
    west = [(-78.5, YARD, -34.0), (-78.5, YARD, 0.0), (-78.5, YARD, 34.0), (-78.5, 6.0, 48.0), (-72.0, 0.0, 65.0), (-70.6, 0.0, 74.0)]
    east = [(89.8, YARD, -34.0), (89.8, YARD, 0.0), (89.8, YARD, 34.0), (89.8, 6.0, 48.0), (91.0, 0.0, 65.0), (84.0, 0.0, 70.0)]
    b.extra.update({
        "accent": "#ffb48c", "twist": "avalanche", "round_seconds": 190.0,
        # the slides' lanes: whoever is in one is carried along its way
        "lanes": [
            zone(-86.0, -71.0, -50.0, 36.0, 12.0, 24.0, west),
            zone(84.6, 95.0, -50.0, 36.0, 12.0, 24.0, east),
            zone(-36.0, 8.0, -64.0, -50.0, 25.0, 36.0, [(-26.0, F1, -56.0), (-50.0, F1, -53.0), (-80.0, F1, -52.0), (-80.0, 20.0, -43.0)] + west[1:]),
            zone(-71.0, 20.0, -50.0, -34.0, 12.0, 24.0, [(-8.0, YARD, -38.6), (-44.0, YARD, -38.6), (-74.0, YARD, -38.6)] + west[1:]),
            zone(20.0, 84.6, -50.0, -34.0, 12.0, 24.0, [(30.0, YARD, -42.6), (66.0, YARD, -39.4), (86.0, YARD, -37.0)] + east[1:]),
        ],
    })


# ================================================================ all of it
def build(b: ArenaArea) -> None:
    rng = random.Random(1927)
    ground(b, GROUND, soil="#8a7f9a", material="")
    w = _walls()
    _site(b)
    _alps(b, rng)
    _shell(b, w)
    _spiral(b, -1.0, [L0, G, F1, F2, AT], HONEY, TIMBER_DARK)
    _spiral(b, 1.0, [L0, G, F1, F2, AT, LOOK], STONE_PALE, ROCK_DARK)
    _grand_stair(b)
    _hall_rails(b)
    _roofs(b, rng)
    # ---- the front, the terraces, the outbuildings
    _dress_windows(b, w)
    _bands(b)
    _veranda(b)
    _arcade(b)
    _terrace(b)
    _gardens(b)
    _court(b)
    _yard(b)
    _winter_garden(b, rng)
    _lodge(b)
    _echo_point(b)
    _falls(b)
    _grotto(b, rng)
    _ice_cave(b, rng)
    _chapel(b)
    _station(b)
    _lake(b)
    _igloo(b)
    _snow_garden(b)
    _corners(b)
    # ---- the rooms
    _great_hall(b, w)
    _stair_hall(b, w)
    _ballroom(b, w)
    _smoking_room(b, w)
    _dining_room(b, w)
    _kitchen(b, w)
    _library(b, w)
    _corridor(b, w, 1.0, F1, C2, "#e8c8a0", CRANBERRY)
    _corridor(b, w, 1.0, F2, C3, "#d8d0a8", PINE)
    _corridor(b, w, -1.0, F2, C3, "#d8c0c8", CRANBERRY)
    _playroom(b, w)
    _rooms_seven_eight(b, w)
    _second_floor(b, w)
    _attic(b, w, rng)
    _lookout(b)
    _towers(b, w)
    _cellars(b, w, rng)
    _baths(b, w)
    _ways_under(b)
    # ---- the snow, what moves, the marks
    _plugs(b)
    _rigs(b)
    _marks(b)
    _extra(b)
