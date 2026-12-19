"""Glenmorrow Viaduct -- a Highland railway on a soft wet afternoon: heather
on the hills, mist on the bens, showers blowing through and a rainbow
after them, a village of white cottages round the junction, a castle on
its island in the loch -- and at the end of both lines, the glen, crossed
on two great stone viaducts with the river and the distillery far below.

Layout (north is -z: up to the bens; south is the loch)::

    z -250  the bens, mist, the stag on the ridge            the falls at the head of the glen
            CORRIE YARD (lane a)  the pinewood, the bothy    \\      the gorge      BEN MORROW (lane b end)
            the coo park    the kirk                 the north viaduct ======= over the glen
    z    0  the smithy, the green  -X- GLENMORROW, the square, the signal box   the games   the
                                    the hotel, the pub, the post office          distillery  stone circle
            LOCHSIDE YARD (lane b)  the croft   cottages down to the quay   the south viaduct =====
    z +250  the loch: the castle on its island, the quay, Nessie, the steamer, the monument  KYLE OF MORROW

The twist (``drifts``, ``drift_style`` coo): every so often a herd of
Highland coos wanders onto a line in front of its cart and stands there,
chewing.  The cart stops at them; its company has to shoo them off (hold
E by the coos) -- the drifts of Silverpine Pass, with horns.
"""
from __future__ import annotations

import math
import random

from ..kit import (WARM, WOOD, WOOD_DARK, ArenaArea, backdrop, building, flight, gable, ground, lantern, rect,
                   sign_decal, slab, threshold, wall_sign)
from . import common, rails
from .land import Land, densify, world_lane
from .newlines import blocked_by, lay_piece, levers_at, off_lines, rim, scatter, smooth, start_yard, terminus
from .rails import fillet, mirror, telegraph

HALF = (400.0, 250.0)
SKY = {"top": "#56708e", "horizon": "#e2dacb", "sun": [-0.62, 0.36, 0.46], "clouds": 1.0, "tint": "#fff0dc"}
AMBIENT = "#9aa4a8"
GROUND = "#5e7e3e"
FOG = 700.0

# --------------------------------------------------------------- palette
GRASS = "#6a8a3e"
GREEN = "#5a9a3e"
HEATHER = "#7a4a6e"
HEATHER_LIGHT = "#8e5a84"
BRACKEN = "#9a6a36"
PEAT = "#3e2e24"
ROCK = "#7a7874"
ROCK_DARK = "#5a5856"
SHINGLE = "#9a9488"
STONE = "#a8a294"
STONE_DARK = "#7e786c"
HARL = "#f0ece2"
SLATE = "#4a5058"
TAR = "#2a2826"
PINE = "#2e5a3a"
PINE_DARK = "#24482e"
BARK = "#8a4a2e"
BIRCH = "#e8e4dc"
GORSE = "#e8c82a"
RIVER = "#4a6a72"
LOCH = "#3a5a6a"
RED = "#b8302a"
BLUE = "#2a4a8a"
GREEN_DOOR = "#2a6a3a"
CREAM = "#f2ead8"
INK = "#2a2420"
GOLD = "#d8a83a"
COPPER = "#c87a3a"
TARTAN = ("#b8302a", "#2a5a3a", "#2a3a6a", "#e8c84a")

# ----------------------------------------------------------------- lanes
WAY = [(-372.0, -150.0), (-290.0, -150.0), (-200.0, -104.0), (-110.0, -84.0), (-40.0, -26.0), (40.0, 26.0),
       (180.0, 150.0), (372.0, 150.0)]
TOWN = 10.0
START_Y = 4.0
END_Y = 22.0
PROFILE_X = [(-400.0, START_Y), (-300.0, START_Y), (-240.0, 5.0), (-170.0, 7.5), (-100.0, 9.5), (-50.0, TOWN),
             (50.0, TOWN), (100.0, 12.5), (150.0, 17.5), (190.0, 21.5), (206.0, END_Y), (400.0, END_Y)]


def _profile(x: float) -> float:
    for (x0, y0), (x1, y1) in zip(PROFILE_X, PROFILE_X[1:]):
        if x <= x1:
            k = 0.0 if x1 <= x0 else max(0.0, (x - x0) / (x1 - x0))
            return y0 + (y1 - y0) * k
    return PROFILE_X[-1][1]


LANE_A = [(round(x, 4), round(z, 4)) for x, z in densify(fillet(WAY, radius=50.0, step=4.0), 6.0)]
YS = [round(_profile(x), 3) for x, _z in LANE_A]
LANE_B = mirror(LANE_A)
LANES = (LANE_A, LANE_B)
LANE_OF = {"a": LANE_A, "b": LANE_B}
TOTAL = rails.length(LANE_A)

# --------------------------------------------------------------- the glen
GLEN_X = 250.0
RIVER_HALF = 5.0
FLOOR = [(-250.0, 15.0), (-232.0, 14.0), (-150.0, 11.0), (-60.0, 7.0), (60.0, 4.5), (150.0, 3.0), (190.0, 1.6),
         (260.0, 1.0)]
VIA = (205.2, 294.9)            # each viaduct's deck, west to east (both lines run straight along x here)
ABUT = (206.6, 294.2)           # the faces of its abutments
PIER_W = 2.6
BAYS = 8
DECK_T = 1.4

# ------------------------------------------------------------- the loch
LOCH_Z0 = 186.0                 # the ground is open south of this (the shore wanders between)
WATER_TOP = 0.6
FLOOR_Y = -12.0
DEEP_Y = -72.0
DROWN_Y = -4.0

# ------------------------------------------------------------ the places
KIRK = rect(-9.3, 9.3, -89.7, -61.3)
TOWER = rect(-4.7, 4.7, -61.3, -51.7)
HOTEL = rect(-27.3, -9.7, -53.7, -37.3)
SHOP = rect(9.7, 25.3, -51.7, -37.3)
PUB = rect(9.7, 29.3, 41.3, 59.7)
POST = rect(-29.3, -9.7, 41.3, 57.7)
PHONE = (-7.6, 63.0)
COTTAGES = [(rect(-27.3, -11.7, 66.3, 77.7), "x+"), (rect(-27.3, -11.7, 82.3, 93.7), "x+"),
            (rect(-26.3, -11.7, 104.3, 115.7), "x+"), (rect(-26.3, -11.7, 120.3, 131.7), "x+"),
            (rect(-25.3, -11.7, 142.3, 153.7), "x+"), (rect(-25.3, -11.7, 158.3, 169.7), "x+"),
            (rect(11.7, 27.3, 66.3, 77.7), "x-"), (rect(11.7, 27.3, 82.3, 93.7), "x-"),
            (rect(11.7, 26.3, 104.3, 115.7), "x-"), (rect(11.7, 26.3, 120.3, 131.7), "x-"),
            (rect(11.7, 25.3, 142.3, 153.7), "x-"), (rect(11.7, 25.3, 158.3, 169.7), "x-")]
DOORS = ("#2a4a8a", "#b8302a", "#2a6a3a", "#e8c84a", "#5a3a6a", "#2a6a7a")
QUAY = rect(-6.7, 6.7, 199.3, 222.7)
GREEN_AREA = rect(-76.0, -50.0, -12.0, 12.0)
SMITHY = rect(-104.3, -85.7, -9.3, 9.3)
SIGNAL_BOX = rect(36.3, 47.7, -5.7, 5.7)
GAMES = rect(84.0, 164.0, -44.0, 44.0)
STAGE = rect(140.3, 155.7, -9.7, 9.7)
MARQUEE = rect(96.3, 115.7, -39.7, -26.3)
DISTILLERY = rect(256.0, 301.0, -47.0, 47.0)
STILLS = rect(259.3, 277.7, -15.7, 7.7)
MALTINGS = rect(261.3, 285.7, -41.7, -23.3)
WAREHOUSES = (rect(260.3, 296.7, 15.3, 27.7), rect(260.3, 296.7, 31.3, 43.7))
STACK = (289.5, -10.5)
WHEEL = (257.9, -21.0)
FANK = rect(214.3, 233.7, -86.7, -63.3)
CASTLE = (-120.0, 226.0)        # the island's middle
ISLAND = rect(-138.0, -102.0, 209.0, 243.0)
MONUMENT = (226.0, 186.0)
PIER = rect(266.3, 271.7, 196.0, 228.0)
CROFT = rect(-170.3, -149.7, 136.3, 147.7)
COO_PARK = rect(-292.0, -212.0, -48.0, 48.0)
BOTHY = rect(-238.3, -225.7, -214.7, -205.3)
STONES = (348.0, 0.0)
LODGE = rect(318.3, 343.7, -118.7, -101.3)
DEPOTS = (("a", 0.40, 1.0, "GLENMORROW", 1, SLATE),
          ("a", 0.70, -1.0, "DRUMBEG", 2, RED),
          ("b", 0.40, -1.0, "KIRKTON", 1, SLATE),
          ("b", 0.70, 1.0, "BALNAIN", 2, RED))
COAL = ((-200.0, -46.0), (-200.0, 46.0), (112.0, -58.0), (112.0, 58.0))
LEVER_SPOTS = {"a": ((0.22, 1.0), (0.58, -1.0)), "b": ((0.22, -1.0), (0.58, 1.0))}

KEEP: list = []
BASES: dict = {}
RIGS: dict = {}
LAND: dict = {}
PADS: dict = {}


def build(b: ArenaArea) -> None:
    rng = random.Random(0x6C3E)
    del KEEP[:]
    BASES.clear()
    RIGS.clear()
    PADS.clear()
    for key in ("smoke", "folk", "windows", "boats", "sheep", "flags", "semaphores", "casks"):
        RIGS[key] = []
    land = _land()
    LAND["land"] = land
    b.extra.update({
        "accent": "#c27ab8", "twist": "drifts", "drift_style": "coo",
        "lanes": {"a": world_lane(b, LANE_A, YS), "b": world_lane(b, LANE_B, YS)},
        "names": {"a": "the Heather line", "b": "the Thistle line"},
        "drown_y": DROWN_Y, "drown_what": "the loch",
    })
    ground(b, GRASS, soil="#4a3a2a", holes=[rect(-HALF[0] - b.margin, HALF[0] + b.margin, LOCH_Z0,
                                                HALF[1] + b.margin)])
    land.build(b, GRASS)
    _loch(b)
    _tracks(b)
    for z in (150.0, -150.0):
        _viaduct(b, land, z)
    start_yard(b, "a", LANE_A, 1.0, "CORRIE YARD", SLATE, KEEP, base=START_Y, sign_bg=CREAM, sign_fg=INK)
    start_yard(b, "b", LANE_B, -1.0, "LOCHSIDE YARD", SLATE, KEEP, base=START_Y, sign_bg=CREAM, sign_fg=INK)
    terminus(b, "a", LANE_A, -1.0, "KYLE OF MORROW", SLATE, KEEP, base=END_Y, sign_bg=CREAM, sign_fg=INK,
             house=_terminus_house)
    terminus(b, "b", LANE_B, 1.0, "BEN MORROW", SLATE, KEEP, base=END_Y, sign_bg=CREAM, sign_fg=INK,
             house=_terminus_house)
    common.place_depots(b, DEPOTS, LANE_OF, BASES, KEEP)
    levers_at(b, land, LANE_OF, LEVER_SPOTS, KEEP)
    common.place_coal(b, COAL, BASES, rng, KEEP)
    _river(b, land)
    _falls(b, land)
    _village(b, rng, land)
    _kirk(b, land)
    _quay(b, rng, land)
    _green(b, land)
    _smithy(b, land)
    _signal_box(b, land)
    _games(b, rng, land)
    _distillery(b, rng, land)
    _fank(b, rng, land)
    _castle(b, rng, land)
    _monument(b, land)
    _pier(b, land)
    _croft(b, rng, land)
    _coo_park(b, rng, land)
    _bothy(b, land)
    _township(b, land)
    _stones(b, land)
    _lodge(b, land)
    _walls(b, land)
    _woods(b, rng, land)
    _scatter(b, rng, land)
    telegraph(b, LANE_A, -1.0, ground=land.height, skip=_blocked_or_viaduct)
    telegraph(b, LANE_B, 1.0, ground=land.height, skip=_blocked_or_viaduct)
    _edge(b, rng)
    _rigs(b, land)
    for x, z, name in ((-350, -150, "Corrie Yard"), (-350, 150, "Lochside Yard"), (0, 0, "the junction"),
                       (0, -70, "the kirk"), (-18, -45, "the hotel"), (18, -44, "the shop"), (19, 50, "the pub"),
                       (-19, 50, "the post office"), (0, 110, "Main Street"), (0, 212, "the quay"),
                       (-68, 0, "the green"), (-95, 0, "the smithy"), (42, 0, "the signal box"),
                       (124, 0, "the games field"), (250, 150, "the south viaduct"), (250, -150, "the north viaduct"),
                       (275, 0, "the distillery"), (250, -232, "the falls"), (224, -75, "the fank"),
                       (CASTLE[0], CASTLE[1], "the castle"), (MONUMENT[0], MONUMENT[1], "the monument"),
                       (269, 212, "the steamer pier"), (-160, 142, "the croft"), (-252, 0, "the coo park"),
                       (-232, -210, "the bothy"), (STONES[0], STONES[1], "the stone circle"),
                       (331, -110, "the lodge"), (344, 176, "Kyle of Morrow"), (344, -176, "Ben Morrow"),
                       (-300, -205, "the pinewood"), (40, -215, "the ridge"), (250, 60, "the river")):
        b.landmark(float(x), float(z), name)
    b.camera(-30.0, 34.0, 60.0, 30.0, 12.0, -10.0)
    b.camera(150.0, 40.0, 70.0, 250.0, 14.0, 150.0)
    b.camera(190.0, 44.0, -40.0, 262.0, 8.0, 0.0)
    b.camera(-40.0, 24.0, 170.0, -120.0, 8.0, 226.0)


def _keep(area) -> None:
    KEEP.append(area)


def _blocked(x: float, z: float) -> bool:
    return blocked_by(KEEP, x, z) or z > _shore(x) - 3.0


def _blocked_or_viaduct(x: float, z: float) -> bool:
    return _blocked(x, z) or (VIA[0] - 8.0 < x < VIA[1] + 4.0 and abs(abs(z) - 150.0) < 30.0)


# ==================================================================== land
def _shore(x: float) -> float:
    """Where the loch's water starts, going south."""
    return 200.0 + 5.0 * math.sin(x / 37.0 + 0.5) + 3.0 * math.sin(x / 13.0 + 1.1)


def _floor(z: float) -> float:
    for (z0, y0), (z1, y1) in zip(FLOOR, FLOOR[1:]):
        if z <= z1:
            k = 0.0 if z1 <= z0 else max(0.0, (z - z0) / (z1 - z0))
            return y0 + (y1 - y0) * k
    return FLOOR[-1][1]


def _glen(z: float):
    """The glen's floor half-width and the half-width of its rims at z."""
    mid = 1.0 - smooth((abs(z) - 90.0) / 50.0)
    f, r = 10.0 + 20.0 * mid, 44.0 + 36.0 * mid
    if z > 0.0:
        r = max(r, 44.0 + 16.0 * smooth((z - 100.0) / 40.0))           # wider by the south viaduct
    if z < -160.0:
        f, r = 8.0, 34.0                                                 # the gorge up to the falls
    if z > 165.0:
        f, r = max(f, 10.0 + (z - 165.0) * 0.8), max(r, 60.0 + (z - 165.0) * 0.6)
    return f, r


def _in_glen(x: float, z: float, pad: float = 0.0) -> bool:
    f, r = _glen(z)
    return abs(x - GLEN_X) < r + pad and z > -236.0


def _height(x: float, z: float) -> float:
    h = _profile(min(max(x, -400.0), 400.0)) + 0.8
    h += 1.6 * math.sin(x / 37.0 + z / 61.0 + 0.4) + 1.2 * math.sin(z / 29.0 - x / 47.0 + 1.3)
    out = smooth((abs(x) - 60.0) / 60.0) * 0.6 + smooth((abs(z) - 50.0) / 60.0) * 0.4
    h += out * (2.6 * math.sin(x / 53.0 - z / 79.0 + 2.0) * math.cos(z / 43.0 + x / 120.0)
                + 3.2 * math.sin(x / 83.0 + 0.7) * math.sin(z / 71.0 - x / 160.0 + 0.3))
    # the bens to the north, a ridge along them
    h += 30.0 * smooth((-z - 150.0) / 100.0) + 4.0 * smooth((-z - 190.0) / 30.0) * math.sin(x / 61.0 + 0.8)
    # the stone circle's knoll
    d = math.hypot(x - STONES[0], z - STONES[1])
    h += 3.0 * (1.0 - smooth(d / 30.0))
    # down to the loch (not under the bluff at the east end)
    zs = _shore(x)
    k = smooth((z - (zs - 38.0)) / 36.0) * (1.0 - smooth((x - 284.0) / 14.0))
    h = h * (1.0 - k) + 1.4 * k
    # the glen
    if z > -236.0:
        f, r = _glen(z)
        dx = abs(x - GLEN_X)
        if dx < r:
            fy = _floor(z)
            k = smooth((dx - f) / (r - f))
            h = fy + (h - fy) * k
            if dx < RIVER_HALF:
                h = fy - 1.2
    return max(0.0, h)


def _pad(key: str, area, y, blend: float, land: Land) -> float:
    if y is None:
        cx, cz = (area[0] + area[1]) / 2.0, (area[2] + area[3]) / 2.0
        y = float(round(land.height(cx, cz)))
    land.flatten(area, y, blend)
    PADS[key] = y
    return y


def _land() -> Land:
    hx, hz = HALF
    land = Land(rect(-hx, hx, -hz, hz), cell=5.0, step=1.0)
    land.add(_height)
    land.flatten(rect(-400.0, -310.0, -182.0, -132.0), START_Y, 10.0)
    land.flatten(rect(-400.0, -310.0, 132.0, 182.0), START_Y, 10.0)
    _pad("square", rect(-46.0, 46.0, -32.0, 32.0), TOWN, 10.0, land)
    for key, area in (("kirk", rect(KIRK[0] - 14.0, KIRK[1] + 14.0, KIRK[2] - 8.0, TOWER[3] + 4.0)),
                      ("hotel", rect(HOTEL[0] - 3.0, HOTEL[1] + 1.0, HOTEL[2] - 3.0, HOTEL[3] + 5.0)),
                      ("shop", rect(SHOP[0] - 1.0, SHOP[1] + 3.0, SHOP[2] - 3.0, SHOP[3] + 5.0)),
                      ("signal", rect(SIGNAL_BOX[0] - 5.0, SIGNAL_BOX[1] + 3.0, SIGNAL_BOX[2] - 3.0,
                                      SIGNAL_BOX[3] + 3.0))):
        _pad(key, area, TOWN, 8.0, land)
    for key, area in (("pub", PUB), ("post", POST)):
        _pad(key, rect(area[0] - 3.0, area[1] + 3.0, area[2] - 3.0, area[3] + 3.0), None, 6.0, land)
    for k, (area, facing) in enumerate(COTTAGES):
        out = 6.0
        _pad("cottage%d" % k, rect(area[0] - (out if facing == "x-" else 2.0), area[1] + (out if facing == "x+" else 2.0),
                                   area[2] - 2.0, area[3] + 2.0), None, 5.0, land)
    _pad("green", GREEN_AREA, None, 6.0, land)
    _pad("smithy", rect(SMITHY[0] - 3.0, SMITHY[1] + 6.0, SMITHY[2] - 3.0, SMITHY[3] + 3.0), None, 6.0, land)
    _pad("stage", rect(STAGE[0] - 3.0, STAGE[1] + 3.0, STAGE[2] - 6.0, STAGE[3] + 6.0), None, 8.0, land)
    _pad("marquee", rect(MARQUEE[0] - 3.0, MARQUEE[1] + 3.0, MARQUEE[2] - 3.0, MARQUEE[3] + 5.0), None, 6.0, land)
    _pad("caber", rect(104.0, 126.0, 14.0, 30.0), None, 6.0, land)
    _pad("distillery", DISTILLERY, 6.0, 4.0, land)
    _pad("fank", rect(FANK[0] - 2.0, FANK[1] + 2.0, FANK[2] - 2.0, FANK[3] + 2.0), None, 4.0, land)
    _pad("croft", rect(CROFT[0] - 7.0, CROFT[1] + 12.0, CROFT[2] - 8.0, CROFT[3] + 4.0), None, 6.0, land)
    _pad("bothy", rect(BOTHY[0] - 4.0, BOTHY[1] + 4.0, BOTHY[2] - 4.0, BOTHY[3] + 6.0), None, 6.0, land)
    _pad("stones", rect(STONES[0] - 15.0, STONES[0] + 15.0, STONES[1] - 15.0, STONES[1] + 15.0), None, 8.0, land)
    _pad("lodge", rect(LODGE[0] - 4.0, LODGE[1] + 4.0, LODGE[2] - 4.0, LODGE[3] + 8.0), None, 6.0, land)
    for k, area in enumerate(TOWNSHIP):
        _pad("ruin%d" % k, rect(area[0] - 2.0, area[1] + 2.0, area[2] - 2.0, area[3] + 2.0), None, 4.0, land)
    _pad("monument", rect(MONUMENT[0] - 6.0, MONUMENT[0] + 6.0, MONUMENT[1] - 6.0, MONUMENT[1] + 6.0), None, 4.0,
         land)
    common.plan_depots(land, DEPOTS, LANE_OF, YS, BASES)
    common.plan_coal(land, COAL, BASES)
    # the lines are pinned to the ground everywhere but over the glen
    for path in LANES:
        cut = [i for i, (x, _z) in enumerate(path) if x < VIA[0] - 1.0]
        land.pin_path(path[:cut[-1] + 1], YS[:cut[-1] + 1], half=7.0, blend=10.0)
    for sz in (1.0, -1.0):
        land.flatten(rect(296.0, 390.0, sz * 150.0 - 7.0, sz * 150.0 + 7.0), END_Y)
        land.flatten(rect(300.0, 392.0, min(sz * 157.0, sz * 196.0), max(sz * 157.0, sz * 196.0)), END_Y, 8.0)
    # nothing of the glen's sides comes up through the viaducts' decks
    for i, j, x, z in land.cells():
        if VIA[0] - 3.0 < x < VIA[1] + 0.5 and abs(abs(z) - 150.0) < 10.5 and land.pin[j][i] is None:
            land.h[j][i] = min(land.h[j][i], END_Y - 1.6)
    # the loch: open water south of its shore
    for i, j, x, z in land.cells():
        if z > _shore(x):
            land.hole[j][i] = True

    def paint(x: float, z: float, h: float):
        if z > _shore(x) - 7.0 and x < 290.0:
            return SHINGLE
        if abs(x) < 5.0 and -50.0 < z < 200.0:
            return "#6e6a62"                                   # Main Street
        if _in_glen(x, z):
            f, r = _glen(z)
            dx = abs(x - GLEN_X)
            if dx < RIVER_HALF + 0.5:
                return "#5a5a50"
            if dx < f:
                return GREEN if math.sin(z / 9.0 + x / 7.0) > -0.6 else "#6aa040"
            if 0.25 < (dx - f) / (r - f) < 0.85:
                n = math.sin(x / 7.0 + z / 5.0) * math.sin(z / 11.0 - x / 9.0)
                return ROCK if n > 0.25 else (ROCK_DARK if n < -0.4 else ("#6a8a4a" if n < 0.0 else "#7a7a6a"))
        if z < -200.0 and h > 30.0:
            n = math.sin(x / 13.0 + math.sin(z / 9.0) * 1.7) + math.sin(z / 11.0 - x / 31.0)
            return (ROCK, "#8a8682", ROCK_DARK, HEATHER, "#6a7a4a")[int((n + 2.0) * 1.25) % 5]
        if abs(x) < 60.0 and abs(z) < 60.0:
            return None
        moor = math.sin(x / 61.0 + 0.5) * math.sin(z / 47.0 - 0.3) + 0.35 * smooth((-z - 60.0) / 80.0)
        n = math.sin(x / 9.0 + math.sin(z / 13.0) * 1.6) * math.sin(z / 8.0 + math.sin(x / 15.0) * 1.6)
        if moor > 0.1 and n > 0.35:
            return HEATHER_LIGHT if n > 0.75 else HEATHER
        if moor < -0.35 and n < -0.7:
            return BRACKEN
        if h < 9.0 and z > 60.0:
            return GREEN
        return None

    land.colour(paint)
    return land


# ==================================================================== loch
def _loch(b: ArenaArea) -> None:
    """The loch south of the shore: deep, cold water nobody stands in, the
    floor far below, and the water running on out past the edge to the
    far hills."""
    hx, hz, m = b.half_x, b.half_z, b.margin
    r = rect(-hx - m, hx + m, LOCH_Z0, hz + m)
    b.box([0.0, FLOOR_Y - 1.0, (r[2] + r[3]) / 2.0], [r[1] - r[0], 2.0, r[3] - r[2]], "#22343c", collide=False,
          r=[0.0, 0.0001, 0.0])
    slab(b, r, DEEP_Y, 1.0, "#0e1a22")
    b.water(0.0, (r[2] + r[3]) / 2.0, r[1] - r[0] - 0.6, r[3] - r[2], WATER_TOP, LOCH)
    b.box([0.0, WATER_TOP - 0.45, hz + m + 400.0], [2400.0, 0.5, 800.0], "#3a5a68", collide=False,
          material="glass", alpha=0.9, r=[0.0, 0.0001, 0.0])


# ================================================================== tracks
def _tracks(b: ArenaArea) -> None:
    for lane, path in (("a", LANE_A), ("b", LANE_B)):
        lay_piece(b, path, YS, rise=0.0 if lane == "a" else 0.006, ballast="#6a6460")


def _viaduct(b: ArenaArea, land: Land, z: float) -> None:
    """A stone viaduct of eight arches carrying a line over the glen: its
    piers down to the floor (the middle one in the river, with cutwaters),
    the arches stepped out of the spandrels with a ring of dressed
    voussoirs round each, a string course, the deck, a parapet each side.
    Whoever goes over a parapet is a long way down."""
    deck_bot = END_Y - DECK_T
    span = (ABUT[1] - ABUT[0] - PIER_W * (BAYS - 1)) / BAYS
    a = span / 2.0
    ys = deck_bot - 1.0 - a
    depth = 9.6
    stone = "#9a948a"
    # the deck, the string course under it, the parapets
    slab(b, rect(VIA[0], VIA[1], z - 7.0, z + 7.0), END_Y, DECK_T, "#8a847a")
    b.box([(VIA[0] + VIA[1]) / 2.0, deck_bot - 0.2, z], [VIA[1] - VIA[0] - 0.4, 0.4, 14.6], "#b8b2a6")
    for side in (-1.0, 1.0):
        pz = z + side * 6.4
        b.box([(VIA[0] + VIA[1]) / 2.0, END_Y + 0.65, pz], [VIA[1] - VIA[0], 1.3, 0.8], stone)
        b.box([(VIA[0] + VIA[1]) / 2.0, END_Y + 1.42, pz], [VIA[1] - VIA[0] + 0.2, 0.24, 1.1], "#c8c2b6")
    # the abutments, into the glen's sides
    for x0, x1 in ((VIA[0] - 2.4, ABUT[0]), (ABUT[1], VIA[1])):
        lo = min(land.height(x0, z - 5.0), land.height(x1, z + 5.0), land.height(x0, z + 5.0)) - 1.0
        b.box([(x0 + x1) / 2.0, (lo + deck_bot) / 2.0, z], [x1 - x0, deck_bot - lo, depth + 1.2], stone)
    # the piers, and the spandrels stepped round each arch
    for k in range(BAYS):
        left = ABUT[0] + k * (span + PIER_W)
        right = left + span
        cx = (left + right) / 2.0
        if k < BAYS - 1:
            px = right + PIER_W / 2.0
            lo = min(land.height(px - 1.3, z - 4.8), land.height(px + 1.3, z + 4.8),
                     land.height(px - 1.3, z + 4.8), land.height(px + 1.3, z - 4.8)) - 1.0
            b.box([px, (lo + deck_bot) / 2.0, z], [PIER_W, deck_bot - lo, depth], stone)
            # a footing a little wider, and cutwaters where the river runs past
            b.box([px, lo + 1.6, z], [PIER_W + 0.8, 3.2, depth + 0.8], "#7e786e")
            if abs(px - GLEN_X) < RIVER_HALF + 2.0:
                for sgn in (-1.0, 1.0):
                    b.wedge([px, lo + 3.4, z + sgn * (depth / 2.0 + 1.3)], [PIER_W, 4.4, 2.6], "#7e786e",
                            r=[0.0, 0.0 if sgn > 0 else math.pi, 0.0], collide=False)
        cols = 10
        c = span / cols
        for i in range(cols):
            ua, ub = left + i * c - cx, left + (i + 1) * c - cx
            near = 0.0 if ua < 0.0 < ub else min(abs(ua), abs(ub))
            bottom = ys + math.sqrt(max(0.0, a * a - near * near))
            if deck_bot - bottom < 0.05:
                continue
            b.box([cx + (ua + ub) / 2.0, (bottom + deck_bot) / 2.0, z], [c, deck_bot - bottom, depth], stone)
        # the ring of voussoirs round the arch, standing proud of the face
        n = 9
        for i in range(n):
            th = math.pi * (i + 0.5) / n
            rr = a + 0.32
            b.box([cx + rr * math.cos(th), ys + rr * math.sin(th), z], [math.pi * rr / n + 0.06, 0.66, depth + 0.4],
                  "#c2bcae", collide=False, r=[0.0, 0.0, th - math.pi / 2.0])
    RIGS.setdefault("viaducts", []).append(z)


# =================================================================== water
def _river(b: ArenaArea, land: Land) -> None:
    """The river down the glen from the falls to the loch, a length at a
    time, each a little lower than the last; stepping stones and a ford
    where the old drove road crosses."""
    z = -227.3
    while z < 196.0:
        z1 = min(196.0, z + 16.0)
        mid = (z + z1) / 2.0
        bed = float(round(_floor(mid) - 1.2))
        b.water(GLEN_X, mid, 2.0 * RIVER_HALF - 0.4, z1 - z, bed + 0.65, RIVER)
        z = z1
    for k, sz in enumerate((-95.0, -92.5, -90.0, -87.5)):
        bed = float(round(_floor(sz) - 1.2))
        b.box([GLEN_X - 3.0 + k * 2.0, bed + 0.55, sz + (k % 2) * 0.6], [1.6, 1.1, 1.6], STONE_DARK)
    RIGS["river"] = [b.at(GLEN_X, float(round(_floor(zz) - 1.2)) + 0.7, zz) for zz in range(-224, 196, 12)]


def _falls(b: ArenaArea, land: Land) -> None:
    """The falls at the head of the glen: the river comes over the lip of
    the corrie and down the black rock into a pool."""
    top = land.height(GLEN_X, -244.0)
    pool = float(round(_floor(-228.0) - 1.2))
    for k, (dx, w, h) in enumerate(((-9.0, 4.0, 8.0), (8.5, 5.0, 10.0), (-6.0, 3.0, 5.0), (6.0, 3.0, 4.0))):
        b.box([GLEN_X + dx, pool + h / 2.0, -232.6 + k * 0.7], [w, h, 3.0], ROCK_DARK)
    RIGS["falls"] = (GLEN_X, pool + 0.7, -231.0, top)


# ================================================================ buildings
def _cottage(b: ArenaArea, area, base: float, facing: str, colour: str = HARL, roof: str = SLATE,
             door: str = "#2a4a8a", h: float = 6.4, sign: str = "", sign_bg: str = CREAM, sign_fg: str = INK,
             chimneys: bool = True, smoke: bool = True, upstairs: bool = False, porch: bool = False) -> None:
    """A Highland cottage: white harled walls, a door in the middle of the
    front with a window either side (and dormers above, if it has an
    upstairs), a slate roof in steps, a stack at each gable end."""
    x0, x1, z0, z1 = area
    along_x = facing in ("z-", "z+")
    lo, hi = (x0, x1) if along_x else (z0, z1)
    mid = (lo + hi) / 2.0
    out = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}[facing]
    back = {"z+": "z-", "z-": "z+", "x+": "x-", "x-": "x+"}[facing]
    face = {"z+": z1, "z-": z0, "x+": x1, "x-": x0}[facing]
    door_w = 2.6
    # (a wall's openings are columns: no two may share one, so an upper
    # storey's windows go between the lower ones on a wide front, or round
    # the back on a narrow one)
    low, up = (base + 1.9, base + 4.6), (base + h - 3.4, base + h - 0.9)
    behind = [(mid - 1.4, mid + 1.4, base + 2.0, base + 4.4)]
    if upstairs and hi - lo >= 16.0:
        wins = [(lo + 2.1, lo + 4.8) + low, (hi - 4.8, hi - 2.1) + low,
                (lo + 5.6, mid - door_w / 2.0 - 0.6) + up, (mid + door_w / 2.0 + 0.6, hi - 5.6) + up]
        behind = [(lo + 2.1, mid - 1.0) + up, (mid + 1.0, hi - 2.1) + up]
    else:
        wins = [(lo + 2.1, mid - door_w / 2.0 - 0.8) + low, (mid + door_w / 2.0 + 0.8, hi - 2.1) + low]
        if upstairs:
            behind = [(lo + 2.1, mid - 1.0) + up, (mid + 1.0, hi - 2.1) + up]
    wins = [w for w in wins if w[1] - w[0] > 1.2]
    behind = [w for w in behind if w[1] - w[0] > 1.2]
    building(b, area, base, h, colour, roof_colour=roof, floor_colour="#8a7a64",
             doors={facing: [(mid - door_w / 2.0, mid + door_w / 2.0, base + 5.0)]},
             windows={facing: wins, back: behind}, glass=True, lights=WARM)
    threshold(b, area, facing, (mid - door_w / 2.0, mid + door_w / 2.0), y0=base)
    roof_y = base + h + 1.2
    gable(b, area, roof_y, roof, "x" if along_x else "z", 3, 1.25, 0.8)
    # the door itself, painted, standing open against the inside of the wall
    if along_x:
        b.box([mid - door_w / 2.0 + 0.1, base + 2.7, face - out[1] * 3.2], [0.12, 4.6, 2.4], door)
    else:
        b.box([face - out[0] * 3.2, base + 2.7, mid - door_w / 2.0 + 0.1], [2.4, 4.6, 0.12], door)
    if porch:
        pw = door_w + 2.0
        if along_x:
            b.box([mid, base + 3.2, face + out[1] * 1.4], [pw, 6.4, 2.8], colour)
        else:
            b.box([face + out[0] * 1.4, base + 3.2, mid], [2.8, 6.4, pw], colour)
    # the stacks at the gable ends, a pot or two on each
    if chimneys:
        for k, e in enumerate((x0 + 1.1, x1 - 1.1)):
            cx, cz = (e, (z0 + z1) / 2.0) if along_x else ((x0 + x1) / 2.0, z0 + 1.1 if k == 0 else z1 - 1.1)
            top = roof_y + 1.25 * 3 + 1.6
            sx, sz = (1.6, 2.4) if along_x else (2.4, 1.6)
            b.box([cx, (roof_y + top) / 2.0, cz], [sx, top - roof_y, sz], STONE)
            b.cyl([cx, top + 0.4, cz], [0.7, 0.8, 0.7], "#b8644a")
            if smoke and k == 0:
                RIGS["smoke"].append((cx, top + 0.8, cz, 0.5, 9.0))
    if sign:
        w = min(hi - lo - 2.0, max(6.0, len(sign) * 0.9))
        sy = base + h - 0.7 if not upstairs else base + h * 0.5 + 0.1
        if along_x:
            wall_sign(b, mid, sy, face + out[1] * 0.36, w, 1.1, sign_decal(sign, sign_bg, sign_fg, w / 1.1),
                      facing, sign_bg)
        else:
            wall_sign(b, face + out[0] * 0.36, sy, mid, w, 1.1, sign_decal(sign, sign_bg, sign_fg, w / 1.1),
                      facing, sign_bg)
    _keep(rect(x0 - 2.0 - max(0.0, -out[0]) * 4.0, x1 + 2.0 + max(0.0, out[0]) * 4.0,
               z0 - 2.0 - max(0.0, -out[1]) * 4.0, z1 + 2.0 + max(0.0, out[1]) * 4.0))


def _terminus_house(b: ArenaArea, area, sz: float, roof: str) -> None:
    _cottage(b, area, END_Y, "z-" if sz > 0 else "z+", colour=HARL, roof=roof, door="#2a4a8a", h=10.0,
             upstairs=True)


def _village(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """Glenmorrow round its junction: the hotel and the shop on the square,
    the pub and the post office at the top of Main Street, the cottages
    down to the quay, the red telephone box, benches, lamps."""
    _cottage(b, HOTEL, PADS["hotel"], "z+", h=11.0, upstairs=True, sign="GLENMORROW HOTEL", porch=True)
    _cottage(b, SHOP, PADS["shop"], "z+", h=6.6, sign="MACRAE & SON", sign_bg="#2a5a3a", sign_fg=CREAM,
             door="#2a5a3a")
    _cottage(b, PUB, PADS["pub"], "x-", h=10.4, upstairs=True, sign="THE DROVERS ARMS", sign_bg="#5a2a1a",
             sign_fg=GOLD, door="#5a2a1a")
    _cottage(b, POST, PADS["post"], "x+", h=6.6, sign="POST OFFICE", sign_bg=RED, sign_fg=CREAM, door=RED)
    # the pub's hanging sign: a coo, of course
    RIGS["pubsign"] = (PUB[0] - 1.6, PADS["pub"] + 7.2, (PUB[2] + PUB[3]) / 2.0 - 5.0)
    b.box([PUB[0] - 0.85, PADS["pub"] + 8.3, (PUB[2] + PUB[3]) / 2.0 - 5.0], [1.8, 0.24, 0.24], "#2a2420")
    for k, (area, facing) in enumerate(COTTAGES):
        _cottage(b, area, PADS["cottage%d" % k], facing, door=DOORS[k % len(DOORS)],
                 colour=HARL if k % 3 else "#e8dcc4", upstairs=(k % 4 == 1), h=9.6 if k % 4 == 1 else 6.4,
                 smoke=(k % 3 == 0))
        # a garden wall and a gate in front, and a bench by the door
        x0, x1, z0, z1 = area
        base = PADS["cottage%d" % k]
        gx = x1 + 4.4 if facing == "x+" else x0 - 4.4
        for z_a, z_b in ((z0 - 0.6, (z0 + z1) / 2.0 - 1.6), ((z0 + z1) / 2.0 + 1.6, z1 + 0.6)):
            b.box([gx, base + 0.5, (z_a + z_b) / 2.0], [0.8, 1.0, z_b - z_a], STONE)
        flowers = ("#e84a6a", "#f2d24a", "#c86ae8", "#f2f2f2")[k % 4]
        b.box([gx + (-0.9 if facing == "x+" else 0.9), base + 0.2, z0 + 1.6], [1.0, 0.4, 2.4], flowers, collide=False)
    # washing lines behind three of the cottages (the washing is the rigs')
    for k in (1, 4, 7):
        area, facing = COTTAGES[k]
        cx = area[0] - 5.0 if facing == "x+" else area[1] + 5.0
        cz = (area[2] + area[3]) / 2.0
        for px in (cx - 4.1, cx + 4.1):
            py = land.height(px, cz)
            b.box([px, py + 2.6, cz], [0.3, 5.2, 0.3], WOOD_DARK)
    # the telephone box (it rings, if you go up to it)
    px, pz = PHONE
    py = land.height(px, pz)
    b.box([px, py + 1.6, pz], [1.6, 3.2, 1.6], "#c8202a")
    b.box([px, py + 3.35, pz], [1.8, 0.3, 1.8], "#c8202a")
    for sgn in (-1.0, 1.0):
        b.box([px + sgn * 0.82, py + 2.95, pz], [0.04, 0.36, 1.2], CREAM, collide=False)
    RIGS["phone"] = (px, py, pz)
    # the square: a well with a roof over it, benches, lamps
    wx, wz = 0.0, -22.0
    b.cyl([wx, TOWN + 0.6, wz], [3.6, 1.2, 3.6], STONE)
    for sgn in (-1.0, 1.0):
        b.box([wx + sgn * 1.5, TOWN + 2.6, wz], [0.4, 2.8, 0.4], WOOD_DARK)
    b.box([wx, TOWN + 4.1, wz], [4.6, 0.3, 2.6], SLATE)
    for x, z, along in ((-12.0, -30.0, "x"), (12.0, -30.0, "x"), (-14.0, 34.0, "z")):
        _bench(b, x, z, TOWN, along)
    for x, z in ((-8.0, -24.0), (8.0, 24.0), (-30.0, 0.0), (30.0, 0.0), (-6.0, 40.0), (6.0, 96.0), (-6.0, 136.0),
                 (6.0, 176.0)):
        lantern(b, x, land.height(x, z), z, WARM, post=5.6)


def _bench(b: ArenaArea, x: float, z: float, y: float, along: str) -> None:
    sx, sz = (3.2, 1.0) if along == "x" else (1.0, 3.2)
    b.box([x, y + 0.85, z], [sx, 0.2, sz], WOOD)
    for k in (-1.0, 1.0):
        b.box([x + (k * 1.3 if along == "x" else 0.0), y + 0.38, z + (0.0 if along == "x" else k * 1.3)],
              [0.3, 0.76, 0.8] if along == "x" else [0.8, 0.76, 0.3], "#2a2a2e")


def _kirk(b: ArenaArea, land: Land) -> None:
    """The kirk at the top of the street: a plain white nave with tall
    windows, pews inside, the tower in front with its belfry, clock and
    vane, the kirkyard round it with its old stones and a yew."""
    base = PADS["kirk"]
    x0, x1, z0, z1 = KIRK
    tall = [(z0 + 3.0, z0 + 5.6, base + 2.4, base + 8.2), (z0 + 10.0, z0 + 12.6, base + 2.4, base + 8.2),
            (z0 + 17.0, z0 + 19.6, base + 2.4, base + 8.2)]
    building(b, KIRK, base, 10.0, HARL, roof_colour=SLATE, floor_colour="#8a7a64",
             doors={"x+": [(z0 + 22.0, z0 + 25.0, base + 5.6)]}, windows={"x-": tall, "x+": tall[:2]},
             glass=True, lights=WARM)
    threshold(b, KIRK, "x+", (z0 + 22.0, z0 + 25.0), y0=base)
    gable(b, KIRK, base + 11.2, SLATE, "z", 4, 1.5, 0.8)
    for k in range(5):
        z = z0 + 5.0 + k * 3.6
        for side in (-1.0, 1.0):
            b.box([side * 3.6, base + 1.05, z], [4.6, 1.3, 0.9], WOOD)
    b.box([0.0, base + 1.4, z0 + 3.4], [3.6, 2.0, 1.4], WOOD_DARK)          # the pulpit
    # the tower
    tx0, tx1, tz0, tz1 = TOWER
    top = base + 20.0
    b.box([0.0, (base + top) / 2.0, (tz0 + tz1) / 2.0], [tx1 - tx0, top - base, tz1 - tz0], HARL)
    b.box([0.0, top + 0.3, (tz0 + tz1) / 2.0], [tx1 - tx0 + 0.6, 0.6, tz1 - tz0 + 0.6], STONE)
    for face, (fx, fz, yaw) in {"z+": (0.0, tz1, 0.0), "x-": (tx0, (tz0 + tz1) / 2.0, -math.pi / 2.0),
                                "x+": (tx1, (tz0 + tz1) / 2.0, math.pi / 2.0)}.items():
        ox, oz = math.sin(yaw) * 0.04, math.cos(yaw) * 0.04
        b.box([fx + ox, top - 3.0, fz + oz], [2.4, 3.4, 0.08], "#2a2a30", collide=False, r=[0.0, yaw, 0.0])
    b.box([0.0, base + 2.4, tz1 + 0.04], [2.4, 4.8, 0.08], "#4a3a2a", collide=False)
    # the clock over the door
    b.cyl([0.0, top - 7.6, tz1 + 0.1], [3.0, 0.2, 3.0], CREAM, collide=False, r=[math.pi / 2.0, 0.0, 0.0])
    RIGS["clock"] = (0.0, top - 7.6, tz1 + 0.22)
    # the spire, in steps, and the vane
    for k in range(5):
        s = (tx1 - tx0) * (1.0 - k * 0.19)
        b.box([0.0, top + 0.6 + 0.9 * k + 0.45, (tz0 + tz1) / 2.0], [s, 0.9, s], SLATE)
    b.box([0.0, top + 5.1 + 0.8, (tz0 + tz1) / 2.0], [0.2, 1.6, 0.2], "#2a2a2e")
    RIGS["vane"] = (0.0, top + 6.7, (tz0 + tz1) / 2.0)
    RIGS["bell"] = (0.0, top - 3.0, (tz0 + tz1) / 2.0)
    # the kirkyard wall, the gate in front of the tower, the stones, the yew
    gx0, gx1, gz0, gz1 = -21.7, 21.7, -96.3, -58.3
    b.box([0.0, base + 0.6, gz0], [gx1 - gx0, 1.2, 0.8], STONE)
    for sx in (gx0, gx1):
        b.box([sx, base + 0.6, (gz0 + gz1) / 2.0], [0.8, 1.2, gz1 - gz0 - 0.8], STONE)
    for a, c in ((gx0 - 0.4, tx0), (tx1, gx1 + 0.4)):
        b.box([(a + c) / 2.0, base + 0.6, gz1], [c - a, 1.2, 0.8], STONE)
    rng = random.Random(77)
    for side in (-1.0, 1.0):
        for row in range(4):
            for col in range(3):
                x = side * (12.0 + col * 3.0)
                z = gz0 + 5.0 + row * 7.6 + (col % 2) * 1.2
                hgt = 1.2 + rng.random() * 0.8
                b.box([x, base + hgt / 2.0, z], [1.4, hgt, 0.3], ("#9a968c", "#8a867c", "#aaa69a")[col])
    b.cyl([-16.0, base + 2.6, -64.0], [1.2, 5.2, 1.2], BARK)
    b.sphere([-16.0, base + 8.0, -64.0], [7.0, 6.0, 7.0], "#1e3a26", collide=False)
    _keep(rect(gx0 - 2.0, gx1 + 2.0, gz0 - 2.0, tz1 + 2.0))


def _quay(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The quay at the foot of Main Street: a stone pier out into the loch,
    creels and fish boxes, a bollard or two, rowing boats on their ropes."""
    x0, x1, z0, z1 = QUAY
    top = 1.9
    b.box([(x0 + x1) / 2.0, (FLOOR_Y + top) / 2.0, (z0 + z1) / 2.0], [x1 - x0, top - FLOOR_Y, z1 - z0], STONE_DARK)
    b.box([(x0 + x1) / 2.0, top + 0.12, (z0 + z1) / 2.0], [x1 - x0 - 0.4, 0.24, z1 - z0 - 0.4], "#8a857a")
    for z in (z0 + 6.0, z0 + 14.0, z1 - 1.6):
        for x in (x0 + 0.9, x1 - 0.9):
            b.cyl([x, top + 0.7, z], [0.7, 0.9, 0.7], "#2a2a2e")
    for k in range(4):
        b.box([x0 + 1.6 + (k % 2) * 1.4, top + 0.24 + 0.4 + (k // 2) * 0.8, z0 + 9.0], [1.2, 0.8, 1.6],
              ("#3a6a8a", "#c8a43a")[k % 2])
    for k in range(3):
        b.box([x1 - 1.8, top + 0.24 + 0.45, z0 + 3.0 + k * 1.9], [1.8, 0.9, 1.5], "#6a5a3a")
    RIGS["boats"] += [(x0 - 4.0, WATER_TOP, z0 + 8.0, 0.2), (x1 + 4.2, WATER_TOP, z0 + 13.0, -0.3),
                      (x1 + 4.0, WATER_TOP, z1 - 3.0, 0.1)]
    _keep(rect(x0 - 6.0, x1 + 6.0, z0 - 4.0, z1 + 2.0))


def _green(b: ArenaArea, land: Land) -> None:
    """The green between the lines at the west end of the village: the war
    memorial on its steps, a bench, a flagpole."""
    y = PADS["green"]
    cx, cz = (GREEN_AREA[0] + GREEN_AREA[1]) / 2.0, 0.0
    for k, s in enumerate((7.0, 5.4, 3.8)):
        b.box([cx, y + 0.3 + k * 0.6, cz], [s, 0.6, s], "#b8b2a6")
    b.box([cx, y + 1.8 + 3.0, cz], [1.6, 6.0, 1.6], "#c8c2b6")
    b.box([cx, y + 7.8 + 0.6, cz], [1.0, 1.2, 1.0], "#c8c2b6")
    b.box([cx + 0.82, y + 3.4, cz], [0.04, 1.6, 1.2], "#4a4a4a", collide=False)
    _bench(b, cx - 6.0, cz + 7.0, y, "x")
    _bench(b, cx + 6.0, cz - 7.0, y, "x")
    b.cyl([cx + 9.0, y + 6.0, cz + 6.0], [0.3, 12.0, 0.3], CREAM)
    RIGS["flags"].append((cx + 9.0, y + 11.0, cz + 6.0 + 0.0, TARTAN[:2]))
    _keep(GREEN_AREA)


def _smithy(b: ArenaArea, land: Land) -> None:
    y = PADS["smithy"]
    _cottage(b, SMITHY, y, "x+", colour="#c8c0b0", roof=SLATE, door="#3a2a1a", h=6.0, sign="SMIDDY",
             sign_bg="#2a2420", sign_fg=GOLD)
    x1 = SMITHY[1]
    b.box([x1 + 2.6, y + 0.9, 3.4], [1.6, 1.8, 1.2], "#2a2a2e")                 # the anvil block
    b.box([x1 + 2.6, y + 2.0, 3.4], [2.0, 0.4, 0.8], "#3a3a40", material="metal")
    b.cyl([x1 + 2.8, y + 0.6, -4.0], [2.6, 1.2, 2.6], "#5a4a3a")                 # the quench tub
    RIGS["forge"] = (x1 + 2.6, y + 2.2, 3.4)


def _signal_box(b: ArenaArea, land: Land) -> None:
    """The signal box at the junction: a stone base, the glazed cabin up a
    flight of steps, the lever frame inside -- a fine perch."""
    x0, x1, z0, z1 = SIGNAL_BOX
    y = PADS["signal"]
    up = y + 5.0
    b.box([(x0 + x1) / 2.0, (y + up) / 2.0, (z0 + z1) / 2.0], [x1 - x0, up - y, z1 - z0], STONE)
    wins = [(z0 + 0.8, z1 - 0.8, up + 1.6, up + 4.4)]
    building(b, SIGNAL_BOX, up, 5.6, "#8a5a3a", roof_colour=SLATE, floor_colour="#6a5a4a",
             doors={"x+": [(z0 + 0.9, z0 + 3.1, up + 4.6)]}, windows={"x-": wins, "z-": [(x0 + 1.0, x1 - 1.0, up + 1.6,
                                                                                   up + 4.4)],
                                                                  "z+": [(x0 + 1.0, x1 - 1.0, up + 1.6, up + 4.4)]},
             glass=True, lights=WARM)
    gable(b, SIGNAL_BOX, up + 6.8, SLATE, "z", 2, 1.2, 0.8)
    flight(b, "z", z0 - 6.2, z0 - 0.2, x1 + 0.2, x1 + 2.6, y, up, WOOD, fill=y - 0.3)
    b.box([x1 + 1.4, up - 0.15, z0 + 1.4], [2.6, 0.3, 3.2], WOOD)
    for k in range(8):
        b.box([x0 + 3.0, up + 1.1, z0 + 2.4 + k * 0.85], [0.2, 1.4, 0.2], (RED, RED, BLUE, "#e8c84a")[k % 4],
              material="metal")
    wall_sign(b, x0 - 0.36, up - 1.0, (z0 + z1) / 2.0, 8.0, 1.1, sign_decal("GLENMORROW", CREAM, INK, 8.0 / 1.1),
              "x-", CREAM)
    _keep(rect(x0 - 3.0, x1 + 4.0, z0 - 7.0, z1 + 2.0))
    # the semaphores: one on each line before the junction, one before the glen
    for path in LANES:
        cross = rails.length(path) * 0.43
        for d in (cross - 34.0, rails.length(path) * 0.75):
            x, z, yaw = rails.beside(path, d, 5.6)
            RIGS["semaphores"].append((x, land.height(x, z), z, yaw))


def _games(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The Highland games on the field above the village: the dancing
    stage with its piper, the caber, the hammer, a tug of war, the teas
    tent, the banner over the gate, benches round the edge."""
    sx0, sx1, sz0, sz1 = STAGE
    sy = PADS["stage"]
    top = sy + 1.2
    b.box([(sx0 + sx1) / 2.0, (sy + top) / 2.0, (sz0 + sz1) / 2.0], [sx1 - sx0, top - sy, sz1 - sz0], "#8a6a4a")
    b.box([(sx0 + sx1) / 2.0, top + 0.03, (sz0 + sz1) / 2.0], [sx1 - sx0 - 0.6, 0.06, sz1 - sz0 - 0.6], "#a8845a",
          collide=False)
    flight(b, "x", sx0 - 2.6, sx0, -2.0, 2.0, sy, top, WOOD, fill=sy - 0.3)
    for z in (sz0 + 0.3, sz1 - 0.3):
        for x in (sx0 + 0.3, sx1 - 0.3):
            b.box([x, top + 3.0, z], [0.4, 6.0, 0.4], CREAM)
    for k in range(4):
        b.box([(sx0 + sx1) / 2.0, top + 6.2 + k * 0.01, sz0 + 2.42 + k * 4.85], [sx1 - sx0 + 0.6, 0.4, 4.84],
              (RED, CREAM)[k % 2])
    RIGS["dancers"] = ((sx0 + sx1) / 2.0, top + 0.06, (sz0 + sz1) / 2.0)
    RIGS["piper"] = (sx1 - 2.0, top + 0.06, sz1 - 2.6)
    # the teas tent
    mx0, mx1, mz0, mz1 = MARQUEE
    my = PADS["marquee"]
    for x in (mx0 + 0.3, (mx0 + mx1) / 2.0, mx1 - 0.3):
        for z in (mz0 + 0.3, mz1 - 0.3):
            b.box([x, my + 2.6, z], [0.4, 5.2, 0.4], CREAM)
    for k in range(4):
        w = (mz1 - mz0 + 1.6) * (1.0 - k * 0.22)
        b.box([(mx0 + mx1) / 2.0, my + 5.4 + k * 0.7, (mz0 + mz1) / 2.0], [mx1 - mx0 + 1.0, 0.7, w],
              (CREAM, "#2a5a3a")[k % 2])
    for k in range(3):
        x = mx0 + 3.0 + k * 6.6
        b.box([x, my + 1.0, (mz0 + mz1) / 2.0], [4.4, 0.24, 2.0], "#f2f2ee")
        b.box([x, my + 0.44, (mz0 + mz1) / 2.0], [0.4, 0.88, 0.4], WOOD_DARK)
        for j in range(3):
            b.cyl([x - 1.4 + j * 1.4, my + 1.27, (mz0 + mz1) / 2.0 + 0.3], [0.5, 0.3, 0.5],
                  ("#f2f2f2", "#d8a86a", "#e8c84a")[j])
    wall_sign(b, (mx0 + mx1) / 2.0, my + 5.4, mz1 + 0.8 + 0.35, 6.0, 1.0, sign_decal("TEAS", CREAM, "#2a5a3a", 6.0),
              "z+", CREAM)
    # the gate: a banner on two poles
    for z in (-7.0, 7.0):
        b.box([86.5, land.height(86.5, z) + 4.5, z], [0.5, 9.0, 0.5], WOOD_DARK)
    gy = max(land.height(86.5, -7.0), land.height(86.5, 7.0))
    b.box([86.5, gy + 7.8, 0.0], [13.6, 1.8, 0.4], CREAM, decal=sign_decal("GLENMORROW GAMES", CREAM, RED, 13.6 / 1.8),
          r=[0.0, -math.pi / 2.0, 0.0])
    # benches and bales round the edge, flags on poles
    for k in range(6):
        x = 96.0 + k * 11.0
        for z in (-40.0, 40.0):
            if MARQUEE[0] - 3.0 < x < MARQUEE[1] + 3.0 and z < 0:
                continue
            _bench(b, x, z, land.height(x, z), "x")
    for k, (x, z) in enumerate(((96.0, -10.0), (126.0, -36.0), (160.0, 20.0), (132.0, 40.5))):
        y = land.height(x, z)
        b.cyl([x, y + 5.0, z], [0.3, 10.0, 0.3], CREAM)
        RIGS["flags"].append((x, y + 9.0, z, [TARTAN[k % 4], CREAM]))
    RIGS["caber"] = (108.0, PADS["caber"], 22.0)
    RIGS["hammer"] = (124.0, land.height(124.0, -18.0), -18.0)
    RIGS["tug"] = (136.0, land.height(136.0, 30.0), 30.0)
    _keep(rect(STAGE[0] - 4.0, STAGE[1] + 2.0, STAGE[2] - 2.0, STAGE[3] + 2.0))
    _keep(rect(MARQUEE[0] - 2.0, MARQUEE[1] + 2.0, MARQUEE[2] - 2.0, MARQUEE[3] + 3.0))
    _keep(rect(100.0, 146.0, 12.0, 36.0))
    _keep(rect(116.0, 132.0, -26.0, -10.0))


def _distillery(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The distillery on the glen floor by the river: the still house with
    its copper stills behind tall windows, the maltings with two pagoda
    kilns, the black bonded warehouses, the stack, the water wheel on its
    lade, casks everywhere, and a footbridge over the river to it."""
    y = PADS["distillery"]
    x0, x1, z0, z1 = STILLS
    big = [(z0 + 1.4, z0 + 6.4, y + 2.0, y + 8.0), (z0 + 8.6, z0 + 13.6, y + 2.0, y + 8.0),
           (z0 + 15.8, z1 - 1.4, y + 2.0, y + 8.0)]
    building(b, STILLS, y, 10.0, HARL, roof_colour=SLATE, floor_colour="#7a6a5a",
             doors={"z+": [(x0 + 4.0, x0 + 8.0, y + 6.0)]}, windows={"x-": big}, glass=True, lights=WARM)
    threshold(b, STILLS, "z+", (x0 + 4.0, x0 + 8.0), y0=y)
    gable(b, STILLS, y + 11.2, SLATE, "x", 3, 1.3, 0.8)
    for k, (sx, sz) in enumerate(((x0 + 5.0, z0 + 5.0), (x0 + 5.0, z0 + 12.6), (x0 + 12.4, z0 + 5.0),
                                  (x0 + 12.4, z0 + 12.6))):
        s = 1.0 if k < 2 else 0.84
        b.cyl([sx, y + 0.9, sz], [3.2 * s, 1.6, 3.2 * s], "#5a4a3a")
        b.sphere([sx, y + 3.4 * s + 0.6, sz], [4.2 * s, 4.0 * s, 4.2 * s], COPPER, material="metal")
        b.cone([sx, y + 6.6 * s + 0.6, sz], [2.0 * s, 2.6 * s, 2.0 * s], COPPER, material="metal")
        b.cyl([sx, y + 8.4 * s + 0.6, sz], [0.8 * s, 1.4, 0.8 * s], COPPER, material="metal")
    RIGS["stills"] = (x0 + 8.0, y, z0 + 8.8)
    # the maltings and its kilns
    mx0, mx1, mz0, mz1 = MALTINGS
    building(b, MALTINGS, y, 7.0, HARL, roof_colour=SLATE, floor_colour="#7a6a5a",
             doors={"x-": [(mz0 + 7.0, mz0 + 11.0, y + 5.0)]}, windows={"z+": [(mx0 + 2.0, mx0 + 5.0, y + 2.2, y + 4.8),
                                                                           (mx1 - 5.0, mx1 - 2.0, y + 2.2, y + 4.8)]},
             glass=True, lights=WARM)
    threshold(b, MALTINGS, "x-", (mz0 + 7.0, mz0 + 11.0), y0=y)
    ry = y + 8.2
    for kx in (mx0 + 6.2, mx1 - 6.2):
        kz = (mz0 + mz1) / 2.0
        b.box([kx, ry + 3.0, kz], [7.0, 6.0, 7.0], HARL)
        b.box([kx, ry + 6.25, kz], [9.4, 0.5, 9.4], SLATE)
        b.box([kx, ry + 7.3, kz], [4.6, 1.6, 4.6], "#3a3a3e")
        b.box([kx, ry + 8.35, kz], [7.0, 0.5, 7.0], SLATE)
        b.box([kx, ry + 9.2, kz], [2.6, 1.2, 2.6], "#3a3a3e")
        b.box([kx, ry + 10.05, kz], [4.0, 0.5, 4.0], SLATE)
        b.cone([kx, ry + 11.0, kz], [1.2, 1.4, 1.2], "#2a2a2e")
        RIGS["smoke"].append((kx, ry + 9.2, kz, 0.6, 11.0))
    slab(b, rect(mx0 - 0.4, mx1 + 0.4, mz0 - 0.4, mz1 + 0.4), ry + 0.2, 0.4, SLATE)
    # the warehouses, black, with the name on the end facing the river
    for k, (wx0, wx1, wz0, wz1) in enumerate(WAREHOUSES):
        building(b, (wx0, wx1, wz0, wz1), y, 6.0, TAR, roof_colour=SLATE, floor_colour="#4a3a2a",
                 doors={"x-": [(wz0 + 4.0, wz1 - 4.0, y + 4.6)]}, windows={}, glass=False)
        threshold(b, (wx0, wx1, wz0, wz1), "x-", (wz0 + 4.0, wz1 - 4.0), y0=y)
        gable(b, (wx0, wx1, wz0, wz1), y + 7.2, SLATE, "x", 2, 1.1, 0.6)
    wall_sign(b, (WAREHOUSES[0][0] + WAREHOUSES[0][1]) / 2.0, y + 4.0, WAREHOUSES[0][2] - 0.36, 30.0, 2.4,
              sign_decal("GLENMORROW DISTILLERY", TAR, "#f2f0ea", 30.0 / 2.4), "z-", TAR)
    # the stack
    cx, cz = STACK
    b.box([cx, y + 12.0, cz], [4.0, 24.0, 4.0], "#8a5a4a")
    b.box([cx, y + 24.4, cz], [4.6, 0.8, 4.6], "#6a4a3a")
    RIGS["smoke"].append((cx, y + 25.0, cz, 1.0, 22.0))
    # casks: rows standing, and piles lying on their sides
    for k in range(7):
        b.cyl([282.0 + (k % 4) * 1.9, y + 1.0, 10.5 + (k // 4) * 1.9], [1.7, 2.0, 1.7], "#7a5032")
    for row in range(3):
        for k in range(5 - row):
            x = 262.0 + k * 1.8 + row * 0.9
            b.cyl([x, y + 0.85 + row * 1.5, 11.0], [1.7, 2.2, 1.7], ("#7a5032", "#6a4428")[k % 2], collide=False,
                  r=[math.pi / 2.0, 0.0, 0.0])
    b.box([264.6, y + 0.7, 11.0], [9.4, 1.4, 2.0], "#5a3a22")
    # the yard wall and the arch over its gate
    for z_a, z_b in ((-46.4, -5.0), (5.0, 46.4)):
        b.box([256.6, y + 0.8, (z_a + z_b) / 2.0], [0.8, 1.6, z_b - z_a], STONE)
    for z in (-5.0, 5.0):
        b.box([256.6, y + 3.0, z], [1.2, 6.0, 1.2], STONE)
    b.box([256.6, y + 6.6, 0.0], [11.2, 1.6, 0.8], TAR, decal=sign_decal("GLENMORROW", TAR, GOLD, 11.2 / 1.6),
          r=[0.0, -math.pi / 2.0, 0.0])
    # the lade and its wheel, and the footbridge over the river
    wx, wz = WHEEL
    b.box([wx + 2.0, y + 2.2, wz], [1.0, 4.4, 9.0], STONE)
    RIGS["wheel"] = (wx, y + 1.6, wz)
    bed = float(round(_floor(0.0) - 1.2))
    bank = float(round(_floor(0.0)))
    for x_a, x_b, top in ((239.0, 243.6, bank + 0.7), (243.6, 256.4, bank + 1.4), (256.4, 261.0, bank + 0.7)):
        b.box([(x_a + x_b) / 2.0, (bed + top) / 2.0 if x_a == 243.6 else (bank + top) / 2.0 - 0.15, 0.0],
              [x_b - x_a, top - bed if x_a == 243.6 else top - bank + 0.3, 3.4], STONE)
    for side in (-1.0, 1.0):
        b.box([GLEN_X, bank + 2.0, side * 1.5], [12.8, 1.2, 0.4], STONE_DARK)
    RIGS["folk"] += [(279.8, y, 11.6, "cooper", 0.0), (240.0, land.height(240.0, 40.0), 40.0, "angler", math.pi / 2.0)]
    _keep(DISTILLERY)


def _fank(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The fank on the west bank of the river: dry-stone pens, sheep, the
    shepherd and his dog."""
    y = PADS["fank"]
    x0, x1, z0, z1 = FANK
    for z in (z0, z1):
        b.box([(x0 + x1) / 2.0, y + 0.6, z], [x1 - x0, 1.2, 0.9], STONE)
    for x in (x0, x1):
        b.box([x, y + 0.6, (z0 + z1) / 2.0], [0.9, 1.2, z1 - z0 - 0.9], STONE)
    b.box([(x0 + x1) / 2.0, y + 0.6, (z0 + z1) / 2.0 - 2.0], [0.9, 1.2, z1 - z0 - 6.0], STONE)
    RIGS["sheep"].append(((x0 + x1) / 2.0 - 4.0, y, (z0 + z1) / 2.0, 6, 5.0))
    RIGS["collie"] = (x1 + 8.0, land.height(x1 + 8.0, z0 - 6.0), z0 - 6.0)
    _keep(rect(x0 - 2.0, x1 + 2.0, z0 - 2.0, z1 + 2.0))


def _crenels(b: ArenaArea, x0: float, x1: float, z0: float, z1: float, y: float, colour: str = STONE) -> None:
    """Merlons along the outer edge of a wall top, a gap between each."""
    along_x = (x1 - x0) >= (z1 - z0)
    lo, hi = (x0, x1) if along_x else (z0, z1)
    n = max(1, int((hi - lo) / 2.0))
    for k in range(n):
        u = lo + (k + 0.5) * (hi - lo) / n
        if along_x:
            b.box([u, y + 0.5, (z0 + z1) / 2.0], [1.0, 1.0, z1 - z0], colour)
        else:
            b.box([(x0 + x1) / 2.0, y + 0.5, u], [x1 - x0, 1.0, 1.0], colour)


def _castle(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The castle on its island in the loch, joined to the shore by a stone
    bridge of three arches: the curtain wall with a walk round its top, the
    gatehouse, the keep, a round tower, a cannon looking down the loch."""
    top = 2.2
    ix0, ix1, iz0, iz1 = ISLAND
    b.box([(ix0 + ix1) / 2.0, (FLOOR_Y + top) / 2.0, (iz0 + iz1) / 2.0], [ix1 - ix0 - 4.0, top - FLOOR_Y, iz1 - iz0 - 4.0],
          ROCK_DARK)
    for (x0, x1, z0, z1, h) in ((ix0, ix0 + 9.0, iz0 + 5.0, iz0 + 15.0, 1.4), (ix1 - 7.0, ix1, iz0 + 19.0, iz1 - 2.6, 2.8),
                                (ix0 + 9.0, ix1 - 11.0, iz1 - 3.0, iz1, 1.6), (ix0 + 1.0, ix0 + 8.0, iz1 - 12.0, iz1 - 1.0, 3.2),
                                (ix1 - 12.0, ix1 - 1.0, iz0, iz0 + 4.0, 1.2)):
        b.box([(x0 + x1) / 2.0, (FLOOR_Y + h) / 2.0, (z0 + z1) / 2.0], [x1 - x0, h - FLOOR_Y, z1 - z0], ROCK)
    # the curtain wall, its gate in the north side, the walk on top
    cx0, cx1, cz0, cz1 = -133.4, -106.6, 213.4, 238.6
    t, wh = 2.2, 7.0
    wy = top + wh
    gate = (-123.0, -117.0)
    for (x0, x1, z0, z1) in ((cx0, gate[0], cz0, cz0 + t), (gate[1], cx1, cz0, cz0 + t), (cx0, cx1, cz1 - t, cz1),
                             (cx0, cx0 + t, cz0 + t, cz1 - t), (cx1 - t, cx1, cz0 + t, cz1 - t)):
        b.box([(x0 + x1) / 2.0, (top + wy) / 2.0, (z0 + z1) / 2.0], [x1 - x0, wh, z1 - z0], STONE)
    _crenels(b, cx0, gate[0] - 2.5, cz0, cz0 + 0.8, wy)
    _crenels(b, gate[1] + 2.5, cx1, cz0, cz0 + 0.8, wy)
    _crenels(b, cx0, cx1, cz1 - 0.8, cz1, wy)
    _crenels(b, cx0, cx0 + 0.8, cz0 + 0.8, cz1 - 0.8, wy)
    _crenels(b, cx1 - 0.8, cx1, cz0 + 0.8, cz1 - 0.8, wy)
    # the gatehouse's two towers and the lintel over the gate
    for x0, x1 in ((gate[0] - 2.7, gate[0] + 0.2), (gate[1] - 0.2, gate[1] + 2.7)):
        b.box([(x0 + x1) / 2.0, (top + wy + 3.0) / 2.0, cz0 + 0.6], [x1 - x0, wh + 3.0, t + 1.2], STONE_DARK)
        for mx in (x0 + 0.6, x1 - 0.6):
            b.box([mx, wy + 3.5, cz0 - 0.7], [1.0, 1.0, 1.0], STONE_DARK)
    b.box([(gate[0] + gate[1]) / 2.0, wy + 1.4, cz0 + 0.6], [gate[1] - gate[0], 2.8, t + 0.8], STONE_DARK)
    # up onto the walk, inside the west wall
    flight(b, "z", cz1 - t - 4.0, cz0 + t + 1.0, cx0 + t, cx0 + t + 2.4, top, wy, STONE_DARK, fill=top - 0.3)
    # the keep
    kx0, kx1, kz0, kz1 = -126.7, -112.3, 224.3, 235.7
    kt = top + 16.0
    b.box([(kx0 + kx1) / 2.0, (top + kt) / 2.0, (kz0 + kz1) / 2.0], [kx1 - kx0, kt - top, kz1 - kz0], STONE)
    _crenels(b, kx0 - 0.3, kx1 + 0.3, kz0 - 0.3, kz0 + 0.5, kt, STONE_DARK)
    _crenels(b, kx0 - 0.3, kx1 + 0.3, kz1 - 0.5, kz1 + 0.3, kt, STONE_DARK)
    _crenels(b, kx0 - 0.3, kx0 + 0.5, kz0 + 0.5, kz1 - 0.5, kt, STONE_DARK)
    _crenels(b, kx1 - 0.5, kx1 + 0.3, kz0 + 0.5, kz1 - 0.5, kt, STONE_DARK)
    for k in range(3):
        for (fx, fz, yaw) in (((kx0 + kx1) / 2.0 - 4.0 + k * 4.0, kz0, math.pi),
                              (kx0, (kz0 + kz1) / 2.0 - 3.0 + k * 3.0, -math.pi / 2.0)):
            ox, oz = math.sin(yaw) * 0.04, math.cos(yaw) * 0.04
            b.box([fx + ox, top + 9.0 + (k % 2) * 3.0, fz + oz], [1.2, 2.2, 0.08], "#1e1e24", collide=False,
                  r=[0.0, yaw, 0.0])
    b.box([(kx0 + kx1) / 2.0, top + 2.0, kz0 - 0.04], [2.4, 4.0, 0.08], "#3a2a1a", collide=False)
    # the round tower at the far corner, and the cannon on the walk
    b.cyl([cx1 - 0.6, top + 6.5, cz1 - 0.6], [7.0, 13.0, 7.0], STONE_DARK)
    for k in range(8):
        a = k * math.tau / 8.0
        b.box([cx1 - 0.6 + math.cos(a) * 2.9, top + 13.5, cz1 - 0.6 + math.sin(a) * 2.9], [1.0, 1.0, 1.0], STONE_DARK)
    b.cyl([cx1 - 1.2, wy + 0.9, cz0 + 8.0], [0.9, 2.8, 0.9], "#2a2a2e", collide=False, r=[0.0, 0.0, math.pi / 2.0])
    b.box([cx1 - 1.8, wy + 0.4, cz0 + 8.0], [1.4, 0.8, 1.4], WOOD_DARK)
    RIGS["flags"].append(((kx0 + kx1) / 2.0, kt + 6.0, (kz0 + kz1) / 2.0, ["#e8c42a", "#c8202a"]))
    b.cyl([(kx0 + kx1) / 2.0, kt + 3.5, (kz0 + kz1) / 2.0], [0.3, 7.0, 0.3], CREAM)
    RIGS["lone_piper"] = (cx0 + 1.1, wy, cz0 + 9.0)
    # the bridge to the shore
    bx0, bx1 = -123.4, -116.6
    bz0, bz1 = 191.6, cz0 + 0.2
    deck = 2.4
    slab(b, rect(bx0, bx1, bz0, bz1), deck, 1.2, STONE)
    for z in (198.0, 204.0, 210.0):
        b.box([(bx0 + bx1) / 2.0, (FLOOR_Y + deck - 1.2) / 2.0, z], [bx1 - bx0 - 0.4, deck - 1.2 - FLOOR_Y, 2.0], STONE_DARK)
    for x in (bx0 + 0.4, bx1 - 0.4):
        b.box([x, deck + 0.5, (bz0 + bz1) / 2.0], [0.6, 1.0, bz1 - bz0 - 0.4], STONE)
    _keep(rect(ix0 - 2.0, ix1 + 2.0, bz0 - 2.0, iz1 + 2.0))


def _monument(b: ArenaArea, land: Land) -> None:
    """The monument at the head of the loch, where the glen meets the
    water: a round tower on a plinth with a Highlander in his plaid on
    the top, looking down the loch."""
    x, z = MONUMENT
    y = PADS["monument"]
    b.box([x, y + 1.0, z], [7.0, 2.0, 7.0], STONE)
    b.box([x, y + 2.3, z], [5.6, 0.6, 5.6], STONE_DARK)
    b.cyl([x, y + 2.6 + 8.0, z], [4.6, 16.0, 4.6], "#b8b0a0")
    top = y + 18.6
    b.cyl([x, top + 0.5, z], [5.8, 1.0, 5.8], "#a8a090")
    sy = top + 1.0
    for dx in (-0.35, 0.35):
        b.box([x + dx, sy + 0.7, z], [0.5, 1.4, 0.6], "#e8dcc8")
    b.box([x, sy + 1.9, z], [1.4, 1.0, 0.9], RED)
    b.box([x, sy + 3.0, z], [1.3, 1.4, 0.8], "#2a5a3a")
    b.box([x, sy + 4.0, z], [0.8, 0.7, 0.7], "#e8c8a8")
    b.box([x, sy + 4.5, z], [1.0, 0.3, 1.0], "#2a3a6a")
    b.box([x + 0.95, sy + 3.6, z], [0.4, 1.6, 0.4], "#2a5a3a")
    b.box([x, y + 1.2, z + 3.54], [3.0, 1.2, 0.08], "#3a3a32", collide=False)
    _keep(rect(x - 6.0, x + 6.0, z - 6.0, z + 6.0))


def _pier(b: ArenaArea, land: Land) -> None:
    """The steamer pier at the mouth of the glen: a timber deck on piles out
    into the loch, the ticket hut at its end, a lamp."""
    x0, x1, z0, z1 = PIER
    deck = 2.6
    slab(b, PIER, deck, 0.5, "#7a5a3a")
    z = max(z0 + 2.0, _shore(x0) + 2.4, _shore(x1) + 2.4)
    while z < z1:
        for x in (x0 + 0.4, x1 - 0.4):
            b.cyl([x, (FLOOR_Y + deck - 0.5) / 2.0, z], [0.7, deck - 0.5 - FLOOR_Y, 0.7], "#4a3a2a")
        z += 5.0
    for x in (x0 + 0.2, x1 - 0.2):
        b.box([x, deck + 0.6, (z0 + z1) / 2.0], [0.24, 0.24, z1 - z0], WOOD_DARK)
        for k in range(8):
            b.box([x, deck + 0.3, z0 + 2.0 + k * 4.0], [0.24, 0.6, 0.24], WOOD_DARK)
    hx, hz = (x0 + x1) / 2.0, z1 - 3.6
    b.box([hx, deck + 1.8, hz], [4.4, 3.6, 4.4], "#2a5a7a")
    b.box([hx, deck + 3.8, hz], [5.2, 0.4, 5.2], SLATE)
    wall_sign(b, hx, deck + 2.6, hz - 2.2 - 0.36, 4.2, 1.0, sign_decal("STEAMER", CREAM, "#2a5a7a", 4.2), "z-", CREAM)
    lantern(b, x1 - 0.6, deck, z0 + 14.0, WARM, post=4.6)
    RIGS["boats"] += [(x0 - 3.4, WATER_TOP, z0 + 16.0, 0.4)]
    _keep(rect(x0 - 2.0, x1 + 2.0, z0 - 4.0, z1 + 2.0))


def _croft(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The croft above the loch: a low cottage with a red tin roof, its byre,
    the peat stack by the door, the lazybeds below."""
    y = PADS["croft"]
    _cottage(b, CROFT, y, "z-", roof="#8a3a2a", h=5.6, door="#2a6a3a")
    x0, x1, z0, z1 = CROFT
    b.box([x1 + 4.6, y + 2.2, (z0 + z1) / 2.0], [7.4, 4.4, 9.4], "#8a8478")
    b.box([x1 + 4.6, y + 4.6, (z0 + z1) / 2.0], [8.2, 0.4, 10.2], "#6a6e72")
    b.box([x1 + 0.86, y + 1.6, (z0 + z1) / 2.0], [0.08, 3.2, 2.4], "#4a3a2a", collide=False)
    for k in range(4):
        w = 4.6 - k * 1.0
        b.box([x0 - 3.4, y + 0.5 + k * 0.9, z0 + 4.0], [w, 0.9, 2.8 - k * 0.3], ("#4a3426", "#3e2c20")[k % 2])
    for z in (152.5, 157.5, 162.5, 167.5):
        x = math.floor(x0 / 5.0) * 5.0 + 7.5
        while x < x1 - 2.5:
            h = land.height(x, z)
            b.box([x, h + 0.2, z], [4.6, 0.4, 1.2], "#4a7a2e", collide=False)
            x += 5.0
    RIGS["folk"].append((x0 - 8.0, land.height(x0 - 8.0, z0 + 12.0), z0 + 12.0, "crofter", 0.6))
    _keep(rect(x0 - 8.0, x1 + 10.0, z0 - 6.0, z1 + 4.0))


def _coo_park(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The coo park between the two lines: a dyke round it, a hay feeder, a
    trough, a board at the gate -- and the herd, the shaggy ginger
    Highland coos that keep wandering onto the railway."""
    x0, x1, z0, z1 = COO_PARK
    _dyke(b, land, "x", z0 + 0.5, x0, x1)
    _dyke(b, land, "x", z1 - 0.5, x0, x1)
    _dyke(b, land, "z", x0 - 0.5, z0 + 1.2, z1 - 1.2)
    _dyke(b, land, "z", x1 - 0.5, z0 + 1.2, -7.5)
    _dyke(b, land, "z", x1 - 0.5, 7.5, z1 - 1.2)
    cx, cz = (x0 + x1) / 2.0, 0.0
    hy = land.height(cx, cz)
    b.cyl([cx, hy + 0.9, cz], [3.6, 1.8, 3.6], "#c8a84a")
    b.cyl([cx, hy + 1.85, cz], [4.2, 0.3, 4.2], "#3a3a3e", material="metal")
    ty = land.height(cx + 18.0, cz + 10.0)
    b.box([cx + 18.0, ty + 0.5, cz + 10.0], [5.0, 1.0, 1.6], "#5a5a60", material="metal")
    gy = land.height(x1 + 1.5, 10.5)
    b.box([x1 + 1.5, gy + 1.6, 10.5], [0.3, 3.2, 0.3], WOOD_DARK)
    b.box([x1 + 1.5, gy + 3.0, 10.5], [3.6, 1.6, 0.4], CREAM, decal=sign_decal("HIELAN COOS", CREAM, "#8a3a1a", 3.6 / 1.6),
          r=[0.0, math.pi / 2.0, 0.0])
    anchors, ys = [], []
    for k in range(7):
        a = k * math.tau / 7.0
        ax, az = cx + math.cos(a) * 22.0, cz + math.sin(a) * 26.0
        anchors.append([round(ax, 2), round(az, 2)])
        ys.append(round(land.height(ax, az), 2))
    RIGS["herd"] = (cx, hy, cz, anchors, ys, [x0 + 4.0, x1 - 4.0, z0 + 4.0, z1 - 4.0])
    _keep(rect(x0 - 2.0, x1 + 2.0, z0 - 2.0, z1 + 2.0))


def _dyke(b: ArenaArea, land: Land, along: str, at: float, lo: float, hi: float, skip=None) -> None:
    """A dry-stone dyke along a line of land cells' middles, a piece from
    one cell's middle to the next, each piece as high as the ground under
    it and a hand over a metre above."""
    lo, hi = min(lo, hi), max(lo, hi)
    u = math.floor((lo - 2.5) / 5.0) * 5.0 + 2.5
    while u < hi:
        u1 = u + 5.0
        if u1 > lo:
            a, c = max(u, lo), min(u1, hi)
            pts = [(a + 0.3, at), (c - 0.3, at)] if along == "x" else [(at, a + 0.3), (at, c - 0.3)]
            hs = [land.height(px, pz) for px, pz in pts]
            mx, mz = ((a + c) / 2.0, at) if along == "x" else (at, (a + c) / 2.0)
            if c - a > 0.8 and not (skip and skip(mx, mz)) and min(hs) > 0.5:
                bot, top = min(hs) - 0.3, max(hs) + 1.1
                size = [c - a, top - bot, 1.1] if along == "x" else [1.1, top - bot, c - a]
                b.box([mx, (bot + top) / 2.0, mz], size, ("#8a857a", "#7e796e", "#96907f")[int(abs(u) / 5.0) % 3])
        u = u1


TOWNSHIP = (rect(-55.3, -42.7, -133.7, -125.3), rect(-30.3, -17.7, -145.7, -137.3), rect(-71.3, -58.7, -157.7, -149.3))


def _township(b: ArenaArea, land: Land) -> None:
    """A township emptied long ago: three cottages' walls standing
    roofless in the heather, their gables up, a rowan by one door."""
    for k, (x0, x1, z0, z1) in enumerate(TOWNSHIP):
        y = PADS["ruin%d" % k]
        t = 1.0
        hs = (2.4, 1.6, 3.0, 1.2)
        walls = ((x0, x1, z0, z0 + t), (x0, x1, z1 - t, z1), (x0, x0 + t, z0 + t, z1 - t), (x1 - t, x1, z0 + t, z1 - t))
        for j, (a0, a1, c0, c1) in enumerate(walls):
            h = hs[(j + k) % 4]
            if j == 0:
                mid = (a0 + a1) / 2.0
                for p0, p1 in ((a0, mid - 1.3), (mid + 1.3, a1)):
                    b.box([(p0 + p1) / 2.0, y + h / 2.0 - 0.3, (c0 + c1) / 2.0], [p1 - p0, h + 0.3, c1 - c0], "#8a857a")
                continue
            b.box([(a0 + a1) / 2.0, y + h / 2.0 - 0.3, (c0 + c1) / 2.0], [a1 - a0, h + 0.3, c1 - c0], "#8a857a")
        # the gables, in steps
        for gx in (x0 + t / 2.0, x1 - t / 2.0):
            for step in range(3):
                w = (z1 - z0 - 2.0 * t) * (1.0 - step * 0.3)
                b.box([gx, y + 3.4 + step * 0.9 + 0.45, (z0 + z1) / 2.0], [t, 0.9, w], "#7e796e")
            b.box([gx, y + 1.85 - 0.3 + 0.0, (z0 + z1) / 2.0], [t, 3.7 + 0.3, z1 - z0 - 2.0 * t], "#8a857a")
        _keep(rect(x0 - 2.0, x1 + 2.0, z0 - 2.0, z1 + 2.0))
    x0, x1, z0, z1 = TOWNSHIP[0]
    _birch(b, x1 + 2.6, z0 - 2.6, PADS["ruin0"] - 0.2, 0.9, rowan=True)


def _bothy(b: ArenaArea, land: Land) -> None:
    """The bothy in the pinewood: a stone hut anyone may use, a fire lit in
    it (the chimney smokes), a woodpile, a bench outside."""
    y = PADS["bothy"]
    _cottage(b, BOTHY, y, "z+", colour="#8a8478", roof="#6a6e72", h=5.0, door="#4a3a2a")
    x0, x1, z0, z1 = BOTHY
    for k in range(3):
        b.cyl([x1 + 1.6, y + 0.45 + k * 0.85, z0 + 2.0 + (k % 2) * 0.4], [0.9, 3.0, 0.9], "#8a6a4a", collide=False,
              r=[math.pi / 2.0, 0.0, 0.0])
    b.box([x1 + 1.6, y + 0.6, z0 + 2.2], [1.6, 1.2, 3.2], "#6a4a2a")
    _bench(b, (x0 + x1) / 2.0 + 4.0, z1 + 3.0, y, "x")


def _stones(b: ArenaArea, land: Land) -> None:
    """The stone circle on its knoll above the glen: a ring of tall grey
    stones, one lying flat between two, and a low one in the middle.
    (Stand by the middle stone a while.)"""
    cx, cz = STONES
    y = PADS["stones"]
    rng = random.Random(5)
    for k in range(11):
        a = k * math.tau / 11.0 + 0.2
        if k == 7:
            continue
        w, h, t = rng.uniform(1.4, 2.2), rng.uniform(3.2, 6.4), rng.uniform(0.9, 1.3)
        sx, sz = cx + math.cos(a) * 11.0, cz + math.sin(a) * 11.0
        tangent_x = abs(math.sin(a)) > abs(math.cos(a))
        size = [w, h, t] if tangent_x else [t, h, w]
        b.box([sx, y + h / 2.0 - 0.3, sz], size, ("#8a8a86", "#7a7a76", "#9a968e")[k % 3])
    a = 7 * math.tau / 11.0 + 0.2
    b.box([cx + math.cos(a) * 11.0, y + 0.8, cz + math.sin(a) * 11.0], [4.6, 1.6, 1.6], "#7a7a76")
    b.box([cx, y + 0.7, cz], [1.2, 1.4, 1.0], "#6a6a66")
    _keep(rect(cx - 14.0, cx + 14.0, cz - 14.0, cz + 14.0))


def _lodge(b: ArenaArea, land: Land) -> None:
    """The shooting lodge on the moor: harled, two storeys, a round turret
    with a pointed roof at the corner, antlers over the door."""
    y = PADS["lodge"]
    _cottage(b, LODGE, y, "z+", h=11.0, upstairs=True, door="#2a3a2a", porch=True)
    x0, x1, z0, z1 = LODGE
    b.cyl([x0 - 1.4, y + 7.5, z1 + 1.4], [5.0, 15.0, 5.0], HARL)
    b.cone([x0 - 1.4, y + 17.5, z1 + 1.4], [5.8, 5.0, 5.8], SLATE)
    mid = (x0 + x1) / 2.0
    for sgn in (-1.0, 1.0):
        b.box([mid + sgn * 0.9, y + 5.4, z1 + 2.86], [1.6, 0.3, 0.3], "#d8ccb0", collide=False,
              r=[0.0, 0.0, sgn * 0.5])
    _keep(rect(x0 - 5.0, x1 + 2.0, z0 - 2.0, z1 + 7.0))


# ================================================================== walls
DYKES = (("x", 97.5, -392.0, -44.0), ("x", -97.5, -392.0, -44.0), ("z", -147.5, -80.0, 80.0),
         ("z", 72.5, -232.0, -180.0), ("z", 72.5, -165.0, -108.0), ("x", -172.5, -96.0, 178.0),
         ("x", 172.5, -104.0, -36.0), ("x", 172.5, 36.0, 186.0), ("z", -332.5, -95.0, 95.0),
         ("z", 352.5, -132.0, -40.0), ("z", 352.5, 40.0, 132.0))


def _walls(b: ArenaArea, land: Land) -> None:
    def skip(x: float, z: float) -> bool:
        return (_blocked(x, z) or not off_lines(LANES, x, z, 3.0, 11.0) or _in_glen(x, z, 2.0)
                or (abs(x) < 60.0 and abs(z) < 60.0))
    for along, at, lo, hi in DYKES:
        _dyke(b, land, along, at, lo, hi, skip)


# ================================================================== trees
def _pine(b: ArenaArea, x: float, z: float, y: float, s: float = 1.0) -> None:
    """A Scots pine: a tall bare trunk going red near the top, and its
    crown in flat dark clouds."""
    b.cyl([x, y + 4.5 * s, z], [1.0 * s, 9.0 * s, 1.0 * s], BARK)
    for dx, dy, dz, w, h in ((0.0, 9.6, 0.0, 6.0, 2.6), (1.5, 11.0, -0.8, 4.4, 2.2), (-1.2, 8.4, 1.2, 4.0, 2.0)):
        b.sphere([x + dx * s, y + dy * s, z + dz * s], [w * s, h * s, w * s], PINE if dx >= 0 else PINE_DARK,
                 collide=False)


def _birch(b: ArenaArea, x: float, z: float, y: float, s: float = 1.0, rowan: bool = False) -> None:
    b.cyl([x, y + 3.5 * s, z], [0.6 * s, 7.0 * s, 0.6 * s], "#9a948a" if rowan else BIRCH)
    leaf = "#5a8a3a" if rowan else "#8ab04a"
    b.sphere([x, y + 7.6 * s, z], [5.6 * s, 4.6 * s, 5.6 * s], leaf, collide=False)
    b.sphere([x + 1.0 * s, y + 9.2 * s, z - 0.6 * s], [3.8 * s, 3.2 * s, 3.8 * s], leaf, collide=False)
    b.sphere([x - 1.2 * s, y + 8.6 * s, z + 0.8 * s], [3.2 * s, 2.8 * s, 3.2 * s], "#6a9a3a" if not rowan else leaf,
             collide=False)
    if rowan:
        for k in range(4):
            a = k * 1.7
            b.sphere([x + math.cos(a) * 1.9 * s, y + 7.0 * s + (k % 2) * 0.8, z + math.sin(a) * 1.9 * s],
                     [0.7, 0.7, 0.7], "#d82a1a", collide=False)


def _woods(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The old pinewood on the slopes north-west, birches down the glen's
    sides and along the burn, a rowan or two by the houses."""
    def free(x: float, z: float, r: float = 4.0) -> bool:
        return (not _blocked_or_viaduct(x, z) and off_lines(LANES, x, z, r, 10.0) and z < _shore(x) - 6.0
                and not (abs(x) < 64.0 and abs(z) < 64.0) and abs(x) < HALF[0] - 6.0 and abs(z) < HALF[1] - 6.0)

    def pine(x: float, z: float) -> bool:
        if _in_glen(x, z, 4.0):
            return False
        _pine(b, x, z, land.height(x, z) - 0.2, rng.uniform(0.85, 1.25))
        return True

    def birch(x: float, z: float) -> bool:
        if not _in_glen(x, z) or abs(x - GLEN_X) < RIVER_HALF + 3.0:
            return False
        _birch(b, x, z, land.height(x, z) - 0.2, rng.uniform(0.8, 1.15), rowan=rng.random() < 0.15)
        return True
    scatter(rng, rect(-392.0, -110.0, -244.0, -112.0), 170, 6000, free, pine)
    scatter(rng, rect(-110.0, 190.0, -244.0, -150.0), 40, 2400, free, pine)
    scatter(rng, rect(300.0, 392.0, -132.0, -60.0), 10, 600, free, pine)
    scatter(rng, rect(-392.0, -220.0, 112.0, 186.0), 20, 1200, free, pine)
    scatter(rng, rect(170.0, 330.0, -236.0, 196.0), 64, 4000, free, birch)

    def rowan(x: float, z: float) -> bool:
        if _in_glen(x, z, 2.0):
            return False
        _birch(b, x, z, land.height(x, z) - 0.2, rng.uniform(0.8, 1.0), rowan=True)
        return True
    scatter(rng, rect(-120.0, 120.0, -130.0, 186.0), 12, 1200, free, rowan)


def _scatter(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """Boulders, gorse in flower, heather in clumps, over the open hill."""
    def free(x: float, z: float) -> bool:
        return (not _blocked(x, z) and off_lines(LANES, x, z, 3.0, 9.0) and z < _shore(x) - 5.0
                and not (abs(x) < 62.0 and abs(z) < 62.0) and abs(x) < HALF[0] - 4.0 and abs(z) < HALF[1] - 4.0
                and not (abs(x) < 36.0 and -100.0 < z < 200.0)
                and not (_in_glen(x, z) and abs(x - GLEN_X) < RIVER_HALF + 2.0))

    def boulder(x: float, z: float) -> bool:
        y = land.height(x, z)
        w, h, d = rng.uniform(1.6, 4.2), rng.uniform(1.0, 2.8), rng.uniform(1.6, 3.8)
        b.box([x, y + h / 2.0 - 0.3, z], [w, h, d], (ROCK, ROCK_DARK, "#8a8680")[rng.randrange(3)])
        if rng.random() < 0.4:
            b.box([x + w * 0.3, y + h - 0.3 + 0.35, z - d * 0.2], [w * 0.5, 0.7, d * 0.5], "#6a7a4a")
        return True

    def gorse(x: float, z: float) -> bool:
        if _in_glen(x, z) or z < -150.0:
            return False
        y = land.height(x, z)
        s = rng.uniform(0.8, 1.3)
        b.sphere([x, y + 0.7 * s, z], [2.6 * s, 1.8 * s, 2.6 * s], "#5a7a2a")
        b.sphere([x + 0.4 * s, y + 1.2 * s, z - 0.3 * s], [1.8 * s, 1.2 * s, 1.8 * s], GORSE)
        return True

    def heather(x: float, z: float) -> bool:
        y = land.height(x, z)
        if level_ok(x, z, y):
            b.cyl([x, y + 0.2, z], [rng.uniform(2.0, 3.4), 0.4, rng.uniform(2.0, 3.4)],
                  (HEATHER_LIGHT, HEATHER, "#b07aa8")[rng.randrange(3)], collide=False)
            return True
        return False

    def level_ok(x: float, z: float, y: float) -> bool:
        return all(abs(land.height(x + dx, z + dz) - y) < 1e-6 for dx in (-1.8, 1.8) for dz in (-1.8, 1.8))
    scatter(rng, rect(-392.0, 392.0, -244.0, 190.0), 80, 4000, free, boulder)
    scatter(rng, rect(-392.0, 300.0, -150.0, 190.0), 50, 3000, free, gorse)
    scatter(rng, rect(-392.0, 392.0, -244.0, 190.0), 140, 6000, free, heather)


# ==================================================================== edge
def _edge(b: ArenaArea, rng: random.Random) -> None:
    land = LAND["land"]
    rim(b, land.height, rng, [ROCK_DARK, ROCK, "#6a6a5a", HEATHER], cap="#6a7a4a", trees=PINE_DARK, rise=14.0,
        spread=18.0, step=22.0, keep=KEEP, sides=("z-", "x-", "x+"))
    backdrop(b, "hills", 56.0, rng, ["#6a6478", "#5e6a6a", "#74708a", "#586a5a"], sides=("z-",))
    backdrop(b, "hills", 34.0, rng, ["#5e6a5e", "#6a6878", "#56665a"], sides=("x-", "x+"))
    backdrop(b, "hills", 0.0, rng, ["#4a5a50", "#5a6a5e", "#3e4e46"], sides=("z+",))


# ==================================================================== rigs
def _rigs(b: ArenaArea, land: Land) -> None:
    wind = [0.8, 0.3]
    b.rig("rr_weather", 0.0, 0.0, 0.0, weather="mist", wind=wind)
    b.rig("hl_showers", 0.0, 0.0, 0.0, wind=wind)
    b.rig("hl_rainbow", GLEN_X + 60.0, 0.0, -10.0)
    for x, y, z, rate, h in RIGS["smoke"]:
        b.rig("rr_smoke", x, y, z, wind=wind, rate=rate, h=h, size=1.2, colour="#c8c4bc")
    x, y, z, top = RIGS["falls"]
    b.rig("hl_falls", x, y, z, top=top)
    b.rig("hl_river", GLEN_X, 0.0, 0.0, pts=RIGS["river"])
    x, y, z = RIGS["wheel"]
    b.rig("rr_waterwheel", x, y, z, r=3.6, yaw=math.pi / 2.0)
    b.rig("hl_stills", *RIGS["stills"])
    x, y, z = RIGS["piper"]
    b.rig("hl_piper", x, y, z, look="games", face=-math.pi / 2.0)
    x, y, z = RIGS["lone_piper"]
    b.rig("hl_piper", x, y, z, look="lone", face=math.pi)
    b.rig("hl_dancers", *RIGS["dancers"])
    b.rig("hl_caber", *RIGS["caber"])
    b.rig("hl_hammer", *RIGS["hammer"])
    b.rig("hl_tug", *RIGS["tug"])
    b.rig("hl_eagle", 60.0, 78.0, -170.0, r=70.0)
    b.rig("hl_eagle", 300.0, 66.0, 40.0, r=46.0)
    sx, sz = 46.0, -214.0
    b.rig("hl_stag", sx, land.height(sx, sz), sz, face=0.4)
    b.rig("hl_nessie", -62.0, WATER_TOP, 234.0)
    b.rig("hl_steamer", 0.0, WATER_TOP, 272.0, half=380.0)
    for hx, hz in ((-150.0, -196.0), (318.0, 74.0)):
        b.rig("hl_haggis", hx, land.height(hx, hz), hz, r=12.0,
              ys=[round(land.height(hx + math.cos(a) * 12.0, hz + math.sin(a) * 12.0), 2)
                  for a in [k * math.tau / 12.0 for k in range(12)]])
    b.rig("hl_phonebox", *RIGS["phone"])
    b.rig("hl_stones", STONES[0], PADS["stones"], STONES[1])
    cx, cy, cz, anchors, ys, area = RIGS["herd"]
    b.rig("hl_herd", cx, cy, cz, anchors=[[round(v, 2) for v in b.at(ax, 0.0, az)][::2] for ax, az in anchors],
          ys=ys, area=[area[0] + b.ox, area[1] + b.ox, area[2] + b.oz, area[3] + b.oz])
    flocks = [(360.0, -60.0, 6, 12.0), (-40.0, -200.0, 5, 12.0), (330.0, 96.0, 5, 10.0), (-115.0, 160.0, 5, 10.0),
              (60.0, -130.0, 6, 12.0)]
    for x, y, z, n, r in RIGS["sheep"] + [(fx, land.height(fx, fz), fz, fn, fr) for fx, fz, fn, fr in flocks]:
        b.rig("rr_sheep", x, y, z, n=n, r=r, ys=[round(land.height(x + math.cos(i * math.tau / n) * r * (0.4 + (i % 3) * 0.25),
                                                                   z + math.sin(i * math.tau / n) * r * (0.4 + (i % 3) * 0.25)), 2)
                                                for i in range(n)])
    x, y, z = RIGS["collie"]
    b.rig("hl_collie", x, y, z, fold=[round(v, 2) for v in b.at((FANK[0] + FANK[1]) / 2.0, PADS["fank"],
                                                                 (FANK[2] + FANK[3]) / 2.0)])
    for x, y, z, yaw in RIGS["semaphores"]:
        b.rig("hl_semaphore", x, y, z, face=yaw)
    x, y, z = RIGS["bell"]
    b.rig("hl_bell", x, y, z, clock=[round(v, 2) for v in b.at(*RIGS["clock"])])
    b.rig("rr_vane", *RIGS["vane"])
    for x, y, z, colours in RIGS["flags"]:
        b.rig("rr_flag", x, y, z, w=3.6, h=2.2, yaw=math.atan2(-wind[0], -wind[1]), colours=list(colours))
    b.rig("hl_boats", 0.0, WATER_TOP, 0.0, pts=[[round(v, 2) for v in b.at(x, y, z)] + [yaw]
                                                 for x, y, z, yaw in RIGS["boats"]])
    b.rig("hl_forge", *RIGS["forge"])
    b.rig("hl_pubsign", *RIGS["pubsign"])
    b.rig("hl_midges", -30.0, WATER_TOP, 196.0, half=300.0)
    for k in (1, 4, 7):
        area, facing = COTTAGES[k]
        cx = area[0] - 5.0 if facing == "x+" else area[1] + 5.0
        cz = (area[2] + area[3]) / 2.0
        b.rig("rr_clothesline", cx, PADS["cottage%d" % k] + 4.8, cz, w=8.0)
    folk = list(RIGS["folk"])
    # two villagers having a blether, a comfortable three apart and facing
    folk += [(-14.0, TOWN, -24.0, "villager", 2.03), (-11.3, TOWN, -25.3, "villager", -1.11),
             (PUB[0] - 3.0, PADS["pub"], PUB[2] + 2.0, "drinker", -math.pi / 2.0),
             (PUB[0] - 3.4, PADS["pub"], PUB[2] + 4.6, "drinker", -2.0),
             # sat right on the quay's edge, his feet over the water
             (2.6, 1.9 + 0.24, QUAY[3] - 0.55, "fisher", 0.0),
             (6.0, PADS["kirk"], TOWER[3] + 2.2, "minister", 0.3)]
    for k in range(8):
        a = k * 0.8
        x, z = 122.0 + math.cos(a) * 30.0, math.sin(a) * 30.0
        if abs(z) < 34.0 and not (STAGE[0] - 2.0 < x < STAGE[1] + 2.0 and abs(z) < 12.0):
            folk.append((x, land.height(x, z), z, "spectator", math.atan2(122.0 - x, -z)))
    walkers = {}
    for x, z, face in ((-60.0, -150.0, 0.3), (160.0, -110.0, -2.4), (330.0, 30.0, 1.4)):
        folk.append((x, land.height(x, z), z, "walker", face))
        # the ground along the walker's 24 units of path, so the feet stay on it
        walkers[(x, z)] = [land.height(x + math.sin(face) * 24.0 * k / 8.0, z + math.cos(face) * 24.0 * k / 8.0)
                           for k in range(9)]
    for k, (x, y, z, role, face) in enumerate(folk):
        extra = {"ys": walkers[(x, z)]} if role == "walker" else {}
        b.rig("hl_folk", x, y, z, role=role, face=face, seed=k, **extra)
