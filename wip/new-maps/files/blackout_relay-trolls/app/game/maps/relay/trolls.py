"""The Trolls' Quarrel -- a tug-of-war that was never finished.

Two trolls the size of mountains, Old Skrubb in the west and Mother Knurr in
the east, were pulling a rope across a fjord to settle which of them owned it
when the sun came up and turned them both to stone.  That was in 1382.  There
are villages on their shoulders now, a church in each lap and goats on every
roof, and it is still not settled whose fjord it is.  The hall where people
come to argue about it is built round the rope, on the islet in the middle:
the rope goes in at one gable end and out at the other.

Layout (red to the west; mirrored about x = 0), the north at the top::

      z
    +196  ~ ~ ~ ~ ~ ~ ~ ~ the herring net, and the open sea ~ ~ ~ ~ ~ ~ ~
    +150  mountain road   cod racks | quay |   ~ longship under a sock ~
    +112  up to the .  THE FARM     | boat-|      (its mast at x = 0)
     +80  shoulder  .  (outpost)    | houses  ~ ~ ~ ~ ~ the sound ~ ~ ~
     +54  ==[ thigh ][ KNEE, an arch under it ][ shin ][ boot ]   N lawn
       0  POCKET<CHURCH    the church road, a stream    landing = HALL OF
          (flag)  in the lap                                    = THE THING
     -54  ==[ thigh ][ KNEE, an arch under it ][ shin ][ boot ]   S lawn
     -80  birch wood   . THE RUNE MEADOW    | beach|          (market stair)
    -112  .  .  .  .   . over the BOAT CAVE |      |  ~ lantern skerry ~
    -160  falls = the GORGE == toll bridge == mill ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~
    -186  ^ ^ ^ ^ ^ cliffs ^ ^ ^ ^ ^ ^ ^ ^ ^  THE SEVEN SISTERS (falls)

Ways across, low to high: the troll market under the islet and the worm's
way on from it (it comes up inside the pocket, or in the boat cave); the
church road up between the troll's legs, through the church and out behind
its altar; the farm and the quay to the north, the rune meadow and the gorge
to the south, each joined to the road by the arch under a knee; and the high
way -- up the stair in the hall to the rope, along it over the fists and up
a sleeve to the village on the shoulder, 94 over the water, then down inside
the troll by the goats' chimney, or down the front of the sweater to the
belt and in at the hole where a button was.

How it is built: the land of one half is a grid of heights (:class:`Land`),
four units to a cell -- fields, legs, sweater and all -- glued into as few
blocks as will do; what is hollowed out under it is a second grid
(:class:`Under`); the heads are cut out of blocks by :func:`_voxels`.
"""
from __future__ import annotations

import math
import random
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from . import kit
from .kit import Half, carve, halves, holed_wall, rect, room_walls, sign_decal, slab

HALF = (300.0, 216.0)
SKY = {"top": "#4f80dc", "horizon": "#ffc6a2", "sun": [0.16, 0.46, 0.87],
       "clouds": 0.42, "tint": "#ffe4c8"}
AMBIENT = "#ece0fa"
GROUND = "#4f6672"
FOG = 1000.0

# ------------------------------------------------------------------ palette
STONE = ("#a4aab4", "#9ca2ae", "#adb2bb", "#a0a7b3")
STONE_DARK = ("#6e7582", "#767d8a")
NOSE = ("#b8a0a0", "#b09898", "#c0a8a8")
ROCK = ("#8b919c", "#838995", "#939aa5", "#8a8f98", "#7d8492")
EARTH = ("#8a7058", "#806850", "#94785e")
TURFS = ("#44b04e", "#50ba50", "#3ba54c", "#5cc054", "#349a4a")
PATH = "#cdb084"
SAND = "#e0cda0"
SCREE = "#9aa0a8"
MOSS = "#4fa53e"
PLANK = "#a57c4e"
PLANK_DARK = "#7c5a38"
WOOL = {"red": ("#b8332c", "#b02d28", "#c03c32"), "blue": ("#2c62ac", "#285aa2", "#346cb6")}
CREAM = "#efe6d0"
CLOTH = ("#6a5844", "#625240", "#72604a")
LEATHER = ("#6b4226", "#74492b", "#623c22")
SOCK = ("#e6dcc4", "#ddd2b8")
ROPE = ("#d8b474", "#c8a262")
WATER = "#2f8fb8"
FOAM = "#eaf6fb"
WHITE = "#f4f1e8"
FALU = {"red": "#a8281e", "blue": "#2c5c9c"}         # barn red, and its blue answer
FALU_DARK = {"red": "#861e17", "blue": "#22497e"}
OCHRE = "#dc9a34"
OCHRE_DARK = "#b87c24"
TAR = "#3e2c22"                                      # pine tar: the old timber
TAR_LIGHT = "#5a4030"
SHINGLE = "#4a3a34"
GOLD = "#f2c23a"
IRON = "#3c4048"
BIRCH = "#ece8de"
LEAF = ("#6cc24a", "#8fd04a", "#58b246")
PINE = ("#1f6b3c", "#27794a", "#1a5c36")
HEATHER = "#a860c8"
LAMP = "#f8b650"
GLASS = "#ffdf9a"                                    # a window with somebody home
CAVE = ("#7e76a4", "#746c98", "#8a82b0")
CAVE_FLOOR = "#9890b8"
GLOW = ("#46e8d0", "#ff7ad8", "#ffb84a", "#8a9cff")
HAIR = {"red": ("#8f9a8c", "#7f8c80", "#9aa694", "#76857a"),
        "blue": ("#d8b04a", "#c89c3a", "#e4c060", "#ba8e30")}

# ------------------------------------------------------------------- layout
CELL = 4.0
NX, NZ = 79, 116              # the land's grid: x 0..316, z -232..232
ZMIN = -232.0
LAP = 14.0                    # the churchyard, and the floor of the pocket
BELT = 42.0                   # the belt, and the gallery inside the pocket
SHOULDER = 100.0
FLAG_X = 272.0
ROPE_MID, ROPE_END = 44.0, 62.0
UNDER = -22.0                 # the floor of the market and the worm's way
ROOF = -6.0                   # the underside of the ground over them
HALL_X, HALL_Z = 22.0, 28.0   # the Hall of the Thing, outside
WING_X, WING_Z = 60.0, 15.0   # and its two longhouses
ISLET = 6.0
QUAY = 4.0
TUN = 20.0                    # the farm's yard
MEADOW = 16.0
TIDE = 1.4                    # the water, over a bed at 0
STAIR_X = (28.0, 40.0)        # the market stair, down through the south lawn
STAIR_Z = (-60.0, -24.0)
WORM_Z = (-32.0, -20.0)       # the worm's way under the lap
WORM_UP = (200.0, 272.0)      # and its stair up into the pocket
CAVE_X, CAVE_Z = (96.0, 140.0), (-112.0, -88.0)


# ================================================================ the land
# The lie of the land before anything is built on it: heights at a few
# places, x from the middle outward and z from south to north; the rest is
# filled in between.  (The middle is left out: the valley between the legs
# is drawn by itself.)
SKETCH_X = (0, 32, 64, 84, 100, 128, 160, 192, 224, 256, 288, 320)
SKETCH = (
    (-232, (112, 104, 92, 84, 84, 88, 92, 98, 104, 112, 120, 128)),
    (-204, (78, 70, 60, 54, 56, 60, 66, 74, 86, 98, 110, 120)),
    (-186, (0, 0, 0, 14, 18, 22, 28, 40, 58, 78, 96, 112)),
    (-160, (0, 0, 0, 2, 10, 14, 16, 18, 26, 48, 82, 100)),
    (-136, (0, 0, 0, 2, 14, 16, 16, 20, 26, 42, 74, 96)),
    (-112, (0, 0, 0, 2, 16, 16, 16, 20, 24, 36, 66, 92)),
    (-88, (0, 0, 0, 2, 14, 16, 16, 18, 24, 30, 62, 90)),
    (-68, (0, 0, 0, 2, 6, 10, 14, 16, 24, 28, 60, 88)),
    (68, (0, 0, 0, 3, 5, 9, 14, 16, 24, 28, 60, 88)),
    (88, (0, 0, 0, 4, 5, 11, 15, 19, 24, 32, 64, 92)),
    (112, (0, 0, 0, 4, 5, 12, 16, 20, 25, 44, 78, 98)),
    (136, (0, 0, 0, 4, 6, 12, 17, 21, 30, 58, 88, 106)),
    (160, (0, 0, 0, 4, 8, 15, 22, 30, 48, 74, 98, 114)),
    (184, (0, 0, 0, 6, 16, 34, 46, 56, 70, 90, 108, 120)),
    (208, (0, 0, 0, 34, 48, 60, 70, 80, 92, 104, 116, 126)),
    (232, (0, 0, 0, 56, 68, 78, 86, 94, 104, 114, 122, 130)),
)


def _noise(x: float, z: float, seed: int = 0) -> float:
    """Smooth value noise, -1..1, the same every time."""
    def corner(i, j):
        n = (i * 374761393 + j * 668265263 + seed * 974634777) & 0xFFFFFFFF
        n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
        return ((n ^ (n >> 16)) & 0xFFFF) / 32767.5 - 1.0
    i, j = math.floor(x), math.floor(z)
    u, v = x - i, z - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    a = corner(i, j) + (corner(i + 1, j) - corner(i, j)) * u
    b = corner(i, j + 1) + (corner(i + 1, j + 1) - corner(i, j + 1)) * u
    return a + (b - a) * v


def _sketch(x: float, z: float) -> float:
    k = 0
    while k < len(SKETCH) - 2 and SKETCH[k + 1][0] < z:
        k += 1
    m = 0
    while m < len(SKETCH_X) - 2 and SKETCH_X[m + 1] < x:
        m += 1
    (za, ra), (zb, rb) = SKETCH[k], SKETCH[k + 1]
    fz = min(1.0, max(0.0, (z - za) / float(zb - za)))
    xa, xb = SKETCH_X[m], SKETCH_X[m + 1]
    fx = min(1.0, max(0.0, (x - xa) / float(xb - xa)))
    a = ra[m] + (ra[m + 1] - ra[m]) * fx
    b = rb[m] + (rb[m + 1] - rb[m]) * fx
    return a + (b - a) * fz


def _glue(keys: List[List], blank) -> List[Tuple]:
    """Cover a grid with as few rectangles as a simple greedy search finds:
    ``(i0, i1, j0, j1, key)``, each of one key, ``blank`` cells left out."""
    n, m = len(keys), len(keys[0])
    done = [[False] * m for _ in range(n)]
    out = []
    for i in range(n):
        for j in range(m):
            if done[i][j] or keys[i][j] == blank:
                continue
            k = keys[i][j]
            # along z then x, or along x then z: whichever takes more
            a, b = i + 1, j + 1
            while b < m and not done[i][b] and keys[i][b] == k:
                b += 1
            while a < n and all(not done[a][q] and keys[a][q] == k for q in range(j, b)):
                a += 1
            c, d = i + 1, j + 1
            while c < n and not done[c][j] and keys[c][j] == k:
                c += 1
            while d < m and all(not done[p][d] and keys[p][d] == k for p in range(i, c)):
                d += 1
            if (c - i) * (d - j) > (a - i) * (b - j):
                a, b = c, d
            for p in range(i, a):
                for q in range(j, b):
                    done[p][q] = True
            out.append((i, a, j, b, k))
    return out


class Land:
    """The ground of one half, as heights on a grid of four-unit cells."""

    def __init__(self):
        self.h = [[0.0] * NZ for _ in range(NX)]
        self.top = [["turf"] * NZ for _ in range(NX)]
        self.side = [["earth"] * NZ for _ in range(NX)]
        self.gaps: List[List[Tuple]] = [[()] * NZ for _ in range(NX)]
        self.wild = [[False] * NZ for _ in range(NX)]        # the mountain, not for climbing

    @staticmethod
    def span(x0, x1, z0, z1):
        z0, z1 = min(z0, z1), max(z0, z1)
        i0, i1 = max(0, int(round(x0 / CELL))), min(NX, int(round(x1 / CELL)))
        j0, j1 = max(0, int(round((z0 - ZMIN) / CELL))), min(NZ, int(round((z1 - ZMIN) / CELL)))
        return i0, i1, j0, j1

    def cells(self, x0, x1, z0, z1):
        i0, i1, j0, j1 = self.span(x0, x1, z0, z1)
        for i in range(i0, i1):
            for j in range(j0, j1):
                yield i, j, (i + 0.5) * CELL, ZMIN + (j + 0.5) * CELL

    def put(self, i, j, h=None, top=None, side=None):
        if h is not None:
            self.h[i][j] = float(h)
            self.wild[i][j] = False
        if top is not None:
            self.top[i][j] = top
        if side is not None:
            self.side[i][j] = side

    def paint(self, x0, x1, z0, z1, h=None, top=None, side=None):
        for i, j, _x, _z in self.cells(x0, x1, z0, z1):
            self.put(i, j, h, top, side)

    def lift(self, x0, x1, z0, z1, dh, top=None, side=None):
        for i, j, _x, _z in self.cells(x0, x1, z0, z1):
            self.put(i, j, max(0.0, self.h[i][j] + dh), top, side)

    def gap(self, x0, x1, z0, z1, y0, y1):
        """An opening right through the ground: a cave, an arch."""
        for i, j, _x, _z in self.cells(x0, x1, z0, z1):
            self.gaps[i][j] = tuple(sorted(self.gaps[i][j] + ((float(y0), float(y1)),)))

    def road(self, points, width, top="path", side=None):
        """A way ``width`` wide from point to point, each (x, z, height),
        climbing in steps of two."""
        for (xa, za, ya), (xb, zb, yb) in zip(points, points[1:]):
            r = width / 2.0
            dx, dz = xb - xa, zb - za
            n = dx * dx + dz * dz
            for i, j, x, z in self.cells(min(xa, xb) - r, max(xa, xb) + r, min(za, zb) - r, max(za, zb) + r):
                f = min(1.0, max(0.0, ((x - xa) * dx + (z - za) * dz) / n))
                if max(abs(x - xa - dx * f), abs(z - za - dz * f)) <= r:
                    self.put(i, j, 2.0 * round((ya + (yb - ya) * f) / 2.0), top, side)

    def at(self, x, z):
        i = min(NX - 1, max(0, int(abs(x) / CELL)))
        j = min(NZ - 1, max(0, int((z - ZMIN) / CELL)))
        return self.h[i][j]

    def rects(self):
        """The cells glued into rectangles of one height and one look."""
        keys = [[(self.h[i][j], self.top[i][j], self.side[i][j], self.gaps[i][j])
                 if self.h[i][j] > 0 else None for j in range(NZ)] for i in range(NX)]
        for i0, i1, j0, j1, k in _glue(keys, None):
            yield (i0 * CELL, i1 * CELL, ZMIN + j0 * CELL, ZMIN + j1 * CELL) + k + (self.sunk(i0, i1, j0, j1),)

    def sunk(self, i0, i1, j0, j1) -> bool:
        """Is everything round this rectangle as high as it is, so that only
        its top can be seen?"""
        top = self.h[i0][j0] - 0.8
        ring = [(i, j) for i in range(i0, i1) for j in (j0 - 1, j1)] + [(i, j) for j in range(j0, j1) for i in (i0 - 1, i1)]
        for i, j in ring:
            if i < 0:
                continue                                    # the other half goes on from here
            if i >= NX or not 0 <= j < NZ or self.h[i][j] < top or self.gaps[i][j]:
                return False
        return not self.gaps[i0][j0]


def _survey() -> Land:
    """Draw the land: the sketch, then everything built into it."""
    L = Land()
    for i in range(NX):
        for j in range(NZ):
            x, z = (i + 0.5) * CELL, ZMIN + (j + 0.5) * CELL
            v = _sketch(x, z)
            if v < 1.0:
                continue
            if v > 32.0:
                # the mountain: blocks twice the size, in tall risers, and
                # bigger still further up
                n = 2 if v < 62.0 else 4
                x, z = (i // n + 0.5) * n * CELL, ZMIN + (j // n + 0.5) * n * CELL
                v = _sketch(x, z)
                v += _noise(x / 30.0, z / 30.0, 1) * min(16.0, (v - 26.0) * 0.6)
                h = 8.0 * round(v / 8.0)
                look = "rock" if _noise(x / 18.0, z / 18.0, 4) > -0.15 else "turf"
                L.put(i, j, max(24.0, h), "snow" if h > 104 else look, "rock")
                L.wild[i][j] = True
            else:
                v += _noise(x / 34.0, z / 34.0, 1) * min(2.2, v * 0.15)
                L.put(i, j, max(2.0, 4.0 * round(v / 4.0)))
    _cliff(L, 0, 100, -232, -204, 104, snow=True)
    _cliff(L, 0, 96, -212, -188, 84)
    _cliff(L, 84, 140, 176, 200, 44)
    _cliff(L, 92, 220, -200, -184, 48)
    _harbour_land(L)
    _farm_land(L)
    _south_land(L)
    _valley_land(L)
    _islet_land(L)
    _legs_land(L)
    _torso_land(L)
    _road_land(L)
    _wall_off(L)
    return L


def _valley_land(L: Land) -> None:
    """Between the legs: the landing, the church road up to the lap, a bank
    either side of it and the stream that the falls feed."""
    for x0, x1, h in ((64, 84, 0), (84, 88, 2), (88, 104, 4), (104, 120, 6), (120, 136, 8),
                      (136, 152, 10), (152, 164, 12), (164, 248, 14)):
        L.paint(x0, x1, -68, 68, h=h, top="turf")
        L.paint(x0, x1, -8, 8, top="path")
    L.paint(84, 88, -40, 40, top="shingle", side="rock")
    # the north bank: heathery hummocks between the road and the leg
    for x0, x1, z0, z1, dh in ((104, 112, 24, 36, 2), (112, 128, 20, 40, 2), (116, 124, 28, 40, 2),
                               (132, 152, 24, 40, 2), (136, 148, 32, 40, 2), (152, 160, 20, 36, 2)):
        L.lift(x0, x1, z0, z1, dh, top="heath")
    # the stream: from the pool under the falls, down the south side
    for x0, x1, h in ((84, 104, 2), (104, 120, 4), (120, 136, 6), (136, 152, 8), (152, 164, 10), (164, 216, 12)):
        L.paint(x0, x1, -32, -24, h=h, top="bed", side="rock")
    L.paint(84, 88, -32, -24, h=0)
    L.paint(212, 232, -40, -20, h=12, top="bed", side="rock")
    L.paint(204, 212, -36, -20, h=12, top="bed", side="rock")
    # the last bank before the south leg
    for x0, x1, dh in ((112, 132, 2), (140, 156, 2)):
        L.lift(x0, x1, -40, -32, dh, top="heath")


def _islet_land(L: Land) -> None:
    for i, j, x, z in L.cells(0, 72, -76, 76):
        d = (x / 66.0) ** 4 + (abs(z) / 66.0) ** 4 + _noise(x / 11.0, z / 11.0, 7) * 0.14
        h = 6 if d < 0.66 else (4 if d < 0.88 else (2 if d < 1.12 else 0))
        if abs(z) < 16 and x < 64:
            h = 6
        L.put(i, j, h, "turf" if h > 2 else "shingle", "rock")
    # the market stair goes down through the south lawn
    L.paint(24, 44, -64, -20, h=6, top="turf")
    L.paint(STAIR_X[0], STAIR_X[1], STAIR_Z[0], -16.0, h=0)
    # the shoals: skerries to run between
    for x0, x1, z0, z1, h in ((40, 52, 136, 148, 4), (44, 60, 132, 144, 2), (64, 72, 160, 172, 4),
                              (60, 72, 164, 176, 2), (0, 12, 160, 168, 2), (0, 8, 164, 172, 4),
                              (52, 64, -140, -128, 4), (48, 60, -144, -132, 2), (28, 36, -160, -152, 2),
                              (0, 16, -128, -104, 2), (0, 12, -124, -108, 4)):
        for i, j, _x, _z in L.cells(x0, x1, z0, z1):
            if L.h[i][j] < h:
                L.put(i, j, h, "turf" if h > 2 else "shingle", "rock")


def _harbour_land(L: Land) -> None:
    """North along the water: the quay, the row of boathouses, the racks."""
    L.paint(60, 84, 68, 232, h=0)
    L.paint(84, 104, 68, 176, h=QUAY, top="plank", side="pile")
    L.paint(84, 88, 68, 76, h=2, top="shingle", side="rock")
    L.paint(104, 124, 68, 176, h=QUAY, top="cobble", side="stone")
    L.paint(108, 124, 148, 176, h=6, top="turf")
    L.paint(124, 140, 152, 172, h=8, top="turf")
    for z in (96, 124):                                     # steps between them, up to the fields
        L.paint(116, 120, z, z + 8, h=6, top="path", side="stone")
        L.paint(120, 124, z, z + 8, h=8, top="path", side="stone")


def _farm_land(L: Land) -> None:
    """The farm's terraces and its yard, and the road up through them."""
    L.paint(124, 140, 76, 148, h=8, top="turf", side="stone")
    L.paint(140, 160, 76, 148, h=12, top="barley", side="stone")
    L.paint(160, 176, 76, 148, h=16, top="turf", side="stone")
    L.paint(140, 160, 116, 148, h=12, top="hay")
    L.paint(176, 220, 80, 148, h=TUN, top="turf", side="stone")
    L.paint(184, 212, 100, 124, top="cobble")
    # the farm road, a step at a time
    for x0, x1, h in ((124, 136, 8), (136, 140, 10), (140, 156, 12), (156, 160, 14), (160, 172, 16),
                      (172, 176, 18), (176, 188, 20)):
        L.paint(x0, x1, 104, 116, h=h, top="path")
    L.road(((196, 100, 20), (196, 88, 20), (188, 68, 14)), 12)


def _south_land(L: Land) -> None:
    """The beach, the rune meadow over the boat cave, the birch wood, the
    river's gorge."""
    L.paint(60, 72, -188, -68, h=0)
    L.paint(72, 84, -188, -164, h=0)
    L.paint(76, 96, -164, -68, h=2, top="sand")
    L.paint(72, 80, -92, -68, h=2, top="shingle", side="rock")
    L.paint(72, 80, -152, -128, h=2, top="sand")
    L.paint(84, 96, -184, -164, h=2, top="sand")
    L.paint(96, 100, -184, -148, h=2, top="sand")
    L.paint(96, 164, -144, -68, h=MEADOW)
    L.paint(96, 100, -144, -84, top="rock", side="rock")
    L.paint(100, 112, -76, -68, h=10)
    L.road(((90, -76, 2), (108, -76, 10), (120, -76, 16)), 8)
    for i, j, x, z in L.cells(100, 164, -144, -68):
        if _noise(x / 13.0, z / 13.0, 3) > 0.3 and not (x > 136 and -116 < z < -84):
            L.put(i, j, MEADOW + 2.0)
        if x < 144:
            L.side[i][j] = "rock"
    # the boat cave under it, the way down from there, the way up by the barrow
    L.gap(96, 140, *CAVE_Z, 0, 12)
    L.gap(120, 132, -88, -64, 0, 12)
    L.paint(140, 180, -112, -84, h=MEADOW)
    L.paint(140, 164, -104, -96, h=0)
    # hummocks, so the meadow rolls
    for x0, x1, z0, z1, dh in ((104, 120, -140, -128, 2), (108, 116, -136, -128, 2), (152, 164, -84, -72, 2),
                               (140, 160, -144, -132, 2)):
        L.lift(x0, x1, z0, z1, dh)
    # the river: down from the pool under the falls to the sea
    for x0, x1, z0, z1, h in ((212, 236, -172, -148, 18), (188, 212, -168, -152, 16), (164, 188, -168, -152, 12),
                              (140, 164, -168, -152, 8), (112, 140, -168, -152, 6), (96, 112, -172, -152, 2),
                              (84, 96, -172, -152, 0)):
        L.paint(x0, x1, z0, z1, h=h, top="bed", side="rock")
    # the mill's bank, over the river to the south
    L.paint(100, 212, -184, -172, h=14, top="turf", side="rock")
    L.paint(140, 164, -172, -168, h=14, side="rock")
    L.paint(164, 212, -172, -168, h=18, side="rock")
    L.paint(164, 212, -184, -172, h=18, side="rock")
    L.paint(160, 164, -184, -172, h=16, side="rock")
    # and the north bank, up out of the water at both ends
    L.paint(100, 164, -152, -144, h=14, top="turf", side="rock")
    L.road(((102, -148, 2), (118, -148, 10), (126, -148, 14)), 8)
    L.paint(164, 188, -152, -144, h=16, side="rock")
    L.paint(188, 236, -148, -140, h=20, side="rock")
    _cliff(L, 236, 256, -184, -136, 72)


def _legs_land(L: Land) -> None:
    """The troll's legs: boots dug in at the shore, knees up, an arch under
    each knee for the road to go through."""
    for sz in (-1, 1):
        for i in range(int(100 / CELL), int(248 / CELL)):
            x = i * CELL
            if x < 108:
                h, look = 34, "leather"
            elif x < 112:
                h, look = 32, "leather"
            elif x < 116:
                h, look = 26, "leather"
            elif x < 124:
                h, look = 20, "leather"
            elif x < 140:
                h, look = 18 + 2 * int((x - 124) // 4), "sock"
            elif x < 184:
                h, look = 26 + 2 * int((x - 140) // 4), "cloth"
            elif x < 200:
                h, look = 48, "cloth"
            else:
                h, look = 48 - 2 * int((x - 196) // 4), "cloth"
            for a, c, dy in ((40, 44, -6), (44, 64, 0), (64, 68, -6)):
                L.paint(x, x + CELL, sz * a, sz * c, h=max(16.0 if x >= 116 else 0.0, h + dy), top=look, side=look)
        za, zb = sz * 40, sz * 68
        L.gap(156, 164, za, zb, 12, 22)
        L.gap(164, 172, za, zb, 14, 28)
        L.gap(172, 200, za, zb, 14, 34)
        L.gap(200, 208, za, zb, 14, 28)
        L.gap(208, 212, za, zb, 14, 22)
        # stepping stones up to the instep, on the road's side
        for k, x in enumerate((104, 108, 112, 116)):
            L.paint(x, x + 4, sz * 32, sz * 40, h=8 + 4 * k, top="rock", side="rock")


CHEST = (60, 72, 80, 88, 96, 100)     # the sweater's front, a step back every four


def _torso_land(L: Land) -> None:
    """The belt to walk along, the chest leaning back over it, the
    shoulders the villages stand on, the pocket."""
    for i, j, x, z in L.cells(232, NX * CELL, -100, 100):
        az = abs(z)
        if az < 68 and x < 244:
            h = BELT if az < 48 else BELT - 2 * (int((az - 48) // 4) + 1)
            L.put(i, j, h, "belt", "belt")
            continue
        back = 0 if az < 44 else (4 if az < 60 else (8 if az < 72 else (12 if az < 84 else 20)))
        d = x - 244 - back
        if d < 0:
            continue
        h = CHEST[min(5, int(d // 4))]
        if az > 96:
            h = min(h, 88)
        elif az > 92:
            h = min(h, 96)
        ground = L.h[i][j]
        if ground >= h:
            continue
        L.put(i, j, h, "moss" if h >= 96 else "wool", "wool")
    # the tops of the shoulders, where the sleeves come in
    for sz in (-1, 1):
        L.paint(260, 316, sz * 56, sz * 92, h=SHOULDER, top="moss", side="wool")
        L.paint(256, 260, sz * 60, sz * 84, h=SHOULDER, top="moss", side="wool")
    # his back, and the mountain he leans on: nobody goes further
    _cliff(L, 304, 316, -100, 100, 148)
    # the beard lies down the sweater, a step proud of it
    for i, j, x, z in L.cells(244, 264, -36, 36):
        k = int((x - 244) // 4)
        if _hairy(z, k):
            L.put(i, j, CHEST[k + 1], "hair", "hair")
    # the pocket, the church's back door into it, and the button-hole
    L.gap(248, 296, -36, 36, LAP, 52)
    L.gap(232, 248, -4, 4, LAP, 26)
    L.gap(244, 248, -4, 4, BELT, 52)
    # under the north arm, the baths; under the south one, the moth stair
    L.paint(248, 256, 68, 84, h=32, top="cobble", side="rock")
    L.gap(256, 288, 68, 84, 32, 50)
    L.paint(248, 256, -84, -72, h=30, top="cobble", side="rock")
    L.paint(244, 248, -84, -72, h=28, top="cobble", side="rock")
    L.gap(256, 260, -84, -76, 32, 42)
    for y in (69.0, 88.0):
        L.gap(256, 260, -88, -84, y, y + 7.0)
    L.gap(256, 260, -80, -76, 54, 60)
    L.gap(260, 300, -88, -76, 32, 96)
    for i, j, _x, _z in L.cells(260, 284, -88, -80):
        L.gaps[i][j] = ((32.0, SHOULDER),)
    # the goats' chimney: down from the south shoulder, along, and out
    for i, j, _x, _z in L.cells(276, 288, -60, -48):
        L.gaps[i][j] = ((56.0, SHOULDER),)
        L.top[i][j], L.side[i][j] = "rock", "wool"
    L.gap(276, 288, -48, -36, 56, 66)
    for i, j, _x, _z in L.cells(276, 288, -36, -28):
        L.gaps[i][j] = ((LAP, 66.0),)
    # the worm's way up: under the lap, then through the pocket's floor
    for i, j, _x, _z in L.cells(224, 248, *WORM_Z):
        L.gaps[i][j] = tuple(sorted(L.gaps[i][j] + ((0.0, 12.0 if _x > 232 else 6.0),)))
    for i, j, _x, _z in L.cells(248, WORM_UP[1], *WORM_Z):
        L.gaps[i][j] = ((0.0, 52.0),)


FALL_Z = (-32.0, -24.0)       # where the falls come down through the beard


def _hairy(z: float, k: int = 4) -> bool:
    """Is there beard at ``z`` on the chest's ``k``-th step?  It comes to a
    point over the belt, and the falls have worn a gap in it."""
    return abs(z) < 9.0 + 6.5 * k and not FALL_Z[0] < z < FALL_Z[1]


def _road_land(L: Land) -> None:
    """The mountain road: from the farm round the back and up to the north
    shoulder."""
    L.road(((212, 134, 20), (298, 134, 62)), 12, top="path", side="rock")
    L.paint(292, 304, 128, 140, h=62, top="path", side="rock")
    L.road(((298, 128, 62), (298, 112, 70)), 12, top="path", side="rock")
    L.paint(292, 304, 104, 116, h=70, top="path", side="rock")
    L.road(((292, 110, 70), (256, 110, 88)), 12, top="path", side="rock")
    L.road(((256, 110, 88), (256, 92, 98)), 12, top="path", side="rock")
    L.paint(252, 264, 88, 92, h=98, top="path", side="rock")


def _flood(L: Land, start, onto) -> set:
    """Every cell got to from ``start`` where ``onto(here, there)`` lets a
    step be taken."""
    seen, queue = {start}, [start]
    while queue:
        i, j = queue.pop()
        for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if 0 <= a < NX and 0 <= b < NZ and (a, b) not in seen and onto((i, j), (a, b)):
                seen.add((a, b))
                queue.append((a, b))
    return seen


def _wall_off(L: Land) -> None:
    """Make sure of the mountain.  Its first blocks are raised out of a
    jump's reach of anywhere people walk, so nobody climbs out of the fjord;
    the ledges below a road, which somebody will fall on, are left as they
    are but always lead back down."""
    home = (0, int((0 - ZMIN) / CELL))
    for _ in range(60):
        raised = [0]

        def onto(c, d):
            here, there = L.h[c[0]][c[1]], L.h[d[0]][d[1]]
            if L.wild[d[0]][d[1]]:
                if there < here - 2.0:
                    L.wild[d[0]][d[1]] = False               # below: somebody's going to land there
                    return True
                if there - here <= 13.0:
                    L.h[d[0]][d[1]] = here + 14.0 + ((d[0] // 2 * 7 + d[1] // 2 * 3) % 3) * 2.0
                    raised[0] += 1
                return False
            return there - here <= 9.6
        _flood(L, home, onto)
        if not raised[0]:
            break
    # nowhere to fall into and not get out of
    for _ in range(60):
        got = _flood(L, home, lambda c, d: not L.wild[d[0]][d[1]] and L.h[d[0]][d[1]] - L.h[c[0]][c[1]] <= 9.6)
        back = _flood(L, home, lambda c, d: d in got and L.h[c[0]][c[1]] - L.h[d[0]][d[1]] <= 8.0)
        stuck = got - back
        if not stuck:
            return
        for i, j in sorted(stuck):
            out = [L.h[a][b] for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)) if (a, b) in back]
            if out:
                L.h[i][j] = min(out)


def _cliff(L: Land, x0, x1, z0, z1, h, snow=False) -> None:
    """Sheer mountain, ``h`` high at least, broken into blocks."""
    for i, j, x, z in L.cells(x0, x1, z0, z1):
        x, z = (i // 2) * 8.0 + 4.0, ZMIN + (j // 2) * 8.0 + 4.0
        L.put(i, j, 4.0 * round((h + _noise(x / 13.0, z / 13.0, 9) * 9.0) / 4.0),
              "snow" if snow else ("rock" if _noise(x / 9.0, z / 9.0, 5) > -0.2 else "turf"), "rock")
        L.wild[i][j] = True


# ============================================================ under the land
class Under:
    """What is hollowed out below: open cells with a floor and a ceiling of
    their own; the rock round them is whatever is left."""
    N, M = 71, 40                   # x 0..284, z -120..40
    Z0 = -120.0
    DEEP = -30.0

    def __init__(self):
        self.open: List[List[Optional[Tuple]]] = [[None] * self.M for _ in range(self.N)]

    def cells(self, x0, x1, z0, z1):
        for i in range(max(0, int(round(x0 / CELL))), min(self.N, int(round(x1 / CELL)))):
            for j in range(max(0, int(round((z0 - self.Z0) / CELL))), min(self.M, int(round((z1 - self.Z0) / CELL)))):
                yield i, j, (i + 0.5) * CELL, self.Z0 + (j + 0.5) * CELL

    def room(self, x0, x1, z0, z1, floor, ceiling=ROOF, look="cave"):
        """Open cells; ``floor`` None leaves the floor to somebody else (a
        stair)."""
        for i, j, _x, _z in self.cells(x0, x1, z0, z1):
            self.open[i][j] = (floor, ceiling, look)

    def dome(self, x0, x1, z0, z1, drop):
        """A ceiling that comes down toward its edges, in blocks."""
        for i, j, x, z in self.cells(x0, x1, z0, z1):
            cell = self.open[i][j]
            if cell is None:
                continue
            edge = min(x1 - x, z - z0, z1 - z)
            low = max(0.0, drop - max(0.0, edge - 2.0) * 0.5)
            low += (1.0 + _noise(x / 7.0, z / 7.0, 21)) * 1.2
            self.open[i][j] = (cell[0], min(cell[1], ROOF - round(low)), cell[2])


def _hollow() -> Under:
    U = Under()
    # the market: a sunken square with terraces round it for the stalls
    U.room(0, 72, -32, 32, UNDER)
    U.dome(0, 72, -32, 32, 3.0)
    U.room(0, 24, -16, 16, UNDER - 2.0)
    U.room(0, 72, 20, 32, UNDER + 2.0, ROOF - 1.0)
    U.room(56, 72, -8, 32, UNDER + 2.0, ROOF - 1.0)
    U.room(STAIR_X[0], STAIR_X[1], -60, -4, None)
    # the worm's way, and the grotto it goes through
    U.room(72, WORM_UP[0], *WORM_Z, UNDER, ROOF - 4.0)
    U.room(104, 152, -48, -4, UNDER)
    U.dome(104, 152, -48, -4, 4.0)
    U.room(108, 148, -16, -4, UNDER + 2.0, ROOF - 2.0)
    U.room(116, 136, -44, -36, UNDER)
    U.room(WORM_UP[0], WORM_UP[1], *WORM_Z, None)
    # the way up to the boat cave
    U.room(120, 132, -84, -36, None)
    return U


def _dig(b, h: Half, U: Under) -> None:
    """Floors, ceilings and the rock round one half of the hollows."""
    rng = random.Random(0xD16)
    n, m = U.N, U.M

    def at(i0, i1, j0, j1):
        return i0 * CELL, i1 * CELL, U.Z0 + j0 * CELL, U.Z0 + j1 * CELL
    floors = [[None if c is None or c[0] is None else (c[0], c[2]) for c in row] for row in U.open]
    for i0, i1, j0, j1, (y, look) in _glue(floors, None):
        x0, x1, z0, z1 = at(i0, i1, j0, j1)
        hbox(h, x0, x1, U.DEEP, y, z0, z1, CAVE_FLOOR if look == "cave" else LOOK[look], studs=True)
    ceilings = [[None if c is None or c[1] >= ROOF else c[1] for c in row] for row in U.open]
    for i0, i1, j0, j1, y in _glue(ceilings, None):
        x0, x1, z0, z1 = at(i0, i1, j0, j1)
        hbox(h, x0, x1, y, ROOF, z0, z1, CAVE[int(-y) % 3])
    walls = [[None] * m for _ in range(n)]
    for i in range(n):
        for j in range(m):
            if U.open[i][j] is not None:
                continue
            for a in range(max(0, i - 1), min(n, i + 2)):
                for c in range(max(0, j - 1), min(m, j + 2)):
                    if U.open[a][c] is not None:
                        walls[i][j] = "wall"
    for i0, i1, j0, j1, _k in _glue(walls, None):
        x0, x1, z0, z1 = at(i0, i1, j0, j1)
        hbox(h, x0, x1, U.DEEP, ROOF, z0, z1, rng.choice(CAVE))


# ================================================================== helpers
def box(b, x0, x1, y0, y1, z0, z1, c, **kw):
    """A box by its extents."""
    wrap = kw.pop("wrap", "")
    if wrap:
        kw["decal"] = wrap
    p = b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0],
              [x1 - x0, y1 - y0, z1 - z0], c, **kw)
    if wrap:
        p["dw"] = 1                     # printed all the way round
    return p


def hbox(h: Half, x0, x1, y0, y1, z0, z1, c, **kw):
    """A box on ``h``'s half, x given as distances from the middle."""
    lo, hi = h.xs(x0, x1)
    return box(h.b, lo, hi, y0, y1, min(z0, z1), max(z0, z1), c, **kw)


TURN = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}
OUT = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}


def panel(b, x, y, z, w, hgt, facing, colour, decal="", d=0.12, **kw):
    """A flat board whose face looks along ``facing``; ``x, z`` is the plane
    of its back."""
    ox, oz = OUT[facing]
    kw.setdefault("collide", False)
    if not kw["collide"]:
        d = min(d, 0.18)                # flat on the wall: nothing to walk through
    return b.box([x + ox * d / 2.0, y, z + oz * d / 2.0], [w, hgt, d], colour,
                 r=[0.0, TURN[facing], 0.0], decal=decal, **kw)


def zone(b, h: Half, x0, x1, z0, z1) -> List[float]:
    """A rectangle of the half's, in the world's own measures, for a rig."""
    lo, hi = h.xs(x0, x1)
    return [round(lo + b.ox, 2), round(hi + b.ox, 2), round(z0 + b.oz, 2), round(z1 + b.oz, 2)]


def window(b, x, y, z, w, hgt, facing) -> None:
    """A lit window, frame and all."""
    panel(b, x, y, z, w, hgt, facing, GLASS, decal="trolls_window", d=0.16, material="neon")


def sticker(b, x, y, z, w, hgt, facing, decal, d=0.1):
    """Only the picture itself, stuck on whatever is behind it."""
    return panel(b, x, y, z, w, hgt, facing, "#ffffff", decal=decal, d=d, alpha=-1.0)


def words(text: str, w: float, hgt: float, back: str = "#f2ead2", ink: str = "#3a2618") -> str:
    return sign_decal(text, back, ink, w / hgt)


def bays(b, x0, x1, y0, y1, z0, z1, c, wrap="trolls_rosemal", bay=7.0, **kw) -> None:
    """A long board painted in bays, so the pattern keeps its shape."""
    along_x = x1 - x0 > z1 - z0
    n = max(1, int(round(max(x1 - x0, z1 - z0) / bay)))
    for k in range(n):
        if along_x:
            box(b, x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n, y0, y1, z0, z1, c, wrap=wrap, **kw)
        else:
            box(b, x0, x1, y0, y1, z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n, c, wrap=wrap, **kw)


def boards(b, x0, x1, z0, z1, y0, y1, c="#8a6a48", size=12.0) -> None:
    """A planked floor, a square at a time."""
    n, m = max(1, int(round((x1 - x0) / size))), max(1, int(round((z1 - z0) / size)))
    for i in range(n):
        for j in range(m):
            box(b, x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n, y0, y1,
                z0 + (z1 - z0) * j / m, z0 + (z1 - z0) * (j + 1) / m, c, wrap="trolls_plank")


def steps(b, axis, near, far, lo, hi, y_near, y_far, c, rise=1.0, thick=0.0, fill=None, **kw):
    """A stair whose last tread is flush with ``y_far``: solid down to
    ``fill``, or open underneath with treads ``thick`` deep."""
    n = max(1, int(math.ceil(abs(y_far - y_near) / rise - 1e-6)))
    dy, run = (y_far - y_near) / n, (far - near) / n
    for i in range(n):
        a, e = sorted((near + run * i, near + run * (i + 1)))
        y = y_near + dy * (i + 1)
        base = y - thick if thick else fill
        if axis == "x":
            box(b, a, e, base, y, lo, hi, c, **kw)
        else:
            box(b, lo, hi, base, y, a, e, c, **kw)


def hsteps_x(h: Half, near, far, z0, z1, y_near, y_far, c, **kw):
    steps(h.b, "x", h.x(near), h.x(far), min(z0, z1), max(z0, z1), y_near, y_far, c, **kw)


def hsteps_z(h: Half, near, far, x0, x1, y_near, y_far, c, **kw):
    lo, hi = h.xs(x0, x1)
    steps(h.b, "z", near, far, lo, hi, y_near, y_far, c, **kw)


LOOK = {
    "path": PATH, "sand": SAND, "shingle": "#aeb4b8", "rock": SCREE, "snow": "#f2f6fb", "moss": MOSS,
    "cloth": CLOTH[0], "leather": LEATHER[0], "sock": SOCK[0], "belt": "#4a3222", "plank": PLANK,
    "bed": "#5d7a86", "heath": "#6aa84a", "barley": "#e2c04e", "hay": "#a8c84a", "cobble": "#b4aa9c",
}
SIDE = {
    "earth": EARTH, "rock": ROCK, "cloth": CLOTH, "leather": LEATHER, "sock": SOCK,
    "belt": ("#4a3222", "#523828"), "pile": ("#7a6a58", "#726250"), "stone": ("#a8a49c", "#9c9890", "#b2aea4"),
}
BANKS = {"earth": "trolls_bank", "rock": "trolls_rock", "stone": "trolls_drystone", "pile": "trolls_piles"}


def _raise(b, h: Half, L: Land) -> None:
    """Stand the surveyed land up on one half."""
    rng = random.Random(0x7011)
    for x0, x1, z0, z1, top, look, side, gaps, sunk in L.rects():
        body = WOOL[h.team] if side == "wool" else HAIR[h.team] if side == "hair" else SIDE[side]
        tone = body[rng.randrange(len(body))]
        if look == "turf":
            lid = TURFS[int(top // 2) % len(TURFS)]
        elif look in ("wool", "hair"):
            lid = tone
        else:
            lid = LOOK[look]
        if sunk:
            hbox(h, x0, x1, 0.0, top, z0, z1, lid, studs=look != "hair",
                 material="grass" if look in ("turf", "heath", "hay") else "", wrap="trolls_hair" if look == "hair" else "")
            continue
        solid = [(0.0, top)]
        for ya, yb in gaps:
            cut = []
            for a, c in solid:
                if ya > a:
                    cut.append((a, min(c, ya)))
                if yb < c:
                    cut.append((max(a, yb), c))
            solid = cut
        for a, c in solid:
            if c - a < 1e-6:
                continue
            if c == top and look == side:
                # one stuff through and through
                hbox(h, x0, x1, a, c, z0, z1, tone, studs=look != "hair",
                     wrap={"hair": "trolls_hair", "rock": "trolls_rock"}.get(side, ""))
                continue
            colour, turfy = (lid, look in ("turf", "heath", "hay")) if c == top else (PATH, False)
            t = min(0.8, (c - a) / 2.0)
            hbox(h, x0, x1, a, c - t, z0, z1, tone, wrap=BANKS.get(side, "") if c - a > 1.7 else "")
            hbox(h, x0, x1, c - t, c, z0, z1, colour, studs=True, material="grass" if turfy else "")


# ================================================================ small stuff
def solid(h: Half, x, z, y, w, t, d, c, **kw):
    """A box standing on ``y``."""
    return hbox(h, x - w / 2.0, x + w / 2.0, y, y + t, z - d / 2.0, z + d / 2.0, c, **kw)


def ornament(h: Half, x, z, y, w, t, d, c, **kw):
    return solid(h, x, z, y, w, t, d, c, collide=False, **kw)


BIRCHES: List[Tuple[float, float, float, float, float]] = []     # x, y, z, size, seed: for the wind


def birch(h: Half, x, z, y, s=1.0) -> None:
    """A birch: a white stem with black bands; its crown is a rig's, so that
    the wind can have it."""
    t = 9.0 * s
    solid(h, x, z, y, 1.5 * s, t, 1.5 * s, BIRCH, wrap="trolls_birch")
    BIRCHES.append((h.x(x), y + t, z, s, round(x * 1.7 + z * 0.9, 1)))


def pine(h: Half, x, z, y, s=1.0) -> None:
    """A spruce, in blocks."""
    around = [LANDS[0].at(x + dx, z + dz) for dx in (-6.4, -3.2, 0.0, 3.2, 6.4) for dz in (-5.8, -2.9, 0.0, 2.9, 5.8)]
    foot = max(5.6, 5.8 * s, max(around) - y + 5.5 if max(around) < y + 5.0 else 0.0)       # clear of heads on the bank beside it
    solid(h, x, z, y, 1.3 * s, foot + 11.2 * s, 1.3 * s, "#5a4030")
    for k in range(5):
        w = (9.0 - 1.85 * k) * s
        solid(h, x, z, y + foot + 2.3 * k * s, w, 2.3 * s, w, PINE[(k + int(x)) % 3], wrap="trolls_needles")


def rock(h: Half, x, z, y, s=1.0, moss=True) -> None:
    """A boulder: three blocks leaning on one another."""
    solid(h, x, z, y, 4.6 * s, 2.6 * s, 3.8 * s, ROCK[int(x + z) % 4], wrap="trolls_rock")
    solid(h, x + 0.5 * s, z - 0.3 * s, y + 2.6 * s, 3.0 * s, 1.3 * s, 2.6 * s, ROCK[int(x + z + 1) % 4])
    solid(h, x - 2.6 * s, z + 1.2 * s, y - 0.08, 1.8 * s, 1.5 * s, 2.0 * s, ROCK[int(x + z + 2) % 4])
    if moss and int(x + z) % 2:
        ornament(h, x + 0.5 * s, z - 0.3 * s, y + 3.9 * s, 2.4 * s, 0.14, 2.0 * s, MOSS)


def tuft(h: Half, x, z, y, c, n=3, seed=1.0) -> None:
    """A clump of flowers or heather, small enough to walk through."""
    x = (math.floor(x / CELL) + 0.5) * CELL + max(-0.9, min(0.9, x - (math.floor(x / CELL) + 0.5) * CELL))
    z = (math.floor(z / CELL) + 0.5) * CELL + max(-0.9, min(0.9, z - (math.floor(z / CELL) + 0.5) * CELL))
    ornament(h, x, z, y, 1.9, 0.4, 1.7, "#3f8f3a", wrap="trolls_leaves")
    for k in range(min(n, 4)):
        a = k * 2.2 + seed
        ornament(h, x + math.cos(a) * 0.62, z + math.sin(a) * 0.55, y + 0.4, 0.7, 0.5 + 0.3 * (k % 2), 0.7,
                 c if isinstance(c, str) else c[k % len(c)])


def lamp(h: Half, x, z, y, tall=9.0, arm=0) -> None:
    """A lantern on a post, the arm toward +z or -z if there is one."""
    solid(h, x, z, y, 0.9, tall, 0.9, TAR)
    solid(h, x, z, y, 1.7, 0.9, 1.7, "#8d8a86")
    if arm:
        ornament(h, x, z + arm * 1.2, y + tall - 0.6, 0.5, 0.5, 2.6, TAR)
        ornament(h, x, z + arm * 2.2, y + tall - 2.4, 1.2, 1.8, 1.2, LAMP, material="neon")
        ornament(h, x, z + arm * 2.2, y + tall - 0.65, 1.6, 0.4, 1.6, IRON)
        return
    solid(h, x, z, y + tall, 1.3, 1.9, 1.3, LAMP, material="neon")
    solid(h, x, z, y + tall + 1.9, 1.9, 0.5, 1.9, IRON)


def barrel(h: Half, x, z, y, s=1.0, c="#8a5a32") -> None:
    h.cyl(x, y + 1.9 * s, z, 3.4 * s, 3.8 * s, 3.4 * s, c)
    for k in (0.8, 3.0):
        h.cyl(x, y + k * s, z, 3.52 * s, 0.4 * s, 3.52 * s, IRON, collide=False)


def crate(h: Half, x, z, y, s=3.6, c="#a9793f") -> None:
    solid(h, x, z, y, s, s, s, c, wrap="trolls_plank")


def fence(h: Half, x0, z0, x1, z1, y, c=TAR_LIGHT, up=3.0) -> None:
    """A rail fence along x or along z: solid, a leg up to get over."""
    along_x = abs(x1 - x0) > abs(z1 - z0)
    n = max(1, int(round((abs(x1 - x0) if along_x else abs(z1 - z0)) / 7.0)))
    for k in range(n + 1):
        f = k / float(n)
        solid(h, x0 + (x1 - x0) * f, z0 + (z1 - z0) * f, y, 0.8, up + 0.5, 0.8, c)
    for yy in (1.0, up - 0.7):
        if along_x:
            hbox(h, min(x0, x1) + 0.4, max(x0, x1) - 0.4, y + yy, y + yy + 0.6, z0 - 0.2, z0 + 0.2, c)
        else:
            hbox(h, x0 - 0.2, x0 + 0.2, y + yy, y + yy + 0.6, min(z0, z1) + 0.4, max(z0, z1) - 0.4, c)


def drystone(h: Half, x0, x1, z0, z1, y, up=3.0) -> None:
    """A dry-stone wall: cover, chest-high."""
    z0, z1 = min(z0, z1), max(z0, z1)
    n = max(1, int(round(max(x1 - x0, z1 - z0) / 6.5)))
    for k in range(n):
        if x1 - x0 > z1 - z0:
            hbox(h, x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n, y, y + up, z0, z1, "#a8a49c", wrap="trolls_drystone")
        else:
            hbox(h, x0, x1, y, y + up, z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n, "#a8a49c", wrap="trolls_drystone")
    hbox(h, x0 - 0.15, x1 + 0.15, y + up, y + up + 0.5, min(z0, z1) - 0.15, max(z0, z1) + 0.15, "#b8b4aa")


def signpost(h: Half, x, z, y, boards, facing="in", tall=0.0) -> None:
    """A post with fingerboards, over everybody's head: ``boards`` are
    (text, width)."""
    tall = 5.9 + 1.9 * len(boards)
    solid(h, x, z, y, 0.9, tall, 0.9, TAR)
    face = h.inward if facing == "in" else (h.outward if facing == "out" else facing)
    ox, oz = OUT[face]
    for k, (text, w) in enumerate(boards):
        yy = y + tall - 1.1 - 1.9 * k
        panel(h.b, h.x(x) + ox * 0.45, yy, z + oz * 0.45, w, 1.6, face, "#f2ead2",
              decal=words(text, w, 1.6), d=0.3)


def boat(h: Half, x, z, y, along="z", length=13.0, c="#a8402e", trim=WHITE, oars=True) -> None:
    """A rowing boat, drawn in blocks: solid, and you can stand in it."""
    L, w = length / 2.0, 2.4

    def bx(a0, a1, y0, y1, s0, s1, col, **kw):
        if along == "x":
            hbox(h, x + a0, x + a1, y + y0, y + y1, z + s0, z + s1, col, **kw)
        else:
            hbox(h, x + s0, x + s1, y + y0, y + y1, z + a0, z + a1, col, **kw)
    bx(-L + 1.6, L - 1.6, 0.0, 0.7, -w + 0.6, w - 0.6, PLANK)
    for s in (-1, 1):
        lo, hi = sorted((s * (w - 0.6), s * w))
        bx(-L + 1.6, L - 1.6, 0.0, 2.2, lo, hi, c, wrap="trolls_plank")
        lo, hi = sorted((s * (w - 0.7), s * (w + 0.12)))
        bx(-L + 1.6, L - 1.6, 2.2, 2.5, lo, hi, trim)
    for e in (-1, 1):
        a0, a1 = sorted((e * (L - 1.6), e * (L - 0.6)))
        bx(a0, a1, 0.2, 2.6, -w + 0.7, w - 0.7, c)
        a0, a1 = sorted((e * (L - 0.6), e * (L + 0.4)))
        bx(a0, a1, 0.8, 3.6, -0.7, 0.7, trim)
    for a in (-L * 0.38, L * 0.32):
        bx(a - 0.5, a + 0.5, 1.2, 1.6, -w + 0.6, w - 0.6, PLANK_DARK)
    if oars:
        bx(-L * 0.5, L * 0.5, 1.6, 1.9, 0.5, 0.85, PLANK)


def house(h: Half, x0, x1, z0, z1, y, wall, tall=9.0, ridge="x", doors=(), windows=(), roof="turf",
          floor=PLANK, trim=WHITE, tiers=4, rise=1.6, over=1.6, inside=None, t=1.0, chimney=None,
          plinth=0.0) -> float:
    """A timber house with a turf (or shingle) roof you can stand on.

    ``doors`` are (side, from, to) and ``windows`` (side, middle, sill), the
    side "in", "out", "z-" or "z+" and distances along that wall; returns
    the height of the ridge.  Everything is solid but the trim."""
    b = h.b
    side_of = {"in": h.inward, "out": h.outward, "z-": "z-", "z+": "z+"}
    y1 = y + tall
    if plinth:
        hbox(h, x0 - 0.3, x1 + 0.3, y, y + plinth, z0 - 0.3, z1 + 0.3, "#8d8a86", wrap="trolls_drystone")
    hbox(h, x0 + t, x1 - t, y + plinth, y + plinth + 0.3, z0 + t, z1 - t, floor, wrap="trolls_plank")
    base = y + plinth
    holes: Dict[str, List[Tuple[float, float, float]]] = {}
    for side, a, c in doors:
        holes.setdefault(side, []).append((a, c, base + 8.2))
    for side in ("in", "out", "z-", "z+"):
        gaps = sorted(holes.get(side, ()))
        lo, hi = (z0, z1) if side in ("in", "out") else (x0 + t, x1 - t)
        cursor = lo
        runs = []
        for a, c, head in gaps:
            runs += [(cursor, a, base, y1), (a, c, head, y1)]
            cursor = c
        runs.append((cursor, hi, base, y1))
        for a, c, ya, yb in runs:
            if c - a < 0.05 or yb - ya < 0.05:
                continue
            if side == "in":
                hbox(h, x0, x0 + t, ya, yb, a, c, wall, wrap="trolls_staves")
            elif side == "out":
                hbox(h, x1 - t, x1, ya, yb, a, c, wall, wrap="trolls_staves")
            elif side == "z-":
                hbox(h, a, c, ya, yb, z0, z0 + t, wall, wrap="trolls_staves")
            else:
                hbox(h, a, c, ya, yb, z1 - t, z1, wall, wrap="trolls_staves")
        # white boards round the doorways
        for a, c, head in gaps:
            for e in (a - 0.7, c):
                _trim(h, side, x0, x1, z0, z1, e, e + 0.7, base, head + 0.7, trim)
            _trim(h, side, x0, x1, z0, z1, a, c, head, head + 0.7, trim)
    for x, sx in ((x0, -1), (x1, 1)):                       # and at the corners
        for z, sz in ((z0, -1), (z1, 1)):
            xa, xb = sorted((x - sx * 0.8, x + sx * 0.24))
            hbox(h, xa, xb, base, y1, z - sz * 0.8, z + sz * 0.24, trim)
    for side, mid, sill in windows:
        face = side_of[side]
        wx = {"in": h.x(x0), "out": h.x(x1)}.get(side, h.x(mid))
        wz = {"z-": z0, "z+": z1}.get(side, mid)
        window(b, wx, base + sill + 1.7, wz, 4.0, 4.2, face)
    # the roof, a step at a time
    lid = {"turf": (TURFS[0], TURFS[1], TURFS[2]), "shingle": (SHINGLE, "#54423a", "#443530")}[roof]
    hbox(h, x0 - over, x1 + over, y1, y1 + 0.8, z0 - over, z1 + over, TAR_LIGHT)
    top = y1 + 0.8
    half = ((z1 - z0) if ridge == "x" else (x1 - x0)) / 2.0 + over
    step = half / (tiers + 0.35)
    for k in range(tiers):
        inset = step * k
        kw = dict(studs=True, material="grass") if roof == "turf" else dict(wrap="trolls_shakes")
        if ridge == "x":
            hbox(h, x0 - over, x1 + over, top, top + rise, z0 - over + inset, z1 + over - inset, lid[k % 3], **kw)
            for zz, s2 in ((z0 - over + inset, 1), (z1 + over - inset, -1)):
                hbox(h, x0 - over - 0.35, x0 - over, top - 0.2, top + rise + 0.2, zz, zz + s2 * (step + 0.3), trim, collide=False)
        else:
            hbox(h, x0 - over + inset, x1 + over - inset, top, top + rise, z0 - over, z1 + over, lid[k % 3], **kw)
            for x, s2 in ((x0 - over + inset, 1), (x1 + over - inset, -1)):
                hbox(h, x, x + s2 * (step + 0.3), top - 0.2, top + rise + 0.2, z0 - over - 0.35, z0 - over, trim, collide=False)
        top += rise
    if chimney:
        cx, cz = chimney
        hbox(h, cx - 1.2, cx + 1.2, y1 + 0.8, top + 2.6, cz - 1.2, cz + 1.2, "#8d8a86", wrap="trolls_drystone")
        hbox(h, cx - 1.6, cx + 1.6, top + 2.6, top + 3.2, cz - 1.6, cz + 1.6, "#6a6864")
        SMOKES.append((h.x(cx), top + 3.4, cz))
    return top


SMOKES: List[Tuple[float, float, float]] = []                    # chimneys with a fire under them


def _trim(h: Half, side, x0, x1, z0, z1, a, c, ya, yb, col) -> None:
    if side == "in":
        hbox(h, x0 - 0.18, x0, ya, yb, a, c, col, collide=False)
    elif side == "out":
        hbox(h, x1, x1 + 0.18, ya, yb, a, c, col, collide=False)
    elif side == "z-":
        hbox(h, a, c, ya, yb, z0 - 0.18, z0, col, collide=False)
    else:
        hbox(h, a, c, ya, yb, z1, z1 + 0.18, col, collide=False)


# =============================================================== the trolls
SLEEVE_X = (128.0, 260.0)


def _sleeve(x: float) -> Tuple[float, float, float]:
    """An arm at ``x``: how far out its middle is, its top and half its width."""
    f = (x - SLEEVE_X[0]) / (SLEEVE_X[1] - SLEEVE_X[0])
    return 20.0 + 52.0 * f, 62.0 + 38.0 * f, 11.0 + 4.0 * f


FOLDS = 22


def _fold(k: int) -> Tuple[float, float, float, float, float]:
    """The ``k``-th fold of a sleeve: x0, x1, its middle, top and half width."""
    step = (SLEEVE_X[1] - SLEEVE_X[0]) / FOLDS
    x0 = SLEEVE_X[0] + k * step
    zc, _t, w = _sleeve(x0 + step / 2.0)
    return x0, x0 + step, zc, _sleeve(x0 + step)[1], w


def _arms(b, h: Half) -> None:
    """The sleeves, hand to shoulder: every fold is a step up."""
    wool = WOOL[h.team]
    for sz in (-1, 1):
        for k in range(FOLDS):
            x0, x1, zc, top, w = _fold(k)
            zc *= sz
            cuff, band = k == 0, k % 5 == 3
            c = CREAM if cuff or band else wool[k % 3]
            if cuff:
                w += 1.2
            top = min(top, SHOULDER - 0.1)
            for y0, y1, ww in ((top - 2.0, top, w - 2.6), (top - 14.0, top - 2.0, w),
                               (top - 19.0, top - 14.0, w - 4.0)):
                hbox(h, x0, x1, y0, y1, zc - ww, zc + ww, c, studs=(y1 == top),
                     wrap="" if y1 == top else "trolls_ribs")


def _rope_top(x: float) -> float:
    """How high the rope is ``x`` from the middle: it sags to the hall."""
    return ROPE_MID + (ROPE_END - ROPE_MID) * min(1.0, abs(x) / 88.0) ** 1.4


def _rope(b, h: Half) -> None:
    """The rope, thick as a street: three strands with the walk between."""
    for k in range(28):
        x0 = 5.0 * k
        top = round(_rope_top(x0 + 2.5), 2)
        c, d = ROPE[k % 2], ROPE[(k + 1) % 2]
        hbox(h, x0, x0 + 5.0, top - 10.0, top, -6.0, 6.0, c, wrap="trolls_rope")
        if not (82.0 < x0 < 127.0 or x0 < 9.0):          # (but not in the fists, or over the knot)
            for sz in (-1, 1):
                up = 2.5 if k % 2 else 2.8
                hbox(h, x0, x0 + 5.0, top - 8.5, top + up, sz * 6.0, sz * 8.2, d, wrap="trolls_rope")
        hbox(h, x0, x0 + 5.0, top - 12.6, top - 10.0, -4.2, 4.2, d, wrap="trolls_rope")
    # the loose end, behind the last fist: frayed into threads
    for i, (y, z, lx) in enumerate(((60.0, -3.6, 15.0), (57.6, 3.2, 19.0), (54.4, -1.4, 12.0), (52.6, 3.8, 9.0),
                                    (58.6, 0.0, 23.0))):
        hbox(h, 140.0, 140.0 + lx, y - 1.1, y + 1.1, z - 1.2, z + 1.2, ROPE[i % 2], wrap="trolls_rope")


def _fists(b, h: Half) -> None:
    """Two fists on the rope: four fingers over it like four low steps, a
    thumb along it, a wrist going back into each cuff."""
    for x0, side in ((86.0, 1), (109.4, -1)):
        for f in range(4):
            xa = x0 + f * 4.4
            xb = xa + 4.1
            top = ROPE_END + (1.7, 3.2, 3.2, 1.7)[f]
            hbox(h, xa, xb, ROPE_END - 1.0, top, -8.4, 8.4, STONE[f % 4], studs=True, wrap="")
            for sz in (-1, 1):
                out = 12.4 if sz == side else 11.4
                low = 45.0 + (f % 2) * 1.2
                hbox(h, xa, xb, low, top - 1.1, sz * 8.4, sz * out, STONE[(f + 1) % 4])
            hbox(h, xa, xb, 44.2, 49.0, -8.4, 8.4, STONE[(f + 2) % 4])
            # the nails, on the side the fingers come round to
            zf = -side * 11.4
            hbox(h, xa + 0.7, xb - 0.7, 46.8, 51.0, zf, zf - side * 0.3, "#d6d2c6", collide=False)
        # the thumb, laid along the rope
        hbox(h, x0 - 6.0, x0 - 0.3, 55.0, 64.6, side * 8.4, side * 13.4, STONE[2], studs=True)
        hbox(h, x0 - 5.4, x0 - 2.2, 57.0, 62.6, side * 13.4, side * 13.7, "#d6d2c6", collide=False)
        # the heel of the hand and the wrist, back into the cuff
        far = x0 + 17.4
        n = 5 if side > 0 else 1
        for k in range(n):
            f = k / 4.0 if n > 1 else 1.0
            xa = far + (SLEEVE_X[0] - far) * k / n
            xb = far + (SLEEVE_X[0] - far) * (k + 1) / n
            zc = side * (13.0 + 6.0 * f)
            inner = zc - side * 4.0
            if xa < 140.0 and abs(inner) < 8.3:
                inner = side * 8.3
            hbox(h, xa, xb, 46.0, 60.0 + f * 1.6, inner, zc + side * 8.0, STONE[k % 4], studs=True)


def _seg(p, a, c, ra, rc) -> bool:
    """Is ``p`` inside a rounded bar from ``a`` to ``c``, ``ra`` thick at one
    end and ``rc`` at the other?"""
    d = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
    q = (p[0] - a[0], p[1] - a[1], p[2] - a[2])
    n = d[0] * d[0] + d[1] * d[1] + d[2] * d[2]
    f = min(1.0, max(0.0, (q[0] * d[0] + q[1] * d[1] + q[2] * d[2]) / n))
    r = ra + (rc - ra) * f
    return sum((q[k] - d[k] * f) ** 2 for k in range(3)) < r * r


def _ell(p, c, r) -> bool:
    x, y, z = (p[0] - c[0]) / r[0], (p[1] - c[1]) / r[1], (p[2] - c[2]) / r[2]
    return x * x + y * y + z * z < 1.0


def _skrubb(u, v, w):
    """Old Skrubb, red's: a cap down to his brows, a nose like a boulder,
    his teeth gritted.  (u toward the middle of the map, v up, w along z.)"""
    aw = abs(w)
    p, q = (u, v, w), (u, v, aw)
    # the cap, its band, and the tail of it flopped over one ear
    if v > 20 and _ell(p, (-6, 22, 0), (37, 32, 41)):
        return "band" if v < 28 and _ell(p, (-6, 22, 0), (40, 60, 44)) else "cap"
    if 19 < v < 28 and _ell((u, 0, w), (-6, 0, 0), (40, 1, 44)):
        return "band"
    if _seg(p, (-8, 48, 6), (-12, 58, 26), 17, 13) or _seg(p, (-12, 58, 26), (-8, 38, 50), 13, 8):
        return "cap"
    if _ell(p, (-7, 31, 53), (8, 8, 8)):
        return "bobble"
    if _ell(q, (35, 4, 16), (10, 8.6, 9.6)):
        return ""
    if abs(v + 26 + (aw / 20.0) ** 2 * 3.5) < 5.0 and aw < 22 and u > 20:
        return ""
    if _seg(q, (31, 10, 5), (24, 19, 34), 6.4, 5.4):
        return "brow"
    if _seg(p, (30, 8, 0), (45, -6, 0), 7.5, 12) or _seg(p, (45, -6, 0), (46, -13, 0), 12, 12.5) or \
            _ell(q, (38, -15, 10.5), (9, 7.5, 7.5)):
        return "nose"
    if _ell(p, (57, -10, 5), (3.6, 3.6, 3.6)):
        return "wart"
    if (_ell(p, (-4, 8, 0), (33, 34, 37)) or _ell(p, (6, -22, 0), (31, 25, 39)) or
            _ell(q, (24, -10, 23), (14, 12, 14)) or _ell(p, (19, -36, 0), (18, 10, 27))):
        return "stone"
    if (_ell(q, (-4, 2, 47), (6.5, 17, 14)) or _seg(q, (-6, 12, 54), (-12, 26, 62), 6, 2.5)) and \
            not _ell(q, (3, 2, 50), (6, 10, 8)):
        return "ear"
    return ""


def _knurr(u, v, w):
    """Mother Knurr, blue's: a spotted headscarf, a long nose turned up at
    the end, her jaw stuck out and her tongue between her teeth."""
    aw = abs(w)
    p, q = (u, v, w), (u, v, aw)
    if v > 14 + max(0.0, u) * 0.16 and _ell(p, (-6, 14, 0), (37, 37, 40)):
        spot = int(u // 9 + v // 9 + w // 9) % 3 == 0 and (int(u // 4.5) + int(v // 4.5) + int(w // 4.5)) % 2 == 0
        return "spot" if spot else "scarf"
    if _seg(q, (-14, 14, 38), (6, -30, 36), 6, 5) and v < 16:
        return "scarf"
    if _ell(q, (34, 5, 15.5), (10, 9, 9.5)):
        return ""
    if abs(v + 25 - (aw / 20.0) ** 2 * 3.0) < 4.4 and aw < 20 and u > 20:
        return "tongue" if 7 < w < 14 and v < -25 and u < 44 else ""
    if _seg(p, (26, -30, 10.5), (46, -35, 10.5), 4.0, 4.4):
        return "tongue"
    if _seg(q, (32, 14, 6), (24, 16, 32), 5.4, 5.0):
        return "brow"
    if _seg(p, (30, 6, 0), (48, -3, 0), 7.5, 9) or _seg(p, (48, -3, 0), (62, 7, 0), 9, 6.4) or \
            _ell(q, (38, -7, 9), (7, 6, 6)):
        return "nose"
    if _ell(p, (50, 7, -3), (3.4, 3.4, 3.4)):
        return "wart"
    if (_ell(p, (-4, 6, 0), (32, 32, 35)) or _ell(p, (8, -24, 0), (30, 22, 33)) or
            _ell(q, (24, -11, 21), (13, 11, 13)) or _ell(p, (27, -36, 0), (17, 9, 19))):
        return "stone"
    if _ell(q, (-2, -4, 44), (6, 15, 14)) and not _ell(q, (4, -4, 47), (6, 9, 8)):
        return "ear"
    return ""


HEAD = (314.0, 167.0, 1.18)      # where the middle of a head is, and its size
EYE = (33.0, 4.6, 15.6)          # an eye, in the head's own measures


def _head(b, h: Half) -> None:
    """A head: cut out of blocks, far out of anybody's reach.  (The eyes are
    a rig's: they follow the flags.)"""
    red = h.team == "red"
    wool = WOOL[h.team]
    tone = {"stone": STONE, "brow": STONE_DARK, "nose": NOSE, "ear": STONE, "wart": ("#8a9a6a",),
            "cap": wool, "band": (CREAM, "#e6dcc4"), "bobble": (CREAM,), "scarf": wool, "spot": (CREAM,),
            "tongue": ("#d87a86", "#cc6c7a")}
    rng = random.Random(5)
    x0, y0, k = HEAD
    for u0, u1, v0, v1, w0, w1, c in _voxels(_skrubb if red else _knurr, (-50.0, -48.0, -69.0), (39, 42, 46), 3.0):
        hbox(h, x0 - u1 * k, x0 - u0 * k, y0 + v0 * k, y0 + v1 * k, w0 * k, w1 * k,
             rng.choice(tone[c]), collide=False)
    # the sockets, dark, behind the eyes
    for sz in (-1, 1):
        hbox(h, x0 - 27.1 * k, x0 - 24.2 * k, y0 - 4.1 * k, y0 + 13.1 * k, sz * 7.7 * k, sz * 23.8 * k,
             "#4a4e5a", collide=False)
    # teeth: the upper row gritted on the lower
    for row in (0, 1):
        for i in range(-4, 5):
            if (red and row == 0 and i == 2) or (not red and row == 0 and i in (-1, 3)):
                continue                                  # the ones they lost
            w = i * 4.3
            bow = (abs(w) / 20.0) ** 2 * (-3.5 if red else 3.0)
            v = (-26.0 if red else -25.0) + bow + (2.2 if row == 0 else -2.6)
            tall = 4.6 + (i * i % 3) * 0.5
            hbox(h, x0 - (34.0 - row * 0.5 - abs(i) * 0.9) * k, x0 - (18.0 - row * 0.3 - abs(i) * 0.9) * k, y0 + (v - tall / 2.0) * k,
                 y0 + (v + tall / 2.0) * k, (w - 1.95 + row * 0.12) * k, (w + 1.95 - row * 0.12) * k,
                 ("#f0e6c8", "#e2d6b4")[(i + row) % 2], collide=False)
    # a tusk each, up from the lower jaw
    for sz in ((-1, 1) if red else (-1,)):
        for j, wd in enumerate((4.6, 3.8, 2.6)):
            hbox(h, x0 - 36.5 * k, x0 - (36.5 - wd) * k, y0 + (-30.1 + j * 4.0) * k, y0 + (-26.1 + j * 4.0) * k,
                 (sz * 17.5 - wd / 2.0) * k, (sz * 17.5 + wd / 2.0) * k, "#f2ead2", collide=False)
    # the neck, and the sweater's ribbed collar round it, too high to climb
    hbox(h, 284.0, 308.0, SHOULDER, 126.0, -26.0, 26.0, STONE[1])
    for k2 in range(12):
        z0 = -36.0 + k2 * 6.0
        hbox(h, 278.0, 284.0, SHOULDER, 114.0 + (k2 % 2) * 0.7, z0, z0 + 6.0, (wool[0], CREAM)[k2 % 2])
    for sz in (-1, 1):
        for k2 in range(4):
            xa = 284.0 + k2 * 6.0
            hbox(h, xa, xa + 6.0, SHOULDER, 114.0 + (k2 % 2) * 0.7, sz * 26.0, sz * 36.0,
                 (CREAM, wool[0])[k2 % 2])


LOCKS = (-36.0, -20.0, -12.0, -4.0, 4.0, 12.0, 20.0, 28.0, 36.0)


def _beard(b, h: Half) -> None:
    """The beard, hanging clear of the chest from chin to collarbone: there
    is a path behind it, and a view out between the locks.  Skrubb's is moss
    and iron, Knurr's is plaited."""
    hair = HAIR[h.team]
    for k, z in enumerate(LOCKS):
        c = hair[k % 4]
        foot = 96.0 if abs(z) < 34.0 else 88.0
        weave = "trolls_hair" if h.team == "red" else "trolls_plait"
        hbox(h, 257.0, 263.0, foot, 119.0, z - 2.7, z + 2.7, c, wrap=weave)
        hbox(h, 258.4, 274.0, 119.0, 126.0 - abs(z) * 0.06, z - 3.4, z + 3.4, hair[(k + 1) % 4], collide=False,
             wrap=weave)
        if h.team == "red":
            if k % 3 == 1:
                hbox(h, 256.7, 263.3, 104.0, 104.8, z - 3.0, z + 3.0, MOSS, collide=False)
        else:
            hbox(h, 256.6, 263.4, 102.0, 103.6, z - 3.1, z + 3.1, CREAM, collide=False)
    if h.team == "red":
        # the moustache, swept out to the ears
        for sz in (-1, 1):
            for j in range(4):
                hbox(h, 262.0 + j * 1.4, 272.0 + j * 1.4, 139.0 - j * 1.0, 145.0 + j * 1.2,
                     sz * (4.0 + j * 7.0), sz * (11.0 + j * 7.0), hair[(j + 1) % 4], collide=False)
        hbox(h, 263.0, 273.0, 138.0, 144.0, -4.0, 4.0, hair[0], collide=False)
        return
    # two plaits over her shoulders, a bow at the end of each
    for sz in (-1, 1):
        zc = sz * 46.0
        hbox(h, 268.0, 280.0, 126.0, 138.0, zc - 5.0, zc + 5.0, hair[1], collide=False)
        for j in range(2):
            y = 126.0 - j * 6.0
            hbox(h, 264.0 - j * 2.0, 274.0 - j * 2.0, y - 6.0, y, zc - 5.6 + j * 1.2, zc + 5.6 - j * 1.2,
                 hair[(j + 2) % 4], collide=False, wrap="trolls_plait")


def _yoke(b, h: Half, L: Land) -> None:
    """The knitting: rows of roses, stars and zigzags across the chest,
    each on a riser of the sweater's front."""
    rows = ((46.0, 11.0, "trolls_rose", 3), (62.0, 8.4, "trolls_star", 2), (72.6, 6.8, "trolls_zigzag", 2),
            (80.6, 6.8, "trolls_rose", 2), (88.6, 6.8, "trolls_heart", 2))
    for y, tall, art, wide in rows:
        mid = y + tall / 2.0
        run, at = [], None
        for j in range(NZ + 1):
            z = ZMIN + (j + 0.5) * CELL
            face = None
            if j < NZ and abs(z) < 76:
                for i in range(int(240 / CELL), NX):
                    if L.h[i][j] >= mid and L.h[i][j] > 44:
                        # the first thing in front: the sweater, or the beard over it
                        face = i * CELL if L.side[i][j] == "wool" else None
                        break
            if face != at or (run and len(run) == wide):
                if run and at is not None:
                    za, zb = ZMIN + run[0] * CELL, ZMIN + (run[-1] + 1) * CELL
                    if zb - za > 5.0 or tall < 9.0:
                        panel(b, h.x(at), mid, (za + zb) / 2.0, zb - za, tall, h.inward,
                              WOOL[h.team][0], decal=art, d=0.24)
                run, at = [], face
            if face is not None:
                run.append(j)


def _boots(b, h: Half) -> None:
    """The soles, turned up at the fjord: a tread, hobnails, a heel."""
    for sz in (-1, 1):
        zc = sz * 54.0
        hbox(h, 96.0, 100.0, 4.0, 30.0, zc - 12.0, zc + 12.0, "#3a2a20")
        hbox(h, 96.0, 100.0, 30.0, 36.0, zc - 8.0, zc + 8.0, "#3a2a20")
        hbox(h, 92.0, 96.0, 2.0, 13.0, zc - 11.0, zc + 11.0, "#2c201a", studs=True)
        panel(b, h.x(96.0), 22.5, zc, 20.0, 18.0, h.inward, "#3a2a20", decal="trolls_sole", d=0.3)
        for x, y in ((109.0, 32.0), (113.0, 26.0), (117.0, 20.0), (121.0, 20.0)):      # laces across the instep
            hbox(h, x, x + 1.4, y, y + 0.4, zc - 7.0, zc + 7.0, CREAM, collide=False)


def _voxels(fn, lo, n, s):
    """Cut a shape into boxes: every cell of a grid that ``fn`` says is
    inside, glued to its neighbours of the same stuff.  Nobody sees the
    cells in the middle, so a box may take in as many of those as it likes."""
    g = {}
    for i in range(n[0]):
        for j in range(n[1]):
            for k in range(n[2]):
                c = fn(lo[0] + (i + 0.5) * s, lo[1] + (j + 0.5) * s, lo[2] + (k + 0.5) * s)
                if c:
                    g[(i, j, k)] = c
    near = ((1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))         # (nor its back)
    deep = {p for p in g if all((p[0] + a, p[1] + b, p[2] + c) in g for a, b, c in near)}
    left = {p for p in g if p not in deep}
    out = []

    def fits(c, a0, a1, b0, b1, c0, c1):
        return all((a, q, m) in deep or ((a, q, m) in left and g[(a, q, m)] == c)
                   for a in range(a0, a1) for q in range(b0, b1) for m in range(c0, c1))      # (each cell once)
    for key in sorted(left):
        if key not in left:
            continue
        c = g[key]
        best, score = None, 0
        for order in ((2, 0, 1), (1, 2, 0), (2, 1, 0), (0, 2, 1)):
            lo3, hi3 = list(key), [v + 1 for v in key]
            for axis in order:
                while True:
                    a0, a1 = list(lo3), list(hi3)
                    a0[axis], a1[axis] = hi3[axis], hi3[axis] + 1
                    if not fits(c, a0[0], a1[0], a0[1], a1[1], a0[2], a1[2]):
                        break
                    hi3[axis] += 1
            got = sum(1 for a in range(lo3[0], hi3[0]) for q in range(lo3[1], hi3[1])
                      for m in range(lo3[2], hi3[2]) if (a, q, m) in left)
            if got > score:
                best, score = (lo3, hi3), got
        (a0, b0, c0), (a1, b1, c1) = best
        for a in range(a0, a1):
            for q in range(b0, b1):
                for m in range(c0, c1):
                    left.discard((a, q, m))
                    deep.discard((a, q, m))
        out.append((lo[0] + a0 * s, lo[0] + a1 * s, lo[1] + b0 * s, lo[1] + b1 * s, lo[2] + c0 * s, lo[2] + c1 * s, c))
    return out


# ==================================================== the Hall of the Thing
EAVE = 58.0
DECK = ROPE_MID                # the rope's own height, and the top deck's
STAIR_A, STAIR_B = 25.4, 33.4  # the hall's stair: where it ducks under the rope, its landing
LANDING = 40.4                 # where the two stairs meet, under the north gable


def _rail(b, axis, near, far, lo, hi, y_near, y_far, c, n=5, up=2.8):
    """The side of a stair: boards stepping up with it, chest-high to a
    crouching body, low enough to jump."""
    for i in range(n):
        a, e = sorted((near + (far - near) * i / n, near + (far - near) * (i + 1) / n))
        ya, yb = sorted((y_near + (y_far - y_near) * i / n, y_near + (y_far - y_near) * (i + 1) / n))
        if axis == "x":
            box(b, a, e, ya, yb + up, lo, hi, c)
        else:
            box(b, lo, hi, ya, yb + up, a, e, c)


def _hall(b: kit.RelayArea) -> None:
    """The one house the fjord has in common, built round the rope: it goes
    in at one side and out at the other, and the knot hangs down inside."""
    X, Z, f = HALL_X, HALL_Z, ISLET
    boards(b, -X, X, -Z, Z, f, f + 0.4, size=14.0)
    # --- the walls: staves of red pine between posts of tar
    for sz in (-1, 1):
        z0, z1 = sorted((sz * (Z - 2.0), sz * Z))
        door = 5.0 if sz > 0 else 4.0
        for sx in (-1, 1):
            for a, e in ((door, 13.0), (13.0, X - 2.0)):
                xa, xb = sorted((sx * a, sx * e))
                box(b, xa, xb, f + 0.4, 28.0, z0, z1, OCHRE, wrap="trolls_staves")
                box(b, xa, xb, 30.0, EAVE, z0, z1, OCHRE, wrap="trolls_staves")
        box(b, -door, door, 17.0, 28.0, z0, z1, OCHRE, wrap="trolls_staves")
        deck = LANDING if sz > 0 else DECK
        box(b, -door, door, 30.0, deck, z0, z1, OCHRE, wrap="trolls_staves")
        box(b, -door, door, deck + 10.0, EAVE, z0, z1, OCHRE, wrap="trolls_staves")
        box(b, -X + 2.0, X - 2.0, 28.0, 30.0, z0, z1, TAR_LIGHT, wrap="trolls_frieze")
        # the gable, stepping in under the roof
        for k in range(6):
            w = _eave(k + 1)
            box(b, -w, w, EAVE + 3.0 * k, EAVE + 3.0 * (k + 1), z0, z1, OCHRE, wrap="trolls_staves")
    for h in halves(b):
        for lo, hi in ((-Z, -8.8), (8.8, Z)):
            zd = 6.0
            hbox(h, X - 2.0, X, f + 0.4, 28.0, lo if lo < 0 else zd, hi if hi > 0 else -zd, OCHRE,
                 wrap="trolls_staves")
            hbox(h, X - 2.0, X, 30.0, EAVE, lo, hi, OCHRE, wrap="trolls_staves")
        hbox(h, X - 2.0, X, 17.0, 28.0, -6.0, 6.0, OCHRE, wrap="trolls_staves")
        hbox(h, X - 2.0, X, 28.0, 30.0, -Z, Z, TAR_LIGHT, wrap="trolls_frieze")
        hbox(h, X - 2.0, X, 30.0, 33.6, -8.8, 8.8, OCHRE_DARK)           # the sill the rope lies on
        # corner posts, tarred, proud of the walls
        for sz in (-1, 1):
            hbox(h, X - 1.6, X + 0.8, f, EAVE, sz * (Z - 1.6), sz * (Z + 0.8), TAR)
            hbox(h, 9.6, 11.4, f, EAVE, sz * Z, sz * (Z + 0.7), TAR)
            hbox(h, X, X + 0.7, 30.0, EAVE, sz * 9.0, sz * 11.0, TAR)
            hbox(h, X, X + 0.7, 33.6, EAVE, sz * 18.4, sz * 20.0, TAR)
        # windows: lit from inside, framed in white
        for sz in (-1, 1):
            for x, y, w, t in ((15.6, 38.0, 5.0, 9.0), (15.6, 50.0, 5.0, 7.0), (7.4, 36.0, 3.6, 8.0)):
                window(b, h.x(x), y, sz * Z, w, t, "z+" if sz > 0 else "z-")
            for z in (14.8, 23.4):
                window(b, h.x(X), 44.0, sz * z, 4.8, 11.6, h.outward)
        _hall_roof(b, h)
        _hall_stair(b, h)
        _hall_inside(b, h)
        _wing(b, h)
    for sz in (-1, 1):
        _hall_end(b, sz)
    _knot(b)


def _eave(k: int) -> float:
    """How far out the ``k``-th step of the hall's roof reaches."""
    return 26.6 - 3.6 * k


def _hall_roof(b, h: Half) -> None:
    """Steps of tarred shingle up to the ridge, hollow inside, and a second
    little roof on top of the first."""
    n = 7
    for k in range(n):
        out, inn = _eave(k), _eave(k + 1)
        inn = max(0.0, inn - 0.8) if k < n - 1 else 0.0
        y = EAVE + 3.0 * k
        hbox(h, inn, out, y, y + 3.0, -HALL_Z - 4.0 + 0.02 * k, HALL_Z + 4.0 - 0.02 * k, SHINGLE,
             wrap="trolls_shakes")
        hbox(h, out, out + 0.18, y + 1.9, y + 3.0, -HALL_Z - 4.0, HALL_Z + 4.0, FALU["red"], collide=False)
        for sz in (-1, 1):                       # the bargeboards, white, up the gable's edge
            hbox(h, inn, out + 0.3, y + 0.2, y + 3.0, sz * (HALL_Z + 4.0), sz * (HALL_Z + 4.6), WHITE)
    # the turret, and its own roofs, each smaller than the last
    y = EAVE + 3.0 * n
    hbox(h, 0.0, 6.0, y, y + 9.0, -9.0, 9.0, OCHRE, wrap="trolls_staves")
    hbox(h, 5.4, 6.8, y, y + 9.0, -9.8, -8.4, TAR)
    hbox(h, 5.4, 6.8, y, y + 9.0, 8.4, 9.8, TAR)
    panel(b, h.x(6.0), y + 4.6, 0.0, 9.0, 5.6, h.outward, GLASS, decal="trolls_window", material="neon", d=0.2)
    for k, (w, d, t) in enumerate(((9.0, 12.0, 2.4), (6.6, 9.0, 2.4), (4.4, 6.2, 3.0), (2.4, 3.6, 4.0),
                                   (1.0, 1.6, 7.0))):
        y0 = y + 9.0 + (0.0, 2.4, 4.8, 7.8, 11.8)[k]
        hbox(h, 0.0, w, y0, y0 + t, -d, d, SHINGLE, wrap="trolls_shakes")
        hbox(h, w, w + 0.18, y0 + t - 0.9, y0 + t, -d, d, FALU["red"], collide=False)


def _dragon(b, x, y, z, facing: str, s=1.0, c=GOLD) -> None:
    """A carved dragon's head on a ridge end, looking out along ``facing``:
    the neck bent back, the jaw open, a curl of tongue."""
    ox, oz = OUT[facing]
    for out, up, w, t, d in ((0.0, 0.0, 1.6, 3.0, 2.4), (1.0, 2.4, 1.5, 3.0, 2.0), (2.6, 4.4, 1.5, 2.4, 2.2),
                             (4.4, 5.6, 1.7, 2.0, 3.0), (6.4, 5.8, 1.3, 1.0, 2.6), (6.0, 4.6, 1.1, 0.7, 2.0),
                             (3.6, 7.2, 0.7, 1.4, 0.7)):
        b.box([x + ox * out * s, y + up * s, z + oz * out * s],
              [(w if oz else d) * s, t * s, (d if oz else w) * s], c)


def _hall_end(b, sz: int) -> None:
    """A gable end: the great door, the covered walk, the balcony at the
    rope's height, dragons on the ridge."""
    Z = HALL_Z
    face, back = ("z+", "z-") if sz > 0 else ("z-", "z+")
    w = 5.0 if sz > 0 else 4.0                           # half the width of the doorways

    def zs(a, c):
        return sorted((sz * a, sz * c))
    # the walk under its own roof
    z0, z1 = zs(Z + 0.8, Z + 9.0)
    for x in (-20.0, -10.0, 10.0, 20.0):
        box(b, x - 0.8, x + 0.8, ISLET, 19.0, *zs(Z + 7.4, Z + 9.0), TAR)
        box(b, x - 1.3, x + 1.3, 17.4, 19.0, *zs(Z + 6.9, Z + 9.5), OCHRE, collide=False)
    for k, (d, y) in enumerate(((10.0, 19.0), (6.6, 21.2), (3.2, 23.4))):
        box(b, -24.0, 24.0, y, y + 2.2, *zs(Z + 0.8 if k < 2 else Z, Z + d), SHINGLE, wrap="trolls_shakes")
        box(b, -24.0, 24.0, y + 1.3, y + 2.2, *zs(Z + d, Z + d + 0.18), OCHRE, collide=False)
    # the carved portal round the door
    for sx in (-1, 1):
        xa, xb = sorted((sx * w, sx * (w + 3.4)))
        panel(b, (xa + xb) / 2.0, 11.7, sz * Z, 3.4, 10.6, face, TAR_LIGHT, decal="trolls_portal")
    panel(b, 0.0, 18.0, sz * Z, 2 * w + 6.8, 2.0, face, TAR_LIGHT, decal="trolls_frieze")
    # the balcony
    z0, z1 = zs(Z, Z + 8.0)
    deck = LANDING if sz > 0 else DECK
    box(b, -10.0, 10.0, deck - 1.4, deck - 0.02, z0, z1, PLANK, wrap="trolls_plank")
    for x in (-8.4, 8.4):
        box(b, x - 0.7, x + 0.7, 30.0, deck - 1.4, *zs(Z + 0.7, Z + 2.2), TAR)
        box(b, x - 0.7, x + 0.7, deck - 7.0, deck - 1.4, *zs(Z + 2.2, Z + 5.0), TAR)
    bays(b, -10.0, 10.0, deck, deck + 2.8, *zs(Z + 7.2, Z + 8.0), OCHRE)
    for sx in (-1, 1):
        xa, xb = sorted((sx * 9.2, sx * 10.0))
        box(b, xa, xb, deck, deck + 2.8, *zs(Z + 0.7, Z + 7.2), OCHRE, wrap="trolls_rosemal")
        xa, xb = sorted((sx * w, sx * (w + 0.8)))
        panel(b, (xa + xb) / 2.0, deck + 5.0, sz * Z, 0.8, 10.0, face, WHITE, d=0.3)
    # a rose window over it, and the name
    panel(b, 0.0, 64.4, sz * Z, 12.0, 12.0, face, OCHRE, decal="trolls_sun", d=0.24)
    kit.board_letters(b, 0.0, 24.0 + 3.2, sz * Z, "HALL OF THE THING", 2.3, TAR, "#ffd890", facing=face,
                      depth=0.18, solid=False)
    _dragon(b, 0.0, EAVE + 21.0, sz * (Z + 4.0), face, 1.5)
    _dragon(b, 0.0, EAVE + 21.0 + 13.4, sz * 11.0, face, 0.9)
    for sx in (-1, 1):
        _dragon(b, sx * 24.0, 25.6, sz * (Z + 9.6), face, 0.7)
    # inside: a carpet of a wall over the door
    panel(b, 0.0, 23.0, sz * (Z - 2.0), 22.0, 9.0, back, "#7a2a22", decal="trolls_tapestry", d=0.2)


def _knot(b) -> None:
    """The knot: where the two of them met in the middle, wound till it was
    as big as a barn.  It has been slipping for six hundred years."""
    c, d, e = ROPE[0], ROPE[1], "#bd9450"
    for x0, x1, y0, y1, z0, z1, col in (
            (-12.0, 12.0, 30.0, 43.2, -8.8, 8.8, c), (-8.0, 8.0, 27.0, 41.0, -12.0, -8.8, d),
            (-8.0, 8.0, 27.0, 41.0, 8.8, 12.0, d), (-13.4, -12.0, 32.0, 41.0, -7.0, 7.0, e),
            (12.0, 13.4, 32.0, 41.0, -7.0, 7.0, e), (-6.4, 6.4, 25.4, 30.0, -10.0, 10.0, e),
            (-9.0, 9.0, 43.2, DECK, -8.16, 8.16, d)):
        box(b, x0, x1, y0, y1, z0, z1, col, wrap="trolls_rope")
    # the tail of it, hanging, and what it has come to
    box(b, -3.4, 3.4, 17.0, 25.4, -3.4, 3.4, c, wrap="trolls_rope")
    for i, (x, z, low) in enumerate(((-2.4, -2.2, 13.0), (0.0, -2.6, 14.4), (2.4, -2.2, 12.6), (-2.6, 0.2, 14.8),
                                     (0.2, 0.0, 12.4), (2.6, 0.4, 14.0), (-2.2, 2.4, 12.8), (0.3, 2.6, 14.6),
                                     (2.4, 2.4, 13.4))):
        box(b, x - 0.55, x + 0.55, low, 17.0, z - 0.55, z + 0.55, (c, d, e)[i % 3], collide=False)
    # the fire under it, which everybody agrees is a bad place for a fire
    for x0, x1, z0, z1 in ((-5.0, 5.0, -5.0, -3.6), (-5.0, 5.0, 3.6, 5.0), (-5.0, -3.6, -3.6, 3.6),
                           (3.6, 5.0, -3.6, 3.6)):
        box(b, x0, x1, 6.4, 7.8, z0, z1, "#8d8a86", studs=True)
    box(b, -3.6, 3.6, 6.4, 6.9, -3.6, 3.6, "#3a2420")
    for x, z in ((-1.6, -1.2), (1.4, 0.8), (0.0, 1.9), (-1.9, 1.5), (1.9, -1.7)):
        box(b, x - 0.7, x + 0.7, 6.9, 7.3, z - 0.7, z + 0.7, "#ff7a2a", collide=False, material="neon")


def _hall_stair(b, h: Half) -> None:
    """The stair round the inside of the walls, one for each team: up the
    side, under the rope, and round to the landing they share."""
    tread, side = "#a87a4a", OCHRE
    f = ISLET + 0.4
    hsteps_z(h, -25.0, 9.0, 14.0, 20.0, f, STAIR_A, tread, thick=1.6)
    hsteps_z(h, 9.0, 20.0, 14.0, 20.0, STAIR_A, STAIR_B, tread, thick=1.6)
    hbox(h, 14.0, 20.0, STAIR_B - 1.6, STAIR_B, 20.0, 26.0, tread, wrap="trolls_plank")
    hsteps_x(h, 14.0, 4.0, 20.0, 26.0, STAIR_B, LANDING, tread, thick=1.6)
    lo, hi = h.xs(13.2, 14.0)
    _rail(b, "z", -17.0, 9.0, lo, hi, f + 4.4, STAIR_A, side, n=9)
    _rail(b, "z", 9.0, 20.0, lo, hi, STAIR_A, STAIR_B, side, n=5)
    _rail(b, "x", h.x(13.2), h.x(5.0), 19.2, 20.0, STAIR_B, LANDING, side, n=4)
    # posts that hold the long flight up
    for z, y in ((-7.4, 15.6), (8.6, 24.4), (19.0, 32.0)):
        hbox(h, 13.1, 14.1, f, y - 1.4, z - 0.6, z + 0.6, TAR)
    hbox(h, 4.0, 5.0, f, LANDING - 1.4, 19.3, 20.3, TAR)


PINE_WALL = "#c89a64"


def _hall_inside(b, h: Half) -> None:
    f = ISLET + 0.4
    # lined with pine, where the walls are in reach of a lamp
    for sz in (-1, 1):
        w = 5.0 if sz > 0 else 4.0
        hbox(h, w, 20.0, f, 28.0, sz * 25.6, sz * 26.0, PINE_WALL, wrap="trolls_staves")
        hbox(h, 4.0, 20.0, 30.0, EAVE, sz * 25.6, sz * 26.0, PINE_WALL, wrap="trolls_staves")
        lo, hi = (6.0, 25.6) if sz > 0 else (-25.6, -6.0)
        hbox(h, 19.6, 20.0, f, 28.0, lo, hi, PINE_WALL, wrap="trolls_staves")
        lo, hi = (8.8, 25.6) if sz > 0 else (-25.6, -8.8)
        hbox(h, 19.6, 20.0, 30.0, EAVE, lo, hi, PINE_WALL, wrap="trolls_staves")
        for x, y in ((15.6, 50.0), (9.0, 38.0)):
            panel(b, h.x(x), y, sz * 25.6, 4.4, 7.4, "z-" if sz > 0 else "z+", GLASS, decal="trolls_window",
                  material="neon", d=0.2)
    if h.sx > 0:
        # the decks over the middle: from the stairs to the knot, and on to
        # the balcony at the other end
        box(b, -4.0, 4.0, LANDING - 1.4, LANDING, 20.0, 26.0, PLANK, wrap="trolls_plank")
        steps(b, "z", 20.0, 12.0, -5.0, 5.0, LANDING, DECK, PLANK, thick=1.4, rise=0.6)
        box(b, -5.0, 5.0, DECK - 1.4, DECK, 8.2, 12.0, PLANK, wrap="trolls_plank")
        box(b, -5.0, 5.0, DECK - 1.4, DECK, -26.0, -8.2, PLANK, wrap="trolls_plank")
    lo, hi = h.xs(4.2, 4.95)
    _rail(b, "z", 19.2, 9.0, lo, hi, LANDING, DECK, OCHRE, n=3)
    bays(b, *h.xs(4.2, 5.0), DECK, DECK + 2.8, -26.0, -9.0, OCHRE)
    # benches in a ring, for arguing on
    for z0, z1 in ((-13.0, -5.0), (5.0, 13.0)):
        hbox(h, 8.6, 10.6, f, f + 1.5, z0, z1, TAR_LIGHT, studs=True)
        hbox(h, 11.4, 12.2, f, f + 3.2, z0, z1, FALU[h.team], wrap="trolls_rosemal")
    hbox(h, 6.0, 12.0, f, f + 1.5, 15.4, 17.4, TAR_LIGHT, studs=True)
    # under the stair: a long table, casks, the lost property
    hbox(h, 15.2, 18.6, f + 2.2, f + 2.8, 9.0, 18.0, PLANK)
    for z in (10.0, 17.0):
        hbox(h, 16.2, 17.6, f, f + 2.2, z - 0.6, z + 0.6, TAR)
    for z, c in ((-8.6, "#8a5a32"), (-12.8, "#9a683a")):
        h.cyl(17.4, f + 2.1, z, 4.2, 4.2, 4.2, c)
        h.cyl(17.4, f + 2.1, z, 4.34, 0.5, 4.34, IRON, collide=False)
        h.cyl(17.4, f + 3.6, z, 4.0, 0.4, 4.0, IRON, collide=False)
    panel(b, h.x(9.6), 14.6, -25.6, 9.0, 4.4, "z+", TAR_LIGHT,
          decal=words("NO NAKED FLAMES UNDER THE KNOT", 9.0, 4.4), d=0.3)
    panel(b, h.x(19.6), 12.8, 13.4, 9.0, 4.2, h.inward, TAR_LIGHT,
          decal=words("LOST: ONE SOCK. HUGE.", 9.0, 4.2), d=0.3)
    # shields up the walls, and lanterns on the posts of the stair
    for z, y in ((-12.0, 30.0), (-20.0, 27.0), (12.6, 38.0), (20.6, 42.0), (-15.0, 42.0), (-22.0, 40.0)):
        panel(b, h.x(19.6), y + 6.0, z, 4.6, 4.6, h.inward, FALU[h.team], decal="trolls_shield_%s" % h.team, d=0.3)
    for z, y in ((-7.4, 14.6), (8.6, 20.0)):
        hbox(h, 12.3, 13.1, y - 1.4, y - 0.6, z - 0.3, z + 0.3, IRON)
        hbox(h, 11.9, 13.1, y - 3.6, y - 1.4, z - 0.6, z + 0.6, LAMP, material="neon")


def _wing(b, h: Half) -> None:
    """A longhouse of the team's own, where it comes in: a hearthless hall
    with benches down the sides and turf on the roof."""
    f, x0, x1, Z = ISLET, HALL_X, WING_X, WING_Z
    wall, trim = FALU[h.team], WHITE
    top = 22.0
    lo, hi = h.xs(x0, x1 - 0.06)
    boards(b, lo, hi, -Z + 2.0, Z - 2.0, f, f + 0.4, size=13.0)
    for sz in (-1, 1):
        for a, e in ((x0, 32.0), (32.0, 43.0), (53.0, x1)):
            hbox(h, a, e, f, top, sz * (Z - 2.0), sz * Z, wall, wrap="trolls_staves")
        hbox(h, 43.0, 53.0, 16.4, top, sz * (Z - 2.0), sz * Z, wall, wrap="trolls_staves")
        hbox(h, x1 - 2.0, x1, f, top, sz * 7.0, sz * (Z - 2.0), wall, wrap="trolls_staves")
        # white boards at the corners and round the doors
        hbox(h, x1 - 1.4, x1 + 0.3, f, top, sz * (Z - 1.4), sz * (Z + 0.3), trim)
        hbox(h, x1, x1 + 0.18, f, 16.4, sz * 7.0, sz * 8.0, trim, collide=False)
        for x in (42.0, 53.0):
            hbox(h, x, x + 1.0, f, 17.4, sz * Z, sz * (Z + 0.18), trim, collide=False)
        hbox(h, 43.0, 53.0, 16.4, 17.4, sz * Z, sz * (Z + 0.18), trim, collide=False)
        for x in (26.6, 37.0):
            window(b, h.x(x), 13.6, sz * Z, 5.0, 5.0, "z+" if sz > 0 else "z-")
            hbox(h, x - 3.0, x + 3.0, 9.4, 10.8, sz * Z, sz * (Z + 1.4), TAR_LIGHT)
            for k in range(3):
                hbox(h, x - 2.3 + k * 1.7, x - 1.55 + k * 1.7, 10.8, 11.8, sz * (Z + 0.3), sz * (Z + 1.05),
                     ("#ff6a7a", "#ffd23a", "#ffffff")[k], collide=False)
    hbox(h, x1 - 2.0, x1, 16.4, top, -7.0, 7.0, wall, wrap="trolls_staves")
    hbox(h, x1, x1 + 0.18, 16.4, 17.4, -8.0, 8.0, trim, collide=False)
    # the roof: turf on birch bark, a step at a time, goats welcome
    hbox(h, x0 + 0.8, x1 + 2.0, top, top + 1.2, -Z - 2.4, Z + 2.4, TAR_LIGHT)
    for k in range(5):
        w = Z + 2.4 - 3.2 * k
        y = top + 1.2 + 1.8 * k
        hbox(h, x0 + 0.8, x1 + 2.0, y, y + 1.8, -w, w, TURFS[k % 3], studs=True, material="grass")
        for sz in (-1, 1):
            hbox(h, x1 + 2.0, x1 + 2.5, y - 0.2, y + 2.0, sz * (w - 3.4), sz * w, trim)
    # inside: posts, benches with furs on, lamps on chains
    for x in (31.0, 41.6, 54.4):
        for sz in (-1, 1):
            hbox(h, x - 0.8, x + 0.8, f + 0.4, top, sz * 4.6, sz * 6.2, TAR, wrap="trolls_portal")
        hbox(h, x - 0.6, x + 0.6, top - 0.8, top, -Z + 2.0, Z - 2.0, TAR_LIGHT)
    for sz in (-1, 1):
        for a, e in ((23.0, 42.0), (54.0, 57.6)):
            hbox(h, a, e, f + 0.4, f + 1.9, sz * 11.0, sz * 13.0, TAR_LIGHT, studs=True)
        for x, c in ((26.0, "#c8b8a0"), (33.0, "#8a6a4a"), (38.5, "#e8e0d0")):
            hbox(h, x - 1.6, x + 1.6, f + 1.9, f + 2.1, sz * 10.8, sz * 13.0, c, collide=False)
        for x in (29.0, 36.4):
            panel(b, h.x(x), 14.4, sz * (Z - 2.0), 4.2, 4.2, "z-" if sz > 0 else "z+", wall,
                  decal="trolls_shield_%s" % h.team, d=0.3)
    for x in (26.0, 36.3, 48.0):
        hbox(h, x - 0.15, x + 0.15, 17.6, top, -0.15, 0.15, IRON, collide=False)
        hbox(h, x - 1.1, x + 1.1, 16.0, 17.6, -1.1, 1.1, LAMP, collide=False, material="neon")
        hbox(h, x - 1.4, x + 1.4, 17.4, 17.9, -1.4, 1.4, IRON, collide=False)
    panel(b, h.x(x1 - 2.0), 18.2, 0.0, 12.0, 3.0, h.inward, wall, decal="sign_%s" % h.team, d=0.3)
    for i, x in enumerate((27.0, 35.6, 48.0)):
        for sz in (-1, 1):
            b.muster(h.team, h.x(x), f + 0.4, sz * 8.4 if i < 2 else sz * 3.4, h.yaw_out, size=6.0)


# ===================================================== the road up to the lap
def _bridge(b, h: Half) -> None:
    """From the longhouse door over the sound to the landing."""
    for k in range(6):
        x = WING_X + 4.0 + 4.0 * k
        hbox(h, x, x + 4.0, ISLET - 1.0, ISLET, -7.0, 7.0, PLANK if k % 2 else "#b08a5a", wrap="trolls_plank")
    for sz in (-1, 1):
        for x in (66.0, 75.0, 84.0):
            hbox(h, x - 0.8, x + 0.8, 0.0, 11.0, sz * 7.0, sz * 8.6, TAR)
            solid(h, x, sz * 7.8, 11.0, 1.2, 1.7, 1.2, LAMP, material="neon")
            solid(h, x, sz * 7.8, 12.7, 1.8, 0.5, 1.8, IRON)
        for x0, x1 in ((WING_X + 0.6, 65.2), (66.8, 74.2), (75.8, 83.2)):
            hbox(h, x0, x1, ISLET + 0.9, ISLET + 1.5, sz * 7.2, sz * 7.8, TAR_LIGHT)
            hbox(h, x0, x1, ISLET + 2.3, ISLET + 2.9, sz * 7.2, sz * 7.8, TAR_LIGHT)


def _landing(b, h: Half) -> None:
    """The shore between the troll's heels: boats drawn up, a signpost, the
    start of the church road."""
    boat(h, 92.0, 20.0, QUAY, "x", 14.0, FALU[h.team])
    boat(h, 92.0, -15.0, QUAY, "x", 12.0, "#e8b83a", trim="#2f6f8f")
    boat(h, 76.0, 32.0, 0.0, "z", 13.0, "#2f8f5a")
    boat(h, 77.0, -44.0, 0.0, "z", 14.0, WHITE, trim=FALU[h.team])
    signpost(h, 100.0, 10.4, QUAY, [("%s'S LAP" % ("SKRUBB" if h.team == "red" else "KNURR"), 8.0),
                                    ("FARM & QUAY", 7.6), ("RUNE MEADOW", 7.6)], "in", 9.0)
    for x, z in ((101.6, -10.4), (126.0, 10.4), (150.0, -10.4)):
        lamp(h, x, z, _ground(x, z), 9.0, arm=1 if z < 0 else -1)
    for x, z, s in ((98.0, 31.0, 1.0), (106.6, -14.6, 0.8), (118.0, 14.8, 0.9), (155.0, 27.0, 1.2), (143.0, -36.0, 0.8)):
        rock(h, x, z, _ground(x, z), s)
    barrel(h, 97.0, 28.0 - 14.0, QUAY)
    barrel(h, 101.4, 27.0, QUAY)
    crate(h, 97.4, 34.4, QUAY, 3.4)
    crate(h, 98.6, -36.0, QUAY, 3.8)
    crate(h, 98.6, -36.0, QUAY + 3.8, 2.6)
    # the button that came off: it rolled down the lap and stuck on its edge
    _button(b, h, 142.0, 9.0, 10.0, 10.0)
    for x, z, s in ((110.0, 29.0, 1.0), (133.0, 36.0, 1.15), (147.0, 21.0, 0.95), (157.0, 33.0, 1.1), (126.0, -37.0, 1.05),
                    (150.0, -37.0, 1.1), (112.0, -37.0, 0.9)):
        birch(h, x, z, _ground(x, z), s)
    for x0, z0, x1, z1 in ((108.0, 10.6, 119.0, 10.6), (120.6, -10.6, 135.0, -10.6), (152.6, 10.6, 163.0, 10.6)):
        fence(h, x0, z0, x1, z1, _ground((x0 + x1) / 2.0, z0))
    for k, (x, z) in enumerate(((107.0, 17.0), (124.0, 18.0), (131.0, 13.0), (139.0, 28.0), (146.0, 14.0), (158.0, 14.0),
                                (109.0, -19.0), (123.0, -20.0), (147.0, -20.0), (158.0, -36.0), (114.0, 25.0))):
        tuft(h, x, z, _ground(x, z), (HEATHER, "#ffffff", "#ffd23a", "#ff7a9a")[k % 4] if k % 3 else (HEATHER, "#d88ae8"), 6, k)
    # little falls where the stream drops, and planks to cross it by
    for x in (106.0, 158.0):
        hbox(h, x - 2.6, x + 2.6, _ground(x, -20.0), _ground(x, -20.0) + 0.7, -34.0, -22.0, PLANK, wrap="trolls_plank")


def _button(b, h: Half, x, z, y, r) -> None:
    """A button the size of a mill wheel, on its edge in the turf: cover,
    with four holes to look through."""
    c, d = "#efe4ca", "#cdbd98"
    cy = y + r * 0.78
    n = 9
    s = 2.0 * r / n
    holes = {(3, 3), (3, 5), (5, 3), (5, 5)}
    for i in range(n):
        run = None
        cells = []
        for k in range(n):
            dy, dz = (i - 4) * s, (k - 4) * s
            inside = math.hypot(dy, dz) < r * 1.02 and (i, k) not in holes
            cells.append(inside)
        k = 0
        while k < n:
            if not cells[k]:
                k += 1
                continue
            run = k
            while k < n and cells[k]:
                k += 1
            y0 = max(y - 1.0, cy + (i - 4.5) * s)
            y1 = cy + (i - 3.5) * s
            if y1 <= y - 1.0:
                continue
            rim = i in (0, n - 1)
            hbox(h, x - 1.5, x + 1.5, y0, y1, z + (run - 4.5) * s, z + (k - 4.5) * s, d if rim else c)
    for sx in (-1.5, 1.5):                                   # the raised rim, drawn
        for i in range(12):
            a = i * math.pi / 6.0
            yy, zz = cy + math.sin(a) * r * 0.82, z + math.cos(a) * r * 0.82
            if yy > y + 0.6:
                hbox(h, x + sx, x + sx + (0.18 if sx > 0 else -0.18), yy - 1.2, yy + 1.2, zz - 1.2, zz + 1.2, d,
                     collide=False)
    # the thread still in it
    for sx in (-1, 1):
        hbox(h, x + sx * 1.5, x + sx * 1.68, cy - 0.5, cy + 0.5, z - s * 1.4, z + s * 1.4, "#c8402c", collide=False)


def _ground(x: float, z: float) -> float:
    return LANDS[0].at(x, z)


LANDS: List[Land] = []                 # the surveyed half, for things to stand on


def _under_knees(b, h: Half) -> None:
    """The arches under the knees: a smithy under one, a cheese merchant
    under the other -- and a door in each knee, if you look."""
    y = LAP
    # north: the smith's
    hbox(h, 190.0, 198.0, y, y + 3.2, 59.0, 66.0, "#8d8a86", wrap="trolls_drystone")
    hbox(h, 191.0, 197.0, y + 3.2, y + 3.6, 61.0, 65.0, "#ff8a2a", collide=False, material="neon")
    hbox(h, 190.0, 198.0, y + 9.0, y + 12.0, 60.0, 66.0, "#6a6864", wrap="trolls_drystone")
    hbox(h, 192.0, 196.0, y + 12.0, 34.0, 61.6, 66.0, "#6a6864", wrap="trolls_drystone")
    for x in (190.4, 197.6):
        hbox(h, x - 0.4, x + 0.4, y + 3.2, y + 9.0, 60.0, 60.8, IRON)
    solid(h, 183.0, 58.0, y, 2.4, 2.2, 2.4, TAR)
    solid(h, 183.0, 58.0, y + 2.2, 4.0, 1.4, 1.8, IRON, material="metal")
    b.rig("trolls_smith", h.x(183.0), y, 58.0, yaw=0.0, side=h.sx)
    barrel(h, 178.0, 63.6, y, 0.9, "#4a6a8a")
    crate(h, 198.0, 47.0, y, 3.4)
    for k, z in enumerate((46.0, 52.0, 58.0)):
        panel(b, h.x(212.0), y + 5.0, z, 3.8, 3.8, h.inward, CLOTH[0], decal="trolls_shield_%s" % h.team)
    # south: cheese, the big brown kind and the round yellow kind
    for x, z, n in ((192.0, -61.0, 3), (197.2, -55.0, 2), (187.0, -62.6, 1)):
        for k in range(n):
            solid(h, x, z, y + 2.4 * k, 5.0, 2.4, 5.0, ("#f0c850", "#c8803a", "#f4d878")[(k + n) % 3], wrap="trolls_cheese")
    hbox(h, 176.0, 184.0, y, y + 3.0, -62.0, -58.4, PLANK_DARK, wrap="trolls_plank")
    for k in range(3):
        solid(h, 177.4 + 2.5 * k, -60.2, y + 3.0, 1.8, 1.0, 1.8, ("#f0c850", "#c8803a", "#e8e0c8")[k])
    panel(b, h.x(180.0), y + 1.5, -58.4, 7.6, 2.4, "z+", TAR_LIGHT, decal=words("BROWN CHEESE  (IT IS MEANT TO BE)", 7.6, 2.4))
    panel(b, h.x(212.0), y + 5.0, -54.0, 9.0, 4.0, h.inward, CLOTH[0], decal=words("PLEASE DO NOT TICKLE THE KNEE", 9.0, 4.0))
    for sz in (-1, 1):
        for x in (170.0, 186.0, 202.0):
            top = 28.0 if x != 186.0 else 34.0
            hbox(h, x - 0.12, x + 0.12, top - 3.0, top, sz * 54.0 - 0.12, sz * 54.0 + 0.12, IRON, collide=False)
            hbox(h, x - 0.9, x + 0.9, top - 5.2, top - 3.0, sz * 54.0 - 0.9, sz * 54.0 + 0.9, LAMP, collide=False,
                 material="neon")
            hbox(h, x - 1.2, x + 1.2, top - 3.2, top - 2.8, sz * 54.0 - 1.2, sz * 54.0 + 1.2, IRON, collide=False)
        # on top: a cottage no bigger than a cupboard, a bench with a view
        zc = sz * 54.0
        hbox(h, 188.0, 197.0, 48.0, 54.0, zc - 5.0, zc + 5.0, FALU[h.team], wrap="trolls_staves")
        for k in range(3):
            hbox(h, 187.0, 198.0, 54.0 + 1.3 * k, 55.3 + 1.3 * k, zc - 6.4 + 2.0 * k, zc + 6.4 - 2.0 * k,
                 TURFS[k], studs=True, material="grass")
        hbox(h, 193.6, 195.4, 55.3, 60.2, zc - 0.9, zc + 0.9, "#8d8a86", wrap="trolls_drystone")
        SMOKES.append((h.x(194.5), 60.4, zc))
        panel(b, h.x(188.0), 50.4, zc - 1.6, 3.0, 4.6, h.inward, WHITE, decal="trolls_door")
        window(b, h.x(188.0), 51.2, zc + 2.4, 2.8, 2.8, h.inward)
        hbox(h, 185.4, 186.6, 48.0, 49.5, zc + 1.0, zc + 6.0, PLANK)
        # patches on the knees, sewn on with string
        panel(b, h.x(184.0), 39.0, zc, 9.0, 9.0, h.inward, WOOL["blue" if h.team == "red" else "red"][0],
              decal="trolls_spots", d=0.3)
    panel(b, h.x(150.0), 27.0, -40.0, 8.0, 8.0, "z+", CLOTH[0], decal="trolls_carving", d=0.1)


def _churchyard(b, h: Half) -> None:
    """Between the thighs: a lychgate, a wall, the bell on its own legs, the
    graves of people who were sure they could hold it."""
    y = LAP
    # the lychgate, over the road
    for sz in (-1, 1):
        hbox(h, 166.0, 168.0, y, y + 11.0, sz * 6.2, sz * 8.0, TAR, wrap="trolls_portal")
        hbox(h, 171.0, 173.0, y, y + 11.0, sz * 6.2, sz * 8.0, TAR, wrap="trolls_portal")
        hbox(h, 168.0, 171.0, y, y + 1.6, sz * 6.4, sz * 7.8, TAR_LIGHT, studs=True)
    hbox(h, 164.0, 175.0, y + 11.0, y + 12.4, -10.0, 10.0, TAR_LIGHT)
    for k in range(4):
        hbox(h, 163.4, 175.6, y + 12.4 + 1.5 * k, y + 13.9 + 1.5 * k, -10.6 + 2.6 * k, 10.6 - 2.6 * k, SHINGLE,
             wrap="trolls_shakes")
    _dragon(b, h.x(163.4), y + 18.4, 0.0, h.inward, 0.55)
    drystone(h, 168.0, 171.0, 8.0, 39.0, y, 3.0)
    drystone(h, 168.0, 171.0, -20.0, -8.0, y, 3.0)
    # the bell tower, on its own four legs
    for x in (178.0, 188.0):
        for z in (27.0, 37.0):
            hbox(h, x - 0.9, x + 0.9, y, y + 16.0, z - 0.9, z + 0.9, TAR)
    hbox(h, 176.6, 189.4, y + 16.0, y + 17.2, 25.6, 38.4, PLANK, wrap="trolls_plank")
    for x in (178.0, 188.0):
        for z in (27.0, 37.0):
            hbox(h, x - 0.7, x + 0.7, y + 17.2, y + 25.0, z - 0.7, z + 0.7, TAR)
    for x0, x1, z0, z1 in ((177.0, 180.0, 26.0, 26.8), (186.0, 189.0, 26.0, 26.8), (177.0, 189.0, 37.2, 38.0), (177.0, 177.8, 26.8, 37.2),
                           (188.2, 189.0, 26.8, 37.2)):
        hbox(h, x0, x1, y + 17.2, y + 20.0, z0, z1, FALU[h.team], wrap="trolls_staves")
    for k in range(5):
        w = 8.4 - 1.7 * k
        hbox(h, 183.0 - w, 183.0 + w, y + 25.0 + 1.9 * k, y + 26.9 + 1.9 * k, 32.0 - w, 32.0 + w, SHINGLE,
             wrap="trolls_shakes")
    hbox(h, 182.5, 183.5, y + 34.5, y + 38.0, 31.5, 32.5, GOLD)
    hbox(h, 177.3, 188.7, y + 23.4, y + 24.2, 31.4, 32.6, TAR)
    for x in (178.0, 188.0):
        hbox(h, x - 0.7, x + 0.7, y + 22.4, y + 23.4, 27.7, 36.3, TAR)
    b.rig("trolls_bell", h.x(183.0), y + 23.4, 32.0, team=h.team, s=1.0)
    # the graves
    for k, (x, z) in enumerate(((196.0, 27.0), (201.0, 27.0), (206.0, 27.0), (211.0, 27.0), (216.0, 27.0),
                                (198.5, 34.0), (203.5, 34.0), (208.5, 34.0), (213.5, 34.0), (218.5, 34.0))):
        t = 3.2 + (k * 7 % 4) * 0.4
        solid(h, x, z, y, 2.4, t, 0.8, ("#a4aab4", "#8d929c", "#b4b8bc")[k % 3])
        solid(h, x, z, y + t, 1.5, 0.6, 0.8, ("#a4aab4", "#8d929c", "#b4b8bc")[k % 3])
        ornament(h, x, z - 2.2, y, 2.0, 0.3, 3.2, TURFS[1])
        if k % 3 == 0:
            tuft(h, x, z - 1.4, y, ("#ffffff", "#ffd23a"), 3, k)
    for x, z, text in ((201.0, 27.0, "I SAID LET GO"), (208.5, 34.0, "HE HAD A GOOD GRIP")):
        panel(b, h.x(x), y + 2.0, z - 0.4, 2.2, 2.2, "z-", "#a4aab4", decal=words(text, 2.2, 2.2, "#b8bcc4", "#3a3e46"), d=0.1)
    birch(h, 224.0, 30.0, y, 1.3)
    pine(h, 226.0, 22.0, y, 0.9)
    pine(h, 175.0, 14.0, y, 0.8)
    # stepping stones and a mill-race's worth of moss round the pool
    for x, z, s in ((209.0, -38.0, 0.9), (229.0, -37.4, 1.0), (201.0, -22.0, 0.8)):
        rock(h, x, z, _ground(x, z), s)
    b.rig("trolls_fall", h.x(244.6), 60.0, -28.0, team=h.team, side=h.sx)


# ================================================================ the church
def _church(b, h: Half) -> None:
    """The stave church in the troll's lap: roof upon roof, dragons to keep
    off dragons, and a door behind the altar that nobody likes to discuss."""
    y, f = LAP, LAP + 0.4
    dark = "#4a3226"
    x0, x1 = 190.0, 222.0
    boards(b, *h.xs(188.0, 232.0), -20.0, 20.0, y, f, size=13.0)
    accent = FALU[h.team]
    for sz in (-1, 1):
        # nave walls with a side door each
        for a, c, ya, yb in ((x0, 204.0, f, 36.0), (212.0, x1, f, 36.0), (204.0, 212.0, 24.4, 36.0)):
            hbox(h, a, c, ya, yb, sz * 12.6, sz * 14.0, dark, wrap="trolls_staves")
        # the walk round it, under a lean-to
        for x in (188.6, 196.0, 203.0, 213.0, 220.0):
            hbox(h, x - 0.7, x + 0.7, f, 22.4, sz * 18.6, sz * 20.0, TAR)
            hbox(h, x - 0.88, x + 0.88, 21.0, 22.4, sz * 18.42, sz * 20.18, accent, collide=False)
        for a, c in ((189.3, 195.3), (196.7, 202.3), (213.7, 219.3)):
            hbox(h, a, c, f, f + 2.8, sz * 18.9, sz * 19.7, accent, wrap="trolls_rosemal")
        for k, (z0, z1, yy) in enumerate(((14.0, 22.0, 22.4), (14.0, 19.4, 24.2), (14.0, 16.8, 26.0))):
            hbox(h, 186.6, 224.0, yy, yy + 1.8, sz * z0, sz * z1, SHINGLE, wrap="trolls_shakes")
            hbox(h, 186.6, 224.0, yy + 0.9, yy + 1.8, sz * z1, sz * (z1 + 0.18), accent, collide=False)
        # the west wall and the gables
        hbox(h, x0, x0 + 1.4, f, 36.0, sz * 4.4, sz * 12.6, dark, wrap="trolls_staves")
        hbox(h, x1, x1 + 1.4, f, 36.0, sz * 8.0, sz * 14.0, dark, wrap="trolls_staves")
        # chancel
        hbox(h, x1 + 1.4, 232.0, f, 30.0, sz * 8.6, sz * 10.0, dark, wrap="trolls_staves")
        # corner posts
        for x in (x0 - 0.5, x1 + 0.4):
            hbox(h, x, x + 1.8, y, 36.0, sz * 13.0, sz * 14.7, TAR)
        # high little windows
        for x in (195.0, 200.6, 216.4):
            window(b, h.x(x), 31.6, sz * 14.0, 2.6, 4.8, "z+" if sz > 0 else "z-")
            window(b, h.x(x), 31.6, sz * 12.6, 2.6, 4.8, "z-" if sz > 0 else "z+")
    hbox(h, x0, x0 + 1.4, 26.4, 36.0, -4.4, 4.4, dark, wrap="trolls_staves")
    hbox(h, x1, x1 + 1.4, 28.0, 36.0, -8.0, 8.0, dark, wrap="trolls_staves")
    for k in range(6):
        w = 17.0 - 2.5 * (k + 1)
        hbox(h, x0, x0 + 1.4, 36.0 + 2.4 * k, 38.4 + 2.4 * k, -w, w, dark, wrap="trolls_staves")
        hbox(h, x1, x1 + 1.4, 36.0 + 2.4 * k, 38.4 + 2.4 * k, -w, w, dark, wrap="trolls_staves")
    # the nave roof, hollow inside
    for k in range(7):
        out = 17.0 - 2.5 * k
        inn = max(0.0, out - 3.2) if k < 6 else 0.0
        yy = 36.0 + 2.4 * k
        for sz in (-1, 1):
            if k == 6 and sz > 0:
                continue
            z0, z1 = (sz * inn, sz * out) if k < 6 else (-out, out)
            hbox(h, x0 - 2.4 + 0.02 * k, x1 + 3.0 - 0.02 * k, yy, yy + 2.4, z0, z1, SHINGLE, wrap="trolls_shakes")
        for sz in (-1, 1):
            hbox(h, x0 - 2.3, x1 + 2.9, yy + 1.3, yy + 2.4, sz * out, sz * (out + 0.18), accent, collide=False)
            hbox(h, x0 - 3.0, x0 - 2.4, yy + 0.2, yy + 2.4, sz * max(0.0, out - 2.7), sz * (out + 0.3), GOLD)
    # the chancel's
    for k in range(4):
        w = 12.4 - 2.8 * k
        hbox(h, x1 + 1.4, 232.0, 30.0 + 2.2 * k, 32.2 + 2.2 * k, -w, w, SHINGLE, wrap="trolls_shakes")
    # a turret on the ridge, roof on roof
    hbox(h, 200.0, 210.0, 52.8, 59.0, -5.0, 5.0, dark, wrap="trolls_staves")
    for k, (w, t) in enumerate(((7.4, 1.8), (5.8, 1.8), (4.2, 2.0))):
        yy = 59.0 + (0.0, 1.8, 3.6)[k]
        hbox(h, 205.0 - w, 205.0 + w, yy, yy + t, -w, w, SHINGLE, wrap="trolls_shakes")
        hbox(h, 205.0 - w - 0.18, 205.0 + w + 0.18, yy + t - 0.9, yy + t - 0.1, -w - 0.18, w + 0.18, accent, collide=False)
    hbox(h, 202.4, 207.6, 64.6, 69.0, -2.6, 2.6, dark, wrap="trolls_staves")
    for k, (w, t) in enumerate(((4.4, 1.8), (3.0, 2.2), (1.7, 3.0), (0.7, 6.0))):
        yy = 69.0 + (0.0, 1.8, 4.0, 7.0)[k]
        hbox(h, 205.0 - w, 205.0 + w, yy, yy + t, -w, w, SHINGLE if k < 3 else GOLD, wrap="trolls_shakes" if k < 3 else "")
    for face, dx in ((h.inward, -1.0), (h.outward, 1.0)):
        _dragon(b, h.x(205.0 + dx * 7.4), 60.6, 0.0, face, 0.5)
        _dragon(b, h.x(205.0 + dx * 4.4), 70.2, 0.0, face, 0.34)
    _dragon(b, h.x(x0 - 2.6), 51.6, 0.0, h.inward, 1.0)
    _church_porch(b, h, dark, accent)
    _church_inside(b, h, dark, accent)


def _church_porch(b, h: Half, dark, accent) -> None:
    y, f = LAP, LAP + 0.4
    hbox(h, 183.0, 188.0, y, f, -7.0, 7.0, "#8a6a48", wrap="trolls_plank")
    hbox(h, 181.4, 183.0, y, y + 0.2, -6.0, 6.0, "#8d8a86", studs=True)
    for sz in (-1, 1):
        hbox(h, 183.0, 184.6, f, 25.0, sz * 5.4, sz * 7.0, TAR, wrap="trolls_portal")
        hbox(h, 184.6, 190.0, f, f + 3.0, sz * 5.9, sz * 6.7, accent, wrap="trolls_rosemal")
        panel(b, h.x(190.0), 20.0, sz * 6.6, 4.0, 11.4, h.inward, TAR_LIGHT, decal="trolls_portal", d=0.3)
    hbox(h, 181.6, 190.0, 25.0, 26.2, -9.0, 9.0, TAR_LIGHT)
    for k in range(4):
        w = 9.4 - 2.3 * k
        hbox(h, 181.0, 190.0, 26.2 + 1.9 * k, 28.1 + 1.9 * k, -w, w, SHINGLE, wrap="trolls_shakes")
        for sz in (-1, 1):
            hbox(h, 180.5, 181.0, 26.4 + 1.9 * k, 28.1 + 1.9 * k, sz * max(0.0, w - 2.5), sz * (w + 0.3), GOLD)
    _dragon(b, h.x(181.2), 33.4, 0.0, h.inward, 0.6)
    panel(b, h.x(190.0), 42.0, 0.0, 9.0, 9.0, h.inward, dark, decal="trolls_sun", d=0.24)


def _church_inside(b, h: Half, dark, accent) -> None:
    f = LAP + 0.4
    # the staves the thing is named for, and their crosses
    for x in (196.4, 203.0, 213.0, 219.6):
        for sz in (-1, 1):
            hbox(h, x - 0.8, x + 0.8, f, 36.0, sz * 7.4, sz * 9.0, TAR_LIGHT, wrap="trolls_portal")
            hbox(h, x - 1.2, x + 1.2, 27.6, 28.8, sz * 7.0, sz * 9.4, accent, collide=False)
        hbox(h, x - 0.5, x + 0.5, 33.4, 34.6, -7.4, 7.4, TAR_LIGHT, collide=False)
    for sz in (-1, 1):
        hbox(h, 191.4, 222.0, 28.8, 30.2, sz * 7.8, sz * 8.6, accent, collide=False, wrap="trolls_frieze")
        # pews
        for x in (194.2, 199.4, 215.6):
            hbox(h, x - 0.8, x + 0.8, f, f + 1.4, sz * 3.2, sz * 7.2, PLANK, wrap="trolls_plank")
            hbox(h, x - 1.2 if x < 210 else x - 1.2, x - 0.8, f, f + 3.2, sz * 3.2, sz * 7.2, accent, wrap="trolls_rosemal")
        # painted walls
        for x, w in ((197.4, 10.0), (217.0, 8.6)):
            panel(b, h.x(x), 21.0, sz * 12.6, w, 8.0, "z-" if sz > 0 else "z+", "#e8d8b0", decal="trolls_rosemal", d=0.14)
        # candles on the altar rail
        hbox(h, 222.6, 223.4, f, f + 2.4, sz * 4.4, sz * 8.4, TAR_LIGHT, wrap="trolls_portal")
        ornament(h, 226.0, sz * 1.8, f + 3.4, 0.5, 1.6, 0.5, "#f8f4e8")
        ornament(h, 226.0, sz * 1.8, f + 5.0, 0.4, 0.7, 0.4, "#ffb03a", material="neon")
    hbox(h, 224.4, 227.6, f, f + 2.7, -2.8, 2.8, "#f4f0e4")
    hbox(h, 224.2, 227.6, f + 2.7, f + 3.4, -3.0, 3.0, accent)
    hbox(h, 227.6, 228.4, f, f + 11.0, -3.2, 3.2, TAR)
    panel(b, h.x(227.6), f + 7.4, 0.0, 5.8, 6.4, h.inward, GOLD, decal="trolls_altar", d=0.2)
    panel(b, h.x(228.4), f + 6.4, 0.0, 5.6, 3.4, h.outward, TAR_LIGHT, decal=words("TO THE POCKET", 5.6, 3.4), d=0.2)
    # the organ over the west door
    hbox(h, 191.4, 194.0, 28.0, 29.2, -6.0, 6.0, PLANK, collide=False)
    for k in range(9):
        t = 5.4 - abs(k - 4) * 0.7
        hbox(h, 192.0, 193.0, 29.2, 29.2 + t, -4.4 + k * 1.0, -3.6 + k * 1.0, "#c8ccd4", collide=False, material="metal")
    b.rig("trolls_chandelier", h.x(208.0), 33.4, 0.0, drop=9.0)
    b.rig("trolls_votive", h.x(200.0), 33.2, 0.0, side=h.sx)


# ================================================================ the pocket
def _belt(b, h: Half, L: Land) -> None:
    """The belt, wide enough to drive a cart along, and its buckle."""
    for y0, y1, z0, z1 in ((42.0, 45.0, 6.0, 26.0), (22.0, 26.0, 21.0, 26.0), (26.0, 42.0, 22.0, 26.0)):
        for sz in (-1, 1):
            hbox(h, 229.6, 232.0, y0, y1, sz * z0, sz * z1, GOLD, material="metal")
    # stitching along the leather, top and bottom
    for k in range(16):
        z = -45.0 + 6.0 * k
        for y in (40.4, 30.6):
            if abs(z) < 27.0:
                continue
            panel(b, h.x(232.0), y, z, 3.4, 0.7, h.inward, CREAM, d=0.16)
    for z in (-38.0, -33.0, 33.0, 38.0):                       # the holes let out over the years
        panel(b, h.x(232.0), 35.6, z, 2.4, 2.4, h.inward, "#1c120c", d=0.12)
    # the shirt tail under it
    for k in range(5):
        for sz in (-1, 1):
            z = 23.0 + 3.6 * k
            panel(b, h.x(232.0), 21.5, sz * z, 3.5, 15.0, h.inward, ("#e8e0cc", "#7aa0c0")[k % 2], d=0.14 + 0.03 * (k % 2),
                  decal="trolls_knit")
    # the button-hole: blanket stitch all round
    for sz in (-1, 1):
        for k in range(4):
            hbox(h, 243.82, 244.0, 43.0 + 2.4 * k, 44.2 + 2.4 * k, sz * 4.0, sz * 6.0, CREAM, collide=False)
    for k in range(5):
        hbox(h, 243.82, 244.0, 52.0, 54.0, -3.6 + 1.6 * k, -2.8 + 1.6 * k, CREAM, collide=False)
    # what people leave on a belt: a bench, a flower box, a line of washing
    for sz in (-1, 1):
        hbox(h, 241.6, 243.4, BELT, BELT + 1.5, sz * 12.0, sz * 20.0, PLANK, wrap="trolls_plank")
        crate(h, 241.4, sz * 27.6, BELT, 3.6)
        crate(h, 241.8, sz * 31.6, BELT, 2.8)
        lamp(h, 242.4, sz * 38.0, BELT, 7.0)


def _pocket(b, h: Half) -> None:
    """The belly pocket: everything the troll had on him in 1382, and the
    flag in the middle of it.  Knitted on the inside too."""
    y = LAP
    wool = WOOL[h.team]
    # the lining
    for k in range(6):
        for m in range(3):
            z, yy = -30.0 + 12.0 * k, 20.4 + 12.6 * m
            c = CREAM if (k + m) % 4 == 0 else wool[(k + m) % 3]
            if not (m == 0 and k in (2, 3)):
                panel(b, h.x(248.0), yy, z, 11.9, 12.5, h.outward, c, decal="trolls_knit", d=0.16)
            panel(b, h.x(296.0), yy, z, 11.9, 12.5, h.inward, c, decal="trolls_knit", d=0.16)
    for k in range(4):
        for m in range(3):
            x, yy = 254.0 + 12.0 * k, 20.4 + 12.6 * m
            c = CREAM if (k + m) % 4 == 1 else wool[(k + m + 1) % 3]
            panel(b, h.x(x), yy, 36.0, 11.9, 12.5, "z-", c, decal="trolls_knit", d=0.16)
            panel(b, h.x(x), yy, -36.0, 11.9, 12.5, "z+", c, decal="trolls_knit", d=0.16)
    # the seams, in string
    for sz in (-1, 1):
        for k in range(8):
            for x, f in ((248.17, h.outward), (295.83, h.inward)):
                panel(b, h.x(x), 17.3 + 4.6 * k, sz * 34.9, 1.4, 2.6, f, CREAM, d=0.1)
    # the floor: felt, in squares
    for i in range(6):
        for j in range(9):
            x, z = 252.0 + 8.0 * i, -32.0 + 8.0 * j
            if x < 272.0 and -34.0 < z < -18.0:
                continue
            hbox(h, x - 3.95, x + 3.95, y, y + 0.1, z - 3.95, z + 3.95, (wool[2], CREAM, "#7a5a48")[(i + 2 * j) % 3],
                 collide=False)
    # the flag's own stand: a coat button, brass
    top = kit.pedestal(b, h.x(FLAG_X), 0.0, y, h.colour, h.neon, base=GOLD)
    b.flag(h.team, h.x(FLAG_X), top, 0.0)
    _pocket_stairs(b, h)
    _hoard(b, h)


def _pocket_stairs(b, h: Half) -> None:
    y = LAP
    # the gallery inside the button-hole
    boards(b, *h.xs(248.0, 256.0), -36.0, 36.0, BELT - 1.6, BELT, PLANK, size=9.0)
    for lo, hi in ((-36.0, -19.0), (-13.0, 28.4)):
        bays(b, *h.xs(255.2, 256.0), BELT, BELT + 2.8, lo, hi, OCHRE)
    for z in (-34.6, -10.0, 10.0, 27.0):
        hbox(h, 254.4, 256.0, y, BELT - 1.6, z - 0.8, z + 0.8, TAR)
    # down the north wall by a stair of matchsticks, and round
    hsteps_x(h, 256.0, 288.0, 29.0, 35.6, BELT, 28.0, "#d8b078", thick=1.8, rise=0.9)
    hbox(h, 288.0, 295.8, 26.2, 28.0, 28.0, 35.8, "#d8b078", wrap="trolls_plank")
    hsteps_z(h, 28.0, 2.0, 289.0, 295.6, 28.0, y, "#d8b078", thick=1.8, rise=0.9)
    _rail(b, "x", h.x(256.6), h.x(287.4), 28.2, 29.0, BELT, 28.0, "#c84a30", n=12)
    lo, hi = h.xs(288.2, 289.0)
    _rail(b, "z", 27.4, 4.0, lo, hi, 28.0, y, "#c84a30", n=10)
    for x in (268.0, 280.0):
        hbox(h, x - 0.7, x + 0.7, y, BELT - (x - 256.0) * 0.4375 - 1.9, 29.2, 30.6, "#d8b078")
        hbox(h, x - 0.9, x + 0.9, y, y + 2.0, 29.0, 30.8, "#c84a30", collide=False)
    # down the south side by a spoon
    n = 20
    for k in range(n):
        x0 = 256.0 + 1.8 * k
        yy = BELT - 1.4 * (k + 1)
        if yy < y + 0.4:
            break
        hbox(h, x0, x0 + 1.8, yy - 1.2, yy, -18.6, -13.4, "#c8ccd4", material="metal")
    # the worm's way comes up through the lining: a rim round the hole
    for sz in (-32.6, -20.0):
        hbox(h, 248.0, 272.0, y, y + 2.6, sz, sz + 0.6, CREAM, wrap="trolls_ribs")


def _hoard(b, h: Half) -> None:
    y = LAP
    rng = random.Random(0x60D)
    # money, in heaps
    for cx, cz, r, n in ((288.0, -8.0, 6.4, 4), (262.0, 20.0, 5.2, 3), (280.0, 20.0, 4.4, 3), (291.0, -20.0, 4.0, 2)):
        for k in range(n):
            w = r - 1.45 * k
            hbox(h, cx - w, cx + w, y + 1.1 * k, y + 1.1 * (k + 1), cz - w * 0.8, cz + w * 0.8,
                 (GOLD, "#e0ac2c", "#ffd65a")[k % 3], studs=True, material="metal")
        for k in range(6):
            a = k * 1.05 + cx
            px, pz = cx + math.cos(a) * r * 0.96, cz + math.sin(a) * r * 0.76
            ornament(h, px, pz, y + 0.1, 0.8, 0.5, 0.7, GOLD, material="neon")
    # a bun he was saving: one bite out of it
    for k, (w, d, t, c) in enumerate(((8.4, 8.4, 3.0, "#d8a05a"), (9.4, 9.4, 3.4, "#c8843c"), (7.4, 7.4, 2.2, "#b87430"))):
        yy = y + (0.0, 3.0, 6.4)[k]
        if k < 2:
            hbox(h, 286.0 - w / 2.0, 286.0 + w / 2.0, yy, yy + t, -31.0 - d / 2.0, -31.0 + d / 2.0, c)
        else:
            hbox(h, 286.0 - w / 2.0, 286.0 + w / 2.0, yy, yy + t, -31.0 - d / 2.0, -31.0 + d / 2.0, c, studs=True)
    for k in range(7):                                        # sugar on top
        ornament(h, 283.4 + (k % 3) * 2.5, -33.4 + (k // 3) * 2.4, y + 8.6, 0.7, 0.4, 0.7, "#ffffff")
    ornament(h, 281.2, -27.2, y + 3.4, 0.5, 2.6, 0.5, "#f8e8c8")
    # marbles, a thimble, a stub of candle, keys nobody has the doors for
    h.sphere(264.0, y + 3.6, 27.0, 7.2, 7.2, 7.2, "#58d8ff", material="glass", alpha=0.75)
    h.sphere(264.0, y + 3.6, 27.0, 3.0, 3.0, 3.0, "#ff6ab8", collide=False, material="neon")
    h.sphere(292.4, y + 2.6, 16.0 - 30.0, 5.2, 5.2, 5.2, "#9aff8a", material="glass", alpha=0.75)
    h.sphere(292.4, y + 2.6, -14.0, 2.2, 2.2, 2.2, "#ffd23a", collide=False, material="neon")
    h.cyl(256.0, y + 3.2, -10.0, 5.6, 6.4, 5.6, "#c8ccd4", material="metal")
    h.cyl(256.0, y + 6.5, -10.0, 6.2, 0.4, 6.2, "#e0e4ea", material="metal")
    solid(h, 252.0, 32.4, y, 4.4, 12.0, 4.4, "#f4ecd8")
    ornament(h, 252.0, 32.4, y + 12.0, 0.6, 1.2, 0.6, "#3a3a3a")
    b.rig("trolls_flame", h.x(252.0), y + 14.0, 32.4, s=2.0)
    hbox(h, 258.0, 270.0, y, y + 0.9, 32.0, 33.4, "#b8a05a", material="metal")
    hbox(h, 268.6, 270.0, y, y + 0.9, 30.4, 32.0, "#b8a05a", material="metal")
    # his watch, on the back wall, and his handkerchief over the seam
    panel(b, h.x(295.8), 40.0, 0.0, 15.0, 15.0, h.inward, "#c8962a", decal="trolls_watch", d=0.5)
    b.rig("trolls_watch", h.x(295.2), 40.0, 0.0, side=h.sx)
    b.rig("trolls_hanky", h.x(276.0), 51.6, -10.0, team=h.team)
    b.rig("trolls_mouse", h.x(280.0), y, 27.0, side=h.sx)
    # six stones round the flag with runes that wake up when it is gone
    spots = []
    for k, (dx, dz) in enumerate(((-15.0, 9.0), (-15.0, -9.0), (0.0, 17.0), (0.0, -16.4), (14.6, 10.0), (14.6, -10.0))):
        x, z = FLAG_X + dx, dz
        if k == 3:
            continue
        solid(h, x, z, y, 2.6, 6.4 + (k % 3) * 0.8, 2.0, STONE[k % 4], wrap="trolls_rock")
        spots.append(b.at(h.x(x), y + 4.0, z))
    b.rig("trolls_runes", h.x(FLAG_X), y, 0.0, team=h.team, points=spots)


# ============================================================== the north side
def _harbour(b, h: Half) -> None:
    """The quay: red boathouses, a crane, boats on their moorings, cod on
    the racks for as far as anybody cares to smell it."""
    y = QUAY
    names = ("NETS", "HERRING", "BOATS FOR HIRE")
    for k, (z0, z1, wall, roof) in enumerate(((78.0, 94.0, "#a8281e", "turf"), (106.0, 122.0, "#dc9a34", "shingle"),
                                              (134.0, 148.0, "#a8281e", "turf"))):
        zc = (z0 + z1) / 2.0
        house(h, 106.0, 122.0, z0, z1, y, wall, 10.0, "x", doors=[("in", zc - 5.0, zc + 5.0),
              ("z+" if k != 1 else "z-", 109.0, 117.0)], windows=[("z-" if k != 1 else "z+", 114.0, 3.0)],
              roof=roof, tiers=4, rise=1.7, over=1.8)
        panel(b, h.x(106.0), y + 11.6, zc, 9.0, 2.2, h.inward, WHITE, decal=words(names[k], 9.0, 2.2), d=0.4)
        # a ridge beam with a pulley for hauling up
        ornament(h, 103.4, zc, y + 15.2, 4.4, 0.7, 0.7, TAR)
        # inside: a boat on trestles, or a wall of barrels, or a bench and nets
        if k == 0:
            boat(h, 116.0, zc - 3.0, y + 0.3, "x", 9.0, "#2f8f5a", oars=False)
            for i in range(4):
                panel(b, h.x(121.0), y + 6.0, z0 + 3.0 + 3.3 * i, 2.6, 4.6, h.inward, "#5a7a5a", decal="trolls_net", d=0.3)
        elif k == 1:
            for i, (x, z) in enumerate(((118.6, 109.6), (118.6, 113.6), (118.6, 117.6), (114.6, 118.8), (110.6, 118.8))):
                barrel(h, x, z, y + 0.3, 1.0, ("#8a5a32", "#7a4e2c")[i % 2])
            barrel(h, 118.6, 111.6, y + 4.1, 1.0, "#9a683a")
        else:
            hbox(h, 118.0, 120.6, y + 0.3, y + 3.0, 137.0, 145.0, PLANK, wrap="trolls_plank")
            for i, c in enumerate(("#ff7a2a", "#ffd23a", "#f4f1e8")):
                solid(h, 119.2, 138.4 + 2.4 * i, y + 3.0, 1.7, 1.7, 1.7, c)
            boat(h, 112.4, 137.6, y + 0.3, "x", 8.0, "#e8b83a", oars=False)
    # the edge: bollards, ladders down to the water, lamps
    for z in (74.0, 90.0, 106.0, 122.0, 154.0, 170.0):
        h.cyl(86.0, y + 1.0, z, 1.6, 2.0, 1.6, IRON, material="metal")
        h.cyl(86.0, y + 2.2, z, 2.2, 0.4, 2.2, IRON, material="metal")
    for z in (98.0, 138.0):
        hbox(h, 81.0, 84.0, 0.0, 2.0, z - 4.0, z + 4.0, "#7a6a58", studs=True)
    for z in (80.0, 114.0, 146.0, 172.0):
        lamp(h, 89.4, z, y, 9.0)
    # the crane, with last night's catch still in the net
    solid(h, 92.0, 128.0, y, 5.0, 1.6, 5.0, "#8d8a86", studs=True)
    solid(h, 92.0, 128.0, y + 1.6, 1.8, 14.0, 1.8, TAR)
    hbox(h, 78.0, 95.0, y + 15.6, y + 17.0, 127.3, 128.7, TAR)
    hbox(h, 93.0, 96.6, y + 12.8, y + 15.6, 126.4, 129.6, IRON)
    b.rig("trolls_crane", h.x(79.4), y + 15.6, 128.0, drop=7.0, seed=h.sx)
    # boxes of fish, pots, nets in a heap
    for x, z, s in ((96.0, 73.0, 3.4), (100.0, 73.6, 2.8), (96.4, 101.0, 3.6), (100.6, 116.0, 3.0), (93.6, 142.0, 3.4),
                    (99.0, 160.0, 4.0), (99.0, 164.6, 3.0)):
        crate(h, x, z, y, s)
    for x, z, c, up in ((96.0, 73.0, "#9ab8c8", 3.4), (96.4, 101.0, "#c8d4dc", 3.6), (99.0, 160.0, "#9ab8c8", 4.0)):
        ornament(h, x, z, y + up, 2.6, 0.4, 2.6, c)
    for x, z in ((92.4, 96.0), (95.4, 94.4), (91.0, 158.0)):
        solid(h, x, z, y, 2.6, 1.8, 2.6, "#6a5a3a", wrap="trolls_net")
    for x, z in ((99.6, 84.0), (102.4, 86.6), (101.0, 127.0)):
        barrel(h, x, z, y, 0.95, "#4a6a8a")
    signpost(h, 90.0, 164.0, y, [("FERRY", 6.0), ("WHEN IT COMES", 8.6)], "in", 8.4)
    # two smacks lying alongside, good to jump down onto
    _smack(b, h, 72.0, 112.0, "#2f6f8f", "MARIT")
    _smack(b, h, 72.0, 156.0, "#a8402e", "LILLEBROR")
    boat(h, 78.6, 84.0, 0.0, "z", 12.0, "#e8b83a")
    # the racks: cod, drying
    racks = []
    for z in (153.0, 160.0, 167.0):
        for x in (112.0, 122.0, 132.0):
            yy = _ground(x, z)
            solid(h, x, z, yy, 0.9, 19.6 - yy, 0.9, TAR_LIGHT)
        for yy in (15.6, 18.4):
            hbox(h, 111.0, 133.0, yy, yy + 0.6, z - 0.3, z + 0.3, TAR_LIGHT, collide=False)
        racks += [b.at(h.x(112.6), yy, z) for yy in (15.6, 18.4)]
    b.rig("trolls_cod", h.x(122.0), 15.6, 160.0, racks=racks, n=9, side=h.sx)
    # people: somebody fishing off the end, somebody with a barrow of ice
    b.rig("trolls_angler", h.x(85.6), y, 150.0, yaw=h.yaw_in, seed=1.0 + h.sx)
    b.rig("trolls_angler", h.x(85.6), y, 96.0 - 10.0, yaw=h.yaw_in, seed=5.0 + h.sx)


def _smack(b, h: Half, x, z, c, name) -> None:
    """A fishing smack, afloat, decked over, with a wheelhouse to hide behind."""
    L = 11.0
    hbox(h, x - 4.0, x + 4.0, 0.0, 2.6, z - L, z + L, "#7a3a2a")
    hbox(h, x - 4.4, x + 4.4, 1.2, 3.0, z - L + 1.0, z + L - 1.0, c, wrap="trolls_plank")
    hbox(h, x - 3.0, x + 3.0, 0.4, 3.4, z + L, z + L + 2.4, c)
    hbox(h, x - 1.4, x + 1.4, 1.2, 4.6, z + L + 2.4, z + L + 4.2, c)
    hbox(h, x - 3.6, x + 3.6, 3.0, 3.1, z - L + 1.4, z + L - 1.0, PLANK, collide=False)
    for s in (-1, 1):
        hbox(h, x + s * 3.6, x + s * 4.6, 3.0, 4.8, z - L + 0.6, z + L + 0.6, WHITE)
    hbox(h, x - 3.6, x + 3.6, 3.0, 4.8, z - L + 0.2, z - L + 1.2, WHITE)
    hbox(h, x - 2.4, x + 2.4, 3.0, 9.0, z - 7.0, z - 2.0, WHITE, wrap="trolls_staves")
    hbox(h, x - 2.9, x + 2.9, 9.0, 9.7, z - 7.6, z - 1.4, c)
    window(b, h.x(x), 7.0, z - 2.0, 3.4, 2.8, "z+")
    panel(b, h.x(x + 4.4), 2.0, z + 6.0, 6.0, 1.3, h.outward, c, decal=words(name, 6.0, 1.3, c, "#ffffff"), d=0.14)
    solid(h, x, z + 3.0, 3.0, 0.8, 13.0, 0.8, TAR_LIGHT)
    hbox(h, x - 0.3, x + 0.3, 9.7, 10.3, z - 6.4, z + 2.6, TAR_LIGHT)
    b.rig("trolls_pennant", h.x(x), 16.0, z + 3.0, team=h.team, seed=x + z)


def _farm(b, h: Half) -> None:
    """The farm: fields up the hill a wall at a time, a yard with a house, a
    barn and a storehouse on stone feet, grass on every roof."""
    # lowest field: hay on its racks, like washing
    for z in (82.0, 90.0, 122.0, 130.0, 138.0):
        x0, x1 = 126.0, 137.0
        hbox(h, x0, x1, 9.2, 14.6, z - 0.8, z + 0.8, "#c8b04a", wrap="trolls_barley")
        hbox(h, x0 + 0.4, x1 - 0.4, 14.6, 15.4, z - 0.5, z + 0.5, "#dcc45e")
        for x in (x0 - 0.4, x1 + 0.4):
            solid(h, x, z, 8.0, 0.7, 8.0, 0.7, TAR_LIGHT)
    # the barley, waist high at its edges, and who looks after it
    for x0, x1, z0, z1 in ((142.0, 158.0, 78.0, 84.0), (142.0, 150.0, 88.0, 102.0), (154.0, 158.0, 88.0, 102.0)):
        hbox(h, x0, x1, 12.0, 14.4, z0, z1, "#e2c04e", wrap="trolls_barley")
    b.rig("trolls_scarecrow", h.x(152.0), 12.0, 95.0, side=h.sx)
    # potatoes, and the pasture over the road from them
    for k in range(4):
        z = 79.6 + 6.0 * k
        hbox(h, 162.0, 174.0, 16.0, 17.1, z - 1.6, z + 1.6, "#7a5a3a", wrap="trolls_furrows")
        for i in range(5):
            ornament(h, 163.4 + 2.4 * i, z, 17.1, 0.76, 0.7, 0.76, ("#4fae3e", "#3f9a38")[i % 2])
    b.rig("trolls_sheep", h.x(168.0), 16.0, 132.0, n=6, area=zone(b, h, 161.0, 175.0, 118.5, 146.5), seed=3.0 + h.sx)
    fence(h, 161.0, 117.0, 175.0, 117.0, 16.0)
    # walls on the terraces' lips, with gaps for the road
    for x, y, spans in ((140.8, 12.0, ((78.0, 90.0), (120.0, 134.0))), (160.8, 16.0, ((88.0, 100.0), (134.0, 146.0))),
                        (176.8, 20.0, ((82.0, 100.0), (118.0, 125.0)))):
        for z0, z1 in spans:
            drystone(h, x - 0.8, x + 0.8, z0, z1, y, 3.0)
    lamp(h, 158.0, 102.6, 14.0, 8.0)
    lamp(h, 178.6, 102.4, TUN, 8.0)
    signpost(h, 178.6, 117.4, TUN, [("SHOULDER  1382 STEPS", 9.4), ("CHURCH", 5.6)], "in", 8.4)
    _barn(b, h)
    _farmhouse(b, h)
    _storehouse(b, h)
    # the yard tree, a bench round it, a well with a sweep
    solid(h, 190.0, 113.0, TUN, 2.6, 13.0, 2.6, "#6a4e34")
    for k, (dx, dz, yy, w, t) in enumerate(((0.0, 0.0, 31.0, 13.0, 5.0), (1.7, -1.0, 36.0, 10.0, 4.0), (-2.3, 1.7, 34.4, 9.2, 4.2),
                                            (0.6, 0.4, 40.0, 6.0, 3.0))):
        ornament(h, 190.0 + dx, 113.0 + dz, yy, w, t, w * 0.94, LEAF[k % 3])
    for x0, x1, z0, z1 in ((186.4, 193.6, 109.0, 110.2), (186.4, 193.6, 115.8, 117.0)):
        hbox(h, x0, x1, TUN, TUN + 1.5, z0, z1, PLANK, wrap="trolls_plank")
    solid(h, 204.0, 119.0, TUN, 4.6, 3.0, 4.6, "#a8a49c", wrap="trolls_drystone")
    ornament(h, 204.0, 119.0, TUN + 2.6, 3.4, 0.5, 3.4, WATER)
    solid(h, 204.0, 123.4, TUN, 0.9, 9.0, 0.9, TAR_LIGHT)
    hbox(h, 203.6, 204.4, TUN + 8.4, TUN + 9.0, 116.0, 127.4, TAR_LIGHT)
    ornament(h, 204.0, 118.6, TUN + 4.5, 0.16, 4.0, 0.16, "#3a3a3a")
    solid(h, 204.0, 118.6, TUN + 3.1, 1.3, 1.4, 1.3, "#8a5a32")
    b.rig("trolls_goats", h.x(210.0), TUN, 100.0, points=[b.at(h.x(209.0), 36.8, 84.4), b.at(h.x(215.0), 35.2, 89.6),
                                                        b.at(h.x(186.0), 41.4, 133.0), b.at(h.x(193.0), 39.6, 141.0)],
          seed=2.0 + h.sx)
    b.rig("trolls_hens", h.x(198.0), TUN, 104.0, n=5, area=zone(b, h, 191.0, 203.0, 100.0, 108.0), seed=6.0 + h.sx)
    # up behind: spruce and birch to the foot of the cliff
    for x, z, s in ((180.0, 152.0, 1.1), (192.0, 158.0, 1.25), (204.0, 153.0, 1.0), (214.0, 160.0, 1.3), (168.0, 160.0, 1.15),
                    (156.0, 154.0, 1.0), (148.0, 164.0, 1.2), (226.0, 148.0, 1.1), (232.0, 96.0, 0.9), (228.0, 122.0, 0.9)):
        pine(h, x, z, _ground(x, z), s)
    for x, z, s in ((132.0, 146.0, 1.0), (144.0, 150.0, 1.05), (222.0, 104.0, 1.0), (172.0, 150.6, 0.9), (142.0, 74.6, 0.9),
                    (226.0, 84.0, 1.0)):
        birch(h, x, z, _ground(x, z), s)
    for x, z, s in ((228.0, 112.0, 1.1), (146.0, 158.0, 1.2), (222.0, 142.0, 1.0)):
        rock(h, x, z, _ground(x, z), s)


def _barn(b, h: Half) -> None:
    """The barn: hay in the loft, a ramp in, and where the team falls back to
    on this side."""
    x0, x1, z0, z1 = 178.0, 200.0, 126.0, 147.0
    y = TUN
    house(h, x0, x1, z0, z1, y, "#a8281e", 13.0, "x", doors=[("in", 131.0, 141.0), ("z-", 184.0, 194.0), ("out", 131.0, 141.0)],
          windows=[("z+", 184.0, 4.0), ("z+", 194.0, 4.0)], tiers=5, rise=1.7, over=2.0)
    f = y + 0.3
    # the loft, on posts, and its stair
    hbox(h, 179.0, 199.0, f + 7.4, f + 8.2, 141.4, 146.0, PLANK, wrap="trolls_plank")
    for x in (180.4, 186.0, 192.4, 198.4):
        solid(h, x, 142.0, f, 1.0, 7.4, 1.0, TAR)
    for x, s in ((181.6, 3.6), (186.0, 3.2), (196.6, 3.6)):
        solid(h, x, 144.0, f + 8.2, s, s * 0.7, 3.4, "#d8c050", wrap="trolls_barley")
    for x, z in ((181.0, 128.6), (181.0, 143.0), (197.0, 128.6)):
        solid(h, x, z, f, 3.6, 2.6, 3.4, "#d8c050", wrap="trolls_barley")
    solid(h, 181.0, 128.6, f + 2.6, 3.0, 2.2, 3.0, "#cfb648", wrap="trolls_barley")
    # a hay cart
    hbox(h, 191.4, 197.4, f + 1.4, f + 2.0, 142.6, 145.6, PLANK_DARK)
    for x, z in ((189.0, 131.0), (184.4, 135.6), (189.0, 137.6), (194.4, 134.6)):
        b.outpost(h.team, h.x(x), f, z, h.yaw_in, size=4.6)
    hbox(h, 188.6, 189.4, f + 11.4, f + 12.7, 134.0, 134.8, IRON, collide=False)
    hbox(h, 188.0, 190.0, f + 9.4, f + 11.4, 133.4, 135.4, LAMP, collide=False, material="neon")
    panel(b, h.x(178.0), y + 10.6, 136.0, 9.0, 2.0, h.inward, WHITE, decal=words("COWS. MOSTLY OUT.", 9.0, 2.0), d=0.4)


def _farmhouse(b, h: Half) -> None:
    x0, x1, z0, z1 = 204.0, 220.0, 80.0, 94.0
    y = TUN
    house(h, x0, x1, z0, z1, y, "#e6c25a", 9.6, "x", doors=[("z+", 208.0, 214.0), ("in", 83.0, 89.0)],
          windows=[("z-", 209.0, 3.0), ("z-", 215.0, 3.0), ("out", 87.0, 3.0), ("z+", 217.4, 3.0)],
          tiers=4, rise=1.6, over=1.6, chimney=(216.0, 85.0))
    f = y + 0.3
    # in the kitchen: the stove, the table laid, two beds in a cupboard
    solid(h, 217.0, 84.0, f, 3.4, 3.4, 3.4, IRON, material="metal")
    ornament(h, 215.2, 84.0, f + 0.8, 0.3, 1.6, 1.8, "#ff8a2a", material="neon")
    solid(h, 217.0, 84.0, f + 3.4, 1.2, 6.0, 1.2, IRON)
    solid(h, 209.6, 84.6, f + 2.0, 5.0, 0.6, 2.8, PLANK)
    for dx in (-2.0, 2.0):
        solid(h, 209.6 + dx, 84.6, f, 0.6, 2.0, 2.0, PLANK_DARK)
    for i, c in enumerate(("#e8e0d0", "#c8402c", "#e8e0d0")):
        ornament(h, 208.0 + 1.6 * i, 84.4, f + 2.6, 0.7, 0.35, 0.7, c)
    solid(h, 216.6, 91.0, f, 5.0, 7.0, 3.0, FALU[h.team], wrap="trolls_rosemal")
    hbox(h, 210.4, 212.4, f + 6.4, f + 8.0, 86.0, 88.0, LAMP, collide=False, material="neon")
    hbox(h, 211.2, 211.6, f + 8.0, f + 9.3, 86.8, 87.2, IRON, collide=False)
    # flowers at the door
    for x in (206.4, 215.6):
        solid(h, x, 95.0, y, 1.2, 1.2, 1.2, "#8a5a32")
        ornament(h, x, 95.0, y + 1.2, 0.76, 0.8, 0.76, "#ff6a7a")


def _storehouse(b, h: Half) -> None:
    """The storehouse, up on stones so the mice cannot reach the ham."""
    y = TUN
    x0, x1, z0, z1 = 207.0, 217.0, 106.0, 116.0
    for x in (x0 + 1.4, x1 - 1.4):
        for z in (z0 + 1.4, z1 - 1.4):
            solid(h, x, z, y, 1.8, 2.6, 1.8, "#8d8a86", wrap="trolls_drystone")
            solid(h, x, z, y + 2.6, 2.8, 0.8, 2.8, "#a8a49c")
    hbox(h, x0 - 0.4, x1 + 0.4, y + 3.4, y + 4.4, z0 - 0.4, z1 + 0.4, TAR)
    hbox(h, x0, x1, y + 4.4, y + 13.0, z0, z1, "#7a4a2a", wrap="trolls_staves")
    hbox(h, x0 - 1.4, x1 + 1.4, y + 13.0, y + 14.4, z0 - 1.4, z1 + 1.4, TAR)
    hbox(h, x0 - 1.4, x1 + 1.4, y + 14.4, y + 20.0, z0 - 1.4, z1 + 1.4, "#8a5632", wrap="trolls_portal")
    for k in range(4):
        hbox(h, x0 - 2.8 + 1.7 * k, x1 + 2.8 - 1.7 * k, y + 20.0 + 1.7 * k, y + 21.7 + 1.7 * k, z0 - 2.8, z1 + 2.8,
             TURFS[k % 3], studs=True, material="grass")
    panel(b, h.x(x0), y + 8.4, 111.0, 4.0, 7.0, h.inward, WHITE, decal="trolls_door", d=0.3)
    for k in range(3):
        hbox(h, x0 - 4.4 + 1.3 * k, x0 - 3.1 + 1.3 * k, y, y + 1.5 * (k + 1) - 0.4, 109.0, 113.0, PLANK, wrap="trolls_plank")
    window(b, h.x(212.0), y + 17.4, z0 - 1.4, 3.0, 3.4, "z-")


# ============================================================= the high places
def _arm_things(b, h: Half) -> None:
    """What has grown, nested or been left on the sleeves in six hundred
    years: cover, mostly."""
    for sz in (-1, 1):
        for k, what in ((3, "ball"), (6, "patch"), (8, "nest"), (11, "ball2"), (14, "hut"), (17, "patch2"), (19, "ball3")):
            if (k + (sz > 0)) % 2 and what.startswith("patch"):
                continue
            x0, x1, zc, top, w = _fold(k)
            x, z = (x0 + x1) / 2.0, sz * (zc + (4.6 if k % 2 else -4.6))
            if what.startswith("ball"):
                # a ball of fluff, as big as a cow
                c = WOOL[h.team][k % 3]
                solid(h, x, z, top, 5.0, 3.4, 5.0, c, wrap="trolls_knit")
                solid(h, x, z, top + 3.4, 3.4, 1.4, 3.4, c, wrap="trolls_knit")
            elif what.startswith("patch"):
                rock(h, x, z, top, 0.9)
            elif what == "nest":
                for dx, dz, ww, dd in ((-3.0, 0.0, 1.4, 7.4), (3.0, 0.0, 1.4, 7.4), (0.0, -3.0, 4.6, 1.4), (0.0, 3.0, 4.6, 1.4)):
                    solid(h, x + dx, z + dz, top - 0.6, ww, 2.8, dd, "#8a6a3e", wrap="trolls_hair")
                solid(h, x, z, top - 0.6, 4.6, 1.0, 4.6, "#a8864e")
                for dx, dz in ((-0.9, 0.5), (0.8, 0.9), (0.1, -0.9)):
                    ornament(h, x + dx, z + dz, top + 0.4, 0.74, 1.2, 0.74, "#e8e4d0")
                b.rig("trolls_eagle", h.x(x), top + 2.0, z, seed=k + sz + h.sx * 2.0)
            else:
                # a lookout's box, striped like a guard's
                hbox(h, x - 2.4, x + 2.4, top - 0.4, top + 8.0, z - 2.6, z - 1.8, WHITE)
                hbox(h, x - 2.4, x + 2.4, top - 0.4, top + 8.0, z + 1.8, z + 2.6, FALU[h.team])
                hbox(h, x + 1.6, x + 2.4, top - 0.4, top + 8.0, z - 1.8, z + 1.8, WHITE)
                hbox(h, x - 3.0, x + 3.0, top + 8.0, top + 9.2, z - 3.2, z + 3.2, SHINGLE, wrap="trolls_shakes")
                ornament(h, x, z, top + 9.2, 0.7, 1.4, 0.7, GOLD)


def _shoulder(b, h: Half, sz: int) -> None:
    """A village on a shoulder: three houses, a well, washing, a tree, and
    the ear overhead to complain into."""
    y = SHOULDER
    north = sz > 0
    a, c = (sz * 76.0, sz * 90.0)
    z0, z1 = min(a, c), max(a, c)
    inner = "z-" if north else "z+"
    # the long house, open at two sides
    walls = ("#a8281e", "#e6c25a", WHITE) if north else ("#e6c25a", WHITE, "#a8281e")
    house(h, 286.0, 304.0, z0, z1, y, walls[0], 9.4, "x", doors=[(inner, 290.0, 297.0), ("in", z0 + 4.0, z0 + 10.0)],
          windows=[(inner, 300.6, 3.0)],
          chimney=(300.0, (z0 + z1) / 2.0), tiers=4, rise=1.6)
    f = y + 0.3
    solid(h, 301.0, sz * 87.0, f, 3.4, 3.4, 3.4, "#8d8a86", wrap="trolls_drystone")
    ornament(h, 299.2, sz * 87.0, f + 0.6, 0.3, 1.6, 2.0, "#ff8a2a", material="neon")
    solid(h, 292.0, sz * 84.0, f + 2.0, 5.6, 0.6, 2.6, PLANK)
    for dx in (-2.2, 2.2):
        solid(h, 292.0 + dx, sz * 84.0, f, 0.6, 2.0, 1.8, PLANK_DARK)
    solid(h, 291.0, sz * 88.0, f, 7.0, 1.6, 2.0, FALU[h.team], wrap="trolls_rosemal")
    hbox(h, 294.6, 296.4, f + 6.4, f + 8.0, sz * 82.0 - 0.9, sz * 82.0 + 0.9, LAMP, collide=False, material="neon")
    hbox(h, 295.3, 295.7, f + 8.0, f + 9.1, sz * 82.0 - 0.2, sz * 82.0 + 0.2, IRON, collide=False)
    # two little ones, shut up for the night
    for x0, x1, za, zb, wall, side, tall in ((292.0, 304.0, 48.0, 60.0, walls[1], "in", 8.0),
                                             (268.0, 279.0, 80.0, 91.0, walls[2], inner, 7.6))[:2 if north else 1]:
        za, zb = sorted((sz * za, sz * zb))
        mid = (za + zb) / 2.0
        hbox(h, x0, x1, y, y + tall, za, zb, wall, wrap="trolls_staves")
        for x in (x0, x1):
            for zz in (za, zb):
                solid(h, x, zz, y, 1.0, tall, 1.0, WHITE)
        hbox(h, x0 - 1.4, x1 + 1.4, y + tall, y + tall + 0.8, za - 1.4, zb + 1.4, TAR_LIGHT)
        for k in range(4):
            w = (zb - za) / 2.0 + 1.4 - 1.75 * k
            hbox(h, x0 - 1.4, x1 + 1.4, y + tall + 0.8 + 1.5 * k, y + tall + 2.3 + 1.5 * k, mid - w, mid + w, TURFS[k % 3],
                 studs=True, material="grass")
        hbox(h, x1 - 3.0, x1 - 1.0, y + tall + 2.0, y + tall + 9.6, mid - 1.0, mid + 1.0, "#8d8a86", wrap="trolls_drystone")
        SMOKES.append((h.x(x1 - 2.0), y + tall + 9.8, mid))
        if side == "in":
            panel(b, h.x(x0), y + 3.4, mid - 2.4, 3.4, 6.4, h.inward, WHITE, decal="trolls_door", d=0.24)
            window(b, h.x(x0), y + 4.4, mid + 2.6, 3.4, 3.4, h.inward)
        else:
            zz = za if side == "z-" else zb
            panel(b, h.x(x0 + 3.2), y + 3.4, zz, 3.4, 6.4, side, WHITE, decal="trolls_door", d=0.24)
            window(b, h.x(x0 + 8.0), y + 4.4, zz, 3.4, 3.4, side)
            window(b, h.x(x0), y + 4.4, mid, 3.4, 3.4, h.inward)
    # the square: a well, a rowan, a bench; the washing across it
    solid(h, 280.0, sz * 67.0, y, 5.0, 2.8, 5.0, "#a8a49c", wrap="trolls_drystone")
    ornament(h, 280.0, sz * 67.0, y + 2.4, 3.8, 0.5, 3.8, "#1c2c3c")
    for dx in (-2.0, 2.0):
        solid(h, 280.0 + dx, sz * 67.0, y + 2.8, 0.7, 5.6, 0.7, TAR)
    hbox(h, 277.0, 283.0, y + 8.4, y + 9.2, sz * 67.0 - 2.6, sz * 67.0 + 2.6, SHINGLE, wrap="trolls_shakes")
    hbox(h, 277.6, 282.4, y + 9.2, y + 10.0, sz * 67.0 - 1.2, sz * 67.0 + 1.2, SHINGLE, wrap="trolls_shakes")
    solid(h, 270.0, sz * 70.0, y, 1.6, 13.0, 1.6, "#6a4e34")
    for k, (dx, dz, yy, w, t) in enumerate(((0.0, 0.0, 7.0, 7.6, 3.4), (0.8, -0.6, 10.4, 5.4, 2.8), (-1.0, 0.8, 9.0, 5.0, 2.6))):
        ornament(h, 270.0 + dx, sz * 70.0 + dz, y + yy, w, t, w, LEAF[(k + 1) % 3])
    for k in range(5):
        ornament(h, 267.4 + 1.3 * k, sz * (68.4 + (k * 2 % 3)), y + 6.7 + (k % 2) * 2.0, 0.76, 0.76, 0.76, "#e8302a")
    hbox(h, 266.4, 273.6, y, y + 1.5, sz * 73.4, sz * 74.6, PLANK, wrap="trolls_plank")
    b.rig("trolls_washing", h.x(284.6), y + 7.6, sz * 61.0, q=[h.x(284.6), y + 7.6, sz * 76.0], seed=sz * 2.0 + h.sx, team=h.team)
    for zz in (61.0, 76.0):
        solid(h, 284.6, sz * zz, y, 0.7, 7.8, 0.7, TAR_LIGHT)
    lamp(h, 264.6, sz * 88.6 if not north else sz * 54.8, y, 8.0)
    lamp(h, 288.6, sz * 64.4, y, 8.0)
    fence(h, 262.0, sz * 38.0, 262.0, sz * 52.0, y)
    signpost(h, 266.6, sz * 57.4, y, [("UPPER SHOULDER" if north else "NETHER SHOULDER", 9.0),
                                      ("MIND THE EAR", 7.4)], "in", 8.0)
    b.rig("trolls_goats", h.x(290.0), y, sz * 70.0,
          points=[b.at(h.x(292.0), y + 16.6, sz * 83.0), b.at(h.x(272.0), y + (14.4 if north else 18.0), sz * (85.5 if north else 84.0)),
                  b.at(h.x(297.0), y + 13.3, sz * 51.0)], seed=sz * 5.0 + h.sx)
    # flowers in the moss
    for k in range(7):
        x = 265.0 + (k * 13 % 40)
        z = sz * (40.0 + (k * 17 % 14))
        if not (290.0 < x < 306.0 and 46.0 < abs(z) < 62.0):
            tuft(h, x, z, y, ("#ffffff", "#ffd23a", HEATHER)[k % 3], 4, k)
    if not north:
        _chimney(b, h)


def _chimney(b, h: Half) -> None:
    """The goats' chimney: a hole in the shoulder with ledges in it, down to
    a burrow that comes out over the pocket.  One way, unless you are a
    goat."""
    y = SHOULDER
    x0, x1, z0, z1 = 276.0, 288.0, -60.0, -48.0
    for xa, xb, za, zb in ((x0 - 1.4, x1 + 1.4, z0 - 1.4, z0), (x0 - 1.4, x0, z0, z1), (x1, x1 + 1.4, z0, z1)):
        hbox(h, xa, xb, y, y + 2.4, za, zb, "#8d8a86", wrap="trolls_drystone")
    for yy, xa, xb in ((86.0, 276.0, 281.4), (71.0, 283.2, 288.0)):
        hbox(h, xa, xb, yy - 1.4, yy, z0, z1, SCREE, studs=True)
    signpost(h, 291.0, -45.8, y, [("GOATS ONLY", 6.4)], "z+")
    # inside the pocket, his comb, stuck in the lining: something to land on
    hbox(h, 275.0, 291.0, 40.6, 42.0, -35.8, -27.0, "#c84a7a", studs=True)
    for k in range(9):
        solid(h, 275.8 + 1.8 * k, -25.0, 40.8, 0.9, 1.0, 4.0, "#c84a7a")
    hbox(h, 282.0, 286.0, 65.7, 66.0, -44.0, -40.0, IRON, collide=False)
    hbox(h, 283.0, 285.0, 65.0, 65.7, -43.0, -41.0, LAMP, material="neon", collide=False)


# ============================================================== the south side
def _beach(b, h: Half) -> None:
    """Sand, driftwood, an upturned boat, and a gate made of a whale's jaw."""
    for x, z, s in ((92.0, -92.0, 1.0), (88.0, -120.0, 0.9), (94.0, -134.0, 1.2), (87.0, -176.0, 1.3), (94.0, -181.0, 1.1)):
        rock(h, x, z, _ground(x, z), s, moss=False)
    for x, z, w, d in ((90.0, -84.0, 1.4, 7.0), (92.6, -128.0, 1.2, 6.0), (88.0, -142.0, 6.0, 1.3)):
        solid(h, x, z, 2.0, w, 1.3, d, "#c8b89a")
    # the jaw: two bones leaning together, in steps
    for sz in (-1, 1):
        for k, (dz, y0, y1) in enumerate(((5.4, 2.0, 7.0), (4.8, 7.0, 11.0), (3.6, 11.0, 14.0), (1.9, 14.0, 16.0))):
            hbox(h, 94.0, 95.8, y0, y1, -79.0 + sz * dz - 0.9, -79.0 + sz * dz + 0.9, "#f0ead8")
    hbox(h, 94.0, 95.8, 15.6, 16.8, -80.4, -77.6, "#f0ead8")
    # an upturned boat, and one that nobody has claimed
    hbox(h, 86.0, 91.0, 2.0, 3.6, -114.0, -102.0, FALU[h.team], wrap="trolls_plank")
    hbox(h, 87.2, 89.8, 3.6, 4.6, -112.6, -103.4, FALU[h.team], wrap="trolls_plank")
    boat(h, 78.0, -98.0, 0.0, "z", 13.0, "#2f6f8f")
    for x, z in ((91.0, -98.0), (93.0, -100.4), (90.4, -150.0)):
        solid(h, x, z, 2.0, 2.6, 1.8, 2.6, "#6a5a3a", wrap="trolls_net")
    lamp(h, 93.6, -86.4, 2.0, 8.0)
    signpost(h, 90.0, -72.6, 2.0, [("NOTHING IN THERE", 8.6)], "z+", 7.0)
    for k in range(6):
        ornament(h, 85.0 + (k * 5 % 11), -90.0 - 12.0 * k, 2.0, 0.76, 0.36, 0.76, ("#ff9a8a", "#ffffff", "#ffd8a8")[k % 3])


def _boat_cave(b, h: Half) -> None:
    """The smugglers' cave: a creek to row in on, ledges to unload on, and
    two ways out at the back that are not on any map."""
    x0, x1 = CAVE_X
    z0, z1 = CAVE_Z
    # ledges either side of the water, a landing across the back
    hbox(h, 100.0, x1, 0.0, 3.0, z0, z0 + 6.0, "#7a7486", studs=True)
    hbox(h, 100.0, x1, 0.0, 3.0, z1 - 6.0, z1, "#7a7486", studs=True)
    hbox(h, 126.0, x1, 0.0, 3.0, z0 + 6.0, z1 - 6.0, "#7a7486", studs=True)
    hbox(h, 123.0, 126.0, 0.0, 1.6, z0 + 6.0, z1 - 6.0, "#6e687a", studs=True)
    for z, w in ((z0, 1), (z1, -1)):
        hbox(h, 98.0, 100.0, 0.0, 1.6, min(z, z + w * 6.0), max(z, z + w * 6.0), "#6e687a", studs=True)
    boat(h, 112.0, -100.0, 0.2, "x", 14.0, "#2a2a34", trim="#4a4a58")
    # what came in last night
    for x, z, yy, s in ((104.0, -110.0, 3.0, 3.2), (107.6, -110.2, 3.0, 2.8), (105.4, -110.0, 6.2, 2.4), (136.0, -109.0, 3.0, 3.8),
                        (137.4, -91.0, 3.0, 3.0)):
        crate(h, x, z, yy, s)
    for x, z in ((112.0, -90.2), (115.4, -89.8), (134.0, -90.6), (118.0, -110.0)):
        barrel(h, x, z, 3.0, 0.9)
    barrel(h, 113.8, -90.0, 6.4, 0.85, "#9a683a")
    panel(b, h.x(128.0), 8.2, z0, 9.0, 3.4, "z+", TAR_LIGHT, decal=words("KEEP OUT  (NOT YOU, PER)", 9.0, 3.4), d=0.3)
    for x, z in ((108.0, -104.0), (122.0, -96.0), (134.0, -100.0)):
        hbox(h, x - 0.12, x + 0.12, 10.4, 12.0, z - 0.12, z + 0.12, IRON, collide=False)
        hbox(h, x - 0.8, x + 0.8, 8.6, 10.4, z - 0.8, z + 0.8, LAMP, collide=False, material="neon")
        hbox(h, x - 1.1, x + 1.1, 10.3, 10.7, z - 1.1, z + 1.1, IRON, collide=False)
    # drips of stone at the mouth, out of the way of anybody's head
    for x, z, t in ((97.4, -108.0, 2.4), (98.6, -103.0, 1.6), (97.2, -96.0, 2.2), (98.8, -91.0, 1.7)):
        ornament(h, x, z, 12.0 - t, 1.4, t, 1.4, ROCK[1])
    # up into the barrow
    hsteps_x(h, 140.0, 164.0, -104.0, -96.0, 3.0, MEADOW, "#8d8a96", fill=0.0)


def _meadow(b, h: Half) -> None:
    """The rune meadow: a ship drawn in standing stones, a barrow with a way
    down in it, and the midsummer bonfire nobody has dared to light."""
    y = MEADOW
    # the ship of stones, bow and stern the tallest
    cx, cz = 118.0, -126.0
    for k in range(7):
        u = k / 6.0 * 2.0 - 1.0
        x = cx + u * 17.0
        w = 7.4 * math.sqrt(max(0.0, 1.0 - u * u * 0.98)) + 0.0
        t = 4.2 + 5.2 * abs(u) ** 2.2
        for sz in ((-1, 1) if abs(u) < 0.95 else (1,)):
            yy = _ground(x, cz + sz * w)
            solid(h, x, cz + sz * w, yy, 2.4, t, 1.8, STONE[(k + sz) % 4], wrap="trolls_rock")
            ornament(h, x, cz + sz * w, yy + t, 1.8, 0.16, 1.4, MOSS)
    # the tall one that explains it
    solid(h, 104.0, -80.0, _ground(104.0, -80.0), 5.6, 12.0, 2.2, STONE[1], wrap="trolls_rock")
    panel(b, h.x(104.0), _ground(104.0, -80.0) + 6.6, -78.9, 5.4, 9.0, "z+", STONE[1], decal="trolls_rune1", d=0.1)
    panel(b, h.x(104.0), _ground(104.0, -80.0) + 6.6, -81.1, 5.4, 9.0, "z-", STONE[1], decal="trolls_rune2", d=0.1)
    for x, z, n, t in ((146.0, -78.0, 3, 6.4), (112.0, -141.0, 4, 6.0)):
        solid(h, x, z, _ground(x, z), 3.6, t, 1.6, STONE[n % 4], wrap="trolls_rock")
        panel(b, h.x(x), _ground(x, z) + t * 0.55, z + 0.8, 3.4, 4.6, "z+", STONE[n % 4], decal="trolls_rune%d" % n, d=0.1)
    # the barrow, over the stair: turf on turf on a stone room
    for z0, z1 in ((-112.0, -105.2), (-94.8, -88.0)):
        hbox(h, 142.0, 174.0, y, y + 4.6, z0, z1, TURFS[2], studs=True, material="grass")
        hbox(h, 144.0, 172.0, y + 4.6, y + 9.0, max(z0, -109.6), min(z1, -90.4), TURFS[0], studs=True, material="grass")
    for z0, z1 in ((-105.2, -104.0), (-96.0, -94.8)):
        hbox(h, 146.0, 170.6, y, y + 9.0, z0, z1, "#8d8a86", wrap="trolls_drystone")
    hbox(h, 142.0, 144.0, y, y + 4.6, -105.2, -94.8, TURFS[2], studs=True, material="grass")
    hbox(h, 144.0, 146.0, y, y + 9.0, -105.2, -94.8, "#8d8a86", wrap="trolls_drystone")
    hbox(h, 144.0, 170.6, y + 9.0, y + 11.4, -107.0, -93.0, TURFS[1], studs=True, material="grass")
    hbox(h, 148.0, 168.0, y + 11.4, y + 13.6, -104.6, -95.4, TURFS[3], studs=True, material="grass")
    for sz in (-1, 1):
        zz = -100.0 + sz * 4.7
        hbox(h, 172.4, 175.0, y, y + 9.0, zz - 0.8, zz + 0.8, STONE[0], wrap="trolls_rock")
        hbox(h, 170.6, 172.4, y, y + 9.0, -100.0 + sz * 4.0, -100.0 + sz * 5.2, STONE[1], wrap="trolls_rock")
    hbox(h, 170.6, 175.6, y + 9.0, y + 10.7, -106.4, -93.6, STONE[2], wrap="trolls_rock")
    pine(h, 158.0, -100.0, y + 13.6, 0.9)
    panel(b, h.x(158.0), y + 6.4, -104.0, 9.0, 2.6, "z+", "#8d8a86", decal="trolls_frieze", d=0.16)
    hbox(h, 164.6, 166.2, y + 6.6, y + 8.4, -100.8, -99.2, LAMP, collide=False, material="neon")
    hbox(h, 165.2, 165.6, y + 8.4, y + 9.0, -100.2, -99.8, IRON, collide=False)
    # the bonfire: crates, barrels and a chair, as high as a church
    fx, fz = 150.0, -132.0
    fy = _ground(fx, fz)
    for k, (w, t) in enumerate(((10.0, 3.6), (8.0, 3.6), (6.0, 3.4), (4.2, 3.2), (2.6, 3.0))):
        solid(h, fx, fz, fy + (0.0, 3.6, 7.2, 10.6, 13.8)[k], w, t, w, ("#a9793f", "#8a5a32", "#b8864a")[k % 3], wrap="trolls_plank")
    solid(h, fx, fz, fy + 16.8, 2.0, 0.5, 2.0, FALU["red"])
    solid(h, fx, fz - 0.8, fy + 17.3, 2.0, 2.4, 0.4, FALU["red"])
    signpost(h, 142.0, -122.0, _ground(142.0, -122.0), [("MIDSUMMER ONLY", 8.0), ("THIS MEANS YOU, ODD", 9.4)], "in", 7.4)
    # flowers, thick
    for k in range(18):
        x = 102.0 + (k * 23 % 60)
        z = -142.0 + (k * 31 % 70)
        if -114.0 < z < -86.0 and x > 138.0 or abs(z + 126.0) < 2.0:
            continue
        tuft(h, x, z, _ground(x, z), ("#ffffff", "#ffd23a", HEATHER, "#ff7a9a", "#6aa8ff")[k % 5], 5, k)
    for x, z, s in ((106.0, -98.0, 1.0), (134.0, -142.0, 1.1), (132.0, -80.0, 0.9)):
        rock(h, x, z, _ground(x, z), s)
    b.rig("trolls_butterflies", h.x(122.0), y, -110.0, n=9, r=26.0, seed=h.sx * 3.0)


def _wood(b, h: Half) -> None:
    """The birch wood: toadstools, a lost mitten somebody has moved into, and
    the shieling the team falls back to."""
    trees = ((170.0, -80.0, 1.1), (178.0, -88.0, 1.2), (186.0, -80.0, 1.0), (194.0, -92.0, 1.15), (184.0, -98.0, 1.25),
             (170.0, -122.0, 1.0), (168.0, -138.0, 1.1), (206.0, -106.0, 1.2), (214.0, -114.0, 1.0), (222.0, -102.0, 1.1),
             (226.0, -118.0, 1.2), (212.0, -128.0, 1.1), (222.0, -134.0, 1.0), (204.0, -138.0, 1.15), (230.0, -90.0, 1.05),
             (198.0, -76.0, 1.0), (162.0, -146.0, 0.95), (236.0, -108.0, 1.1))
    for x, z, s in trees:
        birch(h, x, z, _ground(x, z), s)
    for x, z, s in ((232.0, -128.0, 1.2), (240.0, -120.0, 1.3), (240.0, -100.0, 1.1), (230.0, -78.0, 0.9)):
        pine(h, x, z, _ground(x, z), s)
    # toadstools, the kind in books
    for x, z, s in ((174.0, -114.0, 1.0), (178.0, -117.0, 0.7), (208.0, -120.0, 1.2), (216.0, -104.0, 0.8), (192.0, -84.0, 0.9)):
        yy = _ground(x, z)
        solid(h, x, z, yy, 1.8 * s, 4.0 * s, 1.8 * s, "#f2ead8")
        solid(h, x, z, yy + 4.0 * s, 6.4 * s, 1.5 * s, 6.4 * s, "#e0302a")
        solid(h, x, z, yy + 5.5 * s, 4.4 * s, 1.2 * s, 4.4 * s, "#e0302a")
        for dx, dz, up in ((-2.2, -1.8, 5.5), (2.1, 2.3, 5.5), (0.2, -2.6, 5.5), (0.6, 0.5, 6.7), (-1.1, -0.9, 6.7)):
            ornament(h, x + dx * s, z + dz * s, yy + up * s, 0.8 * s, 0.24, 0.8 * s, "#ffffff")
    for x, z, w, d in ((200.0, -112.0, 9.0, 1.8), (216.0, -122.0, 1.8, 8.0), (174.0, -130.0, 7.0, 1.7)):
        yy = _ground(x, z)
        solid(h, x, z, yy, w, 1.8, d, BIRCH)
        ornament(h, x, z, yy + 1.8, w * 0.8, 0.16, d * 0.7, MOSS)
    for x, z, s in ((210.0, -84.0, 1.2), (226.0, -110.0, 1.3), (196.0, -130.0, 1.0)):
        rock(h, x, z, _ground(x, z), s)
    for k in range(10):
        x = 168.0 + (k * 19 % 62)
        z = -140.0 + (k * 27 % 62)
        tuft(h, x, z, _ground(x, z), (HEATHER, "#ffffff", "#6aa8ff")[k % 3], 4, k)
    _shieling(b, h)
    _mitten(b, h)


def _shieling(b, h: Half) -> None:
    x0, x1, z0, z1 = 180.0, 200.0, -126.0, -108.0
    y = 20.0
    house(h, x0, x1, z0, z1, y, "#7a5232", 9.4, "x", doors=[("in", -121.0, -113.0), ("z+", 186.0, 194.0), ("out", -121.0, -113.0)],
          windows=[("z-", 186.0, 3.0), ("z-", 194.0, 3.0)], tiers=4, rise=1.6, over=1.8, chimney=(183.4, -123.0))
    f = y + 0.3
    for i, (x, z) in enumerate(((186.0, -117.0), (191.0, -121.0), (191.0, -113.4), (195.6, -117.0))):
        b.outpost(h.team, h.x(x), f, z, h.yaw_in, size=4.6)
    solid(h, 183.0, -123.4, f, 3.0, 3.6, 3.0, "#8d8a86", wrap="trolls_drystone")
    ornament(h, 184.6, -123.4, f + 0.6, 0.3, 1.6, 1.8, "#ff8a2a", material="neon")
    for i in range(3):
        solid(h, 197.4, -124.0 + 0.0 * i, f + 1.6 * i, 3.0, 1.4, 2.4, ("#f0c850", "#c8803a", "#e8dcb8")[i], wrap="trolls_cheese")
    hbox(h, 189.4, 191.0, f + 6.2, f + 7.8, -117.8, -116.2, LAMP, collide=False, material="neon")
    hbox(h, 190.0, 190.4, f + 7.8, f + 9.1, -117.2, -116.8, IRON, collide=False)
    b.rig("trolls_goats", h.x(190.0), y, -117.0, points=[b.at(h.x(188.0), 36.6, -117.0)], seed=9.0 + h.sx)


def _mitten(b, h: Half) -> None:
    """A mitten, dropped in the quarrel, knitted for a hand like a barn: dry
    inside, and there is a hole in the thumb to leave by."""
    c = WOOL["blue" if h.team == "red" else "red"]
    x0, x1, z0, z1 = 203.0, 223.0, -100.0, -86.0
    y = _ground(214.0, -92.0)
    hbox(h, x0, x1, y, y + 0.4, z0, z1, c[1], wrap="trolls_knit")
    top = y + 10.0
    hbox(h, x0 + 3.0, x1, y + 0.4, top, z0, z0 + 1.6, c[0], wrap="trolls_star")
    for a, e in ((x0 + 3.0, 210.0), (218.0, x1)):                           # (the thumb's side)
        hbox(h, a, e, y + 0.4, top, z1 - 1.6, z1, c[0], wrap="trolls_knit")
    hbox(h, 210.0, 218.0, y + 9.0, top, z1 - 1.6, z1, c[0])
    hbox(h, x1 - 1.6, x1, y + 0.4, top, z0 + 1.6, z1 - 1.6, c[2], wrap="trolls_star")
    hbox(h, x0 + 3.0, x1, top, top + 1.4, z0, z1, c[1], studs=True, wrap="")
    hbox(h, x0 + 4.4, x1 - 1.4, top + 1.4, top + 2.6, z0 + 1.6, z1 - 1.6, c[0], wrap="trolls_star")
    # the cuff, folded back
    for sz, zz in ((-1, z0), (1, z1)):
        hbox(h, x0 - 1.0, x0 + 3.0, y + 0.4, top + 2.0, zz - 0.7 if sz < 0 else zz - 1.9, zz + 1.9 if sz < 0 else zz + 0.7, CREAM,
             wrap="trolls_ribs")
    hbox(h, x0 - 1.0, x0 + 3.0, top, top + 2.0, z0 + 1.9, z1 - 1.9, CREAM, wrap="trolls_ribs")
    # the thumb, stuck out to one side, open at the tip
    hbox(h, 208.6, 210.2, y, top - 0.4, z1, z1 + 7.0, c[2], wrap="trolls_knit")
    hbox(h, 217.8, 219.4, y, top - 0.4, z1, z1 + 7.0, c[2], wrap="trolls_knit")
    hbox(h, 208.6, 219.4, top - 0.4, top + 0.8, z1, z1 + 7.0, c[1], studs=True)
    # who lives here now
    solid(h, 220.0, -97.0, y + 0.4, 3.0, 1.4, 3.4, "#d8c050", wrap="trolls_barley")
    crate(h, 207.6, -96.6, y + 0.4, 2.6)
    hbox(h, 213.4, 214.8, top - 2.2, top - 0.6, -93.7, -92.3, LAMP, collide=False, material="neon")
    hbox(h, 213.9, 214.3, top - 0.6, top, -93.2, -92.8, IRON, collide=False)


def _gorge(b, h: Half) -> None:
    """The river in its gorge, the toll bridge over it, and the mill."""
    # boulders to hop by, and cover from the beach's end up
    for x, z, s in ((106.0, -160.0, 1.0), (120.0, -164.0, 1.1), (130.0, -156.0, 0.9), (170.0, -156.0, 1.0), (180.0, -165.0, 0.9),
                    (198.0, -156.0, 1.1), (216.0, -152.0, 1.0), (232.0, -168.0, 1.2), (226.0, -151.0, 0.8)):
        rock(h, x, z, _ground(x, z), s)
    # the toll bridge: an arch in blocks, humped in the middle
    y = 14.0
    for k in range(8):
        z = -168.0 + 2.0 * k
        rise = 1.0 + 1.0 * round(2.2 * math.sin((k + 0.5) / 8.0 * math.pi))
        under = y - 1.0 + (0.0, 1.0, 1.0, 2.0, 2.0, 1.0, 1.0, 0.0)[k]
        hbox(h, 146.0, 155.0, under, y + rise, z, z + 2.0, ("#a8a49c", "#9c9890")[k % 2], studs=True, wrap="")
        for x0, x1 in ((145.0, 146.0), (155.0, 156.0)):
            hbox(h, x0, x1, under, y + rise + 2.6, z, z + 2.0, "#b2aea4", wrap="trolls_drystone")
    signpost(h, 157.6, -149.4, 14.0, [("TOLL  1 GOAT", 7.4), ("NO CHANGE GIVEN", 8.4)], "z+", 7.6)
    b.rig("trolls_toll", h.x(150.5), 9.4, -160.0, side=h.sx,
          goats=[b.at(h.x(143.0), 14.0, -146.4), b.at(h.x(148.4), 14.0, -147.4), b.at(h.x(153.6), 14.0, -146.8)])
    # the mill on the far bank, its wheel in the river
    x0, x1, z0, z1 = 176.0, 200.0, -184.0, -173.0
    y = 18.0
    house(h, x0, x1, z0, z1, y, "#a8281e", 10.0, "x", doors=[("in", -181.4, -175.4), ("out", -181.4, -175.4)],
          windows=[("z+", 179.6, 3.6), ("z+", 196.4, 3.6)], tiers=4, rise=1.6, over=1.4, roof="shingle")
    f = y + 0.3
    h.cyl(188.0, f + 1.0, -176.4, 6.0, 2.0, 6.0, "#a4aab4")
    b.rig("trolls_mill", h.x(188.0), f + 2.0, -176.4, side=h.sx, w=6.0)
    for x, z in ((182.0, -174.9), (194.6, -174.9), (193.0, -182.0)):
        solid(h, x, z, f, 2.4, 2.4, 1.8, "#e8dcc0")
        solid(h, x, z, f + 2.4, 1.2, 0.7, 1.0, "#d8ccae")
    b.rig("trolls_wheel", h.x(183.0), 20.4, -169.8, side=h.sx, r=7.2)
    hbox(h, 182.4, 183.6, 19.8, 21.0, -173.0, -168.0, TAR)
    # the trough that feeds it
    for x in (194.0, 208.0, 222.0, 234.0):
        solid(h, x, -170.0, _ground(x, -170.0), 0.9, 29.0 - _ground(x, -170.0), 0.9, TAR_LIGHT)
    hbox(h, 186.0, 240.0, 29.0, 29.6, -171.4, -168.6, PLANK_DARK)
    for zz in (-171.4, -169.0):
        hbox(h, 186.0, 240.0, 29.6, 30.6, zz, zz + 0.4, PLANK_DARK)
    hbox(h, 186.0, 240.0, 29.6, 30.0, -171.0, -169.0, WATER, collide=False)
    b.rig("trolls_gorgefall", h.x(235.6), 18.0, -160.0, side=h.sx, w=16.0, top=66.0)
    for x, z, s in ((104.0, -176.0, 1.0), (116.0, -180.0, 1.1), (166.0, -178.0, 1.0), (206.0, -178.0, 1.1), (130.0, -176.0, 1.05)):
        (pine if int(x) % 4 else birch)(h, x, z, _ground(x, z), s)
    fence(h, 160.0, -145.0, 186.0, -145.0, 16.0)
    lamp(h, 172.0, -174.4, 18.0, 8.0)


# =============================================================== down below
def _market(b, h: Half, U: Under) -> None:
    """The troll market, where the sun cannot get at anybody: stalls on the
    terraces, lanterns, toadstools as big as trees, and a young one asleep
    in the middle of the floor."""
    y = UNDER
    hsteps_z(h, -60.0, -4.0, 30.0, 38.0, ISLET, UNDER, "#8a8496", fill=-30.0)
    # the stairwell's sides, from the lawn down to the roof of the market
    for x0, x1 in ((28.0, 30.0), (38.0, 40.0)):
        hbox(h, x0, x1, -30.0, ISLET, -60.0, -32.0, CAVE[1], wrap="trolls_cave")
        hbox(h, x0, x1, ROOF, ISLET, -32.0, -16.0, CAVE[1], wrap="trolls_cave")
        # below, the stair runs out into the room between low walls
        for k in range(7):
            z = -32.0 + 4.0 * k
            yy = ISLET - (z + 60.0) / 2.0 - 2.0
            hbox(h, x0 + (0.8 if x0 < 30 else 0.0), x1 - (0.0 if x0 < 30 else 0.8), -30.0, max(UNDER, yy) + 3.4, z, z + 4.0,
                 "#6a647e", wrap="trolls_drystone")
        bays(b, *h.xs(x0 + 0.4, x1 - 0.4), ISLET, ISLET + 2.8, -58.0, -34.0, OCHRE)
        hbox(h, x0 + 0.4, x1 - 0.4, ISLET, ISLET + 2.8, -24.0, -16.0, OCHRE, wrap="trolls_rosemal")
    hbox(h, 30.0, 38.0, ISLET - 1.2, ISLET, -33.0, -25.0, PLANK, wrap="trolls_plank")
    # a gatehouse over the top of the stair
    for x in (28.6, 39.4):
        for z in (-62.6, -58.7):
            solid(h, x, z, ISLET, 1.2, 11.0, 1.2, TAR)
    hbox(h, 26.4, 41.6, ISLET + 11.0, ISLET + 12.2, -65.0, -55.0, TAR_LIGHT)
    for k in range(4):
        hbox(h, 26.0 + 2.0 * k, 42.0 - 2.0 * k, ISLET + 12.2 + 1.6 * k, ISLET + 13.8 + 1.6 * k, -65.4, -54.6, SHINGLE,
             wrap="trolls_shakes")
    hbox(h, 27.8, 40.2, ISLET + 8.2, ISLET + 11.0, -63.4, -62.8, "#2a2438")
    panel(b, h.x(34.0), ISLET + 9.6, -63.4, 11.0, 2.6, "z-", "#2a2438", decal=words("TROLL MARKET", 11.0, 2.6, "#2a2438", "#7af0d8"))
    # stalls: (x, z, which way they face, awning, name)
    for k, (x, z, face, c, name) in enumerate(((12.0, 27.0, "z-", "#e8483a", "BUTTONS"), (30.0, 27.0, "z-", "#f2c23a", "SPOONS"),
                                               (46.0, 27.0, "z-", "#4ab8e8", "ODD SOCKS"), (66.0, 14.0, "in", "#a85ae8", "TEETH (MINE)"),
                                               (66.0, 0.0, "in", "#4ac878", "USED MOONLIGHT"), (54.0, -27.0, "z+", "#ff8ab8", "MOSS, FRESH"),
                                               (14.0, -28.0, "z+", "#ff9a3a", "GOAT SOUP (NO GOAT)"))):
        _stall(b, h, x, z, face, c, name, k)
    # toadstools that give the light
    for x, z, s, c in ((52.0, 14.0, 1.5, 0), (50.0, -10.0, 1.2, 1), (22.0, 20.4, 1.0, 2), (68.0, 27.0, 1.3, 3), (44.0, -22.0, 1.1, 0),
                       (24.0, -20.0, 1.0, 3), (64.0, -26.0, 1.0, 1)):
        yy = _floor(U, x, z)
        _glowcap(h, x, z, yy, s, GLOW[c], b)
    # lanterns across the roof
    for x in (10.0, 30.0, 50.0):
        b.rig("trolls_lanterns", h.x(x), -9.0, -19.0, q=[h.x(x), -9.0, 19.0], seed=x + h.sx, n=6)
    # stalactites, in blocks
    for k in range(14):
        x, z = 6.0 + (k * 17 % 64), -28.0 + (k * 23 % 56)
        t = 1.6 + (k * 5 % 4) * 0.8
        top = _ceiling(U, x, z)
        solid(h, x, z, top - t, 1.8, t, 1.8, CAVE[k % 3])
        solid(h, x, z, top - t * 1.6, 0.9, t * 0.6, 0.9, CAVE[(k + 1) % 3])
    # the cave's own walls get crystals
    for k, (x, z, face) in enumerate(((20.0, 32.0, "z-"), (38.0, 32.0, "z-"), (58.0, 32.0, "z-"), (72.0, 22.0, "in"), (72.0, 7.0, "in"),
                                      (12.0, -32.0, "z+"), (50.0, -32.0, "z+"), (64.0, -32.0, "z+"))):
        w = 12.0 if face != "in" else 9.0
        panel(b, h.x(x), y + 9.0, z, w, 11.0, h.inward if face == "in" else face, CAVE[k % 3], decal="trolls_cave", d=0.2)
    # crates of lost property; a rug of a square
    for x, z, s in ((60.0, -18.0, 3.6), (57.0, -21.0, 2.8), (46.0, 4.0, 3.2), (26.0, 14.0, 3.0)):
        crate(h, x, z, _floor(U, x, z), s, "#8a6a9a")
    barrel(h, 40.6, 12.0, _floor(U, 40.6, 12.0), 1.0, "#6a5a8a")
    barrel(h, 43.6, 14.0, _floor(U, 43.6, 14.0), 1.0, "#6a5a8a")


def _floor(U: Under, x: float, z: float) -> float:
    cell = U.open[int(x / CELL)][int((z - U.Z0) / CELL)]
    return UNDER if cell is None or cell[0] is None else cell[0]


def _ceiling(U: Under, x: float, z: float) -> float:
    cell = U.open[int(x / CELL)][int((z - U.Z0) / CELL)]
    return ROOF if cell is None else min(ROOF, cell[1])


def _stall(b, h: Half, x, z, face, c, name, k) -> None:
    """A stall: a counter, an awning, a keeper who is not quite a person."""
    y = _floor(UNDERS[0], x, z)
    along_z = face == "in"
    s = -1.0 if face in ("in", "z-") else 1.0                  # which way the front is

    def bx(u0, u1, y0, y1, v0, v1, col, **kw):
        """u across the front, v out toward the customer."""
        v0, v1 = sorted((s * v0, s * v1))
        if along_z:
            hbox(h, x + v0, x + v1, y + y0, y + y1, z + u0, z + u1, col, **kw)
        else:
            hbox(h, x + u0, x + u1, y + y0, y + y1, z + v0, z + v1, col, **kw)
    bx(-5.0, 5.0, 0.0, 3.0, 1.0, 3.0, "#7a5a8a", wrap="trolls_plank")
    bx(-5.2, 5.2, 3.0, 3.4, 0.8, 3.2, "#a07ab0")
    for u in (-5.0, 5.0):
        bx(u - 0.4, u + 0.4, 0.0, 9.6, 2.4, 3.2, TAR)
        bx(u - 0.4, u + 0.4, 0.0, 11.0, -3.0, -2.2, TAR)
    for y0, y1, v0, v1, solid_ in ((10.6, 11.2, -3.4, 0.4, True), (9.6, 10.6, 0.4, 4.2, True), (8.8, 9.6, 3.8, 4.24, False)):
        bx(-5.6, 5.6, y0, y1, v0, v1, c, collide=solid_, wrap="trolls_awning")       # the awning, in two steps
    f = {"in": h.inward, "z-": "z-", "z+": "z+"}[face]
    ox, oz = OUT[f]
    panel(b, h.x(x) + ox * 3.0, y + 1.5, z + oz * 3.0, 8.4, 2.0, f, "#f2ead2", decal=words(name, 8.4, 2.0), d=0.2)
    # what is for sale
    for i in range(5):
        u = -3.8 + 1.9 * i
        if k == 0:
            bx(u - 0.7, u + 0.7, 3.4, 3.8, 1.3, 2.7, (CREAM, "#e8483a", "#4ab8e8", GOLD, "#4ac878")[i], collide=False)
        elif k == 1:
            bx(u - 0.18, u + 0.18, 3.4, 5.4, 1.8, 2.1, "#c8ccd4", collide=False, material="metal")
            bx(u - 0.45, u + 0.45, 5.4, 6.5, 1.7, 2.2, "#c8ccd4", collide=False, material="metal")
        elif k == 2:
            bx(u - 0.5, u + 0.5, 6.6, 8.8, 3.4, 3.7, ("#d8402e", CREAM, "#2f8f5a", GOLD, "#2c62ac")[i], collide=False)
            bx(u - 0.5, u + 0.9, 5.9, 6.6, 3.4, 3.7, ("#d8402e", CREAM, "#2f8f5a", GOLD, "#2c62ac")[i], collide=False)
        elif k == 3:
            bx(u - 0.4, u + 0.4, 3.4, 4.3 + 0.2 * (i % 3), 1.6, 2.3, "#f4ecd0", collide=False)
        elif k == 4:
            bx(u - 0.5, u + 0.5, 3.4, 4.8, 1.5, 2.5, "#dfe8ff", material="neon")
            bx(u - 0.62, u + 0.62, 4.8, 5.1, 1.4, 2.6, IRON)
        elif k == 5:
            bx(u - 0.7, u + 0.7, 3.4, 4.1, 1.3, 2.7, (MOSS, "#6cc24a", "#3f8f3a")[i % 3])
        else:
            if i == 2:
                bx(u - 1.3, u + 1.3, 3.4, 5.2, 1.0, 3.0, IRON, material="metal")
                bx(u - 1.0, u + 1.0, 5.2, 5.4, 1.2, 2.8, "#c87a3a", collide=False)
            else:
                bx(u - 0.45, u + 0.45, 3.4, 4.0, 1.6, 2.4, CREAM)
    kx, kz = (x + s * -1.2, z) if along_z else (x, z + s * -1.2)
    yaw = {"in": h.yaw_in, "z-": math.pi, "z+": 0.0}[face]
    b.rig("trolls_keeper", h.x(kx), y, kz, yaw=yaw, seed=k * 1.7 + (0.4 if h.sx > 0 else 0.0), hat=k % 4)


UNDERS: List[Under] = []


def _glowcap(h: Half, x, z, y, s, c, b) -> None:
    """A toadstool the height of a house, lit from inside."""
    foot = max(6.0 * s, 5.6)
    solid(h, x, z, y, 1.8 * s, foot, 1.8 * s, "#e8e0f0")
    yy = y + foot
    for w, t in ((6.8, 1.2), (4.8, 1.0), (2.6, 0.7)):
        solid(h, x, z, yy, (w + 0.3) * s, 0.36 * s, (w + 0.3) * s, "#f4ecff")       # the gills
        solid(h, x, z, yy + 0.36 * s, w * s, t * s, w * s, c, material="neon")
        yy += (t + 0.36) * s


def _sleeper(b) -> None:
    """The young troll, out cold in the square since the night it happened:
    too deep down for the sun to have found.  Mind the feet."""
    y = UNDER - 2.0
    skin, skin2, wool, hair = "#7a9a7a", "#6a8a6c", "#8a4a9a", "#c84a2a"
    # the mattress, and a quilt over him
    box(b, -9.0, 9.0, y, y + 1.4, -8.0, 16.0, "#c8b8d8", wrap="trolls_ribs")
    box(b, -6.4, 6.4, y + 1.4, y + 6.0, -4.0, 8.0, wool, wrap="trolls_star")
    box(b, -5.2, 5.2, y + 6.0, y + 7.6, -2.0, 6.6, wool, wrap="trolls_star")
    for sx in (-1, 1):
        # legs under the quilt, and the soles of his feet: one sock
        xa, xb = sorted((sx * 0.8, sx * 5.0))
        box(b, xa, xb, y + 1.4, y + 4.4, -10.0, -4.0, wool, wrap="trolls_knit")
        box(b, xa, xb, y + 1.4, y + 7.0, -12.4, -10.0, CREAM, wrap="trolls_ribs")
        for i in range(4):
            tx = sx * (1.3 + 1.05 * i)
            box(b, tx - 0.48, tx + 0.48, y + 7.0, y + 8.4 - 0.2 * i, -12.2, -11.0, skin)
        # arms out on the covers
        xa, xb = sorted((sx * 6.4, sx * 9.0))
        box(b, xa, xb, y + 1.4, y + 4.2, -2.0, 8.6, skin2)
        xa, xb = sorted((sx * 6.2, sx * 9.4))
        box(b, xa, xb, y + 1.4, y + 4.6, -4.6, -2.0, skin)
        # an ear each side
        xa, xb = sorted((sx * 5.0, sx * 8.4))
        box(b, xa, xb, y + 2.8, y + 7.0, 11.4, 13.0, skin2)
    box(b, -8.0, 8.0, y + 1.4, y + 3.0, 8.6, 16.0, CREAM, wrap="trolls_ribs")                    # the pillow
    box(b, -5.0, 5.0, y + 3.0, y + 9.0, 8.6, 15.0, skin, wrap="")
    box(b, -4.0, 4.0, y + 9.0, y + 9.9, 9.4, 14.0, skin)
    box(b, -5.4, 5.4, y + 3.0, y + 10.4, 13.6, 16.0, hair, wrap="trolls_hair")
    box(b, -1.4, 1.4, y + 9.6, y + 12.2, 9.8, 12.6, "#a07a8a")                                    # the nose
    for sx in (-1, 1):
        xa, xb = sorted((sx * 1.8, sx * 3.8))
        box(b, xa, xb, y + 9.9, y + 10.2, 11.4, 12.4, skin2)                                      # eyes shut
    b.rig("trolls_snore", 0.0, y, 4.0)


def _grotto(b, h: Half, U: Under) -> None:
    """The worm's way, and the grotto it runs through: a pool, a village of
    very small people, toadstools by the armful."""
    y = UNDER
    hsteps_x(h, WORM_UP[0], WORM_UP[1], -31.0, -21.0, UNDER, LAP, "#8a8496", fill=-30.0)
    hsteps_z(h, -36.0, -84.0, 121.0, 131.0, UNDER, 2.0, "#8a8496", fill=-30.0)
    hbox(h, 121.0, 131.0, 0.0, 2.6, -88.0, -84.0, "#7a7486", studs=True)
    for sz in (-32.0, -21.0):
        hbox(h, WORM_UP[0], WORM_UP[1] - 0.1, -29.9, ROOF, sz, sz + 1.0, CAVE[2])
        hbox(h, 212.1, WORM_UP[1] - 0.1, ROOF, -0.1, sz, sz + 1.0, CAVE[2])
        hbox(h, 232.1, 248.0, -0.1, 11.9, sz + 0.05, sz + 0.95, CAVE[1], wrap="trolls_cave")
        hbox(h, 248.0, WORM_UP[1] - 0.1, -0.1, LAP - 0.1, sz + 0.05, sz + 0.95, CAVE[1], wrap="trolls_cave")
    for x0 in (120.0, 131.0):
        hbox(h, x0, x0 + 1.0, -29.9, ROOF, -83.9, -44.0, CAVE[2])
        hbox(h, x0, x0 + 1.0, ROOF, -0.1, -83.9, -48.0, CAVE[2])
    for x0, x1 in ((WORM_UP[0], 224.0), (224.0, 248.0)):
        for z, f in ((-31.0, "z+"), (-21.0, "z-")):
            panel(b, h.x((x0 + x1) / 2.0), -11.0 if x0 < 210 else -4.6, z, x1 - x0, 8.6, f, CAVE[2], decal="trolls_cave", d=0.14)
    for x in (216.0, 236.0):
        yy = UNDER + (x - WORM_UP[0]) / 2.0
        for z, f in ((-31.0, "z+"), (-21.0, "z-")):
            panel(b, h.x(x), yy + 7.0, z + (0.0 if x < 230 else (-0.05 if f == "z+" else 0.05)), 1.4, 2.0, f, LAMP, material="neon")
    # the grotto: a pool against the inner wall
    hbox(h, 106.0, 120.0, y, y + 0.7, -18.0, -16.6, "#7a7486")
    hbox(h, 104.0, 118.0, y, y + 0.36, -48.0, -36.0, "#38c8c0", collide=False, material="neon")
    for x, z, w, d in ((111.0, -35.6, 14.0, 1.2), (118.6, -42.0, 1.2, 12.0)):
        solid(h, x, z, y, w, 1.3, d, "#7a7486", studs=True)
    b.rig("trolls_pool", h.x(111.0), y + 0.4, -42.0, w=13.0, d=11.0, seed=h.sx)
    for x, z, s, c in ((108.0, -30.0, 1.3, 1), (146.0, -40.0, 1.5, 0), (138.0, -36.0, 1.0, 2), (148.0, -24.0 + 8.0, 0.9, 3), (112.0, -9.0, 0.8, 2)):
        _glowcap(h, x, z, _floor(U, x, z), s, GLOW[c], b)
    # the little people's town, on the shelf along the north side
    y2 = UNDER + 2.0
    for k in range(6):
        x = 118.0 + 5.0 * k
        z = -7.0 - (k % 2) * 3.4
        c = ("#e8483a", "#f2c23a", "#4ab8e8", "#f4f1e8", "#4ac878", "#ff8ab8")[k]
        solid(h, x, z, y2, 3.0, 2.4, 2.8, c, wrap="trolls_staves")
        for i in range(3):
            solid(h, x, z, y2 + 2.4 + 0.7 * i, 3.8 - 1.2 * i, 0.7, 3.6, ("#a8281e", "#c84a3a", "#a8281e")[i])
        panel(b, h.x(x - 0.7), y2 + 0.9, z - 1.4, 0.8, 1.7, "z-", TAR, d=0.1)
        panel(b, h.x(x + 0.7), y2 + 1.4, z - 1.4, 0.8, 0.8, "z-", GLASS, d=0.1, material="neon")
    b.rig("trolls_gnomes", h.x(130.0), y2, -12.6, n=7, len=26.0, seed=2.0 + h.sx)
    signpost(h, 144.0, -13.0, y2, [("LOWER LITTLE", 6.2), ("POP. 41 (AND A HALF)", 7.4)], "z-", 6.0)
    for k, (x, z, face) in enumerate(((112.0, -4.0, "z-"), (124.0, -4.0, "z-"), (136.0, -4.0, "z-"), (146.0, -4.0, "z-"),
                                      (110.0, -48.0, "z+"), (142.0, -48.0, "z+"), (104.0, -12.0, "out"), (152.0, -12.0, "in"),
                                      (152.0, -40.0, "in"), (104.0, -40.0, "out"))):
        f = {"in": h.inward, "out": h.outward}.get(face, face)
        panel(b, h.x(x), y + 8.4, z, 10.0, 10.0, f, CAVE[k % 3], decal="trolls_cave", d=0.2)
    for x, z in ((126.0, -26.0), (142.0, -30.0), (112.0, -24.0)):
        b.rig("trolls_drip", h.x(x), _ceiling(U, x, z), z, floor=y, seed=x + h.sx)


# ================================================================ the water
def _lawns(b, h: Half) -> None:
    """The islet round the hall: the law rock to the north, the spare end of
    the rope to the south, a sauna, boats, trees."""
    y = ISLET
    # the law rock: whoever stands on it has the floor
    if h.sx > 0:
        for k, (w, d) in enumerate(((13.0, 8.0), (9.6, 5.6), (6.4, 3.6))):
            box(b, -w, w, y + 1.7 * k, y + 1.7 * (k + 1), 52.0 - d, 52.0 + d, ROCK[k], studs=True, wrap="")
        box(b, -1.4, 1.4, y + 5.1, y + 9.0, 53.0, 54.6, STONE[0], wrap="trolls_rock")
        panel(b, 0.0, y + 7.0, 53.0, 2.6, 3.4, "z-", STONE[0], decal="trolls_rune3", d=0.1)
        panel(b, 0.0, y + 7.0, 54.6, 2.6, 3.4, "z+", STONE[0], decal="trolls_rune4", d=0.1)
        # the spare end of the rope, coiled down out of the way
        for k, w in enumerate((14.0, 10.6, 7.2)):
            yy = y + 2.6 * k
            for x0, x1, z0, z1 in ((-w, w, -w, -w + 3.6), (-w, w, w - 3.6, w), (-w, -w + 3.6, -w + 3.6, w - 3.6),
                                   (w - 3.6, w, -w + 3.6, w - 3.6)):
                box(b, x0, x1, yy, yy + 2.6, -47.0 + z0, -47.0 + z1, ROPE[k % 2], wrap="trolls_rope")
        box(b, -3.6, 3.6, y, y + 5.0, -50.6, -43.4, ROPE[1], wrap="trolls_rope")
    # stones in a ring round the law rock, one for each farm
    for x, z, t in ((19.0, 44.0, 4.6), (21.0, 54.0, 5.4), (15.0, 63.0, 4.2)):
        solid(h, x, z, _ground(x, z), 2.6, t, 1.8, STONE[int(t) % 4], wrap="trolls_rock")
    # the sauna, on the point, steaming
    house(h, 42.0, 54.0, 30.0, 41.0, _ground(48.0, 34.0), "#7a5232", 8.8, "x", doors=[("in", 32.6, 38.6), ("z+", 45.0, 51.0)],
          windows=[("z-", 48.0, 3.0)], tiers=3, rise=1.6, over=1.4, chimney=(51.0, 33.4))
    yy = _ground(48.0, 34.0) + 0.3
    solid(h, 51.0, 33.2, yy, 2.8, 2.6, 2.8, "#8d8a86", wrap="trolls_drystone")
    solid(h, 51.0, 33.2, yy + 2.6, 1.8, 0.5, 1.8, "#ff7a3a", material="neon")
    solid(h, 44.6, 39.0, yy, 3.0, 1.6, 1.8, PLANK, wrap="trolls_plank")
    b.rig("trolls_steam", h.x(51.0), yy + 3.2, 33.2, s=1.0)
    panel(b, h.x(42.0), yy + 7.0, 35.6, 7.0, 1.8, h.inward, WHITE, decal=words("SAUNA  (MIXED)", 7.0, 1.8), d=0.3)
    # trees and a few places to get behind
    for x, z, s in ((33.0, 52.0, 1.1), (56.0, 26.0, 0.9), (57.0, -26.0, 1.0), (50.0, -48.0, 1.1), (14.0, -30.4 - 34.0, 0.8),
                    (60.0, 46.0, 0.9)):
        birch(h, x, z, _ground(x, z), s)
    for x, z, s in ((30.0, 40.0, 1.0), (62.0, -14.0 - 30.0, 1.0), (22.0, -58.0, 0.9), (46.0, 56.0, 1.1), (60.0, 34.0, 0.9)):
        rock(h, x, z, _ground(x, z), s)
    for x, z in ((26.0, 34.0), (24.0, -34.0)):
        lamp(h, x, z, y, 9.0)
    signpost(h, 24.4, -40.0, y, [("MARKET  DOWN", 7.6), ("ROPE  UP", 5.8)], "z+", 7.4)
    crate(h, 48.0, -20.0, y, 3.6)
    crate(h, 51.4, -21.0, y, 2.8)
    barrel(h, 45.0, -21.0, y)
    solid(h, 56.0, -36.0, _ground(56.0, -36.0), 2.0, 2.4, 7.0, PLANK_DARK, wrap="trolls_plank")
    for k in range(12):
        x, z = 26.0 + (k * 11 % 36), (24.0 + (k * 13 % 34)) * (1 if k % 2 else -1)
        if 27.0 < x < 41.0 and z < 0 or 41.0 < x < 55.0 and 29.0 < z < 42.0 or _ground(x, z) < 4:
            continue
        tuft(h, x, z, _ground(x, z), ("#ffffff", "#ffd23a", HEATHER, "#ff7a9a")[k % 4], 5, k)
    boat(h, 66.0, -56.0, _ground(66.0, -56.0), "z", 13.0, "#e8b83a", trim="#2f6f8f")
    boat(h, 58.0, 74.0, 0.0, "x", 13.0, FALU[h.team])
    # things standing in the shallows: stakes, nets on them, stepping stones
    for z in (92.0, 98.0, 104.0, 110.0):
        solid(h, 60.0, z, 0.0, 0.7, 6.0, 0.7, TAR_LIGHT)
    for k in range(3):
        panel(b, h.x(60.0), 3.4, 95.0 + 6.0 * k, 5.2, 4.4, h.inward, "#5a7a5a", decal="trolls_net", d=0.16, collide=True)
    for x, z in ((8.0, -74.0), (4.0, -84.0), (9.0, -94.0), (30.0, 78.0), (40.0, -78.0), (52.0, -88.0), (60.0, -104.0),
                 (42.0, -112.0), (30.0, -126.0), (66.0, -122.0), (24.0, 128.0), (52.0, 118.0), (30.0, 158.0), (56.0, 184.0),
                 (20.0, 184.0), (72.0, -150.0), (44.0, -164.0), (16.0, -168.0)):
        rock(h, x, z, 0.0, 0.7 + 0.1 * (int(x) % 5), moss=int(x + z) % 3 == 0)


def _longship(b) -> None:
    """The longship, grounded since spring, with her new sail up: it is a
    sock.  Double-ended, so nobody could ever say which team she was for."""
    z0, L, w = 100.0, 34.0, 7.0
    dark, strake = "#5a3a24", "#7a4e2e"
    box(b, -L + 8.0, L - 8.0, 0.0, 1.2, z0 - w + 1.6, z0 + w - 1.6, dark)
    box(b, -L + 8.0, L - 8.0, 1.2, 2.8, z0 - w + 0.6, z0 + w - 0.6, "#8a6a48", wrap="trolls_plank")
    for sz in (-1, 1):
        for a, c in ((-L + 8.0, -5.0), (5.0, L - 8.0)):          # open amidships, for boarding
            z1, z2 = sorted((z0 + sz * (w - 0.8), z0 + sz * w))
            box(b, a, c, 0.6, 5.0, z1, z2, strake, wrap="trolls_plank")
            box(b, a, c, 5.0, 5.5, z1 - 0.1, z2 + 0.1, GOLD)
        z1, z2 = sorted((z0 + sz * (w + 0.2), z0 + sz * (w + 3.4)))
        box(b, -4.6, 4.6, 0.0, 1.7, z1, z2, PLANK, studs=True)
        for k in range(7):
            x = 8.4 + 2.5 * k
            for sx in (-1, 1):
                panel(b, sx * x, 4.0, z0 + sz * w, 2.3, 2.3, "z+" if sz > 0 else "z-", dark,
                      decal="trolls_shield_%s" % ("red" if (k + (sx > 0)) % 2 else "blue"), d=0.3)
    for sx in (-1, 1):
        # stem and stern, rising in steps to a dragon apiece
        for k, (a, c, y0, y1, ww) in enumerate(((L - 8.0, L - 4.0, 0.8, 6.0, 5.4), (L - 4.0, L - 1.0, 1.6, 8.0, 3.4),
                                                (L - 1.0, L + 1.4, 3.0, 11.0, 1.6), (L + 1.4, L + 3.0, 6.0, 14.0, 1.0))):
            xa, xb = sorted((sx * a, sx * c))
            box(b, xa, xb, y0, y1, z0 - ww, z0 + ww, strake if k < 2 else dark, wrap="trolls_plank" if k < 2 else "")
        _dragon(b, sx * (L + 2.0), 14.6, z0, "x+" if sx > 0 else "x-", 0.9)
        for x in (12.0, 18.0, 23.0):
            xa, xb = sorted((sx * (x - 0.6), sx * (x + 0.6)))
            box(b, xa, xb, 2.8, 4.2, z0 - w + 1.0, z0 - 1.6, dark)
            box(b, xa, xb, 2.8, 4.2, z0 + 1.6, z0 + w - 1.0, dark)
    box(b, -0.8, 0.8, 2.8, 36.0, z0 - 0.8, z0 + 0.8, "#8a6a48")
    box(b, -13.0, 13.0, 33.0, 34.2, z0 - 0.6, z0 + 0.6, "#8a6a48", collide=False)
    box(b, -1.6, 1.6, 2.8, 4.0, z0 - 1.6, z0 + 1.6, dark)
    b.rig("trolls_socksail", 0.0, 33.0, z0 + 0.9)


def _lantern(b) -> None:
    """The lantern on its skerry at the head of the fjord."""
    z0, y = -116.0, 4.0
    for k, (w, t) in enumerate(((5.4, 5.0), (4.6, 9.0), (3.8, 9.0))):
        yy = y + (0.0, 5.0, 14.0)[k]
        box(b, -w, w, yy, yy + t, z0 - w, z0 + w, (("#a8a49c", WHITE, "#c8402c"))[k], wrap="trolls_drystone" if k == 0 else "")
    box(b, -5.4, 5.4, y + 23.0, y + 24.0, z0 - 5.4, z0 + 5.4, TAR)
    for sx in (-1, 1):
        for sz in (-1, 1):
            box(b, sx * 3.2 - 0.3, sx * 3.2 + 0.3, y + 24.0, y + 29.0, z0 + sz * 3.2 - 0.3, z0 + sz * 3.2 + 0.3, TAR)
    box(b, -2.0, 2.0, y + 24.0, y + 28.4, z0 - 2.0, z0 + 2.0, "#ffe89a", material="neon", collide=False)
    for k in range(3):
        w = 4.6 - 1.5 * k
        box(b, -w, w, y + 29.0 + 1.3 * k, y + 30.3 + 1.3 * k, z0 - w, z0 + w, "#a8281e")
    box(b, -0.3, 0.3, y + 32.9, y + 36.0, z0 - 0.3, z0 + 0.3, GOLD, collide=False)
    for face, sz in (("z+", 1), ("z-", -1)):
        panel(b, 0.0, y + 3.6, z0 + sz * 5.4, 3.4, 6.6, face, WHITE, decal="trolls_door", d=0.2)
        panel(b, 0.0, y + 11.0, z0 + sz * 4.6, 2.6, 3.4, face, GLASS, decal="trolls_window", d=0.16, material="neon")
    b.rig("trolls_beam", 0.0, y + 26.2, z0)


def _herring_net(b, h: Half) -> None:
    """The net across the mouth of the fjord, shore to shore: whoever goes
    further than this is a herring."""
    z = 198.0
    posts = (0.0, 21.0, 42.0, 63.0, 83.2)
    for x in posts[1:]:
        solid(h, x, z, 0.0, 1.4, 15.0, 1.4, TAR_LIGHT)
    if h.sx > 0:
        box(b, -0.7, 0.7, 0.0, 15.0, z - 0.7, z + 0.7, TAR_LIGHT)
    for xa, xb in zip(posts, posts[1:]):
        for k in range(2):
            x0 = xa + 0.7 + (xb - xa - 1.4) * k / 2.0
            x1 = xa + 0.7 + (xb - xa - 1.4) * (k + 1) / 2.0
            b.box([h.x((x0 + x1) / 2.0), 7.2, z], [x1 - x0, 13.6, 0.3], "#6a8a6a", decal="trolls_net", alpha=-1.0)
            b.box([h.x((x0 + x1) / 2.0), 7.2, z - 0.4], [x1 - x0, 13.6, 0.1], "#6a8a6a", r=[0.0, math.pi, 0.0],
                  decal="trolls_net", alpha=-1.0, collide=False)
    for k in range(9):
        solid(h, 4.0 + 8.6 * k, z, 0.6, 2.2, 1.7, 2.2, ("#ff8a2a", "#f4f1e8")[k % 2])
    # nobody gets over it, or round the end of it, either
    hbox(h, 0.0, 90.0, 0.0, 200.0, z - 0.6, z + 0.6, "#ffffff", alpha=0.0)


def _water(b) -> None:
    """The fjord, up to the knee; and the sea beyond the net, which is not."""
    box(b, -104.0, 104.0, 0.9, TIDE, -190.0, 202.0, WATER, collide=False, material="glass", alpha=0.82)
    box(b, -900.0, 900.0, -8.0, TIDE - 0.1, 232.0, 790.0, "#2a82ae", collide=False)
    box(b, -76.0, 76.0, 0.2, TIDE - 0.05, 202.0, 232.0, "#2a82ae", collide=False, alpha=0.97)
    # the streams in the valley and the gorge, a sheet to each step
    for h in halves(b):
        for x0, x1, y in ((88.0, 104.0, 2.0), (104.0, 120.0, 4.0), (120.0, 136.0, 6.0), (136.0, 152.0, 8.0), (152.0, 164.0, 10.0),
                          (164.0, 204.0, 12.0)):
            hbox(h, x0, x1 + (0.3 if x1 < 200 else 0.0), y + 0.5, y + 1.0, -32.0, -24.0, WATER, collide=False, material="glass",
                 alpha=0.8)
        hbox(h, 204.0, 212.0, 12.5, 13.0, -36.0, -20.0, WATER, collide=False, material="glass", alpha=0.8)
        hbox(h, 212.0, 232.0, 12.5, 13.0, -40.0, -20.0, WATER, collide=False, material="glass", alpha=0.8)
        for x0, x1, y, z0, z1 in ((96.0, 112.0, 2.0, -172.0, -152.0), (112.0, 140.0, 6.0, -168.0, -152.0),
                                  (140.0, 164.0, 8.0, -168.0, -152.0), (164.0, 188.0, 12.0, -168.0, -152.0),
                                  (188.0, 212.0, 16.0, -168.0, -152.0), (212.0, 236.0, 18.0, -172.0, -148.0)):
            hbox(h, x0 + 0.05, x1 + 0.3, y + 0.5, y + 1.1, z0, z1, WATER, collide=False, material="glass", alpha=0.8)


# ============================================================ beyond the map
def _far(b, h: Half) -> None:
    """What stands round the fjord: the walls of it going out to sea, snow
    behind, and a light or two."""
    rng = random.Random(0xFA2)
    # the fjord's walls, north, falling back as they go
    for k in range(13):
        z = 250.0 + 42.0 * k
        near = 86.0 + 9.0 * k + rng.uniform(-6.0, 10.0)
        for j in range(4):
            w = rng.uniform(46.0, 74.0)
            x0 = near + 46.0 * j
            t = 46.0 + 34.0 * j + rng.uniform(-14.0, 22.0) - k * 1.6
            c = ROCK[(k + j) % 5]
            dz = 0.13 * (k * 4 + j)
            hbox(h, x0, x0 + w, -4.0 - 0.07 * (k * 4 + j), t, z - 17.8 - dz, z + 26.0 - dz, c, collide=False, wrap="trolls_rock")
            hbox(h, x0 - 0.2, x0 + w + 0.2, t, t + 2.4, z - 17.9 - dz, z + 26.1 - dz, "#f2f6fb" if t > 118 else TURFS[(k + j) % 5],
                 collide=False)
    # islands far out, a light on one of them
    for k, (x, z, w, t) in enumerate(((58.0, 420.0, 34.0, 12.0), (30.0, 560.0, 26.0, 9.0), (92.0, 640.0, 60.0, 22.0))):
        hbox(h, x - w / 2.0, x + w / 2.0, -4.0, t * 0.55, z - w * 0.4, z + w * 0.4, ROCK[k], collide=False, wrap="trolls_rock")
        hbox(h, x - w * 0.36, x + w * 0.36, t * 0.55, t, z - w * 0.28, z + w * 0.28, TURFS[k], collide=False)
    # behind the trolls and to the south: the high ground, in snow
    for k in range(9):
        z = -250.0 + 62.0 * k
        for j in range(3):
            x0 = 316.0 + 66.0 * j
            t = 96.0 + 30.0 * j + rng.uniform(-18.0, 26.0) + (26.0 if k in (0, 1, 7, 8) else 0.0)
            hbox(h, x0, x0 + 66.0, -7.0, t, z - 31.0, z + 31.0, ROCK[(k * 2 + j) % 5], collide=False, wrap="trolls_rock")
            hbox(h, x0, x0 + 66.0, t, t + 3.4, z - 31.0, z + 31.0, "#f2f6fb" if t > 112 else TURFS[(k + j) % 5], collide=False)
    for k in range(6):
        x0 = 0.0 + 60.0 * k
        for j in range(3):
            z1 = -232.0 - 56.0 * j
            t = 118.0 + 34.0 * j + rng.uniform(-16.0, 24.0)
            hbox(h, x0, x0 + 60.0, -6.0, t, z1 - 56.0, z1, ROCK[(k + j * 2) % 5], collide=False, wrap="trolls_rock")
            hbox(h, x0, x0 + 60.0, t, t + 3.6, z1 - 56.0, z1 + 0.2, "#f2f6fb", collide=False)


def _edges(b) -> None:
    """Air you cannot walk through, round the outside of everything."""
    for sx in (-1, 1):
        lo, hi = sorted((sx * 314.2, sx * 315.6))
        box(b, lo, hi, 100.0, 330.0, -231.6, 231.6, "#ffffff", alpha=0.0)
        lo, hi = sorted((sx * 76.0, sx * 314.2))
        box(b, lo, hi, 20.0, 330.0, 230.2, 231.6, "#ffffff", alpha=0.0)
    box(b, -314.2, 314.2, 60.0, 330.0, -231.6, -230.2, "#ffffff", alpha=0.0)


def _keep_off(b, h: Half, L: Land) -> None:
    """Nobody climbs the mountain, not even off a roof: air as solid as rock
    over the first row of it, all the way along."""
    keys = [[None] * NZ for _ in range(NX)]
    for i in range(NX):
        for j in range(NZ):
            if L.wild[i][j] and any(0 <= a < NX and 0 <= c < NZ and not L.wild[a][c] and L.h[a][c] > 0
                                    for a in (i - 1, i, i + 1) for c in (j - 1, j, j + 1)):
                keys[i][j] = "air"
    for i0, i1, j0, j1, _k in _glue(keys, None):
        low = min(L.h[i][j] for i in range(i0, i1) for j in range(j0, j1))
        hbox(h, i0 * CELL + 0.3, i1 * CELL - 0.3, low - 6.0, 330.0, ZMIN + j0 * CELL + 0.3, ZMIN + j1 * CELL - 0.3,
             "#ffffff", alpha=0.0)


def _slopes(b, h: Half, L: Land) -> None:
    """Spruce on the ledges of the mountain, where only goats could plant
    them."""
    seen = 0
    for i in range(20, NX - 2, 2):
        for j in range(2, NZ - 2, 2):
            if not L.wild[i][j] or L.top[i][j] != "turf" or L.h[i][j] > 104 or (i * 7 + j * 13) % 5 > 1:
                continue
            x, z, y = (i + 1) * CELL, ZMIN + (j + 1) * CELL, L.h[i][j]
            if any(L.h[a][c] > y for a in range(i - 1, min(NX, i + 4)) for c in range(j - 1, min(NZ, j + 4))):
                continue
            s = 1.0 + 0.12 * ((i * 3 + j) % 5)
            solid(h, x, z, y, 1.6 * s, 15.4 * s, 1.6 * s, "#5a4030")
            for k in range(3):
                w = (8.6 - 2.7 * k) * s
                ornament(h, x, z, y + (5.6 + 3.4 * k) * s, w, 3.4 * s, w, PINE[(k + i) % 3], wrap="trolls_needles")
            seen += 1
            if seen >= 44:
                return


def _sisters(b, h: Half) -> None:
    """The Seven Sisters, coming down off the ice at the head of the fjord."""
    for k, (x, w, top) in enumerate(((0.0, 7.0, 92.0), (20.0, 5.0, 88.0), (38.0, 6.0, 90.0), (58.0, 4.4, 84.0))):
        if k == 0 and h.sx < 0:
            continue
        b.rig("trolls_sister", h.x(x), top, -187.4, w=w, seed=k * 3.0 + (1.0 if h.sx > 0 else 0.0))


# ===================================================================== life
def _life(b: kit.RelayArea) -> None:
    """Everything that moves and is not part of a building: the eyes, the
    birds, the weather, the ferry, whatever that is out past the islands."""
    for h in halves(b):
        x0, y0, k = HEAD
        b.rig("trolls_eyes", h.x(x0 - EYE[0] * k), y0 + EYE[1] * k, 0.0, team=h.team, side=h.sx, gap=EYE[2] * k, s=k,
              brow_p=[h.x(x0 - 40.0 * k), y0 + 12.0 * k, 0.0])
        b.rig("trolls_eagles", h.x(262.0), 214.0, 40.0, n=2, r=74.0, seed=3.0 + h.sx)
        b.rig("trolls_puffins", h.x(104.0), 65.6, 0.0, points=[b.at(h.x(92.5), 65.2, 2.4), b.at(h.x(96.8), 65.2, -3.0),
              b.at(h.x(113.0), 65.2, 3.4), b.at(h.x(117.4), 65.2, -1.6), b.at(h.x(108.6), 63.8, 5.0), b.at(h.x(85.0), 64.7, 10.6)],
              seed=h.sx * 2.0)
        b.rig("trolls_gulls", h.x(76.0), 26.0, 120.0, n=7, r=44.0, seed=h.sx * 4.0)
        b.rig("trolls_mist", h.x(46.0), 2.0, 10.0, n=9, area=zone(b, h, 6.0, 84.0, -170.0, 190.0), seed=h.sx * 7.0)
        birches = [p for p in BIRCHES if p[0] * h.sx > 0]
        for i in range(0, len(birches), 14):
            run = birches[i:i + 14]
            cx, cz = sum(p[0] for p in run) / len(run), sum(p[2] for p in run) / len(run)
            b.rig("trolls_birches", cx, 20.0, cz, trees=[[round(p[0] + b.ox, 2), round(p[1], 2), round(p[2] + b.oz, 2), p[3], p[4]]
                                                          for p in run])
        for i, (x, y, z) in enumerate(p for p in SMOKES if p[0] * h.sx > 0):
            b.rig("trolls_smoke", x, y, z, seed=i * 2.3 + h.sx)
        b.rig("trolls_boatman", h.x(52.0), 0.0, 312.0, seed=h.sx * 3.0)
        b.rig("trolls_ribbon", h.x(1.0), 0.0, 0.0, side=h.sx)
    b.rig("trolls_tally", 0.0, 56.2, 28.0, side=1)
    b.rig("trolls_tally", 0.0, 56.2, -28.0, side=-1)
    b.rig("trolls_sparks", 0.0, 7.3, 0.0)
    b.rig("trolls_threads", 0.0, 17.0, 0.0)
    b.rig("trolls_fiddler", 9.0, ISLET + 1.9, 16.4, yaw=math.pi)
    b.rig("trolls_sleeper", -9.0, ISLET + 1.9, 16.4, yaw=math.pi)
    b.rig("trolls_vane", 0.0, 106.8, 0.0)
    b.rig("trolls_sun", 0.0, 60.0, 780.0)
    b.rig("trolls_aurora", 0.0, 190.0, -420.0)
    b.rig("trolls_ferry", 0.0, TIDE, 262.0, len=300.0)
    b.rig("trolls_serpent", 0.0, TIDE, 470.0, r=90.0)
    b.rig("trolls_nokk", 0.0, TIDE, -150.0)
    b.rig("trolls_clouds", 0.0, 150.0, 0.0)


def _landmarks(b: kit.RelayArea) -> None:
    b.landmark(0.0, 0.0, "the Hall of the Thing")
    b.landmark(0.0, 52.0, "the law rock")
    b.landmark(0.0, -47.0, "the coil")
    b.landmark(0.0, 100.0, "the longship")
    b.landmark(0.0, -116.0, "the lantern skerry")
    for x, z, name in ((76.0, 0.0, "the bridge"), (142.0, 10.0, "the button"), (186.0, 0.0, "the lychgate"),
                       (208.0, 0.0, "the church"), (272.0, 0.0, "the pocket"), (238.0, 0.0, "the belt"),
                       (192.0, 54.0, "the smithy knee"), (192.0, -54.0, "the cheese knee"), (110.0, 54.0, "the north boot"),
                       (110.0, -54.0, "the south boot"), (94.0, 120.0, "the quay"), (122.0, 160.0, "the cod racks"),
                       (196.0, 112.0, "the farm"), (189.0, 136.0, "the barn"), (270.0, 134.0, "the mountain road"),
                       (284.0, 70.0, "the upper shoulder"), (284.0, -70.0, "the nether shoulder"), (90.0, -100.0, "the beach"),
                       (118.0, -100.0, "the boat cave"), (118.0, -126.0, "the stone ship"), (158.0, -100.0, "the barrow"),
                       (190.0, -117.0, "the shieling"), (213.0, -92.0, "the mitten"), (150.0, -160.0, "the toll bridge"),
                       (188.0, -178.0, "the mill"), (272.0, 76.0, "the armpit baths"), (280.0, -82.0, "the moth stair"),
                       (176.0, -26.0, "the worm's way"), (58.0, 0.0, "the rope-mender's box")):
        for h in halves(b):
            b.landmark(h.x(x), z, name)


def _cameras(b: kit.RelayArea) -> None:
    b.camera(-6.0, 34.0, 196.0, 4.0, 62.0, 0.0)              # both of them, from the net
    b.camera(-64.0, 30.0, 44.0, -290.0, 116.0, -6.0)         # up at Skrubb
    b.camera(66.0, 26.0, -46.0, 290.0, 112.0, 6.0)           # up at Knurr
    b.camera(-246.0, 112.0, 60.0, 30.0, 30.0, -10.0)         # from the shoulder
    b.camera(14.0, 40.0, 22.0, -10.0, 22.0, -12.0)           # inside the hall
    b.camera(-290.0, 36.0, 26.0, -256.0, 20.0, -10.0)        # the pocket


# ====================================================== in and under the trolls
def _moth_stair(b, h: Half) -> None:
    """Inside the south side of the sweater, from the wood up to the nether
    shoulder: four flights back and forth, with the light coming in where
    the moths have been."""
    y0, y1 = 32.0, SHOULDER
    rise = (y1 - y0) / 4.0
    tread, c = "#b88a5a", WOOL[h.team]
    lanes = ((-82.0, -76.0), (-88.0, -82.0))
    hbox(h, 252.0, 256.0, 30.0, 31.0, -84.0, -76.0, tread, wrap="trolls_plank")
    for k in range(4):
        z0, z1 = lanes[k % 2]
        ya = y0 + rise * k
        near, far = (266.0, 294.0) if k % 2 == 0 else (294.0, 266.0)
        hsteps_x(h, near, far, z0, z1, ya, ya + rise, tread, thick=1.6, rise=1.1)
        ra, rb = (z1 - 0.3, z1) if k % 2 else (z0, z0 + 0.3)
        _rail(b, "x", h.x(near + (0.8 if far > near else -0.8)), h.x(far - (0.8 if far > near else -0.8)),
              ra, rb, ya, ya + rise, CREAM, n=7)
        if k < 3:
            a, e = (294.0, 300.0) if k % 2 == 0 else (260.0, 266.0)
            hbox(h, a, e, ya + rise - 1.6, ya + rise, -88.0, -76.0, tread, wrap="trolls_plank")
    hbox(h, 260.0, 266.0, y1 - 1.6, y1 - 0.02, -88.0, -80.0, tread, wrap="trolls_plank")
    # lined with knitting, a hole here and there darned with the wrong wool
    for m in range(5):
        yy = 38.4 + 12.8 * m
        for k in range(3):
            x = 266.7 + 13.3 * k
            for z, f in ((-88.0, "z+"), (-76.0, "z-")):
                if yy < 94.0:
                    panel(b, h.x(x), yy, z, 13.2, 12.7, f, c[(k + m) % 3] if (k + m) % 5 else CREAM, decal="trolls_knit")
        panel(b, h.x(300.0), yy, -82.0, 11.9, 12.7, h.inward, c[m % 3], decal="trolls_knit")
        if m in (1, 3):
            panel(b, h.x(272.0 + 6.0 * m), yy, -87.82, 6.0, 6.0, "z+", ("#e8a82e", "#2f8f5a")[m // 2], decal="trolls_spots")
    # lamps at the turns
    for far_end, yy in ((True, y0 + rise), (False, y0 + 2 * rise), (True, y0 + 3 * rise), (False, y0 + 5.0)):
        panel(b, h.x(300.0 if far_end else 260.0), yy + 7.4, -86.4 if far_end else -78.2, 1.6, 2.2, h.inward if far_end else h.outward,
              LAMP, material="neon")
    b.rig("trolls_moths", h.x(278.0), 62.0, -82.0, n=9, seed=h.sx * 2.0)
    # the head of it, among the houses: a porch against the rain
    for x in (258.6, 284.8):
        for z in (-89.2, -78.8):
            solid(h, x, z, y1, 1.0, 11.0, 1.0, TAR)
    # (the eaves are out of reach, even from the rails: nobody gets up to the beard)
    hbox(h, 257.0, 286.4, y1 + 11.0, y1 + 12.0, -90.8, -77.2, TAR_LIGHT)
    for k in range(4):
        hbox(h, 257.0, 286.4, y1 + 12.0 + 1.5 * k, y1 + 13.5 + 1.5 * k, -90.8 + 1.7 * k, -77.2 - 1.7 * k, TURFS[k % 3], studs=True,
             material="grass")
    for x0, x1, z0, z1 in ((259.4, 285.4, -89.4, -88.6), (266.0, 285.4, -79.6, -78.8), (284.4, 285.4, -88.6, -79.6)):
        bays(b, *h.xs(x0, x1), y1, y1 + 2.8, z0, z1, OCHRE)
    signpost(h, 250.0, -87.0, 28.0, [("MOTH STAIR", 6.4), ("PLEASE DO NOT PULL", 9.0), ("LOOSE THREADS", 7.0)], "in")


def _baths(b, h: Half) -> None:
    """The Armpit Baths: warm, damp, and much recommended for the back."""
    y = 32.0
    c = WOOL[h.team]
    for k in range(3):
        x = 261.3 + 10.7 * k
        for z, f in ((68.0, "z+"), (84.0, "z-")):
            panel(b, h.x(x), y + 9.0, z, 10.6, 17.8, f, ("#e8dcc0", "#8fb8b0")[k % 2], decal="trolls_staves")
    panel(b, h.x(288.0), y + 9.0, 76.0, 15.8, 17.8, h.inward, c[1], decal="trolls_star")
    boards(b, *h.xs(256.0, 268.0), 68.0, 84.0, y, y + 0.3, "#b89a78", size=8.0)
    # the pool, with a step all round it to sit on
    for x0, x1, z0, z1 in ((268.0, 288.0, 68.0, 70.4), (268.0, 288.0, 81.6, 84.0), (268.0, 270.4, 70.4, 81.6), (285.6, 288.0, 70.4, 81.6)):
        hbox(h, x0, x1, y, y + 2.0, z0, z1, "#8d8a86", studs=True, wrap="")
    hbox(h, 270.4, 285.6, y, y + 1.5, 70.4, 81.6, "#58c8c0", collide=False, material="glass", alpha=0.78)
    for k, (x, z) in enumerate(((274.0, 74.0), (282.0, 77.0), (277.0, 79.6))):
        b.rig("trolls_steam", h.x(x), y + 1.6, z, s=1.5)
    b.rig("trolls_bather", h.x(283.4), y + 0.2, 72.6, yaw=h.yaw_in)
    b.rig("trolls_bather", h.x(281.0), y + 0.2, 80.6, yaw=math.pi, seed=3.0)
    hbox(h, 257.6, 266.0, y + 0.3, y + 1.9, 82.0, 83.8, PLANK, wrap="trolls_plank")
    for k, t in enumerate(("#c8402c", "#f2ead8", "#2c62ac", "#f2c23a")):
        panel(b, h.x(258.8 + 2.2 * k), y + 7.0, 83.82, 1.6, 3.6, "z-", t, decal="trolls_ribs", d=0.16)
    barrel(h, 266.0, 69.8, y + 0.3, 1.0, "#9a683a")
    hbox(h, 261.4, 262.8, y + 15.2, y + 17.0, 75.3, 76.7, LAMP, collide=False, material="neon")
    hbox(h, 261.8, 262.4, y + 17.0, 50.0, 75.7, 76.3, IRON, collide=False)
    hbox(h, 254.6, 255.75, 46.0, 50.0, 70.0, 82.0, TAR_LIGHT)
    panel(b, h.x(254.6), 48.0, 76.0, 11.0, 3.4, h.inward, TAR_LIGHT, decal=words("ARMPIT BATHS  EST. 1382", 11.0, 3.4))
    for z in (69.6, 82.4):
        solid(h, 255.0, z, y, 1.0, 14.0, 1.0, TAR)


def _worm(b, h: Half) -> None:
    """Why it is called the worm's way: the lindworm's own bones, and the
    tunnel it died in.  You go in at the tail and out between the jaws."""
    y, bone, old = UNDER, "#f0e8d0", "#d8ccaa"
    top = ROOF - 4.0
    for x0, n, big in ((74.0, 5, 0.0), (162.0, 7, 1.0)):
        for k in range(n):
            x = x0 + 5.6 * k
            w = 1.0 + 0.5 * big
            for sz, za in ((-1, -32.0), (1, -20.0)):
                for lo, hi, a, e in ((0.0, 6.4, 0.1, 1.0), (6.4, 9.4, 0.5, 1.8), (9.4, 11.3, 1.2, 3.4)):
                    z0, z1 = sorted((za - sz * a, za - sz * e))
                    hbox(h, x, x + w, y + lo, y + hi, z0, z1, bone if k % 2 else old)
            hbox(h, x - 0.5, x + w + 0.5, top - 1.5, top, -27.6, -24.4, bone)
            hbox(h, x + w * 0.5 - 0.5, x + w * 0.5 + 0.5, top - 2.3, top - 1.5, -26.5, -25.5, old)
        hbox(h, x0 - 1.0, x0 + 5.6 * n - 2.0, top - 0.7, top, -26.6, -25.4, old, collide=False)
    # the skull, at the grotto's mouth
    for x0, x1, y0, y1, z0, z1, c in (
            (152.0, 160.0, 9.0, 12.0, -31.0, -21.0, bone), (150.0, 152.0, 8.4, 11.2, -30.0, -22.0, bone),
            (153.0, 159.0, 0.0, 9.0, -32.0, -30.4, bone), (153.0, 159.0, 0.0, 9.0, -21.6, -20.0, bone),
            (148.4, 153.0, 0.0, 1.0, -31.4, -30.2, old), (148.4, 153.0, 0.0, 1.0, -21.8, -20.6, old)):
        hbox(h, x0, x1, y + y0, y + y1, z0, z1, c)
    for k in range(4):
        z = -29.2 + 2.13 * k
        hbox(h, 150.2, 151.2, y + 6.6 + 0.5 * (k % 2), y + 8.4, z - 0.5, z + 0.5, "#fff8e4", collide=False)
    for sz in (-1, 1):
        z0, z1 = sorted((-26.0 + sz * 4.9, -26.0 + sz * 5.1))
        panel(b, h.x(152.0), y + 10.7, -26.0 + sz * 3.4, 2.0, 1.6, h.inward, GLOW[0], material="neon", d=0.16)
        hbox(h, 149.0, 150.0, y + 1.0, y + 2.6, -26.0 + sz * 5.2 - 0.5, -26.0 + sz * 5.2 + 0.5, "#fff8e4")
    panel(b, h.x(100.0), y + 7.0, -32.0, 8.0, 3.4, "z+", "#f2ead2", decal=words("MIND THE WORM", 8.0, 3.4), d=0.18)
    # cave lamps between the ribs, so nobody has to feel their way
    for x in (77.4, 88.6, 99.8, 165.6, 176.8, 188.0, 199.0):
        for z, f in ((-32.0, "z+"), (-20.0, "z-")):
            panel(b, h.x(x + 1.4), y + 7.6, z, 1.3, 2.0, f, GLOW[int(x) % 4], material="neon", d=0.16)


def _rope_box(b, h: Half) -> None:
    """The rope-mender's box, straddling the rope half way out: shelter for
    one, a spare coil, a kettle."""
    x0, x1 = 54.0, 62.0
    y = round(_rope_top(57.5), 2) + 0.1
    for x in (x0, x1 - 0.8):
        hbox(h, x, x + 0.8, y - 2.0, y + 9.6, 7.5, 8.3, TAR)
        hbox(h, x, x + 0.8, y - 2.0, y + 9.6, 0.6, 1.4, TAR)
    hbox(h, x0, x1, y - 0.1, y + 5.0, 8.3, 9.0, FALU[h.team], wrap="trolls_staves")
    hbox(h, x0, x0 + 0.8, y + 0.9, y + 5.0, 1.4, 7.4, FALU[h.team], wrap="trolls_staves")
    hbox(h, x0 - 1.0, x1 + 1.0, y + 9.6, y + 10.6, -0.4, 9.6, TAR_LIGHT)
    for k in range(3):
        hbox(h, x0 - 1.0, x1 + 1.0, y + 10.6 + 1.2 * k, y + 11.8 + 1.2 * k, 0.2 + 1.5 * k, 9.0 - 1.5 * k, TURFS[k], studs=True,
             material="grass")
    for k in range(3):
        solid(h, 59.6, 5.4, y + 1.2 * k, 3.6 - 0.7 * k, 1.2, 3.6 - 0.7 * k, ROPE[k % 2], wrap="trolls_rope")
    panel(b, h.x(x0), y + 3.2, 4.4, 5.4, 2.6, h.inward, WHITE, decal=words("IT WILL HOLD", 5.4, 2.6))
    hbox(h, 57.4, 58.6, y + 7.8, y + 9.4, 3.8, 5.0, LAMP, collide=False, material="neon")
    hbox(h, 57.8, 58.2, y + 9.3, y + 9.7, 4.2, 4.6, IRON, collide=False)


def _hoist(b, h: Half) -> None:
    """The goat lift: a beam out over the sweater from the upper shoulder,
    a basket, and a goat going home."""
    y = SHOULDER
    solid(h, 262.4, 44.0, 88.0, 1.6, 24.0, 1.6, TAR)
    solid(h, 271.0, 44.0, y, 1.6, 12.0, 1.6, TAR)
    hbox(h, 236.6, 273.0, y + 12.0, y + 13.2, 43.3, 44.7, TAR_LIGHT)
    hbox(h, 268.2, 270.0, y, y + 2.4, 42.6, 45.4, TAR_LIGHT, wrap="trolls_plank")
    b.rig("trolls_hoist", h.x(238.4), y + 12.0, 44.0, low=BELT, high=y - 2.0, seed=1.0 + h.sx)


FOLK = (
    # what they are at, where (x, y, z), which way ("in", "out", or a yaw on
    # the red half), and on which half (-1 red, 1 blue, 0 both)
    ("sweep", 90.0, QUAY, 102.0, "in", 0), ("sort", 103.2, QUAY, 73.6, "in", -1), ("net", 97.0, QUAY, 131.0, "out", 1),
    ("carry", 99.0, QUAY, 148.0, 0.0, -1), ("fork", 194.4, TUN + 0.3, 140.0, 0.0, 0), ("wave", 234.0, BELT, 31.0, "in", 0),
    ("dangle", 233.0, BELT, 36.0, "in", 1), ("dangle", 233.0, BELT, -34.0, "in", -1), ("dangle", 233.0, BELT, -37.6, "in", -1),
    ("hang", 286.6, SHOULDER, 69.4, "in", 0), ("talk", 273.0, SHOULDER, 61.6, -2.65, -1), ("talk", 274.6, SHOULDER, 58.6, 0.49, -1),
    ("knit", 270.0, SHOULDER, 74.2, math.pi, 1), ("lean", 263.8, SHOULDER, -44.0, "in", 0), ("ring", 183.0, 31.2, 30.6, 0.0, 0),
    ("pray", 199.3, LAP + 0.4, 5.2, "out", 0), ("doze", 194.1, LAP + 0.4, -5.2, "out", 1),
    ("wave", 6.4, 40.4, 33.9, 0.0, 0), ("mend", 67.5, None, 2.6, 0.0, 0),
    ("dance", 9.0, ISLET + 0.4, -21.0, 0.0, 1), ("dance", 9.0, ISLET + 0.4, -21.0, 0.0, 1),
)


def _people(b, h: Half) -> None:
    for k, (act, x, y, z, way, only) in enumerate(FOLK):
        if only and only != h.sx:
            continue
        yaw = {"in": h.yaw_in, "out": h.yaw_out}.get(way, way)
        if not isinstance(way, str) and h.sx > 0:
            yaw = -yaw                                       # the other half is a mirror
        if y is None:
            y = round(_rope_top(x), 2)                       # wherever the rope has sagged to
        extra = {"pair": k % 2} if act == "dance" else {"run": 9.0} if act == "carry" else {}
        b.rig("trolls_folk", h.x(x), y, z, yaw=yaw, act=act, seed=k * 1.3 + (0.5 if h.sx > 0 else 0.0), team=h.team, **extra)


# ==================================================================== build
def build(b: kit.RelayArea) -> None:
    b.relay("the Hall of the Thing", 64.0)
    b.intro = ["The Trolls' Quarrel -- two trolls, one rope, and the sun came up.",
               "Muster in the Hall of the Thing, under the knot. The flags are in the trolls' belly pockets: through the "
               "church in the lap, or in by the hole where a button was.",
               "Low: the market under the hall, and the worm's way on from it. High: up the hall's own stair, along the "
               "rope and up a sleeve to the village on the shoulder."]
    b.extra.update({"accent": "#ffb46a", "weather": "pollen"})
    holes = []
    for h in halves(b):
        holes += [h.r(STAIR_X[0], STAIR_X[1], STAIR_Z[0], -16.0), h.r(212.0, WORM_UP[1], *WORM_Z),
                  h.r(120.0, 132.0, -84.0, -48.0)]
    kit.ground(b, GROUND, soil="#6e6690", holes=holes, material="")
    land, under = _survey(), _hollow()
    del LANDS[:], UNDERS[:], BIRCHES[:], SMOKES[:]
    LANDS.append(land)
    UNDERS.append(under)
    for h in halves(b):
        _raise(b, h, land)
        _dig(b, h, under)
        _arms(b, h)
        _rope(b, h)
        _fists(b, h)
        _head(b, h)
        _beard(b, h)
        _yoke(b, h, land)
        _boots(b, h)
        _bridge(b, h)
        _landing(b, h)
        _under_knees(b, h)
        _churchyard(b, h)
        _church(b, h)
        _belt(b, h, land)
        _pocket(b, h)
        _arm_things(b, h)
        _shoulder(b, h, 1)
        _shoulder(b, h, -1)
        _harbour(b, h)
        _farm(b, h)
        _beach(b, h)
        _boat_cave(b, h)
        _meadow(b, h)
        _wood(b, h)
        _gorge(b, h)
        _market(b, h, under)
        _grotto(b, h, under)
        _lawns(b, h)
        _herring_net(b, h)
        _moth_stair(b, h)
        _baths(b, h)
        _worm(b, h)
        _rope_box(b, h)
        _hoist(b, h)
        _people(b, h)
        _far(b, h)
        _slopes(b, h, land)
        _keep_off(b, h, land)
        _sisters(b, h)
    _edges(b)
    _hall(b)
    _sleeper(b)
    _longship(b)
    _lantern(b)
    _water(b)
    _life(b)
    _landmarks(b)
    _cameras(b)
