"""Neon Night Market -- two tramways through a hillside harbour city on the
night of the dragon festival: neon blade signs stacked up every tenement,
food stalls steaming under strings of red lanterns, the opera on its stage,
the pagoda lit up on Temple Hill -- and down Dragon Avenue, across both
lines, the dragon dance.

Layout (north is -z)::

    z -250  tenements, the bird market   Dragon Avenue's north gate   TEMPLE HILL: the pagoda, the hall, the bell
            NORTH GATE YARD (lane a) -- the line runs east along the old wall ...       ... TEMPLE HILL station (lane b end)
    z    0  the West Gate   noodle alley   the tea house  -X- the plaza  the stalls | DRAGON AVENUE | the arcade   the hotel
            SOUTH GATE YARD (lane b)                       the opera stage                         ... TRAM DEPOT (lane a end)
    z +250  the moon garden: the moon gate, the lotus pond   the fish market   Dragon Avenue's south gate   the tram sheds

The twist (``sweep``, style ``dragon``): every minute or so the dragon dance
comes down Dragon Avenue -- out of the north gate or the south -- and both
crossings are shut while it goes by; anybody on the avenue in its way is
knocked flat.  Strike one of the festival gongs by the crossings (hold E)
to start the next dance down on the other cart.
"""
from __future__ import annotations

import math
import random

from ..kit import (WARM, WOOD, WOOD_DARK, ArenaArea, backdrop, building, flight, gable, ground, rect, sign_decal, slab,
                   threshold, wall_sign)
from . import common, rails
from .land import Land, densify, world_lane
from .newlines import blocked_by, lay_piece, levers_at, off_lines, scatter, smooth, start_yard, terminus
from .rails import beside, fillet, mirror

HALF = (400.0, 250.0)
SKY = {"top": "#070b26", "horizon": "#4a2462", "sun": [-0.35, 0.55, 0.5], "clouds": 0.35, "tint": "#a0aaff"}
AMBIENT = "#6c6c9c"
GROUND = "#34343e"
FOG = 760.0

# --------------------------------------------------------------- palette
ASPHALT = "#3a3a44"
STONE = "#5a5a66"
PAVE = "#4a4a54"
AVENUE = "#5a3a3a"
GRASS = "#3a6a3a"
HILL = "#3e5e3a"
LACQUER = "#b8202a"
LACQUER_DARK = "#7a1a1e"
GOLD = "#e8b23a"
JADE = "#2a8a6a"
TILE = "#2e6a4a"
INK = "#1a1820"
CREAM = "#f2e8d4"
WHITE_WALL = "#e8e4dc"
CONCRETE = ("#6a6a74", "#7a7a82", "#5e6270", "#7a7064", "#6a5e5a", "#585e6a")
NEON = ("#ff3a8a", "#3af0ff", "#ffe23a", "#7aff5a", "#ff6a2a", "#c84aff")
AWNINGS = ("#c8282a", "#2a7a5a", "#e8a62a", "#3a5aa8", "#a83a7a", "#d8642a")

# ----------------------------------------------------------------- lanes
WAY = [(-372.0, -150.0), (-260.0, -150.0), (-190.0, -112.0), (-112.0, -112.0), (-40.0, -30.0), (40.0, 30.0),
       (112.0, 112.0), (190.0, 112.0), (260.0, 150.0), (372.0, 150.0)]
TOWN = 7.0
PROFILE_X = [(-400.0, 0.0), (-300.0, 0.0), (-230.0, 2.0), (-150.0, 5.0), (-70.0, TOWN), (70.0, TOWN),
             (150.0, 9.0), (230.0, 12.0), (300.0, 14.0), (400.0, 14.0)]


def _profile(x: float) -> float:
    for (x0, y0), (x1, y1) in zip(PROFILE_X, PROFILE_X[1:]):
        if x <= x1:
            k = 0.0 if x1 <= x0 else max(0.0, (x - x0) / (x1 - x0))
            return y0 + (y1 - y0) * k
    return PROFILE_X[-1][1]


LANE_A = [(round(x, 4), round(z, 4)) for x, z in densify(fillet(WAY, radius=40.0, step=4.0), 6.0)]
YS = [round(_profile(x), 3) for x, _z in LANE_A]
LANE_B = mirror(LANE_A)
LANES = (LANE_A, LANE_B)
LANE_OF = {"a": LANE_A, "b": LANE_B}
END_Y = PROFILE_X[-1][1]

# ------------------------------------------------------- Dragon Avenue
AVE_X = 140.0                   # the parade's avenue, north to south across both lines
AVE_HALF = 9.0                  # its paved width either side of the middle
CROSS_Y = _profile(AVE_X)       # the lines cross it at z = +-112, at this height
PARADE_END = 276.0              # the dance runs on out of sight past the gates


def _ave_y(z: float) -> float:
    z = max(-HALF[1], min(HALF[1], z))
    return round(CROSS_Y + 1.6 * math.cos(math.pi * z / 224.0), 3)


PARADE = [(AVE_X, float(z)) for z in range(-int(PARADE_END), int(PARADE_END) + 1, 6)]
SPEED = 15.0
LENGTH = 74.0
GONGS = ((154.0, -97.0), (154.0, 97.0))

# ------------------------------------------------------------ the places
PLAZA = rect(-36.0, 36.0, -28.0, 28.0)
DUMPLING = rect(-20.0, 20.0, -82.0, -60.0)
OPERA = rect(-22.0, 22.0, 58.0, 76.0)
TEAHOUSE = rect(-98.0, -72.0, -18.0, 18.0)
STALL_X = (66.0, 122.0)
STALL_ROWS = (-22.0, -8.0, 8.0, 22.0)
ARCADE = rect(160.0, 222.0, -48.0, 48.0)
HOTEL = rect(298.0, 354.0, -34.0, 34.0)
TEMPLE = rect(196.0, 244.0, -240.0, -208.0)
PAGODA = (302.0, -214.0)
BELL = (262.0, -190.0)
DEPOT_SHED = rect(232.0, 306.0, 186.0, 238.0)
GARDEN = rect(-244.0, -136.0, 160.0, 242.0)
POND = rect(-226.0, -160.0, 190.0, 230.0)
ALLEY = rect(-252.0, -134.0, -8.0, 8.0)        # the noodle alley's street
FISH = rect(-60.0, -10.0, 178.0, 200.0)
BIRDS = (-250.0, -205.0)
WEST_GATE = (-400.0, 0.0)
LIONS = (-104.0, -214.0)
GATE_HALF = 22.0                                # the West Gate's tower, either side of the middle
BLOCK = 42.0                                    # the city's blocks, and the streets between them
STREET = 13.0
GRID0 = (-378.5, -241.0)                        # the north-west corner of the first block


def _street(v: float, v0: float) -> bool:
    """Is this coordinate in one of the streets between the blocks?"""
    return (v - v0 + STREET) % (BLOCK + STREET) < STREET                        # (the lion dancers practising up a back street)
DEPOTS = (("a", 0.40, 1.0, "TEA HOUSE STOP", 1, LACQUER),
          ("a", 0.77, -1.0, "ARCADE STOP", 2, JADE),
          ("b", 0.40, -1.0, "OPERA STOP", 1, JADE),
          ("b", 0.77, 1.0, "PAGODA STOP", 2, LACQUER))
COAL = ((-200.0, -46.0), (-200.0, 46.0), (112.0, -58.0), (112.0, 58.0))
LEVER_SPOTS = {"a": ((0.22, 1.0), (0.60, -1.0)), "b": ((0.22, -1.0), (0.60, 1.0))}

KEEP: list = []
BASES: dict = {}
RIGS: dict = {}
LAND: dict = {}
PADS: dict = {}


def build(b: ArenaArea) -> None:
    rng = random.Random(0x4E17)
    del KEEP[:]
    BASES.clear()
    RIGS.clear()
    PADS.clear()
    for key in ("smoke", "lights", "folk", "steam", "flames", "woks", "lanterns", "neon", "laundry", "ac",
                "firecrackers", "incense", "scooters", "signs", "cats", "moths"):
        RIGS[key] = []
    land = _land()
    LAND["land"] = land
    cross_d = {lane: _cross_d(LANE_OF[lane]) for lane in ("a", "b")}
    b.extra.update({
        "accent": "#ff3a8a", "twist": "sweep",
        "lanes": {"a": world_lane(b, LANE_A, YS), "b": world_lane(b, LANE_B, YS)},
        "names": {"a": "the Jade line", "b": "the Gold line"},
        "sweep": {"style": "dragon", "path": [b.at(x, _ave_y(z), z) for x, z in PARADE],
                  "speed": SPEED, "length": LENGTH, "half": AVE_HALF - 1.0, "every": [48.0, 66.0],
                  "cross": {lane: round(PARADE_END + (112.0 if lane == "a" else -112.0), 2) for lane in ("a", "b")},
                  "show": [PARADE_END - HALF[1] - 8.0, PARADE_END + HALF[1] + 8.0],
                  "gates": _gate_specs(b, cross_d)},
    })
    ground(b, ASPHALT, soil="#2a2a30")
    land.build(b, ASPHALT)
    _tracks(b)
    start_yard(b, "a", LANE_A, 1.0, "NORTH GATE YARD", LACQUER, KEEP, sign_bg=CREAM, sign_fg=INK)
    start_yard(b, "b", LANE_B, -1.0, "SOUTH GATE YARD", JADE, KEEP, sign_bg=CREAM, sign_fg=INK)
    terminus(b, "a", LANE_A, -1.0, "TRAM DEPOT", LACQUER, KEEP, base=END_Y, sign_bg=CREAM, sign_fg=INK,
             house=_terminus_house)
    terminus(b, "b", LANE_B, 1.0, "TEMPLE HILL", JADE, KEEP, base=END_Y, sign_bg=CREAM, sign_fg=INK,
             house=_terminus_house)
    common.place_depots(b, DEPOTS, LANE_OF, BASES, KEEP)
    levers_at(b, land, LANE_OF, LEVER_SPOTS, KEEP)
    common.place_coal(b, COAL, BASES, rng, KEEP)
    _keep(rect(-HALF[0], -HALF[0] + 64.0, -GATE_HALF - 8.0, GATE_HALF + 8.0))   # (the square before the West Gate)
    _avenue(b, land, rng)
    _plaza(b, land)
    _dumpling(b, land)
    _opera(b, land)
    _teahouse(b, land)
    _stalls(b, land, rng)
    _arcade(b, land)
    _hotel(b, land)
    _temple_hill(b, land, rng)
    _tram_depot(b, land)
    _garden(b, land, rng)
    _alley(b, land, rng)
    _fish_market(b, land)
    _bird_market(b, land)
    _lion_street(b, land)
    _catenary(b, land)
    _city(b, land, rng)
    _edge(b, rng)
    _rigs(b, land)
    for x, z, name in ((-350, -150, "North Gate Yard"), (-350, 150, "South Gate Yard"), (0, 0, "the plaza"),
                       (AVE_X, 0, "Dragon Avenue"), (AVE_X, -244, "the north gate"), (AVE_X, 244, "the south gate"),
                       (0, -71, "the dumpling house"), (0, 67, "the opera stage"), (-85, 0, "the tea house"),
                       (94, 0, "the stalls"), (191, 0, "the arcade"), (326, 0, "the Golden Dragon Hotel"),
                       (220, -224, "the temple"), (PAGODA[0], PAGODA[1], "the pagoda"), (297, 210, "the tram sheds"),
                       (-190, 200, "the moon garden"), (-193, 0, "noodle alley"), (-35, 189, "the fish market"),
                       (BIRDS[0], BIRDS[1], "the bird market"), (-380, 0, "the West Gate"),
                       (330, -150, "Temple Hill station"), (330, 150, "Tram Depot station"),
                       (GONGS[0][0], GONGS[0][1], "the north gong"), (GONGS[1][0], GONGS[1][1], "the south gong")):
        b.landmark(float(x), float(z), name)
    b.camera(-50.0, 34.0, 70.0, 20.0, 8.0, -10.0)
    b.camera(176.0, 30.0, 120.0, AVE_X - 2.0, 8.0, 30.0)
    b.camera(150.0, 40.0, -130.0, 290.0, 20.0, -215.0)
    b.camera(-120.0, 26.0, 120.0, -190.0, 6.0, 205.0)


def _keep(area) -> None:
    KEEP.append(area)


def _blocked(x: float, z: float) -> bool:
    return blocked_by(KEEP, x, z) or abs(x - AVE_X) < AVE_HALF + 2.0


def _cross_d(path) -> float:
    """How far along a lane it meets the avenue."""
    walked = 0.0
    for (x0, z0), (x1, z1) in zip(path, path[1:]):
        seg = math.hypot(x1 - x0, z1 - z0)
        if (x0 - AVE_X) * (x1 - AVE_X) <= 0.0 and x1 != x0:
            return walked + seg * (AVE_X - x0) / (x1 - x0)
        walked += seg
    return walked / 2.0


def _gate_specs(b: ArenaArea, cross_d):
    """The festival barriers (their arms the client's): on each lane, one on
    each side of the avenue, to the right of the way the cart comes."""
    out = []
    for lane, path in (("a", LANE_A), ("b", LANE_B)):
        d_x = cross_d[lane]
        for along, side in ((-13.0, 1.0), (13.0, -1.0)):
            x, z, yaw = beside(path, d_x + along, side * 4.8)
            lx, lz, lyaw = rails.at(path, d_x + along)
            arm_yaw = math.atan2(lx - x, lz - z)
            fx, fz = math.sin(lyaw), math.cos(lyaw)
            facing = -1.0 if along < 0 else 1.0
            y = _profile(x)
            lamps = [b.at(x + fx * facing * 0.7 * k, y + 4.4, z + fz * facing * 0.7 * k) for k in (-1, 1)]
            out.append({"p": b.at(x, y + 4.2, z), "yaw": round(arm_yaw, 4), "len": 8.6, "lane": lane,
                        "lamps": lamps, "post": [round(x, 2), round(z, 2)], "face": round(lyaw, 4)})
    return out


# ==================================================================== land
def _height(x: float, z: float) -> float:
    h = _profile(min(max(x, -400.0), 400.0)) + 1.0
    h += 1.3 * math.sin(x / 37.0 + z / 59.0 + 0.6) + 1.0 * math.sin(z / 29.0 - x / 47.0 + 1.1)
    out = smooth((abs(x) - 70.0) / 60.0) * 0.6 + smooth((abs(z) - 50.0) / 60.0) * 0.4
    h += out * 2.8 * math.sin(x / 61.0 - z / 83.0 + 2.2) * math.cos(z / 43.0 + x / 131.0)
    # Temple Hill rising in the north-east
    d = math.hypot((x - 280.0) / 90.0, (z + 222.0) / 46.0)
    h += 9.0 * smooth(1.0 - d)
    # the garden's hollow in the south-west
    d = math.hypot((x + 190.0) / 70.0, (z - 205.0) / 45.0)
    h -= 1.5 * smooth(1.0 - d)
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
    _pad("plaza", rect(-40.0, 40.0, -32.0, 32.0), TOWN, 10.0, land)
    for key, area in (("dumpling", rect(DUMPLING[0] - 4.0, DUMPLING[1] + 4.0, DUMPLING[2] - 4.0, DUMPLING[3] + 10.0)),
                      ("opera", rect(OPERA[0] - 4.0, OPERA[1] + 4.0, OPERA[2] - 24.0, OPERA[3] + 4.0)),
                      ("teahouse", rect(TEAHOUSE[0] - 4.0, TEAHOUSE[1] + 12.0, TEAHOUSE[2] - 4.0, TEAHOUSE[3] + 4.0)),
                      ("stalls", rect(STALL_X[0] - 4.0, STALL_X[1] + 2.0, -32.0, 32.0))):
        _pad(key, area, TOWN, 8.0, land)
    _pad("arcade", rect(ARCADE[0] - 6.0, ARCADE[1] + 4.0, ARCADE[2] - 4.0, ARCADE[3] + 4.0), None, 8.0, land)
    _pad("hotel", rect(HOTEL[0] - 8.0, HOTEL[1] + 6.0, HOTEL[2] - 6.0, HOTEL[3] + 6.0), None, 8.0, land)
    _pad("temple", rect(TEMPLE[0] - 6.0, TEMPLE[1] + 6.0, TEMPLE[2] - 4.0, TEMPLE[3] + 14.0), None, 6.0, land)
    _pad("pagoda", rect(PAGODA[0] - 10.0, PAGODA[0] + 10.0, PAGODA[1] - 10.0, PAGODA[1] + 12.0), None, 6.0, land)
    _pad("bell", rect(BELL[0] - 6.0, BELL[0] + 6.0, BELL[1] - 6.0, BELL[1] + 6.0), None, 5.0, land)
    _pad("depot", rect(DEPOT_SHED[0] - 4.0, DEPOT_SHED[1] + 4.0, DEPOT_SHED[2] - 6.0, DEPOT_SHED[3] + 4.0), None,
         8.0, land)
    _pad("garden", GARDEN, None, 6.0, land)
    _pad("alley", rect(ALLEY[0], ALLEY[1], ALLEY[2] - 12.0, ALLEY[3] + 12.0), None, 6.0, land)
    _pad("fish", rect(FISH[0] - 4.0, FISH[1] + 4.0, FISH[2] - 6.0, FISH[3] + 4.0), None, 6.0, land)
    _pad("birds", rect(BIRDS[0] - 14.0, BIRDS[0] + 14.0, BIRDS[1] - 10.0, BIRDS[1] + 10.0), None, 5.0, land)
    _pad("lions", rect(LIONS[0] - 12.0, LIONS[0] + 12.0, LIONS[1] - 10.0, LIONS[1] + 10.0), None, 5.0, land)
    for k, (gx, gz) in enumerate(GONGS):
        _pad("gong%d" % k, rect(gx - 4.0, gx + 4.0, gz - 4.0, gz + 4.0), None, 4.0, land)
    common.plan_depots(land, DEPOTS, LANE_OF, YS, BASES)
    common.plan_coal(land, COAL, BASES)
    # Dragon Avenue: one even grade from gate to gate
    for i, j, x, z in land.cells():
        if abs(x - AVE_X) <= AVE_HALF and land.pin[j][i] is None:
            land.pin[j][i] = math.floor(_ave_y(z) * 4.0) / 4.0
    for path in LANES:
        land.pin_path(path, YS, half=7.0, blend=10.0)
    for sz in (1.0, -1.0):
        land.flatten(rect(296.0, 390.0, sz * 150.0 - 7.0, sz * 150.0 + 7.0), END_Y)
        land.flatten(rect(300.0, 392.0, min(sz * 157.0, sz * 196.0), max(sz * 157.0, sz * 196.0)), END_Y, 8.0)

    def paint(x: float, z: float, h: float):
        if abs(x - AVE_X) <= AVE_HALF:
            return AVENUE
        if PLAZA[0] <= x <= PLAZA[1] and PLAZA[2] <= z <= PLAZA[3]:
            return STONE
        if GARDEN[0] <= x <= GARDEN[1] and GARDEN[2] <= z <= GARDEN[3]:
            return GRASS
        if math.hypot((x - 280.0) / 90.0, (z + 222.0) / 46.0) < 0.9:
            return HILL
        if ALLEY[0] <= x <= ALLEY[1] and abs(z) <= 14.0:
            return "#4a4048"
        if _street(x, GRID0[0]) or _street(z, GRID0[1]):
            return None
        return PAVE

    land.colour(paint)
    return land


# =================================================================== tracks
def _tracks(b: ArenaArea) -> None:
    for lane, path in (("a", LANE_A), ("b", LANE_B)):
        lay_piece(b, path, YS, rise=0.0 if lane == "a" else 0.006, ballast="#4a4a50")


def _catenary(b: ArenaArea, land: Land) -> None:
    """The tramways' overhead: a pole every so far along each line, its arm
    out over the track and the wire slung from arm to arm."""
    for lane, path, side in (("a", LANE_A, 1.0), ("b", LANE_B, -1.0)):
        total = rails.length(path)
        d = 30.0
        last = None
        while d < total - 40.0:
            x, z, yaw = beside(path, d, side * 4.6)
            tx, tz, _ = rails.at(path, d)
            if _blocked(x, z) or not off_lines(LANES, x, z, 1.0, 4.0):
                last = None
                d += 15.0
                continue
            g = land.height(x, z) - 0.3
            ty = _profile(tx) + 9.6
            b.box([x, (g + ty + 0.6) / 2.0, z], [0.5, ty + 0.6 - g, 0.5], "#3a3a44", material="metal")
            ax, az = (x + tx) / 2.0, (z + tz) / 2.0
            b.box([ax, ty + 0.3, az], [0.24, 0.24, math.hypot(tx - x, tz - z) + 0.4], "#3a3a44", material="metal",
                  r=[0.0, math.atan2(tx - x, tz - z), 0.0], collide=False)
            here = (tx, ty, tz)
            if last is not None:
                lx, ly, lz = last
                span = math.hypot(tx - lx, tz - lz)
                b.box([(tx + lx) / 2.0, (ty + ly) / 2.0, (tz + lz) / 2.0], [0.08, 0.08, span], "#1a1a22",
                      r=[math.atan2(ly - ty, span), math.atan2(tx - lx, tz - lz), 0.0], collide=False)
            last = here
            _keep(rect(x - 1.5, x + 1.5, z - 1.5, z + 1.5))
            d += 30.0


# ================================================================ helpers
FACE_YAW = {"z+": 0.002, "z-": math.pi + 0.002, "x+": math.pi / 2.0 + 0.002, "x-": -math.pi / 2.0 + 0.002}
FACE_OUT = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}


def _panel(b: ArenaArea, area, side: str, y0: float, y1: float, decal: str, colour: str = "#ffffff",
           neon: bool = True, inset: float = 0.3) -> None:
    """A painted face over one side of a block (its decal is the client's):
    a thin sheet just proud of the wall, turned to face out."""
    x0, x1, z0, z1 = area
    ox, oz = FACE_OUT[side]
    if side in ("z+", "z-"):
        w = x1 - x0 - inset * 2.0
        cx, cz = (x0 + x1) / 2.0, (z1 if side == "z+" else z0) + oz * 0.07
    else:
        w = z1 - z0 - inset * 2.0
        cx, cz = (x1 if side == "x+" else x0) + ox * 0.07, (z0 + z1) / 2.0
    b.box([cx, (y0 + y1) / 2.0, cz], [w, y1 - y0, 0.1], colour, r=[0.0, FACE_YAW[side], 0.0], collide=False,
          material="neon" if neon else "", decal=decal)


def _blade(b: ArenaArea, x: float, z: float, y: float, h: float, side: str, decal: str, colour: str) -> None:
    """A neon blade sign standing out from a wall: a lit face to each way
    along the street."""
    ox, oz = FACE_OUT[side]
    cx, cz = x + ox * 1.4, z + oz * 1.4
    if side in ("z+", "z-"):
        for yaw in (math.pi / 2.0 + 0.002, -math.pi / 2.0 + 0.002):
            b.box([cx + math.sin(yaw) * 0.12, y + h / 2.0, cz], [2.4, h, 0.12], colour, r=[0.0, yaw, 0.0],
                  collide=False, material="neon", decal=decal)
    else:
        for yaw in (0.002, math.pi + 0.002):
            b.box([cx, y + h / 2.0, cz + math.cos(yaw) * 0.12], [2.4, h, 0.12], colour, r=[0.0, yaw, 0.0],
                  collide=False, material="neon", decal=decal)


def _block(b: ArenaArea, area, base: float, h: float, faces, rng: random.Random, shop: bool = True,
           blades: int = 1, roof: bool = True) -> None:
    """A tenement block: solid, its street faces painted with windows (lit,
    dark, curtained, a TV's blue), shopfronts across the ground floor under
    awnings, a neon blade sign or two, tanks and air-conditioners on the
    roof."""
    x0, x1, z0, z1 = area
    b.box([(x0 + x1) / 2.0, (base - 0.6 + base + h) / 2.0, (z0 + z1) / 2.0], [x1 - x0, h + 0.6, z1 - z0],
          rng.choice(CONCRETE))
    for side in faces:
        _panel(b, area, side, base + 4.6, base + h - 0.5, "nm_win%d" % rng.randint(1, 4))
        if shop:
            _panel(b, area, side, base + 0.1, base + 4.0, "nm_shop%d" % rng.randint(1, 6), inset=0.6)
            ox, oz = FACE_OUT[side]
            if side in ("z+", "z-"):
                b.box([(x0 + x1) / 2.0, base + 4.3, (z1 if side == "z+" else z0) + oz * 1.0],
                      [x1 - x0 - 1.0, 0.3, 2.0], rng.choice(AWNINGS), collide=False, r=[oz * 0.18, 0.0, 0.0])
            else:
                b.box([(x1 if side == "x+" else x0) + ox * 1.0, base + 4.3, (z0 + z1) / 2.0],
                      [2.0, 0.3, z1 - z0 - 1.0], rng.choice(AWNINGS), collide=False, r=[0.0, 0.0, -ox * 0.18])
    for k in range(blades if faces else 0):
        side = faces[k % len(faces)]
        if side in ("z+", "z-"):
            x, z = x0 + (x1 - x0) * (0.2 + 0.6 * rng.random()), (z1 if side == "z+" else z0)
        else:
            x, z = (x1 if side == "x+" else x0), z0 + (z1 - z0) * (0.2 + 0.6 * rng.random())
        sh = min(h - 7.0, rng.uniform(7.0, 12.0))
        if sh > 4.0:
            _blade(b, x, z, base + 5.6, sh, side, "nm_glyph%d" % rng.randint(1, 6), rng.choice(NEON))
    if roof:
        top = base + h
        if (x1 - x0) > 10.0 and (z1 - z0) > 10.0:
            tx, tz = x0 + 3.5 + rng.random() * (x1 - x0 - 7.0), z0 + 3.5 + rng.random() * (z1 - z0 - 7.0)
            b.cyl([tx, top + 1.6, tz], [4.0, 3.2, 4.0], "#8a8a8a")
        for k in range(rng.randint(1, 3)):
            ax, az = x0 + 2.0 + rng.random() * (x1 - x0 - 4.0), z0 + 2.0 + rng.random() * (z1 - z0 - 4.0)
            ah = 1.0 + k * 0.17
            b.box([ax, top + ah / 2.0, az], [2.2, ah, 1.6], "#b8b8b4")
        if faces:
            side = faces[0]
            ox, oz = FACE_OUT[side]
            if side in ("z+", "z-"):
                RIGS["ac"].append((x0 + (x1 - x0) * rng.uniform(0.2, 0.8), base + rng.uniform(6.0, h - 3.0),
                                   (z1 if side == "z+" else z0) + oz * 0.8, side))
            else:
                RIGS["ac"].append(((x1 if side == "x+" else x0) + ox * 0.8, base + rng.uniform(6.0, h - 3.0),
                                   z0 + (z1 - z0) * rng.uniform(0.2, 0.8), side))
    _keep(rect(x0 - 2.5, x1 + 2.5, z0 - 2.5, z1 + 2.5))


def _roof(b: ArenaArea, area, y: float, colour: str, tiers: int = 3, eave: float = 1.6, along: str = "x") -> None:
    """A Chinese roof: stepped tiers of glazed tile, sweeping out past the
    walls, gold ridge ends turned up at the corners."""
    x0, x1, z0, z1 = area
    for k in range(tiers):
        inset = k * 1.6
        th = 1.0 if k < tiers - 1 else 0.8
        b.box([(x0 + x1) / 2.0, y + k * 1.0 + th / 2.0, (z0 + z1) / 2.0],
              [x1 - x0 + eave * 2.0 - inset * 2.0, th, z1 - z0 + eave * 2.0 - inset * 2.0], colour)
    top = y + (tiers - 1) * 1.0 + 0.8 + 0.3
    if along == "x":
        b.box([(x0 + x1) / 2.0, top, (z0 + z1) / 2.0], [x1 - x0 + eave * 2.0 - (tiers - 1) * 3.2 - 0.4, 0.6, 1.0],
              GOLD)
    else:
        b.box([(x0 + x1) / 2.0, top, (z0 + z1) / 2.0], [1.0, 0.6, z1 - z0 + eave * 2.0 - (tiers - 1) * 3.2 - 0.4],
              GOLD)
    for cx in (x0 - eave + 0.4, x1 + eave - 0.4):
        for cz in (z0 - eave + 0.4, z1 + eave - 0.4):
            b.box([cx, y + 1.2, cz], [0.8, 0.8, 0.8], GOLD, collide=False, r=[0.5, math.atan2(cx - (x0 + x1) / 2.0,
                                                                                              cz - (z0 + z1) / 2.0), 0.0])


def _shophouse(b: ArenaArea, area, base: float, h: float, facing: str, colour: str, sign: str,
               sign_bg: str = LACQUER, sign_fg: str = GOLD, roof: str = TILE) -> None:
    """A shop you can walk into: an open front, lit inside, its name over
    the door, a tiled roof."""
    x0, x1, z0, z1 = area
    along_x = facing in ("z-", "z+")
    lo, hi = (x0, x1) if along_x else (z0, z1)
    mid = (lo + hi) / 2.0
    door = min(hi - lo - 4.0, 8.0)
    building(b, area, base, h, colour, roof_colour=roof,
             doors={facing: [(mid - door / 2.0, mid + door / 2.0, base + 5.2)]},
             windows={facing: [(lo + 1.4, mid - door / 2.0 - 1.0, base + 2.0, base + 4.6),
                               (mid + door / 2.0 + 1.0, hi - 1.4, base + 2.0, base + 4.6)]},
             glass=True, lights=WARM)
    threshold(b, area, facing, (mid - door / 2.0, mid + door / 2.0), y0=base)
    _roof(b, area, base + h + 1.2, roof, 3, 1.4, "x" if along_x else "z")
    w = min(hi - lo - 2.0, max(6.0, len(sign) * 0.9))
    face = {"z+": z1, "z-": z0, "x+": x1, "x-": x0}[facing]
    out = 0.36 if facing.endswith("+") else -0.36
    if along_x:
        wall_sign(b, mid, base + h - 1.0, face + out, w, 1.4, sign_decal(sign, sign_bg, sign_fg, w / 1.4), facing,
                  sign_bg)
    else:
        wall_sign(b, face + out, base + h - 1.0, mid, w, 1.4, sign_decal(sign, sign_bg, sign_fg, w / 1.4), facing,
                  sign_bg)
    _keep(rect(x0 - 3.0, x1 + 3.0, z0 - 3.0, z1 + 3.0))


def _terminus_house(b: ArenaArea, area, sz: float, roof: str) -> None:
    facing = "z-" if sz > 0 else "z+"
    _shophouse(b, area, END_Y, 8.0, facing, CREAM, "TICKETS", roof=TILE if sz < 0 else LACQUER_DARK)


def _lantern_line(a, q, n: int = 9) -> None:
    """A string of red lanterns slung between two points (the client's)."""
    RIGS["lanterns"].append((a, q, n))


# ================================================================ the avenue
def _avenue(b: ArenaArea, land: Land, rng: random.Random) -> None:
    """Dragon Avenue: red-paved from the north gate to the south, its gates
    -- a tall paifang at each end, the dark of the street running on under
    the buildings beyond -- shops shoulder to shoulder down both sides,
    lanterns strung across, the festival gongs on their stands by the two
    crossings, and the barriers that come down when the dragon dances."""
    hx, hz, m = b.half_x, b.half_z, b.margin
    for side in (-1.0, 1.0):
        zc = side * (hz + m / 2.0)
        # the dark street running on under the buildings beyond the gate
        b.box([AVE_X, 6.0 + _ave_y(side * hz), side * (hz + m * 0.7)], [AVE_HALF * 2.0, 12.0, m * 0.6], "#07070a")
        # the paifang: red columns, gold-trimmed beams, a tiled roof
        y = _ave_y(side * (hz - 4.0))
        zg = side * (hz - 4.0)
        for px in (AVE_X - AVE_HALF - 1.4, AVE_X + AVE_HALF + 1.4, AVE_X - AVE_HALF - 7.0, AVE_X + AVE_HALF + 7.0):
            tall = abs(px - AVE_X) < AVE_HALF + 3.0
            b.box([px, y + (16.0 if tall else 11.0) / 2.0 - 0.4, zg], [1.6, (16.0 if tall else 11.0) + 0.8, 1.6],
                  LACQUER)
            b.box([px, y + 0.4, zg], [2.4, 0.8, 2.4], "#3a3a40")
        b.box([AVE_X, y + 13.6, zg], [AVE_HALF * 2.0 + 6.0, 1.6, 1.2], LACQUER_DARK)
        b.box([AVE_X, y + 15.1, zg], [AVE_HALF * 2.0 + 4.0, 1.6, 1.0], GOLD, collide=False)
        b.box([AVE_X, y + 14.4, zg - side * 0.66], [10.0, 2.4, 0.12], LACQUER, collide=False,
              r=[0.0, (0.002 if side < 0 else math.pi + 0.002), 0.0],
              decal=sign_decal("DRAGON AVENUE", LACQUER, GOLD, 10.0 / 2.4))
        _roof(b, rect(AVE_X - AVE_HALF - 3.0, AVE_X + AVE_HALF + 3.0, zg - 1.2, zg + 1.2), y + 16.4, TILE, 2, 2.0)
        for k, px in enumerate((AVE_X - AVE_HALF - 7.0, AVE_X + AVE_HALF + 7.0)):
            b.box([px, y + 11.6, zg], [3.0, 1.2, 2.0], LACQUER_DARK)
        _keep(rect(AVE_X - AVE_HALF - 9.0, AVE_X + AVE_HALF + 9.0, zg - 4.0, zg + 4.0))
    # the gongs: a frame, the big bronze gong, a padded beater
    for k, (gx, gz) in enumerate(GONGS):
        y = PADS["gong%d" % k]
        slab(b, rect(gx - 3.0, gx + 3.0, gz - 3.0, gz + 3.0), y + 0.6, 0.6, "#4a3a30")
        for dz in (-2.2, 2.2):
            b.box([gx, y + 3.6, gz + dz], [0.6, 6.0, 0.6], LACQUER)
        b.box([gx, y + 6.8, gz], [0.8, 0.8, 5.8], LACQUER_DARK)
        RIGS.setdefault("gongs", []).append((gx, y + 3.8, gz))
        b.mark("call", gx, y + 0.6 + 0.4, gz, name="the %s gong" % ("north" if gz < 0 else "south"))
        _keep(rect(gx - 5.0, gx + 5.0, gz - 5.0, gz + 5.0))
    # the barriers' posts (the arms are the client's)
    for gate in b.extra["sweep"]["gates"]:
        x, z = gate["post"]
        y = land.height(x, z)
        b.box([x, y + 2.3, z], [0.7, 4.6, 0.7], "#e8e4dc")
        b.box([x, y + 4.4, z], [1.2, 1.0, 1.2], LACQUER)
        _keep(rect(x - 1.5, x + 1.5, z - 1.5, z + 1.5))
    # lanterns strung across the avenue
    for z in range(-226, 227, 26):
        if abs(abs(z) - 112) < 18:
            continue
        y = _ave_y(z)
        _lantern_line((AVE_X - AVE_HALF - 1.0, y + 9.6, float(z)), (AVE_X + AVE_HALF + 1.0, y + 9.6, float(z)), 7)
    # shophouses down both sides
    for z0, z1 in ((-227.6, -190.6), (-186.4, -150.6), (150.6, 186.4), (190.6, 227.6)):
        for side in (-1.0, 1.0):
            x0, x1 = (AVE_X + AVE_HALF + 3.0, AVE_X + AVE_HALF + 17.0) if side > 0 else \
                (AVE_X - AVE_HALF - 17.0, AVE_X - AVE_HALF - 3.0)
            area = rect(x0, x1, z0, z1)
            if any(not off_lines(LANES, px, pz, 1.0, 12.0) for px in (x0, x1) for pz in (z0, z1)):
                continue
            base = min(land.height(px, pz) for px in (x0, x1) for pz in (z0, z1))
            _block(b, area, base, rng.uniform(14.0, 26.0), ["x-" if side > 0 else "x+"], rng, blades=2)
    _keep(rect(AVE_X - AVE_HALF, AVE_X + AVE_HALF, -HALF[1], HALF[1]))


# ================================================================ the plaza
def _plaza(b: ArenaArea, land: Land) -> None:
    """The plaza where the lines cross: granite underfoot, a lamp standard
    in each wedge hung with lanterns, festival arches over both tracks."""
    _keep(rect(-42.0, 42.0, -34.0, 34.0))
    for x, z in ((0.0, -24.0), (0.0, 24.0), (-30.0, 0.0), (30.0, 0.0)):
        y = land.height(x, z)
        b.box([x, y + 0.4, z], [2.0, 0.8, 2.0], "#3a3a40")
        b.cyl([x, y + 4.4, z], [0.6, 8.0, 0.6], "#2a2a30", material="metal")
        b.box([x, y + 8.6, z], [3.6, 0.4, 0.4], "#2a2a30", material="metal")
        RIGS["neon"].append((x, y + 8.0, z, "lamp"))
        _keep(rect(x - 2.0, x + 2.0, z - 2.0, z + 2.0))
    # benches and kumquat planters round the lamps, the fortune teller's
    # booth in the west wedge
    for x, z in ((0.0, -24.0), (0.0, 24.0), (-30.0, 0.0), (30.0, 0.0)):
        y = land.height(x, z)
        along_x = abs(z) > abs(x)
        for s in (-1.0, 1.0):
            bx, bz = (x + s * 4.6, z) if along_x else (x, z + s * 4.6)
            b.box([bx, y + 0.8, bz], [3.0, 0.3, 1.0] if along_x else [1.0, 0.3, 3.0], WOOD)
            b.box([bx, y + 0.33, bz], [2.6, 0.66, 0.6] if along_x else [0.6, 0.66, 2.6], WOOD_DARK)
            px, pz = (x + s * 8.4, z) if along_x else (x, z + s * 8.4)
            b.box([px, y + 0.6, pz], [1.8, 1.2, 1.8], LACQUER_DARK)
            b.sphere([px, y + 2.2, pz], [2.2, 2.2, 2.2], "#2e6a3a", collide=False)
            for k in range(4):
                b.sphere([px + math.cos(k * 1.6 + s) * 0.9, y + 2.4 + (k % 2) * 0.4, pz + math.sin(k * 1.6 + s) * 0.9],
                         [0.4, 0.4, 0.4], "#ff9a2a", collide=False)
        _keep(rect(x - 10.0, x + 10.0, z - 10.0, z + 10.0))
    fx, fz = -24.0, -10.0
    fy = land.height(fx, fz)
    # her table out from the booth's back, with room for her behind it
    b.box([fx, fy + 0.5, fz + 0.8], [3.0, 1.0, 1.6], "#3a1a3a")
    b.box([fx, fy + 3.2, fz - 1.4], [4.0, 6.4, 0.3], "#5a2a5a")
    b.box([fx, fy + 6.6, fz], [4.6, 0.4, 3.6], "#7a2a6a", collide=False)
    b.box([fx, fy + 5.6, fz - 1.2], [3.0, 0.9, 0.1], "#3a1a3a", collide=False, r=[0.0, 0.002, 0.0],
          decal=sign_decal("FORTUNES", "#3a1a3a", "#ffd23a", 3.0 / 0.9))
    RIGS["fortune"] = (fx, fy + 1.4, fz + 0.8)
    _keep(rect(fx - 3.0, fx + 3.0, fz - 3.0, fz + 3.0))
    RIGS["folk"].append(((-24.0, TOWN, 14.0), (24.0, TOWN, -14.0), "shoppers"))
    # festival arches over each line, either side of the crossing
    for lane, path in (("a", LANE_A), ("b", LANE_B)):
        total = rails.length(path)
        mid = total / 2.0
        for d in (mid - 52.0, mid + 52.0):
            pts = [beside(path, d, s * 5.6) for s in (-1.0, 1.0)]
            tx, tz, yaw = rails.at(path, d)
            ty = _profile(tx)
            for x, z, _ in pts:
                g = land.height(x, z) - 0.3
                b.box([x, (g + ty + 11.0) / 2.0, z], [1.0, ty + 11.0 - g, 1.0], LACQUER)
            (ax, az, _), (qx, qz, _) = pts
            b.box([tx, ty + 11.4, tz], [13.6, 0.8, 1.2], GOLD, r=[0.0, yaw + math.pi / 2.0, 0.0], collide=False)
            b.box([tx, ty + 12.4, tz], [15.0, 1.2, 2.4], LACQUER_DARK, r=[0.0, yaw + math.pi / 2.0, 0.0],
                  collide=False)
            _lantern_line((ax, ty + 10.2, az), (qx, ty + 10.2, qz), 5)
            for x, z, _ in pts:
                _keep(rect(x - 1.6, x + 1.6, z - 1.6, z + 1.6))


# ============================================================ the buildings
def _dumpling(b: ArenaArea, land: Land) -> None:
    """The dumpling house facing the plaza: steamers stacked in its window,
    steam pouring off the roof -- and a golden lucky cat on the counter
    (it waves at you if you come to the window)."""
    y = TOWN
    _shophouse(b, DUMPLING, y, 8.0, "z+", "#f2d8b0", "DUMPLINGS")
    x0, x1, z0, z1 = DUMPLING
    for k in range(4):
        b.cyl([x0 + 4.0, y + 1.6 + k * 0.7, z1 - 1.4], [2.4, 0.6, 2.4], "#c8a058" if k % 2 else "#b89048")
    RIGS["steam"].append((x0 + 4.0, y + 4.4, z1 - 1.4, 0))
    b.box([x1 - 5.0, y + 0.8, z1 - 2.4], [6.0, 1.6, 1.4], "#6a3a2a")
    RIGS["cats"].append((x1 - 5.0, y + 1.6, z1 - 2.4))
    RIGS["smoke"].append((x0 + 6.0, y + 8.0 + 4.6, z0 + 6.0, 0.35, 10.0))
    b.box([x0 + 6.0, y + 8.0 + 2.6, z0 + 6.0], [1.4, 5.0, 1.4], "#8a8a8a", material="metal")
    _lantern_line((x0 - 1.0, y + 7.0, z1 + 1.2), (x1 + 1.0, y + 7.0, z1 + 1.2), 6)
    # tables out front with diners
    for tx in (x0 + 6.0, x1 - 6.0):
        tz = z1 + 8.0
        # high tables to go with the bar stools round them, so the diners'
        # knees go under
        b.cyl([tx, y + 1.95, tz], [3.0, 0.2, 3.0], "#d8c8a8")
        b.cyl([tx, y + 0.925, tz], [0.5, 1.85, 0.5], "#4a3a30")
        for k in range(3):
            a = k * 2.0944
            b.cyl([tx + math.sin(a) * 2.4, y + 0.4, tz + math.cos(a) * 2.4], [0.9, 0.8, 0.9], LACQUER_DARK)
        RIGS["folk"].append(((tx - 1.6, y + 0.8, tz), (tx + 1.6, y + 0.8, tz), "diners"))
        _keep(rect(tx - 3.0, tx + 3.0, tz - 3.0, tz + 3.0))


def _opera(b: ArenaArea, land: Land) -> None:
    """The opera stage: a raised platform under a red and gold proscenium,
    the curtain drawn back, painted scenery behind -- the singers are the
    client's -- and benches in front full of the neighbourhood."""
    y = TOWN
    x0, x1, z0, z1 = OPERA
    stage_y = y + 2.0
    slab(b, rect(x0, x1, z0, z1), stage_y, 2.0, "#6a3a2a")
    flight(b, "z", z0 - 3.0, z0, -3.0, 3.0, y, stage_y, "#5a3020", fill=y)
    for px in (x0 + 1.0, x1 - 1.0):
        b.box([px, stage_y + 6.0, z0 + 1.0], [1.6, 12.0, 1.6], LACQUER)
    b.box([(x0 + x1) / 2.0, stage_y + 12.6, z0 + 1.0], [x1 - x0 + 2.0, 1.6, 1.8], LACQUER_DARK)
    b.box([(x0 + x1) / 2.0, stage_y + 12.6, z0 + 0.02], [x1 - x0 - 4.0, 1.0, 0.12], GOLD, collide=False,
          r=[0.0, math.pi + 0.002, 0.0], decal=sign_decal("THE WHITE SNAKE", LACQUER_DARK, GOLD, (x1 - x0 - 4.0)))
    b.box([(x0 + x1) / 2.0, stage_y + 6.0, z1 - 0.6], [x1 - x0, 12.0, 1.2], "#2a4a6a")
    b.box([(x0 + x1) / 2.0, stage_y + 6.0, z1 - 1.25], [x1 - x0 - 2.0, 11.0, 0.1], "#ffffff", collide=False,
          r=[0.0, math.pi + 0.002, 0.0], material="neon", decal="nm_scenery")
    for px in (x0 + 2.6, x1 - 2.6):
        b.box([px, stage_y + 5.6, z0 + 2.2], [2.6, 10.6, 0.6], "#a8182a", collide=False, r=[0.0, 0.0, 0.002])
    b.box([(x0 + x1) / 2.0, stage_y + 13.8, (z0 + z1) / 2.0], [x1 - x0 + 3.0, 0.8, z1 - z0 + 3.0], TILE)
    RIGS["opera"] = ((x0 + x1) / 2.0, stage_y, (z0 + z1) / 2.0 - 2.0)
    for k in range(4):
        bz = z0 - 8.0 - k * 4.0
        b.box([(x0 + x1) / 2.0, y + 0.8, bz], [x1 - x0 - 8.0, 0.3, 1.0], WOOD)
        for bx in (x0 + 6.0, x1 - 6.0):
            b.box([bx, y + 0.33, bz], [0.5, 0.66, 0.8], WOOD_DARK)
        if k % 2 == 0:
            RIGS["folk"].append(((x0 + 7.0, y + 0.95, bz), (x1 - 7.0, y + 0.95, bz), "audience",
                                 {"stage_p": RIGS["opera"]}))
    _keep(rect(x0 - 3.0, x1 + 3.0, z0 - 24.0, z1 + 3.0))


def _teahouse(b: ArenaArea, land: Land) -> None:
    """The tea house: two storeys, the upper one a balcony all round with
    red lanterns, a stair up the side to the roof terrace (a good place to
    watch the plaza from) -- mahjong inside."""
    y = TOWN
    x0, x1, z0, z1 = TEAHOUSE
    building(b, TEAHOUSE, y, 7.0, "#d8c8a0", roof_colour=LACQUER_DARK,
             doors={"x+": [(-4.0, 4.0, y + 5.4)]},
             windows={"x+": [(z0 + 2.0, -6.0, y + 2.0, y + 5.0), (6.0, z1 - 2.0, y + 2.0, y + 5.0)],
                      "z-": [(x0 + 3.0, x1 - 3.0, y + 2.0, y + 5.0)], "z+": [(x0 + 3.0, x1 - 3.0, y + 2.0, y + 5.0)]},
             glass=True, lights=WARM)
    threshold(b, TEAHOUSE, "x+", (-4.0, 4.0), y0=y)
    up = y + 7.0 + 1.2
    building(b, rect(x0 + 2.0, x1 - 2.0, z0 + 2.0, z1 - 2.0), up, 6.0, "#c8b890", roof_colour=TILE,
             doors={"x+": [(-3.0, 3.0, up + 5.0)]},
             windows={"x+": [(z0 + 4.0, -5.0, up + 1.6, up + 4.4), (5.0, z1 - 4.0, up + 1.6, up + 4.4)]},
             glass=True, lights=WARM)
    for px, pz in ((x0 + 0.3, z0 + 0.3), (x0 + 0.3, z1 - 0.3), (x1 - 0.3, z0 + 0.3), (x1 - 0.3, z1 - 0.3)):
        b.box([px, up + 0.6, pz], [0.4, 1.2, 0.4], LACQUER)
    _roof(b, rect(x0 + 2.0, x1 - 2.0, z0 + 2.0, z1 - 2.0), up + 6.0 + 1.2, TILE, 3, 1.6, "z")
    flight(b, "z", z1 + 14.0, z1 + 1.0, x0 + 1.0, x0 + 4.0, y, up, "#6a4a3a", fill=y)
    b.mark("perch", x0 + 2.5, up + 0.2, z1 - 1.0)
    _lantern_line((x1 + 0.6, up + 5.0, z0 - 0.4), (x1 + 0.6, up + 5.0, z1 + 0.4), 8)
    mx = (x0 + x1) / 2.0
    RIGS["folk"].append(((mx - 3.0, y + 0.5, 0.0), (mx + 3.0, y + 0.5, 0.0), "mahjong"))
    # the table stands over the players' knees
    b.box([mx, y + 1.65, 0.0], [3.2, 0.2, 3.2], "#2a6a3a")
    b.box([mx, y + 0.775, 0.0], [0.6, 1.55, 0.6], WOOD_DARK)
    for k in range(4):
        a = k * math.pi / 2.0
        b.cyl([mx + math.sin(a) * 2.2, y + 0.25, math.cos(a) * 2.2], [0.9, 0.5, 0.9], LACQUER_DARK)
    _keep(rect(x0 - 3.0, x1 + 14.0, z0 - 3.0, z1 + 16.0))


def _stalls(b: ArenaArea, land: Land, rng: random.Random) -> None:
    """The night market proper: four rows of stalls between the plaza and
    the avenue -- noodles, skewers on the grill, bubble tea, fruit,
    dumplings, toys -- awnings and lanterns, woks flaring, steam rising."""
    y = TOWN
    _keep(rect(STALL_X[0] - 4.0, STALL_X[1] + 4.0, -30.0, 30.0))
    kinds = ["NOODLES", "SKEWERS", "BUBBLE TEA", "FRUIT", "BAO", "TOYS", "SQUID", "DUMPLINGS", "TEA EGGS", "MOCHI"]
    k = 0
    for row, z in enumerate(STALL_ROWS):
        face = 1.0 if row in (0, 2) else -1.0               # the side the stall serves from (the aisles)
        x = STALL_X[0]
        while x + 7.0 <= STALL_X[1]:
            cx = x + 3.5
            cz = z
            name = kinds[k % len(kinds)]
            col = AWNINGS[k % len(AWNINGS)]
            b.box([cx, y + 0.55, cz], [6.4, 1.1, 2.4], "#6a4a3a")
            for dx in (-3.0, 3.0):
                b.box([cx + dx, y + 2.85, cz + face * 1.1], [0.3, 5.7, 0.3], "#3a3a40")
                b.box([cx + dx, y + 2.85, cz - face * 1.1], [0.3, 5.7, 0.3], "#3a3a40")
            b.box([cx, y + 5.85, cz], [7.4, 0.3, 4.0], col, collide=False, r=[face * 0.12, 0.0, 0.0])
            b.box([cx, y + 5.0, cz + face * 1.25], [6.0, 0.9, 0.1], CREAM, collide=False,
                  r=[0.0, 0.002 if face > 0 else math.pi + 0.002, 0.0],
                  decal=sign_decal(name, col, "#ffffff", 6.0 / 0.9))
            for j in range(3):
                b.box([cx - 2.0 + j * 2.0, y + 1.3, cz + face * 0.2], [1.2, 0.4, 0.9],
                      ("#e8c858", "#d84a3a", "#f2f2e8", "#7ac84a", "#e88a3a")[(k + j) % 5], collide=False)
            if k % 3 == 0:
                RIGS["woks"].append((cx + 1.8, y + 1.2, cz - face * 0.3, 0.0, -face * 2.0, y))
            if k % 3 == 1:
                RIGS["steam"].append((cx, y + 1.6, cz, k))
            if k % 4 == 2:
                RIGS["folk"].append(((cx - 2.0, y, cz + face * 2.6), (cx + 2.0, y, cz + face * 2.6), "queue2",
                                     {"face": round(math.pi if face > 0 else 0.0, 4)}))
            k += 1
            x += 9.0
        _keep(rect(STALL_X[0] - 1.0, STALL_X[1] + 1.0, z - 3.0, z + 3.0))
    for z in (-15.0, 0.0, 15.0):
        _lantern_line((STALL_X[0] - 2.0, y + 6.6, z), (STALL_X[1] + 2.0, y + 6.6, z), 12)
        if z:
            RIGS["folk"].append(((STALL_X[0] + 2.0, y, z), (STALL_X[1] - 2.0, y, z), "shoppers"))


def _arcade(b: ArenaArea, land: Land) -> None:
    """The arcade: a box of light on the avenue -- the ground floor open to
    the street, cabinets and claw machines inside, karaoke above, a wall of
    neon and a giant screen up top."""
    y = PADS["arcade"]
    x0, x1, z0, z1 = ARCADE
    building(b, ARCADE, y, 8.0, "#3a3048", roof_colour="#2a2430",
             doors={"x-": [(-14.0, 14.0, y + 7.0)]},
             windows={"x-": [(z0 + 3.0, -18.0, y + 1.6, y + 6.4), (18.0, z1 - 3.0, y + 1.6, y + 6.4)]},
             glass=True, lights="#c8a0ff")
    threshold(b, ARCADE, "x-", (-14.0, 14.0), y0=y)
    up = y + 8.0 + 1.2
    b.box([(x0 + x1) / 2.0, up + 11.0, (z0 + z1) / 2.0], [x1 - x0, 22.0, z1 - z0], "#2e2838")
    _panel(b, rect(x0, x1, z0, z1), "x-", up + 1.0, up + 21.0, "nm_win3")
    _panel(b, rect(x0, x1, z0, z1), "z-", up + 1.0, up + 21.0, "nm_win2")
    _panel(b, rect(x0, x1, z0, z1), "z+", up + 1.0, up + 21.0, "nm_win4")
    b.box([x0 + 1.4, up + 22.0 + 6.0, (z0 + z1) / 2.0], [1.6, 12.0, 42.0], "#1a1820", collide=False)
    b.box([x0 + 0.4, up + 22.0 + 6.0, (z0 + z1) / 2.0], [40.0, 10.0, 0.4], "#ffffff",
          r=[0.0, -math.pi / 2.0 + 0.002, 0.0], collide=False, material="neon", decal="nm_screen")
    b.box([x0 - 0.07, y + 7.6, (z0 + z1) / 2.0], [34.0, 1.6, 0.1], "#ffffff", r=[0.0, -math.pi / 2.0 + 0.002, 0.0],
          collide=False, material="neon", decal=sign_decal("NEON ARCADE", "#1a1020", "#ff3a8a", 34.0 / 1.6))
    RIGS["billboard"] = (x0 + 0.1, up + 22.0 + 6.0, (z0 + z1) / 2.0)
    for k in range(6):
        cz = z0 + 6.0 + k * 7.0
        b.box([x1 - 5.0, y + 1.6, cz], [2.2, 3.2, 2.2], ("#3a2a6a", "#6a2a3a", "#2a4a6a")[k % 3])
        RIGS["neon"].append((x1 - 6.2, y + 2.4, cz, "cabinet"))
    for k in range(3):
        cz = -12.0 + k * 12.0
        b.box([x0 + 12.0, y + 1.0, cz], [3.0, 2.0, 3.0], "#e8e4ec")
        b.box([x0 + 12.0, y + 3.4, cz], [3.0, 2.8, 3.0], "#c8e8ff", alpha=0.4, collide=False)
        RIGS.setdefault("claws", []).append((x0 + 12.0, y + 4.6, cz))
    RIGS["folk"].append(((x0 + 8.0, y, -6.0), (x0 + 8.0, y, 6.0), "gamers",
                         {"spots": [(x0 + 9.85, y, cz, round(math.pi / 2.0, 4)) for cz in (-12.0, 0.0, 12.0)]}))
    _keep(rect(x0 - 4.0, x1 + 3.0, z0 - 3.0, z1 + 3.0))


def _hotel(b: ArenaArea, land: Land) -> None:
    """The Golden Dragon Hotel: forty storeys of lit windows over the east
    end, its name in gold neon on the crown, a dragon in lights climbing
    its side."""
    y = PADS["hotel"]
    x0, x1, z0, z1 = HOTEL
    h = 66.0
    b.box([(x0 + x1) / 2.0, y + h / 2.0 - 0.3, (z0 + z1) / 2.0], [x1 - x0, h + 0.6, z1 - z0], "#3a3440")
    for side in ("x-", "z-", "z+"):
        _panel(b, HOTEL, side, y + 6.0, y + h - 4.0, "nm_win%d" % (2 if side == "x-" else 1))
    _panel(b, HOTEL, "x-", y + 0.2, y + 5.6, "nm_lobby", inset=4.0)
    b.box([x0 - 3.0, y + 6.0, (z0 + z1) / 2.0], [6.0, 0.6, 26.0], GOLD, collide=False)
    for dz in (-12.0, 12.0):
        b.box([x0 - 5.4, y + 2.85, dz], [0.8, 5.7, 0.8], GOLD)
    b.box([(x0 + x1) / 2.0, y + h + 3.0, (z0 + z1) / 2.0], [x1 - x0 - 8.0, 6.0, z1 - z0 - 8.0], "#2a2430")
    b.box([x0 + 3.9, y + h + 3.0, (z0 + z1) / 2.0], [40.0, 4.0, 0.2], "#ffffff", r=[0.0, -math.pi / 2.0 + 0.002, 0.0],
          collide=False, material="neon", decal=sign_decal("GOLDEN DRAGON", "#1a1020", GOLD, 10.0))
    b.cyl([(x0 + x1) / 2.0, y + h + 10.0, (z0 + z1) / 2.0], [0.6, 8.0, 0.6], "#8a8a8a", material="metal")
    RIGS["hotel"] = (x0 - 0.3, y + 8.0, (z0 + z1) / 2.0, h - 14.0)
    _keep(rect(x0 - 52.0, x0, z0 - 6.0, z1 + 6.0))          # (its forecourt, open to the avenue)
    RIGS["beacon"] = ((x0 + x1) / 2.0, y + h + 14.2, (z0 + z1) / 2.0)
    _keep(rect(x0 - 8.0, x1 + 3.0, z0 - 3.0, z1 + 3.0))


def _temple_hill(b: ArenaArea, land: Land, rng: random.Random) -> None:
    """Temple Hill: the hall with its sweeping green-tiled roof and red
    columns, the incense burner smoking in the court, the bell pavilion,
    stone lions at the steps, plum trees in pink blossom -- and up on the
    crest the pagoda, seven storeys of lit eaves (its top balcony looks out
    over the whole city)."""
    y = PADS["temple"]
    x0, x1, z0, z1 = TEMPLE
    slab(b, rect(x0 - 2.0, x1 + 2.0, z0 - 2.0, z1 + 4.0), y + 1.2, 1.2, "#8a8478")
    building(b, TEMPLE, y + 1.2, 10.0, LACQUER, roof_colour=TILE,
             doors={"z+": [((x0 + x1) / 2.0 - 5.0, (x0 + x1) / 2.0 + 5.0, y + 1.2 + 8.0)]},
             windows={"z+": [(x0 + 3.0, (x0 + x1) / 2.0 - 8.0, y + 4.0, y + 8.0),
                             ((x0 + x1) / 2.0 + 8.0, x1 - 3.0, y + 4.0, y + 8.0)]},
             glass=True, lights=WARM)
    threshold(b, TEMPLE, "z+", ((x0 + x1) / 2.0 - 5.0, (x0 + x1) / 2.0 + 5.0), y0=y + 1.2)
    for px in [x0 + 2.0 + k * (x1 - x0 - 4.0) / 5.0 for k in range(6)]:
        b.box([px, y + 1.2 + 5.0, z1 + 2.6], [1.2, 10.0, 1.2], LACQUER)
    b.box([(x0 + x1) / 2.0, y + 1.2 + 10.4, z1 + 2.6], [x1 - x0 + 2.0, 0.8, 1.6], GOLD, collide=False)
    _roof(b, rect(x0, x1, z0, z1 + 3.4), y + 1.2 + 10.8, TILE, 4, 2.6, "x")
    flight(b, "z", z1 + 14.0, z1 + 4.0, (x0 + x1) / 2.0 - 5.0, (x0 + x1) / 2.0 + 5.0, y, y + 1.2, "#8a8478", fill=y)
    for lx in ((x0 + x1) / 2.0 - 7.0, (x0 + x1) / 2.0 + 7.0):
        ly = land.height(lx, z1 + 10.0)
        b.box([lx, ly + 0.8, z1 + 10.0], [2.2, 1.6, 2.2], "#8a8478")
        b.box([lx, ly + 2.6, z1 + 10.0], [1.6, 2.0, 2.0], "#9a9488")
        b.box([lx, ly + 4.0, z1 + 10.6], [1.4, 1.2, 1.2], "#9a9488")
    ix, iz = (x0 + x1) / 2.0, z1 + 22.0
    iy = land.height(ix, iz)
    b.cyl([ix, iy + 1.2, iz], [3.4, 2.4, 3.4], "#6a5a3a", material="metal")
    b.cyl([ix, iy + 2.6, iz], [4.0, 0.4, 4.0], "#8a7a4a", material="metal")
    RIGS["incense"].append((ix, iy + 2.8, iz))
    _keep(rect(x0 - 4.0, x1 + 4.0, z0 - 4.0, z1 + 26.0))
    # the bell pavilion
    bx, bz = BELL
    by = PADS["bell"]
    for dx in (-3.0, 3.0):
        for dz in (-3.0, 3.0):
            b.box([bx + dx, by + 3.5, bz + dz], [0.6, 7.0, 0.6], LACQUER)
    _roof(b, rect(bx - 3.4, bx + 3.4, bz - 3.4, bz + 3.4), by + 7.0, TILE, 2, 1.2)
    RIGS["bell"] = (bx, by + 6.6, bz)
    _keep(rect(bx - 5.0, bx + 5.0, bz - 5.0, bz + 5.0))
    # the pagoda
    px, pz = PAGODA
    py = PADS["pagoda"]
    w = 9.0
    yy = py
    for k in range(7):
        h = 4.6 if k else 6.0
        b.box([px, yy + h / 2.0, pz], [w, h, w], CREAM if k % 2 == 0 else "#f2dcc0")
        for side in ("z+", "x-"):
            _panel(b, rect(px - w / 2.0, px + w / 2.0, pz - w / 2.0, pz + w / 2.0), side, yy + 0.6, yy + h - 0.6,
                   "nm_pagoda", inset=w * 0.2)
        eave = w / 2.0 + 2.0
        b.box([px, yy + h + 0.3, pz], [eave * 2.0, 0.6, eave * 2.0], TILE)
        b.box([px, yy + h + 0.9, pz], [eave * 2.0 - 2.4, 0.6, eave * 2.0 - 2.4], TILE)
        for cx in (-1.0, 1.0):
            for cz in (-1.0, 1.0):
                b.box([px + cx * (eave - 0.4), yy + h + 0.75, pz + cz * (eave - 0.4)], [0.7, 0.7, 0.7], GOLD,
                      collide=False, r=[0.6, math.atan2(cx, cz), 0.0])
                RIGS["neon"].append((px + cx * (eave - 0.4), yy + h + 1.3, pz + cz * (eave - 0.4), "eave"))
        yy += h + 1.2
        w -= 0.9
    b.cyl([px, yy + 3.0, pz], [0.6, 6.0, 0.6], GOLD, material="metal")
    for k in range(3):
        b.cyl([px, yy + 1.0 + k * 1.6, pz], [1.6 - k * 0.4, 0.4, 1.6 - k * 0.4], GOLD, material="metal")
    _keep(rect(px - 9.0, px + 9.0, pz - 9.0, pz + 18.0))
    # plum trees in blossom up the hill
    for k, (tx, tz) in enumerate(((184.0, -200.0), (256.0, -226.0), (322.0, -236.0), (350.0, -226.0),
                                   (282.0, -178.0), (214.0, -186.0))):
        if blocked_by(KEEP, tx, tz, 2.0) or not off_lines(LANES, tx, tz, 2.0, 10.0):
            continue
        _plum(b, tx, tz, land.height(tx, tz), 1.0 + 0.1 * (k % 3), rng)


def _plum(b: ArenaArea, x: float, z: float, y: float, s: float, rng: random.Random) -> None:
    """A plum tree in blossom: a crooked dark trunk, clouds of pink."""
    b.cyl([x, y + 2.4 * s, z], [0.8 * s, 4.8 * s, 0.8 * s], "#3a2a22")
    b.box([x + 1.0 * s, y + 4.8 * s, z], [2.6 * s, 0.6 * s, 0.6 * s], "#3a2a22", r=[0.0, 0.4, 0.6], collide=False)
    for k, (dx, dy, dz, w) in enumerate(((0.0, 6.2, 0.0, 5.6), (2.2, 5.6, 1.0, 3.6), (-1.8, 5.8, -1.2, 3.4),
                                         (0.6, 7.4, -0.8, 3.0))):
        b.sphere([x + dx * s, y + dy * s, z + dz * s], [w * s, w * 0.75 * s, w * s],
                 ("#f2a8c8", "#e888b0", "#f8c8dc", "#e070a0")[k], collide=False)
    _keep(rect(x - 2.0, x + 2.0, z - 2.0, z + 2.0))


def _tram_depot(b: ArenaArea, land: Land) -> None:
    """The tram sheds at the Jade line's end: a long brick shed with its
    doors open on three roads, two old double-deck trams inside, the
    shunter's cabin, a roof you can climb to."""
    y = PADS["depot"]
    x0, x1, z0, z1 = DEPOT_SHED
    building(b, DEPOT_SHED, y, 12.0, "#8a3a2e", roof_colour="#4a4a52",
             doors={"z-": [(x0 + 6.0, x0 + 24.0, y + 10.0), (x0 + 30.0, x0 + 48.0, y + 10.0),
                           (x0 + 54.0, x0 + 72.0, y + 10.0)]}, lights=WARM)
    threshold(b, DEPOT_SHED, "z-", (x0 + 6.0, x0 + 24.0), y0=y)
    for k in range(3):
        rx = x0 + 15.0 + k * 24.0
        for side in (-0.75, 0.75):
            b.box([rx + side, y + 0.3, (z0 + z1) / 2.0 - 4.0], [0.24, 0.2, z1 - z0 + 4.0], "#8a8a8a",
                  material="metal", collide=False)
    for k, colour in enumerate(("#2a6a4a", "#c8302a")):
        tx = x0 + 15.0 + k * 24.0
        _tram(b, tx, y, (z0 + z1) / 2.0 + 2.0, colour)
    wall_sign(b, (x0 + x1) / 2.0, y + 11.0, z0 - 0.36, 22.0, 1.6,
              sign_decal("JADE LINE TRAMWAYS", "#2a6a4a", CREAM, 22.0 / 1.6), "z-", "#2a6a4a")
    flight(b, "x", x0 - 16.0, x0, z0 + 4.0, z0 + 8.0, y, y + 13.2, "#5a5a62", fill=y)
    b.mark("perch", x0 + 6.0, y + 13.2 + 0.2, (z0 + z1) / 2.0)
    _keep(rect(x0 - 18.0, x1 + 3.0, z0 - 6.0, z1 + 3.0))


def _tram(b: ArenaArea, x: float, y: float, z: float, colour: str) -> None:
    """An old double-deck tram on its road in the shed."""
    b.box([x, y + 1.0, z], [3.4, 1.2, 14.0], "#2a2a2a")
    b.box([x, y + 3.2, z], [3.6, 3.2, 13.6], colour)
    b.box([x, y + 6.2, z], [3.6, 2.8, 13.0], CREAM)
    b.box([x, y + 7.8, z], [3.8, 0.4, 13.4], "#3a3a3a")
    for side in (-1.0, 1.0):
        b.box([x + side * 1.82, y + 6.3, z], [0.1, 1.4, 11.0], "#ffd88a", material="neon", collide=False)
        b.box([x + side * 1.82, y + 3.6, z], [0.1, 1.2, 11.0], "#ffd88a", material="neon", collide=False)
    b.cyl([x, y + 9.4, z - 3.0], [0.2, 3.4, 0.2], "#3a3a3a", r=[0.5, 0.0, 0.0], collide=False)


def _garden(b: ArenaArea, land: Land, rng: random.Random) -> None:
    """The moon garden: a white wall with a round moon gate through it, the
    lotus pond with its zigzag bridge out to a little pavilion, plum and
    willow, stone lanterns -- koi in the pond (stand in the moon gate and
    see)."""
    y = PADS["garden"]
    x0, x1, z0, z1 = GARDEN
    gx = (x0 + x1) / 2.0
    # the wall: along the north side with the moon gate, down the others
    for a, c in ((x0, gx - 7.0), (gx + 7.0, x1)):
        b.box([(a + c) / 2.0, y + 2.6, z0 + 0.6], [c - a, 5.2, 1.2], WHITE_WALL)
        b.box([(a + c) / 2.0, y + 5.5, z0 + 0.6], [c - a, 0.6, 2.0], TILE)
    # the gate's own panel, taller, the round opening cut out of it row by
    # row
    R, cy, row = 4.4, y + 4.8, 0.8
    k = 0
    yy = y
    while yy < y + 10.4 - 1e-6:
        mid = yy + row / 2.0
        d = abs(mid - cy)
        half = math.sqrt(max(0.0, R * R - d * d)) if d < R else 0.0
        if half <= 0.0:
            b.box([gx, mid, z0 + 0.6], [14.0, row, 1.2], WHITE_WALL)
        else:
            for sgn in (-1.0, 1.0):
                inner = gx + sgn * half
                outer = gx + sgn * 7.0
                b.box([(inner + outer) / 2.0, mid, z0 + 0.6], [abs(outer - inner), row, 1.2], WHITE_WALL)
        yy += row
        k += 1
    b.box([gx, y + 10.7, z0 + 0.6], [15.0, 0.6, 2.2], TILE)
    for zz0, zz1, xx in ((z0 + 1.2, z1, x0 + 0.6), (z0 + 1.2, z1, x1 - 0.6)):
        b.box([xx, y + 2.6, (zz0 + zz1) / 2.0], [1.2, 5.2, zz1 - zz0], WHITE_WALL)
        b.box([xx, y + 5.46, (zz0 + 1.0 + zz1) / 2.0], [2.0, 0.6, zz1 - zz0 - 1.0], TILE)
    RIGS["moongate"] = (gx, y, z0 + 0.6)
    # the pond, its bridge, the pavilion
    px0, px1, pz0, pz1 = POND
    b.water((px0 + px1) / 2.0, (pz0 + pz1) / 2.0, px1 - px0, pz1 - pz0, y + 0.25, "#1a3a4a")
    for k in range(9):
        lx = px0 + 6.0 + (k % 3) * ((px1 - px0 - 12.0) / 2.0) + rng.uniform(-2.0, 2.0)
        lz = pz0 + 5.0 + (k // 3) * ((pz1 - pz0 - 10.0) / 2.0) + rng.uniform(-2.0, 2.0)
        b.cyl([lx, y + 0.31, lz], [2.2, 0.06, 2.2], "#3a7a3a", collide=False)
        if k % 3 == 0:
            b.sphere([lx + 0.4, y + 0.6, lz], [0.8, 0.6, 0.8], "#f2a8c8", collide=False)
    RIGS["koi"] = ((px0 + px1) / 2.0, y + 0.05, (pz0 + pz1) / 2.0, (px1 - px0) / 2.0 - 3.0, (pz1 - pz0) / 2.0 - 3.0)
    bx = px0 + 10.0
    vx, vz = bx + 30.0, pz0 + 16.0
    pts = [(bx, pz0 - 3.0), (bx, pz0 + 6.0), (bx + 10.0, pz0 + 6.0), (bx + 10.0, pz0 + 16.0), (vx - 6.0, pz0 + 16.0)]
    # the zigzag: a square at each turn, straight lengths between, never
    # overlapping
    for (cx, cz) in pts[1:-1]:
        b.box([cx, y + 0.9, cz], [3.0, 0.4, 3.0], "#8a8478")
    for k, ((ax, az), (cx, cz)) in enumerate(zip(pts, pts[1:])):
        a_in = 1.5 if k > 0 else 0.0
        c_in = 1.5 if k < len(pts) - 2 else 0.0
        if abs(ax - cx) > abs(az - cz):
            lo, hi = sorted((ax, cx))
            lo += a_in if ax < cx else c_in
            hi -= c_in if ax < cx else a_in
            b.box([(lo + hi) / 2.0, y + 0.9, az], [hi - lo, 0.4, 3.0], "#8a8478")
        else:
            lo, hi = sorted((az, cz))
            lo += a_in if az < cz else c_in
            hi -= c_in if az < cz else a_in
            b.box([ax, y + 0.9, (lo + hi) / 2.0], [3.0, 0.4, hi - lo], "#8a8478")
    slab(b, rect(vx - 6.0, vx + 6.0, vz - 6.0, vz + 6.0), y + 1.1, 0.6, "#8a8478")
    for dx in (-5.0, 5.0):
        for dz in (-5.0, 5.0):
            b.box([vx + dx, y + 1.1 + 3.0, vz + dz], [0.6, 6.0, 0.6], LACQUER)
    _roof(b, rect(vx - 5.4, vx + 5.4, vz - 5.4, vz + 5.4), y + 1.1 + 6.0, TILE, 3, 1.4)
    for k, (tx, tz) in enumerate(((x0 + 8.0, z0 + 10.0), (x1 - 8.0, z0 + 10.0), (x0 + 10.0, z1 - 8.0),
                                   (x1 - 10.0, z1 - 10.0))):
        _plum(b, tx, tz, land.height(tx, tz), 0.9 + 0.1 * k, rng)
    for tx, tz in ((gx - 9.0, z0 + 6.0), (gx + 9.0, z0 + 6.0)):
        ty = land.height(tx, tz)
        b.box([tx, ty + 0.5, tz], [1.4, 1.0, 1.4], "#8a8478")
        b.box([tx, ty + 1.6, tz], [0.8, 1.2, 0.8], "#9a9488")
        b.box([tx, ty + 2.7, tz], [1.8, 0.8, 1.8], "#8a8478")
        RIGS["neon"].append((tx, ty + 1.6, tz, "stone"))
    _keep(rect(x0 - 2.0, x1 + 2.0, z0 - 2.0, z1 + 2.0))


def _alley(b: ArenaArea, land: Land, rng: random.Random) -> None:
    """Noodle alley: a narrow street of food stalls and little cookshops
    west of the tea house, stools along the counters, lanterns zigzagging
    overhead, woks roaring -- the charcoal for the grills piled at its
    ends."""
    y = PADS["alley"]
    x0, x1, z0, z1 = ALLEY
    for side in (-1.0, 1.0):
        x = x0 + 4.3
        k = 0
        while x + 12.0 <= x1:
            area = rect(x, x + 12.0, side * 10.3 if side > 0 else -24.3, 24.3 if side > 0 else -10.3)
            _block(b, area, y, rng.uniform(9.0, 16.0), ["z-" if side > 0 else "z+"], rng, blades=1)
            cz = side * 8.6
            b.box([x + 6.0, y + 1.05, cz], [9.0, 0.3, 1.2], "#8a6a4a")
            b.box([x + 6.0, y + 0.45, cz + side * 0.3], [8.6, 0.9, 0.6], "#5a4a3a")
            for sx in (x + 3.0, x + 6.0, x + 9.0):
                b.cyl([sx, y + 0.4, cz - side * 1.6], [0.9, 0.8, 0.9], LACQUER_DARK)
            if k % 2 == 0:
                RIGS["woks"].append((x + 6.0, y + 1.3, cz, 0.0, side * 2.0, y))
                RIGS["folk"].append(((x + 3.0, y + 0.8, cz - side * 1.6), (x + 9.0, y + 0.8, cz - side * 1.6),
                                     "eaters", {"face": round(0.0 if side > 0 else math.pi, 4)}))
            else:
                RIGS["steam"].append((x + 6.0, y + 1.3, cz, k + 30))
            x += 16.0
            k += 1
    for k in range(5):
        lx = x0 + 10.0 + k * 22.0
        _lantern_line((lx, y + 8.6, -10.5), (lx + 11.0, y + 8.6, 10.5), 7)
    RIGS["folk"].append(((x0 + 6.0, y, 0.0), (x1 - 6.0, y, 0.0), "shoppers"))
    _keep(rect(x0, x1, -26.0, 26.0))


def _fish_market(b: ArenaArea, land: Land) -> None:
    """The fish market under its tin roof: glass tanks lit blue with fish
    circling in them, ice tables, the fishmonger's scales."""
    y = PADS["fish"]
    x0, x1, z0, z1 = FISH
    for px in (x0, (x0 + x1) / 2.0, x1):
        for pz in (z0, z1):
            b.box([px, y + 3.4, pz], [0.6, 6.8, 0.6], "#5a5a62")
    slab(b, rect(x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 1.0), y + 7.2, 0.4, "#8a9098")
    for k in range(4):
        tx = x0 + 6.0 + k * 12.0
        b.box([tx, y + 0.6, z0 + 6.0], [8.0, 1.2, 3.0], "#4a4a52")
        b.box([tx, y + 2.4, z0 + 6.0], [7.6, 2.4, 2.6], "#3ab0e8", alpha=0.45, collide=False)
        RIGS.setdefault("tanks", []).append((tx, y + 2.4, z0 + 6.0))
        b.box([tx, y + 0.5, z1 - 5.0], [8.0, 1.0, 3.0], "#6a6a72")
        b.box([tx, y + 1.08, z1 - 5.0], [7.6, 0.16, 2.6], "#e8f4f8", collide=False)
        for j in range(3):
            b.box([tx - 2.4 + j * 2.4, y + 1.3, z1 - 5.0], [1.6, 0.3, 0.6], ("#c8c8d0", "#e87a4a", "#a8b8c8")[j],
                  collide=False)
    wall_sign(b, (x0 + x1) / 2.0, y + 6.4, z0 - 0.66, 14.0, 1.4, sign_decal("FRESH FISH", "#2a6aa8", CREAM, 10.0),
              "z-", "#2a6aa8")
    RIGS["folk"].append(((x0 + 4.0, y, (z0 + z1) / 2.0), (x1 - 4.0, y, (z0 + z1) / 2.0), "shoppers"))
    _keep(rect(x0 - 3.0, x1 + 3.0, z0 - 3.0, z1 + 3.0))


def _bird_market(b: ArenaArea, land: Land) -> None:
    """The bird market: songbirds in bamboo cages hung on a rail between
    posts, old men with their own birds out for an airing (the singing is
    the client's)."""
    x, z = BIRDS
    y = PADS["birds"]
    for dx in (-10.0, 0.0, 10.0):
        b.box([x + dx, y + 3.2, z], [0.5, 6.4, 0.5], "#5a3a22")
    b.box([x, y + 6.2, z], [21.0, 0.3, 0.3], "#5a3a22", collide=False)
    RIGS["birds"] = [(x - 8.0 + k * 2.6, y + 5.0, z) for k in range(7)]
    RIGS["folk"].append(((x - 8.0, y, z + 4.0), (x + 8.0, y, z + 4.0), "elders"))
    _keep(rect(x - 13.0, x + 13.0, z - 8.0, z + 8.0))


def _lion_street(b: ArenaArea, land: Land) -> None:
    """A back street off the north side where the lion dancers practise
    (the lions are the client's): a pair of drums on stands, a bench."""
    x, z = LIONS
    y = PADS["lions"]
    for dx in (-6.0, 6.0):
        b.cyl([x + dx, y + 1.0, z - 6.0], [2.2, 2.0, 2.2], LACQUER_DARK)
        b.cyl([x + dx, y + 2.05, z - 6.0], [2.0, 0.1, 2.0], "#e8dcc0", collide=False)
    b.box([x, y + 0.5, z + 7.0], [6.0, 0.3, 1.2], WOOD)
    b.box([x, y + 0.2, z + 7.0], [5.4, 0.4, 0.8], WOOD_DARK)
    RIGS["lions"] = (x, y, z)
    _keep(rect(x - 10.0, x + 10.0, z - 9.0, z + 9.0))


def _city(b: ArenaArea, land: Land, rng: random.Random) -> None:
    """The city round everything else: block after block of flats on the
    street grid, every street face lit window on window, shopfronts under
    awnings along the bottom, signs stacked up them, washing out on poles;
    the tramways cut their own way through it."""
    hx, hz = HALF
    x = GRID0[0]
    while x + BLOCK <= hx - 6.0:
        z = GRID0[1]
        while z + BLOCK <= hz - 6.0:
            # each block in two or four lots, an alley between
            # (the alleys between them wide enough to get down)
            h2, g = BLOCK / 2.0, 2.6
            if rng.random() < 0.5:
                lots = [(rect(x, x + h2 - g, z, z + BLOCK), ["x-", "z-", "z+"]),
                        (rect(x + h2 + g, x + BLOCK, z, z + BLOCK), ["x+", "z-", "z+"])]
            else:
                lots = [(rect(x, x + h2 - g, z, z + h2 - g), ["x-", "z-"]),
                        (rect(x + h2 + g, x + BLOCK, z, z + h2 - g), ["x+", "z-"]),
                        (rect(x, x + h2 - g, z + h2 + g, z + BLOCK), ["x-", "z+"]),
                        (rect(x + h2 + g, x + BLOCK, z + h2 + g, z + BLOCK), ["x+", "z+"])]
            for area, faces in lots:
                x0, x1, z0, z1 = area
                if any(k[0] - 2.0 < x1 and k[1] + 2.0 > x0 and k[2] - 2.0 < z1 and k[3] + 2.0 > z0 for k in KEEP):
                    continue
                pts = [(x0 + (x1 - x0) * i / 4.0, z0 + (z1 - z0) * j / 4.0) for i in range(5) for j in range(5)]
                if any(not off_lines(LANES, px, pz, 2.0, 11.5) or abs(px - AVE_X) < AVE_HALF + 5.0 for px, pz in pts):
                    continue
                base = min(land.height(px, pz) for px, pz in pts)
                _block(b, area, base, rng.uniform(14.0, 36.0), faces, rng, shop=rng.random() < 0.7,
                       blades=1 + (rng.random() < 0.5))
                if rng.random() < 0.35:
                    side = faces[-1]
                    zz = z1 + 1.6 if side == "z+" else z0 - 1.6
                    if side in ("z+", "z-"):
                        RIGS["laundry"].append(((x0 + x1) / 2.0, base + rng.uniform(8.0, 14.0), zz, x1 - x0 - 4.0))
            z += BLOCK + STREET
        x += BLOCK + STREET


# ==================================================================== edge
def _edge(b: ArenaArea, rng: random.Random) -> None:
    """The city goes on past the edge of it: a wall of towers round all four
    sides, lit window on window, signs on their crowns, the West Gate's
    tower in the middle of the west side; beyond them the skyline into the
    haze, and the moon."""
    hx, hz, m = b.half_x, b.half_z, b.margin
    land = LAND["land"]
    for side in ("z-", "z+", "x-", "x+"):
        along_x = side in ("z-", "z+")
        sign = -1.0 if side.endswith("-") else 1.0
        lo, hi = ((-hx - m, hx + m) if along_x else (-hz, hz))
        u = lo
        while u < hi - 1.0:
            w = min(hi - u, rng.uniform(18.0, 30.0))
            mid = u + w / 2.0
            g0, g1 = (AVE_X - AVE_HALF, AVE_X + AVE_HALF) if along_x else (-GATE_HALF, GATE_HALF)
            gap = (along_x or side == "x-") and abs(mid - (g0 + g1) / 2.0) < (g1 - g0) / 2.0 + w / 2.0
            if gap:
                # the avenue runs on out between two towers (an arch over it);
                # the West Gate's tower stands in the west wall
                if u < g0:
                    w = g0 - u
                else:
                    u = g1
                    continue
                if w < 1.0:
                    u += w
                    continue
                mid = u + w / 2.0
            edge = sign * ((hz if along_x else hx) + m / 2.0)
            samples = []
            for k in range(5):
                t = u + w * k / 4.0
                for dd in (1.0, 5.0, 9.0):
                    px, pz = (t, sign * (hz - dd)) if along_x else (sign * (hx - dd), t)
                    samples.append(land.height(max(-hx, min(hx, px)), max(-hz, min(hz, pz))))
            top = max(samples) + rng.uniform(18.0, 54.0)
            if along_x:
                b.box([mid, top / 2.0, edge], [w, top, m], rng.choice(CONCRETE))
                face = "z+" if sign < 0 else "z-"
                area = rect(u, u + w, edge - m / 2.0, edge + m / 2.0)
            else:
                b.box([edge, top / 2.0, mid], [m, top, w], rng.choice(CONCRETE))
                face = "x+" if sign < 0 else "x-"
                area = rect(edge - m / 2.0, edge + m / 2.0, u, u + w)
            _panel(b, area, face, max(samples) + 5.0, top - 1.0, "nm_win%d" % rng.randint(1, 4))
            if rng.random() < 0.45:
                sw = min(w - 4.0, rng.uniform(8.0, 14.0))
                cx = mid if along_x else edge
                cz = edge if along_x else mid
                if along_x:
                    b.box([cx, top + 2.5, cz + (-sign) * (m / 2.0 - 1.0)], [sw, 5.0, 0.4], "#ffffff",
                          r=[0.0, FACE_YAW[face], 0.0], collide=False, material="neon",
                          decal="nm_roofsign%d" % rng.randint(1, 4))
                else:
                    b.box([cx + (-sign) * (m / 2.0 - 1.0), top + 2.5, cz], [sw, 5.0, 0.4], "#ffffff",
                          r=[0.0, FACE_YAW[face], 0.0], collide=False, material="neon",
                          decal="nm_roofsign%d" % rng.randint(1, 4))
            u += w
        # the arch over the avenue where it runs out under the towers
        if along_x:
            zc = sign * (hz + m / 2.0)
            top = _ave_y(sign * hz) + 14.0
            b.box([AVE_X, top + 20.0, zc], [AVE_HALF * 2.0, 40.0, m], rng.choice(CONCRETE))
    # the West Gate's tower, standing out of the west wall between the yards
    face = -hx + 8.0
    gy = land.height(-hx + 10.0, 0.0)
    b.box([(face - hx - m) / 2.0, gy + 14.0, 0.0], [face + hx + m, 28.0 + gy * 0.0, GATE_HALF * 2.0], "#7a6a5a")
    b.box([face + 0.07, gy + 6.0, 0.0], [14.0, 12.0, 0.1], "#07070a", r=[0.0, math.pi / 2.0 + 0.002, 0.0],
          collide=False)
    for dz in (-8.2, 8.2):
        b.box([face + 0.5, gy + 6.0, dz], [1.0, 12.0, 2.4], LACQUER)
    # the gallery storey over the gate, lit lattices, its own sweeping roof
    _roof(b, rect(-hx - m, face, -GATE_HALF, GATE_HALF), gy + 28.0, TILE, 2, 2.4, "z")
    gx0, gx1 = -hx - m + 4.0, face - 4.0
    b.box([(gx0 + gx1) / 2.0, gy + 30.0 + 4.5, 0.0], [gx1 - gx0, 9.0, GATE_HALF * 2.0 - 10.0], LACQUER)
    _panel(b, rect(gx0, gx1, -GATE_HALF + 5.0, GATE_HALF - 5.0), "x+", gy + 30.6, gy + 38.4, "nm_pagoda", inset=2.0)
    _roof(b, rect(gx0, gx1, -GATE_HALF + 5.0, GATE_HALF - 5.0), gy + 39.0, TILE, 3, 2.4, "z")
    b.box([face + 0.07, gy + 20.0, 0.0], [16.0, 3.0, 0.1], LACQUER, r=[0.0, math.pi / 2.0 + 0.002, 0.0],
          collide=False, decal=sign_decal("WEST GATE", LACQUER, GOLD, 16.0 / 3.0))
    b.box([0.0, -1.8, 0.0], [3200.0, 1.0, 3000.0], "#14121c", collide=False)
    backdrop(b, "city", 0.0, rng, ["#1e1c2c", "#24223a", "#2a2440", "#1a1a28"], depth=260.0)
    b.sphere([-hx - m - 700.0, 300.0, -hz - m - 500.0], [90.0, 90.0, 90.0], "#fff6d8", material="neon",
             collide=False, r=[0.0, 0.3, 0.0])


# ==================================================================== rigs
def _rigs(b: ArenaArea, land: Land) -> None:
    wind = [0.3, 0.2]
    for x, y, z, rate, h in RIGS["smoke"]:
        b.rig("rr_smoke", x, y, z, wind=wind, rate=rate, h=h, size=1.4, colour="#d8d4e0")
    for a, q, n in RIGS["lanterns"]:
        b.rig("nm_lanterns", a[0], a[1], a[2], q=list(q), n=n)
    for k, (x, y, z, seed) in enumerate(RIGS["steam"]):
        b.rig("nm_steam", x, y, z, seed=seed)
    for k, (x, y, z, cx, cz, floor) in enumerate(RIGS["woks"]):
        # the cook stands on the ground behind the counter, (cx, cz) off
        b.rig("nm_wok", x, y, z, seed=k, cook=[cx, cz], floor=floor)
    # the small things by the hundred go in a rig apiece: lamps and lit
    # eaves, the air-conditioners dripping, the washing on its poles
    b.rig("nm_glows", 0.0, TOWN, 0.0, pts=[[round(v, 2) for v in b.at(x, y, z)] + [kind]
                                           for x, y, z, kind in RIGS["neon"]])
    b.rig("nm_acs", 0.0, TOWN, 0.0, pts=[[round(v, 2) for v in b.at(x, y, z)] + [side]
                                         for x, y, z, side in RIGS["ac"]])
    b.rig("nm_washing", 0.0, TOWN, 0.0, pts=[[round(v, 2) for v in b.at(x, y, z)] + [round(w, 2)]
                                             for x, y, z, w in RIGS["laundry"]])
    for k, (x, y, z) in enumerate(RIGS["incense"]):
        b.rig("nm_incense", x, y, z)
    for k, (x, y, z) in enumerate(RIGS.get("gongs", [])):
        b.rig("nm_gong", x, y, z, seed=k)
    for k, (x, y, z) in enumerate(RIGS.get("claws", [])):
        b.rig("nm_claw", x, y, z, seed=k)
    for k, (x, y, z) in enumerate(RIGS.get("tanks", [])):
        b.rig("nm_fish", x, y, z, seed=k)
    for k, (x, y, z) in enumerate(RIGS["cats"]):
        b.rig("nm_luckycat", x, y, z)
    if RIGS.get("opera"):
        x, y, z = RIGS["opera"]
        b.rig("nm_opera", x, y, z)
    if RIGS.get("bell"):
        x, y, z = RIGS["bell"]
        b.rig("nm_bell", x, y, z)
    if RIGS.get("fortune"):
        x, y, z = RIGS["fortune"]
        b.rig("nm_fortune", x, y, z, back=1.42)
    if RIGS.get("billboard"):
        x, y, z = RIGS["billboard"]
        b.rig("nm_screen", x, y, z)
    if RIGS.get("hotel"):
        x, y, z, h = RIGS["hotel"]
        b.rig("nm_hoteldragon", x, y, z, h=h)
    if RIGS.get("beacon"):
        x, y, z = RIGS["beacon"]
        b.rig("nm_beacon", x, y, z)
    if RIGS.get("koi"):
        x, y, z, rx, rz = RIGS["koi"]
        b.rig("nm_koi", x, y, z, rx=rx, rz=rz)
    if RIGS.get("moongate"):
        x, y, z = RIGS["moongate"]
        b.rig("nm_moongate", x, y, z)
    if RIGS.get("lions"):
        x, y, z = RIGS["lions"]
        b.rig("nm_lions", x, y, z)
    if RIGS.get("birds"):
        cages = [b.at(*p) for p in RIGS["birds"]]
        x, y, z = RIGS["birds"][0]
        b.rig("nm_cages", x, y, z, cages=cages)
    b.rig("nm_fireworks", 0.0, 120.0, -60.0, half=HALF[0])
    b.rig("nm_skylanterns", -120.0, 20.0, 60.0, n=14)
    b.rig("nm_scooters", AVE_X, CROSS_Y, 0.0, path=[[round(v, 2) for v in b.at(x, _ave_y(z), z)] for x, z in PARADE
                                                    if abs(z) <= HALF[1] - 8.0])
    for k, row in enumerate(RIGS["folk"]):
        a, q, role = row[:3]
        extra = dict(row[3]) if len(row) > 3 else {}
        if extra.get("spots"):
            # where each of them stands, and which way they face
            extra["spots"] = [b.at(x, y, z) + [face] for x, y, z, face in extra["spots"]]
        b.rig("nm_folk", a[0], a[1], a[2], q=list(q), role=role, seed=k, **extra)
