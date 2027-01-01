"""Big Top Junction -- the circus has come to a railway town.  It is early
evening under a candy-floss sky, half the show is still being put up, and
the Big Top stands on Circus Hill right over the junction: both lines climb
the hill, roll in through the canvas, cross in the ring under the trapeze
with a crowd on both sides of them, and roll out down the other flank.

Layout (north is -z)::

    z -250  the hay siding | MENAGERIE STREET: zebras, lions, giraffes | the water circus | CLOWN ALLEY     BANDWAGON
            ANIMAL SIDING ....__ (lane a)                 the balloon   ____.... (lane b's end)              STATION
            the goods yard     \\  THE BIG WHEEL     .-'''''''''''''-.   /  the clown fire station  \\____
    z    0  GRAND JUNCTION: Main Street   the promenade = THE BIG TOP =  the back yard: cannons,  WINTER QUARTERS
            the shops, the hotel, the clock  (ring, stands,  '-.......-'  high wire, tiny tent       (the great barn)
            the tent field     /  THE HELTER-SKELTER  trapeze)     \\  the cookhouse         ____/
            MIDWAY YARD ......-- (lane b)                              --....____ (lane a's end)             WINTER
    z +250  THE MIDWAY: stalls, high striker | sideshow row, the gallopers, the mirrors | THE WAGON CAMP     HALT

Under the Big Top the hill is hollow: the lions' run, the understage with
its star traps and winches, the wardrobe, and the Tunnel of Love with its
swan boats, from one side of the hill to the other.

The twist (``elephant``): Marguerite, the best shunting engine on either
line, ambles about the ring.  Take a sack from a peanut barrel, feed her
(hold E by her), and she trots to YOUR cart and pushes it.  They can feed
her too -- or wind up a clockwork mouse, and she bolts for home.
"""
from __future__ import annotations

import math
import random

from ..kit import (WARM, WOOD, WOOD_DARK, WOOD_LIGHT, ArenaArea, building, carve, flight, gable, ground, holed_wall,
                   letters, plate, rect, sign_decal, slab, strip_light, threshold, wall_sign)
from . import common, rails, scenery
from .land import Land, densify, world_lane
from .newlines import blocked_by, lay_piece, levers_at, off_lines, rim, scatter, smooth, start_yard, terminus
from .rails import beside, fillet, mirror

HALF = (400.0, 250.0)
SKY = {"top": "#6a7ae0", "horizon": "#ffc0d2", "sun": [-0.66, 0.5, 0.26], "clouds": 0.95, "tint": "#ffdcea"}
AMBIENT = "#c8a8c4"
GROUND = "#5cae4a"
FOG = 980.0

# --------------------------------------------------------------- palette
RED = "#e03426"
RED_DARK = "#a82018"
CREAM = "#fff0cf"
TEAL = "#17a59c"
TEAL_DARK = "#0e6f6c"
GOLD = "#f7b92c"
GOLD_DARK = "#c98a1a"
PLUM = "#6b2a62"
LILAC = "#a98ae0"
PINK = "#ff8fb4"
SKYBLUE = "#58b8f0"
NAVY = "#2b3a86"
MINT = "#a8ecc8"
GRASS = "#5cae4a"
GRASS2 = "#6fc258"
SAWDUST = "#eec07a"
SAWDUST2 = "#dca85e"
STRAW = "#f0d060"
COBBLE = "#b8a0a0"
COBBLE2 = "#a88e92"
PAVE = "#d8c8bc"
BRICK = "#c0583e"
PLANK = "#b07a48"
PLANK2 = "#9a673a"
INK = "#2c1826"
WHITE = "#fffaf0"
BULB = "#ffe9a0"

# ----------------------------------------------------------------- lanes
WAY = [(-372.0, -150.0), (-296.0, -150.0), (-250.0, -186.0), (-186.0, -186.0), (-140.0, -82.0),
       (140.0, 82.0), (186.0, 186.0), (250.0, 186.0), (296.0, 150.0), (372.0, 150.0)]
TOP = 16.0                      # the Big Top's floor, up on Circus Hill
UNDER = 1.0                     # the understage's floor, and the courts' before its doors
END_Y = 7.0
PROFILE_X = [(-400.0, 0.0), (-304.0, 0.0), (-250.0, 2.0), (-190.0, 4.0), (-140.0, 12.5), (-106.0, TOP), (106.0, TOP),
             (140.0, 12.5), (190.0, 5.0), (250.0, 4.0), (300.0, END_Y), (400.0, END_Y)]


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
TOTAL = rails.length(LANE_A)
SLOPE = 82.0 / 140.0            # the lines cross the ring at this much across for every one along


def _d_at(x: float) -> float:
    """How far along a lane it gets to ``x`` (the lanes only ever go east)."""
    walked = 0.0
    for (x0, z0), (x1, z1) in zip(LANE_A, LANE_A[1:]):
        seg = math.hypot(x1 - x0, z1 - z0)
        if x <= x1:
            return walked + seg * max(0.0, (x - x0) / (x1 - x0 or 1.0))
        walked += seg
    return walked


# ------------------------------------------------------------ the places
BASTION = rect(-110.0, 110.0, -45.0, 45.0)      # the hollow heart of Circus Hill
COURT = {-1: rect(-150.0, -110.0, -45.0, 45.0), 1: rect(110.0, 150.0, -45.0, 45.0)}
TENT_X, TENT_Z, TENT_CX, TENT_CZ = 92.0, 64.0, 58.0, 30.0   # the tent's half-sizes, and where its corners are cut
EAVE = TOP + 24.0
CREST = TOP + 68.0
KING_X = 34.0                                   # the king poles
RING_R = 27.0
WALK_Y = TOP + 27.0                             # the rigging catwalks
WALK = (43.0, 35.0, 37.0, 29.0)                 # ... their ring: outer half x and z, inner half x and z
TRAPS = (-20.0, 20.0)                           # the star traps in the ring's floor
STAIR_IN = (64.0, 44.0, 38.0)                   # the trap stairs: head, the end of their well, foot
CEIL = 13.5                                     # the understage's ceiling (the ring's floor is two and a half thick)
CANAL = (15.0, 30.0)                            # the Tunnel of Love's water, z from and to, right through the hill
FLANK = (36.0, 45.0)                            # the grand stairs up either side of each court
WHEEL = (-205.0, -128.0)
HELTER = (-205.0, 128.0)
FIREHOUSE = rect(184.0, 226.0, -147.0, -112.0)
COOKHOUSE = rect(182.0, 230.0, 111.0, 145.0)
BARN = rect(338.0, 392.0, -34.0, 34.0)
POOL = rect(-24.0, 36.0, -182.0, -154.0)        # the seals'
DIVE = (52.0, -168.0)
BALLOON = (104.0, -210.0)
GALLOPERS = (-86.0, 208.0)
MIRRORS = rect(-38.0, 22.0, 160.0, 204.0)
CHAIRS = (92.0, 206.0)
SIDESHOW = [(-104.0, 112.0), (-78.0, 112.0), (-52.0, 112.0), (-26.0, 112.0)]
WIRE_X = 236.0                                  # the outdoor high wire, tower to tower
WIRE_Z = 38.0
TINY = (176.0, 0.0)                             # the smallest tent in the world
PENS = {"zebra": rect(-312.0, -262.0, -246.0, -218.0), "lion": rect(-190.0, -142.0, -246.0, -216.0),
        "giraffe": rect(-132.0, -72.0, -240.0, -196.0)}
MIDWAY_Z = 219.0                                # the midway's street, and (mirrored) the menagerie's
LOTS = ((-372.0, -342.0), (-338.0, -308.0), (-296.0, -266.0), (-262.0, -232.0))
HALTS = (("a", -219.0, 1.0, "MENAGERIE HALT", 1, RED), ("b", -219.0, -1.0, "MIDWAY HALT", 1, TEAL),
         ("a", 219.0, -1.0, "COOKHOUSE HALT", 3, RED), ("b", 219.0, 1.0, "CLOWN ALLEY", 3, TEAL))
STAGE_HALTS = (("a", 36.0, 78.0, "STAGE DOOR SOUTH", 2, RED), ("b", 36.0, -78.0, "STAGE DOOR NORTH", 2, TEAL))
MICE = ((-34.0, -78.0), (-34.0, 78.0))
COAL = ((-262.0, -112.0), (-262.0, 112.0), (0.0, -96.0), (0.0, 96.0), (166.0, -60.0), (166.0, 60.0))
CANNON = (-172.0, 44.0)                         # the cannons on the banks, either side of the promenade
NET = (0.0, TOP + 15.0, 0.0)                    # ... and where they put you down
BARRELS = ((-300.0, 128.0), (-190.0, 206.0), (-101.0, 27.0), (0.0, 58.2), (101.0, 27.0), (190.0, 206.0))   # peanuts (z mirrored)
DEEP_BARRELS = ((-99.0, 9.5), (99.0, 9.5))      # ... and two more either end of the understage
LEVER_SPOTS = {"a": ((0.305, 1.0), (0.695, -1.0)), "b": ((0.305, -1.0), (0.695, 1.0))}

KEEP: list = []
BASES: dict = {}
RIGS: dict = {}
PADS: dict = {}


def _keep(area) -> None:
    KEEP.append(area)


def _blocked(x: float, z: float, pad: float = 2.0) -> bool:
    return blocked_by(KEEP, x, z, pad)


# ==================================================================== land
def _valley(x: float) -> float:
    """The floor of the valley west (Main Street, stepping down to the
    promenade) and east (the back yard, stepping up to the great barn)."""
    if x < 0:
        return UNDER + 3.0 * smooth((-x - 228.0) / 110.0)
    return UNDER + 2.6 * smooth((x - 190.0) / 120.0)


def _height(x: float, z: float) -> float:
    ax, az = abs(x), abs(z)
    base = 5.0 + 1.5 * math.sin(x / 37.0 + z / 53.0 + 0.5) + 1.2 * math.sin(z / 27.0 - x / 61.0 + 1.4)
    base += 1.3 * math.sin(x / 19.0 + 0.7) * math.sin(z / 23.0 + 1.9)
    # the valley down the middle, its banks stepping up to the lines
    k = smooth((az - 47.0) / 46.0)
    low = _valley(x) + max(0.0, math.floor((az - 26.0) / 7.0)) * (0.9 if -226.0 < x < -150.0 or 150.0 < x < 330.0 else 0.0)
    h = low + (base - low) * k
    # banked up toward the edges of the ground
    h += 4.5 * smooth((az - 226.0) / 22.0) * (0.55 + 0.45 * math.sin(x / 41.0 + 1.0))
    # Circus Hill
    dx, dz = max(0.0, ax - BASTION[1]), max(0.0, az - 70.0)
    hill = TOP * smooth(1.0 - math.hypot(dx, dz) / 96.0)
    if ax > BASTION[1] and az < 47.0:
        hill = 0.0
    return max(0.6, h, hill)


def _pad(key: str, area, y, blend: float, land: Land) -> float:
    if y is None:
        y = float(round(land.height((area[0] + area[1]) / 2.0, (area[2] + area[3]) / 2.0)))
    land.flatten(area, y, blend)
    PADS[key] = y
    return y


def _grow(area, by: float):
    return rect(area[0] - by, area[1] + by, area[2] - by, area[3] + by)


def _in(area, x: float, z: float) -> bool:
    return area[0] <= x <= area[1] and area[2] <= z <= area[3]


def _street_y(x: float) -> float:
    """The menagerie's street and the midway's, one easy grade each."""
    return 4.0 + 1.6 * math.sin(x / 34.0)


def _land() -> Land:
    hx, hz = HALF
    land = Land(rect(-hx, hx, -hz, hz), cell=5.0, step=1.0)
    land.add(_height)
    for sz in (-1.0, 1.0):
        land.flatten(rect(-400.0, -312.0, min(sz * 132.0, sz * 184.0), max(sz * 132.0, sz * 184.0)), 0.0, 12.0)
        land.flatten(rect(300.0, 400.0, min(sz * 134.0, sz * 196.0), max(sz * 134.0, sz * 196.0)), END_Y, 12.0)
        for k, (x0, x1) in enumerate(LOTS):
            _pad("lot%d%s" % (k, "n" if sz < 0 else "s"), rect(x0 - 1.0, x1 + 1.0, min(sz * 11.5, sz * 52.0),
                                                               max(sz * 11.5, sz * 52.0)),
                 float(round(_valley((x0 + x1) / 2.0))), 3.0, land)
    for side, area in COURT.items():
        land.flatten(area, UNDER, 0.0)
    land.flatten(rect(-226.0, -150.0, -24.0, 24.0), UNDER, 0.0)
    land.flatten(rect(-110.0, 110.0, -70.0, 70.0), TOP, 0.0)
    _pad("wheel", rect(WHEEL[0] - 34.0, WHEEL[0] + 28.0, WHEEL[1] - 18.0, WHEEL[1] + 26.0), None, 9.0, land)
    _pad("helter", rect(HELTER[0] - 28.0, HELTER[0] + 26.0, HELTER[1] - 24.0, HELTER[1] + 22.0), None, 9.0, land)
    for sz in (-1.0, 1.0):
        _pad("cannon%d" % (sz > 0), rect(CANNON[0] - 15.0, CANNON[0] + 10.0, sz * CANNON[1] - 10.0, sz * CANNON[1] + 10.0), 3.0,
             4.0, land)
    _pad("fire", rect(FIREHOUSE[0] - 6.0, FIREHOUSE[1] + 9.0, FIREHOUSE[2] - 6.0, FIREHOUSE[3] + 22.0), None, 8.0, land)
    _pad("sheet0", rect(FIREHOUSE[1] + 9.0, FIREHOUSE[1] + 22.0, FIREHOUSE[3] - 3.0, FIREHOUSE[3] + 11.0), None, 4.0, land)
    _pad("stall", rect(-242.0, -210.0, -246.0, -227.0), float(round(_street_y(-226.0))), 5.0, land)
    _pad("sheet1", rect(COOKHOUSE[1] + 9.0, COOKHOUSE[1] + 24.0, COOKHOUSE[2] - 12.0, COOKHOUSE[2] + 4.0), None, 4.0, land)
    for k in range(8):
        x = -302.0 + k * 21.0 + (1.0 if k == 4 else 0.0)
        _pad("stallS%d" % k, rect(x - 10.4, x + 10.4, 226.0, 241.0), float(round(_street_y(x))), 3.0, land)
    for k, x in enumerate((-300.0, -279.0, -258.0, -168.0, -147.0)):
        _pad("stallN%d" % k, rect(x - 10.4, x + 10.4, 198.0, 212.0), float(round(_street_y(x))), 3.0, land)
    _pad("camp", rect(CAMP[0] - 34.0, CAMP[0] + 34.0, CAMP[1] - 25.0, CAMP[1] + 24.0), None, 8.0, land)
    _pad("alley", rect(ALLEY[0] - 40.0, ALLEY[0] + 40.0, ALLEY[1] - 22.0, ALLEY[1] + 18.0), None, 8.0, land)
    _pad("practice", rect(PRACTICE[0] - 18.0, PRACTICE[0] + 18.0, -18.0, 18.0), None, 3.0, land)
    _pad("striker", rect(-333.0, -313.0, 226.0, 243.0), float(round(_street_y(-318.0))), 4.0, land)
    _pad("organ", rect(-130.0, -111.0, 208.0, 230.0), float(round(_street_y(-134.0))), 4.0, land)
    _pad("cook", rect(COOKHOUSE[0] - 6.0, COOKHOUSE[1] + 9.0, COOKHOUSE[2] - 10.0, COOKHOUSE[3] + 14.0), None, 8.0, land)
    _pad("barn", rect(BARN[0] - 12.0, 400.0, BARN[2] - 6.0, BARN[3] + 6.0), None, 8.0, land)
    _pad("pool", rect(POOL[0] - 6.0, POOL[1] + 24.0, POOL[2] - 22.0, POOL[3] + 12.0), None, 8.0, land)
    _pad("balloon", rect(BALLOON[0] - 14.0, BALLOON[0] + 14.0, BALLOON[1] - 14.0, BALLOON[1] + 14.0), None, 6.0, land)
    _pad("gallopers", rect(GALLOPERS[0] - 22.0, GALLOPERS[0] + 22.0, GALLOPERS[1] - 22.0, GALLOPERS[1] + 22.0), None,
         7.0, land)
    _pad("mirrors", _grow(MIRRORS, 5.0), None, 7.0, land)
    _pad("chairs", rect(CHAIRS[0] - 16.0, CHAIRS[0] + 16.0, CHAIRS[1] - 16.0, CHAIRS[1] + 16.0), None, 6.0, land)
    for k, (x, z) in enumerate(SIDESHOW):
        _pad("side%d" % k, rect(x - 13.0, x + 13.0, z - 13.0, z + 12.0), 8.0, 7.0, land)
    for key, area in PENS.items():
        _pad(key, _grow(area, 2.0), float(round(_street_y((area[0] + area[1]) / 2.0))), 6.0, land)
    for k, (x, z) in enumerate(MICE):
        _pad("mouse%d" % k, rect(x - 9.0, x + 9.0, z - 8.0, z + 8.0), TOP - 1.0, 6.0, land)
    for lane, x, z, _name, _stage, _roof in STAGE_HALTS:
        _pad("stage" + lane, rect(x - 21.0, x + 21.0, z - 8.0, z + 8.0), TOP - 1.0, 6.0, land)
    for sz in (-1.0, 1.0):
        # the goods siding and, across from it, the performers' field
        land.flatten(rect(-384.0, -286.0, min(sz * 72.0, sz * 131.0), max(sz * 72.0, sz * 131.0)), 1.0, 7.0)
        for k, (x, z) in enumerate(BARRELS):
            if abs(x) > 112.0:
                _pad("barrel%d%d" % (k, sz > 0), rect(x - 4.0, x + 4.0, sz * z - 4.0, sz * z + 4.0), None, 3.0, land)
        # the menagerie's street and the midway's, each one easy grade
        for i, j, x, z in land.cells(rect(-318.0, -134.0, min(sz * 212.0, sz * 226.0), max(sz * 212.0, sz * 226.0))):
            land.h[j][i] = _street_y(x)
        _pad("wire%d" % (sz > 0), rect(WIRE_X - 19.0, WIRE_X + 19.0, min(sz * 33.0, sz * 56.0), max(sz * 33.0, sz * 56.0)),
             5.0, 5.0, land)
    common.plan_depots(land, _halt_specs(), LANE_OF, YS, BASES)
    common.plan_coal(land, COAL, BASES)
    for path in LANES:
        land.pin_path(path, YS, half=7.5, blend=11.0)
    land.flatten(rect(-107.0, 107.0, -70.0, 70.0), TOP)
    for sz in (-1.0, 1.0):
        land.flatten(rect(304.0, 392.0, sz * 150.0 - 8.0, sz * 150.0 + 8.0), END_Y)
    land.cut(BASTION)
    for side in (-1, 1):
        x0, x1 = sorted((side * 110.0, side * 135.0))
        land.cut(rect(x0, x1, CANAL[0], CANAL[1]))      # the swan boats' basins, out in the courts

    def paint(x: float, z: float, h: float):
        ax, az = abs(x), abs(z)
        i, j = int((x + hx) // 5.0), int((z + hz) // 5.0)
        if ax < 150.0 and ax > 110.0 and az < 45.0:
            return (CREAM, "#f0b0b8" if x < 0 else "#a8d8d0")[(i // 2 + j // 2) % 2]         # the courts' harlequin
        if ax < 110.0 and az < 70.0:
            return SAWDUST
        if -226.0 < x < -150.0 and az < 25.0:
            return (PAVE, "#e4d6ca")[(i // 2 + j // 2) % 2]
        if x < -226.0 and az < 11.0:
            return (COBBLE, COBBLE2)[(i // 3) % 2]
        if x < -226.0 and az < 53.0:
            return PAVE
        if abs(az - MIDWAY_Z) < 7.0 and -318.0 < x < -134.0:
            return SAWDUST
        if x > 150.0 and az < 24.0:
            return (SAWDUST2, "#d8b878")[(i // 4 + j // 3) % 2]
        for key in ("wheel", "helter", "fire", "cook", "pool", "gallopers", "chairs"):
            if key in ("wheel", "helter"):
                cx, cz = WHEEL if key == "wheel" else HELTER
                if abs(x - cx) < 27.0 and abs(z - cz) < 22.0:
                    return (("#f4c0c8", CREAM) if key == "wheel" else ("#a8dcd4", CREAM))[(i // 2 + j // 2) % 2]
        for lane in LANES:
            if rails.distance_to(lane, x, z) < 8.0:
                return "#c8ac80"
        if _on_walk(x, z):
            return SAWDUST
        # mown in bands, a shade lighter every other step up
        return GRASS2 if int(h) % 2 else GRASS

    land.colour(paint)
    return land


def _halt_specs():
    return [(lane, _d_at(x) / TOTAL, side, name, stage, roof) for lane, x, side, name, stage, roof in HALTS]


# ================================================================ helpers
FACE_YAW = {"z+": 0.002, "z-": math.pi + 0.002, "x+": math.pi / 2.0 + 0.002, "x-": -math.pi / 2.0 + 0.002}
FACE_OUT = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}


def _panel(b: ArenaArea, x: float, y: float, z: float, w: float, h: float, facing: str, decal: str,
           colour: str = "#ffffff", neon: bool = False, sticker: bool = False) -> None:
    """A painted face, a thin sheet turned to face out (``sticker``: only
    the paint shows, no board behind it)."""
    ox, oz = FACE_OUT[facing]
    b.box([x + ox * 0.08, y, z + oz * 0.08], [w, h, 0.12], colour, r=[0.0, FACE_YAW[facing], 0.0], collide=False,
          material="neon" if neon else "", decal=decal, alpha=-1.0 if sticker else 1.0)


def _text(b: ArenaArea, x: float, y: float, z: float, w: float, h: float, facing: str, text: str, bg: str, fg: str,
          neon: bool = False) -> None:
    _panel(b, x, y, z, w, h, facing, sign_decal(text, bg, fg, w / h), bg, neon=neon)


def _letters(b: ArenaArea, x: float, y: float, z: float, text: str, h: float, facing: str, depth: float = 0.4) -> None:
    """A name in gilt letters, one little board to each: the same letters all
    over the circus, so that they are painted once."""
    letters(b, x, y, z, text, h, INK, "#ffe08a", facing, depth=depth, pitch=h * 0.66)


def _poster(b: ArenaArea, x: float, y: float, z: float, facing: str, which: int, w: float = 4.4, h: float = 6.0) -> None:
    _panel(b, x, y, z, w, h, facing, "ct_poster%d" % (which % 6 + 1))


def _canvas(b: ArenaArea, ring, crown, profile, colours, thick: float = 0.5, close: bool = True) -> None:
    """Canvas stretched from an eave to a crown, gore by gore: ``ring`` is
    the eave's points and ``crown`` where each is laced to at the top;
    ``profile`` [(how far up the gore, height), ...] gives it its sag.
    Every gore is a strip of panels, each turned to lie along it; every
    other one a hair higher, so neighbours never share a plane."""
    n = len(ring)
    for k in range(n if close else n - 1):
        b0, b1, t0, t1 = ring[k], ring[(k + 1) % n], crown[k], crown[(k + 1) % n]
        lift = 0.14 * (k % 2)
        for (s0, y0), (s1, y1) in zip(profile, profile[1:]):
            l0 = (b0[0] + (t0[0] - b0[0]) * s0, b0[1] + (t0[1] - b0[1]) * s0)
            r0 = (b1[0] + (t1[0] - b1[0]) * s0, b1[1] + (t1[1] - b1[1]) * s0)
            l1 = (b0[0] + (t0[0] - b0[0]) * s1, b0[1] + (t0[1] - b0[1]) * s1)
            r1 = (b1[0] + (t1[0] - b1[0]) * s1, b1[1] + (t1[1] - b1[1]) * s1)
            ax, az, cx, cz = (l0[0] + r0[0]) / 2.0, (l0[1] + r0[1]) / 2.0, (l1[0] + r1[0]) / 2.0, (l1[1] + r1[1]) / 2.0
            run = math.hypot(cx - ax, cz - az) or 0.01
            ux, uz = (cx - ax) / run, (cz - az) / run
            w = abs((r0[0] - l0[0]) * uz - (r0[1] - l0[1]) * ux)
            b.box([(ax + cx) / 2.0, (y0 + y1) / 2.0 + lift, (az + cz) / 2.0],
                  [w + 0.12, thick, math.hypot(run, y1 - y0) + 0.35], colours[k % len(colours)],
                  r=[-math.atan2(y1 - y0, run), math.atan2(ux, uz), 0.0], collide=False)


def _pavilion(b: ArenaArea, area, y0: float, y1: float, colours, gores: int = 3, over: float = 1.2, sag: float = 0.3,
              rows: int = 3) -> None:
    """A small tent's roof over a rectangle: a hipped top drawn up to a
    point (or a ridge along its long side), striped."""
    x0, x1, z0, z1 = area[0] - over, area[1] + over, area[2] - over, area[3] + over
    cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    lx, lz = (x1 - x0) / 2.0, (z1 - z0) / 2.0
    ridge = max(0.0, lx - lz), max(0.0, lz - lx)
    ring, crown = [], []
    corners = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    for k in range(4):
        (ax, az), (bx, bz) = corners[k], corners[(k + 1) % 4]
        n = max(1, int(round(gores * math.hypot(bx - ax, bz - az) / (2.0 * min(lx, lz)))))
        n += (n % 2 == 1) * (k % 2 == 0) * 0
        for i in range(n):
            f = i / float(n)
            px, pz = ax + (bx - ax) * f, az + (bz - az) * f
            ring.append((px, pz))
            crown.append((cx + max(-ridge[0], min(ridge[0], px - cx)), cz + max(-ridge[1], min(ridge[1], pz - cz))))
    if len(ring) % 2:
        # an even number of gores, or two of a colour would meet
        ring.append(((ring[-1][0] + ring[0][0]) / 2.0, (ring[-1][1] + ring[0][1]) / 2.0))
        crown.append(crown[-1])
    prof = [(i / float(rows), y0 + (y1 - y0) * (i / float(rows) - sag * math.sin(math.pi * i / float(rows)) * 0.5))
            for i in range(rows + 1)]
    _canvas(b, ring, crown, prof, colours, thick=0.35)


def _striped(b: ArenaArea, axis: str, at: float, t: float, lo: float, hi: float, y0: float, y1: float, colours,
             width: float = 4.8, holes=()) -> None:
    """A canvas wall in upright stripes, with openings (start, end, bottom,
    top) cut through it."""
    n = max(1, int(round((hi - lo) / width)))
    w = (hi - lo) / n
    for k in range(n):
        a, c = lo + k * w, lo + (k + 1) * w
        holed_wall(b, axis, at, t, a, c, y0, y1, colours[k % len(colours)],
                   holes=[h for h in holes if h[0] < c - 1e-6 and h[1] > a + 1e-6])


def _gantry(b: ArenaArea, axis: str, near: float, far: float, lo: float, hi: float, y0: float, y1: float,
            colour: str = PLANK, rail: str = GOLD, rise: float = 1.25) -> None:
    """Hung steps with nothing under them: treads as thick as they rise, a
    baluster every third one, the handrails slung between."""
    n = max(1, int(math.ceil(abs(y1 - y0) / rise - 1e-6)))
    dy, run = (y1 - y0) / n, (far - near) / n
    for i in range(n):
        a, c = near + run * i, near + run * (i + 1)
        y = y0 + dy * (i + 1) if dy > 0 else y0 + dy * i
        mid = (a + c) / 2.0
        size = [abs(run), abs(dy) + 0.1, hi - lo] if axis == "x" else [hi - lo, abs(dy) + 0.1, abs(run)]
        at = [mid, y - size[1] / 2.0, (lo + hi) / 2.0] if axis == "x" else [(lo + hi) / 2.0, y - size[1] / 2.0, mid]
        b.box(at, size, colour)
        if i % 3 == 1:
            for e in (lo + 0.2, hi - 0.2):
                p = [mid, y + 1.5, e] if axis == "x" else [e, y + 1.5, mid]
                b.box(p, [0.3, 3.0, 0.3], rail)
    length = math.hypot(far - near, y1 - y0)
    pitch = math.atan2(y1 - y0, abs(far - near))
    yaw = (math.pi / 2.0 if far > near else -math.pi / 2.0) if axis == "x" else (0.0 if far > near else math.pi)
    for e in (lo + 0.2, hi - 0.2):
        p = [(near + far) / 2.0, (y0 + y1) / 2.0 + 3.4, e] if axis == "x" else [e, (y0 + y1) / 2.0 + 3.4, (near + far) / 2.0]
        b.box(p, [0.24, 0.24, length], rail, r=[-pitch, yaw + 0.002, 0.0], collide=False)


def _rail(b: ArenaArea, axis: str, at: float, lo: float, hi: float, y: float, colour: str = GOLD, h: float = 2.6,
          every: float = 5.0, bar: str = RED) -> None:
    """A balustrade: posts with a bar along the top and one half way."""
    n = max(1, int(round((hi - lo) / every)))
    for k in range(n + 1):
        u = lo + 0.2 + (hi - lo - 0.4) * k / n
        b.box([u, y + h / 2.0, at] if axis == "x" else [at, y + h / 2.0, u], [0.4, h, 0.4], colour)
    for f in (0.5, 1.0):
        size = [hi - lo, 0.3, 0.3] if axis == "x" else [0.3, 0.3, hi - lo]
        mid = (lo + hi) / 2.0
        b.box([mid, y + h * f + 0.1 * f, at] if axis == "x" else [at, y + h * f + 0.1 * f, mid], size, bar)


def _bulbs(a, q, n: int = 12, sag: float = 1.6) -> None:
    """A string of bulbs from one point to another (the client's: they
    chase)."""
    RIGS["bulbs"].append((a, q, n, sag))


def _bunting(a, q, n: int = 12, sag: float = 1.8, size: float = 1.2) -> None:
    RIGS["bunting"].append((a, q, n, sag, size))


def _flag(x: float, y: float, z: float, colour: int = 0, size: float = 1.0) -> None:
    RIGS["flags"].append((x, y, z, colour, size))


def _folk(role: str, x: float, y: float, z: float, yaw: float = 0.0, **kw) -> None:
    RIGS["folk"].append((role, x, y, z, yaw, kw))


def _wheel_pair(b: ArenaArea, x: float, z: float, along: str, y: float, half: float, r: float = 2.0,
                rim: str = RED_DARK) -> None:
    """A pair of sunburst wheels either side of a wagon."""
    for side in (-1.0, 1.0):
        if along == "x":
            b.cyl([x, y + r, z + side * half], [r * 2.0, 0.5, r * 2.0], rim, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
            _panel(b, x, y + r, z + side * (half + 0.24), r * 1.86, r * 1.86, "z+" if side > 0 else "z-", "ct_wheel",
                   sticker=True)
        else:
            b.cyl([x + side * half, y + r, z], [r * 2.0, 0.5, r * 2.0], rim, r=[0.0, 0.0, math.pi / 2.0], collide=False)
            _panel(b, x + side * (half + 0.24), y + r, z, r * 1.86, r * 1.86, "x+" if side > 0 else "x-", "ct_wheel",
                   sticker=True)


def _wagon(b: ArenaArea, x: float, z: float, along: str, y: float, kind: str, body: str, trim: str = GOLD,
           length: float = 15.0, label: str = "") -> None:
    """A circus wagon on sunburst wheels.  ``kind``: "cage" (bars down both
    sides, straw on its floor), "gilt" (carved and gilded, a painted panel
    each side) or "home" (a living wagon: windows, a stove pipe, a bowed
    roof)."""
    w = 6.4

    def put(u, yy, v, lu, h, lv, c, **kw):
        if along == "x":
            b.box([x + u, y + yy, z + v], [lu, h, lv], c, **kw)
        else:
            b.box([x + v, y + yy, z + u], [lv, h, lu], c, **kw)
    put(0.0, 1.35, 0.0, length - 1.0, 1.7, w - 1.8, INK)
    for end in (-1.0, 1.0):
        u = end * (length / 2.0 - 2.8)
        _wheel_pair(b, x + (u if along == "x" else 0.0), z + (0.0 if along == "x" else u), along, y, w / 2.0 - 0.3)
    put(0.0, 2.5, 0.0, length, 0.7, w, trim)
    if kind == "cage":
        put(0.0, 3.0, 0.0, length - 0.8, 0.3, w - 0.6, STRAW)
        for end in (-1.0, 1.0):
            put(end * (length / 2.0 - 0.5), 5.5, 0.0, 1.0, 5.3, w - 0.1, body)
        n = int((length - 2.0) / 1.5)
        for side in (-1.0, 1.0):
            for k in range(n):
                put(-length / 2.0 + 1.75 + k * (length - 3.5) / (n - 1), 5.5, side * (w / 2.0 - 0.3), 0.22, 5.3, 0.22, trim,
                    material="metal")
        put(0.0, 8.5, 0.0, length + 0.6, 0.8, w + 0.6, body)
        put(0.0, 9.2, 0.0, length - 2.0, 0.7, w - 1.6, trim)
    elif kind == "gilt":
        put(0.0, 5.6, 0.0, length - 0.8, 5.5, w - 0.4, body)
        put(0.0, 8.7, 0.0, length + 0.8, 0.8, w + 0.8, trim)
        for end in (-1.0, 1.0):
            put(end * (length / 2.0 - 0.6), 5.6, 0.0, 1.3, 5.6, w + 0.2, trim)
            put(end * (length / 2.0 - 0.6), 9.7, 0.0, 1.6, 1.4, 1.6, trim)
        for side in (-1.0, 1.0):
            v = side * (w / 2.0 - 0.2)
            facing = ("z+" if side > 0 else "z-") if along == "x" else ("x+" if side > 0 else "x-")
            _panel(b, x + (0.0 if along == "x" else v), y + 5.6, z + (v if along == "x" else 0.0), length - 3.6, 4.6, facing,
                   "ct_gilt")
    else:
        put(0.0, 5.3, 0.0, length - 1.0, 5.0, w - 0.6, body)
        for k, (lift, inset) in enumerate(((8.1, 0.0), (8.7, 1.6), (9.2, 3.4))):
            put(0.0, lift, 0.0, length + 1.0 - k * 0.6, 0.6, w + 0.6 - inset, trim if k % 2 == 0 else CREAM)
        for side in (-1.0, 1.0):
            v = side * (w / 2.0 - 0.3)
            for u in (-length * 0.24, length * 0.24):
                put(u, 5.9, v + side * 0.06, 2.6, 2.2, 0.24, "#ffe09a", material="neon", collide=False)
                put(u, 4.5, v + side * 0.4, 3.2, 0.5, 0.8, RED)
        u = length * 0.32
        px, pz = (x + u, z) if along == "x" else (x, z + u)
        b.box([px, y + 10.4, pz], [0.8, 2.4, 0.8], INK)
        RIGS["smoke"].append((px, y + 11.8, pz, 0.25, 9.0))
    if label:
        for side in (-1.0, 1.0):
            v = side * (w / 2.0 + 0.32)
            facing = ("z+" if side > 0 else "z-") if along == "x" else ("x+" if side > 0 else "x-")
            _text(b, x + (0.0 if along == "x" else v), y + 8.55, z + (v if along == "x" else 0.0), length * 0.7, 1.0,
                  facing, label, INK, GOLD)
    hl, hw = (length / 2.0 + 1.0, w / 2.0 + 1.0) if along == "x" else (w / 2.0 + 1.0, length / 2.0 + 1.0)
    _keep(rect(x - hl, x + hl, z - hw, z + hw))


def _tub(b: ArenaArea, x: float, z: float, y: float, r: float = 3.0, h: float = 2.0, colour: str = RED) -> None:
    """An animal's tub: painted, a gold rim, a star on its lid."""
    b.cyl([x, y + h / 2.0, z], [r * 2.0, h, r * 2.0], colour)
    b.cyl([x, y + h - 0.14, z], [r * 2.0 + 0.4, 0.36, r * 2.0 + 0.4], GOLD)
    b.cyl([x, y + 0.2, z], [r * 2.0 + 0.3, 0.4, r * 2.0 + 0.3], CREAM, collide=False)


def _lamp(b: ArenaArea, x: float, z: float, y: float, h: float = 10.0, colour: str = TEAL) -> None:
    """A fairground lamp standard: a globe on a striped pole, two smaller
    ones on its arms."""
    b.box([x, y + 0.4, z], [1.8, 0.8, 1.8], GOLD_DARK)
    b.cyl([x, y + h / 2.0 + 0.4, z], [0.6, h - 0.8, 0.6], colour)
    b.box([x, y + h - 1.0, z], [4.6, 0.3, 0.3], GOLD)
    b.sphere([x, y + h + 0.8, z], [1.9, 1.9, 1.9], BULB, material="neon", collide=False)
    for s in (-2.2, 2.2):
        b.sphere([x + s, y + h - 0.2, z], [1.2, 1.2, 1.2], (PINK, "#8fe8ff")[s > 0], material="neon", collide=False)
    _keep(rect(x - 1.5, x + 1.5, z - 1.5, z + 1.5))


def _blossom(b: ArenaArea, x: float, z: float, y: float, s: float = 1.0, k: int = 0) -> None:
    """A tree in blossom, as pink and lilac as the sky: candy floss on a
    stick."""
    b.box([x, y + 6.6 * s, z], [1.3 * s, 13.2 * s, 1.3 * s], "#8a6248")
    tones = ((PINK, "#ffb0cc", "#ffd0e0"), (LILAC, "#c4a8f0", "#e0d0ff"), ("#ff9a8a", "#ffb8a0", "#ffd8c0"))[k % 3]
    for i, (dx, dy, dz, w, h) in enumerate(((0.0, 11.0, 0.0, 9.0, 6.0), (1.8, 13.8, 0.8, 6.4, 4.4), (-1.6, 13.0, -1.2, 5.4, 4.6),
                                            (0.4, 16.0, 0.0, 3.6, 2.8))):
        b.box([x + dx * s, y + dy * s, z + dz * s], [w * s, h * s, w * s], tones[i % 3], collide=False,
              r=[0.0, 0.35 * i + k, 0.0])
    _keep(rect(x - 2.5, x + 2.5, z - 2.5, z + 2.5))


# =================================================================== build
RIG_LISTS = ("bulbs", "bunting", "flags", "folk", "smoke", "crowd", "lamps", "beasts", "balloons", "one")


def build(b: ArenaArea) -> None:
    rng = random.Random(0xC1C5)
    del KEEP[:]
    for store in (BASES, RIGS, PADS):
        store.clear()
    for key in RIG_LISTS:
        RIGS[key] = []
    land = _land()
    PADS["land"] = land
    b.extra.update({
        "accent": GOLD, "twist": "elephant",
        "lanes": {"a": world_lane(b, LANE_A, YS), "b": world_lane(b, LANE_B, YS)},
        "names": {"a": "the Menagerie line", "b": "the Midway line"},
        "elephant": {}, "springs": [], "cannons": [],
    })
    ground(b, GROUND, soil="#7a5a44")
    land.build(b, GRASS)
    for lane, path in LANE_OF.items():
        lay_piece(b, path, YS, rise=0.0 if lane == "a" else 0.006, ballast="#a89078", sleeper="#7a4a34", rail="#c8ccd6")
    _understage(b)
    _courts(b)
    _big_top(b)
    _inside(b)
    _bank(b, land, "x-", "#ffb0cc", [rect(-400.0, -376.0, -36.0, 36.0)])
    _town(b, rng)
    _promenade(b)
    _railway(b, land, rng)
    _siding(b, land, rng)
    _menagerie(b, land)
    _big_wheel(b)
    _water_circus(b)
    _balloon_field(b)
    _fire_station(b)
    _midway(b, land)
    _helter_skelter(b)
    _sideshow(b)
    _gallopers(b)
    _mirrors(b)
    _swing_chairs(b)
    _cookhouse(b)
    _camps(b, land)
    _back_yard(b, land)
    _barn(b)
    _planting(b, land, rng)
    _edge(b, land, rng)
    _rigs(b, land)
    _marks(b)


# ============================================================== understage
def _flat(b: ArenaArea, x: float, y: float, z: float, w: float, d: float, decal: str, turn: float = 0.0,
          colour: str = "#ffffff", sticker: bool = True) -> None:
    """Something painted on a floor: a sheet lying face up (its top edge to
    the north, turned by ``turn``)."""
    b.box([x, y, z], [w, d, 0.04], colour, r=[-math.pi / 2.0, turn + 0.002, 0.0], collide=False, decal=decal,
          alpha=-1.0 if sticker else 1.0)


def _pole(b: ArenaArea, x: float, z: float, y0: float, y1: float, r: float = 0.9, collide: bool = True) -> None:
    """A pole painted like a barber's, in lengths."""
    n = max(1, int(round((y1 - y0) / 9.0)))
    h = (y1 - y0) / n
    for k in range(n):
        part = b.cyl([x, y0 + h * (k + 0.5), z], [r * 2.0, h, r * 2.0], CREAM, collide=collide, decal="ct_barber")
        part["dw"] = 1


def _round(b: ArenaArea, x: float, z: float, r: float, top: float, thick: float, colour: str, step: float = 2.0,
           **kw) -> None:
    """A round deck built the way everything else here is, out of blocks: a
    row at a time, each as long as the circle is wide there."""
    n = max(2, int(round(r / step)))
    d = r / n
    rows = [round(math.sqrt(max(0.0, r * r - ((k + 0.5) * d) ** 2)) / 0.5) * 0.5 for k in range(n)]
    k = 0
    while k < n:
        # (rows of one length are one block)
        j = k
        while j + 1 < n and rows[j + 1] == rows[k]:
            j += 1
        for lo, hi in (((-(j + 1) * d, (j + 1) * d),) if k == 0 else ((k * d, (j + 1) * d), (-(j + 1) * d, -k * d))):
            slab(b, rect(x - rows[k], x + rows[k], z + lo, z + hi), top, thick, colour, **kw)
        k = j + 1


def _handrail(b: ArenaArea, near: float, far: float, at: float, y0: float, y1: float, colour: str = GOLD,
              bar: str = RED, every: float = 4.0) -> None:
    """The rail up the open side of a flight running along x: balusters
    standing on its treads and a bar slung along them."""
    n = max(1, int(round(abs(far - near) / every)))
    for k in range(n + 1):
        f = (k + 0.5) / (n + 1)
        x = near + (far - near) * f
        y = y0 + (y1 - y0) * f
        b.box([x, y + 1.7, at], [0.5, 3.4, 0.5], colour)
    pitch = math.atan2(y1 - y0, abs(far - near))
    yaw = math.pi / 2.0 if far > near else -math.pi / 2.0
    b.box([(near + far) / 2.0, (y0 + y1) / 2.0 + 3.5, at], [0.5, 0.4, math.hypot(far - near, y1 - y0) - 1.0], bar,
          r=[-pitch, yaw + 0.002, 0.0], collide=False)


def _understage(b: ArenaArea) -> None:
    """The hollow of Circus Hill, under the ring: the performers' passage
    from court to court with the trap stairs at both ends of the ring and the
    two star traps between them; along its north side the lions' parlour,
    the prop store, the wardrobe and Marguerite's dressing room; along its
    south side the Tunnel of Love."""
    x0, x1, z0, z1 = BASTION
    c0, c1 = CANAL
    ix0, ix1 = x0 + 3.0, x1 - 3.0
    # ---- floors: planks down the passage, a colour to each room
    for k in range(18):
        a = ix0 + k * (ix1 - ix0) / 18.0
        c = ix0 + (k + 1) * (ix1 - ix0) / 18.0
        slab(b, rect(a, c, -14.0, 14.0), UNDER, UNDER, (PLANK, PLANK2)[k % 2], studs=True)
    for a, c, colour in ((ix0, -61.0, "#c89a5a"), (-61.0, -9.0, "#8a5a9a"), (-9.0, 61.0, "#e86a8a"),
                         (61.0, ix1, "#4aa8a0")):
        slab(b, rect(a, c, -44.0, -14.0), UNDER, UNDER, colour, studs=True)
    for k in range(22):
        a, c = ix0 + k * (ix1 - ix0) / 22.0, ix0 + (k + 1) * (ix1 - ix0) / 22.0
        for j, (za, zb) in enumerate(((31.0, 37.5), (37.5, 44.0))):
            slab(b, rect(a, c, za, zb), UNDER, UNDER, (PINK, "#ffd6e4")[(k + j) % 2], studs=True)
    for za, zb in ((14.0, c0), (c1, 31.0)):
        slab(b, rect(ix0, ix1, za, zb), UNDER + 0.7, UNDER + 0.7, GOLD)
    slab(b, rect(ix0, ix1, c0, c1), 0.12, 0.12, "#1f8fa8")
    b.box([0.0, 0.4, (c0 + c1) / 2.0], [ix1 - ix0, 0.36, c1 - c0], "#4ad0e0", collide=False, material="glass", alpha=0.55)
    # ---- the end walls (the courts' fronts) and the long ones
    for side in (-1.0, 1.0):
        holed_wall(b, "z", side * 108.5, 3.0, z0, z1, 0.0, TOP, (BRICK if side < 0 else "#3f9c94"),
                   holes=[(-33.0, -21.0, -1.0, 11.0), (-12.0, 12.0, -1.0, 12.0), (c0, c1, -1.0, 11.4)])
        for a, c in ((-33.0, -21.0), (-12.0, 12.0)):
            slab(b, rect(side * 107.0, side * 110.0, a, c), UNDER, UNDER, GOLD_DARK)
        slab(b, rect(side * 107.0, side * 110.0, c0, c1), 0.12, 0.12, "#1f8fa8")
        b.box([side * 108.5, 0.4, (c0 + c1) / 2.0], [3.0, 0.36, c1 - c0], "#4ad0e0", collide=False, material="glass",
              alpha=0.55)
        wall_z = side * 44.5
        for k in range(12):
            a, c = ix0 + k * (ix1 - ix0) / 12.0, ix0 + (k + 1) * (ix1 - ix0) / 12.0
            b.box([(a + c) / 2.0, (UNDER + CEIL) / 2.0, wall_z], [c - a, CEIL - UNDER, 1.0],
                  (("#5a3a6a", "#6a4478") if side < 0 else ("#c85a8a", "#d86a98"))[k % 2])
    # ---- the ring's floor over it all, open over the stairs and the traps
    wells = [rect(s * STAIR_IN[0], s * STAIR_IN[1], -5.5, 5.5) for s in (-1.0, 1.0)]
    wells += [rect(t - 4.0, t + 4.0, -4.0, 4.0) for t in TRAPS]
    plate(b, carve(rect(ix0, ix1, z0, z1), wells), TOP, TOP - CEIL, SAWDUST, studs=True)
    # ---- the trap stairs
    for s in (-1.0, 1.0):
        flight(b, "x", s * STAIR_IN[2], s * STAIR_IN[0], -5.5, 5.5, UNDER, TOP, RED_DARK, fill=UNDER, lights=GOLD)
    # ---- the star traps: a lid each in the ring's floor (switched off for
    # a moment as somebody is thrown up through it), and under it the sprung
    # board between its guides
    for k, t in enumerate(TRAPS):
        with b.detached() as lid:
            b.box([t, TOP - 0.6, 0.0], [8.0, 1.2, 8.0], RED)
            _flat(b, t, TOP + 0.03, 0.0, 7.8, 7.8, "ct_startrap", sticker=False)
        b.dynamic("trap%d" % k, lid, on=True, group="trap")
        b.box([t, UNDER + 0.5, 0.0], [7.4, 1.0, 7.4], INK)
        b.box([t, UNDER + 1.1, 0.0], [6.4, 0.2, 6.4], RED)
        _flat(b, t, UNDER + 1.23, 0.0, 6.2, 6.2, "ct_startrap", sticker=False)
        for dx in (-4.3, 4.3):
            for dz in (-4.3, 4.3):
                b.box([t + dx, (UNDER + CEIL) / 2.0, dz], [0.8, CEIL - UNDER, 0.8], GOLD_DARK)
        for dz in (-4.3, 4.3):
            b.box([t, CEIL - 0.5, dz], [7.8, 0.8, 0.6], PLANK2)
        b.extra["springs"].append({"p": b.at(t, UNDER + 1.2, 0.0), "r": 3.2, "v": 55.0, "kind": "trap",
                                   "lid": "trap%d" % k, "floor": TOP})
        RIGS["one"].append(("ct_trapgear", t, UNDER, 0.0, 0.0, {"seed": k, "top": round(CEIL - UNDER, 2)}))
    # ---- partitions: the north rooms behind a panelled wall, doors through
    doors = [(-88.0, -78.0), (-42.0, -32.0), (32.0, 42.0), (78.0, 88.0)]
    holed_wall(b, "x", -14.5, 1.0, ix0, ix1, UNDER, CEIL, "#7a4a3a", holes=[(a, c, 0.0, 10.0) for a, c in doors])
    for a, c in doors:
        for u in (a - 0.5, c + 0.5):
            b.box([u, UNDER + 4.75, -13.75], [1.0, 9.5, 0.5], GOLD)
        b.box([(a + c) / 2.0, 10.5, -13.75], [c - a + 3.0, 1.0, 0.5], GOLD)
    for x in (-61.0, -9.0, 61.0):
        holed_wall(b, "z", x, 1.0, -44.0, -15.0, UNDER, CEIL, "#8a5444", holes=[(-32.0, -23.0, 0.0, 9.5)])
    # ---- the arcade along the canal: gilded columns under a beam
    for z in (14.5, 30.5):
        for k in range(9):
            x = -100.0 + k * 25.0
            b.box([x, (UNDER + 0.7 + CEIL) / 2.0, z], [1.6, CEIL - UNDER - 0.7, 1.0], CREAM)
            b.box([x, UNDER + 1.4, z], [2.4, 1.4, 1.02 if z < 20 else 1.03], RED)
            b.box([x, CEIL - 1.0, z], [3.0, 2.0, 1.04 if z < 20 else 1.05], GOLD, collide=False)
    # ---- timbers across the ceiling, and the lights
    for k in range(10):
        x = -99.0 + k * 22.0
        if min(abs(abs(x) - 54.0), abs(abs(x) - 20.0)) > 11.0:
            b.box([x, CEIL - 0.45, 0.0], [1.4, 0.9, 27.0], PLANK2, collide=False)
    for x in (-92.0, -70.0, 0.0, 70.0, 92.0):
        strip_light(b, x, 0.0, CEIL, 16.0, "x", WARM)
    for x, w in ((-84.0, 34.0), (-35.0, 40.0), (26.0, 56.0), (84.0, 34.0)):
        strip_light(b, x, -29.0, CEIL, w, "x", ("#ffe2a0", "#e8c8ff", "#ffd0dc", "#bff4ee")[int((x + 84) // 46) % 4])
    for k in range(7):
        strip_light(b, -90.0 + k * 30.0, 38.0, CEIL, 12.0, "x", "#ff9ac8")
        strip_light(b, -90.0 + k * 30.0, (c0 + c1) / 2.0, CEIL, 9.0, "x", "#9ae8ff" if k % 2 else "#ff9ac8")


# ================================================================== courts
def _courts(b: ArenaArea) -> None:
    """The two courts sunk into the hill's west and east ends, the
    understage's doors in the wall between them: a grand stair up either
    side to the tent, and the swan boats' basin."""
    c0, c1 = CANAL
    for side in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            lo, hi = sorted((sz * FLANK[0], sz * FLANK[1]))
            flight(b, "x", side * 147.0, side * 110.0, lo, hi, UNDER, TOP, CREAM if side < 0 else "#e8dcc8", fill=UNDER,
                   lights=GOLD)
            _handrail(b, side * 146.0, side * 111.0, sz * (FLANK[0] + 0.35), UNDER, TOP)
            b.box([side * 148.2, UNDER + 2.6, sz * (FLANK[0] + 0.6)], [2.2, 5.2, 2.2], RED)
            b.sphere([side * 148.2, UNDER + 6.2, sz * (FLANK[0] + 0.6)], [2.6, 2.6, 2.6], GOLD)
        # the basin's floor, its water and the kerb round it
        x0, x1 = sorted((side * 110.0, side * 135.0))
        slab(b, rect(x0, x1, c0, c1), 0.12, 0.12, "#1f8fa8")
        b.box([(x0 + x1) / 2.0, 0.4, (c0 + c1) / 2.0], [x1 - x0, 0.36, c1 - c0], "#4ad0e0", collide=False,
              material="glass", alpha=0.55)
        end = side * 134.4
        for area in (rect(x0, x1, c0, c0 + 1.2), rect(x0, x1, c1 - 1.2, c1),
                     rect(end - 0.6, end + 0.6, c0 + 1.2, c1 - 1.2)):
            slab(b, area, UNDER + 0.7, UNDER + 0.58, GOLD if side < 0 else PINK)
        _facade(b, side)


def _facade(b: ArenaArea, side: float) -> None:
    """The front of the hill over a court: doors framed in gold, a sunburst
    over the middle ones, a balustrade along the terrace."""
    f = "x-" if side < 0 else "x+"
    x = side * 110.0
    c0, c1 = CANAL

    def proud(z0: float, z1: float, y0: float, y1: float, out: float, colour: str, **kw) -> None:
        b.box([x + side * out / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0], [out, y1 - y0, z1 - z0], colour, **kw)
    # the frames
    for z0, z1, top, colour in ((-33.0, -21.0, 11.0, TEAL if side < 0 else RED), (-12.0, 12.0, 12.0, GOLD),
                                (c0, c1, 11.4, PINK)):
        proud(z0 - 1.4, z0, UNDER, top + 1.4, 0.9, colour)
        proud(z1, z1 + 1.4, UNDER, top + 1.4, 0.9, colour)
        proud(z0, z1, top, top + 1.4, 0.9, colour)
    # pilasters and the cornice along the terrace's edge
    for z in (-35.4, -17.0, 13.5, 33.4):
        proud(z - 0.7, z + 0.7, UNDER, 14.2, 0.5, CREAM)
    proud(-FLANK[0], FLANK[0], 14.6, 16.0, 1.2, CREAM)
    proud(-FLANK[0], FLANK[0], 14.2, 14.6, 0.7, GOLD)
    _letters(b, x + side * 0.02, 13.55, -27.0, "LIONS", 1.5, f, depth=0.6)
    # the balustrade
    for z0, z1 in ((-35.6, -12.6), (12.6, 35.6)):
        _rail(b, "z", x - side * 0.4, z0, z1, TOP, colour=CREAM, h=3.0, bar=RED)
    # the sunburst over the great doors, its name across it
    for k in range(8):
        y0, y1 = 15.6 * k / 8.0, 15.6 * (k + 1) / 8.0
        w = 2.0 * math.sqrt(max(0.0, 15.8 ** 2 - y0 ** 2))
        b.box([x - side * 1.0, TOP + (y0 + y1) / 2.0, 0.0], [0.5, y1 - y0, w], NAVY if side < 0 else PLUM)
    for k in range(13):
        a = math.pi * (k + 0.5) / 13.0
        r = 14.6 if k % 2 else 17.0
        b.box([x - side * (0.66 - 0.03 * (k % 2)), TOP + math.sin(a) * r / 2.0, -math.cos(a) * r / 2.0], [0.3, r, 2.2],
              (GOLD, "#ffe08a")[k % 2], r=[a - math.pi / 2.0, 0.0, 0.0], collide=False)
        b.sphere([x - side * 0.6, TOP + math.sin(a) * (r + 0.6), -math.cos(a) * (r + 0.6)], [1.5, 1.5, 1.5],
                 (RED, TEAL)[k % 2], collide=False, r=[0.0, 0.01, 0.0])
    b.box([x - side * 0.6, TOP + 2.4, 0.0], [1.0, 4.8, 24.0], INK)
    _letters(b, x - side * 0.1, TOP + 2.5, 0.0, "BIG TOP" if side < 0 else "ARTISTES", 3.8, f)
    b.box([x - side * 0.6, TOP + 5.2, 0.0], [1.4, 0.8, 25.0], GOLD)
    RIGS["one"].append(("ct_facadebulbs", x + side * 0.6, TOP, 0.0, 0.0, {"side": side}))
    RIGS["one"].append(("ct_heartsign", x + side * 0.7, 13.4, (c0 + c1) / 2.0, 0.0, {"side": side}))


# ================================================================= the tent
def _eave_ring():
    """The Big Top's eave, corner by corner, a point to every gore."""
    corners = [(-TENT_CX, -TENT_Z, 8), (TENT_CX, -TENT_Z, 4), (TENT_X, -TENT_CZ, 4), (TENT_X, TENT_CZ, 4),
               (TENT_CX, TENT_Z, 8), (-TENT_CX, TENT_Z, 4), (-TENT_X, TENT_CZ, 4), (-TENT_X, -TENT_CZ, 4)]
    out = []
    for k, (x0, z0, n) in enumerate(corners):
        x1, z1, _n = corners[(k + 1) % len(corners)]
        out += [(x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * i / n) for i in range(n)]
    return out


CROWN = (0.435, 0.14)                           # the crown's ring, as a share of the eave's x and z


def _sag(s: float) -> float:
    """The canvas's height ``s`` of the way up a gore."""
    return EAVE + (CREST - EAVE) * s ** 1.38


def _canvas_y(x: float, z: float) -> float:
    """How high the canvas hangs over a spot in the tent."""
    lo, hi = 0.0, 1.0
    for _ in range(24):
        s = (lo + hi) / 2.0
        ex, ez = abs(x) / (1.0 - (1.0 - CROWN[0]) * s), abs(z) / (1.0 - (1.0 - CROWN[1]) * s)
        if max(ex / TENT_X, ez / TENT_Z, (ex + ez) / (TENT_X + TENT_CZ)) < 1.0:
            lo = s
        else:
            hi = s
    return _sag(lo)


def _big_top(b: ArenaArea) -> None:
    """The Big Top itself: forty gores of red and cream from the eave to the
    crown, two king poles up through it, walls laced round it, and at each
    corner the canvas drawn back for a line to roll in or out."""
    ring = _eave_ring()
    crown = [(x * CROWN[0], z * CROWN[1]) for x, z in ring]
    prof = [(s, _sag(s)) for s in (0.0, 0.14, 0.3, 0.47, 0.64, 0.82, 1.0)]
    _canvas(b, ring, crown, prof, (RED, CREAM), thick=0.6)
    # the crown's hoop, open to the sky between the poles
    for k, ((x0, z0), (x1, z1)) in enumerate(zip(crown, crown[1:] + crown[:1])):
        b.box([(x0 + x1) / 2.0, CREST + 0.2, (z0 + z1) / 2.0], [1.4 + 0.1 * (k % 2), 1.4 + 0.1 * (k % 2), math.hypot(x1 - x0, z1 - z0) + 0.8],
              GOLD, r=[0.0, math.atan2(x1 - x0, z1 - z0) + 0.002, 0.0], collide=False)
    # the scallops hanging along the eave, and the bead over them
    for k, ((x0, z0), (x1, z1)) in enumerate(zip(ring, ring[1:] + ring[:1])):
        w = math.hypot(x1 - x0, z1 - z0)
        mx, mz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
        yaw = math.atan2(z1 - z0, -(x1 - x0))
        out = (math.sin(yaw), math.cos(yaw))
        if out[0] * mx + out[1] * mz < 0:
            yaw += math.pi
            out = (-out[0], -out[1])
        b.box([mx + out[0] * 0.5, EAVE - 1.2, mz + out[1] * 0.5], [w + 0.1, 3.4, 0.16], "#ffffff",
              r=[0.0, yaw + 0.002, 0.0], collide=False, decal="ct_valance%d" % (k % 2 + 1), alpha=-1.0)
        b.box([mx + out[0] * 0.4, EAVE + 0.5, mz + out[1] * 0.4], [w + 0.5, 0.7, 0.9], GOLD, r=[0.0, yaw + 0.002, 0.0],
              collide=False)
    # ---- the king poles, their peaks and their flags
    for s in (-1.0, 1.0):
        x = s * KING_X
        b.box([x, TOP + 0.8, 0.0], [4.6, 1.6, 4.6], NAVY)
        b.box([x, TOP + 1.8, 0.0], [3.6, 0.4, 3.6], GOLD)
        _pole(b, x, 0.0, TOP + 2.0, CREST + 22.0, 1.0)
        peak = b.cone([x, CREST + 7.4, 0.0], [21.0, 14.4, 19.5], CREAM, collide=False, decal="ct_gores")
        peak["dw"] = 1
        b.cyl([x, CREST + 0.6, 0.0], [21.6, 0.9, 20.1], GOLD, collide=False)
        b.sphere([x, CREST + 22.6, 0.0], [2.4, 2.4, 2.4], GOLD, collide=False)
        _flag(x, CREST + 23.4, 0.0, 0 if s < 0 else 1, 2.4)
        # the trapeze arms, over the ring from each pole
        b.box([x - s * 8.5, CREST - 6.0, 0.0], [17.0, 0.8, 0.8], GOLD_DARK, collide=False)
        b.box([x - s * 8.0, CREST - 2.6, 0.0], [17.2, 0.3, 0.3], INK, r=[0.0, 0.0, s * 0.42], collide=False)
    # ---- the walls: stripes, laced shut but for the doors
    up = (RED, CREAM)
    for sz in (-1.0, 1.0):
        _striped(b, "x", sz * (TENT_Z - 0.5), 1.0, -TENT_CX, TENT_CX, TOP, EAVE - 0.6, up,
                 holes=[(-41.0, -31.0, TOP - 1.0, TOP + 11.0), (31.0, 41.0, TOP - 1.0, TOP + 11.0)])
        for x in (-36.0, 36.0):
            # each side door's frame, and the canvas drawn up over it
            for e in (-5.6, 5.6):
                b.box([x + e, TOP + 5.75, sz * (TENT_Z + 0.35)], [1.2, 11.5, 0.7], GOLD)
            b.box([x, TOP + 11.9, sz * (TENT_Z + 0.35)], [13.6, 1.6, 0.7], GOLD)
            for e, tilt in ((-3.4, 0.34), (3.4, -0.34)):
                b.box([x + e, TOP + 10.2, sz * (TENT_Z + 0.2)], [4.6, 1.8, 0.3], TEAL, r=[0.0, 0.0, tilt * 1.0], collide=False)
    _striped(b, "z", -TENT_X + 0.5, 1.0, -TENT_CZ, TENT_CZ, TOP, EAVE - 0.6, up, holes=[(-9.0, 9.0, TOP - 1.0, TOP + 13.0)])
    _striped(b, "z", TENT_X - 0.5, 1.0, -TENT_CZ, TENT_CZ, TOP, EAVE - 0.6, up, holes=[(-9.0, 9.0, TOP - 1.0, TOP + 9.0)])
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            _corner(b, sx, sz)
    # ---- the quarter poles, and the guys pegged out round it
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            for x, z in ((20.0, 27.8), (66.0, 13.5)):
                _pole(b, sx * x, sz * z, TOP, _canvas_y(x, z) + 0.6, 0.6)
    for k, (x, z) in enumerate(ring):
        if k % 2 and (abs(abs(x) - 77.0) > 14.0 or abs(z) < 24.0 or abs(z) > 63.0):
            d = math.hypot(x / TENT_X, z / TENT_Z)
            ux, uz = (x / TENT_X) / d, (z / TENT_Z) / d
            if abs(z) > 63.0:
                ux, uz = 0.0, math.copysign(1.0, z)
            elif abs(x) > 91.0:
                ux, uz = math.copysign(1.0, x), 0.0
            RIGS.setdefault("guys", []).append((x, z, ux, uz))


def _corner(b: ArenaArea, sx: float, sz: float) -> None:
    """A corner of the Big Top, drawn back for a line: stepped returns to
    the walls, two gate masts, a pelmet over the track with the line's name,
    the drapes tied to the masts."""
    def along_z(x: float, z0: float, z1: float, colour: str) -> None:
        b.box([sx * x, (TOP + EAVE - 0.6) / 2.0, sz * (z0 + z1) / 2.0], [1.0, EAVE - 0.6 - TOP, abs(z1 - z0)], colour)

    def along_x(z: float, x0: float, x1: float, colour: str) -> None:
        b.box([sx * (x0 + x1) / 2.0, (TOP + EAVE - 0.6) / 2.0, sz * z], [abs(x1 - x0), EAVE - 0.6 - TOP, 1.0], colour)
    along_z(TENT_X - 0.5, 30.0, 34.5, CREAM)
    along_x(35.0, 87.0, 92.0, RED)
    along_x(TENT_Z - 0.5, 58.0, 62.5, CREAM)
    along_z(63.0, 59.5, 64.0, RED)
    along_x(59.0, 62.5, 67.5, CREAM)
    # the masts either side of the track
    for x, z in ((86.0, 37.4), (69.2, 56.6)):
        b.box([sx * x, TOP + 1.0, sz * z], [3.4, 2.0, 3.4], NAVY)
        _pole(b, sx * x, sz * z, TOP + 2.0, EAVE + 7.0, 0.9)
        b.sphere([sx * x, EAVE + 7.8, sz * z], [2.4, 2.4, 2.4], GOLD, collide=False)
        _flag(sx * x, EAVE + 8.8, sz * z, 2 if sz < 0 else 3, 1.3)
    # the pelmet: a board on the slant over the track, its name both ways
    mx, mz = sx * 77.6, sz * 47.0
    out = math.atan2(sx, sz)
    line = "THE MENAGERIE LINE" if sx * sz > 0 else "THE MIDWAY LINE"
    bg, fg = (RED_DARK, CREAM) if sx * sz > 0 else (TEAL_DARK, CREAM)
    ox, oz = math.sin(out), math.cos(out)
    b.box([mx, TOP + 20.0, mz], [25.4, 5.2, 0.9], GOLD, r=[0.0, out + 0.001, 0.0], collide=False)
    for turn in (0.0, math.pi):
        s = 1.0 if turn == 0.0 else -1.0
        b.box([mx + ox * 0.5 * s, TOP + 20.0, mz + oz * 0.5 * s], [24.2, 4.2, 0.12], bg, r=[0.0, out + turn + 0.001, 0.0],
              collide=False, decal=sign_decal(line, bg, fg, 5.8))
        b.box([mx + ox * 0.6 * s, TOP + 16.2, mz + oz * 0.6 * s], [25.0, 3.0, 0.12], "#ffffff",
              r=[0.0, out + turn + 0.001, 0.0], collide=False, decal="ct_valance1", alpha=-1.0)
    # the drapes, swept up from a gold tie on each mast to the pelmet
    ax, az = math.cos(out), -math.sin(out)
    for x, z in ((86.0, 37.4), (69.2, 56.6)):
        q = 1.0 if (mx - sx * x) * ax + (mz - sz * z) * az > 0 else -1.0
        for inner, colour, w, reach in ((-0.7, RED, 4.2, 8.2), (-1.1, CREAM, 2.2, 5.4)):
            px, pz = sx * x + ox * inner, sz * z + oz * inner
            y0, y1 = TOP + 9.5, TOP + 21.5
            tilt = math.atan2(reach, y1 - y0)
            b.box([px + ax * q * reach / 2.0, (y0 + y1) / 2.0, pz + az * q * reach / 2.0],
                  [w, math.hypot(reach, y1 - y0) + 1.0, 0.36], colour, r=[0.0, out + 0.001, -tilt * q], collide=False)
        b.box([sx * x + ax * q * 1.1 - ox * 0.8, TOP + 5.6, sz * z + az * q * 1.1 - oz * 0.8], [2.6, 8.4, 0.5], RED,
              r=[0.0, out + 0.001, 0.0], collide=False)
        b.box([sx * x + ax * q * 0.9 - ox * 0.8, TOP + 9.8, sz * z + az * q * 0.9 - oz * 0.8], [3.4, 0.9, 1.0], GOLD,
              r=[0.0, out + 0.001, 0.0], collide=False)


# ============================================================== inside it
def _inside(b: ArenaArea) -> None:
    """The ring and everything round it: the kerb, the stands with the
    passage under them, the boxes by the front door, the bandstand over the
    performers' curtain, the rigging catwalks, the net and the high wire."""
    # ---- the ring's kerb, block by block, open where the lines cross it
    n = 84
    seen = set()
    for k in range(n):
        a = math.tau * (k + 0.5) / n
        x, z = round(math.cos(a) * RING_R / 2.0) * 2.0, round(math.sin(a) * RING_R / 2.0) * 2.0
        if (x, z) in seen or min(rails.distance_to(lane, x, z) for lane in LANES) < 6.4:
            continue
        seen.add((x, z))
        b.box([x, TOP + 0.5, z], [2.0, 1.0, 2.0], RED if (len(seen) // 2) % 2 else CREAM)
        b.box([x, TOP + 1.1, z], [2.0, 0.2, 2.0], GOLD)
    disc = b.cyl([0.0, TOP + 0.03, 0.0], [RING_R * 2.0 - 3.0, 0.06, RING_R * 2.0 - 3.0], "#f6d490", collide=False)
    disc["r"] = [0.0, 0.002, 0.0]
    # ---- the stands, north and south
    for sz in (-1.0, 1.0):
        for k, w in enumerate((39.0, 46.0, 53.0, 60.0, 63.0, 60.5, 57.0)):
            z0, z1 = 33.0 + 4.0 * k, 37.0 + 4.0 * k
            top = TOP + 1.5 * (k + 1)
            colour = (TEAL, "#58c0b8")[k % 2] if sz < 0 else (RED, "#ea6a5a")[k % 2]
            if k == 6:
                z1 = 62.8
            if k < 5:
                slab(b, rect(-w, w, sz * z0, sz * z1), top, top - TOP, colour, studs=True)
            else:
                # the top two rows are boards on posts: the passage runs under
                slab(b, rect(-w, w, sz * z0, sz * z1), top, 0.8, colour, studs=True)
                b.box([0.0, top - 1.15, sz * (z0 + 0.2)], [w * 2.0, 0.7, 0.4], CREAM)
            b.box([0.0, top - 0.16, sz * (z0 - 0.03)], [w * 2.0, 0.34, 0.08], GOLD, collide=False)
            RIGS["crowd"].append((-w + 1.4, w - 1.4, round(top, 2), sz * (z0 + 2.4), 0.0 if sz < 0 else math.pi, k))
        for x in (-48.0, -24.0, 0.0, 24.0, 48.0):
            b.box([x, TOP + 4.0, sz * 57.4], [0.9, 8.0, 0.9], GOLD_DARK)
    # ---- the boxes either side of the front door, facing the ring
    for sz in (-1.0, 1.0):
        for k in range(4):
            x0, x1 = -70.0 - 4.5 * (k + 1), -70.0 - 4.5 * k
            top = TOP + 1.5 * (k + 1)
            slab(b, rect(x0, x1, sz * 12.0, sz * 22.6), top, top - TOP, (PLUM, "#8a4a80")[k % 2], studs=True)
            RIGS["crowd"].append((sz * 13.4, sz * 21.4, round(top, 2), x0 + 1.9, math.pi / 2.0, 10 + k))
        slab(b, rect(-88.0, -83.5, sz * 22.6, sz * 29.0), TOP + 6.0, 6.0, "#8a4a80", studs=True)
        _gantry(b, "x", -83.5, -WALK[0], min(sz * 23.0, sz * 29.0), max(sz * 23.0, sz * 29.0), TOP + 6.0, WALK_Y)
    # ---- the bandstand, over the way the performers come in
    slab(b, rect(72.0, 91.0, -16.5, 16.5), TOP + 10.0, 1.0, PLUM, studs=True)
    for x, z in ((72.8, -15.6), (72.8, 15.6), (72.8, -9.8), (72.8, 9.8), (90.2, -15.6), (90.2, 15.6)):
        b.box([x, TOP + 4.5, z], [1.4, 9.0, 1.4], GOLD)
    b.box([71.7, TOP + 8.6, 0.0], [0.5, 2.8, 33.0], RED)
    for sz in (-1.0, 1.0):
        flight(b, "z", sz * 32.5, sz * 16.5, 82.0, 90.0, TOP, TOP + 10.0, CREAM, fill=TOP, lights=GOLD)
        _gantry(b, "x", 72.0, WALK[0], min(sz * 10.0, sz * 16.0), max(sz * 10.0, sz * 16.0), TOP + 10.0, WALK_Y)
        for k in range(3):
            b.box([71.9, TOP + 4.0 + k * 0.7, sz * (11.0 + k * 1.7)], [0.6, 8.0 - k * 1.4, 1.7], (RED, RED_DARK, RED)[k])
    _rail(b, "z", 72.4, -9.6, 9.6, TOP + 10.0, h=2.4)
    # ---- the catwalks: a gallery round the ring, hung from the king poles
    ox, oz, nx, nz = WALK
    for area in (rect(-ox, ox, -oz, -nz), rect(-ox, ox, nz, oz), rect(-ox, -nx, -nz, nz), rect(nx, ox, -nz, nz)):
        slab(b, area, WALK_Y, 0.8, PLANK, studs=True)
    for sz in (-1.0, 1.0):
        _rail(b, "x", sz * (oz - 0.3), -ox, ox, WALK_Y)
        _rail(b, "x", sz * (nz + 0.3), -nx, nx, WALK_Y)
    for sx in (-1.0, 1.0):
        _rail(b, "z", sx * (nx + 0.3), -nz + 0.6, -3.2, WALK_Y)
        _rail(b, "z", sx * (nx + 0.3), 3.2, nz - 0.6, WALK_Y)
        gaps = ((-oz + 0.6, -29.4), (-22.6, 22.6), (29.4, oz - 0.6)) if sx < 0 else \
            ((-oz + 0.6, -16.4), (-9.6, 9.6), (16.4, oz - 0.6))
        for a, c in gaps:
            _rail(b, "z", sx * (ox - 0.3), a, c, WALK_Y)
        # the crow's nest round each king pole, and the wire between them
        for area in (rect(sx * 31.0, sx * 33.0, -3.0, 3.0), rect(sx * 35.0, sx * nx, -3.0, 3.0),
                     rect(sx * 33.0, sx * 35.0, -3.0, -1.0), rect(sx * 33.0, sx * 35.0, 1.0, 3.0)):
            slab(b, area, WALK_Y, 0.6, RED)
        for sz in (-1.0, 1.0):
            for x, z in ((ox, oz), (nx * 0.4, nz + 3.0)):
                # the falls it hangs on, up to its king pole
                a, c = (sx * x, WALK_Y, sz * z), (sx * KING_X, CREST - 1.0, sz * 0.8)
                dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
                run = math.hypot(dx, dz)
                b.box([(a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0], [0.22, 0.22, math.hypot(run, dy)],
                      "#8a6a4a", r=[-math.atan2(dy, run), math.atan2(dx, dz), 0.0], collide=False)
    b.box([0.0, WALK_Y - 0.25, 0.0], [62.0, 0.5, 1.1], "#c8ccd6", material="metal")
    # ---- the net under it all: where the cannon's artistes come down
    b.box([0.0, TOP + 14.8, 0.0], [44.0, 0.4, 17.0], "#fff4d8", alpha=0.35)
    _flat(b, 0.0, TOP + 15.04, 0.0, 43.6, 16.6, "ct_net")
    for sz in (-1.0, 1.0):
        b.box([0.0, TOP + 14.8, sz * 8.8], [45.2, 0.7, 0.6], RED)
        b.box([sz * 22.3, TOP + 14.8, 0.0], [0.6, 0.7, 17.0], RED)
        for sx in (-1.0, 1.0):
            a, c = (sx * 22.3, TOP + 14.8, sz * 8.8), (sx * nx, WALK_Y - 0.4, sz * nz)
            dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
            run = math.hypot(dx, dz)
            b.box([(a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0], [0.22, 0.22, math.hypot(run, dy)],
                  "#8a6a4a", r=[-math.atan2(dy, run), math.atan2(dx, dz), 0.0], collide=False)
    b.extra["springs"].append({"p": b.at(0.0, TOP + 15.0, 0.0), "r": 0.0, "half": [21.5, 8.0], "v": 24.0, "kind": "net"})
    # ---- the rails round the trap stairs
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            _rail(b, "x", sz * 5.9, sx * 44.0 if sx > 0 else -64.0, 64.0 if sx > 0 else -44.0, TOP, h=2.8)
        _rail(b, "z", sx * 43.6, -6.1, 6.1, TOP, h=2.8)


# =================================================================== the town
def _awning(b: ArenaArea, x: float, y: float, z: float, w: float, depth: float, facing: str, stripes: str = "ct_gores",
            edge: str = "ct_valance1", drop: float = 1.7) -> None:
    """A striped awning out from a wall at height ``y``, sloping down, a
    scalloped edge along the front of it."""
    ox, oz = FACE_OUT[facing]
    yaw = FACE_YAW[facing]
    slope = math.hypot(depth, drop)
    lean = math.atan2(drop, depth)
    b.box([x + ox * depth / 2.0, y - drop / 2.0, z + oz * depth / 2.0], [w, slope, 0.16], CREAM,
          r=[-(math.pi / 2.0 - lean), yaw, 0.0], collide=False, decal=stripes)
    b.box([x + ox * (depth + 0.02), y - drop - 1.0, z + oz * (depth + 0.02)], [w, 2.4, 0.08], "#ffffff", r=[0.0, yaw, 0.0],
          collide=False, decal=edge, alpha=-1.0)


SHOPS = (
    # (the shop, its wall, its windows, its trim, its roof, awning, what is inside)
    ("JUNCTION HOTEL", "#f4c24a", "ct_sash1", TEAL, "#3a5a8a", "ct_gores2", "hotel"),
    ("NETS, ROPES & SEQUINS", "#58b8c8", "ct_sash2", RED, "#8a3a4a", "ct_gores", "store"),
    ("THE HAIRY BARBER", "#f08a9a", "ct_sash3", NAVY, "#5a4a8a", "ct_gores2", "barber"),
    ("SUGAR & SPIN SWEETS", "#a98ae0", "ct_sash4", GOLD, "#c8485a", "ct_gores4", "sweets"),
    ("POST, PARCELS & PIGEONS", "#e8674a", "ct_sash5", CREAM, "#2f6a5a", "ct_gores", "post"),
    ("BIGFOOT SHOES: SIZE 40+", "#f4c24a", "ct_sash1", RED, "#4a5a9a", "ct_gores", "shoes"),
    ("CUSTARD PIES, SOFT", "#58b8c8", "ct_sash2", GOLD, "#a8483a", "ct_gores4", "pies"),
    ("THE FALSE NOSE", "#f08a9a", "ct_sash3", TEAL, "#6a4a8a", "ct_gores2", "noses"),
)


def _town(b: ArenaArea, rng: random.Random) -> None:
    """Grand Junction: Main Street stepping down from the old station and
    its clock to the circus's front gate, four shops a side, every one of
    them open front and back -- and the two at the top with a room upstairs
    and a balcony over the street."""
    _station(b)
    for side, sz in enumerate((-1.0, 1.0)):
        for k, (x0, x1) in enumerate(LOTS):
            name, wall, sash, trim, roof, awn, kind = SHOPS[side * 4 + k]
            base = PADS["lot%d%s" % (k, "n" if sz < 0 else "s")]
            _shop(b, rect(x0 + 1.0, x1 - 1.0, sz * 17.0, sz * 41.0), sz, base, name, wall, sash, trim, roof, awn, kind,
                  upstairs=k == 0)
            _yard(b, x0, x1, sz, base, k + side * 4)
    # the street's lamps, and the bunting over it from side to side
    for k, x in enumerate((-366.0, -340.0, -304.0, -300.0, -264.0, -232.0)):
        for sz in (-1.0, 1.0):
            y = PADS["land"].height(x, sz * 13.0)
            _lamp(b, x, sz * 13.4, y, 11.0, (TEAL, RED)[k % 2])
    for k, x in enumerate((-357.0, -323.0, -302.0, -281.0, -247.0)):
        y = PADS["land"].height(x, 20.0) + (17.5 if x != -302.0 else 11.4)
        _bunting((x, y, -16.6 if x != -302.0 else -13.4), (x + 3.0, y, 16.6 if x != -302.0 else 13.4), 16, 2.4)
    for x, z in ((-335.0, 0.0), (-289.0, 4.0)):
        _keep(rect(x - 5.0, x + 5.0, z - 4.0, z + 4.0))
    RIGS["one"].append(("ct_clowncar", -330.0, PADS["land"].height(-330.0, 0.0), 0.0, 0.0,
                        {"path": [(x, round(PADS["land"].height(x, z), 2), z) for x, z in _loop(-298.0, 0.0, 62.0, 5.6)]}))
    for spec in (("shopper", -350.0, 14.6, 1.2), ("shopper", -318.0, -14.4, -0.8), ("shopper", -276.0, 14.8, 2.6),
                 ("talk", -286.0, -14.6, 0.4), ("talk2", -283.4, -14.6, -1.8), ("sweeper", -252.0, -14.2, 0.3),
                 ("newsboy", -300.4, 9.0, -2.2), ("shopper", -240.0, 14.4, -1.2)):
        role, x, z, yaw = spec
        _folk(role, x, PADS["land"].height(x, z), z, yaw)


def _loop(cx: float, cz: float, half: float, w: float, n: int = 10):
    """A lap up one side of a street and down the other."""
    pts = [(cx - half + 2.0 * half * i / n, cz - w) for i in range(n + 1)]
    pts += [(cx + half + math.sin(math.pi * i / 4.0) * w, cz - math.cos(math.pi * i / 4.0) * w) for i in range(1, 4)]
    pts += [(cx + half - 2.0 * half * i / n, cz + w) for i in range(n + 1)]
    pts += [(cx - half - math.sin(math.pi * i / 4.0) * w, cz + math.cos(math.pi * i / 4.0) * w) for i in range(1, 4)]
    return pts


def _shop(b: ArenaArea, area, sz: float, base: float, name: str, wall: str, sash: str, trim: str, roof: str, awn: str,
          kind: str, upstairs: bool = False) -> None:
    """A shop on Main Street: a room with its door on the street and one at
    the back, display windows, an awning; the storey over it with its sash
    windows and flower boxes; a stepped gable with the name on it.  With
    ``upstairs`` the storey is a room as well, up a stair, and has a
    balcony."""
    x0, x1, z0, z1 = area
    f, back = ("z+", "z-") if sz < 0 else ("z-", "z+")
    front = z1 if sz < 0 else z0
    rear = z0 if sz < 0 else z1
    mid = (x0 + x1) / 2.0
    ox, oz = FACE_OUT[f]
    door = (mid - 3.6, mid + 3.6, base + 9.0)
    wins = [(x0 + 3.0, mid - 5.2, base + 2.6, base + 8.6), (mid + 5.2, x1 - 3.0, base + 2.6, base + 8.6)]
    building(b, area, base, 12.0, wall, roof=False, floor_colour=PLANK, doors={f: [door], back: [door]},
             windows={f: wins}, glass=True)
    threshold(b, area, f, (door[0], door[1]), y0=base)
    threshold(b, area, back, (door[0], door[1]), y0=base)
    top = base + 12.0
    storey = 11.0
    if upstairs:
        # the room over the shop: a stair along the back wall up through its
        # floor, and a door out onto the balcony
        well = rect(x0 + 3.0, x0 + 19.0, min(rear + oz * 2.0, rear + oz * 8.0), max(rear + oz * 2.0, rear + oz * 8.0))
        plate(b, carve(rect(x0, x1, z0, z1), [well]), top + 1.0, 1.0, PLANK2, studs=True)
        flight(b, "x", x0 + 19.0, x0 + 3.0, well[2], well[3], base + FLOOR_PAD, top + 1.0, trim, fill=base + FLOOR_PAD)
        _rail(b, "x", well[3] + 0.3 if sz < 0 else well[2] - 0.3, x0 + 3.0, x0 + 19.0, top + 1.0, colour=trim, bar=CREAM)
        building(b, area, top + 1.0, storey, wall, roof_colour=roof,
                 doors={f: [(mid - 3.6, mid + 3.6, top + 10.0)]},
                 windows={f: [(x0 + 3.0, mid - 6.0, top + 3.6, top + 9.6), (mid + 6.0, x1 - 3.0, top + 3.6, top + 9.6)]},
                 glass=True, lights=WARM)
        zb0, zb1 = sorted((front, front + oz * 5.6))
        slab(b, rect(x0 + 1.0, x1 - 1.0, zb0, zb1), top + 1.0, 0.8, CREAM, studs=True)
        _rail(b, "x", front + oz * 5.2, x0 + 1.0, x1 - 1.0, top + 1.0, colour=trim, bar=CREAM)
        for x in (x0 + 1.4, x1 - 1.4):
            _rail(b, "z", x, zb0 + (0.0 if sz < 0 else 0.6), zb1 - (0.6 if sz < 0 else 0.0), top + 1.0, colour=trim, bar=CREAM)
            b.box([x, (base + top + 0.2) / 2.0, front + oz * 5.0], [0.9, top + 0.2 - base, 0.9], trim)
        b.box([mid, top + 2.6, rear + oz * 9.6], [14.0, 1.4, 1.6], trim)
        for x in (mid - 9.0, mid + 9.0):
            b.box([x, top + 2.2, (z0 + z1) / 2.0], [5.0, 2.4, 8.0], CREAM)
            b.box([x, top + 3.6, (z0 + z1) / 2.0], [5.2, 0.6, 7.0], (RED, TEAL)[x > mid])
        b.mark("perch", mid + 9.0, top + 1.5, front + oz * 3.0)
        crown = top + 1.0 + storey + 1.2
    else:
        slab(b, area, top + 1.0, 1.0, "#c89a6a")
        b.box([mid, top + 1.0 + storey / 2.0, (z0 + z1) / 2.0], [x1 - x0, storey, z1 - z0], wall)
        for x in (mid - 7.0, mid + 7.0):
            _panel(b, x, top + 1.0 + storey / 2.0, front, 13.2, storey - 0.8, f, sash)
        _panel(b, mid, top + 1.0 + storey / 2.0, rear, 13.2, storey - 0.8, back, sash)
        for side, x in (("x-", x0), ("x+", x1)):
            _panel(b, x, top + 1.0 + storey / 2.0, (z0 + z1) / 2.0, 13.2, storey - 0.8, side, sash)
        crown = top + 1.0 + storey + 1.2
        slab(b, rect(x0 - 0.6, x1 + 0.6, z0 - 0.6, z1 + 0.6), crown, 1.2, trim)
    for x in (x0 + 0.7, x1 - 0.7):
        b.box([x, (base + crown - 1.2) / 2.0, front + oz * 0.2], [1.4, crown - 1.2 - base, 0.4], trim)
    if not upstairs:
        b.box([mid, top + 0.5, front + oz * 0.25], [x1 - x0 - 2.8, 1.0, 0.5], CREAM)
    # the gable over the street, in steps, the shop's name on it
    for k, (w, h) in enumerate(((x1 - x0, 3.4), (x1 - x0 - 6.0, 2.0), (x1 - x0 - 13.0, 1.8), (6.0, 1.6))):
        y = crown + (0.0, 3.4, 5.4, 7.2)[k]
        b.box([mid, y + h / 2.0, front - oz * 1.0], [w, h, 2.0], wall if k % 2 == 0 else CREAM)
    b.sphere([mid, crown + 9.8, front - oz * 1.0], [2.0, 2.0, 2.0], GOLD, collide=False)
    _text(b, mid, crown + 1.8, front, x1 - x0 - 3.0, 2.6, f, name, INK, "#ffe08a")
    # roof tiles going up behind it
    for k in range(3):
        inset = 2.0 + 3.0 * k
        zz0, zz1 = sorted((front - oz * 2.0, rear))
        slab(b, rect(x0 + inset, x1 - inset, zz0, zz1), crown + 1.4 * (k + 1), 1.4, roof)
    if not upstairs:
        _awning(b, mid, base + 11.4, front, x1 - x0 - 2.0, 4.6, f, awn, "ct_valance1" if awn != "ct_gores2" else "ct_valance2")
    _stock(b, area, sz, base + FLOOR_PAD, kind, trim)
    _keep(rect(x0 - 2.0, x1 + 2.0, z0 - 2.0, z1 + 2.0))


FLOOR_PAD = 0.4


def _stock(b: ArenaArea, area, sz: float, y: float, kind: str, trim: str) -> None:
    """What a shop has in it: a counter down one side, shelves down the
    other, and whatever it is the shop is about."""
    x0, x1, z0, z1 = area
    mid = (x0 + x1) / 2.0
    cz = (z0 + z1) / 2.0
    o = 1.0 if sz < 0 else -1.0                       # toward the street
    b.box([x1 - 6.0, y + 1.6, cz], [2.6, 3.2, 11.0], WOOD_DARK)
    b.box([x1 - 6.0, y + 3.4, cz], [3.2, 0.4, 11.8], CREAM)
    _panel(b, x1 - 2.0, y + 5.4, cz, 13.0, 8.0, "x-", "ct_shelf")
    if kind != "hotel" and kind != "post":
        _panel(b, x0 + 2.0, y + 5.4, cz + o * 4.0, 11.0, 8.0, "x+", "ct_shelf")
    if kind == "hotel":
        b.box([x1 - 6.0, y + 4.1, cz + o * 3.0], [1.4, 1.0, 1.0], GOLD, material="metal")
        for k in range(2):
            b.box([x0 + 5.0 + k * 5.0, y + 1.0, cz + o * 5.0], [3.6, 2.0, 3.2], RED)
            b.box([x0 + 5.0 + k * 5.0, y + 2.8, cz + o * 6.2], [3.6, 1.8, 0.8], RED)
    elif kind == "post":
        for k in range(12):
            b.box([x0 + 3.0 + (k % 4) * 2.4, y + 1.0 + (k // 4) * 1.9 * (1.0 if k < 8 else 1.0), cz + o * 5.0],
                  [2.0, 1.6, 2.4], (WOOD_LIGHT, "#c89a5a", "#a87a48")[k % 3])
        RIGS["beasts"].append(("pigeon", x1 - 6.0, y + 3.6, cz, {"n": 3, "r": 1.2}))
    elif kind == "store":
        for k, c in enumerate((RED, GOLD, TEAL, PINK)):
            b.cyl([x0 + 6.0, y + 0.6 + k * 0.9, cz + o * 5.0], [4.6 - k * 0.5, 0.9, 4.6 - k * 0.5], c)
    elif kind == "barber":
        for k in range(2):
            z = cz - 4.0 + k * 8.0
            b.box([x0 + 8.0, y + 1.0, z], [2.0, 2.0, 2.0], STEEL_WHITE, material="metal")
            b.box([x0 + 8.0, y + 2.4, z], [3.4, 0.8, 3.4], RED)
            b.box([x0 + 9.4, y + 4.4, z], [0.8, 3.4, 3.4], RED)
        _poster(b, mid + 6.4, y + 5.6, (z0 + 2.0) if sz < 0 else (z1 - 2.0), "z+" if sz < 0 else "z-", 1, 5.0, 6.6)
        part = b.cyl([mid - 5.0, y + 5.0, (z1 if sz < 0 else z0) + o * 0.8], [1.4, 6.0, 1.4], CREAM, decal="ct_barber")
        part["dw"] = 1
    elif kind == "sweets":
        for k in range(5):
            b.cyl([x1 - 6.0, y + 4.5, cz - 4.4 + k * 2.2], [1.6, 1.8, 1.6], (PINK, GOLD, SKYBLUE, "#8ae07a", LILAC)[k],
                  alpha=0.85)
        b.cyl([x0 + 7.0, y + 3.0, cz], [0.7, 6.0, 0.7], WHITE)
        b.cyl([x0 + 7.0, y + 7.6, cz], [5.0, 1.0, 5.0], PINK, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        _panel(b, x0 + 7.0, y + 7.6, cz + 0.45, 4.6, 4.6, "z+", "ct_target", sticker=True)
        _panel(b, x0 + 7.0, y + 7.6, cz - 0.45, 4.6, 4.6, "z-", "ct_target", sticker=True)
    elif kind == "shoes":
        for k in range(3):
            sx = x0 + 6.0 + k * 0.6
            zz = cz - 7.0 + k * 6.6
            c = (RED, GOLD, TEAL)[k]
            b.box([sx, y + 0.9, zz], [6.4 - k, 1.8, 3.4], c)
            b.box([sx - 1.8, y + 2.6, zz], [2.6, 1.6, 3.0], c)
            b.box([sx + 1.0, y + 1.95, zz], [1.6, 0.3, 2.4], WHITE, collide=False)
    elif kind == "pies":
        for k in range(8):
            b.cyl([x1 - 6.0, y + 3.8, cz - 4.6 + k * 1.3], [1.2, 0.4, 1.2], "#e8b860", collide=False)
            b.sphere([x1 - 6.0, y + 4.1, cz - 4.6 + k * 1.3], [1.0, 0.7, 1.0], WHITE, collide=False)
        b.box([x0 + 6.0, y + 2.4, cz], [5.0, 4.8, 5.0], "#5a4a52")
        b.box([x0 + 8.55, y + 2.2, cz], [0.12, 2.0, 3.0], "#ff9a3a", material="neon", collide=False)
    elif kind == "noses":
        for k in range(9):
            b.sphere([x0 + 5.0 + (k % 3) * 2.6, y + 1.2 + (k // 3) * 2.0, cz], [2.3, 2.1, 2.3], RED if k % 2 else "#ff5a4a")
        _panel(b, mid + 6.4, y + 6.0, (z0 + 2.0) if sz < 0 else (z1 - 2.0), 5.0, 5.0, "z+" if sz < 0 else "z-", "ct_clownface",
               sticker=True)
    role = {"hotel": "clerk", "barber": "barber", "pies": "baker"}.get(kind, "keeper")
    _folk(role, x1 - 3.4, y, cz, -math.pi / 2.0)


STEEL_WHITE = "#d8dce4"


def _yard(b: ArenaArea, x0: float, x1: float, sz: float, base: float, k: int) -> None:
    """Behind a shop: crates and a washing line, a vegetable patch, a
    kennel -- a bit of something in each, and the way through."""
    land = PADS["land"]
    z = sz * 47.0
    y = base
    if k % 4 == 0:
        for i in range(4):
            slab(b, rect(x0 + 4.0 + i * 3.6, x0 + 6.4 + i * 3.6, sz * 44.0, sz * 50.0), y + 0.5, 0.5, "#6a4a34")
            for j in range(3):
                b.box([x0 + 5.2 + i * 3.6, y + 0.9, sz * (45.0 + j * 2.0)], [1.0, 0.8, 1.0], ("#5cae4a", "#f08a3a")[i % 2])
    elif k % 4 == 1:
        for i, (dx, dy) in enumerate(((0.0, 0.0), (4.2, 0.0), (1.8, 4.0))):
            b.box([x0 + 6.0 + dx, y + 2.0 + dy, z], [4.0, 4.0, 4.0], (WOOD, WOOD_LIGHT, "#c89a5a")[i], studs=True)
        rails.barrel(b, x0 + 14.0, z, RED, y)
    elif k % 4 == 2:
        for x in (x0 + 4.0, x1 - 4.0):
            b.box([x, y + 4.0, z], [0.6, 8.0, 0.6], WOOD_DARK)
        RIGS["one"].append(("ct_washing", (x0 + x1) / 2.0, y + 7.6, z, 0.0, {"w": round(x1 - x0 - 8.6, 2), "seed": k}))
    else:
        b.box([x0 + 7.0, y + 1.6, z], [4.6, 3.2, 4.6], RED)
        b.box([x0 + 7.0, y + 3.5, z], [5.4, 0.6, 5.4], NAVY)
        b.box([x0 + 7.0, y + 1.3, z - sz * 2.36], [2.0, 2.6, 0.1], INK, collide=False)
        RIGS["beasts"].append(("poodle", x0 + 13.0, y, z, {"n": 2, "r": 4.0}))
    _keep(rect(x0 - 1.0, x1 + 1.0, min(z - 5.0, z + 5.0), max(z - 5.0, z + 5.0)))


def _station(b: ArenaArea) -> None:
    """The old Grand Junction station across the top of Main Street, its
    clock tower over the middle of it."""
    y = 4.0
    x0, x1 = -400.0, -384.0
    b.box([(x0 + x1) / 2.0, y + 12.0, 0.0], [x1 - x0, 24.0, 62.0], "#c8604a")
    slab(b, rect(x0, x1 + 1.0, -32.0, 32.0), y + 25.4, 1.4, CREAM)
    b.box([x1 + 0.3, y + 16.4, 0.0], [0.6, 0.8, 62.0], CREAM, collide=False)
    for k in range(3):
        slab(b, rect(x0, x1 - 1.0 - k * 2.4, -31.0 + k * 3.0, 31.0 - k * 3.0), y + 25.4 + 1.6 * (k + 1), 1.6, "#3a5a8a")
    for z in (-24.0, -14.0, 14.0, 24.0):
        _panel(b, x1, y + 20.8, z, 5.2, 6.4, "x+", "ct_sash5")
    for z in (-24.0, -14.0, 14.0, 24.0):
        b.box([x1 + 0.2, y + 5.2, z], [0.4, 8.4, 6.0], CREAM)
        _panel(b, x1 + 0.4, y + 5.2, z, 5.2, 7.6, "x+", "ct_sash5")
    # the porch: columns, a canopy, the doors
    slab(b, rect(x1, x1 + 7.0, -11.0, 11.0), y + 13.2, 1.0, TEAL, studs=True)
    for z in (-10.0, -4.2, 4.2, 10.0):
        b.box([x1 + 6.2, y + 6.1, z], [1.1, 12.2, 1.1], CREAM)
    b.box([x1 + 7.05, y + 12.6, 0.0], [0.3, 1.6, 22.4], GOLD)
    _letters(b, x1 + 7.2, y + 14.8, 0.0, "GRAND JUNCTION", 2.2, "x+")
    b.box([x1 + 7.0, y + 14.8, 0.0], [0.5, 2.8, 23.4], INK)
    for z in (-3.2, 3.2):
        b.box([x1 + 0.2, y + 4.6, z], [0.4, 9.2, 5.6], "#5a3a2a")
        b.box([x1 + 0.45, y + 6.0, z], [0.1, 4.4, 4.0], "#ffe2a0", material="neon", collide=False)
    # the clock tower
    tx = -392.0
    b.box([tx, y + 34.0, 0.0], [13.0, 18.0, 13.0], "#d8705a")
    for k, (w, h, c) in enumerate(((15.0, 1.4, CREAM), (12.0, 9.0, "#d8705a"), (15.0, 1.4, CREAM), (12.0, 2.6, "#3a5a8a"),
                                   (8.6, 2.6, "#3a5a8a"), (5.2, 2.6, "#3a5a8a"), (1.6, 5.0, GOLD))):
        yy = y + 43.0 + (0.0, 1.4, 10.4, 11.8, 14.4, 17.0, 19.6)[k]
        b.box([tx, yy + h / 2.0, 0.0], [w, h, w], c)
    for facing, dx, dz in (("x+", 6.0, 0.0), ("z+", 0.0, 6.0), ("z-", 0.0, -6.0)):
        _panel(b, tx + dx, y + 48.9, dz, 8.6, 8.6, facing, "ct_clock", sticker=True)
        RIGS["one"].append(("ct_clockhands", tx + dx * 1.06, y + 48.9, dz * 1.06, FACE_YAW[facing], {}))
    _panel(b, tx + 6.5, y + 36.6, 0.0, 9.0, 11.0, "x+", "ct_sash5")
    _keep(rect(-400.0, -376.0, -34.0, 34.0))
    for x, z, yaw in ((-378.6, -7.0, 1.4), (-379.4, 7.6, 1.7)):
        _folk("porter" if z < 0 else "traveller", x, y, z, yaw)


# ============================================================== the promenade
def _booth(b: ArenaArea, x: float, z: float, y: float, sign: str, colour: str = RED, roof: str = "ct_gores",
           facing: str = "x-") -> None:
    """A little striped kiosk: a counter window with somebody in it, a
    pointed roof with a flag."""
    b.box([x, y + 1.7, z], [6.4, 3.4, 6.4], colour)
    b.box([x, y + 3.6, z], [7.0, 0.4, 7.0], CREAM)
    for dx in (-2.9, 2.9):
        for dz in (-2.9, 2.9):
            b.box([x + dx, y + 6.2, z + dz], [0.6, 4.8, 0.6], GOLD)
    b.box([x, y + 8.9, z], [7.6, 0.6, 7.6], CREAM)
    cap = b.cone([x, y + 11.6, z], [10.0, 5.0, 10.0], CREAM, collide=False, decal=roof)
    cap["dw"] = 1
    b.sphere([x, y + 14.4, z], [1.1, 1.1, 1.1], GOLD, collide=False)
    ox, oz = FACE_OUT[facing]
    _text(b, x + ox * 3.2, y + 1.9, z + oz * 3.2, 5.6, 1.5, facing, sign, INK, GOLD)
    _folk("keeper", x, y + 3.8 - 3.4, z, math.atan2(ox, oz), shown=1)
    _keep(rect(x - 5.0, x + 5.0, z - 5.0, z + 5.0))


def _topiary(b: ArenaArea, x: float, z: float, y: float, kind: str, yaw: int = 0) -> None:
    """A beast clipped out of a hedge, in a tub."""
    g, g2 = "#2f8a4a", "#3fa35a"
    q = 1.0 if yaw == 0 else -1.0
    b.box([x, y + 0.8, z], [7.6, 1.6, 4.6], RED)
    b.box([x, y + 1.7, z], [8.0, 0.3, 5.0], GOLD)

    def bit(u, h, v, su, sh, sv, c=g):
        b.box([x + q * u, y + 1.85 + h, z + v], [su, sh, sv], c)
    if kind == "elephant":
        for u in (-1.7, 1.7):
            for v in (-0.9, 0.9):
                bit(u, 1.0, v, 1.1, 2.0, 1.0)
        bit(0.0, 3.4, 0.0, 5.0, 2.8, 3.0, g2)
        bit(3.0, 4.1, 0.0, 2.0, 2.4, 2.2)
        bit(2.6, 4.2, 0.0, 0.5, 2.6, 4.4, g2)
        bit(4.3, 3.3, 0.0, 0.8, 2.6, 0.8)
        bit(4.9, 5.0, 0.0, 0.7, 2.2, 0.7)
    elif kind == "giraffe":
        for u in (-1.3, 1.3):
            for v in (-0.7, 0.7):
                bit(u, 1.4, v, 0.7, 2.8, 0.7)
        bit(0.0, 3.8, 0.0, 3.8, 2.0, 2.0, g2)
        bit(1.7, 7.0, 0.0, 1.0, 5.0, 1.0)
        bit(2.4, 9.9, 0.0, 2.2, 1.0, 1.0, g2)
    else:
        # a seal with a ball on its nose
        bit(-0.6, 0.8, 0.0, 5.0, 1.6, 2.2, g2)
        bit(1.4, 2.2, 0.0, 1.8, 3.0, 1.8)
        bit(1.9, 4.1, 0.0, 2.2, 1.2, 1.4, g2)
        bit(-3.0, 0.5, 0.0, 1.2, 0.6, 3.0)
        b.sphere([x + q * 3.0, y + 7.6, z], [2.0, 2.0, 2.0], PINK, collide=False)
    _keep(rect(x - 5.0, x + 5.0, z - 3.5, z + 3.5))


def _promenade(b: ArenaArea) -> None:
    """The way in: the gate over the end of Main Street, the ticket booths,
    the elephant fountain, hedges clipped into beasts -- and up the bank on
    either side, a cannon that fires people into the ring."""
    y = UNDER
    gx = -223.0
    for sz in (-1.0, 1.0):
        z = sz * 21.0
        b.box([gx, y + 1.4, z], [7.0, 2.8, 7.0], NAVY)
        for k in range(6):
            b.box([gx, y + 2.8 + 3.6 * (k + 0.5), z], [5.6, 3.6, 5.6], (RED, CREAM)[k % 2])
        b.box([gx, y + 24.8, z], [7.0, 0.8, 7.0], GOLD)
        cap = b.cone([gx, y + 28.2, z], [8.4, 6.0, 8.4], CREAM, collide=False, decal="ct_gores2")
        cap["dw"] = 1
        b.sphere([gx, y + 31.4, z], [1.6, 1.6, 1.6], GOLD, collide=False)
        _flag(gx, y + 32.0, z, 1, 1.5)
        for facing, dx in (("x-", -2.8), ("x+", 2.8)):
            _poster(b, gx + dx, y + 7.0, z, facing, (0 if sz < 0 else 3) + (dx > 0) * 1)
        _keep(rect(gx - 5.0, gx + 5.0, z - 5.0, z + 5.0))
    b.box([gx, y + 19.4, 0.0], [1.6, 1.0, 36.4], GOLD)
    b.box([gx, y + 25.6, 0.0], [1.6, 1.0, 36.4], GOLD)
    b.box([gx, y + 22.5, 0.0], [1.2, 5.2, 36.4], INK)
    _letters(b, gx - 0.6, y + 22.5, 0.0, "BIG TOP JUNCTION", 3.8, "x-")
    _text(b, gx + 0.6, y + 22.5, 0.0, 34.0, 4.4, "x+", "COME BACK! WE MISS YOU", INK, "#ffe08a")
    RIGS["one"].append(("ct_archbulbs", gx, y + 22.5, 0.0, 0.0, {"half": 18.0, "h": 3.4}))
    for sz in (-1.0, 1.0):
        _booth(b, -212.0, sz * 13.0, y, "TICKETS" if sz < 0 else "MORE TICKETS", (RED, TEAL)[sz > 0],
               ("ct_gores", "ct_gores2")[sz > 0])
    # ---- the fountain: an elephant on a tub, blowing
    fx = -186.0
    for area in (rect(fx - 8.0, fx + 8.0, -8.0, -6.8), rect(fx - 8.0, fx + 8.0, 6.8, 8.0), rect(fx - 8.0, fx - 6.8, -6.8, 6.8),
                 rect(fx + 6.8, fx + 8.0, -6.8, 6.8)):
        slab(b, area, y + 1.8, 1.8, CREAM)
    for dx in (-7.4, 7.4):
        for dz in (-7.4, 7.4):
            b.box([fx + dx, y + 2.6, dz], [2.0, 1.6, 2.0], GOLD)
    slab(b, rect(fx - 6.8, fx + 6.8, -6.8, 6.8), y + 0.5, 0.5, TEAL)
    b.box([fx, y + 0.95, 0.0], [13.6, 0.5, 13.6], "#4ad0e0", collide=False, material="glass", alpha=0.6)
    b.cyl([fx, y + 1.9, 0.0], [7.0, 2.8, 7.0], RED)
    b.cyl([fx, y + 3.2, 0.0], [7.4, 0.5, 7.4], GOLD)
    _statue(b, fx, y + 3.4, 0.0)
    RIGS["one"].append(("ct_fountain", fx, y + 1.0, 0.0, 0.0, {}))
    _keep(rect(fx - 9.0, fx + 9.0, -9.0, 9.0))
    # ---- beasts, benches and lamps down either side
    for k, x in enumerate((-204.0, -184.0, -164.0)):
        for sz in (-1.0, 1.0):
            _topiary(b, x, sz * 21.0, y, ("elephant", "seal", "giraffe")[(k + (sz > 0)) % 3], yaw=0)
    for x in (-194.0, -174.0, -156.0):
        for sz in (-1.0, 1.0):
            _lamp(b, x, sz * 21.0, y, 11.0, (TEAL, RED)[sz > 0])
    for x, z, sign, c in ((-166.0, -11.0, "POPCORN", RED), (-166.0, 11.0, "CANDY FLOSS", PINK)):
        _cart(b, x, z, y, sign, c)
    RIGS["balloons"].append((-196.0, y, 15.0, 9))
    _folk("balloons", -196.0, y, 15.0, -1.2)
    for spec in (("shopper", -200.0, -9.0, 0.6), ("child", -193.4, 13.4, 1.8), ("family", -176.0, -3.0, 1.5),
                 ("child", -174.2, -4.6, 1.5), ("photo", -170.0, 3.4, 1.57), ("queue", -217.4, -13.0, 1.57),
                 ("queue", -219.8, -13.4, 1.57), ("queue", -217.4, 13.0, 1.57)):
        _folk(spec[0], spec[1], y, spec[2], spec[3])
    for sz in (-1.0, 1.0):
        _cannon(b, sz)


def _statue(b: ArenaArea, x: float, y: float, z: float) -> None:
    """Marguerite in gold, on her tub, trunk up."""
    for u in (-1.5, 1.3):
        for v in (-1.0, 1.0):
            b.box([x + u, y + 1.1, z + v], [1.2, 2.2, 1.1], GOLD_DARK, material="metal")
    b.box([x - 0.2, y + 3.6, z], [5.0, 3.0, 3.4], GOLD, material="metal")
    b.box([x - 3.1, y + 4.6, z], [2.4, 2.6, 2.4], GOLD, material="metal")
    for v in (-1.9, 1.9):
        b.box([x - 2.6, y + 4.7, z + v], [0.5, 2.8, 1.8], GOLD_DARK, material="metal")
        b.box([x - 4.6, y + 3.6, z + v * 0.4], [1.4, 0.4, 0.4], WHITE)
    b.box([x - 4.7, y + 5.4, z], [1.0, 1.0, 0.9], GOLD, material="metal")
    b.box([x - 5.2, y + 7.0, z], [0.8, 2.6, 0.8], GOLD, material="metal")


def _cart(b: ArenaArea, x: float, z: float, y: float, sign: str, colour: str) -> None:
    """A vendor's barrow: a glass case on wheels under a striped roof."""
    b.box([x, y + 2.0, z], [6.0, 2.2, 3.8], colour)
    b.box([x, y + 3.3, z], [6.4, 0.4, 4.2], GOLD)
    b.box([x, y + 4.7, z], [5.6, 2.4, 3.4], "#fff6d8", alpha=0.45)
    for dx in (-2.8, 2.8):
        for dz in (-1.7, 1.7):
            b.box([x + dx, y + 5.4, z + dz], [0.3, 4.0, 0.3], GOLD)
    for k in range(6):
        b.box([x - 2.9 + k * 1.16, y + 7.6, z], [1.16, 0.6, 5.0], (colour, CREAM)[k % 2])
    _wheel_pair(b, x - 1.6, z, "x", y, 2.0, 1.5)
    _text(b, x, y + 2.0, z - 1.9, 5.4, 1.3, "z-", sign, CREAM, RED_DARK)
    _text(b, x, y + 2.0, z + 1.9, 5.4, 1.3, "z+", sign, CREAM, RED_DARK)
    RIGS["one"].append(("ct_popcorn", x, y + 3.6, z, 0.0, {"floss": 1 if "FLOSS" in sign else 0}))
    _folk("vendor", x + 5.0, y, z, -math.pi / 2.0)
    _keep(rect(x - 4.0, x + 4.0, z - 3.0, z + 3.0))




def _cannon(b: ArenaArea, sz: float) -> None:
    """A cannon for people, on its own stage up the bank: hold E on the
    step behind it, and out you go -- over the wall, in through the crown of
    the Big Top and down onto the net."""
    x, z = CANNON[0], sz * CANNON[1]
    y = PADS["cannon%d" % (sz > 0)]
    slab(b, rect(x - 13.0, x + 8.0, z - 8.0, z + 8.0), y + 1.0, 1.0, "#5a3a8a", studs=True)
    for u in (-13.0, 8.0):
        b.box([x + u + (0.3 if u < 0 else -0.3), y + 1.06, z], [0.6, 0.12, 15.8], GOLD, collide=False)
    # the carriage: two cheeks and the wheels; the barrel is the client's
    top = y + 1.0
    for v in (-2.9, 2.9):
        b.box([x - 1.0, top + 2.0, z + v], [9.0, 2.0, 0.9], RED)
        b.box([x + 0.4, top + 3.6, z + v], [4.0, 1.4, 0.9], RED)
    b.box([x - 0.6, top + 1.6, z], [7.0, 1.6, 4.8], RED_DARK)
    b.box([x + 0.4, top + 3.6, z], [3.4, 2.4, 4.8], INK)
    _wheel_pair(b, x + 0.6, z, "x", top, 3.8, 2.7, GOLD_DARK)
    # the step up to the breech
    slab(b, rect(x - 10.0, x - 5.6, z - 3.0, z + 3.0), top + 1.2, 1.2, GOLD, studs=True)
    _flat(b, x - 7.8, top + 1.23, z, 4.0, 4.0, "ct_startrap", sticker=False)
    yaw = math.atan2(NET[0] - x, NET[2] - z)
    b.extra["cannons"].append({"p": b.at(x - 7.8, top + 1.3, z), "r": 4.4,
                               "muzzle": b.at(x + math.sin(yaw) * 8.6, top + 12.6, z + math.cos(yaw) * 8.6),
                               "to": b.at(*NET), "name": "the north cannon" if sz < 0 else "the south cannon"})
    RIGS["one"].append(("ct_cannon", x + 0.4, top + 4.4, z, yaw, {"i": len(b.extra["cannons"]) - 1}))
    for dz in (-6.6, 6.6):
        for k in range(3):
            for j in range(3 - k):
                b.sphere([x + 5.4 + (j - (2 - k) / 2.0) * 1.4, top + 0.75 + k * 1.2, z + dz], [1.5, 1.5, 1.5], INK, material="metal",
                         collide=False)
    # the board behind it
    bx = x - 12.4
    for v in (-6.0, 6.0):
        b.box([bx, top + 4.5, z + v], [0.8, 9.0, 0.8], GOLD_DARK)
    b.box([bx, top + 8.0, z], [0.7, 6.0, 13.2], NAVY)
    _text(b, bx - 0.35, top + 9.2, z, 12.0, 2.4, "x-", "HUMAN CANNONBALL", NAVY, GOLD)
    _text(b, bx - 0.35, top + 6.6, z, 12.0, 1.7, "x-", "NEXT DEPARTURE: YOU", NAVY, CREAM)
    _text(b, bx + 0.35, top + 8.0, z, 12.0, 3.4, "x+", "KEEP YOUR ELBOWS IN", NAVY, CREAM)
    _folk("gunner", x - 3.0, top, z - sz * 5.6, math.pi / 2.0 if sz < 0 else math.pi / 2.0)
    _keep(rect(x - 15.0, x + 12.0, z - 10.0, z + 10.0))


# ================================================================= the lines
def _railway(b: ArenaArea, land: Land, rng: random.Random) -> None:
    """What both lines have beside them: the yards they start from, their
    halts and their two termini, brake levers and coal, the peanut barrels
    and the clockwork mice."""
    # (their boards are left blank: the names go on in the circus's letters)
    start_yard(b, "a", LANE_A, 1.0, " ", RED, KEEP, post=GOLD_DARK, sign_bg=INK, sign_fg=GOLD)
    start_yard(b, "b", LANE_B, -1.0, " ", TEAL, KEEP, post=GOLD_DARK, sign_bg=INK, sign_fg=GOLD)
    terminus(b, "a", LANE_A, -1.0, " ", RED, KEEP, base=END_Y, sign_bg=INK, sign_fg=GOLD, house=_end_house)
    terminus(b, "b", LANE_B, 1.0, " ", TEAL, KEEP, base=END_Y, sign_bg=INK, sign_fg=GOLD, house=_end_house)
    for x, z, y, name in ((-349.0, -165.0, 12.0, "ANIMAL SIDING"), (-349.0, 165.0, 12.0, "MIDWAY YARD"),
                          (348.0, 165.0, END_Y + 12.0, "WINTER HALT"), (348.0, -165.0, END_Y + 12.0, "BANDWAGON STATION")):
        for facing in ("z+", "z-"):
            _letters(b, x, y, z + FACE_OUT[facing][1] * 0.25, name, 2.1, facing, depth=0.12)
    for lane, f, side, name, stage, roof in _halt_specs():
        x, z, _hx, _hz = common.depot_spot(LANE_OF[lane], f, side)
        _halt(b, lane, x, z, BASES[(lane, f)], -1.0 if z > 0 else 1.0, name, stage, roof)
    for lane, x, z, name, stage, roof in STAGE_HALTS:
        _halt(b, lane, x, z, PADS["stage" + lane], 1.0 if z > 0 else -1.0, name, stage, roof)
    for sz, start, end in ((-1.0, RED, TEAL), (1.0, TEAL, RED)):
        _dress(b, -371.0, -327.0, sz * 165.0, 10.8, start)
        _dress(b, 321.0, 375.0, sz * 165.0, END_Y + 10.8, end)
    levers_at(b, land, LANE_OF, LEVER_SPOTS, KEEP)
    common.place_coal(b, COAL, BASES, rng, KEEP)
    # ---- peanuts
    for sz in (-1.0, 1.0):
        for x, z in BARRELS:
            y = TOP if abs(x) < 112.0 else land.height(x, sz * z)
            _peanuts(b, x, sz * z, y)
        for x, z in DEEP_BARRELS:
            _peanuts(b, x, sz * z, UNDER)
    # ---- the clockwork mice, one on a stand either side of the tent
    for k, (x, z) in enumerate(MICE):
        y = PADS["mouse%d" % k]
        b.box([x, y + 0.4, z], [7.0, 0.8, 7.0], INK, studs=True)
        b.cyl([x, y + 1.9, z], [4.4, 2.2, 4.4], RED)
        b.cyl([x, y + 3.05, z], [4.8, 0.3, 4.8], GOLD, collide=False)
        _panel(b, x, y + 1.9, z - 2.22 if z > 0 else z + 2.22, 3.4, 1.9, "z-" if z > 0 else "z+", "ct_ringstar", sticker=True)
        for dx in (-3.1, 3.1):
            b.box([x + dx, y + 4.4, z + (2.9 if z > 0 else -2.9)], [0.5, 7.2, 0.5], GOLD_DARK)
        b.box([x, y + 7.6, z + (2.9 if z > 0 else -2.9)], [8.4, 2.6, 0.5], NAVY)
        for face, off in (("z-", -0.27), ("z+", 0.27)):
            _text(b, x, y + 7.6, z + (2.9 if z > 0 else -2.9) + off, 7.8, 2.1, face, "CLOCKWORK MOUSE", NAVY, GOLD)
        b.mark("mouse", x, y + 3.2, z, index=k)
        _keep(rect(x - 6.0, x + 6.0, z - 6.0, z + 6.0))


def _peanuts(b: ArenaArea, x: float, z: float, y: float) -> None:
    """A barrel of peanuts, heaped, two sacks leaning on it."""
    b.cyl([x, y + 1.9, z], [4.6, 3.8, 4.6], "#b0703c")
    for k in (0.6, 3.2):
        b.cyl([x, y + k, z], [4.8, 0.36, 4.8], GOLD_DARK, collide=False)
    b.sphere([x, y + 3.9, z], [4.0, 1.8, 4.0], "#e8c07a", collide=False)
    out = -1.0 if z > 0 else 1.0
    b.box([x + 3.3, y + 1.0, z + 0.6], [1.9, 2.0, 1.6], "#d8b888")
    b.box([x + 3.3, y + 2.2, z + 0.6], [1.0, 0.5, 0.8], RED, collide=False)
    _text(b, x, y + 1.9, z + out * 2.32, 3.4, 1.4, "z-" if out < 0 else "z+", "PEANUTS", CREAM, RED_DARK)
    b.mark("peanuts", x, y + 2.0, z)
    _keep(rect(x - 4.0, x + 4.0, z - 4.0, z + 4.0))


def _halt(b: ArenaArea, lane: str, x: float, z: float, y: float, s: float, name: str, stage: int, roof: str) -> None:
    """A halt, where a company comes back once its cart has passed: a
    boarded apron under a striped canopy on barber's poles, open toward
    ``s`` (+1 is +z) -- the line, or away from the tent it stands against --
    with its name over the edge."""
    path = LANE_OF[lane]
    slab(b, rect(x - 17.0, x + 17.0, z - 6.4, z + 6.4), y + 1.2, 1.5, PLANK, studs=True)
    for side in (-1.0, 1.0):
        b.box([x, y + 1.22, z + side * 5.9], [33.4, 0.06, 0.5], GOLD, collide=False)
        rails.stair(b, "x", x + side * 20.0, x + side * 17.0, z - 3.0, z + 3.0, y, y + 1.2, GOLD_DARK)
    for px in (x - 16.0, x - 5.5, x + 5.5, x + 16.0):
        _pole(b, px, z + s * 5.3, y + 1.2, y + 11.0, 0.45)
        _pole(b, px, z - s * 5.3, y + 1.2, y + 12.6, 0.45)
    # the canopy: three steps of board, a striped sheet lying down over them
    for za, zb, yy in ((-7.2, -2.4, 13.2), (-2.4, 2.4, 12.4), (2.4, 7.2, 11.6)):
        slab(b, rect(x - 18.0, x + 18.0, z + s * za, z + s * zb), y + yy, 0.8, CREAM)
    lean = math.atan2(2.4, 14.4)
    facing = "z+" if s > 0 else "z-"
    for k in range(3):
        b.box([x - 12.1 + k * 12.1, y + 13.2, z], [12.1, math.hypot(14.8, 2.4), 0.2], CREAM,
              r=[-(math.pi / 2.0 - lean), FACE_YAW[facing], 0.0], collide=False, decal="ct_gores" if roof == RED else "ct_gores2")
        _panel(b, x - 12.1 + k * 12.1, y + 10.6, z + s * 7.25, 12.1, 2.6, facing, "ct_valance1" if roof == RED else "ct_valance2",
               sticker=True)
    wide = len(name) * 1.6 + 2.0
    b.box([x, y + 14.8, z + s * 5.0], [wide, 2.8, 0.6], INK)
    _letters(b, x, y + 14.8, z + s * 5.3, name, 2.3, facing, depth=0.2)
    for e in (-wide / 2.0, wide / 2.0):
        _flag(x + e, y + 16.2, z + s * 5.0, 0 if roof == RED else 1, 1.1)
    best = min(range(int(TOTAL)), key=lambda d: (rails.at(path, d)[0] - x) ** 2 + (rails.at(path, d)[1] - z) ** 2)
    tx, tz, _yaw = rails.at(path, float(best))
    yaw = math.atan2(tx - x, tz - z)
    for u in (-13.0, -4.4, 4.4, 13.0):
        for w in (-1.7, 1.7):
            b.team_spawn(lane, x + u, y + 1.51, z + w, yaw, stage)
    b.mark("depot", x, y + 1.5, z, lane=lane, fraction=round(best / TOTAL, 4), name=name)
    _keep(rect(x - 22.0, x + 22.0, z - 11.0, z + 11.0))


def _dress(b: ArenaArea, x0: float, x1: float, z: float, y: float, roof: str) -> None:
    """The yards' and the termini's shelters, dressed: cream stripes on the
    roof, scallops along both edges of it, a flag at each end."""
    n = max(2, int(round((x1 - x0) / 6.0)))
    w = (x1 - x0) / n
    for k in range(n):
        if k % 2 == 0:
            slab(b, rect(x0 + k * w, x0 + (k + 1) * w, z - 4.3, z + 4.3), y + 0.14, 0.14, CREAM)
        for facing, oz in (("z+", 4.4), ("z-", -4.4)):
            if k % 2 == 0:
                _panel(b, x0 + (k + 1) * w, y - 1.3, z + oz, w * 2.0, 2.6, facing, "ct_valance1" if roof == RED else "ct_valance2",
                       sticker=True)
    for x in (x0 + 1.0, x1 - 1.0):
        _flag(x, y, z, 0 if roof == RED else 1, 1.4)


def _end_house(b: ArenaArea, area, sz: float, roof: str) -> None:
    """The house behind a terminus: a long striped shed open at both ends
    and onto the platform, a stepped roof with a cupola, the company's
    trophies down the middle of it."""
    x0, x1, z0, z1 = area
    y = END_Y
    mid = (x0 + x1) / 2.0
    cz = (z0 + z1) / 2.0
    colour = "#f0b0a0" if roof == RED else "#a8dcd4"
    near = "z-" if sz > 0 else "z+"
    building(b, area, y, 13.0, colour, roof_colour=roof, floor_colour=PLANK, lights=WARM, glass=True,
             doors={"x-": [(cz - 4.5, cz + 4.5, y + 9.5)], near: [(mid - 5.0, mid + 5.0, y + 9.5)]},
             windows={near: [(x0 + 4.0, mid - 9.0, y + 3.4, y + 9.4), (mid + 9.0, x1 - 4.0, y + 3.4, y + 9.4)]})
    threshold(b, area, "x-", (cz - 4.5, cz + 4.5), y0=y)
    threshold(b, area, near, (mid - 5.0, mid + 5.0), y0=y)
    gable(b, area, y + 14.2, roof, "x", 4, 1.5, 0.8)
    b.box([mid, y + 22.0, cz], [7.0, 3.6, 5.0], CREAM)
    cap = b.cone([mid, y + 26.4, cz], [10.0, 5.6, 8.6], CREAM, collide=False, decal="ct_gores" if roof == RED else "ct_gores2")
    cap["dw"] = 1
    _flag(mid, y + 29.0, cz, 0 if roof == RED else 1, 1.5)
    face = z0 if sz > 0 else z1
    for k in range(int((x1 - x0) // 6)):
        u = x0 + 3.0 + k * 6.0
        if abs(u - mid) > 8.0:
            b.box([u, y + 11.3, face - sz * 0.1], [3.0, 1.6, 0.4], (roof, CREAM)[k % 2], collide=False, r=[0.0, 0.001, 0.0])
    for k in range(3):
        u = mid - 14.0 + k * 14.0
        b.box([u, y + 1.6, cz + sz * 3.0], [3.4, 2.4, 3.4], NAVY)
        b.cyl([u, y + 3.6, cz + sz * 3.0], [1.0, 1.8, 1.0], GOLD, material="metal")
        b.sphere([u, y + 5.4, cz + sz * 3.0], [2.4, 2.4, 2.4], GOLD, material="metal")
    _keep(rect(x0 - 2.0, x1 + 2.0, z0 - 2.0, z1 + 2.0))


# =============================================================== the siding
def _siding(b: ArenaArea, land: Land, rng: random.Random) -> None:
    """The goods siding: the circus train being unloaded -- a gilded
    bandwagon on a flat car, Marguerite's own van, a cage on wheels -- hay
    by the stack, the elephants' water tank; and round both yards, cinders
    and boards underfoot."""
    y = 1.0
    # ---- both yards' floors, round the lines (they lie on the bare plate)
    for sz in (-1.0, 1.0):
        near, far = sorted((sz * 133.0, sz * 184.0))
        track = rect(-400.0, -312.0, sz * 150.0 - 2.9, sz * 150.0 + 2.9)
        plat = rect(-376.0, -322.0, min(sz * 159.0, sz * 171.0), max(sz * 159.0, sz * 171.0))
        steps = rect(-322.0, -319.0, min(sz * 162.0, sz * 168.0), max(sz * 162.0, sz * 168.0))
        for k, area in enumerate(carve(rect(-400.0, -312.0, near, far), [track, plat, steps])):
            slab(b, area, 0.1, 0.1, "#c0a088" if sz < 0 else "#c8b090", studs=True)
    # ---- a stub of track with the train on it
    rz = -118.0
    scenery.stub_track(b, -384.0, -292.0, rz, base=y)
    base = y
    # the engine at the far end
    scenery.locomotive(b, -368.0, rz, "x", -1.0, colour=TEAL_DARK, trim=GOLD, base=base, name="CLEMENTINE", tender=False)
    # Marguerite's van: tall doors open, straw on its floor, a ramp down
    vx = -340.0
    _van(b, vx, rz, base)
    # the flat car, a gilded wagon riding on it
    fx = -311.0
    b.box([fx, base + 1.35, rz], [24.0, 0.9, 6.4], RED_DARK, studs=True)
    for u in (-8.0, 8.0):
        b.box([fx + u, base + 0.62, rz], [5.0, 0.6, 4.6], INK)
        for v in (-1.6, 1.6):
            for w in (-1.4, 1.4):
                b.cyl([fx + u + w, base + 0.9, rz + v * 1.35], [1.5, 0.4, 1.5], "#3a2a2a", r=[math.pi / 2.0, 0.0, 0.0],
                      collide=False)
    _wagon(b, fx, rz, "x", base + 1.8, "gilt", RED, GOLD, 17.0, "THE GOLDEN GERTRUDE")
    # ---- hay, and the tank with its shower for elephants
    for x, z, n in ((-366.0, -96.0, 3), (-352.0, -84.0, 2), (-300.0, -84.0, 3), (-318.0, -92.0, 2)):
        _hay(b, x, z, y, n)
    _tank(b, -334.0, -86.0, y)
    for k, (x, z) in enumerate(((-290.0, -100.0), (-378.0, -104.0), (-292.0, -112.0))):
        _trunk(b, x, z, y, (NAVY, RED, TEAL)[k])
    _folk("hayer", -358.6, y, -96.0, -1.57)
    _folk("shouter", -326.0, y, -108.0, 2.6)
    _folk("carry", -346.0, y, -102.0, 1.2, q=(-304.0, y, -98.0))
    RIGS["beasts"].append(("horse", -318.0, y, -80.0, {"n": 3, "w": 30.0, "d": 12.0}))
    _keep(rect(-388.0, -286.0, -126.0, -76.0))


def _van(b: ArenaArea, x: float, z: float, y: float) -> None:
    """Marguerite's railway van: a coach-high box you can walk through,
    its doors slid back both sides, a ramp down from each."""
    c, l, w = SKYBLUE, 26.0, 7.6
    b.box([x, y + 1.0, z], [l, 1.0, w], INK)
    slab(b, rect(x - l / 2.0, x + l / 2.0, z - w / 2.0, z + w / 2.0), y + 2.0, 0.5, PLANK2)
    for u in (-9.0, 9.0):
        for v in (-1.0, 1.0):
            b.cyl([x + u, y + 0.95, z + v * (w / 2.0 - 0.6)], [1.8, 0.5, 1.8], "#3a2a2a", r=[math.pi / 2.0, 0.0, 0.0],
                  collide=False)
    for s in (-1.0, 1.0):
        holed_wall(b, "x", z + s * (w / 2.0 - 0.3), 0.6, x - l / 2.0, x + l / 2.0, y + 2.0, y + 13.0, c,
                   holes=[(x - 5.0, x + 5.0, y, y + 12.0)])
        b.box([x + s * (l / 2.0 - 0.3), y + 7.5, z], [0.6, 11.0, w - 1.2], c)
        b.box([x + 8.4, y + 7.2, z + s * (w / 2.0 + 0.24)], [7.0, 9.6, 0.36], "#3f98d0")
        # (the ramps: short steps, planked)
        flight(b, "z", z + s * (w / 2.0 + 5.0), z + s * w / 2.0, x - 4.0, x + 4.0, y, y + 2.0, WOOD_LIGHT, fill=y)
        _text(b, x - 9.0, y + 9.6, z + s * w / 2.0, 7.2, 1.6, "z+" if s > 0 else "z-", "THIS WAY UP", INK, GOLD)
        _panel(b, x - 9.0, y + 6.0, z + s * w / 2.0, 4.6, 5.0, "z+" if s > 0 else "z-", "ct_poster1")
    for k, inset in enumerate((-0.5, 0.9, 2.2)):
        slab(b, rect(x - l / 2.0 - 0.4, x + l / 2.0 + 0.4, z - w / 2.0 + inset, z + w / 2.0 - inset), y + 13.6 + k * 0.6, 0.6,
             (GOLD, CREAM, CREAM)[k])
    _keep(rect(x - l / 2.0 - 2.0, x + l / 2.0 + 2.0, z - 10.0, z + 10.0))


def _hay(b: ArenaArea, x: float, z: float, y: float, n: int = 3) -> None:
    """Bales stacked in steps, a fork stuck in the top one."""
    for k in range(n):
        for j in range(n - k):
            for i in range(2):
                b.box([x + (j - (n - k - 1) / 2.0) * 4.4 + k * 0.2, y + 1.1 + k * 2.2, z + (i - 0.5) * 3.2 + (k % 2) * 0.3],
                      [4.2, 2.2, 3.0], (STRAW, "#e4c04e")[(i + j + k) % 2], studs=True)
    b.box([x, y + 2.2 * n + 1.6, z], [0.24, 3.4, 0.24], WOOD_DARK, r=[0.24, 0.4, 0.1], collide=False)
    _keep(rect(x - n * 2.4, x + n * 2.4, z - 4.0, z + 4.0))


def _trunk(b: ArenaArea, x: float, z: float, y: float, colour: str = NAVY) -> None:
    """A travelling trunk, brass corners, a sticker from everywhere."""
    b.box([x, y + 1.5, z], [5.0, 3.0, 3.2], colour)
    b.box([x, y + 3.2, z], [5.2, 0.5, 3.4], colour)
    for dx in (-2.4, 2.4):
        b.box([x + dx, y + 1.6, z], [0.5, 3.3, 3.5], GOLD, collide=False)
    _panel(b, x, y + 1.6, z + 1.62, 2.6, 2.0, "z+", "ct_ringstar", sticker=True)
    _keep(rect(x - 3.5, x + 3.5, z - 2.6, z + 2.6))


def _tank(b: ArenaArea, x: float, z: float, y: float) -> None:
    """The water tank on its legs, a gallery round it to look out from and
    crates to get up there by; the hose from it makes a shower for whoever
    stands under it."""
    h = 15.0
    for dx in (-4.0, 4.0):
        for dz in (-4.0, 4.0):
            b.box([x + dx, y + h / 2.0, z + dz], [1.1, h, 1.1], WOOD_DARK)
    slab(b, rect(x - 8.0, x + 8.0, z - 8.0, z + 8.0), y + h + 0.6, 0.6, PLANK, studs=True)
    tank = b.cyl([x, y + h + 5.1, z], [9.4, 9.0, 9.4], CREAM, decal="ct_gores2")
    tank["dw"] = 1
    cap = b.cone([x, y + h + 11.4, z], [11.4, 3.6, 11.4], RED, collide=False)
    cap["r"] = [0.0, 0.01, 0.0]
    for k, (cx, ch) in enumerate(((10.4, 12.0), (14.6, 8.0), (18.8, 4.0))):
        b.box([x - cx, y + ch / 2.0, z], [4.2, ch, 5.0], (WOOD, WOOD_LIGHT, "#c89a5a")[k], studs=True)
        b.box([x + cx, y + ch / 2.0, z], [4.2, ch, 5.0], (WOOD, WOOD_LIGHT, "#c89a5a")[k], studs=True)
    b.mark("perch", x - 6.4, y + h + 0.8, z)
    RIGS["one"].append(("ct_shower", x, y + h, z + 6.4, 0.0, {"floor": y}))
    _keep(rect(x - 21.0, x + 21.0, z - 9.0, z + 9.0))


# ============================================================= the menagerie
def _pen(b: ArenaArea, area, y: float, gate: str, colour: str = WHITE) -> None:
    """A paddock's rails: white posts with gold caps, and a gate nobody has
    shut."""
    x0, x1, z0, z1 = area
    mid = (x0 + x1) / 2.0

    def run(axis: str, at: float, lo: float, hi: float) -> None:
        n = max(1, int(round((hi - lo) / 5.5)))
        for k in range(n + 1):
            u = lo + (hi - lo) * k / n
            p = [u, y + 1.9, at] if axis == "x" else [at, y + 1.9, u]
            b.box(p, [0.7, 3.8, 0.7], colour)
            b.box([p[0], y + 4.0, p[2]], [0.95, 0.5, 0.95], GOLD, collide=False)
        for h in (1.3, 2.8):
            size = [hi - lo, 0.4, 0.3] if axis == "x" else [0.3, 0.4, hi - lo]
            m = (lo + hi) / 2.0
            b.box([m, y + h, at] if axis == "x" else [at, y + h, m], size, colour)
    run("z", x0, z0, z1)
    run("z", x1, z0, z1)
    for side, at in (("z-", z0), ("z+", z1)):
        if side == gate:
            run("x", at, x0, mid - 5.0)
            run("x", at, mid + 5.0, x1)
            b.box([mid - 5.0 - 0.1, y + 1.9, at + (4.4 if side == "z+" else -4.4)], [0.3, 2.6, 8.0], GOLD)
        else:
            run("x", at, x0, x1)
    _keep(_grow(area, 2.0))


def _hoarding(b: ArenaArea, x: float, z: float, y: float, w: float, lines, facing: str = "z+", bg: str = RED_DARK,
              fg: str = CREAM, h: float = 7.0) -> None:
    """A painted board on two posts, solid."""
    for dx in (-w / 2.0 + 0.8, w / 2.0 - 0.8):
        b.box([x + dx, y + h / 2.0, z], [0.8, h, 0.8], GOLD_DARK)
    n = len(lines)
    b.box([x, y + h + n * 1.2, z], [w, n * 2.4 + 0.6, 0.7], bg)
    b.box([x, y + h + n * 2.4 + 0.5, z], [w + 0.8, 0.5, 1.1], GOLD)
    ox, oz = FACE_OUT[facing]
    for k, line in enumerate(lines):
        _text(b, x, y + h + (n - k - 0.5) * 2.4, z + oz * 0.36, w - 1.0, 2.0, facing, line, bg, fg)
    _keep(rect(x - w / 2.0 - 1.0, x + w / 2.0 + 1.0, z - 2.0, z + 2.0))


def _arch(b: ArenaArea, x: float, z: float, y: float, w: float, text: str, colour: str, bg: str, along: str = "x",
          h: float = 14.0) -> None:
    """An arch over a street: two barber's poles, a board from one to the
    other, a flag on each."""
    for s in (-1.0, 1.0):
        px, pz = (x + s * w / 2.0, z) if along == "x" else (x, z + s * w / 2.0)
        b.box([px, y + 0.9, pz], [2.8, 1.8, 2.8], NAVY)
        _pole(b, px, pz, y + 1.8, y + h + 4.0, 0.7)
        b.sphere([px, y + h + 4.7, pz], [1.9, 1.9, 1.9], GOLD, collide=False)
        _flag(px, y + h + 5.4, pz, 0 if colour == RED else 1, 1.2)
        _keep(rect(px - 2.5, px + 2.5, pz - 2.5, pz + 2.5))
    size = [w - 1.4, 3.6, 0.8] if along == "x" else [0.8, 3.6, w - 1.4]
    b.box([x, y + h + 0.6, z], size, bg)
    trim = [w - 1.4, 0.5, 1.2] if along == "x" else [1.2, 0.5, w - 1.4]
    for dy in (-1.4, 2.6):
        b.box([x, y + h + dy, z], trim, GOLD)
    for facing in (("z+", "z-") if along == "x" else ("x+", "x-")):
        ox, oz = FACE_OUT[facing]
        _text(b, x + ox * 0.42, y + h + 0.6, z + oz * 0.42, w - 3.0, 2.9, facing, text, bg, CREAM)


def _menagerie(b: ArenaArea, land: Land) -> None:
    """Menagerie Street: paddocks along it with the gates left open, so the
    zebras are out for a stroll, the giraffes are reading the posters and
    the lions are on the sofa.  Marguerite's stall says she is at work."""
    def ground_at(x: float, z: float) -> float:
        return land.height(x, z)
    for key, area in PENS.items():
        _pen(b, area, PADS[key], "z+")
    # ---- zebras: a shed with a striped roof
    y = PADS["zebra"]
    for x in (-306.0, -292.0):
        for z in (-243.0, -235.0):
            b.box([x, y + 4.0, z], [0.9, 8.0, 0.9], INK)
    for k in range(9):
        slab(b, rect(-308.0 + k * 2.0, -306.0 + k * 2.0, -245.0, -233.0), y + 8.8 + (k % 2) * 0.12, 0.8, (INK, WHITE)[k % 2])
    b.box([-299.0, y + 0.9, -241.0], [10.0, 1.8, 3.0], WOOD)
    b.box([-299.0, y + 1.9, -241.0], [9.4, 0.4, 2.4], STRAW)
    RIGS["beasts"].append(("zebra", -287.0, y, -229.0, {"n": 4, "w": 40.0, "d": 20.0, "avoid": [-309.0, -290.0, -246.0, -232.0]}))
    RIGS["beasts"].append(("zebra", -254.0, ground_at(-254.0, -219.0), -219.0, {"n": 2, "w": 20.0, "d": 10.0}))
    # ---- the lions' lounge
    y = PADS["lion"]
    b.box([-176.0, y + 0.06, -232.0], [22.0, 0.12, 16.0], "#c8485a", collide=False)
    for x, c in ((-181.0, PLUM), (-170.0, TEAL)):
        b.box([x, y + 1.1, -237.0], [8.0, 2.2, 4.0], c)
        b.box([x, y + 2.8, -238.6], [8.0, 2.2, 1.0], c)
        for dx in (-4.4, 4.4):
            b.box([x + dx, y + 1.6, -237.0], [0.9, 3.2, 4.0], c)
    b.box([-162.0, y + 3.0, -238.0], [0.5, 6.0, 0.5], GOLD)
    shade = b.cone([-162.0, y + 6.6, -238.0], [3.4, 2.2, 3.4], PINK, collide=False)
    shade["m"] = "neon"
    b.box([-152.0, y + 1.6, -238.0], [6.0, 3.2, 3.6], WOOD_DARK)
    _panel(b, -152.0, y + 6.0, -240.6, 5.6, 7.4, "z+", "ct_poster5")
    b.box([-152.0, y + 6.0, -240.9], [6.4, 8.2, 0.5], GOLD)
    b.box([-152.0, y + 1.0, -241.0], [0.8, 2.0, 0.6], GOLD_DARK)
    RIGS["one"].append(("ct_lions", -176.0, y, -233.0, 0.0, {"sofa": [[b.at(-181.0, y + 2.2, -236.6)[0], round(y + 2.2, 2),
                                                                      b.at(0.0, 0.0, -236.6)[2]],
                                                                     [b.at(-170.0, y + 2.2, -236.6)[0], round(y + 2.2, 2),
                                                                      b.at(0.0, 0.0, -236.6)[2]]]}))
    # ---- giraffes, and racks of greens high enough for them
    y = PADS["giraffe"]
    for x in (-122.0, -84.0):
        b.box([x, y + 7.0, -234.0], [0.9, 14.0, 0.9], WOOD_DARK)
        b.box([x, y + 13.4, -234.0], [6.0, 1.0, 2.6], WOOD)
        for k in range(3):
            b.box([x - 2.0 + k * 2.0, y + 14.4, -234.0], [2.2, 1.4, 2.8], ("#5cae4a", "#6fc258", "#4a9a3e")[k], collide=False)
    RIGS["beasts"].append(("giraffe", -102.0, y, -216.0, {"n": 3, "w": 52.0, "d": 34.0, "avoid": [-126.0, -78.0, -238.0, -230.0]}))
    # ---- Marguerite's stall, and the note on it
    x, z = -226.0, -238.0
    y = PADS["stall"]
    for dx in (-13.0, 13.0):
        b.box([x + dx, y + 6.5, z], [1.4, 13.0, 14.0], SKYBLUE)
    b.box([x, y + 6.5, z - 6.4], [24.6, 13.0, 1.2], "#3f98d0")
    for k in range(3):
        slab(b, rect(x - 14.4 + k * 1.6, x + 14.4 - k * 1.6, z - 7.8 + k * 1.8, z + 7.8 - k * 1.8), y + 14.0 + k, 1.0,
             (GOLD, RED, CREAM)[k])
    slab(b, rect(x - 12.3, x + 12.3, z - 5.8, z + 7.0), y + 0.4, 0.4, STRAW, studs=True)
    b.box([x, y + 11.6, z + 6.7], [24.6, 2.8, 0.6], INK)
    _letters(b, x, y + 11.6, z + 7.0, "MARGUERITE", 2.3, "z+", depth=0.3)
    b.box([x - 6.0, y + 1.6, z - 3.0], [8.0, 2.4, 4.0], PINK)
    b.box([x - 6.0, y + 3.0, z - 4.2], [7.4, 0.8, 1.2], WHITE)
    b.box([x + 6.0, y + 5.0, z - 5.7], [7.0, 7.4, 0.4], GOLD)
    _panel(b, x + 6.0, y + 5.0, z - 5.5, 6.2, 6.6, "z+", "ct_poster1")
    b.box([x + 1.0, y + 2.6, z + 7.4], [0.5, 5.2, 0.5], GOLD_DARK)
    b.box([x + 1.0, y + 5.4, z + 7.4], [9.0, 2.6, 0.4], CREAM)
    _text(b, x + 1.0, y + 5.4, z + 7.6, 8.6, 2.2, "z+", "GONE TO WORK", CREAM, RED_DARK)
    _keep(rect(x - 16.0, x + 16.0, z - 9.0, z + 10.0))
    # ---- the street itself: its arches, a keeper, visitors, a barrow
    for ax, text in ((-316.0, "MENAGERIE STREET"), (-138.0, "PLEASE FEED EVERYBODY")):
        _arch(b, ax, -219.0, ground_at(ax, -219.0), 18.0, text, RED, RED_DARK, along="z")
    _hoarding(b, -287.0, -212.0 + 0.0, ground_at(-287.0, -212.0), 15.0, ("ZEBRAS", "(back in 5 minutes)"), "z+", TEAL_DARK, h=5.0)
    _hoarding(b, -166.0, -211.4, ground_at(-166.0, -211.4), 14.0, ("LIONS", "(resting)"), "z+", PLUM, h=5.0)
    _hoarding(b, -102.0, -193.0, ground_at(-102.0, -193.0), 14.0, ("GIRAFFES", "LOOK UP"), "z+", RED_DARK, h=5.0)
    _cart(b, -204.0, -224.0 + 2.0, ground_at(-204.0, -222.0), "ICE CREAM", SKYBLUE)
    for spec in (("shopper", -268.0, -216.0, 2.9), ("family", -246.0, -223.4, 0.5), ("child", -243.0, -223.0, 0.4),
                 ("photo", -160.0, -213.8, 3.1), ("keeper2", -184.0, -221.0, 2.4), ("pointer", -110.0, -192.0, 3.0),
                 ("shopper", -146.0, -220.0, 1.2)):
        _folk(spec[0], spec[1], ground_at(spec[1], spec[2]), spec[2], spec[3])


# ============================================================= the big wheel
def _stack_stair(b: ArenaArea, x0: float, x1: float, z0: float, z1: float, y: float, h: float, flights: int, colour: str,
                 post: str, bar: str = CREAM) -> float:
    """A stair tower in the open: flights along x, back and forth, the
    landings at the two ends, posts at its corners.  It starts at ``x0``;
    returns the height it gets to."""
    land_w = 6.0
    mid = (z0 + z1) / 2.0
    rise = h / flights
    for k in range(flights):
        ya, yb = y + rise * k, y + rise * (k + 1)
        lo, hi = (z0, mid) if k % 2 == 0 else (mid, z1)
        near, far = (x0 + land_w, x1 - land_w) if k % 2 == 0 else (x1 - land_w, x0 + land_w)
        _gantry(b, "x", near, far, lo, hi, ya, yb, colour, post)
        end = rect(x1 - land_w, x1, z0, z1) if k % 2 == 0 else rect(x0, x0 + land_w, z0, z1)
        slab(b, end, yb, 0.7, colour, studs=True)
    for px in (x0 + 0.4, x1 - 0.4):
        for pz in (z0 + 0.4, z1 - 0.4):
            top = y + h - (rise if (px < (x0 + x1) / 2.0) == (flights % 2 == 1) else 0.0)
            b.box([px, (y + top - 0.7) / 2.0, pz], [0.8, top - 0.7 - y, 0.8], post)
    return y + h


def _big_wheel(b: ArenaArea) -> None:
    """The big wheel (the wheel itself turns, so it is the client's): its
    two pylons, the boards you get on from, and a stair up the near pylon
    to the greaser's gallery level with the axle."""
    x, z = WHEEL
    y = PADS["wheel"]
    axle = 36.0
    for s in (-1.0, 1.0):
        pz = z + s * 7.6
        b.box([x, y + 1.0, pz], [15.0, 2.0, 5.0], NAVY)
        for k in range(8):
            w = 9.0 - k * 0.7
            b.box([x, y + 2.0 + 4.3 * (k + 0.5), pz], [w, 4.3, 2.6], (RED, CREAM)[k % 2])
        b.box([x, y + axle + 0.9, pz], [5.0, 3.0, 3.0], GOLD)
        for e in (-1.0, 1.0):
            # the raking legs, for show
            b.box([x + e * 11.0, y + axle / 2.0 + 1.0, pz], [1.3, math.hypot(axle, 14.0), 1.3], GOLD_DARK,
                  r=[0.0, 0.0, e * math.atan2(14.0, axle)], collide=False)
    slab(b, rect(x - 12.0, x + 12.0, z - 4.8, z + 4.8), y + 2.2, 2.2, PLANK, studs=True)
    flight(b, "x", x + 17.0, x + 12.0, z - 4.0, z + 4.0, y, y + 2.2, GOLD, fill=y)
    flight(b, "x", x - 17.0, x - 12.0, z - 4.0, z + 4.0, y, y + 2.2, GOLD, fill=y)
    # the greaser's stair and gallery, on the side toward the town
    top = _stack_stair(b, x - 16.0, x + 16.0, z + 12.4, z + 24.0, y, 34.0, 4, PLANK, GOLD)
    slab(b, rect(x - 10.0, x + 16.0, z + 9.2, z + 12.4), top, 0.7, PLANK, studs=True)
    _rail(b, "x", z + 9.5, x - 10.0, x + 16.0, top, colour=GOLD, bar=RED)
    _rail(b, "z", x - 9.7, z + 9.8, z + 12.2, top, colour=GOLD, bar=RED)
    b.mark("perch", x - 13.0, top + 0.4, z + 20.0)
    RIGS["one"].append(("ct_bigwheel", x, y + axle + 0.9, z, 0.0, {"r": 28.0, "n": 12}))
    _board(b, x + 21.0, z + 14.0, y, 71.0)
    _booth(b, x + 23.0, z - 8.0, y, "THE BIG WHEEL", RED, "ct_gores", "x+")
    _folk("queue", x + 19.0, y, z + 1.6, -1.57)
    _folk("child", x + 21.4, y, z + 1.2, -1.57)
    _folk("queue", x + 24.0, y, z + 1.8, -1.57)
    _keep(rect(x - 34.0, x + 29.0, z - 18.0, z + 27.0))


def _board(b: ArenaArea, x: float, z: float, y: float, v: float) -> None:
    """A teeterboard: stand on the low end and somebody heavy lands on the
    other -- it throws you ``v`` up."""
    b.box([x, y + 0.3, z], [5.6, 0.6, 5.6], RED)
    _flat(b, x, y + 0.63, z, 5.2, 5.2, "ct_startrap", sticker=False)
    b.box([x + 6.4, y + 1.2, z], [1.6, 2.4, 4.0], GOLD)
    b.extra["springs"].append({"p": b.at(x, y + 0.6, z), "r": 2.6, "v": v, "kind": "board"})
    RIGS["one"].append(("ct_board", x + 6.4, y + 2.5, z, 0.0, {"i": len(b.extra["springs"]) - 1}))
    _keep(rect(x - 4.0, x + 14.0, z - 4.0, z + 4.0))


# ========================================================== the water circus
def _water_circus(b: ArenaArea) -> None:
    """The water circus: a glass-sided tank of a pool with the seals' tubs
    at one end, benches up the bank behind it, and a tower to dive from into
    a barrel."""
    x0, x1, z0, z1 = POOL
    y = PADS["pool"]
    for area in (rect(x0, x1, z0, z0 + 1.4), rect(x0, x1, z1 - 1.4, z1), rect(x0, x0 + 1.4, z0 + 1.4, z1 - 1.4),
                 rect(x1 - 1.4, x1, z0 + 1.4, z1 - 1.4)):
        slab(b, area, y + 2.0, 2.0, "#3a6ad0")
        slab(b, area, y + 2.4, 0.4, CREAM)
    slab(b, rect(x0 + 1.4, x1 - 1.4, z0 + 1.4, z1 - 1.4), y + 0.12, 0.12, "#2a9ac8")
    b.box([(x0 + x1) / 2.0, y + 0.9, (z0 + z1) / 2.0], [x1 - x0 - 2.8, 1.5, z1 - z0 - 2.8], "#4ad0f0", collide=False,
          material="glass", alpha=0.6)
    for k in range(9):
        _panel(b, x0 + 3.4 + k * 6.7, y + 1.0, z1, 3.0, 1.7, "z+", "ct_ringstar", sticker=True)
    # the seals' tubs, on an island at the west end
    slab(b, rect(x0 + 3.0, x0 + 19.0, z0 + 7.0, z1 - 7.0), y + 2.0, 1.9, "#f4d088", studs=True)
    tubs = []
    for k, (tx, tz, h) in enumerate(((x0 + 6.4, z0 + 10.4, 1.8), (x0 + 11.0, (z0 + z1) / 2.0, 2.8), (x0 + 15.6, z1 - 10.4, 1.8))):
        _tub(b, tx, tz, y + 2.0, 2.2, h, (RED, TEAL, PLUM)[k])
        tubs.append([round(v, 2) for v in b.at(tx, y + 2.0 + h, tz)])
    RIGS["one"].append(("ct_seals", x0 + 11.0, y + 3.0, (z0 + z1) / 2.0, 0.0,
                        {"tubs": tubs, "pool": [b.at(x0 + 24.0, 0.0, 0.0)[0], b.at(x1 - 5.0, 0.0, 0.0)[0],
                                                b.at(0.0, 0.0, z0 + 5.0)[2], b.at(0.0, 0.0, z1 - 5.0)[2]], "water": round(y + 1.6, 2)}))
    # the benches
    scenery.grandstand(b, rect(x0 + 4.0, x1 - 2.0, z0 - 19.0, z0 - 7.0), "z+", y, 4, CREAM, TEAL)
    for k in range(3):
        RIGS["crowd"].append((x0 + 7.0, x1 - 5.0, round(y + 1.2 * (k + 1), 2), z0 - 9.2 - 3.0 * k, 0.0, 20 + k))
    # the tower, and the barrel at the foot of it
    dx, dz = DIVE
    for sx in (-2.6, 2.6):
        for sz in (-2.6, 2.6):
            b.box([dx + 8.0 + sx, y + 20.0, dz + sz], [0.8, 40.0, 0.8], RED)
    for k in range(9):
        yy = y + 4.4 * (k + 1)
        for e in (-2.6, 2.6):
            b.box([dx + 8.0, yy, dz + e], [4.4, 0.5, 0.5], CREAM)
            b.box([dx + 8.0 + e, yy, dz], [0.5, 0.5, 4.4], CREAM)
    slab(b, rect(dx + 3.4, dx + 11.4, dz - 3.4, dz + 3.4), y + 40.8, 0.8, GOLD)
    b.box([dx + 1.0, y + 41.0, dz], [5.0, 0.4, 2.2], WHITE)
    barrel = b.cyl([dx - 4.0, y + 2.2, dz], [6.4, 4.4, 6.4], WOOD)
    for h in (0.8, 3.6):
        b.cyl([dx - 4.0, y + h, dz], [6.6, 0.4, 6.6], GOLD, collide=False)
    b.cyl([dx - 4.0, y + 4.3, dz], [5.6, 0.3, 5.6], "#4ad0f0", collide=False)
    RIGS["one"].append(("ct_diver", dx + 1.0, y + 41.2, dz, 0.0, {"to": [round(v, 2) for v in b.at(dx - 4.0, y + 4.4, dz)],
                                                                 "foot": [round(v, 2) for v in b.at(dx + 4.6, y, dz + 4.4)]}))
    _hoarding(b, dx + 8.0, dz + 9.0, y, 16.0, ("HIGH DIVING", "INTO A BARREL", "(he asked for it)"), "z+", TEAL_DARK, h=4.0)
    _arch(b, 6.0, z1 + 10.0, y, 26.0, "THE WATER CIRCUS", TEAL, "#2a5ab0")
    for spec in (("child", -10.0, z1 + 3.6, 3.14), ("family", 14.0, z1 + 4.0, 3.1), ("photo", 24.0, z1 + 4.4, 3.0)):
        _folk(spec[0], spec[1], y, spec[2], spec[3])
    _keep(rect(x0 - 5.0, x1 + 32.0, z0 - 21.0, z1 + 8.0))


# ======================================================== the balloon field
def _balloon_field(b: ArenaArea) -> None:
    """A gas balloon on its tether (it bobs: it is the client's), the ring of
    sandbags, the winch, the ground crew holding on."""
    x, z = BALLOON
    y = PADS["balloon"]
    for k in range(16):
        a = math.tau * k / 16.0
        if k % 4 == 2:
            continue
        b.box([x + round(math.cos(a) * 11.0, 1), y + 0.7, z + round(math.sin(a) * 11.0, 1)], [2.6, 1.4, 2.6], "#d8b888")
    slab(b, rect(x - 5.0, x + 5.0, z - 5.0, z + 5.0), y + 1.0, 1.0, PLANK, studs=True)
    b.box([x + 7.6, y + 1.4, z], [3.0, 2.8, 4.0], TEAL_DARK)
    b.cyl([x + 7.6, y + 3.4, z], [2.4, 3.4, 2.4], GOLD, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    RIGS["one"].append(("ct_balloon", x, y, z, 0.0, {"h": 30.0}))
    _hoarding(b, x - 14.0, z + 13.4, y, 14.0, ("BALLOON RIDES", "UP: 2p  DOWN: 5p"), "z+", NAVY, h=4.0)
    _folk("holder", x - 6.6, y, z + 6.6, 2.4)
    _folk("holder", x - 6.6, y, z - 6.6, 0.8)
    _folk("shouter", x + 12.6, y, z + 8.0, -2.2)
    _keep(rect(x - 15.0, x + 15.0, z - 15.0, z + 16.0))


# ====================================================== the clown fire station
def _fire_station(b: ArenaArea) -> None:
    """The clowns' fire station: a brick engine house with its doors open
    and a queue at the pump, a stair to the bunk room over it, the pole
    down, and a roof with the bell -- there is a jumping sheet out in front
    that is better at up."""
    x0, x1, z0, z1 = FIREHOUSE
    y = PADS["fire"]
    mid = (x0 + x1) / 2.0
    cz = (z0 + z1) / 2.0
    wall, trim = "#d84a34", CREAM
    building(b, FIREHOUSE, y, 13.0, wall, roof=False, floor_colour="#c8c0b8", glass=True,
             doors={"z+": [(x0 + 5.0, x0 + 18.0, y + 11.0), (x1 - 18.0, x1 - 5.0, y + 11.0)], "x-": [(cz - 4.0, cz + 4.0, y + 9.0)],
                    "z-": [(mid - 4.0, mid + 4.0, y + 9.0)]},
             windows={"x+": [(z0 + 6.0, z0 + 14.0, y + 3.0, y + 9.0), (z1 - 14.0, z1 - 6.0, y + 3.0, y + 9.0)]})
    for a, c, side in ((x0 + 5.0, x0 + 18.0, "z+"), (x1 - 18.0, x1 - 5.0, "z+"), (cz - 4.0, cz + 4.0, "x-"), (mid - 4.0, mid + 4.0, "z-")):
        threshold(b, FIREHOUSE, side, (a, c), y0=y)
    # the bunk room's floor, open over the stair and round the pole
    well = rect(x1 - 20.0, x1 - 3.0, z0 + 2.0, z0 + 8.0)
    hole = rect(x0 + 6.0, x0 + 12.0, z0 + 6.0, z0 + 12.0)
    fl = y + 14.0
    plate(b, carve(FIREHOUSE, [well, hole]), fl, 1.0, PLANK, studs=True)
    flight(b, "x", x1 - 20.0, x1 - 3.0, well[2], well[3], y + 0.4, fl, TEAL, fill=y + 0.4, lights=GOLD)
    _rail(b, "x", well[3] + 0.3, well[0], well[1] - 0.6, fl, colour=GOLD, bar=RED)
    b.cyl([x0 + 9.0, y + 7.6, z0 + 9.0], [0.9, 14.4 + 6.0, 0.9], GOLD, material="metal")
    building(b, FIREHOUSE, fl, 11.0, wall, roof_colour="#7a3a4a", glass=True, lights=WARM,
             windows={"z+": [(x0 + 6.0, x0 + 16.0, fl + 3.0, fl + 8.6), (x1 - 16.0, x1 - 6.0, fl + 3.0, fl + 8.6)],
                      "x-": [(z0 + 8.0, z0 + 16.0, fl + 3.0, fl + 8.6), (z1 - 14.0, z1 - 6.0, fl + 3.0, fl + 8.6)]},
             doors={"x+": [(cz - 4.0, cz + 4.0, fl + 9.0)]}, parapet=2.4, parapet_gaps={"x+": [(cz + 6.0, cz + 13.0)]},
             roof_holes=[])
    roof = fl + 11.0 + 1.2
    # a balcony at the back and the stair from it up to the roof
    slab(b, rect(x1, x1 + 7.0, cz - 9.0, cz + 5.0), fl, 0.8, PLANK2, studs=True)
    b.box([x1 + 6.4, (y + fl - 0.8) / 2.0, cz - 8.4], [0.9, fl - 0.8 - y, 0.9], trim)
    b.box([x1 + 6.4, (y + fl - 0.8) / 2.0, cz + 4.4], [0.9, fl - 0.8 - y, 0.9], trim)
    _gantry(b, "z", cz - 5.0, cz + 13.0, x1 + 1.2 + 0.0, x1 + 6.8, fl, roof, PLANK, GOLD)
    slab(b, rect(x1, x1 + 6.8, cz + 13.0, cz + 18.0), roof, 0.8, PLANK2, studs=True)
    b.box([x1 + 6.2, (y + roof - 0.8) / 2.0, cz + 17.4], [0.9, roof - 0.8 - y, 0.9], trim)
    b.mark("perch", mid, roof + 0.4, cz)
    # quoins, the cornice, the name
    for x in (x0, x1):
        for k in range(8):
            b.box([x, y + 1.7 + k * 3.3, z1 + 0.12], [2.2 if k % 2 else 3.0, 1.6, 0.5], trim)
    b.box([mid, y + 13.4, z1 + 0.3], [x1 - x0, 1.2, 0.6], trim)
    b.box([mid, roof - 0.6, z1 + 0.3], [x1 - x0, 1.2, 0.6], trim)
    b.box([mid, y + 11.8, z1 + 0.3], [7.0, 2.0, 0.6], GOLD)
    _text(b, mid, y + 11.8, z1 + 0.6, 6.6, 1.6, "z+", "HONK", GOLD, RED_DARK)
    b.box([mid, roof + 4.4, z1 - 0.9], [36.0, 4.0, 0.8], INK)
    b.box([mid, roof + 2.4, z1 - 0.9], [37.0, 0.6, 1.4], GOLD)
    for dx in (-12.0, 12.0):
        b.box([mid + dx, roof + 1.2, z1 - 0.9], [0.8, 2.0, 0.8], GOLD_DARK)
    _letters(b, mid, roof + 4.4, z1 - 0.5, "CLOWN FIRE BRIGADE", 2.8, "z+")
    # the hose tower and its bell
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            b.box([x0 + 8.0 + sx * 3.0, roof + 5.0, z0 + 8.0 + sz * 3.0], [0.9, 10.0, 0.9], trim)
    cap = b.cone([x0 + 8.0, roof + 12.6, z0 + 8.0], [10.0, 5.4, 10.0], CREAM, collide=False, decal="ct_gores")
    cap["dw"] = 1
    b.box([x0 + 8.0, roof + 10.2, z0 + 8.0], [7.4, 0.5, 7.4], GOLD)
    RIGS["one"].append(("ct_firebell", x0 + 8.0, roof + 9.4, z0 + 8.0, 0.0, {}))
    # ---- inside: hooks with very big boots, buckets, the bunks upstairs
    for k in range(5):
        zz = z0 + 12.0 + k * 3.6
        b.box([x1 - 3.0, y + 1.0, zz], [1.8, 1.2, 1.4], INK)
        b.box([x1 - 2.6, y + 2.4, zz], [1.0, 1.8, 1.4], INK)
        b.box([x1 - 2.4, y + 5.4, zz], [0.8, 3.0, 2.2], (GOLD, RED)[k % 2])
    for k in range(4):
        b.box([x0 + 6.0 + k * 8.6, fl + 1.0, z1 - 6.4], [4.4, 2.0, 7.6], CREAM)
        b.box([x0 + 6.0 + k * 8.6, fl + 2.2, z1 - 5.4], [4.6, 0.5, 5.4], (RED, TEAL, GOLD, PINK)[k])
        b.box([x0 + 6.0 + k * 8.6, fl + 2.3, z1 - 9.2], [3.2, 0.7, 1.6], WHITE)
    # ---- outside: the engine, the queue of clowns, the sheet
    RIGS["one"].append(("ct_fireengine", x0 + 11.5, y + 0.4, z1 - 8.0, 0.0,
                        {"out": [round(v, 2) for v in b.at(x0 + 11.5, y, z1 + 13.0)]}))
    sx, sz = x1 + 15.0, z1 + 4.0
    _pad_sheet(b, sx, sz, PADS["sheet0"], 62.0)
    for k in range(6):
        _folk("clownq", mid + 6.0 + (k % 2) * 0.8, y, z1 + 4.0 + k * 2.6, math.pi - 0.2, n=k)
    _keep(rect(x0 - 5.0, x1 + 9.0, z0 - 5.0, z1 + 22.0))


def _pad_sheet(b: ArenaArea, x: float, z: float, y: float, v: float, drum: bool = False) -> None:
    """A jumping sheet held out tight by its crew (or a drum as big as a
    room): land on it and up you go."""
    if drum:
        d = b.cyl([x, y + 1.0, z], [10.4, 2.0, 10.4], CREAM, decal="ct_gores")
        d["dw"] = 1
        b.cyl([x, y + 2.05, z], [10.0, 0.16, 10.0], WHITE)
        for h in (0.2, 1.8):
            b.cyl([x, y + h, z], [10.7, 0.36, 10.7], GOLD)
    else:
        b.box([x, y + 0.6, z], [8.4, 1.2, 8.4], RED)
        b.box([x, y + 1.26, z], [7.6, 0.12, 7.6], WHITE)
        _flat(b, x, y + 1.35, z, 5.4, 5.4, "ct_target")
    top = y + (2.13 if drum else 1.32)
    b.extra["springs"].append({"p": b.at(x, top, z), "r": 3.9, "v": v, "kind": "drum" if drum else "sheet"})
    RIGS["one"].append(("ct_sheet", x, top, z, 0.0, {"i": len(b.extra["springs"]) - 1, "drum": 1 if drum else 0}))
    _keep(rect(x - 8.0, x + 8.0, z - 8.0, z + 8.0))


# ================================================================ the midway
def _stall(b: ArenaArea, x: float, z: float, y: float, facing: str, name: str, kind: str, k: int, w: float = 14.0) -> None:
    """A stall on the midway: a counter under a striped roof, its game (or
    its fryer) behind it, whoever runs it leaning on the counter."""
    s = 1.0 if facing == "z+" else -1.0
    c, c2 = ((RED, CREAM), (TEAL, CREAM), (GOLD, PLUM), (PINK, WHITE), (SKYBLUE, CREAM), (LILAC, CREAM))[k % 6]
    d = 8.6
    front, back = z + s * d / 2.0, z - s * d / 2.0
    slab(b, rect(x - w / 2.0, x + w / 2.0, z - d / 2.0, z + d / 2.0), y + 0.3, 0.3, PLANK)
    b.box([x, y + 1.9, front - s * 0.8], [w - 1.4, 3.2, 1.6], c)
    b.box([x, y + 3.6, front - s * 0.7], [w - 1.0, 0.3, 2.2], CREAM)
    b.box([x, y + 5.0, back + s * 0.3], [w, 9.4, 0.6], c2)
    for sx in (-1.0, 1.0):
        b.box([x + sx * (w / 2.0 - 0.3), y + 5.0, z - s * 0.6], [0.6, 9.4, d - 2.4], c)
        b.box([x + sx * (w / 2.0 - 0.35), y + 5.0, front - s * 0.4], [0.7, 9.4, 0.7], GOLD)
    edge = z - s * (d / 2.0 + 0.4) + s * 10.2
    slab(b, rect(x - w / 2.0 - 0.5, x + w / 2.0 + 0.5, min(z - s * (d / 2.0 + 0.4), edge - s * 0.6), max(z - s * (d / 2.0 + 0.4), edge - s * 0.6)),
         y + 10.4, 0.8, c2)
    lean = math.atan2(1.9, 10.4)
    b.box([x, y + 11.4, (z - s * (d / 2.0 + 0.6) + edge) / 2.0], [w + 1.4, math.hypot(10.6, 1.9), 0.3], c2,
          r=[-(math.pi / 2.0 - lean), FACE_YAW[facing], 0.0], collide=False,
          decal={RED: "ct_gores", TEAL: "ct_gores2", GOLD: "ct_gores3", PINK: "ct_gores4"}.get(c, "ct_gores2"))
    _panel(b, x, y + 8.6, edge, w + 1.2, 2.6, facing, "ct_valance1" if c in (RED, PINK, GOLD) else "ct_valance2", sticker=True)
    b.box([x, y + 12.8, edge - s * 1.0], [w - 1.0, 2.6, 0.6], INK)
    _text(b, x, y + 12.8, edge - s * 0.7, w - 1.6, 2.1, facing, name, INK, "#ffe08a")
    # ---- what is on it
    if kind == "hoopla":
        for i in range(5):
            for j in range(2):
                b.box([x - 4.8 + i * 2.4, y + 1.6 + j * 0.9, z - s * (0.4 + j * 1.8)], [0.5, 2.6 + j * 1.8, 0.5],
                      (RED, TEAL)[(i + j) % 2])
        _bears(b, x, y + 5.6, back + s * 1.1, 5, facing)
        b.box([x, y + 5.4, back + s * 1.1], [w - 2.0, 0.4, 1.4], PLANK2)
    elif kind == "coconuts":
        for i in range(5):
            b.box([x - 4.8 + i * 2.4, y + 2.4, z - s * 1.6], [0.5, 4.2, 0.5], CREAM)
            b.cyl([x - 4.8 + i * 2.4, y + 4.7, z - s * 1.6], [1.1, 0.5, 1.1], RED, collide=False)
            b.sphere([x - 4.8 + i * 2.4, y + 5.6, z - s * 1.6], [1.5, 1.5, 1.5], "#8a5a3a", collide=False)
    elif kind == "ducks":
        b.box([x, y + 2.6, z - s * 1.8], [w - 2.0, 3.4, 1.2], "#2a6ad0")
        b.box([x, y + 5.6, z - s * 2.7], [w - 2.0, 3.0, 0.6], "#3a8ae0")
        RIGS["one"].append(("ct_ducks", x, y + 4.4, z - s * 1.8, 0.0 if s > 0 else math.pi, {"w": w - 3.0}))
    elif kind == "pie":
        b.box([x, y + 5.2, back + s * 0.75], [6.6, 6.6, 0.3], NAVY)
        _panel(b, x, y + 5.2, back + s * 0.9, 6.0, 6.0, facing, "ct_clownface", sticker=True)
        for i in range(5):
            b.cyl([x - 4.0 + i * 2.0, y + 3.9, front - s * 0.8], [1.3, 0.3, 1.3], "#e8b860", collide=False)
            b.sphere([x - 4.0 + i * 2.0, y + 4.2, front - s * 0.8], [1.1, 0.7, 1.1], WHITE, collide=False)
        for dx, dy in ((-4.6, 2.0), (4.8, 6.4), (4.2, 1.6), (-4.4, 7.0)):
            b.sphere([x + dx, y + dy, back + s * 0.7], [2.2, 2.0, 0.5], WHITE, collide=False)
    elif kind == "teddies":
        for j in range(3):
            b.box([x, y + 1.4 + j * 2.6, back + s * 1.2], [w - 2.0, 0.4, 1.6], PLANK2)
            _bears(b, x, y + 1.6 + j * 2.6, back + s * 1.2, 5, facing, j)
    elif kind == "apples":
        for i in range(7):
            b.cyl([x - 4.8 + i * 1.6, y + 4.3, front - s * 0.8], [0.14, 1.4, 0.14], CREAM, collide=False)
            b.sphere([x - 4.8 + i * 1.6, y + 5.2, front - s * 0.8], [1.1, 1.0, 1.1], (RED, "#c81a2a")[i % 2], collide=False)
        _panel(b, x, y + 5.6, back + s * 0.6, 10.0, 6.4, facing, "ct_shelf")
    elif kind == "dogs":
        b.box([x - 2.4, y + 2.0, z - s * 1.4], [5.0, 3.4, 3.0], STEEL_WHITE, material="metal")
        for i in range(6):
            b.box([x - 4.2 + i * 0.8, y + 3.85, z - s * 1.4], [0.5, 0.36, 2.0], "#c8582a", collide=False)
        RIGS["one"].append(("ct_steam", x - 2.4, y + 4.4, z - s * 1.4, 0.0, {"seed": k}))
        b.box([x + 3.6, y + 6.0, back + s * 1.4], [1.6, 1.6, 6.0 * 0.4], "#e8b860")
        b.box([x + 3.6, y + 6.4, back + s * 1.5], [0.9, 0.9, 6.4 * 0.45], "#c8482a")
    elif kind == "cake":
        for i, (r, h, col) in enumerate(((5.2, 2.0, PINK), (3.8, 1.8, WHITE), (2.4, 1.6, PINK))):
            b.cyl([x, y + 1.3 + (0.0, 1.9, 3.6)[i], z - s * 1.6], [r, h, min(r, 4.6)], col)
        for i in range(5):
            b.cyl([x - 1.0 + i * 0.5, y + 6.2, z - s * 1.6], [0.16, 0.9, 0.16], (GOLD, SKYBLUE)[i % 2], collide=False)
    elif kind == "darts":
        rng = random.Random(k)
        for i in range(8):
            for j in range(4):
                b.sphere([x - 4.9 + i * 1.4, y + 2.4 + j * 1.5, back + s * 1.0], [1.2, 1.35, 1.0],
                         rng.choice((RED, GOLD, TEAL, PINK, SKYBLUE, LILAC)), collide=False)
    _folk("stallholder", x + (4.6 if k % 2 else -4.6), y + 0.3, front - s * 2.8, 0.0 if s > 0 else math.pi, n=k)
    _keep(rect(x - w / 2.0 - 1.0, x + w / 2.0 + 1.0, z - 6.5, z + 6.5))


def _bears(b: ArenaArea, x: float, y: float, z: float, n: int, facing: str, off: int = 0) -> None:
    """A shelf of prize bears, square as everything else."""
    s = 1.0 if facing == "z+" else -1.0
    for i in range(n):
        c = ("#c8864a", PINK, "#8a5a3a", SKYBLUE, "#f0d090")[(i + off) % 5]
        bx = x + (i - (n - 1) / 2.0) * 2.3
        b.box([bx, y + 0.6, z], [1.1, 1.2, 0.8], c, collide=False)
        b.box([bx, y + 1.65, z + s * 0.05], [1.0, 0.9, 0.9], c, collide=False)
        for e in (-0.45, 0.45):
            b.box([bx + e, y + 2.2, z], [0.4, 0.4, 0.3], c, collide=False)
        b.box([bx, y + 1.5, z + s * 0.55], [0.5, 0.36, 0.2], CREAM, collide=False)


def _midway(b: ArenaArea, land: Land) -> None:
    """The midway: a sawdust street of stalls nose to nose, the high striker
    ringing its bell at the head of it and the steam organ at the foot."""
    def g(x: float, z: float) -> float:
        return land.height(x, z)
    south = (("HOOPLA", "hoopla"), ("DUCK SHOOT", "ducks"), ("TOFFEE APPLES", "apples"), ("PIE A CLOWN", "pie"),
             ("EVERYBODY WINS", "teddies"), ("HOT DOGS", "dogs"), ("COCONUT SHY", "coconuts"), ("GUESS THE CAKE", "cake"))
    for k, (name, kind) in enumerate(south):
        x = -302.0 + k * 21.0
        if k == 4:
            x += 1.0
        y = PADS["stallS%d" % k]
        _stall(b, x, 233.0, y, "z-", name, kind, k)
    for k, (x, name, kind) in enumerate(((-300.0, "BALLOONS & DARTS", "darts"), (-279.0, "HOOPLA", "hoopla"),
                                         (-258.0, "BEARS, ASSORTED", "teddies"), (-168.0, "PIE A CLOWN", "pie"),
                                         (-147.0, "STICKY THINGS", "apples"))):
        _stall(b, x, 205.4, PADS["stallN%d" % k], "z+", name, kind, k + 2)
    for ax, text in ((-316.0, "THE MIDWAY"), (-134.0, "MIND THE GAP (IN THE FENCE)")):
        _arch(b, ax, MIDWAY_Z, g(ax, MIDWAY_Z), 18.0, text, TEAL, TEAL_DARK, along="z")
    # ---- the high striker
    x, z = -326.0, 236.0
    y = PADS["striker"]
    b.box([x, y + 0.6, z], [6.0, 1.2, 6.0], NAVY)
    for k in range(7):
        b.box([x, y + 1.2 + 3.6 * (k + 0.5), z + 1.2], [2.6, 3.6, 0.9], (CREAM, RED)[k % 2])
    b.box([x, y + 27.6, z + 1.2], [5.0, 2.4, 1.2], GOLD)
    b.sphere([x, y + 30.0, z + 1.2], [2.6, 2.6, 2.6], GOLD, material="metal", collide=False)
    b.box([x, y + 1.4, z - 2.0], [2.0, 0.5, 2.0], RED)
    RIGS["one"].append(("ct_striker", x, y + 1.2, z, 0.0, {"h": 25.6}))
    _keep(rect(x - 6.0, x + 6.0, z - 9.0, z + 5.0))
    # ---- the steam organ
    x, z = -118.0, 219.0
    y = PADS["organ"]
    b.box([x, y + 1.4, z], [6.0, 1.6, 17.0], INK)
    for dz in (-6.0, 6.0):
        _wheel_pair(b, x, z + dz, "z", y, 3.1, 2.2)
    b.box([x + 0.6, y + 6.6, z], [4.6, 8.8, 16.0], RED)
    for dz in (-7.6, 7.6):
        b.box([x - 0.1, y + 7.0, z + dz], [6.4, 10.4, 1.7], GOLD)
        b.sphere([x - 0.2, y + 13.2, z + dz], [2.2, 2.2, 2.2], RED, collide=False)
    b.box([x, y + 12.0, z], [6.4, 1.0, 17.4], CREAM)
    _panel(b, x - 1.7, y + 4.4, z, 13.0, 3.4, "x-", "ct_gilt")
    _text(b, x - 3.2, y + 12.0, z, 13.0, 0.9, "x-", "THE STEAM ORGAN: STAND WELL BACK", INK, GOLD)
    RIGS["one"].append(("ct_organ", x - 2.2, y + 6.4, z, 0.0, {}))
    _keep(rect(x - 5.0, x + 5.0, z - 10.0, z + 10.0))
    for spec in (("shopper", -290.0, 222.0, 0.3), ("family", -262.0, 215.0, 3.0), ("child", -240.0, 224.0, 0.0),
                 ("eater", -198.0, 223.6, 0.6), ("eater", -194.6, 224.8, -1.6), ("photo", -132.0, 215.0, 1.4),
                 ("thrower", -239.0, 225.6, 0.0), ("shopper", -156.0, 214.0, 3.0), ("child", -300.0, 213.0, 3.14)):
        _folk(spec[0], spec[1], g(spec[1], spec[2]), spec[2], spec[3])
    RIGS["balloons"].append((-214.0, g(-214.0, 226.0), 226.0, 11))
    _folk("balloons", -214.0, g(-214.0, 226.0), 226.0, 3.0)
    for k in range(6):
        x0 = -300.0 + k * 28.0
        _bunting((x0, g(x0, 219.0) + 12.6, 209.4 if not -240.0 < x0 < -196.0 else 211.0), (x0 + 14.0, g(x0 + 14.0, 219.0) + 12.6, 228.6), 12, 1.8)


# ========================================================= the helter-skelter
def _helter_skelter(b: ArenaArea) -> None:
    """The helter-skelter: a striped tower with its slide wound round it,
    shallow enough to run up as well as down, and a lookout under its
    pointed hat."""
    x, z = HELTER
    y = PADS["helter"]
    half, w = 7.0, 6.0
    turns, rise = 7, 5.0
    top = y + turns * rise
    n = 9
    for k in range(n):
        h = (top + 9.0 - y) / n
        b.box([x, y + h * (k + 0.5), z], [half * 2.0, h, half * 2.0], (TEAL, CREAM)[k % 2])
    o = half + w
    # (corners in the order the slide climbs: each flight runs down one side)
    corners = [(-1.0, 1.0), (1.0, 1.0), (1.0, -1.0), (-1.0, -1.0)]
    for k in range(turns + 1):
        cx, cz = corners[k % 4]
        yy = y + k * rise
        c = rect(x + cx * half, x + cx * o, z + cz * half, z + cz * o)
        if k > 0:
            slab(b, c, yy, 1.0, GOLD, studs=True)
        if k == turns:
            break
        nx, nz = corners[(k + 1) % 4]
        steps = 8
        for i in range(steps):
            f0, f1 = i / float(steps), (i + 1) / float(steps)
            h = yy + rise * (i + 1) / steps
            if cx != nx:
                xa, xb = x + (cx + (nx - cx) * f0) * half, x + (cx + (nx - cx) * f1) * half
                area = rect(xa, xb, z + cz * half, z + cz * o)
            else:
                za, zb = z + (cz + (nz - cz) * f0) * half, z + (cz + (nz - cz) * f1) * half
                area = rect(x + cx * half, x + cx * o, za, zb)
            slab(b, area, h, 1.0, ("#ffd45a", GOLD)[i % 2])
            # the slide's lip
            lip = 0.6
            if cx != nx:
                e = z + cz * (o - lip / 2.0)
                b.box([(area[0] + area[1]) / 2.0, h + 0.9, e], [area[1] - area[0], 1.8, lip], RED)
            else:
                e = x + cx * (o - lip / 2.0)
                b.box([e, h + 0.9, (area[2] + area[3]) / 2.0], [lip, 1.8, area[3] - area[2]], RED)
        if k > 0:
            # round the outside of the landing
            b.box([x + cx * (half + w / 2.0), yy + 0.9, z + cz * (o - 0.3)], [w, 1.8, 0.6], RED)
            b.box([x + cx * (o - 0.3), yy + 0.9, z + cz * (half + w / 2.0 - 0.3)], [0.6, 1.8, w - 0.6], RED)
            b.box([x + cx * (o - 0.5), (y + yy - 1.0) / 2.0 if k < 5 else yy - 3.0, z + cz * (o - 0.5)],
                  [0.9, yy - 1.0 - y if k < 5 else 4.0, 0.9], RED_DARK)
    # the lookout: a deck round the tower's head, the head itself, its hat
    cx, cz = corners[turns % 4]
    deck = carve(rect(x - o, x + o, z - o, z + o), [rect(x - half, x + half, z - half, z + half),
                                                    rect(x + cx * half, x + cx * o, z + cz * half, z + cz * o),
                                                    rect(x - half, x + half, z + corners[6 % 4][1] * half, z + corners[6 % 4][1] * o)
                                                    ])
    for area in deck:
        slab(b, area, top, 1.0, PLANK, studs=True)
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            _pole(b, x + sx * (o - 0.8), z + sz * (o - 0.8), top, top + 9.4, 0.5)
    _rail(b, "x", z + o - 0.3, x - o + 1.4, x + o - 1.4, top, h=2.4)
    _rail(b, "z", x + o - 0.3, z - half, z + o - 1.4, top, h=2.4)
    _rail(b, "z", x - o + 0.3, z - half, z + o - 1.4, top, h=2.4)
    b.box([x, top + 9.9, z], [o * 2.0 + 1.6, 1.0, o * 2.0 + 1.6], CREAM)
    hat = b.cone([x, top + 17.4, z], [33.0, 14.0, 33.0], CREAM, collide=False, decal="ct_gores2")
    hat["dw"] = 1
    b.sphere([x, top + 25.0, z], [2.6, 2.6, 2.6], GOLD, collide=False)
    _flag(x, top + 26.0, z, 1, 2.0)
    for facing, dx, dz in (("x+", half, 0.0), ("x-", -half, 0.0), ("z+", 0.0, half), ("z-", 0.0, -half)):
        _panel(b, x + dx, top + 4.4, z + dz, 7.0, 7.0, facing, "ct_ringstar", sticker=True)
    b.mark("perch", x + half + 3.0, top + 0.4, z + 3.0)
    RIGS["one"].append(("ct_sliders", x, y, z, 0.0, {"half": half + w / 2.0 - 0.3, "rise": rise, "turns": turns}))
    _board(b, x - 21.0, z - 14.0, y, 71.0)
    _booth(b, x + 22.0, z + 12.0, y, "HELTER SKELTER", TEAL, "ct_gores2", "x+")
    for spec in (("queue", x + 17.4, z + 11.0, 1.2), ("child", x + 17.0, z + 14.0, 1.4), ("carrymat", x - 9.0, z + 18.4, 1.57)):
        _folk(spec[0], spec[1], y, spec[2], spec[3])
    _keep(rect(x - 27.0, x + 27.0, z - 21.0, z + 21.0))


# =============================================================== the sideshow
def _small_tent(b: ArenaArea, area, y: float, colours, h: float, peak: float, doors, t: float = 0.8, top: str = "") -> None:
    """A tent you can walk through: striped walls with doorways in them, a
    hipped striped roof drawn up to a pole with a flag."""
    x0, x1, z0, z1 = area
    for side, axis, at, lo, hi in (("z-", "x", z0 + t / 2.0, x0 + t, x1 - t), ("z+", "x", z1 - t / 2.0, x0 + t, x1 - t),
                                   ("x-", "z", x0 + t / 2.0, z0, z1), ("x+", "z", x1 - t / 2.0, z0, z1)):
        _striped(b, axis, at, t, lo, hi, y, y + h, colours, width=3.6,
                 holes=[(a, c, y - 1.0, head) for a, c, head in doors.get(side, ())])
    _pavilion(b, area, y + h, y + peak, colours, gores=4, over=1.0, sag=0.34, rows=3)
    cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    for side, facing, at, lo, hi in (("z-", "z-", z0, x0, x1), ("z+", "z+", z1, x0, x1), ("x-", "x-", x0, z0, z1),
                                     ("x+", "x+", x1, z0, z1)):
        m, w = (lo + hi) / 2.0, hi - lo + 2.0
        ox, oz = FACE_OUT[facing]
        p = (m, at + oz * 1.0) if facing in ("z-", "z+") else (at + ox * 1.0, m)
        _panel(b, p[0], y + h - 0.5, p[1], w, 2.2, facing, "ct_valance1" if colours[0] in (RED, PINK, GOLD) else "ct_valance2",
               sticker=True)
    b.cyl([cx, y + peak + 1.6, cz], [0.5, 3.8, 0.5], GOLD, collide=False, r=[0.0, 0.01, 0.0])
    _flag(cx, y + peak + 3.4, cz, 0 if colours[0] in (RED, PINK) else 1, 1.1)
    _keep(_grow(area, 2.5))


def _sideshow(b: ArenaArea) -> None:
    """The sideshow row: four tents behind their painted banners, every one
    of them open at the front and the back -- the Invisible Man, the world's
    strongest flea, the upside-down room, and the Great Egress."""
    names = ("ct_banner1", "ct_banner2", "ct_banner3", "ct_banner4")
    cols = ((SKYBLUE, CREAM), (GOLD, RED), (TEAL, CREAM), (PLUM, "#ffe0a0"))
    for k, (x, z) in enumerate(SIDESHOW):
        y = PADS["side%d" % k]
        area = rect(x - 10.5, x + 10.5, z - 9.5, z + 8.5)
        door = (x - 4.0, x + 4.0, y + 8.6)
        _small_tent(b, area, y, cols[k], 10.6, 21.0, {"z+": [door], "z-": [door]})
        slab(b, rect(x - 9.7, x + 9.7, z - 8.7, z + 7.7), y + 0.14, 0.14, (PLANK, "#c8485a", "#4a7ac8", INK)[k], studs=True)
        # the banner over the door, on its two poles
        for dx in (-7.6, 7.6):
            _pole(b, x + dx, z + 11.6, y, y + 21.0, 0.45)
            b.sphere([x + dx, y + 21.5, z + 11.6], [1.2, 1.2, 1.2], GOLD, collide=False)
        b.box([x, y + 15.2, z + 11.6], [14.6, 11.0, 0.5], GOLD)
        _panel(b, x, y + 15.2, z + 11.85, 13.8, 10.2, "z+", names[k])
        _panel(b, x, y + 15.2, z + 11.35, 13.8, 10.2, "z-", "ct_poster%d" % (k % 6 + 1))
        # a barker on a drum beside it
        b.cyl([x + 7.0, y + 0.9, z + 14.4], [3.6, 1.8, 3.6], (RED, TEAL)[k % 2])
        _folk("barker", x + 7.0, y + 1.8, z + 14.4, 0.2, n=k)
        lz = z - 1.0
        if k == 0:
            # an armchair with nobody in it (his hat and his paper are the client's)
            b.box([x - 6.0, y + 1.3, lz], [4.6, 1.6, 4.0], "#c84a5a")
            b.box([x - 7.9, y + 3.6, lz], [1.0, 3.6, 4.0], "#c84a5a")
            for dz in (-2.3, 2.3):
                b.box([x - 6.0, y + 2.2, lz + dz], [4.6, 2.4, 0.8], "#b03a4a")
            b.box([x + 6.6, y + 1.6, lz], [3.0, 3.2, 6.0], WOOD_DARK)
            b.cyl([x + 6.6, y + 3.6, lz - 1.6], [1.0, 0.8, 1.0], WHITE)
            RIGS["one"].append(("ct_invisible", x - 6.0, y + 2.1, lz, math.pi / 2.0, {}))
        elif k == 1:
            b.box([x - 6.4, y + 1.4, lz], [3.6, 2.8, 5.0], WOOD_DARK)
            b.box([x - 6.4, y + 2.9, lz], [4.0, 0.3, 5.4], CREAM)
            RIGS["one"].append(("ct_flea", x - 6.4, y + 3.05, lz, 0.0, {}))
            for i in range(3):
                b.box([x + 6.8, y + 0.8 + i * 0.4, z - 5.0 + i * 5.0], [3.0, 1.6 + i * 0.8, 3.0], (RED, TEAL, GOLD)[i])
                _text(b, x + 5.3, y + 1.0 + i * 0.4, z - 5.0 + i * 5.0, 2.6, 1.0, "x-", ("1 TON", "2 TON", "4 oz")[i],
                      (RED, TEAL, GOLD)[i], INK)
        elif k == 2:
            # everything on the ceiling: a table laid for tea, a rug, a chair
            cy = y + 10.4
            slab(b, rect(x - 9.6, x + 9.6, z - 8.6, z + 7.6), cy + 0.5, 0.5, "#e8d0a0")
            b.box([x, cy - 0.06, lz], [12.0, 0.12, 9.0], RED, collide=False, r=[0.0, 0.001, 0.0])
            RIGS["one"].append(("ct_upsidedown", x, cy, lz, 0.0, {}))
            b.sphere([x - 5.4, y + 1.0, lz - 4.0], [2.0, 2.0, 2.0], BULB, material="neon", collide=False)
            b.cyl([x - 5.4, y + 0.3, lz - 4.0], [1.0, 0.4, 1.0], GOLD, collide=False)
            for i in (-1.0, 1.0):
                b.box([x + i * 8.6, y + 5.0, lz], [0.3, 4.0, 3.4], GOLD)
        else:
            for i in range(3):
                b.box([x + (-5.6 if i % 2 else 5.6), y + 3.6, z - 5.6 + i * 5.0], [7.0, 7.2, 0.6], (PLUM, RED_DARK, PLUM)[i])
                _text(b, x + (-5.6 if i % 2 else 5.6), y + 5.0, z - 5.6 + i * 5.0 + 0.3, 6.4, 2.0, "z+",
                      ("NEARLY EGRESS", "MORE EGRESS", "EGRESS >")[2 - i], INK, GOLD)
            b.box([x, y + 10.0, z - 9.9], [9.0, 1.8, 0.3], INK)
            _text(b, x, y + 10.0, z - 10.05, 8.6, 1.5, "z-", "THAT WAS IT. NO REFUNDS", INK, GOLD)
    y = PADS["side1"]
    for spec in (("queue", -96.0, 131.0, 2.6), ("family", -70.0, 132.0, 3.0), ("shopper", -44.0, 133.0, 2.8),
                 ("photo", -58.0, 134.0, 3.3)):
        _folk(spec[0], spec[1], PADS["land"].height(spec[1], spec[2]), spec[2], spec[3])


# ============================================================== the gallopers
def _gallopers(b: ArenaArea) -> None:
    """The gallopers: the round deck, the mirrored drum in the middle and
    the striped top are the map's; the horses going round, up and down, and
    the lights chasing are the client's."""
    x, z = GALLOPERS
    y = PADS["gallopers"]
    _round(b, x, z, 20.0, y + 0.8, 0.8, RED_DARK)
    _round(b, x, z, 18.4, y + 1.5, 0.7, "#e8b878", studs=True)
    _round(b, x, z, 4.6, y + 12.6, 11.1, CREAM, step=1.15)
    for facing in FACE_OUT:
        ox, oz = FACE_OUT[facing]
        _panel(b, x + ox * 4.6, y + 6.6, z + oz * 4.6, 3.6, 8.4, facing, "ct_gilt")
    b.cyl([x, y + 14.6, z], [41.0, 1.0, 41.0], CREAM, collide=False, r=[0.0, 0.01, 0.0])
    top = b.cone([x, y + 20.0, z], [42.0, 10.4, 42.0], CREAM, collide=False, decal="ct_gores")
    top["dw"] = 1
    b.sphere([x, y + 26.0, z], [2.6, 2.6, 2.6], GOLD, collide=False)
    _flag(x, y + 27.0, z, 0, 1.8)
    b.cyl([x, y + 12.9, z], [6.0, 3.0, 6.0], GOLD, collide=False)
    RIGS["one"].append(("ct_gallopers", x, y + 1.5, z, 0.0, {"r": 16.6, "roof": 13.2}))
    _booth(b, x + 25.0, z - 6.0, y, "GALLOPERS 1p", RED, "ct_gores", "x+")
    for spec in (("queue", x + 23.0, z + 0.0, -1.5), ("child", x + 24.6, z + 2.0, -1.7), ("family", x - 4.0, z - 25.0, 0.1)):
        _folk(spec[0], spec[1], y, spec[2], spec[3])
    _keep(rect(x - 23.0, x + 31.0, z - 23.0, z + 23.0))


# ========================================================= the hall of mirrors
def _mirrors(b: ArenaArea) -> None:
    """The Hall of Mirrors: a crooked house with a clown's mouth for a door,
    a maze of glass inside that makes everybody who looks into it too tall,
    too wide or upside down, and a roof to come out on."""
    x0, x1, z0, z1 = MIRRORS
    y = PADS["mirrors"]
    h = 12.0
    wall = "#7a4ac8"
    nx, nz = 6, 4
    cw, cd = (x1 - x0) / nx, (z1 - z0) / nz

    def gx(i: float) -> float:
        return x0 + i * cw

    def gz(j: float) -> float:
        return z0 + j * cd
    doors = {"z-": [(gx(2.5) - 0.0 + 1.0, gx(3.5) - 1.0, y + 9.6)], "x-": [(gz(2) + 2.0, gz(3) - 1.0, y + 9.0)],
             "x+": [(gz(1) + 1.0, gz(2) - 2.0, y + 9.0)], "z+": [(gx(1) + 1.0, gx(2) - 1.0, y + 9.0)]}
    well = rect(gx(5) + 1.0, x1 - 2.0, gz(2) + 1.0, z1 - 2.0)
    building(b, MIRRORS, y, h, wall, roof=False, floor_colour="#2c2450", doors=doors)
    for side, spans in doors.items():
        for a, c, _head in spans:
            threshold(b, MIRRORS, side, (a, c), y0=y)
    plate(b, carve(MIRRORS, [well]), y + h + 1.0, 1.0, "#5a3aa0", studs=True)
    # up to the roof from the far corner of the maze
    flight(b, "z", well[2], well[3], well[0], well[1], y + 0.4, y + h + 1.0, GOLD, fill=y + 0.4, lights=PINK)
    # the maze: glass from post to post (cell edges: along x at row j, along z at column i)
    glass = []
    rows = ((1, 0, 1), (1, 1, 2), (1, 4, 5), (2, 2, 3), (2, 3, 4), (2, 0, 1), (3, 1, 2), (3, 3, 4), (3, 4, 5))
    cols = ((2, 0, 1), (4, 0, 1), (3, 1, 2), (4, 1, 2), (5, 1, 2), (2, 2, 3), (5, 2, 3), (2, 3, 4), (5, 3, 4))
    for j, i0, i1 in rows:
        glass.append(("x", gz(j), gx(i0) + (2.0 if i0 == 0 else 0.0), gx(i1)))
    for i, j0, j1 in cols:
        glass.append(("z", gx(i), gz(j0) + (2.0 if j0 == 0 else 0.0), gz(j1) - (2.0 if j1 == nz else 0.0)))
    panes = []
    top = y + h
    for axis, at, lo, hi in glass:
        lo, hi = lo + 0.5, hi - 0.5
        mid = (lo + hi) / 2.0
        size = [hi - lo, h - 1.6, 0.5] if axis == "x" else [0.5, h - 1.6, hi - lo]
        p = [mid, y + 0.4 + (h - 1.6) / 2.0 + 0.6, at] if axis == "x" else [at, y + 0.4 + (h - 1.6) / 2.0 + 0.6, mid]
        b.box(p, size, "#cfeaf8", material="metal")
        rail = [hi - lo, 0.6, 1.0] if axis == "x" else [1.0, 0.6, hi - lo]
        b.box([p[0], y + 0.7, p[2]], rail, GOLD)
        b.box([p[0], top - 0.3, p[2]], rail, GOLD)
        for face in (("z-", "z+") if axis == "x" else ("x-", "x+")):
            panes.append([[round(v, 2) for v in b.at(p[0], y + 0.4, p[2])], face, round(hi - lo, 2)])
    for i in range(nx + 1):
        for j in range(nz + 1):
            ends = [(axis, at, lo, hi) for axis, at, lo, hi in glass
                    if (axis == "x" and abs(at - gz(j)) < 0.1 and (abs(lo - gx(i)) < 2.2 or abs(hi - gx(i)) < 2.2)) or
                    (axis == "z" and abs(at - gx(i)) < 0.1 and (abs(lo - gz(j)) < 2.2 or abs(hi - gz(j)) < 2.2))]
            if ends and 0 < i < nx and 0 < j < nz:
                b.box([gx(i), y + 0.4 + (h - 0.4) / 2.0, gz(j)], [1.0, h - 0.4, 1.0], GOLD)
    RIGS["one"].append(("ct_mirrors", (x0 + x1) / 2.0, y + 6.0, (z0 + z1) / 2.0, 0.0, {"panes": panes}))
    for i in range(nx):
        for j in range(nz):
            if (i + j) % 2 == 0 and not (i == 5 and j >= 2):
                strip_light(b, gx(i + 0.5), gz(j + 0.5), top, 5.0, "x", (PINK, "#9ae8ff", "#ffe08a")[(i + j) // 2 % 3])
    # ---- the front: a clown's face you walk in under the nose of
    fx = gx(3.0)
    for k, (w, hh) in enumerate(((30.0, 4.0), (26.0, 4.0), (20.0, 4.0), (12.0, 3.0))):
        b.box([fx, y + h + 1.0 + (0.0, 4.0, 8.0, 12.0)[k] + hh / 2.0, z0 - 0.5], [w, hh, 1.4], CREAM)
    for dx in (-6.4, 6.4):
        b.box([fx + dx, y + h + 7.6, z0 - 1.3], [5.0, 5.6, 0.3], WHITE)
        b.box([fx + dx, y + h + 7.0, z0 - 1.5], [2.4, 3.0, 0.3], INK)
        b.box([fx + dx * 1.02, y + h + 12.4, z0 - 1.3], [6.0, 1.0, 0.4], SKYBLUE, r=[0.0, 0.001, -0.25 if dx < 0 else 0.25],
              collide=False)
        b.sphere([fx + dx * 2.4, y + h + 9.0, z0 - 0.6], [7.0, 9.0, 4.0], "#ff7a2a", collide=False)
        b.sphere([fx + dx * 2.0, y + h + 14.4, z0 - 0.6], [6.0, 6.0, 4.0], "#ff7a2a", collide=False)
    b.sphere([fx, y + h + 4.0, z0 - 2.2], [5.4, 5.4, 5.0], RED, collide=False)
    b.box([fx, y + h - 0.6, z0 - 0.6], [15.0, 2.6, 1.2], RED)
    for dx in (-6.6, 6.6):
        b.box([fx + dx, y + 5.5, z0 - 0.6], [2.6, 9.6, 1.2], RED)
        b.box([fx + dx * 1.6, y + h - 1.6, z0 - 0.5], [3.4, 2.0, 1.0], PINK)
    for k in range(5):
        b.box([fx - 4.4 + k * 2.2, y + 9.0, z0 - 0.35], [1.9, 1.3, 0.7], WHITE)
    _letters(b, gx(5.0) + 1.0, y + h + 2.6, z0 - 0.1, "HALL OF", 2.8, "z-")
    _letters(b, gx(1.0) - 1.0, y + h + 2.6, z0 - 0.1, "MIRRORS", 2.8, "z-")
    for x in (x0, x1):
        for z in (z0 + 0.0, z1):
            turret = b.cone([x, y + h + 12.6, z], [9.0, 8.0, 9.0], CREAM, collide=False, decal="ct_gores3")
            turret["dw"] = 1
            b.box([x, y + h + 4.6, z], [6.0, 8.4, 6.0], (PINK, GOLD)[(x > x0) == (z > z0)])
            _flag(x, y + h + 16.8, z, 2, 1.1)
    for x in (x0, x1):
        _rail(b, "z", x + (0.3 if x == x0 else -0.3), z0 + 3.2, z1 - 3.2, y + h + 1.0, colour=GOLD, bar=PINK)
    _rail(b, "x", z1 - 0.3, x0 + 3.2, x1 - 3.2, y + h + 1.0, colour=GOLD, bar=PINK)
    _rail(b, "x", well[2] - 0.4, well[0], well[1], y + h + 1.0, colour=GOLD, bar=PINK)
    _rail(b, "z", well[0] - 0.4, well[2] - 0.6, well[3] - 5.0, y + h + 1.0, colour=GOLD, bar=PINK)
    # wavy stripes down the sides
    for k in range(6):
        for side, x in (("x-", x0), ("x+", x1)):
            zz = z0 + 4.0 + k * 7.2
            if any(a - 2.5 < zz < c + 2.5 for a, c, _h in doors[side]):
                continue
            _panel(b, x, y + 6.0, zz, 4.4, 9.4, side, ("ct_target", "ct_ringstar")[k % 2], sticker=True)
    b.mark("perch", gx(1.0), y + h + 1.4, gz(1.0))
    # a stair up the back as well
    _gantry(b, "x", x1 - 4.0 - 24.0, x1 - 4.0 - 2.0, z1, z1 + 6.0, y, y + h + 1.0, PLANK, GOLD)
    slab(b, rect(x1 - 6.0, x1, z1, z1 + 6.0), y + h + 1.0, 0.8, PLANK2, studs=True)
    b.box([x1 - 0.5, (y + y + h + 0.2) / 2.0, z1 + 5.5], [0.9, h + 0.2, 0.9], GOLD_DARK)
    for spec in (("laugh", fx - 9.0, z0 - 6.0, 0.3), ("laugh", fx - 5.6, z0 - 7.0, -0.2), ("child", fx + 8.0, z0 - 6.0, -0.1)):
        _folk(spec[0], spec[1], y, spec[2], spec[3])
    _keep(rect(x0 - 5.0, x1 + 5.0, z0 - 6.0, z1 + 9.0))


# ============================================================ the swing chairs
def _swing_chairs(b: ArenaArea) -> None:
    """The swing chairs: a mast, a gilded drum and a deck to queue on; the
    crown turning and the chairs flying out from it are the client's."""
    x, z = CHAIRS
    y = PADS["chairs"]
    _round(b, x, z, 11.0, y + 0.6, 0.6, TEAL_DARK, step=1.6)
    _round(b, x, z, 9.6, y + 1.2, 0.6, CREAM, step=1.6)
    _round(b, x, z, 3.6, y + 7.6, 6.4, RED, step=0.9)
    for facing in FACE_OUT:
        ox, oz = FACE_OUT[facing]
        _panel(b, x + ox * 3.6, y + 4.4, z + oz * 3.6, 3.0, 5.0, facing, "ct_gilt")
    _pole(b, x, z, y + 7.6, y + 29.0, 1.3)
    RIGS["one"].append(("ct_chairs", x, y + 29.0, z, 0.0, {"r": 9.0, "drop": 15.0, "n": 14}))
    _booth(b, x + 17.0, z - 17.0, y, "SWING CHAIRS", TEAL, "ct_gores2", "z-")
    _folk("queue", x + 14.0, y, z - 13.0, 0.5)
    _folk("child", x + 11.6, y, z - 13.4, 0.5)
    _keep(rect(x - 24.0, x + 24.0, z - 24.0, z + 24.0))


# =============================================================== the cookhouse
def _cookhouse(b: ArenaArea) -> None:
    """The cookhouse: a hall of long tables in checked cloths, a range the
    width of one wall with a stack of pancakes as high as the cook, a loft
    for the flour and a roof with its chimney -- and a drum outside that
    will put you on it."""
    x0, x1, z0, z1 = COOKHOUSE
    y = PADS["cook"]
    mid = (x0 + x1) / 2.0
    cz = (z0 + z1) / 2.0
    wall, trim = "#f0b84a", RED
    h = 13.0
    building(b, COOKHOUSE, y, h, wall, roof=False, floor_colour="#d8a870", glass=True,
             doors={"z-": [(mid - 5.0, mid + 5.0, y + 10.0)], "x-": [(cz - 4.0, cz + 4.0, y + 9.0)],
                    "z+": [(x0 + 6.0, x0 + 14.0, y + 9.0)]},
             windows={"z-": [(x0 + 5.0, mid - 8.0, y + 3.0, y + 9.0), (mid + 8.0, x1 - 5.0, y + 3.0, y + 9.0)],
                      "x+": [(z0 + 5.0, z0 + 13.0, y + 3.0, y + 9.0)]})
    for a, c, side in ((mid - 5.0, mid + 5.0, "z-"), (cz - 4.0, cz + 4.0, "x-"), (x0 + 6.0, x0 + 14.0, "z+")):
        threshold(b, COOKHOUSE, side, (a, c), y0=y)
    fl = y + h + 1.0
    well = rect(x1 - 22.0, x1 - 4.0, z1 - 8.0, z1 - 2.0)
    plate(b, carve(COOKHOUSE, [well]), fl, 1.0, PLANK, studs=True)
    flight(b, "x", x1 - 22.0, x1 - 4.0, well[2], well[3], y + 0.4, fl, GOLD, fill=y + 0.4)
    for z in (z0 + 8.0, cz + 2.0):
        strip_light(b, mid, z, y + h, 36.0, "x", WARM)
    # the loft, half the width of the hall, and the deck beside it
    loft = rect(x0, x1, cz - 1.0, z1)
    building(b, loft, fl, 9.0, wall, roof_colour="#a8483a", glass=True, lights=WARM, parapet=1.8,
             doors={"z-": [(mid - 12.0, mid - 4.0, fl + 8.4)], "x+": [(z1 - 14.0, z1 - 9.0, fl + 8.4)]},
             windows={"z-": [(mid + 2.0, x1 - 6.0, fl + 3.0, fl + 7.4)], "z+": [(x0 + 6.0, mid - 4.0, fl + 3.0, fl + 7.4)]},
             parapet_gaps={"x+": [(z1 - 6.6, z1 - 0.6)]})
    roof = fl + 9.0 + 1.2
    slab(b, rect(x1, x1 + 6.4, z1 - 20.0, z1 - 8.4), fl, 0.8, PLANK2, studs=True)
    b.box([x1 + 5.8, (y + fl - 0.8) / 2.0, z1 - 19.4], [0.9, fl - 0.8 - y, 0.9], trim)
    _gantry(b, "z", z1 - 8.4, z1 + 6.0, x1 + 0.6, x1 + 6.4, fl, roof, PLANK, GOLD)
    slab(b, rect(x1 - 4.0, x1 + 6.4, z1 + 6.0, z1 + 11.0), roof, 0.8, PLANK2, studs=True)
    b.box([x1 + 5.8, (y + roof - 0.8) / 2.0, z1 + 10.4], [0.9, roof - 0.8 - y, 0.9], trim)
    _rail(b, "x", z0 + 0.6, x0 + 0.4, x1 - 0.4, fl, colour=GOLD, bar=RED)
    for x in (x0 + 0.6, x1 - 0.6):
        _rail(b, "z", x, z0 + 0.6, cz - 1.0, fl, colour=GOLD, bar=RED)
    b.mark("perch", mid, roof + 0.4, cz + 8.0)
    # ---- the hall: tables, benches, the range, the pancakes
    f = y + 0.4
    for k in range(3):
        tx = x0 + 9.0 + k * 11.4
        tz = z0 + 11.0
        if abs(tx - mid) < 6.5:
            tz = z0 + 16.5
        b.box([tx, f + 2.3, tz], [5.0, 0.5, 12.0 if tz < z0 + 12.0 else 8.0], CREAM)
        _flat(b, tx, f + 2.58, tz, 4.9, 11.8 if tz < z0 + 12.0 else 7.8, "ct_check", sticker=False)
        for dz in (-4.0, 4.0) if tz < z0 + 12.0 else (-2.6, 2.6):
            b.box([tx, f + 1.0, tz + dz], [3.0, 2.0, 0.8], WOOD_DARK)
        for dx in (-4.0, 4.0):
            b.box([tx + dx, f + 0.7, tz], [1.4, 1.4, 11.0 if tz < z0 + 12.0 else 7.0], WOOD)
        for i in range(4):
            b.cyl([tx + (i % 2) * 1.6 - 0.8, f + 2.68, tz - 3.0 + i * 2.0], [1.2, 0.24, 1.2], WHITE, collide=False)
        _folk("diner", tx - 4.0, f, tz - 2.0, math.pi / 2.0, n=k)
        _folk("diner", tx + 4.0, f, tz + 1.4, -math.pi / 2.0, n=k + 3)
    b.box([x1 - 4.6, f + 1.8, z0 + 18.0], [4.4, 3.6, 13.0], "#4a4450")
    b.box([x1 - 4.6, f + 3.7, z0 + 18.0], [4.8, 0.3, 13.6], STEEL_WHITE, material="metal")
    for k in range(3):
        b.box([x1 - 6.86, f + 1.6, z0 + 13.6 + k * 4.4], [0.1, 1.8, 2.8], "#ff9a3a", material="neon", collide=False)
    for k in range(9):
        b.cyl([x1 - 4.6, f + 4.1 + k * 0.5, z0 + 21.4], [3.0 - (k % 2) * 0.2, 0.5, 3.0], ("#e8b060", "#d89a4a")[k % 2])
    b.box([x1 - 4.6, f + 8.6, z0 + 21.4], [0.9, 0.5, 0.9], "#ffe890")
    b.cyl([x1 - 4.6, f + 4.8, z0 + 14.0], [3.0, 2.0, 3.0], STEEL_WHITE, material="metal")
    RIGS["one"].append(("ct_steam", x1 - 4.6, f + 5.8, z0 + 14.0, 0.0, {"seed": 4}))
    RIGS["one"].append(("ct_flapjack", x1 - 8.6, f, z0 + 18.4, math.pi / 2.0, {}))
    _panel(b, x0 + 2.0, y + 6.6, z0 + 7.4, 7.0, 7.0, "x+", "ct_menu")
    # flour in the loft
    for k in range(6):
        b.box([x0 + 5.0 + (k % 3) * 4.0, fl + 1.1 + (k // 3) * 2.0, z1 - 5.0], [3.6, 2.2 if k < 3 else 1.8, 4.0], "#f4ecd8")
    # ---- the outside: the sign, the chimneys, an awning over the door
    b.box([mid, y + 12.0, z0 - 0.3], [20.0, 3.0, 0.6], INK)
    _letters(b, mid, y + 12.0, z0 - 0.6, "COOKHOUSE", 2.4, "z-")
    _awning(b, mid - 15.5, y + 10.8, z0, 13.0, 4.4, "z-")
    _awning(b, mid + 15.5, y + 10.8, z0, 13.0, 4.4, "z-")
    for x, hh in ((x1 - 8.0, 9.0), (x1 - 13.0, 6.4)):
        b.box([x, roof + hh / 2.0, z1 - 12.0], [2.6, hh, 2.6], BRICK)
        b.box([x, roof + hh + 0.4, z1 - 12.0], [3.4, 0.8, 3.4], CREAM)
        RIGS["smoke"].append((x, roof + hh + 1.2, z1 - 12.0, 0.8, 16.0))
    _pad_sheet(b, x1 + 16.0, z0 - 4.0, PADS["sheet1"], 62.0, drum=True)
    for spec in (("eater", mid - 9.0, z0 - 7.0, 0.0), ("bellringer", mid + 7.4, z0 - 3.0, 3.1)):
        _folk(spec[0], spec[1], y, spec[2], spec[3])
    _keep(rect(x0 - 5.0, x1 + 9.0, z0 - 9.0, z1 + 14.0))


# ================================================================= the camps
def _camps(b: ArenaArea, land: Land) -> None:
    """Where everybody lives.  South-east, the wagon camp: living wagons
    drawn up round a fire with somebody playing.  North-east, Clown Alley:
    the same, leaning, and a custard-pie war across it.  South-west, the
    performers' field: practice tents and a trampoline."""
    # ---- the wagon camp
    cx, cz = CAMP
    y = PADS["camp"]
    for k, (dx, dz, along, body, trim) in enumerate(((-26.0, -4.0, "z", RED, GOLD), (-13.0, 17.0, "x", TEAL, GOLD),
                                                     (12.0, 17.0, "x", PLUM, CREAM), (27.0, -4.0, "z", SKYBLUE, GOLD),
                                                     (4.0, -19.0, "x", "#5cae4a", CREAM))):
        _wagon(b, cx + dx, cz + dz, along, y, "home", body, trim, 15.0)
        # (steps up to a door at the near end)
        if along == "x":
            side = -1.0 if dz > 0 else 1.0
            b.box([cx + dx - 3.6, y + 0.7, cz + dz + side * 4.4], [3.0, 1.4, 2.0], WOOD)
            b.box([cx + dx - 3.6, y + 5.0, cz + dz + side * 3.02], [2.6, 4.4, 0.2], INK, collide=False)
    scenery.camp_fire(b, cx, cz, y)
    RIGS["one"].append(("ct_fire", cx, y + 0.4, cz, 0.0, {}))
    for k in range(6):
        a = math.tau * (k + 0.5) / 6.0
        b.cyl([cx + round(math.sin(a) * 7.0, 2), y + 0.8, cz + round(math.cos(a) * 7.0, 2)], [2.4, 1.6, 2.4], WOOD)
    for k, role in enumerate(("guitar", "camper", "camper", "camper")):
        a = math.tau * (k * 1.0 + 0.5) / 6.0
        _folk(role, cx + math.sin(a) * 7.0, y, cz + math.cos(a) * 7.0, a + math.pi, n=k, seat=1.6)
    RIGS["one"].append(("ct_washing", cx + 20.0, y + 7.6, cz - 17.0, 0.0, {"w": 15.0, "seed": 9}))
    for dx in (12.0, 28.0):
        b.box([cx + dx, y + 4.0, cz - 17.0], [0.6, 8.0, 0.6], WOOD_DARK)
    RIGS["one"].append(("ct_strongman", cx - 14.0, y, cz + 4.0, 1.2, {}))
    RIGS["beasts"].append(("poodle", cx + 14.0, y, cz + 2.0, {"n": 4, "r": 6.0}))
    for a, c in (((-24.0, 11.0, -11.6), (-13.0, 10.6, 13.6)), ((-13.0, 10.6, 13.6), (12.0, 10.6, 13.6)),
                 ((12.0, 10.6, 13.6), (24.0, 11.0, -11.6)), ((24.0, 11.0, -11.6), (4.0, 10.6, -15.6)),
                 ((4.0, 10.6, -15.6), (-24.0, 11.0, -11.6))):
        _bulbs((cx + a[0], y + a[1], cz + a[2]), (cx + c[0], y + c[1], cz + c[2]), 12, 1.6)
    # ---- Clown Alley
    cx, cz = ALLEY
    y = PADS["alley"]
    for k, (dx, dz, body, roof) in enumerate(((-30.0, -13.0, PINK, TEAL), (-10.0, -15.0, GOLD, RED), (10.0, -13.0, SKYBLUE, PLUM),
                                              (30.0, -15.0, "#8ae07a", RED))):
        _clown_house(b, cx + dx, cz + dz, y, body, roof, k)
    for k, (dx, dz) in enumerate(((-22.0, 9.0), (0.0, 11.0), (22.0, 9.0))):
        b.box([cx + dx, y + 1.5, cz + dz], [12.0, 3.0, 1.6], (RED, TEAL, GOLD)[k])
        b.box([cx + dx, y + 3.2, cz + dz], [12.6, 0.4, 2.2], CREAM)
    RIGS["one"].append(("ct_piefight", cx, y, cz, 0.0, {"a": [[-24.0, 6.4], [-2.0, 8.4], [20.0, 6.4]],
                                                         "b": [[-20.0, -5.0], [2.0, -6.0], [24.0, -5.0]]}))
    _arch(b, cx - 42.0, cz - 1.0, land.height(cx - 42.0, cz - 1.0), 18.0, "CLOWN ALLEY: DUCK", RED, "#c8307a", along="z")
    for x in (cx - 16.0, cx + 14.0):
        b.cyl([x, y + 1.0, cz + 14.4], [4.0, 2.0, 4.0], STEEL_WHITE, material="metal")
        b.cyl([x, y + 2.05, cz + 14.4], [3.6, 0.3, 3.6], "#ffe890", collide=False)
    _keep(rect(cx - 40.0, cx + 40.0, cz - 21.0, cz + 18.0))
    # ---- the performers' field
    y = 1.0
    for k, (x, z, w, d, cols, h) in enumerate(((-366.0, 88.0, 18.0, 16.0, (PINK, CREAM), 9.2), (-342.0, 116.0, 20.0, 16.0, (GOLD, PLUM), 9.6),
                                               (-306.0, 86.0, 20.0, 16.0, (TEAL, CREAM), 9.2))):
        area = rect(x - w / 2.0, x + w / 2.0, z - d / 2.0, z + d / 2.0)
        doors = {"x+": [(z - 3.6, z + 3.6, y + 8.4)], "x-": [(z - 3.6, z + 3.6, y + 8.4)]} if k != 1 else \
            {"z-": [(x - 3.6, x + 3.6, y + 8.4)], "x+": [(z - 3.6, z + 3.6, y + 8.4)]}
        _small_tent(b, area, y, cols, h, h + 8.4, doors)
        slab(b, rect(x - w / 2.0 + 0.8, x + w / 2.0 - 0.8, z - d / 2.0 + 0.8, z + d / 2.0 - 0.8), y + 0.14, 0.14, PLANK, studs=True)
        _trunk(b, x - 4.0, z + (d / 2.0 - 3.4), y + 0.14, (NAVY, RED, TEAL)[k])
        b.box([x + 4.4, y + 1.6, z + (d / 2.0 - 2.4)], [5.0, 3.0, 1.8], WOOD)
        b.box([x + 4.4, y + 5.4, z + (d / 2.0 - 1.2)], [4.6, 4.2, 0.3], "#cfeaf8", material="metal")
        for e in (-2.4, 2.4):
            for j in range(4):
                b.sphere([x + 4.4 + e, y + 3.8 + j * 1.1, z + (d / 2.0 - 1.4)], [0.5, 0.5, 0.5], BULB, material="neon", collide=False)
    _trampoline(b, -334.0, 86.0, y)
    RIGS["one"].append(("ct_jugglers", -352.0, y, 100.0, 0.0, {}))
    RIGS["one"].append(("ct_stilts", -322.0, y, 104.0, 0.0, {"q": [-292.0, y, 118.0]}))
    _hay(b, -292.0, 80.0, y, 2)
    _keep(rect(-388.0, -286.0, 74.0, 126.0))


CAMP = (286.0, 219.0)
ALLEY = (282.0, -216.0)


def _trampoline(b: ArenaArea, x: float, z: float, y: float) -> None:
    """An acrobats' trampoline, square, sprung, padded round the edge."""
    for dx in (-5.4, 5.4):
        for dz in (-5.4, 5.4):
            b.box([x + dx, y + 0.8, z + dz], [0.8, 1.6, 0.8], INK)
    for area in (rect(x - 6.0, x + 6.0, z - 6.0, z - 4.6), rect(x - 6.0, x + 6.0, z + 4.6, z + 6.0), rect(x - 6.0, x - 4.6, z - 4.6, z + 4.6),
                 rect(x + 4.6, x + 6.0, z - 4.6, z + 4.6)):
        slab(b, area, y + 1.9, 0.5, SKYBLUE)
    slab(b, rect(x - 4.6, x + 4.6, z - 4.6, z + 4.6), y + 1.75, 0.3, INK)
    _flat(b, x, y + 1.79, z, 9.0, 9.0, "ct_ringstar")
    b.extra["springs"].append({"p": b.at(x, y + 1.75, z), "r": 4.6, "v": 58.0, "kind": "tramp"})
    RIGS["one"].append(("ct_tumblers", x, y + 1.8, z, 0.0, {"i": len(b.extra["springs"]) - 1}))
    _keep(rect(x - 8.0, x + 8.0, z - 8.0, z + 8.0))


def _clown_house(b: ArenaArea, x: float, z: float, y: float, body: str, roof: str, k: int) -> None:
    """A clown's caravan: a house built by somebody laughing -- each storey
    a step to one side of the last, a door too small and a chimney too big."""
    s = 1.0 if k % 2 else -1.0
    b.box([x, y + 0.6, z], [13.0, 1.2, 10.0], INK)
    b.box([x, y + 4.2, z], [12.0, 6.0, 9.0], body)
    b.box([x + s * 1.4, y + 9.4, z], [10.4, 4.4, 8.4], CREAM)
    b.box([x + s * 3.0, y + 12.9, z], [8.4, 2.6, 9.6], roof)
    b.box([x + s * 3.8, y + 15.2, z], [5.4, 2.0, 9.8], roof)
    b.box([x + s * 4.4, y + 17.0, z], [2.6, 1.6, 10.0], roof)
    b.box([x - s * 1.6, y + 15.6, z - 1.0], [2.8, 6.0, 2.8], RED)
    b.box([x - s * 1.6, y + 19.0, z - 1.0], [3.8, 1.0, 3.8], GOLD)
    RIGS["one"].append(("ct_bubbles", x - s * 1.6, y + 19.6, z - 1.0, 0.0, {"seed": k}))
    b.box([x - s * 3.4, y + 3.0, z + 4.6], [2.4, 3.4, 0.24], roof, collide=False)
    b.sphere([x - s * 2.6, y + 3.0, z + 4.8], [0.5, 0.5, 0.5], GOLD, collide=False)
    for dx, dy, c in ((s * 2.8, 5.0, "#ffe2a0"), (s * -0.6, 9.4, "#ffe2a0"), (s * 4.0, 9.6, "#ffe2a0")):
        zz = z + (4.5 if dy < 6.0 else 4.2)
        b.box([x + dx, y + dy, zz + 0.1], [2.8, 2.4, 0.2], WHITE, r=[0.0, 0.0, 0.1 * s], collide=False)
        b.box([x + dx, y + dy, zz + 0.22], [2.0, 1.7, 0.1], c, material="neon", r=[0.0, 0.0, 0.1 * s], collide=False)
    _wheel_pair(b, x - 3.8, z, "x", y, 5.0, 1.7)
    _wheel_pair(b, x + 3.8, z, "x", y, 5.0, 2.4)
    _keep(rect(x - 8.0, x + 9.0, z - 6.0, z + 7.0))


# ============================================================== the back yard
def _back_yard(b: ArenaArea, land: Land) -> None:
    """The back yard, between the performers' entrance and the winter barn:
    the smallest tent in the world and its queue, a practice ring with the
    horses going round it, property wagons, and over the lot of it a high
    wire from tower to tower."""
    def g(x: float, z: float) -> float:
        return land.height(x, z)
    # ---- the smallest tent in the world
    x, z = TINY
    y = UNDER
    _round(b, x, z, 6.6, y + 0.4, 0.4, "#5a3a8a", step=1.1)
    _round(b, x, z, 6.0, y + 0.8, 0.4, CREAM, step=1.0)
    tiny = b.cyl([x, y + 1.6, z], [2.4, 1.6, 2.4], CREAM, decal="ct_gores")
    tiny["dw"] = 1
    hat = b.cone([x, y + 3.1, z], [3.0, 1.6, 3.0], CREAM, collide=False, decal="ct_gores")
    hat["dw"] = 1
    b.box([x, y + 4.2, z], [0.08, 0.9, 0.08], GOLD, collide=False)
    b.box([x + 0.35, y + 4.5, z], [0.6, 0.3, 0.05], RED, collide=False)
    for k in range(10):
        a = math.tau * k / 10.0
        if k != 7:
            b.box([x + math.cos(a) * 6.0, y + 1.6, z + math.sin(a) * 6.0], [0.4, 1.8, 0.4], GOLD)
    _hoarding(b, x, z - 9.6, y, 22.0, ("THE SMALLEST TENT", "IN THE WORLD", "(one at a time please)"), "z+", NAVY, h=5.0)
    RIGS["one"].append(("ct_tinytent", x, y + 0.8, z, 0.0, {}))
    for k in range(5):
        _folk("queue", x + 1.6 + k * 2.6, y, z + 8.4 + (k % 2) * 0.5, -math.pi / 2.0 if k else math.pi, n=k)
    _keep(rect(x - 12.0, x + 14.0, z - 12.0, z + 11.0))
    # ---- the practice ring
    x, z = PRACTICE
    y = PADS["practice"]
    for k in range(40):
        a = math.tau * k / 40.0
        if 8 <= k <= 11 or 28 <= k <= 31:
            continue
        b.box([x + round(math.cos(a) * 15.0, 1), y + 0.5, z + round(math.sin(a) * 15.0, 1)], [2.2, 1.0, 2.2], (RED, CREAM)[k % 2])
    b.cyl([x, y + 0.04, z], [27.0, 0.08, 27.0], "#f0c880", collide=False)
    _tub(b, x, z, y, 2.6, 1.8, TEAL)
    RIGS["one"].append(("ct_ringhorses", x, y, z, 0.0, {"r": 10.6, "n": 3}))
    _keep(rect(x - 17.0, x + 17.0, z - 17.0, z + 17.0))
    # ---- the high wire
    wy = PADS["wire0"] + 24.0
    for k, sz in enumerate((-1.0, 1.0)):
        py = PADS["wire%d" % k]
        x = WIRE_X
        for dx in (-5.0, 5.0):
            for dz in (36.0, 41.0):
                b.box([x + dx, py + 11.6, sz * dz], [1.0, 23.2, 1.0], (RED, TEAL)[k])
        for h in (7.0, 14.0, 20.0):
            for dz in (36.0, 41.0):
                b.box([x, py + h, sz * dz], [9.0, 0.6, 0.6], CREAM)
            for dx in (-5.0, 5.0):
                b.box([x + dx, py + h, sz * 38.5], [0.6, 0.6, 4.0], CREAM)
        slab(b, rect(x - 6.0, x + 16.0, min(sz * 35.0, sz * 42.0), max(sz * 35.0, sz * 42.0)), wy, 0.8, PLANK, studs=True)
        z0, z1 = sorted((sz * 42.0, sz * 53.0))
        _stack_stair(b, x - 16.0, x + 16.0, z0, z1, py, 24.0, 3, PLANK, GOLD)
        _rail(b, "z", x - 5.7, min(sz * 35.6, sz * 41.4), max(sz * 35.6, sz * 41.4), wy)
        _rail(b, "x", sz * 35.3, x + 1.6, x + 16.0, wy)
        _rail(b, "x", sz * 35.3, x - 5.4, x - 1.6, wy)
        b.mark("perch", x + 9.0, wy + 0.4, sz * 38.5)
        for dx in (-3.0, 3.0):
            _poster(b, x + dx * 1.6, py + 3.6, sz * 35.5, "z+" if sz < 0 else "z-", k * 3 + (dx > 0))
        _keep(rect(x - 18.0, x + 18.0, min(sz * 33.0, sz * 55.0), max(sz * 33.0, sz * 55.0)))
    b.box([WIRE_X, wy - 0.25, 0.0], [1.1, 0.5, 70.0], "#c8ccd6", material="metal")
    RIGS["one"].append(("ct_wirewalker", WIRE_X, wy, 0.0, 0.0, {"half": 33.0}))
    # ---- property wagons and what has come off them
    for x, z, along, kind, body, label in ((172.0, -32.0, "x", "gilt", TEAL, "PROPS"), (172.0, 32.0, "x", "gilt", PLUM, "PROPS"),
                                           (276.0, -30.0, "x", "cage", RED, "LIONS (OUT)"), (276.0, 30.0, "x", "cage", TEAL, "LIONS (OUT)"),
                                           (302.0, -30.0, "x", "gilt", RED, "THE BAND"), (302.0, 30.0, "x", "gilt", SKYBLUE, "THE BAND")):
        _wagon(b, x, z, along, g(x, z), kind, body, GOLD, 17.0, label)
    for x, z, c in ((264.0, -12.0, RED), (268.0, 12.0, TEAL), (290.0, 14.0, GOLD)):
        y = g(x, z)
        _tub(b, x, z, y, 2.4, 2.0, c)
        _keep(rect(x - 3.0, x + 3.0, z - 3.0, z + 3.0))
    for k, (x, z) in enumerate(((258.0, -16.0), (283.0, -14.0), (300.0, 12.0), (256.0, 17.0))):
        _trunk(b, x, z, g(x, z), (NAVY, PLUM, RED, TEAL)[k])
    RIGS["one"].append(("ct_unicycles", 286.0, g(286.0, 0.0), 0.0, 0.0, {"w": 20.0, "d": 7.0}))
    RIGS["one"].append(("ct_parade", 262.0, g(262.0, 0.0), 0.0, 0.0, {}))
    _folk("shouter", 226.0, g(226.0, 14.0), 14.0, -1.9)
    _folk("carry", 252.0, g(252.0, -8.0), -8.0, 0.0, q=(316.0, g(316.0, -8.0), -8.0))


PRACTICE = (206.0, 0.0)


# ============================================================ the great barn
def _barn(b: ArenaArea) -> None:
    """The winter quarters: the great red barn at the end of the yard, big
    enough for the elephants to turn round in, lofts down both sides -- and,
    since they are trying out the Christmas show, a blizzard in it."""
    x0, x1, z0, z1 = BARN
    y = PADS["barn"]
    cz = (z0 + z1) / 2.0
    h = 20.0
    wall = "#c83a2c"
    building(b, BARN, y, h, wall, roof_colour="#6a3a4a", floor_colour="#f4f8ff", glass=True, lights="",
             doors={"x-": [(-11.0, 11.0, y + 15.0)], "z-": [(x0 + 8.0, x0 + 18.0, y + 10.0)], "z+": [(x0 + 8.0, x0 + 18.0, y + 10.0)]},
             windows={"z-": [(x1 - 22.0, x1 - 12.0, y + 13.0, y + 18.0)], "z+": [(x1 - 22.0, x1 - 12.0, y + 13.0, y + 18.0)]})
    threshold(b, BARN, "x-", (-11.0, 11.0), y0=y)
    for side in ("z-", "z+"):
        threshold(b, BARN, side, (x0 + 8.0, x0 + 18.0), y0=y)
    gable(b, BARN, y + h + 1.2, "#8a4a58", "x", 7, 1.9, 1.0)
    b.box([(x0 + x1) / 2.0, y + h + 17.6, 0.0], [9.0, 5.0, 7.0], CREAM)
    cap = b.cone([(x0 + x1) / 2.0, y + h + 23.0, 0.0], [13.0, 6.0, 11.0], CREAM, collide=False, decal="ct_gores")
    cap["dw"] = 1
    _flag((x0 + x1) / 2.0, y + h + 25.8, 0.0, 0, 1.9)
    # ---- the front: white trim, crossed boards, the name over the doors
    f = x0
    for za, zb in ((-34.0, -32.2), (32.2, 34.0), (-12.8, -11.0), (11.0, 12.8)):
        b.box([f - 0.2, y + h / 2.0 if abs(za) > 13 or abs(zb) > 13 else y + 7.5, (za + zb) / 2.0],
              [0.4, h if abs(za) > 13 or abs(zb) > 13 else 15.0, zb - za], WHITE)
    b.box([f - 0.2, y + 15.6, 0.0], [0.4, 1.4, 25.6], WHITE)
    b.box([f - 0.2, y + h - 0.4, 0.0], [0.4, 1.2, 64.0], WHITE)
    b.box([f - 0.3, y + 18.0, 0.0], [0.6, 3.4, 34.0], INK)
    _letters(b, f - 0.6, y + 18.0, 0.0, "WINTER QUARTERS", 2.8, "x-")
    for s in (-1.0, 1.0):
        b.box([f - 0.5, y + 7.2, s * 18.4], [0.9, 14.2, 10.6], "#d84a3a")
        for e in (-1.0, 1.0):
            b.box([f - 1.05, y + 7.2, s * 18.4], [0.2, 17.0, 1.1], WHITE, r=[e * 0.62, 0.0, 0.0], collide=False)
    for k in range(3):
        w = 40.0 - k * 13.0
        b.box([f + 0.8, y + h + 1.2 + 4.4 * k + 2.2, 0.0], [1.6, 4.4, w], wall)
        b.box([f + 0.7, y + h + 1.2 + 4.4 * k + 4.7, 0.0], [2.2, 0.6, w + 1.0], WHITE)
    _panel(b, f, y + h + 7.4, 0.0, 6.4, 6.4, "x-", "ct_clock", sticker=True)
    RIGS["one"].append(("ct_clockhands", f - 0.4, y + h + 7.4, 0.0, FACE_YAW["x-"], {}))
    # ---- inside: a loft down each side on posts, a stair up to each
    fl = y + 10.0
    for s in (-1.0, 1.0):
        za, zb = sorted((s * 20.0, s * 32.0))
        slab(b, rect(x0 + 20.0, x1 - 2.0, za, zb), fl, 1.0, PLANK, studs=True)
        for k in range(3):
            b.box([x0 + 21.0 + k * 14.0, y + 0.4 + 4.3, s * 20.8], [1.2, 8.6, 1.2], WOOD_DARK)
        _rail(b, "x", s * 20.3, x0 + 26.4, x1 - 2.2, fl, colour=WHITE, bar=RED)
        la, lb = sorted((s * 14.0, s * 20.0))
        _gantry(b, "x", x1 - 6.0, x0 + 26.0, la, lb, y + 0.4, fl, PLANK2, WHITE)
        slab(b, rect(x0 + 20.0, x0 + 26.0, la, lb), fl, 1.0, PLANK, studs=True)
        for k in range(4):
            b.box([x1 - 7.0 - k * 6.0, fl + 1.1, s * 29.0], [4.6, 2.2, 4.0], (STRAW, "#e4c04e")[k % 2], studs=True)
        strip_light(b, x0 + 34.0, s * 27.0, fl - 1.0, 24.0, "x", "#bfe8ff")
        strip_light(b, x0 + 27.0, s * 27.0, y + h, 40.0, "x", "#e8f4ff")
        # what is under the lofts: a stable end and a workshop end
        for k in range(2):
            b.box([x0 + 28.0 + k * 14.0, y + 2.6, s * 31.0], [8.0, 4.4, 1.6], (RED, TEAL)[k])
            _panel(b, x0 + 28.0 + k * 14.0, y + 6.6, s * 32.0, 6.0, 4.0, "z+" if s < 0 else "z-", "ct_shelf")
    strip_light(b, x0 + 27.0, 0.0, y + h, 40.0, "x", "#e8f4ff")
    # ---- the Christmas show: painted firs, a rink, a snowman, a sleigh
    for k, (x, z, s) in enumerate(((x1 - 7.0, -11.0, 1.2), (x1 - 12.0, 5.0, 0.9), (x1 - 6.0, 10.0, 1.3), (x0 + 10.0, -20.0, 0.9),
                                   (x0 + 10.0, 20.0, 1.0))):
        b.box([x, y + 1.4, z], [1.2 * s, 2.0, 1.2 * s], WOOD_DARK)
        for j in range(3):
            part = b.cone([x, y + 0.4 + (4.0 + j * 2.6) * s, z], [(7.0 - j * 1.8) * s, 4.0 * s, (7.0 - j * 1.8) * s], "#2f8a5a",
                          collide=False)
            b.cone([x, y + 0.4 + (4.9 + j * 2.6) * s, z], [(4.0 - j * 1.0) * s, 2.3 * s, (4.0 - j * 1.0) * s], WHITE, collide=False)
        b.sphere([x, y + 0.4 + 11.6 * s, z], [1.0, 1.0, 1.0], GOLD, material="neon", collide=False)
    b.box([x0 + 27.0, y + 0.46, 0.0], [24.0, 0.12, 14.0], "#a8e4f8", collide=False, r=[0.0, 0.001, 0.0], material="metal")
    sx, sz = x1 - 8.0, 0.0
    for k, r in enumerate((4.6, 3.4, 2.4)):
        b.sphere([sx, y + 0.4 + (2.0, 4.9, 7.2)[k], sz], [r, r * 0.95, r], WHITE)
    b.box([sx - 1.4, y + 7.6, sz], [1.6, 0.4, 0.4], "#ff8a2a", collide=False)
    b.box([sx, y + 8.9, sz], [2.6, 0.3, 2.6], INK)
    b.box([sx, y + 9.8, sz], [1.7, 1.6, 1.7], INK)
    b.box([sx, y + 6.1, sz], [2.9, 0.7, 2.9], RED, collide=False)
    for k, (x, z, c) in enumerate(((x1 - 13.0, -10.0, RED), (x1 - 15.6, -7.0, TEAL), (x1 - 12.0, 11.0, GOLD))):
        b.box([x, y + 1.7, z], [3.0, 2.6, 3.0], c)
        b.box([x, y + 1.72, z], [3.1, 2.7, 0.6], CREAM, collide=False)
        b.box([x, y + 1.74, z], [0.6, 2.7, 3.1], CREAM, collide=False)
    RIGS["one"].append(("ct_blizzard", (x0 + x1) / 2.0, y + 0.5, 0.0, 0.0, {"half": [25.0, 31.0], "h": h - 1.0}))
    RIGS["one"].append(("ct_skaters", x0 + 27.0, y + 0.55, 0.0, 0.0, {"a": 9.6, "b": 4.8}))
    b.mark("perch", x0 + 22.0, fl + 0.4, -17.0)
    _keep(rect(x0 - 14.0, 400.0, z0 - 4.0, z1 + 4.0))
    _folk("shouter", x0 - 6.0, y, 16.0, -1.4)
    _folk("shiver", x0 - 5.0, y, -8.0, -1.8)


# ============================================================ paths and planting
def _walks():
    """The trodden ways between it all: polylines, painted on the land in
    sawdust and lit along one side.  Those with a mirror are given once."""
    both = [((-318.0, 178.0), (-300.0, 190.0), (-300.0, 212.0)),
            ((-302.0, 140.0), (-302.0, 54.0)),
            ((-234.0, 192.0), (-240.0, 212.0)),
            ((-196.0, 178.0), (-190.0, 160.0), (-190.0, 150.0)),
            ((-174.0, 100.0), (-174.0, 56.0)),
            ((-160.0, 48.0), (-150.0, 30.0)),
            ((36.0, 90.0), (36.0, 104.0), (6.0, 130.0), (6.0, 150.0)),
            ((-34.0, 70.0), (-34.0, 90.0), (-10.0, 104.0)),
            ((60.0, 104.0), (100.0, 126.0), (108.0, 190.0)),
            ((176.0, 60.0), (176.0, 90.0), (200.0, 108.0)),
            ((206.0, 26.0), (206.0, 104.0)),
            ((236.0, 212.0), (262.0, 216.0), (330.0, 214.0), (340.0, 192.0)),
            ((300.0, 60.0), (300.0, 130.0)),
            ((262.0, 58.0), (300.0, 60.0), (330.0, 48.0))]
    out = [[(x, s * z) for x, z in line] for line in both for s in (-1.0, 1.0)]
    out += [[(-120.0, 219.0), (-108.0, 219.0)], [(-112.0, 128.0), (10.0, 128.0), (60.0, 140.0), (92.0, 176.0)],
            [(-64.0, 190.0), (-42.0, 180.0)], [(-130.0, -190.0), (-60.0, -150.0), (-26.0, -140.0)],
            [(66.0, -150.0), (100.0, -190.0), (140.0, -210.0), (200.0, -212.0)], [(-66.0, -190.0), (-60.0, -150.0)]]
    return out


def _dist_line(line, x: float, z: float) -> float:
    best = 1e9
    for (ax, az), (cx, cz) in zip(line, line[1:]):
        dx, dz = cx - ax, cz - az
        seg = dx * dx + dz * dz or 1.0
        f = max(0.0, min(1.0, ((x - ax) * dx + (z - az) * dz) / seg))
        best = min(best, math.hypot(ax + dx * f - x, az + dz * f - z))
    return best


WALKS = _walks()


def _on_walk(x: float, z: float, r: float = 4.6) -> bool:
    return any(_dist_line(line, x, z) < r for line in WALKS)


def _planting(b: ArenaArea, land: Land, rng: random.Random) -> None:
    """Lamps and bunting down the walks, then everything that grows: candy-
    floss trees, clipped hedges, beds of tulips, buttercups in the grass."""
    # ---- lamps down the walks, a string of bulbs from each to the next
    for line in WALKS:
        last = None
        walked = 0.0
        for (ax, az), (cx, cz) in zip(line, line[1:]):
            seg = math.hypot(cx - ax, cz - az)
            ux, uz = (cx - ax) / seg, (cz - az) / seg
            d = 9.0 - walked % 32.0 if last is None else 32.0 - walked
            while d < seg:
                x, z = ax + ux * d - uz * 5.6, az + uz * d + ux * 5.6
                if not _blocked(x, z, 1.5) and off_lines(LANES, x, z, 1.0, 8.0) and abs(z) < 244.0:
                    y = land.height(x, z)
                    _lamp(b, x, z, y, 10.0, (TEAL, RED, PLUM)[int(abs(x)) % 3])
                    here = (x, y + 9.4, z)
                    if last is not None and math.hypot(last[0] - x, last[2] - z) < 40.0 and abs(last[1] - y - 9.4) < 7.0:
                        _bulbs(last, here, 12, 2.0)
                    last = here
                else:
                    last = None
                d += 32.0
            walked = seg - (d - 32.0)
    hx, hz = HALF

    def free(x: float, z: float, r: float, margin: float = 11.0) -> bool:
        return not _blocked(x, z, r) and off_lines(LANES, x, z, r, margin) and not _on_walk(x, z, 4.0 + r) and \
            x > -hx + 18.0 and not (abs(x) < 114.0 and abs(z) < 73.0) and not (abs(z) < 26.0 and x > 150.0) and \
            not (abs(z) < 54.0 and x < -226.0) and not (abs(z) < 25.0 and x < -148.0)

    def tree(x: float, z: float) -> bool:
        s = rng.uniform(0.88, 1.35)
        _blossom(b, x, z, land.height(x, z), s, rng.randrange(3))
        return True
    scatter(rng, rect(-hx + 9.0, hx - 9.0, -hz + 9.0, hz - 9.0), 86, 2600, lambda x, z: free(x, z, 4.0), tree)

    def bed(x: float, z: float) -> bool:
        y = land.height(x, z)
        if any(abs(land.height(x + dx, z + dz) - y) > 0.1 for dx, dz in ((3.0, 0.0), (-3.0, 0.0), (0.0, 2.4), (0.0, -2.4))):
            return False
        c = rng.choice(((RED, GOLD), (PINK, WHITE), (LILAC, GOLD), (GOLD, WHITE)))
        b.box([x, y + 0.3, z], [6.4, 0.6, 5.0], "#8a5a3a")
        b.box([x, y + 0.75, z], [5.6, 0.5, 4.2], "#4a9a3e")
        for i in range(3):
            for j in range(2):
                b.box([x - 1.8 + i * 1.8, y + 1.35, z - 1.0 + j * 2.0], [1.1, 0.8, 1.1], c[(i + j) % 2], collide=False,
                      r=[0.0, 0.3 * i + 0.2 + j, 0.0])
        _keep(rect(x - 4.0, x + 4.0, z - 3.4, z + 3.4))
        return True
    scatter(rng, rect(-hx + 9.0, hx - 9.0, -hz + 9.0, hz - 9.0), 44, 2400, lambda x, z: free(x, z, 3.0, 9.0), bed)

    def tuft(x: float, z: float) -> bool:
        y = land.height(x, z)
        k = rng.random()
        if k < 0.45:
            for i in range(3):
                b.box([x + rng.uniform(-1.4, 1.4), y + 0.3, z + rng.uniform(-1.4, 1.4)], [0.5, 0.6, 0.5],
                      rng.choice((WHITE, GOLD, PINK, "#ffe08a")), collide=False, r=[0.0, rng.uniform(0.1, 1.4), 0.0])
        elif k < 0.75:
            b.box([x, y + 0.5, z], [1.6, 1.0, 0.24], "#4a9a3e", collide=False, r=[0.0, rng.uniform(0.1, 1.4), 0.0])
            b.box([x, y + 0.6, z], [1.4, 1.2, 0.24], "#6fc258", collide=False, r=[0.0, rng.uniform(1.7, 3.0), 0.0])
        else:
            s = rng.uniform(1.0, 1.7)
            b.box([x, y + s * 0.9, z], [2.8 * s, 1.8 * s, 2.4 * s], "#3fa35a", studs=True)
            b.box([x + 0.2, y + 1.8 * s + 0.35, z], [1.8 * s, 0.7, 1.5 * s], "#5cbc6a")
            _keep(rect(x - 2.6, x + 2.6, z - 2.4, z + 2.4))
        return True
    scatter(rng, rect(-hx + 6.0, hx - 6.0, -hz + 6.0, hz - 6.0), 210, 2300, lambda x, z: free(x, z, 1.6, 7.0), tuft)


# ==================================================================== edge
def _bank(b: ArenaArea, land: Land, side: str, tree: str, keep) -> None:
    """One side of the wooded bank round the ground, its trees in blossom."""
    rim(b, land.height, random.Random(ord(side[0]) * 3 + ord(side[1])), ["#5f8f4a", "#54a048", "#60b24e"], cap="#74c65c",
        trees=tree, rise=11.0, spread=8.0, step=27.0, keep=keep, sides=(side,), tree_shape="round", buttress=0.3)


def _edge(b: ArenaArea, land: Land, rng: random.Random) -> None:
    """The edge of it: a wooded bank round all four sides, every tree on it
    pink or lilac; beyond it the hills in the last of the sun, a viaduct
    with a train going over it, and the town's other chimneys."""
    for side, tree in (("z-", LILAC), ("z+", PINK), ("x+", "#c4a8f0")):
        _bank(b, land, side, tree, KEEP)
    b.box([0.0, -1.8, 0.0], [3400.0, 1.0, 3200.0], "#7ab868", collide=False)
    hx, hz = HALF
    # rolling hills, near ones green, far ones going the colour of the sky
    for ring, (dist, w, h, colours) in enumerate(((120.0, 170.0, 46.0, ("#6ab458", "#5ca850", "#78bc62")),
                                                 (300.0, 300.0, 84.0, ("#8cbc84", "#9ac090", "#84b08a")),
                                                 (560.0, 460.0, 130.0, ("#b8a8c8", "#c4b0cc", "#b0a4cc")))):
        n = 14 - ring * 2
        for k in range(n * 2):
            a = math.tau * (k + rng.uniform(-0.2, 0.2)) / (n * 2)
            ex, ez = math.cos(a), math.sin(a)
            m = max(abs(ex) / (hx + dist), abs(ez) / (hz + dist))
            x, z = ex / m, ez / m
            ww = w * rng.uniform(0.7, 1.2)
            hill = b.sphere([x, -h * 0.25, z], [ww, h * rng.uniform(0.8, 1.4), ww * 0.8], rng.choice(colours), collide=False)
            hill["r"] = [0.0, round(rng.uniform(0.0, 3.0), 3), 0.0]
    # the viaduct across the north, for the train that is always leaving
    vz = -hz - 190.0
    for k in range(26):
        x = -650.0 + k * 52.0
        b.box([x, 26.0, vz], [9.0, 60.0, 12.0], "#c88a7a", collide=False)
        b.box([x + 26.0, 53.0, vz], [44.0, 7.0, 11.0], "#d89a88", collide=False)
    b.box([0.0, 58.0, vz], [1360.0, 4.0, 15.0], "#e8b8a4", collide=False)
    RIGS["one"].append(("ct_longtrain", 0.0, 60.0, vz, 0.0, {"half": 640.0}))
    # rooftops beyond the station
    for k in range(12):
        x, z = -hx - 60.0 - (k % 3) * 34.0, -165.0 + k * 30.0
        h = rng.uniform(24.0, 44.0)
        c = rng.choice(("#d8705a", "#e8a850", "#c8604a", "#a86a90", "#d88a6a"))
        b.box([x, h / 2.0 - 2.0, z], [18.0, h, 17.0], c, collide=False)
        for j in range(3):
            b.box([x, h - 0.5 + j * 3.0, z], [19.0 - j * 5.0, 3.0, 18.0], "#5a5a8a", collide=False)


# ==================================================================== rigs
def _rigs(b: ArenaArea, land: Land) -> None:
    """Everything that moves, handed to the client (static/js/worlds/
    rail_rivals/circus.js)."""
    def at(p) -> list:
        return [round(v, 2) for v in b.at(*p)]
    for x, y, z, rate, h in RIGS["smoke"]:
        b.rig("rr_smoke", x, y, z, wind=[0.4, 0.2], rate=rate, h=h, size=1.3, colour="#f0dce8")
    # the small things by the hundred, in batches near one another
    for key, kind, size in (("bulbs", "ct_bulbs", 10), ("bunting", "ct_bunting", 8), ("flags", "ct_flags", 14)):
        rows = sorted(RIGS[key], key=lambda r: (round((r[0][0] if key != "flags" else r[0]) / 120.0),
                                                r[0][2] if key != "flags" else r[2]))
        for k in range(0, len(rows), size):
            batch = rows[k:k + size]
            if key == "flags":
                pts = [at(r[:3]) + [r[3], round(r[4], 2)] for r in batch]
                mid = [sum(r[i] for r in batch) / len(batch) for i in range(3)]
            else:
                pts = [[at(r[0]), at(r[1])] + [round(v, 2) for v in r[2:]] for r in batch]
                mid = [sum((r[0][i] + r[1][i]) / 2.0 for r in batch) / len(batch) for i in range(3)]
            b.rig(kind, mid[0], mid[1], mid[2], rows=pts)
    crowd = []
    for row in RIGS["crowd"]:
        a, c, y, line, yaw, seed = row
        if yaw == math.pi / 2.0 and seed >= 10 and seed < 20:
            # (the boxes: rows across, facing the ring)
            crowd.append([b.at(line, 0.0, 0.0)[0], round(y, 2), b.at(0.0, 0.0, min(a, c))[2], b.at(0.0, 0.0, max(a, c))[2],
                          round(yaw, 3), seed, 1])
        else:
            crowd.append([b.at(a, 0.0, 0.0)[0], round(y, 2), b.at(0.0, 0.0, line)[2], b.at(c, 0.0, 0.0)[0], round(yaw, 3), seed, 0])
    b.rig("ct_crowd", 0.0, TOP + 6.0, 0.0, rows=crowd)
    for kind, x, y, z, more in RIGS["beasts"]:
        more = dict(more)
        if more.get("avoid"):
            ax0, ax1, az0, az1 = more["avoid"]
            lo, hi = b.at(ax0, 0.0, az0), b.at(ax1, 0.0, az1)
            more["avoid"] = [[lo[0], hi[0], lo[2], hi[2]]]
        b.rig("ct_beasts", x, y, z, beast=kind, seed=int(abs(x) + abs(z)) % 97, **more)
    for k, (x, y, z, n) in enumerate(RIGS["balloons"]):
        b.rig("ct_balloons", x, y, z, n=n, seed=k)
    if RIGS.get("guys"):
        # the tent's guy ropes, pegged into whatever the ground is there
        for x, z, ux, uz in RIGS["guys"]:
            px, pz = x + ux * 13.0, z + uz * 13.0
            gy = land.height(px, pz) if abs(px) > 110.0 or abs(pz) > 45.0 else TOP
            b.box([px, gy + 0.5, pz], [0.6, 1.4, 0.6], GOLD_DARK)
            dy = EAVE - gy - 0.6
            b.box([x + ux * 6.5, (EAVE + gy + 0.6) / 2.0, z + uz * 6.5], [0.16, 0.16, math.hypot(13.0, dy)], "#c8a878",
                  r=[math.atan2(dy, 13.0), math.atan2(ux, uz), 0.0], collide=False)
    for row in RIGS["one"]:
        kind, x, y, z, yaw, more = row
        more = dict(more)
        if more.get("path"):
            more["path"] = [at(p) for p in more["path"]]
        b.rig(kind, x, y, z, yaw=yaw, **more)
    for k, (role, x, y, z, yaw, more) in enumerate(RIGS["folk"]):
        more = dict(more)
        more.setdefault("n", k)
        b.rig("ct_folk", x, y, z, yaw=yaw, role=role, **more)
    b.rig("ct_trapeze", 0.0, CREST - 6.0, 0.0, half=17.0)
    b.rig("ct_spots", 0.0, WALK_Y, 0.0, floor=TOP, ring=RING_R)
    b.rig("ct_band", 82.0, TOP + 10.0, 0.0, yaw=-math.pi / 2.0)
    b.rig("ct_confetti", 0.0, TOP, 0.0, h=52.0, r=24.0)
    b.rig("ct_understage", 0.0, UNDER, 0.0, ceil=CEIL)
    b.rig("ct_swans", 0.0, 0.5, (CANAL[0] + CANAL[1]) / 2.0, half=131.0)
    b.rig("ct_lionrun", -84.0, UNDER, -34.0)
    b.rig("ct_doves", -60.0, 60.0, 0.0, r=120.0, n=9)


def _marks(b: ArenaArea) -> None:
    """What the places are called, and where a spectator watches from."""
    for x, z, name in ((-350, -150, "the Animal Siding"), (-350, 150, "the Midway Yard"), (0, 0, "the ring"),
                       (-60, 0, "the front of the Big Top"), (80, 0, "the bandstand"), (-130, 0, "the west court"),
                       (130, 0, "the east court"), (-186, 0, "the elephant fountain"), (-300, 0, "Main Street"),
                       (-392, 0, "the old station"), (WHEEL[0], WHEEL[1], "the big wheel"), (HELTER[0], HELTER[1], "the helter-skelter"),
                       (-226, -219, "Menagerie Street"), (-102, -216, "the giraffes"), (-335, -100, "the goods siding"),
                       (-335, 100, "the performers' field"), (6, -168, "the water circus"), (BALLOON[0], BALLOON[1], "the balloon"),
                       (205, -130, "the clown fire station"), (ALLEY[0], ALLEY[1], "Clown Alley"), (-226, 219, "the midway"),
                       (-66, 112, "the sideshow"), (GALLOPERS[0], GALLOPERS[1], "the gallopers"), (-8, 182, "the Hall of Mirrors"),
                       (CHAIRS[0], CHAIRS[1], "the swing chairs"), (206, 128, "the cookhouse"), (CAMP[0], CAMP[1], "the wagon camp"),
                       (TINY[0], TINY[1], "the smallest tent in the world"), (WIRE_X, 0, "the high wire"), (365, 0, "the winter quarters"),
                       (330, 150, "Winter Halt"), (330, -150, "Bandwagon Station"), (36, 78, "the south stage door"),
                       (36, -78, "the north stage door"), (-219, -201, "Menagerie Halt"), (-219, 201, "Midway Halt"),
                       (219, 201, "Cookhouse Halt"), (219, -201, "Clown Alley Halt"), (CANNON[0], -CANNON[1], "the north cannon"),
                       (CANNON[0], CANNON[1], "the south cannon")):
        b.landmark(float(x), float(z), name)
    b.camera(-52.0, TOP + 21.0, 40.0, 6.0, TOP + 8.0, -6.0)
    b.camera(-238.0, 30.0, 6.0, -100.0, 24.0, 0.0)
    b.camera(-150.0, 40.0, -186.0, -230.0, 14.0, -120.0)
    b.camera(-150.0, 38.0, 186.0, -235.0, 10.0, 214.0)
    b.camera(170.0, 46.0, 60.0, 260.0, 8.0, 150.0)
