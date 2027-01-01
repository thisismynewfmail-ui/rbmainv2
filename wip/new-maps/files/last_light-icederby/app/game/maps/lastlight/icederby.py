"""Lake Harrow Ice Derby -- the ice-fishing derby on the frozen lake, a clear
and bitter night under the northern lights.

Layout (north is +z)::

   z +280 ......... the woods (three terraces of pines, the county road) ........ TOBOGGAN HILL ..
          THE SUGAR SHACK     HARROW LODGE (safe room)      the car park          (fourteen steps
          the plough          its terrace and roof deck     THE BAIT & DINER       up, the tower,
   z +150 ============================ Shore Road ==================================  the chute)
          the marina yard       steps     THE BOATHOUSE                         |  the chairlift
   z +110 ~~~~~~~~~~ ramp ~~~~~~~~~~~~~~  [stair down]  ~~~~~~~~~~~~~~~~~~~~~~~~~ | ~~~~~~~~~~~~~~
          SHANTY TOWN: the chapel, the         :                  snowmobile row  |  the sled dogs
          Tiki, the Hilton, the Keep           :  the clear ice                 splat
          == Smelt Lane ==  THE ICE HOLE    =========  THE WEIGH-IN (the sturgeon)
          the town square   THE GOLDEN     [ THE RINK ] THE DERBY STAGE (the air horn)
   z  -10 ====== Perch Avenue ============:=[ o    o  ]===== the ski trail ==================
          the school bus, the trout,       =========            THE FRY TENT
          the barber, the bank                 :
   z  -90 ^^^^ THE GROANER (the pressure ridge) :
          THE SKI PLANE   SCULPTURE ROW     [ICE PALACE]    THE ICE MAZE   THE ICE HARVEST,
          (nose down)     (the yeti)        [ + throne ]                   the sauna, the plunge
   z -280 .............................. the far shore ..........................................

   under it all, THE AQUASCOPE (1889): the boathouse stair -- the north
   gallery -- the ROTUNDA under centre ice -- the south gallery -- the
   Queen's Stair up into the palace; and a west gallery to the cellar of
   the Ice Hole.

Everybody deploys in Harrow Lodge, up on the bank, with the whole derby
spread out below its terrace.

What makes it this place:

* **The town on the ice.**  Two dozen shanties on streets of packed snow,
  with road signs, a traffic light, a chapel, a casino, a bank (all assets
  frozen), a hotel you slide into, a school bus, a shack shaped like a trout
  and one built upside down.  The infected come up out of the fishing holes
  between them.
* **The Aquascope.**  An iron-and-glass viewing gallery the Victorians sank
  under the lake: twelve wide, twelve high, lamplit, with the green water all
  round it, the wrecks on the bottom, the big fish going by -- and clear ice
  overhead, so that from the Rotunda you look up through centre ice at the
  feet of whatever is on the rink.  Three stairs down, no dead ends.
* **The rink.**  The lure is the derby's air horn, a truck's worth of
  trumpet on a compressor sled on the stage: blow it and the horde comes for
  centre ice, between two stands full of guns, with propane at the gates.
* **Up and down.**  The bank in terraces, the lodge's roof, the toboggan
  hill and the tower on top of it (forty-four up) with the chute down to the
  ice, the palace ramparts and their slides, the pressure ridge, the maze's
  catwalk, the galleries eighteen under.
"""
from __future__ import annotations

import math
import random
from typing import Dict, List, Optional, Sequence, Tuple

from .kit import (
    FLOOR, GLASS, STEEL, STEEL_DARK, WARM, WOOD, WOOD_DARK, WOOD_LIGHT, Area, Surfaces,
    barrel_spot, building, carve, crenels, deploy_pad, flight, gable, holed_wall, plate, rect, room_walls,
    sign_decal, slab, strip_light, supply_ammo, supply_med, threshold, wall, wall_sign)
from ..relay.kit import board_letters, ellipse_rects, tier_stack

Rect = Tuple[float, float, float, float]

HALF = 280.0
# (the "sun" is the moon: high over the far shore, south-east, blue-white)
SKY = {"top": "#0d1856", "horizon": "#2f58a6", "sun": [0.44, 0.78, -0.52],
       "clouds": 0.08, "tint": "#b0d0ff"}
AMBIENT = "#dce6ff"
GROUND = "#8fb8d8"
FOG = 700.0

# ----------------------------------------------------------------- palette
SNOW = "#d2e5ff"
SNOW_HI = "#e4f1ff"
SNOW_LO = "#aac6ec"
PACKED = "#9fb9dd"
ICE_C = ("#4fb4e0", "#5cc2ea", "#45a5d4", "#68cdf0")
ICE_WHITE = "#dff0fb"
ICE_CLEAR = "#a8ecf4"
PALACE = "#8fdcf6"
PALACE_HI = "#c4f0fc"
PALACE_LO = "#58b4e0"
ROCK = "#56627c"
ROCK_DARK = "#434e66"
LOG = "#8a5230"
LOG_DARK = "#5e3820"
LOG_LIGHT = "#b87a48"
IRON = "#2a5248"
IRON_HI = "#2f8a78"
BRASS = "#e2a83a"
RED = "#e23a34"
ORANGE = "#ff8a2a"
YELLOW = "#ffce3a"
GREEN = "#2fae66"
TEAL = "#1fa8a0"
BLUE = "#2a6ae0"
NAVY = "#1c2c5c"
PINK = "#ff6fae"
PURPLE = "#8a4ad8"
WHITE = "#f6f8fb"
BLACK = "#20242e"
CREAM = "#fbe9c4"
DECK = "#b98a5a"
PINE_C = ("#1d5a4a", "#22664f", "#195045")
NEON_CYAN = "#4af2ff"
NEON_GREEN = "#5affa0"
NEON_PINK = "#ff5ab8"
NEON_AMBER = "#ffc04a"
NEON_RED = "#ff4a3a"
WATER_LIT = "#22d8b4"
WATER_DARK = "#0c3a4c"

# ------------------------------------------------------------------ levels
LIP, SHORE, BENCH, WOODS = 2.0, 4.0, 10.0, 16.0
UNDER = -3.0             # the underside of the ice over the open water
BED = -26.0              # the bottom of the lake
GAL = -18.0              # the Aquascope's floor
VAULT = -6.4             # its crown

# ------------------------------------------------------------------ places
AX = 20.0                # the axis: boathouse, rink, palace
AZ = -10.0               # centre ice
RINK = rect(-38.0, 78.0, -38.0, 18.0)
HOLLOW = rect(-64.0, 104.0, -132.0, 84.0)         # open water under the ice

COVE = rect(-22.0, 62.0, 104.0, 144.0)            # the shore cut back round the boathouse
BOATH = rect(-12.0, 52.0, 90.0, 134.0)
BOAT_Y = 1.2
NSTAIR = rect(14.0, 26.0, 80.0, 109.0)            # down from the boathouse
NOPEN = rect(14.0, 26.0, 91.2, 109.0)

LODGE = rect(-78.0, 14.0, 188.0, 232.0)
LODGE_Y = BENCH
UP_Y = 21.0              # the lodge's upper floor
ROOF_Y = 33.2            # its roof deck
TERR = rect(-78.0, 14.0, 170.0, 188.0)

ROAD_Z = (144.0, 158.0)
BENCH_Z = 170.0          # where the lodge's terrace drops to the road
BENCH_X = 46.0           # and east of here it stands further back
BENCH_Z2 = 192.0
HILL_X = 116.0
HILL_C = (200.0, 212.0)
HILL_TOP = 28.0
TOWER_Y = 44.0
CHUTE = rect(196.0, 204.0, 62.0, 198.0)

# the streets of the town (packed snow)
PERCH = rect(-262.0, -42.0, -17.0, -3.0)
AUGER = rect(-157.0, -143.0, -80.0, 96.0)
SMELT = rect(-246.0, -60.0, 52.0, 62.0)
TIPUP = rect(-246.0, -60.0, -58.0, -48.0)
HOOK = rect(-216.0, -208.0, -48.0, 52.0)
SINKER = rect(-118.0, -107.0, -3.0, 52.0)
RAMP = rect(-162.0, -138.0, 96.0, 118.0)          # the ice road up to Shore Road

SQUARE = rect(-206.0, -159.0, -3.0, 20.0)
CHAPEL = rect(-194.0, -174.0, 20.0, 50.0)
BAR = rect(-98.0, -62.0, 2.0, 40.0)
WOPEN = rect(-76.0, -66.0, 12.0, 28.0)            # the bar's cellar stair
CASINO = rect(-142.0, -120.0, 0.0, 28.0)
BUS = rect(-204.0, -162.0, -31.0, -21.0)
TROUT = rect(-141.0, -107.0, -44.0, -28.0)

PAL = rect(-36.0, 76.0, -250.0, -150.0)           # the ice palace
PAL_Y = 0.6
SSTAIR = rect(14.0, 26.0, -177.0, -150.0)         # the Queen's Stair
SOPEN = rect(14.0, 26.0, -177.0, -160.0)
MAZE = rect(108.0, 204.0, -246.0, -150.0)
STAGE = rect(88.0, 126.0, -36.0, 16.0)
STAGE_Y = 3.0
TENT = rect(150.0, 214.0, -64.0, -20.0)
PLANE = (-196.0, -196.0)
CHANNEL = rect(222.0, 246.0, -196.0, -96.0)       # where the harvesters cut the ice
SKATE = rect(64.0, 122.0, -128.0, -86.0)          # the old pond, where somebody will not stop skating

# the fishing holes: (x, z).  The infected come up through them.
HOLES: Tuple[Tuple[float, float], ...] = (
    (-224.0, 32.0), (-168.0, 40.0), (-126.0, 40.0), (-232.0, -34.0), (-150.0, -92.0), (-92.0, 86.0),
    (-196.0, 92.0), (-256.0, 74.0), (-70.0, -88.0), (-54.0, 70.0), (120.0, 58.0), (118.0, -78.0),
    (150.0, -92.0), (204.0, -88.0), (-106.0, -132.0), (232.0, 14.0), (92.0, -110.0), (-30.0, -84.0))


# ================================================================ helpers
class _Covers:
    """Paving laid on a terrace: like the kit's Surfaces, but on a floor of
    its own height."""

    def __init__(self, b: Area, y: float):
        self.b, self.y = b, y
        self.laid: List[Rect] = []

    def reserve(self, r: Rect) -> None:
        self.laid.append(r)

    def lay(self, r: Rect, top: float, colour: str, **kw) -> None:
        for piece in carve(r, self.laid):
            if piece[1] - piece[0] > 1e-3 and piece[3] - piece[2] > 1e-3:
                slab(self.b, piece, self.y + top, top, colour, **kw)
        self.laid.append(r)


def _grow(r: Rect, m: float) -> Rect:
    return (r[0] - m, r[1] + m, r[2] - m, r[3] + m)


def _hits(r: Rect, others: Sequence[Rect]) -> bool:
    return any(r[0] < o[1] and r[1] > o[0] and r[2] < o[3] and r[3] > o[2] for o in others)


def _wrap(part: Dict) -> Dict:
    """Print a part's decal over every face of it rather than on the front."""
    part["dw"] = 1
    return part


TURN = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}
OUT = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}


def _face(b: Area, x: float, y: float, z: float, w: float, h: float, facing: str, decal: str,
          colour: str = WHITE, d: float = 0.12, **kw) -> Dict:
    """A picture on a wall face at (x, z), ``d`` proud of it, not solid."""
    ox, oz = OUT[facing]
    kw.setdefault("collide", False)
    return b.box([x + ox * d / 2.0, y, z + oz * d / 2.0], [w, h, d], colour,
                 r=[0.0, TURN[facing], 0.0], decal=decal, **kw)


def _flat(b: Area, x: float, y: float, z: float, w: float, d: float, decal: str) -> None:
    """A painting lying on a floor at ``y``, only its own ink showing: a pool
    of lamplight, a crack in the ice, a rug."""
    b.box([x, y + 0.05, z], [w, d, 0.04], "#ffffff", r=[-math.pi / 2.0, 0.0, 0.0], decal=decal,
          collide=False, alpha=-1.0)


def _glow(b: Area, x: float, y: float, z: float, w: float, d: float, colour: str = "warm") -> None:
    """A pool of light on the floor: warm, cyan, green, pink, red, violet."""
    b.box([x, y + 0.07, z], [w, d, 0.04], "#ffffff", r=[-math.pi / 2.0, 0.0, 0.0],
          decal="icederby_glow_" + colour, collide=False, material="neon", alpha=-1.0)


def _neon(b: Area, p, s, colour: str, **kw) -> Dict:
    kw.setdefault("collide", False)
    return b.box(p, s, colour, material="neon", **kw)


def _lamp(b: Area, x: float, z: float, y: float = 0.0, h: float = 13.0, colour: str = WARM,
          glow: str = "warm", pole: str = "#2c3a58", arm: str = "", pool: float = 20.0) -> None:
    """A street lamp of the derby: a square post, a snow-capped lantern, and
    the light it throws on the snow."""
    b.box([x, y + 0.5, z], [2.0, 1.0, 2.0], pole)
    b.box([x, y + 1.0 + (h - 1.0) / 2.0, z], [0.8, h - 1.0, 0.8], pole)
    dx, dz = OUT[arm] if arm else (0.0, 0.0)
    lx, lz = x + dx * 3.0, z + dz * 3.0
    if arm:
        b.box([x + dx * 1.9, y + h - 0.3, z + dz * 1.9],
              [3.0 if dx else 0.5, 0.5, 3.0 if dz else 0.5], pole)
        b.box([lx, y + h - 0.2, lz], [2.4, 0.5, 2.4], pole)
        _neon(b, [lx, y + h - 1.15, lz], [1.7, 1.4, 1.7], colour)
        b.box([lx, y + h + 0.25, lz], [2.2, 0.4, 2.2], SNOW_HI)
    else:
        b.box([x, y + h + 0.2, z], [2.4, 0.4, 2.4], pole)
        _neon(b, [x, y + h + 1.2, z], [1.8, 1.6, 1.8], colour)
        b.box([x, y + h + 2.2, z], [2.6, 0.4, 2.6], pole)
        b.box([x, y + h + 2.65, z], [2.2, 0.5, 2.2], SNOW_HI)
    if pool:
        _glow(b, lx, y, lz, pool, pool, glow)


def _pine(b: Area, x: float, z: float, y: float = 0.0, s: float = 1.0, k: int = 0,
          snow: bool = True) -> None:
    """A blocky pine: a square trunk, three skirts of needles each narrower
    than the last, snow lying on every one -- solid, all of it (somebody up
    on a terrace is level with the branches)."""
    th = 5.8 * s
    b.box([x, y + th / 2.0, z], [1.7 * s, th, 1.7 * s], LOG_DARK)
    top = y + th
    for i, (w, h) in enumerate(((9.0, 4.0), (6.6, 3.8), (3.8, 3.8))):
        b.box([x, top + h * s / 2.0, z], [w * s, h * s, w * s], PINE_C[(k + i) % 3])
        top += h * s
        if snow:
            b.box([x, top + 0.2 * s, z], [(w - 0.9) * s, 0.4 * s, (w - 0.9) * s], SNOW)
            top += 0.1 * s


def _flag_sign(b: Area, x: float, z: float, text: str, facing: str, bg: str = GREEN,
               fg: str = WHITE, y: float = 0.0, h: float = 8.0, w: float = 6.4) -> None:
    """A street sign on its post."""
    b.box([x, y + h / 2.0, z], [0.5, h, 0.5], STEEL_DARK, material="metal")
    wall_sign(b, x, y + h + 0.8, z, w, 1.6, sign_decal(text, bg, fg, w / 1.6), facing, bg)


def _icicles(b: Area, axis: str, at: float, lo: float, hi: float, y: float, rng: random.Random,
             every: float = 2.2) -> None:
    """A fringe of icicles under an eave, long and short."""
    n = max(2, int((hi - lo) / every))
    for i in range(n):
        u = lo + (hi - lo) * (i + 0.5) / n + rng.uniform(-0.4, 0.4)
        h = rng.choice((0.6, 0.9, 1.3, 1.9))
        p = [u, y - h / 2.0, at] if axis == "x" else [at, y - h / 2.0, u]
        b.box(p, [0.3, h, 0.3], "#d8f4ff", collide=False)


# ================================================================ the build
def build(b: Area) -> None:
    rng = random.Random(0x1CE)
    for found in (LAMPS, STEAM, FIRES, STRINGS, FLAGS, CRACKS, VATS, WEEDS):
        del found[:]
    SPOT.clear()
    b.extra.update({"weather": "snow", "accent": "#5affc0"})
    s = Surfaces(b)
    _lake(b, s, rng)
    _shores(b, rng)
    _bank(b, rng)
    _hill(b, rng)
    _backdrop(b, rng)
    _road(b, rng)
    _lodge(b)
    _diner(b)
    _car_park(b)
    _sugar_shack(b)
    _marina(b)
    _woods(b, rng)
    _aquascope(b, rng)
    _boathouse(b, s)
    _rink(b, s)
    _stage(b, s)
    _weigh_in(b, s)
    _avenue(b, s)
    _bar(b, s)
    _casino(b, s)
    _chapel(b, s)
    _keep(b, s)
    _trout(b, s)
    _bus(b, s)
    _hotel(b, s)
    _square(b, s)
    _bank_shack(b, s)
    _barber(b, s)
    _disco(b, s)
    _tiki(b, s)
    _jail(b, s)
    _upside(b, s)
    _radio(b, s)
    _sushi(b, s)
    _library(b, s)
    _no_fishing(b, s)
    _gas(b, s)
    _odds(b, s, rng)
    _streets(b, s, rng)
    _groaner(b, s, rng)
    _plane(b, s)
    _sculptures(b, s)
    _palace(b, s)
    _maze(b, s)
    _tent(b, s)
    _trail(b, s)
    _dogs(b, s)
    _harvest(b, s, rng)
    _tower(b, s)
    _fans(b)
    _floes(b, s, rng)
    _bulbs()
    _more_supplies(b)
    _zombie_spawns(b)
    _marks(b)
    _rigs(b)
    b.camera(-90.0, 58.0, 150.0, 20.0, 0.0, -60.0)
    b.camera(-40.0, 14.0, 70.0, -170.0, 8.0, -20.0)
    b.camera(20.0, 26.0, -96.0, 20.0, 14.0, -200.0)
    b.camera(26.0, -12.6, -30.0, -6.0, -8.0, 10.0)
    b.camera(150.0, 60.0, 70.0, 60.0, 0.0, -60.0)


# ================================================================ the lake
def _plates(area: Rect, rng: random.Random, big: float = 78.0) -> Tuple[List[Rect], List[Rect]]:
    """The lake as the cold left it: an irregular patchwork of floes, and the
    seams between them."""
    out: List[Rect] = []
    seams: List[Rect] = []

    def cut(r: Rect) -> None:
        w, d = r[1] - r[0], r[3] - r[2]
        if max(w, d) < big or min(w, d) < 26.0:
            out.append(r)
            return
        f = rng.uniform(0.34, 0.66)
        if w >= d:
            m = round(r[0] + w * f)
            seams.append((m - 0.25, m + 0.25, r[2], r[3]))
            cut((r[0], m, r[2], r[3]))
            cut((m, r[1], r[2], r[3]))
        else:
            m = round(r[2] + d * f)
            seams.append((r[0], r[1], m - 0.25, m + 0.25))
            cut((r[0], r[1], r[2], m))
            cut((r[0], r[1], m, r[3]))
    cut(area)
    return out, seams


def _clear_panes() -> List[Rect]:
    """Where the ice is swept and clear as a window: centre ice over the
    Rotunda, the walks over the galleries."""
    out = [r for r in _disc(AX, AZ, 13.6)]
    z = 48.0
    while z < 84.0 - 1e-6:
        out.append(rect(AX - 7.0, AX + 7.0, z, min(84.0, z + 9.0)))
        z += 9.0
    z = -132.0
    while z < -66.0 - 1e-6:
        out.append(rect(AX - 7.0, AX + 7.0, z, z + 11.0))
        z += 11.0
    out.append(rect(-62.0, -52.0, AZ - 6.0, AZ + 6.0))
    out.append(rect(-52.0, -42.0, AZ - 6.0, AZ + 6.0))
    return out


def _disc(cx: float, cz: float, radius: float, q: float = 4.0) -> List[Rect]:
    """A disc on a grid of ``q``: one rectangle a row, symmetrical about its
    middle row."""
    rows = []
    n = int(radius // q) + 1
    for j in range(-n, n + 1):
        half = 0
        for i in range(0, n + 1):
            if math.hypot(i * q, j * q) <= radius - q * 0.36:
                half = i
            else:
                break
        if math.hypot(0.0, j * q) <= radius - q * 0.36:
            w = half * q + q / 2.0
            rows.append((cx - w, cx + w, cz + j * q - q / 2.0, cz + j * q + q / 2.0))
    return rows


def _hole_rects(size: float = 4.0) -> List[Rect]:
    return [rect(x - size / 2.0, x + size / 2.0, z - size / 2.0, z + size / 2.0) for x, z in HOLES]


# what is dug through the ground outside the open water: the galleries' ends
CELLAR = rect(-80.0, -65.0, -19.0, 1.0)           # the west landing under Perch Avenue
WSTAIR = rect(-77.0, -65.0, 1.0, 28.0)
NSHAFT = rect(13.0, 27.0, 84.0, 109.0)
SSHAFT = rect(13.0, 27.0, -177.0, -132.0)


def _lake(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The ice: floes of four blues with white seams, solid ground under most
    of it, and over the open water a sheet three thick, lit green from
    below, with the clear panes let into it."""
    h = b.half + b.margin
    whole = rect(-h, h, -h, h)
    holes = _hole_rects()
    dug = [NOPEN, WOPEN, SOPEN, CHANNEL]
    panes = _clear_panes()
    floes, seams = _plates(rect(-h, h, -h, 112.0), rng)
    for k, floe in enumerate(floes):
        for piece in carve(floe, holes + dug + [HOLLOW]):
            slab(b, piece, 0.0, 0.6, ICE_C[(k * 7 + int(floe[0])) % 4], studs=True)
        over = rect(max(floe[0], HOLLOW[0]), min(floe[1], HOLLOW[1]),
                    max(floe[2], HOLLOW[2]), min(floe[3], HOLLOW[3])) \
            if _hits(floe, [HOLLOW]) else None
        if over:
            for piece in carve(over, holes + panes):
                slab(b, piece, 0.0, 2.4, ICE_C[(k * 7 + int(floe[0])) % 4], studs=True)
    slab(b, rect(-h, h, 112.0, h), 0.0, 0.6, SNOW_LO)
    # what is under the ice where there is no open water: it shows in the holes
    plate(b, carve(whole, [_grow(HOLLOW, 1.0), CELLAR, WSTAIR, NSHAFT, SSHAFT, CHANNEL]), -0.6, 5.4,
          WATER_DARK)
    # the seams, white
    off = holes + dug + panes
    for seam in seams:
        for piece in carve(seam, off):
            if (piece[1] - piece[0]) * (piece[3] - piece[2]) > 0.6:
                slab(b, piece, 0.05, 0.05, "#c8ecf8", collide=False)
    # the clear panes
    for k, pane in enumerate(panes):
        slab(b, pane, 0.0, 1.2, ICE_CLEAR if k % 2 else "#98e4f0", material="glass", alpha=0.26)
    # the holes: corners cut off so they read round, the water lit from below
    for x, z in HOLES:
        inside = _hits(rect(x - 1, x + 1, z - 1, z + 1), [HOLLOW])
        if inside:
            slab(b, rect(x - 2.0, x + 2.0, z - 2.0, z + 2.0), -0.6, 1.0, WATER_DARK)
        for sx in (-1.0, 1.0):
            for sz in (-1.0, 1.0):
                b.box([x + sx * 1.6, -0.3, z + sz * 1.6], [0.8, 0.6, 0.8], ICE_C[1])
        _neon(b, [x, -0.5, z], [3.2, 0.12, 3.2], WATER_LIT)
        b.box([x, -0.42, z], [2.3, 0.1, 2.3], WATER_DARK, collide=False)
        # the slush scooped out of it, in a ring
        for i in range(7):
            a = i / 7.0 * math.tau + x
            b.box([x + math.cos(a) * 3.3, 0.22, z + math.sin(a) * 3.0],
                  [1.5, 0.44, 1.2], SNOW_HI if i % 2 else SNOW, collide=False)
        s.reserve(rect(x - 4.6, x + 4.6, z - 4.4, z + 4.4))


# =============================================================== the shores
def _shores(b: Area, rng: random.Random) -> None:
    """The far shores, west, south and east: snow in steps up to the foot of
    the crags, pines two and three deep on them; and round everything the
    wall of the world, dressed as cliffs."""
    h = b.half
    m = b.margin
    room_walls(b, rect(-h - m, h + m, -h - m, h + m), m, 0.0, 30.0, "#1b2b4a")
    seg = 34.0
    corner = 24.0            # (the west and east shores run into the corners, the south one between them)
    for side in ("x-", "x+", "z-"):
        along_x = side == "z-"
        lo, hi = (-h + corner, h - corner) if along_x else (-h, 102.0)
        n = int(round((hi - lo) / seg))
        w = (hi - lo) / n
        for i in range(n):
            a, c = lo + i * w, lo + (i + 1) * w
            reach = corner if i == 0 and not along_x else rng.choice((14.0, 17.0, 20.0, 23.0))
            for k, (part, top) in enumerate(((1.0, 2.0), (0.72, 4.0), (0.46, 6.0))):
                d = round(reach * part, 1)
                r = {"x-": (-h, -h + d, a, c), "x+": (h - d, h, a, c), "z-": (a, c, -h, -h + d)}[side]
                slab(b, r, top, 2.0, (SNOW, SNOW_HI, SNOW)[k], studs=True)
            # the crags at the back of it, two to a stretch, snow on their heads
            for j in range(2):
                u = a + (j + 0.5) * w / 2.0
                cw = w / 2.0 + 0.0
                top = rng.uniform(15.0, 34.0)
                deep = rng.uniform(3.0, 5.4)
                r = {"x-": (-h, -h + deep, u - cw / 2.0, u + cw / 2.0),
                     "x+": (h - deep, h, u - cw / 2.0, u + cw / 2.0),
                     "z-": (u - cw / 2.0, u + cw / 2.0, -h, -h + deep)}[side]
                slab(b, r, top, top - 6.0, ROCK if (i + j) % 2 else ROCK_DARK)
                slab(b, r, top + 1.0, 1.0, SNOW)
            # the pines on the steps
            for j in range(1 + (i + int(along_x)) % 2):
                u = a + (j + rng.uniform(0.3, 0.7)) * w / (1 + (i + int(along_x)) % 2)
                d = reach * rng.uniform(0.3, 0.42)
                x, z = {"x-": (-h + d + 3.0, u), "x+": (h - d - 3.0, u), "z-": (u, -h + d + 3.0)}[side]
                _pine(b, round(x, 1), round(z, 1), 4.0 if d + 3.0 < reach * 0.72 else 2.0,
                      rng.uniform(1.15, 1.6), i + j)


def _bank(b: Area, rng: random.Random) -> None:
    """The north shore: a lip of snow, Shore Road four up, the lodge's bench
    ten up on a wall of rock, and the woods in steps behind it."""
    stair_low = rect(-60.0, -36.0, 104.0, 114.0)
    # the lip, its edge wandering
    x = -280.0
    i = 0
    while x < 280.0:
        w = 20.0
        out = rng.choice((0.0, 2.0, 4.0, 6.0))
        for piece in carve(rect(x, x + w, 108.0 - out, 114.0), [COVE, RAMP, stair_low]):
            slab(b, piece, LIP, LIP, SNOW if i % 2 else SNOW_HI, studs=True)
        x += w
        i += 1
    # Shore Road's terrace
    keep = [COVE, RAMP]
    plate(b, carve(rect(-280.0, 280.0, 114.0, 280.0), keep), SHORE - 0.8, SHORE - 0.8, ROCK)
    plate(b, carve(rect(-280.0, 280.0, 114.0, 280.0), keep), SHORE, 0.8, SNOW, studs=True)
    flight(b, "z", RAMP[2], RAMP[3], RAMP[0], RAMP[1], 0.0, SHORE, PACKED, fill=0.0, rise=0.8, studs=True)
    flight(b, "z", stair_low[2], stair_low[3], stair_low[0], stair_low[1], 0.0, SHORE, "#8894ac",
           fill=0.0, rise=1.4)
    # the cove's back stair, up from the boathouse's yard to the road
    flight(b, "z", 138.0, 144.0, 36.0, 48.0, 0.0, SHORE, "#8894ac", fill=0.0, rise=1.4)
    # the lodge's bench on its wall of rock, and the ways up on to it
    ups = [rect(-60.0, -36.0, 158.0, 170.0), rect(-252.0, -212.0, 158.0, 170.0),
           rect(-132.0, -100.0, 158.0, 170.0), rect(20.0, 40.0, 158.0, 170.0)]
    bench = [rect(-280.0, BENCH_X, BENCH_Z, 280.0), rect(BENCH_X, HILL_X, BENCH_Z2, 280.0)]
    for r in bench:
        slab(b, r, BENCH - 1.0, BENCH - 1.0 - SHORE, ROCK_DARK)
        slab(b, r, BENCH, 1.0, SNOW, studs=True)
    flight(b, "z", 158.0, 170.0, -60.0, -36.0, SHORE, BENCH, "#8894ac", fill=SHORE, rise=1.2)
    for x0, x1 in ((-252.0, -212.0), (-132.0, -100.0)):
        flight(b, "z", 158.0, 170.0, x0, x1, SHORE, BENCH, SNOW_HI, fill=SHORE, rise=2.0, studs=True)
    flight(b, "z", 158.0, 170.0, 20.0, 40.0, SHORE, BENCH, PACKED, fill=SHORE, rise=0.86, studs=True)
    # the face of the bench: courses of rough stone, proud and flush by turns
    for r, zz in ((bench[0], BENCH_Z), (bench[1], BENCH_Z2)):
        x = r[0]
        k = 0
        while x < r[1] - 1.0:
            w = min(rng.choice((6.0, 8.0, 10.0)), r[1] - x)
            if not any(u[0] - 0.5 < x + w and u[1] + 0.5 > x for u in ups if zz == BENCH_Z):
                for row in range(2):
                    if (k + row) % 2 == 0:
                        b.box([x + w / 2.0, SHORE + 1.4 + row * 2.5, zz - 0.25], [w - 0.3, 2.3, 0.5],
                              ROCK if (k // 2) % 2 else "#66738e")
            x += w
            k += 1
    # the woods behind: three steps to sixteen, three more to twenty-two
    n = 14
    w = 560.0 / n
    for step, (zf, top) in enumerate(((242.0, 12.0), (246.0, 14.0), (250.0, 16.0),
                                      (264.0, 18.0), (268.0, 20.0), (272.0, 22.0))):
        for i in range(n):
            x0 = -280.0 + i * w
            jig = ((i * 5) % 4) * 1.0 if step < 3 else 0.0
            x1 = min(x0 + w, HILL_X)
            if x1 - x0 < 1.0:
                continue
            slab(b, (x0, x1, zf - jig, 280.0), top, 2.0, SNOW if (i + step) % 2 else SNOW_HI, studs=True)


def _hill(b: Area, rng: random.Random) -> None:
    """The toboggan hill: twelve terraces of snow, two up at a time, so you
    can climb it anywhere."""
    cx, cz = HILL_C
    tiers = []
    n = 12
    for k in range(n):
        f = 1.0 - 0.74 * k / (n - 1)
        tiers.append([(max(r[0], HILL_X), min(r[1], 280.0), max(r[2], 118.0), min(r[3], 280.0))
                      for r in ellipse_rects(cx, cz, 78.0 * f, 84.0 * f, 12.0, 2.0)])
    tier_stack(b, tiers, SHORE, [2.0], [SNOW, SNOW_HI] * 6)


def _backdrop(b: Area, rng: random.Random) -> None:
    """Beyond the wall: pines on its crest, and the mountains round the lake
    in great steps with snow on every one."""
    h = b.half
    m = b.margin
    k = 0
    for side in (-1, 1):
        for axis in ("x", "z"):
            count = 17
            for i in range(count):
                u = -h - 8.0 + (i + 0.5) * (2 * h + 16.0) / count + rng.uniform(-6.0, 6.0)
                at = side * (h + m * rng.uniform(0.3, 0.7))
                s = rng.uniform(1.9, 2.9)
                x, z = (u, at) if axis == "x" else (at, u)
                c = ("#163c3c", "#1a4644", "#123434")[k % 3]
                top = 29.9 - (k % 11) * 0.07
                for (w, hh) in ((8.6, 4.8), (5.2, 5.4)):
                    b.box([x, top + hh * s / 2.0, z], [w * s, hh * s, w * s], c, collide=False)
                    top += hh * s
                    b.box([x, top + 0.25 * s, z], [(w - 1.2) * s, 0.5 * s, (w - 1.2) * s], "#a8c0e0", collide=False)
                    top += 0.2 * s
                k += 1
    # the range: two ranks of peaks, each a stack of steps, rock below and
    # snow above, no step quite over the last
    for side in (-1, 1):
        for axis in ("x", "z"):
            for rank, (dist, count, low, high) in enumerate(((372.0, 6, 62.0, 100.0), (450.0, 5, 110.0, 176.0))):
                for i in range(count):
                    u = -(dist + 20.0) + (i + 0.5) * 2.0 * (dist + 20.0) / count + rng.uniform(-22.0, 22.0)
                    at = side * (dist + rng.uniform(-10.0, 16.0))
                    tall = rng.uniform(low, high)
                    wide = tall * rng.uniform(1.5, 1.9)
                    y = 14.0 - (k % 9) * 0.17
                    steps = max(4, int(tall // 13))
                    rise = (tall - 14.0) / steps
                    du = dv = 0.0
                    for j in range(steps):
                        f = 1.0 - (j + 0.4) / (steps + 0.4)
                        w = max(8.0, wide * f ** 1.1)
                        dep = max(8.0, wide * 0.62 * f ** 1.1)
                        du += rng.uniform(-1.0, 1.0) * wide * 0.024
                        dv += rng.uniform(-1.0, 1.0) * wide * 0.016
                        c = (("#1c2f5e", "#21376a"), ("#2a4380", "#304b8c"))[rank][j % 2]
                        if f < 0.66:
                            c = ("#7f9cd0", "#8fabdc")[j % 2]
                        if f < 0.42:
                            c = ("#b8cff4", "#cadcfa")[j % 2]
                        x, z = (u + du, at + dv) if axis == "x" else (at + dv, u + du)
                        base = y if j else -6.0 - (k % 9) * 0.17
                        b.box([x, (base + y + rise + 0.2) / 2.0, z],
                              [w, y + rise + 0.2 - base, dep] if axis == "x" else [dep, y + rise + 0.2 - base, w], c,
                              collide=False)
                        y += rise
                    k += 1


# ============================================================ the Aquascope
def _ring(b: Area, rows: Sequence[Rect], y0: float, y1: float, t: float, colour: str,
          gaps: Optional[Dict[str, Tuple[float, float, float]]] = None, **kw) -> None:
    """The wall round a stepped disc (:func:`_disc`), standing just outside
    it.  ``gaps`` opens a doorway in the flat it has on a side:
    ``{"z+": (from, to, head)}``."""
    gaps = gaps or {}
    merged: List[List[float]] = []
    for r in rows:
        if merged and abs(merged[-1][0] - r[0]) < 1e-6 and abs(merged[-1][1] - r[1]) < 1e-6:
            merged[-1][3] = r[3]
        else:
            merged.append(list(r))
    widest = max(merged, key=lambda r: r[1] - r[0])
    for k, (x0, x1, z0, z1) in enumerate(merged):
        for side, at in (("x-", x0 - t / 2.0), ("x+", x1 + t / 2.0)):
            hole = [gaps[side]] if side in gaps and merged[k] is widest else []
            wall(b, "z", at, t, z0, z1, y0, y1, colour, gaps=hole, **kw)
        if k + 1 < len(merged):
            n0, n1 = merged[k + 1][0], merged[k + 1][1]
            if n1 < x1:
                wall(b, "x", z1 + t / 2.0, t, n1 + t, x1 + t, y0, y1, colour, **kw)
                wall(b, "x", z1 + t / 2.0, t, x0 - t, n0 - t, y0, y1, colour, **kw)
            else:
                wall(b, "x", z1 - t / 2.0, t, x1 + t, n1 + t, y0, y1, colour, **kw)
                wall(b, "x", z1 - t / 2.0, t, n0 - t, x0 - t, y0, y1, colour, **kw)
    lo, hi = merged[0], merged[-1]
    wall(b, "x", lo[2] - t / 2.0, t, lo[0] - t, lo[1] + t, y0, y1, colour,
         gaps=[gaps["z-"]] if "z-" in gaps else [], **kw)
    wall(b, "x", hi[3] + t / 2.0, t, hi[0] - t, hi[1] + t, y0, y1, colour,
         gaps=[gaps["z+"]] if "z+" in gaps else [], **kw)


LAMPS: List[Tuple[float, float, float]] = []       # the gas globes down below
WEEDS: List[List[float]] = []                      # where the weed grows


def _vault(b: Area, axis: str, m: float, a: float, c: float, rib: float = 10.0,
           lamps: bool = True) -> None:
    """A length of the gallery, running along ``axis`` from ``a`` to ``c``
    about its centre line ``m``: encaustic tiles underfoot, an iron plinth,
    a stepped vault of glass, twelve wide and eleven and a half high, the
    ribs outside it."""
    def bx(u0, u1, y0, y1, v0, v1, colour, **kw):
        p = [m + (u0 + u1) / 2.0, (y0 + y1) / 2.0, (v0 + v1) / 2.0]
        q = [u1 - u0, y1 - y0, v1 - v0]
        if axis == "x":
            p, q = [p[2], p[1], p[0]], [q[2], q[1], q[0]]
        return b.box(p, q, colour, **kw)
    n = max(1, int(round((c - a) / 12.0)))
    for i in range(n):
        v0, v1 = a + (c - a) * i / n, a + (c - a) * (i + 1) / n
        _wrap(bx(-6.8, 6.8, GAL - 1.0, GAL, v0, v1, "#d8efe4", decal="icederby_tiles"))
    for sg in (-1.0, 1.0):
        lo, hi = sorted((sg * 6.0, sg * 6.8))
        bx(lo, hi, GAL, GAL + 2.0, a, c, IRON_HI)
        lo, hi = sorted((sg * 5.9, sg * 6.9))
        bx(lo, hi, GAL + 2.0, GAL + 2.3, a, c, BRASS, material="metal")
        lo, hi = sorted((sg * 6.2, sg * 6.6))
        bx(lo, hi, GAL + 2.3, -10.0, a, c, "#b8ffec", material="glass", alpha=0.13)
        lo, hi = sorted((sg * 6.0, sg * 6.8))
        bx(lo, hi, -10.0, -9.5, a, c, IRON)
        lo, hi = sorted((sg * 4.4, sg * 6.4))
        bx(lo, hi, -9.5, -9.2, a, c, "#b8ffec", material="glass", alpha=0.13)
        lo, hi = sorted((sg * 4.2, sg * 4.5))
        bx(lo, hi, -9.2, -7.0, a, c, "#b8ffec", material="glass", alpha=0.13)
        lo, hi = sorted((sg * 3.9, sg * 4.7))
        bx(lo, hi, -7.0, -6.6, a, c, IRON)
    bx(-3.9, 3.9, -6.85, -6.55, a, c, "#b8ffec", material="glass", alpha=0.13)
    k = max(1, int(round((c - a) / rib)))
    for i in range(k + 1):
        v = a + (c - a) * i / k
        v0, v1 = max(a, v - 0.5), min(c, v + 0.5)
        for sg in (-1.0, 1.0):
            lo, hi = sorted((sg * 6.8, sg * 7.5))
            bx(lo, hi, GAL - 1.0, -9.15, v0, v1, IRON)
            lo, hi = sorted((sg * 4.7, sg * 7.5))
            bx(lo, hi, -9.15, -8.6, v0, v1, IRON)
            lo, hi = sorted((sg * 4.7, sg * 5.3))
            bx(lo, hi, -8.6, -6.55, v0, v1, IRON)
        bx(-5.3, 5.3, -6.55, -6.0, v0, v1, IRON)
        if i % 2 == 0 and 0 < i < k or k == 1:
            for sg in (-1.0, 1.0):
                lo, hi = sorted((sg * 4.4, sg * 5.4))
                bx(lo, hi, BED, GAL - 1.0, v - 0.5, v + 0.5, IRON)
        if lamps and i % 2 == 1:
            for sg in (-1.0, 1.0):
                lo, hi = sorted((sg * 5.4, sg * 6.0))
                bx(lo, hi, -10.4, -10.0, v - 0.2, v + 0.2, BRASS, collide=False, material="metal")
                p = [m + sg * 5.35, -10.9, v]
                if axis == "x":
                    p = [p[2], p[1], p[0]]
                b.sphere(p, [1.15, 1.25, 1.15], "#ffe6a8", material="neon", collide=False)
                LAMPS.append((p[0], p[1], p[2]))
                if axis == "z":
                    _glow(b, m + sg * 3.4, GAL, v, 7.0, 9.0, "warm")
                else:
                    _glow(b, v, GAL, m + sg * 3.4, 9.0, 7.0, "warm")


def _aquascope(b: Area, rng: random.Random) -> None:
    """The Aquascope: the open water, everything lying on the bottom of it,
    the three galleries, the Rotunda under centre ice and the stairs."""
    x0, x1, z0, z1 = HOLLOW
    panes = _clear_panes()
    # the underside of the ice: a glowing pavement of floes
    tints = ("#7fe6da", "#93efe2", "#6cdccf", "#a6f5e8")
    k = 0
    xs = [x0 + (x1 - x0) * i / 6.0 for i in range(7)]
    zs = [z0 + (z1 - z0) * j / 8.0 for j in range(9)]
    for i in range(6):
        for j in range(8):
            for piece in carve((xs[i], xs[i + 1], zs[j], zs[j + 1]), panes):
                slab(b, piece, -2.4, 0.6, tints[(i * 5 + j * 3 + (i * j) % 3) % 4], material="neon")
            k += 1
    # the sides of the lake, three bands of green going down into the dark,
    # with the galleries' ends let through
    bands = ((UNDER, -10.0, "#35c4ae"), (-10.0, -18.0, "#1b9690"), (-18.0, BED, "#0f6e74"))
    ports = {"z+": [(AX - 7.5, AX + 7.5)], "z-": [(AX - 7.5, AX + 7.5)], "x-": [(AZ - 7.5, AZ + 7.5)], "x+": []}
    for top, low, colour in bands:
        for side in ("x-", "x+", "z-", "z+"):
            along_x = side[0] == "z"
            lo, hi = (x0 - 1.0, x1 + 1.0) if along_x else (z0, z1)
            at = {"x-": x0 - 0.5, "x+": x1 + 0.5, "z-": z0 - 0.5, "z+": z1 + 0.5}[side]
            holes = [(p[0], p[1], GAL - 1.0, -6.0) for p in ports[side]]
            for u0, u1, y0, y1 in carve((lo, hi, low, top), holes):
                if along_x:
                    b.box([(u0 + u1) / 2.0, (y0 + y1) / 2.0, at], [u1 - u0, y1 - y0, 1.0], colour, material="neon")
                else:
                    b.box([at, (y0 + y1) / 2.0, (u0 + u1) / 2.0], [1.0, y1 - y0, u1 - u0], colour, material="neon")
    # the bottom: silt in tiles of three greens, and shoals of it heaped up
    for i in range(6):
        for j in range(8):
            r = (x0 + (x1 - x0) * i / 6.0, x0 + (x1 - x0) * (i + 1) / 6.0,
                 z0 + (z1 - z0) * j / 8.0, z0 + (z1 - z0) * (j + 1) / 8.0)
            slab(b, r, BED, 2.0, ("#2c9c86", "#339f7e", "#268c80")[(i * 2 + j) % 3], studs=True, material="neon")
    walls = [rect(AX - 9.0, AX + 9.0, z0, z1), rect(x0, AX, AZ - 9.0, AZ + 9.0),
             rect(AX - 26.0, AX + 26.0, AZ - 26.0, AZ + 26.0), rect(3.0, 37.0, -99.0, -69.0)]
    placed = 0
    tries = 0
    while placed < 11 and tries < 300:
        tries += 1
        cx, cz = rng.uniform(x0 + 12, x1 - 12), rng.uniform(z0 + 12, z1 - 12)
        rx, rz = rng.uniform(7.0, 15.0), rng.uniform(7.0, 12.0)
        r = rect(cx - rx, cx + rx, cz - rz, cz + rz)
        if _hits(r, walls):
            continue
        walls.append(r)
        tiers = [t for t in (ellipse_rects(cx, cz, rx * f, rz * f, 4.0) for f in (1.0, 0.7, 0.42)) if t]
        tier_stack(b, tiers, BED, [1.1], ["#3aa98a", "#46b592", "#54c29a"], material="neon")
        placed += 1
    # the murk: sheets of green water between the glass and the far side
    for u in (AX - 34.0, AX + 34.0, AX + 58.0, AX - 58.0):
        b.box([u, (BED + UNDER) / 2.0, (z0 + z1) / 2.0], [0.2, UNDER - BED - 0.2, z1 - z0 - 0.4], "#2ec9b2",
              collide=False, alpha=0.16)
    _wrecks(b, rng)

    # the galleries
    rows = _disc(AX, AZ, 24.0)
    north, south, west = AZ + 22.0, AZ - 22.0, AX - 22.0
    _vault(b, "z", AX, north + 0.6, 80.0)
    _vault(b, "z", AX, -71.2, south - 0.6)
    _vault(b, "z", AX, -132.0, -96.8)
    _vault(b, "x", AZ, -64.0, west - 0.6)
    _weed_garden(b)
    _rotunda(b, rows)
    _stairs_down(b)


def _wrecks(b: Area, rng: random.Random) -> None:
    """What a hundred and thirty winters have dropped through the ice: a
    rowing boat, a pick-up, an anchor, a piano -- and last year's shanty, its
    light still on (somebody is in it: a rig)."""
    # the rowing boat, on her side against a shoal
    x, z = -34.0, 34.0
    b.box([x, BED + 1.0, z], [15.0, 2.0, 5.0], "#8a5a3a")
    b.box([x, BED + 2.3, z - 2.28], [15.2, 0.8, 0.6], "#c8583a")
    b.box([x, BED + 2.3, z + 2.28], [15.2, 0.8, 0.6], "#c8583a")
    b.box([x + 8.2, BED + 1.4, z], [1.6, 2.8, 3.0], "#8a5a3a")
    # the pick-up that did not read the sign
    x, z = 74.0, -78.0
    b.box([x, BED + 2.4, z], [18.0, 3.0, 7.0], RED)
    b.box([x - 3.0, BED + 5.6, z], [6.0, 3.6, 6.4], RED)
    b.box([x - 3.0, BED + 5.8, z], [6.2, 2.0, 5.4], "#1c2c3c")
    for sx in (-6.0, 6.0):
        for sz in (-3.6, 3.6):
            b.cyl([x + sx, BED + 1.6, z + sz], [3.2, 1.0, 3.2], BLACK, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    for sz in (-2.2, 2.2):
        _neon(b, [x - 9.05, BED + 2.6, z + sz], [0.12, 1.0, 1.4], "#fff2b8")
    # the anchor, the size of a man
    x, z = 62.0, 44.0
    b.box([x, BED + 6.0, z], [1.2, 11.0, 1.2], "#4a5a62")
    b.box([x, BED + 9.6, z], [6.0, 1.0, 1.0], "#4a5a62")
    b.box([x, BED + 1.0, z], [9.0, 1.4, 1.4], "#4a5a62")
    for sx in (-4.2, 4.2):
        b.box([x + sx, BED + 2.6, z], [1.2, 3.0, 1.2], "#4a5a62")
    # an upright piano
    x, z = 58.0, 18.0
    b.box([x, BED + 3.6, z], [9.0, 7.2, 3.4], "#4a2a1e")
    b.box([x, BED + 3.4, z - 2.6], [8.6, 0.8, 2.0], "#4a2a1e")
    b.box([x, BED + 3.9, z - 2.8], [8.0, 0.3, 1.5], WHITE)
    for k in range(5):
        b.box([x - 3.2 + k * 1.6, BED + 4.1, z - 2.5], [0.6, 0.3, 0.9], BLACK)
    # last year's shanty: it went through on the ninth of March
    x, z = -36.0, -62.0
    b.box([x, BED + 0.6, z], [16.0, 1.2, 14.0], WOOD_DARK)
    for sz in (-6.6, 6.6):
        b.box([x, BED + 6.2, z + sz], [16.0, 10.0, 0.8], "#e8a03a")
    b.box([x - 7.6, BED + 6.2, z], [0.8, 10.0, 12.4], "#e8a03a")
    b.box([x + 7.6, BED + 9.7, z], [0.8, 3.0, 12.4], "#e8a03a")
    for sz in (-5.2, 5.2):
        b.box([x + 7.6, BED + 4.7, z + sz], [0.8, 7.0, 2.0], "#e8a03a")
    for i, inset in enumerate((-1.0, 1.6, 4.2)):
        b.box([x, BED + 11.8 + i * 1.3, z], [17.6, 1.3, 14.0 - inset * 2.0], "#7a3a2a")
    _neon(b, [x, BED + 10.9, z], [2.2, 0.6, 2.2], "#ffd88a")
    b.box([x - 2.0, BED + 2.2, z + 2.6], [2.4, 2.0, 2.4], WOOD)
    wall_sign(b, x + 8.4, BED + 10.0, z, 9.0, 1.8, sign_decal("GONE FISHING", CREAM, "#7a3a2a", 5.0), "x+", CREAM)
    # weed beds' roots, kegs and a chest
    for kx, kz, c in ((-48.0, 6.0, "#a8703a"), (-44.0, 10.0, "#8a5a2e"), (88.0, 60.0, "#a8703a"), (90.0, -20.0, "#8a5a2e")):
        b.cyl([kx, BED + 1.7, kz], [3.0, 3.4, 3.0], c)
    b.box([72.0, BED + 1.4, 66.0], [5.0, 2.8, 3.4], "#7a4a26")
    b.box([72.0, BED + 3.1, 67.4], [5.0, 2.6, 0.9], "#7a4a26")
    _neon(b, [72.0, BED + 2.9, 65.8], [4.2, 0.5, 2.6], "#ffd24a")


def _weed_garden(b: Area) -> None:
    """The bay half way down the south gallery: a square room of glass with
    benches in it, looking into the weed on both sides."""
    rw = random.Random(4)
    for k in range(34):
        sx = -1.0 if k % 2 else 1.0
        WEEDS.append([round(AX + sx * rw.uniform(18.0, 42.0), 1), BED, round(rw.uniform(-112.0, -56.0), 1)])
    r = rect(6.0, 34.0, -96.0, -72.0)
    x0, x1, z0, z1 = r
    for i in range(2):
        for j in range(2):
            _wrap(slab(b, (x0 + 14.0 * i, x0 + 14.0 * (i + 1), z0 + 12.0 * j, z0 + 12.0 * (j + 1)), GAL, 1.0,
                       "#d8efe4", decal="icederby_tiles"))
    outer = _grow(r, 0.8)
    doors = {"z-": [(AX - 6.0, AX + 6.0, -9.5)], "z+": [(AX - 6.0, AX + 6.0, -9.5)]}
    room_walls(b, outer, 0.8, GAL - 1.0, GAL + 2.0, IRON_HI, doors={k: [(a, c, 0.0) for a, c, _h in v] for k, v in doors.items()})
    room_walls(b, _grow(r, 0.9), 1.0, GAL + 2.0, GAL + 2.3, BRASS, doors={k: [(a, c, 0.0) for a, c, _h in v] for k, v in doors.items()},
               material="metal")
    room_walls(b, _grow(r, 0.6), 0.4, GAL + 2.3, -7.4, "#b8ffec", doors=doors, material="glass", alpha=0.13)
    room_walls(b, outer, 0.8, -7.4, -6.8, IRON)
    for piece in carve(rect(x0, x1, z0, z1), []):
        slab(b, piece, -6.8, 0.3, "#b8ffec", material="glass", alpha=0.13)
    for x in (x0 + 7.0, x0 + 14.0, x0 + 21.0):
        b.box([x, -6.5, (z0 + z1) / 2.0], [0.6, 0.6, z1 - z0 + 1.6], IRON)
    for px in (x0 - 0.4, x1 + 0.4):
        for pz in (z0 + 0.4, (z0 + z1) / 2.0, z1 - 0.4):
            b.box([px + (0.7 if px > AX else -0.7), (GAL - 1.0 - 6.8) / 2.0, pz], [0.6, -6.8 - GAL + 1.0, 0.8], IRON)
    for px in (x0 + 2.0, x1 - 2.0):
        for pz in (z0 + 2.0, z1 - 2.0):
            b.box([px, (BED + GAL - 1.0) / 2.0, pz], [1.2, GAL - 1.0 - BED, 1.2], IRON)
    for sx in (x0 + 3.0, x1 - 3.0):
        b.box([sx, GAL + 1.5, -84.0], [3.0, 0.8, 12.0], "#9a2f3a")
        for dz in (-5.0, 0.0, 5.0):
            b.box([sx, GAL + 0.55, -84.0 + dz], [2.4, 1.1, 0.8], BRASS, material="metal")
    # the potted palms every such place had to have
    for px, pz in ((x0 + 2.4, z0 + 2.4), (x1 - 2.4, z1 - 2.4), (x1 - 2.4, z0 + 2.4), (x0 + 2.4, z1 - 2.4)):
        _palm(b, px, GAL, pz, 0.8)
    for lx in (x0 + 7.0, x1 - 7.0):
        b.box([lx, -7.4, -84.0], [0.3, 1.2, 0.3], BRASS, material="metal", collide=False)
        b.sphere([lx, -8.6, -84.0], [1.6, 1.6, 1.6], "#ffe6a8", material="neon", collide=False)
        _glow(b, lx, GAL, -84.0, 13.0, 13.0, "warm")


def _palm(b: Area, x: float, y: float, z: float, s: float = 1.0) -> None:
    """A palm in a brass tub: a stepped trunk and fronds of flat blocks."""
    b.box([x, y + 1.0 * s, z], [2.6 * s, 2.0 * s, 2.6 * s], BRASS, material="metal")
    b.box([x, y + 2.05 * s, z], [2.2 * s, 0.2 * s, 2.2 * s], "#4a3222")
    top = y + 2.1 * s
    for k in range(4):
        b.box([x, top + 0.7 * s, z], [(0.9 - k * 0.1) * s, 1.4 * s, (0.9 - k * 0.1) * s], "#8a6a3a" if k % 2 else "#7a5a30")
        top += 1.4 * s
    for k in range(6):
        a = k / 6.0 * math.tau
        b.box([x + math.cos(a) * 1.9 * s, top - 0.1 * s, z + math.sin(a) * 1.9 * s], [4.0 * s, 0.24 * s, 1.1 * s],
              "#2fae5a" if k % 2 else "#3cc46a", r=[0.0, -a, -0.35], collide=False)


def _rotunda(b: Area, rows: Sequence[Rect]) -> None:
    """The Rotunda under centre ice: a drum of glass forty-four across, a
    second drum over its middle, and over that the ice of the rink, swept
    clear -- with whoever is on it."""
    for k, r in enumerate(rows):
        n = max(1, int(round((r[1] - r[0]) / 4.0)))
        for i in range(n):
            q = (r[0] + (r[1] - r[0]) * i / n, r[0] + (r[1] - r[0]) * (i + 1) / n, r[2], r[3])
            mid = math.hypot((q[0] + q[1]) / 2.0 - AX, (q[2] + q[3]) / 2.0 - AZ)
            c = ("#f0ead2", "#1f6f6a")[(i + k) % 2] if mid > 13.0 else ("#e2a83a" if 9.0 < mid <= 13.0 else
                                                                        ("#f6f2e2", "#a8323a")[(i + k) % 2])
            slab(b, q, GAL, 1.0, c)
    a6 = (AX - 6.0, AX + 6.0)
    z6 = (AZ - 6.0, AZ + 6.0)
    full = {"z+": a6 + (99.0,), "z-": a6 + (99.0,), "x-": z6 + (99.0,)}
    door = {"z+": a6 + (-9.5,), "z-": a6 + (-9.5,), "x-": z6 + (-9.5,)}
    _ring(b, rows, GAL - 1.0, GAL + 2.0, 0.6, IRON_HI, gaps=full)
    _ring(b, rows, GAL + 2.0, GAL + 2.3, 0.7, BRASS, gaps=full, material="metal")
    _ring(b, rows, GAL + 2.3, -9.2, 0.4, "#b8ffec", gaps=door, material="glass", alpha=0.13)
    _ring(b, rows, -9.2, -8.4, 0.6, IRON)
    inner = _disc(AX, AZ, 16.0)
    for r in rows:
        for piece in carve(r, inner):
            slab(b, piece, -8.4, 0.3, "#b8ffec", material="glass", alpha=0.13)
    _ring(b, inner, -8.4, -8.0, 0.6, BRASS, material="metal")
    _ring(b, inner, -8.0, -5.6, 0.4, "#b8ffec", material="glass", alpha=0.13)
    _ring(b, inner, -5.6, -5.2, 0.6, IRON)
    for r in inner:
        slab(b, r, -5.3, 0.3, "#b8ffec", material="glass", alpha=0.10)
    # the ribs: a post at every corner of the drum, outside the glass
    for r in rows:
        for x in (r[0] - 0.9, r[1] + 0.9):
            if abs((r[2] + r[3]) / 2.0 - AZ) > 8.0 or abs(r[2] - AZ) < 3.0:
                b.box([x, (GAL - 1.0 - 8.4) / 2.0, (r[2] + r[3]) / 2.0], [0.6, -8.4 - GAL + 1.0, 0.8], IRON)
    for sx in (-12.0, 12.0):
        for sz in (-12.0, 12.0):
            b.box([AX + sx, (BED + GAL - 1.0) / 2.0, AZ + sz], [2.0, GAL - 1.0 - BED, 2.0], IRON)
    # the lunettes over the three doors
    for text, x, z, side in (("NORTH GALLERY", AX, rows[-1][3] - 0.08, "z-"), ("SOUTH GALLERY", AX, rows[0][2] + 0.08, "z+")):
        wall_sign(b, x, -8.4 - 0.4 - 0.0, z + (0.0 if side == "z-" else 0.0), 9.0, 1.0,
                  sign_decal(text, IRON, BRASS, 9.0), side, IRON)
    wall_sign(b, rows[5][0] + 0.08, -8.8, AZ, 9.0, 1.0, sign_decal("TO THE TOWN", IRON, BRASS, 9.0), "x+", IRON)
    # the round settee in the middle, the palm in the middle of that
    for k in range(8):
        a = k / 8.0 * math.tau
        b.box([AX + math.cos(a) * 5.2, GAL + 0.8, AZ + math.sin(a) * 5.2], [3.4, 1.6, 3.4], "#9a2f3a", studs=True)
    b.box([AX, GAL + 1.6, AZ], [6.4, 3.2, 6.4], "#7a2430")
    b.box([AX, GAL + 3.4, AZ], [6.8, 0.4, 6.8], BRASS, material="metal")
    _palm(b, AX, GAL + 3.6, AZ, 0.95)
    # brass telescopes at the windows (you can hardly miss with one)
    for x, z in ((AX + 15.0, AZ + 12.0), (AX + 15.0, AZ - 12.0), (AX - 15.0, AZ + 12.0), (AX - 15.0, AZ - 12.0)):
        b.box([x, GAL + 1.9, z], [1.0, 3.8, 1.0], IRON)
        sx = 1.0 if x > AX else -1.0
        b.box([x + sx * 0.9, GAL + 4.3, z], [4.0, 1.0, 1.0], BRASS, material="metal")
        b.box([x - sx * 1.5, GAL + 4.3, z], [0.8, 0.7, 0.7], BLACK)
    # the Great Window on the east side: a brass frame round one big pane
    gx = rows[5][1] - 0.15
    for sz in (-9.0, 9.0):
        b.box([gx, GAL + 5.4, AZ + sz], [0.5, 6.4, 0.7], BRASS, material="metal")
    b.box([gx, GAL + 8.4, AZ], [0.5, 0.7, 17.3], BRASS, material="metal")
    wall_sign(b, gx - 0.45, GAL + 1.2, AZ, 12.0, 1.4, sign_decal("DO NOT TAP THE GLASS. SHE TAPS BACK.", BRASS, "#2a1c10", 8.6),
              "x-", BRASS)
    # a lectern with the keeper's log on it
    b.box([AX + 12.0, GAL + 1.7, AZ + 4.0], [1.0, 3.4, 1.0], WOOD_DARK)
    b.box([AX + 12.0, GAL + 3.6, AZ + 4.0], [2.4, 0.4, 2.0], WOOD_DARK)
    b.box([AX + 12.0, GAL + 3.9, AZ + 4.0], [2.0, 0.2, 1.6], CREAM)
    for x, z in ((AX - 10.0, AZ + 10.0), (AX + 10.0, AZ + 10.0), (AX - 10.0, AZ - 10.0), (AX + 10.0, AZ - 10.0)):
        b.box([x, -9.0, z], [0.3, 1.2, 0.3], BRASS, material="metal", collide=False)
        b.sphere([x, -10.2, z], [1.8, 1.8, 1.8], "#ffe6a8", material="neon", collide=False)
        _glow(b, x, GAL, z, 15.0, 15.0, "warm")
        LAMPS.append((x, -10.2, z))
    _glow(b, AX, GAL, AZ, 40.0, 40.0, "cyan")


def _stairs_down(b: Area) -> None:
    """The three ways down: the boathouse stair, the cellar of the Ice Hole
    (by a landing under Perch Avenue) and the Queen's Stair to the palace."""
    tile, ice = "#c8e6dc", "#6cc4e4"
    # --- north: the boathouse
    flight(b, "z", NSTAIR[2], NSTAIR[3], NSTAIR[0], NSTAIR[1], GAL, BOAT_Y, "#5f8f88", fill=GAL - 1.0, rise=1.6,
           lights=NEON_CYAN)
    for x in (13.5, 26.5):
        b.box([x, (GAL - 1.0 - 0.6) / 2.0, 97.0], [1.0, -0.6 - GAL + 1.0, 24.0], tile)
        for z in (88.0, 98.0):
            _neon(b, [x + (0.55 if x < AX else -0.55), -3.6 - (109.0 - z) * 0.1, z], [0.12, 0.8, 5.0], NEON_CYAN)
    slab(b, rect(14.0, 26.0, 85.0, NOPEN[2]), -0.6, 1.0, tile)
    # --- west: the landing under Perch Avenue, and the cellar stair
    cx0, cx1, cz0, cz1 = -79.0, -65.0, -18.0, 0.0
    slab(b, rect(cx0, cx1, cz0, cz1), GAL, 1.0, "#a8c4d8", studs=True)
    slab(b, rect(CELLAR[0], CELLAR[1], CELLAR[2], CELLAR[3]), -0.6, 7.4, ice)
    wall(b, "z", cx0 - 0.5, 1.0, CELLAR[2], CELLAR[3], GAL - 1.0, -8.0, ice)
    wall(b, "x", cz0 - 0.5, 1.0, cx0, cx1, GAL - 1.0, -8.0, ice)
    wall(b, "x", cz1 + 0.5, 1.0, cx0, cx1, GAL - 1.0, -8.0, ice, gaps=[(-76.0, -66.0, -8.0)])
    flight(b, "z", 0.0, 28.0, -76.0, -66.0, GAL, FLOOR, "#7a5a3e", fill=GAL - 1.0, rise=1.6, lights=NEON_AMBER)
    for x in (-76.5, -65.5):
        b.box([x, (GAL - 1.0 - 0.6) / 2.0, 14.5], [1.0, -0.6 - GAL + 1.0, 27.0], "#8a4a34")
    slab(b, rect(-76.0, -66.0, 1.0, WOPEN[2]), -0.6, 1.0, "#6a3828")
    for x in (-75.95, -66.05):
        _neon(b, [x, -7.0, 14.0], [0.12, 0.7, 7.0], NEON_AMBER)
    for zz in (-14.0, -4.0):
        _neon(b, [-72.0, -8.1, zz], [8.0, 0.3, 1.2], "#ffd88a")
    _glow(b, -72.0, GAL, -9.0, 15.0, 17.0, "warm")
    # --- south: cut through the ice under the palace wall
    for x in (13.5, 26.5):
        b.box([x, (GAL - 1.0 - 0.6) / 2.0, -154.5], [1.0, -0.6 - GAL + 1.0, 44.0], ice)
    slab(b, rect(14.0, 26.0, -150.0, -133.0), GAL, 1.0, "#a8dcf0", studs=True)
    slab(b, rect(14.0, 26.0, -150.0, -133.0), -0.6, 7.4, ice)
    slab(b, rect(14.0, 26.0, SOPEN[3], -150.0), -0.6, 1.0, ice)
    b.box([AX, (GAL - 1.0 - 0.6) / 2.0, -177.47], [14.0, -0.6 - GAL + 1.0, 1.06], ice)
    flight(b, "z", -150.0, -177.0, 14.0, 26.0, GAL, PAL_Y, "#8fd2ea", fill=GAL - 1.0, rise=1.6, lights=NEON_CYAN)
    for zz in (-146.0, -137.0):
        for x, sg in ((14.0, 1.0), (26.0, -1.0)):
            _neon(b, [x + sg * 0.06, -13.0, zz], [0.12, 5.0, 1.0], NEON_CYAN if zz < -140 else NEON_PINK)
        _glow(b, AX, GAL, zz, 11.0, 11.0, "cyan" if zz < -140 else "pink")


# =========================================================== the boathouse
def _rail(b: Area, r: Rect, y: float, colour: str = IRON_HI, cap: str = BRASS, h: float = 3.4) -> None:
    """A solid balustrade: a panel with a bright cap on it."""
    b.box([(r[0] + r[1]) / 2.0, y + h / 2.0, (r[2] + r[3]) / 2.0], [r[1] - r[0], h, r[3] - r[2]], colour)
    b.box([(r[0] + r[1]) / 2.0, y + h + 0.15, (r[2] + r[3]) / 2.0], [r[1] - r[0] + 0.2, 0.3, r[3] - r[2] + 0.2], cap)


def _snow_gable(b: Area, r: Rect, y: float, along: str, tiers: int, rise: float, under: str,
                over: float = 1.0) -> float:
    """A pitched roof in steps with the winter's snow on it: the shingles
    show at each step's foot.  Returns the height of its ridge."""
    x0, x1, z0, z1 = r[0] - over, r[1] + over, r[2] - over, r[3] + over
    half = (z1 - z0) / 2.0 if along == "x" else (x1 - x0) / 2.0
    for i in range(tiers):
        inset = half * (i + 0.5) / (tiers + 0.4)
        q = (x0 + 0.3 * i, x1 - 0.3 * i, z0 + inset, z1 - inset) if along == "x" else \
            (x0 + inset, x1 - inset, z0 + 0.3 * i, z1 - 0.3 * i)
        slab(b, q, y + rise * i + rise * 0.42, rise * 0.42, under)
        slab(b, _grow(q, -0.35), y + rise * (i + 1), rise * 0.58, SNOW_HI if i % 2 else SNOW)
    return y + rise * tiers


def _boathouse(b: Area, s: Surfaces) -> None:
    """The boathouse on the shore: a red barn over the head of the Aquascope's
    stair, the lake doors open, canoes on their rack, a runabout on its
    cradle, and a loft round the back with a gun's view of the rink."""
    x0, x1, z0, z1 = BOATH
    s.reserve(_grow(BOATH, 1.0))
    t = 1.2
    red, trim = "#c8382e", WHITE
    kw = {"decal": "icederby_boards"}
    n0 = len(b.parts)
    holed_wall(b, "x", z0 + t / 2.0, t, x0 + t, x1 - t, 0.0, 21.0, red,
               holes=[(0.0, 40.0, -1.0, 13.0)], **kw)
    holed_wall(b, "x", z1 - t / 2.0, t, x0 + t, x1 - t, 0.0, 21.0, red,
               holes=[(36.0, 48.0, -1.0, 10.4), (4.0, 14.0, 14.0, 18.6), (20.0, 30.0, 14.0, 18.6)], glass=True, **kw)
    holed_wall(b, "z", x0 + t / 2.0, t, z0, z1, 0.0, 21.0, red,
               holes=[(112.0, 122.0, -1.0, 10.4), (96.0, 104.0, 4.6, 8.8)], glass=True, **kw)
    holed_wall(b, "z", x1 - t / 2.0, t, z0, z1, 0.0, 21.0, red,
               holes=[(97.0, 105.0, 4.6, 8.8), (116.0, 126.0, 4.6, 8.8)], glass=True, **kw)
    for part in b.parts[n0:]:
        if part.get("dec"):
            _wrap(part)
    # the wall over the lake doors is cut for the loft to shoot out of: it is
    # laid here over again as posts and a rail so the openings are real
    # the deck, round the well of the stair
    for piece in carve(rect(x0 + t, x1 - t, z0 + t, z1 - t), [NOPEN]):
        slab(b, piece, BOAT_Y, BOAT_Y, DECK, studs=True)
    slab(b, rect(0.0, 40.0, z0, z0 + t), BOAT_Y, BOAT_Y, WOOD)
    slab(b, rect(x0, x0 + t, 112.0, 122.0), BOAT_Y, BOAT_Y, WOOD)
    slab(b, rect(36.0, 48.0, z1 - t, z1), BOAT_Y, BOAT_Y, WOOD)
    # white trim: the lake doors' frame, the corners
    for x in (-0.6, 40.6):
        b.box([x, 6.5, z0 - 0.2], [1.2, 13.0, 0.4], trim)
    b.box([20.0, 13.5, z0 - 0.2], [42.4, 1.0, 0.4], trim)
    for x in (x0 + 0.6, x1 - 0.6):
        b.box([x, 10.5, z0 - 0.15], [1.4, 21.0, 0.3], trim)
    # the doors themselves, slid back along the wall
    for x in (-6.0, 46.0):
        b.box([x, 6.6, z0 - 0.7], [9.4, 12.4, 0.6], "#a82c24")
        for dy in (-1.0, 1.0):
            b.box([x, 6.6 + dy * 5.4, z0 - 1.06], [9.4, 0.8, 0.14], trim)
        b.box([x, 6.6, z0 - 1.06], [0.8, 10.0, 0.14], trim)
    # the roof, its snow, the cupola
    slab(b, _grow(BOATH, 1.4), 22.0, 1.0, "#5a3028")
    ridge = _snow_gable(b, BOATH, 22.0, "z", 6, 1.7, "#5a3028", 1.0)
    b.box([20.0, ridge + 1.6, 116.0], [6.0, 5.6, 6.0], red)
    b.box([20.0, ridge + 4.7, 116.0], [7.4, 0.8, 7.4], "#5a3028")
    b.box([20.0, ridge + 5.4, 116.0], [5.0, 0.8, 5.0], SNOW_HI)
    _icicles(b, "x", z0 - 1.1, x0, x1, 21.0, random.Random(5), 2.6)
    # the name over the doors, in bulbs
    b.box([20.0, 25.4, z0 - 0.9], [44.0, 6.2, 0.8], NAVY)
    for x in (0.0, 40.0):
        b.box([x, 24.0, z0 + 0.4], [0.8, 4.0, 1.8], IRON)
    board_letters(b, 20.0, 26.4, z0 - 1.3, "AQUASCOPE", 3.8, NAVY, "#ffe08a", facing="z-")
    wall_sign(b, 20.0, 23.3, z0 - 1.65, 30.0, 1.3, sign_decal("THE LAKE FROM BELOW", NAVY, "#8affd8", 23.0),
              "z-", NAVY)
    # the well of the stair: iron and brass round it, the arch at its head
    for r in (rect(13.2, 14.0, 91.2, 108.4), rect(26.0, 26.8, 91.2, 108.4), rect(13.2, 26.8, 90.3, 91.2)):
        _rail(b, r, BOAT_Y)
    for x in (13.2, 26.8):
        b.box([x, BOAT_Y + 5.2, 109.0], [1.2, 10.4, 1.2], IRON_HI)
        b.box([x, BOAT_Y + 10.7, 109.0], [1.7, 0.7, 1.7], BRASS, material="metal")
        b.sphere([x, BOAT_Y + 11.8, 109.0], [1.5, 1.5, 1.5], "#ffe6a8", material="neon", collide=False)
    b.box([20.0, BOAT_Y + 9.0, 109.0], [12.4, 1.8, 0.8], IRON_HI)
    wall_sign(b, 20.0, BOAT_Y + 9.0, 109.75, 11.0, 1.4, sign_decal("DOWN TO THE LAKE", IRON, BRASS, 7.8), "z+", IRON)
    _glow(b, 20.0, BOAT_Y, 113.0, 18.0, 12.0, "cyan")
    # the loft: over the back half, a stair up each side
    ly = 12.2
    slab(b, rect(x0 + t, x1 - t, 112.0, z1 - t), ly, 0.8, WOOD, studs=True)
    for sx in (x0 + t, x1 - t - 7.0):
        flight(b, "z", 94.0, 112.0, sx, sx + 7.0, BOAT_Y, ly, WOOD_DARK, fill=BOAT_Y, rise=1.6)
    _rail(b, rect(x0 + t + 7.0, x1 - t - 7.0, 112.0, 112.7), ly, WOOD_DARK, WOOD_LIGHT, 3.0)
    for x in (4.0, 36.0):
        b.box([x, (BOAT_Y + ly - 0.8) / 2.0, 112.5], [1.2, ly - 0.8 - BOAT_Y, 1.2], WOOD_DARK)
    supply_ammo(b, 20.0, ly, 129.0, "z-")
    for x, z, c in ((-7.0, 129.0, "#e8a03a"), (-3.0, 129.6, "#3a8ac8"), (47.0, 129.4, "#e8a03a")):
        b.box([x, ly + 1.7, z], [3.4, 3.4, 3.4], c, studs=True)
    for k, x in enumerate((6.0, 12.0, 30.0)):
        b.box([x, ly + 5.0, z1 - t - 0.2], [2.6, 2.6, 0.4], (RED, WHITE, RED)[k])
    # canoes on their rack
    for px in (1.0, 9.0):
        for pz in (96.4, 107.6):
            b.box([px, BOAT_Y + 4.6, pz], [0.6, 9.2, 0.6], WOOD_DARK)
    for k, c in enumerate((GREEN, YELLOW, BLUE)):
        yy = BOAT_Y + 1.6 + k * 3.0
        b.box([5.0, yy - 0.75, 102.0], [8.6, 0.3, 11.8], WOOD_DARK)
        b.box([5.0, yy + 0.2, 102.0], [3.8, 1.6, 12.0], c)
        b.box([5.0, yy + 0.35, 95.4], [2.0, 1.3, 1.4], c)
        b.box([5.0, yy + 0.35, 108.6], [2.0, 1.3, 1.4], c)
    # the runabout, varnished, on her cradle
    bx, bz = 36.0, 102.0
    for dz in (-4.0, 4.0):
        b.box([bx, BOAT_Y + 0.7, bz + dz], [7.0, 1.4, 1.0], WOOD_DARK)
    b.box([bx, BOAT_Y + 2.6, bz], [6.0, 2.4, 14.0], "#8a3a1e")
    b.box([bx, BOAT_Y + 3.0, bz - 8.0], [4.0, 1.6, 2.0], "#8a3a1e")
    b.box([bx, BOAT_Y + 3.9, bz - 3.4], [6.2, 0.3, 7.0], "#c8783a")
    b.box([bx, BOAT_Y + 2.0, bz], [6.1, 0.4, 14.1], WHITE)
    b.box([bx, BOAT_Y + 4.3, bz + 0.4], [5.0, 1.2, 0.3], "#bfeaff", material="glass", alpha=0.5)
    b.box([bx, BOAT_Y + 4.0, bz + 3.0], [5.0, 0.7, 1.6], "#e84a3a")
    # the ticket window under the loft, the bench, the lockers
    b.box([4.0, BOAT_Y + 1.8, 124.0], [9.0, 3.6, 3.0], "#123c38")
    b.box([4.0, BOAT_Y + 3.75, 124.0], [9.6, 0.3, 3.6], BRASS, material="metal")
    wall_sign(b, 4.0, BOAT_Y + 1.8, 122.15, 7.0, 1.6, sign_decal("TICKETS", "#123c38", "#ffe08a", 4.4), "z-", "#123c38")
    for k in range(4):
        b.box([16.0 + k * 3.2, BOAT_Y + 3.4, 131.4], [3.0, 6.8, 2.6], ("#3a8ac8", "#e8a03a", "#3a8ac8", "#e8503a")[k])
        b.box([16.0 + k * 3.2, BOAT_Y + 4.6, 130.05], [1.6, 0.2, 0.1], BLACK, collide=False)
    supply_med(b, 31.0, BOAT_Y, 131.2, "z-")
    _neon(b, [20.0, 11.25, 121.0], [30.0, 0.3, 1.0], "#ffe0a0")
    _glow(b, 20.0, BOAT_Y, 121.0, 40.0, 18.0, "warm")
    _neon(b, [20.0, 20.85, 104.0], [30.0, 0.3, 1.0], "#ffe0a0")
    barrel_spot(b, -6.0, BOAT_Y, 126.0)
    # in the cove: a skiff upside down in the snow, oil drums, a rope
    b.box([-17.0, 0.9, 122.0], [4.6, 1.8, 11.0], "#3a6ab8")
    b.box([-17.0, 1.95, 122.0], [3.0, 0.4, 9.4], SNOW_HI)
    for zz, c in ((112.0, RED), (115.4, BLUE)):
        b.cyl([57.0, 1.9, zz], [3.0, 3.8, 3.0], c, material="metal")
    b.box([57.0, 1.2, 128.0], [7.0, 2.4, 10.0], SNOW)
    b.box([57.0, 2.8, 129.0], [5.0, 0.8, 7.0], SNOW_HI)


# ================================================================= the rink
GATES_X = ((-28.0, -18.0), (12.0, 28.0), (58.0, 68.0))
STAND_X = ((-34.0, 8.0), (32.0, 74.0))
ADS = (("SAL'S BAIT & DINER", RED, WHITE), ("FIRST FROZEN BANK", NAVY, YELLOW), ("THE ICE HOLE", "#6a2a8a", WHITE),
       ("SHARP END CUTS", WHITE, RED), ("THE GOLDEN MINNOW", BLACK, YELLOW), ("HARROW MARINE", TEAL, WHITE))


def _rink(b: Area, s: Surfaces) -> None:
    """The rink: white ice with the window at its centre, boards all round
    with eight gates in them, the goals, a stand down each side -- split on
    the axis -- and the scoreboard hung over the middle."""
    x0, x1, z0, z1 = RINK
    window = _disc(AX, AZ, 13.6)
    for r in window:
        s.reserve(r)
    for r in window:
        if r[1] - r[0] > 26.0:
            break
    # the painted lines first (the first thing laid wins), then the ice
    for x, c, w in ((AX, RED, 1.0), (AX - 24.0, BLUE, 1.2), (AX + 24.0, BLUE, 1.2), (-30.0, RED, 0.5), (70.0, RED, 0.5)):
        s.lay(rect(x - w / 2.0, x + w / 2.0, z0, z1), 0.2, c)
    s.lay(RINK, 0.2, ICE_WHITE)
    _ring(b, window, 0.2, 0.3, 0.9, NEON_CYAN, material="neon", collide=False)
    for x in (-18.0, 58.0):
        for z in (-26.0, 6.0):
            _flat(b, x, 0.2, z, 15.0, 15.0, "icederby_faceoff")
    # the boards: a yellow kick plate, white panels, a blue rail
    def boards(axis: str, at: float, lo: float, hi: float, gates) -> None:
        spans = []
        cur = lo
        for a, c in gates:
            spans.append((cur, a))
            cur = c
        spans.append((cur, hi))
        for a, c in spans:
            if c - a < 0.5:
                continue
            m, w = (a + c) / 2.0, c - a
            for y0, y1, tk, col in ((0.0, 0.7, 0.9, YELLOW), (0.7, 3.2, 0.8, WHITE), (3.2, 3.6, 1.0, BLUE)):
                if axis == "x":
                    b.box([m, (y0 + y1) / 2.0, at], [w, y1 - y0, tk], col)
                else:
                    b.box([at, (y0 + y1) / 2.0, m], [tk, y1 - y0, w], col)
    boards("x", z1 + 0.5, x0, x1, GATES_X)
    boards("x", z0 - 0.5, x0, x1, GATES_X)
    boards("z", x0 - 0.5, z0 - 1.0, z1 + 1.0, ((-18.0, -2.0),))
    boards("z", x1 + 0.5, z0 - 1.0, z1 + 1.0, ((-20.0, 0.0),))
    for sx, cx in ((1.0, x0), (-1.0, x1)):
        for sz, cz in ((1.0, z0), (-1.0, z1)):
            for k, (w, d) in enumerate(((8.4, 2.8), (5.6, 2.8), (2.8, 2.8))):
                b.box([cx + sx * w / 2.0, 1.8, cz + sz * (k * 2.8 + 1.4)], [w, 3.6, d], WHITE if k % 2 else "#d8ecfa")
                b.box([cx + sx * w / 2.0, 3.8, cz + sz * (k * 2.8 + 1.4)], [w - 0.3, 0.4, d - 0.02], BLUE)
    # advertisements on the inside of the boards
    k = 0
    for zz, side in ((z1 + 0.1, "z-"), (z0 - 0.1, "z+")):
        for x in (-10.0, 2.0, 36.0, 49.0):
            text, bg, fg = ADS[k % len(ADS)]
            _face(b, x, 1.95, zz, 10.0, 2.0, side, sign_decal(text, bg, fg, 5.0), bg)
            k += 1
    # glass behind the goals
    for x in (x0 - 0.5, x1 + 0.5):
        for a, c in ((z0 + 9.0, -20.0 if x > 0 else -18.0), (0.0 if x > 0 else -2.0, z1 - 9.0)):
            b.box([x, 5.6, (a + c) / 2.0], [0.3, 4.0, c - a], "#c8f0ff", material="glass", alpha=0.22)
            b.box([x, 7.8, (a + c) / 2.0], [0.6, 0.4, c - a], STEEL, material="metal")
            for zz in (a + 0.22, c - 0.22):
                b.box([x, 5.6, zz], [0.6, 4.0, 0.6], STEEL, material="metal")
    # the goals
    for gx, sx in ((-31.0, -1.0), (71.0, 1.0)):
        for dz in (-3.4, 3.4):
            b.box([gx, 0.2 + 2.3, AZ + dz], [0.5, 4.6, 0.5], RED)
        b.box([gx, 5.0, AZ], [0.5, 0.5, 7.3], RED)
        b.box([gx + sx * 1.6, 2.4, AZ], [2.6, 4.4, 6.3], "#f4f8ff", alpha=0.42)
        b.box([gx + sx * 3.0, 0.5, AZ], [0.4, 0.6, 7.3], RED)
    # the stands
    for a, c in STAND_X:
        _stand(b, s, a, c, 25.0, 1.0)
        _stand(b, s, a, c, -45.0, -1.0)
    _press_box(b)
    # the gantry over centre ice, and the cube on it (its faces are a rig's)
    for lx in (10.4, 29.6):
        for lz in (21.6, -41.6):
            b.box([lx, 13.0, lz], [1.6, 26.0, 1.6], "#3d5488", material="metal")
            b.box([lx, 0.8, lz], [2.6, 1.6, 2.6], YELLOW)
    for lz in (21.6, -41.6):
        for y in (21.0, 26.6):
            b.box([AX, y, lz], [22.0, 1.2, 1.4], "#3d5488", material="metal")
        for k in range(5):
            b.box([12.0 + k * 4.0, 23.8, lz], [0.6, 4.4, 0.6], "#5672ac", material="metal")
    for dx in (-1.6, 1.6):
        for y in (27.8, 31.0):
            b.box([AX + dx, y, AZ], [0.8, 0.8, 64.6], "#3d5488", material="metal")
    for k in range(17):
        zz = -41.6 + k * 63.2 / 16.0
        b.box([AX, 29.4, zz], [3.0, 2.4, 0.5], "#5672ac", material="metal")
    b.box([AX, 24.4, AZ], [1.0, 6.0, 1.0], STEEL_DARK, material="metal")
    b.box([AX, 16.8, AZ], [13.0, 9.4, 13.0], "#141b34")
    for y in (11.9, 21.7):
        b.box([AX, y, AZ], [14.0, 0.8, 14.0], BLUE)
    SPOT["score"] = [AX, 16.8, AZ]


def _stand(b: Area, s: Surfaces, x0: float, x1: float, front: float, out: float) -> None:
    """One half of a stand: five steps of seats, each row its own colour, a
    rail along the back, and stalls let into the back of it."""
    back = front + out * 20.0
    r = rect(x0, x1, front, back)
    s.reserve(_grow(r, 0.6))
    rows = (RED, ORANGE, YELLOW, GREEN, BLUE)
    for k in range(5):
        a = front + out * 4.0 * k
        slab(b, rect(x0, x1, a, back), 2.0 * (k + 1), 2.0, "#54688f" if k % 2 else "#4a5c82")
        q = rect(x0 + 1.0, x1 - 1.0, a + out * 2.0, a + out * 3.6)
        # (gangways through the seats at a third and two thirds)
        for u, v in ((x0 + 1.0, x0 + 11.0), (x0 + 15.0, x1 - 15.0), (x1 - 11.0, x1 - 1.0)):
            slab(b, (u, v, q[2], q[3]), 2.0 * (k + 1) + 0.6, 0.6, rows[k], studs=True)
    zz = back - out * 0.35
    b.box([(x0 + x1) / 2.0, 11.6, zz], [x1 - x0, 3.2, 0.7], NAVY)
    b.box([(x0 + x1) / 2.0, 13.4, zz], [x1 - x0, 0.4, 1.0], YELLOW)
    # behind: hatches selling things, lit
    face = "z+" if out > 0 else "z-"
    words = (("COCOA", RED), ("CHOWDER", TEAL), ("SKATE HIRE", BLUE), ("HOT PIES", ORANGE))
    k0 = (0 if out > 0 else 2) + (0 if x0 < AX else 1)
    for i, cx in enumerate((x0 + 10.0, x1 - 10.0)):
        text, c = words[(k0 + i * 2) % 4]
        _face(b, cx, 4.6, back, 9.0, 4.4, face, "icederby_hatch", "#ffcf7a", material="neon")
        b.box([cx, 2.1, back + out * 0.7], [10.0, 0.4, 1.4], WOOD_LIGHT)
        for n in range(5):
            b.box([cx - 4.4 + n * 2.2, 7.5, back + out * 1.1], [2.2, 0.5, 2.2], c if n % 2 else WHITE)
        wall_sign(b, cx, 9.0, back + out * 0.4, 9.0, 1.6, sign_decal(text, c, WHITE, 5.6), face, c)
        _glow(b, cx, 0.0, back + out * 5.0, 15.0, 12.0, "warm")


def _press_box(b: Area) -> None:
    """Channel 6's commentary box, on the back of the north-east stand."""
    r = rect(44.0, 64.0, 41.6, 52.0)
    y = 10.0
    for x in (45.0, 63.0):
        b.box([x, 5.0, 51.0], [1.2, 10.0, 1.2], STEEL_DARK, material="metal")
    building(b, r, y, 9.6, "#e8eefb", t=0.8, roof_colour=NAVY, roof_t=0.8, floor_colour="#5a6a8a",
             doors={"x-": [(42.6, 49.4, y + 8.4)], "x+": [(42.6, 49.4, y + 8.4)]},
             windows={"z-": [(47.0, 61.0, y + 3.0, y + 8.0)]}, lights="#ffe6b0", studs_roof=True)
    for side, sp in (("x-", (42.6, 49.4)), ("x+", (42.6, 49.4))):
        threshold(b, r, side, sp, t=0.8, y0=y)
    b.box([54.0, y + 1.8, 44.4], [13.0, 2.8, 2.0], WOOD)
    for x in (50.0, 58.0):
        b.box([x, y + 3.9, 44.4], [0.3, 1.4, 0.3], BLACK)
        b.box([x, y + 4.8, 44.2], [0.7, 0.6, 0.7], RED)
    wall_sign(b, 54.0, y + 8.9, 41.25, 14.0, 1.5, sign_decal("WHRW SPORTS 6", BLUE, WHITE, 9.3), "z-", BLUE)
    supply_med(b, 60.6, y + FLOOR, 50.0, "z-")
    b.box([54.0, y + 10.6, 47.0], [18.0, 0.4, 8.6], SNOW_HI)


# ================================================================ the stage
def _stage(b: Area, s: Surfaces) -> None:
    """The derby stage at the east end of the rink: the air horn on its sled
    (the lure), the winners' steps, the name of it all in lights."""
    x0, x1, z0, z1 = STAGE
    y = STAGE_Y
    s.reserve(rect(83.6, x1 + 1.0, z0 - 5.0, z1 + 5.0))
    slab(b, STAGE, y, y, DECK, studs=True)
    for k in range(13):
        zz = z0 + 2.0 + k * 4.0
        b.box([x0 - 0.1, 1.4, zz], [0.2, 2.6, 4.0], RED if k % 2 else WHITE)
    flight(b, "x", 83.8, x0 - 0.2, -28.0, 8.0, 0.0, y, "#8894ac", fill=0.0, rise=1.5)
    for a, c, d in ((z1 + 4.0, z1, 1), (z0 - 4.0, z0, -1)):
        flight(b, "z", a, c, 104.0, 116.0, 0.0, y, "#8894ac", fill=0.0, rise=1.5)
    # the back wall: midnight blue, stars, the name
    b.box([125.0, 15.5, (z0 + z1) / 2.0], [2.0, 25.0, 52.0], NAVY)
    b.box([125.0, 28.4, (z0 + z1) / 2.0], [3.2, 0.8, 53.6], YELLOW)
    b.box([125.0, 29.0, (z0 + z1) / 2.0], [2.6, 0.6, 52.0], SNOW_HI)
    board_letters(b, 123.98, 24.0, AZ, "LAKE HARROW", 3.6, NAVY, "#ffe08a", facing="x-")
    board_letters(b, 123.98, 17.6, AZ, "ICE DERBY", 6.0, NAVY, "#ffe08a", facing="x-")
    rs = random.Random(77)
    for _ in range(26):
        yy, zz = rs.uniform(5.0, 13.0), rs.uniform(z0 + 3, z1 - 3)
        _neon(b, [123.94, yy, zz], [0.12, 0.5, 0.5], rs.choice(("#ffffff", "#8affd8", "#ffd0f0")))
    # the towers either side and the lighting beam between them
    for zz in (z0 + 1.2, z1 - 1.2):
        for x in (90.0, 122.6):
            for dx in (-0.9, 0.9):
                b.box([x + dx, y + 12.0, zz], [0.5, 24.0, 1.8], "#c83a3a" if dx > 0 else "#e8eefb", material="metal")
            for k in range(6):
                b.box([x, y + 2.0 + k * 4.0, zz], [1.4, 0.5, 1.4], "#e8eefb", material="metal")
        b.box([106.3, y + 24.6, zz], [35.0, 1.2, 1.8], "#c83a3a", material="metal")
    b.box([90.0, y + 24.6, AZ], [1.8, 1.2, 48.0], "#c83a3a", material="metal")
    for k in range(6):
        zz = z0 + 7.0 + k * 7.6
        b.box([90.0, y + 23.2, zz], [2.0, 1.8, 2.0], BLACK)
        _neon(b, [89.0, y + 23.0, zz], [0.14, 1.4, 1.4], (NEON_PINK, NEON_CYAN, NEON_AMBER)[k % 3])
    # speaker stacks
    for zz in (z0 + 4.0, z1 - 4.0):
        for k in range(3):
            b.box([119.0, y + 2.0 + k * 4.0, zz], [5.0, 4.0, 5.0], "#1c2234")
            for dy, w in ((-0.9, 2.2), (1.2, 1.1)):
                b.box([116.44, y + 2.0 + k * 4.0 + dy, zz], [0.12, w, w], "#3a4666", collide=False)
    # the winners' steps and the cup
    for x, zz, hh, c in ((112.0, -26.0, 3.6, "#f2c43a"), (112.0, -21.0, 2.4, "#c8d2e0"), (112.0, -31.0, 1.4, "#c8803a")):
        b.box([x, y + hh / 2.0, zz], [5.0, hh, 5.0], c, studs=True)
    for text, zz, hh, c in (("1", -26.0, 3.6, "#f2c43a"), ("2", -21.0, 2.4, "#c8d2e0"), ("3", -31.0, 1.4, "#c8803a")):
        _face(b, 109.5, y + hh / 2.0, zz, 2.0, min(2.0, hh - 0.2), "x-", sign_decal(text, c, "#2a2010", 1.0), c)
    _air_horn(b)
    b.box([116.0, y + 2.0, 6.0], [4.0, 4.0, 6.0], RED)
    b.box([116.0, y + 4.4, 6.0], [4.4, 0.8, 6.4], WHITE)
    wall_sign(b, 113.65, y + 2.2, 6.0, 5.0, 1.6, sign_decal("RAFFLE", RED, WHITE, 3.1), "x-", RED)
    supply_ammo(b, 96.0, y, 11.0, "x-")
    for zz, c in ((-27.0, "pink"), (-10.0, "warm"), (7.0, "cyan")):
        _glow(b, 98.0, y, zz, 20.0, 20.0, c)
    barrel_spot(b, 121.0, y, -10.0)


def _air_horn(b: Area) -> None:
    """The derby's air horn: a trumpet the size of a truck on a compressor
    sled, its mouth to the rink.  (It shakes, puffs and flashes: a rig.)"""
    y = STAGE_Y
    zc = AZ
    for dz in (-3.4, 3.4):
        b.box([105.0, y + 0.4, zc + dz], [18.0, 0.8, 1.0], RED)
        b.box([95.6, y + 1.2, zc + dz], [1.0, 1.6, 1.0], RED)
    b.box([106.0, y + 1.2, zc], [14.0, 0.8, 8.0], "#3a4666", material="metal")
    # the compressor and its tank
    b.box([110.6, y + 4.4, zc], [5.0, 5.6, 6.4], YELLOW)
    _face(b, 113.1, y + 4.6, zc, 5.0, 2.2, "x+", sign_decal("CAUTION LOUD", BLACK, YELLOW, 2.3), BLACK)
    for k in range(4):
        b.box([110.6, y + 3.0 + k * 1.0, zc - 3.25], [3.6, 0.5, 0.1], BLACK, collide=False)
    b.box([104.4, y + 3.8, zc], [6.8, 4.4, 4.4], RED, material="metal")
    b.box([104.4, y + 3.8, zc], [6.6, 3.2, 5.4], RED, material="metal")
    for x in (102.4, 106.4):
        b.box([x, y + 3.8, zc], [0.5, 4.8, 5.8], "#c8d2e0", material="metal")
    # the trumpet, in brass, opening toward the rink
    b.box([105.5, y + 9.0, zc], [7.0, 1.8, 1.8], BRASS, material="metal")
    b.box([110.6, y + 8.1, zc], [1.6, 2.0, 1.6], STEEL, material="metal")
    x = 102.0
    for w, l in ((2.6, 2.0), (3.6, 1.8), (4.8, 1.6), (6.4, 1.4), (8.4, 1.2), (10.2, 0.8)):
        b.box([x - l / 2.0, y + 9.0, zc], [l, w, w], BRASS, material="metal")
        x -= l
    b.box([x - 0.06, y + 9.0, zc], [0.12, 8.6, 8.6], "#2a1c08", collide=False)
    b.box([x - 0.1, y + 9.0, zc], [0.14, 4.0, 4.0], "#120a02", collide=False)
    for dz in (-2.6, 2.6):
        b.box([97.4, y + 3.0, zc + dz], [0.9, 3.4, 0.9], "#c8d2e0", material="metal")
    # the lever, on a box of its own at the side
    b.box([103.0, y + 1.6, zc + 8.4], [2.4, 3.2, 2.4], RED)
    b.box([103.0, y + 3.4, zc + 8.4], [2.8, 0.4, 2.8], WHITE)
    _neon(b, [103.0, y + 3.75, zc + 8.4], [1.6, 0.4, 1.6], NEON_RED)
    wall_sign(b, 101.45, y + 1.7, zc + 8.4, 2.2, 2.2, sign_decal("BLOW", RED, WHITE, 1.0), "x-", RED)
    b.set_lure(103.0, y, zc + 12.4, "the derby air horn", "Blow the horn", "ll_icederby_horn",
               (AX, 0.0, AZ))


def _weigh_in(b: Area, s: Surfaces) -> None:
    """The weigh-in: the giant scale and, off a logging derrick over it, the
    ten-metre sturgeon (which swings: a rig)."""
    s.reserve(rect(84.0, 124.0, 24.0, 52.0))
    s2 = rect(90.0, 110.0, 26.0, 46.0)
    slab(b, rect(84.0, 124.0, 24.0, 52.0), 0.3, 0.3, PACKED, studs=True)
    slab(b, s2, 1.3, 1.0, "#38466a", material="metal")
    for k in range(10):
        c = YELLOW if k % 2 else BLACK
        b.box([91.0 + k * 2.0, 0.85, 25.95], [2.0, 0.9, 0.1], c, collide=False)
        b.box([91.0 + k * 2.0, 0.85, 46.05], [2.0, 0.9, 0.1], c, collide=False)
        b.box([89.95, 0.85, 27.0 + k * 2.0], [0.1, 0.9, 2.0], c, collide=False)
    slab(b, rect(92.0, 108.0, 28.0, 44.0), 1.7, 0.4, "#c8d2e0", studs=True)
    # the dial, over the back of it
    for x in (97.0, 103.0):
        b.box([x, 9.0, 49.0], [1.2, 17.4, 1.2], RED)
    b.box([100.0, 19.0, 49.0], [14.0, 14.0, 1.6], RED)
    _face(b, 100.0, 19.0, 48.2, 12.4, 12.4, "z-", "icederby_dial", CREAM)
    b.box([100.0, 26.6, 49.0], [15.0, 1.2, 2.4], RED)
    b.box([100.0, 27.5, 49.0], [14.4, 0.6, 2.0], SNOW_HI)
    wall_sign(b, 100.0, 10.4, 48.2, 10.0, 1.8, sign_decal("WEIGH-IN", RED, WHITE, 5.5), "z-", RED)
    # the derrick
    mx, mz = 117.0, 36.0
    for dx in (-2.4, 2.4):
        for dz in (-2.4, 2.4):
            b.box([mx + dx, 24.0, mz + dz], [1.0, 48.0, 1.0], "#c8502a")
    for k in range(8):
        yy = 3.0 + k * 6.0
        for dz in (-2.4, 2.4):
            b.box([mx, yy, mz + dz], [3.8, 0.6, 0.6], "#e8783a")
        for dx in (-2.4, 2.4):
            b.box([mx + dx, yy, mz], [0.6, 0.6, 3.8], "#e8783a")
    b.box([mx, 48.6, mz], [7.0, 1.2, 7.0], "#c8502a")
    b.box([mx, 49.5, mz], [6.4, 0.6, 6.4], SNOW_HI)
    b.box([mx - 11.0, 46.6, mz], [26.0, 1.6, 1.6], "#c8502a")
    b.box([mx - 11.0, 47.6, mz], [25.0, 0.4, 1.2], SNOW_HI)
    b.box([mx + 6.4, 45.6, mz], [3.6, 4.0, 3.6], "#4a5678", material="metal")
    b.box([mx, 1.2, mz], [8.0, 1.8, 8.0], "#6a7898")
    _neon(b, [mx, 50.2, mz], [1.2, 0.8, 1.2], NEON_RED, collide=True)
    wall_sign(b, 112.4, 6.0, 46.4, 12.0, 4.0, sign_decal("HAROLD - 32 FT - 1,914 LB - PLEASE DO NOT HUG", CREAM, "#7a2430", 3.0), "z-", CREAM)
    for x in (107.4, 117.4):
        b.box([x, 2.2, 46.9], [0.7, 3.8, 0.7], WOOD_DARK)
    _glow(b, 100.0, 1.7, 36.0, 30.0, 30.0, "warm")
    barrel_spot(b, 87.0, 0.3, 49.0)


def _avenue(b: Area, s: Surfaces) -> None:
    """The walks north and south of the rink over the clear ice: snow swept
    to the sides, lamps and the derby's banners down both."""
    for r in _clear_panes():
        s.reserve(r)
    for z0, z1 in ((46.0, 89.0), (-149.0, -66.0)):
        for x0, x1 in ((7.0, 13.0), (27.0, 33.0)):
            s.lay(rect(x0, x1, z0, z1), 0.3, PACKED, studs=True)
        n = int(round((z1 - z0) / 20.0))
        for i in range(n):
            z = z0 + (i + 0.5) * (z1 - z0) / n
            for x, arm in ((8.4, "x+"), (31.6, "x-")):
                _lamp(b, x, z, 0.3, 13.0, NEON_CYAN if z1 < 0 else WARM, "cyan" if z1 < 0 else "warm", arm=arm, pool=0.0)
                _face(b, x, 7.6, z - 0.45, 2.6, 5.0, "z-", "icederby_banner", BLUE if i % 2 else RED)


# ============================================================ joinery
def _clad(b: Area, n0: int, decal: str, min_h: float = 3.0, min_w: float = 2.4) -> None:
    """Print a cladding over every wall-sized piece added since part ``n0``."""
    for part in b.parts[n0:]:
        w, h, d = part["s"]
        if part["t"] == "box" and "dec" not in part and "a" not in part and "m" not in part \
                and h >= min_h and max(w, d) >= min_w:
            part["dec"] = decal
            part["dw"] = 1


def _glaze(b: Area, axis: str, at: float, a: float, c: float, y0: float, y1: float, t: float = 1.2,
           frame: str = WHITE, pane: str = "#ffa648", alpha: float = 0.38, bars: Tuple[int, int] = (1, 1),
           out: float = 0.0, glass: str = "") -> None:
    """The fittings of a window in a hole ``(a, c, y0, y1)`` of a wall ``t``
    thick at ``at``: a lit pane, a frame proud of the wall both sides, bars
    -- and, on the side ``out`` (+1/-1), a sill with snow on it."""
    def bx(u0, u1, ya, yb, v0, v1, colour, **kw):
        p = [(u0 + u1) / 2.0, (ya + yb) / 2.0, at + (v0 + v1) / 2.0]
        q = [u1 - u0, yb - ya, v1 - v0]
        if axis == "z":
            p, q = [p[2], p[1], p[0]], [q[2], q[1], q[0]]
        return b.box(p, q, colour, **kw)
    # (the frame stands a hair into the opening, in front of the wall's own edges)
    o, m, e = t / 2.0 + 0.16, 0.4, 0.07
    lit = bx(a, c, y0, y1, -0.1, 0.1, pane, material="neon", alpha=alpha, decal=glass)
    if glass:
        _wrap(lit)
    bx(a - m, c + m, y1 - e, y1 + m, -o, o, frame)
    bx(a - m, c + m, y0 - m, y0 + e, -o, o, frame)
    bx(a - m, a + e, y0 + e, y1 - e, -o, o, frame)
    bx(c - e, c + m, y0 + e, y1 - e, -o, o, frame)
    for i in range(bars[0]):
        u = a + (c - a) * (i + 1) / (bars[0] + 1.0)
        bx(u - 0.14, u + 0.14, y0 + e, y1 - e, -0.22, 0.22, frame)
    for i in range(bars[1]):
        v = y0 + (y1 - y0) * (i + 1) / (bars[1] + 1.0)
        bx(a + e, c - e, v - 0.14, v + 0.14, -0.2, 0.2, frame)
    if out:
        v0, v1 = sorted((out * o, out * (o + 0.7)))
        bx(a - m - 0.1, c + m + 0.1, y0 - m, y0 - 0.05, v0, v1, frame)
        bx(a - m, c + m, y0 - 0.05, y0 + 0.35, v0, v1, SNOW_HI)


def _jambs(b: Area, axis: str, at: float, a: float, c: float, y0: float, head: float, t: float,
           colour: str = WHITE, m: float = 0.6) -> None:
    """A door's frame: outside the opening, proud of the wall both sides."""
    o, e = t / 2.0 + 0.2, 0.07
    for u0, u1, ya, yb in ((a - m, a + e, y0, head - e), (c - e, c + m, y0, head - e), (a - m, c + m, head - e, head + m)):
        p, q = [(u0 + u1) / 2.0, (ya + yb) / 2.0, at], [u1 - u0, yb - ya, o * 2.0]
        if axis == "z":
            p, q = [p[2], p[1], p[0]], [q[2], q[1], q[0]]
        b.box(p, q, colour)


def _table(b: Area, x: float, y: float, z: float, w: float, d: float, h: float = 2.8, top: str = WOOD_LIGHT,
           leg: str = WOOD_DARK) -> None:
    b.box([x, y + h - 0.2, z], [w, 0.4, d], top)
    if w >= d:
        for sx in (-1.0, 1.0):
            b.box([x + sx * (w / 2.0 - 0.6), y + (h - 0.4) / 2.0, z], [0.6, h - 0.4, d - 0.6], leg)
    else:
        for sz in (-1.0, 1.0):
            b.box([x, y + (h - 0.4) / 2.0, z + sz * (d / 2.0 - 0.6)], [w - 0.6, h - 0.4, 0.6], leg)


def _bench(b: Area, x: float, y: float, z: float, w: float, d: float, h: float = 1.6, top: str = WOOD) -> None:
    b.box([x, y + h - 0.2, z], [w, 0.4, d], top)
    along = w >= d
    for k in (-1.0, 1.0):
        off = k * ((w if along else d) / 2.0 - 0.5)
        b.box([x + (off if along else 0.0), y + (h - 0.4) / 2.0, z + (0.0 if along else off)],
              [0.5 if along else w - 0.3, h - 0.4, d - 0.3 if along else 0.5], WOOD_DARK)


def _sofa(b: Area, x: float, y: float, z: float, w: float, facing: str, colour: str = "#b8332c") -> None:
    """A sofa ``w`` wide with its back to the wall behind it."""
    ox, oz = OUT[facing]
    along = "x" if oz else "z"

    def bx(u, v, yy, su, sv, sy, c, **kw):       # u along the sofa, v out from its back
        if along == "x":
            part = b.box([x + u, y + yy, z + oz * v], [su, sy, sv], c, **kw)
        else:
            part = b.box([x + ox * v, y + yy, z + u], [sv, sy, su], c, **kw)
        if kw:
            _wrap(part)
    bx(0.0, 0.0, 0.8, w, 3.0, 1.6, colour, decal="icederby_plaid")
    bx(0.0, -1.1, 2.5, w, 0.8, 1.8, colour, decal="icederby_plaid")
    for k in (-1.0, 1.0):
        bx(k * (w / 2.0 - 0.4), 0.42, 2.0, 0.8, 2.1, 0.8, LOG_LIGHT)


def _fish_plaque(b: Area, x: float, y: float, z: float, facing: str, length: float, colour: str,
                 belly: str = "#e8e2c8") -> None:
    """Somebody's fish of a lifetime, varnished, on its board."""
    ox, oz = OUT[facing]

    def bx(u, yy, su, sy, v0, v1, c):
        s0, s1 = sorted((v0, v1))
        mid, dep = (s0 + s1) / 2.0, s1 - s0
        if oz:
            b.box([x + u, y + yy, z + oz * mid], [su, sy, dep], c)
        else:
            b.box([x + ox * mid, y + yy, z + u], [dep, sy, su], c)
    k = length / 6.0
    bx(0.0, 0.0, length + 1.0, 1.9 * k + 0.6, 0.0, 0.3, WOOD_DARK)
    bx(-0.2 * k, 0.12 * k, 4.2 * k, 1.1 * k, 0.3, 0.9, colour)
    bx(-0.2 * k, -0.5 * k, 3.6 * k, 0.4 * k, 0.3, 0.8, belly)
    bx(-2.6 * k, 0.05 * k, 0.8 * k, 0.8 * k, 0.3, 0.8, colour)
    bx(2.3 * k, 0.1 * k, 0.9 * k, 0.6 * k, 0.3, 0.7, colour)
    bx(2.9 * k, 0.1 * k, 0.5 * k, 1.5 * k, 0.3, 0.6, colour)
    bx(0.3 * k, 0.85 * k, 1.4 * k, 0.4 * k, 0.3, 0.6, colour)
    bx(-2.4 * k, 0.25 * k, 0.25 * k, 0.25 * k, 0.8, 0.9, BLACK)


# ============================================================== the lodge
WELL = rect(-49.4, -14.6, 198.0, 214.0)           # the hall is open through both floors here
BREAST = rect(-39.0, -25.0, 224.4, 230.4)


def _lodge(b: Area) -> None:
    """Harrow Lodge, the safe room: two storeys of logs round a hall open to
    the gallery, the great chimney at the back of it, twin snowy gables with
    a deck for the aurora between them, a balcony over the terrace.  Four
    doors, two stairs up inside and one up the back to the roof."""
    x0, x1, z0, z1 = LODGE
    y, t = LODGE_Y, 1.6
    f = y + FLOOR
    ceil = UP_Y - 1.0
    top = ROOF_Y - 1.2
    n0 = len(b.parts)
    # --- the walls, a storey at a time
    main, side = (-40.0, -24.0), (206.0, 216.0)
    holed_wall(b, "x", z0 + t / 2.0, t, x0 + t, x1 - t, y, ceil, LOG,
               holes=[(main[0], main[1], y - 1.0, 19.2), (-73.0, -55.0, 13.4, 18.4)])
    holed_wall(b, "x", z1 - t / 2.0, t, x0 + t, x1 - t, y, ceil, LOG,
               holes=[(-68.0, -58.0, y - 1.0, 18.8), (-6.0, 6.0, 13.4, 18.4)])
    for at in (x0 + t / 2.0, x1 - t / 2.0):
        holed_wall(b, "z", at, t, z0, z1, y, ceil, LOG,
                   holes=[(193.0, 202.0, 13.4, 18.4), (side[0], side[1], y - 1.0, 18.8), (220.0, 228.0, 13.4, 18.4)])
    holed_wall(b, "x", z0 + t / 2.0, t, x0 + t, x1 - t, ceil, top, LOG_LIGHT,
               holes=[(-72.0, -56.0, 24.0, 29.6), (-48.0, -41.0, 24.0, 29.6), (-37.0, -27.0, UP_Y - 1.2, 29.8),
                      (-23.0, -16.0, 24.0, 29.6), (-8.0, 8.0, 24.0, 29.6)])
    holed_wall(b, "x", z1 - t / 2.0, t, x0 + t, x1 - t, ceil, top, LOG_LIGHT,
               holes=[(-70.0, -58.0, 24.0, 29.6), (-21.0, -15.0, UP_Y - 1.2, 29.8), (-4.0, 8.0, 24.0, 29.6)])
    for at in (x0 + t / 2.0, x1 - t / 2.0):
        holed_wall(b, "z", at, t, z0, z1, ceil, top, LOG_LIGHT,
                   holes=[(196.0, 206.0, 24.0, 29.6), (214.0, 224.0, 24.0, 29.6)])
    # the two walls across it, open at both ends into the wings
    for at in (-50.0, -14.0):
        wall(b, "z", at, 1.2, z0 + t, z1 - t, f, ceil, LOG_LIGHT, gaps=[(z0 + t, 196.0, 19.0), (216.0, 228.0, 19.0)])
        wall(b, "z", at, 1.2, z0 + t, z1 - t, UP_Y, top, LOG_LIGHT, gaps=[(190.4, 197.4, 30.0), (216.0, 226.0, 30.0)])
    _clad(b, n0, "icederby_logs", 2.6)
    # the log ends at the corners, a course of stone at the foot
    for cx in (x0 - 0.35, x1 + 0.35):
        for cz in (z0 - 0.35, z1 + 0.35):
            for k in range(9):
                w = 2.6 if k % 2 else 2.2
                b.box([cx, y + 1.22 + k * 2.44, cz], [w, 2.38, w], LOG_DARK if k % 2 else LOG)
    for a, c in ((x0 + 1.2, main[0] - 0.8), (main[1] + 0.8, x1 - 1.2)):
        u, k = a, 0
        while u < c - 0.5:
            w = min((5.0, 7.0, 6.0)[k % 3], c - u)
            b.box([u + w / 2.0, y + 1.1, z0 - 0.3], [w - 0.15, 2.2, 0.6], (ROCK, "#66738e", ROCK_DARK)[k % 3])
            u, k = u + w, k + 1
    # --- floors
    inner = rect(x0 + t, x1 - t, z0 + t, z1 - t)
    slab(b, inner, f, FLOOR, WOOD, studs=True)
    slab(b, rect(main[0], main[1], z0, z0 + t), f, FLOOR, WOOD_DARK)
    slab(b, rect(-68.0, -58.0, z1 - t, z1), f, FLOOR, WOOD_DARK)
    slab(b, rect(x0, x0 + t, side[0], side[1]), f, FLOOR, WOOD_DARK)
    slab(b, rect(x1 - t, x1, side[0], side[1]), f, FLOOR, WOOD_DARK)
    plate(b, carve(inner, [WELL, BREAST]), UP_Y, 1.0, WOOD_LIGHT, studs=True)
    slab(b, rect(-37.0, -27.0, z0, z0 + t), UP_Y, 1.0, WOOD_DARK)
    slab(b, rect(-21.0, -15.0, z1 - t, z1), UP_Y, 1.0, WOOD_DARK)
    # --- doors and windows
    for a, c, at in ((main[0], main[1], z0 + t / 2.0), (-68.0, -58.0, z1 - t / 2.0)):
        _jambs(b, "x", at, a, c, y, 19.2 if a == main[0] else 18.8, t, "#2f7a54")
    for at in (x0 + t / 2.0, x1 - t / 2.0):
        _jambs(b, "z", at, side[0], side[1], y, 18.8, t, "#2f7a54")
    _jambs(b, "x", z0 + t / 2.0, -37.0, -27.0, UP_Y, 29.8, t, "#2f7a54")
    _jambs(b, "x", z1 - t / 2.0, -21.0, -15.0, UP_Y, 29.8, t, "#2f7a54")
    g = "#2f7a54"
    _glaze(b, "x", z0 + t / 2.0, -73.0, -55.0, 13.4, 18.4, t, g, bars=(3, 1), out=-1.0)
    _glaze(b, "x", z1 - t / 2.0, -6.0, 6.0, 13.4, 18.4, t, g, bars=(2, 1), out=1.0)
    for a, c, bars in ((-72.0, -56.0, 3), (-48.0, -41.0, 1), (-23.0, -16.0, 1), (-8.0, 8.0, 3)):
        _glaze(b, "x", z0 + t / 2.0, a, c, 24.0, 29.6, t, g, bars=(bars, 1), out=-1.0)
    for a, c in ((-70.0, -58.0), (-4.0, 8.0)):
        _glaze(b, "x", z1 - t / 2.0, a, c, 24.0, 29.6, t, g, bars=(2, 1), out=1.0)
    for at, out in ((x0 + t / 2.0, -1.0), (x1 - t / 2.0, 1.0)):
        for a, c in ((193.0, 202.0), (220.0, 228.0)):
            _glaze(b, "z", at, a, c, 13.4, 18.4, t, g, bars=(1, 1), out=out)
        for a, c in ((196.0, 206.0), (214.0, 224.0)):
            _glaze(b, "z", at, a, c, 24.0, 29.6, t, g, bars=(1, 1), out=out)
    # --- the roof: a deck between two snowed-up gables
    slab(b, rect(-50.0, -14.0, z0, z1), ROOF_Y, 1.2, DECK, studs=True)
    for a, c in ((x0, -50.0), (-14.0, x1)):
        west = a == x0
        r = rect(a - 1.4 if west else a, c if west else c + 1.4, z0 - 1.6, z1 + 1.6)
        slab(b, r, ROOF_Y, 1.2, LOG_DARK)
        _snow_gable(b, r, ROOF_Y, "z", 6, 1.75, "#5a3a2a", -0.01)
        m = (r[0] + r[1]) / 2.0
        b.box([m, ROOF_Y + 2.6, z0 - 1.9], [7.4, 4.2, 0.5], g)
        _neon(b, [m, ROOF_Y + 2.6, z0 - 2.2], [6.2, 3.2, 0.14], "#ffc060")
        b.box([m, ROOF_Y + 2.6, z0 - 2.32], [0.4, 3.2, 0.14], g, collide=False)
        _icicles(b, "x", z0 - 1.3, r[0] + 1.0, r[1] - 1.0, ROOF_Y - 1.2, random.Random(int(m)), 2.4)
    deck = rect(-50.0, -14.0, z0, z1)
    _rail(b, rect(deck[0], deck[1], z0, z0 + 0.8), ROOF_Y, LOG, SNOW_HI, 3.0)
    _rail(b, rect(-40.0, deck[1], z1 - 0.8, z1), ROOF_Y, LOG, SNOW_HI, 3.0)
    _icicles(b, "x", z0 - 0.2, -49.0, -15.0, ROOF_Y - 1.2, random.Random(9), 2.8)
    # --- the chimney, from the hall to the stars
    bx0, bx1, bz0, bz1 = BREAST
    for r, a, c in ((rect(bx0, bx0 + 3.0, bz0, bz1), f, ceil), (rect(bx1 - 3.0, bx1, bz0, bz1), f, ceil),
                    (rect(bx0 + 3.0, bx1 - 3.0, bz0, bz1), 16.0, ceil),
                    (rect(bx0 + 3.0, bx1 - 3.0, bz1 - 1.6, bz1), f, 16.0),
                    (BREAST, UP_Y, top)):
        slab(b, r, c, c - a, ROCK)
    slab(b, BREAST, UP_Y, 1.0, ROCK_DARK)
    rs = random.Random(31)
    for yy0, yy1 in ((f, ceil), (UP_Y, top)):
        yy = yy0 + 0.3
        while yy < yy1 - 1.4:
            u = bx0 + rs.uniform(0.0, 1.0)
            while u < bx1 - 1.6:
                w = min(rs.choice((2.8, 3.8, 4.8)), bx1 - 0.1 - u)
                if not (yy0 == f and yy < 15.8 and u + w > bx0 + 3.0 and u < bx1 - 3.0):
                    b.box([u + w / 2.0, yy + 0.9, bz0 - 0.12], [w - 0.2, 1.8, 0.24],
                          rs.choice((ROCK_DARK, "#66738e", "#7a86a0", ROCK)))
                u += w
            yy += 2.0
    b.box([-32.0, 16.6, bz0 - 0.8], [15.6, 0.9, 1.8], LOG_DARK)
    slab(b, rect(-37.0, -27.0, bz0 - 2.4, bz0), f + 0.4, 0.4, ROCK_DARK)
    slab(b, rect(-36.0, -28.0, bz0, bz1 - 1.6), f + 0.4, 0.4, "#241e22")
    for k, (dx, dz) in enumerate(((-1.4, 0.0), (1.2, 0.6), (0.0, -0.7))):
        b.box([-32.0 + dx, f + 1.0 + (0.9 if k == 2 else 0.0), 226.6 + dz], [4.6, 1.0, 1.0], LOG_DARK)
    _neon(b, [-32.0, f + 0.55, 226.6], [5.4, 0.3, 2.4], "#ff7a2a")
    _fish_plaque(b, -32.0, 24.6, bz0 - 0.24, "z-", 9.0, "#5a7a4a")
    wall_sign(b, -32.0, 28.4, bz0 - 0.6, 11.0, 1.5, sign_decal("HAROLD'S BROTHER, 1971", WOOD_DARK, BRASS, 7.3), "z-", WOOD_DARK)
    slab(b, rect(-37.4, -26.6, 225.0, 230.2), 45.0, 45.0 - ROOF_Y, ROCK)
    for k in range(4):
        b.box([-32.0 + (0.3 if k % 2 else -0.3), ROOF_Y + 1.6 + k * 2.8, 227.6], [11.2, 1.3, 5.6], ROCK_DARK)
    b.box([-32.0, 45.6, 227.6], [12.4, 1.2, 6.6], ROCK_DARK)
    for dx in (-3.0, 3.0):
        b.box([-32.0 + dx, 47.0, 227.6], [2.6, 1.8, 2.6], "#a8502e")
    b.box([-32.0, 46.4, 227.6], [2.6, 0.5, 5.6], SNOW_HI)
    # --- the stairs in the hall and the rails of the gallery
    for a, c in ((-49.4, -43.4), (-20.6, -14.6)):
        flight(b, "z", 196.0, 214.0, a, c, f, UP_Y, WOOD_DARK, fill=f, rise=1.6)
        post = c if a < -30.0 else a
        b.box([post + (0.5 if a < -30.0 else -0.5), f + 2.4, 196.8], [1.0, 4.8, 1.0], LOG_LIGHT)
    _rail(b, rect(-49.4, -14.6, 197.3, 198.0), UP_Y, LOG_LIGHT, LOG_DARK, 3.2)
    _rail(b, rect(-43.4, -20.6, 214.0, 214.7), UP_Y, LOG_LIGHT, LOG_DARK, 3.2)
    # --- the balcony over the terrace, its stair down
    slab(b, rect(-50.0, -14.0, 180.0, z0), UP_Y, 0.8, DECK, studs=True)
    for px in (-49.4, -41.4, -22.6, -14.6):
        b.box([px, (y + UP_Y - 0.8) / 2.0, 180.7], [1.2, UP_Y - 0.8 - y, 1.2], LOG_DARK)
    _rail(b, rect(-50.0, -14.0, 180.0, 180.8), UP_Y, LOG, SNOW_HI, 3.2)
    _rail(b, rect(-50.0, -49.2, 180.8, z0), UP_Y, LOG, SNOW_HI, 3.2)
    flight(b, "x", 6.0, -14.0, 180.4, 187.0, y + 0.3, UP_Y, WOOD_DARK, fill=y + 0.3, rise=1.6)
    board_letters(b, -32.0, UP_Y + 1.6, 179.96, "HARROW LODGE", 2.6, NAVY, "#ffe08a", facing="z-")
    # --- the back stair: the yard, the upper landing, the roof
    flight(b, "x", 8.0, -12.0, z1, z1 + 6.4, y, UP_Y, WOOD_DARK, fill=y, rise=1.6)
    slab(b, rect(-22.0, -12.0, z1, z1 + 6.4), UP_Y, UP_Y - y, WOOD_DARK)
    flight(b, "x", -22.0, -42.0, z1, z1 + 6.4, UP_Y, ROOF_Y, WOOD_DARK, fill=y, rise=1.6)
    slab(b, rect(-49.0, -42.0, z1, z1 + 6.4), ROOF_Y, ROOF_Y - y, WOOD_DARK)
    _rail(b, rect(-49.0, -42.0, z1 + 5.7, z1 + 6.4), ROOF_Y, LOG, SNOW_HI, 3.0)
    _rail(b, rect(-49.7, -49.0, z1, z1 + 6.4), ROOF_Y, LOG, SNOW_HI, 3.0)
    _lodge_rooms(b)
    _lodge_deck(b)


def _lodge_rooms(b: Area) -> None:
    """What is in it: the hall with its pads, the Tackle Bar in the west
    wing, the long tables in the east one; bunks and the trophy room up."""
    y = LODGE_Y + FLOOR
    up = UP_Y
    pads = [(-40.0, 203.0), (-34.7, 203.0), (-29.3, 203.0), (-24.0, 203.0),
            (-40.0, 211.0), (-34.7, 211.0), (-29.3, 211.0), (-24.0, 211.0),
            (-70.0, 207.0), (-62.0, 207.0), (-54.4, 207.0), (-62.0, 215.0),
            (6.0, 207.0), (-2.0, 207.0), (-9.6, 207.0), (-2.0, 215.0)]
    for k, (px, pz) in enumerate(pads):
        deploy_pad(b, px, pz, y, "#5affc0", 4.6)
        b.safe_spawn(px, y + 0.6, pz, math.pi)
    # the hall: a rug before the fire, two sofas, the desk
    _flat(b, -32.0, y, 218.6, 15.0, 7.0, "icederby_rug")
    supply_ammo(b, -45.6, y, 227.4, "z-")
    supply_med(b, -18.0, y, 228.8, "z-")
    for x, c in ((-41.5, "#5a7a4a"), (-22.5, "#c87a5a")):
        _fish_plaque(b, x, 27.0, 230.4, "z-", 4.6, c)
    # antlers and a lantern on a wheel, over the well
    b.box([-32.0, 30.6, 206.0], [0.5, 2.8, 0.5], BLACK, collide=False)
    b.box([-32.0, 28.9, 206.0], [13.0, 0.7, 0.9], LOG_DARK, collide=False)
    b.box([-32.0, 28.9, 206.0], [0.9, 0.72, 13.0], LOG_DARK, collide=False)
    for dx, dz in ((-6.0, 0.0), (6.0, 0.0), (0.0, -6.0), (0.0, 6.0)):
        b.box([-32.0 + dx, 29.7, 206.0 + dz], [1.4, 0.9, 1.4], BLACK, collide=False)
        _neon(b, [-32.0 + dx, 30.7, 206.0 + dz], [1.0, 1.2, 1.0], "#ffd070")
    _glow(b, -32.0, y, 207.0, 30.0, 24.0, "warm")
    # --- west wing: the Tackle Bar
    b.box([-66.0, y + 1.9, 197.6], [16.0, 3.8, 2.4], LOG_DARK, decal="icederby_boards")
    b.box([-66.0, y + 3.95, 197.6], [16.8, 0.4, 3.2], LOG_LIGHT)
    for k in range(4):
        b.box([-71.0 + k * 3.4, y + 1.0, 200.4], [1.4, 2.0, 1.4], RED)
    for k in range(3):
        b.box([-76.0, y + 3.0 + k * 2.2, 197.0], [0.8, 0.3, 7.0], WOOD_DARK)
        for j in range(4):
            b.box([-76.0, y + 3.7 + k * 2.2, 194.4 + j * 1.7], [0.6, 1.1, 0.6],
                  ("#2a9a5a", "#c83a2a", "#e8c040", "#3a7ac8")[(j + k) % 4], collide=False)
    wall_sign(b, -76.05, 18.9, 197.0, 9.0, 1.6, sign_decal("THE TACKLE BAR", "#7a2430", "#ffe08a", 5.6), "x+", "#7a2430")
    _sofa(b, -56.0, y, 228.6, 8.0, "z-", "#2f7a54")
    _table(b, -56.0, y, 224.4, 5.0, 2.6, 1.8)
    strip_light(b, -63.0, 212.0, UP_Y - 1.0, 20.0, "z", "#ffd890")
    _glow(b, -63.0, y, 210.0, 24.0, 34.0, "warm")
    for x, c in ((-70.0, "#6a8ac0"), (-60.0, "#c8a04a")):
        _fish_plaque(b, x, 17.0, 230.4, "z-", 4.4, c)
    # --- east wing: the long tables
    for x in (-8.0, 4.0):
        _table(b, x, y, 197.0, 4.0, 10.0, 2.8)
        for dx in (-3.4, 3.4):
            if x + dx > -12.6:
                _bench(b, x + dx, y, 197.0, 1.6, 9.0)
        for k in range(3):
            b.box([x, y + 3.05, 193.6 + k * 3.4], [1.3, 0.5, 1.3], (WHITE, "#e8b040", "#c8503a")[k])
    b.box([9.6, y + 1.8, 224.4], [4.8, 3.6, 8.0], "#c8d2dc", material="metal")
    _neon(b, [7.15, y + 1.4, 222.4], [0.12, 1.4, 2.4], "#ff8a3a")
    b.box([9.6, y + 4.4, 223.0], [2.6, 1.6, 2.6], "#3a4458", material="metal")
    strip_light(b, -1.0, 210.0, UP_Y - 1.0, 26.0, "z", "#ffd890")
    _glow(b, -1.0, y, 210.0, 24.0, 34.0, "warm")
    # --- up: bunks to the west
    for k in range(3):
        z = 206.0 + k * 9.0
        for yy in (1.4, 5.4):
            b.box([-73.4, up + yy, z], [6.0, 0.8, 4.4], WHITE)
            _wrap(b.box([-72.6, up + yy + 0.5, z], [4.0, 0.3, 4.3], (RED, "#2f7a54", BLUE)[k], decal="icederby_plaid"))
        for dx in (-2.8, 2.8):
            for dz in (-2.3, 2.3):
                b.box([-73.4 + dx, up + 3.4, z + dz], [0.6, 6.8, 0.6], LOG_DARK)
    _table(b, -56.0, up, 206.0, 4.0, 6.0)
    strip_light(b, -63.0, 210.0, ROOF_Y - 1.2, 26.0, "z", "#ffd890")
    _glow(b, -62.0, up, 210.0, 22.0, 30.0, "warm")
    # the trophy room to the east: a billiard table, cups, a stuffed bear
    # that nobody admits to having shot (it is a sofa, stood on its end)
    b.box([0.0, up + 1.3, 211.0], [7.0, 2.6, 12.0], "#5a2a1a")
    b.box([0.0, up + 2.75, 211.0], [6.0, 0.3, 11.0], "#1e8a4a")
    for k, (dx, dz, c) in enumerate(((-1.4, -3.0, WHITE), (0.6, 2.0, RED), (1.6, 3.4, YELLOW), (-0.6, 3.0, BLUE))):
        b.box([dx, up + 3.1, 211.0 + dz], [0.5, 0.4, 0.5], c, collide=False)
    b.box([-1.0, up + 2.0, 229.2], [14.0, 4.0, 2.0], WOOD_DARK)
    for k in range(5):
        b.box([-6.4 + k * 2.7, up + 4.5, 229.2], [1.2, 1.0, 1.2], BRASS, material="metal")
        b.box([-6.4 + k * 2.7, up + 5.4, 229.2], [1.8, 0.8, 1.0], BRASS, material="metal")
    _bear(b, 9.6, up, 227.0)
    strip_light(b, -1.0, 210.0, ROOF_Y - 1.2, 26.0, "z", "#ffd890")
    _glow(b, -1.0, up, 210.0, 22.0, 30.0, "warm")
    for x in (-46.0, -18.0):
        b.box([x, up + 1.0, 229.4], [4.0, 2.0, 1.8], LOG_DARK)
        _neon(b, [x, up + 2.7, 229.4], [0.9, 1.4, 0.9], "#ffd070")


def _bear(b: Area, x: float, y: float, z: float) -> None:
    """A stuffed bear on its hind legs, arms up, wearing a derby ribbon."""
    fur, dark = "#7a4a2a", "#54321c"
    b.box([x, y + 0.3, z], [5.0, 0.6, 4.4], WOOD_DARK)
    for sx in (-1.0, 1.0):
        b.box([x + sx * 1.0, y + 1.6, z], [1.5, 2.0, 1.8], dark)
        b.box([x + sx * 2.1, y + 5.8, z - 0.9], [1.1, 1.2, 2.8], dark)
        b.box([x + sx * 0.9, y + 8.2, z], [0.7, 0.7, 0.5], dark)
    b.box([x, y + 4.4, z], [3.6, 3.8, 2.6], fur)
    b.box([x, y + 7.0, z], [2.4, 2.0, 2.2], fur)
    b.box([x, y + 6.7, z - 1.4], [1.2, 0.9, 0.9], "#c8a070")
    b.box([x, y + 7.0, z - 1.9], [0.6, 0.4, 0.2], BLACK)
    b.box([x + 0.9, y + 4.8, z - 1.4], [1.0, 1.0, 0.2], "#ffce3a", collide=False)


def _lodge_deck(b: Area) -> None:
    """The deck on the roof, for the northern lights: a brass telescope,
    deck chairs, a tub that is on the boil; and the terrace below."""
    y = ROOF_Y
    supply_ammo(b, -18.6, y, 210.0, "x-")
    # the tub: staves, a hoop, hot water (it steams: a rig)
    _wrap(b.box([-32.0, y + 1.5, 214.0], [9.0, 3.0, 9.0], LOG, decal="icederby_boards"))
    b.box([-32.0, y + 1.2, 214.0], [9.3, 0.4, 9.3], STEEL, material="metal")
    b.box([-32.0, y + 3.05, 214.0], [7.8, 0.12, 7.8], "#38e0d0", material="neon")
    for dx, dz, w, d in ((-4.2, 0.0, 0.6, 9.0), (4.2, 0.0, 0.6, 9.0), (0.0, -4.2, 7.8, 0.6), (0.0, 4.2, 7.8, 0.6)):
        b.box([-32.0 + dx, y + 3.3, 214.0 + dz], [w, 0.6, d], LOG_LIGHT)
    b.box([-26.4, y + 0.7, 214.0], [2.0, 1.4, 4.0], WOOD)
    wall_sign(b, -32.0, y + 1.9, 209.1, 6.0, 1.4, sign_decal("CLOTHING ADVISED", CREAM, "#7a2430", 4.3), "z-", CREAM)
    # the telescope at the rail, a seat to it
    b.box([-24.0, y + 1.6, 193.0], [2.2, 3.2, 2.2], IRON)
    b.box([-24.0, y + 4.2, 192.4], [1.4, 1.6, 6.4], BRASS, material="metal")
    b.box([-24.0, y + 4.2, 188.9], [1.8, 2.0, 0.8], BRASS, material="metal")
    for x, c in ((-45.0, RED), (-40.4, YELLOW), (-35.8, BLUE)):
        b.box([x, y + 0.9, 194.0], [2.8, 0.4, 5.0], c)
        b.box([x, y + 0.35, 194.0], [2.2, 0.7, 4.4], WOOD_DARK)
        b.box([x, y + 2.2, 196.8], [2.8, 2.6, 0.5], c)
    wall_sign(b, -32.0, y + 1.6, 188.95, 16.0, 1.6, sign_decal("NORTHERN LIGHTS NIGHTLY (WEATHER PERMITTING)", NAVY, "#8affd8", 10.0), "z+", NAVY)
    b.box([-46.0, y + 0.8, 204.0], [6.0, 1.6, 5.0], SNOW)
    b.box([-46.4, y + 2.0, 204.0], [4.0, 0.8, 3.4], SNOW_HI)
    # --- the terrace
    x0, x1, z0, z1 = TERR
    slab(b, TERR, LODGE_Y + 0.3, 0.3, DECK, studs=True)
    ty = LODGE_Y + 0.3
    for a, c in ((x0, -61.0), (-35.0, x1)):
        _rail(b, rect(a, c, z0, z0 + 0.8), ty, LOG, SNOW_HI, 3.0)
        for u in (a + 0.6, (a + c) / 2.0, c - 0.6):
            b.box([u, ty + 2.2, z0 + 0.4], [1.3, 4.4, 1.3], LOG_DARK)
    for x in (-61.0, -35.0, 12.0, -76.0):
        _lamp(b, x, z0 + 2.6, ty, 9.0, WARM, "warm", pole=LOG_DARK, pool=17.0)
    for x, z in ((-70.0, 178.0), (-26.0, 174.0), (-4.0, 174.6)):
        _bench(b, x, ty, z, 7.0, 2.2)
    # coin telescopes, looking at the whole derby
    for x in (-18.0, 4.0):
        b.box([x, ty + 2.0, 171.9], [0.9, 4.0, 0.9], STEEL_DARK, material="metal")
        b.box([x, ty + 4.5, 171.6], [2.4, 1.2, 1.8], "#3a8ac8", material="metal")
    # a fire in a barrel and the logs for it
    b.box([-70.6, ty + 1.4, 184.6], [6.0, 2.8, 3.0], LOG, decal="icederby_logs")
    b.box([-70.6, ty + 3.4, 184.6], [4.6, 1.2, 2.6], LOG_LIGHT, decal="icederby_logs")
    b.box([-70.6, ty + 4.2, 184.6], [4.8, 0.4, 2.8], SNOW_HI)
    barrel_spot(b, 10.0, ty, 174.6)
    # crossed skis and snowshoes on the wall over the balcony stair
    for sgn in (-1.0, 1.0):
        b.box([2.0, 16.4, 187.72], [0.8, 9.0, 0.3], (RED if sgn > 0 else YELLOW), r=[0.0, 0.0, sgn * 0.5], collide=False)
    _icicles(b, "x", 180.2, -48.0, -16.0, UP_Y - 0.8, random.Random(12), 3.0)


# ============================================================== Shore Road
def _ribs(b: Area, r: Rect, y: float, colour: str, every: float = 2.0, w: float = 0.5) -> None:
    """Duckboards: planks across a walk, a hand's height proud of it."""
    x0, x1, z0, z1 = r
    if x1 - x0 >= z1 - z0:
        n = int((x1 - x0) / every)
        for i in range(n):
            u = x0 + (i + 0.5) * (x1 - x0) / n
            b.box([u, y + 0.1, (z0 + z1) / 2.0], [w, 0.2, z1 - z0], colour)
    else:
        n = int((z1 - z0) / every)
        for i in range(n):
            u = z0 + (i + 0.5) * (z1 - z0) / n
            b.box([(x0 + x1) / 2.0, y + 0.1, u], [x1 - x0, 0.2, w], colour)


def _heap(b: Area, x: float, z: float, rx: float, rz: float, y: float = 0.0, tiers: int = 2,
          rise: float = 1.2, band: float = 2.0) -> None:
    """A heap of ploughed snow, in steps."""
    fr = (1.0, 0.68, 0.4, 0.22)
    foot = [t for t in (ellipse_rects(x, z, rx * fr[k], rz * fr[k], band) for k in range(tiers)) if t]
    tier_stack(b, foot, y, [rise], [SNOW, SNOW_HI, SNOW, SNOW_HI])


def _pickup(b: Area, x: float, z: float, y: float, along: str, colour: str, front: int = 1,
            snow: bool = True, load: str = "") -> None:
    """A pick-up truck of the county, snow on its roof and bonnet."""
    def bx(u, yy, v, su, sy, sv, c, **kw):
        p, q = [x + front * u, y + yy, z + v], [su, sy, sv]
        if along == "z":
            p, q = [x + v, y + yy, z + front * u], [sv, sy, su]
        return b.box(p, q, c, **kw)
    bx(0.0, 1.0, 0.0, 13.0, 0.8, 4.8, "#1c2030")
    bx(4.6, 2.5, 0.0, 4.6, 2.2, 5.6, colour, material="metal")
    bx(0.4, 3.4, 0.0, 3.8, 4.0, 5.6, colour, material="metal")
    bx(0.45, 4.5, 0.0, 4.1, 1.4, 5.0, "#1c2c44")
    bx(-4.1, 1.9, 0.0, 5.2, 1.0, 5.6, colour, material="metal")
    for v in (-2.5, 2.5):
        bx(-4.1, 3.0, v, 5.2, 1.2, 0.6, colour, material="metal")
        bx(6.95, 2.7, v * 0.72, 0.1, 0.8, 1.0, "#fff2c0", material="neon", collide=False)
        bx(-6.75, 2.0, v * 0.86, 0.1, 0.7, 0.7, "#ff3a2a", material="neon", collide=False)
    bx(-6.4, 3.0, 0.0, 0.6, 1.2, 4.4, colour, material="metal")
    for u in (-4.2, 4.4):
        for v in (-2.6, 2.6):
            bx(u, 1.2, v, 2.4, 2.4, 0.9, BLACK)
            bx(u, 1.2, v * 1.19, 1.0, 1.0, 0.1, "#b8c2d0", collide=False)
    if snow:
        bx(0.4, 5.7, 0.0, 3.6, 0.6, 5.2, SNOW_HI)
        bx(4.7, 3.75, 0.0, 3.8, 0.3, 5.0, SNOW_HI)
    if load == "shack":
        bx(-4.1, 4.4, 0.0, 4.4, 3.6, 4.2, "#e8a03a", decal="icederby_boards")
        bx(-4.1, 6.5, 0.0, 5.0, 0.6, 5.0, SNOW_HI)
    elif load == "snow":
        bx(-4.1, 3.1, 0.0, 4.6, 1.2, 4.3, SNOW_HI)
    elif load == "logs":
        for k in (-1.2, 0.0, 1.2):
            bx(-4.3, 3.0, k, 6.4, 1.1, 1.1, LOG_LIGHT)


def _road(b: Area, rng: random.Random) -> None:
    """Shore Road: ploughed asphalt along the terrace, its signs, the county
    plough where it stopped, a wall of snow at the far end."""
    y = SHORE
    c = _Covers(b, y)
    z0, z1 = ROAD_Z
    # what stands on the terrace beside it
    c.reserve(rect(-138.0, -122.0, 118.0, 130.0))
    x = -258.0
    while x < 112.0:
        c.lay(rect(x + 4.0, x + 10.0, 150.6, 151.4), 0.26, "#e8c84a", collide=False)
        x += 16.0
    c.lay(rect(-268.0, 46.0, z0 + 1.0, z1 - 1.0), 0.2, "#465878", studs=False)
    c.lay(rect(46.0, 116.0, z0 + 1.0, 188.0), 0.2, "#465878", studs=False)
    # the plough's banks along the north side of the road, open at the stairs
    for a, e in ((-268.0, -254.0), (-210.0, -134.0), (-98.0, -62.0), (-34.0, 18.0)):
        u = a
        while u < e - 3.0:
            w = min(rng.choice((7.0, 9.0, 12.0)), e - u)
            hh = rng.choice((1.2, 1.8, 2.0))
            slab(b, rect(u + 0.3, u + w - 0.3, z1 - 0.9, z1 + 2.6), y + hh, hh, SNOW if int(u) % 2 else SNOW_HI, studs=True)
            u += w
    # the end of the road: the hillside came down across it
    for k, w in enumerate((12.0, 9.0, 6.0, 3.5)):
        slab(b, rect(-280.0, -280.0 + w + 4.0, 140.0 + k, 162.0 - k), y + 2.0 * (k + 1), 2.0, SNOW_HI if k % 2 else SNOW, studs=True)
    b.box([-266.6, y + 2.0, 148.0], [0.7, 4.0, 0.7], STEEL_DARK)
    _face(b, -266.2, y + 5.2, 148.0, 5.6, 3.6, "x+", sign_decal("ROAD CLOSED UNTIL MAY", "#ffb02a", BLACK, 1.55), "#ffb02a", d=0.4, collide=True)
    # signs
    for sx, text, bg, fg in ((-226.0, "MOOSE HAVE RIGHT OF WAY", "#ffce3a", BLACK),
                             (-104.0, "HARROW 2 ELSEWHERE 214", GREEN, WHITE),
                             (22.0, "THIN ICE THICK LOCALS", "#ffce3a", BLACK)):
        b.box([sx, y + 2.6, 143.0], [0.6, 5.2, 0.6], STEEL_DARK, material="metal")
        wall_sign(b, sx, y + 6.8, 142.7, 6.6, 3.4, sign_decal(text, bg, fg, 1.94), "z+", bg)
    # the lamps of the road
    for x in (-242.0, -190.0, -122.0, -72.0, -14.0, 34.0, 84.0):
        _lamp(b, x, 142.6, y, 14.0, "#ffd890", "warm", arm="z+", pool=22.0)
    _plough(b, -186.0, 152.0, y + 0.2)


def _plough(b: Area, x: float, z: float, y: float) -> None:
    """The county plough: orange, a blade taller than its driver.  (Its
    beacon turns: a rig.)"""
    c = "#ff8a1e"
    b.box([x, y + 1.6, z], [24.0, 1.4, 6.0], "#1c2030")
    b.box([x - 3.6, y + 5.4, z], [15.0, 6.2, 8.0], c, material="metal")
    b.box([x - 3.6, y + 8.7, z], [13.6, 0.6, 6.8], "#8a96a8")
    b.box([x + 7.0, y + 6.0, z], [5.6, 7.4, 7.4], c, material="metal")
    b.box([x + 7.4, y + 7.6, z], [5.4, 2.4, 6.4], "#1c2c44")
    b.box([x + 7.0, y + 10.0, z], [4.6, 0.6, 6.4], SNOW_HI)
    b.box([x + 11.4, y + 3.8, z], [3.6, 3.0, 7.0], c, material="metal")
    for dx in (-9.0, -4.6, 8.6):
        for dz in (-3.4, 3.4):
            b.box([x + dx, y + 1.9, z + dz], [3.6, 3.8, 1.4], BLACK)
            b.box([x + dx, y + 1.9, z + dz * 1.22], [1.6, 1.6, 0.1], "#b8c2d0", collide=False)
    # the blade, in three curling courses
    for k, (dx, h0, h1) in enumerate(((16.4, 0.2, 2.6), (15.8, 2.6, 4.8), (16.6, 4.8, 6.6))):
        b.box([x + dx, y + (h0 + h1) / 2.0, z], [1.2, h1 - h0, 13.0], YELLOW if k < 2 else "#c84a1e", material="metal")
    b.box([x + 14.2, y + 2.6, z], [2.6, 1.2, 3.0], "#3a4458", material="metal")
    for dz in (-2.3, 2.3):
        _neon(b, [x + 13.26, y + 4.2, z + dz], [0.12, 1.0, 1.2], "#fff2c0")
    wall_sign(b, x - 3.6, y + 6.0, z + 4.35, 11.0, 1.8, sign_decal("COUNTY 7 - ONE LUMP OR TWO", c, BLACK, 6.1), "z+", c)
    b.box([x - 11.6, y + 3.4, z], [1.2, 2.0, 5.0], "#8a96a8", material="metal")
    SPOT["plough"] = [x + 7.0, y + 10.6, z]
    # what it was pushing
    _heap(b, x + 24.0, z + 1.4, 7.0, 6.0, y - 0.2, 3, 1.6)


# ==================================================== the bait and diner
DINER = rect(52.0, 102.0, 204.0, 234.0)


def _diner(b: Area) -> None:
    """Sal's Bait & Diner: one counter, two halves -- worms to the left,
    waffles to the right -- in chrome and neon over the car park."""
    x0, x1, z0, z1 = DINER
    y, t = BENCH, 1.2
    f, h = y + FLOOR, y + 12.6
    n0 = len(b.parts)
    zf, zb, xw, xe = z0 + t / 2.0, z1 - t / 2.0, x0 + t / 2.0, x1 - t / 2.0
    doors = {"z-": (72.0, 82.0), "z+": (60.0, 68.0), "x-": (216.0, 226.0)}
    holed_wall(b, "x", zf, t, x0 + t, x1 - t, y, h, "#e8f0f8",
               holes=[(55.0, 69.0, 13.4, 19.0), (72.0, 82.0, y - 1.0, 19.4), (85.0, 99.0, 13.4, 19.0)])
    holed_wall(b, "x", zb, t, x0 + t, x1 - t, y, h, "#e8f0f8", holes=[(60.0, 68.0, y - 1.0, 18.8), (76.0, 94.0, 15.0, 19.0)])
    holed_wall(b, "z", xw, t, z0, z1, y, h, "#e8f0f8", holes=[(207.0, 213.0, 13.4, 19.0), (216.0, 226.0, y - 1.0, 18.8)])
    holed_wall(b, "z", xe, t, z0, z1, y, h, "#e8f0f8", holes=[(207.0, 217.0, 13.4, 19.0), (221.0, 231.0, 13.4, 19.0)])
    for axis, at, a, c, y0, y1, bars, out in (
            ("x", zf, 55.0, 69.0, 13.4, 19.0, 2, -1.0), ("x", zf, 85.0, 99.0, 13.4, 19.0, 2, -1.0),
            ("x", zb, 76.0, 94.0, 15.0, 19.0, 2, 1.0), ("z", xw, 207.0, 213.0, 13.4, 19.0, 0, -1.0),
            ("z", xe, 207.0, 217.0, 13.4, 19.0, 1, 1.0), ("z", xe, 221.0, 231.0, 13.4, 19.0, 1, 1.0)):
        _glaze(b, axis, at, a, c, y0, y1, t, "#d8323a", "#ffd88a", 0.36, (bars, 0), out)
    _jambs(b, "x", zf, 72.0, 82.0, y, 19.4, t, "#d8323a")
    _jambs(b, "x", zb, 60.0, 68.0, y, 18.8, t, "#d8323a")
    _jambs(b, "z", xw, 216.0, 226.0, y, 18.8, t, "#d8323a")
    # the floor: big checks
    for i in range(5):
        for j in range(3):
            w, d = (x1 - x0 - 2 * t) / 5.0, (z1 - z0 - 2 * t) / 3.0
            _wrap(slab(b, rect(x0 + t + i * w, x0 + t + (i + 1) * w, z0 + t + j * d, z0 + t + (j + 1) * d), f, FLOOR,
                       WHITE, decal="icederby_checks"))
    for r in (rect(72.0, 82.0, z0, z0 + t), rect(60.0, 68.0, z1 - t, z1), rect(x0, x0 + t, 216.0, 226.0)):
        slab(b, r, f, FLOOR, "#b8c2d0", material="metal")
    # chrome and neon round the outside
    for yy, c, m in ((y + 0.9, "#c8d4e2", "metal"), (y + 2.3, "#1fa8a0", ""), (y + 11.4, "#c8d4e2", "metal")):
        for a, e in ((x0, 71.2), (82.8, x1)):
            b.box([(a + e) / 2.0, yy, z0 - 0.12], [e - a, 0.6, 0.24], c, material=m)
        b.box([x1 + 0.12, yy, (z0 + z1) / 2.0], [0.24, 0.6, z1 - z0], c, material=m)
        for a, e in ((z0, 215.2), (226.8, z1)):
            b.box([x0 - 0.12, yy, (a + e) / 2.0], [0.24, 0.6, e - a], c, material=m)
    _neon(b, [77.0, y + 12.2, z0 - 0.16], [50.4, 0.3, 0.3], NEON_PINK)
    for x in (x0 - 0.16, x1 + 0.16):
        _neon(b, [x, y + 12.2, 219.0], [0.3, 0.3, 30.0], NEON_PINK)
    # the roof with its snow, and the sign on it
    slab(b, _grow(DINER, 1.2), h + 0.9, 0.9, "#d8323a")
    slab(b, _grow(DINER, 0.4), h + 1.5, 0.6, SNOW_HI, studs=True)
    ry = h + 1.5
    for x in (58.0, 96.0):
        b.box([x, ry + 4.4, 208.0], [0.9, 8.8, 0.7], STEEL_DARK, material="metal")
    b.box([77.0, ry + 6.0, 208.0], [42.0, 7.4, 1.0], NAVY)
    for yy in (ry + 2.2, ry + 9.8):
        _neon(b, [77.0, yy, 207.44], [41.0, 0.3, 0.14], NEON_CYAN)
    board_letters(b, 77.0, ry + 7.3, 207.5, "SAL'S", 3.6, NAVY, "#ffe08a", facing="z-")
    wall_sign(b, 77.0, ry + 3.9, 207.15, 24.0, 2.8, sign_decal("BAIT & DINER", NAVY, "#ff8ac8", 8.6), "z-", NAVY)
    b.box([86.0, ry + 1.4, 226.0], [6.0, 2.8, 5.0], "#8a96a8", material="metal")
    b.box([70.0, ry + 1.8, 228.0], [2.2, 3.6, 2.2], "#8a96a8", material="metal")
    # --- inside.  the counter down the middle of the back
    b.box([77.0, f + 1.8, 224.0], [34.0, 3.6, 2.6], "#1fa8a0")
    b.box([77.0, f + 3.75, 224.0], [34.8, 0.3, 3.4], "#e8eef6", material="metal")
    for k in range(8):
        x = 62.4 + k * 4.2
        b.box([x, f + 1.0, 220.6], [0.7, 2.0, 0.7], "#c8d4e2", material="metal")
        b.box([x, f + 2.2, 220.6], [1.8, 0.4, 1.8], RED)
    b.box([84.0, f + 1.8, 231.2], [28.0, 3.6, 2.8], "#c8d4e2", material="metal")
    _neon(b, [92.0, f + 3.7, 231.2], [6.0, 0.2, 2.0], "#ff7a2a")
    b.box([81.0, f + 5.2, 231.4], [4.0, 3.2, 2.2], "#e8eef6", material="metal")
    b.box([72.4, f + 4.6, 231.4], [3.0, 2.0, 2.2], "#3a4458", material="metal")
    # the bait half: tanks of minnows, the worm fridge
    for k in range(3):
        x, z = 56.4 + k * 5.2, 207.8
        b.box([x, f + 1.2, z], [4.4, 2.4, 3.0], "#2a3a5c")
        b.box([x, f + 3.6, z], [4.4, 2.4, 3.0], "#5af0ff", material="glass", alpha=0.35)
        _neon(b, [x, f + 5.0, z], [4.4, 0.3, 3.0], "#c8ffff", collide=True)
    b.box([55.0, f + 3.4, 229.6], [3.0, 6.8, 5.0], "#c83a2a")
    _face(b, 56.5, f + 4.2, 229.6, 3.6, 2.0, "x+", sign_decal("WORMS", "#c83a2a", WHITE, 1.8), "#c83a2a")
    # the diner half: two booths and the jukebox
    for x in (87.0, 95.6):
        for dx in (-2.9, 2.9):
            b.box([x + dx, f + 1.0, 208.6], [1.6, 2.0, 5.0], RED)
            b.box([x + dx * 1.32, f + 2.9, 208.6], [0.7, 1.8, 5.0], RED)
        b.box([x, f + 2.5, 208.4], [3.0, 0.3, 4.4], "#e8eef6", material="metal")
        b.box([x, f + 1.2, 208.4], [0.8, 2.4, 0.8], "#c8d4e2", material="metal")
        b.box([x + 0.8, f + 3.0, 207.4], [0.6, 0.8, 0.6], "#d8323a", collide=False)
    b.box([99.2, f + 3.0, 219.0], [2.4, 6.0, 4.0], "#7a2a8a")
    _neon(b, [97.94, f + 4.4, 219.0], [0.12, 1.4, 2.8], "#ffe08a")
    for dz in (-1.8, 1.8):
        _neon(b, [97.94, f + 3.0, 219.0 + dz], [0.12, 5.4, 0.24], NEON_PINK if dz > 0 else NEON_GREEN)
    supply_ammo(b, 97.0, f, 229.4, "x-")
    supply_med(b, 71.4, f, 206.8, "z+")
    strip_light(b, 77.0, 213.0, h, 40.0, "x", "#fff0c8")
    strip_light(b, 77.0, 227.6, h, 40.0, "x", "#fff0c8")
    _glow(b, 77.0, f, 214.0, 44.0, 16.0, "warm")
    # --- the forecourt: a bench, the bins, the neon arrow at the steps
    _bench(b, 60.0, y, 200.6, 7.0, 2.2)
    b.box([94.0, y + 1.8, 200.4], [3.0, 3.6, 3.0], "#2f7a54", material="metal")
    b.box([94.0, y + 3.8, 200.4], [3.2, 0.4, 3.2], SNOW_HI)
    _glow(b, 77.0, y, 198.6, 22.0, 11.0, "pink")
    _lamp(b, 64.0, 195.0, y, 10.0, NEON_PINK, "pink", pool=14.0)
    _lamp(b, 92.0, 195.0, y, 10.0, NEON_CYAN, "cyan", pool=14.0)


def _car_park(b: Area) -> None:
    """The car park under the diner: ploughed bays, trucks that are not going
    anywhere, the steps up, and what the plough did with the snow."""
    y = SHORE + 0.2
    # bay lines
    for x in range(52, 70, 9):
        b.box([float(x), y + 0.04, 180.0], [0.4, 0.08, 14.0], WHITE, collide=False)
    for x in range(92, 112, 9):
        b.box([float(x), y + 0.04, 180.0], [0.4, 0.08, 14.0], WHITE, collide=False)
    _pickup(b, 56.6, 179.6, y, "z", "#3a8ac8", 1, True, "shack")
    _pickup(b, 65.6, 180.4, y, "z", "#d8323a", 1, True)
    _pickup(b, 96.6, 180.0, y, "z", "#e8a03a", 1, True, "logs")
    _pickup(b, 105.6, 179.4, y, "z", "#2f9a5a", 1, True, "snow")
    flight(b, "z", 180.0, BENCH_Z2, 71.0, 87.0, SHORE, BENCH, "#8894ac", fill=SHORE, rise=1.5)
    for x in (70.2, 87.8):
        b.box([x, SHORE + 4.0, 186.4], [1.4, 8.0, 11.2], "#66738e")
        b.box([x, SHORE + 8.2, 186.4], [1.7, 0.4, 11.4], SNOW_HI)
    # the heap in the corner, up which anybody can walk to the bench
    _heap(b, 108.0, 167.0, 6.4, 8.0, SHORE, 3, 1.7)
    b.box([50.0, y + 3.0, 164.0], [0.7, 6.0, 0.7], STEEL_DARK, material="metal")
    wall_sign(b, 50.0, y + 8.0, 163.7, 8.0, 4.0, sign_decal("PARK & FISH 10c A DAY", BLUE, WHITE, 2.0), "z-", BLUE)
    barrel_spot(b, 91.6, y, 190.0)
    _lamp(b, 60.0, 164.0, y, 13.0, "#ffd890", "warm", pool=26.0)
    _lamp(b, 98.0, 164.0, y, 13.0, "#ffd890", "warm", pool=26.0)


# ================================================== the west of the bank
SUGAR = rect(-268.0, -232.0, 188.0, 216.0)


def _sugar_shack(b: Area) -> None:
    """The sugar shack: maple sap boiling in a pan as long as a car, a steam
    vent down the ridge, cordwood to the eaves."""
    x0, x1, z0, z1 = SUGAR
    y, t = BENCH, 1.2
    f, h = y + FLOOR, y + 11.6
    n0 = len(b.parts)
    holed_wall(b, "x", z0 + t / 2.0, t, x0 + t, x1 - t, y, h, "#a8562e",
               holes=[(-255.0, -245.0, y - 1.0, 19.4), (-265.0, -259.0, 14.0, 18.4), (-241.0, -235.0, 14.0, 18.4)])
    holed_wall(b, "x", z1 - t / 2.0, t, x0 + t, x1 - t, y, h, "#a8562e", holes=[(-256.0, -244.0, 14.0, 18.4)])
    holed_wall(b, "z", x0 + t / 2.0, t, z0, z1, y, h, "#a8562e", holes=[(198.0, 206.0, 14.0, 18.4)])
    holed_wall(b, "z", x1 - t / 2.0, t, z0, z1, y, h, "#a8562e", holes=[(199.0, 208.0, y - 1.0, 19.0)])
    _clad(b, n0, "icederby_boards")
    for axis, at, a, c, bars, out in (("x", z0 + t / 2.0, -265.0, -259.0, 1, -1.0), ("x", z0 + t / 2.0, -241.0, -235.0, 1, -1.0),
                                      ("x", z1 - t / 2.0, -256.0, -244.0, 2, 1.0), ("z", x0 + t / 2.0, 198.0, 206.0, 1, -1.0)):
        _glaze(b, axis, at, a, c, 14.0, 18.4, t, CREAM, "#ffb850", 0.42, (bars, 1), out)
    _jambs(b, "x", z0 + t / 2.0, -255.0, -245.0, y, 19.4, t, CREAM)
    _jambs(b, "z", x1 - t / 2.0, 199.0, 208.0, y, 19.0, t, CREAM)
    slab(b, rect(x0 + t, x1 - t, z0 + t, z1 - t), f, FLOOR, WOOD, studs=True)
    slab(b, rect(-255.0, -245.0, z0, z0 + t), f, FLOOR, WOOD_DARK)
    slab(b, rect(x1 - t, x1, 199.0, 208.0), f, FLOOR, WOOD_DARK)
    slab(b, _grow(SUGAR, 1.2), h + 0.8, 0.8, LOG_DARK)
    ridge = _snow_gable(b, SUGAR, h + 0.8, "x", 5, 1.7, "#5a3a2a", 1.2)
    # the steam vent along the ridge (it steams: a rig)
    b.box([-250.0, ridge + 1.2, 202.0], [18.0, 2.4, 3.4], "#a8562e", decal="icederby_boards")
    b.box([-250.0, ridge + 2.8, 202.0], [20.0, 0.8, 5.0], SNOW_HI)
    _icicles(b, "x", z0 - 1.0, x0, x1, h, random.Random(21), 2.8)
    wall_sign(b, -250.0, 20.6, z0 - 0.35, 14.0, 1.8, sign_decal("SUGAR SHACK", CREAM, "#7a2a1a", 7.8), "z-", CREAM)
    # the evaporator: firebox, pan, the sap going round it
    b.box([-250.0, f + 1.4, 204.0], [16.0, 2.8, 6.0], "#3a4458", material="metal")
    b.box([-250.0, f + 3.1, 204.0], [16.4, 0.6, 6.4], "#c8d4e2", material="metal")
    _neon(b, [-250.0, f + 3.45, 204.0], [15.4, 0.12, 5.4], "#ffa030")
    for dx in (-4.0, 0.0, 4.0):
        b.box([-250.0 + dx, f + 3.6, 204.0], [0.3, 0.4, 5.4], "#c8d4e2", material="metal")
    _neon(b, [-250.0, f + 1.4, 200.94], [4.0, 1.4, 0.14], "#ff6a2a")
    b.box([-257.0, f + 7.0, 204.0], [1.8, 7.4, 1.8], "#3a4458", material="metal")
    _glow(b, -250.0, f, 197.0, 16.0, 11.0, "red")
    # jugs of it, and the wood
    for k in range(6):
        b.box([-264.6, f + 0.9 + (k // 3) * 1.8, 192.4 + (k % 3) * 1.9], [1.6, 1.7, 1.6], ("#c8762a", "#b8621e")[k % 2])
    _table(b, -238.6, f, 212.0, 8.0, 3.0)
    for k in range(4):
        b.box([-241.4 + k * 1.9, f + 3.5, 212.0], [1.0, 1.4, 1.0], "#c8762a")
    supply_med(b, -263.6, f, 212.8, "z-")
    supply_ammo(b, -237.4, f, 193.4, "z+")
    for k in range(2):
        _wrap(b.box([-229.4, y + 1.2 + k * 2.3, 193.0], [3.6, 2.3, 8.0 - k * 1.6], LOG_LIGHT, decal="icederby_logends"))
    b.box([-229.4, y + 4.9, 193.0], [4.0, 0.5, 7.0], SNOW_HI)
    barrel_spot(b, -228.0, y, 212.0)
    _lamp(b, -258.0, 183.0, y, 10.0, WARM, "warm", pool=18.0)


def _marina(b: Area) -> None:
    """Harrow Marine's winter yard, by the ice road: hulls on stands under
    shrink-wrap, a travel hoist, a shed with an outboard for sale."""
    y = SHORE
    # two hulls on their stands, wrapped in blue and in white
    for x, z, c, w in ((-250.0, 128.0, "#3a8ad8", 24.0), (-216.0, 129.0, "#e8f0fa", 22.0)):
        for dx in (-w / 2.0 + 3.0, w / 2.0 - 3.0):
            for dz in (-2.6, 2.6):
                b.box([x + dx, y + 1.6, z + dz], [0.8, 3.2, 0.8], "#d8502e", material="metal")
            b.box([x + dx, y + 3.3, z], [1.2, 0.4, 6.4], WOOD_DARK)
        b.box([x, y + 4.4, z], [w - 4.0, 1.8, 5.0], "#a82c24")
        b.box([x, y + 6.4, z], [w, 2.2, 8.0], WHITE)
        b.box([x - w / 2.0 - 1.0, y + 6.6, z], [2.0, 1.8, 5.0], WHITE)
        b.box([x, y + 8.4, z], [w - 1.0, 1.8, 7.0], c)
        b.box([x + 1.0, y + 9.9, z], [w - 6.0, 1.2, 4.4], c)
        b.box([x + 1.0, y + 10.7, z], [w - 7.0, 0.4, 3.6], SNOW_HI)
    # the hoist, blue, astride an empty bay
    for dx in (-7.0, 7.0):
        for dz in (-6.0, 6.0):
            b.box([-186.0 + dx, y + 7.0, 128.0 + dz], [1.4, 14.0, 1.4], BLUE, material="metal")
            b.box([-186.0 + dx, y + 0.9, 128.0 + dz], [2.6, 1.8, 1.8], BLACK)
        b.box([-186.0 + dx, y + 14.4, 128.0], [1.6, 1.4, 14.0], BLUE, material="metal")
    b.box([-186.0, y + 14.4, 134.0], [12.4, 1.2, 1.2], BLUE, material="metal")
    for dz in (-3.4, 3.4):
        b.box([-186.0, y + 13.5, 128.0 + dz], [12.4, 0.5, 1.2], YELLOW)
    # the shed
    r = rect(-138.0, -122.0, 118.0, 130.0)
    n0 = len(b.parts)
    slab(b, r, y + 9.0, 9.0, "#1fa8a0")
    _clad(b, n0, "icederby_boards")
    slab(b, _grow(r, 0.8), y + 9.7, 0.7, "#5a3a2a")
    slab(b, _grow(r, 0.3), y + 10.4, 0.7, SNOW_HI, studs=True)
    _face(b, -130.0, y + 4.2, 130.0, 9.0, 4.4, "z+", "icederby_hatch", "#ffcf7a", material="neon")
    b.box([-130.0, y + 1.7, 130.6], [10.0, 0.4, 1.4], WOOD_LIGHT)
    wall_sign(b, -130.0, y + 7.8, 130.4, 12.0, 1.8, sign_decal("HARROW MARINE", "#123c38", "#8affd8", 6.6), "z+", "#123c38")
    wall_sign(b, -130.0, y + 5.0, 117.6, 11.0, 3.0, sign_decal("BOATS FOR SALE (SOME SWIM)", WHITE, BLUE, 3.7), "z-", WHITE)
    for k in range(2):
        b.box([-119.6, y + 1.6, 121.0 + k * 5.0], [2.6, 3.2, 3.6], ("#2a3a5c", "#d8323a")[k], material="metal")
        b.box([-119.6, y + 3.4, 121.0 + k * 5.0], [2.2, 0.4, 3.2], SNOW_HI)
    barrel_spot(b, -166.0, y, 122.0)


def _woods(b: Area, rng: random.Random) -> None:
    """The pines on the bank and up the terraces behind it, with a camp in a
    clearing and the back path along the top."""
    keep = [rect(-88.0, 24.0, 180.0, 246.0), rect(44.0, 118.0, 160.0, 246.0), rect(-276.0, -222.0, 176.0, 222.0),
            rect(-212.0, -160.0, 178.0, 236.0), rect(-140.0, -94.0, 156.0, 182.0)]
    k = 0
    for x0, x1, z0, z1, y, n in ((-276.0, 112.0, 252.5, 260.0, 16.0, 26), (-276.0, 112.0, 273.5, 277.5, 22.0, 24)):
        for i in range(n):
            x = x0 + (i + 0.5) * (x1 - x0) / n + rng.uniform(-4.0, 4.0)
            z = rng.uniform(z0, z1)
            if y == 16.0 and any(r[0] < x < r[1] for r in (rect(-50.0, -14.0, 0.0, 1.0), rect(-196.0, -172.0, 0.0, 1.0))):
                continue
            _pine(b, round(x, 1), round(z, 1), y, round(rng.uniform(1.0, 1.7), 2), k)
            k += 1
    for x, z, s in ((-150.0, 178.0, 1.3), (-146.0, 196.0, 1.6), (-122.0, 190.0, 1.2), (-100.0, 194.0, 1.5), (-94.0, 178.0, 1.1),
                    (-152.0, 216.0, 1.4), (-128.0, 214.0, 1.7), (-106.0, 222.0, 1.3), (-220.0, 224.0, 1.4), (-214.0, 182.0, 1.2),
                    (32.0, 224.0, 1.4), (36.0, 184.0, 1.1), (28.0, 206.0, 1.0), (-266.0, 176.0, 1.3), (-226.0, 178.0, 1.0),
                    (108.0, 226.0, 1.3), (111.0, 206.0, 1.0), (-92.0, 236.0, 1.4), (-160.0, 236.0, 1.2)):
        _pine(b, x, z, BENCH, s, k)
        k += 1
    for x, s in ((-168.0, 1.2), (-108.0, 1.4), (-84.0, 1.1), (62.0, 1.0)):
        _pine(b, x, 122.0 if x < 0 else 126.0, SHORE, s, k)
        k += 1
    # the camp: a ring of logs, a fire, a tent, a guitar nobody took
    cx, cz, y = -186.0, 206.0, BENCH
    for dx, dz, w, d in ((-8.0, 0.0, 2.0, 9.0), (8.0, 0.0, 2.0, 9.0), (0.0, 8.0, 9.0, 2.0)):
        b.box([cx + dx, y + 0.9, cz + dz], [w, 1.8, d], LOG)
        b.box([cx + dx, y + 1.9, cz + dz], [w - 0.4, 0.2, d - 0.4], LOG_LIGHT)
    for k2 in range(8):
        a = k2 / 8.0 * math.tau
        b.box([cx + math.cos(a) * 2.8, y + 0.5, cz + math.sin(a) * 2.8], [1.4, 1.0, 1.4], ROCK if k2 % 2 else ROCK_DARK)
    b.box([cx, y + 0.4, cz], [3.0, 0.8, 0.9], LOG_DARK)
    b.box([cx, y + 0.9, cz], [0.9, 0.7, 3.0], LOG_DARK)
    _glow(b, cx, y, cz, 26.0, 26.0, "warm")
    for i in range(5):
        w = 12.0 - i * 2.3
        b.box([cx + 2.0, y + 0.9 + i * 1.8, cz + 20.0], [w, 1.8, 12.0], ("#ff8a2a", "#ffb03a")[i % 2])
    b.box([cx + 2.0, y + 2.6, cz + 13.9], [3.6, 5.2, 0.24], "#5a2a10")
    # the snowman who runs the place
    _snowman(b, -160.0, BENCH, 186.0, "z-", RED)


def _snowman(b: Area, x: float, y: float, z: float, facing: str, scarf: str = RED, s: float = 1.0) -> None:
    """A snowman, in blocks: two coals, a carrot, a scarf and a bucket."""
    ox, oz = OUT[facing]
    b.box([x, y + 1.5 * s, z], [4.2 * s, 3.0 * s, 4.2 * s], SNOW_HI)
    b.box([x, y + 4.1 * s, z], [3.0 * s, 2.2 * s, 3.0 * s], SNOW)
    b.box([x, y + 5.4 * s, z], [3.2 * s, 0.5 * s, 3.2 * s], scarf)
    b.box([x, y + 6.6 * s, z], [2.2 * s, 2.0 * s, 2.2 * s], SNOW_HI)
    for k in (-0.5, 0.5):
        b.box([x + ox * 1.12 * s + (k * s if oz else 0.0), y + 7.0 * s, z + oz * 1.12 * s + (k * s if ox else 0.0)],
              [0.3 * s, 0.3 * s, 0.3 * s], BLACK)
    b.box([x + ox * 1.6 * s, y + 6.5 * s, z + oz * 1.6 * s], [(1.2 if ox else 0.3) * s, 0.3 * s, (1.2 if oz else 0.3) * s], ORANGE)
    b.box([x, y + 8.2 * s, z], [1.9 * s, 1.3 * s, 1.9 * s], "#3a8ac8", material="metal")


# =========================================================== Harrow-on-Ice
SPOT: Dict[str, List] = {}                         # where the one-off rigs go
STEAM: List[Tuple[float, float, float]] = []       # stovepipes that smoke
FIRES: List[Tuple[float, float, float]] = []       # open flames
STRINGS: List[Tuple[float, float, float]] = []     # strings of bulbs, end after end
FLAGS: List[Tuple[float, float, float]] = []       # mastheads with a pennant on them

SHUT = 8.5                # a shanty's door: how high its head is over the floor


def _shack(b: Area, s: Surfaces, r: Rect, colour: str, h: float = 10.8, y: float = 0.9, t: float = 0.8,
           trim: str = WHITE, clad: str = "icederby_boards", floor: str = WOOD,
           doors: Optional[Dict[str, Sequence[Tuple[float, float]]]] = None,
           windows: Optional[Dict[str, Sequence[Tuple[float, ...]]]] = None,
           roof: str = "x", tiers: int = 4, rise: float = 1.3, under: str = "#5a3a2a", eave: float = 0.9,
           light: str = "#ffd890", pane: str = "#ffa648", pipe: Optional[Tuple[float, float]] = None,
           steps: bool = True, floor_holes: Sequence[Rect] = (), glass: str = "") -> Tuple[float, float]:
    """A shanty on the sledge it was dragged out on: floor, four walls with
    framed doors and lit windows, a snowed-up roof ("x"/"z": pitched along
    that; "flat"; "": none), a strip light and, at ``pipe``, a stove's pipe.
    Doors are ``(from, to)`` along their wall, windows ``(from, to[, sill,
    lintel])``.  Returns the heights of its floor and of its ceiling."""
    x0, x1, z0, z1 = r
    s.reserve(_grow(r, 2.2))
    doors, windows = doors or {}, windows or {}
    head, top = y + SHUT, y + h
    base = min(0.5, y)
    plate(b, carve(_grow(r, -0.4), floor_holes), base, base, LOG_DARK)
    if y > base:
        plate(b, carve(rect(x0 + t, x1 - t, z0 + t, z1 - t), floor_holes), y, y - base, floor, studs=True)
    for side in ("x-", "x+", "z-", "z+"):
        axis = "z" if side[0] == "x" else "x"
        at = {"x-": x0 + t / 2.0, "x+": x1 - t / 2.0, "z-": z0 + t / 2.0, "z+": z1 - t / 2.0}[side]
        out = 1.0 if side[1] == "+" else -1.0
        lo, hi = (z0, z1) if axis == "z" else (x0 + t, x1 - t)
        ways = list(doors.get(side, ()))
        panes = [(w[0], w[1], w[2] if len(w) > 2 else y + 3.2, w[3] if len(w) > 3 else y + 7.4)
                 for w in windows.get(side, ())]
        n0 = len(b.parts)
        holed_wall(b, axis, at, t, lo, hi, base, top, colour,
                   holes=[(a, c, y - 1.5, head) for a, c in ways] + panes)
        if clad:
            _clad(b, n0, clad)
        for a, c in ways:
            _jambs(b, axis, at, a, c, base, head, t, trim, 0.5)
            q = (a, c, at - t / 2.0, at + t / 2.0) if axis == "x" else (at - t / 2.0, at + t / 2.0, a, c)
            if y > base:
                slab(b, q, y, y - base, WOOD_DARK)
            if steps and y > 0.6:
                e0, e1 = sorted((at + out * t / 2.0, at + out * (t / 2.0 + 1.7)))
                q = (a, c, e0, e1) if axis == "x" else (e0, e1, a, c)
                slab(b, q, y * 0.5, y * 0.5, WOOD_LIGHT)
        for a, c, y0, y1 in panes:
            _glaze(b, axis, at, a, c, y0, y1, t, trim, pane, 0.9 if glass else 0.4, (1 if c - a > 3.4 else 0, 0), out, glass)
    if roof:
        slab(b, _grow(r, eave), top + 0.6, 0.6, under)
        if roof == "flat":
            slab(b, _grow(r, eave - 0.3), top + 1.2, 0.6, SNOW_HI, studs=True)
            crown = top + 1.2
        else:
            crown = _snow_gable(b, r, top + 0.6, roof, tiers, rise, under, eave)
        if pipe:
            px, pz = pipe
            b.box([px, (top + 0.3 + crown + 3.4) / 2.0, pz], [1.0, crown + 3.1 - top, 1.0], "#3a4458", material="metal")
            b.box([px, crown + 3.7, pz], [1.7, 0.6, 1.7], "#3a4458", material="metal")
            STEAM.append((px, crown + 4.2, pz))
    w, d = x1 - x0, z1 - z0
    if light:
        strip_light(b, (x0 + x1) / 2.0, (z0 + z1) / 2.0, top, max(w, d) * 0.55, "x" if w >= d else "z", light, 1.2)
    return y, top


def _plinth_sign(b: Area, x: float, y: float, z: float, text: str, facing: str, w: float, h: float = 1.8,
                 bg: str = RED, fg: str = WHITE, lit: bool = False) -> None:
    """A shop's name over its door -- with a tube of neon under it."""
    wall_sign(b, x, y, z, w, h, sign_decal(text, bg, fg, w / h), facing, bg)
    if lit:
        ox, oz = OUT[facing]
        _neon(b, [x + ox * 0.2, y - h / 2.0 - 0.2, z + oz * 0.2], [w if oz else 0.3, 0.3, 0.3 if oz else w], fg)


def _streets(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The streets: packed snow, the ploughed-up banks beside them with gaps
    at every door, lamps, the names of them, one traffic light."""
    s.lay(PERCH, 0.3, PACKED, studs=True)
    s.lay(AUGER, 0.3, PACKED, studs=True)
    s.lay(SMELT, 0.3, PACKED, studs=True)
    s.lay(TIPUP, 0.3, PACKED, studs=True)
    s.lay(HOOK, 0.3, PACKED, studs=True)
    s.lay(SINKER, 0.3, PACKED, studs=True)
    s.lay(rect(-262.0, -238.0, -24.0, 4.0), 0.3, PACKED, studs=True)
    for x in range(-230, -60, 28):
        _flat(b, float(x), 0.3, -10.0, 24.0, 12.0, "icederby_tracks")
    for z in (-68.0, -34.0, 30.0, 78.0):
        b.box([-150.0, 0.36, z], [24.0, 12.0, 0.04], "#ffffff", r=[-math.pi / 2.0, 0.0, math.pi / 2.0],
              decal="icederby_tracks", collide=False, alpha=-1.0)
    # lamps down Perch Avenue and the lanes
    for k, x in enumerate((-224.0, -198.0, -166.0, -132.0, -104.0, -60.0)):
        _lamp(b, x, -18.6 if k % 2 else -1.4, 0.0, 12.0, WARM, "warm", arm="z+" if k % 2 else "z-", pool=20.0)
    for k, x in enumerate((-236.0, -186.0, -150.0, -92.0)):
        _lamp(b, x, 50.6 if k % 2 else 63.4, 0.0, 11.0, NEON_PINK if k % 2 else WARM, "pink" if k % 2 else "warm",
              arm="z+" if k % 2 else "z-", pool=17.0)
    for k, x in enumerate((-212.0, -158.4, -118.0, -78.0)):
        _lamp(b, x, -46.8, 0.0, 11.0, WARM if k % 2 else NEON_CYAN, "warm" if k % 2 else "cyan", arm="z-", pool=17.0)
    for x, z in ((-224.0, -1.4), (-198.0, -18.6), (-166.0, -1.4), (-132.0, -18.6), (-104.0, -1.4), (-60.0, -18.6), (-236.0, 63.4),
                 (-186.0, 50.6), (-150.0, 63.4), (-92.0, 50.6), (-212.0, -46.8), (-158.4, -46.8), (-118.0, -46.8), (-78.0, -46.8)):
        s.reserve(rect(x - 1.1, x + 1.1, z - 1.1, z + 1.1))
    for x, z, name, side, c in ((-141.6, -1.6, "PERCH AVE", "z-", GREEN), (-158.6, 20.6, "AUGER ST", "x+", GREEN),
                                (-218.0, 50.0, "SMELT LANE", "z+", GREEN), (-141.0, -59.6, "TIP-UP LANE", "z+", GREEN),
                                (-206.4, 24.0, "HOOK ST", "x-", GREEN), (-105.6, 46.0, "SINKER ALLEY", "x-", GREEN)):
        _flag_sign(b, x, z, name, side, c)
    # the arch at the town's edge
    for z in (-20.4, 0.4):
        b.box([-45.0, 7.0, z], [2.2, 14.0, 2.2], "#2a4a9a", decal="icederby_boards")
        b.box([-45.0, 14.6, z], [2.8, 1.2, 2.8], SNOW_HI)
    b.box([-45.0, 15.6, -10.0], [1.6, 5.2, 22.4], "#2a4a9a")
    b.box([-45.0, 18.4, -10.0], [2.2, 0.5, 23.6], SNOW_HI)
    for face, off in (("x+", 0.86), ("x-", -0.86)):
        _face(b, -45.0 + off - (0.06 if off > 0 else -0.06), 16.6, -10.0, 21.0, 2.4, face,
              sign_decal("HARROW-ON-ICE", "#2a4a9a", "#ffe08a", 8.7), "#2a4a9a")
        _face(b, -45.0 + off - (0.06 if off > 0 else -0.06), 14.2, -10.0, 21.0, 1.5, face,
              sign_decal("POP. 214  ELEV. 0  DEPTH 26", "#2a4a9a", "#cfe6ff", 14.0), "#2a4a9a")
    # a speed limit, in knots
    b.box([-52.0, 3.6, 1.6], [0.6, 7.2, 0.6], STEEL_DARK, material="metal")
    wall_sign(b, -52.0, 9.0, 1.2, 3.6, 4.4, sign_decal("LIMIT 5 KNOTS", WHITE, BLACK, 0.8), "x+", WHITE)
    # the snow thrown up beside the streets
    def bank(axis: str, at: float, lo: float, hi: float, gaps: Sequence[Tuple[float, float]]) -> None:
        u = lo
        k = 0
        while u < hi - 3.0:
            w = min(rng.choice((6.0, 8.0, 11.0)), hi - u)
            hh = rng.choice((1.0, 1.5, 1.9))
            d = rng.choice((2.4, 3.0, 3.4))
            if not any(a - 0.4 < u + w and c + 0.4 > u for a, c in gaps):
                q = rect(u + 0.2, u + w - 0.2, at - d / 2.0, at + d / 2.0) if axis == "x" else \
                    rect(at - d / 2.0, at + d / 2.0, u + 0.2, u + w - 0.2)
                if not _hits(q, s.laid):
                    slab(b, q, hh, hh, SNOW if k % 2 else SNOW_HI, studs=True)
                    s.reserve(q)
            u += w
            k += 1
    bank("x", -19.0, -238.0, -48.0, [(-236.0, -228.0), (-216.0, -206.0), (-172.0, -142.0), (-126.0, -112.0), (-100.0, -84.0)])
    bank("x", -1.0, -228.0, -48.0, [(-216.0, -156.0), (-144.0, -120.0), (-120.0, -104.0), (-90.0, -76.0)])
    bank("x", 64.2, -246.0, -60.0, [(-240.0, -226.0), (-212.0, -188.0), (-178.0, -140.0), (-136.0, -124.0), (-112.0, -100.0), (-84.0, -64.0)])
    bank("x", 50.0, -240.0, -60.0, [(-220.0, -204.0), (-196.0, -140.0), (-120.0, -104.0), (-94.0, -82.0)])
    bank("x", -59.8, -246.0, -60.0, [(-240.0, -224.0), (-210.0, -192.0), (-186.0, -140.0), (-140.0, -120.0), (-112.0, -96.0)])
    bank("x", -46.2, -240.0, -60.0, [(-256.0, -204.0), (-160.0, -140.0), (-104.0, -98.0)])
    bank("z", -159.0, -78.0, 94.0, [(-60.0, -44.0), (-22.0, 24.0), (38.0, 70.0)])
    bank("z", -141.4, -78.0, 94.0, [(-62.0, -44.0), (-20.0, 4.0), (48.0, 66.0)])


# ---------------------------------------------------------------- the bar
def _bar(b: Area, s: Surfaces) -> None:
    """THE ICE HOLE: the town's bar and the head of the west stair -- the
    counter, the famous hole with its stools round it, a jukebox, a dart
    board nobody has hit -- and a terrace on its roof, stair up the side."""
    x0, x1, z0, z1 = BAR
    y, top = _shack(b, s, BAR, "#3a5a9a", h=12.4, y=FLOOR, t=1.0, trim="#ffb84a", roof="", light="", steps=False,
                    doors={"z-": [(-90.0, -80.0)], "x+": [(29.8, 37.8)], "z+": [(-94.0, -86.0)]},
                    windows={"z-": [(-96.0, -92.0), (-76.0, -65.0)], "x-": [(8.0, 14.0), (22.0, 30.0)],
                             "x+": [(5.0, 11.0), (15.0, 24.0)], "z+": [(-82.0, -70.0)]},
                    floor_holes=[_grow(WOPEN, 0.0)])
    plate(b, carve(rect(x0 + 1.0, x1 - 1.0, z0 + 1.0, z1 - 1.0), [WOPEN]), y + 0.02, 0.06, WOOD, studs=True)
    # the roof terrace
    roof = top + 1.0
    slab(b, _grow(BAR, 0.8), roof - 0.4, 0.6, "#2a3a6a")
    slab(b, _grow(BAR, 0.6), roof, 0.4, DECK, studs=True)
    r = _grow(BAR, 0.6)
    _rail(b, rect(r[0], r[1], r[2], r[2] + 0.8), roof, "#3a5a9a", SNOW_HI, 2.8)
    _rail(b, rect(r[0], r[1], r[3] - 0.8, r[3]), roof, "#3a5a9a", SNOW_HI, 2.8)
    _rail(b, rect(r[1] - 0.8, r[1], r[2] + 0.8, r[3] - 0.8), roof, "#3a5a9a", SNOW_HI, 2.8)
    _rail(b, rect(r[0], r[0] + 0.8, 13.0, r[3] - 0.8), roof, "#3a5a9a", SNOW_HI, 2.8)
    slab(b, rect(-105.2, r[0], 6.0, 12.4), roof, roof, "#2a3a6a")
    _rail(b, rect(-105.2, r[0], 5.2, 6.0), roof, "#3a5a9a", SNOW_HI, 2.8)
    flight(b, "z", 37.0, 12.4, -105.2, r[0], 0.0, roof, WOOD_DARK, fill=0.0, rise=1.6)
    s.reserve(rect(-106.4, r[0], 4.6, 39.0))
    for x, z in ((-90.0, 14.0), (-74.0, 30.0)):
        _table(b, x, roof, z, 4.4, 4.4, 2.6)
        for dx in (-3.8, 3.8):
            _bench(b, x + dx, roof, z, 1.6, 4.0)
    b.box([-80.0, roof + 1.3, 22.0], [8.0, 2.6, 3.0], LOG, decal="icederby_boards")
    supply_ammo(b, -68.0, roof, 10.0, "x-")
    barrel_spot(b, -94.0, roof, 35.0)
    # the sign, on the edge of the roof, seen from the rink
    for z in (9.0, 33.0):
        b.box([-62.6, roof + 5.0, z], [0.9, 10.0, 0.9], STEEL_DARK, material="metal")
    b.box([-62.0, roof + 7.6, 21.0], [0.9, 6.6, 27.0], NAVY)
    board_letters(b, -61.5, roof + 8.0, 21.0, "THE ICE HOLE", 2.7, NAVY, "#ffe08a", facing="x+")
    _face(b, -61.52, roof + 5.5, 21.0, 24.0, 1.5, "x+", sign_decal("COLD DRINKS, COLDER WELCOME", NAVY, NEON_PINK, 16.0), NAVY)
    _plinth_sign(b, -85.0, 11.0, z0 - 0.36, "THE ICE HOLE", "z-", 13.0, 2.0, NAVY, "#6af0ff", True)
    # --- inside: the counter down the west side
    b.box([-90.0, y + 1.9, 18.0], [2.2, 3.8, 21.0], "#7a3a1e", decal="icederby_boards")
    b.box([-90.0, y + 4.0, 18.0], [3.2, 0.4, 21.8], "#c8783a")
    b.box([-96.2, y + 3.4, 18.0], [1.4, 6.8, 20.0], WOOD_DARK)
    _face(b, -95.5, y + 5.0, 13.0, 9.0, 4.6, "x+", "icederby_hatch", "#ffcf7a", material="neon")
    _face(b, -95.5, y + 5.0, 23.0, 9.0, 4.6, "x+", "icederby_hatch", "#ffcf7a", material="neon")
    for k in range(5):
        b.box([-86.8, y + 1.1, 10.0 + k * 4.0], [1.5, 2.2, 1.5], RED)
    # the hole: a ring of ice let into the floor by the front window
    _neon(b, [-81.0, y + 0.1, 20.0 - 14.0], [2.8, 0.14, 2.8], WATER_LIT)
    for dx, dz, w, d in ((-1.9, 0.0, 1.0, 4.8), (1.9, 0.0, 1.0, 4.8), (0.0, -1.9, 2.8, 1.0), (0.0, 1.9, 2.8, 1.0)):
        b.box([-81.0 + dx, y + 0.5, 6.0 + dz], [w, 1.0, d], PALACE_HI)
    # the rail round the stair, and what it says over it
    _rail(b, rect(-76.8, -76.0, 11.2, 28.0), y, "#7a3a1e", "#c8783a", 3.4)
    _rail(b, rect(-76.0, -65.2, 11.2, 12.0), y, "#7a3a1e", "#c8783a", 3.4)
    _rail(b, rect(-66.0, -65.2, 12.0, 28.0), y, "#7a3a1e", "#c8783a", 3.4)
    b.box([-71.0, top - 1.2, 28.4], [11.4, 2.4, 0.6], "#7a3a1e")
    _face(b, -71.0, top - 1.2, 28.7, 10.0, 1.6, "z+", sign_decal("CELLAR & AQUASCOPE", "#7a3a1e", "#ffe08a", 6.2), "#7a3a1e")
    # tables by the back, the jukebox, a moose with a cold
    _table(b, -82.0, y, 34.0, 3.4, 3.4, 2.8)
    for dz in (-3.0, 3.0):
        b.box([-82.0, y + 0.9, 34.0 + dz * 0.98], [1.8, 1.8, 1.4], "#7a3a1e")
    b.box([-64.6, y + 3.0, 7.0 + 0.0], [2.4, 6.0, 4.0], "#c83a7a")
    _neon(b, [-65.86, y + 4.4, 7.0], [0.12, 1.6, 2.8], "#ffe08a")
    for dz in (-1.7, 1.7):
        _neon(b, [-65.86, y + 2.8, 7.0 + dz], [0.12, 5.0, 0.24], NEON_CYAN)
    supply_med(b, -78.0, y, 37.6, "z-")
    for zz in (10.0, 33.0):
        strip_light(b, -80.0, zz, top, 24.0, "x", "#ffd070", 1.2)
    _glow(b, -84.0, y + 0.05, 20.0, 18.0, 34.0, "warm")
    # outside: stacked crates of empties, the privies behind
    for k, c in enumerate((GREEN, "#c8783a", BLUE)):
        b.box([-60.4, 1.1 + (k // 2) * 2.2, 5.0 + (k % 2) * 3.2], [2.8, 2.2, 2.8], c, studs=True)
    for k in range(3):
        x = -98.0 + k * 6.6
        b.box([x, 0.3, 46.0], [4.4, 0.6, 5.4], LOG_DARK)
        _wrap(b.box([x, 4.6, 46.0], [4.0, 8.0, 4.0], ("#2fae66", "#e8a03a", "#c83a7a")[k], decal="icederby_boards"))
        b.box([x, 8.9, 46.0], [4.8, 0.6, 4.8], "#5a3a2a")
        b.box([x, 9.5, 46.0], [4.2, 0.6, 4.2], SNOW_HI)
        b.box([x, 4.2, 48.1], [2.8, 6.4, 0.24], CREAM)
        _neon(b, [x, 6.3, 48.26], [0.9, 0.9, 0.1], "#ffd070")
        s.reserve(rect(x - 2.6, x + 2.6, 43.0, 49.0))


# ----------------------------------------------------------- the casino
def _casino(b: Area, s: Surfaces) -> None:
    """THE GOLDEN MINNOW: eight fruit machines, one wheel, a cage for the
    money -- and on the roof the minnow, in gold, twice as long as a truck
    (it swims: a rig)."""
    x0, x1, z0, z1 = CASINO
    y, top = _shack(b, s, CASINO, "#4a2a7a", h=11.4, trim="#ffce3a", floor="#7a1e3a", roof="flat", under="#ffce3a",
                    pane="#ff9a3a", light="#ffe0a0",
                    doors={"z-": [(-136.0, -126.0)], "x+": [(17.0, 25.0)]},
                    windows={"x-": [(5.0, 11.0), (17.0, 23.0)], "x+": [(4.0, 11.0)]})
    roof = top + 1.2
    _plinth_sign(b, -131.0, 11.2, z0 - 0.36, "THE GOLDEN MINNOW", "z-", 18.0, 2.0, "#20103a", "#ffd84a", True)
    for x in (-139.0, -123.0):
        b.box([x, roof + 2.4, 6.0], [0.9, 4.8, 0.9], STEEL_DARK, material="metal")
    b.box([-131.0, roof + 4.6, 6.0], [18.0, 0.8, 1.2], STEEL_DARK, material="metal")
    SPOT["minnow"] = [-131.0, roof + 9.4, 6.0]
    # bulbs round the door
    for k in range(6):
        for x in (-137.2, -124.8):
            _neon(b, [x, y + 1.0 + k * 1.6, z0 - 0.3], [0.6, 0.6, 0.6], "#ffe08a" if k % 2 else "#ff9a3a")
    # fruit machines down the west wall and across the back
    for k in range(4):
        _slot(b, -139.4, y, 13.0 + k * 3.6 - 0.2, "x+", (RED, TEAL, ORANGE, BLUE)[k])
    for k in range(3):
        _slot(b, -135.4 + k * 3.8, y, 25.4, "z-", (PURPLE, GREEN, PINK)[k])
    # the wheel
    b.box([-129.0, y + 1.4, 13.0], [4.4, 2.8, 8.6], "#5a2a1a")
    _wrap(b.box([-129.0, y + 2.95, 13.0], [5.0, 0.3, 9.2], WHITE, decal="icederby_felt"))
    b.box([-129.0, y + 3.3, 15.8], [3.0, 0.4, 3.0], "#7a3a1e")
    _neon(b, [-129.0, y + 3.56, 15.8], [2.2, 0.14, 2.2], "#ffd84a")
    for dz in (-3.0, 0.4):
        b.box([-125.2, y + 1.0, 12.0 + dz], [1.4, 2.0, 1.4], "#ffce3a")
    # the cage
    b.box([-123.6, y + 1.8, 4.0], [2.6, 3.6, 5.6], "#5a2a1a")
    for k in range(5):
        b.box([-124.6, y + 5.6, 1.8 + k * 1.1], [0.2, 4.0, 0.2], "#ffce3a", material="metal")
    b.box([-124.6, y + 7.7, 4.0], [0.4, 0.3, 5.4], "#ffce3a", material="metal")
    _glow(b, -131.0, y, 13.0, 18.0, 24.0, "pink")


def _slot(b: Area, x: float, y: float, z: float, facing: str, c: str) -> None:
    """A fruit machine: three fish pays."""
    ox, oz = OUT[facing]
    b.box([x, y + 2.8, z], [2.4 if oz else 2.0, 5.6, 2.0 if oz else 2.4], c)
    _face(b, x + ox * 1.0, y + 3.7, z + oz * 1.0, 2.0, 2.0, facing, "icederby_slots", "#fff2c8", material="neon")
    b.box([x + ox * 0.0, y + 5.9, z], [2.0 if oz else 1.4, 0.6, 1.4 if oz else 2.0], "#ffce3a", material="neon")


# ----------------------------------------------------------- the chapel
def _chapel(b: Area, s: Surfaces) -> None:
    """St. Elmo-on-the-Ice: pews, a block of clear ice for a font, fish in
    the stained glass and one bell (it swings: a rig)."""
    x0, x1, z0, z1 = CHAPEL
    y, top = _shack(b, s, CHAPEL, "#eef4ff", h=13.6, trim="#3a6ac8", roof="z", tiers=6, rise=1.7, under="#3a4a7a",
                    floor="#8a5a3a", pane="#8affd8", light="", glass="icederby_stained",
                    doors={"z-": [(-188.0, -180.0)], "x+": [(40.0, 47.0)]},
                    windows={"x-": [(29.0, 32.0, 4.4, 11.4), (35.0, 38.0, 4.4, 11.4), (41.0, 44.0, 4.4, 11.4)],
                             "x+": [(29.0, 32.0, 4.4, 11.4), (35.0, 38.0, 4.4, 11.4)]})
    crown = top + 0.6 + 6 * 1.7
    # the tower over the door
    tr = rect(-189.0, -179.0, z0 - 0.66, z0 + 9.4)
    n0 = len(b.parts)
    room_walls(b, tr, 1.0, top + 0.6, crown + 4.0, "#eef4ff")
    _clad(b, n0, "icederby_boards")
    slab(b, _grow(tr, 0.5), crown + 4.6, 0.6, "#3a6ac8")
    bell = crown + 4.6
    for px in (tr[0] + 0.7, tr[1] - 0.7):
        for pz in (tr[2] + 0.7, tr[3] - 0.7):
            b.box([px, bell + 3.6, pz], [1.4, 7.2, 1.4], "#eef4ff")
    slab(b, _grow(tr, 0.9), bell + 8.0, 0.8, "#3a4a7a")
    yy = bell + 8.0
    for k, w in enumerate((10.4, 8.0, 5.8, 3.8, 2.0)):
        b.box([-184.0, yy + 0.8, z0 + 4.4], [w, 1.6, w], "#3a4a7a")
        b.box([-184.0, yy + 1.75, z0 + 4.4], [w - 0.5, 0.5, w - 0.5], SNOW_HI)
        yy += 2.0
    b.box([-184.0, yy + 1.6, z0 + 4.4], [0.4, 3.4, 0.4], BRASS, material="metal")
    SPOT["bell"] = [-184.0, bell + 6.8, z0 + 4.4]
    SPOT["vane"] = [-184.0, yy + 3.4, z0 + 4.4]
    _neon(b, [-184.0, top + 5.0, z0 - 0.72], [3.6, 3.6, 0.24], "#8affd8", decal="icederby_stained")
    _plinth_sign(b, -184.0, 11.4, z0 - 0.36, "ST. ELMO-ON-THE-ICE", "z-", 13.0, 1.6, "#3a6ac8", WHITE)
    # stained glass behind the font, as in every pane down the sides
    _face(b, -184.0, y + 8.0, z1 - 0.8, 8.0, 8.0, "z-", "icederby_stained", "#8affd8", material="neon")
    # pews and the aisle carpet
    slab(b, rect(-185.6, -182.4, 21.0, 43.6), y + 0.08, 0.08, "#c8323a", collide=False)
    for k in range(4):
        z = 26.0 + k * 4.0
        for x, w in ((-190.0, 5.4), (-178.0, 5.4)):
            b.box([x, y + 1.3, z], [w, 0.4, 1.6], WOOD_LIGHT)
            b.box([x, y + 0.55, z], [w - 0.4, 1.1, 0.8], WOOD_DARK)
            b.box([x, y + 2.2, z - 1.0], [w, 2.2, 0.4], WOOD_LIGHT)
    b.box([-184.0, y + 1.5, 45.8], [5.0, 3.0, 3.0], PALACE, alpha=0.8)
    _neon(b, [-184.0, y + 3.06, 45.8], [2.4, 0.14, 1.6], WATER_LIT)
    for x in (-191.0, -177.4):
        b.box([x, y + 2.0, 47.6], [0.5, 4.0, 0.5], BRASS, material="metal")
        FIRES.append((x, y + 4.0, 47.6))
    for z in (28.0, 38.0):
        b.box([-184.0, top - 0.3, z], [18.4, 0.6, 0.8], WOOD_DARK, collide=False)
        b.box([-184.0, top - 1.6, z], [0.3, 2.0, 0.3], BLACK, collide=False)
        _neon(b, [-184.0, top - 3.1, z], [1.3, 1.2, 1.3], "#ffd070")
    _glow(b, -184.0, y, 34.0, 16.0, 26.0, "warm")


# --------------------------------------------------------------- the Keep
def _keep(b: Area, s: Surfaces) -> None:
    """The Keep: a castle of painted plywood at the end of Perch Avenue, with
    battlements you can stand on, a snowball catapult and a drawbridge that
    has never been down since it was never up."""
    r = rect(-254.0, -230.0, 5.0, 35.0)
    x0, x1, z0, z1 = r
    y, top = _shack(b, s, r, "#9aa8c8", h=12.0, trim="#5a6890", clad="icederby_blocks", roof="", floor="#7a869e",
                    doors={"z-": [(-246.0, -238.0)], "x+": [(8.0, 15.0)]},
                    windows={"x-": [(12.0, 13.6, 4.0, 9.0), (22.0, 23.6, 4.0, 9.0)], "x+": [(24.0, 25.6, 4.0, 9.0)],
                             "z+": [(-243.0, -241.4, 4.0, 9.0)]})
    roof = top + 1.0
    hole = rect(-248.0, -235.0, 26.8, 33.8)
    plate(b, carve(r, [hole]), roof, 1.0, "#7a869e", studs=True)
    flight(b, "x", -231.4, -248.0, 27.4, 33.8, y, roof, WOOD_DARK, fill=y, rise=1.6)
    # battlements, the turrets with their caps
    for axis, at, lo, hi in (("x", z0 + 0.6, x0 + 5.0, x1 - 5.0), ("x", z1 - 0.6, x0 + 5.0, x1 - 5.0),
                             ("z", x0 + 0.6, z0 + 5.0, z1 - 5.0), ("z", x1 - 0.6, z0 + 5.0, z1 - 5.0)):
        wall(b, axis, at, 1.2, lo, hi, roof, roof + 1.6, "#9aa8c8")
        crenels(b, axis, at, lo, hi, roof + 1.6, "#9aa8c8", every=4.6, size=2.4, height=1.8, thickness=1.2)
    for cx, cz, c in ((x0 + 2.4, z0 + 2.4, RED), (x1 - 2.4, z0 + 2.4, BLUE), (x0 + 2.4, z1 - 2.4, YELLOW), (x1 - 2.4, z1 - 2.4, GREEN)):
        b.box([cx, roof + 3.0, cz], [5.0, 6.0, 5.0], "#aab8d8", decal="icederby_blocks")
        for k, w in enumerate((5.8, 4.0, 2.2)):
            b.box([cx, roof + 6.7 + k * 1.4, cz], [w, 1.4, w], c)
        b.box([cx, roof + 11.0, cz], [0.3, 2.8, 0.3], BRASS, material="metal")
        FLAGS.append((cx, roof + 12.2, cz))
    _plinth_sign(b, -242.0, y + 9.9, z0 - 0.36, "THE KEEP: KEEP OUT", "z-", 12.0, 1.6, "#5a6890", WHITE)
    # chains and the plank
    for x in (-246.4, -237.6):
        b.box([x, 5.0, z0 - 1.0], [0.3, 0.3, 2.0], STEEL_DARK, material="metal")
    # the throne: a lawn chair on a pallet; a shelf of trophies
    b.box([-242.0, y + 0.5, 21.0], [6.0, 1.0, 5.0], WOOD)
    b.box([-242.0, y + 1.9, 21.0], [3.0, 0.3, 2.8], "#3ac8a0")
    b.box([-242.0, y + 3.6, 22.4], [3.0, 3.4, 0.3], "#3ac8a0")
    for dx in (-1.6, 1.6):
        b.box([-242.0 + dx, y + 2.2, 21.0], [0.3, 2.4, 2.8], WHITE, material="metal")
    _flat(b, -242.0, y, 13.0, 8.0, 10.0, "icederby_rug")
    supply_ammo(b, -250.0, roof, 14.0, "x+")
    # the catapult on the roof, loaded
    b.box([-240.0, roof + 0.5, 16.0], [7.0, 1.0, 5.0], WOOD_DARK)
    for dz in (-1.9, 1.9):
        b.box([-240.0, roof + 2.4, 16.0 + dz], [1.0, 2.8, 0.8], WOOD)
    b.box([-240.0, roof + 3.6, 16.0], [0.8, 0.8, 3.0], STEEL_DARK, material="metal")
    SPOT["catapult"] = [-240.0, roof + 3.6, 16.0]
    for dx, dz, yy in ((-5.0, 6.0, 0.9), (-3.4, 6.0, 0.9), (-4.2, 6.0, 2.4)):
        b.box([-240.0 + dx, roof + yy, 16.0 + dz], [1.6, 1.6, 1.6], SNOW_HI)


# --------------------------------------------------------------- the trout
def _trout(b: Area, s: Surfaces) -> None:
    """The trout: second prize, 1994.  In at the mouth, out by the ribs; a
    stove in the tail, whose pipe comes out where the fin ought to be."""
    cz = -36.0
    s.reserve(rect(-143.0, -100.0, -46.0, -26.0))
    back, side, belly, stripe = "#3f8a5a", "#6aae7a", "#f4e0c8", "#ff8aa0"
    x0, t, sh = -136.0, 1.6, 9.4
    widths = (4.6, 6.0, 7.2, 8.0, 8.0, 7.6, 6.8, 5.8)
    tops = (9.8, 11.4, 12.8, 13.6, 13.6, 13.2, 12.4, 11.6)
    for k, (w, h) in enumerate(zip(widths, tops)):
        a, c = x0 + 4.0 * k, x0 + 4.0 * (k + 1)
        shoulder = min(sh, h - 2.4)
        slab(b, rect(a, c, cz - w + 0.1, cz + w - 0.1), 0.5, 0.5, belly)
        slab(b, rect(a, c, cz - w + t, cz + w - t), 0.9, 0.4, "#c86a70" if k < 7 else "#d8404a", studs=True)
        for sg in (-1.0, 1.0):
            if sg > 0 and k in (3, 4):
                continue                 # the way out by the ribs, on Perch Avenue's side
            zz0, zz1 = sorted((cz + sg * (w - t), cz + sg * w))
            b.box([(a + c) / 2.0, 1.9, (zz0 + zz1) / 2.0], [4.0, 2.8, t], belly)
            _wrap(b.box([(a + c) / 2.0, (3.3 + shoulder) / 2.0, (zz0 + zz1) / 2.0], [4.0, shoulder - 3.3, t], side,
                        decal="icederby_spots"))
            b.box([(a + c) / 2.0, 5.2, cz + sg * (w + 0.06)], [4.0, 1.3, 0.16], stripe, collide=False)
        for sg in (-1.0, 1.0):
            zz0, zz1 = sorted((cz + sg * (w - t - 1.0), cz + sg * w))
            slab(b, rect(a, c, zz0, zz1), shoulder + 0.8, 0.8, back)
            zz0, zz1 = sorted((cz + sg * (w - t - 1.0), cz + sg * (w - 1.0)))
            slab(b, rect(a, c, zz0, zz1), h - 0.8, h - 1.6 - shoulder, back)
        _wrap(slab(b, rect(a, c, cz - w + 1.0, cz + w - 1.0), h, 0.8, back, decal="icederby_spots"))
        if k % 2 and k < 7:
            for sg in (-1.0, 1.0):
                if not (sg > 0 and k == 3):
                    b.box([a + 0.3, 5.0, cz + sg * (w - t - 0.15)], [0.7, 8.2, 0.3], belly)
            b.box([a + 0.3, h - 1.0, cz], [0.7, 0.4, (w - t - 1.0) * 2.0], belly, collide=False)
    # the frame of the side door
    for x in (-124.3, -115.7):
        b.box([x, 4.9, cz + 7.3], [0.8, 9.0, 1.9], stripe)
    slab(b, rect(-124.0, -116.0, cz + 6.4, cz + 9.6), 0.45, 0.45, WOOD_LIGHT)
    # the tail, closed off, and its fin
    b.box([x0 - 0.4, 5.0, cz], [0.8, 9.2, 8.0], side)
    b.box([x0 - 2.2, 4.8, cz], [3.0, 5.4, 4.6], side, decal="icederby_spots")
    for k, (x, y0, y1) in enumerate(((-140.4, 1.6, 8.6), (-141.6, 0.4, 4.0), (-141.6, 6.2, 10.6))):
        b.box([x, (y0 + y1) / 2.0, cz], [1.6 if k == 0 else 1.2, y1 - y0, 1.6], stripe)
    # the head: jaws, gills, a gold eye either side
    b.box([-102.6, 10.9, cz], [2.8, 2.0, 11.2], back)
    b.box([-102.6, 9.6, cz], [2.4, 0.6, 10.4], "#d8404a")
    slab(b, rect(-104.0, -100.8, cz - 4.2, cz + 4.2), 0.55, 0.55, "#d8404a")
    for sg in (-1.0, 1.0):
        b.box([-102.8, 2.4, cz + sg * 5.1], [2.4, 4.8, 1.8], belly)
        b.box([-108.2, 7.6, cz + sg * 7.06], [3.0, 3.0, 0.5], "#ffce3a")
        b.box([-108.2, 7.6, cz + sg * 7.34], [1.6, 1.6, 0.2], BLACK, collide=False)
        b.box([-112.3, 5.6, cz + sg * 7.74], [0.7, 6.6, 0.4], "#2a6a44")
        b.box([-110.4, 0.4, cz + sg * 8.4], [5.0, 0.8, 3.4], stripe)
    # the back fin, in steps, with the stovepipe standing in it
    for k, (a, c, hh) in enumerate(((-127.0, -118.0, 1.8), (-126.0, -120.0, 3.4), (-125.0, -122.0, 4.8))):
        b.box([(a + c) / 2.0, (12.6 + 0.3 * k + 13.6 + hh) / 2.0, cz], [c - a, 1.0 + hh - 0.3 * k, 1.4 + 0.2 * (2 - k)], stripe)
    b.box([-133.6, 13.1, cz], [1.2, 7.8, 1.2], "#3a4458", material="metal")
    b.box([-133.6, 17.3, cz], [1.9, 0.6, 1.9], "#3a4458", material="metal")
    STEAM.append((-133.6, 17.8, cz))
    for k in (2, 4, 6):
        slab(b, rect(x0 + 4.0 * k + 0.3, x0 + 4.0 * k + 3.7, cz - 4.0, cz + 4.0), tops[k] + 0.5, 0.5, SNOW_HI)
    # inside the fish: the stove, a table for two, a bunk
    b.box([-133.4, 2.7, cz], [3.0, 3.6, 3.4], "#3a4458", material="metal")
    _neon(b, [-131.84, 2.6, cz], [0.12, 1.4, 2.0], "#ff7a2a")
    _table(b, -117.0, 0.9, -40.0, 5.0, 2.6)
    b.box([-126.0, 2.0, -41.0], [7.0, 0.6, 2.8], "#3a8ac8")
    b.box([-126.0, 1.3, -41.0], [6.6, 0.8, 2.4], WOOD_DARK)
    _neon(b, [-117.0, 4.2, -40.0], [0.8, 1.0, 0.8], "#ffd070", collide=True)
    _glow(b, -120.0, 0.9, cz, 26.0, 11.0, "warm")
    wall_sign(b, -104.8, 12.45, cz, 9.0, 1.7, sign_decal("2nd PRIZE 1994", CREAM, "#c83a5a", 5.3), "x+", CREAM)


# ----------------------------------------------------------- the school bus
def _bus(b: Area, s: Surfaces) -> None:
    """THE SCHOOL (OF FISH): a school bus that never made it back to shore,
    lived in ever since.  In at the driver's door, out at the back."""
    x0, x1, z0, z1 = -206.0, -170.0, -31.0, -21.0
    c = "#ffb81e"
    s.reserve(rect(x0 - 3.0, x1 + 8.0, z0 - 1.0, z1 + 2.4))
    y, top = 1.4, 11.0
    slab(b, rect(x0 + 0.6, x1 - 0.6, z0 + 0.9, z1 - 0.9), 1.0, 1.0, "#1c2030")
    slab(b, rect(x0, x1, z0 + 0.7, z1 - 0.7), y, 0.4, "#5a6a8a", studs=True)
    door = (-177.0, -170.7)
    for at, holes, out in ((z0 + 0.35, [(-203.0, -196.0), (-194.0, -187.0), (-185.0, -178.0)], -1.0),
                           (z1 - 0.35, [(-203.0, -196.0), (-194.0, -187.0), (-185.0, -179.0)], 1.0)):
        ways = [(door[0], door[1], -1.0, top - 1.1)] if out > 0 else []
        holed_wall(b, "x", at, 0.7, x0, x1, 1.0, top, c, holes=[(a, e, 5.0, 8.8) for a, e in holes] + ways)
        for a, e in holes:
            b.box([(a + e) / 2.0, 6.9, at], [e - a, 3.8, 0.2], "#ffa648", material="neon", alpha=0.4)
            b.box([(a + e) / 2.0, 6.9, at], [0.3, 3.8, 0.5], BLACK)
        for yy in (3.0, 4.4):
            for a, e in ((x0, door[0] - 0.2 if out > 0 else x1),):
                b.box([(a + e) / 2.0, yy, at + out * 0.42], [e - a, 0.4, 0.14], BLACK)
        _face(b, -196.0, 9.8, at + out * 0.35, 14.0, 1.1, "z+" if out > 0 else "z-",
              sign_decal("SCHOOL (OF FISH)", c, BLACK, 12.0), c, d=0.14)
    b.box([x1 - 0.35, (1.4 + top) / 2.0 + 0.0, (z0 + z1) / 2.0], [0.7, top - 1.4, z1 - z0 - 1.4], c)
    b.box([x1 + 0.1, 7.2, (z0 + z1) / 2.0], [0.3, 3.4, 7.4], "#1c2c44")
    wall(b, "z", x0 + 0.35, 0.7, z0 + 0.7, z1 - 0.7, 1.4, top, c, gaps=[(-29.4, -22.6, 10.0)])
    slab(b, rect(x0, x1, z0, z1), top + 0.6, 0.6, "#ffce4a")
    slab(b, rect(x0 + 0.6, x1 - 0.6, z0 + 0.6, z1 - 0.6), top + 1.2, 0.6, SNOW_HI, studs=True)
    # bonnet, lamps, wheels, the stop sign still out
    b.box([x1 + 3.4, 3.6, -26.0], [6.8, 4.6, 8.0], c)
    b.box([x1 + 3.4, 6.1, -26.0], [6.4, 0.5, 7.4], SNOW_HI)
    b.box([x1 + 7.0, 3.2, -26.0], [0.5, 2.6, 5.0], "#8a96a8", material="metal")
    for dz in (-3.2, 3.2):
        _neon(b, [x1 + 6.86, 4.6, -26.0 + dz], [0.16, 1.1, 1.1], "#fff2c0")
    for x in (-200.0, -176.0 + 10.0):
        for z in (z0 + 0.6, z1 - 0.6):
            b.box([x, 1.5, z], [3.4, 3.0, 1.6], BLACK)
    b.box([-184.0, 6.0, z1 + 0.8], [2.4, 2.4, 0.24], RED, decal=sign_decal("STOP", RED, WHITE, 1.0))
    b.box([-185.4, 6.0, z1 + 0.4], [0.3, 0.4, 0.8], STEEL, material="metal")
    # steps at both doors
    slab(b, rect(door[0], door[1], z1, z1 + 1.8), 0.7, 0.7, WOOD_LIGHT)
    slab(b, rect(x0 - 2.0, x0, -29.4, -22.6), 0.7, 0.7, WOOD_LIGHT)
    # inside: one side of seats, four holes in the floor, a line in each
    for k in range(4):
        x = -201.6 + k * 6.4
        b.box([x, y + 1.0, z0 + 2.0], [3.0, 2.0, 2.4], "#2a7a5a")
        b.box([x - 1.7, y + 2.2, z0 + 2.0], [0.6, 4.4, 2.4], "#2a7a5a")
        _neon(b, [x, y + 0.08, -26.4], [1.8, 0.12, 1.8], WATER_LIT)
    b.box([-172.4, y + 1.4, -28.6], [2.0, 2.8, 2.6], "#5a6a8a")
    b.box([-171.6, y + 3.4, -28.0], [0.3, 1.8, 1.8], BLACK, material="metal")
    strip_light(b, -188.0, -26.0, top, 24.0, "x", "#ffe0a0", 1.0)
    _glow(b, -188.0, y, -26.0, 32.0, 8.0, "warm")
    px = -199.0
    b.box([px, top + 2.6, -29.0], [0.9, 5.2, 0.9], "#3a4458", material="metal")
    b.box([px, top + 5.4, -29.0], [1.6, 0.5, 1.6], "#3a4458", material="metal")
    STEAM.append((px, top + 5.9, -29.0))


# ---------------------------------------------------------------- the hotel
HOTEL = rect(-249.0, -221.0, 66.0, 90.0)


def _hotel(b: Area, s: Surfaces) -> None:
    """HOTEL BRRR: three rooms, all singles, one on top of another -- the
    stair goes back and forth inside it and out on to the roof."""
    x0, x1, z0, z1 = HOTEL
    t, storey, base = 1.0, 11.0, 0.5
    s.reserve(_grow(HOTEL, 2.0))
    colours = ("#ff8ab0", "#ffa0c0", "#ffb8d0")
    slab(b, _grow(HOTEL, -0.5), base, base, LOG_DARK)
    f = [0.9 + storey * k for k in range(4)]
    inner = rect(x0 + t, x1 - t, z0 + t, z1 - t)
    slab(b, inner, f[0], f[0] - base, "#7a4a6a", studs=True)
    run = (x0 + 6.0, x1 - 6.0)                    # a flight's two ends: six units clear beyond both
    for k in range(3):
        y0, y1, yy = (base if k == 0 else f[k]), f[k + 1], f[k]
        doors = {"z-": [(-239.0, -231.0, yy - 1.5, yy + 8.6)], "x+": [(73.8, 82.0, yy - 1.5, yy + 8.6)]} if k == 0 else {}
        wins = {"z-": [(-247.0, -242.0), (-227.0, -223.0)] if k == 0 else [(-245.0, -238.0), (-232.0, -225.0)],
                "x-": [(74.0, 82.0)], "z+": [(-239.0, -231.0)], "x+": [] if k == 0 else [(74.0, 82.0)]}
        for side in ("x-", "x+", "z-", "z+"):
            axis = "z" if side[0] == "x" else "x"
            at = {"x-": x0 + t / 2, "x+": x1 - t / 2, "z-": z0 + t / 2, "z+": z1 - t / 2}[side]
            lo, hi = (z0, z1) if axis == "z" else (x0 + t, x1 - t)
            panes = [(a, e, yy + 3.4, yy + 7.6) for a, e in wins[side]]
            n0 = len(b.parts)
            holed_wall(b, axis, at, t, lo, hi, y0, y1, colours[k], holes=doors.get(side, []) + panes)
            _clad(b, n0, "icederby_boards")
            for a, e, w0, w1 in panes:
                _glaze(b, axis, at, a, e, w0, w1, t, WHITE, "#ffa648", 0.4, (1, 0), 1.0 if side[1] == "+" else -1.0)
            for a, e, _low, head in doors.get(side, []):
                _jambs(b, axis, at, a, e, base, head, t, WHITE, 0.5)
                slab(b, (a, e, z0, z0 + t) if axis == "x" else (x1 - t, x1, a, e), f[0], f[0] - base, WOOD_DARK)
                slab(b, (a, e, z0 - 1.7, z0) if axis == "x" else (x1, x1 + 1.7, a, e), 0.45, 0.45, WOOD_LIGHT)
        # a white band round it at every floor
        for q in (rect(x0 - 0.5, x1 + 0.5, z0 - 0.5, z0), rect(x0 - 0.5, x1 + 0.5, z1, z1 + 0.5),
                  rect(x0 - 0.5, x0, z0, z1), rect(x1, x1 + 0.5, z0, z1)):
            slab(b, q, y1 + 0.1, 0.8, WHITE)
        # the flight along one long wall, the floor above open over it, and
        # a balustrade round the opening
        north = k % 2 == 0
        zz = (z1 - t - 6.4, z1 - t) if north else (z0 + t, z0 + t + 6.4)
        a, e = (run[1], run[0]) if north else run
        plate(b, carve(inner, [rect(run[0], run[1], zz[0], zz[1])]), y1, 0.8, "#7a4a6a", studs=True)
        flight(b, "x", a, e, zz[0], zz[1], yy, y1, WOOD_LIGHT, fill=yy, rise=1.6)
        edge = rect(run[0], run[1], zz[0] - 0.7, zz[0]) if north else rect(run[0], run[1], zz[1], zz[1] + 0.7)
        _rail(b, edge, y1, WHITE, "#ff5a9a", 3.0)
        _rail(b, rect(a, a + 0.7, zz[0], zz[1]) if north else rect(a - 0.7, a, zz[0], zz[1]), y1, WHITE, "#ff5a9a", 3.0)
        _neon(b, [(x0 + x1) / 2.0, y1 - 0.95, (z0 + z1) / 2.0], [9.0, 0.3, 1.4], "#ffe0c0")
        _glow(b, (x0 + x1) / 2.0, yy, (z0 + z1) / 2.0, 24.0, 9.0, "pink")
    # the desk, its bell; the beds upstairs, each clear of the way through
    b.box([-245.4, f[0] + 1.8, 73.0], [2.4, 3.6, 7.0], "#7a2a5a")
    b.box([-245.4, f[0] + 3.75, 73.0], [3.0, 0.3, 7.6], WHITE)
    _face(b, x0 + t, f[0] + 8.9, 78.0, 9.0, 1.8, "x+", sign_decal("NO VACANCY SINCE 1987", "#7a2a5a", "#ffd0e0", 5.0), "#7a2a5a")
    for k, bx in ((1, -226.0), (2, -244.0)):
        head = 2.2 if k == 1 else -2.2
        b.box([bx, f[k] + 1.0, 78.0], [6.0, 2.0, 5.0], WOOD_DARK)
        b.box([bx, f[k] + 2.2, 78.0], [5.6, 0.6, 4.6], WHITE)
        _wrap(b.box([bx - head * 0.45, f[k] + 2.7, 78.0], [3.6, 0.5, 4.7], (TEAL, ORANGE)[k - 1], decal="icederby_plaid"))
        b.box([bx + head, f[k] + 2.9, 78.0], [1.1, 0.8, 3.0], WHITE)
    # the roof: a parapet, the tank, and the name down the front of it
    ry = f[3]
    for q in (rect(x0, x1, z0, z0 + 0.8), rect(x0, x1, z1 - 0.8, z1), rect(x0, x0 + 0.8, z0 + 0.8, z1 - 0.8),
              rect(x1 - 0.8, x1, z0 + 0.8, z1 - 0.8)):
        _rail(b, q, ry, "#ff8ab0", SNOW_HI, 2.8)
    b.box([-226.0, ry + 0.6, 72.0], [4.0, 1.2, 4.0], WOOD_DARK)
    _wrap(b.box([-226.0, ry + 3.4, 72.0], [5.0, 4.4, 5.0], "#8a5a3a", decal="icederby_boards"))
    for k, w in enumerate((5.6, 3.6, 1.6)):
        b.box([-226.0, ry + 6.0 + k * 0.8, 72.0], [w, 0.8, w], SNOW_HI if k else "#5a3a2a")
    supply_ammo(b, -240.0, ry, 71.0, "z+")
    b.box([x1 + 2.2, 22.6, z0 + 3.0], [3.2, 27.0, 1.2], NAVY)
    for k in range(3):
        b.box([x1 + 0.4, 12.0 + k * 10.0, z0 + 3.0], [1.0, 0.8, 0.8], STEEL_DARK, material="metal")
    for k, ch in enumerate("HOTEL"):
        _face(b, x1 + 2.2, 34.0 - k * 2.8, z0 + 2.4, 2.1, 2.7, "z-", sign_decal(ch, NAVY, "#ffe08a", 0.78), NAVY)
    for k, ch in enumerate("BRRR"):
        _face(b, x1 + 2.2, 19.2 - k * 2.8, z0 + 2.4, 2.1, 2.7, "z-", sign_decal(ch, NAVY, "#ffe08a", 0.78), NAVY)


# --------------------------------------------------------------- the square
def _square(b: Area, s: Surfaces) -> None:
    """The town square: the empty plinth to THE ONE THAT GOT AWAY, and the
    office of the mayor, who is a walleye -- a desk, a flag, a tank with the
    mayor in it, and a red telephone whose cord goes down a hole."""
    x0, x1, z0, z1 = SQUARE
    y = 0.6
    # what stands on the paving keeps its own spot of it
    s.lay(rect(x0 + 1.0, x1 - 1.0, 0.0, z1 - 1.0), y, "#c4d6f0", studs=True)
    s.lay(rect(x0, x1, -1.6, z1), 0.35, "#7f98c4", studs=True)
    # the plinth, with the hook still on it
    b.box([-170.0, y + 0.5, 11.0], [11.0, 1.0, 9.0], ROCK, studs=True)
    b.box([-170.0, y + 1.5, 11.0], [8.6, 1.0, 6.8], ROCK_DARK, studs=True)
    b.box([-170.0, y + 3.8, 11.0], [6.4, 3.6, 4.6], "#7a86a0")
    b.box([-170.0, y + 5.8, 11.0], [7.2, 0.5, 5.4], SNOW_HI)
    b.box([-170.0, y + 8.6, 11.0], [0.7, 5.2, 0.7], BRASS, material="metal")
    b.box([-169.0, y + 6.4, 11.0], [2.7, 0.7, 0.7], BRASS, material="metal")
    b.box([-168.0, y + 7.6, 11.0], [0.7, 1.8, 0.7], BRASS, material="metal")
    b.box([-170.0, y + 11.4, 11.0], [1.6, 0.6, 1.6], BRASS, material="metal")
    _face(b, -170.0, y + 3.8, 8.7, 5.6, 2.6, "z-", sign_decal("THE ONE THAT GOT AWAY 1962", BRASS, "#3a2410", 2.1), BRASS)
    # the mayor's office
    mx, mz = -194.0, 9.0
    slab(b, rect(mx - 7.0, mx + 7.0, mz - 5.0, mz + 6.0), y + 0.12, 0.12, "#a81e34", collide=False)
    b.box([mx, y + 1.7, mz], [9.0, 3.4, 3.6], "#6a3218")
    b.box([mx, y + 3.6, mz], [9.8, 0.4, 4.2], "#8a4a24")
    _face(b, mx, y + 1.7, mz - 1.8, 7.0, 1.7, "z-", sign_decal("MAYOR WALTER P. WALLEYE", "#ffe08a", "#3a1a0a", 4.1), "#ffe08a")
    b.box([mx + 1.4, y + 5.4, mz], [3.6, 3.2, 2.6], "#6af0ff", material="glass", alpha=0.32)
    b.box([mx + 1.4, y + 3.95, mz], [3.9, 0.3, 2.9], BLACK)
    b.box([mx + 1.4, y + 7.1, mz], [3.9, 0.3, 2.9], BLACK)
    SPOT["mayor"] = [mx + 1.4, y + 5.3, mz]
    b.box([mx - 2.6, y + 4.1, mz - 0.4], [1.7, 0.7, 1.4], "#e8221e")
    b.box([mx - 2.6, y + 4.65, mz - 0.4], [2.3, 0.4, 0.7], "#e8221e")
    b.box([mx - 0.9, y + 3.95, mz + 1.0], [1.4, 0.3, 1.1], WHITE)
    b.box([mx, y + 1.3, mz + 4.4], [3.0, 0.4, 2.8], "#a81e34")
    b.box([mx, y + 0.55, mz + 4.4], [1.0, 1.1, 1.0], STEEL_DARK, material="metal")
    b.box([mx, y + 3.4, mz + 5.6], [3.0, 3.8, 0.5], "#a81e34")
    b.box([mx + 7.6, y + 2.2, mz + 4.4], [3.0, 4.4, 2.6], "#4a6a5a", material="metal")
    for px, c in ((mx - 7.8, 0), (mx + 11.0, 1)):
        b.box([px, y + 7.0, mz + 5.0], [0.4, 14.0, 0.4], WHITE, material="metal")
        b.box([px, y + 14.2, mz + 5.0], [0.9, 0.5, 0.9], BRASS, material="metal")
        FLAGS.append((px, y + 13.4, mz + 5.0))
    # the hole the telephone's cord goes down
    hx, hz = mx - 9.6, mz - 1.0
    SPOT["phone"] = [mx - 2.6, y + 4.4, mz - 0.4, hx, y + 0.1, hz]
    b.box([hx, y + 0.22, hz], [3.8, 0.44, 3.8], PALACE_HI)
    _neon(b, [hx, y + 0.47, hz], [2.2, 0.1, 2.2], WATER_LIT)
    # the town map, the notices, two fires in barrels
    for dx in (-3.6, 3.6):
        b.box([-181.0 + dx, y + 3.6, 17.6], [0.6, 7.2, 0.6], WOOD_DARK)
    b.box([-181.0, y + 5.0, 17.6], [7.6, 4.8, 0.5], CREAM)
    _face(b, -182.6, y + 5.0, 17.35, 4.2, 4.2, "z-", "icederby_map", CREAM)
    _face(b, -178.8, y + 5.9, 17.35, 2.2, 2.0, "z-", "icederby_poster1", CREAM)
    _face(b, -178.8, y + 3.8, 17.35, 2.2, 2.0, "z-", "icederby_poster2", CREAM)
    b.box([-181.0, y + 7.7, 17.6], [8.4, 0.5, 1.6], SNOW_HI)
    for fx, fz in ((-203.6, 2.0), (-161.6, 17.6)):
        b.cyl([fx, y + 1.7, fz], [3.0, 3.4, 3.0], "#a8502e", material="metal")
        FIRES.append((fx, y + 3.3, fz))
        _glow(b, fx, y, fz, 16.0, 16.0, "warm")
    for bx, bz in ((-184.0, 2.6), (-200.0, 16.6)):
        _bench(b, bx, y, bz, 6.4, 2.2)
    b.landmark(-184.0, 8.0, "the town square", "shr")


# --------------------------------------------------------------- the bank
def _bank_shack(b: Area, s: Surfaces) -> None:
    """FIRST FROZEN BANK: four columns of ice, one teller, a vault standing
    open with the deposits still in it -- in a block."""
    r = rect(-256.0, -238.0, -46.0, -24.0)
    x0, x1, z0, z1 = r
    y, top = _shack(b, s, r, "#c8d8f0", h=11.4, trim="#3a5a9a", clad="icederby_blocks", roof="z", tiers=3, rise=1.2,
                    under="#3a5a9a", floor="#5a6e94", eave=0.6, steps=False,
                    doors={"z+": [(-251.0, -243.0)], "x+": [(-42.0, -35.0)]},
                    windows={"z+": [(-255.0, -253.0, 4.0, 8.4), (-241.0, -239.0, 4.0, 8.4)], "x+": [(-33.0, -28.0)]})
    s.reserve(rect(x0 - 1.0, x1 + 1.0, z1, z1 + 5.6))
    slab(b, rect(x0, x1, z1, z1 + 5.0), 0.7, 0.7, "#8a9cc0", studs=True)
    for x in (-254.4, -252.2, -241.8, -239.6):
        b.box([x, 6.2, z1 + 3.6], [1.5, 11.0, 1.5], PALACE, alpha=0.82)
        for yy in (1.0, 11.4):
            b.box([x, yy, z1 + 3.6], [2.1, 0.7, 2.1], PALACE_HI)
    b.box([(x0 + x1) / 2.0, 12.6, z1 + 2.6], [19.4, 1.8, 5.2], "#c8d8f0")
    for k, w in enumerate((16.0, 11.0, 6.0)):
        b.box([(x0 + x1) / 2.0, 14.1 + k * 1.2, z1 + 2.8], [w, 1.2, 4.4], "#c8d8f0" if k % 2 else SNOW_HI)
    _face(b, (x0 + x1) / 2.0, 12.6, z1 + 5.2, 17.0, 1.5, "z+", sign_decal("FIRST FROZEN BANK", "#c8d8f0", "#1c2c5c", 11.3), "#c8d8f0")
    # the teller's counter, the grille
    b.box([-251.0, y + 1.8, -34.0], [8.0, 3.6, 1.6], "#7a4a2a")
    b.box([-251.0, y + 3.8, -34.0], [8.4, 0.4, 2.2], "#e8d0a0")
    for k in range(6):
        b.box([-254.4 + k * 1.4, y + 5.6, -34.0], [0.2, 3.2, 0.2], BRASS, material="metal")
    b.box([-251.0, y + 7.3, -34.0], [8.0, 0.3, 0.5], BRASS, material="metal")
    # the vault
    b.box([-249.0, y + 4.6, -44.4], [11.0, 9.2, 1.6], "#8a96a8", material="metal")
    b.box([-252.0, y + 4.4, -43.3], [5.0, 7.0, 0.6], "#5a6678", material="metal")
    b.box([-252.0, y + 2.6, -42.6], [3.6, 3.6, 1.8], PALACE, alpha=0.7)
    b.box([-252.0, y + 2.2, -42.6], [2.4, 1.6, 1.0], "#2f9a5a")
    b.box([-246.0, y + 4.4, -42.4], [1.0, 7.0, 4.0], "#a8b4c4", material="metal")
    b.box([-245.4, y + 4.4, -42.4], [0.3, 0.5, 3.0], BRASS, material="metal")
    b.box([-245.4, y + 4.4, -42.4], [0.32, 3.0, 0.5], BRASS, material="metal")
    _face(b, x0 + 0.8, y + 7.0, -38.4, 6.6, 1.8, "x+", sign_decal("ALL ASSETS FROZEN", "#1c2c5c", WHITE, 3.7), "#1c2c5c")
    _glow(b, -247.0, y, -33.0, 14.0, 18.0, "cyan")
    supply_med(b, -254.0, y, -28.6, "x+")


# ----------------------------------------------- the barber and the disco
def _barber(b: Area, s: Surfaces) -> None:
    """SHARP END CUTS: two chairs, a wall of mirrors, a pole that turns."""
    r = rect(-97.0, -81.0, -38.0, -22.0)
    x0, x1, z0, z1 = r
    y, top = _shack(b, s, r, "#f4f8ff", h=10.4, trim=RED, roof="x", tiers=4, rise=1.2, under=RED, floor="#c4ccda",
                    doors={"z+": [(-92.0, -85.0)], "z-": [(-93.0, -86.0)]},
                    windows={"x+": [(-34.0, -27.0)], "x-": [(-34.0, -27.0)]}, pipe=(-94.0, -34.0))
    _plinth_sign(b, -88.6, 10.8, z1 + 0.36, "SHARP END CUTS", "z+", 12.0, 1.6, RED, WHITE)
    SPOT["pole"] = [-83.0, 6.2, z1 + 1.3]
    for yy in (2.4, 10.0):
        b.box([-83.0, yy, z1 + 0.8], [1.9, 0.8, 1.9], STEEL, material="metal")
    for zz in (-33.0, -27.2):
        b.box([-83.6, y + 0.6, zz], [1.2, 1.2, 1.2], STEEL, material="metal")
        b.box([-83.6, y + 1.7, zz], [3.0, 1.0, 3.0], "#c82e3a")
        b.box([-82.6, y + 3.6, zz], [0.8, 3.0, 2.8], "#c82e3a")
    b.box([x0 + 1.5, y + 3.2, -30.0], [1.2, 0.4, 13.0], WHITE)
    for zz in (-35.0, -31.8, -28.2, -25.0):
        b.box([x0 + 1.4, y + 3.8, zz], [0.7, 0.9, 0.7], (GREEN, "#3a8ae8", ORANGE, PINK)[int(zz) % 4])
    b.box([x0 + 0.95, y + 6.0, -30.0], [0.2, 0.4, 13.0], RED)
    _glow(b, -89.0, y, -30.0, 13.0, 13.0, "cyan")


def _disco(b: Area, s: Surfaces) -> None:
    """THE DANCING COD: a black box with a floor that lights up (a rig), a
    mirrored ball and a deck with one record on it."""
    r = rect(-76.0, -54.0, -45.0, -23.0)
    x0, x1, z0, z1 = r
    y, top = _shack(b, s, r, "#2a1e5a", h=12.0, trim=NEON_PINK, clad="icederby_tin", roof="flat", under="#ff5ab8",
                    floor="#1c1638", light="", pane="#c86aff",
                    doors={"z+": [(-70.0, -61.0)], "x+": [(-38.0, -30.0)], "x-": [(-42.0, -35.0)]},
                    windows={"z-": [(-73.0, -67.0), (-63.0, -57.0)]})
    _plinth_sign(b, -65.4, 11.4, z1 + 0.36, "THE DANCING COD", "z+", 16.0, 2.0, "#1a1038", "#ff8ad8", True)
    wall_sign(b, x1 + 0.36, 11.4, -34.0, 12.0, 1.8, sign_decal("OPEN ALL NIGHT (IT IS ALWAYS NIGHT)", "#1a1038", "#6af0ff", 6.6), "x+", "#1a1038")
    SPOT["disco"] = [x0 + 3.0, x1 - 3.0, z0 + 5.0, z1 - 3.0, y]
    b.box([-65.0, y + 0.06, -31.0], [16.4, 0.12, 14.4], "#0c0a18", collide=False)
    # the booth
    b.box([-65.0, y + 1.9, -42.4], [9.0, 3.8, 2.4], "#141028")
    for dx in (-2.4, 2.4):
        b.box([-65.0 + dx, y + 4.0, -42.4], [2.8, 0.4, 2.0], "#2a2a3a")
        b.box([-65.0 + dx, y + 4.3, -42.4], [1.8, 0.2, 1.8], BLACK)
    _neon(b, [-65.0, y + 2.0, -41.14], [8.4, 0.4, 0.14], NEON_CYAN)
    for x in (-73.4, -56.6):
        for k in range(2):
            b.box([x, y + 2.0 + k * 4.0, -42.6], [3.0, 4.0, 2.8], "#1c1838")
            b.box([x, y + 2.0 + k * 4.0, -41.14], [2.0, 2.0, 0.14], "#5a5480", collide=False)
    for x in (-70.0, -60.0):
        for z in (-38.0, -28.0):
            b.box([x, top - 0.5, z], [1.4, 1.0, 1.4], BLACK, collide=False)
            _neon(b, [x, top - 1.1, z], [1.0, 0.24, 1.0], (NEON_PINK, NEON_CYAN, NEON_AMBER, NEON_GREEN)[int(-x + z) % 4])
    supply_ammo(b, -57.6, y, -26.6, "z-")


# ------------------------------------------------- the north side of Smelt
def _tiki(b: Area, s: Surfaces) -> None:
    """THE FROZEN COCONUT: a beach bar.  The beach has frozen, the palms are
    plywood and the flamingo is stuck."""
    r = rect(-213.0, -189.0, 66.0, 84.0)
    x0, x1, z0, z1 = r
    s.reserve(_grow(r, 2.0))
    sand, bamboo = "#f0d890", "#c89a4a"
    slab(b, r, 0.7, 0.7, sand, studs=True)
    y = 0.7
    for px in (x0 + 1.0, -201.0, x1 - 1.0):
        for pz in (z0 + 1.0, z1 - 1.0):
            if px == -201.0 and pz < 70.0:
                continue
            b.box([px, 5.6, pz], [1.3, 9.8, 1.3], bamboo)
    # the thatch, in five shaggy courses with snow on the top two
    for k, (g, c) in enumerate(((2.2, "#d8a850"), (0.4, "#c8963e"), (-1.8, "#d8a850"), (-4.2, "#c8963e"), (-6.4, SNOW_HI))):
        slab(b, _grow(r, g), 11.6 + k * 1.3, 1.3, c)
    for k in range(9):
        u = x0 - 1.6 + k * 3.4
        for z in (z0 - 1.9, z1 + 1.9):
            b.box([u, 9.9, z], [1.7, 0.9 + (k % 3) * 0.5, 0.5], "#d8a850" if k % 2 else "#c8963e", collide=False)
    # half walls, the bar, its coconuts
    for q in (rect(x0, x0 + 0.8, z0 + 7.4, z1 - 1.6), rect(x1 - 0.8, x1, z0 + 7.4, z1 - 1.6), rect(x0 + 1.6, -205.0, z1 - 0.8, z1),
              rect(-197.0, x1 - 1.6, z1 - 0.8, z1)):
        _rail(b, q, y, bamboo, "#8a5a2a", 3.4)
    b.box([-201.0, y + 1.8, 77.0], [12.0, 3.6, 2.2], bamboo, decal="icederby_boards")
    b.box([-201.0, y + 3.8, 77.0], [13.0, 0.4, 3.0], "#8a5a2a")
    for k in range(4):
        b.box([-205.6 + k * 3.0, y + 4.5, 77.0], [1.0, 1.0, 1.0], "#7a4a2a")
        b.box([-205.6 + k * 3.0 + 0.3, y + 5.4, 77.0], [0.2, 1.0, 0.2], (RED, YELLOW, TEAL, PINK)[k], collide=False)
        b.box([-206.0 + k * 3.4, y + 1.0, 73.6], [1.5, 2.0, 1.5], (RED, YELLOW, TEAL, PINK)[k])
    # two totems at the front, each three faces high, all alarmed
    for px in (x0 - 0.2, x1 + 0.2):
        for k, c in enumerate(("#c85a2a", "#2a9a8a", "#e8b03a")):
            yy = 1.9 + k * 3.8
            b.box([px, yy, z0 - 1.8], [3.0, 3.7, 3.0], c)
            for dx in (-0.7, 0.7):
                _neon(b, [px + dx, yy + 0.7, z0 - 3.34], [0.6, 0.6, 0.12], "#fff2c0")
            b.box([px, yy - 0.8, z0 - 3.36], [1.6, 1.1, 0.16], BLACK, collide=False)
            b.box([px, yy - 0.4, z0 - 3.42], [1.2, 0.3, 0.2], WHITE, collide=False)
        FIRES.append((px, 11.4, z0 - 1.8))
    for px, pz in ((-184.6, 70.0), (-216.4, 80.0)):
        s.reserve(rect(px - 1.6, px + 1.6, pz - 1.6, pz + 1.6))
        _palm(b, px, 0.0, pz, 1.9)
    # the flamingo, in its paddling pool, which has frozen
    b.box([-195.0, y + 0.5, 71.4], [6.0, 1.0, 5.0], "#3ac8e8")
    b.box([-195.0, y + 0.86, 71.4], [5.0, 0.4, 4.0], ICE_CLEAR)
    b.box([-195.0, y + 2.6, 71.4], [2.0, 1.4, 2.8], "#ff7ab0")
    b.box([-195.0, y + 4.2, 70.0], [0.6, 2.8, 0.6], "#ff7ab0")
    b.box([-195.0, y + 5.6, 69.6], [0.7, 0.7, 1.4], "#ff7ab0")
    b.box([-195.0, y + 1.5, 71.4], [0.3, 1.0, 0.3], "#ff7ab0")
    _plinth_sign(b, -201.0, 9.4, z0 - 2.2, "THE FROZEN COCONUT", "z-", 15.0, 1.8, "#7a3a1e", "#ffe08a", False)
    _glow(b, -201.0, y, 73.0, 22.0, 16.0, "warm")


def _jail(b: Area, s: Surfaces) -> None:
    """CATCH & RELEASE, the county jail: one desk, one cell, and a hole in
    the wall where the last prisoner released himself."""
    r = rect(-180.0, -162.0, 66.0, 84.0)
    x0, x1, z0, z1 = r
    y, top = _shack(b, s, r, "#8a96b4", h=10.8, trim="#5a6688", clad="icederby_blocks", roof="flat", under="#5a6688",
                    floor="#6a7690", doors={"z-": [(-178.0, -171.0)], "x+": [(75.0, 82.0)]},
                    windows={"x-": [(69.0, 73.0, 5.0, 8.0)]})
    _plinth_sign(b, -171.0, 10.6, z0 - 0.36, "CATCH & RELEASE - COUNTY JAIL", "z-", 16.0, 1.6, "#2a3a6a", WHITE)
    # the bars across the middle, their door swung open
    for k in range(9):
        x = -178.6 + k * 1.3
        if k < 4:
            b.box([x, y + 4.6, 75.0], [0.3, 9.2, 0.3], "#c8d4e2", material="metal")
    b.box([-176.8, y + 9.0, 75.0], [4.6, 0.4, 0.5], "#c8d4e2", material="metal")
    b.box([-176.8, y + 0.4, 75.0], [4.6, 0.8, 0.5], "#c8d4e2", material="metal")
    for k in range(5):
        b.box([-174.0, y + 4.4, 76.0 + k * 1.1], [0.3, 8.8, 0.3], "#c8d4e2", material="metal")
    b.box([-174.0, y + 8.7, 78.2], [0.5, 0.4, 5.0], "#c8d4e2", material="metal")
    # the bunk, a tally on the wall, bricks round the way he went
    b.box([-177.4, y + 1.4, 79.6], [3.0, 0.6, 6.4], WOOD_LIGHT)
    b.box([-177.4, y + 1.9, 80.0], [2.8, 0.4, 5.6], "#c8c0a8")
    for dx, dz, w in ((2.0, 74.0, 1.6), (3.6, 76.6, 2.0), (2.6, 82.8, 1.4), (4.4, 80.0, 1.8)):
        b.box([x1 + dx, 0.6, dz], [w, 1.2, w], "#8a96b4")
    b.box([-166.0, y + 1.5, 70.0], [5.4, 3.0, 2.8], "#7a4a2a")
    b.box([-166.0, y + 3.2, 70.0], [6.0, 0.4, 3.2], "#8a5a34")
    b.box([-167.0, y + 3.8, 70.0], [1.6, 0.8, 1.6], WHITE)
    _face(b, x1 - 0.8, y + 6.0, 70.0, 5.0, 4.0, "x-", "icederby_poster3", CREAM)
    _glow(b, -170.0, y, 74.0, 15.0, 15.0, "warm")


def _upside(b: Area, s: Surfaces) -> None:
    """The house that somebody delivered the wrong way up, and lived in: you
    walk in over the ceiling; the table is laid overhead."""
    r = rect(-139.0, -119.0, 71.0, 89.0)
    x0, x1, z0, z1 = r
    cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    s.reserve(rect(x0 - 1.4, x1 + 1.4, 62.4, 97.0))
    wallc, roofc = "#ffd84a", "#c83a2a"
    fl = 5.6
    # the roof, ridge down in the snow, each tier wider than the last
    for k, w in enumerate((5.0, 9.6, 14.2, 18.8)):
        slab(b, rect(cx - w / 2.0, cx + w / 2.0, z0 - 0.6, z1 + 0.6), (k + 1) * 1.25, 1.25, roofc if k % 2 else "#a82c20")
    slab(b, rect(x0 - 0.8, x1 + 0.8, z0 - 0.8, z1 + 0.8), fl, 0.6, WHITE)
    top = fl + 10.6
    n0 = len(b.parts)
    holed_wall(b, "x", z0 + 0.4, 0.8, x0 + 0.8, x1 - 0.8, fl, top, wallc, holes=[(cx - 3.6, cx + 3.6, 0.0, fl + 8.8)])
    holed_wall(b, "x", z1 - 0.4, 0.8, x0 + 0.8, x1 - 0.8, fl, top, wallc, holes=[(cx - 3.6, cx + 3.6, 0.0, fl + 8.8)])
    for at in (x0 + 0.4, x1 - 0.4):
        holed_wall(b, "z", at, 0.8, z0, z1, fl, top, wallc, holes=[(z0 + 5.0, z1 - 5.0, fl + 3.4, fl + 7.2)])
    _clad(b, n0, "icederby_boards")
    for at, out in ((x0 + 0.4, -1.0), (x1 - 0.4, 1.0)):
        _glaze(b, "z", at, z0 + 5.0, z1 - 5.0, fl + 3.4, fl + 7.2, 0.8, WHITE, "#ffa648", 0.4, (1, 1), 0.0)
    for at in (z0 + 0.4, z1 - 0.4):
        _jambs(b, "x", at, cx - 3.6, cx + 3.6, fl, fl + 8.8, 0.8, WHITE, 0.5)
    # its underside, uppermost: joists, a doorstep, the drain, a mat
    slab(b, _grow(r, 0.4), top + 0.9, 0.9, "#8a6a4a")
    for k in range(5):
        b.box([x0 + 2.0 + k * 4.0, top + 1.3, cz], [0.8, 0.8, z1 - z0], WOOD_DARK)
    b.box([cx, top + 1.5, z0 + 2.0], [6.0, 1.2, 3.0], ROCK)
    b.box([x1 - 3.0, top + 2.6, z1 - 4.0], [1.2, 3.4, 1.2], STEEL, material="metal")
    # snow ramps up to both ends, where the attic windows were
    for a, c in ((63.0, z0 - 0.8), (96.6, z1 + 0.8)):
        flight(b, "z", a, c, cx - 4.6, cx + 4.6, 0.0, fl, SNOW_HI, fill=0.0, rise=1.45, studs=True)
    # inside: a ceiling rose underfoot, its lamp standing up out of it; the
    # rug, the table, the chairs and the telly overhead
    b.box([cx - 5.6, fl + 0.15, cz], [2.6, 0.3, 2.6], WHITE)
    b.box([cx - 5.6, fl + 1.6, cz], [0.2, 2.6, 0.2], BLACK)
    _neon(b, [cx - 5.6, fl + 3.4, cz], [1.6, 1.4, 1.6], "#ffe0a0", collide=True)
    slab(b, rect(cx - 3.0, cx + 7.0, cz - 5.0, cz + 5.0), top, 0.14, "#2a7ac8", collide=False)
    b.box([cx + 2.0, top - 2.4, cz], [6.0, 0.4, 4.4], WOOD_LIGHT)
    for dx in (-2.4, 2.4):
        for dz in (-1.6, 1.6):
            b.box([cx + 2.0 + dx, top - 1.2, cz + dz], [0.5, 2.2, 0.5], WOOD)
    b.box([cx + 2.0, top - 2.8, cz], [1.6, 0.4, 1.6], WHITE, collide=False)
    b.box([cx + 7.4, top - 1.4, cz - 4.0], [2.6, 2.6, 3.4], "#3a3f52", collide=False)
    _neon(b, [cx + 6.04, top - 1.4, cz - 4.0], [0.12, 1.8, 2.6], "#8ac8ff")
    wall_sign(b, cx, fl + 9.9, z0 - 0.36, 10.0, 1.4, sign_decal("THIS WAY UP", WHITE, RED, 7.1), "z-", WHITE)
    _glow(b, cx, fl, cz, 16.0, 14.0, "warm")


def _radio(b: Area, s: Surfaces) -> None:
    """WORM 98.6, the voice of the lake: a desk, a red light, a mast."""
    r = rect(-113.0, -98.0, 67.0, 82.0)
    x0, x1, z0, z1 = r
    y, top = _shack(b, s, r, "#2a8a7a", h=10.4, trim=CREAM, roof="x", tiers=3, rise=1.3, under="#1c4a44", floor="#4a3a5a",
                    doors={"z-": [(-109.0, -102.0)], "x+": [(74.0, 81.0)]},
                    windows={"x-": [(70.0, 77.0)], "z+": [(-109.0, -102.0)]})
    _plinth_sign(b, -105.5, 10.7, z0 - 0.36, "WORM 98.6 FM", "z-", 11.0, 1.6, "#1c2c5c", "#ffe08a", True)
    b.box([-105.5, y + 1.7, 78.0], [8.0, 3.4, 2.8], "#7a4a2a")
    b.box([-105.5, y + 3.6, 78.0], [8.6, 0.4, 3.4], "#c8d4e2", material="metal")
    b.box([-106.6, y + 4.6, 77.4], [0.3, 1.8, 0.3], BLACK)
    b.box([-106.6, y + 5.7, 77.0], [0.9, 0.9, 1.4], "#c8d4e2", material="metal")
    for dx in (1.0, 3.0):
        b.box([-105.5 + dx, y + 3.95, 78.0], [1.6, 0.3, 1.6], BLACK)
    _neon(b, [-105.5, y + 9.2, 81.1], [4.4, 1.4, 0.24], NEON_RED, decal=sign_decal("ON AIR", "#d8201a", WHITE, 3.1))
    # the mast, lattice, three lamps up it (they blink: a rig)
    mx, mz = -105.0, 88.0
    s.reserve(rect(mx - 3.0, mx + 3.0, mz - 3.0, mz + 3.0))
    b.box([mx, 0.6, mz], [5.0, 1.2, 5.0], ROCK)
    for dx in (-1.3, 1.3):
        for dz in (-1.3, 1.3):
            b.box([mx + dx, 21.2, mz + dz], [0.4, 40.0, 0.4], RED if dx * dz > 0 else WHITE, material="metal")
    for k in range(8):
        b.box([mx, 5.0 + k * 5.0, mz], [3.0, 0.4, 3.0], WHITE if k % 2 else RED, material="metal")
    SPOT["mast"] = [mx, 41.6, mz]
    _glow(b, -105.5, y, 74.0, 13.0, 11.0, "red")


def _sushi(b: Area, s: Surfaces) -> None:
    """RAW DEAL SUSHI: one hole in the floor, one belt round it (it goes
    round: a rig).  You cannot get it fresher; people have stopped trying."""
    r = rect(-84.0, -64.0, 67.0, 83.0)
    x0, x1, z0, z1 = r
    y, top = _shack(b, s, r, "#c82e3a", h=10.6, trim="#2a1a1a", roof="x", tiers=4, rise=1.2, under="#2a2a3a", floor="#e8c890",
                    eave=1.6, doors={"z-": [(-80.0, -68.0)], "z+": [(-78.0, -70.0)]},
                    windows={"x-": [(71.0, 79.0)], "x+": [(71.0, 79.0)]}, light="#ffe0a0")
    _plinth_sign(b, -74.0, 10.7, z0 - 0.36, "RAW DEAL SUSHI", "z-", 14.0, 1.6, "#2a1a1a", "#ff8a8a", True)
    for k in range(5):
        b.box([-79.0 + k * 2.5, y + 7.94, z0 - 0.2], [2.3, 1.6, 0.14], "#1c2c5c" if k % 2 else WHITE, collide=False)
    # the counter, square, round the hole
    for q in (rect(-80.0, -68.0, 73.2, 74.8), rect(-80.0, -68.0, 79.2, 80.4), rect(-80.0, -78.4, 74.8, 79.2),
              rect(-69.6, -68.0, 74.8, 79.2)):
        slab(b, q, y + 3.0, 3.0, "#7a3a1e")
    SPOT["sushi"] = [-74.0, y + 3.0, 76.9]
    b.box([-74.0, y + 0.2, 77.0], [4.6, 0.4, 3.4], PALACE_HI)
    _neon(b, [-74.0, y + 0.44, 77.0], [2.4, 0.14, 2.0], WATER_LIT)
    for x in (-83.0, -65.0):
        for dz in (0.0, 5.0):
            _neon(b, [x + (0.6 if x < -74 else -0.6), top - 1.6, 72.4 + dz], [1.3, 1.9, 1.3], "#ff5a3a")
            b.box([x + (0.6 if x < -74 else -0.6), top - 0.4, 72.4 + dz], [0.3, 0.9, 0.3], BLACK, collide=False)
    _glow(b, -74.0, y, 71.0, 17.0, 7.0, "red")


# ----------------------------------------------------- south of Tip-Up Lane
def _library(b: Area, s: Surfaces) -> None:
    """COLD READS: the lending library.  Overdue books are thawed."""
    r = rect(-212.0, -194.0, -80.0, -63.0)
    x0, x1, z0, z1 = r
    y, top = _shack(b, s, r, "#7a3a5a", h=11.0, trim=CREAM, roof="x", tiers=5, rise=1.3, under="#4a2a3a", floor="#8a5a3a",
                    doors={"z+": [(-207.0, -199.0)], "x-": [(-78.0, -71.0)]},
                    windows={"x+": [(-76.0, -68.0)], "z-": [(-206.0, -200.0)]}, pipe=(-197.0, -77.0))
    _plinth_sign(b, -203.0, 11.0, z1 + 0.36, "COLD READS", "z+", 11.0, 1.6, "#4a2a3a", "#ffe0b0")
    for z, w in ((-78.2, 5.0), (-68.0, 5.0)):
        b.box([-196.2, y + 4.0, z], [2.2, 8.0, w], WOOD_DARK)
        for k in range(3):
            _face(b, -197.3, y + 1.7 + k * 2.5, z, w - 0.6, 1.9, "x-", "icederby_books", "#c8a070")
    b.box([-207.4, y + 4.0, -64.9], [6.0, 8.0, 2.0], WOOD_DARK)
    for k in range(3):
        _face(b, -207.4, y + 1.7 + k * 2.5, -65.9, 5.4, 1.9, "z-", "icederby_books", "#c8a070")
    _table(b, -203.0, y, -74.0, 5.0, 3.4)
    b.box([-203.6, y + 2.95, -74.0], [1.8, 0.3, 1.4], CREAM)
    _neon(b, [-201.4, y + 3.3, -74.0], [0.7, 1.0, 0.7], "#ffd070", collide=True)
    _glow(b, -203.0, y, -72.0, 14.0, 13.0, "warm")


def _no_fishing(b: Area, s: Surfaces) -> None:
    """The shack covered in NO FISHING signs.  He is on the roof, fishing
    (a rig)."""
    r = rect(-240.0, -225.0, -80.0, -65.0)
    x0, x1, z0, z1 = r
    s.reserve(_grow(r, 1.4))
    n0 = len(b.parts)
    slab(b, _grow(r, -0.4), 0.5, 0.5, LOG_DARK)
    slab(b, r, 10.4, 9.9, "#e8743a")
    _clad(b, n0, "icederby_boards")
    slab(b, _grow(r, 0.8), 11.0, 0.6, "#5a3a2a")
    slab(b, _grow(r, 0.5), 11.6, 0.6, SNOW_HI, studs=True)
    d = sign_decal("NO FISHING", WHITE, RED, 2.6)
    for x, yy, z, f, w in ((-235.6, 7.6, z1, "z+", 5.2), (-229.0, 5.0, z1, "z+", 5.2), (-235.0, 2.8, z1, "z+", 4.4),
                           (x1, 7.4, -76.4, "x+", 5.2), (x1, 4.2, -69.6, "x+", 5.2), (x0, 6.6, -72.0, "x-", 5.2)):
        _face(b, x, yy, z, w, w / 2.6, f, d, WHITE, d=0.3, collide=True)
    b.box([-232.5, 12.1, -66.8], [3.0, 1.0, 2.6], "#3a8ac8")
    SPOT["angler"] = [-232.5, 12.6, -66.4]
    _neon(b, [-232.5, 0.62, -62.4], [2.2, 0.12, 2.2], WATER_LIT)
    b.box([-232.5, 0.28, -62.4], [3.8, 0.56, 3.8], PALACE_HI)
    s.reserve(rect(-234.6, -230.4, -64.4, -60.4))


def _gas(b: Area, s: Surfaces) -> None:
    """LAST GAS BEFORE OPEN WATER: a canopy, two pumps, a price in fish."""
    r = rect(-186.0, -164.0, -82.0, -62.0)
    s.reserve(r)
    slab(b, r, 0.4, 0.4, "#7f98c4", studs=True)
    for x in (-183.0, -167.0):
        b.box([x, 6.6, -70.0], [1.4, 12.4, 1.4], WHITE)
    slab(b, rect(-187.0, -163.0, -77.0, -61.0), 14.6, 1.8, "#d8323a")
    slab(b, rect(-186.4, -163.6, -76.4, -61.6), 15.2, 0.6, SNOW_HI)
    for z in (-77.1, -60.9):
        b.box([-175.0, 13.7, z], [24.0, 0.7, 0.2], WHITE)
    _face(b, -175.0, 13.7, -60.8, 20.0, 1.6, "z+", sign_decal("LAST GAS BEFORE OPEN WATER", "#d8323a", WHITE, 12.5), "#d8323a", d=0.2)
    _neon(b, [-175.0, 12.7, -69.0], [18.0, 0.3, 3.0], "#fff2d0")
    _glow(b, -175.0, 0.4, -69.0, 24.0, 18.0, "warm")
    for x, c in ((-179.0, "#ffce3a"), (-171.0, "#3ac8a0")):
        b.box([x, 0.8, -70.0], [4.0, 0.8, 3.0], WHITE)
        b.box([x, 3.8, -70.0], [2.6, 5.2, 1.9], c)
        b.box([x, 6.9, -70.0], [2.0, 1.2, 1.6], WHITE)
        _neon(b, [x, 8.0, -70.0], [1.5, 1.2, 1.5], "#fff2c0", collide=True)
        _face(b, x, 4.7, -69.05, 1.8, 1.8, "z+", "icederby_gauge", CREAM)
        b.box([x + 1.5, 3.2, -69.6], [0.4, 2.4, 0.4], BLACK)
    # the kiosk, shut; the drums; the price
    q = rect(-184.0, -174.0, -81.4, -77.2)
    slab(b, q, 9.4, 9.0, "#f4f8ff")
    slab(b, _grow(q, 0.5), 10.0, 0.6, SNOW_HI)
    _face(b, -179.0, 5.0, q[3], 7.0, 3.6, "z+", "icederby_hatch", "#ffcf7a", material="neon")
    b.box([-188.6, 7.0, -62.0], [0.8, 14.0, 0.8], STEEL_DARK, material="metal")
    wall_sign(b, -188.6, 14.6, -62.0, 5.4, 5.0, sign_decal("GAS 3 FISH A GALLON", YELLOW, BLACK, 1.1), "z+", YELLOW)
    s.reserve(rect(-189.6, -187.6, -63.0, -61.0))
    barrel_spot(b, -168.0, 0.4, -79.0)


def _odds(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The rest of it: Dr. Pike the dentist, the ice-cream van, the pop-up
    tents of the weekend people, and the lighthouse (in case of boats) where
    Perch Avenue runs out."""
    # the dentist: a tooth on the roof
    r = rect(-138.0, -123.0, -78.0, -63.0)
    s.reserve(_grow(r, 1.6))
    n0 = len(b.parts)
    slab(b, _grow(r, -0.4), 0.5, 0.5, LOG_DARK)
    slab(b, r, 10.0, 9.5, "#8ad8c8")
    _clad(b, n0, "icederby_boards")
    slab(b, _grow(r, 0.8), 10.6, 0.6, "#2a6a6a")
    slab(b, _grow(r, 0.4), 11.2, 0.6, SNOW_HI, studs=True)
    b.box([-130.5, 14.0, -70.5], [6.4, 5.6, 5.4], WHITE)
    for dx in (-1.9, 1.9):
        b.box([-130.5 + dx, 17.4, -70.5], [2.4, 1.6, 4.6], WHITE)
        b.box([-130.5 + dx * 0.7, 14.6, -67.74], [0.9, 0.9, 0.12], BLACK, collide=False)
    _face(b, -130.5, 12.6, -67.8, 2.6, 0.6, "z+", "", RED)
    _face(b, -134.0, 4.9, -63.0, 4.6, 8.0, "z+", "icederby_door", CREAM)
    _face(b, -127.4, 5.6, -63.0, 5.4, 4.4, "z+", "icederby_window", "#ffb850", material="neon")
    _face(b, -123.0, 5.6, -70.5, 5.4, 4.4, "x+", "icederby_window", "#ffb850", material="neon")
    wall_sign(b, -128.6, 9.0, -62.64, 9.0, 1.5, sign_decal("DR. PIKE, DENTIST", WHITE, TEAL, 6.0), "z+", WHITE)
    # the van
    vx, vz = -103.0, -72.0
    s.reserve(rect(vx - 9.0, vx + 9.0, vz - 5.0, vz + 5.0))
    b.box([vx, 1.6, vz], [15.0, 1.4, 5.4], "#1c2030")
    b.box([vx - 1.6, 5.6, vz], [11.4, 6.6, 6.6], "#ffb8d8")
    b.box([vx + 5.8, 4.2, vz], [3.6, 3.8, 6.2], "#ffb8d8")
    b.box([vx + 5.0, 6.8, vz], [2.4, 2.0, 5.8], "#1c2c44")
    b.box([vx - 1.6, 9.2, vz], [11.0, 0.6, 6.2], SNOW_HI)
    for k, (w, c) in enumerate(((1.4, "#d8a050"), (2.4, "#d8a050"), (3.4, "#fff2f8"), (2.6, "#ffd0e4"), (1.4, "#fff2f8"))):
        b.box([vx - 3.0, 10.3 + k * 1.6, vz], [w, 1.6, w], c)
    b.box([vx - 3.0, 18.2, vz], [0.9, 0.9, 0.9], RED)
    _face(b, vx - 2.0, 6.0, vz + 3.3, 6.0, 3.2, "z+", "icederby_hatch", "#ffcf7a", material="neon")
    b.box([vx - 2.0, 4.2, vz + 3.8], [6.6, 0.3, 1.2], WHITE)
    wall_sign(b, vx - 1.6, 8.5, vz + 3.6, 10.0, 1.2, sign_decal("ICE CREAM (WHY NOT)", "#ffb8d8", "#c82e6a", 8.3), "z+", "#ffb8d8")
    for dx in (-5.4, 5.0):
        for dz in (-3.0, 3.0):
            b.box([vx + dx, 1.4, vz + dz], [2.8, 2.8, 1.0], BLACK)
    # pop-up tents, lit from inside, each with a hole of its own
    spots = ((-88.0, -69.0, RED), (-77.0, -78.0, BLUE), (-60.0, -68.0, ORANGE), (-54.0, -80.0, GREEN),
             (-198.0, -40.0, BLUE), (-184.0, -41.0, ORANGE), (-170.6, -40.0, RED), (-128.0, 97.0, GREEN),
             (-216.0, 97.0, ORANGE), (-172.0, 97.0, BLUE))
    for k, (x, z, c) in enumerate(spots):
        q = rect(x - 4.0, x + 4.0, z - 4.0, z + 4.0)
        if _hits(q, s.laid):
            continue
        s.reserve(_grow(q, 1.0))
        b.box([x, 3.8, z], [8.0, 7.6, 8.0], c)
        for w, yy in ((6.4, 8.0), (3.6, 8.7)):
            b.box([x, yy, z], [w, 0.8, w], c)
        b.box([x, 9.3, z], [2.6, 0.4, 2.6], SNOW_HI)
        for dx in (-3.8, 3.8):
            for dz in (-4.06, 4.06):
                b.box([x + dx, 3.8, z + dz], [0.4, 7.6, 0.2], WHITE)
        f = "z+" if z < 60.0 else "z-"
        _face(b, x, 3.6, z + (4.0 if f == "z+" else -4.0), 4.6, 5.8, f, "icederby_tentdoor", "#ffb850", material="neon")
        _glow(b, x, 0.0, z + (8.0 if f == "z+" else -8.0), 11.0, 7.0, "warm")
    # the lighthouse at the end of the avenue
    lx, lz = -250.0, -10.0
    s.reserve(rect(lx - 5.6, lx + 5.6, lz - 5.6, lz + 5.6))
    b.box([lx, 1.0, lz], [10.0, 2.0, 10.0], ROCK, studs=True)
    yy = 2.0
    for k in range(5):
        w = 7.4 - k * 0.7
        _wrap(b.box([lx, yy + 2.6, lz], [w, 5.2, w], RED if k % 2 else WHITE, decal="icederby_boards"))
        yy += 5.2
    b.box([lx, yy + 0.4, lz], [7.4, 0.8, 7.4], "#2a3a5c")
    for dx, dz, w, d in ((-3.4, 0.0, 0.4, 7.2), (3.4, 0.0, 0.4, 7.2), (0.0, -3.4, 6.4, 0.4), (0.0, 3.4, 6.4, 0.4)):
        b.box([lx + dx, yy + 1.7, lz + dz], [w, 1.8, d], "#2a3a5c", material="metal")
    _neon(b, [lx, yy + 2.6, lz], [3.0, 3.6, 3.0], "#fff2b0", collide=True)
    b.box([lx, yy + 5.0, lz], [5.0, 1.2, 5.0], RED)
    b.box([lx, yy + 6.1, lz], [3.4, 1.0, 3.4], SNOW_HI)
    SPOT["lighthouse"] = [lx, yy + 2.6, lz]
    _face(b, lx + 3.7, 5.0, lz, 5.0, 2.0, "x+", sign_decal("IN CASE OF BOATS", WHITE, RED, 2.5), WHITE, d=0.2, collide=True)


# ============================================================= the Groaner
CAVE = rect(-203.0, -189.0, -117.0, -91.0)        # the way through the ridge to the plane
RIDGE_PASSES = ((-161.0, -139.0), (-86.0, -66.0))
CRACKS: List[Tuple[float, float, float]] = []      # where the ice groans and glows, for the rigs
FROST = ("#a8dcf4", "#c4eafa", "#8accec", "#d8f2fc")


def _groaner(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The Groaner: the pressure ridge where the two halves of the lake lean
    on each other, plates of ice shoved up in steps to twice a man's height
    and slabs stood on end along the top.  Two passes and a cave through it;
    you can climb it anywhere."""
    x = -246.0
    k = 0
    while x < -52.0:
        w = 8.0
        c = (x + w / 2.0)
        in_pass = any(a - 0.1 < x + w and e + 0.1 > x for a, e in RIDGE_PASSES)
        in_cave = CAVE[0] - 4.1 < x + w and CAVE[1] + 4.1 > x
        if in_pass or in_cave:
            x += 2.0
            continue
        end = min([abs(c - e) for p in RIDGE_PASSES for e in p] + [abs(c + 248.0), abs(c + 50.0)])
        levels = max(2, min(6, 2 + int(end / 7.0) + rng.choice((0, 0, 1))))
        if abs(c + 196.0) < 30.0:
            levels = 6
        zc = -104.0 + 2.5 * math.sin(c / 17.0)
        y = 0.0
        for j in range(levels):
            half = 11.0 - 1.75 * j + rng.uniform(-0.5, 0.5)
            q = rect(x, x + w, round(zc - half, 1), round(zc + half, 1))
            if j == 0:
                s.reserve(_grow(q, 0.2))
            slab(b, q, y + 2.0, 2.0, FROST[(k + j) % 4] if j < levels - 1 else SNOW_HI, studs=True)
            y += 2.0
        # slabs stood on end along the crest, their edges alight
        for j in range(rng.choice((1, 2))):
            sx, sh = x + 2.0 + j * 3.6 + rng.uniform(0.0, 0.8), rng.uniform(2.4, 5.4)
            sw, sd = rng.uniform(1.4, 2.6), rng.uniform(0.8, 1.4)
            sz = zc + rng.uniform(-1.6, 1.6)
            b.box([sx, y + sh / 2.0, sz], [sw, sh, sd], FROST[(k + j + 1) % 4])
        if k % 3 == 0:
            b.box([c, 0.5, zc + 11.9], [5.0, 1.0, 1.6], FROST[k % 4])
            CRACKS.append((c, 1.2, zc + 11.4))
        x += w
        k += 1
    # the cave: two walls, a roof over it, blue light in the ice
    x0, x1, z0, z1 = CAVE
    s.reserve(rect(x0 - 5.0, x1 + 5.0, z0, z1))
    for a, c2 in ((x0 - 5.0, x0), (x1, x1 + 5.0)):
        for j, inset in enumerate((0.0, 1.6, 3.0, 4.2, 5.2, 6.0)):
            slab(b, rect(a, c2, z0 + inset, z1 - inset), 2.0 * (j + 1), 2.0, FROST[(j + int(a) // 5) % 4], studs=True)
    for j, (inset, h) in enumerate(((3.4, 1.6), (5.0, 1.6), (6.8, 1.6))):
        slab(b, rect(x0 - 5.0 + 1.8 * j, x1 + 5.0 - 1.8 * j, z0 + inset, z1 - inset), 12.0 + 1.6 * (j + 1), h,
             (FROST[1], FROST[3], SNOW_HI)[j], studs=True)
    slab(b, rect(x0, x1, z0, z1), 0.35, 0.35, "#7fc4e4", studs=True)
    for zz in (-111.0, -104.0, -97.0):
        for px, sg in ((x0, 1.0), (x1, -1.0)):
            _neon(b, [px + sg * 0.08, 4.8, zz], [0.16, 6.4, 0.5], NEON_CYAN)
            _neon(b, [px + sg * 0.08, 6.6, zz + 1.6], [0.16, 2.6, 0.4], "#8affd8")
        _neon(b, [(x0 + x1) / 2.0, 11.92, zz], [8.0, 0.2, 0.6], NEON_CYAN)
        _glow(b, (x0 + x1) / 2.0, 0.35, zz, 14.0, 9.0, "cyan")
    for zz in (z0 + 3.2, z1 - 3.2):
        _icicles(b, "x", zz, x0 + 0.6, x1 - 0.6, 12.0, rng, 1.7)
    _flag_sign(b, x1 + 6.6, z1 + 1.2, "THE GROANER", "z+", NAVY, "#8affd8", 0.0, 7.0, 7.4)
    b.landmark(-110.0, -104.0, "the Groaner", "pcr")
    b.landmark(-196.0, -104.0, "the blue cave", "er")


# ============================================================ the ski plane
def _plane(b: Area, s: Surfaces) -> None:
    """Flight 6, Harrow Air: a ski plane that landed on its nose.  In at the
    cargo door and up the inside of it, seat by seat, to the open tail; the
    broken wing lies down to the ice like a ramp."""
    cx = PLANE[0]
    hw, t = 5.6, 0.8
    red, cream = "#e23a34", "#f4f0e4"
    # the furrow it ploughed, the snow it stopped in
    s.lay(rect(cx - 6.4, cx + 6.4, -176.0, -130.0), 0.2, "#5a94c4", studs=True)
    for sg in (-1.0, 1.0):
        for k in range(5):
            z = -172.0 + k * 8.6
            q = rect(cx + sg * 9.0 - 2.4, cx + sg * 9.0 + 2.4, z - 3.9, z + 3.9)
            slab(b, q, 1.4 + (k % 2) * 0.6, 1.4 + (k % 2) * 0.6, SNOW if k % 2 else SNOW_HI, studs=True)
            s.reserve(q)
    # the fuselage, in seven lengths, each a step higher than the last
    z0, seg, lift = -222.0, 6.6, 2.0
    s.reserve(rect(cx - 9.0, cx + 9.0, -238.0, -176.0))
    for k in range(7):
        a, e = z0 + seg * k, z0 + seg * (k + 1)
        y = 0.8 + lift * k
        c = cream if k % 3 else red
        half = hw if k < 5 else hw - 0.6 * (k - 4)
        slab(b, rect(cx - half, cx + half, a, e), y, 1.2 if k else 0.8, "#6a7688", studs=True)
        if k > 1:
            slab(b, rect(cx - half + 0.4, cx + half - 0.4, a, e), y - 1.2, 1.4, red)
        for sg in (-1.0, 1.0):
            if k == 1 and sg > 0:
                continue                              # the cargo door
            at = cx + sg * (half - t / 2.0)
            _wrap(b.box([at, y + 1.9, (a + e) / 2.0], [t, 3.8, seg], c, decal="icederby_tin"))
            b.box([at, y + 7.8, (a + e) / 2.0], [t, 3.4, seg], c)
            b.box([at, y + 4.95, (a + e) / 2.0], [t * 0.4, 2.3, seg - 1.0], "#ffb860", material="neon", alpha=0.42)
            for zz in (a + 0.25, e - 0.25):
                b.box([at, y + 4.95, zz], [t, 2.3, 0.5], c)
        slab(b, rect(cx - half, cx + half, a, e), y + 10.5, 1.0, red if k % 3 == 0 else cream)
        slab(b, rect(cx - half + 1.0, cx + half - 1.0, a + 0.2, e - 0.2), y + 11.0, 0.5, SNOW_HI, studs=True)
        if 1 < k < 6:
            for sg in ((-1.0,) if k % 2 else (1.0,)):
                b.box([cx + sg * (half - 2.2), y + 0.9, a + 3.6], [2.2, 1.8, 2.2], "#3a6ac8")
                b.box([cx + sg * (half - 2.2), y + 2.9, a + 2.3], [2.2, 3.4, 0.6], "#3a6ac8")
    # the snout, stove in, in its drift; the propeller is a rig
    b.box([cx, 4.6, z0 - 0.4], [hw * 2.0, 8.6, 0.8], red)
    b.box([cx, 8.0, z0 - 0.86], [8.0, 2.4, 0.2], "#1c2c44")
    b.box([cx, 3.6, z0 - 3.2], [8.0, 6.0, 5.0], red)
    b.box([cx, 3.0, z0 - 6.8], [5.6, 4.6, 2.6], "#3a4458", material="metal")
    SPOT["prop"] = [cx, 3.4, z0 - 8.6]
    _heap(b, cx - 6.0, z0 - 9.0, 9.0, 7.0, 0.0, 2, 1.3)
    s.reserve(rect(cx - 16.0, cx + 4.0, z0 - 17.0, z0 - 1.0))
    # the tail: an open hatch at the top of the aisle, the fin over it
    ty = 0.8 + lift * 6
    te = z0 + seg * 7
    b.box([cx, ty + 15.6, te - 3.0], [1.0, 9.6, 6.0], red)
    b.box([cx, ty + 15.6, te + 1.0], [1.02, 6.0, 2.4], cream)
    b.box([cx, ty + 11.6, te - 2.0], [21.0, 0.9, 5.0], cream)
    _face(b, cx + 0.5, ty + 16.8, te - 3.0, 5.4, 3.0, "x+", sign_decal("HARROW AIR", red, WHITE, 1.8), red)
    _face(b, cx - 0.5, ty + 16.8, te - 3.0, 5.4, 3.0, "x-", sign_decal("HARROW AIR", red, WHITE, 1.8), red)
    slab(b, rect(cx - 4.4, cx + 4.4, te, te + 5.0), ty, 0.8, "#6a7688", studs=True)
    for sg in (-1.0, 1.0):
        b.box([cx + sg * 4.0, ty / 2.0 - 0.4, te + 4.4], [0.8, ty - 0.8, 0.8], STEEL_DARK, material="metal")
    # the wings: over the third length; the port one whole, the other snapped
    # and lying in steps down to the ice
    wy = 0.8 + lift * 2 + 11.0
    wz0, wz1 = z0 + seg * 2 - 1.0, z0 + seg * 2 + 8.6
    slab(b, rect(cx - 36.0, cx + hw - 0.2, wz0, wz1), wy + 1.0, 1.0, red)
    slab(b, rect(cx - 35.4, cx + hw - 0.4, wz0 + 0.5, wz1 - 0.5), wy + 1.4, 0.4, SNOW_HI, studs=True)
    b.box([cx - 22.0, wy / 2.0 + 0.4, (wz0 + wz1) / 2.0], [1.2, wy - 0.8, 1.6], "#8a96a8", material="metal")
    b.box([cx - 22.0, 0.5, (wz0 + wz1) / 2.0], [3.4, 1.0, 12.0], RED)
    s.reserve(rect(cx - 24.0, cx - 20.0, wz0 - 2.0, wz1 + 2.0))
    n = 10
    for k in range(n):
        yy = wy + 1.0 - (k + 1) * (wy + 0.4) / (n + 0.5)
        q = rect(cx + hw + 3.4 * k, cx + hw + 3.4 * (k + 1), wz0, wz1)
        slab(b, q, yy, 1.0 if yy > 1.0 else yy, red if k % 2 else cream, studs=True)
        if yy <= 6.4:
            s.reserve(_grow(q, 0.2))
    _neon(b, [cx - 36.2, wy + 0.5, wz0 + 1.4], [0.5, 0.6, 1.0], NEON_RED)
    SPOT["plane_lights"] = [[cx - 36.4, wy + 0.5, wz0 + 1.4], [cx, ty + 20.8, te - 3.0]]
    supply_ammo(b, cx - 28.0, wy + 1.4, (wz0 + wz1) / 2.0, "z+")
    supply_med(b, cx - 3.4, 0.8, z0 + 2.4, "x+")
    barrel_spot(b, cx + 13.0, 0.0, -224.0)
    # luggage
    for k, (dx, z, c) in enumerate(((11.0, -188.0, "#8a5a2a"), (13.6, -185.0, "#3a8ac8"), (10.6, -183.2, "#e8a03a"))):
        b.box([cx + dx, 0.9, z], [2.8, 1.8, 1.4], c)
        b.box([cx + dx, 1.95, z], [0.9, 0.3, 0.3], BLACK, collide=False)
        s.reserve(rect(cx + dx - 1.6, cx + dx + 1.6, z - 0.9, z + 0.9))
    b.landmark(cx, -204.0, "the ski plane", "scpe")


# ========================================================== the ice carvings
def _carved(b: Area, s: Surfaces, x: float, z: float, r: float, title: str, facing: str, glow: str) -> float:
    """A plinth of packed snow in two steps, a plate with the title on it, a
    light under it.  Returns the height to build on."""
    q = rect(x - r - 2.4, x + r + 2.4, z - r - 2.4, z + r + 2.4)
    s.reserve(_grow(q, 0.3))
    slab(b, q, 0.9, 0.9, SNOW, studs=True)
    slab(b, rect(x - r, x + r, z - r, z + r), 2.0, 1.1, SNOW_HI, studs=True)
    ox, oz = OUT[facing]
    wall_sign(b, x + ox * (r + 1.4), 1.9, z + oz * (r + 1.4), 7.6, 1.7, sign_decal(title, "#1c2c5c", WHITE, 4.5), facing, "#1c2c5c")
    _glow(b, x, 2.0, z, r * 2.2, r * 2.2, glow)
    _glow(b, x + ox * (r + 6.0), 0.0, z + oz * (r + 6.0), 15.0, 12.0, glow)
    tint = {"cyan": NEON_CYAN, "pink": NEON_PINK, "green": NEON_GREEN, "violet": "#a87aff", "warm": NEON_AMBER}[glow]
    for k in (-1.0, 1.0):
        px, pz = x + ox * (r + 0.7) + (k * (r - 0.6) if oz else 0.0), z + oz * (r + 0.7) + (k * (r - 0.6) if ox else 0.0)
        b.box([px, 1.3, pz], [1.3, 0.8, 1.3], BLACK)
        _neon(b, [px, 1.8, pz], [1.0, 0.24, 1.0], tint)
    return 2.0


# carved ice has lamps frozen into it, one colour to a piece
LAMPLIT = {"cyan": (0.30, 0.66, 0.92), "pink": (0.98, 0.42, 0.74), "green": (0.26, 0.86, 0.60),
           "violet": (0.60, 0.46, 1.0), "warm": (1.0, 0.68, 0.34)}


def _tinted(c: str, lamp: str, k: float = 0.92) -> str:
    """Ice of colour ``c`` with a lamp of that name inside it."""
    n = int(c[1:], 16)
    r = LAMPLIT[lamp]
    return "#%02x%02x%02x" % tuple(int(min(255, ((n >> s) & 255) * r[i] * k)) for i, s in enumerate((16, 8, 0)))


def _ice(b: Area, p, q, c: str = PALACE, alpha: float = 1.0, lamp: str = "cyan", **kw) -> Dict:
    """A block of carved ice, lit from inside."""
    if "material" not in kw:
        kw["material"] = "neon"
        c = _tinted(c, lamp)
    return _wrap(b.box(p, q, c, alpha=alpha, decal="icederby_ice", **kw))


def _lit(b: Area, n0: int, lamp: str = "cyan", k: float = 0.86) -> None:
    """Build everything added since part ``n0`` of lit blocks."""
    for part in b.parts[n0:]:
        if part["t"] == "box" and "dec" not in part and "a" not in part and "m" not in part:
            part["c"] = _tinted(part["c"], lamp, k)
            part["m"], part["dec"], part["dw"] = "neon", "icederby_lit", 1


def _sculptures(b: Area, s: Surfaces) -> None:
    """Sculpture Walk: what the carvers had finished, and what they had not."""
    s.lay(rect(-157.0, -143.0, -166.0, -80.0), 0.3, PACKED, studs=True)
    s.lay(rect(-143.0, -42.0, -166.0, -154.0), 0.3, PACKED, studs=True)
    s.lay(rect(-54.0, -42.0, -206.0, -166.0), 0.3, PACKED, studs=True)
    s.lay(rect(-42.0, -36.4, -206.0, -194.0), 0.3, PACKED, studs=True)
    hi, lo = PALACE_HI, PALACE_LO
    # --- the yeti, three times life size, or so they say
    x, z = -122.0, -138.0
    y = _carved(b, s, x, z, 7.0, "YETI (LIFE SIZE)", "z-", "cyan")
    for sg in (-1.0, 1.0):
        _ice(b, [x + sg * 2.8, y + 2.6, z], [4.0, 5.2, 5.0], lo, lamp="cyan")
        _ice(b, [x + sg * 2.8, y + 0.7, z - 3.2], [4.4, 1.4, 2.4], hi, lamp="cyan")
        _ice(b, [x + sg * 6.6, y + 13.4, z], [3.0, 7.0, 3.6], lamp="cyan")
        _ice(b, [x + sg * 7.4, y + 19.2, z], [3.0, 5.6, 3.2], hi, lamp="cyan")
        for k in range(3):
            _ice(b, [x + sg * 7.4 - 1.0 + k * 1.0, y + 22.8, z], [0.7, 1.8, 0.7], hi, lamp="cyan")
    _ice(b, [x, y + 8.6, z], [10.4, 7.0, 6.4], lamp="cyan")
    _ice(b, [x, y + 14.4, z], [10.2, 4.8, 6.2], hi, lamp="cyan")
    b.box([x, y + 11.0, z], [4.0, 12.0, 2.4], "#e8f8ff")
    SPOT["yeti"] = [x, y + 16.8, z]
    # --- a teapot, pouring
    x, z = -92.0, -138.0
    y = _carved(b, s, x, z, 6.0, "TEA FOR 200", "z-", "warm")
    _ice(b, [x, y + 1.0, z], [7.4, 2.0, 7.4], lo, lamp="warm")
    _ice(b, [x, y + 5.0, z], [10.0, 6.0, 9.4], lamp="warm")
    _ice(b, [x, y + 9.0, z], [7.6, 2.0, 7.2], hi, lamp="warm")
    _ice(b, [x, y + 10.6, z], [2.2, 1.2, 2.2], lo, lamp="warm")
    _ice(b, [x + 6.4, y + 5.4, z], [2.8, 2.0, 2.0], lamp="warm")
    _ice(b, [x + 8.4, y + 7.6, z], [1.8, 3.6, 1.8], hi, lamp="warm")
    _ice(b, [x + 9.8, y + 4.6, z], [0.9, 9.2, 0.9], WHITE, lamp="warm")
    for yy, h in ((7.6, 1.0), (3.6, 1.0)):
        _ice(b, [x - 6.4, y + yy, z], [3.0, h, 1.4], lo, lamp="warm")
    _ice(b, [x - 7.6, y + 5.6, z], [1.0, 3.0, 1.4], lo, lamp="warm")
    # --- a duck, with a crown
    x, z = -64.0, -138.0
    y = _carved(b, s, x, z, 6.0, "HER MAJESTY", "z-", "pink")
    _ice(b, [x, y + 3.0, z], [8.6, 6.0, 11.0], lamp="pink")
    _ice(b, [x, y + 6.4, z + 4.6], [5.0, 2.0, 3.4], lo, lamp="pink")
    for sg in (-1.0, 1.0):
        _ice(b, [x + sg * 4.8, y + 3.8, z + 0.6], [1.4, 3.4, 6.6], hi, lamp="pink")
        b.box([x + sg * 2.72, y + 10.6, z - 3.0], [0.2, 1.1, 1.1], BLACK, collide=False)
    _ice(b, [x, y + 9.4, z - 2.4], [5.4, 7.0, 5.6], hi, lamp="pink")
    b.box([x, y + 9.0, z - 6.4], [4.2, 1.2, 2.8], ORANGE)
    b.box([x, y + 13.3, z - 2.4], [4.4, 0.8, 4.4], BRASS, material="metal")
    for dx, dz in ((-1.9, -1.9), (1.9, -1.9), (-1.9, 1.9), (1.9, 1.9), (0.0, -1.9), (0.0, 1.9)):
        b.box([x + dx, y + 14.3, z - 2.4 + dz], [0.6, 1.4, 0.6], BRASS, material="metal")
    # --- a mammoth
    x, z = -124.0, -186.0
    y = _carved(b, s, x, z, 7.6, "MAMMOTH (FROM MEMORY)", "z+", "violet")
    for sx in (-3.6, 3.6):
        for sz in (-3.4, 3.4):
            _ice(b, [x + sx, y + 3.0, z + sz], [2.8, 6.0, 2.8], lo, lamp="violet")
    _ice(b, [x, y + 8.8, z], [10.4, 5.8, 12.4], lamp="violet")
    _ice(b, [x, y + 12.8, z - 0.6], [8.0, 2.4, 9.0], hi, lamp="violet")
    _ice(b, [x, y + 11.0, z + 7.6], [6.4, 6.4, 4.8], hi, lamp="violet")
    _ice(b, [x, y + 6.0, z + 10.0], [1.8, 6.4, 1.8], lamp="violet")
    _ice(b, [x, y + 2.8, z + 11.0], [1.6, 1.6, 2.6], lo, lamp="violet")
    for sg in (-1.0, 1.0):
        _ice(b, [x + sg * 4.4, y + 11.4, z + 6.6], [3.0, 4.0, 1.0], lo, lamp="violet")
        b.box([x + sg * 2.4, y + 6.6, z + 11.2], [1.0, 1.0, 3.6], WHITE)
        b.box([x + sg * 2.4, y + 7.8, z + 13.2], [1.0, 3.2, 1.0], WHITE)
        b.box([x + sg * 2.0, y + 12.0, z + 10.06], [0.7, 0.7, 0.16], BLACK, collide=False)
    # --- STILL LIFE: a block with somebody in it (it blinks: a rig)
    x, z = -92.0, -184.0
    y = _carved(b, s, x, z, 5.0, "STILL LIFE", "z+", "green")
    b.box([x, y + 2.0, z], [2.0, 2.0, 1.1], "#3f63a8")
    b.box([x, y + 4.2, z], [2.0, 2.4, 1.1], "#7a5230")
    b.box([x, y + 6.2, z], [1.5, 1.4, 1.4], "#6fae55")
    for sg in (-1.0, 1.0):
        b.box([x + sg * 1.35, y + 4.9, z + 1.3], [0.8, 0.8, 2.8], "#6fae55")
        b.box([x + sg * 0.35, y + 6.4, z + 0.74], [0.24, 0.24, 0.1], BLACK, collide=False)
    b.box([x, y + 5.9, z + 0.74], [0.5, 0.5, 0.1], "#5a1414", collide=False)
    _ice(b, [x, y + 4.6, z], [8.0, 9.2, 8.0], "#a8ecff", 0.34, material="glass")
    SPOT["still"] = [x, y + 6.4, z + 0.8]
    # --- unfinished: the block, the ladder, the boots
    x, z = -64.0, -184.0
    y = _carved(b, s, x, z, 5.4, "BACK IN 5 MIN", "z+", "cyan")
    _ice(b, [x, y + 4.4, z], [8.4, 8.8, 7.6], lamp="cyan")
    _ice(b, [x - 1.6, y + 10.4, z], [5.0, 3.2, 7.0], hi, lamp="cyan")
    _ice(b, [x + 3.0, y + 9.6, z + 1.0], [2.0, 1.6, 3.0], lo, lamp="cyan")
    for dx in (-0.9, 0.9):
        b.box([x + dx, y + 4.6, z + 4.3], [0.3, 9.2, 0.4], WOOD_LIGHT)
    for k in range(7):
        b.box([x, y + 0.9 + k * 1.3, z + 4.3], [1.6, 0.3, 0.3], WOOD_LIGHT)
    for dx in (3.0, 4.2):
        b.box([x + dx, y + 0.8, z + 4.4], [0.8, 1.6, 0.9], "#6a3a1e")
        b.box([x + dx, y + 0.3, z + 5.0], [0.8, 0.6, 0.8], "#6a3a1e")
    for px, pz, c in ((-140.4, -150.8, NEON_CYAN), (-107.0, -150.8, NEON_PINK), (-78.0, -169.4, NEON_CYAN), (-108.0, -169.4, NEON_PINK),
                      (-40.6, -169.0, NEON_CYAN)):
        _lamp(b, px, pz, 0.0, 11.0, c, "cyan" if c == NEON_CYAN else "pink", pool=16.0)
        s.reserve(rect(px - 1.2, px + 1.2, pz - 1.2, pz + 1.2))
    barrel_spot(b, -138.0, 0.0, -170.0)
    b.landmark(-94.0, -160.0, "Sculpture Walk", "he")


# =========================================================== the ice palace
RAMPART = 14.0
HALL = rect(-14.0, 54.0, -247.0, -206.0)
HALL_H = 30.0


def _blocks(b: Area, r: Rect, top: float, thick: float, lamp: str = "cyan", c: str = PALACE, k: float = 0.86) -> Dict:
    """A mass of cut blocks with lamps in it."""
    n0 = len(b.parts)
    part = slab(b, r, top, thick, c)
    _lit(b, n0, lamp, k)
    return part


def _frosted(b: Area, n0: int, c: str = "#8cc4e0") -> None:
    """The pale edges of it -- battlements, rails, caps -- alight too."""
    for part in b.parts[n0:]:
        if part["t"] == "box" and "dec" not in part and "a" not in part and "m" not in part:
            part["c"], part["m"] = c, "neon"
            part.pop("st", None)


def _spire(b: Area, x: float, z: float, w: float, y: float, tiers: int, rise: float,
           tint: str = NEON_CYAN, lamp: str = "cyan") -> float:
    """A spire of ice in steps, a light in the tip of it."""
    for k in range(tiers):
        f = 1.0 - k / float(tiers)
        q = max(1.0, w * f)
        _ice(b, [x, y + rise / 2.0, z], [q, rise, q], (PALACE, PALACE_HI)[k % 2], lamp=lamp)
        y += rise
    _neon(b, [x, y + 0.7, z], [1.0, 1.4, 1.0], tint, collide=True)
    return y + 1.4


def _palace(b: Area, s: Surfaces) -> None:
    """The ice palace: a gatehouse and four towers in blocks cut from the
    lake, a walk round the top of its walls with a slide off either side, a
    yard with the Queen's Stair coming up in it from the Aquascope, and at
    the back the throne room, under glass."""
    x0, x1, z0, z1 = PAL
    y, top = PAL_Y, RAMPART
    s.reserve(rect(-47.0, 87.0, z0 - 1.0, z1 + 9.0))
    # --- the floor: two blues in big squares, open over the stair
    for i in range(8):
        for j in range(7):
            w, d = (x1 - x0) / 8.0, (z1 - z0) / 7.0
            q = rect(x0 + i * w, x0 + (i + 1) * w, z0 + j * d, z0 + (j + 1) * d)
            for piece in carve(q, [SOPEN]):
                slab(b, piece, y, y, ("#9fd8f0", "#c4ecfa")[(i + j) % 2], studs=True)
    # --- the curtain wall and its gates; the walk behind the battlements
    n0 = len(b.parts)
    wall(b, "z", x0 + 1.5, 3.0, z0, -160.0, y, top, PALACE, gaps=[(-206.0, -194.0, 10.8)])
    wall(b, "z", x1 - 1.5, 3.0, z0, -160.0, y, top, PALACE, gaps=[(-206.0, -194.0, 10.8)])
    wall(b, "x", z1 - 1.5, 3.0, -26.0, 66.0, y, top, PALACE, gaps=[(11.0, 29.0, 12.2)])
    wall(b, "x", z0 + 1.5, 3.0, x0 + 3.0, x1 - 3.0, y, top, PALACE)
    _lit(b, n0, "cyan")
    west, east, north = rect(-33.0, -26.0, -234.0, -160.0), rect(66.0, 73.0, -234.0, -160.0), rect(-26.0, 66.0, -160.0, -153.0)
    for r in (west, east, north):
        slab(b, r, top, 1.2, PALACE_HI, studs=True)
    # the stairs up to it, out of the yard, and the arcade under it
    for a, c in ((-26.0, -19.0), (59.0, 66.0)):
        flight(b, "z", -190.0, -168.0, a, c, y, top, "#b8e4f6", fill=y, rise=1.6, lights=NEON_CYAN)
        slab(b, rect(a, c, -168.0, -160.0), top, top - y, "#b8e4f6", studs=True)
    for x in (-26.9, 66.9):
        for z in (-231.0, -219.0, -207.4, -192.6):
            b.box([x, (y + top - 1.2) / 2.0, z], [1.8, top - 1.2 - y, 1.8], PALACE_HI)
    for x in (-10.0, 2.0, 38.0, 50.0):
        b.box([x, (y + top - 1.2) / 2.0, -159.1], [1.8, top - 1.2 - y, 1.8], PALACE_HI)
    # parapet and battlements outside, a balustrade inside
    n0 = len(b.parts)
    edge = 1.2
    for at, gaps in ((x0 + edge / 2.0, [(-216.0, -208.0)]), (x1 - edge / 2.0, [(-216.0, -208.0)])):
        wall(b, "z", at, edge, -234.0, -160.0, top, top + 2.2, PALACE, gaps=[(a, c, 99.0) for a, c in gaps])
        crenels(b, "z", at, -234.0, -160.0, top + 2.2, PALACE_HI, every=5.2, size=2.8, height=1.7, thickness=edge, gaps=gaps)
    for a, c in ((-26.0, 3.0), (37.0, 66.0)):
        wall(b, "x", z1 - edge / 2.0, edge, a, c, top, top + 2.2, PALACE)
        crenels(b, "x", z1 - edge / 2.0, a, c, top + 2.2, PALACE_HI, every=5.2, size=2.8, height=1.7, thickness=edge)
    for q in (rect(-26.8, -26.0, -234.0, -168.0), rect(66.0, 66.8, -234.0, -168.0), rect(-19.0, 59.0, -160.0, -159.2),
              rect(-19.8, -19.0, -168.0, -160.0), rect(59.0, 59.8, -168.0, -160.0)):
        _rail(b, q, top, "#a8dcf4", WHITE, 2.8)
    _frosted(b, n0)
    # --- the front towers: solid to the walk, a room over it, a spire
    for sg, tint in ((-1.0, NEON_CYAN), (1.0, NEON_PINK)):
        near, far = AX + sg * 46.0, AX + sg * 64.0
        r = rect(near, far, -160.0, -142.0)
        cx = (near + far) / 2.0
        lamp = "cyan" if sg < 0 else "violet"
        _blocks(b, r, top, top, lamp)
        slab(b, r, top + 0.3, 0.3, PALACE_HI, studs=True)
        n0 = len(b.parts)
        inward, outward = ("x+", "x-") if sg < 0 else ("x-", "x+")
        a, c = sorted((near + sg * 1.0, near + sg * 7.0))
        room_walls(b, r, 1.6, top + 0.3, top + 12.0, PALACE,
                   doors={"z-": [(a, c, top + 9.0)], inward: [(-158.4, -153.0, top + 9.0)]}, sides=("z-", inward))
        holed_wall(b, "z", (r[0] if outward == "x-" else r[1]) - (0.8 if outward == "x+" else -0.8), 1.6, r[2], r[3],
                   top + 0.3, top + 12.0, PALACE, holes=[(-154.0, -148.0, top + 3.4, top + 8.6)])
        holed_wall(b, "x", r[3] - 0.8, 1.6, r[0] + 1.6, r[1] - 1.6, top + 0.3, top + 12.0, PALACE,
                   holes=[(cx - 4.0, cx + 4.0, top + 3.4, top + 8.6)])
        _lit(b, n0, lamp, 0.94)
        slab(b, _grow(r, 0.8), top + 13.2, 1.2, PALACE_HI)
        n0 = len(b.parts)
        for px in (r[0], r[1]):
            for pz in (r[2], r[3]):
                b.box([px, top + 14.6, pz], [2.8, 2.8, 2.8], PALACE)
        _frosted(b, n0)
        _spire(b, cx, -151.0, 15.0, top + 13.2, 7, 2.5, tint, lamp)
        strip_light(b, cx, -151.0, top + 12.0, 9.0, "x", "#c8f6ff")
        _glow(b, cx, top + 0.3, -151.0, 13.0, 13.0, "cyan" if sg < 0 else "pink")
        FLAGS.append((cx + sg * 9.0, top + 19.0, -142.0))
        b.box([cx + sg * 9.0, top + 17.4, -142.0], [0.4, 3.4, 0.4], BRASS, material="metal")
    # --- the back towers, solid
    for cx, tint, lamp in ((-28.0, "#a87aff", "violet"), (68.0, NEON_GREEN, "green")):
        r = rect(cx - 8.6, cx + 8.6, z0 - 0.6, -234.0)
        _blocks(b, r, top + 10.0, top + 10.0, lamp)
        n0 = len(b.parts)
        slab(b, _grow(r, 0.6), top + 11.0, 1.0, PALACE_HI)
        _frosted(b, n0)
        _spire(b, cx, (r[2] + r[3]) / 2.0, 13.0, top + 11.0, 6, 2.5, tint, lamp)
    # --- the gatehouse: two half-towers and a lintel with the name on it
    for a, c, tint in ((3.0, 11.1, NEON_CYAN), (28.9, 37.0, NEON_PINK)):
        r = rect(a, c, z1 - 3.4, z1 + 6.6)
        lamp = "cyan" if a < AX - 1.0 else "pink"
        _blocks(b, r, 25.0, 25.0, lamp, PALACE_HI, 0.8)
        n0 = len(b.parts)
        slab(b, _grow(r, 0.6), 26.0, 1.0, PALACE_HI)
        _frosted(b, n0)
        _spire(b, (a + c) / 2.0, z1 + 1.6, 7.0, 26.0, 4, 2.2, tint, lamp)
        m = c + 0.08 if c < AX else a - 0.08
        _neon(b, [m, 6.4, z1 + 3.0], [0.16, 9.0, 0.7], tint)
    _ice(b, [AX, 16.4, z1 + 4.4], [18.0, 8.0, 3.0], PALACE_HI, lamp="violet")
    wall_sign(b, AX, 16.8, z1 + 6.24, 15.0, 3.6, sign_decal("THE ICE PALACE", NAVY, "#8affd8", 4.2), "z+", NAVY)
    b.box([AX, 20.8, z1 + 4.4], [18.0, 0.8, 3.4], WHITE)
    SPOT["flake"] = [AX, 26.0, z1 + 4.4]
    _glow(b, AX, y, -155.0, 20.0, 11.0, "cyan")
    # --- the slides: off the walls at either side, down to the south shore
    for sg in (-1.0, 1.0):
        base = AX + sg * 56.0
        a, c = sorted((base, base + sg * 10.0))
        _blocks(b, rect(a, c, -216.0, -208.0), top, top, "violet" if sg < 0 else "green")
        for q in (rect(a, c, -208.8, -208.0), rect(a, a + 0.8, -216.0, -208.8) if sg < 0 else rect(c - 0.8, c, -216.0, -208.8)):
            _rail(b, q, top, PALACE_HI, WHITE, 2.8)
        lo, hi = sorted((base + sg * 1.0, base + sg * 9.0))
        flight(b, "z", -216.0, -246.0, lo, hi, top, 0.5, "#d4f4ff", fill=0.0, rise=0.7)
        flight(b, "z", -216.0, -246.0, lo - 0.9, lo, top + 1.7, 2.2, "#4fc0ec", fill=0.0, rise=0.7)
        flight(b, "z", -216.0, -246.0, hi, hi + 0.9, top + 1.7, 2.2, "#4fc0ec", fill=0.0, rise=0.7)
    _palace_yard(b)
    _throne_room(b)
    supply_ammo(b, -29.6, top, -231.0, "z+")
    b.landmark(AX, -182.0, "the ice palace", "shp")
    b.landmark(-29.0, -196.0, "the palace ramparts", "spe")


def _palace_yard(b: Area) -> None:
    """The yard: the head of the Queen's Stair under an arch, two fountains
    that froze as they fell, trees of ice."""
    y = PAL_Y
    for q in (rect(13.2, 14.0, -177.0, -160.0), rect(26.0, 26.8, -177.0, -160.0), rect(13.2, 26.8, -160.0, -159.2)):
        _rail(b, q, y, "#a8dcf4", WHITE, 3.2)
    for x in (12.8, 27.2):
        _ice(b, [x, y + 6.0, -178.0], [2.0, 12.0, 2.0], PALACE_HI)
        _neon(b, [x, y + 12.8, -178.0], [1.2, 1.6, 1.2], NEON_CYAN, collide=True)
    b.box([AX, y + 11.0, -178.0], [12.4, 2.2, 1.4], PALACE_LO)
    _face(b, AX, y + 11.0, -178.7, 11.0, 1.8, "z-", sign_decal("AQUASCOPE BELOW", NAVY, "#8affd8", 6.1), NAVY)
    for x, tint, g in ((-3.0, "#5affc0", "green"), (43.0, "#ff7ac8", "pink")):
        z = -184.0
        b.box([x, y + 0.6, z], [13.0, 1.2, 13.0], PALACE_LO, studs=True)
        b.box([x, y + 1.7, z], [11.0, 1.0, 11.0], PALACE)
        _neon(b, [x, y + 2.26, z], [9.4, 0.14, 9.4], tint)
        _ice(b, [x, y + 5.4, z], [2.6, 6.4, 2.6], PALACE_HI, lamp=g)
        b.box([x, y + 8.2, z], [6.0, 0.8, 6.0], PALACE)
        for k in range(8):
            a = k / 8.0 * math.tau
            rr, hh = (4.0, 4.6) if k % 2 else (2.7, 5.6)
            _ice(b, [x + math.cos(a) * rr, y + 2.3 + hh / 2.0, z + math.sin(a) * rr], [0.8, hh, 0.8], "#e4faff", lamp=g)
        _ice(b, [x, y + 10.2, z], [1.6, 3.2, 1.6], "#e4faff", lamp=g)
        _glow(b, x, y, z, 26.0, 26.0, g)
    for x, z in ((-20.4, -200.6), (60.4, -200.6), (10.0, -200.6), (30.0, -200.6)):
        _ice(b, [x, y + 2.0, z], [1.0, 4.0, 1.0], PALACE_LO, lamp="violet")
        for k, (w, h) in enumerate(((5.4, 2.6), (3.8, 2.4), (2.2, 2.4))):
            _ice(b, [x, y + 4.4 + k * 2.4, z], [w, h, w], (PALACE_HI, PALACE)[k % 2], lamp="violet")
        _neon(b, [x, y + 10.8, z], [0.8, 0.8, 0.8], NEON_AMBER, collide=True)
    barrel_spot(b, 54.0, y, -196.0)


def _throne_room(b: Area) -> None:
    """The throne room: columns lit from inside, a glass roof with the northern
    lights over it, and the throne -- which is taken (a rig)."""
    x0, x1, z0, z1 = HALL
    y, t = PAL_Y, 2.4
    n0 = len(b.parts)
    wall(b, "z", x0 + t / 2.0, t, z0, z1, y, HALL_H, PALACE, gaps=[(-236.0, -227.0, 11.0)])
    wall(b, "z", x1 - t / 2.0, t, z0, z1, y, HALL_H, PALACE, gaps=[(-236.0, -227.0, 11.0)])
    holed_wall(b, "x", z1 - t / 2.0, t, x0 + t, x1 - t, y, HALL_H, PALACE,
               holes=[(12.0, 28.0, y - 1.0, 14.0), (-7.0, 1.0, 5.0, 20.0), (39.0, 47.0, 5.0, 20.0)])
    wall(b, "x", -248.5, 3.0, x0, x1, RAMPART, HALL_H, PALACE)
    _lit(b, n0, "violet", 0.8)
    for a, c in ((-7.0, 1.0), (39.0, 47.0)):
        _glaze(b, "x", z1 - t / 2.0, a, c, 5.0, 20.0, t, WHITE, "#8affd8", 0.5, (1, 3), 1.0)
    _jambs(b, "x", z1 - t / 2.0, 12.0, 28.0, y, 14.0, t, WHITE, 1.0)
    for x, sg in ((x0 + t / 2.0, -1.0), (x1 - t / 2.0, 1.0)):
        _jambs(b, "z", x, -236.0, -227.0, y, 11.0, t, WHITE, 0.8)
    _neon(b, [AX, 21.6, z1 + 0.1], [9.0, 9.0, 0.2], "#8affd8", decal="icederby_stained")
    b.box([AX, 21.6, z1 + 0.04], [10.4, 10.4, 0.14], WHITE)
    # the roof: beams, and glass over them
    for x in (-13.0, -2.0, 9.0, 31.0, 42.0, 53.0):
        b.box([x, HALL_H + 0.6, (z0 + z1) / 2.0], [1.4, 1.2, z1 - z0 - 0.4], PALACE_HI)
    for z in (z0 + 0.2, -226.5, z1 - 0.7):
        b.box([AX, HALL_H + 0.6, z], [x1 - x0 - 3.4, 1.0, 1.4], PALACE_HI)
    slab(b, rect(x0, x1, z0 - 3.0, z1), HALL_H + 1.6, 0.4, "#c8f4ff", material="glass", alpha=0.2)
    n0 = len(b.parts)
    for axis, at, lo, hi in (("x", z1 - 0.7, x0, x1), ("z", x0 + 0.7, z0, z1 - 1.4), ("z", x1 - 0.7, z0, z1 - 1.4)):
        crenels(b, axis, at, lo, hi, HALL_H + 1.6, PALACE, every=6.8, size=3.4, height=2.4, thickness=1.4)
    _frosted(b, n0, "#a8a0e8")
    for x in (x0 + 0.6, x1 - 0.6):
        _blocks(b, rect(x - 2.5, x + 2.5, z1 - 1.9, z1 + 3.1), 36.6, 36.0, "pink", PALACE_HI, 0.72)
        _spire(b, x, z1 + 0.6, 5.0, 36.6, 4, 2.0, NEON_AMBER, "pink")
    # columns, a light up the middle of each
    for x in (-1.0, 41.0):
        for k, z in enumerate((-213.0, -223.4, -239.0)):
            _neon(b, [x, 15.4, z], [0.9, 29.0, 0.9], (NEON_CYAN, "#a87aff", NEON_PINK)[k])
            _ice(b, [x, 15.4, z], [2.8, 29.2, 2.8], "#bff0ff", 0.42, material="glass")
            for yy, w in ((y + 0.7, 4.0), (HALL_H - 0.9, 4.4)):
                b.box([x, yy, z], [w, 1.4, w], PALACE_HI)
    slab(b, rect(15.0, 25.0, -228.0, z1), y + 0.1, 0.1, "#3a4ae0", collide=False)
    for x in (15.4, 24.6):
        b.box([x, y + 0.13, -217.0], [0.5, 0.1, 21.8], "#ffe08a", collide=False)
    # the dais and the throne
    for k, (hw, z) in enumerate(((15.0, -228.0), (12.0, -231.0), (9.0, -234.0))):
        slab(b, rect(AX - hw, AX + hw, z0, z), y + 1.2 * (k + 1), 1.2, (PALACE_LO, PALACE, PALACE_HI)[k], studs=True)
    f = y + 3.6
    _ice(b, [AX, f + 1.6, -240.6], [6.4, 3.2, 5.0], PALACE, lamp="violet")
    b.box([AX, f + 3.35, -240.4], [4.6, 0.3, 4.4], "#a81e8a")
    for sg in (-1.0, 1.0):
        _ice(b, [AX + sg * 3.6, f + 2.8, -240.4], [1.4, 5.6, 5.0], PALACE_HI, lamp="pink")
        for k, h in enumerate((17.0, 14.0, 10.6, 7.6)):
            _ice(b, [AX + sg * (1.4 + 2.2 * k), f + h / 2.0, -244.0 + 0.1 * k], [2.1, h, 1.6 - 0.2 * k], (PALACE_HI, PALACE)[k % 2],
                 lamp=("violet", "pink")[k % 2])
        _neon(b, [AX + sg * 3.6, f + 5.9, -238.4], [1.0, 0.6, 1.0], NEON_AMBER)
    _neon(b, [AX, f + 18.2, -244.0], [2.2, 2.4, 1.2], "#a87aff", collide=True)
    SPOT["queen"] = [AX, f + 3.5, -240.2]
    # banners down the side walls, a chandelier (its crystals are a rig's)
    for z in (-242.6, -220.6, -211.8):
        for x, side in ((x0 + t, "x+"), (x1 - t, "x-")):
            _face(b, x, 18.0, z, 5.0, 10.0, side, "icederby_banner", BLUE if z > -230.0 else PURPLE)
    b.box([AX, HALL_H - 1.3, -219.0], [0.5, 5.4, 0.5], WHITE, collide=False)
    SPOT["chandelier"] = [AX, HALL_H - 5.0, -219.0]
    _glow(b, AX, y, -219.0, 34.0, 20.0, "violet")
    supply_med(b, 47.0, y, -244.4, "z+")
    b.landmark(AX, -222.0, "the throne room", "se")


# ============================================================== the ice maze
def _maze_plan() -> Tuple[int, set]:
    """Which cells of the maze join: a spanning tree over a 7 by 7 grid, its
    dead ends opened up after, and a cross of open cells in the middle."""
    n = 7
    r = random.Random(12)
    joins = set()
    seen = {(3, 3)}
    stack = [(3, 3)]
    while stack:
        i, j = stack[-1]
        ways = [(i + di, j + dj) for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1))
                if 0 <= i + di < n and 0 <= j + dj < n and (i + di, j + dj) not in seen]
        if not ways:
            stack.pop()
            continue
        c = r.choice(ways)
        joins.add(frozenset(((i, j), c)))
        seen.add(c)
        stack.append(c)
    for a, c in (((3, 3), (4, 3)), ((4, 3), (5, 3)), ((3, 3), (2, 3)), ((3, 3), (3, 4)), ((3, 3), (3, 2))):
        joins.add(frozenset((a, c)))
    for i in range(n):
        for j in range(n):
            near = [(i + di, j + dj) for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1))
                    if 0 <= i + di < n and 0 <= j + dj < n]
            shut = [c for c in near if frozenset(((i, j), c)) not in joins]
            if len(near) - len(shut) < 2 and shut:
                joins.add(frozenset(((i, j), r.choice(shut))))
    return n, joins


def _maze(b: Area, s: Surfaces) -> None:
    """The ice maze: walls eleven high, clear enough to see that something is
    behind them and not what; a catwalk over the top of it from the front to
    a lookout in the middle, and a stair down from there.  Whoever got lost
    is still in the walls, or their boots are."""
    x0, x1, z0, z1 = MAZE
    n, joins = _maze_plan()
    p = (x1 - x0) / n
    s.reserve(_grow(MAZE, 2.0))
    slab(b, _grow(MAZE, 1.4), 0.3, 0.3, "#8ccbe8", studs=True)
    ways_in = {("z+", 3), ("x-", 3), ("x+", 4), ("z-", 1)}
    h = 11.0
    beads = (NEON_CYAN, NEON_PINK, NEON_GREEN, NEON_AMBER)
    for i in range(n + 1):
        for j in range(n + 1):
            px, pz = x0 + i * p, z0 + j * p
            lamp = (("violet", "cyan"), ("pink", "green"))[int(i > n / 2.0)][int(j > n / 2.0)]
            _ice(b, [px, h / 2.0 + 0.4, pz], [2.6, h + 0.8, 2.6], PALACE_HI, lamp=lamp)
            if (i + j) % 2 == 0 and not (i in (3, 4) and j >= 3):
                _neon(b, [px, h + 1.4, pz], [1.2, 1.2, 1.2], beads[(i + j // 2) % 4], collide=True)
            else:
                b.box([px, h + 1.0, pz], [2.0, 0.4, 2.0], SNOW_HI)

    def panel(axis: str, u: float, v: float, k: int) -> None:
        # u: the middle of it along its run, v: where it stands
        run = p - 2.6
        x, z = (u, v) if axis == "x" else (v, u)
        lamp = (("violet", "cyan"), ("pink", "green"))[int(x > (x0 + x1) / 2.0)][int(z > (z0 + z1) / 2.0)]
        for y0, y1, t, c, kw in ((0.3, 2.6, 2.0, _tinted(PALACE, lamp, 0.8), {"material": "neon", "decal": "icederby_lit"}),
                                 (2.6, h, 1.7, _tinted(PALACE_HI, lamp, 0.86), {"material": "neon", "alpha": 0.56, "decal": "icederby_ice"}),
                                 (h, h + 0.4, 2.0, SNOW_HI, {})):
            at = [u, (y0 + y1) / 2.0, v] if axis == "x" else [v, (y0 + y1) / 2.0, u]
            q = [run, y1 - y0, t] if axis == "x" else [t, y1 - y0, run]
            part = b.box(at, q, c, **kw)
            if "decal" in kw:
                _wrap(part)
        found = {3: ("#8a5a2a", (1.0, 2.2, 0.8)), 11: (RED, (2.6, 1.2, 0.7)), 19: ("#6fae55", (0.8, 3.0, 0.8)),
                 27: (YELLOW, (1.6, 1.6, 0.6)), 35: ("#8a5a2a", (1.0, 2.2, 0.8)), 41: (WHITE, (3.2, 1.0, 0.7))}.get(k)
        if found:
            c, (w, hh, d) = found
            b.box([u, 6.0, v] if axis == "x" else [v, 6.0, u], [w, hh, d] if axis == "x" else [d, hh, w], c, collide=False)
    k = 0
    for i in range(n):
        for j in range(n):
            cx, cz = x0 + (i + 0.5) * p, z0 + (j + 0.5) * p
            if i + 1 < n and frozenset(((i, j), (i + 1, j))) not in joins:
                panel("z", cz, x0 + (i + 1) * p, k)
                k += 1
            if j + 1 < n and frozenset(((i, j), (i, j + 1))) not in joins:
                panel("x", cx, z0 + (j + 1) * p, k)
                k += 1
    for m in range(n):
        for side, axis, v in (("z-", "x", z0), ("z+", "x", z1), ("x-", "z", x0), ("x+", "z", x1)):
            if (side, m) not in ways_in:
                panel(axis, (x0 if axis == "x" else z0) + (m + 0.5) * p, v, 100)
    # helpful notices
    mid = (x0 + x1) / 2.0
    for x, z, side, text in ((x0 + 1.5 * p, z1 + 1.0, "z+", "THE ICE MAZE"), (x0 + 5.5 * p, z1 + 1.0, "z+", "NO REFUNDS")):
        _face(b, x, 6.6, z, 9.6, 3.2, side, sign_decal(text, NAVY, "#8affd8", 3.0), NAVY, d=0.24, collide=True)
    # the catwalk: up the front, over the wall, to the lookout
    y = h + 1.8
    flight(b, "x", mid + 27.6, mid + 7.0, z1 + 1.4, z1 + 7.8, 0.0, y, "#b8e4f6", fill=0.0, rise=1.6, lights=NEON_PINK)
    slab(b, rect(mid - 7.0, mid + 7.0, z1 + 1.4, z1 + 7.8), y, 1.0, PALACE_HI, studs=True)
    for x in (mid - 6.2, mid + 6.2):
        b.box([x, (y - 1.0) / 2.0, z1 + 7.0], [1.4, y - 1.0, 1.4], PALACE_HI)
    s.reserve(rect(mid - 8.0, mid + 28.4, z1 + 1.0, z1 + 8.6))
    cz = z0 + 3.5 * p
    slab(b, rect(mid - 3.4, mid + 3.4, cz + 7.0, z1 + 1.4), y, 1.0, PALACE_HI, studs=True)
    look = rect(mid - 7.0, mid + 7.0, cz - 7.0, cz + 7.0)
    slab(b, look, y, 1.0, PALACE_HI, studs=True)
    for q in (rect(mid - 3.4, mid - 2.7, cz + 7.0, z1 + 1.4), rect(mid + 2.7, mid + 3.4, cz + 7.0, z1 + 1.4),
              rect(mid - 7.0, mid + 7.0, z1 + 7.1, z1 + 7.8), rect(mid - 7.0, mid - 6.3, z1 + 1.4, z1 + 7.1),
              rect(mid - 7.0, mid + 7.0, cz - 7.0, cz - 6.3), rect(mid - 7.0, mid - 6.3, cz - 6.3, cz + 7.0),
              rect(mid - 6.3, mid - 3.4, cz + 6.3, cz + 7.0), rect(mid + 3.4, mid + 7.0, cz + 6.3, cz + 7.0),
              rect(mid + 6.3, mid + 7.0, cz - 6.3, cz - 0.6)):
        _rail(b, q, y, "#4fc0ec", WHITE, 2.8)
    flight(b, "x", mid + 28.0, mid + 7.0, cz - 0.2, cz + 5.2, 0.3, y, "#b8e4f6", fill=0.3, rise=1.6)
    # the lookout: a post with a light on it, and the prize nobody has got to
    b.box([mid - 4.6, y + 4.0, cz - 4.6], [1.0, 8.0, 1.0], STEEL_DARK, material="metal")
    _neon(b, [mid - 4.6, y + 8.8, cz - 4.6], [2.0, 1.6, 2.0], "#fff2b0", collide=True)
    wall_sign(b, mid - 4.6, y + 5.4, cz - 3.75, 5.4, 2.4, sign_decal("YOU ARE STILL LOST", NAVY, "#ffe08a", 2.25), "z+", NAVY)
    b.box([mid - 4.0, 1.4, cz + 4.0], [3.0, 2.2, 3.0], "#1c2c5c")
    b.box([mid - 4.0, 5.0, cz + 4.0], [0.6, 5.0, 0.6], "#ffd23a", material="metal")
    for kk in range(4):
        b.box([mid - 4.0 + (0.5 if kk % 2 else -0.5), 3.2 + kk * 0.9, cz + 4.0], [1.6, 0.4, 1.4], "#ffd23a", material="metal")
    b.box([mid - 4.0, 7.6, cz + 4.0], [2.6, 0.5, 0.6], "#ffd23a", material="metal")
    for dx, dz, g in ((0.0, 0.0, "cyan"), (-2.0 * p, 0.0, "pink"), (0.0, 2.0 * p, "green"), (2.0 * p, -p, "violet"), (-p, -2.0 * p, "cyan"),
                      (p, 2.0 * p, "pink")):
        _glow(b, mid + dx, 0.3, cz + dz, 13.0, 13.0, g)
    supply_ammo(b, mid + 3.0, 0.3, cz - 4.6, "z+")
    barrel_spot(b, x0 + 1.5 * p, 0.3, z0 + 5.5 * p)
    b.landmark(mid, cz, "the ice maze", "erp")


# ============================================================= the fry tent
def _tent(b: Area, s: Surfaces) -> None:
    """THE FRY TENT: a marquee in red and cream over long tables, four vats
    of oil along the back and one item on the menu."""
    x0, x1, z0, z1 = TENT
    s.lay(TENT, 0.5, DECK, studs=True)
    y = 0.5
    red, cream = "#e0322c", "#fff0d2"
    # the canopy: rings of canvas, each higher and further in, striped
    eave, rise, step = 12.6, 2.1, 3.7
    for k in range(6):
        q = rect(x0 - 1.0 + step * k, x1 + 1.0 - step * k, z0 - 1.0 + step * k, z1 + 1.0 - step * k)
        yy = eave + rise * k
        w = step + 0.4
        if k == 5:
            _wrap(slab(b, q, yy + 0.5, 0.5, cream, decal="icederby_stripes"))
        else:
            for r, d in ((rect(q[0], q[1], q[2], q[2] + w), "icederby_stripes"), (rect(q[0], q[1], q[3] - w, q[3]), "icederby_stripes"),
                         (rect(q[0], q[0] + w, q[2] + w, q[3] - w), "icederby_stripes2"),
                         (rect(q[1] - w, q[1], q[2] + w, q[3] - w), "icederby_stripes2")):
                _wrap(slab(b, r, yy + 0.5, 0.5, cream, decal=d))
        if k:
            for r in (rect(q[0], q[1], q[2], q[2] + 0.4), rect(q[0], q[1], q[3] - 0.4, q[3]),
                      rect(q[0], q[0] + 0.4, q[2] + 0.4, q[3] - 0.4), rect(q[1] - 0.4, q[1], q[2] + 0.4, q[3] - 0.4)):
                slab(b, r, yy, rise - 0.5, red if k % 2 else cream)
    for k in range(3):
        slab(b, rect(x0 + 4.0 + 7.4 * k, x1 - 4.0 - 7.4 * k, z0 + 4.0 + 7.4 * k - 3.0, z0 + 4.0 + 7.4 * k), eave + 0.9 + rise * 2 * k, 0.4, SNOW_HI)
    # the valance, in tongues
    n = 9
    for i in range(n):
        u = x0 - 1.0 + (i + 0.5) * 66.0 / n
        for z in (z0 - 0.8, z1 + 0.8):
            b.box([u, eave - 0.7, z], [66.0 / n - 0.5, 1.8, 0.3], red if i % 2 else cream, collide=False)
    for i in range(6):
        u = z0 - 1.0 + (i + 0.5) * 46.0 / 6
        for x in (x0 - 0.8, x1 + 0.8):
            b.box([x, eave - 0.7, u], [0.3, 1.8, 46.0 / 6 - 0.5], red if i % 2 else cream, collide=False)
    # poles
    for px in (170.5, 193.5):
        b.box([px, (y + eave + rise * 5) / 2.0, -42.0], [1.4, eave + rise * 5 - y, 1.4], "#8a5a34")
        b.box([px, eave + rise * 5 + 3.4, -42.0], [0.6, 6.0, 0.6], "#8a5a34")
        FLAGS.append((px, eave + rise * 5 + 5.8, -42.0))
        for dx, dz in ((-19.0, 21.0), (19.0, 21.0), (-19.0, -21.0), (19.0, -21.0)):
            STRINGS.extend(((px, eave + 6.0, -42.0), (px + dx * 0.98, eave - 0.6, -42.0 + dz)))
    for px in (x0 + 0.4, x0 + 16.4, x0 + 32.0, x1 - 16.4, x1 - 0.4):
        for pz in (z0 + 0.4, z1 - 0.4):
            b.box([px, (y + eave) / 2.0, pz], [1.0, eave - y, 1.0], WHITE)
    for px in (x0 + 0.4, x1 - 0.4):
        for pz in (-49.0, -35.0):
            b.box([px, (y + eave) / 2.0, pz], [1.0, eave - y, 1.0], WHITE)
    # the back wall of it, and the kitchen along that
    for a, c in ((x0 + 1.0, 176.0), (188.0, x1 - 1.0)):
        _wrap(b.box([(a + c) / 2.0, (y + eave) / 2.0, z0 + 0.5], [c - a, eave - y, 0.4], cream, decal="icederby_stripes"))
    for a, c in ((157.0, 175.0), (189.0, 207.0)):
        m = (a + c) / 2.0
        b.box([m, y + 1.7, -57.0], [c - a, 3.4, 3.4], "#c8d2dc", material="metal")
        for dx in (-5.6, 0.0, 5.6):
            b.box([m + dx, y + 3.6, -57.0], [4.6, 0.5, 2.8], "#3a4458", material="metal")
            _neon(b, [m + dx, y + 3.9, -57.0], [3.8, 0.14, 2.0], "#ffb02a")
            VATS.append((m + dx, y + 4.0, -57.0))
        b.box([m, y + 9.6, -58.0], [c - a, 1.6, 4.0], "#8a96a8", material="metal")
        _neon(b, [m, y + 8.72, -58.0], [c - a - 2.0, 0.16, 1.4], "#ffe0a0")
        for px in (a + 0.4, c - 0.4):
            b.box([px, y + 6.3, -59.4], [0.6, 5.2, 0.6], "#8a96a8", material="metal")
    wall_sign(b, 166.0, y + 9.7, -55.65, 13.0, 1.8, sign_decal("COD 5c  MORE COD 6c", "#1c2c5c", WHITE, 7.2), "z+", "#1c2c5c")
    wall_sign(b, 198.0, y + 9.7, -55.65, 13.0, 1.8, sign_decal("CHIPS (ALSO COD)", "#1c2c5c", WHITE, 7.2), "z+", "#1c2c5c")
    # the tables, each a long board with two benches
    for tx in (166.0, 198.0):
        for tz in (-46.6, -32.0):
            _table(b, tx, y, tz, 17.0, 3.6, 2.9, "#e8c890")
            for dz in (-3.4, 3.4):
                _bench(b, tx, y, tz + dz, 16.0, 1.6, 1.7, RED if tz > -40 else BLUE)
            for k in range(4):
                b.box([tx - 6.0 + k * 4.0, y + 3.1, tz + (0.6 if k % 2 else -0.6)], [1.6, 0.4, 1.2], (WHITE, "#ffce3a", RED, WHITE)[k], collide=False)
    for tx, tz in ((166.0, -39.4), (198.0, -39.4), (182.0, -52.0), (182.0, -28.0)):
        _glow(b, tx, y, tz, 24.0, 18.0, "warm")
    supply_med(b, 182.0, y, -62.0, "z+")
    supply_ammo(b, 210.0, y, -40.0, "x-")
    barrel_spot(b, 153.4, y, -56.0)
    barrel_spot(b, 211.0, y, -56.6)
    # out front: a cone of chips as tall as a house
    cx, cz = 142.0, -26.0
    s.reserve(rect(cx - 3.0, cx + 3.0, cz - 3.0, cz + 3.0))
    b.box([cx, 0.6, cz], [5.0, 1.2, 5.0], ROCK)
    for k, w in enumerate((1.4, 2.6, 3.8, 5.0, 6.2)):
        _wrap(b.box([cx, 2.4 + k * 2.4, cz], [w, 2.4, w], cream, decal="icederby_news"))
    for dx, dz, h in ((-1.8, -1.4, 4.2), (0.0, -1.8, 5.2), (1.8, -1.2, 4.0), (-1.6, 1.0, 5.6), (0.4, 0.4, 6.0), (2.0, 1.4, 4.8), (-0.4, 2.0, 3.8)):
        b.box([cx + dx, 13.2 + h / 2.0, cz + dz], [1.1, h, 1.1], "#ffce3a")
    b.box([cx - 0.6, 15.6, cz + 0.6], [5.2, 2.6, 2.0], "#e8923a")
    b.landmark(182.0, -42.0, "the fry tent", "shr")


VATS: List[Tuple[float, float, float]] = []        # the oil in the fry tent


# ============================================== the trail, the sleds, the dogs
def _snowmobile(b: Area, x: float, z: float, facing: str, c: str, y: float = 0.0) -> None:
    ox, oz = OUT[facing]

    def bx(v, u, yy, sv, su, sy, col, **kw):       # v ahead, u across
        p = [x + ox * v + (u if oz else 0.0), y + yy, z + oz * v + (u if ox else 0.0)]
        return b.box(p, [sv, sy, su] if ox else [su, sy, sv], col, **kw)
    for u in (-1.3, 1.3):
        bx(3.0, u, 0.25, 4.4, 0.7, 0.5, BLACK)
        bx(3.4, u, 0.9, 0.5, 0.4, 1.0, STEEL_DARK, material="metal")
    bx(-1.6, 0.0, 0.7, 6.0, 1.8, 1.4, BLACK)
    bx(2.2, 0.0, 2.0, 3.6, 2.8, 1.6, c)
    bx(3.2, 0.0, 1.6, 2.4, 2.4, 1.4, c)
    bx(-1.4, 0.0, 2.1, 4.6, 1.7, 1.1, "#1c1c28")
    bx(1.4, 0.0, 3.4, 0.3, 2.4, 1.4, "#9fe8ff", material="glass", alpha=0.5)
    bx(4.46, 0.0, 2.0, 0.12, 1.2, 0.6, "#fff2c0", material="neon", collide=False)


def _trail(b: Area, s: Surfaces) -> None:
    """The ski trail east from the stage: the finish of the Harrow Hundred,
    the sled hire, a jump, and what came of the jump."""
    s.lay(rect(127.4, 262.0, -16.0, -4.0), 0.3, PACKED, studs=True)
    for x in range(148, 260, 28):
        _flat(b, float(x), 0.3, -10.0, 24.0, 12.0, "icederby_tracks")
    for z in (-18.4, -1.6):
        b.box([140.0, 7.4, z], [1.6, 14.8, 1.6], RED)
        s.reserve(rect(138.6, 141.4, z - 1.4, z + 1.4))
    b.box([140.0, 16.4, -10.0], [1.4, 3.6, 19.0], WHITE)
    for sg in (-1.0, 1.0):
        _face(b, 140.0 + sg * 0.7, 16.4, -10.0, 17.0, 3.0, "x+" if sg > 0 else "x-", "icederby_finish", WHITE)
    b.box([140.0, 18.4, -10.0], [2.0, 0.4, 19.4], SNOW_HI)
    # the hire: a lean-to with four sleds under it and one gap
    r = rect(142.0, 188.0, 27.0, 44.0)
    s.reserve(_grow(r, 1.0))
    slab(b, r, 0.4, 0.4, "#7f98c4", studs=True)
    n0 = len(b.parts)
    b.box([165.0, 5.6, 43.4], [46.0, 10.4, 0.8], "#3a7a9a")
    for x in (142.4, 187.6):
        b.box([x, 5.4, 38.6], [0.8, 10.0, 8.8], "#3a7a9a")
    _clad(b, n0, "icederby_tin")
    for x in (142.6, 157.5, 172.5, 187.4):
        b.box([x, 5.6, 27.8], [1.0, 10.4, 1.0], WOOD_DARK)
    for k, (a, c) in enumerate(((26.0, 32.0), (32.0, 38.0), (38.0, 44.8))):
        slab(b, rect(141.0, 189.0, a, c), 11.4 + k * 1.2, 0.6, "#8a96a8")
        slab(b, rect(141.4, 188.6, a + 0.2, c - 0.2), 12.0 + k * 1.2, 0.6, SNOW_HI, studs=True)
    b.box([165.0, 11.2, 25.9], [26.0, 2.6, 0.5], NAVY)
    _face(b, 165.0, 11.2, 25.65, 24.0, 2.2, "z-", sign_decal("SLED HIRE", NAVY, "#ffe08a", 10.9), NAVY)
    for x, c in ((149.0, RED), (158.6, "#ffce3a"), (177.8, "#2fae66")):
        _snowmobile(b, x, 36.0, "z-", c, 0.4)
    _neon(b, [165.0, 10.3, 36.0], [30.0, 0.3, 1.0], "#ffe0a0")
    b.box([165.0, 10.7, 36.0], [31.0, 0.6, 1.4], WOOD_DARK, collide=False)
    _glow(b, 160.0, 0.4, 33.0, 36.0, 14.0, "warm")
    _flat(b, 168.2, 0.4, 35.0, 6.0, 9.0, "icederby_crack1")
    barrel_spot(b, 184.2, 0.4, 31.0)
    # the jump, and the drift on the far side of it
    q = rect(160.0, 172.0, 58.0, 74.0)
    s.reserve(_grow(q, 0.4))
    flight(b, "z", q[2], q[3], q[0], q[1], 0.0, 6.4, SNOW_HI, fill=0.0, rise=1.1, studs=True)
    for x in (q[0] - 0.5, q[1] + 0.5):
        for k in range(3):
            b.box([x, 2.6 + k * 2.0, q[2] + 3.4 + k * 5.0], [0.3, 5.2 - k * 0.2, 0.3], ORANGE)
    _heap(b, 166.0, 95.0, 11.0, 7.0, 0.0, 3, 1.5)
    s.reserve(rect(154.0, 178.0, 87.0, 103.0))
    b.box([166.0, 6.6, 94.6], [2.6, 5.0, 2.0], BLUE)
    b.box([166.0, 9.6, 94.6], [1.8, 2.0, 1.6], BLACK)
    for dx in (-1.2, 1.2):
        b.box([166.0 + dx, 8.8, 95.9], [0.6, 4.6, 0.4], BLACK)
    _flag_sign(b, 157.0, 56.8, "NO", "z-", RED, WHITE, 0.0, 6.0, 3.4)
    b.landmark(165.0, 36.0, "the sled hire", "eh")


DOG_BOXES = ((224.0, 48.0, "LUNCH"), (238.0, 46.0, "DORIS"), (252.0, 48.0, "SIR"),
             (224.0, 78.0, "STOP"), (238.0, 80.0, "TAXI"), (252.0, 78.0, "GO"))


def _dogs(b: Area, s: Surfaces) -> None:
    """The dog yard: six boxes with a name on each, straw, a picket line and
    a sledge with nobody on it.  (The dogs are a rig.)"""
    colours = (RED, TEAL, "#ffce3a", BLUE, ORANGE, "#2fae66")
    for k, (x, z, name) in enumerate(DOG_BOXES):
        f = "z+" if z < 60.0 else "z-"
        oz = OUT[f][1]
        s.reserve(rect(x - 3.4, x + 3.4, z - 3.6, z + 3.6))
        b.box([x, 2.2, z], [5.6, 4.4, 5.6], colours[k], decal="icederby_boards")
        for j, w in enumerate((6.6, 4.4, 2.2)):
            b.box([x, 4.8 + j * 0.9, z], [w, 0.9, 6.4], SNOW_HI if j else "#5a3a2a")
        b.box([x, 1.6, z + oz * 2.84], [2.8, 3.0, 0.16], BLACK, collide=False)
        _face(b, x, 3.9, z + oz * 2.8, 3.6, 1.0, f, sign_decal(name, CREAM, BLACK, 3.6), CREAM, d=0.2)
        slab(b, rect(x - 2.8, x + 2.8, min(z + oz * 3.8, z + oz * 8.4), max(z + oz * 3.8, z + oz * 8.4)), 0.24, 0.24, "#e8c860", studs=True)
    SPOT["dogs"] = [[x, 0.24, z + (6.0 if z < 60.0 else -6.0)] for x, z, _n in DOG_BOXES]
    # the picket line, posts and a rope
    for x in (217.0, 238.0, 259.0):
        b.box([x, 3.3, 63.0], [0.8, 6.6, 0.8], WOOD_DARK)
        s.reserve(rect(x - 1.0, x + 1.0, 62.0, 64.0))
    b.box([238.0, 6.1, 63.0], [42.0, 0.2, 0.2], "#c8b080", collide=False)
    # the sledge
    x, z = 246.0, 66.6
    for dz in (-1.3, 1.3):
        b.box([x, 0.3, z + dz], [11.0, 0.4, 0.4], WOOD_LIGHT)
        b.box([x - 5.6, 1.0, z + dz], [0.4, 1.4, 0.4], WOOD_LIGHT)
    b.box([x, 1.1, z], [8.0, 0.4, 3.0], WOOD)
    b.box([x + 1.0, 2.1, z], [4.4, 1.6, 2.6], "#3a6ac8")
    b.box([x + 4.2, 3.0, z], [0.4, 3.4, 3.0], WOOD_LIGHT)
    s.reserve(rect(x - 6.4, x + 5.0, z - 2.0, z + 2.0))
    _flag_sign(b, 218.0, 37.0, "HARROW HUSKIES", "z-", NAVY, "#ffe08a", 0.0, 8.0, 8.4)
    _lamp(b, 238.0, 63.0 - 4.4, 0.0, 12.0, WARM, "warm", pool=26.0)
    b.landmark(238.0, 62.0, "the dog yard", "eh")


# ========================================================= the ice harvest
ICEHOUSE = rect(220.0, 254.0, -92.0, -70.0)


def _harvest(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The ice harvest: a channel a hundred long sawn out of the lake, the
    blocks stacked along it, the hoist into Harrow Ice Co.'s barn; and round
    the corner the sauna, with the hole you are supposed to jump in after."""
    x0, x1, z0, z1 = CHANNEL
    bed, shelf = -3.0, -1.5
    slab(b, rect(x0 + 2.4, x1 - 2.4, z0 + 2.4, z1 - 2.4), bed, 3.0, "#1c5a7a", studs=True)
    for q in (rect(x0, x0 + 2.4, z0, z1), rect(x1 - 2.4, x1, z0, z1), rect(x0 + 2.4, x1 - 2.4, z0, z0 + 2.4),
              rect(x0 + 2.4, x1 - 2.4, z1 - 2.4, z1)):
        slab(b, q, shelf, shelf - bed + 3.0, "#3a8ab4", studs=True)
    b.water((x0 + x1) / 2.0, (z0 + z1) / 2.0, x1 - x0, z1 - z0, -0.8, "#1f8ac8")
    # sawn lines on the ice where the next rows will come out
    for k in range(5):
        z = z0 - 6.0 * (k + 1)
        if z > -214.0:
            slab(b, rect(x0, x1, z - 0.2, z + 0.2), 0.06, 0.06, "#e4f8ff", collide=False)
    # stacks of blocks, in steps you can climb
    for cx, cz, nx, nz, layers in ((213.0, -122.0, 2, 4, 3), (213.4, -156.0, 2, 3, 2), (252.0, -134.0, 1, 4, 2), (251.6, -176.0, 1, 3, 3)):
        for k in range(layers):
            for i in range(nx):
                for j in range(nz - k):
                    x, z = cx + (i - (nx - 1) / 2.0) * 4.6, cz + (j - (nz - 1 - k) / 2.0) * 4.6 + (k % 2) * 0.4
                    _ice(b, [x, 1.0 + 2.0 * k, z], [4.4, 2.0, 4.4], (PALACE, PALACE_HI, "#a4e4f8")[(i + j + k) % 3], 0.88)
        s.reserve(rect(cx - nx * 2.4, cx + nx * 2.4, cz - nz * 2.4, cz + nz * 2.4))
    # --- the ice house
    r = ICEHOUSE
    y, top = _shack(b, s, r, "#2a6a9a", h=13.4, trim=WHITE, roof="x", tiers=6, rise=1.5, under="#1c3a5a", floor="#e0c070",
                    doors={"z-": [(244.0, 252.0)], "z+": [(224.0, 232.0)], "x-": [(-84.0, -77.0)]},
                    windows={"z+": [(238.0, 246.0)], "x+": [(-85.0, -77.0)]})
    _plinth_sign(b, 233.0, 12.4, r[2] - 0.36, "HARROW ICE CO.", "z-", 14.0, 1.8, NAVY, "#ffe08a")
    wall_sign(b, 233.0, 10.5, r[2] - 0.36, 12.0, 1.2, sign_decal("SINCE THE ICE AGE", NAVY, WHITE, 10.0), "z-", NAVY)
    for i in range(3):
        for j in range(3 - i // 2):
            for k in range(2 if i < 2 else 1):
                _ice(b, [223.6 + i * 4.6, y + 1.3 + k * 2.6, -88.6 + j * 4.6], [4.4, 2.6, 4.4], (PALACE, PALACE_HI)[(i + j + k) % 2], 0.88)
    b.box([237.0, top - 1.2, -81.0], [32.0, 0.6, 0.6], STEEL_DARK, material="metal", collide=False)
    for x in (228.0, 240.0, 248.0):
        b.box([x, top - 0.45, -81.0], [0.4, 0.9, 0.4], STEEL_DARK, material="metal", collide=False)
    b.box([240.0, top - 2.6, -81.0], [0.3, 2.4, 0.3], STEEL, material="metal", collide=False)
    _ice(b, [240.0, top - 4.6, -81.0], [3.0, 1.8, 3.0], PALACE_HI, 0.88, collide=False)
    supply_ammo(b, 249.6, y, -73.4, "z-")
    _glow(b, 238.0, y, -78.0, 26.0, 12.0, "cyan")
    # the hoist, from the water up to the door in the gable (its blocks ride
    # up it: a rig)
    for x in (231.0, 237.0):
        for k in range(8):
            b.box([x, -0.6 + k * 1.5, -98.6 + k * 0.9], [0.8, 1.7, 1.4], "#d8502e", material="metal")
    b.box([234.0, 5.0, -95.0], [5.4, 0.6, 0.8], "#d8502e", material="metal")
    SPOT["hoist"] = [234.0, -1.6, -99.4, 234.0, 10.4, -92.6]
    # --- the sauna
    q = rect(214.0, 234.0, -238.0, -220.0)
    y, top = _shack(b, s, q, LOG_LIGHT, h=10.4, trim=CREAM, clad="icederby_logs", roof="x", tiers=4, rise=1.3, under=LOG_DARK,
                    floor=WOOD_LIGHT, light="#ffb060", doors={"z+": [(219.0, 226.0)], "x+": [(-232.0, -225.0)]},
                    windows={"x-": [(-233.0, -226.0)]}, pipe=(217.0, -235.0))
    _plinth_sign(b, 222.5, 10.6, q[3] + 0.36, "THE SWEATY PIKE", "z+", 11.0, 1.5, "#5a2a1a", "#ffe0a0")
    for k in range(3):
        slab(b, rect(q[0] + 5.0, q[1] - 0.8, q[2] + 0.8, q[2] + 7.4 - 2.2 * k), y + 1.5 * (k + 1), 1.5, WOOD_LIGHT if k % 2 else "#c89a68")
    b.box([217.2, y + 1.6, -234.6], [3.0, 3.2, 3.0], "#3a4458", material="metal")
    for dx, dz in ((-0.7, -0.6), (0.7, 0.5), (0.0, 0.0), (0.7, -0.7), (-0.7, 0.7)):
        b.box([217.2 + dx, y + 3.5, -234.6 + dz], [0.9, 0.8, 0.9], "#7a3a2a")
    _neon(b, [217.2, y + 1.6, -233.04], [1.6, 1.2, 0.12], "#ff7a2a")
    STEAM.append((217.2, y + 4.2, -234.6))
    supply_med(b, 232.0, y, -222.6, "x-")
    _glow(b, 224.0, y, -226.0, 14.0, 8.0, "red")
    px, pz = 244.0, -226.0
    for dx, dz, w, d in ((-3.8, 0.0, 1.4, 9.0), (3.8, 0.0, 1.4, 9.0), (0.0, -3.8, 6.2, 1.4), (0.0, 3.8, 6.2, 1.4)):
        b.box([px + dx, 0.5, pz + dz], [w, 1.0, d], PALACE_HI)
    b.box([px, 0.2, pz], [6.2, 0.4, 6.2], "#0c4a6c")
    _neon(b, [px, 0.46, pz], [5.6, 0.12, 5.6], WATER_LIT)
    s.reserve(rect(px - 4.8, px + 4.8, pz - 4.8, pz + 4.8))
    b.landmark(234.0, -146.0, "the ice harvest", "er")
    b.landmark(237.0, -81.0, "the ice house", "se")
    b.landmark(224.0, -229.0, "the sauna", "he")


# ======================================================= the toboggan hill
def _tower(b: Area, s: Surfaces) -> None:
    """The run: a tower of timber on top of the hill, forty-four up, and the
    chute off the front of it -- a hundred and thirty units of ice on a
    trestle, down over the road and the shore to the splat.  You can walk
    up it.  So can they."""
    top, deck = HILL_TOP, TOWER_Y
    r = rect(191.0, 209.0, 198.0, 214.0)
    for x in (r[0] + 0.9, r[1] - 0.9):
        for z in (r[2] + 0.9, r[3] - 0.9):
            b.box([x, (top + deck - 1.0) / 2.0, z], [1.8, deck - 1.0 - top, 1.8], LOG)
            b.box([x, deck + 5.4, z], [1.2, 10.8, 1.2], LOG)
    for yy in (top + 5.2, top + 10.4):
        for z in (r[2] + 0.9, r[3] - 0.9):
            b.box([200.0, yy, z], [16.0, 1.0, 1.0], LOG_DARK)
        for x in (r[0] + 0.9, r[1] - 0.9):
            b.box([x, yy, 206.0], [1.0, 1.0, 12.4], LOG_DARK)
    slab(b, r, deck, 1.0, DECK, studs=True)
    for q in (rect(r[0], 195.6, r[2], r[2] + 0.8), rect(204.4, r[1], r[2], r[2] + 0.8), rect(r[0], r[0] + 0.8, r[2] + 0.8, r[3]),
              rect(r[0] + 0.8, r[1], r[3] - 0.8, r[3]), rect(r[1] - 0.8, r[1], 205.6, r[3] - 0.8)):
        _rail(b, q, deck, LOG, SNOW_HI, 3.0)
    slab(b, _grow(r, 1.4), deck + 11.6, 0.8, LOG_DARK)
    ridge = _snow_gable(b, r, deck + 11.6, "z", 4, 1.6, "#5a3a2a", 1.4)
    b.box([200.0, ridge + 1.8, 206.0], [0.4, 3.6, 0.4], BRASS, material="metal")
    FLAGS.append((200.0, ridge + 3.2, 206.0))
    b.box([200.0, deck + 9.8, r[2] - 0.2], [15.0, 2.6, 0.6], NAVY)
    _face(b, 200.0, deck + 9.8, r[2] - 0.5, 13.0, 2.2, "z-", sign_decal("THE DROP", NAVY, "#ffe08a", 5.9), NAVY)
    supply_ammo(b, 194.6, deck, 211.0, "z-")
    b.box([206.4, deck + 1.6, 211.2], [3.0, 3.2, 2.4], RED)
    _face(b, 206.4, deck + 1.8, 210.0, 2.6, 2.0, "z-", sign_decal("KEEP ARMS IN", RED, WHITE, 1.3), RED)
    # the stair up, twice round
    flight(b, "x", 186.0, 206.0, 217.0, 223.4, top, 36.0, LOG_LIGHT, fill=top, rise=1.6)
    slab(b, rect(206.0, 213.0, 217.0, 223.4), 36.0, 36.0 - top, LOG_LIGHT)
    flight(b, "z", 217.0, 205.0, 209.0, 215.4, 36.0, deck, LOG_LIGHT, fill=top, rise=1.6)
    slab(b, rect(209.0, 215.4, 198.0, 205.0), deck, 1.0, LOG_LIGHT)
    for z in (198.8, 204.2):
        b.box([214.6, (top + deck - 1.0) / 2.0 - 1.0, z], [1.4, deck - 1.0 - top + 2.0, 1.4], LOG)
    for q, yy in ((rect(206.0, 213.0, 222.7, 223.4), 36.0), (rect(212.3, 213.0, 217.0, 222.7), 36.0),
                  (rect(214.7, 215.4, 198.0, 205.0), deck), (rect(209.0, 214.7, 198.0, 198.7), deck)):
        _rail(b, q, yy, LOG, SNOW_HI, 3.0)
    # the chute
    x0, x1, z0, z1 = CHUTE
    n = 46
    run, drop = (z1 - z0) / n, (deck - 0.3) / n
    for k in range(n):
        a, c = z1 - run * k, z1 - run * (k + 1)
        yy = deck - drop * (k + 1)
        slab(b, rect(x0, x1, c, a), yy, min(1.4, yy), "#c8f0ff" if k % 2 else "#b4e6fa")
        for sg in (-1.0, 1.0):
            e0, e1 = sorted(((x0 if sg < 0 else x1), (x0 if sg < 0 else x1) + sg * 0.9))
            slab(b, rect(e0, e1, c, a), yy + 1.6, min(2.6, yy + 1.6), RED if (k // 2) % 2 else WHITE)
        if k % 5 == 3 and yy > 6.0:
            foot = max(b.surface(x0 - 1.4, (a + c) / 2.0, yy - 2.0), 0.0)
            for x in (x0 - 1.4, x1 + 1.4):
                b.box([x, (foot + yy) / 2.0 - 0.4, (a + c) / 2.0], [1.2, yy - foot - 0.8, 1.2], LOG_DARK)
            b.box([200.0, yy - 1.9, (a + c) / 2.0], [12.4, 1.0, 1.0], LOG_DARK)
            for f in (0.35, 0.68):
                yb = foot + (yy - foot) * f
                if yb - foot > 8.0 or yy < 24.0 and yb - foot > 6.6:
                    b.box([200.0, yb, (a + c) / 2.0], [9.6, 0.8, 0.8], LOG_DARK)
    s.reserve(rect(x0 - 3.0, x1 + 3.0, z0 - 1.0, 112.0))
    SPOT["chute"] = [200.0, deck, z1, 200.0, 0.3, z0]
    # the splat: a drift with a hole in it the shape of somebody
    _heap(b, 200.0, 46.0, 11.0, 9.0, 0.0, 3, 1.7)
    s.reserve(rect(188.0, 212.0, 36.0, 56.0))
    b.box([200.0, 3.4, 52.4], [2.4, 3.6, 0.2], "#5a7ab0", collide=False)
    SPOT["splat"] = [200.0, 5.1, 46.0]
    _flag_sign(b, 208.4, 60.0, "SPLAT", "z-", ORANGE, WHITE, 0.0, 6.0, 4.6)
    # the kiosk on top, the lift's two ends and its pylons
    b.box([186.0, top + 3.6, 208.0], [5.6, 7.2, 6.0], "#2fae66", decal="icederby_boards")
    b.box([186.0, top + 7.6, 208.0], [7.0, 0.8, 7.4], "#5a3a2a")
    b.box([186.0, top + 8.3, 208.0], [6.4, 0.7, 6.8], SNOW_HI)
    _face(b, 188.8, top + 4.2, 208.0, 4.6, 3.4, "x+", "icederby_hatch", "#ffcf7a", material="neon")
    _glow(b, 193.0, top, 207.0, 14.0, 12.0, "warm")
    lift = []
    for x, z, h in ((246.0, 100.0, 13.0), (243.0, 124.0, 17.0), (235.0, 158.0, 17.0), (227.0, 190.0, 16.0), (221.0, 215.0, 11.0)):
        foot = b.surface(x, z, 40.0)
        end = z in (100.0, 215.0)
        b.box([x, foot + h / 2.0, z], [1.8, h, 1.8], "#ffce3a", material="metal")
        b.box([x, foot + h, z], [8.4, 0.9, 1.2], "#ffce3a", material="metal")
        b.box([x, foot + 0.6, z], [3.4, 1.2, 3.4], ROCK)
        if end:
            b.box([x, foot + h + 1.4, z], [9.6, 1.6, 6.0], "#d8323a", material="metal")
            b.box([x, foot + h + 2.5, z], [9.0, 0.6, 5.4], SNOW_HI)
        s.reserve(rect(x - 2.0, x + 2.0, z - 2.0, z + 2.0))
        lift.append([x, foot + h, z])
    SPOT["lift"] = lift
    b.landmark(200.0, 172.0, "the toboggan hill", "ecp")
    b.landmark(200.0, 206.0, "the tower", "spc")


# ==================================================== the open ice, dressed
def _floes(b: Area, s: Surfaces, rng: random.Random) -> None:
    """What the wind and the cold do to a lake nobody has swept: drifts in
    long steps, plates heaved up a hand or a knee, boulders of old ice."""
    def lay(q: Rect, top: float, c: str, least: float) -> Optional[Rect]:
        # like Surfaces.lay, but no slivers; returns the biggest piece laid
        best = None
        for piece in carve(q, s.laid):
            w, d = piece[1] - piece[0], piece[3] - piece[2]
            if min(w, d) < least:
                continue
            slab(b, piece, top, top, c, studs=True)
            if best is None or w * d > (best[1] - best[0]) * (best[3] - best[2]):
                best = piece
        s.laid.append(q)
        return best

    def drift(cx: float, cz: float, rx: float, rz: float, tiers: int) -> None:
        tops = [0.5 * (k + 1) + (0.4 if k > 1 else 0.0) for k in range(tiers)]
        for k in reversed(range(tiers)):
            f = 1.0 - 0.3 * k
            for q in ellipse_rects(cx, cz, rx * f, rz * f, 4.0, 2.0):
                lay(q, tops[k], (SNOW, SNOW_HI, "#f0f8ff")[k % 3], 1.0)
    # the old pond, swept: a bank of snow round it, scored by one pair of skates
    for q in (rect(SKATE[0] - 3.0, SKATE[1] + 3.0, SKATE[3], SKATE[3] + 3.0), rect(SKATE[0] - 3.0, SKATE[1] + 3.0, SKATE[2] - 3.0, SKATE[2]),
              rect(SKATE[0] - 3.0, SKATE[0], SKATE[2], SKATE[3]), rect(SKATE[1], SKATE[1] + 3.0, SKATE[2], SKATE[3])):
        s.lay(q, 0.9, SNOW_HI, studs=True)
    s.reserve(SKATE)
    _flat(b, (SKATE[0] + SKATE[1]) / 2.0, 0.05, (SKATE[2] + SKATE[3]) / 2.0, 54.0, 38.0, "icederby_skates")
    spots = [(-22.0, 68.0, 13.0, 6.0, 3), (66.0, 72.0, 15.0, 7.0, 3), (-28.0, -106.0, 14.0, 9.0, 3), (62.0, -96.0, 15.0, 8.0, 3),
             (-68.0, -118.0, 10.0, 5.0, 2), (132.0, 78.0, 12.0, 8.0, 3), (118.0, -110.0, 14.0, 7.0, 3), (176.0, -112.0, 16.0, 8.0, 4),
             (200.0, -120.0, 10.0, 6.0, 2), (142.0, 112.0, 10.0, 4.0, 2), (250.0, -40.0, 10.0, 12.0, 4), (236.0, -30.0, 9.0, 6.0, 2),
             (-232.0, -140.0, 14.0, 9.0, 4), (-240.0, -176.0, 9.0, 14.0, 3), (-160.0, -200.0, 9.0, 13.0, 4), (-166.0, -236.0, 14.0, 8.0, 3),
             (-120.0, -226.0, 18.0, 8.0, 4), (-76.0, -232.0, 14.0, 9.0, 3), (96.0, -220.0, 6.0, 14.0, 2), (92.0, -170.0, 7.0, 10.0, 3),
             (-240.0, 100.0, 11.0, 5.0, 3), (-180.0, 108.0, 9.0, 4.0, 2), (-84.0, 104.0, 12.0, 4.0, 2), (-40.0, 96.0, 10.0, 5.0, 3),
             (210.0, 24.0, 12.0, 7.0, 3), (246.0, 24.0, 9.0, 8.0, 2), (134.0, -90.0, 9.0, 6.0, 3), (84.0, 92.0, 9.0, 7.0, 3),
             (-52.0, 60.0, 7.0, 5.0, 2), (-128.0, -132.0, 0.0, 0.0, 0), (176.0, -136.0, 9.0, 5.0, 2), (228.0, 112.0, 8.0, 3.0, 2)]
    for cx, cz, rx, rz, t in spots:
        if t:
            drift(cx, cz, rx, rz, t)
    # boulders of old ice, where the drifts leave room
    for _ in range(60):
        x, z = rng.uniform(-250.0, 250.0), rng.uniform(-250.0, 100.0)
        w, d, h = rng.uniform(2.2, 4.6), rng.uniform(2.0, 4.0), rng.uniform(1.0, 2.6)
        q = rect(x - w / 2.0, x + w / 2.0, z - d / 2.0, z + d / 2.0)
        if _hits(_grow(q, 2.4), s.laid) or _hits(q, [rect(-64.0, 104.0, -66.0, 46.0)]):
            continue
        s.reserve(q)
        b.box([x, h / 2.0, z], [w, h, d], rng.choice(FROST))
        if h > 1.6:
            b.box([x, h + 0.15, z], [w - 0.4, 0.3, d - 0.4], SNOW_HI)
    # plates heaved up: whatever is still bare gets a step in it
    k = 0
    for i in range(9):
        for j in range(6):
            x = -262.0 + i * 58.0 + rng.uniform(-8.0, 8.0)
            z = -252.0 + j * 60.0 + rng.uniform(-8.0, 8.0)
            w, d = rng.uniform(26.0, 46.0), rng.uniform(20.0, 38.0)
            q = rect(max(-262.0, round(x)), min(262.0, round(x + w)), max(-262.0, round(z)), min(104.0, round(z + d)))
            if q[1] - q[0] < 6.0 or q[3] - q[2] < 6.0:
                continue
            top = rng.choice((0.35, 0.6, 0.85))
            big = lay(q, top, ICE_C[k % 4], 3.0)
            k += 1
            if big and min(big[1] - big[0], big[3] - big[2]) > 11.0:
                # what the knock did to it
                n = round(min(big[1] - big[0], big[3] - big[2], 26.0) - 1.0, 1)
                _flat(b, (big[0] + big[1]) / 2.0, top, (big[2] + big[3]) / 2.0, n, n, "icederby_crack%d" % (1 + k % 2))
    # the northern lights lying on the ice
    for x, z, w, d, g in ((-90.0, -124.0, 70.0, 40.0, "green"), (130.0, -120.0, 80.0, 50.0, "violet"), (-230.0, -110.0, 50.0, 60.0, "violet"),
                          (120.0, 90.0, 60.0, 40.0, "green"), (240.0, -20.0, 50.0, 60.0, "green"), (-30.0, 80.0, 50.0, 34.0, "violet"),
                          (-200.0, -232.0, 90.0, 40.0, "green"), (92.0, -200.0, 26.0, 70.0, "green")):
        b.box([x, 0.9, z], [w, d, 0.04], "#ffffff", r=[-math.pi / 2.0, 0.0, 0.0], decal="icederby_glow_" + g, collide=False,
              material="neon", alpha=-1.0)


# ======================================================= what keeps it going
def _bulbs() -> None:
    """Strings of bulbs, from one thing that stands to another: over the
    streets of the town, down both avenues, along the terrace."""
    for a, c in (((-70.0, 16.6, 1.6), (-68.0, 13.7, -22.2)), ((-94.0, 16.6, 1.6), (-90.0, 12.0, -21.2)),
                 ((-124.0, 13.0, -0.8), (-123.5, 18.2, -35.2)), ((-184.0, 24.0, 19.2), (-190.0, 12.4, -20.8)),
                 ((-242.0, 17.0, 4.8), (-246.0, 13.2, -18.7)), ((-240.0, 12.2, 65.4), (-242.0, 17.2, 35.2)),
                 ((-78.0, 12.2, 65.5), (-80.0, 16.6, 40.5)), ((-174.0, 12.4, 65.2), (-182.0, 15.2, 50.9)),
                 ((10.4, 26.6, 22.4), (0.0, 28.4, 88.7)), ((29.6, 26.6, 22.4), (40.0, 28.4, 88.7)),
                 ((10.4, 26.6, -42.4), (7.0, 25.6, -143.2)), ((29.6, 26.6, -42.4), (33.0, 25.6, -143.2)),
                 ((-76.0, 21.6, 172.6), (-61.0, 21.6, 172.6)), ((-61.0, 21.6, 172.6), (-35.0, 21.6, 172.6)),
                 ((-35.0, 21.6, 172.6), (12.0, 21.6, 172.6)), ((64.0, 22.4, 195.0), (92.0, 22.4, 195.0)),
                 ((140.0, 18.2, -0.6), (150.0, 13.2, 26.0)), ((125.0, 28.6, -30.0), (151.0, 13.4, -22.0))):
        STRINGS.extend((a, c))


def _more_supplies(b: Area) -> None:
    supply_ammo(b, AX + 17.4, GAL, AZ - 6.4, "x-")
    supply_med(b, -76.6, GAL, -15.6, "z+")
    # propane round the rink: at the gates, and between the stands
    for x, z in ((-44.0, -25.0), (-44.0, 5.0), (11.0, 38.0), (29.0, -58.0)):
        barrel_spot(b, x, 0.0, z)


def _zombie_spawns(b: Area) -> None:
    """Where they come from: up out of the fishing holes, first of all; out
    of the woods, off the far shore, along the channel, and out of the dark
    ends of the Aquascope."""
    for x, z in HOLES:
        b.zombie_spawn(x, z, "hole")
    # the shores: west, south, east
    for x, z in ((-250.0, -120.0), (-248.0, -216.0), (-150.0, -246.0), (-60.0, -248.0), (10.0, -256.0), (92.0, -250.0),
                 (160.0, -252.0), (250.0, -240.0), (254.0, -60.0), (256.0, 28.0), (254.0, 98.0), (-250.0, 112.0)):
        b.zombie_spawn(x, z, "shore")
    # the woods behind the bank, and the ends of the road
    for x, z, y in ((-206.0, 247.0, 14.0), (-150.0, 262.0, 16.0), (-262.0, 236.0, BENCH), (84.0, 262.0, 16.0), (108.0, 246.0, 14.0),
                    (-262.0, 166.0, SHORE), (264.0, 150.0, None), (150.0, 268.0, None)):
        b.zombie_spawn(x, z, "woods", y=y)
    # the open channel
    b.zombie_spawn(234.0, -150.0, "water", y=-3.0)
    b.zombie_spawn(234.0, -186.0, "water", y=-3.0)


def _marks(b: Area) -> None:
    for x, z, name, use in (
            (-32.0, 206.0, "Harrow Lodge", "shp"), (-10.0, 176.0, "the lodge terrace", "shp"),
            (77.0, 214.0, "Sal's diner", "she"), (80.0, 172.0, "the car park", "he"),
            (-250.0, 200.0, "the sugar shack", "se"), (-186.0, 206.0, "the camp fire", "he"),
            (-190.0, 128.0, "the marina yard", "ec"), (20.0, 120.0, "the boathouse", "shp"),
            (20.0, 70.0, "the Aquascope", "er"), (AX, AZ, "the rink", "hr"), (-12.0, 34.0, "the north stands", "spc"),
            (54.0, -56.0, "the south stands", "spc"), (106.0, -10.0, "the derby stage", "she"),
            (100.0, 36.0, "the weigh-in", "ec"), (-80.0, 20.0, "the Ice Hole", "shp"), (-131.0, 14.0, "the casino", "eh"),
            (-184.0, 36.0, "the chapel", "se"), (-242.0, 20.0, "the Keep", "spc"), (-235.0, 78.0, "Hotel Brrr", "spc"),
            (-120.0, -36.0, "the trout", "es"), (-188.0, -26.0, "the school bus", "e"), (-65.0, -34.0, "the Dancing Cod", "sh"),
            (-247.0, -34.0, "the frozen bank", "e"), (-201.0, 75.0, "the Frozen Coconut", "he"),
            (-129.0, 80.0, "the upside-down house", "ec"), (-250.0, -10.0, "the lighthouse", "e"),
            (-175.0, -70.0, "the last gas", "er")):
        b.landmark(x, z, name, use)


def _rigs(b: Area) -> None:
    """Everything that moves, for the client (static/js/worlds/last_light/
    icederby.js draws them)."""
    p = SPOT
    cx = [[x, y, z] for x, y, z in CRACKS]
    b.rig("icederby_sky", 0.0, 0.0, 0.0)
    b.rig("icederby_holes", 0.0, -0.4, 0.0, points=[[x, -0.4, z] for x, z in HOLES])
    b.rig("icederby_zamboni", AX, 0.2, AZ, rx=46.0, rz=20.0)
    b.rig("icederby_score", *p["score"])
    b.rig("icederby_horn", 95.2, STAGE_Y + 9.0, AZ, lever_p=[103.0, STAGE_Y + 3.95, AZ + 8.4], tank_p=[110.6, STAGE_Y + 7.2, AZ])
    b.rig("icederby_beams", AX, 0.2, AZ, points=[[89.0, STAGE_Y + 23.0, -36.0 + 7.0 + k * 7.6] for k in range(6)],
          lamps=[[90.0, STAGE_Y + 26.0, -34.8], [90.0, STAGE_Y + 26.0, 14.8]])
    b.rig("icederby_sturgeon", 100.0, 45.8, 36.0, dial_p=[100.0, 18.4, 47.98])
    b.rig("icederby_fishes", (HOLLOW[0] + HOLLOW[1]) / 2.0, -16.0, (HOLLOW[2] + HOLLOW[3]) / 2.0, area=list(HOLLOW),
          bed=BED, top=UNDER, keep_p=[AX, GAL, AZ])
    b.rig("icederby_cousin", AX + 25.0, -13.0, AZ, eye_p=[AX, GAL + 5.0, AZ])
    b.rig("icederby_weed", AX, BED, -84.0, points=WEEDS)
    b.rig("icederby_strings", 0.0, 0.0, 0.0, lines_path=[list(q) for q in STRINGS])
    b.rig("icederby_smoke", 0.0, 0.0, 0.0, points=[list(q) for q in STEAM])
    b.rig("icederby_steam", 0.0, 0.0, 0.0, points=[[-32.0, ROOF_Y + 3.2, 214.0], [-254.0, 33.6, 202.0], [-246.0, 33.6, 202.0],
                                                  [-250.0, 14.2, 204.0], [244.0, 0.6, -226.0]] + [list(q) for q in VATS])
    b.rig("icederby_fires", 0.0, 0.0, 0.0, points=[list(q) for q in FIRES] + [[-32.0, LODGE_Y + 2.2, 226.6], [-186.0, BENCH + 1.0, 206.0]])
    b.rig("icederby_flags", 0.0, 0.0, 0.0, points=[list(q) for q in FLAGS])
    b.rig("icederby_dogs", 238.0, 0.3, 63.0, points=p["dogs"])
    b.rig("icederby_lift", 234.0, 20.0, 158.0, cable_path=p["lift"])
    c = p["chute"]
    b.rig("icederby_toboggan", 200.0, 22.0, 130.0, from_p=c[:3], to_p=c[3:], splat_p=p["splat"])
    b.rig("icederby_minnow", *p["minnow"])
    b.rig("icederby_bell", *p["bell"], vane_p=p["vane"])
    b.rig("icederby_pole", *p["pole"])
    d = p["disco"]
    b.rig("icederby_dance", (d[0] + d[1]) / 2.0, d[4], (d[2] + d[3]) / 2.0, area=d[:4], ceil=d[4] + 12.0)
    q = p["phone"]
    b.rig("icederby_mayor", *p["mayor"], phone_p=q[:3], hole_p=q[3:])
    b.rig("icederby_mast", *p["mast"])
    b.rig("icederby_sushi", *p["sushi"])
    b.rig("icederby_angler", *p["angler"])
    b.rig("icederby_lighthouse", *p["lighthouse"])
    b.rig("icederby_prop", *p["prop"], points=p["plane_lights"])
    b.rig("icederby_yeti", *p["yeti"])
    b.rig("icederby_still", *p["still"])
    b.rig("icederby_flake", *p["flake"])
    b.rig("icederby_queen", *p["queen"], crystal_p=p["chandelier"])
    h = p["hoist"]
    b.rig("icederby_hoist", h[0], 0.0, -146.0, from_p=h[:3], to_p=h[3:], area=list(CHANNEL))
    b.rig("icederby_cracks", 0.0, 0.0, 0.0, points=cx)
    b.rig("icederby_beacon", *p["plough"])
    b.rig("icederby_catapult", *p["catapult"], target_p=[-150.0, 0.4, 40.0])
    b.rig("icederby_skater", (SKATE[0] + SKATE[1]) / 2.0, 0.05, (SKATE[2] + SKATE[3]) / 2.0, area=list(SKATE))
    b.rig("icederby_runaway", 190.0, 0.3, -10.0, x0=132.0, x1=258.0)
    b.rig("icederby_fans", AX, 10.0, AZ, points=p["fans"])
    b.rig("icederby_periscope", 150.0, -0.4, -92.0)
    b.rig("icederby_traffic", -150.0, 17.0, -10.0, posts_path=[[-159.4, 18.0, -20.6], [-140.6, 18.0, 0.6]])
    b.rig("icederby_neonfish", -32.0, ROOF_Y + 7.2, 188.6)


def _fans(b: Area) -> None:
    """The crowd: snowmen, sat about the stands in scarves.  Their heads
    follow the play (a rig puts them on)."""
    heads = []
    for k, (x, row, z) in enumerate(((-28.0, 4, 42.6), (-22.0, 3, 38.6), (-10.0, 4, 42.6), (3.0, 3, 38.6), (38.0, 3, 38.6),
                                     (-29.0, 4, -62.6), (-12.0, 3, -58.6), (2.0, 4, -62.6), (37.0, 4, -62.6), (50.0, 3, -58.6), (69.0, 4, -62.6))):
        y = 2.0 * (row + 1)
        c = (RED, BLUE, "#ffce3a", GREEN, ORANGE)[k % 5]
        b.box([x, y + 1.6, z], [3.4, 2.0, 2.6], SNOW_HI)
        b.box([x, y + 3.5, z], [2.6, 1.8, 2.2], SNOW)
        b.box([x, y + 4.6, z], [2.8, 0.5, 2.4], c)
        heads.append([x, y + 4.85, z])
    SPOT["fans"] = heads
