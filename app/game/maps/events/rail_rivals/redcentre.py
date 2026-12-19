"""Red Centre -- a railway across the outback at the end of a scorching
afternoon: red earth and spinifex, ghost gums and termite towers, the
white-capped breakaways in the east, the great rock on the northern
horizon going crimson as the sun goes down -- and the scrub tinder-dry,
with fire fronts running across the lines.

Layout (north is -z; both lines start at the west end and finish up on the
breakaways at the east end)::

    z -250  sand hills, desert oaks      the airstrip and the Flying Doctor       THE BREAKAWAYS
            TELEGRAPH STATION (lane a)  the Dig Tree     the pub, the store    ROCKHOLE (lane b end),
            the Springs       |MULGA|   (creek) road                    |SPIN-|  the lookout  |GRASS|
    z    0  termite towers    |fire |  floodways  |  COOLABAH SPRINGS -X- the roadhouse,  |IFEX |  |fire | dugouts
            the old FJ Holden |zone |            |  the billabong, the station, Big Galah     |zone | in the face
            COOLIBAH DOWNS (lane b)   the regatta     the houses, the church                OPAL HILL (lane a end)
    z +250  the homestead, windpump, stockyards                              mullock heaps, the headframe

The twist (``bushfire``): three fire zones -- bands of tinder-dry scrub
running north to south across both lines (the Mulga, the Spinifex, the
Breakaway grass).  Every minute or so one of them catches at one end and
the fire front runs the length of it; a cart short of a burning crossing
waits until the flames have passed, and anyone caught in them burns.  Each
company has a firebreak tank by its own line at every zone (hold E: the
hose drenches the crossing and it will not burn for half a minute), and
each zone has a drip torch at its north and south ends for lighting a
backburn ahead of the other company's cart.
"""
from __future__ import annotations

import math
import random

from ..kit import (WARM, WOOD, WOOD_DARK, ArenaArea, backdrop, building, flight, gable, ground, rect, sign_decal,
                   slab, threshold, wall_sign)
from . import common, rails
from .land import Land, densify, nearest_on, world_lane
from .newlines import (blocked_by, lay_piece, levers_at, off_lines, rim, scatter, smooth, start_yard,
                       terminus)
from .rails import fillet, mirror, storeyed, telegraph

HALF = (400.0, 250.0)
SKY = {"top": "#4a58a8", "horizon": "#ffa45a", "sun": [-0.74, 0.2, 0.36], "clouds": 0.3, "tint": "#ffd8b0"}
AMBIENT = "#b8907a"
GROUND = "#b4441e"
FOG = 900.0

# --------------------------------------------------------------- palette
EARTH = "#b4441e"
EARTH_DARK = "#9e3a1a"
OCHRE = "#c8642a"
SAND = "#d88a4a"
CREEK_SAND = "#e2b47a"
ROAD = "#8e3c1e"
GIBBER = "#7e3420"
SPINIFEX = "#c8b04a"
SPINIFEX_DARK = "#aa9a3c"
DRYGRASS = "#dcc274"
MULGA = "#7a8a5a"
SALTBUSH = "#a2a88e"
GHOST = "#f4f0e6"
GUM_LEAF = "#6a8c4a"
OAK = "#4a5a3a"
TIN = "#aab0b2"
TIN_DARK = "#80878a"
RUST = "#9a5232"
CREAM = "#efe2c4"
WHITE_CAP = "#f2eadc"
CAP_CREAM = "#ecd0a0"
CAP_OCHRE = "#d8964e"
TERMITE = "#b8582a"
STONE = "#c8a27a"
PUB_GREEN = "#3a6a4a"
HERITAGE_RED = "#8a2e24"
FIRE_RED = "#d8301e"
SKY_BLUE = "#4a8ac8"
INK = "#5a2414"

# ----------------------------------------------------------------- lanes
WAY = [(-372.0, -150.0), (-272.0, -150.0), (-162.0, -118.0), (-50.0, -34.0), (50.0, 34.0),
       (162.0, 118.0), (272.0, 150.0), (372.0, 150.0)]
TOWN = 6.0
MESA = 20.0
PROFILE_X = [(-400.0, 0.0), (-300.0, 0.0), (-262.0, 2.0), (-238.0, 4.5), (-222.0, 5.5), (-200.0, 5.5),
             (-178.0, 4.2), (-162.0, 3.5), (-146.0, 3.5), (-120.0, 4.2), (-90.0, 5.2), (-62.0, TOWN),
             (62.0, TOWN), (92.0, 7.4), (118.0, 8.8), (140.0, 9.2), (205.0, 10.4), (226.0, 11.4),
             (262.0, 16.0), (292.0, MESA), (400.0, MESA)]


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

# -------------------------------------------------------------- the fire zones
HALF_BAND = 10.0
ZONE_NAMES = ("the Mulga", "the Spinifex", "the Breakaway grass")


def _band_x(i: int, z: float) -> float:
    if i == 0:
        return -215.0 + 7.0 * math.sin(z / 57.0)
    if i == 1:
        return 125.0 + 6.0 * math.sin(z / 45.0 + 1.0)
    return 230.0 + 4.0 * math.sin(z / 50.0 + 2.0)


BANDS = [[(round(_band_x(i, z), 3), float(z)) for z in range(-246, 247, 6)] for i in range(3)]


def _in_band(x: float, z: float, pad: float = 0.0) -> int:
    """Which fire zone (x, z) is in, or -1."""
    for i in range(3):
        if abs(x - _band_x(i, z)) <= HALF_BAND + pad:
            return i
    return -1


def _crossing(path, i: int):
    """Where a lane crosses fire zone ``i``: (distance along it, x, z)."""
    cum = 0.0
    for (x0, z0), (x1, z1) in zip(path, path[1:]):
        seg = math.hypot(x1 - x0, z1 - z0)
        f0, f1 = x0 - _band_x(i, z0), x1 - _band_x(i, z1)
        if f0 <= 0.0 <= f1 and f1 > f0:
            k = -f0 / (f1 - f0)
            return cum + seg * k, x0 + (x1 - x0) * k, z0 + (z1 - z0) * k
        cum += seg
    raise ValueError("lane does not cross zone %d" % i)


CROSS = {lane: [_crossing(path, i) for i in range(3)] for lane, path in LANE_OF.items()}


def _tank_spot(lane: str, i: int):
    """The firebreak tank's hose reel: back along the line from the
    crossing (the side the cart comes from) and out to the line's outer
    side; the tank itself stands a little further out."""
    path = LANE_OF[lane]
    d, _x, _z = CROSS[lane][i]
    x, z, yaw = rails.at(path, d - HALF_BAND - 9.0)
    rx, rz = math.cos(yaw), -math.sin(yaw)
    out = 1.0 if (rz < 0) == (z < 0) else -1.0          # (away from the middle of the map)
    # the tank square to the world, on the axis nearest the way out
    if abs(rx) > abs(rz):
        ax, az = (1.0 if rx * out > 0 else -1.0), 0.0
    else:
        ax, az = 0.0, (1.0 if rz * out > 0 else -1.0)
    return (round(x + rx * out * 9.5, 2), round(z + rz * out * 9.5, 2), ax, az)


TANKS = {(lane, i): _tank_spot(lane, i) for lane in ("a", "b") for i in range(3)}
TORCHES = [(round(_band_x(i, zz), 2), zz) for i in range(3) for zz in (-204.0, 204.0)]

# ------------------------------------------------------------ the places
CREEK_W = 7.0


def _creek_x(z: float) -> float:
    return -155.0 + 8.0 * math.sin(z / 31.0) + 5.0 * math.sin(z / 12.0 + 1.0)


def _face(a, b) -> float:
    """The yaw that faces from (x, z) ``a`` toward (x, z) ``b``."""
    return math.atan2(b[0] - a[0], b[1] - a[1])


def _edge_x(z: float) -> float:
    """The foot of the breakaways' face (the mesa top starts 12 east)."""
    return 234.0 + 9.0 * math.sin(z / 37.0 + 0.6) + 4.0 * math.sin(z / 13.0)


ROAD_X = -115.0
PUB = rect(-24.0, 24.0, -100.0, -78.0)
STORE = rect(34.0, 62.0, -98.0, -78.0)
POLICE = rect(-98.0, -74.0, -112.0, -94.0)
STATION = rect(-22.0, 22.0, 78.0, 96.0)
TOWER = (40.0, 80.0)
CHURCH = rect(-64.0, -46.0, 86.0, 104.0)
ROADHOUSE = rect(58.0, 84.0, -13.0, 13.0)
GALAH = (100.0, 0.0)
BILLABONG = rect(-85.0, -65.0, -10.0, 10.0)
STRIP = rect(-100.0, 90.0, -214.0, -200.0)
HANGAR = rect(-64.0, -24.0, -246.0, -222.0)
TELEGRAPH = rect(-336.0, -248.0, -242.0, -188.0)
HOMESTEAD = rect(-336.0, -238.0, 190.0, 244.0)
LOOKOUT = rect(250.0, 266.0, -98.0, -78.0)
ROCKHOLE = rect(295.0, 315.0, -95.0, -75.0)
HEADFRAME = (304.0, 70.0)
DIGTREE = (-145.0, -196.0)
REGATTA = (-158.0, 171.0)
# the stretch of the creek the regatta runs: where the bed is wide enough for
# a crew to wheel its boat round at either end without touching the bank
REGATTA_RUN = (148.0, 194.0)
SHEDS = ((-372.0, -200.0), (-372.0, 200.0))
HOUSES = [(rect(-58.0, -40.0, 116.0, 132.0), "z-", "#e8dcc8", "#a8aeb0"),
          (rect(-26.0, -8.0, 118.0, 134.0), "z-", "#d8e4d8", RUST),
          (rect(8.0, 26.0, 116.0, 132.0), "z-", "#f0e2c0", "#4a7aa8"),
          (rect(40.0, 58.0, 118.0, 134.0), "z-", "#e8d0c0", "#a8aeb0"),
          (rect(-40.0, -22.0, 148.0, 164.0), "z+", "#e0e8f0", HERITAGE_RED),
          (rect(-4.0, 14.0, 150.0, 166.0), "z+", "#f2e8d0", "#a8aeb0"),
          (rect(30.0, 48.0, 148.0, 164.0), "z+", "#e8e0d0", "#3a7a5a")]
CAFE = rect(-52.0, -32.0, -98.0, -80.0)
POST = rect(66.0, 86.0, -96.0, -80.0)
SCHOOL = rect(-36.0, -8.0, -152.0, -134.0)
MAST = (14.0, -150.0)
HOUSES_N = [(rect(-74.0, -58.0, -178.0, -162.0), "z+", "#e8e0d0", RUST),
            (rect(30.0, 46.0, -180.0, -164.0), "z+", "#dce8e0", "#a8aeb0"),
            (rect(52.0, 68.0, -178.0, -162.0), "z+", "#f0e6cc", HERITAGE_RED)]
BBQ = (-62.0, 20.0)
DAM = rect(-290.0, -262.0, -50.0, -22.0)
RUIN = (-182.0, 66.0)
RELIC = rect(160.0, 222.0, -8.0, 8.0)
CLAYPAN = (186.0, 62.0)
CARAVANS = rect(146.0, 206.0, -80.0, -54.0)
OVAL = rect(-30.0, 50.0, 182.0, 230.0)
DANGER = ((18.0, -44.0, "x-"), (ROAD_X + 9.0, 26.0, "x-"), (-296.0, -124.0, "x-"), (-296.0, 124.0, "x-"))
DEPOTS = (("a", 0.40, 1.0, "COOLABAH NORTH", 1, HERITAGE_RED),
          ("a", 0.755, -1.0, "SPINIFEX SIDING", 2, PUB_GREEN),
          ("b", 0.40, -1.0, "COOLABAH SOUTH", 1, PUB_GREEN),
          ("b", 0.755, 1.0, "GIBBER SIDING", 2, HERITAGE_RED))
COAL = ((-252.0, -62.0), (-252.0, 62.0), (165.0, -40.0), (165.0, 40.0))
LEVER_SPOTS = {"a": ((0.30, 1.0), (0.62, -1.0)), "b": ((0.30, -1.0), (0.62, 1.0))}

KEEP: list = []
BASES: dict = {}
RIGS: dict = {}
LAND: dict = {}
PADS: dict = {}


def build(b: ArenaArea) -> None:
    rng = random.Random(0x5ED1)
    del KEEP[:]
    BASES.clear()
    RIGS.clear()
    PADS.clear()
    for key in ("smoke", "lights", "flags", "windpumps", "folk", "wires", "blowers", "budgies", "danger",
                "heaps", "lines", "crossings"):
        RIGS[key] = []
    land = _land()
    LAND["land"] = land
    # the fire zones: each band's middle line at the height of the ground
    zones = [{"path": [b.at(x, land.height(x, z), z) for x, z in band], "half": HALF_BAND, "name": ZONE_NAMES[i]}
             for i, band in enumerate(BANDS)]
    b.extra.update({
        "accent": "#ff8a3a", "twist": "bushfire",
        "lanes": {"a": world_lane(b, LANE_A, YS), "b": world_lane(b, LANE_B, YS)},
        "names": {"a": "the Ghan line", "b": "the Overland line"},
        "bushfire": {"zones": zones, "wind": [0.62, 0.42]},
    })
    ground(b, EARTH, soil="#6a3020", holes=[])
    land.build(b, EARTH)
    _tracks(b, land)
    start_yard(b, "a", LANE_A, 1.0, "TELEGRAPH STATION", HERITAGE_RED, KEEP, sign_bg=CREAM, sign_fg=INK)
    start_yard(b, "b", LANE_B, -1.0, "COOLIBAH DOWNS", PUB_GREEN, KEEP, sign_bg=CREAM, sign_fg=INK)
    terminus(b, "a", LANE_A, -1.0, "OPAL HILL", HERITAGE_RED, KEEP, base=MESA, sign_bg=CREAM, sign_fg=INK,
             house=_terminus_house)
    terminus(b, "b", LANE_B, 1.0, "ROCKHOLE", PUB_GREEN, KEEP, base=MESA, sign_bg=CREAM, sign_fg=INK,
             house=_terminus_house)
    common.place_depots(b, DEPOTS, LANE_OF, BASES, KEEP)
    levers_at(b, land, LANE_OF, LEVER_SPOTS, KEEP)
    common.place_coal(b, COAL, BASES, rng, KEEP)
    _firebreaks(b, land)
    _telegraph_station(b, rng, land)
    _homestead(b, rng, land)
    _pub(b, land)
    _store(b, land)
    _police(b, land)
    _station(b, rng, land)
    _church(b, land)
    _roadhouse(b, rng, land)
    _billabong(b, rng, land)
    _houses(b, rng, land)
    _airstrip(b, rng, land)
    _road(b, land)
    _danger_signs(b, land)
    _creek(b, rng, land)
    _main_street(b, land)
    _school(b, rng, land)
    _bbq(b, land)
    _dam(b, rng, land)
    _ruin(b, rng, land)
    _relic(b, rng, land)
    _caravan_park(b, rng, land)
    _oval(b, rng, land)
    _opal_hill(b, rng, land)
    _rockhole(b, rng, land)
    _yard_props(b, rng, land)
    _breakaways(b, rng, land)
    _scatter(b, rng, land)
    telegraph(b, LANE_A, -1.0, ground=land.height, skip=_blocked)
    telegraph(b, LANE_B, 1.0, ground=land.height, skip=_blocked)
    _edge(b, rng)
    _rigs(b, land)
    for x, z, name in ((-350, -150, "the Telegraph Station yard"), (-350, 150, "the Coolibah Downs yard"),
                       (-290, -214, "the Telegraph Station"), (-290, 214, "the homestead"),
                       (-215, -90, "the Mulga"), (-215, 90, "the Mulga"), (125, -50, "the Spinifex"),
                       (125, 50, "the Spinifex"), (228, -110, "the Breakaway grass"), (228, 110, "the Breakaway grass"),
                       (_creek_x(-112.0), -112, "the floodway"), (_creek_x(112.0), 112, "the floodway"),
                       (DIGTREE[0], DIGTREE[1], "the Dig Tree"), (REGATTA[0], REGATTA[1], "the regatta"),
                       (ROAD_X, -82, "the level crossing"), (ROAD_X, 82, "the level crossing"),
                       (0, 0, "the junction"), (0, -89, "the Coolabah Hotel"), (48, -88, "the store"),
                       (0, 87, "Coolabah Springs station"), (71, 0, "the roadhouse"), (GALAH[0], GALAH[1], "the Big Galah"),
                       (-75, 0, "the billabong"), (-5, -207, "the airstrip"),
                       (-44, -234, "the Flying Doctor's hangar"), (258, -88, "the lookout"),
                       (305, -85, "the rockhole"), (HEADFRAME[0], HEADFRAME[1], "the headframe"),
                       (246, 70, "the dugouts"), (330, 0, "the opal fields"), (330, -150, "Rockhole station"),
                       (330, 150, "Opal Hill station"), (-280, 0, "the termite towers")):
        b.landmark(float(x), float(z), name)
    b.camera(-150.0, 40.0, -30.0, -215.0, 8.0, -120.0)
    b.camera(-60.0, 34.0, 60.0, 10.0, 8.0, 0.0)
    b.camera(170.0, 44.0, 20.0, 260.0, 18.0, 120.0)
    b.camera(60.0, 36.0, -150.0, 0.0, 8.0, -80.0)


def _keep(area) -> None:
    KEEP.append(area)


def _blocked(x: float, z: float) -> bool:
    return blocked_by(KEEP, x, z) or abs(x - ROAD_X) < 7.0 or abs(x - _creek_x(z)) < CREEK_W + 2.0


# ==================================================================== land
def _height(x: float, z: float) -> float:
    az = abs(z)
    h = _profile(min(x, 226.0)) + 1.0
    # low sandhills rolling across the plain
    h += 2.0 * math.sin(x / 37.0 + z / 61.0 + 0.4) + 1.5 * math.sin(z / 27.0 - x / 49.0 + 1.3)
    # long red sandhills out on the open plain, gentler near the town
    out = smooth((abs(x) - 50.0) / 70.0) * 0.5 + smooth((az - 70.0) / 60.0) * 0.5
    h += out * (3.2 * math.sin(x / 53.0 - z / 83.0 + 2.0) * math.cos(z / 47.0 + x / 131.0) +
                1.8 * math.sin(z / 29.0 + x / 71.0))
    # higher red sand hills toward the north and south edges
    h += 10.0 * smooth((az - 170.0) / 75.0) * (0.75 + 0.25 * math.sin(x / 33.0))
    # the dry creek
    dc = abs(x - _creek_x(z))
    if dc < CREEK_W + 8.0:
        k = smooth((dc - CREEK_W) / 8.0)
        h = 1.0 + (h - 1.0) * k
    # the breakaways: a steep face up to the mesa
    e = _edge_x(z)
    if x > e:
        k = smooth((x - e) / 7.0)
        top = MESA + 0.8 * math.sin(x / 17.0 + z / 23.0) + 0.5 * math.cos(z / 9.0 + x / 31.0)
        h = h * (1.0 - k) + top * k
    return max(0.5, h)


def _pad(key: str, area, y, blend: float, land: Land) -> float:
    """A level pad under something built; its height (given, or the
    ground's at its middle) is remembered under ``key``."""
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
    land.flatten(rect(-400.0, -310.0, -182.0, -132.0), 0.0, 10.0)        # the yards
    land.flatten(rect(-400.0, -310.0, 132.0, 182.0), 0.0, 10.0)
    _pad("telegraph", TELEGRAPH, None, 10.0, land)
    _pad("homestead", HOMESTEAD, None, 10.0, land)
    for k, (x, z) in enumerate(SHEDS):
        _pad("shed%d" % k, rect(x - 18.0, x + 18.0, z - 11.0, z + 11.0), None, 8.0, land)
    for key, area in (("pub", rect(-30.0, 30.0, -105.0, -63.0)), ("store", rect(30.0, 66.0, -102.0, -70.0)),
                      ("station", rect(-28.0, 28.0, 70.0, 102.0)),
                      ("tower", rect(TOWER[0] - 9.0, TOWER[0] + 9.0, TOWER[1] - 9.0, TOWER[1] + 26.0)),
                      ("church", rect(CHURCH[0] - 4.0, CHURCH[1] + 4.0, CHURCH[2] - 6.0, CHURCH[3] + 4.0)),
                      ("roadhouse", rect(30.0, 90.0, -28.0, 18.0)),
                      ("galah", rect(GALAH[0] - 7.0, GALAH[0] + 7.0, GALAH[1] - 7.0, GALAH[1] + 7.0))):
        _pad(key, area, TOWN, 8.0, land)
    for key, area in (("cafe", rect(CAFE[0] - 3.0, CAFE[1] + 3.0, CAFE[2] - 3.0, CAFE[3] + 6.0)),
                      ("post", rect(POST[0] - 4.0, POST[1] + 4.0, POST[2] - 4.0, POST[3] + 6.0)),
                      ("bbq", rect(BBQ[0] - 7.0, BBQ[0] + 7.0, BBQ[1] - 6.0, BBQ[1] + 6.0))):
        _pad(key, area, TOWN, 8.0, land)
    _pad("school", rect(SCHOOL[0] - 4.0, SCHOOL[1] + 4.0, SCHOOL[2] - 4.0, SCHOOL[3] + 8.0), None, 8.0, land)
    _pad("mast", rect(MAST[0] - 9.0, MAST[0] + 9.0, MAST[1] - 9.0, MAST[1] + 9.0), PADS["school"], 6.0, land)
    for k, (area, *_rest) in enumerate(HOUSES_N):
        _pad("hn%d" % k, rect(area[0] - 3.0, area[1] + 3.0, area[2] - 5.0, area[3] + 5.0), None, 6.0, land)
    _pad("dam", rect(DAM[0] - 4.0, DAM[1] + 12.0, DAM[2] - 4.0, DAM[3] + 4.0), None, 8.0, land)
    _pad("ruin", rect(RUIN[0] - 8.0, RUIN[0] + 8.0, RUIN[1] - 7.0, RUIN[1] + 7.0), None, 6.0, land)
    _pad("relic", RELIC, None, 6.0, land)
    _pad("claypan", rect(CLAYPAN[0] - 24.0, CLAYPAN[0] + 24.0, CLAYPAN[1] - 10.0, CLAYPAN[1] + 10.0), None, 10.0, land)
    _pad("caravans", CARAVANS, None, 8.0, land)
    _pad("oval", OVAL, None, 10.0, land)
    _pad("police", rect(POLICE[0] - 4.0, POLICE[1] + 4.0, POLICE[2] - 4.0, POLICE[3] + 7.0), None, 8.0, land)
    x0, x1, z0, z1 = BILLABONG
    land.flatten(rect(x0 - 6.0, x1 + 6.0, z0 - 6.0, z1 + 6.0), TOWN, 6.0)
    land.flatten(rect(x0 + 0.1, x1 - 0.1, z0 + 0.1, z1 - 0.1), TOWN - 2.5, 0.0)
    PADS["billabong"] = TOWN - 2.5
    _pad("strip", STRIP, None, 10.0, land)
    _pad("hangar", rect(HANGAR[0] - 3.0, HANGAR[1] + 6.0, HANGAR[2] - 2.0, HANGAR[3] + 8.0), PADS["strip"], 8.0, land)
    for k, (area, *_rest) in enumerate(HOUSES):
        _pad("house%d" % k, rect(area[0] - 3.0, area[1] + 3.0, area[2] - 5.0, area[3] + 5.0), None, 6.0, land)
    _pad("lookout", rect(LOOKOUT[0] - 2.0, LOOKOUT[1] + 8.0, LOOKOUT[2] - 2.0, LOOKOUT[3] + 2.0), MESA, 6.0, land)
    x0, x1, z0, z1 = ROCKHOLE
    land.flatten(rect(x0 - 6.0, x1 + 8.0, z0 - 6.0, z1 + 6.0), MESA, 6.0)
    land.flatten(rect(x0 + 0.1, x1 - 0.1, z0 + 0.1, z1 - 0.1), MESA - 2.5, 0.0)
    PADS["rockhole"] = MESA - 2.5
    _pad("headframe", rect(HEADFRAME[0] - 20.0, HEADFRAME[0] + 12.0, HEADFRAME[1] - 7.0, HEADFRAME[1] + 7.0),
         MESA, 6.0, land)
    for k, (x, z) in enumerate(TORCHES):
        _pad("torch%d" % k, rect(x - 4.0, x + 4.0, z - 4.0, z + 4.0), None, 4.0, land)
    for (lane, i), (x, z, ax, az) in TANKS.items():
        cx, cz = x + ax * 3.0, z + az * 3.0
        _pad("tank%s%d" % (lane, i), rect(cx - 6.5, cx + 6.5, cz - 6.5, cz + 6.5), None, 5.0, land)
    for k, (x, z, _f) in enumerate(DANGER):
        _pad("danger%d" % k, rect(x - 3.0, x + 3.0, z - 4.0, z + 4.0), None, 4.0, land)
    common.plan_depots(land, DEPOTS, LANE_OF, YS, BASES)
    common.plan_coal(land, COAL, BASES)
    for path in LANES:
        land.pin_path(path, YS, half=7.0, blend=10.0)
    # the straights into the termini run level on the mesa top, and the
    # stations stand on it beside them
    for sz in (1.0, -1.0):
        land.flatten(rect(296.0, 390.0, sz * 150.0 - 7.0, sz * 150.0 + 7.0), MESA)
        land.flatten(rect(300.0, 392.0, min(sz * 157.0, sz * 196.0), max(sz * 157.0, sz * 196.0)), MESA, 8.0)

    def paint(x: float, z: float, h: float):
        if _in_band(x, z) >= 0:
            return SPINIFEX
        if abs(x - _creek_x(z)) < CREEK_W + 1.0 and h < 3.2:
            return CREEK_SAND
        if abs(x - ROAD_X) < 5.0:
            return ROAD
        if (x - CLAYPAN[0]) ** 2 / 26.0 ** 2 + (z - CLAYPAN[1]) ** 2 / 11.0 ** 2 < 1.0:
            return "#e8dcc4"
        if x > _edge_x(z) - 2.0:
            if h >= MESA - 1.0:
                return "#e0a46a" if math.sin(x / 19.0 + math.sin(z / 23.0) * 2.0) * math.sin(z / 17.0) < 0.35 else "#eac08a"
            if h >= MESA - 3.5:
                return WHITE_CAP
            if h >= 14.0:
                return CAP_OCHRE
            return OCHRE
        if abs(z) > 205.0 and h > 9.0:
            return SAND
        if math.sin(x / 21.0 + math.sin(z / 27.0) * 1.6) * math.sin(z / 19.0 + math.sin(x / 33.0) * 1.6) > 0.62:
            return GIBBER
        return None

    land.colour(paint)
    return land


# =================================================================== tracks
def _tracks(b: ArenaArea, land: Land) -> None:
    """Both lines on red gravel; where they cross the dry creek the
    embankment has concrete culverts under it (a floodway)."""
    for lane, path in (("a", LANE_A), ("b", LANE_B)):
        lay_piece(b, path, YS, rise=0.0 if lane == "a" else 0.006, ballast="#8a4a32")
    for path in LANES:
        _off, xc, zc = min((abs(x - _creek_x(z)), x, z) for x, z in path)
        y = land.height(xc, zc + 9.8 if zc < 0 else zc - 9.8)
        for side in (-1.0, 1.0):
            for k in (-1.0, 1.0):
                b.cyl([xc + k * 1.8, 1.9, zc + side * 9.6], [2.6, 3.2, 2.6], "#b8b2a6", r=[math.pi / 2.0, 0.0, 0.0])
                b.cyl([xc + k * 1.8, 1.9, zc + side * 9.62], [1.8, 3.24, 1.8], "#3a3430", r=[math.pi / 2.0, 0.0, 0.0],
                      collide=False)
        _keep(rect(xc - 9.0, xc + 9.0, zc - 14.0, zc + 14.0))
        del y


# ================================================================ firebreaks
def _firebreaks(b: ArenaArea, land: Land) -> None:
    """At every zone, by each line: a corrugated-iron tank on a timber
    stand, the standpipe and its hose reel (where you hold E), a
    FIREBREAK board; and at both ends of every zone a drip torch hanging
    from a post (the client lights it)."""
    for (lane, i), (x, z, ax, az) in TANKS.items():
        y = PADS["tank%s%d" % (lane, i)]
        tx, tz = x + ax * 5.5, z + az * 5.5
        for dx in (-2.4, 2.4):
            for dz in (-2.4, 2.4):
                b.box([tx + dx, y + 2.3, tz + dz], [0.7, 4.6, 0.7], WOOD_DARK)
        slab(b, rect(tx - 3.2, tx + 3.2, tz - 3.2, tz + 3.2), y + 5.2, 0.6, WOOD)
        b.cyl([tx, y + 8.2, tz], [6.0, 6.0, 6.0], TIN)
        for k in range(3):
            b.cyl([tx, y + 6.2 + k * 2.0, tz], [6.2, 0.3, 6.2], TIN_DARK)
        b.cone([tx, y + 11.8, tz], [6.4, 1.2, 6.4], TIN_DARK, collide=False)
        facing = _facing(-ax, -az)
        wall_sign(b, tx - ax * 3.46, y + 8.6, tz - az * 3.46, 4.4, 1.3,
                  sign_decal("FIREBREAK", FIRE_RED, "#ffffff", 4.4 / 1.3), facing, FIRE_RED)
        # the standpipe from the tank and the hose reel on it
        rx, rz = x + ax * 1.8, z + az * 1.8
        b.box([rx, y + 1.5, rz], [0.6, 3.0, 0.6], "#c8302a", material="metal")
        b.cyl([rx, y + 2.2, rz], [2.4, 0.9, 2.4], "#d84a2a", r=[0.0, 0.0, math.pi / 2.0] if az else
              [math.pi / 2.0, 0.0, 0.0], collide=False)
        b.box([(rx + tx) / 2.0, y + 0.2, (rz + tz) / 2.0], [0.4 + abs(ax) * 3.0, 0.4, 0.4 + abs(az) * 3.0], "#4a4a4a")
        b.mark("tank", x, y + 0.5, z, zone=i, lane=lane)
        _keep(rect(min(x, tx) - 4.5, max(x, tx) + 4.5, min(z, tz) - 4.5, max(z, tz) + 4.5))
    for k, (x, z) in enumerate(TORCHES):
        y = PADS["torch%d" % k]
        sz = 1.0 if z < 0 else -1.0                  # (facing back into the area)
        px = x + 1.8
        b.box([px, y + 0.2, z], [1.6, 0.4, 1.6], "#6a5a4a")
        b.box([px, y + 3.0, z], [0.6, 5.2, 0.6], WOOD_DARK)
        b.box([px - 0.9, y + 5.4, z], [1.8, 0.4, 0.4], WOOD_DARK)
        wall_sign(b, px, y + 3.0, z + sz * 0.66, 2.8, 1.0, sign_decal("DRIP TORCH", "#f2c42a", "#2a1a0e", 2.8),
                  "z+" if sz > 0 else "z-", "#f2c42a")
        b.mark("torch", x, y + 0.5, z, zone=k // 2)
        _keep(rect(x - 4.0, x + 4.0, z - 4.0, z + 4.0))


def _facing(ox: float, oz: float) -> str:
    if abs(ox) >= abs(oz):
        return "x+" if ox > 0 else "x-"
    return "z+" if oz > 0 else "z-"


def _danger_signs(b: ArenaArea, land: Land) -> None:
    """FIRE DANGER RATING boards on two posts: the coloured arc and its
    needle are the client's (the needle swings round when a zone burns)."""
    for k, (x, z, facing) in enumerate(DANGER):
        y = PADS["danger%d" % k]
        along_z = facing in ("x-", "x+")
        out = -1.0 if facing.endswith("-") else 1.0
        for d in (-2.6, 2.6):
            px, pz = (x, z + d) if along_z else (x + d, z)
            b.box([px, y + 3.0, pz], [0.5, 6.0, 0.5], WOOD_DARK)
        bx, bz = (x + out * 0.5, z) if along_z else (x, z + out * 0.5)
        b.box([bx, y + 6.6, bz], [0.4, 4.4, 7.0] if along_z else [7.0, 4.4, 0.4], "#f2f2ee")
        hx, hz = (x + out * 0.71, z) if along_z else (x, z + out * 0.71)
        b.box([hx, y + 8.2, hz], [0.04, 0.9, 6.4] if along_z else [6.4, 0.9, 0.04], "#2a2a2a", collide=False,
              decal=sign_decal("FIRE DANGER TODAY", "#2a2a2a", "#ffffff", 7.0))
        RIGS["danger"].append((hx + (out * 0.05 if along_z else 0.0), y + 5.0, hz + (0.0 if along_z else out * 0.05),
                               -1, {"x-": -math.pi / 2.0, "x+": math.pi / 2.0, "z-": math.pi, "z+": 0.0}[facing]))
        _keep(rect(x - 3.0, x + 3.0, z - 4.0, z + 4.0))


# ================================================================ buildings
def _tin_house(b: ArenaArea, area, base: float, h: float, colour: str, roof: str, facing: str,
               door_w: float = 4.0, sign: str = "", sign_bg: str = CREAM, sign_fg: str = INK,
               verandah: float = 4.0, post: str = WOOD_DARK, roof_tiers: int = 3, back: str = "") -> None:
    """An outback building: weatherboard or stone walls, a door and windows
    on its front, a stepped corrugated-iron roof, a verandah on posts
    across the front (its bull-nose lip), a board over the verandah."""
    x0, x1, z0, z1 = area
    along_x = facing in ("z-", "z+")
    lo, hi = (x0, x1) if along_x else (z0, z1)
    mid = (lo + hi) / 2.0
    wins = [(lo + 2.0, mid - door_w / 2.0 - 1.4, base + 2.4, base + 5.4),
            (mid + door_w / 2.0 + 1.4, hi - 2.0, base + 2.4, base + 5.4)]
    opposite = {"z+": "z-", "z-": "z+", "x+": "x-", "x-": "x+"}[facing]
    windows = {facing: [w for w in wins if w[1] - w[0] > 1.6]}
    if back:
        windows[opposite] = [(lo + 2.0, mid - 1.6, base + 2.4, base + 5.4), (mid + 1.6, hi - 2.0, base + 2.4, base + 5.4)]
    building(b, area, base, h, colour, roof_colour=roof, floor_colour="#8a6a4a",
             doors={facing: [(mid - door_w / 2.0, mid + door_w / 2.0, base + 6.0)]},
             windows=windows, glass=True, lights=WARM)
    threshold(b, area, facing, (mid - door_w / 2.0, mid + door_w / 2.0), y0=base)
    gable(b, area, base + h + 1.2, roof, "x" if along_x else "z", roof_tiers, 1.0, 0.8)
    out = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}[facing]
    face = {"z+": z1, "z-": z0, "x+": x1, "x-": x0}[facing]
    if verandah > 0:
        vy = base + 6.4
        n = max(2, int((hi - lo) // 7.0) + 1)
        for k in range(n):
            u = lo + 0.5 + k * (hi - lo - 1.0) / (n - 1)
            px, pz = (u, face + out[1] * (verandah - 0.4)) if along_x else (face + out[0] * (verandah - 0.4), u)
            b.box([px, base + 3.2, pz], [0.5, 6.4, 0.5], post)
        if along_x:
            b.box([mid, vy + 0.3, face + out[1] * verandah / 2.0], [hi - lo + 0.6, 0.6, verandah], roof)
            b.box([mid, vy + 0.75, face + out[1] * verandah * 0.3], [hi - lo + 0.6, 0.3, verandah * 0.6], roof,
                  collide=False)
        else:
            b.box([face + out[0] * verandah / 2.0, vy + 0.3, mid], [verandah, 0.6, hi - lo + 0.6], roof)
            b.box([face + out[0] * verandah * 0.3, vy + 0.75, mid], [verandah * 0.6, 0.3, hi - lo + 0.6], roof,
                  collide=False)
    if back:
        bface = {"z+": z0, "z-": z1, "x+": x0, "x-": x1}[facing]
        w = min(hi - lo - 2.0, max(6.0, len(back) * 1.0))
        if along_x:
            wall_sign(b, mid, base + h - 0.85, bface - out[1] * 0.36, w, 1.2, sign_decal(back, sign_bg, sign_fg, w / 1.2),
                      opposite, sign_bg)
        else:
            wall_sign(b, bface - out[0] * 0.36, base + h - 0.85, mid, w, 1.2, sign_decal(back, sign_bg, sign_fg, w / 1.2),
                      opposite, sign_bg)
    if sign:
        w = min(hi - lo - 2.0, max(6.0, len(sign) * 1.0))
        sy = base + h - 0.85
        if along_x:
            wall_sign(b, mid, sy, face + out[1] * 0.36, w, 1.2, sign_decal(sign, sign_bg, sign_fg, w / 1.2),
                      facing, sign_bg)
        else:
            wall_sign(b, face + out[0] * 0.36, sy, mid, w, 1.2, sign_decal(sign, sign_bg, sign_fg, w / 1.2),
                      facing, sign_bg)
    _keep(rect(x0 - 3.0 - max(0.0, -out[0]) * verandah, x1 + 3.0 + max(0.0, out[0]) * verandah,
               z0 - 3.0 - max(0.0, -out[1]) * verandah, z1 + 3.0 + max(0.0, out[1]) * verandah))


def _water_tank(b: ArenaArea, x: float, z: float, y: float, r: float = 3.0, h: float = 5.0,
                stand: float = 0.0, colour: str = TIN) -> None:
    """A corrugated rainwater tank (on a stand, if ``stand``)."""
    if stand > 0:
        for dx in (-r * 0.7, r * 0.7):
            for dz in (-r * 0.7, r * 0.7):
                b.box([x + dx, y + stand / 2.0, z + dz], [0.6, stand, 0.6], WOOD_DARK)
        slab(b, rect(x - r - 0.2, x + r + 0.2, z - r - 0.2, z + r + 0.2), y + stand + 0.5, 0.5, WOOD)
        y += stand + 0.5
    b.cyl([x, y + h / 2.0, z], [r * 2.0, h, r * 2.0], colour)
    for k in range(int(h // 1.6)):
        b.cyl([x, y + 0.8 + k * 1.6, z], [r * 2.0 + 0.2, 0.22, r * 2.0 + 0.2], TIN_DARK)
    b.cone([x, y + h + 0.5, z], [r * 2.1, 1.0, r * 2.1], TIN_DARK, collide=False)


def _windpump(b: ArenaArea, x: float, z: float, y: float, h: float = 15.0) -> None:
    """A windpump's lattice tower on its concrete footing (the wheel and
    its tail are the rig at the top)."""
    b.box([x, y + 0.2, z], [5.0, 0.4, 5.0], "#8a8a86")
    for dx in (-1.4, 1.4):
        for dz in (-1.4, 1.4):
            b.box([x + dx, y + 0.4 + h / 2.0, z + dz], [0.4, h, 0.4], "#6a6a64", material="metal")
    for k in range(4):
        b.box([x, y + 3.0 + k * 3.6, z], [3.4, 0.3, 3.4], "#6a6a64", material="metal")
    b.box([x, y + 0.4 + h + 0.4, z], [2.4, 0.8, 2.4], "#5a5a54", material="metal")
    RIGS["windpumps"].append((x, y + 0.4 + h + 1.4, z))
    _keep(rect(x - 3.0, x + 3.0, z - 3.0, z + 3.0))


def _fence(b: ArenaArea, x0: float, z0: float, x1: float, z1: float, y: float, colour: str = "#8a7a62") -> None:
    """A post-and-rail stockyard fence, square to the world, solid."""
    run = math.hypot(x1 - x0, z1 - z0)
    n = max(1, int(run // 5.0))
    for k in range(n + 1):
        f = k / float(n)
        b.box([x0 + (x1 - x0) * f, y + 1.6, z0 + (z1 - z0) * f], [0.6, 3.2, 0.6], "#5a4a3a")
    for ry in (1.2, 2.6):
        if abs(x1 - x0) > abs(z1 - z0):
            b.box([(x0 + x1) / 2.0, y + ry, z0], [run, 0.3, 0.3], colour)
        else:
            b.box([x0, y + ry, (z0 + z1) / 2.0], [0.3, 0.3, run], colour)


def _ghost_gum(b: ArenaArea, x: float, z: float, y: float, s: float = 1.0, rng=None) -> None:
    """A ghost gum: a chalk-white trunk forking into white limbs, tufts of
    blue-green leaves at their tips."""
    rng = rng or random.Random(int(x * 13 + z * 7))
    h = 9.0 * s
    b.cyl([x, y + h / 2.0, z], [1.3 * s, h, 1.3 * s], GHOST)
    for k in range(3):
        a = k * 2.1 + rng.uniform(-0.4, 0.4)
        lean = 0.55 + rng.uniform(-0.1, 0.15)
        ln = 6.0 * s
        sx, sz = math.sin(a), math.cos(a)
        b.cyl([x + sx * math.sin(lean) * ln / 2.0, y + h - 0.6 + math.cos(lean) * ln / 2.0,
               z + sz * math.sin(lean) * ln / 2.0], [0.7 * s, ln, 0.7 * s], GHOST,
              r=[lean * sz, 0.0, -lean * sx], collide=False)
        tx, tz = x + sx * math.sin(lean) * ln, z + sz * math.sin(lean) * ln
        ty = y + h - 0.6 + math.cos(lean) * ln
        b.sphere([tx, ty + 0.6, tz], [5.2 * s, 2.6 * s, 5.2 * s], GUM_LEAF if k != 1 else "#7a9a5a",
                 collide=False, r=[0.0, a, 0.0])
    b.sphere([x, y + h + 3.4 * s, z], [5.0 * s, 2.8 * s, 5.0 * s], "#5e8044", collide=False, r=[0.0, 0.4, 0.0])


def _mulga(b: ArenaArea, x: float, z: float, y: float, s: float = 1.0) -> None:
    b.cyl([x, y + 1.6 * s, z], [0.6 * s, 3.2 * s, 0.6 * s], "#5a4232")
    b.sphere([x, y + 4.0 * s, z], [5.0 * s, 3.4 * s, 5.0 * s], MULGA, collide=False)
    b.sphere([x + 1.2 * s, y + 5.0 * s, z - 0.8 * s], [3.2 * s, 2.4 * s, 3.2 * s], "#8a9a6a", collide=False)


def _oak(b: ArenaArea, x: float, z: float, y: float, s: float = 1.0) -> None:
    """A desert oak: dark, tall and drooping."""
    b.cyl([x, y + 3.0 * s, z], [0.8 * s, 6.0 * s, 0.8 * s], "#4a3426")
    b.sphere([x, y + 8.4 * s, z], [4.6 * s, 7.0 * s, 4.6 * s], "#6e7a5a", collide=False)
    b.sphere([x + 0.8 * s, y + 11.6 * s, z - 0.4 * s], [3.0 * s, 4.0 * s, 3.0 * s], "#7e8a68", collide=False)
    b.sphere([x - 1.2 * s, y + 6.6 * s, z + 0.8 * s], [3.0 * s, 3.4 * s, 3.0 * s], "#62704e", collide=False)


def _spinifex(b: ArenaArea, x: float, z: float, y: float, s: float = 1.0, dry: bool = False) -> None:
    b.sphere([x, y + 0.35 * s, z], [3.2 * s, 1.6 * s, 3.2 * s], DRYGRASS if dry else "#b8a84a", collide=False)


def _termites(b: ArenaArea, x: float, z: float, y: float, s: float = 1.0) -> None:
    """A cathedral termite mound: a lumpy red tower, solid at its core."""
    h = 7.0 * s
    b.box([x, y + h * 0.22, z], [1.4 * s, h * 0.44, 1.4 * s], TERMITE)
    b.cone([x, y + h / 2.0, z], [4.4 * s, h, 4.4 * s], TERMITE, collide=False)
    b.cone([x + 0.9 * s, y + h * 0.35, z - 0.6 * s], [2.6 * s, h * 0.7, 2.6 * s], "#a84e24", collide=False)


def _rock(b: ArenaArea, x: float, z: float, y: float, w: float, h: float, d: float, colour: str = GIBBER) -> None:
    b.box([x, y + h / 2.0 - 0.3, z], [w, h + 0.6, d], colour, studs=True)


def _ute(b: ArenaArea, x: float, y: float, z: float, colour: str) -> None:
    """A farm ute heading +x: cab, tray, bull bar."""
    b.box([x, y + 1.5, z], [9.0, 1.6, 3.8], colour)
    b.box([x + 1.4, y + 3.1, z], [3.4, 1.6, 3.6], colour)
    b.box([x + 3.13, y + 3.1, z], [0.06, 1.2, 3.0], "#2a3a48", collide=False)
    b.box([x + 4.75, y + 1.4, z], [0.5, 1.6, 4.0], "#c8c8c8", material="metal")
    for wz in (-1.7, 1.7):
        b.box([x - 2.4, y + 2.6, z + wz], [3.6, 0.6, 0.3], colour)
        for wx in (x - 2.8, x + 2.6):
            b.cyl([wx, y + 0.7, z + wz * 1.05], [1.4, 0.5, 1.4], "#2a2a2a", r=[math.pi / 2.0, 0.0, 0.0],
                  collide=False)
    _keep(rect(x - 6.0, x + 6.0, z - 4.0, z + 4.0))


def _terminus_house(b: ArenaArea, area, sz: float, roof: str) -> None:
    """A stone station house with a deep tin verandah."""
    _tin_house(b, area, MESA, 9.0, STONE, roof, "z-" if sz > 0 else "z+", door_w=5.0, verandah=4.0)


# ------------------------------------------------------- Telegraph Station
def _telegraph_station(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The old Overland Telegraph repeater station: three stone buildings
    round a yard (the telegraph office, the stationmaster's residence, the
    blacksmith's shop), its stone well, the line marching off north, and
    the Springs beside it -- a waterhole under ghost gums."""
    y = PADS["telegraph"]
    _tin_house(b, rect(-330.0, -300.0, -236.0, -220.0), y, 9.0, STONE, HERITAGE_RED, "z+",
               sign="TELEGRAPH OFFICE", verandah=4.0)
    _tin_house(b, rect(-292.0, -262.0, -236.0, -220.0), y, 9.0, STONE, TIN, "z+", sign="STATIONMASTER",
               verandah=4.0)
    _tin_house(b, rect(-330.0, -312.0, -212.0, -196.0), y, 9.0, "#b8946a", RUST, "x+", sign="SMITHY", verandah=3.0)
    RIGS["sounder"] = (-315.0, y + 3.2, -228.0)
    # the stone well in the yard and its windlass
    b.cyl([-282.0, y + 0.9, -204.0], [4.4, 1.8, 4.4], STONE)
    b.cyl([-282.0, y + 1.82, -204.0], [3.0, 0.04, 3.0], "#3a5a6a", collide=False)
    for dx in (-2.0, 2.0):
        b.box([-282.0 + dx, y + 3.2, -204.0], [0.4, 2.8, 0.4], WOOD_DARK)
    b.cyl([-282.0, y + 4.4, -204.0], [0.6, 4.2, 0.6], WOOD, r=[0.0, 0.0, math.pi / 2.0], collide=False)
    _keep(rect(-286.0, -278.0, -208.0, -200.0))
    # the line north: poles with their insulators, the wire from the office
    last = (-315.0, y + 11.2, -224.0)
    b.box([-315.0, y + 10.6, -224.0], [0.4, 1.6, 0.4], "#5a4a3a")
    for px, pz in ((-286.0, -244.0), (-258.0, -246.0), (-230.0, -247.5)):
        py = land.height(px, pz)
        b.cyl([px, py + 6.0, pz], [0.7, 12.0, 0.7], "#5a4a3a")
        b.box([px, py + 11.4, pz], [3.0, 0.3, 0.3], "#5a4a3a", collide=False)
        for dx in (-1.2, 1.2):
            b.cyl([px + dx, py + 11.8, pz], [0.3, 0.5, 0.3], "#f2f2f0", collide=False)
        RIGS["wires"].append((last, (px, py + 11.9, pz)))
        last = (px, py + 11.9, pz)
        _keep(rect(px - 1.5, px + 1.5, pz - 1.5, pz + 1.5))
    # the flagpole in the yard
    b.cyl([-296.0, y + 7.0, -206.0], [0.5, 14.0, 0.5], "#e8e4dc", material="metal")
    RIGS["flagpole"] = (-296.0, y + 14.0, -206.0)
    _keep(rect(-299.0, -293.0, -209.0, -203.0))
    # the Springs: a waterhole under ghost gums at the east end of the yard
    sx, sz = -264.0, -200.0
    b.cyl([sx, y + 0.06, sz], [12.0, 0.12, 9.0], "#4a8aa8", collide=False, material="glass", alpha=0.85)
    for k in range(7):
        a = k * 0.9
        b.sphere([sx + math.cos(a) * 6.4, y + 0.3, sz + math.sin(a) * 5.0], [1.8, 1.0, 1.8], "#7a8a4a", collide=False)
    for gx, gz, s in ((-272.0, -193.0, 1.1), (-255.0, -207.0, 0.9), (-256.0, -193.0, 0.8)):
        _ghost_gum(b, gx, gz, y, s, rng)
        _keep(rect(gx - 2.0, gx + 2.0, gz - 2.0, gz + 2.0))
    RIGS["budgies"].append((sx, y + 6.0, sz))
    _keep(TELEGRAPH)


# ---------------------------------------------------------------- homestead
def _homestead(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """Coolibah Downs: the homestead with its deep verandah, the rainwater
    tank, the Hills Hoist out the back, the windpump with its tank and
    trough, the stockyards with the cattle in them, the shearing shed."""
    y = PADS["homestead"]
    _tin_house(b, rect(-332.0, -304.0, 216.0, 238.0), y, 9.0, "#efe6d4", PUB_GREEN, "z-", sign="COOLIBAH DOWNS",
               verandah=4.5)
    _water_tank(b, -299.0, 233.0, y, 2.6, 5.0)
    _keep(rect(-303.0, -295.0, 229.0, 237.0))
    RIGS["hoist"] = (-318.0, y, 200.0)
    b.box([-318.0, y + 1.2, 200.0], [0.4, 2.4, 0.4], "#9a9a9a", material="metal")
    _keep(rect(-324.0, -312.0, 194.0, 206.0))
    # the windpump, its tank on a stand and the trough
    _windpump(b, -292.0, 200.0, y)
    _water_tank(b, -283.0, 211.0, y, 3.0, 4.0, stand=3.0)
    b.box([-282.0, y + 0.7, 199.0], [7.0, 1.4, 2.0], "#8a8a86")
    b.box([-282.0, y + 1.42, 199.0], [6.2, 0.04, 1.4], "#4a7a98", collide=False)
    _keep(rect(-296.0, -278.0, 196.0, 216.0))
    # the stockyards: post-and-rail pens, cattle in them
    for x0, x1 in ((-276.0, -258.0), (-258.0, -240.0)):
        _fence(b, x0, 222.0, x1, 222.0, y)
        _fence(b, x0, 242.0, x1, 242.0, y)
    _fence(b, -276.0, 222.0, -276.0, 242.0, y)
    _fence(b, -258.0, 226.0, -258.0, 242.0, y)
    _fence(b, -240.0, 222.0, -240.0, 236.0, y)
    RIGS["cattle"] = [(-267.0, y, 232.0), (-249.0, y, 232.0)]
    _keep(rect(-278.0, -238.0, 220.0, 244.0))
    # the shearing shed
    shed = rect(-270.0, -246.0, 194.0, 210.0)
    building(b, shed, y, 8.0, "#c8b090", roof_colour=RUST, doors={"z-": [(-262.0, -254.0, y + 6.0)]}, lights=WARM)
    threshold(b, shed, "z-", (-262.0, -254.0), y0=y)
    gable(b, shed, y + 9.2, RUST, "x", 3, 1.0, 0.8)
    wall_sign(b, -258.0, y + 7.0, 193.64, 12.0, 1.2, sign_decal("SHEARING SHED", CREAM, INK, 10.0), "z-", CREAM)
    _keep(rect(-273.0, -243.0, 191.0, 213.0))


# ==================================================================== town
def _pub(b: ArenaArea, land: Land) -> None:
    """The Coolabah Hotel: two storeys of red brick, the deep verandah
    below and the balcony above with its iron lace (a stair up the east end
    to it -- the best seat in town), COLD BEER on the wall, the clock, the
    drinkers on the verandah and a ute out front."""
    y = TOWN
    x0, x1, z0, z1 = PUB
    storeyed(b, PUB, [7.5, 6.5], "#a8442e", roof=TIN, floor="#8a6a4a",
             doors={"z+": [(-3.0, 3.0, y + 6.2)]},
             windows=[{"z+": [(-20.0, -8.0, y + 2.4, y + 5.6), (8.0, 20.0, y + 2.4, y + 5.6)]},
                      {"z+": [(-20.0, -14.0, y + 9.6, y + 12.6), (-10.0, -4.0, y + 9.6, y + 12.6),
                              (4.0, 10.0, y + 9.6, y + 12.6), (14.0, 20.0, y + 9.6, y + 12.6)]}], base=y)
    threshold(b, PUB, "z+", (-3.0, 3.0), y0=y)
    top = y + 14.0
    gable(b, PUB, top + 1.2, TIN, "x", 4, 1.0, 0.8)
    wall_sign(b, x1 + 0.36, y + 10.6, -89.0, 10.0, 3.0, sign_decal("COLD BEER", "#c8302a", "#ffffff", 10.0 / 3.0),
              "x+", "#c8302a")
    wall_sign(b, x0 - 0.36, y + 10.6, -89.0, 12.0, 3.0, sign_decal("COOLABAH HOTEL", CREAM, "#7a2414", 4.0), "x-",
              CREAM)
    RIGS["clock"] = ((0.0, y + 11.1, z1 + 0.5), 0.0, 1.2)
    b.cyl([0.0, y + 11.1, z1 + 0.2], [3.0, 0.4, 3.0], "#f6f2e4", r=[math.pi / 2.0, 0.0, 0.0])
    # the verandah posts, the balcony floor on them, its rail, its roof
    depth = 7.0
    for k in range(7):
        px = x0 + 0.5 + k * (x1 - x0 - 1.0) / 6.0
        b.box([px, y + 3.75, z1 + depth - 0.4], [0.6, 7.5, 0.6], PUB_GREEN)
        b.box([px, y + 10.8, z1 + depth - 0.4], [0.5, 5.8, 0.5], PUB_GREEN)
    slab(b, rect(x0, x1, z1, z1 + depth), y + 7.9, 0.4, "#8a6a4a")
    b.box([0.0, y + 8.5, z1 + depth - 0.2], [x1 - x0, 1.2, 0.3], PUB_GREEN)
    b.box([x0 + 0.15, y + 8.5, z1 + depth / 2.0], [0.3, 1.2, depth - 0.4], PUB_GREEN)
    slab(b, rect(x0 - 0.4, x1 + 0.4, z1, z1 + depth + 0.4), y + 14.2, 0.5, TIN)
    # iron lace along the balcony's edge, under its floor
    for k in range(6):
        px = x0 + 0.5 + (k + 0.5) * (x1 - x0 - 1.0) / 6.0
        b.box([px, y + 6.95, z1 + depth - 0.4], [(x1 - x0 - 1.0) / 6.0 - 0.7, 1.0, 0.12], "#e8e4dc", collide=False,
              decal="filigree")
    # the stair up the east end, from the street to the balcony
    flight(b, "z", z1 + depth + 9.0, z1 + 0.6, x1 + 0.4, x1 + 4.4, y, y + 7.9, "#7a5a3a", fill=y)
    b.mark("perch", 10.0, y + 7.9, z1 + depth / 2.0)
    RIGS["lights"].append(((x0 + 0.5, y + 13.3, z1 + depth - 1.6), (x1 - 0.5, y + 13.3, z1 + depth - 1.6)))
    RIGS["pubflag"] = (x0 + 3.0, top + 7.8, z0 + 3.0)
    b.cyl([x0 + 3.0, top + 4.8, z0 + 3.0], [0.4, 6.0, 0.4], "#e8e4dc", material="metal")
    # the drinkers on the verandah, clear of the door and the posts: two
    # yarning at the west end, and at the east end one out by the edge
    # watching the street with his mate beside him, half turned to it (each
    # spot: x, y, z, the way they face, what they are doing)
    zv = z1 + 3.4
    yarn, mate2 = (-13.1, zv - 0.3), (-9.5, zv + 0.4)
    edge, mate = (5.6, z1 + depth - 2.2), (9.4, zv)
    RIGS["folk"].append(((-14.0, y, zv), (14.0, y, zv), "drinkers", {"spots": [
        (yarn[0], y, yarn[1], _face(yarn, mate2) - 0.3, "talk"),
        (mate2[0], y, mate2[1], _face(mate2, yarn) + 0.3, "listen"),
        (edge[0], y, edge[1], 0.15, "watch"),
        (mate[0], y, mate[1], _face(mate, edge) + 0.5, "talk")]}))
    _ute(b, -16.0, y, -58.0, "#e8e2d4")
    RIGS["heeler"] = (-18.6, y + 2.3, -58.0)
    _keep(rect(x0 - 3.0, x1 + 8.0, z0 - 3.0, z1 + depth + 10.0))


def _store(b: ArenaArea, land: Land) -> None:
    y = TOWN
    _tin_house(b, STORE, y, 9.0, "#e8d8b0", "#c8302a", "z+", door_w=5.0, sign="GENERAL STORE", verandah=4.5,
               post="#e8e4dc")
    x0, x1, z0, z1 = STORE
    b.box([x0 + 3.0, y + 1.0, z1 + 2.0], [2.0, 2.0, 2.0], "#a07a52")
    b.box([x0 + 3.0, y + 2.6, z1 + 2.2], [1.6, 1.2, 1.6], "#8a6a42")
    b.cyl([x1 - 3.0, y + 1.3, z1 + 2.0], [1.8, 2.6, 1.8], "#3a6a8a")
    b.box([x1 - 7.0, y + 1.0, z1 + 2.0], [3.4, 2.0, 1.8], "#e8e8e8")
    b.box([x1 - 7.0, y + 1.6, z1 + 2.92], [2.6, 0.6, 0.06], "#3a7ac8", collide=False)
    RIGS["folk"].append(((x0 + 8.0, y, z1 + 8.0), (x1 - 8.0, y, z1 + 8.0), "shopper"))


def _police(b: ArenaArea, land: Land) -> None:
    y = PADS["police"]
    _tin_house(b, POLICE, y, 9.0, "#f2ecdc", SKY_BLUE, "z+", sign="POLICE", sign_bg=SKY_BLUE, sign_fg="#ffffff",
               verandah=4.0, post="#e8e4dc")
    x0, x1, z0, z1 = POLICE
    b.box([x1 + 1.6, y + 2.6, z1 + 5.6], [0.4, 5.2, 0.4], "#9a9a9a", material="metal")
    b.cyl([x1 + 1.6, y + 5.9, z1 + 5.6], [1.4, 1.4, 1.4], "#3a7ac8", material="neon")


def _station(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """Coolabah Springs station: stone and cream, a deep verandah over the
    forecourt, the name board -- and the railway's water tank on its tall
    iron stand, a stair up to its walkway."""
    y = TOWN
    x0, x1, z0, z1 = STATION
    _tin_house(b, STATION, y, 9.0, STONE, HERITAGE_RED, "z-", door_w=5.0, sign="COOLABAH SPRINGS", verandah=6.0,
               back="COOLABAH SPRINGS")
    for bx in (-14.0, 14.0):
        b.box([bx, y + 0.9, z0 - 2.4], [4.0, 0.3, 1.2], WOOD)
        b.box([bx, y + 0.45, z0 - 2.4], [3.6, 0.9, 0.3], WOOD_DARK)
    b.box([4.0, y + 1.0, z0 - 3.0], [3.0, 0.3, 1.8], "#6a4a30")
    b.box([4.0, y + 1.8, z0 - 3.0], [2.4, 1.2, 1.4], "#a8865a")
    # the water tower: an iron stand, the tank, the walkway round it, a
    # stair up from the south
    tx, tz = TOWER
    h = 14.0
    for dx in (-3.4, 3.4):
        for dz in (-3.4, 3.4):
            b.box([tx + dx, y + h / 2.0, tz + dz], [0.7, h, 0.7], "#4a4a4a", material="metal")
    slab(b, rect(tx - 6.0, tx + 6.0, tz - 6.0, tz + 6.0), y + h + 0.5, 0.5, WOOD)
    b.cyl([tx, y + h + 4.5, tz], [8.0, 8.0, 8.0], TIN)
    for k in range(4):
        b.cyl([tx, y + h + 1.4 + k * 2.0, tz], [8.2, 0.3, 8.2], TIN_DARK)
    b.cone([tx, y + h + 9.4, tz], [8.6, 1.8, 8.6], TIN_DARK, collide=False)
    b.box([tx, y + h + 1.1, tz - 5.85], [12.0, 1.2, 0.3], "#4a4a4a")
    b.box([tx - 5.85, y + h + 1.1, tz], [0.3, 1.2, 11.4], "#4a4a4a")
    b.box([tx + 5.85, y + h + 1.1, tz], [0.3, 1.2, 11.4], "#4a4a4a")
    flight(b, "z", tz + 6.0 + 16.0, tz + 6.0, tx - 2.0, tx + 2.0, y, y + h + 0.5, "#5a5a5a", fill=y)
    b.mark("perch", tx - 4.4, y + h + 0.5, tz)
    RIGS["vane"] = (tx, y + h + 10.3, tz)
    _keep(rect(tx - 7.0, tx + 7.0, tz - 7.0, tz + 24.0))


def _church(b: ArenaArea, land: Land) -> None:
    """A little corrugated-iron church, its cross on the gable end."""
    y = TOWN
    x0, x1, z0, z1 = CHURCH
    building(b, CHURCH, y, 8.0, "#d8dcd8", roof_colour=TIN, doors={"z-": [(-57.0, -53.0, y + 6.0)]},
             windows={"x-": [(90.0, 93.0, y + 2.6, y + 6.2), (97.0, 100.0, y + 2.6, y + 6.2)],
                      "x+": [(90.0, 93.0, y + 2.6, y + 6.2), (97.0, 100.0, y + 2.6, y + 6.2)]},
             glass=True, lights=WARM)
    threshold(b, CHURCH, "z-", (-57.0, -53.0), y0=y)
    gable(b, CHURCH, y + 9.2, TIN, "z", 5, 1.2, 0.6)
    b.box([-55.0, y + 17.2, z0 + 1.0], [0.5, 4.0, 0.5], "#e8e4dc")
    b.box([-55.0, y + 18.2, z0 + 1.0], [2.4, 0.5, 0.5], "#e8e4dc")
    _keep(rect(x0 - 3.0, x1 + 3.0, z0 - 4.0, z1 + 3.0))


def _roadhouse(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The roadhouse: the shop and diner, the canopy over the bowsers (a
    stair up its back to the roof), the tall sign -- and out the back the
    Big Galah, pink and grey and ten metres tall (its head is the
    client's: it watches you)."""
    y = TOWN
    x0, x1, z0, z1 = ROADHOUSE
    _tin_house(b, ROADHOUSE, y, 9.0, "#f2e6c8", "#c8302a", "x-", door_w=5.0, sign="ROADHOUSE", verandah=0.0,
               back="MOTEL")
    for px in (40.0, 52.0):
        for pz in (-9.0, 9.0):
            b.box([px, y + 4.0, pz], [0.8, 8.0, 0.8], "#e8e4dc")
    slab(b, rect(38.0, 54.0, -12.0, 12.0), y + 8.8, 0.8, "#c8302a")
    b.box([46.0, y + 8.2, -12.06], [16.0, 0.8, 0.12], "#f2c42a", collide=False)
    b.box([46.0, y + 8.2, 12.06], [16.0, 0.8, 0.12], "#f2c42a", collide=False)
    for pz in (-4.0, 4.0):
        b.box([46.0, y + 0.3, pz], [8.0, 0.6, 2.4], "#b8b0a0")
        for k, px in enumerate((43.0, 49.0)):
            b.box([px, y + 2.2, pz], [1.4, 3.2, 1.2], ("#c8302a", "#f2c42a")[k])
            b.box([px, y + 3.2, pz + 0.63], [1.0, 0.8, 0.06], "#1a1a1a", collide=False)
    flight(b, "z", -12.0 - 14.0, -12.0, 52.0, 54.0, y, y + 8.8, "#7a7a7a", fill=y)
    b.mark("perch", 46.0, y + 8.8, 0.0)
    # the tall sign
    b.box([34.0, y + 8.0, 0.0], [0.8, 16.0, 0.8], "#9a9a9a", material="metal")
    b.box([34.0, y + 14.4, 0.0], [0.6, 3.2, 7.0], "#f2c42a", decal=sign_decal("FUEL FOOD BEDS", "#f2c42a", "#5a1a10",
                                                                              7.0 / 3.2))
    # the Big Galah on its plinth
    gx, gz = GALAH
    b.box([gx, y + 1.0, gz], [9.0, 2.0, 9.0], "#c8b090", studs=True)
    wall_sign(b, gx - 4.86, y + 1.0, gz, 6.0, 1.2, sign_decal("THE BIG GALAH", "#c8b090", INK, 5.0), "x-", "#c8b090")
    for dz in (-1.4, 1.4):
        b.cyl([gx, y + 3.2, gz + dz], [0.8, 2.4, 0.8], "#9a9a9a")
    b.box([gx, y + 6.6, gz], [3.0, 4.6, 3.0], "#9aa0a8")
    b.sphere([gx, y + 7.4, gz], [6.4, 8.0, 5.6], "#9aa0a8", collide=False)
    b.sphere([gx - 1.6, y + 7.2, gz], [3.8, 6.6, 4.8], "#f08aa8", collide=False)
    b.box([gx + 2.6, y + 5.8, gz], [5.0, 1.0, 2.4], "#8a9098", collide=False, r=[0.0, 0.0, -0.5])
    RIGS["galah"] = (gx - 0.8, y + 11.0, gz)
    _ute(b, 66.0, y, 21.0, "#3a5a8a")
    _keep(rect(30.0, x1 + 3.0, -28.0, 25.0))
    _keep(rect(gx - 6.0, gx + 6.0, gz - 6.0, gz + 6.0))


def _billabong(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The billabong under the coolabah tree, and the swagman's camp by it:
    his swag, his billy on the fire -- and a jumbuck come down to drink."""
    x0, x1, z0, z1 = BILLABONG
    bx, bz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    y = PADS["billabong"]
    b.box([bx, y + 1.15, bz], [x1 - x0 - 0.02, 0.1, z1 - z0 - 0.02], "#4a8aa0", collide=False, material="glass",
          alpha=0.8)
    for k in range(10):
        a = k * 0.63
        rx, rz = bx + math.cos(a) * 12.4, bz + math.sin(a) * 12.4
        b.sphere([rx, land.height(rx, rz) + 0.3, rz], [2.2, 1.2, 2.2], "#7a8a4a", collide=False)
    tx, tz = bx + 13.0, bz + 9.0
    _ghost_gum(b, tx, tz, TOWN, 1.4, rng)
    _keep(rect(tx - 2.5, tx + 2.5, tz - 2.5, tz + 2.5))
    cx, cz = bx - 14.0, bz + 8.0
    from .scenery import camp_fire
    camp_fire(b, cx, cz, base=TOWN)
    b.box([cx + 3.6, TOWN + 0.4, cz + 1.0], [3.4, 0.8, 1.6], "#5a6a3a")
    # the swagman sits on the ground on the far side of his fire from the
    # water, his feet to it: his legs reach two and a half units in front
    # of him and the stones ring the coals two out, so he sits four and a
    # half back and looks across it to the billabong
    RIGS["swagman"] = (cx - 4.6, TOWN, cz + 0.3)
    RIGS["swagfire"] = (cx, TOWN, cz)
    RIGS["smoke"].append((cx, TOWN + 1.2, cz, 0.18, 10.0))
    RIGS["budgies"].append((bx, TOWN + 6.0, bz))
    _keep(rect(x0 - 6.0, x1 + 6.0, z0 - 6.0, z1 + 6.0))
    _keep(rect(cx - 6.0, cx + 6.0, cz - 4.0, cz + 4.0))


def _houses(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """Fibro cottages south of the station, each with its rainwater tank,
    a few with a clothesline."""
    for k, (area, facing, colour, roof) in enumerate(HOUSES):
        y = PADS["house%d" % k]
        _tin_house(b, area, y, 7.0, colour, roof, facing, door_w=3.6, verandah=3.0, roof_tiers=3)
        x0, x1, z0, z1 = area
        tz = z1 + 2.4 if facing == "z-" else z0 - 2.4
        _water_tank(b, x1 - 2.4, tz, y, 1.8, 3.4)
        if k % 3 == 0:
            RIGS["lines"].append((x0 + 6.0, y, tz))


def _airstrip(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The airstrip: red dirt between white markers, the windsock, the
    Flying Doctor's hangar (its plane does circuits overhead)."""
    y = PADS["strip"]
    x0, x1, z0, z1 = STRIP
    for k in range(10):
        mx = x0 + 4.0 + k * (x1 - x0 - 8.0) / 9.0
        for mz in (z0 + 0.8, z1 - 0.8):
            b.box([mx, y + 0.15, mz], [3.0, 0.3, 0.8], "#f2f2ee")
    b.box([(x0 + x1) / 2.0, y + 0.02, (z0 + z1) / 2.0], [x1 - x0 - 2.0, 0.04, 2.0], "#c86a3a", collide=False)
    b.box([x1 + 6.0, y + 4.0, z0 - 4.0], [0.4, 8.0, 0.4], "#e8e4dc", material="metal")
    RIGS["sock"] = (x1 + 6.0, y + 7.8, z0 - 4.0)
    _keep(rect(x1 + 4.0, x1 + 8.0, z0 - 6.0, z0 - 2.0))
    hy = PADS["hangar"]
    hx0, hx1, hz0, hz1 = HANGAR
    building(b, HANGAR, hy, 10.0, "#e8ecf0", roof_colour="#c8302a", doors={"z+": [(hx0 + 6.0, hx1 - 6.0, hy + 8.5)]},
             lights=WARM)
    threshold(b, HANGAR, "z+", (hx0 + 6.0, hx1 - 6.0), y0=hy)
    gable(b, HANGAR, hy + 11.2, "#c8302a", "x", 3, 1.0, 0.6)
    wall_sign(b, (hx0 + hx1) / 2.0, hy + 9.2, hz1 + 0.36, 24.0, 1.2,
              sign_decal("FLYING DOCTOR", "#ffffff", "#c8302a", 20.0), "z+", "#ffffff")
    flight(b, "z", hz1 + 6.0, hz0 + 4.0, hx1, hx1 + 4.0, hy, hy + 11.2, "#6a6a6a", fill=hy)
    b.mark("perch", hx1 - 8.0, hy + 14.2, (hz0 + hz1) / 2.0)
    _water_tank(b, hx0 - 4.0, hz0 + 7.0, hy, 2.2, 4.0)
    RIGS["plane"] = ((x0 + x1) / 2.0, y, (z0 + z1) / 2.0, x1 - x0)
    _keep(rect(x0 - 4.0, x1 + 4.0, z0 - 3.0, z1 + 3.0))
    _keep(rect(hx0 - 8.0, hx1 + 6.0, hz0 - 3.0, hz1 + 7.0))


def _road(b: ArenaArea, land: Land) -> None:
    """The dirt highway north to south, and a level crossing where it
    meets each line: crossbucks and lights on both sides of the track."""
    for path in LANES:
        best = min(path, key=lambda p: abs(p[0] - ROAD_X))
        zc = best[1]
        RIGS["crossings"].append((ROAD_X, _profile(ROAD_X), zc))
        for side in (-1.0, 1.0):
            # beside the road, and stepped back along it until it is well
            # clear of the line (the line crosses the road on the skew)
            px, pz = ROAD_X + side * 6.5, zc - side * 9.0
            while min(nearest_on(path2, [0.0] * len(path2), px, pz)[0] for path2 in LANES) < 5.5:
                pz -= side * 1.0
            py = land.height(px, pz)
            b.cyl([px, py + 3.4, pz], [0.5, 6.8, 0.5], "#e8e4dc", material="metal")
            for tilt in (0.7, -0.7):
                b.box([px, py + 6.2, pz], [0.2, 0.5, 4.2], "#f2f2ee", collide=False, r=[tilt, 0.0, 0.0])
            b.box([px, py + 4.4, pz], [0.6, 0.8, 3.0], "#1a1a1a")
            for dz in (-1.0, 1.0):
                b.cyl([px - side * 0.36, py + 4.4, pz + dz], [0.7, 0.12, 0.7], "#5a1a10",
                      r=[0.0, 0.0, math.pi / 2.0], collide=False)
                RIGS.setdefault("lamps%d" % len(RIGS["crossings"]), []).append(
                    b.at(px - side * 0.5, py + 4.4, pz + dz))
            _keep(rect(px - 1.5, px + 1.5, pz - 2.5, pz + 2.5))


def _creek(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The dry creek: ghost gums along its banks, river stones in its bed,
    the Dig Tree up the north end -- and the regatta down the south end,
    where they race bottomless boats on foot along the sand."""
    for k in range(18):
        z = -236.0 + k * 27.0 + rng.uniform(-6.0, 6.0)
        side = 1.0 if k % 2 else -1.0
        x = _creek_x(z) + side * (CREEK_W + 3.0 + rng.uniform(0.0, 2.0))
        if blocked_by(KEEP, x, z, 3.0) or not off_lines(LANES, x, z, 3.0, 8.0):
            continue
        _ghost_gum(b, x, z, land.height(x, z), rng.uniform(0.9, 1.3), rng)
        _keep(rect(x - 2.0, x + 2.0, z - 2.0, z + 2.0))
    for k in range(26):
        z = rng.uniform(-240.0, 240.0)
        x = _creek_x(z) + rng.uniform(-4.0, 4.0)
        if not off_lines(LANES, x, z, 2.0, 10.0) or blocked_by(KEEP, x, z, 1.0):
            continue
        s = rng.uniform(0.6, 1.3)
        b.sphere([x, land.height(x, z) + 0.2, z], [1.6 * s, 0.8 * s, 1.2 * s],
                 rng.choice(["#c8b8a0", "#a89880", "#d8c8b0"]), collide=False)
    # the Dig Tree
    dx, dz = DIGTREE
    dy = land.height(dx, dz)
    b.cyl([dx, dy + 4.0, dz], [2.6, 8.0, 2.6], "#8a7a6a")
    wall_sign(b, dx - 1.66, dy + 3.4, dz, 1.6, 1.0, sign_decal("DIG", "#8a7a6a", "#2a1a10", 1.6), "x-", "#8a7a6a")
    for k in range(3):
        a = k * 2.2 + 0.4
        b.cyl([dx + math.sin(a) * 2.4, dy + 9.4, dz + math.cos(a) * 2.4], [1.0, 6.0, 1.0], "#8a7a6a",
              r=[0.6 * math.cos(a), 0.0, -0.6 * math.sin(a)], collide=False)
        b.sphere([dx + math.sin(a) * 4.6, dy + 12.4, dz + math.cos(a) * 4.6], [6.0, 3.4, 6.0], "#5a7a3a",
                 collide=False)
    b.sphere([dx, dy + 12.2, dz], [7.4, 4.2, 7.4], "#4e6e34", collide=False)
    b.box([dx - 2.8, dy + 0.3, dz + 1.6], [1.4, 0.6, 1.0], "#5a5048", material="metal")
    _keep(rect(dx - 3.5, dx + 3.5, dz - 3.5, dz + 3.5))
    # the regatta: banners on poles across the bed at either end of the
    # course (a turning boat sweeps nine units out from the middle of it),
    # the crowd along the east side
    rx, rz = REGATTA
    z0, z1 = REGATTA_RUN
    for zz in (z0, z1):
        ends = []
        for side in (-1.0, 1.0):
            # out of the turning boats' way, and stepped back off any gum
            off = CREEK_W + 3.5
            while blocked_by(KEEP, _creek_x(zz) + side * off, zz, 0.6) and off < CREEK_W + 9.0:
                off += 1.0
            px = _creek_x(zz) + side * off
            py = land.height(px, zz)
            b.cyl([px, py + 5.0, zz], [0.5, 10.0, 0.5], WOOD_DARK)
            ends.append((px, py + 9.6, zz))
            _keep(rect(px - 1.5, px + 1.5, zz - 1.5, zz + 1.5))
        RIGS["flags"].append((ends[0], ends[1]))
    RIGS["regatta"] = (rx, rz)
    a = (_creek_x(z0 + 8.0) + CREEK_W + 6.0, z0 + 8.0)
    q = (_creek_x(z1 - 6.0) + CREEK_W + 6.0, z1 - 6.0)
    RIGS["folk"].append(((a[0], land.height(*a), a[1]), (q[0], land.height(*q), q[1]), "crowd",
                         {"spots": _bank_spots(land, z0 + 8.0, z1 - 6.0, 9)}))


def _bank_spots(land: Land, z0: float, z1: float, n: int) -> list:
    """Where the regatta's crowd stands: down the east side of the course
    between ``z0`` and ``z1``, facing across it toward its middle -- in
    knots of friends rather than a queue (a pair near the start, a bigger
    group mid-course, three toward the turn), each knot two or three deep,
    the front of it on the sand a few units clear of the outside boat and
    the rest behind and up the bank.  The bank is terraced -- cells five
    units square, a unit a step -- so a spot is only taken where a body's
    whole footprint is on one terrace (nobody half over a step), clear of
    the gums and the banner poles and of everybody else."""
    picks: list = []
    mid = (z0 + z1) / 2.0
    # out from the front of the knot, along the course
    places = [(0.0, 0.0), (0.0, 2.9), (2.5, 1.45), (0.0, -2.9), (2.5, -1.45), (5.0, 0.0), (2.5, 4.35),
              (5.0, 2.9), (0.0, 5.8), (2.5, -4.35)]
    knots = ((0.1, 2), (0.47, 4), (0.84, 3))
    for along, size in knots:
        zc = z0 + (z1 - z0) * along
        got = 0
        for out, dz in places:
            if got >= size or len(picks) >= n:
                break
            z = zc + dz
            if not z0 - 2.0 <= z <= z1 + 2.0:
                continue
            x = _creek_x(z) + 8.6 + out
            h = land.height(x, z)
            level = all(land.height(x + dx, z + dzz) == h for dx in (-0.9, 0.9) for dzz in (-1.3, 1.3))
            clear = not blocked_by(KEEP, x, z, 1.4) and off_lines(LANES, x, z, 1.4, 3.0)
            apart = all(math.hypot(x - px, z - pz) > 2.6 for px, _py, pz, _f, _w in picks)
            if level and clear and apart:
                picks.append((round(x, 2), h, round(z, 2), round(-math.pi / 2.0 - (z - mid) * 0.015, 3), "watch"))
                got += 1
    return picks


# ============================================================ more of town
def _main_street(b: ArenaArea, land: Land) -> None:
    """The rest of the main street facing the junction: the cafe and the
    post office, with their verandahs and the phone box."""
    _tin_house(b, CAFE, TOWN, 9.0, "#f0d8a8", PUB_GREEN, "z+", door_w=4.0, sign="CAFE", verandah=4.0,
               post="#e8e4dc")
    x0, x1, z0, z1 = CAFE
    for k in range(2):
        tx = x0 + 5.0 + k * 10.0
        b.box([tx, TOWN + 1.2, z1 + 7.0], [3.0, 0.3, 2.0], "#e8e4dc")
        b.box([tx, TOWN + 0.6, z1 + 7.0], [0.4, 1.2, 0.4], "#9a9a9a")
        b.cyl([tx, TOWN + 4.0, z1 + 7.0], [0.2, 5.6, 0.2], "#d8d8d8", material="metal")
        b.cone([tx, TOWN + 7.2, z1 + 7.0], [4.4, 1.2, 4.4], ("#c8302a", "#f2c42a")[k], collide=False)
    _keep(rect(x0, x1, z1 + 4.0, z1 + 10.0))
    _tin_house(b, POST, TOWN, 9.0, "#e8e0d0", "#c8302a", "z+", door_w=4.0, sign="POST OFFICE", verandah=4.0)
    x0, x1, z0, z1 = POST
    b.box([x1 + 2.6, TOWN + 3.2, z1 + 3.0], [2.2, 6.4, 2.2], "#e8b23a")
    b.box([x1 + 2.6, TOWN + 4.0, z1 + 4.12], [1.4, 2.4, 0.06], "#2a3a48", collide=False)
    b.box([x0 + 2.0, TOWN + 1.0, z1 + 5.2], [1.2, 2.0, 1.2], "#c8302a")
    _keep(rect(x1, x1 + 5.0, z1, z1 + 5.0))


def _school(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """School of the Air behind the pub -- lessons go out over the radio --
    its tall mast with a red light on top, guyed three ways; and a few
    more houses out along the north road."""
    y = PADS["school"]
    _tin_house(b, SCHOOL, y, 9.0, "#e8f0f0", SKY_BLUE, "z+", door_w=4.0, sign="SCHOOL OF THE AIR", verandah=4.0,
               post="#e8e4dc")
    mx, mz = MAST
    my = PADS["mast"]
    b.box([mx, my + 0.4, mz], [3.0, 0.8, 3.0], "#9a9a9a")
    h = 44.0
    b.box([mx, my + h / 2.0, mz], [1.0, h, 1.0], "#c8302a", material="metal")
    for k in range(10):
        b.box([mx, my + 2.0 + k * 4.2, mz], [1.8, 0.3, 1.8], "#e8e4dc" if k % 2 else "#c8302a", material="metal")
    b.box([mx, my + h + 0.4, mz], [0.8, 0.8, 0.8], "#ff3a2a", material="neon")
    RIGS["beacon"] = (mx, my + h + 0.4, mz)
    for k in range(3):
        a = k * 2.094 + 0.3
        ax, az = mx + math.sin(a) * 16.0, mz + math.cos(a) * 16.0
        ay = land.height(ax, az)
        b.box([ax, ay + 0.3, az], [1.2, 0.6, 1.2], "#7a7a7a")
        RIGS["wires"].append(((mx, my + h - 2.0, mz), (ax, ay + 0.6, az)))
        _keep(rect(ax - 2.0, ax + 2.0, az - 2.0, az + 2.0))
    _keep(rect(mx - 3.0, mx + 3.0, mz - 3.0, mz + 3.0))
    for k, (area, facing, colour, roof) in enumerate(HOUSES_N):
        hy = PADS["hn%d" % k]
        _tin_house(b, area, hy, 7.0, colour, roof, facing, door_w=3.6, verandah=3.0)
        _water_tank(b, area[1] - 2.4, area[2] - 2.4, hy, 1.8, 3.4)


def _bbq(b: ArenaArea, land: Land) -> None:
    """The council barbecue by the billabong: a shelter on four posts, the
    hotplate, two picnic tables."""
    x, z = BBQ
    for dx in (-4.0, 4.0):
        for dz in (-3.0, 3.0):
            b.box([x + dx, TOWN + 3.0, z + dz], [0.5, 6.0, 0.5], "#6a4a30")
    slab(b, rect(x - 4.6, x + 4.6, z - 3.6, z + 3.6), TOWN + 6.5, 0.5, PUB_GREEN)
    b.box([x, TOWN + 0.9, z], [3.0, 1.8, 1.6], "#9a9a9a")
    b.box([x, TOWN + 1.85, z], [2.8, 0.1, 1.4], "#2a2a2a", collide=False)
    for tz in (z - 8.0, z + 8.0):
        b.box([x, TOWN + 1.4, tz], [5.0, 0.3, 2.0], WOOD)
        b.box([x, TOWN + 0.7, tz], [0.5, 1.4, 1.4], WOOD_DARK)
        for side in (-1.0, 1.0):
            b.box([x, TOWN + 0.8, tz + side * 1.7], [5.0, 0.25, 0.7], WOOD)
    _keep(rect(x - 6.0, x + 6.0, z - 11.0, z + 11.0))


def _dam(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """A turkey's-nest dam out on the plain: a bank of red earth, the water
    inside it, the windpump that fills it and the trough the cattle drink
    from."""
    y = PADS["dam"]
    x0, x1, z0, z1 = DAM
    for (a, c, d, e) in ((x0, x1, z0, z0 + 3.0), (x0, x1, z1 - 3.0, z1), (x0, x0 + 3.0, z0 + 3.0, z1 - 3.0),
                         (x1 - 3.0, x1, z0 + 3.0, z1 - 3.0)):
        b.box([(a + c) / 2.0, y + 1.4, (d + e) / 2.0], [c - a, 2.8, e - d], "#a8481e", studs=True)
    b.box([(x0 + x1) / 2.0, y + 2.3, (z0 + z1) / 2.0], [x1 - x0 - 6.0, 0.1, z1 - z0 - 6.0], "#5a8aa0", collide=False,
          material="glass", alpha=0.85)
    b.box([(x0 + x1) / 2.0, y + 1.1, (z0 + z1) / 2.0], [x1 - x0 - 6.0, 2.2, z1 - z0 - 6.0], "#7a3a1e")
    wx, wz = x1 + 6.0, (z0 + z1) / 2.0
    _windpump(b, wx, wz, y)
    b.box([wx, y + 0.7, wz + 8.0], [2.0, 1.4, 8.0], "#8a8a86")
    b.box([wx, y + 1.42, wz + 8.0], [1.4, 0.04, 7.2], "#4a7a98", collide=False)
    RIGS.setdefault("cattle", []).append((x1 + 2.0, y, z1 + 18.0))
    _keep(rect(x0 - 3.0, x1 + 10.0, z0 - 3.0, z1 + 3.0))


def _ruin(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """A stockman's hut gone to ruin: the stone walls half down, the
    chimney still standing, a rusted bed frame inside."""
    x, z = RUIN
    y = PADS["ruin"]
    for (cx, cz, w, d, h) in ((x, z - 4.0, 10.0, 1.0, 3.2), (x - 4.5, z, 1.0, 7.0, 4.6), (x + 4.5, z + 1.5, 1.0, 4.0, 1.8),
                              (x - 2.0, z + 4.0, 6.0, 1.0, 2.4)):
        b.box([cx, y + h / 2.0, cz], [w, h, d], STONE)
    b.box([x - 4.5, y + 4.5, z - 4.0], [2.2, 9.0, 2.2], "#a8865a")
    b.box([x + 1.0, y + 0.6, z], [4.0, 0.2, 2.0], "#6a4a3a", material="metal")
    _keep(rect(x - 6.0, x + 6.0, z - 6.0, z + 6.0))


def _relic(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The old Ghan's last engine, left on a length of track out on the
    plain with one of her carriages, rusting quietly."""
    from .scenery import locomotive, stub_track
    y = PADS["relic"]
    x0, x1, z0, z1 = RELIC
    stub_track(b, x0 + 2.0, x1 - 2.0, 0.0, base=y)
    locomotive(b, 206.0, 0.0, along="x", facing=1.0, colour="#5a3a2a", trim="#8a6a3a", base=y, name="")
    # the carriage: its body, windows black, roof, the trucks under it
    cx = 176.0
    b.box([cx, y + 1.0, 0.0], [14.0, 1.6, 4.4], "#3a3430")
    b.box([cx, y + 4.4, 0.0], [16.0, 5.2, 5.4], "#7a4a32")
    b.box([cx, y + 7.25, 0.0], [16.4, 0.5, 5.8], "#4a3a30")
    for k in range(5):
        for side in (-1.0, 1.0):
            b.box([cx - 6.0 + k * 3.0, y + 5.0, side * 2.72], [1.8, 1.6, 0.06], "#1a1a1a", collide=False)
    _keep(RELIC)


def _caravan_park(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The caravan park: three vans and the four-wheel drives that towed
    them, a couple of tents, the camp kitchen, the fire and the travellers
    round it."""
    from .scenery import camp_fire
    y = PADS["caravans"]
    x0, x1, z0, z1 = CARAVANS
    for k, vx in enumerate((x0 + 10.0, x0 + 30.0, x0 + 50.0)):
        vz = z0 + 7.0
        col = ("#f2f2ee", "#e8e4d8", "#f4f0e6")[k]
        b.box([vx, y + 3.0, vz], [12.0, 4.6, 4.6], col)
        b.box([vx, y + 2.2, vz + 2.32], [10.0, 0.6, 0.06], ("#3a7ac8", "#c8302a", "#3aa84a")[k], collide=False)
        b.box([vx - 2.0, y + 3.8, vz + 2.32], [2.4, 1.2, 0.06], "#2a3a48", collide=False)
        b.box([vx + 3.0, y + 3.8, vz + 2.32], [2.4, 1.2, 0.06], "#2a3a48", collide=False)
        b.box([vx, y + 0.35, vz], [10.0, 0.7, 3.6], "#3a3a3a")
        b.box([vx + 6.8, y + 1.0, vz], [2.0, 0.4, 0.4], "#3a3a3a")
        ux = vx + 12.0
        b.box([ux, y + 1.8, vz], [7.0, 2.4, 3.8], ("#d8d0c0", "#4a5a3a", "#8a2a20")[k])
        b.box([ux + 0.8, y + 3.6, vz], [4.4, 1.4, 3.6], ("#d8d0c0", "#4a5a3a", "#8a2a20")[k])
        b.box([ux + 0.8, y + 4.6, vz], [4.0, 0.6, 3.0], "#2a2a2a")
        if k < 2:
            _dome_tent(b, vx, z1 - 6.0, y, ("#3aa84a", "#e8a030")[k])
    fx, fz = x0 + 40.0, z1 - 6.0
    camp_fire(b, fx, fz, base=y)
    RIGS["smoke"].append((fx, y + 1.2, fz, 0.2, 10.0))
    # the travellers round it in folding chairs on the side away from the
    # vans, each facing the coals (a marshmallow on a three-unit stick
    # reaches them from four out): a mug of tea, the guitar, the marshmallow
    chairs = []
    for ang, act in ((-0.95, "mug"), (0.0, "guitar"), (0.95, "toast")):
        chairs.append((round(fx + math.sin(ang) * 3.9, 2), y, round(fz + math.cos(ang) * 3.9, 2),
                       round(ang + math.pi, 3), act))
    RIGS["folk"].append(((x0 + 35.0, y, z1 - 3.0), (x0 + 46.0, y, z1 - 3.0), "campers", {"spots": chairs}))
    wall_sign(b, x1 + 0.36, y + 3.0, z0 + 13.0, 8.0, 1.6, sign_decal("CARAVAN PARK", CREAM, INK, 5.0), "x+", CREAM)
    b.box([x1 - 0.3, y + 1.0, z0 + 13.0], [0.6, 2.0, 0.6], WOOD_DARK)
    _keep(rect(x0 - 2.0, x1 + 2.0, z0 - 2.0, z1 + 2.0))


def _dome_tent(b: ArenaArea, x: float, z: float, y: float, colour: str) -> None:
    """A dome tent: the swags and packs inside are what you bump into, the
    nylon dome over them, its door flap open toward the fire."""
    b.box([x, y + 0.5, z], [3.6, 1.0, 3.0], "#5a5a4a")
    b.sphere([x, y + 0.4, z], [4.6, 3.6, 4.0], colour, collide=False)
    b.box([x, y + 0.9, z + 1.96], [1.4, 1.6, 0.06], "#2a2a2a", collide=False)
    _keep(rect(x - 3.0, x + 3.0, z - 3.0, z + 3.0))


def _oval(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The footy oval: red dirt inside a white boundary line, the goal
    posts at each end, the little grandstand, the scoreboard -- and the kids
    kicking the footy end to end."""
    y = PADS["oval"]
    x0, x1, z0, z1 = OVAL
    cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    rx, rz = (x1 - x0) / 2.0 - 3.0, (z1 - z0) / 2.0 - 3.0
    for k in range(36):
        a = k / 36.0 * math.tau
        b.box([cx + math.cos(a) * rx, y + 0.03, cz + math.sin(a) * rz], [2.2, 0.06, 0.4], "#f2f2ee", collide=False,
              r=[0.0, -a, 0.0])
    for end in (-1.0, 1.0):
        gx = cx + end * (rx - 1.0)
        for dz, h in ((-3.2, 11.0), (3.2, 11.0), (-9.6, 6.0), (9.6, 6.0)):
            b.cyl([gx, y + h / 2.0, cz + dz], [0.5, h, 0.5], "#f2f2ee")
            _keep(rect(gx - 1.0, gx + 1.0, cz + dz - 1.0, cz + dz + 1.0))
    # the grandstand on the north side, and the scoreboard
    from .scenery import grandstand
    grandstand(b, rect(cx - 12.0, cx + 12.0, z0 - 2.0, z0 + 4.0), "z+", base=y, tiers=3)
    b.box([x1 + 2.0, y + 4.0, cz], [1.0, 8.0, 10.0], "#2a3a2a")
    b.box([x1 + 1.46, y + 5.6, cz], [0.06, 3.0, 8.0], "#1a2a1a", collide=False,
          decal=sign_decal("HOME 6.4  AWAY 3.9", "#1a2a1a", "#f2f2ee", 8.0 / 3.0))
    RIGS["folk"].append(((cx - 20.0, y, cz), (cx + 20.0, y, cz), "footy"))
    _keep(rect(x0, x1 + 4.0, z0 - 4.0, z1))


# ================================================================ breakaways
def _breakaways(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """Fallen white-capped blocks at the foot of the breakaways' face."""
    for k in range(30):
        z = rng.uniform(-240.0, 240.0)
        x = _edge_x(z) - rng.uniform(2.0, 9.0)
        if _in_band(x, z, 3.0) >= 0 or blocked_by(KEEP, x, z, 4.0) or not off_lines(LANES, x, z, 4.0, 10.0):
            continue
        y = land.height(x, z)
        w, h = rng.uniform(3.0, 6.0), rng.uniform(2.0, 4.5)
        _rock(b, x, z, y, w, h, w * rng.uniform(0.7, 1.2), rng.choice([OCHRE, CAP_OCHRE, "#b8642e"]))
        b.box([x, y + h + 0.6, z], [w * 0.9, 0.6, w * 0.7], WHITE_CAP)
        _keep(rect(x - w, x + w, z - w, z + w))


def _opal_hill(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """Opal Hill: dugout homes cut into the breakaways' face (a door and
    windows in the rock, the vent pipes poking out of the ground above),
    the headframe over the main shaft, the mullock heaps everywhere and the
    blower trucks still sucking more out of the ground."""
    for k, zc in enumerate((30.0, 54.0, 82.0, 106.0)):
        e = _edge_x(zc)
        wx = e + 7.0
        y = float(round(land.height(wx - 2.0, zc)))
        top = max(y + 8.5, land.highest(rect(wx, wx + 4.0, zc - 8.0, zc + 8.0)))
        # the face: ochre rock up to a band of white at the top
        b.box([wx + 2.0, (y + top - 1.6) / 2.0 - 0.3, zc], [4.0, top - 1.6 - y + 0.6, 16.0],
              ("#c8803e", "#d0904a", "#bc7438", "#c8803e")[k])
        b.box([wx + 2.0, top - 0.8, zc], [4.0, 1.6, 16.0], WHITE_CAP)
        under = land.height(wx - 7.5, zc)
        slab(b, rect(wx - 8.0, wx, zc - 7.0, zc + 7.0), y + 0.3, 0.6 + max(0.0, y - under), "#c89a6a")
        b.box([wx - 0.05, y + 3.6, zc], [0.1, 5.6, 3.0], "#4a2a1a", collide=False)
        for wz in (-4.6, 4.6):
            b.box([wx - 0.05, y + 4.4, zc + wz], [0.1, 2.2, 2.6], "#2a3a48", collide=False)
        b.box([wx - 0.05, y + 7.0, zc], [0.1, 1.0, 5.0], CREAM, collide=False,
              decal=sign_decal(("DUGOUT", "NOODLES", "OPALS", "B & B")[k], CREAM, INK, 5.0))
        for wz in (-3.0, 3.0):
            vy = land.height(wx + 8.0, zc + wz)
            b.cyl([wx + 8.0, vy + 2.0, zc + wz], [1.0, 4.0, 1.0], "#f2f2ee")
        _keep(rect(wx - 9.0, wx + 10.0, zc - 9.0, zc + 9.0))
    # the headframe over the shaft: two timber legs, the cross-head, the
    # sheave the client spins, the landing half way up and a stair to it
    hx, hz = HEADFRAME
    y = MESA
    for dz in (-3.0, 3.0):
        b.box([hx, y + 9.0, hz + dz], [1.0, 18.0, 1.0], "#6a4a30")
    b.box([hx, y + 18.3, hz], [1.2, 0.6, 7.0], "#6a4a30")
    slab(b, rect(hx - 4.0, hx + 4.0, hz - 4.0, hz + 4.0), y + 9.0, 0.6, WOOD)
    b.box([hx, y + 9.9, hz - 3.8], [8.0, 1.2, 0.3], WOOD_DARK)
    flight(b, "x", hx - 4.0 - 13.0, hx - 4.0, hz - 1.6, hz + 1.6, y, y + 9.0, "#6a5040", fill=y)
    b.box([hx, y + 0.4, hz], [3.0, 0.8, 3.0], "#3a3430")
    b.mark("perch", hx + 1.5, y + 9.0, hz + 1.5)
    RIGS["sheave"] = (hx, y + 18.9, hz)
    b.box([hx + 8.0, y + 1.6, hz], [4.0, 3.2, 3.0], "#c8b040")
    _keep(rect(hx - 19.0, hx + 11.0, hz - 6.0, hz + 6.0))
    # the mullock heaps and the shafts beside them
    placed = tries = 0
    while placed < 26 and tries < 500:
        tries += 1
        x, z = rng.uniform(262.0, 390.0), rng.uniform(-30.0, 240.0)
        if 128.0 < z < 200.0 or x < _edge_x(z) + 15.0:
            continue
        if blocked_by(KEEP, x, z, 6.0) or not off_lines(LANES, x, z, 6.0, 8.0):
            continue
        y = land.height(x, z)
        if abs(land.height(x + 5.0, z) - y) > 1.5 or abs(land.height(x - 4.0, z) - y) > 1.5:
            continue
        s = rng.uniform(0.8, 1.5)
        b.box([x, y + 1.3 * s, z], [2.6 * s, 2.6 * s, 2.6 * s], "#e8dcc8")
        b.cone([x, y + 2.5 * s, z], [8.0 * s, 5.2 * s, 8.0 * s], rng.choice(["#efe4d2", "#e6d6bc", "#f2ead8"]),
               collide=False)
        sx, sz = math.floor((x + 5.4 * s) / 5.0) * 5.0 + 2.5, math.floor(z / 5.0) * 5.0 + 2.5
        b.box([sx, land.height(sx, sz) + 0.05, sz], [1.6, 0.1, 1.6], "#1a1410", collide=False)
        RIGS["heaps"].append((x, y + 5.0 * s, z))
        _keep(rect(x - 4.0 * s, x + 4.0 * s + 3.0, z - 4.0 * s, z + 4.0 * s))
        placed += 1
    for k, (x, z) in enumerate(((336.0, 100.0), (356.0, 26.0), (300.0, 222.0))):
        if blocked_by(KEEP, x, z, 4.0):
            continue
        y = land.height(x, z)
        RIGS["blowers"].append((x, y, z, k))
        b.box([x, y + 1.8, z], [9.0, 3.6, 3.6], ("#d8a030", "#c8302a", "#3a7ac8")[k])
        b.box([x + 4.0, y + 4.4, z], [2.6, 1.6, 3.2], ("#c89020", "#a82820", "#2a6ab8")[k])
        b.cyl([x - 2.0, y + 6.4, z], [1.6, 5.6, 1.6], "#d8d8d8", material="metal")
        _keep(rect(x - 6.0, x + 6.0, z - 3.0, z + 3.0))
    RIGS["opal"] = (386.0, land.height(386.0, -8.0) + 0.3, -8.0)


def _rockhole(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The rockhole: a pool in the mesa top among boulders and ghost gums,
    and the lookout platform at the edge of the breakaways, looking west
    into the sunset over the plain -- tourists, telescopes, a tour coach."""
    x0, x1, z0, z1 = ROCKHOLE
    rx, rz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    y = PADS["rockhole"]
    b.box([rx, y + 1.0, rz], [x1 - x0 - 0.02, 0.1, z1 - z0 - 0.02], "#3a7a98", collide=False, material="glass",
          alpha=0.85)
    for k in range(9):
        if k % 3 == 2:
            continue
        a = k * 0.7 + 0.3
        bx, bz = rx + math.cos(a) * 14.0, rz + math.sin(a) * 14.0
        _rock(b, bx, bz, MESA, rng.uniform(3.0, 4.4), rng.uniform(1.6, 3.2), rng.uniform(3.0, 4.4), "#c87a3e")
    for gx, gz, s in ((rx + 16.0, rz - 12.0, 1.2), (rx - 13.0, rz + 15.0, 1.0)):
        _ghost_gum(b, gx, gz, land.height(gx, gz), s, rng)
    wall_sign(b, x1 + 6.0, MESA + 2.2, rz, 6.0, 1.4, sign_decal("ROCKHOLE", "#6a4a30", CREAM, 6.0 / 1.4), "x+",
              "#6a4a30")
    b.box([x1 + 5.5, MESA + 0.75, rz], [0.6, 1.5, 0.6], "#6a4a30")
    _keep(rect(x0 - 8.0, x1 + 8.0, z0 - 8.0, z1 + 8.0))
    # the lookout platform at the edge, its rail, its telescopes
    lx0, lx1, lz0, lz1 = LOOKOUT
    py = MESA + 3.0
    for px in (lx0 + 0.5, lx1 - 0.5):
        for pz in (lz0 + 0.5, lz1 - 0.5):
            b.box([px, MESA + 1.2, pz], [0.8, 2.4, 0.8], "#6a4a30")
    slab(b, LOOKOUT, py, 0.6, WOOD)
    b.box([lx0 + 0.2, py + 0.6, (lz0 + lz1) / 2.0], [0.4, 1.2, lz1 - lz0], "#6a4a30")
    b.box([(lx0 + lx1) / 2.0, py + 0.6, lz0 + 0.2], [lx1 - lx0 - 0.8, 1.2, 0.4], "#6a4a30")
    flight(b, "x", lx1 + 6.0, lx1, lz1 - 4.0, lz1 - 1.0, MESA, py, "#6a5040", fill=MESA)
    for tz in (lz0 + 5.0, lz1 - 7.0):
        b.cyl([lx0 + 2.4, py + 1.4, tz], [0.4, 2.8, 0.4], "#4a4a4a", material="metal")
        b.cyl([lx0 + 2.0, py + 3.0, tz], [0.8, 2.2, 0.8], "#3a3a3a", r=[0.0, 0.0, 1.2], collide=False)
    b.mark("perch", (lx0 + lx1) / 2.0 + 2.0, py, (lz0 + lz1) / 2.0)
    # the tourists along the rail, each well clear of the telescopes: a
    # photograph of the plain, something being pointed out, binoculars, and
    # a selfie taken with the view behind
    west = -math.pi / 2.0
    RIGS["folk"].append(((lx0 + 5.0, py, lz0 + 3.0), (lx0 + 5.0, py, lz1 - 3.0), "tourists", {"spots": [
        (lx0 + 3.2, py, lz0 + 7.4, west - 0.15, "photo"),
        (lx0 + 4.6, py, lz0 + 9.6, west + 0.25, "point"),
        (lx0 + 3.9, py, lz1 - 4.4, west + 0.1, "binoculars"),
        (lx0 + 4.4, py, lz0 + 2.6, west + math.pi + 0.2, "selfie")]}))
    _keep(rect(lx0 - 2.0, lx1 + 8.0, lz0 - 2.0, lz1 + 2.0))
    # the tour coach in the car park
    cx, cz = 340.0, -114.0
    if not blocked_by(KEEP, cx, cz, 2.0):
        y2 = land.height(cx, cz)
        b.box([cx, y2 + 3.0, cz], [24.0, 5.0, 4.6], "#f2f2ee")
        for wz in (-2.32, 2.32):
            b.box([cx, y2 + 4.2, cz + wz], [22.0, 1.6, 0.06], "#2a3a48", collide=False)
            b.box([cx, y2 + 1.9, cz + wz], [22.0, 0.6, 0.06], "#d8302a", collide=False)
            for wx in (cx - 8.0, cx + 7.0):
                b.cyl([wx, y2 + 1.0, cz + wz * 0.9], [2.0, 0.8, 2.0], "#2a2a2a", r=[math.pi / 2.0, 0.0, 0.0],
                      collide=False)
        _keep(rect(cx - 13.0, cx + 13.0, cz - 3.0, cz + 3.0))


# ================================================================ yard props
def _yard_props(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """By each start yard: a windpump on the yard's edge and the goods
    shed up behind it."""
    for sz in (-1.0, 1.0):
        _windpump(b, -326.0, sz * 179.0, 0.0, 14.0)
    for k, (x, z) in enumerate(SHEDS):
        y = PADS["shed%d" % k]
        sz = 1.0 if z > 0 else -1.0
        area = rect(x - 14.0, x + 14.0, z - 8.0, z + 8.0)
        building(b, area, y, 8.0, "#c8b090", roof_colour=RUST,
                 doors={"z-" if sz > 0 else "z+": [(x - 5.0, x + 5.0, y + 6.4)]}, lights=WARM)
        threshold(b, area, "z-" if sz > 0 else "z+", (x - 5.0, x + 5.0), y0=y)
        gable(b, area, y + 9.2, RUST, "x", 3, 1.0, 0.8)
        wall_sign(b, x, y + 7.1, z - sz * 8.36, 12.0, 1.2, sign_decal("GOODS SHED", CREAM, INK, 10.0),
                  "z-" if sz > 0 else "z+", CREAM)
        _keep(rect(x - 17.0, x + 17.0, z - 11.0, z + 11.0))


# ================================================================== scatter
def _scatter(b: ArenaArea, rng: random.Random, land: Land) -> None:
    """The bush: spinifex everywhere (thickest in the fire zones, with dead
    trees standing in them), mulga and saltbush, desert oaks on the sand
    hills, termite towers on the plain, gibber stones -- and an old FJ
    Holden rusting in the scrub with a goanna on its bonnet."""
    hx, hz = HALF

    def free(x: float, z: float, r: float, margin: float = 10.0) -> bool:
        return not blocked_by(KEEP, x, z, r) and off_lines(LANES, x, z, r, margin) and \
            abs(x - ROAD_X) > 7.0 + r and abs(x - _creek_x(z)) > CREEK_W + 2.0 + r and \
            abs(x) < hx - 6.0 and abs(z) < hz - 6.0

    for i in range(3):
        n = 0
        for _k in range(300):
            z = rng.uniform(-244.0, 244.0)
            x = _band_x(i, z) + rng.uniform(-HALF_BAND + 1.0, HALF_BAND - 1.0)
            if not free(x, z, 1.5, 7.0):
                continue
            _spinifex(b, x, z, land.height(x, z), rng.uniform(0.8, 1.4), dry=rng.random() < 0.4)
            n += 1
            if n >= 70:
                break
        for _k in range(12):
            z = rng.uniform(-240.0, 240.0)
            x = _band_x(i, z) + rng.uniform(-6.0, 6.0)
            if not free(x, z, 2.0, 9.0):
                continue
            y = land.height(x, z)
            b.cyl([x, y + 3.0, z], [0.7, 6.0, 0.7], "#8a7a6a")
            b.cyl([x + 0.9, y + 5.6, z], [0.4, 3.0, 0.4], "#8a7a6a", r=[0.0, 0.0, -0.7], collide=False)
            _keep(rect(x - 1.5, x + 1.5, z - 1.5, z + 1.5))

    def place_spin(x: float, z: float) -> bool:
        if _in_band(x, z, 2.0) >= 0 or x > _edge_x(z) - 2.0:
            return False
        if rng.random() < 0.7:
            _spinifex(b, x, z, land.height(x, z), rng.uniform(0.7, 1.2))
        else:
            b.sphere([x, land.height(x, z) + 0.4, z], [2.6, 1.6, 2.6], SALTBUSH, collide=False)
        return True
    scatter(rng, rect(-hx, hx, -hz, hz), 190, 1600, lambda x, z: free(x, z, 1.5, 7.0), place_spin)

    def place_tree(x: float, z: float) -> bool:
        if _in_band(x, z, 3.0) >= 0 or x > _edge_x(z) - 4.0:
            return False
        y = land.height(x, z)
        if rng.random() < 0.72:
            _mulga(b, x, z, y, rng.uniform(0.8, 1.2))
        else:
            _ghost_gum(b, x, z, y, rng.uniform(0.8, 1.1), rng)
        _keep(rect(x - 2.0, x + 2.0, z - 2.0, z + 2.0))
        return True
    scatter(rng, rect(-hx, hx, -hz, hz), 46, 1000, lambda x, z: free(x, z, 3.0), place_tree)

    def place_oak(x: float, z: float) -> bool:
        if abs(z) < 190.0 or _in_band(x, z, 3.0) >= 0 or x > _edge_x(z) - 4.0:
            return False
        _oak(b, x, z, land.height(x, z), rng.uniform(0.9, 1.3))
        _keep(rect(x - 2.0, x + 2.0, z - 2.0, z + 2.0))
        return True
    scatter(rng, rect(-hx, hx, -hz, hz), 22, 1000, lambda x, z: free(x, z, 3.0), place_oak)

    def place_mound(x: float, z: float) -> bool:
        if _in_band(x, z, 2.0) >= 0 or x > _edge_x(z) - 4.0:
            return False
        _termites(b, x, z, land.height(x, z), rng.uniform(0.7, 1.3))
        _keep(rect(x - 2.5, x + 2.5, z - 2.5, z + 2.5))
        return True
    scatter(rng, rect(-320.0, -232.0, -95.0, 95.0), 26, 600, lambda x, z: free(x, z, 3.0), place_mound)
    scatter(rng, rect(-hx, 220.0, -hz, hz), 18, 700, lambda x, z: free(x, z, 3.0), place_mound)

    def place_rock(x: float, z: float) -> bool:
        if _in_band(x, z, 2.0) >= 0:
            return False
        y = land.height(x, z)
        w = rng.uniform(1.6, 4.0)
        _rock(b, x, z, y, w, rng.uniform(0.8, 2.2), w * rng.uniform(0.6, 1.2),
              rng.choice([GIBBER, "#8a3e24", "#a24a26"]))
        _keep(rect(x - w, x + w, z - w, z + w))
        return True
    scatter(rng, rect(-hx, hx, -hz, hz), 30, 800, lambda x, z: free(x, z, 3.0), place_rock)

    for _k in range(14):
        x, z = rng.uniform(-300.0, 200.0), rng.uniform(-230.0, 230.0)
        if not free(x, z, 1.0) or _in_band(x, z, 2.0) >= 0:
            continue
        y = land.height(x, z)
        b.sphere([x, y + 0.25, z], [2.0, 0.6, 2.0], "#4a7a3a", collide=False)
        for j in range(3):
            b.sphere([x + (j - 1) * 0.6, y + 0.6, z + (j % 2) * 0.4], [0.6, 0.5, 0.4], "#e02a1e", collide=False)
    # the old FJ Holden in the scrub, a goanna on its bonnet
    fx, fz = -296.0, 24.0
    if free(fx, fz, 4.0):
        fy = land.height(fx, fz)
        b.box([fx, fy + 1.4, fz], [9.0, 1.8, 3.8], "#8a4a2a")
        b.box([fx - 0.6, fy + 3.0, fz], [4.4, 1.4, 3.4], "#7a3e22")
        b.box([fx + 1.63, fy + 3.0, fz], [0.06, 1.0, 2.8], "#2a2420", collide=False)
        b.box([fx + 4.65, fy + 1.4, fz], [0.3, 0.9, 3.0], "#b8b0a0", material="metal")
        for wx in (fx - 3.0, fx + 3.0):
            for wz in (-1.95, 1.95):
                b.cyl([wx, fy + 0.7, fz + wz], [1.4, 0.6, 1.4], "#3a3430", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        RIGS["goanna"] = (fx + 2.6, fy + 2.3, fz)
        _keep(rect(fx - 6.0, fx + 6.0, fz - 4.0, fz + 4.0))
    RIGS["roos"] = [(-280.0, 60.0), (-160.0, -30.0), (40.0, -150.0), (180.0, 30.0), (-60.0, 200.0)]
    RIGS["emus"] = [(-250.0, -100.0), (170.0, -60.0)]
    RIGS["galahs"] = [(-200.0, 0.0, 24.0), (60.0, -110.0, 28.0), (200.0, 160.0, 26.0)]
    RIGS["willy"] = [(-260.0, -40.0), (60.0, 170.0), (180.0, -170.0)]


# ==================================================================== edge
def _edge(b: ArenaArea, rng: random.Random) -> None:
    """Red sand hills all round, crested with spinifex and desert oaks (the
    east side the white-capped breakaways); out beyond them the great rock
    to the north going crimson in the sunset, the domes to the east, the
    purple ranges to the south, the endless dunes to the west."""
    hx, hz, m = b.half_x, b.half_z, b.margin
    land = LAND["land"]
    rim(b, land.height, rng, ["#8a3418", "#a8441e", "#c0602a"], cap="#c8b04a", trees=None, rise=12.0, spread=8.0,
        step=28.0, keep=KEEP, sides=("z-", "z+", "x-"))
    rim(b, land.height, rng, ["#c8803e", "#e0b07a", WHITE_CAP], cap="#f6f0e4", rise=12.0, spread=8.0,
        step=28.0, keep=KEEP, sides=("x+",))
    backdrop(b, "hills", 0.0, rng, ["#b8542a", "#a8482a", "#c8683a"], sides=("x-",), depth=200.0)
    backdrop(b, "mesas", 0.0, rng, ["#e8d8c0", "#d8a070", "#c8844a"], sides=("x+",), depth=160.0)
    for k in range(9):
        x = -460.0 + k * 115.0 + rng.uniform(-20.0, 20.0)
        z = hz + m + 300.0 + (k % 3) * 50.0
        w = rng.uniform(160.0, 240.0)
        b.sphere([x, -10.0, z], [w, rng.uniform(110.0, 170.0), w * 0.4], ("#8a5a8a", "#7a5280", "#946a96")[k % 3],
                 collide=False, r=[0.0, 0.1 * (k % 3 - 1) + 0.02, 0.0])
    z = -hz - m - 640.0
    b.sphere([-80.0, 0.0, z], [470.0, 220.0, 200.0], "#c8481c", collide=False, r=[0.0, -0.03, 0.0])
    b.sphere([-60.0, 20.0, z + 30.0], [400.0, 170.0, 150.0], "#d8582a", collide=False, r=[0.0, 0.05, 0.0])
    for k, (dz, s) in enumerate(((-140.0, 160.0), (-30.0, 200.0), (90.0, 150.0), (190.0, 120.0))):
        b.sphere([hx + m + 420.0 + (k % 2) * 60.0, 0.0, dz], [s, s * 1.2, s], "#b8502a", collide=False)


# ==================================================================== rigs
def _hgrid(b: ArenaArea, land: Land, x0: float, x1: float, z0: float, z1: float, step: float = 5.0) -> dict:
    """The ground's height on a grid over a rect, for a rig whose animals
    walk the land (world coordinates; the client samples it bilinearly)."""
    nx = int(round((x1 - x0) / step)) + 1
    nz = int(round((z1 - z0) / step)) + 1
    h = [round(land.height(x0 + i * step, z0 + j * step), 1) for j in range(nz) for i in range(nx)]
    wx, _y, wz = b.at(x0, 0.0, z0)
    return {"x0": wx, "z0": wz, "s": step, "nx": nx, "nz": nz, "h": h}


def _rigs(b: ArenaArea, land: Land) -> None:
    wind = [0.62, 0.42]
    yaw = math.atan2(-wind[0], -wind[1])
    b.rig("rr_weather", 0.0, 0.0, 0.0, weather="dust", wind=wind)
    for x, y, z, rate, h in RIGS["smoke"]:
        b.rig("rr_smoke", x, y, z, wind=wind, rate=rate, h=h, size=1.0, colour="#c8c4bc")
    if RIGS.get("clock"):
        (x, y, z), fyaw, r = RIGS["clock"]
        b.rig("rr_clock", x, y, z, yaw=fyaw, tilt=0.0, r=r)
    if RIGS.get("vane"):
        x, y, z = RIGS["vane"]
        b.rig("rr_vane", x, y, z, yaw=yaw)
    if RIGS.get("sounder"):
        x, y, z = RIGS["sounder"]
        b.rig("rr_sounder", x, y, z)
    for a, q in RIGS["lights"]:
        b.rig("rr_lights", a[0], a[1], a[2], q=list(q), n=16, sag=0.8,
              colours=["#ffd27a", "#ff8a5a", "#ffe8a0", "#8ad0ff"])
    for key, colours in (("flagpole", ["#c8302a", CREAM, "#c8302a"]), ("pubflag", [PUB_GREEN, "#f2c42a", PUB_GREEN])):
        if RIGS.get(key):
            x, y, z = RIGS[key]
            b.rig("rr_flag", x, y, z, w=3.4, h=2.0, yaw=yaw, colours=colours)
    for x, y, z in RIGS["windpumps"]:
        b.rig("rr_windpump", x, y, z, yaw=yaw, r=3.6)
    for k, (x, y, z) in enumerate(RIGS.get("cattle", [])):
        b.rig("redcentre_cattle", x, y, z, w=16.0, d=18.0, n=3, seed=k)
    for x, y, z in RIGS["lines"]:
        b.rig("rr_clothesline", x, y, z, w=10.0, yaw=0.0)
    if RIGS.get("hoist"):
        x, y, z = RIGS["hoist"]
        b.rig("redcentre_hoist", x, y, z, wind=wind)
    for a, q in RIGS["wires"]:
        b.rig("redcentre_wires", a[0], a[1], a[2], q=list(q), sag=0.9)
    for k, (a, q) in enumerate(RIGS["flags"]):
        b.rig("redcentre_bunting", a[0], a[1], a[2], q=list(q), sag=1.4, seed=k)
    for k, (x, z) in enumerate(RIGS["roos"]):
        b.rig("redcentre_roos", x, land.height(x, z), z, w=50.0, d=40.0, n=3 + k % 2, seed=k,
              ground=_hgrid(b, land, x - 30.0, x + 30.0, z - 25.0, z + 25.0))
    for k, (x, z) in enumerate(RIGS["emus"]):
        b.rig("redcentre_emus", x, land.height(x, z), z, w=60.0, d=40.0, n=2 + k % 2, seed=k,
              ground=_hgrid(b, land, x - 35.0, x + 35.0, z - 25.0, z + 25.0))
    for k, (x, z, r) in enumerate(RIGS["galahs"]):
        b.rig("redcentre_galahs", x, land.height(x, z) + 22.0, z, r=r, n=9, seed=k)
    for k, (x, y, z) in enumerate(RIGS["budgies"]):
        b.rig("redcentre_budgies", x, y, z, r=10.0, n=18, seed=k)
    for k, (x, z) in enumerate(RIGS["willy"]):
        b.rig("redcentre_willy", x, land.height(x, z), z, w=90.0, d=70.0, seed=k,
              ground=_hgrid(b, land, x - 50.0, x + 50.0, z - 40.0, z + 40.0, 10.0))
    b.rig("redcentre_eagles", 40.0, 70.0, 0.0, r=70.0, n=2)
    b.rig("redcentre_eagles", 300.0, 62.0, 120.0, r=40.0, n=1, seed=3)
    b.rig("redcentre_lightning", 160.0, 90.0, 1150.0)
    # the water bomber works the burning zones: their middle lines
    bands = [[b.at(x, land.height(x, z), z) for x, z in band[::4]] for band in BANDS]
    b.rig("redcentre_bomber", 0.0, 90.0, 0.0, bands=bands)
    if RIGS.get("plane"):
        x, y, z, length = RIGS["plane"]
        b.rig("redcentre_plane", x, y, z, length=length)
    crossings = [b.at(x, y, z) for x, y, z in RIGS["crossings"]]
    road = {"half": HALF[1] + 30.0, "oz": b.at(0.0, 0.0, 0.0)[2], "crossings": crossings}
    for k, (x, y, z) in enumerate(RIGS["crossings"]):
        b.rig("redcentre_crossing", x, y, z, seed=k, road=road, lights=RIGS.get("lamps%d" % (k + 1), []))
    b.rig("redcentre_roadtrain", ROAD_X, 0.0, 0.0, half=HALF[1] + 30.0, crossings=crossings,
          ground=[round(land.height(ROAD_X, float(zz)), 1) for zz in range(-250, 251, 10)])
    for x, y, z, k in RIGS["blowers"]:
        b.rig("redcentre_blower", x, y, z, seed=k)
    if RIGS.get("sheave"):
        x, y, z = RIGS["sheave"]
        b.rig("redcentre_sheave", x, y, z)
    for key in ("galah", "swagman", "goanna", "heeler", "opal", "sock"):
        if RIGS.get(key):
            x, y, z = RIGS[key]
            extra = {"fire_p": list(RIGS["swagfire"])} if key == "swagman" and RIGS.get("swagfire") else {}
            b.rig("redcentre_" + ("biggalah" if key == "galah" else key), x, y, z,
                  yaw=-math.pi / 2.0 if key == "galah" else 0.0, **extra)
    race = None
    if RIGS.get("regatta"):
        rx, rz = RIGS["regatta"]
        z0, z1 = REGATTA_RUN
        race = [b.at(_creek_x(float(zz)), 1.0, float(zz)) for zz in range(int(z0), int(z1) + 1, 2)]
        b.rig("redcentre_regatta", _creek_x(rz), 1.0, rz, path=race)
    for k, (x, y, z, zone, fyaw) in enumerate(RIGS["danger"]):
        b.rig("redcentre_danger", x, y, z, yaw=fyaw, zone=zone, seed=k)
    b.rig("redcentre_flies", 0.0, 0.0, 0.0)
    if RIGS.get("beacon"):
        x, y, z = RIGS["beacon"]
        b.rig("redcentre_beacon", x, y, z)
    if RIGS.get("mirage"):
        x, y, z = RIGS["mirage"]
        b.rig("rr_mirage", x, y, z, w=44.0, d=18.0)
    for k, entry in enumerate(RIGS["folk"]):
        a, q, role = entry[:3]
        extra = dict(entry[3]) if len(entry) > 3 else {}
        if extra.get("spots"):
            # where each of them stands, and which way they face
            extra["spots"] = [b.at(x, y, z) + [round(face, 3), act] for x, y, z, face, act in extra["spots"]]
        if role == "crowd" and race:
            # the crowd's heads follow the boats on the same course
            extra["race"] = race
        b.rig("redcentre_folk", a[0], a[1], a[2], q=list(q), role=role, seed=k, **extra)
    for k, (x, y, z) in enumerate(RIGS["heaps"][:6]):
        if k % 2 == 0:
            b.rig("rr_smoke", x, y, z, wind=wind, rate=0.12, h=8.0, size=1.6, colour="#efe4d2")
