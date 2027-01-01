"""Sandcastle Bay -- a faded, joyful seaside resort on the one hot day of the
year, at blazing noon, where the gulls are the size of dogs and steal
anything small that is not nailed down.

A bay under white cliffs (north is -z, the sea is to the south); every
level is walked, and there is as much under the promenade as on it::

    z -152 == THE CLIFF TOP (35) ====================================================
           the Old Light |  the MODEL VILLAGE   |  the bandstand  | top  | the kite | top
           (the Admiral's|  (a railway, a pier, |  (deckchairs,   | stn  | meadow   | holes
           nest, 59) the |  a model of the      |  the band)      |      |          |
           Lookout hut   |  model village)      |                 |      |          |
    z -104 --- white cliff ---+-------------------------------+ the  +---------------+ the
           |  THE HEADLAND    | THE GRAND HOTEL (16, 29, 41)  | Cut: | the CHIP SHOP | crazy
           |  the smugglers'  | ballroom | lobby | palm court | the  | the ROCK SHOP | golf,
           |  cave inside it  | (rooms 12, 13 and 14 over;    | 99   | (the town     | a hill
           |  (2), a stair up | cellar and a tunnel under)    | steps| square, 15)   | a hole
    z  -42 |  to the Lookout  +=== THE PROMENADE (14) ===== the pier's gate ========= | (15-35)
    z  -14 |                  |[tunnel][aquarium][Sand Counting][deckchairs][pub][stable] the huts
           |  rock pools      |  SANDCASTLE CITY  | under   |  windbreaks, deckchairs,  | life-
           |  (0 to 5)        |  and the kraken   | the     |  Punch and Judy, donkeys  | boat
    z   58 ~~~~~~~~~~~~~~~~~~~~~~~ the tide line ~~~~ pier ~~~~~~~~~~~~~~~~~~~~~~~~~~ | house
           the shallows (-2): sandbars, a raft      THE PIER (14): the arcade, the carousel
           of buoys                                 of sea-horses, then its head:
    z  152 == the open sea ======= ghost train | the end-of-pier theatre | helter-skelter

The beach runs from 2.4 at the foot of the sea wall down to the water in
steps of 0.8; everything under the promenade and the town stands on the
same 2.4 (the arches, the pub, the hotel's cellar, the smugglers' tunnel
and the cave), with ceilings at 13 and more, so nothing is dug.  Ways up
the cliff: the 99 steps; through the hotel and over its footbridge; the
smugglers' stair inside the headland; the path down the headland's end;
and the golf course, a green at a time.

The twist is the gulls (the rules' ``gulls``): a squadron comes in off the
sea, and any small hider with only sky over it is picked up, carried off
and dropped somewhere open.  Anything big, and anything under a roof, a
parasol or the pier, is left alone; a seeker with a bag of chips is not.
"""
from __future__ import annotations

import math
import random
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ..kit import ArenaArea, carve, flight, letters, plate, rect, sign_decal, slab, wall_sign
from . import catalogue as cat
from . import furniture as fx
from .catalogue import B, C, K, M, R, S, place, stamp
from .grounds import Spots, flat, rail, rig, room, wall_with
from .rooms import PAINT, covering, interior, openings, paint, tiled, trim

HALF = (176.0, 152.0)
SKY = {"top": "#66b0f2", "horizon": "#d6f1ff", "sun": [0.34, 0.66, 0.67], "clouds": 0.34,
       "tint": "#fff8ea"}
AMBIENT = "#fff0dc"
GROUND = "#f0d79c"
FOG = 1200.0

Rect = Tuple[float, float, float, float]

# ---------------------------------------------------------------- palette
CREAM = "#fff2d4"
WHITE = "#fffaf0"
RED = "#e23b34"
TURQ = "#2fc0b8"
TURQ_DARK = "#1f938e"
YELLOW = "#ffd23c"
PINK = "#ff8fb4"
CORAL = "#ff7a5c"
SKYB = "#7cc8f4"
NAVY = "#24407a"
MINT = "#a8e6c4"
LILAC = "#c8b0f0"
GOLD = "#e6b83c"
SAND = "#ffdf98"
SAND_B = "#fbd384"
SAND_C = "#ffe8ae"
DAMP = "#eebf6e"
WET = "#dcac5c"
WETTER = "#c89c54"
SEABED = "#b89250"
CASTLE = "#ffcf70"
CASTLE_D = "#eeb252"
CHALK = "#fff8e6"
CHALK_B = "#f6ebd2"
CHALK_D = "#e2d4b4"
FLINT = "#8c8a80"
TURF = "#86cc44"
TURF_D = "#6cb236"
PAVE = "#fae6c0"
PAVE_B = "#ecd4a6"
PAVE_R = "#f09a7c"
PLANK = "#d8a262"
PLANK_B = "#c89152"
TIMBER = "#8a6240"
TIMBER_D = "#64452c"
IRON = "#3c5a64"
IRON_L = "#5a8490"
STEEL = "#aeb6bc"
BRICK = "#c86a4a"
CAVE = "#8a8274"
CAVE_D = "#6e675c"
WARM = "#ffd98a"
GLASS = "#a8dcf0"
WATER = "#3fc0dc"
WATER_D = "#2a96d0"
SEA_FAR = "#2a94d2"
SEABLUE = "#1d5c8c"
WEED = "#5a8a4a"
ROCK = "#9a948a"

# ---------------------------------------------------------------- the plan
DEEP = -6.0                    # what everything stands on
BED, SEA = -2.4, -0.3
S0 = 2.4                       # the top of the beach; every floor under the town
CEIL = 13.0                    # every ceiling under the promenade and the town
PROM, TOWN, TOP = 14.0, 15.0, 35.0
WALL_Z, KERB_Z, CLIFF_Z = -14.0, -42.0, -104.0
HEAD_X = -112.0                # the headland's landward face
HX, HZ = HALF
EX, EZ = HX + 16.0, HZ + 16.0  # out under the edge of the world
T, P = 1.2, 0.6

# under the promenade and the town (all of them 2.4 to 13)
TUN_MOUTH = rect(-110.0, -98.0, -66.0, WALL_Z - T)
AQUA = rect(-94.0, -62.0, -40.0, WALL_Z - T)
SANDO = rect(-58.0, -36.0, -40.0, WALL_Z - T)
PEN = rect(-32.0, -8.0, -40.0, WALL_Z - T)
PUB = rect(2.0, 42.0, -41.0, WALL_Z - T)
STABLE = rect(48.0, 66.0, -38.0, WALL_Z - T)
SECRET = rect(70.0, 150.0, -30.0, -21.0)      # the liquor run behind the huts
SECRET_IN = rect(66.0, 70.0, -30.0, -21.0)    # ... its way in from the stable
HUT8_IN = rect(142.0, 149.0, -21.0, WALL_Z - T)   # ... and out of the back of the last hut
TUNNEL = rect(-124.0, -66.0, -78.0, -66.0)    # the cave to the hotel's cellar
CELLAR = rect(-66.0, -18.0, -90.0, -50.0)
UNDER = [TUN_MOUTH, AQUA, SANDO, PEN, PUB, STABLE, SECRET, SECRET_IN, HUT8_IN, TUNNEL, CELLAR]
CELL_STAIR = rect(-48.0, -22.0, -90.0, -84.0)  # up to the hotel's kitchen
CELL_HOLE = rect(-40.0, -22.0, -90.0, -84.0)
PUB_STAIR = rect(35.0, 42.0, -41.0, -20.0)     # the pub's own way up to the promenade
PUB_HOLE = rect(35.0, 42.0, -41.0, -24.0)
PEN_STAIR = rect(-15.0, -8.0, -40.0, -19.0)    # the deckchair store's
PEN_HOLE = rect(-15.0, -8.0, -40.0, -23.0)

# the headland (its tops step down to the south, a flight at a time)
HEAD_TOPS = [(-EZ, -58.0, TOP), (-58.0, -30.0, 29.0), (-30.0, -6.0, 22.0), (-6.0, 14.0, 15.0),
             (14.0, 30.0, 9.4), (30.0, 44.0, 5.0)]
CAVERN = rect(-170.0, -124.0, -52.0, -8.0)
CAVE_TOP = 18.0
GALLERY = rect(-158.0, -124.0, -78.0, -52.0)   # the cave's north end, toward the tunnel
CAVE_LINK = rect(-138.0, -124.0, -8.0, 12.0)
CAVE_EAST = rect(-124.0, HEAD_X, -2.0, 12.0)   # its way out onto the beach
MOUTH = rect(-166.0, -148.0, -8.0, 44.0)       # and to the sea: the channel, a ledge beside it
CHANNEL = rect(-166.0, -156.0, -8.0, 44.0)
POOL = rect(-168.0, -146.0, -34.0, -8.0)       # the tidal pool inside
SHAFT = rect(-172.0, -158.0, -104.0, -56.0)    # the smugglers' stair, two flights and a landing
SHAFT_UP = rect(-172.0, -158.0, -104.0, -68.0)
SHAFT_WELL = rect(-172.0, -165.0, -86.0, -68.0)
LOOKOUT = rect(-174.0, -154.0, -90.0, -60.0)   # the hut over the top of it
BLOWHOLE = rect(-161.0, -153.0, -25.0, -17.0)  # out through the top of the cave, over the pool

# the hotel
HOTEL = rect(-112.0, -14.0, -92.0, -46.0)
F1, C1, F2, C2, ROOF = 16.0, 28.0, 29.2, 40.0, 41.2
HI = rect(HOTEL[0] + T, HOTEL[1] - T, HOTEL[2] + T, HOTEL[3] - T)
BX, LX = -68.0, -44.0          # the walls between ballroom, lobby and palm court
KZ = -70.0                     # ... and between the palm court and the kitchen

# the Cut
CUT = rect(-10.0, 30.0, -112.0, CLIFF_Z)
STEPS99 = rect(-8.0, 4.0, -112.0, -64.0)
CLIFFRAIL = rect(7.0, 29.0, -112.0, -64.0)

CHIPPY = rect(36.0, 66.0, -90.0, -52.0)
ROCKSHOP = rect(74.0, 98.0, -84.0, -54.0)
GOLF_X = 106.0
GREENS = [(-62.0, KERB_Z, 15.0), (-86.0, -62.0, 20.0), (-108.0, -86.0, 25.0), (-130.0, -108.0, 30.0),
          (-HZ, -130.0, 35.0)]

# the cliff top
LIGHT = (-146.0, -124.0)       # the Old Light, 18 square
VILLAGE = rect(-108.0, -40.0, -149.0, -109.0)
BANDSTAND = (-16.0, -130.0)

# the pier
PIER = PROM
DECK_Z = WALL_Z + 0.6          # the promenade's nosing: where the pier's planks begin
NECK = rect(4.0, 44.0, DECK_Z, 84.0)
PHEAD = rect(-26.0, 74.0, 84.0, 146.0)
HALL = rect(11.0, 37.0, 4.0, 48.0)
CAROUSEL = (24.0, 66.0)
THEATRE = rect(4.0, 40.0, 98.0, 136.0)
SKELTER = (59.0, 107.0)
GHOST = rect(-25.4, -3.4, 92.0, 140.0)
STAGE = rect(74.0, 94.0, 110.0, 144.0)         # the landing stage
STAGE_Y = 2.4

# the beach
MOAT = rect(-72.0, -24.0, 0.0, 44.0)
CASTLE_R = rect(-66.0, -30.0, 6.0, 38.0)       # the big sandcastle's walls
HUTS = rect(74.0, 150.0, WALL_Z, 4.0)
HUT_DECK, HUT_FLOOR = 3.6, 4.0
LIFEBOAT = rect(152.0, HX, WALL_Z, 32.0)
BOAT_FLOOR = 6.0

STRIPES = ["sea_red", "sea_blue", "sea_yellow", "sea_pink"]
PAINTS = [TURQ, YELLOW, PINK, SKYB, CORAL, MINT, LILAC, RED]


# ======================================================= the things to hide as
def _stripes(colours: Sequence[str], w: float, h: float, d: float, y: float, z: float = 0.0,
             n: int = 0) -> List[cat.Part]:
    """A panel of upright stripes, a board to a stripe."""
    n = n or len(colours)
    return [B(-w / 2.0 + (k + 0.5) * w / n, y, z, w / n, h, d, colours[k % len(colours)]) for k in range(n)]


cat.extend("seaside", {
    # ---- small enough for a gull
    "bucket": cat.thing("Seaside bucket", (1.7, 1.9, 1.7), 25, [
        C(0.0, 0.0, 0.0, 1.2, 0.5, 1.2, RED), C(0.0, 0.5, 0.0, 1.36, 0.5, 1.36, RED),
        C(0.0, 1.0, 0.0, 1.52, 0.4, 1.52, RED), C(0.0, 1.4, 0.0, 1.7, 0.16, 1.7, YELLOW),
        M("star", 0.0, 0.45, 0.72, 0.7, 0.7, 0.12, YELLOW),
        B(-0.78, 1.5, 0.0, 0.1, 0.4, 0.1, WHITE), B(0.78, 1.5, 0.0, 0.1, 0.4, 0.1, WHITE),
        B(0.0, 1.8, 0.0, 1.66, 0.1, 0.1, WHITE),
    ], speed=1.14, tags=["small"]),
    "spade": cat.thing("Spade in the sand", (1.2, 2.2, 1.0), 20, [
        S(0.0, 0.0, 0.0, 1.2, 0.5, 1.0, SAND),
        B(0.0, 0.2, 0.0, 0.8, 0.7, 0.16, "#2f7ae0"), B(0.0, 0.9, 0.0, 0.18, 1.0, 0.18, "#c89a5a"),
        B(0.0, 1.9, 0.0, 0.66, 0.2, 0.2, "#2f7ae0"), B(-0.28, 2.02, 0.0, 0.12, 0.16, 0.16, "#2f7ae0"),
        B(0.28, 2.02, 0.0, 0.12, 0.16, 0.16, "#2f7ae0"),
    ], speed=1.15, tags=["small"]),
    "sandcastle": cat.thing("Sandcastle", (2.0, 2.1, 2.0), 35, [
        B(0.0, 0.0, 0.0, 2.0, 0.3, 2.0, CASTLE_D),
        C(-0.55, 0.3, -0.55, 0.8, 1.0, 0.8, CASTLE), C(0.55, 0.3, -0.55, 0.8, 1.0, 0.8, CASTLE),
        C(-0.55, 0.3, 0.55, 0.8, 1.0, 0.8, CASTLE), C(0.55, 0.3, 0.55, 0.8, 1.0, 0.8, CASTLE),
        B(0.0, 0.3, 0.0, 1.2, 0.8, 1.2, CASTLE), C(0.0, 1.1, 0.0, 0.7, 0.5, 0.7, CASTLE),
        B(0.0, 0.3, 0.62, 0.34, 0.5, 0.06, "#8a6430"), C(0.0, 1.6, 0.0, 0.06, 0.5, 0.06, WHITE),
        B(0.16, 1.85, 0.0, 0.3, 0.2, 0.05, RED),
    ], speed=1.08, tags=["small"]),
    "chip_cone": cat.thing("Cone of chips", (1.3, 2.0, 1.3), 20, [
        C(0.0, 0.0, 0.0, 0.5, 0.4, 0.5, WHITE, dec="sea_news", wrap=True),
        C(0.0, 0.4, 0.0, 0.8, 0.4, 0.8, WHITE, dec="sea_news", wrap=True),
        C(0.0, 0.8, 0.0, 1.16, 0.5, 1.16, WHITE, dec="sea_news", wrap=True),
        B(-0.2, 1.0, 0.1, 0.18, 0.86, 0.18, "#f8d060"), B(0.12, 1.0, -0.16, 0.18, 0.96, 0.18, "#f2c048"),
        B(0.28, 1.0, 0.16, 0.18, 0.72, 0.18, "#f8d060"), B(-0.1, 1.0, -0.3, 0.18, 0.8, 0.18, "#f2c048"),
        B(-0.36, 1.0, -0.12, 0.18, 0.62, 0.18, "#f8d868"), B(0.05, 1.0, 0.36, 0.18, 0.6, 0.18, "#f8d868"),
        B(0.4, 1.2, -0.1, 0.1, 0.74, 0.1, "#d8b080"),
    ], speed=1.15, tags=["small", "food", "table"]),
    "thermos": cat.thing("Thermos flask", (0.9, 2.1, 1.0), 25, [
        C(0.0, 0.0, 0.0, 0.8, 0.2, 0.8, IRON), C(0.0, 0.2, 0.0, 0.84, 1.2, 0.84, TURQ, dec="ea_gingham", wrap=True),
        C(0.0, 1.4, 0.0, 0.8, 0.14, 0.8, STEEL, m="metal"), C(0.0, 1.54, 0.0, 0.7, 0.56, 0.7, RED),
        B(0.0, 0.5, 0.46, 0.14, 0.7, 0.08, IRON),
    ], speed=1.14, tags=["small", "table", "not_metal"]),
    "toy_boat": cat.thing("Toy boat", (2.0, 2.2, 1.0), 25, [
        B(0.0, 0.0, 0.0, 1.3, 0.2, 0.6, RED), B(0.0, 0.2, 0.0, 1.8, 0.4, 0.9, RED),
        B(0.0, 0.6, 0.0, 1.9, 0.1, 1.0, WHITE), C(-0.1, 0.7, 0.0, 0.1, 1.5, 0.1, TIMBER),
        B(0.36, 0.84, 0.0, 0.8, 0.44, 0.06, WHITE), B(0.26, 1.28, 0.0, 0.6, 0.4, 0.06, WHITE),
        B(0.14, 1.68, 0.0, 0.36, 0.34, 0.06, WHITE), B(-0.5, 0.84, 0.0, 0.6, 0.5, 0.06, SKYB),
    ], speed=1.12, tags=["small", "table"]),
    "crab": cat.thing("Crab", (2.0, 1.0, 1.4), 15, [
        B(0.0, 0.3, 0.0, 1.0, 0.44, 0.8, "#e8502a"), B(0.0, 0.74, -0.04, 0.8, 0.12, 0.6, "#f06a40"),
        B(-0.62, 0.0, 0.1, 0.14, 0.4, 0.14, "#c83e1e"), B(0.62, 0.0, 0.1, 0.14, 0.4, 0.14, "#c83e1e"),
        B(-0.62, 0.0, -0.26, 0.14, 0.4, 0.14, "#c83e1e"), B(0.62, 0.0, -0.26, 0.14, 0.4, 0.14, "#c83e1e"),
        B(-0.74, 0.36, 0.44, 0.46, 0.36, 0.42, "#f06a40"), B(0.74, 0.36, 0.44, 0.46, 0.36, 0.42, "#f06a40"),
        B(-0.2, 0.74, 0.34, 0.12, 0.24, 0.12, WHITE), B(0.2, 0.74, 0.34, 0.12, 0.24, 0.12, WHITE),
        B(-0.2, 0.84, 0.41, 0.08, 0.1, 0.04, "#1a1a1a"), B(0.2, 0.84, 0.41, 0.08, 0.1, 0.04, "#1a1a1a"),
    ], speed=1.18, tags=["small", "food"]),
    "conch": cat.thing("Giant seashell", (1.9, 1.7, 1.6), 25, [
        S(0.0, 0.0, 0.1, 1.6, 1.3, 1.3, "#f8c8b0"), K(0.0, 0.7, -0.2, 1.0, 1.0, 1.0, "#f0b098"),
        S(0.0, 0.2, 0.42, 1.0, 0.8, 0.7, "#ff9a90"), B(-0.8, 0.3, 0.0, 0.24, 0.3, 0.3, "#f0b098"),
        B(0.8, 0.3, 0.0, 0.24, 0.3, 0.3, "#f0b098"),
    ], speed=1.1, tags=["small"]),
    "sand_jar": cat.thing("Jar of counted sand", (1.2, 1.9, 1.2), 25, [
        C(0.0, 0.0, 0.0, 1.1, 0.16, 1.1, "#d8ecf4"), C(0.0, 0.16, 0.0, 1.06, 0.8, 1.06, SAND),
        C(0.0, 0.96, 0.0, 1.1, 0.5, 1.1, "#d8ecf4"), C(0.0, 1.46, 0.0, 1.16, 0.4, 1.16, RED),
        B(0.0, 0.36, 0.5, 0.8, 0.6, 0.1, WHITE, dec="sea_jar"),
    ], speed=1.12, tags=["small", "table"]),
    "cassette_radio": cat.thing("Cassette radio", (2.0, 1.5, 0.9), 30, [
        B(0.0, 0.0, 0.0, 1.96, 1.1, 0.7, "#f0508c"), C(-0.6, 0.25, 0.36, 0.6, 0.6, 0.1, "#2a2a34", turn=0),
        B(-0.62, 0.2, 0.36, 0.62, 0.66, 0.08, "#2a2a34"), B(0.62, 0.2, 0.36, 0.62, 0.66, 0.08, "#2a2a34"),
        B(0.0, 0.3, 0.36, 0.5, 0.36, 0.1, "#fce870"), B(0.0, 0.84, 0.36, 1.5, 0.12, 0.08, TURQ),
        B(-0.86, 1.1, 0.0, 0.12, 0.3, 0.12, "#2a2a34"), B(0.86, 1.1, 0.0, 0.12, 0.3, 0.12, "#2a2a34"),
        B(0.0, 1.38, 0.0, 1.84, 0.12, 0.16, "#2a2a34"),
    ], speed=1.1, tags=["small", "table"]),
    "flip_flops": cat.thing("Flip-flops", (1.8, 0.7, 1.7), 15, [
        B(-0.48, 0.0, 0.0, 0.74, 0.24, 1.66, TURQ), B(0.48, 0.0, 0.0, 0.74, 0.24, 1.66, TURQ),
        B(-0.48, 0.24, 0.0, 0.62, 0.06, 1.5, YELLOW), B(0.48, 0.24, 0.0, 0.62, 0.06, 1.5, YELLOW),
        B(-0.48, 0.3, 0.25, 0.6, 0.24, 0.16, PINK), B(0.48, 0.3, 0.25, 0.6, 0.24, 0.16, PINK),
        B(-0.48, 0.3, 0.5, 0.12, 0.2, 0.36, PINK), B(0.48, 0.3, 0.5, 0.12, 0.2, 0.36, PINK),
    ], speed=1.18, tags=["small"]),
    "sun_hat": cat.thing("Straw sun hat", (2.0, 1.0, 2.0), 15, [
        C(0.0, 0.0, 0.0, 2.0, 0.14, 2.0, "#f2dc9a"), C(0.0, 0.14, 0.0, 1.14, 0.6, 1.14, "#f6e4a8"),
        C(0.0, 0.16, 0.0, 1.2, 0.24, 1.2, CORAL), S(0.0, 0.54, 0.0, 1.12, 0.42, 1.12, "#f6e4a8"),
        S(0.5, 0.2, 0.34, 0.4, 0.4, 0.3, YELLOW),
    ], speed=1.16, tags=["small", "table"]),
    "china_gull": cat.thing("China gull", (1.3, 2.1, 1.9), 25, [
        B(0.0, 0.0, 0.0, 1.1, 0.24, 1.1, "#d8d0bc"), B(-0.2, 0.24, 0.1, 0.12, 0.3, 0.12, "#f0a030"),
        B(0.2, 0.24, 0.1, 0.12, 0.3, 0.12, "#f0a030"), B(0.0, 0.54, 0.0, 0.8, 0.7, 1.2, WHITE),
        B(-0.45, 0.66, -0.12, 0.12, 0.5, 1.2, "#b4bcc4"), B(0.45, 0.66, -0.12, 0.12, 0.5, 1.2, "#b4bcc4"),
        B(0.0, 0.8, -0.78, 0.5, 0.2, 0.34, "#2a2e34"), B(0.0, 1.2, 0.38, 0.5, 0.36, 0.42, WHITE),
        B(0.0, 1.5, 0.42, 0.6, 0.54, 0.6, WHITE), B(0.0, 1.6, 0.8, 0.2, 0.2, 0.28, "#f8c030"),
        B(-0.31, 1.76, 0.5, 0.04, 0.14, 0.14, "#1a1a1a"), B(0.31, 1.76, 0.5, 0.04, 0.14, 0.14, "#1a1a1a"),
    ], speed=1.1, tags=["small", "gull"]),
    "rock_jar": cat.thing("Jar of seaside rock", (1.2, 2.2, 1.2), 25, [
        C(0.0, 0.0, 0.0, 1.1, 1.1, 1.1, "#c8ecf8"), C(0.0, 1.1, 0.0, 1.16, 0.12, 1.16, STEEL, m="metal"),
        C(-0.22, 0.2, 0.12, 0.24, 1.9, 0.24, PINK, dec="sea_rock", wrap=True),
        C(0.2, 0.2, 0.16, 0.24, 2.0, 0.24, PINK, dec="sea_rock", wrap=True),
        C(0.0, 0.2, -0.22, 0.24, 1.8, 0.24, MINT, dec="sea_rock", wrap=True),
        B(0.0, 0.36, 0.52, 0.7, 0.5, 0.06, WHITE, dec=sign_decal("ROCK", WHITE, RED, 1.4)),
    ], speed=1.12, tags=["small", "food", "table", "not_metal"]),
    "toy_windmills": cat.thing("Bucket of toy windmills", (1.6, 2.2, 1.4), 20, [
        C(0.0, 0.0, 0.0, 1.0, 0.8, 1.0, YELLOW), C(0.0, 0.8, 0.0, 1.1, 0.12, 1.1, RED),
        B(-0.36, 0.8, 0.0, 0.08, 0.9, 0.08, WHITE), B(0.36, 0.8, 0.1, 0.08, 0.6, 0.08, WHITE),
        B(0.04, 0.8, -0.26, 0.08, 1.0, 0.08, WHITE),
        M("pinwheel", -0.36, 1.36, 0.12, 0.84, 0.84, 0.1, RED), M("pinwheel", 0.4, 0.98, 0.24, 0.8, 0.8, 0.1, TURQ),
        M("pinwheel", 0.06, 1.44, -0.12, 0.74, 0.74, 0.1, PINK),
    ], speed=1.12, tags=["small"]),
    "cake_stand": cat.thing("Cream teas", (1.8, 2.2, 1.8), 20, [
        C(0.0, 0.0, 0.0, 0.8, 0.12, 0.8, GOLD), C(0.0, 0.12, 0.0, 0.12, 2.0, 0.12, GOLD),
        C(0.0, 0.4, 0.0, 1.8, 0.1, 1.8, WHITE), C(0.0, 1.2, 0.0, 1.24, 0.1, 1.24, WHITE),
        B(-0.5, 0.5, 0.3, 0.5, 0.34, 0.5, "#d8a050"), B(0.5, 0.5, 0.2, 0.5, 0.34, 0.5, "#d8a050"),
        B(0.0, 0.5, -0.5, 0.5, 0.34, 0.5, "#e8b868"), B(-0.5, 0.84, 0.3, 0.4, 0.1, 0.4, WHITE),
        B(0.5, 0.84, 0.2, 0.4, 0.1, 0.4, RED), B(0.0, 0.84, -0.5, 0.4, 0.1, 0.4, WHITE),
        S(-0.3, 1.3, 0.1, 0.4, 0.4, 0.4, PINK), S(0.3, 1.3, 0.0, 0.4, 0.4, 0.4, YELLOW),
        S(0.0, 1.3, 0.34, 0.36, 0.36, 0.36, MINT), S(0.0, 2.0, 0.0, 0.24, 0.2, 0.24, GOLD),
    ], speed=1.08, tags=["small", "food", "table"]),
    "bottle_note": cat.thing("Message in a bottle", (0.9, 2.0, 0.9), 20, [
        S(0.0, 0.0, 0.0, 0.9, 0.3, 0.9, SAND), C(0.0, 0.1, 0.0, 0.76, 1.0, 0.76, "#8ad8b0", m="glass", a=0.7),
        C(0.0, 0.2, 0.0, 0.3, 0.8, 0.3, CREAM), K(0.0, 1.1, 0.0, 0.76, 0.4, 0.76, "#8ad8b0"),
        C(0.0, 1.3, 0.0, 0.3, 0.5, 0.3, "#8ad8b0"), C(0.0, 1.76, 0.0, 0.26, 0.24, 0.26, "#a87848"),
    ], speed=1.14, tags=["small"]),
    "snorkel": cat.thing("Mask and snorkel", (1.7, 1.5, 1.0), 15, [
        B(0.0, 0.0, 0.0, 1.3, 0.2, 0.9, "#2a3a4a"), B(0.0, 0.2, 0.0, 1.3, 0.8, 0.5, "#2f8ae0"),
        B(0.0, 0.34, 0.26, 1.04, 0.52, 0.08, "#bfe8f8"), B(0.0, 0.2, 0.3, 0.3, 0.3, 0.2, "#2f8ae0"),
        C(0.74, 0.1, 0.0, 0.2, 1.2, 0.2, YELLOW), C(0.74, 1.3, 0.0, 0.22, 0.2, 0.22, RED),
        B(-0.74, 0.5, 0.0, 0.14, 0.2, 0.6, "#2a3a4a"),
    ], speed=1.15, tags=["small"]),
    "shell_box": cat.thing("Shell-covered box", (1.9, 1.3, 1.5), 25, [
        B(0.0, 0.0, 0.0, 1.8, 0.8, 1.4, "#e8d4b0"), B(0.0, 0.8, 0.0, 1.88, 0.24, 1.48, "#f0e0c0"),
        S(-0.5, 0.2, 0.7, 0.44, 0.4, 0.1, PINK), S(0.0, 0.16, 0.7, 0.5, 0.46, 0.1, CORAL),
        S(0.5, 0.2, 0.7, 0.44, 0.4, 0.1, LILAC), S(-0.4, 1.0, 0.0, 0.5, 0.26, 0.5, WHITE),
        S(0.4, 1.0, 0.1, 0.5, 0.28, 0.5, PINK), S(0.0, 1.0, -0.3, 0.46, 0.24, 0.46, YELLOW),
    ], speed=1.12, tags=["small", "table"]),
    "whelks": cat.thing("Tub of whelks", (1.7, 1.2, 1.7), 20, [
        C(0.0, 0.0, 0.0, 1.5, 0.7, 1.5, SKYB), C(0.0, 0.7, 0.0, 1.64, 0.1, 1.64, WHITE),
        S(-0.3, 0.7, 0.1, 0.56, 0.4, 0.5, "#d8c0a0"), S(0.3, 0.7, 0.2, 0.5, 0.42, 0.5, "#c8a888"),
        S(0.0, 0.7, -0.34, 0.56, 0.44, 0.5, "#e0ccb0"), B(0.5, 0.8, -0.2, 0.08, 0.4, 0.08, "#d8b080"),
    ], speed=1.12, tags=["small", "food", "table"]),
    # ---- too big for a gull, but not for you
    "deckchair": cat.thing("Striped deckchair", (2.4, 3.4, 3.0), 50, [
        B(-1.0, 0.0, 0.0, 0.2, 0.2, 2.8, "#c89a5a"), B(1.0, 0.0, 0.0, 0.2, 0.2, 2.8, "#c89a5a"),
        B(-1.0, 0.2, 1.1, 0.2, 1.0, 0.2, "#c89a5a"), B(1.0, 0.2, 1.1, 0.2, 1.0, 0.2, "#c89a5a"),
        B(-1.0, 0.2, -0.9, 0.2, 3.2, 0.2, "#c89a5a"), B(1.0, 0.2, -0.9, 0.2, 3.2, 0.2, "#c89a5a"),
        B(0.0, 1.0, 0.98, 1.8, 0.12, 0.6, WHITE, dec="sea_red"), B(0.0, 0.84, 0.4, 1.8, 0.12, 0.62, RED),
        B(0.0, 0.96, -0.2, 1.8, 0.14, 0.62, WHITE), B(0.0, 1.1, -0.62, 1.8, 0.7, 0.14, RED),
        B(0.0, 1.8, -0.76, 1.8, 0.7, 0.14, WHITE), B(0.0, 2.5, -0.9, 1.8, 0.7, 0.14, RED),
        B(0.0, 3.2, -0.9, 2.2, 0.2, 0.2, "#c89a5a"),
    ], tags=["sit"]),
    "deckchair_blue": cat.thing("Blue deckchair", (2.4, 3.4, 3.0), 50, [
        B(-1.0, 0.0, 0.0, 0.2, 0.2, 2.8, "#c89a5a"), B(1.0, 0.0, 0.0, 0.2, 0.2, 2.8, "#c89a5a"),
        B(-1.0, 0.2, 1.1, 0.2, 1.0, 0.2, "#c89a5a"), B(1.0, 0.2, 1.1, 0.2, 1.0, 0.2, "#c89a5a"),
        B(-1.0, 0.2, -0.9, 0.2, 3.2, 0.2, "#c89a5a"), B(1.0, 0.2, -0.9, 0.2, 3.2, 0.2, "#c89a5a"),
        B(0.0, 1.0, 0.98, 1.8, 0.12, 0.6, WHITE, dec="sea_blue"), B(0.0, 0.84, 0.4, 1.8, 0.12, 0.62, "#2f7ae0"),
        B(0.0, 0.96, -0.2, 1.8, 0.14, 0.62, YELLOW), B(0.0, 1.1, -0.62, 1.8, 0.7, 0.14, "#2f7ae0"),
        B(0.0, 1.8, -0.76, 1.8, 0.7, 0.14, YELLOW), B(0.0, 2.5, -0.9, 1.8, 0.7, 0.14, "#2f7ae0"),
        B(0.0, 3.2, -0.9, 2.2, 0.2, 0.2, "#c89a5a"),
    ], tags=["sit"]),
    "crab_pot": cat.thing("Lobster pot", (2.4, 1.9, 2.0), 40, [
        B(0.0, 0.0, 0.0, 2.3, 0.2, 1.9, TIMBER), B(0.0, 0.2, 0.0, 2.1, 0.9, 1.7, "#4a7a6a", dec="netting"),
        B(0.0, 1.1, 0.0, 2.1, 0.4, 1.2, "#4a7a6a", dec="netting"), B(-1.08, 0.2, 0.0, 0.12, 1.0, 1.8, TIMBER),
        B(1.08, 0.2, 0.0, 0.12, 1.0, 1.8, TIMBER), B(0.0, 0.2, 0.0, 0.12, 1.36, 1.8, TIMBER),
        S(0.6, 1.4, 0.0, 0.5, 0.5, 0.5, "#ff7a2a"),
    ], speed=1.05),
    "picnic_basket": cat.thing("Picnic basket", (2.3, 2.0, 1.6), 40, [
        B(0.0, 0.0, 0.0, 2.1, 1.1, 1.4, "#c88a4a", dec="wicker"), B(0.0, 1.1, 0.0, 2.2, 0.14, 1.5, "#a86e34"),
        B(-0.5, 1.24, 0.1, 1.0, 0.06, 1.36, WHITE, dec="ea_gingham"),
        B(-0.98, 1.1, 0.0, 0.14, 0.76, 0.2, "#a86e34"), B(0.98, 1.1, 0.0, 0.14, 0.76, 0.2, "#a86e34"),
        B(0.0, 1.8, 0.0, 2.1, 0.16, 0.2, "#a86e34"), C(0.4, 1.2, -0.3, 0.3, 0.6, 0.3, "#3a8a4a"),
        S(0.62, 1.2, 0.3, 0.44, 0.4, 0.44, RED),
    ], speed=1.05, tags=["food"]),
    "postcard_rack": cat.thing("Postcard rack", (2.0, 5.0, 2.0), 55, [
        C(0.0, 0.0, 0.0, 1.6, 0.2, 1.6, IRON, m="metal"), C(0.0, 0.2, 0.0, 0.24, 4.4, 0.24, IRON, m="metal"),
        B(0.0, 1.0, 0.0, 1.5, 3.2, 1.5, WHITE), B(0.0, 1.1, 0.77, 1.4, 3.0, 0.06, WHITE, dec="sea_cards"),
        B(0.77, 1.1, 0.0, 1.4, 3.0, 0.06, WHITE, dec="sea_cards", turn=1),
        B(-0.77, 1.1, 0.0, 1.4, 3.0, 0.06, WHITE, dec="sea_cards", turn=3),
        B(0.0, 1.1, -0.77, 1.4, 3.0, 0.06, WHITE, dec="sea_cards", turn=2),
        B(0.0, 4.3, 0.0, 1.9, 0.6, 0.3, YELLOW, dec=sign_decal("CARDS 5p", YELLOW, RED, 3.0)),
    ], tags=["tall"]),
    "payscope": cat.thing("Pay telescope", (1.5, 4.8, 2.2), 60, [
        C(0.0, 0.0, 0.0, 1.4, 0.3, 1.4, TURQ_DARK), C(0.0, 0.3, 0.0, 0.7, 2.7, 0.7, TURQ_DARK),
        B(0.0, 3.0, 0.0, 1.0, 1.4, 1.2, TURQ), B(0.0, 3.3, 0.62, 0.6, 0.6, 0.08, GOLD, m="metal"),
        B(0.0, 3.8, 0.1, 0.66, 0.6, 2.0, "#e8e0c8"), B(0.0, 3.9, 1.0, 0.76, 0.5, 0.2, "#2a2a30"),
        B(0.0, 4.4, 0.0, 1.0, 0.3, 1.2, TURQ_DARK), B(0.0, 1.4, 0.36, 0.5, 0.7, 0.06, WHITE, dec=sign_decal("10p", WHITE, NAVY, 0.7)),
    ], tags=["tall"]),
    "penny_slot": cat.thing("Penny slot machine", (2.2, 5.6, 1.6), 80, [
        B(0.0, 0.0, 0.0, 2.0, 1.8, 1.4, "#a83a2a"), B(0.0, 1.8, 0.0, 2.2, 0.2, 1.6, GOLD),
        B(0.0, 2.0, 0.0, 2.0, 3.0, 1.2, "#c8482e"), B(0.0, 2.3, 0.61, 1.7, 2.4, 0.06, WHITE, dec="sea_slot"),
        B(0.0, 5.0, 0.0, 2.1, 0.5, 1.4, GOLD, dec=sign_decal("A PENNY A GO", GOLD, "#7a1a14", 4.0)),
        B(0.0, 0.4, 0.71, 1.3, 1.0, 0.06, "#7a241a"), B(1.0, 2.6, 0.5, 0.18, 0.7, 0.4, STEEL, m="metal"),
        S(0.95, 3.3, 0.55, 0.3, 0.3, 0.3, RED),
    ], speed=0.92, tags=["tall"]),
    "golf_flag": cat.thing("Golf flag", (2.0, 5.2, 1.4), 30, [
        C(0.0, 0.0, 0.0, 1.4, 0.2, 1.4, TURF_D), C(0.0, 0.2, 0.0, 0.16, 5.0, 0.16, WHITE),
        B(0.46, 4.2, 0.0, 0.86, 0.9, 0.08, RED), B(0.46, 4.4, 0.05, 0.4, 0.5, 0.04, WHITE),
        S(-0.4, 0.14, 0.3, 0.34, 0.34, 0.34, WHITE),
    ], speed=1.1, tags=["tall"]),
    "buoy": cat.thing("Channel buoy", (2.6, 4.2, 2.6), 80, [
        C(0.0, 0.0, 0.0, 2.2, 0.5, 2.2, RED), C(0.0, 0.5, 0.0, 2.6, 0.7, 2.6, RED), C(0.0, 1.2, 0.0, 1.9, 0.4, 1.9, WHITE),
        B(-0.5, 1.6, 0.0, 0.2, 1.6, 0.2, IRON), B(0.5, 1.6, 0.0, 0.2, 1.6, 0.2, IRON),
        B(0.0, 1.6, -0.5, 0.2, 1.6, 0.2, IRON), B(0.0, 1.6, 0.5, 0.2, 1.6, 0.2, IRON),
        C(0.0, 3.2, 0.0, 1.4, 0.24, 1.4, IRON), C(0.0, 3.44, 0.0, 0.6, 0.56, 0.6, YELLOW),
        M("bell", 0.0, 2.3, 0.0, 0.7, 0.8, 0.7, GOLD),
    ], speed=0.94),
    "flamingo": cat.thing("Inflatable flamingo", (2.6, 3.2, 3.2), 45, [
        C(0.0, 0.0, 0.0, 2.6, 0.8, 2.6, "#ff80b0"), C(0.0, 0.8, 0.0, 1.5, 0.04, 1.5, "#e85a90"),
        B(0.0, 0.6, 1.1, 0.6, 1.7, 0.6, "#ff80b0"), B(0.0, 2.1, 0.94, 0.7, 0.7, 0.8, "#ff80b0"),
        B(0.0, 2.7, 1.0, 0.7, 0.5, 0.9, "#ff94be"), B(0.0, 2.3, 1.45, 0.4, 0.4, 0.2, WHITE),
        B(0.0, 2.14, 1.5, 0.36, 0.2, 0.2, "#1a1a1a"), B(-0.36, 2.76, 1.2, 0.04, 0.2, 0.2, "#1a1a1a"),
        B(0.36, 2.76, 1.2, 0.04, 0.2, 0.2, "#1a1a1a"), B(0.0, 0.7, -1.2, 0.8, 0.7, 0.5, "#ff94be"),
        B(-1.0, 0.7, -0.2, 0.4, 0.5, 1.4, "#ff94be"), B(1.0, 0.7, -0.2, 0.4, 0.5, 1.4, "#ff94be"),
    ], speed=1.06),
    "rubber_ring": cat.thing("Rubber ring", (2.4, 0.8, 2.4), 25, [
        C(0.0, 0.0, 0.0, 2.4, 0.66, 2.4, "#ffb03a", dec="sea_red", wrap=True), C(0.0, 0.66, 0.0, 1.2, 0.05, 1.2, SAND),
        B(0.0, 0.62, 0.86, 0.5, 0.16, 0.3, WHITE), B(0.0, 0.62, -0.86, 0.5, 0.16, 0.3, WHITE),
    ], speed=1.14),
    "surfboard": cat.thing("Surfboard", (1.6, 5.8, 1.0), 45, [
        S(0.0, 0.0, 0.0, 1.6, 0.6, 1.0, SAND), B(0.0, 0.3, 0.0, 1.0, 0.7, 0.24, TURQ),
        B(0.0, 1.0, 0.0, 1.3, 3.2, 0.24, TURQ), B(0.0, 4.2, 0.0, 1.1, 0.8, 0.24, TURQ),
        B(0.0, 5.0, 0.0, 0.7, 0.8, 0.24, TURQ), B(0.0, 1.0, 0.13, 0.3, 4.2, 0.04, YELLOW),
        B(0.0, 2.2, 0.15, 1.3, 0.5, 0.04, CORAL),
    ], speed=1.04, tags=["tall"]),
    "model_house": cat.thing("Model house", (2.6, 3.0, 2.2), 60, [
        B(0.0, 0.0, 0.0, 2.3, 1.7, 1.9, CREAM), B(0.0, 0.1, 0.97, 2.2, 1.5, 0.06, WHITE, dec="sea_front1"),
        B(0.0, 1.7, 0.0, 2.6, 0.24, 2.2, "#b8482e"), B(0.0, 1.94, 0.0, 2.6, 0.4, 1.5, "#b8482e"),
        B(0.0, 2.34, 0.0, 2.6, 0.36, 0.8, "#b8482e"), B(0.7, 2.3, 0.0, 0.4, 0.7, 0.4, BRICK),
    ], tags=["model"]),
    "model_shop": cat.thing("Model shop", (2.4, 3.2, 2.2), 60, [
        B(0.0, 0.0, 0.0, 2.2, 2.6, 1.9, SKYB), B(0.0, 0.1, 0.97, 2.1, 2.4, 0.06, WHITE, dec="sea_front2"),
        B(0.0, 2.6, 0.0, 2.4, 0.24, 2.1, WHITE), B(0.0, 2.84, -0.2, 1.6, 0.36, 1.2, "#6a7a8a"),
        B(0.0, 1.1, 1.04, 2.1, 0.16, 0.1, RED),
    ], tags=["model"]),
    "model_church": cat.thing("Model church", (2.2, 5.0, 3.4), 80, [
        B(0.0, 0.0, 0.5, 1.8, 1.7, 2.3, "#c8c0b0"), B(0.0, 1.7, 0.5, 2.0, 0.4, 2.3, "#6a6a72"),
        B(0.0, 2.1, 0.5, 1.2, 0.4, 2.3, "#6a6a72"), B(0.0, 0.0, -1.0, 1.4, 3.2, 1.3, "#c8c0b0"),
        B(0.0, 3.2, -1.0, 1.6, 0.2, 1.4, "#a8a090"), K(0.0, 3.4, -1.0, 1.2, 1.6, 1.2, "#6a6a72"),
        B(-0.92, 0.5, 0.9, 0.06, 0.8, 0.5, "#e8b84a"), B(0.92, 0.5, 0.9, 0.06, 0.8, 0.5, "#e8b84a"),
        B(-0.92, 0.5, 0.0, 0.06, 0.8, 0.5, "#7ab0e8"), B(0.92, 0.5, 0.0, 0.06, 0.8, 0.5, "#7ab0e8"),
        B(0.0, 0.0, 1.66, 0.6, 1.0, 0.06, TIMBER_D),
    ], speed=0.95, tags=["model"]),
    "bathing_machine": cat.thing("Model bathing machine", (2.4, 3.8, 3.4), 80, [
        C(-1.05, 0.0, 0.8, 0.26, 1.2, 1.2, TIMBER_D), C(1.05, 0.0, 0.8, 0.26, 1.2, 1.2, TIMBER_D),
        C(-1.05, 0.0, -0.8, 0.26, 1.2, 1.2, TIMBER_D), C(1.05, 0.0, -0.8, 0.26, 1.2, 1.2, TIMBER_D),
        B(0.0, 0.9, 0.0, 1.7, 0.2, 2.8, TIMBER), B(0.0, 1.1, 0.0, 1.7, 1.8, 2.4, WHITE, dec="sea_blue", wrap=True),
        B(0.0, 2.9, 0.0, 2.1, 0.2, 2.9, TURQ), B(0.0, 3.1, 0.0, 1.5, 0.24, 2.9, TURQ), B(0.0, 3.34, 0.0, 0.8, 0.24, 2.9, TURQ),
        B(0.0, 1.2, 1.23, 0.8, 1.5, 0.06, RED), B(0.0, 0.4, 1.4, 1.0, 0.2, 0.5, TIMBER),
        B(0.0, 3.58, 0.0, 0.2, 0.22, 0.2, GOLD),
    ], speed=0.95, tags=["model"]),
    "anchor": cat.thing("Anchor", (2.8, 3.6, 1.0), 70, [
        B(0.0, 0.0, 0.0, 1.6, 0.4, 1.0, "#a89a88"), B(0.0, 0.4, 0.0, 0.4, 2.5, 0.36, IRON, m="metal"),
        B(0.0, 2.3, 0.0, 1.6, 0.26, 0.3, TIMBER), B(0.0, 0.5, 0.0, 2.2, 0.4, 0.36, IRON, m="metal"),
        B(-1.2, 0.6, 0.0, 0.3, 0.9, 0.36, IRON, m="metal"), B(1.2, 0.6, 0.0, 0.3, 0.9, 0.36, IRON, m="metal"),
        B(0.0, 2.9, 0.0, 0.7, 0.14, 0.2, IRON, m="metal"), B(-0.3, 3.04, 0.0, 0.14, 0.4, 0.2, IRON, m="metal"),
        B(0.3, 3.04, 0.0, 0.14, 0.4, 0.2, IRON, m="metal"), B(0.0, 3.44, 0.0, 0.74, 0.14, 0.2, IRON, m="metal"),
    ], speed=0.94, tags=["metal"]),
    "ships_wheel": cat.thing("Ship's wheel", (2.8, 4.2, 1.2), 60, [
        B(0.0, 0.0, 0.0, 1.2, 0.3, 1.2, TIMBER_D), B(0.0, 0.3, -0.2, 0.7, 2.6, 0.6, TIMBER_D),
        B(0.0, 2.6, 0.2, 2.8, 0.2, 0.2, TIMBER), B(0.0, 1.3, 0.2, 0.2, 2.8, 0.2, TIMBER),
        B(-0.8, 1.8, 0.24, 0.24, 1.8, 0.2, "#a87848"), B(0.8, 1.8, 0.24, 0.24, 1.8, 0.2, "#a87848"),
        B(0.0, 1.76, 0.24, 1.8, 0.24, 0.2, "#a87848"), B(0.0, 3.42, 0.24, 1.8, 0.24, 0.2, "#a87848"),
        C(0.0, 2.45, 0.3, 0.5, 0.5, 0.4, GOLD, m="metal"),
    ], tags=["tall"]),
    "music_stand": cat.thing("Music stand", (1.8, 4.0, 1.4), 30, [
        C(0.0, 0.0, 0.0, 1.4, 0.16, 1.4, IRON), C(0.0, 0.16, 0.0, 0.16, 2.6, 0.16, IRON),
        B(0.0, 2.6, 0.1, 1.7, 1.2, 0.14, TIMBER_D), B(0.0, 2.7, 0.0, 1.5, 1.2, 0.08, WHITE, dec="jl_staves", turn=2),
        B(0.0, 2.6, -0.1, 1.7, 0.14, 0.3, TIMBER_D),
    ], speed=1.08, tags=["tall"]),
    "euphonium": cat.thing("Euphonium", (1.7, 3.0, 1.5), 45, [
        C(0.0, 0.0, 0.0, 1.0, 0.5, 1.0, "#e8b838", m="metal"), C(0.0, 0.5, 0.0, 0.8, 1.2, 0.8, "#e8b838", m="metal"),
        M("flare", 0.0, 1.7, 0.0, 1.7, 1.3, 1.5, "#f2c848", m="metal"), B(0.52, 0.5, 0.2, 0.24, 1.4, 0.24, "#d8a428", m="metal"),
        B(0.4, 1.8, 0.4, 0.5, 0.16, 0.2, "#d8a428", m="metal"), B(-0.5, 0.6, 0.2, 0.2, 0.9, 0.6, "#d8a428", m="metal"),
    ], tags=["metal"]),
    "candy_floss": cat.thing("Candy floss", (2.0, 3.6, 2.0), 25, [
        C(0.0, 0.0, 0.0, 1.0, 0.3, 1.0, WHITE), C(0.0, 0.3, 0.0, 0.16, 1.4, 0.16, WHITE),
        S(0.0, 1.4, 0.0, 1.9, 1.7, 1.9, "#ffb0d4"), S(0.1, 2.4, 0.0, 1.3, 1.2, 1.3, "#ffc4e0"),
        S(-0.3, 1.9, 0.4, 0.8, 0.8, 0.8, "#ff9cc8"),
    ], speed=1.12, tags=["food"]),
    "ice_cream": cat.thing("Giant ice cream", (2.0, 5.0, 2.0), 45, [
        C(0.0, 0.0, 0.0, 1.4, 0.3, 1.4, WHITE), C(0.0, 0.3, 0.0, 0.7, 0.7, 0.7, "#e8a84a", dec="ea_wicker", wrap=True),
        C(0.0, 1.0, 0.0, 1.1, 0.8, 1.1, "#e8a84a", dec="ea_wicker", wrap=True),
        C(0.0, 1.8, 0.0, 1.5, 0.8, 1.5, "#f0b45a", dec="ea_wicker", wrap=True),
        S(0.0, 2.4, 0.0, 2.0, 1.2, 2.0, "#fff4dc"), S(0.0, 3.1, 0.0, 1.5, 1.0, 1.5, "#fff4dc"),
        S(0.0, 3.8, 0.0, 0.9, 0.8, 0.9, "#fff4dc"), B(0.5, 3.3, 0.0, 0.34, 1.6, 0.34, "#7a4a28"),
        S(-0.5, 2.7, 0.7, 0.4, 0.5, 0.3, RED),
    ], tags=["tall", "food"]),
    "donkey_saddle": cat.thing("Donkey saddle", (2.0, 3.6, 2.6), 55, [
        B(-0.7, 0.0, 0.9, 0.2, 2.0, 0.2, TIMBER), B(0.7, 0.0, 0.9, 0.2, 2.0, 0.2, TIMBER),
        B(-0.7, 0.0, -0.9, 0.2, 2.0, 0.2, TIMBER), B(0.7, 0.0, -0.9, 0.2, 2.0, 0.2, TIMBER),
        B(0.0, 2.0, 0.0, 1.4, 0.5, 2.4, TIMBER), B(0.0, 2.5, 0.0, 1.9, 0.14, 1.8, RED),
        B(-0.92, 1.5, 0.0, 0.14, 1.0, 1.8, RED), B(0.92, 1.5, 0.0, 0.14, 1.0, 1.8, RED),
        B(0.0, 2.64, 0.0, 1.0, 0.36, 1.4, "#8a4a24"), B(0.0, 3.0, -0.6, 1.0, 0.5, 0.24, "#8a4a24"),
        B(0.0, 3.0, 0.6, 0.4, 0.6, 0.24, "#8a4a24"), B(0.0, 1.6, 1.0, 1.0, 0.4, 0.06, YELLOW, dec=sign_decal("GERALD", YELLOW, RED, 2.5)),
    ], tags=["sit"]),
    "bath_chair": cat.thing("Bath chair", (2.6, 4.4, 3.4), 80, [
        C(-1.14, 0.0, -0.5, 0.24, 2.0, 2.0, TIMBER_D), C(1.14, 0.0, -0.5, 0.24, 2.0, 2.0, TIMBER_D),
        C(0.0, 0.0, 1.3, 0.2, 0.9, 0.8, TIMBER_D), B(0.0, 1.0, 0.2, 1.8, 0.8, 2.0, "#7a5a34", dec="wicker"),
        R(0.0, 1.8, 0.2, 1.6, 0.3, 1.5, NAVY), B(0.0, 1.8, -0.9, 1.8, 1.7, 0.3, "#7a5a34", dec="wicker"),
        B(0.0, 3.5, -0.5, 2.0, 0.24, 1.2, "#2a2a34"), B(0.0, 3.74, -0.6, 1.8, 0.24, 1.0, "#2a2a34"),
        B(0.0, 2.6, -1.05, 2.0, 1.0, 0.1, "#2a2a34"), B(0.0, 2.9, -1.4, 1.4, 0.16, 0.5, TIMBER_D),
        B(0.0, 0.9, 1.1, 0.24, 0.3, 0.8, IRON),
    ], speed=0.95, tags=["sit"]),
    "bollard": cat.thing("Bollard", (1.6, 2.6, 1.6), 80, [
        C(0.0, 0.0, 0.0, 1.5, 0.3, 1.5, "#2a3038", m="metal"), C(0.0, 0.3, 0.0, 1.0, 1.6, 1.0, "#2a3038", m="metal"),
        C(0.0, 1.9, 0.0, 1.5, 0.5, 1.5, "#2a3038", m="metal"), C(0.0, 2.4, 0.0, 1.1, 0.16, 1.1, WHITE),
        C(0.0, 0.9, 0.0, 1.3, 0.4, 1.3, "#d8c088"),
    ], speed=0.95, tags=["metal"]),
    "oilskins": cat.thing("Oilskins on a hook", (2.2, 5.8, 1.4), 70, [
        B(-0.4, 0.0, 0.1, 0.6, 1.1, 0.9, "#2a2a30"), B(0.4, 0.0, 0.1, 0.6, 1.1, 0.9, "#2a2a30"),
        B(0.0, 1.1, 0.0, 1.5, 1.5, 0.8, "#f8c820"), B(0.0, 2.6, 0.0, 1.8, 1.8, 0.9, "#f8c820"),
        B(-0.98, 2.4, 0.0, 0.24, 1.9, 0.6, "#e8b410"), B(0.98, 2.4, 0.0, 0.24, 1.9, 0.6, "#e8b410"),
        B(0.0, 2.6, 0.46, 0.1, 1.7, 0.04, "#8a6a10"), C(0.0, 4.4, 0.0, 1.4, 0.14, 1.4, "#e8b410"),
        S(0.0, 4.4, 0.0, 1.1, 0.8, 1.1, "#f8c820"), B(0.0, 5.0, -0.4, 0.14, 0.8, 0.14, IRON),
        B(0.0, 5.6, -0.4, 1.0, 0.2, 0.3, TIMBER),
    ], speed=0.98, tags=["tall"]),
    "life_jackets": cat.thing("Life jackets", (2.6, 4.4, 1.4), 60, [
        B(-1.2, 0.0, 0.0, 0.16, 4.2, 0.2, IRON), B(1.2, 0.0, 0.0, 0.16, 4.2, 0.2, IRON),
        B(0.0, 4.1, 0.0, 2.56, 0.2, 0.2, IRON), B(-1.2, 0.0, 0.0, 0.2, 0.2, 1.4, IRON), B(1.2, 0.0, 0.0, 0.2, 0.2, 1.4, IRON),
        R(-0.6, 2.1, 0.0, 1.0, 1.9, 0.7, "#ff7a1e"), R(0.6, 2.1, 0.0, 1.0, 1.9, 0.7, "#ff7a1e"),
        B(-0.6, 2.8, 0.36, 0.9, 0.2, 0.04, WHITE), B(0.6, 2.8, 0.36, 0.9, 0.2, 0.04, WHITE),
    ], tags=["tall"]),
    # ---- big
    "parasol": cat.thing("Beach parasol", (3.6, 6.2, 3.6), 50, [
        S(0.0, 0.0, 0.0, 1.4, 0.6, 1.4, SAND), C(0.0, 0.2, 0.0, 0.24, 5.6, 0.24, WHITE),
        C(0.0, 4.6, 0.0, 3.6, 0.3, 3.6, RED), C(0.0, 4.9, 0.0, 2.8, 0.3, 2.8, WHITE), C(0.0, 5.2, 0.0, 1.9, 0.3, 1.9, RED),
        C(0.0, 5.5, 0.0, 1.0, 0.3, 1.0, WHITE), S(0.0, 5.8, 0.0, 0.4, 0.4, 0.4, YELLOW),
    ], speed=1.02, tags=["tall", "roof"]),
    "parasol_turq": cat.thing("Turquoise parasol", (3.6, 6.2, 3.6), 50, [
        S(0.0, 0.0, 0.0, 1.4, 0.6, 1.4, SAND), C(0.0, 0.2, 0.0, 0.24, 5.6, 0.24, WHITE),
        C(0.0, 4.6, 0.0, 3.6, 0.3, 3.6, TURQ), C(0.0, 4.9, 0.0, 2.8, 0.3, 2.8, YELLOW), C(0.0, 5.2, 0.0, 1.9, 0.3, 1.9, TURQ),
        C(0.0, 5.5, 0.0, 1.0, 0.3, 1.0, YELLOW), S(0.0, 5.8, 0.0, 0.4, 0.4, 0.4, RED),
    ], speed=1.02, tags=["tall", "roof"]),
    "windbreak": cat.thing("Windbreak", (3.6, 3.8, 0.8), 45,
                           _stripes([RED, WHITE, YELLOW, WHITE, TURQ, WHITE], 3.4, 2.9, 0.1, 0.4) + [
        C(-1.7, 0.0, 0.0, 0.18, 3.8, 0.18, TIMBER), C(-0.56, 0.0, 0.08, 0.18, 3.8, 0.18, TIMBER),
        C(0.56, 0.0, 0.08, 0.18, 3.8, 0.18, TIMBER), C(1.7, 0.0, 0.0, 0.18, 3.8, 0.18, TIMBER),
    ], tags=[]),
    "whelk_stall": cat.thing("Whelk stall", (3.6, 6.2, 2.8), 100, [
        B(0.0, 0.0, 0.0, 3.4, 2.8, 2.2, WHITE, dec="sea_blue"), B(0.0, 2.8, 0.1, 3.6, 0.2, 2.6, TURQ),
        B(-1.6, 3.0, 0.9, 0.2, 2.2, 0.2, WHITE), B(1.6, 3.0, 0.9, 0.2, 2.2, 0.2, WHITE),
        B(-1.6, 3.0, -0.9, 0.2, 2.2, 0.2, WHITE), B(1.6, 3.0, -0.9, 0.2, 2.2, 0.2, WHITE),
        B(0.0, 5.2, 0.0, 3.6, 0.3, 2.8, RED), B(0.0, 5.5, 0.0, 3.0, 0.3, 2.0, WHITE),
        B(0.0, 5.76, 0.3, 2.6, 0.44, 0.2, YELLOW, dec=sign_decal("WHELKS", YELLOW, NAVY, 4.0)),
        C(-0.9, 3.0, 0.2, 0.9, 0.5, 0.9, SKYB), C(0.2, 3.0, 0.2, 0.9, 0.5, 0.9, PINK), C(1.1, 3.0, 0.1, 0.6, 0.8, 0.6, WHITE),
    ], speed=0.88, tags=["tall", "food"]),
    "grabber": cat.thing("Grabber machine", (2.6, 6.0, 2.6), 90, [
        B(0.0, 0.0, 0.0, 2.4, 2.2, 2.4, "#f0508c"), B(0.0, 2.2, 0.0, 2.5, 0.2, 2.5, YELLOW),
        B(0.0, 2.4, 0.0, 2.3, 2.5, 2.3, "#bfe8f8"), B(0.0, 2.5, 1.16, 2.1, 2.3, 0.05, WHITE, dec="sea_grab"),
        B(1.16, 2.5, 0.0, 2.1, 2.3, 0.05, WHITE, dec="sea_grab", turn=1), B(-1.16, 2.5, 0.0, 2.1, 2.3, 0.05, WHITE, dec="sea_grab", turn=3),
        B(0.0, 4.9, 0.0, 2.6, 0.9, 2.6, "#f0508c", dec=sign_decal("GRAB A GULL", "#f0508c", WHITE, 2.8)),
        B(0.0, 0.4, 1.21, 1.2, 0.9, 0.06, "#7a1a44"), B(-0.6, 1.6, 1.22, 0.3, 0.3, 0.1, RED), B(0.5, 1.6, 1.22, 0.5, 0.3, 0.1, YELLOW),
    ], speed=0.9, tags=["tall"]),
    "fortune": cat.thing("Fortune teller's cabinet", (2.6, 6.2, 2.0), 90, [
        B(0.0, 0.0, 0.0, 2.4, 2.2, 1.8, "#5a2a8a"), B(0.0, 2.2, 0.0, 2.6, 0.2, 2.0, GOLD),
        B(0.0, 2.4, 0.0, 2.3, 2.7, 1.6, "#3a1a6a"), B(0.0, 2.5, 0.81, 2.0, 2.4, 0.06, WHITE, dec="sea_fortune"),
        B(0.0, 5.1, 0.0, 2.5, 0.6, 1.8, GOLD, dec=sign_decal("MADAME SKATE KNOWS", GOLD, "#3a1a6a", 4.2)),
        K(0.0, 5.7, 0.0, 1.2, 0.5, 1.2, "#5a2a8a"), B(0.0, 0.6, 0.91, 1.6, 1.0, 0.06, GOLD, dec=sign_decal("TELLS ALL 2p", GOLD, "#3a1a6a", 1.6)),
    ], speed=0.9, tags=["tall"]),
    "punch_booth": cat.thing("Punch and Judy booth", (3.0, 6.4, 2.4), 90, [
        B(0.0, 0.0, 0.0, 2.8, 3.4, 2.2, WHITE, dec="sea_red", wrap=True), B(0.0, 3.4, 0.1, 3.0, 0.2, 2.2, GOLD),
        B(-1.25, 3.6, 0.0, 0.3, 1.9, 2.2, WHITE, dec="sea_red", wrap=True), B(1.25, 3.6, 0.0, 0.3, 1.9, 2.2, WHITE, dec="sea_red", wrap=True),
        B(0.0, 3.6, -0.9, 2.2, 1.9, 0.3, NAVY), B(0.0, 5.5, 0.0, 3.0, 0.3, 2.4, RED),
        B(0.0, 5.7, 0.2, 2.6, 0.6, 0.3, YELLOW, dec=sign_decal("PUNCH & JUDY", YELLOW, RED, 4.0)),
        B(0.4, 3.6, 0.5, 0.5, 1.0, 0.4, RED), B(0.4, 4.6, 0.5, 0.5, 0.4, 0.5, "#f4c8a0"),
        B(-0.5, 3.6, 0.5, 0.5, 0.9, 0.4, SKYB), B(-0.5, 4.5, 0.5, 0.5, 0.4, 0.5, "#f4c8a0"),
    ], speed=0.9, tags=["tall"]),
    "palm_pot": cat.thing("Potted palm", (3.4, 6.2, 3.4), 60, [
        C(0.0, 0.0, 0.0, 1.5, 1.3, 1.5, GOLD), C(0.0, 1.3, 0.0, 1.7, 0.2, 1.7, GOLD), C(0.0, 1.5, 0.0, 0.44, 3.4, 0.44, "#8a6a40"),
        B(0.75, 4.7, 0.0, 1.3, 0.24, 0.7, "#48b048"), B(-0.75, 4.7, 0.0, 1.3, 0.24, 0.7, "#48b048"), B(0.0, 4.7, 0.75, 0.7, 0.24, 1.3, "#3f9f40"), B(0.0, 4.7, -0.75, 0.7, 0.24, 1.3, "#3f9f40"),
        B(1.5, 3.9, 0.0, 0.36, 0.9, 0.6, "#3a9238"), B(-1.5, 3.9, 0.0, 0.36, 0.9, 0.6, "#3a9238"), B(0.0, 3.9, 1.5, 0.6, 0.9, 0.36, "#3a9238"), B(0.0, 3.9, -1.5, 0.6, 0.9, 0.36, "#3a9238"),
        B(0.6, 5.1, 0.6, 1.0, 0.2, 1.0, "#58c050"), B(-0.6, 5.1, -0.6, 1.0, 0.2, 1.0, "#58c050"), B(0.6, 5.3, -0.6, 1.0, 0.2, 1.0, "#4ab448"), B(-0.6, 5.3, 0.6, 1.0, 0.2, 1.0, "#4ab448"),
        B(0.0, 4.9, 0.0, 0.5, 1.3, 0.5, "#6ad058"),
    ], tags=["tall", "plant"]),
    "aquarium_diver": cat.thing("Brass diver", (2.4, 5.6, 2.0), 80, [
        B(-0.5, 0.0, 0.1, 0.8, 0.5, 1.3, "#4a4a50"), B(0.5, 0.0, 0.1, 0.8, 0.5, 1.3, "#4a4a50"),
        B(-0.5, 0.5, 0.0, 0.7, 1.4, 0.8, "#b8a888"), B(0.5, 0.5, 0.0, 0.7, 1.4, 0.8, "#b8a888"),
        B(0.0, 1.9, 0.0, 1.8, 1.8, 1.1, "#c8b898"), B(-1.04, 1.9, 0.0, 0.32, 1.6, 0.7, "#b8a888"),
        B(1.04, 1.9, 0.0, 0.32, 1.6, 0.7, "#b8a888"), C(0.0, 3.6, 0.0, 1.8, 0.4, 1.6, "#d89a3a", m="metal"),
        S(0.0, 3.8, 0.0, 1.8, 1.8, 1.8, "#e0a648", m="metal"), C(0.0, 4.4, 0.74, 0.9, 0.9, 0.3, "#bfe8f8"),
    ], speed=0.92, tags=["tall", "metal"]),
})
# ================================================================ helpers
TURN = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}


def mass(b: ArenaArea, area: Rect, y0: float, y1: float, colour: str, holes: Sequence[Rect] = (),
         **kw: Any) -> None:
    """Solid ground from ``y0`` up to ``y1`` with ``holes`` left open in it."""
    for piece in carve(area, list(holes)):
        if piece[1] - piece[0] > 1e-3 and piece[3] - piece[2] > 1e-3:
            slab(b, piece, y1, y1 - y0, colour, **kw)


def box(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, colour: str,
        **kw: Any) -> Dict[str, Any]:
    """A box by its six faces."""
    return b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0], [x1 - x0, y1 - y0, z1 - z0], colour, **kw)


def on_wall(b: ArenaArea, facing: str, at: float, u: float, y: float, w: float, h: float, d: float,
            colour: str, dec: str = "", collide: bool = True, **kw: Any) -> Dict[str, Any]:
    """Something ``w`` wide, ``h`` high and ``d`` deep with its back on the plane ``at``,
    facing out along ``facing``; ``u`` is where its middle is along the wall, ``y`` its middle height."""
    if facing == "z+":
        p = [u, y, at + d / 2.0]
    elif facing == "z-":
        p = [u, y, at - d / 2.0]
    elif facing == "x+":
        p = [at + d / 2.0, y, u]
    else:
        p = [at - d / 2.0, y, u]
    return b.box(p, [w, h, d], colour, r=[0.0, TURN[facing], 0.0], decal=dec, collide=collide, **kw)


def ironwork(b: ArenaArea, axis: str, at: float, lo: float, hi: float, y: float, colour: str = WHITE,
             gaps: Sequence[Tuple[float, float]] = (), h: float = 3.4, every: float = 8.0,
             post: str = "", lace: str = "sea_lace") -> None:
    """The seafront's railing: posts, a handrail and a panel of cast-iron lace between each two.
    You see through it and do not walk through it.  ``gaps`` are left open."""
    spans, cursor = [], lo
    for a, c in sorted(gaps):
        if min(hi, a) - cursor > 0.6:
            spans.append((cursor, min(hi, a)))
        cursor = max(cursor, c)
    if hi - cursor > 0.6:
        spans.append((cursor, hi))
    turn = [0.0, 0.0, 0.0] if axis == "x" else [0.0, math.pi / 2.0, 0.0]

    def put(u: float, yy: float, w: float, hh: float, d: float, c: str, **kw: Any) -> None:
        p = [u, yy, at] if axis == "x" else [at, yy, u]
        b.box(p, [w, hh, d], c, r=turn, **kw)

    for a, c in spans:
        n = max(1, int(round((c - a) / every)))
        step = (c - a) / n
        for k in range(n + 1):
            u = min(c - 0.25, max(a + 0.25, a + k * step))
            put(u, y + (h + 0.3) / 2.0, 0.5, h + 0.3, 0.5, post or colour)
        put((a + c) / 2.0, y + h - 0.35, c - a - 0.5, 0.3, 0.34, colour)
        for k in range(n):
            put(a + (k + 0.5) * step, y + (h - 0.5) / 2.0, step, h - 0.5, 0.12, colour, decal=lace, alpha=-1.0)


def dress(b: ArenaArea, first: int, colours: Sequence[str], dec: str, least: float = 3.0) -> None:
    """Print ``dec`` over every plain wall built since ``first`` in one of ``colours``."""
    for part in b.parts[first:]:
        if part["t"] == "box" and part["c"] in colours and not part.get("dec") and not part.get("r") and sorted(part["s"])[1] > least:
            part["dec"], part["dw"] = dec, 1


def crag(b: ArenaArea, rng: random.Random, facing: str, at: float, lo: float, hi: float, y0: float,
         y1: float, keep: Sequence[Tuple[float, float, float, float]] = (), every: float = 10.0,
         depth: Tuple[float, float] = (0.4, 2.2), colours: Sequence[str] = (CHALK, CHALK_B, CHALK),
         dec: str = "sea_chalk", skip: float = 0.12) -> None:
    """Blocks of chalk standing proud of a cliff's face, in courses that never line up; ``keep`` are
    (start, end, bottom, top) windows to leave clear (a door, a cave's mouth)."""
    u = lo
    while u < hi - 0.5:
        w = rng.uniform(0.65, 1.35) * every
        if hi - (u + w) < 3.0:
            w = hi - u
        y = y0
        while y < y1 - 0.5:
            h = rng.uniform(3.6, 8.2)
            if y1 - (y + h) < 2.0:
                h = y1 - y
            d = round(rng.uniform(*depth), 2)
            free = all(u + w <= a or u >= c or y + h <= lo_y or y >= hi_y for a, c, lo_y, hi_y in keep)
            if free and rng.random() > skip:
                on_wall(b, facing, at, u + w / 2.0, y + h / 2.0, w, h, d, rng.choice(list(colours)),
                        dec=dec if rng.random() < 0.6 else "")
            y += h
        u += w


def bush(b: ArenaArea, x: float, y: float, z: float, s: float = 1.0, bloom: str = "") -> None:
    """Gorse: a stack of leafy blocks, in flower or not."""
    dec = {YELLOW: "sea_gorse", PINK: "sea_thrift"}.get(bloom, "")
    box(b, x - 1.9 * s, x + 1.9 * s, y, y + 1.5 * s, z - 1.6 * s, z + 1.6 * s, "#3f8a3a", decal=dec)["dw"] = 1
    box(b, x - 1.3 * s, x + 1.4 * s, y + 1.5 * s, y + 2.5 * s, z - 1.1 * s, z + 1.2 * s, "#4fa044", decal=dec)["dw"] = 1


def blooms(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> None:
    """A bed in flower: one block of it."""
    box(b, x0, x1, y0, y1, z0, z1, "#4aa040", decal="sea_blooms")["dw"] = 1


def lamp(b: ArenaArea, x: float, z: float, y: float, h: float = 12.0, colour: str = TURQ_DARK, arms: str = "x"
         ) -> None:
    """A seafront lamp: a post with a ball finial and two hanging globes."""
    b.box([x, y + 0.5, z], [1.5, 1.0, 1.5], colour)
    b.cyl([x, y + 1.0 + (h - 1.0) / 2.0, z], [0.6, h - 1.0, 0.6], colour)
    size = [4.6, 0.3, 0.3] if arms == "x" else [0.3, 0.3, 4.6]
    b.box([x, y + h - 0.6, z], size, colour, collide=False)
    b.sphere([x, y + h + 0.4, z], [0.9, 0.9, 0.9], GOLD, material="metal", collide=False)
    for s in (-1.0, 1.0):
        dx, dz = (2.0 * s, 0.0) if arms == "x" else (0.0, 2.0 * s)
        b.sphere([x + dx, y + h - 1.35, z + dz], [1.3, 1.3, 1.3], "#fff6d8", material="neon", collide=False)


# ================================================================ the ground
# the beach goes down to the water in strips; each stretch of it has its own idea of where they start
BANDS = [(HEAD_X, -90.0), (-90.0, -58.0), (-58.0, -20.0), (-20.0, 8.0), (8.0, 46.0), (46.0, 78.0), (78.0, 112.0),
         (112.0, 150.0), (150.0, EX)]
SHORE = [(S0, 4.0, SAND_C), (1.6, 20.0, SAND), (0.8, 38.0, SAND_B), (0.0, 56.0, DAMP), (-0.8, 67.0, WET),
         (-1.6, 80.0, WETTER), (BED, EZ, SEABED)]
WOBBLE = [0.0, 3.0, -2.0, 2.0, -3.0, 1.0, 3.5, -1.0, 2.0]


def _strips(i: int) -> List[Tuple[float, float, float, str]]:
    """The strips of one stretch of the beach: (from z, to z, top, colour)."""
    out, z = [], WALL_Z
    for k, (top, end, colour) in enumerate(SHORE):
        to = end if k == len(SHORE) - 1 else end + WOBBLE[(i + 2 * k) % len(WOBBLE)]
        out.append((z, to, top, colour))
        z = to
    return out


def shore(x: float, z: float) -> float:
    """How high the sand is at (x, z)."""
    for i, (x0, x1) in enumerate(BANDS):
        if x0 <= x < x1:
            for z0, z1, top, _ in _strips(i):
                if z0 <= z < z1:
                    return top
    return S0


def _sea_and_sand(b: ArenaArea, rng: random.Random) -> None:
    marks = {S0: ["sea_ripple", "sea_prints"], 1.6: ["sea_prints", "sea_ripple", "sea_shells"],
             0.8: ["sea_ripple", "sea_shells", "sea_prints"], 0.0: ["sea_wrack", "sea_ripple"]}
    for i, (x0, x1) in enumerate(BANDS):
        for k, (z0, z1, top, colour) in enumerate(_strips(i)):
            area = rect(x0, x1, z0, z1)
            mass(b, area, DEEP, top, colour, holes=[MOAT], studs=True)
            if top not in marks:
                continue
            for px0, px1, pz0, pz1 in carve(area, [rect(MOAT[0] - 0.5, MOAT[1] + 0.5, MOAT[2] - 0.5, MOAT[3] + 0.5), HUTS,
                                                   LIFEBOAT]):
                n = max(1, int(round((px1 - px0) / 17.0)))
                for q in range(n):
                    a, c = px0 + (px1 - px0) * q / n, px0 + (px1 - px0) * (q + 1) / n
                    if c - a > 5.0 and pz1 - pz0 > 5.0 and rng.random() < 0.8:
                        covering(b, rect(a + 0.6, c - 0.6, pz0 + 0.6, pz1 - 0.6), top, colour, rng.choice(marks[top]))
    # west of the beach: the rocks at the headland's foot, going down into the water beside the channel
    z = 44.0
    for top, to, colour in ((1.6, 53.0, ROCK), (0.4, 61.0, "#8a8a7a"), (-0.8, 72.0, "#7a8068"), (-1.6, 86.0, "#8a8a66"),
                            (BED, EZ, SEABED)):
        mass(b, rect(-EX, HEAD_X, z, to), DEEP, top, colour, holes=[rect(CHANNEL[0], CHANNEL[1], 0.0, EZ)] if top > BED
             else [], studs=top < 0.0)
        z = to
    slab(b, rect(CHANNEL[0], CHANNEL[1], 44.0, 86.0), BED, BED - DEEP, SEABED)
    # the water: pale over the sand, deeper and bluer further out, and the open sea to the horizon
    for z0, z1, colour, alpha in ((43.9, 80.0, "#86ece6", 0.5), (80.0, 116.0, "#4fd0e0", 0.68), (116.0, EZ, "#2fa8d8", 0.8)):
        box(b, -EX + 0.02, EX - 0.02, SEA - 0.1, SEA, z0, z1 - (0.02 if z1 == EZ else 0.0), colour, material="glass", alpha=alpha, collide=False)
    for piece in (rect(CHANNEL[0], CHANNEL[1], CHANNEL[2], 43.9), POOL):
        box(b, piece[0], piece[1], SEA - 0.1, SEA, piece[2], piece[3], "#4fd8d8", material="glass", alpha=0.62, collide=False)
    for x0, x1, z0, z1 in carve(rect(-1300.0, 1300.0, -160.0, 1300.0), [rect(-EX, EX, -EZ, EZ)]):
        box(b, x0, x1, SEA - 0.32, SEA - 0.12, z0, z1, SEA_FAR, collide=False)
    for x0, x1, z0, z1 in carve(rect(-EX - 46.0, EX + 46.0, -60.0, EZ + 40.0), [rect(-EX, EX, -EZ, EZ)]):
        box(b, x0, x1, SEA - 0.1, SEA - 0.04, z0, z1, "#48c0dc", material="glass", alpha=0.55, collide=False)


def _under(b: ArenaArea) -> None:
    """Everything the promenade, the town and the cliff stand on: the
    earth round the rooms under them, the ceilings of those rooms, the
    chalk of the cliff and the terraces of the golf course."""
    slab(b, rect(HEAD_X, EX, -EZ, WALL_Z), S0, S0 - DEEP, CAVE_D)
    mass(b, rect(HEAD_X, EX, -EZ, WALL_Z - T), S0, CEIL, CAVE, holes=UNDER)
    # the promenade, a kerb up from it the town
    mass(b, rect(HEAD_X, EX, KERB_Z, DECK_Z), CEIL, PROM, PAVE, holes=[PUB_HOLE, PEN_HOLE])
    mass(b, rect(HEAD_X, EX, -EZ, KERB_Z), CEIL, TOWN, PAVE_B, holes=[CELL_HOLE])
    # the cliff, its turf hanging a little over the edge
    mass(b, rect(HEAD_X, GOLF_X, -EZ, CLIFF_Z), TOWN, TOP - 0.7, CHALK, holes=[CUT])
    mass(b, rect(HEAD_X, GOLF_X, -EZ, CLIFF_Z + 0.8), TOP - 0.7, TOP, TURF, material="grass", studs=True,
         holes=[rect(CUT[0], CUT[1], CUT[2], CLIFF_Z + 0.8)])
    # the golf course: every green a terrace, faced in brick
    for k, (z0, z1, top) in enumerate(GREENS):
        if not k:
            continue
        below = GREENS[k - 1][2]
        mass(b, rect(GOLF_X, EX, -EZ, z1), below, top - 0.7, BRICK)
        mass(b, rect(GOLF_X, EX, -EZ, z1 + 0.4), top - 0.7, top, TURF, material="grass", studs=True)


def _headland(b: ArenaArea, rng: random.Random) -> None:
    """The headland: the cave through it, its chalk, the path down its end."""
    west = rect(-EX, HEAD_X, -EZ, 44.0)
    mass(b, west, DEEP, S0, CAVE_D, holes=[POOL, CHANNEL])
    slab(b, POOL, BED, BED - DEEP, "#6a7a5a")
    slab(b, CHANNEL, BED, BED - DEEP, "#6a7a5a")
    inside = [CAVERN, GALLERY, SHAFT, CAVE_LINK, CAVE_EAST, TUNNEL, MOUTH]
    mass(b, rect(-EX, HEAD_X, -EZ, 14.0), S0, CEIL, CAVE, holes=inside)
    mass(b, rect(-EX, HEAD_X, -EZ, -6.0), CEIL, CAVE_TOP, CAVE, holes=[CAVERN, SHAFT])
    for z0, z1, top in HEAD_TOPS:
        base = {TOP: CAVE_TOP, 29.0: CAVE_TOP, 22.0: CAVE_TOP, 15.0: CEIL, 9.4: S0, 5.0: S0}[top]
        holes = [SHAFT_UP] if top == TOP else ([MOUTH] if base == S0 else [BLOWHOLE])
        turf = 0.7 if top > 10.0 else 0.0
        lid = [SHAFT_WELL] if top == TOP else holes
        colour = CHALK if turf else (CHALK_B if top > 6.0 else CHALK_D)
        if top == TOP:                      # (the shaft has a lid, with the hut's stairwell in it)
            mass(b, rect(-EX, HEAD_X, z0, z1), base, TOP - 1.4, colour, holes=holes)
            mass(b, rect(-EX, HEAD_X, z0, z1), TOP - 1.4, TOP - 0.7, colour, holes=lid)
        else:
            mass(b, rect(-EX, HEAD_X, z0, z1), base, top - turf, colour, holes=holes, studs=not turf)
        if turf:
            z = CLIFF_Z + 0.8 if top == TOP else z0        # (north of that it runs level into the cliff's own turf)
            mass(b, rect(-EX, HEAD_X + 0.6, z, z1 + 0.6), top - turf, top, TURF, holes=lid, material="grass", studs=True)
            if top == TOP:
                mass(b, rect(-EX, HEAD_X, z0, z), top - turf, top, TURF, holes=lid, material="grass", studs=True)
    # the way down, a flight at a time, from side to side
    for x0, z0, y0, z1, y1 in ((-128.0, -45.0, 29.0, -58.0, TOP), (-146.0, -15.0, 22.0, -30.0, 29.0),
                               (-128.0, 9.0, 15.0, -6.0, 22.0), (-146.0, 26.0, 9.4, 14.0, 15.0),
                               (-128.0, 40.0, 5.0, 30.0, 9.4)):
        flight(b, "z", z0, z1 + 0.6, x0, x0 + 7.0, y0, y1, PAVE, fill=y0, rise=1.3)
        for x in (x0 - 0.3, x0 + 7.3):
            n = max(2, int(abs(z1 - z0) // 3.0))
            for k in range(n):
                a, c = z0 + (z1 + 0.6 - z0) * k / n, z0 + (z1 + 0.6 - z0) * (k + 1) / n
                top = y0 + (y1 - y0) * (k + 1) / n + 0.5
                box(b, x - 0.3, x + 0.3, y0, top, min(a, c), max(a, c), CHALK_B)
    # from the promenade's end up onto it
    flight(b, "x", -96.0, HEAD_X + 0.6, -27.0, -20.0, PROM, 22.0, PAVE, fill=PROM, rise=1.3)
    for z in (-27.3, -19.7):
        for k in range(4):
            a = -96.0 - k * 3.85
            box(b, a - 3.85, a, PROM, PROM + 2.0 * (k + 1) + 0.5, z - 0.3, z + 0.3, CHALK_B)
    # its face over the beach, and the wall of it over the promenade
    crag(b, rng, "x+", HEAD_X, -13.0, 13.4, S0, 13.6, keep=[(-3.0, 13.0, 0.0, 14.2)], every=8.0)
    crag(b, rng, "x+", HEAD_X, -13.4, -6.4, 13.6, 20.8, every=6.0, depth=(0.4, 1.4))
    crag(b, rng, "x+", HEAD_X, -41.6, -29.4, 15.2, 27.6, every=6.0, depth=(0.4, 1.4))
    crag(b, rng, "z+", 44.0, -190.0, -167.0, 0.4, 4.6, every=8.0, colours=(CHALK_D, ROCK))


def _pool(b: ArenaArea, x: float, z: float, w: float, d: float, y0: float, top: float, colour: str) -> None:
    """A rock pool: a rim of rock with a little sea left in it."""
    box(b, x - w / 2.0, x + w / 2.0, y0, top - 0.9, z - d / 2.0, z + d / 2.0, colour)
    r = 1.1
    box(b, x - w / 2.0, x - w / 2.0 + r, top - 0.9, top, z - d / 2.0, z + d / 2.0, colour)
    box(b, x + w / 2.0 - r, x + w / 2.0, top - 0.9, top, z - d / 2.0, z + d / 2.0, colour)
    box(b, x - w / 2.0 + r, x + w / 2.0 - r, top - 0.9, top, z - d / 2.0, z - d / 2.0 + r, colour)
    box(b, x - w / 2.0 + r, x + w / 2.0 - r, top - 0.9, top, z + d / 2.0 - r, z + d / 2.0, colour)
    box(b, x - w / 2.0 + r, x + w / 2.0 - r, top - 0.9, top - 0.86, z - d / 2.0 + r, z + d / 2.0 - r, "#e8d8a8",
        collide=False, decal="sea_pool")["dw"] = 1
    box(b, x - w / 2.0 + r, x + w / 2.0 - r, top - 0.4, top - 0.3, z - d / 2.0 + r, z + d / 2.0 - r, "#7ae4e4",
        material="glass", alpha=0.5, collide=False)


POOLS = [(-100.5, 24.0, 15.0, 10.0, 2.4), (-103.0, 35.0, 13.0, 11.0, 3.8), (-94.0, 36.5, 5.0, 10.0, 2.4),
         (-101.0, 47.0, 14.0, 10.0, 2.0), (-119.0, 50.0, 12.0, 8.0, 2.8), (-136.0, 51.0, 14.0, 10.0, 2.6)]


def _rock_pools(b: ArenaArea, rng: random.Random) -> None:
    for x, z, w, d, top in POOLS:
        _pool(b, x, z, w, d, -0.8, top, ROCK if (x + z) % 2 < 1.0 else "#a8a090")
    for x, z, w, d, h, c in ((-108.4, 24.0, 5.6, 9.0, 3.2, ROCK), (-111.0, 35.0, 1.8, 11.0, 4.4, "#a8a090"),
                             (-109.4, 47.6, 2.2, 6.0, 3.0, ROCK), (-92.0, 46.0, 3.0, 5.0, 1.4, ROCK),
                             (-96.0, 57.0, 6.0, 4.7, 1.0, "#7a8068"), (-107.0, 58.0, 7.0, 6.0, 1.2, "#7a8068"),
                             (-126.0, 66.0, 8.0, 7.0, 1.0, "#7a8068"), (-145.0, 62.0, 5.0, 8.0, 2.0, ROCK),
                             (-176.0, 52.0, 8.0, 8.0, 4.0, CHALK_D), (-172.0, 66.0, 10.0, 9.0, 2.2, ROCK)):
        box(b, x - w / 2.0, x + w / 2.0, -3.6, h, z - d / 2.0, z + d / 2.0, c)
    for x, z, y in ((-97.0, 28.2, 2.4), (-108.0, 40.0, 3.8), (-105.0, 51.2, 2.0), (-131.0, 46.3, 2.6), (-114.4, 53.2, 2.8)):
        for k in range(3):
            b.box([x + k * 0.8 - 0.8, y + 0.4, z + (k % 2) * 0.5], [0.24, 0.8, 0.24], WEED, collide=False)
    # off the point: a stack the sea has left, with a hole through it, and its little ones
    box(b, -190.0, -180.0, -4.0, 26.0, 96.0, 110.0, CHALK)
    box(b, -180.0, -168.0, 15.0, 26.0, 97.0, 109.0, CHALK_B)
    box(b, -168.0, -161.0, -4.0, 25.0, 96.4, 109.6, CHALK)
    box(b, -191.0, -160.4, 25.0 + 1.0, 27.2, 95.6, 110.4, TURF, material="grass", studs=True)
    box(b, -168.0, -161.0, 25.0, 26.0, 96.4, 109.6, CHALK_B)
    crag(b, rng, "x+", -161.0, 97.0, 109.0, -1.6, 24.4, every=6.0, depth=(0.3, 1.2))
    crag(b, rng, "z+", 109.6, -167.6, -161.4, -1.6, 24.4, every=6.0, depth=(0.3, 1.1))
    crag(b, rng, "z-", 96.4, -167.6, -161.4, -1.6, 24.4, every=6.0, depth=(0.3, 1.1))
    for x, z, w, h in ((-176.0, 134.0, 9.0, 12.0), (-150.0, 130.0, 6.0, 4.0), (-140.0, 112.0, 5.0, 1.4)):
        box(b, x - w / 2.0, x + w / 2.0, -4.0, h, z - w / 2.0, z + w / 2.0, CHALK_B)
        if h > 5.0:
            box(b, x - w / 2.0 - 0.4, x + w / 2.0 + 0.4, h, h + 0.8, z - w / 2.0 - 0.4, z + w / 2.0 + 0.4, TURF, studs=True)


# ================================================================ the edge of the world
def _edge(b: ArenaArea, rng: random.Random) -> None:
    """Where the place stops -- a rope of floats out at sea, a mole of rocks
    to the east, hedges on the cliff -- and what there is to see past it:
    white cliffs either side of the bay, the downs behind."""
    clear = dict(alpha=0.0)
    box(b, -EX + 0.1, EX - 0.1, DEEP + 0.1, 64.0, HZ, EZ - 0.1, WHITE, **clear)
    box(b, -EX + 0.1, -HX, DEEP + 0.1, 64.0, 44.1, HZ, WHITE, **clear)
    box(b, HX + 0.02, EX - 0.12, DEEP + 0.1, 64.0, WALL_Z + 0.7, HZ, WHITE, **clear)
    box(b, -EX + 0.12, -HX - 0.02, 5.1, 64.0, -EZ + 16.0, 44.0, WHITE, **clear)
    box(b, HX + 0.02, EX - 0.12, 14.1, 64.0, -EZ + 16.0, WALL_Z + 0.54, WHITE, **clear)
    box(b, -EX + 0.1, EX - 0.1, TOP + 0.1, 64.0, -EZ + 0.1, -HZ - 0.06, WHITE, **clear)
    # the floats: a rope of them across the mouth of the bay
    for k in range(39):
        x = -171.0 + k * 9.0
        b.box([x, SEA + 0.1, HZ - 0.9], [1.7, 1.2, 1.7], (RED, WHITE, YELLOW)[k % 3])
        if k < 38:
            b.box([x + 4.5, SEA + 0.05, HZ - 0.9], [7.4, 0.24, 0.24], TIMBER)
    # the mole on the east side, and the light at the end of it
    z = 34.0
    k = 0
    while z < HZ - 2.0:
        d = rng.uniform(6.0, 9.5)
        w = rng.uniform(2.5, 6.5)
        h = rng.uniform(3.4, 6.4)
        box(b, EX - 16.0 - w, EX - 0.2 - k * 0.013, -4.0, h, z, min(HZ, z + d), (ROCK, "#8a8a80", CHALK_D)[k % 3])
        z += d
        k += 1
    b.cyl([184.0, 9.0, 146.0], [7.0, 11.0, 7.0], WHITE)
    b.cyl([184.0, 15.0, 146.0], [7.4, 1.0, 7.4], "#2f9a4a")
    b.cyl([184.0, 17.4, 146.0], [0.5, 3.8, 0.5], "#2f9a4a")
    b.cone([184.0, 20.4, 146.0], [6.0, 2.4, 6.0], "#2f9a4a", collide=False)
    # hedges along the back of the cliff and the golf course
    for k in range(29):
        x = -EX + 6.6 + k * 13.2
        if x > EX - 6.0:
            break
        h = rng.uniform(4.6, 7.4)
        box(b, x - 6.6, x + 6.6, TOP, TOP + h, -HZ - 3.0 - (k % 3) * 0.7, -HZ - 0.02 * (k % 2), ("#3f8a3a", "#4a9a40", "#3a7f36")[k % 3])
    # the promenade's far end: the road goes on through the cliff, and is shut
    box(b, HX, EX, PROM, 26.4, KERB_Z, DECK_Z, CHALK)
    box(b, HX - 0.6, EX, 26.4, 27.2, KERB_Z, DECK_Z + 0.6, TURF, material="grass", studs=True)
    on_wall(b, "x-", HX, -27.0, PROM + 4.6, 12.0, 9.2, 0.12, "#2a2a30")
    on_wall(b, "x-", HX, -27.0, PROM + 9.7, 14.4, 1.0, 0.7, PAVE)
    for z in (-34.0, -20.0):
        on_wall(b, "x-", HX, z, PROM + 4.6, 1.6, 9.2, 0.7, PAVE)
    on_wall(b, "x-", HX - 1.6, -27.0, PROM + 2.4, 11.0, 1.4, 0.3, WHITE, dec="hazard")
    on_wall(b, "x-", HX - 1.62, -27.0, PROM + 4.2, 9.0, 1.7, 0.26, YELLOW, dec=sign_decal("ROAD CLOSED - FULL OF SAND", YELLOW, NAVY, 5.2))
    for z in (-32.0, -22.0):
        box(b, HX - 1.9, HX - 1.5, PROM, PROM + 5.0, z - 0.2, z + 0.2, TIMBER)
    # a fence along the headland's outer edge, and the course's
    for z0, z1, top in HEAD_TOPS[:5]:
        rail(b, "z", -HX - 0.3, max(z0, -HZ), z1 - 0.3, top, "#e8e0cc", h=3.0, t=0.3, posts=TIMBER, every=8.0)
    for k, (z0, z1, top) in enumerate(GREENS):
        box(b, HX, HX + 2.4, top, top + 5.4, z0, z1, ("#3f8a3a", "#4a9a40")[k % 2])
    # the downs, and the bay going on in white cliffs to either side
    downs = ["#7ccc52", "#6abc46", "#88d45e"]
    for k in range(8):
        for q in range(2):
            x, z = -800.0 + k * 200.0, -EZ - q * 260.0
            box(b, x, x + 200.0, 30.0, TOP - 0.1 - 0.4 * (abs(x + 100.0) > EX + 90.0), z - 260.0, z, downs[(k + q) % 3], collide=False, decal="sea_fields")["dw"] = 1
    for k in range(17):
        x = -720.0 + k * 90.0 + rng.uniform(-20.0, 20.0)
        w, d, h = rng.uniform(150.0, 240.0), rng.uniform(80.0, 130.0), rng.uniform(16.0, 44.0)
        z = -EZ - 74.0 - (k % 3) * 66.0
        for q, (kw, kh) in enumerate(((1.0, 0.45), (0.74, 0.75), (0.46, 1.0))):
            box(b, x - w * kw / 2.0, x + w * kw / 2.0, TOP - 0.2 - 0.013 * k, TOP + h * kh + 0.017 * k, z - d * kw / 2.0,
                z + d * kw / 2.0, downs[(k + q) % 3], collide=False, decal="sea_fields")["dw"] = 1
    for k in range(44):                                   # woods and hedgerow trees along the tops
        x, z = -330.0 + (k * 137) % 660, -EZ - 14.0 - (k * 53) % 120
        s = 4.0 + (k * 7) % 5
        box(b, x - s, x + s, TOP - 0.6, TOP + s * 1.5, z - s, z + s, ("#4f9a3c", "#5aaa42", "#458c38")[k % 3], collide=False)
        box(b, x - s * 0.6, x + s * 0.6, TOP + s * 1.5, TOP + s * 2.2, z - s * 0.6, z + s * 0.6, ("#5aaa42", "#458c38", "#66b64a")[k % 3], collide=False)
    for side in (-1.0, 1.0):
        front = -EZ + 10.0
        x = EX
        for k in range(11):
            w = rng.uniform(46.0, 92.0) * (1.0 + k * 0.12)
            front += rng.uniform(2.0, 64.0)
            h = rng.uniform(32.6, 38.0) + k * 3.0
            a, c = (side * x, side * (x + w)) if side > 0 else (side * (x + w), side * x)
            box(b, a, c, -8.0 - 0.02 * k, h, -1290.0, front, (CHALK, "#f4e8cc", CHALK_B)[k % 3], collide=False, decal="sea_chalk")
            box(b, a - 0.8, c + 0.8, h, h + 3.0 + 0.01 * k, -1291.0 - 0.1 * k, front + 1.2, downs[k % 3], collide=False)
            if k % 2:
                box(b, (a + c) / 2.0 - w * 0.2, (a + c) / 2.0 + w * 0.18, -8.0, h * 0.62, front, front + rng.uniform(6.0, 16.0),
                    CHALK_B, collide=False, decal="sea_chalk")
            x += w


# ================================================================ the sea wall
# the arches: what is behind each door and window of the wall along the beach (start, end, bottom, top)
ARCHES = [
    (-108.0, -100.0, S0, 11.4), (-82.0, -74.0, S0, 11.2), (-50.0, -44.0, S0, 10.8), (-27.0, -19.0, S0, 11.2),
    (18.0, 26.0, S0, 10.8), (53.0, 61.0, S0, 11.2), (142.6, 148.4, S0, 12.0)]
PANES = [(-92.0, -85.0, 5.0, 10.6), (-71.0, -64.0, 5.0, 10.6), (-56.0, -52.4, 5.0, 10.0), (-41.6, -38.0, 5.0, 10.0),
         (4.6, 14.4, 5.0, 10.2), (29.0, 34.0, 5.0, 10.2)]


def _seawall(b: ArenaArea) -> None:
    """The sea wall's face: painted arches, pilasters, a cornice; the steps
    down from the promenade; the railing along the top."""
    z = WALL_Z - T / 2.0
    openings(b, "x", z, T, HEAD_X, EX, S0, CEIL, CREAM, ARCHES + PANES)
    for a, c, y0, y1 in PANES:
        box(b, a, c, y0, y1, z - 0.18, z + 0.18, GLASS, material="glass", alpha=0.42)
        for u in (a + (c - a) / 3.0, a + (c - a) * 2.0 / 3.0):
            box(b, u - 0.12, u + 0.12, y0, y1, z - 0.24, z + 0.24, WHITE)
        for ya, yb in ((y0 - 0.5, y0 + 0.05), (y1 - 0.05, y1 + 0.5)):
            box(b, a - 0.5, c + 0.5, ya, yb, z - 0.8, z + 0.8, TURQ)
        for u in (a - 0.2, c + 0.2):
            box(b, u - 0.3, u + 0.3, y0 + 0.05, y1 - 0.05, z - 0.8, z + 0.8, TURQ)
    for a, c, y0, y1 in ARCHES[:-1]:
        for u in (a - 0.35, c + 0.35):
            box(b, u - 0.4, u + 0.4, S0, y1 - 0.05, z - 0.85, z + 0.85, TURQ)
        box(b, a - 1.0, c + 1.0, y1 - 0.05, y1 + 0.8, z - 0.85, z + 0.85, TURQ)
        box(b, (a + c) / 2.0 - 0.6, (a + c) / 2.0 + 0.6, y1 - 0.4, y1 + 1.3, z - 1.05, z + 1.05, YELLOW)
    # pilasters and the painted dado, wherever there is wall between two of them
    holes = sorted((a - 1.3, c + 1.3) for a, c, _, _ in ARCHES + PANES)
    blocked = holes + [(-100.6, -91.6), (-8.2, 2.2), (65.4, 74.0), (73.0, 152.0)]
    x = HEAD_X + 2.6
    while x < HX - 1.0:
        if not any(a - 0.7 < x < c + 0.7 for a, c in blocked):
            box(b, x - 0.6, x + 0.6, S0, 11.9, WALL_Z, WALL_Z + 0.5, WHITE)
        x += 8.4
    box(b, HEAD_X, EX, 11.9, 12.6, WALL_Z, WALL_Z + 0.42, TURQ)
    # the railing on top, open at every stair, at the pier and at the lifeboat house
    ironwork(b, "x", WALL_Z + 0.1, HEAD_X + 0.6, HX - 2.0, PROM,
             gaps=[(-99.4, -92.8), (-7.0, 1.0), (3.8, 44.2), (66.4, 73.4), (159.0, 169.0)])
    # the steps down to the sand
    for x0, x1 in ((-99.4, -92.8), (-7.0, 1.0), (66.4, 73.4)):
        flight(b, "z", 9.0, DECK_Z, x0, x1, shore(x0 + 1.0, 8.0), PROM, PAVE, fill=0.4, rise=1.2)
        for x in (x0 - 0.35, x1 + 0.35):
            for k in range(6):
                a, c = 9.0 - k * 3.72, 9.0 - (k + 1) * 3.72
                top = 2.0 + (PROM - 2.0) * (k + 1) / 6.0 + 1.1
                box(b, x - 0.35, x + 0.35, 0.4, top, c, a, CREAM)
                box(b, x - 0.5, x + 0.5, top, top + 0.3, c, a, TURQ)
            b.sphere([x, 5.0, 8.4], [1.3, 1.3, 1.3], GOLD, material="metal", collide=False)


def _strip(b: ArenaArea, x0: float, x1: float, z: float, y: float, colour: str = WARM, w: float = 0.7) -> None:
    """A tube along a ceiling whose underside is ``y``."""
    b.box([(x0 + x1) / 2.0, y - 0.15, z], [x1 - x0, 0.5, w], colour, material="neon", collide=False)


def _strip_z(b: ArenaArea, x: float, z0: float, z1: float, y: float, colour: str = WARM, w: float = 0.7) -> None:
    b.box([x, y - 0.15, (z0 + z1) / 2.0], [w, 0.5, z1 - z0], colour, material="neon", collide=False)


def _lantern(b: ArenaArea, x: float, y: float, z: float, colour: str = "#ffc860", wall: str = "") -> None:
    """A lantern, on the floor or a shelf, or hung on a bracket off a wall."""
    if wall:
        dx, dz = {"x+": (1.0, 0.0), "x-": (-1.0, 0.0), "z+": (0.0, 1.0), "z-": (0.0, -1.0)}[wall]
        b.box([x + dx * 0.6, y + 1.7, z + dz * 0.6], [1.3 if dx else 0.2, 0.2, 1.3 if dz else 0.2], IRON, collide=False)
        b.box([x + dx * 1.0, y + 1.5, z + dz * 1.0], [0.1, 0.4, 0.1], IRON, collide=False)
        x, z = x + dx * 1.0, z + dz * 1.0
    b.box([x, y + 0.1, z], [0.9, 0.2, 0.9], IRON, collide=False)
    b.box([x, y + 0.65, z], [0.64, 0.9, 0.64], colour, material="neon", collide=False)
    b.box([x, y + 1.2, z], [0.9, 0.2, 0.9], IRON, collide=False)


# ================================================================ under the promenade
def _aquarium(b: ArenaArea) -> None:
    """THE DEEP (six foot): tanks round the walls and one in the middle, a
    touch pool, the brass diver."""
    x0, x1, z0, z1 = AQUA
    interior(b, AQUA, S0, CEIL, "#1d3f78", holes={"z+": [(a, c, y0 - 1.0, y1) for a, c, y0, y1 in ARCHES + PANES]},
             floor="#3a8ac8")
    tiled(b, AQUA, S0 + 0.02, "#3a8ac8", "sea_check", 8.0)
    covering(b, rect(-88.0, -68.0, -31.0, -20.0), S0 + 0.05, "#7fd8e8", "sea_waves")
    # the tanks: a plinth, a lit back, sand and rocks, the glass, a lid
    tanks = [("x-", -29.0, 17.0), ("x+", -29.0, 17.0), ("z-", -83.4, 10.8), ("z-", -71.4, 10.0)]
    for side, u, w in tanks:
        d = 4.2
        face, facing = {"x-": (x0, "x+"), "x+": (x1, "x-"), "z-": (z0, "z+")}[side]

        def put(y0: float, y1: float, near: float, far: float, colour: str, ww: float = w, uu: float = u, **kw: Any) -> None:
            on_wall(b, facing, face + (near if facing in ("x+", "z+") else -near), uu, (y0 + y1) / 2.0, ww, y1 - y0,
                    far - near, colour, **kw)
        put(S0, 4.2, 0.0, d, NAVY)
        put(4.2, 4.5, 0.0, d, GOLD)
        put(4.5, 10.8, 0.05, 0.35, "#38b8e8", w - 1.2, material="neon")
        put(4.5, 5.0, 0.35, d - 0.4, "#f0dca0", w - 0.8)
        for s in (-1.0, 1.0):
            put(4.5, 10.8, 0.0, d, NAVY, 0.6, u + s * (w / 2.0 - 0.3))
        put(4.5, 10.8, d - 0.35, d - 0.15, "#9fe4f8", w - 1.2, material="glass", alpha=0.24)
        put(10.8, CEIL, 0.0, d, NAVY)
        for k in range(int(w // 3.4)):
            v = u - w / 2.0 + 2.0 + k * 3.4
            put(5.0, 6.0 + (k * 7 % 5) * 0.6, 0.9 + (k % 2) * 0.8, 1.9 + (k % 2) * 0.8, ("#f0709a", "#ffb03a", "#8a6ad8", "#3fae5a")[k % 4], 1.2, v)
            put(5.0, 8.0 + (k * 3 % 4) * 0.5, 0.7, 0.9, "#3fae6a", 0.4, v + 1.5)
    on_wall(b, "z+", z0 + 4.2, -83.4, 11.9, 10.0, 1.5, 0.2, NAVY, dec=sign_decal("FISH (SOME)", NAVY, "#9ff0ff", 6.6))
    on_wall(b, "z+", z0 + 4.2, -71.4, 11.9, 9.6, 1.5, 0.2, NAVY, dec=sign_decal("NOT A SHARK", NAVY, "#9ff0ff", 6.6))
    # the one in the middle, full of jellyfish (the script's)
    cx, cz = -78.0, -28.0
    b.cyl([cx, S0 + 0.9, cz], [7.6, 1.8, 7.6], NAVY)
    b.cyl([cx, 7.7, cz], [6.4, 7.0, 6.4], "#7fdcf4", material="glass", alpha=0.3)
    b.cyl([cx, 12.1, cz], [7.6, 1.8, 7.6], NAVY)
    b.cyl([cx, 11.12, cz], [6.0, 0.16, 6.0], "#c8f4ff", material="neon", collide=False)
    # the touch pool by the window
    box(b, -91.6, -85.0, S0, 4.6, -21.0, -16.4, "#c8b088")
    box(b, -91.0, -85.6, 4.6, 4.64, -20.4, -17.0, "#e8d8a8", collide=False, decal="sea_pool")["dw"] = 1
    on_wall(b, "x+", -85.0, -18.7, 3.7, 4.0, 1.0, 0.1, YELLOW, dec=sign_decal("PLEASE TOUCH (THEY LIKE IT)", YELLOW, NAVY, 4.0), collide=False)
    _strip(b, -88.0, -68.0, -21.0, CEIL, "#8fe8ff")
    for x, zz, key, y, q in ((-66.4, -18.6, "aquarium_diver", S0, 3), (-73.0, -19.0, "conch", S0, 0), (-87.0, -23.4, "crab", S0, 1),
                             (-89.6, -18.0, "crab", 4.64, 0), (-87.4, -19.0, "conch", 4.64, 2), (-74.0, -34.2, "snorkel", S0, 0),
                             (-87.6, -34.0, "buoy", S0, 0), (-71.6, -18.4, "shell_box", S0, 0)):
        place(b, key, x, zz, y, q)
    stamp(b, fx.bench(6.0, wood=TURQ, iron=NAVY), -81.6, -25.6, S0, 0)
    room(b, "the aquarium", AQUA, S0, S0 + 6.0, (-78.0, S0, -21.0))


def _sand_office(b: ArenaArea) -> None:
    """The Ministry of Grains: where they are counting the sand."""
    x0, x1, z0, z1 = SANDO
    interior(b, SANDO, S0, CEIL, "#f4e4b8", holes={"z+": [(a, c, y0 - 1.0, y1) for a, c, y0, y1 in ARCHES + PANES]},
             floor="#d8a868", floor_decal="planks", walls={"z-": "#e0f0e8"})
    # the counted (jars to the ceiling), the uncounted (a heap), and the scales between them
    for x in (x0 + 1.3, x1 - 1.3):
        stamp(b, fx.shelf_unit(12.0, 3, d=2.2, colour="#b88850", gap=3.2, metal=False), x, -32.0, S0, 1 if x < -47.0 else 3)
    jars = [(x0 + 1.3, z, k) for z in (-36.4, -33.6, -30.8, -28.0) for k in (0, 1, 2)] + \
           [(x1 - 1.3, z, k) for z in (-36.4, -33.6, -30.8, -28.0) for k in (0, 1, 2)]
    tops = fx.shelf_tops(3, 3.2)
    for n, (x, z, k) in enumerate(jars):
        if n % 3 == 1:
            place(b, "sand_jar", x, z, S0 + tops[k], 1 if x < -47.0 else 3)
        else:                                   # (the rest of the shelves: jars, but fixed)
            c = (SAND, SAND_B, "#f0c890")[n % 3]
            box(b, x - 0.55, x + 0.55, S0 + tops[k], S0 + tops[k] + 1.3, z - 0.55, z + 0.55, c)
            box(b, x - 0.6, x + 0.6, S0 + tops[k] + 1.3, S0 + tops[k] + 1.6, z - 0.6, z + 0.6, (TURQ, RED, NAVY)[n % 3])
    stamp(b, [B(0.0, 0.0, 0.0, 7.0, 0.9, 5.0, SAND), B(0.3, 0.9, 0.1, 5.0, 0.9, 3.4, SAND_B), B(0.1, 1.8, 0.0, 3.0, 0.8, 2.0, SAND_C),
              B(0.3, 2.6, 0.0, 1.4, 0.5, 1.0, SAND)], -47.0, z0 + 3.0, S0)
    # the counter's desk, its lamp and a grain; the tally on the wall behind (its numbers are the script's)
    stamp(b, fx.table(8.0, 3.6, top="#8a5a34", legs=TIMBER_D), -46.0, -28.0, S0)
    b.box([-49.0, S0 + 3.7, -28.6], [0.3, 1.4, 0.3], IRON)
    b.box([-48.5, S0 + 4.4, -28.6], [1.4, 0.4, 0.8], TURQ)
    stamp(b, [B(0.0, 0.0, 0.0, 0.5, 1.2, 0.5, IRON), B(0.0, 1.2, 0.0, 1.7, 0.3, 1.5, RED)], -45.8, -31.0, S0)
    on_wall(b, "z+", z0 + PAINT, -47.0, 10.6, 15.0, 3.0, 0.3, NAVY, dec=sign_decal("GRAINS COUNTED SO FAR", NAVY, YELLOW, 5.0))
    on_wall(b, "z+", z0 + PAINT, -47.0, 7.9, 12.0, 2.2, 0.3, "#1a1a22")
    _strip(b, -54.0, -40.0, -26.0, CEIL)
    for x, z, key, y, q in ((-43.6, -28.4, "thermos", S0 + 3.0, 0), (-47.6, -27.6, "sand_jar", S0 + 3.0, 0), (-51.4, -18.6, "bucket", S0, 0),
                            (-49.0, -34.0, "spade", S0, 1), (-41.0, -21.0, "bin", S0, 0), (-45.6, -24.2, "dining_chair", S0, 2)):
        place(b, key, x, z, y, q)
    room(b, "the Sand Counting Office", SANDO, S0, S0 + 6.0, (-47.0, S0, -21.0))


def _pen(b: ArenaArea) -> None:
    """The deckchair store, where the seekers count to a hundred: out onto
    the beach, or up its own stair to the promenade."""
    x0, x1, z0, z1 = PEN
    interior(b, PEN, S0, CEIL, "#fbe8c8", holes={"z+": [(-27.0, -19.0, S0 - 1.0, 11.2)]}, floor="#c89a66", floor_decal="planks")
    at = PEN_STAIR[0] - P / 2.0
    openings(b, "z", at, P, z0, z1, S0, CEIL, "#f4d8a8", [(z1 - 5.9, z1 - 0.3, S0, 11.0)])
    flight(b, "z", -19.5, z0, PEN_STAIR[0], PEN_STAIR[1], S0, PROM, PAVE, fill=S0, rise=1.3)
    for x, c in ((-31.0, "sea_red"), (-28.0, "sea_blue"), (-25.0, "sea_yellow"), (-22.0, "sea_pink")):
        for k in range(5):                      # folded deckchairs, leaning in a row against the back wall
            box(b, x - 1.0, x + 1.0, S0, S0 + 5.2 - (k % 2) * 0.3, z0 + 0.1 + k * 0.62, z0 + 0.6 + k * 0.62, WHITE, decal=c)
    for z in (-31.0, -25.0, -19.6):             # parasols, furled, in their racks
        for k in range(3):
            b.cyl([x0 + 1.0 + (k % 2) * 0.9, S0 + 3.4, z + k * 1.1], [0.8, 6.8, 0.8], (RED, TURQ, YELLOW)[k])
    on_wall(b, "z+", z0 + PAINT, -24.0, 10.8, 13.0, 2.0, 0.3, NAVY, dec=sign_decal("COUNT TO A HUNDRED. NO PEEKING.", NAVY, WHITE, 6.4))
    _strip(b, -29.0, -18.0, -27.0, CEIL)
    with b.detached() as parts:
        box(b, -27.0, -19.0, S0, 11.2, z1 + 0.2, WALL_Z - 0.2, TURQ, decal="sea_blue")
        box(b, at - P / 2.0 + 0.1, at + P / 2.0 - 0.1, S0, 11.0, z1 - 5.9, z1 - 0.3, TURQ, decal="sea_blue")
    b.dynamic("pen", parts, on=False, group="pen")
    b.mark("pen", -23.5, S0 + 0.6, -25.0, r=12.0)
    for x in (-26.2, -22.2, -18.6):
        for z in (-33.4, -28.8, -24.2, -19.6):
            b.team_spawn("hunters", x, S0 + 0.6, z, yaw=0.0)
    # its stair comes up through the promenade
    for x in (PEN_HOLE[0] - 0.2, PEN_HOLE[1] + 0.2):
        ironwork(b, "z", x, PEN_HOLE[2] + 0.6, PEN_HOLE[3] + 0.4, PROM)
    ironwork(b, "x", PEN_HOLE[3] + 0.2, PEN_HOLE[0], PEN_HOLE[1], PROM)
    room(b, "the deckchair store", rect(x0, PEN_STAIR[0] - P, z0, z1), S0, S0 + 6.0, (-24.0, S0, -25.0))


def _pub(b: ArenaArea) -> None:
    """The Crab & Anchor: under the pier's gate, low beams and a high tide."""
    x0, x1, z0, z1 = PUB
    interior(b, PUB, S0, CEIL, "#a8483a", holes={"z+": [(a, c, y0 - 1.0, y1) for a, c, y0, y1 in ARCHES + PANES]},
             floor="#a87848", floor_decal="planks", walls={"z-": "#2f6a5a"})
    # a dado of boards, beams under the ceiling
    for a, c in ((x0 + PAINT, 34.0),):
        box(b, a, c, S0, S0 + 3.4, z0 + PAINT, z0 + 0.4, TIMBER_D)
    for za, zb in ((z0 + 0.4, -32.6), (-23.4, z1 - PAINT)):
        box(b, x0 + PAINT, x0 + 0.4, S0, S0 + 3.4, za, zb, TIMBER_D)
    for k in range(5):
        x = 6.0 + k * 6.4
        box(b, x - 0.4, x + 0.4, CEIL - 0.7, CEIL, z0 + 0.4, z1 - PAINT, TIMBER_D)
    # the bar: along the back, a boat's hull for a counter, the bottles behind it
    stamp(b, [B(0.0, 0.0, 0.0, 16.0, 3.0, 2.6, "#2f6fb0"), B(0.0, 3.0, 0.0, 17.0, 0.4, 3.4, TIMBER), B(0.0, 1.6, 1.33, 16.0, 0.5, 0.1, WHITE),
              B(-8.6, 0.0, 0.0, 1.2, 3.8, 2.0, "#2f6fb0"), B(8.6, 0.0, 0.0, 1.2, 3.8, 2.0, "#2f6fb0")]
          + [C(-3.6 + k * 2.4, 3.4, -0.5, 0.4, 1.6, 0.4, GOLD, m="metal") for k in range(4)], 13.0, z0 + 7.0, S0)
    for k in range(3):
        box(b, 5.0, 21.0, 6.0 + k * 1.9, 6.2 + k * 1.9, z0 + 0.4, z0 + 1.6, TIMBER)
        for n in range(14):
            h = 0.9 + (n * 7 + k * 3) % 4 * 0.14
            b.box([5.9 + n * 1.12, 6.2 + k * 1.9 + h / 2.0, z0 + 1.0], [0.44, h, 0.44],
                  ("#4aa86a", "#c8702a", "#e8e0c0", "#3a7ac8", "#c83a4a")[(n * 3 + k) % 5], collide=False)
    # the fire, the settle, the tables
    stamp(b, fx.fireplace(8.0, 7.0), x0 + 1.2, -28.0, S0, 1)
    on_wall(b, "x+", x0 + PAINT, -28.0, 11.2, 4.4, 3.4, 0.2, TIMBER, dec="sea_portrait")
    for x, z in ((10.0, -22.6), (21.0, -21.4), (29.0, -29.0)):
        stamp(b, [C(0.0, 0.0, 0.0, 2.2, 0.3, 2.2, IRON), C(0.0, 0.3, 0.0, 0.6, 2.4, 0.6, IRON), C(0.0, 2.7, 0.0, 5.0, 0.3, 5.0, TIMBER)], x, z, S0)
    stamp(b, [B(0.0, 0.0, 0.0, 5.0, 4.6, 2.2, TIMBER_D), B(0.0, 2.9, 1.5, 4.8, 0.4, 1.0, "#f4f0e0"), B(0.0, 4.6, -0.2, 5.2, 0.3, 2.4, TIMBER_D)],
          30.6, z0 + 1.6, S0)                    # the piano: every key is F
    on_wall(b, "z+", z0 + PAINT, 28.6, 10.0, 6.4, 2.2, 0.3, "#2f6a5a", dec=sign_decal("NO GULLS. YOU KNOW WHO YOU ARE", "#2f6a5a", YELLOW, 3.0))
    for k in range(4):
        _strip(b, 7.2 + k * 6.4, 11.2 + k * 6.4, -26.0, CEIL)
    for x, z, key, y, q in ((6.0, z0 + 7.0, "wine_bottle", S0 + 3.4, 0), (19.4, z0 + 7.0, "chip_cone", S0 + 3.4, 0), (8.0, z0 + 10.6, "bar_stool", S0, 0),
                            (13.0, z0 + 10.8, "bar_stool", S0, 0), (18.0, z0 + 10.6, "bar_stool", S0, 0), (10.0, -22.6, "ship_bottle", S0 + 3.0, 0),
                            (21.0, -21.4, "whelks", S0 + 3.0, 0), (29.0, -29.0, "goblet", S0 + 3.0, 0), (24.6, z0 + 2.6, "ships_wheel", S0, 0),
                            (32.0, -18.0, "anchor", S0, 3), (4.8, -18.2, "wine_barrel", S0, 0), (14.0, -18.0, "lantern", S0, 0), (28.0, -18.0, "crab_pot", S0, 0)):
        place(b, key, x, z, y, q)
    # its own way up
    at = PUB_STAIR[0] - P / 2.0
    openings(b, "z", at, P, z0, z1, S0, CEIL, "#a8483a", [(z1 - 6.2, z1 - 0.4, S0, 11.0)])
    trim(b, "z", at, P, z1 - 6.2, z1 - 0.9, S0, 11.0, TIMBER_D, width=0.4)
    flight(b, "z", -20.4, z0, PUB_STAIR[0], PUB_STAIR[1], S0, PROM, PAVE, fill=S0, rise=1.3)
    for x in (PUB_HOLE[0] - 0.2, PUB_HOLE[1] + 0.2):
        ironwork(b, "z", x, PUB_HOLE[2] + 0.6, PUB_HOLE[3] + 0.4, PROM)
    ironwork(b, "x", PUB_HOLE[3] + 0.2, PUB_HOLE[0], PUB_HOLE[1], PROM)
    room(b, "the Crab & Anchor", rect(x0, PUB_STAIR[0] - P, z0, z1), S0, S0 + 6.0, (24.0, S0, -30.0))


def _stable(b: ArenaArea) -> None:
    """The donkeys' stable, and what is behind the hay."""
    x0, x1, z0, z1 = STABLE
    interior(b, STABLE, S0, CEIL, "#f0d8b0", holes={"z+": [(53.0, 61.0, S0 - 1.0, 11.2)], "x+": [(-30.0, -21.0, S0 - 1.0, 12.0)]},
             floor="#c8a058", floor_decal="straw")
    openings(b, "z", x1 + 0.3, P, -30.0, -21.0, S0, CEIL, "#f0d8b0", [(-29.0, -22.4, S0, 11.0)])
    for z in (-32.0, -26.0):
        box(b, x0, x0 + 8.0, S0, S0 + 4.4, z - 0.2, z + 0.2, TIMBER)
        box(b, x0 + 7.6, x0 + 8.2, S0, S0 + 5.4, z - 0.4, z + 0.4, TIMBER_D)
    for z, name in ((-35.0, "GERALD"), (-29.0, "DUCHESS"), (-23.0, "KEITH")):
        box(b, x0, x0 + 1.6, S0, S0 + 2.2, z - 2.0, z + 2.0, TIMBER_D)
        box(b, x0 + 0.1, x0 + 1.4, S0 + 2.2, S0 + 2.6, z - 1.8, z + 1.8, "#e8c860", collide=False)
        on_wall(b, "x+", x0 + PAINT, z, S0 + 6.4, 4.4, 1.2, 0.2, TURQ, dec=sign_decal(name, TURQ, WHITE, 3.6))
    # bales piled at the end: go round behind them
    for x, y, z in ((63.4, S0, -34.8), (60.0, S0, -35.8), (62.0, S0 + 2.0, -35.6), (64.6, S0, -32.0)):
        stamp(b, [B(0.0, 0.0, 0.0, 3.2, 2.0, 2.2, "#e0c060", dec="straw", wrap=True)], x, z, y)
    _strip_z(b, 57.0, -34.0, -20.0, CEIL)
    for x, z, key, y, q in ((57.4, -36.0, "hay_bale", S0, 0), (64.2, -18.0, "donkey_saddle", S0, 3), (61.6, -30.4, "milk_pail", S0, 0),
                            (50.0, -17.6, "sun_hat", S0, 0), (57.0, -27.0, "donkey_saddle", S0, 1),
                            (58.6, -32.4, "hay_bale", S0, 1)):
        place(b, key, x, z, y, q)
    room(b, "the donkey stable", STABLE, S0, S0 + 6.0, (58.0, S0, -22.0))


def _secret(b: ArenaArea) -> None:
    """The liquor run behind the beach huts: from the back of the stable to
    the back of the last hut."""
    x0, x1, z0, z1 = SECRET
    tiled(b, rect(SECRET_IN[0] + 0.6, x1, z0, z1), S0, "#8a7a60", "sea_cobble", 9.0)
    for k in range(8):
        x = 76.0 + k * 10.0
        # props of old ship's timber holding the roof, a lantern on every other one
        for z in (z0 + 0.4, z1 - 0.4):
            if z < z1 - 1.0 or not HUT8_IN[0] - 1.0 < x < HUT8_IN[1] + 1.0:        # (not in the way into the last hut)
                box(b, x - 0.5, x + 0.5, S0, CEIL - 0.9, z - 0.4, z + 0.4, TIMBER_D)
        box(b, x - 0.6, x + 0.6, CEIL - 0.9, CEIL, z0, z1, TIMBER)
        _lantern(b, x + 0.5, 8.4, z0 + 0.4 if k % 2 else z1 - 0.4, wall="x+")
    for x, z, w in ((73.0, z0 + 1.4, 2.2), (94.0, z1 - 1.3, 2.4), (111.0, z0 + 1.3, 2.4), (131.0, z1 - 1.3, 2.2)):
        box(b, x - w, x + w, S0, S0 + 2.2, z - 1.2, z + 1.2, TIMBER, decal="sea_crate")
        box(b, x - w * 0.4, x + w * 0.6, S0 + 2.2, S0 + 4.2, z - 1.0, z + 1.0, "#a87848", decal="sea_crate")
    for x, z, key, q in ((83.0, z0 + 1.6, "wine_barrel", 0), (86.0, z0 + 1.6, "wine_barrel", 0), (103.0, z1 - 1.6, "treasure_chest", 2),
                         (105.6, z1 - 1.4, "wine_crate", 0), (118.0, z1 - 1.5, "rope_coil", 0), (122.0, z0 + 1.6, "wine_barrel", 0),
                         (126.4, z0 + 1.4, "lantern", 0), (139.0, z0 + 1.6, "treasure_chest", 0), (98.0, z0 + 1.4, "bottle_note", 0),
                         (145.4, z0 + 1.5, "wine_crate", 0)):
        place(b, key, x, z, S0, q)
    on_wall(b, "z+", z0, 91.0, 9.6, 9.0, 1.8, 0.2, TIMBER, dec=sign_decal("THIS PASSAGE IS NOT HERE", TIMBER, "#f4e0b0", 5.0))
    x0, x1, z0, z1 = HUT8_IN
    tiled(b, HUT8_IN, S0, "#8a7a60", "sea_cobble", 8.0)
    b.box([(x0 + x1) / 2.0, S0 + 0.4, z1 + T - 1.4], [5.8, 0.8, 1.6], TIMBER)
    room(b, "the liquor run", SECRET, S0, S0 + 6.0, (108.0, S0, -25.5))


def _tunnel(b: ArenaArea) -> None:
    """The smugglers' tunnel from the cave to the hotel's cellar, and the way
    in off the beach."""
    x0, x1, z0, z1 = TUNNEL
    tiled(b, rect(x0, x1, z0, z1), S0, "#9a8a68", "sea_cobble", 10.0)
    tiled(b, TUN_MOUTH, S0, "#c8a868", "sea_cobble", 10.0)
    for k in range(5):
        x = -119.0 + k * 11.6
        if TUN_MOUTH[0] - 1.0 < x < TUN_MOUTH[1] + 1.0:
            continue
        for z in (z0 + 0.5, z1 - 0.5):
            box(b, x - 0.6, x + 0.6, S0, CEIL - 1.0, z - 0.5, z + 0.5, TIMBER_D)
        box(b, x - 0.7, x + 0.7, CEIL - 1.0, CEIL, z0, z1, TIMBER)
        _lantern(b, x + 0.6, 8.2, z0 + 0.5, wall="x+")
    for k in range(4):
        z = -56.0 + k * 11.0
        for x in (TUN_MOUTH[0] + 0.5, TUN_MOUTH[1] - 0.5):
            box(b, x - 0.5, x + 0.5, S0, CEIL - 1.0, z - 0.6, z + 0.6, TIMBER_D)
        box(b, TUN_MOUTH[0], TUN_MOUTH[1], CEIL - 1.0, CEIL, z - 0.7, z + 0.7, TIMBER)
        _lantern(b, TUN_MOUTH[0] + 1.0 if k % 2 else TUN_MOUTH[1] - 1.0, 8.2, z, wall="x+" if k % 2 else "x-")
    for x, z, key, q in ((-107.6, -52.0, "wine_barrel", 0), (-107.8, -49.0, "wine_barrel", 0), (-100.4, -38.0, "crab_pot", 1),
                         (-90.0, -76.2, "rope_coil", 0), (-82.0, -67.8, "wine_crate", 2),
                         (-115.6, -76.0, "wine_barrel", 0), (-100.4, -22.4, "bucket", 0)):
        place(b, key, x, z, S0, q)
    on_wall(b, "x-", TUN_MOUTH[1], -31.0, 9.4, 8.0, 2.0, 0.2, TIMBER, dec=sign_decal("TO THE HOTEL (GUESTS WITH BARRELS ONLY)", TIMBER, "#f4e0b0", 4.0))
    room(b, "the smugglers' tunnel", rect(x0 + 12.0, x1, z0, z1), S0, S0 + 6.0, (-90.0, S0, -72.0))


# ================================================================ the promenade
def _bathing_machine(b: ArenaArea, x: float, z: float, y: float, colour: str, stripe: str, quarter: int = 0) -> None:
    """A real one: a hut on wheels that used to be drawn into the sea; you can get in."""
    w, d = 8.4, 11.0
    parts = [B(0.0, 2.2, 0.0, w, 0.6, d, TIMBER)]
    for sx in (-1.0, 1.0):
        parts.append(B(sx * (w / 2.0 - 0.25), 2.8, 0.0, 0.5, 9.0, d, WHITE, dec=stripe, wrap=True))
        for dz in (-3.4, 3.4):
            parts.append(M("disc", sx * (w / 2.0 + 0.35), 0.0, dz, 3.8, 3.8, 0.5, TIMBER_D, turn=1))
    parts += [B(0.0, 2.8, -d / 2.0 + 0.25, w - 1.0, 9.0, 0.5, WHITE, dec=stripe, wrap=True),
              B(-2.95, 2.8, d / 2.0 - 0.25, 1.5, 9.0, 0.5, WHITE, dec=stripe, wrap=True), B(2.95, 2.8, d / 2.0 - 0.25, 1.5, 9.0, 0.5, WHITE, dec=stripe, wrap=True),
              B(0.0, 10.8, d / 2.0 - 0.25, 4.4, 1.0, 0.5, colour)]
    for k in range(4):
        parts.append(B(0.0, 11.8 + k * 0.7, 0.0, w + 1.2 - k * 2.2, 0.7, d + 1.4, colour if k % 2 == 0 else WHITE))
    parts += [B(0.0, 1.1, d / 2.0 + 0.7, 5.0, 0.4, 1.4, TIMBER), B(0.0, 0.0, d / 2.0 + 0.7, 4.6, 1.1, 1.0, TIMBER_D),
              B(0.0, 2.8, -d / 2.0 + 1.6, w - 1.4, 1.4, 1.8, colour), B(0.0, 14.6, 0.0, 0.4, 1.4, 0.4, GOLD)]
    stamp(b, parts, x, z, y, quarter)


def _shelter(b: ArenaArea, x: float, z: float, y: float) -> None:
    """A seafront shelter: iron posts, a glazed back, benches out of the wind, a little green roof."""
    w, d = 20.0, 8.0
    box(b, x - w / 2.0, x + w / 2.0, y, y + 0.4, z - d / 2.0, z + d / 2.0, PAVE_R, studs=True)
    for sx in (-1.0, 0.0, 1.0):
        for sz in (-1.0, 1.0):
            box(b, x + sx * (w / 2.0 - 0.5) - 0.25, x + sx * (w / 2.0 - 0.5) + 0.25, y + 0.4, y + 10.0, z + sz * (d / 2.0 - 0.5) - 0.25,
                z + sz * (d / 2.0 - 0.5) + 0.25, WHITE)
    box(b, x - w / 2.0 + 0.75, x - 0.25, y + 2.6, y + 9.4, z - d / 2.0 + 0.4, z - d / 2.0 + 0.6, GLASS, material="glass", alpha=0.3)
    box(b, x + 0.25, x + w / 2.0 - 0.75, y + 2.6, y + 9.4, z - d / 2.0 + 0.4, z - d / 2.0 + 0.6, GLASS, material="glass", alpha=0.3)
    box(b, x - w / 2.0 + 0.75, x - 0.25, y + 0.4, y + 2.6, z - d / 2.0 + 0.35, z - d / 2.0 + 0.65, TURQ)
    box(b, x + 0.25, x + w / 2.0 - 0.75, y + 0.4, y + 2.6, z - d / 2.0 + 0.35, z - d / 2.0 + 0.65, TURQ)
    box(b, x - w / 2.0 - 1.0, x + w / 2.0 + 1.0, y + 10.0, y + 10.7, z - d / 2.0 - 1.0, z + d / 2.0 + 1.0, WHITE)
    for k in range(3):
        box(b, x - w / 2.0 + k * 2.2, x + w / 2.0 - k * 2.2, y + 10.7 + k * 0.9, y + 11.6 + k * 0.9, z - d / 2.0 + k * 1.1, z + d / 2.0 - k * 1.1,
            TURQ if k % 2 == 0 else TURQ_DARK)
    for sx in (-1.0, 1.0):
        stamp(b, fx.bench(6.4, wood=YELLOW, iron=WHITE), x + sx * 5.0, z - 1.6, y + 0.4)


def _kiosk(b: ArenaArea, x: float, z: float, y: float, w: float, colour: str, stripe: str, name: str, facing: str = "z+",
           dome: str = "") -> None:
    """A little shop with a counter and a striped awning (nobody gets in: they pass it out to you)."""
    q = {"z+": 0, "x+": 1, "z-": 2, "x-": 3}[facing]
    parts = [B(0.0, 0.0, 0.0, w, 3.2, 5.0, colour), B(0.0, 3.2, 0.2, w + 0.4, 0.3, 5.8, WHITE), B(0.0, 3.5, -2.2, w, 5.3, 0.6, colour),
             B(-w / 2.0 + 0.25, 3.5, 0.3, 0.5, 5.3, 4.4, colour), B(w / 2.0 - 0.25, 3.5, 0.3, 0.5, 5.3, 4.4, colour),
             B(0.0, 8.8, 0.0, w + 0.6, 0.6, 5.6, WHITE), B(0.0, 9.4, 1.9, w, 1.7, 0.5, YELLOW, dec=sign_decal(name, YELLOW, RED, w / 1.7)),
             B(0.0, 9.4, -0.6, w - 1.0, 1.2, 3.8, colour), B(0.0, 8.1, 3.7, w + 0.6, 0.3, 1.8, WHITE, dec=stripe),
             B(0.0, 7.4, 4.5, w + 0.6, 0.7, 0.14, WHITE, dec=stripe)]
    if dome:
        parts += [C(0.0, 10.6, -0.6, 3.6, 0.8, 3.6, WHITE), M("hemi", 0.0, 11.4, -0.6, 3.6, 1.9, 3.6, dome), S(0.0, 13.1, -0.6, 0.6, 0.6, 0.6, GOLD)]
    stamp(b, parts, x, z, y, q)


def _van(b: ArenaArea, x: float, z: float, y: float) -> None:
    """Mr Drippy's van, side on, its hatch to the sea (its cone turns: the script's)."""
    stamp(b, [B(0.0, 1.4, 0.0, 15.0, 3.2, 6.6, "#fff4e0"), B(-1.6, 4.6, 0.0, 11.8, 5.0, 6.6, "#ffd8e8", dec="sea_pink"), B(6.0, 4.6, 0.0, 3.0, 2.8, 6.2, "#a8dcf0"),
              B(-1.6, 9.6, 0.0, 12.2, 0.5, 7.0, WHITE), B(-2.2, 5.2, 3.33, 7.0, 3.0, 0.1, "#3a2a34"), B(-2.2, 4.7, 3.7, 7.6, 0.3, 0.9, WHITE),
              B(-2.2, 8.4, 4.2, 7.8, 0.3, 1.9, WHITE, dec="sea_pink"), B(0.0, 2.6, 3.34, 14.0, 0.8, 0.1, PINK),
              B(7.6, 1.4, 0.0, 0.4, 0.8, 6.0, STEEL), B(-7.6, 1.4, 0.0, 0.4, 0.8, 6.0, STEEL),
              B(-2.2, 3.0, 3.44, 6.6, 1.3, 0.1, WHITE, dec=sign_decal("MR DRIPPY", WHITE, "#e0407a", 5.0))]
          + [M("disc", sx * 4.8, 0.0, sz * 3.2, 2.8, 2.8, 0.5, "#2a2a30") for sx in (-1.0, 1.0) for sz in (-1.0, 1.0)], x, z, y)


CHIPS = []                       # where a seeker can get a bag of chips: the counters below fill it in


def _chip_stand(b: ArenaArea, x: float, z: float, y: float, facing: str) -> None:
    """Chips to take away.  (Hold on to them.)"""
    out = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}[facing]
    CHIPS.append((x + out[0] * 5.2, y, z + out[1] * 5.2))


def _promenade(b: ArenaArea, rng: random.Random) -> None:
    """Paving in waves, lamps, benches, the pier's gate, vans, kiosks,
    bathing machines, shelters, telescopes and flower beds."""
    y = PROM
    # the paving: a carpet of waves down the middle, a border either side
    for a, c in ((HEAD_X, -96.4), (-96.4, HX)):
        keep = [rect(PUB_HOLE[0] - 0.6, PUB_HOLE[1] + 0.6, PUB_HOLE[2] - 0.1, PUB_HOLE[3] + 0.6),
                rect(PEN_HOLE[0] - 0.6, PEN_HOLE[1] + 0.6, PEN_HOLE[2] - 0.1, PEN_HOLE[3] + 0.6), rect(HEAD_X, -96.0, -27.8, -19.2)]
        for z0, z1, colour, dec, size in ((-33.0, -21.0, CREAM, "sea_waves", 12.0), (-36.0, -33.0, PAVE_R, "tiles", 9.0),
                                          (-21.0, -18.0, PAVE_R, "tiles", 9.0)):
            for piece in carve(rect(a, c, z0, z1), keep):
                if piece[1] - piece[0] > 1.0 and piece[3] - piece[2] > 1.0:
                    tiled(b, piece, y, colour, dec, size)
    # the pier's gate: two domed towers, an arch of lamps between them, turnstiles that do not
    for x in (6.6, 41.4):
        box(b, x - 3.0, x + 3.0, y, y + 13.0, -20.0, -14.6, CREAM)
        for s in (-1.0, 1.0):
            on_wall(b, "z-", -20.0, x, y + 6.0, 3.0, 5.0, 0.2, SKYB, dec="sea_poster%d" % (1 if x < 20.0 else 2))
        box(b, x - 3.4, x + 3.4, y + 13.0, y + 13.8, -20.4, -14.2, WHITE)
        box(b, x - 2.6, x + 2.6, y + 13.8, y + 15.0, -19.6, -15.0, TURQ)
        b.add("hemi", [x, y + 16.9, -17.3], [5.6, 3.8, 5.6], TURQ)
        b.cyl([x, y + 20.2, -17.3], [0.24, 3.0, 0.24], GOLD, collide=False, material="metal")
    box(b, 9.6, 38.4, y + 10.6, y + 13.6, -18.2, -16.4, RED)
    box(b, 9.6, 38.4, y + 13.6, y + 14.2, -18.6, -16.0, GOLD)
    letters(b, 24.0, y + 12.1, -18.2, "THE PIER", 2.7, RED, WHITE, "z-")
    for x, words in ((16.8, "MIND"), (31.2, "THE GULLS")):
        on_wall(b, "z+", -16.4, x, y + 12.1, 13.6, 2.4, 0.2, RED, dec=sign_decal(words, RED, YELLOW, 5.6))
    for x in (16.0, 32.0):
        box(b, x - 0.5, x + 0.5, y, y + 3.4, -18.0, -16.6, TURQ_DARK)
        box(b, x - 0.7, x + 0.7, y + 3.4, y + 3.8, -18.2, -16.4, GOLD)
    # lamps the length of it, benches between, a bed of flowers at every other one
    for k in range(11):
        x = -88.0 + k * 24.0
        if 4.0 < x < 44.0:
            continue
        lamp(b, x, -16.4, y, 12.0)
        if k % 2 == 0 and not -8.0 < x - 8.0 < 2.0:
            stamp(b, fx.bench(6.4, wood=(YELLOW, TURQ, PINK)[k % 3], iron=WHITE), x + 7.0, -17.0, y, 0)
    for x, w in ((-78.0, 9.0), (-26.0, 9.0), (57.0, 9.0), (100.0, 9.0), (146.0, 9.0)):
        box(b, x - w / 2.0, x + w / 2.0, y, y + 1.4, -40.6, -37.4, WHITE)
        blooms(b, x - w / 2.0 + 0.5, x + w / 2.0 - 0.5, y + 1.4, y + 2.5, -40.1, -37.9)
    _shelter(b, -80.0, -29.0, y)
    _shelter(b, 134.0, -29.0, y)
    # Mr Drippy, the kiosks, the bathing machines
    _van(b, -36.0, -30.0, y)
    _kiosk(b, 54.0, -33.6, y, 11.0, SKYB, "sea_blue", "FISH & CHIPS", "z+")
    _chip_stand(b, 54.0, -33.6, y, "z+")
    _kiosk(b, 76.0, -34.2, y, 9.0, MINT, "sea_yellow", "BUCKETS & SPADES", "z+")
    for k, (x, c, st) in enumerate(((94.0, RED, "sea_red"), (106.0, NAVY, "sea_blue"), (118.0, "#d89a20", "sea_yellow"))):
        _bathing_machine(b, x, -33.4, y, c, st)
    # the cut-out board, the weighing machine, the booth for things that have been found
    stamp(b, [B(0.0, 0.0, 0.0, 9.0, 0.4, 2.4, TIMBER), B(-2.9, 0.4, 0.0, 3.2, 7.6, 0.4, SKYB), B(2.9, 0.4, 0.0, 3.2, 7.6, 0.4, SKYB),
              B(0.0, 0.4, 0.0, 2.6, 7.6, 0.4, SKYB), B(0.0, 8.0, 0.0, 9.4, 0.8, 0.5, YELLOW, dec=sign_decal("STICK YOUR FACE IN", YELLOW, RED, 9.0)),
              B(-2.9, 0.5, 0.24, 3.0, 4.6, 0.06, WHITE, dec="sea_cutout1"), B(2.9, 0.5, 0.24, 3.0, 4.6, 0.06, WHITE, dec="sea_cutout2")],
          -52.0, -36.0, y)
    _kiosk(b, -104.6, -36.4, y, 9.0, LILAC, "sea_pink", "LOST & GULLED", "z+")
    # things to be, all along it
    for x, z, key, q in ((-70.0, -17.2, "payscope", 0), (-46.0, -17.2, "payscope", 0), (140.0, -17.2, "payscope", 0), (-88.0, -25.0, "deckchair", 0), (-74.0, -23.0, "deckchair_blue", 0), (-94.0, -30.4, "bath_chair", 1),
                         (-42.6, -22.6, "ice_cream", 0), (-60.6, -32.6, "candy_floss", 0), (-100.0, -30.4, "suitcase", 0),
                         (46.8, -27.6, "chip_cone", 0), (62.4, -30.0, "bin", 0), (70.0, -30.0, "toy_windmills", 0), (82.4, -30.4, "bucket", 0), (84.6, -33.0, "postcard_rack", 0), (88.0, -22.0, "deckchair", 0), (112.4, -36.0, "bathing_machine", 0), (150.0, -34.0, "postcard_rack", 0), (166.0, -32.0, "palm_pot", 0),
                         (-14.0, -17.4, "bollard", 0), (64.0, -17.0, "bollard", 0), (-20.4, -36.4, "palm_pot", 0),
                         (31.0, -37.0, "postcard_rack", 0), (22.0, -37.6, "bath_chair", 2), (-66.6, -36.0, "penny_slot", 0),
                         (124.4, -37.0, "fortune", 0)):
        place(b, key, x, z, y, q)
    place(b, "chip_cone", 56.8, -31.0, y + 3.5)
    place(b, "chip_cone", 51.6, -31.0, y + 3.5)
    place(b, "toy_boat", 77.6, -31.6, y + 3.5)
    place(b, "lunch_box", -106.6, -33.8, y + 3.5)
    place(b, "teddy_bear", -102.6, -30.8, y)


# ================================================================ the Grand Hotel
HOTEL_PINK = "#ffc8c0"
HOTEL_IN = {"ballroom": "#f8e4c0", "lobby": "#a83a4a", "palm": "#c8ecd8", "kitchen": "#f4f4ea"}
GILT = "#dcae3c"

WELL_G = rect(-61.0, -51.0, -86.0, -67.0)      # the grand stair's well in the floor above
STAIR_G = rect(-61.0, -51.0, -86.0, -62.0)
GALLERY_H = rect(HI[0], BX - 0.3, HI[2], -80.8)  # the musicians' gallery over the ballroom
WELL_R = rect(-38.4, -18.0, -90.0, -84.0)      # the back stair's way out onto the roof
CORR = (-67.0, -60.0)                          # the first-floor corridor (z)
ROOMS_Z = -59.4

SOUTH = [(-108.0, -102.4, 19.0, 35.0), (-99.8, -94.4, 19.0, 35.0), (-91.6, -84.4, F1, 26.0), (-91.6, -84.4, 27.4, 35.0),
         (-81.6, -76.2, 19.0, 35.0), (-73.8, -70.0, 19.0, 35.0), (-60.0, -52.0, F1, 26.4), (-66.4, -62.6, 19.4, 25.6),
         (-49.4, -45.6, 19.4, 25.6), (-42.2, -35.6, 18.6, 26.0), (-33.2, -25.8, F1, 25.6), (-23.4, -16.8, 18.6, 26.0),
         (-66.4, -62.4, 31.6, 37.6), (-59.6, -53.6, F2, 38.0), (-49.4, -44.4, 31.6, 37.6), (-41.4, -36.4, 31.6, 37.6),
         (-32.6, -27.6, 31.6, 37.6), (-23.4, -18.4, 31.6, 37.6)]
NORTH = [(-66.8, -61.6, F1, 25.0), (-59.6, -52.4, F2, 38.4), (-35.0, -29.0, 20.0, 25.4), (-34.0, -28.0, 32.4, 37.4)]
EAST = [(-80.8, -75.0, F1, 25.2), (-67.0, -60.4, 18.6, 26.0), (-56.0, -50.0, 18.6, 26.0), (-65.6, -61.4, 31.6, 37.6),
        (-56.0, -50.0, 31.6, 37.6), (-79.0, -73.0, 31.6, 37.6)]


def _windows(b: ArenaArea, axis: str, at: float, holes: Sequence[Tuple[float, float, float, float]], out: int, floors: Sequence[float],
             frame: str = WHITE) -> None:
    """Frames and glass for the windows among ``holes``; a trim round the doors."""
    for a, c, y0, y1 in holes:
        if any(abs(y0 - f) < 0.01 for f in floors):
            trim(b, axis, at, T, a, c, y0, y1, frame, width=0.6, proud=0.3)
            continue
        mid = (a + c) / 2.0
        glass = [at, (y0 + y1) / 2.0, mid] if axis == "z" else [mid, (y0 + y1) / 2.0, at]
        b.box(glass, [0.3, y1 - y0, c - a] if axis == "z" else [c - a, y1 - y0, 0.3], GLASS, material="glass", alpha=0.36)
        bars = [((a + c) / 2.0, c - a + 1.3, y0 - 0.6, y0 + 0.05, 0.9), ((a + c) / 2.0, c - a + 1.3, y1 - 0.05, y1 + 0.7, 0.8),
                (a - 0.25, 0.6, y0 + 0.05, y1 - 0.05, 0.7), (c + 0.25, 0.6, y0 + 0.05, y1 - 0.05, 0.7),
                (mid, 0.24, y0 + 0.05, y1 - 0.05, 0.1), (mid, c - a, y0 + (y1 - y0) * 0.62, y0 + (y1 - y0) * 0.62 + 0.24, 0.1)]
        for u, w, ya, yb, proud in bars:
            depth = T + 2.0 * proud if proud > 0.2 else 0.5
            if axis == "z":
                b.box([at, (ya + yb) / 2.0, u], [depth, yb - ya, w], frame)
            else:
                b.box([u, (ya + yb) / 2.0, at], [w, yb - ya, depth], frame)


def _awning(b: ArenaArea, x0: float, x1: float, z: float, y: float, dec: str, reach: float = 3.4) -> None:
    """A striped blind out over a window or a door, in three steps, with its valance."""
    for k in range(3):
        d = reach / 3.0
        box(b, x0, x1, y - k * 0.4 - 0.45, y - k * 0.4, z + k * d, z + (k + 1) * d, WHITE, decal=dec, collide=False)["dw"] = 1
    box(b, x0, x1, y - 2.1, y - 1.25, z + reach - 0.14, z + reach, WHITE, decal=dec, collide=False)


def _hotel_shell(b: ArenaArea) -> None:
    x0, x1, z0, z1 = HOTEL
    first = len(b.parts)
    slab_holes = [CELL_HOLE]
    mass(b, HI, TOWN, F1, TIMBER, holes=slab_holes)
    # the walls
    openings(b, "x", z1 - T / 2.0, T, x0 + T, x1 - T, TOWN, ROOF, HOTEL_PINK, SOUTH)
    openings(b, "x", z0 + T / 2.0, T, x0 + T, x1 - T, TOWN, ROOF, HOTEL_PINK, NORTH)
    openings(b, "z", x1 - T / 2.0, T, z0, z1, TOWN, ROOF, HOTEL_PINK, EAST)
    openings(b, "z", x0 + T / 2.0, T, z0, z1, TOWN, ROOF, HOTEL_PINK, [])
    for a, c in ((-91.6, -84.4), (-60.0, -52.0), (-33.2, -25.8)):
        box(b, a, c, TOWN, F1, z1 - T, z1, WHITE)
    box(b, -66.8, -61.6, TOWN, F1, z0, z0 + T, WHITE)
    box(b, x1 - T, x1, TOWN, F1, -80.8, -75.0, WHITE)
    _windows(b, "x", z1 - T / 2.0, SOUTH, 1, (F1, F2))
    _windows(b, "x", z0 + T / 2.0, NORTH, -1, (F1, F2))
    _windows(b, "z", x1 - T / 2.0, EAST, 1, (F1, F2))
    # string courses, quoins, the cornice; the first floor and the roof
    for ya, yb, proud in ((C1 + 0.1, C1 + 0.9, 0.5), (39.4, 40.6, 0.9), (17.0, 17.5, 0.2)):
        for a, c in _between(x0, x1, [(h[0] - 0.9, h[1] + 0.9) for h in SOUTH if h[2] < yb + 0.7 and h[3] > ya - 0.7]):
            box(b, a, c, ya, yb, z1, z1 + proud, WHITE)
        for a, c in _between(z0, z1, [(h[0] - 0.9, h[1] + 0.9) for h in EAST if h[2] < yb + 0.7 and h[3] > ya - 0.7]):
            box(b, x1, x1 + proud, ya, yb, a, c, WHITE)
        for a, c in _between(x0, x1, [(h[0] - 0.9, h[1] + 0.9) for h in NORTH if h[2] < yb + 0.7 and h[3] > ya - 0.7]):
            box(b, a, c, ya, yb, z0 - proud, z0, WHITE)
    for u in (x0 + 0.9, BX, LX, x1 - 0.9):
        for k in range(8):
            y = 17.6 + k * 2.7
            if abs(y - C1) < 1.4 or y > 38.0:
                continue
            box(b, u - (0.9 if k % 2 else 0.7), u + (0.9 if k % 2 else 0.7), y, y + 1.5, z1, z1 + 0.3, WHITE)
    upstairs = rect(BX + 0.3, HI[1], HI[2], HI[3])
    mass(b, upstairs, C1, F2, "#f4e6cc", holes=[WELL_G])
    slab(b, GALLERY_H, F2, F2 - C1, "#f4e6cc")
    mass(b, HI, C2, ROOF, "#f6ead4", holes=[WELL_R])
    # the parapet: posts, a balustrade, urns; the corner turrets with their domes; the name in lights
    for axis, at, lo, hi, gaps in (("x", z1 - 0.7, x0 + 12.0, x1 - 12.0, []), ("x", z0 + 0.7, x0, x1, []),
                                   ("z", x1 - 0.7, z0 + 1.4, z1 - 12.0, []), ("z", x0 + 0.7, z0 + 1.4, z1 - 12.0, [])):
        ironwork(b, axis, at, lo, hi, ROOF, WHITE, gaps=gaps, h=4.2, every=7.0)
    for x, s in ((x0 + 5.6, -1.0), (x1 - 5.6, 1.0)):
        z = z1 - 5.6
        box(b, x - 5.6, x + 5.6, ROOF, 50.0, z - 5.6, z + 5.6, HOTEL_PINK)
        box(b, x - 6.2, x + 6.2, 50.0, 51.0, z - 6.2, z + 6.2, WHITE)
        for facing, at in (("z+", z + 5.6), ("x+" if s > 0 else "x-", x + s * 5.6), ("z-", z - 5.6)):
            u = x if facing[0] == "z" else z
            on_wall(b, facing, at, u, 45.6, 5.0, 6.0, 0.4, WHITE)
            on_wall(b, facing, at + (0.4 if facing in ("z+", "x+") else -0.4), u, 45.6, 3.8, 5.0, 0.1, "#5a9ac8", dec="sea_sash", collide=False)
        b.add("hemi", [x, 55.0, z], [11.6, 8.0, 11.6], TURQ)
        for k in range(4):
            b.cyl([x, 51.4 + k * 2.0, z], [11.9 - k * k * 0.62, 0.3, 11.9 - k * k * 0.62], WHITE, collide=False)
        b.cyl([x, 60.4, z], [2.0, 3.0, 2.0], WHITE)
        b.cone([x, 63.0, z], [2.6, 2.4, 2.6], TURQ, collide=False)
    box(b, -86.0, -40.0, ROOF, 48.4, z1 - 2.0, z1 - 1.0, RED)
    box(b, -87.0, -39.0, 48.4, 49.2, z1 - 2.4, z1 - 0.6, GILT)
    b.cyl([-63.0, 52.7, z1 - 1.5], [0.4, 7.0, 0.4], GILT, material="metal", collide=False)
    letters(b, -63.0, 44.8, z1 - 1.0, "GRAND HOTEL", 4.9, RED, WHITE, "z+")
    # the blinds, the entrance's canopy with the balcony over it
    for a, c, dec in ((-109.0, -101.4, "sea_red"), (-100.8, -93.4, "sea_red"), (-82.6, -75.2, "sea_red"), (-74.8, -69.0, "sea_red"),
                      (-43.2, -34.6, "sea_blue"), (-24.4, -15.8, "sea_blue")):
        _awning(b, a, c, z1, 27.6 if dec == "sea_blue" else 37.6, dec)
    slab(b, rect(-64.0, -48.0, z1, KERB_Z + 3.0), F2, 1.2, WHITE)
    for x in (-63.2, -48.8):
        b.cyl([x, (PROM + C1) / 2.0, KERB_Z + 2.2], [1.1, C1 - PROM, 1.1], WHITE)
    ironwork(b, "x", KERB_Z + 2.6, -64.0, -48.0, F2)
    for x in (-63.8, -48.2):
        ironwork(b, "z", x, z1 + 0.2, KERB_Z + 2.3, F2)
    on_wall(b, "z+", KERB_Z + 3.0, -56.0, 28.6, 15.6, 1.1, 0.16, GILT, dec=sign_decal("HOT AND COLD WATER (SEA)", GILT, NAVY, 13.0), collide=False)
    covering(b, rect(-59.4, -52.6, z1 + 0.1, KERB_Z - 0.1), TOWN, RED, "")
    # the back of it: pipes, the kitchen's fan, what the guests do not see
    for x, top in ((-106.0, ROOF), (-79.0, ROOF), (-45.6, 40.0), (-21.0, 40.0)):
        b.cyl([x, (TOWN + top) / 2.0, z0 - 0.45], [0.7, top - TOWN, 0.7], "#6a8a90")
        for y in (20.0, 27.0, 34.0):
            b.cyl([x, y, z0 - 0.45], [1.0, 0.5, 1.0], "#6a8a90")
    b.cyl([-41.0, 23.4, z0 - 0.3], [4.4, 0.6, 4.4], STEEL, r=[math.pi / 2.0, 0.0, 0.0], material="metal", collide=False)
    box(b, -44.0, -38.0, 21.0, 25.8, z0 - 0.2, z0, "#8a9298")
    on_wall(b, "z-", z0, -72.0, 20.6, 7.0, 2.4, 0.16, WHITE, dec=sign_decal("STAFF ONLY. GULLS ARE NOT STAFF", WHITE, RED, 3.0))
    on_wall(b, "z-", z0, -92.0, 20.4, 4.4, 5.8, 0.16, WHITE, dec="sea_poster2")
    on_wall(b, "z-", z0, -98.6, 20.4, 4.4, 5.8, 0.16, WHITE, dec="sea_poster1")
    for x in (-99.0, -86.0):
        on_wall(b, "z-", z0, x, 33.0, 4.6, 5.4, 0.3, WHITE, dec="sea_sash")
        on_wall(b, "z-", z0, x, 29.9, 5.6, 0.6, 0.8, WHITE)
    for z in (-84.0, -72.0, -60.0):
        on_wall(b, "x-", x0, z, 33.0, 4.6, 5.4, 0.3, WHITE, dec="sea_sash")
        on_wall(b, "x-", x0, z, 29.9, 5.6, 0.6, 0.8, WHITE)
    dress(b, first, (HOTEL_PINK,), "sea_stucco")
    # the terrace: planters along the kerb
    for x in (-106.0, -98.6, -80.0, -72.6, -43.0, -38.4, -21.0, -17.0):
        box(b, x - 1.5, x + 1.5, TOWN, TOWN + 1.3, KERB_Z - 1.9, KERB_Z - 0.3, WHITE)
        blooms(b, x - 1.2, x + 1.2, TOWN + 1.3, TOWN + 2.5, KERB_Z - 1.7, KERB_Z - 0.5)


def _between(lo: float, hi: float, gaps: Sequence[Tuple[float, float]]) -> List[Tuple[float, float]]:
    """What is left of lo..hi with ``gaps`` taken out."""
    out, cursor = [], lo
    for a, c in sorted(gaps):
        if a - cursor > 0.3:
            out.append((cursor, a))
        cursor = max(cursor, c)
    if hi - cursor > 0.3:
        out.append((cursor, hi))
    return out


def _tea_table(b: ArenaArea, x: float, z: float, y: float, cloth: str = WHITE) -> None:
    stamp(b, [C(0.0, 0.0, 0.0, 2.0, 0.24, 2.0, GILT), C(0.0, 0.24, 0.0, 0.5, 2.5, 0.5, GILT), C(0.0, 2.74, 0.0, 4.2, 0.26, 4.2, cloth),
              C(0.0, 1.9, 0.0, 4.4, 0.84, 4.4, cloth)], x, z, y)


def _ballroom(b: ArenaArea) -> None:
    """The ballroom, two storeys high: a sprung floor, the mighty organ on
    its stage, the musicians' gallery over it, murals gone soft with sun."""
    area = rect(HI[0], BX - 0.3, HI[2], HI[3])
    x0, x1, z0, z1 = area
    south = [(a, c, lo - (1.0 if lo == F1 else 0.0), hi) for a, c, lo, hi in SOUTH]
    openings(b, "z", BX, P, z0, z1, F1, C2, HOTEL_IN["ballroom"], [(-73.0, -65.0, F1, 26.0), (-89.0, -82.6, F2, 38.0)])
    interior(b, area, F1, C2, HOTEL_IN["ballroom"], holes={"z+": south, "x+": [(-73.0, -65.0, F1 - 1.0, 26.0), (-89.0, -82.6, C1, 38.0)]},
             walls={"z-": "#e8b8a0"})
    trim(b, "z", BX, P, -73.0, -65.0, F1, 26.0, GILT, width=0.6)
    trim(b, "z", BX, P, -89.0, -82.6, F2, 38.0, GILT, width=0.5)
    tiled(b, rect(x0, x1, z0, z1), F1, "#c88a50", "planks", 11.0)
    for piece, c, dec, s in ((rect(-105.0, -74.6, -78.0, -54.0), "#e8b878", "sea_parquet", 7.6),):
        tiled(b, piece, F1 + 0.05, c, dec, s)
    # pilasters and murals down the west wall and between the windows
    for k in range(5):
        z = -76.0 + k * 6.8
        on_wall(b, "x+", x0 + PAINT, z, (F1 + C2) / 2.0, 1.3, C2 - F1, 0.5, "#f4e8d0")
        on_wall(b, "x+", x0 + PAINT, z, 37.8, 2.0, 1.4, 0.8, GILT)
        if k < 4:
            on_wall(b, "x+", x0 + PAINT, z + 3.4, 26.8, 5.0, 14.0, 0.2, WHITE, dec="sea_mural%d" % (1 + k % 2))
            on_wall(b, "x+", x0 + PAINT, z + 3.4, 34.3, 5.4, 0.6, 0.36, GILT)
            on_wall(b, "x+", x0 + PAINT, z + 3.4, 19.4, 5.4, 0.6, 0.36, GILT)
    for z in (-79.0, -60.0, -52.0):
        on_wall(b, "x-", x1 - PAINT, z, (F1 + C2) / 2.0, 1.3, C2 - F1, 0.5, "#f4e8d0")
        on_wall(b, "x-", x1 - PAINT, z, 37.8, 2.0, 1.4, 0.8, GILT)
    box(b, x0 + PAINT, x1 - PAINT, C2 - 1.2, C2, z1 - PAINT - 0.8, z1 - PAINT, GILT)
    for k in range(3):                                   # the ceiling, coffered
        for n in range(3):
            cx, cz = x0 + 7.4 + n * 13.6, -74.0 + k * 9.6
            b.box([cx, C2 - 0.14, cz], [10.6, 0.3, 7.6], "#fdf4dc", collide=False, decal="sea_rose")["dw"] = 1
    # the gallery, its front, what holds it up; the stage and the organ under it
    ironwork(b, "x", GALLERY_H[3] - 0.25, x0, x1, F2, GILT, h=3.6)
    box(b, x0 + PAINT, x1 - PAINT, C1 - 0.7, F2 + 0.02, GALLERY_H[3], GALLERY_H[3] + 0.3, "#f4e8d0")
    tiled(b, rect(x0 + PAINT, x1 - PAINT, z0 + PAINT, GALLERY_H[3] - 0.5), F2, "#a83a4a", "sea_carpet", 9.0)
    for x in (-106.4, -98.6, -80.8, -72.8):
        b.cyl([x, (F1 + C1) / 2.0, GALLERY_H[3] - 1.4], [1.4, C1 - F1, 1.4], "#f4e8d0")
        b.box([x, C1 - 0.5, GALLERY_H[3] - 1.4], [2.1, 1.0, 2.1], GILT, collide=False)
    box(b, -97.4, -82.0, F1, F1 + 2.0, z0 + PAINT, -81.6, "#7a2a3a")
    box(b, -97.6, -81.8, F1 + 2.0, F1 + 2.3, z0 + PAINT, -81.4, GILT)
    for s in (-1.0, 1.0):
        box(b, -89.7 + s * 9.0 - 1.4, -89.7 + s * 9.0 + 1.4, F1, F1 + 1.15, -86.0, -82.4, "#7a2a3a")
    y = F1 + 2.3
    stamp(b, [B(0.0, 0.0, 0.0, 6.4, 3.0, 2.6, WHITE), B(0.0, 3.0, -0.5, 6.4, 2.4, 1.6, WHITE), B(0.0, 2.6, 1.7, 5.6, 0.4, 1.0, "#f8f4e8"),
              B(0.0, 3.6, 0.7, 5.6, 0.4, 0.9, "#f8f4e8"), B(-3.5, 0.0, 0.2, 0.7, 5.8, 3.2, GILT), B(3.5, 0.0, 0.2, 0.7, 5.8, 3.2, GILT),
              B(0.0, 5.4, -0.5, 6.4, 0.5, 1.8, GILT), B(0.0, 0.0, 3.8, 4.4, 1.7, 1.2, TIMBER)], -89.7, -87.6, y, 0)
    for k in range(9):
        h = 5.4 + abs(4 - k) * 0.5
        b.cyl([-95.7 + k * 1.5, y + h / 2.0, z0 + 0.9], [1.2, h, 1.2], GILT, material="metal")
    # tables round the floor
    for x, z, c in ((-107.0, -70.0, WHITE), (-107.0, -58.0, PINK), (-106.6, -50.4, WHITE), (-96.0, -50.0, PINK), (-79.6, -50.0, WHITE), (-72.0, -59.0, PINK),
                    (-72.2, -77.0, WHITE)):
        _tea_table(b, x, z, F1, c)
    for x, z, key, yy, q in ((-107.0, -70.0, "cake_stand", F1 + 3.0, 0), (-106.6, -50.4, "teapot", F1 + 3.0, 0), (-79.6, -50.0, "cake_stand", F1 + 3.0, 0),
                             (-96.0, -50.0, "teacups", F1 + 3.0, 0), (-72.2, -77.0, "rose_vase", F1 + 3.0, 0), (-103.4, -66.0, "bistro_chair", F1, 1), (-103.6, -54.4, "bistro_chair", F1, 1), (-92.4, -49.6, "bistro_chair", F1, 3),
                             (-75.8, -50.4, "bistro_chair", F1, 3), (-75.2, -61.6, "bistro_chair", F1, 0), (-109.0, -64.0, "palm_pot", F1, 0),
                             (-101.2, -48.8, "palm_pot", F1, 0), (-70.8, -48.9, "palm_pot", F1, 0), (-108.6, -78.6, "gramophone", F1, 1), (-94.8, -83.4, "music_stand", y, 0), (-84.4, -83.4, "euphonium", y, 0),
                             (-104.0, -85.0, "music_stand", F2, 0), (-86.0, -86.0, "euphonium", F2, 0),
                             (-76.0, -86.4, "music_stand", F2, 0)):
        place(b, key, x, z, yy, q)
    room(b, "the ballroom", rect(x0, x1, -80.8, z1), F1, F1 + 8.0, (-90.0, F1, -66.0))
    room(b, "the musicians' gallery", GALLERY_H, F2, F2 + 8.0, (-90.0, F2, -84.0))


def _lobby(b: ArenaArea) -> None:
    """Reception: the grand stair, the desk, the lift that is out of order."""
    area = rect(BX + 0.3, LX - 0.3, HI[2], HI[3])
    x0, x1, z0, z1 = area
    red = HOTEL_IN["lobby"]
    openings(b, "z", LX, P, z0, z1, F1, C1, red, [(-60.4, -53.0, F1, 25.6), (-79.0, -73.0, F1, 25.0)])
    interior(b, area, F1, C1, red, holes={"z+": [(a, c, lo - (1.0 if lo == F1 else 0.0), hi) for a, c, lo, hi in SOUTH],
                                          "z-": [(a, c, lo - 1.0, hi) for a, c, lo, hi in NORTH],
                                          "x-": [(-73.0, -65.0, F1 - 1.0, 26.0)], "x+": [(-60.4, -53.0, F1 - 1.0, 25.6), (-79.0, -73.0, F1 - 1.0, 25.0)]})
    trim(b, "z", LX, P, -60.4, -53.0, F1, 25.6, GILT, width=0.5)
    trim(b, "z", LX, P, -79.0, -73.0, F1, 25.0, GILT, width=0.5)
    tiled(b, area, F1, "#b8384a", "sea_check", 7.8)
    box(b, x0 + PAINT, x1 - PAINT, C1 - 0.8, C1, z1 - PAINT - 0.5, z1 - PAINT, GILT)
    # the grand stair, a runner up it, its balustrades
    flight(b, "z", STAIR_G[3], STAIR_G[2], STAIR_G[0], STAIR_G[1], F1, F2, "#f4e8d0", fill=F1, rise=1.5)
    n = 9
    for k in range(n):
        za, zb = STAIR_G[3] - k * 24.0 / n, STAIR_G[3] - (k + 1) * 24.0 / n
        top = F1 + (F2 - F1) * (k + 1) / n
        b.box([-56.0, top + 0.03, (za + zb) / 2.0], [5.6, 0.06, 24.0 / n - 0.02], "#c8283a", collide=False)
        b.box([-56.0, top - (F2 - F1) / n / 2.0, za + 0.03], [5.6, (F2 - F1) / n, 0.06], "#b82232", collide=False)
        for x in (STAIR_G[0] - 0.3, STAIR_G[1] + 0.3):
            box(b, x - 0.25, x + 0.25, F1, top + 3.0, zb, za, "#f8eedc", decal="sea_lattice")
            box(b, x - 0.45, x + 0.45, top + 3.0, top + 3.3, zb, za, GILT)
    for x in (STAIR_G[0] - 0.3, STAIR_G[1] + 0.3):
        box(b, x - 0.8, x + 0.8, F1, F1 + 5.0, STAIR_G[3], STAIR_G[3] + 1.6, GILT)
        b.sphere([x, F1 + 5.8, STAIR_G[3] + 0.8], [1.7, 1.7, 1.7], "#fff0c0", material="neon", collide=False)
    # the desk and the keys (one is missing), the lift, a trolley
    stamp(b, [B(0.0, 0.0, 0.0, 9.0, 3.4, 2.4, TIMBER_D), B(0.0, 3.4, 0.0, 9.6, 0.4, 3.0, GILT), B(0.0, 0.5, 1.23, 8.0, 2.2, 0.1, TIMBER, dec="panels")],
          x1 - 4.6, -68.6, F1, 3)
    on_wall(b, "x-", x1 - PAINT, -68.4, F1 + 7.0, 8.0, 5.0, 0.4, TIMBER, dec="sea_keys")
    on_wall(b, "x-", x1 - PAINT, -68.4, F1 + 10.2, 6.6, 1.1, 0.3, GILT, dec=sign_decal("RECEPTION", GILT, NAVY, 6.0))
    lx, lz = x0 + 3.2, z1 - 3.4
    for dx in (-2.6, 2.6):
        for dz in (-2.6, 2.6):
            box(b, lx + dx - 0.25, lx + dx + 0.25, F1, C1, lz + dz - 0.25, lz + dz + 0.25, GILT)
    for side, a, c, at in (("z", lz - 2.35, lz + 2.35, lx + 2.6), ("z", lz - 2.35, lz + 2.35, lx - 2.6), ("x", lx - 2.35, lx + 2.35, lz - 2.6),
                           ("x", lx - 2.35, lx + 2.35, lz + 2.6)):
        ironwork(b, side, at, a, c, F1, GILT, h=9.0, every=4.7)
    box(b, lx - 2.3, lx + 2.3, F1 + 0.4, F1 + 0.8, lz - 2.3, lz + 2.3, "#8a2a3a")
    on_wall(b, "x+", lx + 2.9, lz, F1 + 10.2, 5.2, 1.5, 0.24, WHITE, dec=sign_decal("BACK IN 5 MINUTES. JUNE 1961", WHITE, RED, 3.4))
    for x, z, key, y, q in ((x1 - 4.8, -66.0, "typewriter", F1 + 3.8, 3), (x1 - 4.6, -71.6, "fire_bell", F1 + 3.8, 3), (-48.4, -50.4, "luggage_cart", F1, 1),
                            (-52.4, -49.0, "suitcase", F1, 0), (-64.4, -58.4, "armchair", F1, 1), (-64.8, -62.6, "palm_pot", F1, 0), (-46.4, -62.6, "palm_pot", F1, 0),
                            (-65.4, -70.0, "grandfather_clock", F1, 1), (-65.2, -83.4, "bath_chair", F1, 0), (-46.6, -86.6, "bin", F1, 0)):
        place(b, key, x, z, y, q)
    _strip(b, -66.0, -46.0, -52.6, C1, WARM, 0.6)
    _strip_z(b, -64.4, -88.0, -66.0, C1, WARM, 0.5)
    _strip_z(b, -47.6, -88.0, -66.0, C1, WARM, 0.5)
    room(b, "the hotel lobby", area, F1, F1 + 8.0, (-56.0, F1, -55.0))


def _palm_court(b: ArenaArea) -> None:
    """Teas: palms, wicker, a piano; and the kitchen the scones come out of."""
    area = rect(LX + 0.3, HI[1], KZ + 0.3, HI[3])
    x0, x1, z0, z1 = area
    openings(b, "x", KZ, P, x0, HI[1], F1, C1, HOTEL_IN["palm"], [(-42.4, -36.8, F1, 25.0)])
    interior(b, area, F1, C1, HOTEL_IN["palm"],
             holes={"z+": [(a, c, lo - (1.0 if lo == F1 else 0.0), hi) for a, c, lo, hi in SOUTH], "x+": list(EAST),
                    "x-": [(-60.4, -53.0, F1 - 1.0, 25.6)], "z-": [(-42.4, -36.8, F1 - 1.0, 25.0)]}, walls={"z-": "#f0b8c0"})
    trim(b, "x", KZ, P, -42.4, -36.8, F1, 25.0, WHITE, width=0.5)
    tiled(b, area, F1, "#f4ecd8", "sea_tile", 7.4)
    on_wall(b, "z+", z0 + PAINT, -27.0, F1 + 6.4, 16.0, 7.4, 0.2, WHITE, dec="sea_mural3")
    on_wall(b, "z+", z0 + PAINT, -27.0, F1 + 10.4, 17.0, 0.6, 0.4, GILT)
    on_wall(b, "z+", z0 + PAINT, -27.0, F1 + 2.4, 17.0, 0.6, 0.4, GILT)
    for x, z, c in ((-38.0, -53.0, WHITE), (-29.0, -57.4, PINK), (-20.6, -52.4, WHITE), (-20.0, -62.6, PINK), (-35.6, -63.6, WHITE)):
        _tea_table(b, x, z, F1, c)
    stamp(b, [B(0.0, 2.4, 0.0, 5.0, 1.2, 6.0, WHITE), B(0.0, 2.8, 3.4, 4.6, 0.3, 0.9, "#f8f4e8"), B(0.0, 3.6, -0.4, 5.0, 0.14, 5.2, WHITE),
              B(-2.0, 0.0, 2.0, 0.4, 2.4, 0.4, WHITE), B(2.0, 0.0, 2.0, 0.4, 2.4, 0.4, WHITE), B(0.0, 0.0, -2.0, 0.4, 2.4, 0.4, WHITE)], -27.4, -66.0, F1, 1)
    for x, z, key, y, q in ((-38.0, -53.0, "cake_stand", F1 + 3.0, 0), (-29.0, -57.4, "teapot", F1 + 3.0, 0), (-20.6, -52.4, "teacups", F1 + 3.0, 0),
                            (-20.0, -62.6, "cake_stand", F1 + 3.0, 0), (-35.6, -63.6, "rose_vase", F1 + 3.0, 0), (-41.6, -49.6, "palm_pot", F1, 0),
                            (-17.4, -49.4, "palm_pot", F1, 0), (-41.4, -64.6, "palm_pot", F1, 0),
                            (-34.6, -51.6, "bistro_chair", F1, 3), (-25.8, -57.6, "bistro_chair", F1, 3), (-23.8, -53.4, "bistro_chair", F1, 1),
                            (-32.4, -57.0, "bistro_chair", F1, 1), (-23.6, -63.0, "bistro_chair", F1, 1)):
        place(b, key, x, z, y, q)
    _strip(b, -40.0, -19.0, -58.4, C1, WARM, 0.6)
    room(b, "the palm court", area, F1, F1 + 8.0, (-30.0, F1, -52.0))
    # the kitchen, with the cellar stair at the back of it
    area = rect(LX + 0.3, HI[1], HI[2], KZ - 0.3)
    x0, x1, z0, z1 = area
    interior(b, area, F1, C1, HOTEL_IN["kitchen"], holes={"z-": list(NORTH), "x+": [(-80.8, -75.0, F1 - 1.0, 25.2)],
                                                          "x-": [(-79.0, -73.0, F1 - 1.0, 25.0)], "z+": [(-42.4, -36.8, F1 - 1.0, 25.0)]})
    for piece in carve(area, [rect(CELL_HOLE[0] - 0.4, CELL_HOLE[1], z0, CELL_HOLE[3] + 0.4)]):
        tiled(b, piece, F1, "#d8e8e8", "tiles", 7.2)
    ironwork(b, "x", CELL_HOLE[3] + 0.2, CELL_HOLE[0] - 0.4, CELL_HOLE[1], F1)
    ironwork(b, "z", CELL_HOLE[0] - 0.2, z0, CELL_HOLE[3], F1)
    stamp(b, fx.counter(12.0, 3.6, body=TURQ, top="#e8e0d0", doors=WHITE), -25.0, z1 - 1.9, F1, 2)
    stamp(b, fx.stove(4.6, 3.6), -33.4, z1 - 1.9, F1, 2)
    stamp(b, fx.fridge(), x0 + 1.8, -88.6 + 6.2, F1, 1)
    stamp(b, fx.table(9.0, 3.6, top="#e8d8b8", legs=TIMBER), -29.0, -79.0, F1)
    for x, z, key, y, q in ((-31.0, -79.0, "cake_stand", F1 + 3.0, 0), (-28.0, -79.2, "mixing_bowl", F1 + 3.0, 0), (-25.6, -78.8, "teapot", F1 + 3.0, 0),
                            (-24.0, z1 - 1.8, "cookie_jar", F1 + 3.2, 2), (-28.6, z1 - 1.8, "toaster", F1 + 3.2, 2), (-18.4, -82.6, "milk_churn", F1, 0),
                            (-41.6, -72.4, "flour_sack", F1, 0), (-17.4, -72.6, "pedal_bin", F1, 0)):
        place(b, key, x, z, y, q)
    _strip(b, -40.0, -19.0, -77.4, C1, "#eaf8ff", 0.6)
    room(b, "the hotel kitchen", area, F1, F1 + 8.0, (-34.0, F1, -76.4))


def _cellar(b: ArenaArea) -> None:
    """The hotel's cellar: wine, washing, the boiler, and a door nobody
    mentions at the end of it."""
    x0, x1, z0, z1 = CELLAR
    interior(b, CELLAR, S0, CEIL, "#c8a088", holes={"x-": [(-78.0, -66.0, S0 - 1.0, CEIL)]}, floor="#a89a88", floor_decal="sea_cobble")
    # piers and arches
    for x in (-54.0, -42.0, -30.0):
        for z in (-76.0, -62.0):
            box(b, x - 1.0, x + 1.0, S0, CEIL, z - 1.0, z + 1.0, BRICK, decal="sea_brick")["dw"] = 1
            box(b, x - 1.5, x + 1.5, CEIL - 1.2, CEIL - 0.01, z - 1.5, z + 1.5, CREAM)
    flight(b, "x", CELL_STAIR[0], CELL_STAIR[1], CELL_STAIR[2], CELL_STAIR[3], S0, F1, PAVE, fill=S0, rise=1.3)
    # the racks of wine, one bottle to a hole
    for z in (-54.0, z1 - 1.3):
        for x in (-58.0, -46.0):
            stamp(b, [B(0.0, 0.0, 0.0, 9.0, 7.6, 2.0, TIMBER_D, dec="sea_rack"), B(0.0, 7.6, 0.0, 9.4, 0.4, 2.4, TIMBER)], x, z, S0, 0 if z > -52.0 else 2)
    # the boiler, with a face on it if you look
    bx, bz = -23.6, -55.0
    b.cyl([bx, S0 + 4.4, bz], [7.0, 8.8, 7.0], "#c8502a", material="metal")
    b.cyl([bx, S0 + 9.4, bz], [1.6, 3.0, 1.6], "#8a8a90", material="metal")
    box(b, bx - 4.2, bx - 3.0, S0 + 1.0, S0 + 3.4, bz - 1.4, bz + 1.4, "#3a2a24")
    b.box([bx - 4.26, S0 + 2.1, bz], [0.1, 1.2, 1.8], "#ff9a3a", material="neon", collide=False)
    for dz in (-1.3, 1.3):
        b.box([bx - 3.2, S0 + 6.0, bz + dz], [0.6, 0.9, 0.9], WHITE, collide=False)
    # the laundry: tubs and a mangle, sheets on the line (the script's)
    for x in (-37.6, -33.6):
        box(b, x - 1.7, x + 1.7, S0, S0 + 2.8, z1 - 3.6, z1 - 0.6, WHITE)
        box(b, x - 1.3, x + 1.3, S0 + 2.8, S0 + 2.84, z1 - 3.2, z1 - 1.0, "#9ae0f0", collide=False)
    for x, z, key, y, q in ((-62.4, -56.8, "wine_barrel", S0, 0), (-62.6, -60.0, "wine_barrel", S0, 0), (-62.4, -87.6, "wine_crate", S0, 0),
                            (-40.4, -54.0, "laundry_basket", S0, 0), (-29.6, -53.4, "washtub", S0, 0),
                            (-20.6, -76.6, "aquarium_diver", S0, 3),
                            (-56.0, -81.0, "suitcase", S0, 0), (-50.4, -80.6, "penny_slot", S0, 2), (-36.0, -80.4, "wine_crate", S0, 0), (-62.6, -82.8, "lantern", S0, 0)):
        place(b, key, x, z, y, q)
    _strip(b, -62.0, -24.0, -69.0, CEIL)
    _strip(b, -62.0, -30.0, -56.6, CEIL)
    room(b, "the hotel cellar", CELLAR, S0, S0 + 6.0, (-48.0, S0, -69.0))


def _upstairs(b: ArenaArea) -> None:
    """The first floor: the landing round the stair, the corridor, rooms 12,
    13 (which is the wrong way up) and 14 (which is taken), the games room,
    the back stair to the roof, the bridge to the cliff."""
    x0, x1, z0, z1 = BX + 0.3, HI[1], HI[2], HI[3]
    y, top = F2, C2
    wallc = "#d8c0e0"
    # the partitions: along the corridor, between the rooms, round the games room
    doors = [(-62.6, -57.2, F2, 38.0), (-46.4, -41.0, F2, 38.0), (-28.8, -23.4, F2, 38.0)]
    openings(b, "x", ROOMS_Z - 0.3, P, x0, x1, y, top, wallc, doors)
    for a, c, _, head in doors:
        trim(b, "x", ROOMS_Z - 0.3, P, a, c, y, head, WHITE, width=0.4)
    for x in (-51.7, -34.7):
        openings(b, "z", x, P, ROOMS_Z, z1, y, top, wallc, [])
    openings(b, "z", LX, P, z0, CORR[0], y, top, wallc, [(-89.6, -84.0, F2, 38.0)])
    openings(b, "x", CORR[0] + 0.3, P, LX - 0.3, x1, y, top, wallc, [(-24.0, -18.2, F2, 38.0)])
    hall = [rect(x0, LX - 0.3, z0, CORR[0]), rect(x0, x1, CORR[0], ROOMS_Z - P)]
    ew = [(a, c, lo - (1.0 if lo in (F1, F2) else 0.0), hi) for a, c, lo, hi in EAST]
    sw = [(a, c, lo - (1.0 if lo in (F1, F2) else 0.0), hi) for a, c, lo, hi in SOUTH]
    nw = [(a, c, lo - (1.0 if lo in (F1, F2) else 0.0), hi) for a, c, lo, hi in NORTH]
    interior(b, rect(x0, x1, z0, z1), y, top, wallc, holes={"x+": ew, "z+": sw, "z-": nw, "x-": [(-89.0, -82.6, F2 - 1.0, 38.0)]})
    for piece in carve(hall[0], [rect(WELL_G[0] - 0.7, WELL_G[1] + 0.7, WELL_G[2], WELL_G[3] + 0.7)]) + [hall[1]]:
        if piece[1] - piece[0] > 0.5 and piece[3] - piece[2] > 0.5:
            tiled(b, piece, y, "#c8405a", "sea_carpet", 8.0)
    for x in (WELL_G[0] - 0.35, WELL_G[1] + 0.35):
        ironwork(b, "z", x, WELL_G[2] + 0.4, WELL_G[3] + 0.6, y, GILT)
    ironwork(b, "x", WELL_G[3] + 0.35, WELL_G[0] - 0.1, WELL_G[1] + 0.1, y, GILT)
    # ---- room 12: a family of five; sand in everything
    r12 = rect(x0, -52.0, ROOMS_Z, z1)
    tiled(b, r12, y, "#7ab8d8", "sea_waves", 7.0)
    stamp(b, fx.bed(TURQ, 6.0, 9.0), x0 + 3.6, ROOMS_Z + 5.0, y)
    stamp(b, fx.wardrobe(WHITE, 5.4, 8.6, 2.4), -53.4, ROOMS_Z + 5.4, y, 3)
    for x, z, key, q in ((-55.0, -48.8, "bucket", 0), (-64.0, -48.6, "rubber_ring", 0), (-61.2, -50.0, "snorkel", 0), (-60.6, -56.6, "beach_ball", 0),
                         (-54.8, -51.2, "teddy_bear", 3)):
        place(b, key, x, z, y, q)
    stamp(b, [B(0.0, 0.0, 0.0, 3.0, 0.5, 2.4, SAND), B(0.2, 0.5, 0.1, 1.6, 0.4, 1.2, SAND_B)], -57.4, -53.6, y)
    room(b, "Room 12", r12, y, y + 8.0, (-58.0, y, -52.0))
    # ---- room 13: whoever put it together had the plans upside down
    r13 = rect(-51.4, -35.0, ROOMS_Z, z1)
    covering(b, r13, y, "#fdf4dc", "sea_rose")
    up = top - 0.0
    box(b, -51.35, -35.05, top - 0.1, top - 0.04, ROOMS_Z + 0.05, z1 - 0.05, "#3a9a7a", collide=False, decal="sea_carpet")["dw"] = 1
    # (the bed, the bedside table, the slippers, the rug: all on the ceiling)
    box(b, -49.6, -43.6, up - 1.5, up - 0.1, ROOMS_Z + 0.8, ROOMS_Z + 9.4, TIMBER)
    box(b, -49.4, -43.8, up - 2.4, up - 1.5, ROOMS_Z + 1.4, ROOMS_Z + 9.2, WHITE)
    box(b, -49.3, -43.9, up - 2.8, up - 2.4, ROOMS_Z + 4.4, ROOMS_Z + 9.1, "#c84a8a", decal="xm_quilt")
    for x in (-48.0, -45.2):
        box(b, x - 1.1, x + 1.1, up - 3.0, up - 2.4, ROOMS_Z + 1.8, ROOMS_Z + 3.4, WHITE)
    box(b, -49.8, -43.4, up - 4.4, up - 0.1, ROOMS_Z + 0.2, ROOMS_Z + 0.8, TIMBER)
    box(b, -41.6, -39.4, up - 2.4, up - 0.1, ROOMS_Z + 1.0, ROOMS_Z + 3.0, TIMBER)
    b.cyl([-40.5, up - 3.1, ROOMS_Z + 2.0], [0.3, 1.4, 0.3], GILT, collide=False)
    b.cone([-40.5, up - 4.1, ROOMS_Z + 2.0], [1.8, 1.2, 1.8], "#ffe8a8", r=[math.pi, 0.0, 0.0], collide=False)
    for x in (-38.4, -37.6):
        box(b, x - 0.3, x + 0.3, up - 0.4, up - 0.1, -52.0, -50.8, "#e85a7a", collide=False)
    # and the chandelier, standing on the floor in the middle of it
    b.cyl([-43.4, y + 1.4, -53.0], [0.24, 2.8, 0.24], GILT, material="metal")
    b.cyl([-43.4, y + 2.9, -53.0], [4.4, 0.24, 4.4], GILT, material="metal")
    for k in range(6):
        a = k * math.tau / 6.0
        b.box([-43.4 + math.cos(a) * 1.9, y + 3.5, -53.0 + math.sin(a) * 1.9], [0.24, 0.9, 0.24], "#fff0b0", material="neon", collide=False)
    on_wall(b, "x-", -35.0 - PAINT, -53.0, y + 5.4, 6.0, 4.0, 0.3, WHITE, dec="sea_upside")
    place(b, "lantern", -37.6, -57.2, y)
    place(b, "hatbox", -48.8, -49.2, y)
    room(b, "Room 13", r13, y, y + 5.0, (-41.0, y, -50.6))
    # ---- room 14: DO NOT DISTURB (they have built a nest in it)
    r14 = rect(-34.4, x1, ROOMS_Z, z1)
    tiled(b, r14, y, "#e8d8a8", "sea_ripple", 7.0)
    stamp(b, fx.bed("#8ab8e8", 7.0, 9.0), x1 - 5.0, ROOMS_Z + 5.0, y)
    _nest(b, x1 - 5.0, ROOMS_Z + 6.0, y + 2.6, 2.6)
    stamp(b, fx.dresser(WHITE), -31.0, z1 - 1.6, y, 2)
    for x, z, key, yy, q in ((-31.8, z1 - 1.6, "sun_hat", y + 3.6, 2), (-29.6, z1 - 1.6, "shell_box", y + 3.6, 2), (-32.6, -57.6, "suitcase", y, 1),
                             (-26.4, -49.0, "chip_cone", y, 0), (-24.6, -50.4, "flip_flops", y, 0), (-28.4, -52.8, "china_gull", y, 1)):
        place(b, key, x, z, yy, q)
    room(b, "Room 14", r14, y, y + 8.0, (-26.0, y, -54.0))
    # ---- the games room: a jigsaw with one piece missing, a table for the tennis
    g = rect(LX + 0.3, x1, z0, CORR[0])
    tiled(b, rect(g[0], g[1], -83.4, g[3]), y, "#5aa86a", "sea_carpet", 8.0)
    tiled(b, rect(g[0], g[1], g[2], -83.4), y, "#a87848", "planks", 8.0)
    stamp(b, [B(0.0, 2.6, 0.0, 9.0, 0.4, 5.0, "#2f7a4a", dec="sea_pingpong", wrap=True), B(0.0, 3.0, 0.0, 0.1, 0.7, 5.4, WHITE)]
          + [B(sx * 3.8, 0.0, sz * 2.0, 0.4, 2.6, 0.4, TIMBER_D) for sx in (-1.0, 1.0) for sz in (-1.0, 1.0)], -30.6, -76.0, y)
    stamp(b, fx.bookcase(7.0, 8.6, 2.0, TIMBER, 5), -40.0, CORR[0] - 1.1, y, 2)
    for x, z, key, yy, q in ((-41.6, -78.0, "board_games", y, 1), (-18.2, -69.6, "jukebox", y, 3), (-18.4, -80.6, "egg_chair", y, 3), (-41.6, -81.4, "radio", y, 1),
                             (-32.0, -76.0, "pool_balls", y + 3.0, 0)):
        place(b, key, x, z, yy, q)
    room(b, "the games room", rect(g[0], g[1], -83.4, g[3]), y, y + 8.0, (-24.0, y, -77.0))
    # the back stair, up onto the roof
    flight(b, "x", -42.0, WELL_R[1], WELL_R[2], WELL_R[3], y, ROOF, PAVE, fill=y, rise=1.3)
    ironwork(b, "x", WELL_R[3] + 0.2, WELL_R[0] - 0.2, WELL_R[1], ROOF)
    ironwork(b, "z", WELL_R[0] - 0.2, WELL_R[2] - 0.6, WELL_R[3], ROOF)
    _strip(b, -66.0, -18.0, -63.4, top, WARM, 0.6)
    _strip_z(b, -30.0, -81.0, -70.0, top, WARM, 0.6)
    _strip(b, -65.0, -54.0, -53.6, top, WARM, 0.6)
    _strip(b, -32.0, -18.0, -53.6, top, WARM, 0.6)
    place(b, "floor_lamp", -50.0, -65.4, y)
    place(b, "vase", -66.4, -61.4, y)
    place(b, "armchair", -65.8, -72.6, y, 1)
    place(b, "side_table", -46.2, -76.0, y)
    place(b, "bath_chair", -46.6, -88.0, y, 2)
    room(b, "the first-floor landing", rect(x0, LX - 0.3, z0, CORR[1]), y, y + 8.0, (-56.0, y, -63.4))
    # the footbridge over the alley to the cliff
    n = 5
    for k in range(n):
        za, zb = HOTEL[2] - k * 11.2 / n, HOTEL[2] - (k + 1) * 11.2 / n
        t = F2 + (TOP - F2) * (k + 1) / n
        box(b, -60.0, -52.0, t - 1.2, t, zb, za, PLANK, decal="planks")["dw"] = 1
        for x in (-59.8, -52.2):
            box(b, x - 0.2, x + 0.2, t, t + 3.4, zb, za, WHITE, decal="sea_lattice")
            box(b, x - 0.35, x + 0.35, t + 3.4, t + 3.8, zb, za, TURQ)
    for x in (-59.6, -52.4):
        box(b, x - 0.5, x + 0.5, TOWN, 30.6, -98.6, -97.6, WHITE)


def _nest(b: ArenaArea, x: float, z: float, y: float, r: float) -> None:
    """A gull's nest: sticks, seaweed, half a deckchair."""
    n = 10
    for k in range(n):
        a = k * math.tau / n
        for h in range(2):
            b.box([x + math.cos(a + h * 0.3) * r, y + 0.3 + h * 0.5, z + math.sin(a + h * 0.3) * r], [r * 0.8, 0.44, 0.44],
                  (TIMBER, "#a88a5a", WEED, "#8a6a3a")[(k + h) % 4], r=[0.0, -a - h * 0.3 + math.pi / 2.0 + 0.25, 0.06 * (k % 3 - 1)], collide=False)
    b.cyl([x, y + 0.16, z], [r * 2.0, 0.3, r * 2.0], "#b89a68", collide=False)


def _roof(b: ArenaArea) -> None:
    """The sun terrace on the hotel's roof."""
    y = ROOF
    for piece in carve(rect(HOTEL[0] + 13.0, HOTEL[1] - 13.0, HI[2] + 8.0, HI[3] - 13.0), []):
        tiled(b, piece, y, "#e8d8c0", "tiles", 12.0)
    for x, z in ((-92.0, -78.0), (-50.0, -74.0)):
        box(b, x - 2.0, x + 2.0, y, y + 7.0, z - 1.6, z + 1.6, BRICK, decal="sea_brick")["dw"] = 1
        for s in (-1.0, 0.0, 1.0):
            b.cyl([x + s * 1.2, y + 7.8, z], [0.9, 1.6, 0.9], CORAL)
    # a paddling pool nobody asked permission for
    box(b, -78.0, -66.0, y, y + 0.3, -72.0, -62.0, SKYB)
    for a, c, za, zb in ((-78.6, -77.4, -72.6, -61.4), (-66.6, -65.4, -72.6, -61.4), (-77.4, -66.6, -72.6, -71.4), (-77.4, -66.6, -62.6, -61.4)):
        box(b, a, c, y, y + 1.5, za, zb, PINK)
    box(b, -77.4, -66.6, y + 0.9, y + 1.0, -71.4, -62.6, "#6ae0ec", material="glass", alpha=0.6, collide=False)
    for x, z, key, q in ((-84.0, -66.0, "deckchair", 0), (-84.0, -60.6, "deckchair_blue", 0), (-88.6, -63.4, "parasol", 0), (-60.0, -66.0, "deckchair_blue", 0),
                         (-59.6, -60.0, "parasol_turq", 0), (-72.0, -66.0, "flamingo", 1), (-62.0, -73.0, "cassette_radio", 0), (-44.0, -64.0, "deckchair", 0),
                         (-28.0, -78.0, "deckchair", 0),
                         (-70.0, -84.0, "laundry_basket", 0), (-22.0, -70.0, "palm_pot", 0)):
        place(b, key, x, z, y, q)
    for x in (-98.0, -80.0):                              # the washing (the script hangs it out)
        box(b, x - 0.2, x + 0.2, y, y + 8.0, -86.2, -85.8, WHITE)
    room(b, "the hotel's roof", HOTEL, y, y + 9.0, (-55.0, y, -68.0))


# ================================================================ the Cut, and the shops
def _cut(b: ArenaArea, rng: random.Random) -> None:
    """The 99 steps (there are sixteen; somebody was paid by the step), the
    cliff railway beside them, flower banks between."""
    x0, x1, z0, z1 = STEPS99
    flight(b, "z", z1, z1 - 22.0, x0, x1, TOWN, 25.0, PAVE, fill=TOWN, rise=1.3)
    slab(b, rect(x0, x1, z1 - 26.0, z1 - 22.0), 25.0, 10.0, PAVE_R)
    flight(b, "z", z1 - 26.0, z0, x0, x1, 25.0, TOP, PAVE, fill=TOWN, rise=1.3)
    for x in (x0 - 0.4, x1 + 0.4):
        for k in range(12):
            za, zb = z1 - k * 4.0, z1 - (k + 1) * 4.0
            line = min(25.0, TOWN + (k + 1) * 4.0 * 10.0 / 22.0) if k < 6 else 25.0 + max(0.0, ((k + 1) * 4.0 - 26.0) * 10.0 / 22.0)
            box(b, x - 0.4, x + 0.4, TOWN, line + 2.6, zb, za, WHITE)
            box(b, x - 0.6, x + 0.6, line + 2.6, line + 2.9, zb, za, TURQ)
    for x in (x0 - 0.4, x1 + 0.4):
        box(b, x - 0.8, x + 0.8, TOWN, TOWN + 4.6, z1, z1 + 1.6, WHITE)
        b.sphere([x, TOWN + 5.4, z1 + 0.8], [1.7, 1.7, 1.7], GOLD, material="metal", collide=False)
    post = [B(0.0, 0.0, 0.0, 0.5, 6.0, 0.5, TIMBER), B(0.0, 4.2, 0.3, 5.6, 2.4, 0.3, WHITE, dec=sign_decal("99 STEPS (WE STOPPED AT 16)", WHITE, RED, 2.3))]
    stamp(b, post, x0 - 3.2, z1 + 1.4, TOWN)
    # the banks: between the hotel and the steps, and between the steps and the track
    for a, c in ((-13.9, x0 - 0.8), (x1 + 0.8, CLIFFRAIL[0])):
        for k in range(8):
            za, zb = z1 - k * 5.0, z1 - (k + 1) * 5.0
            t = TOWN + (k + 1) * 2.06
            if zb < CLIFF_Z:
                break
            if c - a > 4.0 and -82.0 < zb < -72.0:         # (the kitchen's back door comes out here)
                continue
            box(b, a, c, TOWN, t, zb, za, "#8a6a44")
            blooms(b, a, c, t, t + 0.9, zb, za)
    # the track: a bed in steps, rails up the slope of it, walls either side
    x0, x1, z0, z1 = CLIFFRAIL
    for k in range(10):
        za, zb = z1 - k * 4.8, z1 - (k + 1) * 4.8
        t = TOWN + 2.0 * k + 0.2
        box(b, x0, x1, TOWN, t, zb, za, "#a09080", decal="sea_cobble")["dw"] = 1
        for x in (x0 + 0.4, x1 - 0.4):
            box(b, x - 0.4, x + 0.4, t, t + 4.4, zb, za, BRICK, decal="sea_brick")["dw"] = 1
        for x in (12.2, 23.8):
            box(b, x - 3.0, x + 3.0, t, t + 0.36, zb + 1.8, zb + 3.0, TIMBER_D, collide=False)
    slope = math.atan2(20.0, 48.0)
    for x in (10.2, 14.2, 21.8, 25.8):
        b.box([x, 26.1, (z0 + z1) / 2.0], [0.4, 0.5, 52.0], STEEL, r=[slope, 0.0, 0.0], collide=False, material="metal")
    for x in (12.2, 23.8):
        b.box([x, 25.8, (z0 + z1) / 2.0], [0.2, 0.2, 52.0], "#3a3a40", r=[slope, 0.0, 0.0], collide=False)
    # the bottom station, the top one: a platform, posts, a roof with a fretted edge, a sign
    for y, za, zb, name in ((TOWN, -63.6, -50.0, "CLIFF RAILWAY"), (TOP, -126.0, -112.4, "TOP STATION")):
        box(b, x0, x1, y, y + 0.6, za, zb, PAVE_R)
        tiled(b, rect(x0, x1, za, zb), y + 0.6, CREAM, "sea_tile", 7.0)
        for x in (x0 + 0.5, 18.0, x1 - 0.5):
            for z in (za + 0.5, zb - 0.5):
                box(b, x - 0.4, x + 0.4, y + 0.6, y + 11.0, z - 0.4, z + 0.4, WHITE)
                b.box([x, y + 10.4, z], [1.8, 0.5, 1.8], TURQ, collide=False)
        box(b, x0 - 1.4, x1 + 1.4, y + 11.0, y + 11.8, za - 1.4, zb + 1.4, WHITE)
        for k in range(3):
            box(b, x0 - 0.6 + k * 2.6, x1 + 0.6 - k * 2.6, y + 11.8 + k * 1.1, y + 12.9 + k * 1.1, za - 0.6 + k * 1.8, zb + 0.6 - k * 1.8,
                (RED, WHITE, RED)[k])
        front = zb + 1.4 if y == TOWN else za - 1.4
        on_wall(b, "z+" if y == TOWN else "z-", front, 18.0, y + 10.0, 16.0, 2.2, 0.24, RED, dec=sign_decal(name, RED, WHITE, 7.0))
        # the ticket box, and gates at the track's end
        tz = (za + zb) / 2.0
        box(b, 16.2, 19.8, y + 0.6, y + 4.0, tz - 1.6, tz + 1.6, TURQ)
        box(b, 16.0, 20.0, y + 4.0, y + 4.3, tz - 1.8, tz + 1.8, WHITE)
        box(b, 16.4, 19.6, y + 4.3, y + 8.2, tz - 1.4, tz + 1.4, GLASS, material="glass", alpha=0.4)
        box(b, 15.8, 20.2, y + 8.2, y + 8.8, tz - 2.0, tz + 2.0, RED)
    for x in (18.0,):
        box(b, x - 1.0, x + 1.0, TOWN + 0.2, TOWN + 6.0, -64.6, -63.6, BRICK)
    for x, z, key, y, q in ((9.6, -53.0, "suitcase", TOWN + 0.6, 0), (25.8, -52.6, "deckchair", TOWN + 0.6, 0), (9.4, -60.4, "postcard_rack", TOWN + 0.6, 0), (26.4, -118.0, "payscope", TOP + 0.6, 1),
                            (25.6, -123.4, "luggage_cart", TOP + 0.6, 0)):
        place(b, key, x, z, y, q)
    room(b, "the 99 steps", rect(STEPS99[0], STEPS99[1], STEPS99[2], STEPS99[3]), TOWN, TOP + 4.0, (-2.0, 25.0, -88.0))


def _cliff_face(b: ArenaArea, rng: random.Random) -> None:
    """The white cliff behind the town, with its ledges."""
    crag(b, rng, "z+", CLIFF_Z, -111.6, -14.6, TOWN, 34.0, keep=[(-61.0, -51.0, 27.0, 36.0)], every=9.0, depth=(0.4, 2.0))
    crag(b, rng, "z+", CLIFF_Z, 30.4, 105.4, TOWN, 34.0, every=9.0, depth=(0.4, 2.0))
    for x, y, w in ((-104.0, 24.0, 7.0), (-86.0, 29.0, 6.0), (-40.0, 27.0, 8.0), (-24.0, 22.4, 6.0), (38.0, 28.0, 7.0), (58.0, 25.0, 8.0), (82.0, 30.0, 7.0),
                    (97.0, 24.0, 6.0)):
        box(b, x - w / 2.0, x + w / 2.0, y, y + 0.8, CLIFF_Z, CLIFF_Z + 2.9, CHALK_B)
        box(b, x - w / 2.0 - 0.1, x + w / 2.0 + 0.1, y + 0.8, y + 1.2, CLIFF_Z, CLIFF_Z + 3.1, TURF, material="grass")
        blooms(b, x - w * 0.36, x + w * 0.3, y + 1.2, y + 2.1, CLIFF_Z, CLIFF_Z + 1.9)
    # the golf course's end walls, over the square
    for z0, z1, y0, y1 in ((-86.0, -62.4, TOWN, 19.2), (-103.6, -86.0, TOWN, 24.2)):
        on_wall(b, "x-", GOLF_X, (z0 + z1) / 2.0, (y0 + y1) / 2.0, z1 - z0, y1 - y0, 0.3, BRICK, dec="sea_brick")
    on_wall(b, "x-", GOLF_X - 0.3, -74.0, 17.4, 12.0, 2.6, 0.24, WHITE, dec=sign_decal("CRAZY GOLF", WHITE, "#2f9a4a", 4.6))
    ironwork(b, "x", CLIFF_Z + 0.3, HEAD_X + 0.4, GOLF_X, TOP, gaps=[(-60.4, -51.6), (CUT[0], CUT[1])])
    ironwork(b, "z", CUT[0] - 0.3, CUT[2] + 0.2, CLIFF_Z + 0.2, TOP)
    ironwork(b, "z", CUT[1] + 0.3, CUT[2] + 0.2, CLIFF_Z + 0.2, TOP)
    ironwork(b, "x", CUT[2] - 0.3, 4.8, CLIFFRAIL[0] + 0.6, TOP)


def _gable(b: ArenaArea, area: Rect, y: float, colours: Sequence[str], along: str = "z", tiers_n: int = 5, rise: float = 1.3,
           over: float = 1.2) -> float:
    """A pitched roof in steps on a flat top at ``y``; returns the ridge."""
    x0, x1, z0, z1 = area
    x0, x1, z0, z1 = x0 - over, x1 + over, z0 - over, z1 + over
    for k in range(tiers_n):
        cut = (k + 0.0) / (tiers_n + 0.4)
        if along == "z":
            w = (x1 - x0) / 2.0 * cut
            box(b, x0 + w, x1 - w, y + k * rise, y + (k + 1) * rise, z0, z1, colours[k % len(colours)])
        else:
            w = (z1 - z0) / 2.0 * cut
            box(b, x0, x1, y + k * rise, y + (k + 1) * rise, z0 + w, z1 - w, colours[k % len(colours)])
    return y + tiers_n * rise


def _chip_shop(b: ArenaArea) -> None:
    """Batterby's: the range, the counter, the back room; a very large bag
    of chips on the roof."""
    x0, x1, z0, z1 = CHIPPY
    f, c = 15.6, 27.0
    first = len(b.parts)
    ix0, ix1, iz0, iz1 = x0 + T, x1 - T, z0 + T, z1 - T
    front = [(47.0, 55.0, f, 24.6), (38.4, 45.4, 18.4, 24.8), (56.6, 63.6, 18.4, 24.8)]
    side = [(-81.0, -75.4, f, 24.4), (-66.0, -58.0, 18.6, 24.4)]
    back = [(39.6, 45.2, f, 24.4), (52.0, 60.0, 19.0, 24.0)]
    slab(b, rect(ix0, ix1, iz0, iz1), f, f - TOWN, TIMBER)
    openings(b, "x", z1 - T / 2.0, T, ix0, ix1, TOWN, c, "#f4fbf8", front)
    openings(b, "x", z0 + T / 2.0, T, ix0, ix1, TOWN, c, "#f4fbf8", back)
    openings(b, "z", x1 - T / 2.0, T, z0, z1, TOWN, c, "#f4fbf8", side)
    openings(b, "z", x0 + T / 2.0, T, z0, z1, TOWN, c, "#f4fbf8", [(-66.0, -58.0, 18.6, 24.4)])
    _windows(b, "x", z1 - T / 2.0, front, 1, (f,), TURQ)
    _windows(b, "x", z0 + T / 2.0, back, -1, (f,), TURQ)
    _windows(b, "z", x1 - T / 2.0, side, 1, (f,), TURQ)
    _windows(b, "z", x0 + T / 2.0, [(-66.0, -58.0, 18.6, 24.4)], -1, (f,), TURQ)
    for a, d, zz in ((47.0, 55.0, z1 - T), (39.6, 45.2, z0)):
        box(b, a, d, TOWN, f, zz, zz + T, WHITE)
    box(b, x1 - T, x1, TOWN, f, -81.0, -75.4, WHITE)
    slab(b, rect(ix0, ix1, iz0, iz1), c, 0.6, "#fff4e0")
    # (tiles outside, up to the sills; the name; the blind)
    for a, d in ((x0, 46.0), (56.0, x1)):
        on_wall(b, "z+", z1, (a + d) / 2.0, 16.6, d - a, 3.2, 0.2, TURQ, dec="sea_brick")
    box(b, x0 - 0.4, x1 + 0.4, 25.4, 28.2, z1, z1 + 0.7, NAVY)
    for x, words in ((44.4, "BATTER"), (57.6, "BY'S")):
        on_wall(b, "z+", z1 + 0.7, x, 26.8, 13.0, 2.5, 0.2, NAVY, dec=sign_decal(words, NAVY, YELLOW, 5.2))
    _awning(b, 37.6, 64.4, z1 + 0.7, 25.3, "sea_blue", 4.2)
    top = _gable(b, CHIPPY, c, [NAVY, "#2c4c90"], along="x", tiers_n=5, rise=1.4)
    # the bag of chips on the ridge
    cx, cz = 51.0, -71.0
    for k in range(5):
        r = 5.0 + k * 1.5
        b.cyl([cx, top + 0.9 + k * 1.8, cz], [r, 1.8, r], WHITE, decal="sea_red")["dw"] = 1
    for k in range(17):
        a, d = k * 2.4, 0.9 + (k % 5) * 0.75
        h = 4.6 + (k * 7) % 5 * 0.9
        b.box([cx + math.cos(a) * d, top + 8.6 + h / 2.0, cz + math.sin(a) * d], [1.2, h, 1.2], ("#ffcc48", "#ffd868", "#f4b838")[k % 3],
              r=[0.16 * math.sin(a), a, 0.16 * math.cos(a)], collide=False)
    # inside: the shop
    interior(b, rect(ix0, ix1, iz0, iz1), f, c - 0.6, "#e8f8f4",
             holes={"z+": [(a, d, lo - (1.0 if lo == f else 0.0), hi) for a, d, lo, hi in front], "z-": [(a, d, lo - (1.0 if lo == f else 0.0), hi) for a, d, lo, hi in back],
                    "x+": [(a, d, lo - (1.0 if lo == f else 0.0), hi) for a, d, lo, hi in side], "x-": [(-66.0, -58.0, 18.6, 24.4)]})
    tiled(b, rect(ix0, ix1, iz0, iz1), f, SKYB, "sea_check", 7.4)
    openings(b, "x", -71.0, P, ix0, ix1, f, c - 0.6, "#e8f8f4", [(38.6, 44.6, f, 24.4)])
    trim(b, "x", -71.0, P, 38.6, 44.6, f, 24.4, TURQ, width=0.4)
    dress(b, first, ("#f4fbf8",), "sea_boards")
    dress(b, first, ("#e8f8f4",), "sea_brick")
    on_wall(b, "x+", x1, -70.0, 20.6, 4.4, 5.8, 0.16, WHITE, dec="sea_poster1")
    on_wall(b, "x+", x1, -87.0, 21.0, 4.6, 3.0, 0.16, NAVY, dec=sign_decal("WET PAINT (SINCE MAY)", NAVY, YELLOW, 1.6))
    stamp(b, [B(0.0, 0.0, 0.0, 17.0, 3.2, 3.0, STEEL, m="metal"), B(0.0, 3.2, 0.0, 17.4, 0.3, 3.6, "#e8eef0"), B(0.0, 0.6, 1.53, 16.4, 2.0, 0.1, TURQ, dec="sea_brick"),
              B(0.0, 3.5, 1.2, 17.0, 1.7, 0.14, GLASS, m="glass", a=0.35)], 55.6, -61.4, f)
    # the range behind it: three pans of fat, the hood
    stamp(b, [B(0.0, 0.0, 0.0, 17.0, 3.4, 3.4, STEEL, m="metal"), B(0.0, 3.4, -1.4, 17.0, 5.0, 0.6, TURQ, dec="sea_brick"), B(0.0, 8.0, 0.2, 17.6, 2.0, 3.6, STEEL, m="metal")]
          + [B(-5.4 + k * 5.4, 3.4, 0.2, 4.2, 0.1, 2.2, "#f4b838", ghost=True) for k in range(3)], 55.6, -68.8, f)
    on_wall(b, "x-", ix1 - PAINT, -65.4, f + 7.0, 8.0, 6.0, 0.2, "#2a2a34", dec="sea_menu")
    _chip_stand(b, 51.0, -61.4, f, "z+")
    _strip(b, 40.0, 63.0, -57.0, c - 0.6, "#fff8e0")
    # the back room: booths, sauce, a mural of the one that got away
    for x in (50.0, 57.0):
        stamp(b, fx.table(4.4, 4.0, top="#f0e8d8", legs=TURQ_DARK), x, -84.6, f)
    for x in (46.6, 53.5, 60.4):
        box(b, x - 0.8, x + 0.8, f, f + 1.6, -88.6, -82.4, RED)
        box(b, x - 0.25, x + 0.25, f + 1.6, f + 4.4, -88.6, -82.4, RED)
    stamp(b, fx.fridge("#d8f0f0"), ix0 + 2.0, -86.8, f, 1)
    stamp(b, [B(0.0, 0.0, 0.0, 5.4, 2.4, 3.0, TIMBER), B(0.3, 2.4, 0.0, 3.6, 1.0, 2.2, "#c8a060"), B(-0.4, 3.4, 0.1, 2.0, 0.7, 1.4, "#b89050")], 60.4, -73.4, f)
    _strip(b, 40.0, 62.0, -78.0, c - 0.6, "#fff8e0")
    for x, z, key, y, q in ((49.4, -61.0, "chip_cone", f + 3.5, 0), (61.0, -61.2, "chip_cone", f + 3.5, 0), (58.0, -61.0, "whelks", f + 3.5, 0),
                            (53.4, -61.0, "cash_register", f + 3.5, 0), (39.4, -55.0, "bin", f, 0), (62.4, -55.4, "whelk_stall", f, 3), (39.6, -68.6, "menu_easel", f, 0),
                            (50.0, -84.6, "napkin_holder", f + 3.0, 0), (57.0, -84.6, "chip_cone", f + 3.0, 0), (41.6, -76.0, "flour_sack", f, 0),
                            (62.6, -80.0, "fish_tray", f, 0)):
        place(b, key, x, z, y, q)
    room(b, "Batterby's chip shop", rect(ix0, ix1, -70.7, iz1), f, f + 8.0, (50.0, f, -56.0))
    room(b, "the back of the chip shop", rect(ix0, ix1, iz0, -71.3), f, f + 8.0, (46.0, f, -79.0))


def _rock_shop(b: ArenaArea) -> None:
    """The rock shop: sticks of it hold the roof up, and one is being made."""
    x0, x1, z0, z1 = ROCKSHOP
    f, c = 15.6, 27.0
    first = len(b.parts)
    ix0, ix1, iz0, iz1 = x0 + T, x1 - T, z0 + T, z1 - T
    front = [(82.0, 90.0, f, 24.8), (76.0, 80.6, 18.2, 24.6), (91.4, 96.0, 18.2, 24.6)]
    west = [(-76.6, -71.0, f, 24.4), (-66.0, -60.0, 18.6, 24.4)]
    slab(b, rect(ix0, ix1, iz0, iz1), f, f - TOWN, TIMBER)
    openings(b, "x", z1 - T / 2.0, T, ix0, ix1, TOWN, c, PINK, front)
    openings(b, "x", z0 + T / 2.0, T, ix0, ix1, TOWN, c, PINK, [(82.0, 90.0, 20.0, 24.4)])
    openings(b, "z", x0 + T / 2.0, T, z0, z1, TOWN, c, PINK, west)
    openings(b, "z", x1 - T / 2.0, T, z0, z1, TOWN, c, PINK, [(-68.0, -60.0, 18.6, 24.4)])
    _windows(b, "x", z1 - T / 2.0, front, 1, (f,), WHITE)
    _windows(b, "x", z0 + T / 2.0, [(82.0, 90.0, 20.0, 24.4)], -1, (f,), WHITE)
    _windows(b, "z", x0 + T / 2.0, west, -1, (f,), WHITE)
    _windows(b, "z", x1 - T / 2.0, [(-68.0, -60.0, 18.6, 24.4)], 1, (f,), WHITE)
    box(b, 82.0, 90.0, TOWN, f, z1 - T, z1, WHITE)
    box(b, x0, x0 + T, TOWN, f, -76.6, -71.0, WHITE)
    slab(b, rect(ix0, ix1, iz0, iz1), c, 0.6, "#fff0f4")
    for x in (x0 + 0.4, 81.2, 90.8, x1 - 0.4):
        b.cyl([x, (TOWN + 27.6) / 2.0, z1 + 1.5], [1.9, 27.6 - TOWN, 1.9], WHITE, decal="sea_rock")["dw"] = 1
    box(b, x0 - 1.0, x1 + 1.0, 27.0, 27.8, z1, z1 + 3.0, WHITE)
    box(b, x0 + 1.0, x1 - 1.0, 27.8, 31.4, z1 - 0.6, z1 + 0.4, RED)
    letters(b, 86.0, 29.6, z1 + 0.4, "ROCK SHOP", 2.8, RED, WHITE, "z+")
    _gable(b, rect(x0, x1, z0, z1 - 1.0), c, [CORAL, "#ff927a"], along="x", tiers_n=4, rise=1.3, over=0.8)
    interior(b, rect(ix0, ix1, iz0, iz1), f, c - 0.6, "#fff0d0",
             holes={"z+": [(a, d, lo - (1.0 if lo == f else 0.0), hi) for a, d, lo, hi in front], "z-": [(82.0, 90.0, 20.0, 24.4)],
                    "x-": [(a, d, lo - (1.0 if lo == f else 0.0), hi) for a, d, lo, hi in west], "x+": [(-68.0, -60.0, 18.6, 24.4)]})
    tiled(b, rect(ix0, ix1, iz0, iz1), f, "#ff9ab8", "sea_check", 7.0)
    dress(b, first, (PINK,), "sea_boards")
    dress(b, first, ("#fff0d0",), "sea_rosette")
    on_wall(b, "x-", x0, -81.0, 21.0, 4.4, 5.8, 0.16, WHITE, dec="sea_poster2")
    for z in (-79.0, -58.0):
        on_wall(b, "x+", x1, z, 21.0, 5.0, 6.0, 0.16, WHITE, dec="sea_rock")
    # the table where the letters go in, a stick as long as the room on it
    stamp(b, fx.table(15.0, 4.0, top=STEEL, legs=IRON), 86.0, -72.0, f)
    b.cyl([86.0, f + 3.75, -72.0], [1.5, 14.0, 1.5], WHITE, r=[0.0, 0.0, math.pi / 2.0], decal="sea_rock", collide=False)["dw"] = 1
    box(b, 79.0, 93.0, f + 3.0, f + 4.5, -72.7, -71.3, PINK, alpha=0.0)
    stamp(b, fx.counter(9.0, 3.2, body=TURQ, top=WHITE, doors=CREAM), 90.0, -60.0, f, 0)
    tops = fx.shelf_tops(3, 3.0)
    for z in (-79.4,):
        stamp(b, fx.shelf_unit(18.0, 3, d=2.2, colour=WHITE, gap=3.0, metal=False), 86.0, iz0 + 1.3, f)
        for n in range(12):
            x = 78.6 + (n % 6) * 2.9
            k = n // 6 + (n % 2)
            if n % 3 == 0:
                place(b, "rock_jar", x, iz0 + 1.3, f + tops[min(2, k)])
            else:
                b.cyl([x, f + tops[min(2, k)] + 0.8, iz0 + 1.3], [1.0, 1.6, 1.0], (PINK, MINT, "#c8ecf8")[n % 3], collide=False)
    for x, z, key, y, q in ((88.0, -60.0, "rock_jar", f + 3.2, 0), (91.8, -59.8, "rock_jar", f + 3.2, 0), (90.0, -60.2, "cash_register", f + 3.2, 0),
                            (77.4, -57.4, "ice_cream", f, 0), (95.0, -76.0, "candy_floss", f, 0), (78.0, -67.8, "bin", f, 0)):
        place(b, key, x, z, y, q)
    _strip(b, 78.0, 94.0, -65.6, c - 0.6, "#fff8e0")
    room(b, "the rock shop", rect(ix0, ix1, iz0, iz1), f, f + 8.0, (83.0, f, -65.6))


def _square(b: ArenaArea, rng: random.Random) -> None:
    """The bits of the town between: the alley behind everything, the yard,
    the paving in front of the shops."""
    y = TOWN
    for piece, colour, dec, size in ((rect(-13.6, 105.6, -49.4, KERB_Z), CREAM, "sea_tile", 9.0), (rect(-111.6, -14.0, CLIFF_Z, HOTEL[2]), "#b8a890", "sea_cobble", 11.0),
                                     (rect(29.6, 105.6, CLIFF_Z, CHIPPY[2]), "#b8a890", "sea_cobble", 11.0), (rect(66.2, 73.8, CHIPPY[2], -49.4), "#b8a890", "sea_cobble", 9.0),
                                     (rect(98.2, 105.6, CHIPPY[2], -49.4), "#c8b8a0", "sea_cobble", 9.0)):
        for q in carve(piece, [rect(6.0, 30.0, -64.0, -49.0)]):
            tiled(b, q, y, colour, dec, size)
    for x, z in ((-13.0, -45.0), (33.0, -46.0), (70.0, -46.0), (102.4, -46.0)):
        lamp(b, x, z, y, 11.0, colour=NAVY)
    # behind: bins, fish boxes, a yard pump, somebody's bath
    for x, z, key, q in ((-98.0, -101.0, "bin", 0), (-88.0, -94.0, "laundry_basket", 0), (-44.0, -101.0, "bin", 0), (-38.0, -94.2, "milk_churn", 0), (-30.0, -100.4, "washtub", 0), (50.0, -100.4, "fish_tray", 0), (70.0, -96.0, "traffic_cone", 0), (88.0, -88.0, "bin", 0), (102.0, -92.0, "bath_chair", 0),
                         (102.6, -58.0, "postcard_rack", 0), (40.0, -47.0, "deckchair_blue", 0), (62.4, -46.6, "ice_cream", 0), (78.0, -47.0, "lifebuoy", 0)):
        place(b, key, x, z, y, q)
    # boxes stacked against the cliff, a shed, the coal bunker
    for x, z, w, h, d, c in ((-108.0, -100.0, 5.0, 5.0, 5.0, TIMBER), (-68.0, -101.0, 7.0, 3.0, 4.0, "#5a5a62"), (44.0, -101.0, 6.0, 4.0, 4.0, TIMBER),
                             (99.0, -100.0, 6.0, 7.6, 6.0, TURQ)):
        box(b, x - w / 2.0, x + w / 2.0, y, y + h, z - d / 2.0, z + d / 2.0, c, decal="sea_crate" if c == TIMBER else "")
    box(b, 95.4, 102.6, y + 7.6, y + 8.4, -103.6, -96.4, RED)


# ================================================================ the crazy golf
FELT = "#3fae4a"


def _lane(b: ArenaArea, area: Rect, y: float, cup: Optional[Tuple[float, float]] = None) -> None:
    """A strip of felt with a brick rim round it, and the hole."""
    x0, x1, z0, z1 = area
    covering(b, rect(x0 + 0.5, x1 - 0.5, z0 + 0.5, z1 - 0.5), y, FELT, "sea_felt")
    for a, c, za, zb in ((x0, x1, z0, z0 + 0.5), (x0, x1, z1 - 0.5, z1), (x0, x0 + 0.5, z0 + 0.5, z1 - 0.5), (x1 - 0.5, x1, z0 + 0.5, z1 - 0.5)):
        box(b, a, c, y, y + 0.7, za, zb, BRICK)
    if cup:
        b.cyl([cup[0], y + 0.06, cup[1]], [1.6, 0.06, 1.6], "#1a2a1a", collide=False)


def _golf(b: ArenaArea, rng: random.Random) -> None:
    """Five greens, one above the other, each with something in the way."""
    # the flights between them, at one end and then the other
    for x, za, y0, zb, y1 in ((108.0, -52.0, 15.0, -61.6, 20.0), (166.0, -76.0, 20.0, -85.6, 25.0), (108.0, -98.0, 25.0, -107.6, 30.0),
                              (166.0, -120.0, 30.0, -129.6, 35.0)):
        flight(b, "z", za, zb, x, x + 7.0, y0, y1, PAVE, fill=y0, rise=1.3)
        for u in (x - 0.3, x + 7.3):
            for k in range(3):
                a, c = za + (zb - za) * k / 3.0, za + (zb - za) * (k + 1) / 3.0
                box(b, u - 0.3, u + 0.3, y0, y0 + (y1 - y0) * (k + 1) / 3.0 + 0.5, c, a, WHITE)
    for k, (z0, z1, y) in enumerate(GREENS[1:]):
        gap = (107.6, 115.4) if k % 2 == 0 else (165.6, 173.4)
        if gap[0] - GOLF_X > 3.0:
            rail(b, "x", z1 + 0.1, GOLF_X, gap[0], y, WHITE, h=2.6, t=0.3, posts=RED, every=7.0)
        rail(b, "x", z1 + 0.1, gap[1], HX, y, WHITE, h=2.6, t=0.3, posts=RED, every=7.0)
    for z0, z1, y in GREENS[1:4]:
        rail(b, "z", GOLF_X + 0.3, max(z0, CLIFF_Z) if y < 30.0 else z0, z1 - 0.4, y, WHITE, h=2.6, t=0.3, posts=RED, every=7.0)
    # ---- one: the windmill (the sails are the script's)
    first = len(b.parts)
    y = 15.0
    _lane(b, rect(118.0, 172.0, -56.6, -47.0), y, (168.6, -51.8))
    wx, wz = 146.0, -51.8
    box(b, wx - 5.0, wx - 2.6, y, y + 8.6, wz - 5.0, wz + 5.0, WHITE)
    box(b, wx + 2.6, wx + 5.0, y, y + 8.6, wz - 5.0, wz + 5.0, WHITE)
    box(b, wx - 5.0, wx + 5.0, y + 8.6, y + 13.0, wz - 5.0, wz + 5.0, WHITE)
    box(b, wx - 4.0, wx + 4.0, y + 13.0, y + 17.0, wz - 4.0, wz + 4.0, WHITE)
    box(b, wx - 5.3, wx + 5.3, y + 12.6, y + 13.3, wz - 5.3, wz + 5.3, RED)
    for k in range(3):
        box(b, wx - 4.6 + k * 1.4, wx + 4.6 - k * 1.4, y + 17.0 + k * 1.2, y + 18.2 + k * 1.2, wz - 4.6 + k * 1.4, wz + 4.6 - k * 1.4, RED)
    for x in (wx - 3.8, wx + 3.8):
        on_wall(b, "z+", wz + 5.0, x, y + 5.0, 1.4, 2.6, 0.2, SKYB)
    on_wall(b, "z+", wz + 5.0, wx, y + 10.6, 3.0, 2.6, 0.2, SKYB, dec="sea_sash")
    on_wall(b, "z-", wz - 5.0, wx, y + 10.6, 3.0, 2.6, 0.2, SKYB, dec="sea_sash")
    for f_, at in (("x-", wx - 5.0), ("x+", wx + 5.0)):
        on_wall(b, f_, at, wz, y + 10.6, 3.0, 2.6, 0.2, SKYB, dec="sea_sash")
        on_wall(b, f_, at, wz + 2.6, y + 3.4, 3.2, 6.8, 0.2, TURQ, dec="sea_boards")
    dress(b, first, (WHITE,), "sea_boards")
    # ---- two: the whale: in at the mouth, out at the side
    y = 20.0
    _lane(b, rect(110.0, 160.0, -79.0, -69.4), y, (113.4, -74.2))
    blue, pale = "#3a78c8", "#dcecf8"
    ax, bx, za, zb = 126.0, 152.0, -80.2, -68.2
    box(b, ax, bx, y, y + 1.0, za, zb, pale)
    tiled(b, rect(ax + 1.4, bx, za + 1.4, zb - 1.4), y + 1.0, "#f08a98", "sea_ripple", 9.0)
    box(b, ax, bx - 4.0, y + 1.0, y + 10.6, za, za + 1.4, blue)
    openings(b, "x", zb - 0.7, 1.4, ax, bx - 4.0, y + 1.0, y + 10.6, blue, [(130.0, 135.6, y + 1.0, y + 9.4)])
    box(b, ax, ax + 1.4, y + 1.0, y + 10.6, za + 1.4, zb - 1.4, blue)
    box(b, ax - 0.6, bx, y + 10.6, y + 12.4, za - 0.6, zb + 0.6, blue)
    box(b, ax + 3.0, bx - 5.0, y + 12.4, y + 13.8, za + 1.6, zb - 1.6, blue)
    box(b, bx, bx + 2.0, y + 10.6, y + 11.8, za + 0.8, zb - 0.8, blue)
    for z in (za + 0.7, zb - 0.7):
        box(b, bx - 4.0, bx, y + 1.0, y + 4.0, z - 0.7, z + 0.7, pale)
    for k in range(6):                                     # teeth, top and bottom
        z = za + 2.4 + k * 1.44
        b.box([bx - 0.3, y + 10.1, z], [0.9, 1.0, 0.9], WHITE, collide=False)
        if k in (0, 5):
            b.box([bx - 0.3, y + 1.5, z], [0.9, 1.0, 0.9], WHITE)
    for s, z in ((-1.0, za), (1.0, zb)):
        on_wall(b, "z+" if s > 0 else "z-", z, 145.4, y + 8.4, 1.9, 1.9, 0.3, WHITE)
        on_wall(b, "z+" if s > 0 else "z-", z + s * 0.3, 145.7, y + 8.4, 0.9, 1.1, 0.1, "#1a1a22", collide=False)
        box(b, 139.0, 144.0, y + 1.6, y + 2.4, z - 3.0 if s < 0 else z, z if s < 0 else z + 3.0, blue)
    box(b, ax - 5.0, ax, y + 7.0, y + 9.6, -76.6, -71.8, blue)
    box(b, ax - 8.0, ax - 4.0, y + 9.6, y + 11.4, -81.6, -66.8, blue)
    for z in (-77.4, -71.0):
        _lantern(b, 128.6, y + 7.4, z, wall="x+")
    # ---- three: the volcano
    y = 25.0
    _lane(b, rect(118.0, 172.0, -103.4, -93.0), y, (121.4, -98.2))
    vx, vz = 146.0, -98.2
    for k, (r, c) in enumerate(((9.0, "#7a4a34"), (7.0, "#8a5238"), (5.0, "#6a3e2c"))):       # (a tunnel under it, for the ball)
        box(b, vx - r - 1.6, vx - 3.0, y + k * 3.2, y + (k + 1) * 3.2, vz - r, vz + r, c)
        box(b, vx + 3.0, vx + r + 1.6, y + k * 3.2, y + (k + 1) * 3.2, vz - r, vz + r, c)
    box(b, vx - 5.2, vx + 5.2, y + 9.6, y + 12.8, vz - 4.4, vz + 4.4, "#4a2e26")
    box(b, vx - 3.4, vx + 3.4, y + 12.8, y + 13.0, vz - 2.8, vz + 2.8, "#ff7a2a", material="neon", collide=False)
    for a, c, za_, zb_ in ((-5.2, -3.4, -4.4, 4.4), (3.4, 5.2, -4.4, 4.4), (-3.4, 3.4, -4.4, -2.8), (-3.4, 3.4, 2.8, 4.4)):
        box(b, vx + a, vx + c, y + 12.8, y + 14.0, vz + za_, vz + zb_, "#4a2e26")
    for x, zz, h in ((vx + 4.4, vz + 5.06, 6.0), (vx - 6.0, vz + 7.06, 5.0), (vx + 6.4, vz + 9.06, 2.6)):
        b.box([x, y + h / 2.0, zz], [1.3, h, 0.14], "#ff9a3a", material="neon", collide=False)
    # ---- four: the dinosaur (up its tail, over its back, onto the last green)
    y = 30.0
    _lane(b, rect(110.0, 162.0, -126.0, -117.0), y, (113.4, -121.4))
    green, belly = "#52c860", "#c8f090"
    for x, h in ((128.0, 6.0), (142.0, 6.0)):
        for z in (-124.6, -118.2):
            box(b, x - 1.8, x + 1.8, y, y + h, z - 1.6, z + 1.6, green)
    box(b, 123.0, 148.0, y + 6.0, y + 12.0, -126.4, -116.4, green)
    box(b, 124.0, 147.0, y + 5.6, y + 6.0, -125.4, -117.4, belly)
    for k in range(5):
        box(b, 148.0 + k * 3.2, 151.2 + k * 3.2, y + 10.4 - k * 2.1, y + 12.0 - k * 2.0, -124.4 + k * 0.5, -118.4 - k * 0.5, green)
    for k in range(4):
        box(b, 121.5 - k * 1.6, 124.7 - k * 1.6, y + 10.0 + k * 3.4, y + 13.4 + k * 3.4, -123.5, -119.3, green)
    box(b, 111.6, 119.8, y + 23.0, y + 27.4, -124.2, -118.6, green)
    box(b, 110.4, 113.4, y + 22.8, y + 25.4, -123.6, -119.2, "#6ad878")
    for z, f_ in ((-124.2, "z-"), (-118.6, "z+")):
        on_wall(b, f_, z, 116.4, y + 25.8, 1.3, 1.5, 0.16, WHITE)
        on_wall(b, f_, z - 0.16 if f_ == "z-" else z + 0.16, 116.1, y + 25.8, 0.6, 0.8, 0.1, "#1a1a22", collide=False)
    for k in range(7):                                     # its spikes: a row down either side of its back
        for z in (-126.0, -116.8):
            box(b, 125.1 + k * 3.4, 126.9 + k * 3.4, y + 12.0, y + 13.4, z - 0.35, z + 0.35, YELLOW)
            box(b, 125.6 + k * 3.4, 126.4 + k * 3.4, y + 13.4, y + 14.4, z - 0.25, z + 0.25, "#ffe88a")
    # ---- five: the last one: into the gull (you do not get it back)
    y = 35.0
    _lane(b, rect(118.0, 172.0, -147.4, -137.0), y, (170.0, -142.2))
    gx, gz = 158.0, -142.2
    box(b, gx - 5.0, gx + 6.0, y + 9.0, y + 16.0, gz - 5.0, gz + 5.0, WHITE)
    box(b, gx - 5.0, gx + 6.0, y, y + 9.0, gz - 5.0, gz - 3.4, WHITE)
    box(b, gx - 5.0, gx + 6.0, y, y + 9.0, gz + 3.4, gz + 5.0, WHITE)
    box(b, gx + 4.6, gx + 6.0, y, y + 9.0, gz - 3.4, gz + 3.4, WHITE)
    box(b, gx - 11.0, gx - 5.0, y + 9.2, y + 11.0, gz - 2.8, gz + 2.8, YELLOW)
    box(b, gx - 13.0, gx - 11.0, y + 8.4, y + 10.4, gz - 1.8, gz + 1.8, "#f0a020")
    for s in (-1.0, 1.0):
        on_wall(b, "z+" if s > 0 else "z-", gz + s * 5.0, gx - 1.4, y + 13.4, 2.4, 2.4, 0.3, "#1a1a22")
        on_wall(b, "z+" if s > 0 else "z-", gz + s * 5.3, gx - 1.8, y + 13.9, 0.8, 0.8, 0.1, WHITE, collide=False)
    # the hut where the clubs come from
    box(b, 108.0, 116.0, y, y + 0.5, -148.0, -140.0, TIMBER)
    for a, c, za_, zb_ in ((108.0, 108.6, -148.0, -140.0), (115.4, 116.0, -148.0, -140.0), (108.6, 115.4, -148.0, -147.4)):
        box(b, a, c, y + 0.5, y + 9.4, za_, zb_, YELLOW)
    box(b, 107.0, 117.0, y + 9.4, y + 10.2, -149.0, -138.6, RED)
    box(b, 108.6, 115.4, y + 0.5, y + 3.6, -141.0, -140.0, WHITE)
    on_wall(b, "z+", -138.6, 112.0, y + 9.0, 9.0, 1.5, 0.2, WHITE, dec=sign_decal("PUTTERS 5p. BALLS EXTRA", WHITE, "#2f9a4a", 6.0))
    for x, z, key, yy, q in ((168.6, -51.8, "golf_flag", 15.0, 0), (113.4, -74.2, "golf_flag", 20.0, 0), (121.4, -98.2, "golf_flag", 25.0, 0),
                             (113.4, -121.4, "golf_flag", 30.0, 0), (124.0, -141.6, "golf_flag", 35.0, 0), (112.0, -145.0, "putter_bucket", 35.5, 0),
                             (172.0, -45.6, "garden_gnome", 15.0, 0), (156.0, -46.0, "beach_ball", 15.0, 0), (140.0, -74.0, "crab_pot", 21.0, 0), (134.0, -77.0, "treasure_chest", 21.0, 0),
                             (146.0, -76.4, "toy_boat", 21.0, 0), (163.0, -66.0, "garden_gnome", 20.0, 0), (118.0, -65.4, "putter_bucket", 20.0, 0),
                             (126.0, -90.0, "garden_gnome", 25.0, 0), (135.0, -113.0, "dino_egg", 30.0, 0), (139.0, -112.4, "dino_egg", 30.0, 0),
                             (150.0, -111.6, "plush_dino", 30.0, 0), (150.0, -134.0, "putter_bucket", 35.0, 0), (173.0, -150.0, "payscope", 35.0, 1), (157.6, -142.0, "china_gull", 35.0, 3)):
        place(b, key, x, z, yy, q)
    for x, y, z, s, c in ((121.0, 15.0, -60.0, 0.8, PINK), (160.0, 15.0, -60.0, 0.9, YELLOW), (172.0, 20.0, -66.0, 0.9, PINK), (112.0, 20.0, -83.6, 0.8, YELLOW),
                          (112.0, 25.0, -89.4, 0.9, PINK), (156.0, 25.0, -88.8, 0.7, YELLOW), (170.0, 30.0, -110.6, 0.9, PINK), (118.0, 30.0, -110.6, 0.8, YELLOW),
                          (142.0, 35.0, -150.4, 0.9, PINK), (134.0, 35.0, -132.0, 0.8, YELLOW)):
        bush(b, x, y, z, s, c)
    for k, (z0, z1, yy) in enumerate(GREENS):
        room(b, "the %s green" % ("first", "second", "third", "fourth", "last")[k], rect(GOLF_X, HX, z0, z1), yy, yy + 4.0,
             ((130.0, yy, -51.8), (118.0, yy, -74.2), (130.0, yy, -98.2), (166.0, yy, -115.0), (136.0, yy, -142.2))[k])


# ================================================================ the cliff top
def _round(b: ArenaArea, cx: float, cz: float, r: float, y0: float, y1: float, colour: str, rows: int = 7, **kw: Any) -> None:
    """A disc of floor in strips of box, so it collides the shape it is drawn."""
    for k in range(rows):
        za, zb = -r + 2.0 * r * k / rows, -r + 2.0 * r * (k + 1) / rows
        w = math.sqrt(max(0.0, r * r - ((za + zb) / 2.0) ** 2))
        box(b, cx - w, cx + w, y0, y1, cz + za, cz + zb, colour, **kw)


def _banded(b: ArenaArea, axis: str, at: float, t: float, lo: float, hi: float, bands: Sequence[Tuple[float, float, str]],
            holes: Sequence[Tuple[float, float, float, float]] = ()) -> None:
    """A wall painted in bands, with openings."""
    for y0, y1, colour in bands:
        openings(b, axis, at, t, lo, hi, y0, y1, colour, [(a, c, max(y0, p), min(y1, q)) for a, c, p, q in holes if q > y0 + 0.01 and p < y1 - 0.01])


def _old_light(b: ArenaArea) -> None:
    """The Old Light: a stair round the inside of it, and at the top, where
    the lamp was, everything they have ever taken."""
    lx, lz = LIGHT
    y0, y1 = TOP, 59.0
    x0, x1, z0, z1 = lx - 9.0, lx + 9.0, lz - 9.0, lz + 9.0
    bands = [(y0 + k * 4.8, min(y1 - 1.0, y0 + (k + 1) * 4.8), RED if k % 2 else WHITE) for k in range(5)]
    door = [(-144.2, -138.4, TOP, 44.4)]
    slits = [(lx - 1.2, lx + 1.2, 41.0, 46.0), (lx - 1.2, lx + 1.2, 50.0, 55.0)]
    zlits = [(lz - 1.2, lz + 1.2, 45.4, 50.4), (lz - 1.2, lz + 1.2, 53.0, 57.0)]
    _banded(b, "x", z1 - T / 2.0, T, x0 + T, x1 - T, bands, door + slits[1:])
    _banded(b, "x", z0 + T / 2.0, T, x0 + T, x1 - T, bands, slits)
    _banded(b, "z", x0 + T / 2.0, T, z0, z1, bands, zlits)
    _banded(b, "z", x1 - T / 2.0, T, z0, z1, bands, [(-128.6, -123.0, TOP, 43.6)] + zlits[1:])
    trim(b, "x", z1 - T / 2.0, T, -144.2, -138.4, TOP, 44.4, NAVY, width=0.6, proud=0.3)
    ix0, ix1, iz0, iz1 = x0 + T, x1 - T, z0 + T, z1 - T
    w = 5.0
    tiled(b, rect(ix0, ix1, iz0, iz1), y0, "#d8c8b0", "sea_cobble", 8.0)
    # round and up: (axis, from, to, across lo, hi, y from, y to), a landing at every corner
    rise = (y1 - y0) / 6.0
    legs = [("x", ix1 - w, ix0 + w, iz1 - w, iz1), ("z", iz1 - w, iz0 + w, ix0, ix0 + w), ("x", ix0 + w, ix1 - w, iz0, iz0 + w),
            ("z", iz0 + w, iz1 - w, ix1 - w, ix1), ("x", ix1 - w, ix0 + w, iz1 - w, iz1), ("z", iz1 - w, iz0 + w, ix0, ix0 + w)]
    corners = [rect(ix0, ix0 + w, iz1 - w, iz1), rect(ix0, ix0 + w, iz0, iz0 + w), rect(ix1 - w, ix1, iz0, iz0 + w), rect(ix1 - w, ix1, iz1 - w, iz1),
               rect(ix0, ix0 + w, iz1 - w, iz1), None]
    for k, (axis, near, far, lo, hi) in enumerate(legs):
        ya = y0 + k * rise
        n = 3
        for s in range(n):
            a, c = near + (far - near) * s / n, near + (far - near) * (s + 1) / n
            t = ya + rise * (s + 1) / n
            if axis == "x":
                box(b, min(a, c), max(a, c), y0 if k == 0 else t - 1.2, t, lo, hi, PLANK, decal="planks")["dw"] = 1
            else:
                box(b, lo, hi, max(y0, t - 1.2), t, min(a, c), max(a, c), PLANK, decal="planks")["dw"] = 1
        if corners[k]:
            cx0, cx1, cz0, cz1 = corners[k]
            box(b, cx0, cx1, ya + rise - 1.0, ya + rise, cz0, cz1, PLANK_B)
        # the inner handrail: a post at each corner of the well, a rail that climbs
        at = {"x": hi if k in (2,) else lo, "z": hi if k in (1, 5) else lo}[axis]
        for s in range(n):
            a, c = near + (far - near) * s / n, near + (far - near) * (s + 1) / n
            t = ya + rise * (s + 1) / n
            at_ = at - 0.2 if (axis == "x" and k != 2) or (axis == "z" and k == 3) else at + 0.2
            if axis == "x":
                box(b, min(a, c), max(a, c), t - 1.0, t + 3.0, at_ - 0.15, at_ + 0.15, WHITE, decal="sea_lattice")
            else:
                box(b, at_ - 0.15, at_ + 0.15, t - 1.0, t + 3.0, min(a, c), max(a, c), WHITE, decal="sea_lattice")
    # the top: a floor that goes out past the walls, with the stair coming up through it
    top = rect(x0 - 5.0, x1 + 5.0, z0 - 5.0, z1 + 5.0)
    well = [rect(ix0, ix1, iz1 - w, iz1), rect(ix0, ix0 + w, iz0 + w, iz1 - w)]
    mass(b, top, y1 - 1.0, y1, PAVE_B, holes=well)
    for piece in carve(top, [rect(ix0 - 0.4, ix1 + 0.4, iz1 - w - 0.4, iz1 + 0.4), rect(ix0 - 0.4, ix0 + w + 0.4, iz0 + w, iz1)]):
        tiled(b, piece, y1, "#c8b090", "planks", 9.0)
    for a, c, za, zb in ((x0 - 3.0, x1 + 3.0, z0 - 3.0, z0), (x0 - 3.0, x1 + 3.0, z1, z1 + 3.0), (x0 - 3.0, x0, z0, z1), (x1, x1 + 3.0, z0, z1)):
        box(b, a, c, y1 - 2.4, y1 - 1.0, za, zb, NAVY)
    for axis, at, lo, hi in (("x", top[2] + 0.3, top[0], top[1]), ("x", top[3] - 0.3, top[0], top[1]), ("z", top[0] + 0.3, top[2] + 0.5, top[3] - 0.5),
                             ("z", top[1] - 0.3, top[2] + 0.5, top[3] - 0.5)):
        ironwork(b, axis, at, lo, hi, y1)
    # (rails round the well: open at the corner the stair arrives at)
    ironwork(b, "x", iz1 - w - 0.2, ix0 + w + 0.2, ix1 + 0.2, y1)
    ironwork(b, "x", iz1 + 0.2, ix0 - 0.2, ix1 + 0.2, y1)
    ironwork(b, "z", ix1 + 0.2, iz1 - w, iz1, y1)
    ironwork(b, "z", ix0 + w + 0.2, iz0 + w + 0.2, iz1 - w - 0.4, y1)
    ironwork(b, "z", ix0 - 0.2, iz0 + w, iz1, y1)
    # the lantern: posts, a dome; the Admiral stands on it (the script's)
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            box(b, lx + sx * 9.6 - 0.5, lx + sx * 9.6 + 0.5, y1, y1 + 11.0, lz + sz * 9.6 - 0.5, lz + sz * 9.6 + 0.5, WHITE)
    box(b, x0 - 2.0, x1 + 2.0, y1 + 11.0, y1 + 12.0, z0 - 2.0, z1 + 2.0, WHITE)
    for k, r in enumerate((10.0, 8.4, 6.2)):
        box(b, lx - r, lx + r, y1 + 12.0 + k * 1.6, y1 + 13.6 + k * 1.6, lz - r, lz + r, RED if k % 2 == 0 else "#c82e2a")
    _nest(b, -142.6, -127.0, y1 + 0.05, 4.4)
    b.cyl([-142.6, y1 + 0.25, -127.0], [6.4, 0.4, 6.4], "#a88a58")
    for k, (dx, dz, c, s) in enumerate(((-1.4, 0.8, RED, 1.0), (1.2, 1.4, YELLOW, 0.9), (0.4, -1.8, SKYB, 1.1), (-1.8, -1.2, PINK, 0.8), (2.0, -0.6, GOLD, 0.8), (0.0, 0.2, WHITE, 1.3))):
        b.box([-142.6 + dx, y1 + 0.45 + s / 2.0, -127.0 + dz], [s, s, s], c)
    for x, z, key, q in ((-147.6, -128.6, "sun_hat", 0), (-139.0, -122.6, "bucket", 0), (-137.4, -129.0, "chip_cone", 0), (-146.6, -124.4, "cassette_radio", 1),
                         (-141.0, -121.8, "flip_flops", 0), (-138.0, -126.0, "thermos", 0), (-150.8, -129.4, "china_gull", 1),
                         (-157.6, -124.0, "payscope", 3), (-150.0, -112.6, "toy_boat", 0),
                         (-138.6, -112.6, "rubber_duck", 0)):
        place(b, key, x, z, y1, q)
    place(b, "wine_barrel", ix1 - 2.0, iz0 + 2.0, y0)
    place(b, "oilskins", ix0 + 6.4, iz0 + 1.2, y0)
    place(b, "lantern", ix0 + 2.0, iz1 - 6.6, y0)
    _lantern(b, lx, 41.0, iz0, wall="z+")
    _lantern(b, ix1, 54.4, lz - 4.0, wall="x-")
    _lantern(b, ix0, 48.0, lz + 3.4, wall="x+")
    room(b, "the Old Light", rect(ix0, ix1, iz0, iz1), y0, y1 - 2.0, (-146.0, y0, -124.6))
    room(b, "the Admiral's nest", top, y1, y1 + 9.0, (-146.6, y1, -129.4))
    # the keeper's cottage, on the side of it
    a, c, za, zb = x1, x1 + 17.0, -132.0, -117.0
    openings(b, "x", zb - 0.5, 1.0, a, c, TOP, 45.6, WHITE, [(-127.0, -121.4, TOP, 43.6), (-135.0, -130.0, 38.0, 42.6)])
    openings(b, "x", za + 0.5, 1.0, a, c, TOP, 45.6, WHITE, [(-133.0, -127.0, 38.0, 42.6)])
    openings(b, "z", c - 0.5, 1.0, za + 1.0, zb - 1.0, TOP, 45.6, WHITE, [(-128.0, -122.0, 38.0, 42.6)])
    _windows(b, "x", zb - 0.5, [(-127.0, -121.4, TOP, 43.6), (-135.0, -130.0, 38.0, 42.6)], 1, (TOP,), TURQ)
    _windows(b, "x", za + 0.5, [(-133.0, -127.0, 38.0, 42.6)], -1, (TOP,), TURQ)
    _windows(b, "z", c - 0.5, [(-128.0, -122.0, 38.0, 42.6)], 1, (TOP,), TURQ)
    slab(b, rect(a, c - 1.0, za + 1.0, zb - 1.0), 45.6, 0.6, CREAM)
    _gable(b, rect(a + 1.3, c, za, zb), 45.6, ["#5a6a7a", "#667888"], along="x", tiers_n=5, rise=1.3, over=1.0)
    box(b, c - 4.0, c - 1.4, 47.0, 55.0, -131.0, -128.6, BRICK, decal="sea_brick")["dw"] = 1
    inner = rect(a, c - 1.0, za + 1.0, zb - 1.0)
    interior(b, inner, TOP, 45.0, "#e8f0d8", holes={"z+": [(-127.0, -121.4, TOP - 1.0, 43.6), (-135.0, -130.0, 38.0, 42.6)], "z-": [(-133.0, -127.0, 38.0, 42.6)],
                                                    "x+": [(-128.0, -122.0, 38.0, 42.6)], "x-": [(-128.6, -123.0, TOP - 1.0, 43.6)]})
    tiled(b, inner, TOP, "#c89a66", "planks", 8.0)
    stamp(b, fx.stove(4.4, 3.2), -124.0, za + 2.8, TOP)
    stamp(b, fx.table(5.0, 4.0, top=TIMBER, legs=TIMBER_D), -128.0, -124.0, TOP)
    stamp(b, fx.sofa(NAVY, 7.0, 3.4), c - 2.9, -123.4, TOP, 3)
    for x, z, key, yy, q in ((-128.0, -124.0, "teapot", TOP + 3.0, 0), (-134.6, -119.6, "oilskins", TOP, 0)):
        place(b, key, x, z, yy, q)
    _strip(b, -134.0, -123.0, -124.6, 45.0, WARM, 0.5)
    room(b, "the keeper's cottage", inner, TOP, TOP + 7.0, (-131.0, TOP, -125.6))


def _lookout(b: ArenaArea) -> None:
    """The smugglers' Lookout: an upturned boat for a roof, a stair up
    through the floor, and a very good view of the customs men."""
    x0, x1, z0, z1 = LOOKOUT
    y, c, t = TOP, 45.0, 0.8
    west = [(-86.0, -79.0, 38.4, 42.6), (-73.0, -66.0, 38.4, 42.6)]
    openings(b, "z", x0 + t / 2.0, t, z0, z1, y, c, TIMBER, west)
    openings(b, "z", x1 - t / 2.0, t, z0, z1, y, c, TIMBER, [(-79.0, -73.0, y, 43.6), (-68.0, -63.0, 38.4, 42.6)])
    openings(b, "x", z1 - t / 2.0, t, x0 + t, x1 - t, y, c, TIMBER, [(-163.0, -157.0, 38.4, 42.6)])
    openings(b, "x", z0 + t / 2.0, t, x0 + t, x1 - t, y, c, TIMBER, [])
    for side, holes in (("w", west), ("e", [(-68.0, -63.0, 38.4, 42.6)])):
        for a, d, ya, yb in holes:
            x = x0 + t / 2.0 if side == "w" else x1 - t / 2.0
            box(b, x - 0.7, x + 0.7, ya - 0.4, ya + 0.05, a - 0.4, d + 0.4, CREAM)
            box(b, x - 0.7, x + 0.7, yb - 0.05, yb + 0.4, a - 0.4, d + 0.4, CREAM)
    trim(b, "z", x1 - t / 2.0, t, -79.0, -73.0, y, 43.6, CREAM, width=0.5)
    # the hull: planks in steps up to the keel, the bow to the south
    cx, n = (x0 + x1) / 2.0, 6
    for k in range(n):
        w = 11.6 - k * k * 0.36 - k * 0.3
        box(b, cx - w, cx + w, c + k * 1.0, c + (k + 1) * 1.0, z0 - 1.4 + k * 0.9, z1 + 3.6 - k * 1.5, (NAVY, WHITE, RED, "#b8322c", RED, "#b8322c")[k])
    box(b, cx - 0.6, cx + 0.6, c + 6.0, c + 7.0, z0 + 3.6, z1 - 1.0, TIMBER_D)
    ironwork(b, "z", SHAFT_WELL[1] + 0.2, SHAFT_WELL[2] - 0.2, SHAFT_WELL[3], y, lace="sea_lattice")
    ironwork(b, "x", SHAFT_WELL[2] - 0.2, SHAFT_WELL[0], SHAFT_WELL[1], y)
    for piece in carve(rect(x0 + t, x1 - t, z0 + t, z1 - t), [rect(SHAFT_WELL[0] - 1.3, SHAFT_WELL[1] + 0.4, SHAFT_WELL[2] - 0.4, SHAFT_WELL[3])]):
        tiled(b, piece, y, PLANK, "planks", 8.0)
    stamp(b, fx.table(4.4, 7.0, top=TIMBER, legs=TIMBER_D), -158.0, -83.4, y)
    b.box([-158.0, y + 3.03, -83.4], [3.8, 0.06, 6.0], CREAM, collide=False, decal="sea_chart")["dw"] = 1
    on_wall(b, "x-", x1 - t, -86.0, y + 6.4, 5.4, 4.4, 0.16, CREAM, dec="sea_chart")
    for x, z, key, yy, q in ((-171.2, -64.0, "payscope", y, 3), (-157.4, -62.6, "ships_wheel", y, 2), (-158.4, -81.4, "lantern", y + 3.0, 0), (-157.4, -70.6, "oilskins", y, 3),
                             (-157.0, -88.0, "treasure_chest", y, 0), (-163.4, -63.0, "bar_stool", y, 0)):
        place(b, key, x, z, yy, q)
    _lantern(b, -159.6, c - 3.4, z0 + t, wall="z+")
    room(b, "the Lookout", rect(x0 + t, x1 - t, z0 + t, z1 - t), y, y + 8.0, (-160.0, y, -75.0))
    # the stair inside the headland that comes up into it
    x0, x1, z0, z1 = SHAFT
    tiled(b, rect(x0, x1, -68.0, z1), S0, "#9a8a68", "sea_cobble", 8.0)
    mid = S0 + (TOP - S0) / 2.0
    flight(b, "z", -68.0, -98.0, -164.8, x1, S0, mid, "#9a8c76", fill=S0, rise=1.3)
    slab(b, rect(x0, x1, z0, -98.0), mid, mid - S0, "#8a7c68")
    flight(b, "z", -98.0, -68.0, x0, -165.2, mid, TOP, "#9a8c76", fill=S0, rise=1.3)
    box(b, -165.2, -164.8, S0, TOP - 1.4, -98.0, -68.0, CAVE_D)
    for z, yy, w, at in ((-62.0, 9.4, "x+", x0), (-80.0, 17.0, "x-", x1), (-94.0, 23.0, "x-", x1), (-101.6, 27.0, "z+", z0), (-88.0, 31.0, "x+", x0)):
        if w == "z+":
            _lantern(b, -165.0, yy, at, wall=w)
        else:
            _lantern(b, at, yy, z, wall=w)
    room(b, "the smugglers' stair", SHAFT, S0, TOP - 2.0, (-161.4, S0, -62.0))


def _tiny(b: ArenaArea, x: float, z: float, w: float, d: float, h: float, colour: str, roof: str, q: int = 0, dec: str = "sea_front1", up: float = 0.3) -> None:
    """A house in the model village, about waist high (fixed: the ones you can be are props)."""
    y = TOP + up
    parts = [B(0.0, 0.0, 0.0, w, h, d, colour), B(0.0, 0.1, d / 2.0, w - 0.2, h - 0.2, 0.06, colour, dec=dec)]
    for k in range(3):
        parts.append(B(0.0, h + k * 0.5, 0.0, w + 0.4, 0.5, (d + 0.5) * (1.0 - k * 0.32), roof))
    parts.append(B(w * 0.28, h + 0.5, 0.0, 0.5, 1.9, 0.5, BRICK))
    stamp(b, parts, x, z, y, q)


def _village(b: ArenaArea, rng: random.Random) -> None:
    """The model village: streets, a harbour, a railway (the script runs
    it), the hotel and the pier and the Old Light, and, on a table in the
    middle of its green, the model village."""
    x0, x1, z0, z1 = VILLAGE
    y = TOP
    # a wall you can step over, gates, the lie of the land
    for a, c in _between(x0, x1, [(-79.0, -71.0)]):
        box(b, a, c, y, y + 1.8, z1 - 0.8, z1, CHALK_B)
        box(b, a, c, y + 1.8, y + 2.1, z1 - 0.95, z1 + 0.15, TURQ)
    box(b, x0, x1, y, y + 1.8, z0, z0 + 0.8, CHALK_B)
    for a, c in _between(z0 + 0.8, z1 - 0.8, [(-133.0, -125.0)]):
        box(b, x0, x0 + 0.8, y, y + 1.8, a, c, CHALK_B)
        box(b, x1 - 0.8, x1, y, y + 1.8, a, c, CHALK_B)
    roads = [rect(x0 + 0.8, x1 - 0.8, -132.4, -125.6), rect(-78.6, -71.4, z0 + 0.8, z1)]
    for r in roads:
        tiled(b, r if r is roads[0] else rect(r[0], r[1], -125.6, r[3]), y, "#c8c4c0", "sea_cobble", 8.0)
    tiled(b, rect(-78.6, -71.4, z0 + 0.8, -132.4), y, "#c8c4c0", "sea_cobble", 8.0)
    pond = rect(-68.0, -46.0, -123.0, -112.6)
    for block in (rect(x0 + 0.8, -78.6, z0 + 0.8, -132.4), rect(x0 + 0.8, -78.6, -125.6, z1 - 0.8), rect(-71.4, x1 - 0.8, z0 + 0.8, -132.4),
                  rect(-71.4, x1 - 0.8, -125.6, z1 - 0.8)):
        for piece in carve(block, [pond]):
            slab(b, piece, y + 0.3, 0.3, "#9ad858", material="grass")
    # the harbour: a pool a hand deep, the model pier across it
    box(b, pond[0], pond[1], y, y + 0.04, pond[2], pond[3], "#48c8e0", collide=False, decal="sea_ripple")["dw"] = 1
    for k in range(4):
        box(b, -57.6, -56.0, y, y + 1.4, -121.4 + k * 2.4, -121.0 + k * 2.4, IRON)
    box(b, -58.2, -55.4, y + 1.4, y + 1.7, -123.4, -113.4, PLANK)
    box(b, -58.0, -55.6, y + 1.7, y + 3.1, -120.0, -117.4, CREAM)
    b.add("hemi", [-56.8, y + 3.7, -118.7], [2.4, 1.2, 2.4], TURQ)
    # houses along the streets
    walls = [CREAM, SKYB, PINK, WHITE, "#ffe0a0", MINT]
    roofs = ["#b8482e", "#5a6a7a", "#c8603a", "#4a7a8a"]
    n = 0
    for x in (-103.6, -98.4, -93.0, -87.8, -82.4):
        for z, q in ((-135.4, 0), (-122.6, 2)):
            _tiny(b, x, z, 3.8, 3.0, 2.6 + (n % 3) * 0.5, walls[n % 6], roofs[n % 4], q, "sea_front%d" % (1 + n % 2))
            n += 1
    for x in (-67.4, -61.6, -47.4):
        _tiny(b, x, -135.4, 4.2, 3.0, 2.8 + (n % 3) * 0.5, walls[n % 6], roofs[n % 4], 0, "sea_front%d" % (1 + n % 2))
        n += 1
    for z in (-144.6, -140.0):
        _tiny(b, -82.0, z, 3.8, 3.0, 2.8, walls[n % 6], roofs[n % 4], 1, "sea_front1")
        n += 1
    # the hotel, pink as life; the Old Light; a windmill; a hill with a tunnel through it
    stamp(b, [B(0.0, 0.0, 0.0, 11.0, 4.6, 5.0, HOTEL_PINK, dec="sea_front1"), B(0.0, 4.6, 0.0, 11.4, 0.4, 5.4, WHITE), B(-4.4, 5.0, 1.4, 1.8, 1.4, 1.8, HOTEL_PINK),
              B(4.4, 5.0, 1.4, 1.8, 1.4, 1.8, HOTEL_PINK), M("hemi", -4.4, 6.4, 1.4, 1.9, 1.2, 1.9, TURQ), M("hemi", 4.4, 6.4, 1.4, 1.9, 1.2, 1.9, TURQ),
              B(0.0, 5.0, 2.2, 6.0, 1.0, 0.3, WHITE, dec=sign_decal("GRAND HOTEL", WHITE, RED, 6.0))], -99.0, -143.4, y + 0.3)
    stamp(b, [B(0.0, k * 1.5, 0.0, 2.2, 1.5, 2.2, RED if k % 2 else WHITE) for k in range(5)] + [B(0.0, 7.5, 0.0, 2.8, 0.3, 2.8, NAVY), B(0.0, 7.8, 0.0, 1.6, 1.2, 1.6, "#fff0b0", m="neon"),
              B(0.0, 9.0, 0.0, 2.2, 0.5, 2.2, RED)], -105.0, -113.0, y + 0.3)
    for k, r in enumerate((6.6, 5.0, 3.2)):
        box(b, -50.6 - r, -50.6 + r, y + 0.3 + k * 1.3, y + 1.6 + k * 1.3, -143.6 - r * 0.6, -143.6 + r * 0.6, ("#8aca4c", "#7abc42", "#9ad858")[k], material="grass")
    # the green, and what is on it
    stamp(b, [B(0.0, 0.0, 0.0, 0.8, 2.0, 0.8, TIMBER), B(0.0, 2.0, 0.0, 6.0, 0.3, 4.2, "#9ad858")]
          + [B(-2.2 + k * 0.9, 2.3, -1.0 + (k % 2) * 1.8, 0.5, 0.4, 0.4, walls[k % 6]) for k in range(6)]
          + [B(-2.4, 2.3, 1.6, 0.3, 0.9, 0.3, RED), B(1.6, 2.3, 0.2, 1.2, 0.5, 0.6, HOTEL_PINK)], -87.0, -115.8, y + 0.3)
    on_wall(b, "z+", -113.2, -87.0, y + 1.3, 5.0, 1.0, 0.16, WHITE, dec=sign_decal("THE MODEL VILLAGE'S MODEL VILLAGE", WHITE, NAVY, 5.0))
    box(b, -90.0, -84.0, y + 0.3, y + 0.8, -113.4, -113.2, WHITE)
    for x, z, key, q in ((-92.6, -144.4, "model_church", 0), (-87.4, -141.4, "model_house", 0), (-87.8, -146.0, "model_shop", 0), (-98.8, -117.0, "model_shop", 2), (-93.4, -117.4, "model_house", 2), (-82.0, -118.0, "bathing_machine", 1), (-67.0, -141.0, "model_church", 1),
                         (-61.6, -145.6, "model_house", 0), (-55.2, -135.6, "model_house", 0), (-42.6, -136.4, "model_shop", 3),
                         (-42.8, -146.0, "model_house", 3), (-43.0, -119.0, "bathing_machine", 3), (-43.0, -114.6, "model_house", 3), (-83.0, -112.6, "garden_gnome", 0)):
        place(b, key, x, z, y + 0.3, q)
    place(b, "toy_boat", -63.6, -117.0, y)
    place(b, "toy_boat", -50.6, -120.4, y, 1)
    place(b, "rubber_duck", -51.4, -115.0, y)
    # the ticket booth, and a warning
    stamp(b, [B(0.0, 0.0, 0.0, 0.5, 4.4, 0.5, TIMBER), B(0.0, 3.4, 0.4, 6.4, 2.2, 0.3, WHITE, dec=sign_decal("DO NOT STEP ON THE VICAR", WHITE, RED, 2.9))], -83.0, -106.6, y)
    room(b, "the model village", VILLAGE, y, y + 5.0, (-75.0, y, -129.0))


def _bandstand(b: ArenaArea) -> None:
    bx, bz = BANDSTAND
    y = TOP
    _round(b, bx, bz, 10.4, y, y + 0.7, PAVE_R)
    _round(b, bx, bz, 9.2, y + 0.7, y + 1.9, TURQ)
    _round(b, bx, bz, 9.0, y + 1.9, y + 2.4, PLANK)
    for k in range(8):
        a = k * math.tau / 8.0 + math.pi / 8.0
        b.cyl([bx + math.cos(a) * 8.0, y + 6.6, bz + math.sin(a) * 8.0], [0.5, 8.4, 0.5], WHITE)
    b.cyl([bx, y + 11.2, bz], [19.6, 0.8, 19.6], WHITE, collide=False)
    b.cone([bx, y + 14.4, bz], [19.0, 5.6, 19.0], TURQ, collide=False)
    b.cyl([bx, y + 17.6, bz], [3.0, 1.4, 3.0], WHITE, collide=False)
    b.add("hemi", [bx, y + 19.2, bz], [3.4, 2.0, 3.4], RED, collide=False)
    for s in (-1.0, 1.0):
        box(b, bx + s * 3.2 - 0.2, bx + s * 3.2 + 0.2, y + 2.4, y + 5.2, bz + 7.6, bz + 8.0, WHITE)
    for k in range(6):
        x = bx - 12.5 + k * 5.0
        place(b, ("deckchair", "deckchair_blue")[k % 2], x, bz + 16.6 + (k % 2) * 0.6, y, 2)
    for k in range(5):
        x = bx - 10.0 + k * 5.0
        if k != 2:
            place(b, ("deckchair_blue", "deckchair")[k % 2], x, bz + 21.0, y, 2)
    for x, z, key, q in ((bx - 5.6, bz - 2.4, "music_stand", 0), (bx + 5.4, bz - 2.4, "euphonium", 0), (bx - 2.0, bz - 6.0, "toy_drum", 0), (bx + 2.6, bz + 5.6, "music_stand", 2)):
        place(b, key, x, z, y + 2.4, q)
    for x, z, key, q in ((bx + 14.0, bz + 4.0, "ice_cream", 0), (bx - 15.0, bz - 6.0, "euphonium", 0), (bx + 15.0, bz - 8.0, "bin", 0), (bx, bz + 21.4, "picnic_basket", 0)):
        place(b, key, x, z, y, q)
    room(b, "the bandstand", rect(bx - 10.0, bx + 10.0, bz - 10.0, bz + 10.0), y, y + 8.0, (bx, y + 2.4, bz + 2.0))


GLYPH = [  # the Long Gull, cut in the turf (x from, to, z from, to), as it is from the air
    (52.0, 78.0, -132.0, -129.4), (48.0, 54.0, -134.6, -132.0), (76.0, 82.0, -134.6, -132.0), (80.0, 86.0, -138.0, -134.6), (84.0, 92.0, -140.6, -138.0), (90.0, 96.0, -138.0, -135.4),
    (56.0, 60.0, -129.4, -124.0), (60.0, 64.0, -124.0, -119.0), (64.0, 70.0, -119.0, -116.0), (66.0, 72.0, -126.0, -122.6), (70.0, 74.0, -129.4, -126.0),
    (44.0, 49.0, -131.6, -129.4), (58.0, 60.0, -138.0, -132.0), (55.0, 61.0, -139.6, -138.0), (68.0, 70.0, -138.0, -132.0), (65.0, 71.0, -139.6, -138.0)]


def _meadow(b: ArenaArea, rng: random.Random) -> None:
    """The kite meadow: mounds, gorse, picnics, the Long Gull in chalk;
    benches along the edge; the way across the headland."""
    y = TOP
    for x0, x1, z0, z1 in GLYPH:
        box(b, x0, x1, y, y + 0.05, z0, z1, WHITE, collide=False)
    for x, z, w, d, h in ((40.0, -146.0, 12.0, 8.0, 1.6), (40.0, -146.4, 7.0, 4.4, 2.8), (98.0, -112.0, 11.0, 8.0, 1.4), (98.4, -112.4, 6.0, 4.0, 2.6), (74.0, -148.0, 14.0, 5.6, 1.4),
                          (38.0, -113.0, 8.0, 7.0, 1.2), (99.0, -128.0, 8.0, 8.0, 1.5)):
        base = y if h < 2.0 else {2.8: y + 1.6, 2.6: y + 1.4}[h]
        box(b, x - w / 2.0, x + w / 2.0, base, y + h, z - d / 2.0, z + d / 2.0, TURF_D if h < 2.0 else TURF, material="grass", studs=True)
    # a picnic or three
    for x, z, dec in ((48.0, -112.0, "sea_red"), (84.0, -121.0, "sea_blue"), (62.0, -143.6, "sea_yellow")):
        covering(b, rect(x - 3.4, x + 3.4, z - 2.8, z + 2.8), y + 0.03, WHITE, "ea_gingham")
        place(b, "picnic_basket", x - 1.6, z - 1.0, y)
        place(b, ("thermos", "teapot", "cake_stand")[int(x) % 3], x + 1.0, z + 0.8, y)
        place(b, ("watermelon", "pie", "chip_cone")[int(x) % 3], x + 1.8, z - 1.4, y)
    for x, z, key, q in ((76.0, -110.0, "payscope", 0), (44.0, -107.6, "payscope", 0), (88.6, -146.6, "sun_hat", 0),
                         (52.0, -148.4, "toy_windmills", 0), (36.0, -130.0, "bath_chair", 1), (78.0, -124.0, "flip_flops", 0)):
        place(b, key, x, z, y, q)
    for x in (52.0, 66.0, 84.0):
        stamp(b, fx.bench(6.4, wood=PLANK, iron=NAVY), x, -106.6, y)
    for x, z, s, c in ((34.0, -139.0, 1.1, YELLOW), (47.0, -140.4, 0.8, YELLOW), (102.0, -120.0, 1.2, YELLOW), (92.0, -128.6, 0.9, PINK), (56.0, -150.0, 1.0, YELLOW), (90.0, -150.4, 1.1, YELLOW),
                       (-36.0, -149.0, 1.1, YELLOW), (-34.0, -112.0, 0.9, YELLOW), (2.0, -146.0, 1.1, YELLOW), (24.0, -146.0, 1.2, YELLOW), (16.0, -138.0, 0.9, PINK), (-28.0, -146.0, 0.9, PINK),
                       (4.0, -120.0, 0.8, YELLOW), (-112.0, -140.0, 1.2, YELLOW), (-120.0, -148.0, 1.1, YELLOW), (-168.0, -112.0, 1.2, YELLOW), (-170.0, -140.0, 1.1, YELLOW), (-124.0, -98.0, 1.0, YELLOW),
                       (-140.0, -92.0, 0.9, YELLOW), (-118.0, -72.0, 1.1, YELLOW)):
        bush(b, x, y, z, s, c)
    # a windsock, the finger post
    b.cyl([88.0, y + 6.0, -148.0], [0.4, 12.0, 0.4], WHITE)
    arms = [("THE OLD LIGHT", RED, -1), ("BANDSTAND", "#2f9a4a", 1), ("GOLF", "#2f7ae0", 1)]
    b.cyl([-36.4, y + 4.4, -106.8], [0.6, 8.8, 0.6], WHITE)
    for k, (words, c, s) in enumerate(arms):
        on_wall(b, "z+", -106.5, -36.4 + s * 2.6, y + 7.8 - k * 1.5, 5.0, 1.3, 0.2, c, dec=sign_decal(words, c, WHITE, 3.8))
    # the path along the top: stepping from one end of it to the other
    for a, c, za, zb in ((-112.0, -10.4, -108.6, -104.6), (30.6, 106.0, -109.4, -105.4), (-10.0, 30.0, -135.0, -127.0), (30.0, 36.0, -135.0, -109.4)):
        for piece in carve(rect(a, c, za, zb), [rect(BANDSTAND[0] - 10.6, BANDSTAND[0] + 10.6, BANDSTAND[1] - 10.6, BANDSTAND[1] + 10.6)]):
            tiled(b, piece, y, PAVE, "sea_cobble", 9.0)


def _headland_life(b: ArenaArea, rng: random.Random) -> None:
    """On each step of the headland's path, something."""
    # 35: the way to the Light
    y = TOP
    tiled(b, rect(-152.0, -112.0, -108.6, -104.6), y, PAVE, "sea_cobble", 9.0)
    tiled(b, rect(-129.0, -121.0, -104.6, -59.0), y, PAVE, "sea_cobble", 9.0)
    tiled(b, rect(-153.6, -129.0, -79.0, -73.0), y, PAVE, "sea_cobble", 9.0)
    stamp(b, fx.bench(6.4, wood=PLANK, iron=NAVY), -136.0, -84.0, y, 2)
    for x, z, key, q in ((-142.0, -66.0, "payscope", 0), (-118.0, -90.0, "picnic_basket", 0), (-164.0, -118.0, "buoy", 0), (-140.0, -146.0, "deckchair", 0)):
        place(b, key, x, z, y, q)
    # 29: the foghorn
    y = 29.0
    fx_, fz = -160.0, -42.0
    box(b, fx_ - 5.0, fx_ + 5.0, y, y + 5.0, fz - 4.0, fz + 4.0, BRICK, decal="sea_brick")["dw"] = 1
    box(b, fx_ - 5.4, fx_ + 5.4, y + 5.0, y + 5.6, fz - 4.4, fz + 4.4, WHITE)
    b.cyl([fx_, y + 8.0, fz + 1.0], [1.6, 9.0, 1.6], GOLD, r=[math.pi / 2.0, 0.0, 0.0], material="metal", collide=False)
    b.cone([fx_, y + 8.0, fz + 7.0], [5.4, 6.0, 5.4], GOLD, r=[-math.pi / 2.0, 0.0, 0.0], material="metal", collide=False)
    box(b, fx_ - 0.6, fx_ + 0.6, y + 5.6, y + 7.4, fz - 2.0, fz + 2.6, IRON)
    on_wall(b, "x+", fx_ + 5.0, fz, y + 3.0, 6.4, 2.0, 0.16, WHITE, dec=sign_decal("DO NOT SHOUT INTO THE FOGHORN. IT SHOUTS BACK", WHITE, RED, 3.2))
    for x, z, key, q in ((-150.0, -37.0, "payscope", 0), (-136.0, -36.0, "picnic_basket", 0)):
        place(b, key, x, z, y, q)
    for x, z, s in ((-116.0, -34.0, 1.0), (-140.0, -52.0, 1.0), (-170.0, -34.0, 1.1), (-124.0, -54.4, 0.8)):
        bush(b, x, y, z, s, YELLOW)
    # 22: an old boat with flowers in
    y = 22.0
    bx, bz = -158.0, -17.0
    stamp(b, [B(0.0, 0.0, 0.0, 3.4, 0.7, 11.0, NAVY), B(-2.0, 0.7, 0.0, 0.5, 1.9, 11.0, WHITE), B(2.0, 0.7, 0.0, 0.5, 1.9, 11.0, WHITE), B(0.0, 0.7, -5.3, 3.5, 1.9, 0.5, WHITE),
              B(0.0, 0.7, 6.0, 2.4, 2.1, 1.0, WHITE), B(0.0, 0.7, 0.0, 3.5, 1.3, 9.0, "#6a4a30")]
          + [B(0.0, 2.0, -0.2, 3.5, 1.1, 8.4, "#4aa040", dec="sea_blooms", wrap=1)], bx, bz, y, 1)
    for x, z, key, q in ((-150.0, -11.0, "buoy", 0), (-168.0, -24.0, "crab_pot", 0), (-134.0, -13.0, "deckchair", 0), (-116.0, -9.6, "payscope", 0)):
        place(b, key, x, z, y, q)
    bush(b, -170.0, y, -11.0, 1.0, YELLOW)
    bush(b, -118.0, y, -26.6, 0.9, PINK)
    # 15: Mrs Limpet's tea garden: small things on tables under the open sky
    y = 15.0
    for x, z, c in ((-160.0, 0.0, PINK), (-152.0, 8.0, YELLOW), (-137.0, 7.0, MINT)):
        stamp(b, [C(0.0, 0.0, 0.0, 1.8, 0.24, 1.8, WHITE), C(0.0, 0.24, 0.0, 0.4, 2.5, 0.4, WHITE), C(0.0, 2.74, 0.0, 4.0, 0.26, 4.0, c)], x, z, y)
    for x, z, key, yy, q in ((-160.0, 0.0, "cake_stand", y + 3.0, 0), (-152.0, 8.0, "teapot", y + 3.0, 0), (-137.0, 7.0, "teacups", y + 3.0, 0), (-156.4, 0.4, "bistro_chair", y, 3),
                             (-148.4, 8.0, "bistro_chair", y, 3), (-140.4, 7.4, "bistro_chair", y, 1), (-168.0, 6.0, "parasol_turq", y, 0), (-134.0, 0.6, "parasol", y, 0),
                             (-116.6, 9.0, "menu_easel", y, 1)):
        place(b, key, x, z, yy, q)
    # 9 and 5: nets and pots, a boat or two
    y = 9.4
    for x, z in ((-134.0, 20.0), (-130.0, 26.0)):
        box(b, x - 0.2, x + 0.2, y, y + 5.4, z - 0.2, z + 0.2, TIMBER)
    for x, z, key, yy, q in ((-122.0, 18.0, "crab_pot", y, 0), (-120.6, 18.2, "crab_pot", y + 1.9, 0), (-116.0, 26.0, "rope_coil", y, 0), (-174.0, 20.0, "crab_pot", y, 0),
                             (-134.0, 34.0, "oars", 5.0, 0), (-170.0, 36.0, "anchor", 5.0, 0),
                             (-174.0, 41.0, "bollard", 5.0, 0)):
        place(b, key, x, z, yy, q)
    stamp(b, [B(0.0, 0.5, 0.0, 4.0, 0.8, 10.0, TIMBER), B(-2.3, 1.3, 0.0, 0.6, 1.8, 10.0, "#e8f0f0"), B(2.3, 1.3, 0.0, 0.6, 1.8, 10.0, "#e8f0f0"), B(0.0, 1.3, -4.7, 4.0, 1.8, 0.6, "#e8f0f0"),
              B(0.0, 1.3, 5.4, 2.6, 2.0, 1.2, "#e8f0f0"), B(0.0, 2.2, -1.0, 4.0, 0.3, 1.0, PLANK), B(0.0, 0.0, -2.4, 3.0, 0.5, 0.8, TIMBER_D), B(0.0, 0.0, 2.4, 3.0, 0.5, 0.8, TIMBER_D)],
          -142.0, 35.0, 5.0, 1)
    # the ledges by the sea: a way across the channel on stones
    for z in (47.0, 57.0):
        box(b, CHANNEL[0] + 3.0, CHANNEL[1] - 3.0, BED, 0.6, z - 2.2, z + 2.2, ROCK)


# ================================================================ the pier
def _pier_deck(b: ArenaArea, rng: random.Random) -> None:
    """Planks, iron legs with the sea going in and out between them, the
    railing, the lamps; the landing stage down at the side."""
    y = PIER
    for area in (NECK, PHEAD):
        slab(b, area, y, 1.0, PLANK_B)
        tiled(b, area, y, PLANK, "planks", 12.6)
    for x in (6.6, 24.0, 41.4):
        box(b, x - 0.6, x + 0.6, 12.1, 13.0, -13.0, 84.0, TIMBER_D)
    for k in range(5):
        z = 89.0 + k * 13.0
        box(b, PHEAD[0], PHEAD[1], 12.1, 13.0, z - 0.6, z + 0.6, TIMBER_D)
    legs = [(x, z) for x in (6.6, 18.2, 29.8, 41.4) for z in (4.0, 20.0, 36.0, 52.0, 68.0)] + \
           [(x, 89.0 + k * 13.0) for x in (-22.0, -3.2, 15.6, 34.4, 53.2, 72.0) for k in range(5)]
    for x, z in legs:
        bed = shore(x, z)
        b.cyl([x, (bed - 0.2 + 12.1) / 2.0, z], [1.7, 12.3 - bed, 1.7], IRON)
        if z > 48.0:
            b.cyl([x, SEA + 0.9, z], [1.9, 1.5, 1.9], WEED, collide=False)
    # braces, high up between them
    for x in (6.6, 41.4):
        for k in range(4):
            z = 4.0 + k * 16.0
            for s in (-1.0, 1.0):
                b.box([x, 9.6, z + 8.0], [0.4, 0.4, 16.4], IRON_L, r=[s * 0.26, 0.0, 0.0], collide=False)
    for k in range(5):
        x = -22.0 + k * 18.8
        for s in (-1.0, 1.0):
            b.box([x + 9.4, 9.6, 89.0], [19.2, 0.4, 0.4], IRON_L, r=[0.0, 0.0, s * 0.22], collide=False)
            b.box([x + 9.4, 9.6, 141.0], [19.2, 0.4, 0.4], IRON_L, r=[0.0, 0.0, s * 0.22], collide=False)
    # the railing all the way round
    ironwork(b, "z", NECK[0] + 0.3, DECK_Z + 0.8, NECK[3] + 0.6, y)
    ironwork(b, "z", NECK[1] - 0.3, DECK_Z + 0.8, NECK[3] + 0.6, y)
    ironwork(b, "x", PHEAD[2] + 0.3, PHEAD[0], NECK[0], y)
    ironwork(b, "x", PHEAD[2] + 0.3, NECK[1], PHEAD[1], y)
    ironwork(b, "z", PHEAD[0] + 0.3, PHEAD[2] + 0.6, PHEAD[3] - 0.6, y)
    ironwork(b, "z", PHEAD[1] - 0.3, PHEAD[2] + 0.6, PHEAD[3] - 0.6, y, gaps=[(99.4, 106.0)])
    ironwork(b, "x", PHEAD[3] - 0.3, PHEAD[0], PHEAD[1], y)
    for x, z in ((6.4, 14.0), (41.6, 14.0), (6.4, 38.0), (41.6, 38.0), (6.4, 78.0), (41.6, 78.0), (-23.0, 87.0), (71.0, 87.0), (-23.0, 143.0), (22.0, 143.0), (71.0, 143.0)):
        lamp(b, x, z, y, 12.0, colour=RED, arms="z" if abs(x - 24.0) < 20.0 else "x")
    # the landing stage: a stair down the pier's side, a deck just over the water, a boat nobody bails
    x0, x1, z0, z1 = STAGE
    slab(b, rect(PHEAD[1], 82.0, 99.4, 106.0), y, 1.0, PLANK_B)
    ironwork(b, "x", 99.7, PHEAD[1], 82.0, y)
    ironwork(b, "z", 81.7, 100.0, 106.0, y)
    flight(b, "z", 128.0, 106.0, 75.0, 81.4, STAGE_Y, y, PLANK, fill=STAGE_Y, rise=1.2)
    box(b, 81.4, 81.9, STAGE_Y, 14.0, 106.0, 112.0, IRON)
    for k in range(4):
        box(b, 81.4, 81.9, STAGE_Y, 12.0 - k * 2.6, 112.0 + k * 4.0, 116.0 + k * 4.0, IRON)
    slab(b, STAGE, STAGE_Y, 0.8, PLANK_B)
    tiled(b, STAGE, STAGE_Y, PLANK, "planks", 9.0)
    for x in (x0 + 1.0, 84.0, x1 - 1.0):
        for z in (z0 + 1.0, 127.0, z1 - 1.0):
            b.cyl([x, (BED + 1.6) / 2.0, z], [1.5, 1.6 - BED, 1.5], IRON)
    for z in (114.0, 134.0):
        place(b, "bollard", x1 - 1.4, z, STAGE_Y)
    ironwork(b, "x", z0 + 0.2, 82.4, x1, STAGE_Y)
    # (steps from it down into the shallows)
    for k in range(3):
        box(b, 84.0, 91.0, BED, STAGE_Y - 1.6 * (k + 1) + 0.4, z1 + k * 1.6, z1 + (k + 1) * 1.6, PLANK_B)
    stamp(b, [B(0.0, -0.8, 0.0, 5.0, 1.0, 12.0, RED), B(-2.8, 0.2, 0.0, 0.8, 1.8, 12.0, WHITE), B(2.8, 0.2, 0.0, 0.8, 1.8, 12.0, WHITE), B(0.0, 0.2, -5.6, 4.8, 1.8, 0.8, WHITE),
              B(0.0, 0.2, 6.6, 3.4, 2.2, 1.6, WHITE), B(0.0, 1.2, -1.6, 4.8, 0.3, 1.2, PLANK), B(0.0, 1.2, 2.4, 4.8, 0.3, 1.2, PLANK), B(0.0, 0.2, -4.2, 2.4, 1.6, 1.6, NAVY)],
          99.4, 128.0, SEA)
    on_wall(b, "x+", 81.9, 116.0, STAGE_Y + 5.4, 7.0, 2.0, 0.2, WHITE, dec=sign_decal("BOAT TRIPS (IT LEAKS)", WHITE, NAVY, 3.6))
    for x, z, key, q in ((86.0, 113.4, "crab_pot", 0), (90.0, 118.4, "buoy", 0), (84.6, 140.0, "life_jackets", 3), (90.6, 140.6, "oars", 0), (77.0, 141.6, "wine_barrel", 0)):
        place(b, key, x, z, STAGE_Y, q)
    room(b, "the landing stage", STAGE, STAGE_Y, STAGE_Y + 6.0, (86.0, STAGE_Y, 128.0))


def _arcade(b: ArenaArea) -> None:
    """The arcade: a hall of bulbs, carpet and hope."""
    x0, x1, z0, z1 = HALL
    f, c = 14.5, 28.0
    first = len(b.parts)
    ix0, ix1, iz0, iz1 = x0 + T, x1 - T, z0 + T, z1 - T
    slab(b, rect(ix0, ix1, iz0, iz1), f, f - PIER, TIMBER)
    ends = [(18.0, 30.0, f, 25.0)]
    sides = [(8.0, 15.0, 18.6, 25.0), (22.6, 29.4, f, 24.0), (37.0, 44.0, 18.6, 25.0)]
    col = "#fff0c8"
    openings(b, "x", z0 + T / 2.0, T, ix0, ix1, PIER, c, col, ends)
    openings(b, "x", z1 - T / 2.0, T, ix0, ix1, PIER, c, col, ends)
    for at, out in ((x0 + T / 2.0, -1), (x1 - T / 2.0, 1)):
        openings(b, "z", at, T, z0, z1, PIER, c, col, sides)
        _windows(b, "z", at, sides, out, (f,), RED)
        for a, d in ((22.6, 29.4),):
            box(b, at - T / 2.0, at + T / 2.0, PIER, f, a, d, WHITE)
    for z in (z0, z1 - T):
        box(b, 18.0, 30.0, PIER, f, z, z + T, WHITE)
    for at, s in ((z0, -1.0), (z1, 1.0)):
        fc = "z-" if s < 0 else "z+"
        for x in (14.4, 33.6):
            box(b, x - 1.0, x + 1.0, PIER, 30.6, at - 0.8 if s < 0 else at, at if s < 0 else at + 0.8, RED)
            b.sphere([x, 31.6, at + s * 0.4], [2.2, 2.2, 2.2], GOLD, material="metal", collide=False)
        trim(b, "x", at - s * T / 2.0, T, 18.0, 30.0, f, 25.0, RED, width=0.8, proud=0.4)
        box(b, 13.0, 35.0, 28.0, 33.4, at - 0.6 if s < 0 else at - 0.6, at + 0.6, "#7a2ac0")
        box(b, 15.0, 33.0, 33.4, 35.0, at - 0.5, at + 0.5, "#7a2ac0")
        letters(b, 24.0, 30.7, at + s * 0.6, "ARCADE", 3.8, "#7a2ac0", YELLOW, fc)
    # the roof: a barrel of steps, a little dome at the crossing
    slab(b, rect(x0 - 0.8, x1 + 0.8, z0 + 0.6, z1 - 0.6), c + 0.6, 0.6, WHITE)
    for k, (w, h) in enumerate(((13.2, 1.8), (11.8, 1.6), (9.6, 1.4), (6.6, 1.1))):
        base = c + 0.6 + (0.0, 1.8, 3.4, 4.8)[k]
        box(b, 24.0 - w, 24.0 + w, base, base + h, z0 + 0.7, z1 - 0.7, (TURQ, TURQ_DARK)[k % 2])
    b.cyl([24.0, c + 7.6, 26.0], [9.0, 2.0, 9.0], WHITE)
    b.add("hemi", [24.0, c + 11.0, 26.0], [9.0, 5.0, 9.0], RED)
    b.cyl([24.0, c + 15.8, 26.0], [0.4, 5.4, 0.4], GOLD, material="metal", collide=False)
    interior(b, rect(ix0, ix1, iz0, iz1), f, c, "#5a2a9a", holes={"z-": [(18.0, 30.0, f - 1.0, 25.0)], "z+": [(18.0, 30.0, f - 1.0, 25.0)],
                                                                 "x-": [(a, d, lo - (1.0 if lo == f else 0.0), hi) for a, d, lo, hi in sides],
                                                                 "x+": [(a, d, lo - (1.0 if lo == f else 0.0), hi) for a, d, lo, hi in sides]})
    tiled(b, rect(ix0, ix1, iz0, iz1), f, "#c02a6a", "sea_carpet", 7.6)
    for z in (12.0, 20.4, 31.6, 40.0):
        _strip(b, 14.0, 34.0, z, c, ("#ff6ad0", "#6affe8", "#ffe86a", "#ff6ad0")[int(z) % 4], 0.6)
    dress(b, first, ("#fff0c8",), "sea_boards")
    # the penny falls: two big cabinets back to back down the middle, glass all round (their shelves are the script's)
    for cz in (15.0, 37.0):
        box(b, 19.6, 28.4, f, f + 3.0, cz - 3.4, cz + 3.4, RED)
        box(b, 19.4, 28.6, f + 3.0, f + 3.3, cz - 3.6, cz + 3.6, GOLD)
        for a, d, za, zb in ((19.7, 28.3, cz - 3.3, cz - 3.2), (19.7, 28.3, cz + 3.2, cz + 3.3), (19.7, 19.8, cz - 3.2, cz + 3.2), (28.2, 28.3, cz - 3.2, cz + 3.2)):
            box(b, a, d, f + 3.3, f + 7.4, za, zb, GLASS, material="glass", alpha=0.22)
        box(b, 21.6, 26.4, f + 3.3, f + 7.4, cz - 1.0, cz + 1.0, "#3a1a6a")
        box(b, 19.4, 28.6, f + 7.4, f + 9.6, cz - 3.6, cz + 3.6, YELLOW)
        for s in (-1.0, 1.0):
            on_wall(b, "z+" if s > 0 else "z-", cz + s * 3.6, 24.0, f + 8.5, 8.6, 1.8, 0.1, YELLOW, dec=sign_decal("PENNY FALLS (THEY DON'T)", YELLOW, RED, 4.8), collide=False)
        box(b, 20.4, 27.6, f + 9.6, f + 9.9, cz - 2.6, cz + 2.6, "#fff0a0", material="neon")
    # the change booth and the prizes
    stamp(b, [B(0.0, 0.0, 0.0, 6.0, 3.2, 3.6, TURQ), B(0.0, 3.2, 0.0, 6.4, 0.3, 4.0, GOLD), B(0.0, 3.5, 0.0, 5.8, 4.4, 3.2, GLASS, m="glass", a=0.3), B(0.0, 7.9, 0.0, 6.6, 1.4, 4.2, RED, dec=sign_decal("CHANGE", RED, YELLOW, 4.6))],
          34.0, 7.4, f, 3)
    stamp(b, fx.shelf_unit(9.0, 3, d=2.0, colour=PINK, gap=3.0, metal=False), 13.4, 9.4, f, 1)
    tops = fx.shelf_tops(3, 3.0)
    for k, (z, lv, key) in enumerate(((7.0, 0, "teddy_bear"), (10.6, 0, "rubber_duck"), (8.0, 1, "china_gull"), (11.6, 1, "rubber_duck"), (9.6, 2, "beach_ball"))):
        place(b, key, 13.4, z, f + tops[lv], 1)
    # the machines, round the walls
    for x, z, key, q in ((13.6, 18.0, "penny_slot", 1), (13.6, 20.8, "penny_slot", 1), (13.6, 32.4, "penny_slot", 1), (13.6, 35.2, "penny_slot", 1), (34.4, 18.4, "penny_slot", 3),
                         (34.4, 21.0, "penny_slot", 3), (34.4, 32.0, "penny_slot", 3), (34.4, 34.6, "penny_slot", 3), (14.0, 40.0, "grabber", 1), (14.0, 43.4, "grabber", 1),
                         (34.0, 39.6, "grabber", 3), (34.0, 43.0, "grabber", 3), (33.6, 14.6, "fortune", 3), (16.4, 45.0, "gumball_machine", 0), (31.6, 45.0, "bin", 0),
                         (17.0, 24.0, "bar_stool", 0)):
        place(b, key, x, z, f, q)
    room(b, "the arcade", rect(ix0, ix1, iz0, iz1), f, f + 8.0, (24.0, f, 23.0))


def _carousel(b: ArenaArea) -> None:
    cx, cz = CAROUSEL
    y = PIER
    _round(b, cx, cz, 12.0, y, y + 0.6, RED, rows=9)
    _round(b, cx, cz, 11.2, y + 0.6, y + 1.2, CREAM, rows=9)
    b.cyl([cx, y + 6.2, cz], [6.4, 10.0, 6.4], "#ffe8f0", decal="sea_pink")["dw"] = 1
    b.cyl([cx, y + 2.0, cz], [7.4, 1.6, 7.4], GOLD)
    b.cyl([cx, y + 10.8, cz], [7.4, 0.8, 7.4], GOLD)
    b.cyl([cx, y + 12.0, cz], [24.4, 1.8, 24.4], WHITE, decal="sea_red")["dw"] = 1
    b.cone([cx, y + 15.7, cz], [23.8, 5.8, 23.8], RED)
    b.cone([cx, y + 17.4, cz], [13.0, 3.2, 13.0], WHITE, collide=False)
    b.sphere([cx, y + 19.4, cz], [1.4, 1.4, 1.4], GOLD, material="metal", collide=False)
    for x, z, key, q in ((9.0, 58.0, "candy_floss", 0), (38.6, 74.6, "sun_hat", 0), (38.8, 56.4, "postcard_rack", 0)):
        place(b, key, x, z, y, q)
    room(b, "the carousel", rect(cx - 11.0, cx + 11.0, cz - 11.0, cz + 11.0), y, y + 8.0, (cx, y + 1.2, cz + 8.0))


def _ghost_train(b: ArenaArea) -> None:
    """The Haunted Haddock: a ghost train you can walk (the train is not
    running: there is a ghost on the line)."""
    x0, x1, z0, z1 = GHOST
    f, c = 14.4, 26.0
    first = len(b.parts)
    ix0, ix1, iz0, iz1 = x0 + T, x1 - T, z0 + T, z1 - T
    night = "#2c1a4c"
    slab(b, rect(ix0, ix1, iz0, iz1), f, f - PIER, "#1c1430")
    doors = [(95.6, 102.4, f, 23.0), (129.6, 136.4, f, 23.0)]
    openings(b, "z", x1 - T / 2.0, T, z0, z1, PIER, 30.0, "#6a3ab0", doors)
    openings(b, "z", x0 + T / 2.0, T, z0, z1, PIER, c + 0.6, "#5a2f98", [])
    openings(b, "x", z0 + T / 2.0, T, ix0, ix1, PIER, c + 0.6, "#5a2f98", [])
    openings(b, "x", z1 - T / 2.0, T, ix0, ix1, PIER, c + 0.6, "#5a2f98", [])
    for a, d in ((95.6, 102.4), (129.6, 136.4)):
        box(b, x1 - T, x1, PIER, f, a, d, YELLOW)
    slab(b, rect(ix0, ix1, iz0, iz1), c + 0.6, 0.6, "#241640")
    for k in range(4):
        box(b, x0 - 0.6 + k * 2.4, x1 - T, c + 0.6 + k * 1.4, c + 2.0 + k * 1.4, z0 - 0.6 + k * 2.4, z1 + 0.6 - k * 2.4, ("#3a7a5a", "#2f6a4c")[k % 2])
    # its front: a haddock with something on its mind, 24 across, over both doors
    at = x1
    on_wall(b, "x+", at, 116.0, 21.0, 24.0, 13.0, 0.6, "#58c8b0")
    on_wall(b, "x+", at, 104.0, 21.0, 4.6, 9.0, 0.5, "#48b09a")
    on_wall(b, "x+", at, 130.4 - 1.6, 21.6, 5.0, 14.0, 0.4, "#48b09a")
    on_wall(b, "x+", at, 116.0, 29.6, 14.0, 4.4, 0.5, "#48b09a")
    for z in (111.4, 119.0):
        on_wall(b, "x+", at + 0.6, z, 23.6, 5.0, 5.0, 0.4, WHITE)
        on_wall(b, "x+", at + 1.0, z + 0.5, 23.2, 2.2, 2.6, 0.2, "#c82020", material="neon", collide=False)
    on_wall(b, "x+", at + 0.6, 115.2, 17.8, 15.0, 3.4, 0.3, "#2a0a20")
    for k in range(8):
        on_wall(b, "x+", at + 0.9, 108.9 + k * 1.8, 18.9 if k % 2 else 16.8, 1.0, 1.3, 0.2, WHITE, collide=False)
    box(b, x1 - 0.8, x1 + 0.2, 30.0, 35.6, 99.0, 133.0, "#2a1048")
    for z, words in ((125.0, "HAUNTED"), (107.0, "HADDOCK")):
        on_wall(b, "x+", x1 + 0.2, z, 32.9, 16.0, 3.6, 0.2, "#2a1048", dec=sign_decal(words, "#2a1048", "#8affa0", 4.4))
    for a, d in ((95.6, 102.4), (129.6, 136.4)):
        trim(b, "z", x1 - T / 2.0, T, a, d, f, 23.0, "#8affa0", width=0.6, proud=0.7)
    # inside: four bays, a wall between each two with a way round one end of it
    interior(b, rect(ix0, ix1, iz0, iz1), f, c, night, holes={"x+": [(a, d, lo - 1.0, hi) for a, d, lo, hi in doors]})
    for k, z in enumerate((104.0, 116.0, 128.0)):
        lo, hi = (ix0, ix1 - 7.0) if k % 2 else (ix0 + 7.0, ix1)
        openings(b, "x", z, P, lo, hi, f, c, "#4a2a7c", [])
    for piece, colour in ((rect(ix0, ix1, iz0, 103.7), "#6a5a9a"), (rect(ix0, ix1, 104.3, 115.7), "#3a7a8a"), (rect(ix0, ix1, 116.3, 127.7), "#5a7a4a"), (rect(ix0, ix1, 128.3, iz1), "#8a4a6a")):
        tiled(b, piece, f, colour, "sea_cobble", 7.0)
    dress(b, first, ("#6a3ab0", "#5a2f98"), "sea_boards")
    # what somebody painted on the walls, in the sort of paint that glows
    for facing, at_, u, w, dec in (("x+", ix0 + PAINT, 98.4, 9.0, "sea_spook1"), ("x+", ix0 + PAINT, 122.0, 10.0, "sea_spook2"), ("x+", ix0 + PAINT, 133.6, 9.4, "sea_spook1"),
                                   ("z-", 103.7, -11.0, 10.6, "sea_spook2"), ("z+", 104.3, -10.6, 10.6, "sea_spook1"), ("z-", 115.7, -18.0, 11.0, "sea_spook2"), ("z+", 116.3, -17.4, 11.0, "sea_ghoul"),
                                   ("z-", 127.7, -10.6, 10.6, "sea_spook1"), ("z+", 128.3, -10.6, 10.6, "sea_spook2"), ("z+", iz0 + PAINT, -9.4, 8.4, "sea_ghoul"), ("z-", iz1 - PAINT, -15.0, 11.0, "sea_spook1"),
                                   ("x-", ix1 - PAINT, 110.0, 9.0, "sea_spook2"), ("x-", ix1 - PAINT, 121.6, 9.0, "sea_spook1")):
        on_wall(b, facing, at_, u, f + 6.0, w, 8.0, 0.1, WHITE, dec=dec, **({} if dec == "sea_ghoul" else {"alpha": -1.0}))
    # rails that go nowhere now, the car they left at the door
    for z in (97.8, 100.2):
        box(b, ix0 + 3.0, x1 - T - 0.02, f + 0.05, f + 0.25, z - 0.12, z + 0.12, STEEL)
        box(b, x1 + 0.02, x1 + 4.0, PIER, PIER + 0.2, z - 0.12, z + 0.12, STEEL)
    stamp(b, [B(0.0, 0.5, 0.0, 4.4, 1.6, 6.4, "#c82a4a"), B(0.0, 2.1, -2.4, 4.4, 3.0, 1.2, "#c82a4a"), B(-2.0, 2.1, 0.6, 0.4, 1.4, 5.0, "#c82a4a"), B(2.0, 2.1, 0.6, 0.4, 1.4, 5.0, "#c82a4a"),
              B(0.0, 2.1, 3.0, 4.4, 1.6, 0.6, "#c82a4a", dec="sea_ghoul"), B(0.0, 0.0, 0.0, 3.6, 0.5, 5.0, "#2a2a30"), B(0.0, 2.1, -0.6, 3.6, 0.8, 2.4, "#2a2a30")], -9.0, 99.0 + 0.0, f, 1)
    glow = (("#8aff6a", 98.0), ("#5ae8ff", 110.0), ("#b0ff5a", 122.0), ("#ff6ab8", 133.6))
    for colour, z in glow:
        _strip(b, ix0 + 2.0, ix1 - 2.0, z, c, colour, 0.8)
        for x in (ix0 + PAINT, ):
            on_wall(b, "x+", x, z, f + 0.7, 6.0, 0.3, 0.12, colour, material="neon", collide=False)
    # bay one: the chip shop after closing.  Two: the deep.  Three: where deckchairs go.  Four: what the gulls became.
    stamp(b, [B(0.0, 0.0, 0.0, 9.0, 3.2, 2.4, "#3a5a5a"), B(0.0, 3.2, 0.0, 9.4, 0.3, 2.8, "#6a8a8a"), B(0.0, 7.4, -0.8, 9.0, 1.6, 0.3, "#1a1a22", dec=sign_decal("LAST ORDERS", "#1a1a22", "#8aff6a", 5.6)),
              B(-4.2, 3.5, -0.8, 0.4, 5.6, 0.4, "#6a8a8a"), B(4.2, 3.5, -0.8, 0.4, 5.6, 0.4, "#6a8a8a")], -18.0, 95.4, f)
    box(b, ix0 + 0.4, ix0 + 3.6, f, f + 4.6, 106.6, 113.6, "#7a3ac0")                # something large, asleep
    box(b, ix0 + 0.8, ix0 + 3.0, f + 4.6, f + 7.4, 107.8, 112.4, "#8a4ad0")
    for k, (x, z, h) in enumerate(((-19.4, 106.0, 2.0), (-18.0, 113.8, 2.8), (-16.0, 107.2, 1.2), (-15.4, 113.0, 1.6))):
        box(b, x - 1.0, x + 1.0, f, f + h, z - 0.9, z + 0.9, "#8a4ad0")
    for x, z in ((-22.0, 119.0), (-18.0, 124.6), (-14.0, 118.6), (-10.0, 124.6)):
        stamp(b, [B(0.0, 0.0, 0.0, 2.8, 3.6, 0.7, "#8a8a92", dec=sign_decal("RIP DECKCHAIR", "#8a8a92", "#2a2a34", 0.8)), B(0.0, 0.0, 1.8, 2.8, 0.4, 3.0, "#5a4a3a")], x, z, f)
    for x, z, key, q in ((-14.6, 95.6, "chip_cone", 0), (-22.6, 101.6, "yorick_skull", 1), (-7.0, 112.4, "treasure_chest", 0), (-12.0, 106.0, "aquarium_diver", 0), (-20.6, 121.4, "deckchair", 1),
                         (-22.0, 131.0, "china_gull", 1), (-14.0, 130.4, "fortune", 0), (-22.6, 136.6, "jack_o_lantern", 1), (-9.0, 137.0, "stage_lantern", 0)):
        place(b, key, x, z, f, q)
    place(b, "chip_cone", -18.6, 95.4, f + 3.5)
    room(b, "the ghost train", rect(ix0, ix1, iz0, iz1), f, f + 8.0, (-8.0, f, 109.6))


def _theatre(b: ArenaArea) -> None:
    """The end-of-the-pier theatre: a foyer, the stalls, a stage whose back
    wall opens on the real sea."""
    x0, x1, z0, z1 = THEATRE
    f, c = 14.5, 31.0
    ix0, ix1, iz0, iz1 = x0 + T, x1 - T, z0 + T, z1 - T
    stage_y, pros = 17.3, 122.0
    slab(b, rect(ix0, ix1, iz0, iz1), f, f - PIER, TIMBER)
    front = [(15.0, 29.0, f, 24.0)]
    sea = [(13.0, 31.0, 19.4, 29.0)]
    walls = "#e8584a"
    first = len(b.parts)
    side = [(126.0, 132.0, f, 23.6)]
    openings(b, "x", z0 + T / 2.0, T, ix0, ix1, PIER, c, walls, front)
    openings(b, "x", z1 - T / 2.0, T, ix0, ix1, PIER, c, walls, sea)
    openings(b, "z", x0 + T / 2.0, T, z0, z1, PIER, c, walls, side)
    openings(b, "z", x1 - T / 2.0, T, z0, z1, PIER, c, walls, side)
    box(b, 15.0, 29.0, PIER, f, z0, z0 + T, WHITE)
    for x in (x0, x1 - T):
        box(b, x, x + T, PIER, f, 126.0, 132.0, WHITE)
    trim(b, "x", z0 + T / 2.0, T, 15.0, 29.0, f, 24.0, GILT, width=0.8, proud=0.4)
    trim(b, "x", z1 - T / 2.0, T, 13.0, 31.0, 19.4, 29.0, GILT, width=0.8, proud=0.3)
    for x in (x0 + T / 2.0, x1 - T / 2.0):
        trim(b, "z", x, T, 126.0, 132.0, f, 23.6, GILT, width=0.6, proud=0.3)
    # the front: columns, a gable with its name, towers at the corners
    for x in (7.4, 12.4, 31.6, 36.6):
        b.cyl([x, (PIER + 27.0) / 2.0, z0 - 0.9], [1.6, 27.0 - PIER, 1.6], CREAM)
    box(b, x0 - 0.4, x1 + 0.4, 27.0, 28.4, z0 - 2.0, z0, CREAM)
    for k in range(4):
        box(b, 9.0 + k * 3.4, 35.0 - k * 3.4, 28.4 + k * 1.9, 30.3 + k * 1.9, z0 - 1.6, z0 + 0.4, CREAM)
    letters(b, 22.0, 30.2, z0 - 1.6, "THEATRE", 2.8, RED, WHITE, "z-")
    for x in (x0 + 3.0, x1 - 3.0):
        box(b, x - 3.4, x + 3.4, 31.6, 37.0, z0 - 0.4, z0 + 6.4, walls)
        box(b, x - 4.0, x + 4.0, 37.0, 37.8, z0 - 1.0, z0 + 7.0, CREAM)
        b.add("hemi", [x, 40.4, z0 + 3.0], [7.0, 5.2, 7.0], TURQ)
        b.cyl([x, 43.8, z0 + 3.0], [0.3, 2.4, 0.3], GOLD, material="metal", collide=False)
    slab(b, rect(x0 - 0.5, x1 + 0.5, z0, z1 + 0.5), c + 0.6, 0.6, WHITE)
    for k in range(4):
        box(b, x0 + 1.0 + k * 3.6, x1 - 1.0 - k * 3.6, c + 0.6 + k * 1.5, c + 2.1 + k * 1.5, z0 + 7.2 + k * 0.6, z1 - 0.6 - k * 0.6, (TURQ, TURQ_DARK)[k % 2])
    interior(b, rect(ix0, ix1, iz0, iz1), f, c, "#7a2438",
             holes={"z-": [(15.0, 29.0, f - 1.0, 24.0)], "z+": [(13.0, 31.0, 19.4, 29.0)], "x-": [(126.0, 132.0, f - 1.0, 23.6)], "x+": [(126.0, 132.0, f - 1.0, 23.6)]})
    dress(b, first, (walls,), "sea_boards")
    # the foyer
    tiled(b, rect(ix0, ix1, iz0, 105.4), f, "#c8283a", "sea_carpet", 7.0)
    openings(b, "x", 105.7, P, ix0, ix1, f, c, "#8a2c40", [(5.8, 11.4, f, 23.4), (32.6, 38.2, f, 23.4)])
    for a, d in ((5.8, 11.4), (32.6, 38.2)):
        trim(b, "x", 105.7, P, a, d, f, 23.4, GILT, width=0.4)
    stamp(b, [B(0.0, 0.0, 0.0, 9.0, 3.2, 2.2, "#7a2438"), B(0.0, 3.2, 0.0, 9.6, 0.3, 2.8, GILT), B(0.0, 0.5, 1.13, 8.0, 2.0, 0.1, GILT, dec="sea_pink")], 22.0, 103.8, f, 2)
    on_wall(b, "z-", 105.4 - PAINT, 22.0, f + 7.6, 9.0, 3.4, 0.2, GILT, dec=sign_decal("TONIGHT: ANYBODY", GILT, NAVY, 2.8))
    _strip(b, 8.0, 36.0, 101.4, c, "#fff0c0", 0.6)
    # the stalls: rows going up toward the back, an aisle down either side
    tiled(b, rect(ix0, ix1, 106.0, pros), f, "#a8283a", "sea_carpet", 7.0)
    for k in range(4):
        za, zb = 116.6 - k * 3.4, 120.0 - k * 3.4
        top = f + 0.1 + k * 1.0
        if k:
            box(b, 12.4, 31.6, f, top, za, zb, "#5a1a2a")
        for n in range(6):
            x = 14.2 + n * 3.12
            box(b, x - 1.3, x + 1.3, top, top + 1.5, za + 1.2, zb - 0.3, "#d83a50")
            box(b, x - 1.3, x + 1.3, top + 1.5, top + 3.6, za + 0.5, za + 1.2, "#d83a50")
    # the stage: boards, the arch, curtains (the swags are the script's), wings with steps
    box(b, ix0 + 6.0, ix1 - 6.0, f, stage_y, pros, iz1, TIMBER_D)
    tiled(b, rect(ix0 + 6.0, ix1 - 6.0, pros, iz1), stage_y, "#c89a66", "planks", 8.0)
    for s, x in ((-1.0, ix0), (1.0, ix1)):
        a, d = (x, x + 6.0) if s < 0 else (x - 6.0, x)
        flight(b, "z", 126.6, 130.6, a, d, f, stage_y, "#6a4a34", fill=f, rise=1.0)
        box(b, a, d, f, stage_y, 130.6, iz1, TIMBER_D)
        openings(b, "x", pros + 0.3, P, a, d, f, c, "#8a2c40", [(a + 0.3, d - 0.3, f, 23.0)])
    for a, d in ((ix0 + 6.0, ix0 + 8.4), (ix1 - 8.4, ix1 - 6.0)):
        box(b, a, d, stage_y, c, pros, pros + 1.4, GILT, decal="sea_rose")
        box(b, a + (0.0 if a < 20.0 else -1.6), d + (1.6 if a < 20.0 else 0.0), stage_y, 27.6, pros + 1.4, pros + 2.4, "#c8283a", decal="sea_red")
    box(b, ix0 + 8.4, ix1 - 8.4, 27.6, c, pros, pros + 1.4, GILT)
    on_wall(b, "z-", pros, 22.0, 29.3, 8.0, 2.8, 0.3, WHITE, dec="sea_portrait")
    # the set: cardboard waves, a cardboard boat, and past them the real thing
    for k, z in enumerate((127.6, 130.0)):
        for n in range(5):
            x = 14.0 + n * 4.0 + (k * 2.0)
            if x < 31.0:
                box(b, x - 1.9, x + 1.9, stage_y, stage_y + 1.7 - (n % 2) * 0.4, z - 0.12, z + 0.12, (WATER_D, WATER)[k])
    stamp(b, [B(0.0, 1.0, 0.0, 7.0, 1.8, 0.3, "#a84a2a"), B(0.0, 2.8, 0.0, 0.3, 5.6, 0.3, TIMBER), B(1.7, 3.4, 0.0, 3.0, 4.0, 0.2, WHITE, dec="sea_red"), B(0.0, 0.0, 0.5, 5.0, 1.0, 0.3, TIMBER)], 22.0, 128.8, stage_y)
    for x, z, key, y, q in ((8.0, 101.0, "gumball_machine", f, 0), (35.4, 100.4, "menu_easel", f, 0), (20.0, 103.8, "chip_cone", f + 3.5, 0), (24.6, 103.8, "prop_crown", f + 3.5, 0),
                            (18.0, 125.4, "fortune", stage_y, 2), (27.4, 125.6, "stage_lantern", stage_y, 2), (30.0, 133.0, "surfboard", stage_y, 2), (14.0, 133.0, "aquarium_diver", stage_y, 2),
                            (7.4, 133.4, "dress_form", stage_y, 1), (36.8, 133.4, "makeup_case", stage_y, 3), (7.2, 124.6, "top_hat", f, 0), (36.8, 116.0, "stage_lantern", f, 0), (20.44, 118.3, "bouquet", f + 1.6, 0)):
        place(b, key, x, z, y, q)
    _strip(b, 8.0, 36.0, 112.0, c, "#fff0c0", 0.6)
    _strip(b, 13.0, 31.0, 125.0, c, "#ffffff", 0.6)
    room(b, "the theatre", rect(ix0, ix1, iz0, pros), f, f + 8.0, (8.6, f, 114.0))
    room(b, "the stage", rect(ix0, ix1, pros, iz1), f, f + 11.0, (22.0, stage_y, 125.4))


SLIDE: List[Tuple[float, float, float]] = []      # the middle of the slide, top to bottom, for the script


def _helter_skelter(b: ArenaArea) -> None:
    """The helter-skelter: a stair up the inside, a slide down the outside
    (you can run down it; on a mat it is quicker)."""
    cx, cz = SKELTER
    f, top, h, t, w = 14.5, 36.1, 8.0, 0.8, 5.0
    x0, x1, z0, z1 = cx - h, cx + h, cz - h, cz + h
    slab(b, rect(x0 + t, x1 - t, z0 + t, z1 - t), f, f - PIER, TIMBER)
    bands = [(PIER, 18.0, YELLOW), (18.0, 22.0, RED), (22.0, 26.0, YELLOW), (26.0, 30.0, RED), (30.0, 34.0, YELLOW), (34.0, 38.6, RED)]
    door = [(cx - 3.0, cx + 3.0, f, 23.4)]
    peeps = [(cx - 1.0, cx + 1.0, 27.0, 31.0)]
    # (the top of the tower is open to the slide on its east side)
    _banded(b, "x", z1 - t / 2.0, t, x0 + t, x1 - t, bands, door + peeps)
    _banded(b, "x", z0 + t / 2.0, t, x0 + t, x1 - t, bands, peeps)
    _banded(b, "z", x0 + t / 2.0, t, z0, z1, bands, [(cz - 1.0, cz + 1.0, 23.0, 27.0)])
    _banded(b, "z", x1 - t / 2.0, t, z0, z1, bands, [(cz - 1.0, cz + 1.0, 23.0, 27.0), (z0 + t + 0.1, z0 + t + 5.6, top, 47.0)])
    box(b, cx - 3.0, cx + 3.0, PIER, f, z1 - t, z1, WHITE)
    trim(b, "x", z1 - t / 2.0, t, cx - 3.0, cx + 3.0, f, 23.4, NAVY, width=0.6, proud=0.3)
    ix0, ix1, iz0, iz1 = x0 + t, x1 - t, z0 + t, z1 - t
    rise = (top - f) / 6.0
    legs = [("x", ix1 - w, ix0 + w, iz1 - w, iz1), ("z", iz1 - w, iz0 + w, ix0, ix0 + w), ("x", ix0 + w, ix1 - w, iz0, iz0 + w), ("z", iz0 + w, iz1 - w, ix1 - w, ix1),
            ("x", ix1 - w, ix0 + w, iz1 - w, iz1), ("z", iz1 - w, iz0 + w, ix0, ix0 + w)]
    corners = [rect(ix0, ix0 + w, iz1 - w, iz1), rect(ix0, ix0 + w, iz0, iz0 + w), rect(ix1 - w, ix1, iz0, iz0 + w), rect(ix1 - w, ix1, iz1 - w, iz1), rect(ix0, ix0 + w, iz1 - w, iz1), None]
    for k, (axis, near, far, lo, hi) in enumerate(legs):
        ya, n = f + k * rise, 3
        for s in range(n):
            a, c = near + (far - near) * s / n, near + (far - near) * (s + 1) / n
            tt = ya + rise * (s + 1) / n
            if axis == "x":
                box(b, min(a, c), max(a, c), f if k == 0 else tt - 1.2, tt, lo, hi, (WHITE, SKYB)[s % 2])
            else:
                box(b, lo, hi, tt - 1.2, tt, min(a, c), max(a, c), (WHITE, SKYB)[s % 2])
        if corners[k]:
            box(b, corners[k][0], corners[k][1], ya + rise - 1.0, ya + rise, corners[k][2], corners[k][3], YELLOW)
    # the top: a floor over what the last flights leave, a gap in the wall to the slide, the hat
    for piece in carve(rect(ix0, ix1, iz0, iz1), [rect(ix0, ix1, iz1 - w, iz1), rect(ix0, ix0 + w, iz0 + w, iz1 - w)]):
        slab(b, piece, top, 1.0, SKYB)
    ironwork(b, "x", iz1 - w - 0.2, ix0 + w + 0.2, ix1, top)
    ironwork(b, "z", ix0 + w + 0.2, iz0 + w + 0.4, iz1 - w - 0.4, top)
    for x, z in ((x0 + 0.4, z0 + 0.4), (x1 - 0.4, z0 + 0.4), (x0 + 0.4, z1 - 0.4), (x1 - 0.4, z1 - 0.4)):
        box(b, x - 0.4, x + 0.4, 38.6, 47.0, z - 0.4, z + 0.4, WHITE)
    box(b, x0 - 1.4, x1 + 1.4, 47.0, 48.0, z0 - 1.4, z1 + 1.4, WHITE)
    b.cone([cx, 54.0, cz], [19.0, 12.0, 19.0], RED, collide=False)
    b.cone([cx, 57.2, cz], [9.6, 6.0, 9.6], YELLOW, collide=False)
    b.sphere([cx, 60.4, cz], [1.6, 1.6, 1.6], GOLD, material="metal", collide=False)
    b.cyl([cx, 62.8, cz], [0.3, 4.4, 0.3], GOLD, material="metal", collide=False)
    # the slide: once round, side by side, a lip on the outside
    s = 5.4
    ring = [("z", x1, z0 - 0.0, z1, 1.0), ("x", z1, x1, x0, 1.0), ("z", x0, z1, z0, -1.0), ("x", z0, x0, x1, -1.0)]
    n = 8
    drop = (top - 0.3 - (PIER + 0.4)) / (4 * (n + 1) - 1)
    y = top - 0.3
    del SLIDE[:]
    for k, (axis, at, a0, a1, out) in enumerate(ring):
        lo, hi = (at, at + s) if out > 0 else (at - s, at)
        for q in range(n):
            a, c = a0 + (a1 - a0) * q / n, a0 + (a1 - a0) * (q + 1) / n
            low = max(PIER, y - 1.3)
            lip = (hi - 0.5, hi) if out > 0 else (lo, lo + 0.5)
            colour = (SKYB, "#5ab4ea")[(k * (n + 1) + q) % 2]
            if axis == "z":
                box(b, lo, hi, low, y, min(a, c), max(a, c), colour)
                box(b, lip[0], lip[1], y, y + 1.9, min(a, c), max(a, c), YELLOW)
                SLIDE.append(((lo + hi) / 2.0, y, (a + c) / 2.0))
            else:
                box(b, min(a, c), max(a, c), low, y, lo, hi, colour)
                box(b, min(a, c), max(a, c), y, y + 1.9, lip[0], lip[1], YELLOW)
                SLIDE.append(((a + c) / 2.0, y, (lo + hi) / 2.0))
            y -= drop
        if k < 3:                                           # the corner
            ex = (x1, x1 + s) if k == 0 else (x0 - s, x0)
            ez = (z1, z1 + s) if k in (0, 1) else (z0 - s, z0)
            box(b, ex[0], ex[1], max(PIER, y - 1.3), y, ez[0], ez[1], "#8ad0f8")
            ox = (ex[1] - 0.5, ex[1]) if k == 0 else (ex[0], ex[0] + 0.5)
            oz = (ez[1] - 0.5, ez[1]) if k in (0, 1) else (ez[0], ez[0] + 0.5)
            box(b, ox[0], ox[1], y, y + 1.9, ez[0], ez[1], YELLOW)
            box(b, ex[0] if k == 0 else ox[1], ox[0] if k == 0 else ex[1], y, y + 1.9, oz[0], oz[1], YELLOW)
            SLIDE.append(((ex[0] + ex[1]) / 2.0, y, (ez[0] + ez[1]) / 2.0))
            y -= drop
    box(b, x1, x1 + 5.6, PIER, PIER + 0.3, z0 - s, z0 - 0.2, RED)        # the mat at the bottom
    on_wall(b, "z+", z1, cx, 25.4, 9.0, 1.8, 0.4, NAVY, dec=sign_decal("HELTER SKELTER", NAVY, YELLOW, 5.0))
    for x, z, key, yy, q in ((ix1 - 2.0, iz0 + 7.4, "beach_ball", f, 0), (ix0 + 6.8, iz0 + 6.6, "rubber_ring", f, 0), (ix1 - 1.8, iz0 + 6.6, "beach_ball", top, 0), (ix0 + 7.0, iz0 + 6.0, "sun_hat", top, 0)):
        place(b, key, x, z, yy, q)
    room(b, "the helter-skelter", rect(ix0, ix1, iz0, iz1), f, 45.0, (cx + 2.0, f, cz))


def _pier_life(b: ArenaArea) -> None:
    """Kiosks, benches, the strength machine, the anglers at the end."""
    y = PIER
    _kiosk(b, 7.4, 52.0, y, 5.0, PINK, "sea_pink", "FLOSS", "x+")
    _kiosk(b, 40.6, 52.0, y, 6.0, SKYB, "sea_blue", "CHIPS", "x-")
    _chip_stand(b, 40.6, 52.0, y, "x-")
    for x, z, q in ((7.2, 26.0, 1), (40.8, 26.0, 3), (7.2, 66.0, 1), (40.8, 66.0, 3), (-14.0, 143.0, 2), (4.0, 143.0, 2), (40.0, 143.0, 2), (56.0, 143.0, 2)):
        stamp(b, fx.bench(6.0, wood=PLANK, iron=TURQ), x, z, y, q)
    # the strength machine: a tower with a bell on
    sx, sz = 54.0, 88.4
    box(b, sx - 2.6, sx + 2.6, y, y + 1.0, sz - 2.0, sz + 2.0, RED)
    box(b, sx - 1.0, sx + 1.0, y + 1.0, y + 17.0, sz - 1.4, sz - 0.8, WHITE, decal="sea_strength")
    b.sphere([sx, y + 18.0, sz - 1.1], [2.4, 2.0, 2.4], GOLD, material="metal")
    for x, z, key, q in ((8.4, 2.0, "postcard_rack", 1), (39.6, 2.6, "whelk_stall", 3), (9.0, 32.0, "payscope", 3), (9.0, 46.0, "lifebuoy", 1), (38.6, 58.4, "chip_cone", 0), (10.6, 47.6, "candy_floss", 0), (9.4, 81.6, "deckchair", 0), (14.0, 82.0, "deckchair_blue", 0), (-20.0, 88.0, "payscope", 2), (-10.0, 88.6, "bath_chair", 1), (0.0, 90.0, "ice_cream", 0), (64.0, 88.0, "payscope", 2), (0.4, 142.0, "bucket", 0), (-8.0, 142.6, "crab_pot", 0), (12.0, 142.6, "bucket", 0), (30.0, 141.0, "thermos", 0), (66.0, 131.0, "deckchair", 0), (60.0, 129.4, "deckchair_blue", 0), (53.0, 131.4, "parasol", 0), (47.6, 127.0, "picnic_basket", 0), (70.0, 125.0, "lifebuoy", 3),
                         (0.2, 122.0, "deckchair_blue", 1), (70.4, 96.0, "bollard", 0)):
        place(b, key, x, z, y, q)
    place(b, "chip_cone", 38.2, 52.0, y + 3.5)
    place(b, "whelks", 30.0, 143.0 - 0.0, y + 1.9)
    room(b, "under the pier", rect(4.0, 44.0, -12.0, 60.0), -0.5, 6.0, (24.0, S0, -4.0))
    room(b, "the end of the pier", rect(-26.0, 74.0, 137.0, 146.0), y, y + 6.0, (22.0, y, 140.0))


# ================================================================ the beach
def _turret(b: ArenaArea, x: float, z: float, y0: float, r: float, h: float, flag: str = "") -> None:
    """A sandcastle tower, turned out of a bucket: wider at the bottom, a notched rim."""
    _round(b, x, z, r + 0.5, y0, y0 + h * 0.5, CASTLE, rows=5)
    _round(b, x, z, r, y0 + h * 0.5, y0 + h, CASTLE, rows=5)
    for k in range(8):
        a = k * math.tau / 8.0
        px, pz = x + math.cos(a) * (r - 0.6), z + math.sin(a) * (r - 0.6)
        box(b, px - 0.7, px + 0.7, y0 + h, y0 + h + 1.5, pz - 0.7, pz + 0.7, CASTLE_D)
    if flag:
        b.cyl([x, y0 + h + 3.4, z], [0.34, 6.8, 0.34], "#d8a868")
        box(b, x + 0.2, x + 3.2, y0 + h + 4.6, y0 + h + 6.6, z - 0.06, z + 0.06, flag, collide=False)


def _castle(b: ArenaArea, rng: random.Random) -> None:
    """Sandcastle City: a castle you can walk into and along the walls of,
    its moat (the sea fills it), the little town of smaller ones round it,
    the bucket it was made with and the spade."""
    x0, x1, z0, z1 = MOAT
    cx0, cx1, cz0, cz1 = CASTLE_R
    g = 1.6
    first = len(b.parts)
    # the moat, the island
    for piece in carve(MOAT, [CASTLE_R]):
        slab(b, piece, -1.5, -1.5 - DEEP, WET)
    box(b, x0, x1, SEA - 0.1, SEA, z0, cz0, "#58d8dc", material="glass", alpha=0.6, collide=False)
    box(b, x0, x1, SEA - 0.1, SEA, cz1, z1 - 0.1, "#58d8dc", material="glass", alpha=0.6, collide=False)
    box(b, x0, cx0, SEA - 0.1, SEA, cz0, cz1, "#58d8dc", material="glass", alpha=0.6, collide=False)
    box(b, cx1, x1, SEA - 0.1, SEA, cz0, cz1, "#58d8dc", material="glass", alpha=0.6, collide=False)
    slab(b, CASTLE_R, g, g - DEEP, SAND, studs=True)
    tiled(b, rect(cx0 + 4.4, cx1 - 4.4, cz0 + 4.4, cz1 - 4.4), g, SAND_B, "sea_prints", 11.0)
    # ways over: lolly-stick bridges north and south, a step out of the water on each side
    for z, za in ((z0, cz0), (cz1, z1)):
        lo, hi = min(z, za), max(z, za)
        for k in range(5):
            box(b, -51.6 + k * 1.46, -51.6 + k * 1.46 + 1.36, g - 0.5 if z == z0 else 0.9, g + 0.1 if z == z0 else g, lo - 1.2 if z == z0 else lo, hi + 1.2 if z != z0 else hi, "#e8c088" if k % 2 else "#f4d09c")
        for x in (-52.2, -44.0):
            box(b, x - 0.2, x + 0.2, 0.0, g + 2.6, (lo + hi) / 2.0 - 0.2, (lo + hi) / 2.0 + 0.2, RED)
    for x in (x0 + 1.0, x1 - 1.0):
        box(b, x - 1.0, x + 1.0, -1.5, 0.0, 30.0, 38.0, WET)
    # the walls: thick enough to walk along, gates in the north and south, battlements
    w, top = 4.2, 9.6
    ga, gc, head = -52.0, -44.0, 8.2
    for a, c, za, zb, gate in ((cx0, cx1, cz0, cz0 + w, True), (cx0, cx1, cz1 - w, cz1, True), (cx0, cx0 + w, cz0 + w, cz1 - w, False), (cx1 - w, cx1, cz0 + w, cz1 - w, False)):
        if gate:
            box(b, a, ga, g, top, za, zb, CASTLE)
            box(b, gc, c, g, top, za, zb, CASTLE)
            box(b, ga, gc, g + 7.0 + 0.4, top, za, zb, CASTLE)
        else:
            box(b, a, c, g, top, za, zb, CASTLE)
    for axis, at, lo, hi in (("x", cz0 + 0.5, cx0 + 1.0, cx1 - 1.0), ("x", cz1 - 0.5, cx0 + 1.0, cx1 - 1.0), ("z", cx0 + 0.5, cz0 + 1.0, cz1 - 1.0), ("z", cx1 - 0.5, cz0 + 1.0, cz1 - 1.0)):
        n = int((hi - lo) // 4.0)
        for k in range(n):
            u = lo + (k + 0.5) * (hi - lo) / n
            if axis == "x":
                box(b, u - 1.0, u + 1.0, top, top + 1.8, at - 0.5, at + 0.5, CASTLE_D)
            else:
                box(b, at - 0.5, at + 0.5, top, top + 1.8, u - 1.0, u + 1.0, CASTLE_D)
    # shells for windows, a drip of wet sand along the foot
    for x in (-61.0, -57.0, -39.0, -35.0):
        for z, fc in ((cz0, "z-"), (cz1, "z+")):
            on_wall(b, fc, z, x, 6.4, 1.7, 1.7, 0.24, ("#ffb8a8", "#fff4e8", "#f8d8ff", "#ff9a70")[int(-x) % 4], collide=False)
    for z in (13.0, 18.0, 26.0, 31.0):
        for x, fc in ((cx0, "x-"), (cx1, "x+")):
            on_wall(b, fc, x, z, 6.4, 1.7, 1.7, 0.24, ("#fff4e8", "#ff9a70", "#ffb8a8", "#f8d8ff")[int(z) % 4], collide=False)
    # corner towers, stepping up from the walls so that you can go round
    for x in (cx0 - 0.4, cx1 + 0.4):
        for z, c in ((cz0 - 0.4, RED), (cz1 + 0.4, "#2f7ae0")):
            _turret(b, x, z, g - 3.0, 4.0, 15.6 - g + 1.0, c)
    # stairs up to the wall-walk, in the two back corners of the yard
    flight(b, "z", 16.6, 28.6, cx0 + w, cx0 + w + 5.0, g, top, CASTLE_D, fill=g, rise=1.2)
    slab(b, rect(cx0 + w, cx0 + w + 5.0, 28.6, cz1 - w), top, top - g, CASTLE_D)
    flight(b, "z", 27.4, 15.4, cx1 - w - 5.0, cx1 - w, g, top, CASTLE_D, fill=g, rise=1.2)
    slab(b, rect(cx1 - w - 5.0, cx1 - w, cz0 + w, 15.4), top, top - g, CASTLE_D)
    # the keep: a throne room, a stair up the back of it, its roof with the big flag
    kx0, kx1, kz0, kz1 = -54.6, -41.4, 14.6, 28.0
    kt = 12.4
    for a, c, za, zb, hole in ((kx0, kx1, kz1 - 1.4, kz1, (-51.0, -45.0)), (kx0, kx1, kz0, kz0 + 1.4, (-51.0, -45.0))):
        openings(b, "x", (za + zb) / 2.0, zb - za, a, c, g, kt, CASTLE, [(hole[0], hole[1], g, g + 7.6)])
    for x in (kx0 + 0.7, kx1 - 0.7):
        openings(b, "z", x, 1.4, kz0 + 1.4, kz1 - 1.4, g, kt, CASTLE, [(20.0, 22.6, 6.0, 9.4)])
    slab(b, rect(kx0 - 0.6, kx1 + 0.6, kz0 - 0.6, kz1 + 0.6), kt + 1.0, 1.0, CASTLE_D)
    for k in range(5):
        for z in (kz0 - 0.1, kz1 + 0.1):
            u = kx0 + 0.4 + k * 3.1
            box(b, u - 0.6, u + 0.6, kt + 1.0, kt + 2.5, z - 0.5, z + 0.5, CASTLE)
    _turret(b, -48.0, 21.3, kt + 1.0, 3.4, 6.0, YELLOW)
    stamp(b, [B(0.0, 0.0, 0.0, 4.0, 1.0, 3.0, CASTLE_D), B(0.0, 1.0, 0.0, 2.6, 0.9, 2.0, CASTLE), B(0.0, 1.0, -1.2, 3.0, 4.4, 0.7, "#ffb8a8"), B(-1.6, 1.0, 0.0, 0.6, 1.9, 2.0, "#ffd8c8"),
              B(1.6, 1.0, 0.0, 0.6, 1.9, 2.0, "#ffd8c8"), S(0.0, 5.0, -1.2, 1.2, 1.2, 0.6, "#fff4e8")], kx1 - 3.2, 21.3, g, 3)
    _strip(b, kx0 + 2.0, kx1 - 2.0, 24.8, kt, "#ffe8a8", 0.5)
    for x, z, key, y, q in ((-52.0, 25.2, "conch", g, 0), (-52.4, 17.4, "treasure_chest", g, 1), (-43.4, 17.0, "conch", g, 0), (-60.0, 14.0, "bucket", g, 0), (-57.6, 12.4, "sandcastle", g, 0),
                            (-37.0, 31.2, "sandcastle", g, 0), (-39.0, 29.0, "spade", g, 0), (-58.6, 31.6, "beach_ball", g, 0), (-34.6, 11.6, "sandcastle", top, 0), (-63.8, 26.0, "bucket", top, 0),
                            (-48.0, 8.0, "crab", top, 0), (-40.0, 36.0, "toy_windmills", top, 0)):
        place(b, key, x, z, y, q)
    # the town of little castles outside the moat (some of them are not)
    for x, z, s in ((-82.0, 10.0, 1.6), (-79.0, 18.0, 1.2), (-84.4, 24.0, 1.8), (-78.6, 31.0, 1.3), (-16.4, 6.0, 1.4), (-14.8, 38.0, 1.5), (-34.0, 50.0, 1.3), (-62.0, 49.6, 1.6)):
        y = shore(x, z)
        _round(b, x, z, 1.9 * s, y, y + 1.4 * s, CASTLE, rows=5)
        _round(b, x, z, 1.1 * s, y + 1.4 * s, y + 3.0 * s, CASTLE_D, rows=3)
        b.box([x, y + 3.9 * s, z], [0.16, 1.8 * s, 0.16], "#d8a868", collide=False)
        b.box([x + 0.55 * s, y + 4.4 * s, z], [1.0 * s, 0.7 * s, 0.08], rng.choice([RED, YELLOW, TURQ, PINK]), collide=False)
    for x, z, key in ((-80.0, 13.6, "sandcastle"), (-76.4, 25.0, "sandcastle"), (-83.0, 35.0, "sandcastle"), (-17.0, 12.0, "sandcastle"), (-13.0, 30.6, "sandcastle"),
                      (-42.0, 50.0, "bucket"), (-20.0, 20.0, "bucket")):
        place(b, key, x, z, shore(x, z))
    # the bucket (on its side: go in) and the spade (stuck in: 22 high)
    bx, bz = -82.4, -1.6
    y = shore(bx, bz)
    n = 6
    for k in range(3):
        a, c = bx + k * 5.0 - 8.0, bx + (k + 1) * 5.0 - 8.0
        r = 6.4 - k * 0.6
        lo = y
        box(b, a, c, lo, lo + 0.5, bz - r + 1.4, bz + r - 1.4, RED)
        box(b, a, c, lo, lo + r * 2.0 - 1.6, bz - r, bz - r + 1.0, RED)
        box(b, a, c, lo, lo + r * 2.0 - 1.6, bz + r - 1.0, bz + r, RED)
        box(b, a, c, lo + r * 2.0 - 1.6, lo + r * 2.0 - 0.6, bz - r + 1.0, bz + r - 1.0, RED)
    box(b, bx + 7.0, bx + 8.0, y, y + 9.0, bz - 4.8, bz + 4.8, "#c82a26")
    covering(b, rect(bx - 7.6, bx + 6.8, bz - 3.6, bz + 3.6), y + 0.5, SAND_B, "sea_prints")
    b.box([bx + 6.9, y + 6.0, bz], [0.24, 3.4, 3.4], "#ffe06a", r=[math.pi / 4.0, 0.0, 0.0], material="neon", collide=False)      # a star cut out of the bottom of it
    b.box([bx + 6.88, y + 6.0, bz], [0.24, 3.4, 3.4], "#ffe06a", material="neon", collide=False)
    box(b, bx - 9.2, bx - 8.0, y + 10.4, y + 12.6, bz - 5.4, bz + 5.4, YELLOW)
    for s in (-1.0, 1.0):
        box(b, bx - 9.2, bx - 8.0, y, y + 10.4, bz + s * 6.0 - 0.8, bz + s * 6.0 + 0.8, YELLOW)
    place(b, "beach_ball", bx + 4.6, bz - 2.4, y + 0.5)
    place(b, "crab", bx + 4.4, bz + 2.0, y + 0.5)
    sx, sz = -20.4, -2.0
    y = shore(sx, sz)
    _round(b, sx, sz, 4.6, y, y + 1.2, SAND_C, rows=5)
    _round(b, sx, sz, 3.0, y + 1.2, y + 2.2, SAND, rows=5)
    box(b, sx - 3.4, sx + 3.4, y + 2.2, y + 8.6, sz - 0.5, sz + 0.5, "#2f7ae0")
    box(b, sx - 0.9, sx + 0.9, y + 8.6, y + 20.0, sz - 0.7, sz + 0.7, "#ffd23c")
    box(b, sx - 3.4, sx + 3.4, y + 20.0, y + 21.4, sz - 0.9, sz + 0.9, "#2f7ae0")
    for s in (-1.0, 1.0):
        box(b, sx + s * 2.7 - 0.7, sx + s * 2.7 + 0.7, y + 21.4, y + 23.6, sz - 0.9, sz + 0.9, "#2f7ae0")
    box(b, sx - 3.4, sx + 3.4, y + 23.6, y + 25.0, sz - 0.9, sz + 0.9, "#2f7ae0")
    room(b, "the sandcastle", CASTLE_R, g, top + 6.0, (-48.0, g, 31.0))
    # the kraken: it is only made of sand
    for k, (px, pz, h, s) in enumerate(((-74.0, 22.0, 3.0, 2.2), (-74.4, 25.4, 5.6, 2.0), (-73.6, 28.6, 7.8, 1.8), (-71.0, 31.0, 9.4, 1.6), (-68.0, 31.6, 10.6, 1.4))):
        y = shore(px, pz) if px < x0 else -1.5
        box(b, px - s, px + s, y, h, pz - s, pz + s, CASTLE_D if k % 2 else "#f4bc58")
    for px, pz, h, s in ((-21.4, 30.0, 4.0, 1.9), (-22.6, 33.0, 6.4, 1.7), (-25.2, 34.8, 8.4, 1.5), (-28.0, 34.0, 10.0, 1.3), (-54.0, 47.0, 3.2, 1.8), (-56.6, 45.6, 5.4, 1.6), (-58.8, 43.2, 7.2, 1.5), (-59.4, 40.4, 8.8, 1.3)):
        y = shore(px, pz) if not (x0 < px < x1 and z0 < pz < z1) else -1.5
        box(b, px - s, px + s, y, h, pz - s, pz + s, CASTLE_D)
    hx, hz = -70.0, 6.0
    _round(b, hx + 0.6, hz + 2.0, 4.0, -1.5, 2.3, CASTLE_D, rows=5)
    _round(b, hx + 0.6, hz + 2.0, 3.2, 2.3, 6.4, CASTLE, rows=5)
    _round(b, hx + 0.6, hz + 2.0, 2.0, 6.4, 7.6, CASTLE_D, rows=3)
    for part in b.parts[first:]:                            # patted sand, all of it: strata, shells, a spade's edge
        if part["c"] in (CASTLE, CASTLE_D, "#f4bc58") and not part.get("dec") and max(part["s"]) > 2.2 and part["t"] == "box":
            part["dec"], part["dw"] = "sea_castle", 1


def _windbreaks(b: ArenaArea) -> None:
    """The windbreak maze: one family put one up in 1974 and nobody has
    backed down since."""
    runs = [("x", 12.0, 50.0, 62.0), ("x", 12.0, 69.0, 84.0), ("z", 50.0, 12.0, 22.0), ("z", 50.0, 29.0, 44.0), ("x", 44.0, 50.0, 70.0), ("x", 44.0, 77.0, 100.0), ("z", 100.0, 20.0, 44.0),
            ("x", 20.0, 92.0, 100.0), ("z", 84.0, 12.0, 27.0), ("z", 59.0, 20.0, 36.0), ("x", 28.0, 59.0, 75.0), ("z", 75.0, 20.0, 28.0), ("z", 68.0, 36.0, 44.0), ("x", 36.0, 76.0, 92.0), ("z", 92.0, 28.0, 36.0)]
    cloth = ["sea_red", "sea_blue", "sea_yellow", "sea_pink"]
    h = 6.6
    for k, (axis, at, lo, hi) in enumerate(runs):
        n = max(1, int(round((hi - lo) / 5.4)))
        for i in range(n):
            a, c = lo + (hi - lo) * i / n, lo + (hi - lo) * (i + 1) / n
            x, z = ((a + c) / 2.0, at) if axis == "x" else (at, (a + c) / 2.0)
            y = min(shore(x - 2.0, z - 2.0), shore(x + 2.0, z + 2.0))
            size = [c - a, h, 0.24]
            b.box([x, y + 0.3 + h / 2.0, z], size, WHITE, r=[0.0, 0.0 if axis == "x" else math.pi / 2.0, 0.0], decal=cloth[(k + i // 2) % 4])["dw"] = 1
        for i in range(n + 1):
            u = lo + (hi - lo) * i / n
            x, z = (u, at) if axis == "x" else (at, u)
            y = shore(x, z)
            b.cyl([x, y + 4.0, z], [0.6, 8.0, 0.6], TIMBER)
    for x, z, key, q in ((55.0, 16.0, "picnic_basket", 0), (56.4, 24.0, "thermos", 0), (54.0, 33.0, "deckchair", 1), (64.0, 16.6, "sun_hat", 0), (70.6, 23.0, "deckchair_blue", 1),
                         (79.6, 16.0, "windbreak", 0), (80.0, 23.6, "flip_flops", 0), (64.0, 32.4, "beach_ball", 0), (63.6, 40.4, "rubber_ring", 0), (72.6, 40.6, "parasol", 0), (82.0, 32.0, "bucket", 0), (88.0, 23.6, "parasol_turq", 0), (96.4, 32.0, "sandcastle", 0), (82.4, 40.6, "picnic_basket", 0),
                         (96.4, 40.6, "flamingo", 3), (88.6, 31.6, "surfboard", 0)):
        place(b, key, x, z, shore(x, z), q)
    room(b, "the windbreaks", rect(50.0, 100.0, 12.0, 44.0), 0.0, 6.0, (72.0, shore(72.0, 24.0), 32.0))


def _sands(b: ArenaArea, rng: random.Random) -> None:
    """Deckchairs in rows, Punch and Judy, the donkeys' ring, groynes, a
    lifeguard's chair, whoever is buried."""
    # groynes: old timber running down into the water, with gaps where everybody climbs through
    for x, z0, z1, gaps in ((-16.0, 14.0, 74.0, ((26.0, 33.6), (50.0, 57.0))), (47.0, 46.0, 82.0, ((54.0, 61.0),)), (122.0, 26.0, 84.0, ((34.0, 41.0), (56.0, 63.0)))):
        z = z0
        while z < z1 - 1.0:
            c = min(z1, z + 6.0)
            if not any(a < c - 0.1 and d > z + 0.1 for a, d in gaps):
                y = shore(x, (z + c) / 2.0)
                box(b, x - 0.3, x + 0.3, y - 1.4, y + 2.4, z, c, TIMBER, decal="sea_groyne")["dw"] = 1
                box(b, x - 0.5, x + 0.5, y - 1.4, y + 3.4, z - 0.4, z + 0.4, TIMBER_D)
                if y <= 0.0:
                    box(b, x - 0.42, x + 0.42, y - 0.4, y + 0.7, z + 0.5, c - 0.5, WEED)
            z += 6.0
        b.cyl([x, 3.4, z1 + 0.8], [1.0, 11.0, 1.0], TIMBER_D)
        b.cyl([x, 9.2, z1 + 0.8], [2.2, 1.6, 2.2], RED)
    # deckchairs, in rows, for the view
    for r, z in enumerate((26.0, 34.0)):
        for k in range(4):
            x = -8.4 + k * 5.0 - r * 1.4
            if x > 3.0:
                continue
            place(b, ("deckchair", "deckchair_blue")[(k + r) % 2], x, z, shore(x, z), 0)
    for k in range(5):
        x = 104.4 + k * 3.6
        place(b, ("deckchair_blue", "deckchair")[k % 2], x, 50.0 + (k % 2) * 0.8, shore(x, 50.0), 0)
    for x, z, key, q in ((-4.0, 41.0, "parasol", 0), (-10.0, 46.0, "parasol_turq", 0), (112.0, 57.0, "surfboard", 0), (108.0, 8.6, "sun_hat", 0), (108.0, 41.0, "parasol", 0), (-6.6, 14.6, "ice_cream", 0), (30.0, 12.0, "crab_pot", 0), (12.0, 10.0, "deckchair_blue", 1), (36.0, 26.0, "bottle_note", 0),
                         (14.0, 30.0, "sandcastle", 0), (24.0, 34.0, "beach_ball", 0), (12.0, 46.0, "rubber_ring", 0), (36.0, 44.0, "conch", 0), (38.6, -6.0, "anchor", 0), (140.0, 60.0, "flamingo", 0), (146.0, 48.0, "toy_boat", 0), (84.0, 51.0, "surfboard", 0), (62.0, 7.0, "whelk_stall", 0), (-90.6, 12.0, "conch", 0), (-104.0, 2.0, "wheelbarrow", 0), (-88.6, 50.0, "bottle_note", 0)):
        place(b, key, x, z, shore(x, z), q)
    # Punch and Judy's pitch
    px, pz = 111.0, 20.0
    y = shore(px, pz)
    stamp(b, [B(0.0, 0.0, 0.0, 7.0, 7.0, 5.0, WHITE, dec="sea_red", wrap=True), B(0.0, 7.0, 0.5, 7.6, 0.5, 6.0, GOLD), B(-3.0, 7.5, 0.0, 1.0, 5.0, 5.0, WHITE, dec="sea_red", wrap=True),
              B(3.0, 7.5, 0.0, 1.0, 5.0, 5.0, WHITE, dec="sea_red", wrap=True), B(0.0, 7.5, -2.2, 5.0, 5.0, 0.5, NAVY, dec="sea_mural1"), B(0.0, 12.5, 0.0, 7.6, 0.6, 5.6, RED),
              B(0.0, 13.1, 0.4, 6.0, 1.6, 0.5, YELLOW, dec=sign_decal("PUNCH & JUDY", YELLOW, RED, 4.0)), B(0.0, 14.7, 0.4, 3.0, 0.9, 0.5, YELLOW)], px, pz, y)
    for k in range(3):
        stamp(b, fx.bench(7.0, wood=(YELLOW, PINK, SKYB)[k], iron=WHITE), px, pz + 9.0 + k * 4.4, shore(px, pz + 9.0 + k * 4.4), 2)
    place(b, "punch_booth", 104.6, 14.0, shore(104.6, 14.0))
    place(b, "punch_booth", 119.4, 11.0, shore(119.4, 11.0))
    # the donkeys' ring: posts and rope, round a trodden track (the donkeys are the script's)
    rx0, rx1, rz0, rz1 = DONKEYS
    for axis, at, lo, hi in (("x", rz0, rx0, rx1), ("x", rz1, rx0, rx1), ("z", rx0, rz0, rz1), ("z", rx1, rz0, rz1)):
        n = int((hi - lo) // 5.0)
        for k in range(n + 1):
            u = lo + (hi - lo) * k / n
            x, z = (u, at) if axis == "x" else (at, u)
            if axis == "x" and at == rz0 and 135.0 < u < 141.0:
                continue
            b.box([x, shore(x, z) + 1.5, z], [0.4, 3.0, 0.4], WHITE)
            if k < n and not (axis == "x" and at == rz0 and 131.0 < u < 141.0):
                v = lo + (hi - lo) * (k + 0.5) / n
                xx, zz = (v, at) if axis == "x" else (at, v)
                size = [(hi - lo) / n - 0.4, 0.24, 0.24] if axis == "x" else [0.24, 0.24, (hi - lo) / n - 0.4]
                b.box([xx, shore(xx, zz) + 2.6, zz], size, RED)
    place(b, "donkey_saddle", 131.0, 12.0, shore(131.0, 12.0), 1)
    place(b, "sun_hat", 146.6, 11.6, shore(146.6, 11.6))
    room(b, "the donkey ride", DONKEYS, 0.0, 6.0, (138.0, shore(138.0, 22.0), 22.0))
    # the lifeguard's chair: up a ladder of steps
    lx, lz = 114.0, 62.0
    y = shore(lx, lz)
    for dx in (-2.4, 2.4):
        for dz in (-2.4, 2.4):
            box(b, lx + dx - 0.3, lx + dx + 0.3, y, y + 8.0, lz + dz - 0.3, lz + dz + 0.3, WHITE)
    box(b, lx - 3.0, lx + 3.0, y + 8.0, y + 8.6, lz - 3.0, lz + 3.0, RED)
    for k in range(5):
        box(b, lx - 1.8, lx + 1.8, y + k * 1.7, y + (k + 1) * 1.7, lz - 3.0 - (5 - k) * 1.7, lz - 3.0 - (4 - k) * 1.7, WHITE)
    box(b, lx - 1.4, lx + 1.4, y + 8.6, y + 10.4, lz - 0.4, lz + 1.6, WHITE)
    box(b, lx - 1.4, lx + 1.4, y + 10.4, y + 13.0, lz + 1.0, lz + 1.6, WHITE)
    # the notice nobody has read, and the buried friend's mound (their head is the script's)
    stamp(b, [B(-3.0, 0.0, 0.0, 0.5, 6.4, 0.5, TIMBER), B(3.0, 0.0, 0.0, 0.5, 6.4, 0.5, TIMBER), B(0.0, 3.4, 0.4, 8.0, 3.6, 0.3, WHITE, dec=sign_decal("BEACH CLOSED: SAND BEING COUNTED", WHITE, RED, 2.2)),
              B(0.0, 3.6, 0.2, 7.4, 3.2, 0.1, TIMBER, dec="sea_boards", wrap=True)],
          -30.0, -7.6, shore(-30.0, -7.6))
    mx, mz = -4.0, 21.6
    y = shore(mx, mz)
    box(b, mx - 1.8, mx + 1.8, y, y + 0.9, mz - 0.6, mz + 6.0, SAND_C)
    box(b, mx - 1.2, mx + 1.2, y + 0.9, y + 1.4, mz, mz + 5.0, SAND)
    box(b, mx - 3.2, mx + 3.2, y, y + 0.7, mz + 6.0, mz + 7.8, SAND_C)
    # out in the shallows: a raft, sandbars, a very large flamingo at anchor
    rx, rz = 104.0, 104.0
    slab(b, rect(rx - 7.0, rx + 7.0, rz - 5.0, rz + 5.0), 0.7, 0.7, PLANK_B)
    tiled(b, rect(rx - 7.0, rx + 7.0, rz - 5.0, rz + 5.0), 0.7, PLANK, "planks", 7.0)
    for x in (rx - 5.6, rx + 5.6):
        for z in (rz - 3.8, rz + 3.8):
            b.cyl([x, BED / 2.0, z], [1.8, -BED, 1.8], "#3a7ac0")
    box(b, rx - 8.6, rx - 7.0, BED, -0.8, rz - 2.6, rz + 2.6, TIMBER)
    place(b, "buoy", rx + 4.6, rz - 2.6, 0.7)
    place(b, "rubber_ring", rx - 3.6, rz + 2.0, 0.7)
    for x, z, w, d, h in ((68.0, 112.0, 24.0, 9.0, 0.3), (64.0, 111.0, 14.0, 5.0, 1.0), (-52.0, 104.0, 26.0, 10.0, 0.2), (-48.0, 104.0, 15.0, 5.6, 0.9), (138.0, 126.0, 22.0, 9.0, 0.3), (-92.0, 126.0, 18.0, 9.0, 0.2)):
        box(b, x - w / 2.0, x + w / 2.0, BED if h < 0.6 else {1.0: 0.3, 0.9: 0.2}[h], h, z - d / 2.0, z + d / 2.0, DAMP if h < 0.6 else SAND, studs=True)
    for x, z, key, y in ((63.0, 111.4, "treasure_chest", 1.0), (-49.0, 103.6, "bottle_note", 0.9), (-60.0, 105.0, "crab", 0.2), (140.0, 126.4, "surfboard", 0.3),
                         (-92.0, 126.0, "anchor", 0.2)):
        place(b, key, x, z, y)
    fx_, fz = -84.0, 96.0
    pink, deep = "#ff8cb8", "#ff6a9e"
    for a, c, za, zb in ((-10.0, 10.0, -8.0, -4.4), (-10.0, 10.0, 4.4, 8.0), (-10.0, -6.0, -4.4, 4.4), (6.0, 10.0, -4.4, 4.4)):
        box(b, fx_ + a, fx_ + c, BED, 1.8, fz + za, fz + zb, pink)
        box(b, fx_ + a + 0.5, fx_ + c - 0.5, 1.8, 2.4, fz + za + 0.4, fz + zb - 0.4, deep)
    box(b, fx_ - 6.0, fx_ + 6.0, BED, 0.4, fz - 4.4, fz + 4.4, "#ffb8d4")
    box(b, fx_ + 6.6, fx_ + 9.6, 2.4, 11.0, fz - 1.5, fz + 1.5, pink)
    box(b, fx_ + 6.0, fx_ + 13.4, 11.0, 14.6, fz - 2.0, fz + 2.0, pink)
    box(b, fx_ + 13.4, fx_ + 15.6, 10.6, 13.4, fz - 1.3, fz + 1.3, WHITE)
    box(b, fx_ + 14.2, fx_ + 15.8, 9.2, 10.6, fz - 1.1, fz + 1.1, "#1a1a22")
    for s in (-1.0, 1.0):
        on_wall(b, "z+" if s > 0 else "z-", fz + s * 2.0, fx_ + 11.6, 13.2, 0.9, 1.1, 0.12, "#1a1a22", collide=False)
        box(b, fx_ - 8.4, fx_ + 2.0, 2.4, 5.0, fz + s * 7.0 - 0.8, fz + s * 7.0 + 0.8, deep)
    box(b, fx_ - 11.4, fx_ - 9.0, 2.4, 6.0, fz - 2.4, fz + 2.4, deep)
    place(b, "flamingo", fx_ - 1.0, fz + 0.4, 0.4, 1)


DONKEYS = rect(127.0, 149.0, 14.0, 34.0)


HUT_LIVES = ["the painter's hut", "the smallest bar in the bay", "the knitted hut", "the captain's hut", "the Regal (two seats)", "Gull Watch", "the surfer's hut", "the hut to let"]


def _huts(b: ArenaArea) -> None:
    """Eight beach huts, each somebody's whole world; the last one has a
    door at the back."""
    x0, x1, z0, z1 = HUTS
    d, f = HUT_DECK, HUT_FLOOR
    w = (x1 - x0) / 8.0
    back, front = WALL_Z, -1.0
    box(b, x0, x1, 1.0, d, front, z1, PLANK_B)
    tiled(b, rect(x0, x1, front, z1), d, PLANK, "planks", 9.5)
    for k in range(4):                                    # steps down onto the sand, one for each two huts
        cx = x0 + w * (2 * k + 1)
        flight(b, "z", z1 + 3.0, z1, cx - 3.4, cx + 3.4, shore(cx, z1 + 2.0), d, PLANK, fill=0.6, rise=1.0)
    ironwork(b, "x", z1 - 0.3, x0, x1, d, gaps=[(x0 + w * (2 * k + 1) - 3.6, x0 + w * (2 * k + 1) + 3.6) for k in range(4)], h=2.8)
    for k in range(8):
        a, c = x0 + k * w, x0 + (k + 1) * w
        mid = (a + c) / 2.0
        colour, stripe = PAINTS[k], STRIPES[k % 4]
        t, top = 0.5, 13.4
        box(b, a, c, d, f, back, front, TIMBER)
        for x in (a + t / 2.0, c - t / 2.0):
            box(b, x - t / 2.0, x + t / 2.0, f, top, back, front, colour)
        openings(b, "x", front - t / 2.0, t, a + t, c - t, f, top, WHITE, [(mid - 2.8, mid + 2.8, f, 12.0)])
        for s in (-1.0, 1.0):                              # the front boards striped, the doors folded back on them
            on_wall(b, "z+", front, mid + s * 3.76, (f + top) / 2.0, 1.8, top - f, 0.12, WHITE, dec=stripe)
            on_wall(b, "z+", front + 0.12, mid + s * 3.76, f + 3.9, 1.7, 7.4, 0.2, colour)
        box(b, a + t, c - t, 12.8, top, back, front - t, "#fff4e0")
        n = 4
        for q in range(n):
            g = w / 2.0 * q / (n + 0.5)
            box(b, a - 0.1 + g + 0.12 * (q == 0), c + 0.1 - g - 0.12 * (q == 0), top + q * 1.2, top + (q + 1) * 1.2, back, front + 1.0, colour if q % 2 == 0 else WHITE)
        inner = rect(a + t, c - t, back, front - t)
        holes = {"z+": [(mid - 2.8, mid + 2.8, f - 1.0, 12.0)]}
        if k == 7:
            holes["z-"] = [(142.6, 148.4, S0, 12.0)]
        interior(b, inner, f, 12.8, ("#fdf4dc", "#2a6a5a", "#e89ab8", "#f0e0b8", "#7a2438", "#dcecf4", "#48c0b0", "#f4ecd8")[k], holes=holes)
        covering(b, inner, f, ("#e8d0a0", "#a87848", "#c8a0e0", "#a87848", "#a8283a", "#d8c8a0", "#f8dc98", "#d8b888")[k], ("sea_tile", "planks", "sea_carpet", "planks", "sea_carpet", "planks", "sea_ripple", "planks")[k])
        b.box([(a + c) / 2.0, 12.9, -6.8], [c - a - 5.2, 0.24, 0.6], WARM, material="neon", collide=False)
        room(b, HUT_LIVES[k], inner, f, f + 6.0, (mid, f, -4.4))
    y = f
    at = lambda k, dx: x0 + (k + 0.5) * w + dx            # noqa: E731  (along the row, from a hut's middle)
    # 1 the painter: an easel, a bed of paint pots, the view, forty times
    stamp(b, [B(-1.2, 0.0, 0.0, 0.3, 6.0, 0.3, TIMBER), B(1.2, 0.0, 0.0, 0.3, 6.0, 0.3, TIMBER), B(0.0, 2.6, 0.3, 3.6, 3.0, 0.2, WHITE, dec="sea_mural2")], at(0, -2.4), -9.4, y, 1)
    for i, u in enumerate((-3.0, 0.0, 3.0)):
        on_wall(b, "z+", back + PAINT, at(0, u), y + 5.8, 2.4, 2.4, 0.16, WHITE, dec="sea_mural%d" % (1 + i))
    place(b, "paint_can", at(0, 2.6), -11.8, y)
    place(b, "paint_can", at(0, 3.0), -8.0, y)
    place(b, "bar_stool", at(0, 0.6), -8.8, y)
    # 2 the bar: two stools and a queue
    stamp(b, [B(0.0, 0.0, 0.0, 6.0, 3.0, 1.8, "#a87848"), B(0.0, 3.0, 0.0, 6.4, 0.3, 2.2, "#e8c060"), B(0.0, 7.0, -2.2, 7.6, 0.4, 2.0, "#e8d088", dec="straw")], at(1, 0.0), -9.4, y)
    for u in (-2.2, 2.2):
        place(b, "bar_stool", at(1, u), -6.4, y)
    place(b, "cocktail_shaker", at(1, -1.6), -9.4, y + 3.3)
    place(b, "wine_bottle", at(1, 1.6), -9.4, y + 3.3)
    # 3 everything in it is knitted
    stamp(b, [B(0.0, 0.0, 0.0, 4.0, 1.6, 2.6, "#f0c040", dec="xm_fairisle", wrap=True), B(0.0, 1.6, -1.0, 4.0, 2.4, 0.7, "#f0c040", dec="xm_fairisle", wrap=True)], at(2, -1.8), -11.6, y)
    for i in range(3):
        on_wall(b, "x+", at(2, -w / 2.0) + 0.5 + PAINT, -11.0 + i * 3.6, y + 6.0, 2.8, 3.0, 0.16, ("#48b8c8", "#f07a5a", "#8ad070")[i], dec="knit")
    place(b, "yarn_basket", at(2, 2.6), -11.6, y)
    place(b, "yarn_basket", at(2, 3.0), -5.0, y)
    place(b, "teapot", at(2, 1.8), -8.4, y)
    # 4 the captain's: a wheel, a hammock, a chart
    on_wall(b, "z+", back + PAINT, at(3, 0.0), y + 5.6, 6.4, 4.2, 0.16, CREAM, dec="sea_chart")
    place(b, "ships_wheel", at(3, 0.0), -9.0, y)
    place(b, "ship_bottle", at(3, -2.8), -12.4, y)
    place(b, "oilskins", at(3, 3.2), -11.8, y, 3)
    # 5 the Regal: a screen, two seats, a projector
    on_wall(b, "z+", back + PAINT, at(4, 0.0), y + 5.4, 6.6, 4.6, 0.2, WHITE, dec="sea_screen")
    for u in (-1.8, 1.8):
        stamp(b, [B(0.0, 0.0, 0.0, 2.6, 1.6, 2.2, "#d83a50"), B(0.0, 1.6, 0.9, 2.6, 2.4, 0.6, "#d83a50")], at(4, u), -7.0, y)
    place(b, "gumball_machine", at(4, 3.2), -11.0, y)
    # 6 Gull Watch: they are on to them
    on_wall(b, "z+", back + PAINT, at(5, 0.0), y + 5.8, 7.0, 4.8, 0.16, CREAM, dec="sea_plan")
    stamp(b, fx.table(4.6, 2.6, top=TIMBER, legs=TIMBER_D), at(5, -1.4), -11.6, y)
    place(b, "radio", at(5, -2.2), -11.6, y + 3.0)
    place(b, "thermos", at(5, 0.0), -11.6, y + 3.0)
    place(b, "payscope", at(5, 2.8), -5.0, y)
    # 7 the surfer: boards, wax, sand
    place(b, "surfboard", at(6, -3.0), -12.4, y)
    place(b, "surfboard", at(6, -0.8), -12.6, y)
    place(b, "cassette_radio", at(6, 2.6), -12.0, y)
    place(b, "flip_flops", at(6, 2.4), -6.0, y)
    # 8 to let: a broom, a sheet over something, a way through
    place(b, "step_ladder", at(7, -3.0), -5.0, y, 1)
    place(b, "bin", at(7, -3.2), -11.4, y)
    on_wall(b, "z+", front, at(7, 0.0), 12.6, 5.4, 1.0, 0.24, WHITE, dec=sign_decal("TO LET (DRY)", WHITE, NAVY, 5.0))
    for x, z, key, q in ((at(0, 4.7), 1.6, "deckchair", 0), (at(2, 4.7), 1.4, "windbreak", 0), (at(4, 4.7), 1.6, "deckchair_blue", 0), (at(1, 4.7), 0.4, "bucket", 0), (at(5, 4.7), 1.0, "sun_hat", 0), (at(6, 0.0), 1.8, "picnic_basket", 0)):
        place(b, key, x, z, d, q)


def _lifeboat(b: ArenaArea) -> None:
    """The lifeboat house: the boat on her cradle, the crew's gallery at the
    level of the promenade, the slip down to the sea."""
    x0, x1, z0, z1 = LIFEBOAT
    f, c = BOAT_FLOOR, 27.0
    ix0, ix1, iz0, iz1 = x0 + T, x1 - T, z0, z1 - T
    blue = "#2a5aa8"
    first = len(b.parts)
    box(b, x0, x1, 0.4, f, z0, z1, "#b8b0a0")
    front = [(155.6, 172.4, f, 22.0)]
    side = [(6.0, 12.0, f, 15.0), (18.0, 26.0, 14.0, 20.0)]
    openings(b, "x", z1 - T / 2.0, T, ix0, ix1, f, c, WHITE, front)
    openings(b, "z", x0 + T / 2.0, T, z0, z1, f, c, WHITE, side)
    openings(b, "z", x1 - T / 2.0, T, z0, z1, f, c, WHITE, [])
    openings(b, "x", z0 + T / 2.0, T, ix0, ix1, PROM, c, WHITE, [(160.0, 168.0, PROM, 23.6)])
    _windows(b, "z", x0 + T / 2.0, side, -1, (f,), blue)
    trim(b, "x", z0 + T / 2.0, T, 160.0, 168.0, PROM, 23.6, blue, width=0.6, proud=0.3)
    trim(b, "x", z1 - T / 2.0, T, 155.6, 172.4, f, 22.0, blue, width=0.8, proud=0.3)
    dress(b, first, (WHITE,), "sea_boards", 5.0)
    for z in (-6.0, 1.0):                                   # portholes, and the day they went out in 1907
        b.cyl([x0 - 0.1, 20.0, z], [4.0, 0.5, 4.0], blue, r=[0.0, 0.0, math.pi / 2.0], collide=False)
        b.cyl([x0 - 0.2, 20.0, z], [3.0, 0.6, 3.0], "#8fd0f0", r=[0.0, 0.0, math.pi / 2.0], collide=False)
    on_wall(b, "x-", x0, 9.0, 21.4, 7.0, 7.0, 0.2, WHITE, dec="sea_mural1")
    slab(b, rect(ix0, ix1, z0 + T, iz1), c, 0.6, CREAM)
    _gable(b, rect(x0, x1, z0, z1), c, [RED, "#c82e2a"], along="z", tiers_n=6, rise=1.4)
    on_wall(b, "z+", z1, 164.0, 24.6, 15.0, 2.4, 0.4, blue, dec=sign_decal("LIFEBOAT", blue, WHITE, 6.2))
    b.cyl([164.0, 38.4, z1 - 4.0], [0.4, 6.0, 0.4], WHITE, collide=False)
    on_wall(b, "z-", z0, 164.0, 25.2, 11.0, 1.6, 0.4, blue, dec=sign_decal("LIFEBOAT (KNOCK)", blue, WHITE, 6.8))
    interior(b, rect(ix0, ix1, z0, iz1), f, c - 0.6, "#e8f0f4", sides=("x-", "x+", "z+"),
             holes={"z+": [(155.6, 172.4, f - 1.0, 22.0)], "x-": [(6.0, 12.0, f - 1.0, 15.0), (18.0, 26.0, 14.0, 20.0)]})
    paint(b, "x", z0, 1, ix0 + PAINT, ix1 - PAINT, f, CEIL, "#e8f0f4")
    paint(b, "x", z0 + T, 1, ix0 + PAINT, ix1 - PAINT, PROM, c - 0.6, "#e8f0f4", [(160.0, 168.0, PROM - 0.1, 23.6)])
    tiled(b, rect(ix0, ix1, z0, iz1), f, "#c8c4b8", "sea_cobble", 10.0)
    # the way in from the beach, at the side
    flight(b, "x", x0 - 7.0, x0, 5.6, 12.4, shore(x0 - 4.0, 9.0), f, PAVE, fill=0.4, rise=1.2)
    # the gallery at the back, its stair down
    slab(b, rect(ix0, ix1, z0 + T, -2.0), PROM, 1.0, PLANK)
    tiled(b, rect(ix0, ix1, z0 + T, -2.0), PROM, PLANK, "planks", 8.0)
    ironwork(b, "x", -2.2, ix0 + 6.4, ix1, PROM)
    flight(b, "z", 13.6, -2.0, ix0, ix0 + 6.0, f, PROM, PLANK, fill=f, rise=1.2)
    # the boat, on her cradle: up the steps and you are aboard
    bx = 166.0
    hull = [B(0.0, 1.6, 0.0, 4.4, 1.4, 20.0, "#ff7a1e"), B(0.0, 3.0, 0.0, 7.4, 2.8, 23.0, blue), B(0.0, 5.8, 0.0, 8.0, 0.6, 24.0, "#ff7a1e"),
            B(-3.7, 6.4, 0.0, 0.6, 1.6, 24.0, WHITE), B(3.7, 6.4, 0.0, 0.6, 1.6, 24.0, WHITE), B(0.0, 6.4, 11.7, 6.8, 1.6, 0.6, WHITE), B(0.0, 3.4, 12.7, 4.6, 3.6, 2.4, blue), B(0.0, 7.0, 12.6, 4.0, 1.4, 1.8, WHITE)]
    cabin = [B(-2.6, 6.4, 3.0, 0.5, 7.4, 7.0, WHITE), B(2.6, 6.4, 3.0, 0.5, 7.4, 7.0, WHITE), B(0.0, 6.4, 6.3, 4.7, 3.2, 0.5, WHITE), B(0.0, 9.6, 6.3, 4.7, 3.0, 0.2, GLASS, m="glass", a=0.4),
             B(0.0, 12.6, 6.3, 4.7, 1.2, 0.5, WHITE), B(0.0, 13.8, 2.6, 6.6, 0.6, 9.0, "#ff7a1e"), C(0.0, 14.4, 2.0, 0.4, 4.0, 0.4, STEEL)]
    cradle = [B(0.0, 0.0, dz, 6.0, 1.6, 1.4, IRON) for dz in (-7.0, 0.0, 7.0)]
    stamp(b, hull + cabin + cradle, bx, 14.0, f)
    on_wall(b, "x-", bx - 4.0, 13.0, f + 4.6, 9.0, 1.5, 0.14, blue, dec=sign_decal("NOT TODAY THANK YOU", blue, WHITE, 6.0), collide=False)
    for k in range(4):
        box(b, 160.0, 162.2, f, f + 1.65 * (k + 1), 14.6 - k * 2.0, 16.6 - k * 2.0, PLANK_B)
    for x, z, key, y, q in ((ix0 + 1.6, 18.6, "oilskins", f, 1), (ix0 + 1.6, 22.0, "oilskins", f, 1), (ix0 + 1.6, 25.4, "life_jackets", f, 1), (173.0, -4.0, "life_jackets", PROM, 3), (173.0, -9.0, "oilskins", PROM, 3),
                            (155.0, -10.0, "fire_bell", PROM, 0), (154.6, 28.4, "buoy", f, 0),
                            (173.2, -11.0, "megaphone", PROM, 3), (158.0, -8.4, "payscope", PROM, 0), (166.0, 6.0, "rope_coil", f + 6.4, 0), (170.6, -5.0, "wine_crate", f, 0), (166.0, -8.0, "crab_pot", f, 0)):
        place(b, key, x, z, y, q)
    _strip(b, 156.0, 172.0, 22.0, c - 0.6, "#eaf8ff", 0.7)
    _strip(b, 156.0, 172.0, -7.0, 13.0, WARM, 0.5)
    _strip(b, 156.0, 172.0, 4.0, c - 0.6, "#eaf8ff", 0.7)
    room(b, "the lifeboat house", rect(ix0, ix1, z0, iz1), f, 24.0, (160.0, f, 24.0))
    # the slip: in steps so shallow you would not know
    n = 12
    for k in range(n):
        za, zb = z1 + k * 3.2, z1 + (k + 1) * 3.2
        top = f - (k + 1) * (f + 1.4) / n
        box(b, 156.4, 171.6, -2.6, top, za, zb, ("#c8bca8", "#b8ac98")[k % 2])
        for x in (161.0, 167.0):
            box(b, x - 0.3, x + 0.3, top, top + 0.16, za, zb, STEEL, collide=False)


# ================================================================ the smugglers' cave
def _cave(b: ArenaArea, rng: random.Random) -> None:
    """The cave inside the headland: a pool the tide fills, a hole in the
    roof it sometimes comes out of, honest goods, and sea glass that
    lights itself."""
    x0, x1, z0, z1 = CAVERN
    rock = (CAVE, "#968c7c", "#7e7668", "#a09684")
    # rough walls
    crag(b, rng, "x+", x0, z0, POOL[2], S0, CAVE_TOP, every=6.0, depth=(0.5, 1.8), colours=rock, dec="", skip=0.1)
    crag(b, rng, "z+", z0, x0 + 2.0, GALLERY[0], S0, CAVE_TOP, every=6.0, depth=(0.5, 1.8), colours=rock, dec="", skip=0.1)
    crag(b, rng, "x-", x1, z0, -10.0, S0, CAVE_TOP, every=6.0, depth=(0.5, 1.8), colours=rock, dec="", skip=0.1)
    crag(b, rng, "z+", z0, GALLERY[0], x1, 13.2, CAVE_TOP, every=6.0, depth=(0.5, 1.4), colours=rock, dec="", skip=0.1)
    crag(b, rng, "x-", x1, GALLERY[2] + 12.4, GALLERY[3], S0, 12.8, every=6.0, depth=(0.4, 1.2), colours=rock, dec="", skip=0.1)
    crag(b, rng, "z+", GALLERY[2], GALLERY[0], GALLERY[1], S0, 12.8, every=7.0, depth=(0.4, 1.2), colours=rock, dec="", skip=0.1)
    # the floor: sand the sea brought in; steps up out of the pool
    for piece in carve(rect(x0, x1, z0, z1), [POOL]):
        tiled(b, piece, S0, SAND_B, "sea_ripple", 12.0)
    tiled(b, GALLERY, S0, "#c8b088", "sea_cobble", 11.0)
    tiled(b, CAVE_LINK, S0, SAND_B, "sea_prints", 10.0)
    tiled(b, CAVE_EAST, S0, SAND_C, "sea_prints", 12.0)
    tiled(b, rect(CHANNEL[1], MOUTH[1], MOUTH[2], 44.0), S0, "#c8b898", "sea_cobble", 9.0)
    box(b, -149.0, -146.0, BED, 0.8, -28.0, -14.0, ROCK)
    box(b, -152.0, -149.0, BED, -0.8, -28.0, -14.0, ROCK)
    # teeth: up from the floor, down from the roof (they meet, here and there)
    for x, z, w in ((-141.0, -41.0, 3.4), (-131.6, -26.0, 3.0), (-160.0, -44.0, 3.2)):
        box(b, x - w, x + w, S0, S0 + 2.2, z - w * 0.9, z + w * 0.9, "#968c7c")
        box(b, x - w * 0.64, x + w * 0.64, S0 + 2.2, CAVE_TOP - 3.0, z - w * 0.6, z + w * 0.6, CAVE)
        box(b, x - w * 0.95, x + w * 0.95, CAVE_TOP - 3.0, CAVE_TOP, z - w * 0.9, z + w * 0.9, "#968c7c")
    for x, z, h in ((-165.0, -40.0, 3.6), (-152.0, -47.0, 2.8), (-147.0, -37.6, 4.0), (-128.0, -44.6, 3.4), (-136.0, -18.0, 3.0), (-164.0, -28.0, 3.2), (-149.0, -12.0, 3.6), (-128.0, -12.0, 2.6), (-137.0, -48.0, 3.0)):
        b.add("cone", [x, CAVE_TOP - h / 2.0, z], [2.2, h, 2.2], "#a09684", r=[math.pi, 0.0, 0.0], collide=False)
    # sea glass, in bunches, lit from inside
    glow = ("#58ffe0", "#ff8ad8", "#8ab8ff", "#b8ff8a")
    for k, (x, z, y) in enumerate(((-168.2, -46.0, S0), (-126.4, -34.0, S0), (-144.0, -50.0, S0), (-126.6, -14.0, S0), (-137.6, -41.6, S0), (-160.2, -47.6, S0), (-167.0, -36.4, S0), (-146.6, -9.4, S0))):
        c = glow[k % 4]
        for dx, dz, h in ((0.0, 0.0, 2.4), (0.8, 0.4, 1.5), (-0.6, 0.6, 1.8)):
            b.box([x + dx, y + h / 2.0, z + dz], [0.6, h, 0.6], c, material="neon", collide=False)
    # the business end: a table with the plan on it, hammocks, the goods, a boat
    stamp(b, fx.table(6.0, 4.0, top=TIMBER, legs=TIMBER_D), -133.0, -37.0, S0)
    b.box([-133.0, S0 + 3.03, -37.0], [5.0, 0.06, 3.2], CREAM, collide=False, decal="sea_chart")["dw"] = 1
    for x, z, q in ((-128.4, -48.6, 0), (-151.0, -39.0, 1)):
        stamp(b, [B(0.0, 0.0, 0.0, 4.4, 2.4, 2.4, TIMBER, dec="sea_crate"), B(0.6, 2.4, 0.0, 2.6, 2.0, 2.2, "#a87848", dec="sea_crate")], x, z, S0, q)
    stamp(b, [B(0.0, 0.0, 0.0, 3.6, 0.6, 9.4, TIMBER), B(-2.1, 0.6, 0.0, 0.5, 1.6, 9.4, "#3a6a8a"), B(2.1, 0.6, 0.0, 0.5, 1.6, 9.4, "#3a6a8a"), B(0.0, 0.6, -4.5, 3.7, 1.6, 0.5, "#3a6a8a"),
              B(0.0, 0.6, 5.0, 2.4, 1.8, 1.0, "#3a6a8a"), B(0.0, 1.3, 0.0, 3.7, 0.24, 1.0, PLANK)], -163.6, -13.6, SEA - 0.77)
    for x, z, key, y, q in ((-134.6, -36.6, "lantern", S0 + 3.0, 0), (-131.6, -37.4, "bottle_note", S0 + 3.0, 0), (-127.4, -40.6, "treasure_chest", S0, 3), (-139.0, -31.0, "wine_barrel", S0, 0),
                            (-136.4, -30.0, "wine_barrel", S0, 0), (-144.0, -44.4, "treasure_chest", S0, 0), (-166.6, -49.0, "oars", S0, 0), (-127.0, -20.6, "crab_pot", S0, 1),
                            (-142.6, -20.0, "crab", S0, 3), (-143.0, -12.0, "conch", S0, 0), (-153.0, -36.8, "anchor", S0, 0), (-136.0, 9.0, "crab_pot", S0, 0),
                            (-126.0, -4.4, "buoy", S0, 0), (-150.0, 20.0, "crab_pot", S0, 1), (-127.0, -55.0, "wine_crate", S0, 0), (-130.0, -76.4, "wine_barrel", S0, 0), (-133.4, -76.6, "wine_barrel", S0, 0), (-140.0, -76.0, "treasure_chest", S0, 0), (-126.0, -61.6, "ships_wheel", S0, 3)):
        place(b, key, x, z, y, q)
    for x, y, z, w in ((x1, 9.0, -30.0, "x-"), (x1, 9.0, -46.0, "x-"), (x0, 9.0, -40.0, "x+"), (-146.0, 8.4, GALLERY[2], "z+"), (-132.0, 8.4, GALLERY[2], "z+"), (CAVE_LINK[0], 8.4, 4.0, "x+"),
                       (-118.0, 8.4, CAVE_EAST[2], "z+"), (CHANNEL[0], 8.0, 4.0, "x+")):
        _lantern(b, x, y, z, wall=w)
    on_wall(b, "z+", GALLERY[2], -140.0, 10.6, 11.0, 2.0, 0.24, TIMBER, dec=sign_decal("NOTHING TO SEE HERE", TIMBER, "#f4e0b0", 5.0))
    # the blowhole's rim up top, its rope, its notice
    y = 22.0
    hx0, hx1, hz0, hz1 = BLOWHOLE
    for a, c, za, zb in ((hx0 - 1.2, hx0, hz0 - 1.2, hz1 + 1.2), (hx1, hx1 + 1.2, hz0 - 1.2, hz1 + 1.2), (hx0, hx1, hz0 - 1.2, hz0), (hx0, hx1, hz1, hz1 + 1.2)):
        box(b, a, c, y, y + 0.9, za, zb, CHALK_D)
    stamp(b, [B(0.0, 0.0, 0.0, 0.5, 5.4, 0.5, TIMBER), B(0.0, 3.0, 0.4, 5.6, 3.0, 0.3, WHITE, dec=sign_decal("BLOWHOLE. STAND BACK. FURTHER", WHITE, RED, 1.9))], hx1 + 4.4, hz1 + 3.4, y)
    room(b, "the smugglers' cave", CAVERN, S0 - 5.0, S0 + 8.0, (-136.0, S0, -24.0))
    room(b, "the smugglers' store", GALLERY, S0, S0 + 6.0, (-140.0, S0, -65.0))


# ================================================================ moving things
N_, E_, S_, W_ = math.pi, math.pi / 2.0, 0.0, -math.pi / 2.0      # which way somebody faces

# the people in the scenes, by place: (what they are doing, x, y, z, facing)
FOLK = {
    "sands": [("towel", -27.0, 0.0, 52.0, S_), ("dig", -33.5, 0.0, 46.4, E_), ("towel", 64.0, 0.0, 49.4, S_), ("towel", 97.0, 0.0, 51.0, S_), ("dig", 79.0, 0.0, 48.0, W_), ("photo", 57.0, 0.0, 50.0, N_),
              ("paddle", 92.0, -0.8, 60.0, S_), ("paddle", -44.0, -0.8, 60.0, S_), ("wave", -12.0, 0.0, 51.0, S_), ("cone", 126.6, 1.6, 9.0, S_), ("talk", 30.0, 0.0, 50.0, N_)],
    "front": [("bench", -82.4, 14.0, -17.1, S_), ("bench", -79.4, 14.0, -17.1, S_), ("bench", -33.0, 14.0, -17.1, S_), ("bench", 109.6, 14.0, -17.1, S_), ("knit", 112.4, 14.0, -17.1, S_),
              ("photo", -57.0, 14.0, -17.4, S_), ("talk", -66.0, 14.0, -26.6, E_), ("talk", -63.0, 14.0, -26.6, W_), ("chips", 46.6, 14.0, -23.6, S_), ("busk", 33.0, 14.0, -29.0, S_), ("sweep", 12.0, 14.0, -29.0, E_),
              ("spy", 147.4, 14.0, -17.4, S_), ("cone", 90.6, 14.0, -24.6, S_), ("bench", 129.0, 14.4, -30.7, S_), ("talk", -106.0, 14.0, -36.6, S_)],
    "indoors": [("polish", 13.0, 2.4, -36.9, S_), ("sip", 25.9, 2.4, -25.8, W_), ("sip", 17.2, 2.4, -25.0, N_), ("desk", -46.2, 16.0, -68.6, W_), ("polish", -31.4, 16.0, -60.6, S_), ("cook", -33.4, 16.0, -75.4, S_),
                ("knit", -122.9, 35.0, -123.4, W_), ("spy", -170.9, 35.0, -69.6, W_), ("desk", 34.4, 14.5, 7.4, W_), ("talk", 30.0, 14.5, 101.4, W_), ("sip", -131.6, 2.4, -32.6, N_), ("talk", -135.9, 2.4, -32.8, E_)],
    "town": [("cook", 52.0, 15.6, -65.0, N_), ("talk", 58.6, 15.6, -64.9, S_), ("roll", 86.0, 15.6, -75.3, S_), ("chips", 44.0, 15.0, -47.4, S_), ("talk", 72.4, 15.0, -46.5, E_), ("talk", 75.4, 15.0, -46.5, W_), ("sweep", 24.0, 15.6, -55.0, W_)],
    "pier": [("cone", 35.9, 14.0, 55.6, W_), ("wave", 10.2, 14.0, 66.0, E_), ("talk", 10.0, 14.0, 88.6, E_), ("talk", 13.0, 14.0, 88.6, W_), ("cheer", 49.4, 14.0, 92.5, E_), ("bench", 7.3, 14.0, 65.0, E_), ("bench", 40.7, 14.0, 27.0, W_),
             ("bench", -14.0, 14.0, 142.9, N_), ("photo", 64.0, 14.0, 126.0, S_), ("spy", 71.6, 14.0, 92.6, E_)],
    "top": [("sweep", -75.0, 35.0, -126.6, E_), ("photo", -64.0, 35.0, -129.4, N_), ("cone", -36.0, 35.0, -128.0, S_), ("bench", 51.0, 35.0, -106.5, S_), ("bench", 53.6, 35.0, -106.5, S_), ("spy", 84.0, 35.0, -110.4, S_),
            ("paint", 88.0, 35.0, -116.0, S_), ("bench", -136.0, 35.0, -84.1, N_), ("wave", -152.0, 15.0, -2.0, S_), ("polish", -144.6, 15.0, 4.0, S_), ("sip", -130.0, 22.0, -18.0, S_), ("dig", -126.0, 9.4, 23.0, W_)],
    "huts": [("paint", 78.6, 3.6, 2.6, N_), ("knit", 101.0, 4.0, -7.0, S_), ("spy", 125.6, 4.0, -6.6, S_), ("flag", 167.0, 12.4, 10.0, S_), ("sweep", 160.0, 6.0, 26.0, S_)],
}

# the ones who are on their way somewhere, and back
WAYS = [[(-66.0, 14.0, -22.0), (-40.0, 14.0, -20.0), (-13.0, 14.0, -21.0)], [(48.0, 14.0, -21.0), (90.0, 14.0, -19.0), (122.0, 14.0, -21.0)],
        [(-36.0, 35.0, -109.0), (-38.0, 35.0, -110.0), (-38.0, 35.0, -126.0), (-39.0, 35.0, -127.0), (-109.0, 35.0, -127.0), (-110.0, 35.0, -126.0), (-110.0, 35.0, -106.0)],
        [(36.0, 15.0, -46.0), (37.0, 15.0, -44.0), (93.0, 15.0, -43.0), (99.0, 15.0, -46.0)],
        [(-39.0, 0.0, 47.0), (-37.0, 0.0, 46.0), (-24.0, 0.0, 46.0), (-18.0, 0.0, 52.0), (13.0, 0.0, 49.0), (39.0, 0.0, 49.0)], [(0.0, 14.0, 139.0), (66.0, 14.0, 139.0)],
        [(-90.0, 15.0, -98.0), (-58.0, 15.0, -96.0), (-22.0, 15.0, -97.0), (-20.0, 15.0, -98.0)]]


def _rigs(b: ArenaArea) -> None:
    """Everything that moves (the script's kinds; none of it is solid)."""
    # ---- the bay
    line, half = [], []
    for i, (x0, x1) in enumerate(BANDS):
        x1 = min(x1, 168.0)
        if i:
            line.append(((x0 + x1) / 2.0, 0.0, _strips(i)[3][1]))
            half.append(round((x1 - x0) / 2.0, 2))
    rig(b, "sea_surf", 0.0, 0.0, 60.0, shore_path=line, half=half)
    rig(b, "sea_steamer", 0.0, 0.0, 262.0, a_p=(-430.0, 0.0, 262.0), b_p=(430.0, 0.0, 262.0))
    rig(b, "sea_yachts", 0.0, 0.0, 330.0)
    rig(b, "sea_plane", 0.0, 96.0, 20.0, r=165.0)
    rig(b, "sea_cloud", -60.0, 46.0, 80.0, floor=0.0, sky_path=[(-34.0, 46.0, 66.0), (-84.0, 48.0, 58.0), (-112.0, 46.0, 96.0), (-66.0, 47.0, 126.0), (-36.0, 46.0, 104.0)])
    rig(b, "sea_blowhole", -157.0, 22.9, -21.0, sea_p=(-157.0, SEA, -21.0))
    rig(b, "sea_lamp", 184.0, 17.4, 146.0, every=5.0)
    rig(b, "sea_bathers", -62.0, 0.0, 70.0, raft_p=(104.0, 0.7, 104.0), guard_p=(114.0, shore(114.0, 62.0) + 10.4, 62.3), ring_path=[(128.0, 0.0, 84.0), (-36.0, 0.0, 88.0), (152.0, 0.0, 76.0)])
    # ---- the gulls
    lx, lz = LIGHT
    rig(b, "sea_admiral", lx, 75.8, lz, yaw=0.9, s=3.4, bay_p=(-10.0, 82.0, 10.0))
    for p, at in (((24.0, 20.0, 60.0), [(43.7, 17.7, 56.0), (43.7, 17.7, 61.0), (43.7, 17.7, 76.0), (4.3, 17.7, 58.0), (4.3, 17.7, 73.0)]),
                  ((24.0, 36.0, 26.0), [(22.0, 34.5, 10.0), (26.0, 34.5, 13.0), (24.0, 34.5, 40.0), (20.6, 34.5, 43.0)]),
                  ((-63.0, 50.0, -48.0), [(-84.0, 49.2, -48.6), (-76.0, 49.2, -48.6), (-58.0, 49.2, -48.6), (-50.0, 49.2, -48.6), (-42.0, 49.2, -48.6)]),
                  ((51.0, 40.0, -71.0), [(38.0, 34.0, -71.0), (41.0, 34.0, -71.6), (60.0, 34.0, -70.6), (64.0, 34.0, -71.2)]),
                  ((50.0, 12.0, 80.0), [(-16.0, 10.0, 74.8), (47.0, 10.0, 82.8), (122.0, 10.0, 84.8)]),
                  ((-176.0, 28.0, 103.0), [(-186.0, 27.2, 99.0), (-182.0, 27.2, 106.0), (-175.0, 27.2, 101.0), (-170.0, 27.2, 107.0), (-164.0, 27.2, 99.6), (-178.0, 27.2, 104.0)]),
                  ((-48.0, 13.0, 22.0), [(-40.9, 11.4, 6.5), (-61.0, 11.4, 37.5), (-65.5, 11.4, 17.0)]),
                  ((-66.0, 39.0, -104.0), [(-100.0, 38.7, -103.7), (-88.0, 38.7, -103.7), (-32.0, 38.7, -103.7), (-22.0, 38.7, -103.7)])):
        rig(b, "sea_perch", *p, sit_path=at, n=len(at))
    rig(b, "sea_wheel", -60.0, 62.0, 72.0, n=6, r=34.0)
    rig(b, "sea_wheel", 60.0, 70.0, -92.0, n=5, r=30.0)
    rig(b, "sea_wheel", -176.0, 46.0, 104.0, n=5, r=17.0)
    # ---- the beach
    rx0, rx1, rz0, rz1 = DONKEYS
    a, c, e, g = rx0 + 3.8, rx1 - 3.8, rz0 + 3.6, rz1 - 3.6
    rig(b, "sea_donkeys", 138.0, 0.8, 24.0, hi=1.6, lo=0.8, step_p=(138.0, 0.0, 20.0),
        ring_path=[(a + 2.4, 0.0, e), (c - 2.4, 0.0, e), (c, 0.0, e + 2.4), (c, 0.0, g - 2.4), (c - 2.4, 0.0, g), (a + 2.4, 0.0, g), (a, 0.0, g - 2.4), (a, 0.0, e + 2.4)])
    px, pz = 111.0, 20.0
    rig(b, "sea_punch", px, shore(px, pz) + 7.6, pz + 0.8, seat=1.9,
        seat_path=[(px + dx, shore(px, pz + 9.0 + k * 4.4), pz + 9.0 + k * 4.4) for k in range(3) for dx in ((-2.3, 0.0, 2.3), (-2.2, 1.4), (-1.0, 2.2))[k]])
    for area, y, n in ((rect(-88.0, -66.0, 46.0, 54.0), 0.0, 4), (rect(52.0, 76.0, 46.5, 53.0), 0.0, 3), (rect(12.0, 42.0, 46.0, 57.0), 0.0, 4), (rect(58.0, 79.0, 108.8, 115.2), 0.3, 3)):
        rig(b, "sea_crabs", (area[0] + area[1]) / 2.0, y, (area[2] + area[3]) / 2.0, in_rect=area, n=n)
    rig(b, "sea_buried", -4.0, 1.3, 20.2, toes_p=(-4.0, 1.5, 28.4))
    rig(b, "sea_kraken", -70.9, 5.0, 10.9, yaw=-0.5)
    rig(b, "sea_deckchair", 131.0, 0.0, 46.0, yaw=2.4)
    # ---- the pier
    rig(b, "sea_carousel", CAROUSEL[0], PIER + 1.2, CAROUSEL[1])
    rig(b, "sea_slide", SKELTER[0], 24.0, SKELTER[1], slide_path=list(SLIDE),
        back_path=[(69.8, PIER, 96.2), (69.8, PIER, 92.0), (43.0, PIER, 92.0), (43.0, PIER, 122.6), (59.0, PIER, 122.6), (59.0, PIER, 116.0)])
    for z in (15.0, 37.0):
        rig(b, "sea_pennies", 24.0, 17.8, z)
    fronts = []
    for z in (3.2, 48.8):
        fronts += [((13.0, 33.5, z), (35.0, 33.5, z)), ((13.0, 28.0, z), (35.0, 28.0, z)), ((13.0, 28.0, z), (13.0, 33.5, z)), ((35.0, 28.0, z), (35.0, 33.5, z))]
    rig(b, "sea_bulbs", 24.0, 30.0, 26.0, gap=1.1, from_path=[p for p, _ in fronts], to_path=[q for _, q in fronts])
    wires = [((9.6, 28.5, -18.8), (38.4, 28.5, -18.8)), ((6.0, 28.8, 95.8), (38.0, 28.8, 95.8))]
    rig(b, "sea_bulbs", 24.0, 28.0, 40.0, gap=1.3, from_path=[p for p, _ in wires], to_path=[q for _, q in wires], colours=["#ffe86a", "#ffffff"])
    wires = [((x, 25.6, za), (x, 25.6, zb)) for x in (6.4, 41.6) for za, zb in ((14.0, 38.0), (38.0, 78.0))]
    rig(b, "sea_bulbs", 24.0, 25.0, 46.0, gap=1.7, sag=1.4, from_path=[p for p, _ in wires], to_path=[q for _, q in wires], colours=["#ffe86a"])
    lamps = [(-88.0, -64.0), (-64.0, -40.0), (-40.0, -16.0), (56.0, 80.0), (80.0, 104.0), (104.0, 128.0), (128.0, 152.0)]
    flags = [((p, 25.6, -16.4), (q, 25.6, -16.4)) for p, q in lamps] + [((33.0, 25.6, -46.0), (70.0, 25.6, -46.0)), ((70.0, 25.6, -46.0), (102.4, 25.6, -46.0))] + \
            [((-64.0, 25.6, -16.4), (-64.0, 29.0, -39.6)), ((-40.0, 25.6, -16.4), (-48.0, 29.0, -39.6))]
    rig(b, "sea_bunting", 0.0, 25.0, -24.0, reach=190.0, from_path=[p for p, _ in flags], to_path=[q for _, q in flags])
    flags = [((-23.0, 25.6, 87.0), (3.8, 31.0, 98.0)), ((71.0, 25.6, 87.0), (40.2, 31.0, 98.0)), ((-23.0, 25.6, 143.0), (3.8, 31.0, 135.0)), ((71.0, 25.6, 143.0), (40.2, 31.0, 135.0))]
    flags += [((BANDSTAND[0] + s * 9.0, 45.6, BANDSTAND[1] + 4.0), (BANDSTAND[0] + s * 24.0, 41.0, BANDSTAND[1] + 20.0)) for s in (-1.0, 1.0)]
    rig(b, "sea_bunting", 20.0, 30.0, 40.0, reach=220.0, from_path=[p for p, _ in flags], to_path=[q for _, q in flags])
    gx0, gx1, gz0, gz1 = GHOST
    rig(b, "sea_ghosts", (gx0 + gx1) / 2.0, 14.4, 116.0, in_rect=rect(gx0 + 3.0, gx1 - 3.0, gz0 + 3.0, gz1 - 3.0), beast_p=(-21.1, 20.0, 110.0), chair_p=(-16.0, 14.4, 122.0))
    rig(b, "sea_show", 22.0, 17.3, 125.4, spot_p=(22.0, 29.6, 109.0), seat_path=[(17.32, 16.6, 111.7), (20.44, 16.6, 111.7), (26.68, 16.6, 111.7)])
    rig(b, "sea_anglers", 30.0, PIER, 144.0, at_path=[(16.6, PIER, 144.2), (34.6, PIER, 144.2), (48.6, PIER, 144.2), (92.4, STAGE_Y, 121.0)], yaws=[S_, S_, S_, E_])
    rig(b, "sea_strength", 54.0, PIER, 88.4, at_p=(54.0, PIER, 92.6))
    # ---- the front and the town
    rig(b, "sea_drippy", -37.6, 24.1, -30.0, hatch_p=(-38.2, 16.2, -27.3), queue_path=[(-38.4, PROM, -24.4), (-38.0, PROM, -21.9), (-38.6, PROM, -19.5)])
    rig(b, "sea_cliffrail", 18.0, 26.0, -88.0, low_p=(18.0, 17.5, -66.9), high_p=(18.0, 35.1, -109.2), gap=5.8)
    rig(b, "sea_golf", 146.0, 26.0, -74.0, sails_p=(146.0, 31.0, -46.4), spout_p=(139.0, 33.8, -74.2), lava_p=(146.0, 38.0, -98.2),
        tee_path=[(120.8, 15.0, -51.8), (122.0, 35.0, -142.2)], cup_path=[(168.6, 15.0, -51.8), (152.4, 35.0, -142.2)])
    rig(b, "sea_fish", -78.0, 7.7, -30.0, tank_path=[(-91.9, 7.9, -29.0), (-64.1, 7.9, -29.0), (-83.4, 7.9, -37.9)], long=[8.0, 8.0, 5.0], axes=["z", "z", "x"],
        shark_p=(-71.4, 7.8, -37.8), jelly_p=(-78.0, 7.7, -28.0))
    rig(b, "sea_counting", -47.0, S0, -30.0, tally_p=(-47.0, 7.9, -39.52), desk_p=(-45.8, S0, -30.9), seat=1.5, heap_p=(-41.6, S0, -36.4), shelf_p=(-40.3, S0, -31.0), door_p=(-41.4, S0, -23.6))
    rig(b, "sea_dancers", -90.0, F1, -66.0, in_rect=rect(-104.0, -75.6, -77.0, -55.0), lamp_p=(-89.8, 39.8, -66.0))
    rig(b, "sea_washing", -89.0, 48.0, -86.0, from_path=[(-98.0, 49.0, -86.0), (-41.0, 12.3, -62.0)], to_path=[(-80.0, 49.0, -86.0), (-31.0, 12.3, -62.0)], n=5)
    # ---- the cliff top
    bx, bz = BANDSTAND
    rig(b, "sea_band", bx, TOP + 2.4, bz, at_path=[(bx - 4.0, TOP + 2.4, bz - 0.6), (bx, TOP + 2.4, bz - 2.0), (bx + 4.2, TOP + 2.4, bz - 0.6), (bx + 2.6, TOP + 2.4, bz - 5.6), (bx, TOP + 2.4, bz + 5.4)], yaws=[S_, S_, S_, S_, N_])
    rig(b, "sea_kites", 66.0, 46.0, -126.0, at_path=[(58.0, TOP, -123.0), (74.0, TOP, -126.0), (94.0, TOP, -117.0), (46.0, TOP, -124.0)])
    rig(b, "sea_train", -57.5, TOP + 0.3, -118.0, cow_p=(-50.6, TOP + 4.2, -143.6),
        line_path=[(-67.7, TOP + 0.3, -124.3), (-47.2, TOP + 0.3, -124.3), (-45.25, TOP + 0.3, -122.4), (-45.25, TOP + 0.3, -113.7), (-47.2, TOP + 0.3, -111.8), (-67.7, TOP + 0.3, -111.8), (-69.7, TOP + 0.3, -113.7), (-69.7, TOP + 0.3, -122.4)])
    rig(b, "sea_foghorn", -160.0, 37.0, -32.0)
    for x, y, z, w, h, cs in ((-63.0, 56.0, HOTEL[3] - 1.5, 7.0, 4.0, [RED, WHITE, RED]), (24.0, 46.3, 26.0, 5.0, 3.0, [YELLOW, "#7a2ac0"]), (59.0, 64.9, 107.0, 5.0, 3.0, [WHITE, RED]),
                                 (164.0, 41.2, LIFEBOAT[3] - 4.0, 6.0, 3.6, [RED, WHITE, "#2f7ae0"])):
        rig(b, "pp_flag", x, y, z, w=w, h=h, colours=cs)
    # ---- everybody else
    for n, (name, people) in enumerate(FOLK.items()):
        xs, zs = [p[1] for p in people], [p[3] for p in people]
        cx, cz = (min(xs) + max(xs)) / 2.0, (min(zs) + max(zs)) / 2.0
        rig(b, "sea_folk", cx, 14.0, cz, reach=round(max(max(xs) - cx, max(zs) - cz) + 20.0, 1), seed=n * 7, does=[p[0] for p in people],
            at_path=[(p[1], p[2], p[3]) for p in people], yaws=[round(p[4], 3) for p in people])
    rig(b, "sea_walkers", 0.0, 20.0, -40.0, reach=200.0, ways=[[b.at(*p) for p in way] for way in WAYS])


# ================================================================ what the rules need to know
SPAWNS = [(-25.0, PROM, -30.0), (-3.0, TOWN, -54.0), (66.0, PROM, -24.0), (134.0, PROM, -22.4), (-60.0, PROM, -25.0), (-48.0, 1.6, 11.6), (24.0, S0, -8.0), (109.6, 0.8, 25.2),
          (24.0, PIER, 81.0), (22.0, PIER, 90.0), (-56.0, F1, -53.0), (-90.0, F1, -61.0), (-32.0, TOP, -118.0), (44.0, TOP, -122.0), (168.0, 20.0, -73.0), (-139.0, S0, -23.0)]


HIDES = [
    # under the promenade
    (S0, -88.0, -36.0), (S0, -66.0, -22.0), (S0, -52.0, -36.0), (S0, -40.0, -24.0), (S0, 8.4, -27.5), (S0, 30.0, -36.0), (S0, 28.0, -20.0), (S0, 62.0, -34.0), (S0, 52.0, -34.0),
    (S0, 80.0, -27.0), (S0, 114.0, -24.0), (S0, 145.0, -26.0), (S0, -106.0, -60.0), (S0, -104.0, -30.0), (S0, -76.0, -74.0),
    # the hotel, from the cellar up
    (S0, -60.0, -84.0), (S0, -22.0, -78.0), (S0, -36.0, -58.0), (F1, -106.0, -86.0), (F1, -74.0, -86.0), (F1, -104.0, -52.0), (F1, -65.0, -80.0), (F1, -47.0, -88.0), (F1, -40.0, -52.0), (F1, -18.0, -58.0),
    (F1, -18.0, -78.0), (F1, -38.0, -80.0), (F2, -106.0, -84.0), (F2, -56.6, -45.5), (F2, -37.6, -50.0), (F2, -27.0, -56.0), (F2, -40.0, -70.0), (F2, -20.0, -74.0), (F2, -47.6, -80.0), (ROOF, -90.0, -84.0),
    (ROOF, -30.0, -64.0), (ROOF, -104.0, -74.0),
    # the town
    (TOWN, -100.0, -98.0), (TOWN, -30.0, -97.0), (TOWN, 70.0, -80.0), (TOWN, 102.0, -74.0), (TOWN, 58.0, -96.0), (15.6, 41.0, -84.0), (15.6, 62.0, -78.0), (15.6, 42.0, -56.0), (15.6, 78.0, -80.0), (15.6, 94.0, -68.0),
    (15.6, 26.0, -55.0),
    # the promenade
    (PROM, -100.0, -39.0), (PROM, -84.0, -28.0), (PROM, -44.0, -36.0), (PROM, 86.0, -37.0), (PROM, 130.0, -28.0), (PROM, 156.0, -38.0), (2.8 + PROM, 106.0, -33.0),
    # the headland and the cave
    (S0, -128.0, -24.0), (S0, -148.0, -44.0), (S0, -164.0, -46.0), (S0, -152.0, -66.0), (S0, -128.0, -72.0), (S0, -130.0, 6.0), (S0, -152.0, 30.0), (TOP, -160.0, -66.0), (TOP, -158.0, -86.0),
    (29.0, -168.0, -38.0), (29.0, -120.0, -52.0), (22.0, -124.0, -24.0), (22.0, -166.0, -12.0), (15.0, -168.0, 2.0), (15.0, -120.0, 4.0), (9.4, -118.0, 22.0), (5.0, -120.0, 38.0),
    # the cliff top
    (TOP, -142.0, -121.0), (TOP, -124.0, -129.0), (59.0, -150.0, -135.0), (59.0, -134.0, -124.0), (TOP, -100.0, -131.3), (TOP, -84.0, -136.0), (TOP, -64.0, -138.0), (TOP, -44.0, -140.0), (TOP, -92.0, -120.0),
    (TOP, -44.0, -122.0), (TOP, -28.0, -122.0), (2.4 + TOP, -16.0, -133.0), (TOP + 0.6, 12.0, -118.0), (TOP, 42.0, -138.0), (TOP, 96.0, -120.0), (TOP, 70.0, -140.0),
    # the golf
    (15.0, 138.0, -45.0), (20.0, 122.0, -84.0), (21.0, 136.0, -76.0), (25.0, 162.0, -90.0), (30.0, 134.0, -110.4), (30.0, 166.4, -117.6), (35.0, 112.0, -143.6), (35.0, 158.0, -142.0), (35.0, 128.0, -133.0),
    # the pier
    (14.5, 16.0, 26.0), (14.5, 32.0, 28.0), (14.5, 22.0, 45.0), (PIER, 9.0, 70.0), (PIER, 39.0, 78.0), (14.4, -17.6, 100.5), (14.4, -8.0, 108.0), (14.4, -14.0, 122.0), (14.4, -18.0, 134.0), (14.5, 8.0, 110.0),
    (14.5, 36.0, 120.0), (14.5, 22.0, 101.0), (17.3, 18.0, 133.0), (17.3, 8.0, 133.0), (14.5, 60.0, 106.0), (PIER, 0.0, 114.0), (PIER, 56.0, 126.0), (PIER, -3.6, 142.8), (STAGE_Y, 88.0, 116.0), (STAGE_Y, 86.0, 138.0),
    # the beach
    (S0, 12.0, -8.0), (1.6, 36.0, 10.0), (0.0, 18.0, 44.0), (1.6, -53.6, 30.8), (1.6, -46.0, 26.0), (1.6, -47.2, 11.6), (9.6, -60.0, 8.0), (1.6, -80.0, 8.0), (0.0, -78.0, 38.0), (0.8, 54.0, 26.0), (0.8, 64.0, 24.0),
    (0.8, 80.0, 32.0), (0.8, 96.0, 28.0), (0.0, 88.0, 42.0), (0.0, 72.0, 40.0), (1.6, 106.0, 26.0), (0.8, 124.0, 30.0), (0.0, 110.0, 54.0), (BOAT_FLOOR, 156.0, 20.0), (BOAT_FLOOR, 172.0, -4.0), (PROM, 172.0, -8.0),
    (HUT_FLOOR, 80.0, -11.0), (HUT_FLOOR, 97.0, -5.4), (HUT_FLOOR, 117.0, -11.0), (HUT_FLOOR, 136.0, -10.0), (HUT_FLOOR, 146.0, -9.0), (S0, -94.0, -6.0), (2.4, -108.0, 14.0),
]


SEARCHES = [
    (S0, -78.0, -21.0, "the aquarium"), (S0, -47.0, -21.0, "the Sand Counting Office"), (S0, 24.0, -30.0, "the Crab & Anchor"), (S0, 57.0, -24.0, "the donkey stable"), (S0, 108.0, -25.5, "the liquor run"),
    (S0, -90.0, -72.0, "the smugglers' tunnel"), (S0, -48.0, -69.0, "the hotel cellar"), (F1, -89.0, -66.0, "the ballroom"), (F1, -56.0, -55.0, "the hotel lobby"), (F1, -30.0, -52.0, "the palm court"),
    (F1, -34.0, -76.4, "the hotel kitchen"), (F2, -58.0, -52.0, "Room 12"), (F2, -40.0, -50.6, "Room 13"), (F2, -26.0, -54.0, "Room 14"), (F2, -24.0, -77.0, "the games room"), (F2, -90.0, -84.0, "the musicians' gallery"),
    (ROOF, -55.0, -68.0, "the hotel's roof"), (15.6, 50.0, -56.0, "Batterby's chip shop"), (15.6, 83.0, -65.6, "the rock shop"), (TOWN, 24.0, -46.0, "the town square"), (TOWN, -62.0, -98.0, "the back alley"),
    (PROM, -70.0, -28.0, "the promenade's west end"), (PROM, 84.0, -26.0, "the promenade's east end"), (S0, -136.0, -24.0, "the smugglers' cave"), (S0, -140.0, -65.0, "the smugglers' store"), (TOP, -160.0, -75.0, "the Lookout"),
    (29.0, -146.0, -44.0, "the foghorn"), (15.0, -146.0, 2.0, "the tea garden"), (5.0, -130.0, 36.0, "the headland's foot"), (59.0, -146.6, -129.4, "the Admiral's nest"), (TOP, -131.0, -125.6, "the keeper's cottage"),
    (TOP, -75.0, -129.0, "the model village"), (TOP, -16.0, -116.0, "the bandstand"), (TOP, 66.0, -128.0, "the kite meadow"), (TOP + 0.6, 18.0, -114.6, "the top station"), (15.0, 130.0, -51.8, "the first green"), (20.0, 118.0, -74.2, "the second green"),
    (25.0, 130.0, -98.2, "the third green"), (30.0, 166.0, -115.0, "the fourth green"), (35.0, 136.0, -142.2, "the last green"), (14.5, 24.0, 23.0, "the arcade"), (PIER, 40.0, 66.0, "the carousel"), (14.4, -8.0, 109.6, "the ghost train"),
    (14.5, 8.6, 114.0, "the theatre"), (36.1, 62.0, 103.0, "the top of the helter-skelter"), (PIER, 22.0, 140.0, "the end of the pier"), (STAGE_Y, 86.0, 128.0, "the landing stage"), (S0, 24.0, -4.0, "under the pier"),
    (1.6, -48.0, 31.0, "the sandcastle"), (0.8, 72.0, 32.0, "the windbreaks"), (0.8, 112.0, 40.0, "Punch and Judy"), (HUT_DECK, 96.0, 1.6, "the beach huts"), (BOAT_FLOOR, 160.0, 24.0, "the lifeboat house"),
    (0.8, -4.0, 30.0, "the deckchairs"), (2.4, -101.0, 14.0, "the rock pools"),
]


# where the gulls let go of things: open sky, somebody about to see it
DROPS = [
    (0.0, -30.0, 50.0), (0.0, 20.0, 52.0), (0.0, 58.0, 50.0), (0.0, 100.0, 54.0), (0.0, 136.0, 52.0), (0.0, -84.0, 48.0), (0.8, -8.0, 30.0), (0.8, 112.0, 42.0), (0.8, 143.0, 38.0), (2.4, -94.0, 12.0), (1.6, 60.0, 8.0),
    (PROM, -90.0, -20.0), (PROM, -50.0, -26.0), (PROM, -20.0, -20.0), (PROM, 24.0, -26.0), (PROM, 60.0, -22.0), (PROM, 90.0, -25.0), (PROM, 116.0, -20.0), (PROM, 150.0, -24.0),
    (TOWN, 50.0, -46.0), (TOWN, 90.0, -46.0), (TOWN, -40.0, -98.0), (TOWN, -90.0, -98.0), (TOWN, 84.0, -93.0), (ROOF, -60.0, -80.0), (ROOF, -36.0, -70.0),
    (PIER, 24.0, 88.0), (PIER, -14.0, 88.0), (PIER, 66.0, 124.0), (PIER, 22.0, 140.0), (PIER, 24.0, -6.0), (STAGE_Y, 86.0, 130.0),
    (TOP, -75.0, -129.0), (TOP, -52.0, -129.0), (TOP, -16.0, -115.0), (TOP, 10.0, -131.0), (TOP, 50.0, -128.0), (TOP, 70.0, -120.0), (TOP, 90.0, -134.0), (TOP, 66.0, -147.0),
    (TOP, -140.0, -100.0), (TOP, -130.0, -80.0), (29.0, -140.0, -40.0), (22.0, -128.0, -20.0), (15.0, -150.0, 4.0), (9.4, -130.0, 24.0),
    (15.0, 130.0, -45.0), (20.0, 165.0, -72.0), (25.0, 130.0, -90.0), (30.0, 164.0, -114.0), (35.0, 128.0, -142.0),
]


def _meta(b: ArenaArea) -> None:
    for x, y, z in SPAWNS:
        b.team_spawn("props", x, y + 0.6, z, yaw=math.pi)
    spots = Spots(b)
    for level, x, z in HIDES:
        spots.mark("hide", level, x, z)
    for level, x, z, name in SEARCHES:
        spots.mark("search", level, x, z, name=name)
        b.landmark(x, z, name)
    for level, x, z in DROPS:
        spots.mark("drop", level, x, z)
    b.camera(96.0, 44.0, 128.0, -20.0, 10.0, -20.0)
    b.camera(-104.0, 26.0, 74.0, -40.0, 10.0, -30.0)
    b.camera(-24.0, 22.0, -20.0, 30.0, 16.0, 40.0)
    b.camera(66.0, 52.0, -120.0, -10.0, 12.0, 20.0)
    b.camera(-120.0, 9.0, -20.0, -160.0, 5.0, -36.0)
    b.camera(-74.0, 30.0, -50.0, -92.0, 20.0, -86.0)
    b.extra.update({"accent": TURQ, "twist": "gulls", "pen_key": "pen", "round_seconds": 260.0,
                    "chips": [b.at(*p) for p in CHIPS], "nest": b.at(-146.6, 59.0, -129.4)})
    if spots.dropped:
        b.extra["dropped_spots"] = [list(d) for d in spots.dropped]


def build(b: ArenaArea) -> None:
    rng = random.Random(1958)
    del CHIPS[:]
    _sea_and_sand(b, rng)
    _under(b)
    _headland(b, rng)
    _rock_pools(b, rng)
    _edge(b, rng)
    # under the promenade
    _seawall(b)
    _aquarium(b)
    _sand_office(b)
    _pen(b)
    _pub(b)
    _stable(b)
    _secret(b)
    _tunnel(b)
    _cave(b, rng)
    # the promenade and the town
    _promenade(b, rng)
    _hotel_shell(b)
    _ballroom(b)
    _lobby(b)
    _palm_court(b)
    _cellar(b)
    _upstairs(b)
    _roof(b)
    _cut(b, rng)
    _cliff_face(b, rng)
    _chip_shop(b)
    _rock_shop(b)
    _square(b, rng)
    _golf(b, rng)
    # the cliff top
    _old_light(b)
    _lookout(b)
    _village(b, rng)
    _bandstand(b)
    _meadow(b, rng)
    _headland_life(b, rng)
    # the pier and the beach
    _pier_deck(b, rng)
    _arcade(b)
    _carousel(b)
    _ghost_train(b)
    _theatre(b)
    _helter_skelter(b)
    _pier_life(b)
    _castle(b, rng)
    _windbreaks(b)
    _sands(b, rng)
    _huts(b)
    _lifeboat(b)
    _rigs(b)
    _meta(b)
    cat.finish(b, "bucket")               # (what a hider starts as: something plain, small and everywhere)
