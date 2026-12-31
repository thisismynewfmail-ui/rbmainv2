"""Yuletown, U.S.A. -- the Christmas park out on the desert highway, a night
in the middle of July.

It is forty degrees at ten in the evening.  The snow is polyester, the Alps
round the edge are plywood, every bulb is lit, and everybody who worked here
was dressed as an elf.

Layout (north is +z; the numbers are heights):

  z +280 ~~~~~~~~~~~~~~~~~~~~~~~~~~ THE ALPS (painted) ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
         THE REINDEER BARN     THE DRY SLOPE (14 to 38), the       THE NORTH POLE: a
         Gary, his paddock,    snow machines, the magic carpet,    plaster iceberg (28),
         the French hens       THE SUMMIT HUT                      its pole, THE ICE CAVE
  z +150 .... | ======= THE UPPER TERRACE (14) =================== | ................
              |  SANTA'S     THE DISPATCH: the tower,  THE LETTERS |  the icicle bridge
         THE  |  WORKSHOP    the sleigh's lever (28)   POST OFFICE |
         OLD  | - - - - - [ the grand stairs ] - - - - - - - - - - |  THE GULLY   THE
  z  +50 MILL |  MRS.        SANTA'S SQUARE (4)        THE NUT-    |  (-12), the  SLEIGH
         THE  |  CLAUS'S     Old Tannenbob, the        CRACKER     |  staff       COASTER:
         SNOW |  DINER       talking tree; the ring    THEATRE     |  bridge      its lift
         GLOBE|  (the safe   of balconies (17) and                 |              hill is a
         ===== kissing bridge  the toy train                       |              stair (40)
  z  -52      |  THE COCOA   GINGERBREAD ROW: four houses          |
         THE  |  CUPS        along CANDY CANE LANE                 |  THE BACKLOT (staff
         TREE | ===================[ steps ]====================== |  only: it is not
         LOT     THE SWAN POND                                        Christmas back here)
  z -140 ===================== THE GATE, U.S.A. =====================================
         THE INN (no room)    THE CAR PARK: a sea of forgotten inflatable snowmen
  z -280 ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

  under it all, THE UTILIDOR (-13): the staff tunnels, painted cheerful as far
  as a visitor could ever see and plain after that -- the costume hall, the elf
  canteen, the plant that keeps the North Pole at fourteen degrees.

Everybody deploys in Mrs. Claus's Diner, on the west side of the square.

What makes it this place:

* **The sleigh.**  Nine plywood reindeer and a sleigh the size of a bus sit on
  a rail over the grand stairs.  Pull the lever on the Dispatch's balcony and
  they rear up and go: round and round over the square, bells and all, and
  everything in the park comes to see Santa -- in the middle of a ring of
  balconies.
* **The ring.**  A balcony runs right round the square at the first floor, from
  the diner over Gingerbread Row to the theatre, and joins the terrace at both
  ends.  A toy train goes round on its parapet.
* **The high route.**  The post office's roof, the icicle bridge, the iceberg's
  shoulder, the coaster's lift hill: forty feet up, half way round the park.
* **The twelve days.**  A partridge in a palm tree is only the first of them.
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
SKY = {"top": "#1b1246", "horizon": "#7c2f63", "sun": [-0.46, 0.60, -0.52],
       "clouds": 0.34, "tint": "#ffb890"}
AMBIENT = "#a07898"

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
WSH = rect(-126.0, -36.0, 84.0, 144.0)
PST = rect(36.0, 110.0, 84.0, 134.0)
TREE = (0.0, 0.0)
CUPS = (-84.0, -82.0)
GLOBE = (-216.0, -4.0)
POLE = (212.0, 204.0)

# the utilidor
MAIN = rect(-122.0, 138.0, -52.0, -40.0)
NORTH = rect(-46.0, -34.0, -40.0, 70.0)
HALLC = rect(-32.0, 14.0, -22.0, 16.0)          # the costume hall
CANT = rect(-92.0, -48.0, -24.0, 14.0)          # the elf canteen
PLANT = rect(24.0, 62.0, -28.0, 12.0)           # the chiller plant
SOUTH = rect(20.0, 32.0, -140.0, -52.0)
EAST = rect(168.0, 196.0, -52.0, -40.0)         # on from the gully to the backlot
# its stairs: (rect, axis, low end, high end, the height at the top)
ST_CUPS = rect(-122.0, -112.0, -84.0, -52.0)
ST_THE = rect(70.0, 78.0, -40.0, -10.0)
ST_VAULT = rect(-46.0, -34.0, 70.0, 100.0)
ST_GATE = rect(20.0, 32.0, -166.0, -140.0)
ST_BACK = rect(196.0, 222.0, -52.0, -40.0)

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
    b.box([lx, y + h - 1.0, lz], [2.2, 0.5, 2.2], GREEN_DK, collide=False)
    b.box([lx, y + h - 2.1, lz], [1.6, 1.8, 1.6], lamp, material="neon", collide=False)
    _pool(b, lx, lz, y, 13.0, lamp)


def _pool(b: Area, x: float, z: float, y: float, size: float, colour: str = LIT) -> None:
    """The light a lamp throws on the floor: two soft discs."""
    b.cyl([x, y + 0.05, z], [size, 0.06, size], colour, material="neon", alpha=0.10, collide=False)
    b.cyl([x, y + 0.09, z], [size * 0.55, 0.06, size * 0.55], colour, material="neon", alpha=0.13, collide=False)


def _facing(side: str) -> Tuple[bool, float]:
    """(does the wall run along x?, which way is out)."""
    return side in ("z-", "z+"), (-1.0 if side.endswith("-") else 1.0)


def _window(b: Area, side: str, at: float, u: float, y: float, w: float = 5.0, h: float = 6.0,
            kind: str = "yule_win_warm", frame: str = WHITE, box: str = "", shutters: str = "") -> None:
    """A lit window on the face of a wall: the panes are painted (and glow),
    the frame, the sill and the flower box are real.  ``at`` is the wall's
    face, ``u`` the middle of the window along it."""
    along_x, out = _facing(side)
    turn = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}[side]

    def put(du: float, dy: float, su: float, sy: float, d: float, off: float, c: str, **kw) -> None:
        if along_x:
            b.box([u + du, y + dy, at + out * off], [su, sy, d], c, **kw)
        else:
            b.box([at + out * off, y + dy, u + du], [d, sy, su], c, **kw)
    p = [u, y, at + out * 0.12] if along_x else [at + out * 0.12, y, u]
    b.box(p, [w, h, 0.24], WARM, r=[0.0, turn, 0.0], material="neon", decal=kind)
    put(0.0, h / 2.0 + 0.3, w + 1.2, 0.6, 0.7, 0.35, frame)
    put(0.0, -h / 2.0 - 0.3, w + 1.6, 0.6, 1.1, 0.55, SNOW)
    for sgn in (-1.0, 1.0):
        put(sgn * (w / 2.0 + 0.3), 0.0, 0.6, h, 0.6, 0.3, frame)
        if shutters:
            put(sgn * (w / 2.0 + 0.6 + 0.9), 0.0, 1.8, h, 0.4, 0.2, shutters)
    if box:
        put(0.0, -h / 2.0 - 1.2, w + 0.6, 1.2, 1.4, 0.7, box)
        for k in range(3):
            put((k - 1) * w * 0.33, -h / 2.0 - 0.1 - 0.05, 1.0, 1.0, 1.0, 0.95, [RED, WHITE, RED][k], collide=False)


def _drips(b: Area, side: str, at: float, lo: float, hi: float, y: float, rng: random.Random,
           colour: str = ICING, step: float = 2.6, long: float = 2.2) -> None:
    """Icing (or polyester snow) hanging over an edge in scallops."""
    along_x, out = _facing(side)
    n = max(2, int(round((hi - lo) / step)))
    w = (hi - lo) / n
    for k in range(n):
        d = long * (0.45 + 0.55 * ((k * 7 + 3) % 5) / 4.0) * rng.uniform(0.85, 1.1)
        u = lo + (k + 0.5) * w
        if along_x:
            b.box([u, y - d / 2.0, at + out * 0.2], [w - 0.12, d, 0.4], colour, collide=False)
        else:
            b.box([at + out * 0.2, y - d / 2.0, u], [0.4, d, w - 0.12], colour, collide=False)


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
        b.cyl([cx, y + seg * (k + 0.5), pz], [1.9 - k * 0.17, seg, 1.9 - k * 0.17], "#8a6440" if k % 2 else "#7a5636",
              collide=k == 0)
        if lights:
            b.cyl([cx, y + seg * (k + 0.96), pz], [2.2 - k * 0.17, 0.4, 2.2 - k * 0.17],
                  [GOLD, "#e8ecf8"][k % 2], material="metal", collide=False)
    top = y + h
    leaf = ("#3a8a3e", "#2f7a38", "#4a9a44")
    for k in range(8):
        a = a0 + k / 8.0 * math.pi * 2.0
        for (r0, drop, length, tilt, wide) in ((2.9, 0.55, 6.2, 0.10, 2.0), (7.4, -1.3, 4.8, 0.72, 1.5)):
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
        b.box([x, yy, z], [w, 1.8 * s, w], leaf if k % 2 else PINE_HI, r=turn, collide=k == 0)
        b.box([x, yy + 1.3 * s, z], [w * 0.66, 0.9 * s, w * 0.66], leaf, r=turn, collide=False)
        if snow:
            b.box([x, yy + 0.98 * s, z], [w * 0.9, 0.24 * s, w * 0.9], SNOW, r=turn, collide=False)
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
          every: float = 6.0) -> None:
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


def _grid(lo: float, hi: float, step: float) -> List[float]:
    n = max(1, int(round((hi - lo) / step)))
    return [lo + (hi - lo) * k / n for k in range(n + 1)]


def _well(b: Area, area: Rect, floor: float, top: float, colour: str, open_sides: Sequence[str]) -> None:
    """The walls of a stairwell cut down through the ground: a lining round it
    from the floor below to the underside of the turf."""
    x0, x1, z0, z1 = area
    room_walls(b, (x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 1.0), 1.0, floor, top, colour,
               sides=[sd for sd in ("x-", "x+", "z-", "z+") if sd not in open_sides])
