"""Yuletown, U.S.A. -- the Christmas park out on the desert highway, a night
in the middle of July.

It is forty degrees at ten in the evening.  The snow is polyester, the Alps
round the edge are plywood, every bulb is lit, and everybody who worked here
was dressed as an elf.

Layout (north is +z; the numbers are heights):

  z +280 ~~~~~~~~~~~~~~~~~~~~~~~~~~~ THE ALPS (painted) ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
          THE REINDEER BARN      THE SUMMIT HUT (38)            THE NORTH POLE: a plaster
          hayloft (11), Gary's   THE DRY SLOPE: six terraces,   iceberg in four ledges
          paddock, the French    the chairlift, ten lords;      (7, 14, 21, 28), its pole;
          quarter    . . . . . . THE SNOW STORE, a tunnel . . . THE ICE CAVE inside it
  z +150 the cascade | ====== THE UPPER TERRACE (14) ======== |       \\ the icicle bridge (28)
          THE OLD    | SANTA'S       THE DISPATCH:  THE POST  | =======\\================\\
          MILL (14)--| WORKSHOP      the lever (28) OFFICE    |  THE GULLY   THE LIFT HILL
  z  +66  =stream=   |- THE VAULT -[ the grand stairs ]- DEAD |  (-12)       of BLITZEN'S DROP:
          THE SNOW   | MRS.          SANTA'S SQUARE  LETTERS -|  the staff   a stair to the
          GLOBE ==== | CLAUS'S       (4): the tree,  THE NUT- |  bridge      crest (40)
  z    0  kissing    | DINER (safe)  the balconies   CRACKER  |              the station
          bridge     |               (17), the train THEATRE  |
  z  -52             | THE TILT-A-   GINGERBREAD ROW THE      |  THE BACKLOT (staff only: it
          THE TREE   | COCOA         on CANDY CANE   BAUBLE   |  is not Christmas back here):
          LOT        |               LANE            WHEEL    |  the prop shed, the break room
  z -140  THE SWAN   ============== THE GATE, U.S.A. =========================================
          POND
          THE NOEL MOTEL   THE GIANT REINDEER    THE CAR PARK: three rows named HO, and a sea
          (no room)        (26, and a scaffold)  of inflatable snowmen
  z -280 ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

  under it all, THE UTILIDOR (-13): the staff tunnels, painted cheerful as far
  as a guest could ever see and plain after that -- the costume hall with the
  machine that works the tree, the elf canteen, the plant that keeps the North
  Pole at fourteen degrees.  Ways in: beside the cocoa cups, down a chimney at
  the gate, through the theatre's foyer, the vault, the gully, the backlot.

Everybody deploys in Mrs. Claus's Diner, on the west side of the square.

What makes it this place:

* **The sleigh.**  Nine plywood reindeer and a sleigh the size of a bus stand
  on the roof of the Dispatch.  Pull the lever on its balcony and they rear up
  and go: down over the grand stairs, round over the square, bells and all --
  and everything in the park comes to see Santa, into the middle of a ring of
  balconies.
* **The ring.**  A balcony runs right round the square at the first floor, from
  the diner over Gingerbread Row to the theatre, and joins the terrace at both
  ends.  A toy train goes round on its parapet.
* **The high route.**  The post office's roof, the icicle bridge, the iceberg's
  shoulder, the coaster's crest and down its lift hill: half way round the
  park without touching the ground.
* **The twelve days.**  A partridge in a palm tree is only the first of them;
  each has a little red plate by it.  (The list is in the client's script.)
"""
from __future__ import annotations

import math
import random
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from .kit import (
    CONCRETE, CONCRETE_DARK, FLOOR, STEEL, STEEL_DARK, WOOD, WOOD_DARK, WOOD_LIGHT, Area, Surfaces,
    barrel_spot, building, car, carve, deploy_pad, flight, holed_wall, plate, rect, room_walls,
    sign_decal, slab, strip_light, supply_ammo, supply_med, threshold, wall, wall_sign)
from ..relay.kit import board_letters, ellipse_rects

Rect = Tuple[float, float, float, float]
Point = Tuple[float, float, float]

HALF = 280.0
GROUND = "#8f8a40"
FOG = 720.0
SKY = {"top": "#33228a", "horizon": "#b23f78", "sun": [-0.40, 0.80, -0.45],
       "clouds": 0.30, "tint": "#ffc49a"}
AMBIENT = "#c8a0c0"

# ----------------------------------------------------------------- palette
RED = "#d8202e"
RED_DK = "#9c1622"
GREEN = "#1f9a4a"
GREEN_DK = "#14663a"
WHITE = "#f8f5f0"
GOLD = "#f5b92c"
SNOW = "#f3f5ff"
SNOW_SH = "#d3daf2"
PINE = "#1d7040"
PINE_HI = "#2a8a50"
GINGER = "#b0662e"
GINGER_DK = "#7e4420"
ICING = "#fff6ee"
MINT = "#93e6c4"
PINK = "#f58fb4"
SKYB = "#7fc4f2"
BUTTER = "#f8dc72"
LILAC = "#c3a2ea"
TIMBER = "#5c3524"
COBBLE = "#cfc3d6"
COBBLE_DK = "#a99ab6"
STONE = "#94707e"
STONE_DK = "#74566a"
BRICK = "#a5463f"
GRASS = GROUND
GRASS_HI = "#a3984a"
GRASS_GR = "#76903a"
DUST = "#c2a266"
ICE = "#b9e2fa"
ICE_DK = "#86c0ea"
ICE_LT = "#e6f5ff"
TAR = "#4c4659"
CREAM = "#f3e6cc"
STAFF = "#b9b4a4"            # behind the scenes, everything is this colour
STAFF_DK = "#8d897c"
WARM = "#ffd489"
LIT = "#ffe9b0"
NEON_RED = "#ff3a4e"
NEON_GRN = "#3dff8c"
NEON_BLU = "#5ac8ff"
NEON_PNK = "#ff7ad0"
BULBS = ("#ff3b3b", "#3aff6e", "#ffd23a", "#4aa8ff", "#ff7adf")

# ------------------------------------------------------------------ levels
V = 4.0                      # the village: the square and what stands on it
T = 14.0                     # the upper terrace
R = 17.0                     # the ring of balconies, and the diner's first floor
U = -13.0                    # the utilidor's floor
UC = -1.0                    # ... and its ceiling
GF = -12.0                   # the coaster gully's floor

# ------------------------------------------------------------------ places
VIL = rect(-124.0, 128.0, -116.0, 66.0)
TER = rect(-130.0, 130.0, 66.0, 150.0)
STREAM = rect(-152.0, -138.0, -134.0, 150.0)
POND = rect(-190.0, -138.0, -172.0, -134.0)
GULLY = rect(138.0, 168.0, -112.0, 84.0)
GUL_S = rect(142.0, 164.0, -136.0, -112.0)
GUL_N = rect(142.0, 164.0, 84.0, 108.0)
DIN = rect(-120.0, -64.0, -34.0, 26.0)
THE = rect(64.0, 126.0, -40.0, 40.0)
GRAND = rect(-18.0, 18.0, 46.0, 66.0)
VAULT = rect(-64.0, -20.0, 70.0, 118.0)
LETT = rect(20.0, 64.0, 70.0, 118.0)
DIS = rect(-26.0, 26.0, 84.0, 120.0)
WSH = rect(-126.0, -42.0, 84.0, 144.0)
PST = rect(36.0, 110.0, 84.0, 134.0)
TREE = (0.0, 0.0)
CUPS = (-84.0, -82.0)
GLOBE = (-216.0, -4.0)
POLE = (228.0, 219.0)

# the utilidor
MAIN = rect(-122.0, 138.0, -52.0, -40.0)
NORTH = rect(-46.0, -34.0, -40.0, 70.0)
HALLC = rect(-32.0, 14.0, -22.0, 16.0)          # the costume hall
CANT = rect(-92.0, -48.0, -24.0, 14.0)          # the elf canteen
PLANT = rect(24.0, 62.0, -28.0, 12.0)           # the chiller plant
SOUTH = rect(36.0, 48.0, -140.0, -52.0)
EAST = rect(168.0, 196.0, -52.0, -40.0)         # on from the gully to the backlot
# its stairs: (rect, axis, low end, high end, the height at the top)
ST_CUPS = rect(-122.0, -112.0, -84.0, -52.0)
ST_THE = rect(70.0, 78.0, -40.0, -10.0)
ST_VAULT = rect(-46.0, -34.0, 70.0, 100.0)
ST_GATE = rect(36.0, 48.0, -166.0, -140.0)
ST_BACK = rect(196.0, 222.0, -52.0, -40.0)
POOL = rect(-216.0, -186.0, -232.0, -212.0)      # the motel's, full of polyester

DIAG = math.pi / 4.0


def build(b: Area) -> None:
    rng = random.Random(0x1225)
    b.extra.update({"weather": "motes", "accent": "#ff5a5a"})
    s = Surfaces(b)
    for f in STAGES:
        f(b, s, rng)


# ================================================================ helpers
def _wrap(part: Dict) -> Dict:
    """Print the part's decal over its whole surface, not just its front."""
    part["dw"] = 1
    return part


def _floor_print(b: Area, x: float, y: float, z: float, w: float, d: float, decal: str, turns: int = 0) -> None:
    """Something painted on a floor: only the paint is there (the floor's own
    studs show through it), lying a hair above it."""
    b.box([x, y, z], [w, d, 0.06], WHITE, r=[-math.pi / 2.0, turns * math.pi / 2.0, 0.0], collide=False,
          alpha=-1.0, decal=decal)


def _letters(b: Area, x: float, y: float, z: float, text: str, h: float, facing: str) -> None:
    """A name, a board to a letter: white on the park's dark red."""
    board_letters(b, x, y, z, text, h, RED_DK, WHITE, facing=facing)


def _candy(b: Area, x: float, z: float, y0: float, y1: float, w: float = 1.4,
           colour: str = RED, collide: bool = True) -> None:
    """A candy-striped post."""
    _wrap(b.cyl([x, (y0 + y1) / 2.0, z], [w, y1 - y0, w], colour, collide=collide,
                decal="yule_candypole"))


def _cane(b: Area, x: float, z: float, y: float = 0.0, h: float = 13.0, way: str = "x+",
          colour: str = RED, lamp: str = LIT) -> None:
    """A candy-cane lamp post: a striped pole, the crook in three bends, a
    lantern hanging off the end of it and the light it throws on the floor."""
    dx, dz = {"x+": (1, 0), "x-": (-1, 0), "z+": (0, 1), "z-": (0, -1)}[way]
    _candy(b, x, z, y, y + h, 1.2, colour)
    b.box([x, y + 0.4, z], [2.6, 0.8, 2.6], GREEN_DK)

    def bit(off: float, up: float, length: float, lean: float, c: str) -> None:
        r = [0.0, 0.0, -lean * dx] if dx else [lean * dz, 0.0, 0.0]
        b.box([x + dx * off, y + h + up, z + dz * off], [1.1, length, 1.1], c, r=r, collide=False)
    bit(0.45, 0.5, 1.9, 0.62, WHITE)
    bit(1.75, 1.35, 2.0, 1.45, colour)
    bit(3.0, 0.85, 1.7, 2.4, WHITE)
    lx, lz = x + dx * 3.5, z + dz * 3.5
    b.box([lx, y + h - 0.25, lz], [0.5, 1.2, 0.5], GREEN_DK, collide=False)
    b.box([lx, y + h - 1.0, lz], [2.2, 0.5, 2.2], GREEN_DK)
    b.box([lx, y + h - 2.1, lz], [1.6, 1.8, 1.6], lamp, material="neon")
    _pool(b, lx, lz, y, 13.0, lamp)


def _pool(b: Area, x: float, z: float, y: float, size: float, colour: str = LIT) -> None:
    """The light a lamp throws on the floor: two soft discs."""
    b.cyl([x, y + 0.05, z], [size, 0.06, size], colour, material="neon", alpha=0.10, collide=False)
    b.cyl([x, y + 0.09, z], [size * 0.55, 0.06, size * 0.55], colour, material="neon", alpha=0.13, collide=False)


def _facing(side: str) -> Tuple[bool, float]:
    """(does the wall run along x?, which way is out)."""
    return side in ("z-", "z+"), (-1.0 if side.endswith("-") else 1.0)


def _window(b: Area, side: str, at: float, u: float, y: float, w: float = 5.0, h: float = 6.0,
            kind: str = "yule_win_warm", frame: str = WHITE, box: str = "", shutters: str = "", flat: bool = False) -> None:
    """A lit window on the face of a wall: the panes and their frame are
    painted (and glow), the head, the sill, the shutters and the flower box
    are real.  ``at`` is the wall's face, ``u`` the middle of the window along
    it; ``flat`` keeps it out of a walkway that runs past."""
    along_x, out = _facing(side)
    turn = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}[side]

    def put(du: float, dy: float, su: float, sy: float, d: float, c: str, **kw) -> None:
        if along_x:
            b.box([u + du, y + dy, at + out * d / 2.0], [su, sy, d], c, **kw)
        else:
            b.box([at + out * d / 2.0, y + dy, u + du], [d, sy, su], c, **kw)
    p = [u, y, at + out * 0.14] if along_x else [at + out * 0.14, y, u]
    b.box(p, [w, h, 0.24], WARM, r=[0.0, turn, 0.0], material="neon", decal=kind)
    put(0.0, h / 2.0 + 0.3, w + 1.2, 0.6, 0.34 if flat else 0.7, frame)
    put(0.0, -h / 2.0 - 0.3, w + 1.6, 0.6, 0.34 if flat else 1.1, SNOW)
    if shutters:
        for sgn in (-1.0, 1.0):
            put(sgn * (w / 2.0 + 1.0), 0.0, 1.8, h, 0.3, shutters)
    if box:
        put(0.0, -h / 2.0 - 1.2, w + 0.6, 1.2, 1.4, box)
        put(0.0, -h / 2.0 - 0.2, w, 0.9, 1.2, RED, decal="yule_wrap_dot")


def _drips(b: Area, side: str, at: float, lo: float, hi: float, y: float, rng: random.Random,
           colour: str = ICING, step: float = 3.6, long: float = 2.2) -> None:
    """Icing (or polyester snow) hanging over an edge in scallops."""
    along_x, out = _facing(side)
    n = max(2, int(round((hi - lo) / step)))
    w = (hi - lo) / n
    for k in range(n):
        d = long * (0.45 + 0.55 * ((k * 7 + 3) % 5) / 4.0) * rng.uniform(0.85, 1.1)
        u = lo + (k + 0.5) * w
        if along_x:
            b.box([u, y - d / 2.0, at + out * 0.2], [w - 0.12, d, 0.4], colour)
        else:
            b.box([at + out * 0.2, y - d / 2.0, u], [0.4, d, w - 0.12], colour)


def _gable(b: Area, area: Rect, y: float, colour: str, along: str = "x", tiers: int = 5,
           rise: float = 1.6, over: float = 1.4, snow: str = SNOW, cap: float = 0.5) -> float:
    """A chalet roof: broad stepped tiers in the roof's colour, every tread of
    them under a blanket of snow that stops short of the edge.  Returns the
    height of the ridge."""
    x0, x1, z0, z1 = area[0] - over, area[1] + over, area[2] - over, area[3] + over
    prev = None
    for i in range(tiers + 1):
        f = i / (tiers + 0.55)
        if along == "x":
            inset = (z1 - z0) / 2.0 * f
            r = (x0, x1, z0 + inset, z1 - inset)
        else:
            inset = (x1 - x0) / 2.0 * f
            r = (x0 + inset, x1 - inset, z0, z1)
        if prev is not None and snow:
            # the snow on the tread below: two strips either side of this tier
            t = y + rise * i
            if along == "x":
                strips = [(r[0] + 0.4, r[1] - 0.4, prev[2] + 0.7, r[2]), (r[0] + 0.4, r[1] - 0.4, r[3], prev[3] - 0.7)]
            else:
                strips = [(prev[0] + 0.7, r[0], r[2] + 0.4, r[3] - 0.4), (r[1], prev[1] - 0.7, r[2] + 0.4, r[3] - 0.4)]
            for st in strips:
                slab(b, st, t + cap, cap, snow)
        slab(b, r, y + rise * (i + 1), rise, colour)
        prev = r
    top = y + rise * (tiers + 1)
    if snow:
        slab(b, (prev[0] + 0.4, prev[1] - 0.4, prev[2] + 0.3, prev[3] - 0.3), top + cap, cap, snow)
        top += cap
    return top


def _posts(b: Area, area: Rect, y0: float, y1: float, colour: str, t: float = 1.6, proud: float = 0.35) -> None:
    """Corner boards: a post at every corner of a building, proud of both faces."""
    x0, x1, z0, z1 = area
    for cx, sx in ((x0, -1.0), (x1, 1.0)):
        for cz, sz in ((z0, -1.0), (z1, 1.0)):
            b.box([cx - sx * (t / 2.0 - proud), (y0 + y1) / 2.0, cz - sz * (t / 2.0 - proud)],
                  [t, y1 - y0, t], colour)


def _band(b: Area, area: Rect, y: float, h: float, colour: str, proud: float = 0.45,
          sides: Sequence[str] = ("x-", "x+", "z-", "z+"),
          gaps: Optional[Dict[str, Sequence[Tuple[float, float]]]] = None) -> None:
    """A string course round a building, standing proud of its walls."""
    x0, x1, z0, z1 = area
    r = (x0 - proud, x1 + proud, z0 - proud, z1 + proud)
    doors = {side: [(a, c, y + h) for a, c in spans] for side, spans in (gaps or {}).items()}
    room_walls(b, r, proud, y, y + h, colour, sides=sides, doors=doors)


def _present(b: Area, x: float, y: float, z: float, w: float, h: float, d: float, colour: str,
             ribbon: str, decal: str = "", bow: bool = True) -> None:
    """A wrapped present, big enough to stand on: the paper, the ribbon both
    ways round it, the bow."""
    part = b.box([x, y + h / 2.0, z], [w, h, d], colour, studs=not decal, decal=decal)
    if decal:
        _wrap(part)
    b.box([x, y + h / 2.0 + 0.04, z], [w * 0.16, h + 0.08, d + 0.16], ribbon)
    b.box([x, y + h / 2.0 + 0.02, z], [w + 0.16, h + 0.04, d * 0.16], ribbon)
    if bow:
        for sgn in (-1.0, 1.0):
            b.box([x + sgn * w * 0.14, y + h + 0.45, z], [w * 0.2, 0.7, d * 0.14], ribbon, collide=False,
                  r=[0.0, 0.0, sgn * 0.45])
        b.box([x, y + h + 0.36, z], [w * 0.1, 0.6, d * 0.12], ribbon, collide=False)


def _palm(b: Area, x: float, z: float, y: float = 0.0, h: float = 19.0, rng: Optional[random.Random] = None,
          lean: float = 0.0, scarf: bool = False, lights: bool = True) -> Point:
    """A palm tree, in tinsel: a trunk in rings, eight fronds that droop in
    two bends.  Returns the top of its trunk."""
    rng = rng or random.Random(int(x * 13 + z * 7))
    a0 = rng.uniform(0.0, 1.0)
    n = 4
    px, pz = x, z
    for k in range(n):
        seg = h / n
        cx = x + lean * ((k + 0.5) / n) ** 2 * h * 0.12
        px = cx
        b.cyl([cx, y + seg * (k + 0.5), pz], [1.9 - k * 0.17, seg, 1.9 - k * 0.17], "#8a6440" if k % 2 else "#7a5636")
        if lights and k % 2:
            b.cyl([cx, y + seg * (k + 0.96), pz], [2.2 - k * 0.17, 0.4, 2.2 - k * 0.17],
                  [GOLD, "#e8ecf8"][k // 2], material="metal")
    top = y + h
    leaf = ("#3a8a3e", "#2f7a38", "#4a9a44")
    for k in range(7):
        a = a0 + k / 7.0 * math.pi * 2.0
        for (r0, drop, length, tilt, wide) in ((2.9, 0.55, 6.2, 0.10, 2.2), (7.4, -1.3, 4.8, 0.72, 1.7)):
            b.box([px + math.sin(a) * r0, top + drop, pz + math.cos(a) * r0], [wide, 0.32, length],
                  leaf[k % 3], r=[tilt, a, 0.0], collide=False)
    b.sphere([px, top + 0.2, pz], [2.4, 2.0, 2.4], "#6a4a2a", collide=False)
    if scarf:
        b.cyl([x, y + 7.4, z], [3.0, 1.6, 3.0], RED)
        b.box([x + 0.9, y + 5.0, z - 1.4], [1.3, 4.0, 0.5], RED)
        for k in range(3):
            b.box([x + 0.9, y + 3.6 + k * 1.3, z - 1.4], [1.36, 0.45, 0.58], WHITE)
    return (px, top, pz)


def _pine(b: Area, x: float, z: float, y: float = 0.0, s: float = 1.0, leaf: str = PINE, snow: bool = True,
          star: str = "") -> None:
    """An artificial Christmas tree: square tiers, each turned on the one
    below, polyester on the branches."""
    b.box([x, y + 1.5 * s, z], [1.4 * s, 3.0 * s, 1.4 * s], TIMBER)
    for k in range(4):
        w = (8.4 - k * 1.9) * s
        yy = y + (3.6 + k * 2.6) * s
        turn = [0.0, DIAG * (k % 2), 0.0]
        b.box([x, yy, z], [w, 1.8 * s, w], leaf if k % 2 else PINE_HI, r=turn)
        b.box([x, yy + 1.3 * s, z], [w * 0.66, 0.9 * s, w * 0.66], leaf, r=turn)
        if snow:
            b.box([x, yy + 0.98 * s, z], [w * 0.9, 0.24 * s, w * 0.9], SNOW, r=turn)
    if star:
        b.box([x, y + 14.0 * s, z], [1.5 * s, 1.5 * s, 0.5 * s], star, r=[0.0, 0.0, DIAG], material="neon", collide=False)


def _bench(b: Area, x: float, z: float, y: float, along: str = "x", colour: str = GREEN) -> None:
    w, d = (7.0, 2.2) if along == "x" else (2.2, 7.0)
    b.box([x, y + 1.35, z], [w, 0.5, d], colour)
    for k in (-1.0, 1.0):
        if along == "x":
            b.box([x + k * 2.7, y + 0.55, z], [0.7, 1.1, d - 0.4], RED_DK)
        else:
            b.box([x, y + 0.55, z + k * 2.7], [d * 0 + w - 0.4, 1.1, 0.7], RED_DK)


def _table(b: Area, x: float, z: float, y: float, w: float = 5.0, d: float = 5.0, h: float = 2.8,
           top: str = WHITE, leg: str = STEEL) -> None:
    b.box([x, y + h - 0.2, z], [w, 0.4, d], top)
    b.box([x, y + (h - 0.4) / 2.0, z], [min(w, d) * 0.3, h - 0.4, min(w, d) * 0.3], leg)


def _rail(b: Area, axis: str, at: float, lo: float, hi: float, y: float, colour: str = RED, h: float = 3.0,
          every: float = 8.5) -> None:
    """A railing you can see through and not walk through: a top rail, a foot
    rail, balusters, and a pane between them that stops a body."""
    def put(u: float, dy: float, su: float, sy: float, t: float, c: str, **kw) -> None:
        if axis == "x":
            b.box([u, y + dy, at], [su, sy, t], c, **kw)
        else:
            b.box([at, y + dy, u], [t, sy, su], c, **kw)
    mid, length = (lo + hi) / 2.0, hi - lo
    if length < 0.5:
        return
    put(mid, h - 0.25, length, 0.5, 0.7, colour)
    put(mid, 0.55, length, 0.35, 0.4, colour)
    n = max(1, int(round(length / every)))
    for k in range(n + 1):
        u = lo + 0.25 + (length - 0.5) * k / n
        put(u, (h - 0.5) / 2.0, 0.5, h - 0.5, 0.5, WHITE)
    put(mid, h / 2.0, length - 0.1, h - 1.4, 0.12, SKYB, material="glass", alpha=0.16)


def _open_stair(b: Area, axis: str, near: float, far: float, lo: float, hi: float, y0: float, y1: float, colour: str,
                rise: float = 1.45, sides: Sequence[str] = (), t: float = 0.7) -> None:
    """A stair of planks with nothing under them: what a trestle or a
    scaffold carries.  ``sides``: a colour each for the boards either side."""
    steps = max(1, int(math.ceil(abs(y1 - y0) / rise - 1e-6)))
    dy, run = (y1 - y0) / steps, (far - near) / steps
    for i in range(steps):
        a, c = sorted((near + run * i, near + run * (i + 1)))
        top = y0 + dy * (i + 1)
        r = (a, c, lo, hi) if axis == "x" else (lo, hi, a, c)
        slab(b, r, top, t, colour)
        for k, side in enumerate(sides):
            at = lo + 0.3 if k == 0 else hi - 0.3
            p = [(a + c) / 2.0, top + 1.25, at] if axis == "x" else [at, top + 1.25, (a + c) / 2.0]
            b.box(p, [c - a, 2.5, 0.6] if axis == "x" else [0.6, 2.5, c - a], side if i % 2 else WHITE)


def _smooth(points: Sequence[Point], per: int, closed: bool = True) -> List[Point]:
    """A Catmull-Rom curve through ``points``, ``per`` samples to a span."""
    n = len(points)
    out: List[Point] = []
    for i in range(n if closed else n - 1):
        p0, p1, p2, p3 = (points[(i - 1) % n if closed else max(0, i - 1)], points[i],
                          points[(i + 1) % n], points[(i + 2) % n if closed else min(n - 1, i + 2)])
        for k in range(per):
            u = k / float(per)
            u2, u3 = u * u, u * u * u
            out.append(tuple(0.5 * (2 * p1[d] + (p2[d] - p0[d]) * u + (2 * p0[d] - 5 * p1[d] + 4 * p2[d] - p3[d]) * u2
                                    + (3 * p1[d] - p0[d] - 3 * p2[d] + p3[d]) * u3) for d in range(3)))
    if not closed:
        out.append(tuple(points[-1]))
    return out


def _even(path: Sequence[Point], step: float, closed: bool = True) -> List[Point]:
    """The same path in even paces of about ``step``."""
    pts = list(path) + ([path[0]] if closed else [])
    along = [0.0]
    for a, c in zip(pts, pts[1:]):
        along.append(along[-1] + math.dist(a, c))
    total = along[-1]
    n = max(3, int(round(total / step)))
    out, j = [], 0
    for k in range(n if closed else n + 1):
        s = total * k / n
        while j < len(along) - 2 and along[j + 1] < s:
            j += 1
        f = (s - along[j]) / max(1e-6, along[j + 1] - along[j])
        out.append(tuple(pts[j][d] + (pts[j + 1][d] - pts[j][d]) * f for d in range(3)))
    return out


def _beam(b: Area, a: Point, c: Point, w: float, h: float, colour: str, side: float = 0.0, up: float = 0.0,
          **kw) -> None:
    """A box laid from ``a`` to ``c`` (out of reach, or beside something solid:
    a turned part does not collide), ``side`` to its left and ``up`` above."""
    dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    flat = math.hypot(dx, dz)
    length = math.sqrt(flat * flat + dy * dy)
    yaw, pitch = math.atan2(dx, dz), -math.atan2(dy, flat)
    ox, oz = math.cos(yaw) * side, -math.sin(yaw) * side
    kw.setdefault("collide", False)
    b.box([(a[0] + c[0]) / 2.0 + ox, (a[1] + c[1]) / 2.0 + up, (a[2] + c[2]) / 2.0 + oz], [w, h, length], colour,
          r=[pitch, yaw, 0.0], **kw)


def _field(b: Area, xs: Sequence[float], zs: Sequence[float], height: Callable[[float, float], float],
           colour: Callable[[float, float, float], str], base: float = 0.0, **kw) -> None:
    """Rough ground: a grid of blocks as high as ``height`` says at the middle
    of each, runs of one height and one colour along x joined up."""
    for z0, z1 in zip(zs, zs[1:]):
        run = None
        for x0, x1 in zip(xs, xs[1:]):
            cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
            h = height(cx, cz)
            c = colour(cx, cz, h) if h > base else ""
            if run and run[2] == h and run[3] == c:
                run[1] = x1
                continue
            if run and run[2] > base:
                slab(b, (run[0], run[1], z0, z1), run[2], run[2] - base, run[3], studs=True, **kw)
            run = [x0, x1, h, c]
        if run and run[2] > base:
            slab(b, (run[0], run[1], z0, z1), run[2], run[2] - base, run[3], studs=True, **kw)


def _clad(b: Area, side: str, at: float, lo: float, hi: float, y0: float, y1: float, colour: str, decal: str,
          gaps: Sequence[Tuple[float, float, float]] = (), step: float = 12.0, t: float = 0.24, sill: float = 0.0) -> None:
    """Boards (or timbers, or bricks) over a whole wall in printed panels,
    left out where a door or a window is (``gaps``: start, end, head)."""
    u = lo
    for a, c, head in sorted(gaps) + [(hi, hi, y1)]:
        end = a - 0.3 if a < hi else a          # (short of the opening: its posts cover the crack)
        if end - u > 0.4:
            n = max(1, int(round((end - u) / step)))
            for k in range(n):
                _panel(b, side, at, u + (end - u) * k / n, u + (end - u) * (k + 1) / n, y0, y1, colour, decal, t)
        if c - a > 0.4 and y1 - head > 1.0:
            n = max(1, int(round((c - a) / step)))
            for k in range(n):
                _panel(b, side, at, a - 0.3 + (c - a + 0.6) * k / n, a - 0.3 + (c - a + 0.6) * (k + 1) / n, head + 0.3, y1,
                       colour, decal, t)
        u = c + 0.3


def _shelf(b: Area, x: float, y: float, z: float, length: float, along: str, colours: Sequence[str], n: int = 5,
           rows: int = 3, gap: float = 2.9, wood: str = WOOD_LIGHT) -> None:
    """Shelves on a wall with something in every colour on them."""
    for k in range(rows):
        yy = y + 1.2 + gap * k
        size = [length, 0.4, 2.0] if along == "x" else [2.0, 0.4, length]
        b.box([x, yy, z], size, wood)
        for j in range(n):
            off = -length / 2.0 + (j + 0.5) * length / n
            c = colours[(j + k * 2) % len(colours)]
            p = [x + off, yy + 0.85, z] if along == "x" else [x, yy + 0.85, z + off]
            b.box(p, [1.2 + 0.2 * ((j + k) % 2), 1.3, 1.2], c, collide=False)
    for sgn in (-1.0, 1.0):
        off = sgn * (length / 2.0 + 0.2)
        h = 1.4 + gap * rows
        if along == "x":
            b.box([x + off, y + h / 2.0, z], [0.4, h, 2.2], wood)
        else:
            b.box([x, y + h / 2.0, z + off], [2.2, h, 0.4], wood)


def _day(b: Area, n: int, x: float, y: float, z: float, facing: str) -> None:
    """The little red plate that says which of the twelve days this is: DAY,
    and the figures the countdown uses."""
    wall_sign(b, x, y, z, 3.4, 1.5, sign_decal("DAY", RED, WHITE, 2.3), facing, RED)
    along_x, out = _facing(facing)
    text, flip = str(n), {"z+": 1.0, "z-": -1.0, "x+": -1.0, "x-": 1.0}[facing]
    for k, ch in enumerate(text):
        u = flip * (k - (len(text) - 1) / 2.0) * 1.2
        p = [x + u, y - 1.5, z] if along_x else [x, y - 1.5, z + u]
        wall_sign(b, p[0], p[1], p[2], 1.16, 1.45, sign_decal(ch, "#14102a", "#ff3a4e", 0.8), facing, "#14102a")


def _grid(lo: float, hi: float, step: float) -> List[float]:
    n = max(1, int(round((hi - lo) / step)))
    return [lo + (hi - lo) * k / n for k in range(n + 1)]


def _well(b: Area, area: Rect, floor: float, top: float, colour: str, open_sides: Sequence[str]) -> None:
    """The walls of a stairwell cut down through the ground: a lining round it
    from the floor below to the underside of the turf."""
    x0, x1, z0, z1 = area
    room_walls(b, (x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 1.0), 1.0, floor, top, colour,
               sides=[sd for sd in ("x-", "x+", "z-", "z+") if sd not in open_sides])


# ================================================================= ground
WELLS = [STREAM, POND, GULLY, GUL_S, GUL_N, ST_CUPS, ST_THE, ST_VAULT, ST_GATE, ST_BACK, POOL]


def _ground(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The desert floor under everything: scorched turf, open where the
    stream, the pond, the gully and the staff stairs go down through it."""
    h = b.half + b.margin
    for r in WELLS + [VIL, TER]:
        s.reserve(r)
    plate(b, carve(rect(-h, h, -h, h), WELLS), 0.0, 0.6, GRASS, studs=True, material="grass")
    # the stream and the pond it ends in: a bed, banks, water dyed peppermint blue
    bank = "#a08a6a"
    slab(b, STREAM, -2.6, 1.0, "#5f8fa8", studs=True)
    slab(b, POND, -3.0, 1.0, "#5f8fa8", studs=True)
    x0, x1, z0, z1 = POND
    room_walls(b, (x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 1.0), 1.0, -3.0, -0.6, bank, doors={"z+": [(STREAM[0], STREAM[1], 0.0)]})
    for x in (STREAM[0] - 0.5, STREAM[1] + 0.5):
        wall(b, "z", x, 1.0, STREAM[2] + 1.0, STREAM[3] + 1.0, -2.6, -0.6, bank)
    wall(b, "x", STREAM[3] + 0.5, 1.0, STREAM[0], STREAM[1], -2.6, -0.6, bank)
    for r, y in ((STREAM, -0.75), (POND, -0.75)):
        x0, x1, z0, z1 = r
        b.box([(x0 + x1) / 2.0, y - 0.2, (z0 + z1) / 2.0], [x1 - x0, 0.4, z1 - z0], "#58c4e8", collide=False,
              material="glass", alpha=0.62)


# =============================================================== backdrop
def _backdrop(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The edge of the world: a painted night sky on a wall, the Alps on
    plywood in front of it, a row of flat pines in front of those, footlights
    along the bottom -- and, over the top of it all, the real July outside."""
    h, m = b.half, b.margin
    tall = {"x-": 32.0, "x+": 38.0, "z-": 32.0, "z+": 58.0}
    for side, top in tall.items():
        room_walls(b, rect(-h - m, h + m, -h - m, h + m), m, 0.0, top, "#31256e", sides=[side])
    # one clear wall in front of all the scenery, so none of it has to be solid
    room_walls(b, rect(-h, h, -h, h), 3.9, 0.0, 44.0, "#31256e", alpha=0.0)
    rock = ("#5b4fa6", "#6a5cb8", "#514596")
    snow = ("#e9edff", "#d5dcfa")

    def panel(side: str, u: float, y0: float, y1: float, w: float, t: float, c: str) -> None:
        along_x, out = _facing(side)
        at = out * (h - t / 2.0)
        lim = h - 3.6 - 0.13 * t
        u0, u1 = max(-lim, u - w / 2.0), min(lim, u + w / 2.0)
        if u1 - u0 < 0.6:
            return
        p = [(u0 + u1) / 2.0, (y0 + y1) / 2.0, at] if along_x else [at, (y0 + y1) / 2.0, (u0 + u1) / 2.0]
        b.box(p, [u1 - u0, y1 - y0, t] if along_x else [t, y1 - y0, u1 - u0], c, collide=False)

    for q, (side, top) in enumerate(tall.items()):
        n = 6
        for k in range(n):
            u = -h + (k + 0.5) * 2 * h / n + rng.uniform(-14.0, 14.0)
            peak = top * rng.uniform(0.94, 1.32)
            wide = rng.uniform(92.0, 124.0)
            t = 0.9 + 0.31 * (k % 3) + 0.02 * k + 0.05 * q
            layers = 6
            for j in range(layers):
                f0, f1 = j / layers, (j + 1) / layers
                w = wide * (1.0 - f0) ** 0.9 * rng.uniform(0.92, 1.05) + 3.0
                lean = rng.uniform(-3.0, 3.0) if j else 0.0
                c = snow[(j + k) % 2] if f1 > 0.62 else rock[(j + k) % 3]
                panel(side, u + lean, peak * f0, peak * f1, w, t, c)
                if j == 3:                  # the ragged edge of the snow line
                    for e in (-0.27, 0.05, 0.3):
                        panel(side, u + lean + e * w, peak * f0 - peak * 0.07, peak * f0, w * 0.13, t + 0.07, c)
        # painted foothills of snow and the pines on them
        k, u = 0, -h + 4.0
        while u < h - 8.0:
            w = rng.uniform(34.0, 56.0)
            panel(side, u + w / 2.0, 0.0, rng.uniform(3.5, 7.0), w - 0.3, 2.9 + 0.14 * (k % 2) + 0.03 * q, snow[k % 2])
            tx, th = u + w * 0.5 + rng.uniform(-9, 9), rng.uniform(9.0, 15.0)
            for j in range(3):
                panel(side, tx, 1.6 + j * th * 0.27, 1.6 + (j + 1) * th * 0.27, 8.5 - j * 2.5, 3.34 + 0.11 * j,
                      [GREEN_DK, PINE, PINE_HI][j])
            u += w
            k += 1
        # the footlights in their trough
        for k in range(6):
            u = -h + (k + 0.5) * 2 * h / 6.0
            along_x, out = _facing(side)
            at = out * (h - 5.2)
            if side == "z+" and abs(u) < 100.0:
                continue
            b.box([u, 0.5, at] if along_x else [at, 0.5, u], [38.0, 1.0, 1.6] if along_x else [1.6, 1.0, 38.0], "#3a3350")
            b.box([u, 1.02, at] if along_x else [at, 1.02, u], [36.0, 0.12, 1.0] if along_x else [1.0, 0.12, 36.0],
                  [NEON_PNK, "#8a7aff"][k % 2], material="neon", collide=False)
    # over the top: the real desert, its palms, a water tower, the town's sign
    far = h + m + 38.0
    for (x, z, w, d) in ((0.0, far, 740.0, 60.0), (0.0, -far, 740.0, 60.0), (far, 0.0, 60.0, 590.0), (-far, 0.0, 60.0, 590.0)):
        b.box([x, 11.0, z], [w, 22.0, d], "#2a1c44", collide=False)
    for k in range(12):
        a = (k + rng.uniform(-0.2, 0.2)) / 12.0 * math.pi * 2.0
        x, z = max(-332.0, min(332.0, math.sin(a) * 430.0)), max(-332.0, min(332.0, math.cos(a) * 430.0))
        top = rng.uniform(46.0, 60.0) + (18.0 if z > 290.0 else 0.0)
        b.cyl([x, (top + 21.0) / 2.0, z], [2.4, top - 21.0, 2.4], "#1c1430", collide=False)
        for j in range(6):
            aa = j / 6.0 * math.pi * 2.0
            b.box([x + math.sin(aa) * 6.4, top - 0.6, z + math.cos(aa) * 6.4], [3.4, 0.8, 13.6], "#1c1430",
                  r=[0.34, aa, 0.0], collide=False)
    tx, tz = -330.0, -150.0
    for dx in (-7.0, 7.0):
        for dz in (-7.0, 7.0):
            b.box([tx + dx, 33.0, tz + dz], [1.4, 24.0, 1.4], "#241a3c", collide=False)
    b.cyl([tx, 54.0, tz], [26.0, 20.0, 26.0], "#4a3a6a", collide=False)
    b.cone([tx, 67.9, tz], [28.0, 8.0, 28.0], "#33264e", collide=False)
    b.box([tx + 13.0, 54.0, tz], [24.0, 8.0, 0.5], "#4a3a6a", r=[0.0, math.pi / 2.0, 0.0], collide=False,
          decal=sign_decal("SIZZLE FLATS POP. 1,225", "#4a3a6a", "#ffd9a8", 3.0))


# ================================================================ village
PIT = rect(84.0, 108.0, -29.0, 29.0)


def _village(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The village's terrace: stone, a cap of cobbles, steps up to it on every
    side, and polyester snow wherever nobody was supposed to walk."""
    holes = [ST_CUPS, ST_THE, PIT]
    for r in carve(VIL, holes):
        slab(b, r, V - 0.8, V - 0.8, STONE)
        slab(b, r, V, 0.8, COBBLE, studs=True)
    # snow heaped along the foot of the terrace, and a lip of it round the edge
    x0, x1, z0, z1 = VIL
    for (axis, at, lo, hi) in (("x", z0, x0, -52.0), ("x", z0, 52.0, x1), ("z", x0, z0, -104.0), ("z", x0, -72.0, -12.0),
                               ("z", x0, 12.0, z1), ("z", x1, z0 + 20.0, -38.0), ("z", x1, -22.0, z1)):
        u = lo
        k = 0
        while u < hi - 2.0:
            w = min(hi - u, rng.uniform(9.0, 17.0))
            out = rng.uniform(1.6, 3.4)
            hh = rng.uniform(0.9, 2.0)
            sgn = -1.0 if at in (z0, x0) else 1.0
            if axis == "x":
                r = (u, u + w - 0.1, *sorted((at, at + sgn * out)))
            else:
                r = (*sorted((at, at + sgn * out)), u, u + w - 0.1)
            slab(b, r, hh, hh, SNOW if k % 2 else SNOW_SH, studs=True)
            u += w
            k += 1
    # the ways up: the main steps from the gate, two more, one down to the gully
    flight(b, "z", -130.0, z0, -16.0, 16.0, 0.0, V, COBBLE_DK, fill=0.0, rise=1.0)
    flight(b, "z", -126.0, z0, -104.0, -92.0, 0.0, V, COBBLE_DK, fill=0.0, rise=1.0)
    flight(b, "z", -126.0, z0, 92.0, 104.0, 0.0, V, COBBLE_DK, fill=0.0, rise=1.0)
    flight(b, "x", 138.0, x1, -108.0, -98.0, 0.0, V, COBBLE_DK, fill=0.0, rise=1.0)
    flight(b, "x", -136.0, x0, -100.0, -90.0, 0.0, V, COBBLE_DK, fill=0.0, rise=1.0)
    for r in (rect(-16, 16, -130, -116), rect(-104, -92, -126, -116), rect(92, 104, -126, -116)):
        s.reserve(r)
    # Candy Cane Lane, from the steps to the square: red brick, a striped kerb
    slab(b, rect(-9.0, 9.0, z0 + 0.3, -52.0), V + 0.12, 0.12, "#d9808a", collide=False, studs=True)
    for sx in (-10.2, 10.2):
        for k in range(8):
            za = z0 + 1.0 + k * 7.6
            _wrap(b.box([sx, V + 0.3, za + 3.7], [1.6, 0.6, 7.4], WHITE, decal="yule_kerb"))
    # the square's own paving: a border of stripes and a great peppermint
    for sgn in (-1.0, 1.0):
        for k in range(6):
            u = -42.5 + k * 17.0
            if abs(u) > 12.0 or sgn > 0:
                _wrap(b.box([u, V + 0.06, sgn * 47.0 - 1.5], [16.8, 0.12, 1.8], WHITE, decal="yule_kerb_x", collide=False))
            _wrap(b.box([sgn * 50.0, V + 0.06, -40.0 + k * 15.5], [1.8, 0.12, 15.3], WHITE, decal="yule_kerb",
                        collide=False))
    tx, tz = TREE
    for k, (sx, sz) in enumerate(((1.0, 1.0), (1.0, -1.0), (-1.0, -1.0), (-1.0, 1.0))):
        # a quarter of a swirl, the same one laid four ways round
        _floor_print(b, tx + sx * 15.0, V + 0.05, tz + sz * 15.0, 30.0, 30.0, "yule_mint", k)
    # snowflakes let into the cobbles
    for (fx, fz) in ((-40.0, -40.0), (40.0, -40.0), (-40.0, 36.0), (40.0, 36.0), (-88.0, 46.0), (88.0, 54.0),
                     (-88.0, -52.0), (88.0, -84.0)):
        _floor_print(b, fx, V + 0.04, fz, 11.0, 11.0, "yule_flake")


# ================================================================= square
def _square(b: Area, s: Surfaces, rng: random.Random) -> None:
    """Santa's Square: Old Tannenbob in his tub (he is a rig: he turns to look
    at people, and he sings), the presents heaped round him, benches, the
    canes, the two nutcrackers outside the theatre."""
    tx, tz = TREE
    # the tub: two steps of parcels round the trunk
    _present(b, tx, V, tz, 17.0, 2.0, 17.0, GREEN, GOLD, bow=False)
    _present(b, tx, V + 2.0, tz, 11.0, 2.0, 11.0, RED, WHITE, bow=False)
    b.cyl([tx, V + 4.0 + 4.5, tz], [6.4, 9.0, 6.4], TIMBER)
    for k in range(4):
        a = DIAG + k * math.pi / 2.0
        b.box([tx + math.sin(a) * 3.0, V + 4.6, tz + math.cos(a) * 3.0], [1.6, 1.4, 3.4], "#4a2818", collide=False,
              r=[0.0, a, 0.0])
    wraps = (("yule_wrap_star", RED, GOLD), ("yule_wrap_stripe", GREEN, WHITE), ("", SKYB, WHITE), ("", GOLD, RED),
             ("yule_wrap_star", "#7a3ab8", GOLD), ("yule_wrap_stripe", RED, WHITE), ("", PINK, WHITE), ("", GREEN, RED))
    for k, (dx, dz, w, h, d) in enumerate(((-15.0, -9.0, 6.0, 5.0, 6.0), (14.0, -11.0, 7.0, 4.0, 5.0),
                                           (-13.0, 12.0, 5.0, 3.6, 7.0), (15.0, 9.0, 6.4, 6.0, 6.4),
                                           (-20.5, 2.0, 4.0, 3.0, 4.0), (20.0, -2.0, 4.4, 3.4, 4.4),
                                           (3.0, 17.0, 5.0, 4.4, 5.0), (-7.0, -17.0, 4.6, 3.0, 5.6))):
        dec, paper, ribbon = wraps[k]
        _present(b, tx + dx, V, tz + dz, w, h, d, paper, ribbon, dec, bow=k != 3)
    for (x, z, way) in ((-42.0, -30.0, "x+"), (42.0, -30.0, "x-"), (-42.0, 26.0, "x+"), (42.0, 30.0, "x-"),
                        (-24.0, 40.0, "z-"), (24.0, 40.0, "z-")):
        _cane(b, x, z, V, 14.0, way)
    for (x, z, along) in ((-34.0, -46.0, "x"), (34.0, -46.0, "x"), (-47.0, -16.0, "z"), (-47.0, 32.0, "z"),
                          (47.0, 34.0, "z")):
        _bench(b, x, z, V, along)
    # the nutcrackers: drums to stand on, boots, tunics, crossed belts; the
    # heads and the jaws are rigs, and they watch
    for z in (-19.0, 19.0):
        _nutcracker(b, 46.0, V, z, RED if z < 0 else "#2450b0")
    # the mulled-wine hut (it has been selling iced tea) and the wishing post
    hut = rect(-37.0, -25.0, 30.0, 38.0)
    slab(b, hut, V + 0.4, 0.4, TIMBER)
    room_walls(b, hut, 0.8, V + 0.4, V + 3.8, GINGER, doors={"z+": [(-33.0, -29.0, V + 9.0)]})
    for cx in (hut[0] + 0.5, hut[1] - 0.5):
        for cz in (hut[2] + 0.5, hut[3] - 0.5):
            b.box([cx, V + 6.2, cz], [1.0, 4.8, 1.0], WHITE)
    slab(b, (hut[0] - 1.2, hut[1] + 1.2, hut[2] - 1.6, hut[3] + 1.0), V + 9.2, 0.6, RED)
    slab(b, (hut[0] + 0.4, hut[1] - 0.4, hut[2] + 0.4, hut[3] - 0.8), V + 10.6, 1.4, RED)
    slab(b, (hut[0] - 0.8, hut[1] + 0.8, hut[2] - 1.2, hut[3] + 0.6), V + 9.6, 0.4, SNOW, collide=False)
    b.box([-31.0, V + 4.1, hut[2] - 0.5], [11.0, 0.5, 2.2], WOOD_LIGHT)
    wall_sign(b, -31.0, V + 8.2, hut[2] - 1.4, 10.0, 1.6, sign_decal("MULLED WINE (ICED)", GREEN_DK, GOLD, 6.2), "z-",
              GREEN_DK)
    for k in range(3):
        b.cyl([-34.0 + k * 3.0, V + 4.95, hut[2] - 0.6], [1.0, 1.2, 1.0], [RED, GREEN, RED][k])
    b.cyl([-27.0, V + 0.4 + 1.6, 33.6], [2.6, 3.2, 2.6], "#b8742c", material="metal")
    barrel_spot(b, -20.0, V, -36.0)
    barrel_spot(b, 22.0, V, -28.0)
    barrel_spot(b, 34.0, V, 14.0)
    barrel_spot(b, -30.0, V, 14.0)


def _nutcracker(b: Area, x: float, y: float, z: float, coat: str) -> None:
    """One of the pair outside the theatre, facing the square: everything but
    his head, which turns."""
    b.cyl([x, y + 1.0, z], [9.0, 2.0, 9.0], GOLD)
    b.cyl([x, y + 2.05, z], [8.2, 0.1, 8.2], RED_DK, collide=False)
    y += 2.0
    for dz in (-1.5, 1.5):
        b.box([x, y + 1.5, z + dz], [2.6, 3.0, 2.2], "#1c1a22")
        b.box([x - 0.7, y + 0.55, z + dz], [1.6, 0.9, 2.1], "#1c1a22")
        b.box([x, y + 4.4, z + dz], [2.2, 2.8, 1.9], WHITE)
        b.box([x, y + 3.1, z + dz], [2.7, 0.4, 2.3], GOLD)
    b.box([x, y + 8.6, z], [4.2, 5.6, 5.6], coat)
    b.box([x, y + 6.15, z], [4.4, 0.8, 5.8], "#1c1a22")
    b.box([x - 2.25, y + 6.2, z], [0.2, 1.0, 1.2], GOLD)
    for k in range(3):
        for dz in (-0.9, 0.9):
            b.box([x - 2.18, y + 7.6 + k * 1.3, z + dz], [0.2, 0.5, 0.5], GOLD, collide=False)
    b.box([x - 2.14, y + 8.9, z], [0.12, 5.4, 0.7], WHITE, collide=False)
    for sgn in (-1.0, 1.0):
        b.box([x, y + 8.0, z + sgn * 3.7], [2.2, 5.4, 1.8], coat)
        b.box([x, y + 11.1, z + sgn * 3.5], [3.2, 0.7, 2.6], GOLD)
        b.box([x, y + 5.0, z + sgn * 3.7], [2.3, 0.8, 1.9], WHITE)


# ================================================================ terrace
W2V = rect(-63.0, -54.0, 94.0, 116.0)      # the stairs from the Vault up into the Workshop
L2P = rect(54.0, 63.0, 94.0, 116.0)        # and from the dead letters up into the post office
CHUTE = rect(40.0, 48.0, 100.0, 108.0)
SHOWS = (rect(-52.0, -37.0, 66.0, 69.4), rect(37.0, 52.0, 66.0, 69.4))
VDOOR = rect(-34.0, -23.0, 66.0, 70.0)
LDOOR = rect(23.0, 34.0, 66.0, 70.0)


def _panel(b: Area, side: str, at: float, u0: float, u1: float, y0: float, y1: float, colour: str,
           decal: str = "", t: float = 0.3, **kw) -> None:
    """A facing on a wall: a thin panel proud of it, its print outwards."""
    along_x, out = _facing(side)
    turn = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}[side]
    c = (u0 + u1) / 2.0
    p = [c, (y0 + y1) / 2.0, at + out * t / 2.0] if along_x else [at + out * t / 2.0, (y0 + y1) / 2.0, c]
    b.box(p, [u1 - u0, y1 - y0, t], colour, r=[0.0, turn, 0.0], decal=decal, **kw)


def _terrace(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The upper terrace: ten feet of retaining wall with the grand stairs up
    the middle of it, the store's Christmas windows either side, and two
    rooms inside it -- the toy vault under the Workshop, the dead letters
    under the post office."""
    cut = [VAULT, LETT, VDOOR, LDOOR] + list(SHOWS)
    for r in carve(TER, cut):
        slab(b, r, T - 1.0, T - 1.0, STONE)
    for r in carve(TER, [W2V, L2P, CHUTE]):
        slab(b, r, T, 1.0, COBBLE, studs=True)
    for d in SHOWS:
        slab(b, d, 6.0, 6.0, STONE)
        slab(b, d, T - 1.0, 1.0, STONE)
    for d in (VDOOR, LDOOR):
        slab(b, d, V, V, COBBLE_DK)
        slab(b, d, T - 1.0, 1.0, STONE)
    for r, stair in ((VAULT, [ST_VAULT]), (LETT, [])):
        for q in carve(r, stair):
            slab(b, q, V, V, "#8a7486", studs=True)
    # the wall's face: brick between white pilasters, a cornice of snow
    f = 66.0
    for (u0, u1) in ((-54.0, -52.6), (-36.4, -34.6), (-22.4, -20.4), (20.4, 22.4), (34.6, 36.4), (52.6, 54.0)):
        _panel(b, "z-", f, u0, u1, V, T - 1.0, WHITE, t=0.6)
    for d in SHOWS:
        _panel(b, "z-", f, d[0] - 0.6, d[1] + 0.6, V, 6.0, BRICK, "bricks")
    for sgn in (-1.0, 1.0):
        u0, u1 = sorted((sgn * 36.4, sgn * 20.4))
        # over the doors
        _panel(b, "z-", f, u0 + (2.0 if sgn > 0 else 1.8), u1 - (1.8 if sgn > 0 else 2.0), T - 1.0, T - 0.04, GOLD, t=0.2)
        slab(b, (*sorted((sgn * 54.0, sgn * 20.2)), f - 1.4, f), T + 0.4, 0.8, SNOW)
        _drips(b, "z-", f - 1.2, *sorted((sgn * 53.8, sgn * 20.4)), T - 0.4, rng, SNOW, 2.8, 1.7)
    _letters(b, -28.5, T - 1.8, f, "TOY VAULT", 1.5, "z-")
    _letters(b, 28.5, T - 1.8, f, "DEAD LETTERS", 1.3, "z-")
    # the store windows: glass, a gold frame, a lit back; what moves in them is a rig
    for k, d in enumerate(SHOWS):
        x0, x1 = d[0], d[1]
        b.box([(x0 + x1) / 2.0, 9.5, d[3] - 0.1], [x1 - x0, 7.0, 0.2], ["#2a4aa8", "#a82a5a"][k], collide=False)
        b.box([(x0 + x1) / 2.0, 6.1, 67.6], [x1 - x0, 0.2, 3.2], SNOW, collide=False)
        b.box([(x0 + x1) / 2.0, 12.9, 67.4], [x1 - x0 - 1.0, 0.2, 1.4], LIT, material="neon", collide=False)
        b.box([(x0 + x1) / 2.0, 9.5, 66.2], [x1 - x0, 7.0, 0.16], SKYB, material="glass", alpha=0.18)
        for u in (x0 + 0.2, x1 - 0.2):
            b.box([u, 9.5, 65.7], [0.8, 7.0, 0.6], GOLD, material="metal")
        for y in (6.0, 12.9):
            b.box([(x0 + x1) / 2.0, y, 65.7], [x1 - x0 + 1.2, 0.7, 0.62], GOLD, material="metal")
        _pool(b, (x0 + x1) / 2.0, 62.6, V, 9.0, LIT)
    # the grand stairs: eight broad steps, a carpet, stepped balustrades
    g0, g1, z0, z1 = GRAND
    flight(b, "z", z0, z1, g0, g1, V, T, COBBLE, fill=V, rise=1.25)
    for k in range(8):
        top = V + 1.25 * (k + 1)
        b.box([0.0, top + 0.05, z0 + 2.5 * k + 1.25], [11.0, 0.1, 2.5], RED, collide=False)
        for sx in (-5.8, 5.8):
            b.box([sx, top + 0.06, z0 + 2.5 * k + 1.25], [0.6, 0.12, 2.5], GOLD, collide=False)
        b.box([0.0, top - 0.2, z0 + 2.5 * k - 0.04], [35.0, 0.24, 0.1], SNOW, collide=False)
    for sx in (-19.4, 19.4):
        for k in range(4):
            za = z0 + 5.0 * k
            top = V + 2.5 * (k + 1) + 2.2
            b.box([sx, (V + top) / 2.0, za + 2.5], [2.8, top - V, 5.0], STONE_DK)
            b.box([sx, top + 0.25, za + 2.5], [3.2, 0.5, 5.0], SNOW)
        _present(b, sx, V, z0 - 2.4, 3.6, 3.6, 3.6, RED if sx < 0 else GREEN, GOLD)
    # round the terrace's edge: a balustrade, and steps off it at both ends
    for (a, c) in ((-54.0, -20.8), (20.8, 54.0)):
        _rail(b, "x", 66.6, a, c, T, GREEN)
    _rail(b, "z", -129.4, 78.0, 112.0, T, GREEN)
    _rail(b, "z", -129.4, 126.0, 149.6, T, GREEN)
    for sgn in (-1.0, 1.0):
        _rail(b, "x", 66.6, *sorted((sgn * 129.0, sgn * 114.2)), T, GREEN)
        _rail(b, "x", 66.6, *sorted((sgn * 105.4, sgn * 64.4)), T, GREEN)
        # up from the yard: steps along the foot of the wall, a landing
        flight(b, "x", sgn * 87.0, sgn * 105.0, 58.0, 66.0, V, T, STONE_DK, fill=V, rise=1.45)
        slab(b, (*sorted((sgn * 105.0, sgn * 114.0)), 58.0, 66.0), T, T - V, STONE_DK, studs=True)
        _rail(b, "x", 58.35, *sorted((sgn * 105.2, sgn * 113.9)), T, GREEN)
        _rail(b, "z", sgn * 113.65, 58.8, 65.9, T, GREEN)
    _rail(b, "z", 129.4, 66.4, 118.0, T, GREEN)
    _rail(b, "z", 129.4, 132.0, 149.6, T, GREEN)
    # and down the back of it, to the barn and to the Pole
    for sgn in (-1.0, 1.0):
        _rail(b, "x", 149.4, *sorted((sgn * 129.0, sgn * 104.4)), T, GREEN)
        _rail(b, "x", 149.4, *sorted((sgn * 91.6, sgn * 60.2)), T, GREEN)
        flight(b, "z", 172.0, 150.0, *sorted((sgn * 92.0, sgn * 104.0)), 0.0, T, STONE_DK, fill=0.0, rise=1.4)
        s.reserve((*sorted((sgn * 92.0, sgn * 104.0)), 150.0, 172.0))
    # down the west face to the stream, down the east side to the North Pole
    flight(b, "z", 84.0, 114.0, -137.8, -130.0, 0.0, T, STONE_DK, fill=0.0, rise=1.4)
    slab(b, (-137.8, -130.0, 114.0, 124.0), T, T, STONE_DK, studs=True)
    _rail(b, "z", -137.45, 114.2, 123.0, T, GREEN)
    _rail(b, "x", 123.6, -137.6, -130.0, T, GREEN)
    s.reserve(rect(-137.8, -130.0, 84.0, 124.0))
    flight(b, "x", 160.0, 130.0, 119.0, 131.0, 0.0, T, STONE_DK, fill=0.0, rise=1.4)
    s.reserve(rect(130.0, 160.0, 119.0, 131.0))
    # polyester on the terrace's lawns: a blanket and a hummock on each
    for r in (rect(-40.0, -28.4, 70.0, 81.0), rect(28.4, 40.0, 70.0, 76.0), rect(-126.0, -116.0, 69.0, 80.0),
              rect(-96.0, -72.0, 69.0, 78.0), rect(76.0, 100.0, 69.0, 80.0), rect(114.0, 126.0, 72.0, 86.0),
              rect(114.0, 126.0, 134.0, 147.0)):
        slab(b, r, T + 0.35, 0.35, SNOW, studs=True)
        q = (r[0] + 1.6, r[1] - 1.8, r[2] + 1.8, r[3] - 1.6)
        slab(b, q, T + 0.95, 0.6, SNOW_SH, studs=True)


# ================================================================ the ring
RING = (rect(-64.0, -54.0, -62.0, 60.0), rect(-54.0, 54.0, -62.0, -52.0), rect(54.0, 64.0, -62.0, 60.0))
TRAIN_X, TRAIN_ZS, TRAIN_ZN, TRAIN_Y = 55.0, -53.0, 53.2, 19.6
ST_SW = rect(-92.0, -64.0, -54.0, -46.0)
ST_SE = rect(64.0, 92.0, -60.0, -52.0)


def _stair_sides(b: Area, near: float, far: float, y0: float, y1: float, steps: int, zs: Sequence[float],
                 colour: str, h: float = 2.8) -> None:
    """The balustrade of a stair that runs along x: a block to a step."""
    run = (far - near) / steps
    dy = (y1 - y0) / steps
    for z in zs:
        for i in range(steps):
            a, c = near + run * i, near + run * (i + 1)
            top = y0 + dy * (i + 1)
            b.box([(a + c) / 2.0, top + h / 2.0, z], [abs(run), h, 0.7], colour if i % 2 else WHITE)


def _ring(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The ring of balconies round three sides of the square at the first
    floor, on candy columns, an arcade under it and the toy train's track
    along the top of its parapet; the terrace is the fourth side."""
    deck = "#c99a66"
    for r in RING:
        slab(b, r, R, 0.8, deck, studs=True)
    for sgn in (-1.0, 1.0):
        x0, x1 = sorted((sgn * 64.0, sgn * 54.0))
        flight(b, "z", 66.0, 60.0, x0, x1, T, R, deck, fill=T - 0.8, rise=1.5)
        # the parapet: green boards, a white coping
        px0, px1 = sorted((sgn * 56.0, sgn * 54.0))
        slab(b, (px0, px1, -52.0, 60.0), TRAIN_Y - 0.4, 2.2, GREEN)
        slab(b, (px0, px1, -52.0, 60.0), TRAIN_Y, 0.4, WHITE)
        for z in ((-46.0, -31.0, -16.0, 8.0, 22.0, 37.0, 51.0) if sgn < 0 else
                  (-46.0, -31.0, -12.0, 12.0, 31.0, 51.0)):
            _column(b, sgn * TRAIN_X, z)
        for z in (-38.0, 0.0 if sgn > 0 else -24.0, 40.0 if sgn > 0 else 30.0):
            b.box([sgn * 59.6, R - 0.95, z], [1.6, 0.3, 9.0], LIT, material="neon", collide=False)
    slab(b, (-56.0, 56.0, -54.0, -52.0), TRAIN_Y - 0.4, 2.2, GREEN)
    slab(b, (-56.0, 56.0, -54.0, -52.0), TRAIN_Y, 0.4, WHITE)
    for x in (-46.0, -29.5, -13.0, 13.0, 29.5, 46.0):
        _column(b, x, TRAIN_ZS)
    for x in (-38.0, -21.0, 21.0, 38.0):
        b.box([x, R - 0.95, -57.0], [9.0, 0.3, 1.6], LIT, material="neon", collide=False)
    # the viaduct that carries the track across the north side, over the stairs
    slab(b, (-54.0, 54.0, 52.0, 54.4), TRAIN_Y, 0.8, WHITE)
    for k in range(9):
        b.box([-48.0 + k * 12.0, TRAIN_Y - 1.25, 53.2], [5.0, 0.9, 1.6], RED if k % 2 else GREEN)
    for x in (-52.6, -37.0, -21.8, 21.8, 37.0, 52.6):
        _candy(b, x, 53.2, V, TRAIN_Y - 0.8, 1.5)
        b.box([x, V + 0.4, 53.2], [2.8, 0.8, 2.8], WHITE)
    # the track itself: a black bed with its sleepers, two bright rails
    for (x, z, w, d) in ((-TRAIN_X, 0.0, 1.7, 105.0), (TRAIN_X, 0.0, 1.7, 105.0), (0.0, TRAIN_ZS, 109.0, 1.7),
                         (0.0, TRAIN_ZN, 109.0, 1.7)):
        n = 6
        for k in range(n):
            if w > d:
                part = b.box([x - w / 2.0 + w * (k + 0.5) / n, TRAIN_Y + 0.07, z], [w / n, 0.14, d], "#4a3a34",
                             collide=False, decal="yule_sleepers_x")
            else:
                part = b.box([x, TRAIN_Y + 0.07, z - d / 2.0 + d * (k + 0.5) / n], [w, 0.14, d / n], "#4a3a34",
                             collide=False, decal="yule_sleepers")
            _wrap(part)
        for off in (-0.55, 0.55):
            if w > d:
                b.box([x, TRAIN_Y + 0.23, z + off], [w, 0.18, 0.16], "#e8ecf4", material="metal", collide=False)
            else:
                b.box([x + off, TRAIN_Y + 0.23, z], [0.16, 0.18, d], "#e8ecf4", material="metal", collide=False)
    # the outside stairs up to it, at the two southern corners
    flight(b, "x", ST_SW[0], ST_SW[1], ST_SW[2], ST_SW[3], V, R, COBBLE_DK, fill=V, rise=1.45)
    _stair_sides(b, ST_SW[0], ST_SW[1], V, R, 9, (ST_SW[2] + 0.35, ST_SW[3] - 0.35), RED)
    flight(b, "x", ST_SE[1], ST_SE[0], ST_SE[2], ST_SE[3], V, R, COBBLE_DK, fill=V, rise=1.45)
    _stair_sides(b, ST_SE[1], ST_SE[0], V, R, 9, (ST_SE[2] + 0.35, ST_SE[3] - 0.35), GREEN)
    # Candy Cane Lane's arch, under the bridge
    for sx in (-11.6, 11.6):
        _candy(b, sx, -60.4, V, R - 0.8, 1.8)
    b.box([0.0, R + 0.7, -62.4], [26.0, 3.4, 0.7], RED_DK)
    _letters(b, 0.0, R + 0.7, -62.75, "CANDY CANE LANE", 1.95, "z-")


def _column(b: Area, x: float, z: float) -> None:
    _candy(b, x, z, V + 0.8, R - 1.4, 1.5)
    b.box([x, V + 0.4, z], [2.6, 0.8, 2.6], WHITE)
    b.box([x, R - 1.1, z], [2.4, 0.6, 2.4], GOLD)


# =============================================================== the diner
ST_D1 = rect(-110.0, -88.0, 16.0, 24.0)     # up to the parlour
ST_D2 = rect(-110.0, -88.0, -32.0, -24.0)   # up to the roof, and the pie


def _diner(b: Area, s: Surfaces, rng: random.Random) -> None:
    """Mrs. Claus's Diner: the safe room.  Chrome, checks and cherry pie on
    the ground floor, her parlour over it, and on the roof the pie itself."""
    x0, x1, z0, z1 = DIN
    f = V + FLOOR
    # ---- the ground floor
    doors = {"x+": [(-10.0, 2.0, V + 10.4)], "x-": [(-4.0, 5.0, V + 9.0)], "z-": [(-88.0, -78.0, V + 9.0)],
             "z+": [(-88.0, -78.0, V + 9.0)]}
    building(b, DIN, V, R - 0.8 - V, PINK, doors=doors, roof=False, lights="", glass=True,
             windows={"x+": [(-31.0, -13.6, V + 3.2, V + 9.6), (5.6, 23.0, V + 3.2, V + 9.6)],
                      "z-": [(-114.0, -96.0, V + 3.6, V + 8.8)], "z+": [(-76.0, -67.0, V + 3.6, V + 8.8)]})
    for side, spans in doors.items():
        for a, c, _h in spans:
            threshold(b, DIN, side, (a, c), y0=V)
    for i in range(4):
        for j in range(4):
            q = rect(x0 + 2.0 + 13.0 * i, x0 + 2.0 + 13.0 * (i + 1), z0 + 2.0 + 14.0 * j, z0 + 2.0 + 14.0 * (j + 1))
            _wrap(slab(b, q, f, FLOOR, WHITE, decal="yule_checker"))
    # chrome to the windowsills, a red stripe, white corners
    for side, at, lo, hi in (("x+", x1, z0, z1), ("x-", x0, z0, z1), ("z-", z0, x0, x1), ("z+", z1, x0, x1)):
        spans = [(a, c) for a, c, _h in doors[side]]
        u = lo
        for a, c in spans + [(hi, hi)]:
            n = max(1, int(round((a - u) / 9.0)))
            for k in range(n):
                ua, uc = u + (a - u) * k / n, u + (a - u) * (k + 1) / n
                if uc - ua > 0.5:
                    _panel(b, side, at, ua, uc, V, V + 2.9, "#dfe6ee", "xm_quilt", t=0.34, material="metal")
            u = c
        _band_side(b, side, at, lo, hi, V + 2.9, 0.4, RED, 0.6, spans)
        _band_side(b, side, at, lo, hi, V + 10.9, 1.0, WHITE, 0.6, [])
    _posts(b, DIN, V, R - 0.8, WHITE)
    # the awnings: striped, over the big windows and round the door
    for (a, c) in ((-31.6, -13.0), (5.0, 23.6)):
        for k in range(3):
            _wrap(b.box([x1 + 0.65 + k * 1.3, V + 10.5 - k * 0.35, (a + c) / 2.0], [1.4, 0.4, c - a], WHITE,
                        decal="yule_kerb_x", collide=False))
    # ---- the floor between, and the lights in its underside
    hole = rect(-110.0, -90.0, 16.0, 24.0)
    for q in carve(DIN, [hole]):
        slab(b, q, R, 0.8, "#b06a44", studs=True)
    for z in (-20.0, -5.0, 10.0):
        strip_light(b, -91.0, z, R - 0.8, 34.0, "x", LIT)
    flight(b, "x", ST_D1[1], ST_D1[0], ST_D1[2], ST_D1[3], f, R, RED_DK, fill=f, rise=1.45)
    # ---- upstairs: the parlour
    up = {"x+": [(-26.0, -16.0, R + 9.0), (6.0, 16.0, R + 9.0)]}
    building(b, DIN, R, 12.0, BUTTER, doors=up, glass=True, lights="", roof=False,
             windows={"x+": [(-12.0, 2.0, R + 3.0, R + 8.6)], "z-": [(-88.0, -74.0, R + 3.0, R + 8.4)],
                      "z+": [(-88.0, -74.0, R + 3.0, R + 8.4)], "x-": [(-14.0, -4.0, R + 3.4, R + 8.4),
                                                                      (4.0, 12.0, R + 3.4, R + 8.4)]})
    _posts(b, DIN, R, R + 12.0, RED)
    _band(b, DIN, R + 0.02, 1.0, RED, sides=("x-", "z-", "z+"))
    _band(b, DIN, R + 9.8, 0.9, GREEN)
    for (side, at, us) in (("x+", x1, (-31.0, 21.0)), ("z-", z0, (-112.0, -100.0, -68.5)), ("z+", z1, (-112.0, -100.0, -68.5))):
        for u in us:
            _window(b, side, at, u, R + 6.0, 5.0, 5.4, "yule_win_warm" if int(u) % 2 else "yule_win_tree", shutters=GREEN, flat=side == "x+")
    top = R + 13.2
    flight(b, "x", ST_D2[1], ST_D2[0], ST_D2[2], ST_D2[3], R, top, RED_DK, fill=R, rise=1.47)
    hole2 = rect(-110.0, -90.0, -32.0, -24.0)
    for q in carve((x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 1.0), [hole2]):
        slab(b, q, top, 1.2, SNOW, studs=True)
    for z in (-14.0, 0.0, 12.0):
        strip_light(b, -90.0, z, R + 12.0, 34.0, "x", LIT)
    # the roof's edge: a candy-striped parapet hung with polyester
    room_walls(b, (x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 1.0), 1.2, top, top + 2.8, RED)
    for (axis, at) in (("x", z0 - 0.4), ("x", z1 + 0.4)):
        b.box([(x0 + x1) / 2.0, top + 3.05, at], [x1 - x0 + 2.6, 0.5, 1.8], SNOW)
    for at in (x0 - 0.4, x1 + 0.4):
        b.box([at, top + 3.05, (z0 + z1) / 2.0], [1.8, 0.5, z1 - z0 - 1.0], SNOW)
    _drips(b, "x+", x1 + 1.0, z0 + 1.0, z1 - 1.0, top + 2.8, rng, SNOW, 4.6, 2.2)
    _drips(b, "z-", z0 - 1.0, x0 + 1.0, x1 - 1.0, top + 2.8, rng, SNOW, 4.6, 2.2)
    # the sign on the front, and the rail round the head of the stairs
    b.box([x1 + 1.4, top + 5.6, -4.0], [0.8, 7.6, 46.0], RED_DK)
    for z in (-22.0, 14.0):
        b.box([x1 + 0.4, top + 3.2, z], [1.0, 6.4, 1.2], STEEL)
    _letters(b, x1 + 1.8, top + 7.2, -4.0, "MRS. CLAUS'S", 3.8, "x+")
    _letters(b, x1 + 1.8, top + 3.6, -4.0, "DINER", 2.8, "x+")
    _rail(b, "x", -23.4, -110.0, -89.6, top, WHITE)
    _rail(b, "z", -89.4, -32.4, -23.8, top, WHITE)
    # ---- furniture: the counter and its stools, the kitchen line, the booths
    cz = -21.0
    b.box([-106.0, f + 1.7, cz], [21.0, 3.4, 2.4], RED)
    _wrap(b.box([-106.0, f + 1.7, cz + 1.3], [20.0, 2.6, 0.2], "#dfe6ee", decal="xm_quilt", collide=False))
    b.box([-106.0, f + 3.6, cz + 0.2], [21.6, 0.4, 3.2], WHITE)
    for k in range(6):
        b.cyl([-114.5 + k * 3.4, f + 1.1, cz + 3.6], [0.7, 2.2, 0.7], STEEL, material="metal")
        b.cyl([-114.5 + k * 3.4, f + 2.4, cz + 3.6], [2.2, 0.5, 2.2], RED)
    for k, c in enumerate(("#c8602a", "#d8a83a", "#8a2a3a")):       # under glass: today's pies
        b.cyl([-112.0 + k * 3.4, f + 4.1, cz + 0.2], [2.2, 0.6, 2.2], c)
        b.cyl([-112.0 + k * 3.4, f + 4.6, cz + 0.2], [2.5, 1.4, 2.5], SKYB, material="glass", alpha=0.25, collide=False)
    b.box([-98.0, f + 4.5, cz + 0.2], [2.4, 1.4, 1.8], GREEN)
    for k, (w, h, c) in enumerate(((5.0, 5.0, "#c8ccd4"), (4.0, 7.6, "#dfe6ee"), (6.0, 4.0, "#c8ccd4"), (4.4, 7.0, WHITE))):
        b.box([-115.5 + k * 5.6, f + h / 2.0, -30.0], [w, h, 3.6], c, material="metal")
    b.box([-115.5, f + 5.4, -30.6], [3.0, 0.8, 2.0], "#3a3a44")
    b.box([-104.3, f + 1.9, -28.14], [3.6, 1.8, 0.1], "#ff8a3a", material="neon", collide=False)
    b.box([-105.0, f + 8.6, -31.4], [20.0, 0.5, 1.6], WOOD_LIGHT)
    for k in range(7):
        b.cyl([-113.6 + k * 2.8, f + 9.5, -31.4], [1.3, 1.4, 1.3], [RED, GREEN, WHITE][k % 3])
    for zt in (-21.0, 13.4):
        b.box([-69.0, f + 1.3, zt], [1.0, 2.6, 1.0], STEEL, material="metal")
        b.box([-69.4, f + 2.8, zt], [5.6, 0.4, 3.4], WHITE)
        for dz in (-3.6, 3.6):
            b.box([-69.4, f + 0.9, zt + dz], [6.0, 1.8, 2.4], RED, studs=True)
            b.box([-69.4, f + 2.9, zt + dz * 1.42], [6.0, 2.2, 0.8], RED_DK)
        b.cyl([-67.6, f + 3.5, zt], [0.7, 1.0, 0.7], RED)
        b.cyl([-67.6, f + 3.4, zt + 0.9], [0.6, 0.8, 0.6], WHITE)
    _panel(b, "z+", z0 + 2.0, -99.6, -91.6, f + 3.6, f + 10.4, WOOD_DARK, "yule_menu", 0.24)
    # the jukebox, which has one record
    b.box([-116.6, f + 2.2, 10.4], [2.8, 4.4, 5.0], "#7a3ab8")
    b.box([-116.4, f + 5.2, 10.4], [2.6, 1.6, 4.2], GOLD, material="metal")
    b.box([-116.5, f + 6.4, 10.4], [2.4, 0.9, 2.8], "#7a3ab8")
    b.box([-115.14, f + 3.0, 10.4], [0.12, 1.5, 3.8], NEON_PNK, material="neon", collide=False)
    b.box([-115.05, f + 5.2, 10.4], [0.12, 0.9, 3.2], "#ffe9b0", material="neon", collide=False)
    for dz in (-2.3, 2.3):
        b.box([-115.1, f + 2.8, 10.4 + dz], [0.16, 4.6, 0.4], NEON_BLU, material="neon", collide=False)
    # the gumball machine by the door and the coat stand nobody has used
    b.cyl([-67.4, f + 1.4, 3.7], [1.2, 2.8, 1.2], RED)
    b.sphere([-67.4, f + 3.8, 3.7], [2.4, 2.4, 2.4], "#ffd0e0", material="glass", alpha=0.6)
    supply_ammo(b, -71.6, f, 21.9, "z-")
    supply_med(b, -71.6, f, -30.6, "z+")
    # ---- the pads: sixteen, on the checks
    for i in range(4):
        for j in range(4):
            x, z = -106.0 + i * 8.0, -13.5 + j * 7.6
            deploy_pad(b, x, z, f, [RED, GREEN][(i + j) % 2], 5.0)
            b.safe_spawn(x, f + 0.6, z, math.pi / 2.0)
    # ---- the parlour: the hearth and its stockings, the chair, the dinner
    b.box([-116.4, R + 3.6, 0.0], [3.2, 7.2, 5.0], BRICK)
    for dz in (-4.0, 4.0):
        b.box([-116.0, R + 3.6, dz], [4.0, 7.2, 3.0], BRICK)
    b.box([-116.0, R + 7.6, 0.0], [5.0, 0.8, 13.0], WOOD_DARK)
    b.box([-116.6, R + 10.0, 0.0], [2.8, 4.0, 8.0], BRICK)
    b.box([-114.7, R + 1.4, 0.0], [0.16, 2.4, 4.2], "#ff8a3a", material="neon", collide=False)
    for k in range(5):
        c = [RED, GREEN, WHITE, RED, GREEN][k]
        b.box([-113.4, R + 6.2, -4.8 + k * 2.4], [0.4, 2.0, 0.9], c, collide=False)
        b.box([-113.4, R + 5.4, -4.8 + k * 2.4 + 0.5], [0.42, 0.7, 1.4], c, collide=False)
    _wrap(b.box([-104.0, R + 0.06, 0.0], [15.0, 0.12, 13.0], "#8a2a3a", decal="yule_carpet", collide=False))
    for (tx, tz) in ((-78.0, -6.0), (-78.0, 4.0)):
        b.box([tx, R + 2.7, tz], [14.0, 0.5, 4.2], WHITE)
        for dx in (-5.6, 5.6):
            b.box([tx + dx, R + 1.25, tz], [0.9, 2.45, 3.0], TIMBER)
        for dx in (-4.0, 0.0, 4.0):
            b.cyl([tx + dx, R + 3.0, tz - 1.2], [1.4, 0.12, 1.4], RED, collide=False)
            b.cyl([tx + dx, R + 3.0, tz + 1.2], [1.4, 0.12, 1.4], GREEN, collide=False)
        b.box([tx + 1.0, R + 3.6, tz], [2.6, 1.3, 1.6], "#b8702a")
        for dz in (-3.4, 3.4):
            b.box([tx, R + 0.8, tz + dz], [13.0, 1.6, 1.4], RED_DK)
    b.box([-104.0, R + 1.4, -8.6], [3.0, 0.6, 3.0], TIMBER)
    b.box([-104.0, R + 0.6, -8.6], [2.4, 1.1, 2.6], WOOD_DARK)
    b.box([-104.0, R + 3.4, -10.0], [3.0, 3.6, 0.5], TIMBER)
    b.sphere([-101.0, R + 0.7, -7.0], [1.4, 1.4, 1.4], RED)
    b.box([-85.0, R + 4.0, 23.0], [7.0, 8.0, 1.8], WOOD_DARK)
    _rail(b, "x", 15.6, -110.0, -89.6, R, WHITE)
    _rail(b, "z", -89.4, 15.2, 24.0, R, WHITE)
    supply_ammo(b, -72.0, R, 21.9, "z-")
    # ---- on the roof: the pie's dish and filling (its lattice turns: a rig)
    b.cyl([-90.0, top + 0.6, 4.0], [10.0, 1.2, 10.0], STEEL_DARK, material="metal")
    b.cyl([-90.0, top + 2.0, 4.0], [27.0, 1.8, 27.0], "#c8d0da", material="metal")
    b.cyl([-90.0, top + 3.6, 4.0], [28.4, 1.6, 28.4], "#d89a4a")
    b.cyl([-90.0, top + 4.7, 4.0], [24.0, 0.8, 24.0], "#c4183a")
    supply_med(b, -108.0, top, 22.6, "z-")
    barrel_spot(b, -70.0, top, -26.0)


def _band_side(b: Area, side: str, at: float, lo: float, hi: float, y: float, h: float, colour: str, proud: float,
               gaps: Sequence[Tuple[float, float]]) -> None:
    along_x, out = _facing(side)
    u = lo
    for a, c in list(gaps) + [(hi, hi)]:
        if a - u > 0.3:
            mid = (u + a) / 2.0
            if along_x:
                b.box([mid, y + h / 2.0, at + out * proud / 2.0], [a - u, h, proud], colour)
            else:
                b.box([at + out * proud / 2.0, y + h / 2.0, mid], [proud, h, a - u], colour)
        u = c


# ========================================================= gingerbread row
HOUSES = {
    # name: (footprint, roof, trim, sign, sign colours, lane side)
    "sweets": (rect(-58.0, -12.0, -86.0, -62.0), PINK, MINT, "SUGARPLUM'S", ("#7a3ab8", WHITE), "x+"),
    "bakery": (rect(-58.0, -12.0, -114.0, -94.0), MINT, PINK, "THE BAKERY", (RED, ICING), "x+"),
    "tinsel": (rect(12.0, 58.0, -86.0, -62.0), SKYB, BUTTER, "TINSEL & SONS", ("#2450b0", GOLD), "x-"),
    "grotto": (rect(12.0, 58.0, -114.0, -94.0), BUTTER, SKYB, "SANTA'S GROTTO", (GREEN, WHITE), "x-"),
}
CANDIES = (RED, GOLD, GREEN, SKYB, "#c86ae8", "#ff8a3a")


def _row(b: Area, s: Surfaces, rng: random.Random) -> None:
    """Gingerbread Row: four houses of cake along Candy Cane Lane, iced,
    buttoned with sweets, gumdrops on every ridge -- the back pair's roofs
    can be got at from the balcony."""
    doors = {
        "sweets": {"z+": [(-41.0, -31.0, V + 9.0)], "x+": [(-79.0, -70.0, V + 9.0)], "z-": [(-54.0, -45.0, V + 9.0)]},
        "bakery": {"x+": [(-108.0, -100.0, V + 9.0)], "z+": [(-38.0, -29.0, V + 9.0)], "x-": [(-108.0, -100.0, V + 9.0)]},
        "tinsel": {"z+": [(31.0, 41.0, V + 9.0)], "x-": [(-79.0, -70.0, V + 9.0)], "z-": [(45.0, 54.0, V + 9.0)]},
        "grotto": {"x-": [(-108.0, -100.0, V + 9.0)], "z+": [(27.0, 36.0, V + 9.0)], "x+": [(-108.0, -100.0, V + 9.0)]},
    }
    for name, (area, roof, trim, sign, (sbg, sfg), lane) in HOUSES.items():
        x0, x1, z0, z1 = area
        first = len(b.parts)
        building(b, area, V, R - V - 0.8, GINGER, doors=doors[name], roof=False, lights="", floor_colour="#8a5a3a")
        for p in b.parts[first:]:
            if p["c"] == GINGER:
                p["dec"] = "xm_gingerbread"
                p["dw"] = 1
        for side, spans in doors[name].items():
            along_x, out = _facing(side)
            for a, c, head in spans:
                threshold(b, area, side, (a, c), y0=V)
                at = {"x-": x0, "x+": x1, "z-": z0, "z+": z1}[side]
                # the doorcase: two sticks of candy and a biscuit over them
                for u in (a - 0.7, c + 0.7):
                    px, pz = (u, at + out * 0.7) if along_x else (at + out * 0.7, u)
                    _candy(b, px, pz, V, head, 1.3, RED if name in ("sweets", "grotto") else GREEN)
                size = [c - a + 3.6, 1.5, 1.5] if along_x else [1.5, 1.5, c - a + 3.6]
                p = [(a + c) / 2.0, head + 0.75, at + out * 0.75] if along_x else [at + out * 0.75, head + 0.75, (a + c) / 2.0]
                b.box(p, size, GINGER_DK)
                p[1] += 1.0
                size[1] = 0.5
                b.box(p, [v + 0.4 for v in size], ICING)
        slab(b, area, R, 0.8, GINGER_DK)
        for zz in ((z0 + z1) / 2.0,):
            strip_light(b, (x0 + x1) / 2.0, zz, R - 0.8, 34.0, "x", LIT)
        _posts(b, area, V, R - 0.8, ICING, 1.8, 0.4)
        # the iced frieze, the sweets in a row, windows with candy frames
        for side in ("x-", "x+", "z-", "z+"):
            along_x, out = _facing(side)
            at = {"x-": x0, "x+": x1, "z-": z0, "z+": z1}[side]
            lo, hi = (x0, x1) if along_x else (z0, z1)
            n = max(2, int(round((hi - lo) / 11.0)))
            for k in range(n):
                _panel(b, side, at, lo + (hi - lo) * k / n, lo + (hi - lo) * (k + 1) / n, R - 3.2, R - 0.8, GINGER_DK,
                       "xm_icingzag", t=0.36)
            _drips(b, side, at + out * 0.3, lo + 0.4, hi - 0.4, R - 0.8, rng, ICING, 4.4, 1.8)
            taken = [(a - 2.4, c + 2.4) for a, c, _h in doors[name].get(side, ())]
            m = max(1, int((hi - lo) // 11.0))
            for k in range(m):
                u = lo + (hi - lo) * (k + 0.5) / m
                if any(a - 2.6 < u < c + 2.6 for a, c in taken):
                    continue
                _window(b, side, at, u, V + 5.6, 4.6, 5.0, ["yule_win_warm", "yule_win_tree", "yule_win_elf"][(k + len(name)) % 3],
                        frame=trim, box=trim)
            for k in range(int((hi - lo) // 7.0)):
                u = lo + 3.5 + k * 7.0
                if any(a - 0.4 < u < c + 0.4 for a, c in taken):
                    continue
                p = [u, V + 1.1, at + out * 0.3] if along_x else [at + out * 0.3, V + 1.1, u]
                b.box(p, [1.6, 1.6, 0.6] if along_x else [0.6, 1.6, 1.6], CANDIES[(k + len(sign)) % 6])
        # the roof: tiers of icing in a colour, gumdrops along the ridge
        top = _gable(b, area, R, roof, "x", tiers=5, rise=1.5, over=0.0, snow=ICING)
        zc = (z0 + z1) / 2.0
        for k in range(6):
            gx = x0 + 4.0 + k * (x1 - x0 - 8.0) / 5.0
            b.sphere([gx, top + 0.7, zc], [3.4, 3.4, 3.4], CANDIES[k])
        for k in range(8):
            gx = x0 + 3.0 + k * (x1 - x0 - 6.0) / 7.0
            for sgn in (-1.0, 1.0):
                if sgn > 0 and name in ("sweets", "tinsel"):
                    continue
                b.sphere([gx, R + 1.9, zc + sgn * ((z1 - z0) / 2.0 - 0.75)], [1.5, 1.5, 1.5], CANDIES[(k + 2) % 6])
        # its chimney: striped, with a dollop on it
        cx = x0 + 9.0 if lane == "x+" else x1 - 9.0
        _wrap(b.box([cx, top - 0.5, zc - 5.0], [4.0, 9.0, 4.0], WHITE, decal="yule_kerb_x"))
        b.box([cx, top + 4.4, zc - 5.0], [5.0, 0.9, 5.0], ICING)
        # the sign on the lane
        out = 1.0 if lane == "x+" else -1.0
        at = x1 if lane == "x+" else x0
        mid = (doors[name][lane][0][0] + doors[name][lane][0][1]) / 2.0
        wall_sign(b, at + out * 1.75, R - 1.35, mid, 15.0, 2.6, sign_decal(sign, sbg, sfg, 5.8), lane, sbg)
    f = V + FLOOR
    # ---- Sugarplum's: jars to the ceiling, a lollipop wood, the big scales
    for k in range(3):
        b.box([-55.0, f + 2.0 + k * 3.0, -76.0], [2.0, 0.4, 13.0], WHITE)
        for j in range(5):
            b.cyl([-55.0, f + 3.1 + k * 3.0, -81.0 + j * 2.5], [1.5, 1.8, 1.5], CANDIES[(j + k * 2) % 6], material="glass",
                  alpha=0.85)
    b.box([-55.0, f + 1.0, -76.0], [2.6, 1.6, 13.0], "#7a3ab8")
    b.box([-38.0, f + 1.7, -78.0], [16.0, 3.4, 2.6], PINK)
    b.box([-38.0, f + 3.6, -78.0], [16.8, 0.4, 3.2], WHITE)
    for k in range(4):
        b.cyl([-44.0 + k * 4.0, f + 4.4, -78.0], [1.6, 1.2, 1.6], CANDIES[(k + 1) % 6])
    for k, (lx, lz) in enumerate(((-21.0, -82.0), (-17.0, -66.0), (-26.0, -66.6), (-48.0, -66.0))):
        b.cyl([lx, f + 2.6, lz], [0.5, 5.2, 0.5], WHITE)
        b.box([lx, f + 6.4, lz], [3.8, 3.8, 0.7], CANDIES[k], r=[0.0, k * math.pi / 2.0, 0.0], decal="xm_swirl")
    # ---- the bakery: the oven wall, trays of people, the table with the mouse's bowl on it
    b.box([-36.0, f + 3.4, -111.0], [18.0, 6.8, 2.8], BRICK)
    for k in range(3):
        b.box([-42.0 + k * 6.0, f + 2.6, -109.54], [4.0, 2.6, 0.1], "#ff9a3a", material="neon", collide=False)
        b.box([-42.0 + k * 6.0, f + 4.4, -109.4], [4.8, 0.6, 0.5], STEEL_DARK)
    b.box([-36.0, f + 7.2, -110.8], [19.0, 0.8, 3.6], GINGER_DK)
    for (tx, tz) in ((-36.0, -101.4), (-50.0, -98.0)):
        _table(b, tx, tz, f, 9.0, 4.0, 3.0, WOOD_LIGHT, WOOD_DARK)
        for k in range(3):
            gx = tx - 3.0 + k * 3.0
            b.box([gx, f + 3.1, tz], [1.4, 0.2, 2.4], GINGER, collide=False)
            b.box([gx, f + 3.1, tz + 0.5], [2.2, 0.2, 0.7], GINGER, collide=False)
            b.box([gx, f + 3.22, tz + 0.2], [0.3, 0.08, 1.2], ICING, collide=False)
    b.box([-20.5, f + 3.0, -112.0 + 1.2], [5.0, 6.0, 2.2], WOOD_LIGHT)
    for k in range(3):
        b.box([-20.5, f + 1.4 + k * 2.0, -109.6], [4.4, 0.8, 0.4], GINGER, collide=False)
    wall_sign(b, -50.0, f + 9.2, -96.35, 11.0, 1.6, sign_decal("NOT A CREATURE IS STIRRING", ICING, RED, 6.9), "z-", ICING)
    supply_ammo(b, -18.4, f, -98.6, "z-")
    # ---- Tinsel & Sons: baubles on shelves, trees dressed for sale, the ring toss
    for k in range(3):
        b.box([55.0, f + 2.0 + k * 3.0, -76.0], [2.0, 0.4, 13.0], WHITE)
        for j in range(5):
            b.sphere([55.0, f + 3.0 + k * 3.0, -81.0 + j * 2.5], [1.6, 1.6, 1.6], CANDIES[(j * 2 + k) % 6], material="metal")
    b.box([55.0, f + 1.0, -76.0], [2.6, 1.6, 13.0], "#2450b0")
    _pine(b, 46.0, -66.4, f, 0.62, PINE, True, GOLD)
    _pine(b, 18.0, -82.4, f, 0.62, "#e8ecf8", False, NEON_PNK)
    _pine(b, 25.0, -66.4, f, 0.62, "#c8387a", False, GOLD)
    b.box([32.0, f + 1.6, -80.0], [15.0, 3.2, 2.4], GREEN)
    b.box([32.0, f + 3.4, -80.0], [15.6, 0.4, 3.0], WHITE)
    for k in range(5):                                              # day five
        b.cyl([26.0 + k * 3.0, f + 4.4, -80.0], [0.5, 1.8, 0.5], WHITE)
        b.add("torus", [26.0 + k * 3.0, f + 3.9 + 0.1 * k, -80.0], [2.3, 0.8, 2.3], GOLD, material="metal", collide=False)
    wall_sign(b, 32.0, f + 8.6, -83.65, 13.0, 1.6, sign_decal("5 GOLD RINGS  $1", "#2450b0", GOLD, 8.1), "z+", "#2450b0")
    supply_med(b, 20.0, f, -65.4, "z-")
    # ---- the grotto: the throne on its dais, polyester drifts, the rope, the camera
    slab(b, rect(38.0, 54.0, -112.0, -104.0), f + 0.8, 0.8, SNOW, studs=True)
    slab(b, rect(41.0, 51.0, -112.0, -106.0), f + 1.6, 0.8, SNOW_SH, studs=True)
    b.box([46.0, f + 2.8, -109.6], [5.0, 2.4, 3.6], RED)
    b.box([46.0, f + 6.2, -111.2], [5.4, 9.2, 0.9], GOLD)
    b.box([46.0, f + 6.0, -110.7], [4.2, 6.6, 0.2], RED, collide=False)
    for sgn in (-1.0, 1.0):
        b.box([46.0 + sgn * 2.7, f + 3.8, -109.6], [0.7, 4.4, 3.6], GOLD)
        b.sphere([46.0 + sgn * 2.7, f + 11.0, -111.2], [1.4, 1.4, 1.4], RED)
    wall_sign(b, 46.0, f + 3.6, -107.6, 3.6, 1.8, sign_decal("BACK IN 5 MINUTES", WHITE, RED, 2.0), "z+", WHITE)
    for (sx, sz) in ((40.0, -110.6), (52.4, -110.4), (36.6, -111.0)):
        b.sphere([sx, f + 1.9 + (0.8 if sx > 38 else -0.6), sz], [2.6, 3.4, 2.4], "#8a5a34")
        b.cyl([sx, f + 3.7 + (0.8 if sx > 38 else -0.6), sz], [1.0, 0.8, 1.0], "#6a4426")
    for k in range(4):
        px = 18.0 + k * 5.0
        b.cyl([px, f + 1.6, -103.0], [0.5, 3.2, 0.5], GOLD, material="metal")
        if k < 3:
            b.box([px + 2.5, f + 2.7, -103.0], [4.6, 0.35, 0.35], RED)
    b.box([42.0, f + 2.4, -98.4], [0.5, 4.8, 0.5], STEEL_DARK)
    b.box([42.0, f + 5.4, -98.6], [2.0, 1.6, 2.4], "#26222c")
    b.cyl([42.0, f + 5.4, -100.2], [1.1, 0.8, 1.1], "#3a4a5a", r=[math.pi / 2.0, 0.0, 0.0])
    b.box([20.0, f + 1.6, -111.0], [8.0, 3.2, 2.2], RED)
    b.box([20.0, f + 3.4, -111.0], [8.6, 0.4, 2.8], WHITE)
    # behind the houses: the alleys' bins and a drainpipe or two
    for (x, z, c) in ((-22.0, -87.6, GREEN_DK), (22.0, -92.2, GREEN_DK)):
        b.box([x, V + 2.2, z], [6.0, 4.4, 2.6], c, material="metal")
        b.box([x, V + 4.6, z], [6.4, 0.4, 3.0], "#2a2430", material="metal")
# ============================================================ the theatre
STAGE = 5.4


def _seat_row(b: Area, x: float, y: float, a: float, c: float) -> None:
    """A row of plush seats along z, looking at the stage (x+)."""
    b.box([x + 0.5, y + 0.8, (a + c) / 2.0], [2.2, 1.6, c - a], RED, studs=True)
    b.box([x - 0.95, y + 1.7, (a + c) / 2.0], [0.7, 3.4, c - a], RED_DK)
    n = max(1, int(round((c - a) / 6.6)))
    for k in range(n + 1):
        b.box([x + 0.4, y + 1.15, a + (c - a) * k / n], [2.8, 2.3, 0.4], GOLD, material="metal")


def _theatre(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The Nutcracker Theatre: a foyer, stalls that step down to the pit, a
    dress circle that opens on the balconies, the stage with its turntable,
    and the way round behind it."""
    x0, x1, z0, z1 = THE
    f, top = V + FLOOR, 38.0
    plush, wood = "#c02a44", "#8a5434"
    # ---- the shell
    holed_wall(b, "z", x0 + 1.0, 2.0, z0, z1, V, top, plush,
               [(-30.0, -20.0, R, R + 9.0), (-7.0, 7.0, V - 1.0, V + 11.0), (20.0, 30.0, R, R + 9.0)])
    holed_wall(b, "z", x1 - 1.0, 2.0, z0, z1, V, top, plush, [(-35.0, -26.0, V - 1.0, V + 11.0)])
    for z in (z0 + 1.0, z1 - 1.0):
        holed_wall(b, "x", z, 2.0, x0 + 2.0, x1 - 2.0, V, top, plush, [(94.0, 103.0, V - 1.0, V + 10.0)])
        slab(b, rect(94.0, 103.0, z - 1.0, z + 1.0), f, FLOOR, wood)
    slab(b, rect(x0, x0 + 2.0, -7.0, 7.0), f, FLOOR, wood)
    # ---- the foyer: a checked carpet, the box office, the way down, the way up
    for q in carve(rect(x0 + 2.0, 82.0, z0 + 2.0, z1 - 2.0), [ST_THE]):
        slab(b, q, f, FLOOR, "#7a1a2a")
    holed_wall(b, "z", 83.0, 2.0, z0 + 2.0, z1 - 2.0, V, R - 0.8, CREAM,
               [(-36.5, -28.5, V - 1.0, V + 10.0), (-5.0, 5.0, V - 1.0, V + 10.4), (28.5, 36.5, V - 1.0, V + 10.0)])
    for (a, c) in ((-36.5, -28.5), (-5.0, 5.0), (28.5, 36.5)):
        slab(b, rect(82.0, 84.0, a, c), f, FLOOR, wood)
        for u in (a - 0.6, c + 0.6):
            b.box([81.8, V + 5.4, u + (-0.04 if u < 0.0 else 0.04)], [0.6, 10.8, 1.2], GOLD, material="metal")
    _rail(b, "z", 69.65, -37.8, -10.2, f, GOLD)
    _rail(b, "z", 78.35, -37.8, -10.2, f, GOLD)
    wall_sign(b, 81.65, V + 8.2, -18.0, 9.0, 1.6, sign_decal("STAFF ONLY (GO ON, THEN)", "#7a1a2a", GOLD, 5.6), "x-", RED_DK)
    flight(b, "z", 8.0, 31.0, 72.0, 80.0, f, R, RED_DK, fill=f, rise=1.45)
    for k in range(9):
        b.box([76.0, f + 1.4 * (k + 1) + 0.05, 8.0 + 2.5556 * (k + 0.5)], [4.6, 0.1, 2.55], GOLD, collide=False)
    b.box([68.4, f + 1.8, 20.0], [3.2, 3.6, 9.0], WHITE)
    b.box([68.4, f + 3.8, 20.0], [3.6, 0.4, 9.6], GOLD)
    for dz in (-4.3, 4.3):
        b.box([68.4, f + 6.4, 20.0 + dz], [2.8, 4.8, 0.5], WHITE)
    b.box([68.4, f + 9.2, 20.0], [3.6, 1.2, 9.6], RED)
    for z in (-24.0, -14.0):
        b.box([66.2, V + 6.4, z], [0.4, 6.0, 4.6], GOLD, material="metal")
        _panel(b, "x+", 66.4, z - 2.0, z + 2.0, V + 3.7, V + 9.1, WHITE, "yule_poster_nut", 0.16)
    for x in (70.0, 78.0):
        strip_light(b, x, 0.0, R - 0.8, 16.0, "z", LIT)
    strip_light(b, 68.0, -26.0, R - 0.8, 18.0, "z", LIT)
    # ---- the stalls: four broad steps down, three rows either side of the aisle
    for (xa, xb, y) in ((84.0, 89.0, 3.4), (89.0, 94.0, 2.6), (94.0, 99.0, 1.8), (99.0, 108.0, 1.0)):
        slab(b, rect(xa, xb, PIT[2], PIT[3]), y, y, wood if xa < 99.0 else "#6a3a2a", studs=xa >= 99.0)
        b.box([(xa + xb) / 2.0, y + 0.05, 0.0], [xb - xa, 0.1, 8.0], RED, collide=False)
        if xa < 99.0:
            for (a, c) in ((-25.5, -6.0), (6.0, 25.5)):
                _seat_row(b, xa + 2.4, y, a, c)
    for sgn in (-1.0, 1.0):
        # the side aisles at street level, the gallery's columns between
        a, c = sorted((sgn * 29.0, sgn * 38.0))
        slab(b, rect(84.0, 108.0, a, c), f, FLOOR, "#7a1a2a")
        for x in (90.5, 100.0):
            b.cyl([x, (V + R - 0.8) / 2.0, sgn * 29.8], [1.6, R - 0.8 - V, 1.6], CREAM)
            b.box([x, V + 0.9, sgn * 29.8], [2.2, 1.0, 1.6], GOLD, material="metal")
        for x in (87.0, 100.0):
            b.box([x, V + 8.6, sgn * 37.6], [1.4, 2.6, 0.8], GOLD, material="metal")
            b.box([x, V + 9.0, sgn * 37.0], [0.9, 1.4, 0.6], LIT, material="neon", collide=False)
    # the orchestra never came back for its things
    for (x, z) in ((102.0, -8.0), (103.6, -3.4), (102.0, 6.0), (104.6, 9.0)):
        b.box([x, 1.0 + 1.0, z], [1.8, 0.4, 1.8], TIMBER)
        b.box([x, 1.4, z], [1.2, 0.8, 1.2], STEEL_DARK)
        b.box([x - 0.8, 1.0 + 2.2, z], [0.3, 2.2, 1.8], TIMBER)
    b.cyl([104.0, 1.0 + 2.0, -1.0 + 14.4 - 2.4], [4.0, 1.6, 4.0], RED, r=[0.0, 0.0, math.pi / 2.0], collide=False)
    for sgn in (-1.0, 1.0):
        flight(b, "x", 101.0, 108.0, *sorted((sgn * 14.0, sgn * 21.0)), 1.0, STAGE, wood, fill=1.0, rise=1.5)
    supply_med(b, 105.0, 1.0, -26.0, "z+")
    # ---- the dress circle, and a gallery down each side of the house
    stairhole = rect(72.0, 80.0, 12.0, 31.0)
    for q in carve(rect(66.0, 90.0, -38.0, 38.0), [stairhole]) + [rect(90.0, 108.0, -38.0, -30.0), rect(90.0, 108.0, 30.0, 38.0)]:
        slab(b, q, R, 0.8, "#7a1a2a", studs=True)
    _rail(b, "z", 71.65, 12.0, 30.8, R, GOLD)
    _rail(b, "z", 80.35, 12.0, 30.8, R, GOLD)
    _rail(b, "x", 11.65, 72.0, 80.0, R, GOLD)
    _band_side(b, "x+", 90.0, -30.0, 30.0, R - 1.6, 1.6, CREAM, 0.5, [])
    _rail(b, "z", 89.65, -29.8, 29.8, R, GOLD)
    for sgn in (-1.0, 1.0):
        _rail(b, "x", sgn * 30.35, 90.2, 107.8, R, GOLD)
        for x in (93.0, 99.0, 105.0):       # garlands of plaster fruit along the front
            b.box([x, R - 0.4, sgn * 29.9], [3.0, 1.0, 0.24], GOLD, material="metal", collide=False)
    for k in range(5):
        b.box([90.4, R - 0.8, -24.0 + 12.0 * k], [0.24, 1.0, 5.0], GOLD, material="metal", collide=False)
    for (a, c) in ((-19.0, -4.0), (4.0, 19.0)):
        slab(b, rect(81.0, 84.0, a, c), R + 0.9, 0.9, "#7a1a2a")
        _seat_row(b, 82.4, R + 0.9, a, c)
    supply_ammo(b, 69.0, R, -35.6, "z+")
    # ---- the proscenium: a gold arch, red drapes, footlights
    holed_wall(b, "z", 109.0, 2.0, -38.0, 38.0, V, top, "#a8283c",
               [(-37.0, -29.0, V - 1.0, V + 10.0), (-21.0, 21.0, STAGE, 28.0), (32.0, 37.6, R, R + 9.0)])
    slab(b, rect(108.0, 110.0, -37.0, -29.0), f, FLOOR, wood)
    for sgn in (-1.0, 1.0):
        b.box([107.7, (STAGE + 28.0) / 2.0, sgn * 22.05], [0.8, 28.0 - STAGE, 2.0], GOLD, material="metal")
        for k in range(4):      # drapes, in folds
            b.box([110.5 + 0.35 * (k % 2), (STAGE + 28.0) / 2.0, sgn * (20.2 - k * 1.5)], [0.9, 28.0 - STAGE, 1.45],
                  RED if k % 2 else RED_DK)
    b.box([107.7, 29.25, 0.0], [0.8, 2.4, 46.0], GOLD, material="metal")
    for k in range(7):
        b.box([110.5 + 0.3 * (k % 2), 26.0 + 0.6 * abs(k - 3) / 3.0, -13.0 + k * 4.33], [0.8, 4.6, 4.4],
              RED if k % 2 else RED_DK, collide=False)
    b.box([107.75, 32.6, 0.0], [0.9, 4.0, 13.0], GOLD, material="metal")
    b.box([107.3, 32.6, 0.0], [0.2, 3.0, 11.4], RED, r=[0.0, 0.0, 0.0], collide=False)
    for k in range(12):
        b.box([107.8, STAGE - 0.3, -11.0 + k * 2.0], [0.6, 0.9, 1.0], LIT, material="neon")
    # ---- the stage, its drop, its trees, the turntable (day nine's ladies are a rig)
    for k in range(6):
        za = -38.0 + k * 12.667
        _wrap(slab(b, rect(110.0, 124.0, za, za + 12.667), STAGE, STAGE - V, "#b07a4a", decal="yule_planks"))
    for k in range(3):
        _panel(b, "x-", 124.0, -21.0 + k * 14.0, -7.0 + k * 14.0, STAGE, STAGE + 20.0, PINK, "yule_drop", 0.2)
    b.cyl([117.4, STAGE + 0.25, 0.0], [12.6, 0.5, 12.6], GOLD, material="metal")
    b.cyl([117.4, STAGE + 0.55, 0.0], [11.6, 0.1, 11.6], WHITE, collide=False)
    for (z, c, h) in ((-17.0, PINK, 9.0), (17.0, MINT, 8.0), (-13.4, GOLD, 6.0)):
        b.cyl([121.4, STAGE + h / 2.0, z], [0.9, h, 0.9], WHITE)
        b.box([121.4, STAGE + h + 1.6, z], [0.9, 4.2, 4.2], c, r=[0.0, 0.0, 0.0], decal="")
        b.box([120.9, STAGE + h + 1.6, z], [4.0, 4.0, 0.14], c, r=[0.0, -math.pi / 2.0, 0.0], decal="xm_swirl", collide=False)
    # behind the drapes: the way out to the gully, the ladder of steps to the gallery
    flight(b, "z", 18.0, 32.0, 110.0, 118.0, STAGE, R, WOOD, fill=STAGE, rise=1.45)
    slab(b, rect(110.0, 124.0, 32.0, 38.0), R, 0.8, WOOD_LIGHT, studs=True)
    _rail(b, "x", 32.35, 118.2, 123.8, R, STEEL)
    b.box([120.6, STAGE + 1.6, 35.0], [5.0, 3.2, 4.0], "#3a3a44", studs=True)
    b.box([120.4, STAGE + 2.2, -36.0], [6.0, 4.4, 3.0], "#2a2a34")
    for k in range(3):
        b.box([118.8 + k * 1.6, STAGE + 4.7, -36.0], [1.0, 0.6, 2.0], [RED, GREEN, GOLD][k])
    supply_ammo(b, 114.0, STAGE, -26.4, "z+")
    strip_light(b, 117.0, 0.0, top, 40.0, "z", "#ffd0f0")
    strip_light(b, 117.0, 35.0, R - 0.8, 8.0, "x", LIT)
    strip_light(b, 96.0, -34.0, R - 0.8, 18.0, "x", LIT)
    strip_light(b, 96.0, 34.0, R - 0.8, 18.0, "x", LIT)
    # ---- the roof, and the great chandelier hanging in the middle of it
    slab(b, THE, top + 1.2, 1.2, SNOW, studs=True)
    slab(b, rect(107.0, 126.0, -24.0, 24.0), top + 8.0, 6.8, plush)
    slab(b, rect(106.4, 126.6, -24.6, 24.6), top + 8.6, 0.6, SNOW, studs=True)
    b.cyl([94.0, 34.2, 0.0], [0.4, 7.6, 0.4], GOLD, material="metal", collide=False)
    for (r, y) in ((9.0, 30.4), (6.0, 31.6)):
        b.cyl([94.0, y, 0.0], [r, 0.6, r], GOLD, material="metal", collide=False)
        for k in range(8):
            a = k / 8.0 * math.pi * 2.0
            b.box([94.0 + math.sin(a) * r * 0.47, y + 0.8, math.cos(a) * r * 0.47], [0.5, 1.2, 0.5], LIT,
                  material="neon", collide=False)
    for sgn in (-1.0, 1.0):
        for x in (72.0, 86.0, 99.0):
            b.box([x, 27.0, sgn * 37.6], [1.4, 3.0, 0.8], GOLD, material="metal", collide=False)
            b.box([x, 27.4, sgn * 37.0], [1.0, 1.6, 0.6], LIT, material="neon", collide=False)
    for sgn, sd in ((-1.0, "z+"), (1.0, "z-")):     # damask between gold pilasters, either side of the house
        at = sgn * 38.0
        for k in range(3):
            _panel(b, sd, at, 84.6 + 7.8 * k, 91.6 + 7.8 * k, R + 1.2, R + 8.4, "#7a1a2a", "yule_carpet", 0.2)
            _panel(b, sd, at, 84.6 + 7.8 * k, 91.6 + 7.8 * k, R + 12.6, top - 1.4, "#7a1a2a", "yule_carpet", 0.2)
        for x in (84.0, 91.9, 99.7, 107.4):
            b.box([x, (R + top) / 2.0, at - sgn * 0.3], [0.9, top - R, 0.6], GOLD, material="metal")
    for (x, z) in ((68.2, -4.4), (68.2, 4.4), (76.4, -4.4), (76.4, 4.4)):
        _floor_print(b, x, f + 0.05, z, 8.0, 8.6, "yule_carpet")
    # ---- the front: pilasters, the name in lights, a stepped gable with a crown
    for z in (-38.8, -14.6, 14.6, 38.8):
        b.box([63.82, (R + top - 1.4) / 2.0, z], [0.36, top - 1.4 - R, 2.4], WHITE)
        b.box([63.4, top - 0.8, z], [1.2, 1.6, 3.2], GOLD, material="metal")
    for (a, c) in ((-30.0, -20.0), (20.0, 30.0)):
        for u in (a - 0.8, c + 0.8):
            _candy(b, 63.5, u, R, R + 9.0, 1.0)
        b.box([63.1, R + 9.7, (a + c) / 2.0], [1.6, 1.4, 13.6], GOLD, material="metal")
        b.box([63.1, R + 10.6, (a + c) / 2.0], [2.0, 0.4, 14.2], SNOW)
    for z in (-10.2, 0.0, 10.2):
        _window(b, "x-", 64.0, z, R + 6.2, 6.0, 7.6, "yule_win_tree" if z else "yule_win_warm", GOLD, flat=True)
    b.box([63.4, 33.2, 0.0], [1.0, 8.4, 58.0], RED_DK)
    for y in (29.2, 37.2):
        b.box([63.2, y, 0.0], [1.2, 0.6, 58.6], GOLD, material="metal")
    _letters(b, 62.8, 34.9, 0.0, "THE NUTCRACKER", 4.0, "x-")
    _letters(b, 62.8, 31.1, 0.0, "TONIGHT AND EVERY NIGHT", 2.3, "x-")
    for k, (w, h) in enumerate(((60.0, 2.4), (44.0, 2.4), (28.0, 2.4), (14.0, 3.0))):
        yb = top + 1.2 + sum((2.4, 2.4, 2.4, 3.0)[:k])
        b.box([65.4, yb + h / 2.0, 0.0], [2.4, h, w], plush if k % 2 else "#a8283c")
        b.box([65.4, yb + h + 0.1, 0.0], [3.0, 0.5, w + 0.8], SNOW)
    yb = top + 1.2 + 10.2
    for k in range(5):
        b.box([65.4, yb + 1.9 + (1.2 if k % 2 == 0 else 0.0), -4.0 + k * 2.0], [1.4, 3.0, 1.1], GOLD, material="metal")
    b.box([65.4, yb + 0.9, 0.0], [1.8, 1.2, 10.4], GOLD, material="metal")
    _posts(b, THE, V, top, WHITE, 2.0, 0.3)
    for side, at, lo, hi in (("z-", z0, x0, x1), ("z+", z1, x0, x1), ("x+", x1, z0, z1)):
        _band_side(b, side, at, lo + 2.0, hi - 2.0, R - 0.4, 1.2, GOLD, 0.5, [])
        _band_side(b, side, at, lo + 2.0, hi - 2.0, top - 1.4, 1.4, WHITE, 0.6, [])
        n = 4 if side != "x+" else 5
        for k in range(n):
            u = lo + (hi - lo) * (k + 0.5) / n
            _window(b, side, at, u, R + 9.0, 5.0, 8.0, ["yule_win_warm", "yule_win_elf", "yule_win_tree"][k % 3], WHITE)
            if side == "x+" or not (92.0 < u < 105.0):
                if not (side == "x+" and -40.0 < u < -20.0):
                    _panel(b, side, at, u - 4.6, u + 4.6, V + 1.6, V + 10.6, "#a8283c", "yule_timber", 0.24)
    # ---- out of the stage door and down to the gully's edge
    flight(b, "x", 136.0, 128.0, -35.0, -25.0, 0.0, V, COBBLE_DK, fill=0.0, rise=1.4)
    s.reserve(rect(128.0, 136.0, -35.0, -25.0))
    _letters(b, 126.0, V + 12.3, -30.5, "STAGE", 1.8, "x+")


# ============================================================ the dispatch
CTRL = 28.0          # the control room's floor, and the balcony with the lever on it
DTOP = 43.2          # the roof the sleigh stands on


def _dispatch(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The Dispatch: the gatehouse at the head of the grand stairs.  You walk
    through under it; the sleigh stands on top of it; and somebody has to
    pull the lever."""
    x0, x1, z0, z1 = DIS
    f = T + FLOOR
    body, dark = "#2a6a9a", "#1c4a74"
    ceil = CTRL - 1.2
    # ---- two chambers and the arch between them
    for sgn in (-1.0, 1.0):
        a, c = sorted((sgn * 26.0, sgn * 8.0))
        room = rect(a, c, z0, z1)
        side = "x+" if sgn < 0 else "x-"
        out = "x-" if sgn < 0 else "x+"
        building(b, room, T, ceil - T, body, doors={side: [(87.0, 96.0, T + 9.4)]}, roof=False, lights="",
                 floor_colour="#b8a888", windows={out: [(100.0, 112.0, T + 3.4, T + 8.6)]}, glass=True)
        threshold(b, room, side, (87.0, 96.0), y0=T)
        lo, hi = sorted((sgn * 24.0, sgn * 16.0))
        flight(b, "z", 92.0, 112.0, lo, hi, f, CTRL, WOOD_LIGHT, fill=f, rise=1.4)
        strip_light(b, sgn * 13.0, 102.0, ceil, 26.0, "z", LIT)
        for z in (z0, z1):
            sd = "z-" if z == z0 else "z+"
            _window(b, sd, z, sgn * 17.0, T + 6.8, 6.0, 6.4, "yule_win_warm" if z == z0 else "yule_win_tree", WHITE, RED)
            for u in (sgn * 8.9, sgn * 25.1):
                b.box([u, (T + ceil) / 2.0, z + (-0.35 if z == z0 else 0.35)], [1.8, ceil - T, 0.7], WHITE)
    for z in (z0 + 0.2, z1 - 0.2):
        s1 = -1.0 if z < 100.0 else 1.0
        for k, w in enumerate((2.2, 1.2)):      # the arch's haunches
            for sgn in (-1.0, 1.0):
                b.box([sgn * (8.0 - w * 0.5 - 0.0), ceil - 0.7 - 1.4 * k, z - s1 * 0.6], [w, 1.4, 1.6], WHITE)
    for z in (92.0, 102.0, 112.0):
        b.box([0.0, ceil - 0.15, z], [8.0, 0.4, 1.6], LIT, material="neon", collide=False)
    b.box([0.0, T + 0.05, 102.0], [11.0, 0.1, 36.0], RED, collide=False)
    for sx in (-5.8, 5.8):
        b.box([sx, T + 0.06, 102.0], [0.6, 0.12, 36.0], GOLD, collide=False)
    # west: lost property; east: the radio room (and the thermometer's fuse box)
    b.box([-13.0, f + 1.7, 104.0], [2.4, 3.4, 10.0], WOOD)
    b.box([-13.0, f + 3.6, 104.0], [3.0, 0.4, 10.6], WHITE)
    wall_sign(b, -10.35, T + 8.0, 105.0, 9.0, 1.6, sign_decal("LOST ELVES", GREEN_DK, WHITE, 5.6), "x-", GREEN_DK)
    b.box([13.0, f + 1.6, 107.0], [3.0, 3.2, 8.0], "#4a5058")
    b.box([14.4, f + 5.0, 107.0], [1.2, 3.6, 8.0], "#4a5058")
    _panel(b, "x-", 13.8, 103.2, 107.0, f + 3.4, f + 6.6, "#4a5058", "yule_panel", 0.12)
    _panel(b, "x-", 13.8, 107.2, 111.0, f + 3.4, f + 6.6, "#12305a", "yule_world", 0.12)
    supply_ammo(b, -13.0, f, 114.6, "z-")
    supply_med(b, 13.4, f, 115.4, "z-")
    # ---- the control room: windows all round, the big map, the desk
    holes = [rect(-24.0, -16.0, 97.0, 112.0), rect(16.0, 24.0, 97.0, 112.0)]
    for q in carve(DIS, holes):
        slab(b, q, CTRL, 1.2, "#c9a06a", studs=True)
    building(b, DIS, CTRL, DTOP - 1.2 - CTRL, body, roof=False, lights="", glass=True,
             doors={"z-": [(-8.0, 8.0, CTRL + 9.6)]},
             windows={"z-": [(-23.0, -11.0, CTRL + 3.4, CTRL + 9.6), (11.0, 23.0, CTRL + 3.4, CTRL + 9.6)],
                      "z+": [(-20.0, -4.0, CTRL + 3.4, CTRL + 9.6), (4.0, 20.0, CTRL + 3.4, CTRL + 9.6)],
                      "x-": [(89.0, 100.0, CTRL + 3.4, CTRL + 9.6), (104.0, 115.0, CTRL + 3.4, CTRL + 9.6)],
                      "x+": [(89.0, 100.0, CTRL + 3.4, CTRL + 9.6), (104.0, 115.0, CTRL + 3.4, CTRL + 9.6)]})
    for sgn in (-1.0, 1.0):
        _rail(b, "z", sgn * 15.65, 97.0, 111.8, CTRL, GOLD)
        _rail(b, "x", 96.65, *sorted((sgn * 24.0, sgn * 16.0)), CTRL, GOLD)
    b.box([0.0, CTRL + 1.5, 103.0], [15.0, 3.0, 3.4], "#4a5058")
    b.box([0.0, CTRL + 3.2, 103.0], [15.8, 0.4, 4.2], CREAM)
    for k in range(4):
        _panel(b, "z-", 101.3, -7.2 + k * 3.7, -3.9 + k * 3.7, CTRL + 0.6, CTRL + 2.8, "#4a5058", "yule_panel", 0.12)
    for (x, c) in ((-5.0, "#d8202e"), (5.4, "#e8e0d0")):
        b.box([x, CTRL + 3.7, 103.6], [1.8, 0.8, 1.4], c)
    b.cyl([-1.0, CTRL + 0.8, 98.4], [2.2, 1.6, 2.2], RED)
    b.box([0.0, CTRL + 6.8, 117.6], [14.0, 7.6, 0.8], "#2a3a4a")
    _panel(b, "z-", 117.2, -6.4, 6.4, CTRL + 3.4, CTRL + 10.2, "#12305a", "yule_world", 0.14)
    strip_light(b, 0.0, 94.0, DTOP - 1.2, 24.0, "x", LIT)
    strip_light(b, 0.0, 110.0, DTOP - 1.2, 24.0, "x", LIT)
    supply_ammo(b, 11.0, CTRL, 114.8, "z-")
    # ---- the balcony over the stairs, on two candy posts
    bal = rect(-20.0, 20.0, 74.0, 84.0)
    slab(b, bal, CTRL, 1.0, WHITE, studs=True)
    for sx in (-18.4, 18.4):
        _candy(b, sx, 75.6, T, CTRL - 1.0, 1.8)
        b.box([sx, T + 0.5, 75.6], [3.0, 1.0, 3.0], WHITE)
    room_walls(b, bal, 0.8, CTRL, CTRL + 3.0, RED, sides=("x-", "x+", "z-"))
    b.box([0.0, CTRL + 3.2, 74.4], [40.8, 0.4, 1.4], GOLD, material="metal")
    _drips(b, "z-", 74.0, -19.8, 19.8, CTRL - 0.0, rng, SNOW, 3.3, 2.4)
    # the lever, in its box, on the middle of the balcony (its arm is a rig)
    b.box([0.0, CTRL + 1.3, 76.4], [4.4, 2.6, 2.2], "#f2b01e", decal="hazard")
    b.box([0.0, CTRL + 2.75, 76.4], [4.8, 0.3, 2.6], STEEL_DARK, material="metal")
    _letters(b, 0.0, CTRL + 11.3, 84.0, "DISPATCH", 2.4, "z-")
    # ---- outside: white boards, bands, a stripe
    _band(b, DIS, ceil - 0.2, 1.6, WHITE, 0.5, gaps={"z-": [(-20.0, 20.0)]})
    _posts(b, DIS, CTRL, DTOP - 1.2, WHITE, 2.0, 0.4)
    _band(b, DIS, DTOP - 2.6, 1.4, RED, 0.6)
    # ---- the roof: snow, a parapet, the sleigh's cradle, the two turrets
    slab(b, (x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 1.0), DTOP, 1.2, SNOW, studs=True)
    for sgn in (-1.0, 1.0):
        a, c = sorted((sgn * 27.0, sgn * 15.0))
        tur = rect(a, c, 84.0, 96.0)
        slab(b, tur, DTOP + 13.0, 13.0, body)
        _posts(b, tur, DTOP, DTOP + 13.0, WHITE, 1.6, 0.3)
        slab(b, (a - 0.8, c + 0.8, 83.2, 96.8), DTOP + 14.0, 1.0, WHITE)
        for k in range(5):
            i = 1.1 * k + 0.2
            slab(b, (a + i, c - i, 84.0 + i, 96.0 - i), DTOP + 14.0 + 1.6 * (k + 1), 1.6, RED if k % 2 else SNOW)
        mid = (a + c) / 2.0
        b.box([mid, DTOP + 23.4, 90.0], [0.5, 3.0, 0.5], GOLD, material="metal", collide=False)
        b.box([mid, DTOP + 25.4, 90.0], [2.0, 2.0, 0.5], GOLD, r=[0.0, 0.0, DIAG], material="neon", collide=False)
        _panel(b, "z-", 84.0, mid - 4.6, mid + 4.6, DTOP + 2.6, DTOP + 11.8, GOLD, "", 0.3, material="metal")
        for sd, at in (("x-", a), ("x+", c)):
            _window(b, sd, at, 90.0, DTOP + 6.6, 4.4, 5.6, "yule_win_warm", WHITE)
    for sgn in (-1.0, 1.0):
        b.box([sgn * 26.4, DTOP + 0.9, 108.6], [1.2, 1.8, 24.0], RED)
        b.box([sgn * 26.4, DTOP + 2.0, 108.6], [1.8, 0.4, 24.4], SNOW)
    s.reserve(DIS)


# ======================================================== the sleigh's rail
STATION = (0.0, 45.6, 108.0)
OUT = ((0.0, 45.6, 108.0), (0.0, 46.0, 84.0), (0.0, 45.0, 64.0), (5.0, 39.0, 48.0), (19.0, 31.6, 39.0))
LAP = ((34.0, 27.6, 27.0), (42.0, 26.0, 8.0), (41.0, 26.0, -14.0), (29.0, 26.4, -32.0), (9.0, 27.0, -41.0),
       (-12.0, 27.0, -41.0), (-31.0, 26.4, -31.0), (-42.0, 26.0, -12.0), (-43.0, 26.2, 9.0), (-37.0, 27.4, 28.0),
       (-22.0, 28.6, 40.0), (0.0, 29.0, 43.0), (20.0, 28.6, 39.0))
BACK = ((-43.6, 27.6, 24.0), (-42.0, 33.0, 44.0), (-37.0, 40.0, 64.0), (-34.0, 46.0, 84.0), (-33.6, 50.0, 104.0),
        (-32.0, 51.6, 122.0), (-24.0, 52.0, 136.0), (-11.0, 51.0, 138.6), (-2.4, 48.6, 131.0), (0.0, 46.4, 119.0))


def sleigh_path() -> Tuple[List[Point], List[Point]]:
    """(the round trip the sleigh makes, a point every couple of paces: off
    its roof, round the square and half round again, up the west side and in again from
    behind; the rail that carries it, once over)."""
    out = _smooth(list(OUT) + [LAP[0], LAP[1]], 8, closed=False)
    out = out[:len(OUT) * 8 + 1]                        # as far as the lap's first point
    lap = _smooth(LAP, 8)
    lead = _smooth([LAP[6], LAP[7], LAP[8]] + list(BACK) + [STATION, OUT[1]], 8, closed=False)
    back = lead[2 * 8:len(lead) - 8]                    # from the lap's ninth point to the station
    trip = out[:-1] + lap + lap[:8 * 8] + back
    return trip, out + [lap[0]] + lap + [lap[0]], back


def _sleigh_rail(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The rail: a red girder on candy-cane pylons, a white strip of light
    down each side of it; the sleigh and its nine plywood reindeer are a rig
    that stands on it."""
    trip, rail, back = sleigh_path()
    for run in (rail, back):
        pts = _even(run, 5.0, closed=False)
        for k, (p, q) in enumerate(zip(pts, pts[1:])):
            _beam(b, p, q, 1.5, 0.9, RED if k % 2 else WHITE, up=-0.5)
            _beam(b, p, q, 1.7, 0.16, LIT, up=-1.02, material="neon")
    # the pylons
    for (x, z, y0) in ((41.8, 6.0, V), (36.8, -22.0, V), (9.0, -41.0, V), (-12.0, -41.0, V), (-37.6, -22.0, V),
                       (-43.0, 6.0, V), (33.0, 28.0, V), (-42.4, 40.0, V), (-34.4, 80.0, T), (-31.0, 126.0, T),
                       (-10.0, 138.6, T)):
        y = min((math.hypot(p[0] - x, p[2] - z), p[1]) for p in rail + back)[1] - 1.0
        _candy(b, x, z, y0, y, 2.0, GREEN if int(x) % 2 else RED)
        b.box([x, y0 + 0.6, z], [3.6, 1.2, 3.6], WHITE)
        b.box([x, y - 0.3, z], [3.0, 0.6, 3.0], GOLD, material="metal", collide=False)
    # the cradle on the roof
    for z in (100.0, 116.0):
        b.box([0.0, DTOP + 0.6, z], [6.0, 1.2, 2.0], STEEL_DARK, material="metal")
# =========================================================== the workshop
GAL = 25.0           # the Workshop's gallery
LINE_A = (-110.0, -58.0, 124.0)      # the conveyors: from x, to x, along z
LINE_B = (-112.0, -76.0, 104.0)
TOYS = (RED, GOLD, GREEN, SKYB, PINK, "#7a3ab8", "#ff8a3a")


def _conveyor(b: Area, x0: float, x1: float, z: float, y: float) -> None:
    """A belt at table height; what rides on it is a rig."""
    b.box([(x0 + x1) / 2.0, y + 1.4, z], [x1 - x0, 2.8, 3.4], "#4a5058", material="metal")
    b.box([(x0 + x1) / 2.0, y + 2.9, z], [x1 - x0 - 0.6, 0.2, 3.0], "#26222c")
    for sgn in (-1.0, 1.0):
        b.box([(x0 + x1) / 2.0, y + 3.05, z + sgn * 1.8], [x1 - x0 + 0.4, 0.7, 0.4], GOLD, material="metal")
        for k in range(int((x1 - x0) // 9.0)):
            b.box([x0 + 4.5 + k * 9.0, y + 1.3, z + sgn * 1.76], [0.5, 2.0, 0.14], [RED, WHITE][k % 2], collide=False)


def _machine(b: Area, x: float, z: float, y: float, colour: str, name: str, top: float = 9.4) -> None:
    """A machine that straddles the belt: toys go in one side and come out
    the other something else."""
    for sgn in (-1.0, 1.0):
        b.box([x, y + 3.0, z + sgn * 3.4], [8.0, 6.0, 2.4], colour)
        b.box([x, y + 0.5, z + sgn * 3.4], [8.6, 1.0, 3.0], "#2f343a", material="metal")
    b.box([x, y + 6.0 + (top - 6.0) / 2.0, z], [8.0, top - 6.0, 9.2], colour)
    b.box([x, y + top + 0.3, z], [8.8, 0.6, 10.0], GOLD, material="metal")
    _letters(b, x, y + top - 1.7, z - 4.6, name, 1.5, "z-")
    for k in range(4):
        b.box([x - 2.7 + k * 1.8, y + 2.4, z - 4.72], [1.0, 1.0, 0.24], [NEON_RED, NEON_GRN, GOLD, NEON_BLU][k],
              material="neon", collide=False)
    b.cyl([x + 2.4, y + top + 2.2, z + 1.6], [1.5, 3.2, 1.5], STEEL, material="metal")


def _workshop(b: Area, s: Surfaces, rng: random.Random) -> None:
    """Santa's Workshop: two belts of toys, the gallery the inspector walks
    round, a bear nobody could lift, twelve drummers on a shelf."""
    x0, x1, z0, z1 = WSH
    f, top = T + FLOOR, T + 20.0
    body = "#b02a30"
    doors = {"z-": [(-80.0, -68.0, T + 10.0)], "x+": [(119.0, 130.0, T + 10.0)], "x-": [(114.4, 123.6, T + 9.6)],
             "z+": [(-104.0, -92.0, T + 9.4)]}
    wins = {"z-": [(-121.0, -109.0, T + 4.0, T + 13.0), (-104.0, -90.0, T + 4.0, T + 13.0), (-62.0, -48.0, T + 4.0, T + 13.0)],
            "x+": [(90.0, 102.0, T + 4.0, T + 10.0)]}
    holed = [W2V]
    for r in carve(rect(x0 + 2.0, x1 - 2.0, z0 + 2.0, z1 - 2.0), holed):
        slab(b, r, f, FLOOR, "#c9a878", studs=True)
    building(b, WSH, T, 20.0, body, doors=doors, windows=wins, glass=True, roof=False, lights="")
    for side, spans in doors.items():
        for a, c, _h in spans:
            threshold(b, WSH, side, (a, c), y0=T)
    # boards and white trim outside
    for side, at, lo, hi in (("z-", z0, x0, x1), ("z+", z1, x0, x1), ("x-", x0, z0, z1), ("x+", x1, z0, z1)):
        gaps = [(a, c, h) for a, c, h in doors.get(side, ())] + [(a, c, h) for a, c, _s, h in wins.get(side, ())]
        _clad(b, side, at, lo + 1.0, hi - 1.0, T + 1.2, top - 1.6, body, "yule_planks", gaps, 13.0)
        for a, c, h in gaps:
            for u in (a - 0.6, c + 0.6):
                y0 = T if (a, c, h) in doors.get(side, ()) else T + 3.0
                along_x, out = _facing(side)
                p = [u, (y0 + h) / 2.0, at + out * 0.4] if along_x else [at + out * 0.4, (y0 + h) / 2.0, u]
                b.box(p, [1.2, h - y0, 0.8] if along_x else [0.8, h - y0, 1.2], WHITE)
            along_x, out = _facing(side)
            p = [(a + c) / 2.0, h + 0.7, at + out * 0.5] if along_x else [at + out * 0.5, h + 0.7, (a + c) / 2.0]
            b.box(p, [c - a + 3.0, 1.4, 1.0] if along_x else [1.0, 1.4, c - a + 3.0], WHITE)
            p[1] += 0.9
            b.box(p, [c - a + 3.6, 0.4, 1.6] if along_x else [1.6, 0.4, c - a + 3.6], SNOW)
        _band_side(b, side, at, lo + 0.4, hi - 0.4, top - 1.6, 1.6, WHITE, 0.7, [])
    _posts(b, WSH, T, top, WHITE, 2.2, 0.4)
    ridge = _gable(b, WSH, top, "#1c6a44", "x", tiers=6, rise=1.7, over=1.2)
    for (cx, cz) in ((-112.0, 100.0), (-60.0, 126.0)):
        _wrap(b.box([cx, ridge - 4.0, cz], [5.0, 13.0, 5.0], WHITE, decal="yule_kerb_x"))
        b.box([cx, ridge + 2.9, cz], [6.2, 1.0, 6.2], SNOW)
    # the board over the door: how long there is to go (the figures are a rig)
    b.box([-74.0, T + 15.6, z0 - 0.9], [30.0, 7.8, 1.4], "#14102a")
    for y in (T + 11.9, T + 19.3):
        b.box([-74.0, y, z0 - 1.1], [31.0, 0.6, 2.0], GOLD, material="metal")
    _letters(b, -74.0, T + 17.9, z0 - 1.6, "DAYS TILL CHRISTMAS", 1.8, "z-")
    # ---- the belts and what stands over them
    _conveyor(b, *LINE_A, f)
    _conveyor(b, *LINE_B, f)
    for (x, c, name) in ((-100.0, "#2a8a8a", "PRESS"), (-84.0, "#7a3ab8", "PAINT"), (-68.0, "#1f9a4a", "WRAP")):
        _machine(b, x, LINE_A[2], f, c, name)
    for (x, c) in ((-103.0, RED), (-88.0, GOLD)):       # the arms on them are rigs
        b.box([x, f + 1.2, 110.0], [4.0, 2.4, 4.0], c)
        b.cyl([x, f + 2.9, 110.0], [3.0, 1.0, 3.0], STEEL_DARK, material="metal")
    for (x, c) in ((-100.0, SKYB), (-84.0, PINK), (-68.0, GOLD)):       # hoppers from the roof
        b.box([x, top - 2.6, LINE_A[2]], [7.0, 5.2, 7.0], c)
        b.box([x, top - 6.0, LINE_A[2]], [4.6, 1.8, 4.6], c)
        b.box([x, top - 8.2, LINE_A[2]], [2.2, 3.0, 2.2], STEEL, material="metal", collide=False)
    # crates of bricks, a heap of them, the bear
    for (x, z, c, n) in ((-119.0, 104.0, RED, 2), (-119.6, 98.6, GOLD, 1), (-84.0, 95.4, SKYB, 1), (-61.0, 88.6, GREEN, 1),
                         (-70.0, 113.6, PINK, 1)):
        for k in range(n):
            b.box([x, f + 2.0 + 4.0 * k, z], [4.6, 4.0, 4.6], c, studs=True)
    _teddy(b, -49.0, f, 91.6, 1.0)
    # rails round the stairwell down to the vault
    _rail(b, "z", W2V[0] - 0.35, W2V[2], W2V[3], f, GREEN)
    _rail(b, "z", W2V[1] + 0.35, W2V[2], W2V[3], f, GREEN)
    _rail(b, "x", W2V[2] - 0.35, W2V[0], W2V[1], f, GREEN)
    # ---- the gallery, its two stairs, the inspector's desk
    deck = "#8a5a3a"
    slab(b, rect(-124.0, -114.0, 86.0, 142.0), GAL, 1.0, deck, studs=True)
    slab(b, rect(-114.0, -72.0, 132.0, 142.0), GAL, 1.0, deck, studs=True)
    flight(b, "x", -92.0, -114.0, 86.0, 93.4, f, GAL, RED_DK, fill=f, rise=1.4)
    flight(b, "x", -50.0, -72.0, 135.0, 142.0, f, GAL, RED_DK, fill=f, rise=1.4)
    _stair_sides(b, -92.0, -114.0, f, GAL, 8, (93.05,), GREEN, 2.6)
    _stair_sides(b, -50.0, -72.0, f, GAL, 8, (135.35,), GREEN, 2.6)
    _rail(b, "z", -114.35, 93.6, 132.0, GAL, WHITE)
    _rail(b, "x", 132.35, -114.0, -72.4, GAL, WHITE)
    _rail(b, "z", -72.35, 132.6, 135.0, GAL, WHITE)
    for (x, z) in ((-114.6, 108.0), (-114.6, 124.0), (-100.0, 132.6), (-86.0, 132.6), (-73.0, 132.6)):
        b.box([x, (f + GAL - 1.0) / 2.0, z], [1.2, GAL - 1.0 - f, 1.2], WHITE)
    b.box([-122.2, GAL + 1.6, 139.8], [2.8, 3.2, 3.6], WOOD)
    b.box([-122.2, GAL + 3.4, 139.8], [3.4, 0.4, 4.2], WOOD_DARK)
    supply_ammo(b, -96.0, GAL, 139.8, "z-")
    supply_ammo(b, -120.4, f, 128.6, "x+")
    supply_med(b, -121.0, f, 136.0, "x+")
    # the drummers' shelf (day twelve; the drummers are a rig), and tools under it
    b.box([-45.4, f + 12.0, 104.0], [2.8, 0.5, 32.0], WOOD_LIGHT)
    for z in (90.0, 104.0, 118.0):
        b.box([-44.8, f + 11.0, z], [1.4, 1.6, 0.6], WOOD_DARK)
    _day(b, 12, -44.35, f + 10.3, 97.0, "x-")
    for z in (-1.0, 1.0):
        strip_light(b, -84.0, 114.0 + z * 14.0, top, 60.0, "x", LIT)
    for (u, y, dec) in ((-85.0, T + 13.4, "yule_eotm"), (-74.0, T + 13.4, "yule_poster_heat"), (-55.0, T + 15.4, "yule_poster_snow")):
        _panel(b, "z+", 86.0, u - 3.6, u + 3.6, y - 2.4, y + 4.4, WOOD, dec, 0.2)
    for k in range(4):
        _panel(b, "z-", z1 - 2.0, -112.4 + 10.0 * k + (11.4 if k > 0 else 0.0), -103.6 + 10.0 * k + (11.4 if k > 0 else 0.0) - (1.4 if k == 0 else 0.0),
               f + 1.4, f + 8.6, "#d8b27a", "yule_tools", 0.2)
    for k in range(3):
        _panel(b, "x+", x0 + 2.0, 95.0 + 6.4 * k, 101.0 + 6.4 * k, f + 2.0, f + 8.4, "#d8b27a", "yule_tools", 0.2)
    s.reserve(WSH)


def _teddy(b: Area, x: float, y: float, z: float, s: float, fur: str = "#c08a4a", light: str = "#e6c08a") -> None:
    """A bear, sat down, and still twice as tall as you."""
    b.box([x, y + 3.6 * s, z], [6.0 * s, 7.2 * s, 5.0 * s], fur, studs=True)
    b.box([x, y + 3.4 * s, z + 2.56 * s], [3.8 * s, 4.6 * s, 0.2], light, collide=False)
    b.box([x, y + 9.4 * s, z + 0.4 * s], [5.6 * s, 4.6 * s, 4.6 * s], fur)
    b.box([x, y + 8.6 * s, z + 3.0 * s], [2.6 * s, 2.0 * s, 1.0 * s], light)
    b.box([x, y + 9.2 * s, z + 3.56 * s], [1.0 * s, 0.7 * s, 0.2], "#2a1a14", collide=False)
    for sgn in (-1.0, 1.0):
        b.box([x + sgn * 1.4 * s, y + 10.3 * s, z + 2.76 * s], [0.7 * s, 0.9 * s, 0.16], "#2a1a14", collide=False)
        b.box([x + sgn * 2.4 * s, y + 12.2 * s, z + 0.2 * s], [1.8 * s, 1.8 * s, 1.2 * s], fur)
        b.box([x + sgn * 2.2 * s, y + 1.2 * s, z + 4.0 * s], [2.4 * s, 2.4 * s, 4.2 * s], fur)
        b.box([x + sgn * 2.2 * s, y + 1.3 * s, z + 6.16 * s], [1.5 * s, 1.5 * s, 0.16], light, collide=False)
        b.box([x + sgn * 3.7 * s, y + 4.6 * s, z + 1.2 * s], [1.6 * s, 4.4 * s, 2.0 * s], fur)
    b.box([x, y + 6.9 * s, z + 2.8 * s], [3.4 * s, 1.0 * s, 0.7 * s], RED)


# ============================================================== the vault
def _vault(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The toy vault, inside the terrace: this is where the batteries went.
    Stairs up into the Workshop, stairs down to the utilidor."""
    x0, x1, z0, z1 = VAULT
    c = T - 1.0
    flight(b, "z", W2V[2], W2V[3], W2V[0], W2V[1], V, T + FLOOR, WOOD_DARK, fill=V, rise=1.49)
    _rail(b, "z", ST_VAULT[0] - 0.35, ST_VAULT[2] + 0.2, ST_VAULT[3] - 0.2, V, GOLD)
    _rail(b, "z", ST_VAULT[1] + 0.35, ST_VAULT[2] + 0.2, ST_VAULT[3] - 0.2, V, GOLD)
    # the door: a steel ring round the way in, the leaf swung back inside
    f = 66.0
    for (u, w) in ((-34.4, 1.4), (-22.6, 1.4)):
        b.box([u, (V + 11.4) / 2.0, f - 0.45], [w, 11.4 - V, 0.9], STEEL, material="metal")
    b.cyl([-20.9, V + 4.6, 77.4], [8.8, 1.5, 8.8], "#aab4c2", r=[0.0, 0.0, math.pi / 2.0], material="metal", collide=False)
    b.cyl([-21.8, V + 4.6, 77.4], [6.2, 0.5, 6.2], GOLD, r=[0.0, 0.0, math.pi / 2.0], material="metal", collide=False)
    b.box([-20.9, V + 4.6, 77.4], [1.6, 9.0, 8.8], STEEL, alpha=0.0)
    for k in range(3):
        b.box([-22.2, V + 4.6, 77.4], [0.4, 0.5, 6.4], RED, r=[0.24 + k * math.pi / 3.0, 0.0, 0.0], collide=False)
    # every wall of it deposit boxes
    for (sd, at, lo, hi, gp) in (("x+", x0, z0 + 0.4, z1 - 0.4, []), ("x-", x1, z0 + 12.4, z1 - 0.4, []), ("z-", z1, x0 + 0.6, x1 - 0.6, []),
                                 ("z+", z0, x0 + 0.6, VDOOR[0] - 1.4, [])):
        _clad(b, sd, at, lo, hi, V + 0.3, c - 0.3, "#5a6470", "yule_boxes", gp, 9.0, 0.18)
    # batteries, stacked like bullion
    for k, (x, z, y) in enumerate(((-22.4, 87.4, 0.0), (-22.4, 90.8, 0.0), (-22.4, 94.2, 0.0), (-25.8, 90.8, 0.0),
                                   (-25.8, 94.2, 0.0), (-22.4, 115.4, 0.0), (-25.8, 115.4, 0.0), (-29.2, 115.4, 0.0),
                                   (-61.8, 72.6, 0.0), (-58.4, 72.6, 0.0), (-61.8, 76.0, 0.0), (-48.6, 115.6, 0.0))):
        col = (GOLD, "#d8742a", GREEN)[k % 3]
        b.cyl([x, V + y + 2.6, z], [3.2, 5.2, 3.2], "#26222c")
        b.cyl([x, V + y + 4.3, z], [3.28, 1.7, 3.28], col, material="metal", collide=False)
        b.cyl([x, V + y + 5.4, z], [1.2, 0.5, 1.2], "#d8dde4", material="metal", collide=False)
    wall_sign(b, -34.0, V + 6.8, 117.65, 15.0, 2.0, sign_decal("BATTERIES (NOT INCLUDED)", "#26222c", GOLD, 7.5), "z-", "#26222c")
    _shelf(b, -62.6, V, 84.6, 14.0, "z", TOYS, 6, 2)
    _shelf(b, -48.0, V, 71.4, 9.0, "x", TOYS, 5, 2)
    for (x, z, ln, ax) in ((-28.0, 80.0, 14.0, "z"), (-37.0, 107.0, 24.0, "x"), (-55.0, 80.0, 14.0, "z")):
        strip_light(b, x, z, c, ln, ax, LIT)
    supply_ammo(b, -39.0, V, 114.6, "z-")
    b.box([-24.0, V + 1.4, 104.0], [4.4, 2.8, 5.0], RED, studs=True)
    b.box([-24.0, V + 3.3, 104.0], [3.4, 1.0, 3.4], GREEN, studs=True)


# ========================================================= the post office
PTOP = 28.6          # its roof: where the high route starts


def _post(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The Letters Post Office: a hall of counters, a wall of pigeonholes
    that nobody has emptied since 1987, a chute for the ones that cannot be
    answered, and an advent calendar across its whole front."""
    x0, x1, z0, z1 = PST
    f, top = T + FLOOR, PTOP - 1.2
    body = "#efe3c8"
    doors = {"z-": [(62.0, 74.0, T + 9.6)], "x-": [(110.0, 121.0, T + 9.6)], "x+": [(98.0, 108.0, T + 9.6)]}
    wins = {"z-": [(41.0, 55.0, T + 3.6, T + 9.4)], "x-": [(90.0, 103.0, T + 3.6, T + 9.4)],
            "x+": [(114.0, 128.0, T + 3.6, T + 9.4)], "z+": [(80.0, 104.0, T + 3.6, T + 9.4)]}
    for r in carve(rect(x0 + 2.0, x1 - 2.0, z0 + 2.0, z1 - 2.0), [L2P, CHUTE]):
        slab(b, r, f, FLOOR, "#9ab0c4", studs=True)
    building(b, PST, T, top - T, body, doors=doors, windows=wins, glass=True, roof=False, lights="")
    for side, spans in doors.items():
        for a, c, _h in spans:
            threshold(b, PST, side, (a, c), y0=T)
    for side, at, lo, hi in (("z-", z0, x0, x1), ("z+", z1, x0, x1), ("x-", x0, z0, z1), ("x+", x1, z0, z1)):
        spans = [(a - 1.2, c + 1.2) for a, c, _h in doors.get(side, ())]
        _band_side(b, side, at, lo + 0.4, hi - 0.4, T + 1.2, 1.5, RED, 0.5, spans)
        _band_side(b, side, at, lo + 0.4, hi - 0.4, T + 10.9, 1.5, "#2450b0", 0.5, [])
        for a, c, h in doors.get(side, ()):
            for u in (a - 0.6, c + 0.6):
                along_x, out = _facing(side)
                p = [u, (T + h) / 2.0, at + out * 0.5] if along_x else [at + out * 0.5, (T + h) / 2.0, u]
                b.box(p, [1.2, h - T, 1.0] if along_x else [1.0, h - T, 1.2], "#2450b0")
    _posts(b, PST, T, top, RED, 2.2, 0.4)
    b.box([61.0, T + 11.7, z0 - 0.5], [36.0, 2.8, 1.0], RED_DK)
    _letters(b, 61.0, T + 11.7, z0 - 1.0, "NORTH POLE LETTERS", 2.2, "z-")
    # ---- the advent calendar: twenty-four doors (they open: a rig)
    b.box([94.0, T + 7.0, z0 - 0.45], [28.0, 12.0, 0.9], "#14102a")
    for (u, y, w, h) in ((94.0, T + 13.2, 29.6, 0.8), (94.0, T + 0.9, 29.6, 0.8), (79.8, T + 7.0, 0.8, 11.6), (108.2, T + 7.0, 0.8, 11.6)):
        b.box([u, y, z0 - 0.6], [w, h, 1.4], GOLD, material="metal")
    for r in range(4):
        for k in range(6):
            b.box([82.6 + k * 4.56, T + 2.75 + r * 2.85, z0 - 0.95], [3.7, 2.35, 0.14],
                  ["#7a1a2a", "#14663a", "#2a3a8a", "#8a5a1a"][(k + r) % 4], collide=False)
    # ---- the hall: writing desks, the counter, the grilles
    for x in (41.4, 47.0):
        b.box([x + 1.0, f + 1.6, 87.6], [4.0, 3.2, 2.6], WOOD)
        b.box([x + 1.0, f + 3.4, 87.6], [4.6, 0.4, 3.0], WOOD_DARK)
    for (a, c) in ((78.0, 92.0), (96.0, 107.8)):
        b.box([(a + c) / 2.0, f + 1.7, 97.0], [c - a, 3.4, 2.4], "#2450b0")
        b.box([(a + c) / 2.0, f + 3.6, 97.0], [c - a, 0.4, 3.2], WHITE)
        for k in range(int((c - a) // 3.4) + 1):
            b.box([a + 0.3 + k * 3.4, f + 5.6, 97.0], [0.3, 3.6, 0.3], GOLD, material="metal")
        b.box([(a + c) / 2.0, f + 7.7, 97.0], [c - a, 0.8, 1.0], WHITE)
    wall_sign(b, 85.0, f + 9.1, 96.4, 13.0, 1.7, sign_decal("WINDOW 1: WISHES", RED, WHITE, 7.6), "z-", RED)
    wall_sign(b, 101.6, f + 9.1, 96.4, 11.0, 1.7, sign_decal("WINDOW 2: COAL", "#26222c", WHITE, 6.4), "z-", "#26222c")
    # ---- behind it: the pigeonholes, the tables, the sacks
    b.box([76.0, f + 4.6, 115.0], [2.4, 9.2, 24.0], WOOD_DARK)
    for sd, at in (("x-", 74.8), ("x+", 77.2)):
        for k in range(3):
            _panel(b, sd, at, 103.2 + k * 8.0, 110.8 + k * 8.0, f + 0.8, f + 8.6, WOOD, "yule_pigeon", 0.14)
    for k in range(3):
        _panel(b, "z-", 132.0, 84.0 + k * 8.0, 91.6 + k * 8.0, f + 9.8, f + 12.6, "#f6eedc", "yule_letters", 0.14)
    for (x, z) in ((86.0, 108.0), (98.0, 114.0), (86.0, 121.0)):
        b.box([x, f + 1.4, z], [9.0, 2.8, 4.4], WOOD_LIGHT)
        b.box([x, f + 3.1, z], [7.6, 0.7, 3.4], WHITE, decal="")
        _floor_print(b, x, f + 3.48, z, 7.4, 3.2, "yule_letters")
    for (x, z) in ((104.0, 128.6), (100.4, 129.4), (105.0, 124.8), (45.0, 129.0), (41.4, 128.0)):
        b.box([x, f + 1.7, z], [3.4, 3.4, 3.0], "#d8c8a4", decal="xm_mailsack", studs=True)
        b.box([x, f + 3.7, z], [2.0, 0.7, 1.8], "#c4b28a")
    b.box([57.6, f + 5.4, 131.5], [9.6, 10.0, 0.6], WOOD_DARK)
    _panel(b, "z-", 131.2, 53.4, 61.8, f + 1.0, f + 9.8, "#f8efd6", "yule_naughty", 0.16)
    _panel(b, "x+", 38.0, 104.4, 109.4, f + 2.0, f + 9.0, WHITE, "yule_map", 0.16)
    # the well down to the dead letters, and the chute
    _rail(b, "z", L2P[0] - 0.35, L2P[2], L2P[3], f, "#2450b0")
    _rail(b, "z", L2P[1] + 0.35, L2P[2], L2P[3], f, "#2450b0")
    _rail(b, "x", L2P[2] - 0.35, L2P[0], L2P[1], f, "#2450b0")
    for (px, pz, sx, sz) in ((CHUTE[0] - 0.5, 104.0, 1.0, 10.0), (CHUTE[1] + 0.5, 104.0, 1.0, 10.0),
                             (44.0, CHUTE[3] + 0.5, 8.0, 1.0)):
        b.box([px, f + 0.7, pz], [sx, 1.4, sz], "#f2b01e")
    wall_sign(b, 44.0, f + 6.0, 109.4, 9.0, 1.7, sign_decal("UNANSWERABLE", "#26222c", "#ff9a3a", 5.3), "z-", "#26222c")
    for sx in (-3.9, 3.9):
        b.box([44.0 + sx, f + 3.4, 109.6], [0.5, 6.8, 0.5], STEEL_DARK)
    for (x, z, ln) in ((60.0, 90.0, 34.0), (92.0, 104.0, 26.0), (92.0, 124.0, 26.0), (50.0, 124.0, 18.0)):
        strip_light(b, x, z, top, ln, "x", LIT)
    supply_ammo(b, 70.0, f, 129.4, "z-")
    supply_med(b, 105.6, f, 88.0, "x-")
    # ---- up the outside to the roof
    plate(b, [(x0, x1, z0, z1)], PTOP, 1.2, SNOW, studs=True)
    flight(b, "x", 44.0, 68.0, 134.6, 142.2, T, PTOP, STONE_DK, fill=T, rise=1.47)
    _stair_sides(b, 44.0, 68.0, T, PTOP, 10, (141.85,), "#2450b0", 2.8)
    slab(b, rect(68.0, 77.0, 134.0, 142.2), PTOP, 1.2, STONE_DK, studs=True)
    b.box([76.0, (T + PTOP - 1.2) / 2.0, 141.2], [1.6, PTOP - 1.2 - T, 1.6], WHITE)
    _rail(b, "x", 141.85, 68.2, 76.8, PTOP, "#2450b0")
    _rail(b, "z", 76.65, 134.4, 141.4, PTOP, "#2450b0")
    room_walls(b, PST, 1.0, PTOP, PTOP + 2.8, RED, doors={"z+": [(68.0, 77.0, PTOP + 9.0)], "x+": [(104.0, 114.0, PTOP + 9.0)]})
    for (a, c) in ((x0 - 0.2, 68.0), (77.0, x1 + 0.2)):
        b.box([(a + c) / 2.0, PTOP + 3.0, z1 - 0.5], [c - a, 0.4, 1.6], SNOW)
    b.box([(x0 + x1) / 2.0, PTOP + 3.0, z0 + 0.5], [x1 - x0 + 0.4, 0.4, 1.6], SNOW)
    b.box([x0 + 0.5, PTOP + 3.0, (z0 + z1) / 2.0], [1.6, 0.4, z1 - z0 - 2.6], SNOW)
    for (a, c) in ((z0 + 1.4, 104.0), (114.0, z1 - 1.4)):
        b.box([x1 - 0.5, PTOP + 3.0, (a + c) / 2.0], [1.6, 0.4, c - a], SNOW)
    # a letterbox for somebody very large, the works for the tubes, a skylight
    b.box([48.0, PTOP + 6.0, 96.0], [8.0, 12.0, 8.0], RED)
    b.box([48.0, PTOP + 12.5, 96.0], [9.0, 1.0, 9.0], RED_DK)
    b.box([48.0, PTOP + 13.4, 96.0], [6.4, 0.8, 6.4], SNOW)
    b.box([48.0, PTOP + 9.4, 91.86], [6.0, 0.9, 0.3], "#1a1016", collide=False)
    wall_sign(b, 48.0, PTOP + 6.4, 91.65, 6.0, 3.0, sign_decal("TO: SANTA (ONLY)", WHITE, RED, 2.0), "z-", WHITE)
    for (x, z) in ((92.0, 96.0), (92.0, 122.0)):
        b.box([x, PTOP + 1.0, z], [14.0, 2.0, 7.0], WHITE)
        b.box([x, PTOP + 2.06, z], [12.6, 0.2, 5.8], LIT, material="neon", collide=False)
    b.box([60.0, PTOP + 1.8, 126.0], [7.0, 3.6, 5.0], STEEL, material="metal")
    supply_ammo(b, 84.0, PTOP, 108.0, "x-")
    barrel_spot(b, 104.0, PTOP, 90.0)
    # ---- four calling birds: a row of telephones out in front
    for k in range(4):
        x = 43.0 + k * 6.4
        slab(b, rect(x - 2.2, x + 2.2, 77.0, 81.4), T + 0.5, 0.5, STONE_DK)
        for (dx, dz) in ((-1.9, 77.3), (1.9, 77.3), (-1.9, 81.1), (1.9, 81.1)):
            b.box([x + dx, T + 4.7, dz], [0.5, 8.4, 0.5], RED)
        for sgn in (-1.0, 1.0):
            b.box([x + sgn * 1.95, T + 4.7, 79.2], [0.2, 8.0, 3.4], SKYB, material="glass", alpha=0.2)
        b.box([x, T + 4.7, 81.1], [3.4, 8.0, 0.2], RED_DK)
        slab(b, rect(x - 2.4, x + 2.4, 76.8, 81.6), T + 9.7, 0.8, RED)
        slab(b, rect(x - 1.8, x + 1.8, 77.4, 81.0), T + 10.3, 0.6, SNOW)
        b.box([x, T + 5.0, 80.7], [1.6, 2.4, 0.6], "#26222c")
        b.box([x, T + 3.3, 80.4], [2.8, 0.3, 1.2], STEEL, material="metal")
    _day(b, 4, 36.6, T + 6.0, 80.0, "z-")
    b.cyl([36.6, T + 2.6, 80.2], [0.7, 5.2, 0.7], WHITE)
    s.reserve(PST)


def _dead(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The dead letters: every letter there was no answer to, in drifts."""
    x0, x1, z0, z1 = LETT
    c = T - 1.0
    flight(b, "z", L2P[2], L2P[3], L2P[0], L2P[1], V, T + FLOOR, WOOD_DARK, fill=V, rise=1.49)
    # the drift under the chute, up to where you land in it
    for k, (g, h) in enumerate(((7.0, 1.3), (4.6, 2.6), (2.2, 3.9))):
        r = rect(CHUTE[0] - g + 2.0, CHUTE[1] + g - 3.0 + (1.0 if g > 6 else 0.0), CHUTE[2] - g, CHUTE[3] + g - 1.0)
        r = (r[0], min(r[1], 53.0), r[2], min(r[3], 117.0))
        part = slab(b, r, V + h, 1.3, ["#e8dcc4", "#f4ead4", "#fff8e8"][k], decal="yule_letters")
        _wrap(part)
    for (x, z, w, d, h) in ((24.0, 112.0, 8.0, 10.0, 2.0), (23.4, 113.0, 5.0, 6.0, 3.6), (60.6, 76.0, 6.0, 9.0, 1.8)):
        _wrap(b.box([x, V + h / 2.0, z], [w, h, d], "#f4ead4", decal="yule_letters"))
    # papered with the ones that came in crayon
    for (sd, at, lo, hi) in (("x-", x1, z0 + 0.6, z1 - 0.6), ("z-", z1, x0 + 0.6, x1 - 0.6), ("z+", z0, LDOOR[1] + 1.4, x1 - 0.6)):
        _clad(b, sd, at, lo, hi, V + 0.3, c - 0.3, "#d8c8b0", "yule_letters", (), 10.0, 0.16)
    # shelves by reason, the machine that answers them
    for k, name in enumerate(("JUST SOCKS", "JUST SOCKS", "JUST SOCKS")):
        z = 78.0 + k * 9.6
        b.box([21.4, V + 3.6, z], [2.4, 7.2, 8.0], WOOD_DARK)
        _panel(b, "x+", 22.6, z - 3.7, z + 3.7, V + 0.6, V + 5.8, WOOD, "yule_pigeon", 0.14)
        wall_sign(b, 23.0, V + 6.6, z, 6.4, 1.2, sign_decal(name, GREEN_DK, WHITE, 5.3), "x+", GREEN_DK)
    b.box([44.0, V + 1.5, 80.0], [10.0, 3.0, 4.0], "#4a5058", material="metal")
    b.box([44.0, V + 4.0, 81.0], [6.0, 2.0, 2.0], "#4a5058", material="metal")
    _panel(b, "z-", 80.0, 41.4, 46.6, V + 3.1, V + 4.9, "#4a5058", "yule_panel", 0.12)
    wall_sign(b, 44.0, V + 6.4, 80.3, 9.0, 1.5, sign_decal("DEAR _____, NO.", WHITE, RED, 6.0), "z-", WHITE)
    for (x, z, ln, ax) in ((30.0, 84.0, 20.0, "z"), (48.0, 74.0, 20.0, "x"), (33.0, 113.0, 14.0, "x")):
        strip_light(b, x, z, c, ln, ax, LIT)
    supply_med(b, 60.6, V, 88.0, "x-")
    barrel_spot(b, 30.0, V, 90.0)
# ========================================================== the dry slope
SLOPE = [(150.0 + 16.0 * k, 166.0 + 16.0 * k if k < 5 else 262.0, 18.0 + 4.0 * k) for k in range(6)]
TUN = rect(-70.0, 70.0, 185.0, 199.0)       # the tunnel through the hill, at ground level
STORE = rect(-22.0, 22.0, 199.0, 217.0)     # the snow store beside it
SUMMIT = 38.0
HUT = rect(-15.0, 15.0, 240.0, 258.0)
LIFT_X = -32.0


def _slope(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The dry slope: six terraces of polyester up to the Summit Hut, stairs
    up either side, a chairlift, lanes for the rubber rings; and the tunnel
    under it all where the snow is kept."""
    lo_top = 12.0
    under = [TUN, STORE]
    white = (SNOW, SNOW_SH)
    for k, (za, zb, top) in enumerate(SLOPE):
        prev = SLOPE[k - 1][2] if k else T
        stairs = [rect(sgn * 58.0, sgn * 47.0, za, za + 7.2) for sgn in (-1.0, 1.0)]
        area = rect(-60.0, 60.0, za, zb)
        for r in carve(area, under):
            slab(b, r, lo_top, lo_top, "#8d86a8")
        for r in carve(area, stairs):
            slab(b, r, top - 0.8, top - 0.8 - lo_top, "#a9a3c6")
            slab(b, r, top, 0.8, white[k % 2], studs=True)
        for sgn, st in zip((-1.0, 1.0), stairs):
            flight(b, "z", za, za + 7.2, st[0], st[1], prev, top, "#b9aecb", fill=lo_top, rise=1.34)
            for u in (st[0] - 0.4, st[1] + 0.4):
                b.box([u, top + 1.2, za + 3.6], [0.8, 2.4, 7.2], RED if u == st[0] - 0.4 else WHITE)
        # the flanks: two big steps down to the grass
        for sgn in (-1.0, 1.0):
            for (a, c, f) in ((60.0, 70.0, 0.62), (70.0, 80.0, 0.30)):
                hh = round(top * f)
                for r in carve(rect(sgn * a, sgn * c, za, zb), [rect(-80.0, 80.0, TUN[2], TUN[3])]):
                    slab(b, r, hh, hh, white[(k + (0 if a < 65.0 else 1)) % 2], studs=True)
                cut = (max(za, TUN[2]), min(zb, TUN[3]))
                if cut[1] > cut[0] and a < 65.0:
                    slab(b, (*sorted((sgn * a, sgn * c)), cut[0], cut[1]), hh, hh - lo_top, white[k % 2], studs=True)
    for (a, c, hh) in ((262.0, 270.0, 25.0), (270.0, 276.0, 12.0)):
        slab(b, rect(-70.0, 70.0, a, c), hh, hh, SNOW_SH if a < 265.0 else SNOW, studs=True)
    s.reserve(rect(-80.0, 80.0, 150.0, 276.0))
    # the lip of every terrace, hung with wadding; the lanes' kerbs
    for k, (za, zb, top) in enumerate(SLOPE):
        _drips(b, "z-", za, -46.0, 46.0, top, rng, SNOW, 7.2, 2.6)
        if k < 5:
            for x in (-14.0, -4.8, 4.8, 14.0):
                _wrap(b.box([x, top + 0.45, (za + zb) / 2.0 + 0.6], [0.9, 0.9, 14.6], WHITE, decal="yule_kerb"))
    # slalom flags, the snow machines (they cough: a rig), stacks of rings
    for k, (x, z) in enumerate(((22.0, 174.0), (34.0, 190.0), (22.0, 206.0), (34.0, 222.0))):
        top = SLOPE[k + 1][2]
        for dx in (0.0, 5.6):
            b.cyl([x + dx, top + 3.0, z], [0.5, 6.0, 0.5], WHITE)
        b.box([x + 2.8, top + 5.0, z], [5.2, 1.8, 0.2], [RED, "#2450b0"][k % 2])
    for (x, k) in SNOWGUNS:
        za, zb, top = SLOPE[k]
        z = za + 11.6
        b.box([x, top + 1.0, z], [4.4, 2.0, 4.4], GOLD)
        b.cyl([x, top + 3.4, z], [1.2, 3.0, 1.2], STEEL_DARK, material="metal")
        b.box([x, top + 6.0, z], [3.4, 3.4, 4.6], "#2450b0")
    for (x, z, k, n) in ((9.4, 163.4, 0, 3), (-9.4, 163.4, 0, 2), (9.4, 234.0, 5, 4)):
        for j in range(n):
            b.cyl([x, SLOPE[k][2] + 0.6 + 1.2 * j, z], [4.6, 1.2, 4.6], TOYS[(j + k) % 7])
            b.cyl([x, SLOPE[k][2] + 1.21 + 1.2 * j, z], [2.0, 0.04, 2.0], "#1b1626", collide=False)
    # the trampolines at the foot of it (day ten: the lords are a rig)
    for k in range(10):
        x = -40.5 + 9.0 * k
        if abs(x) < 47.0:
            b.cyl([x, 18.0 + 0.5, 158.4], [5.4, 1.0, 5.4], [RED, GREEN][k % 2])
            b.cyl([x, 18.0 + 1.03, 158.4], [4.4, 0.08, 4.4], "#1b1626", collide=False)
    b.cyl([46.0, 18.0 + 2.0, 163.6], [0.7, 4.0, 0.7], WHITE)
    _day(b, 10, 46.0, 22.6, 163.3, "z-")
    # ---- the chairlift: a bullwheel at each end, two pylons between (its chairs are a rig)
    for (z, y0, h) in ((160.0, 18.0, 12.0), (190.0, 26.0, 13.0), (220.0, 34.0, 12.0), (246.0, SUMMIT, 13.0)):
        b.box([LIFT_X, y0 + 0.6, z], [4.0, 1.2, 4.0], STEEL_DARK)
        b.cyl([LIFT_X, y0 + h / 2.0, z], [1.7, h, 1.7], GREEN)
        b.box([LIFT_X, y0 + h - 0.4, z], [11.0, 0.8, 1.2], GREEN_DK)
    # ---- the Summit Hut
    x0, x1, z0, z1 = HUT
    g = SUMMIT + FLOOR
    doors = {"z-": [(-5.0, 5.0, SUMMIT + 9.6)], "x+": [(246.0, 254.0, SUMMIT + 9.0)], "x-": [(246.0, 254.0, SUMMIT + 9.0)]}
    building(b, HUT, SUMMIT, 13.0, "#8a5530", doors=doors, roof=False, lights="", floor_colour="#b98a5a", glass=True,
             windows={"z+": [(-10.0, 10.0, SUMMIT + 3.4, SUMMIT + 9.4)]})
    for side, spans in doors.items():
        for a, c, _h in spans:
            threshold(b, HUT, side, (a, c), y0=SUMMIT)
    for y in (2.0, 5.2, 8.4, 11.6):           # logs
        for side, at, lo, hi in (("z-", z0, x0, x1), ("x-", x0, z0, z1), ("x+", x1, z0, z1)):
            gap = [(a - 0.2, c + 0.2) for a, c, h in doors[side] if SUMMIT + y < h]
            _band_side(b, side, at, lo + 0.2, hi - 0.2, SUMMIT + y, 1.5, "#74441f", 0.4, gap)
    _gable(b, HUT, SUMMIT + 13.0, RED_DK, "x", tiers=4, rise=1.5, over=2.0)
    for (u, k) in ((-10.4, 0), (10.4, 1)):
        _window(b, "z-", z0 - 0.4, u, SUMMIT + 6.0, 4.6, 4.8, ["yule_win_tree", "yule_win_elf"][k], WHITE, GREEN)
    b.box([0.0, SUMMIT + 11.6, z0 - 1.0], [17.0, 2.6, 0.8], GREEN_DK)
    _letters(b, 0.0, SUMMIT + 11.6, z0 - 1.4, "SUMMIT HUT", 1.9, "z-")
    b.box([-10.6, g + 1.7, 254.4], [6.0, 3.4, 2.6], WOOD)
    b.box([-10.6, g + 3.6, 254.4], [6.6, 0.4, 3.2], WHITE)
    b.box([10.8, g + 4.0, 255.6], [4.0, 8.0, 1.6], BRICK)
    b.box([10.8, g + 1.7, 254.7], [2.6, 2.6, 0.2], "#ff8a3a", material="neon", collide=False)
    for x in (-11.0, 11.0):
        _table(b, x, 243.6, g, 4.0, 3.0, 2.8, WOOD_LIGHT, WOOD_DARK)
    strip_light(b, 0.0, 249.0, SUMMIT + 13.0, 20.0, "x", LIT)
    b.box([10.8, SUMMIT + 17.4, 254.6], [3.6, 9.0, 3.2], BRICK)
    b.box([10.8, SUMMIT + 22.1, 254.6], [4.6, 0.7, 4.2], SNOW)
    supply_ammo(b, 0.0, g, 254.2, "z-")
    supply_med(b, 24.0, SUMMIT, 256.0, "z-")
    b.box([24.0, SUMMIT + 4.0, 257.8], [8.0, 8.0, 1.0], "#74441f")
    for x in (-26.0, -20.0, 20.0, 26.0):        # skis, planted
        for dx in (-0.5, 0.5):
            b.box([x + dx, SUMMIT + 3.6, 236.0], [0.6, 7.2, 0.3], [RED, GOLD][int(x) % 2], collide=False)
        b.box([x, SUMMIT + 0.5, 236.0], [2.6, 1.0, 1.6], SNOW)
    _rail(b, "x", 261.4, -59.6, 59.6, SUMMIT, GREEN)
    for sgn in (-1.0, 1.0):
        _rail(b, "z", sgn * 59.6, 237.6, 261.0, SUMMIT, GREEN)
    barrel_spot(b, 40.0, SUMMIT, 250.0)
    # ---- the tunnel: strips of light, the polyester on its rolls, the fans
    wallc = "#c4bcd6"
    for sgn in (-1.0, 1.0):
        b.box([sgn * 70.4, 12.9, 192.0], [0.8, 1.8, 17.0], RED)
        for z in (184.44, 199.56):
            b.box([sgn * 70.4, 6.0, z], [0.8, 12.0, 1.2], WHITE)
        wall_sign(b, sgn * 71.0, 12.9, 192.0, 13.0, 1.6, sign_decal("SNOW STORE - KEEP DRY", RED, WHITE, 8.1),
                  "x+" if sgn > 0 else "x-", RED)
        for z in (185.0, 199.0):
            sd = "z+" if z < 190.0 else "z-"
            lo, hi = sorted((sgn * 24.0, sgn * 69.6))
            _clad(b, sd, z, lo, hi, 0.4, 11.4, wallc, "yule_snow", (), 23.0, 0.2)
    # arches of neon all the way through: the only rainbow in the park
    for k, x in enumerate((-64.0, -54.0, -44.0, -34.0, -25.0, 25.0, 34.0, 44.0, 54.0, 64.0)):
        c = (NEON_PNK, "#8a7aff", NEON_BLU, NEON_GRN, GOLD)[k % 5]
        b.box([x, 11.7, 192.0], [1.2, 0.6, 13.4], c, material="neon", collide=False)
        for z in (185.5, 198.5):
            b.box([x, 5.8, z], [1.2, 11.2, 0.6], c, material="neon")
    for x in (-13.0, 0.0, 13.0):
        b.box([x, 11.75, 192.0], [1.6, 0.5, 11.0], "#dff2ff", material="neon", collide=False)
    b.box([0.0, 11.85, 211.0], [30.0, 0.5, 1.6], "#dff2ff", material="neon", collide=False)
    slab(b, rect(-70.0, 70.0, 185.0, 199.0), 0.2, 0.2, "#a59cba", studs=True)
    slab(b, STORE, 0.2, 0.2, "#a59cba", studs=True)
    for (x, z, c) in ((-17.6, 213.6, SNOW), (-12.4, 213.6, SNOW_SH), (-15.0, 209.0, SNOW), (17.4, 213.4, SNOW)):
        b.cyl([x, 2.5, z], [4.6, 4.6, 4.6], c)
        b.cyl([x, 4.85, z], [1.4, 0.1, 1.4], TIMBER, collide=False)
    for x in (8.0, 13.4):
        b.box([x, 4.2, 215.6], [4.8, 8.0, 2.4], "#4a5058", material="metal")
    wall_sign(b, 0.0, 9.4, 216.6, 14.0, 1.8, sign_decal("SNOW: DO NOT EAT (AGAIN)", WHITE, "#2450b0", 7.7), "z-", WHITE)
    supply_ammo(b, 1.0, 0.2, 214.2, "z-")
    barrel_spot(b, -8.0, 0.2, 206.0)


SNOWGUNS = ((-44.0, 1), (44.0, 2), (-22.0, 3), (43.0, 4))


# ============================================================== the barn
BARN = rect(-236.0, -180.0, 196.0, 244.0)
PADDOCK = rect(-220.0, -164.0, 154.0, 190.0)
LOFT = 11.0


def _fence(b: Area, area: Rect, colour: str, gaps: Sequence[Tuple[str, float, float]] = (), h: float = 4.6) -> None:
    """A paddock fence: posts and three rails, all of it solid."""
    x0, x1, z0, z1 = area
    for side, axis, at, lo, hi in (("z-", "x", z0, x0, x1), ("z+", "x", z1, x0, x1), ("x-", "z", x0, z0, z1), ("x+", "z", x1, z0, z1)):
        u = lo
        for a, c in sorted((a, c) for sd, a, c in gaps if sd == side) + [(hi, hi)]:
            if a - u > 1.0:
                n = max(1, int(round((a - u) / 9.0)))
                for k in range(n + 1):
                    v = u + (a - u) * k / n
                    p = [v, h / 2.0, at] if axis == "x" else [at, h / 2.0, v]
                    b.box(p, [0.9, h, 0.9], WHITE)
                for y in (1.3, 2.7, 4.1):
                    p = [(u + a) / 2.0, y, at] if axis == "x" else [at, y, (u + a) / 2.0]
                    b.box(p, [a - u - 0.4, 0.6, 0.44] if axis == "x" else [0.44, 0.6, a - u - 0.4], colour)
            u = c


def _bale(b: Area, x: float, y: float, z: float, along: str = "x", c: str = "#dcb858") -> None:
    b.box([x, y + 1.05, z], [5.0, 2.1, 3.0] if along == "x" else [3.0, 2.1, 5.0], c, studs=True)
    for k in (-1.2, 1.2):
        b.box([x + (k if along == "x" else 0.0), y + 1.07, z + (0.0 if along == "x" else k)],
              [0.3, 2.14, 3.06] if along == "x" else [3.06, 2.14, 0.3], RED_DK, collide=False)


def _barn(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The Reindeer Barn: eight milkmaids, a hayloft with a staircase of
    bales out of its loading door, and in the paddock the one real reindeer
    the park ever had.  His name is Gary."""
    x0, x1, z0, z1 = BARN
    top = 20.0
    body = "#a3262c"
    doors = {"x+": [(211.0, 225.0, 11.4)], "z-": [(-212.0, -200.0, 10.4)], "x-": [(212.0, 222.0, 10.0)]}
    f = FLOOR
    s.reserve(BARN)
    slab(b, rect(x0 + 2.0, x1 - 2.0, z0 + 2.0, z1 - 2.0), f, FLOOR, "#b99a6a", studs=True)
    for side, at, lo, hi in (("x-", x0 + 1.0, z0, z1), ("x+", x1 - 1.0, z0, z1), ("z-", z0 + 1.0, x0 + 2.0, x1 - 2.0),
                             ("z+", z1 - 1.0, x0 + 2.0, x1 - 2.0)):
        holes = [(a, c, -1.0, h) for a, c, h in doors.get(side, ())]
        if side == "z-":
            holes.append((-231.0, -222.0, LOFT, LOFT + 8.4))
        if side == "z+":
            holes.append((-214.0, -202.0, LOFT + 2.6, LOFT + 7.0))
        holed_wall(b, "z" if side[0] == "x" else "x", at, 2.0, lo, hi, 0.0, top, body, holes)
    for side, spans in doors.items():
        for a, c, _h in spans:
            threshold(b, BARN, side, (a, c))
    for side, at, lo, hi in (("x-", x0, z0, z1), ("x+", x1, z0, z1), ("z-", z0, x0, x1), ("z+", z1, x0, x1)):
        gaps = [(a, c, h) for a, c, h in doors.get(side, ())]
        extra = [(-231.0, -222.0, LOFT + 8.4)] if side == "z-" else ([(-214.0, -202.0, LOFT + 7.0)] if side == "z+" else [])
        _clad(b, side, at, lo + 1.0, hi - 1.0, 1.0, top - 1.2, body, "yule_planks", gaps + extra, 12.0)
        _band_side(b, side, at, lo + 0.4, hi - 0.4, top - 1.2, 1.2, WHITE, 0.6, [])
        for a, c, h in gaps + extra:
            along_x, out = _facing(side)
            y0 = 0.0 if (a, c, h) in gaps else LOFT
            for u in (a - 0.6, c + 0.6):
                b.box([u, (y0 + h) / 2.0, at + out * 0.4] if along_x else [at + out * 0.4, (y0 + h) / 2.0, u],
                      [1.2, h - y0, 0.8] if along_x else [0.8, h - y0, 1.2], WHITE)
            b.box([(a + c) / 2.0, h + 0.6, at + out * 0.45] if along_x else [at + out * 0.45, h + 0.6, (a + c) / 2.0],
                  [c - a + 2.4, 1.2, 0.9] if along_x else [0.9, 1.2, c - a + 2.4], WHITE)
    _posts(b, BARN, 0.0, top, WHITE, 2.0, 0.4)
    _gable(b, BARN, top, "#3a4a7a", "z", tiers=6, rise=2.0, over=1.6)
    # ---- the loft: hay down the west side and across the north
    for r in (rect(-234.0, -220.0, 198.0, 242.0), rect(-220.0, -182.0, 229.0, 242.0)):
        slab(b, r, LOFT, 0.8, WOOD_LIGHT, studs=True)
    flight(b, "z", 208.0, 229.0, -201.0, -193.0, f, LOFT, WOOD, fill=f, rise=1.4)
    _rail(b, "z", -219.65, 198.4, 228.8, LOFT, WHITE)
    _rail(b, "x", 229.35, -219.4, -201.2, LOFT, WHITE)
    _rail(b, "x", 229.35, -192.8, -182.4, LOFT, WHITE)
    for (x, z) in ((-220.6, 200.0), (-220.6, 214.0), (-220.6, 228.0), (-206.0, 229.6), (-187.0, 229.6)):
        b.box([x, (f + LOFT - 0.8) / 2.0, z], [1.2, LOFT - 0.8 - f, 1.2], WOOD_DARK)
    for (x, z, al) in ((-231.6, 238.0, "x"), (-231.6, 234.6, "x"), (-226.0, 239.6, "x"), (-185.0, 238.6, "z"),
                       (-188.4, 238.6, "z")):
        _bale(b, x, LOFT, z, al)
    _bale(b, -231.2, LOFT + 2.1, 236.4)
    supply_ammo(b, -210.0, LOFT, 239.4, "z-")
    # ... and out of its loading door, bales for a staircase
    for k in range(6):
        top_k = LOFT - 1.8 * (k + 1) + 0.25
        slab(b, rect(-230.6, -222.4, 196.0 - 3.2 * (k + 1), 196.0 - 3.2 * k), top_k, top_k, "#dcb858" if k % 2 else "#c9a448",
             studs=True)
    s.reserve(rect(-230.6, -222.4, 176.0, 196.0))
    b.box([-226.5, top - 1.2, 193.0], [1.0, 1.0, 7.0], WOOD_DARK, collide=False)
    # ---- the milking parlour (day eight; the maids are a rig): stalls down both sides
    for k in range(4):
        z = 200.4 + k * 9.6
        if not (210.0 < z < 224.0):
            b.box([-229.0, f + 2.0, z], [9.6, 4.0, 0.6], WHITE)
        b.box([-185.6, f + 2.0, 199.4 + k * 3.6 if k < 3 else 227.6], [6.8, 4.0, 0.6], WHITE)
    _day(b, 8, -192.0, 8.0, 198.35, "z+")
    for z in (208.0, 232.0):
        strip_light(b, -207.0, z, top, 36.0, "x", LIT)
    strip_light(b, -227.0, 212.0, LOFT - 0.8, 20.0, "z", LIT)
    supply_med(b, -190.0, f, 240.4, "z-")
    b.box([-208.0, 14.8, z0 - 0.8], [20.0, 4.0, 0.8], WHITE)
    _letters(b, -208.0, 14.8, z0 - 1.2, "REINDEER", 3.0, "z-")
    # ---- Gary's paddock: turf, a trough, a parasol, his nameplate
    _fence(b, PADDOCK, RED, [("z+", -213.0, -199.0), ("x+", 164.0, 176.0)])
    s.reserve(PADDOCK)
    slab(b, (PADDOCK[0] + 1.0, PADDOCK[1] - 1.0, PADDOCK[2] + 1.0, PADDOCK[3] - 1.0), 0.4, 0.4, GRASS_GR, studs=True, material="grass")
    for (r, y) in ((rect(-218.0, -202.0, 157.0, 168.0), 1.6), (rect(-216.0, -205.0, 158.6, 165.6), 2.8)):
        slab(b, r, y, y, GRASS_HI, studs=True, material="grass")
    b.box([-176.0, 1.6, 186.6], [9.0, 2.4, 3.0], WOOD_DARK)
    b.box([-176.0, 2.6, 186.6], [8.0, 0.5, 2.2], "#58c4e8", collide=False)
    b.cyl([-168.6, 5.0, 158.0], [0.6, 9.2, 0.6], WHITE)
    for k in range(3):
        b.cyl([-168.6, 9.2 + k * 0.7, 158.0], [11.0 - 3.6 * k, 0.7, 11.0 - 3.6 * k], RED if k % 2 else WHITE)
    b.box([-181.0, 3.0, 153.0], [0.8, 6.0, 0.8], WHITE)
    b.box([-171.0, 3.0, 153.0], [0.8, 6.0, 0.8], WHITE)
    wall_sign(b, -176.0, 6.8, 152.8, 13.0, 3.0, sign_decal("GARY (REAL) - NO PHOTOS", GREEN_DK, GOLD, 4.3), "z-", GREEN_DK)
    # ---- the French quarter: three hens, one tower
    yard = rect(-174.0, -154.0, 204.0, 232.0)
    s.reserve(yard)
    slab(b, yard, 0.5, 0.5, "#c9b48a", studs=True)
    b.box([-158.6, 0.5 + 0.9, 226.0], [6.0, 1.8, 6.0], STONE_DK)
    for k in range(6):
        w = 5.2 - k * 0.8
        for (dx, dz) in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
            b.box([-158.6 + dx * w * 0.42, 2.3 + 2.0 * k + 1.0, 226.0 + dz * w * 0.42], [0.6, 2.0, 0.6], "#8a6a4a")
        b.box([-158.6, 2.3 + 2.0 * (k + 1), 226.0], [w, 0.4, w], "#a07a52")
    _table(b, -166.0, 212.0, 0.5, 4.0, 4.0, 2.6, WHITE, STEEL_DARK)
    b.box([-166.0, 3.3, 212.0], [2.8, 0.4, 0.5], "#d8a050", collide=False)
    _day(b, 3, -172.0, 4.6, 230.6, "z-")
    b.cyl([-172.0, 2.0, 230.8], [0.6, 4.0, 0.6], WHITE)
    barrel_spot(b, -145.0, 0.3, 180.0)


# ======================================================== the north pole
# the iceberg's tiers: broad ledges on the south and west, cliffs on the rest
BERG = ((rect(156.0, 270.0, 146.0, 262.0), 7.0), (rect(170.0, 266.0, 160.0, 258.0), 14.0),
        (rect(184.0, 262.0, 174.0, 254.0), 21.0), (rect(198.0, 258.0, 188.0, 250.0), 28.0))
CAVE = rect(196.0, 244.0, 188.0, 236.0)
CAVE_Y = 18.0
CAVE_W = rect(156.0, 196.0, 195.0, 207.0)
CAVE_S = rect(213.0, 225.0, 146.0, 188.0)


def _pole(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The North Pole: a plaster iceberg on the desert floor, four ledges to
    the top, the pole on its peak (which turns: a rig) -- and inside it the
    only cold room for two hundred miles."""
    ice = ("#6fb4ea", "#8cc8f2", "#a6d8f8", "#c2e6fc")
    s.reserve(BERG[0][0])
    prev = 0.0
    for k, (r, top) in enumerate(BERG):
        for q in (carve(r, [CAVE, CAVE_W, CAVE_S]) if top <= 14.0 else ()):
            slab(b, q, top - 0.7, top - 0.7 - prev, ice[k])
            slab(b, q, top, 0.7, SNOW, studs=True)
        if top == 14.0:
            # over the two ways in, where the roof is
            for q in (rect(170.0, 196.0, 195.0, 207.0), rect(213.0, 225.0, 160.0, 188.0)):
                slab(b, q, top - 0.7, 1.3, ice[k])
                slab(b, q, top, 0.7, SNOW, studs=True)
        if top == 21.0:
            for q in carve(r, [CAVE]):
                slab(b, q, top - 0.7, top - 0.7 - prev, ice[k])
                slab(b, q, top, 0.7, SNOW, studs=True)
            slab(b, CAVE, top - 0.7, top - 0.7 - CAVE_Y, ice[k])
            slab(b, CAVE, top, 0.7, SNOW, studs=True)
        if top == 28.0:
            slab(b, r, top - 0.7, top - 0.7 - prev, ice[k])
            slab(b, r, top, 0.7, SNOW, studs=True)
        prev = top
    px, pz = POLE
    for (h0, h1, w) in ((28.0, 34.0, 26.0), (34.0, 40.0, 15.0)):
        b.box([px, (h0 + h1 - 0.7) / 2.0, pz], [w, h1 - 0.7 - h0, w], ice[3] if h0 < 30.0 else ICE_LT)
        b.box([px, h1 - 0.35, pz], [w, 0.7, w], SNOW, studs=True)
    b.cyl([px, 40.0 + 1.0, pz], [6.4, 2.0, 6.4], GOLD, material="metal")
    b.cyl([px, 42.0 + 14.0, pz], [2.4, 28.0, 2.4], WHITE)
    # frost panels on the faces that show, and shards along the edges
    for k, (r, top) in enumerate(BERG):
        y0 = BERG[k - 1][1] if k else 0.0
        for side, at, lo, hi in (("x-", r[0], r[2], r[3]), ("z-", r[2], r[0], r[1])):
            gaps = []
            if k == 0:
                gaps = [(CAVE_W[2], CAVE_W[3], 90.0)] if side == "x-" else [(CAVE_S[0], CAVE_S[1], 90.0)]
            if k == 1:
                gaps = [(CAVE_W[2], CAVE_W[3], 12.2)] if side == "x-" else [(CAVE_S[0], CAVE_S[1], 12.2)]
            _clad(b, side, at, lo + 0.6, hi - 0.6, y0 + 0.1, top - 0.9, ice[k], "yule_ice", gaps, 14.0, 0.22)
        for (cx, cz) in ((r[0], r[2]), (r[1], r[2]), (r[0], r[3]), (r[1], r[3]), ((r[0] * 2 + r[1]) / 3.0, r[3]),
                         ((r[0] + r[1] * 2) / 3.0, r[3]), (r[1], (r[2] + r[3] * 2) / 3.0), (r[1], (r[2] * 2 + r[3]) / 3.0)):
            h = rng.uniform(2.0, 5.5)
            w = rng.uniform(3.6, 6.4)
            b.box([cx, (y0 + top + h) / 2.0, cz], [w, top + h - y0, w * rng.uniform(0.8, 1.2)], ice[(k + 1) % 4])
            b.box([cx + 0.6, (y0 + top + h * 0.5) / 2.0, cz - 0.5], [w + 1.8, top + h * 0.5 - y0, w * 0.7], ICE_LT)
    # spires where nobody climbs, icicles along the edges where they do
    for (x, z, h, y0) in ((264.0, 150.0, 15.0, 7.0), (262.0, 256.0, 21.0, 14.0), (202.0, 250.6, 24.0, 21.0), (256.6, 246.0, 17.0, 28.0),
                          (256.6, 191.4, 13.0, 28.0), (176.0, 254.6, 13.0, 14.0), (160.0, 259.0, 10.0, 7.0), (160.4, 150.4, 9.0, 7.0)):
        b.box([x, y0 + h * 0.5, z], [5.4, h, 5.0], "#a6d8f8")
        b.box([x, y0 + h * 0.5 + 1.4, z], [3.6, h + 2.8, 3.4], ICE_LT)
        b.box([x + 2.2, y0 + h * 0.3 + 0.03, z - 2.4], [3.8, h * 0.6, 3.8], "#8cc8f2")
        b.box([x, y0 + h * 0.55, z], [4.4, h * 0.9, 4.4], "#c2e6fc", r=[0.0, DIAG, 0.0], collide=False)
    for (side, at, lo, hi, top) in (("x-", 156.0, 147.0, 194.0, 7.0), ("x-", 156.0, 234.0, 260.0, 7.0), ("z-", 146.0, 158.0, 212.0, 7.0),
                                    ("z-", 146.0, 242.0, 268.0, 7.0), ("x-", 170.0, 162.0, 194.0, 14.0), ("z-", 160.0, 172.0, 212.0, 14.0),
                                    ("x-", 184.0, 176.0, 252.0, 21.0), ("z-", 174.0, 214.0, 260.0, 21.0), ("z-", 188.0, 200.0, 256.0, 28.0)):
        _drips(b, side, at, lo, hi, top - 0.7, rng, "#dff4ff", 6.4, 3.4)
    # ---- the ways up: stairs along the ledges, each with a landing at its head
    st = "#b8dcf4"
    flight(b, "x", 144.0, 156.0, 222.0, 232.0, 0.0, 7.0, st, fill=0.0, rise=1.4)
    flight(b, "z", 134.0, 146.0, 230.0, 240.0, 0.0, 7.0, st, fill=0.0, rise=1.4)
    for (axis, near, far, lo, hi, y0, y1, land) in (
            ("z", 214.0, 226.0, 162.0, 170.0, 7.0, 14.0, rect(162.0, 170.0, 226.0, 232.0)),
            ("x", 244.0, 256.0, 153.4, 160.0, 7.0, 14.0, rect(256.0, 262.0, 153.4, 160.0)),
            ("x", 212.0, 200.0, 167.4, 174.0, 14.0, 21.0, rect(194.0, 200.0, 167.4, 174.0)),
            ("z", 204.0, 216.0, 190.0, 198.0, 21.0, 28.0, rect(190.0, 198.0, 216.0, 222.0))):
        flight(b, axis, near, far, lo, hi, y0, y1, st, fill=y0, rise=1.4)
        slab(b, land, y1, y1 - y0, st, studs=True)
    s.reserve(rect(144.0, 156.0, 222.0, 232.0))
    s.reserve(rect(230.0, 240.0, 134.0, 146.0))
    # ---- the cave: a floor of ice, frost on the walls, pillars, the way in signed
    fy = 0.4
    for r in (CAVE, CAVE_W, CAVE_S):
        slab(b, r, fy, fy, "#cfeafc", studs=True)
    for side, at, lo, hi, gaps in (("z+", 188.0, 196.0, 244.0, [(213.0, 225.0, 12.0)]), ("z-", 236.0, 196.0, 244.0, []),
                                   ("x+", 196.0, 188.0, 236.0, [(195.0, 207.0, 12.0)]), ("x-", 244.0, 188.0, 236.0, [])):
        _clad(b, side, at, lo + 0.4, hi - 0.4, fy, CAVE_Y - 0.1, "#9ad2f6", "yule_ice", gaps, 12.0, 0.3)
    for (side, at, lo, hi) in (("z+", 195.0, 170.0, 195.6), ("z-", 207.0, 170.0, 195.6), ("x+", 213.0, 160.0, 187.6),
                               ("x-", 225.0, 160.0, 187.6)):
        _clad(b, side, at, lo, hi, fy, 11.8, "#8cc8f2", "yule_ice", (), 13.0, 0.24)
    for (x, z) in ((205.0, 214.0), (205.0, 228.0), (235.0, 214.0), (235.0, 197.0)):
        b.box([x, (fy + CAVE_Y) / 2.0, z], [3.4, CAVE_Y - fy, 3.4], ICE_LT)
        b.box([x, fy + 1.6, z], [5.0, 3.2, 5.0], "#a6d8f8")
        b.box([x, CAVE_Y - 1.4, z], [5.4, 2.8, 5.4], "#a6d8f8")
    for k in range(26):             # icicles
        x, z = 198.0 + (k * 7.3) % 44.0, 190.0 + (k * 11.9) % 44.0
        ln = 1.6 + 2.6 * ((k * 5) % 7) / 7.0
        b.cone([x, CAVE_Y - ln / 2.0, z], [1.1, ln, 1.1], ICE_LT, r=[math.pi, 0.0, 0.0], collide=False)
    for (x, z, ln, ax) in ((212.0, 196.0, 22.0, "x"), (228.0, 224.0, 22.0, "x"), (200.0, 220.0, 22.0, "z")):
        strip_light(b, x, z, CAVE_Y, ln, ax, "#bff0ff")
    for (x, z) in ((176.0, 201.0), (190.0, 201.0)):
        b.box([x, 11.85, z], [1.4, 0.5, 9.0], "#bff0ff", material="neon", collide=False)
    for z in (166.0, 180.0):
        b.box([219.0, 11.85, z], [9.0, 0.5, 1.4], "#bff0ff", material="neon", collide=False)
    # the throne, and who is not on it; the block of ice with his things in it
    slab(b, rect(212.0, 230.0, 224.0, 236.0), fy + 1.2, 1.2, ICE_LT, studs=True)
    slab(b, rect(215.0, 227.0, 227.0, 236.0), fy + 2.4, 1.2, "#a6d8f8", studs=True)
    b.box([221.0, fy + 4.0, 232.0], [6.0, 3.2, 4.4], ICE_LT)
    b.box([221.0, fy + 8.0, 234.8], [7.4, 11.2, 1.6], "#a6d8f8")
    for sgn in (-1.0, 1.0):
        b.box([221.0 + sgn * 3.6, fy + 5.2, 232.0], [1.2, 5.6, 4.4], "#a6d8f8")
    wall_sign(b, 221.0, fy + 5.9, 233.9, 4.6, 1.8, sign_decal("GONE TO THE BEACH", WHITE, "#2450b0", 2.55), "z-", WHITE)
    b.box([236.0, fy + 3.0, 206.0], [6.4, 6.0, 5.0], "#bfe8ff", material="glass", alpha=0.42)
    b.box([236.0, fy + 1.2, 206.0], [3.0, 0.3, 1.6], "#ffd23a", collide=False)
    b.box([235.0, fy + 3.6, 206.0], [1.5, 0.7, 0.2], "#16161c", collide=False)
    b.box([237.0, fy + 3.6, 206.0], [1.5, 0.7, 0.2], "#16161c", collide=False)
    b.box([236.0, fy + 2.4, 206.0], [2.6, 0.9, 1.8], "#ff7ad0", collide=False)
    b.box([236.0, fy + 1.9, 206.0], [0.4, 1.8, 0.4], WHITE, collide=False)
    # the plant that makes it cold: three cabinets, their fans are a rig
    for z in (192.0, 197.6):
        b.box([241.0, fy + 3.6, z - 1.0], [4.4, 7.2, 5.0], "#c8d0da", material="metal")
    supply_ammo(b, 201.6, fy, 233.4, "z-")
    supply_med(b, 200.0, fy, 190.4, "z+")
    barrel_spot(b, 240.0, fy, 232.0)
    # the arches over both ways in
    for (c, w, side, at) in ((201.0, 12.0, "x-", 156.0), (219.0, 12.0, "z-", 146.0)):
        along_x, out = _facing(side)
        for sgn in (-1.0, 1.0):
            u = c + sgn * (w / 2.0 + 1.4)
            _candy(b, *((u, at + out * 1.6) if along_x else (at + out * 1.6, u)), 0.0, 13.0, 2.2)
        p = [c, 14.0, at + out * 1.6] if along_x else [at + out * 1.6, 14.0, c]
        b.box(p, [w + 6.4, 2.4, 1.6] if along_x else [1.6, 2.4, w + 6.4], "#2450b0")
        q = [c, 15.4, at + out * 1.6] if along_x else [at + out * 1.6, 15.4, c]
        b.box(q, [w + 7.0, 0.5, 2.4] if along_x else [2.4, 0.5, w + 7.0], SNOW)
        r = [c, 14.0, at + out * 2.75] if along_x else [at + out * 2.75, 14.0, c]
        wall_sign(b, r[0], r[1], r[2], 14.0, 2.0, sign_decal("NORTH POLE  14F", "#2450b0", WHITE, 7.0), side, "#2450b0")
    supply_ammo(b, 206.0, 28.0, 246.0, "z-")
    barrel_spot(b, 250.0, 28.0, 200.0)


# ====================================================== the icicle bridge
def _icebridge(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The high route: from the post office's roof over the gully to the
    iceberg's shoulder, a deck of ice hung with icicles."""
    y = PTOP
    decks = (rect(110.0, 197.0, 104.6, 113.4), rect(187.0, 197.0, 113.4, 188.0))
    for r in decks:
        slab(b, r, y, 0.6, "#dff3ff", studs=True)
        slab(b, (r[0] + 0.8, r[1] - 0.8, r[2] + 0.8, r[3] - 0.8), y - 0.6, 0.7, "#8cc8f2")
    for (axis, at, lo, hi) in (("x", 104.95, 110.4, 196.6), ("x", 113.05, 110.4, 186.6), ("z", 187.35, 113.6, 187.8),
                               ("z", 196.65, 105.4, 187.8)):
        _rail(b, axis, at, lo, hi, y, "#5ab0ee", 3.0, 9.0)
    for (x, z, y0) in ((133.0, 109.0, 0.0), (172.0, 109.0, 0.0), (192.0, 109.0, 0.0), (192.0, 134.0, 0.0), (192.0, 153.0, 7.0),
                       (192.0, 170.6, 14.0)):
        b.box([x, (y0 + y - 1.3) / 2.0, z], [3.0, y - 1.3 - y0, 3.0], "#a6d8f8")
        b.box([x, y0 + 1.2, z], [5.0, 2.4, 5.0], "#6fb4ea")
        b.box([x, y - 2.6, z], [6.4, 2.4, 6.0], "#8cc8f2")
    k = 0
    for r in decks:
        long_x = r[1] - r[0] > r[3] - r[2]
        lo, hi = (r[0], r[1]) if long_x else (r[2], r[3])
        n = int((hi - lo) / 7.0)
        for j in range(n):
            u = lo + (j + 0.5) * (hi - lo) / n
            for at in ((r[2] + 1.6, r[3] - 1.6) if long_x else (r[0] + 1.6, r[1] - 1.6)):
                ln = 2.0 + 3.6 * ((k * 5 + 2) % 7) / 7.0
                p = [u, y - 1.3 - ln / 2.0, at] if long_x else [at, y - 1.3 - ln / 2.0, u]
                b.cone(p, [1.5, ln, 1.5], "#cdebfd", r=[math.pi, 0.0, 0.0], collide=False)
                k += 1
    for u in (122.0, 146.0, 160.0, 181.0):
        for at in (104.95, 113.05):
            b.box([u, y + 4.2, at], [0.7, 2.4, 0.7], WHITE)
            b.box([u, y + 5.9, at], [1.5, 1.2, 1.5], "#9fe8ff", material="neon", collide=False)
    for z in (124.0, 142.0, 160.0, 178.0):
        for at in (187.35, 196.65):
            b.box([at, y + 4.2, z], [0.7, 2.4, 0.7], WHITE)
            b.box([at, y + 5.9, z], [1.5, 1.2, 1.5], "#9fe8ff", material="neon", collide=False)
# ============================================================== the stream
def _stream(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The mill stream: ledges to climb out by, stones, a footbridge at the
    south end, the painted cascade it comes out of."""
    bank = "#b39a72"
    x0, x1, z0, z1 = STREAM
    for (a, c) in ((x0, x0 + 2.4), (x1 - 2.4, x1)):
        slab(b, (a, c, z0, z1), -1.3, 1.3, bank, studs=True)
    px0, px1, pz0, pz1 = POND
    for r in ((px0, px0 + 3.0, pz0, pz1), (px1 - 3.0, px1, pz0, pz1), (px0 + 3.0, px1 - 3.0, pz0, pz0 + 3.0),
              (px0 + 3.0, x0, pz1 - 3.0, pz1)):
        slab(b, r, -1.5, 1.5, bank, studs=True)
    for k in range(12):
        z = -120.0 + k * 22.0
        x = -145.0 + 2.6 * (1 if k % 2 else -1)
        if not (70.0 < z < 104.0 or -14.0 < z < 12.0 or -104.0 < z < -86.0):
            b.box([x, -2.0, z], [3.4, 1.6, 2.8], STONE_DK, studs=True)
    deck = rect(-153.4, -136.0, -100.0, -90.0)
    slab(b, deck, 0.6, 0.6, WOOD_LIGHT, studs=True)
    for z in (-99.6, -90.4):
        _rail(b, "x", z, deck[0] + 0.2, deck[1] - 0.2, 0.6, RED)
    # the cascade: a plaster rock at the head of it, the water down its face is a rig
    s.reserve(rect(-164.0, -131.0, 150.0, 172.0))
    for (r, top) in ((rect(-164.0, -152.0, 150.0, 172.0), 6.0), (rect(-138.0, -131.0, 150.0, 172.0), 7.0),
                     (rect(-152.0, -138.0, 153.0, 172.0), 11.0), (rect(-159.0, -152.0, 155.0, 170.0), 10.0),
                     (rect(-138.0, -132.6, 156.0, 170.0), 11.6), (rect(-151.0, -139.0, 158.0, 170.0), 14.0)):
        y0 = 6.0 if r[1] == -152.0 and top == 10.0 else (7.0 if top == 11.6 else (11.0 if top == 14.0 else 0.0))
        slab(b, r, top, top - y0, STONE_DK if int(top) % 2 else STONE)
        slab(b, (r[0] + 0.5, r[1] - 0.5, r[2] + 0.5, r[3] - 0.5), top + 0.4, 0.4, SNOW, studs=True)
    slab(b, rect(-152.0, -138.0, 150.0, 153.0), -2.6, 1.0, "#5f8fa8")


# =============================================================== the mill
MILL = rect(-196.0, -158.0, 62.0, 98.0)
WHEEL = (-150.0, 88.0)


def _mill(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The Old Mill, which grinds candy canes into sugar: stone below, timber
    above, the wheel in the stream, six geese a-laying in the loft and a
    footbridge from it across to the terrace."""
    x0, x1, z0, z1 = MILL
    f = FLOOR
    up = T                                      # its loft is level with the terrace
    s.reserve(MILL)
    stone = "#9a8c9c"
    doors = {"x-": [(74.0, 84.0, 9.6)], "z-": [(-184.0, -174.0, 9.6)], "z+": [(-188.0, -178.0, 9.6)]}
    building(b, MILL, 0.0, up - 0.8, stone, doors=doors, roof=False, lights="", floor_colour="#b09a7a", glass=True,
             windows={"x-": [(64.8, 71.0, 3.4, 8.4)], "z-": [(-171.0, -162.0, 3.4, 8.4)]})
    for side, spans in doors.items():
        for a, c, h in spans:
            threshold(b, MILL, side, (a, c))
            along_x, out = _facing(side)
            at = {"x-": x0, "x+": x1, "z-": z0, "z+": z1}[side]
            p = [(a + c) / 2.0, h + 0.7, at + out * 0.4] if along_x else [at + out * 0.4, h + 0.7, (a + c) / 2.0]
            b.box(p, [c - a + 2.4, 1.4, 0.8] if along_x else [0.8, 1.4, c - a + 2.4], TIMBER)
    for side, at, lo, hi in (("x-", x0, z0, z1), ("x+", x1, z0, z1), ("z-", z0, x0, x1), ("z+", z1, x0, x1)):
        gaps = [(a, c, h + 1.4) for a, c, h in doors.get(side, ())]
        if side == "x-":
            gaps.append((64.8, 71.0, 8.4))
        if side == "z-":
            gaps.append((-171.0, -162.0, 8.4))
        _clad(b, side, at, lo + 0.8, hi - 0.8, 0.2, up - 1.4, stone, "xm_iceblocks", gaps, 12.0, 0.2)
    stair = rect(-176.0, -160.0, 88.0, 96.0)
    for q in carve(rect(x0, x1, z0, z1), [stair]):
        slab(b, q, up, 0.8, "#9a6a40", studs=True)
    flight(b, "x", -181.0, -160.0, 88.4, 95.8, f, up, WOOD_DARK, fill=f, rise=1.4)
    _rail(b, "x", 87.65, -176.0, -166.4, up, WHITE)
    _rail(b, "z", -176.35, 88.0, 95.8, up, WHITE)
    # upstairs: timber frame, cream plaster, a jetty all round
    h2 = 12.0
    big = (x0 - 1.4, x1 + 1.4, z0 - 1.4, z1 + 1.4)
    for q in carve(big, [MILL]):
        slab(b, q, up, 1.0, TIMBER)
    building(b, big, up, h2, CREAM, roof=False, lights="", glass=True,
             doors={"x+": [(69.0, 77.0, up + 9.0)]},
             windows={"x-": [(74.0, 84.0, up + 3.4, up + 8.6)], "z-": [(-190.0, -182.0, up + 3.4, up + 8.6)]})
    for side, at, lo, hi, gaps in (("x-", big[0], big[2], big[3], [(74.0, 84.0, up + 8.6)]),
                                   ("x+", big[1], big[2], big[3], [(69.0, 77.0, up + 9.0)]),
                                   ("z-", big[2], big[0], big[1], [(-190.0, -182.0, up + 8.6)]), ("z+", big[3], big[0], big[1], [])):
        _clad(b, side, at, lo + 0.4, hi - 0.4, up + 0.6, up + h2 - 0.6, CREAM, "yule_timber", gaps, 10.0, 0.26)
    _gable(b, big, up + h2, "#7a3a8a", "z", tiers=5, rise=1.8, over=1.4)
    _window(b, "z-", big[2] - 0.26, -168.0, up + 6.0, 5.0, 5.4, "yule_win_elf", WHITE, RED)
    _window(b, "x+", big[1] + 0.26, 90.0, up + 6.0, 5.0, 5.4, "yule_win_warm", WHITE, GREEN)
    # the stones, the hopper, the sacks
    b.cyl([-172.0, f + 1.0, 72.0], [11.0, 2.0, 11.0], STONE_DK)
    b.cyl([-172.0, f + 2.9, 72.0], [9.0, 1.7, 9.0], "#d8d0dc")
    b.box([-172.0, 11.4, 72.0], [5.0, 3.0, 5.0], WOOD)
    b.cyl([-172.0, 6.9, 72.0], [1.2, 6.2, 1.2], STEEL, material="metal")
    for k, (x, z) in enumerate(((-192.0, 90.0), (-188.4, 91.6), (-191.6, 86.2), (-161.6, 66.0), (-161.6, 69.8))):
        b.box([x, f + 1.7, z], [3.4, 3.4, 3.0], ["#f4ead4", "#ffd8e4"][k % 2], studs=True)
    b.box([-191.4, f + 4.6, 88.6], [3.4, 3.0, 3.0], "#f4ead4", studs=True)
    strip_light(b, -186.0, 78.0, up - 0.8, 24.0, "z", LIT)
    strip_light(b, -166.0, 74.0, up - 0.8, 16.0, "z", LIT)
    supply_ammo(b, -190.6, f, 65.6, "z+")
    # the loft: six nests along the wall, a chute for what comes out of them
    for k in range(6):
        b.box([-193.4 + k * 5.0, up + 1.0, 96.4], [4.2, 2.0, 3.6], "#dcb858", studs=True)
    _day(b, 6, -181.0, up + 6.0, 97.05, "z-")
    strip_light(b, -178.0, 72.0, up + h2, 30.0, "x", LIT)
    supply_med(b, -193.0, up, 66.0, "x+")
    # the bridge to the terrace, over the stream
    deck = rect(x1 + 1.4, -130.0, 68.6, 77.4)
    slab(b, deck, up, 0.8, WOOD_LIGHT, studs=True)
    for z in (69.0, 77.0):
        _rail(b, "x", z, deck[0] + 0.1, deck[1] - 0.1, up, RED)
    for x in (-154.6, -135.4):
        for z in (70.4, 75.6):
            b.box([x, (up - 0.8) / 2.0 - 0.2, z], [1.6, up - 0.4, 1.6], TIMBER)
    # the wheel's pier and the boards either side of it (the wheel is a rig)
    b.box([-146.0, 2.7, 88.0], [2.0, 10.6, 7.0], STONE_DK)
    b.cyl([-151.6, 7.4, 88.0], [1.6, 13.0, 1.6], TIMBER, r=[0.0, 0.0, math.pi / 2.0], collide=False)
    for z in (77.8, 98.2):
        b.box([-151.6, 0.3, z], [12.8, 5.8, 0.8], WOOD_DARK)
    b.box([-151.6, 3.4, 77.8], [13.0, 0.4, 1.4], SNOW)
    b.box([-151.6, 3.4, 98.2], [13.0, 0.4, 1.4], SNOW)


# ====================================================== the kissing bridge
def _kissing(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The Kissing Bridge: a red arch over the stream, hearts, mistletoe and
    two turtle doves -- that is, two turtles, dressed as doves."""
    za, zc = -7.0, 5.0
    top = 6.4
    s.reserve(rect(-174.0, -124.0, za, zc))
    flight(b, "x", -124.0, -130.0, za, zc, V, top, "#d9808a", fill=0.0, rise=1.3)
    slab(b, rect(-160.0, -130.0, za, zc), top, 1.0, "#d9808a", studs=True)
    flight(b, "x", -174.0, -160.0, za, zc, 0.0, top, "#d9808a", fill=0.0, rise=1.3)
    for z in (za + 0.4, zc - 0.4):
        b.box([-145.0, top + 1.5, z], [30.0, 3.0, 0.8], RED)
        b.box([-145.0, top + 3.2, z], [30.6, 0.5, 1.3], WHITE)
        for k in range(6):
            sgn = -1.0 if z < 0 and z == za + 0.4 else 1.0
            b.box([-157.5 + k * 5.0, top + 1.5, z + sgn * 0.42], [1.6, 1.6, 0.16], PINK, r=[0.0, 0.0, DIAG], collide=False)
        _stair_sides(b, -174.0, -160.0, 0.0, top, 5, (z,), RED, 2.8)
    for x in (-153.0, -137.0):              # the piers in the water's edge
        b.box([x, (top - 1.0 - 2.5) / 2.0, (za + zc) / 2.0], [1.8, top - 1.0 + 2.5, zc - za - 1.0], STONE_DK)
    for z in (za - 0.6, zc + 0.6):
        _candy(b, -145.0, z, top - 1.0, top + 12.0, 1.6)
    b.box([-145.0, top + 12.6, (za + zc) / 2.0], [2.0, 1.4, zc - za + 4.0], GREEN_DK)
    b.box([-145.0, top + 13.5, (za + zc) / 2.0], [2.6, 0.4, zc - za + 4.6], SNOW)
    for k in range(9):
        b.box([-145.0, top + 11.8 - 0.3 * (k % 2), za - 0.4 + k * 1.6], [2.4, 1.0, 1.3], [PINE, PINE_HI][k % 2], collide=False)
    b.box([-145.0, top + 10.4, -1.0], [0.9, 1.6, 0.9], PINE_HI, collide=False)
    for (dx, dz) in ((0.5, 0.3), (-0.4, 0.4), (0.0, -0.5)):
        b.box([-145.0 + dx, top + 9.5, -1.0 + dz], [0.5, 0.5, 0.5], WHITE, collide=False)
    wall_sign(b, -143.7, top + 15.0, -1.0, 11.0, 2.2, sign_decal("KISS OR PAY TOLL", RED, WHITE, 5.0), "x+", RED)
    _day(b, 2, -158.4, top + 2.6, za + 1.05, "z+")


# ========================================================= the snow globe
def _globe(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The snow globe you can stand inside for a photograph: a red drum, a
    toy village, a glass dome with a blizzard in it (a rig) and a key as big
    as a car."""
    gx, gz = GLOBE
    s.reserve(rect(gx - 37.0, gx + 37.0, gz - 37.0, gz + 37.0))
    top = 0.0
    for (r, y, c) in ((36.0, 1.4, RED), (33.0, 2.8, GOLD)):
        for q in ellipse_rects(gx, gz, r, r, 6.0):
            slab(b, q, y, y - top, c, studs=True)
        top = y
    for q in ellipse_rects(gx, gz, 30.0, 30.0, 6.0):
        slab(b, q, top + 0.3, 0.3, SNOW, studs=True)
    y = top + 0.3
    # panes round the foot of the dome, open east and west
    rows = ellipse_rects(gx, gz, 27.0, 27.0, 6.0)
    for k, (a, c, za, zc) in enumerate(rows):
        first, last = k == 0, k == len(rows) - 1
        mid = abs((za + zc) / 2.0 - gz)
        if first or last:
            zz = za + 0.5 if first else zc - 0.5
            b.box([gx, y + 6.0, zz], [c - a - 0.2, 12.0, 0.8], "#dff2ff", material="glass", alpha=0.16)
            b.box([gx, y + 0.7, zz], [c - a, 1.4, 1.4], GOLD, material="metal")
        if mid > 6.0:
            for sgn in (-1.0, 1.0):
                px = gx + sgn * ((c - a) / 2.0 - 0.5)
                b.box([px, y + 6.0, (za + zc) / 2.0], [0.8, 12.0, zc - za - (2.0 if first or last else 0.1)], "#dff2ff",
                      material="glass", alpha=0.16)
                gz0, gz1 = za + (1.3 if first else 0.0), zc - (1.3 if last else 0.0)
                b.box([px, y + 0.7, (gz0 + gz1) / 2.0], [1.4, 1.4, gz1 - gz0], GOLD, material="metal")
    b.sphere([gx, y + 1.0, gz], [59.0, 59.0, 59.0], "#e4f4ff", material="glass", alpha=0.13, collide=False)
    # the toy village, a street of it, and the bench you sit on to be photographed
    houses = ((-14.0, 15.0, 7.0, 6.0, RED, GREEN_DK), (-5.0, 17.0, 6.0, 5.0, SKYB, RED), (4.0, 17.4, 7.0, 7.0, BUTTER, "#7a3ab8"),
              (13.0, 14.0, 6.0, 5.0, MINT, RED), (-13.0, -15.0, 6.0, 5.0, PINK, "#2450b0"), (12.0, -15.0, 7.0, 6.0, LILAC, GREEN_DK),
              (0.0, -18.0, 7.0, 5.4, WHITE, RED))
    for k, (dx, dz, w, h, c, rc) in enumerate(houses):
        b.box([gx + dx, y + h / 2.0, gz + dz], [w, h, 5.0], c)
        for j in range(3):
            b.box([gx + dx, y + h + 0.45 + 0.9 * j, gz + dz], [w + 0.8, 0.9, 5.6 - 1.8 * j], rc if j < 2 else SNOW)
        sgn = -1.0 if dz > 0 else 1.0
        for ux in (-w * 0.25, w * 0.25):
            b.box([gx + dx + ux, y + h * 0.56, gz + dz + sgn * 2.54], [1.4, 1.6, 0.12], WARM, material="neon", collide=False)
    _pine(b, gx, gz + 3.0, y, 0.72, PINE, True, GOLD)
    _bench(b, gx, gz - 5.4, y, "x", RED)
    b.box([gx, y + 0.1, gz - 8.6], [2.2, 0.2, 1.2], RED_DK, collide=False)
    for (dx, dz) in ((-0.8, 0.0), (0.8, 0.0), (0.0, 0.9)):
        b.box([gx + dx, y + 1.7, gz - 12.0 + dz * 0.6], [0.3, 3.4, 0.3], STEEL_DARK)
    b.box([gx, y + 3.9, gz - 12.0], [1.8, 1.4, 1.4], "#26222c")
    b.cyl([gx, y + 3.9, gz - 11.1], [0.9, 0.6, 0.9], STEEL, r=[math.pi / 2.0, 0.0, 0.0], material="metal", collide=False)
    # the plate on the drum, and the housing for the key
    wall_sign(b, gx + 36.4, 2.6, gz, 19.0, 2.4, sign_decal("GREETINGS FROM YULETOWN", RED_DK, GOLD, 7.9), "x+", RED_DK)
    b.box([gx - 37.4, 3.0, gz + 16.0], [4.0, 6.0, 6.0], GOLD, material="metal")
    supply_med(b, gx + 17.4, y, gz + 7.4, "x-")
    barrel_spot(b, gx - 12.0, y, gz + 2.0)


# ========================================================== the tree lot
LOT = rect(-272.0, -198.0, -128.0, -48.0)


def _fir(b: Area, x: float, z: float, y: float, s: float, leaf: str, snow: bool) -> None:
    """A cut tree for sale: a stand, three square tiers."""
    b.box([x, y + 0.4, z], [2.6 * s, 0.8, 2.6 * s], WOOD_DARK)
    b.box([x, y + 1.7 * s, z], [1.1 * s, 3.0 * s, 1.1 * s], TIMBER)
    for k in range(3):
        w = (7.6 - k * 2.2) * s
        yy = y + (4.0 + k * 3.0) * s
        r = [0.0, DIAG * (k % 2), 0.0]
        b.box([x, yy, z], [w, 2.6 * s, w], leaf, r=r)
        if snow:
            b.box([x, yy + 1.4 * s, z], [w * 0.82, 0.3 * s, w * 0.82], SNOW, r=r)


def _treelot(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The tree lot: rows of cut firs going brown in the heat, a caravan with
    the seller's radio still on, and in the middle of it the only thing that
    is thriving: a palm in a scarf, with a partridge in it."""
    x0, x1, z0, z1 = LOT
    s.reserve(LOT)
    slab(b, LOT, 0.4, 0.4, "#b98f5e", studs=True)
    leaves = (PINE, PINE_HI, "#6a7a3a", "#8a7a3c")
    for i in range(5):
        for j in range(5):
            x, z = -262.0 + i * 13.6, -119.0 + j * 13.4
            if (i, j) in ((2, 2), (4, 4), (3, 4), (2, 0), (0, 2)):
                continue
            sc = 0.8 + 0.12 * ((i * 3 + j * 2) % 4)
            _fir(b, x + (1.2 if j % 2 else -1.2), z, 0.4, sc, leaves[(i + j * 2) % 4], (i + j) % 3 != 0)
    px, pz = -234.8, -92.2
    b.cyl([px, 0.4 + 0.9, pz], [9.0, 1.8, 9.0], RED)
    b.cyl([px, 2.25, pz], [7.6, 0.1, 7.6], "#c9a26a", collide=False)
    _palm(b, px, pz, 2.0, 20.0, rng, 0.0, True)
    _day(b, 1, px, 1.3 + 2.4, pz - 4.7, "z-")
    b.box([px, 1.6, pz - 4.7], [0.5, 2.8, 0.4], WHITE)
    # fence, gate, sign
    _fence_low(b, LOT, [("x+", -96.0, -80.0), ("z-", -238.0, -224.0), ("z+", -262.0, -248.0)])
    for z in (-97.2, -78.8):
        _candy(b, x1, z, 0.0, 12.0, 1.6, GREEN)
    b.box([x1, 12.8, -88.0], [1.2, 3.6, 22.0], GREEN_DK)
    b.box([x1, 14.8, -88.0], [2.0, 0.4, 22.8], SNOW)
    wall_sign(b, x1 + 0.95, 12.8, -88.0, 19.0, 3.0, sign_decal("TREES $20   PALMS $5", GREEN_DK, WHITE, 6.3), "x+", GREEN_DK)
    for z in (-122.0, -62.0):
        _candy(b, -270.8, z, 0.4, 6.0, 1.1)
    # the caravan (nobody in it) and the netting machine
    cv = rect(-222.0, -202.0, -68.0, -56.0)
    building(b, cv, 0.4, 9.6, "#f0ece0", t=1.0, doors={"z-": [(-216.0, -208.0, 9.0)]}, floor_colour="#b98a5a", lights="",
             roof_colour=GREEN, roof_t=1.0, windows={"x+": [(-65.0, -59.0, 4.4, 8.0)]}, glass=True)
    threshold(b, cv, "z-", (-216.0, -208.0), t=1.0, y0=0.4)
    _band(b, cv, 4.0, 1.2, GREEN, 0.3, gaps={"z-": [(-216.0, -208.0)], "x+": [(-65.0, -59.0)]})
    slab(b, (cv[0] - 0.4, cv[1] + 0.4, cv[2] - 0.4, cv[3] + 0.4), 11.4, 0.4, SNOW)
    b.box([-219.4, 0.8 + 1.4, -59.6], [3.0, 2.8, 5.0], RED_DK)
    b.box([-207.0, 0.8 + 1.5, -58.4], [7.0, 3.0, 2.0], WOOD)
    b.box([-209.0, 0.8 + 3.7, -58.4], [2.6, 1.4, 1.2], "#26222c")
    strip_light(b, -214.4, -62.0, 10.0, 9.0, "x", LIT)
    supply_ammo(b, -204.6, 0.8, -64.4, "x-")
    b.box([-262.0, 0.4 + 2.0, -56.0], [6.0, 4.0, 5.0], "#d8742a", studs=True)
    b.cyl([-262.0, 0.4 + 4.6, -56.0], [5.0, 7.0, 5.0], STEEL, r=[math.pi / 2.0, 0.0, 0.0], material="metal", collide=False)
    barrel_spot(b, -228.0, 0.4, -72.0)


def _fence_low(b: Area, area: Rect, gaps: Sequence[Tuple[str, float, float]] = ()) -> None:
    """A run of candy-cane pickets: low, solid, red and white."""
    x0, x1, z0, z1 = area
    for side, axis, at, lo, hi in (("z-", "x", z0, x0, x1), ("z+", "x", z1, x0, x1), ("x-", "z", x0, z0, z1), ("x+", "z", x1, z0, z1)):
        u = lo
        for a, c in sorted((a, c) for sd, a, c in gaps if sd == side) + [(hi, hi)]:
            if a - u > 1.0:
                n = max(1, int(round((a - u) / 14.0)))
                for k in range(n):
                    ua, uc = u + (a - u) * k / n, u + (a - u) * (k + 1) / n
                    if axis == "x":
                        _wrap(b.box([(ua + uc) / 2.0, 1.4, at], [uc - ua, 2.8, 0.8], WHITE, decal="yule_kerb_x"))
                    else:
                        _wrap(b.box([at, 1.4, (ua + uc) / 2.0], [0.8, 2.8, uc - ua], WHITE, decal="yule_kerb_x"))
                b.box([(u + a) / 2.0, 3.0, at] if axis == "x" else [at, 3.0, (u + a) / 2.0],
                      [a - u, 0.5, 1.2] if axis == "x" else [1.2, 0.5, a - u], GREEN)
            u = c


# ========================================================= the swan pond
def _swanpond(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The skating pond, which melted: the skate hire, the jetty, the seven
    swans that moved in."""
    hut = rect(-226.0, -200.0, -168.0, -146.0)
    s.reserve(hut)
    building(b, hut, 0.0, 11.0, SKYB, doors={"x+": [(-162.0, -152.0, 9.0)], "z+": [(-220.0, -212.0, 9.0)]}, lights="", roof=False,
             floor_colour="#8a6a5a", windows={"x-": [(-162.0, -152.0, 3.4, 8.0)]}, glass=True)
    threshold(b, hut, "x+", (-162.0, -152.0))
    threshold(b, hut, "z+", (-220.0, -212.0))
    _gable(b, hut, 11.0, "#2450b0", "z", tiers=3, rise=1.6, over=1.2)
    _posts(b, hut, 0.0, 11.0, WHITE, 1.6, 0.35)
    _shelf(b, -223.0, FLOOR, -157.0, 12.0, "z", (WHITE, "#26222c", RED, WHITE), 6, 3)
    b.box([-205.0, FLOOR + 1.6, -165.0], [7.0, 3.2, 2.4], WHITE)
    b.box([-205.0, FLOOR + 3.4, -165.0], [7.6, 0.4, 3.0], "#2450b0")
    strip_light(b, -213.0, -157.0, 11.0, 14.0, "z", LIT)
    supply_ammo(b, -216.0, FLOOR, -165.0, "z+")
    wall_sign(b, -199.2, 9.9, -157.0, 13.0, 1.6, sign_decal("SKATE HIRE (OPTIMISTIC)", "#2450b0", WHITE, 8.1), "x+", "#2450b0")
    _candy(b, -194.0, -136.0, 0.0, 9.0, 1.4)
    _candy(b, -194.0, -122.0, 0.0, 9.0, 1.4)
    wall_sign(b, -194.0, 7.6, -129.0, 13.0, 3.2, sign_decal("THE ICE RINK IS NOW A POND", "#bfe6ff", "#2450b0", 4.1), "x-", "#bfe6ff")
    # the jetty, down two steps
    slab(b, rect(-192.0, -174.0, -158.0, -148.0), 0.5, 0.6, WOOD_LIGHT, studs=True)
    for x in (-187.4, -175.4):
        for z in (-157.2, -148.8):
            b.box([x, -0.4, z], [1.2, 5.0, 1.2], TIMBER)
    _day(b, 7, -174.9, 3.3, -153.0, "x+")
    b.box([-175.4, 1.9, -153.0], [0.5, 2.8, 0.5], WHITE)
    for (x, z, al) in ((-196.0, -142.0, "z"), (-160.0, -178.0, "x")):
        _bench(b, x, z, 0.0, al, RED)


# ================================================ the cups and the wheel
def _cups(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The Tilt-a-Cocoa: six mugs of it going round a pot (a rig), inside a
    candy fence, with the staff stairs beside it."""
    cx, cz = CUPS
    prev = V
    for (r, y, c) in ((17.0, V + 0.6, "#7a4a2a"), (15.0, V + 1.2, "#5c3524")):
        for q in ellipse_rects(cx, cz, r, r, 3.0):
            slab(b, q, y, y - prev, c, studs=True)
        prev = y
    b.cyl([cx, V + 1.2 + 3.0, cz], [6.0, 6.0, 6.0], RED)
    b.cyl([cx, V + 1.2 + 6.5, cz], [6.8, 1.0, 6.8], WHITE)
    b.cyl([cx, V + 1.2 + 7.7, cz], [4.4, 1.6, 4.4], RED)
    b.sphere([cx, V + 1.2 + 9.4, cz], [2.2, 2.2, 2.2], GOLD, material="metal")
    fence = rect(cx - 21.0, cx + 21.0, cz - 21.0, cz + 21.0)
    for side, axis, at, lo, hi, gap in (("z-", "x", fence[2], fence[0], fence[1], None), ("z+", "x", fence[3], fence[0], fence[1], (cx - 4.0, cx + 4.0)),
                                        ("x-", "z", fence[0], fence[2], fence[3], None), ("x+", "z", fence[1], fence[2], fence[3], None)):
        for a, c in ([(lo, hi)] if gap is None else [(lo, gap[0]), (gap[1], hi)]):
            n = max(1, int(round((c - a) / 14.0)))
            for k in range(n):
                ua, uc = a + (c - a) * k / n, a + (c - a) * (k + 1) / n
                p = [(ua + uc) / 2.0, V + 1.3, at] if axis == "x" else [at, V + 1.3, (ua + uc) / 2.0]
                _wrap(b.box(p, [uc - ua, 2.6, 0.7] if axis == "x" else [0.7, 2.6, uc - ua], WHITE, decal="yule_kerb_x"))
    b.box([cx + 9.0, V + 4.6, fence[3] + 0.6], [9.0, 2.4, 0.7], "#5c3524")
    wall_sign(b, cx + 9.0, V + 4.6, fence[3] + 1.2, 8.6, 2.2, sign_decal("TILT-A-COCOA", "#5c3524", ICING, 3.9), "z+", "#5c3524")
    for dx in (5.4, 12.6):
        b.box([cx + dx, V + 2.4, fence[3] + 0.6], [0.6, 4.8, 0.6], WHITE)
    # the rail round the staff stairs, and the sign that keeps nobody out
    r = ST_CUPS
    _rail(b, "z", r[0] - 0.35, r[2], r[3], V, STEEL)
    _rail(b, "z", r[1] + 0.35, r[2], r[3], V, STEEL)
    _rail(b, "x", r[3] + 0.35, r[0] - 0.6, r[1] + 0.6, V, STEEL)
    b.box([r[1] + 1.6, V + 3.4, r[2] - 0.8], [0.6, 6.8, 0.6], STEEL_DARK)
    wall_sign(b, r[1] + 1.6, V + 6.0, r[2] - 1.4, 9.0, 1.6, sign_decal("STAFF ONLY (GO ON, THEN)", "#7a1a2a", GOLD, 5.6), "z-", RED_DK)


WHEEL_C = (95.0, 31.0, -88.0)       # the Bauble Wheel's hub
WHEEL_R = 18.0


def _bauble(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The Bauble Wheel: ten glass baubles on a wheel (a rig) over the
    south-east corner of the village; its legs, its drive, its ticket hut."""
    x, y, z = WHEEL_C
    for sgn in (-1.0, 1.0):
        zz = z + sgn * 5.0
        for sx in (-1.0, 1.0):
            _beam(b, (x + sx * 11.0, V, zz + sgn * 1.0), (x + sx * 0.6, y, zz), 1.7, 1.7, RED if sx * sgn > 0 else WHITE)
            b.box([x + sx * 11.0, V + 1.0, zz + sgn * 1.0], [4.4, 2.0, 4.4], WHITE, studs=True)
            b.box([x + sx * 9.6, V + 4.6, zz + sgn * 0.8], [1.8, 5.4, 1.8], WHITE, alpha=0.0)
        b.box([x, V + 9.4, zz + sgn * 0.6], [17.0, 1.0, 1.0], GOLD, material="metal")
    b.cyl([x, y, z], [3.4, 13.0, 3.4], GOLD, r=[math.pi / 2.0, 0.0, 0.0], material="metal", collide=False)
    b.box([x + 17.4, V + 2.2, z + 6.0], [5.0, 4.4, 5.0], GREEN_DK, studs=True)
    b.box([x + 17.4, V + 4.7, z + 6.0], [5.8, 0.6, 5.8], SNOW)
    booth = rect(x - 21.0, x - 13.0, z + 9.0, z + 17.0)
    room_walls(b, booth, 0.8, V, V + 3.6, RED, sides=("x-", "z-", "x+"))
    for cx in (booth[0] + 0.5, booth[1] - 0.5):
        for cz in (booth[2] + 0.5, booth[3] - 0.5):
            b.box([cx, V + 6.0, cz], [1.1, 4.8, 1.1], WHITE)
            if cz > z + 12.0:
                b.box([cx, V + 1.8, cz], [1.1, 3.6, 1.1], WHITE)
    _wrap(b.box([(booth[0] + booth[1]) / 2.0, V + 8.8, (booth[2] + booth[3]) / 2.0], [10.0, 0.8, 10.0], WHITE, decal="yule_kerb_x"))
    b.box([(booth[0] + booth[1]) / 2.0, V + 9.7, (booth[2] + booth[3]) / 2.0], [7.0, 1.0, 7.0], RED)
    b.box([(booth[0] + booth[1]) / 2.0, V + 10.5, (booth[2] + booth[3]) / 2.0], [4.0, 0.6, 4.0], SNOW)
    barrel_spot(b, x - 24.0, V, z + 4.0)


# ========================================================== the two yards
def _yards(b: Area, s: Surfaces, rng: random.Random) -> None:
    """Either side of the square, under the terrace wall: the ice sculpture
    with its fans (it has an hour, maybe less), picnic tables, the boards
    you put your face through."""
    ix, iz = -94.0, 45.0
    slab(b, rect(ix - 8.0, ix + 8.0, iz - 6.0, iz + 6.0), V + 0.8, 0.8, WHITE, studs=True)
    slab(b, rect(ix - 6.0, ix + 6.0, iz - 4.4, iz + 4.4), V + 1.6, 0.8, "#2450b0", studs=True)
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            b.cyl([ix + sx * 9.6, V + 1.7, iz + sz * 7.6], [0.7, 3.4, 0.7], GOLD, material="metal")
        b.box([ix + sx * 9.6, V + 2.9, iz], [0.4, 0.4, 14.8], RED)
        b.box([ix + sx * 11.6, V + 2.4, iz], [1.6, 4.8, 4.8], STEEL_DARK, material="metal")
    wall_sign(b, ix, V + 1.0, iz - 6.6, 9.0, 1.5, sign_decal("ICE SCULPTURE 2:00 - 2:10", WHITE, "#2450b0", 6.0), "z-", WHITE)
    for (x, z) in ((-72.0, 34.0), (-72.0, 48.0)):
        b.box([x, V + 2.7, z], [7.0, 0.5, 3.4], GREEN)
        b.box([x, V + 1.25, z], [1.2, 2.5, 2.2], WHITE)
        for dz in (-2.8, 2.8):
            b.box([x, V + 0.75, z + dz], [7.0, 1.5, 1.3], RED_DK)
    for x in (-74.0, -66.0, 74.0, 84.0):        # posters along the foot of the wall
        _panel(b, "z-", 66.0, x - 2.6, x + 2.6, V + 2.4, V + 7.6, WOOD, {-74.0: "yule_map", -66.0: "yule_poster_nut",
               74.0: "yule_poster_snow", 84.0: "yule_poster_heat"}[x], 0.24)
    for sgn in (-1.0, 1.0):
        _clad(b, "z-", 58.0, *sorted((sgn * 105.2, sgn * 113.8)), V + 0.2, T - 1.0, BRICK, "bricks", (), 9.0, 0.2)
    # the east yard: three boards with holes for faces, a cart of iced cocoa
    for k, (c, dec) in enumerate(((GREEN, "yule_wrap_dot"), (RED, "yule_wrap_star"), ("#8a5a34", "xm_gingerbread"))):
        x = 88.0 + k * 9.0
        b.box([x, V + 2.2, 47.0], [5.4, 4.4, 0.8], c, r=[0.0, math.pi, 0.0], decal=dec)
        for sgn in (-1.0, 1.0):
            b.box([x + sgn * 2.0, V + 5.4, 47.0], [1.4, 2.0, 0.8], c)
        b.box([x, V + 7.2, 47.0], [5.4, 1.6, 0.8], c)
        b.box([x, V + 8.8, 47.0], [3.4, 1.6, 0.8], [RED, WHITE, ICING][k])
        b.box([x, V + 1.1, 48.6], [0.6, 2.2, 2.6], WOOD_DARK)
    cart = (74.0, 51.0)
    b.box([cart[0], V + 2.4, cart[1]], [8.0, 2.8, 4.0], SKYB)
    b.box([cart[0], V + 4.0, cart[1]], [8.6, 0.4, 4.6], WHITE)
    for sgn in (-1.0, 1.0):
        b.box([cart[0] + sgn * 3.8, V + 6.6, cart[1]], [0.4, 4.8, 0.4], WHITE)
        b.cyl([cart[0] + sgn * 2.6, V + 1.3, cart[1] - 2.2], [2.6, 0.5, 2.6], WOOD_DARK, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        b.box([cart[0] + sgn * 2.6, V + 0.6, cart[1] + 1.0], [0.8, 1.2, 0.8], WOOD_DARK)
    _wrap(b.box([cart[0], V + 9.2, cart[1]], [9.6, 0.7, 6.0], WHITE, decal="yule_kerb_x"))
    _letters(b, cart[0], V + 2.5, cart[1] - 2.0, "COCOA", 1.6, "z-")
    barrel_spot(b, 120.0, V, 50.0)
    barrel_spot(b, -112.0, V, 36.0)
# =============================================================== the gate
PARK = rect(-60.0, 272.0, -276.0, -184.0)
MOTEL = rect(-258.0, -150.0, -272.0, -250.0)
GIANT = rect(-118.0, -90.0, -219.0, -206.4)        # the big reindeer's body, from above


def _gate(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The way in: two gingerbread towers and the park's name between them,
    turnstiles, a candy fence -- and the staff entrance, which is a chimney."""
    zc = -142.0
    g = ST_GATE
    ch = rect(g[0] - 2.0, g[1] + 2.0, g[2] - 1.4, g[3] + 2.0)
    s.reserve(ch)
    s.lay(rect(-34.0, 34.0, -136.0, -130.0), 0.3, "#d9808a", studs=True)
    s.lay(rect(-60.0, 60.0, -184.0, -136.0), 0.3, "#c9a08a", studs=True)
    for sgn in (-1.0, 1.0):
        t = rect(sgn * 19.0, sgn * 30.0, zc - 5.5, zc + 5.5)
        mid = (t[0] + t[1]) / 2.0
        slab(b, t, 27.0, 27.0, GINGER)
        for side, at in (("x-", t[0]), ("x+", t[1]), ("z-", t[2]), ("z+", t[3])):
            lo, hi = (t[2], t[3]) if side[0] == "x" else (t[0], t[1])
            _panel(b, side, at, lo + 0.7, hi - 0.7, 1.0, 13.0, GINGER, "xm_gingerbread", 0.24)
            _panel(b, side, at, lo + 0.7, hi - 0.7, 13.2, 24.0, GINGER, "xm_gingerbread", 0.24)
            _panel(b, side, at, lo, hi, 24.4, 27.0, GINGER_DK, "xm_icingzag", 0.4)
        _posts(b, t, 0.0, 27.0, ICING, 1.5, 0.35)
        for (y, k) in ((8.0, 1), (18.6, 0)):
            _window(b, "z-", t[2] - 0.24, mid, y, 4.4, 5.0, ["yule_win_tree", "yule_win_elf"][k], WHITE, MINT)
        for k in range(4):
            i = 0.7 + 1.25 * k
            slab(b, (t[0] - 1.0 + i, t[1] + 1.0 - i, t[2] - 1.0 + i, t[3] + 1.0 - i), 27.0 + 1.7 * (k + 1), 1.7,
                 [PINK, ICING][k % 2] if sgn < 0 else [MINT, ICING][k % 2])
        b.sphere([mid, 35.6, zc], [4.6, 4.6, 4.6], RED if sgn < 0 else GREEN)
        # crossed canes leaning on nothing, either side
        for k in range(6):
            b.cyl([sgn * 34.0, 1.1 + 2.2 * k, zc], [2.0, 2.2, 2.0], RED if k % 2 else WHITE)
        b.cyl([sgn * 34.0 + sgn * 0.8, 13.6, zc], [2.0, 2.6, 2.0], RED, r=[0.0, 0.0, -sgn * 0.7], collide=False)
        b.cyl([sgn * 34.0 + sgn * 2.7, 14.6, zc], [2.0, 2.6, 2.0], WHITE, r=[0.0, 0.0, -sgn * 1.5], collide=False)
        b.cyl([sgn * 34.0 + sgn * 4.6, 13.7, zc], [2.0, 2.4, 2.0], RED, r=[0.0, 0.0, -sgn * 2.3], collide=False)
    # the arch and the name
    b.box([0.0, 18.6, zc], [38.4, 7.2, 2.4], RED_DK)
    for y in (14.8, 22.4):
        b.box([0.0, y, zc], [38.4, 0.7, 3.4], GOLD, material="metal")
    b.box([0.0, 23.1, zc], [38.4, 0.7, 4.0], SNOW)
    for sd, at in (("z-", zc - 1.2), ("z+", zc + 1.2)):
        _letters(b, 0.0, 19.6, at, "YULETOWN", 4.4, sd)
        _letters(b, 0.0, 16.3, at, "U.S.A." if sd == "z-" else "COME BACK", 1.9, sd)
    b.box([0.0, 26.0, zc], [5.0, 5.0, 1.0], GOLD, r=[0.0, 0.0, DIAG], material="neon", collide=False)
    b.box([0.0, 26.0, zc], [1.2, 5.2, 1.4], GOLD, material="metal")
    # turnstiles and the two booths
    for x in (-6.6, 6.6):
        b.box([x, 0.3 + 1.7, zc], [3.0, 3.4, 5.0], GREEN)
        for dz in (-2.2, 2.2):
            b.box([x, 0.3 + 5.4, zc + dz], [3.0, 4.0, 0.6], WHITE)
        b.box([x, 0.3 + 7.8, zc], [4.0, 0.8, 6.4], RED)
        b.box([x, 0.3 + 8.5, zc], [3.0, 0.6, 5.4], SNOW)
        b.box([x, 0.3 + 3.6, zc], [3.6, 0.4, 5.6], WHITE)
    wall_sign(b, -6.6, 8.2, zc - 3.5, 6.0, 1.4, sign_decal("ELVES FREE", RED, WHITE, 4.3), "z-", RED)
    wall_sign(b, 6.6, 8.2, zc - 3.5, 6.0, 1.4, sign_decal("ELVES FREE", RED, WHITE, 4.3), "z-", RED)
    for (x, z, dec) in ((-15.4, -148.4, "yule_map"), (15.4, -148.4, "yule_poster_heat")):
        b.box([x, 3.4, z], [0.6, 6.8, 0.6], GREEN_DK)
        b.box([x, 6.4, z - 0.4], [6.0, 6.0, 0.5], GREEN_DK)
        _panel(b, "z-", z - 0.65, x - 2.6, x + 2.6, 3.8, 9.0, WHITE, dec, 0.12)
    # the candy fence, out to the pond on one side and the gully on the other
    for (a, c) in ((-134.0, -106.0), (-90.0, -36.0), (52.0, 90.0), (106.0, 138.0)):
        n = max(1, int(round((c - a) / 14.0)))
        for k in range(n):
            ua, uc = a + (c - a) * k / n, a + (c - a) * (k + 1) / n
            _wrap(b.box([(ua + uc) / 2.0, 1.7, zc], [uc - ua, 3.4, 0.9], WHITE, decal="yule_kerb_x"))
            _candy(b, ua + 0.6, zc - 0.9, 0.0, 5.4, 1.1)
        b.box([(a + c) / 2.0, 3.6, zc], [c - a, 0.5, 1.5], GREEN)
    # the chimney: brick, open at the top, and a stair down inside it
    room_walls(b, ch, 2.0, 0.0, 15.0, BRICK, doors={"z-": [(g[0], g[1], 10.0)]})
    for side, at, lo, hi, gp in (("x-", ch[0], ch[2], ch[3], []), ("x+", ch[1], ch[2], ch[3], []), ("z+", ch[3], ch[0], ch[1], []),
                                 ("z-", ch[2], ch[0], ch[1], [(g[0], g[1], 10.0)])):
        _clad(b, side, at, lo + 0.3, hi - 0.3, 0.1, 13.2, BRICK, "bricks", gp, 9.0, 0.2)
    _band(b, ch, 13.2, 1.4, GINGER_DK, 0.9)
    room_walls(b, (ch[0] - 1.0, ch[1] + 1.0, ch[2] - 1.0, ch[3] + 1.0), 3.2, 15.0, 16.0, SNOW)
    _drips(b, "z-", ch[2] - 1.0, ch[0] - 0.6, ch[1] + 0.6, 15.4, rng, SNOW, 2.8, 2.4)
    wall_sign(b, (g[0] + g[1]) / 2.0, 11.7, ch[2] - 0.6, 13.0, 1.9, sign_decal("STAFF: USE CHIMNEY", "#f2b01e", "#26222c", 6.8), "z-", "#f2b01e")
    barrel_spot(b, -26.0, 0.3, -160.0)
    supply_ammo(b, 28.0, 0.3, -178.0, "z-")


# =========================================================== the car park
SNOWMEN: List[Tuple[float, float, float]] = []


def _carpark(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The car park: three rows named HO, a coach from the retirement home,
    and a sea of inflatable snowmen that nobody ever switched off.  Each has
    a fan box under it you can stand behind; the rest of him is a rig."""
    x0, x1, z0, z1 = PARK
    s.lay(PARK, 0.2, TAR, studs=True)
    rows = (-200.0, -226.0, -252.0)
    for z in rows:
        for k in range(17):
            x = -44.0 + k * 19.0
            if x < x1 - 6.0:
                b.box([x, 0.23, z], [0.5, 0.06, 15.0], WHITE, collide=False)
        b.box([(x0 + x1) / 2.0, 0.23, z - 7.8], [x1 - x0 - 12.0, 0.06, 0.5], GOLD, collide=False)
    cars = ((-34.4, 0, RED, "z"), (22.6, 0, "#2450b0", "z"), (98.6, 0, BUTTER, "z"), (174.6, 0, MINT, "z"), (250.6, 0, PINK, "z"),
            (-15.4, 1, SKYB, "z"), (79.6, 1, "#8a2a24", "z"), (212.6, 1, WHITE, "z"), (41.6, 2, GREEN, "z"), (136.6, 2, "#7a3ab8", "z"),
            (231.6, 2, "#d8742a", "z"))
    for k, (x, r, c, al) in enumerate(cars):
        car(b, x, rows[r], al, c, 11.0, False, 0.2)
        if k % 3 == 0:                      # a tree home on the roof, on the wrong day
            b.box([x, 0.2 + 5.7, rows[r] - 0.5], [2.6, 1.6, 7.0], PINE)
            b.box([x, 0.2 + 5.7, rows[r] + 4.2], [1.4, 1.0, 2.4], PINE_HI)
        elif k % 3 == 1:                    # felt antlers on the windows
            for sgn in (-1.0, 1.0):
                b.box([x + sgn * 2.0, 0.2 + 5.7, rows[r] - 0.6], [0.4, 1.8, 0.4], "#8a5a2a")
                b.box([x + sgn * 2.5, 0.2 + 5.9, rows[r] - 0.6], [0.9, 0.4, 0.4], "#8a5a2a")
            b.box([x, 0.2 + 2.0, rows[r] + 5.8], [1.0, 1.0, 0.6], RED)
    # the coach
    cx, cz = 172.0, -238.8
    b.box([cx, 0.2 + 4.9, cz], [36.0, 7.6, 8.0], WHITE)
    b.box([cx, 0.2 + 0.7, cz], [33.0, 1.4, 6.6], "#26222c")
    b.box([cx, 0.2 + 8.9, cz], [35.0, 0.6, 7.2], RED)
    for sgn in (-1.0, 1.0):
        b.box([cx + 1.0, 0.2 + 6.4, cz + sgn * 4.05], [30.0, 2.6, 0.12], "#1f2a44", collide=False)
        b.box([cx, 0.2 + 3.4, cz + sgn * 4.05], [35.6, 1.2, 0.12], RED, collide=False)
        for dx in (-12.0, 11.0):
            b.cyl([cx + dx, 0.2 + 1.5, cz + sgn * 3.7], [3.0, 0.9, 3.0], "#16141c", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    wall_sign(b, cx, 0.2 + 4.6, cz + 4.35, 22.0, 1.5, sign_decal("SUNSET PINES SENIORS' TOUR", WHITE, "#2450b0", 14.6), "z+", WHITE)
    # the lamps, each with its row's name
    for k, (x, z) in enumerate(((-6.0, -213.0), (117.0, -213.0), (241.0, -213.0), (-6.0, -266.0), (117.0, -266.0), (241.0, -266.0))):
        slab(b, rect(x - 2.6, x + 2.6, z - 2.6, z + 2.6), 1.2, 1.0, WHITE)
        _cane(b, x, z, 0.2, 17.0, "z+" if k < 3 else "z-", RED if k % 2 else GREEN)
        wall_sign(b, x, 9.6, z - 0.9, 5.0, 2.6, sign_decal("ROW HO", GREEN_DK, WHITE, 1.9), "z-", GREEN_DK)
    # islands of baked turf with palms in tinsel
    for (x, z) in ((56.0, -239.0), (-34.0, -239.0), (206.0, -213.0), (150.0, -213.0)):
        slab(b, rect(x - 8.0, x + 8.0, z - 3.6, z + 3.6), 1.0, 0.8, WHITE)
        slab(b, rect(x - 7.2, x + 7.2, z - 2.8, z + 2.8), 1.5, 0.5, GRASS_GR, studs=True, material="grass")
        _palm(b, x, z, 1.5, 15.0 + (x % 7), rng, 0.6 if z < -230.0 else -0.5)
    # the snowmen: where, and how big
    del SNOWMEN[:]
    for (x, z, sc) in ((-46.0, -192.0, 1.0), (4.0, -196.0, 1.25), (58.0, -196.0, 0.9), (74.0, -203.0, 1.1), (128.0, -196.0, 1.3),
                       (152.0, -198.0, 0.85), (196.0, -197.0, 1.15), (226.0, -199.0, 1.0), (264.0, -204.0, 1.2),
                       (12.0, -224.0, 0.9), (32.0, -222.0, 1.15), (106.0, -226.0, 1.35), (56.0, -224.6, 0.8), (128.0, -228.0, 0.95),
                       (240.0, -226.0, 1.2), (264.0, -232.0, 0.9), (-48.0, -222.0, 1.2),
                       (-30.0, -254.0, 1.3), (4.0, -250.0, 1.0), (20.0, -256.0, 0.85), (66.0, -252.0, 1.2), (92.0, -250.0, 1.0),
                       (112.0, -250.0, 0.8), (160.0, -256.0, 1.25), (184.0, -254.0, 0.95), (204.0, -250.0, 1.15), (262.0, -258.0, 1.1)):
        SNOWMEN.append((x, z, sc))
        b.box([x, 0.2 + 0.9 * sc, z], [3.0 * sc, 1.8 * sc, 3.0 * sc], "#3a3f4a", material="metal")
        b.cyl([x + 1.6 * sc, 0.2 + 0.9 * sc, z], [1.4 * sc, 0.3, 1.4 * sc], "#aab4c2", r=[0.0, 0.0, math.pi / 2.0], collide=False)
    for (x, z) in ((44.0, -192.0), (190.0, -266.0), (88.0, -238.0), (-24.0, -211.0)):
        barrel_spot(b, x, 0.2, z)
    supply_ammo(b, 128.0, 0.2, -243.0, "z+")
    supply_med(b, 74.0, 0.2, -268.0, "z+")


# ============================================================== the motel
def _motel(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The Noel Motel, which has no room: two floors of doors, a gallery, an
    office, and a pool somebody filled with snow."""
    x0, x1, z0, z1 = MOTEL
    s.reserve(rect(x0, x1, z0, z1 + 9.0))
    n = 6
    w = (x1 - x0) / n
    wallc = "#7ac8c0"
    open_down, open_up = (0, 2, 4, 5), (1, 3, 5)
    fl2 = 11.4
    slab(b, rect(x0, x1, z1, z1 + 9.0), 0.4, 0.4, "#d8b8a8", studs=True)
    # ---- both floors of rooms
    for lvl, (y, opens) in enumerate(((0.0, open_down), (fl2, open_up))):
        doors = {"z+": [(x0 + w * k + 2.2, x0 + w * k + 10.8, y + (9.0 if lvl else 8.8)) for k in range(n) if k in opens]}
        wins = {"z+": [(x0 + w * k + 12.2, x0 + w * k + 16.0, y + 3.4, y + 8.0) for k in range(n) if k in opens]}
        building(b, MOTEL, y, fl2 - 0.8 - y if lvl == 0 else 11.0, wallc if lvl == 0 else PINK, doors=doors, windows=wins, glass=True,
                 roof=False, lights="", floor_colour="#a8646a" if lvl == 0 else "")
        for a, c, _h in doors["z+"]:
            if lvl == 0:
                threshold(b, MOTEL, "z+", (a, c))
        for k in range(1, n):
            wall(b, "z", x0 + w * k, 1.0, z0 + 2.0, z1 - 2.0, y, fl2 - 0.8 if lvl == 0 else y + 11.0, CREAM)
        f = FLOOR if lvl == 0 else fl2
        for k in range(n):
            xa = x0 + w * k + (2.0 if k == 0 else 0.5)
            if k in opens:
                # a bed, a lamp, a picture; and one thing in each that does not belong
                b.box([xa + 12.0, f + 1.2, z0 + 6.4], [6.0, 2.4, 8.0], WHITE)
                b.box([xa + 12.0, f + 2.6, z0 + 5.6], [6.2, 0.5, 6.4], [RED, GREEN, "#2450b0"][k % 3])
                b.box([xa + 12.0, f + 2.4, z0 + 2.6], [6.6, 4.8, 0.8], WOOD_DARK)
                if (lvl, k) != (0, 2):
                    b.box([xa + 3.0, f + 1.3, z0 + 3.6], [3.4, 2.6, 2.6], WOOD)
                    b.box([xa + 3.0, f + 3.6, z0 + 3.6], [1.4, 2.0, 1.4], LIT, material="neon")
                strip_light(b, xa + 7.4, z0 + 11.0, fl2 - 0.8 if lvl == 0 else fl2 + 11.0, 8.0, "x", LIT)
            else:
                b.box([x0 + w * k + 6.2, y + 4.3 + (0.4 if lvl == 0 else 0.0), z1 + 0.2], [6.0, 8.2, 0.4], [RED, GREEN][k % 2])
                b.box([x0 + w * k + 8.4, y + 4.4, z1 + 0.5], [0.5, 0.5, 0.4], GOLD, material="metal", collide=False)
                _window(b, "z+", z1, x0 + w * k + 13.6, y + 6.0, 4.4, 5.0, "yule_win_elf" if k == 3 else "yule_win_warm", WHITE, flat=True)
    slab(b, rect(x0, x1, z0, z1), fl2, 0.8, "#a8646a", studs=True)
    supply_ammo(b, x0 + w * 2 + 4.6, FLOOR, z0 + 4.4, "z+")
    supply_med(b, x0 + w * 3 + 14.6, fl2, z1 - 5.0, "x-")
    # ---- the gallery and its two stairs
    gal = rect(x0, x1, z1, z1 + 7.6)
    slab(b, gal, fl2, 0.8, "#d8b8a8", studs=True)
    for k in range(n + 1):
        x = min(max(x0 + w * k, x0 + 0.7), x1 - 0.7)
        _candy(b, x, z1 + 6.8, 0.4, fl2 - 0.8, 1.2, RED if k % 2 else GREEN)
        _candy(b, x, z1 + 6.8, fl2, fl2 + 11.0, 1.2, RED if k % 2 else GREEN)
    _rail(b, "x", z1 + 7.25, x0 + 0.4, x1 - 0.4, fl2, RED)
    for sgn, xe in ((-1.0, x0), (1.0, x1)):
        _open_stair(b, "x", xe + sgn * 21.0, xe, z1, z1 + 7.6, 0.0, fl2, WOOD_LIGHT, 1.45, (RED, RED))
        for k in range(2):
            b.box([xe + sgn * (4.0 + 6.0 * k), (fl2 - 3.2 * (k + 1)) / 2.0, z1 + 3.8], [1.2, fl2 - 3.2 * (k + 1) - 1.0, 1.2], TIMBER)
    slab(b, (x0 - 1.0, x1 + 1.0, z0 - 0.4, z1 + 8.4), fl2 + 12.2, 1.2, SNOW, studs=True)
    _band(b, (x0 - 1.0, x1 + 1.0, z0 - 0.4, z1 + 8.4), fl2 + 10.9, 1.0, GREEN, 0.5, sides=("z+", "x-", "x+"))
    _drips(b, "z+", z1 + 8.4, x0, x1, fl2 + 11.4, rng, SNOW, 6.0, 1.8)
    for k in range(4):
        strip_light(b, x0 + 14.0 + 27.0 * k, z1 + 3.6, fl2 - 0.8, 14.0, "x", LIT)
    # ---- the pool, the loungers, the sign on its mast
    px0, px1, pz0, pz1 = POOL
    slab(b, POOL, -0.5, 1.6, SNOW, studs=True)
    room_walls(b, (px0 - 2.4, px1 + 2.4, pz0 - 2.4, pz1 + 2.4), 2.4, 0.0, 0.5, "#7fc4f2")
    s.reserve((px0 - 2.4, px1 + 2.4, pz0 - 2.4, pz1 + 2.4))
    for (dx, dz, h) in ((-8.0, 2.0, 1.4), (4.0, -4.0, 2.2), (9.0, 4.0, 1.0)):
        slab(b, rect(px0 + 15.0 + dx - 3.0, px0 + 15.0 + dx + 3.0, pz0 + 10.0 + dz - 2.4, pz0 + 10.0 + dz + 2.4), -0.5 + h, h, SNOW_SH, studs=True)
    b.cyl([-196.0, 0.3, -218.0], [4.6, 1.3, 4.6], PINK)
    b.cyl([-196.0, 0.97, -218.0], [2.0, 0.06, 2.0], SNOW, collide=False)
    for k in range(4):
        x = px0 + 4.0 + k * 7.6
        b.box([x, 1.1, pz1 + 6.6], [2.8, 0.5, 6.0], [RED, WHITE][k % 2])
        b.box([x, 2.4, pz1 + 9.6], [2.8, 2.8, 0.5], [RED, WHITE][k % 2])
        b.box([x, 0.45, pz1 + 6.6], [2.0, 0.9, 4.0], WOOD_DARK)
    mx, mz = -144.0, -222.0
    b.box([mx, 1.0, mz], [7.0, 2.0, 7.0], BRICK)
    for dx in (-1.6, 1.6):
        b.box([mx, 17.0, mz + dx], [1.4, 30.0, 1.4], STEEL_DARK, material="metal")
    b.box([mx, 26.0, mz], [2.0, 14.0, 22.0], "#241a4a")
    b.box([mx, 15.4, mz], [2.0, 4.6, 15.0], "#241a4a")
    for sd, at in (("x+", mx + 1.0), ("x-", mx - 1.0)):
        board_letters(b, at, 29.6, mz, "NOEL", 5.6, "#241a4a", NEON_PNK, facing=sd)
        board_letters(b, at, 23.4, mz, "MOTEL", 4.8, "#241a4a", NEON_PNK, facing=sd)
        wall_sign(b, at + (0.36 if sd == "x+" else -0.36), 15.4, mz, 13.0, 3.4, sign_decal("NO ROOM", "#241a4a", NEON_RED, 3.8), sd, "#241a4a")
    b.box([mx, 34.6, mz], [0.8, 3.4, 3.4], GOLD, r=[DIAG, 0.0, 0.0], material="neon", collide=False)
    b.box([mx, 33.4, mz], [0.8, 1.2, 0.8], STEEL_DARK)
    # the office: a counter, a bell, a stable for one donkey (it is parked)
    of = rect(-258.0, -236.0, -238.0, -218.0)
    s.reserve(of)
    building(b, of, 0.0, 11.0, CREAM, doors={"x+": [(-233.0, -224.0, 9.0)], "z+": [(-250.0, -242.0, 9.0)]}, floor_colour="#8a5a4a",
             roof=False, lights="", windows={"z-": [(-252.0, -242.0, 3.4, 8.4)]}, glass=True)
    threshold(b, of, "x+", (-233.0, -224.0))
    threshold(b, of, "z+", (-250.0, -242.0))
    _gable(b, of, 11.0, RED_DK, "z", tiers=3, rise=1.6, over=1.2)
    _posts(b, of, 0.0, 11.0, GREEN, 1.6, 0.35)
    b.box([-250.0, FLOOR + 1.7, -229.0], [2.6, 3.4, 11.0], WOOD)
    b.box([-250.0, FLOOR + 3.6, -229.0], [3.2, 0.4, 11.6], WOOD_DARK)
    b.cyl([-250.0, FLOOR + 4.1, -227.0], [0.9, 0.6, 0.9], GOLD, material="metal")
    _panel(b, "x+", -256.0, -234.0, -224.0, 4.0, 9.0, WOOD_DARK, "yule_pigeon", 0.2)
    strip_light(b, -246.0, -228.0, 11.0, 12.0, "z", LIT)
    _letters(b, -236.0, 9.9, -228.5, "OFFICE", 1.5, "x+")
    supply_ammo(b, -240.6, FLOOR, -221.6, "z-")
    barrel_spot(b, -166.0, 0.3, -201.0)


# ================================================= the giant by the road
def _giant(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The World's Largest Reindeer (it was, in 1987): plaster on a frame,
    half repainted, with the painters' scaffold still up its side -- and
    from its back you can see the whole park."""
    x0, x1, z0, z1 = GIANT
    zc = (z0 + z1) / 2.0
    fur, belly, dark = "#a8642e", "#e2c49a", "#6a3c1c"
    primer = "#d8d0c8"
    s.reserve(rect(-124.0, -78.0, -222.0, -190.0))
    b.box([-104.0, 0.7, zc], [36.0, 1.4, 18.0], STONE, studs=True)
    for (x, dz) in ((x0 + 3.0, -3.6), (x0 + 3.0, 3.6), (x1 - 3.0, -3.6), (x1 - 3.0, 3.6)):
        back = x < -104.0
        b.box([x, 1.4 + 1.4, zc + dz], [4.6, 2.8, 4.6], "#2a1c14")
        b.box([x, 1.4 + 9.0, zc + dz], [3.8, 12.4, 3.8], primer if back else fur)
    b.box([(x0 - 104.0) / 2.0, 21.0, zc], [-104.0 - x0, 10.0, z1 - z0], primer)
    b.box([(x1 - 104.0) / 2.0, 21.0, zc], [x1 + 104.0, 10.0, z1 - z0], fur)
    b.box([-104.0, 15.7, zc], [24.0, 0.7, z1 - z0 - 3.0], belly)
    b.box([(x0 + x1) / 2.0, 26.1, zc], [10.0, 0.4, z1 - z0 + 0.6], RED, studs=True)          # the saddle blanket
    for sgn in (-1.0, 1.0):
        b.box([(x0 + x1) / 2.0, 22.0, zc + sgn * ((z1 - z0) / 2.0 + 0.2)], [10.0, 7.8, 0.4], RED)
        b.box([(x0 + x1) / 2.0, 18.4, zc + sgn * ((z1 - z0) / 2.0 + 0.3)], [10.6, 0.8, 0.6], GOLD, material="metal")
    b.box([x0 - 1.2, 23.6, zc], [2.4, 4.0, 3.4], WHITE)                                    # the tail
    # neck, collar, head, antlers
    b.box([x1 + 0.6, 29.6, zc], [6.4, 12.0, 6.4], fur)
    b.box([x1 + 0.6, 27.6, zc], [7.2, 1.8, 7.2], RED)
    for dz in (-2.4, 0.0, 2.4):
        b.box([x1 + 4.4, 26.8, zc + dz], [0.8, 1.6, 1.4], GOLD, material="metal")
    b.box([x1 + 4.4, 38.0, zc], [12.0, 7.0, 7.0], fur)
    b.box([x1 + 10.6, 36.4, zc], [4.0, 4.4, 5.4], belly)
    b.sphere([x1 + 13.4, 37.8, zc], [3.6, 3.6, 3.6], NEON_RED, material="neon")
    for sgn in (-1.0, 1.0):
        b.box([x1 + 6.4, 39.4, zc + sgn * 3.56], [1.6, 2.0, 0.2], "#16121a", collide=False)
        b.box([x1 + 0.4, 40.6, zc + sgn * 5.0], [2.0, 1.6, 4.0], dark)
        b.box([x1 + 1.6, 45.6, zc + sgn * 3.0], [1.4, 8.4, 1.4], "#d8b98a")
        b.box([x1 + 1.6, 47.0, zc + sgn * 6.0], [1.3, 1.3, 5.4], "#d8b98a")
        b.box([x1 + 1.6, 50.4, zc + sgn * 8.2], [1.3, 6.4, 1.3], "#d8b98a")
        b.box([x1 + 4.2, 49.0, zc + sgn * 3.0], [4.4, 1.2, 1.2], "#d8b98a")
        b.box([x1 + 6.0, 51.0, zc + sgn * 3.0], [1.2, 4.0, 1.2], "#d8b98a")
    # the scaffold: up one way, back the other, on to its back
    top = 26.0
    _open_stair(b, "x", -112.0, -90.0, -198.0, -190.4, 0.0, 13.0, WOOD_LIGHT, 1.45, ("#f2b01e", "#f2b01e"))
    slab(b, rect(-90.0, -81.6, -206.0, -190.4), 13.0, 0.7, WOOD_LIGHT, studs=True)
    _open_stair(b, "x", -90.0, -112.0, -206.0, -198.4, 13.0, top, WOOD_LIGHT, 1.45, ("#f2b01e", "#f2b01e"))
    slab(b, rect(-120.6, -112.0, -206.0, -198.4), top, 0.7, WOOD_LIGHT, studs=True)
    _rail(b, "z", -81.95, -205.8, -190.6, 13.0, "#f2b01e")
    _rail(b, "x", -190.75, -89.8, -82.4, 13.0, "#f2b01e")
    _rail(b, "x", -205.65, -89.8, -82.4, 13.0, "#f2b01e")
    _rail(b, "x", -198.75, -120.4, -112.2, top, "#f2b01e")
    _rail(b, "z", -120.25, -205.8, -199.2, top, "#f2b01e")
    for (x, z, h) in ((-120.0, -199.0, top), (-112.6, -199.0, top), (-120.0, -205.4, top), (-112.6, -205.4, top), (-82.2, -205.4, 13.0),
                      (-82.2, -191.0, 13.0), (-89.4, -191.0, 13.0), (-89.4, -205.4, 13.0)):
        b.box([x, (h - 0.7) / 2.0, z], [0.8, h - 0.7, 0.8], STEEL, material="metal")
    for (a, c) in (((-120.0, 1.0, -199.0), (-112.6, 24.0, -199.0)), ((-82.2, 1.0, -205.4), (-82.2, 12.0, -191.0)),
                   ((-89.4, 1.0, -191.0), (-82.2, 12.0, -191.0))):
        _beam(b, a, c, 0.5, 0.5, STEEL)
    for sgn in (-1.0, 1.0):                 # a rope along its back
        at = zc + sgn * ((z1 - z0) / 2.0 - 0.35)
        if sgn < 0:
            _rail(b, "x", at, x0 + 0.4, x1 - 3.0, top, RED)
        else:
            _rail(b, "x", at, -111.6, x1 - 3.0, top, RED)
    _rail(b, "z", x0 + 0.35, z0 + 0.8, z1 - 0.8, top, RED)
    for (x, c) in ((-116.0, primer), (-114.0, fur)):
        b.cyl([x, top + 0.8, -203.0], [1.6, 1.6, 1.6], c)
    wall_sign(b, -104.0, 6.2, z0 - 3.4, 24.0, 4.0, sign_decal("WORLD'S LARGEST REINDEER (1987)", GREEN_DK, GOLD, 6.0), "z-", GREEN_DK)
    for x in (-114.0, -94.0):
        b.box([x, 2.8, z0 - 2.8], [0.9, 5.6, 0.9], WHITE)
    supply_ammo(b, -98.0, top, zc - 2.6, "z+")
    barrel_spot(b, -72.0, 0.0, -200.0)
# ============================================================== the gully
STRATA = ((-12.0, -8.4, "#9a4a48"), (-8.4, -4.6, "#b86a52"), (-4.6, -0.6, "#d0905e"))


def _gully(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The coaster gully: a real one, red rock, twelve feet down.  Stairs in
    at either end, the staff tunnel out of both sides, the staff bridge over
    it, and everything that ever fell off the coaster at the bottom."""
    x0, x1, z0, z1 = GULLY
    floor = "#c08a5e"
    slab(b, GULLY, GF, 1.0, floor, studs=True)
    for y0, y1, c in STRATA:
        # the tunnel's mouths, both sides
        for x in (x0 - 0.5, x1 + 0.5):
            wall(b, "z", x, 1.0, z0 - 1.0, z1 + 1.0, y0, y1, c, gaps=[(MAIN[2], MAIN[3], max(UC, y0))])
        for z, st in ((z0 - 0.5, GUL_S), (z1 + 0.5, GUL_N)):
            wall(b, "x", z, 1.0, x0, x1, y0, y1, c, gaps=[(st[0], st[1], 99.0)])
        for st in (GUL_S, GUL_N):
            for x in (st[0] - 0.5, st[1] + 0.5):
                za, zc = (st[2], st[3] - 1.0) if st is GUL_S else (st[2] + 1.0, st[3])
                wall(b, "z", x, 1.0, za, zc, y0, y1, c)
    flight(b, "z", GUL_S[2], GUL_S[3], GUL_S[0], GUL_S[1], 0.0, GF, "#b07a56", fill=GF - 1.0, rise=1.4)
    flight(b, "z", GUL_N[3], GUL_N[2], GUL_N[0], GUL_N[1], 0.0, GF, "#b07a56", fill=GF - 1.0, rise=1.4)
    # shelves of rock along the sides, never in front of a tunnel
    k = 0
    for sgn, at in ((1.0, x0), (-1.0, x1)):
        z = z0 + 4.0
        while z < z1 - 10.0:
            d = rng.uniform(9.0, 17.0)
            if not (z < MAIN[3] + 3.0 and z + d > MAIN[2] - 3.0) and k % 3 != 2:
                w, h = rng.uniform(3.0, 5.6), rng.uniform(2.4, 7.6)
                slab(b, (*sorted((at, at + sgn * w)), z, z + d), GF + h, h, "#a85a4c" if k % 2 else "#b06650", studs=True)
                slab(b, (*sorted((at, at + sgn * w * 0.55)), z + 1.4, z + d - 1.8), GF + h + 2.4, 2.4, "#c47c58", studs=True)
            z += d + rng.uniform(1.0, 5.0)
            k += 1
    # the trickle down the middle, planks over it
    for j in range(7):
        za = z0 + 6.0 + j * 27.0
        b.box([153.0 + (1.8 if j % 2 else -1.8), GF + 0.06, za + 13.0], [3.6, 0.12, 27.4], "#58c4e8", material="glass", alpha=0.7, collide=False)
    # what fell: a bauble, a plywood reindeer, half a sleigh, hats
    b.sphere([159.0, GF + 2.0, 44.0], [8.0, 8.0, 8.0], RED, material="metal")
    b.cyl([159.0, GF + 6.0, 44.0], [2.2, 1.4, 2.2], GOLD, material="metal")
    b.box([146.6, GF + 1.6, 12.0], [5.0, 3.2, 8.0], RED, studs=True)
    b.box([146.6, GF + 4.0, 8.8], [5.0, 1.8, 1.4], RED_DK)
    for sx in (-2.2, 2.2):
        b.box([146.6 + sx, GF + 0.4, 12.6], [0.5, 0.8, 10.0], GOLD, material="metal")
    b.box([161.6, GF + 2.6, -80.0], [8.0, 5.0, 0.6], "#d8b98a", alpha=0.0)
    b.box([161.6, GF + 3.3, -79.95], [8.4, 8.4, 0.12], WHITE, alpha=-1.0, decal="yule_deer_red", collide=False)
    b.box([161.6, GF + 3.36, -80.14], [8.4, 8.4, 0.12], WHITE, r=[0.0, math.pi, 0.0], alpha=-1.0, decal="yule_deer_half", collide=False)
    for (x, z, c) in ((150.0, -96.0, RED), (156.6, -62.0, GREEN), (148.0, 60.0, RED), (152.0, -8.0, GOLD)):
        b.box([x, GF + 0.2, z], [2.0, 0.4, 1.6], c, collide=False)
    for z in (-90.0, -66.0, -26.0, 0.0, 26.0, 52.0, 74.0):      # work lights on the walls
        for sgn, at in ((1.0, x0), (-1.0, x1)):
            if (int(z) // 2 + (0 if sgn > 0 else 1)) % 2 == 0:
                b.box([at + sgn * 0.5, -3.0, z], [1.0, 1.4, 2.4], STEEL_DARK, material="metal")
                b.box([at + sgn * 1.1, -3.1, z], [0.3, 1.0, 1.9], LIT, material="neon", collide=False)
    # the staff bridge
    deck = rect(134.0, 172.0, -23.0, -13.0)
    slab(b, deck, 0.7, 0.7, STAFF, studs=True)
    for z in (deck[2] + 0.4, deck[3] - 0.4):
        _rail(b, "x", z, deck[0] + 0.2, deck[1] - 0.2, 0.7, "#f2b01e")
    for x in (146.0, 160.0):
        for z in (-21.0, -15.0):
            b.box([x, (GF + 0.0) / 2.0, z], [1.6, -GF, 1.6], STEEL_DARK, material="metal")
    wall_sign(b, 133.4, 6.6, -18.0, 11.0, 2.0, sign_decal("NO SINGING ON BRIDGE", "#f2b01e", "#26222c", 5.5), "x-", "#f2b01e")
    for z in (-23.2, -12.8):
        b.box([133.4, 4.0, z], [0.8, 8.0, 0.8], STEEL_DARK)
    barrel_spot(b, 158.0, GF, -30.0)
    barrel_spot(b, 150.0, GF, 34.0)
    supply_ammo(b, 164.6, GF, -57.0, "x-")


# ============================================================ the coaster
TRACK = ((224.0, 6.4, 6.0), (224.0, 6.4, 30.0), (224.0, 7.6, 44.0), (224.0, 24.4, 74.0), (224.0, 41.4, 103.0), (222.0, 43.2, 113.0),
         (213.0, 40.0, 119.0), (205.6, 28.0, 107.0), (203.0, 15.4, 86.0), (200.0, 11.0, 64.0), (195.0, 15.0, 44.0), (184.0, 21.0, 28.0),
         (167.0, 20.0, 16.0), (151.0, 16.0, 4.0), (145.6, 13.4, -14.0), (152.0, 14.4, -33.0), (171.0, 17.0, -43.0), (191.0, 14.4, -42.0),
         (208.0, 10.0, -33.0), (220.0, 7.0, -16.0))
CREST = 40.0
LIFT = rect(229.0, 238.4, 44.0, 104.0)


def track_path() -> List[Point]:
    return _even(_smooth(TRACK, 10), 2.4)


def _coaster(b: Area, s: Surfaces, rng: random.Random) -> None:
    """Blitzen's Drop: the station, the lift hill with its stair beside it
    (you may climb it: everybody does), the crest, the drop, the turn out
    over the gully and home.  The train is a rig."""
    path = _even(_smooth(TRACK, 10), 6.2)
    n = len(path)
    for k in range(n):
        p, q = path[k], path[(k + 1) % n]
        _beam(b, p, q, 3.4, 0.3, WHITE, alpha=-1.0, decal="yule_track")
        _wrap(b.parts[-1])
        _beam(b, p, q, 0.9, 0.8, RED if k % 2 else RED_DK, up=-0.6)
    # the trestle: bents of two legs under it, shorter where it is lower
    for k in range(0, n, 2):
        x, y, z = path[k]
        qx, _qy, qz = path[(k + 1) % n]
        if y < 9.0:
            continue
        foot = GF if (GULLY[0] < x < GULLY[1] and GULLY[2] < z < GULLY[3]) else 0.0
        if 186.0 < x < 198.0 and 103.0 < z < 115.0:
            continue
        ang = math.atan2(qx - x, qz - z)
        ox, oz = math.cos(ang) * 2.4, -math.sin(ang) * 2.4
        for sgn in (-1.0, 1.0):
            lx, lz = x + sgn * ox, z + sgn * oz
            if LIFT[0] - 1.0 < lx < LIFT[1] + 1.0 and LIFT[2] - 1.0 < lz < 118.0:
                lx = LIFT[0] - 1.4
            if 134.0 < lx < 172.0 and -25.0 < lz < -11.0 or (MAIN[2] - 2.0 < lz < MAIN[3] + 2.0 and lx < 172.0):
                continue
            if ST_BACK[0] - 2.0 < lx < ST_BACK[1] + 2.0 and ST_BACK[2] - 2.0 < lz < ST_BACK[3] + 2.0:
                continue
            b.box([lx, (foot + y - 1.0) / 2.0, lz], [1.1, y - 1.0 - foot, 1.1], WHITE)
        _beam(b, (x - ox, y - 1.4, z - oz), (x + ox, y - 1.4, z + oz), 0.8, 0.8, WHITE)
        if y - foot > 22.0:
            _beam(b, (x - ox, y - 12.0, z - oz), (x + ox, y - 3.0, z + oz), 0.6, 0.6, WHITE)
            _beam(b, (x - ox, y - 3.0, z - oz), (x + ox, y - 12.0, z + oz), 0.6, 0.6, WHITE)
    # ---- the lift hill's stair and the crest
    _open_stair(b, "z", LIFT[2], LIFT[3], LIFT[0], LIFT[1], 4.0, CREST, WOOD_LIGHT, 1.45, (RED, GREEN))
    for k in range(6):
        z = 50.0 + 10.0 * k
        top = 4.0 + (z - 44.0) * 0.6 - 0.8
        b.box([LIFT[1] - 0.6, top / 2.0, z], [1.1, top, 1.1], WHITE)
        if k:
            _beam(b, (LIFT[1] - 0.6, 1.0, z - 10.0), (LIFT[1] - 0.6, top - 1.0, z), 0.6, 0.6, WHITE)
    crest = rect(227.6, 248.0, 104.0, 118.0)
    slab(b, crest, CREST, 1.0, WOOD_LIGHT, studs=True)
    _rail(b, "z", crest[1] - 0.35, crest[2] + 0.2, crest[3] - 0.2, CREST, RED)
    _rail(b, "x", crest[2] + 0.35, LIFT[1] + 0.4, crest[1] - 0.8, CREST, RED)
    _rail(b, "x", crest[3] - 0.35, 239.0, crest[1] - 0.8, CREST, RED)
    _rail(b, "z", crest[0] + 0.35, crest[2] + 0.2, crest[3] - 0.2, CREST, RED)
    for (x, z) in ((247.0, 105.0), (247.0, 117.0), (239.6, 105.0), (239.6, 117.0)):
        b.box([x, (CREST - 1.0) / 2.0, z], [1.4, CREST - 1.0, 1.4], WHITE)
    for y in (10.0, 20.0, 30.0):
        b.box([243.3, y, 105.0], [6.4, 0.8, 0.8], WHITE)
        b.box([247.0, y, 111.0], [0.8, 0.8, 11.0], WHITE)
    supply_ammo(b, 243.4, CREST, 114.6, "z-")
    wall_sign(b, 233.2, CREST + 7.6, 104.8, 10.4, 2.4, sign_decal("PLEASE SCREAM QUIETLY", RED, WHITE, 4.2), "z-", RED)
    for x in (228.6, 238.8):
        b.box([x, CREST + 4.4, 104.8], [0.6, 8.8, 0.6], WHITE)
    # ... and down the far side of it to the iceberg's shoulder
    _open_stair(b, "z", 142.0, 118.0, 229.0, 238.4, PTOP, CREST, WOOD_LIGHT, 1.45, (GREEN, RED))
    slab(b, rect(229.0, 238.4, 142.0, 188.0), PTOP, 1.0, WOOD_LIGHT, studs=True)
    for x in (229.35, 238.05):
        _rail(b, "z", x, 142.2, 187.8, PTOP, RED)
    for (z, y0) in ((130.0, 0.0), (143.0, 0.0), (158.0, 7.0), (178.0, 21.0)):
        for x in (230.0, 237.4):
            h = PTOP - 1.0 if z > 135.0 else 33.6
            b.box([x, (y0 + h) / 2.0, z], [1.3, h - y0, 1.3], WHITE)
    # ---- the station
    plat = rect(227.0, 250.0, -2.0, 44.0)
    s.reserve(rect(218.0, 258.0, -20.0, 44.0))
    slab(b, plat, 4.0, 4.0, "#b98a5a", studs=True)
    slab(b, rect(221.4, 227.0, -14.0, 44.0), 4.4, 4.4, STONE_DK)
    flight(b, "z", -10.0, -2.0, 230.0, 246.0, 0.0, 4.0, WOOD, fill=0.0, rise=1.4)
    flight(b, "x", 258.0, 250.0, 14.0, 26.0, 0.0, 4.0, WOOD, fill=0.0, rise=1.4)
    for (x, z) in ((229.0, 1.0), (229.0, 21.0), (229.0, 41.0), (248.4, 1.0), (248.4, 30.0), (248.4, 41.0)):
        _candy(b, x, z, 4.0, 17.0, 1.5)
    roof = rect(219.0, 252.0, -4.0, 42.6)
    slab(b, roof, 17.8, 0.8, GREEN_DK)
    for k in range(3):
        i = 3.6 * (k + 1)
        slab(b, (roof[0] + i, roof[1] - i, roof[2] + i, roof[3] - i), 17.8 + 1.5 * (k + 1), 1.5, SNOW if k % 2 == 0 else GREEN)
    b.box([218.4, 16.6, 19.0], [0.8, 4.4, 40.0], RED_DK)
    b.box([218.2, 19.0, 19.0], [1.6, 0.6, 41.0], SNOW)
    _letters(b, 218.0, 16.6, 19.0, "BLITZEN'S DROP", 3.0, "x-")
    for z in (8.0, 30.0):
        strip_light(b, 239.0, z, 17.0, 16.0, "x", LIT)
    for k in range(3):
        b.box([241.0, 5.6, 7.0 + k * 8.0], [9.0, 3.2, 0.5], STEEL, material="metal")
    b.box([246.4, 7.0, 34.0], [4.0, 6.0, 5.0], GREEN)
    _panel(b, "x-", 244.4, 32.0, 36.0, 6.8, 9.2, "#4a5058", "yule_panel", 0.14)
    b.box([233.0, 4.0 + 3.6, 2.6], [0.6, 7.2, 0.6], WHITE)
    b.box([233.0, 4.0 + 5.4, 2.2], [3.4, 1.0, 0.3], RED)
    wall_sign(b, 233.0, 4.0 + 7.4, 2.2, 6.6, 2.4, sign_decal("YOU MUST BE THIS JOLLY TO RIDE", WHITE, RED, 2.75), "z-", WHITE)
    supply_med(b, 246.8, 4.0, 4.0, "z+")
    # ---- under the trestle: the elves' first-aid post, benches, palms
    aid = rect(174.0, 194.0, 62.0, 84.0)
    s.reserve(aid)
    building(b, aid, 0.0, 10.6, WHITE, doors={"z-": [(180.0, 188.0, 9.0)], "x-": [(69.0, 77.0, 9.0)]}, floor_colour="#9ad0c0",
             roof=False, lights="", windows={"x+": [(68.0, 78.0, 3.4, 8.0)]}, glass=True)
    threshold(b, aid, "z-", (180.0, 188.0))
    threshold(b, aid, "x-", (69.0, 77.0))
    _gable(b, aid, 10.6, "#3aa884", "x", tiers=3, rise=1.5, over=1.2)
    _band(b, aid, 1.0, 1.4, "#3aa884", 0.4, gaps={"z-": [(180.0, 188.0)], "x-": [(69.0, 77.0)]})
    wall_sign(b, 184.0, 9.9, 61.2, 13.0, 1.5, sign_decal("ELF FIRST AID (GLITTER)", "#3aa884", WHITE, 8.6), "z-", "#3aa884")
    b.box([190.0, FLOOR + 1.2, 80.0], [3.4, 2.4, 7.0], WHITE)
    b.box([190.0, FLOOR + 2.6, 82.4], [3.0, 0.6, 1.8], "#9ad0c0")
    b.box([177.4, FLOOR + 2.6, 81.6], [3.4, 5.2, 2.4], "#9ad0c0")
    strip_light(b, 184.0, 73.0, 10.6, 12.0, "x", LIT)
    supply_med(b, 191.0, FLOOR, 66.4, "x-")
    for (x, z) in ((262.0, 60.0), (176.0, 6.0), (266.0, -6.0), (262.0, 96.0)):
        _palm(b, x, z, 0.0, 17.0 + (z % 5), rng, 0.4)
    for (x, z, al) in ((206.0, 40.0, "z"), (212.0, 78.0, "z"), (262.0, 80.0, "x")):
        _bench(b, x, z, 0.0, al, GREEN)
    s.lay(rect(196.0, 218.0, -18.0, 58.0), 0.3, "#d9808a", studs=True)
    s.lay(rect(172.0, 196.0, 28.0, 58.0), 0.3, "#c9a08a", studs=True)
    s.lay(rect(218.0, 270.0, 46.0, 128.0), 0.3, "#c9a08a", studs=True)
    barrel_spot(b, 208.0, 0.3, 20.0)
    barrel_spot(b, 258.0, 0.3, 112.0)


# ============================================================ the backlot
YARD = rect(172.0, 276.0, -146.0, -30.0)
SHED = rect(216.0, 268.0, -138.0, -96.0)
TRAILER = rect(178.0, 206.0, -136.0, -120.0)


def _backlot(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The backlot, where it is not Christmas: concrete, a prop shed with the
    parade float in it, the break room, washing lines of tights, reindeer
    with half their paint on."""
    s.reserve(ST_BACK)
    s.reserve(SHED)
    s.reserve(TRAILER)
    s.lay(YARD, 0.25, STAFF_DK, studs=True)
    # corrugated fence; three ways through it
    for (axis, at, lo, hi) in (("x", YARD[2], 172.0, 196.0), ("x", YARD[2], 210.0, 276.0), ("x", YARD[3], 172.0, 180.0),
                               ("x", YARD[3], 194.0, 216.0), ("x", YARD[3], 228.0, 276.0), ("z", YARD[0], -146.0, -104.0),
                               ("z", YARD[0], -92.0, -52.0), ("z", YARD[0], -40.0, -30.0)):
        n = max(1, int(round((hi - lo) / 9.0)))
        for k in range(n):
            a, c = lo + (hi - lo) * k / n, lo + (hi - lo) * (k + 1) / n
            p = [(a + c) / 2.0, 4.0, at] if axis == "x" else [at, 4.0, (a + c) / 2.0]
            b.box(p, [c - a, 8.0, 0.7] if axis == "x" else [0.7, 8.0, c - a], STAFF if k % 2 else "#a8a392")
            p = [a + 0.56, 4.2, at] if axis == "x" else [at, 4.2, a + 0.56]
            b.box(p, [1.0, 8.4, 1.2] if axis == "x" else [1.2, 8.4, 1.0], STAFF_DK)
    for (x, z, sd, txt) in ((187.0, YARD[3] + 0.8, "z+", "NOT CHRISTMAS PAST THIS POINT"), (203.0, YARD[2] - 0.8, "z-", "NOT CHRISTMAS PAST THIS POINT")):
        for dx in (-6.4, 6.4):
            b.box([x + dx, 6.0, z], [0.8, 12.0, 0.8], STEEL_DARK)
        wall_sign(b, x, 10.8, z, 12.0, 2.4, sign_decal(txt, "#f2b01e", "#26222c", 5.0), sd, "#f2b01e")
    # the head of the stairs up from the utilidor
    r = ST_BACK
    _rail(b, "x", r[2] - 0.35, r[0], r[1], 0.25, "#f2b01e")
    _rail(b, "x", r[3] + 0.35, r[0], r[1], 0.25, "#f2b01e")
    _rail(b, "z", r[0] - 0.35, r[2] - 0.6, r[3] + 0.6, 0.25, "#f2b01e")
    # ---- the prop shed
    x0, x1, z0, z1 = SHED
    doors = {"z+": [(232.0, 250.0, 14.0)], "x-": [(-122.0, -112.0, 9.6)]}
    building(b, SHED, 0.0, 19.0, "#8f98a4", doors=doors, floor_colour="#a8a49a", roof_colour="#6f7884", lights="", roof=True,
             windows={"x+": [(-130.0, -104.0, 11.0, 15.0)]}, glass=True)
    threshold(b, SHED, "z+", (232.0, 250.0))
    threshold(b, SHED, "x-", (-122.0, -112.0))
    for k in range(5):
        slab(b, rect(x0 + 2.0 + 10.0 * k, x0 + 9.0 + 10.0 * k, z0, z1), 21.4, 1.2, "#7f8894")
    for side, at, lo, hi in (("z+", z1, x0, x1), ("x-", x0, z0, z1), ("z-", z0, x0, x1), ("x+", x1, z0, z1)):
        gaps = [(a, c, h) for a, c, h in doors.get(side, ())] + ([(-130.0, -104.0, 15.0)] if side == "x+" else [])
        _clad(b, side, at, lo + 0.4, hi - 0.4, 0.4, 18.6, "#8f98a4", "yule_planks", gaps, 13.0, 0.22)
    _letters(b, 241.0, 16.4, z1 + 0.3, "PROPS", 2.4, "z+")
    for k in range(3):
        strip_light(b, 242.0, z0 + 8.0 + 13.0 * k, 19.0, 34.0, "x", LIT)
    # the float: a snowman the size of a house, on a trailer, from behind
    b.box([256.0, FLOOR + 2.0, -124.0], [16.0, 3.0, 20.0], RED, studs=True)
    b.box([256.0, FLOOR + 1.0, -124.0], [12.0, 2.0, 16.0], "#26222c")
    b.box([256.0, FLOOR + 6.8, -126.0], [9.0, 6.6, 9.0], SNOW)
    b.box([256.0, FLOOR + 12.4, -126.0], [6.6, 4.8, 6.6], SNOW)
    _panel(b, "z+", -122.7, 253.0, 259.0, FLOOR + 10.2, FLOOR + 14.6, SNOW, "yule_snowface", 0.14)
    b.box([256.0, FLOOR + 15.2, -126.0], [8.4, 0.8, 8.4], "#26222c")
    b.box([256.0, FLOOR + 16.8, -126.0], [5.4, 2.6, 5.4], "#26222c")
    b.box([256.0, FLOOR + 9.6, -126.0], [7.4, 1.0, 7.4], GREEN)
    # racking: big props on two rows of shelves
    for (z, off) in ((-134.4, 0), (-120.0, 3)):
        a, c = 220.0, 244.0
        for y in (5.0, 10.4):
            b.box([(a + c) / 2.0, FLOOR + y, z], [c - a, 0.5, 4.0], "#d8742a", material="metal")
        for x in (a + 0.24, (a + c) / 2.0, c - 0.24):
            b.box([x, FLOOR + 6.4, z], [0.6, 12.8, 4.2], "#2a4a7a", material="metal")
        for k in range(8):
            x = a + 2.2 + k * 2.8
            yb = FLOOR + (0.0 if k % 3 == 0 else (5.25 if k % 3 == 1 else 10.65))
            h = 2.2 + 0.4 * ((k + off) % 4)
            b.box([x, yb + h / 2.0, z], [2.4, h, 3.0], TOYS[(k + off) % 7], decal=["", "yule_wrap_dot", "", "yule_wrap_star"][(k + off) % 4])
    supply_ammo(b, 222.0, FLOOR, -99.8, "z-")
    supply_med(b, 263.0, FLOOR, -99.6, "z-")
    barrel_spot(b, 230.0, FLOOR, -104.0)
    # ---- the break room: a trailer, a sofa, the machine that only has mints
    tr = TRAILER
    slab(b, (tr[0] + 1.0, tr[1] - 1.0, tr[2] + 1.0, tr[3] - 1.0), 1.0, 1.0, "#26222c")
    building(b, tr, 1.0, 9.8, "#d8d2c0", t=1.0, doors={"z+": [(188.0, 196.0, 9.8)], "x-": [(-132.0, -125.0, 9.8)]}, floor_colour="#8a7a6a",
             roof_colour="#a8a08c", roof_t=0.8, lights="", windows={"z+": [(199.0, 204.0, 4.6, 8.0)], "z-": [(182.0, 200.0, 4.6, 8.0)]}, glass=True)
    slab(b, rect(188.0, 196.0, tr[3] - 1.0, tr[3]), 1.4, 0.4, "#8a7a6a")
    slab(b, rect(tr[0], tr[0] + 1.0, -132.0, -125.0), 1.4, 0.4, "#8a7a6a")
    slab(b, rect(187.0, 197.0, tr[3], tr[3] + 4.0), 0.9, 0.65, WOOD_LIGHT)
    slab(b, rect(tr[0] - 4.0, tr[0], -133.0, -124.0), 0.9, 0.65, WOOD_LIGHT)
    b.box([184.0, 1.4 + 1.2, -122.6], [8.0, 2.4, 3.0], "#7a5a7a")
    b.box([184.0, 1.4 + 2.8, -121.6], [8.0, 2.6, 0.9], "#6a4a6a")
    b.box([203.0, 1.4 + 3.4, -133.4], [3.6, 6.8, 3.2], RED)
    b.box([201.1, 1.4 + 4.0, -133.4], [0.2, 4.4, 2.2], "#bff0ff", material="neon", collide=False)
    _table(b, 194.0, -130.6, 1.4, 6.0, 3.6, 2.8, WHITE, STEEL)
    _panel(b, "z-", tr[3] - 1.0, 180.6, 186.6, 1.4 + 4.4, 1.4 + 8.8, WOOD, "yule_union", 0.14)
    strip_light(b, 192.0, -128.0, 10.8, 18.0, "x", "#dff2ff")
    supply_ammo(b, 200.4, 1.4, -123.4, "z-")
    # ---- the yard's own: tights on a line (a rig), the skip, cable drums, a cherry picker, plywood
    for (x, z) in ((180.0, -96.0), (206.0, -96.0), (180.0, -84.0), (206.0, -84.0)):
        b.box([x, 4.4, z], [0.8, 8.8, 0.8], WOOD_DARK)
    b.box([190.0, 0.25 + 2.2, -64.0], [14.0, 4.4, 6.0], "#d8742a", material="metal")
    for k in range(6):
        b.box([185.0 + k * 2.0, 0.25 + 4.7, -64.0 + (0.8 if k % 2 else -0.9)], [1.9, 1.6, 2.4], TOYS[k])
    for (x, z) in ((246.0, -80.0), (252.4, -82.0)):
        b.cyl([x, 0.25 + 1.6, z], [5.0, 3.2, 5.0], WOOD_LIGHT)
        b.cyl([x, 0.25 + 1.6, z], [3.4, 3.3, 3.4], "#26222c", collide=False)
    b.box([232.0, 0.25 + 1.8, -74.0], [10.0, 3.0, 5.4], "#f2b01e", material="metal")
    _beam(b, (229.0, 3.0, -74.0), (238.0, 19.0, -74.0), 1.4, 1.4, "#f2b01e")
    b.box([238.4, 19.8, -74.0], [4.0, 3.0, 4.0], WHITE)
    b.box([238.4, 23.6, -74.0], [2.6, 2.6, 0.8], GOLD, r=[0.0, 0.0, DIAG], material="neon", collide=False)
    b.box([238.4, 21.9, -74.0], [0.4, 1.4, 0.4], STEEL_DARK)
    for k in range(4):
        z = -66.0 - k * 8.8
        b.box([270.8, 4.6, z], [0.4, 8.6, 6.0], "#d8b98a", alpha=0.0)
        for (dx, ry, dec) in ((-0.1, -math.pi / 2.0, ["yule_deer_half", "yule_deer"][k % 2]), (0.1, math.pi / 2.0, "yule_deer_half")):
            b.box([270.8 + dx, 4.6, z], [8.4, 8.4, 0.12], WHITE, r=[0.0, ry, 0.0], alpha=-1.0, decal=dec, collide=False)
        b.box([272.4, 1.0, z], [3.0, 2.0, 0.5], WOOD_DARK)
    for k in range(3):
        x = 256.0 + k * 6.4
        b.box([x, 0.25 + 4.4, -40.0], [5.2, 8.8, 5.2], ["#3aa884", "#2450b0", "#3aa884"][k])
        b.box([x, 0.25 + 9.1, -40.0], [5.6, 0.6, 5.6], WHITE)
        b.box([x, 0.25 + 4.0, -42.7], [3.4, 7.0, 0.24], "#d8d2c0")
    for (x, z) in ((210.0, -108.0), (240.0, -54.0)):
        b.cyl([x, 11.0, z], [1.6, 22.0, 1.6], STEEL_DARK, material="metal")
        b.box([x, 23.0, z], [7.0, 2.4, 4.0], STEEL, material="metal")
        b.box([x, 21.7, z], [5.8, 0.3, 3.0], "#e8f4ff", material="neon", collide=False)
    barrel_spot(b, 212.0, 0.25, -72.0)
    barrel_spot(b, 262.0, 0.25, -58.0)
# =========================================================== the utilidor
P_CANT = rect(-76.0, -66.0, -40.0, -24.0)       # the short ways between the rooms
P_HALL = rect(-14.0, -4.0, -40.0, -22.0)
P_LINK = rect(14.0, 24.0, -14.0, -4.0)
P_PLANT = rect(38.0, 48.0, -40.0, -28.0)
D_HALL = rect(-34.0, -32.0, -6.0, 6.0)
D_CANT = rect(-48.0, -46.0, -2.0, 8.0)
ROOMS = (MAIN, NORTH, HALLC, CANT, PLANT, SOUTH, P_CANT, P_HALL, P_LINK, P_PLANT, D_HALL, D_CANT)
SHAFTS = (ST_CUPS, ST_THE, ST_VAULT, ST_GATE)


def _shell(b: Area, opens: Sequence[Rect], t: float, y0: float, y1: float, colour: str, mouths: Sequence[Rect] = ()) -> None:
    """The walls round a set of rooms that open into each other: whatever is
    within ``t`` of a room and not in one, in as few blocks as it takes --
    and nothing across the ``mouths``, where a tunnel comes out."""
    xs = sorted({v for r in opens for v in (r[0] - t, r[0], r[1], r[1] + t)} | {v for r in mouths for v in r[:2]})
    zs = sorted({v for r in opens for v in (r[2] - t, r[2], r[3], r[3] + t)} | {v for r in mouths for v in r[2:]})

    def solid(x: float, z: float) -> bool:
        if any(r[0] < x < r[1] and r[2] < z < r[3] for r in list(opens) + list(mouths)):
            return False
        return any(r[0] - t < x < r[1] + t and r[2] - t < z < r[3] + t for r in opens)
    rows: Dict[Tuple[float, float], List[Tuple[float, float]]] = {}
    for za, zb in zip(zs, zs[1:]):
        run: Optional[List[float]] = None
        spans = []
        for xa, xb in zip(xs, xs[1:]):
            if solid((xa + xb) / 2.0, (za + zb) / 2.0):
                if run and abs(run[1] - xa) < 1e-6:
                    run[1] = xb
                else:
                    run = [xa, xb]
                    spans.append(run)
            else:
                run = None
        rows[(za, zb)] = [tuple(v) for v in spans]
    done = set()
    keys = sorted(rows)
    for i, key in enumerate(keys):
        for span in rows[key]:
            if (key, span) in done:
                continue
            z1 = key[1]
            for nxt in keys[i + 1:]:
                if abs(nxt[0] - z1) > 1e-6 or span not in rows[nxt]:
                    break
                done.add((nxt, span))
                z1 = nxt[1]
            slab(b, (span[0], span[1], key[0], z1), y1, y1 - y0, colour)


def _rack(b: Area, x: float, z: float, y: float, length: float, along: str = "x") -> None:
    """A rail of costumes: elves, elves, a Santa, elves."""
    sx, sz = (length, 2.2) if along == "x" else (2.2, length)
    b.box([x, y + 3.5, z], [sx, 6.0, sz], "#5a4a5a")
    n = max(1, int(round(length / 6.5)))
    for sgn in (-1.0, 1.0):
        for k in range(n):
            if along == "x":
                _panel(b, "z+" if sgn > 0 else "z-", z + sgn * 1.1, x - length / 2.0 + length * k / n,
                       x - length / 2.0 + length * (k + 1) / n, y + 0.5, y + 6.5, "#5a4a5a", "yule_rail", 0.14)
            else:
                _panel(b, "x+" if sgn > 0 else "x-", x + sgn * 1.1, z - length / 2.0 + length * k / n,
                       z - length / 2.0 + length * (k + 1) / n, y + 0.5, y + 6.5, "#5a4a5a", "yule_rail", 0.14)
        off = sgn * (length / 2.0 + 0.3)
        b.box([x + off, y + 3.6, z] if along == "x" else [x, y + 3.6, z + off],
              [0.4, 7.2, 2.6] if along == "x" else [2.6, 7.2, 0.4], STEEL, material="metal")


def _under(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The utilidor: the staff tunnels.  Painted cheerful as far as a guest
    could ever have seen down the stairs, and plain after that."""
    floor, wallc = "#a9a496", "#c2bcae"
    _shell(b, ROOMS + SHAFTS, 1.0, U - 1.0, -0.6, wallc, [(137.0, 141.0, MAIN[2] - 2.0, MAIN[3] + 2.0)])
    for r in ROOMS:
        slab(b, r, U, 1.0, "#c08a5a" if r is CANT else ("#8a7a9a" if r in (HALLC, D_HALL) else floor), studs=True)
        slab(b, r, -0.6, 0.4, "#8a857a")
    # ---- the stairs out of it
    flight(b, "z", ST_CUPS[3], ST_CUPS[2], ST_CUPS[0], ST_CUPS[1], U, V, "#9a94a4", fill=U - 1.0, rise=1.45)
    flight(b, "z", ST_THE[2], ST_THE[3], ST_THE[0], ST_THE[1], U, V + FLOOR, "#9a94a4", fill=U - 1.0, rise=1.46)
    flight(b, "z", ST_VAULT[2], ST_VAULT[3], ST_VAULT[0], ST_VAULT[1], U, V, "#9a94a4", fill=U - 1.0, rise=1.45)
    flight(b, "z", ST_GATE[3], ST_GATE[2], ST_GATE[0], ST_GATE[1], U, 0.0, "#9a94a4", fill=U - 1.0, rise=1.45)
    # ... and through under the backlot, from the gully's far side
    _shell(b, (EAST, ST_BACK), 1.0, GF - 1.1, -0.6, wallc, [(160.0, 169.0, EAST[2] - 2.0, EAST[3] + 2.0)])
    slab(b, EAST, GF, 1.1, floor, studs=True)
    slab(b, EAST, -0.6, 0.4, "#8a857a")
    flight(b, "x", ST_BACK[0], ST_BACK[1], ST_BACK[2], ST_BACK[3], GF, 0.25, "#9a94a4", fill=GF - 1.0, rise=1.45)
    # ---- the painted end walls: ten metres of them at each guests' stair
    art = "#8adcff"
    for (side, at, lo, hi) in (("z+", MAIN[2], -112.0, -82.0), ("z-", MAIN[3], -122.0, -82.0), ("x+", MAIN[0], -52.0, -40.0),
                               ("x+", SOUTH[0], -140.0, -108.0), ("x-", SOUTH[1], -140.0, -108.0)):
        _clad(b, side, at, lo + 0.1, hi - 0.1, U + 0.6, UC - 0.4, art, "yule_brickart", (), 10.4, 0.2)
    for r in (rect(-121.8, -82.0, -51.0, -41.0), rect(37.0, 47.0, -139.8, -108.0)):       # a yellow brick road, while it lasts
        slab(b, r, U + 0.06, 0.06, GOLD, collide=False, material="", decal="")
    # ---- and plain: a dado line, the pipes, the doors nobody opens
    line = "#f2b01e"
    for (axis, at, lo, hi) in (("x", MAIN[2] + 1.5, -80.0, 36.0), ("x", MAIN[2] + 1.5, 48.6, 137.0), ("z", NORTH[0] + 1.5, -38.0, 69.0),
                               ("z", SOUTH[0] + 1.5, -106.0, -53.0)):
        if axis == "x":
            b.box([(lo + hi) / 2.0, U + 0.05, at], [hi - lo, 0.1, 0.5], line, collide=False)
        else:
            b.box([at, U + 0.05, (lo + hi) / 2.0], [0.5, 0.1, hi - lo], line, collide=False)
    pipes = (("#b84a3a", 1.1), ("#3a7ab8", 0.9), ("#c8c0a8", 0.7))
    for k, (c, w) in enumerate(pipes):
        off = 1.0 + 1.35 * k
        for (axis, at, lo, hi) in (("x", MAIN[3] - off, -80.0, 137.6), ("z", NORTH[1] - off, -39.6, 69.6), ("z", SOUTH[1] - off, -107.0, -52.4)):
            y = UC - 0.9 - 0.12 * k
            p = [(lo + hi) / 2.0, y, at] if axis == "x" else [at, y, (lo + hi) / 2.0]
            b.box(p, [hi - lo, w, w] if axis == "x" else [w, w, hi - lo], c, material="metal", collide=False)
    for x in range(-74, 138, 16):           # the pipes' brackets
        b.box([float(x), UC - 0.6, MAIN[3] - 2.4], [0.5, 1.2, 4.6], STEEL_DARK, collide=False)
    for z in range(-104, -54, 16):
        b.box([SOUTH[1] - 2.4, UC - 0.6, float(z)], [4.6, 1.2, 0.5], STEEL_DARK, collide=False)
    for z in range(-30, 70, 16):
        b.box([NORTH[1] - 2.4, UC - 0.6, float(z)], [4.6, 1.2, 0.5], STEEL_DARK, collide=False)
    # ---- light: warm at the painted ends, tubes after that
    for x in (-114.0, -98.0):
        strip_light(b, x, -46.0, UC, 9.0, "x", LIT)
    for x in range(-78, 138, 18):
        strip_light(b, float(x), -47.6, UC, 11.0, "x", "#e6f4ff")
    for z in range(-28, 70, 18):
        strip_light(b, -41.6, float(z), UC, 11.0, "z", "#e6f4ff")
    for z in (-132.0, -116.0):
        strip_light(b, 42.0, z, UC, 9.0, "z", LIT)
    for z in (-98.0, -80.0, -62.0):
        strip_light(b, 40.6, z, UC, 11.0, "z", "#e6f4ff")
    strip_light(b, 182.0, -46.0, UC, 20.0, "x", "#e6f4ff")
    strip_light(b, -71.0, -32.0, UC, 10.0, "z", "#e6f4ff")
    strip_light(b, -9.0, -31.0, UC, 10.0, "z", "#e6f4ff")
    strip_light(b, 43.0, -34.0, UC, 8.0, "z", "#e6f4ff")
    strip_light(b, 19.0, -9.0, UC, 7.0, "x", "#e6f4ff")
    # ---- which way is what
    wall_sign(b, -79.6, U + 8.2, MAIN[3] - 0.45, 10.0, 1.7, sign_decal("SMILES END HERE", "#f2b01e", "#26222c", 5.9), "z-", "#f2b01e")
    for (x, z, sd, txt) in ((-60.0, MAIN[3], "z-", "CANTEEN"), (-21.0, MAIN[3], "z-", "COSTUMES"), (62.6, MAIN[3], "z-", "THEATRE"),
                            (31.0, MAIN[2], "z+", "GATE"), (120.0, MAIN[3], "z-", "COASTER"), (53.4, MAIN[3], "z-", "PLANT"),
                            (NORTH[0], 42.0, "x+", "WORKSHOP")):
        _letters(b, x, U + 8.2, z, txt, 1.5, sd)
    # ---- what stands about in the corridors
    for (x, z, sx, sz, h, c) in ((-52.0, -50.2, 5.0, 2.6, 3.0, "#3aa884"), (4.0, -50.2, 6.0, 2.6, 4.4, STAFF_DK), (12.0, -50.4, 4.0, 2.4, 3.0, RED),
                                 (76.0, -50.2, 6.0, 2.8, 3.4, "#2a4a7a"), (104.0, -50.4, 5.0, 2.4, 5.0, STAFF_DK), (118.0, -41.8, 7.0, 2.4, 3.0, GREEN),
                                 (-44.6, 24.0, 2.4, 6.0, 4.4, STAFF_DK), (-44.8, 52.0, 2.0, 5.0, 3.0, RED), (46.8, -92.0, 2.2, 6.0, 4.0, STAFF_DK),
                                 (46.6, -72.0, 2.4, 4.0, 3.0, SKYB)):
        b.box([x, U + h / 2.0, z], [sx, h, sz], c, studs=h < 3.5)
        b.box([x, U + h + 0.15, z], [sx + 0.3, 0.3, sz + 0.3], WHITE if h < 3.5 else STEEL)
    for (x, z, sd, dec) in ((-90.0, -51.8, "z+", ""), (88.0, -51.8, "z+", "yule_poster_heat"), (-30.0, -51.8, "z+", "yule_poster_snow"),
                            (18.0, -51.8, "z+", "yule_union"), (-45.8, -20.0, "x+", "yule_poster_heat")):
        if dec:
            _panel(b, sd, z - 0.2 if sd == "z+" else x - 0.2, (x if sd == "z+" else z) - 2.6, (x if sd == "z+" else z) + 2.6, U + 3.4, U + 8.6, WOOD, dec, 0.3)
    supply_ammo(b, -100.0, U, -49.4, "z+")
    supply_ammo(b, 130.0, U, -49.4, "z+")
    supply_med(b, 62.0, U, -50.2, "z+")
    barrel_spot(b, -28.0, U, -48.6)
    barrel_spot(b, 96.0, U, -44.6)
    _canteen(b)
    _costumes(b)
    _plant(b)


def _canteen(b: Area) -> None:
    """The elf canteen: benches at elf height, the employee of the month (all
    twelve of them), the union's board, a telly with the weather on it."""
    x0, x1, z0, z1 = CANT
    for (x, z) in ((-82.0, -14.0), (-82.0, -2.0), (-66.0, -14.0), (-66.0, -2.0)):
        b.box([x, U + 2.6, z], [9.0, 0.5, 3.6], [RED, GREEN][int(x + z) % 2])
        b.box([x, U + 1.2, z], [1.4, 2.4, 2.2], WHITE)
        for dz in (-3.0, 3.0):
            b.box([x, U + 0.8, z + dz], [9.0, 1.6, 1.4], WOOD_LIGHT)
        b.cyl([x - 2.0, U + 3.2, z], [0.9, 0.8, 0.9], WHITE)
        b.box([x + 1.6, U + 3.0, z + 0.4], [1.8, 0.3, 1.2], GOLD, collide=False)
    # the counter, its hatch, the menu
    b.box([-73.0, U + 1.7, 9.0], [24.0, 3.4, 2.6], STEEL, material="metal")
    b.box([-73.0, U + 3.6, 9.0], [24.6, 0.4, 3.4], WHITE)
    for k in range(5):
        b.cyl([-82.0 + k * 4.4, U + 4.3, 9.2], [2.4, 1.0, 2.4], ["#8a5a34", "#5c3524", "#c4183a", "#f2d28a", "#3a8a3e"][k])
    for k, dec in enumerate(("yule_menu", "yule_eotm", "yule_union")):
        _panel(b, "z-", z1, -84.0 + k * 9.0, -76.6 + k * 9.0, U + 4.8, U + 10.8, WOOD_DARK, dec, 0.24)
    for (x, c) in ((-88.6, RED), (-84.4, "#2450b0")):
        b.box([x, U + 3.6, z0 + 1.8], [3.8, 7.2, 3.2], c)
        b.box([x - 0.5, U + 4.4, z0 + 3.44], [2.2, 4.4, 0.12], "#dff6ff", material="neon", collide=False)
    b.box([-50.0, U + 8.4, -10.0], [1.6, 4.4, 6.4], "#1c1a24")
    b.box([-49.2, U + 10.7, -10.0], [2.0, 0.5, 2.0], STEEL_DARK)
    wall_sign(b, -57.0, U + 9.6, z0 + 0.4, 13.0, 1.8, sign_decal("NO BELLS AT THE TABLE", RED, WHITE, 7.2), "z+", RED)
    for x in (-82.0, -66.0):
        strip_light(b, x, -5.0, UC, 26.0, "z", LIT)
    supply_ammo(b, -90.0 + 1.6, U, 5.0, "x+")
    supply_med(b, -52.0, U, 11.0, "z-")


def _costumes(b: Area) -> None:
    """The costume hall: rails and rails of elf, the heads on their shelf --
    and in the middle of it the machine that works Old Tannenbob, who stands
    straight above."""
    x0, x1, z0, z1 = HALLC
    for (x, z, ln) in ((-21.0, -15.0, 13.0), (-21.0, 12.0, 13.0), (6.0, 11.6, 12.0)):
        _rack(b, x, z, U, ln, "x")
    _rack(b, 9.6, -17.6, U, 8.0, "x")
    # the tree's works: a turntable, four rams, a cable drum
    b.cyl([0.0, U + 0.5, 0.0], [13.0, 1.0, 13.0], STEEL_DARK, material="metal")
    b.cyl([0.0, U + 1.4, 0.0], [9.0, 0.8, 9.0], GREEN)
    b.cyl([0.0, U + 6.9, 0.0], [3.0, 10.2, 3.0], TIMBER)
    for k in range(4):
        a = DIAG + k * math.pi / 2.0
        b.box([math.sin(a) * 4.6, U + 3.0, math.cos(a) * 4.6], [1.6, 4.0, 1.6], RED)
        b.box([math.sin(a) * 4.6, U + 8.4, math.cos(a) * 4.6], [0.8, 7.2, 0.8], "#d8dde4", material="metal")
    wall_sign(b, 0.0, U + 4.0, -6.6, 7.0, 1.6, sign_decal("BOB: DO NOT TICKLE", "#f2b01e", "#26222c", 4.4), "z-", "#f2b01e")
    for sx in (-3.0, 3.0):
        b.box([sx, U + 1.6, -6.4], [0.4, 3.2, 0.4], STEEL_DARK)
    # the heads on their shelf, the mirrors
    b.box([13.0, U + 5.6, 4.0], [2.0, 0.5, 14.0], WOOD_LIGHT)
    for k, (c, dec) in enumerate(((SNOW, "yule_snowface"), ("#f0c8a0", "yule_nutface"), ("#b0662e", "xm_gingerface"))):
        b.box([12.8, U + 7.8, -0.4 + k * 4.4], [3.0, 3.6, 3.4], c, r=[0.0, -math.pi / 2.0, 0.0], decal=dec)
    for x in (-24.0, -16.0):
        b.box([x, U + 4.6, z0 + 0.3], [6.0, 7.6, 0.6], GOLD, material="metal")
        b.box([x, U + 4.6, z0 + 0.64], [5.0, 6.6, 0.12], "#bfe0f0", material="glass", alpha=0.9, collide=False)
        for k in range(4):
            b.box([x - 2.7 + 1.8 * k, U + 8.7, z0 + 0.7], [0.5, 0.5, 0.3], LIT, material="neon", collide=False)
    for (x, z, ax, ln) in ((-24.0, -1.5, "z", 18.0), (-11.0, -3.0, "z", 34.0), (8.0, -3.0, "z", 20.0)):
        strip_light(b, x, z, UC, ln, ax, "#ffe9d0")
    supply_ammo(b, -28.8, U, -8.0 - 4.0, "x+")
    barrel_spot(b, -8.0, U, 11.0)


def _plant(b: Area) -> None:
    """The plant: three chillers that keep the North Pole at fourteen
    degrees, and the eleven pipes they play on when nobody is listening."""
    x0, x1, z0, z1 = PLANT
    for k, x in enumerate((33.0, 53.0)):
        b.cyl([x, U + 0.6, 4.0], [11.4, 1.2, 11.4], STEEL_DARK, material="metal")
        b.cyl([x, U + 5.0, 4.0], [10.0, 7.6, 10.0], "#cfe6f4")
        b.cyl([x, U + 9.1, 4.0], [8.0, 0.8, 8.0], WHITE)
        for y in (3.0, 6.8):
            b.cyl([x, U + y, 4.0], [10.4, 0.6, 10.4], "#5ab0ee", material="metal")
        wall_sign(b, x, U + 5.0, -1.4, 5.0, 2.0, sign_decal("BRR", WHITE, "#2450b0", 2.5), "z-", WHITE)
    for k in range(11):                     # day eleven's: the pipers (they puff: a rig)
        h = 3.4 + 0.42 * k
        z = -25.6 + k * 1.9
        b.cyl([60.6, U + h / 2.0, z], [1.3, h, 1.3], GOLD if k % 2 else "#d8742a", material="metal")
        b.cyl([60.6, U + h + 0.2, z], [1.7, 0.4, 1.7], STEEL, material="metal", collide=False)
    b.box([60.6, U + 0.4, -16.1], [2.4, 0.8, 21.6], STEEL_DARK, material="metal")
    _day(b, 11, 61.65, U + 9.6, -16.0, "x-")
    b.box([26.0, U + 3.6, -20.0], [2.6, 7.2, 10.0], "#4a5058")
    for k in range(2):
        _panel(b, "x+", 27.3, -24.6 + 5.0 * k, -20.0 + 5.0 * k, U + 2.6, U + 6.8, "#4a5058", "yule_panel", 0.14)
    for x in (34.0, 52.0):
        strip_light(b, x, -14.0, UC, 22.0, "z", "#dff2ff")
    strip_light(b, 43.0, 6.0, UC, 9.0, "z", "#dff2ff")
    supply_med(b, 43.0, U, 9.8, "z-")
    barrel_spot(b, 32.0, U, -24.0)
# ============================================================ in between
PATHS = (   # (where, colour)
    (rect(-182.0, -172.0, -132.0, 58.0), "#c9a08a"), (rect(-198.0, -182.0, -93.0, -83.0), "#c9a08a"),
    (rect(-172.0, -153.4, -100.0, -90.0), "#c9a08a"), (rect(-198.0, -182.0, -162.0, -152.0), "#c9a08a"),
    (rect(-188.0, -178.0, 98.0, 153.0), "#c9a08a"), (rect(-212.0, -196.0, 74.0, 84.0), "#c9a08a"),
    (rect(-212.0, -202.0, 34.0, 74.0), "#c9a08a"), (rect(-178.0, -138.0, 126.0, 136.0), "#c9a08a"),
    (rect(-150.0, -140.0, 172.0, 236.0), "#c9a08a"), (rect(-180.0, -150.0, 211.0, 225.0), "#c9a08a"),
    (rect(-140.0, -80.0, 187.0, 197.0), "#c9a08a"), (rect(-104.0, -92.0, 172.0, 187.0), "#c9a08a"),
    (rect(131.8, 136.6, -96.0, 84.0), "#b8909a"), (rect(172.0, 218.0, -30.0, -18.0), "#b8909a"),
    (rect(80.0, 156.0, 187.0, 197.0), "#b9c4e2"), (rect(92.0, 104.0, 172.0, 187.0), "#b9c4e2"),
    (rect(146.0, 156.0, 131.0, 187.0), "#b9c4e2"), (rect(156.0, 213.0, 120.0, 131.0), "#b9c4e2"),
    (rect(213.0, 226.0, 120.0, 146.0), "#b9c4e2"), (rect(-132.0, -60.0, -190.0, -178.0), "#c9a08a"),
    (rect(-150.0, -132.0, -212.0, -178.0), "#c9a08a"), (rect(-230.0, -150.0, -206.0, -196.0), "#c9a08a"),
    (rect(-230.0, -220.0, -250.0, -206.0), "#c9a08a"),
)


def _paths(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The ways round the outside of the village, with a lamp now and then."""
    for r, c in PATHS:
        s.lay(r, 0.3, c, studs=True)
    for (x, z, way, h) in ((-184.4, 30.0, "x+", 13.0), (-184.4, -60.0, "x+", 13.0), (-169.4, -112.0, "x-", 13.0), (-190.4, 118.0, "x+", 13.0),
                           (-152.6, 200.0, "x+", 13.0), (-112.0, 184.6, "z+", 13.0), (112.0, 184.6, "z+", 13.0), (143.8, 160.0, "x+", 13.0),
                           (-92.0, -175.6, "z-", 13.0), (-136.0, -176.0, "z-", 13.0), (172.6, 134.4, "z-", 13.0), (200.0, -15.0, "z-", 13.0),
                           (-219.0, -207.6, "x-", 13.0), (54.0, -176.0, "x-", 13.0), (-52.0, -176.0, "x+", 13.0)):
        _cane(b, x, z, 0.0, h, way, RED if (int(x) + int(z)) % 2 else GREEN, LIT)


def _cactus(b: Area, x: float, z: float, s: float, hat: bool, rng: random.Random) -> None:
    """A saguaro that has been here longer than Christmas has; some of them
    have been given hats."""
    c = "#3f8a4a" if rng.random() < 0.6 else "#4f7a3a"
    h = 9.0 * s
    b.box([x, h / 2.0, z], [2.2 * s, h, 2.2 * s], c)
    for sgn, y, up in ((-1.0, 0.42, 3.4), (1.0, 0.56, 2.6)):
        b.box([x + sgn * 2.1 * s, h * y, z], [2.2 * s, 1.3 * s, 1.4 * s], c)
        b.box([x + sgn * 2.7 * s, h * y + up * s / 2.0 + 0.4 * s, z], [1.4 * s, up * s, 1.4 * s], c)
    if hat:
        b.box([x, h + 0.35 * s, z], [2.8 * s, 0.7 * s, 2.8 * s], WHITE)
        b.box([x, h + 1.4 * s, z], [2.0 * s, 1.5 * s, 2.0 * s], RED)
        b.box([x + 0.5 * s, h + 2.6 * s, z], [1.2 * s, 1.0 * s, 1.2 * s], RED)
        b.box([x + 1.1 * s, h + 2.9 * s, z], [0.7 * s, 0.7 * s, 0.7 * s], WHITE)


def _desert(b: Area, s: Surfaces, rng: random.Random) -> None:
    """Whatever ground is left: scorched hummocks, blankets of polyester
    that have slipped, cacti.  Never a flat field."""
    keep = list(s.laid)
    solids = [box for box in b._solids() if box[1][1] > 0.32 and box[0][1] < 7.0]
    spots = [(e["local"][0], e["local"][1]) for e in b.zspawns if "local" in e]
    for entries in b.points.values():
        spots += [(e["p"][0] - b.ox, e["p"][2] - b.oz) for e in entries]
    cells: Dict[Tuple[int, int], List[Tuple[List[float], List[float]]]] = {}
    for lo, hi in solids:
        if hi[0] - lo[0] > 300.0 or hi[2] - lo[2] > 300.0:
            continue
        for i in range(int(lo[0] // 20.0), int(hi[0] // 20.0) + 1):
            for j in range(int(lo[2] // 20.0), int(hi[2] // 20.0) + 1):
                cells.setdefault((i, j), []).append((lo, hi))
    placed: List[Rect] = []

    def free(r: Rect, gap: float) -> bool:
        q = (r[0] - gap, r[1] + gap, r[2] - gap, r[3] + gap)
        if q[0] < -272.0 or q[1] > 272.0 or q[2] < -272.0 or q[3] > 272.0:
            return False
        if any(q[0] < o[1] and q[1] > o[0] and q[2] < o[3] and q[3] > o[2] for o in keep + placed):
            return False
        if any(q[0] - 2.0 < x < q[1] + 2.0 and q[2] - 2.0 < z < q[3] + 2.0 for x, z in spots):
            return False
        for i in range(int(q[0] // 20.0), int(q[1] // 20.0) + 1):
            for j in range(int(q[2] // 20.0), int(q[3] // 20.0) + 1):
                for lo, hi in cells.get((i, j), ()):
                    if q[0] < hi[0] and q[1] > lo[0] and q[2] < hi[2] and q[3] > lo[2]:
                        return False
        return True
    tones = (GRASS_HI, GRASS_GR, DUST, "#9a8c46")
    n = tries = 0
    while n < 46 and tries < 1500:
        tries += 1
        cx, cz = rng.uniform(-262.0, 262.0), rng.uniform(-262.0, 262.0)
        rx, rz = rng.uniform(8.0, 19.0), rng.uniform(6.0, 13.0)
        r = rect(cx - rx, cx + rx, cz - rz, cz + rz)
        if not free(r, 2.6):
            continue
        snow = n % 4 == 3
        levels = 3 if rz > 10.0 else (2 if rz > 7.0 else 1)
        y = 0.0
        for k in range(levels):
            f = 1.0 - 0.32 * k
            for q in ellipse_rects(cx, cz, rx * f, rz * f, 3.0 if rz < 9.0 else 4.0):
                slab(b, q, y + 1.0, 1.0, (SNOW if k % 2 else SNOW_SH) if snow else tones[(n + k) % 4], studs=True,
                     material="" if snow else "grass")
            y += 1.0
        placed.append(r)
        n += 1
        if n % 3 == 0:
            _cactus_on(b, cx, cz, y, rng, n % 2 == 0)
    k = tries = 0
    while k < 22 and tries < 900:
        tries += 1
        x, z = rng.uniform(-266.0, 266.0), rng.uniform(-266.0, 266.0)
        r = rect(x - 3.4, x + 3.4, z - 1.6, z + 1.6)
        if not free(r, 3.4):
            continue
        _cactus(b, x, z, rng.uniform(0.75, 1.35), k % 2 == 0, rng)
        placed.append(r)
        k += 1


def _cactus_on(b: Area, x: float, z: float, y: float, rng: random.Random, hat: bool) -> None:
    """A barrel cactus on a hummock's top, in tinsel or a hat."""
    b.box([x, y + 1.2, z], [2.6, 2.4, 2.6], "#4f8a44")
    b.box([x, y + 2.7, z], [1.8, 0.6, 1.8], RED if hat else GOLD)
    if hat:
        b.box([x, y + 3.6, z], [1.2, 1.2, 1.2], RED)
        b.box([x, y + 4.5, z], [0.7, 0.7, 0.7], WHITE)


# ============================================================ who, where
def _people(b: Area, s: Surfaces, rng: random.Random) -> None:
    """Where the infected come from, the lure, the names of the places."""
    for (x, z, tag) in (
            (30.0, -270.0, ""), (110.0, -270.0, ""), (200.0, -270.0, ""), (268.0, -218.0, ""), (-40.0, -268.0, ""),       # the car park
            (-130.0, -266.0, ""), (-268.0, -196.0, ""), (-268.0, -244.0, ""),                                              # the motel
            (-268.0, -140.0, ""), (-262.0, -34.0, ""), (-268.0, 40.0, ""), (-262.0, 130.0, ""),                            # the west
            (-268.0, 262.0, ""), (-160.0, 266.0, ""), (-110.0, 262.0, ""), (110.0, 262.0, ""), (150.0, 268.0, ""),         # behind the hill
            (268.0, 136.0, ""), (268.0, 10.0, ""), (268.0, 78.0, ""), (262.0, -84.0, ""), (208.0, -100.0, "")):    # the east
        b.zombie_spawn(x, z, tag)
    for (x, z, y, tag) in ((153.0, -100.0, GF, "gully"), (152.0, 74.0, GF, "gully"), (240.0, 200.0, 0.4, "ice"), (-10.0, 192.0, 0.2, "snow store"),
                           (-80.0, 11.8 - 6.0, U, "canteen"), (8.0, -8.0, U, "costumes"), (42.0, -100.0, U, "tunnel"), (-164.0, -140.0, -3.0, "water"),
                           (-248.0, -98.0, 0.4, "trees"), (30.0, 78.0, V, "dead letters")):
        b.zombie_spawn(x, z, tag, y=y)
    b.set_lure(0.0, CTRL, 80.2, "the sleigh", "Start the sleigh", "ll_yuletown_sleigh", (0.0, V, -26.0))
    for x, z, name, use in (
            (-91.0, -4.0, "Mrs. Claus's Diner", "shp"), (0.0, -30.0, "Santa's Square", "sr"), (-59.0, -30.0, "the balconies", "sp"),
            (0.0, -84.0, "Candy Cane Lane", "her"), (-35.0, -103.0, "the Bakery", "eh"), (35.0, -103.0, "Santa's Grotto", "e"),
            (96.0, 0.0, "the Nutcracker Theatre", "sep"), (0.0, 102.0, "the Dispatch", "sp"), (-84.0, 114.0, "Santa's Workshop", "sep"),
            (70.0, 92.0, "the Letters Post Office", "sep"), (-30.0, 78.0, "the Toy Vault", "er"), (30.0, 84.0, "the dead letters", "er"),
            (0.0, 176.0, "the dry slope", "cp"), (0.0, 236.0, "the Summit Hut", "shp"), (0.0, 192.0, "the snow store", "er"),
            (-208.0, 222.0, "the Reindeer Barn", "sep"), (-190.0, 172.0, "Gary's paddock", "he"), (220.0, 212.0, "the ice cave", "her"),
            (206.0, 180.0, "the North Pole", "cp"), (150.0, 109.0, "the icicle bridge", "cp"), (232.0, 90.0, "the lift hill", "cp"),
            (238.0, 24.0, "Blitzen's Drop", "sh"), (153.0, 20.0, "the gully", "er"), (240.0, -110.0, "the prop shed", "se"),
            (192.0, -128.0, "the break room", "h"), (-178.0, 80.0, "the Old Mill", "sep"), (-150.0, -1.0, "the Kissing Bridge", "h"),
            (-216.0, -8.0, "the snow globe", "he"), (-240.0, -92.0, "the tree lot", "er"), (-180.0, -153.0, "the swan pond", "h"),
            (-84.0, -100.0, "the Tilt-a-Cocoa", "ec"), (95.0, -92.0, "the Bauble Wheel", "e"), (0.0, -152.0, "the park gate", "sh"),
            (110.0, -230.0, "the car park", "er"), (-190.0, -246.0, "the Noel Motel", "hep"), (-104.0, -198.0, "the giant reindeer", "cp"),
            (-70.0, -6.0, "the utilidor", "e")):
        b.landmark(x, z, name, use)
    b.camera(0.0, 26.0, -152.0, 0.0, 16.0, 0.0)
    b.camera(-36.0, 33.0, 58.0, 30.0, 8.0, -20.0)
    b.camera(100.0, 42.0, 84.0, -30.0, 18.0, 30.0)
    b.camera(-120.0, 16.0, -26.0, -216.0, 14.0, 0.0)
    b.camera(150.0, 40.0, 60.0, 236.0, 22.0, 190.0)


# ================================================================== rigs
def _pairs(*runs: Sequence[float]) -> List[List[float]]:
    """Strings of lights, as the rig takes them: point, point, point, point..."""
    out: List[List[float]] = []
    for r in runs:
        out += [[r[0], r[1], r[2]], [r[3], r[4], r[5]]]
    return out


def _rigs(b: Area, s: Surfaces, rng: random.Random) -> None:
    trip, _rail_pts, _back = sleigh_path()
    b.rig("yule_sleigh", STATION[0], STATION[1], STATION[2], math.pi, trip_path=[[round(v, 2) for v in p] for p in trip],
          radius=170, lever_p=[0.0, CTRL + 2.9, 76.4])
    b.rig("yule_tree", TREE[0], V + 13.0, TREE[1], math.pi)
    b.rig("yule_train", 0.0, TRAIN_Y + 0.32, 0.0, 0.0,
          loop_path=[[-TRAIN_X, TRAIN_Y + 0.32, TRAIN_ZS], [TRAIN_X, TRAIN_Y + 0.32, TRAIN_ZS], [TRAIN_X, TRAIN_Y + 0.32, TRAIN_ZN],
                     [-TRAIN_X, TRAIN_Y + 0.32, TRAIN_ZN]], radius=90)
    b.rig("yule_nutheads", 46.0, V + 13.4, 0.0, -math.pi / 2.0, points=[[46.0, V + 13.4, -19.0], [46.0, V + 13.4, 19.0]])
    for k, d in enumerate(SHOWS):
        b.rig("yule_window", (d[0] + d[1]) / 2.0, 6.2, 67.8, math.pi, show=k)
    # the works
    b.rig("yule_belt", (LINE_A[0] + LINE_A[1]) / 2.0, T + FLOOR + 3.0, LINE_A[2], 0.0, x0=LINE_A[1], x1=LINE_A[0], n=9, line=0,
          xs=[-68.0, -84.0, -100.0])
    b.rig("yule_belt", (LINE_B[0] + LINE_B[1]) / 2.0, T + FLOOR + 3.0, LINE_B[2], 0.0, x0=LINE_B[0], x1=LINE_B[1], n=7, line=1, xs=[])
    b.rig("yule_arms", -95.5, T + FLOOR + 3.4, 110.0, 0.0, points=[[-103.0, T + FLOOR + 3.4, 110.0], [-88.0, T + FLOOR + 3.4, 110.0]],
          belt_p=[-95.0, T + FLOOR + 3.2, LINE_B[2]])
    b.rig("yule_drummers", -45.4, T + FLOOR + 12.25, 104.0, -math.pi / 2.0, n=12, gap=2.55)
    b.rig("yule_days", -74.0, T + 14.5, WSH[2] - 1.66, math.pi)
    # the dispatch: the clock and the thermometer, the radar on the desk
    b.rig("yule_dials", 0.0, DTOP + 7.2, 83.6, math.pi, clock_p=[-21.0, DTOP + 7.2, 83.66], heat_p=[21.0, DTOP + 7.2, 83.66])
    b.rig("yule_radar", 1.0, CTRL + 3.42, 103.0, 0.0)
    # the post
    b.rig("yule_advent", 94.0, T + 7.0, PST[2] - 1.05, math.pi)
    b.rig("yule_callers", 52.6, T + 6.4, 79.0, math.pi, points=[[43.0 + 6.4 * k, T + 6.2, 80.2] for k in range(4)])
    b.rig("yule_post", 44.0, T + 2.0, 104.0, 0.0, foot_p=[44.0, V + 4.2, 104.0], tube_path=[
        [106.0, PTOP - 2.6, 90.0], [78.0, PTOP - 2.6, 90.0], [78.0, PTOP - 2.6, 101.0], [44.0, PTOP - 2.6, 101.0]])
    # the theatre
    b.rig("yule_ballet", 117.4, STAGE + 0.6, 0.0, -math.pi / 2.0, r=4.5, n=9)
    # rides
    b.rig("yule_cups", CUPS[0], V + 1.25, CUPS[1], 0.0, r=10.4, n=6)
    b.rig("yule_wheel", WHEEL_C[0], WHEEL_C[1], WHEEL_C[2], 0.0, r=WHEEL_R, n=10)
    b.rig("yule_coaster", 200.0, 20.0, 40.0, 0.0, track_path=[[round(v, 2) for v in p] for p in _even(_smooth(TRACK, 10), 4.2)], radius=110)
    b.rig("yule_lift", LIFT_X, 34.0, 203.0, 0.0, line_path=[[LIFT_X, 29.4, 160.0], [LIFT_X, 38.4, 190.0], [LIFT_X, 45.4, 220.0],
                                                           [LIFT_X, 50.4, 246.0]], n=9, radius=70)
    b.rig("yule_rings", 0.0, 30.0, 194.0, 0.0, o_p=[0.0, 0.0, 0.0], starts=[z for z, _e, _t in SLOPE], tops=[t for _z, _e, t in SLOPE],
          lanes=[-9.4, 0.0, 9.4], radius=70)
    b.rig("yule_lords", 0.0, 18.0 + 1.05, 158.4, math.pi, n=10, gap=9.0, radius=60)
    b.rig("yule_snowguns", 0.0, 30.0, 190.0, 0.0, points=[[x, SLOPE[k][2] + 6.2, SLOPE[k][0] + 11.6] for x, k in SNOWGUNS], radius=90)
    # the diner's pie, the ice that is not lasting
    b.rig("yule_pie", -90.0, R + 13.2 + 5.1, 4.0, 0.0, r=11.6)
    b.rig("yule_melting", -94.0, V + 1.6, 45.0, 0.0)
    # animals, and people doing what the song says
    b.rig("yule_gary", -186.0, 0.4, 172.0, 0.0, area=[-198.0, -174.0, 160.0, 181.0])
    b.rig("yule_hens", -166.0, 0.5, 214.0, 0.0, area=[-173.0, -163.0, 215.0, 222.0], n=3)
    b.rig("yule_maids", -186.0, FLOOR, 214.0, 0.0, points=[[-229.0, FLOOR, 204.4], [-229.0, FLOOR, 226.6], [-229.0, FLOOR, 234.0],
          [-185.6, FLOOR, 201.4], [-185.6, FLOOR, 205.0], [-185.6, FLOOR, 208.8], [-213.0, FLOOR, 237.6], [-206.0, FLOOR, 237.6]])
    b.rig("yule_geese", -181.0, T + 2.0, 96.4, math.pi, n=6, gap=5.0, x0=-193.4)
    b.rig("yule_doves", -160.0, 6.4 + 3.45, -1.0, 0.0, points=[[-156.6, 6.4 + 3.45, -6.6], [-151.6, 6.4 + 3.45, -6.6]])
    b.rig("yule_partridge", -234.8, 22.0, -92.2, 0.0)
    b.rig("yule_swans", -164.0, -0.72, -153.0, 0.0, n=7, area=[POND[0] + 22.0, POND[1] - 5.0, POND[2] + 6.0, POND[3] - 6.0])
    # water, wind, weather
    b.rig("yule_mill", WHEEL[0] - 0.6, 7.4, WHEEL[1], 0.0, r=9.4, stone_p=[-172.0, FLOOR + 3.76, 72.0], spill_p=[-145.0, 11.0, 152.9])
    b.rig("yule_globe", GLOBE[0], 4.1, GLOBE[1], 0.0, r=28.6, key_p=[GLOBE[0] - 39.4, 4.0, GLOBE[1] + 16.0])
    b.rig("yule_pole", POLE[0], 42.0, POLE[1], 0.0, h=28.0, radius=160)
    b.rig("yule_snowmen", 100.0, 0.2, -226.0, 0.0, points=[[x, 0.2 + 1.8 * sc, z] for x, z, sc in SNOWMEN], sizes=[sc for _x, _z, sc in SNOWMEN],
          radius=190)
    b.rig("yule_tights", 193.0, 8.4, -90.0, 0.0, lines_path=_pairs((180.0, 8.4, -96.0, 206.0, 8.4, -96.0), (180.0, 8.4, -84.0, 206.0, 8.4, -84.0)))
    b.rig("yule_works", 0.0, U + 1.0, 0.0, 0.0)
    b.rig("yule_pipers", 60.6, U, -16.1, 0.0, n=11, z0=-25.6, gap=1.9)
    b.rig("yule_smoke", 0.0, 0.0, 0.0, 0.0, points=[[-112.0, 50.6, 100.0], [-60.0, 50.6, 126.0], [42.0, 16.4, -153.0], [10.8, 61.0, 254.6]], radius=320)
    b.rig("yule_heat", 0.0, 60.0, 0.0, 0.0, half=HALF, radius=900)
    b.rig("yule_sign", -144.0, 26.0, -222.0, 0.0)
    b.rig("yule_flies", 0.0, 2.0, 0.0, 0.0, points=[[-164.0, 1.0, -130.0], [-145.0, 1.0, 30.0], [-216.0, 1.0, 50.0], [-190.0, 1.0, 140.0],
          [-120.0, 1.0, 210.0], [120.0, 1.0, 215.0], [153.0, -9.0, 20.0], [-60.0, 1.0, -150.0], [260.0, 1.0, 60.0]], radius=400)
    # ---- the lights: strings of bulbs, and the edges of things picked out in them
    y = R + 1.0
    zig = [(-11.7, R - 0.2, za, 11.7, R - 0.2, zc) for za, zc in ((-112.0, -107.0), (-102.0, -106.0), (-101.0, -96.0), (-84.0, -79.0), (-74.0, -78.0),
                                                                  (-73.0, -68.0), (-64.0, -67.0))]
    b.rig("yule_bulbs", 0.0, R, -90.0, 0.0, lines_path=_pairs(*zig), sag=2.2, step=1.9, radius=60)
    b.rig("yule_bulbs", 0.0, R, 0.0, 0.0, mode=1, sag=0.0, step=2.4, radius=110, lines_path=_pairs(
        (-53.7, y, -51.6, -53.7, y, 59.6), (53.7, y, 59.6, 53.7, y, -51.6), (-53.6, y, -51.7, -12.0, y, -51.7), (12.0, y, -51.7, 53.6, y, -51.7),
        (-54.0, TRAIN_Y - 0.4, 51.8, 54.0, TRAIN_Y - 0.4, 51.8)))
    b.rig("yule_bulbs", -64.0, 33.0, -4.0, 0.0, mode=2, sag=0.0, step=1.7, radius=80, lines_path=_pairs(
        (-62.1, 39.8, -27.2, -62.1, 39.8, 19.2), (-62.1, 31.8, 19.2, -62.1, 31.8, -27.2), (-62.1, 39.8, 19.2, -62.1, 31.8, 19.2),
        (-62.1, 31.8, -27.2, -62.1, 39.8, -27.2)))
    b.rig("yule_bulbs", 63.0, 40.0, 0.0, 0.0, mode=2, sag=0.0, step=1.8, radius=90, lines_path=_pairs(
        (62.5, 37.8, -29.0, 62.5, 37.8, 29.0), (62.5, 28.6, 29.0, 62.5, 28.6, -29.0), (63.8, 41.9, -30.0, 63.8, 41.9, 30.0),
        (63.8, 44.3, 22.0, 63.8, 44.3, -22.0), (63.8, 46.7, -14.0, 63.8, 46.7, 14.0)))
    b.rig("yule_bulbs", 0.0, 44.0, 84.0, 0.0, mode=1, sag=0.0, step=2.0, radius=80, lines_path=_pairs(
        (-20.0, CTRL + 0.2, 73.8, 20.0, CTRL + 0.2, 73.8), (-27.4, DTOP + 0.2, 82.8, 27.4, DTOP + 0.2, 82.8), (-27.6, DTOP + 13.6, 83.0, -14.4, DTOP + 13.6, 83.0),
        (14.4, DTOP + 13.6, 83.0, 27.6, DTOP + 13.6, 83.0), (-27.4, DTOP + 0.2, 121.2, 27.4, DTOP + 0.2, 121.2)))
    b.rig("yule_bulbs", -84.0, 34.0, 84.0, 0.0, mode=0, sag=0.0, step=2.2, radius=90, lines_path=_pairs(
        (-127.0, T + 20.6, 82.6, -41.0, T + 20.6, 82.6), (-40.6, T + 20.6, 83.0, -40.6, T + 20.6, 145.0), (-127.4, T + 20.6, 145.0, -127.4, T + 20.6, 83.0)))
    b.rig("yule_bulbs", 73.0, 30.0, 84.0, 0.0, mode=0, sag=0.0, step=2.2, radius=80, lines_path=_pairs(
        (36.0, PTOP + 2.6, 83.8, 110.0, PTOP + 2.6, 83.8), (35.8, PTOP + 2.6, 84.0, 35.8, PTOP + 2.6, 134.0)))
    b.rig("yule_bulbs", 0.0, 20.0, -142.0, 0.0, mode=2, sag=0.0, step=1.7, radius=80, lines_path=_pairs(
        (-19.0, 22.9, -144.2, 19.0, 22.9, -144.2), (19.0, 14.3, -144.0, -19.0, 14.3, -144.0), (-19.0, 22.9, -139.8, 19.0, 22.9, -139.8)))
    b.rig("yule_bulbs", -145.0, 14.0, -1.0, 0.0, mode=3, sag=0.0, step=1.5, radius=60, lines_path=_pairs(
        (-160.0, 10.0, -6.6, -130.0, 10.0, -6.6), (-160.0, 10.0, 4.6, -130.0, 10.0, 4.6), (-145.0, 18.2, -8.6, -145.0, 18.2, 6.6)))
    b.rig("yule_bulbs", -235.0, 12.0, -88.0, 0.0, mode=0, sag=2.4, step=2.0, radius=80, lines_path=_pairs(
        (-198.0, 11.4, -97.2, -233.6, 19.0, -92.2), (-198.0, 11.4, -78.8, -233.6, 19.0, -92.2), (-236.0, 19.0, -92.2, -271.0, 5.6, -122.0),
        (-236.0, 19.0, -92.2, -271.0, 5.6, -62.0)))
    b.rig("yule_bulbs", -204.0, 22.0, -242.0, 0.0, mode=1, sag=0.0, step=2.2, radius=100, lines_path=_pairs(
        (-259.0, 22.7, -241.4, -149.0, 22.7, -241.4), (-258.0, 10.8, -242.2, -150.0, 10.8, -242.2)))
    b.rig("yule_bulbs", 0.0, 44.0, 238.0, 0.0, mode=0, sag=0.0, step=1.9, radius=60, lines_path=_pairs(
        (-17.0, SUMMIT + 13.4, 237.8, 17.0, SUMMIT + 13.4, 237.8), (-59.6, SUMMIT + 3.0, 261.4, -59.6, SUMMIT + 3.0, 237.6), (59.6, SUMMIT + 3.0, 237.6, 59.6, SUMMIT + 3.0, 261.4)))
    b.rig("yule_bulbs", 235.0, 30.0, 80.0, 0.0, mode=1, sag=0.0, step=2.4, radius=90, lines_path=_pairs(
        (239.0, 7.4, 44.0, 239.0, 43.4, 104.0), (218.2, 19.4, -1.5, 218.2, 19.4, 39.5), (252.2, 17.6, 42.6, 252.2, 17.6, -4.0)))
    b.rig("yule_bulbs", -208.0, 20.0, 196.0, 0.0, mode=0, sag=0.0, step=2.2, radius=70, lines_path=_pairs(
        (-237.6, 20.4, 194.2, -178.4, 20.4, 194.2), (-178.2, 20.4, 194.4, -178.2, 20.4, 245.6)))
    b.rig("yule_bulbs", -178.0, 26.0, 62.0, 0.0, mode=3, sag=0.0, step=2.0, radius=70, lines_path=_pairs(
        (-198.8, T + 12.4, 59.0, -155.2, T + 12.4, 59.0), (-155.0, T + 12.4, 59.2, -155.0, T + 12.4, 100.8)))




STAGES = [_ground, _backdrop, _village, _square, _terrace, _ring, _diner, _row, _theatre, _dispatch, _sleigh_rail,
          _workshop, _vault, _post, _dead, _slope, _barn, _pole, _icebridge, _stream, _mill, _kissing, _globe, _treelot,
          _swanpond, _cups, _bauble, _yards, _gate, _carpark, _motel, _giant, _gully, _coaster, _backlot, _under,
          _paths, _people, _desert, _rigs]
