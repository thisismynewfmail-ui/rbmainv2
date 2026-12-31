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
           |  THE HEADLAND    | THE GRAND HOTEL (16, 29)      | Cut: | the CHIP SHOP | crazy
           |  the smugglers'  | ballroom | lobby | palm court | the  | the ROCK SHOP | golf,
           |  cave inside it  | (rooms 12 and 13 over; the    | 99   | (the town     | a hill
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
from .grounds import Layer, Spots, cone_roof, flat, rail, rig, room, wall_with
from .rooms import PAINT, covering, interior, openings, pen_door, tiled, trim

HALF = (176.0, 152.0)
SKY = {"top": "#2a86e4", "horizon": "#c4ecff", "sun": [0.34, 0.84, 0.42], "clouds": 0.3,
       "tint": "#ffffff"}
AMBIENT = "#b6c0d0"
GROUND = "#f0d79c"
FOG = 1200.0

Rect = Tuple[float, float, float, float]

# ---------------------------------------------------------------- palette
CREAM = "#fbf3dc"
WHITE = "#fdfdf8"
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
SAND = "#f4dca4"
SAND_B = "#eed294"
SAND_C = "#f8e4b4"
DAMP = "#d9b878"
WET = "#c4a064"
SEABED = "#b89a62"
CASTLE = "#ecc67e"
CASTLE_D = "#d8ad60"
CHALK = "#f6f3e8"
CHALK_B = "#e8e4d4"
CHALK_D = "#d2cdba"
FLINT = "#8c8a80"
TURF = "#74c848"
TURF_D = "#5cb038"
PAVE = "#e8dcc2"
PAVE_B = "#d8c8a8"
PAVE_R = "#e0a088"
PLANK = "#c89a66"
PLANK_B = "#b98a58"
TIMBER = "#8a6240"
TIMBER_D = "#64452c"
IRON = "#3c5a64"
IRON_L = "#5a8490"
STEEL = "#aeb6bc"
BRICK = "#c86a4a"
CAVE = "#7c7468"
CAVE_D = "#625b52"
WARM = "#ffd98a"
GLASS = "#a8dcf0"
WATER = "#3fc0dc"
WATER_D = "#2a96d0"
SEA_FAR = "#2380c4"
SEABLUE = "#1d5c8c"

# ---------------------------------------------------------------- the plan
DEEP = -6.0                    # what everything stands on
BED, SEA = -2.4, -0.3
S0 = 2.4                       # the top of the beach; every floor under the town
CEIL = 13.0                    # every ceiling under the promenade and the town
PROM, TOWN, TOP = 14.0, 15.0, 35.0
WALL_Z, KERB_Z, CLIFF_Z = -14.0, -42.0, -104.0
HEAD_X = -112.0                # the headland's landward face
HX, HZ = HALF
T, P = 1.2, 0.6

# under the promenade and the town (all of them 2.4 to 13)
TUN_MOUTH = rect(-110.0, -98.0, -66.0, WALL_Z - T)
AQUA = rect(-94.0, -62.0, -40.0, WALL_Z - T)
SANDO = rect(-58.0, -36.0, -40.0, WALL_Z - T)
PEN = rect(-32.0, -8.0, -40.0, WALL_Z - T)
PUB = rect(2.0, 42.0, -41.0, WALL_Z - T)
STABLE = rect(48.0, 66.0, -38.0, WALL_Z - T)
SECRET = rect(70.0, 149.4, -30.0, -21.0)      # the liquor run behind the huts
SECRET_IN = rect(66.0, 70.0, -30.0, -21.0)    # ... its way in from the stable
HUT8_IN = rect(141.6, 148.4, -21.0, WALL_Z)   # ... and out of the back of the last hut
TUNNEL = rect(HEAD_X, -66.0, -78.0, -66.0)    # the cave to the hotel's cellar
CELLAR = rect(-66.0, -18.0, -90.0, -50.0)
CELL_STAIR = rect(-24.4, -18.0, -90.0, -62.0)  # the stair up to the hotel's kitchen
PUB_STAIR = rect(33.4, 42.0, -41.0, -20.0)     # the pub's stair up to the promenade
PEN_STAIR = rect(-14.4, -8.0, -40.0, -21.0)    # the pen's back stair up to the promenade

# the headland (its tops step down to the south, a flight at a time)
HEADLAND = rect(-HX, HEAD_X, -HZ, 44.0)
STEPS_DOWN = [(-HZ, -58.0, 35.0), (-58.0, -30.0, 29.0), (-30.0, -6.0, 22.0), (-6.0, 14.0, 15.0),
              (14.0, 30.0, 9.4), (30.0, 44.0, 5.0)]
CAVERN = rect(-170.0, -124.0, -56.0, -4.0)
CAVE_TOP = 18.0
GALLERY = rect(-158.0, -124.0, -78.0, -56.0)   # the cave's north end, toward the tunnel
CAVE_EAST = rect(-124.0, HEAD_X, -2.0, 12.0)   # its way out onto the beach
CAVE_LINK = rect(-138.0, -124.0, -4.0, 12.0)
SEA_MOUTH = rect(-166.0, -152.0, -4.0, 44.0)   # and to the sea
POOL = rect(-168.0, -146.0, -36.0, -4.0)       # the tidal pool inside
SHAFT = rect(-172.0, -158.0, -104.0, -56.0)    # the smugglers' stair
LOOKOUT = rect(-174.0, -154.0, -82.0, -54.0)   # the hut over the top of it

# the hotel
HOTEL = rect(-112.0, -14.0, -92.0, -46.0)
F1, C1, F2, C2, ROOF = 16.0, 28.0, 29.2, 40.0, 41.2
HI = rect(HOTEL[0] + T, HOTEL[1] - T, HOTEL[2] + T, HOTEL[3] - T)
BX, LX = -68.0, -44.0          # the walls between ballroom, lobby and palm court
KZ = -70.0                     # ... and between the palm court and the kitchen
STAIR_G = rect(-60.6, -50.6, -86.0, -66.0)     # the lobby's grand stair
CORR = (-73.0, -64.0)          # the first-floor corridor
BRIDGE_X = (-67.0, -61.0)      # the footbridge over the back alley

# the Cut
STEPS99 = rect(-8.0, 4.0, -112.0, -64.0)
CLIFFRAIL = rect(7.0, 29.0, -112.0, -64.0)

CHIPPY = rect(36.0, 66.0, -90.0, -52.0)
ROCKSHOP = rect(74.0, 98.0, -84.0, -54.0)
GOLF = rect(106.0, HX, -HZ, -44.0)
GREENS = [(-62.0, -44.0, 15.0), (-86.0, -62.0, 20.0), (-108.0, -86.0, 25.0), (-130.0, -108.0, 30.0),
          (-HZ, -130.0, 35.0)]

# the cliff top
LIGHT = (-146.0, -124.0)       # the Old Light, 18 square
VILLAGE = rect(-108.0, -40.0, -149.0, -109.0)
BANDSTAND = (-16.0, -130.0)

# the pier
PIER = PROM
NECK = rect(4.0, 44.0, WALL_Z, 84.0)
PHEAD = rect(-26.0, 74.0, 84.0, 146.0)
HALL = rect(11.0, 37.0, 4.0, 48.0)
CAROUSEL = (24.0, 66.0)
THEATRE = rect(6.0, 42.0, 98.0, 136.0)
SKELTER = (58.0, 106.0)
GHOST = rect(-25.0, -1.0, 90.0, 140.0)
STAGE = rect(75.0, 91.0, 106.0, 140.0)         # the landing stage
STAGE_Y = 2.4

# the beach
CITY = rect(-88.0, -12.0, -4.0, 52.0)
CASTLE_R = rect(-66.0, -30.0, 6.0, 38.0)       # the big one's walls
MOAT = rect(-72.0, -24.0, 0.0, 44.0)
HUTS = rect(70.0, 150.0, WALL_Z, 4.0)
HUT_DECK, HUT_FLOOR = 3.6, 4.0
LIFEBOAT = rect(152.0, HX, WALL_Z, 32.0)
BOAT_FLOOR = 6.0

STRIPES = ["sea_red", "sea_blue", "sea_yellow", "sea_pink"]
PAINTS = [TURQ, YELLOW, PINK, SKYB, CORAL, MINT, LILAC, RED]
