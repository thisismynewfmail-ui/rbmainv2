"""Parade Night -- the old quarter at carnival midnight, the biggest night
parade in the state stopped dead when the infected joined in.

Layout (north is +z)::

   z +280 ........ rows of tall houses, the spires of the old quarter behind them ..................
          THE PUPPET YARD (+6)      ===== Upper Street (+6) =====        ST. ODILE'S REST (+6)
          Big Lulu on her crane     band buses, the neutral ground       tomb streets, the chapel
          the riggers' scaffold                                          (down to the arcades)
   z +118 ------+  MASKS |steps|  HOTEL SANS SOUCI  |steps| THE BLUE CRAWFISH  +-------------------
   z +102 ======|========= iron galleries, thirteen up, all the way round =====|===================
                |  K   . [ KING FOLLY the jester ] [   THE KING CAKE   ] .  A |  BABY CAKES bakery
          THE   |  R  [D]   +------- the square's rim ------------+    [W]  L |
          FLOAT |  E  [R]   |  [the BONA FIDE   ]   (the bead     |    [H]  O |  THE     confetti
          YARD  |  W  [A]===|==[BRASS BAND (lure)] ::: oak) ======|====[A]  N |  GRAND   drifts, the
          NEXT  |  E  [G]   |   the lit dance floor, sunk (-4)    |    [L]  G |  STEPS   CONFETTI WORKS
          YEAR  |     [O]   +-------------------------------------+    [E]  . |          and its silo
                | DEN [N]  .[ MONSIEUR GASTON ] [ THE QUEEN OF EVERYTHING ] . |  EMPORIUM
   z -102 ======|=============================================================|===================
          CANDLES | lane |   THE LEVEE MARKET (terrace on its roof)  | lane | FLAMBEAUX WORKS
   z -152 ============================= Levee Street =============================================
          THE CAR BARN ====[streetcar][streetcar](the King's head)======================  THE PUMP HOUSE
   z -186 ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~ the levee, ten up ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~ (down to the
   z -244 ______________________________ the landing, the river ______________________    arcades)
                                      (fireworks beyond it)

   under it all, at -20: the storm arcades -- brick vaults full of lost lights and floating
   lanterns, from the den to the Sunken Parade under the square, and on to the club's cellar,
   the chapel and the pump house

Everybody deploys in the Krewe of Misrule's float den, whose great doors open
on the parade street with the dragon swan standing right across them.

What makes it this place:

* **The floats are the buildings.**  Seven of them stand jammed round the
  square and every one is somewhere to climb through: the dragon swan's three
  decks, King Folly's mouth (a stage) and the room behind his eyes, the king
  cake's terraces and the hollow the baby sits in, a whale to walk down and
  come out on top of, Monsieur Gaston's tail and back, the Queen's peacock.
* **The high road.**  Iron galleries run round the whole square thirteen
  units up, over the lanes on bridges, with gangways out onto the floats and
  on to the platform in the bead oak: the town can be crossed without
  touching the street, and so can it by the infected.
* **The band.**  The lure is the mechanical brass band on its wagon in the
  square: strike it up and they come from every street, dancing, onto the
  lit floor under the galleries' guns.
* **Hill and hollow.**  The sunken dance floor, stepped streets up to the
  upper quarter and its cemetery, confetti drifts deep enough to climb, the
  levee and the river, and the arcades under all of it.
"""
from __future__ import annotations

import math
import random
from typing import Dict, List, Optional, Sequence, Tuple

from .kit import (
    STEEL, STEEL_DARK, WARM, WOOD, WOOD_DARK, WOOD_LIGHT, Area, Surfaces, barrel_spot, bench,
    building, bus, carve, crate, deploy_pad, flight, holed_wall, plate, rect, room_walls,
    sign_decal, slab, strip_light, supply_ammo, supply_med, threshold, wall, wall_sign)
from ..relay.kit import board_letters, ellipse_rects, tier_stack

Rect = Tuple[float, float, float, float]

HALF = 280.0
SKY = {"top": "#1c1250", "horizon": "#5c2a80", "sun": [0.34, 0.5, -0.6],
       "clouds": 0.16, "tint": "#ffd6ee"}
AMBIENT = "#9a6ac0"
GROUND = "#4c4670"
FOG = 700.0

# ----------------------------------------------------------------- palette
STREET = "#514b78"
STREET_DARK = "#423d64"
SOIL = "#3a2f4a"
KERB = "#a49cc8"
BANQ_C = "#b0586a"
PAVE = "#8e86b4"
PAVE_DARK = "#766e9c"
IRON = "#2e2648"
IRON_HI = "#4a3e70"
WHITE = "#f6f0ff"
CREAM = "#f6e6c4"
GOLD = "#ffc02e"
PURPLE = "#7a30d8"
PURPLE_DARK = "#4a1c8c"
GREEN = "#1fb455"
GREEN_DARK = "#12713a"
PINK = "#ff3f9e"
HOT = "#ff2a6a"
RED = "#e02a3a"
ORANGE = "#ff7a2a"
CYAN = "#22c8ea"
TEAL = "#18a8a0"
BLUE = "#2a62e0"
NAVY = "#1c2a6a"
BLACK = "#1c1830"
PLANK = "#b07a4a"
PLANK_DARK = "#7a4e30"
HAINT = "#7ed4d8"          # the blue every porch ceiling is painted
BRICK_C = "#b45a4a"
BRICK_DARK = "#84382e"
STONE = "#c8c0dc"
MARBLE = "#eae6f6"
GRASS = "#3f8a4a"
GRASS_HI = "#54a052"
LEAF = "#2c7a44"
LEAF_HI = "#46a054"
BARK = "#5a4038"
# the fronts of the old quarter
FRONTS = ("#e8604e", "#f0a83a", "#2aa898", "#8a56d8", "#f06aa4", "#3f74e0", "#7cc04a", "#f0e0b8",
          "#d8485e", "#38b4d8")
SHUTTERS = ("#1f6a5a", "#4a2a8c", "#c42b3a", "#1c4a9a", "#e8e0f0", "#7a2a6a", "#e8a020")

# ------------------------------------------------------------------ levels
WALK = 0.8                # the banquettes, the ground floors
PIT_Y = -4.0              # the square's dance floor
GAL = 13.0                # the galleries, the upper floors
GAL2 = 25.0
UP = 6.0                  # the upper quarter
CREST = 10.0              # the levee
UNDER = -20.0             # the storm arcades' walkways
WATER = -1.2
BED = -4.2

# ------------------------------------------------------------------ places
SQUARE = rect(-66.0, 66.0, -46.0, 46.0)
PIT = rect(-58.0, 58.0, -38.0, 38.0)
RING = rect(-112.0, 112.0, -92.0, 92.0)
FRONT = rect(-122.0, 122.0, -102.0, 102.0)
GD = 9.4                  # how deep a gallery is
DEN = rect(-226.0, -122.0, -44.0, 44.0)
HOTEL = rect(-60.0, 40.0, 102.0, 176.0)
MASKS = rect(-122.0, -80.0, 102.0, 140.0)
CLUB = rect(60.0, 122.0, 102.0, 160.0)
BAKERY = rect(122.0, 172.0, 46.0, 102.0)
EXCHANGE = rect(122.0, 176.0, -30.0, 30.0)
EMPORIUM = rect(122.0, 172.0, -102.0, -46.0)
MARKET = rect(-54.0, 50.0, -152.0, -102.0)
WORKS = rect(70.0, 122.0, -152.0, -102.0)
CANDLES = rect(-122.0, -74.0, -152.0, -102.0)
RIVER = rect(-296.0, 296.0, -296.0, -244.0)
LEVEE_ST = rect(-280.0, 280.0, -186.0, -152.0)
# the shafts down to the arcades
DEN_SHAFT = rect(-206.0, -170.0, 28.0, 36.0)
SQ_SHAFT_A = rect(-46.0, -18.0, 19.0, 27.0)
SQ_SHAFT_B = rect(18.0, 46.0, -27.0, -19.0)
CLUB_SHAFT = rect(66.0, 74.0, 118.0, 154.0)
PUMP_SHAFT = rect(196.0, 232.0, -146.0, -116.0)
CHAPEL_SHAFT = rect(188.0, 196.0, 196.0, 240.0)


