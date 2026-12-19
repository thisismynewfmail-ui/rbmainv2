"""Fire Mountain -- a sugar plantation railroad on the green skirts of an
island volcano, on a bright trade-wind morning: cane fields rolling down
to the sea, the mill's chimney smoking, the surf on the reef -- and the
mountain smoking too, its lava pouring down a stone channel to a
diverter that sends it across one line or the other.

Layout (north is -z: up the mountain; south is the sea)::

    z -250  the volcano: the lava fall into the head of the channel
            MAUKA YARD (lane a)   lava fields   the DIVERTER   lava fields   LAVA POINT (lane b end),
            the lava tube, nene     \\  west channel   east channel  //      the observatory
            ohia forest               \\ (crosses lane a)  (lane b) //   steam vents
    z    0  the temple   the manager's house  -X- LEHUA MILL camp, the store    the cane train loop
            PANIOLO RANCH (lane b)   cane fields, the cane train      cane fields   SUGAR WHARF (lane a end)
    z +250  the beach: the luau, outrigger canoes, the surf, the black sand cove, the light  -- the sea

The twist (``lava``): every minute or so the volcano erupts and the lava
runs down the channel to the diverter; its gate sends it down the west
branch, across lane a, or the east branch, across lane b, and the line it
crosses is cut while the lava runs over it.  Hold E at the diverter's
wheel to swing the gate: both companies fight to keep it pointed at the
other line.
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
SKY = {"top": "#3a7ad8", "horizon": "#d8eef8", "sun": [0.45, 0.62, 0.35], "clouds": 0.9, "tint": "#fff4e0"}
AMBIENT = "#a8b8a8"
GROUND = "#4e9a3a"
FOG = 900.0

# --------------------------------------------------------------- palette
GRASS = "#5aa83e"
CANE = "#7ac84a"
CANE_DARK = "#5aa83a"
RED_DIRT = "#a8542e"
BASALT = "#2e2a28"
BASALT_LIGHT = "#4a4440"
CRUST = "#3a3230"
SAND = "#e8d8a8"
BLACK_SAND = "#3a3634"
OHIA = "#3e7a3a"
LEHUA = "#e03a2a"
PALM = "#3a8a3a"
TRUNK = "#8a7058"
TIN = "#a8aeb2"
CREAM = "#f2ead8"
INK = "#2a2420"
RED = "#b8322a"
TEAL = "#2a8a8a"
PASTEL = ("#f2e0c0", "#c8e8d8", "#f0d0c8", "#d0e0f0", "#f8f0b0", "#e8d0e8")
SEA = "#2a7aa8"

# ----------------------------------------------------------------- lanes
WAY = [(-372.0, -150.0), (-272.0, -150.0), (-160.0, -100.0), (-60.0, -36.0), (60.0, 36.0), (160.0, 100.0),
       (272.0, 150.0), (372.0, 150.0)]
TOWN = 6.0
PROFILE_X = [(-400.0, 0.0), (-300.0, 0.0), (-250.0, 2.5), (-190.0, 5.0), (-120.0, 6.0), (-60.0, TOWN), (60.0, TOWN),
             (120.0, 6.0), (190.0, 5.0), (250.0, 3.5), (300.0, 3.0), (400.0, 3.0)]


def _profile(x: float) -> float:
    for (x0, y0), (x1, y1) in zip(PROFILE_X, PROFILE_X[1:]):
        if x <= x1:
            k = 0.0 if x1 <= x0 else max(0.0, (x - x0) / (x1 - x0))
            return y0 + (y1 - y0) * k
    return PROFILE_X[-1][1]


LANE_A = [(round(x, 4), round(z, 4)) for x, z in densify(fillet(WAY, radius=60.0, step=4.0), 6.0)]
YS = [round(_profile(x), 3) for x, _z in LANE_A]
LANE_B = mirror(LANE_A)
LANES = (LANE_A, LANE_B)
LANE_OF = {"a": LANE_A, "b": LANE_B}
TOTAL = rails.length(LANE_A)
END_Y = PROFILE_X[-1][1]

# -------------------------------------------------------------- the lava
VENT = (0.0, -246.0)
FORK = (0.0, -192.0)
MAIN = [VENT, (0.0, -220.0), FORK]
WEST = [FORK, (-40.0, -178.0), (-80.0, -160.0), (-118.0, -132.0), (-142.0, -100.0), (-154.0, -70.0), (-160.0, -46.0)]
EAST = [(-x, z) for x, z in WEST]
HALF_CH = 5.0
GATE = (0.0, -174.0)            # the diverter's wheel, south of the fork between the branches
POOLS = [(-162.0, -36.0), (162.0, -36.0)]

# ------------------------------------------------------------ the sea
SEA_Z = 222.0                   # the shore: deep water south of it
SEA_RECT = rect(-400.0, 400.0, SEA_Z, 250.0)
WATER_TOP = -0.6
FLOOR_Y = -12.0
DEEP_Y = -72.0
DROWN_Y = -4.0
BEACH_Z = 196.0                 # the sand starts here

# ------------------------------------------------------------ the places
MILL = rect(-34.0, 34.0, -122.0, -88.0)
CHIMNEY = (26.0, -130.0)
STORE = rect(70.0, 96.0, -14.0, 14.0)
TEMPLE = rect(-102.0, -76.0, -14.0, 14.0)
MANAGER = rect(-150.0, -118.0, 34.0, 58.0)
CAMP = [(rect(-58.0 + k * 22.0, -42.0 + k * 22.0, 70.0, 88.0), "z-") for k in range(6)] + \
       [(rect(-46.0 + k * 22.0, -30.0 + k * 22.0, 104.0, 122.0), "z+") for k in range(5)]
SHAVE = (40.0, -40.0)
OBSERVATORY = rect(300.0, 330.0, -110.0, -84.0)
WHARF = rect(301.0, 317.0, 196.0, 250.0)
LIGHT = (380.0, 206.0)
LUAU = (-90.0, 208.0)
COVE = (150.0, 210.0)
RANCH = rect(-330.0, -260.0, 186.0, 216.0)
TUBE = (-250.0, -214.0)
LOI = [(i, j) for i in range(3) for j in range(3)]   # the taro patches below the west falls (column, row)
LOI_X0, LOI_Z0 = -395.0, -45.0  # their north-west corner (each 15 square, three land cells)
PASTURE = (-340.0, 86.0)        # the cattle's pasture, and its monkeypod tree
HOME = (300.0, 92.0)            # home plate of the camp's ball field; the diamond runs off north-east
LOOP_C = (190.0, 40.0)          # the cane train's loop
LOOP_R = 34.0
FIRE_X = 232.0                  # the cane fire's line across the field it is burning
FIELDS = [rect(-270.0, -190.0, -60.0, 60.0), rect(-110.0, -30.0, 140.0, 186.0), rect(30.0, 110.0, 140.0, 186.0),
          rect(200.0, 290.0, -50.0, 0.0), rect(150.0, 230.0, 100.0, 140.0)]
BANYAN = (0.0, 44.0)            # the great banyan by the camp
FLUME = [(236.0, -244.0), (160.0, -200.0), (100.0, -160.0), (48.0, -114.0)]
TANK = (48.0, -114.0)           # the mill's water tank, where the flume ends
MENEHUNE = (-206.0, -226.0)     # (somebody's wall up in the ohia)
SPATTER = [(-110.0, -215.0), (130.0, -222.0), (250.0, -205.0)]
VENTS = [(200.0, -180.0), (60.0, -150.0), (-160.0, -190.0)]
FALLS = [(-1.0, -20.0), (-1.0, 70.0), (1.0, 20.0)]
DEPOTS = (("a", 0.40, 1.0, "CAMP 3", 1, RED),
          ("a", 0.77, -1.0, "MAKAI CROSSING", 2, TEAL),
          ("b", 0.40, -1.0, "CAMP 5", 1, TEAL),
          ("b", 0.77, 1.0, "MAUKA CROSSING", 2, RED))
COAL = ((-250.0, -24.0), (-250.0, 24.0), (128.0, -10.0), (128.0, 10.0))
LEVER_SPOTS = {"a": ((0.22, 1.0), (0.60, -1.0)), "b": ((0.22, -1.0), (0.60, 1.0))}

KEEP: list = []
BASES: dict = {}
RIGS: dict = {}
LAND: dict = {}
PADS: dict = {}


def build(b: ArenaArea) -> None:
    rng = random.Random(0xF1E0)
    del KEEP[:]
    BASES.clear()
    RIGS.clear()
    PADS.clear()
    for key in ("smoke", "lights", "folk", "palms", "steam", "torches", "chickens", "spatter", "vents", "falls",
                "firesmoke", "fireline"):
        RIGS[key] = []
    land = _land()
    LAND["land"] = land

    def channel(pts):
        return [b.at(x, land.height(x, z), z) for x, z in densify(pts, 6.0)]
    b.extra.update({
        "accent": "#ff7a2a", "twist": "lava",
        "lanes": {"a": world_lane(b, LANE_A, YS), "b": world_lane(b, LANE_B, YS)},
        "names": {"a": "the Mauka line", "b": "the Makai line"},
        "lava": {"main": channel(MAIN), "half": HALF_CH, "name": "the diverter", "start": 0,
                 "gate": b.at(GATE[0], PADS["gate"] + 1.2, GATE[1]),
                 "fork": b.at(FORK[0], land.height(*FORK), FORK[1]),
                 "branches": [{"path": channel(WEST), "lane": "a", "name": "the west channel"},
                              {"path": channel(EAST), "lane": "b", "name": "the east channel"}],
                 "pools": [b.at(x, land.height(x, z), z) for x, z in POOLS]},
        "drown_y": DROWN_Y, "drown_what": "the sea",
    })
    ground(b, GRASS, soil="#5a3a26", holes=[rect(-HALF[0] - b.margin, HALF[0] + b.margin, SEA_Z, HALF[1] + b.margin)])
    land.build(b, GRASS)
    _sea(b, rng)
    _tracks(b)
    start_yard(b, "a", LANE_A, 1.0, "MAUKA YARD", RED, KEEP, sign_bg=CREAM, sign_fg=INK)
    start_yard(b, "b", LANE_B, -1.0, "MAKAI YARD", TEAL, KEEP, sign_bg=CREAM, sign_fg=INK)
    terminus(b, "a", LANE_A, -1.0, "SUGAR WHARF", RED, KEEP, base=END_Y, sign_bg=CREAM, sign_fg=INK,
             house=_terminus_house)
    terminus(b, "b", LANE_B, 1.0, "LAVA POINT", TEAL, KEEP, base=END_Y, sign_bg=CREAM, sign_fg=INK,
             house=_terminus_house)
    common.place_depots(b, DEPOTS, LANE_OF, BASES, KEEP)
    levers_at(b, land, LANE_OF, LEVER_SPOTS, KEEP)
    common.place_coal(b, COAL, BASES, rng, KEEP)
    _channels(b, land)
    _diverter(b, land)
    _vent(b, land)
    _mill(b, rng, land)
    _flume(b, land)
    _store(b, land)
    _temple(b, land)
    _manager(b, rng, land)
    _camp(b, rng, land)
    _banyan(b, rng, land)
    _shave_ice(b, land)
    _observatory(b, land)
    _wharf(b, rng, land)
    _lighthouse(b, land)
    _luau(b, rng, land)
    _cove(b, rng, land)
    _ranch(b, rng, land)
    _taro(b, rng, land)
    _pasture(b, rng, land)
    _ballfield(b, land)
    _lava_tube(b, land)
    _cane_loop(b, land)
    _menehune(b, land)
    _lava_fields(b, rng, land)
    _walls(b, land)
    _fields(b, rng, land)
    _scatter(b, rng, land)
    telegraph(b, LANE_A, -1.0, ground=land.height, skip=_blocked)
    telegraph(b, LANE_B, 1.0, ground=land.height, skip=_blocked)
    _edge(b, rng)
    _rigs(b, land)
    for x, z, name in ((-350, -150, "Mauka Yard"), (-350, 150, "Makai Yard"), (FORK[0], FORK[1], "the diverter"),
                       (-130, -120, "the west channel"), (130, -120, "the east channel"), (0, 0, "the junction"),
                       (0, -105, "Lehua Mill"), (83, 0, "the store"), (-89, 0, "the temple"),
                       (-134, 46, "the manager's house"), (0, 96, "the camp"), (SHAVE[0], SHAVE[1], "the shave ice stand"),
                       (315, -97, "the observatory"), (308, 223, "the sugar wharf"), (LIGHT[0], LIGHT[1], "the light"),
                       (LUAU[0], LUAU[1], "the luau"), (COVE[0], COVE[1], "the black sand cove"),
                       (-295, 200, "the paniolo ranch"), (TUBE[0], TUBE[1], "the lava tube"),
                       (LOOP_C[0], LOOP_C[1], "the cane train"), (0, 240, "the reef"), (330, -150, "Lava Point"),
                       (330, 150, "Sugar Wharf station"), (-230, 0, "the cane fields"),
                       (-372, -22, "the taro patches"), (320, 72, "the ball field"), (BANYAN[0], BANYAN[1], "the banyan"),
                       (PASTURE[0], PASTURE[1], "the monkeypod"), (150, -195, "the flume"),
                       (SPATTER[1][0], SPATTER[1][1], "the spatter cone")):
        b.landmark(float(x), float(z), name)
    b.camera(-40.0, 40.0, -120.0, 0.0, 14.0, -190.0)
    b.camera(-60.0, 30.0, 50.0, 0.0, 8.0, -20.0)
    b.camera(100.0, 40.0, -60.0, 150.0, 8.0, -100.0)
    b.camera(0.0, 30.0, 150.0, -90.0, 2.0, 210.0)


def _keep(area) -> None:
    KEEP.append(area)


def _near_lava(x: float, z: float, pad: float = 0.0) -> bool:
    for pts in (MAIN, WEST, EAST):
        for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
            dx, dz = x1 - x0, z1 - z0
            seg = dx * dx + dz * dz
            f = 0.0 if seg <= 0 else max(0.0, min(1.0, ((x - x0) * dx + (z - z0) * dz) / seg))
            if math.hypot(x0 + dx * f - x, z0 + dz * f - z) <= HALF_CH + pad:
                return True
    return any(math.hypot(x - px, z - pz) < 12.0 + pad for px, pz in POOLS)


def _blocked(x: float, z: float) -> bool:
    return blocked_by(KEEP, x, z) or _near_lava(x, z, 3.0) or z > SEA_Z - 4.0


# ==================================================================== land
def _height(x: float, z: float) -> float:
    az = abs(z)
    h = _profile(min(max(x, -400.0), 400.0)) + 1.0
    h += 1.8 * math.sin(x / 39.0 + z / 63.0 + 0.4) + 1.3 * math.sin(z / 27.0 - x / 51.0 + 1.3)
    out = smooth((abs(x) - 60.0) / 60.0) * 0.6 + smooth((az - 60.0) / 60.0) * 0.4
    h += out * 2.4 * math.sin(x / 57.0 - z / 81.0 + 2.0) * math.cos(z / 45.0 + x / 127.0)
    # broad swells and hollows out in the cane, away from the town
    h += out * 3.4 * math.sin(x / 83.0 + 0.7) * math.sin(z / 71.0 - x / 160.0 + 0.3)
    # up the mountain's skirts to the north
    h += 16.0 * smooth((-z - 150.0) / 100.0)
    # down to the beach in the south
    if z > 150.0:
        k = smooth((z - 150.0) / (BEACH_Z - 150.0))
        h = h * (1.0 - k) + 1.6 * k
    if z > BEACH_Z:
        h = 1.6 - (z - BEACH_Z) / (SEA_Z - BEACH_Z) * 0.8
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
    for key, area in (("mill", rect(MILL[0] - 6.0, MILL[1] + 6.0, MILL[2] - 14.0, MILL[3] + 10.0)),
                      ("store", rect(STORE[0] - 10.0, STORE[1] + 3.0, STORE[2] - 3.0, STORE[3] + 3.0)),
                      ("temple", rect(TEMPLE[0] - 3.0, TEMPLE[1] + 10.0, TEMPLE[2] - 3.0, TEMPLE[3] + 3.0)),
                      ("shave", rect(SHAVE[0] - 8.0, SHAVE[0] + 8.0, SHAVE[1] - 8.0, SHAVE[1] + 8.0))):
        _pad(key, area, TOWN, 8.0, land)
    _pad("manager", rect(MANAGER[0] - 4.0, MANAGER[1] + 4.0, MANAGER[2] - 10.0, MANAGER[3] + 4.0), None, 8.0, land)
    for k, (area, facing) in enumerate(CAMP):
        _pad("camp%d" % k, rect(area[0] - 2.0, area[1] + 2.0, area[2] - 6.0, area[3] + 6.0), None, 5.0, land)
    _pad("gate", rect(GATE[0] - 7.0, GATE[0] + 7.0, GATE[1] - 4.0, GATE[1] + 8.0), None, 5.0, land)
    _pad("observatory", rect(OBSERVATORY[0] - 4.0, OBSERVATORY[1] + 10.0, OBSERVATORY[2] - 4.0, OBSERVATORY[3] + 4.0),
         None, 6.0, land)
    _pad("light", rect(LIGHT[0] - 8.0, LIGHT[0] + 8.0, LIGHT[1] - 8.0, LIGHT[1] + 10.0), None, 4.0, land)
    _pad("luau", rect(LUAU[0] - 16.0, LUAU[0] + 16.0, LUAU[1] - 10.0, LUAU[1] + 8.0), None, 4.0, land)
    _pad("ranch", RANCH, None, 8.0, land)
    _pad("tube", rect(TUBE[0] - 10.0, TUBE[0] + 10.0, TUBE[1] - 6.0, TUBE[1] + 10.0), None, 5.0, land)
    _pad("loop", rect(LOOP_C[0] - LOOP_R - 6.0, LOOP_C[0] + LOOP_R + 6.0, LOOP_C[1] - LOOP_R - 6.0,
                      LOOP_C[1] + LOOP_R + 6.0), None, 8.0, land)
    # the taro patches: each flat and flooded, stepping down from the falls
    base = float(round(land.height(LOI_X0 + 7.5, LOI_Z0 + 22.5)))
    for i, j in LOI:
        area = rect(LOI_X0 + i * 15.0, LOI_X0 + (i + 1) * 15.0, LOI_Z0 + j * 15.0, LOI_Z0 + (j + 1) * 15.0)
        _pad("loi%d%d" % (i, j), area, base - 0.8 * i - 0.5 * abs(j - 1), 4.0, land)
    _pad("ball", rect(HOME[0] - 10.0, HOME[0] + 62.0, HOME[1] - 60.0, HOME[1] + 9.0), None, 8.0, land)
    common.plan_depots(land, DEPOTS, LANE_OF, YS, BASES)
    common.plan_coal(land, COAL, BASES)
    for path in LANES:
        land.pin_path(path, YS, half=7.0, blend=10.0)
    for sz in (1.0, -1.0):
        land.flatten(rect(296.0, 390.0, sz * 150.0 - 7.0, sz * 150.0 + 7.0), END_Y)
        land.flatten(rect(300.0, 392.0, min(sz * 157.0, sz * 196.0), max(sz * 157.0, sz * 196.0)), END_Y, 8.0)
    # the lava channels: stone-lined trenches cut down into the land
    for i, j, x, z in land.cells():
        if _near_lava(x, z) and land.pin[j][i] is None:
            land.h[j][i] = max(0.6, land.h[j][i] - 2.0)
    land.cut(SEA_RECT)

    def paint(x: float, z: float, h: float):
        if _near_lava(x, z, 2.5):
            return BASALT if _near_lava(x, z) else BASALT_LIGHT
        if z > BEACH_Z - 2.0:
            return BLACK_SAND if abs(x - COVE[0]) < 24.0 else SAND
        if z < -165.0 and h > 12.0:
            n = math.sin(x / 19.0 + math.sin(z / 13.0) * 1.7) + math.sin(z / 17.0 - x / 41.0)
            if math.sin(x / 47.0 + 1.1) * math.sin(z / 23.0 - 0.6) > 0.72:
                return "#4a7a3a"                    # a kipuka: an island of old green the flows went round
            return ("#2e2a28", "#3e3834", BASALT_LIGHT, "#56504a", "#5a4a42")[int((n + 2.0) * 1.25) % 5]
        if any(r[0] <= x <= r[1] and r[2] <= z <= r[3] for r in FIELDS):
            return RED_DIRT
        if math.sin(x / 23.0 + math.sin(z / 31.0) * 1.4) * math.sin(z / 21.0 + math.sin(x / 37.0) * 1.4) > 0.6:
            return "#6ab84a"
        return None

    land.colour(paint)
    return land


# ==================================================================== sea
def _sea(b: ArenaArea, rng: random.Random) -> None:
    """The sea off the beach: deep water from the shore, its floor nobody
    stands on, the surf breaking on the reef, the open ocean beyond."""
    hx, hz, m = b.half_x, b.half_z, b.margin
    r = rect(-hx - m, hx + m, SEA_Z, hz + m)
    b.box([0.0, FLOOR_Y - 1.0, (r[2] + r[3]) / 2.0], [r[1] - r[0], 2.0, r[3] - r[2]], "#1e4a5a", collide=False,
          r=[0.0, 0.0001, 0.0])
    slab(b, r, DEEP_Y, 1.0, "#0e1a22")
    b.water(0.0, (r[2] + r[3]) / 2.0, r[1] - r[0], r[3] - r[2], WATER_TOP, SEA)
    b.box([0.0, WATER_TOP - 0.45, hz + m + 400.0], [2400.0, 0.5, 800.0], "#2a72a0", collide=False,
          material="glass", alpha=0.9, r=[0.0, 0.0001, 0.0])
    # the shallows' paler edge along the sand
    b.box([0.0, WATER_TOP + 0.02, SEA_Z + 2.0], [2.0 * (hx + m), 0.04, 4.0], "#8ad0d8", collide=False,
          material="glass", alpha=0.7)
    RIGS["surf"] = (0.0, WATER_TOP, SEA_Z + 18.0)


# =================================================================== tracks
def _tracks(b: ArenaArea) -> None:
    for lane, path in (("a", LANE_A), ("b", LANE_B)):
        lay_piece(b, path, YS, rise=0.0 if lane == "a" else 0.006, ballast="#6a5a4a")


# ================================================================ the lava
def _channels(b: ArenaArea, land: Land) -> None:
    """The channels' stone lips, the culverts where they pass under the
    lines (the lava runs right over the rails), and the pools they end in,
    crusted black and steaming."""
    for pts in (MAIN, WEST, EAST):
        dense = densify(pts, 8.0)
        for (x0, z0), (x1, z1) in zip(dense, dense[1:]):
            mx, mz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
            yaw = math.atan2(x1 - x0, z1 - z0)
            rx, rz = math.cos(yaw), -math.sin(yaw)
            for s in (-1.0, 1.0):
                px, pz = mx + rx * s * (HALF_CH + 0.8), mz + rz * s * (HALF_CH + 0.8)
                if not off_lines(LANES, px, pz, 1.0, 6.0) or _blocked_strict(px, pz):
                    continue
                y = land.height(px, pz)
                b.box([px, y + 0.5, pz], [1.6, 1.0, math.hypot(x1 - x0, z1 - z0) + 0.4], BASALT, r=[0.0, yaw + 0.002, 0.0],
                      collide=False)
    for k, (x, z) in enumerate(POOLS):
        y = min(land.height(x + dx, z + dz) for dx in (-9.0, 0.0, 9.0) for dz in (-9.0, 0.0, 9.0))
        b.cyl([x, y + 0.05, z], [20.0, 0.1, 20.0], CRUST, collide=False)
        RIGS["steam"].append((x, y + 0.4, z))
        _keep(rect(x - 12.0, x + 12.0, z - 12.0, z + 12.0))


def _blocked_strict(x: float, z: float) -> bool:
    return blocked_by(KEEP, x, z, 0.5)


def _diverter(b: ArenaArea, land: Land) -> None:
    """The diverter at the fork: a wedge of mortared basalt splitting the
    channel, the gate the client swings across the throat, and south of it
    the wheel on its stone platform -- hold E there.  A shelter over the
    wheel, the warning board, a bell to ring."""
    fx, fz = FORK
    fy = land.height(fx, fz)
    # the splitting wedge between the two branches' mouths
    for k in range(4):
        w = 6.0 - k * 1.2
        b.box([fx, fy + 1.5 + k * 0.0, fz + 6.0 + k * 3.0], [w, 3.0 + k * 0.6, 3.2], BASALT_LIGHT)
    b.box([fx, fy + 3.6, fz + 2.0], [1.4, 1.2, 1.4], "#5a5a5a", material="metal")
    gy = PADS["gate"]
    gx, gz = GATE
    slab(b, rect(gx - 5.0, gx + 5.0, gz - 3.0, gz + 6.0), gy + 1.2, 1.2, BASALT_LIGHT)
    flight(b, "z", gz + 6.0 + 3.0, gz + 6.0, gx - 2.0, gx + 2.0, gy, gy + 1.2, BASALT_LIGHT, fill=gy)
    for dx in (-4.4, 4.4):
        b.box([gx + dx, gy + 1.2 + 3.6, gz + 1.5], [0.6, 7.2, 0.6], WOOD_DARK)
    slab(b, rect(gx - 5.4, gx + 5.4, gz - 1.0, gz + 4.0), gy + 1.2 + 7.8, 0.6, TIN)
    b.box([gx, gy + 2.2, gz - 0.6], [1.6, 2.0, 1.6], "#4a4a4a", material="metal")
    wall_sign(b, gx, gy + 1.2 + 6.4, gz + 4.36, 8.0, 1.2, sign_decal("LAVA DIVERTER", "#f2c42a", INK, 8.0 / 1.2),
              "z+", "#f2c42a")
    RIGS["bell"] = (gx + 3.8, gy + 1.2 + 6.6, gz + 1.5)
    b.mark("gate", gx, gy + 1.2 + 0.5, gz + 1.0)
    _keep(rect(gx - 7.0, gx + 7.0, gz - 4.0, gz + 10.0))
    _keep(rect(fx - 5.0, fx + 5.0, fz - 2.0, fz + 18.0))


def _vent(b: ArenaArea, land: Land) -> None:
    """The vent at the channel's head, under the mountain wall: a horseshoe
    of spatter rampart round the throat the lava wells out of (the client
    fountains it when the mountain erupts)."""
    vx, vz = VENT
    for k, deg in enumerate((55.0, 75.0, 95.0, 115.0, 135.0)):
        for side in (-1.0, 1.0):
            a = math.radians(deg) * side
            px, pz = vx + math.sin(a) * 9.7, vz + math.cos(a) * 9.7
            h = 4.2 + ((k * 7 + (3 if side > 0 else 0)) % 5) * 0.8
            gy = land.height(px, pz) - 0.5 - (k % 3) * 0.17 - (0.09 if side > 0 else 0.0)
            b.box([px, gy + h / 2.0, pz], [4.6, h, 4.6], BASALT if k % 2 else "#3a3230", studs=True)
    gy = land.height(vx, vz)
    b.box([vx, gy + 3.0, -HALF[1] + 0.1], [7.0, 6.0, 0.2], "#ff7a2a", material="neon", collide=False)
    for dx in (-4.6, 4.6):
        b.box([vx + dx, gy + 3.4, -HALF[1] + 1.1], [2.2, 8.8, 2.2], BASALT, studs=True)
    b.box([vx, gy + 8.3, -HALF[1] + 1.1], [11.6, 2.0, 2.4], "#3a3230", studs=True)
    RIGS["fountain"] = (vx, gy, vz)
    _keep(rect(vx - 14.0, vx + 14.0, vz - 8.0, vz + 12.0))


# ================================================================ buildings
def _house(b: ArenaArea, area, base: float, h: float, colour: str, roof: str, facing: str,
           door_w: float = 4.0, sign: str = "", sign_bg: str = CREAM, sign_fg: str = INK,
           lanai: float = 4.0, post: str = "#f2f0ea", raised: float = 0.0, tiers: int = 3) -> None:
    """A plantation building: board walls on piers (if ``raised``), a tin
    roof stepping up steep, a lanai across the front on posts, steps up,
    a sign."""
    x0, x1, z0, z1 = area
    floor = base + raised
    along_x = facing in ("z-", "z+")
    lo, hi = (x0, x1) if along_x else (z0, z1)
    mid = (lo + hi) / 2.0
    out = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}[facing]
    face = {"z+": z1, "z-": z0, "x+": x1, "x-": x0}[facing]
    if raised > 0:
        ext = lanai
        pr = rect(x0 - max(0.0, -out[0]) * ext, x1 + max(0.0, out[0]) * ext,
                  z0 - max(0.0, -out[1]) * ext, z1 + max(0.0, out[1]) * ext)
        b.box([(pr[0] + pr[1]) / 2.0, base + raised / 2.0, (pr[2] + pr[3]) / 2.0],
              [pr[1] - pr[0], raised, pr[3] - pr[2]], "#6a5a4a")
        flight(b, "z" if along_x else "x", face + (out[1] if along_x else out[0]) * (ext + 3.4),
               face + (out[1] if along_x else out[0]) * ext, mid - 2.0, mid + 2.0, base, floor, "#7a6a5a", fill=base)
    wins = [(lo + 1.6, mid - door_w / 2.0 - 1.2, floor + 2.0, floor + 5.4),
            (mid + door_w / 2.0 + 1.2, hi - 1.6, floor + 2.0, floor + 5.4)]
    building(b, area, floor, h, colour, roof_colour=roof, floor_colour="#8a6a4a",
             doors={facing: [(mid - door_w / 2.0, mid + door_w / 2.0, floor + 6.0)]},
             windows={facing: [w for w in wins if w[1] - w[0] > 1.4]}, glass=True, lights=WARM)
    threshold(b, area, facing, (mid - door_w / 2.0, mid + door_w / 2.0), y0=floor)
    gable(b, area, floor + h + 1.2, roof, "x" if along_x else "z", tiers, 1.3, 1.0)
    if lanai > 0:
        vy = floor + 6.6
        n = max(2, int((hi - lo) // 6.0) + 1)
        for k in range(n):
            u = lo + 0.4 + k * (hi - lo - 0.8) / (n - 1)
            px, pz = (u, face + out[1] * (lanai - 0.3)) if along_x else (face + out[0] * (lanai - 0.3), u)
            b.box([px, floor + 3.3, pz], [0.4, 6.6, 0.4], post)
        if along_x:
            b.box([mid, vy + 0.3, face + out[1] * lanai / 2.0], [hi - lo + 0.6, 0.6, lanai], roof)
        else:
            b.box([face + out[0] * lanai / 2.0, vy + 0.3, mid], [lanai, 0.6, hi - lo + 0.6], roof)
        if raised > 0:
            if along_x:
                slab(b, rect(lo, hi, min(face, face + out[1] * lanai), max(face, face + out[1] * lanai)), floor, 0.3,
                     "#8a6a4a")
            else:
                slab(b, rect(min(face, face + out[0] * lanai), max(face, face + out[0] * lanai), lo, hi), floor, 0.3,
                     "#8a6a4a")
    if sign:
        w = min(hi - lo - 2.0, max(6.0, len(sign) * 1.0))
        sy = floor + h - 0.85
        if along_x:
            wall_sign(b, mid, sy, face + out[1] * 0.36, w, 1.2, sign_decal(sign, sign_bg, sign_fg, w / 1.2),
                      facing, sign_bg)
        else:
            wall_sign(b, face + out[0] * 0.36, sy, mid, w, 1.2, sign_decal(sign, sign_bg, sign_fg, w / 1.2),
                      facing, sign_bg)
    _keep(rect(x0 - 3.0 - max(0.0, -out[0]) * (lanai + 4.0), x1 + 3.0 + max(0.0, out[0]) * (lanai + 4.0),
               z0 - 3.0 - max(0.0, -out[1]) * (lanai + 4.0), z1 + 3.0 + max(0.0, out[1]) * (lanai + 4.0)))


def _terminus_house(b: ArenaArea, area, sz: float, roof: str) -> None:
    _house(b, area, END_Y, 9.0, "#f2ead8", roof, "z-" if sz > 0 else "z+", door_w=5.0, lanai=4.0)


def _palm(b: ArenaArea, x: float, z: float, y: float, s: float = 1.0, lean: float = 0.0, rng=None) -> None:
    """A coconut palm: a ringed, leaning trunk, a burst of fronds at the
    top (the client sways them), coconuts."""
    rng = rng or random.Random(int(x * 3 + z * 7))
    h = 14.0 * s
    segs = 4
    tx, tz = x, z
    a = rng.uniform(0.0, math.tau)
    for k in range(segs):
        dx, dz = math.sin(a) * lean * (k + 0.5) / segs * h * 0.25, math.cos(a) * lean * (k + 0.5) / segs * h * 0.25
        b.cyl([x + dx, y + h * (k + 0.5) / segs, z + dz], [0.9 * s, h / segs + 0.1, 0.9 * s], TRUNK if k % 2 else "#7a604a")
        tx, tz = x + dx, z + dz
    RIGS["palms"].append((tx, y + h, tz, s))
    b.sphere([tx, y + h - 0.6, tz], [1.6 * s, 1.4 * s, 1.6 * s], "#6a5a2a", collide=False)


def _mill(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """Lehua Mill: the long corrugated mill house, its tall brick chimney
    smoking, the cane carrier climbing in from the cane yard (the client
    runs the cane up it), the sugar warehouse, bags on the dock, a stair to
    the mill's roof walk."""
    y = TOWN
    x0, x1, z0, z1 = MILL
    building(b, MILL, y, 14.0, "#c8c8c0", roof_colour="#8a2a20",
             doors={"z+": [(-8.0, 8.0, y + 10.0)]},
             windows={"z+": [(-30.0, -14.0, y + 8.0, y + 12.0), (14.0, 30.0, y + 8.0, y + 12.0)],
                      "x-": [(z0 + 6.0, z1 - 6.0, y + 8.0, y + 12.0)]}, glass=True, lights=WARM)
    threshold(b, MILL, "z+", (-8.0, 8.0), y0=y)
    gable(b, MILL, y + 15.2, "#8a2a20", "x", 4, 1.4, 1.0)
    for vx in (-16.0, 4.0):
        b.box([vx, y + 15.2 + 4 * 1.4 + 0.9, (z0 + z1) / 2.0], [3.0, 1.8, 3.0], "#a8aeb2", material="metal")
        b.box([vx, y + 15.2 + 4 * 1.4 + 2.0, (z0 + z1) / 2.0], [4.0, 0.4, 4.0], "#8a2a20")
        RIGS["smoke"].append((vx, y + 15.2 + 4 * 1.4 + 2.4, (z0 + z1) / 2.0, 0.3, 14.0))
    wall_sign(b, 0.0, y + 12.4, z1 + 0.36, 28.0, 2.0, sign_decal("LEHUA SUGAR CO.", CREAM, "#7a2414", 14.0), "z+", CREAM)
    # the chimney: brick, banded, tall
    cx, cz = CHIMNEY
    b.box([cx, y + 3.0, cz], [7.0, 6.0, 7.0], "#8a4a3a")
    b.cyl([cx, y + 22.0, cz], [5.0, 32.0, 5.0], "#a8523a")
    for k in range(3):
        b.cyl([cx, y + 12.0 + k * 9.0, cz], [5.3, 0.8, 5.3], "#6a3a2a")
    b.cyl([cx, y + 38.4, cz], [5.6, 0.8, 5.6], "#3a2a22")
    RIGS["smoke"].append((cx, y + 39.0, cz, 0.45, 40.0))
    _keep(rect(cx - 5.0, cx + 5.0, cz - 5.0, cz + 5.0))
    # the cane carrier: a ramp of trestle up into the mill's west end
    RIGS["carrier"] = ((x0 - 22.0, y + 1.0, z1 + 4.0), (x0 + 2.0, y + 10.0, z1 - 6.0))
    (ax, ay, az), (qx, qy, qz) = RIGS["carrier"]
    for k in range(4):
        u = (2.0 + k * 5.0) / (qx - ax)
        h = ay - y + (qy - ay) * u - 0.8
        b.box([ax + (qx - ax) * u, y + h / 2.0, az + (qz - az) * u], [0.6, h, 0.6], WOOD_DARK)
    # cane piled in the yard
    for k in range(6):
        b.box([x0 - 16.0 + k * 3.0, y + 1.5, z1 + 9.0 + (k % 2) * 2.0], [2.6, 1.8, 6.0], "#8a9a4a",
              r=[0.0, 0.2 * (k % 3 - 1) + 0.05, 0.0], collide=False)
    b.box([x0 - 9.0, y + 0.3, z1 + 10.0], [20.0, 0.6, 9.0], "#6a5a3a")
    # the roof walk and the stair up the east end
    flight(b, "z", z1 + 14.0, z1 - 2.0, x1 + 0.4, x1 + 4.4, y, y + 15.2, "#6a6a6a", fill=y)
    b.mark("perch", x1 - 6.0, y + 15.2 + 4 * 1.4, (z0 + z1) / 2.0)
    # sugar bags on the loading dock
    slab(b, rect(x1 - 14.0, x1, z1, z1 + 4.0), y + 1.2, 1.2, "#8a7a62")
    for k in range(8):
        b.box([x1 - 12.0 + (k % 4) * 2.6, y + 1.8 + (k // 4) * 1.1, z1 + 2.0], [2.2, 1.0, 1.6], "#e8dcc0")
    RIGS["folk"].append(((x1 - 2.0, y, z1 + 6.5), (x1 - 16.0, y, z1 + 6.5), "workers"))
    # the engine house on the east end: the flywheel turning (the client's)
    # and the mill whistle on its roof
    b.box([x1 + 1.6, y + 4.6, z0 + 8.0], [3.2, 3.2, 2.4], "#5a5a5a", material="metal")
    b.box([x1 + 1.6, y + 1.5, z0 + 8.0], [2.4, 3.0, 2.0], "#4a4a4a", material="metal")
    b.cyl([x1 + 1.6, y + 6.7, z0 + 8.0], [0.5, 1.0, 0.5], "#b8862a", material="metal", collide=False)
    RIGS["flywheel"] = (x1 + 3.6, y + 5.4, z0 + 8.0)
    RIGS["whistle"] = (x1 + 1.6, y + 7.3, z0 + 8.0)
    # a string of cane cars waiting on the siding by the cane yard
    sz = z1 + 19.0
    for k in range(11):
        tx = x0 - 26.0 + k * 2.4
        ty = land.height(tx, sz)
        b.box([tx, ty + 0.1, sz], [0.9, 0.2, 2.8], WOOD_DARK)
    for side in (-0.75, 0.75):
        b.box([x0 - 14.0, land.height(x0 - 14.0, sz) + 0.3, sz + side], [24.4, 0.2, 0.24], "#8a8a8a",
              material="metal", collide=False, r=[0.0, 0.0, 0.0001])
    b.box([x0 - 26.6, land.height(x0 - 26.6, sz) + 0.9, sz], [0.6, 1.2, 2.6], RED)
    for k in range(3):
        cx = x0 - 21.0 + k * 6.6
        g = max(land.height(cx - 2.4, sz), land.height(cx + 2.4, sz), land.height(cx, sz))
        b.box([cx, g + 1.1, sz], [5.2, 0.6, 2.6], "#3a3a3a")
        for wx in (-1.6, 1.6):
            for wz in (-1.35, 1.35):
                b.cyl([cx + wx, g + 0.55, sz + wz], [1.0, 0.3, 1.0], "#2a2a2a", r=[math.pi / 2.0, 0.0, 0.0],
                      collide=False)
        b.box([cx, g + 2.3, sz], [4.8, 1.8, 2.4], "#8a9a4a")
        for j in range(3):
            b.box([cx - 1.6 + j * 1.6, g + 3.6, sz + (j - 1) * 0.5], [1.4, 0.3, 0.3], "#a8b85a",
                  r=[0.0, 0.3 * (j - 1), 0.25], collide=False)
    _keep(rect(x0 - 28.0, x0 - 2.0, sz - 3.0, sz + 3.0))
    _keep(rect(x0 - 26.0, x1 + 6.0, z0 - 3.0, z1 + 16.0))
    _keep(rect(x1, x1 + 8.0, z0 + 3.0, z0 + 13.0))


def _flume(b: ArenaArea, land: Land) -> None:
    """The plantation flume: a wooden trough on a long trestle carrying
    water down off the mountain to the mill's tank -- and cane with it,
    floated down from the upper fields (the client runs both) -- striding
    right over the lava's east channel on the way."""
    tx, tz = TANK
    g = land.height(tx, tz)
    deck = g + 10.0
    for dx in (-3.2, 3.2):
        for dz in (-3.2, 3.2):
            py = land.height(tx + dx, tz + dz) - 0.5
            b.box([tx + dx, (py + deck - 0.6) / 2.0, tz + dz], [0.8, deck - 0.6 - py, 0.8], WOOD_DARK)
    slab(b, rect(tx - 4.4, tx + 4.4, tz - 4.4, tz + 4.4), deck, 0.6, WOOD)
    b.cyl([tx, deck + 3.0, tz], [8.0, 6.0, 8.0], "#8a6a48")
    for k in range(3):
        b.cyl([tx, deck + 1.0 + k * 2.0, tz], [8.24, 0.3, 8.24], "#3a3a3a", material="metal")
    b.cyl([tx, deck + 6.05, tz], [7.2, 0.1, 7.2], "#3a8ab8", material="glass", alpha=0.85, collide=False)
    b.box([(MILL[1] + tx - 4.0) / 2.0, deck + 1.0, tz], [tx - 4.0 - MILL[1] + 0.6, 0.8, 0.8], "#5a5a5a",
          material="metal")
    _keep(rect(tx - 6.0, tx + 6.0, tz - 6.0, tz + 6.0))
    pts = densify(FLUME, 8.0)
    cum = [0.0]
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        cum.append(cum[-1] + math.hypot(x1 - x0, z1 - z0))
    end = deck + 6.1 + 1.0
    start = max(land.height(*pts[0]) + 6.5, end + 2.5)
    ys = [start + (end - start) * c / cum[-1] for c in cum]
    ys = [max(y, land.height(x, z) + 6.5) for (x, z), y in zip(pts, ys)]
    for i, (x, z) in enumerate(pts[:-1]):
        a, c = pts[max(0, i - 1)], pts[i + 1]
        yaw = math.atan2(c[0] - a[0], c[1] - a[1])
        rx, rz = math.cos(yaw), -math.sin(yaw)
        legs = [(x + rx * side * 1.7, z + rz * side * 1.7) for side in (-1.0, 1.0)]
        if any(_near_lava(px, pz, 2.5) or not off_lines(LANES, px, pz, 1.0, 7.0) for px, pz in legs):
            continue
        if math.hypot(x - tx, z - tz) < 7.0:
            continue
        top = ys[i] - 0.9
        for px, pz in legs:
            py = land.height(px, pz) - 0.4
            b.box([px, (py + top) / 2.0, pz], [0.7, top - py, 0.7], WOOD_DARK)
        b.box([x, ys[i] - 0.6, z], [4.3, 0.6, 0.9], WOOD, r=[0.0, yaw, 0.0], collide=False)
        lo = land.height(x, z) + 6.0
        if top - lo > 3.0:
            rise = top - 0.6 - lo
            roll = math.atan2(rise, 3.4)
            for side in (-1.0, 1.0):
                b.box([x, (lo + top - 0.6) / 2.0, z], [math.hypot(rise, 3.4), 0.3, 0.3], "#7a5a3a",
                      r=[0.0, yaw, side * roll], collide=False)
        _keep(rect(x - 3.0, x + 3.0, z - 3.0, z + 3.0))
    for i in range(len(pts) - 1):
        (x0, z0), (x1, z1) = pts[i], pts[i + 1]
        y0, y1 = ys[i], ys[i + 1]
        seg = math.hypot(math.hypot(x1 - x0, z1 - z0), y1 - y0)
        yaw = math.atan2(x1 - x0, z1 - z0)
        pitch = math.asin((y0 - y1) / seg)
        rx, rz = math.cos(yaw), -math.sin(yaw)
        mx, my, mz = (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0
        b.box([mx, my - 0.15, mz], [2.8, 0.3, seg + 0.3], WOOD, r=[pitch, yaw, 0.0], collide=False)
        for side in (-1.0, 1.0):
            b.box([mx + rx * side * 1.25, my + 0.5, mz + rz * side * 1.25], [0.3, 1.3, seg + 0.3], "#7a5a3a",
                  r=[pitch, yaw, 0.0], collide=False)
    RIGS["flume"] = [(x, y + 0.3, z) for (x, z), y in zip(pts, ys)]


def _store(b: ArenaArea, land: Land) -> None:
    _house(b, STORE, TOWN, 9.0, "#f2e0a0", TEAL, "x-", door_w=5.0, sign="LEHUA STORE", lanai=4.5)
    x0, x1, z0, z1 = STORE
    b.box([x0 - 6.0, TOWN + 1.2, z0 - 2.0], [2.4, 2.4, 2.4], "#c8302a")
    b.box([x0 - 6.0, TOWN + 2.8, z0 - 2.0], [1.2, 0.8, 1.2], "#f2f2ee", collide=False)
    RIGS["folk"].append(((x0 - 9.0, TOWN, z0 + 4.0), (x0 - 9.0, TOWN, z1 - 4.0), "shoppers"))


def _temple(b: ArenaArea, land: Land) -> None:
    """The Hongwanji temple: a raised hall with a deep, sweeping roof, its
    steps, the bell under its own roof, the stone lanterns."""
    y = TOWN
    x0, x1, z0, z1 = TEMPLE
    _house(b, TEMPLE, y, 9.0, "#f4f0e6", "#3a3a40", "x+", door_w=6.0, lanai=3.0, raised=1.6, tiers=5)
    # the up-swept eaves at the corners
    for cx in (x0 - 1.4, x1 + 1.4):
        for cz in (z0 - 1.4, z1 + 1.4):
            b.box([cx, y + 1.6 + 9.0 + 2.2, cz], [2.0, 0.5, 2.0], "#3a3a40", collide=False, r=[0.0, 0.785, 0.25])
    bx, bz = x1 + 12.0, z0 - 6.0
    for dx in (-2.0, 2.0):
        for dz in (-2.0, 2.0):
            b.box([bx + dx, y + 3.5, bz + dz], [0.5, 7.0, 0.5], "#8a2a20")
    slab(b, rect(bx - 3.2, bx + 3.2, bz - 3.2, bz + 3.2), y + 7.6, 0.6, "#3a3a40")
    b.cyl([bx, y + 5.2, bz], [2.4, 3.0, 2.4], "#8a6a3a", material="metal")
    for lz in (z0 + 2.0, z1 - 2.0):
        lx = x1 + 6.0
        b.box([lx, y + 0.6, lz], [1.4, 1.2, 1.4], "#8a8a86")
        b.box([lx, y + 1.8, lz], [0.8, 1.2, 0.8], "#9a9a96")
        b.box([lx, y + 2.8, lz], [1.8, 0.6, 1.8], "#8a8a86")
    _keep(rect(x0 - 3.0, bx + 4.0, bz - 4.0, z1 + 3.0))


def _manager(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The plantation manager's house on its knoll: wide, white, a deep
    lanai on two sides, palms round it, a lava-rock wall round the garden
    with a gap at the front steps."""
    y = PADS["manager"]
    _house(b, MANAGER, y, 10.0, "#f4f2ea", "#2a6a5a", "z-", door_w=5.0, sign="", lanai=5.0, raised=1.6, tiers=4)
    x0, x1, z0, z1 = MANAGER
    for k, (px, pz) in enumerate(((x0 - 6.0, z0 - 12.0), (x1 + 6.0, z0 - 12.0), (x0 + 4.0, z1 + 6.0))):
        if not blocked_by(KEEP, px, pz, 1.0):
            _palm(b, px, pz, land.height(px, pz), 1.0 + 0.1 * k, 0.3, rng)
            _keep(rect(px - 2.0, px + 2.0, pz - 2.0, pz + 2.0))
    mid = (x0 + x1) / 2.0
    _wall(b, land, x0 - 8.0, z0 - 6.0, x0 - 8.0, z1 + 2.0)
    _wall(b, land, x0 - 6.0, z0 - 8.0, mid - 8.0, z0 - 8.0)
    _wall(b, land, mid + 8.0, z0 - 8.0, x1 + 6.0, z0 - 8.0)
    _wall(b, land, x1 + 8.0, z0 - 6.0, x1 + 8.0, z1 - 4.0)
    _keep(rect(x0 - 10.0, x1 + 10.0, z0 - 10.0, z1 + 4.0))


def _camp(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The plantation camp: rows of little board cottages up on piers, each
    its own colour, tin roofs, a mango or a banana by the steps."""
    for k, (area, facing) in enumerate(CAMP):
        y = PADS["camp%d" % k]
        _house(b, area, y, 7.0, PASTEL[k % len(PASTEL)], (TIN, RED, TEAL, "#4a4a54")[k % 4], facing, door_w=3.0,
               lanai=3.0, raised=1.4, tiers=3)
        x0, x1, z0, z1 = area
        bx = x1 + 3.0
        bz = (z0 + z1) / 2.0
        if not blocked_by(KEEP, bx, bz, 0.5):
            by = land.height(bx, bz)
            b.cyl([bx, by + 2.0, bz], [0.6, 4.0, 0.6], "#7a8a4a")
            for j in range(4):
                a = j * 1.57 + k
                b.box([bx + math.sin(a) * 1.4, by + 4.4, bz + math.cos(a) * 1.4], [0.6, 0.1, 3.0], "#5aaa3a",
                      r=[0.0, a, 0.4], collide=False)
        if k % 3 == 0:
            RIGS["chickens"].append((x0 + (x1 - x0) / 2.0, y, z1 + 6.0 if facing == "z+" else z0 - 6.0))


def _shave_ice(b: ArenaArea, land: Land) -> None:
    """The shave ice stand: a little striped hut with a counter, the
    rainbow of syrups, a queue of kids."""
    x, z = SHAVE
    y = TOWN
    building(b, rect(x - 4.0, x + 4.0, z - 3.0, z + 3.0), y, 6.0, "#f2f2ee", roof_colour="#e83a5a",
             doors={"z+": [(x - 2.0, x + 2.0, y + 5.0)]}, lights=WARM)
    threshold(b, rect(x - 4.0, x + 4.0, z - 3.0, z + 3.0), "z+", (x - 2.0, x + 2.0), y0=y)
    b.box([x, y + 1.2, z + 3.6], [8.0, 0.3, 1.2], "#f2c42a")
    for k, c in enumerate(("#e83a3a", "#f2a52a", "#f2e23a", "#3ac85a", "#3a8ae8", "#a83ae8")):
        b.box([x - 3.0 + k * 1.2, y + 1.7, z + 3.6], [0.5, 0.7, 0.5], c, collide=False)
    wall_sign(b, x, y + 5.2, z + 3.36, 7.0, 1.0, sign_decal("SHAVE ICE", "#f2f2ee", "#e83a5a", 7.0), "z+", "#f2f2ee")
    # the queue: the first kid at the counter, the rest in a line back
    # from her that bends away west, clear of the line behind (each spot:
    # x, y, z, the way they face -- toward the one in front)
    line = [(x, z + 5.0), (x - 2.0, z + 6.6), (x - 4.2, z + 7.4), (x - 6.4, z + 8.2), (x - 8.6, z + 9.0)]
    spots = [(line[0][0], y, line[0][1], round(math.pi, 4))]
    for k in range(1, len(line)):
        (px, pz), (qx, qz) = line[k - 1], line[k]
        spots.append((qx, y, qz, round(math.atan2(px - qx, pz - qz), 4)))
    RIGS["folk"].append(((x - 4.0, y, z + 10.0), (x + 4.0, y, z + 10.0), "queue", {"spots": spots}))
    _keep(rect(x - 6.0, x + 6.0, z - 5.0, z + 14.0))


def _observatory(b: ArenaArea, land: Land) -> None:
    """The volcano observatory at Lava Point: a white hall, its dome, the
    seismograph's needle in the window, a lookout deck on the roof."""
    y = PADS["observatory"]
    x0, x1, z0, z1 = OBSERVATORY
    building(b, OBSERVATORY, y, 9.0, "#f4f2ea", roof_colour="#c8c8c0", doors={"z+": [(x0 + 11.0, x0 + 16.0, y + 7.0)]},
             windows={"z+": [(x0 + 3.0, x0 + 9.0, y + 3.0, y + 6.6), (x1 - 9.0, x1 - 3.0, y + 3.0, y + 6.6)]}, glass=True,
             lights=WARM)
    threshold(b, OBSERVATORY, "z+", (x0 + 11.0, x0 + 16.0), y0=y)
    b.sphere([x1 - 7.0, y + 10.2, (z0 + z1) / 2.0], [9.0, 8.0, 9.0], "#e8e8e8", collide=False)
    b.box([x1 - 7.0, y + 10.8, (z0 + z1) / 2.0], [2.6, 2.4, 9.4], "#3a3a3a", collide=False, r=[0.0, 0.0, 0.3])
    for zz in (z0 + 0.3, z1 - 0.3):
        b.box([x0 + 8.0, y + 10.8, zz], [16.0, 1.2, 0.4], "#9a9a9a")
    flight(b, "x", x0 - 14.0, x0, z0 + 2.0, z0 + 6.0, y, y + 10.2, "#7a7a7a", fill=y)
    b.mark("perch", x0 + 6.0, y + 10.2, (z0 + z1) / 2.0)
    wall_sign(b, x0 + 13.5, y + 8.2, z1 + 0.36, 14.0, 1.2, sign_decal("VOLCANO OBSERVATORY", CREAM, INK, 11.0), "z+",
              CREAM)
    RIGS["seismo"] = (x0 + 6.0, y + 4.8, z1 - 0.6)
    RIGS["folk"].append(((x0 + 3.0, y + 10.2, z0 + 3.0), (x0 + 3.0, y + 10.2, z1 - 3.0), "tourists"))
    _keep(rect(x0 - 16.0, x1 + 3.0, z0 - 3.0, z1 + 3.0))


def _wharf(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The sugar wharf: a long pier out over the reef on its piles, the
    warehouse at its root, the crane swinging bags down into the steamer's
    hold, the steamer herself."""
    x0, x1, z0, z1 = WHARF
    top = 2.4
    slab(b, rect(x0, x1, z0, z1), top, 1.0, "#8a6a48", studs=True)
    for px in (x0 + 1.0, x1 - 1.0):
        for k in range(7):
            pz = z0 + 4.0 + k * 7.6
            if pz < SEA_Z:
                continue
            b.cyl([px, (FLOOR_Y + top - 1.0) / 2.0, pz], [1.2, top - 1.0 - FLOOR_Y, 1.2], "#4a3a2a")
    b.box([x1 - 3.0, top + 1.2, z1 - 8.0], [2.4, 2.4, 2.4], "#6a6a6a", material="metal")
    RIGS["crane"] = (x1 - 3.0, top + 2.4, z1 - 8.0)
    RIGS["folk"].append(((x0 + 0.9, top, 228.0), (x0 + 0.9, top, 246.0), "fishers", {"water": WATER_TOP}))
    # the steamer moored alongside
    sx, sz = x1 + 12.0, z1 - 14.0
    b.box([sx, WATER_TOP + 1.6, sz], [14.0, 5.0, 40.0], "#2a2a2a")
    b.box([sx, WATER_TOP + 4.3, sz], [14.4, 0.6, 40.4], RED)
    b.box([sx, WATER_TOP + 7.0, sz + 6.0], [10.0, 4.0, 14.0], "#f2f0ea")
    b.cyl([sx, WATER_TOP + 13.0, sz + 6.0], [3.0, 8.0, 3.0], "#2a2a2a")
    b.cyl([sx, WATER_TOP + 17.2, sz + 6.0], [3.2, 0.6, 3.2], RED)
    RIGS["smoke"].append((sx, WATER_TOP + 17.6, sz + 6.0, 0.2, 20.0))
    for k in range(3):
        b.cyl([sx, (FLOOR_Y + WATER_TOP - 0.9) / 2.0, sz - 16.0 + k * 16.0], [2.0, WATER_TOP - 0.9 - FLOOR_Y, 2.0],
              "#2a2a2a")
    _keep(rect(x0 - 2.0, sx + 9.0, z0 - 2.0, z1))


def _lighthouse(b: ArenaArea, land: Land) -> None:
    x, z = LIGHT
    y = PADS["light"]
    b.cyl([x, y + 9.0, z], [6.0, 18.0, 6.0], "#f4f2ea")
    for k in range(2):
        b.cyl([x, y + 5.0 + k * 8.0, z], [6.1, 2.0, 6.1], RED)
    slab(b, rect(x - 4.4, x + 4.4, z - 4.4, z + 4.4), y + 18.6, 0.6, "#3a3a3a")
    b.cyl([x, y + 20.4, z], [3.0, 3.0, 3.0], "#ffe8a0", material="neon")
    b.cone([x, y + 23.0, z], [4.0, 2.2, 4.0], RED, collide=False)
    RIGS["beam"] = (x, y + 20.4, z)
    flight(b, "z", z + 4.4 + 16.0, z + 4.4, x - 7.4, x - 4.4, y, y + 18.6, "#7a7a7a", fill=y)
    b.mark("perch", x - 2.4, y + 18.6, z - 2.4)
    _keep(rect(x - 9.0, x + 6.0, z - 6.0, z + 22.0))


def _luau(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The luau on the beach: a thatched hale with long tables and benches
    and its guests, the imu pit smoking, tiki torches round the dance
    ground with lights strung between them, the hula dancers and the
    drummers."""
    x, z = LUAU
    y = PADS["luau"]
    for dx in (-6.0, 6.0):
        for dz in (-4.0, 4.0):
            b.box([x + dx, y + 2.8, z - 6.0 + dz], [0.6, 5.6, 0.6], "#7a5a3a")
    slab(b, rect(x - 7.0, x + 7.0, z - 11.0, z - 1.0), y + 6.0, 0.4, "#c8a858")
    b.box([x, y + 6.6, z - 6.0], [15.0, 1.2, 11.0], "#b89848")
    b.box([x, y + 7.8, z - 6.0], [11.0, 1.2, 7.4], "#c8a858")
    b.box([x, y + 8.8, z - 6.0], [7.0, 0.8, 3.0], "#b89848")
    for tz in (z - 8.0, z - 4.0):
        # the tables stand clear over the knees of the guests sat at them
        b.box([x, y + 2.2, tz], [10.0, 0.3, 1.8], WOOD)
        b.box([x, y + 1.025, tz], [0.5, 2.05, 1.2], WOOD_DARK)
        for side in (-1.0, 1.0):
            bz = tz + side * 1.6
            b.box([x, y + 0.85, bz], [9.0, 0.3, 0.8], WOOD)
            for lx in (-3.6, 3.6):
                b.box([x + lx, y + 0.35, bz], [0.4, 0.7, 0.5], WOOD_DARK)
            RIGS["folk"].append(((x - 3.2, y + 1.0, bz), (x + 3.2, y + 1.0, bz), "guests",
                                 {"face": 0.0 if side < 0 else round(math.pi, 4), "show_p": (x, y, z + 3.0)}))
    b.box([x + 12.0, y + 0.3, z - 6.0], [4.0, 0.6, 4.0], "#5a5048")
    RIGS["smoke"].append((x + 12.0, y + 0.6, z - 6.0, 0.25, 8.0))
    b.box([x, y + 0.05, z + 3.0], [10.0, 0.1, 6.0], "#d8b878", collide=False)
    RIGS["hula"] = (x, y + 0.1, z + 3.0)
    poles = []
    for k in range(6):
        a = -0.3 + k * (math.pi + 0.6) / 5.0
        tx, tz = x + math.cos(a) * 12.0, z + 3.0 + math.sin(a) * 8.0
        ty = land.height(tx, tz) - 0.3
        b.cyl([tx, ty + 2.75, tz], [0.4, 5.5, 0.4], "#8a6a3a")
        RIGS["torches"].append((tx, ty + 5.7, tz))
        poles.append((tx, ty + 5.3, tz))
    for p, q in zip(poles, poles[1:]):
        dx, dz = q[0] - p[0], q[2] - p[2]
        ln = math.hypot(dx, dz)
        ux, uz = dx / ln * 0.3, dz / ln * 0.3
        RIGS["lights"].append(((p[0] + ux, p[1], p[2] + uz), (q[0] - ux, q[1], q[2] - uz)))
    _keep(rect(x - 15.0, x + 15.0, z - 13.0, z + 12.5))


def _cove(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The black sand cove: lava boulders, a honu basking on the sand (it
    slides off into the surf if you come close), a tiki whose eyes light."""
    x, z = COVE
    for k in range(7):
        bx = x - 20.0 + k * 7.0
        bz = z - 4.0 + (k % 3) * 3.0
        y = land.height(bx, bz)
        w = rng.uniform(2.4, 4.4)
        b.box([bx, y + w * 0.3, bz], [w, w * 0.8, w * 0.9], BASALT, studs=True)
    RIGS["honu"] = (x + 4.0, land.height(x + 4.0, z + 6.0) + 0.1, z + 6.0)
    tx, tz = x - 18.0, z - 10.0
    ty = land.height(tx, tz)
    b.box([tx, ty + 3.0, tz], [2.6, 6.0, 2.2], "#6a4a2a")
    b.box([tx, ty + 5.0, tz + 1.16], [2.2, 1.0, 0.12], "#3a2a1a", collide=False)
    b.box([tx, ty + 3.6, tz + 1.16], [1.6, 0.6, 0.12], "#3a2a1a", collide=False)
    RIGS["tiki"] = (tx, ty + 5.0, tz + 1.3)
    _keep(rect(x - 24.0, x + 10.0, z - 12.0, z + 10.0))


def _ranch(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """Paniolo ranch by the Makai yard: the corral, the horses in it, the
    barn, the saddles on the rail."""
    y = PADS["ranch"]
    x0, x1, z0, z1 = RANCH
    for (a, c, d, e) in ((x0 + 30.0, x1, z0 + 2.0, z0 + 2.0), (x0 + 30.0, x1, z1 - 2.0, z1 - 2.0),
                         (x1, x1, z0 + 2.0, z1 - 2.0), (x0 + 30.0, x0 + 30.0, z0 + 2.0, z0 + 10.0),
                         (x0 + 30.0, x0 + 30.0, z0 + 18.0, z1 - 2.0)):
        n = max(1, int(max(abs(c - a), abs(e - d)) // 5.0))
        for k in range(n + 1):
            f = k / float(n)
            b.box([a + (c - a) * f, y + 1.6, d + (e - d) * f], [0.6, 3.2, 0.6], "#6a4a30")
        if abs(c - a) > 0.1:
            b.box([(a + c) / 2.0, y + 2.4, d], [c - a, 0.3, 0.3], "#8a6a48")
        else:
            b.box([a, y + 2.4, (d + e) / 2.0], [0.3, 0.3, e - d], "#8a6a48")
    RIGS["horses"] = (x0 + 50.0, y, (z0 + z1) / 2.0)
    # the paniolo in the west end of the corral by the gate, facing the
    # horses (they keep their distance from him and his lariat)
    RIGS["paniolo"] = (x0 + 36.0, y, z0 + 9.0)
    barn = rect(x0 + 2.0, x0 + 26.0, z0 + 4.0, z1 - 4.0)
    building(b, barn, y, 9.0, "#a83a2a", roof_colour=TIN, doors={"x+": [(z0 + 9.0, z1 - 9.0, y + 7.0)]}, lights=WARM)
    threshold(b, barn, "x+", (z0 + 9.0, z1 - 9.0), y0=y)
    gable(b, barn, y + 10.2, TIN, "z", 4, 1.3, 0.8)
    wall_sign(b, x0 + 26.36, y + 8.0, (z0 + z1) / 2.0, 12.0, 1.0, sign_decal("PANIOLO RANCH", CREAM, INK, 10.0), "x+",
              CREAM)
    _keep(rect(x0 - 2.0, x1 + 2.0, z0 - 2.0, z1 + 2.0))


def _lava_tube(b: ArenaArea, land: Land) -> None:
    """A lava tube's mouth in the old flow above the Mauka yard: a dark
    arch in the rock with ferns at its lip -- and its roof a lookout."""
    x, z = TUBE
    y = PADS["tube"]
    b.box([x - 6.0, y + 3.5, z], [4.0, 7.0, 10.0], BASALT)
    b.box([x + 6.0, y + 3.5, z], [4.0, 7.0, 10.0], BASALT)
    slab(b, rect(x - 8.0, x + 8.0, z - 5.0, z + 5.0), y + 8.2, 1.2, BASALT_LIGHT)
    b.box([x, y + 3.4, z - 4.0], [8.0, 6.8, 0.4], "#0e0c0a", collide=False)
    flight(b, "z", z + 5.0 + 10.0, z + 5.0, x + 4.0, x + 8.0, y, y + 8.2, BASALT_LIGHT, fill=y)
    b.mark("perch", x - 2.0, y + 8.2, z)
    for k in range(5):
        b.sphere([x - 6.0 + k * 3.0, y + 8.6, z + 4.6], [2.0, 1.2, 1.4], "#4a8a3a", collide=False)
    _keep(rect(x - 10.0, x + 10.0, z - 6.0, z + 16.0))


def _taro(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The lo'i under the west falls: flooded taro patches in earthen
    banks, each a step below the last as the water runs down through them,
    the big heart-shaped leaves standing out of the water -- and the
    farmers working them, knee deep."""
    for i, j in LOI:
        y = PADS["loi%d%d" % (i, j)]
        cx, cz = LOI_X0 + i * 15.0 + 7.5, LOI_Z0 + j * 15.0 + 7.5
        b.water(cx, cz, 11.6, 11.6, y + 0.3, "#4a8aa0")
        for dz in (-6.6, 6.6):
            b.box([cx, y + 0.25, cz + dz], [14.8, 0.9, 1.6], "#6a5a3a", studs=True)
        for dx in (-6.6, 6.6):
            b.box([cx + dx, y + 0.25, cz], [1.6, 0.9, 11.6], "#6a5a3a", studs=True)
        for k in range(4):
            px, pz = cx + (-2.6 if k % 2 else 2.6), cz + (-2.6 if k // 2 else 2.6)
            b.box([px, y + 0.9, pz], [0.3, 1.8, 0.3], "#5a8a4a", r=[0.1, 0.0, 0.08], collide=False)
            for side in (-1.0, 1.0):
                a = rng.uniform(0.0, math.tau)
                b.box([px + math.sin(a) * 0.7 * side, y + 1.9 + side * 0.15, pz + math.cos(a) * 0.7 * side],
                      [1.8, 0.12, 1.5], "#2e6a2e" if side > 0 else "#3a7a36", r=[0.4 * side, a, 0.0], collide=False)
    y = PADS["loi11"]
    cx, cz = LOI_X0 + 22.5, LOI_Z0 + 22.5
    RIGS["folk"].append(((cx - 3.0, y + 0.3, cz - 1.0), (cx + 3.0, y + 0.3, cz + 2.0), "farmers"))
    y = PADS["loi20"]
    cx, cz = LOI_X0 + 37.5, LOI_Z0 + 7.5
    RIGS["folk"].append(((cx - 2.5, y + 0.3, cz + 2.0), (cx + 2.5, y + 0.3, cz - 1.0), "farmers"))
    _keep(rect(LOI_X0 - 3.0, LOI_X0 + 48.0, LOI_Z0 - 3.0, LOI_Z0 + 48.0))


def _pasture(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The pasture between the falls and the Makai yard: the ranch's
    cattle grazing, a water trough, and a great monkeypod spreading its
    umbrella of a crown over them."""
    x, z = PASTURE
    g = land.height(x, z)
    b.cyl([x, g + 3.0, z], [2.4, 7.0, 2.4], "#6a5a48")
    for k in range(5):
        a = k / 5.0 * math.tau + 0.4
        b.box([x + math.sin(a) * 4.2, g + 6.6, z + math.cos(a) * 4.2], [1.0, 0.9, 8.4], "#6a5a48",
              r=[-0.25, a, 0.0], collide=False)
    b.sphere([x, g + 9.4, z], [34.0, 6.0, 30.0], "#3e7a3a", collide=False)
    b.sphere([x + 6.0, g + 10.8, z - 4.0], [18.0, 4.0, 16.0], "#4a8a42", collide=False)
    tx, tz = x + 16.0, z + 8.0
    ty = land.height(tx, tz)
    b.box([tx, ty + 0.6, tz], [6.0, 1.2, 2.0], "#5a5a5a", material="metal")
    b.box([tx, ty + 1.25, tz], [5.4, 0.1, 1.4], "#4a8aa0", material="glass", alpha=0.85, collide=False)
    spots = []
    for k in range(6):
        a = k * 1.9 + 0.3
        d = 5.0 + (k % 3) * 6.5
        cx, cz = x + math.sin(a) * d, z + math.cos(a) * d * 0.8
        wx, _wy, wz = b.at(cx, 0.0, cz)
        spots.append(([round(wx, 2), round(wz, 2)], round(land.height(cx, cz), 2)))
    RIGS["cows"] = (x, g, z, spots)
    _keep(rect(x - 6.0, x + 6.0, z - 6.0, z + 6.0))
    _keep(rect(tx - 4.0, tx + 4.0, tz - 2.0, tz + 2.0))


def _ballfield(b: ArenaArea, land: Land) -> None:
    """The camp's ball field: the plantation league, Sunday afternoon --
    the diamond, the backstop, a few rows of bleachers along the first
    base line, the scoreboard out past centre field (the game is the
    client's)."""
    y = PADS["ball"]
    hx, hz = HOME
    b.box([hx + 9.0, y + 0.05, hz - 9.0], [20.0, 0.1, 20.0], "#b87a4a", collide=False)
    b.box([hx + 9.0, y + 0.13, hz - 9.0], [14.4, 0.06, 14.4], "#5aa83e", collide=False)
    b.cyl([hx + 9.0, y + 0.3, hz - 9.0], [3.6, 0.4, 3.6], "#b87a4a", collide=False)
    for bx, bz in ((hx + 18.0, hz), (hx + 18.0, hz - 18.0), (hx, hz - 18.0)):
        b.box([bx, y + 0.29, bz], [1.2, 0.3, 1.2], "#f4f4f0", collide=False)
    b.box([hx, y + 0.19, hz], [1.2, 0.1, 1.2], "#f4f4f0", collide=False)
    for dx in (-6.0, 0.0, 6.0):
        b.box([hx + dx - 0.6, y + 3.2, hz + 7.0], [0.4, 6.4, 0.4], "#6a6a6a", material="metal")
    b.box([hx - 0.6, y + 3.4, hz + 7.0], [12.0, 5.6, 0.12], "#9aa0a8", alpha=0.45, collide=False)
    for k in range(3):
        b.box([hx + 27.0, y + 0.4 + k * 0.8, hz + 2.2 + k * 1.8], [12.0, 0.8 + k * 1.6, 1.8], WOOD)
    for dx in (-3.0, 3.0):
        b.box([hx + 48.0 + dx, y + 3.0, hz - 52.0], [0.5, 6.0, 0.5], WOOD_DARK)
    wall_sign(b, hx + 48.0, y + 6.6, hz - 51.6, 9.0, 3.0, sign_decal("MILL 4  CAMP 3", "#2a4a2a", "#f4f4f0", 3.0),
              "z+", "#2a4a2a")
    RIGS["ballgame"] = (hx, y, hz)
    RIGS["folk"].append(((hx + 23.0, y + 2.4, hz + 4.2), (hx + 31.0, y + 2.4, hz + 4.2), "fans", {"face": round(math.pi, 4)}))
    _keep(rect(hx - 8.0, hx + 60.0, hz - 58.0, hz + 8.0))


def _cane_loop(b: ArenaArea, land: Land) -> None:
    """The plantation's own little railroad: a loop of narrow-gauge track
    through the cane where the cane train goes round (the train is the
    client's), a cane-loading platform beside it."""
    cx, cz = LOOP_C
    y = PADS["loop"]
    n = 28
    for k in range(n):
        a0, a1 = k / n * math.tau, (k + 1) / n * math.tau
        x0, z0 = cx + math.cos(a0) * LOOP_R, cz + math.sin(a0) * LOOP_R
        x1, z1 = cx + math.cos(a1) * LOOP_R, cz + math.sin(a1) * LOOP_R
        yaw = math.atan2(x1 - x0, z1 - z0)
        mx, mz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
        b.box([mx, y + 0.12, mz], [3.2, 0.24, math.hypot(x1 - x0, z1 - z0) + 0.3], "#6a5040", r=[0.0, yaw, 0.0],
              collide=False)
        rx, rz = math.cos(yaw), -math.sin(yaw)
        for side in (-0.75, 0.75):
            b.box([mx + rx * side, y + 0.34, mz + rz * side], [0.24, 0.2, math.hypot(x1 - x0, z1 - z0) + 0.2],
                  "#8a8a8a", material="metal", r=[0.0, yaw, 0.0], collide=False)
    slab(b, rect(cx - 6.0, cx + 6.0, cz - LOOP_R - 8.0, cz - LOOP_R - 3.0), y + 1.2, 1.2, "#8a6a48")
    RIGS["canetrain"] = (cx, y + 0.3, cz, LOOP_R)
    _keep(rect(cx - LOOP_R - 4.0, cx + LOOP_R + 4.0, cz - LOOP_R - 9.0, cz + LOOP_R + 4.0))


def _fields(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The cane: long rows of tall green stalks on the red earth, leafy
    tops and the silvery tassels, furrows between -- you can run through
    it, and hide in it.  One field is being burnt before the harvest: black
    stubble behind a line of fire, the smoke rolling off on the wind."""
    for k, r in enumerate(FIELDS):
        x0, x1, z0, z1 = r
        along_z = (z1 - z0) >= (x1 - x0)
        fire = k == 3
        lo, hi = (x0, x1) if along_z else (z0, z1)
        a0, a1 = (z0, z1) if along_z else (x0, x1)
        # (rows and clumps are set so that none of their faces lies on the
        # land's 5-unit grid, where a terrace's side would flicker with it)
        row = lo + 2.65
        n = 0
        ln = 6.7
        while row < hi - 2.0:
            s = a0 + 1.15
            while s + ln < a1 - 1.0:
                m = s + ln / 2.0
                pts = [(row, s), (row, m), (row, s + ln)] if along_z else [(s, row), (m, row), (s + ln, row)]
                x, z = pts[1]
                if all(not _blocked(px, pz) and off_lines(LANES, px, pz, 1.5, 7.0) for px, pz in pts):
                    hs = [land.height(px, pz) for px, pz in pts]
                    base = min(hs) - 0.4
                    burnt = fire and x < FIRE_X
                    if burnt:
                        size = [2.0, max(hs) + 0.5 - base, ln] if along_z else [ln, max(hs) + 0.5 - base, 2.0]
                        b.box([x, (base + max(hs) + 0.5) / 2.0, z], size, "#2a2622", collide=False)
                    else:
                        # the stalks, and the long leaves arching out either side
                        top = max(hs) + rng.uniform(4.6, 6.4)
                        size = [2.0, top - 0.5 - base, ln - 0.2] if along_z else [ln - 0.2, top - 0.5 - base, 2.0]
                        b.box([x, (base + top - 0.5) / 2.0, z], size, "#5a9a3a", collide=False)
                        for side in (-1.0, 1.0):
                            c = (CANE, "#8ad05a", CANE_DARK)[(n + (1 if side > 0 else 0)) % 3]
                            if along_z:
                                b.box([x + side * 0.9, top - 0.3 + side * 0.05, z], [2.6, 0.2, ln + 0.2], c,
                                      r=[0.0, 0.0, side * 0.5], collide=False)
                            else:
                                b.box([x, top - 0.3 + side * 0.05, z + side * 0.9], [ln + 0.2, 0.2, 2.6], c,
                                      r=[-side * 0.5, 0.0, 0.0], collide=False)
                        if n % 3 == 0:
                            off = rng.uniform(-ln / 3.0, ln / 3.0)
                            tx, tz = (x, z + off) if along_z else (x + off, z)
                            b.box([tx, top + 0.9, tz], [0.25, 1.8, 0.25], "#e0d8ec", r=[0.12, 0.0, 0.18], collide=False)
                    n += 1
                s += 7.5
            row += 4.5
        if fire:
            for j in range(5):
                fz = z0 + 5.0 + j * (z1 - z0 - 10.0) / 4.0
                RIGS["fireline"].append((FIRE_X + 1.5, land.height(FIRE_X + 1.5, fz) + 0.3, fz))
            for j in range(2):
                fz = z0 + (z1 - z0) * (0.3 + 0.4 * j)
                RIGS["firesmoke"].append((FIRE_X + 2.0, land.height(FIRE_X + 2.0, fz) + 2.0, fz, 0.5, 34.0))


def _wall(b: ArenaArea, land: Land, x0: float, z0: float, x1: float, z1: float, h: float = 1.3) -> None:
    """A dry-stone wall of lava rock from (x0, z0) to (x1, z1), along x or
    along z, in short lengths that follow the ground."""
    along_x = abs(x1 - x0) > abs(z1 - z0)
    span = abs(x1 - x0) if along_x else abs(z1 - z0)
    n = max(1, int(round(span / 3.2)))
    for k in range(n):
        f0, f1 = k / float(n), (k + 1) / float(n)
        ax, az = x0 + (x1 - x0) * f0, z0 + (z1 - z0) * f0
        cx, cz = x0 + (x1 - x0) * f1, z0 + (z1 - z0) * f1
        mx, mz = (ax + cx) / 2.0, (az + cz) / 2.0
        hs = [land.height(ax, az), land.height(cx, cz), land.height(mx, mz)]
        lo = min(hs) - 0.4
        hi = max(hs) + h + ((k * 7) % 3) * 0.12
        size = [span / n, hi - lo, 1.3] if along_x else [1.3, hi - lo, span / n]
        b.box([mx, (lo + hi) / 2.0, mz], size, BASALT if k % 2 else "#3a3230", studs=True)
    _keep(rect(min(x0, x1) - 1.5, max(x0, x1) + 1.5, min(z0, z1) - 1.5, max(z0, z1) + 1.5))


def _walls(b: ArenaArea, land: Land) -> None:
    """Lava-rock walls round the temple yard (open to the street)."""
    x0, x1, z0, z1 = TEMPLE
    _wall(b, land, x0 - 10.0, z0 - 6.0, x0 - 10.0, z1 + 6.0)
    _wall(b, land, x0 - 8.0, z0 - 10.0, x1 - 10.0, z0 - 10.0)
    _wall(b, land, x0 - 8.0, z1 + 10.0, x1 - 10.0, z1 + 10.0)


def _banyan(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The great banyan by the camp: a knot of trunks, limbs flung out
    wide, a grove of hanging roots grown down into pillars -- all under
    one enormous crown.  Shade, chickens, and cover for the junction."""
    cx, cz = BANYAN
    g = land.height(cx, cz)
    top = g + 10.5
    for dx, dz, r in ((0.0, 0.0, 2.6), (2.0, 1.4, 1.7), (-1.8, 1.6, 1.9), (0.6, -2.1, 1.6), (-1.2, -1.6, 1.4)):
        py = land.height(cx + dx, cz + dz) - 0.5
        b.cyl([cx + dx, (py + top) / 2.0, cz + dz], [r * 2.0, top - py, r * 2.0], "#7a6a58" if r > 1.65 else "#8a7a66")
    for k in range(8):
        a = k / 8.0 * math.tau + 0.3
        ln = rng.uniform(10.0, 13.0)
        b.box([cx + math.sin(a) * ln / 2.0, top - 0.6 + (k % 2) * 0.5, cz + math.cos(a) * ln / 2.0], [1.6, 1.3, ln],
              "#7a6a58", r=[-0.06, a, 0.0], collide=False)
    roots = []
    for _ in range(60):
        if len(roots) >= 13:
            break
        a = rng.uniform(0.0, math.tau)
        d = rng.uniform(4.6, 12.5)
        x, z = cx + math.sin(a) * d, cz + math.cos(a) * d
        if any(math.hypot(x - u, z - v) < 3.4 for u, v, _w in roots):
            continue
        roots.append((x, z, rng.uniform(0.7, 1.3)))
    for x, z, w in roots:
        py = land.height(x, z) - 0.4
        b.cyl([x, (py + top) / 2.0, z], [w, top - py, w], "#8a7a66")
    for k, (dx, dz, w, h, dy) in enumerate(((0.0, 0.0, 26.0, 9.0, 3.2), (9.0, 4.0, 17.0, 7.0, 2.4),
                                             (-9.0, 3.0, 18.0, 7.5, 2.0), (3.0, -9.0, 17.0, 7.0, 2.2),
                                             (-5.0, -8.0, 16.0, 6.5, 2.6), (6.0, 9.0, 15.0, 6.0, 2.8),
                                             (-7.0, 9.5, 15.0, 6.5, 1.8))):
        b.sphere([cx + dx, top + dy, cz + dz], [w, h, w], ("#3a7a36", "#4a8a3e", "#2e6a30")[k % 3], collide=False)
    RIGS["chickens"].append((cx + 8.0, land.height(cx + 8.0, cz + 6.0), cz + 6.0))
    _keep(rect(cx - 15.0, cx + 15.0, cz - 15.0, cz + 15.0))


def _menehune(b: ArenaArea, land: Land) -> None:
    """Up in the ohia above the Mauka yard: a knee-high stone wall nobody
    admits to building, half done, a few stones waiting beside it."""
    x, z = MENEHUNE
    for k in range(6):
        px = x - 4.5 + k * 1.8
        gy = land.height(px, z) - 0.3
        tiers = 3 if k in (1, 2) else (2 if k in (0, 3) else 1)
        for j in range(tiers):
            b.box([px, gy + j * 0.9 + 0.45, z + (0.12 if (k + j) % 2 else 0.0)], [1.7 - j * 0.1, 0.9, 1.2 - j * 0.05],
                  BASALT if (k + j) % 2 else "#4a4440", studs=True)
    for dx, dz, sx, sy, sz in ((6.0, 2.2, 1.2, 0.8, 1.0), (7.6, 3.4, 1.0, 0.7, 0.9), (6.2, 4.0, 0.9, 0.6, 1.1)):
        gy = land.height(x + dx, z + dz) - 0.2
        b.box([x + dx, gy + sy / 2.0, z + dz], [sx, sy, sz], "#3a3230", studs=True)
    # where the next stones go: up on the two short columns at the end
    slots = []
    for k in (4, 5):
        px = x - 4.5 + k * 1.8
        gy = land.height(px, z) - 0.3
        for j in (1, 2):
            slots.append([round(v, 3) for v in b.at(px, gy + j * 0.9 + 0.45, z + (0.12 if (k + j) % 2 else 0.0))])
    RIGS["menehune"] = ((x, land.height(x, z), z), (x + 3.6, land.height(x + 3.6, z + 1.8), z + 1.8),
                        (x + 6.6, land.height(x + 6.6, z + 3.0), z + 3.0), slots)
    _keep(rect(x - 8.0, x + 10.0, z - 5.0, z + 7.0))


def _lava_fields(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """Up on the old flows under the mountain: spatter cones still glowing
    in their throats, and steam vents fuming through sulphur-yellow
    cracks in the rock."""
    for k, (x, z) in enumerate(SPATTER):
        y = land.height(x, z) - 0.5
        b.box([x, y + 1.5, z], [12.0, 3.0, 12.0], BASALT, studs=True)
        b.box([x + 0.4, y + 4.5, z - 0.3], [8.6, 3.0, 8.6], "#3a3230", studs=True)
        top = y + 6.0
        for dx, dz, sx, sz in ((0.4, -3.05, 7.0, 2.1), (0.4, 2.45, 7.0, 2.1), (-2.65, -0.3, 1.9, 3.4),
                               (3.45, -0.3, 1.9, 3.4)):
            b.box([x + dx, top + 1.0, z + dz], [sx, 2.0, sz], BASALT, studs=True)
        b.box([x + 0.4, top + 0.25, z - 0.3], [4.4, 0.5, 3.4], "#ff6a1a", material="neon", collide=False)
        RIGS["spatter"].append((x + 0.4, top + 0.6, z - 0.3))
        _keep(rect(x - 8.0, x + 8.0, z - 8.0, z + 8.0))
    for k, (x, z) in enumerate(VENTS):
        for j, (dx, dz, sz) in enumerate(((-2.2, 0.4, 1.6), (1.8, -1.2, 1.3), (0.6, 2.2, 1.1), (2.4, 1.6, 0.9))):
            gy = land.height(x + dx, z + dz) - 0.3
            b.box([x + dx, gy + sz * 0.5, z + dz], [sz * 1.4, sz, sz * 1.2], BASALT_LIGHT if j % 2 else "#d8c84a",
                  studs=(j % 2 == 0))
        RIGS["vents"].append((x, land.height(x, z) + 0.3, z))
        _keep(rect(x - 5.0, x + 5.0, z - 5.0, z + 5.0))


# ================================================================== scatter
def _scatter(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """Palms along the shore and round the camp, ohia with their red
    blossoms up on the lava fields, ferns, banana and plumeria, lava rocks,
    chickens everywhere."""
    hx, hz = HALF

    def free(x: float, z: float, r: float, margin: float = 10.0) -> bool:
        return not _blocked(x, z) and not blocked_by(KEEP, x, z, r) and off_lines(LANES, x, z, r, margin) and \
            abs(x) < hx - 6.0 and abs(z) < hz - 6.0 and not any(r2[0] - 2 <= x <= r2[1] + 2 and r2[2] - 2 <= z <= r2[3] + 2
                                                                  for r2 in FIELDS)

    def palm(x: float, z: float) -> bool:
        if z < 120.0:
            return False
        _palm(b, x, z, land.height(x, z), rng.uniform(0.85, 1.2), rng.uniform(0.1, 0.6), rng)
        _keep(rect(x - 2.0, x + 2.0, z - 2.0, z + 2.0))
        return True
    scatter(rng, rect(-hx, hx, 120.0, SEA_Z - 6.0), 34, 900, lambda x, z: free(x, z, 3.0), palm)

    def ohia(x: float, z: float) -> bool:
        if z > -120.0:
            return False
        y = land.height(x, z)
        b.cyl([x, y + 2.5, z], [0.8, 5.0, 0.8], "#5a4a3a")
        b.sphere([x, y + 6.6, z], [6.0, 4.4, 6.0], OHIA, collide=False)
        for k in range(5):
            a = k * 1.26
            b.sphere([x + math.cos(a) * 2.2, y + 7.6 + (k % 2) * 0.8, z + math.sin(a) * 2.2], [0.9, 0.7, 0.9], LEHUA,
                     collide=False)
        _keep(rect(x - 2.0, x + 2.0, z - 2.0, z + 2.0))
        return True
    scatter(rng, rect(-hx, hx, -hz, -120.0), 46, 900, lambda x, z: free(x, z, 3.0), ohia)

    def shrub(x: float, z: float) -> bool:
        y = land.height(x, z)
        if z < -120.0:
            h = rng.uniform(0.9, 1.7)
            b.box([x, y + h / 2.0, z], [rng.uniform(1.6, 3.2), h, rng.uniform(1.4, 2.8)], BASALT_LIGHT, studs=True)
            _keep(rect(x - 2.0, x + 2.0, z - 2.0, z + 2.0))
        elif rng.random() < 0.5:
            b.sphere([x, y + 0.7, z], [2.6, 1.8, 2.6], "#4a9a3a", collide=False)
        else:
            b.cyl([x, y + 1.2, z], [0.5, 2.4, 0.5], "#6a5a4a")
            b.sphere([x, y + 3.0, z], [3.0, 2.2, 3.0], "#3a8a3a", collide=False)
            for k in range(4):
                b.sphere([x + math.cos(k * 1.6) * 1.2, y + 3.6, z + math.sin(k * 1.6) * 1.2], [0.6, 0.6, 0.6],
                         ("#f8f0f0", "#f8d8e0")[k % 2], collide=False)
            _keep(rect(x - 1.5, x + 1.5, z - 1.5, z + 1.5))
        return True
    scatter(rng, rect(-hx, hx, -hz, SEA_Z - 8.0), 150, 1500, lambda x, z: free(x, z, 1.5, 7.0), shrub)
    RIGS["nene"] = [(-200.0, -190.0), (190.0, -165.0)]
    RIGS["chickens"] += [(x, land.height(x, z), z) for x, z in ((110.0, -30.0), (-140.0, 150.0))]


# ==================================================================== edge
def _edge(b: ArenaArea, rng: random.Random) -> None:
    """Steep green pali round three sides, round-crowned ohia along their
    tops and waterfalls down their faces; beyond the north wall the
    volcano itself fills the sky -- a black shield, its summit crater
    glowing, a river of lava down its face, the plume leaning off on the
    trade wind -- and to the south the open sea."""
    hx, hz, m = b.half_x, b.half_z, b.margin
    land = LAND["land"]
    for side, fz in FALLS:
        _keep(rect(-hx if side < 0 else hx - 12.0, -hx + 12.0 if side < 0 else hx, fz - 9.0, fz + 9.0))
    rim(b, land.height, rng, ["#2e4a30", "#3a6a36", "#3e8a3a"], cap="#4a9a3a", trees=OHIA, rise=12.0, spread=8.0,
        step=28.0, keep=KEEP, sides=("z-", "x-", "x+"), tree_shape="round")
    for side, fz in FALLS:
        x = side * (hx + m / 2.0)
        top = max((p["p"][1] + p["s"][1] / 2.0 for p in b.parts[b.start:]
                   if p.get("col") and abs(p["p"][0] - b.ox - x) < p["s"][0] / 2.0 and
                   abs(p["p"][2] - b.oz - fz) < p["s"][2] / 2.0), default=0.0)
        if top <= 0.0:
            continue
        fx = side * (hx - 2.5)
        g = land.height(fx, fz)
        RIGS["falls"].append((side * hx, g, fz, top - g, -side))
        for k, (dx, dz, s) in enumerate(((-1.0, -4.2, 1.6), (-3.4, 3.8, 1.3), (-5.2, -1.6, 0.9), (-1.6, 5.6, 1.1))):
            px, pz = side * (hx + dx), fz + dz
            gy = land.height(px, pz) - 0.3
            b.box([px, gy + s * 0.5, pz], [s * 1.5, s, s * 1.3], "#3a4a3e", studs=True)
    # the volcano: a broad shield, its summit cone, the crater glowing
    z = -hz - m - 360.0
    b.sphere([0.0, 20.0, z], [1100.0, 360.0, 520.0], "#4a4440", collide=False, r=[0.0, 0.02, 0.0])
    b.cone([0.0, 210.0, z + 60.0], [420.0, 140.0, 320.0], "#3a3634", collide=False, r=[0.0, 0.02, 0.0])
    b.cyl([0.0, 255.0, z + 60.0], [92.0, 14.0, 70.0], "#2e2a28", collide=False, r=[0.0, 0.02, 0.0])
    b.sphere([0.0, 266.0, z + 60.0], [60.0, 30.0, 46.0], "#ff6a1a", material="neon", collide=False, r=[0.0, 0.02, 0.0])
    # the lava river down its face, from the crater's lip to the foot

    def face(y: float) -> float:
        cone = z + 60.0 + 160.0 * (280.0 - y) / 140.0 if y >= 140.0 else -1e9
        k = (y - 20.0) / 180.0
        dome = z + 260.0 * math.sqrt(1.0 - k * k) if abs(k) < 1.0 else -1e9
        return max(cone, dome) + 2.0
    pts = []
    y = 250.0
    while y > 34.0:
        pts.append((9.0 * math.sin(y / 27.0) - 4.0, y, face(y)))
        y -= 11.0
    for k, (p, q) in enumerate(zip(pts, pts[1:])):
        dx, dy, dz = q[0] - p[0], q[1] - p[1], q[2] - p[2]
        seg = math.sqrt(dx * dx + dy * dy + dz * dz)
        w = 14.0 + 4.0 * math.sin(k * 1.7)
        b.box([(p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0, (p[2] + q[2]) / 2.0], [w, 3.0, seg + 1.0],
              ("#ff6a1a", "#ff8a2a", "#ff5a12")[k % 3], material="neon", collide=False,
              r=[math.asin(-dy / seg), math.atan2(dx, dz), 0.0])
    backdrop(b, "hills", 0.0, rng, ["#3e8a3a", "#4a9a42", "#3a7a36"], sides=("x-", "x+"), depth=200.0)


# ==================================================================== rigs
def _hgrid(b: ArenaArea, land: Land, x0: float, x1: float, z0: float, z1: float, step: float = 5.0) -> dict:
    nx = int(round((x1 - x0) / step)) + 1
    nz = int(round((z1 - z0) / step)) + 1
    h = [round(land.height(x0 + i * step, z0 + j * step), 1) for j in range(nz) for i in range(nx)]
    wx, _y, wz = b.at(x0, 0.0, z0)
    return {"x0": wx, "z0": wz, "s": step, "nx": nx, "nz": nz, "h": h}


def _rigs(b: ArenaArea, land: Land) -> None:
    wind = [0.5, 0.3]
    yaw = math.atan2(-wind[0], -wind[1])
    for x, y, z, rate, h in RIGS["smoke"]:
        b.rig("rr_smoke", x, y, z, wind=wind, rate=rate, h=h, size=1.6, colour="#e8e4dc")
    for a, q in RIGS["lights"]:
        b.rig("rr_lights", a[0], a[1], a[2], q=list(q), n=10, sag=0.7)
    for x, y, z, rate, h in RIGS["firesmoke"]:
        b.rig("rr_smoke", x, y, z, wind=wind, rate=rate, h=h, size=2.4, colour="#8a8078")
    for x, y, z in RIGS["fireline"]:
        b.rig("rr_flame", x, y, z, s=1.7)
    if RIGS.get("flume"):
        x, y, z = RIGS["flume"][0]
        b.rig("fm_flume", x, y, z, pts=[b.at(*p) for p in RIGS["flume"]])
    if RIGS.get("fountain"):
        x, y, z = RIGS["fountain"]
        b.rig("fm_fountain", x, y, z)
    for k, (x, y, z) in enumerate(RIGS["spatter"]):
        b.rig("fm_spatter", x, y, z, seed=k)
    for k, (x, y, z) in enumerate(RIGS["vents"]):
        b.rig("fm_steam", x, y, z, seed=k + 10, small=1)
    for x, y, z, h, d in RIGS["falls"]:
        b.rig("fm_falls", x, y, z, h=round(h, 2), dir=d)
    if RIGS.get("menehune"):
        p, wall, pile, slots = RIGS["menehune"]
        b.rig("fm_menehune", p[0], p[1], p[2], wall_p=list(wall), pile_p=list(pile), slots=slots)
    if RIGS.get("cows"):
        x, y, z, spots = RIGS["cows"]
        b.rig("fm_cows", x, y, z, anchors=[a for a, _h in spots], ys=[h for _a, h in spots], seed=7)
    if RIGS.get("ballgame"):
        x, y, z = RIGS["ballgame"]
        b.rig("fm_ballgame", x, y, z)
    if RIGS.get("paniolo"):
        x, y, z = RIGS["paniolo"]
        b.rig("fm_paniolo", x, y, z, face=round(math.pi / 2.0, 4))
    if RIGS.get("flywheel"):
        x, y, z = RIGS["flywheel"]
        b.rig("fm_flywheel", x, y, z)
    if RIGS.get("whistle"):
        x, y, z = RIGS["whistle"]
        b.rig("fm_whistle", x, y, z)
    palms = RIGS["palms"]
    for k in range(0, len(palms), 12):
        batch = [b.at(x, y, z) + [round(s, 2)] for x, y, z, s in palms[k:k + 12]]
        cx = sum(p[0] for p in batch) / len(batch) - b.ox
        cz = sum(p[2] for p in batch) / len(batch) - b.oz
        b.rig("fm_palms", cx, 0.0, cz, crowns=batch, seed=k)
    for k, (x, y, z) in enumerate(RIGS["steam"]):
        b.rig("fm_steam", x, y, z, seed=k)
    for k, (x, y, z) in enumerate(RIGS["torches"]):
        b.rig("rr_flame", x, y, z, s=0.4)
    for k, (x, y, z) in enumerate(RIGS["chickens"]):
        b.rig("fm_chickens", x, y, z, n=4, seed=k)
    for k, (x, z) in enumerate(RIGS.get("nene", [])):
        b.rig("fm_nene", x, land.height(x, z), z, n=4, seed=k, ground=_hgrid(b, land, x - 25.0, x + 25.0, z - 20.0, z + 20.0))
    if RIGS.get("surf"):
        x, y, z = RIGS["surf"]
        b.rig("fm_surf", x, y, z, w=2.0 * HALF[0], seed=1)
        b.rig("fm_surfers", -40.0, y, z + 4.0, n=4)
        b.rig("fm_canoe", 120.0, y, z + 10.0, r=90.0)
        b.rig("fm_whale", 60.0, y, HALF[1] + 160.0)
    if RIGS.get("hula"):
        x, y, z = RIGS["hula"]
        b.rig("fm_hula", x, y, z, n=4)
    if RIGS.get("crane"):
        x, y, z = RIGS["crane"]
        b.rig("fm_crane", x, y, z)
    if RIGS.get("beam"):
        x, y, z = RIGS["beam"]
        b.rig("fm_beam", x, y, z)
    if RIGS.get("honu"):
        x, y, z = RIGS["honu"]
        b.rig("fm_honu", x, y, z)
    if RIGS.get("tiki"):
        x, y, z = RIGS["tiki"]
        b.rig("fm_tiki", x, y, z)
    if RIGS.get("horses"):
        x, y, z = RIGS["horses"]
        extra = {}
        if RIGS.get("paniolo"):
            # the horses keep out of the way of the paniolo and his lariat
            # (a horse's body reaches a few units past where it stands)
            px, py, pz = RIGS["paniolo"]
            lo, hi = b.at(px - 7.0, py, pz - 7.0), b.at(px + 7.0, py, pz + 7.0)
            extra["avoid"] = [[lo[0], hi[0], lo[2], hi[2]]]
        b.rig("rr_cattle", x, y, z, w=36.0, d=24.0, n=3, beast="horse", seed=2, **extra)
    if RIGS.get("canetrain"):
        x, y, z, r = RIGS["canetrain"]
        b.rig("fm_canetrain", x, y, z, r=r)
    if RIGS.get("carrier"):
        a, q = RIGS["carrier"]
        b.rig("fm_carrier", a[0], a[1], a[2], q=list(q))
    if RIGS.get("bell"):
        x, y, z = RIGS["bell"]
        b.rig("fm_bell", x, y, z)
    if RIGS.get("seismo"):
        x, y, z = RIGS["seismo"]
        b.rig("fm_seismo", x, y, z)
    b.rig("fm_plume", 0.0, 272.0, -HALF[1] - b.margin - 300.0)
    b.rig("fm_rainbow", -120.0, 0.0, 120.0, r=160.0)
    b.rig("fm_shower", 0.0, 60.0, 0.0, half=HALF[0])
    b.rig("fm_birds", -40.0, 40.0, 60.0, r=60.0, n=6)
    for k, row in enumerate(RIGS["folk"]):
        a, q, role = row[:3]
        extra = dict(row[3]) if len(row) > 3 else {}
        if extra.get("spots"):
            # where each of them stands, and which way they face
            extra["spots"] = [b.at(x, y, z) + [face] for x, y, z, face in extra["spots"]]
        b.rig("fm_folk", a[0], a[1], a[2], q=list(q), role=role, seed=k, **extra)
