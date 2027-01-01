"""The Attic Layout -- you are the size of a matchstick, up in Gran's attic on
a wet night: one warm bulb, rain on the skylight, and the model railway she
has been building for forty years.  The lines set out from the floorboards,
climb a patchwork quilt, tunnel through a papier-mache mountain (or the
grandchild's shoebox), cross on the turntable, and leave the layout again
over bridges of rulers for the bookshelf and the suitcase on the far side.

Layout (north is -z; the roof slopes down to north and south)::

    z -250  hat boxes   the eaves: the mouse's door   ===== the long shelf =====   the bookcase, the globe
            SKIRTING YARD (a)  Q  | MT PAPIER  tunnel | LITTLE GLUEHAM   | BOBBIN TOWN |=ruler=| THE BOOKSHELF ..
                               U  |  the farm         |  the station     | big wheel   |bridge |  OVERTURE HALT (b ends)
    z    0  chimney, clock     I  | the well, the pen | --- TURNTABLE ---| the well    | canyon| the dolls' tea party,
            the loft hatch     L  |  the greenhouse   |  the carousel    | card house  |       |  the dressmaker's dummy
            SEWING BOX (b)     T  | CRAYON COUNTRY    |  MIRROR LAKE     | GOODS YARD  |=ruler=| THE SUITCASE ..
                                  | shoebox tunnel    |  the salt light  | cork rocks  |bridge |  TINSEL TERMINUS (a ends)
    z +250  sewing machine     the dolls' house     gramophone   wireless                       the trunk, the Christmas box

Under the layout, between the boxes stored beneath it: the underboard, all
wires and lamps and transformer hum, and the mice's own small town.

The twist (``cat``, app/game/worlds/area_rules/rail_rivals/attic.py): Biscuit,
who is enormous, walks the aisles round the layout and the beam over it, and
every so often curls up on a warm patch of somebody's rail.  Shake the
treats tin beside her to call her off, or put a laser pen's red dot on the
*other* company's line and let her chase it there.
"""
from __future__ import annotations

import math
import random
from typing import Dict, List, Optional, Sequence, Tuple

from ..kit import (WARM, ArenaArea, building, carve, gable, plate, rect, room_walls, sign_decal, slab, strip_light,
                   wall_sign)
from . import common, rails
from .land import Land, densify, world_lane
from .newlines import blocked_by, lay_piece, levers_at, off_lines, smooth
from .rails import beside, fillet, mirror

Rect = Tuple[float, float, float, float]

HALF = (400.0, 250.0)
SKY = {"top": "#c09468", "horizon": "#3e2e28", "sun": [0.36, 0.84, 0.42], "clouds": 0.0, "tint": "#ffd8a0"}
AMBIENT = "#c0a080"
GROUND = "#b98a56"
FOG = 1150.0

# --------------------------------------------------------------- palette
PLANK = ("#c2925c", "#b98a56", "#cb9c66", "#ae7f4c", "#c49a68")
JOIST = "#8a6238"
BEAM = "#7a5432"
SARK = "#8e6844"
SKIRT = "#efe6d2"
PAPER_WALL = "#d8b48a"
BRICK = "#b05a40"
GRASS = "#62b545"
GRASS_DARK = "#4c9c3c"
GRASS_LIGHT = "#84c85a"
CRAYON_GRASS = "#7ad84a"
PLASTER = "#f4efe4"
NEWS = "#dcd6c6"
ROCK = "#8a9a78"
ROCK_DARK = "#6c7c60"
ROCK_LIGHT = "#a8b492"
SNOW = "#fbfaf6"
CORK = "#c89a62"
CORK_DARK = "#a87a46"
CARD = "#c8a070"
CARD_DARK = "#a88050"
FASCIA = "#2f6e4c"
RED = "#d8382c"
BLUE = "#2f74c0"
YELLOW = "#f6c832"
GREEN = "#3aa655"
TEAL = "#2a9a9a"
PINK = "#f08ab0"
PURPLE = "#8a62c8"
ORANGE = "#f08a32"
CREAM = "#f6ecd2"
INK = "#2a2420"
BRASS = "#d8a83c"
STEEL = "#9aa4ac"
IRON = "#4a4e54"
QUILT_COLOURS = ("#e4574a", "#f4a83c", "#f7d65a", "#5cb878", "#45a4cc", "#8c74cc", "#ec8cac", "#f6f0e0")
SPINES = ("#a8322e", "#2a5a8a", "#2e7a4e", "#d8a032", "#6a3a7a", "#d8d0ba", "#1e6a70", "#c8602a", "#3a3a5e", "#8a2a4a")

# ------------------------------------------------- the big pieces of the room
BOARD = rect(-185.0, 185.0, -150.0, 150.0)     # the baseboard the layout is built on
TOP = 16.0                                     # its top...
UNDER = 14.0                                   # ...and its underside, the underboard's ceiling
QUILT = rect(-300.0, -185.0, -200.0, 200.0)    # the quilt tossed over its west end
BOOKS = rect(235.0, 400.0, -250.0, -75.0)      # the bookshelf in the north-east
CASE = rect(235.0, 400.0, 75.0, 250.0)         # the suitcase and the trunk in the south-east
HATCH = rect(-352.0, -308.0, -24.0, 24.0)      # the loft hatch
EAVE_Y = 72.0                                  # where the roof meets the low walls
RIDGE_Y = 272.0
PITCH = math.atan2(RIDGE_Y - EAVE_Y, HALF[1])
BULB = (0.0, 146.0, 0.0)

# ----------------------------------------------------------------- lanes
WAY = [(-372.0, -150.0), (-286.0, -150.0), (-222.0, -112.0), (-95.0, -112.0), (-62.0, -50.0), (62.0, 50.0),
       (95.0, 112.0), (240.0, 112.0), (290.0, 150.0), (372.0, 150.0)]
PROFILE_X = [(-400.0, 0.0), (-300.0, 0.0), (-186.0, 17.0), (-110.0, 18.0), (-62.0, 19.0), (62.0, 19.0), (110.0, 20.0),
             (180.0, 22.0), (240.0, 22.0), (290.0, 25.0), (400.0, 25.0)]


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
END_Y = PROFILE_X[-1][1]
DEPOTS = (("a", 0.41, -1.0, "GLUEHAM HALT", 1, RED),
          ("a", 0.74, 1.0, "CORK QUAY", 2, ORANGE),
          ("b", 0.41, 1.0, "CRAYON HALT", 1, BLUE),
          ("b", 0.74, -1.0, "BOBBIN TOWN", 2, TEAL))
LEVER_SPOTS = {"a": ((0.235, 1.0), (0.60, -1.0)), "b": ((0.235, -1.0), (0.60, 1.0))}
COAL = ((-176.0, -58.0), (-176.0, 58.0), (100.0, -48.0), (100.0, 48.0), (318.0, -118.0), (318.0, 118.0))

# ------------------------------------------------------------ the twist's
# the warm patches: how far along either lane, and how much room she needs
NAPS = (125.0, 303.0, 561.0, 751.5)
NAP_R = 24.0
NAP_HIGH = 9.0                  # her back, curled up: she can be climbed over
AISLE_Z = 192.0                 # the middle of the aisles she walks, either side of the layout
AISLE_X = (-92.0, 166.0)        # and how far along them she goes
BEAM_X = -40.0                  # the tie beam she crosses by, over the turntable
BEAM_Y = 118.0
PENS = ((-160.0, 0.0), (160.0, 0.0), (268.0, 0.0))

# ------------------------------------------------------- places on the board
TURN_R = 31.0
MOUNT = rect(-185.0, -105.0, -150.0, -70.0)
BORE = rect(-185.0, -105.0, -121.0, -103.0)    # the tunnel through it...
HALL = rect(-170.0, -120.0, -141.0, -95.0)     # ...and the hollow it opens out into
CEIL = 33.0
LEDGE = 44.0
SHOEBOX = rect(-182.0, -106.0, 94.0, 130.0)
WELL_W = rect(-138.0, -112.0, -7.0, 7.0)
WELL_E = rect(112.0, 138.0, -7.0, 7.0)
MINE = rect(-168.0, -142.0, -140.0, -132.0)    # the stair down inside the mountain
SIGNALS = rect(-72.0, -46.0, -13.0, 13.0)
ROUND = rect(46.0, 78.0, -22.0, 22.0)
STATION = rect(-24.0, 24.0, -66.0, -48.0)
CAROUSEL = (0.0, 54.0)
LAKE = rect(-50.0, 50.0, 80.0, 138.0)
WHEEL = (150.0, -38.0)
CARDS = rect(116.0, 164.0, 24.0, 56.0)
CRANE_X = (111.0, 127.0)
CORKS = rect(134.0, 185.0, 124.0, 150.0)
DOLLS = rect(-184.0, -112.0, 208.0, 250.0)
SHELF = rect(-160.0, 235.0, -250.0, -222.0)
SHELF_Y = 45.0

KEEP: List[Rect] = []
BASES: Dict = {}
RIGS: Dict[str, list] = {}
LAND: Dict[str, Land] = {}


# ================================================================ small tools
def block(b, area: Rect, y0: float, y1: float, c: str, **kw):
    """A solid over ``area`` (x0, x1, z0, z1) from ``y0`` to ``y1``."""
    x0, x1, z0, z1 = area
    return b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0], [x1 - x0, y1 - y0, z1 - z0], c, **kw)


def lay(b, area: Rect, y: float, decal: str, c: str, turn: float = 0.0, thick: float = 0.08, **kw) -> None:
    """A thin picture lying face up on a floor at ``y``: its top is north
    (``turn`` 0), or turned about."""
    x0, x1, z0, z1 = area
    w, d = x1 - x0, z1 - z0
    if abs(math.sin(turn)) > 0.7:
        w, d = d, w
    b.box([(x0 + x1) / 2.0, y + thick / 2.0, (z0 + z1) / 2.0], [w, d, thick], c, r=[-math.pi / 2.0, turn, 0.0],
          collide=False, decal=decal, **kw)


FACE = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}


def poster(b, x: float, y: float, z: float, w: float, h: float, decal: str, facing: str, c: str = PLASTER,
           t: float = 0.24, **kw) -> None:
    """A picture flat on a wall: (x, y, z) is on the wall's face."""
    dx, dz = {"z+": (0, 1), "z-": (0, -1), "x+": (1, 0), "x-": (-1, 0)}[facing]
    kw.setdefault("collide", t > 0.24)               # (a board thick enough to lean on is solid)
    b.box([x + dx * t * 0.4, y, z + dz * t * 0.4], [w, h, t], c, r=[0.0, FACE[facing], 0.0], decal=decal, **kw)


def tone(c: str, k: float, cool: float = 0.0) -> str:
    n = int(c[1:], 16)
    ch = [(n >> 16) & 255, (n >> 8) & 255, n & 255]
    gain = (k - cool * 0.10, k - cool * 0.03, k + cool * 0.08)
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(round(v * g)))) for v, g in zip(ch, gain))


def lit(c: str, x: float, z: float) -> str:
    """``c`` as it looks at (x, z): warm and bright under the bulb, dimmer and
    a little blue toward the corners of the attic."""
    d = math.hypot(x * 0.86, z * 1.05)
    k = smooth((d - 70.0) / 330.0)
    k = round(k * 5.0) / 5.0
    return c if k <= 0.0 else tone(c, 1.05 - 0.30 * k, k)


def cells(nx: int, nz: int, key) -> List[Tuple[int, int, int, int, object]]:
    """Greedy-merge a grid of equal keys into rectangles (i0, i1, j0, j1, key);
    a None key is left empty."""
    done = [[False] * nx for _ in range(nz)]
    out = []
    for j in range(nz):
        for i in range(nx):
            if done[j][i]:
                continue
            k = key(i, j)
            if k is None:
                done[j][i] = True
                continue
            i1 = i
            while i1 + 1 < nx and not done[j][i1 + 1] and key(i1 + 1, j) == k:
                i1 += 1
            j1 = j
            while j1 + 1 < nz and all(not done[j1 + 1][q] and key(q, j1 + 1) == k for q in range(i, i1 + 1)):
                j1 += 1
            for jj in range(j, j1 + 1):
                for ii in range(i, i1 + 1):
                    done[jj][ii] = True
            out.append((i, i1, j, j1, k))
    return out


class Relief(Land):
    """Ground that stands on something other than the floor (the baseboard, a
    box), and may have a second layer over a hollow: ``roof[(i, j)]`` is
    (ceiling, top) over a cell that is a tunnel's or a room's."""

    def __init__(self, area: Rect, bottom: float, cell: float = 5.0, step: float = 1.0):
        super().__init__(area, cell=cell, step=step)
        self.bottom = bottom
        self.roof: Dict[Tuple[int, int], Tuple[float, float]] = {}
        self.roof_paint: Dict[Tuple[int, int], str] = {}

    def pin_cells(self, area: Rect, fn) -> None:
        for i, j, x, z in self.cells(area):
            y = fn(x, z)
            if y is not None:
                self.pin[j][i] = y

    def raise_up(self, b: ArenaArea, default: str, studs: bool = True) -> None:
        def base(i, j):
            top = self.top(i, j)
            if self.hole[j][i] or top <= self.bottom + 0.05:
                return None
            return (round(top, 3), self.paint[j][i] or default)

        def over(i, j):
            r = self.roof.get((i, j))
            return None if r is None else (r[0], round(r[1], 3), self.roof_paint.get((i, j)) or default)
        for i0, i1, j0, j1, (top, colour) in cells(self.nx, self.nz, base):
            block(b, self.span(i0, i1, j0, j1), self.bottom, top, colour, studs=studs)
        if self.roof:
            for i0, i1, j0, j1, (ceil, top, colour) in cells(self.nx, self.nz, over):
                block(b, self.span(i0, i1, j0, j1), ceil, top, colour, studs=studs)

    def span(self, i0, i1, j0, j1) -> Rect:
        c = self.cell
        return (self.x0 + i0 * c, self.x0 + (i1 + 1) * c, self.z0 + j0 * c, self.z0 + (j1 + 1) * c)


def _keep(area: Rect) -> None:
    KEEP.append(area)


def _blocked(x: float, z: float, pad: float = 2.0) -> bool:
    return blocked_by(KEEP, x, z, pad)


def _nap_spots() -> List[Tuple[float, float, float]]:
    """(x, z, height) of every warm patch, lane a's then lane b's."""
    out = []
    for path in LANES:
        for d in NAPS:
            x, z, _yaw = rails.at(path, d)
            out.append((x, z, _profile(x)))
    return out


def _off_track(x: float, z: float, r: float = 1.0, margin: float = 9.0) -> bool:
    if not off_lines(LANES, x, z, r, margin):
        return False
    return all(math.hypot(x - nx, z - nz) > NAP_R + r for nx, nz, _y in _nap_spots())


# ======================================================================= build
def build(b: ArenaArea) -> None:
    rng = random.Random(0xA771C)
    del KEEP[:]
    BASES.clear()
    RIGS.clear()
    LAND.clear()
    LAND.update(quilt=_quilt_land(), board=_board_land(), books=_books_land(), case=_case_land())
    b.extra.update({
        "accent": "#ffb84a", "twist": "cat",
        "lanes": {"a": world_lane(b, LANE_A, YS), "b": world_lane(b, LANE_B, YS)},
        "names": {"a": "the Papier Line", "b": "the Crayon Line"},
        "drown_y": -22.0, "drown_what": "the loft hatch",
    })
    _floor(b, rng)
    _walls(b, rng)
    _wallpaper(b)
    _roof(b)
    _rafters(b)
    _landing(b)
    LAND["quilt"].raise_up(b, QUILT_COLOURS[0])
    LAND["board"].raise_up(b, GRASS)
    LAND["books"].raise_up(b, "#efe6cc")
    LAND["case"].raise_up(b, "#c8a070")
    _baseboard(b)
    _tracks(b)
    _yards(b, rng)
    _depots(b)
    _termini(b)
    levers_at(b, _Ground, LANE_OF, LEVER_SPOTS, KEEP)
    for x, z in COAL:
        _coal(b, x, z)
    _pens(b)
    _warm_patches(b)
    _cat_data(b)
    _pillow_fort(b)
    _quilt_bits(b, rng)
    _mountain(b, rng)
    _shoebox(b, rng)
    _farm(b, rng)
    _wells(b)
    _turntable(b)
    _signal_box(b)
    _roundhouse(b)
    _station(b)
    _village(b, rng)
    _bobbin_town(b, rng)
    _big_wheel(b)
    _card_house(b)
    _goods_yard(b, rng)
    _lake(b, rng)
    _bridges(b)
    _bookshelf(b, rng)
    _suitcase(b, rng)
    _tea_party(b, rng)
    _canyon(b, rng)
    _long_shelf(b, rng)
    _north_eaves(b, rng)
    _south_eaves(b, rng)
    _dolls_house(b)
    _west_end(b, rng)
    _underboard(b, rng)
    _green_things(b, rng)
    _rigs(b)
    for x, z, name in ((-350, -150, "Skirting Yard"), (-350, 150, "Sewing Box Sidings"), (-330, 0, "the loft hatch"),
                       (-248, 0, "the pillow fort"), (-245, -70, "the quilt"), (-145, -112, "Mount Papier"),
                       (-145, 112, "the shoebox tunnel"), (-125, 0, "the farm"), (-59, 0, "Gran's control"),
                       (0, 0, "the turntable"), (62, 0, "the roundhouse"), (0, -57, "Glueham Central"),
                       (0, -100, "Little Glueham"), (150, -122, "Bobbin Town"), (WHEEL[0], WHEEL[1], "the big wheel"),
                       (140, 40, "the house of cards"), (150, 130, "the goods yard"), (0, 108, "Mirror Lake"),
                       (CAROUSEL[0], CAROUSEL[1], "the tin carousel"), (210, -112, "the north ruler bridge"),
                       (210, 112, "the south ruler bridge"), (270, -110, "the bookshelf"), (270, 110, "the suitcase"),
                       (345, 150, "Tinsel Terminus"), (345, -150, "Overture Halt"), (310, 0, "the tea party"),
                       (355, 105, "the trunk"), (40, -236, "the long shelf"), (-70, -240, "the mouse's door"),
                       (-148, 229, "the dolls' house"), (0, -192, "the north aisle"), (0, 192, "the south aisle"),
                       (0, 36, "the underboard")):
        b.landmark(float(x), float(z), name)
    b.camera(-250.0, 44.0, 40.0, 0.0, 24.0, -20.0)
    b.camera(88.0, 50.0, 86.0, -30.0, 18.0, -30.0)
    b.camera(218.0, 60.0, -20.0, 330.0, 24.0, -150.0)
    b.camera(-30.0, 7.0, 60.0, 30.0, 6.0, -20.0)


class _Ground:
    """What stands under a spot: the quilt, the layout, the bookshelf, the
    suitcase or the floorboards."""

    @staticmethod
    def height(x: float, z: float) -> float:
        for land in LAND.values():
            if land.x0 <= x < land.x1 and land.z0 <= z < land.z1:
                h = land.height(x, z)
                if h > 0.0:
                    return h
        return 0.0


def _ground(x: float, z: float) -> float:
    return _Ground.height(x, z)


# ==================================================================== the room
def _floor(b: ArenaArea, rng: random.Random) -> None:
    """The floorboards: long planks east to west, a crack between each and
    the next, over the dark of the joists; none where the hatch is, and none
    under what covers them."""
    hx, hz, m = b.half_x, b.half_z, b.margin
    plate(b, carve(rect(-hx - m, hx + m, -hz - m, hz + m), [HATCH]), -0.4, 5.6, "#3a2a1c")
    hidden = [rect(-296.0, -189.0, -196.0, 196.0), rect(239.0, 400.0, -250.0, -79.0), rect(239.0, 400.0, 79.0, 250.0)]
    z = -hz
    row = 0
    while z < hz - 1.0:
        x = -hx - rng.uniform(0.0, 60.0)
        while x < hx:
            x1 = x + rng.uniform(74.0, 128.0)
            piece = rect(max(-hx, x) + 0.12, min(hx, x1) - 0.12, z + 0.14, z + 20.0 - 0.14)
            if piece[1] - piece[0] > 1.0:
                for r in carve(piece, [HATCH] + hidden):
                    cx, cz = (r[0] + r[1]) / 2.0, (r[2] + r[3]) / 2.0
                    block(b, r, -0.4, 0.0, lit(PLANK[(row * 3 + int(x1)) % len(PLANK)], cx, cz), studs=True)
            x = x1
        z += 20.0
        row += 1


def _wallpaper(b: ArenaArea) -> None:
    """What is left of the nursery paper, along the low walls over the
    shelves: strips of it, peeling, a strip gone here and there."""
    hz = b.half_z
    for s in (-1.0, 1.0):
        for k in range(24):
            x = -150.0 + k * 22.0
            if (k * 7 + (3 if s > 0 else 0)) % 9 == 0 or x > (398.0 if s > 0 else 232.0) or (s < 0 and x < -140.0):
                continue
            if s > 0 and x > 232.0:
                continue
            lo = 46.0 + (k * 5) % 7 * 0.7
            poster(b, x, (lo + 69.4) / 2.0, s * hz, 21.6, 69.4 - lo, "attic_paper", "z+" if s < 0 else "z-", lit("#e8c8a0", x, s * hz), t=0.12)


def _walls(b: ArenaArea, rng: random.Random) -> None:
    """The low walls under the eaves, papered long ago, their skirting boards
    -- the mouse's front door in the northern one -- and the two gable ends."""
    hx, hz, m = b.half_x, b.half_z, b.margin
    door = rect(-90.0, -50.0, -hz - m, -hz)            # the mouse's parlour, in the wall itself
    n = 16
    for k in range(n):
        x0, x1 = -hx - m + k * (2 * (hx + m)) / n, -hx - m + (k + 1) * (2 * (hx + m)) / n
        for s in (-1.0, 1.0):
            c = lit(PAPER_WALL if k % 2 else "#d0aa80", (x0 + x1) / 2.0, s * hz)
            zz = rect(x0, x1, s * hz, s * (hz + m))
            for r in (carve(zz, [door]) if s < 0 else [zz]):
                block(b, r, 0.0, EAVE_Y, c)
    block(b, rect(door[0], door[1], -hz - m, -hz), 11.0, EAVE_Y, lit("#d0aa80", -70.0, -hz))
    # the skirting, in lengths, a moulding along its top
    gap = (-75.0, -65.0)
    for s in (-1.0, 1.0):
        lengths = [(-hx, gap[0]), (gap[1], BOOKS[0])] if s < 0 else [(-hx, CASE[0])]
        for x0, x1 in lengths:
            k = x0
            while k < x1 - 0.5:
                k1 = min(x1, k + 100.0)
                mid = (k + k1) / 2.0
                block(b, rect(k, k1, s * (hz - 2.0), s * hz), 0.0, 13.0, lit(SKIRT, mid, s * hz))
                block(b, rect(k, k1, s * (hz - 1.2), s * hz), 13.0, 15.0, lit("#e2d6bc", mid, s * hz))
                k = k1
    block(b, rect(gap[0], gap[1], -hz, -hz + 2.0), 9.0, 13.0, lit(SKIRT, -70.0, -hz))
    block(b, rect(gap[0], gap[1], -hz, -hz + 1.2), 13.0, 15.0, lit("#e2d6bc", -70.0, -hz))
    # the gables, boarded: broad planks up to the ridge
    for s in (-1.0, 1.0):
        for k in range(14):
            z0 = -hz + k * (2 * hz) / 14.0
            z1 = z0 + (2 * hz) / 14.0
            mid = (z0 + z1) / 2.0
            top = RIDGE_Y + 14.0 - (RIDGE_Y - EAVE_Y) * (min(abs(z0), abs(z1)) / hz)
            c = lit(("#b08a5e", "#a68052", "#b89468")[(k * 2 + (s > 0)) % 3], s * hx, mid)
            block(b, rect(s * hx, s * (hx + m), z0, z1), 0.0, top, c)
            if k:
                b.box([s * (hx - 0.15), top / 2.0, z0], [0.3, top, 0.8], tone(c, 0.72), collide=False)


def _roof(b: ArenaArea) -> None:
    """The underside of the roof: sarking boards, rafters, purlins, the ridge
    -- all up out of reach -- and the tie beams across, the middle one the
    cat's own road."""
    hx, hz, m = b.half_x, b.half_z, b.margin
    rise, run = RIDGE_Y - EAVE_Y, hz
    slope = math.hypot(rise, run)
    for s in (-1.0, 1.0):
        rx = s * PITCH
        for i in range(8):
            x = -hx - m + (i + 0.5) * 2 * (hx + m) / 8.0
            for k in range(10):
                u = (k + 0.5) / 10.0                          # 0 at the ridge, 1 at the eaves
                z, y = s * run * u, RIDGE_Y - rise * u
                d = math.dist((x, y, z), BULB)
                f = 1.0 - 0.42 * smooth((d - 110.0) / 330.0)
                c = tone(SARK if (k + i) % 2 else "#86603e", 1.24 * f, 1.0 - f)
                b.box([x, y + 3.0, z], [2 * (hx + m) / 8.0 + 0.2, 2.0, slope / 10.0 - 0.5], c, r=[rx, 0.0, 0.0], collide=False)
        for i in range(17):
            x = -hx + i * 50.0
            for k in range(3):
                u = (k + 0.5) / 3.0
                z, y = s * run * u, RIDGE_Y - rise * u
                d = math.dist((x, y, z), BULB)
                f = 1.0 - 0.42 * smooth((d - 110.0) / 330.0)
                b.box([x, y - 5.0, z], [6.0, 14.0, slope / 3.0 + 0.3], tone(BEAM, 1.3 * f, 1.0 - f), r=[rx, 0.0, 0.0],
                      collide=False)
        for u in (0.36, 0.7):
            z, y = s * run * u, RIDGE_Y - rise * u
            b.box([0.0, y - 12.0, z], [2 * hx, 9.0, 9.0], tone(BEAM, 1.05), r=[rx, 0.0, 0.0], collide=False)
    b.box([0.0, RIDGE_Y - 8.0, 0.0], [2 * hx, 18.0, 7.0], tone(BEAM, 1.15), collide=False)
    # the tie beams: the cat's, over the turntable, broad enough for her; the
    # others thinner and higher, king posts up to the ridge
    z_end = (RIDGE_Y - BEAM_Y) / rise * run
    b.box([BEAM_X, BEAM_Y - 7.0, 0.0], [17.0, 14.0, 2 * z_end], "#9a6e44")
    b.box([BEAM_X, BEAM_Y - 14.6, 0.0], [13.0, 1.2, 2 * z_end - 30.0], "#6e4a2c", collide=False)
    b.box([BEAM_X, (BEAM_Y - 14.0 + RIDGE_Y - 14.0) / 2.0 + 34.0, 0.0], [9.0, RIDGE_Y - BEAM_Y - 54.0, 9.0], BEAM,
          collide=False)
    for x in (-250.0, 190.0, 330.0):
        y = 150.0
        ze = (RIDGE_Y - y) / rise * run
        b.box([x, y - 6.0, 0.0], [11.0, 12.0, 2 * ze], tone(BEAM, 1.1), collide=False)
        b.box([x, (y + RIDGE_Y - 14.0) / 2.0, 0.0], [8.0, RIDGE_Y - 14.0 - y, 8.0], BEAM, collide=False)
    # the lamp on its flex
    x, y, z = BULB
    b.cyl([x, (y + 20.0 + RIDGE_Y - 16.0) / 2.0, z], [1.2, RIDGE_Y - 16.0 - y - 20.0, 1.2], "#2a2622", collide=False)
    b.cyl([x, y + 17.0, z], [7.0, 8.0, 7.0], "#1e1c1a", collide=False)
    b.cone([x, y + 10.0, z], [54.0, 16.0, 54.0], "#1f6a4c", collide=False)
    b.cyl([x, y + 2.6, z], [54.4, 1.6, 54.4], "#f4efe0", collide=False)
    b.sphere([x, y - 1.0, z], [15.0, 17.0, 15.0], "#fff2c4", material="neon", collide=False)
    b.cyl([x, y + 7.0, z], [6.4, 4.0, 6.4], BRASS, material="metal", collide=False)
    # the high railway: a shelf along the tops of the low walls and across
    # the gables, a tin train running round and round the attic on it
    for s in (-1.0, 1.0):
        block(b, rect(-hx, hx, s * (hz - 13.0), s * hz), EAVE_Y - 1.6, EAVE_Y, lit("#caa06a", 0.0, s * hz))
        block(b, rect(s * (hx - 13.0), s * hx, -hz + 13.0, hz - 13.0), EAVE_Y - 1.6, EAVE_Y, lit("#caa06a", s * hx, 0.0))
        for k in range(-1, 2, 2):
            b.box([0.0, EAVE_Y + 0.2, s * (hz - 6.5 + k * 1.4)], [2 * hx - 26.0, 0.4, 0.4], STEEL, material="metal",
                  collide=False)
            b.box([s * (hx - 6.5 + k * 1.4), EAVE_Y + 0.2, 0.0], [0.4, 0.4, 2 * hz - 26.0], STEEL, material="metal",
                  collide=False)
        for i in range(-3, 4):
            b.box([i * 110.0, EAVE_Y - 6.0, s * (hz - 4.0)], [2.0, 9.0, 8.0], "#8a6238")
        for i in range(-2, 3):
            if s > 0 or abs(i) == 2:
                b.box([s * (hx - 4.0), EAVE_Y - 6.0, i * 90.0], [8.0, 9.0, 2.0], "#8a6238")
    RIGS["highline"] = [(-hx + 6.5, EAVE_Y + 0.5, -hz + 6.5), (hx - 6.5, EAVE_Y + 0.5, -hz + 6.5),
                        (hx - 6.5, EAVE_Y + 0.5, hz - 6.5), (-hx + 6.5, EAVE_Y + 0.5, hz - 6.5)]


def _rod(b: ArenaArea, p: Sequence[float], q: Sequence[float], w: float, c: str, **kw) -> None:
    """A bar from one point to another, out of everybody's reach."""
    dx, dy, dz = q[0] - p[0], q[1] - p[1], q[2] - p[2]
    flat_run = math.hypot(dx, dz)
    b.box([(p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0, (p[2] + q[2]) / 2.0], [w, w, math.hypot(flat_run, dy)], c,
          r=[-math.atan2(dy, flat_run), math.atan2(dx, dz), 0.0], collide=False, **kw)


def _rafters(b: ArenaArea) -> None:
    """What hangs up there out of the way: a bicycle from the far beam, half
    a canoe from the near one (the other half is under the layout), a kite
    on its nail; and on the gable over the tea party the coats."""
    # the bicycle, side on to the lamp
    x, red = 190.0, "#c8322a"
    hub_y, back, front = 104.0, (x, 104.0, -33.0), (x, 104.0, 33.0)
    for z in (-33.0, 33.0):
        b.add("torus", [x, hub_y, z], [44.0, 9.0, 44.0], "#26242a", r=[0.0, 0.0, math.pi / 2.0], collide=False)
        b.add("torus", [x, hub_y, z], [39.0, 6.0, 39.0], "#d8dce2", r=[0.0, 0.0, math.pi / 2.0], material="metal", collide=False)
        for k in range(6):
            b.box([x, hub_y, z], [0.3, 38.0, 0.3], "#c8ccd2", r=[k * math.pi / 6.0 + 0.2, 0.0, 0.0], material="metal", collide=False)
        b.cyl([x, hub_y, z], [3.0, 4.0, 3.0], STEEL, r=[0.0, 0.0, math.pi / 2.0], material="metal", collide=False)
    crank, seat, head = (x, 100.0, -5.0), (x, 126.0, -13.0), (x, 125.0, 24.0)
    for p, q in ((crank, seat), (crank, head), (seat, head), (back, crank), (back, seat), (front, head)):
        _rod(b, p, q, 2.0, red)
    _rod(b, head, (x, 133.0, 21.0), 1.6, STEEL, material="metal")
    _rod(b, (x - 9.0, 133.0, 19.0), (x + 9.0, 133.0, 19.0), 1.4, STEEL, material="metal")
    for s in (-1.0, 1.0):
        b.box([x + s * 9.0, 133.0, 17.0], [2.0, 2.0, 5.0], "#26242a", collide=False)
    b.box([x, 129.0, -15.0], [5.0, 2.4, 11.0], "#5a3018", collide=False)
    b.cyl([x, 100.0, -5.0], [12.0, 1.0, 12.0], STEEL, r=[0.0, 0.0, math.pi / 2.0], material="metal", collide=False)
    b.box([x, 117.0, 34.0], [13.0, 9.0, 10.0], "#c89a5a", collide=False)                       # its basket, full of wool
    for dx, dz, c in ((-3.0, 33.0, "#e85a9a"), (3.0, 35.0, "#5ab8c8"), (0.0, 32.0, "#f6c832")):
        b.sphere([x + dx, 123.0, dz], [6.0, 6.0, 6.0], c, collide=False)
    for z in (-30.0, 20.0):
        b.box([x, 132.0 + (0.0 if z < 0 else 3.0), z], [0.7, 18.0 if z < 0 else 10.0, 0.7], "#8a5a34", collide=False)
    # half a canoe, slung from two ropes under the near beam
    x, z0, green = -250.0, -58.0, "#2f8a5a"
    for k in range(9):
        z = z0 + k * 9.0
        w = 20.0 * math.sin(min(1.0, (k + 0.7) / 6.0) * math.pi / 2.0)
        rise = 7.0 * max(0.0, 1.0 - k / 4.0) ** 2
        b.box([x, 118.0 + rise, z], [w, 2.0, 9.2], green, collide=False)
        for s in (-1.0, 1.0):
            b.box([x + s * w / 2.0, 124.0 + rise, z], [1.6, 12.0, 9.2], "#3a9a68" if k % 2 else green, r=[0.0, 0.0, -s * 0.2], collide=False)
            b.box([x + s * (w / 2.0 + 1.4), 130.2 + rise, z], [1.8, 1.2, 9.2], "#e8cfa0", r=[0.0, 0.0, -s * 0.2], collide=False)
    b.box([x, 124.0, z0 + 76.9], [18.0, 11.0, 0.8], "#f2dcb0", collide=False)                   # the sawn end
    b.box([x, 125.0, z0 + 77.4], [14.0, 4.6, 0.4], "#f2dcb0", collide=False, decal=sign_decal("(OTHER HALF BELOW)", "#f2dcb0", "#7a1f1a", 3.0))
    for z in (z0 + 20.0, z0 + 66.0):
        for s in (-1.0, 1.0):
            b.box([x + s * 7.6, 134.0, z], [0.8, 20.0, 0.8], "#d8c49a", r=[0.0, 0.0, s * 0.32], collide=False)
    # the kite, and its tail of bows
    for k, (dy, w, c) in enumerate(((9.0, 7.0, "#e8402e"), (3.0, 15.0, "#f6c832"), (-3.0, 20.0, "#e8402e"), (-9.0, 15.0, "#3a8ad8"), (-15.0, 9.0, "#f6c832"), (-20.0, 4.0, "#e8402e"))):
        z = -150.0 + dy * math.cos(PITCH)
        y = RIDGE_Y - (RIDGE_Y - EAVE_Y) * abs(z) / HALF[1] - 13.5
        b.box([40.0, y, z], [w * 1.6, 0.8, 7.6], c, r=[-PITCH, 0.0, 0.0], collide=False)
    for k in range(5):
        z = -178.0 - k * 9.0
        y = RIDGE_Y - (RIDGE_Y - EAVE_Y) * abs(z) / HALF[1] - 13.5
        b.box([40.0 + 4.0 * math.sin(k * 1.9), y, z], [6.0, 0.8, 2.4], ("#3a8ad8", "#f6c832", "#e8402e")[k % 3], r=[-PITCH, 0.3 * (-1) ** k, 0.0], collide=False)
    # the coats on their pegs, over the dolls' tea
    rail = rect(397.6, 400.0, 2.0, 72.0)
    block(b, rail, 84.0, 89.0, "#8a5a34")
    for k, z in enumerate((12.0, 37.0, 62.0)):
        b.cyl([395.6, 87.0, z], [2.4, 5.0, 2.4], BRASS, r=[0.0, 0.0, math.pi / 2.0], material="metal", collide=False)
    coat, dark = "#f2c22a", "#d8a41e"                                                            # a yellow mackintosh
    b.box([394.0, 60.0, 12.0], [7.0, 46.0, 21.0], coat, collide=False)
    b.box([394.4, 30.0, 12.0], [7.6, 16.0, 25.0], dark, collide=False)
    for s in (-1.0, 1.0):
        b.box([394.0, 58.0, 12.0 + s * 13.4], [6.0, 42.0, 7.0], dark, r=[s * 0.12, 0.0, 0.0], collide=False)
    b.box([392.0, 84.4, 12.0], [7.0, 6.0, 15.0], coat, collide=False)
    b.box([390.3, 50.0, 12.0], [0.4, 62.0, 1.4], dark, collide=False)
    for k in range(4):
        b.box([390.2, 74.0 - k * 12.0, 14.6], [0.6, 2.2, 2.2], "#3a2a20", collide=False)
    for k in range(7):                                                                          # a scarf somebody never finished
        b.box([396.0, 82.0 - k * 9.0, 37.0], [1.6, 9.0, 9.0], CLOTHES[k % 8], collide=False)
        b.box([395.0, 80.0 - k * 9.0, 44.0], [1.4, 9.0, 8.0], CLOTHES[(k + 3) % 8], collide=False)
    b.cyl([395.0, 46.0, 62.0], [8.0, 62.0, 8.0], "#c8282a", collide=False)                       # a furled umbrella
    b.cyl([395.0, 12.0, 62.0], [1.6, 8.0, 1.6], STEEL, material="metal", collide=False)
    b.cyl([395.0, 80.0, 62.0], [2.0, 10.0, 2.0], "#5a3018", collide=False)
    for k in range(5):
        b.cyl([395.0, 22.0 + k * 12.0, 62.0], [8.3, 1.2, 8.3], "#a81e20", collide=False)
    RIGS["plane"] = (190.0, 92.0, 0.0)


def _landing(b: ArenaArea) -> None:
    """Down the loft hatch: the landing of the house, a long way below --
    the runner carpet, the telephone, somebody's bowl -- and the ladder up."""
    h = HATCH
    room = rect(h[0] - 18.0, h[1] + 18.0, h[2] - 20.0, h[3] + 20.0)
    floor = -74.0
    plate(b, carve(room, [h]), -6.0, 1.0, "#f2ead8")
    room_walls(b, room, 2.0, floor, -7.0, "#9ab890")
    slab(b, rect(room[0] + 2.0, room[1] - 2.0, room[2] + 2.0, room[3] - 2.0), floor, 2.0, "#a8743e")
    block(b, rect(-338.0, -322.0, room[2] + 2.0, room[3] - 2.0), floor, floor + 0.3, "#a83a34", collide=False)
    for s in (-1.0, 1.0):
        block(b, rect(-330.0 + s * 7.0 - 0.8, -330.0 + s * 7.0 + 0.8, room[2] + 2.0, room[3] - 2.0), floor + 0.3,
              floor + 0.5, "#e8c05a", collide=False)
    # the little table, the lamp and the telephone; the bowl with her name on
    block(b, rect(-313.0, -304.0, -22.0, -8.0), floor, floor + 8.0, "#6a4026")
    b.cyl([-308.0, floor + 10.0, -12.0], [1.0, 4.0, 1.0], BRASS)
    b.cone([-308.0, floor + 13.0, -12.0], [6.0, 4.0, 6.0], "#ffd88a", material="neon")
    b.box([-309.0, floor + 9.0, -18.0], [4.0, 2.0, 3.0], "#c8282a")
    b.cyl([-346.0, floor + 0.8, 16.0], [6.0, 1.6, 6.0], "#3a7ac8")
    b.cyl([-346.0, floor + 1.62, 16.0], [4.6, 0.1, 4.6], "#8a5a34", collide=False)
    for k in range(9):
        b.box([-306.0, floor + 4.5, 2.0 + k * 4.6], [0.8, 9.0, 0.8], "#f4efe2")
    b.box([-306.0, floor + 9.4, 20.4], [1.8, 1.0, 41.0], "#8a4a2a")
    # the hatch: its lining, the white trim round it, the ladder, the lid
    for r in (rect(h[0], h[0] + 0.3, h[2], h[3]), rect(h[1] - 0.3, h[1], h[2], h[3]),
              rect(h[0] + 0.3, h[1] - 0.3, h[2], h[2] + 0.3), rect(h[0] + 0.3, h[1] - 0.3, h[3] - 0.3, h[3])):
        block(b, r, -6.2, 0.2, "#e8dcc2", collide=False)
    for r in (rect(h[0] - 4.0, h[0], h[2] - 4.0, h[3] + 4.0), rect(h[1], h[1] + 4.0, h[2] - 4.0, h[3] + 4.0),
              rect(h[0], h[1], h[2] - 4.0, h[2]), rect(h[0], h[1], h[3], h[3] + 4.0)):
        block(b, r, 0.0, 1.2, SKIRT)
    for s in (-1.0, 1.0):
        b.box([h[0] + 2.6, (floor + 16.0) / 2.0, s * 11.0], [3.0, 16.0 - floor, 2.6], "#c8ccd0", material="metal")
    y = floor + 7.0
    while y < 14.0:
        b.box([h[0] + 2.6, y, 0.0], [2.4, 1.4, 19.4], "#d8dce0", material="metal")
        y += 9.0
    block(b, rect(h[0] - 6.4, h[0] - 4.0, h[2], h[3]), 0.0, 46.0, "#f2ead8")
    poster(b, h[0] - 4.0, 30.0, 0.0, 30.0, 15.0, sign_decal("MIND YOUR HEAD", "#f2ead8", "#b8322a", 2.0), "x+", "#f2ead8")
    poster(b, h[0] - 4.0, 13.0, 9.0, 18.0, 12.0, "attic_note", "x+", "#fff6b0")
    b.box([h[0] - 3.4, 40.0, -17.0], [1.2, 5.0, 5.0], BRASS, material="metal", collide=False)
    _keep(rect(h[0] - 10.0, h[1] + 8.0, h[2] - 8.0, h[3] + 8.0))
    RIGS["slippers"] = (h[0] + 6.0, 0.0, 0.0)


# ================================================================= the quilt
PATCH = 20.0


def _quilt_h(x: float, z: float) -> float:
    k = max(0.0, min(1.0, (x - QUILT[0]) / (QUILT[1] - QUILT[0])))
    h = _profile(x)
    fold = 3.0 * math.sin(z / 14.0 + 1.4 * math.sin(x / 33.0)) + 1.6 * math.sin(x / 11.0 + z / 27.0)
    h += fold * math.sin(math.pi * min(1.0, k * 1.06)) * 0.95
    # the two big folds running down from the board either side of the middle
    h += 4.0 * smooth(1.0 - abs(abs(z) - 62.0) / 18.0) * smooth(k * 3.0) * smooth((1.0 - k) * 5.0)
    edge = smooth((200.0 - abs(z)) / 26.0)
    return max(0.8, 0.8 + (h - 0.8) * edge)


def _quilt_land() -> Relief:
    land = Relief(QUILT, 0.0)
    land.add(_quilt_h)
    land.flatten(rect(-274.0, -222.0, -26.0, 26.0), 9.0, 12.0)
    for path in LANES:
        land.pin_path(path, YS, half=7.0, blend=14.0)
    # the last fold lies over the board's edge
    for i, j, x, z in land.cells(rect(-190.0, -185.0, -150.0, 150.0)):
        if land.pin[j][i] is None:
            land.pin[j][i] = 17.0

    def paint(x: float, z: float, h: float) -> str:
        pi, pj = int((x - QUILT[0]) // PATCH), int((z - QUILT[2]) // PATCH)
        i, j = int((x - QUILT[0]) // 5.0) % 4, int((z - QUILT[2]) // 5.0) % 4
        c = QUILT_COLOURS[(pi * 3 + pj * 5 + (pi * pj) % 3) % len(QUILT_COLOURS)]
        c2 = QUILT_COLOURS[(pi * 5 + pj * 2 + 3) % len(QUILT_COLOURS)]
        style = (pi * 7 + pj * 3) % 6
        if style == 1 and (i + j) % 2:
            c = tone(c, 0.84)                                   # gingham
        elif style == 2 and j % 2:
            c = "#f6f0e0" if c != "#f6f0e0" else c2             # ticking
        elif style == 3 and i in (1, 2) and j in (1, 2):
            c = c2 if c2 != c else tone(c, 0.8)                 # a square in a square
        elif style == 4 and (i == j or i + j == 3):
            c = tone(c, 1.16)                                   # a star
        elif style == 5 and i % 2:
            c = tone(c, 0.88)
        return lit(c, x, z)

    land.colour(paint)
    return land


def _quilt_bits(b: ArenaArea, rng: random.Random) -> None:
    """What has been left on the quilt: the bias binding along its hem, big
    stitches, cushions, a thimble, a reel, somebody's knitting."""
    q = LAND["quilt"]
    for k in range(20):
        z0 = QUILT[2] + k * PATCH
        top = max(q.height(-297.0, z0 + 3.0), q.height(-297.0, z0 + 17.0))
        block(b, rect(-302.0, -300.0, z0, z0 + PATCH), 0.0, min(top, 1.5) + 0.3,
              lit("#c8322e" if k % 2 else "#f6f0e0", -300.0, z0))
    # running stitch down the seams nobody has to cross to push
    for pj in range(1, 20):
        z = QUILT[2] + pj * PATCH
        if abs(abs(z) - 140.0) < 24.0 or abs(z) < 30.0:
            continue
        for k in range(7):
            x = -292.0 + k * 15.0
            y = q.height(x, z - 0.6)
            if abs(q.height(x, z + 0.6) - y) < 0.05 and abs(q.height(x + 5.0, z - 0.6) - y) < 0.05 and \
                    abs(q.height(x + 5.0, z + 0.6) - y) < 0.05 and int(x) % 5 != 0:
                b.box([x + 2.5, y + 0.05, z], [4.4, 0.1, 0.5], "#fffaf0", collide=False)
    # Gran's knitting: two needles and a ball, half a sock
    x, z = -232.0, -62.0
    y = _ground(x, z)
    b.sphere([x, y + 5.0, z], [13.0, 11.0, 13.0], "#c84a8a")
    for k in range(5):
        a = k * 0.62
        b.add("torus", [x, y + 5.0, z], [13.2, 3.0, 13.2], ("#d85a9a", "#b83a7a")[k % 2], r=[a, a * 1.7, 0.0], collide=False)
    for s in (-1.0, 1.0):
        b.box([x + 4.0, y + 12.0, z + s * 3.0], [1.0, 22.0, 1.0], "#8ad0e8", r=[0.5 * s, 0.3, -0.7], collide=False)
    _keep(rect(x - 8.0, x + 8.0, z - 8.0, z + 8.0))
    # a cushion or two, a step up each
    for x, z, c in ((-236.3, 70.3, "#4aa0c0"), (-282.3, -58.3, "#e8a03a"), (-206.3, -52.3, "#5ab070"),
                    (-210.3, 58.3, "#e86a5a"), (-286.3, 52.3, "#a07ad0")):
        y = min(_ground(x + dx, z + dz) for dx in (-7.0, 7.0) for dz in (-7.0, 7.0))
        top = max(_ground(x + dx, z + dz) for dx in (-7.0, 0.0, 7.0) for dz in (-7.0, 0.0, 7.0)) + 3.2
        block(b, rect(x - 10.0, x + 10.0, z - 10.0, z + 10.0), y - 0.5, top - 1.6, lit(c, x, z), studs=True)
        block(b, rect(x - 8.0, x + 8.0, z - 8.0, z + 8.0), top - 1.6, top, lit(tone(c, 1.1), x, z), studs=True)
        b.cyl([x, top + 0.1, z], [2.4, 0.5, 2.4], "#f6ecd2", collide=False)
        for sx in (-1.0, 1.0):
            for sz in (-1.0, 1.0):
                b.sphere([x + sx * 10.4, top - 1.6, z + sz * 10.4], [2.6, 2.6, 2.6], "#f6d86a", collide=False)
        _keep(rect(x - 12.0, x + 12.0, z - 12.0, z + 12.0))
    _reel(b, -224.0, 34.0, _ground(-224.0, 34.0), 3.6, 8.0, "#3a8ad8")
    _reel(b, -196.0, 84.0, _ground(-196.0, 84.0), 3.6, 8.0, "#f0a030")
    _thimble(b, -268.0, 74.0, _ground(-268.0, 74.0))


def _reel(b, x: float, z: float, y: float, r: float, h: float, thread: str) -> None:
    """A cotton reel: two wooden flanges and the thread between."""
    b.cyl([x, y + 0.6, z], [r * 2.0, 1.2, r * 2.0], "#d8a868")
    b.cyl([x, y + h / 2.0, z], [r * 1.7, h - 2.4, r * 1.7], thread)
    b.cyl([x, y + h - 0.6, z], [r * 2.0, 1.2, r * 2.0], "#d8a868")
    _keep(rect(x - r, x + r, z - r, z + r))


def _thimble(b, x: float, z: float, y: float) -> None:
    b.cyl([x, y + 2.6, z], [5.4, 5.2, 5.4], "#c8ccd2", material="metal")
    b.cyl([x, y + 5.5, z], [4.8, 0.8, 4.8], "#dadee2", material="metal")
    b.cyl([x, y + 0.5, z], [6.0, 1.0, 6.0], "#aab0b8", material="metal")
    _keep(rect(x - 4.0, x + 4.0, z - 4.0, z + 4.0))


def _pin(b, x: float, z: float, y: float, c: str) -> None:
    """A drawing pin pushed into the board: a bollard."""
    b.cyl([x, y + 0.9, z], [1.2, 1.8, 1.2], STEEL, material="metal")
    b.cyl([x, y + 2.3, z], [3.0, 1.0, 3.0], c)
    b.cyl([x, y + 3.0, z], [2.0, 0.5, 2.0], tone(c, 1.15), collide=False)


def _match(b, x: float, z: float, y: float, h: float = 7.0, w: float = 0.9, burnt: bool = False) -> None:
    """A matchstick standing up."""
    b.box([x, y + h / 2.0, z], [w, h, w], "#e8cfa0")
    b.box([x, y + h + 0.7, z], [w + 0.6, 1.8, w + 0.6], "#2a2422" if burnt else "#d8322a")


def _steps(b, axis: str, near: float, far: float, lo: float, hi: float, y0: float, y1: float, colours: Sequence[str],
           rise: float = 1.6, fill: Optional[float] = None) -> None:
    """A stair of things: each step a block of its own, the colours taking
    turns (dominoes, books, matchboxes)."""
    n = max(1, int(math.ceil(abs(y1 - y0) / rise - 1e-6)))
    run, dy = (far - near) / n, (y1 - y0) / n
    base = min(y0, y1) if fill is None else fill
    for i in range(n):
        a, c = near + run * i, near + run * (i + 1)
        top = y0 + dy * (i + 1)
        area = rect(a, c, lo, hi) if axis == "x" else rect(lo, hi, a, c)
        block(b, area, base, top, colours[i % len(colours)], studs=True)


DOMINO = ("#26242a", "#302e36")


def _pillow_fort(b: ArenaArea) -> None:
    """The den: four cushions for walls, a blanket for a roof, fairy lights
    and a torch inside, and a notice about grown-ups."""
    y = 9.0
    a = rect(-270.0, -226.0, -22.0, 22.0)
    for k, (r, c) in enumerate(((rect(a[0], a[0] + 8.0, a[2], -5.0), "#d85a4a"), (rect(a[0], a[0] + 8.0, 5.0, a[3]), "#4a8ac8"),
                                (rect(a[1] - 8.0, a[1], a[2], -5.0), "#e8b84a"), (rect(a[1] - 8.0, a[1], 5.0, a[3]), "#5ab07a"),
                                (rect(a[0] + 8.0, -253.0, a[2], a[2] + 7.0), "#a87ad0"), (rect(-243.0, a[1] - 8.0, a[2], a[2] + 7.0), "#f08a5a"),
                                (rect(a[0] + 8.0, -253.0, a[3] - 7.0, a[3]), "#f0a0b8"), (rect(-243.0, a[1] - 8.0, a[3] - 7.0, a[3]), "#6ac0c8"))):
        block(b, r, y, y + 11.0, c, studs=True)
        block(b, rect(r[0] + 0.6, r[1] - 0.6, r[2] + 0.6, r[3] - 0.6), y + 11.0, y + 12.0, tone(c, 1.12))
        b.cyl([(r[0] + r[1]) / 2.0, y + 5.6, (r[2] + r[3]) / 2.0], [2.0, 2.0, 2.0], "#f6ecd2", collide=False)
    # the blanket over the top, drooping at its edges
    stripes = ("#f6f0e0", "#c84a44", "#f6f0e0", "#3a6ab0", "#f6f0e0", "#e8b03a")
    for k in range(10):
        x0 = a[0] - 3.0 + k * 5.0
        c = stripes[k % len(stripes)]
        block(b, rect(x0, x0 + 5.0, a[2] - 3.0, a[3] + 3.0), y + 12.0, y + 13.0, c, studs=True)
        for s in (-1.0, 1.0):
            block(b, rect(x0, x0 + 5.0, s * (a[3] + 3.0), s * (a[3] + 3.7)), y + 10.4, y + 13.0, tone(c, 0.92))
    wall_sign(b, a[0] - 0.35, y + 9.2, 12.0, 11.0, 4.0, sign_decal("NO GROWN UPS", "#fff6d0", "#c8322a", 2.75), "x-", "#fff6d0")
    wall_sign(b, a[1] + 0.35, y + 9.2, -12.0, 11.0, 4.0, sign_decal("(GRAN IS OK)", "#fff6d0", "#2f6ab0", 2.75), "x+", "#fff6d0")
    # inside: a mattress, comics, a torch standing on its end
    block(b, rect(-261.0, -235.0, -14.0, 14.0), y, y + 0.7, "#e8e0f0", studs=True)
    lay(b, rect(-258.0, -251.0, 3.0, 12.0), y + 0.7, "attic_comic", "#ffffff", 0.0)
    lay(b, rect(-244.0, -237.0, -13.0, -4.0), y + 0.7, "attic_comic", "#ffffff", math.pi)
    b.cyl([-257.0, y + 2.6, -9.0], [2.8, 3.8, 2.8], "#c8322a")
    b.cyl([-257.0, y + 5.0, -9.0], [3.8, 1.2, 3.8], "#d8dce0", material="metal")
    b.cyl([-257.0, y + 5.66, -9.0], [3.2, 0.14, 3.2], "#fff4c0", material="neon", collide=False)
    strip_light(b, -248.0, 0.0, y + 12.0, 20.0, "x", "#ffd890")
    RIGS["fairy"] = [[(a[0] + 1.0, y + 14.2, s * 22.0), (a[1] - 1.0, y + 14.2, s * 22.0), 9] for s in (-1.0, 1.0)]
    _keep(rect(a[0] - 8.0, a[1] + 8.0, a[2] - 6.0, a[3] + 6.0))


# ============================================================= the baseboard
def _flat(land: Relief, area: Rect, y: float, blend: float = 6.0) -> None:
    land.flatten(area, y, blend)


def _board_h(x: float, z: float) -> float:
    h = _profile(x) + 0.7 + 1.0 * math.sin(x / 17.0 + z / 29.0 + 0.4) + 0.9 * math.sin(z / 15.0 - x / 37.0 + 1.0)
    # little hills in the corners nobody has built on
    for cx, cz, r, up in ((-168.0, -30.0, 22.0, 3.0), (-170.0, 28.0, 20.0, 3.4), (96.0, 58.0, 16.0, 2.4), (176.0, 30.0, 18.0, 3.0),
                          (-76.0, 128.0, 26.0, 4.6), (74.0, 128.0, 22.0, 4.0), (92.0, -22.0, 14.0, 2.4), (178.0, -52.0, 14.0, 2.0)):
        h += up * smooth(1.0 - math.hypot(x - cx, z - cz) / r)
    return max(17.0, h)


def _mount_h(x: float, z: float) -> Optional[float]:
    """The mountain, in chunky steps a hop high: the ledge path round it at
    LEDGE, the crags over it, the foot of it crumbling away to the east."""
    if not (MOUNT[0] < x < MOUNT[1] and MOUNT[2] < z < MOUNT[3]):
        return None
    if z > -82.0:                                   # the foot of the south face: the stair stands here
        return 17.5 if z > -75.0 or x > -176.0 else LEDGE
    if x < -174.0 or z < -141.0:
        return LEDGE if x < -128.0 else (37.5 if x < -116.0 else 28.0)
    n = 0.5 + 0.5 * math.sin(x * 0.61 + z * 0.37) * math.cos(z * 0.53 - x * 0.23)
    d = math.hypot((x + 147.0) / 34.0, (z + 115.0) / 30.0)
    h = 69.0 - 26.0 * d + 5.0 * n
    if x > -122.0:
        h = min(h, 41.0 - (x + 122.0) * 0.8 + 4.0 * n)
    h = max(37.5, math.floor((h - 16.0) / 3.5) * 3.5 + 16.0)
    return min(h, 68.5)


def _board_land() -> Relief:
    land = Relief(BOARD, TOP)
    land.add(_board_h)
    _flat(land, rect(-35.0, 35.0, -35.0, 35.0), 19.0)
    _flat(land, rect(-86.0, -40.0, -23.0, 23.0), 19.0)
    _flat(land, rect(40.0, 92.0, -26.0, 26.0), 19.0)
    _flat(land, rect(-95.0, 95.0, -150.0, -120.0), 19.0)
    _flat(land, rect(-62.0, 62.0, -120.0, -44.0), 19.0)
    _flat(land, rect(-16.0, 16.0, 40.0, 68.0), 19.0)
    _flat(land, rect(LAKE[0] - 5.0, LAKE[1] + 5.0, LAKE[2] - 5.0, LAKE[3] + 5.0), 18.0)
    _flat(land, rect(-144.0, -106.0, -13.0, 13.0), 18.0)
    _flat(land, rect(106.0, 144.0, -13.0, 13.0), 20.0)
    _flat(land, rect(-166.0, -154.0, -6.0, 6.0), 18.0)
    _flat(land, rect(154.0, 185.0, -8.0, 8.0), 21.0)
    _flat(land, rect(-185.0, -104.0, 90.0, 150.0), 17.5, 5.0)
    _flat(land, rect(-180.0, -148.0, -62.0, -34.0), 18.0)
    _flat(land, rect(-180.0, -148.0, 34.0, 62.0), 18.0)
    _flat(land, rect(108.0, 185.0, -150.0, -121.0), 21.0)
    _flat(land, rect(108.0, 185.0, -90.0, -58.0), 21.0)
    _flat(land, rect(CARDS[0] - 4.0, CARDS[1] + 4.0, CARDS[2] - 3.0, CARDS[3] + 3.0), 21.0)
    _flat(land, rect(WHEEL[0] - 24.0, WHEEL[0] + 24.0, WHEEL[1] - 9.0, WHEEL[1] + 9.0), 21.0)
    _flat(land, rect(108.0, 185.0, 122.0, 150.0), 21.0)
    _flat(land, rect(108.0, 185.0, 60.0, 90.0), 21.0)
    for x, z in COAL[:4]:
        _flat(land, rect(x - 5.0, x + 5.0, z - 5.0, z + 5.0), round(_profile(x)), 4.0)
    for lane, f, side, _name, _stage, _c in DEPOTS:
        path = LANE_OF[lane]
        ox, oz, hx, hz = common.depot_spot(path, f, side)
        base = round(_profile(rails.at(path, rails.length(path) * f)[0]) * 2.0) / 2.0
        _flat(land, rect(ox - hx - 4.0, ox + hx + 4.0, oz - hz - 1.0, oz + hz + 1.0), base)
        BASES[(lane, f)] = base
    # the farm's corduroy: ridge and furrow
    for sz in (-1.0, 1.0):
        area = rect(-146.0, -100.0, sz * 18.0, sz * 60.0)
        for i, j, x, z in land.cells(area):
            if land.pin[j][i] is None:
                land.pin[j][i] = 18.0 + (0.7 if i % 2 else 0.0)
    for path in LANES:
        land.pin_path(path, YS, half=7.0, blend=8.0)
    for i, j, x, z in land.cells(rect(180.0, 185.0, -150.0, 150.0)):         # level with the rulers it leaves by
        if abs(abs(z) - 112.0) < 9.0:
            land.pin[j][i] = 22.0
    # the mountain, hollow: a floor at the line's height and a roof over it
    for i, j, x, z in land.cells(MOUNT):
        h = _mount_h(x, z)
        if h is None:
            continue
        inside = (BORE[2] < z < BORE[3] or (HALL[0] < x < HALL[1] and HALL[2] < z < HALL[3]))
        if inside:
            if not BORE[2] < z < BORE[3]:
                land.pin[j][i] = 17.5
            land.roof[(i, j)] = (CEIL, max(h, CEIL + 4.5))
        else:
            land.pin[j][i] = h
    # the ways down through the board: the operator's wells, the mine
    for area in (WELL_W, WELL_E, MINE):
        for i, j, x, z in land.cells(area):
            land.hole[j][i] = True

    def paint(x: float, z: float, h: float) -> str:
        return lit(_board_colour(x, z, h), x, z)
    land.colour(paint)
    for (i, j), (_ceil, top) in land.roof.items():
        x, z = land.centre(i, j)
        land.roof_paint[(i, j)] = lit(_rock_colour(x, z, top), x, z)
    return land


def _rock_colour(x: float, z: float, h: float) -> str:
    n = math.sin(x * 0.33 + z * 0.21) + math.sin(z * 0.47 - x * 0.19)
    if h > 57.0 or (h > 51.0 and n > 0.7):
        return SNOW
    if x < -178.0 and z < -84.0:
        return NEWS if n > -0.4 else PLASTER           # nobody ever painted this side
    return (ROCK, ROCK_DARK, ROCK_LIGHT, "#96a884")[int((n + 2.0) * 1.0) % 4]


# roads and yards painted on the board: the rectangle, its colour
ROADS = [(rect(-58.0, 58.0, -121.0, -115.0), "#c8b48a"), (rect(-6.0, 6.0, -115.0, -66.0), "#c8b48a"),
         (rect(-4.0, 4.0, -48.0, -30.0), "#c8b48a"), (rect(108.0, 185.0, -121.0, -103.0), "#8a8a90"),
         (rect(108.0, 185.0, -90.0, -86.0), "#c8b48a"), (rect(108.0, 142.0, -104.0, -90.0), "#a8a498"),
         (rect(-82.0, -42.0, -20.0, 20.0), "#b0a894"), (rect(42.0, 92.0, -24.0, 24.0), "#8e8880"),
         (rect(92.0, 185.0, -4.0, 4.0), "#c8b48a"), (rect(-185.0, -82.0, -4.0, 4.0), "#c8a878"),
         (rect(108.0, 185.0, 103.0, 121.0), "#8a7e72"), (rect(108.0, 185.0, 121.0, 150.0), "#a09078"),
         (rect(108.0, 185.0, 62.0, 90.0), "#a09078"), (rect(-6.0, 6.0, 28.0, 72.0), "#c8b48a")]


def _board_colour(x: float, z: float, h: float) -> str:
    if MOUNT[0] < x < MOUNT[1] and MOUNT[2] < z < MOUNT[3] and not (h < 24.0 and z > -82.0):
        return _rock_colour(x, z, h) if h > 24.0 else "#8a8272"
    if abs(x) < 35.0 and abs(z) < 35.0:
        return "#9a9a94"
    for r, c in ROADS:
        if r[0] <= x <= r[1] and r[2] <= z <= r[3]:
            return c
    if -146.0 < x < -100.0 and 18.0 < abs(z) < 60.0:
        i = int((x - BOARD[0]) // 5.0)
        return (("#8a5a34", "#a87044") if z < 0 else ("#5a8a3a", "#7aa84a"))[i % 2]
    # the edge of the board, where the plaster was never painted
    if min(x - BOARD[0], BOARD[1] - x, z - BOARD[2], BOARD[3] - z) < 5.0 and math.sin(x * 0.21) + math.sin(z * 0.17 + 1.0) > 0.35:
        return PLASTER
    n = math.sin(x / 13.0 + math.sin(z / 17.0) * 1.7) + math.sin(z / 11.0 - x / 29.0)
    if x < -95.0 and z > 66.0:                          # the grandchild's end, done in crayon
        k = int((x + z) // 5.0) % 9
        return {0: "#f7d65a", 4: "#5ad0a0", 6: "#a8e85a"}.get(k, CRAYON_GRASS)
    if math.hypot(x - 62.0, z - 132.0) < 11.0 + 4.0 * math.sin(math.atan2(z - 132.0, x - 62.0) * 5.0):
        return "#3a8ae0"                                # the paint that was spilt
    if n > 0.95:
        return GRASS_LIGHT
    return GRASS_DARK if n < -0.95 else GRASS


def _baseboard(b: ArenaArea) -> None:
    """The board itself: its ply, its painted fascia, the edges of the hills
    cut off square and showing what they are made of, the bearers beneath."""
    holes = [WELL_W, WELL_E, MINE]
    for r in carve(BOARD, holes):
        block(b, r, UNDER, TOP, "#c89a62")
    x0, x1, z0, z1 = BOARD
    land = LAND["board"]
    for s, z in ((-1.0, z0), (1.0, z1)):
        for k in range(10):
            a, c = x0 + k * 37.0, x0 + (k + 1) * 37.0
            block(b, rect(a, c, z, z + s * 1.4), 11.6, TOP, lit(FASCIA if k % 2 else "#2a6446", (a + c) / 2.0, z))
        j = 0 if s < 0 else land.nz - 1
        run = cells(land.nx, 1, lambda i, _j, j=j: (land.top(i, j),))
        for i0, i1, _a, _b, (top,) in run:
            a, c = x0 + i0 * 5.0, x0 + (i1 + 1) * 5.0
            mid = TOP + (top - TOP) * 0.45
            colour = lit(NEWS, a, z)
            block(b, rect(a, c, z, z + s * 0.7), TOP, mid, colour)
            block(b, rect(a, c, z, z + s * 0.45), mid, top - 0.35, lit(PLASTER, a, z))
    for k in range(8):
        a, c = z0 + k * 37.5, z0 + (k + 1) * 37.5
        block(b, rect(x1, x1 + 1.4, a, c), 11.6, TOP, lit(FASCIA if k % 2 else "#2a6446", x1, (a + c) / 2.0))
    run = cells(1, land.nz, lambda _i, j: (land.top(land.nx - 1, j),))
    for _a, _b, j0, j1, (top,) in run:
        a, c = z0 + j0 * 5.0, z0 + (j1 + 1) * 5.0
        mid = TOP + (top - TOP) * 0.45
        block(b, rect(x1, x1 + 0.7, a, c), TOP, mid, lit(NEWS, x1, a))
        block(b, rect(x1, x1 + 0.45, a, c), mid, top - 0.35, lit(PLASTER, x1, a))
    poster(b, 60.0, 13.8, z1 + 1.4, 34.0, 3.6, sign_decal("GRAN'S RAILWAY - PLEASE DO NOT LEAN", FASCIA, "#ffe9a8", 9.4), "z+", FASCIA)
    poster(b, -60.0, 13.8, z0 - 1.4, 34.0, 3.6, sign_decal("GRAN'S RAILWAY - PLEASE DO NOT LEAN", FASCIA, "#ffe9a8", 9.4), "z-", FASCIA)


def _tracks(b: ArenaArea) -> None:
    for lane, path in (("a", LANE_A), ("b", LANE_B)):
        lay_piece(b, path, YS, rise=0.0 if lane == "a" else 0.006, ballast="#a89c88" if lane == "a" else "#b0a090",
                  sleeper="#6a4a30", rail="#c4ccd2")


# ========================================================== yards and stations
def _platform(b, area: Rect, base: float, colour: str, edge: str = "#fff6dc", top: float = 1.2) -> None:
    slab(b, area, base + top, top + 0.3, colour, studs=True)
    x0, x1, z0, z1 = area
    along = (x1 - x0) >= (z1 - z0)
    for s in (0, 1):
        if along:
            r = rect(x0 + 0.6, x1 - 0.6, z0 + 0.3, z0 + 0.9) if s == 0 else rect(x0 + 0.6, x1 - 0.6, z1 - 0.9, z1 - 0.3)
        else:
            r = rect(x0 + 0.3, x0 + 0.9, z0 + 0.6, z1 - 0.6) if s == 0 else rect(x1 - 0.9, x1 - 0.3, z0 + 0.6, z1 - 0.6)
        block(b, r, base + top, base + top + 0.05, edge, collide=False)


def _canopy(b, area: Rect, floor: float, height: float, colour: str, post, valance: str = "#fff6dc") -> None:
    """A platform canopy: posts, a roof, a scalloped valance."""
    x0, x1, z0, z1 = area
    for px in (x0 + 0.8, x1 - 0.8):
        for pz in (z0 + 0.8, z1 - 0.8):
            post(px, pz, floor, height)
    slab(b, rect(x0 - 1.4, x1 + 1.4, z0 - 1.4, z1 + 1.4), floor + height + 0.8, 0.8, colour, studs=True)
    along = (x1 - x0) >= (z1 - z0)
    span = (x1 - x0) if along else (z1 - z0)
    n = max(3, int(span / 2.4))
    for k in range(n):
        u = (k + 0.5) / n
        for s in (-1.0, 1.0):
            c = valance if k % 2 else colour
            if along:
                b.box([x0 + (x1 - x0) * u, floor + height - 0.5, (z0 + z1) / 2.0 + s * ((z1 - z0) / 2.0 + 1.25)],
                      [span / n, 1.0, 0.3], c, collide=False)
            else:
                b.box([(x0 + x1) / 2.0 + s * ((x1 - x0) / 2.0 + 1.25), floor + height - 0.5, z0 + (z1 - z0) * u],
                      [0.3, 1.0, span / n], c, collide=False)


def _yards(b: ArenaArea, rng: random.Random) -> None:
    """Where each company starts, on the floorboards: a wooden rule for a
    platform, playing cards for a shelter, the lid of a biscuit tin (or of
    the sewing box) propped over the end of the line."""
    for lane, s, name, colour, pencil in (("a", -1.0, "SKIRTING YARD", "#c8322a", "#e8b83a"),
                                          ("b", 1.0, "SEWING BOX SIDINGS", "#2f6ab0", "#e86a4a")):
        z = s * 150.0
        pz = z + s * 15.0
        area = rect(-376.0, -322.0, pz - 6.0, pz + 6.0)
        _platform(b, area, 0.0, lit("#e8c25a", -350.0, pz), "#5a3a1a")
        # the inches along the rule's edge
        for k in range(27):
            b.box([-375.0 + k * 2.0, 1.24, pz - s * 4.6], [0.2, 0.06, 2.4 if k % 5 == 0 else 1.3], "#4a2e14", collide=False)
        _steps(b, "x", -316.0, -322.0, pz - 3.0, pz + 3.0, 0.0, 1.2, DOMINO, rise=0.7)

        def post(px, pz_, floor, height, c=pencil):
            b.box([px, floor + height / 2.0, pz_], [1.2, height, 1.2], c)
            b.box([px, floor + 0.5, pz_], [1.6, 1.0, 1.6], PINK)
        _canopy(b, rect(-370.0, -338.0, pz - 3.6, pz + 3.6), 1.2, 9.4, "#fffaf0", post, colour)
        b.box([-354.0, 1.2 + 10.2 + 1.5, pz], [31.0, 3.0, 0.6], "#f0dcae", decal=sign_decal(name, "#f0dcae", INK, 10.3),
              r=[0.0, 0.0 if s < 0 else math.pi, 0.0])
        for k in range(6):
            sx = -373.0 + k * 48.0 / 5.0
            for w in (-1.6, 1.6):
                b.team_spawn(lane, sx, 1.51, pz + w, math.pi / 2.0, 0)
        # the buffers: an eraser between two pencils
        block(b, rect(-376.0, -373.6, z - 3.4, z + 3.4), 0.0, 3.6, "#f0a0b0" if s < 0 else "#a0d0f0")
        b.box([-373.5, 2.2, z], [0.3, 1.2, 6.4], "#ffffff")
        b.mark("start", -362.0, 0.5, z, lane=lane)
        # the lid propped on reels over the end of the line: the engine shed
        for px, pz2, th in ((-394.0, -12.0, "#d84a3a"), (-394.0, 9.0, "#3a9a5a"), (-356.0, -12.0, "#e8b03a"), (-356.0, 9.0, "#8a5ac0")):
            zz = z + (pz2 if s > 0 else -pz2)
            if abs(px + 356.0) < 1.0 and (zz - z) * s > 0:
                zz = z + s * 7.4
            for lv in range(2):
                _reel(b, px, zz, lv * 9.0, 2.6, 9.0, th if lv else tone(th, 0.85))
        tin = rect(-399.0, -350.0, z - 16.0, z + 16.0)
        lid = lit("#2a6a8a" if s < 0 else "#a85a34", -375.0, z)
        slab(b, tin, 19.4, 1.4, lid, studs=True)
        for r in (rect(tin[0], tin[1], tin[2] - 1.0, tin[2]), rect(tin[0], tin[1], tin[3], tin[3] + 1.0), rect(tin[1], tin[1] + 1.0, tin[2] - 1.0, tin[3] + 1.0)):
            block(b, r, 16.0, 19.8, tone(lid, 0.86))
        poster(b, tin[1] + 1.0, 17.9, z, 22.0, 3.2, sign_decal("FAMILY ASSORTMENT" if s < 0 else "PINS + THREADS", tone(lid, 0.86), "#ffe6a0", 6.9),
               "x+", tone(lid, 0.86))
        b.box([-352.0, 17.7, z], [1.4, 0.6, 18.0], "#ffe6b0", material="neon", collide=False)
        _keep(rect(-400.0, -314.0, min(z, pz) - 18.0, max(z, pz) + 18.0))
        for px in (-318.0, -330.0):
            RIGS.setdefault("folk", []).append((px, 1.2, pz + s * 3.6, math.pi if s > 0 else 0.0, "wait", int(px) % 7))


def _depots(b: ArenaArea) -> None:
    """The halts down the line (a company comes back to the last its cart has
    passed): platforms of lolly sticks, a painted canopy, the name over it."""
    for lane, f, side, name, stage, colour in DEPOTS:
        path = LANE_OF[lane]
        base = BASES[(lane, f)]
        x, z, _yaw = rails.at(path, rails.length(path) * f)
        ox, oz, hx, hz = common.depot_spot(path, f, side)
        area = rect(ox - hx, ox + hx, oz - hz, oz + hz)
        _platform(b, area, base, lit("#e0c090", ox, oz), "#fffaf0")
        along = hx > hz
        for s in (-1.0, 1.0):
            if along:
                _steps(b, "x", ox + s * (hx + 3.6), ox + s * hx, oz - 3.0, oz + 3.0, base, base + 1.2, ("#f0a0b0", "#a0d8b0"), rise=0.7)
            else:
                _steps(b, "z", oz + s * (hz + 3.6), oz + s * hz, ox - 3.0, ox + 3.0, base, base + 1.2, ("#f0a0b0", "#a0d8b0"), rise=0.7)

        def post(px, pz, floor, height, c=colour):
            b.box([px, floor + height / 2.0, pz], [0.9, height, 0.9], "#f0d8a8")
            b.box([px, floor + 0.5, pz], [1.5, 1.0, 1.5], tone(c, 0.8))
        cover = rect(ox - hx * 0.55, ox + hx * 0.55, oz - hz * 0.55, oz + hz * 0.55)
        _canopy(b, cover, base + 1.2, 8.4, colour, post)
        roof = base + 1.2 + 8.4 + 0.8
        face = math.atan2(x - ox, z - oz)
        w = (cover[1] - cover[0]) if along else (cover[3] - cover[2])
        turn = (0.0 if abs(face) < math.pi / 2 else math.pi) if along else (math.pi / 2.0 if face > 0 else -math.pi / 2.0)
        for t in (turn, turn + math.pi):
            dx, dz = math.sin(t) * 0.31, math.cos(t) * 0.31
            b.box([ox + dx, roof + 1.3, oz + dz], [w, 2.6, 0.6], CREAM, decal=sign_decal(name, CREAM, INK, w / 2.6),
                  r=[0.0, t if t <= math.pi else t - 2 * math.pi, 0.0])
        b.box([ox, roof - 1.05, oz], [1.6, 0.5, 1.6], "#ffe6b0", material="neon", collide=False)
        for u in (-13.0, -4.0, 4.0, 13.0):
            for q in (-1.4, 1.4):
                sx, sz = (ox + u, oz + q) if along else (ox + q, oz + u)
                b.team_spawn(lane, sx, base + 1.51, sz, face, stage)
        b.mark("depot", ox, base + 1.5, oz, lane=lane, fraction=round(f, 4), name=name)
        _keep(rect(ox - hx - 5.0, ox + hx + 5.0, oz - hz - 5.0, oz + hz + 5.0))


def _coal(b: ArenaArea, x: float, z: float) -> None:
    """Coal for the firebox: broken charcoal sticks heaped on a saucer."""
    y = _ground(x, z)
    b.box([x, y + 0.6, z], [7.4, 1.2, 7.4], "#e8e4da", studs=True)
    b.box([x, y + 1.24, z], [6.4, 0.1, 6.4], "#5a7ab0", collide=False)
    for k in range(10):
        a = k * 2.4
        r = 0.6 + (k % 4) * 0.6
        b.box([x + math.cos(a) * r, y + 1.7 + (3 - k % 4) * 0.42, z + math.sin(a) * r], [1.1, 1.0, 3.0 - (k % 3) * 0.5], ("#2a282a", "#38363a", "#1e1c1e")[k % 3],
              r=[0.2 * (k % 3 - 1), a, 0.2 * (k % 2)], collide=False)
    b.mark("coal", x, y + 1.4, z)
    _keep(rect(x - 5.0, x + 5.0, z - 5.0, z + 5.0))


def _level(x: float, z: float, r: float) -> bool:
    y = _ground(x, z)
    return all(abs(_ground(x + dx, z + dz) - y) < 0.01 for dx in (-r, 0.0, r) for dz in (-r, 0.0, r))


def _pens(b: ArenaArea) -> None:
    """The laser pens on their tripods: hold E by one and the red dot goes
    dancing off down the other company's line, the cat after it."""
    for x, z in PENS:
        y = _ground(x, z)
        b.cyl([x, y + 0.3, z], [9.0, 0.6, 9.0], "#3a3e46")
        b.cyl([x, y + 0.65, z], [7.4, 0.1, 7.4], "#e8322e", collide=False)
        block(b, rect(x - 1.5, x + 1.5, z - 1.5, z + 1.5), y + 0.6, y + 3.6, "#4a4e58")
        _keep(rect(x - 7.0, x + 7.0, z - 7.0, z + 7.0))
        RIGS.setdefault("pens", []).append((x, y + 3.6, z))


def _tin_spot(path, d: float, x: float, z: float) -> Tuple[float, float, float]:
    """Where a treats tin stands: beside the track on the side the cart comes
    from, out of reach of her tail, on level ground clear of everything."""
    for back in (23.0, 25.0, 21.0, 27.0, 19.0, 17.0, 29.0):
        for off in (10.0, -10.0, 11.5, -11.5, 13.0, -13.0):
            tx, tz, _yaw = beside(path, d - back, off)
            y = _ground(tx, tz)
            if math.hypot(tx - x, tz - z) < 21.0 or not off_lines(LANES, tx, tz, 1.6, 7.0) or _blocked(tx, tz, 2.0):
                continue
            if all(abs(_ground(tx + dx, tz + dz) - y) < 1.1 for dx in (-3.0, 0.0, 3.0) for dz in (-3.0, 0.0, 3.0)) and y < 30.0:
                return tx, tz, y
    raise ValueError("no room for a treats tin near (%.0f, %.0f)" % (x, z))


def _cat_way(x: float, z: float, k: int) -> List[List[float]]:
    """How the cat gets from her aisle to a warm patch: [x, y, z, 1 if she
    leaps to it rather than walks]."""
    s = 1.0 if z > 0 else -1.0
    if k == 0:                                           # the quilt: along under the high road, and up onto its end
        pts = [(AISLE_X[0], 0.0, s * AISLE_Z, 0), (-132.0, 0.0, s * 184.0, 0), (-166.0, 0.0, s * 181.0, 0),
               (-206.0, None, s * 168.0, 1), (-232.0, None, s * 150.0, 0)]
    elif k == 3:                                         # the bookshelf, the suitcase: up out of the canyon
        pts = [(AISLE_X[1], 0.0, s * AISLE_Z, 0), (200.0, 0.0, s * 190.0, 0), (250.0, None, s * 166.0, 1)]
    else:                                                # the layout: straight up over its edge
        pts = [(x, 0.0, s * AISLE_Z, 0), (x, 0.0, s * 182.0, 0), (x, None, s * 137.0, 1)]
    out = [[px, _ground(px, pz) if py is None else py, pz, leap] for px, py, pz, leap in pts]
    return out + [[x, _ground(x, z) + 0.3, z, 0]]


def _nap_solids(x: float, z: float) -> List[List[List[float]]]:
    """The cat asleep, as something to climb over: columns three units
    square, a step up from each to the next, highest in the middle."""
    n, w = 15, 3.0
    x0, z0 = x - n * w / 2.0, z - n * w / 2.0

    def top(i: int, j: int):
        cx, cz = x0 + (i + 0.5) * w, z0 + (j + 0.5) * w
        up = NAP_HIGH * min(1.0, (22.0 - math.hypot(cx - x, cz - z)) / 17.0)
        return round((_ground(cx, cz) + up) * 4.0) / 4.0 if up > 0.4 else None
    return [[[x0 + i0 * w, y - NAP_HIGH - 3.0, z0 + j0 * w], [x0 + (i1 + 1) * w, y, z0 + (j1 + 1) * w]]
            for i0, i1, j0, j1, y in cells(n, n, top)]


def _cat_data(b: ArenaArea) -> None:
    """What the cat's rules (area_rules/rail_rivals/attic.py) and the client
    want to know: her patches and the ways to them, her aisles and her beam,
    the pens, the tins; and the solids she is while she is asleep."""
    naps: Dict[str, List[Dict]] = {"a": [], "b": []}
    for q, (x, z, _y) in enumerate(_nap_spots()):
        lane, k = "ab"[q // len(NAPS)], q % len(NAPS)
        path, d = LANES[q // len(NAPS)], NAPS[k]
        tx, tz, ty = RIGS["tins"][q]
        naps[lane].append({"d": d, "p": b.at(x, _ground(x, z), z), "yaw": round(rails.at(path, d)[2], 3), "tin": b.at(tx, ty, tz),
                           "side": 1 if z > 0 else -1, "way": [b.at(px, py, pz) + [leap] for px, py, pz, leap in _cat_way(x, z, k)]})
        boxes = [[b.at(*lo), b.at(*hi)] for lo, hi in _nap_solids(x, z)]
        b.dynamics["nap_%s%d" % (lane, k)] = {"parts": [], "boxes": boxes, "on": False, "group": "nap"}
        b.mark("tin", tx, ty, tz, lane=lane, index=k)
    b.extra["cat"] = {
        "name": "Biscuit", "naps": naps, "r": NAP_R,
        "aisles": [[b.at(AISLE_X[0], 0.0, s * AISLE_Z), b.at(AISLE_X[1], 0.0, s * AISLE_Z)] for s in (-1.0, 1.0)],
        "beam": [b.at(BEAM_X, BEAM_Y, -134.0), b.at(BEAM_X, BEAM_Y, 134.0)],
        "pens": [b.at(x, _ground(x, z) + 0.4, z) for x, z in PENS],
        "yarn": [b.at(30.0, 0.0, s * 176.0) for s in (-1.0, 1.0)]}
    for x, z in PENS:
        b.mark("pen", x, _ground(x, z) + 0.6, z)


def _warm_patches(b: ArenaArea) -> None:
    """The warm patches: where the rail runs hot, four short posts and a
    painted ring so everybody knows whose spot it is -- and a tin of treats
    on a stand beside each, for when she is on yours."""
    RIGS["tins"] = [_tin_spot(LANES[k // len(NAPS)], NAPS[k % len(NAPS)], x, z) for k, (x, z, _y) in enumerate(_nap_spots())]
    for tx, tz, ty in RIGS["tins"]:
        b.box([tx, ty + 0.5, tz], [3.0, 1.0, 3.0], "#8a5a34")
        b.cyl([tx, ty + 2.4, tz], [3.0, 2.8, 3.0], "#d8322a", material="metal")
        b.cyl([tx, ty + 3.9, tz], [3.3, 0.5, 3.3], "#f6c832", material="metal")
        b.box([tx, ty + 0.03, tz], [7.6, 0.06, 7.6], "#f6c832", collide=False) if _level(tx, tz, 3.8) else None
        _keep(rect(tx - 5.0, tx + 5.0, tz - 5.0, tz + 5.0))
    for k, (x, z, y) in enumerate(_nap_spots()):
        path = LANES[k // len(NAPS)]
        d = NAPS[k % len(NAPS)]
        for s in (-1.0, 1.0):
            for a in (-15.0, 15.0):
                px, pz, _ = beside(path, d + a, s * 8.4)
                g = _ground(px, pz)
                b.box([px, g + 0.7, pz], [1.0, 1.4, 1.0], "#f08a32")
                b.box([px, g + 1.5, pz], [1.2, 0.3, 1.2], "#ffe08a", material="neon", collide=False)
        RIGS.setdefault("warm", []).append((x, y, z, rails.at(path, d)[2]))
        _keep(rect(x - NAP_R + 6.0, x + NAP_R - 6.0, z - NAP_R + 6.0, z + NAP_R - 6.0))


# =============================================================== the far end
RIDGE = 45.0                    # where the long shelf and the row along the south wall both come out
ROOM = rect(345.0, 395.0, 80.0, 135.0)           # the hollow book / the trunk, on the +z side (mirrored for the books)
ROOM_DOOR = (365.0, 375.0)
ROOM_STAIR = (349.0, 359.0)


def _end_h(x: float, z: float) -> float:
    """The bookshelf's top and the suitcase's are one shape, mirrored: the
    yard the line runs into, a bank of terraces down to the tea party, and
    the ridge at the back that the high routes come in along."""
    az = abs(z)
    if az > 222.0:
        if x < 300.0:
            return RIDGE
        if x < 350.0:
            return RIDGE - 2.0 * (math.floor((x - 300.0) / 5.0) + 1.0)
        return END_Y
    if 290.0 < x < 340.0 and az < 138.0:
        return max(1.0, END_Y - 2.0 * math.ceil((138.0 - az) / 5.0))
    return round(_profile(x) * 2.0) / 2.0


def _end_land(area: Rect, sz: float, paint) -> Relief:
    land = Relief(area, 0.0)
    land.add(_end_h)
    for i, j, x, z in land.cells():
        land.pin[j][i] = _end_h(x, z)
    path = LANE_B if sz < 0 else LANE_A
    land.pin_path(path, YS, half=7.0, blend=0.0)
    for i, j, x, z in land.cells():                                          # exactly level where the line is
        if x > 290.0 and abs(abs(z) - 150.0) < 9.0:
            land.pin[j][i] = END_Y
        elif x < 240.0 and abs(abs(z) - 112.0) < 9.0:
            land.pin[j][i] = 22.0
    r = ROOM
    for i, j, x, z in land.cells():
        az = abs(z)
        if (r[0] < x < r[1] and r[2] < az < r[3]) or (ROOM_DOOR[0] < x < ROOM_DOOR[1] and az < r[2]):
            land.hole[j][i] = True
    land.colour(lambda x, z, h: lit(paint(x, z, h), x, z))
    return land


COVERS = ("#8a3a34", "#2f5f7e", "#3a7350", "#c08a3a", "#6a4478", "#b8a888", "#2a6a72", "#a8623a")


def _books_land() -> Relief:
    def paint(x: float, z: float, h: float) -> str:
        az = abs(z)
        if az > 222.0:                                         # the row at the back, spines to the wall
            return SPINES[int((x - 235.0) // 15.0) % len(SPINES)]
        if 290.0 < x < 340.0 and az < 138.0:                   # the bank: a book to a step, two or three along it
            k = int(math.ceil((138.0 - az) / 5.0))
            return COVERS[(k * 3 + int((x - 290.0 + k * 7.0) // 25.0)) % len(COVERS)]
        i, j = (x - 235.0) / 42.0, (az - 75.0) / 49.0          # the yard: great flat volumes, each with a tooled border
        c = COVERS[(int(i) * 3 + int(j) * 5 + 1) % len(COVERS)]
        u, v = (i % 1.0) * 42.0, (j % 1.0) * 49.0
        if u < 5.0 or v < 5.0:
            return "#efe6cc"                                   # a line of page between one cover and the next
        if u < 11.0 or v < 11.0 or u > 37.0 or v > 44.0:
            return tone(c, 1.18)
        return c
    return _end_land(BOOKS, -1.0, paint)


CLOTHES = ("#e4574a", "#f6f0e0", "#45a4cc", "#f4a83c", "#5cb878", "#ec8cac", "#8c74cc", "#f7d65a")


def _case_land() -> Relief:
    def paint(x: float, z: float, h: float) -> str:
        i, j = int((x - CASE[0]) // 5.0), int((z - CASE[2]) // 5.0)
        if z > 222.0:                                          # jumpers in a row, argyle
            k = int((x - 235.0) // 25.0)
            c = CLOTHES[(k * 3 + 2) % len(CLOTHES)]
            return tone(c, 0.82) if (i + j) % 2 else c
        if 290.0 < x < 340.0 and z < 138.0:                    # the bank: folded shirts, towels, ticking
            k = int(math.ceil((138.0 - z) / 5.0))
            c = CLOTHES[(k * 5 + 1) % len(CLOTHES)]
            if k % 3 == 1:
                return "#f6f0e0" if i % 2 else c
            if k % 3 == 2:
                return tone(c, 0.86) if i % 2 else c
            return c
        # the yard: the big tartan blanket, folded once
        a, d = i % 6, j % 6
        if a == 2 and d == 2:
            return "#f7d65a"
        if a == 2 or d == 2:
            return "#f2e8d0" if (a == 2) != (d == 2) and (i + j) % 2 else "#d8a83a"
        if a in (0, 4) and d in (0, 4):
            return "#1e4a34"
        return "#2c6a48" if (a in (0, 4)) or (d in (0, 4)) else "#b8322a"
    return _end_land(CASE, 1.0, paint)


def _termini(b: ArenaArea) -> None:
    """Where the lines end: Tinsel Terminus in the suitcase, by the box the
    Christmas things live in, and Overture Halt on the bookshelf, by the
    music box."""
    for lane, s, name, colour in (("a", 1.0, "TINSEL TERMINUS", "#c8322a"), ("b", -1.0, "OVERTURE HALT", "#2f6ab0")):
        z, pz = s * 150.0, s * 165.0
        area = rect(310.0, 380.0, pz - 6.0, pz + 6.0)
        _platform(b, area, END_Y, lit("#e8c25a" if s > 0 else "#f2ead8", 345.0, pz), "#5a3a1a" if s > 0 else "#2a2622")
        for k in range(34):                          # a rule's inches; a keyboard's black notes
            x = 311.6 + k * 2.03
            if s > 0:
                b.box([x, END_Y + 1.24, pz - 4.6], [0.2, 0.06, 2.4 if k % 5 == 0 else 1.3], "#4a2e14", collide=False)
            elif k % 7 not in (2, 6):
                b.box([x, END_Y + 1.26, pz + 4.4], [1.1, 0.1, 2.4], "#26222a", collide=False)
        _steps(b, "x", 304.4, 310.0, pz - 3.0, pz + 3.0, END_Y, END_Y + 1.2, DOMINO, rise=0.7)

        def post(px, pz_, floor, height, s_=s):
            if s_ > 0:                               # candy canes
                for q in range(int(height)):
                    b.box([px, floor + q + 0.5, pz_], [1.1, 1.0, 1.1], "#f6f2ea" if q % 2 else "#d8322a")
                b.box([px, floor + int(height) + (height - int(height)) / 2.0, pz_], [1.1, height - int(height), 1.1], "#f6f2ea")
            else:                                    # clarinets
                b.box([px, floor + height / 2.0, pz_], [1.0, height, 1.0], "#2a2628")
                for q in range(4):
                    b.box([px, floor + 1.6 + q * 2.0, pz_], [1.3, 0.4, 1.3], STEEL, material="metal")
        _canopy(b, rect(316.0, 374.0, pz - 3.6, pz + 3.6), END_Y + 1.2, 9.4, "#f6f2ea" if s > 0 else "#26222a", post, colour)
        b.box([345.0, END_Y + 1.2 + 10.2 + 1.7, pz], [44.0, 3.4, 0.6], "#f6c832", decal=sign_decal(name, "#f6c832", INK, 12.9),
              r=[0.0, math.pi if s > 0 else 0.0, 0.0])
        for sx in (-1.0, 1.0):
            b.box([345.0 + sx * 21.0, END_Y + 11.5, pz], [0.8, 0.6, 0.9], "#5a3a1a")
        block(b, rect(373.6, 376.0, z - 3.4, z + 3.4), END_Y, END_Y + 3.6, "#f0a0b0" if s > 0 else "#a0d0f0")
        b.box([373.5, END_Y + 2.2, z], [0.3, 1.2, 6.4], "#ffffff")
        for q in (-1.0, 1.0):
            b.box([374.8, END_Y + 4.2, z + q * 2.4], [0.9, 1.2, 0.9], "#ff4a3a", material="neon")
        b.mark("finish", 362.0, END_Y + 0.5, z, lane=lane)
        _keep(rect(300.0, 384.0, min(z, pz) - 8.0, max(z, pz) + 8.0))
        for k, px in enumerate((324.0, 352.0, 368.0)):
            RIGS.setdefault("folk", []).append((px, END_Y + 1.2, pz + s * 1.4, 0.0 if s < 0 else math.pi, ("cheer", "wait", "clap")[k], k + 3))
    _cracker_box(b)
    _music_box(b)


def _room_shell(b: ArenaArea, sz: float, wall: str, floor: str, roof: str, trim: str) -> Rect:
    """The room inside the end of the bookshelf (the hollow book) or of the
    suitcase (the old trunk): a door at the tea party's level, a stair up
    through the roof to the terminus."""
    r = rect(ROOM[0], ROOM[1], sz * ROOM[2], sz * ROOM[3])
    zn, zf = sz * ROOM[2], sz * ROOM[3]              # near the tea party, far from it
    roof_y = END_Y
    hole = rect(ROOM_STAIR[0], ROOM_STAIR[1], sz * 102.0, zf)
    plate(b, carve(r, [hole]), roof_y, 1.4, roof, studs=True)
    lay_area = r
    block(b, lay_area, -0.38, 0.3, floor, studs=True)
    # the lining, a hand's thickness of it, on every wall
    t = 0.5
    block(b, rect(r[0], r[0] + t, r[2], r[3]), 0.3, roof_y - 1.4, wall)
    block(b, rect(r[1] - t, r[1], r[2], r[3]), 0.3, roof_y - 1.4, wall)
    for zz, gap in ((zn, ROOM_DOOR), (zf, None)):
        q = sz if zz == zn else -sz
        for a, c in (((r[0] + t, gap[0]), (gap[1], r[1] - t)) if gap else ((r[0] + t, r[1] - t),)):
            block(b, rect(a, c, zz, zz + q * t), 0.3, roof_y - 1.4, wall)
        if gap:
            block(b, rect(gap[0], gap[1], zz, zz + q * t), 11.0, roof_y - 1.4, wall)
    for x0, x1 in ((r[0] + t, r[0] + 1.3), (r[1] - 1.3, r[1] - t)):
        block(b, rect(x0, x1, r[2] + t, r[3] - t), 8.6, 9.4, trim)
    # the doorway's lintel, the thickness of the wall over it
    block(b, rect(ROOM_DOOR[0], ROOM_DOOR[1], sz * 75.0, zn), 11.0, roof_y, lit(wall, 370.0, sz * 77.0))
    block(b, rect(ROOM_DOOR[0], ROOM_DOOR[1], sz * 75.0, zn), -0.38, 0.3, floor, studs=True)
    # the stair: from beside the door up to the yard behind
    _steps(b, "z", sz * 88.0, zf, ROOM_STAIR[0] + 1.0, ROOM_STAIR[1] - 1.0, 0.3, roof_y, (trim, tone(trim, 0.88)), rise=1.6, fill=0.0)
    block(b, rect(ROOM_STAIR[1] - 1.0, ROOM_STAIR[1], sz * 102.0, zf), roof_y, roof_y + 3.0, trim)
    block(b, rect(ROOM_STAIR[0], ROOM_STAIR[0] + 1.0, sz * 102.0, zf), roof_y, roof_y + 3.0, trim)
    block(b, rect(ROOM_STAIR[0], ROOM_STAIR[1], sz * 101.0, sz * 102.0), roof_y, roof_y + 3.0, trim)
    for x in (366.0, 384.0):
        strip_light(b, x, sz * 108.0, roof_y - 1.4, 34.0, "z", WARM)
    _keep(rect(ROOM_STAIR[0] - 2.0, ROOM_STAIR[1] + 2.0, sz * 98.0, sz * 140.0))
    return r


def _spines(b: ArenaArea, face: str, at: float, lo: float, hi: float, y0: float, y1: float, rng: random.Random,
            gaps: Sequence[Tuple[float, float]] = (), titles: Sequence[str] = ()) -> None:
    """Books standing in a row, their spines proud of the face at ``at``."""
    dx, dz = {"z+": (0, 1), "z-": (0, -1), "x+": (1, 0), "x-": (-1, 0)}[face]
    along_x = dz != 0
    u, k, told = lo, rng.randrange(20), 0
    while u < hi - 1.5:
        w = min(rng.choice((3.6, 4.4, 5.2, 6.2, 7.4)), hi - u)
        if any(u + w > g0 and u < g1 for g0, g1 in gaps):
            u = max(g1 for g0, g1 in gaps if u + w > g0 and u < g1) if u + w > min(g0 for g0, _ in gaps) else u + w
            continue
        top = y1 - rng.choice((0.0, 0.8, 1.8, 2.8, 3.8))
        t = rng.choice((0.5, 0.64, 0.78))
        c = SPINES[k % len(SPINES)]
        mid = u + w / 2.0
        c = lit(c, mid if along_x else at, at if along_x else mid)
        k += 1

        def bar(a: float, d: float, ya: float, yb: float, col: str, th: float, **kw) -> None:
            if along_x:
                block(b, rect(a, d, at, at + dz * th), ya, yb, col, **kw)
            else:
                block(b, rect(at, at + dx * th, a, d), ya, yb, col, **kw)
        bar(u + 0.08, u + w - 0.08, y0, top, c, t)
        gold = "#e8c25a" if k % 3 else tone(c, 1.35)
        for yy in (y0 + 1.4, top - 2.6):
            bar(u + 0.08, u + w - 0.08, yy, yy + 0.5, gold, t + 0.08, collide=False)
        if titles and w > 5.0 and told < len(titles) and top - y0 > 11.0:
            h = top - y0 - 6.0
            poster(b, at + dx * t if not along_x else mid, (y0 + top) / 2.0 - 0.4, mid if not along_x else at + dz * t,
                   w - 1.2, h, titles[told], face, c, t=0.2)
            told += 1
        u += w


def _bookshelf(b: ArenaArea, rng: random.Random) -> None:
    """The bookcase in the corner: great flat volumes the line runs over, a
    bank of them down to the floor, the row at the back standing up to the
    long shelf -- a toy piano to play by running up and down it, a globe, a
    reading lamp, a bookworm -- and one book hollowed out."""
    land = LAND["books"]
    x0 = BOOKS[0]
    # the shelf the books stand on, seen from the canyon and from the tea party
    ruler = (-122.0, -102.0)
    _spines(b, "x-", x0, -221.0, -75.6, 1.2, 18.4, rng, titles=("attic_spine1", "attic_spine2", "attic_spine3"))
    block(b, rect(x0 - 1.3, x0, -222.0, -75.0), 0.0, 1.2, lit("#8a6038", x0, -150.0))
    block(b, rect(x0 - 1.3, x0, -222.0, ruler[0]), 18.4, 20.2, lit("#9a6c40", x0, -160.0))
    block(b, rect(x0 - 1.3, x0, ruler[1], -75.0), 18.4, 20.2, lit("#9a6c40", x0, -90.0))
    _spines(b, "z+", BOOKS[3], 235.6, 289.6, 1.2, 18.4, rng, titles=("attic_spine1", "attic_spine2"))
    block(b, rect(235.0, 290.0, BOOKS[3], BOOKS[3] + 1.3), 0.0, 1.2, lit("#8a6038", 260.0, -75.0))
    block(b, rect(235.0, 290.0, BOOKS[3], BOOKS[3] + 1.3), 18.4, 20.2, lit("#9a6c40", 260.0, -75.0))
    _spines(b, "z+", BOOKS[3], 340.6, 399.6, 0.0, 21.0, rng, gaps=((362.0, 378.0),), titles=("attic_spine3", "attic_spine1"))
    # the row at the back, over the yard: tall spines facing south
    _spines(b, "z+", -222.0, 235.6, 299.6, 24.0, 44.8, rng, titles=("attic_spine1", "attic_spine2", "attic_spine1"))
    # pages between the bank's covers
    for k in range(1, 12):
        z = -(138.0 - (k - 1) * 5.0) + 0.5
        y = END_Y - 2.0 * (k + 1)
        zf = -(135.0 - (k - 1) * 5.0)
        b.box([315.0, y + 1.05, zf + 0.06], [49.6, 1.3, 0.12], lit("#f2ead2", 315.0, z), collide=False)
    # bookends that keep the ridge up; a pencil pot and a reading lamp in the yard
    for k in range(5):
        x = 302.5 + k * 10.0
        y = land.height(x, -236.0)
        block(b, rect(x + 2.6, x + 7.4, -249.6, -246.0), y - 2.0, y + 6.0 + (k % 2) * 2.0, SPINES[(k * 3) % len(SPINES)])
    _toy_piano(b)
    _globe(b, 381.0, -228.0)
    _reading_lamp(b, 388.0, -178.0, END_Y)
    _pencil_pot(b, 300.0, -204.0, END_Y)
    # the magnifying glass left lying on the yard: a round window over a map
    x, z, y = 256.0, -92.0, _ground(256.0, -92.0)
    lay(b, rect(x - 9.0, x + 9.0, z - 8.0, z + 8.0), y, "attic_map", "#f0e2b8")
    b.add("torus", [x, y + 0.9, z], [14.0, 5.0, 14.0], BRASS, material="metal", collide=False)
    b.cyl([x, y + 0.9, z], [12.6, 0.3, 12.6], "#cfe8f4", material="glass", alpha=0.35, collide=False)
    block(b, rect(x + 7.2, x + 20.0, z - 1.1, z + 1.1), y, y + 1.8, "#5a2f1a")
    _hollow_book(b, rng)
    _keep(rect(236.0, 296.0, -106.0, -76.0))


def _hollow_book(b: ArenaArea, rng: random.Random) -> None:
    """HOW TO DUST, volume two: nobody was ever going to open it, so that is
    where Gran keeps what she keeps."""
    r = _room_shell(b, -1.0, "#f0e6c8", "#a83a34", "#7a2f2c", "#8a5a34")
    # the door is in the cover; its title over it
    for px in (ROOM_DOOR[0] - 1.2, ROOM_DOOR[1]):
        block(b, rect(px, px + 1.2, -75.0, -73.8), 0.0, 11.0, "#e8c25a")
    block(b, rect(ROOM_DOOR[0] - 1.2, ROOM_DOOR[1] + 1.2, -75.0, -73.8), 11.0, 12.2, "#e8c25a")
    poster(b, 370.0, 16.4, -75.0, 15.0, 7.4, sign_decal("HOW TO DUST VOL. 2", "#7a2f2c", "#f0cf72", 2.0), "z+", "#7a2f2c", t=0.4)
    # the edges of the pages, all round the walls, a line every couple of units
    for k in range(9):
        y = 1.4 + k * 2.4
        if 8.0 < y < 10.0:
            continue
        b.box([r[0] + 0.56, y, -107.5], [0.12, 0.3, 54.0], "#d8caa0", collide=False)
        b.box([r[1] - 0.56, y, -107.5], [0.12, 0.3, 54.0], "#d8caa0", collide=False)
        b.box([370.0, y, -134.44], [48.8, 0.3, 0.12], "#d8caa0", collide=False)
    # what she keeps: coins in piles, a key, the good biscuits, a bundle of letters
    for x, z, n, c in ((381.0, -90.0, 5, "#e8b83a"), (389.0, -97.0, 8, "#d8dce0"), (386.0, -108.0, 4, "#c8783a"),
                       (376.0, -127.0, 7, "#e8b83a"), (366.0, -128.0, 3, "#d8dce0")):
        for k in range(n):
            b.cyl([x + 0.3 * math.sin(k * 2.0), 0.3 + 0.45 + k * 0.9, z + 0.3 * math.cos(k * 1.7)], [7.0, 0.9, 7.0],
                  c if k % 2 else tone(c, 0.9), material="metal")
        y = 0.3 + n * 0.9
        lay(b, rect(x - 2.0, x + 2.0, z - 2.0, z + 2.0), y, "attic_coin", c)
        _keep(rect(x - 4.0, x + 4.0, z - 4.0, z + 4.0))
    block(b, rect(383.0, 393.0, -131.0, -118.0), 0.3, 6.0, "#c8322a", studs=True)          # the good biscuits
    poster(b, 383.0, 3.4, -124.5, 11.0, 4.4, sign_decal("THE GOOD BISCUITS", "#c8322a", "#fff0c0", 2.5), "x-", "#c8322a")
    for k, c in enumerate(("#f6f0e0", "#f0d8d8", "#f6f0e0", "#d8e4f0")):                    # letters, tied with ribbon
        block(b, rect(362.0 - 0.3 * (k % 2), 370.0 - 0.3 * (k % 2), -112.0, -106.0), 0.3 + k * 0.8, 1.1 + k * 0.8, c)
    b.box([366.0, 3.56, -109.0], [8.4, 0.12, 0.9], "#d8325a", collide=False)
    b.box([366.0, 3.58, -109.0], [0.9, 0.16, 6.2], "#d8325a", collide=False)
    # the key, hung on the wall
    b.add("torus", [r[1] - 0.8, 17.4, -116.0], [5.0, 2.4, 5.0], BRASS, r=[0.0, 0.0, math.pi / 2.0], material="metal", collide=False)
    b.box([r[1] - 0.8, 12.6, -116.0], [0.6, 5.4, 1.0], BRASS, material="metal")
    b.box([r[1] - 0.8, 10.6, -114.9], [0.6, 0.8, 1.6], BRASS, material="metal")
    b.box([r[1] - 0.8, 12.0, -114.9], [0.6, 0.8, 1.6], BRASS, material="metal")
    poster(b, 372.0, 15.6, -134.5, 13.0, 8.0, "attic_photo1", "z+", "#3a2a20", t=0.4)
    poster(b, 387.0, 15.6, -134.5, 11.0, 7.0, "attic_photo2", "z+", "#3a2a20", t=0.4)


def _toy_piano(b: ArenaArea) -> None:
    """A toy piano with its back to the row of books: its keys go down under
    whoever runs along them, and sound (the client's: attic_piano)."""
    y = _ground(260.0, -205.0)
    y = min(y, _ground(240.0, -205.0), _ground(292.0, -205.0))
    body = rect(242.0, 290.0, -219.0, -203.0)
    c = "#d8402e"
    block(b, body, y - 0.6, y + 14.0, c)
    block(b, rect(240.6, 291.4, -220.0, -202.0), y + 14.0, y + 15.2, tone(c, 0.8), studs=True)
    block(b, rect(242.0, 290.0, -203.0, -196.0), y - 0.6, y + 3.6, tone(c, 0.92))
    for x0 in (242.0, 288.0):
        block(b, rect(x0, x0 + 2.0, -203.0, -195.6), y + 3.6, y + 5.6, c)
    poster(b, 266.0, y + 11.7, -203.0, 24.0, 3.6, sign_decal("PLINKETY PLONK", c, "#ffe08a", 6.6), "z+", c)
    poster(b, 266.0, y + 7.0, -203.0, 13.0, 4.6, "attic_sheet", "z+", "#fffaf0")
    # a step up at each end, a book
    for x0, x1 in ((236.6, 242.0), (290.0, 295.4)):
        block(b, rect(x0, x1, -203.0, -196.0), y - 0.6, y + 1.8, "#3a7350" if x0 < 250 else "#2f5f7e", studs=True)
    RIGS["piano"] = (244.4, y + 3.6, -199.4, 21, 2.08)
    _keep(rect(235.0, 298.0, -221.0, -190.0))


def _globe(b: ArenaArea, x: float, z: float) -> None:
    """The globe: its stand is here, the world on it turns (attic_globe)."""
    y = _ground(x, z)
    b.cyl([x, y + 1.0, z], [18.0, 2.0, 18.0], "#5a3018")
    b.cyl([x, y + 2.4, z], [12.0, 0.8, 12.0], BRASS, material="metal")
    b.cyl([x, y + 5.0, z], [2.0, 5.0, 2.0], BRASS, material="metal")
    b.sphere([x, y + 20.0, z], [25.0, 25.0, 25.0], "#2f78b8")
    RIGS["globe"] = (x, y + 20.0, z, 26.0)
    _keep(rect(x - 14.0, x + 14.0, z - 14.0, z + 14.0))


def _reading_lamp(b: ArenaArea, x: float, z: float, y: float) -> None:
    """A brass reading lamp, bent over the yard."""
    b.cyl([x, y + 0.8, z], [13.0, 1.6, 13.0], BRASS, material="metal")
    block(b, rect(x - 1.0, x + 1.0, z - 1.0, z + 1.0), y + 1.6, y + 34.0, BRASS, material="metal")
    b.box([x - 9.0, y + 34.8, z], [20.0, 1.6, 1.6], BRASS, material="metal")
    b.cone([x - 19.0, y + 32.0, z], [15.0, 8.0, 15.0], "#2a7a58", collide=False)
    b.cyl([x - 19.0, y + 28.3, z], [11.0, 0.8, 11.0], "#ffeeb0", material="neon", collide=False)
    _keep(rect(x - 8.0, x + 8.0, z - 8.0, z + 8.0))


def _pencil_pot(b: ArenaArea, x: float, z: float, y: float) -> None:
    b.cyl([x, y + 5.0, z], [10.0, 10.0, 10.0], "#3a8a9a")
    b.cyl([x, y + 9.0, z], [10.2, 1.0, 10.2], "#f6ecd2")
    b.cyl([x, y + 2.0, z], [10.2, 1.0, 10.2], "#f6ecd2")
    for k, c in enumerate(("#e8b83a", "#d8402e", "#3a8a4a", "#8a5ac0", "#e8e0d0")):
        a = k * 1.26
        px, pz = x + math.cos(a) * 2.4, z + math.sin(a) * 2.4
        b.box([px + math.cos(a) * 1.2, y + 15.0, pz + math.sin(a) * 1.2], [1.3, 15.0 - k % 3, 1.3], c,
              r=[math.sin(a) * 0.16, 0.0, -math.cos(a) * 0.16], collide=False)
    _keep(rect(x - 7.0, x + 7.0, z - 7.0, z + 7.0))


def _music_box(b: ArenaArea) -> None:
    """Overture Halt's station house is a music box with its lid up: the
    drum turning in the comb (attic_musicbox), a dancer going round on top
    of it, a way through from end to end."""
    y = END_Y
    a = rect(320.0, 380.0, -195.0, -175.0)
    c, gold = "#2a5a6a", "#e8c25a"
    room_walls(b, a, 1.4, y, y + 11.0, c, doors={"x-": [(-190.0, -180.0, y + 9.4)], "x+": [(-190.0, -180.0, y + 9.4)],
                                                 "z+": [(344.0, 356.0, y + 9.4)]})
    block(b, rect(a[0] + 1.4, a[1] - 1.4, a[2] + 1.4, a[3] - 1.4), y, y + 0.35, "#a82f4a", studs=True)
    for r in (rect(a[0] - 0.5, a[1] + 0.5, a[2] - 0.5, a[2] + 1.4), rect(a[0] - 0.5, a[1] + 0.5, a[3] - 1.4, a[3] + 0.5),
              rect(a[0] - 0.5, a[0] + 1.4, a[2] + 1.4, a[3] - 1.4), rect(a[1] - 1.4, a[1] + 0.5, a[2] + 1.4, a[3] - 1.4)):
        block(b, r, y + 11.0, y + 12.0, gold)
    for px in (a[0] + 6.0, a[0] + 18.0, a[1] - 18.0, a[1] - 6.0):
        poster(b, px, y + 5.4, a[3], 7.0, 7.0, "attic_rosette", "z+", c)
    # the lid, up at the back, a mirror in it
    b.box([350.0, y + 23.0, -198.0], [61.0, 24.0, 1.4], c, collide=False, r=[-0.24, 0.0, 0.0])
    b.box([350.0, y + 23.0, -197.0], [54.0, 18.0, 0.5], "#bfe0ea", collide=False, r=[-0.24, 0.0, 0.0], decal="attic_glass")
    for sx in (-1.0, 1.0):
        b.box([350.0 + sx * 24.0, y + 11.8, -195.4], [4.0, 1.2, 1.6], gold, material="metal")
    # a stage across the middle for the dancer, held up on the drum's frame
    for px in (333.0, 367.0):
        block(b, rect(px - 1.0, px + 1.0, -193.6, -191.4), y + 0.35, y + 8.4, gold, material="metal")
    RIGS["musicbox"] = (350.0, y + 5.0, -191.0, 30.0)
    RIGS["dancer"] = (350.0, y + 12.0, -190.0)
    b.cyl([350.0, y + 11.2, -190.0], [9.0, 1.4, 9.0], gold)
    block(b, rect(348.9, 351.1, -191.1, -188.9), y + 0.35, y + 10.5, gold, material="metal")
    b.box([350.0, y + 10.2, -176.7], [30.0, 0.5, 0.6], "#ffe6b0", material="neon")
    for px in (330.0, 370.0):
        b.box([px, y + 10.2, -193.3], [12.0, 0.5, 0.6], "#ffe6b0", material="neon")
    _keep(rect(a[0] - 4.0, a[1] + 4.0, a[2] - 6.0, a[3] + 4.0))


def _suitcase(b: ArenaArea, rng: random.Random) -> None:
    """The suitcase, open and half packed: a tartan blanket for a station
    yard, folded shirts down to the floor, jumpers along the back, its lid
    up against the roof; and the old trunk at the end of it."""
    x0 = CASE[0]
    leather, dark = "#b0703c", "#7a4622"
    ruler = (102.0, 122.0)
    # its side to the canyon and its front: leather, stitched, strapped
    for za, zb in ((75.0, 222.0),):
        block(b, rect(x0 - 1.0, x0, za, zb), 0.0, 20.4, lit(leather, x0, 150.0))
    block(b, rect(x0 - 1.6, x0, 75.0, ruler[0]), 20.4, 22.0, lit(dark, x0, 90.0))
    block(b, rect(x0 - 1.6, x0, ruler[1], 222.0), 20.4, 22.0, lit(dark, x0, 170.0))
    block(b, rect(x0 - 1.6, x0 - 1.0, 75.0, 222.0), 0.0, 1.4, lit(dark, x0, 150.0))
    for k in range(28):
        z = 78.0 + k * 5.2
        for yy in (2.6, 18.6):
            b.box([x0 - 1.06, yy, z], [0.12, 0.3, 2.6], "#f2dca8", collide=False)
    for z in (92.0, 136.0, 200.0):
        block(b, rect(x0 - 1.7, x0 - 1.0, z - 2.6, z + 2.6), 1.4, 20.4, lit("#5a3018", x0, z))
        block(b, rect(x0 - 2.2, x0 - 1.7, z - 3.4, z + 3.4), 8.4, 13.4, BRASS, material="metal")
        b.box([x0 - 2.24, 10.9, z], [0.1, 2.6, 4.2], "#5a3018", collide=False)
    for z, y, w, h, dec in ((82.6, 11.0, 9.0, 9.0, "attic_sticker1"), (102.0, 10.6, 11.0, 8.0, "attic_sticker2"),
                            (116.0, 11.6, 10.0, 10.0, "attic_sticker3"), (152.0, 10.0, 12.0, 9.0, "attic_sticker1"),
                            (170.0, 12.0, 10.0, 10.0, "attic_sticker1"), (184.0, 9.4, 11.0, 8.0, "attic_sticker2"),
                            (212.0, 11.0, 10.0, 9.0, "attic_sticker3")):
        poster(b, x0 - 1.0, y, z, w, h, dec, "x-", leather, t=0.14)
    front = CASE[2]
    block(b, rect(235.0, 290.0, front - 1.0, front), 0.0, 20.4, lit(leather, 260.0, 75.0))
    block(b, rect(235.0, 290.0, front - 1.6, front), 20.4, 22.0, lit(dark, 260.0, 75.0))
    for k in range(10):
        for yy in (2.6, 18.6):
            b.box([238.0 + k * 5.4, yy, front - 1.06], [2.6, 0.3, 0.12], "#f2dca8", collide=False)
    poster(b, 252.0, 11.0, front - 1.0, 13.0, 10.0, "attic_sticker1", "z-", leather, t=0.14)
    poster(b, 274.0, 10.6, front - 1.0, 12.0, 9.0, "attic_sticker2", "z-", leather, t=0.14)
    for z in (73.4, 222.0):
        block(b, rect(x0 - 2.4, x0 + 1.0, z, z + 1.6) if z > 100 else rect(x0 - 2.4, x0 + 1.0, z - 0.8, z + 0.6), 0.0, 23.0, BRASS, material="metal")
    # the jumpers' edge over the yard: sleeves and ribbing down the face
    for k in range(5):
        x = 235.0 + k * 13.0
        c = CLOTHES[(int(k * 13.0 // 25.0) * 3 + 2) % len(CLOTHES)]
        block(b, rect(x + 0.4, x + 12.6, 221.2, 222.0), 43.0, 44.84, tone(c, 1.12))
        block(b, rect(x + 2.0, x + 5.4, 220.8, 222.0), 25.0 + k % 3 * 4.0, 43.0, tone(c, 0.9))
        b.box([x + 9.0, 38.0, 221.7], [4.0, 1.0, 0.7], CREAM, collide=False)
    # the lid, up against the roof, its lining and the elastic pocket
    lid = lit("#a86a38", 320.0, 250.0)
    block(b, rect(236.0, 399.0, 247.4, 250.0), RIDGE, 71.0, lid)
    b.box([317.5, 58.0, 247.3], [150.0, 24.0, 0.2], "#e8d2b0", collide=False)
    for k in range(15):
        b.box([247.5 + k * 10.0, 58.0, 247.18], [4.6, 24.0, 0.1], "#d8b48e", collide=False)
    block(b, rect(350.0, 399.0, 247.4, 250.0), END_Y, RIDGE, lid)
    block(b, rect(300.0, 350.0, 247.4, 250.0), RIDGE - 20.0, RIDGE, lid)
    b.box([318.0, 51.0, 246.9], [120.0, 10.0, 0.6], "#c89a68")
    b.box([318.0, 56.4, 246.7], [122.0, 1.0, 0.8], "#8a5a34")
    for k, dec in enumerate(("attic_sticker2", "attic_sticker3", "attic_photo3", "attic_sticker2")):
        b.box([272.0 + k * 29.0, 57.4, 246.6], [13.0, 9.0, 0.24], "#ffffff", collide=False, decal=dec,
              r=[0.0, math.pi, 0.08 * (k % 3 - 1)])
    # rolled socks in the yard, a tie down the bank for a carpet, the wash bag
    for x, z, c in ((246.0, 196.0, "#e8b03a"), (258.0, 201.0, "#3a8a9a"), (249.0, 208.0, "#d85a8a"), (272.0, 206.0, "#7a5ac0")):
        y = _ground(x, z)
        b.cyl([x, y + 3.2, z], [6.4, 10.0, 6.4], c, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        block(b, rect(x - 2.7, x + 2.7, z - 4.6, z + 4.6), y, y + 5.8, tone(c, 0.94), alpha=0.0)
        for q in (-3.4, 0.0, 3.4):
            b.cyl([x, y + 3.2, z + q], [6.7, 1.2, 6.7], tone(c, 1.3), r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        _keep(rect(x - 5.0, x + 5.0, z - 6.0, z + 6.0))
    for k in range(1, 12):
        z = 135.0 - (k - 1) * 5.0
        y = END_Y - 2.0 * k
        b.box([328.0, y + 0.05, z + 2.5], [9.0, 0.1, 5.0], "#2a3a7a", collide=False)
        b.box([328.0, y + 0.12, z + 2.5], [2.2, 0.08, 5.0], "#e8c25a", collide=False)
        b.box([328.0, y - 1.0, z - 0.05], [9.0, 2.0, 0.14], "#22306a", collide=False)
    _christmas_box(b, rng)
    _trunk(b, rng)
    _keep(rect(236.0, 296.0, 76.0, 106.0))


def _trunk(b: ArenaArea, rng: random.Random) -> None:
    """The old trunk: the dressing-up things, a gramophone horn, medals,
    somebody's diving helmet."""
    r = _room_shell(b, 1.0, "#9a2f3e", "#6a4a7a", "#6a4426", "#c89a5a")
    wood = "#7a4a28"
    front = 75.0
    for xa, xb in ((340.0, ROOM_DOOR[0]), (ROOM_DOOR[1], 400.0)):
        block(b, rect(xa, xb, front - 1.0, front), 0.0, 23.0, lit(wood, 370.0, front))
    block(b, rect(ROOM_DOOR[0], ROOM_DOOR[1], front - 1.0, front), 11.0, 23.0, lit(wood, 370.0, front))
    for x in (343.0, 361.0, 379.0, 397.0):
        block(b, rect(x - 1.2, x + 1.2, front - 1.8, front - 1.0), 0.0, 25.3, BRASS, material="metal")
        for yy in (2.0, 8.0, 14.0, 20.0):
            b.box([x, yy, front - 1.9], [1.0, 1.0, 0.24], "#f0d080", material="metal", collide=False)
    block(b, rect(340.0, 400.0, front - 1.5, front), 23.0, 25.0, lit(tone(wood, 0.8), 370.0, front))
    poster(b, 370.0, 17.0, front - 1.0, 14.0, 7.0, sign_decal("DRESSING UP", "#f2e2bc", "#5a2f1a", 2.0), "z-", "#f2e2bc", t=0.4)
    # quilted lining: buttons in diamonds
    for k in range(6):
        for q in range(4):
            yy = 3.0 + q * 5.6
            if 8.0 < yy < 10.0:
                yy += 1.6
            b.box([r[1] - 0.6, yy, 85.0 + k * 9.0 + (q % 2) * 4.0], [0.24, 0.9, 0.9], "#e8c25a", collide=False)
            b.box([r[0] + 0.6, yy, 85.0 + k * 9.0 + (q % 2) * 4.0], [0.24, 0.9, 0.9], "#e8c25a", collide=False)
    # costumes on a rail, from wall to wall
    block(b, rect(362.0, 363.0, 128.0, 134.5), 0.3, 17.0, "#8a8e94", material="metal")
    block(b, rect(393.0, 394.0, 128.0, 134.5), 0.3, 17.0, "#8a8e94", material="metal")
    b.box([378.0, 16.4, 131.0], [30.0, 0.7, 0.7], "#aab0b8", material="metal")
    for k, (c, c2) in enumerate((("#2a4a9a", "#e8c25a"), ("#d8325a", "#f6ecd2"), ("#3a8a4a", "#d8402e"), ("#f0a030", "#7a3a8a"),
                                 ("#26242e", "#e8e2d8"), ("#8a5ac0", "#f7d65a"))):
        x = 366.5 + k * 4.6
        block(b, rect(x - 1.4, x + 1.4, 128.6, 133.4), 5.4, 14.6, c)
        block(b, rect(x - 1.6, x + 1.6, 128.2, 133.8), 3.6, 5.4, c2)
        b.box([x, 15.4, 131.0], [0.5, 1.8, 2.0], "#c8ccd0")
        b.box([x, 11.0, 128.5], [1.2, 5.0, 0.3], c2, collide=False)
    # hats in a heap, a chest of medals, the helmet
    for x, z, c in ((383.0, 88.0, "#d8402e"), (389.0, 95.0, "#26242e"), (381.0, 98.0, "#e8b83a")):
        b.cyl([x, 0.7, z], [8.0, 0.8, 8.0], c)
        b.cyl([x, 3.0, z], [5.0, 4.0, 5.0], c)
        b.cyl([x, 1.6, z], [5.3, 1.0, 5.3], "#f6ecd2", collide=False)
        _keep(rect(x - 5.0, x + 5.0, z - 5.0, z + 5.0))
    block(b, rect(381.0, 393.0, 106.0, 118.0), 0.3, 4.6, "#5a3a7a", studs=True)
    lay(b, rect(382.0, 392.0, 107.0, 117.0), 4.6, "attic_coin", "#5a3a7a")
    b.sphere([364.0, 4.6, 124.0], [8.6, 8.6, 8.6], "#c88a3a", material="metal")
    b.cyl([364.0, 0.9, 124.0], [9.0, 1.2, 9.0], "#b87a30", material="metal")
    b.cyl([364.0, 5.0, 119.7], [4.4, 0.8, 4.4], "#8ad0d8", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    b.add("torus", [364.0, 5.0, 119.6], [5.2, 2.6, 5.2], "#e8c25a", r=[math.pi / 2.0, 0.0, 0.0], material="metal", collide=False)


def _cracker_box(b: ArenaArea) -> None:
    """Tinsel Terminus's station house: the box last year's crackers came
    in -- and the jokes that were in them, pinned up inside."""
    y = END_Y
    a = rect(320.0, 380.0, 175.0, 195.0)
    c = "#1e6a48"
    room_walls(b, a, 1.4, y, y + 11.0, c, doors={"x-": [(180.0, 190.0, y + 9.4)], "x+": [(180.0, 190.0, y + 9.4)],
                                                 "z-": [(344.0, 356.0, y + 9.4)]})
    block(b, rect(a[0] + 1.4, a[1] - 1.4, a[2] + 1.4, a[3] - 1.4), y, y + 0.35, "#c8322a", studs=True)
    slab(b, a, y + 12.0, 1.0, "#f2ead8", studs=True)
    for px in (325.0, 334.0, 366.0, 375.0):
        poster(b, px, y + 5.4, a[2], 7.0, 7.0, "attic_rosette", "z-", c)
    poster(b, 350.0, y + 10.4, a[2], 22.0, 2.0, sign_decal("6 NOVELTY CRACKERS", "#e8c25a", "#7a1f1a", 11.0), "z-", "#e8c25a", t=0.3)
    # the crackers themselves, lying along the lid
    for k, (col, frill) in enumerate((("#d8322a", "#f6d86a"), ("#2f8a4a", "#f6ecd2"), ("#8a4ac0", "#f6d86a"), ("#e8a02a", "#d8322a"))):
        x = 327.5 + k * 15.0
        b.cyl([x, y + 14.4, 185.0], [4.8, 9.0, 4.8], col, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        block(b, rect(x - 2.0, x + 2.0, 180.6, 189.4), y + 12.0, y + 16.4, tone(col, 0.9), alpha=0.0)
        for s in (-1.0, 1.0):
            b.cyl([x, y + 14.4, 185.0 + s * 5.4], [2.4, 1.8, 2.4], frill, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
            b.cyl([x, y + 14.4, 185.0 + s * 7.6], [4.6, 2.6, 4.6], col, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        b.cyl([x, y + 14.4, 185.0], [5.0, 1.6, 5.0], frill, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    # inside: last year's jokes, a paper hat, a set of tiny screwdrivers
    for x, text in ((331.0, "WHY DID THE ENGINE CROSS THE QUILT? IT WAS ON A SEAM"), (350.0, "WHAT DO YOU CALL A CAT ON THE LINE? LATE"),
                    (369.0, "KNOCK KNOCK. WHO'S THERE? MICE. MICE WHO? MICE TO MEET YOU")):
        poster(b, x, y + 5.6, a[3] - 1.4, 15.0, 6.6, sign_decal(text, "#fffaf0", "#3a2a5a", 2.27), "z-", "#fffaf0")
    for k in range(7):
        ang = k * math.tau / 7.0
        b.box([331.0 + math.cos(ang) * 3.0, y + 1.5, 187.0 + math.sin(ang) * 3.0], [2.0, 2.4, 0.3], "#e85a9a", collide=False,
              r=[0.0, math.pi / 2.0 - ang, 0.0])
    for px in (332.0, 368.0):
        strip_light(b, px, 185.0, y + 11.0, 16.0, "x", "#ffe6b0")
    _keep(rect(a[0] - 4.0, a[1] + 4.0, a[2] - 4.0, a[3] + 4.0))
    # the tree beside it, a bottle brush in a cotton reel, its lights the client's
    _brush_tree(b, 393.0, 208.0, END_Y, 4.6, "#1f7a48", lights=True)
    RIGS.setdefault("tinsel", []).append([(322.0, y + 13.2, 175.0), (350.0, y + 13.2, 175.0), 7])
    RIGS["tinsel"].append([(350.0, y + 13.2, 175.0), (378.0, y + 13.2, 175.0), 7])


def _christmas_box(b: ArenaArea, rng: random.Random) -> None:
    """The box the Christmas things live in, its flaps open, tinsel and
    baubles spilling out into the suitcase."""
    y = _ground(320.0, 208.0)
    a = rect(302.0, 340.0, 200.0, 219.0)
    c = CARD
    room_walls(b, a, 1.0, y, y + 12.0, c, doors={"z-": [(312.0, 326.0, y + 13.0)]})
    for r, turn in ((rect(a[0] - 7.0, a[0], a[2], a[3]), 0.5), (rect(a[1], a[1] + 7.0, a[2], a[3]), -0.5)):
        b.box([(r[0] + r[1]) / 2.0 + (0.8 if turn > 0 else -0.8), y + 10.4, 209.5], [8.0, 0.6, 19.0], CARD_DARK,
              r=[0.0, 0.0, turn], collide=False)
    poster(b, 306.8, y + 6.4, a[2], 9.0, 6.0, sign_decal("XMAS DECS", CARD, "#7a1f1a", 1.5), "z-", c)
    poster(b, 333.0, y + 6.4, a[2], 12.0, 6.0, sign_decal("(NOT THE FAIRY - SHE BITES)", CARD, "#3a2a20", 2.0), "z-", c)
    for x, z, d, col in ((307.0, 213.0, 8.0, "#d8322a"), (316.0, 214.0, 7.0, "#e8b83a"), (333.0, 212.0, 9.0, "#3a7ad0"), (325.0, 214.4, 6.0, "#2f9a5a")):
        b.sphere([x, y + d / 2.0, z], [d, d, d], col, material="metal")
        b.cyl([x, y + d + 0.3, z], [1.6, 1.2, 1.6], BRASS, material="metal")
    for x, z, d, col in ((296.0, 196.0, 7.0, "#8a4ac0"), (289.0, 203.0, 6.0, "#d8322a"), (346.0, 199.4, 6.4, "#e8b83a")):
        gy = _ground(x, z)
        b.sphere([x, gy + d / 2.0 - 0.2, z], [d, d, d], col, material="metal")
        b.cyl([x, gy + d + 0.1, z], [1.6, 1.2, 1.6], BRASS, material="metal")
        _keep(rect(x - 5.0, x + 5.0, z - 5.0, z + 5.0))
    _keep(rect(a[0] - 8.0, a[1] + 8.0, a[2] - 6.0, a[3] + 2.0))


def _brush_tree(b: ArenaArea, x: float, z: float, y: float, s: float, c: str, lights: bool = False) -> None:
    """A tree made from a bottle brush: a wire up the middle, rings of
    bristle, stood in a cotton reel."""
    b.cyl([x, y + 0.5 * s, z], [1.5 * s, 1.0 * s, 1.5 * s], "#c8a068")
    b.cyl([x, y + 1.15 * s, z], [1.8 * s, 0.3 * s, 1.8 * s], "#d8b47c")
    for k in range(5):
        w = (3.6 - k * 0.66) * s
        b.cone([x, y + (2.1 + k * 0.92) * s, z], [w, 1.5 * s, w], c if k % 2 else tone(c, 1.14), collide=False)
    b.cyl([x, y + 6.7 * s, z], [0.24 * s, 0.9 * s, 0.24 * s], STEEL, material="metal", collide=False)
    if lights:
        RIGS.setdefault("tree", []).append((x, y, z, s))
    _keep(rect(x - 1.2 * s, x + 1.2 * s, z - 1.2 * s, z + 1.2 * s))


# ================================================================ the mountain
STAIR_S = (-82.0, -75.0)        # the stair up its south face, between the foot and the ledge
SPAN_X = (-156.0, -148.0)       # where both high roads leave the west end: north off the ledge, south off the shoebox lid


def _portal(b: ArenaArea, x: float, out: float, zc: float, half: float, y: float, top: float, c: str, name: str,
            sign_c: str = "#f2e2bc") -> None:
    """A tunnel mouth: two piers of blocks, an arch of them, a name."""
    xa, xb = (x, x + out * 2.0)
    for s in (-1.0, 1.0):
        z0, z1 = zc + s * half, zc + s * (half + 2.6)
        n = int((top - y) // 3.2)
        for k in range(n + 1):
            y0, y1 = y + k * 3.2, min(top, y + (k + 1) * 3.2)
            if y1 - y0 < 0.2:
                continue
            block(b, rect(xa, xb + (0.4 * out if k % 2 else 0.0), z0, z1), y0, y1, c if k % 2 else tone(c, 0.88))
    n = 7
    w = (2 * half + 5.2) / n
    for k in range(n):
        z0 = zc - half - 2.6 + k * w
        lift = 1.6 * (1.0 - abs(k - 3) / 3.0)
        block(b, rect(xa, xb + (0.5 * out if k % 2 else 0.2 * out), z0, z0 + w), top, top + 3.0 + lift, tone(c, 1.08) if k % 2 else c)
    poster(b, xb + 0.5 * out, top + 1.9, zc, 13.0, 2.6, sign_decal(name, sign_c, INK, 5.0), "x+" if out > 0 else "x-", sign_c, t=0.4)


def _fence(b: ArenaArea, axis: str, at: float, lo: float, hi: float, y: float, gaps: Sequence[Tuple[float, float]] = (),
           post: str = "#e8cfa0", rope: str = "#c8322a", every: float = 6.0) -> None:
    """Matchsticks and thread along an edge nobody should step off: the
    posts and the rail are solid, and low enough to hop."""
    n = max(1, int(round((hi - lo) / every)))
    step = (hi - lo) / n
    for i in range(n + 1):
        u = lo + i * step
        if any(g0 - 0.2 < u < g1 + 0.2 for g0, g1 in gaps):
            continue
        x, z = (at, u) if axis == "z" else (u, at)
        _match(b, x, z, y, 2.6, 0.7)
    for i in range(n):
        a, c = lo + i * step + 0.35, lo + (i + 1) * step - 0.35
        if any(a < g1 and c > g0 for g0, g1 in gaps):
            continue
        r = rect(at - 0.15, at + 0.15, a, c) if axis == "z" else rect(a, c, at - 0.15, at + 0.15)
        block(b, r, y + 1.7, y + 2.2, rope)


def _mountain(b: ArenaArea, rng: random.Random) -> None:
    """Mount Papier: chicken wire, newspaper and flour paste, painted from
    the south and never finished on the west.  The line goes under it, a
    stair climbs its face to a ledge, and it is hollow."""
    zc = (BORE[2] + 1.0 + BORE[3] - 2.0) / 2.0                 # the bore as it is cut, in whole cells: -120 to -105
    _portal(b, -185.0, -1.0, zc, 7.42, 16.6, 32.4, "#b8a890", "MOUNT PAPIER TUNNEL")
    _portal(b, -105.0, 1.0, zc, 7.42, 17.6, 32.4, "#a8988a", "MOUNT PAPIER TUNNEL")
    # props of matchwood along the bore, a lamp on every other
    for k, x in enumerate((-182.0, -174.0, -116.0, -108.0)):
        for z in (-119.6, -105.4):
            block(b, rect(x - 0.5, x + 0.5, z - 0.4, z + 0.4), 17.0, 32.0, "#c8a068")
        block(b, rect(x - 0.6, x + 0.6, -120.0, -105.0), 32.0, CEIL, "#b08850")
    for x in (-178.0, -112.0):
        strip_light(b, x, zc, CEIL, 7.0, "x", "#ffdf9a")
    # the hollow: pasted newspaper walls, wire showing, a glue pot, lamps
    for x, z, w, dec, face in ((-170.0, -101.0, 9.0, "attic_news1", "x+"), (-170.0, -126.5, 11.0, "attic_news2", "x+"),
                               (-120.0, -99.5, 8.0, "attic_news1", "x-"), (-120.0, -130.0, 13.0, "attic_news1", "x-"),
                               (-153.0, -95.0, 12.0, "attic_news2", "z-"), (-134.0, -95.0, 12.0, "attic_news1", "z-"),
                               (-131.0, -140.0, 12.0, "attic_news1", "z+")):
        poster(b, x, 26.2, z, w, w * 0.86, dec, face, NEWS, t=0.16)
    for x, z in ((-163.0, -99.0), (-127.0, -99.0), (-127.0, -134.0), (-146.0, -126.0)):
        b.box([x, 31.4, z], [0.3, 3.4, 0.3], "#2a2622", collide=False)
        b.cone([x, 29.6, z], [4.6, 1.6, 4.6], "#2f6e4c", collide=False)
        b.box([x, 28.9, z], [2.2, 0.7, 2.2], "#ffe9a8", material="neon", collide=False)
    # crystals grown in a jar, all colours, in the corners
    for x, z, h, c in ((-166.4, -97.4, 7.0, "#5ad0e0"), (-163.6, -96.6, 4.6, "#8ae0f0"), (-123.0, -97.0, 6.0, "#e07ad8"),
                       (-125.6, -96.4, 3.8, "#f0a8e8"), (-122.2, -137.6, 8.0, "#7ae08a"), (-125.0, -138.4, 5.0, "#b0f0a8")):
        b.box([x, 17.5 + h / 2.0, z], [1.7, h, 1.7], c, material="neon")
        b.box([x + 0.9, 17.5 + h * 0.3, z + 0.7], [1.1, h * 0.6, 1.1], tone(c, 0.85), material="neon")
    _keep(rect(-170.0, -120.0, -140.0, -95.0))
    x, z = -130.0, -128.0
    b.cyl([x, 20.5, z], [7.0, 6.0, 7.0], "#f2ead8")                                        # the pot of paste, its brush
    b.cyl([x, 23.6, z], [6.0, 0.3, 6.0], "#fffdf2", collide=False)
    poster(b, x, 20.4, z + 3.0, 4.4, 3.0, sign_decal("GLUE", "#f2ead8", "#c8322a", 1.5), "z+", "#f2ead8")
    b.box([x + 1.2, 27.0, z], [0.9, 8.0, 0.9], "#c8a068", r=[0.0, 0.0, -0.24], collide=False)
    # a truck of sequins on a bit of spare track
    block(b, rect(-140.0, -133.0, -101.6, -97.6), 17.9, 21.0, "#5a6068", material="metal")
    lay(b, rect(-139.6, -133.4, -101.2, -98.0), 21.0, "attic_sequins", "#e8c25a")
    for sx in (-138.4, -134.6):
        for sz in (-101.9, -97.3):
            b.cyl([sx, 18.3, sz], [1.6, 0.5, 1.6], "#2a2826", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    # the stair down to the underboard, its hole trimmed
    m = MINE
    for r in (rect(-170.0, -168.0, m[2], m[3]), rect(-142.0, -140.0, m[2], m[3]), rect(-170.0, -140.0, m[3], -130.0)):
        block(b, r, TOP, 17.5, "#c8a068", studs=True)
    _steps(b, "x", m[0], m[1], m[2], m[3], 0.0, 17.5, ("#b08850", "#a07840"), rise=1.5, fill=-0.3)
    _fence(b, "x", -130.6, -169.0, -141.0, 17.5)
    # up the south face: a stair of folded card, a handrail of matches
    n = 17
    _steps(b, "x", -117.0, -175.0, STAIR_S[0], STAIR_S[1], 17.5, LEDGE, (PLASTER, "#e6dfcf", "#dcd6c6"), rise=1.6, fill=TOP + 1.0)
    for k in range(0, n, 2):
        x = -117.0 - (k + 0.5) * 58.0 / n
        y = 17.5 + (k + 1) * 26.5 / n
        _match(b, x, STAIR_S[1] - 0.5, y, 2.6, 0.7)
    # the ledge round the back, fenced where it is a long way down
    _fence(b, "z", -184.4, -149.0, -79.0, LEDGE)
    _fence(b, "x", -149.4, -184.0, -129.0, LEDGE, gaps=((SPAN_X[0], SPAN_X[1]),))
    _fence(b, "x", -75.5, -184.0, -176.0, LEDGE)
    # the west face over the quilt was only ever newspaper
    for y, z, w, dec in ((26.0, -92.0, 13.0, "attic_news1"), (37.6, -99.0, 12.0, "attic_news2"), (27.0, -80.0, 9.0, "attic_news1"),
                         (38.4, -84.0, 11.0, "attic_news1"), (39.4, -113.0, 9.0, "attic_news1"), (27.0, -132.0, 12.0, "attic_news2"),
                         (38.0, -128.0, 11.0, "attic_news1"), (30.0, -144.0, 10.0, "attic_news1")):
        poster(b, -185.0, y, z, w, w * 0.84, dec, "x-", NEWS, t=0.14)
    for z in (-88.0, -104.0, -122.0, -139.0):                                             # chicken wire where the paste gave out
        b.box([-185.05, 41.6, z], [0.12, 3.6, 5.0], "#8a9298", material="metal", collide=False)
    # the summit: cotton-wool snow, a flag that is Gran's hanky, two climbers' tent
    top = max(land_top for (_i, _j), (_c, land_top) in LAND["board"].roof.items())
    sx, sz = -147.5, -117.5
    b.box([sx, top + 6.0, sz], [0.6, 12.0, 0.6], "#e8cfa0")
    RIGS["hanky"] = (sx, top + 10.4, sz)
    for k, (dx, dz, d) in enumerate(((-8.0, 4.0, 7.0), (6.0, -6.0, 8.0), (9.0, 5.0, 6.0), (-3.0, -9.0, 6.0))):
        gx, gz = sx + dx, sz + dz
        gy = LAND["board"].roof.get((int((gx + 185.0) // 5), int((gz + 150.0) // 5)), (0, top))[1]
        b.sphere([gx, gy + 0.6, gz], [d, d * 0.5, d], "#ffffff", collide=False)
    b.mark("perch", -180.0, LEDGE, -112.0)
    RIGS["cable"] = [(-139.0, top + 9.0, -112.0), (96.0, 66.0, -60.0)]
    b.box([-139.0, top + 4.5, -112.0], [1.2, 9.0, 1.2], "#3a4048", material="metal")
    b.box([-139.0, top + 9.2, -112.0], [1.4, 0.8, 6.0], "#c8322a", material="metal")
    _keep(rect(-186.0, -100.0, -151.0, -69.0))


# ================================================================= the shoebox
def _shoebox(b: ArenaArea, rng: random.Random) -> None:
    """The grandchild's tunnel: a shoebox with its ends cut out, crayoned all
    over -- and inside it, once you are in the dark, space."""
    a, y = SHOEBOX, 17.5
    c = "#e8b04a"
    top = 33.0
    door = (103.0, 121.0)
    for x, out in ((a[0], 1.2), (a[1] - 1.2, 1.2)):
        area = rect(x, x + out, a[2], a[3])
        for r, y0, y1 in ((rect(area[0], area[1], a[2], door[0]), y - 0.4, top), (rect(area[0], area[1], door[1], a[3]), y - 0.4, top),
                          (rect(area[0], area[1], door[0], door[1]), 32.0, top)):
            block(b, r, y0, y1, c)
        # the cuts were done with the wrong scissors
        for k in range(5):
            zz = door[0] - 0.8 if k % 2 else door[1] + 0.2
            b.box([x + out / 2.0, y + 2.0 + k * 2.9, zz + 0.37], [out + 0.3, 1.6, 1.0], tone(c, 0.9))
    side = (-150.0, -142.0)
    for s, z0 in ((-1.0, a[2]), (1.0, a[3] - 1.2)):
        for xa, xb, y0 in ((a[0] + 1.2, side[0], y - 0.4), (side[0], side[1], 27.0 if s < 0 else y - 0.4), (side[1], a[1] - 1.2, y - 0.4)):
            block(b, rect(xa, xb, z0, z0 + 1.2), y0, top, c)
    lid = rect(a[0] - 2.0, a[1] + 2.0, a[2] - 2.0, a[3] + 2.0)
    slab(b, lid, top + 1.2, 1.2, "#d8402e", studs=True)
    for r in (rect(lid[0], lid[1], lid[2], lid[2] + 1.0), rect(lid[0], lid[1], lid[3] - 1.0, lid[3]),
              rect(lid[0], lid[0] + 1.0, lid[2] + 1.0, lid[3] - 1.0), rect(lid[1] - 1.0, lid[1], lid[2] + 1.0, lid[3] - 1.0)):
        block(b, r, top - (4.0 if r[1] - r[0] > 2.0 else 0.9), top, "#c83626")
    lay(b, rect(-172.0, -160.0, 104.0, 116.0), top + 1.2, "attic_crayon1", "#d8402e")
    lay(b, rect(-132.0, -112.0, 100.0, 122.0), top + 1.2, "attic_crayon2", "#d8402e", math.pi / 2.0)
    # crayoned outside
    for x, w, dec in ((-172.0, 13.0, "attic_crayon1"), (-157.0, 11.0, "attic_crayon2"), (-133.0, 13.0, "attic_crayon3"), (-117.0, 12.0, "attic_crayon2")):
        poster(b, x, 23.6, a[2], w, w * 0.8, dec, "z-", c, t=0.12)
    for x, w, dec in ((-174.0, 11.0, "attic_crayon3"), (-124.0, 13.0, "attic_crayon1")):
        poster(b, x, 23.0, a[3], w, w * 0.8, dec, "z+", c, t=0.12)
    for x, face in ((a[0], "x-"), (a[1], "x+")):
        for z, w, dec in ((98.6, 7.0, "attic_crayon2"), (125.6, 7.0, "attic_crayon2")):
            poster(b, x, 24.4, z, w, w, dec, face, c, t=0.12)
        poster(b, x, 31.0 + 1.0, 112.0, 17.0, 1.7, sign_decal("MY TUNNEL!! KEEP OUT (TRAINS OK)", c, "#2a3a9a", 10.0), face, c, t=0.2)
    # inside: space.  Stars that glow, planets on threads, a rocket, a green man
    night = "#141a44"
    for x0, x1, z0, z1 in ((a[0] + 1.2, side[0], a[2] + 1.2, a[2] + 1.4), (side[1], a[1] - 1.2, a[2] + 1.2, a[2] + 1.4),
                           (a[0] + 1.2, a[1] - 1.2, a[3] - 1.4, a[3] - 1.2)):
        block(b, rect(x0, x1, z0, z1), y, top - 0.2, night)
    block(b, rect(a[0] + 1.2, a[1] - 1.2, a[2] + 1.4, a[3] - 1.4), top - 0.3, top, "#0e1236", collide=False)
    glow = ("#fff6a8", "#a8f0ff", "#ffc8f0", "#c8ffb0")
    for k in range(46):
        x = a[0] + 4.0 + (k * 37.7) % (a[1] - a[0] - 8.0)
        d = 0.5 + (k % 4) * 0.22
        if k % 3 == 0:
            z = a[2] + 4.0 + (k * 13.3) % 28.0
            b.box([x, top - 0.34, z], [d * 1.6, 0.1, d * 1.6], glow[k % 4], material="neon", collide=False, r=[0.0, k * 0.5, 0.0])
        else:
            s = k % 3 == 1
            yy = y + 3.0 + (k * 5.9) % 11.0
            if s and side[0] - 2.0 < x < side[1] + 2.0:
                continue
            b.box([x, yy, a[2] + 1.46 if s else a[3] - 1.46], [d * 1.4, d * 1.4, 0.12], glow[k % 4], material="neon", collide=False)
    for x, z, yy, d, col, ring in ((-170.0, 100.0, 27.5, 4.6, "#e8803a", True), (-156.0, 124.0, 28.0, 6.2, "#4a9ad8", False),
                                   (-134.0, 100.4, 28.2, 5.0, "#d85a5a", False), (-118.0, 124.4, 27.0, 5.6, "#c8a0e8", True),
                                   (-126.0, 98.8, 29.4, 2.6, "#f0f0e0", False)):
        b.cyl([x, (yy + d / 2.0 + top) / 2.0, z], [0.12, top - yy - d / 2.0, 0.12], "#e8e8f0", collide=False)
        b.sphere([x, yy, z], [d, d, d], col, material="neon")
        if ring:
            b.add("torus", [x, yy, z], [d * 1.9, d * 0.5, d * 1.9], "#ffe6a8", r=[0.3, 0.0, 0.2], collide=False)
    for x, z, face, dec, w in ((-166.0, a[3] - 1.4, "z-", "attic_rocket", 10.0), (-138.0, a[3] - 1.4, "z-", "attic_alien", 9.0),
                               (-128.0, a[2] + 1.4, "z+", "attic_rocket", 9.0)):
        poster(b, x, y + 6.4, z, w, w, dec, face, night, t=0.14)
    b.box([-144.0, top - 0.5, 112.0], [60.0, 0.4, 0.8], "#a8d8ff", material="neon", collide=False)
    # crayons up to the lid, along the south side; an eraser to stand on
    crayon = ("#d8322a", "#f08a32", "#f6d23a", "#3aa655", "#2f7ad0", "#7a4ac0", "#e85a9a", "#7a4a2a")
    _steps(b, "x", -108.0, -146.0, 132.0, 139.5, y, top + 1.2, crayon, rise=1.6, fill=y - 0.6)
    block(b, rect(-158.0, -146.0, 132.0, 139.5), y - 0.6, top + 1.2, "#f2ead8", studs=True)
    b.box([-152.0, 24.0, 139.56], [12.1, 5.0, 0.12], "#3a7ad0", collide=False)
    b.box([-152.0, 29.6, 139.56], [12.1, 1.2, 0.12], "#d8322a", collide=False)
    b.mark("perch", -116.0, top + 1.2, 112.0)
    _keep(rect(a[0] - 4.0, a[1] + 4.0, a[2] - 4.0, 142.0))


# ================================================================== the bridges
def _bridges(b: ArenaArea) -> None:
    """Rulers: the two the lines leave the layout by, laid across the canyon
    on cotton reels; and the high roads off the west end, a steel rule to the
    long shelf and a folding one to the dolls' house."""
    y = 22.0
    for z, name in ((-112.0, "ONE FOOT = ONE FOOTBRIDGE"), (112.0, "SCHOOL PROPERTY - DO NOT RACE ON")):
        r = rect(185.0, 235.0, z - 9.0, z + 9.0)
        slab(b, r, y, 1.6, lit("#e8bf62", 210.0, z), studs=True)
        for s in (-1.0, 1.0):
            block(b, rect(185.0, 235.0, z + s * 9.0, z + s * 9.5), y - 1.6, y + 0.06, "#8a6a34")
        for k in range(49):
            x = 186.0 + k
            long = k % 5 == 0
            b.box([x, y + 0.03, z - 7.9 + (0.0 if long else -0.5)], [0.16, 0.06, 2.0 if long else 1.0], "#4a2e14", collide=False)
            if k % 2 == 0:
                b.box([x, y + 0.03, z + 8.0 + (0.0 if k % 10 == 0 else 0.4)], [0.16, 0.06, 1.8 if k % 10 == 0 else 1.0], "#4a2e14", collide=False)
        poster(b, 210.0, y - 0.8, z - 9.5, 30.0, 1.3, sign_decal(name, "#8a6a34", "#fff0c0", 12.0), "z-", "#8a6a34", t=0.1)
        poster(b, 210.0, y - 0.8, z + 9.5, 30.0, 1.3, sign_decal(name, "#8a6a34", "#fff0c0", 12.0), "z+", "#8a6a34", t=0.1)
        for x, th in ((197.0, "#d8402e"), (223.0, "#2f7ad0")):
            for dz in (-4.6, 4.6):
                b.cyl([x, 1.0, z + dz], [9.0, 2.0, 9.0], "#d8a868")
                b.cyl([x, 10.2, z + dz], [7.4, 16.4, 7.4], th)
                for q in range(4):
                    b.cyl([x, 4.0 + q * 4.0, z + dz], [7.6, 0.4, 7.6], tone(th, 0.82))
                b.cyl([x, y - 1.6 - 0.97, z + dz], [9.0, 1.94, 9.0], "#d8a868")
    # north, off the ledge: a steel rule
    x0, x1 = SPAN_X
    slab(b, rect(x0, x1, -222.0, -150.0), 44.6, 0.8, "#c4ccd4", material="metal")
    for k in range(36):
        z = -221.0 + k * 2.0
        b.box([x0 + (1.2 if k % 5 == 0 else 0.7), 44.63, z], [2.4 if k % 5 == 0 else 1.4, 0.06, 0.2], "#2a2e34", collide=False)
    for z in (-204.0, -160.0):
        for x in (x0 + 0.7, x1 - 0.7):
            _tall_pencil(b, x, z, 0.0, 43.8, "#e8b83a" if z < -180.0 else "#3a8a5a")
    # south, off the shoebox: a folding rule, a joint to every step down
    for za, zb, yy in ((139.5, 160.0, 34.2), (160.0, 200.0, 32.8), (200.0, 208.0, 31.4)):
        slab(b, rect(x0, x1, za, zb), yy, 0.8, "#f2cf4a", studs=True)
        for k in range(int((zb - za) / 2.0)):
            b.box([x1 - (1.2 if k % 5 == 0 else 0.7), yy + 0.03, za + 1.0 + k * 2.0], [2.4 if k % 5 == 0 else 1.4, 0.06, 0.2], "#2a2e34", collide=False)
        b.cyl([(x0 + x1) / 2.0, yy + 0.06, zb - 2.6], [3.0, 0.2, 3.0], BRASS, material="metal", collide=False)
    for z, yy in ((160.8, 32.0), (199.2, 32.0)):                       # (room between them for a cat)
        for x in (x0 + 0.7, x1 - 0.7):
            _tall_pencil(b, x, z, 0.0, yy, "#d8402e" if z < 170 else "#3a6ad0")


def _tall_pencil(b: ArenaArea, x: float, z: float, y0: float, y1: float, c: str) -> None:
    """A pencil stood on its rubber, holding something up."""
    b.box([x, y0 + 0.8, z], [1.5, 1.6, 1.5], "#f0a0b0")
    b.box([x, y0 + 2.0, z], [1.6, 0.8, 1.6], BRASS, material="metal")
    b.box([x, (y0 + 2.4 + y1) / 2.0, z], [1.4, y1 - y0 - 2.4, 1.4], c)


# ==================================================================== the farm
def _farm(b: ArenaArea, rng: random.Random) -> None:
    """Corduroy fields either side of the lane: a matchbox barn and shredded
    wheat for hay to the north, a plastic-lid greenhouse and bean poles to
    the south, a peg for a scarecrow, a pinwheel for a mill."""
    y = 18.0
    a = rect(-178.0, -150.0, -51.0, -35.0)
    red = "#c83a2e"
    building(b, a, y, 11.0, red, t=1.2, roof_colour="#3a4a6a", roof_t=0.8, eave=1.0, floor_colour="#c8a068",
             doors={"x+": [(-48.0, -38.0, y + 9.4)], "x-": [(-48.0, -38.0, y + 9.4)]},
             windows={"z+": [(-172.0, -166.0, y + 4.0, y + 8.0), (-162.0, -156.0, y + 4.0, y + 8.0)]}, lights=WARM)
    gable(b, a, y + 11.8, "#46587c", "x", 4, 1.6, 1.0)
    for x, w in ((-169.0, 9.0), (-159.0, 9.0)):
        poster(b, x, y + 5.6, a[2], w, 7.4, "attic_matchlabel", "z-", red, t=0.14)
    for z in (a[2], a[3]):
        s = -1.0 if z == a[2] else 1.0
        for x in (a[0] + 0.6, a[1] - 0.6):
            block(b, rect(x - 0.6, x + 0.6, z, z + s * 0.3), y, y + 11.0, "#f6ecd2", collide=False)
    for x, z in ((-174.0, -38.6), (-169.0, -38.4), (-155.0, -47.6)):                      # a manger, sacks of sugar
        block(b, rect(x - 2.0, x + 2.0, z - 1.4, z + 1.4), y + 0.4, y + 3.0, "#f6f2ea", studs=True)
    _keep(rect(a[0] - 3.0, a[1] + 4.0, a[2] - 3.0, a[3] + 3.0))
    # hay: shredded wheat, in ones and twos
    for x, z, n in ((-140.0, -26.0, 2), (-131.0, -52.0, 1), (-117.0, -28.0, 1), (-108.0, -56.0, 2), (-142.0, -56.0, 1), (-124.0, -36.0, 1)):
        gy = max(_ground(x + dx, z + dz) for dx in (-2.0, 2.0) for dz in (-1.5, 1.5))
        for k in range(n):
            w = 6.4 - k * 1.2
            block(b, rect(x - w / 2.0, x + w / 2.0, z - 2.2, z + 2.2), gy - 0.7 if k == 0 else gy + k * 3.2, gy + (k + 1) * 3.2, "#d8a24a" if k % 2 else "#e2b25c")
            for q in range(4):
                b.box([x - w / 2.0 + (q + 0.5) * w / 4.0, gy + k * 3.2 + 1.7, z], [0.3, 2.6, 4.56], "#b8842e", collide=False)
        _keep(rect(x - 5.0, x + 5.0, z - 4.0, z + 4.0))
    # the scarecrow: a clothes peg in Gran's spare glove
    x, z = -112.0, -42.0
    gy = _ground(x, z)
    for s in (-1.0, 1.0):
        block(b, rect(x + s * 0.2, x + s * 1.5, z - 0.8, z + 0.8), gy, gy + 8.4, "#e2c088")
    b.cyl([x, gy + 5.6, z], [3.4, 0.7, 3.4], STEEL, material="metal")
    b.box([x, gy + 5.0, z], [8.6, 1.2, 1.2], "#c8322a")
    b.cyl([x, gy + 8.7, z], [5.0, 0.6, 5.0], "#d8b45a")
    b.cyl([x, gy + 10.0, z], [3.0, 2.0, 3.0], "#d8b45a")
    _keep(rect(x - 3.0, x + 3.0, z - 3.0, z + 3.0))
    # the pinwheel mill (its sails the client's)
    x, z = -105.0, -24.0
    gy = _ground(x, z)
    block(b, rect(x - 0.7, x + 0.7, z - 0.7, z + 0.7), gy, gy + 17.0, "#f6ecd2")
    b.cyl([x, gy + 0.6, z], [6.0, 1.2, 6.0], "#c8a068")
    RIGS["pinwheel"] = (x, gy + 17.0, z + 1.0, 0.5)
    _keep(rect(x - 4.0, x + 4.0, z - 4.0, z + 4.0))
    # the greenhouse: the lid of a box of chocolates, propped up
    a = rect(-178.0, -150.0, 35.0, 51.0)
    glass = {"z-": [(-176.0, -165.5, y + 2.0, y + 9.0), (-162.5, -152.0, y + 2.0, y + 9.0)],
             "z+": [(-176.0, -165.5, y + 2.0, y + 9.0), (-162.5, -152.0, y + 2.0, y + 9.0)]}
    building(b, a, y, 11.0, "#f4f2ea", t=1.0, roof=False, floor_colour="#8a6a48", windows=glass, glass=True, lights="",
             doors={"x+": [(38.0, 48.0, y + 9.4)], "x-": [(38.0, 48.0, y + 9.4)]})
    slab(b, rect(a[0] - 0.6, a[1] + 0.6, a[2] - 0.6, a[3] + 0.6), y + 11.6, 0.6, "#bfe6d8", alpha=0.42, material="glass")
    for k in range(6):
        x = a[0] + 2.0 + k * 4.8
        b.box([x, y + 11.74, 43.0], [0.5, 0.3, 17.2], "#f4f2ea", collide=False)
    for z in (36.9, 49.1):
        for k in range(5):
            x = -174.0 + k * 5.4
            block(b, rect(x - 2.2, x + 2.2, z - 0.9, z + 0.9), y + 0.4, y + 2.2, "#b0643a")
            b.box([x, y + 3.4, z], [2.6, 2.6, 1.0], ("#5cc84a", "#8ad84a", "#3aa655")[k % 3])
            b.box([x, y + 5.2, z], [1.2, 1.2, 0.9], ("#d8322a", "#f6c832", "#f08ab0")[k % 3])
    _keep(rect(a[0] - 3.0, a[1] + 4.0, a[2] - 3.0, a[3] + 3.0))
    # beans up cocktail sticks; a row of cress; a tin bath of ducks
    for i in range(5):
        for j in range(2):
            x, z = -141.0 + i * 8.0, 26.0 + j * 9.0
            gy = _ground(x, z)
            block(b, rect(x - 0.4, x + 0.4, z - 0.4, z + 0.4), gy, gy + 7.0, "#e8cfa0")
            for q in range(3):
                b.box([x + (0.7 if q % 2 else -0.7), gy + 1.6 + q * 2.0, z], [1.5, 0.9, 1.3], "#3f9a3a" if q % 2 else "#58b848")
            b.box([x, gy + 6.4, z + 0.7], [0.5, 1.4, 0.5], "#d8322a", collide=False)
            _keep(rect(x - 2.0, x + 2.0, z - 2.0, z + 2.0))
    x, z = -120.0, 50.0
    gy = _ground(x, z)
    b.cyl([x, gy + 1.2, z], [11.0, 2.4, 11.0], "#c8d0d8", material="metal")
    b.cyl([x, gy + 2.46, z], [9.6, 0.12, 9.6], "#4ab0e0", collide=False)
    RIGS["ducks"] = (x, gy + 2.5, z, 3.0)
    _keep(rect(x - 7.0, x + 7.0, z - 7.0, z + 7.0))
    RIGS["sheep"] = [(-136.0, _ground(-136.0, -44.0), -44.0, 0), (-126.0, _ground(-126.0, -22.0), -22.0, 1),
                     (-118.0, _ground(-118.0, -48.0), -48.0, 2), (-104.0, _ground(-104.0, -36.0), -36.0, 3)]


# =================================================================== the wells
def _wells(b: ArenaArea) -> None:
    """The operator's wells: holes in the board a grown-up can stand up in,
    each with a stair of matchboxes down to the underboard."""
    for area, high, low, y, c in ((WELL_W, -138.0, -112.0, 18.0, ("#d8402e", "#e8b83a")), (WELL_E, 138.0, 112.0, 20.0, ("#2f7ad0", "#f6ecd2"))):
        s = 1.0 if high > low else -1.0
        block(b, rect(high, high + s * 2.0, -5.0, 5.0), TOP, y, "#c8a068", studs=True)
        _steps(b, "x", low, high, -5.0, 5.0, 0.0, y, c, rise=1.6, fill=-0.3)
        for k, (q, dec) in enumerate(((-1.0, "MIND THE GAP (IT IS A BIG GAP)"), (1.0, "OPERATORS ONLY + MICE"))):
            zz = q * 5.0
            block(b, rect(min(low, high) - (2.0 if s < 0 else 0.0), max(low, high) + (2.0 if s > 0 else 0.0), zz - q * 0.08, zz + q * 1.0), y - 1.0, y + 2.6, "#e2c088")
            poster(b, (low + high) / 2.0, y + 1.2, zz + q * 1.0, 18.0, 1.8, sign_decal(dec, "#e2c088", INK, 10.0), "z+" if q > 0 else "z-", "#e2c088", t=0.2)
        block(b, rect(low, low - s * 1.0, -6.0, 6.0), y - 1.0, y + 2.6, "#e2c088")
        for q in (-1.0, 1.0):
            _match(b, high + s * 1.0, q * 5.6, y, 6.0, 1.0)
            b.box([high + s * 1.0, y + 8.05, q * 5.6], [0.9, 0.9, 0.9], "#ffd88a", material="neon")
        _keep(rect(min(low, high) - 5.0, max(low, high) + 5.0, -9.0, 9.0))


# =============================================================== the turntable
def _turntable(b: ArenaArea) -> None:
    """The middle of everything: the two lines cross on the turntable, in a
    ring of lamps; the warm bulb straight overhead."""
    y = 19.0
    for d, up, c in ((62.0, 0.05, "#4a4e58"), (57.0, 0.08, "#8e949c"), (53.0, 0.11, "#5a5f68"), (18.0, 0.14, "#d8a83c"), (15.0, 0.16, "#474b54")):
        b.cyl([0.0, y + up / 2.0, 0.0], [d, up, d], c, collide=False)
    for k in range(24):
        a = k * math.tau / 24.0
        x, z = math.sin(a) * 27.4, math.cos(a) * 27.4
        b.box([x, y + 0.13, z], [2.2, 0.06, 3.6], "#f6c832" if k % 2 else "#2a2826", r=[0.0, a, 0.0], collide=False)
    # drawing pins and the ring of lamps, clear of both lines
    for k in range(16):
        a = (k + 0.5) * math.tau / 16.0
        x, z = math.sin(a) * 33.0, math.cos(a) * 33.0
        if not off_lines(LANES, x, z, 1.0, 6.0):
            continue
        _pin(b, x, z, y, (RED, YELLOW, BLUE, GREEN)[k % 4])
        RIGS.setdefault("ringlamps", []).append((x, y + 3.8, z))
    for x, z, c, text in ((0.0, -30.0, "#b8322a", "PAPIER LINE"), (0.0, 30.0, "#2f6ab0", "CRAYON LINE")):
        s = -1.0 if z < 0 else 1.0
        for q in (-1.0, 1.0):
            _match(b, q * 7.4, z, y, 8.0, 0.9)
        b.box([0.0, y + 9.4, z], [16.4, 3.4, 0.7], CREAM, decal=sign_decal("GIVE WAY TO CATS", CREAM, INK, 4.8), r=[0.0, 0.0 if s > 0 else math.pi, 0.0])
        b.box([0.0, y + 9.4, z - s * 0.4], [16.0, 3.0, 0.1], c, collide=False, decal=sign_decal(text, c, "#fff6dc", 5.3),
              r=[0.0, math.pi if s > 0 else 0.0, 0.0])
    _keep(rect(-34.0, 34.0, -34.0, 34.0))


def _signal_box(b: ArenaArea) -> None:
    """Gran's control: the black box that runs the whole layout, big enough
    to walk through, a dial on its roof like a bandstand."""
    a, y = SIGNALS, 19.0
    body = "#33363e"
    building(b, a, y, 11.0, body, t=1.4, roof_colour="#474b56", roof_t=1.0, floor_colour="#7a5a3a", lights="#ffd890",
             doors={"x-": [(-5.0, 5.0, y + 9.6)], "x+": [(-5.0, 5.0, y + 9.6)]})
    top = y + 12.0
    for z in (a[2], a[3]):
        s = -1.0 if z == a[2] else 1.0
        poster(b, -59.0, y + 8.6, z, 21.0, 2.4, sign_decal("GRAN'S CONTROL", body, "#ffe08a", 8.7), "z-" if s < 0 else "z+", body)
        poster(b, -59.0, y + 4.2, z, 12.0, 5.6, "attic_meter", "z-" if s < 0 else "z+", "#f2ead2")
        for q in (-9.4, 9.4):
            b.cyl([-59.0 + q, y + 4.6, z + s * 0.3], [2.6, 0.8, 2.6], "#d8322a" if q < 0 else "#3aa655", r=[math.pi / 2.0, 0.0, 0.0], material="neon", collide=False)
    # the dial: walk round it, sit on its pointer
    b.cyl([-59.0, top + 0.5, 0.0], [17.0, 1.0, 17.0], "#d8dce2", material="metal")
    b.cyl([-59.0, top + 3.0, 0.0], [12.6, 4.0, 12.6], "#c8281e")
    b.cyl([-59.0, top + 5.2, 0.0], [10.6, 0.5, 10.6], "#e0382c")
    b.box([-59.0, top + 5.6, -2.4], [1.4, 0.4, 5.0], "#fff6dc")
    for k in range(11):
        ang = math.radians(-140.0 + k * 28.0)
        b.box([-59.0 + math.sin(ang) * 9.8, top + 0.06, -math.cos(ang) * 9.8], [0.6, 0.12, 2.0], "#ffe08a" if k < 8 else "#ff5a4a",
              r=[0.0, -ang, 0.0], collide=False)
    # its switches; the way up is a stair of dominoes at each end
    for k, x in enumerate((-70.0, -66.0, -52.0, -48.0)):
        b.box([x, top + 0.5, -10.4], [2.0, 1.0, 1.6], "#22242a")
        b.box([x, top + 1.8, -10.4 + (0.6 if k % 2 else -0.6)], [0.6, 2.0, 0.6], "#e8ecf0", material="metal", r=[0.5 if k % 2 else -0.5, 0.0, 0.0], collide=False)
    _steps(b, "z", 27.0, 13.0, -57.0, -49.0, y, top, DOMINO + ("#e8e4da",), rise=1.6, fill=y - 0.6)
    _steps(b, "z", -27.0, -13.0, -57.0, -49.0, y, top, DOMINO + ("#e8e4da",), rise=1.6, fill=y - 0.6)
    # the works inside: a bench each side, valves aglow, wires
    for s in (-1.0, 1.0):
        block(b, rect(a[0] + 3.0, a[1] - 3.0, s * 7.4, s * 11.6), y + 0.4, y + 3.4, "#5a4030")
        for k in range(5):
            x = -68.0 + k * 4.5
            b.cyl([x, y + 5.0, s * 9.4], [2.0, 3.2, 2.0], "#ffb45a" if k % 2 else "#ffd88a", material="neon", alpha=0.85)
            b.cyl([x, y + 3.7, s * 9.4], [2.4, 0.6, 2.4], "#2a2622")
        for k, c in enumerate(("#d8322a", "#f6c832", "#3aa655", "#2f7ad0")):
            b.box([-59.0, y + 10.8, s * (7.2 + k * 1.0)], [22.8, 0.4, 0.4], c, collide=False)
    b.mark("perch", -68.0, top, 6.0)
    _keep(rect(a[0] - 3.0, a[1] + 3.0, -30.0, 30.0))


def _roundhouse(b: ArenaArea) -> None:
    """The engine shed on the other side: a biscuit tin on its side, three
    roads in it, somebody's best engines, and its roof to climb."""
    a, y = ROUND, 19.0
    c = "#8a2f3a"
    x0, x1, z0, z1 = a
    block(b, rect(x1 - 1.6, x1, z0, z1), y - 0.4, y + 15.0, c)
    door = (-5.0, 5.0)
    for s in (-1.0, 1.0):
        zz = rect(x0, x1 - 1.6, s * (z1 - 1.6), s * z1)
        for xa, xb, yb in ((x0, 57.0, y - 0.4), (57.0, 67.0, y + 9.8), (67.0, x1 - 1.6, y - 0.4)):
            block(b, rect(xa, xb, zz[2], zz[3]), yb, y + 15.0, c)
    for z in (-7.4, 7.4):
        for x in (x0 + 0.8, 61.0):
            block(b, rect(x - 0.8, x + 0.8, z - 0.8, z + 0.8), y, y + 15.0, "#e8c25a")
    block(b, rect(x0, x0 + 1.4, z0 + 1.6, z1 - 1.6), y + 12.0, y + 15.0, tone(c, 1.1))
    roof = rect(x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 1.0)
    slab(b, roof, y + 16.0, 1.0, "#c8a070", studs=True)
    for z in (-14.7, 0.0, 14.7):                                                          # three skylights, a step up each
        block(b, rect(52.0, 74.0, z - 4.0, z + 4.0), y + 16.0, y + 17.8, "#b89060", studs=True)
        b.box([63.0, y + 17.86, z], [18.0, 0.12, 5.0], "#ffe9a8", material="neon", collide=False)
        strip_light(b, 62.0, z, y + 15.0, 22.0, "x", "#ffe2a8")
    poster(b, x0, y + 13.4, 0.0, 34.0, 2.6, sign_decal("ENGINE SHED - WIPE YOUR WHEELS", tone(c, 1.1), "#ffe6a0", 13.0), "x-", tone(c, 1.1))
    poster(b, x1, y + 8.0, 0.0, 30.0, 11.0, "attic_tin", "x+", c)
    # the engines, blunt and bright, one to a road, one out for its photograph
    for z, col, trim in ((-14.7, "#2f7ad0", "#f6c832"), (0.0, "#2f8a4a", "#d8322a"), (14.7, "#e8a02a", "#7a2f8a")):
        x = 65.0 if z else 70.0
        _toy_engine(b, x, y, z, col, trim)
        b.box([61.0, y + 0.06, z - 1.6], [28.0, 0.12, 0.36], STEEL, material="metal", collide=False)
        b.box([61.0, y + 0.06, z + 1.6], [28.0, 0.12, 0.36], STEEL, material="metal", collide=False)
    # up to the roof: crates of points and crossings behind, a step apart
    _steps(b, "z", 40.3, 23.0, 66.0, 74.0, y, y + 16.0, ("#c8a070", "#b89060"), rise=1.6, fill=y - 0.6)
    b.mark("perch", 70.0, y + 16.0, -10.0)
    _keep(rect(x0 - 2.0, x1 + 3.0, z0 - 3.0, 42.0))


def _toy_engine(b: ArenaArea, x: float, y: float, z: float, c: str, trim: str) -> None:
    """A tin tank engine, solid all through, facing west."""
    block(b, rect(x - 6.0, x + 6.0, z - 2.2, z + 2.2), y + 0.9, y + 2.2, "#26282e")
    block(b, rect(x - 5.4, x + 1.4, z - 1.7, z + 1.7), y + 2.2, y + 5.4, c)
    block(b, rect(x + 1.4, x + 5.6, z - 2.1, z + 2.1), y + 2.2, y + 7.6, c)
    block(b, rect(x + 0.8, x + 6.2, z - 2.5, z + 2.5), y + 7.6, y + 8.2, trim)
    b.cyl([x - 3.8, y + 6.4, z], [1.3, 2.0, 1.3], "#26282e")
    b.cyl([x - 3.8, y + 7.6, z], [1.8, 0.5, 1.8], trim)
    b.cyl([x - 1.0, y + 5.9, z], [1.4, 1.0, 1.4], BRASS, material="metal")
    b.box([x - 6.1, y + 1.7, z], [0.5, 0.9, 4.6], trim)
    for dx in (-3.6, 0.0, 3.6):
        for dz in (-2.3, 2.3):
            b.cyl([x + dx, y + 1.0, z + dz], [2.0, 0.4, 2.0], trim, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    for dz in (-2.14, 2.14):
        b.box([x + 3.6, y + 5.8, z + dz], [2.0, 1.8, 0.1], "#ffe9a8", material="neon", collide=False)


# ================================================================== the village
def _model_house(b: ArenaArea, area: Rect, y: float, h: float, wall: str, roof: str, front: str, name: str, *,
                 floor: str = "#c8a068", ridge: str = "x", tiers: int = 4, chimney: float = 0.75, sign_bg: str = CREAM,
                 sign_fg: str = INK, back_windows: bool = True, open_front: bool = True) -> None:
    """A house on the layout: card walls, a stepped card roof, painted-on
    windows -- and the front left off, because Gran never could resist doing
    the insides."""
    x0, x1, z0, z1 = area
    along = front in ("z-", "z+")
    lo, hi = (x0, x1) if along else (z0, z1)
    head = y + min(h - 1.4, 10.2)
    doors = {front: [(lo + 1.0, hi - 1.0, head)]} if open_front else {front: [((lo + hi) / 2.0 - 4.0, (lo + hi) / 2.0 + 4.0, y + 9.0)]}
    building(b, area, y, h, wall, t=1.0, roof_colour=tone(roof, 0.86), roof_t=0.8, eave=0.8, floor_colour=floor, doors=doors, lights=WARM)
    gable(b, area, y + h + 0.8, roof, ridge, tiers, 1.5, 0.8)
    # the cut edges of the card, white where the scissors went
    face = {"z-": z0, "z+": z1, "x-": x0, "x+": x1}[front]
    s = 1.0 if front.endswith("+") else -1.0
    if open_front:
        for a, c, ya, yb in ((lo, lo + 1.0, y + 0.4, head), (hi - 1.0, hi, y + 0.4, head), (lo, hi, head, head + 0.5)):
            r = rect(a, c, face, face + s * 0.12) if along else rect(face, face + s * 0.12, a, c)
            block(b, r, ya, yb, "#f6f0e0", collide=False)
    if name:
        w = min(hi - lo - 1.0, 20.0)
        if along:
            poster(b, (lo + hi) / 2.0, head + 1.7, face, w, 2.2, sign_decal(name, sign_bg, sign_fg, w / 2.2), front, sign_bg, t=0.5)
        else:
            poster(b, face, head + 1.7, (lo + hi) / 2.0, w, 2.2, sign_decal(name, sign_bg, sign_fg, w / 2.2), front, sign_bg, t=0.5)
    back = {"z-": "z+", "z+": "z-", "x-": "x+", "x+": "x-"}[front]
    sides = ("x-", "x+") if along else ("z-", "z+")
    for side in ((back,) if back_windows else ()) + sides:
        flat_x = side in ("z-", "z+")
        a, c = (x0, x1) if flat_x else (z0, z1)
        at = {"z-": z0, "z+": z1, "x-": x0, "x+": x1}[side]
        n = max(1, int((c - a) // 8.0))
        for k in range(n):
            u = a + (k + 0.5) * (c - a) / n
            if flat_x:
                poster(b, u, y + 5.8, at, 4.4, 5.0, "attic_win%d" % (1 + (k + int(abs(a))) % 2), side, wall, t=0.16)
            else:
                poster(b, at, y + 5.8, u, 4.4, 5.0, "attic_win%d" % (1 + (k + int(abs(a))) % 2), side, wall, t=0.16)
    if chimney:
        cx, cz = (x0 + (x1 - x0) * chimney, (z0 + z1) / 2.0) if ridge == "x" else ((x0 + x1) / 2.0, z0 + (z1 - z0) * chimney)
        ytop = y + h + 0.8 + tiers * 1.5
        block(b, rect(cx - 1.2, cx + 1.2, cz - 1.2, cz + 1.2), ytop - 1.0, ytop + 3.4, "#b05a40")
        b.box([cx, ytop + 3.7, cz], [2.9, 0.6, 2.9], CREAM)
        RIGS.setdefault("smoke", []).append((cx, ytop + 4.4, cz))
    _keep(rect(x0 - 2.0, x1 + 2.0, z0 - 2.0, z1 + 2.0))


def _station(b: ArenaArea) -> None:
    """Glueham Central: three arches through it from the square to the
    turntable, a clock that is right twice a day, and on its roof the man
    who was glued on upside down."""
    a, y = STATION, 19.0
    x0, x1, z0, z1 = a
    c, trim = "#e8a86a", "#8a3a2e"
    arches = [(-19.0, -11.0, y + 9.6), (-4.0, 4.0, y + 9.6), (11.0, 19.0, y + 9.6)]
    building(b, a, y, 13.0, c, t=1.4, roof_colour="#6a7a8a", roof_t=1.0, eave=1.0, floor_colour="#d8c8b0",
             doors={"z-": arches, "z+": arches}, lights="#ffe2a8")
    for z in (z0, z1):
        s = -1.0 if z == z0 else 1.0
        for u0, u1, _h in arches:
            for px in (u0 - 0.9, u1):
                block(b, rect(px, px + 0.9, z, z + s * 0.5), y, y + 9.6, trim)
            block(b, rect(u0 - 0.9, u1 + 0.9, z, z + s * 0.5), y + 9.6, y + 10.6, trim)
        poster(b, 0.0, y + 11.9, z, 34.0, 2.2, sign_decal("GLUEHAM CENTRAL", trim, "#ffe6b0", 15.0), "z-" if s < 0 else "z+", trim, t=0.5)
        for px in (-7.4, 7.4):
            poster(b, px, y + 5.6, z, 4.4, 5.6, "attic_win1", "z-" if s < 0 else "z+", c, t=0.16)
    # the clock tower on the ridge
    t = rect(-4.4, 4.4, -61.4, -52.6)
    block(b, t, y + 14.0, y + 24.0, c)
    block(b, rect(t[0] - 0.6, t[1] + 0.6, t[2] - 0.6, t[3] + 0.6), y + 24.0, y + 25.0, trim)
    for k in range(3):
        block(b, rect(t[0] + 0.6 + k * 1.3, t[1] - 0.6 - k * 1.3, t[2] + 0.6 + k * 1.3, t[3] - 0.6 - k * 1.3), y + 25.0 + k * 1.4, y + 26.4 + k * 1.4, "#6a7a8a")
    for face, px, pz in (("z-", 0.0, t[2]), ("z+", 0.0, t[3]), ("x-", t[0], -57.0), ("x+", t[1], -57.0)):
        poster(b, px, y + 19.4, pz, 6.6, 6.6, "attic_clock", face, c, t=0.3)
    # inside: the booking office, benches, a chocolate machine that is a real chocolate
    block(b, rect(x0 + 1.4, x0 + 5.0, z0 + 3.0, z1 - 3.0), y + 0.4, y + 9.0, "#7a5a3a")
    poster(b, x0 + 5.0, y + 5.6, -57.0, 9.0, 4.0, sign_decal("TICKETS TO THE OTHER END", "#3a5a3a", "#fff0c0", 2.25), "x+", "#3a5a3a")
    for px in (-8.0, 7.5):
        bench_y = y + 0.4
        block(b, rect(px - 2.4, px + 2.4, -59.4, -57.6), bench_y, bench_y + 1.5, "#a87044")
        block(b, rect(px - 2.4, px + 2.4, -57.6, -57.0), bench_y, bench_y + 3.6, "#8a5a34")
    block(b, rect(20.6, 22.6, -60.0, -54.0), y + 0.4, y + 7.4, "#5a2f1e")
    for k in range(6):
        b.box([20.5, y + 1.6 + (k // 2) * 2.2, -58.4 + (k % 2) * 2.8], [0.24, 1.7, 2.2], "#7a4530", collide=False)
    # the platform on the turntable's side
    pl = rect(-22.0, 22.0, -47.6, -41.0)
    _platform(b, pl, y, "#e0c090", "#fffaf0")
    for s in (-1.0, 1.0):
        _steps(b, "x", s * 25.0, s * 22.0, -47.0, -42.0, y, y + 1.2, ("#f0a0b0", "#a0d8b0"), rise=0.7)

    def post(px, pz, floor, height):
        b.box([px, floor + height / 2.0, pz], [0.8, height, 0.8], "#2f6e4c")
        b.box([px, floor + 0.5, pz], [1.3, 1.0, 1.3], "#24523a")
    _canopy(b, rect(-20.0, -6.0, -46.6, -42.0), y + 1.2, 8.8, "#2f6e4c", post)
    _canopy(b, rect(6.0, 20.0, -46.6, -42.0), y + 1.2, 8.8, "#2f6e4c", post)
    for px, seed in ((-16.0, 1), (-11.0, 5), (10.0, 2), (15.0, 8)):
        RIGS.setdefault("folk", []).append((px, y + 1.2, -44.6, 0.0, ("wait", "read", "wave", "wait")[seed % 4], seed))
    RIGS["upside"] = (16.0, y + 14.0, -57.0)
    # up to the roof: the parcels nobody collected, at the west end
    _steps(b, "z", -92.0 + 16.0, -64.0, -31.4, -25.4, y, y + 9.6, (CARD, "#d8b080", CARD_DARK), rise=1.6, fill=y - 0.6)
    block(b, rect(-31.4, -25.4, -64.0, -55.0), y - 0.6, y + 12.0, CARD, studs=True)
    b.mark("perch", 12.0, y + 14.0, -52.0)
    _keep(rect(-33.0, 27.0, -78.0, -39.0))


def _village(b: ArenaArea, rng: random.Random) -> None:
    """Little Glueham: five shops along the high street, a church, a market
    round a statue of the cat -- and in the model shop, on a table, this
    layout."""
    y = 19.0
    row = (-149.0, -128.0)
    shops = ((-60.0, -39.0, "#d8c8a8", "#7a3a2e", "THE SLEEPING CAT"), (-35.0, -15.0, "#f0b0b8", "#5a7a9a", "CRUMB AND SONS"),
             (-11.0, 13.0, "#7ab8d8", "#a83a34", "GLUEHAM MODELS"), (17.0, 37.0, "#e8604a", "#3a4a5a", "POST OFFICE"),
             (41.0, 63.0, "#b898d8", "#4a3a6a", "THE BIJOU"))
    for x0, x1, wall, roof, name in shops:
        _model_house(b, rect(x0, x1, row[0], row[1]), y, 12.0, wall, roof, "z+", name)
    f = y + 0.4
    # the public house: a bar, barrels, a cat on the sign
    block(b, rect(-57.0, -45.0, -143.0, -140.6), f, f + 3.6, "#6a3a22")
    block(b, rect(-57.4, -44.6, -143.4, -140.2), f + 3.6, f + 4.1, "#8a5230")
    for k in range(7):
        b.box([-56.0 + k * 1.7, f + 4.9, -142.2], [0.7, 1.6, 0.7], ("#3a7a3a", "#a83a2a", "#d8a83a")[k % 3], collide=False)
    block(b, rect(-57.0, -45.0, -148.0, -147.0), f, f + 8.0, "#5a3220")
    for k in range(8):
        b.box([-56.0 + k * 1.5, f + 6.6 if k % 2 else f + 5.0, -146.9], [0.9, 1.3, 0.6], ("#c8322a", "#3a7ad0", "#e8c25a", "#3aa655")[k % 4], collide=False)
    for x, z in ((-42.0, -146.0), (-42.0, -142.4)):
        b.cyl([x, f + 1.6, z], [3.0, 3.2, 3.0], "#8a5230")
    for x, z in ((-52.0, -133.6), (-45.0, -134.6)):
        b.cyl([x, f + 1.3, z], [0.8, 2.6, 0.8], "#5a3220")
        b.cyl([x, f + 2.8, z], [4.0, 0.4, 4.0], "#a87044")
    # the bakery
    block(b, rect(-33.0, -17.0, -140.0, -137.4), f, f + 3.2, "#f6ecd2")
    for k in range(6):
        b.box([-31.4 + k * 2.5, f + 3.8, -138.7], [1.7, 1.2, 1.3], ("#d8963a", "#c87a2a", "#f0c878")[k % 3])
    block(b, rect(-33.0, -27.0, -148.0, -144.6), f, f + 7.0, "#b05a40")
    b.box([-30.0, f + 2.6, -144.54], [3.2, 2.4, 0.2], "#ff9a3a", material="neon", collide=False)
    for k in range(3):
        block(b, rect(-25.0, -16.6, -148.0, -146.6), f + 1.6 + k * 2.6, f + 1.9 + k * 2.6, "#a87044")
        for q in range(4):
            b.box([-24.0 + q * 2.0, f + 2.5 + k * 2.6, -147.2], [1.2, 1.1, 0.9], ("#d8963a", "#e85a8a", "#f6ecd2", "#8a4a2a")[(q + k) % 4], collide=False)
    # the model shop: boxes to the ceiling, and the table with this layout on it
    for k in range(4):
        block(b, rect(-9.8, 11.8, -148.0, -146.0), f + k * 2.3, f + 0.3 + k * 2.3, "#a87044")
        for q in range(8):
            b.box([-8.4 + q * 2.6, f + 1.1 + k * 2.3, -147.0], [2.2, 1.6, 1.6], SPINES[(q * 3 + k) % len(SPINES)], collide=False)
    tb = rect(-5.0, 7.0, -141.0, -133.4)
    for x in (tb[0] + 0.5, tb[1] - 0.5):
        for z in (tb[2] + 0.5, tb[3] - 0.5):
            block(b, rect(x - 0.4, x + 0.4, z - 0.4, z + 0.4), f, f + 3.0, "#c89a62")
    slab(b, tb, f + 3.6, 0.6, FASCIA)
    _tiny_layout(b, (tb[0] + tb[1]) / 2.0, f + 3.6, (tb[2] + tb[3]) / 2.0, 10.6, 6.6)
    poster(b, 1.0, f + 2.2, tb[3], 9.0, 1.5, sign_decal("THIS LAYOUT - 4.99 (CAT NOT INCLUDED)", CREAM, INK, 6.0), "z+", CREAM, t=0.3)
    block(b, rect(8.6, 11.6, -140.0, -133.0), f, f + 3.4, "#6a4a7a")
    # the post office
    block(b, rect(19.0, 35.0, -139.4, -136.8), f, f + 3.4, "#7a4a2a")
    for q in range(6):
        for k in range(3):
            b.box([20.6 + q * 2.6, f + 3.0 + k * 2.3, -147.7], [2.2, 1.9, 0.5], "#e8d8b8" if (q + k) % 2 else "#d8c49a")
    for x, z, w, c in ((22.0, -143.6, 3.4, CARD), (26.4, -144.4, 2.4, "#d8b080"), (31.0, -143.6, 3.8, CARD_DARK)):
        block(b, rect(x - w / 2.0, x + w / 2.0, z - w / 2.0, z + w / 2.0), f, f + w * 0.8, c)
        b.box([x, f + w * 0.8 + 0.03, z], [w, 0.06, 0.5], "#c8322a", collide=False)
    b.cyl([15.0, y + 2.6, -126.0], [2.6, 5.2, 2.6], "#d8281e")                              # and its letter box
    b.cyl([15.0, y + 5.4, -126.0], [3.0, 0.6, 3.0], "#a81e16")
    # the picture house: a screen (the client flickers it), rows of seats
    b.box([52.0, f + 5.2, -147.7], [17.0, 8.0, 0.6], "#26222e")
    b.box([52.0, f + 5.2, -147.36], [15.4, 6.6, 0.16], "#e8f0ff", collide=False, decal="attic_film")
    RIGS["film"] = (52.0, f + 5.2, -147.0)
    for k in range(3):
        for q in (-1.0, 1.0):
            z = -141.6 + k * 3.8
            block(b, rect(52.0 + q * 5.2 - 3.6, 52.0 + q * 5.2 + 3.6, z, z + 1.6), f, f + 1.4, "#a82a3a")
            block(b, rect(52.0 + q * 5.2 - 3.6, 52.0 + q * 5.2 + 3.6, z + 1.6, z + 2.2), f, f + 3.0, "#8a1e2e")
    # the church: a nave, its tower, a steeple; coloured sweet papers for glass
    nave = rect(-50.0, -26.0, -108.0, -91.0)
    stone = "#b8b0a0"
    building(b, nave, y, 13.0, stone, t=1.2, roof_colour="#5a5f6a", roof_t=0.8, eave=0.8, floor_colour="#c8b8a0",
             doors={"x+": [(-103.5, -95.5, y + 9.4)], "x-": [(-103.0, -96.0, y + 9.4)]}, lights=WARM)
    gable(b, nave, y + 13.8, "#666c7a", "x", 5, 1.7, 0.8)
    for x in (-45.0, -38.0, -31.0):
        for z, face in ((nave[2], "z-"), (nave[3], "z+"), (nave[2] + 1.2, "z+"), (nave[3] - 1.2, "z-")):
            poster(b, x, y + 7.0, z, 4.0, 8.0, "attic_glasswin", face, stone, t=0.16)
    for k in range(3):
        for q in (-1.0, 1.0):
            block(b, rect(-45.0 + k * 5.4, -43.6 + k * 5.4, -99.5 + q * 5.0 - 2.0, -99.5 + q * 5.0 + 2.0), f, f + 1.4, "#7a5030")
            block(b, rect(-43.6 + k * 5.4, -43.0 + k * 5.4, -99.5 + q * 5.0 - 2.0, -99.5 + q * 5.0 + 2.0), f, f + 3.2, "#6a4428")
    tw = rect(-60.0, -50.0, -104.6, -94.6)
    for r in (rect(tw[0], tw[0] + 1.4, tw[2], -102.6), rect(tw[0], tw[0] + 1.4, -96.4, tw[3]), rect(tw[0] + 1.4, tw[1], tw[2], tw[2] + 1.4), rect(tw[0] + 1.4, tw[1], tw[3] - 1.4, tw[3])):
        block(b, r, y, y + 9.4, stone)
    block(b, tw, y + 9.4, y + 26.0, stone)
    block(b, rect(tw[0] - 0.7, tw[1] + 0.7, tw[2] - 0.7, tw[3] + 0.7), y + 26.0, y + 27.0, tone(stone, 1.12))
    for k in range(7):
        q = 4.6 - k * 0.66
        block(b, rect(-55.0 - q, -55.0 + q, -99.6 - q, -99.6 + q), y + 27.0 + k * 2.4, y + 29.4 + k * 2.4, "#5f7a6a" if k % 2 else "#547060")
    b.box([-55.0, y + 45.4, -99.6], [0.5, 3.4, 0.5], BRASS, material="metal", collide=False)
    RIGS["vane"] = (-55.0, y + 47.2, -99.6)
    for face, px, pz in (("z-", -55.0, tw[2]), ("z+", -55.0, tw[3]), ("x-", tw[0], -99.6)):
        poster(b, px, y + 21.0, pz, 5.0, 6.4, "attic_louvre", face, stone, t=0.2)
    _keep(rect(tw[0] - 2.0, nave[1] + 2.0, nave[2] - 2.0, nave[3] + 2.0))
    # the cottage with its garden, the fire station
    _model_house(b, rect(-57.0, -39.0, -84.0, -70.0), y, 10.6, "#f0e2b8", "#c8823a", "x+", "GRAN LIVES HERE", floor="#a87a50", ridge="z")
    block(b, rect(-55.0, -50.6, -82.4, -78.4), f, f + 1.6, "#5a8ac0")                              # a bed, a stove, the cat's own chair
    block(b, rect(-55.6, -55.0, -82.4, -78.4), f, f + 3.4, "#7a5030")
    block(b, rect(-55.0, -51.8, -74.6, -71.4), f, f + 4.2, "#3a3e46")
    b.box([-51.7, f + 1.6, -73.0], [0.24, 1.4, 1.8], "#ff9a3a", material="neon", collide=False)
    _model_house(b, rect(38.0, 57.0, -84.0, -69.0), y, 11.6, "#d8402e", "#4a4e58", "x-", "FIRE", floor="#9aa0a8", ridge="z", sign_bg="#f6c832")
    block(b, rect(41.0, 53.0, -79.6, -73.6), f + 1.0, f + 4.6, "#e8281e")                          # the engine
    block(b, rect(41.0, 45.4, -79.4, -73.8), f + 4.6, f + 7.0, "#c8221a")
    b.box([49.4, f + 4.9, -76.6], [8.0, 0.6, 2.0], "#e8e4da")
    for x in (43.6, 50.4):
        for z in (-79.8, -73.4):
            b.cyl([x, f + 1.0, z], [2.0, 0.5, 2.0], "#26282e", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    b.box([43.0, f + 7.3, -76.6], [1.2, 0.6, 3.0], "#4aa8ff", material="neon", collide=False)
    # the market: a square of sett stones, four stalls, the statue in an egg cup
    lay(b, rect(12.0, 58.0, -112.0, -88.0), y, "attic_setts", "#b8a88a", thick=0.1)
    stripes = ("#d8322a", "#2f7ad0", "#3aa655", "#f08a32")
    for k, (x, z) in enumerate(((19.0, -106.0), (19.0, -94.0), (51.0, -106.0), (51.0, -94.0))):
        c = stripes[k]
        for px in (x - 4.4, x + 4.4):
            for pz in (z - 2.6, z + 2.6):
                block(b, rect(px - 0.3, px + 0.3, pz - 0.3, pz + 0.3), y, y + 8.6, "#f6ecd2")
        for q in range(6):
            b.box([x - 4.5 + q * 1.8, y + 8.9, z], [1.8, 0.5, 6.6], c if q % 2 else "#fffaf0")
            for s in (-1.0, 1.0):
                b.box([x - 4.5 + q * 1.8, y + 8.2, z + s * 3.4], [1.8, 1.2, 0.24], c if q % 2 else "#fffaf0", collide=False)
        block(b, rect(x - 4.0, x + 4.0, z - 1.6, z + 1.6), y, y + 2.8, "#a87044")
        for q in range(8):
            b.box([x - 3.4 + (q % 4) * 2.2, y + 3.3, z - 0.8 + (q // 4) * 1.6], [1.3, 1.0, 1.1], (("#d8322a", "#8ad84a"), ("#f6c832", "#f08a32"), ("#e85a9a", "#8a4ac0"), ("#5cb878", "#c87a2a"))[k][q % 2])
        _keep(rect(x - 6.0, x + 6.0, z - 5.0, z + 5.0))
        RIGS.setdefault("folk", []).append((x, y + 0.1, z + (4.6 if z < -100 else -4.6), 0.0 if z > -100 else math.pi, "talk", 20 + k))
    b.cyl([35.0, y + 1.0, -100.0], [11.0, 2.0, 11.0], "#5ab0d8")
    b.cyl([35.0, y + 3.6, -100.0], [3.0, 3.4, 3.0], "#4a9ac8")
    b.cyl([35.0, y + 5.8, -100.0], [7.6, 1.2, 7.6], "#f6ecd2")
    gold = "#e8b83a"
    for (dx, dy, dz), (w, h, d) in (((0.0, 1.8, 0.5), (2.6, 3.6, 3.0)), ((0.0, 4.6, -0.5), (2.2, 2.0, 2.0)), ((-0.8, 6.0, -0.5), (0.6, 0.9, 0.5)),
                                    ((0.8, 6.0, -0.5), (0.6, 0.9, 0.5)), ((-0.6, 0.9, -1.4), (0.7, 1.8, 0.7)), ((0.6, 0.9, -1.4), (0.7, 1.8, 0.7)),
                                    ((1.7, 0.5, 1.0), (0.7, 0.8, 2.6))):
        b.box([35.0 + dx, y + 6.4 + dy, -100.0 - dz], [w, h, d], gold, material="metal")
    poster(b, 35.0, y + 1.05, -100.0 + 4.75, 5.0, 1.5, sign_decal("BISCUIT - SHE SAT ON US ALL", "#4a9ac8", "#fffaf0", 3.3), "z+", "#4a9ac8", t=0.4)
    _keep(rect(28.0, 42.0, -107.0, -93.0))
    # the people who only go up and down their slots (attic_sliders)
    RIGS["slots"] = [((-57.0, y, -119.6), (57.0, y, -119.6)), ((57.0, y, -116.4), (-57.0, y, -116.4)), ((-3.0, y, -112.0), (-3.0, y, -69.0))]
    for (xa, ya, za), (xb, _yb, zb) in RIGS["slots"]:
        b.box([(xa + xb) / 2.0, y + 0.03, (za + zb) / 2.0], [max(0.5, abs(xb - xa)), 0.06, max(0.5, abs(zb - za))], "#4a4038", collide=False)
    # lamps along the street, a bus shelter, a telephone box that is a die-cast one
    for x in (-37.0, -13.0, 15.0, 39.0):
        b.cyl([x, y + 5.0, -124.6], [0.7, 10.0, 0.7], "#2a4a3a", material="metal")
        b.box([x, y + 10.4, -124.6], [1.6, 1.4, 1.6], "#ffe6a8", material="neon", collide=False)
        b.box([x, y + 11.3, -124.6], [2.0, 0.4, 2.0], "#2a4a3a", collide=False)
    block(b, rect(26.0, 29.6, -86.0, -82.4), y, y + 8.0, "#d8281e")
    for face, px, pz in (("z-", 27.8, -86.0), ("z+", 27.8, -82.4), ("x-", 26.0, -84.2), ("x+", 29.6, -84.2)):
        poster(b, px, y + 4.4, pz, 2.6, 5.6, "attic_win2", face, "#d8281e", t=0.12)
    _keep(rect(24.0, 31.0, -88.0, -80.0))
    for x, z, s in ((-32.0, -86.6, 2.3), (-20.0, -84.0, 2.0), (-64.0, -118.0, 2.4), (66.0, -120.0, 2.2), (12.0, -84.0, 1.9), (-34.0, -73.0, 1.8)):
        _brush_tree(b, x, z, _ground(x, z), s, ("#2f8a4a", "#58a848", "#1f7a58")[int(abs(x)) % 3])


def _tiny_layout(b: ArenaArea, x: float, y: float, z: float, w: float, d: float) -> None:
    """The layout, on the layout: the quilt, the mountain, the two lines, the
    town -- and a speck of a cat."""
    k = w / 370.0
    b.box([x, y + 0.08, z], [w, 0.16, d], GRASS, collide=False)

    def at(px: float, pz: float) -> Tuple[float, float]:
        return x + px * k, z + pz * d / 300.0
    for path, c in ((LANE_A, "#8a8a90"), (LANE_B, "#8a8a90")):
        pts = [p for p in path if abs(p[0]) < 180.0][::6]
        for q, ((ax, az), (bx, bz)) in enumerate(zip(pts, pts[1:])):
            (ax, az), (bx, bz) = at(ax, az), at(bx, bz)
            b.box([(ax + bx) / 2.0, y + 0.2 + 0.004 * (q % 2), (az + bz) / 2.0], [0.12, 0.06, math.hypot(bx - ax, bz - az) + 0.05], c,
                  r=[0.0, math.atan2(bx - ax, bz - az), 0.0], collide=False)
    mx, mz = at(-145.0, -112.0)
    for q in range(3):
        b.box([mx, y + 0.36 + q * 0.42, mz], [2.0 - q * 0.6, 0.42, 1.5 - q * 0.45], ROCK if q < 2 else SNOW)
    sx, sz = at(-144.0, 112.0)
    b.box([sx, y + 0.42, sz], [1.9, 0.56, 0.8], "#d8402e")
    for px, pz, c in ((-50.0, -138.0, "#d8c8a8"), (-25.0, -138.0, "#f0b0b8"), (1.0, -138.0, "#7ab8d8"), (27.0, -138.0, "#e8604a"), (52.0, -138.0, "#b898d8"),
                      (0.0, -57.0, "#e8a86a"), (-38.0, -99.0, "#b8b0a0"), (62.0, 0.0, "#8a2f3a"), (-59.0, 0.0, "#33363e")):
        cx, cz = at(px, pz)
        b.box([cx, y + 0.36, cz], [0.5, 0.42, 0.42], c, collide=False)
    lx, lz = at(0.0, 109.0)
    b.box([lx, y + 0.19, lz], [2.7, 0.08, 1.2], "#a8d8e8", collide=False)
    cx, cz = at(-84.0, 94.0)
    b.box([cx, y + 0.26, cz], [0.42, 0.24, 0.34], "#e8923a", collide=False)


# ================================================================== bobbin town
def _bobbin_town(b: ArenaArea, rng: random.Random) -> None:
    """Bobbin Town: what a sewing box turns into if you let it -- matchbox
    houses with their trays pulled out, towers of cotton reels, a thimble
    for a dome, buttons for paving."""
    y = 21.0
    # three matchboxes standing on their ends of the street
    for x0, x1, c, tray, name in ((110.0, 131.0, "#f0d050", "#f6ecd2", "ODDS"), (135.0, 156.0, "#5ab8c8", "#f0e2c8", "ENDS"), (160.0, 181.0, "#e87a5a", "#f6ecd2", "SUNDRIES")):
        a = rect(x0, x1, -149.0, -129.0)
        building(b, a, y, 12.0, c, t=1.0, roof_colour=tone(c, 0.92), roof_t=0.8, floor_colour=tray, doors={"z+": [(x0 + 1.0, x1 - 1.0, y + 10.6)]}, lights=WARM)
        for s, xx in ((-1.0, x0), (1.0, x1)):                                                 # the striking sides
            b.box([xx + s * 0.06, y + 6.0, -139.0], [0.12, 9.6, 17.0], "#5a3a30", collide=False)
        lay(b, rect(x0 + 1.0, x1 - 1.0, -148.0, -130.0), y + 12.8, "attic_matchlabel", c)
        # the tray, half out into the street: a kerb to step over, its end the counter
        for r in (rect(x0 + 1.0, x0 + 1.6, -129.0, -124.0), rect(x1 - 1.6, x1 - 1.0, -129.0, -124.0)):
            block(b, r, y, y + 1.4, tray)
        poster(b, (x0 + x1) / 2.0, y + 11.4, -129.0, 14.0, 1.8, sign_decal(name, INK, "#ffe08a", 7.8), "z+", INK, t=0.5)
        _keep(rect(x0 - 2.0, x1 + 2.0, -150.0, -123.0))
    f = y + 0.4
    for k in range(8):                                                                       # ODDS: buttons by the jar
        x, z = 113.0 + (k % 4) * 5.0, -146.0 + (k // 4) * 5.4
        b.cyl([x, f + 2.0, z], [3.2, 4.0, 3.2], "#cfe6ec", alpha=0.5, material="glass")
        b.cyl([x, f + 1.3, z], [2.6, 2.4, 2.6], CLOTHES[k], collide=False)
        b.cyl([x, f + 4.2, z], [3.4, 0.5, 3.4], "#d8322a" if k % 2 else "#2f7ad0", collide=False)
    for k in range(5):                                                                       # ENDS: reels up the walls
        _reel(b, 138.0 + k * 3.8, -146.4, f, 1.7, 4.0, CLOTHES[(k * 3) % 8])
        b.cyl([138.0 + k * 3.8, f + 6.0, -146.4], [3.2, 3.6, 3.2], CLOTHES[(k * 5 + 1) % 8])
    block(b, rect(140.0, 151.0, -139.0, -136.0), f, f + 3.0, "#a87044")
    for k in range(4):                                                                       # SUNDRIES: zips, hooks, a tape measure
        block(b, rect(162.4 + k * 4.6, 165.8 + k * 4.6, -147.8, -145.0), f, f + 6.4, SPINES[(k * 2) % 10])
        b.box([164.1 + k * 4.6, f + 3.4, -144.9], [0.8, 5.0, 0.24], STEEL, material="metal", collide=False)
    b.cyl([170.5, f + 1.6, -137.4], [7.0, 3.2, 7.0], "#f6c832")
    b.cyl([170.5, f + 3.3, -137.4], [3.0, 0.3, 3.0], "#2a2826", collide=False)
    # south of the line: reel towers, the thimble hall, the wagon's shed
    for x, z, n, r in ((113.0, -84.0, 3, 4.6), (122.0, -64.0, 2, 5.0), (178.0, -84.6, 4, 4.4)):
        for k in range(n):
            _reel(b, x, z, y + k * 9.0, r, 9.0, CLOTHES[(k * 3 + int(x)) % 8])
        for q in range(4):
            ang = q * math.pi / 2.0
            b.box([x + math.sin(ang) * r * 0.86, y + 4.6, z + math.cos(ang) * r * 0.86], [2.0, 3.0, 0.3], "#fff0b8", r=[0.0, ang, 0.0], material="neon")
    hall = rect(134.0, 164.0, -84.0, -64.0)
    building(b, hall, y, 11.0, "#d8dce2", t=1.2, roof_colour="#aab2ba", roof_t=0.8, eave=0.6, floor_colour="#e8b8c0", lights="#ffe6b8",
             doors={"z-": [(144.0, 154.0, y + 9.4)], "z+": [(144.0, 154.0, y + 9.4)], "x-": [(-78.0, -70.0, y + 9.4)]})
    for k in range(4):
        q = 11.0 - k * 2.4
        b.cyl([149.0, y + 12.8 + k * 2.2, -74.0], [q * 2.0, 2.4, q * 2.0], "#c8ced6" if k % 2 else "#d8dee6", material="metal")
    for ring in range(3):
        for q in range(10):
            ang = q * math.tau / 10.0 + ring * 0.3 + 0.14
            rr = 10.2 - ring * 2.4
            b.box([149.0 + math.sin(ang) * rr, y + 13.0 + ring * 2.2, -74.0 + math.cos(ang) * rr], [0.9, 0.9, 0.9], "#8a929a", material="metal")
    poster(b, 149.0, y + 10.2, hall[2], 24.0, 1.7, sign_decal("THE THIMBLE HALL", "#6a4a7a", "#ffe6b0", 14.0), "z-", "#6a4a7a", t=0.5)
    for z in (-79.0, -69.0):                                                                  # inside: pincushion seats, a needle for a hat stand
        for x in (138.0, 159.0):
            b.cyl([x, f + 1.0, z], [5.0, 2.0, 5.0], "#d8325a")
            for q in range(4):
                b.box([x + math.sin(q * 1.6) * 1.4, f + 2.9, z + math.cos(q * 1.6) * 1.4], [0.24, 1.8, 0.24], STEEL, material="metal", collide=False)
    _keep(rect(108.0, 185.0, -91.0, -58.0))
    # buttons let into the pavement either side of the road
    for k in range(14):
        x, z = 111.0 + (k % 7) * 11.4, (-124.0 if k < 7 else -87.6) + (k % 2) * 1.6
        gy = _ground(x, z)
        if any(abs(_ground(x + dx, z + dz) - gy) > 0.01 for dx in (-2.2, 2.2) for dz in (-2.2, 2.2)):
            continue
        c = CLOTHES[(k * 3 + 1) % 8]
        b.cyl([x, gy + 0.12, z], [4.4, 0.24, 4.4], c, collide=False)
        b.cyl([x, gy + 0.26, z], [3.4, 0.08, 3.4], tone(c, 0.86), collide=False)
        for dx in (-0.6, 0.6):
            b.box([x + dx, gy + 0.32, z], [0.5, 0.06, 0.5], INK, collide=False)
    RIGS["wagon"] = [(112.0, y, -92.4), (181.0, y, -92.4)]


def _big_wheel(b: ArenaArea) -> None:
    """The big wheel: an embroidery hoop on a knitting needle, buttons for
    cars (attic_wheel turns it); its masts are reels one on another."""
    x, z = WHEEL
    y = 21.0
    for s in (-1.0, 1.0):
        zz = z + s * 7.0
        block(b, rect(x - 6.0, x + 6.0, zz - 2.0, zz + 2.0), y, y + 1.6, "#a87044", studs=True)
        block(b, rect(x - 3.6, x + 3.6, zz - 1.8, zz + 1.8), y + 1.6, y + 3.2, "#c8905a", studs=True)
        for k in range(3):
            c = ("#d8402e", "#f6c832", "#2f7ad0")[k]
            b.cyl([x, y + 3.2 + k * 7.0 + 3.5, zz], [4.4, 7.0, 4.4], c)
            b.cyl([x, y + 3.2 + k * 7.0 + 0.4, zz], [5.2, 0.8, 5.2], "#d8a868")
            b.cyl([x, y + 3.2 + k * 7.0 + 6.6, zz], [5.2, 0.8, 5.2], "#d8a868")
        b.box([x, y + 25.2, zz], [2.6, 2.6, 3.0], BRASS, material="metal")
    b.cyl([x, y + 25.0, z], [1.2, 17.0, 1.2], STEEL, r=[math.pi / 2.0, 0.0, 0.0], material="metal", collide=False)
    RIGS["wheel"] = (x, y + 25.0, z, 18.5)
    # the pay box: a thimble with a window
    b.cyl([x - 21.0, y + 4.0, z + 5.0], [6.0, 8.0, 6.0], "#d8dee6", material="metal")
    b.cyl([x - 21.0, y + 8.4, z + 5.0], [5.0, 0.9, 5.0], "#c8ced6", material="metal")
    b.box([x - 21.0, y + 4.6, z + 2.3], [3.0, 2.4, 0.4], "#ffe6a8", material="neon")
    b.box([x - 21.0, y + 2.6, z + 2.1], [4.4, 0.8, 0.5], "#d8322a", decal=sign_decal("1 BUTTON", "#d8322a", "#fff0c0", 5.0), r=[0.0, math.pi, 0.0])
    _keep(rect(x - 26.0, x + 24.0, z - 11.0, z + 11.0))


# ============================================================ the house of cards
def _lean(b: ArenaArea, x: float, foot: float, y0: float, y1: float, z0: float, z1: float, deco: Sequence[str], c: str = "#fbf7ee") -> None:
    """Playing cards leaning from a foot at ``foot`` up to a ridge at ``x``:
    the cards as they look, and a staircase of clear solids where they are."""
    h, run = y1 - y0, x - foot
    tilt = math.atan2(run, h)
    length = math.hypot(run, h)
    n = len(deco)
    w = (z1 - z0) / n
    out = 1.0 if foot > x else -1.0                      # the side the card's back faces
    mx, my = (x + foot) / 2.0, (y0 + y1) / 2.0
    for k, dec in enumerate(deco):
        z = z0 + (k + 0.5) * w
        for q, (d, col) in enumerate(((dec, c), ("attic_card_back", "#c8322a"))):
            face = out if q else -out
            b.box([mx + face * 0.12 * math.cos(tilt), my + face * 0.12 * math.sin(abs(tilt)) * (1.0 if q else -1.0), z],
                  [w - 0.3, length, 0.2], col, r=[-abs(tilt) if q else abs(tilt), face * math.pi / 2.0, 0.0], collide=False, decal=d)
    m = 5
    for k in range(m):
        a, c1 = y0 + h * k / m, y0 + h * (k + 1) / m
        xm = foot + run * (k + 0.5) / m
        half = min(0.9, abs(x - xm) - 0.02, abs(xm - foot) + 0.07)
        block(b, rect(xm - half, xm + half, z0 + 0.1, z1 - 0.1), a, c1, "#ffffff", alpha=0.0)


def _card_house(b: ArenaArea) -> None:
    """A house of cards three storeys high -- somebody with steadier hands
    than anybody here -- to walk through, climb, and hold your breath on."""
    y = 21.0
    fronts = ("attic_card_k", "attic_card_a", "attic_card_q", "attic_card_q")
    z0, z1 = 28.0, 55.0
    for k in range(3):
        cx = 126.0 + k * 14.0
        _lean(b, cx, cx - 6.9, y, y + 13.0, z0, z1, (fronts[k], fronts[(k + 1) % 4]))
        _lean(b, cx, cx + 6.9, y, y + 13.0, z0, z1, (fronts[(k + 2) % 4], fronts[(k + 3) % 4]))
    d0 = y + 13.5
    slab(b, rect(118.6, 161.4, z0, z1), d0, 0.5, "#fbf7ee")
    for k in range(3):
        for q in range(2):
            lay(b, rect(119.2 + k * 14.2, 132.8 + k * 14.2, z0 + 0.6 + q * 13.4, z0 + 12.8 + q * 13.4), d0, "attic_card_back" if (k + q) % 2 else fronts[(k + q) % 4], "#fbf7ee", math.pi / 2.0, thick=0.06)
    z2 = 35.0
    for k in range(2):
        cx = 133.0 + k * 14.0
        _lean(b, cx, cx - 6.9, d0, d0 + 11.0, z2, z1, (fronts[(k + 1) % 4], fronts[(k + 3) % 4]))
        _lean(b, cx, cx + 6.9, d0, d0 + 11.0, z2, z1, (fronts[k], fronts[(k + 2) % 4]))
    d1 = d0 + 11.5
    slab(b, rect(125.6, 154.4, z2, z1), d1, 0.5, "#fbf7ee")
    for k in range(2):
        lay(b, rect(126.4 + k * 14.0, 139.4 + k * 14.0, z2 + 0.8, z1 - 0.8), d1, "attic_card_back" if k else fronts[2], "#fbf7ee", thick=0.06)
    _lean(b, 140.0, 133.4, d1, d1 + 11.0, z2 + 5.0, z1 - 1.0, (fronts[0],))
    _lean(b, 140.0, 146.6, d1, d1 + 11.0, z2 + 5.0, z1 - 1.0, (fronts[1],))
    RIGS["joker"] = (140.0, d1 + 11.0, 47.0)
    # dominoes up to the first floor, from both ends; and on to the second
    tiles = DOMINO + ("#f2eee4",)
    _steps(b, "x", 119.0, 146.0, 20.6, 28.0, y, d0, tiles, rise=1.6, fill=y - 0.6)
    _steps(b, "x", 161.0, 134.0, 55.0, 62.0, y, d0, tiles, rise=1.6, fill=y - 0.6)
    _steps(b, "x", 121.0, 146.0, 28.4, 34.6, d0, d1, tiles, rise=1.6, fill=d0)
    b.mark("perch", 130.0, d1, 48.0)
    _keep(rect(112.0, 168.0, 18.0, 64.0))


# ================================================================ the goods yard
def _goods_yard(b: ArenaArea, rng: random.Random) -> None:
    """The goods yard on the quay: a gantry crane over the line to climb,
    cork rocks up to it on one side and a stair of crates on the other,
    dominoes in stacks, sugar by the lump."""
    y = 21.0
    xa, xb = CRANE_X
    legs = "#e8b02a"
    for x in (xa, xb):
        for z in (100.0, 124.0):
            block(b, rect(x - 1.3, x + 1.3, z - 1.3, z + 1.3), y - 1.2, y + 18.0, legs)
            block(b, rect(x - 2.2, x + 2.2, z - 2.2, z + 2.2), y - 1.4, y + 1.0, "#8a8e96")
        for k in range(5):
            b.box([x, y + 3.6 + k * 3.0, 100.0], [2.74, 1.2, 2.74], "#26282e", collide=False)
            b.box([x, y + 3.6 + k * 3.0, 124.0], [2.74, 1.2, 2.74], "#26282e", collide=False)
    deck = rect(xa - 2.0, xb + 2.0, 97.0, 127.0)
    slab(b, deck, y + 19.0, 1.0, legs, studs=True)
    _fence(b, "z", xa - 1.6, 97.6, 126.4, y + 19.0, post="#26282e", rope="#26282e")
    _fence(b, "z", xb + 1.6, 97.6, 126.4, y + 19.0, gaps=((118.0, 127.0),))
    poster(b, xa - 2.0, y + 18.5, 112.0, 22.0, 1.4, sign_decal("BIG YELLOW - MAX LOAD 1 PEANUT", "#26282e", "#ffe08a", 15.0), "x-", "#26282e", t=0.2)
    RIGS["crane"] = (119.0, y + 17.8, 98.0, 126.0)
    _steps(b, "z", 68.0, 97.0, 115.0, 123.0, y, y + 19.0, (CARD, CARD_DARK, "#d8b080"), rise=1.6, fill=y - 1.0)
    for s, xx in ((-1.0, 115.0), (1.0, 123.0)):
        for z, yy, w in ((80.0, 3.6, 5.0), (86.0, 5.4, 7.0), (92.4, 9.6, 7.0), (93.4, 3.4, 6.0)):
            poster(b, xx, y + yy, z, w, w * 0.66, "attic_carton", "x-" if s < 0 else "x+", CARD, t=0.12)
        for k in range(4):                                                     # parcel tape, and what it says on it
            b.box([xx + s * 0.05, y + 2.0 + k * 3.8, 84.4 + k * 3.6], [0.14, 0.9, 8.4], "#d8322a" if k % 2 else "#f6ecd2", collide=False)
    b.mark("perch", 119.0, y + 19.0, 104.0)
    # cork rocks: from the quay's edge up to the crane
    c = CORKS
    for x0, x1, z0, z1, h, col in ((129.0, 136.0, 118.0, 127.0, 17.4, CORK), (136.0, 143.0, 121.0, 131.0, 15.6, CORK_DARK), (143.0, 150.0, 122.0, 134.0, 13.8, CORK),
                                   (150.0, 157.0, 124.0, 137.0, 12.0, "#b88852"), (157.0, 164.0, 124.0, 138.0, 10.2, CORK_DARK), (164.0, 171.0, 125.0, 139.0, 8.4, CORK),
                                   (171.0, 178.0, 126.0, 140.0, 6.6, "#b88852"), (178.0, 184.4, 126.0, 141.0, 4.8, CORK_DARK),
                                   (136.0, 150.0, 134.0, 149.0, 9.0, "#b88852"), (150.0, 164.0, 138.0, 149.4, 6.0, CORK), (129.0, 136.0, 127.0, 149.0, 12.4, CORK_DARK),
                                   (178.0, 184.4, 141.0, 149.0, 3.2, CORK), (171.0, 178.0, 140.0, 149.0, 4.0, CORK_DARK), (164.0, 171.0, 139.0, 149.2, 4.8, "#b88852")):
        block(b, rect(x0, x1, z0, z1), y - 0.8, y + h, lit(col, x0, z0), studs=True)
        for q in range(3):
            u, v = x0 + 1.0 + (x0 * 3.1 + q * 2.3) % (x1 - x0 - 2.0), z0 + 1.0 + (z0 * 1.7 + q * 4.1) % (z1 - z0 - 2.0)
            b.box([u, y + h + 0.03, v], [1.0 + q * 0.3, 0.06, 0.7], "#7a5430", collide=False)
            # the bark side: rough, in ribs of light and dark, lichen where it is damp
            for s, zz in ((-1.0, z0), (1.0, z1)):
                w, up = 0.9 + 0.5 * ((q + int(x0)) % 3), h * (0.5 + 0.16 * ((q * 2 + int(z0)) % 4))
                b.box([x0 + (q + 0.5) * (x1 - x0) / 3.0, y + up / 2.0 - 0.3, zz + s * 0.06], [w, up, 0.16], tone(col, 0.74 if q % 2 else 1.18), collide=False)
            for s, xx in ((-1.0, x0), (1.0, x1)):
                up = h * (0.45 + 0.15 * ((q + int(z0)) % 4))
                b.box([xx + s * 0.06, y + up / 2.0 - 0.3, z0 + (q + 0.5) * (z1 - z0) / 3.0], [0.16, up, 1.2], tone(col, 0.76 if q % 2 else 1.16), collide=False)
        if int(x0) % 2:
            _sponge(b, x0 + 1.8, z1 - 1.8, y + h, 0.62, "#8ac84a" if int(z0) % 2 else "#e8a0c0")
    # a halt's worth of clutter north of the line: dominoes, sugar, a tin
    for x, z, n in ((134.0, 66.0, 5), (142.6, 66.4, 3), (134.4, 74.6, 2), (178.0, 80.0, 6)):
        for k in range(n):
            block(b, rect(x - 3.6, x + 3.6, z - 1.9, z + 1.9), y - 0.3 if k == 0 else y + k * 1.5, y + (k + 1) * 1.5, DOMINO[k % 2])
            for q in (-1.0, 1.0):
                b.box([x + q * 1.8, y + k * 1.5 + 0.8, z + 1.94], [0.7, 0.7, 0.1], "#f6f2e8", collide=False)
        _keep(rect(x - 5.0, x + 5.0, z - 3.6, z + 3.6))
    for k, (dx, dz, up) in enumerate(((0, 0, 0), (1, 0, 0), (2, 0, 0), (0, 1, 0), (1, 1, 0), (0, 0, 1), (1, 0, 1), (0, 0, 2))):
        x, z = 158.0 + dx * 4.4, 66.0 + dz * 4.4
        block(b, rect(x - 2.1, x + 2.1, z - 2.1, z + 2.1), y - 0.3 + up * 4.2 + (0.3 if up else 0.0), y + (up + 1) * 4.2, "#fbfaf6" if k % 2 else "#f0eee6", studs=True)
    _keep(rect(154.0, 170.0, 62.0, 74.0))
    b.cyl([150.0, y + 4.0, 81.0], [10.0, 8.0, 10.0], "#2f7ad0", material="metal")
    b.cyl([150.0, y + 8.3, 81.0], [10.4, 0.8, 10.4], "#d8dce0", material="metal")
    for q in range(3):
        b.box([150.0 + (q - 1) * 3.0, y + 4.2, 75.94 + (0.6 if q != 1 else 0.0)], [2.6, 4.0, 0.2], "#f6ecd2", collide=False)
    _keep(rect(143.0, 157.0, 74.0, 88.0))
    # a siding with wagons of pencils and peanuts
    for q in (-1.6, 1.6):
        b.box([162.0, y + 0.08, 86.0 + q - 4.0], [40.0, 0.16, 0.36], STEEL, material="metal", collide=False)
    _keep(rect(108.0, 129.0, 64.0, 130.0))
    _keep(rect(128.0, 185.0, 121.0, 150.0))


# ==================================================================== the lake
def _lake(b: ArenaArea, rng: random.Random) -> None:
    """Mirror Lake is Gran's dressing-table mirror let into the board: walk
    on it, if you do not mind your reflection.  Walnut boats, a salt-cellar
    lighthouse on a spill of blue paint, cocktail umbrellas, a lake railway.
    And the tin carousel on the way down to it."""
    y = 18.0
    x0, x1, z0, z1 = LAKE
    slab(b, rect(x0 + 2.0, x1 - 2.0, z0 + 2.0, z1 - 2.0), y + 0.3, 0.6, "#a8d4e4")
    lay(b, rect(x0 + 2.0, x1 - 2.0, z0 + 2.0, z1 - 2.0), y + 0.3, "attic_mirror", "#a8d4e4", thick=0.06)
    silver = "#d8dee4"
    for r in (rect(x0, x1, z0, z0 + 2.0), rect(x0, x1, z1 - 2.0, z1), rect(x0, x0 + 2.0, z0 + 2.0, z1 - 2.0), rect(x1 - 2.0, x1, z0 + 2.0, z1 - 2.0)):
        block(b, r, y - 0.3, y + 1.1, silver, material="metal")
    for x in (x0 + 1.0, x1 - 1.0):
        for z in (z0 + 1.0, z1 - 1.0):
            b.cyl([x, y + 1.0, z], [5.4, 1.6, 5.4], "#e8ecf0", material="metal")
            b.cyl([x, y + 2.0, z], [2.6, 0.4, 2.6], "#d85a9a", collide=False)
    # a landing stage of lolly sticks out over the glass
    for k in range(9):
        block(b, rect(-3.6, 3.6, z0 - 3.0 + k * 2.6, z0 - 0.6 + k * 2.6), y + 1.1, y + 1.7, "#f0a0b0" if k % 3 == 0 else ("#a0d8b0" if k % 3 == 1 else "#f6e0b0"))
    for z in (z0 + 6.0, z0 + 18.0):
        for x in (-3.9, 3.9):
            _match(b, x, z, y + 0.3, 4.4, 0.7)
    # cocktail umbrellas and towels on the north shore, a row of bathing huts at each side
    for k, (x, z) in enumerate(((-44.0, 76.6), (-32.0, 77.0), (24.0, 77.0), (36.0, 76.6))):
        gy = _ground(x, z)
        c = ("#d8322a", "#2f7ad0", "#f6c832", "#d85a9a")[k]
        b.box([x, gy + 4.6, z], [0.4, 9.2, 0.4], "#e8cfa0")
        b.cone([x, gy + 9.4, z], [9.0, 2.6, 9.0], c, collide=False)
        b.cone([x, gy + 9.9, z], [5.0, 1.8, 5.0], "#fff6dc", collide=False)
        b.box([x + 4.4, gy + 0.08, z - 0.4], [2.4, 0.16, 4.6], ("#5cb878", "#f08a32", "#45a4cc", "#8c74cc")[k], collide=False)
        _keep(rect(x - 4.0, x + 7.0, z - 4.0, z + 4.0))
    for s in (-1.0, 1.0):
        for k in range(4):
            x, z = s * 60.0, 88.0 + k * 9.0
            if not _off_track(x, z, 4.0, 8.0):
                continue
            gy = min(_ground(x + dx, z + dz) for dx in (-3.0, 3.0) for dz in (-3.0, 3.0))
            c = ("#e85a4a", "#f6c832", "#3a9ad8", "#5cb878")[k]
            r = rect(x - 3.0, x + 3.0, z - 3.2, z + 3.2)
            block(b, r, gy, gy + 8.0, c)
            for q in range(3):
                b.box([x - s * 3.04, gy + 4.0, z - 2.2 + q * 2.2], [0.1, 7.8, 1.0], "#fffaf0", collide=False)
            block(b, rect(r[0] - 0.4, r[1] + 0.4, r[2] - 0.4, r[3] + 0.4), gy + 8.0, gy + 8.7, tone(c, 0.8))
            _keep(rect(x - 4.0, x + 4.0, z - 4.0, z + 4.0))
    # the salt light, and the paint nobody wiped up
    x, z = 64.0, 133.0
    gy = max(_ground(x + dx, z + dz) for dx in (-4.0, 4.0) for dz in (-4.0, 4.0))
    b.cyl([x, gy + 1.0, z], [17.0, 2.0, 17.0], "#3a8ae0")
    b.cyl([x, gy + 11.0, z], [10.0, 18.0, 10.0], "#eef4f6")
    for k in range(3):
        b.cyl([x, gy + 5.0 + k * 5.6, z], [10.2, 2.4, 10.2], "#d8322a")
    b.cyl([x, gy + 20.6, z], [13.0, 1.2, 13.0], silver, material="metal")
    b.cyl([x, gy + 23.6, z], [7.4, 4.8, 7.4], "#fff2b8", material="neon", alpha=0.9)
    b.cyl([x, gy + 26.8, z], [10.0, 1.6, 10.0], silver, material="metal")
    b.sphere([x, gy + 28.0, z], [7.6, 5.0, 7.6], silver, material="metal", collide=False)
    for k in range(5):
        ang = k * math.tau / 5.0
        b.box([x + math.sin(ang) * 1.8, gy + 30.4, z + math.cos(ang) * 1.8], [0.5, 0.3, 0.5], "#26282e", collide=False)
    poster(b, x, gy + 8.0, z - 4.9, 5.0, 3.0, sign_decal("SALT", "#eef4f6", "#d8322a", 1.7), "z-", "#eef4f6", t=0.4)
    RIGS["salt"] = (x, gy + 23.6, z)
    _keep(rect(x - 10.0, x + 10.0, z - 10.0, z + 10.0))
    # the lake railway: a loop of N-for-nuisance gauge right round the glass
    lx, za, zb = 53.4, 76.6, 141.4
    for r in (rect(-lx, lx, za - 1.4, za + 1.4), rect(-lx, lx, zb - 1.4, zb + 1.4), rect(-lx - 1.4, -lx + 1.4, za + 1.4, zb - 1.4), rect(lx - 1.4, lx + 1.4, za + 1.4, zb - 1.4)):
        block(b, r, y - 0.3, y + 0.1, "#9a9084", collide=False)
    for d in (-0.7, 0.7):
        for zz, s in ((za, 1.0), (zb, -1.0)):
            b.box([0.0, y + 0.18, zz + d], [2 * lx + 2 * s * d, 0.16, 0.24], STEEL, material="metal", collide=False)
        for xx, s in ((-lx, 1.0), (lx, -1.0)):
            b.box([xx + d, y + 0.18, (za + zb) / 2.0], [0.24, 0.16, zb - za - 0.24 - 2 * s * d * 1.0], STEEL, material="metal", collide=False)
    RIGS["lakeline"] = [(-lx, y + 0.2, za), (lx, y + 0.2, za), (lx, y + 0.2, zb), (-lx, y + 0.2, zb)]
    RIGS["boats"] = (0.0, y + 0.4, 112.0, 36.0, 20.0)
    RIGS["swans"] = (-22.0, y + 0.4, 122.0, 12.0, 7.0)
    _keep(rect(LAKE[0] - 6.0, LAKE[1] + 6.0, LAKE[2] - 6.0, LAKE[3] + 8.0))
    # the carousel: its deck and its top are here, the horses are the client's
    cx, cz = CAROUSEL
    gy = 19.0
    b.cyl([cx, gy + 0.5, cz], [27.0, 1.0, 27.0], "#d8402e")
    b.cyl([cx, gy + 1.04, cz], [23.0, 0.12, 23.0], "#f6e0b0", collide=False)
    b.cyl([cx, gy + 8.4, cz], [4.4, 14.8, 4.4], "#f6c832", material="metal")
    for k in range(8):
        ang = (k + 0.5) * math.tau / 8.0
        b.box([cx + math.sin(ang) * 2.2, gy + 7.4, cz + math.cos(ang) * 2.2], [1.5, 8.0, 0.2], "#8ad0e8" if k % 2 else "#f08ab0", r=[0.0, ang, 0.0], collide=False)
    b.cyl([cx, gy + 15.4, cz], [28.0, 1.2, 28.0], "#2f7ad0", collide=False)
    b.cone([cx, gy + 18.6, cz], [27.0, 5.4, 27.0], "#d8322a", collide=False)
    b.cone([cx, gy + 19.6, cz], [15.0, 4.6, 15.0], "#fff0c8", collide=False)
    b.sphere([cx, gy + 22.2, cz], [2.0, 2.0, 2.0], BRASS, material="metal", collide=False)
    for k in range(16):
        ang = k * math.tau / 16.0
        b.box([cx + math.sin(ang) * 13.9, gy + 14.4, cz + math.cos(ang) * 13.9], [4.4, 1.6, 0.3], "#f6c832" if k % 2 else "#d8322a", r=[0.0, ang, 0.0], collide=False)
    RIGS["carousel"] = (cx, gy + 1.1, cz, 10.0)
    b.box([cx - 17.5, gy + 2.2, cz - 2.0], [1.0, 4.4, 1.0], "#2f6e4c")
    b.box([cx - 17.5, gy + 5.6, cz - 2.0], [6.0, 2.6, 0.5], CREAM, decal=sign_decal("WIND ME UP", CREAM, "#c8322a", 2.3), r=[0.0, math.pi, 0.0])
    _keep(rect(cx - 21.0, cx + 16.0, cz - 16.0, cz + 16.0))


# ================================================================ the tea party
TABLE = rect(302.0, 350.0, -24.0, 24.0)
TABLE_Y = 21.0


def _doll_seat(b: ArenaArea, x: float, z: float, c: str, y: float = 0.0) -> None:
    """A cotton reel for somebody to sit on."""
    b.cyl([x, y + 1.0, z], [19.0, 2.0, 19.0], "#d8a868")
    b.cyl([x, y + 5.5, z], [16.0, 7.0, 16.0], c)
    b.cyl([x, y + 10.0, z], [19.0, 2.0, 19.0], "#d8a868")


def _tea_party(b: ArenaArea, rng: random.Random) -> None:
    """The dolls' tea party, laid out on a doily between the bookcase and the
    suitcase, and nobody has moved for years.  Have they?  Under the cloth
    it is somebody's hiding place; on the table there is still a slice."""
    # the doily: rings of paper lace on the boards
    for d, up, c in ((74.0, 0.10, "#fbf8f0"), (66.0, 0.14, "#efe6d4"), (62.0, 0.18, "#fbf8f0"), (44.0, 0.22, "#f2e8d8"), (40.0, 0.26, "#fbf8f0")):
        b.cyl([326.0, up / 2.0, 0.0], [d, up, d], c, collide=False)
    for k in range(20):
        ang = k * math.tau / 20.0
        b.cyl([326.0 + math.sin(ang) * 38.0, 0.07, math.cos(ang) * 38.0], [8.0, 0.14, 8.0], "#fbf8f0", collide=False)
        b.cyl([326.0 + math.sin(ang) * 38.0, 0.09, math.cos(ang) * 38.0], [3.4, 0.18, 3.4], "#d8b48c", collide=False)
    # the table: four turned legs, the cloth hanging, a way in at every side
    t, y = TABLE, TABLE_Y
    for x in (t[0] + 3.0, t[1] - 3.0):
        for z in (t[2] + 3.0, t[3] - 3.0):
            block(b, rect(x - 1.6, x + 1.6, z - 1.6, z + 1.6), 0.0, y - 1.4, "#f6f2ea")
            for q in range(3):
                b.box([x, 4.0 + q * 5.0, z], [4.2, 1.2, 4.2], "#e8a8b8", collide=False)
    slab(b, t, y, 1.4, "#f6f2ea")
    for i in range(6):
        for j in range(6):
            c = "#e85a6a" if (i + j) % 2 else "#fbf4f0"
            block(b, rect(t[0] + i * 8.0, t[0] + (i + 1) * 8.0, t[2] + j * 8.0, t[2] + (j + 1) * 8.0), y, y + 0.35, c, studs=True)
    for k in range(6):                                                                      # the cloth's skirts, swagged
        for side in range(4):
            c = "#e85a6a" if (k + side) % 2 else "#fbf4f0"
            drop = (5.4, 7.4, 8.6, 8.6, 7.4, 5.4)[k]
            if side < 2:
                z = (t[2] - 0.5) if side == 0 else t[3]
                block(b, rect(t[0] + k * 8.0, t[0] + (k + 1) * 8.0, z, z + 0.5), y + 0.35 - drop, y + 0.35, c)
            else:
                x = (t[0] - 0.5) if side == 2 else t[1]
                block(b, rect(x, x + 0.5, t[2] + k * 8.0, t[2] + (k + 1) * 8.0), y + 0.35 - drop, y + 0.35, c)
    top = y + 0.35
    # sugar lumps up to it on two sides
    lump = ("#fbfaf6", "#efece2")
    _steps(b, "z", 56.0, 24.5, 306.0, 314.0, 0.0, top, lump, rise=1.6, fill=-0.3)
    _steps(b, "z", -56.0, -24.5, 338.0, 346.0, 0.0, top, lump, rise=1.6, fill=-0.3)
    # what is on it: the pot, cups to stand in, a plate of biscuits, the last slice
    b.cyl([326.0, top + 5.0, 0.0], [15.0, 10.0, 15.0], "#f4f8fa")
    b.sphere([326.0, top + 9.6, 0.0], [15.4, 6.0, 15.4], "#f4f8fa", collide=False)
    b.cyl([326.0, top + 13.0, 0.0], [3.0, 1.6, 3.0], "#e85a8a", collide=False)
    b.box([335.6, top + 7.4, 0.0], [7.0, 1.8, 1.8], "#f4f8fa", r=[0.0, 0.0, 0.6], collide=False)
    b.add("torus", [317.2, top + 6.0, 0.0], [8.0, 5.0, 8.0], "#f4f8fa", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    for k in range(8):
        ang = k * math.tau / 8.0
        b.box([326.0 + math.sin(ang) * 7.6, top + 5.0, math.cos(ang) * 7.6], [2.4, 2.4, 0.2], "#e85a8a" if k % 2 else "#5ab8a8", r=[0.0, ang, math.pi / 4.0], collide=False)
    RIGS["teapot"] = (339.6, top + 10.2, 0.0)
    for x, z, c in ((342.0, -13.0, "#8ad0e8"), (342.0, 14.0, "#f6c0d0"), (309.0, -14.0, "#c8e8a8")):
        b.cyl([x, top + 0.3, z], [10.0, 0.6, 10.0], "#fbf8f4")
        b.cyl([x, top + 2.6, z], [6.6, 4.4, 6.6], c)
        b.cyl([x, top + 4.86, z], [5.8, 0.12, 5.8], "#8a4a22", collide=False)
        b.add("torus", [x + 4.0, top + 2.8, z], [3.2, 2.0, 3.2], c, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        RIGS.setdefault("steam", []).append((x, top + 5.2, z))
    b.cyl([309.0, top + 0.4, 13.0], [13.0, 0.8, 13.0], "#fbf8f4")
    for k in range(4):
        b.cyl([309.0 + (k % 2) * 1.4 - 0.7, top + 1.4 + k * 1.2, 13.0 + (k // 2) * 1.0 - 0.5], [7.0, 1.2, 7.0], "#d8a25a" if k % 2 else "#8a5230")
    b.cyl([328.0, top + 0.4, 16.0], [11.0, 0.8, 11.0], "#fbf8f4")                             # cake
    block(b, rect(325.4, 330.6, 13.0, 19.0), top + 0.8, top + 3.0, "#f0c878")
    block(b, rect(325.4, 330.6, 13.0, 19.0), top + 3.0, top + 3.7, "#e85a6a")
    block(b, rect(325.4, 330.6, 13.0, 19.0), top + 3.7, top + 5.8, "#f0c878")
    block(b, rect(325.2, 330.8, 12.8, 19.2), top + 5.8, top + 6.7, "#fffaf4")
    b.sphere([328.0, top + 7.6, 16.0], [1.8, 1.8, 1.8], "#d8182a", collide=False)
    b.mark("perch", 322.0, top, -14.0)
    # under the cloth: cushions, a jar of fireflies that are fairy lights
    for x, z, c in ((312.0, -12.0, "#4aa0c0"), (340.0, 12.0, "#e8a03a"), (324.0, 0.0, "#8a5ac0")):
        block(b, rect(x - 4.0, x + 4.0, z - 4.0, z + 4.0), 0.2, 1.8, c, studs=True)
    strip_light(b, 326.0, 0.0, y - 1.4, 30.0, "x", "#ffd8b0")
    strip_light(b, 326.0, 14.0, y - 1.4, 30.0, "x", "#ffd8b0")
    strip_light(b, 326.0, -14.0, y - 1.4, 30.0, "x", "#ffd8b0")
    # who came: a rag doll, a bear, a rabbit; their heads turn when you are not looking (attic_dolls)
    _rag_doll(b, 372.0, 0.0)
    _bear(b, 326.0, -50.0, 1.0)
    _rabbit(b, 326.0, 50.0, -1.0)
    _dummy(b, 386.0, -52.0)
    # the dolls' pram, somebody's dropped spoon for a ramp to nowhere
    b.box([272.0, 0.5, 34.0], [26.0, 0.6, 2.4], "#d8dee4", material="metal", r=[0.0, 0.5, 0.0], collide=False)
    b.sphere([260.0, 0.7, 27.4], [9.0, 1.2, 6.0], "#d8dee4", material="metal", r=[0.0, 0.5, 0.0], collide=False)
    for k in range(7):                                                                      # crumbs
        x, z = 291.0 + (k * 23.7) % 60.0, -34.0 + (k * 31.3) % 68.0
        if TABLE[0] - 4.0 < x < TABLE[1] + 4.0 and abs(z) < 28.0:
            continue
        b.box([x, 0.7, z], [1.8, 1.4, 1.5], "#d8a25a")
    _keep(rect(290.0, 400.0, -72.0, 72.0))


def _rag_doll(b: ArenaArea, x: float, z: float) -> None:
    """A rag doll on a reel, looking west at the teapot: legs stuck out,
    pinafore, plaits.  (Her head is the client's.)"""
    _doll_seat(b, x + 2.0, z, "#e85a9a")
    skin, frock, pin = "#f2d2b0", "#4a7ac8", "#fbf6ee"
    block(b, rect(x - 5.0, x + 7.0, z - 8.0, z + 8.0), 11.0, 17.0, frock)
    block(b, rect(x - 3.0, x + 5.4, z - 6.0, z + 6.0), 17.0, 30.0, frock)
    block(b, rect(x - 3.5, x - 3.0, z - 5.0, z + 5.0), 14.0, 28.0, pin)
    block(b, rect(x - 5.5, x - 5.0, z - 7.0, z + 7.0), 11.4, 16.0, pin)
    for s in (-1.0, 1.0):
        block(b, rect(x - 18.0, x - 5.0, z + s * 4.4 - 2.2, z + s * 4.4 + 2.2), 11.2, 15.4, "#fbf6ee")
        for q in range(3):
            block(b, rect(x - 16.4 + q * 4.0, x - 14.6 + q * 4.0, z + s * 4.4 - 2.3, z + s * 4.4 + 2.3), 11.1, 15.5, "#d8322a", collide=False)
        block(b, rect(x - 23.0, x - 18.0, z + s * 4.4 - 2.6, z + s * 4.4 + 2.6), 10.0, 18.4, "#26222a")
        block(b, rect(x - 2.0, x + 3.0, z + s * 8.4 - 2.4, z + s * 8.4 + 2.4), 20.0, 29.4, frock)
        block(b, rect(x - 9.0, x + 1.0, z + s * 8.4 - 1.9, z + s * 8.4 + 1.9), 17.0, 21.0, skin)
    RIGS.setdefault("dolls", []).append((x + 1.0, 30.0, z, -math.pi / 2.0, "doll"))


def _bear(b: ArenaArea, x: float, z: float, s: float) -> None:
    """The bear, who has been loved nearly bald, facing the table."""
    _doll_seat(b, x, z - s * 2.0, "#3aa655")
    fur, pad = "#c88a4a", "#e8c08a"
    block(b, rect(x - 8.0, x + 8.0, z - 7.0, z + 6.0), 11.0, 28.0, fur)
    block(b, rect(x - 5.0, x + 5.0, z + s * 6.0, z + s * 6.6), 13.0, 25.0, pad)
    for q in (-1.0, 1.0):
        block(b, rect(x + q * 5.4 - 3.0, x + q * 5.4 + 3.0, z + s * 6.6, z + s * 16.0), 10.4, 16.4, fur)
        block(b, rect(x + q * 5.4 - 2.4, x + q * 5.4 + 2.4, z + s * 16.0, z + s * 16.6), 11.0, 15.8, pad)
        block(b, rect(x + q * 10.0 - 2.4, x + q * 10.0 + 2.4, z - 3.0, z + 3.4), 16.0, 27.0, fur)
        block(b, rect(x + q * 10.0 - 2.2, x + q * 10.0 + 2.2, z + s * 3.0, z + s * 10.0), 15.0, 19.6, fur)
    b.box([x, 27.4, z + s * 6.3], [7.0, 2.4, 1.2], "#d8322a")
    RIGS.setdefault("dolls", []).append((x, 28.0, z, 0.0 if s > 0 else math.pi, "bear"))


def _rabbit(b: ArenaArea, x: float, z: float, s: float) -> None:
    """A velveteen rabbit in a waistcoat, facing the table."""
    _doll_seat(b, x, z - s * 2.0, "#f08a32")
    fur, coat = "#d8d0c8", "#6a4aa0"
    block(b, rect(x - 6.6, x + 6.6, z - 6.0, z + 5.4), 11.0, 17.0, fur)
    block(b, rect(x - 6.0, x + 6.0, z - 5.4, z + 4.8), 17.0, 27.0, coat)
    block(b, rect(x - 2.2, x + 2.2, z + s * 5.4 if s > 0 else z - 6.0, (z + s * 5.4 if s > 0 else z - 6.0) + s * 0.5), 15.0, 26.4, "#fbf6ee")
    for q in (-1.0, 1.0):
        block(b, rect(x + q * 4.4 - 2.4, x + q * 4.4 + 2.4, z + s * 5.8, z + s * 17.0), 10.4, 15.0, fur)
        block(b, rect(x + q * 7.8 - 1.8, x + q * 7.8 + 1.8, z - 2.6, z + 2.6), 16.4, 26.0, coat)
        block(b, rect(x + q * 7.8 - 1.7, x + q * 7.8 + 1.7, z + s * 2.6, z + s * 9.0), 15.6, 19.0, fur)
        b.box([x + q * 1.0, 21.0 + q * 2.0, z + s * 6.1], [0.8, 0.8, 0.3], "#f6c832", collide=False)
    RIGS.setdefault("dolls", []).append((x, 27.0, z, 0.0 if s > 0 else math.pi, "rabbit"))


def _dummy(b: ArenaArea, x: float, z: float) -> None:
    """The dressmaker's dummy, a tower of calico on a turned stand: half a
    ball gown pinned round her, the tape measure over her shoulders."""
    for k in range(3):
        ang = k * math.tau / 3.0 + 0.5
        b.box([x + math.sin(ang) * 6.0, 2.0, z + math.cos(ang) * 6.0], [2.4, 2.0, 13.0], "#5a3018", r=[0.16, ang, 0.0], collide=False)
    b.cyl([x, 1.4, z], [15.0, 2.8, 15.0], "#5a3018", alpha=0.0)
    b.cyl([x, 20.0, z], [3.6, 38.0, 3.6], "#6a3a1e")
    b.cyl([x, 8.0, z], [6.0, 3.0, 6.0], "#6a3a1e")
    gown, gown2 = "#c83a6a", "#e87a9a"
    for k in range(5):
        w = 25.0 - k * 2.9
        b.cyl([x, 26.0 + k * 5.0, z], [w, 5.2, w], gown if k % 2 else gown2)
    b.cyl([x, 52.6, z], [12.0, 5.0, 12.0], "#e8dcc4")
    b.cyl([x, 60.0, z], [15.0, 10.4, 15.0], "#e8dcc4")
    b.cyl([x, 67.6, z], [16.6, 5.4, 16.6], "#efe4ce")
    b.cyl([x, 72.0, z], [10.0, 3.6, 10.0], "#efe4ce")
    b.cyl([x, 76.0, z], [5.4, 5.0, 5.4], "#6a3a1e")
    b.sphere([x, 80.4, z], [5.0, 5.0, 5.0], "#6a3a1e")
    for dx in (-1.0, 1.0):                                                                  # the tape measure, both ends hanging
        b.box([x - 8.6, 60.0 - dx * 3.0, z + dx * 4.4], [0.4, 24.0, 2.0], "#f6d23a", collide=False)
        for q in range(10):
            b.box([x - 8.84, 50.0 - dx * 3.0 + q * 2.2, z + dx * 4.4 - 0.5], [0.1, 0.2, 0.9], INK, collide=False)
    for k in range(7):                                                                      # pins round the hem of the bodice
        ang = k * math.tau / 7.0
        b.box([x + math.sin(ang) * 6.6, 52.0, z + math.cos(ang) * 6.6], [0.3, 0.3, 2.0], STEEL, r=[0.0, ang, 0.0], material="metal", collide=False)


# =================================================================== the canyon
def _canyon(b: ArenaArea, rng: random.Random) -> None:
    """The gap between the table and the shelves, where things roll to: a
    mousetrap with the cheese still in it, a roller skate, marbles, a run of
    dominoes that falls over and picks itself up; stairs up to the layout."""
    # up to the board: a landing at the lane's end, a flight each way
    step = ("#d8402e", "#f6ecd2", "#2f7ad0", "#f6ecd2")
    block(b, rect(186.4, 196.0, -5.0, 5.0), 0.0, 21.0, "#c89a62", studs=True)
    for s in (-1.0, 1.0):
        _steps(b, "z", s * 34.0, s * 5.0, 187.4, 195.4, 0.0, 21.0, step, rise=1.6, fill=-0.3)
        _match(b, 195.4, s * 4.2, 21.0, 2.6, 0.7)
    poster(b, 196.0, 14.0, 0.0, 9.0, 4.6, sign_decal("TO THE TRAINS", "#c89a62", "#7a1f1a", 2.0), "x+", "#c89a62")
    b.box([196.2, 7.0, 0.0], [0.4, 3.0, 3.0], "#ffd88a", material="neon", collide=False)
    # books in a heap by each bridge: three hops up to the shelf (and to the suitcase)
    for s, cols in ((-1.0, ("#2f5f7e", "#8a3a34", "#3a7350")), (1.0, ("#c08a3a", "#6a4478", "#2a6a72"))):
        for k, (x0, z0, h) in enumerate(((219.0, 80.0, 7.0), (226.0, 80.0, 14.2), (226.0, 88.6, 21.0))):
            za, zb = (s * z0, s * (z0 + 8.0))
            block(b, rect(x0, x0 + 7.0 + (1.6 if k else 0.0) * 0.0, za, zb), 0.0, h, cols[k], studs=True)
            b.box([x0 + 3.5, h - 1.6, s * (z0 + 4.0)], [7.12, 0.5, 8.12], "#f2ead2", collide=False)
        _keep(rect(217.0, 235.0, min(s * 78.0, s * 98.0), max(s * 78.0, s * 98.0)))
    # the mousetrap: a plank, a spring, a bar cocked back, the cheese on its plate
    tx, tz = 213.0, 10.0
    block(b, rect(tx - 11.0, tx + 11.0, tz - 21.0, tz + 21.0), 0.0, 2.0, "#d8b078", studs=True)
    lay(b, rect(tx - 8.0, tx + 8.0, tz + 5.0, tz + 19.0), 2.0, "attic_trap", "#d8b078")
    b.cyl([tx, 3.4, tz], [2.8, 18.0, 2.8], STEEL, r=[0.0, 0.0, math.pi / 2.0], material="metal", collide=False)
    block(b, rect(tx - 9.0, tx + 9.0, tz - 1.2, tz + 1.2), 2.0, 4.6, STEEL, alpha=0.0)
    for q in (-8.6, 8.6):
        b.box([tx + q, 2.44, tz - 9.0], [0.9, 0.9, 17.0], "#c8ccd2", material="metal")
    b.box([tx, 2.44, tz - 17.6], [16.2, 0.9, 0.9], "#c8ccd2", material="metal")
    cheese = "#f6c832"
    block(b, rect(tx - 4.0, tx + 4.0, tz - 13.0, tz - 5.0), 2.0, 5.6, cheese, studs=True)
    block(b, rect(tx - 4.0, tx + 4.0, tz - 13.0, tz - 9.0), 5.6, 9.2, "#f0b82a", studs=True)
    for dx, dy, dz in ((2.0, 4.0, -4.94), (-1.6, 3.4, -4.94), (0.4, 7.6, -8.94)):
        b.box([tx + dx, dy, tz + dz], [1.3, 1.3, 0.14], "#c88a1a", collide=False)
    b.mark("perch", tx, 9.2, tz - 11.0)
    _keep(rect(tx - 13.0, tx + 13.0, tz - 23.0, tz + 23.0))
    # a roller skate that somebody is going to tread on
    x, z = 214.0, -52.0
    block(b, rect(x - 4.4, x + 4.4, z - 12.0, z + 12.0), 3.4, 5.0, "#8a9298", material="metal")
    block(b, rect(x - 3.8, x + 3.8, z - 11.0, z + 3.0), 5.0, 8.2, "#d8322a")
    block(b, rect(x - 3.8, x + 3.8, z + 3.0, z + 11.0), 5.0, 16.0, "#d8322a", studs=True)
    b.box([x, 8.3, z - 4.0], [3.4, 0.4, 12.0], "#fbf6ee", collide=False)
    for q in range(4):
        b.box([x, 8.5, z - 8.6 + q * 3.0], [5.0, 0.24, 0.7], "#26282e", collide=False)
    for dx in (-4.0, 4.0):
        for dz in (-8.0, 8.0):
            b.cyl([x + dx, 1.8, z + dz], [3.6, 1.8, 3.6], "#f6c832", r=[0.0, 0.0, math.pi / 2.0], collide=False)
            block(b, rect(x + dx - 0.9, x + dx + 0.9, z + dz - 1.6, z + dz + 1.6), 0.0, 3.4, "#d8a82a", alpha=0.0)
    _keep(rect(x - 7.0, x + 7.0, z - 14.0, z + 14.0))
    # marbles, the ones too big to roll anywhere now; pins for bollards
    for x, z, d, c in ((205.0, 58.0, 8.0, "#3a9ad8"), (213.0, 64.0, 6.4, "#5ac88a"), (203.0, 68.0, 5.0, "#d85a8a"), (224.0, 54.0, 7.0, "#f08a32"),
                       (204.0, -86.0, 7.0, "#8a5ac0"), (212.0, -92.0, 5.4, "#f6c832")):
        b.sphere([x, d / 2.0, z], [d, d, d], c, material="glass", alpha=0.75)
        b.box([x, d / 2.0, z], [d * 0.2, d * 0.62, d * 0.2], tone(c, 1.4), r=[0.5, 0.6, 0.3], collide=False)
        _keep(rect(x - 5.0, x + 5.0, z - 5.0, z + 5.0))
    for k in range(8):
        z = -140.0 + k * 40.0
        if abs(abs(z) - 112.0) < 16.0 or _blocked(230.0, z, 3.0):
            continue
        _pin(b, 230.0, z, 0.0, (RED, YELLOW, GREEN, BLUE)[k % 4])
        _keep(rect(227.0, 233.0, z - 3.0, z + 3.0))
    RIGS["dominoes"] = [(206.0, 0.0, 84.0), (206.0, 0.0, 144.0), 14]
    # a torch laid down, still on
    b.cyl([222.0, 3.4, 176.0], [6.8, 22.0, 6.8], "#2f8a4a", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    block(b, rect(219.2, 224.8, 165.0, 187.0), 0.0, 6.2, "#2f8a4a", alpha=0.0)
    b.cyl([222.0, 3.4, 163.4], [8.6, 3.4, 8.6], "#d8dce0", r=[math.pi / 2.0, 0.0, 0.0], material="metal", collide=False)
    b.cyl([222.0, 3.4, 161.6], [7.4, 0.4, 7.4], "#fff4c8", r=[math.pi / 2.0, 0.0, 0.0], material="neon", collide=False)
    RIGS["torch"] = (222.0, 3.4, 161.0)
    _keep(rect(216.0, 228.0, 158.0, 190.0))


# ============================================================== the long shelf
def _jar(b: ArenaArea, x: float, z: float, y: float, d: float, h: float, lid: str, inside: Sequence[str], label: str = "") -> None:
    """A jam jar of odds and ends."""
    b.cyl([x, y + h / 2.0, z], [d, h, d], "#dcecf0", material="glass", alpha=0.34)
    n = len(inside)
    fill = h * 0.74
    for k, c in enumerate(inside):
        b.cyl([x, y + 0.2 + fill * (k + 0.5) / n, z], [d * (0.86 - 0.02 * (k % 2)), fill / n, d * (0.86 - 0.02 * (k % 2))], c, collide=False)
    b.cyl([x, y + h + 0.7, z], [d * 1.06, 1.6, d * 1.06], lid)
    if label:
        poster(b, x, y + h * 0.42, z + d * 0.5, d * 0.7, d * 0.36, sign_decal(label, CREAM, INK, 1.95), "z+", CREAM, t=0.3)
    _keep(rect(x - d / 2.0 - 1.0, x + d / 2.0 + 1.0, z - d / 2.0 - 1.0, z + d / 2.0 + 1.0))


def _long_shelf(b: ArenaArea, rng: random.Random) -> None:
    """The long shelf: from the ledge of the mountain to the bookcase, over
    the heads of everybody in the aisle -- jars, the alarm clock, photographs,
    a snow globe, the camera, nesting dolls."""
    s, y = SHELF, SHELF_Y
    slab(b, s, y, 2.2, lit("#b07c46", 40.0, -236.0), studs=True)
    block(b, rect(s[0], s[1], s[3], s[3] + 0.8), y - 2.6, y + 0.1, "#8a5c30")
    x = s[0] + 12.0
    while x < s[1] - 4.0:                                                                    # brackets, scrolled
        block(b, rect(x - 1.2, x + 1.2, -250.0, -226.0), y - 4.6, y - 2.2, "#6a4422")
        block(b, rect(x - 1.2, x + 1.2, -250.0, -246.0), y - 22.0, y - 4.6, "#6a4422")
        b.box([x, y - 11.6, -238.6], [1.6, 2.2, 20.6], "#6a4422", r=[math.radians(41.0), 0.0, 0.0], collide=False)
        x += 46.0
    back = -241.0
    _jar(b, -128.0, back, y, 14.0, 20.0, "#d8322a", ("#f6c832", "#d8322a", "#2f7ad0", "#f6ecd2", "#3aa655"), "BUTTONS")
    _jar(b, -108.0, back, y, 14.0, 17.0, "#2f7ad0", ("#9aa4ac", "#b0b8c0", "#8a929a"), "SCREWS?")
    # the alarm clock (its hands and its hammer are the client's)
    x = -80.0
    b.cyl([x, y + 14.0, back + 1.0], [24.0, 8.0, 24.0], "#d8402e", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    block(b, rect(x - 10.0, x + 10.0, back - 3.0, back + 5.0), y + 1.0, y + 26.0, "#d8402e", alpha=0.0)
    b.cyl([x, y + 14.0, back + 5.1], [21.0, 0.4, 21.0], "#fbf8ee", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    b.box([x, y + 14.0, back + 5.3], [19.0, 19.0, 0.2], "#fbf8ee", decal="attic_clock")
    for q in (-1.0, 1.0):
        b.cyl([x + q * 6.6, y + 27.0, back + 1.0], [8.0, 5.0, 8.0], BRASS, material="metal", r=[0.0, 0.0, -q * 0.4], collide=False)
        b.box([x + q * 7.4, y + 1.6, back + 1.0], [2.0, 5.0, 2.0], "#c83626", r=[0.0, 0.0, q * 0.5], collide=False)
    RIGS["alarm"] = (x, y + 14.0, back + 5.5, 9.0)
    _keep(rect(x - 13.0, x + 13.0, -250.0, back + 8.0))
    # photographs in frames
    for x, w, h, dec in ((-52.0, 15.0, 19.0, "attic_photo1"), (-34.0, 13.0, 15.0, "attic_photo2"), (36.0, 18.0, 14.0, "attic_photo3")):
        block(b, rect(x - w / 2.0, x + w / 2.0, back - 1.0, back + 0.6), y, y + h, "#c8963a" if w > 14 else "#5a3a2a")
        b.box([x, y + h / 2.0, back + 0.66], [w - 2.4, h - 2.4, 0.2], "#ffffff", collide=False, decal=dec)
    # the snow globe: a glass dome on a plinth, weather of its own (the client's)
    x, z = -2.0, -239.0
    b.cyl([x, y + 2.2, z], [21.0, 4.4, 21.0], "#5a2f1e")
    b.cyl([x, y + 4.7, z], [19.0, 0.6, 19.0], "#f6f9fc")
    poster(b, x, y + 2.2, z + 10.3, 9.0, 2.0, sign_decal("A PRESENT FROM NOWHERE", "#e8c25a", "#5a2f1e", 4.5), "z+", "#e8c25a", t=0.4)
    for dx, dz, w, h, c in ((-2.0, 0.6, 5.0, 3.6, "#d8402e"), (3.6, -1.6, 2.6, 5.6, "#2f8a4a"), (-5.4, -3.0, 2.2, 4.6, "#2f8a4a")):
        b.box([x + dx, y + 5.0 + h / 2.0, z + dz], [w, h, w * 0.8], c, collide=False)
        b.box([x + dx, y + 5.0 + h + 0.3, z + dz], [w * 1.1, 0.7, w * 0.9], "#ffffff", collide=False)
    b.sphere([x, y + 12.6, z], [19.0, 19.0, 19.0], "#d8f0fa", material="glass", alpha=0.26, collide=False)
    block(b, rect(x - 7.6, x + 7.6, z - 7.6, z + 7.6), y + 4.4, y + 19.0, "#ffffff", alpha=0.0)
    RIGS["snowglobe"] = (x, y + 5.2, z, 8.4)
    _keep(rect(x - 11.0, x + 11.0, z - 11.0, z + 11.0))
    # the camera on its strap, a row of tin soldiers, nesting dolls, the last bookend
    x = 66.0
    block(b, rect(x - 9.0, x + 9.0, back - 5.0, back + 3.0), y, y + 12.0, "#2a2826")
    block(b, rect(x - 9.2, x + 9.2, back - 5.2, back + 3.2), y + 12.0, y + 14.0, "#c0c6cc", material="metal")
    block(b, rect(x - 3.0, x + 3.0, back - 4.0, back + 2.0), y + 14.0, y + 17.0, "#2a2826")
    b.cyl([x, y + 6.4, back + 5.0], [9.6, 4.6, 9.6], "#b0b6bc", r=[math.pi / 2.0, 0.0, 0.0], material="metal", collide=False)
    b.cyl([x, y + 6.4, back + 7.4], [7.0, 0.4, 7.0], "#3a5a8a", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    block(b, rect(x - 4.0, x + 4.0, back + 3.0, back + 7.4), y + 2.4, y + 10.6, "#b0b6bc", alpha=0.0)
    RIGS["flash"] = (x + 6.0, y + 16.0, back + 3.4)
    _keep(rect(x - 11.0, x + 11.0, -250.0, back + 9.0))
    for k in range(6):
        RIGS.setdefault("soldiers", []).append((98.0 + k * 6.0, y, back + 2.0))
    for k, (d, h, c) in enumerate(((13.0, 21.0, "#d8322a"), (10.6, 17.0, "#2f8a6a"), (8.6, 13.6, "#e8a02a"), (6.6, 10.4, "#7a4ac0"), (5.0, 7.4, "#2f7ad0"))):
        x = 150.0 + sum((13.0, 11.0, 9.4, 7.4, 6.0)[:k]) * 1.08 + k * 1.5
        b.cyl([x, y + h * 0.31, back + 1.0], [d, h * 0.62, d], c)
        b.sphere([x, y + h * 0.60, back + 1.0], [d * 0.98, h * 0.34, d * 0.98], c, collide=False)
        b.sphere([x, y + h * 0.80, back + 1.0], [d * 0.72, h * 0.40, d * 0.72], "#f6dcb8")
        b.box([x, y + h * 0.92, back + 0.7], [d * 0.7, h * 0.16, d * 0.6], tone(c, 0.8))
        b.box([x, y + h * 0.36, back + 1.0 + d * 0.47], [d * 0.44, d * 0.5, 0.3], "#fbf6ee")
        b.box([x, y + h * 0.36, back + 1.0 + d * 0.47 + 0.16], [d * 0.24, d * 0.24, 0.16], ("#f6c832", "#e85a9a")[k % 2], collide=False)
        _keep(rect(x - d / 2.0 - 1.0, x + d / 2.0 + 1.0, back - d / 2.0, back + d / 2.0 + 2.0))
    block(b, rect(215.0, 218.0, -249.0, -234.0), y, y + 14.0, "#3a3e46", material="metal")
    for k, c in enumerate(("#8a3a34", "#2f5f7e", "#c08a3a", "#3a7350")):
        block(b, rect(218.0 + k * 4.2, 222.0 + k * 4.2, -249.0, -236.0), y, y + 16.0 - k % 2 * 2.6, c)
    # the garland along the front of it, all lights (attic_strings)
    for k in range(9):
        RIGS.setdefault("garland", []).append([(-156.0 + k * 43.0, y - 1.0, -221.0), (-113.0 + k * 43.0, y - 1.0, -221.0), 8])
    b.mark("perch", 20.0, y, -230.0)


# ================================================================== the eaves
def _north_eaves(b: ArenaArea, rng: random.Random) -> None:
    """Under the north eaves, along the aisle: a rolled carpet, building
    bricks, frames nobody has hung, a typewriter, and in the skirting board
    the mouse's own front door."""
    # hat boxes in the corner, up to the biggest hat
    for x, z, d, h, c, c2 in ((-352.0, -222.0, 34.0, 9.0, "#e8b0c0", "#fbf6ee"), (-356.0, -226.0, 28.0, 17.0, "#8ac0d8", "#2a4a6a"), (-360.0, -229.0, 22.0, 25.0, "#f0d890", "#8a3a2a")):
        b.cyl([x, h / 2.0, z], [d, h, d], c)
        b.cyl([x, h - 1.4, z], [d + 0.8, 2.6, d + 0.8], c2)
        for k in range(10):
            ang = k * math.tau / 10.0 + 0.2
            b.box([x + math.sin(ang) * d * 0.5, h - 5.4, z + math.cos(ang) * d * 0.5], [2.2, 3.6, 0.3], c2, r=[0.0, ang, 0.0], collide=False)
    b.cyl([-360.0, 26.0, -229.0], [20.0, 1.0, 20.0], "#26242a")
    b.cyl([-360.0, 32.0, -229.0], [13.0, 11.0, 13.0], "#26242a")
    b.cyl([-360.0, 28.4, -229.0], [13.3, 2.4, 13.3], "#c8322a")
    block(b, rect(-333.0, -322.0, -232.0, -214.0), 0.0, 4.6, "#c8a070", studs=True)
    b.mark("perch", -349.0, 9.0, -212.0)
    _keep(rect(-378.0, -318.0, -250.0, -204.0))
    # the rolled carpet, along the wall
    b.cyl([-262.0, 9.0, -238.0], [18.0, 62.0, 18.0], "#a83a3e", r=[0.0, 0.0, math.pi / 2.0], collide=False)
    block(b, rect(-293.0, -231.0, -244.6, -231.4), 0.0, 17.0, "#a83a3e", alpha=0.0)
    for x in (-284.0, -262.0, -240.0):
        b.cyl([x, 9.0, -238.0], [18.4, 3.0, 18.4], "#e8c25a", r=[0.0, 0.0, math.pi / 2.0], collide=False)
    b.box([-262.0, 0.0, -227.0], [60.0, 0.44, 8.0], "#a83a3e", collide=False)
    for k in range(15):
        b.box([-290.0 + k * 4.0, 0.16, -222.0], [0.6, 0.2, 2.6], "#fbf0d8", collide=False)
    _keep(rect(-296.0, -228.0, -250.0, -220.0))
    # building bricks, a letter to a side; a way up onto the carpet
    for x, z, y0, c, ch in ((-216.0, -238.0, 0.0, "#d8322a", "C"), (-203.0, -238.0, 0.0, "#2f7ad0", "H"), (-190.0, -238.0, 0.0, "#3aa655", "O"), (-177.0, -238.0, 0.0, "#3aa655", "O"),
                            (-209.6, -238.4, 10.0, "#f08a32", "A"), (-196.0, -237.6, 10.0, "#7a4ac0", "B")):
        block(b, rect(x - 5.0, x + 5.0, z - 5.0, z + 5.0), y0, y0 + 10.0, "#ecd8a8")
        for face, px, pz in (("z+", x, z + 5.0), ("x+", x + 5.0, z), ("x-", x - 5.0, z)):
            poster(b, px, y0 + 5.0, pz, 8.4, 8.4, sign_decal(ch, "#ecd8a8", c, 1.0), face, "#ecd8a8", t=0.24)
        _keep(rect(x - 7.0, x + 7.0, z - 7.0, z + 7.0))
    block(b, rect(-228.0, -222.0, -242.0, -234.0), 0.0, 6.0, "#ecd8a8", studs=True)
    _jack_box(b, -160.0, -238.0)
    # frames leant against the skirting under the shelf; a typewriter; a pram wheel
    for x, w, h, dec, c in ((-34.0, 30.0, 26.0, "attic_painting1", "#c8963a"), (-2.0, 24.0, 20.0, "attic_photo3", "#5a3a2a"), (28.0, 28.0, 24.0, "attic_painting1", "#8a6a3a")):
        block(b, rect(x - w / 2.0, x + w / 2.0, -248.0, -246.2), 0.0, h, c)
        b.box([x, h / 2.0, -246.13], [w - 4.0, h - 4.0, 0.2], "#ffffff", collide=False, decal=dec)
        for k in range(8):
            b.box([x - w / 2.0 + (k + 0.5) * w / 8.0, h - 1.0, -246.1], [0.8, 0.8, 0.4], tone(c, 1.3), collide=False)
    _typewriter(b, 74.0, -236.0)
    for k, (x, c, text) in enumerate(((112.0, CARD, ""), (138.0, "#d8b080", "SPARE SPARES"), (163.0, CARD_DARK, ""))):
        h = (15.0, 11.0, 18.0)[k]
        block(b, rect(x - 11.0, x + 11.0, -247.6, -229.0), 0.0, h, c, studs=True)
        b.box([x, h / 2.0 + 0.6, -228.9], [3.0, h - 1.2, 0.2], "#d8c49a", collide=False)
        if text:
            poster(b, x, h * 0.6, -229.0, 16.0, 4.4, sign_decal(text, c, "#3a2a20", 3.6), "z+", c, t=0.3)
        else:
            poster(b, x, h * 0.55, -229.0, 9.0, 6.0, "attic_carton", "z+", c, t=0.16)
        block(b, rect(x - 11.4, x + 11.4, -248.0, -247.6), h - 1.0, h, tone(c, 0.9))
    # the mouse's parlour: through the door in the skirting, into the wall
    p = rect(-90.0, -50.0, -266.0, -250.0)
    block(b, rect(p[0], p[1], p[2], p[2] + 1.0), -0.4, 11.0, "#d8a0a8")
    block(b, rect(p[0], p[1], p[2] + 1.0, p[3] + 2.0), -0.38, 0.06, "#b8644a", studs=True)
    for k in range(9):
        b.box([p[0] + 2.4 + k * 4.4, 5.6, p[2] + 1.06], [1.0, 9.6, 0.12], "#f0c8cc", collide=False)
    b.box([-70.0, 0.12, -257.0], [15.0, 0.12, 8.0], "#f6e0b8", collide=False)
    b.box([-70.0, 0.14, -257.0], [12.4, 0.12, 5.6], "#3a7a8a", collide=False)
    block(b, rect(-88.4, -83.0, -264.6, -258.0), 0.06, 1.7, "#e8c25a")                        # a matchbox bed
    block(b, rect(-88.4, -83.0, -264.9, -264.6), 0.06, 4.6, "#c8322a")
    b.box([-85.7, 1.9, -260.6], [5.0, 0.4, 5.0], "#5ab0c8", collide=False)
    b.cyl([-60.0, 1.3, -260.0], [5.0, 2.4, 5.0], "#d8a868")                                     # a reel for a table, a cheese
    b.cyl([-60.0, 2.7, -260.0], [6.0, 0.4, 6.0], "#e8bc80")
    b.box([-60.0, 3.7, -260.0], [2.4, 1.6, 2.0], "#f6c832")
    block(b, rect(-57.0, -51.4, -264.8, -262.8), 0.06, 7.0, "#8a5a34")
    for k in range(3):
        for q in range(4):
            b.box([-56.0 + q * 1.4, 1.6 + k * 2.2, -262.7], [0.8, 1.3, 0.4], SPINES[(k * 4 + q) % 10], collide=False)
    b.box([-75.0, 6.4, -264.93], [6.0, 5.0, 0.2], "#c8963a", collide=False, decal="attic_photo2")
    b.box([-70.0, 10.8, -258.0], [14.0, 0.5, 1.6], "#ffe0a0", material="neon", collide=False)
    poster(b, -70.0, 11.0, -248.0, 9.0, 1.8, sign_decal("NO CATS", CREAM, "#c8322a", 5.0), "z+", CREAM, t=0.2)
    block(b, rect(-75.0, -65.0, -248.0, -244.6), 0.0, 0.5, "#a8783e", studs=True)
    RIGS.setdefault("mice", []).append([(-64.0, 0.1, -256.0), (-78.0, 0.1, -255.0), (-70.0, 0.1, -246.0), (-52.0, 0.1, -236.0), (-60.0, 0.1, -220.0), (-70.0, 0.1, -246.0)])
    # draughts on the floor of the aisle, a dropped button, the warm air vent
    for k in range(9):
        x, z = -150.0 + k * 41.0, -174.0 - (k * 17.0) % 30.0
        c = ("#2a2628", "#d8322a", "#f2ead8")[k % 3]
        b.cyl([x, 0.4, z], [7.0, 0.8, 7.0], c)
        b.cyl([x, 0.84, z], [5.0, 0.12, 5.0], tone(c, 1.25), collide=False)


def _jack_box(b: ArenaArea, x: float, z: float) -> None:
    """A jack-in-the-box, shut: until somebody comes near (attic_jack)."""
    b.box([x, 6.0, z], [12.0, 12.0, 12.0], "#7a4ac0")
    for face, px, pz in (("z+", x, z + 6.0), ("x+", x + 6.0, z), ("x-", x - 6.0, z)):
        poster(b, px, 6.0, pz, 10.0, 10.0, "attic_harlequin", face, "#7a4ac0", t=0.2)
    b.box([x + 6.8, 6.0, z - 2.0], [1.6, 0.8, 0.8], BRASS, material="metal", collide=False)
    RIGS["jack"] = (x, 12.0, z)
    _keep(rect(x - 8.0, x + 8.0, z - 8.0, z + 8.0))


def _typewriter(b: ArenaArea, x: float, z: float) -> None:
    """The typewriter; there is still a page in it."""
    c = "#2f6a6a"
    block(b, rect(x - 15.0, x + 15.0, z - 10.0, z + 11.0), 0.0, 3.0, tone(c, 0.8))
    block(b, rect(x - 15.0, x + 15.0, z - 10.0, z + 1.0), 3.0, 11.0, c)
    for k in range(4):
        block(b, rect(x - 13.0, x + 13.0, z + 1.0 + k * 2.4, z + 3.4 + k * 2.4), 3.0, 7.4 - k * 1.2, tone(c, 0.7))
        for q in range(10):
            b.cyl([x - 11.6 + q * 2.5 + (k % 2) * 0.6, 7.6 - k * 1.2, z + 2.2 + k * 2.4], [1.8, 0.4, 1.8], "#f6f0e0" if (q + k) % 7 else "#d8322a", collide=False)
    b.cyl([x, 13.0, z - 5.0], [4.4, 36.0, 4.4], "#26282c", r=[0.0, 0.0, math.pi / 2.0], collide=False)
    block(b, rect(x - 18.0, x + 18.0, z - 6.8, z - 3.2), 11.0, 15.0, "#26282c", alpha=0.0)
    b.box([x, 20.0, z - 6.4], [20.0, 13.0, 0.3], "#fffdf4", r=[-0.14, 0.0, 0.0], collide=False, decal="attic_letter")
    poster(b, x, 9.0, z + 1.0, 12.0, 2.0, sign_decal("THE CLATTERER", c, "#ffe6a0", 6.0), "z+", c, t=0.2)
    _keep(rect(x - 19.0, x + 19.0, z - 12.0, z + 14.0))


def _south_eaves(b: ArenaArea, rng: random.Random) -> None:
    """The row along the south wall, a road along its tops to the suitcase:
    the gramophone, the ironing board, the wireless, rulers from one to the
    next."""
    y = RIDGE
    # the gramophone in its cabinet: doors, a grille; the record goes round (the client's)
    a = rect(-86.0, -26.0, 222.0, 249.0)
    wood = "#7a3f22"
    block(b, a, 2.0, y, lit(wood, -56.0, 236.0), studs=True)
    for x in (a[0] + 2.4, a[1] - 2.4):
        for z in (a[2] + 2.4, a[3] - 2.4):
            block(b, rect(x - 1.8, x + 1.8, z - 1.8, z + 1.8), 0.0, 2.0, "#4a2412")
    for q in (-1.0, 1.0):
        x = -56.0 + q * 14.2
        block(b, rect(x - 12.8, x + 12.8, 221.2, 222.0), 5.0, 26.0, tone(wood, 1.2))
        b.box([x, 15.4, 221.1], [20.0, 16.0, 0.3], "#c8a058", collide=False, decal="attic_grille")
        b.cyl([x - q * 10.8, 15.0, 220.8], [1.8, 1.0, 1.8], BRASS, r=[math.pi / 2.0, 0.0, 0.0], material="metal", collide=False)
    block(b, rect(a[0], a[1], 221.4, 222.0), 27.6, 43.0, tone(wood, 1.1))
    poster(b, -56.0, 35.4, 221.4, 34.0, 6.0, sign_decal("THE WARBLER", tone(wood, 1.1), "#f0c862", 5.6), "z-", tone(wood, 1.1), t=0.3)
    b.cyl([-60.0, y + 0.6, 236.0], [23.0, 1.2, 23.0], "#3a3e46")
    RIGS["record"] = (-60.0, y + 1.3, 236.0, 10.6)
    block(b, rect(-41.0, -36.0, 240.0, 246.0), y, y + 6.0, "#8a929a", material="metal")
    RIGS["horn"] = (-38.6, y + 6.0, 243.0)
    _keep(rect(a[0] - 1.0, a[1] + 1.0, a[2] - 2.0, 250.0))
    # the ironing board, on its crossed legs over the aisle's edge; the iron, left on
    c = rect(0.0, 108.0, 223.0, 247.0)
    slab(b, c, y, 2.0, "#d8dce2", studs=False)
    for k in range(9):
        block(b, rect(c[0] + k * 12.0, c[0] + (k + 1) * 12.0, c[2], c[3]), y, y + 0.4, "#8ac0d8" if k % 2 else "#e8f0f4", studs=True)
    block(b, rect(c[1], c[1] + 6.0, 226.0, 244.0), y - 2.0, y + 0.4, "#8ac0d8", studs=True)
    for q in (-1.0, 1.0):
        for z in (227.0, 243.0):
            b.box([54.0, 21.4, z], [64.0, 2.0, 1.6], "#aab2ba", r=[0.0, 0.0, q * math.radians(38.0)], material="metal", collide=False)
    for x in (30.0, 78.0):
        for z in (227.0, 243.0):
            block(b, rect(x - 1.2, x + 1.2, z - 1.2, z + 1.2), 0.0, 3.0, "#26282c")
        block(b, rect(x - 0.8, x + 0.8, 228.2, 241.8), 1.0, 2.6, "#aab2ba", material="metal")
    ix, iz = 72.0, 238.0
    block(b, rect(ix - 9.0, ix + 9.0, iz - 5.0, iz + 5.0), y + 0.4, y + 2.4, "#d8dee4", material="metal")
    block(b, rect(ix - 7.0, ix + 9.0, iz - 4.2, iz + 4.2), y + 2.4, y + 6.4, "#d8402e")
    b.box([ix + 1.0, y + 10.0, iz], [16.0, 1.8, 2.4], "#26282c")
    b.box([ix + 7.6, y + 7.76, iz], [1.8, 2.7, 2.2], "#26282c")
    b.box([ix - 5.4, y + 7.76, iz], [1.8, 2.7, 2.2], "#26282c")
    b.box([ix + 5.0, y + 5.0, iz - 4.3], [1.2, 1.2, 0.3], "#ff4a3a", material="neon", collide=False)
    RIGS["iron"] = (ix - 9.0, y + 1.4, iz)
    _keep(rect(ix - 11.0, ix + 11.0, iz - 7.0, iz + 7.0))
    # the wireless: its dial lit, the needle wandering (the client's), a shelf of valves
    w = rect(132.0, 200.0, 222.0, 249.0)
    veneer = "#a8602e"
    block(b, w, 1.4, y, lit(veneer, 166.0, 236.0), studs=True)
    for x in (w[0] + 4.0, w[1] - 4.0):
        block(b, rect(x - 2.6, x + 2.6, 224.0, 247.0), 0.0, 1.4, "#3a2014")
    block(b, rect(w[0] + 3.0, w[0] + 35.0, 221.3, 222.0), 5.0, 40.0, "#c8a468")
    b.box([w[0] + 19.0, 22.5, 221.2], [29.0, 32.0, 0.3], "#d8b878", collide=False, decal="attic_grille")
    block(b, rect(w[0] + 38.0, w[1] - 3.0, 221.3, 222.0), 22.0, 40.0, "#fff0c0", material="neon")
    b.box([w[0] + 51.5, 31.0, 221.2], [25.0, 16.0, 0.24], "#fff0c0", collide=False, decal="attic_dial")
    RIGS["wireless"] = (w[0] + 51.5, 31.0, 220.9, 11.0)
    for k in range(3):
        b.cyl([w[0] + 42.6 + k * 9.0, 13.0, 221.0], [6.0, 2.0, 6.0], "#3a2014", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        b.box([w[0] + 42.6 + k * 9.0, 14.6, 219.9], [0.7, 2.6, 0.3], "#f0d8a0")
    for k in range(4):                                                                         # knobs and a doily along the top
        b.cyl([w[0] + 12.0 + k * 15.0, y + 0.1, 236.0], [12.0, 0.2, 12.0], "#fbf8f0", collide=False)
    b.cyl([w[0] + 27.0, y + 5.0, 241.0], [8.0, 10.0, 8.0], "#5ab0c8")
    for k in range(5):
        ang = k * 1.26
        b.box([w[0] + 27.0 + math.sin(ang) * 1.6, y + 14.0, 241.0 + math.cos(ang) * 1.6], [0.4, 9.0, 0.4], "#3a8a4a", r=[math.cos(ang) * 0.2, 0.0, -math.sin(ang) * 0.2], collide=False)
        b.box([w[0] + 27.0 + math.sin(ang) * 3.2, y + 18.6, 241.0 + math.cos(ang) * 3.2], [2.6, 2.6, 2.6], CLOTHES[k])
    _keep(rect(w[0] + 21.0, w[0] + 33.0, 235.0, 247.0))
    # rulers and a knitting needle between one thing and the next
    for xa, xb, col in ((-111.0, -86.0, "#e8bf62"), (-26.0, 0.0, "#c4ccd4"), (114.0, 132.0, "#e8bf62"), (200.0, 235.0, "#f2cf4a")):
        slab(b, rect(xa, xb, 230.0, 240.0), y, 0.9, col, studs=True)
        n = int((xb - xa) / 2.0)
        for k in range(1, n):
            b.box([xa + k * 2.0, y + 0.03, 231.2 if k % 5 == 0 else 230.8], [0.18, 0.06, 2.0 if k % 5 == 0 else 1.2], "#4a2e14", collide=False)
    _tall_pencil(b, 217.0, 231.0, 0.0, y - 0.9, "#3aa655")
    _tall_pencil(b, 217.0, 239.0, 0.0, y - 0.9, "#d8402e")
    b.mark("perch", 20.0, y + 0.4, 230.0)
    for k in range(8):
        RIGS.setdefault("garland", []).append([(-108.0 + k * 42.0, y + 9.0 + (k % 2), 247.0), (-66.0 + k * 42.0, y + 9.0 + ((k + 1) % 2), 247.0), 8])
    for k in range(9):
        _match(b, -108.0 + k * 42.0, 247.6, y if not -112.0 < -108.0 + k * 42.0 < -86.0 else y, 9.0 + (k % 2), 0.8) if _shelf_under(-108.0 + k * 42.0) else \
            b.box([-108.0 + k * 42.0, y + 9.0 + (k % 2), 248.6], [0.8, 0.8, 2.8], "#8a5a34", collide=False)
    # under it all: a sledge, a deckchair folded, boots
    block(b, rect(-24.0, -6.0, 236.0, 246.0), 0.0, 12.0, "#5a7ac0", studs=True)
    poster(b, -15.0, 6.4, 236.0, 14.0, 5.0, sign_decal("JIGSAWS (1 PC MISSING)", "#5a7ac0", "#fff6dc", 2.8), "z-", "#5a7ac0")
    for x, c in ((12.0, "#2f8a4a"), (22.0, "#2f8a4a"), (92.0, "#f6c832"), (101.0, "#f6c832")):
        block(b, rect(x - 3.6, x + 3.6, 228.0, 243.0), 0.0, 4.6, c)
        block(b, rect(x - 3.6, x + 3.6, 236.0, 243.0), 4.6, 17.0, c)
        block(b, rect(x - 3.9, x + 3.9, 227.7, 243.3), -0.12, 1.2, "#26282c", collide=False)
    for k in range(8):
        x, z = -140.0 + k * 44.0, 168.0 + (k * 19.0) % 34.0
        c = ("#d8322a", "#f2ead8", "#2a2628")[k % 3]
        b.cyl([x, 0.4, z], [7.0, 0.8, 7.0], c)
        b.cyl([x, 0.84, z], [5.0, 0.12, 5.0], tone(c, 1.25), collide=False)


def _shelf_under(x: float) -> bool:
    return -86.0 < x < -26.0 or 0.0 < x < 114.0 or 132.0 < x < 200.0


# ============================================================ the dolls' house
def _dolls_house(b: ArenaArea) -> None:
    """The dolls' house with its front off: three storeys of three rooms, a
    stair up the middle from the floorboards to the roof, a folding rule in
    at the second floor -- and in the nursery, a dolls' house."""
    x0, x1, z0, z1 = DOLLS
    storey, n = 15.0, 3
    wall, papers = "#f0dce0", ("#f6d8a8", "#a8d8d0", "#d8c0e8", "#f6b8b0", "#c8e0a0", "#b0d0f0", "#f0e0a0", "#e8b8d0", "#c0e0d8")
    ha, hb = -160.0, -136.0
    y_of = [0.4, 15.0, 30.0, 45.0]
    wells = {1: rect(-159.0, -150.6, 214.0, 238.0), 2: rect(-145.4, -137.0, 212.0, 236.0), 3: rect(-159.0, -150.6, 214.0, 238.0)}
    # the shell: sides and back, the front left open with its frame
    for xa, xb in ((x0, x0 + 1.4), (x1 - 1.4, x1)):
        if xb == x1:
            block(b, rect(xa, xb, z0, z1), 0.0, y_of[2], wall)
            block(b, rect(xa, xb, z0, z1), y_of[2], 44.0, wall)
        else:
            block(b, rect(xa, xb, z0, z1), 0.0, 44.0, wall)
    block(b, rect(x0 + 1.4, x1 - 1.4, z1 - 1.4, z1), 0.0, 44.0, wall)
    slab(b, rect(x0 + 1.4, x1 - 1.4, z0, z1 - 1.4), y_of[0], 0.8, "#c89a62", studs=True)
    for k in (1, 2):
        plate(b, carve(rect(x0 + 1.4, x1 - 1.4, z0, z1 - 1.4), [wells[k]]), y_of[k], 1.0, ("#d8a870", "#c89058")[k - 1], studs=True)
    plate(b, carve(rect(x0 - 1.0, x1 + 1.0, z0 - 1.0, z1), [wells[3]]), y_of[3], 1.0, "#7a8a9a", studs=True)
    for k in range(4):                                                                       # the floors' edges, trimmed
        b.box([(x0 + x1) / 2.0, y_of[k] - 0.5, z0 - 0.1 if k < 3 else z0 - 1.1], [x1 - x0 + (2.0 if k == 3 else 0.0), 1.1, 0.24], "#fbf6ee", collide=False)
    # partitions with a door each, papered both sides
    for k in range(n):
        ya, yb = y_of[k], y_of[k + 1] - 1.0
        for x in (ha, hb):
            for r, a, c in ((rect(x - 0.5, x + 0.5, z0, 240.0), ya, yb), (rect(x - 0.5, x + 0.5, 240.0, 248.6), ya + 9.4, yb)):
                if r[3] > 240.5:
                    block(b, r, a, c, wall)
                else:
                    # the doorway is at the front of the room, clear of the stair
                    block(b, rect(r[0], r[1], z0 + 9.0, 240.0), a, c, wall)
                    block(b, rect(r[0], r[1], z0, z0 + 9.0), a + 9.4, c, wall)
        for q, (xa, xb) in enumerate(((x0 + 1.4, ha - 0.5), (hb + 0.5, x1 - 1.4))):
            c = papers[(k * 2 + q) % len(papers)]
            block(b, rect(xa, xb, z1 - 1.6, z1 - 1.4), ya, yb, c)
            side = rect(xa, xa + 0.2, z0 + 1.0, z1 - 1.6) if q == 0 else rect(xb - 0.2, xb, z0 + 1.0, z1 - 1.6)
            block(b, side, ya, yb, c)
            for s in range(5):
                b.box([xa + 2.4 + s * 4.6, (ya + yb) / 2.0, z1 - 1.66], [0.8, yb - ya - 0.4, 0.12], tone(c, 1.12), collide=False)
        block(b, rect(ha + 0.5, hb - 0.5, z1 - 1.6, z1 - 1.4), ya, yb, "#f2c4a0")
        for x in (-172.0, -124.0):
            strip_light(b, x, 224.0, yb, 12.0, "x", WARM)
        strip_light(b, -148.0, 243.0, yb, 12.0, "x", WARM)
    # the stairs: up the left of the hall, back up the right, up the left again
    red = ("#b8322a", "#a82a24")
    _steps(b, "z", 214.0, 238.0, -159.0, -151.0, y_of[0], y_of[1], red, rise=1.55, fill=0.2)
    _steps(b, "z", 236.0, 212.0, -145.0, -137.0, y_of[1], y_of[2], red, rise=1.55, fill=y_of[1] - 0.8)
    _steps(b, "z", 214.0, 238.0, -159.0, -151.0, y_of[2], y_of[3], red, rise=1.55, fill=y_of[2] - 0.8)
    # furniture, a storey at a time
    f = y_of[0]                                                                              # kitchen | parlour
    block(b, rect(-182.0, -175.0, 243.0, 248.2), f, f + 7.0, "#e8ecee")
    b.box([-178.5, f + 2.4, 242.94], [4.6, 3.0, 0.2], "#ff9a3a", material="neon", collide=False)
    block(b, rect(-173.0, -163.0, 243.6, 248.2), f, f + 4.4, "#5ab0a0")
    block(b, rect(-176.0, -168.0, 222.0, 230.0), f, f + 3.4, "#c89058", studs=True)
    b.cyl([-172.0, f + 4.0, 226.0], [4.0, 1.2, 4.0], "#f6f2ea")
    b.sphere([-172.0, f + 5.0, 226.0], [2.4, 1.8, 2.4], "#d8322a", collide=False)
    block(b, rect(-133.0, -118.0, 242.0, 247.6), f, f + 2.4, "#3a7a9a", studs=True)
    block(b, rect(-133.0, -118.0, 246.2, 248.2), f + 2.4, f + 5.6, "#2f6a8a")
    block(b, rect(-131.0, -123.0, 224.0, 230.0), f, f + 1.8, "#7a4a2a")
    block(b, rect(-118.4, -114.0, 218.0, 224.0), f, f + 9.0, "#5a3420")
    b.box([-118.5, f + 6.4, 221.0], [0.24, 3.4, 3.4], "#fbf6ea", collide=False, decal="attic_clock", r=[0.0, -math.pi / 2.0, 0.0])
    f = y_of[1]                                                                              # bathroom | bedroom
    block(b, rect(-181.0, -167.0, 241.0, 247.6), f, f + 3.2, "#fbfcfc")
    b.box([-174.0, f + 3.26, 244.3], [12.0, 0.12, 5.0], "#8ad0e8", collide=False)
    b.sphere([-171.0, f + 4.0, 244.0], [1.8, 1.6, 1.8], "#f6c832", collide=False)
    b.cyl([-179.0, f + 1.8, 226.0], [4.0, 3.6, 4.0], "#fbfcfc")
    block(b, rect(-133.0, -117.0, 236.0, 247.6), f, f + 2.6, "#e85a8a", studs=True)
    block(b, rect(-133.0, -117.0, 247.6, 248.2), f, f + 7.0, "#c8963a")
    block(b, rect(-132.0, -118.0, 243.4, 247.0), f + 2.6, f + 3.6, "#fbf6ee")
    f = y_of[2]                                                                              # nursery | study
    d = rect(-179.0, -167.0, 239.0, 246.0)                                                   # ... and the dolls' house in it
    for r, a, c in ((rect(d[0], d[0] + 0.4, d[2], d[3]), 0.0, 7.5), (rect(d[1] - 0.4, d[1], d[2], d[3]), 0.0, 7.5), (rect(d[0] + 0.4, d[1] - 0.4, d[3] - 0.4, d[3]), 0.0, 7.5),
                    (rect(d[0], d[1], d[2], d[3]), 7.5, 7.9), (rect(d[0] + 0.4, d[1] - 0.4, d[2], d[3] - 0.4), 2.4, 2.6), (rect(d[0] + 0.4, d[1] - 0.4, d[2], d[3] - 0.4), 4.9, 5.1)):
        block(b, r, f + a, f + c, wall if c != 7.9 else "#7a8a9a")
    for q in (-175.0, -171.0):
        block(b, rect(q - 0.1, q + 0.1, d[2] + 0.2, d[3] - 0.4), f, f + 7.5, papers[2], collide=False)
    for k in range(9):
        b.box([-177.4 + (k % 3) * 4.2, f + 0.44 + (k // 3) * 2.5, 243.0], [1.2, 0.8, 1.0], CLOTHES[k % 8], collide=False)
    b.box([-173.0, f + 7.36, 242.0], [2.4, 0.3, 1.6], "#ffe6a8", material="neon", collide=False)
    block(b, rect(-182.0, -176.0, 220.0, 230.0), f, f + 2.2, "#f6c832", studs=True)
    block(b, rect(-133.0, -119.0, 240.0, 246.0), f, f + 3.6, "#7a4a2a", studs=True)
    b.box([-126.0, f + 4.6, 243.0], [5.0, 2.0, 0.4], "#fbf6ee", decal="attic_map")
    block(b, rect(-117.0, -113.6, 226.0, 240.0), f, f + 11.0, "#6a4020")
    for k in range(4):
        for q in range(7):
            b.box([-117.1, f + 1.6 + k * 2.5, 227.2 + q * 1.9], [0.3, 1.9, 1.4], SPINES[(k * 3 + q) % 10], collide=False)
    # the roof: a terrace with a parapet, chimneys, washing; the way on east
    roof = y_of[3]
    gapz = (229.0, 241.0)
    for r in (rect(x0 - 1.0, x1 + 1.0, z1 - 1.0, z1), rect(x0 - 1.0, x0, z0, z1 - 1.0), rect(x1, x1 + 1.0, z0, gapz[0]), rect(x1, x1 + 1.0, gapz[1], z1 - 1.0),
              rect(x0 - 1.0, x1 + 1.0, z0 - 1.0, z0)):
        block(b, r, roof, roof + 2.4, "#fbf6ee")
    for x in (-178.0, -120.0):
        block(b, rect(x - 3.0, x + 3.0, 242.0, 248.0), roof, roof + 11.0, "#b05a40")
        block(b, rect(x - 3.5, x + 3.5, 241.5, 248.5), roof + 11.0, roof + 12.0, CREAM)
        for q in (-1.4, 1.4):
            b.cyl([x + q, roof + 13.4, 245.0], [1.8, 2.8, 1.8], "#d8784a")
        RIGS.setdefault("smoke", []).append((x, roof + 15.0, 245.0))
    for r in (rect(-159.6, -159.0, 213.4, 238.0), rect(-150.6, -150.0, 213.4, 238.0), rect(-159.0, -150.6, 213.4, 214.0)):
        block(b, r, roof, roof + 3.0, "#fbf6ee")
    RIGS["washing"] = [(-176.0, roof + 9.6, 226.0), (-163.0, roof + 9.6, 226.0)]
    for x in (-176.0, -163.0):
        _match(b, x, 226.0, roof, 9.0, 0.8)
    b.mark("perch", -140.0, roof, 218.0)
    block(b, rect(-138.0, -128.0, z0 - 6.0, z0), 0.0, 0.5, "#8ab050", studs=True)               # a mat of grass, a tub each side
    for x in (-141.0, -125.0):
        b.cyl([x, 1.4, z0 - 3.4], [3.4, 2.8, 3.4], "#3a7ac0")
        b.box([x, 3.8, z0 - 3.4], [2.6, 2.4, 2.6], "#4aa84a")
    poster(b, x1 + 0.0, 38.0, 228.0, 16.0, 5.0, sign_decal("PLEASE SHUT THE FRONT AFTER YOU", wall, "#8a3a5a", 3.2), "x+", wall, t=0.3)
    _keep(rect(x0 - 4.0, x1 + 4.0, z0 - 10.0, z1))


# ================================================================ the west end
def _west_end(b: ArenaArea, rng: random.Random) -> None:
    """Round the loft hatch: the longcase clock with its door open, the
    chimney breast and the bed Biscuit has never once slept in, the sewing
    machine on its table over the southern yard."""
    # the longcase clock: walk in under the pendulum (the client swings it)
    a = rect(-400.0, -383.0, -102.0, -74.0)
    wood, dark = "#7a4a26", "#54301a"
    x0, x1, z0, z1 = a
    for r in (rect(x0, x1, z0, z0 + 2.4), rect(x0, x1, z1 - 2.4, z1)):
        block(b, r, 0.0, 84.0, wood)
    block(b, rect(x1 - 2.0, x1, z0 + 2.4, z0 + 9.0), 0.0, 84.0, wood)
    block(b, rect(x1 - 2.0, x1, z1 - 9.0, z1 - 2.4), 0.0, 84.0, wood)
    block(b, rect(x1 - 2.0, x1, z0 + 9.0, z1 - 9.0), 10.0, 16.0, wood)
    block(b, rect(x1 - 1.4, x1 - 1.0, z0 + 9.0, z1 - 9.0), 16.0, 76.0, "#cfe4ec", alpha=0.22, material="glass")
    block(b, rect(x1 - 2.0, x1, z0 + 9.0, z1 - 9.0), 76.0, 84.0, wood)
    block(b, rect(x0, x1 + 2.0, z0 - 2.0, z1 + 2.0), 84.0, 116.0, wood)
    block(b, rect(x0, x1 + 3.0, z0 - 3.0, z1 + 3.0), 116.0, 119.0, dark)
    block(b, rect(x0, x1 + 3.0, z0 - 3.0, z1 + 3.0), 82.0, 84.0, dark)
    for k in range(3):
        block(b, rect(x0 + 2.0, x1 - 1.0, z0 + 2.0 + k * 4.0, z1 - 2.0 - k * 4.0), 119.0 + k * 3.0, 122.0 + k * 3.0, wood)
    poster(b, x1 + 2.0, 100.0, -88.0, 25.0, 25.0, "attic_clock", "x+", "#fbf6e6", t=0.5)
    b.add("torus", [x1 + 2.5, 100.0, -88.0], [29.0, 8.0, 29.0], BRASS, r=[0.0, 0.0, math.pi / 2.0], material="metal", collide=False)
    block(b, rect(x1, x1 + 1.0, z0, z0 + 9.0), 0.0, 6.0, dark)
    block(b, rect(x1, x1 + 1.0, z1 - 9.0, z1), 0.0, 6.0, dark)
    block(b, rect(x0, x1 - 2.0, z0 + 2.4, z1 - 2.4), 80.0, 84.0, dark)
    block(b, rect(x0, x1, z0 + 2.4, z1 - 2.4), 0.0, 0.4, "#a87848", studs=True)
    b.box([x0 + 3.0, 40.0, -88.0], [0.6, 76.0, 0.6], BRASS, material="metal", collide=False)
    b.box([x0 + 0.2, 9.6, -88.0], [0.6, 1.0, 14.0], "#ffd890", material="neon")
    poster(b, x0, 5.6, -88.0, 13.0, 6.0, "attic_painting1", "x+", "#1e2a5a", t=0.3)
    RIGS["clock"] = (x1 + 2.9, 100.0, -88.0, 11.0)
    RIGS["pendulum"] = (x0 + 8.0, 79.0, -88.0, 46.0)
    _keep(rect(x0, x1 + 8.0, z0 - 4.0, z1 + 4.0))
    # the chimney breast: brick, warm to lean on
    c = rect(-400.0, -381.0, 42.0, 106.0)
    block(b, c, 0.0, 168.0, BRICK)
    for k in range(64):
        zz = 45.0 + (k * 23.7) % 57.0
        yy = 1.6 + ((k * 7) % 40) * 3.2
        tint = tone(BRICK, (0.82, 1.14, 0.92, 1.24)[k % 4])
        b.box([-380.95, yy, zz], [0.3, 2.4, 5.6], tint, collide=False)
    block(b, rect(-381.0, -379.0, 40.0, 108.0), 18.0, 20.0, "#d8c8b0")
    block(b, rect(-381.0, -380.0, 88.0, 98.0), 3.0, 12.0, "#3a3e44", material="metal")
    b.box([-379.9, 7.5, 93.0], [0.24, 1.0, 5.0], "#ff8a3a", material="neon", collide=False)
    bx, bz = -364.0, 66.0                                                                    # the bed
    b.cyl([bx, 1.6, bz], [32.0, 3.2, 32.0], "#b8863e")
    b.cyl([bx, 3.3, bz], [26.0, 1.0, 26.0], "#e85a6a")
    for k in range(18):
        ang = k * math.tau / 18.0 + 0.1
        b.box([bx + math.sin(ang) * 14.8, 3.9, bz + math.cos(ang) * 14.8], [5.4, 2.0, 1.6], "#c8964a" if k % 2 else "#a87632", r=[0.0, ang, 0.0], collide=False)
    b.box([bx + 17.0, 4.0, bz], [0.8, 8.0, 0.8], "#e8cfa0")
    b.box([bx + 17.0, 8.6, bz], [0.7, 4.4, 15.0], CREAM, collide=True)
    poster(b, bx + 17.35, 8.6, bz, 15.0, 4.4, sign_decal("BISCUIT'S BED (NEVER USED)", CREAM, "#a83a2a", 3.4), "x+", CREAM, t=0.24)
    _keep(rect(-400.0, -344.0, 40.0, 108.0))
    # the sewing machine on its treadle table; its drawers make the stair
    t = rect(-382.0, -322.0, 198.0, 238.0)
    ty = 26.0
    slab(b, t, ty, 2.4, "#a8703a", studs=True)
    for x in (t[0] + 4.0, t[1] - 4.0):
        for z in (t[2] + 4.0, t[3] - 4.0):
            block(b, rect(x - 1.4, x + 1.4, z - 1.4, z + 1.4), 0.0, ty - 2.4, "#26282c", material="metal")
        for q in (-1.0, 1.0):
            b.box([x, 12.0, 218.0], [1.0, 1.0, 38.0], "#26282c", r=[q * 0.56, 0.0, 0.0], material="metal", collide=False)
    block(b, rect(-364.0, -340.0, 208.0, 226.0), 2.0, 3.2, "#26282c", material="metal")
    b.add("torus", [-333.0, 12.0, 218.0], [20.0, 6.0, 20.0], "#26282c", r=[0.0, 0.0, math.pi / 2.0], material="metal", collide=False)
    black, gold = "#1e1e26", "#e8c25a"
    block(b, rect(-376.0, -330.0, 211.0, 227.0), ty, ty + 3.2, black)
    block(b, rect(-342.0, -332.0, 213.0, 225.0), ty + 3.2, ty + 22.0, black)
    block(b, rect(-374.0, -332.0, 214.0, 224.0), ty + 22.0, ty + 29.0, black)
    block(b, rect(-374.0, -365.0, 214.0, 224.0), ty + 13.0, ty + 22.0, black)
    b.cyl([-327.6, ty + 20.0, 219.0], [15.0, 2.4, 15.0], "#c8ccd2", r=[0.0, 0.0, math.pi / 2.0], material="metal", collide=False)
    for z in (210.94, 227.06):
        b.box([-353.0, ty + 1.8, z], [42.0, 0.5, 0.16], gold, collide=False)
    for z, face in ((214.0, "z-"), (224.0, "z+")):
        poster(b, -353.0, ty + 25.6, z, 28.0, 4.6, sign_decal("NIMBLE", black, gold, 6.0), face, black, t=0.2)
    b.cyl([-350.0, ty + 31.0, 219.0], [6.0, 4.0, 6.0], "#3a9ad8")
    b.box([-369.6, ty + 3.32, 219.0], [9.0, 0.3, 6.0], STEEL, material="metal", collide=False)
    block(b, rect(-380.0, -346.0, 205.0, 211.0), ty, ty + 0.6, "#e85a6a", studs=True)          # what she was making: a cat's coat
    b.box([-360.0, ty + 0.66, 208.0], [20.0, 0.12, 0.5], "#fff6dc", collide=False)
    RIGS["sewing"] = (-369.6, ty + 13.0, 219.0)
    _steps(b, "x", -278.0, t[1], 206.0, 214.0, 0.0, ty, ("#b8863e", "#a87632", "#c8964a"), rise=1.6, fill=-0.3)
    for k in range(4):
        b.box([-318.0 + k * 9.0, 20.0 - k * 5.2, 205.86], [2.0, 1.0, 0.3], BRASS, material="metal")
    b.mark("perch", -330.0, ty, 204.0)
    _keep(rect(-386.0, -276.0, 194.0, 242.0))
    # the round window in the gable, rain on it and the storm behind (the client lights it)
    for s in (-1.0, 1.0):
        x = s * 399.6
        b.cyl([x, 176.0, 0.0], [50.0, 1.4, 50.0], "#efe6d2", r=[0.0, 0.0, math.pi / 2.0], collide=False)
        b.cyl([x - s * 0.5, 176.0, 0.0], [43.0, 1.2, 43.0], "#33507e", material="neon", r=[0.0, 0.0, math.pi / 2.0], collide=False)
        b.box([x - s * 1.4, 176.0, 0.0], [1.0, 44.0, 2.4], "#efe6d2", collide=False)
        b.box([x - s * 1.4, 176.0, 0.0], [1.02, 2.4, 44.0], "#efe6d2", collide=False)
    RIGS["windows"] = [(-398.0, 176.0, 0.0, 21.0, 1.0), (398.0, 176.0, 0.0, 21.0, -1.0)]


# =============================================================== the underboard
def _carton(b: ArenaArea, r: Rect, h: float, c: str, label: str, faces: Sequence[str], fg: str = "#3a2a20", tape: bool = True) -> None:
    """A storage box, taped, and labelled in felt pen (or, with no label,
    printed with the arrows and the wine glass every such box has)."""
    x0, x1, z0, z1 = r
    block(b, r, 0.0, h, c, studs=h < 7.0)
    cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    if tape:
        for z, s in ((z0, -1.0), (z1, 1.0)):
            b.box([cx, h - 1.7, z + s * 0.07], [2.6, 3.4, 0.14], "#d8c08a", collide=False)
    for f in faces:
        px, pz = (cx, {"z-": z0, "z+": z1}[f]) if f in ("z-", "z+") else ({"x-": x0, "x+": x1}[f], cz)
        if label:
            poster(b, px, min(h * 0.52, 6.4), pz, 15.0, 5.4, sign_decal(label, tone(c, 1.12), fg, 2.78), f, tone(c, 1.12), t=0.2)
        else:
            poster(b, px, 5.6, pz, 9.0, 6.0, "attic_carton", f, c, t=0.16)


def _ub_lamp(b: ArenaArea, x: float, z: float, c: str = "#ffdf9a", big: bool = False) -> None:
    """A bulb holder screwed up under the board, its bulb on."""
    d = 4.0 if big else 2.4
    b.cyl([x, UNDER - 0.5, z], [d * 0.9, 1.0, d * 0.9], "#2a2826", collide=False)
    b.cyl([x, UNDER - 1.4, z], [d * 0.6, 0.9, d * 0.6], BRASS, material="metal", collide=False)
    b.sphere([x, UNDER - 1.8 - d * 0.42, z], [d, d, d], c, material="neon", collide=False)


def _wire(b: ArenaArea, pts: Sequence[Tuple[float, float]], y: float, c: str, w: float = 0.5) -> None:
    """A wire stapled along under the board, square corners and all."""
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        lx, lz = abs(bx - ax) + w, abs(bz - az) + w
        b.box([(ax + bx) / 2.0, y, (az + bz) / 2.0], [max(w, lx), w, max(w, lz)], c, collide=False)


def _underboard(b: ArenaArea, rng: random.Random) -> None:
    """Under the layout: the boxes stored there make its streets, bulbs and
    wires hang over them, the transformers hum, the turntable's motor turns
    in the middle -- and the mice have had a town here since 1974."""
    # battens under the ply, the legs that hold it all up
    for k in range(9):
        z = -147.6 + k * 36.9
        for xa, xb in ((-184.0, -141.0), (-109.0, 109.0), (141.0, 184.0)) if abs(z) < 8.0 else ((-184.0, 184.0),):
            if k == 0 or abs(z - (-136.0)) > 6.0:
                block(b, rect(xa, xb, z - 1.0, z + 1.0), UNDER - 1.4, UNDER, "#a87842", collide=False)
    for x in (-92.0, -45.0, 45.0, 92.0):
        for z in (-14.0, 14.0, -101.0, 101.0):
            block(b, rect(x - 1.9, x + 1.9, z - 1.9, z + 1.9), 0.0, UNDER, "#b88a50")
            block(b, rect(x - 2.5, x + 2.5, z - 2.5, z + 2.5), 0.0, 1.2, "#8a6236")
    K1, K2, K3, K4 = CARD, "#d8b080", CARD_DARK, "#c0986a"
    BOXES = (
        # the west end, north to south
        (rect(-168.0, -143.0, -128.0, -106.0), 12.6, K1, "FONDUE SETS x3", ("z+", "x-")),
        (rect(-137.0, -114.0, -147.0, -126.0), 13.2, K3, "", ("x+",)),
        (rect(-137.0, -114.0, -120.0, -106.0), 9.4, K2, "", ("z+", "x+")),
        (rect(-168.0, -144.0, -89.0, -65.0), 13.0, "#3a7aa8", "CABLES - MYSTERY", ("z-", "x-")),
        (rect(-138.0, -114.0, -89.0, -65.0), 11.0, K1, "", ("z-", "x+")),
        (rect(-168.0, -144.0, -58.0, -34.0), 12.2, K2, "EMPTY BOXES", ("x-", "z+")),
        (rect(-138.0, -114.0, -58.0, -34.0), 13.0, K3, "BOXES FOR BOXES", ("x+", "z+")),
        (rect(-168.0, -144.0, 18.0, 42.0), 12.4, K1, "TAX 1974-81", ("z-", "x-")),
        (rect(-138.0, -114.0, 18.0, 42.0), 13.0, "#a83a34", "", ("z-", "x+")),
        (rect(-168.0, -144.0, 48.0, 88.0), 13.2, K3, "CURTAINS (HORRID)", ("x-", "z+")),
        (rect(-138.0, -114.0, 48.0, 88.0), 10.4, K2, "STRING TOO SHORT TO USE", ("x+", "z+")),
        (rect(-168.0, -142.0, 106.0, 147.0), 13.0, K4, "", ("z-", "x-")),
        (rect(-136.0, -114.0, 106.0, 126.0), 11.6, "#4a8a5a", "", ("z-", "x+")),
        (rect(-136.0, -114.0, 132.0, 147.0), 13.0, K1, "", ("x+", "z+")),
        # the middle, either side of the motor
        (rect(-34.0, -4.0, -89.0, -66.0), 12.8, K3, "SCHOOL REPORTS (BURN)", ("z-", "x-")),
        (rect(2.0, 34.0, -89.0, -66.0), 13.2, "#d8a032", "", ("z-", "x+")),
        (rect(-34.0, 6.0, 66.0, 89.0), 13.0, K1, "WOOL (ALL OF IT)", ("z+", "x-")),
        (rect(12.0, 34.0, 66.0, 89.0), 11.0, K2, "LOVE LETTERS??", ("z+", "x+")),
        # the east end
        (rect(116.0, 140.0, -147.0, -124.0), 13.0, K1, "", ("x-", "z+")),
        (rect(148.0, 180.0, -147.0, -122.0), 12.0, K3, "", ("x+", "z+")),
        (rect(116.0, 142.0, -88.0, -58.0), 13.2, "#8a5ac0", "", ("x-", "z-")),
        (rect(150.0, 180.0, -88.0, -62.0), 10.0, K2, "SKITTLES (9 OF 10)", ("x+", "z-")),
        (rect(150.0, 180.0, -54.0, -18.0), 13.0, K4, "", ("x+", "z+")),
        (rect(116.0, 142.0, -50.0, -18.0), 12.0, K1, "HALF A CANOE", ("x-", "z+")),
        (rect(116.0, 142.0, 18.0, 52.0), 13.0, K3, "", ("x-", "z-")),
        (rect(150.0, 180.0, 18.0, 46.0), 12.6, "#d8402e", "THE FONDUE RECIPES", ("x+", "z-")),
        (rect(116.0, 142.0, 60.0, 89.0), 11.0, K2, "ONE GLOVE EACH", ("x-", "z+")),
        (rect(150.0, 180.0, 54.0, 89.0), 13.2, K1, "", ("x+", "z+")),
        (rect(116.0, 146.0, 106.0, 147.0), 13.0, K4, "BROKEN - KEEP", ("x-", "z-")),
        (rect(154.0, 180.0, 106.0, 147.0), 12.0, K3, "NOT BROKEN - THROW", ("x+", "z-")),
    )
    for r, h, c, text, faces in BOXES:
        _carton(b, r, h, c, text, faces, fg="#fff2d0" if c not in (K1, K2, K3, K4) else "#3a2a20", tape=c in (K1, K2, K3, K4))
        _keep(r)
    _bulb_cave(b)
    _spare_people(b)
    _mouse_town(b)
    _transformers(b)
    # the motor under the turntable, its gears the client's
    block(b, rect(-8.0, 8.0, -8.0, 8.0), 0.0, 7.0, "#4a5a6a", material="metal")
    for k in range(5):
        b.box([0.0, 1.4 + k * 1.2, 8.06], [13.0, 0.5, 0.2], "#2a3440", collide=False)
        b.box([0.0, 1.4 + k * 1.2, -8.06], [13.0, 0.5, 0.2], "#2a3440", collide=False)
    b.cyl([0.0, 10.5, 0.0], [4.0, 7.0, 4.0], "#c8ccd2", material="metal")
    poster(b, -8.0, 4.0, 0.0, 10.0, 3.4, sign_decal("MIND YOUR FUR", "#f6c832", INK, 2.9), "x-", "#f6c832")
    poster(b, 8.0, 4.0, 0.0, 10.0, 3.4, sign_decal("MIND YOUR FUR", "#f6c832", INK, 2.9), "x+", "#f6c832")
    b.box([0.0, -0.08, 0.0], [36.0, 0.4, 36.0], "#8a5a34", collide=False)
    RIGS["motor"] = (0.0, 9.4, 0.0)
    for ang in range(4):
        x, z = 21.0 * math.cos(ang * math.pi / 2.0 + math.pi / 4.0), 21.0 * math.sin(ang * math.pi / 2.0 + math.pi / 4.0)
        b.cyl([x, 6.0, z], [2.0, 12.0, 2.0], "#c8ccd2", material="metal")
        _ub_lamp(b, x, z + 3.0, "#ffcf7a", big=True)
    # bulbs down every street, a colour to a street
    for k in range(13):
        x = -174.0 + k * 29.0
        if abs(x) < 22.0:
            continue
        for z, c in ((-97.0, "#ffd88a"), (0.0 if abs(abs(x) - 125.0) > 18.0 else 11.0, "#ffe9b0"), (97.0, "#ffc8a0")):
            _ub_lamp(b, x, z, c)
    for k in range(9):
        z = -134.0 + k * 33.5
        for x, c in ((-176.5, "#a8e8ff"), (-104.0, "#ffd88a"), (-45.0, "#ffb0d0"), (45.0, "#b8ffb0"), (104.0, "#ffd88a")):
            if min(abs(z), abs(abs(z) - 97.0)) > 9.0:
                _ub_lamp(b, x, z, c)
    # wires: the bus bars down the main street and branches off them
    for k, c in enumerate(("#d8322a", "#f6c832", "#3aa655", "#2f7ad0", "#26282c")):
        z, q = 6.0 + k * 0.9, k * 0.9
        _wire(b, [(-108.0, z), (-32.0 + q, z), (-32.0 + q, 34.0 - q), (32.0 - q, 34.0 - q), (32.0 - q, z), (108.0, z)], UNDER - 1.62, c)
        x = -41.0 + k * 1.1
        _wire(b, [(x, -146.0), (x, -36.0 - k)], UNDER - 1.62, c)
        _wire(b, [(-x, 146.0), (-x, 36.0 + k)], UNDER - 1.62, c)
        _wire(b, [(70.0 + k * 2.0, -112.0), (70.0 + k * 2.0, -86.0)], UNDER - 1.62, c)
    RIGS["mice"] = RIGS.get("mice", []) + [
        [(-176.0, 0.1, -80.0), (-176.0, 0.1, 60.0), (-150.0, 0.1, 97.0), (-104.0, 0.1, 97.0), (-104.0, 0.1, 12.0), (-176.0, 0.1, 10.0)],
        [(104.0, 0.1, -97.0), (48.0, 0.1, -97.0), (45.0, 0.1, -24.0), (100.0, 0.1, -10.0), (146.0, 0.1, -10.0), (146.0, 0.1, -97.0)],
        [(-74.0, 0.1, 30.0), (-60.0, 0.1, 52.0), (-74.0, 0.1, 74.0), (-88.0, 0.1, 52.0)],
        [(-100.0, 0.1, -10.0), (-40.0, 0.1, 10.0), (-24.0, 0.1, 24.0), (24.0, 0.1, 24.0), (44.0, 0.1, 0.0), (24.0, 0.1, -24.0), (-24.0, 0.1, -24.0)],
        [(45.0, 0.1, 40.0), (45.0, 0.1, 140.0), (60.0, 0.1, 170.0), (100.0, 0.1, 160.0), (104.0, 0.1, 97.0), (60.0, 0.1, 97.0)]]


def _bulb_cave(b: ArenaArea) -> None:
    """The box of Christmas lights, on its side and spilling: go in one end
    and out of the other through all of them, lit."""
    r = rect(-34.0, 34.0, -146.0, -108.0)
    c = "#c83a34"
    block(b, rect(r[0], r[1], r[2], r[2] + 1.0), 0.0, 13.4, c)
    for xa, xb in ((r[0], -9.0), (9.0, r[1])):
        block(b, rect(xa, xb, r[3] - 1.0, r[3]), 0.0, 13.4, c)
    block(b, rect(-9.0, 9.0, r[3] - 1.0, r[3]), 10.0, 13.4, c)
    b.box([0.0, 0.1, -127.0], [66.0, 0.2, 36.0], "#8a2a26", collide=False)
    poster(b, 0.0, 11.7, r[3], 17.0, 2.6, sign_decal("XMAS LIGHTS (TANGLED)", c, "#fff2c0", 6.5), "z+", c)
    bulbs = ("#ff5a4a", "#ffd84a", "#5aff8a", "#5ab8ff", "#ff8af0")
    for k in range(22):                                                                       # strung in loops over your head
        x, z = -31.0 + (k * 17.3) % 62.0, -142.0 + (k * 11.9) % 30.0
        b.cyl([x, UNDER - 0.9, z], [0.2, 1.8, 0.2], "#1e4a2a", collide=False)
        b.box([x, UNDER - 2.2, z], [1.5, 1.7, 1.5], bulbs[k % 5], material="neon", collide=False, r=[0.0, k * 0.7, 0.0])
    for k in range(18):                                                                       # and in drifts along the walls
        x = -31.0 + k * 3.65
        s = 2.4 + (k % 3) * 0.9
        block(b, rect(x - s / 2.0, x + s / 2.0, -144.8, -144.8 + s), 0.2, 0.2 + s, bulbs[(k * 2) % 5], material="neon")
        if abs(x) > 12.0:
            block(b, rect(x - s / 2.0, x + s / 2.0, -109.2 - s, -109.2), 0.2, 0.2 + s, bulbs[(k * 2 + 3) % 5], material="neon")
    for k in range(4):                                                                        # one or two are as big as you are
        x = (-24.0, 21.0, -14.0, 27.0)[k]
        z = (-128.0, -132.0, -136.0, -118.0)[k]
        b.cyl([x, 1.1, z], [3.4, 2.2, 3.4], "#1e4a2a")
        b.sphere([x, 4.6, z], [5.0, 6.4, 5.0], bulbs[k], material="neon")
    _keep(r)


def _spare_people(b: ArenaArea) -> None:
    """The box marked SPARE PEOPLE.  They are standing in it in rows (the
    client puts them there), waiting to be glued down somewhere."""
    r = rect(-34.0, 34.0, 108.0, 146.0)
    c = "#d8b080"
    block(b, rect(r[0], r[1], r[3] - 1.0, r[3]), 0.0, 13.4, c)
    for xa, xb in ((r[0], -9.0), (9.0, r[1])):
        block(b, rect(xa, xb, r[2], r[2] + 1.0), 0.0, 13.4, c)
    block(b, rect(-9.0, 9.0, r[2], r[2] + 1.0), 10.0, 13.4, c)
    b.box([0.0, 0.1, 127.0], [66.0, 0.2, 36.0], "#b88a58", collide=False)
    poster(b, 0.0, 11.7, r[2], 17.0, 2.6, sign_decal("SPARE PEOPLE", c, "#7a1f1a", 6.5), "z-", c)
    for k in range(3):                                                                        # polystyrene, cut to hold them
        for q in (-1.0, 1.0):
            block(b, rect(q * 21.0 - 10.0, q * 21.0 + 10.0, 117.0 + k * 9.0, 121.0 + k * 9.0), 0.2, 1.8, "#f6f8fa", studs=True)
    for x in (-20.0, 20.0):
        for z in (118.0, 136.0):
            _ub_lamp(b, x, z + 5.0, "#fff0d0")
    poster(b, 0.0, 7.0, r[3] - 1.0, 16.0, 5.4, sign_decal("GLUE ON FEET, NOT HEAD (SEE STATION)", "#f6f2e6", "#3a2a20", 3.0), "z-", "#f6f2e6")
    RIGS["spares"] = [[(q * 21.0 - 7.5 + u * 5.0, 1.8, 119.0 + k * 9.0) for u in range(4)] for k in range(3) for q in (-1.0, 1.0)]
    _keep(r)


def _mouse_town(b: ArenaArea) -> None:
    """Skirting St Mary: a boot let as flats, a teapot, a cheese-box cafe, a
    chapel in a cuckoo clock, round a green made of a face flannel."""
    # the green
    b.box([-74.0, 0.14, 53.0], [34.0, 0.28, 40.0], "#7ac04a", collide=False)
    b.box([-74.0, 0.2, 53.0], [30.0, 0.3, 36.0], "#8ad058", collide=False)
    b.cyl([-74.0, 1.0, 53.0], [7.0, 2.0, 7.0], "#d8a868")                                    # a pump: a perfume bottle
    b.cyl([-74.0, 4.0, 53.0], [4.0, 4.0, 4.0], "#a8d8e8", material="glass", alpha=0.7)
    b.sphere([-74.0, 7.4, 53.0], [3.4, 3.4, 3.4], "#e85a9a")
    # the boot: a door in the heel, windows up the ankle
    a = rect(-93.0, -80.0, 18.0, 38.0)
    c = "#8a4a2a"
    building(b, a, 0.0, 12.4, c, t=1.0, roof=False, floor_colour="#c8a068", lights="", doors={"x+": [(21.0, 28.0, 8.8)]},
             windows={"z-": [(-90.0, -84.0, 3.0, 7.0)]}, glass=True)
    slab(b, a, 13.2, 0.8, tone(c, 0.86))
    block(b, rect(-80.0, -73.0, 29.4, 38.0), 0.0, 6.4, tone(c, 1.12))
    block(b, rect(-93.4, -72.6, 38.0, 38.6), 0.0, 1.4, "#2a1e18")
    for k in range(4):
        b.box([-79.94, 4.0 + k * 2.2, 33.6], [0.2, 0.5, 5.0], "#f2e2c0", collide=False)
    b.box([-86.0, 12.22, 28.0], [8.0, 0.5, 1.6], "#ffe0a0", material="neon", collide=False)
    block(b, rect(-92.0, -87.0, 30.0, 36.6), 0.4, 2.0, "#e85a8a", studs=True)
    # the teapot: chipped, retired, freehold
    b.cyl([-60.4, 5.0, 28.0], [15.0, 10.0, 15.0], "#5ab0c8")
    b.cyl([-60.4, 10.6, 28.0], [11.0, 1.4, 11.0], "#e8f0f2")
    b.box([-67.4, 3.6, 28.0], [1.6, 6.6, 4.6], "#7a4a2a")
    b.box([-67.6, 7.6, 28.0], [1.6, 1.4, 5.6], "#e8f0f2")
    for z in (22.6, 33.4):
        b.box([-65.2, 6.0, z], [1.2, 2.4, 2.4], "#ffe6a8", material="neon", collide=False, r=[0.0, 0.7 if z < 28 else -0.7, 0.0])
    # the cafe: a round cheese box, awning, tables of drawing pins
    a = rect(-68.0, -56.0, 72.0, 88.0)
    building(b, a, 0.0, 10.6, "#f2dca0", t=1.0, roof_colour="#e8c25a", roof_t=0.8, floor_colour="#d8322a", lights=WARM, doors={"x-": [(75.0, 85.0, 8.8)]})
    poster(b, -68.0, 9.8, 80.0, 11.0, 1.4, sign_decal("LE GRAND FROMAGE", "#3a6a4a", "#fff0c0", 7.8), "x-", "#3a6a4a", t=0.3)
    block(b, rect(-59.6, -57.4, 74.0, 86.0), 0.4, 3.4, "#a87044")
    for k in range(4):
        b.box([-58.5, 4.1, 75.6 + k * 2.8], [1.6, 1.4, 1.8], "#f6c832" if k % 2 else "#f0e2a8")
    for x, z in ((-72.4, 77.0), (-72.4, 83.6)):
        _pin(b, x, z, 0.0, "#d8322a")
    # the cuckoo clock chapel, its bird due on the hour (the client's)
    a = rect(-93.0, -81.0, 68.0, 84.0)
    building(b, a, 0.0, 10.0, "#7a4a26", t=1.0, roof_colour="#5a3418", roof_t=0.8, floor_colour="#c8a068", lights=WARM, doors={"x+": [(72.0, 80.0, 8.8)]})
    gable(b, a, 10.8, "#5a3418", "x", 2, 1.1, 0.4)
    poster(b, -81.0, 9.4, 76.0, 3.0, 1.2, "attic_louvre", "x+", "#7a4a26", t=0.2)
    for k in range(3):
        block(b, rect(-91.0 + k * 3.0, -90.0 + k * 3.0, 70.6, 74.6), 0.4, 1.6, "#a87044")
        block(b, rect(-91.0 + k * 3.0, -90.0 + k * 3.0, 77.4, 81.4), 0.4, 1.6, "#a87044")
    # up the street to the north: matchbox flats, a cinema of a slide viewer, washing
    for k, (x0, x1, z0, z1, c, text) in enumerate(((-93.0, -76.0, -36.0, -18.0, "#e8b83a", ""), (-72.0, -56.0, -36.0, -18.0, "#5ab878", "RATS NEED NOT APPLY"),
                                                   (-93.0, -76.0, -66.0, -44.0, "#e87a5a", "CHEESE EXCHANGE"), (-72.0, -56.0, -66.0, -44.0, "#8a7ad0", ""))):
        a = rect(x0, x1, z0, z1)
        front = "x-" if x0 < -80.0 else "x+"
        door = ((z0 + z1) / 2.0 - 4.0, (z0 + z1) / 2.0 + 4.0, 8.8)
        building(b, a, 0.0, 11.0, c, t=1.0, roof_colour=tone(c, 0.8), roof_t=0.8, floor_colour="#d8b080", lights=WARM, doors={front: [door]})
        at = x0 if front == "x-" else x1
        if text:
            poster(b, at, 10.0, (z0 + z1) / 2.0, 14.0, 1.6, sign_decal(text, tone(c, 0.7), "#fff2c8", 8.75), front, tone(c, 0.7), t=0.3)
        for zz in (z0 + 2.6, z1 - 2.6):
            b.box([at + (-0.06 if front == "x-" else 0.06), 5.4, zz], [0.12, 2.6, 2.4], "#ffe6a8", material="neon", collide=False)
        inner = x0 + 1.0 if front == "x+" else x1 - 1.0
        s = 1.0 if front == "x+" else -1.0
        block(b, rect(inner, inner + s * 4.0, z0 + 1.6, z0 + 7.0), 0.4, 2.0, ("#e85a8a", "#3a9ad8", "#f6c832", "#c89058")[k], studs=True)
        block(b, rect(inner, inner + s * 2.4, z1 - 7.0, z1 - 1.6), 0.4, 6.0, "#8a5a34")
    _carton(b, rect(-93.0, -56.0, -89.0, -72.0), 12.8, "#d8b080", "", ("z-", "x+"))
    for x, z in ((-74.0, 14.0), (-74.0, 97.0)):
        b.box([x, 11.2, z], [20.0, 2.4, 0.4], "#3a5a3a", collide=False, decal=sign_decal("SKIRTING ST MARY", "#3a5a3a", "#fff0c0", 8.3), r=[0.0, math.pi if z < 50 else 0.0, 0.0])
        for q in (-9.0, 9.0):
            b.box([x + q, 13.2, z], [0.3, 1.8, 0.3], "#c8ccd2", collide=False)
    _keep(rect(-94.0, -54.0, 16.0, 90.0))
    _keep(rect(-94.0, -54.0, -90.0, -16.0))


def _transformers(b: ArenaArea) -> None:
    """The transformers: two iron boxes the size of houses, coils between
    them, sparks across the gap (the client's); south of the main street a
    wood of old radio valves."""
    iron, copper = "#3e4650", "#c87a3a"
    for z0, z1, name in ((-88.0, -66.0, "HUMMING BIRD"), (-44.0, -22.0, "HUMMING BIRD")):
        block(b, rect(58.0, 90.0, z0, z1), 0.0, 11.0, iron, material="metal")
        for k in range(8):
            b.box([60.6 + k * 3.9, 11.5, (z0 + z1) / 2.0], [1.6, 1.0, z1 - z0 - 2.0], "#5a646e", collide=False)
        for z, face in ((z0, "z-"), (z1, "z+")):
            poster(b, 74.0, 7.4, z, 17.0, 3.0, sign_decal(name, "#f6c832", INK, 5.7), face, "#f6c832")
            b.box([64.0, 3.2, z + (0.04 if face == "z+" else -0.04)], [2.0, 2.0, 0.3], "#5aff6a", material="neon", collide=False)
            b.box([84.0, 3.2, z + (0.04 if face == "z+" else -0.04)], [2.0, 2.0, 0.3], "#ff5a4a", material="neon", collide=False)
    for x in (62.0, 74.0, 86.0):
        b.cyl([x, 4.6, -55.0], [6.4, 9.2, 6.4], copper, material="metal")
        for k in range(6):
            b.cyl([x, 1.2 + k * 1.5, -55.0], [6.8, 0.4, 6.8], tone(copper, 0.78))
        b.sphere([x, 10.4, -55.0], [3.6, 3.6, 3.6], "#d8dee4", material="metal", collide=False)
    RIGS["sparks"] = [(62.0, 10.6, -55.0), (74.0, 10.6, -55.0), (86.0, 10.6, -55.0)]
    _keep(rect(56.0, 92.0, -90.0, -18.0))
    glow = ("#ffb45a", "#ff8a4a", "#ffd07a")
    for k in range(13):
        x, z = 60.0 + (k * 13.7) % 29.0, 22.0 + (k * 23.1) % 64.0
        h = 7.0 + (k % 3) * 1.6
        d = 4.4 + (k % 2) * 1.2
        if any(math.hypot(x - 60.0 - (q * 13.7) % 29.0, z - 22.0 - (q * 23.1) % 64.0) < 8.0 for q in range(k)):
            continue
        b.cyl([x, 0.9, z], [d + 0.8, 1.8, d + 0.8], "#2a2420")
        b.cyl([x, 1.8 + h / 2.0, z], [d, h, d], "#f2e0c8", material="glass", alpha=0.32)
        b.box([x, 1.8 + h * 0.42, z], [d * 0.36, h * 0.6, d * 0.36], glow[k % 3], material="neon", collide=False)
        b.cyl([x, 1.8 + h * 0.84, z], [d * 0.6, 0.4, d * 0.6], "#8a929a", material="metal", collide=False)
        _keep(rect(x - 4.0, x + 4.0, z - 4.0, z + 4.0))
    b.box([74.0, -0.04, 54.0], [36.0, 0.4, 70.0], "#6a4a34", collide=False)
    b.box([74.0, 11.4, 18.0], [22.0, 2.0, 0.4], "#5a2f1a", collide=False, decal=sign_decal("VALVE WOOD - PICK NOTHING", "#5a2f1a", "#ffd890", 11.0), r=[0.0, math.pi, 0.0])
    for q in (-10.0, 10.0):
        b.box([74.0 + q, 13.2, 18.0], [0.3, 1.8, 0.3], "#c8ccd2", collide=False)


# ================================================================ green things
def _sponge(b: ArenaArea, x: float, z: float, y: float, s: float, c: str) -> None:
    """A bush torn off a bath sponge."""
    b.box([x, y + 0.9 * s, z], [3.0 * s, 1.8 * s, 2.6 * s], c, studs=True)
    b.box([x + 0.5 * s, y + 2.2 * s, z - 0.3 * s], [1.8 * s, 0.9 * s, 1.6 * s], tone(c, 1.14), studs=True)


def _green_things(b: ArenaArea, rng: random.Random) -> None:
    """Whatever is not something else yet: bottle-brush trees, sponge bushes,
    lichen, telegraph poles of matchwood with cotton between them, and the
    tree she has just put in."""
    land = LAND["board"]
    greens = ("#2f8a4a", "#3aa655", "#58a848", "#1f7a58", "#8ab83a")
    placed: List[Tuple[float, float, float]] = []

    def clear(x: float, z: float, r: float) -> bool:
        if not _off_track(x, z, r, 9.0) or _blocked(x, z, r + 0.5) or min(x + 185.0, 185.0 - x, z + 150.0, 150.0 - z) < r + 1.0:
            return False
        if any(math.hypot(x - px, z - pz) < r + pr + 1.0 for px, pz, pr in placed):
            return False
        # the cat's ways on and off the board stay open
        if 66.0 < abs(x) < 104.0 and abs(z) > 90.0:
            return False
        if any(c[0] - r <= x <= c[1] + r and c[2] - r <= z <= c[3] + r and k < 6 for k, (c, _c) in enumerate(ROADS)):
            return False
        h = [land.height(x + dx, z + dz) for dx in (-r * 0.6, r * 0.6) for dz in (-r * 0.6, r * 0.6)]
        return max(h) - min(h) < 1.2 and max(h) < 28.0
    tries = trees = bushes = 0
    while tries < 2600 and (trees < 46 or bushes < 60):
        tries += 1
        x, z = rng.uniform(-183.0, 183.0), rng.uniform(-148.0, 148.0)
        if trees < 46 and tries % 2:
            s = rng.uniform(1.5, 2.6)
            if clear(x, z, 1.3 * s):
                _brush_tree(b, x, z, land.height(x, z), s, rng.choice(greens))
                placed.append((x, z, 2.0 * s))
                trees += 1
        elif bushes < 60:
            s = rng.uniform(0.7, 1.3)
            if clear(x, z, 1.8 * s):
                y = min(land.height(x + dx, z + dz) for dx in (-1.4 * s, 1.4 * s) for dz in (-1.2 * s, 1.2 * s))
                _sponge(b, x, z, y, s, rng.choice(("#8ac84a", "#f0d050", "#5cb878", "#e8a0c0", "#a8d85a")))
                placed.append((x, z, 1.8 * s))
                bushes += 1
    # flowers and tufts that nobody can trip over
    for k in range(120):
        x, z = rng.uniform(-182.0, 182.0), rng.uniform(-147.0, 147.0)
        if not clear(x, z, 0.8):
            continue
        y = land.height(x, z)
        c = rng.choice(("#f6d23a", "#e85a8a", "#fbf8f0", "#d8322a", "#8a7ae0"))
        b.box([x, y + 0.2, z], [0.9, 0.4, 0.9], c, collide=False)
        b.box([x + 0.8, y + 0.14, z + 0.6], [0.6, 0.28, 0.6], tone(c, 1.1), collide=False)
    # the telegraph: matchsticks, a crossbar, cotton from one to the next
    for path, side in ((LANE_A, 1.0), (LANE_B, -1.0)):
        total = rails.length(path)
        last = None
        d = 96.0
        while d < total - 70.0:
            x, z, yaw = beside(path, d, side * 11.0)
            d += 34.0
            if _blocked(x, z, 1.6) or not _off_track(x, z, 0.8, 8.0) or any(math.hypot(x - px, z - pz) < pr + 1.0 for px, pz, pr in placed):
                last = None
                continue
            y = _ground(x, z)
            if y <= 0.1:
                last = None
                continue
            _match(b, x, z, y, 13.0, 0.9)
            b.box([x, y + 12.0, z], [5.0, 0.6, 0.6], "#d8b47c", r=[0.0, yaw + math.pi / 2.0, 0.0], collide=False)
            if last is not None and math.hypot(x - last[0], z - last[2]) < 44.0:
                (ax, ay, az) = last
                run = math.hypot(x - ax, z - az)
                b.box([(ax + x) / 2.0, (ay + y) / 2.0 + 12.2, (az + z) / 2.0], [0.16, 0.16, math.hypot(run, y - ay)], "#f6f2ea",
                      r=[-math.atan2(y - ay, run), math.atan2(x - ax, z - az), 0.0], collide=False)
            last = (x, y, z)


# ===================================================================== the rigs
def _rigs(b: ArenaArea) -> None:
    """Everything that moves, handed to the client's script
    (static/js/worlds/rail_rivals/attic.js) with where it is."""
    def pts(rows):
        return [b.at(*p[:3]) for p in rows]
    g = RIGS
    b.rig("attic_bulb", BULB[0], BULB[1], BULB[2], radius=420.0)
    b.rig("attic_sky", 0.0, 176.0, 0.0, radius=900.0, panes=[[b.at(x, y, z), r, s] for x, y, z, r, s in g["windows"]],
          roof=[b.at(sx, RIDGE_Y - (RIDGE_Y - EAVE_Y) * abs(sz) / HALF[1] - 9.0, sz) for sx, sz in ((112.0, -118.0), (-118.0, 118.0))], pitch=round(PITCH, 4))
    b.rig("attic_highline", 0.0, EAVE_Y, 0.0, radius=900.0, loop=pts(g["highline"]))
    b.rig("attic_slippers", *g["slippers"], radius=80.0, floor=-74.0)
    b.rig("attic_hand", -20.0, 19.0, 74.0, radius=160.0, spots=pts([(-88.0, _ground(-88.0, 12.0), 12.0), (94.0, _ground(94.0, 34.0), 34.0), (-22.0, 19.0, -76.0), (100.0, _ground(100.0, -72.0), -72.0)]))
    x, y, z = g["hanky"]
    b.rig("attic_flag", x, y, z, radius=30.0, look="hanky")
    b.rig("attic_cable", *g["cable"][0], radius=400.0, a=b.at(*g["cable"][0]), c=b.at(*g["cable"][1]))
    b.rig("attic_lights", 0.0, 60.0, 0.0, radius=900.0,
          strings=[[b.at(*a), b.at(*c), n] for key in ("fairy", "tinsel", "garland") for a, c, n in g.get(key, [])])
    b.rig("attic_folk", 0.0, 20.0, 0.0, radius=700.0, people=[[b.at(px, py, pz), round(yaw, 3), pose, seed] for px, py, pz, yaw, pose, seed in g["folk"]])
    b.rig("attic_upside", *g["upside"], radius=30.0)
    b.rig("attic_sliders", 0.0, 19.0, -110.0, radius=120.0, slots=[pts(s) for s in g["slots"]])
    b.rig("attic_smoke", 0.0, 40.0, 0.0, radius=700.0, stacks=pts(g["smoke"]))
    b.rig("attic_steam", 330.0, 26.0, 0.0, radius=80.0, cups=pts(g["steam"]), spout=b.at(*g["teapot"]))
    x, y, z, scale = g["pinwheel"]
    b.rig("attic_pinwheel", x, y, z, radius=40.0)
    b.rig("attic_flock", -122.0, 18.0, -40.0, radius=80.0, sheep=[[b.at(px, py, pz), k] for px, py, pz, k in g["sheep"]])
    b.rig("attic_ducks", *g["ducks"][:3], radius=30.0, r=g["ducks"][3])
    b.rig("attic_swans", *g["swans"][:3], radius=60.0, rx=g["swans"][3], rz=g["swans"][4])
    b.rig("attic_boats", *g["boats"][:3], radius=90.0, rx=g["boats"][3], rz=g["boats"][4])
    b.rig("attic_lakeline", 0.0, 18.0, 109.0, radius=110.0, loop=pts(g["lakeline"]))
    b.rig("attic_salt", *g["salt"], radius=200.0)
    b.rig("attic_carousel", *g["carousel"][:3], radius=60.0, r=g["carousel"][3])
    b.rig("attic_wheel", *g["wheel"][:3], radius=60.0, r=g["wheel"][3])
    b.rig("attic_wagon", 146.0, 21.0, -92.0, radius=80.0, a=b.at(*g["wagon"][0]), c=b.at(*g["wagon"][1]))
    b.rig("attic_joker", *g["joker"], radius=30.0)
    x, y, z0, z1 = g["crane"]
    b.rig("attic_crane", x, y, (z0 + z1) / 2.0, radius=60.0, z0=round(z0 + b.oz, 2), z1=round(z1 + b.oz, 2), floor=22.0)
    b.rig("attic_piano", *g["piano"][:3], radius=60.0, n=g["piano"][3], w=g["piano"][4])
    b.rig("attic_globe", *g["globe"][:3], radius=50.0, d=g["globe"][3])
    b.rig("attic_musicbox", *g["musicbox"][:3], radius=60.0, w=g["musicbox"][3], dancer=b.at(*g["dancer"]))
    b.rig("attic_bookworm", 301.0, 40.0, -221.4, radius=40.0)
    for k, (tx, ty, tz, s) in enumerate(g.get("tree", [])):
        b.rig("attic_treelights", tx, ty, tz, radius=50.0, s=s)
    b.rig("attic_dolls", 330.0, 30.0, 0.0, radius=140.0, heads=[[b.at(px, py, pz), round(yaw, 3), who] for px, py, pz, yaw, who in g["dolls"]])
    b.rig("attic_dominoes", 206.0, 0.0, 114.0, radius=80.0, a=b.at(*g["dominoes"][0]), c=b.at(*g["dominoes"][1]), n=g["dominoes"][2])
    b.rig("attic_torch", *g["torch"], radius=160.0)
    b.rig("attic_alarm", *g["alarm"][:3], radius=40.0, r=g["alarm"][3])
    b.rig("attic_snowglobe", *g["snowglobe"][:3], radius=40.0, r=g["snowglobe"][3])
    b.rig("attic_flash", *g["flash"], radius=90.0)
    b.rig("attic_soldiers", *g["soldiers"][0], radius=60.0, line=pts(g["soldiers"]))
    b.rig("attic_jack", *g["jack"], radius=40.0)
    b.rig("attic_record", *g["record"][:3], radius=60.0, r=g["record"][3], horn=b.at(*g["horn"]))
    b.rig("attic_iron", *g["iron"], radius=40.0)
    b.rig("attic_wireless", *g["wireless"][:3], radius=60.0, w=g["wireless"][3])
    b.rig("attic_washing", *g["washing"][0], radius=40.0, a=b.at(*g["washing"][0]), c=b.at(*g["washing"][1]))
    b.rig("attic_clock", *g["clock"][:3], radius=120.0, r=g["clock"][3], pivot=b.at(*g["pendulum"][:3]), len=g["pendulum"][3])
    b.rig("attic_sewing", *g["sewing"], radius=50.0)
    b.rig("attic_motor", *g["motor"], radius=60.0)
    b.rig("attic_sparks", 74.0, 10.6, -55.0, radius=50.0, balls=pts(g["sparks"]))
    b.rig("attic_spares", 0.0, 2.0, 127.0, radius=60.0, rows=[pts(r) for r in g["spares"]])
    b.rig("attic_mice", -40.0, 0.0, 0.0, radius=500.0, runs=[pts(r) for r in g["mice"]])
    b.rig("attic_spider", -72.0, UNDER, 97.0, radius=40.0, drop=9.0)
    b.rig("attic_spider", 112.0, 104.0, -150.0, radius=140.0, drop=46.0, big=1)
    b.rig("attic_film", *g["film"], radius=40.0)
    b.rig("attic_vane", *g["vane"], radius=30.0)
    b.rig("attic_ringlamps", 0.0, 22.0, 0.0, radius=60.0, lamps=pts(g["ringlamps"]))
    b.rig("attic_dust", 0.0, 90.0, 0.0, radius=500.0)
    b.rig("attic_warm", 0.0, 20.0, 0.0, radius=700.0, spots=[[b.at(px, py, pz), round(yaw, 3)] for px, py, pz, yaw in g["warm"]])
    b.rig("attic_yarn", 30.0, 0.0, 0.0, radius=700.0, balls=[b.at(30.0, 0.0, s * 176.0) for s in (-1.0, 1.0)])
    b.rig("attic_plane", 60.0, 92.0, 0.0, radius=300.0, r=128.0)
    b.rig("attic_toys", 0.0, 0.0, 0.0, radius=700.0, robot=pts([(-20.0, 0.0, -186.0), (60.0, 0.0, -186.0)]), duck=pts([(-320.0, 0.0, -62.0), (-320.0, 0.0, -108.0)]),
          top=b.at(244.0, 0.0, -30.0), yoyo=b.at(146.0, 0.0, 214.0))
