"""Cloud Tea Zigzag -- a hill railway climbing out of the tea gardens into
the clouds at dawn, the snows of the high peaks blushing pink over it all.

Layout (north is -z; both lines start in the low valleys at the west end
and finish on the high ridges at the east)::

    z -250  outer hills, pines, prayer flags              GHOOM GOMPA on its crag
            LOWER ESTATE (lane a start)    the hill houses, the Loop Garden
            the North Spur: the Monastery line's       \\    MONASTERY HILL (lane b end)
            zig-zag, two reversals, tea terraces        \\         the gorge rim
    z    0  HAPPY VALLEY TEA FACTORY on the crest -- THE MALL -- the junction at CLOUDGATE
            (the planter's bungalow, the clock tower)   //  the chorten, the station
            the South Spur: the Bazaar line's zig-zag  //   THE GORGE: the falls, the
            RIVER BRIDGE (lane b start)    market, temple, hotel    ropeway, the footbridge
    z +250  outer hills, pines                     SUNRISE POINT (lane a end)

The twist (``zigzag``): each line climbs its spur by a zig-zag.  At both
reversals the cart runs on into a headshunt and waits at the buffer until
its company throws the points (hold E at the points lever), then backs out
over them onto the next leg -- running backwards up the middle leg, the
little engine pushing from below the way the real ones do.  The other
company can throw the points back before the cart reaches the buffer.
"""
from __future__ import annotations

import math
import random

from ..kit import (WARM, WOOD, WOOD_DARK, ArenaArea, backdrop, building, flight, gable, ground, lantern,
                   rect, room_walls, sign_decal, slab, threshold, wall, wall_sign)
from ...lastlight.kit import lamp_post
from . import common, rails
from .land import Land, world_lane
from .newlines import (blocked_by, dist_along, lay_piece, level_at, levers_at, off_lines, pieced, rim, scatter,
                       smooth, start_yard, terminus, unit)
from .rails import beside, fillet, mirror, storeyed, telegraph

HALF = (400.0, 250.0)
SKY = {"top": "#4f6cc0", "horizon": "#ffd0b4", "sun": [0.86, 0.15, 0.28], "clouds": 0.8, "tint": "#ffe8d8"}
AMBIENT = "#aaa6bc"
GROUND = "#6aa04a"
FOG = 700.0

# --------------------------------------------------------------- palette
TEA = "#3f8a38"
TEA_DARK = "#2f7232"
TEA_LIGHT = "#5aa846"
GRASS = "#78a654"
MEADOW = "#8ab860"
EARTH = "#9a6a44"
PATH = "#b8865a"
ROCK = "#8e8a80"
ROCK_DARK = "#6c685f"
SNOW = "#f4f6fa"
TIN_RED = "#c4402e"
TIN_BLUE = "#3a6ac8"
TIN_GREEN = "#3a9a5c"
WHITEWASH = "#f2eee4"
MAROON = "#8a2630"
SAFFRON = "#f2a52a"
GOLD = "#e8b23a"
PINE = "#2e5a3c"
RHODO = "#d8283a"
CREAM = "#efe2c4"
FLAG_COLOURS = ["#2f6ad8", "#f4f4f0", "#d8302a", "#3aa84a", "#f2c42a"]

# ----------------------------------------------------------------- lanes
YARD_END = (-330.0, -150.0)
P1 = (-236.0, -140.0)             # the lower reversal's points
P2 = (-306.0, -118.0)             # the upper reversal's points
HS = 20.0                         # how far a headshunt runs on past its points
Y1, Y2 = 6.0, 12.0                # the two reversals' heights
LEG3 = [P2, (-196.0, -100.0), (0.0, 0.0), (150.0, 110.0), (226.0, 150.0), (300.0, 150.0)]
LEG3_PROFILE = [(0.0, Y2), (0.15, 15.0), (0.33, 18.0), (0.62, 18.0), (0.8, 22.0), (0.88, 24.0), (1.0, 24.0)]
SADDLE = 18.0
RIDGE = 24.0


def _lane_a():
    leg1 = fillet([(-372.0, -150.0), YARD_END, P1], radius=40.0, step=4.0)
    d1 = unit(YARD_END, P1)
    s1 = (round(P1[0] + d1[0] * HS, 4), round(P1[1] + d1[1] * HS, 4))
    d2 = unit(P1, P2)
    s2 = (round(P2[0] + d2[0] * HS, 4), round(P2[1] + d2[1] * HS, 4))
    leg3 = fillet(LEG3, radius=70.0, step=5.0)
    pieces = [(leg1, [(0.0, 0.0), (0.28, 0.0), (1.0, Y1)]),
              ([P1, s1], [(0.0, Y1), (1.0, Y1)]),
              ([s1, P1], [(0.0, Y1), (1.0, Y1)]),
              ([P1, P2], [(0.0, Y1), (1.0, Y2)]),
              ([P2, s2], [(0.0, Y2), (1.0, Y2)]),
              ([s2, P2], [(0.0, Y2), (1.0, Y2)]),
              (leg3, LEG3_PROFILE)]
    path, ys = pieced(pieces)
    return path, ys, leg1, leg3, s1, s2, d1, d2


LANE_A, YS, LEG1, LEG3_PATH, S1, S2, DIR1, DIR2 = _lane_a()
LANE_B = mirror(LANE_A)
LANES = (LANE_A, LANE_B)
LANE_OF = {"a": LANE_A, "b": LANE_B}
TOTAL = rails.length(LANE_A)
REV_S = (dist_along(LANE_A, S1), dist_along(LANE_A, S2))
REV_OUT = (dist_along(LANE_A, P1, after=REV_S[0]), dist_along(LANE_A, P2, after=REV_S[1]))
REV_NAMES = (("the Tea Garden reversal", "the Spur reversal"),
             ("the River reversal", "the Chorten reversal"))


def _north(d):
    """The perpendicular to a heading that points north (-z)."""
    nx, nz = d[1], -d[0]
    return (nx, nz) if nz < 0 else (-nx, -nz)


# the points levers: beside the headshunt a few units past the points, on
# the downhill (outer) side, where they are clear of all three tracks
LEVERS = []
for _p, _d in ((P1, DIR1), (P2, DIR2)):
    _n = _north(_d)
    LEVERS.append((round(_p[0] + _d[0] * 6.0 + _n[0] * 8.0, 2), round(_p[1] + _d[1] * 6.0 + _n[1] * 8.0, 2)))

# ------------------------------------------------------------ the places
FACTORY = rect(-394.0, -318.0, -34.0, 34.0)
BUNGALOW = rect(-246.0, -206.0, -20.0, 18.0)
CLOCK = (-166.0, 0.0)
MALL = (-150.0, -48.0)                     # the Mall's promenade, x
CHORTEN = (36.0, 0.0)
STATION = rect(74.0, 122.0, -22.0, 22.0)
LOOP = (36.0, -142.0, 22.0)               # the Loop Garden: centre and the toy line's radius
TEMPLE = (22.0, 74.0)
HOTEL = rect(16.0, 64.0, 150.0, 176.0)
GOMPA = (334.0, -208.0)
SUNRISE = (336.0, 208.0)
GORGE_X = 176.0                            # the falls: the head of the gorge
FOOTBRIDGE_X = 300.0
ROPEWAY_X = 236.0
DEPOTS = (("a", 0.40, -1.0, "CHAI HALT", 1, TIN_RED),
          ("a", 0.75, -1.0, "MIST CROSSING", 2, TIN_BLUE),
          ("b", 0.40, 1.0, "CHAI HALT SOUTH", 1, TIN_BLUE),
          ("b", 0.75, 1.0, "MIST CROSSING NORTH", 2, TIN_RED))
COAL = ((-262.0, -66.0), (-262.0, 66.0), (104.0, -36.0), (104.0, 36.0))
LEVER_SPOTS = {"a": ((0.52, 1.0), (0.86, 1.0)), "b": ((0.52, -1.0), (0.86, -1.0))}

KEEP: list = []
BASES: dict = {}
RIGS: dict = {}
LAND: dict = {}


def build(b: ArenaArea) -> None:
    rng = random.Random(0x2162)
    del KEEP[:]
    BASES.clear()
    RIGS.clear()
    for key in ("smoke", "flags", "wheels", "lamps", "pickers", "monkeys", "kites", "chai", "clocks",
                "lights", "pines"):
        RIGS[key] = []
    zz = {}
    for lane in ("a", "b"):
        rows = []
        for i in range(2):
            lx, lz = LEVERS[i]
            if lane == "b":
                lz = -lz
            rows.append({"s": round(REV_S[i], 2), "out": round(REV_OUT[i], 2), "name": REV_NAMES[0 if lane == "a" else 1][i],
                         "lever": b.at(lx, 0.0, lz)})      # (its height is set once the land is built)
        zz[lane] = rows
    b.extra.update({
        "accent": "#ffb0c8", "twist": "zigzag",
        "lanes": {"a": world_lane(b, LANE_A, YS), "b": world_lane(b, LANE_B, YS)},
        "names": {"a": "the Monastery line", "b": "the Bazaar line"},
        "zigzag": zz,
    })
    land = _land()
    LAND["land"] = land
    ground(b, GRASS, soil="#5a4632", holes=[])
    land.build(b, GRASS)
    _tracks(b)
    start_yard(b, "a", LANE_A, 1.0, "LOWER ESTATE", TIN_RED, KEEP, sign_bg=CREAM, sign_fg="#4a2418")
    start_yard(b, "b", LANE_B, -1.0, "RIVER BRIDGE", TIN_BLUE, KEEP, sign_bg=CREAM, sign_fg="#4a2418")
    _points(b, land)
    _factory(b, rng, land)
    _bungalow(b, rng, land)
    _mall(b, rng, land)
    _junction(b, rng, land)
    _station(b, rng, land)
    _bazaar(b, rng, land)
    _loop_garden(b, rng, land)
    _temple(b, rng, land)
    _hotel(b, rng, land)
    _hill_houses(b, rng, land)
    _gompa(b, rng, land)
    _sunrise(b, rng, land)
    _gorge(b, rng, land)
    _yard_props(b, rng, land)
    terminus(b, "a", LANE_A, -1.0, "SUNRISE POINT", TIN_BLUE, KEEP, base=RIDGE, sign_bg=CREAM,
             sign_fg="#4a2418", house_colour="#e8dcc0", trim=TIN_BLUE)
    terminus(b, "b", LANE_B, 1.0, "MONASTERY HILL", TIN_RED, KEEP, base=RIDGE, sign_bg=CREAM,
             sign_fg="#4a2418", house_colour="#e8dcc0", trim=TIN_RED)
    common.place_depots(b, DEPOTS, LANE_OF, BASES, KEEP)
    levers_at(b, land, LANE_OF, LEVER_SPOTS, KEEP)
    common.place_coal(b, COAL, BASES, rng, KEEP)
    _spur_flags(b, land)
    _terraces(b, rng, land)
    _scatter(b, rng, land)
    telegraph(b, LEG3_PATH, -1.0, ground=land.height, skip=_blocked)
    telegraph(b, mirror(LEG3_PATH), 1.0, ground=land.height, skip=_blocked)
    _edge(b, rng)
    _rigs(b, land)
    for x, z, name in ((-350, -150, "the Lower Estate yard"), (-350, 150, "the River Bridge yard"),
                       (-270, -132, "the North Spur zig-zag"), (-270, 132, "the South Spur zig-zag"),
                       (P1[0], P1[1], "the Tea Garden points"), (P2[0], P2[1], "the Spur points"),
                       (P1[0], -P1[1], "the River points"), (P2[0], -P2[1], "the Chorten points"),
                       (-356, 0, "the tea factory"), (-226, 0, "the planter's bungalow"),
                       (CLOCK[0], CLOCK[1], "the clock tower"), (-100, 0, "the Mall"),
                       (0, 0, "the junction"), (CHORTEN[0], CHORTEN[1], "the chorten"),
                       (98, 0, "Cloudgate station"), (LOOP[0], LOOP[1], "the Loop Garden"),
                       (TEMPLE[0], TEMPLE[1], "the temple"), (40, 163, "the Hill Hotel"),
                       (GOMPA[0], GOMPA[1], "the gompa"), (SUNRISE[0], SUNRISE[1], "Sunrise Point"),
                       (GORGE_X + 10, 0, "the falls"), (FOOTBRIDGE_X, 0, "the footbridge"),
                       (ROPEWAY_X, 0, "the ropeway"), (270, -150, "Monastery Hill"),
                       (270, 150, "Sunrise Point station"), (-40, -60, "the bazaar"), (-40, 60, "the market")):
        b.landmark(float(x), float(z), name)
    b.camera(-150.0, 46.0, -40.0, -270.0, 6.0, -130.0)
    b.camera(-60.0, 40.0, 70.0, 20.0, 16.0, 0.0)
    b.camera(170.0, 48.0, 30.0, 300.0, 20.0, -170.0)
    b.camera(240.0, 40.0, 100.0, 180.0, 10.0, 0.0)


def _keep(area) -> None:
    KEEP.append(area)


def _blocked(x: float, z: float) -> bool:
    return blocked_by(KEEP, x, z)


# ==================================================================== land
def _crest(x: float) -> float:
    """The spur's crest, rising from the factory to the saddle."""
    return 17.0 + 7.0 * smooth((x + 400.0) / 250.0)


def _height(x: float, z: float) -> float:
    az = abs(z)
    ripple = 0.9 * math.sin(x / 23.0 + 0.7) * math.cos(z / 19.0) + 0.6 * math.sin((x + z) / 31.0)
    outer = 26.0 * smooth((az - 178.0) / 72.0)
    # the west: the spur's crest down its flanks to the valleys
    west = max(_crest(x) * smooth((160.0 - az) / 70.0), outer)
    # the saddle: the town's level ground, the hills rising north and south
    mid = SADDLE + 12.0 * smooth((az - 110.0) / 110.0)
    # the east: the ridges the lines finish on, the gorge between them
    gorge = 6.0 + (RIDGE - 6.0) * smooth((az - 22.0) / 72.0)
    east = gorge if az < 100.0 else RIDGE + 12.0 * smooth((az - 184.0) / 66.0)
    k1 = smooth((x + 150.0) / 40.0)
    k2 = smooth((x - 140.0) / 40.0)
    h = west * (1.0 - k1) + mid * k1
    h = h * (1.0 - k2) + east * k2
    return max(0.0, h + ripple)


def _land() -> Land:
    hx, hz = HALF
    land = Land(rect(-hx, hx, -hz, hz), cell=5.0, step=1.0)
    land.add(_height)
    flats = [(rect(-400.0, -312.0, -196.0, -130.0), 0.0, 10.0),       # the yards
             (rect(-400.0, -312.0, 130.0, 196.0), 0.0, 10.0),
             (rect(-312.0, -274.0, -212.0, -188.0), 0.0, 8.0),       # the water tanks
             (rect(-312.0, -274.0, 188.0, 212.0), 0.0, 8.0),
             (rect(FACTORY[0] - 6.0, FACTORY[1] + 10.0, FACTORY[2] - 8.0, FACTORY[3] + 8.0), 18.0, 10.0),
             (rect(BUNGALOW[0] - 8.0, BUNGALOW[1] + 10.0, BUNGALOW[2] - 10.0, BUNGALOW[3] + 10.0), 22.0, 8.0),
             (rect(CLOCK[0] - 12.0, CLOCK[0] + 12.0, -30.0, 9.0), SADDLE, 6.0),
             (rect(MALL[0], MALL[1], -42.0, 42.0), SADDLE, 8.0),
             (rect(-30.0, 60.0, -26.0, 26.0), SADDLE, 8.0),                  # the junction and the chorten
             (rect(STATION[0] - 6.0, STATION[1] + 4.0, STATION[2] - 6.0, STATION[3] + 6.0), SADDLE, 8.0),
             (rect(LOOP[0] - 30.0, LOOP[0] + 30.0, LOOP[1] - 30.0, LOOP[1] + 30.0), 20.0, 8.0),
             (rect(TEMPLE[0] - 16.0, TEMPLE[0] + 16.0, TEMPLE[1] - 14.0, TEMPLE[1] + 14.0), SADDLE, 8.0),
             (rect(HOTEL[0] - 6.0, HOTEL[1] + 6.0, HOTEL[2] - 22.0, HOTEL[3] + 4.0), 22.0, 8.0),
             (rect(306.0, 362.0, -236.0, -192.0), 30.0, 8.0),                # the gompa
             (rect(306.0, 362.0, 192.0, 236.0), 30.0, 8.0),                  # Sunrise Point
             (rect(228.0, 362.0, 156.0, 191.0), RIDGE, 6.0),                 # the termini
             (rect(228.0, 362.0, -191.0, -156.0), RIDGE, 6.0),
             (rect(140.0, 175.0, -30.0, 30.0), SADDLE, 6.0),                 # the lip of the falls
             (rect(175.0, 197.0, -22.0, 22.0), 6.0, 6.0),                    # the plunge pool
             (rect(238.0, 274.0, -233.0, -219.0), 32.0, 5.0)]                # the old snow
    for area, y, blend in flats:
        land.flatten(area, y, blend)
    for area, _f, _c, _r, _h, name in BAZAAR:
        land.flatten(rect(area[0] - 3.0, area[1] + 3.0, area[2] - 3.0, area[3] + 3.0), SADDLE, blend=6.0)
        BAZAAR_Y[name] = SADDLE
    land.flatten(rect(80.0, 100.0, 106.0, 118.0), SADDLE, blend=5.0)         # the school's swings
    del HOUSE_Y[:]
    for area, *_rest in HOUSES:
        cx, cz = (area[0] + area[1]) / 2.0, (area[2] + area[3]) / 2.0
        y = float(round(land.height(cx, cz)))
        land.flatten(rect(area[0] - 3.0, area[1] + 3.0, area[2] - 3.0, area[3] + 3.0), y, blend=5.0)
        HOUSE_Y.append(y)
    for lx, lz in LEVERS:
        for sz in (1.0, -1.0):
            y = float(round(land.height(lx, lz * sz)))
            land.flatten(rect(lx - 4.0, lx + 4.0, lz * sz - 4.0, lz * sz + 4.0), y, blend=4.0)
    common.plan_depots(land, DEPOTS, LANE_OF, YS, BASES)
    common.plan_coal(land, COAL, BASES)
    for path in LANES:
        land.pin_path(path, YS, half=7.0, blend=10.0)
    # the straight into each terminus runs level at the ridge's height: the
    # ground under it is the ridge itself, not a step under the sleepers
    for sz in (1.0, -1.0):
        land.flatten(rect(236.0, 312.0, sz * 150.0 - 7.0, sz * 150.0 + 7.0), RIDGE)

    def paint(x: float, z: float, h: float):
        az = abs(z)
        if x < -150.0 and 95.0 < az < 170.0 and h > 0.5:
            return TEA if int(h) % 2 else TEA_DARK            # the terraces of the zig-zag spurs
        if 160.0 < x < 198.0 and az < 30.0:
            return ROCK                                       # the lip of the falls and the pool
        if x > 150.0 and az < 74.0:
            if h < 9.0:
                return "#7a7872" if (int(x // 40) + int(z // 30)) % 2 else "#6a6a62"
            return ROCK if h < 17.0 else ("#6a8a4a" if h < 21.0 else MEADOW)
        paved = (-160.0 < x < -40.0 and az < 46.0) or (abs(x) < 34.0 and az < 30.0) or \
            (-30.0 < x < 36.0 and 34.0 < az < 70.0) or (50.0 < x < 78.0 and az < 30.0)
        if paved and abs(h - SADDLE) < 1.6:
            return "#c2b8a4"                                   # the town's flagstones
        if -150.0 < x < 140.0 and az < 120.0:
            return MEADOW if (int(x // 40) * 7 + int(z // 40) * 3) % 4 == 0 else GRASS
        if h >= 24.0:
            return MEADOW
        if -150.0 < x < 140.0 and az < 100.0:
            return GRASS
        return None

    land.colour(paint)
    return land


# ==================================================================== edge
def _edge(b: ArenaArea, rng: random.Random) -> None:
    """Rock walls round the edge with a ragged, snow-flecked crest; beyond
    them the snow peaks to the north and east and the sea of cloud that
    fills the valleys to the south and west."""
    hx, hz, m = b.half_x, b.half_z, b.margin
    land = LAND["land"]
    rim(b, land.height, rng, [ROCK_DARK, ROCK, "#a8a49a"], cap=SNOW, rise=22.0, spread=18.0,
        keep=KEEP, sides=("z-", "x+"))
    rim(b, land.height, rng, [ROCK_DARK, "#7a766c", "#5a7a4a"], cap="#4a7a44", trees=PINE, rise=22.0, spread=12.0,
        keep=KEEP, sides=("z+", "x-"))
    backdrop(b, "peaks", 0.0, rng, ["#8a92a8", "#9aa2b6", "#7a8298"], sides=("z-", "x+"), depth=260.0)
    # the sea of cloud filling the valleys south and west: banks of puffs,
    # each bank's puffs heaped into one another
    for side in ("z+", "x-"):
        along_x = side == "z+"
        span = 2 * (hx if along_x else hz) + 200.0
        for i in range(int(span // 46)):
            u = -span / 2.0 + (i + 0.5) * span / int(span // 46)
            d = (hz if along_x else hx) + m + rng.uniform(40.0, 150.0)
            cx, cz = (u, d) if along_x else (-d, u)
            y = rng.uniform(4.0, 22.0)
            for k in range(4):
                s = rng.uniform(34.0, 60.0)
                ox, oz = (k - 1.5) * s * 0.5, rng.uniform(-8.0, 8.0)
                px, pz = (cx + ox, cz + oz) if along_x else (cx + oz, cz + ox)
                b.sphere([px, y + (k % 2) * 4.0, pz], [s * 1.6, s * 0.55, s],
                         rng.choice(["#f8f6f4", "#fdeee8", "#f0f2f8"]), collide=False, r=[0.0, 0.3 + k * 0.2, 0.0])
    # the great massif far to the north, pink in the dawn
    for k, (x, h, w) in enumerate(((-260.0, 300.0, 300.0), (-40.0, 420.0, 360.0), (190.0, 340.0, 300.0),
                                   (380.0, 260.0, 260.0))):
        z = -hz - m - 330.0 - (k % 2) * 40.0
        b.cone([x, h / 2.0 - 20.0, z], [w, h, w * 0.8], "#9a98b0", collide=False)
        b.cone([x, h * 0.78 - 20.0, z], [w * 0.46, h * 0.44, w * 0.37], "#fbe4ec", collide=False)


# =================================================================== tracks
def _indices(path):
    """Where each piece of a zig-zag lane starts and ends (indices)."""
    def first(point, after=0):
        for i in range(after, len(path)):
            if math.hypot(path[i][0] - point[0], path[i][1] - point[1]) < 1e-3:
                return i
        raise ValueError(point)
    i_p1 = first(P1)
    i_s1 = first(S1, i_p1)
    i_p1b = first(P1, i_s1)
    i_p2 = first(P2, i_p1b)
    i_s2 = first(S2, i_p2)
    i_p2b = first(P2, i_s2)
    return i_p1, i_s1, i_p1b, i_p2, i_s2, i_p2b


def _tracks(b: ArenaArea) -> None:
    """Each lane laid as its pieces -- the leg up to the points, the
    headshunt (once: the cart runs in and backs out over the same rails),
    the middle leg, the upper headshunt, the long leg to the end -- each
    piece lifted a hair over the last so none shares a plane where they
    meet; a buffer stop at the end of each headshunt."""
    i_p1, i_s1, i_p1b, i_p2, i_s2, i_p2b = _indices(LANE_A)
    for lane, path, flip in (("a", LANE_A, 1.0), ("b", LANE_B, -1.0)):
        lift = 0.0 if lane == "a" else 0.006
        lay_piece(b, path[:i_p1 + 1], YS[:i_p1 + 1], rise=lift, ballast="#8a7a66")
        for (i0, i1), d, y, k in (((i_p1, i_s1), DIR1, Y1, 0.012), ((i_p2, i_s2), DIR2, Y2, 0.012)):
            sx, sz = path[i1]
            dz = d[1] * flip
            end = (sx + d[0] * 7.0, sz + dz * 7.0)
            lay_piece(b, list(path[i0:i1 + 1]) + [end], list(YS[i0:i1 + 1]) + [y], rise=lift + k,
                      ballast="#8a7a66")
            bx, bz = sx + d[0] * 5.6, sz + dz * 5.6
            rails.buffer_stop(b, bx, bz, math.atan2(d[0], dz), MAROON, base=y)
            _keep(rect(bx - 4.0, bx + 4.0, bz - 4.0, bz + 4.0))
        lay_piece(b, path[i_p1b:i_p2 + 1], YS[i_p1b:i_p2 + 1], rise=lift + 0.024, ballast="#8a7a66")
        lay_piece(b, path[i_p2b:], YS[i_p2b:], rise=lift + 0.036, ballast="#8a7a66")


# =================================================================== points
def _points(b: ArenaArea, land: Land) -> None:
    """At each reversal: the ground frame (an iron lever frame on a timber
    bed -- the lever itself and the target disc on its post are drawn by
    the client from the points' state), the pointsman's hut beside it, a
    board naming the reversal."""
    for lane, flip in (("a", 1.0), ("b", -1.0)):
        rows = b.extra["zigzag"][lane]
        for i, ((lx, lz), (px, pz), d, y_rev) in enumerate(zip(LEVERS, (P1, P2), (DIR1, DIR2), (Y1, Y2))):
            lz *= flip
            pz *= flip
            dz = d[1] * flip
            y = land.height(lx, lz)
            b.box([lx, y + 0.2, lz], [3.4, 0.4, 2.2], "#5e4630")
            b.box([lx, y + 1.0, lz], [2.4, 1.2, 1.2], "#4a4642", material="metal")
            # the target's post, the client puts the turning disc on it
            n = _north(d)
            nz = n[1] * flip
            tx, tz = lx + d[0] * 3.2, lz + dz * 3.2
            b.cyl([tx, y + 3.5, tz], [0.5, 7.0, 0.5], "#3a3a3e", material="metal")
            # the pointsman's hut, its back to the line
            hx, hz = lx - d[0] * 7.5 + n[0] * 3.0, lz - dz * 7.5 + nz * 3.0
            building(b, rect(hx - 3.0, hx + 3.0, hz - 3.0, hz + 3.0), y, 6.0, WHITEWASH, roof_colour=TIN_RED,
                     doors={"x+" if d[0] > 0 else "x-": [(hz - 1.4, hz + 1.4, y + 5.0)]}, lights=WARM)
            threshold(b, rect(hx - 3.0, hx + 3.0, hz - 3.0, hz + 3.0), "x+" if d[0] > 0 else "x-",
                      (hz - 1.4, hz + 1.4), y0=y)
            b.box([hx, y + 7.6, hz], [6.6, 0.5, 6.6], TIN_RED)
            wall_sign(b, hx, y + 4.6, hz + (3.36 if nz > 0 else -3.36), 5.0, 1.1,
                      sign_decal("REVERSAL %d" % (i + 1), CREAM, "#4a2418", 4.5), "z+" if nz > 0 else "z-", CREAM)
            rows[i]["lever"] = b.at(lx, y + 1.6, lz)
            rows[i]["post"] = b.at(tx, y + 7.0, tz)
            rows[i]["toe"] = b.at(px, y_rev, pz)
            rows[i]["hs"] = [round(d[0], 4), round(dz, 4)]
            b.mark("points", lx, y + 1.6, lz, lane=lane, index=i)
            _keep(rect(min(lx, hx) - 5.0, max(lx, hx) + 5.0, min(lz, hz) - 5.0, max(lz, hz) + 5.0))


# ================================================================ buildings
def _house(b: ArenaArea, area, base: float, heights, colour: str, roof: str, facing: str,
           sign: str = "", sign_bg: str = CREAM, sign_fg: str = "#4a2418", door_w: float = 4.0,
           awning: str = "", balcony: bool = False, rng=None, simple: bool = False) -> None:
    """A hill-town building: storeys of painted walls, a door and windows
    on its front, a stepped tin roof, a sign board over the door, an
    awning over the shop front, flower boxes under the windows."""
    x0, x1, z0, z1 = area
    along_x = facing in ("z-", "z+")
    lo, hi = (x0, x1) if along_x else (z0, z1)
    mid = (lo + hi) / 2.0
    total = sum(heights)
    wins = []
    for k, h in enumerate(heights):
        y = base + sum(heights[:k])
        row = [(lo + 1.6, mid - door_w / 2.0 - 1.2, y + 2.4, y + h - 1.4),
               (mid + door_w / 2.0 + 1.2, hi - 1.6, y + 2.4, y + h - 1.4)] if k == 0 else \
            [(lo + 1.6, mid - 1.0, y + 1.8, y + h - 1.4), (mid + 1.0, hi - 1.6, y + 1.8, y + h - 1.4)]
        wins.append({facing: [w for w in row if w[1] - w[0] > 1.6]} if (k == 0 or not simple) else {})
    storeyed(b, area, list(heights), colour, roof=roof, floor="#8a6a4a",
             doors={facing: [(mid - door_w / 2.0, mid + door_w / 2.0, base + 6.2)]}, windows=wins, base=base)
    threshold(b, area, facing, (mid - door_w / 2.0, mid + door_w / 2.0), y0=base)
    gable(b, area, base + total + 1.2, roof, "x" if along_x else "z", 3, 1.1, 0.7)
    out = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}[facing]
    face = {"z+": z1, "z-": z0, "x+": x1, "x-": x0}[facing]
    if sign:
        w = min(hi - lo - 2.0, max(6.0, len(sign) * 1.1))
        if along_x:
            wall_sign(b, mid, base + 7.0, face + out[1] * 0.36, w, 1.4,
                      sign_decal(sign, sign_bg, sign_fg, w / 1.4), facing, sign_bg)
        else:
            wall_sign(b, face + out[0] * 0.36, base + 7.0, mid, w, 1.4,
                      sign_decal(sign, sign_bg, sign_fg, w / 1.4), facing, sign_bg)
    if awning:
        depth = 2.6
        if along_x:
            b.box([mid, base + 6.15, face + out[1] * (depth / 2.0 + 0.05)], [hi - lo, 0.3, depth], awning, collide=False)
        else:
            b.box([face + out[0] * (depth / 2.0 + 0.05), base + 6.15, mid], [depth, 0.3, hi - lo], awning, collide=False)
    # flower boxes under the upper windows
    if len(heights) > 1 and not simple:
        y = base + heights[0] + 1.6
        for a, c in ((lo + 1.6, mid - 1.0), (mid + 1.0, hi - 1.6)):
            if c - a < 1.6:
                continue
            m2 = (a + c) / 2.0
            if along_x:
                b.box([m2, y, face + out[1] * 0.6], [c - a, 0.6, 1.0], "#6a4a30")
                b.sphere([m2, y + 0.6, face + out[1] * 0.6], [c - a, 0.8, 1.0],
                         (RHODO, "#f28ab0", SAFFRON)[int(abs(m2)) % 3], collide=False)
            else:
                b.box([face + out[0] * 0.6, y, m2], [1.0, 0.6, c - a], "#6a4a30")
                b.sphere([face + out[0] * 0.6, y + 0.6, m2], [1.0, 0.8, c - a],
                         (RHODO, "#f28ab0", SAFFRON)[int(abs(m2)) % 3], collide=False)
    _keep(rect(x0 - 3.0, x1 + 3.0, z0 - 3.0, z1 + 3.0))


# ================================================================== factory
def _factory(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The Happy Valley tea factory on the crest between the two zig-zags:
    a long whitewashed works under a green tin roof -- the rolling room
    below, the withering lofts above, the clerestory on the ridge, the
    brick chimney smoking -- with a stair up its side to the roof (a perch
    over both spurs) and the loading dock stacked with tea chests."""
    x0, x1, z0, z1 = -390.0, -326.0, -26.0, 26.0
    y = 18.0
    area = rect(x0, x1, z0, z1)
    well = rect(-334.0, -329.0, -14.0, 15.0)
    storeyed(b, area, [9.0, 8.0], "#efe8d8", roof=TIN_GREEN, floor="#8a6a4a",
             doors={"x+": [(-6.0, 6.0, y + 7.4)], "z+": [(-372.0, -364.0, y + 7.0)]},
             windows=[{"x+": [(-20.0, -10.0, y + 2.6, y + 6.6), (10.0, 20.0, y + 2.6, y + 6.6)],
                       "z+": [(-386.0, -378.0, y + 2.6, y + 6.6), (-356.0, -336.0, y + 2.6, y + 6.6)]},
                      {"x+": [(-22.0, -4.0, y + 11.0, y + 15.0), (4.0, 22.0, y + 11.0, y + 15.0)],
                       "z+": [(-386.0, -334.0, y + 11.0, y + 15.0)]}],
             wells=[well], base=y)
    threshold(b, area, "x+", (-6.0, 6.0), y0=y)
    threshold(b, area, "z+", (-372.0, -364.0), y0=y)
    # the stair up to the withering lofts, under its well
    flight(b, "z", 22.0, -14.0, -334.0, -329.0, y + 0.4, y + 9.0, WOOD, fill=y + 0.4)
    # the clerestory along the ridge: louvres to let the air through the lofts
    roof = y + 17.0 + 1.2
    slab(b, rect(-384.0, -336.0, -6.0, 6.0), roof + 3.6, 3.6, "#e2dccc")
    slab(b, rect(-385.0, -335.0, -7.4, 7.4), roof + 4.2, 0.6, TIN_GREEN)
    for k in range(12):
        xx = -382.0 + k * 4.0
        for s in (-1.0, 1.0):
            b.box([xx, roof + 1.8, s * 6.05], [2.6, 2.2, 0.1], "#4a5a4a", collide=False)
    # the outside stair to the roof, along the north wall
    flight(b, "x", -330.0, -384.0, z0 - 5.0, z0, y, roof, "#6a5a4a", fill=y)
    b.mark("perch", -360.0, roof, 14.0)
    for xx in range(-386, -324, 6):
        b.box([float(xx), roof + 0.6, z1 - 0.4], [0.4, 1.2, 0.4], "#4a4a4a", material="metal")
    b.box([-356.0, roof + 1.25, z1 - 0.4], [62.0, 0.2, 0.3], "#4a4a4a", material="metal")
    # the name in letters on the front, over the dock
    from ..kit import letters
    letters(b, x1, y + 19.4, 0.0, "HAPPY VALLEY TEA", 2.8, "#2f5a3a", CREAM, facing="x+")
    # the chimney, beside the west wall
    b.cyl([-380.0, y + 3.0, 31.0], [5.2, 6.0, 5.2], "#8a3a2a")
    b.cyl([-380.0, y + 22.0, 31.0], [3.6, 32.0, 3.6], "#9a4a32")
    b.cyl([-380.0, y + 38.4, 31.0], [4.2, 0.8, 4.2], "#5a2a1e")
    RIGS["smoke"].append((-380.0, y + 39.0, 31.0))
    # the rolling room: the rollers, the tables, chests ready to pack
    for k in range(3):
        rx = -378.0 + k * 14.0
        b.box([rx, y + 1.6, -8.0], [6.0, 2.4, 6.0], "#5a5a62", material="metal")
        b.cyl([rx, y + 3.4, -8.0], [5.0, 1.2, 5.0], "#8a8a92", material="metal")
    for k in range(4):
        b.box([-372.0 + k * 10.0, y + 1.4, 12.0], [6.0, 2.0, 3.0], WOOD)
    # the withering troughs in the loft, green leaf spread on them
    for k in range(4):
        tx = -380.0 + k * 11.0
        b.box([tx, y + 10.0, -2.0], [8.0, 2.0, 16.0], WOOD_DARK)
        b.box([tx, y + 11.05, -2.0], [7.6, 0.1, 15.6], TEA_LIGHT, collide=False)
    # the loading dock and its tea chests
    slab(b, rect(x1, x1 + 6.0, -24.0, -8.0), y + 1.2, 1.2, "#7a6a58")
    slab(b, rect(x1, x1 + 6.0, 8.0, 24.0), y + 1.2, 1.2, "#7a6a58")
    for k, (cx, cz) in enumerate(((x1 + 2.0, -20.0), (x1 + 2.0, -14.5), (x1 + 4.0, 13.0), (x1 + 2.0, 19.0))):
        b.box([cx, y + 1.2 + 1.2, cz], [2.6, 2.4, 2.6], "#b8875a", decal=sign_decal("TEA", "#b8875a", "#3a2414", 1.0))
        if k % 2 == 0:
            b.box([cx, y + 3.6 + 1.0, cz], [2.4, 2.0, 2.4], "#a8784e", decal=sign_decal("DARJ", "#a8784e", "#3a2414", 1.2))
    _keep(rect(x0 - 10.0, x1 + 8.0, z0 - 8.0, z1 + 4.0))


# ================================================================= bungalow
def _bungalow(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The planter's bungalow on the crest: white walls, a red tin roof, a
    deep veranda round two sides with cane chairs and the tea things out,
    a picket fence round a garden of roses and dahlias."""
    x0, x1, z0, z1 = -242.0, -212.0, -16.0, 12.0
    y = 22.0
    area = rect(x0, x1, z0, z1)
    building(b, area, y, 9.0, WHITEWASH, roof_colour=TIN_RED, floor_colour="#8a6a4a",
             doors={"x+": [(-4.0, 0.0, y + 7.2)], "z+": [(-230.0, -226.0, y + 7.2)]},
             windows={"x+": [(-13.0, -7.0, y + 2.6, y + 6.6), (3.0, 9.0, y + 2.6, y + 6.6)],
                      "z+": [(-240.0, -234.0, y + 2.6, y + 6.6), (-222.0, -216.0, y + 2.6, y + 6.6)],
                      "x-": [(-10.0, -2.0, y + 2.6, y + 6.6)], "z-": [(-236.0, -220.0, y + 2.6, y + 6.6)]},
             glass=True, lights=WARM)
    threshold(b, area, "x+", (-4.0, 0.0), y0=y)
    threshold(b, area, "z+", (-230.0, -226.0), y0=y)
    gable(b, area, y + 10.2, TIN_RED, "x", 4, 1.2, 1.0)
    b.box([-236.0, y + 15.5, -6.0], [2.0, 7.0, 2.0], "#9a4a32")
    RIGS["smoke"].append((-236.0, y + 19.4, -6.0))
    # the veranda: a deck round the east and south sides, its roof on posts
    slab(b, rect(x1, x1 + 6.0, z0, z1 + 6.0), y + 0.8, 0.8, "#a07a52", studs=True)
    slab(b, rect(x0, x1, z1, z1 + 6.0), y + 0.8, 0.8, "#a07a52", studs=True)
    slab(b, rect(x0 - 0.6, x1 + 6.6, z1 + 0.6, z1 + 6.6), y + 7.0, 0.4, TIN_RED)
    slab(b, rect(x1 + 0.6, x1 + 6.6, z0 - 0.6, z1 + 0.6), y + 7.0, 0.4, TIN_RED)
    for px, pz in ((x1 + 5.6, z0 + 0.4), (x1 + 5.6, -2.0), (x1 + 5.6, z1 + 5.6), (-226.0, z1 + 5.6), (x0 + 0.4, z1 + 5.6)):
        b.box([px, y + 3.7, pz], [0.5, 5.8, 0.5], WHITEWASH)
    for cz in (-12.0, 6.0):
        b.box([x1 + 3.2, y + 1.6, cz], [1.6, 1.6, 1.6], "#c8a060")
        b.box([x1 + 3.8, y + 3.2, cz], [0.4, 1.6, 1.6], "#c8a060")
    b.cyl([x1 + 3.2, y + 1.9, -3.0], [2.2, 0.2, 2.2], WOOD_DARK)
    b.cyl([x1 + 3.2, y + 1.3, -3.0], [0.4, 1.0, 0.4], WOOD_DARK)
    b.cyl([x1 + 3.2, y + 2.3, -3.0], [0.7, 0.6, 0.7], "#f2f2f2")
    wall_sign(b, -227.0, y + 8.4, z1 + 6.9, 10.0, 1.2, sign_decal("BURRA BUNGALOW", CREAM, "#2f5a3a", 8.0), "z+", CREAM)
    # the garden: beds of roses and dahlias inside a picket fence
    for k, (bx, bz) in enumerate(((-202.0, -10.0), (-202.0, 6.0), (-236.0, 21.0), (-220.0, 21.0))):
        b.box([bx, y + 0.4, bz], [4.0, 0.8, 6.0] if k < 2 else [7.0, 0.8, 3.0], "#5a3e2a")
        b.sphere([bx, y + 1.2, bz], [3.6, 1.2, 5.4] if k < 2 else [6.4, 1.2, 2.6],
                 (RHODO, "#f28ab0", "#f2d23a", "#e85a2a")[k], collide=False)
    b.box([-223.0, y + 0.9, -24.0], [50.0, 1.8, 0.4], WHITEWASH)
    b.box([-238.0, y + 0.9, 26.0], [20.0, 1.8, 0.4], WHITEWASH)
    b.box([-211.0, y + 0.9, 26.0], [26.0, 1.8, 0.4], WHITEWASH)
    b.box([-248.2, y + 0.9, 1.0], [0.4, 1.8, 49.6], WHITEWASH)
    _keep(rect(-250.0, -196.0, -26.0, 28.0))


# ===================================================================== mall
def _lane_z(x: float) -> float:
    """Lane a's z where it runs through the town (its fillets are wide)."""
    return 100.0 * x / 196.0 if x < 0 else 110.0 * x / 150.0


SHOPS = ((-150.0, -134.0, "MOMOS", "#f2a8bc", TIN_RED, (7.0, 6.0), "#c4402e"),
         (-131.0, -115.0, "CHAI", "#a8d4f2", TIN_GREEN, (7.0, 6.0, 5.0), "#2f7a4a"),
         (-112.0, -97.0, "CURIOS", "#f2e07a", TIN_BLUE, (7.0,), "#3a5aa8"),
         (-94.0, -80.0, "WOOLLENS", "#c8a8e8", TIN_RED, (7.0, 6.0), "#8a3a6a"))
SHOPS_SOUTH = ("BAKERY", "BOOKS", "PHOTO", "THANGKAS")


def _mall(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The Mall: the promenade running from the clock tower to the junction,
    shophouses either side of it -- momos, chai, curios, woollens; the
    bakery, the bookshop, the photo studio, the thangka painter -- in
    pastel paint under tin roofs, awnings out; lamps and benches down the
    middle, and fairy lights strung across."""
    y = SADDLE
    for k, (x0, x1, name, colour, roof, heights, awning) in enumerate(SHOPS):
        back = _lane_z(x1) + 13.0
        front = back + 12.0
        _house(b, rect(x0, x1, back, front), y, heights, colour, roof, "z+", sign=name, awning=awning)
        colour2 = ("#f2d2a0", "#b8e0b0", "#f0b8a0", "#a8c8f0")[k]
        _house(b, rect(x0, x1, -front, -back), y, heights[::-1] if len(heights) > 1 else (7.0, 5.0), colour2,
               (TIN_BLUE, TIN_RED, TIN_GREEN, TIN_BLUE)[k], "z-", sign=SHOPS_SOUTH[k],
               awning=("#3a6ac8", "#c4402e", "#e8b23a", "#2f7a4a")[k])
        if k < 3:
            RIGS["lights"].append(((x1 + 1.5, y + 11.0, front - 0.4), (x1 + 1.5, y + 11.0, -front + 0.4)))
            for zz in (front - 0.4, -front + 0.4):
                b.box([x1 + 1.5, y + 5.5, zz], [0.5, 11.0, 0.5], WOOD_DARK)
    # the promenade's paving, benches and lamps
    b.box([-104.0, y + 0.15, 0.0], [92.0, 0.3, 10.0], "#cfc4b0", collide=False)
    for k, x in enumerate((-146.0, -126.0, -106.0, -86.0)):
        lamp_post(b, x, 7.5, 10.0, light=WARM, y=y)
        lamp_post(b, x, -7.5, 10.0, light=WARM, y=y)
        if k % 2 == 0:
            for zz in (-11.0, 11.0):
                b.box([x + 8.0, y + 0.7, zz], [5.0, 1.4, 1.4], WOOD)
                b.box([x + 8.0, y + 1.9, zz + (0.55 if zz > 0 else -0.55)], [5.0, 1.0, 0.3], WOOD)
    RIGS["chai"].append((-123.0, y, front_of(-131.0, -115.0) + 2.6))
    _clock_tower(b, rng, land)


def front_of(x0: float, x1: float) -> float:
    return _lane_z(x1) + 25.0


def _clock_tower(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The clock tower at the head of the Mall: a stone shaft, a gallery
    round it reached by a stair up its north side (a perch over the Mall
    and the junction), the clock stage with a face on every side telling
    the real time, a stepped tin cap and a weathervane."""
    cx, cz = CLOCK
    y = SADDLE
    b.box([cx, y + 2.0, cz], [10.0, 4.0, 10.0], "#a8a090")
    b.box([cx, y + 4.0 + 11.0, cz], [8.0, 22.0, 8.0], "#c8c0b0")
    b.box([cx, y + 26.0 + 3.0, cz], [8.8, 6.0, 8.8], "#e8e0d0")
    for k in range(3):
        s = 9.6 - k * 2.6
        b.box([cx, y + 32.0 + 0.6 + k * 1.2, cz], [s, 1.2, s], TIN_RED)
    b.cyl([cx, y + 37.4, cz], [0.4, 1.6, 0.4], "#3a3a3a", material="metal")
    RIGS["vane"] = (cx, y + 38.4, cz)
    for face, (fx, fz, yaw) in enumerate(((cx, cz - 4.45, math.pi), (cx, cz + 4.45, 0.0),
                                          (cx - 4.45, cz, -math.pi / 2.0), (cx + 4.45, cz, math.pi / 2.0))):
        b.cyl([fx, y + 29.0, fz], [5.0, 0.12, 5.0], "#f6f2e4",
              r=[math.pi / 2.0, yaw, 0.0], collide=False)
        RIGS["clocks"].append(((fx + math.sin(yaw) * 0.1, y + 29.0, fz + math.cos(yaw) * 0.1), yaw, 2.0))
    # the gallery round the shaft and the stair up to it
    g = y + 12.0
    for piece in (rect(cx - 7.0, cx + 7.0, cz - 7.0, cz - 4.0), rect(cx - 7.0, cx + 7.0, cz + 4.0, cz + 7.0),
                  rect(cx - 7.0, cx - 4.0, cz - 4.0, cz + 4.0), rect(cx + 4.0, cx + 7.0, cz - 4.0, cz + 4.0)):
        slab(b, piece, g, 0.6, "#8a8070", studs=True)
    for s in (-1.0, 1.0):
        b.box([cx + s * 6.8, g + 0.6, cz], [0.4, 1.2, 14.0], "#5a5048")
        b.box([cx + 2.0, g + 0.6, cz + s * 6.8], [10.0, 1.2, 0.4], "#5a5048")
    flight(b, "z", cz - 26.0, cz - 7.0, cx - 7.0, cx - 3.0, y, g, "#8a8070", fill=y)
    b.mark("perch", cx + 4.6, g, cz + 5.0)
    _keep(rect(cx - 10.0, cx + 10.0, cz - 28.0, cz + 10.0))


# ================================================================= junction
def _junction(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """Chowrasta, where the lines cross: a lamp at each corner, a low wall
    of prayer wheels west of the diamond, the chorten east of it on its
    stepped plinth, market stalls north and south, and the taxi jeeps."""
    y = SADDLE
    for x, z in ((-24.0, 0.0), (0.0, -24.0), (0.0, 24.0)):
        lamp_post(b, x, z, 11.0, light=WARM, y=y)
        _keep(rect(x - 1.0, x + 1.0, z - 1.0, z + 1.0))
    # the prayer-wheel wall
    b.box([-34.0, y + 1.0, 0.0], [12.0, 2.0, 1.6], "#c8c0b0")
    b.box([-34.0, y + 2.3, 0.0], [12.6, 0.6, 2.2], MAROON)
    RIGS["wheels"].append(((-39.5, y + 3.6, 0.0), (-28.5, y + 3.6, 0.0), 6, 1.2))
    _keep(rect(-41.0, -27.0, -3.0, 3.0))
    # the chorten
    cx, cz = CHORTEN
    for k, (s, h) in enumerate(((14.0, 1.2), (11.0, 1.2), (8.0, 1.2))):
        b.box([cx, y + 1.2 * k + h / 2.0, cz], [s, h, s], WHITEWASH if k % 2 == 0 else "#e8e2d4", studs=True)
    b.box([cx, y + 4.1, cz], [6.0, 1.0, 6.0], WHITEWASH)
    for s in (-1.0, 1.0):
        b.box([cx, y + 0.6, cz + s * 7.9], [13.2, 1.2, 1.2], "#a8a090")
    b.sphere([cx, y + 7.4, cz], [6.4, 6.0, 6.4], WHITEWASH)
    b.box([cx, y + 11.0, cz], [3.0, 2.2, 3.0], GOLD)
    for k in range(4):
        b.box([cx + (1.52 if k == 0 else -1.52 if k == 1 else 0.0), y + 11.0,
               cz + (1.52 if k == 2 else -1.52 if k == 3 else 0.0)],
              [0.06 if k < 2 else 2.4, 0.9, 2.4 if k < 2 else 0.06], "#2a4a8a", collide=False)
    for k in range(6):
        b.cyl([cx, y + 12.45 + k * 0.7, cz], [1.9 - k * 0.22, 0.7, 1.9 - k * 0.22], GOLD, material="metal")
    b.sphere([cx, y + 17.0, cz], [1.0, 1.0, 1.0], GOLD, material="metal")
    RIGS["wheels"].append(((cx - 6.0, y + 2.0, cz - 7.9), (cx + 6.0, y + 2.0, cz - 7.9), 7, 0.9))
    RIGS["wheels"].append(((cx - 6.0, y + 2.0, cz + 7.9), (cx + 6.0, y + 2.0, cz + 7.9), 7, 0.9))
    for k, (px, pz) in enumerate(((cx - 10.0, cz - 9.0), (cx + 10.0, cz - 9.0), (cx - 10.0, cz + 9.0),
                                  (cx + 10.0, cz + 9.0))):
        b.cyl([px, y + 6.0, pz], [0.5, 12.0, 0.5], WOOD_DARK)
        RIGS["flags"].append(((cx, y + 16.0, cz), (px, y + 11.6, pz)))
    _keep(rect(cx - 13.0, cx + 13.0, cz - 13.0, cz + 13.0))
    # the market stalls north and south of the diamond
    for side in (-1.0, 1.0):
        for k in range(5):
            sx = -20.0 + k * 10.0
            sz = side * 44.0
            _stall(b, sx, sz, y, side, k)
        _keep(rect(-26.0, 26.0, side * 44.0 - 5.0, side * 44.0 + 5.0))
    # the taxi jeeps by the station
    for k, (jx, jz) in enumerate(((58.0, -22.0), (58.0, 22.0), (66.0, 26.0))):
        _jeep(b, jx, jz, y, ("#2f5a3a", "#e8e0c8", "#3a4a6a")[k])
    # cover round the diamond: stone planters of marigolds, sacks of tea and
    # rice, a porter's hand cart
    for k, (px, pz) in enumerate(((-14.0, -24.0), (10.0, -30.0), (-14.0, 24.0), (10.0, 30.0))):
        b.box([px, y + 0.8, pz], [7.0, 1.6, 3.0], "#a8a090")
        b.box([px, y + 1.7, pz], [6.4, 0.2, 2.4], "#5a3e2a", collide=False)
        for f in range(4):
            b.sphere([px - 2.4 + f * 1.6, y + 2.2, pz], [1.5, 1.0, 1.6], (SAFFRON, "#f2c42a", RHODO, SAFFRON)[f],
                     collide=False)
        _keep(rect(px - 4.0, px + 4.0, pz - 2.0, pz + 2.0))
    for k, (sx, sz) in enumerate(((-21.0, -15.0), (-21.0, 15.0), (14.0, -1.0))):
        for j in range(3):
            b.box([sx + (j % 2) * 1.6, y + 0.6 + (j // 2) * 1.2, sz + (j % 2) * 0.4], [2.2, 1.2, 1.6],
                  ("#c8b088", "#d8c8a0", "#b89a70")[j])
        _keep(rect(sx - 2.0, sx + 3.0, sz - 1.5, sz + 1.5))
    b.box([-8.0, y + 1.6, -40.0], [5.0, 0.6, 3.0], WOOD)
    for wz in (-41.7, -38.3):
        b.cyl([-8.0, y + 1.0, wz], [2.0, 0.4, 2.0], "#3a2a1e", r=[math.pi / 2.0, 0, 0], collide=False)
    b.box([-11.2, y + 1.8, -40.0], [1.4, 0.3, 0.3], WOOD_DARK, collide=False, r=[0, 0, 0.3])
    _keep(rect(-12.0, -5.0, -42.0, -38.0))


def _stall(b: ArenaArea, x: float, z: float, y: float, side: float, k: int) -> None:
    """A market stall: a counter heaped with oranges, chillies or cloth, a
    striped canopy on four poles."""
    b.box([x, y + 0.8, z], [6.0, 1.6, 2.6], WOOD)
    goods = ("#f28a2a", "#d8302a", "#f2c42a", "#8a3a8a", "#3aa84a")[k]
    for g in range(4):
        b.sphere([x - 2.1 + g * 1.4, y + 2.0, z], [1.2, 0.8, 1.8], goods, collide=False)
    for px in (x - 3.0, x + 3.0):
        for pz in (z - 1.5, z + 1.5):
            b.box([px, y + 3.6, pz], [0.3, 7.2, 0.3], WOOD_DARK)
    for s in range(3):
        b.box([x - 2.0 + s * 2.0, y + 7.4, z], [2.0, 0.3, 4.2],
              ("#c4402e", "#f2eee4")[s % 2] if k % 2 else ("#3a6ac8", "#f2eee4")[s % 2], collide=False)


def _jeep(b: ArenaArea, x: float, z: float, y: float, colour: str) -> None:
    """A hill-station taxi: a boxy jeep, its spare wheel on the bonnet."""
    b.box([x, y + 1.6, z], [9.0, 2.2, 4.4], colour)
    b.box([x - 1.2, y + 3.8, z], [5.4, 2.2, 4.2], colour)
    b.box([x + 1.56, y + 3.8, z], [0.1, 1.6, 3.6], "#a8c8d8", collide=False)
    b.cyl([x + 3.4, y + 2.9, z], [1.8, 0.5, 1.8], "#1e1e1e")
    for wx in (x - 2.8, x + 2.8):
        for wz in (z - 2.3, z + 2.3):
            b.cyl([wx, y + 0.9, wz], [1.8, 0.5, 1.8], "#1e1e1e", r=[math.pi / 2.0, 0, 0], collide=False)
    _keep(rect(x - 5.0, x + 5.0, z - 3.0, z + 3.0))


# =================================================================== bazaar
BAZAAR = ((rect(-40.0, -8.0, -98.0, -74.0), "z+", "#f2e2c4", TIN_RED, (7.0, 6.0, 6.0), "HOTEL EVEREST"),
          (rect(-2.0, 22.0, -94.0, -74.0), "z+", "#a8d4f2", TIN_BLUE, (7.0, 6.0), "MOMO HOUSE"),
          (rect(28.0, 54.0, -92.0, -72.0), "z+", "#f6eee0", TIN_GREEN, (7.0, 6.0), "TEA ROOM"),
          (rect(-44.0, -16.0, 60.0, 82.0), "z-", "#e8c8b0", TIN_RED, (7.0, 6.0), "POST OFFICE"),
          (rect(40.0, 72.0, 94.0, 118.0), "z-", "#f2e07a", TIN_BLUE, (8.0, 7.0), "ST JOSEPHS SCHOOL"),
          (rect(-44.0, -14.0, 96.0, 118.0), "z-", "#c8a8e8", TIN_GREEN, (7.0, 6.0, 5.0), "GUEST HOUSE"))


def _bazaar(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The bazaar round the junction: Hotel Everest, the momo house and the
    tea room north of the market; the post office (its red pillar box), St
    Joseph's School (swings in its yard) and a guest house to the south; the
    stone water tap, cows wandering the street, porters and schoolchildren
    and monks going about the town."""
    for area, facing, colour, roof, heights, name in BAZAAR:
        y = BAZAAR_Y.get(name, SADDLE)
        _house(b, area, y, heights, colour, roof, facing, sign=name, awning=rng.choice([TIN_RED, TIN_BLUE, GOLD]))
    # the pillar box outside the post office
    b.cyl([-30.0, SADDLE + 1.6, 57.0], [1.4, 3.2, 1.4], "#c4281c")
    b.sphere([-30.0, SADDLE + 3.3, 57.0], [1.4, 0.8, 1.4], "#c4281c", collide=False)
    _keep(rect(-31.5, -28.5, 55.5, 58.5))
    # the school's yard: its swings
    sx, sz = 90.0, 112.0
    for px in (sx - 6.0, sx + 6.0):
        b.box([px, SADDLE + 4.0, sz], [0.5, 8.0, 0.5], "#c4402e")
    b.box([sx, SADDLE + 8.2, sz], [12.5, 0.4, 0.4], "#c4402e")
    RIGS["swings"] = (sx, SADDLE + 8.0, sz)
    _keep(rect(sx - 8.0, sx + 8.0, sz - 4.0, sz + 4.0))
    # the stone water tap in the square north of the market
    b.box([0.0, SADDLE + 1.0, -60.0], [6.0, 2.0, 3.0], "#a8a090")
    b.box([0.0, SADDLE + 2.8, -61.0], [2.0, 1.6, 1.0], "#8a8478")
    b.box([0.0, SADDLE + 2.9, -60.3], [0.4, 0.4, 0.8], "#c8a040", material="metal", collide=False)
    b.box([0.0, SADDLE + 2.05, -59.4], [4.6, 0.1, 1.4], "#7ac0d8", collide=False, material="glass", alpha=0.7)
    _keep(rect(-4.0, 4.0, -62.5, -57.5))
    for x, z in ((-24.0, -60.0), (24.0, -60.0), (-20.0, 56.0), (14.0, 98.0)):
        b.box([x, SADDLE + 0.7, z], [5.0, 1.4, 1.4], WOOD)
        _keep(rect(x - 3.0, x + 3.0, z - 1.0, z + 1.0))
    RIGS["cows"] = (0.0, SADDLE, -66.0)


BAZAAR_Y: dict = {}


# ================================================================== station
def _station(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """Cloudgate Junction: the station between the two lines -- cream and
    green, its canopy out over the forecourt, the name board, the clock,
    the bell -- and a stair up its back to the roof."""
    x0, x1, z0, z1 = STATION
    y = SADDLE
    storeyed(b, STATION, [8.0, 6.0], "#efe2c4", roof="#2f6a4a", floor="#8a6a4a",
             doors={"x-": [(-4.0, 4.0, y + 6.6)]},
             windows=[{"x-": [(-18.0, -8.0, y + 2.6, y + 6.0), (8.0, 18.0, y + 2.6, y + 6.0)],
                       "z-": [(80.0, 90.0, y + 2.6, y + 6.0), (106.0, 116.0, y + 2.6, y + 6.0)],
                       "z+": [(80.0, 90.0, y + 2.6, y + 6.0), (106.0, 116.0, y + 2.6, y + 6.0)]},
                      {"x-": [(-18.0, -6.0, y + 10.0, y + 12.6), (6.0, 18.0, y + 10.0, y + 12.6)]}], base=y)
    threshold(b, STATION, "x-", (-4.0, 4.0), y0=y)
    roof = y + 14.0 + 1.2
    # the canopy over the forecourt
    for zz in (-20.0, -7.0, 7.0, 20.0):
        b.box([x0 - 9.4, y + 3.6, zz], [0.6, 7.2, 0.6], "#2f6a4a")
    slab(b, rect(x0 - 10.0, x0, -21.0, 21.0), y + 7.6, 0.4, "#2f6a4a")
    b.box([x0 - 10.1, y + 7.4, 0.0], [0.2, 0.8, 42.0], "#e8b23a", collide=False)
    wall_sign(b, x0 - 0.36, y + 9.0, 0.0, 30.0, 2.6, sign_decal("CLOUDGATE JN.  7407 FT", CREAM, "#2f5a3a", 11.0),
              "x-", CREAM)
    RIGS["clocks"].append(((x0 - 0.5, y + 11.6, 0.0), -math.pi / 2.0, 1.4))
    b.cyl([x0 - 0.2, y + 11.6, 0.0], [3.2, 0.3, 3.2], "#f6f2e4", r=[0, 0, math.pi / 2.0], collide=False)
    b.box([x0 - 12.0, y + 3.0, -27.0], [0.6, 6.0, 0.6], WOOD_DARK)
    b.cone([x0 - 12.0, y + 5.6, -27.0], [1.6, 1.6, 1.6], GOLD, material="metal", collide=False)
    # the back stair to the roof, and a rail round it
    flight(b, "z", z1 - 2.0, z0 + 6.0, x1, x1 + 4.0, y, roof, "#6a5a4a", fill=y)
    for zz in (z0 + 0.3, z1 - 0.3):
        b.box([(x0 + x1) / 2.0, roof + 0.6, zz], [x1 - x0, 1.2, 0.4], "#2f6a4a")
    b.box([x0 + 0.3, roof + 0.6, 0.0], [0.4, 1.2, z1 - z0 - 0.8], "#2f6a4a")
    b.mark("perch", x0 + 6.0, roof, 0.0)
    RIGS["flagpole"] = (x1 - 4.0, roof, 0.0)
    b.cyl([x1 - 4.0, roof + 6.0, 0.0], [0.5, 12.0, 0.5], "#d8d4cc", material="metal")
    _keep(rect(x0 - 12.0, x1 + 6.0, z0 - 2.0, z1 + 2.0))


# ============================================================== loop garden
def _loop_garden(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The Loop Garden north of the junction: the toy line's loop of narrow
    track round a garden of rings of flowers, the memorial on its stepped
    plinth in the middle, benches round the edge and the halt where the
    little blue engine stops."""
    cx, cz, r = LOOP
    y = 20.0
    b.cyl([cx, y + 0.05, cz], [36.0, 0.1, 36.0], MEADOW, collide=False)
    for ring, (rr, n, cols) in enumerate(((8.0, 12, (RHODO, "#f2d23a")), (12.5, 18, ("#f28ab0", "#f6f2e8")),
                                          (16.0, 24, (SAFFRON, "#8a3ad8")))):
        for k in range(n):
            a = k * math.pi * 2.0 / n + ring * 0.2
            b.sphere([cx + math.cos(a) * rr, y + 0.6, cz + math.sin(a) * rr], [2.0, 1.0, 2.0], cols[k % 2],
                     collide=False)
    for k, (s, h) in enumerate(((10.0, 0.8), (7.0, 0.8), (4.6, 1.0))):
        b.box([cx, y + sum((0.8, 0.8, 1.0)[:k]) + h / 2.0, cz], [s, h, s], "#a8a090" if k % 2 == 0 else "#c8c0b0",
              studs=True)
    b.box([cx, y + 2.6 + 5.0, cz], [1.8, 10.0, 1.8], "#d8d0c0")
    b.cone([cx, y + 13.6, cz], [2.2, 2.0, 2.2], "#d8d0c0")
    b.box([cx, y + 4.2, cz + 0.92], [1.2, 1.4, 0.06], GOLD, collide=False,
          decal=sign_decal("LEST WE FORGET", "#8a6a2a", "#f6e6b0", 1.0))
    # the toy line's loop of narrow track
    n = 64
    for k in range(n):
        a0, a1 = k * math.pi * 2.0 / n, (k + 1) * math.pi * 2.0 / n
        am = (a0 + a1) / 2.0
        mx, mz = cx + math.cos(am) * r, cz + math.sin(am) * r
        yaw = -am
        b.box([mx, y + 0.1, mz], [3.0, 0.2, 0.7], "#6a4a30", collide=False, r=[0.0, yaw, 0.0])
        seg = r * (a1 - a0) + 0.1
        for side in (-0.8, 0.8):
            rx, rz = cx + math.cos(am) * (r + side), cz + math.sin(am) * (r + side)
            b.box([rx, y + 0.28, rz], [0.2, 0.16, seg], "#8c8a86", collide=False, r=[0.0, yaw, 0.0],
                  material="metal")
    # the halt and benches
    slab(b, rect(cx + r + 4.0, cx + r + 8.0, cz - 6.0, cz + 6.0), y + 1.0, 1.0, "#a07a52", studs=True)
    b.box([cx + r + 7.6, y + 1.0 + 1.6, cz], [0.3, 3.2, 3.0], CREAM,
          decal=sign_decal("LOOP", CREAM, "#2f5a3a", 0.94))
    for k in range(6):
        a = math.pi / 6.0 + k * math.pi / 3.0
        bx, bz = cx + math.cos(a) * 26.5, cz + math.sin(a) * 26.5
        b.box([bx, y + 0.7, bz], [2.6, 1.4, 2.6], WOOD)
    RIGS["toytrain"] = (cx, y + 0.3, cz, r)
    _keep(rect(cx - 30.0, cx + 30.0, cz - 30.0, cz + 30.0))


# ==================================================================== temple
def _temple(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """A little Hindu temple south of the junction: its plinth stepped up
    from the street, the porch on four pillars hung with bells, the
    sanctum, and the shikhara climbing in bands of saffron and white to its
    gilt kalash, a red pennant flying."""
    tx, tz = TEMPLE
    y = SADDLE
    slab(b, rect(tx - 14.0, tx + 14.0, tz - 12.0, tz + 12.0), y + 1.2, 1.2, "#c8b8a0", studs=True)
    slab(b, rect(tx - 12.0, tx + 12.0, tz - 10.0, tz + 12.0), y + 2.4, 1.2, "#d8c8b0", studs=True)
    y2 = y + 2.4
    sanctum = rect(tx - 7.0, tx + 7.0, tz - 2.0, tz + 11.0)
    building(b, sanctum, y2, 9.0, "#f2e2c8", roof_colour="#e8903a", doors={"z-": [(tx - 2.0, tx + 2.0, y2 + 6.0)]},
             lights=WARM)
    threshold(b, sanctum, "z-", (tx - 2.0, tx + 2.0), y0=y2)
    top = y2 + 9.0 + 1.2
    for k in range(7):
        s = 13.0 - k * 1.6
        b.box([tx, top + k * 2.0 + 1.0, tz + 4.5], [s, 2.0, s * 0.9],
              ("#f2a33a", "#f6eee0")[k % 2])
    b.sphere([tx, top + 14.6, tz + 4.5], [2.4, 1.6, 2.4], GOLD, material="metal")
    b.cone([tx, top + 16.0, tz + 4.5], [1.0, 1.8, 1.0], GOLD, material="metal")
    b.cyl([tx + 1.2, top + 17.0, tz + 4.5], [0.3, 6.0, 0.3], "#6a4a30")
    RIGS["pennant"] = (tx + 1.2, top + 19.6, tz + 4.5)
    # the porch
    for px in (tx - 6.0, tx + 6.0):
        for pz in (tz - 9.0, tz - 3.0):
            b.box([px, y2 + 3.4, pz], [1.0, 6.8, 1.0], "#e8d8c0")
    slab(b, rect(tx - 7.4, tx + 7.4, tz - 10.0, tz - 2.0), y2 + 7.4, 0.6, "#e8903a")
    for k in range(3):
        b.cone([tx - 3.0 + k * 3.0, y2 + 6.1, tz - 6.0], [1.0, 1.2, 1.0], GOLD, material="metal", collide=False)
        b.box([tx - 3.0 + k * 3.0, y2 + 6.75, tz - 6.0], [0.1, 0.3, 0.1], "#3a3a3a", collide=False)
    RIGS["bells"] = [(tx - 3.0 + k * 3.0, y2 + 6.1, tz - 6.0) for k in range(3)]
    RIGS["lamps"].append(((tx, y2 + 0.5, tz + 8.0), 5))
    _keep(rect(tx - 15.0, tx + 15.0, tz - 13.0, tz + 13.0))


# ===================================================================== hotel
def _hotel(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The Hill Hotel on its terrace above the market: three storeys of
    cream and red, a veranda along the front, tea tables on the lawn under
    striped umbrellas, a flag on the roof."""
    x0, x1, z0, z1 = HOTEL
    y = 22.0
    storeyed(b, HOTEL, [8.0, 7.0, 7.0], "#f2e2c4", roof=TIN_RED, floor="#8a6a4a",
             doors={"z-": [(36.0, 44.0, y + 6.6)]},
             windows=[{"z-": [(20.0, 30.0, y + 2.6, y + 6.0), (50.0, 60.0, y + 2.6, y + 6.0)]},
                      {"z-": [(20.0, 28.0, y + 10.0, y + 13.4), (36.0, 44.0, y + 10.0, y + 13.4),
                              (52.0, 60.0, y + 10.0, y + 13.4)]},
                      {"z-": [(20.0, 28.0, y + 17.0, y + 20.4), (36.0, 44.0, y + 17.0, y + 20.4),
                              (52.0, 60.0, y + 17.0, y + 20.4)]}], base=y)
    threshold(b, HOTEL, "z-", (36.0, 44.0), y0=y)
    gable(b, HOTEL, y + 22.0 + 1.2, TIN_RED, "x", 4, 1.3, 0.8)
    slab(b, rect(x0, x1, z0 - 6.0, z0), y + 0.8, 0.8, "#a07a52", studs=True)
    slab(b, rect(x0 - 0.6, x1 + 0.6, z0 - 6.6, z0), y + 7.4, 0.4, TIN_RED)
    for px in (x0 + 0.5, 28.0, 52.0, x1 - 0.5):
        b.box([px, y + 3.9, z0 - 5.7], [0.5, 6.2, 0.5], WHITEWASH)
    wall_sign(b, 40.0, y + 8.8, z0 - 0.36, 22.0, 2.0, sign_decal("THE HILL HOTEL", "#7a2a2a", CREAM, 11.0), "z-",
              "#7a2a2a")
    for k, tx in enumerate((22.0, 40.0, 58.0)):
        tz = z0 - 12.0
        b.cyl([tx, y + 1.4, tz], [3.0, 0.3, 3.0], WHITEWASH)
        b.cyl([tx, y + 0.65, tz], [0.5, 1.3, 0.5], "#3a3a3a")
        b.cyl([tx, y + 3.9, tz], [0.25, 4.7, 0.25], "#e8e0d0")
        b.cone([tx, y + 6.8, tz], [7.0, 1.6, 7.0], ("#c4402e", "#3a6ac8", "#e8b23a")[k], collide=False)
    b.cyl([x1 + 3.0, y + 15.0, z0 + 4.0], [0.5, 30.0, 0.5], "#d8d4cc", material="metal")
    RIGS["hotelflag"] = (x1 + 3.0, y + 29.4, z0 + 4.0)
    _keep(rect(x0 - 4.0, x1 + 4.0, z0 - 16.0, z1 + 2.0))


# =============================================================== hill houses
def _houses_plan():
    """The houses stacked up the hills north and south of the town."""
    rnd = random.Random(77)
    out = []
    colours = ("#f2a8bc", "#a8d4f2", "#f2e07a", "#c8a8e8", "#b8e0b0", "#f0b8a0", "#f6f2e8", "#f2c890")
    roofs = (TIN_RED, TIN_BLUE, TIN_GREEN)
    for side in (-1.0, 1.0):
        for row, zc in enumerate((198.0, 216.0, 234.0)):
            for k, xc in enumerate((-46.0, -24.0, -2.0, 20.0, 42.0, 64.0, 86.0, 108.0, 130.0)):
                if side > 0 and row == 0 and 0.0 < xc < 74.0:
                    continue                      # (the hotel's lawn below)
                w = rnd.choice((12.0, 14.0, 16.0))
                x = xc + rnd.uniform(-1.5, 1.5) + (9.0 if row == 1 else 0.0)
                z = side * (zc + rnd.uniform(-1.5, 1.5))
                w = min(w, 18.0)
                out.append((rect(x - w / 2.0 + 1.0, x + w / 2.0 - 1.0, z - 4.5, z + 4.5), "z+" if side < 0 else "z-",
                            rnd.choice(colours), rnd.choice(roofs),
                            (7.0, 6.0) if row == 0 and rnd.random() < 0.6 else (7.0,)))
    return out


HOUSES = _houses_plan()
HOUSE_Y: list = []


def _hill_houses(b: ArenaArea, rng: random.Random, land: Land) -> None:
    for (area, facing, colour, roof, heights), y in zip(HOUSES, HOUSE_Y):
        _house(b, area, y, heights, colour, roof, facing, simple=True)
        cx = (area[0] + area[1]) / 2.0
        cz = (area[2] + area[3]) / 2.0
        if rng.random() < 0.45:
            RIGS["monkeys"].append((cx + rng.uniform(-3.0, 3.0), y + sum(heights) + 1.2 + 3.3, cz))
        if rng.random() < 0.35:
            b.box([area[1] - 2.0, y + sum(heights) + 1.2 + 2.0, cz], [1.2, 4.0, 1.2], "#8a7a6a")
            RIGS["smoke"].append((area[1] - 2.0, y + sum(heights) + 1.2 + 4.2, cz))


# ===================================================================== gompa
def _gompa(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """Ghoom Gompa on its crag over Monastery Hill: the assembly hall, white
    with a maroon frieze, its golden-roofed shrine room on top and victory
    banners at its corners; the courtyard with its tall prayer-flag pole,
    the big prayer wheel's house and two stupas; the grand stair down to
    the station; monks blowing the long horns on the roof at dawn."""
    y = 30.0
    hall = rect(316.0, 352.0, -232.0, -210.0)
    building(b, hall, y, 11.0, WHITEWASH, roof_colour=MAROON, floor_colour="#8a5a3a",
             doors={"z+": [(330.0, 338.0, y + 8.0)]},
             windows={"z+": [(320.0, 326.0, y + 5.0, y + 8.0), (342.0, 348.0, y + 5.0, y + 8.0)],
                      "x-": [(-226.0, -220.0, y + 5.0, y + 8.0)], "x+": [(-226.0, -220.0, y + 5.0, y + 8.0)]},
             glass=False, lights=WARM)
    threshold(b, hall, "z+", (330.0, 338.0), y0=y)
    # the maroon frieze under the roof
    b.box([334.0, y + 10.0, -209.8], [36.4, 2.0, 0.4], MAROON)
    b.box([334.0, y + 10.0, -232.2], [36.4, 2.0, 0.4], MAROON)
    b.box([315.8, y + 10.0, -221.0], [0.4, 2.0, 21.6], MAROON)
    b.box([352.2, y + 10.0, -221.0], [0.4, 2.0, 21.6], MAROON)
    roof = y + 11.0 + 1.2
    # the shrine room on the roof under its golden roof
    shrine = rect(326.0, 342.0, -226.0, -216.0)
    building(b, shrine, roof, 6.0, "#f2e6d0", roof_colour=GOLD, doors={"z+": [(331.0, 337.0, roof + 4.6)]},
             lights=WARM)
    threshold(b, shrine, "z+", (331.0, 337.0), y0=roof)
    gable(b, shrine, roof + 6.0 + 1.2, GOLD, "x", 3, 1.2, 1.4)
    b.sphere([334.0, roof + 11.6, -221.0], [1.6, 1.6, 1.6], GOLD, material="metal")
    b.cone([334.0, roof + 13.4, -221.0], [0.9, 2.0, 0.9], GOLD, material="metal")
    for gx, gz in ((317.4, -230.6), (350.6, -230.6), (317.4, -211.4), (350.6, -211.4)):
        b.cyl([gx, roof + 1.6, gz], [1.2, 3.2, 1.2], GOLD, material="metal")
    # the stair up the east side to the roof (a perch over the hill)
    flight(b, "z", -210.0, -230.0, 352.0, 356.0, y, roof, "#a8a090", fill=y)
    b.mark("perch", 322.0, roof, -214.0)
    RIGS["horns"] = (334.0, roof, -212.4)
    RIGS["lamps"].append(((334.0, y + 0.4, -228.0), 9))
    # the courtyard: the prayer-flag pole, the wheel house, two stupas
    b.cyl([334.0, y + 12.0, -200.0], [0.9, 24.0, 0.9], "#6a4a30")
    b.box([334.0, y + 0.5, -200.0], [3.0, 1.0, 3.0], "#a8a090")
    RIGS["darchor"] = (334.0, y + 24.0, -200.0)
    for k, (fx, fz) in enumerate(((317.0, -211.0), (351.0, -211.0), (308.0, -194.0), (360.0, -194.0))):
        RIGS["flags"].append(((334.0, y + 22.0, -200.0), (fx, roof + 3.2 if k < 2 else y + 8.0, fz)))
        if k >= 2:
            b.cyl([fx, y + 4.0, fz], [0.4, 8.0, 0.4], WOOD_DARK)
    wheel = rect(352.0, 362.0, -206.0, -196.0)
    for px in (wheel[0] + 0.5, wheel[1] - 0.5):
        for pz in (wheel[2] + 0.5, wheel[3] - 0.5):
            b.box([px, y + 3.5, pz], [0.8, 7.0, 0.8], MAROON)
    slab(b, rect(wheel[0] - 0.6, wheel[1] + 0.6, wheel[2] - 0.6, wheel[3] + 0.6), y + 7.6, 0.6, GOLD)
    RIGS["bigwheel"] = (357.0, y, -201.0)
    for sx in (310.0,):
        _stupa(b, sx, -201.0, y, 1.0)
    _keep(rect(306.0, 362.0, -236.0, -192.0))
    # the grand stair down to the station
    flight(b, "z", -177.0, -190.0, 328.0, 340.0, RIDGE, y, "#a8a090", fill=RIDGE)
    _keep(rect(326.0, 342.0, -190.0, -176.0))


def _stupa(b: ArenaArea, x: float, z: float, y: float, s: float) -> None:
    b.box([x, y + 0.6 * s, z], [6.0 * s, 1.2 * s, 6.0 * s], WHITEWASH, studs=True)
    b.box([x, y + 1.7 * s, z], [4.4 * s, 1.0 * s, 4.4 * s], "#e8e2d4")
    b.sphere([x, y + 3.6 * s, z], [4.2 * s, 3.8 * s, 4.2 * s], WHITEWASH)
    b.box([x, y + 5.9 * s, z], [1.6 * s, 1.0 * s, 1.6 * s], GOLD)
    b.cone([x, y + 7.6 * s, z], [1.2 * s, 2.4 * s, 1.2 * s], GOLD, material="metal")


# =================================================================== sunrise
def _sunrise(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """Sunrise Point over the terminus: a stone terrace with a parapet, a
    two-tiered pavilion, coin telescopes trained on the snows, a chai stall
    and a crowd of early risers with their cameras out."""
    y = 30.0
    flight(b, "z", 177.0, 190.0, 328.0, 340.0, RIDGE, y, "#a8a090", fill=RIDGE)
    _keep(rect(326.0, 342.0, 176.0, 190.0))
    b.box([334.0, y + 0.7, 235.5], [56.0, 1.4, 1.0], "#a8a090")
    b.box([361.5, y + 0.7, 214.0], [1.0, 1.4, 42.0], "#a8a090")
    for px in (320.0, 348.0):
        for pz in (204.0, 224.0):
            b.box([px, y + 3.8, pz], [1.2, 7.6, 1.2], MAROON)
    slab(b, rect(317.0, 351.0, 201.0, 227.0), y + 8.2, 0.6, GOLD)
    slab(b, rect(324.0, 344.0, 208.0, 220.0), y + 9.4, 1.2, "#c4402e")
    b.cone([334.0, y + 10.6, 214.0], [6.0, 2.4, 6.0], GOLD, material="metal")
    for k, tx in enumerate((316.0, 334.0, 352.0)):
        b.box([tx, y + 1.0, 231.0], [0.6, 2.0, 0.6], "#3a3a3e", material="metal")
        b.box([tx, y + 2.4, 231.0], [1.2, 0.8, 1.6], "#c8a040", material="metal")
    wall_sign(b, 352.0, y + 2.4, 193.0, 14.0, 1.6, sign_decal("SUNRISE POINT  8482 FT", "#2f5a3a", CREAM, 9.0),
              "z-", "#2f5a3a")
    b.box([352.0, y + 0.8, 193.0], [14.6, 1.6, 0.6], "#a8a090")
    b.box([316.0, y + 1.0, 210.0], [5.0, 2.0, 2.6], WOOD)
    b.cyl([316.0, y + 2.6, 210.0], [1.2, 1.2, 1.2], "#c8c8c8", material="metal")
    RIGS["crowd"] = (334.0, y, 214.0)
    _keep(rect(306.0, 362.0, 192.0, 236.0))


# ===================================================================== gorge
def _gorge(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The gorge between the two eastern ridges: the stream across the
    saddle going over the falls, the plunge pool, the torrent down the
    gorge between boulders; the tea ropeway swinging its chests across
    overhead and the long suspension footbridge -- prayer flags on its
    cables -- from one ridge to the other."""
    # the stream across the saddle, over the lip, the plunge pool and on
    for x in range(126, 176, 8):
        b.water(float(x) + 4.0, 0.0, 8.0, 7.0, SADDLE + 0.35, "#7ac0d8")
    b.water(186.0, 0.0, 20.0, 18.0, 6.35, "#6ab0d0")
    x = 196.0
    while x < 400.0:
        h = land.height(x + 4.0, 0.0)
        b.water(x + 4.0, 0.0, 8.0, 8.0, h + 0.35, "#6ab0d0")
        x += 8.0
    # the rock towers either side of the lip, the falls between them
    for side in (-1.0, 1.0):
        tz = side * 15.0
        for k, (w, h, c) in enumerate(((9.0, 9.0, ROCK_DARK), (7.4, 8.0, ROCK), (5.4, 6.0, "#a8a49a"))):
            y0 = 6.0 + sum((9.0, 8.0, 6.0)[:k])
            b.box([181.0 + k * 0.6, y0 + h / 2.0, tz + side * k * 0.4], [w, h, w * 0.8], c)
        b.box([181.8, 29.3, tz + side * 0.8], [5.4, 0.6, 4.4], "#5a8a4a")
        b.cone([182.0, 32.6, tz + side * 0.8], [4.0, 6.0, 4.0], PINE, collide=False)
    _keep(rect(175.0, 190.0, -22.0, 22.0))
    for k in range(10):
        fx = 200.0 + k * 19.0
        h = land.height(fx, 0.0)
        b.box([fx, h + 0.42, (k % 3 - 1) * 1.6], [3.6, 0.1, 5.0], "#f6fbff", collide=False, material="glass",
              alpha=0.8)
    for k in range(9):
        bx = 150.0 + k * 9.0 if k < 3 else 200.0 + (k - 3) * 30.0
        bz = (6.0 + (k % 3) * 2.0) * (1.0 if k % 2 else -1.0)
        h = land.height(bx, bz)
        b.box([bx, h + 1.0, bz], [3.4, 2.0, 3.0], ROCK)
        b.box([bx + 0.4, h + 2.6, bz - 0.2], [2.2, 1.2, 2.0], ROCK_DARK)
    # boulders and ferns down the gorge, clear of the stream and the bridge
    placed = 0
    for k in range(120):
        if placed >= 30:
            break
        gx = rng.uniform(196.0, 394.0)
        gz = rng.uniform(8.0, 66.0) * (1.0 if k % 2 else -1.0)
        if abs(gx - FOOTBRIDGE_X) < 7.0 or abs(gx - ROPEWAY_X) < 7.0 or _blocked(gx, gz):
            continue
        h = land.height(gx, gz)
        if k % 3:
            from .scenery import outcrop
            outcrop(b, gx, gz, rng.uniform(3.4, 6.4), rng.uniform(1.6, 3.4), rng.uniform(3.0, 5.4), base=h - 0.3,
                    colour=rng.choice([ROCK, ROCK_DARK, "#9a948a"]), cap=rng.choice([None, "#5a7a44"]))
            _keep(rect(gx - 3.5, gx + 3.5, gz - 3.5, gz + 3.5))
        else:
            for j in range(3):
                b.sphere([gx + j * 1.4 - 1.4, h + 0.9, gz + (j % 2) * 1.2], [2.6, 1.8, 2.4],
                         ("#3e7a3a", "#4e8a3e", "#2f6a34")[j], collide=False)
        placed += 1
    # the ropeway's two stations
    for side in (-1.0, 1.0):
        sz = side * 98.0
        h = land.height(ROPEWAY_X, sz)
        for dx in (-3.0, 3.0):
            for dz in (-3.0, 3.0):
                b.box([ROPEWAY_X + dx, h + 6.0, sz + dz], [1.0, 12.0, 1.0], WOOD_DARK)
        slab(b, rect(ROPEWAY_X - 4.0, ROPEWAY_X + 4.0, sz - 4.0, sz + 4.0), h + 12.6, 0.6, WOOD)
        b.box([ROPEWAY_X, h + 14.1, sz], [5.0, 3.0, 4.0], TIN_GREEN)
        RIGS.setdefault("ropeway", []).append((ROPEWAY_X, h + 14.8, sz))
        _keep(rect(ROPEWAY_X - 5.0, ROPEWAY_X + 5.0, sz - 5.0, sz + 5.0))
    # the footbridge
    fx = FOOTBRIDGE_X
    deck = RIDGE + 0.4
    slab(b, rect(fx - 2.6, fx + 2.6, -96.0, 96.0), deck, 0.4, "#8a6a48", studs=True)
    for side in (-1.0, 1.0):
        b.box([fx + side * 2.45, deck + 0.7, 0.0], [0.3, 1.4, 192.0], "#6a4a30")
        for tz in (-96.0, 96.0):
            b.box([fx + side * 3.2, RIDGE + 8.0, tz], [1.0, 16.0, 1.0], "#5a4a3a")
        for k in range(-9, 10):
            hz = k * 10.0
            top = RIDGE + 16.0 - 13.0 * (1.0 - (hz / 96.0) ** 2)
            if top - (deck + 1.4) > 0.6:
                b.box([fx + side * 2.45, (deck + 1.4 + top) / 2.0, hz], [0.16, top - deck - 1.4, 0.16], "#4a4a4a",
                      material="metal")
    for tz in (-96.0, 96.0):
        b.box([fx, RIDGE + 16.6, tz], [7.4, 1.2, 1.2], "#5a4a3a")
    RIGS["bridge"] = (fx, RIDGE + 16.0, deck)
    _keep(rect(fx - 5.0, fx + 5.0, -100.0, 100.0))


# ===================================================================== yards
def _yard_props(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """At each yard: the water tank on its stilts (a perch), the little blue
    tank engine on its siding under the shed roof, sacks and chests."""
    from .scenery import locomotive, stub_track
    for side in (-1.0, 1.0):
        rails.water_tower(b, -300.0, side * 200.0, "#5a6a7a", height=15.0, side=1.0)
        _keep(rect(-310.0, -276.0, side * 200.0 - 10.0, side * 200.0 + 10.0))
        z = side * 186.0
        stub_track(b, -394.0, -350.0, z, base=0.0)
        locomotive(b, -374.0, z, along="x", facing=1.0, colour="#2f5aa8", trim=GOLD, base=0.0,
                   name="DHR 788" if side < 0 else "DHR 791", tender=False, stack="straight")
        for px in (-392.0, -372.0, -352.0):
            for pz in (z - 4.6, z + 4.6):
                b.box([px, 7.0, pz], [0.8, 14.0, 0.8], WOOD_DARK)
        slab(b, rect(-394.0, -350.0, z - 5.6, z + 5.6), 14.6, 0.6, TIN_RED if side < 0 else TIN_BLUE)
        _keep(rect(-396.0, -348.0, z - 7.0, z + 7.0))
        for k in range(3):
            b.box([-326.0 + k * 3.0, 1.2, side * 176.0], [2.6, 2.4, 2.6], "#b8875a",
                  decal=sign_decal("TEA", "#b8875a", "#3a2414", 1.0))
        _keep(rect(-328.0, -318.0, side * 176.0 - 3.0, side * 176.0 + 3.0))


# ================================================================== terraces
def _terraces(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The tea: rows of clipped bushes along every terrace of the two spurs
    the zig-zags climb, a path left every other bush; silver oaks standing
    over them for shade; and tea pickers working along the rows."""
    rows = {}
    for i, j, x, z in land.cells():
        az = abs(z)
        if not (x < -150.0 and 96.0 < az < 178.0):
            continue
        if (i + j) % 2:
            continue
        h = land.top(i, j)
        if h < 0.6 or land.hole[j][i]:
            continue
        if not off_lines(LANES, x, z, 2.4, 8.5) or _blocked(x, z):
            continue
        if any(abs(land.height(x + dx, z) - h) > 0.01 for dx in (-2.4, 2.4)):
            continue                                       # (a bush sits on one terrace)
        b.sphere([x, h + 0.55, z], [4.6, 1.5, 2.6], TEA_LIGHT if (i // 2 + j) % 3 else "#4e9a40", collide=False)
        rows.setdefault((int(h), z > 0), []).append((x, h, z))
        if (i * 7 + j * 3) % 29 == 0:
            b.cyl([x + 2.5, h + 6.0, z + 1.2], [0.9, 12.0, 0.9], "#8a7a64")
            b.sphere([x + 2.5, h + 13.0, z + 1.2], [6.0, 3.6, 5.0], "#6a9a4a", collide=False)
            b.sphere([x + 3.4, h + 14.6, z + 0.4], [3.6, 2.4, 3.4], "#7aaa52", collide=False)
    # the pickers: along a few of the longest rows
    picked = 0
    for key in sorted(rows, key=lambda k: -len(rows[k])):
        pts = sorted(rows[key])
        if len(pts) < 8 or picked >= 6:
            continue
        a, c = pts[1], pts[min(len(pts) - 2, 6)]
        if abs(a[2] - c[2]) > 6.0:
            continue
        RIGS["pickers"].append(((a[0], a[1], a[2] + (2.2 if a[2] > 0 else -2.2)),
                                (c[0], c[1], c[2] + (2.2 if c[2] > 0 else -2.2))))
        picked += 1


# =================================================================== scatter
def _scatter(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The hillsides: deodar and pine climbing the outer hills, flowering
    rhododendrons, bamboo, boulders and mani walls carved with prayers,
    tall lungta poles with their flags, little chortens -- and, up by the
    gompa, a line of very large footprints in a patch of old snow."""
    hx, hz = HALF

    def ok(x: float, z: float) -> bool:
        return not _blocked(x, z) and off_lines(LANES, x, z, 3.0, 11.0) and \
            level_at(land, x, z, 2.5, 1.01) is not None and land.height(x, z) > 0.5

    def pine(x: float, z: float) -> bool:
        y = land.height(x, z)
        rails.fir(b, x, z, scale=rng.uniform(1.1, 1.7), leaf=rng.choice([PINE, "#2a5236", "#355f40"]),
                  trunk="#5a4030", y=y - 0.2)
        _keep(rect(x - 2.0, x + 2.0, z - 2.0, z + 2.0))
        return True

    # the forest on the outer hills, north and south
    scatter(rng, rect(-390.0, 390.0, -246.0, -188.0), 36, 900, lambda x, z: ok(x, z) and abs(z) > 186.0, pine)
    scatter(rng, rect(-390.0, 390.0, 188.0, 246.0), 36, 900, lambda x, z: ok(x, z) and abs(z) > 186.0, pine)

    def rhodo(x: float, z: float) -> bool:
        y = land.height(x, z)
        b.cyl([x, y + 2.4, z], [1.0, 4.8, 1.0], "#6a4a3a")
        b.sphere([x, y + 6.6, z], [7.0, 4.6, 6.4], "#3e6a36", collide=False)
        for k in range(6):
            a = k * 1.05 + x * 0.1
            b.sphere([x + math.cos(a) * 2.6, y + 6.8 + (k % 2) * 1.4, z + math.sin(a) * 2.4], [1.6, 1.4, 1.6],
                     RHODO if k % 3 else "#f26a8a", collide=False)
        _keep(rect(x - 2.0, x + 2.0, z - 2.0, z + 2.0))
        return True

    scatter(rng, rect(-150.0, 390.0, -180.0, 180.0), 26, 900, lambda x, z: ok(x, z) and not (x > 170 and abs(z) < 70),
            rhodo)

    def bamboo(x: float, z: float) -> bool:
        y = land.height(x, z)
        for k in range(5):
            a = k * 1.26
            h = rng.uniform(9.0, 14.0)
            b.cyl([x + math.cos(a) * 0.9, y + h / 2.0, z + math.sin(a) * 0.9], [0.5, h, 0.5],
                  rng.choice(["#6a9a3a", "#7aaa44", "#5a8a32"]))
            b.sphere([x + math.cos(a) * 1.6, y + h - 0.6, z + math.sin(a) * 1.6], [3.0, 2.0, 3.0], "#7aaa44",
                     collide=False)
        _keep(rect(x - 2.5, x + 2.5, z - 2.5, z + 2.5))
        return True

    scatter(rng, rect(-390.0, 390.0, -180.0, 180.0), 10, 600, ok, bamboo)

    def rock(x: float, z: float) -> bool:
        y = land.height(x, z)
        from .scenery import outcrop
        outcrop(b, x, z, rng.uniform(3.0, 5.0), rng.uniform(1.4, 2.6), rng.uniform(2.6, 4.0), base=y - 0.3,
                colour=rng.choice([ROCK, ROCK_DARK, "#9a9488"]))
        _keep(rect(x - 3.0, x + 3.0, z - 3.0, z + 3.0))
        return True

    scatter(rng, rect(-390.0, 390.0, -240.0, 240.0), 34, 900, ok, rock)

    def mani(x: float, z: float) -> bool:
        y = land.height(x, z)
        b.box([x, y + 0.7, z], [8.0, 1.4, 2.0], "#8a8478")
        for k in range(5):
            b.box([x - 3.2 + k * 1.6, y + 1.7, z], [1.2, 0.6, 1.6], ("#a8a090", "#9a8a78", "#b8b0a0")[k % 3])
        b.box([x, y + 0.9, z + 1.02], [7.0, 0.8, 0.06], "#3a5aa8", collide=False,
              decal=sign_decal("OM MANI PADME HUM", "#3a5aa8", "#f6e6b0", 8.0))
        _keep(rect(x - 5.0, x + 5.0, z - 2.0, z + 2.0))
        return True

    scatter(rng, rect(-150.0, 300.0, -170.0, 170.0), 8, 500, lambda x, z: ok(x, z) and level_at(land, x, z, 4.5, 0.01)
            is not None, mani)

    def lungta(x: float, z: float) -> bool:
        y = land.height(x, z)
        b.cyl([x, y + 7.0, z], [0.5, 14.0, 0.5], "#6a4a30")
        RIGS.setdefault("lungta", []).append((x, y + 14.0, z))
        _keep(rect(x - 1.5, x + 1.5, z - 1.5, z + 1.5))
        return True

    scatter(rng, rect(-390.0, 390.0, -230.0, 230.0), 14, 600, ok, lungta)

    def chorten(x: float, z: float) -> bool:
        y = land.height(x, z)
        _stupa(b, x, z, y, 0.6)
        _keep(rect(x - 3.0, x + 3.0, z - 3.0, z + 3.0))
        return True

    scatter(rng, rect(-150.0, 390.0, -200.0, 200.0), 6, 500,
            lambda x, z: ok(x, z) and level_at(land, x, z, 3.0, 0.01) is not None, chorten)
    # the footprints in the old snow up by the gompa, and the boulder they
    # go behind (the yeti looks out from it now and then)
    sx, sz = 254.0, -226.0
    y = land.height(sx, sz)
    b.box([sx, y + 0.05, sz], [24.0, 0.1, 10.0], SNOW, collide=False)
    for k in range(6):
        b.box([sx - 9.0 + k * 3.6, y + 0.13, sz + (1.4 if k % 2 else -1.4)], [2.0, 0.06, 1.0], "#c8d0dc",
              collide=False)
    b.box([sx + 14.0, y + 2.6, sz], [5.0, 5.2, 6.0], ROCK)
    b.box([sx + 14.4, y + 6.0, sz - 0.4], [3.6, 1.6, 4.4], ROCK_DARK)
    RIGS["yeti"] = (sx + 14.0, y, sz)
    _keep(rect(sx - 13.0, sx + 18.0, sz - 6.0, sz + 6.0))
    # the one golden tea bush, on the hidden terrace behind the factory
    gx, gz = -396.0, -36.0
    gy = land.height(gx, gz)
    b.sphere([gx, gy + 0.7, gz], [3.0, 1.6, 2.6], "#f2c83a", material="metal", collide=False)
    b.box([gx, gy + 0.05, gz], [3.4, 0.1, 3.0], "#7a5a3a", collide=False)


# ====================================================================== rigs
# the townsfolk going about their day: (from, to, who)
FOLK = (((-150.0, SADDLE + 0.3, 3.0), (-62.0, SADDLE + 0.3, -3.0), "lady"),
        ((-70.0, SADDLE + 0.3, -2.5), (-146.0, SADDLE + 0.3, 2.5), "porter"),
        ((-24.0, SADDLE, -54.0), (30.0, SADDLE, -54.0), "kids"),
        ((30.0, SADDLE, 54.0), (-36.0, SADDLE, 52.0), "trader"),
        ((CHORTEN[0], SADDLE, CHORTEN[1]), (CHORTEN[0] + 10.0, SADDLE, CHORTEN[1]), "kora"),
        ((CHORTEN[0], SADDLE, CHORTEN[1]), (CHORTEN[0] + 10.5, SADDLE, CHORTEN[1]), "kora2"),
        ((62.0, SADDLE, -14.0), (62.0, SADDLE, 14.0), "porter"),
        ((-326.0 + 4.0, 19.2, -6.0), (-326.0 + 4.0, 19.2, 6.0), "porter2"),
        ((310.0, 30.0, -200.0), (358.0, 30.0, -204.0), "monk"),
        ((40.0, 20.0, -170.0), (40.0, 20.0, -114.0), "lady2"),
        ((-6.0, SADDLE, 90.0), (40.0, SADDLE, 94.0), "kids2"))


def _spur_flags(b: ArenaArea, land: Land) -> None:
    """Prayer flags strung from poles on the crest down over the tea of
    both spurs, and across the saddle's shoulders."""
    for a2, q2 in (((-290.0, -60.0), (-250.0, -96.0)), ((-200.0, -40.0), (-160.0, -70.0))):
        for flip in (1.0, -1.0):
            ends = []
            for x, z in (a2, q2):
                z *= flip
                y = land.height(x, z)
                b.cyl([x, y + 5.0, z], [0.5, 10.0, 0.5], WOOD_DARK)
                _keep(rect(x - 1.5, x + 1.5, z - 1.5, z + 1.5))
                ends.append((x, y + 10.0, z))
            RIGS["flags"].append((ends[0], ends[1]))


def _rigs(b: ArenaArea, land: Land) -> None:
    wind = [0.7, 0.25]
    yaw = math.atan2(-wind[0], -wind[1])
    b.rig("rr_weather", 0.0, 0.0, 0.0, weather="mist", wind=wind)
    for x, y, z in RIGS["smoke"]:
        b.rig("rr_smoke", x, y, z, wind=wind, rate=0.3, h=18.0, size=1.4, colour="#d8d4cc")
    for (x, y, z), fyaw, r in RIGS["clocks"]:
        b.rig("rr_clock", x, y, z, yaw=fyaw, tilt=0.0, r=r)
    if RIGS.get("vane"):
        x, y, z = RIGS["vane"]
        b.rig("rr_vane", x, y, z, yaw=yaw)
    for a, q in RIGS["lights"]:
        b.rig("rr_lights", a[0], a[1], a[2], q=list(q), n=14, sag=2.4,
              colours=["#ffd27a", "#ff8ab0", "#8ad0ff", "#b8ff8a"])
    for key, colours in (("flagpole", ["#2f6a4a", CREAM, "#c4402e"]), ("hotelflag", ["#7a2a2a", CREAM, "#7a2a2a"]),
                         ("pennant", ["#d8302a", "#f2a52a", "#d8302a"])):
        if RIGS.get(key):
            x, y, z = RIGS[key]
            b.rig("rr_flag", x, y, z, w=3.6 if key != "pennant" else 2.6, h=2.2 if key != "pennant" else 1.4,
                  yaw=yaw, colours=colours)
    # prayer flags: strings of the five colours
    for k, (a, q) in enumerate(RIGS["flags"]):
        b.rig("zigzag_flags", a[0], a[1], a[2], q=list(q), sag=1.6, seed=k)
    for k, (x, y, z) in enumerate(RIGS.get("lungta", [])):
        b.rig("zigzag_lungta", x, y, z, h=12.0, seed=k)
    for (a, q, n, s) in RIGS["wheels"]:
        b.rig("zigzag_wheels", a[0], a[1], a[2], q=list(q), n=n, s=s)
    if RIGS.get("bigwheel"):
        x, y, z = RIGS["bigwheel"]
        b.rig("zigzag_bigwheel", x, y, z)
    if RIGS.get("darchor"):
        x, y, z = RIGS["darchor"]
        b.rig("zigzag_lungta", x, y, z, h=20.0, seed=99, big=1)
    if RIGS.get("horns"):
        x, y, z = RIGS["horns"]
        b.rig("zigzag_horns", x, y, z, yaw=0.0)
    for k, ((x, y, z), n) in enumerate(RIGS["lamps"]):
        b.rig("zigzag_lamps", x, y, z, n=n, seed=k)
    for k, (x, y, z) in enumerate(RIGS.get("bells", [])):
        b.rig("zigzag_bell", x, y, z, seed=k)
    for k, (a, q) in enumerate(RIGS["pickers"]):
        b.rig("zigzag_pickers", a[0], a[1], a[2], q=list(q), n=3, seed=k)
    for k, (x, y, z) in enumerate(RIGS["monkeys"][:10]):
        b.rig("zigzag_langur", x, y, z, seed=k)
    for x, y, z in RIGS["chai"]:
        b.rig("zigzag_chai", x, y, z, yaw=math.pi)
    if RIGS.get("toytrain"):
        x, y, z, r = RIGS["toytrain"]
        b.rig("zigzag_toytrain", x, y, z, r=r)
    if len(RIGS.get("ropeway", [])) == 2:
        (ax, ay, az), (qx, qy, qz) = RIGS["ropeway"]
        b.rig("zigzag_ropeway", ax, ay, az, q=[qx, qy, qz], n=4)
    if RIGS.get("bridge"):
        fx, top, deck = RIGS["bridge"]
        for side in (-1.0, 1.0):
            for zs in (-1.0, 1.0):
                b.rig("zigzag_flags", fx + side * 3.2, top, zs * 96.0, q=[fx + side * 2.45, deck + 2.6, 0.0],
                      sag=-3.0, seed=40 + int(side + 2 * zs + 3))
        b.rig("zigzag_cable", fx, top, 0.0, half=96.0, sag=13.0, gap=3.2)
    if RIGS.get("crowd"):
        x, y, z = RIGS["crowd"]
        b.rig("zigzag_crowd", x, y, z, n=9)
    if RIGS.get("yeti"):
        x, y, z = RIGS["yeti"]
        b.rig("zigzag_yeti", x, y, z, yaw=-math.pi / 2.0)
    b.rig("zigzag_falls", GORGE_X + 4.2, SADDLE + 0.2, 0.0, h=SADDLE - 6.0, w=12.0)
    b.rig("zigzag_kites", -100.0, SADDLE, 0.0, n=5)
    b.rig("zigzag_kites", 40.0, SADDLE, 100.0, n=3, seed=3)
    b.rig("zigzag_griffons", 280.0, 60.0, 0.0, r=46.0, n=3)
    b.rig("zigzag_griffons", -300.0, 50.0, 0.0, r=60.0, n=2, seed=5)
    b.rig("zigzag_yaks", 196.0, land.height(196.0, -214.0), -214.0, w=40.0, d=20.0, n=4)
    for k, (x, z, qx, qz, y) in enumerate(((-480.0, 140.0, -480.0, -140.0, 10.0), (-200.0, 330.0, 300.0, 330.0, 6.0),
                                           (300.0, 340.0, -300.0, 320.0, 16.0))):
        b.rig("zigzag_clouds", x, y, z, q=[qx, y + 2.0, qz], s=1.0 + (k % 3) * 0.3, seed=k)
    if RIGS.get("swings"):
        x, y, z = RIGS["swings"]
        b.rig("zigzag_swings", x, y, z, n=3)
    if RIGS.get("cows"):
        x, y, z = RIGS["cows"]
        b.rig("zigzag_cows", x, y, z, w=56.0, d=16.0, n=2)
    for k, (a, q, role) in enumerate(FOLK):
        b.rig("zigzag_folk", a[0], a[1], a[2], q=list(q), role=role, seed=k)
