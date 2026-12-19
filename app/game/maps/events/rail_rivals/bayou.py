"""Bayou Fifolet -- a Cajun railroad town on its levee at blue hour, the
moon coming up over the cypress swamp, the fireflies out, the band
starting up at the dance hall -- and a deep bayou between the town and
the end of both lines, crossed only by chain ferry.

Layout (north is -z; both lines start at the west end and finish on the
far side of the bayou at the east end)::

    z -250  the cemetery, St. Jude's     shotgun houses      ||  cypress swamp, the boardwalk    the treasure
            BAYOU NOIR yard (lane a)     FAIS DO-DO hall     ||     BELLE ISLE (lane b end)
            the old oaks (the swing)     the water tower   the||ferry  /
    z    0  the chenier, the gazebo     -X- FIFOLET -- levee || ---- the bait shop   LAKE FIFOLET    the light,
            the coal                     the store, the boil  ||  (footbridge)       the showboat    the oaks
            PIROGUE POINT yard (lane b)  the church        the||ferry  \\
    z +250  the crawfish ponds           shotgun houses      ||     PORT LAFITTE (lane a end), the fish camps

The twist (``ferry``): the bayou is deep -- the gators have anybody who
falls in -- and each line crosses it on a chain ferry.  A cart rolls
onto its ferry at the near slip and waits there if the ferry is away;
the ferry goes where it is wound, from the winch houses on either bank
(hold E): wind yours over from the far winch, wind theirs back from the
near one, or send theirs off before their cart gets to the slip.  A
pontoon footbridge in the middle is the only dry way over.
"""
from __future__ import annotations

import math
import random

from ..kit import (WARM, WOOD, WOOD_DARK, ArenaArea, backdrop, building, carve, flight, gable, ground, lantern,
                   rect, sign_decal, slab, threshold, wall_sign)
from . import common, rails
from .land import Land, cut_at, cumulative, densify, world_lane
from .newlines import blocked_by, lay_piece, levers_at, off_lines, rim, scatter, smooth, start_yard, terminus
from .rails import fillet, mirror, storeyed, telegraph

HALF = (400.0, 250.0)
SKY = {"top": "#26306c", "horizon": "#e8909a", "sun": [-0.8, 0.07, 0.32], "clouds": 0.5, "tint": "#c8c8f0"}
AMBIENT = "#8a8cb4"
GROUND = "#4e6e3c"
FOG = 640.0

# --------------------------------------------------------------- palette
MARSH = "#56763e"
GRASS = "#62844a"
MEADOW = "#6e9050"
MUD = "#6a5a3e"
LEVEE = "#7a9452"
SHELL = "#c8c0a8"
BARK = "#6a5040"
CYPRESS = "#4a6a3a"
OAK_LEAF = "#3e5e34"
MOSS = "#a8b496"
WATER = "#2e5a5e"
CLAP = ("#e8dcc4", "#c8e0d6", "#f0c8b0", "#d8e4f0", "#f2e0a0", "#e0c8e0")
TIN = "#a8aeb2"
TIN_DARK = "#7e868a"
CREAM = "#efe2c4"
INK = "#2a2a3a"
TOMB = "#e4e0d6"
TOMB_DARK = "#c8c4ba"
RED = "#b8322a"
PURPLE = "#6a3a8a"
GOLD = "#e8b23a"
GREEN_TRIM = "#2e6a4a"

# ----------------------------------------------------------------- lanes
WAY = [(-372.0, -150.0), (-272.0, -150.0), (-160.0, -96.0), (210.0, 126.0), (290.0, 150.0), (372.0, 150.0)]
TOWN = 4.0
DECK = 2.5                      # the ferry's deck, and the track at both slips
PROFILE_X = [(-400.0, 0.0), (-300.0, 0.0), (-250.0, 1.5), (-180.0, 3.0), (-70.0, TOWN), (70.0, TOWN),
             (104.0, DECK), (196.0, DECK), (260.0, 3.0), (300.0, 3.5), (400.0, 3.5)]


def _profile(x: float) -> float:
    for (x0, y0), (x1, y1) in zip(PROFILE_X, PROFILE_X[1:]):
        if x <= x1:
            k = 0.0 if x1 <= x0 else max(0.0, (x - x0) / (x1 - x0))
            return y0 + (y1 - y0) * k
    return PROFILE_X[-1][1]


LANE_A = [(round(x, 4), round(z, 4)) for x, z in densify(fillet(WAY, radius=70.0, step=4.0), 6.0)]
YS = [round(_profile(x), 3) for x, _z in LANE_A]
LANE_B = mirror(LANE_A)
LANES = (LANE_A, LANE_B)
LANE_OF = {"a": LANE_A, "b": LANE_B}
TOTAL = rails.length(LANE_A)

# -------------------------------------------------------------- the water
# the bayou: a deep channel north to south, its course stepping a little
# (each reach a rect on the 5-unit land grid)
CHANNEL = [rect(140.0, 185.0, -250.0, -175.0), rect(125.0, 175.0, -175.0, -60.0), rect(130.0, 180.0, -60.0, 60.0),
           rect(125.0, 175.0, 60.0, 175.0), rect(135.0, 180.0, 175.0, 250.0)]
LAKE = rect(235.0, 330.0, -60.0, 60.0)
DEEP = CHANNEL + [LAKE]
WATER_TOP = -0.9                # the surface of the deep water
FLOOR_Y = -12.0                 # its murky bottom (not solid)
DEEP_Y = -72.0                  # the only solid thing under it
DROWN_Y = -4.0
SLIP = 7.0                      # half the ferry's deck


def _in(r, x: float, z: float, pad: float = 0.0) -> bool:
    return r[0] - pad <= x <= r[1] + pad and r[2] - pad <= z <= r[3] + pad


def _deep(x: float, z: float, pad: float = 0.0) -> bool:
    return any(_in(r, x, z, pad) for r in DEEP)


def _ferry_spans(path):
    """Where the lane meets the water: (distance in, distance out)."""
    cum = cumulative(path)
    d_in = d_out = None
    for (x0, z0), (x1, z1), c0, c1 in zip(path, path[1:], cum, cum[1:]):
        for k in range(0, 21):
            f = k / 20.0
            x, z = x0 + (x1 - x0) * f, z0 + (z1 - z0) * f
            wet = any(_in(r, x, z) for r in CHANNEL)
            if wet and d_in is None:
                d_in = c0 + (c1 - c0) * f
            if wet:
                d_out = c0 + (c1 - c0) * f
    return d_in, d_out


WET = _ferry_spans(LANE_A)
FERRY_ON = WET[0] + SLIP + 0.5
FERRY_OFF = WET[1] - SLIP - 0.5

# ------------------------------------------------------------ the places
DANCE = rect(-30.0, 30.0, -108.0, -80.0)
STORE = rect(-24.0, 24.0, 78.0, 98.0)
BOIL = rect(36.0, 64.0, 78.0, 100.0)
CHURCH = rect(-92.0, -72.0, 96.0, 126.0)
TOWER = (52.0, -78.0)
GAZEBO = (-84.0, 0.0)
CEMETERY = rect(-300.0, -224.0, -246.0, -196.0)
PONDS = [rect(-325.0, -290.0, 200.0, 240.0), rect(-280.0, -250.0, 200.0, 240.0), rect(-240.0, -215.0, 205.0, 240.0)]
OAKS = [(-282.0, -46.0, 1.3), (-246.0, 40.0, 1.15), (-206.0, -14.0, 1.0), (-300.0, 70.0, 0.9), (-110.0, 30.0, 1.0),
        (-70.0, -56.0, 0.8), (346.0, 40.0, 1.1), (370.0, -30.0, 1.0)]
SWING_OAK = 0
FOOTBRIDGE_Z = 0.0
BAIT = rect(186.0, 202.0, 12.0, 26.0)
SHOWBOAT = rect(246.0, 300.0, -12.0, 12.0)
LIGHT = (344.0, -46.0)
CAMPS = [(244.0, 214.0), (282.0, 226.0), (322.0, 212.0)]
MARSH_S = rect(225.0, 395.0, 200.0, 250.0)
TREASURE = (382.0, -232.0)
POST = rect(-74.0, -50.0, -110.0, -90.0)
FEED = rect(64.0, 92.0, -112.0, -94.0)
DOCTOR = rect(-138.0, -116.0, 18.0, 38.0)
SCHOOL = rect(-138.0, -114.0, -42.0, -20.0)
BOATYARD = rect(44.0, 84.0, -14.0, 4.0)
MORE_HOUSES = [(rect(-62.0 + k * 22.0, -46.0 + k * 22.0, 174.0, 194.0), "z-") for k in range(5)] + \
              [(rect(-48.0 + k * 24.0, -32.0 + k * 24.0, -196.0, -176.0), "z+") for k in range(4)]
STREETS = [rect(-112.0, 104.0, -73.0, -66.0), rect(-112.0, 104.0, 104.0, 111.0), rect(-46.0, -39.0, -200.0, 200.0)]
SHOTGUNS = [(rect(-70.0 + k * 20.0, -56.0 + k * 20.0, -150.0, -128.0), "z+") for k in range(5)] + \
           [(rect(-40.0 + k * 20.0, -26.0 + k * 20.0, 132.0, 154.0), "z-") for k in range(4)]
DEPOTS = (("a", 0.40, 1.0, "FIFOLET NORTH", 1, RED),
          ("a", 0.80, 1.0, "FERRY LANDING", 2, GREEN_TRIM),
          ("b", 0.40, -1.0, "FIFOLET SOUTH", 1, GREEN_TRIM),
          ("b", 0.80, -1.0, "FERRY LANDING NORTH", 2, RED))
COAL = ((-252.0, -62.0), (-252.0, 62.0), (96.0, -12.0), (96.0, 12.0))
LEVER_SPOTS = {"a": ((0.30, 1.0), (0.88, -1.0)), "b": ((0.30, -1.0), (0.88, 1.0))}

KEEP: list = []
BASES: dict = {}
RIGS: dict = {}
LAND: dict = {}
PADS: dict = {}


def _ferry_points(lane: str):
    """The near and far winch handles, a little back from each slip and
    out to the line's outer side (away from the footbridge), and a spot to
    wait on the far landing."""
    path = LANE_OF[lane]
    out = {}
    for key, d, back in (("near", WET[0], -1.0), ("far", WET[1], 1.0)):
        x, z, _yaw = rails.at(path, d + back * 14.0)
        side = 1.0 if z > 0 else -1.0
        out[key] = (round(x, 2), round(z + side * 10.0, 2))
        if key == "far":
            lx, lz, _ = rails.at(path, d + 20.0)
            out["landing"] = (round(lx, 2), round(lz - side * 9.0, 2))
    return out


FERRY_POINTS = {lane: _ferry_points(lane) for lane in ("a", "b")}


def build(b: ArenaArea) -> None:
    rng = random.Random(0xBA70)
    del KEEP[:]
    BASES.clear()
    RIGS.clear()
    PADS.clear()
    for key in ("smoke", "lights", "moss", "folk", "rockers", "fireflies", "frogs", "herons", "candles", "neon"):
        RIGS[key] = []
    land = _land()
    LAND["land"] = land
    ferry = {}
    for lane in ("a", "b"):
        pts = FERRY_POINTS[lane]
        y = DECK
        ferry[lane] = {"on": round(FERRY_ON, 2), "off": round(FERRY_OFF, 2), "name": "the %s ferry" %
                       ("Fifolet" if lane == "a" else "Belle Isle"),
                       "near": b.at(pts["near"][0], PADS["winchnear" + lane] + 0.5, pts["near"][1]),
                       "far": b.at(pts["far"][0], PADS["winchfar" + lane] + 0.5, pts["far"][1]),
                       "landing": b.at(pts["landing"][0], land.height(*pts["landing"]), pts["landing"][1]),
                       "deck": y}
    b.extra.update({
        "accent": "#9ad0ff", "twist": "ferry",
        "lanes": {"a": world_lane(b, LANE_A, YS), "b": world_lane(b, LANE_B, YS)},
        "names": {"a": "the Bayou Noir line", "b": "the Pirogue Point line"},
        "ferry": ferry, "drown_y": DROWN_Y, "drown_what": "the gators",
    })
    ground(b, GRASS, soil="#3e3a2e", holes=list(DEEP))
    land.build(b, GRASS)
    _water(b)
    _tracks(b, land)
    start_yard(b, "a", LANE_A, 1.0, "BAYOU NOIR", RED, KEEP, sign_bg=CREAM, sign_fg=INK)
    start_yard(b, "b", LANE_B, -1.0, "PIROGUE POINT", GREEN_TRIM, KEEP, sign_bg=CREAM, sign_fg=INK)
    terminus(b, "a", LANE_A, -1.0, "PORT LAFITTE", RED, KEEP, base=PROFILE_X[-1][1], sign_bg=CREAM, sign_fg=INK,
             house=_terminus_house)
    terminus(b, "b", LANE_B, 1.0, "BELLE ISLE", GREEN_TRIM, KEEP, base=PROFILE_X[-1][1], sign_bg=CREAM, sign_fg=INK,
             house=_terminus_house)
    common.place_depots(b, DEPOTS, LANE_OF, BASES, KEEP)
    levers_at(b, land, LANE_OF, LEVER_SPOTS, KEEP)
    common.place_coal(b, COAL, BASES, rng, KEEP)
    _slips(b, land)
    _footbridge(b, land)
    _dance_hall(b, land)
    _store(b, land)
    _boil(b, land)
    _church(b, land)
    _water_tower(b, land)
    _gazebo(b, rng, land)
    _shotguns(b, rng, land)
    _more_town(b, rng, land)
    _cemetery(b, rng, land)
    _ponds(b, rng, land)
    _bait_shop(b, land)
    _showboat(b, land)
    _lighthouse(b, land)
    _fish_camps(b, rng, land)
    _treasure(b, land)
    _oaks(b, rng, land)
    _swamp(b, rng, land)
    _scatter(b, rng, land)
    telegraph(b, LANE_A, -1.0, ground=land.height, skip=_blocked)
    telegraph(b, LANE_B, 1.0, ground=land.height, skip=_blocked)
    _edge(b, rng)
    _rigs(b, land)
    for x, z, name in ((-350, -150, "the Bayou Noir yard"), (-350, 150, "the Pirogue Point yard"),
                       (-262, -220, "the cemetery"), (-270, 220, "the crawfish ponds"),
                       (-246, 0, "the old oaks"), (GAZEBO[0], GAZEBO[1], "the gazebo"), (0, 0, "the junction"),
                       (0, -94, "the dance hall"), (0, 88, "Boudreaux's store"), (50, 89, "the crawfish boil"),
                       (-82, 111, "St. Jude's"), (TOWER[0], TOWER[1], "the water tower"), (112, 0, "the levee"),
                       (155, 0, "the footbridge"), (150, 90, "the Fifolet ferry"), (150, -90, "the Belle Isle ferry"),
                       (194, 19, "the bait shop"), (282, 0, "Lake Fifolet"), (273, 0, "the showboat"),
                       (LIGHT[0], LIGHT[1], "the light"), (300, 222, "the fish camps"), (330, -150, "Belle Isle"),
                       (330, 150, "Port Lafitte"), (TREASURE[0], TREASURE[1], "Lafitte's tree"),
                       (220, -200, "the cypress swamp"), (360, 10, "the east oaks")):
        b.landmark(float(x), float(z), name)
    b.camera(60.0, 30.0, 40.0, 150.0, 2.0, 90.0)
    b.camera(-60.0, 26.0, -30.0, 0.0, 6.0, -90.0)
    b.camera(110.0, 34.0, -40.0, 150.0, 2.0, -90.0)
    b.camera(220.0, 30.0, 60.0, 273.0, 8.0, 0.0)


def _keep(area) -> None:
    KEEP.append(area)


def _blocked(x: float, z: float) -> bool:
    return blocked_by(KEEP, x, z) or _deep(x, z, 3.0)


# ==================================================================== land
def _levee(x: float, z: float) -> float:
    """The west bank's levee: a grassy ridge along the bayou."""
    return 3.0 * smooth(1.0 - abs(x - 112.0) / 10.0) if 100.0 < x < 124.0 else 0.0


def _height(x: float, z: float) -> float:
    az = abs(z)
    h = _profile(min(max(x, -400.0), 400.0)) * 0.7 + 1.2
    # cheniers and hollows: long low ridges, the odd mound
    h += 1.6 * math.sin(x / 41.0 + z / 67.0 + 0.4) + 1.2 * math.sin(z / 29.0 - x / 53.0 + 1.3)
    out = smooth((abs(x) - 60.0) / 60.0) * 0.6 + smooth((az - 60.0) / 60.0) * 0.4
    h += out * (2.2 * math.sin(x / 61.0 - z / 83.0 + 2.0) * math.cos(z / 47.0 + x / 131.0))
    # the west chenier: an old beach ridge the live oaks stand on
    h += 3.0 * smooth(1.0 - abs(x + 250.0 - 0.18 * z) / 40.0) * smooth((150.0 - az) / 60.0)
    # banks rising toward the edge
    h += 6.0 * smooth((az - 190.0) / 60.0)
    h += _levee(x, z)
    # low and wet along the bayou's east bank and the swamp
    if x > 180.0:
        h = h * 0.75 + 0.6
    return max(0.6, h)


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
    land.flatten(rect(-400.0, -310.0, -182.0, -132.0), 0.0, 10.0)
    land.flatten(rect(-400.0, -310.0, 132.0, 182.0), 0.0, 10.0)
    for key, area in (("dance", rect(DANCE[0] - 4.0, DANCE[1] + 4.0, DANCE[2] - 4.0, DANCE[3] + 12.0)),
                      ("store", rect(STORE[0] - 4.0, STORE[1] + 4.0, STORE[2] - 10.0, STORE[3] + 4.0)),
                      ("boil", rect(BOIL[0] - 2.0, BOIL[1] + 2.0, BOIL[2] - 4.0, BOIL[3] + 2.0)),
                      ("tower", rect(TOWER[0] - 9.0, TOWER[0] + 9.0, TOWER[1] - 9.0, TOWER[1] + 24.0)),
                      ("gazebo", rect(GAZEBO[0] - 12.0, GAZEBO[0] + 12.0, GAZEBO[1] - 12.0, GAZEBO[1] + 12.0))):
        _pad(key, area, TOWN, 8.0, land)
    for key, area in (("post", rect(POST[0] - 3.0, POST[1] + 3.0, POST[2] - 3.0, POST[3] + 8.0)),
                      ("feed", rect(FEED[0] - 3.0, FEED[1] + 3.0, FEED[2] - 3.0, FEED[3] + 8.0)),
                      ("doctor", rect(DOCTOR[0] - 3.0, DOCTOR[1] + 8.0, DOCTOR[2] - 3.0, DOCTOR[3] + 3.0)),
                      ("school", rect(SCHOOL[0] - 3.0, SCHOOL[1] + 8.0, SCHOOL[2] - 3.0, SCHOOL[3] + 3.0)),
                      ("boatyard", rect(BOATYARD[0] - 3.0, BOATYARD[1] + 3.0, BOATYARD[2] - 3.0, BOATYARD[3] + 3.0))):
        _pad(key, area, None, 6.0, land)
    for k, (area, facing) in enumerate(MORE_HOUSES):
        _pad("more%d" % k, rect(area[0] - 2.0, area[1] + 2.0, area[2] - 6.0, area[3] + 6.0), None, 5.0, land)
    _pad("church", rect(CHURCH[0] - 4.0, CHURCH[1] + 4.0, CHURCH[2] - 10.0, CHURCH[3] + 4.0), None, 8.0, land)
    for k, (area, facing) in enumerate(SHOTGUNS):
        _pad("shot%d" % k, rect(area[0] - 2.0, area[1] + 2.0, area[2] - 6.0, area[3] + 6.0), None, 5.0, land)
    _pad("cemetery", rect(CEMETERY[0] - 3.0, CEMETERY[1] + 3.0, CEMETERY[2] - 2.0, CEMETERY[3] + 3.0), None, 8.0, land)
    ponds_y = _pad("ponds", rect(-332.0, -208.0, 192.0, 246.0), None, 8.0, land)
    for r in PONDS:
        land.flatten(rect(r[0] + 0.1, r[1] - 0.1, r[2] + 0.1, r[3] - 0.1), max(0.6, ponds_y - 1.4), 0.0)
    _pad("bait", rect(BAIT[0] - 3.0, BAIT[1] + 3.0, BAIT[2] - 3.0, BAIT[3] + 3.0), None, 6.0, land)
    _pad("light", rect(LIGHT[0] - 8.0, LIGHT[0] + 8.0, LIGHT[1] - 8.0, LIGHT[1] + 8.0), None, 6.0, land)
    _pad("treasure", rect(TREASURE[0] - 8.0, TREASURE[0] + 8.0, TREASURE[1] - 8.0, TREASURE[1] + 8.0), None, 5.0, land)
    _pad("showshore", rect(LAKE[0] - 15.0, LAKE[0], -10.0, 10.0), None, 5.0, land)
    for k, (x, z) in enumerate(CAMPS):
        _pad("camp%d" % k, rect(x - 8.0, x + 8.0, z - 6.0, z + 6.0), None, 4.0, land)
    for lane in ("a", "b"):
        for key in ("near", "far"):
            x, z = FERRY_POINTS[lane][key]
            _pad("winch%s%s" % (key, lane), rect(x - 6.0, x + 6.0, z - 6.0, z + 6.0), None, 5.0, land)
    for k, (x, z, s) in enumerate(OAKS):
        y = float(round(land.height(x, z)))
        land.flatten(rect(x - 3.0, x + 3.0, z - 3.0, z + 3.0), y, 4.0)
        PADS["oak%d" % k] = y
    common.plan_depots(land, DEPOTS, LANE_OF, YS, BASES)
    common.plan_coal(land, COAL, BASES)
    for path in LANES:
        land.pin_path(path, YS, half=7.0, blend=10.0)
    for sz in (1.0, -1.0):
        land.flatten(rect(296.0, 390.0, sz * 150.0 - 7.0, sz * 150.0 + 7.0), PROFILE_X[-1][1])
        land.flatten(rect(300.0, 392.0, min(sz * 157.0, sz * 196.0), max(sz * 157.0, sz * 196.0)), PROFILE_X[-1][1], 8.0)
    # the footbridge's landings level with its deck ends
    for x0, x1 in ((120.0, 130.0), (180.0, 190.0)):
        land.flatten(rect(x0, x1, -5.0, 5.0), 2.0, 6.0)
        land.flatten(rect(x0, x1, -4.9, 4.9), 2.0, 6.0)
    for r in DEEP:
        land.cut(r)

    def paint(x: float, z: float, h: float):
        if any(_in(r, x, z, 6.0) for r in DEEP) and h < 3.5:
            return MUD
        if any(_in(r, x, z) for r in STREETS):
            return SHELL
        if 100.0 < x < 124.0 and h > 4.5:
            return LEVEE
        if x > 180.0 and h < 2.5:
            return MARSH
        if any(_in(r, x, z, 4.0) for r in PONDS):
            return MUD
        if math.sin(x / 23.0 + math.sin(z / 31.0) * 1.4) * math.sin(z / 21.0 + math.sin(x / 37.0) * 1.4) > 0.55:
            return MEADOW
        return None

    land.colour(paint)
    return land


# ==================================================================== water
def _water(b: ArenaArea) -> None:
    """The deep water: the bayou and the lake, their murky floors (nobody
    stands on them), the one solid thing far below, and the surface."""
    for r in DEEP:
        b.box([(r[0] + r[1]) / 2.0, FLOOR_Y - 1.0, (r[2] + r[3]) / 2.0], [r[1] - r[0], 2.0, r[3] - r[2]], "#24362e",
              collide=False, r=[0.0, 0.0001, 0.0])
        slab(b, r, DEEP_Y, 1.0, "#141a16")
        b.water((r[0] + r[1]) / 2.0, (r[2] + r[3]) / 2.0, r[1] - r[0], r[3] - r[2], WATER_TOP, WATER)
    # lily pads and duckweed along the edges of the reaches
    rng = random.Random(41)
    for r in DEEP:
        for k in range(int((r[3] - r[2]) // 9)):
            z = r[2] + 4.0 + k * 9.0 + rng.uniform(-2.0, 2.0)
            for x in (r[0] + rng.uniform(1.5, 4.0), r[1] - rng.uniform(1.5, 4.0)):
                if rng.random() < 0.55:
                    s = rng.uniform(1.4, 2.6)
                    b.cyl([x, WATER_TOP + 0.04, z], [s, 0.06, s], "#4a8a3a", collide=False)
                    if rng.random() < 0.25:
                        b.sphere([x + 0.4, WATER_TOP + 0.3, z], [0.7, 0.5, 0.7], "#f2e8f0", collide=False)


# =================================================================== tracks
def _tracks(b: ArenaArea, land: Land) -> None:
    """Each line laid up to the near slip and on from the far one (the
    ferry carries the rails across)."""
    for lane, path in (("a", LANE_A), ("b", LANE_B)):
        pts, hs = cut_at(path, YS, [WET[0] - 0.5, WET[1] + 0.5])
        cum = cumulative(pts)
        i0 = max(i for i, d in enumerate(cum) if d <= WET[0] - 0.5 + 1e-6)
        i1 = min(i for i, d in enumerate(cum) if d >= WET[1] + 0.5 - 1e-6)
        lift = 0.0 if lane == "a" else 0.006
        lay_piece(b, pts[:i0 + 1], hs[:i0 + 1], rise=lift, ballast="#7a6a52")
        lay_piece(b, pts[i1:], hs[i1:], rise=lift, ballast="#7a6a52")


def _slips(b: ArenaArea, land: Land) -> None:
    """At each end of each crossing: the slip (a timber apron on piles
    where the ferry's deck meets the bank, the rails ending on it, buffer
    lamps), and a winch house beside it with its big capstan (the client
    turns it and runs the chain to the ferry)."""
    for lane, path in (("a", LANE_A), ("b", LANE_B)):
        for d, back in ((WET[0], -1.0), (WET[1], 1.0)):
            x, z, yaw = rails.at(path, d)
            rx, rz = math.cos(yaw), -math.sin(yaw)
            fx, fz = math.sin(yaw), math.cos(yaw)
            # the apron out over the water's edge, and the piles under it
            cx, cz = x - fx * back * 1.5, z - fz * back * 1.5
            b.box([cx, DECK - 0.4, cz], [9.0, 0.8, 5.0], "#6a5038", r=[0.0, yaw, 0.0])
            for s in (-1.0, 1.0):
                px, pz = x + rx * s * 4.4 + fx * back * 1.0, z + rz * s * 4.4 + fz * back * 1.0
                b.cyl([px, (WATER_TOP - 3.0 + DECK + 0.6) / 2.0, pz], [1.0, DECK + 3.6 - WATER_TOP, 1.0], "#4a3828")
                b.cyl([px, DECK + 1.4, pz], [0.4, 1.6, 0.4], "#3a3a3a", material="metal")
                b.sphere([px, DECK + 2.4, pz], [0.7, 0.7, 0.7], "#ffd27a", material="neon", collide=False)
        for key in ("near", "far"):
            wx, wz = FERRY_POINTS[lane][key]
            y = PADS["winch%s%s" % (key, lane)]
            # the winch house: a roof on four posts over the capstan, the
            # capstan's drum the client turns, a board naming the ferry
            hx, hz = wx + (2.0 if key == "near" else -2.0) * 0.0, wz
            for dx in (-3.4, 3.4):
                for dz in (-3.4, 3.4):
                    b.box([hx + dx, y + 3.4, hz + dz], [0.6, 6.8, 0.6], "#5a4230")
            slab(b, rect(hx - 4.4, hx + 4.4, hz - 4.4, hz + 4.4), y + 7.4, 0.6, TIN)
            b.box([hx, y + 7.9, hz], [6.0, 0.4, 0.4], TIN_DARK)
            b.box([hx, y + 0.3, hz], [3.0, 0.6, 3.0], "#4a4a4a", material="metal")
            b.cyl([hx, y + 1.3, hz], [1.6, 1.4, 1.6], "#3a3a3a", material="metal")
            wall_sign(b, hx, y + 6.4, hz + 4.76, 7.0, 1.2,
                      sign_decal("FERRY WINCH", CREAM, INK, 7.0 / 1.2), "z+", CREAM)
            b.mark("winch", hx, y + 0.5, hz, lane=lane, side=key)
            _keep(rect(hx - 6.0, hx + 6.0, hz - 6.0, hz + 6.0))


def _footbridge(b: ArenaArea, land: Land) -> None:
    """The pontoon footbridge over the bayou: a broad plank deck on a line
    of floats, a stout rail each side (nobody goes in over it), the
    floats' ropes."""
    x0, x1 = 130.0, 180.0
    z = FOOTBRIDGE_Z
    slab(b, rect(x0, x1, z - 4.0, z + 4.0), 2.0, 0.6, "#8a6a48", studs=True)
    n = 9
    for k in range(n + 1):
        px = x0 + 1.0 + k * (x1 - x0 - 2.0) / n
        b.cyl([px, 1.0, z], [3.4, 1.4, 9.4], "#5a6a6a", r=[0.0, 0.0, math.pi / 2.0], collide=False)
    for s in (-1.0, 1.0):
        b.box([(x0 + x1) / 2.0, 2.8, z + s * 3.8], [x1 - x0, 1.6, 0.4], "#7a5a3a")
        b.box([(x0 + x1) / 2.0, 3.7, z + s * 3.8], [x1 - x0, 0.2, 0.6], "#c8b890")
    _keep(rect(x0 - 8.0, x1 + 8.0, z - 7.0, z + 7.0))


# ================================================================ buildings
def _house(b: ArenaArea, area, base: float, h: float, colour: str, roof: str, facing: str,
           door_w: float = 4.0, sign: str = "", sign_bg: str = CREAM, sign_fg: str = INK,
           gallery: float = 4.0, post: str = "#f2f0ea", raised: float = 0.0, tiers: int = 3,
           rockers: bool = False) -> None:
    """A Cajun building: clapboard walls (raised on a lattice plinth if
    ``raised``), a door and shuttered windows on the front, a steep tin
    roof, a gallery across the front on slender posts, steps up, a sign."""
    x0, x1, z0, z1 = area
    floor = base + raised
    along_x = facing in ("z-", "z+")
    lo, hi = (x0, x1) if along_x else (z0, z1)
    mid = (lo + hi) / 2.0
    out = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}[facing]
    face = {"z+": z1, "z-": z0, "x+": x1, "x-": x0}[facing]
    if raised > 0:
        ext = gallery
        pr = rect(x0 - max(0.0, -out[0]) * ext, x1 + max(0.0, out[0]) * ext,
                  z0 - max(0.0, -out[1]) * ext, z1 + max(0.0, out[1]) * ext)
        b.box([(pr[0] + pr[1]) / 2.0, base + raised / 2.0, (pr[2] + pr[3]) / 2.0],
              [pr[1] - pr[0], raised, pr[3] - pr[2]], "#8a7a62")
        # the steps up to the gallery in front of the door
        flight(b, "z" if along_x else "x", face + (out[1] if along_x else out[0]) * (ext + 3.4),
               face + (out[1] if along_x else out[0]) * ext, (mid - 2.0), (mid + 2.0), base, floor, "#7a6a52",
               fill=base)
    wins = [(lo + 1.6, mid - door_w / 2.0 - 1.2, floor + 2.0, floor + 5.4),
            (mid + door_w / 2.0 + 1.2, hi - 1.6, floor + 2.0, floor + 5.4)]
    building(b, area, floor, h, colour, roof_colour=roof, floor_colour="#8a6a4a",
             doors={facing: [(mid - door_w / 2.0, mid + door_w / 2.0, floor + 6.0)]},
             windows={facing: [w for w in wins if w[1] - w[0] > 1.4]}, glass=True, lights=WARM)
    threshold(b, area, facing, (mid - door_w / 2.0, mid + door_w / 2.0), y0=floor)
    gable(b, area, floor + h + 1.2, roof, "x" if along_x else "z", tiers, 1.4, 0.9)
    # shutters beside the windows
    for a, c, s0, s1 in wins:
        if c - a <= 1.4:
            continue
        for u in (a - 0.5, c + 0.5):
            if along_x:
                b.box([u, (s0 + s1) / 2.0, face + out[1] * 0.12], [0.8, s1 - s0, 0.2], GREEN_TRIM, collide=False)
            else:
                b.box([face + out[0] * 0.12, (s0 + s1) / 2.0, u], [0.2, s1 - s0, 0.8], GREEN_TRIM, collide=False)
    if gallery > 0:
        vy = floor + 6.6
        n = max(2, int((hi - lo) // 6.0) + 1)
        for k in range(n):
            u = lo + 0.4 + k * (hi - lo - 0.8) / (n - 1)
            px, pz = (u, face + out[1] * (gallery - 0.3)) if along_x else (face + out[0] * (gallery - 0.3), u)
            b.box([px, floor + 3.3, pz], [0.4, 6.6, 0.4], post)
        if along_x:
            b.box([mid, vy + 0.3, face + out[1] * gallery / 2.0], [hi - lo + 0.6, 0.6, gallery], roof)
        else:
            b.box([face + out[0] * gallery / 2.0, vy + 0.3, mid], [gallery, 0.6, hi - lo + 0.6], roof)
        if raised > 0:
            if along_x:
                slab(b, rect(lo, hi, min(face, face + out[1] * gallery), max(face, face + out[1] * gallery)),
                     floor, 0.3, "#8a6a4a")
            else:
                slab(b, rect(min(face, face + out[0] * gallery), max(face, face + out[0] * gallery), lo, hi),
                     floor, 0.3, "#8a6a4a")
        if rockers:
            RIGS["rockers"].append(((mid - (hi - lo) * 0.3 if along_x else face + out[0] * gallery * 0.5),
                                    floor, (face + out[1] * gallery * 0.5 if along_x else mid - (hi - lo) * 0.3),
                                    math.atan2(out[0], out[1])))
    if sign:
        w = min(hi - lo - 2.0, max(6.0, len(sign) * 1.0))
        sy = floor + h - 0.85
        if along_x:
            wall_sign(b, mid, sy, face + out[1] * 0.36, w, 1.2, sign_decal(sign, sign_bg, sign_fg, w / 1.2),
                      facing, sign_bg)
        else:
            wall_sign(b, face + out[0] * 0.36, sy, mid, w, 1.2, sign_decal(sign, sign_bg, sign_fg, w / 1.2),
                      facing, sign_bg)
    _keep(rect(x0 - 3.0 - max(0.0, -out[0]) * (gallery + 4.0), x1 + 3.0 + max(0.0, out[0]) * (gallery + 4.0),
               z0 - 3.0 - max(0.0, -out[1]) * (gallery + 4.0), z1 + 3.0 + max(0.0, out[1]) * (gallery + 4.0)))


def _terminus_house(b: ArenaArea, area, sz: float, roof: str) -> None:
    _house(b, area, PROFILE_X[-1][1], 9.0, "#e8dcc4", roof, "z-" if sz > 0 else "z+", door_w=5.0, gallery=4.0)


def _cypress(b: ArenaArea, x: float, z: float, y: float, s: float = 1.0, wet: bool = False) -> None:
    """A bald cypress: a flared, buttressed foot, a tall straight trunk,
    a flat-topped crown in layers, moss hanging off it; knees round its
    foot."""
    base = WATER_TOP - 2.0 if wet else y
    top = y + 14.0 * s
    b.cyl([x, (base + y + 1.6 * s) / 2.0, z], [2.6 * s, y + 1.6 * s - base, 2.6 * s], BARK)
    b.cyl([x, (y + 1.6 * s + top) / 2.0, z], [1.2 * s, top - y - 1.6 * s, 1.2 * s], BARK)
    for k, (dx, dy, dz, w) in enumerate(((0.0, 0.0, 0.0, 9.0), (1.8, 1.6, -1.0, 6.4), (-1.6, 2.6, 1.2, 4.6),
                                         (2.6, -1.6, 1.6, 4.0))):
        b.sphere([x + dx * s, top + dy * s, z + dz * s], [w * s, 2.2 * s, w * s * 0.9],
                 (CYPRESS, "#5a7046", "#4e6a3a", "#6a6a3e")[k], collide=False,
                 r=[0.0, 0.35 + k * 0.7 + (x * 0.01) % 0.3, 0.0])     # (never near a quarter turn)
    for k, (dx, dz, ln) in enumerate(((2.8, 0.4, 5.0), (-2.6, 1.0, 4.2), (0.6, -2.8, 4.6), (-1.0, 2.6, 3.6))):
        RIGS["moss"].append((x + dx * s, top - 1.0 * s, z + dz * s, ln * s))
    if not wet and LAND.get("land") is not None:
        for k in range(3):
            a = k * 2.1 + x * 0.1
            kx, kz = x + math.cos(a) * 2.6 * s, z + math.sin(a) * 2.6 * s
            b.cone([kx, LAND["land"].height(kx, kz) + 0.6, kz], [0.7, 1.4, 0.7], BARK, collide=False)


def _live_oak(b: ArenaArea, x: float, z: float, y: float, s: float = 1.0, rng=None) -> None:
    """A live oak: a short massive trunk, great limbs reaching out
    sideways, a wide low dome of leaves, the moss hanging from it all."""
    rng = rng or random.Random(int(x * 7 + z * 3))
    b.cyl([x, y + 3.5 * s, z], [2.8 * s, 7.0 * s, 2.8 * s], "#5a4a3a")
    for k in range(5):
        a = k * 1.26 + rng.uniform(-0.2, 0.2)
        ln = rng.uniform(9.0, 13.0) * s
        sx, sz = math.sin(a), math.cos(a)
        lean = 1.15
        b.cyl([x + sx * math.sin(lean) * ln / 2.0, y + 6.6 * s + math.cos(lean) * ln / 2.0,
               z + sz * math.sin(lean) * ln / 2.0], [1.3 * s, ln, 1.3 * s], "#5a4a3a",
              r=[lean * sz, 0.0, -lean * sx], collide=False)
        tx, tz = x + sx * math.sin(lean) * ln, z + sz * math.sin(lean) * ln
        ty = y + 6.6 * s + math.cos(lean) * ln
        b.sphere([tx, ty + 1.4 * s, tz], [9.0 * s, 4.4 * s, 9.0 * s], OAK_LEAF if k % 2 else "#4a6a3c", collide=False,
                 r=[0.0, a, 0.0])
        RIGS["moss"].append((tx * 0.6 + x * 0.4, ty - 0.8 * s, tz * 0.6 + z * 0.4, 5.0 * s))
        RIGS["moss"].append((tx, ty - 1.0 * s, tz, 4.6 * s))
    b.sphere([x, y + 11.0 * s, z], [16.0 * s, 6.0 * s, 16.0 * s], "#46663a", collide=False, r=[0.0, 0.3, 0.0])


# ==================================================================== town
def _dance_hall(b: ArenaArea, land: Land) -> None:
    """The Fais Do-Do: a big barn of a dance hall, its gallery the
    bandstand (the band is on it), the neon over the door, strings of
    lights, a stair up the side to the roof."""
    y = TOWN
    x0, x1, z0, z1 = DANCE
    _house(b, DANCE, y, 10.0, "#c8a070", RED, "z+", door_w=6.0, sign="", gallery=6.0, tiers=4)
    wall_sign(b, 0.0, y + 9.0, z1 + 0.36, 26.0, 2.2, sign_decal("FAIS DO-DO", "#2a1a3a", "#ff6ad8", 26.0 / 2.2), "z+",
              "#2a1a3a")
    RIGS["neon"].append((0.0, y + 9.0, z1 + 0.75, 26.0, 2.2, "#ff6ad8"))
    # the band on the gallery east of the door, between the posts and
    # clear of the strings of lights, each turned a little toward the
    # dancers in the street (spot: x, y, z, the way they face, who)
    zb = z1 + 2.6
    RIGS["band"] = ((-14.0, y, z1 + 3.2), (14.0, y, z1 + 3.2),
                    [(bx, y, zb, round(math.atan2(-bx * 0.45, 11.4), 3), who)
                     for bx, who in ((7.4, "guitar"), (10.4, "fiddle"), (13.4, "accordion"), (16.4, "triangle"))])
    RIGS["lights"].append(((x0 + 0.4, y + 6.2, z1 + 4.4), (x1 - 0.4, y + 6.2, z1 + 4.4)))
    RIGS["folk"].append(((-20.0, y, z1 + 14.0), (20.0, y, z1 + 14.0), "dancers"))
    flight(b, "x", x1 + 2.0 + 14.0, x1 + 2.0, z0 + 2.0, z0 + 6.0, y, y + 10.0 + 1.2, "#6a5a4a", fill=y)
    b.box([x1 + 1.0, y + 5.6, z0 + 4.0], [2.0, 11.2, 4.0], "#c8a070")
    b.mark("perch", x1 - 8.0, y + 10.0 + 1.2 + 4 * 1.4, (z0 + z1) / 2.0)
    RIGS["smoke"].append((x0 + 4.0, y + 17.0, z0 + 4.0, 0.2, 14.0))
    b.box([x0 + 4.0, y + 13.0, z0 + 4.0], [2.0, 8.0, 2.0], "#8a5a4a")
    _keep(rect(x0 - 3.0, x1 + 18.0, z0 - 3.0, z1 + 18.0))


def _store(b: ArenaArea, land: Land) -> None:
    y = TOWN
    _house(b, STORE, y, 9.0, "#f0e8d0", TIN, "z-", door_w=5.0, sign="BOUDREAUX'S STORE", gallery=4.5, raised=2.0,
           rockers=True)
    x0, x1, z0, z1 = STORE
    wall_sign(b, x0 - 0.36, y + 7.0, (z0 + z1) / 2.0, 12.0, 2.0, sign_decal("BOUDIN  CRACKLINS", RED, "#ffffff", 6.0),
              "x-", RED)
    wall_sign(b, x1 + 0.36, y + 7.0, (z0 + z1) / 2.0, 12.0, 2.0, sign_decal("COLD DRINKS  BAIT", "#2a5a8a", "#ffffff", 6.0),
              "x+", "#2a5a8a")


def _boil(b: ArenaArea, land: Land) -> None:
    """The crawfish boil beside the store: the big pots steaming on their
    burners, long tables heaped red, folk peeling and eating."""
    y = TOWN
    x0, x1, z0, z1 = BOIL
    for k, tz in enumerate((z0 + 5.0, z0 + 14.0)):
        b.box([(x0 + x1) / 2.0, y + 1.6, tz], [x1 - x0 - 4.0, 0.3, 3.0], "#d8c8a0")
        for tx in (x0 + 4.0, x1 - 4.0):
            b.box([tx, y + 0.75, tz], [0.5, 1.5, 2.4], WOOD_DARK)
        for j in range(8):
            b.sphere([x0 + 4.0 + j * (x1 - x0 - 8.0) / 7.0, y + 2.0, tz], [2.2, 0.8, 1.6], "#d8402a", collide=False)
        for side in (-1.0, 1.0):
            b.box([(x0 + x1) / 2.0, y + 0.9, tz + side * 2.6], [x1 - x0 - 4.0, 0.25, 0.8], WOOD)
            b.box([(x0 + x1) / 2.0, y + 0.45, tz + side * 2.6], [0.5, 0.9, 0.6], WOOD_DARK)
    for k, px in enumerate((x0 + 6.0, x1 - 6.0)):
        pz = z1 - 3.0
        b.cyl([px, y + 0.6, pz], [2.4, 1.2, 2.4], "#3a3a3a", material="metal")
        b.cyl([px, y + 2.6, pz], [3.4, 2.8, 3.4], "#9a9a9a", material="metal")
        RIGS["smoke"].append((px, y + 4.1, pz, 0.35, 9.0))
    RIGS["folk"].append(((x0 + 6.0, y, z0 + 2.4), (x1 - 6.0, y, z0 + 2.4), "eaters"))
    RIGS["folk"].append(((x0 + 6.0, y, z0 + 16.6), (x1 - 6.0, y, z0 + 16.6), "eaters"))
    _keep(rect(x0 - 2.0, x1 + 2.0, z0 - 2.0, z1 + 2.0))


def _church(b: ArenaArea, land: Land) -> None:
    """St. Jude's: white clapboard, a tall steeple on the front with its
    clock and vane."""
    y = PADS["church"]
    x0, x1, z0, z1 = CHURCH
    _house(b, CHURCH, y, 10.0, "#f4f2ea", "#4a4a54", "z-", door_w=4.0, gallery=0.0, tiers=5)
    cx = (x0 + x1) / 2.0
    roof = y + 10.0 + 1.2
    b.box([cx, roof + 5.0, z0 + 2.5], [5.0, 10.0, 5.0], "#f4f2ea")
    b.cone([cx, roof + 14.0, z0 + 2.5], [5.4, 8.0, 5.4], "#4a4a54", collide=False)
    RIGS["clock"] = ((cx, roof + 6.0, z0 - 0.45), math.pi, 1.4)
    b.cyl([cx, roof + 6.0, z0 - 0.15], [3.2, 0.3, 3.2], "#f6f2e4", r=[math.pi / 2.0, 0.0, 0.0])
    RIGS["vane"] = (cx, roof + 18.4, z0 + 2.5)
    b.cyl([cx, roof + 18.0, z0 + 2.5], [0.3, 0.8, 0.3], "#3a3a3a", material="metal")
    wall_sign(b, cx, y + 8.4, z0 - 0.36, 10.0, 1.2, sign_decal("ST. JUDE", CREAM, INK, 8.0), "z-", CREAM)


def _water_tower(b: ArenaArea, land: Land) -> None:
    """The town's water tower on four legs: FIFOLET round the tank, a
    stair up to the walkway -- a lookout over the whole crossing."""
    y = TOWN
    tx, tz = TOWER
    h = 16.0
    for dx in (-3.6, 3.6):
        for dz in (-3.6, 3.6):
            b.box([tx + dx, y + h / 2.0, tz + dz], [0.8, h, 0.8], "#6a6a70", material="metal")
    slab(b, rect(tx - 6.0, tx + 6.0, tz - 6.0, tz + 6.0), y + h + 0.5, 0.5, WOOD)
    b.cyl([tx, y + h + 5.0, tz], [9.0, 9.0, 9.0], "#a8b0b8")
    b.cyl([tx, y + h + 5.0, tz], [9.2, 1.6, 9.2], "#3a5a8a")
    b.cone([tx, y + h + 10.6, tz], [9.6, 2.2, 9.6], "#7e868a", collide=False)
    for side in (-1.0, 1.0):
        b.box([tx + side * 5.85, y + h + 1.1, tz], [0.3, 1.2, 11.4], "#5a5a60")
    b.box([tx, y + h + 1.1, tz - 5.85], [12.0, 1.2, 0.3], "#5a5a60")
    flight(b, "z", tz + 6.0 + 16.0, tz + 6.0, tx - 2.0, tx + 2.0, y, y + h + 0.5, "#5a5a5a", fill=y)
    b.mark("perch", tx - 4.0, y + h + 0.5, tz)
    _keep(rect(tx - 7.0, tx + 7.0, tz - 7.0, tz + 24.0))


def _gazebo(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The square's gazebo under the oaks: eight posts, a rail, a roof."""
    x, z = GAZEBO
    y = TOWN
    slab(b, rect(x - 6.0, x + 6.0, z - 6.0, z + 6.0), y + 1.2, 1.2, "#e8e0d0")
    for k in range(8):
        a = k / 8.0 * math.tau
        b.box([x + math.cos(a) * 5.4, y + 4.4, z + math.sin(a) * 5.4], [0.4, 6.4, 0.4], "#f2f0ea")
    slab(b, rect(x - 6.6, x + 6.6, z - 6.6, z + 6.6), y + 8.1, 0.5, "#e8e0d0")
    b.cone([x, y + 9.6, z], [13.0, 3.0, 13.0], "#5a7a6a", collide=False)
    flight(b, "x", x - 9.0, x - 6.0, z - 2.0, z + 2.0, y, y + 1.2, "#d8d0c0", fill=y)
    RIGS["folk"].append(((x - 2.0, y + 1.2, z), (x + 2.0, y + 1.2, z), "fiddler"))
    _keep(rect(x - 10.0, x + 8.0, z - 8.0, z + 8.0))


def _shotguns(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """Rows of shotgun houses -- one room wide, front to back -- each its
    own colour, raised a step, a porch and somebody in a rocker on it."""
    for k, (area, facing) in enumerate(SHOTGUNS):
        y = PADS["shot%d" % k]
        _house(b, area, y, 8.0, CLAP[k % len(CLAP)], (TIN, RED, GREEN_TRIM, "#4a4a54")[k % 4], facing, door_w=3.0,
               gallery=3.4, raised=1.2, tiers=4, rockers=(k % 2 == 0))


def _more_town(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The rest of Fifolet: the post office, the feed and seed, the
    doctor's house and the school on the square, the boatyard by the levee
    with a shrimp boat up on blocks, more houses out along the roads, and
    an old pickup or two."""
    _house(b, POST, PADS["post"], 9.0, "#e8e0d0", TIN, "z+", door_w=4.0, sign="POST OFFICE", gallery=4.0, raised=1.0)
    _house(b, FEED, PADS["feed"], 9.0, "#d8c8a0", RED, "z+", door_w=6.0, sign="FEED & SEED", gallery=4.0, raised=1.0,
           rockers=True)
    _house(b, DOCTOR, PADS["doctor"], 8.0, "#f0e8e0", GREEN_TRIM, "x+", door_w=3.6, sign="DR. THIBODEAUX", gallery=3.6,
           raised=1.2)
    _house(b, SCHOOL, PADS["school"], 8.0, "#f2d8b0", RED, "x+", door_w=4.0, sign="SCHOOL", gallery=3.6, raised=1.2)
    RIGS.setdefault("bell", (SCHOOL[1] - 4.0, PADS["school"] + 1.2 + 8.0 + 1.2, (SCHOOL[2] + SCHOOL[3]) / 2.0))
    for k, (area, facing) in enumerate(MORE_HOUSES):
        _house(b, area, PADS["more%d" % k], 7.0, CLAP[(k + 3) % len(CLAP)], (TIN, GREEN_TRIM, RED, "#4a4a54")[k % 4],
               facing, door_w=3.0, gallery=3.0, raised=1.2, tiers=3, rockers=(k % 3 == 1))
    # the boatyard: a shrimp boat on blocks being painted, pirogues, the shed
    y = PADS["boatyard"]
    x0, x1, z0, z1 = BOATYARD
    for bx in (x0 + 6.0, x0 + 14.0, x0 + 22.0):
        b.box([bx, y + 0.8, (z0 + z1) / 2.0], [2.0, 1.6, 2.0], "#6a6a6a")
    b.box([x0 + 14.0, y + 3.2, (z0 + z1) / 2.0], [22.0, 3.2, 6.0], "#f2f0ea")
    b.box([x0 + 14.0, y + 2.2, (z0 + z1) / 2.0 + 3.06], [22.0, 1.0, 0.12], "#2a5a8a", collide=False)
    b.box([x0 + 10.0, y + 6.2, (z0 + z1) / 2.0], [6.0, 2.8, 4.4], "#f2f0ea")
    b.box([x0 + 18.0, y + 9.0, (z0 + z1) / 2.0], [0.4, 8.0, 0.4], "#4a4a4a", material="metal")
    building(b, rect(x1 - 12.0, x1, z0, z1), y, 7.0, "#a89878", roof_colour=TIN,
             doors={"x-": [(z0 + 4.0, z1 - 4.0, y + 5.6)]}, lights=WARM)
    threshold(b, rect(x1 - 12.0, x1, z0, z1), "x-", (z0 + 4.0, z1 - 4.0), y0=y)
    wall_sign(b, x1 - 6.0, y + 6.0, z1 + 0.36, 8.0, 1.0, sign_decal("BOATS", CREAM, INK, 6.0), "z+", CREAM)
    for k in range(3):
        b.box([x0 + 6.0 + k * 7.0, y + 0.35, z1 + 3.0], [2.0, 0.7, 7.0], "#6a4a30", r=[0.0, 0.2 * (k - 1), 0.0],
              collide=False)
    _keep(rect(x0 - 2.0, x1 + 2.0, z0 - 2.0, z1 + 8.0))
    # old pickups parked along the streets
    for k, (px, pz, along) in enumerate(((-100.0, -62.0, 0.0), (40.0, -62.0, 0.0), (-20.0, 116.0, 0.0), (70.0, 116.0, 0.0))):
        if blocked_by(KEEP, px, pz, 2.0) or not off_lines(LANES, px, pz, 5.0, 8.0):
            continue
        py = land.height(px, pz)
        col = ("#8a2a20", "#2a5a8a", "#e8e0c8", "#3a6a3a")[k]
        b.box([px, py + 1.5, pz], [8.0, 1.6, 3.6], col)
        b.box([px + 1.2, py + 3.0, pz], [3.0, 1.4, 3.4], col)
        b.box([px + 2.73, py + 3.0, pz], [0.06, 1.0, 2.8], "#2a3a48", collide=False)
        for wx in (px - 2.6, px + 2.4):
            for wz in (-1.75, 1.75):
                b.cyl([wx, py + 0.7, pz + wz], [1.4, 0.5, 1.4], "#1a1a1a", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        _keep(rect(px - 5.0, px + 5.0, pz - 3.0, pz + 3.0))


def _cemetery(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The cemetery: rows of whitewashed tombs above the ground (in the
    bayou nobody is buried in it), the little chapel, the iron fence, the
    candles lit on the tombs."""
    y = PADS["cemetery"]
    x0, x1, z0, z1 = CEMETERY
    for row in range(3):
        for col in range(7):
            tx = x0 + 8.0 + col * 9.0
            tz = z0 + 10.0 + row * 12.0
            if col == 3 and row == 1:
                continue
            h = rng.uniform(3.0, 5.0)
            b.box([tx, y + h / 2.0, tz], [4.0, h, 6.0], TOMB if (row + col) % 3 else TOMB_DARK)
            b.box([tx, y + h + 0.5, tz], [4.6, 1.0, 6.6], "#d8d4ca")
            b.cone([tx, y + h + 1.8, tz], [2.4, 1.6, 2.4], "#e8e4da", collide=False)
            if (row * 7 + col) % 3 == 0:
                RIGS["candles"].append((tx, y + 0.0, tz - 3.4))
                b.box([tx, y + 0.2, tz - 3.4], [1.4, 0.4, 0.6], "#e8e0d0")
    cx, cz = x0 + 8.0 + 3 * 9.0, z0 + 22.0
    building(b, rect(cx - 4.0, cx + 4.0, cz - 5.0, cz + 5.0), y, 7.0, "#f4f2ea", roof_colour="#4a4a54",
             doors={"z+": [(cx - 1.4, cx + 1.4, y + 5.0)]}, lights=WARM)
    threshold(b, rect(cx - 4.0, cx + 4.0, cz - 5.0, cz + 5.0), "z+", (cx - 1.4, cx + 1.4), y0=y)
    gable(b, rect(cx - 4.0, cx + 4.0, cz - 5.0, cz + 5.0), y + 8.2, "#4a4a54", "z", 3, 1.2, 0.5)
    b.box([cx, y + 13.4, cz - 4.0], [0.4, 3.0, 0.4], "#e8e4dc")
    b.box([cx, y + 14.0, cz - 4.0], [1.8, 0.4, 0.4], "#e8e4dc")
    # the fence: iron railings, a gate in the south side
    for (a, c, d, e) in ((x0, x1, z0, z0), (x0, x0, z0, z1), (x1, x1, z0, z1), (x0, cx - 3.0, z1, z1), (cx + 3.0, x1, z1, z1)):
        if abs(a - c) > 0.1:
            b.box([(a + c) / 2.0, y + 1.6, d], [c - a, 0.2, 0.2], "#2a2a2e", material="metal")
            for k in range(int((c - a) // 2.5) + 1):
                b.box([a + k * 2.5, y + 1.1, d], [0.16, 2.2, 0.16], "#2a2a2e", material="metal")
        else:
            b.box([a, y + 1.6, (d + e) / 2.0], [0.2, 0.2, e - d], "#2a2a2e", material="metal")
            for k in range(int((e - d) // 2.5) + 1):
                b.box([a, y + 1.1, d + k * 2.5], [0.16, 2.2, 0.16], "#2a2a2e", material="metal")
    _keep(rect(x0 - 2.0, x1 + 2.0, z0 - 2.0, z1 + 2.0))


def _ponds(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The crawfish ponds: shallow water over the mud (you wade them), the
    traps' poles sticking up in rows, the shed, a farmer in his boat."""
    y = PADS["ponds"]
    for r in PONDS:
        floor = max(0.6, y - 1.4)
        b.box([(r[0] + r[1]) / 2.0, floor + 0.55, (r[2] + r[3]) / 2.0], [r[1] - r[0] - 0.02, 0.1, r[3] - r[2] - 0.02],
              "#5a7a6a", collide=False, material="glass", alpha=0.8)
        for k in range(int((r[1] - r[0]) // 6.0)):
            for j in range(int((r[3] - r[2]) // 7.0)):
                if (k + j) % 2:
                    continue
                px, pz = r[0] + 3.0 + k * 6.0, r[2] + 3.5 + j * 7.0
                b.box([px, floor + 1.0, pz], [0.16, 2.0, 0.16], "#c8c8c8", collide=False)
        RIGS.setdefault("crawboat", []).append(((r[0] + 4.0, floor + 0.6, (r[2] + r[3]) / 2.0),
                                                (r[1] - 4.0, floor + 0.6, (r[2] + r[3]) / 2.0)))
    shed = rect(-238.0, -214.0, 192.0, 200.0)
    building(b, shed, y, 6.0, "#b8a888", roof_colour=TIN, doors={"z-": [(-230.0, -222.0, y + 5.0)]}, lights=WARM)
    threshold(b, shed, "z-", (-230.0, -222.0), y0=y)
    wall_sign(b, -226.0, y + 5.4, 191.64, 10.0, 1.0, sign_decal("CRAWFISH", RED, "#ffffff", 8.0), "z-", RED)
    _keep(rect(-336.0, -206.0, 188.0, 248.0))


def _bait_shop(b: ArenaArea, land: Land) -> None:
    y = PADS["bait"]
    _house(b, BAIT, y, 8.0, "#d8e4f0", TIN, "x-", door_w=3.6, sign="BAIT", gallery=3.0, raised=1.4)
    RIGS["neon"].append((BAIT[0] - 0.75, y + 1.4 + 8.0 - 0.85, (BAIT[2] + BAIT[3]) / 2.0, 4.0, 1.2, "#7affd8"))


def _showboat(b: ArenaArea, land: Land) -> None:
    """The showboat moored on Lake Fifolet: a white paddle steamer, two
    decks of cabins with galleries round them, the pilot house, twin
    stacks, the paddle wheel at her stern (the client turns it), her
    gangway to the shore -- and stairs up from her bow to the top deck,
    the best lookout on the east bank."""
    x0, x1, z0, z1 = SHOWBOAT
    hull = 1.6
    b.box([(x0 + x1) / 2.0, (WATER_TOP - 2.0 + hull) / 2.0, 0.0], [x1 - x0, hull - WATER_TOP + 2.0, z1 - z0],
          "#f2f0ea")
    b.box([(x0 + x1) / 2.0, hull - 0.6, z1 + 0.06], [x1 - x0, 0.6, 0.12], RED, collide=False)
    b.box([(x0 + x1) / 2.0, hull - 0.6, z0 - 0.06], [x1 - x0, 0.6, 0.12], RED, collide=False)
    deck2, deck3 = hull + 6.0 + 1.2, hull + 6.0 + 1.2 + 5.0 + 1.2
    c1 = rect(x0 + 14.0, x1 - 8.0, z0 + 3.0, z1 - 3.0)
    c2 = rect(x0 + 26.0, x1 - 14.0, z0 + 5.0, z1 - 5.0)
    for area, fy, h in ((c1, hull, 6.0), (c2, deck2, 5.0)):
        building(b, area, fy, h, "#f4f2ea", roof=False, doors={"x-": [(-2.0, 2.0, fy + h - 1.0)]},
                 windows={"z-": [(area[0] + 3.0, area[1] - 3.0, fy + 1.6, fy + h - 1.4)],
                          "z+": [(area[0] + 3.0, area[1] - 3.0, fy + 1.6, fy + h - 1.4)]}, glass=True, lights="")
    slab(b, rect(x0 + 14.0, x1 - 8.0, z0 + 0.8, z1 - 0.8), deck2, 1.2, "#e8e4dc")
    slab(b, rect(x0 + 26.0, x1 - 14.0, z0 + 3.0, z1 - 3.0), deck3, 1.2, "#e8e4dc")
    for (a, c, za, top) in ((x0 + 14.0, x1 - 8.0, (z1 - z0) / 2.0 - 1.0, deck2), (x0 + 26.0, x1 - 14.0, (z1 - z0) / 2.0 - 3.2, deck3)):
        for side in (-1.0, 1.0):
            b.box([(a + c) / 2.0, top + 0.6, side * za], [c - a, 1.2, 0.3], "#f4f2ea")
        RIGS["lights"].append(((a + 0.5, top - 0.8, z1 - 1.0), (c - 0.5, top - 0.8, z1 - 1.0)))
    b.box([x1 - 8.3, deck2 + 0.6, 0.0], [0.3, 1.2, z1 - z0 - 1.6], "#f4f2ea")
    # the stairs up from the bow
    flight(b, "x", x0 + 2.0, x0 + 14.0, 3.0, 6.0, hull, deck2, "#f2f0ea", fill=hull)
    flight(b, "x", x0 + 14.4, x0 + 26.0, -6.0, -3.0, deck2, deck3, "#f2f0ea", fill=deck2)
    # the white rail round the main deck, red trim, the wheel's housing
    for side in (-1.0, 1.0):
        b.box([(x0 + x1) / 2.0 + 4.0, hull + 0.6, side * ((z1 - z0) / 2.0 - 0.2)], [x1 - x0 - 8.0, 1.2, 0.3], "#f4f2ea")
        b.box([(x0 + x1) / 2.0, deck2 - 0.6, side * ((z1 - z0) / 2.0 - 0.8)], [28.0, 0.5, 0.2], RED, collide=False)
    for side in (-1.0, 1.0):
        b.box([x1 + 3.2, hull + 3.6, side * 6.8], [7.0, 7.2, 0.5], "#f4f2ea")
    b.box([x1 + 3.2, hull + 7.6, 0.0], [7.0, 0.6, 14.1], RED)
    # the pilot house and the stacks
    b.box([x0 + 31.0, deck3 + 2.0, 0.0], [5.0, 4.0, 5.0], "#f4f2ea")
    b.box([x0 + 31.0, deck3 + 4.3, 0.0], [5.6, 0.6, 5.6], RED)
    for side in (-1.0, 1.0):
        b.cyl([x1 - 18.0, deck3 + 6.0, side * 3.0], [1.8, 12.0, 1.8], "#2a2a2a")
        b.cyl([x1 - 18.0, deck3 + 12.4, side * 3.0], [2.6, 0.8, 2.6], GOLD, material="metal")
        RIGS["smoke"].append((x1 - 18.0, deck3 + 12.8, side * 3.0, 0.15, 16.0))
    wall_sign(b, (x0 + x1) / 2.0 + 5.0, hull + 2.6, z1 - 3.0 + 0.36, 14.0, 1.4,
              sign_decal("BELLE FIFOLET", "#f2f0ea", RED, 14.0 / 1.4), "z+", "#f2f0ea")
    # the gangway to the shore
    sy = PADS["showshore"]
    slab(b, rect(LAKE[0] - 4.0, x0 + 1.0, -2.0, 2.0), max(hull, sy) + 0.3, 0.5, "#8a6a48")
    # her mooring piles, driven into the lake bed
    for px in (x0 + 6.0, x1 - 10.0):
        for side in (-1.0, 1.0):
            b.cyl([px, (FLOOR_Y + 2.6) / 2.0, side * (z1 + 1.2)], [1.1, 2.6 - FLOOR_Y, 1.1], "#4a3828")
    RIGS["paddle"] = (x1 + 3.2, hull + 2.6, 0.0)
    b.mark("perch", x0 + 36.0, deck3, 0.0)
    _keep(rect(LAKE[0] - 14.0, x1 + 8.0, z0 - 2.0, z1 + 2.0))


def _lighthouse(b: ArenaArea, land: Land) -> None:
    """Fifolet Light on the lake's east shore: a squat white tower, its
    lamp room, a stair round the outside to the gallery."""
    x, z = LIGHT
    y = PADS["light"]
    b.cyl([x, y + 8.0, z], [6.0, 16.0, 6.0], "#f2f0ea")
    b.cyl([x, y + 10.0, z], [6.1, 2.0, 6.1], RED)
    slab(b, rect(x - 4.4, x + 4.4, z - 4.4, z + 4.4), y + 16.6, 0.6, "#3a3a3a")
    b.cyl([x, y + 18.4, z], [3.0, 3.0, 3.0], "#ffe8a0", material="neon")
    b.cone([x, y + 21.0, z], [4.0, 2.2, 4.0], RED, collide=False)
    RIGS["beam"] = (x, y + 18.4, z)
    flight(b, "z", z + 3.2 + 14.0, z + 3.2, x + 4.4, x + 7.4, y, y + 16.6, "#6a6a6a", fill=y)
    b.mark("perch", x + 2.4, y + 16.6, z - 2.4)
    _keep(rect(x - 6.0, x + 8.0, z - 6.0, z + 19.0))


def _fish_camps(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The fish camps on their stilts along the south marsh, each with its
    dock; a shrimp boat tied up; the airboats out on the marsh."""
    for k, (x, z) in enumerate(CAMPS):
        y = PADS["camp%d" % k]
        area = rect(x - 6.0, x + 6.0, z - 4.0, z + 4.0)
        _house(b, area, y, 7.0, CLAP[(k + 2) % len(CLAP)], TIN, "z-", door_w=3.0, gallery=3.0, raised=3.0, tiers=3)
        b.box([x + 8.0, y + 0.3, z - 2.0], [6.0, 0.6, 2.0], "#8a6a48")
    RIGS["shrimper"] = (360.0, 1.2, 228.0)
    b.box([360.0, 1.2, 228.0], [18.0, 2.4, 6.0], "#f2f0ea")
    b.box([356.0, 4.0, 228.0], [6.0, 3.2, 4.0], "#f2f0ea")
    b.box([360.0, 2.0, 231.06], [18.0, 0.5, 0.12], "#2a5a8a", collide=False)
    _keep(rect(348.0, 372.0, 222.0, 234.0))
    RIGS["airboats"] = [(250.0, 1.0, 228.0, 30.0), (310.0, 1.0, 236.0, 24.0)]


def _treasure(b: ArenaArea, land: Land) -> None:
    """Lafitte's tree: an old cypress far out in the north-east corner with
    an X cut in its bark -- and something under it that glints."""
    x, z = TREASURE
    y = PADS["treasure"]
    _cypress(b, x, z, y, 1.2)
    wall_sign(b, x - 1.66, y + 3.0, z, 1.4, 1.4, sign_decal("X", "#6a5040", "#2a1a10", 1.0), "x-", "#6a5040")
    b.box([x - 4.0, y + 0.4, z + 2.0], [2.4, 0.8, 1.6], "#5a3a22")
    b.box([x - 4.0, y + 0.9, z + 2.0], [2.5, 0.2, 1.7], GOLD, material="metal")
    RIGS["treasure"] = (x - 4.0, y + 1.2, z + 2.0)
    _keep(rect(x - 7.0, x + 4.0, z - 4.0, z + 5.0))


def _oaks(b: ArenaArea, rng: random.Random, land: Land) -> None:
    for k, (x, z, s) in enumerate(OAKS):
        if blocked_by(KEEP, x, z, 2.0):
            continue
        _live_oak(b, x, z, PADS["oak%d" % k], s, rng)
        _keep(rect(x - 3.0, x + 3.0, z - 3.0, z + 3.0))
        if k == SWING_OAK:
            RIGS["swing"] = (x + 6.0, PADS["oak%d" % k] + 10.0, z)


def _swamp(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """Cypress all along the bayou's banks and standing out in the water,
    the swamp on the east side thick with them, the boardwalk through it
    to Belle Isle; frogs, fireflies, herons."""
    for r in CHANNEL + [LAKE]:
        for k in range(int((r[3] - r[2]) // 16.0)):
            z = r[2] + 8.0 + k * 16.0 + rng.uniform(-3.0, 3.0)
            for x in (r[0] - rng.uniform(3.0, 7.0), r[1] + rng.uniform(3.0, 7.0)):
                if _deep(x, z, 1.0) or blocked_by(KEEP, x, z, 3.0) or not off_lines(LANES, x, z, 3.0, 9.0):
                    continue
                _cypress(b, x, z, land.height(x, z), rng.uniform(0.8, 1.2))
                _keep(rect(x - 2.0, x + 2.0, z - 2.0, z + 2.0))
            if rng.random() < 0.35:
                x = rng.uniform(r[0] + 6.0, r[1] - 6.0)
                if not off_lines(LANES, x, z, 3.0, 16.0) or abs(z - FOOTBRIDGE_Z) < 12.0 or \
                        _in(SHOWBOAT, x, z, 8.0):
                    continue
                _cypress(b, x, z, WATER_TOP, rng.uniform(0.8, 1.1), wet=True)
    # the east swamp
    def place(x: float, z: float) -> bool:
        if _deep(x, z, 4.0) or blocked_by(KEEP, x, z, 3.0) or not off_lines(LANES, x, z, 3.0, 10.0):
            return False
        _cypress(b, x, z, land.height(x, z), rng.uniform(0.8, 1.3))
        _keep(rect(x - 2.0, x + 2.0, z - 2.0, z + 2.0))
        return True
    scatter(rng, rect(190.0, 395.0, -245.0, 245.0), 46, 900, lambda x, z: True, place)
    # the boardwalk from the Belle Isle ferry landing out through the swamp
    y = 2.4
    for k, (x0, x1, z0, z1) in enumerate(((200.0, 232.0, -196.0, -192.0), (228.0, 232.0, -236.0, -196.0),
                                          (232.0, 286.0, -236.0, -232.0))):
        top = max(land.highest(rect(x0, x1, z0, z1)) + 0.4, y)
        slab(b, rect(x0, x1, z0, z1), top, top - 0.3, "#8a6a48", studs=True)
        _keep(rect(x0 - 2.0, x1 + 2.0, z0 - 2.0, z1 + 2.0))
    RIGS["fireflies"] += [(160.0, 4.0, -40.0), (150.0, 4.0, 40.0), (260.0, 5.0, -200.0), (220.0, 5.0, 120.0),
                          (-246.0, 6.0, 0.0), (300.0, 4.0, 80.0), (-90.0, 6.0, 0.0), (340.0, 5.0, 200.0)]
    RIGS["frogs"] += [(128.0, WATER_TOP, -40.0), (176.0, WATER_TOP, 34.0), (240.0, WATER_TOP, -50.0)]
    RIGS["herons"] += [(186.0, land.height(186.0, -40.0), -40.0), (-300.0, land.height(-300.0, 218.0), 218.0),
                       (232.0, land.height(232.0, 50.0), 50.0)]


# ================================================================== scatter
def _scatter(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """Palmettos and cattails, the odd stump, old pirogues pulled up on
    the bank, and the cypress and oaks out on the higher ground."""
    hx, hz = HALF

    def free(x: float, z: float, r: float, margin: float = 10.0) -> bool:
        return not blocked_by(KEEP, x, z, r) and off_lines(LANES, x, z, r, margin) and not _deep(x, z, r + 2.0) and \
            abs(x) < hx - 6.0 and abs(z) < hz - 6.0

    def palmetto(x: float, z: float) -> bool:
        y = land.height(x, z)
        for k in range(5):
            a = k * 1.26 + x
            b.box([x + math.cos(a) * 0.9, y + 1.0, z + math.sin(a) * 0.9], [2.4, 0.1, 1.0], "#3e6a3a",
                  r=[0.0, -a, 0.5], collide=False)
        b.sphere([x, y + 0.4, z], [1.6, 0.8, 1.6], "#4a6a3a", collide=False)
        return True
    scatter(rng, rect(-hx, hx, -hz, hz), 120, 1200, lambda x, z: free(x, z, 1.5, 7.0), palmetto)

    def cattails(x: float, z: float) -> bool:
        if not _deep(x, z, 9.0) and not any(_in(r, x, z, 6.0) for r in PONDS):
            return False
        y = land.height(x, z)
        for k in range(4):
            px, pz = x + (k % 2) * 0.8, z + (k // 2) * 0.8
            b.box([px, y + 1.6, pz], [0.12, 3.2, 0.12], "#6a8a4a", collide=False)
            b.box([px, y + 3.0, pz], [0.36, 1.0, 0.36], "#6a4a2a", collide=False)
        return True
    scatter(rng, rect(-hx, hx, -hz, hz), 70, 2400, lambda x, z: free(x, z, 1.0, 6.0), cattails)

    def tree(x: float, z: float) -> bool:
        y = land.height(x, z)
        if x > 120.0:
            return False
        if rng.random() < 0.6:
            _cypress(b, x, z, y, rng.uniform(0.8, 1.1))
        else:
            b.cyl([x, y + 2.5, z], [1.2, 5.0, 1.2], "#5a4a3a")
            b.sphere([x, y + 7.0, z], [9.0, 5.0, 9.0], OAK_LEAF, collide=False)
            RIGS["moss"].append((x + 3.2, y + 4.6, z, 3.4))
        _keep(rect(x - 2.5, x + 2.5, z - 2.5, z + 2.5))
        return True
    scatter(rng, rect(-hx, hx, -hz, hz), 44, 1200, lambda x, z: free(x, z, 3.5), tree)

    for k in range(6):
        x, z = rng.uniform(-200.0, 120.0), rng.uniform(-220.0, 220.0)
        if not free(x, z, 3.0):
            continue
        y = land.height(x, z)
        b.box([x, y + 0.5, z], [8.0, 1.0, 2.2], "#5a4a32", r=[0.0, rng.uniform(0.0, 3.0), 0.0])
        _keep(rect(x - 4.0, x + 4.0, z - 4.0, z + 4.0))


# ==================================================================== edge
def _edge(b: ArenaArea, rng: random.Random) -> None:
    """Cypress swamp all round: a wall of trunks and crowns, moss hanging
    off them; beyond it the marsh going on to the horizon, the moon coming
    up out of it in the east."""
    hx, hz, m = b.half_x, b.half_z, b.margin
    land = LAND["land"]
    rim(b, land.height, rng, ["#2e3226", "#3a3e2e", "#34482e"], cap="#3a5230", trees=None, rise=12.0, spread=6.0,
        step=28.0, keep=KEEP)
    # the swamp going on beyond: cypress on cypress, flat crowns against
    # the sky, the moss trailing
    for side in ("z-", "z+", "x-", "x+"):
        along_x = side in ("z-", "z+")
        span = 2 * ((hx if along_x else hz) + m) + 120.0
        sign = -1.0 if side.endswith("-") else 1.0
        for i in range(int(span // 18)):
            u = -span / 2.0 + (i + 0.5) * span / int(span // 18) + rng.uniform(-5.0, 5.0)
            d = (hz if along_x else hx) + m + rng.uniform(6.0, 60.0)
            px, pz = (u, sign * d) if along_x else (sign * d, u)
            sc = rng.uniform(1.6, 2.6)
            top = rng.uniform(20.0, 34.0)
            b.box([px, top / 2.0, pz], [1.4 * sc, top, 1.4 * sc], "#3a3026", collide=False, r=[0.0, 0.3, 0.0])
            b.sphere([px, top, pz], [9.0 * sc, 2.6 * sc, 8.0 * sc], ("#2e4630", "#36502e", "#3e5434")[i % 3],
                     collide=False, r=[0.0, i * 0.4 + 0.1, 0.0])
            b.box([px + 3.0 * sc, top - 4.0, pz], [0.6, 6.0, 0.2], "#7a8a72", collide=False, r=[0.0, 0.5, 0.0])
    b.sphere([hx + m + 900.0, 140.0, -200.0], [110.0, 110.0, 110.0], "#fff4d8", material="neon", collide=False,
             r=[0.0, 0.1, 0.0])


# ==================================================================== rigs
def _hgrid(b: ArenaArea, land: Land, x0: float, x1: float, z0: float, z1: float, step: float = 5.0) -> dict:
    nx = int(round((x1 - x0) / step)) + 1
    nz = int(round((z1 - z0) / step)) + 1
    h = [round(land.height(x0 + i * step, z0 + j * step), 1) for j in range(nz) for i in range(nx)]
    wx, _y, wz = b.at(x0, 0.0, z0)
    return {"x0": wx, "z0": wz, "s": step, "nx": nx, "nz": nz, "h": h}


def _rigs(b: ArenaArea, land: Land) -> None:
    wind = [0.3, 0.2]
    yaw = math.atan2(-wind[0], -wind[1])
    b.rig("rr_weather", 0.0, 0.0, 0.0, weather="mist", wind=wind)
    for x, y, z, rate, h in RIGS["smoke"]:
        b.rig("rr_smoke", x, y, z, wind=wind, rate=rate, h=h, size=1.2, colour="#c8c8d0")
    if RIGS.get("clock"):
        (x, y, z), fyaw, r = RIGS["clock"]
        b.rig("rr_clock", x, y, z, yaw=fyaw, tilt=0.0, r=r)
    if RIGS.get("vane"):
        x, y, z = RIGS["vane"]
        b.rig("rr_vane", x, y, z, yaw=yaw)
    for a, q in RIGS["lights"]:
        b.rig("rr_lights", a[0], a[1], a[2], q=list(q), n=14, sag=0.7,
              colours=["#ffd27a", "#ff8ad8", "#8ad0ff", "#ffe8a0", "#a8ff8a"])
    # the moss, in batches of hanging strands
    moss = RIGS["moss"]
    for k in range(0, len(moss), 24):
        batch = [b.at(x, y, z) + [round(l, 2)] for x, y, z, l in moss[k:k + 24]]
        cx = sum(p[0] for p in batch) / len(batch)
        cz = sum(p[2] for p in batch) / len(batch)
        b.rig("bayou_moss", cx - b.ox, 0.0, cz - b.oz, strands=batch, seed=k)
    for k, (x, y, z) in enumerate(RIGS["fireflies"]):
        b.rig("bayou_fireflies", x, y, z, r=30.0, n=40, seed=k)
    for k, (x, y, z) in enumerate(RIGS["frogs"]):
        b.rig("bayou_frogs", x, y, z, n=3, seed=k)
    for k, (x, y, z) in enumerate(RIGS["herons"]):
        b.rig("bayou_heron", x, y, z, seed=k)
    for k, (x, y, z) in enumerate(RIGS["candles"]):
        b.rig("bayou_candle", x, y, z, seed=k)
    for k, (x, y, z, w, h, c) in enumerate(RIGS["neon"]):
        b.rig("bayou_neon", x, y, z, w=w, h=h, colour=c, seed=k)
    for k, (x, y, z, fyaw) in enumerate(RIGS["rockers"]):
        b.rig("bayou_rocker", x, y, z, yaw=fyaw, seed=k)
    if RIGS.get("bell"):
        x, y, z = RIGS["bell"]
        b.box([x, y + 1.6, z], [2.4, 3.2, 2.4], "#f2f0ea")
        b.box([x, y + 3.4, z], [3.0, 0.4, 3.0], RED)
    if RIGS.get("band"):
        a, q, spots = RIGS["band"]
        b.rig("bayou_band", a[0], a[1], a[2], q=list(q),
              spots=[b.at(x, y, z) + [face, who] for x, y, z, face, who in spots])
    if RIGS.get("paddle"):
        x, y, z = RIGS["paddle"]
        b.rig("bayou_paddle", x, y, z, r=5.0, w=12.0)
    if RIGS.get("beam"):
        x, y, z = RIGS["beam"]
        b.rig("bayou_beam", x, y, z)
    if RIGS.get("swing"):
        x, y, z = RIGS["swing"]
        b.rig("bayou_swing", x, y, z, len=6.4)
    if RIGS.get("treasure"):
        x, y, z = RIGS["treasure"]
        b.rig("bayou_treasure", x, y, z)
    if RIGS.get("shrimper"):
        x, y, z = RIGS["shrimper"]
        b.rig("bayou_shrimper", x, y, z)
    for k, (x, y, z, r) in enumerate(RIGS.get("airboats", [])):
        b.rig("bayou_airboat", x, y, z, r=r, seed=k)
    for k, (a, q) in enumerate(RIGS.get("crawboat", [])):
        b.rig("bayou_crawboat", a[0], a[1], a[2], q=list(q), seed=k)
    # the gators: in the bayou's reaches and the lake
    for k, (x, z, w, d) in enumerate(((150.0, -150.0, 30.0, 80.0), (155.0, 30.0, 34.0, 40.0), (150.0, 150.0, 30.0, 70.0),
                                      (282.0, -40.0, 70.0, 26.0), (290.0, 40.0, 60.0, 26.0))):
        b.rig("bayou_gators", x, WATER_TOP, z, w=w, d=d, n=2, seed=k)
    b.rig("bayou_pirogue", 152.0, WATER_TOP, 0.0, half=200.0)
    b.rig("bayou_feufollet", 362.0, land.height(362.0, 90.0) + 3.0, 90.0, ground=_hgrid(b, land, 330.0, 395.0, 60.0, 120.0))
    for k, (a, q, role) in enumerate(RIGS["folk"]):
        b.rig("bayou_folk", a[0], a[1], a[2], q=list(q), role=role, seed=k)
    lx0, _y, lz0 = b.at(LAKE[0], 0.0, LAKE[2])
    lx1, _y, lz1 = b.at(LAKE[1], 0.0, LAKE[3])
    b.rig("bayou_moonlight", 0.0, 0.0, 0.0, lake=[lx0, lx1, lz0, lz1], water=WATER_TOP)
