r"""Whirligig Hill -- a farm outside Harrow where somebody kept building.

Orrin Pike's wife liked a breeze.  He made her a whirligig for the garden,
and then another, and fifty years later there was a hill of them: sawyers,
mules, geese, bicycles, angels, a fish thirty feet long, every blade tiled with
road-sign reflectors, and on the top of it the Great Louella, a hundred and
eighteen feet to the star.  She has been on the brake since the spring.
Tonight there is a twister walking about behind the county.

Layout (north is +z)::

   z +280 ............................... the bank, and storm drains in it ...............................
      THE RESTING FIELD   |         THE ORCHARD  (apples, hives)           |   THE BOTTLE CHAPEL
      the weighbridge     |====== the back lane ==========================>|   (the tower, the bottle
      ------ r            |            the Back Stair                      |   trees, her stone)
             i            |   .-------- 1 the barnyard --------.           |
      THE    m            |  / .------ 2 the menagerie ------.  \          |   THE POND
      SCRAP               | | | .----- 3 the bells --------.  |  |         |   (the wind pump,
      VALLEY r            | | | | .--- 4 the races ------.  | |  |  the    |   the jetty)
      (the   o            | | | | | .- 5 the flyers --.   | | |  |  east   |
      crane, a            | | | | | | 6 the heavens   |   | | |  |  lane   |   THE CRIB BARN
      the    d            | | | | | | THE GREAT LOUELLA   | | |  |         |
      trestle,            | | | | | '--- the summit ---'  | | |  |---------.
      the press)          |  \ \ \ '------ the --------'  / / /  THE HEADLAND (the bandstand;   THE
   z    0 --------------- |   '-'-'---- Long Stair ----'-'-'     THE HUB-CAP TUNNEL under it)    CORN
                 THE LONG MAN           |     |                            |                     (a maze,
      ========= the lane ===============|     |=========== the lane =======|                     a clearing)
      THE MACHINE   THE SHINING ROOM    THE ROUND BARN == the breezeway == THE PIKES' HOUSE
      SHED          (1100 road signs)   (safe room)                        (porch, gallery)
   z -170 ---------------------------------- the arch ---------------------------------------------------
      MERLE'S (gas and pie)             THE VISITORS' FIELD                THE BREEZE INN (rooms, pool)
   z -250 ============================== Route 9 ========================================================
   z -300 ............................ the interstate, up on its bank ...................................

Everybody deploys in the round barn, on a wind rose painted on the workshop
floor: a door to every quarter, a stair to the loft (and from the loft the
hoist deck, or the breezeway over to the house), a stair to the cellar.

Under it all::

      the cellar (the flywheel) --- the drive shaft tunnel --- the heart of the hill --- the belt way --- the
      under the barn                | three machine bays       a hall thirty six high,    (out to the
                                    | the root cellar          a stair round the great     scrap valley)
                                    (up by the house)          shaft to the summit   \--- the hall of spare heads
                                                                                          (up to the second terrace)

What makes it this place:

* **One wind.**  Every machine on the hill is turned by the same gusting
  wind, which goes up it from the bottom to the top; the line shaft under
  the hill turns with them.
* **The reflectors.**  Cars go by on the interstate and their light goes over
  the hill like a hand over a piano; lightning does the whole of it at once;
  and a reflector shines back most at whoever is looking at it.
* **The Great Louella.**  The lure: let go the brake and she runs away, and
  takes the rest of the hill with her, and everything dead for miles climbs up
  through the terraces to see -- which is where you want them.
* **Seven terraces**, every one a wall high: a long stair up the front, a
  narrow one up the back, a wagon road that goes round and round, a gully, and
  for anybody in a hurry the walls themselves.
"""
from __future__ import annotations

import math
import random
from typing import Dict, List, Optional, Sequence, Tuple

from .kit import (
    CONCRETE, CONCRETE_DARK, FLOOR, GLASS, STEEL, STEEL_DARK, WARM, WOOD, WOOD_DARK, WOOD_LIGHT,
    Area, barrel_spot, bench, building, bus, car, carve, crate, deploy_pad, flight, gable, holed_wall,
    plate, rect, room_walls, sign_decal, slab, strip_light, supply_ammo, supply_med, threshold,
    van, wall, wall_sign)
from ..events.kit import letters

Rect = Tuple[float, float, float, float]

HALF = 280.0
SKY = {"top": "#39425f", "horizon": "#e08a4c", "sun": [-0.72, 0.36, -0.42],
       "clouds": 0.9, "tint": "#8d93ab"}
AMBIENT = "#a08a80"
GROUND = "#5f7a38"
FOG = 720.0

# ----------------------------------------------------------------- palette
GRASS = ("#7a9c3c", "#86a844", "#6f9038")       # the fields, in patches
TURF = ("#86ac42", "#7da53c", "#90b44a", "#82a840", "#8cb048", "#7fa63e", "#94b850")   # terrace by terrace
BANK = "#a8a848"                                # long dry grass at the foot of a wall
DIRT = "#c08c58"
DIRT_DARK = "#a87848"
FURROW = "#7a5638"
STUBBLE = "#b89a4e"
GRAVEL = "#a89c88"
SOIL = "#7a5a40"
FIELDSTONE = ("#a8967c", "#9c8c78", "#b0a088", "#a09084", "#ac9a80", "#a49280", "#b4a48c")
COPING = "#d8c8a8"
TARMAC = "#4a4c52"
LINE = "#e8d040"
WATER = "#3f7f96"

# ------------------------------------------------------------------- hill
HILL = (0.0, 84.0)
RX = (156.0, 138.0, 120.0, 102.0, 84.0, 64.0, 44.0)
RZ = (132.0, 116.0, 100.0, 84.0, 70.0, 56.0, 40.0)
TOPS = (0.0, 5.6, 11.2, 16.8, 22.4, 28.0, 33.6, 40.0)
SOUTH = (-48.0, -32.0, -16.0, 0.0, 12.0, 28.0, 44.0)       # where the Long Stair meets each wall
NORTH = (216.0, 200.0, 184.0, 168.0, 156.0, 140.0, 124.0)  # and the Back Stair

# ------------------------------------------------------------- everything else
BARN = (0.0, -104.0)
BARN_R = 38.0
VALLEY = rect(-268.0, -180.0, -64.0, 172.0)
VALLEY_Y = -9.6
LEDGE_Y = -4.8
POND = (226.0, 132.0, 42.0, 36.0)
CORN = rect(180.0, 268.0, -112.0, 20.0)
SPUR = rect(100.0, 148.0, -56.0, 12.0)          # the headland the tunnel goes through
TUNNEL = rect(100.0, 148.0, -48.0, -32.0)
ROUTE9 = rect(-280.0, 280.0, -264.0, -240.0)
CHAPEL_YARD = rect(104.0, 184.0, 208.0, 272.0)
CHAPEL_Y = 2.4
RESTING = rect(-264.0, -188.0, 192.0, 264.0)


# =================================================================== land
class Land:
    """The ground as columns of blocks, four units square: each has the
    height of its top, what it is made of, and any hollows under it.

    Columns of a kind are glued into the biggest rectangles they make, so the
    land is a tiling -- no two pieces ever overlap -- and every step of it is
    exactly as solid as it looks."""

    C = 4.0
    N = 140
    BASE = -26.0

    def __init__(self) -> None:
        n = self.N
        self.h = [[0.0] * n for _ in range(n)]
        self.k = [["grass0"] * n for _ in range(n)]
        self.v: Dict[Tuple[int, int], List[Tuple[float, float]]] = {}

    @staticmethod
    def mid(i: int) -> float:
        return -HALF + 4.0 * i + 2.0

    def span(self, r: Rect):
        """The cells whose middles are in ``r``."""
        i0, i1 = int(math.ceil((r[0] + HALF - 2.0) / 4.0 - 1e-6)), int(math.floor((r[1] + HALF - 2.0) / 4.0 + 1e-6))
        j0, j1 = int(math.ceil((r[2] + HALF - 2.0) / 4.0 - 1e-6)), int(math.floor((r[3] + HALF - 2.0) / 4.0 + 1e-6))
        for i in range(max(0, i0), min(self.N - 1, i1) + 1):
            for j in range(max(0, j0), min(self.N - 1, j1) + 1):
                yield i, j

    def put(self, r: Rect, h: Optional[float] = None, kind: str = "") -> None:
        for i, j in self.span(r):
            if h is not None:
                self.h[i][j] = h
            if kind:
                self.k[i][j] = kind

    def dig(self, r: Rect, y0: float, y1: float) -> None:
        """A hollow from ``y0`` up to ``y1`` under (or through) the land."""
        for i, j in self.span(r):
            self.v.setdefault((i, j), []).append((y0, y1))

    def ramp(self, r: Rect, way: str, y0: float, y1: float, kind: str = "road") -> None:
        """Cells climbing from ``y0`` (just before the first) to ``y1`` (just
        after the last) toward ``way``."""
        axis_x = way[0] == "x"
        lo, hi = (r[0], r[1]) if axis_x else (r[2], r[3])
        n = int(round((hi - lo) / 4.0))
        for k in range(n):
            f = (k + 1) / float(n + 1)
            h = round(y0 + (y1 - y0) * f, 3)
            a = lo + 4.0 * k if way[1] == "+" else hi - 4.0 * (k + 1)
            cell = (a, a + 4.0, r[2], r[3]) if axis_x else (r[0], r[1], a, a + 4.0)
            self.put(cell, h, kind)

    def at(self, x: float, z: float) -> float:
        i, j = int((x + HALF) // 4.0), int((z + HALF) // 4.0)
        if not (0 <= i < self.N and 0 <= j < self.N):
            return 0.0
        return self.h[i][j]

    # ---------------------------------------------------------- building it
    def emit(self, b: Area, colours: Dict[str, str], soil: str) -> int:
        n = self.N
        keys = [[(self.h[i][j], self.k[i][j], tuple(sorted(self.v.get((i, j), ())))) for j in range(n)]
                for i in range(n)]
        used = [[False] * n for _ in range(n)]
        made = 0
        for i in range(n):
            for j in range(n):
                if used[i][j]:
                    continue
                key = keys[i][j]
                # the run along z, then as many equal rows along x
                j1 = j
                while j1 + 1 < n and not used[i][j1 + 1] and keys[i][j1 + 1] == key:
                    j1 += 1
                i1 = i
                while i1 + 1 < n and all(not used[i1 + 1][q] and keys[i1 + 1][q] == key
                                         for q in range(j, j1 + 1)):
                    i1 += 1
                for p in range(i, i1 + 1):
                    for q in range(j, j1 + 1):
                        used[p][q] = True
                area = (-HALF + 4.0 * i, -HALF + 4.0 * (i1 + 1), -HALF + 4.0 * j, -HALF + 4.0 * (j1 + 1))
                top, kind, voids = key
                floor = self.BASE
                for y0, y1 in voids:
                    if y0 - floor > 1e-6:
                        slab(b, area, y0, y0 - floor, soil)
                        made += 1
                    floor = y1
                if top - floor > 1e-6:
                    opts = {"studs": True}
                    if kind.startswith(("grass", "turf", "bank", "lawn")):
                        opts["material"] = "grass"
                    slab(b, area, top, top - floor, colours[kind], **opts)
                    made += 1
        return made

    def faces(self, least: float = 2.4):
        """Every upright face of the land at least ``least`` high, as straight
        runs: ``(facing, at, lo, hi, y0, y1)`` -- the way it looks, the plane
        it stands on, along it from ``lo`` to ``hi``, foot and top."""
        n = self.N
        out = []
        for side in ("x", "z"):
            for a in range(n - 1):
                run = None
                for c in range(n):
                    p = self.h[a][c] if side == "x" else self.h[c][a]
                    q = self.h[a + 1][c] if side == "x" else self.h[c][a + 1]
                    here = None
                    if abs(p - q) >= least:
                        here = (side + ("+" if p > q else "-"), min(p, q), max(p, q))
                    if run and run[0] == here:
                        run[2] = c + 1
                        continue
                    if run:
                        out.append((run[0][0], -HALF + 4.0 * (a + 1), -HALF + 4.0 * run[1],
                                    -HALF + 4.0 * run[2], run[0][1], run[0][2]))
                    run = [here, c, c + 1] if here else None
                if run:
                    out.append((run[0][0], -HALF + 4.0 * (a + 1), -HALF + 4.0 * run[1],
                                -HALF + 4.0 * run[2], run[0][1], run[0][2]))
        return out


def _rho(k: int, dx: float, dz: float) -> float:
    """How far out (dx, dz) is on terrace wall ``k`` (1..7): 1 is on it."""
    th = math.atan2(dz, dx)
    wob = 1.0 + 0.05 * math.sin(4.0 * th) + 0.012 * math.sin(8.0 * th + k * 1.3)
    return math.hypot(dx / RX[k - 1], dz / RZ[k - 1]) / wob


def tier(x: float, z: float) -> int:
    """Which terrace a point is on: 0 the farm, 7 the summit."""
    dx, dz = x - HILL[0], z - HILL[1]
    for k in range(7, 0, -1):
        if _rho(k, dx, dz) <= 1.0:
            return k
    return 0


def spot(k: int, deg: float, f: float = 0.5) -> Tuple[float, float, float]:
    """A place on terrace ``k`` (x, its ground, z), ``deg`` round from the
    east by north; ``f`` 0 at its outer wall, 1 at the wall above."""
    th = math.radians(deg)
    c, s = math.cos(th), math.sin(th)

    def reach(q: int) -> float:
        if q > 7:
            return 0.0
        r = 1.0 / math.hypot(c / RX[q - 1], s / RZ[q - 1])
        return r / _rho(q, c * r, s * r)
    r = reach(k) + (reach(k + 1) - reach(k)) * f
    return (HILL[0] + c * r, TOPS[k], HILL[1] + s * r)


def _noise(x: float, z: float) -> float:
    return (math.sin(x * 0.031 + 1.3) * math.cos(z * 0.027 - 0.4) + 0.6 * math.sin(x * 0.053 - z * 0.041 + 2.0)
            + 0.4 * math.sin(z * 0.071 + x * 0.017)) / 2.0


# rectangles that stay level at the farm's own height: (rect, kind or "")
FLATS: List[Tuple[Rect, str]] = [
    (rect(-48.0, 48.0, -152.0, -48.0), "dirt"),                 # the barnyard
    (rect(-180.0, -48.0, -76.0, -60.0), "road"),                # the lane west
    (rect(48.0, 100.0, -76.0, -60.0), "road"),                  # and east
    (rect(-12.0, 12.0, -240.0, -152.0), "road"),                # the drive
    (rect(-84.0, 84.0, -236.0, -180.0), "gravel"),              # the visitors' field
    (rect(-128.0, -72.0, -128.0, -76.0), "gravel"),             # the Shining Room's yard
    (rect(-176.0, -136.0, -136.0, -84.0), "gravel"),            # the machine shed
    (rect(56.0, 128.0, -140.0, -76.0), "lawn"),                 # the house
    (rect(-212.0, -104.0, -240.0, -168.0), "lot"),              # the gas station
    (rect(100.0, 264.0, -240.0, -164.0), "lot"),                # the motel
    (rect(180.0, 240.0, 24.0, 76.0), "gravel"),                 # the crib barn
    (rect(164.0, 180.0, -72.0, 112.0), "road"),                 # the east lane
    (rect(-176.0, -160.0, -60.0, 236.0), "road"),               # the rim road
    (rect(-160.0, 60.0, 220.0, 236.0), "road"),                 # the back lane
    (rect(60.0, 104.0, 224.0, 236.0), "road"),                  # on to the chapel
    (CHAPEL_YARD, "lawn"),
    (rect(-56.0, 68.0, 240.0, 276.0), "orchard"),               # the orchard
    (RESTING, "stubble"),                                       # the resting field
    (rect(-140.0, -108.0, -52.0, -20.0), "lawn"),               # where the Long Man stands
    (rect(-280.0, 280.0, -280.0, -236.0), "verge"),             # Route 9
]


def _land(b: Area) -> Land:
    """Everything underfoot."""
    land = Land()
    n = land.N
    # the farm: level where it is used, rolling where it is not
    flat = [[0.0 if any(r[0] <= land.mid(i) <= r[1] and r[2] <= land.mid(j) <= r[3] for r, _ in FLATS)
             or tier(land.mid(i), land.mid(j)) else 99.0 for j in range(n)] for i in range(n)]
    for i in range(n):                                  # how far to the nearest level place
        for j in range(n):
            for di, dj, d in ((-1, 0, 1.0), (0, -1, 1.0), (-1, -1, 1.4), (1, -1, 1.4)):
                if 0 <= i + di < n and 0 <= j + dj < n:
                    flat[i][j] = min(flat[i][j], flat[i + di][j + dj] + d)
    for i in range(n - 1, -1, -1):
        for j in range(n - 1, -1, -1):
            for di, dj, d in ((1, 0, 1.0), (0, 1, 1.0), (1, 1, 1.4), (-1, 1, 1.4)):
                if 0 <= i + di < n and 0 <= j + dj < n:
                    flat[i][j] = min(flat[i][j], flat[i + di][j + dj] + d)
    for i in range(0, n, 2):                            # in blocks of eight units, contour by contour
        for j in range(0, n, 2):
            cells = [(i + a, j + c) for a in (0, 1) for c in (0, 1)]
            x, z = land.mid(i) + 2.0, land.mid(j) + 2.0
            near = min(flat[a][c] for a, c in cells)
            edge = min(n - 2 - i, i, n - 2 - j, j)
            swell = max(0.0, (_noise(x * 1.7 + 40.0, z * 1.7 - 9.0) + 0.55)) * 3.4
            swell *= min(1.0, near / 6.0) * min(1.0, edge / 5.0)
            level = int(swell / 0.9)
            for a, c in cells:
                land.h[a][c] = round(level * 0.9, 2)
                land.k[a][c] = "grass%d" % ((0, 1, 2, 1)[level % 4])
    for r, kind in FLATS:
        land.put(r, None, kind)
    # Route 9, a car wide each way, and the ditch along it
    land.put(rect(-280.0, 280.0, -264.0, -240.0), 0.0, "tarmac")
    land.put(rect(-280.0, 280.0, -272.0, -264.0), -1.4, "verge")
    # the hill
    ring: Dict[Tuple[int, int], int] = {}
    for i in range(n):
        for j in range(n):
            k = tier(land.mid(i), land.mid(j))
            if k:
                ring[(i, j)] = k
    for k, r in ((1, rect(88.0, 164.0, -72.0, 12.0)), (2, rect(92.0, 156.0, -64.0, 12.0)),
                 (3, rect(100.0, 148.0, -56.0, 12.0))):
        for i, j in land.span(r):
            ring[(i, j)] = max(ring.get((i, j), 0), k)
    for (i, j), k in ring.items():
        land.h[i][j] = TOPS[k]
        land.k[i][j] = "turf%d" % k
    # long grass in a bank at the foot of every wall
    for (i, j), k in ring.items():
        if k < 7 and any(ring.get((i + di, j + dj), 0) > k for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            land.h[i][j] = TOPS[k] + 1.4
            land.k[i][j] = "bank"
    # the wagon road, a quarter turn and a ramp at a time
    for k, a0, a1 in ((1, 4.0, 74.0), (2, 98.0, 176.0), (3, 184.0, 250.0), (4, 285.0, 353.0),
                      (5, 8.0, 66.0), (6, 104.0, 172.0)):
        for (i, j), q in ring.items():
            if q != k:
                continue
            dx, dz = land.mid(i) - HILL[0], land.mid(j) - HILL[1]
            a = math.degrees(math.atan2(dz, dx)) % 360.0
            d = math.hypot(dx, dz)
            out = d * (1.0 / _rho(k, dx, dz) - 1.0)
            inn = d * (1.0 - 1.0 / _rho(k + 1, dx, dz))
            if a0 <= a <= a1 and abs(out - inn) < 7.0:
                land.k[i][j] = "road"
                land.h[i][j] = TOPS[k]
    for r, way, k in ((rect(148.0, 156.0, 68.0, 96.0), "z+", 0), (rect(20.0, 48.0, 188.0, 196.0), "x-", 1),
                      (rect(-120.0, -112.0, 72.0, 100.0), "z-", 2), (rect(-48.0, -20.0, 4.0, 12.0), "x+", 3),
                      (rect(76.0, 84.0, 68.0, 96.0), "z+", 4), (rect(20.0, 48.0, 124.0, 132.0), "x-", 5),
                      (rect(-44.0, -36.0, 68.0, 100.0), "z-", 6)):
        land.ramp(r, way, TOPS[k], TOPS[k + 1])
    # the two stairs' cuts through the walls (the flights are laid in them)
    for k, w in enumerate(SOUTH):
        land.put(rect(-8.0, 8.0, w - 4.0, w + 4.0), TOPS[k], "stair")
        land.put(rect(-8.0, 8.0, w + 4.0, (SOUTH[k + 1] if k < 6 else 56.0) - 4.0), TOPS[k + 1], "stair")
    for k, w in enumerate(NORTH):
        land.put(rect(-4.0, 4.0, w - 4.0, w + 4.0), TOPS[k], "stair")
        land.put(rect(-4.0, 4.0, (NORTH[k + 1] if k < 6 else 112.0) + 4.0, w - 4.0), TOPS[k + 1], "stair")
    # the gully: a wet stair of stones from the valley's rim up to the races
    for q in range(19):
        x0 = -148.0 + 4.0 * q
        zc = 26.0 + 4.0 * round(1.2 * math.sin(q * 0.55))
        land.put(rect(x0, x0 + 4.0, zc - 6.0, zc + 6.0), round(22.4 * (q + 1) / 20.0, 2), "gully")
    # the road through the headland
    land.put(rect(84.0, 100.0, -48.0, -32.0), 0.0, "road")
    land.put(rect(148.0, 184.0, -48.0, -32.0), 0.0, "road")
    land.put(rect(76.0, 88.0, -60.0, -32.0), 0.0, "road")
    land.put(rect(48.0, 88.0, -60.0, -48.0), 0.0, "dirt")
    land.dig(TUNNEL, 0.0, 14.0)
    # the scrap valley: a ledge half way down, a cart ramp at either end
    land.put(VALLEY, LEDGE_Y, "valley")
    land.put(rect(VALLEY[0] + 8.0, VALLEY[1] - 8.0, VALLEY[2] + 8.0, VALLEY[3] - 8.0), VALLEY_Y, "valley")
    land.ramp(rect(-224.0, -212.0, -64.0, -12.0), "z-", VALLEY_Y, 0.0, "road")
    land.ramp(rect(-240.0, -228.0, 120.0, 172.0), "z+", VALLEY_Y, 0.0, "road")
    # the corn, in furrows, with the lane through it
    for q in range(33):
        z0 = CORN[2] + 4.0 * q
        land.put(rect(CORN[0], CORN[1], z0, z0 + 4.0), 0.5 if q % 2 else 0.0, "furrow%d" % (q % 2))
    land.put(rect(CORN[0], CORN[1], -48.0, -32.0), 0.0, "road")
    land.put(rect(212.0, 236.0, -92.0, -68.0), 0.5, "stubble")          # the scarecrow's clearing
    # the motel's pool, emptied for the winter
    px0, px1, pz0, pz1 = 160.0, 208.0, -228.0, -208.0
    land.put(rect(px0, px1, pz0, pz1), -4.6, "pool")
    for k, h in enumerate((-1.2, -2.4, -3.5)):
        land.put(rect(px0 + 4.0 * k, px0 + 4.0 * (k + 1), pz0, pz1), h, "pool")
    # the chapel's knoll and the Long Man's mound
    land.put(CHAPEL_YARD, 1.2, "lawn")
    land.put(rect(CHAPEL_YARD[0] + 4.0, CHAPEL_YARD[1] - 4.0, CHAPEL_YARD[2] + 4.0, CHAPEL_YARD[3] - 4.0), CHAPEL_Y, "turf3")
    land.put(rect(-136.0, -112.0, -48.0, -24.0), 1.2, "turf2")
    land.put(rect(-132.0, -116.0, -44.0, -28.0), 2.4, "turf4")
    # the pond
    px, pz, rx, rz = POND
    for i in range(n):
        for j in range(n):
            q = math.hypot((land.mid(i) - px) / rx, (land.mid(j) - pz) / rz)
            if q < 0.86:
                land.h[i][j], land.k[i][j] = -2.8, "mud"
            elif q < 1.0:
                land.h[i][j], land.k[i][j] = -1.4, "mud"
            elif q < 1.12:
                land.h[i][j], land.k[i][j] = 0.0, "sand"
    return land


_GROUND = Land()        # the land as it was last laid, for whoever stands something on it


COLOURS = {
    "grass0": GRASS[0], "grass1": GRASS[1], "grass2": GRASS[2], "lawn": "#8ab24a", "bank": BANK,
    "turf1": TURF[0], "turf2": TURF[1], "turf3": TURF[2], "turf4": TURF[3], "turf5": TURF[4], "turf6": TURF[5],
    "turf7": TURF[6], "dirt": DIRT, "road": "#c49c66", "gravel": GRAVEL, "lot": "#8a8880", "verge": "#8f9a4a",
    "tarmac": TARMAC, "stair": "#c8b492", "gully": "#8a8478", "valley": "#9a7a5a", "furrow0": FURROW,
    "furrow1": "#8c6442", "orchard": "#80a43e", "pool": "#58c0c8", "stubble": STUBBLE, "mud": "#6a6a48", "sand": "#cdb482",
}


# ================================================================== helpers
TURN = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}
OUT = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}


def bx(b, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, c: str, **kw):
    """A box by its extents."""
    return b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0], [x1 - x0, y1 - y0, z1 - z0], c, **kw)


_ghosts = [0]


def ghost(b, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> None:
    """Something solid that is drawn by other parts (a slanted wall, a
    wheel): the box they collide as, not seen.  Each is drawn in by a hair of
    its own, so that no two of its faces and no face of what it stands for
    ever share a plane."""
    _ghosts[0] += 1
    e = round(0.02 + 0.1 * (_ghosts[0] * 0.6180339 % 1.0), 3)
    bx(b, x0 + e, x1 - e, y0 + e, y1 - e, z0 + e, z1 - e, "#808080", alpha=0.0)


def panel(b, x: float, y: float, z: float, w: float, h: float, facing: str, colour: str, decal: str = "",
          d: float = 0.12, **kw):
    """A flat panel standing proud of a wall face at (x, z), looking out."""
    ox, oz = OUT[facing]
    kw.setdefault("collide", False)
    return b.box([x + ox * d / 2.0, y, z + oz * d / 2.0], [w, h, d], colour, r=[0.0, TURN[facing], 0.0],
                 decal=decal, **kw)


def allround(part):
    """Print a part's decal on every side of it, not only the front."""
    part["dw"] = 1
    return part


def disc(cx: float, cz: float, r: float, band: float = 2.0, quant: float = 0.5) -> List[Rect]:
    """A round floor as strips ``band`` deep."""
    out = []
    n = int(math.ceil(r / band))
    for k in range(-n, n):
        mid = (k + 0.5) * band
        if abs(mid) >= r:
            continue
        half = math.floor(math.sqrt(r * r - mid * mid) / quant) * quant
        if half >= 0.5:
            out.append((cx - half, cx + half, cz + k * band, cz + (k + 1) * band))
    return out


def minus(areas: Sequence[Rect], holes: Sequence[Rect]) -> List[Rect]:
    return [piece for area in areas for piece in carve(area, holes)]


def along(cx: float, cz: float, th: float, out: float, u: float) -> Tuple[float, float]:
    """A point ``out`` from (cx, cz) toward ``th`` and ``u`` along the wall
    that faces that way."""
    return (cx + math.cos(th) * out + math.sin(th) * u, cz + math.sin(th) * out - math.cos(th) * u)


def slant(b, cx: float, cz: float, th: float, out: float, u0: float, u1: float, y0: float, y1: float, t: float,
          c: str, **kw):
    """A piece of a wall that faces ``th`` (radians), its middle ``out`` from
    (cx, cz), from ``u0`` to ``u1`` along it.  Drawn at any angle; solid only
    at a quarter turn (ngon_ghost is what the rest of a round wall collides
    as)."""
    x, z = along(cx, cz, th, out, (u0 + u1) / 2.0)
    kw.setdefault("collide", False)
    return b.box([x, (y0 + y1) / 2.0, z], [u1 - u0, y1 - y0, t], c, r=[0.0, math.pi / 2.0 - th, 0.0], **kw)


def slant_ghost(b, cx: float, cz: float, th: float, out: float, u0: float, u1: float, y0: float, y1: float,
                half: float = 0.35, piece: float = 1.9) -> None:
    """What a slanted run of wall collides as: a stair of small boxes along
    its middle line, never more than half a unit off the wall you see."""
    n = max(1, int(math.ceil((u1 - u0) / piece)))
    for k in range(n):
        xa, za = along(cx, cz, th, out, u0 + (u1 - u0) * k / n)
        xb, zb = along(cx, cz, th, out, u0 + (u1 - u0) * (k + 1) / n)
        ghost(b, min(xa, xb) - half, max(xa, xb) + half, y0, y1, min(za, zb) - half, max(za, zb) + half)


def spill(b, x: float, y: float, z: float, w: float, d: float, c: str) -> None:
    """Something flat on a floor that nobody trips over: paint, a mat, a
    drift of leaves."""
    b.box([x, y + 0.05, z], [w, 0.1, d], c, collide=False)


def lamp(b, x: float, z: float, y: float = 0.0, h: float = 11.0, c: str = "#ffd890") -> None:
    """A yard lamp: a scaffold pole, a jam-jar lantern under a tin hat."""
    b.box([x, y + 0.5, z], [2.2, 1.0, 2.2], "#8a7a66")
    b.cyl([x, y + h / 2.0 + 0.5, z], [0.7, h - 1.0, 0.7], "#5a4634")
    b.box([x, y + h + 0.75, z], [1.5, 1.5, 1.5], c, material="neon", collide=False)
    b.box([x, y + h + 1.7, z], [2.6, 0.4, 2.6], "#2f7f86")


def frame_window(b, facing: str, at: float, lo: float, hi: float, y0: float, y1: float, c: str, d: float = 0.35,
                 bars: bool = True) -> None:
    """The woodwork round a window in a wall whose outside face is at ``at``:
    head, sill, jambs, a cross of glazing bars."""
    ox, oz = OUT[facing]

    def bit(a, e, ya, yb, dd):
        m = (a + e) / 2.0
        x, z = (at, m) if ox else (m, at)
        panel(b, x, (ya + yb) / 2.0, z, e - a, yb - ya, facing, c, d=dd, collide=dd > 0.4)
    bit(lo - 0.5, hi + 0.5, y1, y1 + 0.55, d + 0.1)
    bit(lo - 0.6, hi + 0.6, y0 - 0.5, y0, d + 0.25)
    bit(lo - 0.5, lo, y0, y1, d)
    bit(hi, hi + 0.5, y0, y1, d)
    if bars:
        m = (lo + hi) / 2.0
        bit(m - 0.15, m + 0.15, y0, y1, 0.1)
        bit(lo, hi, (y0 + y1) / 2.0 - 0.15, (y0 + y1) / 2.0 + 0.15, 0.08)


def bolt_disc(b, x: float, y: float, z: float, facing: str, c: str, size: float = 0.9, ring: bool = True) -> None:
    """A road-sign reflector on a wall or a post: a button of jewel plastic
    in a steel ring.  The big ones are remembered for the lights to find."""
    ox, oz = OUT[facing]
    turn = [math.pi / 2.0, 0.0, 0.0] if oz else [0.0, 0.0, math.pi / 2.0]
    if ring:
        b.cyl([x + ox * 0.06, y, z + oz * 0.06], [size * 1.25, 0.14, size * 1.25], "#c8ccd2", material="metal", r=turn,
              collide=False)
    b.cyl([x + ox * 0.14, y, z + oz * 0.14], [size, 0.16, size], c, material="neon", r=turn, collide=False)
    GLINTS.append((x + ox * 0.3, y, z + oz * 0.3, JEWELS.index(c) if c in JEWELS else 0, facing))


JEWELS = ("#ff3b2e", "#ffb02e", "#f4f8ff", "#2ee07e", "#3aa4ff")
GLINTS: List[Tuple[float, float, float, int, str]] = []


def wheel(b, x: float, y: float, z: float, r: float, along_x: bool, c: str = "#8a5a34", spokes: int = 3) -> None:
    """A wagon wheel stood on edge: rim, spokes, hub (what it collides as is
    up to whoever stands it there)."""
    ry = 0.0 if along_x else math.pi / 2.0
    b.add("ring", [x, y, z], [2 * r, r * 0.34, 2 * r], c, r=[math.pi / 2.0, ry, 0.0], collide=False)
    for k in range(spokes):
        b.box([x, y, z], [2 * r * 0.88, 0.24, 0.24], "#a8743e", r=[0.0, ry, math.pi * k / spokes + 0.2],
              collide=False)
    b.cyl([x, y, z], [r * 0.42, r * 0.44, r * 0.42], "#5a3a24", r=[math.pi / 2.0, ry, 0.0], collide=False)


# ============================================================ the land dressed
# where a wall of the land has a way through it, or is dressed by what is
# built there: (axis it faces, plane, from, to, how high the opening is)
OPENINGS = (
    ("x", 100.0, -48.0, -32.0, 14.0), ("x", 148.0, -48.0, -32.0, 14.0),       # the hub-cap tunnel
    ("x", -180.0, 76.0, 92.0, 99.0),                                          # the belt way
    ("z", 172.0, 8.0, 20.0, 99.0), ("z", 184.0, 8.0, 20.0, 99.0),             # the hall of heads
    ("x", 8.0, 172.0, 184.0, 99.0), ("x", 20.0, 172.0, 184.0, 99.0),
    ("z", -76.0, 64.0, 72.0, 99.0), ("z", -60.0, 64.0, 72.0, 99.0),           # the root cellar's steps
    ("x", 64.0, -76.0, -60.0, 99.0), ("x", 72.0, -76.0, -60.0, 99.0),
    ("x", 164.0, -21.0, -11.0, 99.0), ("x", 156.0, -21.0, -11.0, 99.0), ("x", 148.0, -21.0, -11.0, 99.0),   # the band's stair
    ("x", 208.0, -228.0, -208.0, 99.0), ("z", -228.0, 160.0, 208.0, 99.0), ("z", -208.0, 160.0, 208.0, 99.0),   # the pool
)
STAIRWAYS = (rect(-9.0, 9.0, -56.0, 56.0), rect(-5.0, 5.0, 116.0, 224.0))


def _quiet(facing: str, at: float, lo: float, hi: float) -> bool:
    """Is this stretch of wall one of the stairs', which dress their own?"""
    x0 = at if facing[0] == "x" else lo
    z0, z1 = (lo, hi) if facing[0] == "x" else (at, at)
    return any(facing[0] == "x" and r[0] <= x0 <= r[1] and z0 < r[3] and z1 > r[2] for r in STAIRWAYS)


def _runs(facing: str, at: float, lo: float, hi: float, y0: float, y1: float):
    """A stretch of wall, cut round the openings in it."""
    cuts = sorted((max(lo, a), min(hi, c), head) for axis, plane, a, c, head in OPENINGS
                  if axis == facing[0] and abs(plane - at) < 0.1 and a < hi and c > lo)
    u = lo
    for a, c, head in cuts:
        if a > u:
            yield u, a, y0
        if y1 - head > 1.2:
            yield a, c, head
        u = max(u, c)
    if hi > u:
        yield u, hi, y0


def _walls(b: Area, land: Land, rng: random.Random) -> None:
    """Dry-stone walls up every step of the land that is one: faced in
    fieldstone, a coping along the top, a reflector here and there."""
    for facing, at, lo_, hi_, foot, y1 in land.faces(2.4):
        if _quiet(facing, at, lo_, hi_) or y1 > 41.0:
            continue
        ox, oz = OUT[facing]
        level = min(range(8), key=lambda k: abs(TOPS[k] - y1))
        stone = FIELDSTONE[max(0, level - 1)] if y1 > 1.0 else "#9a7a5c"
        for lo, hi, y0 in _runs(facing, at, lo_, hi_, foot, y1):
            n = max(1, int(round((hi - lo) / 9.0)))
            for k in range(n):
                a, c = lo + (hi - lo) * k / n, lo + (hi - lo) * (k + 1) / n
                mid = (a + c) / 2.0
                x, z = (at, mid) if facing[0] == "x" else (mid, at)
                low = y0 - 0.3 if y0 == foot else y0
                panel(b, x, (low + y1 - 0.5) / 2.0, z, c - a, y1 - 0.5 - low, facing, stone,
                      "whirligig_stones" if (k + int(at)) % 2 else "whirligig_stones2", d=0.3, collide=True)
                if y1 - y0 > 3.5 and rng.random() < 0.16 and c - a > 5.0:
                    bolt_disc(b, x + ox * 0.3, y0 + (y1 - y0) * 0.55, z + oz * 0.3, facing, rng.choice(JEWELS), 1.1)
            # the coping, a hand proud of the wall and of the turf behind it
            if facing[0] == "x":
                bx(b, min(at - ox * 0.7, at + ox * 0.55), max(at - ox * 0.7, at + ox * 0.55), y1 - 0.5, y1 + 0.12,
                   lo, hi, COPING)
            else:
                bx(b, lo, hi, y1 - 0.5, y1 + 0.12, min(at - oz * 0.7, at + oz * 0.55),
                   max(at - oz * 0.7, at + oz * 0.55), COPING)


def _stairs(b: Area) -> None:
    """The Long Stair up the front of the hill from the barn to the summit,
    and the Back Stair up behind it: stone flights through the walls, each
    between a pair of piers with a jewel in its eye."""
    for walls, half, ends, sgn in ((SOUTH, 8.0, 56.0, 1.0), (NORTH, 4.0, 112.0, -1.0)):
        for k, w in enumerate(walls):
            lo, hi = TOPS[k], TOPS[k + 1]
            flight(b, "z", w - sgn * 4.0, w + sgn * 4.0, -half, half, lo, hi, "#cdbb9a" if k % 2 else "#c2ae8c",
                   fill=lo, rise=1.61, studs=True)
            for side in (-1.0, 1.0):
                x0, x1 = sorted((side * (half - 0.2), side * (half + 1.5)))
                za, zc = sorted((w - sgn * 4.6, w + sgn * 4.4))
                bx(b, x0, x1, lo - 0.4, hi + 1.1, za, zc, FIELDSTONE[k])
                bx(b, x0 - 0.2, x1 + 0.2, hi + 1.1, hi + 1.5, za - 0.2, zc + 0.2, COPING)
                px = side * (half + 0.65)
                foot = w - sgn * 4.6
                bolt_disc(b, px, lo + 4.6, foot, "z-" if sgn > 0 else "z+", JEWELS[(k + (side > 0)) % 4], 1.2)


# ================================================================ the edge
CULVERTS = (("x-", -150.0), ("x-", 24.0), ("x-", 208.0), ("x+", -196.0), ("x+", 60.0), ("x+", 216.0),
            ("z+", -212.0), ("z+", -20.0), ("z+", 176.0), ("z-", -84.0), ("z-", 76.0))


def _edge(b: Area, rng: random.Random) -> None:
    """The end of the farm: a bank of earth all round, grassed over, with
    storm drains coming out of it; the interstate runs along the top of the
    southern one.  Nobody climbs out: above the bank the way is barred."""
    h, t = HALF, 16.0
    earth = ("#7a5e42", "#866848", "#705638")

    def bank(side: str, lo: float, hi: float, top: float, k: int) -> None:
        ox, oz = OUT[side]
        a0, a1 = (h, h + t) if ox + oz > 0 else (-h - t, -h)
        area = (a0, a1, lo, hi) if ox else (lo, hi, a0, a1)
        slab(b, area, top, top + 26.0, "#6f8f38" if k % 2 else "#648434", studs=True, material="grass")
        # the face of it: strata of clay, stone and roots
        face = h if ox + oz > 0 else -h
        inward = {"x-": "x+", "x+": "x-", "z-": "z+", "z+": "z-"}[side]
        n = max(1, int(round((hi - lo) / 10.0)))
        for q in range(n):
            a, c = lo + (hi - lo) * q / n, lo + (hi - lo) * (q + 1) / n
            mid = (a + c) / 2.0
            x, z = (face, mid) if ox else (mid, face)
            panel(b, x, (top - 1.0) / 2.0 - 1.0, z, c - a, top + 1.0, inward, earth[(q + k) % 3],
                  "whirligig_strata", d=0.3, collide=True)

    for side in ("x-", "x+", "z+", "z-"):
        ox, oz = OUT[side]
        ends = h if ox else h + t
        cuts = sorted(u for s, u in CULVERTS if s == side)
        u, k = -ends, 0
        stops = [v for c in cuts for v in (c - 8.0, c + 8.0)] + [ends]
        south = side == "z-"
        for stop in stops:
            hole = stop in [c + 8.0 for c in cuts]
            if hole:
                _culvert(b, side, stop - 8.0, 14.0)
            else:
                while u < stop - 1e-6:
                    v = min(stop, u + rng.choice((20.0, 28.0, 36.0)))
                    if stop - v < 10.0:
                        v = stop
                    bank(side, u, v, 14.0 if south else round(14.0 + rng.uniform(0.0, 3.4), 1), k)
                    u, k = v, k + 1
            u = stop
        a0, a1 = (h + 1.0, h + 9.0) if ox + oz > 0 else (-h - 9.0, -h - 1.0)
        if ox:
            ghost(b, a0, a1, 13.0, 60.0, -h - 1.0, h + 1.0)
        else:
            ghost(b, -h - 9.0, h + 9.0, 13.0, 60.0, a0, a1)


def _culvert(b: Area, side: str, u: float, top: float) -> None:
    """A storm drain through the bank: a concrete mouth, a dark throat, a
    trickle.  Sixteen wide in the bank, ten across inside."""
    ox, oz = OUT[side]
    face = HALF if ox + oz > 0 else -HALF
    s = 1.0 if ox + oz > 0 else -1.0

    def put(u0, u1, y0, y1, d0, d1, c, **kw):
        lo, hi = sorted((face + s * d0, face + s * d1))
        if ox:
            return bx(b, lo, hi, y0, y1, u + u0, u + u1, c, **kw)
        return bx(b, u + u0, u + u1, y0, y1, lo, hi, c, **kw)
    put(-8.0, -5.0, -26.0, top, 0.0, 16.0, "#6f8f38", studs=True)
    put(5.0, 8.0, -26.0, top, 0.0, 16.0, "#6f8f38", studs=True)
    put(-5.0, 5.0, 10.0, top, 0.0, 16.0, "#6f8f38", studs=True)
    put(-5.0, 5.0, -26.0, 0.0, 0.0, 16.0, "#4a4a48")
    put(-5.0, 5.0, 0.0, 10.0, 13.0, 16.0, "#16161a")
    # the mouth: a collar of concrete proud of the bank
    for u0, u1, y0, y1 in ((-7.0, -4.8, -1.0, 11.6), (4.8, 7.0, -1.0, 11.6), (-4.8, 4.8, 9.8, 11.6)):
        put(u0, u1, y0, y1, -1.2, 0.0, CONCRETE)
    put(-4.8, 4.8, 0.0, 0.12, -0.8, 12.8, "#3a5a5e", collide=False)
    inward = {"x-": "x+", "x+": "x-", "z-": "z+", "z+": "z-"}[side]
    for du, c in ((-5.9, JEWELS[0]), (5.9, JEWELS[0])):
        x, z = (face - s * 1.2, u + du) if ox else (u + du, face - s * 1.2)
        bolt_disc(b, x, 8.4, z, inward, c, 1.1)


def _beyond(b: Area, rng: random.Random) -> None:
    """What the hill looks out on: fields in strips, rising to a line of
    wooded hills; farms with a light on, a water tower, a grain elevator, a
    line of pylons; and the interstate along the south."""
    cuts = [-624.0, -500.0, -390.0, -296.0, -148.0, 0.0, 148.0, 296.0, 390.0, 500.0, 624.0]
    fields = ["#7c8a34", "#93843a", "#6a7a30", "#a8914a", "#7a5a3a", "#5f7434", "#8a9a40", "#b09a50"]
    woods = ["#2f4426", "#3a4f28", "#46552a"]
    for i in range(len(cuts) - 1):
        for j in range(len(cuts) - 1):
            x0, x1, z0, z1 = cuts[i], cuts[i + 1], cuts[j], cuts[j + 1]
            if x0 >= -296.0 and x1 <= 296.0 and z0 >= -296.0 and z1 <= 296.0:
                continue
            cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
            d = max(abs(cx), abs(cz)) - 296.0
            rim = i in (0, len(cuts) - 2) or j in (0, len(cuts) - 2)
            south = cz < -296.0
            y = 12.6 + d * (0.03 if south else 0.07) + (0.0 if south else _noise(cx * 0.6, cz * 0.6) * 8.0 + 3.0)
            if south and z0 >= -390.0:
                y = 12.6
            if rim:
                y += rng.choice((10.0, 16.0, 22.0)) * (0.5 if south else 1.0)
            y = max(12.6, round(y / 1.6) * 1.6)
            c = "#4a5a2e" if rim else fields[(i * 5 + j * 3) % len(fields)]
            bx(b, x0, x1, -26.0, y, z0, z1, c, material="grass")
            if south and z0 >= -390.0:
                continue
            if rim:                                     # the woods along the skyline
                n = 4 if max(x1 - x0, z1 - z0) > 120.0 else 3
                for q in range(n):
                    f = (q + 0.5) / n
                    tx = x0 + (x1 - x0) * f if j in (0, len(cuts) - 2) else cx + rng.uniform(-20.0, 20.0)
                    tz = z0 + (z1 - z0) * f if i in (0, len(cuts) - 2) else cz + rng.uniform(-20.0, 20.0)
                    h = rng.uniform(16.0, 30.0)
                    b.box([tx, y + h / 2.0 - 1.0, tz], [rng.uniform(30.0, 52.0), h, rng.uniform(30.0, 52.0)],
                          rng.choice(woods), collide=False)
                continue
            # a hedge along one edge, a few trees, now and then a farm
            if (i + j) % 2:
                bx(b, x0 + 2.0, x1 - 2.0, y, y + 4.0, z0 + 0.4, z0 + 4.4, "#38502a", collide=False)
            else:
                bx(b, x0 + 0.4, x0 + 4.4, y, y + 4.0, z0 + 5.0, z1 - 2.0, "#3f582c", collide=False)
            for q in range(rng.choice((1, 2, 2))):
                s = rng.uniform(1.8, 3.0)
                tx, tz = rng.uniform(x0 + 12.0, x1 - 12.0), rng.uniform(z0 + 12.0, z1 - 12.0)
                b.cyl([tx, y + 2.0 * s, tz], [1.4 * s, 4.0 * s, 1.4 * s], "#3a2c22", collide=False)
                b.sphere([tx, y + 6.6 * s, tz], [7.0 * s, 7.4 * s, 7.0 * s], rng.choice(woods), collide=False)
            if (i * 7 + j * 11) % 6 == 0:
                fx, fz = cx + rng.uniform(-12.0, 12.0), cz + rng.uniform(-12.0, 12.0)
                b.box([fx, y + 5.0, fz], [20.0, 10.0, 14.0], rng.choice(["#8a3a30", "#d8d0c0", "#6a7a80"]),
                      collide=False)
                b.box([fx, y + 12.0, fz], [22.0, 4.0, 10.0], "#3a3438", collide=False)
                b.cyl([fx + 16.0, y + 10.0, fz], [9.0, 20.0, 9.0], "#a8a8a4", collide=False)
                for sgn in (-1.0, 1.0):
                    b.box([fx - 4.0 * sgn, y + 5.0, fz + sgn * 7.06], [2.6, 2.6, 0.12], "#ffd27a", material="neon",
                          collide=False)
    # the water tower at Harrow, the elevator beside it, the pylons striding off
    wx, wz, wy = -430.0, 250.0, 26.0
    for dx in (-9.0, 9.0):
        for dz in (-9.0, 9.0):
            b.cyl([wx + dx, wy + 26.0, wz + dz], [1.6, 70.0, 1.6], "#8a9096", collide=False)
    b.cyl([wx, wy + 72.0, wz], [40.0, 24.0, 40.0], "#d8dce0", collide=False)
    b.cone([wx, wy + 91.0, wz], [42.0, 14.0, 42.0], "#c0463a", collide=False)
    b.box([wx + 20.2, wy + 72.0, wz], [30.0, 13.0, 0.6], "#d8dce0", r=[0.0, math.pi / 2.0, 0.0], collide=False,
          decal=sign_decal("HARROW", "#d8dce0", "#2a3a5a", 2.3))
    b.sphere([wx, wy + 98.8, wz], [3.0, 3.0, 3.0], "#ff3b2e", material="neon", collide=False)
    for k in range(3):
        b.cyl([-440.0 + k * 17.0, 42.0, 330.0], [16.0, 64.0, 16.0], "#b8b4a8", collide=False)
    b.box([-423.0, 80.0, 330.0], [40.0, 16.0, 12.0], "#a8a498", collide=False)
    for k in range(6):
        px, pz, py = -560.0 + k * 190.0, 470.0 + (k % 2) * 40.0, 24.0
        b.box([px, py + 34.0, pz], [2.6, 76.0, 2.6], "#5a5e66", collide=False)
        for q, w in ((50.0, 34.0), (61.0, 26.0)):
            b.box([px, py + q, pz], [w, 1.4, 1.4], "#5a5e66", collide=False)
    # the interstate on its embankment: two lanes each way behind a barrier
    y = 14.0
    bx(b, -623.0, 623.0, 12.6, y, -352.0, -296.0, TARMAC)
    bx(b, -296.0, 296.0, y, y + 2.6, -284.0, -282.4, CONCRETE)
    bx(b, -622.0, 622.0, y, y + 2.6, -325.0, -323.4, CONCRETE, collide=False)
    for lane in (-310.0, -338.0):
        for k in range(22):
            b.box([-600.0 + k * 57.0, y + 0.05, lane], [18.0, 0.1, 0.8], "#e8e4d8", collide=False)
    for k in range(8):
        lx = -525.0 + k * 150.0
        b.cyl([lx, y + 13.0, -324.2], [1.0, 26.0, 1.0], STEEL, collide=False)
        b.box([lx, y + 26.6, -324.2], [0.8, 0.8, 16.0], STEEL, collide=False)
        for sgn in (-1.0, 1.0):
            b.box([lx, y + 26.0, -324.2 + sgn * 7.6], [1.6, 0.5, 2.6], "#ffcf8a", material="neon", collide=False)
    # the gantry: the last exit before a great deal of nothing
    for gx, text, facing in ((-96.0, "EXIT 9  WHIRLIGIG HILL", "x-"), (120.0, "HARROW 4  NEXT WIND 61", "x+")):
        for z in (-353.0, -294.6):
            b.cyl([gx, y + 12.0, z], [1.4, 24.0, 1.4], STEEL, collide=False)
        b.box([gx, y + 23.0, -323.8], [1.2, 1.2, 60.0], STEEL, collide=False)
        dz = -310.0 if facing == "x-" else -338.0
        b.box([gx, y + 19.0, dz], [22.0, 7.0, 0.6], "#1f6a4a", collide=False, r=[0.0, TURN[facing], 0.0],
              decal=sign_decal(text, "#1f6a4a", "#f2f4f2", 3.1))
    # where Route 9 goes under the bank at either end, and why nobody drives it
    for s in (-1.0, 1.0):
        for z in (-265.4, -238.6):
            b.box([s * 279.0, 6.6, z], [3.0, 13.2, 3.2], CONCRETE)
        b.box([s * 279.0, 14.6, -252.0], [3.4, 6.6, 30.6], CONCRETE_DARK)
        b.box([s * 279.86, 6.2, -252.0], [0.3, 12.4, 23.6], "#141418")
        for k in range(3):
            b.box([s * 274.0, 1.2, -260.0 + k * 8.0], [2.6, 2.4, 6.6], "#c8ccd0")
            b.box([s * 272.6, 1.4, -260.0 + k * 8.0], [0.12, 1.0, 5.6], "#e8742a")

# ================================================================= the barn
FL = 1.4                # the barn's floor
LOFT = 13.2
CEIL = 24.0
CELLAR = -14.0          # everything under the hill is dug to this


def _barn(b: Area) -> None:
    """The round barn: sixteen sides of red board under a teal tin roof, a
    door to every quarter, the workshop on the ground, the loft round its
    well, the hoist deck over the yard and the stair down to the flywheel.
    Everybody deploys on the wind rose in the middle of the floor."""
    cx, cz = BARN
    n, a, t = 16, 37.0, 1.6
    side = 2.0 * (a + t) * math.tan(math.pi / n)
    half = side / 2.0
    red, red2, white, trim = "#b8322a", "#a82c26", "#f2ead8", "#e8dcc0"
    well = rect(cx - 24.0, cx - 16.0, cz - 24.0, cz)                    # the way down to the cellar
    # the floor: a stone foot, then boards
    plate(b, minus(disc(cx, cz, 40.0), [well]), 1.0, 1.0, "#b0a48e", studs=True)
    plate(b, minus(disc(cx, cz, 36.5), [well]), FL, 0.4, "#b0804c", studs=True)
    doors = {0: (8.0, 10.6), 4: (12.0, 12.2), 8: (8.0, 10.6), 12: (12.0, 12.2)}
    for i in range(n):
        th = i * math.tau / n
        out = a + t / 2.0
        square = i % 4 == 0
        opts = {"collide": square}
        c = red if i % 2 else red2

        def boards(u0, u1, y0, y1, colour=c):
            if u1 - u0 > 0.05 and y1 - y0 > 0.05:
                allround(slant(b, cx, cz, th, out, u0, u1, y0, y1, t, colour, decal="whirligig_boards", **opts))
        if i in doors:
            w, head = doors[i]
            boards(-half, -w / 2.0, 1.0, LOFT)
            boards(w / 2.0, half, 1.0, LOFT)
            boards(-w / 2.0, w / 2.0, head, LOFT)
            for u in (-w / 2.0 - 0.5, w / 2.0 + 0.5):
                slant(b, cx, cz, th, a + t + 0.12, u - 0.5, u + 0.5, 1.0, head + 1.0, 0.3, white)
            slant(b, cx, cz, th, a + t + 0.12, -w / 2.0, w / 2.0, head, head + 1.0, 0.32, white)
            # the leaves of the door, slid back along the wall outside
            for sgn in (-1.0, 1.0):
                u0, u1 = sorted((sgn * (w / 2.0 + 1.05), sgn * (half - 0.2)))
                if u1 - u0 > 1.0:
                    slant(b, cx, cz, th, a + t + 0.3, u0, u1, 1.4, head - 0.2, 0.34, "#8f2620", collide=True)
        else:
            win = (-2.8, 2.8, 5.0, 9.6)
            boards(-half, win[0], 1.0, LOFT)
            boards(win[1], half, 1.0, LOFT)
            boards(win[0], win[1], 1.0, win[2])
            boards(win[0], win[1], win[3], LOFT)
            _barn_window(b, cx, cz, th, out, win, t, white)
            slant_ghost(b, cx, cz, th, out, -half + 0.2, half - 0.2, 1.0, CEIL)
        # the loft's storey: a door over the yard and one to the east, quilts
        # painted on the corners, windows between
        if i == 4 or i == 0:
            w = 8.0
            boards(-half, -w / 2.0, LOFT, CEIL, red2)
            boards(w / 2.0, half, LOFT, CEIL, red2)
            boards(-w / 2.0, w / 2.0, LOFT + 8.6, CEIL, red2)
            for u in (-w / 2.0 - 0.4, w / 2.0 + 0.4):
                slant(b, cx, cz, th, a + t + 0.12, u - 0.4, u + 0.4, LOFT, LOFT + 7.2, 0.3, white)
        elif i % 4 == 2:
            boards(-half, half, LOFT, CEIL)
            slant(b, cx, cz, th, a + t + 0.14, -3.3, 3.3, LOFT + 0.2, LOFT + 6.8, 0.3, white)
            slant(b, cx, cz, th, a + t + 0.34, -3.0, 3.0, LOFT + 0.5, LOFT + 6.5, 0.12, white,
                  decal="whirligig_quilt%d" % (1 + (i // 4) % 2))
        else:
            win = (-2.4, 2.4, LOFT + 2.4, LOFT + 5.8)
            boards(-half, win[0], LOFT, CEIL)
            boards(win[1], half, LOFT, CEIL)
            boards(win[0], win[1], LOFT, win[2])
            boards(win[0], win[1], win[3], CEIL)
            _barn_window(b, cx, cz, th, out, win, t, white)
            if square:
                x, z = along(cx, cz, th, out, 0.0)
                ghost(b, x - (0.5 if i == 8 else 2.4), x + (0.5 if i == 8 else 2.4), win[2], win[3],
                      z - (2.4 if i == 8 else 0.5), z + (2.4 if i == 8 else 0.5))
        # the white corner boards and the belt round the middle
        vx, vz = along(cx, cz, th, a + t, half)
        b.box([vx, 10.6, vz], [1.1, 19.2, 1.1], white, r=[0.0, -th - math.pi / n, 0.0], collide=False)
        if i not in (0, 4):
            slant(b, cx, cz, th, a + t + 0.16, -half, half, LOFT - 0.7, LOFT - 0.05, 0.44, trim, collide=square)
    _barn_roof(b, cx, cz)
    _loft(b, cx, cz)
    _workshop(b, cx, cz, well)


def _barn_window(b, cx, cz, th, out, win, t, white) -> None:
    u0, u1, y0, y1 = win
    slant(b, cx, cz, th, out, u0, u1, y0, y1, 0.3, "#ffdc9a", material="glass", alpha=0.5)
    for a, c, ya, yb, d in ((u0 - 0.4, u1 + 0.4, y0 - 0.5, y0 + 0.06, t + 0.5), (u0 - 0.4, u1 + 0.4, y1 - 0.06, y1 + 0.5, t + 0.5),
                            (u0 - 0.4, u0 + 0.05, y0 + 0.06, y1 - 0.06, t + 0.4), (u1 - 0.05, u1 + 0.4, y0 + 0.06, y1 - 0.06, t + 0.4),
                            (-0.18, 0.18, y0, y1, t * 0.5),
                            (u0, u1, (y0 + y1) / 2.0 - 0.18, (y0 + y1) / 2.0 + 0.18, t * 0.44)):
        slant(b, cx, cz, th, out, a, c, ya, yb, d, white)


def _barn_roof(b, cx, cz) -> None:
    """A tin roof in two pitches with a cupola on it (the rooster on that is
    a rig), and what it collides as."""
    tin, tin2, rib = "#2f7f86", "#3a929a", "#8ad0d0"
    b.add("sp_taper", [cx, 26.0, cz], [84.0, 12.0, 84.0], tin, collide=False)
    b.cyl([cx, 20.05, cz], [85.0, 0.7, 85.0], "#f2ead8", collide=False)
    b.cone([cx, 38.6, cz], [73.0, 14.4, 73.0], tin2, r=[0.0, math.pi / 16.0, 0.0], collide=False)
    b.cyl([cx, 31.6, cz], [73.4, 0.6, 73.4], "#f2ead8", collide=False)
    for k in range(16):
        th = (k + 0.5) * math.tau / 16.0
        # a rib down each fold of the upper roof
        r0, y0, r1, y1 = 36.4, 31.8, 5.0, 43.9
        run = math.hypot(r0 - r1, y1 - y0)
        b.box([cx + math.cos(th) * (r0 + r1) / 2.0, (y0 + y1) / 2.0, cz + math.sin(th) * (r0 + r1) / 2.0],
              [0.7, 0.7, run], rib, collide=False,
              r=[math.atan2(y1 - y0, r0 - r1), math.pi / 2.0 - th, 0.0])
        r0, y0, r1, y1 = 42.0, 20.2, 35.4, 31.8
        run = math.hypot(r0 - r1, y1 - y0)
        b.box([cx + math.cos(th) * (r0 + r1) / 2.0, (y0 + y1) / 2.0, cz + math.sin(th) * (r0 + r1) / 2.0],
              [0.6, 0.6, run], rib, collide=False, r=[math.atan2(y1 - y0, r0 - r1), math.pi / 2.0 - th, 0.0])
    # the cupola: eight posts, a lit lantern between them, a little roof
    b.cyl([cx, 45.2, cz], [13.0, 2.4, 13.0], "#f2ead8", collide=False)
    b.cyl([cx, 49.0, cz], [8.4, 5.4, 8.4], "#ffcf7a", material="neon", collide=False)
    for k in range(8):
        th = k * math.tau / 8.0
        b.box([cx + math.cos(th) * 4.8, 49.0, cz + math.sin(th) * 4.8], [0.9, 5.6, 0.9], "#f2ead8", collide=False)
    b.cone([cx, 54.8, cz], [13.6, 6.0, 13.6], tin, collide=False)
    b.cyl([cx, 60.0, cz], [0.5, 6.0, 0.5], "#d8b04a", material="metal", collide=False)
    for y0, y1, r in ((20.3, CEIL - 0.1, 40.0), (CEIL + 0.9, 32.0, 36.0), (32.0, 38.0, 24.0), (38.0, 46.0, 10.0)):
        for area in disc(cx, cz, r, 8.0):
            ghost(b, area[0], area[1], y0, y1, area[2], area[3])
    ghost(b, cx - 6.6, cx + 6.6, 46.0, 57.6, cz - 6.6, cz + 6.6)


def _loft(b, cx, cz) -> None:
    """The loft: a ring of boards round a square well, two stairs up to it,
    a rail round the hole, hay, a bunk, half-made things under dust sheets;
    the hoist deck over the yard and the breezeway across to the house."""
    hole = rect(cx - 12.0, cx + 12.0, cz - 12.0, cz + 12.0)
    up_se = rect(cx + 16.0, cx + 24.0, cz - 22.0, cz - 4.0)
    up_nw = rect(cx - 24.0, cx - 16.0, cz + 4.0, cz + 22.0)
    gone_se = rect(up_se[0], up_se[1], cz - 15.0, up_se[3])
    gone_nw = rect(up_nw[0], up_nw[1], cz + 4.0 + 7.0, up_nw[3])
    rail = "#e8dcc0"
    floor = minus(disc(cx, cz, 36.6), [hole, gone_se, gone_nw])
    plate(b, floor, LOFT, 0.8, "#a8743e", studs=True)
    flight(b, "z", up_se[2], up_se[3], up_se[0] + 0.4, up_se[1] - 0.4, FL, LOFT, WOOD_LIGHT, fill=FL, rise=1.32)
    flight(b, "z", up_nw[2], up_nw[3], up_nw[0] + 0.4, up_nw[1] - 0.4, FL, LOFT, WOOD_LIGHT, fill=FL, rise=1.32)
    y = LOFT
    room_walls(b, rect(hole[0] - 0.5, hole[1] + 0.5, hole[2] - 0.5, hole[3] + 0.5), 0.5, y, y + 2.8, rail)
    for r in (gone_se, gone_nw):
        room_walls(b, rect(r[0] - 0.4, r[1] + 0.4, r[2] - 0.4, r[3]), 0.4, y, y + 2.8, rail, sides=("x-", "x+", "z-"))
    # the posts that carry it, up through both floors to the ceiling
    for k in range(8):
        th = (k + 0.5) * math.tau / 8.0
        px, pz = cx + math.cos(th) * 17.4, cz + math.sin(th) * 17.4
        if up_se[0] - 1.4 < px < up_se[1] + 1.4 and up_se[2] - 1.0 < pz < up_se[3] + 1.0:
            continue
        if up_nw[0] - 1.4 < px < up_nw[1] + 1.4 and up_nw[2] - 1.0 < pz < up_nw[3] + 1.0:
            continue
        b.box([px, (FL + LOFT - 0.8) / 2.0, pz], [1.6, LOFT - 0.8 - FL, 1.6], WOOD_DARK)
        b.box([px, (LOFT + CEIL) / 2.0, pz], [1.6, CEIL - LOFT, 1.6], WOOD_DARK)
    plate(b, disc(cx, cz, 37.0, 4.0), CEIL + 0.8, 0.8, "#8a5f38")
    for sx, sz in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        strip_light(b, cx + sx * 18.0, cz + sz * 25.0, CEIL, 9.0, "x", WARM)
    for x, z, ax in ((21.0, 21.0, "x"), (-4.0, 26.0, "x"), (4.0, -26.0, "x"), (30.0, 12.0, "z"), (-30.0, -12.0, "z"),
                     (-21.0, -25.0, "x")):
        strip_light(b, cx + x, cz + z, LOFT - 0.8, 8.0, ax, WARM)
    # hay to hide behind, a bunk with a quilt on it, a bench of small ones
    for x, z, w, d, h in ((-20.4, -25.4, 6.0, 5.0, 2.6), (-21.0, -25.0, 4.0, 4.0, 5.2), (14.0, -30.4, 6.0, 4.0, 2.6),
                          (19.0, 26.4, 6.0, 5.0, 2.6), (19.6, 27.0, 4.0, 3.4, 5.2), (12.0, 31.0, 7.0, 3.6, 2.6)):
        b.box([cx + x, y + h - 1.3, cz + z], [w, 2.6, d], "#e0bc58", studs=True)
    bx(b, cx - 9.0, cx + 1.0, y, y + 1.6, cz - 34.0, cz - 29.6, WOOD)
    b.box([cx - 4.0, y + 1.9, cz - 31.8], [9.6, 0.6, 4.2], "#8a2a5a", studs=True)
    b.box([cx - 8.0, y + 2.4, cz - 31.8], [1.4, 0.5, 3.2], "#f2ead8")
    bx(b, cx + 24.0, cx + 32.0, y, y + 3.2, cz + 16.0, cz + 19.0, WOOD, studs=True)
    for k, c in enumerate(("#d8362c", "#f2b632", "#2f9a9e")):
        b.cyl([cx + 25.6 + k * 2.4, y + 4.0, cz + 17.5], [0.3, 1.6, 0.3], WOOD_DARK)
        b.add("pinwheel", [cx + 25.6 + k * 2.4, y + 5.0, cz + 17.2], [2.0, 2.0, 0.2], c, r=[0.0, math.pi, 0.0],
              collide=False)
    supply_ammo(b, cx - 10.0, y, cz + 30.6, "z-")
    # the hoist deck over the yard, its beam, and the stair down to the east
    ledge = "#a8743e"
    slab(b, rect(-7.0, 7.0, -65.0, -55.0), y, 0.8, ledge, studs=True)
    slab(b, rect(-4.0, 4.0, -67.5, -65.0), y + 0.06, 0.4, ledge)
    slab(b, rect(36.5, 38.7, -108.0, -100.0), y + 0.06, 0.4, "#b98449")
    for sx in (-6.4, 6.4):
        b.box([sx, 6.2, -55.8], [1.2, 12.4, 1.2], WOOD_DARK)
    bx(b, -7.0, 7.0, y, y + 2.8, -55.4, -55.0, rail)
    bx(b, 6.6, 7.0, y, y + 2.8, -65.0, -55.4, rail)
    bx(b, -7.0, -6.6, y, y + 2.8, -56.4, -55.4, rail)
    flight(b, "x", -27.0, -7.0, -62.4, -56.4, 0.0, y, ledge, fill=0.0, rise=1.32, studs=True)
    for k in range(10):
        top = y * (k + 1) / 10.0
        bx(b, -27.0 + 2.0 * k, -25.0 + 2.0 * k, top, top + 2.8, -56.4, -56.0, rail if k % 2 else "#d8ccae")
    b.box([0.0, 22.6, -59.2], [1.4, 1.2, 14.4], WOOD_DARK)
    b.box([0.0, 21.5, -53.0], [1.0, 1.0, 1.6], STEEL_DARK, material="metal")
    # the breezeway: a plank bridge from the loft to the house's gallery
    slab(b, rect(38.7, 67.0, -107.5, -100.5), y, 0.8, "#b98449", studs=True)
    for z in (-107.5, -100.9):
        for k in range(4):
            x0 = 38.7 + 28.3 * k / 4.0
            bx(b, x0, x0 + 28.3 / 4.0, y, y + 2.8, z, z + 0.4, ("#d8362c", "#f4e8cc", "#2f9a9e", "#f2b632")[k])
    for x in (47.0, 58.0):
        for z in (-106.9, -101.1):
            b.box([x, 6.2, z], [1.2, 12.4, 1.2], WOOD_DARK)
        b.box([x, 11.7, -104.0], [1.0, 1.4, 4.6], WOOD_DARK)


def _workshop(b, cx, cz, well) -> None:
    """The ground floor: sixteen places on the wind rose, and round them the
    forge, the lathe, the paint, the drawing of the next one."""
    for r, count, turn in ((5.6, 6, 0.0), (11.8, 10, 0.31)):
        for k in range(count):
            th = turn + k * math.tau / count
            x, z = cx + math.cos(th) * r, cz + math.sin(th) * r
            deploy_pad(b, x, z, FL, "#ffb02e", 4.2)
            b.safe_spawn(x, FL + 0.6, z, math.pi / 2.0 - th)
    # down to the cellar: a rail round the hole, open at its north end
    room_walls(b, rect(well[0] - 0.4, well[1] + 0.4, well[2] - 0.4, well[3]), 0.4, FL, FL + 3.0, "#e8b83a",
               sides=("x-", "x+", "z-"))
    flight(b, "z", well[3], well[2], well[0] + 0.3, well[1] - 0.3, FL, CELLAR, "#b0a48e", fill=CELLAR - 1.0, rise=1.41)
    y = FL
    brick, iron = "#8a4632", STEEL_DARK
    # the forge: hearth, hood, chimney, the anvil on its stump (the fire: a rig)
    bx(b, cx + 17.0, cx + 25.0, y, y + 3.2, cz + 18.0, cz + 24.0, brick)
    bx(b, cx + 18.2, cx + 23.8, y + 3.2, y + 3.5, cz + 19.2, cz + 22.8, "#2a2220", collide=False)
    bx(b, cx + 17.6, cx + 24.4, y + 7.6, y + 8.8, cz + 18.6, cz + 24.0, iron, material="metal")
    bx(b, cx + 19.0, cx + 23.0, y + 8.8, LOFT - 0.8, cz + 20.0, cz + 24.0, brick)
    for sx in (17.9, 24.1):
        bx(b, cx + sx - 0.3, cx + sx + 0.3, y + 3.2, y + 7.6, cz + 23.4, cz + 24.0, iron, material="metal")
    b.cyl([cx + 13.0, y + 1.0, cz + 19.0], [2.8, 2.0, 2.8], WOOD_DARK)
    b.box([cx + 13.0, y + 2.3, cz + 19.0], [1.4, 0.6, 1.6], iron, material="metal")
    b.box([cx + 13.0, y + 2.95, cz + 19.0], [3.4, 0.7, 1.4], iron, material="metal")
    b.cyl([cx + 27.6, y + 1.5, cz + 17.6], [3.2, 3.0, 3.2], WOOD)
    b.cyl([cx + 27.6, y + 3.02, cz + 17.6], [2.7, 0.1, 2.7], "#3f7f96", collide=False)
    # the lathe and its bench (it turns: a rig), with a row of turned legs
    bx(b, cx - 15.0, cx - 7.0, y, y + 3.0, cz - 32.0, cz - 28.6, WOOD, studs=True)
    b.box([cx - 13.8, y + 3.8, cz - 30.2], [1.6, 1.6, 2.0], "#2f6a4a", material="metal")
    b.box([cx - 8.0, y + 3.6, cz - 30.2], [1.0, 1.2, 1.6], "#2f6a4a", material="metal")
    # the paint: every colour there is, in rows
    bx(b, cx - 15.0, cx - 7.0, y, y + 1.0, cz + 28.6, cz + 32.0, WOOD_DARK)
    bx(b, cx - 15.0, cx - 7.0, y + 1.0, y + 9.0, cz + 31.2, cz + 32.0, WOOD)
    hues = ("#d8362c", "#e8742a", "#f2b632", "#f4e8cc", "#3a9a4a", "#2f9a9e", "#2f6ad0", "#8a4aa8", "#e87a9a")
    for lv in range(3):
        yy = y + 3.0 + lv * 2.2
        bx(b, cx - 15.0, cx - 7.0, yy - 0.3, yy, cz + 29.4, cz + 31.2, WOOD_DARK)
        for k in range(5):
            b.cyl([cx - 14.2 + k * 1.6, yy + 0.7, cz + 30.4], [1.2, 1.4, 1.2], hues[(k + lv * 4) % 9])
    for k, (x, z, w, d) in enumerate(((-10.0, 26.4, 2.4, 1.6), (-13.4, 25.0, 1.4, 2.0), (-8.0, 24.0, 1.6, 1.2),
                                      (8.6, 25.6, 2.0, 1.4), (12.0, 27.0, 1.2, 1.8), (-11.0, -26.4, 1.8, 1.4))):
        spill(b, cx + x, y, cz + z, w, d, hues[k * 2 % 9])
    # on the trestles: the next one, half painted
    for x in (8.4, 13.6):
        b.box([cx + x, y + 1.4, cz + 30.0], [0.8, 2.8, 3.4], WOOD_DARK)
    b.box([cx + 11.0, y + 3.1, cz + 30.0], [8.4, 0.6, 3.0], WOOD_LIGHT)
    b.box([cx + 10.4, y + 4.0, cz + 30.0], [4.0, 1.2, 1.8], "#d8362c")
    b.box([cx + 13.4, y + 4.0, cz + 30.0], [1.6, 1.4, 1.6], "#d8b48a")
    b.box([cx + 7.8, y + 3.7, cz + 30.0], [1.2, 0.6, 1.6], "#2f6ad0")
    # the drawing board: the Great Louella, sheet one of one
    bx(b, cx + 7.4, cx + 14.6, y, y + 2.8, cz - 32.0, cz - 29.4, WOOD_DARK)
    panel(b, cx + 11.0, y + 6.0, cz - 32.3, 7.2, 5.4, "z+", "#2a4a86", "whirligig_plan", d=0.3, collide=True)
    for sx in (7.7, 14.3):
        bx(b, cx + sx - 0.3, cx + sx + 0.3, y + 2.8, y + 8.8, cz - 32.9, cz - 32.3, WOOD_DARK)
    # lumber on the east side, blades and drums on the west: no dead corners
    for lv, c in enumerate(("#c89a5a", "#b8864a", "#d8aa6a", "#a8743e", "#c89a5a")):
        bx(b, cx + 27.0, cx + 32.4, y + lv * 1.5, y + 1.5 + lv * 1.5, cz - 16.4 + lv * 0.5, cz - 6.0 - lv * 0.7, c, studs=True)
    bx(b, cx - 32.4, cx - 27.0, y, y + 6.6, cz - 16.4, cz - 6.0, "#7a5335", studs=True)
    for k in range(5):
        b.box([cx - 26.8, y + 3.4, cz - 15.4 + k * 2.1], [0.3, 5.8, 1.5], hues[(k * 2) % 9])
    for k, (x, z) in enumerate(((-28.0, 9.0), (-31.0, 12.0), (-28.2, 14.0))):
        b.cyl([cx + x, y + 1.8, cz + z], [3.0, 3.6, 3.0], ("#2f6ad0", "#d8362c", "#3a9a4a")[k], material="metal")
    # a frieze of spare propellers round the wall, under the loft
    for i in range(16):
        if i % 4 == 0:
            continue
        th = i * math.tau / 16.0
        x, z = along(cx, cz, th, 36.6, 0.0)
        b.add("prop", [x, 11.2, z], [6.0, 1.8, 0.3], hues[i * 2 % 9], r=[0.0, -math.pi / 2.0 - th, 0.0], collide=False)
        x, z = along(cx, cz, th, 36.5, 0.0)
        b.cyl([x, 11.2, z], [0.8, 0.5, 0.8], "#e8c83a", material="metal", r=[math.pi / 2.0, -math.pi / 2.0 - th, 0.0], collide=False)
    supply_ammo(b, cx + 27.4, y, cz + 11.6, "x-")
    supply_med(b, cx - 27.6, y, cz + 4.6, "x+")
    # over the north door, inside, where you see it going out
    wall_sign(b, cx, 11.8 + 0.0, cz + 35.6, 11.0, 1.0, sign_decal("IF IT TURNS LEAVE IT", "#f2b632", "#26221e", 11.0), "z-",
              "#f2b632")

# ============================================================ under the hill
DEEP = CELLAR                                    # the floor of everything down there
FOOTWAY = rect(-8.0, 8.0, -72.0, 56.0)           # the drive shaft tunnel
HEART = rect(-28.0, 28.0, 56.0, 112.0)
HEART_TOP = 22.0
WELL = rect(-16.0, 16.0, 68.0, 100.0)            # the stair and the shaft, up to the summit
DRIFT = rect(-172.0, -28.0, 76.0, 92.0)          # the belt way, out to the scrap valley
HEADS = rect(8.0, 20.0, 112.0, 184.0)            # the hall of spare heads, climbing north
ROOTS = rect(44.0, 76.0, -52.0, -24.0)           # the Pikes' root cellar
BAYS = (rect(-20.0, -8.0, -24.0, -8.0), rect(8.0, 20.0, -8.0, 8.0), rect(-20.0, -8.0, 16.0, 32.0))
SUMMIT = 40.0
ENGINE = rect(-22.0, 22.0, 62.0, 106.0)
ENGINE_Y = 40.4
DECK_Y = 52.4


def _heads_floor(z: float) -> float:
    """The hall of heads climbs a step every four units, out onto the
    animals' terrace."""
    return round(DEEP + (TOPS[2] - DEEP) * min(1.0, max(0.0, (z - 112.0) / 72.0)), 3)


def _under(land: Land) -> None:
    """The hollows: the cellar under the barn and the flywheel's pit, the
    drive shaft tunnel and its bays, the heart of the hill and the well up
    to the summit, the belt way west, the hall of heads north, the root
    cellar and the steps down to it."""
    land.dig(rect(-32.0, 32.0, -136.0, -72.0), DEEP - 1.0, -1.0)
    land.dig(rect(0.0, 24.0, -108.0, -100.0), DEEP - 7.0, DEEP - 1.0)
    land.dig(rect(-24.0, -16.0, -128.0, -104.0), -1.0, 0.0)
    land.dig(rect(-8.0, 8.0, -72.0, -44.0), DEEP - 1.0, -1.0)
    land.dig(rect(-8.0, 8.0, -44.0, 56.0), DEEP - 1.0, 3.0)
    for r in BAYS:
        land.dig(r, DEEP - 1.0, -1.0)
    land.dig(HEART, DEEP - 1.0, HEART_TOP + 1.0)
    land.dig(WELL, HEART_TOP + 1.0, SUMMIT)
    land.dig(DRIFT, DEEP - 1.0, -1.0)
    land.dig(rect(-180.0, -172.0, 76.0, 92.0), VALLEY_Y - 1.0, -1.0)
    land.put(rect(-188.0, -180.0, 76.0, 92.0), VALLEY_Y, "valley")
    for k in range(15):
        z0 = 112.0 + 4.0 * k
        land.dig(rect(HEADS[0], HEADS[1], z0, z0 + 4.0), DEEP - 1.0, min(_heads_floor(z0 + 4.0) + 12.0, 15.4))
    land.put(rect(HEADS[0], HEADS[1], 172.0, 184.0), DEEP - 1.0, "stair")
    land.put(rect(HEADS[0] - 4.0, HEADS[1] + 4.0, 184.0, 192.0), TOPS[2], "stair")
    land.dig(ROOTS, DEEP - 1.0, -2.0)
    land.dig(rect(8.0, 44.0, -44.0, -32.0), DEEP - 1.0, -2.0)
    land.dig(rect(64.0, 72.0, -60.0, -52.0), DEEP - 1.0, -2.0)
    land.put(rect(64.0, 72.0, -76.0, -60.0), DEEP - 1.0, "dirt")


def lined(b: Area, r: Rect, y0: float, y1: float, wall_c: str, floor_c: str, ceil_c: str,
          doors: Optional[Dict[str, Sequence[Tuple[float, float, float]]]] = None, t: float = 1.0,
          floor_holes: Sequence[Rect] = (), ceil_holes: Sequence[Rect] = (), sides=("x-", "x+", "z-", "z+")) -> None:
    """A dug room made good: a floor, four walls and a ceiling inside the
    hollow ``r``."""
    if floor_c:
        plate(b, minus([r], floor_holes), y0, 1.0, floor_c, studs=True)
    if ceil_c:
        plate(b, minus([r], ceil_holes), y1 + 1.0, 1.0, ceil_c)
    room_walls(b, r, t, y0, y1, wall_c, doors=doors, sides=sides)


def clad(b: Area, facing: str, at: float, lo: float, hi: float, y0: float, y1: float, c: str,
         decals: Sequence[str], step: float = 8.0, d: float = 0.2, gaps: Sequence[Tuple[float, float]] = ()) -> None:
    """A wall's face dressed in panels: ``at`` the plane it stands on."""
    n = max(1, int(round((hi - lo) / step)))
    for k in range(n):
        a, e = lo + (hi - lo) * k / n, lo + (hi - lo) * (k + 1) / n
        if any(a < g1 - 0.01 and e > g0 + 0.01 for g0, g1 in gaps):
            continue
        m = (a + e) / 2.0
        x, z = (at, m) if facing[0] == "x" else (m, at)
        panel(b, x, (y0 + y1) / 2.0, z, e - a, y1 - y0, facing, c, decals[k % len(decals)], d=d, collide=True)


def cage_lamp(b: Area, x: float, y: float, z: float, facing: str, c: str = "#ffd890") -> None:
    """A bulkhead lamp in its cage on a wall."""
    ox, oz = OUT[facing]
    b.box([x + ox * 0.3, y, z + oz * 0.3], [1.6 if oz else 0.6, 1.9, 1.6 if ox else 0.6], STEEL_DARK, collide=False)
    b.box([x + ox * 0.7, y, z + oz * 0.7], [1.1 if oz else 0.4, 1.4, 1.1 if ox else 0.4], c, material="neon",
          collide=False)


def _cellar(b: Area) -> None:
    """Under the barn: the flywheel turning in its pit, the governor, the
    bench of a man who fixed things, the way north."""
    r = rect(-32.0, 32.0, -136.0, -72.0)
    pit = rect(0.0, 24.0, -108.0, -100.0)
    lined(b, r, DEEP, -2.0, "#a08c74", "#8f8a82", "#6e4e34", doors={"z+": [(-7.0, 7.0, -3.0)]},
          floor_holes=[pit], ceil_holes=[rect(-24.0, -16.0, -128.0, -104.0)])
    lined(b, pit, DEEP - 6.0, DEEP - 1.0, "#5a5652", "#4a4a48", "")
    room_walls(b, rect(pit[0] - 0.5, pit[1] + 0.5, pit[2] - 0.5, pit[3] + 0.5), 0.5, DEEP, DEEP + 3.2, "#e8b83a",
               material="metal")
    # the stair's own cheeks down through the ceiling
    for x0, x1 in ((-24.0, -23.7), (-16.3, -16.0)):
        bx(b, x0, x1, -2.0, 1.0, -128.0, -104.0, "#a08c74")
    bx(b, -23.7, -16.3, -2.0, 1.0, -128.0, -127.7, "#a08c74")
    for px in (-9.0, 28.0):
        for pz in (-122.0, -92.0):
            b.box([px, (DEEP - 2.0) / 2.0, pz], [3.0, 12.0, 3.0], "#8c7a66")
            b.box([px, DEEP + 0.5, pz], [4.0, 1.0, 4.0], "#a89880")
            b.box([px, -2.5, pz], [4.2, 1.0, 4.2], "#6e4e34")
    for facing, at, lo, hi in (("x+", -31.0, -135.0, -73.0), ("x-", 31.0, -135.0, -73.0),
                               ("z+", -135.0, -31.0, 31.0)):
        clad(b, facing, at, lo, hi, DEEP, -2.0, "#a8957c", ("whirligig_stones", "whirligig_stones2"), 7.75)
    for z in (-126.0, -110.0, -94.0, -78.0):
        cage_lamp(b, -30.8, -5.0, z, "x+")
        cage_lamp(b, 30.8, -5.0, z, "x-")
    # the bench, with a vice, and shelves of tins above it
    bx(b, -31.0, -27.4, DEEP, DEEP + 3.2, -100.0, -80.0, WOOD, studs=True)
    b.box([-28.4, DEEP + 3.8, -96.0], [1.4, 1.2, 1.4], "#3a5a8a", material="metal")
    for q, c in enumerate(("#c4322a", "#ffb02e", "#2f7f86", "#f2ead8", "#8a2a5a", "#3aa4ff", "#2ee07e", "#c4322a")):
        b.cyl([-29.8, DEEP + 7.0, -99.0 + q * 2.4], [1.5, 1.8, 1.5], c)
    bx(b, -30.8, -28.6, DEEP + 5.7, DEEP + 6.1, -100.0, -80.0, WOOD_DARK)
    # sacks of bolts, a stack of flywheels that did not make it
    for q in range(3):
        b.box([27.0, DEEP + 1.0 + q * 2.0, -132.0], [5.0 - q, 2.0, 4.0], "#b09468", studs=True)
    for q in range(4):
        b.cyl([18.0, DEEP + 0.5 + q, -131.0], [8.0 - q * 0.8, 1.0, 8.0 - q * 0.8], "#5a5e66", material="metal")
    supply_med(b, 6.0, DEEP, -133.6, "z+")
    wall_sign(b, 0.0, DEEP + 9.6, -73.0 - 0.36, 13.0, 1.9, sign_decal("MIND THE BELTS  O.P.", "#ffb02e", "#26221e", 6.8),
              "z-", "#ffb02e")


def _shaft_tunnel(b: Area) -> None:
    """The drive shaft tunnel: a hundred and twenty eight units dead straight
    into the hill, the line shaft turning overhead (a rig) from hanger to
    hanger, jewels down both walls and a machine bay either side."""
    whites, plank = "#e4d8c0", "#7a5638"
    for z0, z1, top in ((-72.0, -44.0, -2.0), (-44.0, 56.0, 2.0)):
        gaps = {"x-": [], "x+": []}
        for bay in BAYS:
            gaps["x-" if bay[0] < 0 else "x+"].append((bay[2] + 1.0, bay[3] - 1.0, -3.0))
        if z0 == -44.0:
            gaps["x+"].append((-43.0, -33.0, -4.0))
        plate(b, [rect(-8.0, 8.0, z0, z1)], DEEP, 1.0, "#8f8a82", studs=True)
        plate(b, [rect(-8.0, 8.0, z0, z1)], top + 1.0, 1.0, plank)
        for side in ("x-", "x+"):
            wall(b, "z", -7.5 if side == "x-" else 7.5, 1.0, z0, z1, DEEP, top, whites, gaps=gaps[side])
    # the step in the ceiling where the hill begins
    wall(b, "x", -44.0 + 0.5, 1.0, -7.0, 7.0, -2.0, 2.0, whites)
    # timber sets, hangers for the shaft, lamps
    for k in range(13):
        z = -66.0 + 10.0 * k
        top = -2.0 if z < -44.0 else 2.0
        inbay = [("x-" if q[0] < 0 else "x+") for q in BAYS if q[2] < z < q[3]] + (["x+"] if -44.0 < z < -32.0 else [])
        for side, sx in (("x-", -6.6), ("x+", 6.6)):
            if side not in inbay:
                b.box([sx, (DEEP + top - 0.9) / 2.0, z], [0.8, top - 0.9 - DEEP, 1.0], WOOD_DARK)
        b.box([0.0, top - 0.45, z], [14.0, 0.9, 1.0], WOOD_DARK)
        b.box([-3.0, (top - 0.9 + SHAFT_Y + 0.9) / 2.0, z], [0.5, top - 0.9 - SHAFT_Y - 0.9, 0.5], STEEL_DARK,
              collide=False)
        b.box([-3.0, SHAFT_Y, z], [1.7, 1.8, 1.3], STEEL_DARK, material="metal", collide=False)
        if k % 2 == 0 and z < 50.0:
            strip_light(b, 3.4, z + 5.0, -2.0 if z + 5.0 < -44.0 else 2.0, 5.0, "z", "#ffe2b0", width=1.2)
    # jewels at the height of your eyes, red up one side, amber down the other
    for k in range(31):
        z = -70.0 + 4.0 * k
        for side, sx, c in (("x-", -7.0, JEWELS[0]), ("x+", 7.0, JEWELS[1])):
            if any(("x-" if q[0] < 0 else "x+") == side and q[2] < z < q[3] for q in BAYS) or \
                    (side == "x+" and -44.0 < z < -32.0):
                continue
            bolt_disc(b, sx, DEEP + 5.2, z, "x+" if sx < 0 else "x-", c if k % 5 else JEWELS[2], 0.8)
    # the bays: a pit prop's worth of room beside each
    for q, bay in enumerate(BAYS):
        west = bay[0] < 0
        out = "x+" if west else "x-"
        lined(b, bay, DEEP, -2.0, "#a08c74", "#8f8a82", plank, sides=("x-" if west else "x+", "z-", "z+"))
        back = bay[0] + 1.0 if west else bay[1] - 1.0
        clad(b, out, back, bay[2] + 1.0, bay[3] - 1.0, DEEP, -2.0, "#a8957c",
             ("whirligig_stones", "whirligig_stones2"), 7.0)
        mx = (bay[0] + bay[1]) / 2.0
        strip_light(b, mx, (bay[2] + bay[3]) / 2.0, -2.0, 9.0, "z", ("#ffb870", "#9affd0", "#ff9ac0")[q])
        bx(b, back - (0.0 if west else 3.4), back + (3.4 if west else 0.0), DEEP, DEEP + 3.0, bay[2] + 1.0,
           bay[2] + 7.0, WOOD, studs=True)
    supply_ammo(b, 16.0, DEEP, 4.4, "z-")
    supply_ammo(b, -14.0, DEEP, 28.6, "z-")
    barrel_spot(b, -15.6, DEEP, -11.0)


SHAFT_Y = -4.6


def _roots(b: Area) -> None:
    """The root cellar: forty years of preserves lit from behind, and the
    way through to the tunnel."""
    lined(b, ROOTS, DEEP, -3.0, "#8c7458", "#7a6248", "#5f4430",
          doors={"x-": [(-43.0, -33.0, -4.0)], "z-": [(65.0, 71.0, -4.0)]})
    lined(b, rect(8.0, 44.0, -44.0, -32.0), DEEP, -3.0, "#8c7458", "#7a6248", "#5f4430", sides=("z-", "z+"))
    for k in range(4):
        x = 14.0 + k * 8.6
        for z in (-42.6, -33.4):
            b.box([x, (DEEP - 3.9) / 2.0, z], [0.8, -3.9 - DEEP, 0.8], WOOD_DARK)
        b.box([x, -3.45, -38.0], [0.8, 0.9, 10.0], WOOD_DARK)
        cage_lamp(b, x + 4.2, -6.0, -43.0, "z+")
    # shelves of jars along the north and east walls: every colour of supper
    jars = ("#d8462e", "#e89a2a", "#7ab03a", "#8a2a5a", "#e8c84a", "#c8642a")
    for level in range(4):
        y = DEEP + 1.4 + level * 2.3
        bx(b, 46.0, 74.0, y - 0.3, y, -27.6, -25.2, WOOD_DARK)
        for k in range(13):
            c = jars[(k * 3 + level * 5) % 6]
            b.cyl([47.4 + k * 2.1, y + 0.75, -26.4], [1.3, 1.5, 1.3], c, material="neon" if (k + level) % 3 == 0 else "glass",
                  collide=False)
    for x in (46.0, 60.0, 74.0):
        bx(b, x - 0.3, x + 0.3, DEEP, DEEP + 10.0, -27.8, -25.0, WOOD_DARK)
    ghost(b, 46.0, 74.0, DEEP, DEEP + 9.6, -27.6, -25.0)
    # potato bins, a hanging lamp, the med cabinet by the steps
    for k, c in enumerate(("#a8824e", "#c86a3a", "#7a9a4a")):
        bx(b, 72.0, 75.0, DEEP, DEEP + 2.6, -47.0 + k * 5.6, -42.4 + k * 5.6, WOOD)
        b.box([73.5, DEEP + 2.8, -44.7 + k * 5.6], [2.4, 0.6, 4.0], c, studs=True)
    strip_light(b, 58.0, -38.0, -3.0, 10.0, "x", "#ffc070")
    supply_med(b, 52.0, DEEP, -49.6, "z+")
    # the steps, down through the yard between two cellar doors
    flight(b, "z", -76.0, -52.0, 65.0, 71.0, 0.0, DEEP, "#a89880", fill=DEEP - 1.0, rise=1.4)
    for x0, x1 in ((64.0, 65.0), (71.0, 72.0)):
        bx(b, x0, x1, DEEP - 1.0, 0.0, -76.0, -60.0, "#8c7458")
        bx(b, x0, x1, DEEP - 1.0, -3.0, -60.0, -52.0, "#8c7458")
        bx(b, x0 - 0.4, x1 + 0.4, 0.0, 2.2, -76.0, -59.4, "#b0a48e")
    bx(b, 65.0, 71.0, -3.0, -2.0, -59.9, -59.0, "#8c7458")
    bx(b, 63.6, 72.4, 0.0, 2.2, -59.4, -58.2, "#b0a48e")
    for sgn, x in ((-1.0, 62.4), (1.0, 73.6)):           # the doors, thrown open
        b.box([x, 2.6, -68.0], [0.5, 7.4, 13.0], "#2f7f86", r=[0.0, 0.0, sgn * -0.5], collide=False)


def _heart(b: Area) -> None:
    """The heart of the hill: a hall thirty six high with the great shaft
    standing up the middle of it, wheels and belts on every wall, and a
    stair going round and round the shaft to the summit."""
    stone, stone2 = "#8c8494", "#7e7688"
    lined(b, HEART, DEEP, HEART_TOP, stone, "#8f8a92", "#5a4a5a",
          doors={"z-": [(-7.0, 7.0, -3.0)], "x-": [(77.0, 91.0, -3.0)], "z+": [(9.0, 19.0, -3.0)]},
          ceil_holes=[WELL])
    for facing, at, lo, hi in (("x+", -27.0, 57.0, 111.0), ("x-", 27.0, 57.0, 111.0), ("z+", 57.0, -27.0, 27.0),
                               ("z-", 111.0, -27.0, 27.0)):
        for y0, y1 in ((-2.9, 5.4), (5.4, 13.7), (13.7, 22.0)):
            clad(b, facing, at, lo, hi, y0, y1, stone2 if y0 > 0 else stone, ("whirligig_stones", "whirligig_stones2"), 9.0)
        # a ring beam round the hall, and jewels along it
        for y in (-3.2, 13.2):
            if facing[0] == "x":
                bx(b, min(at, at + OUT[facing][0] * 1.0), max(at, at + OUT[facing][0] * 1.0), y, y + 0.9, lo, hi, WOOD_DARK)
            else:
                bx(b, lo + 1.0, hi - 1.0, y, y + 0.9, min(at, at + OUT[facing][1] * 1.0), max(at, at + OUT[facing][1] * 1.0),
                   WOOD_DARK)
            for k in range(9):
                u = lo + (hi - lo) * (k + 0.5) / 9.0
                x, z = (at + OUT[facing][0], u) if facing[0] == "x" else (u, at + OUT[facing][1])
                bolt_disc(b, x, y + 0.45, z, facing, JEWELS[(k + int(y > 0) * 2) % 5], 0.7)
    # the well through the rock, lined with boards, lamps up it
    room_walls(b, WELL, 1.0, HEART_TOP, SUMMIT, "#6e5a6a")
    for k in range(4):
        y = 25.0 + k * 4.0
        for facing, x, z in (("x+", -15.0, 84.0), ("x-", 15.0, 84.0), ("z+", 0.0, 69.0), ("z-", 0.0, 99.0)):
            if (k + (facing[0] == "x")) % 2:
                panel(b, x, y, z, 2.0, 1.2, facing, "#ffc890", d=0.08, material="neon")
    for x in (-21.0, 21.0):
        for z in (63.0, 105.0):
            b.box([x, HEART_TOP - 0.15, z], [6.0, 0.5, 6.0], "#ffe0b0", material="neon", collide=False)
    # the pads the great wheels' bearings stand on
    for x, z in ((24.6, 72.0), (24.6, 96.0), (-24.6, 66.0), (-8.0, 108.6)):
        b.box([x, DEEP + 1.0, z], [4.0, 2.0, 4.0], STEEL_DARK, material="metal")
    supply_ammo(b, -20.0, DEEP, 107.0, "z-")
    supply_med(b, 21.0, DEEP, 59.0, "z+")
    barrel_spot(b, 20.0, DEEP, 84.0)
    _spiral(b)


def _spiral(b: Area) -> None:
    """The stair round the shaft: twelve flights, seven and a half wide, from
    the floor of the heart to the Great Louella's deck."""
    cx, cz, o, i = 0.0, 84.0, 15.0, 7.5
    rise = (ENGINE_Y - DEEP) / 10.0
    plank, rail = "#a8743e", "#e8b83a"
    y = DEEP
    for f in range(12):
        side = f % 4                                   # s going east, e north, n west, w south
        up = rise if f < 10 else (DECK_Y - ENGINE_Y) / 2.0
        n = 4 if f < 10 else 5
        for k in range(n):
            a, c = -i + 2 * i * k / n, -i + 2 * i * (k + 1) / n
            top = y + up * (k + 1) / n
            low = max(DEEP, top - 2.1)
            r = {0: rect(cx + a, cx + c, cz - o, cz - i), 1: rect(cx + i, cx + o, cz + a, cz + c),
                 2: rect(cx - c, cx - a, cz + i, cz + o), 3: rect(cx - o, cx - i, cz - c, cz - a)}[side]
            bx(b, r[0], r[1], low, top, r[2], r[3], plank if k % 2 else "#b98449", studs=True)
            # the rail along the shaft's side, and along the hall's where there is one
            for inner in (True, False):
                if not inner and y + up > HEART_TOP + 1.0 and f < 10:
                    continue
                if not inner and f >= 10:
                    continue
                e = (i + 0.25) if inner else (o - 0.25)
                g = {0: rect(r[0], r[1], cz - e - 0.25, cz - e + 0.25), 1: rect(cx + e - 0.25, cx + e + 0.25, r[2], r[3]),
                     2: rect(r[0], r[1], cz + e - 0.25, cz + e + 0.25), 3: rect(cx - e - 0.25, cx - e + 0.25, r[2], r[3])}[side]
                bx(b, g[0], g[1], top, top + 2.8, g[2], g[3], rail if (k + f) % 2 else "#d8a52e")
        y += up
        if f == 11:
            break
        # the landing in the corner
        lx, lz = {0: (1, -1), 1: (1, 1), 2: (-1, 1), 3: (-1, -1)}[side]
        r = rect(cx + lx * i, cx + lx * o, cz + lz * i, cz + lz * o)
        if f != 9:
            bx(b, r[0], r[1], y - 1.2, y, r[2], r[3], "#8f6236", studs=True)
        if y < HEART_TOP:
            # open on the hall's side but for a rail
            zz, xx = (r[2], r[2] + 0.5) if lz < 0 else (r[3] - 0.5, r[3]), (r[0], r[0] + 0.5) if lx < 0 else (r[1] - 0.5, r[1])
            bx(b, r[0], r[1], y, y + 2.8, zz[0], zz[1], rail)
            bx(b, xx[0], xx[1], y, y + 2.8, r[2] + (0.5 if lz < 0 else 0.0), r[3] - (0.0 if lz < 0 else 0.5), rail)
        # a jewel lamp on the newel
        b.box([cx + lx * (i + 0.2), y + 3.3, cz + lz * (i + 0.2)], [0.9, 1.0, 0.9], JEWELS[f % 5], material="neon",
              collide=False)
    for lx in (-1, 1):
        for lz in (-1, 1):
            b.box([cx + lx * (i + 0.2), (DEEP + DECK_Y - 1.0) / 2.0, cz + lz * (i + 0.2)], [0.8, DECK_Y - 1.0 - DEEP, 0.8],
                  WOOD_DARK)
            b.box([cx + lx * (o + 0.5), (DEEP + HEART_TOP) / 2.0, cz + lz * (o + 0.5)], [1.0, HEART_TOP - DEEP, 1.0],
                  WOOD_DARK)
    # the great shaft itself, from its thrust block to the deck (its collars
    # and bevel wheels turn: a rig)
    b.cyl([cx, (DEEP + DECK_Y) / 2.0, cz], [3.0, DECK_Y - DEEP - 1.0, 3.0], "#9aa0a8", material="metal")
    b.box([cx, DEEP + 1.0, cz], [7.0, 2.0, 7.0], STEEL_DARK, material="metal")


def _drift(b: Area) -> None:
    """The belt way: the long flat belt that fed the hill its scrap, out of
    the valley and down to the heart, and the walk beside it."""
    wood, earth = "#6e4e34", "#8a6a50"
    lined(b, DRIFT, DEEP, -2.0, earth, "#7c7468", wood, sides=("z-", "z+"))
    flight(b, "x", -172.0, -164.0, 77.0, 91.0, VALLEY_Y, DEEP, "#a89880", fill=DEEP - 0.5, rise=1.11)
    lined(b, rect(-180.0, -172.0, 76.0, 92.0), VALLEY_Y, -2.0, earth, "#7c7468", wood, sides=("z-", "z+"))
    for k in range(12):
        x = -166.0 + 12.0 * k
        for z in (77.4, 90.6):
            b.box([x, (DEEP - 2.9) / 2.0, z], [1.0, -2.9 - DEEP, 0.8], WOOD_DARK)
        b.box([x, -2.45, 84.0], [1.0, 0.9, 14.0], WOOD_DARK)
        if k % 2:
            strip_light(b, x + 6.0, 81.0, -2.0, 8.0, "x", "#ffd8a0", width=1.2)
        bolt_disc(b, x + 6.0, DEEP + 5.4, 77.0, "z+", JEWELS[3], 0.8)
        bolt_disc(b, x + 3.0, DEEP + 5.4, 77.0, "z+", JEWELS[2], 0.8)
    # the belt's bed along the north wall (the belt and what rides it: a rig)
    bx(b, -160.0, -34.0, DEEP, DEEP + 2.2, 87.4, 90.2, "#5a5048", studs=True)
    for k in range(7):
        b.box([-156.0 + k * 20.0, DEEP + 1.6, 87.1], [1.2, 3.2, 0.6], STEEL_DARK)
    # the valley mouth
    for z in (76.6, 91.4):
        b.box([-180.6, (VALLEY_Y - 0.6) / 2.0, z], [2.4, -VALLEY_Y - 0.6, 2.6], "#b0a48e")
    b.box([-180.6, -0.87, 84.0], [2.6, 1.86, 17.0], "#b0a48e")
    wall_sign(b, -182.2, -1.1, 84.0, 12.0, 1.8, sign_decal("GOOD SCRAP ONLY", "#f2ead8", "#8a2a1a", 6.6), "x-", "#f2ead8")
    barrel_spot(b, -108.0, DEEP, 80.0)


def _heads(b: Area) -> None:
    """The hall of spare heads: a stair-gallery up to the animals' terrace,
    lined with everybody Orrin had a head left over from.  They turn to
    look (a rig)."""
    x0, x1 = HEADS[0], HEADS[1]
    wall_c, plank = "#7a4a5a", "#b98449"
    for k in range(18):
        z0 = 112.0 + 4.0 * k
        y = _heads_floor(z0 + 4.0)
        bx(b, x0, x1, DEEP - 1.0, y, z0, z0 + 4.0, plank if k % 2 else "#a8743e", studs=True)
        if k < 15:
            top = min(y + 12.0, 15.4)
            bx(b, x0 + 0.6, x1 - 0.6, top - 1.0, top, z0, z0 + 4.0, "#4a3038")
        else:
            top = TOPS[3]
        for a, c in ((x0, x0 + 0.6), (x1 - 0.6, x1)):
            bx(b, a, c, y, top, z0, z0 + 4.0, wall_c if k % 2 else "#6e4250")
        if k < 15 and k % 3 == 1:
            b.box([(x0 + x1) / 2.0, top - 1.15, z0 + 2.0], [5.0, 0.5, 1.2], "#ffd0a0", material="neon", collide=False)
        # a shelf either side, and somebody's hat on the end of it now and then
        if 0 < k < 15:
            for a, c in ((x0 + 0.6, x0 + 2.0), (x1 - 2.0, x1 - 0.6)):
                bx(b, a, c, y + 3.4, y + 3.8, z0, z0 + 4.0, WOOD_DARK)
    # a kerb round the open end of it on the terrace above
    for a, c in ((x0 - 0.6, x0), (x1, x1 + 0.6)):
        bx(b, a, c, TOPS[3], TOPS[3] + 2.8, 172.0, 184.4, COPING)
    bx(b, x0 - 0.6, x1 + 0.6, TOPS[3], TOPS[3] + 2.8, 171.2, 172.0, COPING)
    bx(b, x0, x1, 15.4, TOPS[3], 171.4, 172.0, wall_c)
    b.box([22.0, TOPS[2] + 3.0, 187.0], [0.7, 6.0, 0.7], WOOD_DARK)
    wall_sign(b, 22.0, TOPS[2] + 6.8, 187.0, 8.0, 1.8, sign_decal("HEADS", "#7a4a5a", "#ffd0a0", 4.4), "z+", "#7a4a5a")


# ============================================================== the summit
def _engine_house(b: Area) -> None:
    """The engine house on the summit, painted like a carousel, and the
    Great Louella's deck on its roof: two stairs up the outside, and the
    stair from the heart up through the floor."""
    x0, x1, z0, z1 = ENGINE
    cx, cz, cut = 0.0, 84.0, 8.0
    y0, y1 = SUMMIT, DECK_Y - 1.0
    red, cream, teal, gold = "#c4322a", "#f4e8cc", "#2f8f96", "#e8b83a"
    # the floor, round the well
    plate(b, minus([rect(x0 + 1.6, x1 - 1.6, z0 + 1.6, z1 - 1.6)], [rect(-15.0, 15.0, 69.0, 99.0)]), ENGINE_Y, 0.4,
          "#b98449", studs=True)
    plate(b, [rect(-15.0, 15.0, 98.9, 99.0)], ENGINE_Y, 0.4, "#b98449")
    # the NE corner of the well is the stair's own landing; a rail elsewhere
    bx(b, 7.5, 15.0, ENGINE_Y - 1.2, ENGINE_Y, 91.5, 99.0, "#8f6236", studs=True)
    for r in (rect(-15.4, 15.4, 68.6, 69.0), rect(-15.4, -15.0, 69.0, 99.0), rect(15.0, 15.4, 69.0, 91.5),
              rect(-15.4, 7.5, 99.0, 99.4)):
        bx(b, r[0], r[1], ENGINE_Y, ENGINE_Y + 2.8, r[2], r[3], gold)
    # walls: striped boards, a door south and north, the corners cut off
    t = 1.6
    for side, lo, hi, at in (("z-", x0 + cut, x1 - cut, z0 + t / 2.0), ("z+", x0 + cut, x1 - cut, z1 - t / 2.0),
                             ("x-", z0 + cut, z1 - cut, x0 + t / 2.0), ("x+", z0 + cut, z1 - cut, x1 - t / 2.0)):
        n = 7
        for k in range(n):
            a, c = lo + (hi - lo) * k / n, lo + (hi - lo) * (k + 1) / n
            door = side[0] == "z" and k in (2, 3, 4)
            ya = y0 + 10.0 if door else y0
            colour = red if k % 2 else cream
            if side[0] == "z":
                bx(b, a, c, ya, y1, at - t / 2.0, at + t / 2.0, colour)
            elif k in (1, 5):
                bx(b, at - t / 2.0, at + t / 2.0, y0, y0 + 4.0, a, c, colour)
                bx(b, at - t / 2.0, at + t / 2.0, y0 + 8.0, y1, a, c, colour)
                bx(b, at - 0.2, at + 0.2, y0 + 4.0, y0 + 8.0, a, c, "#ffdc9a", material="glass", alpha=0.5)
            else:
                bx(b, at - t / 2.0, at + t / 2.0, y0, y1, a, c, colour)
    reach = (cut * math.sqrt(2.0)) / 2.0
    for k, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        th = math.atan2(sz, sx)
        mx, mz = (x1 - cut / 2.0) * sx, cz + (22.0 - cut / 2.0) * sz
        for q in range(4):
            u0, u1 = -reach + reach * q / 2.0, -reach + reach * (q + 1) / 2.0
            slant(b, mx, mz, th, -t / 2.0, u0, u1, y0, y1, t, red if q % 2 else cream)
        slant_ghost(b, mx, mz, th, -t / 2.0, -reach, reach, y0, y1)
    # a valance of lights under the deck, scalloped
    for side, at, facing in (("z", z0, "z-"), ("z", z1, "z+"), ("x", x0, "x-"), ("x", x1, "x+")):
        for k in range(14):
            u = -14.0 + 28.0 * (k + 0.5) / 14.0
            x, z = (u, at) if side == "z" else (at, cz + u)
            panel(b, x, y1 - 0.9, z, 2.0, 1.8, facing, gold if k % 2 else teal, d=0.3)
            ox, oz = OUT[facing]
            b.sphere([x + ox * 0.5, y1 - 1.5, z + oz * 0.5], [0.7, 0.7, 0.7], "#fff0c0", material="neon", collide=False)
    # the deck: boards with the corners off, a hole for the last two flights
    hole = [rect(-15.0, -7.5, 76.5, 99.0), rect(-7.5, 0.0, 91.5, 99.0)]
    deck = [rect(x0, x1, z0 + cut, z1 - cut)]
    for q in range(4):
        inset = cut * (1.0 - (q + 0.5) / 4.0)
        deck.append(rect(x0 + inset, x1 - inset, z0 + 2.0 * q, z0 + 2.0 * (q + 1)))
        deck.append(rect(x0 + inset, x1 - inset, z1 - 2.0 * (q + 1), z1 - 2.0 * q))
    plate(b, minus(deck, hole), DECK_Y, 1.0, "#c08a4e", studs=True)
    for r in (rect(-15.4, -15.0, 76.5, 99.4), rect(-15.0, 0.0, 99.0, 99.4), rect(0.0, 0.4, 91.1, 99.4),
              rect(-7.5, 0.0, 91.1, 91.5), rect(-7.5, -7.1, 76.5, 91.1)):
        bx(b, r[0], r[1], DECK_Y, DECK_Y + 2.8, r[2], r[3], gold)
    # the parapet, with a gap at the head of each outside stair
    h = DECK_Y + 2.9
    for a, c in ((z0 + cut, 88.0), (94.0, z1 - cut)):
        bx(b, x1 - 0.6, x1, DECK_Y, h, a, c, cream)
    for a, c in ((z0 + cut, 74.0), (80.0, z1 - cut)):
        bx(b, x0, x0 + 0.6, DECK_Y, h, a, c, cream)
    bx(b, x0 + cut, x1 - cut, DECK_Y, h, z0, z0 + 0.6, cream)
    bx(b, x0 + cut, x1 - cut, DECK_Y, h, z1 - 0.6, z1, cream)
    for sx, sz in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        th = math.atan2(sz, sx)
        mx, mz = (x1 - cut / 2.0) * sx, cz + (22.0 - cut / 2.0) * sz
        slant(b, mx, mz, th, -0.3, -reach, reach, DECK_Y, h, 0.6, cream)
        slant_ghost(b, mx, mz, th, -0.3, -reach, reach, DECK_Y, h, half=0.2)
    # the outside stairs, up either flank
    for sx, za, zb, land_ in ((1.0, 64.0, 88.0, rect(22.0, 30.0, 88.0, 94.0)), (-1.0, 104.0, 80.0, rect(-30.0, -22.0, 74.0, 80.0))):
        lo, hi = (22.3, 30.0) if sx > 0 else (-30.0, -22.3)
        flight(b, "z", za, zb, lo, hi, SUMMIT, DECK_Y, "#b98449", fill=SUMMIT, rise=1.4, studs=True)
        slab(b, land_, DECK_Y, DECK_Y - SUMMIT, "#c08a4e", studs=True)
        out = 29.6 if sx > 0 else -30.0
        for k in range(9):
            a, c = za + (zb - za) * k / 9.0, za + (zb - za) * (k + 1) / 9.0
            top = SUMMIT + (DECK_Y - SUMMIT) * (k + 1) / 9.0
            bx(b, out, out + 0.4, top, top + 2.8, min(a, c), max(a, c), gold if k % 2 else "#d8a52e")
        bx(b, out, out + 0.4, DECK_Y, h, land_[2], land_[3], gold)
        end = land_[3] - 0.4 if sx > 0 else land_[2]
        bx(b, lo if sx > 0 else out + 0.4, out if sx > 0 else hi, DECK_Y, h, end, end + 0.4, gold)
    # the mast, its collar and its stays
    b.cyl([cx, DECK_Y + 33.0, cz], [3.4, 66.0, 3.4], "#d8d2c4", material="metal")
    b.cyl([cx, DECK_Y + 1.0, cz], [7.0, 2.0, 7.0], STEEL_DARK, material="metal")
    for k in range(8):
        b.cyl([cx, DECK_Y + 6.0 + k * 7.6, cz], [3.8, 1.4, 3.8], red if k % 2 else gold, collide=False)
    # the brake: a lever on its quadrant (it moves: a rig), and what he painted
    b.box([cx, DECK_Y + 1.1, cz - 7.0], [3.0, 2.2, 2.2], red)
    b.box([cx, DECK_Y + 2.4, cz - 7.0], [3.4, 0.4, 2.6], STEEL_DARK, material="metal")
    for sx in (-5.6, 5.6):
        b.box([cx + sx, DECK_Y + 4.4, cz - 2.6], [0.7, 8.8, 0.7], WOOD_DARK)
    wall_sign(b, cx, DECK_Y + 8.6, cz - 3.0, 12.6, 4.2, sign_decal("NEVER RELEASE BRAKE IN A STORM", "#f4e8cc", "#b0221a", 3.0),
              "z-", "#f4e8cc")
    b.rig("whirligig_louella", cx, DECK_Y, cz, 0.0)
    b.rig("whirligig_brake", cx, DECK_Y + 2.6, cz - 7.0, 0.0)
    b.set_lure(cx, DECK_Y, cz - 10.4, "the Great Louella", "Release the brake", "ll_whirligig_louella",
               (0.0, SUMMIT, 53.0))
    supply_ammo(b, 12.0, DECK_Y, 101.6, "z-")
    supply_ammo(b, -15.0, SUMMIT, 57.0, "z-")
    barrel_spot(b, 17.0, SUMMIT, 50.0)
    barrel_spot(b, -34.0, SUMMIT, 70.0)
    # inside: a picture on every other board, a row of pipes over the windows,
    # a string of bulbs round the ceiling
    for side, at, facing in (("x", x0 + t, "x+"), ("x", x1 - t, "x-")):
        for k, (u, d) in enumerate(((-9.4, "whirligig_poster1"), (0.0, "whirligig_louella" if facing == "x-" else "whirligig_plan"), (9.4, "whirligig_quilt1"))):
            panel(b, at, y0 + 5.8, cz + u, 3.6, 4.8, facing, cream, d, d=0.09)
        for k in range(11):
            h_ = 2.6 - abs(k - 5) * 0.3
            ox = OUT[facing][0]
            b.cyl([at + ox * 0.6, y1 - 0.3 - h_ / 2.0, cz - 5.0 + k], [0.8, h_, 0.8], gold if k % 2 else "#f8dc8a", material="metal")
    for k in range(20):
        u = -13.0 + 26.0 * (k % 10 + 0.5) / 10.0
        b.sphere([u, y1 - 0.3, z0 + t + 0.4 if k < 10 else z1 - t - 0.4], [0.8, 0.8, 0.8], JEWELS[k % 4], material="neon", collide=False)
    # a bench for two on the lawn, looking west, and why
    bench(b, -36.0, 88.0, "z", "#2f7f86", y=SUMMIT)
    b.box([-38.2, SUMMIT + 2.4, 88.0], [0.5, 2.4, 7.0], "#2f7f86")
    b.box([-37.9, SUMMIT + 2.6, 88.0], [4.6, 1.0, 0.12], "#d8b04a", r=[0.0, math.pi / 2.0, 0.0], collide=False,
          decal=sign_decal("FOR LOUELLA WHO LIKED A BREEZE", "#d8b04a", "#3a2a14", 4.6))

# ================================================================ the house
HOUSE = rect(76.0, 112.0, -130.0, -98.0)
PORCH = rect(67.0, 121.0, -139.0, -89.0)
PY = 1.4                # the porch and the ground floor
GY = 13.2               # the gallery and the upper floor
UY = 24.6               # the ceiling upstairs
BUTTER, PLUM, WHITEWASH = "#f0cd62", "#5f4a86", "#f6f0e2"


def fence(b, axis: str, at: float, lo: float, hi: float, y: float, decal: str = "whirligig_picket", h: float = 3.6,
          step: float = 8.0, c: str = "#f6f0e2") -> None:
    """A run of fence you can see through and not walk through: one printed
    panel to every ``step``."""
    n = max(1, int(round((hi - lo) / step)))
    for k in range(n):
        a, e = lo + (hi - lo) * k / n, lo + (hi - lo) * (k + 1) / n
        m = (a + e) / 2.0
        x, z = (m, at) if axis == "x" else (at, m)
        allround(b.box([x, y + h / 2.0, z], [e - a, h, 0.3], c, r=[0.0, 0.0 if axis == "x" else math.pi / 2.0, 0.0],
                       alpha=-1.0, decal=decal))


def _house(b: Area) -> None:
    """The Pikes' house: a porch right round it, a gallery right round that,
    and every window on the side of the hill.  The breezeway comes in from
    the barn's loft on the level of the gallery."""
    x0, x1, z0, z1 = HOUSE
    t = 1.2
    # ground: porch boards, floor, walls
    plate(b, minus([PORCH], [HOUSE]), PY, PY, "#c8a070", studs=True)
    slab(b, HOUSE, PY, PY, "#a87c4e", studs=True)
    walls = "#f0cd62"
    holed_wall(b, "x", z1 - t / 2.0, t, x0 + t, x1 - t, PY, GY - 0.8, walls,
               [(90.0, 98.0, PY - 1.0, 10.6), (79.0, 86.0, 4.6, 9.4), (102.0, 109.0, 4.6, 9.4)], glass=True)
    holed_wall(b, "x", z0 + t / 2.0, t, x0 + t, x1 - t, PY, GY - 0.8, walls,
               [(94.6, 100.4, PY - 1.0, 10.6), (79.0, 86.0, 4.6, 9.4), (103.0, 109.0, 5.4, 9.4)], glass=True)
    holed_wall(b, "z", x0 + t / 2.0, t, z0, z1, PY, GY - 0.8, walls,
               [(-118.0, -111.0, PY - 1.0, 10.6), (-107.0, -101.0, 4.6, 9.4)], glass=True)
    holed_wall(b, "z", x1 - t / 2.0, t, z0, z1, PY, GY - 0.8, walls,
               [(-124.0, -117.0, 5.4, 9.4), (-110.0, -103.0, 5.4, 9.4)], glass=True)
    # upstairs
    plate(b, minus([PORCH], [HOUSE]), GY, 0.8, "#b98a58", studs=True)
    plate(b, minus([rect(x0, x1, z0, z1)], [rect(88.0, 94.6, -122.0, -110.0)]), GY, 0.8, "#a87c4e", studs=True)
    holed_wall(b, "x", z1 - t / 2.0, t, x0 + t, x1 - t, GY, UY, walls,
               [(90.0, 98.0, GY - 1.0, 22.4), (79.0, 86.0, 16.4, 21.4), (102.0, 109.0, 16.4, 21.4)], glass=True)
    holed_wall(b, "x", z0 + t / 2.0, t, x0 + t, x1 - t, GY, UY, walls,
               [(79.0, 86.0, 16.4, 21.4), (91.0, 97.0, 16.4, 21.4), (103.0, 109.0, 16.4, 21.4)], glass=True)
    holed_wall(b, "z", x0 + t / 2.0, t, z0, z1, GY, UY, walls,
               [(-108.0, -100.0, GY - 1.0, 22.4), (-124.0, -117.0, 16.4, 21.4)], glass=True)
    holed_wall(b, "z", x1 - t / 2.0, t, z0, z1, GY, UY, walls,
               [(-113.0, -105.0, GY - 1.0, 22.4), (-125.0, -118.0, 16.4, 21.4)], glass=True)
    # clapboards: a shadow line every storey and white corners
    for facing, at, wins in (
            ("z+", z1, ((79.0, 86.0, 4.6, 9.4), (102.0, 109.0, 4.6, 9.4), (79.0, 86.0, 16.4, 21.4), (102.0, 109.0, 16.4, 21.4))),
            ("z-", z0, ((79.0, 86.0, 4.6, 9.4), (103.0, 109.0, 5.4, 9.4), (79.0, 86.0, 16.4, 21.4), (91.0, 97.0, 16.4, 21.4),
                        (103.0, 109.0, 16.4, 21.4))),
            ("x-", x0, ((-107.0, -101.0, 4.6, 9.4), (-124.0, -117.0, 16.4, 21.4))),
            ("x+", x1, ((-124.0, -117.0, 5.4, 9.4), (-110.0, -103.0, 5.4, 9.4), (-125.0, -118.0, 16.4, 21.4)))):
        for lo, hi, ya, yb in wins:
            frame_window(b, facing, at, lo, hi, ya, yb, WHITEWASH)
    for cx, sx in ((x0, -1.0), (x1, 1.0)):
        for cz, sz in ((z0, -1.0), (z1, 1.0)):
            b.box([cx + sx * 0.1, (PY + UY) / 2.0, cz + sz * 0.1], [1.4, UY - PY - 0.04, 1.4], WHITEWASH)
    for facing, at, doors in (("z+", z1, ((90.0, 98.0, PY, 10.6), (90.0, 98.0, GY, 22.4))), ("z-", z0, ((94.6, 100.4, PY, 10.6),)),
                              ("x-", x0, ((-118.0, -111.0, PY, 10.6), (-108.0, -100.0, GY, 22.4))),
                              ("x+", x1, ((-113.0, -105.0, GY, 22.4),))):
        for lo, hi, ya, yb in doors:
            for a, c, y0_, y1_ in ((lo - 0.7, lo, ya, yb + 0.7), (hi, hi + 0.7, ya, yb + 0.7), (lo, hi, yb, yb + 0.7)):
                m = (a + c) / 2.0
                px, pz = (at, m) if facing[0] == "x" else (m, at)
                panel(b, px, (y0_ + y1_) / 2.0, pz, c - a, y1_ - y0_, facing, WHITEWASH, d=0.3, collide=True)
    # the front door, stood open; louella painted it
    b.box([98.9, 5.8, -96.2], [0.4, 8.8, 3.4], "#e0604a")
    b.box([99.16, 6.8, -96.2], [0.1, 3.2, 1.8], "#ffdc9a", material="glass", collide=False)
    # the porch: posts, brackets, a rail; the gallery's rail above
    posts = []
    for x in (67.8, 78.4, 89.2, 98.8, 109.6, 120.2):
        posts += [(x, -89.8), (x, -138.2)]
    for z in (-99.4, -109.8, -119.2, -128.8):
        posts += [(67.8, z), (120.2, z)]
    for x, z in posts:
        b.box([x, (PY + GY - 0.8) / 2.0, z], [1.0, GY - 0.8 - PY, 1.0], WHITEWASH)
        b.box([x, GY - 1.4, z], [1.6, 0.6, 1.6], WHITEWASH)
    gaps = {"z+": [(89.7, 98.3)], "z-": [(89.7, 98.3)], "x-": [(-118.7, -110.3)], "x+": []}
    for side, fixed, lo, hi in (("z+", -89.4, 68.3, 119.7), ("z-", -138.6, 68.3, 119.7), ("x-", 67.4, -137.7, -90.3),
                                ("x+", 120.6, -137.7, -90.3)):
        spans, u = [], lo
        for a, c in gaps[side]:
            spans.append((u, a))
            u = c
        spans.append((u, hi))
        for a, c in spans:
            fence(b, "x" if side[0] == "z" else "z", fixed, a, c, PY, h=2.8)
    for side, fixed, spans in (("z", -89.4, ((67.0, 121.0),)), ("z", -138.6, ((67.0, 121.0),)),
                               ("x", 67.4, ((-138.4, -107.5), (-100.5, -89.6))),
                               ("x", 120.6, ((-138.4, -108.0), (-101.6, -89.6)))):
        for a, c in spans:
            if side == "z":
                bx(b, a, c, GY + 2.2, GY + 2.7, fixed - 0.4, fixed + 0.4, WHITEWASH)
            else:
                bx(b, fixed - 0.4, fixed + 0.4, GY + 2.2, GY + 2.7, a, c, WHITEWASH)
            fence(b, "x" if side == "z" else "z", fixed, a, c, GY, h=2.2)
    # steps down to the lawn
    slab(b, rect(89.0, 99.0, -89.0, -86.6), 0.7, 0.7, "#b0a48e", studs=True)
    slab(b, rect(89.0, 99.0, -141.4, -139.0), 0.7, 0.7, "#b0a48e", studs=True)
    slab(b, rect(64.6, 67.0, -119.0, -110.0), 0.7, 0.7, "#b0a48e", studs=True)
    # the outside stair to the gallery, on the kitchen side
    flight(b, "z", -128.0, -108.0, 121.4, 127.4, 0.0, GY, "#c8a070", fill=0.0, rise=1.32, studs=True)
    slab(b, rect(121.0, 127.4, -108.0, -101.6), GY, 0.8, "#c8a070", studs=True)
    b.box([126.8, 6.2, -102.2], [1.0, 12.4, 1.0], WHITEWASH)
    for k in range(10):
        top = GY * (k + 1) / 10.0
        bx(b, 127.4, 127.8, top, top + 2.8, -128.0 + 2.0 * k, -126.0 + 2.0 * k, WHITEWASH if k % 2 else "#e8e0ce")
    bx(b, 127.4, 127.8, GY, GY + 2.8, -108.0, -101.6, WHITEWASH)
    bx(b, 121.0, 127.4, GY, GY + 2.8, -101.6, -101.2, WHITEWASH)
    # the roof, in steps, and the chimney
    slab(b, rect(x0 - 2.4, x1 + 2.4, z0 - 2.4, z1 + 2.4), UY + 0.8, 0.8, PLUM)
    for k in range(6):
        inset = -0.6 + 2.9 * (k + 1)
        slab(b, rect(x0 - 1.8, x1 + 1.8, z0 + inset, z1 - inset), UY + 0.8 + 1.6 * (k + 1), 1.6,
             PLUM if k % 2 else "#6a5494", studs=True)
    for facing, at in (("x-", x0 - 1.8), ("x+", x1 + 1.8)):     # a barn quilt in each gable
        panel(b, at, UY + 4.0, -114.0, 6.0, 6.0, facing, WHITEWASH, "whirligig_quilt2", d=0.3,
              collide=True)
    b.box([106.0, UY + 8.2, -106.0], [3.4, 15.8, 3.4], "#9a5240")
    b.box([106.0, UY + 16.3, -106.0], [4.2, 0.8, 4.2], "#7a4032")
    # inside: a wall either side of the hall, the stair up the middle of it
    for x, spans in ((87.7, ((-128.8, -122.0), (-112.0, -104.0))), (101.0, ((-128.8, -122.0), (-112.0, -104.0)))):
        wall(b, "z", x, 0.6, z0 + t, z1 - t, PY, GY - 0.8, "#cfe0d8",
             gaps=[(a, c, 10.4) for a, c in spans])
        wall(b, "z", x, 0.6, z0 + t, z1 - t, GY, UY, "#e8d0d8", gaps=[(-109.0, -101.0, 22.0)])
    flight(b, "z", -104.0, -122.0, 88.2, 94.4, PY, GY, "#8a5f38", fill=PY, rise=1.32, studs=True)
    bx(b, 94.6, 95.0, GY, GY + 2.8, -122.0, -110.0, WHITEWASH)
    bx(b, 88.0, 95.0, GY, GY + 2.8, -110.0, -109.6, WHITEWASH)
    for x, y, zz in ((82.4, GY - 0.8, -114.0), (106.0, GY - 0.8, -114.0), (97.8, GY - 0.8, -108.0), (82.4, UY, -114.0),
                     (106.0, UY, -114.0), (97.8, UY, -108.0)):
        strip_light(b, x, zz, y, 8.0, "z", WARM)
    _parlour(b)
    _kitchen(b)
    _upstairs(b)
    _garden(b)


def _parlour(b: Area) -> None:
    """Louella's parlour: the fire, the wireless, her picture."""
    y = PY
    bx(b, 77.2, 79.6, y, y + 5.6, -128.0, -121.0, "#9a5240")
    bx(b, 79.6, 79.9, y, y + 3.4, -126.4, -122.6, "#2a2220")
    bx(b, 77.2, 80.2, y + 5.6, y + 6.2, -128.4, -120.6, WHITEWASH)
    panel(b, 77.2, y + 8.6, -124.5, 3.6, 4.0, "x+", "#e8b83a", "whirligig_louella", d=0.3, collide=True)
    for k, z in enumerate((-127.6, -121.4)):
        b.box([78.4, y + 7.0, z], [0.9, 1.6, 0.9], ("#2f6ad0", "#2f9a9e")[k])
    b.box([85.2, y + 1.2, -116.4], [3.4, 2.4, 7.6], "#3a7a86", studs=True)
    b.box([86.6, y + 2.8, -116.4], [0.8, 2.4, 7.6], "#2f6672")
    spill(b, 81.6, y, -116.4, 6.0, 7.0, "#b0363a")
    spill(b, 81.6, y + 0.02, -116.4, 4.4, 5.2, "#f2ead8")
    bx(b, 77.2, 79.4, y, y + 5.0, -110.4, -107.6, "#7a4a2a")
    b.box([79.46, y + 3.2, -109.0], [0.12, 1.4, 1.8], "#ffd27a", material="neon", collide=False)
    for lv in range(3):
        bx(b, 77.4, 86.0, y + 2.4 + lv * 2.6, y + 2.7 + lv * 2.6, -101.2, -99.4, WOOD_DARK)
    ghost(b, 77.4, 86.0, y, y + 8.0, -101.2, -99.4)
    for lv in range(2):
        for k in range(6):
            h = 1.5 + (k * 3 + lv) % 3 * 0.3
            b.box([78.2 + k * 1.25, y + 2.7 + lv * 2.6 + h / 2.0, -100.3], [1.0, h, 1.3],
                  ("#d8362c", "#2f6ad0", "#3a9a4a", "#f2b632", "#8a4aa8", "#e8742a")[(k + lv * 2) % 6], collide=False)


def _kitchen(b: Area) -> None:
    """The kitchen: supper is still on the table; there are two places laid."""
    y = PY
    b.box([105.4, y + 2.6, -107.0], [5.0, 0.6, 7.0], "#c89a5a", studs=True)
    for sx in (-1.9, 1.9):
        for sz in (-2.8, 2.8):
            b.box([105.4 + sx, y + 1.15, -107.0 + sz], [0.6, 2.3, 0.6], WOOD_DARK)
    for sz, c in ((-1.6, "#e87a9a"), (1.6, "#7ac0e0")):
        b.cyl([105.4, y + 3.0, -107.0 + sz], [1.6, 0.2, 1.6], c, collide=False)
    for sz in (-5.0, 5.0):
        b.box([105.4, y + 1.0, -107.0 + sz], [2.0, 2.0, 2.0], "#2f9a9e")
    bx(b, 108.2, 110.8, y, y + 3.2, -127.0, -115.0, "#cfe0d8", studs=True)
    bx(b, 107.9, 110.8, y + 3.2, y + 3.6, -127.2, -114.8, "#8a5f38")
    b.box([109.4, y + 3.66, -120.6], [1.8, 0.14, 3.0], "#9aa0a8", material="metal", collide=False)
    bx(b, 102.0, 105.0, y, y + 7.6, -128.6, -125.6, "#7ac0c8")          # the icebox
    b.box([103.5, y + 5.0, -125.5], [2.4, 0.2, 0.2], STEEL, material="metal", collide=False)
    bx(b, 105.6, 107.8, y, y + 3.4, -128.6, -125.8, "#2a2a30", material="metal")    # the range
    b.box([106.7, y + 1.9, -125.7], [1.5, 1.1, 0.12], "#ff8a3a", material="neon", collide=False)
    supply_med(b, 107.2, y, -100.7, "z-")
    wall_sign(b, 101.66, y + 8.0, -117.0, 6.6, 1.5, sign_decal("WIPE YOUR FEET", "#f6f0e2", "#5f4a86", 4.4), "x+", "#f6f0e2")


def _upstairs(b: Area) -> None:
    """The bedroom, with the best view of the hill there is, and the sewing
    room where the sails were stitched."""
    y = GY
    bx(b, 77.4, 83.6, y, y + 1.8, -126.6, -120.4, WOOD)
    b.box([80.5, y + 2.2, -123.5], [6.4, 0.9, 6.4], "#f2ead8", studs=False)
    b.box([81.3, y + 2.72, -123.5], [4.8, 0.14, 6.44], "#2f9a9e", collide=False)
    b.box([77.7, y + 3.4, -123.5], [0.6, 3.4, 6.4], WOOD_DARK)
    bx(b, 77.4, 80.2, y, y + 7.4, -116.4, -111.4, "#8a5f38")
    b.box([80.26, y + 3.8, -113.9], [0.12, 6.4, 0.3], "#e8c83a", collide=False)
    bx(b, 79.0, 86.4, y, y + 1.8, -101.4, -99.4, "#e87a9a", studs=True)    # the window seat
    # the telescope on the hill, and the chart of what is on it
    b.cyl([97.0, y + 1.8, -101.4], [0.6, 3.6, 0.6], WOOD_DARK)
    b.cyl([96.9, y + 4.2, -100.9], [0.9, 3.4, 0.9], "#d8b04a", material="metal", r=[1.15, 0.0, 0.0], collide=False)
    # the sewing room: the machine, the dummy, a bolt of sailcloth
    bx(b, 103.0, 109.0, y, y + 2.8, -128.6, -125.4, "#8a5f38", studs=True)
    b.box([105.4, y + 3.7, -127.0], [2.4, 1.6, 1.0], "#2a2a30", material="metal")
    b.cyl([109.0, y + 2.0, -121.6], [0.5, 4.0, 0.5], WOOD_DARK)
    b.box([109.0, y + 4.6, -121.6], [1.8, 2.4, 1.2], "#d8362c")
    for k, c in enumerate(("#d8362c", "#f4e8cc", "#2f9a9e", "#f2b632")):
        b.cyl([104.0 + k * 1.7, y + 0.8, -114.4], [1.5, 1.4, 5.0], c, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    ghost(b, 103.2, 110.0, y, y + 1.6, -117.0, -111.8)
    supply_ammo(b, 107.0, y, -101.4, "z-")


def _garden(b: Area) -> None:
    """A picket fence, four beds, a washing line and the oak with the swing."""
    x0, x1, z0, z1 = 57.0, 129.0, -141.0, -77.0
    for a, c in ((58.0, 88.0), (100.0, 128.0)):
        fence(b, "x", z1, a, c, 0.0)
    fence(b, "x", -145.0, 58.0, 128.0, 0.0)
    fence(b, "z", 57.6, -144.8, -122.0, 0.0)
    fence(b, "z", 57.6, -98.0, -77.2, 0.0)
    for x, z in ((57.6, -77.0), (88.4, -77.0), (99.6, -77.0), (128.4, -77.0), (57.6, -98.0), (57.6, -122.0), (57.6, -145.0),
                 (128.4, -145.0)):
        b.box([x, 2.4, z], [1.0, 4.8, 1.0], WHITEWASH)
        b.box([x, 5.2, z], [1.4, 0.8, 1.4], "#e0604a")
    # the gate's arch, a wheel off a hay rake on top of it
    b.box([94.0, 9.6, -77.0], [12.2, 0.9, 1.0], WHITEWASH)
    for x in (88.4, 99.6):
        b.box([x, 7.4, -77.0], [0.8, 4.4, 0.8], WHITEWASH)
    # flower beds: tyres whitewashed, and what came up in them
    blooms = ("#e87a9a", "#f2b632", "#d8362c", "#8a4aa8", "#f6f0e2", "#e8742a")
    for k, (x, z) in enumerate(((84.0, -84.6), (104.0, -84.6), (62.4, -92.0), (62.4, -128.0), (112.0, -84.6), (76.0, -84.6))):
        b.cyl([x, 0.6, z], [4.6, 1.2, 4.6], WHITEWASH)
        b.cyl([x, 1.22, z], [3.6, 0.12, 3.6], "#4a3424", collide=False)
        for q in range(5):
            a = q * 1.257 + k
            b.box([x + math.cos(a) * 1.1, 1.9, z + math.sin(a) * 1.1], [0.72, 1.3, 0.72], blooms[(q + k) % 6], collide=False)
    # the oak, and the tyre on its rope (a rig)
    b.cyl([116.0, 7.0, -83.0], [2.6, 14.0, 2.6], "#5a4028")
    for dx, dy, dz, s, c in ((0.0, 17.0, 0.0, 14.0, "#7a8a2e"), (4.0, 14.4, -3.0, 9.0, "#96962e"), (-4.4, 15.0, 2.4, 9.0, "#8a7a2a")):
        b.box([116.0 + dx, dy, -83.0 + dz], [s, s * 0.6, s], c, collide=False)
    b.box([113.0, 11.4, -83.0], [6.0, 0.9, 0.9], "#5a4028", collide=False)
    # the washing line's posts
    for z in (-94.0, -114.0):
        b.box([61.2, 4.5, z], [0.7, 9.0, 0.7], WHITEWASH)
        b.box([61.2, 8.6, z], [3.6, 0.5, 0.5], WHITEWASH)
    barrel_spot(b, 124.0, 0.0, -92.0)


# ================================================================ the west side
SHINING = rect(-122.0, -82.0, -122.0, -84.0)
SIGNS = ("stop", "yield", "deer", "curve", "slow", "nou", "route", "arrow")
PLATES = ("#c8ccd2", "#d8c23a", "#c8ccd2", "#b8bcc4", "#d8dce0")


def signs(b, facing: str, at: float, lo: float, hi: float, rows: Sequence[float], rng: random.Random,
          gaps: Sequence[Tuple[float, float, float]] = (), size: float = 4.6) -> None:
    """A wall papered with road signs, row on row; ``gaps`` (from, to, head)
    are the doorways."""
    n = max(1, int((hi - lo) / (size + 0.25)))
    step = (hi - lo) / n
    for r, y in enumerate(rows):
        for k in range(n):
            m = lo + step * (k + 0.5)
            if any(m + size / 2.0 > a - 0.1 and m - size / 2.0 < c + 0.1 and y - size / 2.0 < head + 0.1 for a, c, head in gaps):
                continue
            x, z = (at, m) if facing[0] == "x" else (m, at)
            p = panel(b, x, y, z, size, size, facing, rng.choice(PLATES), "whirligig_s_" + rng.choice(SIGNS),
                      d=0.09 + 0.004 * ((k + r) % 3), material="metal")
            if r and rng.random() < 0.4:
                p["r"] = [0.0, round(TURN[facing], 4), round(rng.uniform(-0.07, 0.07), 4)]


def _shining(b: Area, rng: random.Random) -> None:
    """The Shining Room: a house for eleven hundred road signs.  A ring of
    passages round a room with a ball of reflectors turning in it, and a
    stair up the outside to the best roof on this side of the farm."""
    x0, x1, z0, z1 = SHINING
    t, h, steel = 1.2, 14.0, "#7a8490"
    slab(b, rect(x0 + t, x1 - t, z0 + t, z1 - t), 0.4, 0.4, "#5a626c", studs=True)
    doors = {"x+": [(-108.0, -98.0, 10.4)], "z+": [(-107.0, -97.0, 10.4)], "x-": [(-108.0, -98.0, 10.4)]}
    room_walls(b, SHINING, t, 0.0, h, steel, doors=doors)
    for side, spans in doors.items():
        for a, c, _ in spans:
            r = {"x+": rect(x1 - t, x1, a, c), "x-": rect(x0, x0 + t, a, c), "z+": rect(a, c, z1 - t, z1)}[side]
            slab(b, r, 0.4, 0.4, "#5a626c")
            # the doorway's frame, every inch of it amber
            facing = side
            at = {"x+": x1, "x-": x0, "z+": z1}[side]
            for lo, hi, ya, yb in ((a - 0.9, a, 0.0, 11.4), (c, c + 0.9, 0.0, 11.4), (a, c, 10.4, 11.4)):
                m = (lo + hi) / 2.0
                x, z = (at, m) if facing[0] == "x" else (m, at)
                panel(b, x, (ya + yb) / 2.0, z, hi - lo, yb - ya, facing, "#f2b01e", "whirligig_chevron", d=0.4, collide=True)
    slab(b, SHINING, h + 1.0, 1.0, "#5a626c", studs=True)
    # the room in the middle
    inner = rect(-111.0, -93.0, -111.0, -95.0)
    idoors = {"z-": [(-105.5, -98.5, 10.4)], "z+": [(-105.5, -98.5, 10.4)]}
    room_walls(b, inner, 0.8, 0.4, h, steel, doors=idoors)
    # signs on every wall, inside and out
    out_rows, in_rows = (3.0, 7.9, 12.0), (3.2, 8.1, 11.7)
    signs(b, "x+", x1, z0, z1, out_rows, rng, [(-109.0, -97.0, 11.4)])
    signs(b, "x-", x0, z0, z1, out_rows, rng, [(-109.0, -97.0, 11.4)])
    signs(b, "z+", z1, x0, x1, out_rows, rng, [(-108.0, -96.0, 11.4)])
    signs(b, "x+", x0 + t, z0 + t, z1 - t, in_rows[:2], rng, [(-108.0, -98.0, 10.4)])
    signs(b, "x-", x1 - t, z0 + t, z1 - t, in_rows[:2], rng, [(-108.0, -98.0, 10.4)])
    signs(b, "z+", z0 + t, x0 + t, x1 - t, in_rows[:2], rng)
    signs(b, "z-", z1 - t, x0 + t, x1 - t, in_rows[:2], rng, [(-107.0, -97.0, 10.4)])
    signs(b, "x-", inner[0], inner[2], inner[3], in_rows[:2], rng)
    signs(b, "x+", inner[1], inner[2], inner[3], in_rows[:2], rng)
    # in the middle: nothing but jewels, floor to ceiling
    for facing, at, lo, hi, gaps in (("x+", inner[0] + 0.8, -110.2, -95.8, None), ("x-", inner[1] - 0.8, -110.2, -95.8, None),
                                     ("z+", inner[2] + 0.8, -110.2, -93.8, (-105.5, -98.5)),
                                     ("z-", inner[3] - 0.8, -110.2, -93.8, (-105.5, -98.5))):
        n = 3
        for k in range(n):
            a, c = lo + (hi - lo) * k / n, lo + (hi - lo) * (k + 1) / n
            if gaps:
                a, c = [(lo, gaps[0]), (gaps[0], gaps[1]), (gaps[1], hi)][k]
            m = (a + c) / 2.0
            x, z = (at, m) if facing[0] == "x" else (m, at)
            ya = 10.4 if gaps and k == 1 else 0.4
            panel(b, x, (ya + h) / 2.0, z, c - a, h - ya, facing, "#2a2e3a", "whirligig_jewels", d=0.09)
    for x, z, ax in ((-102.0, -116.0, "x"), (-102.0, -90.2, "x"), (-116.0, -103.0, "z"), (-87.6, -103.0, "z")):
        strip_light(b, x, z, h, 12.0, ax, "#ffe9c0")
    b.cyl([-102.0, 13.2, -103.0], [0.3, 1.6, 0.3], STEEL_DARK, collide=False)
    # the roof: a parapet of arrows, all of them pointing at the hill
    stair = (-116.0, -110.0)
    for facing, at, lo, hi in (("x+", x1, z0, z1), ("x-", x0, z0, z1), ("z+", z1, x0 + 0.8, x1 - 0.8), ("z-", z0, x0 + 0.8, stair[0]),
                               ("z-", z0, stair[1], x1 - 0.8)):
        ox, oz = OUT[facing]
        if ox:
            bx(b, min(at, at - ox * 0.8), max(at, at - ox * 0.8), h + 1.0, h + 3.8, lo, hi, "#f2b01e")
        else:
            bx(b, lo, hi, h + 1.0, h + 3.8, min(at, at - oz * 0.8), max(at, at - oz * 0.8), "#f2b01e")
        n = max(1, int((hi - lo) / 7.0))
        for k in range(n):
            m = lo + (hi - lo) * (k + 0.5) / n
            x, z = (at, m) if ox else (m, at)
            panel(b, x, h + 2.4, z, (hi - lo) / n - 0.4, 2.4, facing, "#26242a", "whirligig_chevron", d=0.12)
    flight(b, "x", -88.0, -110.0, -128.4, -122.4, 0.0, h + 1.0, "#6a727c", fill=0.0, rise=1.4, studs=True)
    slab(b, rect(-116.4, -110.0, -128.4, -122.0), h + 1.0, 1.0, "#6a727c", studs=True)
    b.box([-115.6, 7.0, -127.8], [1.0, 14.0, 1.0], STEEL_DARK)
    for k in range(11):
        top = 15.0 * (k + 1) / 11.0
        bx(b, -90.0 - 2.0 * k, -88.0 - 2.0 * k, top, top + 2.8, -128.8, -128.4, "#f2b01e" if k % 2 else "#26242a")
    bx(b, -116.4, -110.0, h + 1.0, h + 3.8, -128.8, -128.4, "#f2b01e")
    bx(b, -116.8, -116.4, h + 1.0, h + 3.8, -128.8, -122.0, "#f2b01e")
    supply_ammo(b, -88.0, h + 1.0, -89.0, "z-")
    # the one everybody has their picture taken with
    for sx in (-3.0, 3.0):
        b.box([-94.0 + sx, h + 5.0, -118.4], [0.8, 8.0, 0.8], STEEL, material="metal")
    b.box([-94.0, h + 13.4, -118.4], [11.0, 11.0, 0.5], "#c8ccd2", r=[0.0, math.pi, 0.0], decal="whirligig_go", material="metal")
    wall_sign(b, -81.4, 12.4, -103.0, 12.0, 1.7, sign_decal("THE SHINING ROOM", "#26242a", "#f2b01e", 7.0), "x+", "#26242a")
    barrel_spot(b, -78.0, 0.0, -88.0)
    lamp(b, -77.0, -112.0)
    lamp(b, -90.0, -79.0)


def _shed(b: Area) -> None:
    """The machine shed: open down one side, a tractor that still goes, the
    long blades on their trestles and a loft of spares."""
    x0, x1, z0, z1 = -174.0, -144.0, -134.0, -92.0
    t, tin, h = 1.0, "#9a6a4a", 15.0
    slab(b, rect(x0 + t, x1, z0 + t, z1 - t), 0.4, 0.4, "#8f8a82", studs=True)
    wall(b, "z", x0 + t / 2.0, t, z0, z1, 0.0, h, tin, gaps=[(-104.0, -97.0, 10.0)])
    wall(b, "x", z0 + t / 2.0, t, x0 + t, x1, 0.0, h, tin)
    wall(b, "x", z1 - t / 2.0, t, x0 + t, x1, 0.0, h, tin, gaps=[(-154.0, -146.0, 10.0)])
    slab(b, rect(x0, x0 + t, -104.0, -97.0), 0.4, 0.4, "#8f8a82")
    slab(b, rect(-154.0, -146.0, z1 - t, z1), 0.4, 0.4, "#8f8a82")
    for facing, at, lo, hi, gaps in (("x-", x0, z0, z1, ((-104.0, -97.0),)), ("z-", z0, x0, x1, ()), ("z+", z1, x0, x1, ((-154.0, -146.0),))):
        n = max(1, int((hi - lo) / 7.5))
        for k in range(n):
            a, c = lo + (hi - lo) * k / n, lo + (hi - lo) * (k + 1) / n
            hole = any(a < g1 and c > g0 for g0, g1 in gaps)
            ya = 10.0 if hole else 0.0
            m = (a + c) / 2.0
            x, z = (at, m) if facing[0] == "x" else (m, at)
            panel(b, x, (ya + h) / 2.0, z, c - a, h - ya, facing, tin if k % 2 else "#8a5c40", "whirligig_tin", d=0.09)
    # the open side: posts, braces, a long beam; the roof falls away west in steps
    for z in (-133.2, -119.6, -106.4, -92.8):
        b.box([x1 - 0.8, 7.5, z], [1.4, 15.0, 1.4], WOOD_DARK)
    for k in range(4):
        a, c = x0 - 1.4 + (x1 - x0 + 4.4) * k / 4.0, x0 - 1.4 + (x1 - x0 + 4.4) * (k + 1) / 4.0
        slab(b, rect(a, c, z0 - 1.4, z1 + 1.4), h + 0.8 + 1.3 * k, 0.8 + 1.3 * k, "#7a8a90" if k % 2 else "#6a7a80")
    for z in (-126.0, -113.0, -100.0):
        strip_light(b, -154.0, z, h, 10.0, "x", WARM)
    # the loft of spares, under it the bench
    slab(b, rect(-173.0, -164.0, -133.0, -105.0), 9.4, 0.8, "#b98449", studs=True)
    for z in (-126.0, -112.0):
        b.box([-164.6, 4.5, z], [1.0, 8.2, 1.0], WOOD_DARK)
    bx(b, -164.4, -164.0, 9.4, 12.2, -133.0, -111.4, "#e8b83a")
    flight(b, "x", -150.0, -164.0, -111.0, -105.4, 0.4, 9.4, "#b98449", fill=0.4, rise=1.29, studs=True)
    bx(b, -173.0, -164.0, 9.4, 12.2, -105.0, -104.6, "#e8b83a")
    for k, c in enumerate(("#d8362c", "#f2b632", "#2f9a9e")):
        b.add("prop", [-171.4 + k * 0.4, 12.0, -128.0 + k * 7.0], [8.0, 2.2, 0.4], c, r=[0.0, math.pi / 2.0, 0.3 + k],
              collide=False)
    ghost(b, -172.8, -170.6, 9.4, 13.4, -132.0, -109.0)
    bx(b, -173.0, -169.8, 0.4, 3.6, -131.0, -117.0, WOOD, studs=True)
    b.box([-171.6, 4.4, -128.6], [1.6, 1.6, 1.6], "#3a5a8a", material="metal")
    b.cyl([-171.6, 4.6, -123.0], [1.4, 2.0, 1.4], "#d8362c", material="metal")
    # the tractor
    tx, tz = -156.0, -124.0
    red, black = "#c4322a", "#1e1e22"
    b.box([tx, 3.6, tz], [4.0, 2.6, 7.6], red, material="metal")
    b.box([tx, 5.1, tz + 0.6], [3.0, 0.6, 6.0], "#a82822", material="metal")
    b.box([tx, 4.2, tz + 4.0], [3.2, 2.6, 0.5], "#26242a")
    b.box([tx, 5.4, tz - 3.0], [3.0, 0.8, 2.6], black)
    b.cyl([tx + 1.2, 7.0, tz + 1.4], [0.5, 3.4, 0.5], STEEL_DARK, material="metal")
    for sx in (-1.0, 1.0):
        b.cyl([tx + sx * 2.8, 3.0, tz - 2.6], [5.6, 1.5, 5.6], black, r=[0.0, 0.0, math.pi / 2.0], collide=False)
        b.cyl([tx + sx * 3.5, 3.0, tz - 2.6], [2.8, 0.2, 2.8], "#f2b632", r=[0.0, 0.0, math.pi / 2.0], collide=False)
        b.cyl([tx + sx * 2.2, 1.9, tz + 3.0], [3.2, 1.0, 3.2], black, r=[0.0, 0.0, math.pi / 2.0], collide=False)
    ghost(b, tx - 3.6, tx + 3.6, 0.4, 5.0, tz - 5.2, tz + 4.4)
    # a blade the size of a rowing boat, half tiled
    for x in (-166.0, -156.0):
        b.box([x, 1.8, -98.4], [0.9, 2.8, 4.0], WOOD_DARK)
    b.box([-160.4, 3.5, -98.4], [16.0, 0.6, 4.2], "#f4e8cc")
    for k in range(5):
        b.cyl([-167.0 + k * 1.7, 3.86, -98.4 + (k % 2 - 0.5) * 1.6], [1.2, 0.14, 1.2], JEWELS[k % 4], material="neon", collide=False)
    supply_ammo(b, -147.6, 0.4, -130.6, "z+")
    barrel_spot(b, -140.0, 0.0, -88.0)
    wall_sign(b, x1 + 0.4, 13.6, -113.0, 16.0, 1.8, sign_decal("BLADES  BOLTS  MISTAKES", "#f4e8cc", "#7a3a2a", 8.8), "x+", "#f4e8cc")


GAS_LOT = rect(-212.0, -104.0, -240.0, -168.0)


def _gas(b: Area) -> None:
    """Merle's: two pumps under a canopy, pie, a garage with somebody's
    sedan still up on the lift, and a stair to the roof behind."""
    shop = rect(-198.0, -160.0, -202.0, -176.0)
    bay = rect(-160.0, -132.0, -202.0, -176.0)
    cream, red, h = "#f4ead0", "#d8362c", 13.0
    for r, doors, wins in (
            (shop, {"z-": [(-184.0, -176.0, 9.6)], "z+": [(-196.0, -190.0, 9.6)], "x+": [(-192.0, -186.0, 9.6)]},
             {"z-": [(-196.0, -187.0, 3.6, 9.0), (-173.0, -163.0, 3.6, 9.0)]}),
            (bay, {"z-": [(-155.0, -137.0, 11.0)], "x-": [(-192.0, -186.0, 9.6)]}, {"x+": [(-193.0, -185.0, 5.0, 9.6)]})):
        building(b, r, 0.0, h, cream, t=1.2, roof_colour="#8a8f96", floor_colour="#c8ccd0" if r is shop else "#8f8a82",
                 doors=doors, windows=wins, glass=True, lights="#fff0d0", parapet=2.8,
                 parapet_gaps={"x+" if r is shop else "x-": [(-200.0, -178.0)], **({"z+": [(-188.0, -182.0)]} if r is shop else {})})
        for side, spans in doors.items():
            if r is bay and side == "x-":
                continue
            for a, c, _ in spans:
                threshold(b, r, side, (a, c), t=1.2)
    # a red belt and a white one round the whole front, and the name
    bx(b, -198.3, -131.7, 10.4 + 0.8, 12.6, -202.35, -202.0, red)
    bx(b, -198.3, -131.7, 9.9 + 1.0, 10.4 + 0.8, -202.3, -202.0, "#f6f0e2")
    b.box([-179.0, h + 4.2, -201.8], [24.0, 4.6, 0.8], red)
    panel(b, -179.0, h + 4.2, -202.2, 23.0, 3.8, "z-", red, sign_decal("MERLES GAS & PIE", red, "#ffe9a8", 6.0), d=0.12)
    # inside: the counter, the pie case, shelves, a cold wall of pop, stools
    y = 0.4
    bx(b, -196.0, -186.0, y, y + 3.4, -184.0, -181.6, "#2f9a9e")
    bx(b, -196.2, -185.8, y + 3.4, y + 3.8, -184.4, -181.2, "#f6f0e2")
    b.box([-188.0, y + 4.6, -182.8], [2.6, 1.6, 1.8], "#cfe6f2", material="glass", alpha=0.45)
    b.box([-188.0, y + 4.1, -182.8], [2.0, 0.5, 1.4], "#c87a3a")
    for k in range(3):
        b.cyl([-194.6 + k * 3.2, y + 1.2, -186.2], [1.6, 2.4, 1.6], red)
    for x in (-173.4, -166.6):
        bx(b, x - 1.0, x + 1.0, y, y + 5.4, -196.0, -184.0, "#d8dce0")
        for lv in range(3):
            for k in range(5):
                for sx in (-1.0, 1.0):
                    if (k + lv) % 2:
                        continue
                    b.box([x + sx * 1.04, y + 1.2 + lv * 1.7, -194.6 + k * 2.3], [0.09, 1.2, 1.7],
                          ("#d8362c", "#f2b632", "#3a9a4a", "#2f6ad0", "#e8742a")[(k * 2 + lv) % 5], collide=False)
    for k in range(4):
        x = -176.0 + k * 4.0
        b.box([x, y + 4.4, -178.4], [3.8, 8.8, 2.4], "#e8ecee")
        b.box([x, y + 4.8, -179.66], [3.2, 7.0, 0.12], ("#9fe8ff", "#b8f0d0", "#9fe8ff", "#ffd8a0")[k], material="neon", collide=False)
    supply_med(b, -196.0, y, -189.0, "x+")
    # the garage: the sedan on the lift, a pit of tools, tyres
    for sx in (-1.0, 1.0):
        b.box([-146.0 + sx * 4.4, 4.2, -188.6], [1.0, 7.6, 1.0], "#f2b632", material="metal")
    b.box([-146.0, 8.0, -188.6], [9.8, 0.6, 1.6], "#f2b632", material="metal")
    b.box([-146.0, 9.4, -188.6], [5.0, 2.0, 11.0], "#7ac0c8", material="metal")
    b.box([-146.0, 11.1, -189.4], [4.4, 1.3, 5.4], "#2b3a44", material="metal")
    for sx in (-2.5, 2.5):
        for z in (-192.2, -185.0):
            b.cyl([-146.0 + sx, 8.3, z], [2.2, 0.9, 2.2], "#1b1d20", r=[0.0, 0.0, math.pi / 2.0], collide=False)
    bx(b, -136.0, -133.2, y, y + 4.6, -188.6, -178.0, red, studs=True)
    for k in range(3):
        for lv in range(3 - k % 2):
            b.cyl([-157.0 + k * 3.4, y + 0.6 + lv * 1.2, -178.6], [3.2, 1.2, 3.2], "#26262a")
    supply_ammo(b, -138.6, y, -199.0, "x-")
    # the way up to the roof, behind
    flight(b, "x", -160.0, -182.0, -175.6, -170.0, 0.0, h + 1.2, "#8a8f96", fill=0.0, rise=1.42, studs=True)
    slab(b, rect(-188.0, -182.0, -176.0, -170.0), h + 1.2, 1.2, "#8a8f96", studs=True)
    b.box([-187.4, 6.5, -170.6], [1.0, 13.0, 1.0], STEEL_DARK)
    bx(b, -188.4, -188.0, h + 1.2, h + 4.0, -176.0, -170.0, red)
    bx(b, -188.0, -182.0, h + 1.2, h + 4.0, -170.0, -169.6, red)
    for k in range(10):
        top = (h + 1.2) * (k + 1) / 10.0
        bx(b, -162.2 - 2.2 * k, -160.0 - 2.2 * k, top, top + 2.8, -170.0, -169.6, red if k % 2 else cream)
    # the canopy and its pumps
    cx0, cx1, cz0, cz1 = -190.0, -142.0, -233.0, -211.0
    for x in (-184.0, -148.0):
        for z in (-226.0, -218.0):
            b.box([x, 6.6, z], [1.4, 13.2, 1.4], "#f6f0e2")
    slab(b, rect(cx0, cx1, cz0, cz1), 15.0, 1.8, "#f6f0e2")
    for facing, at, lo, hi in (("z-", cz0, cx0, cx1), ("z+", cz1, cx0, cx1), ("x-", cx0, cz0, cz1), ("x+", cx1, cz0, cz1)):
        m = (lo + hi) / 2.0
        x, z = (at, m) if facing[0] == "x" else (m, at)
        panel(b, x, 14.2, z, hi - lo, 0.9, facing, red, d=0.15)
    for x in (-176.0, -156.0):
        b.box([x, 13.1, -222.0], [6.0, 0.4, 9.0], "#fff6dc", material="neon", collide=False)
        slab(b, rect(x - 3.0, x + 3.0, -229.0, -215.0), 0.7, 0.7, "#c8ccd0")
        for z in (-226.0, -218.0):
            b.box([x, 3.4, z], [2.4, 5.4, 2.0], red)
            b.box([x, 7.2, z], [2.0, 2.2, 1.6], "#f6f0e2")
            b.cyl([x, 9.2, z], [2.0, 1.8, 2.0], "#fff0c0", material="neon")
            for sx in (-1.24, 1.24):
                b.box([x + sx, 4.4, z], [0.08, 1.4, 1.4], "#f6f0e2", collide=False)
    # tyres, an ice chest, the air line, a car that was only stopping a minute
    bx(b, -170.0, -164.0, 0.0, 4.6, -206.0, -202.8, "#f6f0e2", studs=True)
    b.box([-167.0, 3.2, -206.06], [4.0, 1.6, 0.1], "#2f6ad0", collide=False, r=[0.0, math.pi, 0.0], decal=sign_decal("ICE", "#2f6ad0", "#f6f8ff", 2.5))
    for x, z, lv in ((-129.0, -198.0, 3), (-126.0, -200.4, 2), (-128.4, -194.4, 1)):
        for k in range(lv):
            b.cyl([x, 0.6 + k * 1.2, z], [3.4, 1.2, 3.4], "#26262a")
    car(b, -166.0, -222.0, "z", "#e8742a")
    car(b, -204.0, -212.0, "z", "#3a6a9a")
    barrel_spot(b, -136.0, 0.0, -222.0)
    barrel_spot(b, -204.0, 0.0, -184.0)
    # the pole sign by the road (the drum on top of it turns: a rig)
    b.cyl([-116.0, 13.0, -232.0], [1.8, 26.0, 1.8], "#f6f0e2")
    b.box([-116.0, 0.8, -232.0], [5.0, 1.6, 5.0], CONCRETE)
    b.box([-116.0, 17.0, -232.0], [9.0, 6.0, 1.4], "#f6f0e2")
    for f, zz in (("z-", -232.7), ("z+", -231.3)):
        panel(b, -116.0, 17.0, zz, 8.4, 5.4, f, "#f6f0e2", sign_decal("REG .19  PIE .15", "#f6f0e2", "#1b2a35", 1.55), d=0.12)


# ================================================================ the south side
MOTEL = rect(128.0, 244.0, -190.0, -168.0)
POOL = rect(160.0, 208.0, -228.0, -208.0)
UP = 12.0               # the motel's upper floor
ROOM = 23.2


def tiled(b, area: Rect, y: float, c: str, decal: str, thick: float = 0.4, **kw) -> None:
    """A floor with a pattern printed over it."""
    x0, x1, z0, z1 = area
    allround(b.box([(x0 + x1) / 2.0, y - thick / 2.0, (z0 + z1) / 2.0], [x1 - x0, thick, z1 - z0], c, decal=decal, **kw))


def _motel(b: Area) -> None:
    """The Breeze Inn: ten rooms on two floors, half of them open to
    anybody by now, an office, and a pool with nothing in it but leaves."""
    x0, x1, z0, z1 = MOTEL
    pink, cream, teal, t = "#ef9a92", "#f6ecd4", "#2f9a9e", 1.2
    roof = 22.4
    opened = {0: (0, 1, 3, 4), 1: (1, 2, 4)}
    slab(b, rect(x0, x1, z0, z1), 0.4, 0.4, "#a88a78", studs=True)
    plate(b, [rect(x0 + t, x1 - t, z0 + t, z1 - t)], UP, 1.2, "#a88a78", studs=True)
    for floor, y, top, wall_c in ((0, 0.4, UP - 1.2, pink), (1, UP, roof, cream)):
        holes = []
        for k in range(5):
            a = x0 + ROOM * k
            if k in opened[floor]:
                holes.append((a + 3.0, a + 9.0, -9.0, y + 8.8))
            holes.append((a + 12.6, a + 20.6, y + 3.0, y + 8.0))
        base = 0.4 if floor == 0 else UP - 1.2
        holed_wall(b, "x", z0 + t / 2.0, t, x0 + t, x1 - t, base, top, wall_c, holes, glass=True)
        backs = [(x0 + ROOM * k + 8.0, x0 + ROOM * k + 14.0, -9.0, y + 8.8) for k in (1, 3)] if floor == 0 else \
            [(x0 + ROOM * k + 9.0, x0 + ROOM * k + 14.0, y + 3.6, y + 7.4) for k in range(5)]
        holed_wall(b, "x", z1 - t / 2.0, t, x0 + t, x1 - t, base, top, wall_c, backs, glass=True)
        wall(b, "z", x0 + t / 2.0, t, z0, z1, base, top, wall_c)
        wall(b, "z", x1 - t / 2.0, t, z0, z1, base, top, wall_c)
        for k in range(1, 5):
            gap = [(-181.0, -175.0, y + 8.4)] if (floor, k) in ((0, 1), (0, 4), (1, 2)) else []
            wall(b, "z", x0 + ROOM * k, 0.8, z0 + t, z1 - t, y, top, "#e8dcc8", gaps=gap)
        for k in range(5):
            a = x0 + ROOM * k
            frame_window(b, "z-", z0, a + 12.6, a + 20.6, y + 3.0, y + 8.0, "#f6f0e2", bars=False)
            if k not in opened[floor]:
                bx(b, a + 3.0, a + 9.0, y, y + 8.8, z0 - 0.3, z0 + 0.02, teal)
                b.box([a + 8.2, y + 4.0, z0 - 0.4], [0.5, 0.5, 0.3], "#e8c83a", material="metal", collide=False)
            else:
                b.box([a + 1.3, y + 4.4, z0 - 0.22], [3.0, 8.6, 0.4], teal)
                _motel_room(b, a, y, (k + floor * 2) % 4)
            strip_light(b, a + ROOM / 2.0, -179.0, top, 8.0, "x", WARM)
            b.box([a + 6.0, y + 9.7, z0 - 0.2], [1.6, 0.9, 0.4], "#ffd27a", material="neon", collide=False)
    for k in opened[1]:
        slab(b, rect(x0 + ROOM * k + 3.0, x0 + ROOM * k + 9.0, z0, z0 + t), UP, 1.2, "#a88a78")
    # the walkway in front: posts, a rail in two colours, a stair at each end
    slab(b, rect(x0 - 6.0, x1, z0 - 7.0, z0), UP, 1.0, "#c8b8a0", studs=True)
    for k in range(6):
        x = min(x1 - 0.6, x0 + 0.6 + ROOM * k)
        b.box([x, 5.5, z0 - 6.4], [1.0, 11.0, 1.0], "#f6f0e2")
        b.box([x, (UP + roof) / 2.0, z0 - 6.4], [0.8, roof - UP, 0.8], "#f6f0e2")
    for k in range(15):
        a, c = x0 + 116.0 * k / 15.0, x0 + 116.0 * (k + 1) / 15.0
        bx(b, a, c, UP, UP + 2.8, z0 - 7.0, z0 - 6.7, teal if k % 2 else "#f4b83a")
    flight(b, "x", 262.0, x1, z0 - 6.6, z0 - 0.4, 0.0, UP, "#c8b8a0", fill=0.0, rise=1.34, studs=True)
    flight(b, "z", -215.0, -197.0, x0 - 6.0, x0, 0.0, UP, "#c8b8a0", fill=0.0, rise=1.34, studs=True)
    for k in range(9):
        top = UP * (k + 1) / 9.0
        bx(b, 260.0 - 2.0 * k, 262.0 - 2.0 * k, top, top + 2.8, z0 - 7.0, z0 - 6.6, teal if k % 2 else "#f4b83a")
        for x in (x0 - 6.4, x0):
            bx(b, x, x + 0.4, top, top + 2.8, -215.0 + 2.0 * k, -213.0 + 2.0 * k, teal if k % 2 else "#f4b83a")
    bx(b, x0 - 6.4, x0 - 6.0, UP, UP + 2.8, -197.0, z0, teal)
    bx(b, x0 - 6.0, x0, UP, UP + 2.8, z0, z0 + 0.4, teal)
    slab(b, rect(x0 - 1.6, x1 + 1.6, z0 - 8.6, z1 + 1.6), roof + 1.0, 1.0, "#f6f0e2")
    for k in range(20):
        x = x0 - 1.6 + 119.2 * (k + 0.5) / 20.0
        panel(b, x, roof + 0.5, z0 - 8.6, 5.7, 0.7, "z-", ("#ff5a7a", "#4ae0e0")[k % 2], d=0.14, material="neon")
    slab(b, rect(x0 + 1.0, x1 - 1.0, z0 - 6.0, z1 - 1.0), roof + 1.8, 0.8, "#8a8f96", studs=True)
    # the office
    of = rect(102.0, 120.0, -208.0, -186.0)
    building(b, of, 0.0, 11.0, teal, t=1.2, roof_colour="#f6f0e2", floor_colour="#c8b8a0",
             doors={"z-": [(111.0, 117.0, 9.0)], "x+": [(-196.0, -190.0, 9.0)]},
             windows={"z-": [(103.6, 109.6, 3.2, 8.4)], "x-": [(-204.0, -192.0, 3.6, 8.4)]}, glass=True, lights=WARM, eave=1.4)
    threshold(b, of, "z-", (111.0, 117.0), t=1.2)
    threshold(b, of, "x+", (-196.0, -190.0), t=1.2)
    bx(b, 104.0, 107.0, 0.4, 3.8, -200.0, -190.0, WOOD, studs=True)
    b.box([110.0, 5.6, -187.36], [6.0, 3.0, 0.3], WOOD_DARK)
    for k in range(10):
        b.box([107.6 + (k % 5) * 1.2, 6.2 - (k // 5) * 1.3, -187.55], [0.4, 0.8, 0.1], "#e8c83a", material="metal", collide=False)
    b.box([111.0, 13.6, -207.4], [14.0, 2.6, 0.8], "#26242a")
    panel(b, 111.0, 13.6, -207.8, 13.4, 2.0, "z-", "#ff5a7a", sign_decal("OFFICE", "#26242a", "#ffb0c0", 6.7), d=0.12)
    supply_med(b, 106.0, 0.4, -204.6, "z+")
    # the machines, buzzing away to themselves
    for x, c, text in ((x0 + 5.0 * ROOM - 26.0, "#d8362c", "POP"), (x0 + 5.0 * ROOM - 20.6, "#2f6ad0", "ICE")):
        b.box([x, 4.6, z0 - 1.6], [4.4, 8.4, 2.6], c)
        panel(b, x, 5.6, z0 - 2.9, 3.4, 4.6, "z-", c, sign_decal(text, c, "#f6f8ff", 0.75 if text == "POP" else 2.5), d=0.1, material="neon")
    # the pool: turquoise tiles, a slide, chairs nobody has folded
    px0, px1, pz0, pz1 = POOL
    for facing, at, lo, hi in (("x-", px1, pz0, pz1), ("z+", pz0, px0, px1), ("z-", pz1, px0, px1)):
        n = max(1, int(round((hi - lo) / 8.0)))
        for k in range(n):
            a, c = lo + (hi - lo) * k / n, lo + (hi - lo) * (k + 1) / n
            m = (a + c) / 2.0
            x, z = (at, m) if facing[0] == "x" else (m, at)
            panel(b, x, -2.4, z, c - a, 4.6, facing, "#58c0c8", "whirligig_tiles", d=0.2, collide=True)
    for r in (rect(px0 - 2.0, px1 + 2.0, pz0 - 2.0, pz0), rect(px0 - 2.0, px1 + 2.0, pz1, pz1 + 2.0),
              rect(px0 - 2.0, px0, pz0, pz1), rect(px1, px1 + 2.0, pz0, pz1)):
        slab(b, r, 0.5, 0.5, "#f6f0e2", studs=True)
    b.box([200.0, -4.5, -217.0], [12.0, 0.12, 9.0], "#4a8a9a", collide=False, material="glass")
    for x, z, w, d in ((178.0, -212.0, 5.0, 3.0), (186.0, -223.0, 6.0, 2.6), (172.0, -219.0, 3.0, 4.0)):
        spill(b, x, -4.6, z, w, d, "#a8642e")
    bx(b, 206.0, 214.0, 2.6, 3.1, -219.6, -216.4, "#f6f0e2", studs=True)            # the board
    bx(b, 211.0, 214.0, 0.0, 2.6, -219.6, -216.4, teal)
    for k, (x, z) in enumerate(((166.0, -203.0), (174.0, -203.6), (182.0, -203.0), (222.0, -212.0))):
        c = ("#f4b83a", "#ef9a92", "#2f9a9e", "#f4b83a")[k]
        b.box([x, 1.2, z], [3.0, 0.5, 6.4], c, studs=True)
        b.box([x, 0.5, z], [2.4, 1.0, 5.4], "#c8ccd0")
        b.box([x, 2.6, z + 3.0], [3.0, 2.6, 0.5], c)
    b.cyl([190.0, 5.0, -203.0], [0.5, 10.0, 0.5], "#f6f0e2")
    b.add("sp_taper", [190.0, 10.2, -203.0], [9.0, 1.8, 9.0], "#ff5a7a", collide=False)
    car(b, 150.0, -201.0, "z", "#ef9a92")
    car(b, 232.0, -206.0, "z", "#5a8a5a")
    car(b, 246.0, -226.0, "x", "#d8d0c0")
    supply_ammo(b, 239.0, UP, -194.0, "x-")
    barrel_spot(b, 142.0, 0.0, -214.0)
    barrel_spot(b, 226.0, 0.0, -198.6)
    # the sign on the road: the arrow, the name (its lamps are a rig)
    for x in (112.0, 128.0):
        b.cyl([x, 11.0, -234.0], [1.4, 22.0, 1.4], "#f6f0e2")
        b.box([x, 0.8, -234.0], [3.4, 1.6, 3.4], CONCRETE)
    b.box([120.0, 26.0, -234.0], [26.0, 9.0, 1.6], "#26242a")
    for f, z in (("z-", -234.8), ("z+", -233.2)):
        panel(b, 120.0, 27.2, z, 24.0, 5.4, f, "#26242a", sign_decal("BREEZE INN", "#26242a", "#ff7a9a", 4.4), d=0.12, material="neon")
        panel(b, 120.0, 23.4, z, 18.0, 1.6, f, "#26242a", sign_decal("ROOMS WITH A VIEW OF IT", "#26242a", "#8af0f0", 11.2), d=0.12,
              material="neon")


def _motel_room(b: Area, a: float, y: float, k: int) -> None:
    """A room at the Breeze Inn: the bed, the lamp, the set, somebody's case."""
    quilt = ("#2f6ad0", "#f4b83a", "#8a4aa8", "#3a9a4a")[k]
    b.box([a + 17.4, y + 1.1, -172.8], [6.6, 2.2, 7.6], WOOD)
    b.box([a + 17.4, y + 2.5, -173.0], [6.8, 0.7, 7.4], quilt, studs=True)
    b.box([a + 17.4, y + 3.1, -170.4], [5.0, 0.6, 1.8], "#f6f0e2")
    b.box([a + 17.4, y + 3.4, -169.06], [7.2, 4.0, 0.4], WOOD_DARK)
    b.box([a + 12.2, y + 1.3, -170.2], [2.0, 2.6, 2.0], WOOD_DARK)
    b.box([a + 12.2, y + 3.5, -170.2], [1.1, 1.8, 1.1], "#ffdc9a", material="neon")
    b.box([a + 3.6, y + 1.5, -170.4], [4.6, 3.0, 2.2], WOOD_DARK)
    b.box([a + 3.6, y + 4.2, -170.4], [3.6, 2.4, 1.8], "#2a2a30")
    b.box([a + 3.6, y + 4.3, -171.34], [2.8, 1.7, 0.1], ("#9fd8ff", "#c8f0c0", "#ffd0a0", "#d0c0ff")[k], material="neon",
          collide=False)


def _visitors(b: Area) -> None:
    """The visitors' field: where the coach still stands, the ticket booth,
    the lemonade, the people who came to chase the weather; and the drive up
    from Route 9 under the arch, with a verse beside it."""
    bus(b, -46.0, -206.0, "x", "#e0a62a", 34.0, "HARROW SENIORS DAY OUT")
    car(b, -66.0, -190.0, "z", "#2f9a9e")
    car(b, -30.0, -190.0, "z", "#c8ccd0")
    car(b, 34.0, -190.0, "z", "#8a4aa8")
    # the storm chasers: a truck with half a weather station on it
    van(b, 60.0, -214.0, "x", "#f4f4f0", stripe="#e8742a", length=18.0, label="STORM CHASING IS SCIENCE", front=1)
    b.box([57.0, 8.9, -214.0], [8.0, 0.6, 5.0], "#8a9096", material="metal")
    b.cyl([54.6, 12.0, -214.0], [0.6, 6.0, 0.6], STEEL_DARK, material="metal")
    b.sphere([60.0, 10.6, -214.0], [4.2, 3.6, 4.2], "#f4f4f0", collide=False)
    for k, (x, z, c) in enumerate(((52.0, -206.6, "#3a9a4a"), (57.0, -205.6, "#2f6ad0"))):
        b.box([x, 1.2, z], [2.2, 0.4, 2.2], c)
        b.box([x, 0.5, z], [1.8, 1.0, 1.8], "#6a6e74", material="metal")
    # the ticket booth, and what it costs
    b.box([21.0, 4.4, -186.0], [8.0, 8.8, 8.0], "#d8362c")
    b.box([21.0, 9.4, -186.0], [10.4, 1.2, 10.4], "#f4e8cc")
    b.box([21.0, 10.8, -186.0], [6.4, 1.6, 6.4], "#d8362c")
    b.box([16.9, 5.4, -186.0], [0.3, 3.2, 5.0], "#ffdc9a", material="neon", collide=False)
    bx(b, 15.6, 17.0, 3.4, 3.9, -189.4, -182.6, WOOD)
    panel(b, 17.0, 8.0, -186.0, 7.4, 1.5, "x-", "#f4e8cc", sign_decal("ADMISSION  ONE THING YOU DONT NEED", "#f4e8cc", "#26242a", 4.9),
          d=0.12)
    for k, (dx, dz, c) in enumerate(((-3.0, -7.0, "#7ac0c8"), (0.4, -7.6, "#c87a3a"), (3.6, -6.8, "#8a4aa8"))):
        b.box([21.0 + dx, 1.0 + 0.4 * k, -186.0 + dz], [2.6, 2.0 + 0.8 * k, 2.4], c, studs=True)
    # lemonade and three tables
    b.box([-20.0, 1.8, -224.0], [9.0, 3.6, 3.4], "#f2b632", studs=True)
    for sx in (-4.0, 4.0):
        b.box([-20.0 + sx, 4.4, -223.0], [0.5, 8.8, 0.5], "#f6f0e2")
    for k in range(6):
        b.box([-24.0 + k * 1.6, 8.9 + (k % 2) * 0.02, -224.0], [1.6, 0.4, 5.4], "#f6f0e2" if k % 2 else "#f2b632")
    b.cyl([-21.6, 4.5, -224.0], [1.6, 1.8, 1.6], "#f8f0a0", material="glass", alpha=0.7)
    panel(b, -20.0, 2.0, -225.7, 7.0, 2.0, "z-", "#f2b632", sign_decal("LEMONADE", "#f2b632", "#26242a", 3.5), d=0.1)
    for x, z, c in ((38.0, -222.0, "#d8362c"), (-70.0, -224.0, "#2f9a9e"), (72.0, -190.0, "#3a9a4a")):
        b.box([x, 2.9, z], [7.0, 0.5, 3.4], c, studs=True)
        for sx in (-2.4, 2.4):
            b.box([x + sx, 1.35, z], [0.6, 2.7, 2.6], WOOD_DARK)
        for sz in (-3.0, 3.0):
            b.box([x, 1.5, z + sz], [7.0, 0.4, 1.4], c, studs=True)
            b.box([x, 0.65, z + sz], [5.0, 1.3, 0.6], WOOD_DARK)
    # the hoarding: it can be read from the interstate, and is meant to be
    for x in (46.0, 60.0, 74.0):
        b.box([x, 6.0, -234.4], [1.2, 12.0, 1.2], WOOD_DARK)
    b.box([60.0, 16.0, -234.4], [36.0, 11.0, 1.0], "#f4e8cc")
    panel(b, 60.0, 16.0, -234.9, 35.0, 10.0, "z-", "#f4e8cc", sign_decal("SEE THE GREAT LOUELLA  SHE TURNS", "#f4e8cc", "#b0221a", 3.5), d=0.12)
    panel(b, 60.0, 16.0, -233.9, 35.0, 10.0, "z+", "#f4e8cc", sign_decal("YOU ARE GOING THE WRONG WAY", "#f4e8cc", "#2f6ad0", 3.5), d=0.12)
    # the verse, a line at a time as you drive
    for k, line in enumerate(("IF THE WIND", "SHOULD CHANCE TO BLOW", "MIND YOUR HAT", "AND WATCH THEM GO")):
        sx = 1.0 if k % 2 else -1.0
        z = -232.0 + k * 14.0
        b.box([sx * 15.4, 2.4, z], [0.5, 4.8, 0.5], WOOD_DARK)
        b.box([sx * 15.4, 5.6, z], [6.8, 2.0, 0.4], "#d8362c", r=[0.0, math.pi, 0.0], decal=sign_decal(line, "#d8362c", "#f6f0e2", 3.4))
    # the arch (the bicycle wheels along the top of it turn: a rig)
    for sx in (-14.0, 14.0):
        b.box([sx, 9.0, -170.0], [2.4, 18.0, 2.4], "#2f7f86")
        b.box([sx, 0.8, -170.0], [4.4, 1.6, 4.4], "#b0a48e")
        for q in range(3):
            bolt_disc(b, sx, 4.4 + q * 3.4, -171.2, "z-", JEWELS[q], 1.3)
    b.box([0.0, 16.4, -170.0], [25.6, 4.6, 1.2], "#d8362c")
    letters(b, 0.0, 17.5, -170.6, "PIKES", 1.7, "#d8362c", "#ffe9a8", "z-", depth=0.12)
    letters(b, 0.0, 15.4, -170.6, "WHIRLIGIG HILL", 1.9, "#d8362c", "#ffe9a8", "z-", depth=0.12)
    panel(b, 0.0, 16.4, -169.4, 22.0, 3.0, "z+", "#d8362c", sign_decal("MIND HOW YOU GO", "#d8362c", "#ffe9a8", 7.3), d=0.12)
    # a rail round the field
    for axis, at, lo, hi in (("z", -84.0, -236.0, -180.0), ("z", 84.0, -236.0, -180.0), ("x", -179.6, -83.0, -20.0),
                             ("x", -179.6, 20.0, 83.0)):
        fence(b, axis, at, lo, hi, 0.0, "whirligig_rail", h=3.2, step=9.0, c="#c8a070")
    for x, z in ((-84.0, -179.6), (84.0, -179.6), (-19.6, -179.6), (19.6, -179.6)):
        lamp(b, x, z)
    barrel_spot(b, -8.0, 0.0, -198.0)
    barrel_spot(b, 78.0, 0.0, -224.0)
    supply_ammo(b, -76.0, 0.0, -212.0, "x+")


# ================================================================ the east side
CRIB = rect(190.0, 230.0, 32.0, 68.0)
LOFT2 = 13.4            # the crib barn's loft
PUMP = (190.0, 156.0)   # the wind pump by the pond


def hubcap(b, x: float, y: float, z: float, facing: str, r: float, c: str, k: int = 0) -> None:
    """A hub cap nailed to a wall: a dish, a rim, a badge."""
    ox, oz = OUT[facing]
    turn = [math.pi / 2.0, 0.0, 0.0] if oz else [0.0, 0.0, math.pi / 2.0]
    b.cyl([x + ox * 0.05, y, z + oz * 0.05], [r * 2, 0.1, r * 2], ("#d8dce2", "#b8bec6", "#e8e4d8")[k % 3], material="metal",
          r=turn, collide=False)
    b.cyl([x + ox * 0.1, y, z + oz * 0.1], [r * 1.1, 0.12, r * 1.1], c, material="metal" if k % 2 else "neon", r=turn, collide=False)


def _tunnel(b: Area, rng: random.Random) -> None:
    """The road through the headland, papered with eleven thousand miles of
    hub caps; the smooth ones turn when a wind comes through."""
    x0, x1, z0, z1 = TUNNEL
    h = 14.0
    plate(b, [rect(x0, x1, z0, z1)], 0.12, 0.6, "#8a7460", studs=True)
    for facing, at in (("z+", z0), ("z-", z1)):
        for k in range(6):
            a = x0 + 8.0 * k
            for lv, (ya, yb) in enumerate(((0.0, 6.9), (6.9, 13.6))):
                panel(b, a + 4.0, (ya + yb) / 2.0, at, 8.0, yb - ya, facing, "#4a5468" if (k + lv) % 2 else "#566076",
                      "whirligig_caps", d=0.3, collide=True)
        for k in range(12):
            x = x0 + 3.0 + k * 3.8 + rng.uniform(-0.6, 0.6)
            hubcap(b, x, rng.choice((8.2, 9.6, 11.2)), at + OUT[facing][1] * 0.3, facing, rng.uniform(0.9, 1.5),
                   rng.choice(JEWELS), k)
    plate(b, [rect(x0, x1, z0, z1)], h + 0.02, 0.4, "#3a3f4e")
    # hoops of light every few yards, amber going in, teal coming out
    for k in range(5):
        x = x0 + 5.0 + k * 9.5
        c = ("#ffb02e", "#ff7a3a", "#ff5a8a", "#8a7aff", "#3ae0d0")[k]
        b.box([x, h - 0.6, (z0 + z1) / 2.0], [0.7, 0.5, 15.0], c, material="neon", collide=False)
        for z in (z0 + 0.55, z1 - 0.55):
            b.box([x, 7.0, z], [0.7, 13.6, 0.5], c, material="neon")
    # the mouths: a stack of tyres either side, a sign over each
    for sx, x, text in ((-1.0, x0, "SOUND HORN"), (1.0, x1, "THANK YOU")):
        for z in (z0 - 2.0, z1 + 2.0):
            for lv in range(6):
                b.cyl([x + sx * 1.9, 0.75 + lv * 1.5, z], [3.6, 1.5, 3.6], "#26262a" if lv % 2 else "#33333a")
            b.cyl([x + sx * 1.9, 9.6, z], [2.4, 1.2, 2.4], "#f2b632")
        b.box([x + sx * 0.6, h + 1.4, (z0 + z1) / 2.0], [1.2, 3.0, 21.0], "#2f7f86")
        panel(b, x + sx * 1.2, h + 1.4, (z0 + z1) / 2.0, 16.0, 2.4, "x-" if sx < 0 else "x+", "#2f7f86",
              sign_decal(text, "#2f7f86", "#ffe9a8", 6.6), d=0.1)


def _bandstand(b: Area) -> None:
    """The headland: a stage for the band (who are rigs), benches cut from
    the bank, and stairs up to it from the lane."""
    y = TOPS[3]
    stage = rect(110.0, 142.0, -36.0, -14.0)
    slab(b, stage, y + 1.4, 1.4, "#b98449", studs=True)
    for facing, at, lo, hi in (("z+", stage[3], stage[0], stage[1]), ("z-", stage[2], stage[0], stage[1]),
                               ("x-", stage[0], stage[2], stage[3]), ("x+", stage[1], stage[2], stage[3])):
        n = int((hi - lo) / 5.5)
        for k in range(n):
            m = lo + (hi - lo) * (k + 0.5) / n
            x, z = (at, m) if facing[0] == "x" else (m, at)
            panel(b, x, y + 0.7, z, (hi - lo) / n, 1.36, facing, ("#d8362c", "#f4e8cc")[k % 2], d=0.1)
    # the shell behind them: five boards in a fan, a lamp on the end of each
    for k in range(7):
        x = 126.0 + (k - 3) * 4.4
        h = 13.0 - abs(k - 3) * 2.2
        b.box([x, y + 1.4 + h / 2.0, -35.2], [4.3, h, 0.8], ("#2f9a9e", "#f2b632", "#d8362c", "#f4e8cc", "#d8362c", "#f2b632", "#2f9a9e")[k])
        b.sphere([x, y + 1.4 + h + 0.5, -35.2], [1.0, 1.0, 1.0], "#fff0c0", material="neon", collide=False)
    # the benches, a row for each year they played
    for row in range(3):
        for sx in (-1.0, 1.0):
            b.box([126.0 + sx * 8.6, y + 0.9, -4.0 + row * 5.4], [13.0, 0.6, 2.2], ("#2f7f86", "#8a5a34", "#2f7f86")[row], studs=True)
            for q in (-5.0, 5.0):
                b.box([126.0 + sx * 8.6 + q, y + 0.3, -4.0 + row * 5.4], [0.8, 0.6, 1.8], WOOD_DARK)
    for x, z in ((106.0, -10.0), (146.0, -10.0), (106.0, 8.0), (146.0, 8.0)):
        lamp(b, x, z, y, 10.0)
    # from the east lane, one long stair through all three walls
    flight(b, "x", 172.0, 148.0, -20.0, -12.0, 0.0, y, "#c8b492", fill=0.0, rise=1.4, studs=True)
    for z in (-20.8, -12.0):
        for k in range(3):
            x = 170.0 - k * 8.0
            b.box([x - 1.0, TOPS[k] + 3.4, z + 0.4], [2.0, 6.8, 0.8], FIELDSTONE[k])
            b.box([x - 1.0, TOPS[k] + 7.0, z + 0.4], [2.4, 0.5, 1.2], COPING)
            bolt_disc(b, x, TOPS[k] + 5.4, z + 0.4, "x+", JEWELS[k], 0.9)
    supply_ammo(b, 113.4, y + 1.4, -32.0, "x+")
    supply_med(b, 139.4, y + 1.4, -32.6, "z+")
    barrel_spot(b, 104.0, y, -30.0)
    barrel_spot(b, 146.0, y, 2.0)


def _crib(b: Area) -> None:
    """The crib barn: drive a wagon in one side and out of the other between
    two walls of corn, or go up and sleep on it."""
    x0, x1, z0, z1 = CRIB
    red, slat = "#a8402e", "#c89a4a"
    slab(b, rect(x0, x1, 44.0, 56.0), 0.4, 0.4, "#b0804c", studs=True)
    for za, zc in ((z0, 44.0), (56.0, z1)):
        # the crib itself, full to the top
        bx(b, x0 + 0.6, x1 - 0.6, 0.0, 12.4, za + 0.6, zc - 0.6, "#e8b83a")
        for facing, at, lo, hi in (("z-", za + 0.6, x0 + 0.6, x1 - 0.6), ("z+", zc - 0.6, x0 + 0.6, x1 - 0.6),
                                   ("x-", x0 + 0.6, za + 0.6, zc - 0.6), ("x+", x1 - 0.6, za + 0.6, zc - 0.6)):
            n = max(1, int(round((hi - lo) / 7.6)))
            for k in range(n):
                a, c = lo + (hi - lo) * k / n, lo + (hi - lo) * (k + 1) / n
                m = (a + c) / 2.0
                x, z = (at, m) if facing[0] == "x" else (m, at)
                panel(b, x, 6.2, z, c - a, 12.4, facing, slat, "whirligig_crib", d=0.3, collide=True)
        for x in (x0 + 0.5, (x0 + x1) / 2.0, x1 - 0.5):
            for z in (za + 0.5, zc - 0.5):
                b.box([x, 6.2, z], [1.4, 12.4, 1.4], red)
    slab(b, CRIB, LOFT2, 1.0, "#a8743e", studs=True)
    for x in (x0 + 8.0, x1 - 8.0):
        b.box([x, 12.0, 50.0], [1.0, 0.8, 12.0], WOOD_DARK)
    strip_light(b, 210.0, 50.0, LOFT2 - 1.0, 14.0, "x", WARM)
    # the loft: board walls, a hay door at each end, a gambrel roof in steps
    t, top = 1.0, 22.4
    holed_wall(b, "x", z0 + t / 2.0, t, x0 + t, x1 - t, LOFT2, top, red, [(199.0, 205.0, 16.4, 20.4), (215.0, 221.0, 16.4, 20.4)], glass=True)
    holed_wall(b, "x", z1 - t / 2.0, t, x0 + t, x1 - t, LOFT2, top, red, [(199.0, 205.0, 16.4, 20.4), (215.0, 221.0, 16.4, 20.4)], glass=True)
    wall(b, "z", x0 + t / 2.0, t, z0, z1, LOFT2, top, red, gaps=[(45.0, 55.0, 21.6)])
    wall(b, "z", x1 - t / 2.0, t, z0, z1, LOFT2, top, red, gaps=[(45.0, 55.0, 21.6)])
    for facing, at in (("z-", z0), ("z+", z1)):
        for lo in (199.0, 215.0):
            frame_window(b, facing, at, lo, lo + 6.0, 16.4, 20.4, "#f6f0e2")
    for facing, at in (("x-", x0), ("x+", x1)):
        for a, c, ya, yb in ((44.2, 45.0, LOFT2, 22.3), (55.0, 55.8, LOFT2, 22.3), (45.0, 55.0, 21.6, 22.3)):
            panel(b, at, (ya + yb) / 2.0, (a + c) / 2.0, c - a, yb - ya, facing, "#f6f0e2", d=0.3, collide=True)
        panel(b, at + (1.2 if facing == "x+" else -1.2), 25.6, 50.0, 4.4, 4.4, facing, "#f6f0e2", "whirligig_quilt1", d=0.3, collide=True)
    for k, (inset, high, thick) in enumerate(((-1.4, 23.2, 0.8), (1.2, 25.6, 2.4), (3.8, 28.0, 2.4), (7.6, 29.4, 1.4), (11.4, 30.8, 1.4),
                                              (15.0, 32.0, 1.2))):
        slab(b, rect(x0 - 1.2, x1 + 1.2, z0 + inset, z1 - inset), high, thick, "#4a6a5a" if k % 2 else "#547464", studs=True)
    strip_light(b, 204.0, 50.0, top, 10.0, "z", WARM)
    strip_light(b, 218.0, 50.0, top, 10.0, "z", WARM)
    for x, z, w, d, h in ((196.0, 37.0, 8.0, 5.0, 2.8), (195.0, 36.6, 5.0, 4.0, 5.6), (224.0, 62.0, 8.0, 6.0, 2.8), (226.0, 38.0, 5.0, 8.0, 2.8),
                          (212.0, 63.6, 6.0, 4.0, 2.8)):
        b.box([x, LOFT2 + h - 1.4, z], [w, 2.8, d], "#e0bc58", studs=True)
    supply_ammo(b, 200.0, LOFT2, 63.6, "z-")
    # the way up, on the lane side, and hay to land on at the other
    flight(b, "z", 78.0, 58.0, 184.0, x0, 0.0, LOFT2, "#a8743e", fill=0.0, rise=1.35, studs=True)
    slab(b, rect(184.0, x0, 44.4, 58.0), LOFT2, 1.0, "#a8743e", studs=True)
    for z in (45.0,):
        b.box([184.6, 6.2, z], [1.0, 12.4, 1.0], WOOD_DARK)
    bx(b, 183.6, 184.0, LOFT2, LOFT2 + 2.8, 44.4, 58.0, "#f6f0e2")
    bx(b, 184.0, x0, LOFT2, LOFT2 + 2.8, 44.0, 44.4, "#f6f0e2")
    for k in range(10):
        yy = LOFT2 * (k + 1) / 10.0
        bx(b, 183.6, 184.0, yy, yy + 2.8, 76.0 - 2.0 * k, 78.0 - 2.0 * k, "#f6f0e2" if k % 2 else "#e8dcc0")
    for x, z, h in ((234.0, 47.0, 2.8), (234.0, 53.0, 2.8), (234.4, 50.0, 5.6)):
        b.box([x, h - 1.4, z], [5.0, 2.8, 5.6], "#e0bc58", studs=True)
    # the wagon that brings it
    b.box([176.0, 2.8, 34.0], [6.0, 0.6, 10.0], WOOD, studs=True)
    for sx in (-2.8, 2.8):
        b.box([176.0 + sx, 3.9, 34.0], [0.4, 1.6, 10.0], "#2f7f86")
        for z in (30.6, 37.4):
            wheel(b, 176.0 + sx * 1.14, 1.9, z, 1.9, False, "#d8362c")
    b.box([176.0, 3.5, 34.0], [5.0, 1.0, 9.0], "#e8b83a", studs=True)
    ghost(b, 172.8, 179.2, 0.0, 2.6, 29.0, 39.0)
    barrel_spot(b, 186.0, 0.0, 28.0)
    barrel_spot(b, 210.0, 0.4, 46.0)
    lamp(b, 183.0, 26.0)


def corn_rows() -> List[Tuple[float, float, float]]:
    """(from x, to x, z) of every stretch of standing corn: rows along the
    furrows, with a clearing in the middle and a way through each."""
    out = []
    for q in range(16):
        z = CORN[2] + 6.0 + 8.0 * q
        if -51.0 < z < -29.0 or z > 18.0:
            continue
        cuts = ((186.0, 206.0), (212.0, 236.0), (243.0, 264.0)) if q % 2 else ((190.0, 218.0), (225.0, 246.0), (252.0, 266.0))
        for a, c in cuts:
            if abs(z + 80.0) < 11.0 and a < 236.0 and c > 212.0:          # the scarecrow's clearing
                if a < 206.0:
                    out.append((a, 210.0, z))
                if c > 240.0:
                    out.append((238.0, c, z))
                continue
            out.append((a, c, z))
    return out


def _corn(b: Area) -> None:
    """The corn, high as a horse and planted for getting lost in.  What you
    push against is here; what waves over the top of it is a rig."""
    tops = []
    for a, c, z in corn_rows():
        n = max(1, int(round((c - a) / 8.0)))
        for k in range(n):
            u0, u1 = a + (c - a) * k / n, a + (c - a) * (k + 1) / n
            allround(b.box([(u0 + u1) / 2.0, 3.4, z], [u1 - u0, 5.8, 1.5], "#5a7a2a" if (k + int(z)) % 2 else "#648634",
                           decal="whirligig_corn"))
            tops.append([round((u0 + u1) / 2.0, 2), 6.2, z])
    b.rig("whirligig_corn", (CORN[0] + CORN[1]) / 2.0, 0.0, (CORN[2] + CORN[3]) / 2.0, 0.0, tops_path=tops, radius=80.0)
    # posts at the lane's edge, with what the crows think of it
    for x in (184.0, 206.0, 228.0, 250.0):
        for z in (-49.4, -30.6):
            b.box([x, 2.2, z], [0.8, 4.4, 0.8], WOOD_DARK)
            bolt_disc(b, x - 0.4, 3.6, z, "x-", JEWELS[0], 0.7, ring=False)
    b.box([182.0, 4.0, -53.0], [0.7, 8.0, 0.7], WOOD_DARK)
    wall_sign(b, 181.6, 7.4, -53.0, 7.4, 2.4, sign_decal("THE CORN IS LISTENING", "#f2b632", "#26221e", 3.1), "x-", "#f2b632")
    barrel_spot(b, 262.0, 0.0, -40.0)
    supply_ammo(b, 214.0, 0.6, -80.0, "x+")


def _pond(b: Area) -> None:
    """The pond, the pump that fills it, a jetty and a boat with nobody in
    it."""
    px, pz, rx, rz = POND
    jx = 206.0
    slab(b, rect(180.0, jx, 129.0, 135.0), 0.7, 0.5, "#b98a58", studs=True)
    for x in (188.0, 196.0, 204.6):
        for z in (129.4, 134.6):
            b.box([x, -0.4, z], [0.8, 4.8, 0.8], WOOD_DARK)
    b.box([204.0, 1.7, 131.0], [2.6, 2.0, 2.0], "#2f6ad0", studs=True)            # a tackle box
    supply_med(b, 184.6, 0.7, 134.0, "z-")
    # reeds round the far shore, stones on the near one, pads on the water
    for k in range(15):
        a = -0.9 + k * 0.21
        x, z = px + math.cos(a) * rx * 0.93, pz + math.sin(a) * rz * 0.93
        h = 3.2 + (k * 7 % 4) * 0.7
        b.box([x, h / 2.0 - 1.4, z], [1.6, h, 1.6], ("#6a8a2e", "#7a9a3a", "#5a7a2a")[k % 3])
        b.box([x + 0.4, h - 1.2, z], [0.5, 1.6, 0.5], "#7a4a2a")
    b.rig("whirligig_pads", px, -0.62, pz, 0.0, radius=60.0,
          points=[[px + dx, -0.62, pz + dz] for dx, dz in ((-10.0, 14.0), (-4.0, 20.0), (12.0, -16.0), (18.0, -9.0), (4.0, 24.0), (22.0, 6.0),
                                                           (-14.0, 8.0), (8.0, 19.0))])
    for x, z, s in ((186.0, 116.0, 1.0), (190.0, 111.0, 0.8), (258.0, 160.0, 1.1), (264.0, 154.0, 0.7)):
        b.box([x, 1.0 * s, z], [4.6 * s, 2.4 * s, 3.8 * s], "#a09888", studs=True)
    # the wind pump: four legs, three decks of braces, a tank (its wheel: a rig)
    mx, mz = PUMP
    steel = "#c8ccd0"
    for k in range(4):
        w = 5.0 - k * 0.9
        for sx in (-1.0, 1.0):
            for sz in (-1.0, 1.0):
                b.box([mx + sx * w, 5.0 + 10.0 * k, mz + sz * w], [0.8, 10.0, 0.8], steel, material="metal")
        for sx in (-1.0, 1.0):
            b.box([mx, 9.7 + 10.0 * k, mz + sx * w], [2 * w + 0.8, 0.6, 0.6], steel, material="metal")
            b.box([mx + sx * w, 9.7 + 10.0 * k, mz], [0.6, 0.6, 2 * w - 0.8], steel, material="metal")
    b.box([mx, 40.4, mz], [6.4, 0.8, 6.4], WOOD, studs=True)
    b.cyl([mx, 4.6, mz], [0.7, 9.2, 0.7], STEEL_DARK, material="metal")
    b.box([mx, 0.6, mz], [3.0, 1.2, 3.0], CONCRETE)
    b.cyl([mx + 10.0, 1.6, mz - 9.0], [8.6, 3.2, 8.6], "#8a9096", material="metal")
    b.cyl([mx + 10.0, 3.0, mz - 9.0], [7.6, 0.3, 7.6], WATER, collide=False)
    b.box([mx + 4.6, 3.9, mz - 4.6], [0.5, 0.5, 0.5], STEEL_DARK, collide=False)
    barrel_spot(b, 182.0, 0.0, 168.0)


# ================================================================ the north side
CHAPEL = rect(118.0, 172.0, 226.0, 254.0)
CY = CHAPEL_Y + 0.4     # its floor
CTOP = 19.0             # the top of its walls


def bottles(b, facing: str, at: float, lo: float, hi: float, y0: float, y1: float, rows: int,
            gaps: Sequence[Tuple[float, float, float]] = (), seed: int = 0, step: float = 6.4) -> None:
    """A wall of bottles laid in mortar, lit from the other side; a timber
    between one panel and the next."""
    n = max(1, int(round((hi - lo) / step)))
    for k in range(n):
        a, c = lo + (hi - lo) * k / n, lo + (hi - lo) * (k + 1) / n
        for r in range(rows):
            ya, yb = y0 + (y1 - y0) * r / rows, y0 + (y1 - y0) * (r + 1) / rows
            u0, u1 = a, c
            for g0, g1, head in gaps:
                if u0 < g1 and u1 > g0 and ya < head:
                    if yb <= head + 0.2:
                        if u0 >= g0 - 0.01 and u1 <= g1 + 0.01:
                            u1 = u0
                        elif u0 < g0:
                            u1 = min(u1, g0)
                        else:
                            u0 = max(u0, g1)
                    else:
                        ya = head
            if u1 - u0 < 0.6:
                continue
            m = (u0 + u1) / 2.0
            x, z = (at, m) if facing[0] == "x" else (m, at)
            panel(b, x, (ya + yb) / 2.0, z, u1 - u0, yb - ya, facing, "#2a2430", "whirligig_glass%d" % (1 + (k * 2 + r + seed) % 3),
                  d=0.09, material="neon")


def _chapel(b: Area) -> None:
    """The bottle chapel: sixty thousand bottles, one bell cut from a gas
    cylinder, and a window that goes round.  He built it for the one Sunday
    a year when it is too still for anything else."""
    x0, x1, z0, z1 = CHAPEL
    t, wood, lime = 1.2, "#5a4030", "#e8e0d0"
    base = CHAPEL_Y
    doors = {"x-": [(235.0, 245.0, CY + 10.4)], "z-": [(160.0, 167.0, CY + 8.6)], "z+": [(160.0, 167.0, CY + 8.6)]}
    slab(b, rect(x0, x1, z0, z1), CY, 0.4, "#8a7a8a", studs=True)
    room_walls(b, CHAPEL, t, CY, CTOP, "#3a3240", doors=doors)
    # glass both sides of every wall, floor to eaves
    lo_z, hi_z, lo_x, hi_x = z0 + t, z1 - t, x0 + t, x1 - t
    y0, y1 = CY + 1.2, CTOP - 0.8
    west, side = [(234.0, 246.0, CY + 11.4)], [(159.0, 168.0, CY + 9.6)]
    bottles(b, "x-", x0, z0, z1, y0, y1, 3, west, 0, 5.6)
    bottles(b, "x+", x0 + t, lo_z, hi_z, y0, y1, 3, west, 1, 5.2)
    bottles(b, "x+", x1, z0, z1, y0, y1, 3, (), 2, 5.6)
    bottles(b, "x-", x1 - t, lo_z, hi_z, y0, y1, 3, (), 0, 5.2)
    for facing, at, seed in (("z-", z0, 1), ("z+", z1, 2)):
        bottles(b, facing, at, x0, x1, y0, y1, 3, side, seed, 6.0)
        bottles(b, "z+" if facing == "z-" else "z-", at + (t if facing == "z-" else -t), lo_x, hi_x, y0, y1, 3, side, seed + 1, 6.0)
    # a stone foot, a timber plate, posts on the outside
    for facing, at, lo, hi, gaps in (("x-", x0, z0, z1, (235.0, 245.0)), ("x+", x1, z0, z1, None), ("z-", z0, x0, x1, (160.0, 167.0)),
                                     ("z+", z1, x0, x1, (160.0, 167.0))):
        spans = [(lo, gaps[0] - 1.0), (gaps[1] + 1.0, hi)] if gaps else [(lo, hi)]
        for a, c in spans:
            m = (a + c) / 2.0
            x, z = (at, m) if facing[0] == "x" else (m, at)
            panel(b, x, base + 0.8, z, c - a, 1.6, facing, "#a89880", d=0.5, collide=True)
        m = (lo + hi) / 2.0
        x, z = (at, m) if facing[0] == "x" else (m, at)
        panel(b, x, CTOP - 0.4, z, hi - lo, 0.8, facing, wood, d=0.4)
        n = 4 if facing[0] == "z" else 2
        for k in range(n + 1):
            u = lo + (hi - lo) * k / n
            if gaps and gaps[0] - 1.4 < u < gaps[1] + 1.4:
                continue
            x, z = (at, u) if facing[0] == "x" else (u, at)
            panel(b, x, (base + CTOP) / 2.0, z, 1.0, CTOP - base, facing, wood, d=0.7, collide=True)
        if gaps:
            head = CY + (10.4 if facing == "x-" else 8.6)
            for a, c, ya, yb in ((gaps[0] - 1.0, gaps[0], base, head + 1.0), (gaps[1], gaps[1] + 1.0, base, head + 1.0),
                                 (gaps[0], gaps[1], head, head + 1.0)):
                m = (a + c) / 2.0
                x, z = (at, m) if facing[0] == "x" else (m, at)
                panel(b, x, (ya + yb) / 2.0, z, c - a, yb - ya, facing, lime, d=0.6, collide=True)
    # steps at the side doors
    for z in (z0 - 1.2, z1 + 1.2):
        slab(b, rect(159.0, 168.0, z - 1.2, z + 1.2), base + 0.2, 0.2, "#a89880", studs=True)
    # the roof: steep, in shingled steps, ribs showing inside
    n = 8
    for k in range(n):
        inset = -1.6 + 1.95 * k
        slab(b, rect(x0 - 1.4, x1 + 1.4, z0 + inset, z1 - inset), CTOP + 1.0 + 1.9 * k, 1.0 if k == 0 else 1.9,
             "#7a3a5a" if k % 2 else "#87446a", studs=True)
    for x in (130.0, 142.0, 154.0, 166.0):
        b.box([x, CTOP - 0.4, 240.0], [1.0, 0.8, z1 - z0 - 2 * t], wood, collide=False)
        for sz in (-1.0, 1.0):
            b.box([x, CTOP - 3.6, 240.0 + sz * 10.6], [0.8, 0.8, 9.0], wood, r=[sz * 0.8, 0.0, 0.0], collide=False)
    for x in (136.0, 148.0):
        strip_light(b, x, 240.0, CTOP, 6.0, "z", "#ffd9a0")
    # the bell tower over the west door
    tx0, tx1, tz0, tz1 = 106.0, 118.0, 234.0, 246.0
    room_walls(b, rect(tx0, tx1, tz0, tz1), 1.2, base, 34.0, "#8a7a6a",
               doors={"x-": [(236.0, 244.0, CY + 10.0)], "x+": [(235.0, 245.0, CY + 11.4)]})
    slab(b, rect(tx0, tx1, tz0 + 1.2, tz1 - 1.2), CY, 0.4, "#8a7a8a", studs=True)
    slab(b, rect(tx0 + 1.2, tx1 - 1.2, tz0 + 1.2, tz1 - 1.2), 16.0, 1.0, wood)
    b.box([112.0, 14.85, 240.0], [4.0, 0.4, 4.0], "#ffd9a0", material="neon", collide=False)
    for facing, at in (("x-", tx0), ("z-", tz0), ("z+", tz1)):
        for lv, (ya, yb) in enumerate(((14.4, 23.4), (24.4, 32.6))):
            m = 240.0 if facing == "x-" else 112.0
            x, z = (at, m) if facing == "x-" else (m, at)
            panel(b, x, (ya + yb) / 2.0, z, 9.6, yb - ya, facing, "#2a2430", "whirligig_glass%d" % (1 + lv), d=0.09, material="neon")
        for y in (13.6, 23.9, 33.4):
            m = 240.0 if facing == "x-" else 112.0
            x, z = (at, m) if facing == "x-" else (m, at)
            panel(b, x, y, z, 12.0, 0.9, facing, wood, d=0.5)
    slab(b, rect(tx0 - 0.8, tx1 + 0.8, tz0 - 0.8, tz1 + 0.8), 35.0, 1.0, lime, studs=True)
    for sx in (-5.6, 5.6):
        for sz in (-5.6, 5.6):
            b.box([112.0 + sx, 39.4, 240.0 + sz], [1.2, 8.8, 1.2], lime)
    slab(b, rect(tx0 - 0.8, tx1 + 0.8, tz0 - 0.8, tz1 + 0.8), 44.8, 1.0, "#7a3a5a")
    b.cone([112.0, 52.8, 240.0], [13.0, 16.0, 13.0], "#87446a", collide=False)
    b.cyl([112.0, 62.4, 240.0], [0.5, 4.0, 0.5], "#d8b04a", material="metal", collide=False)
    b.box([112.0, 43.4, 240.0], [11.0, 0.8, 0.8], wood)
    # inside: pews made of tailgates, a cable drum for a table, candles in jars
    for k in range(5):
        for sz in (-1.0, 1.0):
            x, z = 126.0 + k * 6.6, 240.0 + sz * 7.4
            c = ("#d8362c", "#2f9a9e", "#f2b632", "#3a7ac8", "#e8742a")[k]
            b.box([x, CY + 1.4, z], [2.0, 0.5, 8.4], c, studs=True)
            b.box([x - 1.2, CY + 2.4, z], [0.4, 2.6, 8.4], c)
            for q in (-3.4, 3.4):
                b.box([x, CY + 0.6, z + q], [1.6, 1.15, 0.6], WOOD_DARK)
    slab(b, rect(158.0, 170.8, 233.6, 246.4), CY + 0.9, 0.9, "#a89880", studs=True)
    b.cyl([164.6, CY + 1.3, 240.0], [6.4, 0.8, 6.4], WOOD)
    b.cyl([164.6, CY + 2.6, 240.0], [3.0, 1.8, 3.0], WOOD_DARK)
    b.cyl([164.6, CY + 3.8, 240.0], [6.4, 0.7, 6.4], WOOD)
    for k in range(5):
        a = k * 1.257
        b.cyl([164.6 + math.cos(a) * 2.0, CY + 4.7, 240.0 + math.sin(a) * 2.0], [0.7, 1.1, 0.7], ("#9fe0ff", "#ffd08a", "#a8f0b0", "#ffb0c0", "#fff0c0")[k],
              material="neon")
    supply_med(b, 168.4, CY + 0.9, 236.0, "x-")
    supply_ammo(b, 156.6, CY, 250.6, "z-")
    _bottle_garden(b)


def _bottle_garden(b: Area) -> None:
    """Outside the chapel: trees that grow bottles, a wall to sit on, and
    under the oldest of them a small whirligig that has never been known to
    stop."""
    glass = ("#3a8aff", "#4ac0ff", "#2ee0a0", "#ffb02e", "#8a6aff", "#ff6a5a")
    for k, (x, z, s) in enumerate(((112.0, 218.0, 1.0), (134.0, 217.0, 1.15), (152.0, 218.0, 0.95), (177.0, 236.0, 1.1), (130.0, 264.0, 1.1),
                                   (154.0, 264.0, 1.0))):
        y = CHAPEL_Y
        b.box([x, y + 4.9 * s, z], [1.1, 9.8 * s, 1.1], "#6a4c34")
        for q in range(6):
            a, up = q * 1.05 + k, 4.6 + q * 0.75
            along_x = q % 2 == 0
            sgn = 1.0 if (q // 2) % 2 else -1.0
            ln = 3.0 - q * 0.22
            bxs = [ln, 0.35, 0.35] if along_x else [0.35, 0.35, ln]
            cx = x + (sgn * (ln / 2.0 + 0.4) if along_x else 0.0)
            cz = z + (0.0 if along_x else sgn * (ln / 2.0 + 0.4))
            b.box([cx, y + up * s + 1.4, cz], bxs, "#6a4c34", collide=False)
            ex = x + (sgn * (ln + 0.3) if along_x else 0.0)
            ez = z + (0.0 if along_x else sgn * (ln + 0.3))
            b.cyl([ex, y + up * s + 2.1, ez], [0.9, 1.7, 0.9], glass[(q + k) % 6], material="neon", collide=False)
        b.cyl([x, y + 9.8 * s + 0.9, z], [0.9, 1.8, 0.9], glass[k % 6], material="neon")
    # her place: a stone, a bench, the little one (a rig)
    gx, gz = 177.0, 258.0
    slab(b, rect(gx - 4.0, gx + 3.0, gz - 4.4, gz + 4.4), CHAPEL_Y + 0.5, 0.5, "#a89880", studs=True)
    b.box([gx + 1.6, CHAPEL_Y + 2.7, gz], [1.0, 4.4, 5.0], "#c8c0b0")
    panel(b, gx + 1.1, CHAPEL_Y + 3.0, gz, 4.6, 3.4, "x-", "#c8c0b0", sign_decal("LOUELLA PIKE  STILL TURNING", "#c8c0b0", "#4a4038", 1.35), d=0.1)
    bench(b, 171.0 + 6.0 - 11.0, 261.0, "x", "#2f7f86", y=CHAPEL_Y)
    for x, z in ((108.0, 230.0), (108.0, 250.0)):
        lamp(b, x, z, CHAPEL_Y)
    barrel_spot(b, 148.0, CHAPEL_Y, 259.0)


def _orchard(b: Area, rng: random.Random) -> None:
    """The orchard: seven rows of apples nobody picked, ladders, hives."""
    reds = ("#d8362c", "#e8b83a", "#c82a3a")
    for i in range(7):
        for j in range(2):
            x, z = -46.0 + i * 17.6 + (4.0 if j else 0.0), 249.0 + j * 17.0
            s = rng.uniform(0.9, 1.15)
            b.cyl([x, 6.4 * s, z], [1.5 * s, 12.8 * s, 1.5 * s], "#6a4c34")
            c = ("#5f8a2e", "#6e962e", "#8a9a30")[(i + j) % 3]
            b.box([x, 9.0 * s, z], [9.0 * s, 5.4 * s, 9.0 * s], c, collide=False)
            b.box([x, 12.6 * s, z], [5.6 * s, 2.6 * s, 5.6 * s], c, collide=False)
            for q in range(4):
                a = q * 1.57 + i
                b.box([x + math.cos(a) * 4.5 * s, 7.4 * s + (q % 2) * 2.2, z + math.sin(a) * 4.5 * s], [0.9, 0.9, 0.9], reds[(q + i) % 3], collide=False)
    for x, z in ((-20.0, 258.0), (16.0, 256.0), (50.0, 258.6)):
        b.box([x, 1.0, z], [4.0, 2.0, 3.0], WOOD_LIGHT)
        b.box([x, 2.1, z], [3.4, 0.4, 2.4], "#d8362c", studs=True)
    for k in range(4):                                              # the hives
        x = -52.0 + k * 0.0
        z = 256.0 + k * 5.0
        b.box([x, 0.6, z], [3.4, 1.2, 3.0], WOOD_DARK)
        b.box([x, 2.6, z], [3.0, 2.8, 2.8], ("#f6f0e2", "#ffd8a0", "#cfe6f0", "#f6e0e6")[k])
        b.box([x, 4.2, z], [3.6, 0.4, 3.4], "#9aa0a8", material="metal")
    lamp(b, -8.0, 239.0)
    lamp(b, 40.0, 239.0)
    barrel_spot(b, 30.0, 0.0, 262.0)


def _resting(b: Area) -> None:
    """The resting field: where the ones that are worn out are put.  They
    are not broken."""
    x0, x1, z0, z1 = RESTING
    for axis, at, lo, hi in (("x", z0 + 1.0, x0 + 1.0, -234.0), ("x", z0 + 1.0, -222.0, x1 - 1.0), ("z", x1 - 1.0, z0 + 1.0, 222.0),
                             ("z", x1 - 1.0, 234.0, z1 - 1.0)):
        fence(b, axis, at, lo, hi, 0.0, "whirligig_rail", h=3.2, c="#c8a070")
    # a great wheel half sunk in the grass, one leaning on it, one lying down
    b.add("ring", [-246.0, 3.0, 244.0], [22.0, 2.0, 22.0], "#8a4a3a", r=[math.pi / 2.0, 0.5, 0.0], collide=False)
    for k in range(4):
        b.box([-246.0, 3.0, 244.0], [20.0, 0.5, 0.5], "#a8743e", r=[0.0, 0.5, k * 0.785], collide=False)
    ghost(b, -254.0, -238.0, 0.0, 9.0, 240.6, 247.4)
    b.box([-214.0, 1.2, 246.0], [18.0, 1.2, 4.0], "#2f9a9e", r=[0.0, 0.0, 0.05], collide=False)
    b.box([-214.0, 1.6, 246.0], [4.0, 1.2, 18.0], "#d8c8a0", r=[0.04, 0.0, 0.0], collide=False)
    ghost(b, -223.0, -205.0, 0.0, 2.0, 244.0, 248.0)
    ghost(b, -216.0, -212.0, 0.0, 2.0, 237.0, 255.0)
    b.cyl([-214.0, 2.4, 246.0], [3.0, 1.4, 3.0], "#e8b83a", material="metal")
    # a goose with one wing, a sawyer without his friend, an umbrella
    for x, z, h in ((-206.0, 214.0, 9.0), (-244.0, 216.0, 10.0), (-226.0, 226.0, 11.0)):
        b.cyl([x, h / 2.0, z], [1.0, h, 1.0], "#8a7a66")
        b.box([x, 0.5, z], [3.0, 1.0, 3.0], "#a09080")
    b.box([-206.0, 10.0, 214.0], [2.2, 2.2, 6.0], "#f4e8cc", collide=False)
    b.box([-206.0, 12.0, 216.8], [1.0, 3.4, 1.0], "#f4e8cc", collide=False)
    b.box([-206.0, 13.4, 217.8], [0.8, 0.8, 1.8], "#e8742a", collide=False)
    b.box([-203.6, 10.4, 213.6], [3.4, 0.3, 3.6], "#c8b898", r=[0.0, 0.0, -0.5], collide=False)
    b.box([-244.0, 11.6, 216.0], [2.0, 3.4, 1.4], "#d8362c", collide=False)
    b.box([-244.0, 14.1, 216.0], [1.6, 1.6, 1.6], "#d8b48a")
    b.box([-242.0, 12.4, 216.0], [3.4, 0.6, 0.6], "#d8b48a", collide=False)
    for x, z, text, f in ((-228.0, 193.6, "RESTING", "z-"), (-189.6, 228.0, "DO NOT OIL", "x+")):
        b.box([x, 2.6, z], [0.7, 5.2, 0.7], WOOD_DARK)
        wall_sign(b, x, 6.4, z, 8.0, 2.4, sign_decal(text, "#f4e8cc", "#7a4a5a", 3.3), f, "#f4e8cc")
    supply_ammo(b, -258.0, 0.0, 212.0, "x+")
    barrel_spot(b, -212.0, 0.0, 204.0)


# ============================================================= the scrap valley
def crushed(b, x: float, y: float, z: float, c: str, k: int = 0, along: str = "x") -> None:
    """A motor car, after the press: a cube with a bumper in it."""
    w, d = (7.0, 5.4) if along == "x" else (5.4, 7.0)
    b.box([x, y + 1.6, z], [w, 3.2, d], c, material="metal", studs=True)
    ox, oz = ((w / 2.0 + 0.05, 0.0) if along == "x" else (0.0, d / 2.0 + 0.05))
    b.box([x + ox, y + 1.1, z + oz], [0.1, 0.7, d - 0.8] if along == "x" else [w - 0.8, 0.7, 0.1], "#d8dce2", material="metal", collide=False)
    if k % 2:
        b.box([x + ox, y + 2.3, z + oz], [0.1, 0.6, 0.9] if along == "x" else [0.9, 0.6, 0.1], "#ffb02e", material="neon", collide=False)


def _valley(b: Area, rng: random.Random) -> None:
    """The scrap valley: fifty years of other people's rubbish, sorted by
    somebody who meant to use all of it.  Streets between the piles, a
    trestle over the top, and the belt that carries it off into the hill."""
    y = VALLEY_Y
    # streets: walls of pressed cars three high, with ways through
    reds = ("#b8483a", "#3a6a9a", "#c8a03a", "#4a8a6a", "#8a8f96", "#a85a7a", "#d8d0c0", "#e07a3a")
    n = 0
    for x, zs, tall in ((-240.0, (-40.0, -32.8, -25.6, -4.0, 3.2), 3), (-206.0, (6.0, 13.2, 20.4, 42.0), 2),
                        (-222.0, (60.0, 67.2), 3), (-206.0, (118.0, 125.2, 132.4), 3), (-248.0, (96.0, 103.2), 2)):
        for z in zs:
            for lv in range(tall if (n % 4) != 3 else tall - 1):
                crushed(b, x + rng.uniform(-0.25, 0.25), y + 3.2 * lv, z, reds[(n + lv * 3) % 8], n + lv, "z")
            n += 1
    # the bicycles: a heap you can lose a wheel in
    hx, hz = -250.0, 34.0
    slab(b, rect(hx - 8.0, hx + 8.0, hz - 9.0, hz + 9.0), y + 1.6, 1.6, "#6e5a48", studs=True)
    slab(b, rect(hx - 6.0, hx + 5.0, hz - 6.0, hz + 7.0), y + 3.6, 2.0, "#7a6450", studs=True)
    slab(b, rect(hx - 4.0, hx + 2.0, hz - 3.6, hz + 4.0), y + 5.4, 1.8, "#6e5a48", studs=True)
    for k in range(13):
        a = k * 2.4
        r = 2.4 + (k % 4) * 1.7
        wy = y + 1.6 + (6.2 - r) * 0.62 + 1.0
        b.add("ring", [hx + math.cos(a) * r, wy, hz + math.sin(a) * r], [3.6, 0.5, 3.6],
              ("#26262a", "#8a8f96", "#26262a")[k % 3], r=[1.2 + (k % 3) * 0.3, a, 0.4], collide=False)
    # the sign pile, the fan blades, the pipes: each in its bay of sleepers
    for k, (bz, c) in enumerate(((-14.0, "#c8ccd2"), (148.0, "#8a5a3a"))):
        for lv in range(2):
            bx(b, -260.0, -250.0, y + lv * 1.4, y + 1.4 + lv * 1.4, bz - 7.0, bz - 6.0, "#4a3a2c")
            bx(b, -260.0, -250.0, y + lv * 1.4, y + 1.4 + lv * 1.4, bz + 6.0, bz + 7.0, "#4a3a2c")
    for k in range(5):
        slab(b, rect(-260.0 + k * 0.3, -251.0 - k * 1.2, -19.4 + k, -8.6 - k), y + 1.0 + k * 0.9, 1.0 if k == 0 else 0.9, PLATES[k], studs=False,
             material="metal")
    panel(b, -255.6, y + 5.0, -8.9, 4.4, 4.4, "z+", "#c8ccd2", "whirligig_s_stop", d=0.3, collide=True)
    ghost(b, -259.0, -252.0, y + 1.0, y + 6.8, -8.8, -8.4)
    for k in range(8):
        lv = 0 if k < 4 else (1 if k < 7 else 2)
        q = k if k < 4 else (k - 4 if k < 7 else 0)
        b.cyl([-258.4 + q * 2.4 + lv * 1.2, y + 1.2 + lv * 2.1, 148.0], [2.3, 10.4, 2.3], ("#a85a3a", "#8a8f96", "#3a8a7a")[k % 3], material="metal",
              r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    ghost(b, -259.6, -250.0, y, y + 2.4, 142.8, 153.2)
    ghost(b, -258.4, -251.6, y + 2.4, y + 4.4, 142.8, 153.2)
    # a wall of iceboxes, every one of them with its door on
    for k in range(6):
        c = ("#f4f0e6", "#9ad0c8", "#f0d890", "#f4b8b0", "#d8dce0", "#a8c8e0")[k]
        z = 24.0 + k * 3.6
        b.box([-191.4, y + 3.7, z], [3.4, 7.4, 3.4], c)
        b.box([-193.16, y + 4.6, z + 1.0], [0.12, 1.6, 0.3], STEEL, material="metal", collide=False)
        b.box([-193.14, y + 5.2, z], [0.08, 0.12, 3.0], "#6a6e74", collide=False)
    # the baths, with a good deal of rain in them
    for k, (x, z) in enumerate(((-196.0, 140.0), (-200.0, 148.0), (-194.0, 155.0))):
        b.box([x, y + 1.3, z], [7.0, 2.6, 3.6], ("#f4f0e6", "#f4b8b0", "#9ad0c8")[k])
        b.box([x, y + 2.64, z], [6.0, 0.1, 2.6], "#4a8a9a", collide=False)
    # the press: a hopper, a ram, a stair to look in from
    slab(b, rect(-236.0, -222.0, 22.0, 34.0), y + 2.0, 2.0, "#8a8f96", studs=True)
    for x in (-235.0, -223.0):
        b.box([x, y + 6.5, 28.0], [2.0, 9.0, 12.0], "#f2b01e", material="metal")
        for f, xx in (("x-", x - 1.0), ("x+", x + 1.0)):
            panel(b, xx, y + 6.5, 28.0, 11.0, 2.4, f, "#f2b01e", "whirligig_chevron", d=0.1)
    b.box([-229.0, y + 12.2, 28.0], [16.0, 2.4, 6.0], "#f2b01e", material="metal")
    crushed(b, -229.0, y + 2.0, 28.0, "#c8a03a", 1)
    # the magnet crane's tower and cab (its boom and what is on the end: a rig)
    cx, cz = -232.0, 88.0
    slab(b, rect(cx - 6.0, cx + 6.0, cz - 6.0, cz + 6.0), y + 1.6, 1.6, CONCRETE, studs=True)
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            b.box([cx + sx * 3.4, y + 13.0, cz + sz * 3.4], [1.0, 23.0, 1.0], "#e8a020", material="metal")
    for k in range(4):
        yy = y + 5.0 + k * 5.6
        for sz in (-1.0, 1.0):
            b.box([cx, yy, cz + sz * 3.4], [5.8, 0.6, 0.6], "#e8a020", material="metal")
            b.box([cx + sz * 3.4, yy, cz], [0.6, 0.6, 5.8], "#e8a020", material="metal")
    b.box([cx, y + 25.2, cz], [9.0, 1.4, 9.0], STEEL_DARK, material="metal")
    # the belt out of the hill, across the yard to the hopper
    bx(b, -214.0, -188.4, y, y + 2.2, 86.6, 91.0, "#5a5048", studs=True)
    b.box([-216.0, y + 2.6, 88.8], [5.0, 5.2, 7.0], "#8a8f96", material="metal")
    b.box([-216.0, y + 5.8, 88.8], [7.0, 1.4, 9.0], "#6f767d", material="metal")
    # the trestle: straight over the top from the rim to the far bank
    tz0, tz1 = 48.0, 55.0
    slab(b, rect(-268.0, -180.0, tz0, tz1), 0.0, 0.8, "#b98449", studs=True)
    for k in range(7):
        x = -262.0 + k * 13.4
        for z in (tz0 + 0.6, tz1 - 0.6):
            b.box([x, (y - 0.8) / 2.0, z], [1.0, -0.8 - y, 1.0], WOOD_DARK)
        b.box([x, -1.4, (tz0 + tz1) / 2.0], [1.0, 1.0, tz1 - tz0 - 2.2], WOOD_DARK)
    for z in (tz0, tz1 - 0.4):
        for k in range(11):
            bx(b, -268.0 + 8.0 * k, -260.0 + 8.0 * k, 0.0, 2.6, z, z + 0.4, ("#d8362c", "#f4e8cc")[k % 2])
    # the weighbridge hut at the head of the north ramp, with a stove in it
    hut = rect(-222.0, -206.0, 176.4, 190.4)
    building(b, hut, 0.0, 10.0, "#7a8a4a", t=1.0, roof_colour="#5a4a3a", floor_colour="#8a6a4a",
             doors={"x-": [(180.0, 186.0, 8.6)], "x+": [(180.0, 186.0, 8.6)]}, windows={"z-": [(-218.0, -210.0, 3.4, 7.6)]}, glass=True,
             lights=WARM)
    threshold(b, hut, "x-", (180.0, 186.0), t=1.0)
    threshold(b, hut, "x+", (180.0, 186.0), t=1.0)
    b.cyl([-219.0, 2.0, 187.0], [2.4, 3.2, 2.4], "#2a2a30", material="metal")
    b.cyl([-219.0, 6.8, 187.0], [0.8, 6.4, 0.8], "#2a2a30", material="metal")
    b.cyl([-219.0, 13.2, 187.0], [0.8, 4.0, 0.8], "#2a2a30", material="metal")
    bx(b, -212.0, -208.0, 0.4, 3.6, 177.6, 179.6, WOOD, studs=True)
    supply_med(b, -213.0, 0.4, 187.6, "z-")
    slab(b, rect(-234.0, -223.0, 176.0, 188.0), 0.3, 0.3, "#8a8f96", studs=True, material="metal")
    supply_ammo(b, -254.0, y, 66.0, "x+")
    # stairs down from the rim, either side of the belt way
    for z0, z1 in ((60.0, 68.0), (100.0, 108.0)):
        flight(b, "x", -180.0, -196.0, z0, z1, 0.0, y, "#a89880", fill=y - 0.4, rise=1.2, studs=True)
    barrel_spot(b, -214.0, y, 104.0)
    barrel_spot(b, -200.0, y, -30.0)
    barrel_spot(b, -256.0, y, 122.0)
    for x, z in ((-196.0, 72.0), (-222.0, 112.0), (-228.0, -48.0), (-196.0, 164.0)):
        lamp(b, x, z, y, 11.0)
    # and what each heap is, in paint
    for x, z, text, f in ((-187.6, 68.8, "GOOD", "x-"), (-187.6, 99.2, "BETTER", "x-")):
        yy = y if f == "z+" else LEDGE_Y
        b.box([x, yy + 2.6, z], [0.6, 5.2, 0.6], WOOD_DARK)
        wall_sign(b, x, yy + 6.2, z, 6.6, 2.0, sign_decal(text, "#f2b632", "#26221e", 3.3), f, "#f2b632")


# ============================================================= the hill dressed
RED, CREAM, YELLOW, TEAL, BLUE, ORANGE, GREEN, WHITE = (
    "#d8362c", "#f4e8cc", "#f2b632", "#2f9a9e", "#2f6ad0", "#e8742a", "#3a9a4a", "#f6f2e8")
PAINTS = ((RED, CREAM), (TEAL, YELLOW), (BLUE, CREAM), (YELLOW, RED), (GREEN, CREAM), (ORANGE, TEAL))
WIND = math.pi + 0.25           # which way a wind machine looks: into it, a little west of south

# every machine on the hill: (rig, terrace, degrees round from the east by
# north, how far in, height of its post, what the rig is told, its name on a
# plate).  Terrace by terrace: the barnyard, the menagerie, the bells, the
# races, the flyers, the heavens.
MACHINES: List[Tuple[str, int, float, float, float, Dict[str, object], str]] = [
    ("sawyers", 1, 255.0, 0.45, 13.0, {}, "TWO SAWYERS"),
    ("mule", 1, 237.0, 0.45, 14.0, {}, "THE MULE SAYS NO"),
    ("hens", 1, 284.0, 0.45, 11.0, {}, ""),
    ("milking", 1, 299.0, 0.45, 13.0, {}, "PATIENCE"),
    ("spin", 1, 192.0, 0.5, 20.0, {"style": 0, "r": 9.0, "c": [RED, CREAM]}, ""),
    ("washday", 1, 170.0, 0.5, 18.0, {}, ""),
    ("spin", 1, 150.0, 0.5, 18.0, {"style": 3, "r": 8.0, "c": [TEAL, YELLOW]}, ""),
    ("sheriff", 1, 130.0, 0.5, 13.0, {}, "THE SHERIFF OF HARROW"),
    ("spin", 1, 106.0, 0.5, 20.0, {"style": 1, "r": 9.0, "c": [BLUE, CREAM]}, ""),
    ("spin", 1, 88.0, 0.5, 17.0, {"style": 4, "r": 7.0, "c": [YELLOW, RED]}, ""),
    ("elephant", 2, 240.0, 0.45, 13.0, {}, "NOBODY BELIEVED HIM"),
    ("flamingos", 2, 258.0, 0.45, 11.0, {}, ""),
    ("pike", 2, 292.0, 0.4, 22.0, {}, "THE LONG PIKE"),
    ("spin", 2, 306.0, 0.4, 17.0, {"style": 2, "r": 7.0, "c": [ORANGE, TEAL]}, ""),
    ("spin", 2, 188.0, 0.45, 18.0, {"style": 5, "r": 8.0, "c": [GREEN, CREAM]}, ""),
    ("giraffe", 2, 24.0, 0.5, 9.0, {}, ""),
    ("ducks", 2, 50.0, 0.5, 15.0, {}, "GOING NOWHERE FAST"),
    ("spin", 2, 72.0, 0.5, 18.0, {"style": 0, "r": 8.0, "c": [TEAL, CREAM]}, ""),
    ("spin", 3, 285.0, 0.45, 16.0, {"style": 3, "r": 7.0, "c": [YELLOW, BLUE]}, ""),
    ("bells", 3, 4.0, 0.5, 16.0, {}, ""),
    ("spin", 3, 42.0, 0.5, 18.0, {"style": 1, "r": 8.0, "c": [RED, CREAM]}, ""),
    ("umbrellas", 3, 74.0, 0.5, 15.0, {}, "IN CASE"),
    ("spin", 3, 112.0, 0.5, 19.0, {"style": 4, "r": 8.0, "c": [BLUE, YELLOW]}, ""),
    ("spin", 3, 158.0, 0.5, 18.0, {"style": 2, "r": 8.0, "c": [RED, YELLOW]}, ""),
    ("bicycles", 4, 238.0, 0.55, 15.0, {}, "HOME BEFORE DARK"),
    ("horses", 4, 14.0, 0.5, 14.0, {}, "THE 330 AT HARROW"),
    ("rowers", 4, 52.0, 0.5, 16.0, {}, ""),
    ("pennyfarthing", 4, 188.0, 0.5, 15.0, {}, ""),
    ("spin", 4, 130.0, 0.5, 18.0, {"style": 0, "r": 8.0, "c": [YELLOW, RED]}, ""),
    ("biplane", 5, 247.0, 0.55, 18.0, {}, "LOUELLA LEARNS TO FLY"),
    ("geese", 5, 293.0, 0.5, 17.0, {}, ""),
    ("rocket", 5, 322.0, 0.5, 30.0, {}, "UP"),
    ("balloon", 5, 184.0, 0.5, 20.0, {}, ""),
    ("spin", 5, 128.0, 0.5, 17.0, {"style": 5, "r": 7.5, "c": [ORANGE, CREAM]}, ""),
    ("angels", 6, 234.0, 0.5, 18.0, {}, ""),
    ("mooncow", 6, 304.0, 0.5, 18.0, {}, "HEY DIDDLE"),
    ("orrery", 6, 24.0, 0.5, 17.0, {}, "NOT TO SCALE"),
    ("spin", 6, 64.0, 0.5, 16.0, {"style": 1, "r": 7.0, "c": [TEAL, CREAM]}, ""),
]
CLEAR: List[Tuple[float, float, float]] = []        # (x, z, radius) already stood on


def tuft(b, x: float, y: float, z: float, w: float, h: float, decal: str, turn: float = 0.0) -> None:
    """Long grass, wild flowers: a printed cut-out stood in the ground, the
    gaps in it clear.  Nothing to bump into."""
    allround(b.box([x, y + h / 2.0 - 0.1, z], [w, h, 0.1], "#8ab04a", r=[0.0, turn, 0.0], alpha=-1.0, decal=decal, collide=False))


def free(x: float, z: float, r: float) -> bool:
    return all(math.hypot(x - a, z - c) > r + q for a, c, q in CLEAR)


def standard(b, x: float, y: float, z: float, h: float, c1: str, c2: str, name: str = "", foot: float = 5.0, thick: float = 1.3) -> None:
    """The post a machine stands on: a millstone, a pole painted in bands, a
    plate with its name."""
    b.cyl([x, y + 0.6, z], [foot, 1.2, foot], "#a89c88")
    b.cyl([x, y + 1.35, z], [foot * 0.66, 0.3, foot * 0.66], "#6a5a4c")
    n = max(3, int(h / 4.5))
    for k in range(n):
        a, c = y + 1.2 + (h - 1.2) * k / n, y + 1.2 + (h - 1.2) * (k + 1) / n
        b.cyl([x, (a + c) / 2.0, z], [thick, c - a, thick], c2 if k % 2 else c1)
    if name:
        b.box([x, y + 4.6, z - thick / 2.0 - 0.2], [5.8, 1.7, 0.3], "#2a2622", r=[0.0, math.pi, 0.0],
              decal=sign_decal(name, "#2a2622", "#ffe2a0", 3.4))


def _machines(b: Area) -> None:
    """Forty wind machines, each on its post; what turns on top is a rig."""
    for q, (kind, k, deg, f, h, told, name) in enumerate(MACHINES):
        x, y, z = spot(k, deg, f)
        x, z = round(x), round(z)
        y = _GROUND.at(x, z)
        c1, c2 = PAINTS[(q * 5 + k) % 6]
        standard(b, x, y, z, h, c1, c2, name)
        yaw = WIND + ((q * 7) % 5 - 2) * 0.09
        b.rig("whirligig_" + kind, x, y + h, z, yaw, seed=q, ground=round(y, 2), **told)
        CLEAR.append((x, z, 3.4))
    # the Long Man, on his mound in front of them all: he is waving at the road
    x, z = -124.0, -36.0
    y = 2.4
    slab(b, rect(x - 5.0, x + 5.0, z - 5.0, z + 5.0), y + 1.2, 1.2, "#a89c88", studs=True)
    for sx in (-1.0, 1.0):
        b.box([x + sx * 2.3, y + 2.2, z - 0.8], [3.4, 2.0, 6.0], "#26242a")
        for lv in range(5):
            b.cyl([x + sx * 2.3, y + 5.2 + lv * 4.0, z], [3.2, 4.0, 3.2], BLUE if lv % 2 else "#2a5ab8", material="metal")
    b.box([x, y + 24.6, z], [8.4, 2.8, 4.0], "#7a4a2a")
    b.box([x, y + 32.6, z], [9.6, 13.4, 4.8], RED)
    b.box([x, y + 32.6, z - 2.5], [1.0, 13.0, 0.2], YELLOW, collide=False)
    for lv in range(3):
        bolt_disc(b, x, y + 29.0 + lv * 3.6, z - 2.6, "z-", JEWELS[lv], 1.6)
    b.box([x, y + 40.4, z], [2.4, 2.4, 2.4], "#d8b48a")
    b.box([x, y + 44.8, z], [6.2, 6.6, 5.6], "#d8b48a")
    b.box([x, y + 48.4, z], [10.4, 0.8, 9.6], YELLOW)
    b.box([x, y + 50.8, z], [6.6, 4.2, 6.0], YELLOW)
    b.box([x, y + 49.4, z], [6.9, 1.0, 6.3], RED)
    b.box([x + 3.2, y + 43.0, z - 3.2], [0.7, 0.7, 4.4], "#e8d8a0", collide=False)       # a straw
    b.rig("whirligig_longman", x, y + 37.4, z, math.pi, reach=7.2)
    wall_sign(b, x, y + 0.6, z - 6.4, 8.0, 1.6, sign_decal("THE LONG MAN", "#2a2622", "#ffe2a0", 5.0), "z-", "#2a2622")
    CLEAR.append((x, z, 9.0))


def _wheels(b: Area, land: Land) -> None:
    """Fences of wagon wheels along the brink of the terraces."""
    made = 0
    for facing, at, lo, hi, y0, y1 in land.faces(4.0):
        if hi - lo < 11.0 or not any(abs(y1 - t) < 0.1 for t in TOPS[1:7]) or made > 70:
            continue
        ox, oz = OUT[facing]
        lo_, hi_ = lo + 1.0, hi - 1.0
        if facing[0] == "z":                                   # keep clear of the two great stairs
            if at < 60.0 and lo < 12.0 and hi > -12.0:
                lo_, hi_ = (max(lo_, 12.0), hi_) if lo > -12.0 else (lo_, min(hi_, -12.0))
            if at > 110.0 and lo < 8.0 and hi > -8.0:
                lo_, hi_ = (max(lo_, 8.0), hi_) if lo > -8.0 else (lo_, min(hi_, -8.0))
        n = int((hi_ - lo_) / 5.0)
        if n < 2:
            continue
        for k in range(n):
            c = ("#d8362c", "#f4e8cc", "#2f9a9e", "#f2b632")[(made + k) % 4]
            u = lo_ + (hi_ - lo_) * (k + 0.5) / n
            x, z = (at - ox * 1.7, u) if facing[0] == "x" else (u, at - oz * 1.7)
            if tier(x, z) and _GROUND.at(x, z) != y1:
                continue
            wheel(b, x, y1 + 1.9, z, 2.1, facing[0] == "z", c, spokes=2)
            if facing[0] == "x":
                ghost(b, x - 0.5, x + 0.5, y1, y1 + 3.6, z - 2.1, z + 2.1)
            else:
                ghost(b, x - 2.1, x + 2.1, y1, y1 + 3.6, z - 0.5, z + 0.5)
            CLEAR.append((x, z, 2.2))
            made += 1


def _meadow(b: Area, land: Land, rng: random.Random) -> None:
    """Long grass under the walls, flowers where nothing is trodden, and
    the things a farm leaves about."""
    kinds = ("whirligig_grass", "whirligig_poppies", "whirligig_daisies")
    # along the banks, at the foot of every wall
    for facing, at, lo, hi, y0, y1 in land.faces(3.6):
        if y1 < 5.0 or y1 > 41.0 or hi - lo < 5.0 or rng.random() < 0.42:
            continue
        ox, oz = OUT[facing]
        u = (lo + hi) / 2.0
        x, z = (at + ox * 1.6, u) if facing[0] == "x" else (u, at + oz * 1.6)
        if any(r[0] - 1.0 < x < r[1] + 1.0 and r[2] < z < r[3] for r in STAIRWAYS):
            continue
        tuft(b, x, land.at(x, z), z, min(10.0, hi - lo), 2.6, kinds[0] if rng.random() < 0.6 else rng.choice(kinds[1:]),
             math.pi / 2.0 if facing[0] == "x" else 0.0)
    # out on the terraces and in the fields round the hill
    green = ("grass", "turf", "bank", "orchard")
    tries, made = 0, 0
    while made < 190 and tries < 4000:
        tries += 1
        if tries % 3:
            k = rng.randrange(1, 7)
            x, _, z = spot(k, rng.uniform(0.0, 360.0), rng.uniform(0.2, 0.8))
        else:
            x, z = rng.uniform(-270.0, 270.0), rng.uniform(-200.0, 270.0)
        i, j = int((x + HALF) // 4.0), int((z + HALF) // 4.0)
        near = [(i + a, j + c) for a in (-1, 0, 1) for c in (-1, 0, 1)]
        if not all(0 <= a < land.N and 0 <= c < land.N for a, c in near) or not land.k[i][j].startswith(green):
            continue
        if any(land.h[a][c] != land.h[i][j] for a, c in near) or not free(x, z, 3.0) or b.surface(x, z, 60.0) > land.h[i][j] + 0.05:
            continue
        y = land.h[i][j]
        roll = rng.random()
        if roll < 0.74:
            turn = rng.uniform(0.0, math.pi)
            d = rng.choice(kinds)
            tuft(b, x, y, z, rng.uniform(4.0, 7.0), rng.uniform(1.8, 3.0), d, turn)
            tuft(b, x, y, z, rng.uniform(4.0, 6.0), rng.uniform(1.8, 2.8), d, turn + math.pi / 2.0)
        elif roll < 0.84:
            b.box([x, y + 1.2, z], rng.choice(([5.0, 2.4, 2.8], [2.8, 2.4, 5.0])), "#e0bc58", studs=True)
        elif roll < 0.92:
            b.box([x, y + 1.3, z], [3.6, 2.6, 3.4], rng.choice(("#5f8a2e", "#4e7a2c", "#6e962e")), studs=True)
            b.box([x + 0.6, y + 2.9, z - 0.4], [2.2, 1.2, 2.2], "#86a840")
        else:
            for dx, dz, c in ((0.0, 0.0, "#c8ccd0"), (1.9, 0.5, "#b8bcc4")):
                b.cyl([x + dx, y + 1.3, z + dz], [1.6, 2.6, 1.6], c, material="metal")
                b.cyl([x + dx, y + 3.0, z + dz], [0.9, 0.8, 0.9], c, material="metal")
        CLEAR.append((x, z, 3.4))
        made += 1
    # flowers in tractor tyres either side of the Long Stair, terrace by terrace
    for k in range(1, 7):
        za, zc = SOUTH[k - 1] + 4.0, SOUTH[k] - 4.0
        if zc - za < 5.0:
            continue
        for sx in (-1.0, 1.0):
            x, z = sx * 13.4, (za + zc) / 2.0 - 1.0
            if not free(x, z, 2.6) or _GROUND.at(x, z) != TOPS[k]:
                continue
            b.cyl([x, TOPS[k] + 0.7, z], [4.4, 1.4, 4.4], "#26262a")
            tuft(b, x, TOPS[k] + 1.4, z, 3.6, 2.4, kinds[1 + k % 2], 0.4)
            tuft(b, x, TOPS[k] + 1.4, z, 3.6, 2.4, kinds[1 + k % 2], 1.97)
            CLEAR.append((x, z, 3.0))


def _ways(b: Area) -> None:
    """Lamps up the Long Stair with a string of bulbs from one to the next,
    a board at the foot of it, and trees about the farm."""
    left, right = [], []
    for k, w in enumerate(SOUTH):
        for sx, row in ((-1.0, left), (1.0, right)):
            x, y, z = sx * 8.65, TOPS[k + 1] + 1.5, w
            b.box([x, y + 3.2, z], [0.6, 6.4, 0.6], "#5a4634")
            b.box([x, y + 7.0, z], [1.4, 1.4, 1.4], "#ffd890", material="neon", collide=False)
            b.box([x, y + 7.9, z], [2.0, 0.4, 2.0], "#2f7f86")
            row.append([x, y + 6.2, z])
    for row in (left, right):
        b.rig("whirligig_festoon", row[3][0], row[3][1], row[3][2], 0.0, points=row, radius=90.0)
    # the board: which terrace is which
    b.box([-14.0, 2.6, -57.4], [0.7, 5.2, 0.7], WOOD_DARK)
    b.box([-20.0, 2.6, -57.4], [0.7, 5.2, 0.7], WOOD_DARK)
    b.box([-17.0, 8.2, -57.4], [9.6, 7.4, 0.6], "#2a2622", r=[0.0, math.pi, 0.0], decal="whirligig_guide")
    for x, z, s, c in ((-62.0, -84.0, 1.1, 0), (-64.0, -136.0, 1.3, 1), (-132.0, -152.0, 1.2, 2), (-196.0, -150.0, 1.4, 0), (-240.0, -136.0, 1.2, 1),
                       (-252.0, -190.0, 1.5, 2), (50.0, -154.0, 1.2, 1), (142.0, -146.0, 1.3, 0), (156.0, -128.0, 1.1, 2), (150.0, -96.0, 1.2, 1),
                       (92.0, -166.0, 1.0, 0), (-200.0, 246.0, 1.0, 1), (-140.0, 206.0, 1.3, 0), (-146.0, 250.0, 1.2, 2), (-108.0, 252.0, 1.1, 1),
                       (92.0, 196.0, 1.2, 0), (164.0, 186.0, 1.3, 1), (214.0, 200.0, 1.2, 2), (244.0, 226.0, 1.4, 0), (208.0, 248.0, 1.1, 1),
                       (150.0, 128.0, 1.0, 2), (-140.0, -152.0, 1.0, 1), (262.0, 92.0, 1.1, 0), (252.0, 40.0, 1.0, 2)):
        y = _GROUND.at(x, z)
        b.cyl([x, y + 6.6 * s, z], [2.0 * s, 13.2 * s, 2.0 * s], "#5e4632")
        leaf = (("#8a8a2e", "#a8962e"), ("#c8742a", "#d88a30"), ("#a84a2a", "#c05a2e"))[c]
        b.box([x, y + 13.6 * s, z], [12.0 * s, 6.4 * s, 12.0 * s], leaf[0], collide=False)
        b.box([x + 2.0 * s, y + 18.0 * s, z - 1.4 * s], [7.6 * s, 3.4 * s, 7.6 * s], leaf[1], collide=False)
        b.box([x - 4.4 * s, y + 12.0 * s, z + 3.6 * s], [6.0 * s, 4.4 * s, 6.0 * s], leaf[1], collide=False)
        CLEAR.append((x, z, 3.0))


# ======================================================== what moves, and who comes
def _moving(b: Area) -> None:
    """Everything that is drawn by the clock rather than built: the weather,
    the road, the farm's own machinery.  (The hill's machines are in
    _machines, the Great Louella with her deck.)"""
    # the sky and what is in it (the storm itself is the first rig of all: the
    # others take the wind from it)
    b.rig("whirligig_starlings", 0.0, 122.0, 84.0)
    b.rig("whirligig_traffic", 0.0, 14.0, 0.0)
    indoors = ((-37.0, -141.0, 37.0, -67.0, 46.0), (67.0, -139.0, 121.0, -89.0, 26.0), (-122.0, -122.0, -82.0, -84.0, 14.6),
               (-174.0, -134.0, -144.0, -92.0, 16.0), (-198.0, -202.0, -132.0, -176.0, 13.6), (122.0, -197.0, 244.0, -168.0, 23.0),
               (102.0, -208.0, 120.0, -186.0, 11.6), (190.0, 32.0, 230.0, 68.0, 24.0), (106.0, 226.0, 172.0, 254.0, 36.0),
               (100.0, -48.0, 148.0, -32.0, 14.0), (-22.0, 62.0, 22.0, 106.0, 51.8), (-222.0, 176.0, -206.0, 191.0, 11.0))
    b.rig("whirligig_gale", 0.0, 0.0, 0.0, runs=[list(r[:4]) for r in indoors], tops=[r[4] for r in indoors])
    seen = [g for g in GLINTS if g[1] > 0.4]
    b.rig("whirligig_glints", 0.0, 0.0, 0.0, points=[[g[0], g[1], g[2]] for g in seen], cols=[g[3] for g in seen])
    # the barn
    cx, cz = BARN
    b.rig("whirligig_workshop", cx, CEIL - 0.2, cz, fire_p=(cx + 21.0, FL + 3.5, cz + 21.0), lathe_p=(cx - 10.8, FL + 3.9, cz - 30.2),
          anvil_p=(cx + 13.0, FL + 3.3, cz + 19.0), hoist_p=(0.0, 21.4, -53.0))
    b.rig("whirligig_rooster", cx, 64.8, cz)
    b.rig("whirligig_dog", 46.0, 0.0, -62.0,
          walk_path=[(46.0, 0.0, -63.0), (52.5, 0.0, -104.0), (45.0, 0.0, -146.0), (15.0, 0.0, -159.0), (-15.0, 0.0, -159.0),
                     (-45.0, 0.0, -146.0), (-50.0, 0.0, -104.0), (-46.0, 0.0, -65.0), (-50.0, 0.0, -104.0), (-45.0, 0.0, -146.0),
                     (-15.0, 0.0, -159.0), (15.0, 0.0, -159.0), (45.0, 0.0, -146.0), (52.5, 0.0, -104.0)])
    # under the hill
    b.rig("whirligig_shaft", -3.0, SHAFT_Y, -8.0, z0=-70.0, z1=79.0, fly=1,
          pulleys=[[-8.0, 2.3, -12.0, DEEP + 5.4, 1.7], [8.0, 1.8, 17.0, DEEP + 5.4, 1.5], [32.0, 2.3, -12.0, DEEP + 5.4, 1.9]])
    b.rig("whirligig_flywheel", 12.0, DEEP + 3.0, -104.0)
    b.box([-2.6, DEEP + 0.6, -97.6], [2.4, 1.2, 2.4], STEEL_DARK, material="metal")
    b.rig("whirligig_heart", 0.0, DEEP, 84.0)
    heads = []
    for k in range(1, 15):
        z = 114.0 + 4.0 * k
        y = _heads_floor(z + 2.0) + 3.8
        heads += [[HEADS[0] + 1.3, y, z], [HEADS[1] - 1.3, y, z]]
    b.rig("whirligig_heads", 14.0, 0.0, 142.0, points=heads)
    b.rig("whirligig_belt", -97.0, DEEP + 2.2, 88.8, x0=-160.0, x1=-34.0)
    b.rig("whirligig_belt", -201.0, VALLEY_Y + 2.2, 88.8, x0=-213.0, x1=-189.0)
    # the places round about
    b.rig("whirligig_ball", -102.0, 10.8, -103.0, room=[16.2, 14.2, 10.6])
    b.rig("whirligig_gas", -116.0, 29.2, -232.0, tube_p=(-126.0, 0.0, -216.0))
    b.box([-126.0, 0.4, -216.0], [4.4, 0.8, 4.4], STEEL_DARK)
    b.rig("whirligig_inn", 120.0, 26.0, -234.0)
    b.rig("whirligig_arch", 0.0, 18.8, -170.0)
    b.rig("whirligig_caps", 124.0, 7.0, -40.0,
          points=[[103.6 + k * 6.8, (4.2, 6.6, 5.0, 7.2, 4.4, 6.4, 5.2)[k], -47.5] for k in range(7)] +
                 [[107.0 + k * 6.8, (6.4, 4.6, 7.0, 4.8, 6.2, 5.4)[k], -32.5] for k in range(6)])
    b.rig("whirligig_band", 126.0, TOPS[3] + 1.4, -24.0)
    b.rig("whirligig_pump", PUMP[0], 42.6, PUMP[1], foot_p=(PUMP[0], 0.0, PUMP[1]))
    b.rig("whirligig_chapel", 170.55, 12.4, 240.0, bell_p=(112.0, 43.0, 240.0))
    b.rig("whirligig_little", 178.6, CHAPEL_Y + 4.9, 258.0)
    b.rig("whirligig_crane", -232.0, VALLEY_Y + 26.0, 88.0, to=1.5708, **{"from": 2.74})
    b.rig("whirligig_scarecrow", 224.0, 0.5, -80.0)
    b.rig("whirligig_resting", -226.0, 11.0, 226.0, WIND, seed=3)
    b.rig("whirligig_swing", 112.6, 11.0, -83.0)
    b.rig("whirligig_wash", 61.2, 8.6, -94.4, q=(61.2, 8.6, -113.6))
    b.rig("whirligig_smoke", 106.0, 42.0, -106.0, points=[[106.0, UY + 17.0, -106.0], [-219.0, 15.4, 187.0]])
    # small ones on people's roofs
    for x, y, z, r, style, c in ((90.0, 35.0, -114.0, 3.4, 0, [RED, CREAM]), (-102.0, 15.0, -96.0, 5.0, 2, [YELLOW, "#26242a"]),
                                 (210.0, 32.0, 50.0, 4.0, 3, [TEAL, CREAM]), (-146.0, 14.2, -190.0, 4.0, 1, [RED, CREAM])):
        b.cyl([x, y + (r + 2.0) / 2.0, z], [0.6, r + 2.0, 0.6], WOOD_DARK)
        b.rig("whirligig_spin", x, y + r + 2.0, z, WIND, style=style, r=r, c=c, seed=int(r * 7))
    b.rig("whirligig_spin", 54.6, 15.0, -214.0, 0.0, style=6, r=2.6, c=[RED, CREAM], seed=5)
    # and what lives here
    b.rig("ducks", 226.0, -0.7, 132.0, area=[204.0, 252.0, 110.0, 154.0], n=6)
    b.rig("chickens", 235.5, 0.0, 37.0, area=[232.0, 239.0, 27.0, 45.0], n=6)
    b.rig("crows", -246.0, 17.6, 244.0, n=5)


def _spawns(b: Area) -> None:
    """Where they come from: the storm drains in the bank, the road under
    it, the corn, the pond, the pool, the far end of everywhere."""
    for x, z in ((-270.0, -150.0), (-270.0, 24.0), (-270.0, 208.0), (270.0, -196.0), (270.0, 60.0), (270.0, 216.0), (-212.0, 271.0),
                 (-20.0, 271.0), (176.0, 271.0)):
        b.zombie_spawn(x, z, "drain", y=0.0)
    for x, z in ((-84.0, -268.0), (76.0, -268.0)):
        b.zombie_spawn(x, z, "drain", y=-1.4)
    for x, z in ((-266.0, -252.0), (266.0, -252.0), (-40.0, -252.0), (160.0, -250.0)):
        b.zombie_spawn(x, z, "road", y=0.0)
    for x, z, tag, y in ((262.0, -104.0, "corn", None), (246.0, 0.0, "corn", None), (208.0, -100.0, "corn", None), (236.0, 142.0, "water", -2.8),
                         (212.0, 120.0, "water", -2.8), (190.0, -218.0, "pool", -4.6), (-250.0, 132.0, "scrap", VALLEY_Y), (-250.0, -46.0, "scrap", VALLEY_Y),
                         (-198.0, -46.0, "scrap", VALLEY_Y), (-228.0, 236.0, "", None), (-242.0, -110.0, "", None), (-250.0, -210.0, "", None),
                         (30.0, 268.0, "", None), (250.0, 190.0, "", None), (256.0, -172.0, "", None), (-150.0, -232.0, "", None), (92.0, 262.0, "", None),
                         (-120.0, 268.0, "", None), (260.0, -130.0, "", None)):
        b.zombie_spawn(x, z, tag, y=y)


def _landmarks(b: Area) -> None:
    for x, y, z, name, use in (
            (0.0, FL, -112.0, "the round barn", "sh"), (94.0, PY, -92.0, "the Pikes' house", "shp"),
            (-102.0, 0.4, -90.0, "the Shining Room", "sep"), (-152.0, 0.4, -112.0, "the machine shed", "hc"),
            (-178.0, 0.4, -190.0, "Merle's", "shp"), (184.0, 0.0, -200.0, "the Breeze Inn", "shp"),
            (0.0, 0.0, -206.0, "the visitors' field", "hr"), (124.0, 0.12, -40.0, "the hub-cap tunnel", "er"),
            (126.0, TOPS[3] + 1.4, -18.0, "the bandstand", "shp"), (210.0, 0.4, 50.0, "the crib barn", "scp"),
            (224.0, 0.5, -74.0, "the corn", "er"), (184.0, 0.7, 131.0, "the pond", "eh"),
            (142.0, CY, 240.0, "the bottle chapel", "seh"), (8.0, 0.0, 258.0, "the orchard", "hr"),
            (-230.0, 0.0, 222.0, "the resting field", "er"), (-222.0, VALLEY_Y, 8.0, "the scrap valley", "rec"),
            (-224.0, 0.0, 51.5, "the trestle", "cp"), (-100.0, DEEP, 81.0, "the belt way", "r"),
            (-20.0, DEEP, 100.0, "the heart of the hill", "ser"), (-124.0, 0.0, -18.0, "the Long Man", "e"),
            (0.0, TOPS[3], -8.0, "the Long Stair", "rc"), (-90.0, TOPS[4], 84.0, "the races", "ehp"),
            (0.0, SUMMIT, 53.0, "the Great Louella", "scp")):
        b.landmark(x, z, name, use)
        b.landmarks[-1]["p"][1] = round(y, 2)


# =============================================================== and all of it
def build(b: Area) -> None:
    rng = random.Random(0x4177)
    del GLINTS[:]
    del CLEAR[:]
    b.extra.update({"weather": "", "accent": "#ffb02e"})
    b.rig("whirligig_storm", 0.0, 0.0, 0.0)
    land = _land(b)
    _under(land)
    _GROUND.h, _GROUND.k = land.h, land.k
    land.emit(b, COLOURS, SOIL)
    b.water(POND[0], POND[1], 2 * POND[2], 2 * POND[3], -0.7, WATER)
    _walls(b, land, rng)
    _stairs(b)
    _edge(b, rng)
    _beyond(b, rng)
    # the farm
    _barn(b)
    _house(b)
    _shining(b, rng)
    _shed(b)
    _gas(b)
    _motel(b)
    _visitors(b)
    _tunnel(b, rng)
    _bandstand(b)
    _crib(b)
    _corn(b)
    _pond(b)
    _chapel(b)
    _orchard(b, rng)
    _resting(b)
    _valley(b, rng)
    # under the hill
    _cellar(b)
    _shaft_tunnel(b)
    _roots(b)
    _heart(b)
    _drift(b)
    _heads(b)
    # the hill and what is on it
    _engine_house(b)
    _ways(b)
    _machines(b)
    _wheels(b, land)
    _meadow(b, land, rng)
    _moving(b)
    _spawns(b)
    _landmarks(b)
    b.camera(0.0, 62.0, -196.0, 0.0, 44.0, 60.0)
    b.camera(-74.0, 30.0, -62.0, 0.0, 66.0, 84.0)
    b.camera(100.0, 14.0, 206.0, 150.0, 14.0, 246.0)
    b.camera(-60.0, 10.0, -86.0, -110.0, 9.0, -106.0)
    b.camera(-178.0, 12.0, 20.0, -240.0, -4.0, 80.0)
