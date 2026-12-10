"""The Starlight Orbital -- a 1960s space-age luxury hotel in orbit: white
panels and orange carpet, chrome and globe lights, the Earth turning
below the west windows, the Moon over the glass roofs.

Two decks (north is -z; the lower deck is the place's ground, 0; the
upper deck is at 16; the roof, 32, is glass over the atrium and the
pool)::

    z -130 +---- hydroponics ----+------ THE ZERO-G POOL -----+-- spa --+-- gym --+
           |  (crew mess, crew   |  (double height, a glass   | (arcade | (kids'  |
           |   quarters over)    |   roof; the gallery over   |  over)  |  club   |
    z  -48 +---- engine room ----+------ THE ATRIUM ----------+-gift ---+-cinema -+
           |  (a reactor in a    |  (a conversation pit, a    |  shop   | (the    |
           |   pit; the bridge   |   fountain, the orrery;    | (bar    | casino  |
           |   over)             |   a balcony round it)      |  over)  |  over)  |
    z   48 +---- cargo hold -----+-- THE LOBBY ---------------+-- cabins, three ---+
           |  (racks, a          |  -- THE SHUTTLE DOCK (the  |  (two suites over) |
           |   mezzanine; the    |      seekers' shuttle)     |                    |
    z  130 +- library over) -----+-- (the Orbit Room over) ---+--------------------+

A crawlway runs inside the west hull the length of the station, six high;
the reactor has a catwalk round its pit at six; the cargo hold a
mezzanine; the bridge, the cinema, the restaurant and the library stand
in tiers.

The twist is the gravity plates (the rules' ``gravity``): every hider
with nothing over it floats up off the floor.  Cover here is anything
low over a body: the crawlway, the catwalk, the mezzanine, the racks'
bays, the bed canopies, the booths' hoods, the cabanas, the sleep pods,
the shuttle's low cabin.
"""
from __future__ import annotations

import math
import random
from typing import Any, Dict, List, Sequence, Tuple

from ..kit import ArenaArea, carve, flight, ground, letters, plate, rect, sign_decal, slab, wall_sign
from . import catalogue as cat
from . import furniture as fx
from .catalogue import B, C, K, M, R, S, place, stamp
from .grounds import Spots, flat, rail, rig, wall_with
from .rooms import PAINT, covering, paint, pen_door, tiled

HALF = (150.0, 130.0)
SKY = {"top": "#010208", "horizon": "#070d24", "sun": [0.7, 0.06, -0.7], "clouds": 0.0,
       "tint": "#b8a890"}
AMBIENT = "#aab2cc"
GROUND = "#c4c8d0"
FOG = 900.0

# ---------------------------------------------------------------- palette
WHITE = "#eef0f2"
PANEL = "#dde0e6"
GREY = "#a8acb2"
DARK = "#4a4e58"
CHROME = "#d8dce2"
ORANGE = "#f08a2a"
TEAL = "#2ab0a8"
CARPET = "#c8541e"
NAVY = "#24305a"
NEON = "#8af0ff"
GOLD = "#e0b040"
PINK = "#f07aa8"
LIME = "#a8e04a"
PURPLE = "#8a4ad0"
RED = "#d8342a"
HULL = "#c8ccd4"
UNDER = "#8a8e98"
GLASS = "#9ad0f0"
LEAF = "#4aa84a"

# ---------------------------------------------------------------- the plan
D0, C0, D1, C1, TOP = 0.0, 15.4, 16.0, 31.4, 32.0
T, P = 1.2, 0.6
HX, HZ = HALF
IX, IZ = HX - T, HZ - T          # the hull's inner faces
MID = 48.0                       # the inner walls at x = +-48 and z = +-48
MF = MID - P / 2.0               # ... their faces toward the middle
MO = MID + P / 2.0               # ... and away from it
ATRIUM = rect(-36.0, 36.0, -36.0, 36.0)
PIT = rect(-14.0, 14.0, -14.0, 14.0)            # the conversation pit, -0.8 then -1.6
POOL = rect(-32.0, 32.0, -112.0, -66.0)
POOL_BED = -4.0
GALLERY_Z = -60.0                # the pool gallery upstairs runs from here to the atrium
POOL_VOID = rect(-MO, MO, -IZ, GALLERY_Z)
LOBBY_Z = 92.0                   # the wall between the lobby and the dock
LOUNGE = rect(-42.0, -22.0, 60.0, 84.0)         # the lobby's sunken lounge, -1.2
REACTOR = rect(-120.0, -84.0, -18.0, 18.0)      # the reactor's pit, -4
REACTOR_C = (-102.0, 0.0)
POND = rect(-94.0, -80.0, -80.0, -66.0)         # the koi pond in hydroponics, -1.6
CRAWL_AT = -142.5                # the crawlway's wall (its room-side face at -142.2)
CRAWL_IN = CRAWL_AT + P / 2.0
CRAWL_TOP = 6.6                  # its ceiling (6.0 underneath), a ledge on top
CRAWL_VENTS = [(-82.0, -76.0), (-30.0, -24.0), (24.0, 30.0), (70.0, 76.0), (112.0, 118.0)]
RING = (rect(-128.0, -76.0, -26.0, 26.0), REACTOR)   # the reactor's catwalk: outer, inner
CATWALK = 6.6
MEZZ = rect(CRAWL_IN, -MO - PAINT, 110.0, IZ - PAINT)    # the cargo hold's mezzanine
MEZZ_TOP = 7.0
HYDRO_TIERS = [(rect(CRAWL_IN + PAINT, -MO - PAINT, -IZ + PAINT, -110.0), 3.2),
               (rect(CRAWL_IN + PAINT, -MO - PAINT, -110.0, -92.0), 1.6)]
CAB_Z = 60.0                     # the cabins' corridor wall
CABIN_X = (81.5, 115.0)          # the walls between the cabins
SUITE_X = 98.5
SHUTTLE = rect(-24.0, 20.0, 100.0, 122.0)
SHUTTLE_FLOOR = 1.2
SHUTTLE_CEIL = 7.6               # its cabin is low (cover, and room for a seeker)
HATCH = (-4.0, 4.0)
BRIDGE_MID = 17.6                # the bridge's main floor (the well in front is 16)
BRIDGE_HIGH = 19.2
CINEMA_ROWS = [(121.0, 128.0, 1.2), (114.0, 121.0, 2.4), (108.0, 114.0, 3.6), (100.3 + PAINT, 108.0, 4.8)]
CINEMA_AISLE = -38.0             # the aisle along the north wall, z -47.7..-38, at 0
RESTAURANT_TIERS = [(70.0, 90.0, 17.6), (90.0, 110.0, 19.2), (110.0, IZ - PAINT, 20.8)]

# the grand stairs inside the atrium, and the service stairs (each:
# axis, near, far, lo, hi, y near, y far); each service stair's well
# upstairs, the side its rail runs along, and the end its rail closes
GRAND = [("x", 4.0, -36.0, -36.0, -30.0, D0, D1), ("x", -4.0, 36.0, 30.0, 36.0, D0, D1)]
STAIRS = [
    (("x", -56.0, -96.0, -MF + PAINT, -41.65, D0, BRIDGE_MID), rect(-96.0, -56.0, -MF, -41.65), -41.35, -55.7,
     BRIDGE_MID),
    (("x", -60.0, -100.0, MO + PAINT, 54.35, D0, D1), rect(-100.0, -60.0, MO, 54.35), 54.65, -59.7, D1),
    (("x", 100.0, 140.0, MO + PAINT, 54.35, D0, D1), rect(100.0, 140.0, MO, 54.35), 54.65, 99.7, D1),
    (("x", 140.0, 104.0, -54.35, -MO - PAINT, D0, D1), rect(104.0, 140.0, -54.35, -MO), -54.65, 140.3, D1),
]


def inset(area: Tuple[float, float, float, float], by: float = PAINT) -> Tuple[float, float, float, float]:
    x0, x1, z0, z1 = area
    return (x0 + by, x1 - by, z0 + by, z1 - by)


# ================================================================ the walls
_WALLS: List[Dict[str, Any]] = []


def _w(axis: str, at: float, lo: float, hi: float, y0: float, y1: float,
       doors: Sequence[Tuple[float, float, float]] = (),
       wins: Sequence[Tuple[float, float, float, float]] = (), colour: str = WHITE,
       t: float = P, hull: int = 0) -> None:
    _WALLS.append({"axis": axis, "at": at, "t": t, "lo": lo, "hi": hi, "y0": y0, "y1": y1,
                   "doors": list(doors), "wins": list(wins), "colour": colour, "hull": hull})


def _hull_windows() -> Dict[str, List[Tuple[float, float, float, float]]]:
    """(start, end, sill, top) along each side of the hull."""
    west = [(a, a + 10.0, 8.6, 13.6) for a in (-122.0, -100.0, -78.0, -40.0, 30.0, 60.0, 84.0, 108.0)]
    west += [(a, a + 10.0, D1 + 4.0, D1 + 12.0) for a in (-122.0, -100.0, -78.0, 60.0, 84.0, 108.0)]
    west += [(-30.0, 30.0, D1 + 3.2, D1 + 13.6)]                # the bridge's viewscreen
    east = [(a, a + 10.0, 4.0, 12.0) for a in (-122.0, -100.0, -78.0)]
    east += [(a, a + 8.0, 4.0, 11.0) for a in (72.0, 104.0)]
    east += [(a, a + 10.0, D1 + 4.0, D1 + 12.0) for a in (-122.0, -100.0, -78.0, -30.0, 20.0, 70.0, 104.0)]
    north = [(a, a + 10.0, 6.0, 13.0) for a in (-134.0, -112.0, -90.0, -68.0)]
    north += [(-40.0, 40.0, 3.0, 29.0)]                          # the pool hall's great window
    north += [(a, a + 10.0, 4.0, 12.0) for a in (58.0, 80.0, 112.0, 132.0)]
    north += [(a, a + 10.0, D1 + 4.0, D1 + 12.0) for a in (-134.0, -112.0, -90.0, -68.0, 58.0, 80.0, 112.0,
                                                           132.0)]
    south = [(a, a + 10.0, 8.4, 14.0) for a in (-134.0, -110.0, -86.0)]
    south += [(-44.0, 44.0, 2.0, 14.0)]                          # the dock's window
    south += [(a, a + 12.0, 4.0, 11.0) for a in (59.0, 92.0, 126.0)]
    south += [(a, a + 10.0, D1 + 4.0, D1 + 12.0) for a in (-134.0, -110.0, -86.0, -66.0)]
    south += [(-44.0, 44.0, D1 + 6.4, D1 + 14.0)]                # the Orbit Room's window
    south += [(a, a + 12.0, D1 + 4.0, D1 + 12.0) for a in (62.0, 82.0, 112.0, 132.0)]
    return {"west": west, "east": east, "north": north, "south": south}


def _plan() -> None:
    if _WALLS:
        return
    wins = _hull_windows()
    _w("z", -HX + T / 2.0, -HZ, HZ, D0, TOP, wins=wins["west"], colour=HULL, t=T, hull=-1)
    _w("z", HX - T / 2.0, -HZ, HZ, D0, TOP, wins=wins["east"], colour=HULL, t=T, hull=1)
    _w("x", -HZ + T / 2.0, -IX, IX, D0, TOP, wins=wins["north"], colour=HULL, t=T, hull=-1)
    _w("x", HZ - T / 2.0, -IX, IX, D0, TOP, wins=wins["south"], colour=HULL, t=T, hull=1)
    # x = -48 and x = +48: full height beside the pool hall, a deck at a time elsewhere
    for s in (-1.0, 1.0):
        _w("z", s * MID, -IZ, GALLERY_Z, D0, C1, doors=[(-96.0, -88.0, 10.0)],
           wins=[(-120.0, -104.0, D1 + 3.0, D1 + 11.0), (-84.0, -68.0, D1 + 3.0, D1 + 11.0)])
    _w("z", -MID, GALLERY_Z, IZ, D0, C0, doors=[(-6.0, 6.0, 11.0), (66.0, 74.0, 10.0), (104.0, 114.0, 12.0)])
    _w("z", -MID, GALLERY_Z, IZ, D1, C1, doors=[(-58.0, -50.0, D1 + 10.0), (-6.0, 6.0, D1 + 11.0),
                                               (62.0, 70.0, D1 + 10.0)])
    _w("z", MID, GALLERY_Z, IZ, D0, C0, doors=[(-6.0, 6.0, 11.0), (50.0, 58.0, 10.0)])
    _w("z", MID, GALLERY_Z, IZ, D1, C1, doors=[(-58.0, -50.0, D1 + 10.0), (-6.0, 6.0, D1 + 11.0),
                                              (50.0, 58.0, D1 + 10.0)])
    # z = -48
    _w("x", -MID, CRAWL_IN, -MO, D0, C0, doors=[(-104.0, -96.0, 10.0)])
    _w("x", -MID, -IX, CRAWL_IN, CRAWL_TOP, C0)
    _w("x", -MID, -IX, -MO, D1, C1, doors=[(-130.0, -122.0, D1 + 10.0)])
    _w("x", -MID, -MF, MF, D0, C0, doors=[(-16.0, 16.0, 12.0)],
       wins=[(-40.0, -22.0, 2.0, 12.0), (22.0, 40.0, 2.0, 12.0)])
    _w("x", -MID, -MF, MF, D1, C1, doors=[(-12.0, 12.0, D1 + 12.0)],
       wins=[(-40.0, -20.0, D1 + 2.0, D1 + 12.0), (20.0, 40.0, D1 + 2.0, D1 + 12.0)])
    _w("x", -MID, MO, IX, D0, C0, doors=[(70.0, 78.0, 10.0)])
    _w("x", -MID, MO, IX, D1, C1, doors=[(70.0, 78.0, D1 + 10.0)])
    # z = +48
    _w("x", MID, CRAWL_IN, -MO, D0, C0, doors=[(-130.0, -122.0, 10.0)])
    _w("x", MID, -IX, CRAWL_IN, CRAWL_TOP, C0)
    _w("x", MID, -IX, -MO, D1, C1, doors=[(-118.0, -110.0, D1 + 10.0)])
    _w("x", MID, -MF, MF, D0, C0, doors=[(-16.0, 16.0, 12.0)])
    _w("x", MID, -MF, MF, D1, C1, doors=[(-16.0, 16.0, D1 + 12.0)])
    _w("x", MID, MO, IX, D0, C0, doors=[(70.0, 78.0, 10.0)])
    _w("x", MID, MO, IX, D1, C1, doors=[(70.0, 78.0, D1 + 10.0)])
    # the lobby and the dock
    _w("x", LOBBY_Z, -MF, MF, D0, C0, doors=[(-10.0, 10.0, 12.0)],
       wins=[(-40.0, -16.0, 3.0, 12.0), (16.0, 40.0, 3.0, 12.0)])
    # the east band: the spa and the gym, the shop and the cinema; the
    # arcade and the kids' club, the bar and the casino
    _w("z", 100.0, -IZ, -MO, D0, C0, doors=[(-92.0, -84.0, 10.0)])
    _w("z", 100.0, -IZ, -MO, D1, C1, doors=[(-92.0, -84.0, D1 + 10.0)])
    _w("z", 100.0, -MF, MF, D0, C0, doors=[(-46.0, -40.0, 10.0)])
    _w("z", 100.0, -MF, MF, D1, C1, doors=[(-10.0, 10.0, D1 + 12.0)])
    # the crew's quarters and their mess
    _w("z", -100.0, -IZ, -MO, D1, C1, doors=[(-92.0, -84.0, D1 + 10.0)])
    # the cabins and the suites
    _w("x", CAB_Z, MO, IX, D0, C0, doors=[(60.0, 68.0, 10.0), (94.0, 102.0, 10.0), (126.0, 134.0, 10.0)])
    for x in CABIN_X:
        _w("z", x, CAB_Z + P / 2.0, IZ, D0, C0)
    _w("x", CAB_Z, MO, IX, D1, C1, doors=[(66.0, 74.0, D1 + 10.0), (118.0, 126.0, D1 + 10.0)])
    _w("z", SUITE_X, CAB_Z + P / 2.0, IZ, D1, C1)
    # the crawlway's wall, with its vents
    _w("z", CRAWL_AT, -IZ, IZ, D0, CRAWL_TOP - 0.6, doors=[(a, c, CRAWL_TOP - 0.6) for a, c in CRAWL_VENTS],
       colour=GREY)


def _holes(axis: str, face: float, lo: float, hi: float, y0: float, y1: float
           ) -> List[Tuple[float, float, float, float]]:
    """The doors and windows of whichever walls have a face at ``face``
    (paint's holes: a trimmed door's a little wider than the door)."""
    out = []
    for w in _WALLS:
        if w["axis"] != axis:
            continue
        if min(abs(w["at"] - w["t"] / 2.0 - face), abs(w["at"] + w["t"] / 2.0 - face)) > 0.02:
            continue
        if w["hi"] <= lo or w["lo"] >= hi or w["y1"] <= y0 or w["y0"] >= y1:
            continue
        for a, c, top in w["doors"]:
            if top < w["y1"] - 0.8:
                out.append((a - 0.5, c + 0.5, w["y0"] - 1.0, top + 0.5))
            else:
                out.append((a, c, w["y0"] - 1.0, top))
        for a, c, sill, top in w["wins"]:
            out.append((a, c, sill, top))
    # only the holes in this stretch of wall, cut to it
    return [(a, c, max(bot, y0 - 1.0), min(top, y1)) for a, c, bot, top in out
            if top > y0 + 0.01 and bot < y1 - 0.01]


def paint_room(b: ArenaArea, inner: Tuple[float, float, float, float], y0: float, y1: float,
               colour: str, sides: str = "wens") -> None:
    """Paint a room's walls (the sides named: w e n s), with every door and
    window in them left open."""
    x0, x1, z0, z1 = inner
    if "w" in sides:
        paint(b, "z", x0, 1, z0, z1, y0, y1, colour, _holes("z", x0, z0, z1, y0, y1))
    if "e" in sides:
        paint(b, "z", x1, -1, z0, z1, y0, y1, colour, _holes("z", x1, z0, z1, y0, y1))
    if "n" in sides:
        paint(b, "x", z0, 1, x0 + PAINT, x1 - PAINT, y0, y1, colour, _holes("x", z0, x0, x1, y0, y1))
    if "s" in sides:
        paint(b, "x", z1, -1, x0 + PAINT, x1 - PAINT, y0, y1, colour, _holes("x", z1, x0, x1, y0, y1))


# ================================================================ the shell
def _ground(b: ArenaArea) -> None:
    """The lower deck is the ground: plating, cut away outside the hull (it
    is space out there) and for the pits -- the atrium's conversation pit,
    the pool, the reactor's pit, the lobby's lounge, the koi pond."""
    m = b.margin
    outside = [rect(-HX - m, -HX, -HZ - m, HZ + m), rect(HX, HX + m, -HZ - m, HZ + m),
               rect(-HX, HX, -HZ - m, -HZ), rect(-HX, HX, HZ, HZ + m)]
    ground(b, GROUND, soil=UNDER, material="", holes=outside + [PIT, POOL, REACTOR, LOUNGE, POND])
    # the conversation pit: a step down all round, then the floor
    inner = rect(-12.0, 12.0, -12.0, 12.0)
    plate(b, carve(PIT, [inner]), -0.8, 5.2, "#e8e4dc")
    slab(b, inner, -1.6, 4.4, CARPET)
    # the pool: steps down at the north end, then the bed
    x0, x1, z0, z1 = POOL
    for k, y in enumerate((-1.0, -2.0, -3.0)):
        slab(b, rect(x0, x1, z0 + 2.0 * k, z0 + 2.0 * (k + 1)), y, 6.0 + y, "#5ac8e0")
    slab(b, rect(x0, x1, z0 + 6.0, z1), POOL_BED, 2.0, "#3ab0d8")
    b.box([0.0, -0.65, (z0 + z1) / 2.0], [x1 - x0, 0.1, z1 - z0], "#5ad0f0", material="glass", alpha=0.62,
          collide=False)
    # the reactor's pit, and the stair down into it
    slab(b, REACTOR, -4.0, 2.0, DARK)
    flight(b, "z", REACTOR[2], REACTOR[2] + 10.0, REACTOR[0], REACTOR[0] + 6.0, D0, -4.0, GREY, fill=-4.0,
           rise=1.0)
    # the lounge, a step down; the pond
    slab(b, LOUNGE, -1.2, 4.8, "#e8d8b8")
    slab(b, POND, -1.6, 4.4, "#3a5a4a")
    px0, px1, pz0, pz1 = POND
    b.box([(px0 + px1) / 2.0, -0.45, (pz0 + pz1) / 2.0], [px1 - px0, 0.1, pz1 - pz0], "#4ab0a0",
          material="glass", alpha=0.7, collide=False)


def _hull(b: ArenaArea) -> None:
    """The hull and every inside wall, from the plan."""
    for w in _WALLS:
        doors = [(a, c, w["y0"], top) for a, c, top in w["doors"]]
        if w["hull"]:
            wall_with(b, w["axis"], w["at"], w["t"], w["lo"], w["hi"], w["y0"], w["y1"], w["colour"], doors,
                      w["wins"], frame=GREY, out=w["hull"], glass_colour="#8ab4e8")
        else:
            wall_with(b, w["axis"], w["at"], w["t"], w["lo"], w["hi"], w["y0"], w["y1"], w["colour"], doors,
                      w["wins"], frame=CHROME, glass_colour="#b8e0f0")
    # the crawlway's ceiling, a ledge along the west wall over it
    slab(b, rect(-IX, CRAWL_IN, -IZ, IZ), CRAWL_TOP, 0.6, GREY)


def _decks(b: ArenaArea) -> None:
    """The upper deck (open over the atrium, the pool and the stairs) and
    the roof (glass over the atrium and the pool); the tiers."""
    inner = rect(-IX, IX, -IZ, IZ)
    holes = [ATRIUM, POOL_VOID] + [s[1] for s in STAIRS]
    plate(b, carve(inner, holes), D1, 0.6, "#b8bcc4", studs=True)
    plate(b, carve(inner, [ATRIUM, POOL_VOID]), TOP, 0.6, "#9aa0aa")
    for x0, x1, z0, z1 in (ATRIUM, POOL_VOID):
        b.box([(x0 + x1) / 2.0, TOP - 0.3, (z0 + z1) / 2.0], [x1 - x0, 0.6, z1 - z0], GLASS,
              material="glass", alpha=0.22)
        n = max(2, int((x1 - x0) // 12.0))
        for k in range(1, n):
            b.box([x0 + k * (x1 - x0) / n, TOP - 0.9, (z0 + z1) / 2.0], [0.4, 0.6, z1 - z0], CHROME,
                  material="metal")
    # the tiers upstairs: the bridge, the restaurant
    bridge = carve(rect(-126.0, -MO - PAINT, -MF + PAINT, MF - PAINT), [STAIRS[0][1]])
    plate(b, bridge, BRIDGE_MID, BRIDGE_MID - D1, "#3a4470")
    for area in (rect(-124.0, -100.0, -MF + PAINT, -38.0), rect(-124.0, -60.0, 38.0, MF - PAINT)):
        slab(b, area, BRIDGE_HIGH, BRIDGE_HIGH - BRIDGE_MID, "#2a3460")
    for z0, z1, y in RESTAURANT_TIERS:
        slab(b, rect(-MF + PAINT, MF - PAINT, z0, z1), y, y - D1, "#e8dcc8")
    # the lower tiers: hydroponics' beds, the cinema's rows, the mezzanine
    for area, y in HYDRO_TIERS:
        slab(b, area, y, y, "#6a5a48")
    for x0, x1, y in CINEMA_ROWS:
        slab(b, rect(x0, x1, CINEMA_AISLE, MF - PAINT), y, y, "#5a1a24")
    slab(b, MEZZ, MEZZ_TOP, 0.6, GREY)
    for x in (-130.0, -110.0, -90.0, -70.0):
        b.box([x, (MEZZ_TOP - 0.6) / 2.0, 111.0], [0.8, MEZZ_TOP - 0.6, 0.8], DARK, material="metal")


def _stair_rail(b: ArenaArea, s, at: float, colour: str = CHROME) -> None:
    """A balustrade up the open side of a flight, a piece to a step (solid)."""
    axis, near, far, lo, hi, y0, y1 = s
    steps = max(1, int(math.ceil(abs(y1 - y0) / 1.6 - 1e-6)))
    run = (far - near) / steps
    dy = (y1 - y0) / steps
    for k in range(steps):
        a, c = near + run * k, near + run * (k + 1)
        top = y0 + dy * (k + 1)
        if axis == "x":
            b.box([(a + c) / 2.0, top + 1.6, at], [abs(c - a), 3.2, 0.5], colour, material="metal")
        else:
            b.box([at, top + 1.6, (a + c) / 2.0], [0.5, 3.2, abs(c - a)], colour, material="metal")


def float_flight(b: ArenaArea, s, colour: str, carpet: str) -> None:
    """A flight of floating treads (open underneath -- somewhere to be
    under, high up), a carpet runner up the middle."""
    axis, near, far, lo, hi, y0, y1 = s
    steps = max(1, int(math.ceil(abs(y1 - y0) / 1.6 - 1e-6)))
    run = (far - near) / steps
    dy = (y1 - y0) / steps
    for k in range(steps):
        a, c = near + run * k, near + run * (k + 1)
        top = y0 + dy * (k + 1)
        th = min(1.0, top - y0)
        b.box([(a + c) / 2.0, top - th / 2.0, (lo + hi) / 2.0], [abs(c - a), th, hi - lo], colour)
        b.box([(a + c) / 2.0, top + 0.02, (lo + hi) / 2.0], [abs(c - a) - 0.2, 0.04, hi - lo - 1.6], carpet,
              collide=False)


def _stairs(b: ArenaArea) -> None:
    """The grand stairs sweeping up the atrium's sides to the balcony; the
    service stairs up the walls of the engine room, the cargo hold, the
    cabins' corridor and the gym, with rails round their wells upstairs."""
    for s in GRAND:
        axis, near, far, lo, hi, y0, y1 = s
        float_flight(b, s, WHITE, ORANGE)
        _stair_rail(b, s, hi + 0.25 if lo < 0 else lo - 0.25)
    for s, well, side, end, y in STAIRS:
        axis, near, far, lo, hi, y0, y1 = s
        flight(b, axis, near, far, lo, hi, y0, y1, "#9aa0aa", fill=D0, rise=1.65)
        x0, x1, z0, z1 = well
        rail(b, "x", side, x0, x1, y, CHROME, h=3.2, t=0.5)
        rail(b, "z", end, z0, z1, y, CHROME, h=3.2, t=0.5)


def _balcony_rails(b: ArenaArea) -> None:
    """Chrome rails round the atrium's balcony (gaps where the grand stairs
    land) and along the pool gallery's edge (a gap for the diving board)."""
    x0, x1, z0, z1 = ATRIUM
    rail(b, "x", z0 - 0.3, x0 - 0.55, x1 + 0.55, D1, CHROME, h=3.2, t=0.5)
    rail(b, "x", z1 + 0.3, x0 - 0.55, x1 + 0.55, D1, CHROME, h=3.2, t=0.5)
    rail(b, "z", x0 - 0.3, -30.0, z1 + 0.05, D1, CHROME, h=3.2, t=0.5)
    rail(b, "z", x1 + 0.3, z0 - 0.05, 30.0, D1, CHROME, h=3.2, t=0.5)
    rail(b, "x", GALLERY_Z + 0.3, -MF + PAINT, -1.4, D1, CHROME, h=3.2, t=0.5)
    rail(b, "x", GALLERY_Z + 0.3, 1.4, MF - PAINT, D1, CHROME, h=3.2, t=0.5)


# ================================================================ furniture
def round_table(d: float, h: float = 3.0, top: str = WHITE, leg: str = CHROME, cloth: str = "") -> List[cat.Part]:
    """A tulip table: one stem, a round top (the floor under it is open)."""
    parts = [C(0.0, 0.0, 0.0, d * 0.45, 0.3, d * 0.45, leg, m="metal"),
             C(0.0, 0.3, 0.0, 0.6, h - 0.6, 0.6, leg, m="metal"),
             C(0.0, h - 0.3, 0.0, d, 0.3, d, top)]
    if cloth:
        parts.append(C(0.0, h - 0.9, 0.0, d + 0.2, 0.6, d + 0.2, cloth))
    return parts


def tulip_chair(colour: str) -> List[cat.Part]:
    return [C(0.0, 0.0, 0.0, 1.4, 0.2, 1.4, WHITE), C(0.0, 0.2, 0.0, 0.4, 1.2, 0.4, WHITE),
            C(0.0, 1.4, 0.0, 2.0, 0.5, 2.0, colour), B(0.0, 1.9, -0.8, 2.0, 1.8, 0.4, colour)]


def lounger(colour: str) -> List[cat.Part]:
    """A sun lounger, its back up at the head (-z)."""
    return [B(0.0, 0.0, 0.0, 2.6, 0.9, 7.0, WHITE), B(0.0, 0.9, 0.8, 2.4, 0.4, 5.2, colour),
            B(0.0, 0.9, -2.6, 2.4, 1.8, 1.4, colour)]


def parasol(colour: str, h: float = 7.0) -> List[cat.Part]:
    """A ringed parasol (a little Saturn): a canopy over a body's head --
    something to be under when the gravity goes."""
    return [C(0.0, 0.0, 0.0, 1.6, 0.4, 1.6, GREY), C(0.0, 0.4, 0.0, 0.3, h - 0.4, 0.3, CHROME, m="metal"),
            C(0.0, h, 0.0, 8.4, 0.5, 8.4, colour), C(0.0, h + 0.5, 0.0, 6.0, 0.5, 6.0, colour),
            C(0.0, h + 1.0, 0.0, 3.0, 0.4, 3.0, WHITE),
            M("ring", 0.0, h + 0.15, 0.0, 10.6, 0.2, 10.6, GOLD, ghost=True)]


def planter(d: float, h: float, colour: str = WHITE) -> List[cat.Part]:
    return [C(0.0, 0.0, 0.0, d, h, d, colour), C(0.0, h - 0.05, 0.0, d - 0.6, 0.1, d - 0.6, "#4a3424", ghost=True)]


def alien_palm(h: float, frond: str = PURPLE, pot: str = WHITE) -> List[cat.Part]:
    """A tall potted plant from somewhere else: a ringed stem, fronds
    sticking out level at the top (solid, like the rest of it)."""
    parts = planter(4.0, 2.4, pot)
    parts.append(C(0.0, 2.4, 0.0, 0.8, h - 2.4, 0.8, "#6a8a3a"))
    for k in range(int(h // 3)):
        parts.append(C(0.0, 3.4 + k * 3.0, 0.0, 1.2, 0.4, 1.2, "#8aaa4a"))
    parts.append(S(0.0, h - 0.6, 0.0, 2.2, 1.6, 2.2, frond))
    parts.append(B(0.0, h - 0.2, 0.0, 7.0, 0.4, 1.2, frond))
    parts.append(B(0.0, h - 0.4, 0.0, 1.2, 0.4, 7.0, frond))
    parts.append(S(0.0, h + 0.6, 0.0, 1.0, 1.0, 1.0, "#f4e04a"))
    return parts


def bubble_pod(colour: str) -> List[cat.Part]:
    """A hooded lounge pod: a curved back, a seat, a hood over it all at
    a little over six (a body fits in under it, and stays put in zero-g)."""
    return [C(0.0, 0.0, 0.0, 8.4, 0.5, 8.4, WHITE),
            B(0.0, 0.5, -3.6, 8.0, 6.3, 1.0, WHITE), B(-3.6, 0.5, -1.2, 1.0, 6.3, 4.0, WHITE),
            B(3.6, 0.5, -1.2, 1.0, 6.3, 4.0, WHITE),
            B(0.0, 0.5, -2.4, 6.0, 1.4, 1.6, colour), R(0.0, 1.9, -2.9, 6.0, 2.2, 0.8, colour),
            C(0.0, 6.8, -0.6, 9.0, 0.8, 7.8, WHITE), C(0.0, 7.6, -0.8, 7.0, 0.6, 6.0, colour),
            C(0.0, 6.6, -0.6, 3.0, 0.2, 3.0, "#fff2c0", m="neon")]


def canopy(w: float, d: float, h: float, colour: str, post: str = CHROME, top: str = "") -> List[cat.Part]:
    """A flat canopy on four posts, its underside at ``h``."""
    parts = [B(0.0, h, 0.0, w, 0.6, d, colour)]
    if top:
        parts.append(B(0.0, h + 0.6, 0.0, w - 1.0, 0.3, d - 1.0, top))
    for sx in (-1, 1):
        for sz in (-1, 1):
            parts.append(C(sx * (w / 2.0 - 0.5), 0.0, sz * (d / 2.0 - 0.5), 0.5, h, 0.5, post, m="metal"))
    return parts


def console(w: float, colour: str = NAVY) -> List[cat.Part]:
    """A bank of controls: a sloped desk (stepped), lights and dials."""
    parts = [B(0.0, 0.0, 0.0, w, 2.6, 2.4, colour), B(0.0, 2.6, -0.5, w, 0.8, 1.4, colour),
             B(0.0, 3.4, -0.9, w, 0.8, 0.6, colour)]
    lights = ["#ff4a3a", "#4aff6a", "#ffd23a", "#4ad8ff"]
    for k in range(int(w // 1.2)):
        x = -w / 2.0 + 0.6 + k * 1.2
        parts.append(B(x, 2.6, 0.25, 0.5, 0.06, 0.5, lights[k % 4], m="neon", ghost=True))
        parts.append(B(x, 3.4, -0.25, 0.4, 0.06, 0.4, lights[(k + 2) % 4], m="neon", ghost=True))
    return parts


def sleep_pod(colour: str) -> List[cat.Part]:
    """A capsule to sleep in, open at the front (+z): a body stands in its
    mouth under its roof at a little over six."""
    return [B(0.0, 0.0, 0.0, 6.4, 0.6, 8.0, WHITE),
            B(-2.95, 0.6, 0.0, 0.5, 6.2, 8.0, WHITE), B(2.95, 0.6, 0.0, 0.5, 6.2, 8.0, WHITE),
            B(0.0, 0.6, -3.75, 5.4, 6.2, 0.5, WHITE), B(0.0, 6.8, 0.0, 6.4, 0.8, 8.0, WHITE),
            B(0.0, 0.6, -2.0, 5.4, 1.0, 3.4, colour), R(0.0, 1.6, -3.0, 3.0, 0.8, 1.2, "#f4f4f4"),
            B(0.0, 6.75, -1.0, 3.0, 0.05, 1.2, "#fff2c0", m="neon", ghost=True),
            B(0.0, 7.0, 4.05, 6.4, 0.4, 0.1, colour, ghost=True)]


def round_bed(colour: str, d: float = 10.0) -> List[cat.Part]:
    return [C(0.0, 0.0, 0.0, d, 1.0, d, WHITE), C(0.0, 1.0, 0.0, d - 0.6, 0.8, d - 0.6, colour),
            B(0.0, 1.8, -d / 2.0 + 1.6, d * 0.6, 0.8, 1.4, "#f4f4f4"),
            B(0.0, 0.0, -d / 2.0 - 0.3, d, 5.0, 0.6, colour)]


def screen_frame(w: float, h: float) -> List[cat.Part]:
    """A wall screen's frame (drawn on a wall facing +z): a chrome surround
    round a dark face (rigs light it)."""
    return [B(0.0, 0.0, 0.0, w + 0.8, h + 0.8, 0.2, CHROME, m="metal"), B(0.0, 0.4, 0.2, w, h, 0.06, "#0a0e1a")]


# ================================================================ paint, floors, lights
def _west_paint(b: ArenaArea, z0: float, z1: float, y0: float, y1: float, colour: str) -> None:
    """A room in the west band, lower deck: the crawlway's wall below the
    ledge, the hull above it."""
    paint_room(b, rect(CRAWL_IN, -MO, z0, z1), y0, y1, colour, "ens")
    paint(b, "z", CRAWL_IN, 1, z0, z1, y0, CRAWL_TOP - 0.6, colour, _holes("z", CRAWL_IN, z0, z1, y0, 6.0))
    paint(b, "z", -IX, 1, z0, z1, CRAWL_TOP, y1, colour, _holes("z", -IX, z0, z1, CRAWL_TOP, y1))


def _paint(b: ArenaArea) -> None:
    # the lower deck
    paint(b, "z", -IX, 1, -IZ, IZ, D0, CRAWL_TOP - 0.6, "#8a8e98")
    paint(b, "z", CRAWL_AT - P / 2.0, -1, -IZ, IZ, D0, CRAWL_TOP - 0.6, "#8a8e98",
          _holes("z", CRAWL_AT - P / 2.0, -IZ, IZ, D0, 6.0))
    _west_paint(b, -IZ, -MO, D0, C0, "#e4f0e0")
    _west_paint(b, -MF, MF, D0, C0, "#c8ccd8")
    _west_paint(b, MO, IZ, D0, C0, "#e0dcd0")
    paint_room(b, rect(-MF, MF, -IZ, GALLERY_Z), D0, C1, "#d8f0f4", "wen")
    paint_room(b, rect(-MF, MF, GALLERY_Z, -MO), D0, C0, "#d8f0f4", "wes")
    paint_room(b, rect(-MF, MF, -MF, MF), D0, C0, "#f4f0e8")
    paint_room(b, rect(-MF, MF, MO, LOBBY_Z - P / 2.0), D0, C0, "#f4e8d4")
    paint_room(b, rect(-MF, MF, LOBBY_Z + P / 2.0, IZ), D0, C0, "#d0d4dc")
    paint_room(b, rect(MO, 99.7, -IZ, -MO), D0, C0, "#e8e0f4")
    paint_room(b, rect(100.3, IX, -IZ, -MO), D0, C0, "#d8e4f4")
    paint_room(b, rect(MO, 99.7, -MF, MF), D0, C0, "#f8f0c8")
    paint_room(b, rect(100.3, IX, -MF, MF), D0, C0, "#6a1a2a")
    paint_room(b, rect(MO, IX, MO, CAB_Z - P / 2.0), D0, C0, "#f0e8e0")
    for (x0, x1), colour in zip(((MO, CABIN_X[0] - 0.3), (CABIN_X[0] + 0.3, CABIN_X[1] - 0.3),
                                 (CABIN_X[1] + 0.3, IX)), ("#f8d8e4", "#d8ecf8", "#d8e0ec")):
        paint_room(b, rect(x0, x1, CAB_Z + P / 2.0, IZ), D0, C0, colour)
    # the upper deck
    paint_room(b, rect(-IX, -100.3, -IZ, -MO), D1, C1, "#c8d4c8")
    paint_room(b, rect(-99.7, -MO, -IZ, -MO), D1, C1, "#f0ece0")
    paint_room(b, rect(-IX, -MO, -MF, MF), D1, C1, "#2a3458")
    paint_room(b, rect(-IX, -MO, MO, IZ), D1, C1, "#1e4a4a")
    paint_room(b, rect(-MF, MF, GALLERY_Z, -MO), D1, C1, "#d8f0f4", "wes")
    paint_room(b, rect(-MF, MF, -MF, MF), D1, C1, "#f4f0e8")
    paint_room(b, rect(-MF, MF, MO, IZ), D1, C1, "#f8f0e0")
    paint_room(b, rect(MO, 99.7, -IZ, -MO), D1, C1, "#2a1a4a")
    paint_room(b, rect(100.3, IX, -IZ, -MO), D1, C1, "#f8e890")
    paint_room(b, rect(MO, 99.7, -MF, MF), D1, C1, "#1a2448")
    paint_room(b, rect(100.3, IX, -MF, MF), D1, C1, "#1e4a2a")
    paint_room(b, rect(MO, IX, MO, CAB_Z - P / 2.0), D1, C1, "#e8e0f0")
    paint_room(b, rect(MO, SUITE_X - 0.3, CAB_Z + P / 2.0, IZ), D1, C1, "#e8d8f4")
    paint_room(b, rect(SUITE_X + 0.3, IX, CAB_Z + P / 2.0, IZ), D1, C1, "#f8e4d0")


def _floors(b: ArenaArea) -> None:
    """Floor coverings: carpet, tiles, plating, rubber."""
    lo = D0
    covering(b, rect(-IX, -142.8, -IZ, IZ), lo, "#6a6e78", "rivets")
    for z0, z1, colour in ((-92.0, -MO, "#8a9a7a"), (-MF, MF, "#5a5e6a"), (MO, IZ, "#8a8478")):
        for piece in carve(rect(CRAWL_IN, -MO, z0, z1), [POND, REACTOR, RING[0]]):
            covering(b, piece, lo, colour)
    for area, y in HYDRO_TIERS:
        covering(b, area, y, "#5a4434")
    hall = rect(-MF, MF, -IZ, -MO)
    for piece in carve(hall, [rect(-33.0, 33.0, -113.0, -65.0)]):
        tiled(b, piece, lo, "#e8f4f8", "tiles", 12.0)
    covering(b, carve(rect(-MF, MF, -MF, MF), [rect(-22.0, 22.0, -22.0, 22.0)])[0], lo, "#f4f2ee")
    for piece in carve(rect(-MF, MF, -MF, MF), [rect(-22.0, 22.0, -22.0, 22.0)])[1:]:
        covering(b, piece, lo, "#f4f2ee")
    for piece in carve(rect(-22.0, 22.0, -22.0, 22.0), [PIT]):
        covering(b, piece, lo, ORANGE)
    for piece in carve(rect(-MF, MF, MO, LOBBY_Z - P / 2.0), [LOUNGE]):
        covering(b, piece, lo, CARPET)
    covering(b, LOUNGE, -1.2, "#f4e0b0")
    covering(b, rect(-MF, MF, LOBBY_Z + P / 2.0, IZ), lo, "#8a8e98", "rivets")
    tiled(b, rect(MO, 99.7, -IZ, -MO), lo, "#e8e0f0", "tiles", 12.0)
    covering(b, rect(100.3, IX, -IZ, -MO), lo, "#3a4a6a")
    covering(b, rect(MO, 99.7, -MF, MF), lo, "#f4d8a0")
    covering(b, rect(100.3, IX, -MF, CINEMA_AISLE), lo, "#8a1a2a")
    covering(b, rect(128.0, IX, CINEMA_AISLE, MF), lo, "#8a1a2a")
    for x0, x1, y in CINEMA_ROWS:
        covering(b, rect(x0, x1, CINEMA_AISLE, MF - PAINT), y, "#8a1a2a")
    covering(b, rect(MO, IX, MO, CAB_Z - P / 2.0), lo, "#c86a3a")
    for (x0, x1), colour in zip(((MO, CABIN_X[0] - 0.3), (CABIN_X[0] + 0.3, CABIN_X[1] - 0.3),
                                 (CABIN_X[1] + 0.3, IX)), ("#f4b8c8", "#a8d0f0", "#8a9ab8")):
        covering(b, rect(x0, x1, CAB_Z + P / 2.0, IZ), lo, colour)
    covering(b, MEZZ, MEZZ_TOP, "#7a7e88", "rivets")
    # upstairs
    up = D1
    covering(b, rect(-IX, -100.3, -IZ, -MO), up, "#6a7a6a")
    covering(b, rect(-99.7, -MO, -IZ, -MO), up, "#e8e0d0", "tiles")
    covering(b, rect(-IX, -126.0, -MF, MF), up, "#2a3460")
    for piece in carve(rect(-126.0, -MO - PAINT, -MF + PAINT, MF - PAINT),
                       [STAIRS[0][1], rect(-124.0, -100.0, -MF, -38.0), rect(-124.0, -60.0, 38.0, MF)]):
        covering(b, piece, BRIDGE_MID, "#3a4a80")
    for area in (rect(-124.0, -100.0, -MF + PAINT, -38.0), rect(-124.0, -60.0, 38.0, MF - PAINT)):
        covering(b, area, BRIDGE_HIGH, "#4a5a90")
    for piece in carve(rect(-IX, -MO, MO, IZ), [STAIRS[1][1]]):
        covering(b, piece, up, "#7a3a2a")
    covering(b, rect(-MF, MF, GALLERY_Z, -MO), up, "#e8f4f8", "tiles")
    for piece in carve(rect(-MF, MF, -MF, MF), [ATRIUM]):
        covering(b, piece, up, CARPET)
    covering(b, rect(-MF + PAINT, MF - PAINT, MO, 70.0), up, CARPET)
    for z0, z1, y in RESTAURANT_TIERS:
        covering(b, rect(-MF + PAINT, MF - PAINT, z0, z1), y, CARPET)
    covering(b, rect(MO, 99.7, -IZ, -MO), up, "#2a1a3a", "neongrid")
    for piece in carve(rect(100.3, IX, -IZ, -MO), [STAIRS[3][1]]):
        covering(b, piece, up, "#4ab0e0")
    covering(b, rect(MO, 99.7, -MF, MF), up, "#1a2040")
    covering(b, rect(100.3, IX, -MF, MF), up, "#a81a2a")
    for piece in carve(rect(MO, IX, MO, CAB_Z - P / 2.0), [STAIRS[2][1]]):
        covering(b, piece, up, "#8a6ab0")
    covering(b, rect(MO, SUITE_X - 0.3, CAB_Z + P / 2.0, IZ), up, "#f4d0e8")
    covering(b, rect(SUITE_X + 0.3, IX, CAB_Z + P / 2.0, IZ), up, "#f0c890")


def _lights(b: ArenaArea) -> None:
    """Ceiling strips (fixed into the ceilings) and globe pendants."""
    for x in (-120.0, -80.0, 72.0, 124.0):
        for z in (-110.0, -70.0, -20.0, 20.0, 70.0, 110.0):
            for y in (C0, C1):
                if y == C0 and x < -100.0 and abs(z) < 30.0:
                    continue
                b.box([x, y - 0.15, z], [12.0, 0.5, 1.4], "#f4f8ff", material="neon", collide=False)
    for x in (-24.0, 24.0):
        for z in (70.0, 110.0):
            b.box([x, C0 - 0.15, z], [10.0, 0.5, 1.4], "#fff4e0", material="neon", collide=False)
    for x, z in ((-42.0, -42.0), (42.0, -42.0), (-42.0, 42.0), (42.0, 42.0)):
        stamp(b, fx.pendant(3.0, shade=WHITE, lamp="#fff2c0"), x, z, C0)
        stamp(b, fx.pendant(3.6, shade=ORANGE, lamp="#fff2c0"), x, z, C1)


# ================================================================ the atrium
def _atrium(b: ArenaArea) -> None:
    """The heart of the hotel: the conversation pit round the fountain, the
    orrery hanging over it from the glass roof, the glass lifts, planters
    of things that never grew on Earth, hooded pods on the walkway."""
    y = -1.6
    for x, z, q in ((0.0, -9.4, 0), (0.0, 9.4, 2), (-9.4, 0.0, 1), (9.4, 0.0, 3)):
        stamp(b, fx.sofa(ORANGE, 12.0, 3.6), x, z, y, q)
    for x, z in ((-10.2, -10.2), (10.2, -10.2), (-10.2, 10.2), (10.2, 10.2)):
        stamp(b, round_table(2.6, 2.2, WHITE), x, z, y)
    # the fountain's basin
    stamp(b, [C(0.0, 0.0, 0.0, 9.0, 1.4, 9.0, WHITE), C(0.0, 1.35, 0.0, 8.0, 0.1, 8.0, "#5ad0f0", m="glass",
                                                          a=0.7, ghost=True),
              C(0.0, 1.4, 0.0, 1.6, 1.6, 1.6, CHROME, m="metal"), S(0.0, 3.0, 0.0, 1.4, 1.4, 1.4, NEON, m="neon")],
          0.0, 0.0, y)
    for x, z in ((-24.0, -18.0), (24.0, -18.0), (-24.0, 18.0), (24.0, 18.0)):
        stamp(b, alien_palm(11.0, PURPLE if x < 0 else "#e85aa8"), x, z, D0)
    # the lifts: glass tubes up to the roof, a gangway from the balcony
    for s in (-1.0, 1.0):
        x = s * 31.0
        b.cyl([x, (D0 + C1) / 2.0, 0.0], [6.0, C1 - D0, 6.0], "#b8e8ff", material="glass", alpha=0.25)
        b.cyl([x, 0.3, 0.0], [7.0, 0.6, 7.0], CHROME, material="metal")
        b.cyl([x, C1 - 0.4, 0.0], [7.0, 0.8, 7.0], CHROME, material="metal")
        slab(b, rect(min(s * 34.0, s * 36.0), max(s * 34.0, s * 36.0), -2.4, 2.4), D1, 0.6, CHROME)
    # hooded pods on the walkway's corners
    for x, z, q in ((-42.0, -42.0, 0), (42.0, -42.0, 0), (-42.0, 42.0, 2), (42.0, 42.0, 2)):
        stamp(b, bubble_pod(ORANGE if x < 0 else TEAL), x, z, D0, q)
    # benches along the walkway, the sign over the lobby
    for x, z, q in ((-42.0, -14.0, 1), (-42.0, 14.0, 1), (42.0, -14.0, 3), (42.0, 14.0, 3)):
        stamp(b, [B(0.0, 0.0, 0.0, 8.0, 1.4, 2.4, WHITE), B(0.0, 1.4, 0.0, 7.6, 0.4, 2.2, ORANGE)], x, z, D0, q)
    wall_sign(b, 0.0, 13.0, MF - PAINT - 0.35, 30.0, 2.4, sign_decal("THE STARLIGHT ORBITAL", NAVY, "#f4d878", 10.0),
              "z-", NAVY)
    wall_sign(b, 0.0, 13.6, -MF + PAINT + 0.35, 18.0, 1.6, sign_decal("POOL", "#2ab0c8", "#ffffff", 6.0), "z+", WHITE)
    letters_x = [(-MF + PAINT + 0.35, "x+", "ENGINEERING"), (MF - PAINT - 0.35, "x-", "SHOPS AND PICTURES")]
    for x, facing, text in letters_x:
        wall_sign(b, x, 12.6, 0.0 + 14.0, 16.0, 1.4, sign_decal(text, NAVY, "#ffffff", 8.0), facing, NAVY)
    # disguises
    for k, (x, z) in enumerate(((-12.6, -12.6), (12.6, 12.6), (-12.6, 12.6), (12.6, -12.6))):
        place(b, "lava_lamp", x, z, -0.8)
    place(b, "cocktail_orb", -10.2, -10.2, y + 2.2)
    place(b, "cocktail_orb", 10.2, 10.2, y + 2.2)
    place(b, "ufo_lamp", 10.2, -10.2, y + 2.2)
    place(b, "space_food", -10.2, 10.2, y + 2.2)
    for x, z, q in ((-42.0, -30.0, 1), (42.0, 30.0, 3), (-40.0, 28.0, 1), (40.0, -28.0, 3)):
        place(b, "egg_chair", x, z, D0, q)
    for x, z in ((-28.0, 40.0), (28.0, -40.0), (-20.0, -40.0), (20.0, 40.0)):
        place(b, "space_plant", x, z, D0)
    place(b, "luggage_cart", -30.0, 42.0, D0, 1)
    place(b, "suitcase", -26.0, 44.0, D0)
    place(b, "suitcase", -24.0, 41.0, D0, 1)
    place(b, "chrome_bot", 34.0, 40.0, D0, 2)
    place(b, "hover_drone", -16.0, 26.0, D0)
    place(b, "star_globe", 18.0, -26.0, D0)
    place(b, "floor_lamp", -44.0, -22.0, D0)
    place(b, "floor_lamp", 44.0, 22.0, D0)
    place(b, "bin", 45.5, -24.0, D0)
    place(b, "fire_extinguisher", -46.6, 10.0, D0, 1)
    place(b, "potted_plant", -44.0, 8.0, D0)
    place(b, "potted_plant", 44.0, -8.0 + 16.0, D0)


def _balcony(b: ArenaArea) -> None:
    """Upstairs round the atrium: sun sails over benches at the corners,
    coin telescopes pointing up through the glass, portraits of famous
    guests."""
    y = D1
    for x, z in ((-42.0, -42.0), (42.0, -42.0), (-42.0, 42.0), (42.0, 42.0)):
        stamp(b, canopy(9.0, 9.0, 6.2, WHITE, top=ORANGE), x, z, y)
        stamp(b, [B(0.0, 0.0, 0.0, 6.0, 1.4, 2.4, WHITE), B(0.0, 1.4, 0.0, 5.6, 0.4, 2.2, TEAL)], x, z - 2.0, y)
    for x, z in ((-40.0, -20.0), (40.0, 20.0), (-40.0, 24.0), (40.0, -24.0)):
        stamp(b, [C(0.0, 0.0, 0.0, 1.6, 0.3, 1.6, DARK), C(0.0, 0.3, 0.0, 0.5, 3.4, 0.5, CHROME, m="metal"),
                  C(0.0, 3.7, 0.0, 1.4, 2.4, 1.4, GOLD, m="metal"), C(0.0, 6.1, 0.0, 0.8, 0.4, 0.8, DARK)],
              x, z, y)
    for k, z in enumerate((-30.0, -10.0, 10.0, 30.0)):
        stamp(b, [B(0.0, 0.0, 0.0, 6.0, 7.0, 0.2, GOLD), B(0.0, 0.4, 0.15, 5.2, 6.2, 0.1, "#2a3a6a")],
              -MF + PAINT + 0.1, z, y + 5.0, 1)
        stamp(b, [B(0.0, 0.0, 0.0, 6.0, 7.0, 0.2, GOLD), B(0.0, 0.4, 0.15, 5.2, 6.2, 0.1, "#6a2a3a")],
              MF - PAINT - 0.1, z, y + 5.0, 3)
    for x, z in ((-44.0, -6.0 - 8.0), (44.0, 14.0), (-20.0, 44.0), (20.0, -44.0)):
        stamp(b, planter(3.0, 2.4), x, z, y)
    place(b, "space_plant", -44.0, -14.0, y + 2.4)
    place(b, "space_plant", 44.0, 14.0, y + 2.4)
    place(b, "potted_plant", -20.0, 44.0, y + 2.4)
    place(b, "ufo_lamp", 20.0, -44.0, y + 2.4)
    for x, z, q in ((-42.0, -34.0, 0), (42.0, 34.0, 2), (-30.0, 42.0, 2), (30.0, -42.0, 0)):
        place(b, "egg_chair", x, z, y, q)
    place(b, "space_helmet", -38.0, 44.0, y)
    place(b, "cocktail_orb", 36.0, 44.0, y)
    place(b, "chrome_bot", -44.0, 30.0, y, 1)
    place(b, "hover_drone", 44.0, -30.0, y)
    place(b, "telescope", 0.0, 42.0, y, 2)
    place(b, "bin", 0.0, -44.0, y)


# ================================================================ the pool
def _pool(b: ArenaArea) -> None:
    """The zero-g pool: a coping round it, loungers and ringed parasols on
    the tiles, a whirlpool, a lifeguard's chair, the cabana bar under the
    gallery, the high board out over the deep end from upstairs."""
    x0, x1, z0, z1 = POOL
    for a, c, d0, d1 in ((x0 - 1.0, x1 + 1.0, z0 - 1.0, z0), (x0 - 1.0, x1 + 1.0, z1, z1 + 1.0),
                         (x0 - 1.0, x0, z0, z1), (x1, x1 + 1.0, z0, z1)):
        slab(b, rect(a, c, d0, d1), 0.3, 0.3, WHITE)
    for k in range(5):
        z = -104.0 + k * 9.0
        stamp(b, lounger(ORANGE if k % 2 else TEAL), -38.0, z, D0)
        stamp(b, lounger(TEAL if k % 2 else ORANGE), 38.0, z, D0)
    for x, z, colour in ((-43.0, -118.0, ORANGE), (43.0, -118.0, TEAL), (-43.0, -76.0, "#f4d040"),
                         (43.0, -76.0, PINK), (-18.0, -122.0, TEAL), (18.0, -122.0, ORANGE)):
        stamp(b, parasol(colour), x, z, D0)
    # the whirlpool: a round tub you step down into
    wx, wz = 0.0, -121.0
    for a, c, d0, d1 in ((-9.0, 9.0, -126.0, -125.0), (-9.0, 9.0, -117.0, -116.0), (-9.0, -8.0, -125.0, -117.0),
                         (8.0, 9.0, -125.0, -117.0)):
        slab(b, rect(wx + a, wx + c, d0, d1), 1.6, 1.6, WHITE)
    b.box([wx, 1.2, wz], [16.0, 0.1, 8.0], "#7ae0f4", material="glass", alpha=0.55, collide=False)
    # the lifeguard's chair
    stamp(b, [B(-1.2, 0.0, 0.0, 0.4, 6.0, 0.4, WHITE), B(1.2, 0.0, 0.0, 0.4, 6.0, 0.4, WHITE),
              B(-1.2, 0.0, 2.0, 0.4, 6.0, 0.4, WHITE), B(1.2, 0.0, 2.0, 0.4, 6.0, 0.4, WHITE),
              B(0.0, 6.0, 1.0, 3.0, 0.4, 2.8, ORANGE), B(0.0, 6.4, 0.0, 3.0, 2.4, 0.4, ORANGE),
              B(0.0, 2.0, 2.2, 2.4, 0.3, 0.6, WHITE), B(0.0, 4.0, 2.2, 2.4, 0.3, 0.6, WHITE)],
          -36.4, -62.0, D0, 1)
    # the cabana bar under the gallery
    stamp(b, canopy(22.0, 9.0, 6.4, WHITE, top=TEAL), -22.0, -54.0, D0)
    stamp(b, fx.counter(14.0, 2.6, body=TEAL, top=WHITE, doors="#5ad0d8"), -22.0, -56.6, D0)
    stamp(b, canopy(22.0, 9.0, 6.4, WHITE, top=ORANGE), 22.0, -54.0, D0)
    for x in (16.0, 22.0, 28.0):
        stamp(b, round_table(3.0, 3.0), x, -54.0, D0)
    # towel shelves against the north wall
    for x in (-42.0, 42.0):
        stamp(b, fx.shelf_unit(6.0, 3, d=2.4, colour=WHITE, metal=False), x, -127.4, D0, 0)
    # the high board out over the deep end, from the gallery
    slab(b, rect(-1.2, 1.2, -70.0, GALLERY_Z), D1 + 0.4, 0.4, WHITE)
    b.box([0.0, D1 - 0.2, -60.6], [3.0, 0.4, 1.2], CHROME, material="metal")
    # disguises: round the pool, in the cabana
    for x, z in ((-36.0, -112.0), (36.0, -112.0), (-36.0, -70.0), (36.0, -70.0)):
        place(b, "lifebuoy", x + (1.6 if x < 0 else -1.6), z, D0)
    for x, z in ((-44.0, -96.0), (44.0, -82.0), (-26.0, -64.0), (26.0, -116.0)):
        place(b, "wet_floor", x, z, D0)
    place(b, "beach_ball", -40.0, -86.0, D0)
    place(b, "beach_ball", 40.0, -100.0, D0)
    place(b, "rubber_duck", -34.0, -64.0, D0)
    place(b, "rubber_duck", 34.0, -122.0, D0)
    place(b, "rubber_duck", 6.0, -116.0, D0)
    place(b, "cocktail_orb", -18.0, -56.6, D0 + fx.COUNTER_TOP)
    place(b, "cocktail_orb", -24.0, -56.6, D0 + fx.COUNTER_TOP)
    place(b, "cocktail_shaker", -28.0, -56.6, D0 + fx.COUNTER_TOP)
    place(b, "champagne_bucket", 16.0, -50.6, D0)
    place(b, "space_food", 22.0, -54.0, D0 + 3.0)
    place(b, "moon_boots", -44.0, -110.0, D0)
    place(b, "space_helmet", 44.0, -96.0, D0)
    place(b, "oxygen_tank", -46.4, -60.0 - 4.0, D0)
    place(b, "potted_plant", 46.0, -60.0 - 6.0, D0)
    place(b, "bin", -12.0, -56.0, D0)
    # upstairs: the gallery over the pool
    y = D1
    for x in (-38.0, -26.0, 26.0, 38.0):
        stamp(b, lounger(TEAL if x < 0 else ORANGE), x, -54.0, y, 1)
    stamp(b, canopy(10.0, 8.0, 6.2, WHITE, top=TEAL), -14.0, -54.0, y)
    stamp(b, canopy(10.0, 8.0, 6.2, WHITE, top=ORANGE), 14.0, -54.0, y)
    place(b, "beach_ball", -14.0, -54.0, y)
    place(b, "cocktail_orb", 14.0, -52.0, y)
    place(b, "lifebuoy", -6.0, -50.0, y)
    place(b, "wet_floor", 6.0, -50.0, y)
    place(b, "potted_plant", -44.0, -52.0, y)
    place(b, "space_plant", 44.0, -52.0, y)


# ================================================================ the lobby
def _lobby(b: ArenaArea) -> None:
    """Reception: the curved desk under its hood, the key wall, the sunken
    lounge of egg chairs, the departures board, luggage everywhere."""
    y = D0
    # the reception desk: a run of curved segments, a hood over the clerks
    for k, x in enumerate((30.0, 28.0, 27.0, 28.0, 30.0)):
        z = 62.0 + 6.2 * k
        stamp(b, [B(0.0, 0.0, 0.0, 2.6, 3.8, 6.2, WHITE), B(0.0, 3.8, 0.0, 3.2, 0.3, 6.2, ORANGE),
                  B(-1.35, 0.6, 0.0, 0.1, 2.4, 5.6, ORANGE)], x, z, y)
    stamp(b, canopy(15.0, 30.0, 6.4, WHITE, top=ORANGE), 39.5, 74.0, y)
    for k in range(5):
        for j in range(3):
            b.box([MF - PAINT - 0.2, 7.6 + j * 1.8, 64.0 + k * 4.0 + j * 0.0], [0.4, 1.4, 3.2], "#c8a060")
            b.box([MF - PAINT - 0.45, 7.6 + j * 1.8 + 0.2, 64.0 + k * 4.0], [0.1, 0.6, 0.6], GOLD, collide=False)
    stamp(b, [B(0.0, 0.0, 0.0, 3.0, 1.0, 2.0, CHROME, m="metal"), S(0.0, 1.0, 0.0, 1.2, 0.8, 1.2, GOLD, m="metal")],
          30.0, 63.0, 4.1)
    # the sunken lounge
    ly = -1.2
    for x, z, q in ((-38.0, 64.0, 0), (-26.0, 64.0, 0), (-38.0, 80.0, 2), (-26.0, 80.0, 2)):
        place(b, "egg_chair", x, z, ly, q)
    stamp(b, round_table(5.0, 1.6, ORANGE), -32.0, 72.0, ly)
    place(b, "lava_lamp", -40.0, 72.0, ly)
    place(b, "lava_lamp", -24.0, 72.0, ly)
    place(b, "cocktail_orb", -32.0, 72.0, ly + 1.6)
    # the departures board on the north wall, a big globe of the Earth
    stamp(b, screen_frame(26.0, 7.0), 0.0, MO + PAINT + 0.1, 7.0)
    stamp(b, [C(0.0, 0.0, 0.0, 5.0, 2.0, 5.0, CHROME, m="metal"), C(0.0, 2.0, 0.0, 0.6, 2.0, 0.6, CHROME, m="metal"),
              S(0.0, 4.0, 0.0, 6.0, 6.0, 6.0, "#3a7ad8"),
              S(0.6, 5.4, 1.4, 2.6, 2.0, 3.2, "#4aa84a", ghost=True), S(-1.4, 4.6, 1.8, 2.0, 2.4, 2.4, "#6ab84a", ghost=True)],
          0.0, 72.0, y)
    # benches, luggage
    for x in (-16.0, 16.0):
        stamp(b, [B(0.0, 0.0, 0.0, 10.0, 1.4, 2.8, WHITE), B(0.0, 1.4, 0.0, 9.6, 0.4, 2.6, ORANGE)], x, 84.0, y)
    for k, (x, z, q) in enumerate(((-12.0, 60.0, 0), (14.0, 62.0, 1), (-6.0, 88.0, 0), (40.0, 56.0, 1))):
        place(b, "suitcase", x, z, y, q)
    place(b, "luggage_cart", 10.0, 76.0, y)
    place(b, "luggage_cart", -14.0, 78.0, y, 1)
    place(b, "suitcase", 8.0, 79.0, y, 1)
    place(b, "chrome_bot", 22.0, 56.0, y, 3)
    place(b, "hover_drone", -2.0, 60.0, y)
    place(b, "satellite_model", 30.0, 86.0, y + 4.1)
    place(b, "space_food", 28.0, 68.0, y + 4.1)
    place(b, "star_globe", 44.0, 90.6, y)
    place(b, "potted_plant", -46.0, 58.0, y)
    place(b, "space_plant", -46.0, 88.0, y)
    place(b, "space_plant", -46.0, 50.6, y)
    place(b, "floor_lamp", -20.0, 52.0, y)
    place(b, "stanchion", -8.0, 66.0, y)
    place(b, "stanchion", 8.0, 66.0, y)
    place(b, "bin", 18.0, 90.0, y)
    place(b, "water_cooler", -46.4, 76.0 - 10.0, y, 1)


# ================================================================ the dock and the shuttle
def _shuttle(b: ArenaArea) -> None:
    """The shuttle at its berth: the seekers' pen.  A low cabin of seats
    behind a hatch (the pen's door), a cockpit at the nose, wings, fins and
    engines; a gangway down from the hatch."""
    x0, x1, z0, z1 = SHUTTLE
    fl, ce = SHUTTLE_FLOOR, SHUTTLE_CEIL
    roof = ce + 0.6
    slab(b, rect(x0 + 1.2, x1 - 1.2, z0 + 1.2, z1 - 1.2), fl, fl, "#8a8e98")
    wall_with(b, "x", z0 + 0.6, 1.2, x0, x1, D0, ce, WHITE, [(HATCH[0], HATCH[1], fl, ce)],
              [(-18.0, -14.0, 3.4, 6.0), (-12.0, -8.0, 3.4, 6.0), (8.0, 12.0, 3.4, 6.0)], frame=GREY, out=-1,
              glass_colour="#8ab4e8")
    wall_with(b, "x", z1 - 0.6, 1.2, x0, x1, D0, ce, WHITE, (),
              [(-18.0, -14.0, 3.4, 6.0), (-8.0, -4.0, 3.4, 6.0), (2.0, 6.0, 3.4, 6.0)], frame=GREY, out=1,
              glass_colour="#8ab4e8")
    wall_with(b, "z", x0 + 0.6, 1.2, z0 + 1.2, z1 - 1.2, D0, ce, WHITE, (), (), frame=GREY, out=-1)
    wall_with(b, "z", x1 - 0.6, 1.2, z0 + 1.2, z1 - 1.2, D0, ce, WHITE, (), [(104.0, 118.0, 3.0, 6.8)],
              frame=GREY, out=1, glass_colour="#8ab4e8")
    slab(b, SHUTTLE, roof, 0.6, WHITE)
    slab(b, rect(x0 + 1.0, x1 - 2.0, z0 + 3.0, z1 - 3.0), roof + 1.2, 1.2, WHITE)
    slab(b, rect(x0 + 2.0, x1 - 6.0, z0 + 6.0, z1 - 6.0), roof + 2.2, 1.0, "#e8e8ec")
    # the livery: an orange stripe each side, the name
    for z, out in ((z0 - 0.05, -1.0), (z1 + 0.05, 1.0)):
        b.box([(x0 + x1) / 2.0, 2.0, z], [x1 - x0, 0.8, 0.1], ORANGE)
    letters(b, 11.0, 7.0, z0, "STARLIGHT 1", 1.0, WHITE, NAVY, facing="z-")
    # the nose, the fins, the engines, the wings
    b.box([x1 + 2.5, 1.4, (z0 + z1) / 2.0], [5.0, 2.8, 16.0], WHITE)
    b.box([x1 + 6.5, 1.0, (z0 + z1) / 2.0], [3.0, 2.0, 10.0], WHITE)
    b.box([x1 + 8.5, 0.7, (z0 + z1) / 2.0], [1.0, 1.4, 5.0], ORANGE)
    for z in ((z0 + z1) / 2.0 - 5.0, (z0 + z1) / 2.0 + 5.0):
        b.cyl([x0 - 3.0, 4.2, z], [5.0, 6.0, 5.0], GREY, r=[0.0, 0.0, math.pi / 2.0], material="metal")
        b.cyl([x0 - 6.2, 4.2, z], [3.6, 0.4, 3.6], "#ff8a3a", r=[0.0, 0.0, math.pi / 2.0], material="neon",
              collide=False)
    b.box([x0 + 5.0, roof + 4.3, (z0 + z1) / 2.0], [6.0, 4.2, 0.8], WHITE)
    b.box([x0 + 5.0, roof + 5.0, (z0 + z1) / 2.0], [6.2, 1.2, 0.9], ORANGE, collide=False)
    for z, d in ((z0 - 3.0, 6.0), (z1 + 3.0, 6.0)):
        b.box([-16.0, 2.3, z], [16.0, 0.6, d], WHITE)
        b.box([-16.0, 2.65, z], [14.0, 0.1, d - 1.0], ORANGE, collide=False)
        for x in (-20.0, -12.0):
            b.box([x, 1.0, z], [0.8, 2.0, 0.8], DARK, material="metal")
    # the gangway up to the hatch
    slab(b, rect(HATCH[0] - 1.0, HATCH[1] + 1.0, z0 - 4.0, z0 - 2.0), 0.6, 0.6, GREY)
    slab(b, rect(HATCH[0] - 1.0, HATCH[1] + 1.0, z0 - 2.0, z0), fl, fl, GREY)
    pen_door(b, "x", z0 + 0.6, HATCH[0], HATCH[1], fl, ce, 1.2, ORANGE, decal="panels")
    # inside: rows of seats along each side, the cockpit at the nose
    seat = [B(0.0, 0.0, 0.0, 2.4, 1.4, 2.4, ORANGE), B(0.0, 1.4, -1.0, 2.4, 2.4, 0.5, ORANGE),
            B(0.0, 1.4, 0.0, 2.4, 0.3, 2.0, "#f4a860")]
    for x in (-20.0, -16.6, -13.2, -9.8, 7.0, 10.4):
        stamp(b, seat, x, z0 + 2.6, fl, 0)
    for x in (-20.0, -16.6, -13.2, -9.8, -6.4, -3.0, 0.4, 3.8, 7.2):
        stamp(b, seat, x, z1 - 2.6, fl, 2)
    for z in (105.0, 117.0):
        stamp(b, seat, 14.0, z, fl, 1)
    stamp(b, console(8.0), 17.4, 111.0, fl, 3)
    b.box([(x0 + x1) / 2.0, ce - 0.15, (z0 + z1) / 2.0], [36.0, 0.5, 1.2], "#f4f8ff", material="neon",
          collide=False)
    place(b, "space_helmet", -6.0, z0 + 2.6, fl)
    place(b, "oxygen_tank", -21.4, 111.0, fl)


def _dock(b: ArenaArea) -> None:
    """The dock: the shuttle at its berth, hazard stripes, a tow tug, fuel
    tanks, pallets of luggage and supplies, the docking clamps."""
    y = D0
    _shuttle(b)
    for z in (LOBBY_Z + 1.6, IZ - 1.6):
        b.box([0.0, 0.07, z], [2 * MF - 2.0, 0.06, 2.0], "#f2c230", collide=False, decal="hazard")
    for x, z in ((-38.0, 100.0), (-38.0, 112.0), (34.0, 98.0), (40.0, 122.0)):
        place(b, "box_pallet", x, z, y)
    stamp(b, [C(0.0, 0.0, 0.0, 6.0, 12.0, 6.0, "#e8e8ec"), C(0.0, 12.0, 0.0, 5.0, 0.8, 5.0, ORANGE),
              B(0.0, 2.0, 3.1, 2.0, 1.0, 0.4, DARK)], 40.0, 108.0, y)
    stamp(b, [C(0.0, 0.0, 0.0, 6.0, 12.0, 6.0, "#e8e8ec"), C(0.0, 12.0, 0.0, 5.0, 0.8, 5.0, TEAL),
              B(0.0, 2.0, 3.1, 2.0, 1.0, 0.4, DARK)], -42.0, 124.0, y)
    stamp(b, [B(0.0, 0.0, 0.0, 5.0, 2.4, 8.0, "#f2c230"), B(0.0, 2.4, -1.8, 4.6, 2.6, 3.6, "#f2c230"),
              B(0.0, 3.0, -0.0, 4.0, 1.6, 0.2, "#2a3a5a", ghost=True),
              B(-2.6, 0.0, -2.6, 0.6, 1.6, 1.6, DARK), B(2.6, 0.0, -2.6, 0.6, 1.6, 1.6, DARK),
              B(-2.6, 0.0, 2.6, 0.6, 1.6, 1.6, DARK), B(2.6, 0.0, 2.6, 0.6, 1.6, 1.6, DARK)], 30.0, 116.0, y, 1)
    place(b, "oxygen_tank", -44.0, 96.0, y)
    place(b, "oxygen_tank", -46.0, 98.0, y)
    place(b, "fuel_can", 44.0, 96.0, y)
    place(b, "toolbox", 36.0, 126.0, y)
    place(b, "suitcase", -30.0, 96.0, y)
    place(b, "suitcase", -28.0, 98.0, y, 1)
    place(b, "luggage_cart", 24.0, 96.0, y, 1)
    place(b, "traffic_cone", 12.0, 96.0, y)
    place(b, "traffic_cone", -12.0, 96.0, y)
    place(b, "space_helmet", 44.0, 112.0, y)
    place(b, "jetpack", -46.0, 120.0, y)
    place(b, "chrome_bot", 46.0, 126.0, y, 3)


# ================================================================ the west: hydroponics, engines, cargo
def grow_tower(h: float = 7.0) -> List[cat.Part]:
    """A column of planting pods, water running down inside it."""
    parts = [C(0.0, 0.0, 0.0, 2.4, 0.6, 2.4, WHITE), C(0.0, 0.6, 0.0, 1.4, h - 0.6, 1.4, "#d8f0f4", m="glass", a=0.6),
             C(0.0, h, 0.0, 1.8, 0.5, 1.8, WHITE)]
    for k in range(int((h - 1.4) // 1.4)):
        y = 1.2 + k * 1.4
        for j, (dx, dz) in enumerate(((0.9, 0.0), (-0.9, 0.0), (0.0, 0.9), (0.0, -0.9))):
            if (k + j) % 2 == 0:
                parts.append(S(dx, y, dz, 1.0, 0.9, 1.0, "#5ab84a" if k % 3 else "#e84a3a"))
    return parts


def trough(w: float, colour: str = LEAF, fruit: str = "") -> List[cat.Part]:
    """A long white planting trough, a row of greens along it."""
    parts = [B(0.0, 0.0, 0.0, w, 1.8, 2.6, WHITE), B(0.0, 1.8, 0.0, w - 0.4, 0.06, 2.2, "#4a3424")]
    for k in range(int(w // 1.6)):
        x = -w / 2.0 + 0.8 + k * 1.6
        parts.append(S(x, 1.7, 0.0, 1.4, 1.2 + (k % 3) * 0.2, 1.4, colour))
        if fruit and k % 2 == 0:
            parts.append(S(x + 0.3, 2.4, 0.5, 0.5, 0.5, 0.5, fruit))
    return parts


def rack(w: float, d: float = 4.0, colour: str = "#3a6ab0") -> List[cat.Part]:
    """A pallet rack: uprights every eight, shelves at six and twelve (the
    floor bay under the first shelf is room for a body)."""
    parts = []
    n = max(1, int(round(w / 8.0)))
    for k in range(n + 1):
        x = -w / 2.0 + k * w / n
        for sz in (-1, 1):
            parts.append(B(x, 0.0, sz * (d / 2.0 - 0.2), 0.4, 12.4, 0.4, colour, m="metal"))
    for y in (6.2, 12.0):
        parts.append(B(0.0, y, 0.0, w + 0.4, 0.4, d, "#f08a2a", m="metal"))
    return parts


def container(colour: str, open_end: bool = False) -> List[cat.Part]:
    """A shipping container along x, 20 long; one may stand open at +x
    (a room to hide in, under its roof)."""
    parts = [B(0.0, 0.0, -3.8, 20.0, 8.0, 0.4, colour), B(0.0, 0.0, 3.8, 20.0, 8.0, 0.4, colour),
             B(-9.8, 0.0, 0.0, 0.4, 8.0, 7.2, colour), B(0.0, 8.0, 0.0, 20.0, 0.6, 8.0, colour)]
    if not open_end:
        parts.append(B(9.8, 0.0, 0.0, 0.4, 8.0, 7.2, colour))
    for k in range(9):
        parts.append(B(-8.0 + k * 2.0, 0.6, -4.05, 0.3, 6.8, 0.1, "#2a2a30", ghost=True))
        parts.append(B(-8.0 + k * 2.0, 0.6, 4.05, 0.3, 6.8, 0.1, "#2a2a30", ghost=True))
    return parts


def _hydroponics(b: ArenaArea) -> None:
    """The farm that feeds the hotel: troughs in terraces up to the north
    windows, grow towers, three grow-light tunnels over the potting
    benches (somewhere to be under), a koi pond, the seed store."""
    ya, yb = HYDRO_TIERS[0][1], HYDRO_TIERS[1][1]
    for z, fruit in ((-125.0, "#e84a3a"), (-119.0, ""), (-113.0, "#f4c03a")):
        for x in (-124.0, -96.0, -68.0):
            stamp(b, trough(22.0, LEAF if fruit != "" else "#8ad84a", fruit), x, z, ya)
    for x in range(-136, -50, 8):
        for z in (-106.0, -97.0):
            if (x // 8) % 2 == (0 if z < -100 else 1):
                stamp(b, grow_tower(7.0), float(x), z, yb)
    for gx in (-132.0, -112.0, -66.0):
        stamp(b, canopy(12.0, 28.0, 6.2, WHITE, top="#a8e0a8"), gx, -70.0, D0)
        for sx in (-1.0, 1.0):
            stamp(b, trough(24.0, "#6ac85a", "#e8603a" if sx < 0 else ""), gx + sx * 3.8, -70.0, D0, 1)
        for z in (-80.0, -70.0, -60.0):
            b.box([gx, 6.05, z], [1.2, 0.3, 6.0], "#e88aff", material="neon", collide=False)
    # the pond's rim, stepping stones
    x0, x1, z0, z1 = POND
    for a, c, d0, d1 in ((x0 - 1.0, x1 + 1.0, z0 - 1.0, z0), (x0 - 1.0, x1 + 1.0, z1, z1 + 1.0),
                         (x0 - 1.0, x0, z0, z1), (x1, x1 + 1.0, z0, z1)):
        slab(b, rect(a, c, d0, d1), 0.5, 0.5, "#c8c0b0")
    for k, (x, z) in enumerate(((x0 + 3.0, z0 + 3.0), (x0 + 7.0, z0 + 6.0), (x1 - 4.0, z1 - 4.0))):
        b.cyl([x, -0.6, z], [2.4, 2.0, 2.4], "#a8a090")
    # the seed store: shelves along the east wall
    for z, y in ((-120.0, ya), (-102.0, yb)):
        stamp(b, fx.shelf_unit(8.0, 3, d=2.4, colour=WHITE, metal=False), -MO - PAINT - 1.2, z, y, 3)
    stamp(b, fx.table(8.0, 3.6, top="#e8e0d0", legs=GREY), -54.0, -52.0, D0)
    # disguises
    for x, z, y in ((-138.0, -122.0, ya), (-54.0, -116.0, ya), (-110.0, -108.6, yb), (-82.0, -108.6, yb)):
        place(b, "space_plant", x, z, y)
    for x in (-126.0, -90.0, -60.0):
        place(b, "herb_pot", x, -101.5, yb)
    for x, z in ((-136.0, -88.0), (-120.0, -56.0), (-100.0, -88.0), (-78.0, -56.0), (-56.0, -84.0)):
        place(b, "veg_crate", x, z, D0)
    place(b, "watering_can", -132.0, -83.0, D0)
    place(b, "watering_can", -96.0, -62.0, D0)
    place(b, "flower_pot", -112.0, -83.0, D0)
    place(b, "venus_trap", -66.0, -83.0, D0)
    place(b, "venus_trap", -100.0, -54.0, D0)
    place(b, "fern", -144.0 + 3.0, -60.0, D0)
    place(b, "potted_plant", -76.0, -86.0, D0)
    place(b, "space_food", -55.0, -52.0, D0 + 3.0)
    place(b, "herb_pot", -51.6, -52.0, D0 + 3.0)
    place(b, "hover_drone", -86.0, -86.0, D0)
    place(b, "chrome_bot", -120.0, -88.0, D0, 1)
    place(b, "oxygen_tank", -52.0, -96.0 - 4.0, yb)
    place(b, "space_plant", -92.0, -60.0, D0)


def _engine_room(b: ArenaArea) -> None:
    """Engineering: the reactor glowing up out of its pit, a catwalk round
    the pit at six (a bridge to the crawlway's ledge, a stair up from the
    floor), turbines, coolant tanks, pipes along the walls, the control
    desk by the door."""
    # the reactor's column and its plinth
    rx, rz = REACTOR_C
    b.cyl([rx, -4.0 + 1.0, rz], [16.0, 2.0, 16.0], DARK, material="metal")
    b.cyl([rx, (-2.0 + C0) / 2.0, rz], [11.0, C0 + 2.0, 11.0], "#5a6a8a", material="metal")
    b.cyl([rx, C0 - 1.0, rz], [16.0, 2.0, 16.0], DARK, material="metal")
    for y in (2.0, 9.0):
        b.cyl([rx, y, rz], [11.6, 1.2, 11.6], "#4af0ff", material="neon")
    # the catwalk round the pit
    outer, inner = RING
    plate(b, carve(outer, [inner]), CATWALK, 0.6, "#8a8e98")
    slab(b, rect(CRAWL_IN, outer[0], -3.0, 3.0), CATWALK, 0.6, "#8a8e98")
    for x, z in ((-127.4, -25.4), (-76.6, -25.4), (-127.4, 25.4), (-76.6, 25.4), (-102.0, -25.4), (-102.0, 25.4)):
        b.box([x, (CATWALK - 0.6) / 2.0, z], [0.6, CATWALK - 0.6, 0.6], DARK, material="metal")
    x0, x1, z0, z1 = inner
    rail(b, "x", z0 - 0.3, x0 - 0.55, x1 + 0.55, CATWALK, "#f2c230", h=3.2, t=0.5)
    rail(b, "x", z1 + 0.3, x0 - 0.55, x1 + 0.55, CATWALK, "#f2c230", h=3.2, t=0.5)
    rail(b, "z", x0 - 0.3, z0 - 0.05, z1 + 0.05, CATWALK, "#f2c230", h=3.2, t=0.5)
    rail(b, "z", x1 + 0.3, z0 - 0.05, z1 + 0.05, CATWALK, "#f2c230", h=3.2, t=0.5)
    flight(b, "z", 40.0, outer[3], -82.0, -76.0, D0, CATWALK, "#8a8e98", fill=D0, rise=1.65)
    for a, c, d0, d1 in ((x0 - 1.2, x1 + 1.2, z0 - 1.2, z0), (x0 - 1.2, x1 + 1.2, z1, z1 + 1.2),
                         (x0 - 1.2, x0, z0, z1), (x1, x1 + 1.2, z0, z1)):
        b.box([(a + c) / 2.0, 0.07, (d0 + d1) / 2.0], [c - a, 0.06, d1 - d0], "#f2c230", collide=False,
              decal="hazard")
    # turbines on cradles, coolant tanks, the control desk
    for z in (-28.0, 28.0):
        b.box([-64.0, 1.1, z], [9.0, 2.2, 14.0], DARK, material="metal")
        b.cyl([-64.0, 6.4, z], [8.4, 16.0, 8.4], "#c8ccd4", r=[math.pi / 2.0, 0.0, 0.0], material="metal")
        b.cyl([-64.0, 6.4, z], [8.8, 1.0, 8.8], ORANGE, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    for z in (-40.0, 40.0):
        b.cyl([-135.0, 7.0, z], [7.0, 14.0, 7.0], WHITE)
        b.box([-135.0, 7.0, z + (3.4 if z < 0 else -3.4)], [2.0, 8.0, 0.4], "#4af0ff", material="neon")
    stamp(b, console(10.0), -58.0, 0.0, D0, 1)
    for z in (-46.6, 46.6):
        b.cyl([-95.0, 12.4, z], [1.6, 90.0, 1.6], "#c87a3a", r=[0.0, 0.0, math.pi / 2.0], material="metal")
        b.cyl([-95.0, 10.2, z], [1.2, 90.0, 1.2], "#5a8ab8", r=[0.0, 0.0, math.pi / 2.0], material="metal")
        for x in (-130.0, -95.0, -60.0):
            b.box([x, 11.4, z + (-0.2 if z < 0 else 0.2)], [0.6, 4.0, 1.6], DARK, material="metal")
    # disguises: in the pit, on the catwalk, on the floor
    for x, z in ((-90.0, -12.0), (-90.0, 12.0), (-114.0, 12.0)):
        place(b, "oxygen_tank", x, z, -4.0)
    place(b, "toolbox", -110.0, -14.0, -4.0)
    for x, z in ((-124.0, -22.0), (-80.0, 22.0), (-104.0, 22.0), (-100.0, -22.0)):
        place(b, "toolbox" if x < -100 else "fuel_can", x, z, CATWALK)
    for x, z in ((-124.0, 22.0), (-80.0, -22.0), (-110.0, -30.0), (-90.0, 32.0)):
        place(b, "air_tank", x, z, D0)
    place(b, "fire_extinguisher", -52.0, -12.0, D0)
    place(b, "fire_extinguisher", -52.0, 12.0, D0)
    place(b, "chrome_bot", -70.0, -10.0, D0, 1)
    place(b, "hover_drone", -126.0, 0.0, CATWALK)
    place(b, "first_aid", -52.0, -20.0, D0)
    place(b, "step_ladder", -138.0, 10.0, D0, 1)
    place(b, "jetpack", -138.0, -10.0, D0, 1)
    place(b, "traffic_cone", -78.0, -40.0, D0)
    place(b, "space_helmet", -96.0, 36.0, D0)
    place(b, "lunch_box", -86.0, 34.0, D0)


def _cargo(b: ArenaArea) -> None:
    """The hold: rows of pallet racks (their floor bays are under a shelf),
    two shipping containers (one standing open), the mezzanine over the
    south end with its stair, the lost-luggage mountain."""
    for z in (66.0, 80.0):
        stamp(b, rack(32.0), -120.0, z, D0)
        stamp(b, rack(24.0), -84.0, z, D0)
    stamp(b, container("#c8402a"), -120.0, 96.0, D0)
    stamp(b, container("#2a6ab0", open_end=True), -84.0, 96.0, D0)
    flight(b, "z", 96.0, MEZZ[2], -64.0, -58.0, D0, MEZZ_TOP, "#8a8e98", fill=D0, rise=1.75)
    rail(b, "x", MEZZ[2] + 0.3, MEZZ[0] + 0.05, -64.0, MEZZ_TOP, "#f2c230", h=3.2, t=0.5)
    rail(b, "x", MEZZ[2] + 0.3, -58.0, MEZZ[1] - 0.05, MEZZ_TOP, "#f2c230", h=3.2, t=0.5)
    # the lost-luggage mountain on the mezzanine, a desk
    for k, (x, z, w, h, d) in enumerate(((-98.0, 122.0, 10.0, 2.4, 6.0), (-97.0, 121.6, 7.0, 4.6, 4.6),
                                         (-96.0, 122.4, 4.0, 6.4, 3.4))):
        b.box([x, MEZZ_TOP + h / 2.0, z], [w, h, d], ("#8a5a3a", "#2a4a6a", "#6a2a3a")[k])
    stamp(b, fx.table(7.0, 3.6, top="#8a8e98", legs=DARK), -70.0, 122.0, MEZZ_TOP)
    # crates on the racks' shelves (scenery) and in their floor bays (disguises)
    rng = random.Random(4411)
    for z in (66.0, 80.0):
        for x in (-132.0, -124.0, -116.0, -108.0, -92.0, -84.0, -76.0):
            for y, most in ((6.6, 4.0), (12.4, 2.6)):
                if rng.random() < 0.75:
                    w = rng.choice((3.0, 3.6, 4.4))
                    h = min(most, w * 0.8)
                    b.box([x, y + h / 2.0, z], [w, h, 3.0], rng.choice(("#c8a060", "#8a6a44", "#d8d0c0")))
    for x, z, key in ((-132.0, 66.0, "box_pallet"), (-108.0, 80.0, "suitcase"), (-92.0, 66.0, "box_pallet"),
                      (-124.0, 80.0, "oxygen_tank"), (-76.0, 80.0, "space_food"), (-116.0, 66.0, "toolbox"),
                      (-84.0, 66.0, "fuel_can"), (-84.0, 96.0, "suitcase")):
        place(b, key, x, z, D0)
    for x, z, key in ((-136.0, 120.0, "suitcase"), (-130.0, 114.0, "luggage_cart"), (-110.0, 116.0, "box_pallet"),
                      (-86.0, 114.0, "suitcase"), (-60.0, 124.0, "chrome_bot"), (-140.0, 126.0, "satellite_model")):
        place(b, key, x, z, D0)
    for x, z, key in ((-104.0, 116.0, "suitcase"), (-90.0, 126.0, "suitcase"), (-80.0, 116.0, "box_pallet"),
                      (-54.0, 116.0, "space_helmet"), (-112.0, 126.0, "moon_boots")):
        place(b, key, x, z, MEZZ_TOP)
    place(b, "lunch_box", -70.0, 122.0, MEZZ_TOP + 3.0)
    place(b, "coffee_pot", -72.0, 122.0, MEZZ_TOP + 3.0)
    place(b, "traffic_cone", -52.0, 88.0, D0)
    place(b, "step_ladder", -56.0, 86.0, D0, 1)
    place(b, "hover_drone", -70.0, 104.0, D0)


def _crawlway(b: ArenaArea) -> None:
    """The crawlway: pipes along the hull, a strip of light, a few things
    left behind by the engineers (and something that is not an engineer)."""
    x = -IX
    for y, colour in ((1.4, "#c87a3a"), (4.6, "#5a8ab8")):
        b.cyl([x + 0.9, y, 0.0], [1.2, 2 * IZ - 0.2, 1.2], colour, r=[math.pi / 2.0, 0.0, 0.0], material="metal")
    b.box([-145.5, CRAWL_TOP - 0.75, 0.0], [1.0, 0.3, 2 * IZ - 2.0], "#ffe0a0", material="neon", collide=False)
    for z in (-120.0, -40.0, 40.0, 120.0):
        flat(b, CRAWL_AT - P / 2.0 - PAINT, 4.6, z, 6.0, 1.2, "#f2c230",
             sign_decal("MIND YOUR HEAD", "#f2c230", "#1a1a1a", 5.0), "x-", depth=0.12)
    place(b, "toolbox", -145.0, -126.6, D0)
    place(b, "lunch_box", -145.0, 126.8, D0)


# ================================================================ the east: spa, gym, shop, cinema, cabins
def pod_room(b: ArenaArea, area: Tuple[float, float, float, float], y: float, colour: str, sides: str,
             door: Tuple[str, float, float], ceil: float = 6.4) -> None:
    """A little room inside a room (a bathroom, a steam room, a booth): its
    free sides walled (0.4), a doorway in one, a ceiling at ``ceil`` -- low
    enough to hold a hider down."""
    x0, x1, z0, z1 = area
    t = 0.4
    side, a, c = door
    for s in sides:
        if s in "we":
            at = x0 + t / 2.0 if s == "w" else x1 - t / 2.0
            doors = [(a, c, y, y + ceil - 0.4)] if side == s else []
            wall_with(b, "z", at, t, z0, z1, y, y + ceil, colour, doors, (), frame=CHROME, trims=False)
        else:
            at = z0 + t / 2.0 if s == "n" else z1 - t / 2.0
            lo = x0 + (t if "w" in sides else 0.0)
            hi = x1 - (t if "e" in sides else 0.0)
            doors = [(a, c, y, y + ceil - 0.4)] if side == s else []
            wall_with(b, "x", at, t, lo, hi, y, y + ceil, colour, doors, (), frame=CHROME, trims=False)
    slab(b, area, y + ceil + 0.6, 0.6, colour)


def tub(b: ArenaArea, x: float, z: float, w: float, d: float, y: float = D0, h: float = 1.6,
        water: str = "#7ae0f4", rim: str = WHITE) -> None:
    """A raised tub to step down into: a rim round it, water in it."""
    for a, c, d0, d1 in ((-w / 2.0, w / 2.0, -d / 2.0, -d / 2.0 + 1.0), (-w / 2.0, w / 2.0, d / 2.0 - 1.0, d / 2.0),
                         (-w / 2.0, -w / 2.0 + 1.0, -d / 2.0 + 1.0, d / 2.0 - 1.0),
                         (w / 2.0 - 1.0, w / 2.0, -d / 2.0 + 1.0, d / 2.0 - 1.0)):
        slab(b, rect(x + a, x + c, z + d0, z + d1), y + h, h, rim)
    b.box([x, y + h - 0.4, z], [w - 2.0, 0.1, d - 2.0], water, material="glass", alpha=0.55, collide=False)


def _spa(b: ArenaArea) -> None:
    """The Tranquility Spa: two hot tubs, a steam room under a low ceiling,
    a stepped meditation dais, massage tables, float pods, a sand garden."""
    y = D0
    tub(b, 60.0, -116.0, 14.0, 10.0)
    tub(b, 80.0, -116.0, 10.0, 10.0, water="#a8f0e0")
    pod_room(b, rect(88.0, 99.65, -IZ + PAINT, -108.0), y, "#d8c8b0", "ws", ("s", 91.0, 97.0))
    slab(b, rect(96.65, 97.65, -IZ + PAINT, -108.4), y + 1.0, 1.0, "#c8a878")
    slab(b, rect(97.65, 99.65, -IZ + PAINT, -108.4), y + 2.0, 2.0, "#c8a878")
    stamp(b, [C(0.0, 0.0, 0.0, 14.0, 1.2, 14.0, "#f4f0e8"), C(0.0, 1.2, 0.0, 9.0, 1.2, 9.0, "#e8e0f4")],
          74.0, -88.0, y)
    stamp(b, alien_palm(9.0, "#e85aa8", "#e8e0f4"), 74.0, -88.0, y + 2.4)
    for z in (-76.0, -64.0):
        stamp(b, [B(0.0, 0.0, 0.0, 3.0, 3.0, 7.0, "#c8a878"), B(0.0, 3.0, 0.0, 3.2, 0.5, 7.2, WHITE),
                  R(0.0, 3.5, -2.6, 2.2, 0.5, 1.4, "#f4f4f4")], 56.0, z, y)
    for z in (-78.0, -64.0):
        stamp(b, [B(0.0, 0.0, 0.0, 4.0, 1.0, 9.0, WHITE), B(0.0, 1.0, 0.0, 4.0, 2.0, 8.0, "#e8e8f4"),
                  B(0.0, 3.0, 0.0, 3.4, 0.1, 7.0, "#8ad0f0", m="glass", a=0.5)], 92.0, z, y)
    b.box([70.0, 0.07, -62.0], [14.0, 0.06, 10.0], "#e8d8a8", collide=False)
    for x, z in ((66.0, -60.0), (73.0, -64.0), (76.0, -58.0)):
        b.cyl([x, 0.6, z], [2.0, 1.2, 1.6], "#8a8a84")
    stamp(b, canopy(10.0, 9.0, 6.2, WHITE, top="#b8a8e0"), 86.0, -62.0, y)
    for x in (82.0, 90.0):
        stamp(b, lounger("#b8a8e0"), x, -62.0, y)
    for x in (56.0, 70.0):
        stamp(b, fx.shelf_unit(6.0, 3, d=2.4, colour=WHITE, metal=False), x, -IZ + PAINT + 1.2, y, 0)
    place(b, "lava_lamp", 52.0, -104.0, y)
    place(b, "lava_lamp", 96.0, -96.0, y)
    place(b, "space_plant", 52.0, -88.0, y)
    place(b, "potted_plant", 96.0, -72.0, y)
    place(b, "cocktail_orb", 56.0, -76.0, y + 3.5)
    place(b, "wet_floor", 70.0, -104.0, y)
    place(b, "laundry_basket", 64.0, -96.0, y)
    place(b, "pouffe", 82.0, -96.0, y)
    place(b, "pouffe", 66.0, -80.0, y)
    place(b, "egg_chair", 52.0, -54.0, y, 1)
    place(b, "hover_drone", 94.0, -56.0, y)
    place(b, "rubber_duck", 60.0, -116.0, y)
    place(b, "fern", 96.0, -52.0, y)


def _gym(b: ArenaArea) -> None:
    """The gym: a boxing ring (ropes on three sides, steps up the fourth),
    treadmills along the windows, a frame of punch bags (somewhere to be
    under), benches and dumbbells, a climbing wall up the hull."""
    y = D0
    x0, x1, z0, z1 = 116.0, 138.0, -116.0, -94.0
    slab(b, rect(x0, x1, z0, z1), 1.6, 1.6, "#2a4a8a")
    covering(b, rect(x0 + 0.6, x1 - 0.6, z0 + 0.6, z1 - 0.6), 1.6, "#e8e8ec")
    for x, z in ((x0 + 0.4, z0 + 0.4), (x1 - 0.4, z0 + 0.4), (x0 + 0.4, z1 - 0.4), (x1 - 0.4, z1 - 0.4)):
        b.box([x, 1.6 + 2.6, z], [0.8, 5.2, 0.8], RED if x > 127 else "#2a4ab0")
    for k in range(3):
        yy = 1.6 + 1.4 + k * 1.2
        b.box([(x0 + x1) / 2.0, yy, z0 + 0.4], [x1 - x0 - 0.8, 0.3, 0.3], "#f4f4f4")
        b.box([(x0 + x1) / 2.0, yy, z1 - 0.4], [x1 - x0 - 0.8, 0.3, 0.3], "#f4f4f4")
        b.box([x1 - 0.4, yy, (z0 + z1) / 2.0], [0.3, 0.3, z1 - z0 - 0.8], "#f4f4f4")
    slab(b, rect(x0 - 2.0, x0, -108.0, -102.0), 0.8, 0.8, GREY)
    for z in (-122.0, -110.0, -98.0, -86.0):
        stamp(b, [B(0.0, 0.0, 0.0, 6.0, 0.8, 2.6, DARK), B(0.0, 0.8, 0.0, 5.4, 0.1, 2.0, "#2a2a2a"),
                  B(2.6, 0.8, 0.0, 0.4, 4.0, 2.6, GREY), B(2.6, 4.8, 0.0, 1.2, 1.0, 2.6, DARK)], 144.0, z, y, 0)
    stamp(b, canopy(14.0, 8.0, 7.0, DARK, post=GREY), 108.0, -70.0, y)
    for x in (104.0, 108.0, 112.0):
        b.cyl([x, 4.6, -70.0], [1.8, 4.6, 1.8], RED if x != 108.0 else "#2a2a2a")
        b.box([x, 6.95, -70.0], [0.2, 0.1, 0.2], CHROME, collide=False)
    for z in (-120.0, -84.0):
        stamp(b, fx.bench(6.0, wood=RED, iron=DARK), 106.0, z, y, 1)
    stamp(b, fx.shelf_unit(8.0, 2, d=2.4, colour=DARK), 128.0, -IZ + PAINT + 1.2, y, 0)
    rng = random.Random(77)
    for k in range(18):
        zz, yy = -124.0 + k * 3.6, 2.0 + (k * 7 % 9) * 1.4
        b.box([IX - PAINT - 0.15, yy, zz], [0.3, 0.7, 0.9], rng.choice(("#f2c230", RED, LIME, "#4ab0e0")))
    for x, z, key in ((104.0, -110.0, "dumbbells"), (122.0, -88.0, "dumbbells"), (132.0, -126.0, "dumbbells"),
                      (104.0, -96.0, "punch_bag"), (110.0, -126.0, "water_cooler"), (140.0, -66.0, "basketball"),
                      (120.0, -60.0, "basketball"), (126.0, -80.0, "trophy"), (104.0, -60.0, "moon_boots"),
                      (134.0, -60.0, "laundry_basket"), (126.0, -105.0, "space_helmet")):
        place(b, key, x, z, y if not (116 < x < 138 and -116 < z < -94) else 1.6)


def _shop(b: ArenaArea) -> None:
    """The Starlight Gift Shop: the lunar rover on a stepped stand in the
    middle, gondolas of souvenirs, the till, a photo booth (a booth to
    hide in), moon rock under glass."""
    y = D0
    slab(b, rect(62.0, 86.0, -12.0, 12.0), 1.2, 1.2, "#e8e0d0")
    slab(b, rect(66.0, 82.0, -8.0, 8.0), 2.4, 1.2, "#f4f0e8")
    ry = 2.4
    stamp(b, [B(0.0, 1.2, 0.0, 6.0, 0.6, 11.0, "#c8ccd4", m="metal"),
              B(0.0, 1.8, -1.0, 5.0, 1.4, 2.0, "#e8e8ec"), B(0.0, 1.8, 2.0, 5.0, 1.0, 3.0, "#e8e8ec"),
              B(0.0, 3.2, -1.6, 5.0, 1.6, 0.4, "#c8a040"),
              M("disc", -3.3, 0.0, -3.6, 2.4, 2.4, 0.6, "#5a5a60", turn=1), M("disc", 3.3, 0.0, -3.6, 2.4, 2.4, 0.6, "#5a5a60", turn=1),
              M("disc", -3.3, 0.0, 3.6, 2.4, 2.4, 0.6, "#5a5a60", turn=1), M("disc", 3.3, 0.0, 3.6, 2.4, 2.4, 0.6, "#5a5a60", turn=1),
              C(0.0, 1.8, 4.6, 0.3, 3.4, 0.3, CHROME), M("disc", 0.0, 5.2, 4.6, 2.4, 2.4, 0.3, "#e8e8ec")],
          74.0, 0.0, ry)
    for x in (58.0, 90.0):
        for z in (-30.0, 26.0):
            stamp(b, fx.shelf_unit(10.0, 3, d=3.0, colour=ORANGE if x < 70.0 else TEAL, metal=False), x, z, y, 0)
    # a rocket model hung over the rover, a sign over the door
    rx, rz = 74.0, 0.0
    b.cyl([rx, C0 - 1.6, rz], [0.2, 3.2, 0.2], CHROME)
    b.cyl([rx, C0 - 5.2, rz], [1.6, 4.0, 1.6], WHITE)
    b.add("cone", [rx, C0 - 2.4, rz], [1.6, 1.6, 1.6], RED)
    for k in range(3):
        a = k * math.tau / 3.0
        b.box([rx + math.cos(a) * 1.0, C0 - 6.6, rz + math.sin(a) * 1.0], [0.8 + abs(math.cos(a)) * 0.6, 1.4,
              0.8 + abs(math.sin(a)) * 0.6], RED)
    b.add("cone", [rx, C0 - 7.8, rz], [1.2, 1.2, 1.2], "#ffa82a", material="neon", r=[math.pi, 0.0, 0.0])
    wall_sign(b, 74.0, 12.4, -MF + PAINT + 0.35, 20.0, 2.2, sign_decal("STARLIGHT GIFTS", ORANGE, WHITE, 9.0),
              "z+", ORANGE)
    stamp(b, fx.till_counter(8.0, 3.0), 58.0, 16.0, y, 1)
    pod_room(b, rect(88.0, 99.65, 36.0, MF - PAINT), y, ORANGE, "wn", ("w", 38.0, 44.0))
    stamp(b, [B(0.0, 0.0, 0.0, 6.0, 2.2, 3.0, WHITE), C(0.0, 2.2, 0.0, 4.0, 0.3, 2.0, "#cfe8ff", m="glass",
                                                        a=0.4, ghost=True)], 94.0, 8.0, y, 1)
    stamp(b, fx.display_case(5.0, 3.0, 3.0), 54.0, -16.0, y, 1)
    # souvenirs: on the shelves (scenery) and on the floor and stand (disguises)
    for x in (58.0, 90.0):
        for z in (-30.0, 26.0):
            for k, top in enumerate((3.7, 7.1)):
                for j in range(4):
                    colour = (ORANGE, TEAL, RED, "#f4d040")[(j + k) % 4]
                    b.box([x - 3.6 + j * 2.4, top + 0.6, z], [1.6, 1.2, 1.6], colour)
    for x, z, key, yy in ((64.0, -10.0, "space_helmet", 1.2), (84.0, 10.0, "ray_gun", 1.2),
                          (64.0, 10.0, "star_globe", 1.2), (84.0, -10.0, "toy_rocket", 1.2),
                          (68.0, -6.0, "satellite_model", 2.4), (80.0, 6.0, "moon_boots", 2.4)):
        place(b, key, x, z, yy)
    for x, z, key in ((52.0, -40.0, "jetpack"), (66.0, -40.0, "flight_suit"), (96.0, -20.0, "chrome_bot"),
                      (70.0, 40.0, "suitcase"), (52.0, 30.0, "toy_robot"), (96.0, 20.0, "ufo_lamp"),
                      (80.0, -40.0, "meteorite"), (52.0, 10.0, "gift_box"), (74.0, -26.0, "gift_box"),
                      (74.0, 24.0, "space_food"), (60.0, 40.0, "toy_rocket"), (84.0, 32.0, "ray_gun")):
        place(b, key, x, z, y, 3 if x > 90 else 0)
    place(b, "cash_register", 58.0, 14.6, y + 3.0)
    for x, z, key in ((52.0, -24.0, "teddy_bear"), (60.0, -40.0, "lunch_box"), (92.0, -40.0, "cereal_box"),
                      (96.0, -8.0, "rubber_duck"), (84.0, 40.0, "soda_bottle"), (52.0, 44.0, "beach_ball")):
        place(b, key, x, z, y)
    place(b, "meteorite", 54.0, -16.0, y + 3.06)


def _cinema(b: ArenaArea) -> None:
    """The Starlight Picture House: rows rising to the projection booth,
    the stage and the screen on the hull, the aisle along the north wall."""
    for x0, x1, yy in CINEMA_ROWS[:-1]:
        stamp(b, [B(0.0, 0.0, 0.0, 2.4, 1.4, 80.0, "#a81a2a"), B(-1.0, 1.4, 0.0, 0.5, 2.4, 80.0, "#a81a2a")]
              + [B(0.0, 1.4, -40.0 + k * 8.0, 2.4, 0.8, 0.4, "#6a1a20") for k in range(1, 10)],
              x0 + 1.4, 6.0, yy)
    x0 = CINEMA_ROWS[-1][0]
    pod_room(b, rect(x0, 108.0, -12.0, 12.0), 4.8, "#4a1a24", "ens", ("n", 101.0, 107.0))
    stamp(b, [B(0.0, 0.0, 0.0, 2.0, 3.0, 2.0, DARK), C(1.4, 2.0, 0.0, 1.2, 1.2, 1.2, CHROME),
              S(2.2, 2.0, 0.0, 0.8, 0.8, 0.8, "#fff4c0", m="neon")], 104.5, 0.0, 4.8)
    slab(b, rect(138.0, IX - PAINT, -36.0, 36.0), 1.2, 1.2, "#5a1a24")
    stamp(b, screen_frame(60.0, 10.0), IX - PAINT - 0.1, 0.0, 3.0, 3)
    for z in (-37.5, 37.5):
        b.box([IX - PAINT - 1.5, 7.6, z], [3.0, 15.2, 3.0], "#8a1a2a")
    for x in (110.0, 124.0, 138.0):
        b.box([x, 0.07, CINEMA_AISLE - 4.0], [6.0, 0.06, 0.6], "#ffe08a", material="neon", collide=False)
    place(b, "soda_bottle", 110.0, -45.4, D0)
    place(b, "space_food", 114.0, -45.4, D0)
    place(b, "stanchion", 118.0, -44.6, D0)
    place(b, "stanchion", 122.0, -44.6, D0)
    place(b, "bin", 146.0, -44.0, D0)
    place(b, "lava_lamp", 130.0, -42.0, D0)
    place(b, "chrome_bot", 132.0, 40.0, D0, 3)
    place(b, "ufo_lamp", 142.0, -30.0, 1.2)
    place(b, "cocktail_orb", CINEMA_ROWS[1][0] + 4.6, 20.0, CINEMA_ROWS[1][2])
    place(b, "soda_bottle", CINEMA_ROWS[0][0] + 4.6, -20.0, CINEMA_ROWS[0][2])
    place(b, "space_helmet", CINEMA_ROWS[2][0] + 4.6, 30.0, CINEMA_ROWS[2][2])
    place(b, "ray_gun", CINEMA_ROWS[1][0] + 4.6, -30.0, CINEMA_ROWS[1][2])


def _cabins(b: ArenaArea) -> None:
    """The corridor and three cabins: the Honeymoon (a round bed under a
    canopy, a bubble bath), the Family (bunks, a space fort with a slide),
    the Astronaut's (a capsule bed, a suit closet, a telescope) -- each with
    a bathroom pod."""
    y = D0
    # the corridor: lamps, a trolley, an ice machine, the doors' numbers
    for x, n in ((64.0, "101"), (98.0, "102"), (130.0, "103")):
        flat(b, x, 11.6, CAB_Z - P / 2.0 - PAINT, 3.0, 1.2, GOLD, sign_decal(n, GOLD, NAVY, 2.5), "z-",
             depth=0.12)
    stamp(b, [B(0.0, 0.0, 0.0, 4.0, 6.0, 2.8, CHROME, m="metal"), B(0.0, 3.0, 1.45, 2.0, 1.2, 0.1, "#8ad0f0",
                                                                     m="neon", ghost=True)], 90.0, MO + PAINT + 1.4, y)
    place(b, "trolley", 58.0, 56.0, y, 1)
    place(b, "luggage_cart", 84.0, 56.0, y, 1)
    place(b, "potted_plant", 146.0, 56.0, y)
    place(b, "space_plant", 52.0, 51.0, y)
    # the Honeymoon cabin
    c1 = (MO, CABIN_X[0] - 0.3)
    stamp(b, round_bed(PINK, 11.0), 66.0, 104.0, y)
    stamp(b, canopy(14.0, 14.0, 6.4, PINK, post=GOLD, top="#f8d8e4"), 66.0, 104.0, y)
    tub(b, 54.0, 122.0, 9.0, 9.0, water="#f8c8e0", rim=WHITE)
    pod_room(b, rect(70.0, c1[1] - PAINT, CAB_Z + P / 2.0 + PAINT, 72.0), y, "#f4d0dc", "ws", ("w", 64.0, 70.0))
    stamp(b, [B(0.0, 0.0, 0.0, 6.0, 2.8, 2.4, WHITE), B(0.0, 2.8, -0.8, 5.0, 5.0, 0.3, "#cfe8ff", m="glass",
                                                        a=0.5)], MO + PAINT + 1.25, 70.0, y, 1)
    stamp(b, fx.sofa(PINK, 8.0, 3.4), 74.0, 122.0, y, 2)
    place(b, "champagne_bucket", 60.0, 112.0, y)
    place(b, "rose_vase", 72.0, 96.0, y)
    place(b, "rose_vase", MO + PAINT + 1.6, 72.0, y + 2.8)
    place(b, "teddy_bear", 63.0, 106.0, y + 1.8)
    place(b, "cocktail_orb", 70.0, 112.0, y)
    place(b, "lava_lamp", 52.0, 96.0, y)
    place(b, "suitcase", 78.0, 84.0, y, 1)
    place(b, "hatbox", 52.0, 84.0, y)
    # the Family cabin
    x0, x1 = CABIN_X[0] + 0.3, CABIN_X[1] - 0.3
    for z in (110.0, 120.0):
        stamp(b, [B(0.0, 0.0, 0.0, 9.0, 1.2, 5.0, "#4a8ad8"), B(0.0, 1.2, 0.0, 8.6, 0.8, 4.6, "#f4f4f4"),
                  B(0.0, 6.4, 0.0, 9.0, 0.6, 5.0, "#4a8ad8"), B(0.0, 7.0, 0.0, 8.6, 0.8, 4.6, "#f4f4f4"),
                  B(-4.3, 0.0, -2.3, 0.4, 9.0, 0.4, "#f2c230"), B(4.3, 0.0, -2.3, 0.4, 9.0, 0.4, "#f2c230"),
                  B(-4.3, 0.0, 2.3, 0.4, 9.0, 0.4, "#f2c230"), B(4.3, 0.0, 2.3, 0.4, 9.0, 0.4, "#f2c230")],
              x1 - 5.0, z, y)
    stamp(b, canopy(10.0, 10.0, 6.4, "#f2c230", post=RED, top=RED), 92.0, 96.0, y)
    stamp(b, fx.table(6.0, 4.0, top=WHITE, legs=CHROME), x0 + 6.0, 74.0, y)
    pod_room(b, rect(x1 - 12.0, x1 - PAINT, CAB_Z + P / 2.0 + PAINT, 72.0), y, "#d8ecf8", "ws", ("w", 64.0, 70.0))
    for x, z, key in ((88.0, 96.0, "toy_rocket"), (95.0, 94.0, "beach_ball"), (94.0, 100.0, "toy_robot"),
                      (86.0, 84.0, "spinning_top"), (100.0, 82.0, "ray_gun"), (86.0, 122.0, "teddy_bear"),
                      (90.0, 110.0, "board_games"), (96.0, 126.0, "space_helmet"), (88.0, 74.0, "space_food")):
        place(b, key, x, z, y)
    place(b, "television", 100.0, 62.6 + 1.2, y, 0)
    # the Astronaut's cabin
    x0, x1 = CABIN_X[1] + 0.3, IX
    stamp(b, sleep_pod("#2a4a8a"), 140.0, 112.0, y, 3)
    stamp(b, [B(0.0, 0.0, 0.0, 8.0, 9.0, 3.0, "#8a9ab8"), B(0.0, 0.4, 1.55, 7.2, 8.2, 0.1, "#2a3a5a")],
          x0 + 6.0, IZ - PAINT - 1.6, y, 2)
    stamp(b, fx.table(7.0, 3.6, top=WHITE, legs=CHROME), 128.0, 76.0, y)
    pod_room(b, rect(x1 - 12.0, x1 - PAINT, CAB_Z + P / 2.0 + PAINT, 72.0), y, "#d8e0ec", "ws", ("w", 64.0, 70.0))
    for x, z, key in ((122.0, 112.0, "flight_suit"), (138.0, 124.0, "telescope"), (126.0, 76.0, "star_globe"),
                      (130.0, 96.0, "jetpack"), (144.0, 90.0, "moon_boots"), (120.0, 96.0, "satellite_model"),
                      (134.0, 82.0, "oxygen_tank"), (132.0, 70.0, "space_helmet")):
        place(b, key, x, z, y if key != "star_globe" else y + 3.0)


# ================================================================ upstairs
def booth(colour: str, table: str = WHITE) -> List[cat.Part]:
    """A U of banquette round a table, a hood over it all at six (drawn
    facing +z: the open side)."""
    return ([B(0.0, 0.0, -3.4, 8.0, 1.4, 2.0, colour), R(0.0, 1.4, -4.0, 8.0, 3.0, 0.8, colour),
             B(-3.4, 0.0, 0.0, 1.2, 1.4, 5.0, colour), B(3.4, 0.0, 0.0, 1.2, 1.4, 5.0, colour)]
            + round_table(3.6, 2.8, table)
            + [B(0.0, 6.2, -0.9, 9.0, 0.6, 7.4, colour), B(0.0, 1.4, -4.55, 9.0, 4.8, 0.3, colour),
               B(0.0, 6.15, -1.0, 3.0, 0.05, 1.0, "#fff2c0", m="neon", ghost=True)])


def cabinet(screen: str, body: str) -> List[cat.Part]:
    """An arcade cabinet (its screen faces +z)."""
    return [B(0.0, 0.0, 0.0, 2.8, 6.0, 2.6, body), B(0.0, 2.6, 1.0, 2.6, 0.8, 1.2, "#2a2a30"),
            B(0.0, 3.6, 1.0, 2.2, 1.8, 0.4, screen, m="neon"), B(0.0, 5.6, 1.2, 2.8, 0.8, 0.4, "#f4d040", m="neon")]


def _crew(b: ArenaArea) -> None:
    """The crew's quarters: rows of sleep pods (a body stands in one under
    its roof), lockers, a laundry; the mess next door: long tables, the
    galley under its hood, a games corner; windows down onto the pool."""
    y = D1
    xs = (-144.0, -134.0, -124.0, -114.0, -104.6)
    for x in xs:
        stamp(b, sleep_pod(("#2a4a8a", ORANGE, TEAL, PURPLE, RED)[int(abs(x)) % 5]), x, -IZ + PAINT + 4.0, y, 0)
        stamp(b, sleep_pod(("#2a4a8a", ORANGE, TEAL, PURPLE, RED)[int(abs(x) + 2) % 5]), x, -100.0 - 4.0, y, 2)
        stamp(b, sleep_pod(("#2a4a8a", ORANGE, TEAL, PURPLE, RED)[int(abs(x) + 4) % 5]), x, -100.0 + 4.0, y, 0)
    for z in (-80.0, -72.0, -64.0):
        stamp(b, fx.wardrobe("#8a9aa8", 6.0, 9.0, 2.4), -100.3 - PAINT - 1.2, z, y, 3)
    stamp(b, [B(0.0, 0.0, 0.0, 4.0, 4.0, 3.4, WHITE), C(0.0, 1.0, 1.75, 2.4, 2.4, 0.1, "#2a3a5a", m="glass", a=0.6)],
          -144.0, -60.0, y, 1)
    for x, z, key in ((-140.0, -86.0, "laundry_basket"), (-128.0, -60.0, "space_helmet"), (-118.0, -74.0, "moon_boots"),
                      (-110.0, -88.0, "lunch_box"), (-130.0, -86.0, "radio"), (-114.0, -56.0, "flight_suit"),
                      (-140.0, -72.0, "book_stack"), (-124.0, -112.0, "teddy_bear"), (-108.0, -112.0, "lava_lamp")):
        place(b, key, x, z, y)
    # the mess
    for z in (-112.0, -96.0, -80.0):
        stamp(b, fx.table(20.0, 4.4, top=WHITE, legs=CHROME), -74.0, z, y)
        for sz in (-1.0, 1.0):
            stamp(b, fx.bench(18.0, wood=ORANGE, iron=CHROME), -74.0, z + sz * 3.6, y, 0 if sz < 0 else 2)
    stamp(b, fx.counter(30.0, 3.6, body=WHITE, top=CHROME, doors=TEAL), -74.0, -IZ + PAINT + 1.8, y)
    stamp(b, canopy(32.0, 7.0, 6.4, CHROME, post=CHROME), -74.0, -IZ + PAINT + 3.6, y)
    stamp(b, fx.table(8.0, 4.6, top="#2a8a4a", legs=WHITE), -62.0, -64.0, y)
    b.box([-62.0, y + 3.15, -64.0], [0.1, 0.6, 4.6], WHITE)
    stamp(b, fx.sofa(TEAL, 10.0, 3.6), -88.0, -54.0, y, 2)
    for x, z, key in ((-66.0, -112.0, "space_food"), (-82.0, -96.0, "coffee_pot"), (-70.0, -80.0, "soda_bottle"),
                      (-80.0, -112.0, "cereal_box"), (-66.0, -96.0, "cocktail_orb"), (-82.0, -80.0, "toaster")):
        place(b, key, x, z, y + 3.0)
    for x, z, key in ((-96.0, -66.0, "water_cooler"), (-52.0, -120.0, "bin"), (-52.0, -80.0, "chrome_bot"),
                      (-80.0, -62.0, "pizza_boxes"), (-70.0, -58.0, "lunch_box")):
        place(b, key, x, z, y)
    for x, key in ((-82.0, "space_food"), (-66.0, "coffee_pot")):
        place(b, key, x, -IZ + PAINT + 1.8, y + fx.COUNTER_TOP)


def _bridge(b: ArenaArea) -> None:
    """The bridge: the helm in the well before the great viewscreen (the
    Earth fills it), the captain's chair on its dais, the holo-globe,
    consoles round the walls on their platforms under monitor gantries."""
    for z in (-10.0, 10.0):
        stamp(b, console(10.0), -140.0, z, D1, 3)
        stamp(b, tulip_chair("#2a4a8a"), -135.0, z, D1)
    stamp(b, [C(0.0, 0.0, 0.0, 10.0, 1.6, 10.0, "#2a3460"), C(0.0, 1.6, 0.0, 3.0, 1.2, 3.0, CHROME, m="metal"),
              B(0.0, 2.8, 0.0, 3.6, 1.0, 3.6, RED), B(0.0, 3.8, -1.6, 3.6, 3.6, 0.6, RED),
              B(-1.9, 3.8, 0.0, 0.4, 1.0, 3.2, CHROME), B(1.9, 3.8, 0.0, 0.4, 1.0, 3.2, CHROME)],
          -112.0, 0.0, BRIDGE_MID, 3)
    stamp(b, [C(0.0, 0.0, 0.0, 4.0, 3.0, 4.0, "#2a3460"), C(0.0, 3.0, 0.0, 3.0, 0.3, 3.0, "#4af0ff", m="neon")],
          -88.0, 0.0, BRIDGE_MID)
    for x in (-118.0, -106.0):
        stamp(b, console(8.0), x, -MF + PAINT + 1.2, BRIDGE_HIGH, 0)
    for x in (-118.0, -104.0, -90.0, -76.0):
        stamp(b, console(8.0), x, MF - PAINT - 1.2, BRIDGE_HIGH, 2)
    stamp(b, canopy(24.0, 8.0, 6.2, NAVY, post=CHROME), -112.0, -MF + PAINT + 4.0, BRIDGE_HIGH)
    stamp(b, canopy(30.0, 8.0, 6.2, NAVY, post=CHROME), -98.0, MF - PAINT - 4.0, BRIDGE_HIGH)
    for x, z, key, yy in ((-130.0, -20.0, "space_helmet", D1), (-130.0, 20.0, "star_globe", D1),
                          (-100.0, -30.0, "coffee_pot", BRIDGE_MID), (-70.0, 30.0, "satellite_model", BRIDGE_MID),
                          (-60.0, -20.0, "hover_drone", BRIDGE_MID), (-120.0, 42.0, "flight_suit", BRIDGE_HIGH),
                          (-112.0, -42.0, "chrome_bot", BRIDGE_HIGH), (-70.0, 10.0, "globe", BRIDGE_MID),
                          (-96.0, 16.0, "telescope", BRIDGE_MID), (-144.0, 30.0, "fire_extinguisher", D1)):
        place(b, key, x, z, yy)


def _library(b: ArenaArea) -> None:
    """The Star Library: shelves of books, a telescope on its stepped dais
    pointing out at the stars, reading nooks under hoods along the windows,
    reading tables, a great globe of Mars."""
    y = D1
    for k, (d, top) in enumerate(((18.0, 17.2), (13.0, 18.4), (8.0, 19.6))):
        b.cyl([-96.0, (y + top) / 2.0, 100.0], [d, top - y, d], ("#5a3a2a", "#6a4a34", "#7a5a3e")[k])
    stamp(b, [C(0.0, 0.0, 0.0, 2.0, 3.0, 2.0, "#2a2a30"), B(0.0, 3.0, 0.0, 1.2, 1.2, 1.2, GOLD, m="metal")],
          -96.0, 100.0, 19.6)
    b.cyl([-96.0, 19.6 + 5.2, 103.4], [2.0, 8.0, 2.0], "#c8a048", r=[math.pi / 2.0, 0.0, 0.0], material="metal")
    b.cyl([-96.0, 19.6 + 5.2, 107.5], [2.6, 0.4, 2.6], "#2a2a30", r=[math.pi / 2.0, 0.0, 0.0])
    for x in (-144.0, -134.0):
        stamp(b, fx.bookcase(10.0, 9.0, 2.0, colour="#4a2a1a", seed=int(abs(x))), x, MO + PAINT + 1.0, y, 0)
    for x in (-140.0, -128.0, -116.0, -74.0, -62.0):
        stamp(b, fx.bookcase(10.0, 9.0, 2.0, colour="#4a2a1a", seed=int(abs(x)) + 2), x, IZ - PAINT - 1.0, y, 2)
    for z in (76.0, 92.0):
        stamp(b, fx.bookcase(14.0, 7.0, 2.0, colour="#4a2a1a", seed=int(z)), -72.0, z + 0.05, y, 0)
        stamp(b, fx.bookcase(14.0, 7.0, 2.0, colour="#4a2a1a", seed=int(z) + 3), -72.0, z - 2.05, y, 2)
    for z in (66.0, 90.0, 114.0):
        stamp(b, canopy(8.0, 9.0, 6.2, "#1e4a4a", post=GOLD, top=GOLD), -144.0, z, y)
    stamp(b, fx.table(10.0, 5.0, top="#6a4a2a", legs="#3a2a1a"), -120.0, 92.0, y)
    stamp(b, fx.table(10.0, 5.0, top="#6a4a2a", legs="#3a2a1a"), -120.0, 108.0, y)
    stamp(b, [C(0.0, 0.0, 0.0, 3.0, 2.0, 3.0, GOLD, m="metal"), C(0.0, 2.0, 0.0, 0.6, 2.0, 0.6, GOLD, m="metal"),
              S(0.0, 4.0, 0.0, 7.0, 7.0, 7.0, "#c8603a"), S(1.0, 6.0, 2.6, 2.4, 1.6, 2.2, "#e8e0d0", ghost=True)],
          -60.0, 112.0, y)
    for x, z, key in ((-144.0, 66.0, "egg_chair"), (-144.0, 90.0, "egg_chair"), (-144.0, 114.0, "egg_chair"),
                      (-122.0, 92.0, "book_stack"), (-118.0, 108.0, "star_globe"), (-116.0, 92.0, "inkwell")):
        place(b, key, x, z, y if key == "egg_chair" else y + 3.0, 3 if key == "egg_chair" else 0)
    for x, z, key in ((-108.0, 70.0, "globe"), (-84.0, 112.0, "telescope"), (-130.0, 100.0, "lava_lamp"),
                      (-56.0, 70.0, "potted_plant"), (-100.0, 124.0, "book_stack"), (-136.0, 80.0, "ufo_lamp"),
                      (-82.0, 84.0, "meteorite"), (-52.0, 96.0, "satellite_model"), (-110.0, 84.0, "book_stack")):
        place(b, key, x, z, y)


def _arcade(b: ArenaArea) -> None:
    """The Rocket Arcade: cabinets in rows, pinball tables, air hockey, the
    claw machine, the Moon Lander ride (a capsule to sit in), the prize
    counter, the high-score stage."""
    y = D1
    screens = ("#4af0ff", "#ff5aa8", "#a8ff4a", "#ffd23a")
    bodies = (PURPLE, "#2a2a6a", RED, "#1a6a8a")
    for k, x in enumerate((54.0, 58.0, 62.0, 66.0, 70.0, 74.0)):
        stamp(b, cabinet(screens[k % 4], bodies[k % 4]), x, -IZ + PAINT + 1.3, y, 0)
    for k, x in enumerate((60.0, 64.0, 68.0, 72.0, 76.0)):
        stamp(b, cabinet(screens[(k + 1) % 4], bodies[(k + 2) % 4]), x, -100.0, y, 2)
        stamp(b, cabinet(screens[(k + 3) % 4], bodies[(k + 1) % 4]), x, -97.4, y, 0)
    for z in (-120.0, -112.0, -104.0):
        stamp(b, [B(0.0, 0.0, 0.0, 3.6, 3.0, 6.4, "#2a2a6a"), B(0.0, 3.0, 0.0, 3.4, 0.3, 6.0, "#4af0ff", m="glass",
                                                                a=0.5),
                  B(0.0, 3.0, -2.8, 3.6, 3.2, 0.8, "#2a2a6a"), B(0.0, 4.4, -2.4, 3.0, 1.6, 0.1, "#ff5aa8", m="neon")],
              94.0, z, y, 0)
    stamp(b, [B(0.0, 0.0, 0.0, 5.0, 3.0, 9.0, WHITE), B(0.0, 3.0, 0.0, 4.6, 0.1, 8.6, "#4ab0e0")], 66.0, -78.0, y)
    stamp(b, [B(0.0, 0.0, 0.0, 4.0, 3.0, 4.0, RED), B(0.0, 3.0, 0.0, 4.0, 4.0, 4.0, "#cfe8ff", m="glass", a=0.4),
              B(0.0, 7.0, 0.0, 4.0, 0.8, 4.0, RED), B(0.0, 3.0, 0.0, 3.6, 0.6, 3.6, "#f4d040")], 54.0, -62.0, y)
    pod_room(b, rect(84.0, 99.65, -84.0, -70.0), y, "#e8e8f0", "wn", ("w", -80.0, -74.0))
    stamp(b, fx.counter(14.0, 3.0, body=PURPLE, top="#f4d040", doors="#ff5aa8"), MO + PAINT + 1.5, -72.0, y, 1)
    slab(b, rect(84.0, 99.65, -64.0, -51.0), y + 1.6, 1.6, "#4a2a8a")
    stamp(b, screen_frame(12.0, 5.0), 99.65 - 0.1, -57.5, y + 7.0, 3)
    for x, z, key in ((52.0, -110.0, "ball_pit_ball"), (78.0, -110.0, "toy_robot"), (88.0, -90.0, "ray_gun"),
                      (56.0, -86.0, "jack_in_box"), (74.0, -66.0, "teddy_bear"), (60.0, -70.0, "spinning_top"),
                      (88.0, -60.0, "toy_rocket"), (52.0, -96.0, "hover_drone"), (90.0, -114.0, "soda_bottle")):
        place(b, key, x, z, y if not (84 < x < 100 and -64 < z < -51) else y + 1.6)
    place(b, "plush_dino", MO + PAINT + 1.5, -76.0, y + fx.COUNTER_TOP)
    place(b, "toy_car", MO + PAINT + 1.5, -68.0, y + fx.COUNTER_TOP)


def _kids(b: ArenaArea) -> None:
    """The Moonbase Kids' Club: a bouncy moon-castle, a ball pit, a crawl
    tunnel (cover), toy shelves, little tables."""
    y = D1
    x0, x1, z0, z1 = 114.0, 142.0, -124.0, -100.0
    slab(b, rect(x0, x1, z0, z1), y + 1.6, 1.6, "#f4f0e8")
    for x, z in ((x0 + 2.0, z0 + 2.0), (x1 - 2.0, z0 + 2.0), (x0 + 2.0, z1 - 2.0), (x1 - 2.0, z1 - 2.0)):
        b.cyl([x, y + 1.6 + 3.0, z], [4.0, 6.0, 4.0], ("#f07aa8", "#4ab0e0", "#f4d040", "#a8e04a")[int(x + z) % 4])
        b.sphere([x, y + 1.6 + 6.6, z], [4.0, 2.0, 4.0], WHITE)
    for a, c, d0, d1 in ((x0 + 4.0, x1 - 4.0, z0, z0 + 1.0), (x1 - 1.0, x1, z0 + 4.0, z1 - 4.0)):
        slab(b, rect(a, c, d0, d1), y + 1.6 + 2.0, 2.0, "#f07aa8")
    x0, x1, z0, z1 = 104.0, 118.0, -94.0, -78.0
    for a, c, d0, d1 in ((x0, x1, z0, z0 + 0.8), (x0, x1, z1 - 0.8, z1), (x0, x0 + 0.8, z0 + 0.8, z1 - 0.8),
                         (x1 - 0.8, x1, z0 + 0.8, z1 - 0.8)):
        slab(b, rect(a, c, d0, d1), y + 1.8, 1.8, "#4ab0e0")
    rng = random.Random(5)
    keep = ((108.0, -90.0), (112.0, -84.0), (114.0, -90.0))
    for k in range(40):
        bx, bz = rng.uniform(x0 + 1.4, x1 - 1.4), rng.uniform(z0 + 1.4, z1 - 1.4)
        if any(math.hypot(bx - kx, bz - kz) < 2.2 for kx, kz in keep):
            continue
        b.sphere([bx, y + 0.4, bz], [0.8, 0.8, 0.8], rng.choice(("#f07aa8", "#4ab0e0", "#f4d040", "#a8e04a")))
    for zz in (-76.4, -69.6):
        b.box([132.0, y + 3.1, zz], [20.0, 6.2, 0.8], "#a8e04a")
    b.box([132.0, y + 6.5, -73.0], [20.0, 0.6, 7.6], "#a8e04a")
    for k in range(4):
        b.box([123.6 + k * 5.6, y + 3.1, -76.85], [2.0, 2.0, 0.1], "#f4d040", collide=False)
    for x, z in ((106.0, -66.0), (106.0, -112.0)):
        stamp(b, fx.table(5.0, 5.0, top="#f4d040", legs=RED, h=2.2), x, z, y)
    stamp(b, fx.shelf_unit(10.0, 2, d=2.4, colour="#4ab0e0", metal=False), 140.0, -66.0, y, 2)
    for x, z, key in ((108.0, -90.0, "ball_pit_ball"), (112.0, -84.0, "ball_pit_ball"), (114.0, -90.0, "ball_pit_ball"),
                      (126.0, -112.0, "beach_ball"), (120.0, -106.0, "teddy_bear"), (136.0, -118.0, "toy_block"),
                      (132.0, -73.0, "toy_car"), (140.0, -84.0, "plush_dino"), (104.0, -100.0, "xylophone"),
                      (106.0, -66.0, "toy_drum"), (122.0, -60.0, "toy_block_b"), (146.0, -96.0, "rubber_duck"),
                      (110.0, -58.0, "toy_soldier"), (144.0, -110.0, "toy_block_c")):
        on_castle = 114 < x < 142 and -124 < z < -100
        on_table = (x, z) == (106.0, -66.0)
        place(b, key, x, z, y + (1.6 if on_castle else 2.2 if on_table else 0.0))


def _bar(b: ArenaArea) -> None:
    """The Martini Moon: a round bar on a raised floor under a glowing
    moon, booths under hoods along the walls, the singer's stage, a dance
    floor that lights up."""
    y = D1
    slab(b, rect(62.0, 86.0, -12.0, 12.0), y + 1.2, 1.2, "#2a3460")
    cx, cz = 74.0, 0.0
    for a, c, d0, d1 in ((cx - 7.0, cx + 7.0, cz - 7.0, cz - 5.0), (cx - 7.0, cx + 7.0, cz + 5.0, cz + 7.0),
                         (cx - 7.0, cx - 5.0, cz - 5.0, cz + 5.0), (cx + 5.0, cx + 7.0, cz - 5.0, cz + 5.0)):
        slab(b, rect(a, c, d0, d1), y + 1.2 + 3.2, 3.2, "#1a2448")
    for a, c, d0, d1 in ((cx - 7.2, cx + 7.2, cz - 7.2, cz - 4.8), (cx - 7.2, cx + 7.2, cz + 4.8, cz + 7.2),
                         (cx - 7.2, cx - 4.8, cz - 4.8, cz + 4.8), (cx + 4.8, cx + 7.2, cz - 4.8, cz + 4.8)):
        slab(b, rect(a, c, d0, d1), y + 1.2 + 3.5, 0.3, GOLD, material="metal")
    b.cyl([cx, C1 - 0.25, cz], [0.4, 0.5, 0.4], CHROME, material="metal")
    b.sphere([cx, C1 - 4.5, cz], [8.0, 8.0, 8.0], "#f4f0d8", material="neon")
    for k in range(10):
        a = k * math.pi / 5.0
        place(b, "bar_stool", cx + math.cos(a) * 9.4, cz + math.sin(a) * 9.4, y + 1.2)
    for z, q in ((-36.0, 1), (-20.0, 1), (20.0, 1), (36.0, 1)):
        stamp(b, booth("#4a2a8a"), MO + PAINT + 4.75, z, y, q)
    slab(b, rect(86.0, 99.65, 22.0, 40.0), y + 1.6, 1.6, "#4a2a6a")
    stamp(b, [C(0.0, 0.0, 0.0, 1.2, 0.2, 1.2, DARK), C(0.0, 0.2, 0.0, 0.2, 4.6, 0.2, CHROME, m="metal"),
              S(0.0, 4.8, 0.0, 0.6, 0.8, 0.6, "#2a2a2a")], 90.0, 31.0, y + 1.6)
    for x, z, key, yy in ((66.0, 8.0, "cocktail_shaker", y + 1.2), (82.0, -8.0, "champagne_bucket", y + 1.2),
                          (74.0, -6.0, "cocktail_orb", y + 4.7), (76.0, 6.0, "wine_bottle", y + 4.7),
                          (70.0, 5.9, "cocktail_orb", y + 4.7), (96.0, 26.0, "lava_lamp", y + 1.6),
                          (96.0, -40.0, "potted_plant", y), (60.0, -44.0, "ufo_lamp", y),
                          (88.0, -26.0, "egg_chair", y), (88.0, 16.0, "egg_chair", y), (56.0, -10.0, "space_plant", y)):
        place(b, key, x, z, yy)


def _casino(b: ArenaArea) -> None:
    """The Crater Club: roulette and cards on green felt, slot machines
    down the walls, the cashier's cage (a box to hide in), the high
    rollers' platform up its steps."""
    y = D1
    for x, z in ((116.0, -20.0), (116.0, 16.0)):
        stamp(b, [B(0.0, 0.0, 0.0, 6.0, 3.0, 12.0, "#5a3a24"), B(0.0, 3.0, 0.0, 6.4, 0.2, 12.4, "#1e6a3a")],
              x, z, y)
        b.cyl([x, y + 3.3, z - 3.6], [4.0, 0.4, 4.0], "#3a2a1a")
    for x, z in ((136.0, 0.0), (128.0, 30.0)):
        stamp(b, round_table(7.0, 3.0, "#1e6a3a", "#5a3a24"), x, z, y)
    for k, z in enumerate((-38.0, -32.0, -26.0, -20.0, 20.0, 26.0, 32.0, 38.0)):
        stamp(b, cabinet(("#ffd23a", "#ff5aa8", "#4af0ff")[k % 3], "#8a1a2a"), 100.35 + 1.3, z, y, 1)
    pod_room(b, rect(132.0, IX - PAINT, 34.0, MF - PAINT), y, GOLD, "wn", ("w", 38.0, 44.0))
    x0, x1, z0, z1 = 126.0, IX - PAINT, -44.0, -18.0
    slab(b, rect(x0, x1, z0, z1), y + 2.4, 2.4, "#5a1a24")
    slab(b, rect(x0 - 2.0, x0, -36.0, -26.0), y + 1.2, 1.2, "#5a1a24")
    stamp(b, canopy(18.0, 22.0, 6.2, GOLD, post=GOLD, top="#8a1a2a"), (x0 + x1) / 2.0, (z0 + z1) / 2.0, y + 2.4)
    stamp(b, round_table(6.0, 3.0, "#1e6a3a", GOLD), 138.0, -31.0, y + 2.4)
    for x, z, key, yy in ((116.0, -16.0, "cash_register", y + 3.2), (136.0, 0.0, "board_games", y + 3.0),
                          (122.0, 36.0, "champagne_bucket", y), (110.0, 38.0, "trophy", y),
                          (142.0, -36.0, "cocktail_orb", y + 2.4), (132.0, -22.0, "gift_box", y + 2.4),
                          (144.0, 14.0, "chrome_bot", y), (110.0, -40.0, "potted_plant", y),
                          (120.0, 0.0, "bar_stool", y), (140.0, 40.0, "cash_register", y)):
        place(b, key, x, z, yy)


def _restaurant(b: ArenaArea) -> None:
    """The Orbit Room: tiers of white tables climbing to the great window,
    the maitre d's podium, a bandstand, booths along the walls under hoods,
    a dessert trolley."""
    rng = random.Random(1969)
    stamp(b, [B(0.0, 0.0, 0.0, 3.0, 4.0, 2.0, "#5a3a24"), B(0.0, 4.0, 0.0, 3.4, 0.3, 2.4, GOLD, m="metal")],
          -8.0, 56.0, D1)
    stamp(b, [C(0.0, 0.0, 0.0, 14.0, 1.2, 14.0, "#e8dcc8"), C(0.0, 1.2, 0.0, 12.0, 0.2, 12.0, GOLD, m="metal")],
          26.0, 60.0, D1)
    for z0, z1, yy in [(48.3, 70.0, D1)] + RESTAURANT_TIERS:
        zs = [z0 + 6.0 + k * 8.0 for k in range(int((z1 - z0 - 4.0) // 8.0))]
        for z in zs:
            for x in (-30.0, -14.0, 2.0, 18.0, 34.0):
                if z < 72.0 and x > -20.0:
                    continue
                stamp(b, round_table(5.0, 3.0, WHITE, CHROME, cloth="#f4f4f4"), x, z, yy)
                if rng.random() < 0.6:
                    stamp(b, tulip_chair(ORANGE), x - 3.6, z, yy)
                    stamp(b, tulip_chair(ORANGE), x + 3.6, z, yy)
    for z, q in ((84.0, 1), (104.0, 1)):
        stamp(b, booth("#c8541e"), -MF + PAINT + 4.6, z, RESTAURANT_TIERS[0][2] if z < 90 else RESTAURANT_TIERS[1][2], q)
    for z, q in ((84.0, 3), (104.0, 3)):
        stamp(b, booth("#c8541e"), MF - PAINT - 4.6, z, RESTAURANT_TIERS[0][2] if z < 90 else RESTAURANT_TIERS[1][2], q)
    stamp(b, fx.counter(40.0, 3.0, body="#5a3a24", top=WHITE, doors=GOLD), 0.0, IZ - PAINT - 1.5, 20.8, 2)
    spots = [(-20.0, 52.0, "menu_easel", D1), (-8.0, 56.0, "rose_vase", D1 + 4.3), (26.0, 60.0, "chrome_bot", D1 + 1.4),
             (-14.0, 84.6, "cloche", 17.6 + 3.0), (18.0, 86.0, "champagne_bucket", 17.6),
             (2.0, 104.0, "gateau", 19.2 + 3.0), (-30.0, 104.6, "wine_bottle", 19.2 + 3.0),
             (34.0, 96.4, "cocktail_orb", 19.2 + 3.0), (-14.0, 116.4, "macarons", 20.8 + 3.0),
             (10.0, IZ - PAINT - 1.5, "cocktail_shaker", 20.8 + fx.COUNTER_TOP),
             (-10.0, IZ - PAINT - 1.5, "champagne_bucket", 20.8 + fx.COUNTER_TOP),
             (40.0, 122.0, "lava_lamp", 20.8), (-40.0, 124.0, "space_plant", 20.8),
             (40.0, 52.0, "trolley", D1), (-44.0, 52.0, "potted_plant", D1)]
    for x, z, key, yy in spots:
        place(b, key, x, z, yy, 1 if key == "trolley" else 0)


def _suites(b: ArenaArea) -> None:
    """The corridor upstairs and the two suites: the Moon Suite (a round
    bed on a stepped dais under a canopy, a telescope, a bar cart) and the
    Presidential (a four-poster, a piano, a dining table, a desk)."""
    y = D1
    for x, n in ((70.0, "MOON SUITE"), (122.0, "PRESIDENTIAL")):
        flat(b, x, y + 11.6, CAB_Z - P / 2.0 - PAINT, 10.0, 1.4, NAVY, sign_decal(n, NAVY, GOLD, 7.0), "z-",
             depth=0.12)
    place(b, "potted_plant", 52.0, 51.0, y)
    place(b, "luggage_cart", 90.0, 56.6, y, 1)
    # the Moon Suite
    b.cyl([74.0, y + 0.6, 100.0], [20.0, 1.2, 20.0], "#d8c8f0")
    b.cyl([74.0, y + 1.8, 100.0], [15.0, 1.2, 15.0], "#e8d8f8")
    stamp(b, round_bed("#4a3a8a", 11.0), 74.0, 100.0, y + 2.4)
    stamp(b, canopy(11.0, 11.0, 6.4, "#4a3a8a", post=CHROME, top="#f4f0d8"), 74.0, 100.0, y + 2.4)
    tub(b, 56.0, 122.0, 10.0, 9.0, y=y, water="#c8b8f8")
    pod_room(b, rect(86.0, SUITE_X - 0.3 - PAINT, CAB_Z + P / 2.0 + PAINT, 74.0), y, "#e8d8f4", "ws", ("w", 64.0, 70.0))
    for x, z, key in ((90.0, 122.0, "telescope"), (56.0, 82.0, "egg_chair"), (64.0, 82.0, "egg_chair"),
                      (60.0, 74.0, "cocktail_orb"), (92.0, 96.0, "lava_lamp"), (52.0, 100.0, "suitcase"),
                      (80.0, 122.0, "champagne_bucket"), (66.0, 124.0, "space_plant")):
        place(b, key, x, z, y)
    place(b, "teddy_bear", 72.0, 104.0, y + 2.4 + 1.8)
    # the Presidential
    x0 = SUITE_X + 0.3 + PAINT
    stamp(b, fx.bed("#8a1a2a", 9.0, 11.0, sheet="#f4f0e0", frame="#5a3a24"), IX - PAINT - 5.5, 112.0, y, 3)
    stamp(b, canopy(11.0, 13.0, 6.4, "#8a1a2a", post="#5a3a24", top=GOLD), IX - PAINT - 5.8, 112.0, y)
    stamp(b, [B(0.0, 0.0, 0.0, 6.0, 3.0, 4.0, "#1a1a1a"), B(0.0, 3.0, -1.4, 6.0, 2.0, 1.2, "#1a1a1a"),
              B(0.0, 3.0, 0.9, 5.4, 0.1, 1.2, "#f4f4f4"), B(2.0, 3.0, 1.0, 3.0, 0.6, 3.0, "#1a1a1a")],
          112.0, 120.0, y, 2)
    stamp(b, fx.table(10.0, 5.0, top="#5a3a24", legs="#3a2a1a"), 118.0, 88.0, y)
    stamp(b, fx.sofa("#c8a048", 10.0, 3.6), 136.0, 78.0, y, 0)
    pod_room(b, rect(x0, x0 + 12.0, CAB_Z + P / 2.0 + PAINT, 74.0), y, "#f8e4d0", "es", ("e", 64.0, 70.0))
    for x, z, key in ((116.0, 88.0, "wine_bottle"), (122.0, 88.0, "cloche"),
                      (104.0, 100.0, "globe"), (146.0, 90.0, "floor_lamp"), (128.0, 124.0, "hatbox"),
                      (106.0, 124.0, "radio"), (144.0, 66.0, "potted_plant"), (126.0, 74.0, "suitcase")):
        place(b, key, x, z, y + (3.0 if key in ("wine_bottle", "cloche") else 0.0))


# ================================================================ outside
def _outside(b: ArenaArea) -> None:
    """The station from outside (what the windows look out on, what the
    arrival sees): solar wings north and south, the docking arm and its
    collar off the dock, masts and dishes on the roof, the name, running
    lights, the keel."""
    for side in (-1.0, 1.0):
        z0 = side * HZ
        for x in (-60.0, 60.0):
            b.box([x, 16.0, z0 + side * 100.0], [3.0, 3.0, 200.0], CHROME, material="metal", collide=False)
            for k in range(5):
                z = z0 + side * (20.0 + k * 40.0)
                for sx in (-1.0, 1.0):
                    b.box([x + sx * 21.5, 16.0, z], [40.0, 0.4, 34.0], "#24408a", collide=False)
                    b.box([x + sx * 21.5, 16.25, z], [40.0, 0.1, 1.0], CHROME, material="metal", collide=False)
    b.cyl([0.0, 8.0, HZ + 20.0 - 0.2], [6.0, 40.4, 6.0], WHITE, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    b.add("torus", [0.0, 8.0, HZ + 40.0], [18.0, 8.0, 18.0], CHROME, r=[math.pi / 2.0, 0.0, 0.0], collide=False,
          material="metal")
    for x, z in ((-42.0, -42.0), (42.0, 42.0), (-42.0, 44.0), (42.0, -44.0)):
        b.cyl([x, TOP + 14.0, z], [1.2, 28.0, 1.2], CHROME, material="metal")
        b.add("bowl", [x, TOP + 28.0, z], [8.0, 2.4, 8.0], WHITE, collide=False)
        b.box([x, TOP + 28.6, z], [0.6, 0.6, 0.6], RED, material="neon", collide=False)
    b.box([0.0, TOP + 4.5, HZ - 0.5], [96.0, 9.0, 1.0], NAVY)
    letters(b, 0.0, TOP + 4.5, HZ, "STARLIGHT ORBITAL", 6.0, NAVY, "#f4d878", facing="z+")
    for k in range(8):
        x = -HX + 20.0 + k * 37.0
        for z, colour in ((-HZ - 0.2, "#ff3a3a"), (HZ + 0.2, "#3aff6a")):
            b.box([x, TOP - 1.0, z], [1.2, 1.2, 0.4], colour, material="neon", collide=False)
    for k in range(7):
        z = -HZ + 20.0 + k * 37.0
        for x, colour in ((-HX - 0.2, "#ff3a3a"), (HX + 0.2, "#3aff6a")):
            b.box([x, TOP - 1.0, z], [0.4, 1.2, 1.2], colour, material="neon", collide=False)
    b.box([0.0, -10.0, 0.0], [240.0, 8.0, 200.0], UNDER, collide=False)
    b.box([0.0, -16.0, 0.0], [160.0, 4.0, 120.0], DARK, collide=False)
    for x in (-50.0, 0.0, 50.0):
        b.cyl([x, -20.0, 0.0], [14.0, 4.0, 14.0], GREY, collide=False, material="metal")
        b.cyl([x, -22.2, 0.0], [10.0, 0.4, 10.0], "#8af0ff", material="neon", collide=False)


# ================================================================ moving things
def _rigs(b: ArenaArea) -> None:
    rig(b, "orbital_space", 0.0, 0.0, 0.0, earth_p=(-640.0, -380.0, 240.0), earth_r=420.0)
    rig(b, "pp_moon", 300.0, 220.0, -380.0, s=30.0, colour="#e8e4d8", halo="#a8b8e0")
    rig(b, "orbital_wheel", 430.0, 90.0, -400.0, r=110.0)
    rig(b, "orbital_rocket", 0.0, 8.0, HZ + 44.0)
    rig(b, "orbital_orrery", 0.0, 0.0, 0.0, top=C1)
    rig(b, "orbital_fountain", 0.0, -1.6, 0.0)
    rig(b, "orbital_bubbles", 0.0, 0.0, -89.0, area_rect=[-30.0, 30.0, -104.0, -68.0])
    rig(b, "orbital_lifts", 0.0, 0.0, 0.0, tubes_xz=[[-31.0, 0.0], [31.0, 0.0]], top=C1)
    ring = [(-42.0, D0, -20.0), (-42.0, D0, 30.0), (-20.0, D0, 42.0), (20.0, D0, 42.0), (42.0, D0, 22.0),
            (42.0, D0, -24.0), (20.0, D0, -42.0), (-30.0, D0, -42.0), (-42.0, D0, -20.0)]
    rig(b, "orbital_guests", 0.0, D0, 0.0, walk_path=ring, n=4, seed=1)
    rig(b, "orbital_guests", 0.0, D1, 0.0, walk_path=[(x, D1, z) for x, _, z in reversed(ring)], n=3, seed=2)
    rig(b, "orbital_guests", -32.0, -1.2, 72.0, seats_xz=[[-38.0, 66.4, 0.0], [-26.0, 77.6, math.pi]], seed=3)
    rig(b, "orbital_guests", 0.0, -1.6, 0.0, seats_xz=[[0.0, -7.6, 0.0], [-7.6, 2.0, math.pi / 2.0],
                                                      [7.6, -2.0, -math.pi / 2.0]], seed=4)
    rig(b, "orbital_guests", -38.0, D0, -86.0, lie_xz=[[-38.0, -94.8, 0.0], [38.0, -76.8, 0.0], [38.0, -103.8, 0.0]],
        seed=5)
    rig(b, "orbital_guests", 0.0, 17.6, 80.0, seats_xz=[[-17.6, 76.0, math.pi / 2.0], [-10.4, 84.0, -math.pi / 2.0],
                                                       [14.4, 84.0, math.pi / 2.0], [-26.4, 76.0, math.pi / 2.0]],
        seed=6)
    rig(b, "orbital_guests", 0.0, 19.2, 100.0, seats_xz=[[-1.6, 96.0, math.pi / 2.0], [30.4, 104.0, math.pi / 2.0],
                                                        [-33.6, 96.0, math.pi / 2.0]], seed=7)
    rig(b, "orbital_guests", 74.0, 17.2, 0.0, seats_xz=[[74.0 + 9.4 * math.cos(a), 9.4 * math.sin(a),
                                                        math.atan2(-math.cos(a), -math.sin(a))]
                                                       for a in (0.6, 2.2, 3.8)], stool=1, seed=8)
    rig(b, "orbital_swimmers", 0.0, -0.6, -88.0, area_rect=[-28.0, 28.0, -100.0, -70.0], n=3)
    rig(b, "orbital_robot", 0.0, D0, 70.0, role="bellhop",
        route_path=[(-10.0, D0, 60.0), (20.0, D0, 60.0), (20.0, D0, 86.0), (-10.0, D0, 86.0), (-10.0, D0, 60.0)])
    rig(b, "orbital_robot", 0.0, 17.6, 80.0, role="waiter",
        route_path=[(-22.0, 17.6, 80.0), (26.0, 17.6, 80.0), (26.0, 19.2, 100.0), (-22.0, 19.2, 100.0),
                    (-22.0, 17.6, 80.0)])
    rig(b, "orbital_robot", 0.0, D1, 0.0, role="cleaner",
        route_path=[(-40.0, D1, 40.0), (40.0, D1, 40.0), (40.0, D1, -40.0), (-40.0, D1, -40.0), (-40.0, D1, 40.0)])
    rig(b, "orbital_robot", 74.0, 17.2, 0.0, role="bartender")
    rig(b, "orbital_robot", 126.0, D1, -2.0, role="croupier", yaw=-math.pi / 2.0)
    rig(b, "orbital_drones", 0.0, 0.0, 0.0,
        loop_path=[(-30.0, 10.0, -30.0), (30.0, 12.0, -30.0), (30.0, 10.0, 30.0), (-30.0, 12.0, 30.0),
                   (-30.0, 10.0, -30.0)], n=2)
    rig(b, "orbital_drones", 74.0, 0.0, 0.0,
        loop_path=[(60.0, 24.0, -30.0), (90.0, 25.0, -30.0), (90.0, 24.0, 30.0), (60.0, 25.0, 30.0),
                   (60.0, 24.0, -30.0)], n=1)
    rig(b, "orbital_reactor", REACTOR_C[0], -4.0, REACTOR_C[1], top=C0)
    rig(b, "orbital_bridge", -112.0, BRIDGE_MID, 0.0, holo_p=(-88.0, BRIDGE_MID + 3.0, 0.0),
        screen_p=(-IX + 0.1, D1 + 8.4, 0.0), helm_p=(-140.0, D1 + 2.66, 0.0),
        crew_xz=[[-135.0, -10.0, -math.pi / 2.0, D1], [-135.0, 10.0, -math.pi / 2.0, D1],
                 [-106.0, -43.0, math.pi, BRIDGE_HIGH], [-90.0, 43.0, 0.0, BRIDGE_HIGH]])
    rig(b, "orbital_garden", -96.0, 0.0, -70.0, misters_xz=[[-132.0, -70.0], [-112.0, -70.0], [-66.0, -70.0]],
        pond_rect=list(POND), route_path=[(-132.0, D0, -86.0), (-66.0, D0, -86.0), (-66.0, D0, -54.0),
                                          (-132.0, D0, -54.0), (-132.0, D0, -86.0)])
    rig(b, "orbital_arcade", 64.0, D1, -100.0,
        screens_p=[(x, D1 + 4.5, -IZ + PAINT + 2.55) for x in (54.0, 58.0, 62.0, 66.0, 70.0, 74.0)],
        kids_xz=[[60.0, -94.0, 0.0], [72.0, -94.0, 0.0], [66.0, -73.0, math.pi]])
    rig(b, "orbital_bar", 74.0, 17.2, 0.0, singer_p=(92.0, D1 + 1.6, 33.0), floor_rect=[66.0, 84.0, 22.0, 40.0])
    rig(b, "orbital_casino", 116.0, D1, 0.0, wheels_p=[(116.0, D1 + 3.5, -23.6), (116.0, D1 + 3.5, 12.4)],
        slots_xz=[[102.95, -38.0], [102.95, -26.0], [102.95, 26.0], [102.95, 38.0]])
    rig(b, "orbital_cinema", IX - PAINT - 0.37, 8.4, 0.0, beam_p=(108.2, 7.4, 0.0), w=60.0, h=10.0,
        heads_xz=[[123.0, -20.0], [123.0, 4.0], [116.0, 12.0], [110.0, -6.0]])
    rig(b, "orbital_kids", 128.0, 17.6, -112.0, castle_rect=[116.0, 140.0, -122.0, -102.0],
        pit_rect=[104.0, 118.0, -94.0, -78.0])
    rig(b, "orbital_gym", 0.0, D0, 0.0, runners_xz=[[143.0, -122.0], [143.0, -98.0]], boxer_p=(127.0, 1.6, -105.0),
        lifter_p=(106.0, D0, -122.0))
    rig(b, "orbital_spa", 0.0, D0, 0.0, tubs_xz=[[60.0, -116.0], [80.0, -116.0]], masseur_p=(58.6, D0, -76.0))
    rig(b, "pp_smoke", 93.0, 1.0, -118.0, colour="#f4f4f4", n=8, rise=1.2, size=2.4, a=0.3)
    rig(b, "pp_smoke", -74.0, D1 + 4.0, -126.0, colour="#f4f4f4", n=4, rise=1.0, size=1.2, a=0.25)
    boards = [sign_decal(t, "#14141c", "#f4d040", 9.0) for t in (
        "MOON BASE ALPHA   14:05   ON TIME", "MARS COLONY ONE   16:30   BOARDING",
        "VENUS CLOUD CITY  17:15   DELAYED", "EARTH  -  HOUSTON  18:00  ON TIME",
        "SATURN RINGS TOUR 21:45   ON TIME", "PLUTO  (NO LONGER A PLANET)  CANCELLED")]
    rig(b, "orbital_departures", 0.0, 7.4, MO + PAINT + 0.37, w=26.0, h=7.0, boards=boards)
    rig(b, "orbital_shuttle", -2.0, SHUTTLE_FLOOR, 111.0, nose_p=(SHUTTLE[1], 4.0, 111.0),
        tail_p=(SHUTTLE[0] - 6.4, 4.2, 111.0))
    rig(b, "orbital_spacewalker", 0.0, 26.0, HZ + 8.0, window_p=(0.0, 26.0, IZ))
    rig(b, "orbital_alien", -145.6, D0, -79.0, vent_p=(-141.6, D0, -79.0))
    rig(b, "orbital_cat", -124.0, D1 + 6.0, -70.0)


# ================================================================ the meta
def _meta(b: ArenaArea) -> None:
    spots = Spots(b)
    for x, y, z in ((20.0, D0, 22.0), (-20.0, D0, -22.0), (14.0, D0, 68.0), (-100.0, D0, -62.0), (-64.0, D0, 10.0),
                    (-64.0, D0, 88.0), (70.0, D0, -70.0), (74.0, D0, 30.0), (124.0, D0, -70.0), (-88.0, D1, -68.0),
                    (-80.0, BRIDGE_MID, 8.0), (-112.0, D1, 78.0), (74.0, D1, -70.0), (60.0, D1, 26.0),
                    (-40.0, D1, 66.0), (130.0, D1, 96.0)):
        b.team_spawn("props", x, y + 0.6, z, yaw=math.pi)
    for x in (-19.0, -13.4, -7.8, -2.2, 3.4, 9.0):
        for z in (108.0, 114.0):
            b.team_spawn("hunters", x, SHUTTLE_FLOOR + 0.6, z, yaw=0.0)
    b.mark("pen", -2.0, SHUTTLE_FLOOR + 0.6, 111.0, r=16.0)
    hides = [
        # the crawlway, hydroponics, the engine room, the cargo hold
        (D0, -145.6, -104.0), (D0, -145.6, -16.0), (D0, -145.6, 40.0), (D0, -145.6, 96.0),
        (D0, -132.0, -68.0), (D0, -112.0, -76.0), (D0, -66.0, -64.0), (3.2, -110.0, -122.0), (1.6, -120.0, -101.5),
        (D0, -86.0, -58.0), (D0, -124.0, -21.0), (D0, -80.0, -21.0), (D0, -126.0, 10.0), (-4.0, -90.0, -10.0),
        (D0, -74.0, -40.0), (D0, -128.0, 40.0), (D0, -124.0, 66.0), (D0, -108.0, 66.0), (D0, -76.0, 66.0),
        (D0, -116.0, 80.0), (D0, -92.0, 80.0), (D0, -80.0, 96.0), (D0, -100.0, 120.0), (D0, -74.0, 118.0),
        (MEZZ_TOP, -120.0, 120.0),
        # the atrium, the pool, the lobby, the dock
        (0.5, -42.0, -41.0), (0.5, 42.0, 41.0), (D0, -24.0, -26.0), (D0, 24.0, 26.0), (D0, -20.0, 0.0),
        (D0, -43.0, -118.0), (D0, 43.0, -76.0), (D0, -22.0, -52.4), (D0, 22.0, -51.0), (D0, 0.0, -121.0),
        (D0, 40.0, 70.0), (D0, 40.0, 84.0), (-1.2, -32.0, 64.0), (D0, 8.0, 64.0), (D0, -40.0, 106.0),
        (D0, 40.0, 100.0), (D0, 30.0, 126.0),
        # the spa, the gym, the shop, the cinema, the cabins
        (D0, 92.0, -118.0), (D0, 86.0, -58.0), (D0, 64.0, -90.0), (D0, 108.0, -72.6), (D0, 130.0, -84.0),
        (D0, 94.0, 42.0), (D0, 60.0, 2.0), (D0, 74.0, -36.0), (4.8, 104.0, -7.0), (1.2, 142.0, 20.0),
        (D0, 132.0, -20.0), (D0, 76.0, 66.0), (D0, 109.0, 66.0), (D0, 143.0, 66.0), (D0, 92.0, 96.0),
        (0.6, 137.6, 112.0), (D0, 120.0, 57.0), (D0, 60.0, 90.0),
        # upstairs
        (16.6, -134.0, -122.2), (16.6, -124.0, -93.4), (16.6, -114.0, -106.6), (D1, -80.0, -123.4),
        (D1, -66.0, -123.4), (BRIDGE_HIGH, -112.0, -41.6), (BRIDGE_HIGH, -98.0, 41.6), (BRIDGE_MID, -70.0, -20.0),
        (D1, -144.0, 62.6), (D1, -120.0, 100.0), (D1, -14.0, -52.0), (D1, 14.0, -52.0), (D1, -42.0, -39.6),
        (D1, 42.0, 44.4), (D1, 92.0, -77.0), (D1, 68.0, -110.0), (D1, 126.0, -73.0), (17.6, 128.0, -112.0),
        (D1, 92.0, -10.0), (D1, 60.0, 8.0), (D1, 140.0, 41.0), (18.4, 132.0, -40.0), (D1, -40.0, 60.0),
        (17.6, 26.0, 74.0), (20.8, 30.0, 122.0), (D1, 92.0, 67.0), (D1, 105.0, 67.0), (D1, 143.0, 106.4),
    ]
    for level, x, z in hides:
        spots.mark("hide", level, x, z)
    searches = [
        (D0, 0.0, 30.0, "the atrium"), (D0, 0.0, -62.0, "the pool"), (D0, 0.0, 70.0, "the lobby"),
        (D0, 30.0, 104.0, "the shuttle dock"), (D0, -96.0, -84.0, "hydroponics"), (D0, -70.0, 0.0, "the engine room"),
        (D0, -60.0, 84.0, "the cargo hold"), (D0, -145.6, 0.0, "the crawlway"), (D0, 70.0, -80.0, "the spa"),
        (D0, 124.0, -66.0, "the gym"), (D0, 60.0, -20.0, "the gift shop"), (D0, 134.0, -42.0, "the cinema"),
        (D0, 90.0, 56.0, "the cabins"), (D1, -124.0, -70.0, "the crew's quarters"), (D1, -74.0, -60.0, "the mess"),
        (BRIDGE_MID, -80.0, 0.0, "the bridge"), (D1, -100.0, 80.0, "the library"),
        (D1, 0.0, -54.0, "the pool gallery"), (D1, 0.0, 42.0, "the balcony"), (D1, 76.0, -88.0, "the arcade"),
        (D1, 120.0, -60.0, "the kids' club"), (D1, 92.0, -2.0, "the Martini Moon"), (D1, 120.0, -2.0, "the Crater Club"),
        (D1, -30.0, 54.0, "the Orbit Room"), (D1, 76.0, 56.0, "the suites"),
    ]
    for level, x, z, name in searches:
        spots.mark("search", level, x, z, name=name)
        b.landmark(x, z, name)
    b.landmark(-2.0, 111.0, "the shuttle")
    b.camera(-30.0, D1 + 10.0, 40.0, 0.0, 6.0, 0.0)
    b.camera(0.0, 14.0, -52.0, 0.0, 0.0, -100.0)
    b.camera(-30.0, 9.0, 58.0, 10.0, 3.0, 100.0)
    b.extra.update({"accent": "#8af0ff", "twist": "gravity", "pen_key": "pen", "round_seconds": 250.0})
    if spots.dropped:
        b.extra["dropped_spots"] = [list(d) for d in spots.dropped]


def build(b: ArenaArea) -> None:
    _plan()
    _ground(b)
    _hull(b)
    _decks(b)
    _paint(b)
    _floors(b)
    _stairs(b)
    _balcony_rails(b)
    _lights(b)
    _atrium(b)
    _balcony(b)
    _pool(b)
    _lobby(b)
    _dock(b)
    _hydroponics(b)
    _engine_room(b)
    _cargo(b)
    _crawlway(b)
    _spa(b)
    _gym(b)
    _shop(b)
    _cinema(b)
    _cabins(b)
    _crew(b)
    _bridge(b)
    _library(b)
    _arcade(b)
    _kids(b)
    _bar(b)
    _casino(b)
    _restaurant(b)
    _suites(b)
    _outside(b)
    _rigs(b)
    _meta(b)
    cat.finish(b, "space_helmet")
