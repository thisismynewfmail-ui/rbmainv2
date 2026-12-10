"""The Delta Belle -- the riverboat casino at Belle Landing, the evening the
last cruise never left the bank.

Layout (north is +z)::

   z +280 ............................ the cotton field ...................................
          THE JUKE JOINT (the oak,       the cotton picker            THE CEMETERY
          the tire swing)                                              (the tombs, the angel)
          SHOTGUN ROW (pastel houses)    THE COTTON EXCHANGE   MT. ZION
   z +116 ========================== Church Street ==========================  THE GIN, the seed
          F   the hotel's courtyard    JUBILEE SQUARE (the bandstand,          house, the trailers
          E   PLANTERS HOTEL  THE SNAG  BOONE'S  | LUCKY'S  WAREHOUSE ONE | WAREHOUSE TWO
   z    0 ============================ Front Street =============================================
   z  -38 ~~~~~ THE LEVEE ~~ the floodgate ~~ THE PACKET OFFICE on its terrace (safe room) ~~~~~~~~
   z  -74 ......................... BELLE LANDING: cobbles, freight, the derrick ..................
   z -114 ~~ THE FERRY ~~  [= THE DELTA BELLE: casino, grand saloon, texas, pilothouse =]O  [barges][towboat]
          ~~~~~~~~~~~ the river ~~~~~~~~~~~ the towhead ~~~~~~~~~~~ the wreck of the Ida Mae ~~~~~~~~~~
   z -222 ........ WILLOW BAR: the far bank, the fishing camp, the duck blind, the ferry's far landing ......

Everybody deploys in the Delta Belle Excursion Co.'s packet office, up on its
terrace in the middle of the levee, with the boat right below the windows.

What makes it this place:

* **The Delta Belle.**  A sternwheeler three decks high moored along the
  landing: the casino on the main deck (slots, roulette, the cashier's cage),
  the grand saloon on the boiler deck with the bandstand and the chandeliers,
  the texas cabins, the pilothouse on the hurricane deck with the searchlight,
  and the twin stacks over all of it.  Two gangways off the landing, the grand
  stair up the bow, the stair up through the casino floor, and one stair chain
  up the stern -- the only way to the top.
* **The calliope.**  The lure is the steam calliope on the hurricane deck, at
  the top of that stern stair: play it and the whole river hears it, and the
  horde comes down to the landing in front of the boat -- under the guns on
  the decks and the office terrace.
* **The river.**  Knee deep and the colour of coffee: the infected wade out of
  it from the far bank, round the barges and the ferry, past the wreck of the
  old Ida Mae.  Up the levee, the town: the hotel's iron gallery, the cotton
  warehouses with their lofts and roofs, the gin, the square, the church and
  its tombs, the juke joint at the edge of the cotton.
"""
from __future__ import annotations

import math
import random
from typing import List, Sequence, Tuple

from .kit import (
    ASPHALT, CONCRETE, CONCRETE_DARK, FLOOR, GLASS, STEEL, STEEL_DARK, WARM, WOOD,
    WOOD_DARK, WOOD_LIGHT, Area, Surfaces, barrel_spot, bench, bollard, boundary, building, car,
    carve, crate, deploy_pad, flight, gable, house, plate, rect, room_walls, sign_decal, slab,
    strip_light, supply_ammo, supply_med, tent, threshold, wall, wall_sign)
from ..relay.kit import board_letters, mound, pine, tier_stack, tree

Rect = Tuple[float, float, float, float]

HALF = 280.0
SKY = {"top": "#2a2a58", "horizon": "#ff9a52", "sun": [-0.55, 0.15, -0.72],
       "clouds": 0.42, "tint": "#ffc294"}
AMBIENT = "#7a6a74"

# ----------------------------------------------------------------- palette
GRASS = "#5a7a3a"
SOIL = "#5a4a38"
MUD = "#5a4a34"
MUD_BANK = "#6a5a40"
SAND = "#c8b27e"
RIVER_C = "#6a6238"
RIVER_SHALLOW = "#8a7c4a"
COBBLE = "#8a8276"
COBBLE_DARK = "#746c62"
LEVEE = "#5f8040"
LEVEE_HI = "#6a8a46"
GRAVEL = "#9a9284"
BELLE = "#f4efe4"
BELLE_SHADE = "#e0d8c6"
BELLE_RED = "#b8282a"
GILT = "#e2b04a"
DECK = "#c8a87e"
HULL = "#4a2a22"
STACK = "#26262c"
CARPET = "#7a1a26"
FELT = "#1e6a3a"
MAHOGANY = "#5a2a1a"
PARQUET = "#a8743e"
PARQUET_DARK = "#7a4e26"
BRICK_RED = "#9a4a32"
BRICK_DARK = "#7a3826"
CREAM = "#efe2c4"
IRON = "#26302a"
COTTON = "#f6f4ee"
BURLAP = "#c8b088"
OAK_LEAF = "#3f6a32"
MOSS = "#a0ac8c"
WILLOW = "#7a9a4a"
SALMON = "#e8a898"
TIN = "#8a8e8a"
MARBLE = "#e8e4d8"
SIDEWALK = "#a8a094"
CEM_Y = 1.2

# ------------------------------------------------------------------ levels
BED_Y = -3.2           # the river bed
SHELF_Y = -1.7         # the step at either bank
WATER_Y = -1.0         # the river's surface
LAND_Y = 0.3           # the landing's cobbles, the streets
WALK_Y = 0.6           # the sidewalks
RIVER_N, RIVER_S = -114.0, -222.0
LEVEE_TIERS = ((-74.0, -38.0, 2.0), (-70.0, -42.0, 4.0), (-66.0, -46.0, 6.0),
               (-62.0, -50.0, 8.0))
CREST = 8.0
FLOODGATE = rect(-254.0, -226.0, -74.0, -38.0)
TERRACE = rect(-68.0, 68.0, -82.0, -32.0)
OFFICE = rect(-44.0, 44.0, -70.0, -40.0)
OFFICE_H = 13.0
OFFICE_ROOF = CREST + OFFICE_H + 1.2

# the boat
HULL_R = rect(-160.0, 40.0, -176.0, -128.0)
BOW1 = rect(-172.0, -160.0, -170.0, -134.0)
BOW2 = rect(-180.0, -172.0, -164.0, -140.0)
MAIN = 3.0
CASINO = rect(-116.0, 24.0, -168.0, -136.0)
BOILER = 15.6
BOILER_DECK = rect(-124.0, 28.0, -176.0, -128.0)
STAIRWELL = rect(-36.0, -8.0, -156.0, -148.0)
SALOON = rect(-112.0, 10.0, -166.0, -138.0)
TEXAS = 26.0
TEXAS_DECK = rect(-112.0, 10.0, -172.0, -132.0)
TEXAS_LANDING = rect(10.0, 26.0, -168.0, -160.0)
CABIN = rect(-96.0, -14.0, -158.0, -146.0)
HURRICANE = 34.0
HURRICANE_DECK = rect(-100.0, -10.0, -160.0, -144.0)
PILOT = rect(-96.0, -82.0, -158.0, -146.0)
STACKS = ((-106.0, -160.0), (-106.0, -144.0))
STACK_TOP = 78.0
WHEEL_C = (56.0, 8.0, -152.0)
CALLIOPE = (-24.0, -152.0)

# the rest of the river
BARGES = (rect(110.0, 166.0, -146.0, -118.0), rect(166.0, 222.0, -146.0, -118.0),
          rect(110.0, 166.0, -174.0, -146.0), rect(166.0, 222.0, -174.0, -146.0))
TOWBOAT = rect(222.0, 254.0, -166.0, -126.0)
FERRY = rect(-252.0, -228.0, -170.0, -122.0)
TOWHEAD = rect(-204.0, -150.0, -214.0, -194.0)
WRECK = rect(30.0, 104.0, -216.0, -200.0)

# the town
FRONT = rect(-280.0, 280.0, -16.0, 0.0)
SIDEWALK_R = rect(-280.0, 280.0, 0.0, 10.0)
FERRY_RD = rect(-254.0, -226.0, -38.0, 280.0)
COTTON_ST = rect(-136.0, -124.0, 0.0, 116.0)
LANDING_ST = rect(-8.0, 8.0, 0.0, 52.0)
GIN_RD = rect(158.0, 170.0, 0.0, 150.0)
CHURCH_ST = rect(-226.0, 280.0, 116.0, 128.0)
HOTEL = rect(-222.0, -146.0, 10.0, 52.0)
SALOON_BAR = rect(-120.0, -78.0, 10.0, 46.0)
STORE = rect(-66.0, -18.0, 10.0, 44.0)
PAWN = rect(16.0, 50.0, 10.0, 40.0)
WH1 = rect(64.0, 152.0, 12.0, 74.0)
WH2 = rect(176.0, 272.0, 12.0, 74.0)
WH_H = 20.0
SQUARE = rect(-60.0, 60.0, 52.0, 112.0)
EXCHANGE_PLINTH = rect(-46.0, 46.0, 136.0, 194.0)
EXCHANGE = rect(-36.0, 36.0, 152.0, 188.0)
CHURCH = rect(64.0, 100.0, 144.0, 200.0)
STEEPLE = rect(74.0, 90.0, 130.0, 144.0)
CEMETERY = rect(116.0, 272.0, 160.0, 272.0)
GIN = rect(178.0, 236.0, 90.0, 140.0)
SEED = rect(244.0, 268.0, 96.0, 124.0)
JUKE = rect(-214.0, -170.0, 206.0, 240.0)
FIELD = rect(-150.0, 104.0, 200.0, 276.0)
CARRIAGE = rect(-218.0, -192.0, 70.0, 96.0)


def build(b: Area) -> None:
    rng = random.Random(0xBE11E)
    b.extra.update({"weather": "motes", "accent": "#ffb86a"})
    s = Surfaces(b)
    _ground(b, s)
    boundary(b, 30.0, "#2a3a26", "#22301e", rng, horizon="forest")
    _levee(b, s)
    _office(b, s)
    _belle(b)
    _belle_interiors(b)
    _barges(b)
    _ferry(b)
    _far_bank(b, rng)
    _landing(b, s)
    _hotel(b, s)
    _saloon(b, s)
    _store(b, s)
    _pawn(b, s)
    _warehouses(b, s)
    _gin(b, s)
    _square(b, s)
    _exchange(b, s)
    _church(b, s)
    _cemetery(b, s)
    _shotgun_row(b, s, rng)
    _juke(b, s)
    _field(b, s, rng)
    _backlots(b, s)
    _dressing(b, s)
    _streets(b, s)
    moss = _greenery(b, rng)
    _rigs(b, moss)
    _zombie_spawns(b)
    for x, z, name in ((0, -55, "the packet office"), (-150, -56, "the levee"),
                       (-60, -95, "Belle Landing"), (-150, -152, "the Delta Belle"),
                       (-70, -152, "the casino"), (-22, -152, "the calliope"),
                       (55, -152, "the sternwheel"), (-240, -146, "the ferry"),
                       (-240, -56, "the floodgate"), (166, -146, "the barges"),
                       (238, -146, "the towboat"), (-40, -200, "the river"),
                       (-178, -204, "the towhead"), (66, -208, "the wreck of the Ida Mae"),
                       (-190, -252, "Willow Bar"), (-90, -252, "the fishing camp"),
                       (150, -248, "the duck blind"), (-184, 30, "the Planters Hotel"),
                       (-100, 28, "the Snag"), (-42, 26, "Boone's store"),
                       (34, 26, "Lucky's pawn"), (108, 42, "warehouse one"),
                       (224, 42, "warehouse two"), (0, 82, "the bandstand"),
                       (0, 168, "the cotton exchange"), (82, 168, "Mt. Zion church"),
                       (196, 222, "the cemetery"), (206, 116, "the cotton gin"),
                       (256, 110, "the seed house"), (-150, 158, "Shotgun Row"),
                       (-192, 224, "the juke joint"), (-20, 246, "the cotton field")):
        b.landmark(float(x), float(z), name)
    b.camera(-20.0, 46.0, -40.0, -60.0, 20.0, -150.0)
    b.camera(-150.0, 20.0, -92.0, -40.0, 12.0, -150.0)
    b.camera(20.0, 30.0, 40.0, 100.0, 10.0, 100.0)
    b.camera(-30.0, 16.0, 120.0, 0.0, 10.0, 166.0)


# ================================================================ helpers
def _rails(b: Area, area: Rect, y: float, colour: str = BELLE, h: float = 2.6,
           gaps=None, t: float = 0.6, sides=("x-", "x+", "z-", "z+")) -> None:
    """A solid railing round a deck, open where ``gaps`` say ((a, c) along a side)."""
    doors = {side: [(a, c, y + h + 1.0) for a, c in spans] for side, spans in (gaps or {}).items()}
    room_walls(b, area, t, y, y + h, colour, doors=doors, sides=sides)


def _trim(b: Area, area: Rect, y: float, colour: str = BELLE, every: float = 4.5) -> None:
    """Gingerbread: scallops hung under a deck's edge (``y`` is the deck's underside)."""
    x0, x1, z0, z1 = area
    for z in (z0 + 0.2, z1 - 0.2):
        x = x0 + every / 2.0
        while x < x1 - 1.0:
            b.box([x, y - 0.6, z], [every - 0.8, 1.2, 0.3], colour, collide=False)
            x += every
    for x in (x0 + 0.2, x1 - 0.2):
        z = z0 + every / 2.0 + 1.0
        while z < z1 - 2.0:
            b.box([x, y - 0.6, z], [0.3, 1.2, every - 0.8], colour, collide=False)
            z += every


def _bale(b: Area, x: float, y: float, z: float, along: str = "x") -> None:
    """A bale of cotton in its burlap, two ties round it."""
    w, d = (5.0, 3.0) if along == "x" else (3.0, 5.0)
    b.box([x, y + 1.6, z], [w, 3.2, d], COTTON, studs=True)
    for k in (-1, 1):
        if along == "x":
            b.box([x + k * 1.4, y + 1.6, z], [0.3, 3.32, d + 0.12], BURLAP, collide=False)
        else:
            b.box([x, y + 1.6, z + k * 1.4], [w + 0.12, 3.32, 0.3], BURLAP, collide=False)


def _bale_stack(b: Area, x: float, z: float, y: float, rows: Sequence[int],
                along: str = "x") -> None:
    """Bales in tiers you can climb: ``rows[k]`` bales wide on tier k, each tier
    set back one bale from the one under it."""
    for k, n in enumerate(rows):
        for i in range(n):
            off = (i - (n - 1) / 2.0) * (5.0 if along == "x" else 3.0)
            back = k * (3.0 if along == "x" else 5.0)
            if along == "x":
                _bale(b, x + off, y + k * 3.2, z + back, "x")
            else:
                _bale(b, x + back, y + k * 3.2, z + off, "z")


def _live_oak(b: Area, x: float, z: float, y: float = 0.0, s: float = 1.0) -> List[List[float]]:
    """A live oak: a short thick trunk, a wide low crown, and moss hung off it.
    Returns where the moss hangs (for the swaying rig)."""
    h = 10.0 * s
    b.cyl([x, y + h / 2.0, z], [3.2 * s, h, 3.2 * s], "#5a4630")
    b.box([x + 2.6 * s, y + h - 1.0 * s, z], [6.0 * s, 1.6 * s, 1.6 * s], "#5a4630",
          collide=False)
    b.box([x - 2.4 * s, y + h - 0.4 * s, z + 1.0 * s], [5.0 * s, 1.4 * s, 1.4 * s], "#5a4630",
          collide=False)
    b.sphere([x, y + h + 3.0 * s, z], [22.0 * s, 8.0 * s, 20.0 * s], OAK_LEAF, collide=False)
    b.sphere([x + 6.0 * s, y + h + 4.6 * s, z - 3.0 * s], [12.0 * s, 6.0 * s, 12.0 * s],
             "#4a7a3a", collide=False)
    b.sphere([x - 6.0 * s, y + h + 4.0 * s, z + 4.0 * s], [12.0 * s, 6.0 * s, 11.0 * s],
             "#3a6230", collide=False)
    under = y + h - 1.0 * s
    out = []
    for k in range(6):
        a = k * 1.05 + 0.4
        mx, mz = x + math.cos(a) * 7.0 * s, z + math.sin(a) * 6.4 * s
        b.box([mx, under - 1.6 * s, mz], [0.5, 3.2 * s, 0.5], MOSS, collide=False)
        out.append([round(mx, 2), round(under, 2), round(mz, 2)])
    return out


def _willow(b: Area, x: float, z: float, y: float = 0.0, s: float = 1.0) -> None:
    """A willow: the crown and the strands hanging off it, out of reach."""
    h = 10.0 * s
    b.cyl([x, y + h / 2.0, z], [2.0 * s, h, 2.0 * s], "#6a5a3a")
    b.sphere([x, y + h + 2.0 * s, z], [12.0 * s, 7.0 * s, 12.0 * s], WILLOW, collide=False)
    bottom = y + h - 1.5 * s + 0.4
    for k in range(12):
        a = k * math.pi / 6.0 + 0.2
        low = y + 5.8 + (k % 3) * 0.9
        b.box([x + math.cos(a) * 4.8 * s, (bottom + low) / 2.0, z + math.sin(a) * 4.8 * s],
              [0.3, bottom - low, 0.3], "#9aba62" if k % 2 else "#86a84e", collide=False)


def _lamp(b: Area, x: float, z: float, y: float = 0.0, h: float = 11.0) -> None:
    """A gas lamp: an iron post and a four-sided lantern."""
    b.cyl([x, y + h / 2.0, z], [0.9, h, 0.9], IRON, material="metal")
    b.box([x, y + h + 0.8, z], [2.0, 1.6, 2.0], "#ffe2a8", material="neon")
    b.box([x, y + h + 1.85, z], [2.6, 0.5, 2.6], IRON)


# ================================================================ ground
def _ground(b: Area, s: Surfaces) -> None:
    h = b.half + b.margin
    river = rect(-280.0, 280.0, RIVER_S, RIVER_N)
    s.reserve(river)
    pieces = carve(rect(-h, h, -h, h), [river])
    plate(b, pieces, 0.0, 0.6, GRASS, studs=True, material="grass")
    plate(b, pieces, -0.6, 5.4, SOIL)
    # the river: the bed, a step at either bank, and the water
    slab(b, rect(-280.0, 280.0, RIVER_S + 4.0, RIVER_N - 4.0), BED_Y, 6.0 + BED_Y, MUD, studs=True)
    slab(b, rect(-280.0, 280.0, RIVER_N - 4.0, RIVER_N), SHELF_Y, 6.0 + SHELF_Y, COBBLE_DARK,
         studs=True)
    slab(b, rect(-280.0, 280.0, RIVER_S, RIVER_S + 4.0), SHELF_Y, 6.0 + SHELF_Y, MUD_BANK,
         studs=True)
    for z0, z1, colour in ((RIVER_N - 9.0, RIVER_N, RIVER_SHALLOW), (RIVER_S + 10.0, RIVER_N - 9.0, RIVER_C),
                           (RIVER_S, RIVER_S + 10.0, RIVER_SHALLOW)):
        b.water(0.0, (z0 + z1) / 2.0, 560.0, z1 - z0, WATER_Y, colour)


# ================================================================= levee
def _levee(b: Area, s: Surfaces) -> None:
    """The levee: four grass tiers to a gravel road along the crest, cut by
    the floodgate where the ferry road goes through, and swelling into the
    brick terrace the packet office stands on."""
    cut = rect(FLOODGATE[0] - 2.0, FLOODGATE[1] + 2.0, -74.0, -38.0)
    s.lay(FLOODGATE, LAND_Y, ASPHALT)
    s.reserve(rect(-280.0, 280.0, -74.0, -38.0))
    s.reserve(TERRACE)
    for k, (z0, z1, top) in enumerate(LEVEE_TIERS):
        pieces = carve(rect(-280.0, 280.0, z0, z1), [cut, TERRACE])
        plate(b, pieces, top, 2.0, LEVEE_HI if k % 2 else LEVEE, studs=True, material="grass")
    # the crest road
    for x0, x1 in ((-280.0, FLOODGATE[0] - 2.0), (FLOODGATE[1] + 2.0, TERRACE[0]),
                   (TERRACE[1], 280.0)):
        slab(b, rect(x0, x1, -59.0, -53.0), CREST + 0.3, 0.3, GRAVEL, studs=True)
    # the floodgate: concrete walls lining the cut, the gates swung back
    # against them, the gantry the gates hang from
    for x0, x1 in ((FLOODGATE[0] - 2.0, FLOODGATE[0]), (FLOODGATE[1], FLOODGATE[1] + 2.0)):
        b.box([(x0 + x1) / 2.0, 4.3, -56.0], [2.0, 8.6, 36.0], CONCRETE)
    for x, side in ((FLOODGATE[0] + 0.7, 1), (FLOODGATE[1] - 0.7, -1)):
        b.box([x, LAND_Y + 5.2, -63.0], [1.4, 10.4, 14.0], "#4a5a6a", material="metal")
        for k in range(3):
            b.box([x + side * 0.75, LAND_Y + 2.0 + k * 3.4, -63.0], [0.1, 0.5, 13.0], "#3a4652",
                  collide=False)
    for x in (FLOODGATE[0] - 1.0, FLOODGATE[1] + 1.0):
        b.box([x, 8.6 + 5.0, -50.0], [1.6, 10.0, 1.6], STEEL_DARK, material="metal")
    b.box([(FLOODGATE[0] + FLOODGATE[1]) / 2.0, 19.4, -50.0],
          [FLOODGATE[1] - FLOODGATE[0] + 3.6, 1.6, 1.6], STEEL_DARK, material="metal")
    wall_sign(b, (FLOODGATE[0] + FLOODGATE[1]) / 2.0, 17.6, -50.0 - 0.8 - 0.35, 18.0, 2.0,
              sign_decal("FLOODGATE No. 3", "#f2b01e", "#1b1b1b", 9.0), "z-", "#f2b01e")
    # the high-water gauge on the floodgate wall: the river's record in feet
    gx = FLOODGATE[0] - 1.0
    b.box([gx, 4.3, -74.4], [1.6, 8.6, 0.8], "#f2f2ee")
    for k in range(4):
        b.box([gx, 1.0 + k * 2.0, -74.86], [1.2, 0.2, 0.12], "#1b1b1b", collide=False)
    # the terrace: brick retaining walls, paving on top
    slab(b, TERRACE, CREST - 0.4, CREST - 0.4, BRICK_DARK)
    slab(b, TERRACE, CREST, 0.4, COBBLE, studs=True)
    x0, x1, z0, z1 = TERRACE
    # iron railings along the river edge and the town edge, open at the stairs
    wall(b, "x", z0 + 0.4, 0.8, x0, x1, CREST, CREST + 2.6, IRON, gaps=[(-12.0, 12.0, CREST + 4.0)])
    wall(b, "x", z1 - 0.4, 0.8, x0, x1, CREST, CREST + 2.6, IRON, gaps=[(-12.0, 12.0, CREST + 4.0)])
    # the grand stairs: down to the landing, and down to Front Street
    s.reserve(rect(-12.0, 12.0, -98.0, z0))
    flight(b, "z", -98.0, z0, -12.0, 12.0, LAND_Y, CREST, COBBLE_DARK, fill=0.0)
    s.reserve(rect(-12.0, 12.0, z1, -20.0))
    flight(b, "z", -20.0, z1, -12.0, 12.0, 0.0, CREST, COBBLE_DARK, fill=0.0)
    for x in (-15.0, 15.0):
        _lamp(b, x, -100.0, LAND_Y, 9.0)
    for x in (-60.0, -24.0, 24.0, 60.0):
        _lamp(b, x, z0 + 1.6, CREST, 9.0)
    wall_sign(b, 0.0, CREST - 3.0, z0 - 0.35, 30.0, 2.4,
              sign_decal("BELLE LANDING  EST. 1858", BRICK_DARK, GILT, 12.5), "z-", BRICK_DARK)


# ================================================================ office
def _office(b: Area, s: Surfaces) -> None:
    """The Delta Belle Excursion Co.'s packet office: the ticket windows, the
    waiting room's pews, the captain's portrait -- the safe room."""
    x0, x1, z0, z1 = OFFICE
    y = CREST
    building(b, OFFICE, y, OFFICE_H, CREAM, roof_colour="#3a4a5a", floor_colour=PARQUET,
             doors={"z-": [(-8.0, 8.0, y + 10.0)], "z+": [(-8.0, 8.0, y + 10.0)],
                    "x-": [(-60.0, -50.0, y + 10.0)]},
             windows={"z-": [(-38.0, -14.0, y + 3.6, y + 9.4), (14.0, 38.0, y + 3.6, y + 9.4)],
                      "z+": [(-38.0, -14.0, y + 3.6, y + 9.4), (14.0, 38.0, y + 3.6, y + 9.4)],
                      "x+": [(-62.0, -48.0, y + 3.6, y + 9.4)]},
             glass=True, parapet=2.4, parapet_gaps={"x+": [(-70.0, -63.0)]}, lights=WARM)
    threshold(b, OFFICE, "z-", (-8.0, 8.0), y0=y)
    threshold(b, OFFICE, "z+", (-8.0, 8.0), y0=y)
    threshold(b, OFFICE, "x-", (-60.0, -50.0), y0=y)
    for zz in (z0 - 0.15, z1 + 0.15):
        for a, c in ((x0, -10.0), (10.0, x1)):
            b.box([(a + c) / 2.0, y + 11.6, zz], [c - a, 1.2, 0.3], "#3a6a4a")
    wall_sign(b, 0.0, y + 11.8, z0 - 0.5, 36.0, 2.2,
              sign_decal("DELTA BELLE EXCURSION CO.", "#3a6a4a", GILT, 16.4), "z-", "#3a6a4a")
    wall_sign(b, 0.0, y + 11.8, z1 + 0.5, 24.0, 2.2,
              sign_decal("TICKETS  WAITING ROOM", "#3a6a4a", GILT, 10.9), "z+", "#3a6a4a")
    floor = y + FLOOR
    for z in (-60.0, -51.0):
        for k in range(8):
            x = -35.0 + k * 10.0
            deploy_pad(b, x, z, floor, "#ffb86a", 5.0)
            b.safe_spawn(x, floor + 0.6, z, math.pi)
    # the ticket windows along the town wall, brass grilles over them
    b.box([-27.0, floor + 1.8, -43.6], [26.0, 3.6, 3.2], MAHOGANY)
    for k in range(4):
        b.box([-37.0 + k * 6.6, floor + 5.4, -42.3], [0.3, 3.6, 0.6], GILT, material="metal")
    b.box([-27.0, floor + 7.4, -42.3], [26.0, 0.4, 0.6], GILT, material="metal")
    supply_ammo(b, 24.0, floor, -44.0, "z-")
    supply_med(b, 36.0, floor, -43.3, "z-")
    # the waiting room's pews along the river wall, either side of the door
    for x in (-30.0, -18.0, 18.0, 30.0):
        b.box([x, floor + 1.0, -66.4], [9.0, 2.0, 2.4], MAHOGANY, studs=True)
        b.box([x, floor + 2.6, -67.6], [9.0, 3.2, 0.6], MAHOGANY)
    # Captain Lucius Boone, in oils, watching the door he never walked out of
    px = x0 + 2.0
    b.box([px + 0.06, y + 7.0, -55.0], [0.12, 5.0, 4.0], GILT, collide=False)
    b.box([px + 0.18, y + 7.0, -55.0], [0.12, 4.2, 3.2], "#2a2a3a", collide=False)
    b.box([px + 0.29, y + 7.6, -55.0], [0.1, 1.6, 1.2], "#e8c8a8", collide=False)
    b.box([px + 0.29, y + 8.6, -55.0], [0.1, 0.5, 1.6], "#f2f2ee", collide=False)
    b.box([px + 0.29, y + 5.9, -55.0], [0.1, 1.8, 2.4], BELLE, collide=False)
    wall_sign(b, px + 0.35, y + 4.0, -55.0, 4.0, 0.8,
              sign_decal("CAPT. L. BOONE", "#3a2a1a", GILT, 5.0), "x+", "#3a2a1a")
    # the stair up the east end to the roof, and the bridge onto it
    s.reserve(rect(46.0, 54.0, -70.0, -40.0))
    flight(b, "z", -40.0, -68.0, 46.0, 54.0, y, OFFICE_ROOF, STEEL_DARK, fill=y)
    slab(b, rect(44.0, 46.0, -68.0, -64.0), OFFICE_ROOF, 1.2, STEEL_DARK)
    supply_ammo(b, -30.0, OFFICE_ROOF, -50.0, "z-")
    # the lookout on the roof: a cupola on posts, and the company's flag
    for dx in (-1, 1):
        for dz in (-1, 1):
            b.box([dx * 5.0, OFFICE_ROOF + 3.5, -55.0 + dz * 5.0], [1.0, 7.0, 1.0], BELLE)
    slab(b, rect(-6.0, 6.0, -61.0, -49.0), OFFICE_ROOF + 7.6, 0.6, "#3a6a4a")
    b.cone([0.0, OFFICE_ROOF + 9.7, -55.0], [10.0, 4.2, 10.0], "#3a6a4a", collide=False)
    b.cyl([0.0, OFFICE_ROOF + 13.0, -55.0], [0.5, 3.0, 0.5], GILT, collide=False)
    b.cyl([36.0, OFFICE_ROOF + 9.0, -66.0], [0.7, 18.0, 0.7], "#d8d8d8", material="metal")
    b.sphere([36.0, OFFICE_ROOF + 18.4, -66.0], [1.2, 1.2, 1.2], GILT, collide=False)


# ================================================================= the boat
def _belle(b: Area) -> None:
    """The Delta Belle herself: hull, decks, stairs, rails, stacks, the wheel."""
    hx0, hx1, hz0, hz1 = HULL_R
    # the hull: dark below the deck, the deck in planks, a stepped bow
    for area in (HULL_R, BOW1, BOW2):
        slab(b, area, 1.4, 1.4 - BED_Y, HULL)
        slab(b, area, MAIN, MAIN - 1.4, DECK, studs=True)
    b.box([-60.0, 0.6, hz1 + 0.06], [190.0, 0.4, 0.12], BELLE_RED, collide=False)
    b.box([-60.0, 0.6, hz0 - 0.06], [190.0, 0.4, 0.12], BELLE_RED, collide=False)
    # main deck rails, open at the two gangways and the boarding stair
    wall(b, "x", hz1 - 0.3, 0.6, hx0, hx1, MAIN, MAIN + 2.4, BELLE,
         gaps=[(-158.0, -148.0, MAIN + 3.0), (-46.0, -36.0, MAIN + 3.0)])
    wall(b, "x", hz0 + 0.3, 0.6, hx0, hx1, MAIN, MAIN + 2.4, BELLE,
         gaps=[(26.0, 34.0, MAIN + 3.0)])
    wall(b, "z", hx1 - 0.3, 0.6, hz0 + 0.6, hz1 - 0.6, MAIN, MAIN + 2.4, BELLE)
    for area in (BOW1, BOW2):
        ax0, ax1, az0, az1 = area
        b.box([(ax0 + ax1) / 2.0, MAIN + 1.2, az0 + 0.3], [ax1 - ax0, 2.4, 0.6], BELLE)
        b.box([(ax0 + ax1) / 2.0, MAIN + 1.2, az1 - 0.3], [ax1 - ax0, 2.4, 0.6], BELLE)
    b.box([BOW2[0] + 0.3, MAIN + 1.2, (BOW2[2] + BOW2[3]) / 2.0],
          [0.6, 2.4, BOW2[3] - BOW2[2] - 1.2], BELLE)
    for xx, za, zb in ((BOW1[0], BOW1[2], BOW2[2]), (BOW1[0], BOW2[3], BOW1[3]),
                       (hx0, hz0, BOW1[2]), (hx0, BOW1[3], hz1)):
        lo, hi = za + 0.6, zb - 0.6
        b.box([xx + 0.3, MAIN + 1.2, (lo + hi) / 2.0], [0.6, 2.4, hi - lo], BELLE)
    # the gangways off the landing: steps on the cobbles, a plank over the water
    for gx0, gx1 in ((-158.0, -148.0), (-46.0, -36.0)):
        slab(b, rect(gx0, gx1, hz1, RIVER_N), MAIN, 0.8, WOOD_LIGHT, studs=True)
        flight(b, "z", -106.0, RIVER_N, gx0, gx1, LAND_Y, MAIN, WOOD, fill=LAND_Y)
        for x in (gx0 + 0.3, gx1 - 0.3):
            b.box([x, MAIN + 1.0, (hz1 + RIVER_N) / 2.0], [0.4, 2.0, RIVER_N - hz1 - 0.4], WOOD_DARK)
    # the boarding stair up out of the water at the stern
    flight(b, "z", hz0 - 14.0, hz0, 26.0, 34.0, BED_Y, MAIN, WOOD_DARK, fill=BED_Y)
    # the boiler deck: on the casino's walls and a row of stanchions
    plate(b, carve(BOILER_DECK, [STAIRWELL]), BOILER, 1.0, DECK, studs=True)
    bx0, bx1, bz0, bz1 = BOILER_DECK
    for x in (-118.0, -94.0, -70.0, -46.0, -22.0, 2.0, 22.0):
        for z in (bz0 + 1.4, bz1 - 1.4):
            b.box([x, (MAIN + BOILER - 1.0) / 2.0, z], [1.2, BOILER - 1.0 - MAIN, 1.2], BELLE)
    _trim(b, BOILER_DECK, BOILER - 1.0)
    _rails(b, BOILER_DECK, BOILER, gaps={"x-": [(-157.0, -147.0)], "x+": [(-176.0, -164.0)]})
    # the grand stair up the bow to the boiler deck
    flight(b, "x", -152.0, bx0, -156.0, -148.0, MAIN, BOILER, DECK, fill=MAIN, lights=GILT)
    for z in (-156.4, -147.6):
        b.box([-138.0, (MAIN + BOILER) / 2.0 + 1.6, z], [30.0, 0.5, 0.4], GILT, collide=False,
              r=[0.0, 0.0, 0.46])
    # the stern stairs: main deck to the boiler deck, boiler deck to the texas
    flight(b, "z", -136.0, -164.0, 30.0, 38.0, MAIN, BOILER, DECK, fill=MAIN)
    slab(b, rect(bx1, 38.0, -176.0, -164.0), BOILER, 1.0, DECK, studs=True)
    b.box([38.3, BOILER + 1.3, -170.0], [0.6, 2.6, 12.0], BELLE)
    b.box([33.0, BOILER + 1.3, -176.3], [10.0, 2.6, 0.6], BELLE)
    b.box([37.4, (MAIN + BOILER - 1.0) / 2.0, -175.0], [1.2, BOILER - 1.0 - MAIN, 1.2], BELLE)
    flight(b, "z", -136.0, -160.0, 18.0, 26.0, BOILER, TEXAS, DECK, fill=BOILER)
    # the texas deck: the saloon's roof, its own rails, the landing aft
    slab(b, TEXAS_DECK, TEXAS, 1.0, DECK, studs=True)
    tx0, tx1, tz0, tz1 = TEXAS_DECK
    for x in (-108.0, -84.0, -60.0, -36.0, -12.0, 6.0):
        for z in (tz0 + 1.0, tz1 - 1.0):
            b.box([x, (BOILER + TEXAS - 1.0) / 2.0, z], [1.0, TEXAS - 1.0 - BOILER, 1.0], BELLE)
    _trim(b, TEXAS_DECK, TEXAS - 1.0)
    lx0, lx1, lz0, lz1 = TEXAS_LANDING
    slab(b, TEXAS_LANDING, TEXAS, 1.0, DECK, studs=True)
    b.box([lx1 + 0.3, TEXAS + 1.3, (lz0 + lz1) / 2.0], [0.6, 2.6, lz1 - lz0], BELLE)
    b.box([(lx0 + lx1) / 2.0, TEXAS + 1.3, lz0 - 0.3], [lx1 - lx0, 2.6, 0.6], BELLE)
    b.box([lx1 - 0.6, (BOILER + TEXAS - 1.0) / 2.0, lz0 + 0.6], [1.0, TEXAS - 1.0 - BOILER, 1.0], BELLE)
    _rails(b, TEXAS_DECK, TEXAS, gaps={"x+": [(lz0, lz1)]})
    # the texas cabin, its roof the hurricane deck, the pilothouse on that
    building(b, CABIN, TEXAS, HURRICANE - 1.0 - TEXAS, BELLE, roof=False,
             doors={"x+": [(-156.0, -148.0, TEXAS + 8.0)], "x-": [(-156.0, -148.0, TEXAS + 8.0)]},
             windows={"z-": [(-90.0, -70.0, TEXAS + 2.4, TEXAS + 5.6),
                             (-60.0, -24.0, TEXAS + 2.4, TEXAS + 5.6)],
                      "z+": [(-90.0, -70.0, TEXAS + 2.4, TEXAS + 5.6),
                             (-60.0, -24.0, TEXAS + 2.4, TEXAS + 5.6)]},
             glass=True, lights="")
    threshold(b, CABIN, "x+", (-156.0, -148.0), y0=TEXAS)
    threshold(b, CABIN, "x-", (-156.0, -148.0), y0=TEXAS)
    slab(b, HURRICANE_DECK, HURRICANE, 1.0, DECK, studs=True)
    for x in (-80.0, -56.0, -32.0):
        strip_light(b, x, -152.0, HURRICANE - 1.0, 8.0, "x", WARM)
    _trim(b, HURRICANE_DECK, HURRICANE - 1.0)
    _rails(b, HURRICANE_DECK, HURRICANE, h=1.2, gaps={"x+": [(-155.0, -145.0)]})
    for (px, pz) in ((-99.0, -159.0), (-99.0, -145.0), (-11.0, -159.0), (-11.0, -145.0)):
        b.box([px, (TEXAS + HURRICANE - 1.0) / 2.0, pz], [1.0, HURRICANE - 1.0 - TEXAS, 1.0], BELLE)
    flight(b, "x", 2.0, HURRICANE_DECK[1], -155.0, -145.0, TEXAS, HURRICANE, DECK, fill=TEXAS)
    building(b, PILOT, HURRICANE, 10.0, BELLE, roof_colour=BELLE_RED, roof_t=1.2,
             floor_colour=PARQUET, doors={"x+": [(-155.0, -149.0, HURRICANE + 7.0)]},
             windows={"z-": [(-94.0, -84.0, HURRICANE + 3.0, HURRICANE + 7.0)],
                      "z+": [(-94.0, -84.0, HURRICANE + 3.0, HURRICANE + 7.0)],
                      "x-": [(-156.0, -148.0, HURRICANE + 3.0, HURRICANE + 7.0)]},
             glass=True, lights=WARM)
    threshold(b, PILOT, "x+", (-155.0, -149.0), y0=HURRICANE)
    proof = HURRICANE + 10.0 + 1.2
    b.box([-89.0, proof + 0.8, -152.0], [6.0, 1.6, 6.0], BELLE_RED)
    board_letters(b, -89.0, proof + 0.8, PILOT[3] - 0.6, "BELLE", 1.6, GILT, BELLE_RED,
                  facing="z+", solid=True, depth=0.3)
    # her name in letters along the texas deck's rails, both sides
    board_letters(b, -50.0, TEXAS + 2.6 + 1.6, tz1 - 0.45, "DELTA BELLE", 3.2, BELLE, BELLE_RED,
                  facing="z+", solid=True, depth=0.3)
    board_letters(b, -50.0, TEXAS + 2.6 + 1.6, tz0 + 0.45, "DELTA BELLE", 3.2, BELLE, BELLE_RED,
                  facing="z-", solid=True, depth=0.3)
    # the stacks, the crossbar between them with her monogram, the crowns
    for sx, sz in STACKS:
        b.cyl([sx, (TEXAS + STACK_TOP) / 2.0, sz], [6.0, STACK_TOP - TEXAS, 6.0], STACK)
        b.cyl([sx, TEXAS + 1.2, sz], [7.4, 2.4, 7.4], GILT)
        for k in range(8):
            a = k * math.pi / 4.0
            b.box([sx + math.cos(a) * 3.4, STACK_TOP + 1.6, sz + math.sin(a) * 3.4], [1.2, 3.2, 1.2],
                  GILT, collide=False)
        b.cyl([sx, STACK_TOP - 3.0, sz], [7.8, 0.8, 7.8], GILT, collide=False)
    b.box([-106.0, 66.0, -152.0], [1.0, 1.0, 10.0], GILT, collide=False)
    b.box([-106.0, 62.5, -152.0], [9.6, 6.0, 1.4], BELLE_RED, collide=False,
          decal=sign_decal("DB", BELLE_RED, GILT, 1.6), r=[0.0, -math.pi / 2.0, 0.0])
    # the sternwheel's outriggers out over the water, the frame over the
    # wheel and her name board on it; the wheel itself turns (a rig)
    wx, wy, wz = WHEEL_C
    for z in (hz0 + 1.6, hz1 - 1.6):
        b.box([(hx1 + 72.0) / 2.0, wy, z], [72.0 - hx1, 3.0, 3.0], WOOD_DARK)
        b.box([70.0, (wy + 1.5 + 22.0) / 2.0, z], [1.4, 22.0 - wy - 1.5, 1.4], WOOD_DARK)
    b.box([70.0, 22.6, -152.0], [1.4, 1.2, hz1 - hz0 - 1.8], WOOD_DARK, collide=False)
    b.box([70.0, 20.0, -152.0], [40.0, 4.0, 0.8], BELLE, collide=False,
          decal=sign_decal("DELTA BELLE  NEW HARROW", BELLE, BELLE_RED, 10.0), r=[0.0, math.pi / 2.0, 0.0])
    # the bow's jackstaff, the capstans, the stage derrick
    b.cyl([BOW2[0] + 2.0, MAIN + 6.0, -152.0], [0.6, 12.0, 0.6], BELLE)
    for z in (-160.0, -144.0):
        b.cyl([-166.0, MAIN + 1.4, z], [2.6, 2.8, 2.6], STEEL_DARK, material="metal")
        b.cyl([-166.0, MAIN + 3.0, z], [3.2, 0.4, 3.2], STEEL_DARK, material="metal", collide=False)
    b.cyl([-142.0, MAIN + 11.0, -134.0], [1.2, 22.0, 1.2], WOOD_DARK)
    b.box([-150.0, MAIN + 19.0, -130.0], [1.0, 1.0, 12.0], WOOD_DARK, collide=False,
          r=[0.6, 0.6, 0.0])
    # life rings on the rails
    for x in (-130.0, -90.0, -10.0, 20.0):
        b.cyl([x, MAIN + 1.6, hz1 + 0.1], [2.0, 0.4, 2.0], "#f24a2a", collide=False,
              r=[math.pi / 2.0, 0.0, 0.0])
    # the bell on its yoke between the stacks
    for z in (-154.4, -149.6):
        b.box([-104.0, TEXAS + 2.4, z], [0.8, 4.8, 0.8], GILT)
    b.box([-104.0, TEXAS + 5.2, -152.0], [0.8, 0.8, 5.6], GILT)
    # the calliope on the hurricane deck: the brass whistles on their chest
    cx, cz = CALLIOPE
    b.box([cx, HURRICANE + 1.2, cz], [6.0, 2.4, 3.2], BELLE_RED, studs=True)
    for k in range(8):
        h = 1.2 + k * 0.24
        b.cyl([cx - 2.6 + k * 0.74, HURRICANE + 2.4 + h / 2.0, cz], [0.5, h, 0.5],
              GILT, material="metal", collide=False)
    b.box([cx, HURRICANE + 1.2, cz + 1.66], [4.6, 0.5, 0.12], "#f2f2ee", collide=False)
    b.set_lure(cx, HURRICANE, cz + 4.0, "the steam calliope", "Play the calliope",
               "ll_riverboat_calliope", (-60.0, LAND_Y, -96.0))
    supply_ammo(b, -60.0, HURRICANE, -150.0, "z+")
    barrel_spot(b, -168.0, MAIN, -152.0)
    barrel_spot(b, 27.0, MAIN, -132.0)


def _belle_interiors(b: Area) -> None:
    """The casino on the main deck, the grand saloon above it, the texas
    cabins; the stair between the first two up through the casino floor."""
    # ---- the casino
    building(b, CASINO, MAIN, BOILER - 1.0 - MAIN, BELLE_SHADE, roof=False, floor_colour=CARPET,
             doors={"x-": [(-158.0, -146.0, MAIN + 10.0)], "x+": [(-158.0, -146.0, MAIN + 10.0)],
                    "z+": [(-48.0, -36.0, MAIN + 10.0)], "z-": [(-48.0, -36.0, MAIN + 10.0)]},
             windows={"z+": [(-108.0, -84.0, MAIN + 3.6, MAIN + 9.6),
                             (-76.0, -56.0, MAIN + 3.6, MAIN + 9.6),
                             (-26.0, 16.0, MAIN + 3.6, MAIN + 9.6)],
                      "z-": [(-108.0, -84.0, MAIN + 3.6, MAIN + 9.6),
                             (-76.0, -56.0, MAIN + 3.6, MAIN + 9.6),
                             (-26.0, 16.0, MAIN + 3.6, MAIN + 9.6)]},
             glass=True, lights="")
    for side, span in (("x-", (-158.0, -146.0)), ("x+", (-158.0, -146.0)),
                       ("z+", (-48.0, -36.0)), ("z-", (-48.0, -36.0))):
        threshold(b, CASINO, side, span, y0=MAIN)
    ceiling = BOILER - 1.0
    for x in (-100.0, -70.0, -50.0, 6.0):
        for z in (-160.0, -144.0):
            strip_light(b, x, z, ceiling, 8.0, "x", "#ffd8a0")
    floor = MAIN + FLOOR
    # the slot machines along both walls, lit
    for z, face in ((-139.4, -1), (-164.6, 1)):
        for x0, n in ((-106.0, 9), (-72.0, 7)):
            for k in range(n):
                x = x0 + k * 3.2
                b.box([x, floor + 2.6, z], [2.6, 5.2, 2.6], "#3a3a44", material="metal")
                b.box([x, floor + 3.6, z + face * 1.34], [2.0, 1.6, 0.08], "#6af2ff",
                      material="neon", collide=False)
                b.box([x, floor + 5.6, z], [2.4, 0.8, 2.2], GILT)
    # roulette and blackjack down the middle
    for x in (-96.0, -60.0):
        b.box([x, floor + 1.5, -152.0], [10.0, 3.0, 6.0], FELT)
        b.box([x, floor + 3.05, -152.0], [10.6, 0.1, 6.6], MAHOGANY)
    for z in (-145.0, -159.0):
        b.cyl([-78.0, floor + 1.5, z], [6.0, 3.0, 6.0], FELT)
        b.cyl([-78.0, floor + 3.05, z], [6.4, 0.1, 6.4], MAHOGANY)
    # the bar along the river wall at the stern end
    b.box([7.0, floor + 1.8, -140.6], [22.0, 3.6, 2.4], MAHOGANY)
    for k in range(8):
        b.box([-2.0 + k * 2.6, floor + 4.2, -140.6], [0.5, 1.2, 0.5],
              ["#3a8a4a", "#a83a2a", "#c8a83a", "#e8e8e8"][k % 4], collide=False)
    # the cashier's cage at the stern end
    b.box([16.0, floor + 1.8, -158.0], [12.0, 3.6, 2.0], MAHOGANY)
    for k in range(7):
        b.box([10.6 + k * 1.8, floor + 6.0, -158.0], [0.2, 4.8, 0.2], GILT, material="metal",
              collide=False)
    b.box([16.0, floor + 8.5, -158.0], [12.0, 0.2, 0.3], GILT)
    wall_sign(b, 16.0, floor + 10.0, -158.65, 10.0, 1.4, sign_decal("CASHIER", MAHOGANY, GILT, 7.1),
              "z+", MAHOGANY)
    supply_ammo(b, 17.0, floor, -163.0, "z+")
    # the stair up through the casino floor into the grand saloon
    flight(b, "x", STAIRWELL[0], STAIRWELL[1], STAIRWELL[2], STAIRWELL[3], MAIN, BOILER,
           CARPET, fill=MAIN)
    # ---- the grand saloon
    building(b, SALOON, BOILER, TEXAS - 1.0 - BOILER, BELLE, roof=False, floor_colour=PARQUET,
             doors={"x-": [(-158.0, -146.0, BOILER + 9.0)], "x+": [(-158.0, -146.0, BOILER + 9.0)],
                    "z+": [(-62.0, -50.0, BOILER + 9.0)], "z-": [(-62.0, -50.0, BOILER + 9.0)]},
             windows={"z+": [(-104.0, -70.0, BOILER + 2.6, BOILER + 9.0),
                             (-42.0, 4.0, BOILER + 2.6, BOILER + 9.0)],
                      "z-": [(-104.0, -70.0, BOILER + 2.6, BOILER + 9.0),
                             (-42.0, 4.0, BOILER + 2.6, BOILER + 9.0)]},
             glass=True, lights="")
    for side, span in (("x-", (-158.0, -146.0)), ("x+", (-158.0, -146.0)),
                       ("z+", (-62.0, -50.0)), ("z-", (-62.0, -50.0))):
        threshold(b, SALOON, side, span, y0=BOILER)
    sfloor = BOILER + FLOOR
    # the stairwell's rail, open at the top of the stair
    for z in (STAIRWELL[2] - 0.4, STAIRWELL[3] + 0.4):
        b.box([(STAIRWELL[0] + STAIRWELL[1]) / 2.0 - 0.4, BOILER + 1.3, z],
              [STAIRWELL[1] - STAIRWELL[0] + 0.8, 2.6, 0.8], GILT)
    b.box([STAIRWELL[0] - 0.4, BOILER + 1.3, (STAIRWELL[2] + STAIRWELL[3]) / 2.0],
          [0.8, 2.6, STAIRWELL[3] - STAIRWELL[2]], GILT)
    # the bandstand at the forward end: the piano, the drums, the bass
    slab(b, rect(-110.0, -96.0, -160.0, -144.0), BOILER + 1.8, 1.8 - FLOOR, MAHOGANY, studs=True)
    stage = BOILER + 1.8
    b.box([-104.0, stage + 1.6, -157.0], [6.0, 3.2, 2.6], "#1a1a1e")
    b.box([-104.0, stage + 3.25, -156.0], [5.6, 0.1, 0.8], "#f2f2ee", collide=False)
    b.cyl([-101.0, stage + 1.0, -148.0], [3.0, 2.0, 3.0], BELLE_RED)
    b.cyl([-104.0, stage + 0.7, -146.6], [1.8, 1.4, 1.8], "#c8c8c8", material="metal")
    b.box([-106.0, stage + 3.0, -151.0], [1.2, 6.0, 1.8], "#6a3a1a")
    # the dance floor, checkered
    for i in range(6):
        for j in range(2):
            if (i + j) % 2:
                continue
            b.box([-80.0 + i * 6.0 + 3.0, sfloor + 0.03, -158.0 + j * 6.0 + 3.0], [6.0, 0.06, 6.0],
                  PARQUET_DARK, collide=False)
    # round tables, white cloths, along both sides
    for x in (-88.0, -72.0, -48.0, -24.0, -4.0):
        for z in (-161.0, -143.0):
            b.cyl([x, sfloor + 1.3, z], [4.6, 2.6, 4.6], "#f2f2ee")
            b.cyl([x, sfloor + 2.7, z], [0.5, 0.4, 0.5], GILT, collide=False)
    supply_med(b, 2.0, sfloor, -162.6, "z+")
    # ---- the texas cabins: bunks along the river side, the captain's desk
    tfloor = TEXAS + FLOOR
    for x in (-86.0, -74.0, -62.0, -50.0, -38.0, -26.0):
        b.box([x, tfloor + 1.0, -154.8], [7.0, 2.0, 2.4], "#e8e2d4", studs=True)
    b.box([-92.0, tfloor + 1.6, -150.2], [3.0, 3.2, 4.0], MAHOGANY)
    b.box([-92.0, tfloor + 3.25, -150.2], [2.6, 0.1, 3.4], "#e8dcc0", collide=False)
    # ---- the pilothouse: the wheel's well and the telegraph
    pfloor = HURRICANE + FLOOR
    b.box([-92.0, pfloor + 1.0, -152.0], [2.4, 2.0, 6.0], MAHOGANY)
    b.box([-86.0, pfloor + 1.8, -155.0], [1.0, 3.6, 1.0], GILT, material="metal")


# ================================================================ barges
def _barges(b: Area) -> None:
    """Four coal barges lashed two by two along the landing, and the towboat
    that pushes them, white and three storeys high."""
    for k, area in enumerate(BARGES):
        x0, x1, z0, z1 = area
        slab(b, area, 1.0, 1.0 - BED_Y, "#5a3226" if k % 2 else "#4a2a22")
        # the coaming round the hold, the coal heaped up inside it
        room_walls(b, area, 1.4, 1.0, 2.8, "#3a2a24")
        inner = rect(x0 + 1.4, x1 - 1.4, z0 + 1.4, z1 - 1.4)
        tiers = [[rect(inner[0] + 6.0 * j, inner[1] - 6.0 * j, inner[2] + 3.0 * j, inner[3] - 3.0 * j)]
                 for j in range(1, 4)]
        tier_stack(b, tiers, 1.0, [1.8, 1.8, 1.6], ["#222226", "#2a2a2e", "#1e1e22"])
    for area, face in ((BARGES[0], "z+"), (BARGES[2], "z-"), (BARGES[3], "z-")):
        x0, x1, z0, z1 = area
        zz = z1 + 0.35 if face == "z+" else z0 - 0.35
        wall_sign(b, (x0 + x1) / 2.0 + 10.0, 1.2, zz, 20.0, 1.4,
                  sign_decal("HARROW COAL & TOW", "#4a2a22", "#d8d0c0", 14.3), face, "#4a2a22")
    # the gangplank off the landing onto the near barge
    slab(b, rect(126.0, 136.0, BARGES[0][3], RIVER_N), 2.8, 0.6, WOOD_LIGHT, studs=True)
    flight(b, "z", -108.0, RIVER_N, 126.0, 136.0, LAND_Y, 2.8, WOOD, fill=LAND_Y)
    barrel_spot(b, 138.0, 6.2, -132.0)
    # the towboat: push knees at the bow, the cabin, its roof, the pilothouse
    x0, x1, z0, z1 = TOWBOAT
    slab(b, TOWBOAT, 2.4, 2.4 - BED_Y, "#2a2a2e")
    slab(b, TOWBOAT, 3.0, 0.6, "#8a2a24", studs=True)
    for z in (z0 + 4.0, z1 - 4.0):
        b.box([x0 + 1.2, 3.0 + 4.0, z], [2.4, 8.0, 3.0], "#2a2a2e")
    deck1 = rect(228.0, 252.0, -160.0, -132.0)
    building(b, deck1, 3.0, 9.0, "#f2f2ee", roof_colour="#d8d8d0", floor_colour="#8a8478",
             doors={"x+": [(-150.0, -142.0, 10.0)], "x-": [(-150.0, -142.0, 10.0)]},
             windows={"z-": [(232.0, 248.0, 6.0, 10.0)]}, glass=True, lights=WARM)
    threshold(b, deck1, "x+", (-150.0, -142.0), y0=3.0)
    threshold(b, deck1, "x-", (-150.0, -142.0), y0=3.0)
    roof1 = 3.0 + 9.0 + 1.2
    flight(b, "x", 252.0, 228.0, -132.0, -126.0, 3.0, roof1, STEEL_DARK, fill=3.0)
    _rails(b, deck1, roof1, colour="#d8d8d0", h=2.4, gaps={"z+": [(228.0, 234.0)]})
    pilot = rect(234.0, 248.0, -154.0, -140.0)
    building(b, pilot, roof1, 8.0, "#f2f2ee", roof_colour="#2a2a2e", floor_colour="#6a6458",
             doors={"z+": [(238.0, 244.0, roof1 + 7.0)]},
             windows={"z-": [(236.0, 246.0, roof1 + 3.0, roof1 + 6.8)],
                      "x-": [(-152.0, -142.0, roof1 + 3.0, roof1 + 6.8)],
                      "x+": [(-152.0, -142.0, roof1 + 3.0, roof1 + 6.8)]},
             glass=True, lights="#cfe8ff")
    threshold(b, pilot, "z+", (238.0, 244.0), y0=roof1)
    supply_ammo(b, 241.0, roof1 + FLOOR, -149.0, "z+")
    for z in (-158.0, -134.0):
        b.cyl([250.0, roof1 + 6.0, z], [2.4, 12.0, 2.4], "#2a2a2e")
        b.cyl([250.0, roof1 + 11.0, z], [2.6, 1.2, 2.6], "#c8382a", collide=False)
    b.box([241.0, roof1 + 8.0 + 1.2 + 1.2, -147.0], [1.0, 2.4, 1.0], STEEL_DARK, material="metal")
    wall_sign(b, 240.0, 8.0, z0 - 0.35, 16.0, 1.8, sign_decal("MISS LUCILLE", "#f2f2ee", "#8a2a24", 8.9),
              "z-", "#f2f2ee")


# ================================================================= ferry
def _ferry(b: Area) -> None:
    """The car ferry at the foot of the ferry road: a flat deck on its cable,
    three cars that never got across, the pilot's box on one side."""
    x0, x1, z0, z1 = FERRY
    slab(b, FERRY, 1.2, 1.2 - BED_Y, "#3a3e42")
    slab(b, rect(x0 + 1.0, x1 - 1.0, z0 + 1.0, z1 - 1.0), 1.4, 0.2, "#6a6a62", studs=True)
    for x in (x0 + 0.4, x1 - 0.4):
        b.box([x, 1.2 + 1.2, (z0 + z1) / 2.0], [0.8, 2.4, z1 - z0], "#c8b02a")
    b.box([(x0 + x1) / 2.0, 1.2 + 1.2, z0 + 0.4], [x1 - x0 - 1.6, 2.4, 0.8], "#c8b02a")
    # the apron down onto the shelf, up onto the landing
    slab(b, rect(x0 + 2.0, x1 - 2.0, z1, RIVER_N), 0.9, 0.5, STEEL_DARK, studs=True)
    for k, z in enumerate((-160.0, -146.0, -132.0)):
        car(b, -242.0, z, "z", ["#3a5a8a", "#c8a83a", "#8a2a24"][k], length=11.0, y=1.4)
    px0, px1 = x1 - 6.8, x1 - 1.8
    pz0, pz1 = -168.0, -158.0
    b.box([(px0 + px1) / 2.0, 1.4 + 4.0, (pz0 + pz1) / 2.0], [px1 - px0, 8.0, pz1 - pz0], "#f2f2ee")
    b.box([(px0 + px1) / 2.0, 1.4 + 6.0, pz1 + 0.06], [3.6, 2.0, 0.12], GLASS,
          collide=False, material="glass", alpha=0.5)
    b.box([(px0 + px1) / 2.0, 1.4 + 8.4, (pz0 + pz1) / 2.0], [px1 - px0 + 0.6, 0.8, pz1 - pz0 + 0.6],
          "#c8b02a")
    wall_sign(b, -240.0, 3.0, z0 - 0.35, 14.0, 1.6,
              sign_decal("HARROW FERRY  CARS $1", "#c8b02a", "#1b1b1b", 8.7), "z-", "#c8b02a")
    # the cable posts on either bank (the cable is a rig)
    for z, y in ((-100.0, LAND_Y), (RIVER_S - 10.0, 0.0)):
        b.box([-222.0, y + 6.0, z], [2.4, 12.0, 2.4], WOOD_DARK)
        b.box([-222.0, y + 12.4, z], [3.0, 0.8, 3.0], STEEL_DARK)
    barrel_spot(b, -216.0, LAND_Y, -108.0)


# ============================================================== far bank
def _far_bank(b: Area, rng: random.Random) -> None:
    """Willow Bar across the river: mud and willows, the fishing camp, the
    duck blind on its legs, the ferry's far landing, and the old wreck."""
    for (cx, cz, rx, rz) in ((-220.0, -258.0, 30.0, 18.0), (-30.0, -262.0, 30.0, 14.0),
                             (60.0, -258.0, 26.0, 16.0), (230.0, -256.0, 30.0, 18.0)):
        top = mound(b, cx, cz, rx, rz, 3, 1.6, ["#5a7a3a", "#557236", "#5f8040"])
        _willow(b, cx, cz, top, rng.uniform(1.0, 1.3))
    for (x, z) in ((-262.0, -236.0), (-150.0, -238.0), (-136.0, -270.0), (10.0, -240.0),
                   (110.0, -266.0), (190.0, -234.0), (264.0, -232.0), (-50.0, -236.0)):
        _willow(b, x, z, 0.0, rng.uniform(1.0, 1.2))
    # the ferry's far landing: a ramp up out of the water, the toll shed
    shed = rect(-226.0, -214.0, -246.0, -236.0)
    building(b, shed, 0.0, 8.0, "#c8b02a", roof_colour="#3a3a3a", floor_colour="#8a8478",
             doors={"x-": [(-244.0, -238.0, 7.0)]}, windows={"z+": [(-224.0, -216.0, 3.4, 6.4)]},
             glass=True, lights=WARM)
    threshold(b, shed, "x-", (-244.0, -238.0))
    # the fishing camp: a canvas tent, the trailer, a fire, the boat on its trailer
    tent(b, rect(-110.0, -94.0, -262.0, -248.0), 7.0, "#6a7a4a",
         doors={"z+": [(-106.0, -98.0, 6.0)]})
    b.box([-74.0, 0.5, -256.0], [6.0, 1.0, 12.0], "#2a2a2e")
    b.box([-74.0, 4.5, -256.0], [8.0, 7.0, 16.0], "#d8d0c0", studs=True)
    b.box([-74.0, 4.6, -264.06], [5.0, 1.6, 0.12], "#3a6aa8", collide=False)
    for k in range(5):
        a = k * 1.256
        b.box([-88.0 + math.cos(a) * 2.2, 0.4, -238.0 + math.sin(a) * 2.2], [1.2, 0.8, 1.2],
              "#6a6a6a")
    b.box([-92.0, 1.2, -230.0], [8.0, 0.6, 4.0], WOOD_LIGHT, studs=True)
    for dz in (-2.4, 2.4):
        b.box([-92.0, 0.6, -230.0 + dz], [8.0, 0.4, 1.2], WOOD_LIGHT)
    b.box([-92.0, 0.45, -230.0], [1.0, 0.9, 3.0], WOOD_DARK)
    b.box([-124.0, 0.25, -240.0], [3.0, 0.5, 12.0], "#2a2a2e")
    b.box([-124.0, 1.6, -240.0], [5.0, 2.2, 14.0], "#3a7a8a", studs=True)
    supply_med(b, -112.0, 0.0, -243.0, "z+")
    barrel_spot(b, -80.0, 0.0, -240.0)
    # the duck blind: a hide on four legs, a stair up, grass on its roof
    dx, dz = 150.0, -248.0
    top = 12.0
    for ox in (-5.4, 5.4):
        for oz in (-5.4, 5.4):
            b.box([dx + ox, top / 2.0, dz + oz], [1.2, top, 1.2], WOOD_DARK)
    blind = rect(dx - 6.0, dx + 6.0, dz - 6.0, dz + 6.0)
    slab(b, blind, top + 0.8, 0.8, WOOD, studs=True)
    room_walls(b, blind, 0.8, top + 0.8, top + 4.2, "#8a7a4a",
               doors={"z+": [(dx - 3.0, dx + 3.0, top + 6.0)]})
    for ox in (-5.6, 5.6):
        for oz in (-5.6, 5.6):
            b.box([dx + ox, top + 4.2 + 1.5, dz + oz], [0.8, 3.0, 0.8], WOOD_DARK)
    slab(b, rect(dx - 7.0, dx + 7.0, dz - 7.0, dz + 7.0), top + 7.7, 0.5, "#9a9a5a")
    flight(b, "z", dz + 6.0 + 18.0, dz + 6.0, dx - 3.0, dx + 3.0, 0.0, top + 0.8, WOOD, fill=0.0)
    supply_ammo(b, dx, top + 0.8, dz - 2.6, "z+")
    # the towhead: a sandbar in the river with willows on it
    tier_stack(b, [[TOWHEAD], [rect(TOWHEAD[0] + 6.0, TOWHEAD[1] - 6.0, TOWHEAD[2] + 3.0, TOWHEAD[3] - 3.0)],
                   [rect(TOWHEAD[0] + 14.0, TOWHEAD[1] - 14.0, TOWHEAD[2] + 6.0, TOWHEAD[3] - 6.0)]],
               BED_Y, [2.0, 1.8, 1.2], [SAND, "#bca46e", "#8aa050"])
    _willow(b, -184.0, -204.0, BED_Y + 5.0, 1.0)
    _willow(b, -170.0, -202.0, BED_Y + 5.0, 0.9)
    # the wreck of the Ida Mae: burned to the waterline in 1899 and never raised
    x0, x1, z0, z1 = WRECK
    slab(b, WRECK, 0.4, 0.4 - BED_Y, "#2a2220")
    for (a, c) in ((x0, x0 + 18.0), (x0 + 30.0, x0 + 46.0), (x0 + 58.0, x1)):
        slab(b, rect(a, c, z0, z1), 1.6, 1.2, "#3a2e28", studs=True)
    for (px, pz, h) in ((x0 + 6.0, z0 + 2.0, 9.0), (x0 + 22.0, z1 - 2.0, 6.0), (x0 + 40.0, z0 + 2.0, 11.0),
                        (x0 + 54.0, z1 - 2.0, 7.0), (x1 - 6.0, z0 + 2.0, 8.0)):
        base = 1.6 if (x0 <= px <= x0 + 18.0 or x0 + 30.0 <= px <= x0 + 46.0 or px >= x0 + 58.0) else 0.4
        b.box([px, base + h / 2.0, pz], [1.2, h, 1.2], "#1e1a18")
    b.box([x0 + 52.0, 0.4 + 1.4, (z0 + z1) / 2.0], [10.0, 2.8, 3.0], "#1e1a18")
    for z in (z0 + 2.0, z1 - 2.0):
        b.box([x1 + 1.0, (BED_Y + 10.0) / 2.0, z], [1.2, 10.0 - BED_Y, 1.2], "#2a2220")
    for k in range(6):
        a = k * math.pi / 3.0 + 0.3
        b.box([x1 + 1.0, 6.0 + math.sin(a) * 4.6, (z0 + z1) / 2.0 + math.cos(a) * 4.6], [0.6, 5.0, 0.6],
              "#2a2220", collide=False, r=[a, 0.0, 0.0])
    wall_sign(b, x0 + 10.0, 0.0, z1 + 0.35, 8.0, 1.2, sign_decal("IDA MAE 1899", "#2a2220", "#c8b088", 6.7),
              "z+", "#2a2220")


# ================================================================ landing
def _landing(b: Area, s: Surfaces) -> None:
    """Belle Landing: cobbles from the levee to the water, freight waiting
    for a boat that is not going anywhere, the steam derrick, bollards."""
    # the ferry road across the landing (laid first, so the cobbles fit round it)
    s.lay(rect(FLOODGATE[0], FLOODGATE[1], RIVER_N, -74.0), LAND_Y, ASPHALT)
    # freight on the cobbles: bale stacks, crates, barrels
    _bale_stack(b, -110.0, -102.0, LAND_Y, [4, 3, 1])
    _bale_stack(b, 70.0, -104.0, LAND_Y, [3, 2])
    _bale_stack(b, -196.0, -100.0, LAND_Y, [3, 2, 1])
    _bale_stack(b, 190.0, -100.0, LAND_Y, [4, 2])
    for (x, z) in ((-80.0, -90.0), (-74.0, -90.0), (96.0, -88.0), (240.0, -92.0)):
        crate(b, x, LAND_Y, z, 5.0, WOOD)
    crate(b, -77.0, LAND_Y + 5.0, -90.0, 4.0, WOOD_LIGHT)
    for (x, z) in ((-136.0, -86.0), (-132.6, -86.0), (110.0, -102.0), (220.0, -104.0)):
        b.cyl([x, LAND_Y + 2.0, z], [2.8, 4.0, 2.8], "#6a4a2a")
    # bollards along the water's edge
    x = -270.0
    while x < 270.0:
        if not any(a - 3.0 < x < c + 3.0 for a, c in ((-160.0, -146.0), (-48.0, -34.0),
                                                      (124.0, 138.0), (-256.0, -212.0),
                                                      (-14.0, 14.0))):
            bollard(b, x, RIVER_N + 2.0, LAND_Y)
        x += 20.0
    # the steam derrick that swings the freight aboard (its boom is a rig)
    dx, dz = -84.0, -106.0
    b.box([dx, LAND_Y + 1.5, dz], [8.0, 3.0, 8.0], CONCRETE)
    b.box([dx, LAND_Y + 6.0, dz], [5.0, 6.0, 5.0], "#5a5f66", material="metal")
    b.cyl([dx, LAND_Y + 16.0, dz], [1.4, 14.0, 1.4], STEEL_DARK, material="metal")
    b.cyl([dx + 1.6, LAND_Y + 10.5, dz + 1.6], [1.0, 3.0, 1.0], "#2a2a2e")
    # the ticket kiosk, the tamale cart
    kiosk = rect(20.0, 30.0, -108.0, -100.0)
    s.reserve(kiosk)
    building(b, kiosk, LAND_Y, 8.0, BELLE, roof_colour=BELLE_RED, floor_colour="#8a7a62",
             doors={"z+": [(22.0, 28.0, LAND_Y + 7.0)]},
             windows={"z-": [(22.0, 28.0, LAND_Y + 3.4, LAND_Y + 6.4)]}, glass=True, lights=WARM)
    threshold(b, kiosk, "z+", (22.0, 28.0), y0=LAND_Y)
    b.box([-30.0, LAND_Y + 1.8, -88.0], [3.0, 3.6, 6.0], "#c8382a", studs=True)
    b.box([-30.0, LAND_Y + 3.8, -88.0], [3.4, 0.4, 6.4], "#f2e8c8")
    for dz2 in (-2.6, 2.6):
        b.box([-30.0, LAND_Y + 5.0, -88.0 + dz2], [0.3, 2.0, 0.3], STEEL)
    b.box([-30.0, LAND_Y + 6.15, -88.0], [3.6, 0.3, 6.0], "#f2e8c8")
    # benches and the river gauge
    for x in (-60.0, 50.0, 160.0):
        bench(b, x, -84.0, "x", WOOD_LIGHT, y=LAND_Y)
    b.box([100.0, LAND_Y + 7.0, RIVER_N + 3.0], [1.2, 14.0, 1.2], "#f2f2ee")
    for k in range(6):
        b.box([100.0, LAND_Y + 1.5 + k * 2.2, RIVER_N + 3.66], [1.0, 0.16, 0.12], "#1b1b1b",
              collide=False)
    b.box([100.0, LAND_Y + 13.2, RIVER_N + 3.66], [1.0, 0.4, 0.12], "#c42b20", collide=False)
    # the cobbles themselves, round everything set down on them
    s.lay(rect(-280.0, 280.0, RIVER_N, -74.0), LAND_Y, COBBLE, studs=True)
    for k, x in enumerate((-266.0, -180.0, -104.0, -40.0, 40.0, 104.0, 180.0, 266.0)):
        _lamp(b, x, -88.0 if abs(x) < 70.0 else -80.0, LAND_Y, 10.0)
    barrel_spot(b, -130.0, LAND_Y, -94.0)
    barrel_spot(b, 140.0, LAND_Y, -88.0)
    supply_ammo(b, 230.0, LAND_Y, -82.0, "z-")


# ================================================================== town
def _hotel(b: Area, s: Surfaces) -> None:
    """The Planters Hotel: two storeys in faded pink, the iron-lace gallery
    out over the sidewalk, the lobby, the stair, the rooms upstairs."""
    x0, x1, z0, z1 = HOTEL
    s.reserve(HOTEL)
    up = 15.0
    well = rect(-218.0, -190.0, 42.0, 50.0)
    building(b, HOTEL, 0.0, 14.0, SALMON, roof_colour="#7a5a4a", roof_t=1.0, floor_colour=PARQUET,
             doors={"z-": [(-190.0, -178.0, 10.0)], "x+": [(22.0, 32.0, 10.0)]},
             windows={"z-": [(-216.0, -200.0, 3.6, 10.0), (-168.0, -152.0, 3.6, 10.0)],
                      "x-": [(20.0, 34.0, 3.6, 10.0)]},
             glass=True, roof_holes=[well], lights=WARM, studs_roof=False)
    threshold(b, HOTEL, "z-", (-190.0, -178.0))
    threshold(b, HOTEL, "x+", (22.0, 32.0))
    building(b, HOTEL, up, 12.0, SALMON, roof_colour="#5a4a44",
             doors={"z-": [(-206.0, -198.0, up + 9.0), (-188.0, -180.0, up + 9.0),
                           (-170.0, -162.0, up + 9.0)]},
             windows={"z+": [(-212.0, -196.0, up + 3.6, up + 9.0), (-176.0, -160.0, up + 3.6, up + 9.0)],
                      "x-": [(20.0, 34.0, up + 3.6, up + 9.0)], "x+": [(20.0, 34.0, up + 3.6, up + 9.0)]},
             glass=True, lights=WARM)
    flight(b, "x", -190.0, -218.0, 42.0, 50.0, FLOOR, up, PARQUET_DARK, fill=FLOOR)
    b.box([-202.0, up + 1.3, 41.6], [24.0, 2.6, 0.8], IRON)
    b.box([-189.6, up + 1.3, 46.0], [0.8, 2.6, 8.0], IRON)
    # the gallery out over the sidewalk, on iron columns, lace railings
    gal = rect(x0, x1, 1.0, z0)
    slab(b, gal, up, 1.0, "#4a3a32", studs=True)
    for x in (x0 + 1.0, -210.0, -196.0, -184.0, -172.0, -160.0, x1 - 1.0):
        b.box([x, (WALK_Y + up - 1.0) / 2.0, 1.6], [1.0, up - 1.0 - WALK_Y, 1.0], IRON, material="metal")
    _rails(b, gal, up, colour=IRON, h=3.0, t=0.5, sides=("x-", "x+", "z-"))
    for x in range(int(x0) + 3, int(x1) - 2, 3):
        b.box([float(x), up + 1.6, 0.94], [0.3, 2.4, 0.12], "#3a4a3e", collide=False)
    board_letters(b, -184.0, 28.0, z0, "PLANTERS HOTEL", 2.4, IRON, GILT, facing="z-", solid=False)
    floor = FLOOR
    # the front desk, the lobby's palms, the dining room's tables
    b.box([-166.0, floor + 1.8, 34.0], [3.0, 3.6, 16.0], MAHOGANY)
    b.box([-160.0, floor + 4.0, 44.0], [6.0, 8.0, 1.6], MAHOGANY)
    for (x, z) in ((-208.0, 16.0), (-152.0, 16.0)):
        b.cyl([x, floor + 1.0, z], [2.4, 2.0, 2.4], "#8a5a3a")
        b.sphere([x, floor + 4.2, z], [5.0, 4.4, 5.0], "#3a7a3a", collide=False)
    for (x, z) in ((-206.0, 30.0), (-194.0, 30.0)):
        b.cyl([x, floor + 1.3, z], [5.0, 2.6, 5.0], "#f2f2ee")
    supply_ammo(b, -176.0, floor, 46.0, "z-")
    supply_med(b, -151.0, up, 48.0, "z-")
    for (x, z) in ((-204.0, 28.0), (-158.0, 28.0)):
        b.box([x, up + 1.0, z], [8.0, 2.0, 5.0], "#e8e2d4", studs=True)
    barrel_spot(b, -140.0, 0.0, 56.0)


def _saloon(b: Area, s: Surfaces) -> None:
    """The Snag: a false front, swinging doors, the long bar, a piano that
    plays itself, the card tables at the back."""
    x0, x1, z0, z1 = SALOON_BAR
    s.reserve(SALOON_BAR)
    building(b, SALOON_BAR, 0.0, 14.0, "#8a6a4a", roof_colour="#4a3a2a", floor_colour="#7a5a3a",
             doors={"z-": [(-104.0, -94.0, 10.0)], "z+": [(-112.0, -104.0, 10.0)]},
             windows={"z-": [(-116.0, -108.0, 3.6, 9.0), (-90.0, -82.0, 3.6, 9.0)]},
             glass=True, lights=WARM)
    threshold(b, SALOON_BAR, "z-", (-104.0, -94.0))
    threshold(b, SALOON_BAR, "z+", (-112.0, -104.0))
    b.box([-99.0, 19.0, z0 - 0.4], [x1 - x0, 8.0, 0.8], "#a83a2a")
    b.box([-99.0, 23.3, z0 - 0.4], [x1 - x0 + 1.0, 0.6, 1.2], "#7a2a1e")
    board_letters(b, -99.0, 19.0, z0 - 0.8, "THE SNAG", 3.6, "#a83a2a", "#f2e2b0", facing="z-",
                  solid=True)
    slab(b, rect(x0, x1, 4.0, z0), 13.0, 0.6, "#4a3a2a")
    for x in (x0 + 0.6, x1 - 0.6):
        b.box([x, (WALK_Y + 12.4) / 2.0, 4.6], [0.8, 12.4 - WALK_Y, 0.8], WOOD_DARK)
    floor = FLOOR
    b.box([-88.0, floor + 2.0, 30.0], [3.0, 4.0, 22.0], MAHOGANY)
    b.box([-81.0, floor + 5.0, 30.0], [1.6, 10.0, 22.0], "#4a2a1a")
    for k in range(10):
        b.box([-82.0, floor + 7.2, 20.0 + k * 2.2], [0.4, 1.4, 0.6], ["#3a8a4a", "#a83a2a", "#c8a83a"][k % 3],
              collide=False)
    b.box([-116.0, floor + 2.2, 40.0], [3.0, 4.4, 8.0], "#2a1a12")
    for (x, z) in ((-108.0, 26.0), (-100.0, 36.0)):
        b.cyl([x, floor + 1.3, z], [5.0, 2.6, 5.0], FELT)
    barrel_spot(b, -128.0, LAND_Y, 50.0)


def _store(b: Area, s: Surfaces) -> None:
    """Boone's General Store: the porch with its rockers, the shelves, the
    stove, the counter."""
    x0, x1, z0, z1 = STORE
    s.reserve(rect(x0, x1, 2.0, z1))
    building(b, STORE, 0.0, 13.0, "#d8c890", roof_colour="#3a5a3a", floor_colour="#8a6a4a",
             doors={"z-": [(-46.0, -38.0, 10.0)], "z+": [(-30.0, -22.0, 10.0)]},
             windows={"z-": [(-62.0, -50.0, 3.6, 9.0), (-34.0, -22.0, 3.6, 9.0)]},
             glass=True, lights=WARM)
    threshold(b, STORE, "z-", (-46.0, -38.0))
    threshold(b, STORE, "z+", (-30.0, -22.0))
    gable(b, STORE, 13.0 + 1.2, "#3a5a3a", "x", tiers=3, rise=1.4)
    # the porch: boards from the sidewalk to the door, a roof on posts
    slab(b, rect(x0, x1, 2.0, z0), 1.4, 1.4, WOOD_LIGHT, studs=True)
    for x in (x0 + 0.6, -48.0, -36.0, x1 - 0.6):
        b.box([x, 1.4 + 4.5, 2.6], [0.8, 9.0, 0.8], "#f2f2ee")
    slab(b, rect(x0 - 0.5, x1 + 0.5, 2.0, z0), 11.0, 0.6, "#3a5a3a")
    wall_sign(b, -42.0, 12.6, z0 - 0.4, 30.0, 2.2,
              sign_decal("BOONE'S GENERAL STORE  BAIT  FEED  ICE", "#d8c890", "#3a5a3a", 13.6), "z-",
              "#d8c890")
    floor = FLOOR
    for x, side in ((-60.0, 1.0), (-50.0, -1.0)):
        b.box([x, floor + 4.0, 30.0], [3.0, 8.0, 20.0], WOOD_DARK)
        for k in range(3):
            for j in range(4):
                b.box([x + side * 1.7, floor + 2.2 + k * 2.4, 23.0 + j * 4.6], [0.4, 1.4, 2.6],
                      ["#c83a2a", "#3a6aa8", "#e8c83a", "#4a8a3a"][(k + j) % 4])
    b.box([-28.0, floor + 1.8, 22.0], [12.0, 3.6, 3.0], MAHOGANY)
    b.cyl([-26.0, floor + 2.4, 34.0], [3.0, 4.8, 3.0], "#2a2a2e", material="metal")
    b.cyl([-26.0, floor + 4.8 + 4.2, 34.0], [0.8, 8.4, 0.8], "#2a2a2e")
    for (x, z) in ((-38.0, 36.0), (-34.6, 36.0)):
        b.cyl([x, floor + 1.6, z], [2.6, 3.2, 2.6], "#8a6a3a")
    supply_med(b, -24.0, floor, 40.6, "z-")


def _pawn(b: Area, s: Surfaces) -> None:
    """Lucky's Pawn & Loans: guitars in the window, the three gold balls."""
    x0, x1, z0, z1 = PAWN
    s.reserve(PAWN)
    building(b, PAWN, 0.0, 12.0, "#6a8aa8", roof_colour="#3a3a44", floor_colour="#7a7a72",
             doors={"z-": [(28.0, 36.0, 9.6)]}, windows={"z-": [(18.0, 26.0, 3.0, 9.0), (40.0, 48.0, 3.0, 9.0)]},
             glass=True, lights="#fff2d8")
    threshold(b, PAWN, "z-", (28.0, 36.0))
    wall_sign(b, 33.0, 10.6, z0 - 0.4, 26.0, 1.8, sign_decal("LUCKY'S PAWN & LOANS", "#1b2a35", GILT, 14.4),
              "z-", "#1b2a35")
    b.box([x1 + 2.0, 11.0, z0 + 2.0], [4.0, 0.6, 0.6], IRON, collide=False)
    b.box([x1 + 3.4, 10.1, z0 + 2.0], [0.2, 1.2, 0.2], IRON, collide=False)
    b.sphere([x1 + 3.4, 9.2, z0 + 2.0], [1.6, 1.6, 1.6], GILT, collide=False)
    for dx in (-1.0, 1.0):
        b.sphere([x1 + 3.4 + dx, 7.7, z0 + 2.0], [1.6, 1.6, 1.6], GILT, collide=False)
    floor = FLOOR
    for wx in (22.0, 44.0):
        b.box([wx, floor + 0.6, 13.0], [7.0, 1.2, 2.0], "#3a3a44")
    for k, x in enumerate((20.0, 23.6, 42.0, 45.6)):
        b.box([x, floor + 1.2 + 1.7, 13.0], [1.4, 3.4, 0.4], ["#c8382a", "#2a2a2e", "#e8c83a", "#6a3a1a"][k])
        b.box([x, floor + 1.2 + 3.4 + 1.1, 13.0], [0.4, 2.2, 0.3], "#3a2a1a")
    b.box([33.0, floor + 1.8, 30.0], [20.0, 3.6, 3.0], "#3a3a44")
    b.box([46.0, floor + 2.5, 36.0], [4.0, 5.0, 4.0], "#2a2a2e", material="metal")


def _warehouses(b: Area, s: Surfaces) -> None:
    """Two cotton warehouses in old red brick: arched doors on Front Street,
    the bales stacked in tiers inside, a loft at the back of each; one roof
    up an iron stair outside, the other up through a hatch from the loft."""
    for k, area in enumerate((WH1, WH2)):
        x0, x1, z0, z1 = area
        s.reserve(area)
        mid = (x0 + x1) / 2.0
        doors = {"z-": [(x0 + 12.0, x0 + 26.0, 14.0), (x1 - 26.0, x1 - 12.0, 14.0)],
                 "z+": [(mid - 7.0, mid + 7.0, 14.0)]}
        if k == 0:
            doors["x+"] = [(36.0, 48.0, 12.0)]
        else:
            doors["x-"] = [(36.0, 48.0, 12.0)]
        hatch = rect(x0 + 12.0, x0 + 30.0, z1 - 10.0, z1 - 2.0)
        building(b, area, 0.0, WH_H, BRICK_RED, roof_colour="#5a5a5a", floor_colour="#8a7a62",
                 doors=doors, windows={"z-": [(mid - 8.0, mid + 8.0, 6.0, 12.0)],
                                       "z+": [(x0 + 8.0, x0 + 20.0, 8.0, 14.0)]},
                 glass=True, parapet=2.0, parapet_gaps={"x-": [(56.0, 66.0)]} if k == 0 else None,
                 lights=WARM, roof_holes=[hatch] if k == 1 else ())
        for side, spans in doors.items():
            for a, c, _h in spans:
                threshold(b, area, side, (a, c))
        for (a, c, _h) in doors["z-"]:
            b.box([(a + c) / 2.0, 14.8, z0 - 0.3], [c - a + 2.0, 1.6, 0.6], BRICK_DARK)
        wall_sign(b, mid, 17.0, z0 - 0.4, 30.0, 2.4,
                  sign_decal("COTTON WAREHOUSE No. %d" % (k + 1), BRICK_DARK, "#f2e2b0", 12.5), "z-",
                  BRICK_DARK)
        floor = FLOOR
        # bales in tiers, aisles between them
        _bale_stack(b, x0 + 14.0, z0 + 14.0, floor, [3, 2, 1])
        _bale_stack(b, mid + 6.0, z0 + 30.0, floor, [4, 3, 2])
        _bale_stack(b, x1 - 22.0, z0 + 14.0, floor, [3, 2])
        _bale_stack(b, x0 + 20.0, z0 + 36.0, floor, [2, 1])
        # the loft along the back wall, and the stair up to it
        loft = rect(x0 + 2.0, x1 - 2.0, z1 - 12.0, z1 - 2.0)
        lt = 9.0
        slab(b, loft, lt, 0.8, WOOD, studs=True)
        b.box([(x0 + x1) / 2.0 - 2.0, lt + 1.3, z1 - 12.3], [x1 - x0 - 4.0 - 24.0, 2.6, 0.6], WOOD_DARK)
        flight(b, "z", z1 - 30.0, z1 - 12.0, x1 - 12.0, x1 - 4.0, floor, lt, WOOD_DARK, fill=floor)
        supply_ammo(b, mid - 4.0, lt, z1 - 7.0, "z-")
        if k == 1:
            # the stair from the loft up through the roof hatch
            flight(b, "x", hatch[0], hatch[1], hatch[2], hatch[3], lt, WH_H + 1.2, WOOD_DARK, fill=lt)
        barrel_spot(b, x1 - 6.0, WALK_Y, 7.0)
    # warehouse one's roof stair up its west side
    s.reserve(rect(54.0, 62.0, 16.0, 60.0))
    flight(b, "z", 16.0, 60.0, 54.0, 62.0, 0.0, WH_H + 1.2, STEEL_DARK, fill=0.0)
    slab(b, rect(62.0, 64.0, 56.0, 60.0), WH_H + 1.2, 1.2, STEEL_DARK)
    for x0 in (WH1[0], WH2[0]):
        for k in range(3):
            b.box([x0 + 16.0 + k * 26.0, WH_H + 1.2 + 1.5, 43.0], [5.0, 3.0, 5.0], "#6a6a6a", material="metal")


def _gin(b: Area, s: Surfaces) -> None:
    """The cotton gin: the gin house in galvanized iron, the suction tower and
    its pipe, the trailers heaped with cotton waiting their turn, the seed
    house up on its legs."""
    x0, x1, z0, z1 = GIN
    s.reserve(GIN)
    building(b, GIN, 0.0, 22.0, TIN, roof_colour="#6a6e6a", floor_colour="#7a766a",
             doors={"x-": [(100.0, 116.0, 16.0)], "z-": [(196.0, 210.0, 14.0)], "x+": [(108.0, 120.0, 12.0)]},
             windows={"z+": [(186.0, 200.0, 12.0, 18.0), (214.0, 228.0, 12.0, 18.0)]},
             glass=True, lights=WARM)
    for side, span in (("x-", (100.0, 116.0)), ("z-", (196.0, 210.0)), ("x+", (108.0, 120.0))):
        threshold(b, GIN, side, span)
    for zz in (94.0, 120.0, 128.0, 136.0):
        b.box([x0 - 0.06, 11.0, zz], [0.12, 22.0, 0.3], "#7a7e7a", collide=False)
    wall_sign(b, (x0 + x1) / 2.0, 18.4, z0 - 0.4, 26.0, 2.2, sign_decal("LANDING GIN CO.", TIN, "#2a2a2e", 11.8),
              "z-", TIN)
    floor = FLOOR
    for k in range(3):
        b.box([192.0 + k * 14.0, floor + 4.0, 130.0], [10.0, 8.0, 6.0], "#4a6a8a", material="metal")
        b.box([192.0 + k * 14.0, floor + 8.6, 130.0], [6.0, 1.2, 4.0], "#3a5a7a")
    b.box([226.0, floor + 7.0, 104.0], [8.0, 14.0, 8.0], "#3a3e44", material="metal")
    _bale_stack(b, 192.0, 102.0, floor, [3, 2, 1])
    supply_ammo(b, 186.0, floor, 95.0, "x+")
    # the suction tower and the pipe across to the gin's roof
    b.box([174.0, 17.0, 122.0], [8.0, 34.0, 8.0], "#7a7e7a", material="metal")
    b.box([184.0, 31.0, 122.0], [12.0, 2.4, 2.4], "#8a8e8a")
    b.box([188.8, (23.2 + 29.8) / 2.0, 122.0], [2.4, 29.8 - 23.2, 2.4], "#8a8e8a")
    # the trailers heaped with cotton, waiting their turn
    for (tx, tz) in ((114.0, 92.0), (130.0, 92.0), (146.0, 94.0), (114.0, 142.0)):
        b.box([tx, 0.5, tz], [8.0, 1.0, 20.0], "#3a3a3e")
        b.box([tx, 4.25, tz], [8.0, 6.5, 20.0], "#9aa3a8", material="metal", alpha=0.45)
        b.box([tx, 4.0, tz], [7.0, 5.6, 19.0], COTTON)
        b.box([tx, 8.2, tz], [7.4, 1.4, 19.0], COTTON, studs=True)
    barrel_spot(b, 150.0, 0.0, 112.0)
    barrel_spot(b, 240.0, 0.0, 84.0)
    # the seed house: a bin up on legs, and the stair up to it
    sx0, sx1, sz0, sz1 = SEED
    top = 10.0
    s.reserve(rect(sx0 - 2.0, sx1, sz0 - 20.0, sz1))
    for ox in (sx0 + 1.0, sx1 - 1.0):
        for oz in (sz0 + 1.0, sz1 - 1.0):
            b.box([ox, top / 2.0, oz], [1.6, top, 1.6], WOOD_DARK)
    slab(b, SEED, top + 1.0, 1.0, WOOD, studs=True)
    bin_r = rect(sx0 + 2.0, sx1 - 2.0, sz0 + 4.0, sz1 - 2.0)
    building(b, bin_r, top + 1.0, 9.0, TIN, roof_colour="#6a6e6a", floor_colour="#8a7a62",
             doors={"z-": [(sx0 + 8.0, sx1 - 8.0, top + 8.0)]}, lights=WARM)
    threshold(b, bin_r, "z-", (sx0 + 8.0, sx1 - 8.0), y0=top + 1.0)
    flight(b, "z", sz0 - 20.0, sz0, sx0 + 2.0, sx0 + 8.0, 0.0, top + 1.0, WOOD, fill=0.0)
    b.box([(sx0 + sx1) / 2.0, top + 1.0 + FLOOR + 3.0, sz1 - 6.0], [8.0, 6.0, 4.0], "#c8b088")


def _square(b: Area, s: Surfaces) -> None:
    """Jubilee Square: a lawn a step up from the street, paths across it, the
    bandstand in the middle, live oaks hung with moss at the corners, and
    the high-water obelisk with the river's record cut into it."""
    x0, x1, z0, z1 = SQUARE
    s.reserve(SQUARE)
    slab(b, SQUARE, 1.0, 1.0, "#5f8a3e", studs=True, material="grass")
    ns = rect(-4.0, 4.0, z0, z1)
    slab(b, ns, 1.3, 0.3, "#c8bca8", studs=True)
    plate(b, carve(rect(x0, x1, 78.0, 86.0), [ns]), 1.3, 0.3, "#c8bca8", studs=True)
    # the bandstand: two steps up, posts, a pyramid of a roof
    tier_stack(b, [[rect(-14.0, 14.0, 68.0, 96.0)], [rect(-11.0, 11.0, 71.0, 93.0)]], 1.3, [1.2, 1.2],
               ["#e8e4d8", "#f2f2ee"])
    deck = 1.3 + 2.4
    for (px, pz) in ((-10.0, 72.0), (10.0, 72.0), (-10.0, 92.0), (10.0, 92.0)):
        b.box([px, deck + 4.5, pz], [1.0, 9.0, 1.0], "#f2f2ee")
    for k, (w, y) in enumerate(((26.0, deck + 9.6), (19.0, deck + 10.8), (12.0, deck + 12.0), (5.0, deck + 13.2))):
        b.box([0.0, y, 82.0], [w, 1.2, w], "#c43a32" if k % 2 == 0 else "#f2f2ee")
    b.box([0.0, deck + 9.0 - 0.4, 69.06], [20.0, 0.8, 0.12], GILT, collide=False)
    # the high-water obelisk at the north end of the walk
    ox, oz = 0.0, 104.0
    b.box([ox, 1.3 + 1.0, oz], [7.0, 2.0, 7.0], "#a8a49a")
    b.box([ox, 3.3 + 7.0, oz], [3.6, 14.0, 3.6], MARBLE)
    b.box([ox, 17.3 + 2.0, oz], [2.8, 4.0, 2.8], MARBLE)
    b.cone([ox, 21.3 + 1.6, oz], [2.8, 3.2, 2.8], MARBLE, collide=False)
    b.box([ox, 12.3, oz], [3.72, 0.3, 3.72], "#2a5a9a", collide=False)
    b.box([ox, 18.3, oz], [2.92, 0.3, 2.92], "#c42b20", collide=False)
    wall_sign(b, ox, 13.2, oz - 1.8 - 0.35, 3.0, 1.0, sign_decal("1927", MARBLE, "#2a5a9a", 3.0), "z-", MARBLE)
    wall_sign(b, ox, 19.2, oz - 1.4 - 0.35, 2.4, 1.0, sign_decal("TONIGHT", MARBLE, "#c42b20", 2.4), "z-", MARBLE)
    for (x, z, along) in ((-34.0, 70.0, "x"), (34.0, 70.0, "x"), (-34.0, 96.0, "x"), (34.0, 96.0, "x")):
        bench(b, x, z, along, WOOD_LIGHT, y=1.0)
    for (x, z) in ((-24.0, 58.0), (24.0, 58.0), (-24.0, 108.0), (24.0, 108.0)):
        _lamp(b, x, z, 1.0, 10.0)


def _exchange(b: Area, s: Surfaces) -> None:
    """The Cotton Exchange: a white temple on a plinth, six columns across the
    portico, the trading floor inside with the day's last price on the board."""
    s.reserve(EXCHANGE_PLINTH)
    px0, px1, pz0, pz1 = EXCHANGE_PLINTH
    slab(b, EXCHANGE_PLINTH, 4.0, 4.0, "#c8c4b8", studs=True)
    s.reserve(rect(-30.0, 30.0, 128.0, pz0))
    flight(b, "z", 128.0, pz0, -30.0, 30.0, 0.0, 4.0, "#d8d4c8", fill=0.0)
    x0, x1, z0, z1 = EXCHANGE
    y = 4.0
    building(b, EXCHANGE, y, 18.0, MARBLE, roof_colour="#8a8a86", floor_colour="#b8b4a8",
             doors={"z-": [(-8.0, 8.0, y + 14.0)], "x-": [(164.0, 176.0, y + 10.0)],
                    "x+": [(164.0, 176.0, y + 10.0)]},
             windows={"z-": [(-30.0, -16.0, y + 4.0, y + 12.0), (16.0, 30.0, y + 4.0, y + 12.0)],
                      "x-": [(156.0, 162.0, y + 4.0, y + 12.0)], "x+": [(178.0, 184.0, y + 4.0, y + 12.0)]},
             glass=True, lights=WARM)
    for side, span in (("z-", (-8.0, 8.0)), ("x-", (164.0, 176.0)), ("x+", (164.0, 176.0))):
        threshold(b, EXCHANGE, side, span, y0=y)
    roof = y + 18.0 + 1.2
    gable(b, EXCHANGE, roof, "#8a8a86", "z", tiers=4, rise=1.5)
    # the portico: columns, the frieze and the roof on them
    slab(b, rect(x0, x1, pz0 + 2.0, z0), roof, 1.2, MARBLE)
    b.box([0.0, 20.5, pz0 + 3.0], [x1 - x0, 3.0, 2.0], MARBLE)
    for k in range(6):
        x = x0 + 4.0 + k * (x1 - x0 - 8.0) / 5.0
        b.cyl([x, (y + 19.0) / 2.0, pz0 + 6.0], [3.2, 19.0 - y, 3.2], "#f2efe6")
    board_letters(b, 0.0, 20.5, pz0 + 2.0, "COTTON EXCHANGE", 2.2, MARBLE, "#5a5048", facing="z-",
                  solid=False)
    floor = y + FLOOR
    wall_sign(b, 0.0, floor + 9.0, z1 - 2.4, 30.0, 8.0,
              sign_decal("MIDDLING  0.00   LOW MIDDLING  0.00   NO BUYERS", "#1e2a22", "#f2f2ee", 3.75), "z-",
              "#1e2a22")
    for x in (-24.0, 24.0):
        b.box([x, floor + 1.8, 178.0], [14.0, 3.6, 3.0], MAHOGANY)
    for x in (-14.0, 0.0, 14.0):
        b.box([x, floor + 1.4, 166.0], [8.0, 2.8, 4.0], MAHOGANY)
    supply_ammo(b, 26.0, floor, 160.0, "x-")


def _church(b: Area, s: Surfaces) -> None:
    """Mt. Zion: white boards, the steeple and its bell, the pews, the altar."""
    x0, x1, z0, z1 = CHURCH
    s.reserve(rect(x0, x1, STEEPLE[2], z1))
    building(b, CHURCH, 0.0, 16.0, "#f4f2ea", roof_colour="#3a3a3e", floor_colour="#8a6a4a",
             doors={"z-": [(78.0, 86.0, 10.0)], "x+": [(184.0, 192.0, 9.0)]},
             windows={"x-": [(152.0, 160.0, 4.0, 12.0), (168.0, 176.0, 4.0, 12.0), (184.0, 192.0, 4.0, 12.0)],
                      "x+": [(152.0, 160.0, 4.0, 12.0), (168.0, 176.0, 4.0, 12.0)]},
             glass=True, lights=WARM)
    threshold(b, CHURCH, "z-", (78.0, 86.0))
    threshold(b, CHURCH, "x+", (184.0, 192.0))
    gable(b, CHURCH, 16.0 + 1.2, "#3a3a3e", "z", tiers=4, rise=1.6)
    # the steeple: a hollow tower with the door through it, the belfry, the spire
    sx0, sx1, sz0, sz1 = STEEPLE
    building(b, STEEPLE, 0.0, 30.0, "#f4f2ea", roof_colour="#3a3a3e", floor_colour="#8a6a4a",
             doors={"z-": [(78.0, 86.0, 10.0)], "z+": [(78.0, 86.0, 10.0)]}, lights=WARM)
    threshold(b, STEEPLE, "z-", (78.0, 86.0))
    for ox in (sx0 + 1.0, sx1 - 1.0):
        for oz in (sz0 + 1.0, sz1 - 1.0):
            b.box([ox, 31.2 + 4.0, oz], [1.6, 8.0, 1.6], "#f4f2ea")
    slab(b, rect(sx0 - 0.5, sx1 + 0.5, sz0 - 0.5, sz1 + 0.5), 31.2 + 8.0 + 0.8, 0.8, "#3a3a3e")
    b.cone([82.0, 40.0 + 9.0, 137.0], [14.0, 18.0, 14.0], "#3a3a3e", collide=False)
    b.box([82.0, 58.6, 137.0], [0.5, 3.0, 0.5], GILT, collide=False)
    b.box([82.0, 59.4, 137.0], [2.0, 0.5, 0.5], GILT, collide=False)
    floor = FLOOR
    for z in (154.0, 162.0, 170.0, 178.0):
        for x in (72.0, 92.0):
            b.box([x, floor + 1.2, z], [12.0, 2.4, 2.4], WOOD_DARK)
    b.box([82.0, floor + 1.8, 194.0], [10.0, 3.6, 3.0], "#f2f2ee")
    supply_med(b, 95.0, floor, 196.0, "x-")


def _cemetery(b: Area, s: Surfaces) -> None:
    """The cemetery: rows of whitewashed tombs above the ground, the Boone
    mausoleum, the angel, an iron fence with two gates."""
    x0, x1, z0, z1 = CEMETERY
    s.reserve(CEMETERY)
    g = CEM_Y
    slab(b, rect(x0 + 0.5, x1, z0 + 0.5, z1), g, g, "#7a7a6a", studs=True)
    for (a, c) in ((x0, 150.0), (166.0, x1)):
        b.box([(a + c) / 2.0, 0.6, z0], [c - a, 1.2, 1.0], "#a8a49a")
        b.box([(a + c) / 2.0, 1.2 + 2.0, z0], [c - a, 4.0, 0.3], IRON, material="metal", alpha=0.5)
    for (a, c) in ((z0 + 0.5, 200.0), (214.0, z1)):
        b.box([x0, 0.6, (a + c) / 2.0], [1.0, 1.2, c - a], "#a8a49a")
        b.box([x0, 1.2 + 2.0, (a + c) / 2.0], [0.3, 4.0, c - a], IRON, material="metal", alpha=0.5)
    for (gx, gz) in ((150.0 + 0.8, z0), (166.0 - 0.8, z0), (x0, 200.0 + 0.8), (x0, 214.0 - 0.8)):
        b.box([gx, 3.0, gz], [1.6, 6.0, 1.6], "#a8a49a")
    k = 0
    for z in (176.0, 196.0, 222.0, 242.0, 262.0):
        for x in (132.0, 148.0, 174.0, 190.0, 214.0, 230.0, 254.0):
            if (x, z) in ((174.0, 222.0), (190.0, 222.0)):
                continue
            h = 4.0 + (k % 3) * 1.2
            b.box([x, g + h / 2.0, z], [8.0, h, 10.0], "#ecebe6" if k % 4 else "#d8d4cc", studs=True)
            b.box([x, g + h + 0.6, z], [6.0, 1.2, 10.4], "#c8c4bc")
            if (x, z) != (148.0, 262.0):
                b.box([x, g + h * 0.55, z - 5.06], [3.0, 2.0, 0.12], "#8a8a86", collide=False)
            k += 1
    m = rect(170.0, 194.0, 214.0, 232.0)
    building(b, m, g, 12.0, "#d8d4cc", roof_colour="#a8a49a", floor_colour="#8a8a86",
             doors={"z-": [(178.0, 186.0, g + 9.0)]}, lights="#9fe8ff")
    threshold(b, m, "z-", (178.0, 186.0), y0=g)
    gable(b, m, g + 13.2, "#a8a49a", "x", tiers=2, rise=1.4)
    wall_sign(b, 182.0, g + 10.6, 214.0 - 0.4, 10.0, 1.4, sign_decal("BOONE", "#d8d4cc", "#3a3a3a", 7.1), "z-",
              "#d8d4cc")
    b.box([182.0, g + FLOOR + 1.2, 226.0], [6.0, 2.4, 8.0], "#b8b4ac")
    # the angel on her plinth
    b.box([206.0, g + 2.0, 206.0], [5.0, 4.0, 5.0], "#c8c4bc")
    b.box([206.0, g + 4.0 + 3.0, 206.0], [2.0, 6.0, 1.6], "#e8e6e0")
    b.box([206.0, g + 10.6, 206.0], [1.6, 1.6, 1.6], "#e8e6e0")
    for side in (-1, 1):
        b.box([206.0 + side * 2.0, g + 8.0, 206.6], [2.4, 4.0, 0.4], "#e8e6e0", collide=False,
              r=[0.0, 0.0, side * 0.4])
    # Mama Celeste's tomb, the crosses chalked on it for luck
    wall_sign(b, 148.0, g + 3.0, 262.0 - 5.0 - 0.35, 4.0, 2.0, sign_decal("XXX", "#ecebe6", "#c42b20", 2.0), "z-",
              "#ecebe6")
    # urns and iron crosses along the rows
    for (ux, uz) in ((161.0, 186.0), (202.0, 232.0), (242.0, 252.0), (161.0, 252.0), (242.0, 210.0)):
        b.box([ux, g + 0.6, uz], [1.6, 1.2, 1.6], "#a8a49a")
        b.cyl([ux, g + 1.2 + 0.9, uz], [1.4, 1.8, 1.4], "#b8b4ac")
    for (cx2, cz2) in ((140.0, 232.0), (222.0, 186.0), (266.0, 232.0)):
        b.box([cx2, g + 2.5, cz2], [0.6, 5.0, 0.6], "#3a3a3e")
        b.box([cx2, g + 3.8, cz2], [2.6, 0.6, 0.6], "#3a3a3e")


def _shotgun_row(b: Area, s: Surfaces, rng: random.Random) -> None:
    """Shotgun houses along Church Street, each a colour of its own, porches
    on the street, a few of them open."""
    colours = ["#e8a8b8", "#a8d8b8", "#f2d88a", "#9ac8e8", "#c8a8e0", "#f2b890"]
    roofs = ["#5a4a4a", "#4a4a5a", "#5a5a4a"]
    for k, x in enumerate((-212.0, -188.0, -164.0, -112.0, -88.0, -64.0)):
        area = rect(x - 10.0, x + 10.0, 140.0, 176.0)
        s.reserve(rect(x - 10.0, x + 10.0, 132.0, 176.0))
        house(b, area, "z-", colours[k], roofs[k % 3], height=12.0, enterable=k % 2 == 0,
              rng=random.Random(91 + k), door_w=6.0, porch_depth=6.0)
    barrel_spot(b, -138.0, 0.0, 150.0)
    supply_ammo(b, -217.0, FLOOR, 150.0, "x+")


def _juke(b: Area, s: Surfaces) -> None:
    """The juke joint at the edge of the field: a tin shack with string
    lights, the jukebox, a pool table, the little stage -- and the oak out
    back with the tire on a rope."""
    x0, x1, z0, z1 = JUKE
    s.reserve(JUKE)
    building(b, JUKE, 0.0, 11.0, "#7a6a52", roof_colour="#7a7a72", floor_colour="#5a4a3a",
             doors={"x+": [(214.0, 224.0, 9.0)], "z-": [(-200.0, -192.0, 9.0)]},
             windows={"z+": [(-206.0, -196.0, 3.6, 7.6), (-188.0, -178.0, 3.6, 7.6)]},
             glass=True, lights="#ff9a6a")
    threshold(b, JUKE, "x+", (214.0, 224.0))
    threshold(b, JUKE, "z-", (-200.0, -192.0))
    for xx in (-210.0, -204.0, -186.0, -178.0, -173.0):
        b.box([xx, 5.5, z0 - 0.06], [0.12, 11.0, 0.12], "#5a4a3a", collide=False)
    wall_sign(b, -192.0, 12.0, z0 - 0.4, 16.0, 2.0, sign_decal("MAMA JO'S", "#c43a32", "#f2e2b0", 8.0), "z-",
              "#c43a32")
    floor = FLOOR
    b.box([-208.0, floor + 2.8, 236.0], [4.0, 5.6, 2.4], "#c8582a")
    b.box([-208.0, floor + 3.4, 234.74], [3.0, 2.8, 0.12], "#ffd84a", material="neon", collide=False)
    b.box([-184.0, floor + 1.6, 222.0], [10.0, 3.2, 6.0], FELT)
    slab(b, rect(-212.0, -198.0, 208.0, 216.0), floor + 1.4, 1.4, WOOD, studs=True)
    b.box([-205.0, floor + 1.4 + 1.4, 211.0], [2.4, 2.8, 2.0], "#2a2a2e")
    supply_ammo(b, -177.0, floor, 236.0, "z-")
    barrel_spot(b, -166.0, 0.0, 200.0)
    # the oak out back; the tire swing hangs off its branch (a rig)
    _live_oak(b, -150.0, 248.0, 0.0, 1.1)


def _field(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The cotton field: rows of bushes white with bolls, a lane across, the
    picker stopped in the middle of a row, the field shed."""
    x0, x1, z0, z1 = FIELD
    s.reserve(FIELD)
    shed = rect(70.0, 96.0, 250.0, 270.0)
    x = x0 + 6.0
    while x < x1 - 4.0:
        for (a, c) in ((z0 + 4.0, 230.0), (242.0, z1 - 2.0)):
            if a > 236.0 and (-52.0 < x < -26.0 or shed[0] - 3.0 < x < shed[1] + 3.0):
                continue
            b.box([x, 1.2, (a + c) / 2.0], [3.0, 2.4, c - a], "#4a6a32", studs=True)
            zz = a + 2.0
            while zz < c - 1.0:
                b.box([x, 2.6, zz], [1.6, 0.4, 1.6], COTTON, collide=False)
                zz += 6.0 + rng.random() * 4.0
        x += 9.0
    # the picker: a big green machine, the basket on top, steps up the side
    px, pz = -40.0, 256.0
    b.box([px, 4.0, pz], [14.0, 8.0, 18.0], "#3a7a3a")
    b.box([px, 12.0, pz + 2.0], [12.0, 8.0, 12.0], "#9aa3a8", material="metal", alpha=0.45)
    b.box([px, 11.0, pz + 2.0], [11.0, 6.0, 11.0], COTTON)
    b.box([px - 3.0, 10.6, pz - 7.0], [6.0, 5.2, 4.0], "#2a3a44")
    for k in range(4):
        top = 2.0 * (k + 1)
        b.box([px + 8.5, top / 2.0, pz - 6.0 + k * 3.0], [3.0, top, 3.0], "#2a5a2a")
    building(b, shed, 0.0, 10.0, TIN, roof_colour="#6a6e6a", floor_colour="#7a6a52",
             doors={"z-": [(76.0, 90.0, 8.0)]}, lights=WARM)
    threshold(b, shed, "z-", (76.0, 90.0))
    barrel_spot(b, 83.0, FLOOR, 264.0)


def _backlots(b: Area, s: Surfaces) -> None:
    """Behind Front Street: the hotel's carriage house and courtyard with its
    fountain, the saloon's woodpile and privy, a vegetable patch."""
    x0, x1, z0, z1 = CARRIAGE
    s.reserve(CARRIAGE)
    building(b, CARRIAGE, 0.0, 12.0, SALMON, roof_colour="#5a4a44", floor_colour="#8a7a62",
             doors={"x+": [(76.0, 90.0, 10.0)]}, lights=WARM)
    threshold(b, CARRIAGE, "x+", (76.0, 90.0))
    gable(b, CARRIAGE, 13.2, "#5a4a44", "z", tiers=3, rise=1.4)
    b.box([-210.0, 0.4 + 1.6, 84.0], [6.0, 3.2, 10.0], "#2a2a2e")
    # the courtyard fountain
    fx, fz = -168.0, 82.0
    s.reserve(rect(fx - 8.0, fx + 8.0, fz - 8.0, fz + 8.0))
    b.box([fx, 0.8, fz], [16.0, 1.6, 16.0], "#a8a49a", studs=True)
    b.box([fx, 1.62, fz], [13.0, 0.04, 13.0], "#4a8aa8", collide=False, material="glass", alpha=0.7)
    b.cyl([fx, 1.6 + 2.0, fz], [2.0, 4.0, 2.0], "#a8a49a")
    b.cyl([fx, 5.6 + 0.4, fz], [6.0, 0.8, 6.0], "#a8a49a")
    # banana plants round it
    for (px, pz) in ((-186.0, 66.0), (-150.0, 66.0), (-186.0, 98.0), (-150.0, 98.0)):
        b.cyl([px, 3.0, pz], [1.2, 6.0, 1.2], "#6a8a3a")
        for k in range(4):
            a = k * math.pi / 2.0 + 0.4
            b.box([px + math.cos(a) * 2.2, 6.6, pz + math.sin(a) * 2.2], [3.6, 0.3, 1.6], "#5a9a3a",
                  collide=False, r=[0.3, a, 0.0])
    # the saloon's back lot: woodpile, the privy, a wagon
    for k in range(3):
        b.box([-104.0, 1.0 + k * 1.8, 62.0], [12.0 - k * 3.0, 1.8, 3.0], "#7a5a3a")
    privy = rect(-90.0, -84.0, 60.0, 66.0)
    s.reserve(privy)
    b.box([-87.0, 4.0, 63.0], [6.0, 8.0, 6.0], "#8a6a4a")
    b.box([-87.0, 6.0, 59.94], [0.6, 1.2, 0.12], "#f2e2b0", collide=False)
    b.box([-104.0, 2.0, 84.0], [8.0, 2.0, 14.0], WOOD)
    for (wx, wz) in ((-108.4, 79.0), (-99.6, 79.0), (-108.4, 89.0), (-99.6, 89.0)):
        b.cyl([wx, 2.0, wz], [4.0, 0.6, 4.0], "#4a3a2a", collide=False, r=[0.0, 0.0, math.pi / 2.0])
    # a vegetable patch behind the store, in raised beds
    for k in range(3):
        b.box([-80.0 + k * 0.0, 0.8, 96.0 + k * 6.0], [18.0, 1.6, 3.6], "#6a4a32", studs=True)
        for j in range(5):
            b.box([-87.0 + j * 3.6, 1.8, 96.0 + k * 6.0], [1.2, 0.4, 1.2], "#4a9a3a", collide=False)


def _dressing(b: Area, s: Surfaces) -> None:
    """Everything that keeps the town from being lawn between houses: the
    verge's hedges and planters under the levee, the hotel courtyard's wall
    and arbor, back yards with sheds and washing, the cotton scale and the
    truck still on it, the gin yard's bales and module, the juke's yard."""
    # ---- the verge under the levee: hedges with gaps, beds, benches, bins
    x = -276.0
    while x < 276.0:
        a, c = x, x + 18.0
        if not (c > -260.0 and a < -220.0) and not (c > -74.0 and a < 74.0) and not (c > 240.0 and a < 260.0):
            b.box([(a + c) / 2.0, 1.2, -34.5], [c - a, 2.4, 3.0], "#2f5a2a", studs=True)
            b.box([(a + c) / 2.0, 0.4, -29.0], [c - a - 4.0, 0.8, 2.6], "#6a4a32", studs=True)
            for k in range(int((c - a - 4.0) // 2.6)):
                b.box([a + 3.3 + k * 2.6, 1.0, -29.0], [1.2, 0.4, 1.2],
                      ["#e84a5a", "#f2c83a", "#f2f2ee", "#c86ae8"][k % 4], collide=False)
        x += 26.0
    for x in (-180.0, -126.0, 96.0, 176.0):
        bench(b, x, -24.0, "x", WOOD_LIGHT)
    for x in (-160.0, -84.0, 84.0, 140.0, 214.0):
        b.cyl([x, 1.3, -22.0], [2.2, 2.6, 2.2], "#3a5a3a", material="metal")
    # the bus shelter
    shx, shz = 120.0, -22.0
    for dx in (-5.0, 5.0):
        b.box([shx + dx, 4.0, shz - 1.6], [0.6, 8.0, 0.6], STEEL_DARK, material="metal")
        b.box([shx + dx, 4.0, shz + 1.6], [0.6, 8.0, 0.6], STEEL_DARK, material="metal")
    slab(b, rect(shx - 5.6, shx + 5.6, shz - 2.2, shz + 2.2), 8.4, 0.4, "#3a6a4a")
    b.box([shx, 4.0, shz - 2.0], [9.4, 7.0, 0.3], GLASS, material="glass", alpha=0.4)
    b.box([shx, 1.0, shz - 1.0], [8.0, 0.4, 1.4], WOOD_LIGHT)
    wall_sign(b, shx, 7.4, shz + 1.6 + 0.35, 6.0, 0.9, sign_decal("BELLE LANDING  BUS", "#3a6a4a", "#f2f2ee", 6.7),
              "z+", "#3a6a4a")
    # ---- the hotel courtyard: a brick wall round it, an arbor, paths
    cx0, cx1, cz0, cz1 = -222.0, -146.0, 52.0, 112.0
    wall(b, "x", cz1 - 0.6, 1.2, cx0, cx1, 0.0, 4.0, BRICK_RED, gaps=[(-176.0, -160.0, 6.0)])
    wall(b, "z", cx1 - 0.6, 1.2, cz0, cz1 - 1.2, 0.0, 4.0, BRICK_RED, gaps=[(74.0, 90.0, 6.0)])
    wall(b, "z", cx0 + 0.6, 1.2, cz0, cz1 - 1.2, 0.0, 4.0, BRICK_RED, gaps=[(100.0, 110.0, 6.0)])
    for x in range(int(cx0) + 4, int(cx1), 10):
        if -177.0 < x < -159.0:
            continue
        b.box([float(x), 4.3, cz1 - 0.6], [1.6, 0.6, 1.6], CREAM)
    s.lay(rect(-172.0, -164.0, 90.0, cz1 - 1.2), 0.2, "#b8ac98", studs=True)
    s.lay(rect(-160.0, cx1 - 1.2, 78.0, 86.0), 0.2, "#b8ac98", studs=True)
    for z in (94.0, 100.0, 106.0):
        for x in (-173.4, -162.6):
            b.box([x, 4.5, z], [0.8, 9.0, 0.8], WOOD_LIGHT)
    for z in (94.0, 97.0, 100.0, 103.0, 106.0):
        b.box([-168.0, 9.3, z], [12.0, 0.6, 0.8], WOOD_LIGHT)
    for z in (95.5, 101.5):
        b.sphere([-174.2, 7.0, z], [2.0, 4.0, 2.6], "#4a8a3a", collide=False)
        b.sphere([-161.8, 7.0, z], [2.0, 4.0, 2.6], "#4a8a3a", collide=False)
    for (x, z) in ((-200.0, 60.0), (-160.0, 104.0)):
        bench(b, x, z, "x", WOOD_LIGHT)
    # ---- the saloon's hitching rail and water trough
    for x in (-98.0, -84.0):
        b.box([x, 2.0, 54.0], [0.8, 4.0, 0.8], WOOD_DARK)
    b.box([-91.0, 3.6, 54.0], [15.0, 0.5, 0.5], WOOD_DARK)
    b.box([-91.0, 1.2, 58.0], [9.0, 2.4, 3.0], "#5a4a3a")
    b.box([-91.0, 2.3, 58.0], [8.0, 0.1, 2.0], "#4a7a8a", collide=False)
    # ---- shotgun row's back yards: sheds, washing, a coop, a doghouse
    for k, x in enumerate((-212.0, -188.0, -164.0, -112.0, -88.0, -64.0)):
        if k % 2 == 0:
            b.box([x + 5.0, 3.0, 188.0], [7.0, 6.0, 6.0], ["#8a7a5a", "#6a7a8a", "#8a6a5a"][k % 3])
            b.box([x + 5.0, 6.3, 188.0], [7.8, 0.6, 6.8], "#4a4a4a")
        else:
            for px in (x - 7.0, x + 7.0):
                b.cyl([px, 3.5, 186.0], [0.6, 7.0, 0.6], WOOD_DARK)
            b.box([x, 6.8, 186.0], [13.4, 0.1, 0.1], "#d8d8d0", collide=False)
    b.box([-112.0 + 6.0, 1.6, 194.0], [6.0, 3.2, 4.0], "#a8742a")
    b.box([-112.0 + 6.0, 3.6, 194.0], [6.6, 0.8, 4.6], "#5a4a3a")
    b.box([-64.0 - 6.0, 1.2, 190.0], [3.0, 2.4, 3.6], "#c84a3a")
    # ---- the cotton scale: the weigh house and the truck still on the plate
    scale = rect(62.0, 78.0, 80.0, 96.0)
    s.reserve(scale)
    building(b, scale, 0.0, 9.0, "#d8c890", roof_colour="#3a5a3a", floor_colour="#8a7a62",
             doors={"x+": [(84.0, 92.0, 8.0)]}, windows={"z-": [(66.0, 74.0, 3.4, 6.6)]}, glass=True, lights=WARM)
    threshold(b, scale, "x+", (84.0, 92.0))
    wall_sign(b, 70.0, 10.2, 79.6, 12.0, 1.4, sign_decal("COTTON SCALE", "#3a5a3a", "#f2e2b0", 8.6), "z-", "#3a5a3a")
    plate_r = rect(82.0, 102.0, 78.0, 100.0)
    s.reserve(plate_r)
    slab(b, plate_r, 0.8, 0.8, "#6a6e72", studs=True, material="metal")
    car(b, 92.0, 89.0, "z", "#4a6a3a", length=14.0, y=0.8)
    b.box([92.0, 0.8 + 4.6 + 1.6, 83.0], [5.0, 3.2, 6.0], COTTON, studs=True)
    # ---- the gin yard: a module of cotton under its tarp, bales by the door
    b.box([254.0, 5.0, 142.0], [32.0, 10.0, 9.0], COTTON, studs=True)
    b.box([254.0, 10.3, 142.0], [32.4, 0.6, 9.4], "#e8c83a")
    for k in range(4):
        b.box([240.0 + k * 9.4, 5.6, 146.66], [0.3, 9.4, 0.12], "#c8a82a", collide=False)
    _bale_stack(b, 204.0, 148.0, 0.0, [4, 2])
    supply_med(b, 226.0, 0.0, 154.0, "z-")
    # ---- the juke's yard: a car up on blocks, a burn barrel, picnic tables
    car(b, -200.0, 262.0, "x", "#6a3a5a", y=1.4, wrecked=True)
    for (bx, bz) in ((-203.5, 259.6), (-196.5, 259.6), (-203.5, 264.4), (-196.5, 264.4)):
        b.box([bx, 0.7, bz], [1.4, 1.4, 1.4], "#8a8a86")
    b.cyl([-174.0, 2.0, 254.0], [3.0, 4.0, 3.0], "#4a3a2e", material="metal")
    for (tx, tz) in ((-184.0, 270.0), (-164.0, 270.0)):
        b.box([tx, 2.0, tz], [8.0, 0.6, 4.0], WOOD_LIGHT, studs=True)
        b.box([tx, 0.85, tz], [1.0, 1.7, 3.0], WOOD_DARK)
        for dz in (-3.4, 3.4):
            b.box([tx, 0.9, tz + dz], [8.0, 0.4, 1.4], WOOD_LIGHT)
            b.box([tx, 0.35, tz + dz], [1.0, 0.7, 1.0], WOOD_DARK)


def _streets(b: Area, s: Surfaces) -> None:
    """The streets, laid round everything that stands on them, then the
    sidewalk round the streets."""
    s.lay(FRONT, LAND_Y, ASPHALT)
    for r in (FERRY_RD, COTTON_ST, LANDING_ST, GIN_RD, CHURCH_ST):
        s.lay(r, LAND_Y, ASPHALT)
    s.lay(SIDEWALK_R, WALK_Y, SIDEWALK, studs=True)
    for x in (-270.0, -200.0, -150.0, -100.0, -60.0, -20.0, 20.0, 60.0, 110.0, 200.0, 250.0):
        b.box([x, LAND_Y + 0.03, -8.0], [5.0, 0.06, 0.6], "#d8b23a", collide=False)
    for x in (-140.0, -14.0, 12.0, 58.0, 156.0, 174.0, 276.0):
        _lamp(b, x, 8.0, WALK_Y, 11.0)
    for x in (-200.0, -150.0, -100.0, -50.0, 50.0, 100.0, 150.0, 200.0):
        _lamp(b, x, -20.0, 0.0, 11.0)
    for (x, z) in ((-260.0, 60.0), (-260.0, 160.0), (174.0, 100.0), (-200.0, 113.0), (-150.0, 113.0),
                   (-100.0, 113.0), (110.0, 113.0), (140.0, 113.0), (200.0, 113.0), (250.0, 113.0)):
        _lamp(b, x, z, 0.0, 11.0)
    car(b, -244.0, 40.0, "z", "#4a6a8a", y=LAND_Y)
    car(b, -236.0, 90.0, "z", "#c8c8c0", y=LAND_Y, wrecked=True)
    car(b, 164.0, 60.0, "z", "#8a3a2a", y=LAND_Y)
    car(b, -60.0, -8.0, "x", "#2a4a3a", y=LAND_Y)
    car(b, 120.0, -6.0, "x", "#e8d8a8", y=LAND_Y)


def _greenery(b: Area, rng: random.Random) -> List[List[List[float]]]:
    """Live oaks in the square and along the levee's foot; pines along the
    west edge where the ferry road comes out of the woods.  Returns the
    oaks' moss, for the rig that sways it."""
    moss = []
    for (x, z) in ((-48.0, 60.0), (48.0, 60.0), (-48.0, 104.0), (48.0, 104.0)):
        moss.append(_live_oak(b, x, z, 1.0, 1.0))
    for (x, z, sc) in ((-266.0, -26.0, 1.1), (250.0, -26.0, 1.2), (-110.0, 104.0, 1.0), (126.0, 150.0, 0.9)):
        moss.append(_live_oak(b, x, z, 0.0, sc))
    for z in range(20, 280, 22):
        pine(b, -268.0 + rng.uniform(-2.0, 2.0), float(z), 0.0, rng.uniform(1.2, 1.6))
    for z in range(150, 280, 26):
        pine(b, 276.0 - rng.uniform(0.0, 1.0), float(z), 0.0, rng.uniform(1.0, 1.3))
    for (x, z) in ((-222.0, 196.0), (-120.0, 194.0), (112.0, 196.0), (264.0, 134.0), (-160.0, 112.0)):
        tree(b, x, z, 0.0, rng.uniform(1.0, 1.3), "#6a4a2a", "#4a7a3a")
    return moss


# ================================================================== rigs
def _rigs(b: Area, moss: List[List[List[float]]]) -> None:
    wx, wy, wz = WHEEL_C
    b.rig("riverboat_wheel", wx, wy, wz, 0.0, r=13.0, w=36.0, arm_p=[30.0, MAIN + 6.0, wz])
    b.rig("riverboat_smoke", -106.0, STACK_TOP, -152.0, 0.0,
          tops_path=[[sx, STACK_TOP + 3.0, sz] for sx, sz in STACKS])
    b.rig("riverboat_smoke", 250.0, 26.0, -146.0, 0.0,
          tops_path=[[250.0, 25.6, -158.0], [250.0, 25.6, -134.0]], small=1)
    b.rig("riverboat_calliope", CALLIOPE[0], HURRICANE + 2.4, CALLIOPE[1], 0.0, n=8)
    b.rig("riverboat_searchlight", -89.0, HURRICANE + 10.0 + 1.2 + 1.6 + 1.0, -152.0, 0.0, reach=170.0,
          pool=[-280.0, 280.0, RIVER_S, RIVER_N])
    b.rig("riverboat_searchlight", 241.0, 3.0 + 9.0 + 1.2 + 8.0 + 1.2 + 2.4 + 0.6, -147.0, math.pi,
          reach=120.0, pool=[-280.0, 280.0, RIVER_S, RIVER_N], slow=1)
    bx0, bx1, bz0, bz1 = BOILER_DECK
    tx0, tx1, tz0, tz1 = TEXAS_DECK
    hx0, hx1, hz0, hz1 = HURRICANE_DECK
    b.rig("riverboat_bulbs", -50.0, BOILER, -152.0, 0.0,
          low_path=[[bx0, BOILER - 1.4, bz1], [bx1, BOILER - 1.4, bz1], [bx1, BOILER - 1.4, bz0],
                    [bx0, BOILER - 1.4, bz0], [bx0, BOILER - 1.4, bz1]],
          mid_path=[[tx0, TEXAS - 1.4, tz1], [tx1, TEXAS - 1.4, tz1], [tx1, TEXAS - 1.4, tz0],
                    [tx0, TEXAS - 1.4, tz0], [tx0, TEXAS - 1.4, tz1]],
          top_path=[[hx0, HURRICANE - 1.4, hz1], [hx1, HURRICANE - 1.4, hz1], [hx1, HURRICANE - 1.4, hz0],
                    [hx0, HURRICANE - 1.4, hz0], [hx0, HURRICANE - 1.4, hz1]])
    for x in (-96.0, -60.0):
        b.rig("riverboat_roulette", x, MAIN + FLOOR + 3.1, -152.0, 0.0)
    for z, face in ((-139.4, -1), (-164.6, 1)):
        for x0, n in ((-106.0, 9), (-72.0, 7)):
            b.rig("riverboat_slots", x0 + (n - 1) * 1.6, MAIN + FLOOR, z, 0.0, n=n, pitch=3.2, x0=x0,
                  face=face)
    for x in (-86.0, -61.0, -36.0):
        b.rig("riverboat_chandelier", x, TEXAS - 1.0, -152.0, 0.0, drop=1.0, small=1)
    for x in (-206.0, -170.0):
        b.rig("riverboat_chandelier", x, 14.0, 28.0, 0.0, drop=2.6, small=1)
    b.rig("riverboat_chandelier", 0.0, CREST + OFFICE_H, -55.0, 0.0, drop=2.4, small=1)
    b.rig("riverboat_waltz", -62.0, BOILER + FLOOR, -152.0, 0.0, n=4, r=9.0)
    b.rig("riverboat_current", 0.0, WATER_Y, (RIVER_S + RIVER_N) / 2.0, 0.0,
          area=[-280.0, 280.0, RIVER_S + 8.0, RIVER_N - 6.0], n=14,
          runs=[[HULL_R[0] - 22.0, HULL_R[2] - 2.0, WHEEL_C[0] + 16.0, HULL_R[3] + 2.0],
                [BARGES[0][0] - 2.0, BARGES[2][2] - 2.0, TOWBOAT[1] + 2.0, BARGES[0][3]],
                [FERRY[0] - 2.0, FERRY[2] - 2.0, FERRY[1] + 2.0, FERRY[3]],
                [TOWHEAD[0] - 2.0, TOWHEAD[2] - 2.0, TOWHEAD[1] + 2.0, TOWHEAD[3] + 2.0],
                [WRECK[0] - 2.0, WRECK[2] - 2.0, WRECK[1] + 4.0, WRECK[3] + 2.0]])
    b.rig("riverboat_catfish", 10.0, WATER_Y, -194.0, 0.0, area=[-30.0, 130.0, -198.0, -186.0])
    for (x, y, z, n) in ((-120.0, 2.0, -248.0, 18), (-20.0, 3.0, 238.0, 22), (196.0, 3.0, 220.0, 16),
                         (0.0, 4.0, 82.0, 12), (-180.0, 2.0, 180.0, 12)):
        b.rig("riverboat_fireflies", x, y, z, 0.0, n=n, r=34.0)
    b.rig("riverboat_cable", -222.0, LAND_Y + 12.8, -100.0, 0.0, q=[-222.0, 12.8, RIVER_S - 10.0],
          ferry_p=[-230.0, 1.4 + 9.0, -163.0])
    for k, pts in enumerate(moss):
        b.rig("riverboat_moss", pts[0][0], pts[0][1], pts[0][2], 0.0, points=pts, seed=k)
    b.rig("riverboat_egrets", -178.0, BED_Y + 5.0, -204.0, 0.0, n=5, area=[-192.0, -162.0, -206.0, -202.0])
    b.rig("riverboat_egrets", 60.0, 0.0, -246.0, 0.0, n=4, area=[20.0, 110.0, -244.0, -230.0])
    b.rig("riverboat_flag", BOW2[0] + 2.0, MAIN + 12.0, -152.0, 0.0, colour=BELLE_RED, w=4.0)
    b.rig("riverboat_flag", 36.0, OFFICE_ROOF + 17.6, -66.0, 0.0, colour="#3a6a4a", w=5.0)
    b.rig("riverboat_flag", -106.0, STACK_TOP + 3.2, -144.0, 0.0, colour=GILT, w=3.0, pennant=1)
    b.rig("riverboat_flag", 250.0, 3.0 + 9.0 + 1.2 + 12.0, -134.0, 0.0, colour="#2a4a8a", w=3.0)
    b.rig("riverboat_bell", -104.0, TEXAS + 4.8, -152.0, 0.0, big=0)
    b.rig("riverboat_bell", 82.0, 31.2 + 8.0, 137.0, 0.0, big=1)
    b.rig("riverboat_juke", -192.0, 0.0, 223.0, 0.0, area=list(JUKE), box_p=[-208.0, FLOOR + 3.4, 234.6])
    b.rig("riverboat_tire_swing", -150.0 + 2.6 * 1.1 + 2.0, 11.0 - 1.1 - 0.9, 248.0, 0.0, rope=6.6)
    b.rig("riverboat_rockers", -42.0, 1.4, 6.0, 0.0, xs=[-60.0, -54.0, -30.0, -24.0])
    b.rig("riverboat_piano", -116.0, FLOOR + 4.4, 40.0, 0.0)
    b.rig("riverboat_doors", -99.0, 0.0, SALOON_BAR[2], 0.0, w=10.0)
    b.rig("riverboat_fluff", 174.0, 34.0, 122.0, 0.0, n=24, to_p=[120.0, 4.0, 150.0])
    for (x, z, col) in ((-120.0, -192.0, "#c42b20"), (100.0, -190.0, "#2a8a3a"), (250.0, -200.0, "#c42b20"),
                        (-40.0, -208.0, "#2a8a3a")):
        b.rig("riverboat_buoy", x, WATER_Y, z, 0.0, colour=col)
    b.rig("riverboat_clock", 0.0, 4.0 + FLOOR + 15.2, EXCHANGE[3] - 2.3, math.pi, r=2.0)
    b.rig("riverboat_mist", 0.0, WATER_Y + 1.0, -170.0, 0.0, area=[-280.0, 280.0, RIVER_S + 4.0, RIVER_N - 4.0],
          n=10)
    b.rig("riverboat_derrick", -84.0, LAND_Y + 22.0, -106.0, 0.0, boom=18.0)
    for x in (-188.0, -112.0, -64.0):
        b.rig("clothesline", x, 6.8, 186.0, 0.0, w=12.0)
    b.rig("barrel_fire", -174.0, 4.0, 254.0, 0.0)


# ================================================================ spawns
def _zombie_spawns(b: Area) -> None:
    # out of the river, on the far side of it
    for x in (-262.0, -140.0, -60.0, 20.0, 130.0, 250.0):
        b.zombie_spawn(x, -210.0, "water", y=BED_Y)
    # the willows on the far bank
    for x in (-236.0, -150.0, -36.0, 80.0, 190.0, 262.0):
        b.zombie_spawn(x, -262.0, "")
    # the ferry road out of the woods, the west woods
    for (x, z) in ((-240.0, 268.0), (-262.0, 122.0), (-262.0, 24.0)):
        b.zombie_spawn(x, z, "")
    # the cotton field
    for (x, z) in ((-139.5, 270.0), (-60.0, 236.0), (22.5, 270.0), (96.0, 236.0)):
        b.zombie_spawn(x, z, "")
    # among the tombs
    for (x, z) in ((140.0, 252.0), (262.0, 252.0), (242.0, 186.0)):
        b.zombie_spawn(x, z, "graves")
    # the east end: past the gin, the verge, the landing's ends
    for (x, z) in ((266.0, 150.0), (268.0, -26.0), (270.0, -96.0), (-270.0, -96.0)):
        b.zombie_spawn(x, z, "")
    b.zombie_spawn(268.0, -56.0, "", y=CREST + 0.3)
    b.zombie_spawn(-270.0, -56.0, "", y=CREST + 0.3)
