"""Magnet Yard -- a scrapyard city at golden hour, dripping after the rain,
ruled by the great crane whose magnet sees iron.  Your cart is iron.

Layout (north is -z)::

    z -250  the White Goods Glacier   OMNIBUS VILLAGE: the cafe,      the wash     THE SHOWROOM
            THE WEIGHBRIDGE (lane a)   the washing, the stacked       of bottles   (lane b's end)
              \\==[ the submarine ]==\\  buses, the propeller      //==| bridge |==[ the shredder hall ]==//
            Washer Heights:         \\\\       NORTH CAB       //     | the river |   the robot graveyard:
    z    0  Spin Cycle Square, the    the PIT  THE SCRAP CATHEDRAL    | the long  |   the sleeper's head, the
            Tumble Inn, the towers  //    (the crossing; the crane \\ |   bus     |   one still waving
              //==[ cube canyon ]===//   on its roof; SOUTH CAB     \\==| bridge |==[ the tyre tunnel ]==\\
            THE TIPPING YARD (lane b)  THE REGRET (a rollercoaster,   | of glass  |   THE FURNACE
    z +250  Mount Crushmore            what is left of it), LOST      | bottles   |   (lane a's end), tyre dunes

Three ways to go anywhere.  *Low*: the battery cellar under the cathedral
and the drains that run out of it -- west into the pit, east to the river's
quays, north to the village, south to the lost property.  *Street*: along
the lines.  *High*: the stopped conveyor belts, level with the cathedral's
galleries -- from Washer Heights over the pit, from the submarine's deck and
the top of the cube canyon to the two control cabs, and out over the river
to the robots.

The twist (``magnet``, app/game/worlds/area_rules/rail_rivals/magnet.py):
every so often the great crane powers up, its ring closes on a cart and the
magnet picks it up and puts it down some way back along its line.  A control
cab on each flank of the cathedral aims it (hold E); a cart's crew can pull
its degauss chain in time and the magnet gets a crushed car instead; and it
can never take a cart that has a roof over it -- the submarine, the canyon,
the cathedral it stands on, the shredder hall, the tyre tunnel -- so every
race goes from shelter to shelter.
"""
from __future__ import annotations

import math
import random
from typing import Dict, List, Optional, Sequence, Tuple

from ..kit import WARM, ArenaArea, building, car, carve, ground, letters, rect, sign_decal, threshold
from . import common, rails
from .land import Land, densify, world_lane
from .newlines import blocked_by, lay_piece, levers_at, off_lines, smooth
from .rails import fillet, mirror

HALF = (400.0, 250.0)
SKY = {"top": "#3f8ed0", "horizon": "#ffc38a", "sun": [-0.70, 0.50, 0.38], "clouds": 0.62, "tint": "#ffe6c4"}
AMBIENT = "#f0b8a8"
GROUND = "#8c5c40"
FOG = 960.0

# --------------------------------------------------------------- palette
CARS = ("#d8322a", "#f0701e", "#f6c21e", "#5cbf3a", "#17a598", "#2ab8e0", "#2a5fd0", "#8248d4", "#f0609c",
        "#f4ead4", "#e4e6ea", "#c8262e", "#f08a1e", "#18a05a", "#3a78e0")
METAL = ("#5f8f88", "#b0603a", "#c8923e", "#6a5a74", "#66717e", "#d2c6aa", "#4a7f86", "#9a4a32")
RUST = "#b5562a"
RUST_DARK = "#74382a"
OCHRE = "#d89a3a"
TEAL = "#1fa396"
TEAL_DARK = "#14665f"
ACID = "#e6ee3a"
AMBER = "#ffb52e"
YELLOW = "#f6c21e"
LIME = "#8fd63a"
VIOLET = "#a05cff"
PINK = "#ff5fa2"
CYAN = "#3ae0f0"
CREAM = "#f6e9cf"
WHITE = "#eef0f2"
INK = "#221c26"
STEEL = "#7d8794"
GUN = "#474e5c"
TYRE = "#26262c"
RUBBER = "#2c2e36"
GRAVEL = "#8a7a72"
EARTH = ("#c07c4c", "#b27044")          # the yard's packed rust, one shade a terrace
MOSS = ("#7ab84a", "#6caa42")
ASH = ("#7a7488", "#6e687c")
CLAY = ("#cc6c44", "#bc603c")
CHAR = ("#4a4854", "#403e4a")
TILE = ("#8ed0c8", "#80c2ba")
PAVE = ("#8c8098", "#7f748c")
ICE = ("#e2f0f6", "#d0e4ee")
PLUM = ("#7a5a8e", "#6e5082")           # Dead Letter Hill's crushed neon
ROAD = "#5a5866"
CONCRETE = "#98a0a6"
TAIL = "#ff3a2a"

# ----------------------------------------------------------------- lanes
WAY = [(-372.0, -150.0), (-296.0, -150.0), (-256.0, -104.0), (-100.0, -104.0), (-78.0, -33.4), (78.0, 33.4),
       (100.0, 104.0), (256.0, 104.0), (296.0, 150.0), (372.0, 150.0)]
STREET = 16.0                    # the ground round the cathedral (the cellar's ceiling is 2 under it)
START_Y = 8.0
END_Y = 28.0
PROFILE_X = [(-400.0, START_Y), (-300.0, START_Y), (-250.0, STREET), (96.0, STREET), (138.0, 20.0), (246.0, 20.0),
             (302.0, END_Y), (400.0, END_Y)]


def _profile(x: float) -> float:
    for (x0, y0), (x1, y1) in zip(PROFILE_X, PROFILE_X[1:]):
        if x <= x1:
            k = 0.0 if x1 <= x0 else max(0.0, (x - x0) / (x1 - x0))
            return y0 + (y1 - y0) * k
    return PROFILE_X[-1][1]


LANE_A = [(round(x, 4), round(z, 4)) for x, z in densify(fillet(WAY, radius=34.0, step=4.0), 6.0)]
YS = [round(_profile(x), 3) for x, _z in LANE_A]
LANE_B = mirror(LANE_A)
LANES = (LANE_A, LANE_B)
LANE_OF = {"a": LANE_A, "b": LANE_B}

# ------------------------------------------------------------- the crane
CRANE = (0.0, 0.0)
NEAR, FAR = 74.0, 264.0          # it cannot reach under its own feet, or past the end of its jib
TUNNEL_1 = (-244.0, -168.0)      # the submarine (lane a), the cube canyon (lane b): x along z = -+104
TUNNEL_2 = (200.0, 244.0)        # the tyre tunnel (lane a), the shredder hall (lane b)
GALLERY = 36.0                   # the belts, the galleries, the cabs' floors
CABS = ((3.4, -70.0, "the north cab"), (3.4, 70.0, "the south cab"))

# ------------------------------------------------------------ the places
CATH = rect(-65.0, 65.0, -60.0, 60.0)
PIT = rect(-135.0, -90.0, -25.0, 25.0)
RIVER = rect(145.0, 195.0, -250.0, 250.0)
DRAIN_W = rect(-90.0, -65.0, -10.0, 10.0)
DRAIN_E = rect(65.0, 145.0, -10.0, 10.0)
DRAIN_N = rect(-25.0, -5.0, -160.0, -60.0)
DRAIN_S = rect(-25.0, -5.0, 60.0, 160.0)
CUTS = (CATH, PIT, RIVER, DRAIN_W, DRAIN_E, DRAIN_N, DRAIN_S)
CELLAR = 0.4                     # the cellar's floor
QUAY = 5.0
BANK = 20.0
SQUARE = rect(-215.0, -165.0, -20.0, 20.0)
HALL = rect(200.0, 244.0, -132.0, -78.0)
FURNACE = rect(316.0, 392.0, 136.0, 206.0)
SHOWROOM = rect(316.0, 392.0, -206.0, -136.0)

KEEP: List[Tuple[float, float, float, float]] = []
RIGS: Dict[str, list] = {}
PADS: Dict[str, float] = {}
STATE: Dict[str, object] = {}


# ================================================================ helpers
def _keep(*area) -> None:
    KEEP.append(rect(*area) if len(area) == 4 else area[0])


def _blocked(x: float, z: float, pad: float = 2.0) -> bool:
    return blocked_by(KEEP, x, z, pad)


def _rig(key: str, *row) -> None:
    RIGS.setdefault(key, []).append(row)


def _bx(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, c: str, wrap: str = "",
        **kw) -> dict:
    """A box given by its two corners.  ``wrap`` prints a decal over every
    face of it (a crushed car, riveted sheet) rather than on one."""
    if wrap:
        kw["decal"] = wrap
    part = b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0], [abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)],
                 c, **kw)
    if wrap:
        part["dw"] = 1
    return part


FACE_YAW = {"z+": 0.002, "z-": math.pi + 0.002, "x+": math.pi / 2.0 + 0.002, "x-": -math.pi / 2.0 + 0.002}


def _sheet(b: ArenaArea, side: str, at: float, u0: float, u1: float, y0: float, y1: float, decal: str = "",
           colour: str = "#ffffff", neon: bool = False, proud: float = 0.08, **kw) -> None:
    """A painted board on a wall whose face is at ``at``, looking out along
    ``side``; ``u`` runs along the wall."""
    out = 1.0 if side.endswith("+") else -1.0
    m = (u0 + u1) / 2.0
    p = [at + out * proud, (y0 + y1) / 2.0, m] if side[0] == "x" else [m, (y0 + y1) / 2.0, at + out * proud]
    b.box(p, [abs(u1 - u0), y1 - y0, 0.12], colour, r=[0.0, FACE_YAW[side], 0.0], collide=False,
          material="neon" if neon else "", decal=decal, **kw)


def _sign(b: ArenaArea, side: str, at: float, u0: float, u1: float, y0: float, y1: float, text: str,
          bg: str = INK, fg: str = ACID, neon: bool = False, proud: float = 0.08) -> None:
    _sheet(b, side, at, u0, u1, y0, y1, sign_decal(text, bg, fg, abs(u1 - u0) / (y1 - y0)), bg, neon, proud)


def _shade(colour: str, k: float) -> str:
    n = int(colour[1:], 16)
    ch = [(n >> 16) & 255, (n >> 8) & 255, n & 255]
    ch = [v * (1.0 + k) if k < 0 else v + (255 - v) * k for v in ch]
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(round(v)))) for v in ch)


def _cube(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, rng: random.Random,
          colour: str = "", **kw) -> None:
    """One crushed car: a block of folded paint."""
    _bx(b, x0, x1, y0, y1, z0, z1, colour or rng.choice(CARS), wrap="mg_cube%d" % rng.randint(1, 4), studs=True, **kw)


def _stack(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, faces: str,
           rng: random.Random, cw: float = 8.4, ch: float = 5.0, core: str = "#4a3a38", top: bool = True,
           colours: Sequence[str] = CARS, kinds: Sequence[str] = ("mg_cube1", "mg_cube2", "mg_cube3", "mg_cube4"),
           flush: str = "") -> None:
    """A cliff of crushed cars filling a box: a cube at a time on every face
    named in ``faces`` ("x- x+ z- z+") and over the top, each pushed out a
    little less or more than its neighbours (not on the ``flush`` ones,
    where something else abuts), one dark core behind them."""
    even = flush.split()

    def push(side: str, on: bool) -> float:
        return rng.uniform(0.02, 0.42) if on and side not in even else 0.0

    nx = max(1, int(round((x1 - x0) / cw)))
    nz = max(1, int(round((z1 - z0) / cw)))
    ny = max(1, int(round((y1 - y0) / ch)))
    dx, dz, dy = (x1 - x0) / nx, (z1 - z0) / nz, (y1 - y0) / ny
    want = faces.split()
    west, east, north, south = ("x-" in want), ("x+" in want), ("z-" in want), ("z+" in want)
    last = None
    for j in range(ny):
        for k in range(nz):
            for i in range(nx):
                edge = {"x-": west and i == 0, "x+": east and i == nx - 1, "z-": north and k == 0,
                        "z+": south and k == nz - 1}
                if not (any(edge.values()) or (top and j == ny - 1)):
                    continue
                c = rng.choice(colours)
                while c == last:
                    c = rng.choice(colours)
                last = c
                a0, a1 = x0 + i * dx, x0 + (i + 1) * dx
                e0, e1 = z0 + k * dz, z0 + (k + 1) * dz
                part = _bx(b, a0 - push("x-", edge["x-"]), a1 + push("x+", edge["x+"]), y0 + j * dy, y0 + (j + 1) * dy,
                           e0 - push("z-", edge["z-"]), e1 + push("z+", edge["z+"]), c, wrap=rng.choice(kinds))
                if j == ny - 1:
                    part["st"] = 1
    cx0, cx1 = x0 + (dx if west else 0.0), x1 - (dx if east else 0.0)
    cz0, cz1 = z0 + (dz if north else 0.0), z1 - (dz if south else 0.0)
    cy1 = y1 - (dy if top else 0.0)
    if cx1 - cx0 > 0.5 and cz1 - cz0 > 0.5 and cy1 - y0 > 0.5:
        _bx(b, cx0, cx1, y0, cy1, cz0, cz1, core)


def _patch(b: ArenaArea, axis: str, at0: float, at1: float, lo: float, hi: float, y0: float, y1: float,
           holes: Sequence[Tuple[float, float, float, float]], rng: random.Random, pw: float = 12.0, ph: float = 9.0,
           colours: Sequence[str] = METAL, wraps: Sequence[str] = ("mg_sheet1", "mg_sheet2", "mg_sheet3")) -> None:
    """A wall of riveted sheet, every plate off something else: ``axis`` is
    the way it runs ("x" or "z"), ``at0``..``at1`` its thickness, ``holes``
    openings as (from, to, foot, head)."""
    last = ""
    for u0, u1, v0, v1 in carve((lo, hi, y0, y1), [h for h in holes]):
        nu, nv = max(1, int(round((u1 - u0) / pw))), max(1, int(round((v1 - v0) / ph)))
        for i in range(nu):
            for j in range(nv):
                a0, a1 = u0 + (u1 - u0) * i / nu, u0 + (u1 - u0) * (i + 1) / nu
                c0, c1 = v0 + (v1 - v0) * j / nv, v0 + (v1 - v0) * (j + 1) / nv
                c = rng.choice(colours)
                while c == last:
                    c = rng.choice(colours)
                last = c
                wrap = rng.choice(wraps)
                if axis == "x":
                    _bx(b, a0, a1, c0, c1, at0, at1, c, wrap=wrap)
                else:
                    _bx(b, at0, at1, c0, c1, a0, a1, c, wrap=wrap)


def _stairs(b: ArenaArea, axis: str, near: float, far: float, lo: float, hi: float, y0: float, y1: float, c: str,
            fill: Optional[float] = None, rise: float = 1.35, nose: str = "", last: bool = True) -> None:
    """A flight from ``near`` (a floor at ``y0``) to ``far`` (one at ``y1``),
    up or down: the last tread is flush with the far floor (``last`` False
    leaves it out, where the ground already runs that far).  Its treads
    alternate two shades, and ``nose`` lights the edge of every third one."""
    steps = max(1, int(math.ceil(abs(y1 - y0) / rise - 1e-6)))
    dy, run = (y1 - y0) / steps, (far - near) / steps
    base = fill if fill is not None else min(y0, y1) - 0.3
    for i in range(steps if last else steps - 1):
        a, e = sorted((near + run * i, near + run * (i + 1)))
        top = y0 + dy * (i + 1)
        if top - base < 0.05:
            continue
        col = c if i % 2 else _shade(c, -0.12)
        if axis == "x":
            _bx(b, a, e, base, top, lo, hi, col, studs=True)
        else:
            _bx(b, lo, hi, base, top, a, e, col, studs=True)
        if nose and i % 3 == 1 and i < steps - 1:
            # (the edge you see: a tread's near side going up, its far side going down)
            edge = near + run * i if dy > 0 else near + run * (i + 1)
            w = (0.4 if run > 0 else -0.4) * (1.0 if dy > 0 else -1.0)
            e0, e1 = sorted((edge + w * 0.1, edge + w))
            if axis == "x":
                _bx(b, e0, e1, top - 0.1, top + 0.06, lo + 0.2, hi - 0.2, nose, collide=False, material="neon")
            else:
                _bx(b, lo + 0.2, hi - 0.2, top - 0.1, top + 0.06, e0, e1, nose, collide=False, material="neon")


def _hung(b: ArenaArea, x: float, z: float, ceiling: float, drop: float, colour: str = AMBER, w: float = 1.6) -> None:
    """A lamp off a car, hung from a ceiling on its cable."""
    _bx(b, x - 0.1, x + 0.1, ceiling - drop, ceiling + 0.05, z - 0.1, z + 0.1, INK, collide=False)
    _bx(b, x - w / 2.0 - 0.2, x + w / 2.0 + 0.2, ceiling - drop - 0.5, ceiling - drop, z - w / 2.0 - 0.2,
        z + w / 2.0 + 0.2, GUN, collide=False)
    _bx(b, x - w / 2.0, x + w / 2.0, ceiling - drop - 0.8, ceiling - drop - 0.45, z - w / 2.0, z + w / 2.0, colour,
        collide=False, material="neon")


def _tyre(b: ArenaArea, x: float, y: float, z: float, r: float = 3.0, h: float = 1.6, colour: str = TYRE) -> None:
    """A tyre lying flat: a rubber drum to stand on, its ring round it."""
    b.cyl([x, y + h / 2.0, z], [r * 2.0, h, r * 2.0], colour)
    b.cyl([x, y + h + 0.01, z], [r * 1.05, 0.06, r * 1.05], "#101014", collide=False)


# =================================================================== land
def _in(area, x: float, z: float, pad: float = 0.0) -> bool:
    return area[0] - pad <= x <= area[1] + pad and area[2] - pad <= z <= area[3] + pad


def _height(x: float, z: float) -> float:
    h = _profile(x) + 0.5
    h += 0.8 * math.sin(x / 43.0 + z / 61.0 + 0.6) + 0.7 * math.sin(z / 37.0 - x / 55.0 + 1.2)
    # the north climbs to the village, the glacier and Dead Letter Hill
    north = smooth((-z - 116.0) / 112.0)
    if north > 0.0:
        village = smooth((x + 150.0) / 40.0) * (1.0 - smooth((x - 110.0) / 34.0))
        west = 1.0 - smooth((x + 170.0) / 60.0)
        h += north * (5.0 + 10.0 * village + 13.0 * west)
        if x > 200.0:
            h += north * 6.0 * (1.0 + 0.5 * math.sin(x / 14.0))
    # the south climbs under Mount Crushmore and the old rollercoaster
    h += 7.0 * smooth((z - 138.0) / 90.0)
    # the tyre dunes
    d = math.hypot((x - 232.0) / 60.0, (z - 200.0) / 44.0)
    h += 24.0 * smooth(1.0 - d)
    d = math.hypot((x - 288.0) / 40.0, (z - 226.0) / 30.0)
    h += 12.0 * smooth(1.0 - d)
    # the robots' field, all hummocks
    m = smooth((92.0 - abs(z)) / 16.0) * smooth((x - 204.0) / 16.0) * (1.0 - smooth((x - 292.0) / 12.0))
    if m > 0.0:
        h += m * (1.6 + 2.6 * math.sin(x / 13.0 + 1.0) * math.sin(z / 15.0 + 0.5))
    # the Hubcap Bowl: a dish with a lip to it
    if x > 296.0 and abs(z) < 126.0:
        d = math.hypot((x - BOWL[0] - 14.0) / 1.1, z / 1.35)
        h += smooth((126.0 - abs(z)) / 26.0) * smooth((x - 296.0) / 14.0) * (6.0 * math.exp(-((d - 52.0) / 13.0) ** 2) -
                                                                              9.0 * (1.0 - smooth((d - 12.0) / 32.0)))
    # the west field, between the yards: banked up either side of the road
    if x < -300.0 and abs(z) < 126.0:
        h += 3.4 * smooth((abs(z) - 44.0) / 14.0) * smooth((126.0 - abs(z)) / 14.0) * (0.5 + 0.5 * math.sin(z / 11.0 + x / 23.0))
    return max(1.0, h)


def _land() -> Land:
    hx, hz = HALF
    land = Land(rect(-hx, hx, -hz, hz), cell=5.0, step=1.0)
    land.add(_height)

    def pad(key: str, area, y: Optional[float], blend: float) -> None:
        if y is None:
            y = float(round(land.height((area[0] + area[1]) / 2.0, (area[2] + area[3]) / 2.0)))
        land.flatten(area, y, blend)
        PADS[key] = y

    for s in (-1.0, 1.0):
        pad("start", rect(-400.0, -305.0, *sorted((s * 130.0, s * 190.0))), START_Y, 12.0)
        pad("end", rect(305.0, 400.0, *sorted((s * 130.0, s * 212.0))), END_Y, 14.0)
        pad("tunnel1", rect(-250.0, -165.0, *sorted((s * 60.0, s * 145.0))), STREET, 10.0)
        pad("bank", rect(125.0, 145.0, *sorted((s * 125.0, 0.0))), BANK, 10.0)
        pad("bank", rect(195.0, 215.0, *sorted((s * 125.0, 0.0))), BANK, 10.0)
    pad("gates", rect(-400.0, -312.0, -40.0, 40.0), START_Y, 10.0)
    pad("office", rect(-372.0, -310.0, -108.0, -78.0), START_Y, 6.0)
    pad("kennel", rect(-374.0, -318.0, 64.0, 116.0), START_Y, 6.0)
    pad("square", rect(-240.0, -135.0, -64.0, 64.0), STREET, 12.0)
    pad("parvis", rect(-140.0, 100.0, -95.0, 95.0), STREET, 12.0)
    pad("hall", rect(195.0, 250.0, -140.0, -70.0), BANK, 10.0)
    pad("tyres", rect(195.0, 250.0, 70.0, 140.0), BANK, 8.0)
    pad("sleeper", rect(195.0, 300.0, -30.0, 30.0), BANK, 10.0)
    pad("line", rect(236.0, 276.0, 34.0, 64.0), None, 8.0)
    pad("stage", rect(366.0, 398.0, -26.0, 26.0), None, 6.0)
    pad("village", rect(-45.0, 76.0, -152.0, -98.0), STREET + 2.0, 8.0)
    pad("exit_n", rect(-35.0, 5.0, -168.0, -150.0), STREET + 2.0, 26.0)
    pad("exit_s", rect(-35.0, 5.0, 120.0, 175.0), STREET + 2.0, 10.0)
    pad("regret", rect(24.0, 84.0, 138.0, 165.0), STREET + 2.0, 10.0)
    pad("lost", rect(-112.0, -36.0, 122.0, 190.0), STREET + 2.0, 8.0)
    pad("viewpoint", rect(-246.0, -166.0, 164.0, 190.0), None, 8.0)
    pad("cave", rect(-214.0, -146.0, -250.0, -196.0), 30.0, 10.0)
    for lane, f, (ox, oz), along, _name, _stage, _c in HALTS:
        dx, dz = (16.0, 6.0) if along == "x" else (6.0, 16.0)
        x, _z, _yaw = rails.at(LANE_OF[lane], rails.length(LANE_OF[lane]) * f)
        BASES[(lane, f)] = round(_profile(x) * 2.0) / 2.0
        land.flatten(rect(ox - dx - 5.0, ox + dx + 5.0, oz - dz - 3.0, oz + dz + 3.0), BASES[(lane, f)], 8.0)
    common.plan_coal(land, COAL, BASES)
    for path in LANES:
        land.pin_path(path, YS, half=7.0, blend=11.0)
    # (where a line runs level the ground comes right up to it)
    for i, j, x, z in land.cells():
        if abs(z) < 170.0 and all(abs(_profile(x + dx) - _profile(x)) < 1e-6 for dx in (-2.4, 2.4)) and \
                min(rails.distance_to(path, x, z) for path in LANES) <= 7.0:
            land.pin[j][i] = _profile(x)
    # (the ground as it would lie over the holes, for the lids of the drains)
    STATE["whole"] = [[land.top(i, j) for i in range(land.nx)] for j in range(land.nz)]
    for area in CUTS:
        land.cut(area)

    def paint(x: float, z: float, h: float) -> Optional[str]:
        k = int(round(h)) % 2
        near = min(rails.distance_to(path, x, z) for path in LANES) if abs(z) < 175.0 else 99.0
        if x > 316.0 and SHOWROOM[2] < z < SHOWROOM[3]:
            return ("#f2ecf8", "#d6c8e6")[int((x + 400.0) // 5 + (z + 250.0) // 5) % 2]
        if x > 316.0 and FURNACE[2] < z < FURNACE[3]:
            return ("#6a5458", "#5e4a50")[int((x + 400.0) // 10 + (z + 250.0) // 10) % 2]
        if HALL[0] < x < HALL[1] and HALL[2] < z < HALL[3]:
            return ("#868a94", "#787c88")[int((x + 400.0) // 10 + (z + 250.0) // 10) % 2]
        if TUNNEL_1[0] < x < TUNNEL_1[1] and abs(z + 104.0) < 13.0:
            return ("#4f8486", "#467678")[int((x + 400.0) // 10) % 2] if near >= 5.0 else "#5a666c"
        if near < 7.0:
            return GRAVEL
        if x < -215.0 and abs(z) < 9.0:
            return ROAD
        if 140.0 < x < 145.0 or 195.0 < x < 200.0:
            return CONCRETE
        if x > 200.0 and z > 118.0 and x < 316.0:
            return CHAR[k]
        if x > 200.0 and z < -134.0 and x < 316.0:
            return PLUM[k]
        if 200.0 < x < 302.0 and abs(z) < 90.0:
            return CLAY[k]
        if x > 302.0 and abs(z) < 118.0:
            return ("#c87a9a", "#ba6c8e")[k] if math.hypot((x - 362.0) / 1.1, z / 1.35) < 50.0 else MOSS[k]
        if -110.0 < x < 112.0 and z < -96.0:
            return MOSS[k]
        if -80.0 < x < 104.0 and abs(z) < 97.0:
            return PAVE[int((x + 400.0) // 10 + (z + 250.0) // 10) % 2]
        if -290.0 < x < -138.0 and abs(z) < 66.0:
            return TILE[k]
        if x < -110.0 and z < -122.0 and x > -304.0:
            return ICE[k]
        if x < -100.0 and z > 62.0 and x > -304.0:
            return ASH[k]
        if -40.0 < x < 140.0 and z > 162.0:
            return MOSS[k]
        return EARTH[k]

    land.colour(paint)
    return land


def _lid(b: ArenaArea, land: Land, area, y0: float) -> None:
    """The ground over a drain: the land as it lay before it was dug out,
    from its roof (``y0``) up."""
    whole = STATE["whole"]
    cells = {}
    for i, j, x, z in land.cells(area):
        cells[(i, j)] = (whole[j][i], land.paint[j][i])
    done = set()
    for (i, j) in sorted(cells, key=lambda c: (c[1], c[0])):
        if (i, j) in done:
            continue
        key = cells[(i, j)]
        i1 = i
        while cells.get((i1 + 1, j)) == key and (i1 + 1, j) not in done:
            i1 += 1
        j1 = j
        while all(cells.get((k, j1 + 1)) == key and (k, j1 + 1) not in done for k in range(i, i1 + 1)):
            j1 += 1
        for jj in range(j, j1 + 1):
            for ii in range(i, i1 + 1):
                done.add((ii, jj))
        _bx(b, land.x0 + i * 5.0, land.x0 + (i1 + 1) * 5.0, y0, key[0], land.z0 + j * 5.0, land.z0 + (j1 + 1) * 5.0,
            key[1] or EARTH[0], studs=True)


# ============================================================ underground
def _cellar(b: ArenaArea, land: Land, rng: random.Random) -> None:
    """The battery cellar: the crane's power house, under the cathedral
    floor -- racks of old batteries, every one of them still good for
    something, and the coil in the middle that feeds the magnet -- and the
    drains that run out of it."""
    wall, trim = "#3a4a58", "#55708a"
    f = CELLAR
    # the floors: the hall, its two arms, the four drains
    hall = rect(-44.0, 44.0, -36.0, 36.0)
    arms = (rect(-24.0, 26.0, 36.0, 52.0), rect(-24.0, 26.0, -52.0, -36.0))
    nx = 8
    for i in range(nx):
        for k in range(6):
            x0, z0 = hall[0] + i * 11.0, hall[2] + k * 12.0
            _bx(b, x0, x0 + 11.0, 0.0, f, z0, z0 + 12.0, "#5a6672" if (i + k) % 2 else "#4c5864", studs=True)
    for s, arm in zip((1.0, -1.0), arms):
        for i in range(5):
            x0 = arm[0] + i * 10.0
            _bx(b, x0, x0 + 10.0, 0.0, f, arm[2], arm[3], "#5a6672" if i % 2 else "#4c5864", studs=True)
        z0, z1 = (52.0, 126.0) if s > 0 else (-126.0, -52.0)
        for i in range(6):
            a = z0 + i * (z1 - z0) / 6.0
            _bx(b, -21.0, -7.0, 0.0, f, a, a + (z1 - z0) / 6.0, "#566270" if i % 2 else "#4a5662", studs=True)
    for x0, x1, n in ((-90.0, -44.0, 4), (44.0, 137.0, 8)):
        for i in range(n):
            a = x0 + i * (x1 - x0) / n
            _bx(b, a, a + (x1 - x0) / n, 0.0, f, -7.0, 7.0, "#566270" if i % 2 else "#4a5662", studs=True)
    # the walls
    top = STREET - 2.0
    t = 3.0
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            x0, x1 = sorted((sx * 44.0, sx * (44.0 + t)))
            z0, z1 = sorted((sz * 7.0, sz * 36.0))
            _bx(b, x0, x1, 0.0, top, z0, z1, wall)
    for sz in (-1.0, 1.0):
        for x0, x1 in ((-47.0, -24.0), (26.0, 47.0)):
            z0, z1 = sorted((sz * 36.0, sz * (36.0 + t)))
            _bx(b, x0, x1, 0.0, top, z0, z1, wall)
        for x0, x1 in ((-24.0 - t, -24.0), (26.0, 26.0 + t)):
            z0, z1 = sorted((sz * (36.0 + t), sz * (52.0 + t)))
            _bx(b, x0, x1, 0.0, top, z0, z1, wall)
        z0, z1 = sorted((sz * 52.0, sz * (52.0 + t)))
        _bx(b, -24.0, -21.0, 0.0, top, z0, z1, wall)
        _bx(b, -7.0, 26.0, 0.0, top, z0, z1, wall)
    # the drains' walls, their roofs, their lamps and pipes
    for sz in (-1.0, 1.0):
        for x0, x1 in ((-25.0, -21.0), (-7.0, -5.0)):
            z0, z1 = sorted((sz * (52.0 + t), sz * 126.0))
            _bx(b, x0, x1, 0.0, top, z0, z1, "#475a50" if x0 < -10 else "#40534a")
        _lid(b, land, rect(-25.0, -5.0, min(sz * 60.0, sz * 126.0), max(sz * 60.0, sz * 126.0)), top)
    for sz in (-1.0, 1.0):
        z0, z1 = sorted((sz * 7.0, sz * 10.0))
        _bx(b, -90.0, -47.0, 0.0, top, z0, z1, "#5a4a5e")
        _bx(b, 47.0, 125.0, 0.0, top, z0, z1, "#5a4a5e")
        _bx(b, 125.0, 145.0, 0.0, top + 3.0, z0, z1, "#5a4a5e")
    _lid(b, land, rect(-90.0, -65.0, -10.0, 10.0), top)
    _lid(b, land, rect(65.0, 125.0, -10.0, 10.0), top)
    _lid(b, land, rect(125.0, 145.0, -10.0, 10.0), top + 3.0)
    # steps up out of the ends: east to the quay, north and south to the street
    _stairs(b, "x", 137.0, 145.0, -7.0, 7.0, f, QUAY, "#7a8490", fill=0.0, rise=1.2, nose=LIME)
    for sz in (-1.0, 1.0):
        y = PADS["exit_n"] if sz < 0 else PADS["exit_s"]
        _stairs(b, "z", sz * 126.0, sz * 156.0, -21.0, -7.0, f, y, "#7a8490", fill=0.0, rise=1.3, nose=LIME)
        for x0, x1 in ((-25.0, -21.0), (-7.0, -5.0)):
            z0, z1 = sorted((sz * 126.0, sz * 160.0))
            _bx(b, x0, x1, 0.0, y + 3.0, z0, z1, "#8a939a")
            _bx(b, x0 - 0.3, x1 + 0.3, y + 3.0, y + 3.7, z0 - 0.3, z1 + 0.3, YELLOW)
        z0, z1 = sorted((sz * 156.0, sz * 160.0))
        _bx(b, -21.0, -7.0, 0.0, y, z0, z1, "#7a8490", studs=True)
    # light: violet conduits down both sides of everything, tubes overhead
    for sz in (-1.0, 1.0):
        for x0, x1 in ((-90.0, -47.0), (47.0, 125.0)):
            _bx(b, x0 + 1.0, x1 - 1.0, 9.0, 9.5, sz * 7.0 - 0.14, sz * 7.0 + 0.14, VIOLET, collide=False,
                material="neon")
        for x in (-21.0, -7.0):
            z0, z1 = sorted((sz * 56.0, sz * 125.0))
            _bx(b, x - 0.14, x + 0.14, 9.0, 9.5, z0, z1, CYAN if sz < 0 else AMBER, collide=False, material="neon")
        for x0, x1 in ((-46.0, -25.0), (27.0, 46.0)):
            _bx(b, x0, x1, 10.0, 10.5, sz * 36.0 - 0.14, sz * 36.0 + 0.14, VIOLET, collide=False, material="neon")
        for x in (-44.0, 44.0):
            z0, z1 = sorted((sz * 8.0, sz * 35.0))
            _bx(b, x - 0.14, x + 0.14, 10.0, 10.5, z0, z1, VIOLET, collide=False, material="neon")
    for x in (-78.0, -60.0, 58.0, 76.0, 94.0, 112.0):
        _bx(b, x - 4.0, x + 4.0, top - 0.4, top + 0.1, -0.8, 0.8, "#fff0c0", collide=False, material="neon")
    for sz in (-1.0, 1.0):
        for z in (66.0, 82.0, 98.0, 114.0):
            _bx(b, -14.8, -13.2, top - 0.4, top + 0.1, sz * z - 4.0, sz * z + 4.0, "#d8fff0", collide=False,
                material="neon")
    for x in (-33.0, 0.0, 33.0):
        for z in (-29.0, 0.0, 29.0):
            if abs(x) < 1.0 and abs(z) < 1.0:
                continue                    # (the glass eye is there)
            _bx(b, x - 5.0, x + 5.0, top - 0.4, top + 0.1, z - 0.8, z + 0.8, "#e8e0ff", collide=False, material="neon")
    # the racks: rows of batteries as tall as a person, each with its charge showing
    for sx in (-1.0, 1.0):
        for z in (-24.0, -14.0, 14.0, 24.0):
            x0, x1 = sorted((sx * 26.0, sx * 40.0))
            _bx(b, x0, x1, f, f + 1.0, z - 2.0, z + 2.0, GUN)
            n = 4
            for k in range(n):
                cx = x0 + (k + 0.5) * (x1 - x0) / n
                c = ("#d8322a", "#1fa396", "#f6c21e", "#2a5fd0", "#8fd63a", "#f0609c")[(k + int(z)) % 6]
                b.cyl([cx, f + 1.0 + 3.2, z], [3.0, 6.4, 3.0], c)
                b.cyl([cx, f + 1.0 + 5.6, z], [3.06, 1.0, 3.06], OCHRE, collide=False, material="metal")
                b.cyl([cx, f + 1.0 + 6.7, z], [1.2, 0.7, 1.2], "#d8dce2", material="metal")
                _rig("cells", cx, f + 1.0 + 2.6, z + (1.56 if z < 0 else -1.56), k + int(abs(z)))
    # the coil: the magnet's heart, humming in the middle of the floor
    _bx(b, -7.0, 7.0, f, f + 1.2, -7.0, 7.0, YELLOW)
    _bx(b, -5.6, 5.6, f + 1.2, f + 2.0, -5.6, 5.6, GUN)
    b.cyl([0.0, f + 2.0 + 4.6, 0.0], [6.4, 9.2, 6.4], "#8a4a2a", material="metal")
    b.cyl([0.0, f + 2.0 + 0.5, 0.0], [8.4, 1.0, 8.4], INK)
    b.cyl([0.0, f + 2.0 + 8.8, 0.0], [8.4, 0.9, 8.4], INK)
    _rig("coil", 0.0, f + 6.6, 0.0)
    for sz, text in ((-1.0, "TO THE VILLAGE"), (1.0, "LOST PROPERTY")):
        _sign(b, "z+" if sz < 0 else "z-", sz * 52.0, -20.0, -8.0, 11.0, 13.0, text, "#1a2a34", CYAN if sz < 0 else AMBER,
              neon=True)
    _sign(b, "x+", -44.0, -6.0, 6.0, 11.6, 13.6, "THE PIT", "#2a1a34", VIOLET, neon=True)
    _sign(b, "x-", 44.0, -6.0, 6.0, 11.6, 13.6, "THE RIVER", "#2a1a34", LIME, neon=True)
    _sheet(b, "z+", -36.0, -44.0, -30.0, 2.5, 9.0, "mg_circuit", neon=False)
    _sheet(b, "z-", 36.0, 30.0, 44.0, 2.5, 9.0, "mg_circuit", neon=False)


# ================================================================ the pit
def _pit(b: ArenaArea, rng: random.Random) -> None:
    """The pit: where the crane used to drop what it had no use for.  A wide
    flight down out of Spin Cycle Square, the crusher working at one end, a
    heap the grab picks over at the other, and the battery cellar's door."""
    f = CELLAR
    x0, x1, z0, z1 = PIT
    for i in range(2):
        for k in range(5):
            a, e = -109.0 + i * 9.5, z0 + k * 10.0
            _bx(b, a, a + 9.5, 0.0, f, e, e + 10.0, "#6a5a5e" if (i + k) % 2 else "#5e5054", studs=True)
    _stairs(b, "x", x0, -109.0, -8.0, 8.0, STREET, f, "#c8b8a0", fill=0.0, rise=1.25, nose=AMBER)
    _stack(b, x0, -121.0, 0.0, 11.0, z0, -8.0, "x+ z+", rng, ch=5.5)
    _stack(b, -121.0, -109.0, 0.0, 5.5, z0, -8.0, "x+ z+", rng, cw=6.0, ch=5.5)
    _stack(b, x0, -124.0, 0.0, 10.0, 8.0, z1, "x+ z-", rng)
    _stack(b, -124.0, -109.0, 0.0, 5.0, 8.0, z1, "x+ z-", rng, cw=7.5)
    # the cellar's door in the east wall, tyres round it, a mural either side
    for s in (-1.0, 1.0):
        a, e = sorted((s * 7.0, s * 10.0))
        _bx(b, -91.6, -90.0, 0.0, 16.0, a, e, TYRE, wrap="mg_tread")
        _sheet(b, "x-", -90.0, s * 24.0, s * 11.0, 2.0, 13.0, "mg_mural%d" % (1 if s < 0 else 2), neon=False)
    _bx(b, -91.6, -90.0, 14.0, 16.0, -7.0, 7.0, TYRE, wrap="mg_tread")
    _sign(b, "x-", -91.6, -6.0, 6.0, 14.2, 15.8, "BATTERY CELLAR", INK, VIOLET, neon=True)
    # the crusher: a press on four posts, a pane in front of it
    cx0, cx1, cz0, cz1 = -107.0, -93.0, -24.0, -14.0
    _bx(b, cx0, cx1, f, f + 3.0, cz0, cz1, YELLOW, wrap="hazard")
    for px in (cx0 + 0.8, cx1 - 0.8):
        for pz in (cz0 + 0.8, cz1 - 0.8):
            _bx(b, px - 0.8, px + 0.8, f + 3.0, f + 13.0, pz - 0.8, pz + 0.8, GUN, material="metal")
    _bx(b, cx0 - 0.4, cx1 + 0.4, f + 13.0, f + 16.4, cz0 - 0.4, cz1 + 0.4, RUST, wrap="mg_sheet1")
    _bx(b, cx0 + 1.6, cx1 - 1.6, f + 3.0, f + 13.0, cz1 - 0.9, cz1 - 0.6, "#bfe8f0", material="glass", alpha=0.3)
    for px in (cx0 + 0.6, cx1 - 0.9):
        _bx(b, px, px + 0.3, f + 3.0, f + 13.0, cz0 + 1.6, cz1 - 1.6, "#bfe8f0", material="glass", alpha=0.3)
    _sign(b, "z+", cz1 + 0.4, cx0 + 1.0, cx1 - 1.0, f + 13.6, f + 15.8, "FREE HUGS", RUST_DARK, ACID)
    _rig("crusher", (cx0 + cx1) / 2.0, f + 3.0, (cz0 + cz1) / 2.0)
    # the grab's heap at the south end
    _heap(b, -99.5, 19.0, f, 7.5, 5.0, rng)
    _rig("grab", -99.5, STREET + 20.0, 16.0)
    _keep(rect(x0 - 4.0, x1 + 4.0, z0 - 4.0, z1 + 4.0))


def _heap(b: ArenaArea, x: float, z: float, y: float, w: float, h: float, rng: random.Random,
          colours: Sequence[str] = CARS) -> None:
    """A heap of odds and ends: blocks of anything, big ones under small
    ones, solid all the way up."""
    _bx(b, x - w, x + w, y, y + h * 0.42, z - w * 0.72, z + w * 0.72, rng.choice(METAL), wrap="mg_scrap1", studs=True)
    _bx(b, x - w * 0.66, x + w * 0.58, y + h * 0.42, y + h * 0.76, z - w * 0.5, z + w * 0.46, rng.choice(METAL),
        wrap="mg_scrap2", studs=True)
    _bx(b, x - w * 0.3, x + w * 0.36, y + h * 0.76, y + h * 1.08, z - w * 0.26, z + w * 0.24, rng.choice(colours),
        wrap="mg_cube%d" % rng.randint(1, 4), studs=True)
    for k in range(6):
        a = k * 1.05 + rng.uniform(-0.2, 0.2)
        r = w * rng.uniform(0.62, 0.86)
        s = rng.uniform(1.2, 2.6)
        px, pz = x + math.cos(a) * r, z + math.sin(a) * r * 0.62
        b.box([px, y + h * 0.42 + s * 0.3, pz], [s, s, s * 1.3], rng.choice(colours), collide=False,
              r=[rng.uniform(-0.5, 0.5), a, rng.uniform(-0.5, 0.5)])


# ============================================================== the river
def _river(b: ArenaArea, land: Land, rng: random.Random) -> None:
    """The river of bottles: every bottle anybody ever took back, running
    north to south in its own cut -- green, blue, amber, clear -- with a
    quay down each side and three bridges over it."""
    glass = ("#2f9a5a", "#2a8ab8", "#c8842a", "#5ab87a", "#3a6ad0", "#8ac8b8", "#a85a2a")
    x0, x1 = RIVER[0], RIVER[1]
    q0, q1 = x0 + 12.0, x1 - 12.0
    n = 32
    d = 500.0 / n
    for k in range(n):
        z = -250.0 + k * d
        for i in range(2):
            a = q0 + i * 13.0
            _bx(b, a, a + 13.0, 0.0, 2.0 + 0.25 * ((k * 3 + i) % 3), z, z + d, glass[(k * 2 + i * 3) % len(glass)],
                wrap="mg_bottles%d" % (1 + (k + i) % 2), material="glass")
        c = "#8d959c" if k % 2 else "#828a92"
        _bx(b, x0, q0, 0.0, QUAY, z, z + d, c, studs=True)
        _bx(b, q1, x1, 0.0, QUAY, z, z + d, c, studs=True)
        for e0, e1 in ((q0 - 0.7, q0 + 0.3), (q1 - 0.3, q1 + 0.7)):
            _bx(b, e0, e1, QUAY, QUAY + 0.35, z, z + d, YELLOW if k % 2 else INK)
    # bollards: old fire extinguishers, a chain of lamps along the wall
    for z in range(-230, 231, 20):
        if abs(abs(z) - 104) < 13 or abs(z) < 10:
            continue
        for x in (q0 - 2.2, q1 + 2.2):
            b.cyl([x, QUAY + 1.3, float(z)], [1.5, 2.6, 1.5], "#d8322a")
            b.cyl([x, QUAY + 2.8, float(z)], [0.8, 0.5, 0.8], INK, collide=False)
        for side, at in (("x+", x0), ("x-", x1)):
            _sheet(b, side, at, z - 1.4, z + 1.4, 13.0, 14.0, colour=(AMBER, CYAN, PINK, LIME)[(z // 20) % 4], neon=True)
    # flights from the quays up to the banks
    for sz in (-1.0, 1.0):
        for lo, hi in ((x0, x0 + 6.0), (x1 - 6.0, x1)):
            _stairs(b, "z", sz * 34.0, sz * 62.0, lo, hi, QUAY, BANK, "#a8a094", fill=QUAY, rise=1.3, nose=AMBER)
            z0, z1 = sorted((sz * 62.0, sz * 68.0))
            _bx(b, lo, hi, QUAY, BANK, z0, z1, "#a8a094", studs=True)
            _bx(b, lo, hi, BANK, BANK + 3.0, z0 if sz < 0 else z1 - 0.8, z0 + 0.8 if sz < 0 else z1, GUN)
    # railings along both banks, open where there is a way on
    gaps = ((-119.0, -89.0), (89.0, 119.0), (-70.0, -61.0), (61.0, 70.0), (-7.0, 7.0))
    for x in (x0 - 0.5, x1 + 0.5):
        z = -128.0
        while z < 128.0:
            e = z + 8.0
            if not any(g[0] < e and g[1] > z for g in gaps):
                _bx(b, x - 0.3, x + 0.3, BANK + 2.3, BANK + 2.9, z, e, YELLOW if int(z) % 16 else "#d8322a")
                _bx(b, x - 0.4, x + 0.4, BANK, BANK + 2.3, z + 0.2, z + 1.0, GUN)
            z = e
    # where it comes in and goes out: a culvert each end under the cliffs
    for sz in (-1.0, 1.0):
        side = "z+" if sz < 0 else "z-"
        _sheet(b, side, sz * 250.0, q0 - 6.0, q1 + 6.0, 2.0, 18.0, "mg_culvert", neon=False, proud=0.2)
    _keep(rect(x0 - 3.0, x1 + 3.0, -250.0, 250.0))


def _bridges(b: ArenaArea, rng: random.Random) -> None:
    x0, x1 = RIVER[0], RIVER[1]
    # ---- lane b's: a deck between shipping containers
    z = -104.0
    for i in range(4):
        a = x0 + i * 12.5
        _bx(b, a, a + 12.5, BANK - 2.0, BANK, z - 11.0, z + 11.0, "#5e646e" if i % 2 else "#545a64", studs=True)
    for i, (c, text) in enumerate((("#d8322a", "FRAGILE"), ("#2a5fd0", "THIS WAY UP"))):
        a = x0 + i * 25.0
        _bx(b, a + 0.1, a + 24.9, BANK - 1.6, BANK + 7.0, z - 19.4, z - 11.0, c, wrap="mg_corr")
        _sign(b, "z+", z - 11.0, a + 6.0, a + 19.0, BANK + 2.0, BANK + 5.0, text, c, CREAM)
    for i, c in enumerate((TEAL, "#f0701e")):
        a = x0 + i * 25.0
        _bx(b, a + 0.1, a + 24.9, BANK - 5.4, BANK - 2.0, z + 5.0, z + 11.0, c, wrap="mg_corr")
    for x in (x0 + 1.0, x0 + 13.0, x0 + 25.0, x0 + 37.0, x1 - 1.0):
        _bx(b, x - 0.4, x + 0.4, BANK, BANK + 3.4, z + 10.2, z + 11.0, GUN)
    _bx(b, x0 + 0.6, x1 - 0.6, BANK + 2.6, BANK + 3.2, z + 10.4, z + 10.9, YELLOW)
    for x in (x0 + 16.0, x1 - 16.0):
        _bx(b, x - 1.6, x + 1.6, 0.0, BANK - 2.0, z - 10.0, z - 6.0, CONCRETE)
        _bx(b, x - 1.6, x + 1.6, 0.0, BANK - 5.4, z + 6.0, z + 10.0, CONCRETE)
    # ---- lane a's: a piece of The Regret, still standing
    z = 104.0
    for i in range(4):
        a = x0 + i * 12.5
        _bx(b, a, a + 12.5, BANK - 1.6, BANK, z - 11.0, z + 11.0, "#a87a4a" if i % 2 else "#9a6e42", studs=True)
    for x in (x0 + 16.0, x0 + 25.0, x1 - 16.0):
        for pz in (z - 10.0, z + 10.0):
            _bx(b, x - 0.8, x + 0.8, 0.0, BANK - 1.6, pz - 0.8, pz + 0.8, CREAM)
        _bx(b, x - 0.5, x + 0.5, 13.0, 14.2, z - 9.2, z + 9.2, CREAM)
        for s in (-1.0, 1.0):
            b.box([x, 8.6, z], [0.6, 22.0, 0.6], CREAM, r=[s * 1.05, 0.0, 0.0], collide=False)
    for s in (-1.0, 1.0):
        pz = z + s * 10.6
        _bx(b, x0 + 0.4, x1 - 0.4, BANK + 2.8, BANK + 3.5, pz - 0.3, pz + 0.3, "#d8322a")
        for i in range(9):
            x = x0 + 1.0 + i * 6.0
            _bx(b, x - 0.35, x + 0.35, BANK, BANK + 2.8, pz - 0.35, pz + 0.35, CREAM)
    # ---- the long bus, end to end across the middle
    y = BANK
    c, c2 = ACID, TEAL
    _bx(b, 141.0, 199.0, y - 2.0, y + 0.4, -4.7, 4.7, INK, studs=True)
    for k, (a, e) in enumerate(((141.0, 166.0), (174.0, 199.0))):
        for s in (-1.0, 1.0):
            z0, z1 = sorted((s * 4.0, s * 4.7))
            _bx(b, a, e, y + 0.4, y + 3.6, z0, z1, c)
            _bx(b, a, e, y + 8.8, y + 10.4, z0, z1, c)
            _bx(b, a + 0.4, e - 0.4, y + 3.6, y + 8.8, s * 4.35 - 0.12, s * 4.35 + 0.12, "#a8dce8", material="glass", alpha=0.32)
            for j in range(6):
                px = a + 0.4 + j * (e - a - 0.8) / 5.0
                _bx(b, px - 0.4, px + 0.4, y + 3.6, y + 8.8, z0, z1, c)
            _sheet(b, "z+" if s > 0 else "z-", s * 4.7, a + 1.0, e - 1.0, y + 1.4, y + 2.4, colour=c2)
            _sign(b, "z+" if s > 0 else "z-", s * 4.7, (a + e) / 2.0 - 5.0, (a + e) / 2.0 + 5.0, y + 8.9, y + 10.3,
                  "42 NOWHERE" if k else "NOT IN SERVICE", INK, AMBER, neon=True)
        _bx(b, a, e, y + 10.4, y + 11.2, -4.7, 4.7, c2, studs=True)
        for wx in (a + 5.0, e - 5.0):
            for s in (-1.0, 1.0):
                b.cyl([wx, y - 1.0, s * 4.9], [4.4, 1.0, 4.4], TYRE, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        for j in range(3):
            px = a + 6.0 + j * 6.0
            _bx(b, px - 1.0, px + 1.0, y + 0.4, y + 2.2, 2.4, 4.0, "#b8324a")
    for j in range(4):
        a = 166.0 + j * 2.0
        g = 0.25 if j % 2 else 0.0
        for s in (-1.0, 1.0):
            z0, z1 = sorted((s * (4.0 - g), s * (4.9 - g)))
            _bx(b, a, a + 2.0, y + 0.4, y + 10.4, z0, z1, RUBBER if j % 2 else "#3a3c46")
        _bx(b, a, a + 2.0, y + 10.4 - g, y + 11.4 - g, -4.9 + g, 4.9 - g, RUBBER if j % 2 else "#3a3c46")
    for x in (163.5, 176.5):
        for k in range(8):
            b.cyl([x, 1.0 + 2.1 * k + 1.0, 0.0], [6.0 - 0.3 * (k % 2), 2.1, 6.0 - 0.3 * (k % 2)],
                  TYRE if k % 2 else "#34343c")
    _keep(rect(138.0, 202.0, -7.0, 7.0))


# ================================================================ furniture
def _rail(b: ArenaArea, axis: str, at: float, lo: float, hi: float, y: float, colour: str = YELLOW,
          post: str = GUN, every: float = 6.0, gaps: Sequence[Tuple[float, float]] = ()) -> None:
    """A rail to lean on: posts, a bar along the top, a kick plate."""
    cuts = [lo]
    for g0, g1 in sorted(gaps):
        cuts += [max(lo, g0), min(hi, g1)]
    cuts.append(hi)
    for a, e in zip(cuts[0::2], cuts[1::2]):
        if e - a < 1.0:
            continue
        n = max(1, int(round((e - a) / every)))
        for i in range(n + 1):
            u = a + 0.3 + (e - a - 0.6) * i / n
            if axis == "x":
                _bx(b, u - 0.3, u + 0.3, y, y + 2.6, at - 0.3, at + 0.3, post)
            else:
                _bx(b, at - 0.3, at + 0.3, y, y + 2.6, u - 0.3, u + 0.3, post)
        for y0, y1, w, c in ((y + 2.6, y + 3.1, 0.4, colour), (y + 1.2, y + 1.5, 0.18, colour)):
            if axis == "x":
                _bx(b, a, e, y0, y1, at - w, at + w, c)
            else:
                _bx(b, at - w, at + w, y0, y1, a, e, c)


def _lattice(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, c: str = YELLOW,
             axis: str = "y", piece: float = 0.0, chord: float = 0.8, solid: bool = False) -> None:
    """A lattice girder: a bar down each long edge, cross-bracing painted on
    see-through sides."""
    lo, hi = {"x": (x0, x1), "y": (y0, y1), "z": (z0, z1)}[axis]
    wide = {"x": max(y1 - y0, z1 - z0), "y": max(x1 - x0, z1 - z0), "z": max(x1 - x0, y1 - y0)}[axis]
    n = max(1, int(round((hi - lo) / (piece or wide))))
    k = chord
    if axis == "y":
        for px in (x0, x1 - k):
            for pz in (z0, z1 - k):
                _bx(b, px, px + k, y0, y1, pz, pz + k, c, collide=solid)
    elif axis == "x":
        for py in (y0, y1 - k):
            for pz in (z0, z1 - k):
                _bx(b, x0, x1, py, py + k, pz, pz + k, c, collide=solid)
    else:
        for px in (x0, x1 - k):
            for py in (y0, y1 - k):
                _bx(b, px, px + k, py, py + k, z0, z1, c, collide=solid)
    g = k * 0.3
    for i in range(n):
        a, e = lo + (hi - lo) * i / n, lo + (hi - lo) * (i + 1) / n
        kw = dict(collide=False, alpha=-1.0)
        if axis == "y":
            _bx(b, x0 + g, x1 - g, a, e, z0 + g, z1 - g, c, wrap="mg_lattice", **kw)
        elif axis == "x":
            _bx(b, a, e, y0 + g, y1 - g, z0 + g, z1 - g, c, wrap="mg_lattice", **kw)
        else:
            _bx(b, x0 + g, x1 - g, y0 + g, y1 - g, a, e, c, wrap="mg_lattice", **kw)


def _washer(b: ArenaArea, x: float, y: float, z: float, face: str, s: float = 6.0, colour: str = WHITE,
            spin: bool = True) -> None:
    """A washing machine, its door to ``face``: white goods are what half the
    yard is built of."""
    kind = 1 + int(abs(x * 3 + y + z * 7)) % 3
    _turned(b, x, y, z, s, s, s, face, colour, "mg_washer%d" % kind)
    if spin:
        out = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}[face]
        _rig("drums", x + out[0] * (s / 2.0 + 0.05), y + s * 0.42, z + out[1] * (s / 2.0 + 0.05), face, s)


def _turned(b: ArenaArea, x: float, y: float, z: float, w: float, h: float, d: float, face: str, colour: str,
            decal: str = "", **kw) -> dict:
    """A solid block ``w`` wide, standing on ``y``, whose painted front looks
    out along ``face``."""
    yaw = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}[face]
    return b.box([x, y + h / 2.0, z], [w, h, d], colour, r=[0.0, yaw, 0.0], decal=decal, **kw)


def _cone(b: ArenaArea, x: float, y: float, z: float, h: float = 5.0) -> None:
    """A traffic cone, standing."""
    w = h * 0.62
    _bx(b, x - w / 2.0, x + w / 2.0, y, y + h * 0.08, z - w / 2.0, z + w / 2.0, "#e8641a")
    b.cone([x, y + h * 0.54, z], [w * 0.8, h * 0.92, w * 0.8], "#ff7a1a")
    b.cyl([x, y + h * 0.46, z], [w * 0.5, h * 0.16, w * 0.5], "#f6f2ea")


def _tyrestack(b: ArenaArea, x: float, y: float, z: float, n: int = 3, r: float = 2.4, h: float = 1.5,
               band: str = "") -> None:
    """Tyres one on another: solid, each a little off its neighbour."""
    for k in range(n):
        dx, dz = 0.22 * math.sin(k * 2.3 + x), 0.22 * math.cos(k * 1.9 + z)
        rr = r * (1.0 if k % 2 else 0.95)
        b.cyl([x + dx, y + h * (k + 0.5), z + dz], [rr * 2.0, h, rr * 2.0], TYRE if k % 2 else "#34343c")
        if band and k % 2 == 0:
            b.cyl([x + dx, y + h * (k + 0.5), z + dz], [rr * 2.04, h * 0.22, rr * 2.04], band, collide=False)
    b.cyl([x + 0.22 * math.sin((n - 1) * 2.3 + x), y + h * n + 0.02, z + 0.22 * math.cos((n - 1) * 1.9 + z)],
          [r * 1.05, 0.05, r * 1.05], "#101014", collide=False)


def _hub(b: ArenaArea, side: str, at: float, u: float, y: float, r: float = 1.6, colour: str = "#d8dce2",
         proud: float = 0.1) -> None:
    """A hubcap nailed up on a wall."""
    out = 1.0 if side.endswith("+") else -1.0
    p = [at + out * proud, y, u] if side[0] == "x" else [u, y, at + out * proud]
    r2 = [0.0, 0.0, math.pi / 2.0] if side[0] == "x" else [math.pi / 2.0, 0.0, 0.0]
    b.cyl(p, [r * 2.0, 0.3, r * 2.0], colour, r=r2, material="metal", collide=False)
    b.cyl([p[0] + (out * 0.17 if side[0] == "x" else 0.0), y, p[2] + (out * 0.17 if side[0] == "z" else 0.0)],
          [r * 0.7, 0.12, r * 0.7], CREAM if int(u + y) % 2 else "#d8322a", r=r2, collide=False)


# ============================================================= the cathedral
NAVE = 38.0                      # the nave's half width: the aisles and their galleries run outside it
AISLE_TOP, NAVE_TOP, TOWER_TOP = 56.0, 78.0, 104.0
WELLS = (rect(4.0, 26.0, 43.0, 52.0), rect(4.0, 26.0, -52.0, -43.0))      # the stairs down to the cellar
OCULUS = rect(-9.0, 9.0, -9.0, 9.0)                                       # glass in the floor, over the coil
FLIGHTS = (rect(-58.4, -28.0, 48.0, 57.0), rect(28.0, 58.4, 48.0, 57.0))  # up to the galleries (the south pair)
DOOR_X = (-21.0, -9.0)           # the north and south doors, over the drains


def _cathedral(b: ArenaArea, rng: random.Random) -> None:
    """The Scrap Cathedral: the two lines cross on its floor.  Walls of sheet
    off a hundred different roofs, columns of tyres and oil drums, windows of
    tail lights, a gallery all the way round level with the belts and the
    cabs, a glass eye in the floor that looks down on the coil in the cellar
    -- and up at the crossing the tower the great crane stands on, open all
    the way to the top."""
    _cath_floor(b)
    _cath_walls(b, rng)
    _cath_inside(b, rng)
    _cath_outside(b, rng)
    _keep(rect(-79.0, 79.0, -76.0, 76.0))


def _cath_floor(b: ArenaArea) -> None:
    holes = list(WELLS) + [OCULUS]
    for i in range(13):
        for k in range(12):
            x0, z0 = -65.0 + i * 10.0, -60.0 + k * 10.0
            cx, cz = x0 + 5.0, z0 + 5.0
            r = math.hypot(cx, cz)
            if r < 17.0:
                c = "#e8b23a" if (i + k) % 2 else "#8a2a4a"
            elif r < 31.0:
                c = "#8a2a4a" if (i + k) % 2 else "#3a3a52"
            elif abs(cz) > 40.0:
                c = "#a8623e" if (i + k) % 2 else "#96543a"
            else:
                c = "#5c6c80" if (i + k) % 2 else "#4c5a6e"
            for a0, a1, e0, e1 in carve(rect(x0, x0 + 10.0, z0, z0 + 10.0), holes):
                _bx(b, a0, a1, STREET - 2.0, STREET, e0, e1, c, studs=True)
    x0, x1, z0, z1 = OCULUS
    _bx(b, x0, x1, STREET - 0.9, STREET, z0, z1, "#8fe0ff", material="glass", alpha=0.32)
    for u in (-9.0, -3.0, 3.0, 9.0):
        a, e = (u, u + 0.5) if u < 0.0 else (u - 0.5, u)
        _bx(b, a, e, STREET - 1.6, STREET - 0.92, z0, z1, OCHRE, collide=False)
        _bx(b, x0, x1, STREET - 2.0, STREET - 1.62, a, e, OCHRE, collide=False)
    # the stairs down, a rail round each well
    for s, (x0, x1, z0, z1) in zip((1.0, -1.0), WELLS):
        _stairs(b, "x", x1, -4.0, z0, z1, STREET, CELLAR, "#7a6a8a", fill=0.0, rise=1.3, nose=VIOLET)
        _rail(b, "x", (z0 if s > 0 else z1) + s * -0.5, x0 - 0.8, x1, STREET, VIOLET)
        _rail(b, "x", (z1 if s > 0 else z0) + s * 0.5, x0 - 0.8, x1, STREET, VIOLET)
        _rail(b, "z", x0 - 0.5, z0, z1, STREET, VIOLET)
        side = "z+" if s < 0 else "z-"
        at = (z0 if s > 0 else z1) + s * -0.9
        _sign(b, side, at, 10.0, 20.0, STREET + 0.3, STREET + 2.3, "BATTERY CELLAR", INK, VIOLET, neon=True)


def _cath_walls(b: ArenaArea, rng: random.Random) -> None:
    g = STREET
    warm = ("#b0603a", "#c8923e", "#8a4a3a", "#d2c6aa", "#5f8f88", "#6a5a74", "#a87848")
    # the west and east fronts: a portal for each line, a door between them,
    # the galleries' doors over that
    for s in (-1.0, 1.0):
        x0, x1 = sorted((s * 62.0, s * 65.0))
        holes = [(-38.0, -18.0, g, 33.0), (18.0, 38.0, g, 33.0), (-6.0, 6.0, g, 28.0), (-5.0, 5.0, GALLERY, 46.0)]
        _patch(b, "z", x0, x1, -60.0, 60.0, g, AISLE_TOP, holes, rng, colours=warm)
        _patch(b, "z", x0, x1, -40.0, 40.0, AISLE_TOP, NAVE_TOP, (), rng, colours=warm)
        out = "x-" if s < 0 else "x+"
        inn = "x+" if s < 0 else "x-"
        _sheet(b, out, s * 65.0, -13.5, 13.5, 48.0, 75.0, "mg_rose1" if s < 0 else "mg_rose2", neon=True, proud=0.2, alpha=-1.0)
        _sheet(b, inn, s * 62.0, -13.5, 13.5, 48.0, 75.0, "mg_rose1" if s < 0 else "mg_rose2", neon=True, proud=0.2, alpha=-1.0)
        for u0 in (-34.0, 24.0):
            _sheet(b, out, s * 65.0, u0, u0 + 10.0, 47.0, 73.0, "mg_lancet%d" % (1 + int(u0 > 0)), neon=True, proud=0.2, alpha=-1.0)
            _sheet(b, inn, s * 62.0, u0, u0 + 10.0, 47.0, 73.0, "mg_lancet%d" % (1 + int(u0 > 0)), neon=True, proud=0.2, alpha=-1.0)
        for u0, u1, y1, c in ((-38.0, -18.0, 33.0, "#e07a3a" if s < 0 else "#c8d4e0"),
                              (18.0, 38.0, 33.0, "#c8d4e0" if s < 0 else "#e07a3a"), (-6.0, 6.0, 28.0, YELLOW)):
            _portal(b, s, s * 65.0, u0, u1, g, y1, c)
        # and inside, a plainer frame
        for u0, u1, y1 in ((-38.0, -18.0, 33.0), (18.0, 38.0, 33.0)):
            a, e = sorted((s * 62.0, s * 61.4))
            for w0, w1 in ((u0 - 1.2, u0), (u1, u1 + 1.2)):
                _bx(b, a, e, g, y1 + 0.8, w0, w1, YELLOW, wrap="hazard")
    # the north and south walls, a door each to the street and one to the cab
    for s in (-1.0, 1.0):
        z0, z1 = sorted((s * 57.0, s * 60.0))
        holes = [(DOOR_X[0], DOOR_X[1], g, 28.0), (-1.6, 8.4, GALLERY, 46.0)]
        _patch(b, "x", z0, z1, -62.0, 62.0, g, AISLE_TOP, holes, rng, colours=warm)
        out, inn = ("z-", "z+") if s < 0 else ("z+", "z-")
        for k, cx in enumerate((-50.0, -33.0, 18.0, 33.0, 50.0)):
            d = "mg_lancet%d" % (1 + (k + (0 if s < 0 else 2)) % 4)
            _sheet(b, out, s * 60.0, cx - 5.0, cx + 5.0, 24.0, 52.0, d, neon=True, proud=0.2, alpha=-1.0)
            _sheet(b, inn, s * 57.0, cx - 5.0, cx + 5.0, 37.5, 54.0, d, neon=True, proud=0.2, alpha=-1.0)
        for e0, e1 in ((DOOR_X[0] - 1.4, DOOR_X[0]), (DOOR_X[1], DOOR_X[1] + 1.4)):
            a, e = sorted((s * 60.0, s * 61.0))
            _bx(b, e0, e1, g, 29.4, a, e, TYRE, wrap="mg_tread")
        a, e = sorted((s * 60.0, s * 61.0))
        _bx(b, DOOR_X[0], DOOR_X[1], 28.0, 29.4, a, e, TYRE, wrap="mg_tread")
        # the clerestory over the arcade
        z0, z1 = sorted((s * 37.0, s * 39.0))
        _patch(b, "x", z0, z1, -62.0, 62.0, AISLE_TOP - 2.0, NAVE_TOP, (), rng, pw=15.5, ph=12.0, colours=warm)
        for k in range(7):
            cx = -48.0 + k * 16.0
            d = "mg_lancet%d" % (1 + (k + (1 if s < 0 else 0)) % 4)
            _sheet(b, inn, s * 37.0, cx - 4.0, cx + 4.0, 57.5, 76.0, d, neon=True, proud=0.2, alpha=-1.0)
            _sheet(b, out, s * 39.0, cx - 4.0, cx + 4.0, 59.0, 76.0, d, neon=True, proud=0.2, alpha=-1.0)
        # the aisle's roof
        z0, z1 = sorted((s * 39.0, s * 61.5))
        for i in range(5):
            x0 = -66.0 + i * 26.4
            _bx(b, x0, x0 + 26.4, AISLE_TOP, AISLE_TOP + 1.6, z0, z1, "#5a7a78" if i % 2 else "#4c6a6a", wrap="mg_corr")
    # the nave's roof, a stepped ridge each side of the tower
    for a0, a1, e0, e1 in carve(rect(-66.0, 66.0, -40.5, 40.5), [rect(-20.0, 20.0, -20.0, 20.0)]):
        _bx(b, a0, a1, NAVE_TOP, NAVE_TOP + 2.0, e0, e1, "#54403c")
    for i in range(6):
        for k in range(4):
            a0, e0 = -62.0 + i * 20.67, -37.0 + k * 18.5
            for p0, p1, q0, q1 in carve(rect(a0, a0 + 20.67, e0, e0 + 18.5), [rect(-20.0, 20.0, -20.0, 20.0)]):
                if min(p1 - p0, q1 - q0) > 2.0:
                    _bx(b, p0, p1, NAVE_TOP - 0.5, NAVE_TOP - 0.02, q0, q1, "#2a3a7a", wrap="mg_heaven")
    for u in (-41.3, -20.7, 20.7, 41.3):
        _bx(b, u - 0.7, u + 0.7, NAVE_TOP - 2.0, NAVE_TOP - 0.5, -37.0, 37.0, "#d8a83a")
        for s in (-1.0, 1.0):
            _bx(b, u - 0.7, u + 0.7, NAVE_TOP - 7.0, NAVE_TOP - 2.0, *sorted((s * 33.0, s * 37.0)), "#d8a83a")
    for s in (-1.0, 1.0):
        x0, x1 = sorted((s * 27.0, s * 67.0))
        for k in range(5):
            w = 40.0 - 7.4 * k
            _bx(b, x0, x1, 80.0 + 3.0 * k, 83.0 + 3.0 * k, -w, w, ("#2f8a80", "#287a72")[k % 2], wrap="mg_corr")
        _bx(b, x0, x1, 95.0, 96.0, -1.6, 1.6, YELLOW)
        out = "x-" if s < 0 else "x+"
        _hub(b, out, s * 67.0, 0.0, 87.0, 5.0, "#e8b23a")
    # the tower the crane stands on
    t = 27.0
    for s in (-1.0, 1.0):
        a, e = sorted((s * 24.0, s * t))
        _patch(b, "z", a, e, -t, t, 80.0, TOWER_TOP, (), rng, pw=9.0, ph=8.0, colours=warm)
        _patch(b, "x", a, e, -24.0, 24.0, 80.0, TOWER_TOP, (), rng, pw=9.6, ph=8.0, colours=warm)
        for side, inner in (("x", "x"), ("z", "z")):
            sg = "+" if s > 0 else "-"
            ig = "-" if s > 0 else "+"
            for cu in (-13.0, 13.0):
                _sheet(b, side + sg, s * t, cu - 5.0, cu + 5.0, 87.0, 102.0, "mg_lancet%d" % (3 if cu < 0 else 4), neon=True, proud=0.2, alpha=-1.0)
                _sheet(b, side + ig, s * 24.0, cu - 5.0, cu + 5.0, 84.0, 102.0, "mg_lancet%d" % (3 if cu < 0 else 4),
                       neon=True, proud=0.2, alpha=-1.0)
    _bx(b, -28.0, 28.0, TOWER_TOP, TOWER_TOP + 2.0, -28.0, 28.0, "#54403c")
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            _bx(b, sx * 25.0 - 3.0, sx * 25.0 + 3.0, TOWER_TOP + 2.0, TOWER_TOP + 8.0, sz * 25.0 - 3.0, sz * 25.0 + 3.0,
                rng.choice(CARS), wrap="mg_cube1")
            _cone(b, sx * 25.0, TOWER_TOP + 8.0, sz * 25.0, 9.0)


def _portal(b: ArenaArea, s: float, at: float, u0: float, u1: float, y0: float, y1: float, c: str) -> None:
    """A doorway's frame on the west (s -1) or east front: bumpers up both
    sides, a crow-stepped gable over it, hubcaps in the gable."""
    m, w = (u0 + u1) / 2.0, (u1 - u0) / 2.0
    for k, (extra, deep) in enumerate(((3.0, 1.2), (1.6, 2.2))):
        a, e = sorted((at, at + s * deep))
        for z0, z1 in ((u0 - extra, u0 - extra + 1.4), (u1 + extra - 1.4, u1 + extra)):
            _bx(b, a, e, y0, y1 + 1.0 - k * 0.4, z0, z1, c if k == 0 else INK, wrap="" if k == 0 else "mg_tread",
                material="metal" if k == 0 else "")
    n = 4
    for k in range(n):
        ww = (w + 3.0) * (1.0 - k / float(n + 0.4))
        a, e = sorted((at, at + s * (1.8 - 0.2 * k)))
        _bx(b, a, e, y1 + 1.0 + k * 2.2, y1 + 3.2 + k * 2.2, m - ww, m + ww, c if k % 2 == 0 else _shade(c, -0.25),
            wrap="mg_sheet2")
    side = "x-" if s < 0 else "x+"
    _hub(b, side, at + s * 1.8, m, y1 + 4.6, 2.0 if w > 7 else 1.4)
    for sg in (-1.0, 1.0):
        _hub(b, side, at + s * 1.8, m + sg * w * 0.62, y1 + 2.1, 1.0)


def _cath_inside(b: ArenaArea, rng: random.Random) -> None:
    g = STREET
    f = GALLERY
    # the gallery: a ring all the way round
    for s in (-1.0, 1.0):
        ring = rect(-62.0, 62.0, min(s * NAVE, s * 57.0), max(s * NAVE, s * 57.0))
        wells = [rect(-58.4, -40.0, min(s * 48.0, s * 57.0), max(s * 48.0, s * 57.0)),
                 rect(40.0, 58.4, min(s * 48.0, s * 57.0), max(s * 48.0, s * 57.0))]
        for i in range(8):
            x0 = -62.0 + i * 15.5
            for a0, a1, e0, e1 in carve(rect(x0, x0 + 15.5, ring[2], ring[3]), wells):
                _bx(b, a0, a1, f - 2.0, f, e0, e1, "#7a5a4a" if i % 2 else "#6c4e42", studs=True)
        x0, x1 = sorted((s * 50.0, s * 62.0))
        for i in range(6):
            z0 = -NAVE + i * NAVE / 3.0
            _bx(b, x0, x1, f - 2.0, f, z0, z0 + NAVE / 3.0, "#6c4e42" if i % 2 else "#7a5a4a", studs=True)
        _rail(b, "x", s * (NAVE + 0.4), -50.0, 50.0, f, YELLOW)
        _rail(b, "z", s * 50.4, -NAVE, NAVE, f, YELLOW)
        for c0, c1 in ((-58.4, -40.0), (40.0, 58.4)):
            _rail(b, "x", s * 47.6, c0 if c0 > 0 else c0 + 4.0, c1 - 4.0 if c0 > 0 else c1, f, YELLOW)
            _rail(b, "z", -39.6 if c0 < 0 else 39.6, min(s * 48.0, s * 57.0), max(s * 48.0, s * 57.0), f, YELLOW)
        # its face, lit from under
        _bx(b, -50.0, 50.0, f - 1.4, f - 0.9, s * NAVE - s * 0.16 - 0.1, s * NAVE - s * 0.16 + 0.1, AMBER, material="neon")
        for c0, c1 in ((-46.0, -26.0), (-8.0, 2.0), (28.0, 38.0)):
            _bx(b, c0, c1, f - 2.35, f - 1.95, s * 45.0 - 0.6, s * 45.0 + 0.6, "#ffe0a0", collide=False, material="neon")
    # the four flights up to it
    for s in (-1.0, 1.0):
        lo, hi = sorted((s * 48.0, s * 57.0))
        for sx in (-1.0, 1.0):
            _stairs(b, "x", sx * 28.0, sx * 58.4, lo, hi, g, f, "#a8784a" if sx * s > 0 else "#7a8aa0", fill=g, rise=1.25,
                    nose=AMBER)
    # the arcade: tyres on a drum on a block, a capital off a wheel; pipes
    # carry it on past the gallery to the roof
    for s in (-1.0, 1.0):
        for k, x in enumerate((-56.0, -44.0, -32.0, -10.0, 12.0, 32.0, 44.0, 56.0)):
            z = s * (NAVE + 2.6)
            _bx(b, x - 2.6, x + 2.6, g, g + 2.0, z - 2.6, z + 2.6, "#4a4450")
            for j in range(4):
                b.cyl([x, g + 2.0 + 1.0 + j * 2.0, z], [5.2 - 0.3 * (j % 2), 2.0, 5.2 - 0.3 * (j % 2)],
                      TYRE if j % 2 else "#34343c")
            b.cyl([x, g + 12.4, z], [4.2, 4.8, 4.2], ("#d8322a", "#1fa396", "#f6c21e", "#2a5fd0")[(k + int(s > 0)) % 4])
            b.cyl([x, g + 12.4, z], [4.3, 0.6, 4.3], CREAM, collide=False)
            _bx(b, x - 2.8, x + 2.8, g + 14.8, f - 2.0, z - 2.6, z + 2.8, OCHRE, wrap="mg_sheet3")
            for dx, dz in ((-1.0, 0.5), (1.0, 0.5), (0.0, -0.9)):
                b.cyl([x + dx, (f + AISLE_TOP - 2.0) / 2.0, z + dz * s], [1.5, AISLE_TOP - 2.0 - f, 1.5],
                      ("#c8d0d8", "#d87a3a", "#c8d0d8")[(k + int(dx)) % 3], material="metal")
            _bx(b, x - 2.4, x + 2.4, AISLE_TOP - 4.0, AISLE_TOP - 2.0, z - 2.4, z + 2.4, OCHRE)
    # the four great piers under the crane, conduits running up them
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            cx, cz = sx * 23.5, sz * 26.5
            y = g
            k = 0
            while y < 80.0 - 0.1:
                h = min(8.0, 80.0 - y)
                w = 3.5 if k % 2 else 3.25
                _bx(b, cx - w, cx + w, y, y + h - 1.0, cz - w, cz + w,
                    ("#b0603a", "#5f8f88", "#8a4a3a", "#c8923e")[(k + int(sx > 0)) % 4], wrap="mg_cube%d" % (1 + k % 4))
                _bx(b, cx - 3.8, cx + 3.8, y + h - 1.0, y + h, cz - 3.8, cz + 3.8, OCHRE)
                y += h
                k += 1
            ix, iz = cx - sx * 3.95, cz - sz * 1.4
            _bx(b, ix - 0.16, ix + 0.16, g + 0.4, 79.0, iz - 0.4, iz + 0.4, VIOLET, collide=False, material="neon")
            ix, iz = cx - sx * 1.4, cz - sz * 3.95
            _bx(b, ix - 0.4, ix + 0.4, g + 0.4, 79.0, iz - 0.16, iz + 0.16, VIOLET, collide=False, material="neon")
            _rig("conduits", cx - sx * 4.1, g + 1.0, cz - sz * 4.1, 78.0)
    # pews: car seats two by two in the aisles; a rack of headlamps for candles
    for s in (-1.0, 1.0):
        for k, x in enumerate((30.0, 36.0, 42.0)):
            _seat(b, x, g, s * 33.0, "z-" if s > 0 else "z+", ("#b8324a", "#2a5fd0", "#1fa396")[k])
        for k, x in enumerate((-42.0, -36.0, -30.0)):
            _seat(b, x, g, s * 33.0, "z-" if s > 0 else "z+", ("#f6c21e", "#8248d4", "#d8322a")[k])
        _candles(b, 48.0, g, s * 42.5, "z-" if s > 0 else "z+")
    # the organ on the north gallery: every exhaust pipe the yard ever had
    _organ(b, 27.0, f, -57.0)
    # and the congregation of old television sets across from it
    _tellies(b, 27.0, f, 57.0)
    # the lamp in the crossing, and what swims over the nave
    _rig("chandelier", 0.0, TOWER_TOP, 0.0, 46.0)
    _rig("whale", -20.0, 58.0, 0.0)
    # light through the clerestory
    for k, (x, c) in enumerate(((-44.0, "#ff7a5a"), (-28.0, "#ffd06a"), (30.0, "#7ae0d0"), (46.0, "#ff8ac0"))):
        b.box([x + 8.0, 42.0, 9.0], [5.0, 74.0, 3.2], c, r=[0.78, 0.0, 0.18], collide=False, material="neon", alpha=0.07)


def _seat(b: ArenaArea, x: float, y: float, z: float, face: str, c: str) -> None:
    """A car's bench seat, out of the car."""
    along = face[0] == "z"
    out = 1.0 if face.endswith("+") else -1.0
    if along:
        _bx(b, x - 2.4, x + 2.4, y, y + 1.3, z - 1.3, z + 1.3, c)
        _bx(b, x - 2.4, x + 2.4, y + 1.3, y + 4.0, z - out * 1.3, z - out * 0.5, _shade(c, -0.18))
        for s in (-1.2, 1.2):
            _bx(b, x + s - 0.6, x + s + 0.6, y + 4.0, y + 4.8, z - out * 1.2, z - out * 0.6, _shade(c, -0.3))
    else:
        _bx(b, x - 1.3, x + 1.3, y, y + 1.3, z - 2.4, z + 2.4, c)
        _bx(b, x - out * 1.3, x - out * 0.5, y + 1.3, y + 4.0, z - 2.4, z + 2.4, _shade(c, -0.18))
        for s in (-1.2, 1.2):
            _bx(b, x - out * 1.2, x - out * 0.6, y + 4.0, y + 4.8, z + s - 0.6, z + s + 0.6, _shade(c, -0.3))


def _candles(b: ArenaArea, x: float, y: float, z: float, face: str) -> None:
    """A rack of headlamps, for whoever you are thinking of."""
    out = 1.0 if face.endswith("+") else -1.0
    for k in range(3):
        _bx(b, x - 4.0, x + 4.0, y, y + 1.2 + k * 1.0, z - out * (1.0 + k), z - out * k, "#4a4450")
        for j in range(5):
            cx = x - 3.2 + j * 1.6
            _rig("candles", cx, y + 1.2 + k * 1.0 + 0.35, z - out * (0.5 + k), k * 5 + j)


def _organ(b: ArenaArea, x: float, y: float, z: float) -> None:
    """The organ: exhaust pipes in ranks against the north wall, a console
    out of a dashboard, somebody at it who only knows the one tune."""
    _bx(b, x - 11.0, x + 11.0, y, y + 4.0, z, z + 3.0, "#6a3a2a", wrap="mg_sheet1")
    _bx(b, x - 11.6, x + 11.6, y + 4.0, y + 4.8, z, z + 3.6, OCHRE)
    for k in range(13):
        px = x - 9.6 + k * 1.6
        h = 7.4 + 6.0 * abs(k - 6) / 6.0 - (0.6 if k % 2 else 0.0)
        b.cyl([px, y + 4.8 + h / 2.0, z + 1.4], [1.3, h, 1.3], ("#d8dce2", "#d87a3a", "#e8c25a")[k % 3], material="metal")
        _bx(b, px - 0.36, px + 0.36, y + 5.6, y + 6.6, z + 1.9, z + 2.1, INK, collide=False)
        _rig("pipes", px, y + 4.8 + h, z + 1.4, k)
    _bx(b, x - 3.6, x + 3.6, y, y + 2.6, z + 5.2, z + 7.2, "#3a2a2a")
    _bx(b, x - 3.6, x + 3.6, y + 2.6, y + 2.9, z + 5.0, z + 7.8, CREAM)
    _bx(b, x - 1.4, x + 1.4, y, y + 1.2, z + 8.8, z + 10.0, "#b8324a")
    _rig("organist", x, y, z + 9.4)


def _tellies(b: ArenaArea, x: float, y: float, z: float) -> None:
    """A wall of old television sets, every one of them on."""
    rng = random.Random(77)
    for row in range(3):
        for k in range(5):
            w = 4.4
            cx = x - 9.0 + k * 4.5
            cy = y + row * 4.0
            _turned(b, cx, cy, z - 2.0, w, 4.0, 4.0, "z-", rng.choice(("#6a4a32", "#8a6a4a", "#3a3a42", "#b8a888", "#7a3a2e")),
                    "mg_telly")
            _rig("tellies", cx - 0.45, cy + 2.05, z - 4.06, row * 5 + k)


def _cath_outside(b: ArenaArea, rng: random.Random) -> None:
    g = STREET
    # the two west towers, a clock on each, dishes for a spire
    for s in (-1.0, 1.0):
        z0, z1 = sorted((s * 60.0, s * 74.0))
        x0, x1 = -67.0, -53.0
        y = g
        for k, (h, c, wrap) in enumerate(((14.0, "#b0603a", "mg_sheet1"), (14.0, "#1fa396", "mg_corr"),
                                          (14.0, "#c8923e", "mg_sheet2"), (14.0, "#8a4a3a", "mg_sheet3"),
                                          (14.0, "#2a5fd0", "mg_corr"), (14.0, "#d2c6aa", "mg_sheet1"))):
            _bx(b, x0, x1, y, y + h - 1.2, z0, z1, c, wrap=wrap)
            _bx(b, x0 - 0.8, x1 + 0.8, y + h - 1.2, y + h, z0 - 0.8, z1 + 0.8, OCHRE if k % 2 else GUN)
            for side, at in (("x-", x0), ("z+" if s > 0 else "z-", z1 if s > 0 else z0), ("x+", x1)):
                if k == 4:
                    u = (z0 + z1) / 2.0 if side[0] == "x" else (x0 + x1) / 2.0
                    _sheet(b, side, at, u - 5.4, u + 5.4, y + 1.0, y + 11.8, "mg_clock", neon=False)
                    _rig("clocks", *_out(side, at, u, y + 6.4, 0.25), side)
                elif k in (1, 2, 3, 5):
                    u = (z0 + z1) / 2.0 if side[0] == "x" else (x0 + x1) / 2.0
                    _sheet(b, side, at, u - 2.6, u + 2.6, y + 1.6, y + 11.0, "mg_lancet%d" % (1 + k % 4), neon=True, proud=0.2, alpha=-1.0)
            y += h
        cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
        for k in range(5):
            r = 6.4 - 1.25 * k
            b.cyl([cx, y + 1.0 + k * 3.0, cz], [r * 2.0, 0.8, r * 2.0], "#e4e6ea" if k % 2 else "#d8322a", collide=False)
            b.cyl([cx, y + 2.2 + k * 3.0 - 1.4, cz], [r * 0.9, 3.0, r * 0.9], GUN, collide=False)
        _rig("vanes", cx, y + 16.6, cz, 0 if s < 0 else 1)
    # the east end's two turrets
    for s in (-1.0, 1.0):
        z0, z1 = sorted((s * 60.0, s * 72.0))
        y = g
        for k, c in enumerate(("#6a5a74", "#c8923e", "#5f8f88", "#b0603a")):
            _bx(b, 53.0, 65.0, y, y + 13.0, z0, z1, c, wrap="mg_sheet%d" % (1 + k % 3))
            _bx(b, 52.3, 65.7, y + 13.0, y + 14.0, z0 - 0.7, z1 + 0.7, GUN)
            if k:
                _sheet(b, "x+", 65.0, (z0 + z1) / 2.0 - 2.4, (z0 + z1) / 2.0 + 2.4, y + 2.0, y + 11.0, "mg_lancet%d" % (1 + k),
                       neon=True, proud=0.2, alpha=-1.0)
            y += 14.0
        _cone(b, 59.0, y, s * 66.0, 15.0)
    # the buttresses: a pier of crushed cars, a traffic cone on it, an arc
    # of bus chassis over to the wall
    for s in (-1.0, 1.0):
        for k, x in enumerate((-40.0, -27.0, 24.0, 40.0)):
            z0, z1 = sorted((s * 66.0, s * 71.0))
            for j in range(5):
                _bx(b, x - 2.8 + 0.25 * (j % 2), x + 2.8 - 0.25 * (j % 2), g + j * 5.4, g + (j + 1) * 5.4, z0, z1,
                    CARS[(k * 3 + j * 5 + int(s > 0)) % len(CARS)], wrap="mg_cube%d" % (1 + (j + k) % 4))
            _bx(b, x - 3.2, x + 3.2, 43.0, 44.0, z0 - 0.4, z1 + 0.4, GUN)
            _cone(b, x, 44.0, s * 68.5, 6.0)
            for j in range(3):
                u0, u1 = j / 3.0, (j + 1) / 3.0
                ax, ay = 67.0 - 7.0 * u0, 38.0 + 13.0 * math.sin(u0 * math.pi / 2.0)
                ex, ey = 67.0 - 7.0 * u1, 38.0 + 13.0 * math.sin(u1 * math.pi / 2.0)
                run = math.hypot(ax - ex, ey - ay)
                b.box([x, (ay + ey) / 2.0, s * (ax + ex) / 2.0], [2.6, 1.8, run + 0.5], RUST if j % 2 else RUST_DARK,
                      r=[math.atan2(ey - ay, ax - ex) * s, 0.0, 0.0], collide=False)
            _rig("spouts", x, 36.4, s * 71.3, s)
    # two of the old machines standing either side of the west door
    for s in (-1.0, 1.0):
        _robot(b, -67.6, g + 2.0, s * 12.0, "x-", 1.0, "#c8d0d8" if s < 0 else "#d87a3a")
        _bx(b, -70.0, -65.0, g, g + 2.0, s * 12.0 - 2.6, s * 12.0 + 2.6, "#4a4450")


def _out(side: str, at: float, u: float, y: float, proud: float) -> Tuple[float, float, float]:
    out = 1.0 if side.endswith("+") else -1.0
    return (at + out * proud, y, u) if side[0] == "x" else (u, y, at + out * proud)


def _robot(b: ArenaArea, x: float, y: float, z: float, face: str, s: float = 1.0, c: str = "#c8d0d8",
           head: str = "mg_botface1") -> None:
    """A robot out of service, on its feet: boxes, a painted face."""
    fx, fz = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}[face]
    rx, rz = fz, -fx                              # (to its left)
    dark = _shade(c, -0.35)

    def box(u: float, v0: float, v1: float, w: float, h: float, d: float, col: str, decal: str = "") -> None:
        cx, cz = x + rx * u * s + fx * h * s, z + rz * u * s + fz * h * s
        _turned(b, cx, y + v0 * s, cz, w * s, (v1 - v0) * s, d * s, face, col, decal)

    for u in (-0.9, 0.9):
        box(u, 0.0, 0.8, 1.3, 0.2, 2.0, dark)
        box(u, 0.8, 3.0, 0.9, 0.0, 1.0, "#8a939a")
    box(0.0, 3.0, 6.4, 3.8, 0.0, 2.2, c, "mg_botchest")
    for u in (-2.4, 2.4):
        box(u, 3.4, 6.2, 0.9, 0.0, 1.2, dark)
        box(u, 2.4, 3.4, 1.2, 0.2, 1.4, "#8a939a")
    box(0.0, 6.4, 6.9, 1.2, 0.0, 1.0, "#8a939a")
    box(0.0, 6.9, 9.2, 2.8, 0.1, 2.2, c, head)


# ================================================================ the crane
def _mast(b: ArenaArea) -> None:
    """The great crane's mast, on the cathedral's tower: what turns on top of
    it -- the cab, the jib, the magnet -- is the client's."""
    y = TOWER_TOP + 2.0
    _bx(b, -11.0, 11.0, y, y + 2.0, -11.0, 11.0, GUN)
    _bx(b, -9.0, 9.0, y + 2.0, y + 3.0, -9.0, 9.0, YELLOW, wrap="hazard")
    _lattice(b, -6.5, 6.5, y + 3.0, 121.0, -6.5, 6.5, YELLOW, piece=12.0, chord=1.4, solid=True)
    _bx(b, -5.0, 5.0, y + 3.0, y + 9.0, -5.0, 5.0, "#d0563a", wrap="mg_sheet2")
    b.cyl([0.0, 121.6, 0.0], [17.0, 1.2, 17.0], GUN, material="metal", collide=False)
    _rig("crane", 0.0, 122.2, 0.0)


# ============================================================ cabs and belts
CAB_Z = (62.0, 84.0)             # each cab, out from the cathedral's wall
CAB_AT = 74.0                    # its controls


def _cabs(b: ArenaArea, land: Land, rng: random.Random) -> None:
    """The two control cabs, one on each flank of the cathedral, level with
    its galleries: a glass box on four legs, a bridge in from the gallery,
    the belt in from the west, a flight down to the east -- and the levers.
    Whoever holds these says where the great crane reaches next."""
    f = GALLERY
    for s, colour, name in ((-1.0, "#e07a3a", "the north cab"), (1.0, "#8ab0d0", "the south cab")):
        out = "z-" if s < 0 else "z+"

        def zz(a: float, e: float) -> Tuple[float, float]:
            return tuple(sorted((s * a, s * e)))

        # the bridge from the gallery's door
        z0, z1 = zz(60.0, 65.0)
        _bx(b, -1.6, 8.4, f - 1.6, f, z0, z1, "#5a646e", studs=True)
        for x in (-1.9, 8.7):
            _rail(b, "z", x, z0, z1, f, YELLOW, every=5.0)
        # the cab's floor, its legs
        z0, z1 = zz(65.0, 84.0)
        _bx(b, -9.0, 16.0, f - 2.0, f, z0, z1, "#4a535c", studs=True)
        _bx(b, -9.4, 16.4, f - 1.5, f - 0.7, z0 - 0.4, z1 + 0.4, YELLOW, wrap="hazard", collide=False)
        for x in (-7.0, 12.4):
            for z in (66.4, 81.0):
                a, e = zz(z, z + 1.8)
                _bx(b, x, x + 1.8, STREET, f - 2.0, a, e, GUN)
        a, e = zz(66.6, 82.6)
        _lattice(b, -6.8, 14.0, STREET + 10.0, f - 2.2, a, e, "#7d8794", axis="y", piece=8.0, chord=0.5)
        # walls: glass from the waist up, a door each to the bridge, the belt
        # and the flight
        y1, y2, top = f + 3.2, f + 9.4, f + 11.0
        for x0, x1, door in ((-9.0, -7.8, (74.0, 82.0)), (14.8, 16.0, (74.0, 82.0))):
            d0, d1 = door
            for a0, a1 in ((65.0, d0), (d1, 84.0)):
                a, e = zz(a0, a1)
                _bx(b, x0, x1, f, y1, a, e, colour)
                if a1 - a0 > 3.0:
                    m = (x0 + x1) / 2.0
                    a, e = zz(a0 + 0.8, a1 - 0.8)
                    _bx(b, m - 0.2, m + 0.2, y1, y2, a, e, "#a8dce8", material="glass", alpha=0.28)
            for a0 in (65.0, d0 - 0.8, d1, 83.2):
                a, e = zz(a0, a0 + 0.8)
                _bx(b, x0, x1, y1, y2, a, e, colour)
            a, e = zz(65.0, 84.0)
            _bx(b, x0, x1, y2, top, a, e, colour)
        a, e = zz(82.8, 84.0)
        m = s * 83.4
        _bx(b, -7.8, 14.8, f, y1, a, e, colour)
        _bx(b, -7.8, 14.8, y2, top, a, e, colour)
        _bx(b, -7.8, 14.8, y1, y2, m - 0.2, m + 0.2, "#a8dce8", material="glass", alpha=0.28)
        for x in (-0.6, 6.8):
            _bx(b, x, x + 0.8, y1, y2, a, e, colour)
        a, e = zz(65.0, 66.2)
        for x0, x1 in ((-7.8, -1.6), (8.4, 14.8)):
            _bx(b, x0, x1, f, y2, a, e, colour)
        _bx(b, -7.8, 14.8, y2, top, a, e, colour)
        z0, z1 = zz(64.4, 84.8)
        _bx(b, -9.8, 16.8, top, top + 1.0, z0, z1, GUN)
        z0, z1 = zz(66.0, 83.0)
        _bx(b, -8.0, 15.0, top + 1.0, top + 1.8, z0, z1, colour)
        _sign(b, out, s * 84.0, -7.0, 14.0, y2 + 0.1, top - 0.1, name.upper().replace("THE ", ""), INK, ACID, neon=True)
        for x in (-4.0, 10.0):
            _bx(b, x - 2.0, x + 2.0, top - 0.35, top + 0.05, s * 74.0 - 0.5, s * 74.0 + 0.5, "#e8dcff", collide=False,
                material="neon")
        # the controls
        cz = s * CAB_AT
        _bx(b, 0.6, 6.2, f, f + 2.6, cz + s * 3.0 - 1.1, cz + s * 3.0 + 1.1, YELLOW, wrap="mg_gauges")
        _bx(b, 0.2, 6.6, f + 2.6, f + 3.0, cz + s * 3.0 - 1.4, cz + s * 3.0 + 1.4, GUN)
        _rig("cablevers", 3.4, f + 3.0, cz + s * 3.0, s)
        b.mark("cab", 3.4, f + 0.5, cz, side="n" if s < 0 else "s", name=name)
        b.mark("perch", 11.0, f + 0.2, s * 78.0)
        # and a flight down to the parvis on the east side
        lo, hi = zz(74.0, 82.0)
        _stairs(b, "x", 16.0, 50.0, lo, hi, f, STREET, "#8a939a", fill=STREET - 0.4, rise=1.3, nose=ACID, last=False)
        _keep(rect(-12.0, 54.0, min(s * 60.0, s * 88.0), max(s * 60.0, s * 88.0)))


def _belt(b: ArenaArea, axis: str, a0: float, a1: float, lo: float, hi: float, y: float, y1: Optional[float] = None
          ) -> None:
    """A length of conveyor, stopped: rubber with chevrons on it, a steel
    frame, rollers showing under the edges, a low rail each side."""
    y1 = y if y1 is None else y1
    n = max(1, int(round(abs(a1 - a0) / 8.0)))
    for i in range(n):
        u0, u1 = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        yy = y + (y1 - y) * i / float(max(1, n - 1)) if n > 1 else y
        yy = round(yy * 2.0) / 2.0
        c = "#3c3e48" if i % 2 else "#34363f"
        for v0, v1, dy0, dy1, col, wrap in ((lo + 0.9, hi - 0.9, -1.4, 0.0, c, "mg_belt" if axis == "x" else "mg_beltz"),
                                            (lo, lo + 0.9, -2.0, 0.7, YELLOW if i % 2 else "#e07a3a", ""),
                                            (hi - 0.9, hi, -2.0, 0.7, YELLOW if i % 2 else "#e07a3a", "")):
            if axis == "x":
                _bx(b, u0, u1, yy + dy0, yy + dy1, v0, v1, col, wrap=wrap)
            else:
                _bx(b, v0, v1, yy + dy0, yy + dy1, u0, u1, col, wrap=wrap)
        m = (u0 + u1) / 2.0
        if axis == "x":
            b.cyl([m, yy - 1.9, (lo + hi) / 2.0], [1.0, hi - lo - 2.0, 1.0], "#8a939a", r=[math.pi / 2.0, 0.0, 0.0],
                  material="metal", collide=False)
        else:
            b.cyl([(lo + hi) / 2.0, yy - 1.9, m], [1.0, hi - lo - 2.0, 1.0], "#8a939a", r=[0.0, 0.0, math.pi / 2.0],
                  material="metal", collide=False)


def _trestle(b: ArenaArea, land: Optional[Land], axis: str, at: float, lo: float, hi: float, y: float,
             foot: Optional[float] = None, c: str = "#7d8794") -> None:
    """A pair of legs and a cross beam under a belt that runs along ``axis``."""
    for v in (lo - 0.9, hi - 0.1):
        x, z = (at, v + 0.5) if axis == "x" else (v + 0.5, at)
        g = foot if foot is not None else land.height(x, z)
        _bx(b, x - 0.6, x + 0.6, g - 0.4, y - 3.4, z - 0.6, z + 0.6, c)
        _bx(b, x - 1.4, x + 1.4, g - 0.4, g + 0.7, z - 1.4, z + 1.4, GUN)
    if axis == "x":
        _bx(b, at - 0.8, at + 0.8, y - 3.4, y - 2.0, lo - 1.4, hi + 1.4, GUN)
    else:
        _bx(b, lo - 1.4, hi + 1.4, y - 3.4, y - 2.0, at - 0.8, at + 0.8, GUN)


def _belts(b: ArenaArea, land: Land, rng: random.Random) -> None:
    """The high road: five stopped belts at the galleries' height."""
    f = GALLERY
    # from Washer Heights over the pit to the west front
    _belt(b, "x", -137.0, -65.0, -5.0, 5.0, f)
    _trestle(b, None, "x", -112.0, -9.0, 9.0, f, foot=CELLAR)
    _trestle(b, land, "x", -84.0, -5.0, 5.0, f)
    # from the submarine's deck and the canyon's top to the two cabs
    for s in (-1.0, 1.0):
        lo, hi = sorted((s * 74.0, s * 82.0))
        a0 = -198.0 if s < 0 else -164.0
        _belt(b, "x", a0, -9.0, lo, hi, f)
        for x in (-194.0, -150.0, -128.0, -110.0, -72.0, -50.0, -30.0):
            if x > a0:
                _trestle(b, land, "x", x, lo, hi, f)
        if s < 0:
            _belt(b, "z", -95.0, -82.0, -181.0, -172.0, f)
        _keep(rect(-200.0, -8.0, lo - 2.0, hi + 2.0))
    # and out of the east front, dropping to the long bus's roof
    _belt(b, "x", 65.0, 141.0, -4.7, 4.7, f, f - 4.8)
    for x in (84.0, 104.0, 124.0):
        _trestle(b, land, "x", x, -4.7, 4.7, f - 4.8 * (x - 65.0) / 76.0 - 0.6)
    _keep(rect(65.0, 141.0, -8.0, 8.0))
    _keep(rect(-137.0, -65.0, -8.0, 8.0))


# ================================================================= the gates
def _gates(b: ArenaArea, land: Land, rng: random.Random) -> None:
    """The west end, between the two start yards: the way in.  The gate is a
    horseshoe magnet sixty feet high, planted on its tips with the road
    running through it; the yard office is a pile of site cabins; and the
    dogs live next to it."""
    y = START_Y
    # the great horseshoe: legs, then the bend a course at a time
    red, dark, tip = "#e0281e", "#b81e1a", "#dfe5ea"
    x0, x1 = -400.0, -385.0
    for s in (-1.0, 1.0):
        z0, z1 = sorted((s * 19.0, s * 32.0))
        _bx(b, x0, x1, y, y + 11.0, z0, z1, tip, material="metal")
        for k in range(3):
            _bx(b, x0, x1, y + 11.0 + k * 7.0, y + 18.0 + k * 7.0, z0, z1, red if k % 2 == 0 else dark, studs=True)
    base = y + 32.0
    n = 9
    for k in range(n):
        a0, a1 = k * 3.6, (k + 1) * 3.6
        m = (a0 + a1) / 2.0
        ro = math.sqrt(max(0.0, 32.0 ** 2 - m * m))
        ri = math.sqrt(max(0.0, 19.0 ** 2 - m * m)) if m < 19.0 else 0.0
        c = red if k % 2 else dark
        if ri > 1.0:
            for s in (-1.0, 1.0):
                z0, z1 = sorted((s * ri, s * ro))
                _bx(b, x0, x1, base + a0, base + a1, z0, z1, c, studs=True)
        else:
            _bx(b, x0, x1, base + a0, base + a1, -ro, ro, c, studs=True)
    # its name between the tips, on a beam of old rails
    _bx(b, -392.0, -388.5, y + 23.0, y + 31.0, -19.0, 19.0, INK)
    letters(b, -388.5, y + 27.0, 0.0, "MAGNET YARD", 5.2, "#2a1a34", ACID, "x+", 0.5, 3.5)
    _bx(b, -388.6, -388.2, y + 23.2, y + 23.9, -18.6, 18.6, VIOLET, material="neon")
    _bx(b, -388.6, -388.2, y + 30.1, y + 30.8, -18.6, 18.6, VIOLET, material="neon")
    _rig("arcs", -392.0, y + 14.0, 0.0, 19.0)
    _keep(rect(-400.0, -380.0, -36.0, 36.0))
    # the road in: white dashes, kerbs of crushed doors
    x = -372.0
    while x < -224.0:
        g = land.height(x, 0.0)
        if abs(land.height(x + 2.4, 0.0) - g) < 0.01 and abs(land.height(x - 2.4, 0.0) - g) < 0.01:
            _bx(b, x - 2.4, x + 2.4, g - 0.05, g + 0.05, -0.35, 0.35, CREAM, collide=False)
        x += 10.0
    _rig("lorry", -396.0, y, -4.6, -296.0)
    _keep(rect(-385.0, -215.0, -10.0, 10.0))
    # the office: two site cabins one on another, a flight up the side, the
    # till inside, a deck on the roof
    a0, a1, e0, e1 = -368.0, -334.0, -104.0, -82.0
    building(b, rect(a0, a1, e0, e1), y, 11.0, "#2ab8e0", roof_colour="#e4e6ea",
             doors={"z+": [(-356.0, -346.0, y + 9.0)], "x+": [(-98.0, -90.0, y + 9.0)]},
             windows={"z+": [(-366.0, -359.0, y + 3.4, y + 8.0), (-343.0, -336.0, y + 3.4, y + 8.0)],
                      "z-": [(-364.0, -338.0, y + 4.0, y + 8.0)]}, glass=True, lights=WARM, floor_colour="#b8a888")
    threshold(b, rect(a0, a1, e0, e1), "z+", (-356.0, -346.0), y0=y)
    threshold(b, rect(a0, a1, e0, e1), "x+", (-98.0, -90.0), y0=y)
    top = y + 12.2
    building(b, rect(a0, a0 + 20.0, e0, e1 - 4.0), top, 10.0, "#f6c21e", roof_colour="#e4e6ea",
             doors={"x+": [(-100.0, -92.0, top + 8.6)]},
             windows={"z+": [(-365.0, -351.0, top + 3.4, top + 7.4)], "x-": [(-100.0, -90.0, top + 3.4, top + 7.4)]},
             glass=True, lights=WARM)
    _stairs(b, "x", -314.0, -334.0, -104.0, -97.0, y, top, "#8a939a", fill=y - 0.3, rise=1.25, nose=AMBER)
    _rail(b, "z", a1 - 0.6, -97.0, e1, top, YELLOW)
    _rail(b, "x", e1 - 0.6, a0 + 20.4, a1 - 1.0, top, YELLOW)
    _sign(b, "z+", e1 - 4.0, -366.0, -350.0, top + 7.7, top + 9.7, "THE OFFICE", INK, ACID, neon=True)
    _sign(b, "z+", e1, -357.0, -345.0, y + 9.3, y + 10.9, "CASH ONLY", "#c8262e", CREAM)
    b.mark("perch", -340.0, top + 0.2, -90.0)
    # inside: the counter, the till, the safe, the kettle, the plan of the yard
    _bx(b, -350.0, -338.0, y + 0.4, y + 3.8, -100.0, -97.0, "#8a5a3a")
    _bx(b, -350.6, -337.4, y + 3.8, y + 4.2, -100.4, -96.6, CREAM)
    _bx(b, -347.0, -345.0, y + 4.2, y + 5.6, -99.4, -97.6, GUN)
    _bx(b, -365.4, -361.4, y + 0.4, y + 6.4, -101.6, -97.6, "#3a4a42", wrap="mg_safe")
    _sheet(b, "x+", -366.0, -96.0, -86.0, y + 3.0, y + 8.0, "mg_plan")
    _rig("clerk", -344.0, y + 0.4, -95.4)
    _keep(rect(-372.0, -310.0, -108.0, -76.0))
    _kennel(b, land, rng)


def _kennel(b: ArenaArea, land: Land, rng: random.Random) -> None:
    """The dogs: three houses out of car boots, a paddling pool out of a
    satellite dish, a run fenced with car doors."""
    y = START_Y
    x0, x1, z0, z1 = -370.0, -322.0, 68.0, 112.0
    _doorfence(b, "x", z0, x0, x1, y, rng, gaps=((-352.0, -342.0),))
    _doorfence(b, "x", z1, x0, x1, y, rng)
    _doorfence(b, "z", x0, z0 + 0.6, z1 - 0.6, y, rng)
    _doorfence(b, "z", x1, z0 + 0.6, z1 - 0.6, y, rng, gaps=((84.0, 94.0),))
    for k, (cx, cz, c, name) in enumerate(((-362.0, 104.0, "#d8322a", "REX"), (-348.0, 104.0, "#2a5fd0", "RUSTY"),
                                          (-334.0, 104.0, "#5cbf3a", "BOLT"))):
        _bx(b, cx - 4.0, cx + 4.0, y, y + 4.6, cz, cz + 6.0, c, studs=True)
        _bx(b, cx - 4.6, cx + 4.6, y + 4.6, y + 5.4, cz - 0.8, cz + 6.4, _shade(c, -0.3), studs=True)
        _bx(b, cx - 2.6, cx + 2.6, y + 5.4, y + 6.6, cz + 0.6, cz + 5.0, c, studs=True)
        _bx(b, cx - 1.7, cx + 1.7, y + 0.1, y + 3.4, cz - 0.06, cz + 0.06, INK, collide=False)
        _sign(b, "z-", cz, cx - 2.0, cx + 2.0, y + 3.5, y + 4.5, name, c, CREAM)
        b.cyl([cx + 3.0, y + 0.25, cz - 3.4], [2.0, 0.5, 2.0], "#e4e6ea", material="metal")
    b.cyl([-334.0, y + 0.4, 80.0], [13.0, 0.8, 13.0], "#e4e6ea", material="metal")
    b.cyl([-334.0, y + 0.82, 80.0], [11.4, 0.08, 11.4], "#4ac8e8", collide=False)
    _rig("dogs", -346.0, y, 88.0, (-366.0, -326.0, 72.0, 98.0))
    _keep(rect(x0 - 2.0, x1 + 2.0, z0 - 2.0, z1 + 2.0))


def _doorfence(b: ArenaArea, axis: str, at: float, lo: float, hi: float, y: float, rng: random.Random,
               gaps: Sequence[Tuple[float, float]] = ()) -> None:
    """A fence of car doors, no two off the same car."""
    n = max(1, int(round((hi - lo) / 5.2)))
    w = (hi - lo) / n
    for i in range(n):
        a, e = lo + i * w, lo + (i + 1) * w
        if any(g0 < e - 0.6 and g1 > a + 0.6 for g0, g1 in gaps):
            continue
        h = 4.8 + 0.5 * ((i * 7) % 3) / 2.0
        c = CARS[(i * 5 + int(abs(at))) % len(CARS)]
        if axis == "x":
            _bx(b, a + 0.12, e - 0.12, y, y + h, at - 0.45, at + 0.45, c, wrap="mg_door")
        else:
            _bx(b, at - 0.45, at + 0.45, y, y + h, a + 0.12, e - 0.12, c, wrap="mg_door")


# ============================================================ washer heights
def _heights(b: ArenaArea, land: Land, rng: random.Random) -> None:
    """Washer Heights: a quarter of the yard built out of washing machines.
    Spin Cycle Square in the middle with one of them overflowing in it, the
    Tumble Inn and the launderette across from each other, towers all the
    way up the hill, and at the east side the archway to the pit -- with two
    flights up it to the belt."""
    y = STREET
    # the paving: washday blue and white, a drain round the fountain
    for i in range(10):
        for k in range(8):
            a, e = -215.0 + i * 5.0, -20.0 + k * 5.0
            if (i + k) % 2:
                _bx(b, a, a + 5.0, y - 0.05, y + 0.06, e, e + 5.0, "#dff2f0", collide=False)
    # the fountain: a top-loader the size of a van, still going
    fx, fz = -190.0, 0.0
    _bx(b, fx - 9.0, fx + 9.0, y, y + 1.2, fz - 9.0, fz + 9.0, "#4a90b0", studs=True)
    _bx(b, fx - 6.4, fx + 6.4, y + 1.2, y + 2.4, fz - 6.4, fz + 6.4, "#e4f4f8", studs=True)
    _turned(b, fx, y + 2.4, fz, 7.0, 7.0, 7.0, "x-", WHITE, "mg_washer2")
    _bx(b, fx + 2.6, fx + 3.5, y + 9.4, y + 12.6, fz - 3.5, fz + 3.5, "#cfd8de")
    _rig("foam", fx, y + 9.4, fz)
    _keep(rect(fx - 10.0, fx + 10.0, fz - 10.0, fz + 10.0))
    # the two houses on the square
    _washhouse(b, rect(-214.0, -172.0, -60.0, -28.0), "z+", "THE TUMBLE INN", "#e8b23a", rng)
    _washhouse(b, rect(-214.0, -172.0, 28.0, 60.0), "z-", "SPIN CYCLE", "#3ae0f0", rng)
    # the towers
    for x0, x1, z0, z1, n, c in ((-262.0, -238.0, -58.0, -34.0, 8, "#eef0f2"), (-290.0, -272.0, -44.0, -26.0, 5, "#f6e2b8"),
                                 (-240.0, -228.0, -27.0, -15.0, 4, "#bfe4ea"), (-262.0, -238.0, 34.0, 58.0, 7, "#f2f2ea"),
                                 (-290.0, -272.0, 26.0, 44.0, 6, "#c8e8d8"), (-240.0, -228.0, 15.0, 27.0, 5, "#f8c8d0"),
                                 (-308.0, -296.0, -62.0, -50.0, 3, "#d8d8f0"), (-308.0, -296.0, 50.0, 62.0, 3, "#ffe0a0")):
        _washtower(b, land, x0, x1, z0, z1, n, c, rng)
    # the archway: two piers of machines and what lies across them
    for s in (-1.0, 1.0):
        z0, z1 = sorted((s * 7.0, s * 12.0))
        _bx(b, -163.0, -137.0, y, 27.0, z0, z1, "#e4e6ea")
        for i in range(4):
            cx = -159.7 + i * 6.5
            for j in range(2):
                _sheet(b, "z-" if s > 0 else "z+", s * 7.0, cx - 2.7, cx + 2.7, y + j * 5.5 + 0.1, y + j * 5.5 + 5.4,
                       "mg_washer%d" % (1 + (i + j) % 3), CREAM)
                _rig("drums", cx, y + j * 5.5 + 2.35, s * 7.0 - s * 0.14, "z-" if s > 0 else "z+", 5.4)
    for i in range(4):
        _bx(b, -163.0 + i * 6.5, -156.5 + i * 6.5, 27.0, GALLERY, -12.0, 12.0, ("#eef0f2", "#cfe6ea")[i % 2], studs=True)
    for i, u in enumerate((-9.0, -3.0, 3.0, 9.0)):
        for side, at in (("x-", -163.0), ("x+", -137.0)):
            _sheet(b, side, at, u - 2.8, u + 2.8, 28.4, 34.0, "mg_washer%d" % (1 + i % 3), WHITE)
            _rig("drums", at + (-0.14 if side == "x-" else 0.14), 30.8, u, side, 5.6)
    _sign(b, "x-", -163.0, -11.0, 11.0, 34.1, 35.9, "TO THE PIT AND THE CATHEDRAL", "#1a4a6a", CREAM)
    # the flights up it, the landing across their heads, a rail
    for s in (-1.0, 1.0):
        lo, hi = sorted((s * 12.0, s * 20.0))
        _stairs(b, "x", -137.0, -163.0, lo, hi, y, GALLERY, "#7ab0c0" if s < 0 else "#c08a9a", fill=y - 0.3, rise=1.25,
                nose=CYAN)
    _bx(b, -171.0, -163.0, GALLERY - 2.0, GALLERY, -20.0, 20.0, "#d8e4e8", studs=True)
    for sz in (-1.0, 1.0):
        _bx(b, -170.4, -169.0, y, GALLERY - 2.0, sz * 18.6 - 0.7, sz * 18.6 + 0.7, GUN)
    _rail(b, "z", -170.6, -20.0, 20.0, GALLERY, "#e07a3a")
    for sz in (-1.0, 1.0):
        _rail(b, "x", sz * 11.6, -154.0, -137.0, GALLERY, "#e07a3a")
        _rail(b, "x", sz * 19.7, -170.2, -163.0, GALLERY, "#e07a3a")
        _rail(b, "z", -137.4, min(sz * 5.4, sz * 12.0), max(sz * 5.4, sz * 12.0), GALLERY, "#e07a3a")
    b.mark("perch", -150.0, GALLERY + 0.2, -8.0)
    _rig("washing", -163.0, GALLERY + 9.0, 14.0, (-237.0, 50.0, 26.0), 9)
    _rig("washing", -172.0, 30.0 + 7.0, -40.0, (-238.0, 44.0, -46.0), 8)
    _rig("washing", -172.0, 30.0 + 7.0, 40.0, (-238.0, 44.0, 46.0), 8)
    _keep(rect(-292.0, -136.0, -62.0, 62.0))


def _washhouse(b: ArenaArea, area, face: str, name: str, neon: str, rng: random.Random) -> None:
    """A house on the square: a front of washing machines with a wide door
    in it, a room to walk through, a roof terrace with its own flight down
    to the street and a bridge up to the belt behind."""
    y = STREET
    x0, x1, z0, z1 = area
    s = 1.0 if face == "z+" else -1.0              # which way the front looks
    front, back = (z1, z0) if s > 0 else (z0, z1)
    mx = (x0 + x1) / 2.0
    h = 12.8
    pub = "INN" in name
    wall = "#c8a878" if pub else "#8ad0d8"
    building(b, area, y, h, wall, roof_colour="#b06a4a" if pub else "#4a90b0",
             doors={face: [(mx - 5.0, mx + 5.0, y + 9.6)], "x+": [((z0 + z1) / 2.0 - 4.0, (z0 + z1) / 2.0 + 4.0, y + 9.0)],
                    "x-": [((z0 + z1) / 2.0 - 4.0, (z0 + z1) / 2.0 + 4.0, y + 9.0)]},
             lights=WARM if pub else "#d8f8ff", floor_colour="#8a5a3a" if pub else "#dfeef0")
    for side, span in ((face, (mx - 5.0, mx + 5.0)), ("x+", ((z0 + z1) / 2.0 - 4.0, (z0 + z1) / 2.0 + 4.0)),
                       ("x-", ((z0 + z1) / 2.0 - 4.0, (z0 + z1) / 2.0 + 4.0))):
        threshold(b, area, side, span, y0=y)
    # the front: machines two high either side of the door, a row over it
    for sx in (-1.0, 1.0):
        for i in range(2):
            for j in range(2):
                cx = mx + sx * (8.2 + i * 6.2)
                _sheet(b, face, front, cx - 2.9, cx + 2.9, y + 0.2 + j * 6.0, y + 5.9 + j * 6.0,
                       "mg_washer%d" % (1 + (i + j) % 3), WHITE)
                _rig("drums", cx, y + j * 6.0 + 2.6, front + s * 0.16, face, 5.8)
    top = y + h + 1.2
    # the sign over the door
    _bx(b, mx - 12.0, mx + 12.0, top, top + 5.2, *sorted((front - s * 1.0, front)), INK)
    _sign(b, face, front, mx - 11.4, mx + 11.4, top + 0.6, top + 4.6, name, "#1a1424", neon, neon=True)
    _bx(b, mx - 5.6, mx + 5.6, y + 9.6, y + 10.2, *sorted((front, front + s * 3.2)), neon, collide=False, material="neon")
    # rails round the terrace; the way down in front on the west side, the
    # bridge up to the belt behind
    _rail(b, "z", x1 - 0.5, z0, z1, top, YELLOW)
    _rail(b, "x", front - s * 0.6, mx + 12.4, x1, top, YELLOW)
    _rail(b, "x", front - s * 0.6, x0, mx - 12.4, top, YELLOW)
    _rail(b, "x", back + s * 0.6, x0, x1, top, YELLOW, gaps=((-198.0, -189.0),))
    lo, hi = sorted((front - s * 1.0, front - s * 8.0))
    _stairs(b, "x", x0 - 22.0, x0, lo, hi, y, top, "#8a939a", fill=y - 0.3, rise=1.25, nose=AMBER)
    _stairs(b, "z", back, -74.0 if s > 0 else 72.0, -197.4, -189.6, top, GALLERY, "#8a939a", fill=GALLERY - 8.0, rise=1.25,
            nose=AMBER)
    # the terrace: tables out of drums, umbrellas out of dishes
    for k, tx in enumerate((x0 + 9.0, x0 + 20.0, x1 - 8.0)):
        tz = back + s * 9.0
        b.cyl([tx, top + 1.5, tz], [4.4, 3.0, 4.4], CARS[(k * 4 + int(pub)) % len(CARS)])
        b.cyl([tx, top + 6.0, tz], [0.4, 6.0, 0.4], GUN, collide=False)
        b.cone([tx, top + 9.4, tz], [9.0, 1.8, 9.0], ("#d8322a", "#f6c21e", "#1fa396")[k], collide=False)
        _rig("drinkers", tx, top, tz, k + (0 if pub else 10))
    b.mark("perch", x1 - 8.0, top + 0.2, front - s * 5.0)
    if pub:
        # the bar along the back, bottles behind it, stools; a dryer for a stove
        zb = back + s * 6.4
        _bx(b, x0 + 8.0, x1 - 8.0, y + 0.4, y + 4.0, zb - 1.2, zb + 1.2, "#6a3a24", wrap="mg_sheet3")
        _bx(b, x0 + 7.4, x1 - 7.4, y + 4.0, y + 4.5, zb - 1.6, zb + 1.6, OCHRE)
        for j in range(2):
            _bx(b, x0 + 9.0, x1 - 9.0, y + 5.0 + j * 2.6, y + 5.3 + j * 2.6, back + s * 2.0 - 0.9, back + s * 2.0 + 0.9,
                "#5a3422")
            for i in range(12):
                bx = x0 + 10.4 + i * 1.95
                _bx(b, bx - 0.32, bx + 0.32, y + 5.3 + j * 2.6, y + 6.7 + j * 2.6, back + s * 2.3 - 0.32, back + s * 2.3 + 0.32,
                    ("#2f9a5a", "#c8842a", "#2a8ab8", "#d8322a", "#e6ee3a")[(i + j) % 5], collide=False)
        for i in range(5):
            b.cyl([x0 + 11.0 + i * 5.0, y + 0.4 + 1.25, zb + s * 3.4], [2.0, 2.5, 2.0], "#b8324a")
        _rig("barkeep", mx, y + 0.4, back + s * 3.9, 0.0 if s > 0 else math.pi)
        _rig("drinkers", x0 + 11.0, y + 0.4, front - s * 6.4, 5)
        b.cyl([x0 + 11.0, y + 0.4 + 1.5, front - s * 6.4], [4.0, 3.0, 4.0], "#1fa396")
    else:
        # rows of machines back to back down the room, a folding table
        for i in range(5):
            cx = x0 + 9.0 + i * 6.0
            _washer(b, cx, y + 0.4, back + s * 5.2, face, 5.4, (WHITE, "#ffe0ea", "#d8f0ff")[i % 3])
        for i in range(2):
            cx = x0 + 10.0 + i * 5.4
            _washer(b, cx, y + 0.4, front - s * 6.0, "z-" if face == "z+" else "z+", 5.4, "#e8f8e8")
        _bx(b, x1 - 14.0, x1 - 6.0, y + 0.4, y + 3.2, front - s * 7.4 - 1.6, front - s * 7.4 + 1.6, CREAM)
        for i in range(5):
            _bx(b, x1 - 13.4 + i * 1.5, x1 - 12.3 + i * 1.5, y + 3.2, y + 3.2 + 0.5 + 0.3 * (i % 3), front - s * 7.4 - 1.0,
                front - s * 7.4 + 1.0, CARS[i * 2])
        _sheet(b, "x-", x1 - 2.0, z0 + 3.0, z0 + 11.0, y + 3.0, y + 9.0, "mg_poster2")


def _washtower(b: ArenaArea, land: Land, x0: float, x1: float, z0: float, z1: float, floors: int, c: str,
               rng: random.Random) -> None:
    """A tower block: washing machines, floor on floor, each floor stood a
    little proud or a little back, a tank and an aerial on the roof."""
    base = min(land.height(px, pz) for px in (x0 + 1.0, x1 - 1.0) for pz in (z0 + 1.0, z1 - 1.0))
    s = 6.0
    y = base - 0.6
    nx, nz = int(round((x1 - x0) / s)), int(round((z1 - z0) / s))
    for j in range(floors):
        d = 0.35 * ((j * 5) % 3) - 0.35
        y1 = base + (j + 1) * s
        _bx(b, x0 - d, x1 + d, y, y1, z0 - d, z1 + d, c if j % 2 == 0 else _shade(c, -0.1), studs=(j == floors - 1))
        yy = base + j * s
        for side, at, lo, n in (("z-", z0 - d, x0, nx), ("z+", z1 + d, x0, nx), ("x-", x0 - d, z0, nz), ("x+", x1 + d, z0, nz)):
            if j < 3:
                for i in range(n):
                    u = lo + (i + 0.5) * s
                    kind = 1 + rng.randint(0, 2)
                    _sheet(b, side, at, u - 2.8, u + 2.8, yy + 0.2, yy + 5.8, "mg_washer%d" % kind, WHITE)
                    if (i + j) % 2 == 0:
                        _rig("drums", *_out(side, at, u, yy + 2.6, 0.17), side, 5.6)
            else:
                for i in range(max(1, n // 2)):
                    w = n * s / max(1, n // 2)
                    u = lo + (i + 0.5) * w
                    _sheet(b, side, at, u - w / 2.0 + 0.2, u + w / 2.0 - 0.2, yy + 0.2, yy + 5.8, "mg_washwall", WHITE)
        y = y1
    top = y
    cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    b.cyl([cx - 2.0, top + 2.4, cz + 1.0], [5.0, 4.8, 5.0], CARS[int(abs(x0)) % len(CARS)])
    b.cone([cx - 2.0, top + 5.8, cz + 1.0], [5.6, 2.0, 5.6], GUN, collide=False)
    b.cyl([cx + 3.0, top + 4.0, cz - 2.6], [0.4, 8.0, 0.4], GUN, collide=False)
    for k in range(3):
        _bx(b, cx + 1.4 + 0.4 * k, cx + 4.6 - 0.4 * k, top + 5.0 + k, top + 5.2 + k, cz - 2.7, cz - 2.5, "#c8d0d8")
    _keep(rect(x0 - 2.0, x1 + 2.0, z0 - 2.0, z1 + 2.0))


# ============================================================= the submarine
def _submarine(b: ArenaArea, land: Land, rng: random.Random) -> None:
    """The submarine: how it got here nobody will say.  Lane a runs in at the
    cut end of its stern and out at its bow; the deck on top is the start of
    the high road, the sail the best view in the west."""
    x0, x1 = TUNNEL_1
    z = -104.0
    g = STREET
    hull, low, frame = "#1f7a78", "#a83a2a", "#d8c23a"
    n = 8
    d = (x1 - x0) / n
    doors = (2, 5)
    for i in range(n):
        a, e = x0 + i * d, x0 + (i + 1) * d
        c = hull if i % 2 else "#238582"
        for s in (-1.0, 1.0):
            w0, w1 = sorted((z + s * 11.0, z + s * 13.0))
            if i in doors:
                _bx(b, a, a + 0.8, g - 1.0, 26.5, w0, w1, YELLOW, wrap="hazard")
                _bx(b, e - 0.8, e, g - 1.0, 26.5, w0, w1, YELLOW, wrap="hazard")
                _bx(b, a, e, 26.5, 32.0, w0, w1, c, wrap="mg_sheet1")
            else:
                _bx(b, a, e, g - 1.0, 21.0, w0, w1, low if i % 2 else "#983426", wrap="mg_sheet1")
                _bx(b, a, e, 21.0, 21.6, w0 - 0.12, w1 + 0.12, CREAM)
                _bx(b, a, e, 21.6, 32.0, w0, w1, c, wrap="mg_sheet1")
                for side, at in (("z+", w1), ("z-", w0)):
                    u = (a + e) / 2.0
                    p = _out(side, at, u, 26.4, 0.12)
                    b.cyl(list(p), [3.4, 0.4, 3.4], OCHRE, r=[math.pi / 2.0, 0.0, 0.0], material="metal", collide=False)
                    p = _out(side, at, u, 26.4, 0.3)
                    b.cyl(list(p), [2.4, 0.14, 2.4], "#ffd98a", r=[math.pi / 2.0, 0.0, 0.0], material="neon", collide=False)
            w0, w1 = sorted((z + s * 8.6, z + s * 11.6))
            _bx(b, a, e, 32.0, 34.6, w0, w1, c, wrap="mg_sheet1")
            # a rib inside, and what runs along it
            r0, r1 = sorted((z + s * 10.2, z + s * 11.0))
            _bx(b, a - 0.5, a + 0.5, g, 32.0, r0, r1, frame)
            r0, r1 = sorted((z + s * 10.5, z + s * 11.0))
            if i not in doors:
                _bx(b, a + 0.5, e - 0.5, 29.4, 30.0, r0, r1, "#d87a3a", collide=False)
                _bx(b, a + 0.5, e - 0.5, 28.2, 28.6, r0, r1, "#5cbf3a", collide=False)
        _bx(b, a, e, 34.0, GALLERY, z - 8.6, z + 8.6, "#2c4a4c" if i % 2 else "#335456", studs=True)
        _bx(b, a - 0.5, a + 0.5, 32.6, 34.0, z - 8.6, z + 8.6, frame)
        _bx(b, a + d / 2.0 - 3.0, a + d / 2.0 + 3.0, 33.6, 34.05, z - 0.8, z + 0.8, ("#ff5a4a", "#ffe8b0")[i % 2], collide=False,
            material="neon")
    # what is still in it: the bunks, the gauges, the wheel
    for s, i in ((-1.0, 0), (1.0, 0), (-1.0, 7), (1.0, 3), (-1.0, 4)):
        a = x0 + i * d + 1.0
        w0, w1 = sorted((z + s * 7.8, z + s * 10.2))
        for lv in range(2):
            _bx(b, a, a + 7.0, g + 1.4 + lv * 4.2, g + 2.0 + lv * 4.2, w0, w1, "#8a6a4a")
            _bx(b, a, a + 7.0, g + 2.0 + lv * 4.2, g + 2.6 + lv * 4.2, w0, w1, ("#2a5fd0", "#d8322a")[lv])
        for px in (a, a + 6.6):
            _bx(b, px, px + 0.4, g, g + 8.0, *sorted((z + s * 7.6, z + s * 8.0)), GUN)
    for i, s in ((3, -1.0), (6, 1.0), (1, 1.0), (6, -1.0), (1, -1.0)):
        a = x0 + i * d
        side = "z+" if s < 0 else "z-"
        _sheet(b, side, z + s * 11.0, a + 1.2, a + d - 1.2, g + 3.0, g + 8.6, "mg_gauges", neon=False)
        _rig("gauges", a + d / 2.0, g + 5.8, z + s * 10.7, side)
    # the ends: a ring of hazard paint where it was cut
    for x, s in ((x0, -1.0), (x1, 1.0)):
        a, e = sorted((x, x + s * 1.4))
        for sz in (-1.0, 1.0):
            w0, w1 = sorted((z + sz * 11.4, z + sz * 13.6))
            _bx(b, a, e, g - 0.4, 32.6, w0, w1, YELLOW, wrap="hazard")
            w0, w1 = sorted((z + sz * 8.2, z + sz * 11.4))
            _bx(b, a, e, 31.6, 35.2, w0, w1, YELLOW, wrap="hazard")
        _bx(b, a, e, 33.6, GALLERY + 0.7 if s < 0 else GALLERY, z - 8.2, z + 8.2, YELLOW, wrap="hazard")
    _sign(b, "z+", z + 13.0, -211.0, -201.4, 28.0, 31.4, "H.M.S. UNSINKABLE", "#1f7a78", CREAM, proud=0.14)
    _sign(b, "z-", z - 13.0, -211.0, -201.4, 28.0, 31.4, "H.M.S. UNSINKABLE", "#1f7a78", CREAM, proud=0.14)
    # the sail, a flight up its back, the periscope
    _bx(b, -216.0, -200.0, GALLERY, 48.0, z - 3.0, z + 3.0, "#d8a02a", wrap="mg_sheet2", studs=True)
    _stairs(b, "x", -232.0, -216.0, z - 3.0, z + 3.0, GALLERY, 48.0, "#b88a24", fill=GALLERY, rise=1.2, nose=ACID)
    for sz in (-1.0, 1.0):
        _bx(b, -216.0, -200.0, 48.0, 50.2, z + sz * 2.8 - 0.2, z + sz * 2.8 + 0.2, "#b88a24")
    _bx(b, -200.4, -200.0, 48.0, 50.2, z - 2.6, z + 2.6, "#b88a24")
    _bx(b, -199.6, -196.0, 42.0, 43.0, z - 7.0, z + 7.0, "#b88a24")
    b.mark("perch", -207.0, 48.2, z)
    _rig("periscope", -203.0, 48.0, z)
    # rails down the deck; the landing from the fridges on the north side
    for sz, gaps in ((-1.0, ((-220.0, -210.0),)), (1.0, ((-182.0, -171.0),))):
        _rail(b, "x", z + sz * 8.3, x0 + 1.0, x1, GALLERY, "#d8c23a", gaps=gaps)
    _rail(b, "z", x1 - 0.4, z - 8.0, z + 8.0, GALLERY, "#d8c23a")
    _bx(b, -220.0, -211.2, 31.6, GALLERY, z - 21.0, z - 8.66, "#dfe9ee", studs=True)
    _bx(b, -219.0, -217.6, g - 1.0, 31.6, z - 20.0, z - 18.6, GUN)
    for i in range(16):
        # fridges, face up, a step each
        a = -176.0 - i * 2.2
        yy = g + (i + 1) * 1.25
        _bx(b, a - 2.2, a, g - 0.5, yy, z - 21.0, z - 13.0, ("#eef4f6", "#d8e8ec", "#cfe0e8")[i % 3], studs=True)
        if i % 3 == 1:
            _bx(b, a - 2.24, a - 2.0, yy - 0.9, yy - 0.5, z - 20.0, z - 14.0, CYAN, collide=False, material="neon")
    # the anchor on its chain, the screw stood up as a monument
    _bx(b, -166.0, -165.0, g, g + 7.0, z + 15.5, z + 16.5, "#5a5560")
    _bx(b, -168.4, -162.6, g + 0.2, g + 1.4, z + 15.4, z + 16.6, "#5a5560")
    _bx(b, -167.4, -163.6, g + 5.4, g + 6.2, z + 15.6, z + 16.4, "#5a5560")
    px, pz = -256.4, z - 24.3
    pg = land.height(px, pz)
    _bx(b, px - 4.0, px + 4.0, pg - 1.0, pg + 2.0, pz - 4.0, pz + 4.0, "#6a6472", studs=True)
    _bx(b, px - 0.9, px + 0.9, pg + 2.0, pg + 9.0, pz - 0.9, pz + 0.9, GUN)
    _rig("screw", px, pg + 9.6, pz)
    _rig("drips", -206.0, 33.8, z, (-240.0, -172.0, z - 8.0, z + 8.0), g)
    _keep(rect(-262.0, -160.0, z - 28.0, z + 18.0))


# ============================================================ the cube canyon
def _canyon(b: ArenaArea, land: Land, rng: random.Random) -> None:
    """The cube canyon: lane b runs between two cliffs of crushed cars with
    more of them laid across the top.  One of the cubes is still honking."""
    x0, x1 = TUNNEL_1
    z = 104.0
    g = STREET
    a0, a1 = x0 - 4.0, x1 + 4.0
    # the cliffs: a gap through each to get at the line, a terrace along the
    # outside level with the top, and the flight up to it
    gap = (-210.0, -200.0)
    for s in (-1.0, 1.0):
        n0, n1 = sorted((z + s * 13.0, z + s * 24.0))
        o0, o1 = sorted((z + s * 24.0, z + s * 32.0))
        out, inn = ("z-", "z+") if s < 0 else ("z+", "z-")
        _stack(b, a0, gap[0], g - 1.0, GALLERY, n0, n1, inn + " x- x+", rng, cw=9.0, ch=5.25, flush="x+")
        _stack(b, gap[1], a1, g - 1.0, GALLERY, n0, n1, inn + " x- x+", rng, cw=9.0, ch=5.25, flush="x- x+")
        _stack(b, gap[1], a1, g - 1.0, GALLERY, o0, o1, out + " x- x+", rng, cw=9.0, ch=5.25, flush="x- x+ z-" if s < 0 else "x-")
        _bx(b, -213.0, gap[0], g - 1.0, GALLERY, o0, o1, "#5a4a4e", wrap="mg_cube3", studs=True)
        for w0, w1, face in ((n0, n1, inn), (o0, o1, out)):
            _stack(b, gap[0], gap[1], 27.0, GALLERY, w0, w1, face, rng, cw=10.0, ch=4.5)
            _bx(b, gap[0], gap[1], 26.4, 27.0, w0, w1, YELLOW, wrap="hazard")
        _stairs(b, "x", -213.0, -248.2, o0, o1, g, GALLERY, "#8a6a7a" if s < 0 else "#6a7a8a", fill=g - 0.6, rise=1.25,
                nose=PINK)
    for k in range(5):
        # cubes nobody has stacked yet, along the foot of the south side
        cx = -196.0 + k * 8.4
        cg = land.height(cx, z + 37.0)
        _cube(b, cx - 3.6, cx + 3.6, cg - 1.0, cg + 5.0 + (k % 2) * 3.0, z + 33.4, z + 40.6, rng)
    # the roof: girders across, cubes on them, a windscreen here and there
    n = 8
    d = (x1 - x0) / n
    for i in range(n + 1):
        gx = x0 + i * d
        _bx(b, gx - 0.7, gx + 0.7, 31.4, 33.0, z - 13.0, z + 13.0, YELLOW, wrap="hazard")
    for i in range(n):
        a, e = x0 + i * d, x0 + (i + 1) * d
        for k in range(3):
            w0 = z - 12.54 + k * 25.08 / 3.0
            if (i + k) % 4 == 1:
                _bx(b, a, e, 34.6, GALLERY, w0, w0 + 8.36, "#a8e4f0", material="glass", alpha=0.36)
                _bx(b, a, e, 33.0, 34.6, w0, w0 + 0.7, GUN)
                _bx(b, a, e, 33.0, 34.6, w0 + 7.66, w0 + 8.36, GUN)
                b.box([(a + e) / 2.0 + 2.0, 25.0, w0 + 4.3], [d * 0.7, 18.0, 5.0], "#fff0c0", collide=False,
                      material="neon", alpha=0.08)
            else:
                part = _bx(b, a, e, 33.0, GALLERY, w0, w0 + 8.36, CARS[(i * 4 + k * 7) % len(CARS)],
                           wrap="mg_cube%d" % (1 + (i + k) % 4))
                part["st"] = 1
        if (i + 1) % 4 != 1:
            _bx(b, (a + e) / 2.0 - 3.0, (a + e) / 2.0 + 3.0, 32.55, 33.05, z - 0.7, z + 0.7, ("#ffd06a", "#ff7a5a")[i % 2],
                collide=False, material="neon")
        for s in (-1.0, 1.0):
            _rig("blinkers", a + d * 0.3, g + 6.0 + 5.0 * (i % 2), z + s * 12.6, i * 2 + int(s > 0))
    # the ends, and the name of the place
    for x, s in ((x0, -1.0), (x1, 1.0)):
        side = "x-" if s < 0 else "x+"
        _bx(b, *sorted((x + s * 0.7, x + s * 3.9)), 30.0, GALLERY, z - 12.5, z + 12.5, "#4a3a38", wrap="mg_scrap1")
        _sign(b, side, x + s * 3.9, z - 10.0, z + 10.0, 31.0, 35.0, "CUBE CANYON", INK, "#ff8a5a", neon=True)
    b.mark("perch", -190.0, GALLERY + 0.2, z + 6.0)
    # the one that is still honking
    _rig("honker", -186.0, g + 3.6, z - 12.4)
    _keep(rect(a0 - 4.0, a1 + 4.0, z - 34.0, z + 44.0))


# ================================================================ the parvis
def _parvis(b: ArenaArea, land: Land, rng: random.Random) -> None:
    """The paving round the cathedral: the bath-tub fountain under the north
    cab, giant chess under the south one, swap stalls, lamps out of traffic
    lights, marigolds in tyres."""
    y = STREET
    # five baths, each running over into the next
    for k, (x0, x1, z0, z1, h, c) in enumerate(((-6.0, 1.0, -81.0, -77.6, 7.0, WHITE), (-1.0, 6.0, -77.0, -73.6, 5.2, "#f8c8d0"),
                                                (4.0, 11.0, -81.0, -77.6, 3.6, "#c8e8d8"), (-5.0, 2.0, -73.0, -69.6, 2.4, "#bfe4ea"),
                                                (5.0, 12.0, -73.0, -69.6, 1.4, "#fff0c0"))):
        _bx(b, x0 + 0.8, x1 - 0.8, y, y + h, z0 + 0.6, z1 - 0.6, "#6a8a94")
        _bx(b, x0, x1, y + h, y + h + 1.5, z0, z1, c)
        _bx(b, x0 + 0.45, x1 - 0.45, y + h + 1.44, y + h + 1.56, z0 + 0.45, z1 - 0.45, "#4ac8e8", collide=False)
        _bx(b, x0 + 0.2, x0 + 0.6, y + h + 1.5, y + h + 2.7, (z0 + z1) / 2.0 - 0.2, (z0 + z1) / 2.0 + 0.2, "#d8dce2",
            collide=False)
        _rig("baths", x1 - 0.2, y + h + 1.5, (z0 + z1) / 2.0, h)
    # the chess: sparking plugs against taps, on a board of number plates
    for i in range(6):
        for k in range(6):
            x0, z0 = -7.5 + i * 3.6, 63.8 + 2.6 + k * 2.5
            _bx(b, x0, x0 + 3.6, y - 0.05, y + 0.07, z0, z0 + 2.5, "#f6e9cf" if (i + k) % 2 else "#2a2430", collide=False)
    for k, (i, j, c) in enumerate(((0, 1, CREAM), (1, 0, CREAM), (2, 2, CREAM), (4, 1, CREAM), (5, 4, "#b8322a"), (3, 5, "#b8322a"),
                                   (1, 4, "#b8322a"), (4, 3, "#b8322a"))):
        cx, cz = -7.5 + i * 3.6 + 1.8, 66.4 + j * 2.5 + 1.25
        b.cyl([cx, y + 0.6, cz], [1.7, 1.2, 1.7], GUN)
        b.cyl([cx, y + 1.9 + 0.2 * (k % 3), cz], [1.0, 1.8 + 0.4 * (k % 3), 1.0], c)
        _bx(b, cx - 0.6, cx + 0.6, y + 2.8 + 0.4 * (k % 3), y + 3.5 + 0.4 * (k % 3), cz - 0.6, cz + 0.6, c)
    _rig("chess", 3.3, y, 73.9)
    # traffic lights that have taken root
    for k, (x, z) in enumerate(((-70.0, -66.0), (-34.0, -94.0), (46.0, -93.0), (72.0, -70.0), (-70.0, 66.0), (-34.0, 94.0),
                                (46.0, 93.0), (72.0, 70.0), (-78.0, -12.0), (-78.0, 12.0), (74.0, -13.0), (74.0, 13.0))):
        if not off_lines(LANES, x, z, 1.0, 9.0):
            continue
        g = land.height(x, z)
        _lamptree(b, x, g, z, k)
        _keep(rect(x - 3.0, x + 3.0, z - 3.0, z + 3.0))
    # the swap stalls, out along the north and south sides
    goods = ("RADIOS", "ODD SHOES", "KEYS CUT", "HALF A BIKE", "TOASTERS", "SPRINGS")
    for k, (x, z, face) in enumerate(((-58.0, -92.0, "z+"), (30.0 - 4.0, -99.0 + 6.0, "z+"), (60.0, -90.0, "z+"),
                                      (-58.0, 92.0, "z-"), (-22.0 - 14.0, 86.5, "z-"), (60.0, 90.0, "z-"))):
        if not off_lines(LANES, x, z, 5.0, 8.0):
            continue
        _stall(b, x, land.height(x, z), z, face, goods[k], k, rng)
        _keep(rect(x - 6.0, x + 6.0, z - 4.0, z + 5.0))
    # tyres planted up, along the ways to the north and south doors
    for s in (-1.0, 1.0):
        for k, (x, z) in enumerate(((-27.6, 88.0), (-27.6, 80.0), (56.0, 71.0), (62.0, 79.0), (56.0, 96.0))):
            zz = s * z
            if blocked_by(KEEP[-1:], x, zz, 1.0) or not off_lines(LANES, x, zz, 2.0, 8.0):
                continue
            _planter(b, x, land.height(x, zz), zz, k + int(s > 0) * 3)


def _lamptree(b: ArenaArea, x: float, y: float, z: float, seed: int) -> None:
    """A traffic light that has grown: a trunk, branches, a head on each."""
    b.cyl([x, y + 6.5, z], [0.9, 13.0, 0.9], "#3a4a42", material="metal")
    b.cyl([x, y + 0.4, z], [2.6, 0.8, 2.6], GUN)
    for k in range(5):
        a = k * 1.2566 + seed
        h = 8.0 + 1.5 * k
        r = 1.0
        hx, hz = x + math.cos(a) * r, z + math.sin(a) * r
        b.box([(x + hx) / 2.0, y + h - 0.4, (z + hz) / 2.0], [r, 0.3, 0.3], "#3a4a42", r=[0.0, -a, 0.0], collide=False)
        _bx(b, hx - 0.62, hx + 0.62, y + h - 1.4, y + h + 1.6, hz - 0.62, hz + 0.62, INK, collide=False)
        _rig("signals", hx, y + h + 0.1, hz, seed * 5 + k)


def _stall(b: ArenaArea, x: float, y: float, z: float, face: str, name: str, seed: int, rng: random.Random) -> None:
    """A swap stall: a counter, two posts, a bonnet for a roof, its stock."""
    out = 1.0 if face.endswith("+") else -1.0
    c = CARS[(seed * 3 + 1) % len(CARS)]
    _bx(b, x - 5.0, x + 5.0, y, y + 3.0, z - 1.4, z + 1.4, _shade(c, -0.3), wrap="mg_sheet3")
    _bx(b, x - 5.4, x + 5.4, y + 3.0, y + 3.4, z - 1.8, z + 1.8, CREAM)
    for sx in (-4.8, 4.2):
        _bx(b, x + sx, x + sx + 0.6, y + 3.4, y + 9.0, z - out * 1.4 - 0.3, z - out * 1.4 + 0.3, GUN)
    b.box([x, y + 9.4, z + out * 0.4], [11.6, 0.6, 6.0], c, r=[out * 0.16, 0.0, 0.0], collide=False)
    _sheet(b, face, z + out * 1.4, x - 4.4, x + 4.4, y + 1.0, y + 2.6, sign_decal(name, INK, ACID, 8.8 / 1.6), INK)
    for k in range(6):
        s = 0.7 + 0.35 * ((k * 7 + seed) % 3)
        px = x - 4.0 + k * 1.6
        _bx(b, px - s / 2.0, px + s / 2.0, y + 3.4, y + 3.4 + s, z - s / 2.0, z + s / 2.0, CARS[(k * 4 + seed * 5) % len(CARS)])
    _rig("traders", x, y, z - out * 3.0, 0.0 if out > 0 else math.pi, seed)


def _planter(b: ArenaArea, x: float, y: float, z: float, seed: int) -> None:
    """A tyre planted up with whatever would grow in it."""
    b.cyl([x, y + 0.8, z], [5.0, 1.6, 5.0], TYRE)
    b.cyl([x, y + 1.62, z], [3.6, 0.1, 3.6], "#4a3426", collide=False)
    c = ("#ff9a2a", "#ffd23a", "#ff5fa2", "#f4f0ff", "#ff5a3a", "#b06aff")[seed % 6]
    for k in range(7):
        a = k * 0.9 + seed
        r = 0.4 + 0.18 * k
        px, pz = x + math.cos(a) * r, z + math.sin(a) * r
        h = 1.1 + 0.3 * ((k * 5) % 3)
        _bx(b, px - 0.09, px + 0.09, y + 1.6, y + 1.6 + h, pz - 0.09, pz + 0.09, "#3f8a3a", collide=False)
        _bx(b, px - 0.38, px + 0.38, y + 1.6 + h, y + 2.1 + h, pz - 0.38, pz + 0.38, c, collide=False)


# ============================================================ omnibus village
BUS_H = 9.0


def _bus(b: ArenaArea, x0: float, x1: float, y: float, z0: float, z1: float, c: str, trim: str = CREAM, name: str = "",
         axis: str = "x", decks: int = 1, wheels: bool = True) -> float:
    """A bus nobody rides in any more: solid, its windows painted on.
    Returns the height of its roof."""
    yy = y
    if wheels:
        yy = y + 1.3
        ins = 0.7
        if axis == "x":
            _bx(b, x0 + ins, x1 - ins, y, yy, z0 + ins, z1 - ins, INK)
        else:
            _bx(b, x0 + ins, x1 - ins, y, yy, z0 + ins, z1 - ins, INK)
        for u in (0.16, 0.8):
            for s in (0, 1):
                if axis == "x":
                    p = [x0 + (x1 - x0) * u, y + 1.7, (z0 - 0.06) if s == 0 else (z1 + 0.06)]
                    r = [math.pi / 2.0, 0.0, 0.0]
                else:
                    p = [(x0 - 0.06) if s == 0 else (x1 + 0.06), y + 1.7, z0 + (z1 - z0) * u]
                    r = [0.0, 0.0, math.pi / 2.0]
                b.cyl(p, [3.4, 0.5, 3.4], TYRE, r=r, collide=False)
                b.cyl(p, [1.6, 0.6, 1.6], "#d8dce2", r=r, collide=False, material="metal")
    for d in range(decks):
        h = BUS_H - 1.3 if d == 0 else 7.0
        _bx(b, x0, x1, yy, yy + h, z0, z1, c, studs=(d == decks - 1))
        if axis == "x":
            _sheet(b, "z-", z0, x0 + 1.0, x1 - 1.0, yy + 2.0, yy + h - 0.8, "mg_buswin")
            _sheet(b, "z+", z1, x0 + 1.0, x1 - 1.0, yy + 2.0, yy + h - 0.8, "mg_buswin")
        else:
            _sheet(b, "x-", x0, z0 + 1.0, z1 - 1.0, yy + 2.0, yy + h - 0.8, "mg_buswin")
            _sheet(b, "x+", x1, z0 + 1.0, z1 - 1.0, yy + 2.0, yy + h - 0.8, "mg_buswin")
        _bx(b, x0 - 0.12, x1 + 0.12, yy + 1.1, yy + 1.7, z0 - 0.12, z1 + 0.12, trim)
        yy += h
    ends = (("x-", x0, z0, z1), ("x+", x1, z0, z1)) if axis == "x" else (("z-", z0, x0, x1), ("z+", z1, x0, x1))
    for k, (side, at, u0, u1) in enumerate(ends):
        _sheet(b, side, at, u0 + 0.6, u1 - 0.6, y + 1.5, y + BUS_H - 0.4, "mg_busface" if k else "mg_busback")
        if name:
            _sign(b, side, at, u0 + 1.2, u1 - 1.2, yy - 1.5, yy - 0.3, name, INK, AMBER, neon=True, proud=0.2)
    return yy


def _village(b: ArenaArea, land: Land, rng: random.Random) -> None:
    """Omnibus Village: people live here.  A cafe in a double-decker that has
    served breakfast since the day it broke down outside, flats of buses
    stacked three high, a library in a bendy half, bath-tub allotments, a
    propeller for the electric -- and a bus stop, with a queue."""
    y = PADS["village"]
    # ---- the cafe: a double-decker you can walk into
    x0, x1, z0, z1 = 8.0, 50.0, -149.0, -139.0
    red, cream = "#d8322a", CREAM
    _bx(b, x0, x1, y - 0.6, y + 0.5, z0, z1, "#3a2a2a")
    _bx(b, x0 + 1.0, x1 - 1.0, y + 0.5, y + 0.6, z0 + 1.0, z1 - 1.0, "#e8d8b8", collide=False)
    doors = ((14.0, 21.0), (36.0, 43.0))
    _patch_bus(b, "x", z1 - 0.8, z1, x0, x1, y + 0.5, y + 9.6, doors, red, cream)
    _patch_bus(b, "x", z0, z0 + 0.8, x0, x1, y + 0.5, y + 9.6, ((24.0, 31.0),), red, cream)
    for a, e in ((x0, x0 + 0.8), (x1 - 0.8, x1)):
        _bx(b, a, e, y + 0.5, y + 9.6, z0 + 0.8, z1 - 0.8, red)
    _sheet(b, "x+", x1, z0 + 0.8, z1 - 0.8, y + 1.2, y + 9.2, "mg_busface")
    _sheet(b, "x-", x0, z0 + 0.8, z1 - 0.8, y + 1.2, y + 9.2, "mg_busback")
    for u in (13.0, 40.0, 46.0):
        for zz in (z0 - 0.1, z1 + 0.1):
            if not any(d0 - 2.0 < u < d1 + 2.0 for d0, d1 in doors) or zz < z0:
                b.cyl([u, y + 1.4, zz], [3.6, 0.5, 3.6], TYRE, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
                b.cyl([u, y + 1.4, zz], [1.7, 0.62, 1.7], "#d8dce2", r=[math.pi / 2.0, 0.0, 0.0], collide=False, material="metal")
    up = y + 11.0
    _bx(b, x0, x1, y + 9.6, up, z0, z1, cream, studs=True)
    # the counter, the urn, the pie case, stools, the menu
    _bx(b, 9.6, 12.8, y + 0.5, y + 4.0, z0 + 1.4, z1 - 3.4, "#8a4a3a", wrap="mg_sheet3")
    _bx(b, 9.4, 13.2, y + 4.0, y + 4.4, z0 + 1.2, z1 - 3.2, cream)
    b.cyl([11.0, y + 5.4, z0 + 2.6], [1.6, 2.0, 1.6], "#d8dce2", material="metal", collide=False)
    _rig("steam", 11.0, y + 6.6, z0 + 2.6, 0)
    _bx(b, 10.0, 12.2, y + 4.4, y + 5.9, z0 + 4.6, z0 + 6.4, "#a8dce8", material="glass", alpha=0.4, collide=False)
    _sheet(b, "x+", x0 + 0.8, z0 + 2.0, z1 - 2.0, y + 5.6, y + 9.0, "mg_menu")
    for tx, tz in ((27.5, z1 - 2.4), (46.0, z0 + 2.6)):
        _bx(b, tx - 1.4, tx + 1.4, y + 0.5, y + 3.0, tz - 0.9, tz + 0.9, "#4a4450")
    _rig("cook", 9.9, y + 0.5, z0 + 3.4)
    # on the roof: rails, tables, the sign that turns
    _rail(b, "x", z0 + 0.5, x0, x1, up, red)
    _rail(b, "x", z1 - 0.5, x0, x1, up, red)
    _rail(b, "z", x0 + 0.5, z0, z1, up, red)
    _stairs(b, "x", x1 + 22.0, x1, z0 + 1.0, z1 - 1.0, y, up, "#a8784a", fill=y - 0.4, rise=1.25, nose=AMBER)
    for k, tx in enumerate((14.0, 38.0, 45.0)):
        b.cyl([tx, up + 1.4, -144.0], [3.6, 2.8, 3.6], ("#1fa396", "#f6c21e", "#2a5fd0")[k])
        _rig("drinkers", tx, up, -144.0, 20 + k)
    _bx(b, 25.0, 27.0, up, up + 3.0, -145.0, -143.0, GUN)
    _rig("breakfast", 26.0, up + 3.0, -144.0)
    b.mark("perch", 32.0, up + 0.2, -144.0)
    # the awning, tables on the square
    for i in range(7):
        a = x0 + i * 6.0
        b.box([a + 3.0, y + 9.0, z1 + 2.4], [6.0, 0.3, 5.0], (red, cream)[i % 2], r=[0.14, 0.0, 0.0], collide=False)
    for a in (x0 + 0.6, 28.5, x1 - 1.0):
        _bx(b, a, a + 0.5, y, y + 8.5, z1 + 4.4, z1 + 4.9, GUN)
    for k, tx in enumerate((11.0, 25.0, 31.5, 47.0)):
        tz = z1 + 9.0
        b.cyl([tx, y + 1.4, tz], [4.0, 2.8, 4.0], CARS[(k * 4 + 2) % len(CARS)])
        _rig("breakfasters", tx, y, tz, k)
    _keep(rect(x0 - 3.0, x1 + 24.0, z0 - 3.0, z1 + 14.0))
    # ---- the flats: three buses, one on another, crossways
    gx, gz = -84.0, -176.0
    g = min(land.height(gx + dx, gz + dz) for dx in (-16.0, 16.0) for dz in (-4.0, 4.0))
    r1 = _bus(b, gx - 17.0, gx + 17.0, g, gz - 4.6, gz + 4.6, "#1f8a4a", name="22 HOME")
    r2 = _bus(b, gx - 17.0, gx - 7.8, r1, gz - 14.0, gz + 14.0, "#2a5fd0", name="7 UPSTAIRS", axis="z", wheels=False)
    r3 = _bus(b, gx - 17.0, gx + 13.0, r2, gz - 4.6, gz + 4.6, "#f0701e", name="149 PENTHOUSE", wheels=False)
    for px, pz in ((gx - 16.4, gz - 13.4), (gx - 9.4, gz - 13.4), (gx - 16.4, gz + 12.4), (gx - 9.4, gz + 12.4)):
        gg = land.height(px + 0.5, pz + 0.5)
        _bx(b, px, px + 1.0, gg - 0.4, r1, pz, pz + 1.0, GUN)
    for px in (gx + 10.0,):
        for pz in (gz - 3.6, gz + 2.6):
            _bx(b, px, px + 1.0, r1, r2, pz, pz + 1.0, GUN)
    # up: a flight to the first roof, another to the second, the last to the top
    gg = land.height(gx + 34.0, gz + 9.0)
    _stairs(b, "x", gx + 17.0 + 24.0, gx + 17.0, gz - 3.6, gz + 3.6, land.height(gx + 40.0, gz), r1, "#8a939a", fill=g - 0.6,
            rise=1.25, nose=AMBER)
    _stairs(b, "x", gx + 8.0, gx - 7.8, gz + 4.6, gz + 11.6, r1, r2, "#8a939a", fill=r1 - 1.2, rise=1.25, nose=AMBER)
    _bx(b, gx + 8.0, gx + 15.0, r1 - 1.2, r1, gz + 4.6, gz + 11.6, "#8a939a", studs=True)
    for px in (gx + 7.0, gx + 13.6):
        gg = land.height(px, gz + 11.0)
        _bx(b, px, px + 1.0, gg - 0.4, r1 - 1.2, gz + 10.2, gz + 11.2, GUN)
    _rail(b, "x", gz - 13.6, gx - 17.0, gx - 7.8, r2, YELLOW)
    _rail(b, "z", gx - 16.7, gz + 4.8, gz + 14.0, r2, YELLOW)
    b.mark("perch", gx - 12.4, r2 + 0.2, gz + 9.0)
    _rig("washing", gx + 13.0, r3 - 1.0, gz + 4.8, (-46.0, r1 + 3.0, -157.0), 9)
    _rig("smokes", gx + 8.0, r3 + 2.4, gz, 0)
    _bx(b, gx + 7.4, gx + 8.6, r3, r3 + 2.6, gz - 0.6, gz + 0.6, GUN)
    _keep(rect(gx - 20.0, gx + 44.0, gz - 17.0, gz + 17.0))
    # ---- the houses along the back lane, each with its bit of garden
    for k, (cx, cz, c, name) in enumerate(((-34.3, -214.4, "#f6c21e", "ROSE COTTAGE"), (6.3, -216.6, "#d8322a", "THE LIBRARY"),
                                           (46.4, -214.4, "#e4e6ea", "DUNROLLIN"), (86.4, -218.4, "#8248d4", "TERMINUS"))):
        w = 16.0
        g = max(land.height(cx + dx, cz + dz) for dx in (-15.0, 0.0, 15.0) for dz in (-4.0, 4.0))
        _bx(b, cx - w - 1.0, cx + w + 1.0, g - 4.0, g + 0.4, cz - 6.0, cz + 11.0, "#7a6a5a", studs=True)
        top = _bus(b, cx - w, cx + w, g + 0.4, cz - 4.6, cz + 4.6, c, name=name)
        _bx(b, cx - 9.0, cx - 7.8, top, top + 3.0, cz - 0.6, cz + 0.6, GUN)
        _rig("smokes", cx - 8.4, top + 3.0, cz, k + 1)
        b.box([cx + 4.0, g + 8.4, cz + 7.2], [14.0, 0.3, 5.4], (CREAM, "#1fa396", "#d8322a", ACID)[k], r=[0.16, 0.0, 0.0], collide=False)
        for px in (cx - 2.6, cx + 10.2):
            _bx(b, px, px + 0.5, g + 0.4, g + 8.0, cz + 9.4, cz + 9.9, GUN)
        for j in range(2):
            _planter(b, cx - 13.2 + j * 5.2, g + 0.4, cz + 8.2, j + k)
        _rig("neighbours", cx + 4.0, g + 0.4, cz + 7.4, k)
        _stairs(b, "z", cz + 11.0 + 5.0, cz + 11.0, cx - 6.0, cx + 1.0, max(g - 3.6, land.height(cx, cz + 17.0)), g + 0.4, "#8a7a6a",
                fill=g - 5.0, rise=1.2)
        _keep(rect(cx - w - 4.0, cx + w + 4.0, cz - 8.0, cz + 18.0))
    # ---- the propeller that makes the electric
    px, pz = 78.0, -178.0
    g = land.height(px, pz)
    _bx(b, px - 3.4, px + 3.4, g - 1.0, g + 2.0, pz - 3.4, pz + 3.4, "#6a6472", studs=True)
    _lattice(b, px - 2.0, px + 2.0, g + 2.0, g + 27.0, pz - 2.0, pz + 2.0, "#d8322a", piece=5.0, chord=0.6, solid=True)
    _bx(b, px - 1.6, px + 1.6, g + 27.0, g + 30.4, pz - 4.0, pz + 2.4, "#e4e6ea", material="metal")
    _rig("propeller", px, g + 28.8, pz + 3.2)
    _keep(rect(px - 5.0, px + 5.0, pz - 5.0, pz + 5.0))
    # ---- the allotments: baths, basins and one lavatory
    for i in range(4):
        for k in range(2):
            ax, az = 66.0 + i * 9.0, -146.0 + k * 11.0
            if not off_lines(LANES, ax, az, 5.0, 8.0):
                continue
            g = land.height(ax, az)
            _bx(b, ax - 3.2, ax + 3.2, g - 0.6, g + 2.0, az - 1.8, az + 1.8, (WHITE, "#f8c8d0", "#c8e8d8")[(i + k) % 3])
            _bx(b, ax - 2.7, ax + 2.7, g + 1.96, g + 2.08, az - 1.3, az + 1.3, "#5a4030", collide=False)
            for j in range(4):
                c = ("#5cbf3a", "#e0701e", "#8fd63a", "#c8262e")[(i + k * 2) % 4]
                s = 0.8 + 0.2 * (j % 2)
                _bx(b, ax - 2.2 + j * 1.3, ax - 2.2 + j * 1.3 + s, g + 2.05, g + 2.05 + s, az - 0.5, az - 0.5 + s, c)
            if k == 1:
                _rig("sunflowers", ax + 2.4, g + 2.0, az, i)
            _keep(rect(ax - 4.0, ax + 4.0, az - 3.0, az + 3.0))
    # ---- the stop, and the queue
    sx, sz = 34.0, -106.0
    g = land.height(sx, sz)
    b.cyl([sx, g + 4.5, sz], [0.6, 9.0, 0.6], GUN, material="metal")
    _bx(b, sx - 1.7, sx + 1.7, g + 8.2, g + 11.0, sz - 0.3, sz + 0.3, "#d8322a")
    for side in ("z+", "z-"):
        _sign(b, side, sz + (0.3 if side == "z+" else -0.3), sx - 1.6, sx + 1.6, g + 8.4, g + 10.8, "NEXT BUS: NEVER", "#d8322a", CREAM)
    _rig("queue", sx - 3.0, g, sz, 5)
    _keep(rect(sx - 18.0, sx + 3.0, sz - 3.0, sz + 3.0))
    # a tyre on a rope off a lamp post
    tx, tz = -58.0, -136.0
    g = land.height(tx, tz)
    for dx in (-5.0, 5.0):
        _bx(b, tx + dx - 0.4, tx + dx + 0.4, g - 0.4, g + 13.0, tz - 0.4, tz + 0.4, "#d8322a")
    _bx(b, tx - 5.4, tx + 5.4, g + 13.0, g + 13.8, tz - 0.4, tz + 0.4, "#d8322a")
    _rig("tyreswing", tx, g + 13.0, tz, g)
    _keep(rect(tx - 7.0, tx + 7.0, tz - 5.0, tz + 5.0))


def _patch_bus(b: ArenaArea, axis: str, at0: float, at1: float, lo: float, hi: float, y0: float, y1: float,
               doors: Sequence[Tuple[float, float]], c: str, trim: str) -> None:
    """A bus's side with its doors standing open: panel, windows, panel."""
    cur = lo
    spans = []
    for d0, d1 in sorted(doors):
        spans.append((cur, d0))
        cur = d1
        _bx(b, d0, d1, y0 + 8.2, y1, at0, at1, trim)
    spans.append((cur, hi))
    for a, e in spans:
        if e - a < 0.3:
            continue
        _bx(b, a, e, y0, y0 + 3.0, at0, at1, c)
        _bx(b, a, e, y0 + 7.6, y1, at0, at1, trim)
        n = max(1, int(round((e - a) / 5.0)))
        for i in range(n + 1):
            u = a + (e - a - 0.7) * i / n
            _bx(b, u, u + 0.7, y0 + 3.0, y0 + 7.6, at0, at1, c)
        m = (at0 + at1) / 2.0
        _bx(b, a + 0.7, e - 0.7, y0 + 3.0, y0 + 7.6, m - 0.12, m + 0.12, "#a8dce8", material="glass", alpha=0.3)


# ================================================================ the regret
COASTER_Z = 186.0
COASTER = ((-46.0, 24.0), (20.0, 62.0), (30.0, 64.0), (38.0, 60.0), (66.0, 32.0), (76.0, 27.2), (86.0, 27.0), (96.0, 31.0),
           (118.0, 49.0), (128.0, 53.0))


def _coaster_y(x: float) -> float:
    for (x0, y0), (x1, y1) in zip(COASTER, COASTER[1:]):
        if x <= x1:
            k = max(0.0, (x - x0) / (x1 - x0))
            return y0 + (y1 - y0) * (k * k * (3.0 - 2.0 * k) if abs(y1 - y0) > 20.0 else k)
    return COASTER[-1][1]


def _regret(b: ArenaArea, land: Land, rng: random.Random) -> None:
    """The Regret: what is left of a rollercoaster nobody rode twice.  The
    lift hill still climbs and so can you; the drop still drops; the second
    hill stops in mid-air over the river -- and one train has been rocking in
    the dip between them since the day it closed."""
    z = COASTER_Z
    red, cream = "#d8322a", CREAM
    pts = []
    x = COASTER[0][0]
    while x < COASTER[-1][0] + 0.01:
        pts.append((x, _coaster_y(x)))
        x += 4.0
    for (xa, ya), (xe, ye) in zip(pts, pts[1:]):
        run = math.hypot(xe - xa, ye - ya)
        p = math.atan2(ye - ya, xe - xa)
        for s in (-1.7, 1.7):
            b.box([(xa + xe) / 2.0, (ya + ye) / 2.0, z + s], [run + 0.3, 0.6, 0.6], red, r=[0.0, 0.0, p], collide=False)
        b.box([(xa + xe) / 2.0, (ya + ye) / 2.0 - 0.5, z], [0.7, 0.5, 3.9], cream, r=[0.0, 0.0, p], collide=False)
        b.box([(xa + xe) / 2.0, (ya + ye) / 2.0 - 0.95, z], [run + 0.2, 0.5, 1.8], cream, r=[0.0, 0.0, p], collide=False)
    # its legs, and the lattice between them
    k = 0
    x = -42.0
    while x <= 126.0:
        top = _coaster_y(x) - 1.4
        for s in (-3.0, 3.0):
            g = land.height(x, z + s)
            if top - g > 1.0:
                _bx(b, x - 0.5, x + 0.5, g - 0.4, top, z + s - 0.5, z + s + 0.5, cream)
        g = land.height(x, z)
        yy = g + 9.0
        while yy < top - 1.0:
            _bx(b, x - 0.35, x + 0.35, yy, yy + 0.7, z - 2.5, z + 2.5, cream, collide=yy < g + 9.5)
            if k % 2 == 0:
                b.box([x + 4.0, yy - 4.0, z - 3.0], [0.5, 11.6, 0.4], cream, r=[0.0, 0.0, 0.79], collide=False)
                b.box([x + 4.0, yy - 4.0, z + 3.0], [0.5, 11.6, 0.4], cream, r=[0.0, 0.0, -0.79], collide=False)
            yy += 9.0
        x += 8.0
        k += 1
    # the walkway up the lift hill, the crow's nest at the top; the one up
    # the second hill, out to the broken end
    g0 = land.height(-46.0, z + 7.0)
    _stairs(b, "x", -46.0, 18.0, z + 3.6, z + 10.4, g0, 62.0, "#a8784a", fill=None, rise=1.25, nose=AMBER)
    _bx(b, 18.0, 34.0, 60.4, 62.0, z + 3.6, z + 13.0, "#a8784a", studs=True)
    for px in (20.0, 31.0):
        gg = land.height(px, z + 11.0)
        _bx(b, px, px + 1.2, gg - 0.4, 60.4, z + 11.0, z + 12.2, cream)
    _rail(b, "x", z + 12.7, 18.0, 34.0, 62.0, red)
    _rail(b, "z", 33.7, z + 3.6, z + 12.4, 62.0, red)
    b.mark("perch", 28.0, 62.2, z + 8.0)
    g1 = land.height(84.0, z - 7.0)
    _stairs(b, "x", 84.0, 118.0, z - 10.4, z - 3.6, g1, 48.0, "#a8784a", fill=None, rise=1.3, nose=AMBER)
    _bx(b, 118.0, 134.0, 46.4, 48.0, z - 10.4, z - 3.6, "#a8784a", studs=True)
    for px in (120.0, 131.0):
        gg = land.height(px, z - 9.0)
        _bx(b, px, px + 1.2, gg - 0.4, 46.4, z - 9.8, z - 8.6, cream)
    _rail(b, "x", z - 10.1, 118.0, 134.0, 48.0, red)
    _rail(b, "z", 133.7, z - 9.8, z - 4.0, 48.0, red)
    b.mark("perch", 128.0, 48.2, z - 7.0)
    _rig("coaster", 81.0, 27.0, z)
    # the loop, standing on its own behind it, joined to nothing
    cx, cy, R = 66.0, land.height(66.0, 216.0) + 19.0, 18.0
    _bx(b, cx - 8.0, cx + 8.0, cy - 19.6, cy - 17.0, 209.0, 223.0, "#8a7a6a", studs=True)
    n = 24
    for i in range(n):
        a = (i + 0.03) * 2.0 * math.pi / n
        px, py = cx + math.sin(a) * R, cy - math.cos(a) * R
        zz = 216.0 + (i / float(n) - 0.5) * 7.0
        for s in (-1.7, 1.7):
            b.box([px, py, zz + s], [2.0 * R * math.sin(math.pi / n) + 0.7, 0.6, 0.6], red, r=[0.0, 0.0, a], collide=False)
        b.box([cx + math.sin(a) * (R + 0.5), cy - math.cos(a) * (R + 0.5), zz], [0.7, 0.5, 4.4], cream, r=[0.0, 0.0, a],
              collide=False)
    for sx in (-1.0, 1.0):
        gg = land.height(cx + sx * 21.0, 216.0)
        _bx(b, cx + sx * 21.0 - 0.8, cx + sx * 21.0 + 0.8, gg - 0.4, cy + 6.0, 215.2, 216.8, cream)
        _bx(b, cx + sx * 19.6 - 1.4, cx + sx * 19.6 + 1.4, cy - 0.5, cy + 0.5, 215.4, 216.6, cream, collide=False)
    _keep(rect(cx - 24.0, cx + 24.0, 208.0, 224.0))
    _keep(rect(-48.0, 136.0, z - 14.0, z + 15.0))
    # the station: a platform, a canopy, the name in bulbs, the queue
    y = PADS["regret"]
    x0, x1, z0, z1 = 34.0, 74.0, 146.0, 160.0
    _bx(b, x0, x1, y - 0.4, y + 2.4, z0, z1, "#8a5a3a", studs=True)
    _stairs(b, "x", x0 - 5.0, x0, z0 + 2.0, z1 - 2.0, y, y + 2.4, "#a8784a", fill=y - 0.4, rise=1.2)
    _stairs(b, "x", x1 + 5.0, x1, z0 + 2.0, z1 - 2.0, y, y + 2.4, "#a8784a", fill=y - 0.4, rise=1.2)
    for px in (x0 + 1.0, (x0 + x1) / 2.0 - 0.5, x1 - 2.0):
        for pz in (z0 + 0.8, z1 - 1.8):
            _bx(b, px, px + 1.0, y + 2.4, y + 12.4, pz, pz + 1.0, cream)
    for i in range(8):
        a = x0 - 2.0 + i * (x1 - x0 + 4.0) / 8.0
        _bx(b, a, a + (x1 - x0 + 4.0) / 8.0, y + 12.4, y + 13.6, z0 - 1.6, z1 + 1.6, (red, cream)[i % 2], studs=True)
    _bx(b, 37.0, 71.0, y + 13.6, y + 20.0, z0 - 1.4, z0 - 0.4, INK)
    letters(b, 54.0, y + 16.8, z0 - 1.4, "THE REGRET", 5.0, "#3a1420", "#ffd23a", "z-", 0.4, 3.6)
    _rig("bulbs", 54.0, y + 16.8, z0 - 2.0, 33.6, 6.2)
    _bx(b, 38.0, 44.0, y + 2.4, y + 9.4, z1 - 8.0, z1 - 3.0, "#1fa396", wrap="mg_sheet1")
    _bx(b, 37.4, 44.6, y + 9.4, y + 10.0, z1 - 8.6, z1 - 2.4, red)
    _sign(b, "z-", z1 - 8.0, 38.4, 43.6, y + 7.4, y + 9.0, "NO REFUNDS", INK, ACID)
    _bx(b, 50.0, 50.8, y + 2.4, y + 8.6, z0 + 6.0, z0 + 6.8, YELLOW)
    _sign(b, "z-", z0 + 6.0, 47.4, 53.4, y + 6.2, y + 8.6, "YOU MUST BE THIS SORRY TO RIDE", "#d8322a", CREAM)
    _rig("queue", 66.0, y + 2.4, z0 + 4.0, 6)
    _keep(rect(x0 - 7.0, x1 + 7.0, z0 - 3.0, z1 + 3.0))


# ============================================================= lost property
def _lost(b: ArenaArea, land: Land, rng: random.Random) -> None:
    """LOST: everything anybody ever lost, in one heap with a sign on it and
    somebody at a desk who will need to see some identification."""
    cx, cz = -78.0, 156.0
    y = PADS["lost"]
    # the heap: four terraces, each a hop up from the last
    tones = ("#8a6a5a", "#7a7484", "#a8825a", "#6a7a74")
    for k, (w, d, h) in enumerate(((26.0, 20.0, 3.6), (20.0, 15.0, 7.2), (13.6, 10.0, 10.8), (7.0, 6.0, 14.4))):
        n = max(2, int(round(w / 5.0)))
        for j in range(n):
            # (the faces that show, a stretch of heap at a time)
            u0, u1 = cx - w + 2.0 * w * j / n, cx - w + 2.0 * w * (j + 1) / n
            _bx(b, u0, u1, y + h - 3.6 if k else y - 0.6, y + h, cz - d, cz + d, _shade(tones[k], 0.06 * (j % 2)),
                wrap="mg_lost%d" % (1 + (k + j) % 2), studs=True)
    for s in (-1.0, 1.0):
        # steps up it, front and back
        for k, (z0, z1, h0, h1) in enumerate(((26.4, 20.0, 0.0, 3.6), (20.0, 15.0, 3.6, 7.2), (15.0, 10.0, 7.2, 10.8), (10.0, 6.0, 10.8, 14.4))):
            _stairs(b, "z", cz + s * z0, cz + s * z1, cx - 3.5, cx + 3.5, y + h0, y + h1, "#c8a878", fill=y - 0.6 if k == 0 else y + h0,
                    rise=1.2, nose=AMBER)
    # what is in it
    top = y + 14.4
    _bx(b, cx - 0.6, cx + 0.6, top, top + 9.0, cz - 4.6, cz - 3.4, GUN)
    _bx(b, cx - 8.0, cx + 8.0, top + 9.0, top + 14.6, cz - 4.7, cz - 3.3, INK)
    for side in ("z-", "z+"):
        letters(b, cx, top + 11.8, cz - 4.7 if side == "z-" else cz - 3.3, "LOST", 5.0, "#2a1430", "#ff5fa2", side, 0.3, 3.6)
    b.mark("perch", cx, top + 0.2, cz + 2.0)

    def on(dx: float, dz: float) -> float:
        for w, d, h in ((7.0, 6.0, 14.4), (13.6, 10.0, 10.8), (20.0, 15.0, 7.2), (26.0, 20.0, 3.6)):
            if abs(dx) < w and abs(dz) < d:
                return y + h
        return y

    # umbrellas, stuck in
    for k, (dx, dz) in enumerate(((-22.0, -12.0), (17.0, 11.0), (-10.0, 8.0), (23.0, -6.0), (10.0, -12.5), (-17.0, 11.6))):
        h = on(dx, dz)
        x, z = cx + dx, cz + dz
        b.cyl([x, h + 2.4, z], [0.3, 4.8, 0.3], "#5a3a22", collide=False)
        b.cone([x, h + 5.2, z], [5.6, 1.6, 5.6], ("#1a1a22", "#d8322a", "#2a5fd0", "#f6c21e", "#f0609c", "#5cbf3a")[k], collide=False)
    # suitcases to everywhere
    for k, (dx, dz, c) in enumerate(((-18.0, 3.0, "#8a4a2a"), (-17.0, -8.0, "#2a6a5a"), (16.0, -2.0, "#b8322a"), (21.0, 14.0, "#c8a058"),
                                     (-23.0, 5.0, "#4a4a6a"), (9.0, 7.6, "#d86a9a"))):
        h = on(dx, dz)
        x, z = cx + dx, cz + dz
        for j in range(1 + k % 3):
            c2 = c if j % 2 == 0 else _shade(c, 0.25)
            _bx(b, x - 2.0 + 0.2 * j, x + 2.0 - 0.1 * j, h + j * 1.4, h + (j + 1) * 1.4, z - 1.3, z + 1.3, c2)
            _bx(b, x - 0.5, x + 0.5, h + (j + 1) * 1.4, h + (j + 1) * 1.4 + 0.12, z - 1.32, z + 1.32, OCHRE, collide=False)
    # the marbles (his), the glove (hers), the keys (yours), the point of a
    # pyramid, the piano, the other sock
    for k in range(9):
        a = k * 0.7
        x, z = cx - 12.0 + math.cos(a) * (1.0 + 0.2 * k), cz - 7.4 + math.sin(a) * (0.8 + 0.12 * k)
        b.sphere([x, on(x - cx, z - cz) + 0.5, z], [1.0, 1.0, 1.0], ("#3ae0f0", "#ff5fa2", "#e6ee3a", "#8fd63a")[k % 4], material="glass",
                 collide=False)
    _sign(b, "z-", cz - 9.0, cx - 14.6, cx - 9.4, on(-12.0, -9.0) + 0.1, on(-12.0, -9.0) + 1.3, "MY MARBLES", CREAM, INK)
    for k in range(3):
        _bx(b, cx + 10.0 + k * 1.2, cx + 17.0 - k * 1.2, y + 3.6 + k * 1.3, y + 4.9 + k * 1.3, cz - 18.6 + k * 0.4, cz - 15.4 - k * 0.0, "#e0b85a")
    x, z = cx + 16.4, cz + 17.2
    _bx(b, x - 4.0, x + 4.0, y + 3.6, y + 7.2, z - 1.6, z + 1.6, "#3a241a")
    _bx(b, x - 4.0, x + 4.0, y + 6.0, y + 6.6, z - 2.8, z - 1.6, "#3a241a")
    _bx(b, x - 3.6, x + 3.6, y + 6.6, y + 6.72, z - 2.7, z - 1.7, CREAM, collide=False)
    _rig("lostsocks", cx - 25.0, y + 12.0, cz + 18.0, (cx + 25.0, y + 12.0, cz + 18.0))
    for dx in (-25.0, 25.0):
        b.cyl([cx + dx, y + 7.8, cz + 18.0], [0.5, 8.6, 0.5], GUN)
    _rig("lostbits", cx, y, cz)
    # signs for things that are still missing
    for k, (dx, dz, text) in enumerate(((-24.0, -18.6, "THE PLOT"), (-6.4, 18.8, "ATLANTIS (WET)"), (24.0, 0.0, "THE REMOTE"), (6.4, -18.8, "MY TRAIN OF THOUGHT"))):
        h = on(dx, dz)
        x, z = cx + dx, cz + dz
        _bx(b, x - 0.2, x + 0.2, h, h + 3.2, z - 0.2, z + 0.2, "#6a4a2a")
        for side in ("z-", "z+"):
            _sheet(b, side, z + (0.2 if side == "z+" else -0.2), x - 2.4, x + 2.4, h + 2.0, h + 3.4, sign_decal(text, CREAM, INK, 4.8 / 1.4), CREAM)
    # the desk
    dx, dz = cx + 36.0, cz - 13.0
    g = land.height(dx, dz)
    _bx(b, dx - 5.0, dx + 5.0, g - 0.4, g + 3.4, dz - 1.2, dz + 1.2, "#5a4a6a", wrap="mg_sheet2")
    _bx(b, dx - 5.4, dx + 5.4, g + 3.4, g + 3.8, dz - 1.6, dz + 1.6, OCHRE)
    for px in (dx - 5.0, dx + 4.2):
        _bx(b, px, px + 0.8, g + 3.8, g + 10.0, dz + 0.4, dz + 1.2, GUN)
    _bx(b, dx - 5.6, dx + 5.6, g + 10.0, g + 12.0, dz - 0.6, dz + 1.6, INK)
    _sign(b, "z-", dz - 0.6, dx - 5.2, dx + 5.2, g + 10.2, g + 11.8, "LOST PROPERTY", INK, PINK, neon=True)
    _rig("clerk2", dx, g, dz + 3.2)
    _rig("queue", dx - 1.0, g, dz - 4.0, 4)
    _keep(rect(cx - 28.0, dx + 7.0, cz - 28.0, cz + 28.0))


# ========================================================== mount crushmore
def _crushmore(b: ArenaArea, land: Land, rng: random.Random) -> None:
    """Mount Crushmore: four of the greats, sixty feet high, looking out
    over the yard with their lights on.  There is a viewpoint."""
    x0, x1 = -300.4, -118.4
    zf = 222.4
    base = 14.0
    _stack(b, x0, x1, base, 62.0, zf, 250.0, "z- x- x+", rng, cw=11.4, ch=8.0, flush="z- x- x+")
    n = 6
    for i in range(n):
        a = x0 + (x1 - x0) * i / n
        e = x0 + (x1 - x0) * (i + 1) / n
        top = 62.0 + (8.0, 15.0, 11.0, 17.0, 10.0, 6.0)[i]
        _stack(b, a, e, 62.0, top, zf + 7.0, 250.0, "z- x- x+", rng, cw=10.0, ch=(top - 62.0) / max(1, round((top - 62.0) / 6.0)),
               flush="x- x+")
    plates = ("ONE OWNER", "NO BRAKES", "MIND MY PAINT", "RUNS (AWAY)")
    paints = ("#d8322a", "#2ab8e0", "#f6c21e", "#5cbf3a")
    for k in range(4):
        cx = -278.3 + k * 46.0
        c = paints[k]
        y = 24.0
        w = (16.0, 18.0, 17.0, 15.0)[k]
        # the bonnet and wings, the brow over them, the screen
        _bx(b, cx - w, cx + w, y, y + 24.0, zf - 8.0, zf, c, wrap="mg_sheet1")
        _bx(b, cx - w + 2.0, cx + w - 2.0, y + 24.0, y + 27.0, zf - 9.0, zf, _shade(c, 0.12), studs=True)
        _bx(b, cx - w + 3.0, cx + w - 3.0, y + 27.0, y + 36.0, zf - 4.4, zf, "#2a4a62", material="glass")
        _bx(b, cx - w + 2.0, cx + w - 2.0, y + 36.0, y + 38.6, zf - 6.4, zf, c, studs=True)
        for s in (-1.0, 1.0):
            _bx(b, cx + s * (w - 3.0) - 1.0, cx + s * (w - 3.0) + 1.0, y + 27.0, y + 36.0, zf - 5.0, zf - 4.4, c)
            b.box([cx + s * 5.0 - 1.0, y + 30.6, zf - 4.7], [8.6, 0.7, 0.4], INK, r=[0.0, 0.0, 0.42], collide=False)
        # the lamps
        ex, ey, er = ((9.0, 15.0, 5.2), (11.0, 17.4, 3.8), (10.6, 16.0, 4.4), (8.6, 14.6, 5.8))[k]
        for s in (-1.0, 1.0):
            if k == 1:
                _bx(b, cx + s * ex - 4.6, cx + s * ex + 4.6, y + ey - 3.4, y + ey + 3.4, zf - 9.0, zf - 8.0, "#dfe5ea", material="metal")
                _bx(b, cx + s * ex - 3.8, cx + s * ex + 3.8, y + ey - 2.6, y + ey + 2.6, zf - 9.3, zf - 9.0, "#fff2c0", collide=False,
                    material="neon")
            else:
                b.cyl([cx + s * ex, y + ey, zf - 8.6], [er * 2.0, 1.4, er * 2.0], "#dfe5ea", r=[math.pi / 2.0, 0.0, 0.0],
                      material="metal", collide=False)
                b.cyl([cx + s * ex, y + ey, zf - 9.4], [er * 1.62, 0.4, er * 1.62], "#fff2c0", r=[math.pi / 2.0, 0.0, 0.0],
                      material="neon", collide=False)
            _rig("eyes", cx + s * ex, y + ey, zf - 9.7, k, s, er)
        # the grille: a grin, a gasp, a scowl, a set of teeth
        gy0, gy1, gw = ((3.4, 9.0, 9.0), (3.0, 12.0, 5.6), (4.0, 8.0, 12.0), (3.6, 8.4, 7.4))[k]
        _bx(b, cx - gw, cx + gw, y + gy0, y + gy1, zf - 8.5, zf - 8.0, INK)
        m = 7 if k != 1 else 4
        for j in range(m):
            u = -gw + 0.8 + (2.0 * gw - 1.6) * j / (m - 1.0)
            _bx(b, cx + u - 0.4, cx + u + 0.4, y + gy0 + 0.3, y + gy1 - 0.3, zf - 8.8, zf - 8.5, "#dfe5ea", collide=False, material="metal")
        for s in (-1.0, 1.0):
            _bx(b, cx + s * gw - 0.7, cx + s * gw + 0.7, y + gy0 + (1.2 if k in (0, 3) else -1.2), y + gy1 + (1.4 if k in (0, 3) else -0.6),
                zf - 9.0, zf - 8.5, "#dfe5ea", material="metal")
        # the bumper and the plate; a mascot on the bonnet
        _bx(b, cx - w - 1.6, cx + w + 1.6, y - 3.4, y + 1.6, zf - 11.0, zf - 8.0, "#dfe5ea", material="metal")
        _bx(b, cx - w - 1.0, cx + w + 1.0, base, y - 3.4, zf - 9.4, zf, "#4a3a38", wrap="mg_scrap1")
        _sign(b, "z-", zf - 11.0, cx - 6.4, cx + 6.4, y - 2.6, y + 0.8, plates[k], ("#f6c21e", CREAM)[k % 2], INK)
        _bx(b, cx - 0.7, cx + 0.7, y + 27.0, y + 30.4, zf - 8.4, zf - 7.0, OCHRE, material="metal")
        _bx(b, cx - 1.8, cx + 1.8, y + 29.0, y + 29.8, zf - 9.0, zf - 7.4, OCHRE, material="metal")
    _keep(rect(x0 - 2.0, x1 + 2.0, zf - 14.0, 250.0))
    # the viewpoint: a deck on tyres, telescopes that take nothing smaller
    y = PADS["viewpoint"] + 3.6
    a0, a1, e0, e1 = -236.0, -176.0, 170.0, 184.0
    for i in range(6):
        _bx(b, a0 + i * 10.0, a0 + (i + 1) * 10.0, y - 1.2, y, e0, e1, "#a8784a" if i % 2 else "#96683e", studs=True)
        for z in (e0 + 2.4, e1 - 2.4):
            _tyrestack(b, a0 + 5.0 + i * 10.0, PADS["viewpoint"], z, 2, 2.0, 1.2)
    _stairs(b, "x", a0 - 7.0, a0, e0 + 3.0, e1 - 3.0, PADS["viewpoint"], y, "#8a5a34", fill=PADS["viewpoint"] - 0.4, rise=1.2)
    _stairs(b, "x", a1 + 7.0, a1, e0 + 3.0, e1 - 3.0, PADS["viewpoint"], y, "#8a5a34", fill=PADS["viewpoint"] - 0.4, rise=1.2)
    _rail(b, "x", e1 - 0.4, a0, a1, y, YELLOW)
    _rail(b, "x", e0 + 0.4, a0, a1, y, YELLOW)
    for tx in (-226.0, -206.0, -186.0):
        _bx(b, tx - 0.5, tx + 0.5, y, y + 3.0, e1 - 2.6, e1 - 1.6, GUN)
        b.box([tx, y + 3.9, e1 - 2.0], [1.2, 1.3, 4.0], "#1fa396", r=[-0.3, 0.0, 0.0], collide=False)
    _sign(b, "z-", e0 + 0.1, -214.0, -198.0, y + 0.1, y + 2.5, "VIEWPOINT 20P", INK, ACID)
    _rig("tourists", -206.0, y, e1 - 5.0, 5)
    _keep(rect(a0 - 9.0, a1 + 9.0, e0 - 2.0, e1 + 2.0))


# ================================================================ the robots
def _sleeper(b: ArenaArea, land: Land, rng: random.Random) -> None:
    """The robot graveyard, and the Sleeper sat in the middle of it: ninety
    feet of robot with its back to the east wall of the world, its feet
    against the river.  The bus's roof lets out between its boots; from
    there you can walk up its legs, in at the hatch in its chest and round
    its heart, which is still turning over.  (Its head, and the arm it
    sometimes waves, are the client's.)"""
    y = BANK
    c, dark, joint = "#e8b03a", "#b8842a", "#6a727c"
    # a gangplank off the bus between the boots
    _bx(b, 199.0, 210.0, 29.6, 31.2, -6.4, 6.4, "#8a6a4a", studs=True)
    _bx(b, 210.0, 217.0, 29.6, 31.2, -7.4, 7.4, "#96744e", studs=True)
    for z in (-5.6, 4.8):
        _bx(b, 206.0, 207.0, y - 0.4, 29.6, z, z + 0.8, GUN)
    for s in (-1.0, 1.0):
        z0, z1 = sorted((s * 6.4, s * 19.0))
        zi0, zi1 = sorted((s * 7.4, s * 18.0))
        # the boot, its tread to the river
        _bx(b, 202.4, 204.0, y - 1.0, y + 19.0, z0, z1, TYRE, wrap="mg_tread")
        _bx(b, 204.0, 210.0, y - 1.0, y + 11.6, z0 + 0.3, z1 - 0.3, dark, studs=True)
        # the shin, the knee, the thigh: flat on top, a step up at the knee
        _bx(b, 210.0, 226.0, y - 1.0, y + 12.0, zi0, zi1, c, wrap="mg_sheet1", studs=True)
        _bx(b, 226.0, 234.0, y - 1.0, y + 13.4, z0, z1, joint, wrap="mg_sheet2", studs=True)
        _bx(b, 234.0, 250.0, y - 1.0, y + 14.8, zi0, zi1, c, wrap="mg_sheet1", studs=True)
        side = "z-" if s < 0 else "z+"
        at = zi0 if s < 0 else zi1
        for u in (214.0, 220.0, 240.0, 246.0):
            _hub(b, side, at, u, y + 6.0, 1.7, "#8a939a")
        _bx(b, 210.6, 225.4, y + 9.4, y + 10.2, *sorted((at, at + s * 0.14)), TEAL, collide=False)
        _bx(b, 234.6, 249.4, y + 11.6, y + 12.4, *sorted((at, at + s * 0.14)), TEAL, collide=False)
        # steps up onto the leg from the field, both sides
        lo, hi = sorted((s * 19.0, s * 26.0))
        _stairs(b, "x", 254.0, 234.0, lo, hi, y, y + 13.4, "#8a7a5a", fill=y - 0.6, rise=1.2, nose=AMBER)
        _bx(b, 226.0, 234.0, y + 11.8, y + 13.4, lo, hi, joint, studs=True)
        _bx(b, 226.4, 227.6, y - 0.4, y + 11.8, *sorted((s * 24.4, s * 25.6)), GUN)
    # the lap
    _bx(b, 250.0, 266.0, y - 1.0, y + 16.0, -19.0, 19.0, dark, wrap="mg_sheet3", studs=True)
    lap = y + 16.0
    # the body: a room with a heart in it
    x0, x1, z0, z1 = 262.0, 298.0, -22.0, 22.0
    fl = lap
    _bx(b, 266.0, x1, y - 1.0, fl, z0, z1, dark, wrap="mg_sheet3")
    ceil = fl + 27.0
    _patch(b, "z", x0, x0 + 3.0, z0, z1, fl, ceil, [(-6.0, 6.0, fl, fl + 11.0), (-15.0, -9.0, fl + 16.0, fl + 22.0), (9.0, 15.0, fl + 16.0, fl + 22.0)],
           rng, pw=11.0, ph=9.0, colours=(c, "#dca434", "#f0bc4a"))
    _patch(b, "z", x1 - 3.0, x1, z0, z1, fl, ceil, [(-5.0, 5.0, fl, fl + 10.0)], rng, pw=11.0, ph=9.0, colours=(c, "#dca434", "#f0bc4a"))
    for s in (-1.0, 1.0):
        a, e = sorted((s * 19.0, s * 22.0))
        _patch(b, "x", a, e, x0 + 3.0, x1 - 3.0, fl, ceil, (), rng, pw=8.0, ph=9.0, colours=(c, "#dca434", "#f0bc4a"))
    _bx(b, x0 - 1.0, x1 + 1.0, ceil, ceil + 3.0, z0 - 1.0, z1 + 1.0, joint, wrap="mg_sheet2")
    _bx(b, 273.0, 287.0, ceil + 3.0, ceil + 6.0, -7.0, 7.0, GUN)
    _rig("sleeperhead", 280.0, ceil + 6.0, 0.0)
    for s in (-1.0, 1.0):
        a, e = sorted((s * 22.0, s * 30.0))
        _bx(b, 269.0, 285.0, ceil - 9.0, ceil + 1.0, a, e, joint, wrap="mg_sheet2")
        if s < 0:
            # the arm it leans on
            _bx(b, 272.0, 282.0, y + 10.0, ceil - 9.0, -29.4, -22.6, c, wrap="mg_sheet1")
            _bx(b, 270.0, 284.0, y - 1.0, y + 10.0, -31.0, -22.4, dark, wrap="mg_sheet2", studs=True)
            for k in range(3):
                _bx(b, 264.0, 270.0, y - 1.0, y + 3.0 + 0.6 * (k % 2), -30.6 + k * 2.8, -28.2 + k * 2.8, joint, studs=True)
        else:
            _rig("sleeperarm", 277.0, ceil - 4.0, 28.0)
    # the hatch, standing open; a number on the breast
    _bx(b, x0 - 0.8, x0, fl, fl + 11.0, 6.2, 17.0, "#c8922e", wrap="mg_sheet2")
    _sign(b, "x-", x0, -17.0, -7.4, fl + 3.0, fl + 8.0, "UNIT 7", "#8a5a1e", CREAM)
    # inside: the heart on its stand, shelves of hands, the flight to the
    # shoulder level, the two holes to look out of
    _bx(b, 278.0, 286.0, fl, fl + 2.4, -4.0, 4.0, GUN, studs=True)
    for i in range(3):
        for u0, u1 in ((-12.0, -4.0), (4.0, 12.0)):
            _bx(b, 266.6 + i * 9.4, 275.4 + i * 9.4, fl - 0.05, fl + 0.07, u0, u1, ("#4a6a7a", "#3e5a68")[i % 2], collide=False)
    _rig("heart", 282.0, fl + 8.4, 0.0)
    for s in (-1.0, 1.0):
        a, e = sorted((s * 12.0, s * 19.0))
        _stairs(b, "x", 293.0, 273.0, a, e, fl, fl + 14.0, "#7a7484", fill=fl, rise=1.2, nose=CYAN)
    _bx(b, x0 + 3.0, 273.0, fl + 12.4, fl + 14.0, -19.0, 19.0, "#6a6474", studs=True)
    _rail(b, "z", 272.6, -12.0, 12.0, fl + 14.0, CYAN)
    for u in (-14.0, 14.0):
        _bx(b, 270.0, 290.0, ceil - 0.35, ceil + 0.05, u - 0.5, u + 0.5, "#d8fff8", collide=False, material="neon")
    _bx(b, x0 + 3.0, x0 + 3.2, fl + 24.0, fl + 24.6, -18.0, 18.0, CYAN, collide=False, material="neon")
    for s in (-1.0, 1.0):
        side = "z+" if s < 0 else "z-"
        _sheet(b, side, s * 19.0, 266.0, 274.0, fl + 15.0, fl + 23.0, "mg_circuit", neon=True)
        _sheet(b, side, s * 19.0, 276.0, 284.0, fl + 15.0, fl + 23.0, "mg_gauges")
    b.mark("perch", 266.6, fl + 14.2, 6.0)
    # out at the back, a flight down to the bowl side
    _stairs(b, "x", 314.0, x1, -5.0, 5.0, land.height(316.0, 0.0), fl, "#8a7a5a", fill=y - 1.0, rise=1.25, nose=AMBER)
    _keep(rect(200.0, 318.0, -34.0, 34.0))
    _graveyard(b, land, rng)


def _graveyard(b: ArenaArea, land: Land, rng: random.Random) -> None:
    """The rest of them: heads and hands and halves of robots in the red
    clay, a line of three arms still putting the same car together."""
    paints = ("#c8d0d8", "#d87a3a", "#3a9ab8", "#d8322a", "#8fd63a", "#b06aff", "#f0609c")
    # a head up to its ears, big as a garden shed
    for k, (x, z, s, face, sink) in enumerate(((216.3, -46.2, 9.0, "x-", 1.6), (254.3, -73.3, 7.0, "z+", 2.4), (286.3, -56.3, 8.0, "x-", 2.0),
                                               (248.4, 75.3, 7.6, "z-", 1.6), (292.3, 68.3, 9.0, "x-", 2.6))):
        g = land.height(x, z)
        c = paints[k]
        _turned(b, x, g - sink, z, s, s * 0.9, s * 0.86, face, c, "mg_botface%d" % (1 + k % 3), studs=True)
        fx, fz = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}[face]
        for e in (-1.0, 1.0):
            ex, ez = x + fz * e * (s / 2.0 + 0.6), z + fx * e * (s / 2.0 + 0.6)
            _bx(b, ex - 0.8, ex + 0.8, g + s * 0.1, g + s * 0.42, ez - 0.8, ez + 0.8, GUN)
        b.cyl([x, g - sink + s * 0.9 + 1.4, z], [0.4, 2.8, 0.4], GUN, collide=False)
        _rig("boteyes", x + fx * s * 0.44, g - sink + s * 0.5, z + fz * s * 0.44, face, s, k)
        _keep(rect(x - s, x + s, z - s, z + s))
    # hands out of the ground
    for k, (x, z) in enumerate(((232.0, -42.0), (246.0, -48.0), (268.0, -80.0), (216.0, 46.0), (266.4, 78.4), (298.0, -78.0))):
        g = land.height(x, z)
        c = paints[(k + 3) % 7]
        _bx(b, x - 1.0, x + 1.0, g - 1.0, g + 4.0, z - 1.0, z + 1.0, "#8a939a")
        _bx(b, x - 1.8, x + 1.8, g + 4.0, g + 7.0, z - 0.9, z + 0.9, c)
        for j in range(4):
            h = (2.6, 3.4, 3.2, 2.2)[j]
            _bx(b, x - 1.8 + j * 0.95, x - 1.05 + j * 0.95, g + 7.0, g + 7.0 + h, z - 0.4, z + 0.4, _shade(c, -0.2))
        _bx(b, x + 1.8, x + 2.6, g + 4.6, g + 6.8, z - 0.4, z + 0.4, _shade(c, -0.2))
        _keep(rect(x - 3.0, x + 3.0, z - 3.0, z + 3.0))
    # whole ones, sat or stood about where they stopped
    for k, (x, z, face, s) in enumerate(((262.0, -60.0, "x-", 1.0), (246.0, -84.0, "x+", 0.9), (302.0, -44.0, "x-", 1.1), (228.0, 44.0, "x-", 1.0),
                                         (280.0, 78.0, "z-", 1.2), (300.0, 46.0, "x-", 0.9))):
        g = land.height(x, z)
        _robot(b, x, g, z, face, s, paints[(k * 2) % 7], "mg_botface%d" % (1 + k % 3))
        _keep(rect(x - 3.4, x + 3.4, z - 3.4, z + 3.4))
    # the last production line in the world
    y = PADS["line"]
    x0, x1, z0, z1 = 240.0, 272.0, 38.0, 60.0
    _bx(b, x0, x1, y - 0.6, y + 1.2, z0, z1, "#6a6472", studs=True)
    _bx(b, x0 - 0.3, x1 + 0.3, y + 0.5, y + 1.0, z0 - 0.3, z1 + 0.3, YELLOW, wrap="hazard", collide=False)
    _bx(b, x0 + 3.0, x1 - 3.0, y + 1.2, y + 3.0, 46.6, 52.6, GUN, wrap="mg_belt")
    _bx(b, 249.0, 262.0, y + 3.0, y + 5.0, 47.2, 52.0, "#8a939a")
    _bx(b, 251.6, 258.0, y + 5.0, y + 7.0, 47.6, 51.6, "#8a939a")
    for k, (ax, az) in enumerate(((247.0, 42.0), (264.0, 42.0), (255.6, 57.0))):
        _bx(b, ax - 1.8, ax + 1.8, y + 1.2, y + 3.2, az - 1.8, az + 1.8, "#e07a3a")
        _rig("weldarms", ax, y + 3.2, az, k, (255.6 + (k - 1) * 3.4, y + 5.6, 49.6))
    _sign(b, "z-", z0 - 0.3, 248.0, 264.0, y - 0.4, y + 0.44, "0 DAYS SINCE LAST CAR", INK, ACID)
    _keep(rect(x0 - 3.0, x1 + 3.0, z0 - 3.0, z1 + 3.0))
    # (robot vacuum cleaners, wherever the floor is level enough to bother)
    for x, y0, z, r in ((338.0, END_Y, -176.0, 7.0), (-12.0, STREET, 44.0, 3.4), (-12.0, STREET, -44.0, 3.4), (214.0, BANK, -94.0, 4.0),
                        (282.0, BANK + 16.0, 8.6, 2.4)):
        _rig("vacuums", x, y0, z, r)


# ========================================================== the shredder hall
def _hall(b: ArenaArea, land: Land, rng: random.Random) -> None:
    """The shredder hall: lane b runs in at one end and out at the other,
    past two rollers with teeth as long as your arm.  A catwalk down the
    south side; a hopper outside for what goes in; a heap for what comes out."""
    x0, x1, z0, z1 = HALL
    y = BANK
    top = y + 30.0
    cols = ("#c8923e", "#b0603a", "#d0a04a", "#a8563a", "#5f8f88")
    _patch(b, "z", x0, x0 + 2.4, z0, z1, y, top, [(-116.0, -92.0, y, y + 18.0), (-89.0, -81.0, y + 14.0, y + 24.0)], rng, colours=cols)
    _patch(b, "z", x1 - 2.4, x1, z0, z1, y, top, [(-116.0, -92.0, y, y + 18.0)], rng, colours=cols)
    _patch(b, "x", z1 - 2.4, z1, x0 + 2.4, x1 - 2.4, y, top, [(217.0, 227.0, y, y + 10.0), (208.0, 236.0, y + 17.0, y + 26.0)], rng, colours=cols)
    _patch(b, "x", z0, z0 + 2.4, x0 + 2.4, x1 - 2.4, y, top, [(205.0, 213.0, y, y + 10.0)], rng, colours=cols)
    # a saw-tooth roof, a strip of light down every tooth
    n = 4
    d = (x1 - x0) / n
    for i in range(n):
        a = x0 + i * d
        for k in range(3):
            _bx(b, a + k * d / 3.0 - (0.6 if i == 0 and k == 0 else 0.0), a + (k + 1) * d / 3.0 + (0.6 if i == n - 1 and k == 2 else 0.0),
                top, top + 6.0 - 2.0 * k, z0 - 0.8, z1 + 0.8, ("#5a4a46", "#64524c", "#6e5a54")[k], wrap="mg_corr")
        e = a - (0.6 if i == 0 else 0.0)
        _bx(b, e - 0.1, e - 0.02, top + (1.0 if i == 0 else 2.4), top + 5.4, z0 + 1.0, z1 - 1.0, "#ffe6a8", collide=False,
            material="neon")
        for z in (-122.0, -104.0, -87.0):
            _bx(b, a + d / 2.0 - 3.0, a + d / 2.0 + 3.0, top - 0.35, top + 0.05, z - 0.6, z + 0.6, "#fff0c8", collide=False, material="neon")
    for side, at in (("x-", x0), ("x+", x1)):
        for zz, w in ((-117.4, 1.4), (-92.0, 1.4)):
            a, e = sorted((at, at + (-0.8 if side == "x-" else 0.8)))
            _bx(b, a, e, y, y + 19.4, zz, zz + w, YELLOW, wrap="hazard")
        _bx(b, *sorted((at, at + (-0.8 if side == "x-" else 0.8))), y + 18.0, y + 19.4, -116.0, -92.0, YELLOW, wrap="hazard")
        _sign(b, side, at, -115.0, -93.0, y + 20.4, y + 25.4, "THE SHREDDER", "#3a1a14", "#ff6a2a", neon=True)
    # the machine: a hopper, the rollers in it (the client's), the drop
    hx0, hx1, hz0, hz1 = 212.0, 238.0, -129.6, -117.4
    _bx(b, hx0, hx1, y, y + 9.0, hz1 - 1.6, hz1, "#3a6a5a", wrap="mg_sheet2")
    for a, e in ((hx0, hx0 + 1.6), (hx1 - 1.6, hx1)):
        _bx(b, a, e, y, y + 15.0, hz0, hz1 - 1.6, "#3a6a5a", wrap="mg_sheet2")
        _bx(b, a, e, y + 9.0, y + 15.0, hz1 - 1.6, hz1 - 0.6, "#3a6a5a")
    _bx(b, hx0 + 1.6, hx1 - 1.6, y, y + 4.0, hz0, hz1 - 1.6, "#5a5560", wrap="mg_scrap2", studs=True)
    _bx(b, hx0 + 1.6, hx1 - 1.6, y + 9.0, y + 15.0, hz1 - 0.5, hz1 - 0.2, "#bfe8f0", material="glass", alpha=0.26)
    _rig("rollers", (hx0 + hx1) / 2.0, y + 11.4, (hz0 + hz1) / 2.0 - 0.6, hx1 - hx0 - 3.6)
    _bx(b, 219.0, 231.0, y + 21.0, y + 22.4, hz0, -110.0, GUN, wrap="mg_belt")
    for u in (219.0, 230.2):
        _bx(b, u, u + 0.8, y + 22.4, y + 24.0, hz0, -110.0, YELLOW)
    for u in (220.0, 229.0):
        _bx(b, u, u + 1.0, y + 22.4, top, -114.0, -113.0, GUN)
        _bx(b, u, u + 1.0, y + 22.4, top, -126.0, -125.0, GUN)
    _rig("hopper", 225.0, y + 22.4, -111.0, (225.0, y + 12.0, -124.0))
    _sign(b, "z+", hz1, 214.0, 236.0, y + 5.0, y + 8.4, "MIND YOUR FINGERS", YELLOW, INK)
    _sheet(b, "z+", z0 + 2.4, 239.0, 241.4, y + 3.0, y + 9.0, "mg_poster1")
    # the catwalk down the south side
    cw = y + 14.0
    _bx(b, x0 + 2.4, x1 - 2.4, cw - 1.2, cw, -89.0, z1 - 2.4, "#6a727c", studs=True)
    _rail(b, "x", -88.6, x0 + 2.4, x1 - 13.0, cw, YELLOW)
    for u in (206.0, 222.0, 236.0):
        _bx(b, u, u + 1.0, y, cw - 1.2, -88.8, -87.8, GUN)
    # its flight, up the outside of the west end off the river bank
    _stairs(b, "z", z1 + 24.0, z1, 234.4, 241.4, land.height(238.0, z1 + 22.0), cw, "#8a939a", fill=y - 0.6, rise=1.25, nose=AMBER)
    b.mark("perch", 212.0, cw + 0.2, -84.0)
    _keep(rect(x0 - 4.0, x1 + 4.0, z0 - 6.0, z1 + 26.0))
    # what comes out: a tidy heap of bits, sorted by colour
    for k, (hx, c) in enumerate(((206.0, "#d8322a"), (218.0, "#2ab8e0"), (230.0, "#f6c21e"), (242.0, "#5cbf3a"))):
        g = land.height(hx, z0 - 12.0)
        for j in range(3):
            w = 5.0 - 1.5 * j
            _bx(b, hx - w, hx + w, g - 0.6 if j == 0 else g + j * 1.6, g + (j + 1) * 1.6, z0 - 12.0 - w * 0.9, z0 - 12.0 + w * 0.9,
                _shade(c, -0.08 * j), wrap="mg_chips", studs=True)
        _keep(rect(hx - 6.0, hx + 6.0, z0 - 18.0, z0 - 6.0))


# ============================================================ the tyre tunnel
def _tyretunnel(b: ArenaArea, land: Land, rng: random.Random) -> None:
    """The tyre tunnel: tyres off something that must have been the size of a
    church, stood on edge in a row, and lane a running through the middle."""
    x0, x1 = TUNNEL_2
    z = 104.0
    y = BANK
    n = 6
    d = (x1 - x0) / n
    for i in range(n):
        a, e = x0 + i * d, x0 + (i + 1) * d
        o = 0.0 if i % 2 else 0.8
        c = "#2a2a32" if i % 2 else "#363640"
        inset = 0.0 if i % 2 else 0.5
        # the ring, a course at a time: feet, shoulders, crown
        for s in (-1.0, 1.0):
            for w0, w1, y0, y1 in ((13.0 - o, 18.6 + o, y - 1.0, y + 8.0), (11.6 - o, 17.6 + o, y + 8.0, y + 13.0),
                                   (8.6 - o, 15.4 + o, y + 13.0, y + 17.0), (4.6 - o, 12.0 + o, y + 17.0, y + 20.2)):
                b0, b1 = sorted((z + s * max(w0, 11.0 if y0 < y + 8.0 else w0), z + s * w1))
                _bx(b, a + inset, e - inset, y0, y1, b0, b1, c, wrap="mg_tread")
        _bx(b, a + inset, e - inset, y + 17.8 - o * 0.5, y + 23.0 + o, z - 4.6 + o, z + 4.6 - o, c, wrap="mg_tread")
        # the white wall, and its name round it
        for s in (-1.0, 1.0):
            b0, b1 = sorted((z + s * (10.9 - o), z + s * (11.0 - o)))
            _bx(b, a + 1.0, e - 1.0, y + 15.0, y + 15.6, *sorted((z + s * (8.4 - o), z + s * (8.62 - o))),
                ("#ff5fa2", "#3ae0f0", "#e6ee3a")[i % 3], collide=False, material="neon")
        _bx(b, a + d / 2.0 - 2.0, a + d / 2.0 + 2.0, y + 17.4 - o * 0.5, y + 17.9 - o * 0.5, z - 0.6, z + 0.6, "#fff0c8", collide=False,
            material="neon")
    for x, s in ((x0, -1.0), (x1, 1.0)):
        side = "x-" if s < 0 else "x+"
        a, e = sorted((x + (0.5 if s < 0 else 0.0), x - s * 0.3))
        _sign(b, side, x + (0.5 if s < 0 else 0.0), z - 4.8, z + 4.8, y + 19.2, y + 22.6, "ROUND AND ROUND", INK, CREAM)
        for k in range(9):
            t = math.pi * (k + 0.5) / 9.0
            _hub(b, side, x + (0.5 if s < 0 else 0.0), z + math.cos(t) * 14.2, y + 5.0 + math.sin(t) * 13.2, 0.9, CREAM)
    _keep(rect(x0 - 4.0, x1 + 4.0, z - 22.0, z + 22.0))


def _dunes(b: ArenaArea, land: Land, rng: random.Random) -> None:
    """The tyre dunes: black hills of crumb and tyres half sunk in them, a
    rope swing, and somebody who has been rolling down the big one inside a
    tractor tyre all afternoon."""
    placed = 0
    for k in range(400):
        x, z = rng.uniform(203.0, 312.0), rng.uniform(134.0, 244.0)
        if placed >= 54:
            break
        if not off_lines(LANES, x, z, 3.0, 10.0) or _blocked(x, z, 3.0):
            continue
        g = land.height(x, z)
        if any(abs(land.height(x + dx, z + dz) - g) > 1.1 for dx, dz in ((2.4, 0.0), (-2.4, 0.0), (0.0, 2.4), (0.0, -2.4))):
            continue
        r = rng.uniform(2.0, 3.4)
        _tyrestack(b, x, g - 0.5, z, rng.randint(1, 5), r, 1.3 + 0.2 * r * 0.5, rng.choice(("", "", "#f6f2ea", "#f6c21e", "#d8322a")))
        _keep(rect(x - r - 2.4, x + r + 2.4, z - r - 2.4, z + r + 2.4))
        placed += 1
    # tyres stood on edge along the crest, like a row of windows
    for k in range(6):
        x = 206.0 + k * 9.4
        z = 236.0 - 4.0 * math.sin(k * 0.9)
        g = land.height(x, z)
        b.add("torus", [x, g + 3.4, z], [9.6, 9.6, 9.6], TYRE if k % 2 else "#34343c", r=[math.pi / 2.0, 0.0, 0.3 * math.sin(k * 2.0)],
              collide=False)
        _keep(rect(x - 4.0, x + 4.0, z - 3.0, z + 3.0))
    _rig("roller", 232.0, 0.0, 200.0, [[round(v, 2) for v in (x, land.height(x, z), z)] for x, z in
                                      ((236.0, 206.0), (244.0, 200.0), (252.0, 194.0), (260.0, 188.0), (268.0, 182.0), (276.0, 176.0),
                                       (284.0, 172.0), (290.0, 170.0))])


# ============================================================ dead letter hill
def _letters_hill(b: ArenaArea, land: Land, rng: random.Random) -> None:
    """Dead Letter Hill: where shop signs go.  Letters as tall as a house on
    their backs and on their sides, most of them still lit, none of them
    spelling anything -- except, if you stand on the hall's bank and look up,
    a row along the top that somebody has straightened."""
    lit = ("#ff3a6a", "#3ae0f0", "#ffd23a", "#8fff5a", "#ff8a2a", "#c86aff")
    spots = ((212.0, -164.0, "B", 0), (228.0, -178.0, "A", 1), (246.0, -160.0, "R", 2), (262.0, -176.0, "G", 3), (280.0, -162.0, "E", 4),
             (296.0, -178.0, "S", 5), (216.0, -196.0, "O", 2), (242.0, -202.0, "K", 0), (264.0, -206.0, "Z", 1), (288.0, -200.0, "P", 3))
    for k, (x, z, ch, ci) in enumerate(spots):
        if _blocked(x, z, 4.0) or not off_lines(LANES, x, z, 5.0, 9.0):
            continue
        g = land.height(x, z)
        h = 9.0 + 2.0 * (k % 3)
        w = h * 0.86
        c = lit[ci]
        back = _shade(c, -0.55)
        face = ("z+", "x-", "z+", "x+", "z-")[k % 5]
        _turned(b, x, g - 0.8, z, w, h, 2.4, face, back)
        for f, s in ((face, 1.0), ({"z+": "z-", "z-": "z+", "x+": "x-", "x-": "x+"}[face], 1.0)):
            out = 1.0 if f.endswith("+") else -1.0
            at = (x if f[0] == "x" else z) + out * 1.2
            u = z if f[0] == "x" else x
            _sheet(b, f, at, u - w / 2.0 + 0.4, u + w / 2.0 - 0.4, g - 0.4, g + h - 1.2, sign_decal(ch, back, c, w / h), back, neon=True)
        _keep(rect(x - w / 2.0 - 3.0, x + w / 2.0 + 3.0, z - w / 2.0 - 3.0, z + w / 2.0 + 3.0))
    # the ones lying down: cover to run between, a step up onto each
    for k, (x, z, w, d) in enumerate(((204.4, -180.4, 9.0, 5.0), (252.4, -188.4, 12.0, 6.0), (278.4, -186.4, 6.0, 11.0), (232.4, -150.4, 10.0, 5.0),
                                      (300.4, -160.4, 5.0, 10.0), (206.4, -212.4, 6.0, 10.0), (274.4, -222.4, 12.0, 5.0))):
        if _blocked(x, z, 2.0) or not off_lines(LANES, x, z, 6.0, 9.0):
            continue
        g = land.height(x, z)
        c = lit[(k * 2 + 1) % 6]
        _bx(b, x - w / 2.0, x + w / 2.0, g - 0.8, g + 2.4, z - d / 2.0, z + d / 2.0, _shade(c, -0.5), studs=True)
        _bx(b, x - w / 2.0 + 0.7, x + w / 2.0 - 0.7, g + 2.36, g + 2.52, z - d / 2.0 + 0.7, z + d / 2.0 - 0.7, c, collide=False, material="neon")
        _keep(rect(x - w / 2.0 - 3.0, x + w / 2.0 + 3.0, z - d / 2.0 - 3.0, z + d / 2.0 + 3.0))
    # the row along the top
    text = "LOOK UP"
    x = 216.0
    for k, ch in enumerate(text):
        if ch != " ":
            g = land.height(x, -236.0)
            c = lit[k % 6]
            for px in (x - 3.0, x + 2.4):
                _bx(b, px, px + 0.6, g - 0.4, g + 8.0, -236.8, -236.2, GUN)
            _bx(b, x - 4.6, x + 4.6, g + 6.0, g + 17.0, -236.2, -234.6, _shade(c, -0.6))
            _sheet(b, "z+", -234.6, x - 4.2, x + 4.2, g + 6.4, g + 16.6, sign_decal(ch, _shade(c, -0.6), c, 0.82), "#000000", neon=True)
            _rig("buzz", x, g + 11.5, -234.2, k, c)
            _keep(rect(x - 6.0, x + 6.0, -240.0, -231.0))
        x += 11.4 if ch != " " else 6.0
    # a cocktail glass, an arrow that has forgotten what it points at
    for x, z, k in ((302.0, -216.0, 0), (190.0 + 16.0, -150.0, 1)):
        if _blocked(x, z, 2.0) or not off_lines(LANES, x, z, 4.0, 9.0):
            continue
        g = land.height(x, z)
        b.cyl([x, g + 9.0, z], [1.0, 18.0, 1.0], GUN)
        _rig("neons", x, g + 18.0, z, k)
        _keep(rect(x - 3.0, x + 3.0, z - 3.0, z + 3.0))


# =============================================================== the two ends
def _ends(b: ArenaArea, land: Land, rng: random.Random) -> None:
    _furnace(b, rng)
    _showroom(b, rng)


def _terminal(b: ArenaArea, lane: str, name: str, bg: str, fg: str, deck: str, edge: str) -> Tuple[float, float]:
    """What both ends share: a platform down the far side of the line inside
    the hall, steps at its near end, the name, the buffers, the finish."""
    s = 1.0 if lane == "a" else -1.0
    y = END_Y
    path = LANE_OF[lane]
    zl = path[-1][1]
    pz = zl + s * 14.0
    _bx(b, 320.0, 378.0, y, y + 1.4, pz - 6.0, pz + 6.0, deck, studs=True)
    for zz in (pz - 5.5, pz + 5.1):
        _bx(b, 320.6, 377.4, y + 1.38, y + 1.46, zz, zz + 0.4, edge, collide=False)
    _stairs(b, "x", 316.8, 320.0, pz - 5.0, pz + 5.0, y, y + 1.4, deck, fill=y - 0.3, rise=0.8)
    rails.buffer_stop(b, path[-1][0] + 2.0, zl, math.pi / 2.0, YELLOW, base=y)
    b.mark("finish", path[-1][0] - 10.0, y + 0.5, zl, lane=lane)
    return zl, pz


def _furnace(b: ArenaArea, rng: random.Random) -> None:
    """The furnace, where the Copper line ends: a hall as hot as it looks.  The ladle
    tips, the moulds fill, the ingots go off down the belt."""
    y = END_Y
    x0, x1, z0, z1 = FURNACE
    zl, pz = _terminal(b, "a", "THE FURNACE", INK, "#ff8a2a", "#5a4a4a", AMBER)
    top = y + 32.0
    cols = ("#8a3a2a", "#a84a2e", "#74382a", "#b8603a", "#5a4448")
    _patch(b, "z", x0, x0 + 2.4, z0, z1, y, top, [(zl - 11.0, zl + 11.0, y, y + 19.0), (184.0, 196.0, y, y + 11.0)], rng, colours=cols)
    _patch(b, "z", x1 - 2.4, x1, z0, z1, y, top, (), rng, colours=cols)
    _patch(b, "x", z0, z0 + 2.4, x0 + 2.4, x1 - 2.4, y, top, [(326.0, 340.0, y, y + 12.0), (346.0, 384.0, y + 6.0, y + 18.0)], rng, colours=cols)
    _patch(b, "x", z1 - 2.4, z1, x0 + 2.4, x1 - 2.4, y, top, [(346.0, 358.0, y, y + 11.0)], rng, colours=cols)
    for i in range(4):
        a = x0 - 1.0 + i * 19.5
        _bx(b, a, a + 19.5, top, top + 2.0, z0 - 1.0, z1 + 1.0, "#4a3a3c" if i % 2 else "#54424a", wrap="mg_corr")
        _bx(b, a + 5.0, a + 14.5, top + 2.0, top + 6.0, z0 + 8.0, z1 - 8.0, "#5a4448", wrap="mg_sheet1")
    for k, (cx, cz, h) in enumerate(((330.0, 196.0, 34.0), (352.0, 198.0, 44.0), (376.0, 196.0, 38.0))):
        for j in range(3):
            b.cyl([cx, top + 2.0 + h * (j + 0.5) / 3.0, cz], [8.0 - 0.8 * j, h / 3.0, 8.0 - 0.8 * j], ("#b8603a", CREAM, "#b8603a")[j])
        b.cyl([cx, top + 2.0 + h + 0.4, cz], [7.4, 0.8, 7.4], INK)
        _rig("smokes", cx, top + 3.0 + h, cz, 10 + k)
    # the front: hazard round the mouth, its name over it in fire
    for a, e in ((zl - 12.4, zl - 11.0), (zl + 11.0, zl + 12.4)):
        _bx(b, x0 - 0.9, x0, y, y + 20.4, a, e, YELLOW, wrap="hazard")
    _bx(b, x0 - 0.9, x0, y + 19.0, y + 20.4, zl - 11.0, zl + 11.0, YELLOW, wrap="hazard")
    _bx(b, x0 - 1.4, x0, y + 21.4, y + 29.4, z0 + 4.0, z1 - 4.0, INK)
    letters(b, x0 - 1.4, y + 25.4, (z0 + z1) / 2.0, "THE FURNACE", 6.4, "#3a140e", "#ff8a2a", "x-", 0.4, 5.2)
    # inside: the mouth of the thing in the end wall, the crucible, the runners
    _bx(b, x1 - 6.0, x1 - 2.4, y, y + 18.0, zl - 12.0, zl + 12.0, "#6a3a30", wrap="mg_brick")
    _bx(b, x1 - 6.3, x1 - 6.0, y + 4.6, y + 14.0, zl - 7.0, zl + 7.0, "#ff9a2a", material="neon")
    _bx(b, x1 - 6.5, x1 - 6.2, y + 6.4, y + 12.0, zl - 4.6, zl + 4.6, "#ffe27a", material="neon")
    _rig("fires", x1 - 7.0, y + 4.4, zl)
    _bx(b, 340.0, 384.0, y, y + 1.4, z0 + 2.4, z0 + 7.6, "#4a3a3c", studs=True)
    for k in range(6):
        cx = 343.6 + k * 7.0
        _bx(b, cx - 2.6, cx + 2.6, y + 1.34, y + 1.5, z0 + 3.4, z0 + 6.6, ("#ff8a2a", "#ffb84a", "#ff6a1a")[k % 3], collide=False, material="neon")
    _rig("ladle", 362.0, top - 3.0, z0 + 5.0, y + 1.5)
    for k in range(5):
        for j in range(3 - k % 2):
            _bx(b, 322.0 + k * 4.4, 325.6 + k * 4.4, y + j * 1.2, y + (j + 1) * 1.2, z0 + 3.6, z0 + 6.2, "#d87a3a" if (k + j) % 2 else "#c8642a",
                material="metal")
    # the control room up the back wall, a flight each end
    f = y + 14.0
    _bx(b, 322.0, x1 - 2.4, f - 1.4, f, 186.0, z1 - 2.4, "#6a5a5e", studs=True)
    _rail(b, "x", 186.4, 330.0, 372.0, f, AMBER)
    for u in (324.0, 340.0, 364.0, 384.0):
        _bx(b, u, u + 1.2, y, f - 1.4, 186.4, 187.6, GUN)
    _stairs(b, "x", 350.0, 330.0, 179.0, 186.0, y, f, "#7a6a6e", fill=y, rise=1.25, nose=AMBER)
    _bx(b, 322.0, 330.0, f - 1.4, f, 179.0, 186.0, "#6a5a5e", studs=True)
    _bx(b, 323.0, 324.2, y, f - 1.4, 179.6, 180.8, GUN)
    _stairs(b, "x", 352.0, 372.0, 179.0, 186.0, y, f, "#7a6a6e", fill=y, rise=1.25, nose=AMBER)
    _bx(b, 372.0, 380.0, f - 1.4, f, 179.0, 186.0, "#6a5a5e", studs=True)
    _bx(b, 377.6, 378.8, y, f - 1.4, 179.6, 180.8, GUN)
    _bx(b, 344.0, 360.0, f, f + 2.8, z1 - 5.4, z1 - 3.0, "#3a5a5a", wrap="mg_gauges")
    _rig("gauges", 352.0, f + 5.4, z1 - 2.5, "z-")
    _sheet(b, "z-", z1 - 2.4, 338.0, 366.0, f + 3.4, f + 9.0, "mg_gauges")
    b.mark("perch", 334.0, f + 0.2, 192.0)
    for u in (330.0, 352.0, 374.0):
        _bx(b, u - 5.0, u + 5.0, top - 0.35, top + 0.05, 165.0, 166.2, "#ffd8a0", collide=False, material="neon")
        _bx(b, u - 5.0, u + 5.0, top - 0.35, top + 0.05, 193.0, 194.2, "#ffd8a0", collide=False, material="neon")
    _rig("stokers", 356.0, y, z0 + 13.0)
    _keep(rect(x0 - 6.0, x1 + 4.0, z0 - 4.0, z1 + 4.0))


def _showroom(b: ArenaArea, rng: random.Random) -> None:
    """The showroom, where the Chrome line ends: white floor, pink neon and
    five of the finest cubes the yard ever pressed, turning on their stands
    for people who say it speaks to them."""
    y = END_Y
    x0, x1, z0, z1 = SHOWROOM
    zl, pz = _terminal(b, "b", "NEARLY NEW", INK, PINK, "#f4f0f6", PINK)
    top = y + 26.0
    wall, trim = "#f6f2f8", "#ff5fa2"
    # glass front, white walls, a floor like a chessboard somebody polished
    for (a, e) in ((z0, zl - 13.2), (zl + 13.2, z1 - 2.0)):
        if e - a < 1.0:
            continue
        _bx(b, x0, x0 + 1.2, y, y + 1.6, a, e, trim)
        _bx(b, x0 + 0.4, x0 + 0.8, y + 1.6, top - 6.0, a + 0.8, e - 0.8, "#bfe8f4", material="glass", alpha=0.26)
        n = max(1, int((e - a) / 7.0))
        for i in range(n + 1):
            u = a + (e - a - 0.8) * i / n
            _bx(b, x0, x0 + 1.2, y + 1.6, top - 6.0, u, u + 0.8, wall)
    _bx(b, x0, x0 + 1.2, y + 19.0, top - 6.0, zl - 12.0, zl + 12.0, wall)
    _bx(b, x0 - 0.6, x0 + 1.2, top - 6.0, top, z0, z1, "#2a1a34")
    letters(b, x0 - 0.6, top - 3.0, (z0 + z1) / 2.0, "NEARLY NEW", 4.8, "#2a1a34", PINK, "x-", 0.3, 4.4)
    for a, e in ((zl - 13.2, zl - 12.0), (zl + 12.0, zl + 13.2)):
        _bx(b, x0 - 0.6, x0 + 1.2, y, top - 6.0, a, e, trim)
    _bx(b, x1 - 2.0, x1, y, top, z0, z1, wall)
    _bx(b, x0, x0 + 1.2, y, top - 6.0, zl + 13.2, z1, wall)
    _patch(b, "x", z1 - 2.0, z1, x0 + 1.2, x1 - 2.0, y, top, [(326.0, 340.0, y, y + 11.0)], rng, pw=14.0, ph=13.0, colours=(wall, "#ece4f2"),
           wraps=("mg_panel",))
    _patch(b, "x", z0, z0 + 2.0, x0 + 1.2, x1 - 2.0, y, top, [(346.0, 358.0, y, y + 11.0)], rng, pw=14.0, ph=13.0, colours=(wall, "#ece4f2"),
           wraps=("mg_panel",))
    _bx(b, x0 - 1.0, x1 + 1.0, top, top + 1.8, z0 - 1.0, z1 + 1.0, "#e4dcec", studs=True)
    for k in range(3):
        cx = 334.0 + k * 20.0
        _bx(b, cx - 6.0, cx + 6.0, top + 1.8, top + 4.6, z0 + 18.0, z1 - 18.0, "#bfe8f4", material="glass", alpha=0.45)
        _bx(b, cx - 6.4, cx + 6.4, top + 4.6, top + 5.2, z0 + 17.4, z1 - 17.4, wall)
    # the cubes: each on its turntable (the client's), a rope, a card
    for k, (cx, cz, title) in enumerate(((326.0, -198.0, "HATCHBACK, RECLINING"), (342.0, -186.0, "GRIEF (ESTATE)"), (360.0, -194.0, "UNTITLED (VAN)"),
                                         (376.0, -186.0, "THE KISS"), (384.0, -200.0, "WET PAINT"))):
        b.cyl([cx, y + 0.7, cz], [9.0, 1.4, 9.0], "#ffffff")
        b.cyl([cx, y + 1.45, cz], [7.6, 0.1, 7.6], trim, collide=False, material="neon")
        _bx(b, cx - 2.6, cx + 2.6, y + 1.4, y + 6.4, cz - 2.6, cz + 2.6, "#e4dcec", collide=True, material="glass", alpha=0.06)
        _rig("exhibits", cx, y + 1.5, cz, k)
        _bx(b, cx + 5.2, cx + 5.5, y, y + 2.6, cz + 3.0, cz + 3.3, GUN)
        _sheet(b, "z+", cz + 3.3, cx + 4.0, cx + 6.7, y + 2.6, y + 4.2, sign_decal(title, "#ffffff", INK, 2.7 / 1.6), "#ffffff")
        _bx(b, cx - 0.4, cx + 0.4, top - 2.0, top, cz + 5.0, cz + 5.8, GUN, collide=False)
        _bx(b, cx - 0.9, cx + 0.9, top - 2.6, top - 2.0, cz + 4.4, cz + 6.0, "#ffe0f0", collide=False, material="neon")
    # a mezzanine for the ones who like to be seen
    f = y + 13.0
    _rig("critics", 350.0, y, -190.0)
    for z in (-198.0, -174.0, -152.0):
        for cx in (336.0, 362.0, 382.0):
            _bx(b, cx - 4.0, cx + 4.0, top - 0.3, top + 0.05, z - 0.4, z + 0.4, "#fff0fa", collide=False, material="neon")
    _sheet(b, "x-", x1 - 2.0, -204.0, -192.0, y + 4.0, y + 16.0, "mg_mural3")
    _sheet(b, "x-", x1 - 2.0, -186.0, -174.0, y + 4.0, y + 16.0, "mg_mural4")
    _keep(rect(x0 - 6.0, x1 + 4.0, z0 - 4.0, z1 + 4.0))


# ============================================================= the hubcap bowl
BOWL = (348.0, 0.0)


def _bowl(b: ArenaArea, land: Land, rng: random.Random) -> None:
    """The Hubcap Bowl: a bandstand in the east under a shell of hubcaps, the
    seats out of a hundred cars, mirror balls strung over it -- and the
    house band, who are kinetic."""
    cx, cz = BOWL
    y = PADS["stage"]
    # the stage and its shell
    _bx(b, 370.0, 394.0, y - 0.6, y + 3.0, -20.0, 20.0, "#8a3a6a", studs=True)
    _bx(b, 369.4, 370.0, y + 0.4, y + 2.4, -19.6, 19.6, "#ffd23a", wrap="hazard")
    for s in (-1.0, 1.0):
        lo, hi = sorted((s * 20.0, s * 26.0))
        _stairs(b, "x", 370.0, 378.0, lo, hi, land.height(368.0, s * 23.0), y + 3.0, "#a85a8a", fill=y - 1.0, rise=1.2)
    for k in range(6):
        a0 = k * 4.6
        half = 22.0 - 2.9 * k * (0.4 + 0.12 * k)
        x = 394.0 - 1.4 * k
        c = ("#ff5fa2", "#ff8a4a", "#ffd23a", "#8fd63a", "#3ae0f0", "#a05cff")[k]
        _bx(b, x - 1.6, 397.0, y + 3.0 + a0, y + 7.6 + a0, -half, half, c, studs=(k == 5))
        n = int(half // 2.4)
        for i in range(-n, n + 1):
            _hub(b, "x-", x - 1.6, i * 2.3, y + 5.3 + a0, 1.0, "#dfe5ea")
    _rig("band", 382.0, y + 3.0, 0.0)
    # rows of car seats round three sides, on the bowl's own steps
    for ring, r in enumerate((24.0, 32.0, 40.0)):
        n = 7 + ring * 2
        for i in range(n):
            t = math.pi * 0.5 + math.pi * (i + 0.5) / n
            x, z = cx + 14.0 + math.cos(t) * r * 1.1, cz + math.sin(t) * r * 1.35
            if x < 306.0 or _blocked(x, z, 1.0):
                continue
            g = land.height(x, z)
            face = "x+" if abs(math.cos(t)) > 0.5 else ("z-" if z > 0 else "z+")
            _seat(b, x, g, z, face, CARS[(i * 3 + ring * 5) % len(CARS)])
            if (i + ring) % 3 == 0:
                _rig("audience", x, g + 1.3, z, {"x+": math.pi / 2.0, "z-": math.pi, "z+": 0.0}[face], i + ring * 9)
            _keep(rect(x - 2.6, x + 2.6, z - 2.6, z + 2.6))
    # masts, the lines between them, mirror balls along the lines
    masts = [(316.0, -44.0), (316.0, 44.0), (366.0, -52.0), (366.0, 52.0)]
    tops = []
    for x, z in masts:
        g = land.height(x, z)
        _lattice(b, x - 1.3, x + 1.3, g - 0.4, g + 30.0, z - 1.3, z + 1.3, "#7d8794", piece=4.0, chord=0.5, solid=True)
        _bx(b, x - 1.8, x + 1.8, g + 30.0, g + 31.0, z - 1.8, z + 1.8, GUN)
        tops.append((x, g + 30.0, z))
        _keep(rect(x - 3.0, x + 3.0, z - 3.0, z + 3.0))
    for i, k in ((0, 3), (1, 2), (0, 1), (2, 3)):
        _rig("mirrorballs", *tops[i], tops[k])
    _keep(rect(364.0, 400.0, -30.0, 30.0))


# =============================================================== the glacier
FRIDGES = ("#f4f8fa", "#e4eef2", "#a8e0d0", "#f8c8d4", "#fff0b8", "#b8d8f4", "#f4f8fa", "#ffb8a0")


def _fridge(b: ArenaArea, x: float, y: float, z: float, face: str, h: float = 9.0, w: float = 4.6, d: float = 4.2, k: int = 0) -> None:
    _turned(b, x, y, z, w, h, d, face, FRIDGES[(k * 5 + int(abs(x))) % len(FRIDGES)],
            "mg_fridge%d" % (1 + k % 3))


def _glacier(b: ArenaArea, land: Land, rng: random.Random) -> None:
    """The White Goods Glacier: forty years of fridges, sliding down on the
    submarine at about an inch a year.  The Deep Freeze is a cave in it,
    lit by its own doors; one of the fridges in there is not quite like the
    others."""
    y = PADS["cave"]
    x0, x1, z0, z1 = -206.0, -154.0, -243.0, -211.0
    ice = ("#dff0f6", "#cde6f0", "#eef8fc")
    # its walls, a fridge at a time, doors in
    n = 11
    for i in range(n):
        cx = x0 + (i + 0.5) * (x1 - x0) / n
        w = (x1 - x0) / n
        _fridge(b, cx, y, z0 + 2.1, "z+", 10.0, w, 4.2, i)
        if not -188.0 < cx < -172.0:
            _fridge(b, cx, y, z1 - 2.1, "z-", 10.0, w, 4.2, i + 1)
    n = 5
    for i in range(n):
        w = (z1 - z0 - 8.4) / n
        cz = z0 + 4.2 + (i + 0.5) * w
        _fridge(b, x1 - 2.1, y, cz, "x-", 10.0, w, 4.2, i)
        if i != 2:
            _fridge(b, x0 + 2.1, y, cz, "x+", 10.0, w, 4.2, i + 2)
    # the roof: slabs of ice, a step up to the middle; icicles; blue tubes
    for i in range(4):
        a = x0 - 2.0 + i * (x1 - x0 + 4.0) / 4.0
        e = a + (x1 - x0 + 4.0) / 4.0
        _bx(b, a, e, y + 10.0, y + 14.0, z0, z1 + 1.6, ice[i % 3], wrap="mg_ice1", studs=True)
        _bx(b, a + 1.0, e - 1.0, y + 14.0, y + 17.0 + 2.0 * (i % 2), z0, z1 - 6.0, ice[(i + 1) % 3], studs=True)
        for z in (-234.0, -220.0):
            _bx(b, (a + e) / 2.0 - 3.4, (a + e) / 2.0 + 3.4, y + 9.65, y + 10.05, z - 0.4, z + 0.4, "#8fe8ff", collide=False, material="neon")
    for k in range(26):
        ix, iz = rng.uniform(x0 + 5.0, x1 - 5.0), rng.uniform(z0 + 5.0, z1 - 5.0)
        h = rng.uniform(0.8, 1.9)
        b.cone([ix, y + 10.02 - h / 2.0, iz], [0.7, h, 0.7], "#e4f8ff", r=[math.pi, 0.0, 0.0], collide=False)
    _sign(b, "z+", z1 + 1.6, -189.0, -171.0, y + 10.4, y + 13.6, "THE DEEP FREEZE", "#123a52", "#8fe8ff", neon=True)
    # inside: chest freezers to sit on, a counter with tubs, the one that is
    # a magnet
    for k, (cx, cz) in enumerate(((-196.0, -222.0), (-196.0, -230.0), (-164.0, -218.0))):
        _bx(b, cx - 3.0, cx + 3.0, y, y + 3.0, cz - 1.6, cz + 1.6, WHITE, studs=True)
        _bx(b, cx - 2.8, cx + 2.8, y + 3.0, y + 3.3, cz - 1.5, cz + 1.5, "#a8d8e8", collide=False)
    _bx(b, -171.0, -160.0, y, y + 3.4, -236.0, -233.6, "#f0609c", wrap="mg_sheet3")
    _bx(b, -171.4, -159.6, y + 3.4, y + 3.8, -236.4, -233.2, CREAM)
    for k in range(5):
        _bx(b, -170.0 + k * 2.1, -168.4 + k * 2.1, y + 3.8, y + 4.5, -235.6, -234.0, ("#f8c8d0", "#8fd63a", "#6a3a24", CREAM, "#3ae0f0")[k])
    _rig("icecream", -165.4, y, -238.0)
    mx, mz = -184.0, -236.0
    _bx(b, mx - 3.6, mx - 1.2, y, y + 5.4, mz - 1.4, mz + 1.4, "#dfe5ea", material="metal")
    _bx(b, mx + 1.2, mx + 3.6, y, y + 5.4, mz - 1.4, mz + 1.4, "#dfe5ea", material="metal")
    _bx(b, mx - 3.6, mx + 3.6, y + 5.4, y + 8.8, mz - 1.4, mz + 1.4, "#e0281e")
    _bx(b, mx - 2.6, mx + 2.6, y + 8.8, y + 9.8, mz - 1.4, mz + 1.4, "#e0281e")
    _sheet(b, "z+", mz + 1.4, mx - 0.8, mx + 0.8, y + 6.2, y + 7.8, "mg_snap")
    _rig("magnetfridge", mx, y + 7.0, mz + 1.6)
    _keep(rect(x0 - 4.0, x1 + 4.0, -250.0, z1 + 5.0))
    # an ice-hole in a chest freezer, somebody patient beside it
    ix, iz = -262.0, -196.0
    g = land.height(ix, iz)
    _bx(b, ix - 3.4, ix + 3.4, g - 0.6, g + 2.2, iz - 2.0, iz + 2.0, WHITE)
    _bx(b, ix - 2.8, ix + 2.8, g + 2.16, g + 2.28, iz - 1.4, iz + 1.4, "#2a8ab8", collide=False)
    _rig("icefisher", ix - 5.4, g, iz)
    _keep(rect(ix - 9.0, ix + 5.0, iz - 4.0, iz + 4.0))
    # the seracs: leaning stacks, a lane kept between them
    k = 0
    for gz in range(-240, -126, 13):
        for gx in range(-294, -112, 14):
            x, z = gx + rng.uniform(-2.0, 2.0), gz + rng.uniform(-2.0, 2.0)
            if _blocked(x, z, 5.0) or not off_lines(LANES, x, z, 5.0, 10.0) or rng.random() < 0.2 or z > -131.0 and x > -160.0:
                continue
            g = land.height(x, z)
            face = rng.choice(("z+", "z+", "x+", "x-"))
            steep = smooth((-z - 130.0) / 100.0)
            kind = rng.random()
            if kind < 0.45:
                # stood in a row, shoulder to shoulder
                m = rng.randint(2, 3)
                for j in range(m):
                    u = (j - (m - 1) / 2.0) * 4.6
                    px, pz = (x + u, z) if face[0] == "z" else (x, z + u)
                    _fridge(b, px, min(g, land.height(px, pz)) - 0.6, pz, face, 9.0 + rng.uniform(0.0, 5.0 * steep) + 0.6, 4.5, 4.2, k + j)
            elif kind < 0.75:
                # a block of ice with one frozen in the front of it
                w, h, d = rng.uniform(6.0, 9.0), rng.uniform(5.0, 9.0 + 7.0 * steep), rng.uniform(5.0, 7.0)
                _bx(b, x - w / 2.0, x + w / 2.0, g - 1.0, g + h, z - d / 2.0, z + d / 2.0, rng.choice(ice), wrap="mg_ice%d" % (1 + k % 2), studs=True)
                _bx(b, x - w * 0.3, x + w * 0.24, g + h, g + h + 2.6, z - d * 0.3, z + d * 0.34, rng.choice(ice), wrap="mg_ice1", studs=True)
                _sheet(b, "z+", z + d / 2.0, x - 1.8, x + 1.8, g + 0.2, g + min(h - 0.4, 7.0), "mg_fridge%d" % rng.randint(1, 3),
                       FRIDGES[k % len(FRIDGES)])
            else:
                # laid flat, two and one across
                for j in (-1.0, 1.0):
                    _bx(b, x - 4.5, x + 4.5, g - 0.6, g + 3.6, z + j * 2.2 - 2.1, z + j * 2.2 + 2.1, FRIDGES[(k + int(j)) % len(FRIDGES)],
                        studs=True)
                _bx(b, x - 2.2, x + 2.2, g + 3.6, g + 7.4, z - 4.0, z + 4.0, WHITE, studs=True)
            _keep(rect(x - 4.0, x + 4.0, z - 4.0, z + 4.0))
            k += 1
    pts = [(-136.0, -216.0), (-130.0, -200.0), (-126.0, -184.0), (-122.0, -168.0), (-120.0, -152.0), (-119.0, -140.0)]
    _rig("sledge", -128.0, 0.0, -180.0, [[x, land.height(x, z), z] for x, z in pts])


# =============================================================== yards, halts
def _start(b: ArenaArea, lane: str, rng: random.Random) -> None:
    """A company's start yard: the platform its people come out on, a roof
    of car bonnets over it, its name, the buffers behind the cart -- and
    the thing the yard is there for: the weighbridge's great dial, or the
    tipper that never stops tipping."""
    s = -1.0 if lane == "a" else 1.0
    y = START_Y
    z = s * 150.0
    pz = z + s * 15.0
    x0, x1 = -376.0, -322.0
    for i in range(6):
        a = x0 + i * 9.0
        _bx(b, a, a + 9.0, y - 0.4, y + 1.2, pz - 6.0, pz + 6.0, "#7a7484" if i % 2 else "#6c6676", studs=True)
    for zz in (pz - 5.4, pz + 5.0):
        _bx(b, x0 + 0.6, x1 - 0.6, y + 1.18, y + 1.26, zz, zz + 0.4, ACID, collide=False)
    _stairs(b, "x", x1 + 3.0, x1, pz - 4.0, pz + 4.0, y, y + 1.2, "#8a939a", fill=y - 0.4, rise=0.7)
    for px in (-368.6, -349.5, -330.7):
        for zz in (pz - 3.4, pz + 2.6):
            _bx(b, px, px + 0.8, y + 1.2, y + 10.2, zz, zz + 0.8, GUN)
    for i in range(6):
        a = -371.0 + i * 6.4
        b.box([a + 3.2, y + 10.8 + 0.25 * (i % 2), pz], [6.5, 0.7, 9.4], CARS[(i * 4 + int(s > 0)) % len(CARS)], studs=False,
              decal="mg_bonnet")
    name = "THE WEIGHBRIDGE" if lane == "a" else "THE TIPPING YARD"
    face = "z+" if s < 0 else "z-"
    at = pz - s * 4.7
    _bx(b, -370.0, -333.0, y + 11.6, y + 15.8, *sorted((at, at + s * 0.8)), INK)
    letters(b, -351.5, y + 13.7, at, name, 3.4, "#2a1a34", ACID if lane == "a" else "#ff8a2a", face, 0.3, 2.3)
    yaw = math.pi / 2.0
    for k in range(6):
        for w in (-1.4, 1.4):
            b.team_spawn(lane, x0 + 3.4 + k * 9.4, y + 1.51, pz + w, yaw, 0)
    rails.buffer_stop(b, -373.6, z, yaw, "#d8322a" if lane == "a" else "#2a5fd0", base=y)
    b.mark("start", -362.0, y + 0.5, z, lane=lane)
    for px in (-364.0, -346.0, -330.0):
        _hung(b, px, pz, y + 10.4, 1.2, AMBER, 1.2)
    if lane == "a":
        # the dial: how much everybody weighs, all of them at once
        gx, gz = -350.0, -182.0
        _bx(b, gx - 4.0, gx + 4.0, y - 0.4, y + 12.0, gz - 2.0, gz + 2.0, "#d8322a", wrap="mg_sheet1")
        _bx(b, gx - 9.0, gx + 9.0, y + 12.0, y + 30.0, gz - 1.6, gz + 1.6, "#b8241e", studs=True)
        _sheet(b, "z+", gz + 1.6, gx - 8.2, gx + 8.2, y + 12.8, y + 29.2, "mg_dial")
        _rig("scale", gx, y + 20.0, gz + 1.9)
        _keep(rect(gx - 11.0, gx + 11.0, gz - 4.0, gz + 4.0))
    else:
        _rig("tipper", -352.0, y, 184.0)
        for k in range(3):
            _bx(b, -371.0 + k * 1.0, -363.0 - k * 1.0, y - 0.4 + k * 1.9, y + 1.5 + k * 1.9, 178.0 + k * 0.8, 188.0 - k * 0.8, CARS[k * 3],
                wrap="mg_scrap%d" % (1 + k % 2), studs=True)
        _keep(rect(-374.0, -336.0, 175.0, 192.0))
    _keep(rect(x0 - 4.0, x1 + 5.0, min(pz, z) - 9.0, max(pz, z) + 9.0))


# lane, how far along it, the middle of the platform, its length along x or z
HALTS = (("a", 0.281, (-146.0, -120.0), "x", "FRIDGE STREET", 1, "#2ab8e0"),
         ("a", 0.625, (106.0, 55.0), "z", "EAST FRONT", 2, "#d8322a"),
         ("a", 0.811, (217.0, 68.0), "x", "TYRE HALT", 3, "#f6c21e"),
         ("b", 0.281, (-146.0, 120.0), "x", "CUBE STREET", 1, "#f0701e"),
         ("b", 0.625, (106.0, -55.0), "z", "EAST CLOSE", 2, "#2a5fd0"),
         ("b", 0.811, (217.0, -68.0), "x", "SHREDDER HALT", 3, "#8248d4"))
LEVER_SPOTS = {"a": ((0.335, -1.0), (0.704, 1.0)), "b": ((0.335, 1.0), (0.704, -1.0))}
COAL = ((-150.0, -44.0), (-150.0, 44.0), (132.0, -46.0), (132.0, 46.0))
BASES: Dict[object, float] = {}


def _halt(b: ArenaArea, lane: str, f: float, middle: Tuple[float, float], along: str, name: str, stage: int, c: str) -> None:
    """A depot, the yard's way: half a bus for a shelter on a platform of
    tread plate, its name in lights along the front of the roof."""
    path = LANE_OF[lane]
    ox, oz = middle
    along_x = along == "x"
    hx, hz = (16.0, 6.0) if along_x else (6.0, 16.0)
    base = BASES[(lane, f)]
    x, z, _yaw = rails.at(path, rails.length(path) * f)
    for i in range(4):
        if along_x:
            a = ox - hx + i * hx / 2.0
            _bx(b, a, a + hx / 2.0, base - 0.4, base + 1.2, oz - hz, oz + hz, "#7a7484" if i % 2 else "#6c6676", studs=True)
        else:
            a = oz - hz + i * hz / 2.0
            _bx(b, ox - hx, ox + hx, base - 0.4, base + 1.2, a, a + hz / 2.0, "#7a7484" if i % 2 else "#6c6676", studs=True)
    ends = ((ox - hx, -1.0), (ox + hx, 1.0)) if along_x else ((oz - hz, -1.0), (oz + hz, 1.0))
    for at, sg in ends:
        lo, hi = ((oz - 4.0, oz + 4.0) if along_x else (ox - 4.0, ox + 4.0))
        _stairs(b, "x" if along_x else "z", at + sg * 3.0, at, lo, hi, base, base + 1.2, "#8a939a", fill=base - 0.4, rise=0.7)
    # which way it faces the line
    if along_x:
        face = "z+" if z > oz else "z-"
    else:
        face = "x+" if x > ox else "x-"
    out = 1.0 if face.endswith("+") else -1.0
    L, W = (9.4, 3.6)
    f0 = base + 1.2
    roof = f0 + 9.0

    def box(u0: float, u1: float, v0: float, v1: float, y0: float, y1: float, col: str, **kw) -> dict:
        """``u`` along the platform, ``v`` out from its back toward the line."""
        w0, w1 = sorted((out * v0, out * v1))
        if along_x:
            return _bx(b, ox + u0, ox + u1, y0, y1, oz + w0, oz + w1, col, **kw)
        return _bx(b, ox + w0, ox + w1, y0, y1, oz + u0, oz + u1, col, **kw)

    box(-L, L, -W, -W + 0.8, f0, f0 + 3.0, c)
    box(-L, L, -W, -W + 0.8, f0 + 7.4, roof, c)
    box(-L + 0.8, L - 0.8, -W + 0.3, -W + 0.5, f0 + 3.0, f0 + 7.4, "#a8dce8", material="glass", alpha=0.3)
    for u in (-L, -L / 3.0, L / 3.0 - 0.8, L - 0.8):
        box(u, u + 0.8, -W, -W + 0.8, f0 + 3.0, f0 + 7.4, c)
    for u in (-L, L - 0.8):
        box(u, u + 0.8, W - 0.8, W, f0, roof, c)
    box(-L - 0.4, L + 0.4, -W - 0.4, W + 0.6, roof, roof + 1.2, _shade(c, -0.2), studs=True)
    box(-L + 1.0, L - 1.0, -W + 1.0, -W + 2.2, f0, f0 + 1.4, "#8a5a3a")
    box(-L + 1.0, L - 1.0, -0.4, 0.4, roof - 0.3, roof + 0.05, "#fff0c8", collide=False, material="neon")
    w0 = (oz if along_x else ox) + out * (W + 0.6)
    u0 = ox if along_x else oz
    _sign(b, face, w0, u0 - L + 0.4, u0 + L - 0.4, roof - 0.1, roof + 2.2, name, INK, ACID, neon=True, proud=0.12)
    turn = math.atan2(x - ox, z - oz)
    for u in (-13.0, -4.0, 4.0, 13.0):
        for w in (1.5, 4.0):
            # (clear of the bench down the back of the shelter)
            sx, sz = (ox + u, oz + out * w) if along_x else (ox + out * w, oz + u)
            b.team_spawn(lane, sx, base + 1.51, sz, turn, stage)
    b.mark("depot", ox, base + 1.5, oz, lane=lane, fraction=round(f, 4), name=name)
    _keep(rect(ox - hx - 5.0, ox + hx + 5.0, oz - hz - 4.0, oz + hz + 4.0))


# ================================================================ odds and ends
def _umbrellatree(b: ArenaArea, x: float, y: float, z: float, s: float, seed: int) -> None:
    """What grows here: a tree of old umbrellas, green as anything."""
    greens = ("#3f9a3a", "#5cb84a", "#2f8048", "#8fd63a", "#4aa86a")
    pinks = ("#f0609c", "#ff8ab8", "#e84a86")
    pal = pinks if seed % 5 == 0 else greens
    b.cyl([x, y + 4.4 * s, z], [1.0 * s, 8.8 * s, 1.0 * s], "#6a4a34")
    for k in range(6):
        a = k * 1.05 + seed
        r = (0.0 if k == 5 else 2.4) * s
        h = (11.6 if k == 5 else 7.2 + 0.7 * (k % 3)) * s
        w = (6.4 if k == 5 else 5.4) * s
        b.cone([x + math.cos(a) * r, y + h, z + math.sin(a) * r], [w, 1.9 * s, w], pal[(k + seed) % len(pal)], collide=False)
        b.cyl([x + math.cos(a) * r, y + h - 1.4 * s, z + math.sin(a) * r], [0.18, 2.2 * s, 0.18], "#4a3a30", collide=False)


def _puddle(b: ArenaArea, x: float, y: float, z: float, w: float, d: float, k: int) -> None:
    _bx(b, x - w / 2.0, x + w / 2.0, y + 0.02, y + 0.07, z - d / 2.0, z + d / 2.0, "#9ad8f0", wrap="mg_puddle%d" % (1 + k % 3), collide=False,
        alpha=-1.0)


def _scatter(b: ArenaArea, land: Land, rng: random.Random) -> None:
    """What lies about: puddles, umbrella trees, shells of cars, drums,
    cones, trolleys -- never on a line or in a way through."""
    hx, hz = HALF

    def level(x: float, z: float, r: float) -> Optional[float]:
        g = land.height(x, z)
        for dx in (-r, 0.0, r):
            for dz in (-r, 0.0, r):
                if abs(land.height(x + dx, z + dz) - g) > 0.05:
                    return None
        return g

    # puddles first: they lie flat and take no room
    n = 0
    wet: List[Tuple[float, float, float, float]] = []
    for _ in range(900):
        if n >= 64:
            break
        x, z = rng.uniform(-hx + 14.0, hx - 14.0), rng.uniform(-hz + 14.0, hz - 14.0)
        if RIVER[0] - 6.0 < x < RIVER[1] + 6.0 or _blocked(x, z, 5.0) or not off_lines(LANES, x, z, 3.0, 5.0):
            continue
        w, d = rng.uniform(6.0, 14.0), rng.uniform(5.0, 10.0)
        g = level(x, z, max(w, d) / 2.0)
        if g is None or blocked_by(wet, x, z, max(w, d) / 2.0):
            continue
        wet.append(rect(x - w / 2.0, x + w / 2.0, z - d / 2.0, z + d / 2.0))
        _puddle(b, x, g, z, w, d, n)
        if n % 3 == 0:
            _rig("ripples", x, g + 0.1, z, min(w, d) * 0.4)
        n += 1
    n = 0
    for _ in range(1500):
        if n >= 46:
            break
        x, z = rng.uniform(-hx + 10.0, hx - 10.0), rng.uniform(-hz + 10.0, hz - 10.0)
        if x < -110.0 and z < -120.0 or RIVER[0] - 4.0 < x < RIVER[1] + 4.0:
            continue
        if _blocked(x, z, 4.0) or not off_lines(LANES, x, z, 3.0, 9.0):
            continue
        _umbrellatree(b, x, land.height(x, z) - 0.2, z, rng.uniform(0.85, 1.35), n)
        _keep(rect(x - 3.0, x + 3.0, z - 3.0, z + 3.0))
        n += 1
    n = 0
    for _ in range(1500):
        if n >= 120:
            break
        x, z = rng.uniform(-hx + 8.0, hx - 8.0), rng.uniform(-hz + 8.0, hz - 8.0)
        if RIVER[0] - 4.0 < x < RIVER[1] + 4.0 or _blocked(x, z, 3.4) or not off_lines(LANES, x, z, 3.0, 8.0):
            continue
        g = land.height(x, z)
        kind = rng.random()
        if kind < 0.16:
            if level(x, z, 5.0) is None:
                continue
            car(b, x, z, rng.choice(("x", "z")), rng.choice(CARS), y=g)
            r = 6.4
        elif kind < 0.42:
            c = rng.choice(CARS)
            for j in range(rng.randint(1, 3)):
                px, pz = x + (j % 2) * 3.0 - 1.5, z + (j // 2) * 2.8
                b.cyl([px, land.height(px, pz) + 1.8, pz], [2.6, 3.8, 2.6], c)
                b.cyl([px, land.height(px, pz) + 3.74, pz], [2.2, 0.1, 2.2], _shade(c, -0.4), collide=False)
            r = 3.0
        elif kind < 0.62:
            _cube(b, x - 3.0, x + 3.0, g - 0.6, g + 3.8, z - 2.6, z + 2.6, rng)
            if rng.random() < 0.4:
                _cube(b, x - 2.4, x + 2.6, g + 3.8, g + 7.8, z - 2.2, z + 2.0, rng)
            r = 3.4
        elif kind < 0.8:
            _tyrestack(b, x, g - 0.2, z, rng.randint(1, 4), rng.uniform(1.8, 2.6), 1.4)
            r = 2.8
        else:
            for j in range(3):
                px, pz = x + j * 2.6 - 2.6, z + 0.6 * math.sin(j * 2.0)
                _cone(b, px, land.height(px, pz), pz, 3.0)
            r = 3.4
        _keep(rect(x - r, x + r, z - r, z + r))
        n += 1


# ==================================================================== edge
WHEEL = ("#17a598", "#2ab8e0", "#2a5fd0", "#8248d4", "#d04ab8", "#f0608c", "#e0342a", "#f0701e", "#f6c21e", "#a8cc2e", "#4cb83e")


def _mix(a: str, c: str, k: float) -> str:
    p, q = int(a[1:], 16), int(c[1:], 16)
    return "#%02x%02x%02x" % tuple(int(round(((p >> s) & 255) * (1.0 - k) + ((q >> s) & 255) * k)) for s in (16, 8, 0))


def _edge(b: ArenaArea, land: Land, rng: random.Random) -> None:
    """The yard has no fence; it has what it has not sorted yet.  Cliffs of
    crushed cars and containers all round, ragged along the top, and over
    them more of it, and other cranes, going off into the haze."""
    hx, hz, m = b.half_x, b.half_z, b.margin

    def hue(x: float, z: float, k: int) -> str:
        """Somebody has been sorting it by colour: once round the wheel."""
        t = (math.atan2(z / hz, x / hx) / (2.0 * math.pi) + 0.5) * len(WHEEL)
        i = int(t) % len(WHEEL)
        if k % 7 == 5:
            return CREAM
        return _mix(WHEEL[i], WHEEL[(i + 1) % len(WHEEL)], (t - int(t)))

    for side in ("z-", "z+", "x-", "x+"):
        along_x = side in ("z-", "z+")
        sg = -1.0 if side.endswith("-") else 1.0
        lo, hi = ((-hx - m, hx + m) if along_x else (-hz, hz))
        u = lo
        k = 0
        while u < hi - 0.5:
            w = min(hi - u, rng.uniform(11.0, 17.0))
            if hi - (u + w) < 5.0:
                w = hi - u
            mid = u + w / 2.0
            high = 0.0
            for j in range(5):
                t = max(-hx + 1.0, min(hx - 1.0, u + w * j / 4.0)) if along_x else max(-hz + 1.0, min(hz - 1.0, u + w * j / 4.0))
                for dd in (2.0, 7.0, 12.0):
                    high = max(high, land.height(t, sg * (hz - dd)) if along_x else land.height(sg * (hx - dd), t))
            in0 = sg * (hz if along_x else hx)
            out0 = in0 + sg * m
            y0 = 0.0
            y1 = high + rng.uniform(13.5, 16.0)
            tiers = rng.randint(2, 4)
            for j in range(tiers + 1):
                proud = rng.uniform(0.0, 1.4) if j else 0.0
                a, e = sorted((in0 - sg * 0.0 + sg * proud, out0))
                kind = (k + j) % 4
                at = (in0, mid) if not along_x else (mid, in0)
                c = _shade(hue(at[0], at[1], k * 3 + j), rng.uniform(-0.16, 0.12))
                wrap = "mg_bales" if kind in (0, 2) else ("mg_corr" if kind == 1 else "mg_cube%d" % rng.randint(1, 4))
                if along_x:
                    _bx(b, u, u + w, y0, y1, a, e, c, wrap=wrap)
                else:
                    _bx(b, a, e, y0, y1, u, u + w, c, wrap=wrap)
                y0 = y1
                y1 = y0 + rng.uniform(7.0, 13.0)
            u += w
            k += 1
    # beyond: the rest of it
    b.box([0.0, -1.8, 0.0], [3400.0, 1.0, 3200.0], "#6a4a48", collide=False)
    haze = ("#b8705a", "#a8625a", "#c88460", "#8a5a62", "#b87a72")
    for k in range(58):
        a = k * 2.0 * math.pi / 58.0 + rng.uniform(-0.04, 0.04)
        r = rng.uniform(560.0, 900.0)
        x, z = math.cos(a) * r * 1.12, math.sin(a) * r * 0.92
        h = rng.uniform(40.0, 128.0) * (0.7 + 0.5 * (r - 560.0) / 340.0)
        w = rng.uniform(60.0, 130.0)
        c = _mix(hue(x, z, 1), haze[k % 5], 0.55 + 0.25 * (r - 560.0) / 340.0)
        y0 = 0.0
        for j in range(3):
            hh = h * (0.5, 0.3, 0.2)[j]
            ww = w * (1.0, 0.74, 0.44)[j]
            _bx(b, x - ww / 2.0, x + ww / 2.0, y0 - 2.0 if j == 0 else y0, y0 + hh, z - ww * 0.4, z + ww * 0.4, _shade(c, 0.05 * j),
                collide=False, wrap="mg_bales")
            y0 += hh
    for k in range(7):
        a = 0.5 + k * 0.9
        r = 640.0 + 40.0 * (k % 3)
        x, z = math.cos(a) * r, math.sin(a) * r * 0.9
        h = 150.0 + 24.0 * (k % 3)
        _bx(b, x - 4.0, x + 4.0, -1.5, h, z - 4.0, z + 4.0, "#8a4a3a", collide=False)
        b.box([x + math.cos(a * 3.0) * 40.0, h + 3.0, z + math.sin(a * 3.0) * 40.0], [150.0, 6.0, 6.0], "#9a5444",
              r=[0.0, -a * 3.0, 0.0], collide=False)
        _rig("farlights", x, h + 8.0, z, k)
    # flat out in the west, where the sun is
    for k in range(9):
        x, z = -hx - 90.0 - 34.0 * k, 60.0 + 26.0 * math.sin(k * 1.7)
        b.cyl([x, 39.0 + 9.0 * (k % 3), z * 2.2 - 190.0], [12.0, 81.0 + 18.0 * (k % 3), 12.0], "#a8625a", collide=False)


# ==================================================================== rigs
def _rigs(b: ArenaArea, land: Land) -> None:
    """Hand everything that moves to the client.  Small things that come by
    the dozen go in one rig a kind, as points."""
    mid = (0.0, 40.0, 0.0)

    def pts(key: str, kind: str, place: Tuple[float, float, float] = mid) -> None:
        rows = RIGS.get(key) or []
        if rows:
            b.rig(kind, *place, pts=[[round(v, 2) for v in b.at(*row[:3])] + list(row[3:]) for row in rows])

    for key in ("drums", "candles", "pipes", "tellies", "signals", "blinkers", "clocks", "cells", "spouts", "conduits", "gauges",
                "ripples", "eyes", "boteyes", "farlights", "sunflowers", "vacuums"):
        pts(key, "mg_" + key)
    # people: a role each, where they stand
    who = []
    for key in ("clerk", "clerk2", "barkeep", "cook", "organist", "drinkers", "breakfasters", "traders", "neighbours", "queue", "chess",
                "tourists", "critics", "stokers", "audience", "icecream", "icefisher"):
        for row in RIGS.get(key) or []:
            who.append((key, row))
    for k, (role, row) in enumerate(who):
        x, y, z = row[:3]
        b.rig("mg_folk", x, y, z, role=role, seed=k, args=list(row[3:]))
    for x, y, z, k in RIGS.get("smokes") or []:
        b.rig("rr_smoke", x, y, z, wind=[1.6, 0.5], rate=0.5 if k < 10 else 0.9, h=16.0 if k < 10 else 46.0, size=1.6 if k < 10 else 6.0,
              colour="#e8dcd4" if k < 10 else "#8a7474")
    for x, y, z, q, n in RIGS.get("washing") or []:
        b.rig("mg_washing", x, y, z, q=list(q), n=n)
    for x, y, z, q in (RIGS.get("mirrorballs") or []):
        b.rig("mg_mirrorball", x, y, z, q=list(q))
    for x, y, z, q in (RIGS.get("lostsocks") or []):
        b.rig("mg_washing", x, y, z, q=list(q), n=16, socks=1)
    for x, y, z, path in (RIGS.get("sledge") or []) + (RIGS.get("roller") or []):
        key = "mg_sledge" if x < 0 else "mg_roller"
        b.rig(key, x, 20.0, z, path=[b.at(*p) for p in path])
    for x, y, z, q in RIGS.get("hopper") or []:
        b.rig("mg_hopper", x, y, z, q=list(q))
    for x, y, z, k, q in RIGS.get("weldarms") or []:
        b.rig("mg_weldarm", x, y, z, seed=k, q=list(q))
    simple = {"crane": "h", "foam": "", "crusher": "", "grab": "", "coil": "", "chandelier": "drop", "whale": "", "vanes": "seed",
              "cablevers": "side", "periscope": "", "screw": "", "honker": "", "baths": "h", "breakfast": "", "steam": "seed",
              "propeller": "", "tyreswing": "floor", "coaster": "", "bulbs": "w,h", "lostbits": "", "sleeperhead": "", "sleeperarm": "",
              "heart": "", "rollers": "w", "buzz": "seed,colour", "neons": "seed", "ladle": "floor", "fires": "", "exhibits": "seed",
              "band": "", "scale": "", "tipper": "", "magnetfridge": "", "arcs": "half"}
    for key, names in simple.items():
        for row in RIGS.get(key) or []:
            extra = dict(zip([n for n in names.split(",") if n], row[3:]))
            b.rig("mg_" + key, row[0], row[1], row[2], **extra)

    def world(area: Tuple[float, float, float, float]) -> List[float]:
        (x0, _, z0), (x1, _, z1) = b.at(area[0], 0.0, area[2]), b.at(area[1], 0.0, area[3])
        return [round(x0, 2), round(x1, 2), round(z0, 2), round(z1, 2)]

    for x, y, z, area in RIGS.get("dogs") or []:
        b.rig("mg_dogs", x, y, z, area=world(area))
    for x, y, z, x1 in RIGS.get("lorry") or []:
        path = [b.at(u, land.height(max(-399.0, min(-216.0, u)), z), z) for u in range(-430, int(x1) + 1, 6)]
        b.rig("mg_lorry", x, y, z, path=path)
    for x, y, z, area, floor in RIGS.get("drips") or []:
        b.rig("mg_drips", x, y, z, area=world(area), floor=floor)
    # the air, the river, the birds
    b.rig("mg_weather", 0.0, 30.0, 0.0, half=[HALF[0], HALF[1]])
    run = world((RIVER[0], RIVER[1], -240.0, 240.0))
    b.rig("mg_river", (RIVER[0] + RIVER[1]) / 2.0, 2.0, 0.0, z0=run[2], z1=run[3], w=11.0)
    loose = []
    for lane in ("a", "b"):
        path = LANE_OF[lane]
        total = rails.length(path)
        for k in range(58):
            f = 0.24 + 0.58 * k / 57.0
            x, z, _ = rails.beside(path, total * f, (7.4 + 4.0 * (k % 3)) * (1.0 if k % 2 else -1.0))
            if RIVER[0] - 1.0 < x < RIVER[1] + 1.0 or _in(CATH, x, z, 3.0) or _in(PIT, x, z, 1.0):
                continue
            loose.append([round(v, 2) for v in b.at(x, max(land.height(x, z), 0.0) + 0.1, z)] + [k % 5])
    b.rig("mg_loose", 0.0, STREET, 0.0, pts=loose)
    perches = [b.at(*p) for p in ((-20.0, GALLERY + 3.2, 39.0), (-14.0, GALLERY + 3.2, 39.0), (16.0, GALLERY + 3.2, -39.0),
                                  (22.0, GALLERY + 3.2, -39.0), (-2.0, GALLERY + 3.2, 39.0))]
    b.rig("mg_pigeons", 0.0, GALLERY + 3.0, 0.0, perches=perches, seed=3)
    b.rig("mg_pigeons", -190.0, STREET, 16.0, spots=[[round(v, 2) for v in b.at(-190.0 + dx, STREET + 0.1, 15.0 + dz)] for dx, dz in
                                                    ((-9.0, 0.0), (-5.0, 2.6), (0.0, 0.6), (4.6, 2.4), (9.0, 0.4))], seed=9)
    b.rig("mg_gulls", 170.0, 58.0, -60.0, r=54.0, n=6)
    b.rig("mg_gulls", -340.0, 52.0, 40.0, r=44.0, n=5)


# ==================================================================== build
def build(b: ArenaArea) -> None:
    rng = random.Random(0x3A67E7)
    del KEEP[:]
    for store in (RIGS, PADS, STATE, BASES):
        store.clear()
    land = _land()
    covers = {}
    for lane in ("a", "b"):
        path = LANE_OF[lane]
        spans = [rails.span_of(path, a - 1.0, e + 1.0, -130.0, 130.0) for a, e in (TUNNEL_1, (CATH[0], CATH[1]), TUNNEL_2)]
        spans.append(rails.span_of(path, -110.0, -70.0, -84.0, -72.0) if lane == "a" else rails.span_of(path, -110.0, -70.0, 72.0, 84.0))
        covers[lane] = [[round(d0, 1), round(d1, 1)] for d0, d1 in spans]
    b.extra.update({
        "accent": VIOLET, "twist": "magnet",
        "lanes": {"a": world_lane(b, LANE_A, YS), "b": world_lane(b, LANE_B, YS)},
        "names": {"a": "the Copper line", "b": "the Chrome line"},
        "magnet": {"crane": b.at(CRANE[0], 124.0, CRANE[1]), "near": NEAR, "far": FAR, "covers": covers},
    })
    ground(b, GROUND, soil="#4a342a")
    land.build(b, EARTH[0])
    for lane, path in (("a", LANE_A), ("b", LANE_B)):
        total = rails.length(path)
        bare = [rails.span_of(path, CATH[0], CATH[1], -60.0, 60.0), rails.span_of(path, RIVER[0], RIVER[1], -130.0, 130.0)]
        lay_piece(b, path, YS, rise=0.0 if lane == "a" else -0.006, ballast="#6a5c58", rail="#e0905a" if lane == "a" else "#d4dce4",
                  sleeper="#4a3a36", skip=[(d0, min(total, d1)) for d0, d1 in bare])
    _start(b, "a", rng)
    _start(b, "b", rng)
    for row in HALTS:
        _halt(b, *row)
    levers_at(b, land, LANE_OF, LEVER_SPOTS, KEEP)
    common.place_coal(b, COAL, BASES, rng, KEEP)
    _cellar(b, land, rng)
    _pit(b, rng)
    _river(b, land, rng)
    _bridges(b, rng)
    _cathedral(b, rng)
    _mast(b)
    _cabs(b, land, rng)
    _belts(b, land, rng)
    _gates(b, land, rng)
    _heights(b, land, rng)
    _submarine(b, land, rng)
    _canyon(b, land, rng)
    _parvis(b, land, rng)
    _village(b, land, rng)
    _regret(b, land, rng)
    _lost(b, land, rng)
    _crushmore(b, land, rng)
    _sleeper(b, land, rng)
    _hall(b, land, rng)
    _tyretunnel(b, land, rng)
    _ends(b, land, rng)
    _letters_hill(b, land, rng)
    _bowl(b, land, rng)
    _glacier(b, land, rng)
    _dunes(b, land, rng)
    _scatter(b, land, rng)
    _edge(b, land, rng)
    _rigs(b, land)
    for x, z, name in PLACES:
        b.landmark(float(x), float(z), name)
    for view in VIEWS:
        b.camera(*view)


PLACES = ((-350, -150, "the weighbridge"), (-350, 150, "the tipping yard"), (-392, 0, "the gates"), (-351, -93, "the yard office"),
          (-346, 90, "the kennels"), (-190, 0, "Spin Cycle Square"), (-193, -44, "the Tumble Inn"), (-193, 44, "the launderette"),
          (-150, 0, "the archway"), (-206, -104, "the submarine"), (-206, 104, "Cube Canyon"), (-112, 0, "the pit"),
          (0, 0, "the Scrap Cathedral"), (3, -74, "the north cab"), (3, 74, "the south cab"), (0, 20, "the crossing"),
          (-180, -226, "the Deep Freeze"), (-230, -170, "the White Goods Glacier"), (-209, 222, "Mount Crushmore"),
          (30, -144, "the All Day Breakfast"), (10, -190, "Omnibus Village"), (54, 153, "the Regret"), (-78, 156, "the lost property"),
          (170, 0, "the long bus"), (170, -104, "the container bridge"), (170, 104, "the coaster bridge"), (170, 60, "the river of bottles"),
          (280, 0, "the Sleeper"), (248, 51, "the last production line"), (222, -104, "the shredder hall"), (222, 104, "the tyre tunnel"),
          (258, -190, "Dead Letter Hill"), (250, 196, "the tyre dunes"), (354, 160, "the furnace"), (354, -170, "the showroom"),
          (348, 0, "the Hubcap Bowl"))
VIEWS = ((-300.0, 60.0, 118.0, -40.0, 46.0, -20.0), (-150.0, 41.0, 9.0, 20.0, 44.0, -10.0), (128.0, 46.0, 96.0, 20.0, 30.0, -20.0),
         (196.0, 60.0, 84.0, 290.0, 34.0, -30.0), (-46.0, 42.0, 34.0, 30.0, 24.0, -16.0), (-150.0, 58.0, -210.0, -210.0, 22.0, -90.0))
