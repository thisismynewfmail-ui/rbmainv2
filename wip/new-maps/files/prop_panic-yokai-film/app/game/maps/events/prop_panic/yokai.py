"""The Hundred-Year Inn -- an old hot-spring inn stepped up a steep hillside
on an autumn night, over a gorge with a red bridge.  In this house a thing
that reaches its hundredth birthday wakes up, and tonight half the furniture
is a hundred.  (So is the inn: look at its two round windows for a while.)

Layout (north is -z and uphill; the gorge is to the south)::

    z -146 .. the pagoda . the shrine .        the ridge path         . THE GREAT DRUM .. 58 / 39
              the hundred gates zigzag up     (stone children)          (it beats the hour)
    z -102  - bamboo grove -- gate avenue ---- LANTERN WORKSHOP ---- drying field -------- 26
              (a stalk that glows)                  |                    |  stairs up
    z  -62  - - - - - - gate stairs - - - - - covered bridge - - - - - - stairs - - - - -
              tea house . pond, stepping stones . raked . great . STOREHOUSE  . mound of
              (deer-scarer, koi, a well)          garden  maple   (heirlooms)   thanked tools   13
    z    0  - steps - +-- WEST WING --+---- THE MAIN HOUSE ----+-- EAST WING --+ - steps -
              little  | 2 banquet hall| 3 six rooms, moon room | loft          | the water
              hells   |               | 2 landing music parlour| 2 umbrella    | wheel and
              (steam) | 1 bath house  | 1 lobby hearth luggage | 1 kitchen     | its stream    0
    z   42  - open-air bath ----------+--------- porch --------+ kitchen yard -+ - - - - - -
                                        the front court (carp streamers)     stairs down
    z   72  = the falls ===== THE GORGE, the river of lanterns ==[red bridge]============= -24
    z  108  = noodle stall ======== the road ==== THE GATEHOUSE (pen) ===== the old bus === 0

Under the houses, 14 down: the boiler room (and the cinder crew who stoke
it), the spring cave with its glowing pools, a tunnel that comes out behind
the falls and another that comes out under the bridge.  The well in the moss
garden drops into the spring cave: a way down, not a way up.

Every floor of the main house has a door onto the hill: the ground floor to
the court, the second to the gardens, the third to a covered bridge that runs
over the gardens to the terrace above.  The seekers wait in the gatehouse
(the ``pen``).  The twist is the Hour of the Old Things (the rules'
``hundred``: app/game/worlds/area_rules/prop_panic/yokai.py).
"""
from __future__ import annotations

import math
import random
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ..kit import ArenaArea, carve, flight, letters, plate, rect, sign_decal, slab, wall_sign
from . import catalogue as cat
from . import furniture as fx
from .catalogue import B, C, K, M, R, S, place, stamp
from .grounds import Layer, Spots, boulder, flat, rig, room
from .rooms import openings, paint, pen_door, tiled, trim, window

Rect = Tuple[float, float, float, float]

HALF = (132.0, 146.0)
SKY = {"top": "#15206a", "horizon": "#4f8ca6", "sun": [0.42, 0.44, 0.79], "clouds": 0.32,
       "tint": "#ffe6bc"}
AMBIENT = "#9a96b4"
GROUND = "#4f9a44"
FOG = 860.0

# ---------------------------------------------------------------- palette
CEDAR = "#7c4a2c"              # posts, beams, boards
CEDAR_DARK = "#4c2c1c"
CEDAR_RED = "#8e4226"
HINOKI = "#d2a468"             # new wood: tubs, counters, floors
HINOKI_LIGHT = "#e6c48c"
PLASTER = "#f4ead4"
PAPER = "#ffdf9c"              # lit paper
VERMILION = "#e2452a"
GOLD = "#f0c040"
INK = "#1e1c26"
ROOF = "#2f4384"               # glazed tiles
ROOF_LIGHT = "#5068b4"
ROOF_DARK = "#22305e"
STONE = "#9298a4"
STONE_DARK = "#6a7080"
STONE_LIGHT = "#b8bcc6"
ROCK = "#625e74"
ROCK_DARK = "#4c4960"
ROCK_LIGHT = "#7c788e"
MOSS = "#4f9a44"
MOSS_LIGHT = "#6cb854"
MOSS_DARK = "#3a7a3a"
GRAVEL = "#dcd6c2"
PATH = "#b4a890"
STRAW = "#d8b868"
WATER = "#2f9ab8"
SPRING = "#46d8cc"             # the hot springs' teal
BAMBOO = "#74b04a"
LANTERN = "#ff9a3a"
MAPLES = ["#e8452a", "#f07a2a", "#f4b03a", "#d43a2e", "#f0923a"]
INDIGO = "#33479a"
PLUM = "#7a4a94"
ROSE = "#e8708a"
TEAL = "#2a9a94"

# ---------------------------------------------------------------- the plan
DEEP = -34.0                   # the bottom of the rock everything stands on
T, P = 1.2, 0.6                # an outside wall, an inside one
COURT = 0.0
F1, C1 = 1.2, 13.0             # the ground floor and its ceiling
F2, C2 = 14.0, 26.0
F3, C3 = 27.0, 39.2
T1, T2 = 13.0, 26.0            # the gardens behind the houses, the terrace above them
DRUM, SHRINE = 39.0, 58.0
CELLAR, CELLAR_TOP = -14.0, -2.0
GORGE, BED, RIVER = -24.0, -26.0, -24.6
GZ0, GZ1 = 72.0, 108.0         # the gorge, across
MAIN = rect(-46.0, 46.0, 0.0, 42.0)
WEST = rect(-104.0, -46.0, 0.0, 38.0)
EAST = rect(46.0, 92.0, 0.0, 46.0)
GRAND = rect(-6.0, 6.0, 8.0, 28.0)                 # the stair in the lobby
UPPER = [rect(-21.4, -14.3, 16.0, 34.0), rect(14.3, 21.4, 16.0, 34.0)]
DOWN = rect(33.0, 43.0, 16.0, 36.0)                # luggage room > boiler room
CAVE_STAIR = rect(-99.5, -91.5, 10.5, 30.5)        # bath house > spring cave
BOILER = rect(-36.0, 30.0, 2.0, 40.0)
CAVE = rect(-100.0, -48.0, 4.0, 46.0)
POOL_CAVE = rect(-84.0, -38.0, -34.0, 4.0)
WELL = rect(-46.0, -40.0, -20.0, -14.0)
CAVE_POOL = rect(-88.0, -58.0, 18.0, 38.0)          # knee deep and glowing
DEEP_POOL = rect(-78.0, -39.0, -30.0, -6.0)        # ... and the one the well drops into
BIG_BATH = rect(-86.0, -62.0, 5.0, 19.0)
OPEN_BATH = rect(-108.0, -66.0, 50.0, 70.0)
W_STEPS = rect(-131.0, -121.0, 0.0, 18.0)          # court > gardens, either end of the houses
E_STEPS = rect(120.0, 130.0, 0.0, 18.0)
GORGE_STAIR = rect(52.0, 92.0, 64.0, 72.0)
STREAM = rect(97.0, 105.0, 2.0, GZ0)
WHEEL = (101.0, 9.6, 14.0)
POND = rect(-98.0, -52.0, -46.0, -14.0)
RAKED = rect(-28.0, 6.0, -56.0, -8.0)
BIG_MAPLE = (36.0, -18.0)
KURA = rect(54.0, 94.0, -56.0, -24.0)
KF = 13.8                                           # the storehouse's own floor
KURA_STAIR = rect(62.0, 80.0, -54.4, -47.4)
TEA = rect(-128.0, -106.0, -46.0, -24.0)
GATE_STEPS = rect(-44.0, -34.0, -62.0, -44.0)      # gardens > terrace
E_STEPS2 = rect(108.0, 118.0, -62.0, -42.0)
SHOP = rect(4.0, 56.0, -98.0, -74.0)                # the lantern workshop
SF = 26.8
DRUM_STEPS = rect(106.0, 116.0, -102.0, -82.0)
WALKWAY = rect(9.5, 18.5, -62.0, 0.0)              # the covered bridge
LINK = rect(18.5, 54.0, -44.0, -36.0)
LEG1 = rect(-84.0, -44.0, -112.0, -102.0)
LAND_A = rect(-94.0, -84.0, -122.0, -102.0)
LEG2 = rect(-84.0, -56.0, -122.0, -112.0)
LAND_B = rect(-56.0, -44.0, -134.0, -112.0)
LEG3 = rect(-80.0, -56.0, -134.0, -122.0)
LEVEL_A, LEVEL_B = 38.0, 48.0
DRUM_YARD = rect(66.0, 132.0, -146.0, -102.0)
BRIDGE = rect(-5.5, 5.5, 70.0, 110.0)
GATE = rect(-20.0, 20.0, 117.0, 139.0)             # the gatehouse
GF = 0.6
PEN_DOOR = (-5.0, 5.0)

# ------------------------------------------------ the things that belong to it
LACQUER, LACQUER_RED = "#26202a", "#b02a22"
IRON = "#33363f"
CLAY = "#b8683e"

cat.extend("yokai", {
    # ---- paper, light
    "umbrella": cat.thing("Paper umbrella", (3.4, 4.8, 3.4), 45, [
        B(0.0, 0.0, 0.0, 0.7, 0.2, 1.1, CEDAR_DARK), C(0.0, 0.2, 0.0, 0.24, 3.0, 0.24, HINOKI),
        C(0.0, 2.7, 0.0, 0.8, 0.24, 0.8, HINOKI),
        K(0.0, 2.95, 0.0, 3.4, 1.5, 3.4, VERMILION, dec="yk_wagasa", wrap=True),
        C(0.0, 4.36, 0.0, 0.34, 0.4, 0.34, INK),
    ], speed=1.05, tags=["tall"]),
    "umbrella_blue": cat.thing("Indigo umbrella", (3.4, 4.8, 3.4), 45, [
        B(0.0, 0.0, 0.0, 0.7, 0.2, 1.1, CEDAR_DARK), C(0.0, 0.2, 0.0, 0.24, 3.0, 0.24, HINOKI),
        C(0.0, 2.7, 0.0, 0.8, 0.24, 0.8, HINOKI),
        K(0.0, 2.95, 0.0, 3.4, 1.5, 3.4, INDIGO, dec="yk_wagasa", wrap=True),
        C(0.0, 4.36, 0.0, 0.34, 0.4, 0.34, INK),
    ], speed=1.05, tags=["tall"]),
    "chochin": cat.thing("Paper lantern", (2.0, 2.9, 2.0), 30, [
        C(0.0, 0.0, 0.0, 1.1, 0.26, 1.1, INK),
        M("cask", 0.0, 0.2, 0.0, 2.0, 2.3, 2.0, "#ff7a3a", m="neon", dec="yk_chochin", wrap=True),
        C(0.0, 2.44, 0.0, 1.1, 0.26, 1.1, INK), B(0.0, 2.7, 0.0, 0.7, 0.2, 0.14, INK),
    ], speed=1.12, tags=["small"]),
    "andon": cat.thing("Floor lantern", (1.6, 3.0, 1.6), 35, [
        B(0.0, 0.0, 0.0, 1.6, 0.24, 1.6, CEDAR_DARK),
        B(0.0, 0.24, 0.0, 1.24, 2.4, 1.24, PAPER, m="neon", dec="yk_shoji", wrap=True),
        B(-0.68, 0.24, -0.68, 0.16, 2.5, 0.16, CEDAR_DARK), B(0.68, 0.24, -0.68, 0.16, 2.5, 0.16, CEDAR_DARK),
        B(-0.68, 0.24, 0.68, 0.16, 2.5, 0.16, CEDAR_DARK), B(0.68, 0.24, 0.68, 0.16, 2.5, 0.16, CEDAR_DARK),
        B(0.0, 2.74, 0.0, 1.6, 0.16, 1.6, CEDAR_DARK), B(0.0, 2.9, 0.0, 0.2, 0.1, 0.9, CEDAR_DARK),
    ], speed=1.08, tags=["small"]),
    "kite": cat.thing("Festival kite", (2.7, 3.8, 1.0), 25, [
        B(0.0, 0.0, 0.0, 1.8, 0.2, 1.0, CEDAR_DARK), B(0.0, 0.2, -0.2, 0.2, 1.2, 0.2, CEDAR),
        B(0.0, 0.8, 0.0, 2.6, 2.9, 0.12, "#fff4d8", dec="yk_kite"),
        B(0.0, 3.62, 0.0, 2.7, 0.14, 0.18, HINOKI), B(0.0, 0.74, 0.0, 2.7, 0.14, 0.18, HINOKI),
        B(-0.9, 0.2, 0.06, 0.24, 0.6, 0.06, VERMILION), B(0.9, 0.2, 0.06, 0.24, 0.6, 0.06, INDIGO),
    ], speed=1.12, tags=["tall"]),
    "scrolls": cat.thing("Pile of scrolls", (2.2, 1.7, 2.0), 25, [
        B(0.0, 0.0, 0.0, 2.2, 0.14, 1.8, CEDAR_DARK),
        M("disc", -0.7, 0.14, 0.0, 0.72, 0.72, 1.7, "#f4e8c8"), M("disc", 0.0, 0.14, 0.0, 0.72, 0.72, 1.7, "#e8d4a8"),
        M("disc", 0.7, 0.14, 0.0, 0.72, 0.72, 1.7, "#f4e8c8"), M("disc", -0.34, 0.78, 0.0, 0.72, 0.72, 1.7, "#eadcb4"),
        M("disc", 0.36, 0.78, 0.0, 0.72, 0.72, 1.7, "#f8eed4"), M("disc", 0.0, 0.9, 0.0, 1.6, 0.8, 0.3, VERMILION),
        B(-0.7, 0.42, 0.0, 0.16, 0.16, 2.0, INK), B(0.7, 0.42, 0.0, 0.16, 0.16, 2.0, INK), B(-0.34, 1.06, 0.0, 0.16, 0.16, 2.0, INK), B(0.36, 1.06, 0.0, 0.16, 0.16, 2.0, INK),
    ], speed=1.12, tags=["small"]),
    "crane": cat.thing("Paper crane", (2.8, 2.0, 2.6), 20, [
        B(0.0, 0.0, 0.0, 0.8, 0.5, 1.2, "#fdf6ea"), B(-0.9, 0.42, 0.0, 1.0, 0.12, 1.0, "#fdf6ea"),
        B(0.9, 0.42, 0.0, 1.0, 0.12, 1.0, "#fdf6ea"), B(-1.2, 0.5, 0.0, 0.4, 0.4, 0.7, "#f0e0c8"),
        B(1.2, 0.5, 0.0, 0.4, 0.4, 0.7, "#f0e0c8"), B(0.0, 0.4, 0.75, 0.24, 1.3, 0.3, "#fdf6ea"),
        B(0.0, 1.6, 0.95, 0.24, 0.24, 0.7, VERMILION), B(0.0, 0.4, -0.85, 0.24, 1.0, 0.3, "#f0e0c8"),
        B(0.0, 1.2, -1.1, 0.2, 0.7, 0.3, "#fdf6ea"),
    ], speed=1.18, tags=["small"]),
    # ---- the kitchen's and the cellar's
    "kettle": cat.thing("Iron kettle", (2.0, 2.2, 1.6), 45, [
        C(0.0, 0.0, 0.0, 1.0, 0.14, 1.0, IRON, m="metal"), S(0.0, 0.08, 0.0, 1.6, 1.24, 1.6, IRON, m="metal"),
        C(0.0, 1.2, 0.0, 0.76, 0.16, 0.76, "#4a4e58", m="metal"), B(0.0, 1.34, 0.0, 0.22, 0.2, 0.22, GOLD, m="metal"),
        B(0.8, 0.62, 0.0, 0.4, 0.24, 0.26, IRON, m="metal"), B(-0.66, 1.0, 0.0, 0.12, 1.1, 0.14, IRON, m="metal"),
        B(0.66, 1.0, 0.0, 0.12, 1.1, 0.14, IRON, m="metal"), B(0.0, 2.02, 0.0, 1.44, 0.18, 0.18, IRON, m="metal"),
    ], speed=1.1, tags=["small", "metal"]),
    "rice_pot": cat.thing("Rice pot", (2.4, 2.1, 2.4), 60, [
        C(0.0, 0.0, 0.0, 1.5, 0.3, 1.5, IRON, m="metal"), C(0.0, 0.3, 0.0, 1.9, 1.0, 1.9, IRON, m="metal"),
        C(0.0, 0.92, 0.0, 2.4, 0.16, 2.4, "#4a4e58", m="metal"), C(0.0, 1.3, 0.0, 2.06, 0.4, 2.06, HINOKI),
        B(-0.46, 1.7, 0.0, 0.26, 0.3, 1.7, CEDAR), B(0.46, 1.7, 0.0, 0.26, 0.3, 1.7, CEDAR),
    ], speed=1.0, tags=["metal"]),
    "sake_set": cat.thing("Sake flask", (1.9, 1.8, 1.4), 25, [
        B(0.0, 0.0, 0.0, 1.9, 0.14, 1.4, LACQUER_RED), C(-0.35, 0.14, 0.0, 0.8, 0.8, 0.8, "#f6f4ee"),
        S(-0.35, 0.68, 0.0, 0.8, 0.56, 0.8, "#f6f4ee"), C(-0.35, 1.1, 0.0, 0.32, 0.66, 0.32, "#f6f4ee"),
        C(-0.35, 0.4, 0.0, 0.84, 0.18, 0.84, INDIGO), C(0.5, 0.14, 0.32, 0.46, 0.34, 0.46, "#f6f4ee"), C(0.56, 0.14, -0.36, 0.46, 0.34, 0.46, INDIGO),
    ], speed=1.2, tags=["small", "table"]),
    "sake_barrel": cat.thing("Barrel of sake", (2.5, 2.6, 2.5), 80, [
        C(0.0, 0.0, 0.0, 2.3, 2.4, 2.3, "#ecd8a4", dec="yk_barrel", wrap=True),
        C(0.0, 0.2, 0.0, 2.5, 0.2, 2.5, STRAW), C(0.0, 2.0, 0.0, 2.5, 0.2, 2.5, STRAW),
        C(0.0, 2.4, 0.0, 1.9, 0.12, 1.9, HINOKI), B(0.0, 2.46, 0.0, 0.3, 0.12, 2.1, STRAW),
        B(0.0, 2.47, 0.0, 2.1, 0.12, 0.3, STRAW),
    ], speed=0.88, tags=["floor"]),
    "bento_tower": cat.thing("Stack of lunch boxes", (2.0, 2.5, 2.0), 35, [
        B(0.0, 0.0, 0.0, 1.9, 0.6, 1.9, LACQUER), B(0.0, 0.66, 0.0, 1.9, 0.54, 1.9, LACQUER_RED),
        B(0.0, 1.26, 0.0, 1.9, 0.54, 1.9, LACQUER), B(0.0, 0.6, 0.0, 1.96, 0.06, 1.96, GOLD, m="metal"),
        B(0.0, 1.2, 0.0, 1.96, 0.06, 1.96, GOLD, m="metal"), B(0.0, 1.8, 0.0, 2.0, 0.1, 2.0, LACQUER_RED),
        B(0.0, 1.9, 0.0, 1.3, 0.3, 0.5, ROSE), B(0.0, 2.2, 0.0, 0.46, 0.24, 0.6, ROSE),
    ], speed=1.12, tags=["small", "table"]),
    "ladle_rack": cat.thing("Rack of ladles", (2.7, 2.8, 1.3), 35, [
        B(-1.2, 0.0, 0.0, 0.2, 2.6, 0.24, CEDAR), B(1.2, 0.0, 0.0, 0.2, 2.6, 0.24, CEDAR),
        B(-1.2, 0.0, 0.0, 0.3, 0.2, 1.3, CEDAR_DARK), B(1.2, 0.0, 0.0, 0.3, 0.2, 1.3, CEDAR_DARK),
        B(0.0, 2.56, 0.0, 2.7, 0.24, 0.3, CEDAR_DARK), B(0.0, 0.1, 0.0, 2.3, 0.14, 0.3, CEDAR),
        B(-0.55, 1.3, 0.0, 0.14, 1.26, 0.14, HINOKI), C(-0.55, 0.7, 0.0, 0.8, 0.66, 0.8, HINOKI_LIGHT),
        B(0.55, 1.1, 0.0, 0.14, 1.46, 0.14, HINOKI), C(0.55, 0.5, 0.0, 0.8, 0.66, 0.8, HINOKI_LIGHT),
    ], speed=1.06, tags=["small"]),
    "rice_bale": cat.thing("Bale of rice", (2.9, 2.0, 2.0), 70, [
        M("disc", 0.0, 0.0, 0.0, 1.9, 1.9, 2.7, STRAW, turn=1, dec="straw", wrap=True),
        M("disc", -0.75, 0.0, 0.0, 2.0, 2.0, 0.24, "#b8904a", turn=1), M("disc", 0.75, 0.0, 0.0, 2.0, 2.0, 0.24, "#b8904a", turn=1),
        B(0.0, 0.62, 0.0, 2.9, 0.66, 0.66, "#8a6a34"),
    ], speed=0.92, tags=["floor"]),
    "mortar": cat.thing("Mortar and mallet", (2.6, 3.6, 2.4), 70, [
        C(0.0, 0.0, 0.0, 1.9, 0.5, 1.9, CEDAR), C(0.0, 0.5, 0.0, 2.3, 1.4, 2.3, HINOKI),
        C(0.0, 1.9, 0.0, 2.4, 0.16, 2.4, CEDAR), S(0.0, 1.76, 0.0, 1.7, 0.6, 1.7, "#fbf8f0"),
        B(0.5, 1.9, 0.0, 0.9, 0.9, 0.9, HINOKI_LIGHT), B(0.5, 2.7, 0.0, 0.24, 0.9, 0.24, CEDAR),
    ], speed=0.92, tags=["floor"]),
    # ---- the bath house's
    "tubs": cat.thing("Stack of bath tubs", (2.7, 2.4, 2.5), 45, [
        C(-0.68, 0.0, 0.5, 1.3, 1.0, 1.3, HINOKI), C(0.68, 0.0, 0.5, 1.3, 1.0, 1.3, HINOKI_LIGHT),
        C(0.0, 0.0, -0.58, 1.3, 1.0, 1.3, HINOKI), C(0.0, 1.0, 0.1, 1.3, 1.0, 1.3, HINOKI_LIGHT),
        C(-0.68, 0.3, 0.5, 1.34, 0.14, 1.34, "#c8963a", m="metal"), C(0.68, 0.3, 0.5, 1.34, 0.14, 1.34, "#c8963a", m="metal"),
        C(0.0, 1.3, 0.1, 1.34, 0.14, 1.34, "#c8963a", m="metal"), C(0.0, 2.0, 0.1, 1.06, 0.04, 1.06, CEDAR),
        B(0.0, 2.04, 0.1, 0.9, 0.3, 0.5, "#f6f4ee"),
    ], speed=1.05, tags=["small"]),
    "geta_rack": cat.thing("Rack of clogs", (3.0, 2.7, 1.3), 50, [
        B(-1.4, 0.0, 0.0, 0.2, 2.5, 1.2, CEDAR), B(1.4, 0.0, 0.0, 0.2, 2.5, 1.2, CEDAR),
        B(0.0, 0.2, 0.0, 2.6, 0.12, 1.2, HINOKI), B(0.0, 1.0, 0.0, 2.6, 0.12, 1.2, HINOKI),
        B(0.0, 1.8, 0.0, 2.6, 0.12, 1.2, HINOKI), B(0.0, 2.5, 0.0, 3.0, 0.2, 1.3, CEDAR_DARK),
        B(0.0, 0.2, -0.54, 2.6, 2.3, 0.08, CEDAR_DARK),
        B(-0.7, 0.32, 0.1, 0.9, 0.36, 0.9, "#c88a4a"), B(0.5, 0.32, 0.1, 0.9, 0.36, 0.9, CEDAR_RED),
        B(-0.5, 1.12, 0.1, 0.9, 0.36, 0.9, INK), B(0.7, 1.12, 0.1, 0.9, 0.36, 0.9, "#c88a4a"), B(0.1, 1.92, 0.1, 0.9, 0.36, 0.9, CEDAR_RED),
    ], speed=1.0, tags=["floor"]),
    "sandals": cat.thing("Straw sandals", (2.0, 0.8, 2.1), 15, [
        B(-0.52, 0.0, 0.0, 0.88, 0.24, 2.0, STRAW, dec="straw", wrap=True), B(0.52, 0.0, 0.0, 0.88, 0.24, 2.0, STRAW, dec="straw", wrap=True),
        B(-0.52, 0.24, 0.1, 0.94, 0.3, 0.24, VERMILION), B(0.52, 0.24, 0.1, 0.94, 0.3, 0.24, VERMILION),
        B(-0.52, 0.24, 0.44, 0.14, 0.4, 0.5, VERMILION), B(0.52, 0.24, 0.44, 0.14, 0.4, 0.5, VERMILION),
        B(-0.52, 0.24, -0.8, 0.8, 0.5, 0.3, "#b8904a"), B(0.52, 0.24, -0.8, 0.8, 0.5, 0.3, "#b8904a"),
    ], speed=1.22, tags=["small"]),
    # ---- the rooms'
    "folding_screen": cat.thing("Folding screen", (3.6, 4.6, 1.2), 55, [
        B(-1.2, 0.1, 0.3, 1.16, 4.4, 0.14, GOLD, dec="yk_byobu_l"), B(0.0, 0.1, -0.3, 1.16, 4.4, 0.14, GOLD, dec="yk_byobu_m"),
        B(1.2, 0.1, 0.3, 1.16, 4.4, 0.14, GOLD, dec="yk_byobu_r"),
        B(-0.61, 0.0, 0.0, 0.1, 4.6, 0.8, LACQUER), B(0.61, 0.0, 0.0, 0.1, 4.6, 0.8, LACQUER),
        B(-1.75, 0.0, 0.3, 0.1, 4.6, 0.3, LACQUER), B(1.75, 0.0, 0.3, 0.1, 4.6, 0.3, LACQUER),
        B(-1.2, 4.5, 0.3, 1.1, 0.1, 0.3, LACQUER), B(0.0, 4.5, -0.3, 1.1, 0.1, 0.3, LACQUER), B(1.2, 4.5, 0.3, 1.1, 0.1, 0.3, LACQUER),
    ], speed=1.0, tags=["tall"]),
    "futon_pile": cat.thing("Pile of bedding", (3.3, 2.7, 2.5), 70, [
        R(0.0, 0.0, 0.0, 3.3, 0.74, 2.5, "#f6f0e0"), R(0.0, 0.66, 0.0, 3.2, 0.7, 2.4, INDIGO, dec="yk_asanoha", wrap=True),
        R(0.0, 1.28, 0.0, 3.2, 0.7, 2.4, "#e8607a", dec="yk_waves", wrap=True), B(-0.4, 1.96, 0.0, 2.2, 0.4, 1.4, "#f6f0e0"),
        B(-0.4, 2.36, 0.0, 1.8, 0.32, 1.0, TEAL),
    ], speed=0.95, tags=["floor"]),
    "cushions": cat.thing("Pile of cushions", (2.2, 2.0, 2.2), 40, [
        R(0.0, 0.0, 0.0, 2.2, 0.66, 2.2, PLUM), R(0.06, 0.6, 0.0, 2.1, 0.66, 2.1, "#e8a83a"), R(0.0, 1.2, 0.0, 2.0, 0.66, 2.0, "#d83a4a"),
        B(0.0, 1.84, 0.0, 0.26, 0.14, 0.26, GOLD),
    ], speed=1.05, tags=["small"]),
    "koto": cat.thing("Koto", (3.6, 1.4, 1.3), 40, [
        B(0.0, 0.52, 0.0, 3.6, 0.4, 1.1, "#9a5a2e", dec="planks"), B(-1.4, 0.0, 0.0, 0.3, 0.52, 1.1, LACQUER), B(1.4, 0.0, 0.0, 0.3, 0.52, 1.1, LACQUER),
        B(-1.7, 0.92, 0.0, 0.16, 0.14, 1.1, "#f4ead0"), B(1.7, 0.92, 0.0, 0.16, 0.14, 1.1, "#f4ead0"),
        B(0.0, 1.0, -0.32, 3.3, 0.04, 0.06, "#fff8e8"), B(0.0, 1.0, 0.0, 3.3, 0.04, 0.06, "#fff8e8"), B(0.0, 1.0, 0.32, 3.3, 0.04, 0.06, "#fff8e8"),
        B(-0.8, 0.92, -0.32, 0.14, 0.3, 0.16, "#fbf4e0"), B(-0.1, 0.92, 0.0, 0.14, 0.3, 0.16, "#fbf4e0"), B(0.6, 0.92, 0.32, 0.14, 0.3, 0.16, "#fbf4e0"),
        B(-1.75, 0.5, 0.0, 0.1, 0.44, 1.2, VERMILION), B(1.75, 0.5, 0.0, 0.1, 0.44, 1.2, VERMILION),
    ], speed=1.05, tags=["small"]),
    "shamisen": cat.thing("Shamisen", (1.6, 4.6, 1.1), 35, [
        B(0.0, 0.0, 0.0, 1.6, 0.2, 1.1, CEDAR_DARK), R(0.0, 0.2, 0.0, 1.4, 1.4, 0.6, "#c8783a"),
        B(0.0, 0.32, 0.3, 1.16, 1.16, 0.04, "#fbf6e8"), B(0.0, 1.5, 0.0, 0.24, 2.6, 0.26, INK),
        B(0.0, 4.1, 0.0, 0.34, 0.5, 0.3, INK), B(0.0, 4.2, 0.0, 1.0, 0.12, 0.12, "#f4ead0"), B(0.0, 4.4, 0.0, 0.8, 0.12, 0.12, "#f4ead0"),
        B(0.0, 0.8, 0.36, 0.5, 0.1, 0.08, HINOKI), B(0.0, 0.0, -0.4, 0.3, 1.9, 0.2, CEDAR_DARK),
    ], speed=1.08, tags=["tall"]),
    "taiko": cat.thing("Festival drum", (2.7, 3.4, 2.3), 80, [
        B(-1.1, 0.0, 0.0, 0.3, 1.5, 1.4, CEDAR_DARK), B(1.1, 0.0, 0.0, 0.3, 1.5, 1.4, CEDAR_DARK), B(0.0, 0.2, 0.0, 2.2, 0.3, 0.4, CEDAR_DARK),
        M("disc", 0.0, 0.8, 0.0, 2.6, 2.6, 1.8, "#b03a22"), M("disc", 0.0, 0.94, 0.0, 2.3, 2.3, 2.1, "#fbf0d4", dec="yk_tomoe"),
        M("disc", 0.0, 0.76, 0.62, 2.64, 2.64, 0.16, GOLD, m="metal"), M("disc", 0.0, 0.76, -0.62, 2.64, 2.64, 0.16, GOLD, m="metal"),
    ], speed=0.9, tags=["tall"]),
    "daruma": cat.thing("Daruma", (1.9, 2.0, 1.8), 40, [
        S(0.0, 0.0, 0.0, 1.9, 2.0, 1.8, "#d8302a"), S(0.0, 0.78, 0.32, 1.3, 0.94, 1.1, "#f8e8cc"),
        B(-0.27, 1.14, 0.76, 0.34, 0.34, 0.14, "#ffffff"), B(0.27, 1.14, 0.76, 0.34, 0.34, 0.14, "#ffffff"),
        B(-0.27, 1.22, 0.8, 0.16, 0.18, 0.1, INK), B(-0.27, 1.52, 0.72, 0.4, 0.1, 0.16, INK), B(0.27, 1.52, 0.72, 0.4, 0.1, 0.16, INK),
        B(0.0, 0.94, 0.78, 0.3, 0.08, 0.12, "#c02a22"), B(0.0, 0.36, 0.78, 0.6, 0.24, 0.1, GOLD, m="metal"),
    ], speed=1.14, tags=["small", "table"]),
    "kokeshi": cat.thing("Kokeshi doll", (1.4, 2.9, 1.4), 30, [
        C(0.0, 0.0, 0.0, 1.16, 1.7, 1.16, "#f4dca4", dec="yk_kokeshi", wrap=True), C(0.0, 0.0, 0.0, 1.22, 0.16, 1.22, "#c83a3a"),
        S(0.0, 1.5, 0.0, 1.4, 1.3, 1.4, "#f8e4bc"), S(0.0, 1.95, -0.06, 1.28, 0.92, 1.28, INK),
        B(-0.24, 2.04, 0.62, 0.2, 0.07, 0.12, INK), B(0.24, 2.04, 0.62, 0.2, 0.07, 0.12, INK), B(0.0, 1.8, 0.62, 0.14, 0.08, 0.1, "#d8302a"),
    ], speed=1.14, tags=["small", "table"]),
    "lucky_cat": cat.thing("Beckoning cat", (1.8, 3.0, 1.6), 40, [
        B(0.0, 0.0, 0.0, 1.8, 0.24, 1.6, LACQUER_RED), B(0.0, 0.24, -0.05, 1.3, 1.3, 1.2, "#fdfaf2"), B(0.0, 1.5, 0.0, 1.4, 1.0, 1.2, "#fdfaf2"),
        B(-0.48, 2.5, 0.0, 0.36, 0.36, 0.3, "#f09a3a"), B(0.48, 2.5, 0.0, 0.36, 0.36, 0.3, INK), B(0.62, 1.7, 0.42, 0.4, 1.3, 0.4, "#fdfaf2"),
        B(-0.3, 2.0, 0.61, 0.24, 0.1, 0.06, INK), B(0.3, 2.0, 0.61, 0.24, 0.1, 0.06, INK), B(0.0, 1.76, 0.62, 0.2, 0.12, 0.08, ROSE),
        B(0.0, 1.42, 0.0, 1.42, 0.16, 1.26, "#d8302a"), B(0.0, 1.14, 0.62, 0.3, 0.3, 0.12, GOLD, m="metal"),
        B(-0.2, 0.4, 0.62, 0.8, 0.7, 0.1, GOLD, m="metal"), B(-0.2, 0.6, 0.68, 0.12, 0.34, 0.04, CEDAR_DARK),
    ], speed=1.1, tags=["small", "table"]),
    "bonsai": cat.thing("Bonsai", (2.5, 2.6, 1.7), 35, [
        B(0.0, 0.0, 0.0, 2.0, 0.12, 1.3, CEDAR_DARK), B(0.0, 0.12, 0.0, 1.8, 0.5, 1.2, "#2f7a9a"), B(0.0, 0.62, 0.0, 1.6, 0.06, 1.0, MOSS_DARK),
        C(-0.15, 0.66, 0.0, 0.34, 0.7, 0.34, "#6a4a34"), C(0.12, 1.2, 0.0, 0.28, 0.8, 0.28, "#6a4a34"),
        S(0.6, 1.3, 0.1, 1.2, 0.54, 1.2, "#2f7a3a"), S(-0.6, 1.5, -0.05, 1.2, 0.54, 1.2, "#3a8a42"), S(0.2, 1.96, 0.0, 1.3, 0.6, 1.3, "#2f7a3a"),
    ], speed=1.12, tags=["small", "plant"]),
    "hibachi": cat.thing("Charcoal brazier", (2.4, 2.0, 2.4), 60, [
        C(0.0, 0.0, 0.0, 1.8, 0.24, 1.8, "#2a4a9a"), C(0.0, 0.24, 0.0, 2.3, 1.24, 2.3, "#3a6ac8", dec="yk_waves", wrap=True),
        C(0.0, 1.44, 0.0, 2.4, 0.18, 2.4, "#f4f0e6"), C(0.0, 1.6, 0.0, 2.0, 0.06, 2.0, "#cfc8bc"),
        B(-0.3, 1.62, 0.1, 0.44, 0.24, 0.3, "#ff6a2a", m="neon"), B(0.3, 1.62, 0.2, 0.36, 0.24, 0.3, "#ff8a3a", m="neon"),
        B(0.0, 1.62, -0.3, 0.44, 0.24, 0.3, "#3a3438"), C(0.6, 1.62, -0.4, 0.08, 0.38, 0.08, IRON, m="metal"),
    ], speed=0.98, tags=["floor"]),
    "tea_chest": cat.thing("Tea chest", (2.4, 2.2, 2.0), 65, [
        B(0.0, 0.0, 0.0, 2.3, 1.8, 1.9, HINOKI, dec="yk_teachest", wrap=True), B(0.0, 1.8, 0.0, 2.4, 0.3, 2.0, CEDAR),
        B(-1.1, 0.0, 0.0, 0.2, 1.8, 2.0, IRON, m="metal"), B(1.1, 0.0, 0.0, 0.2, 1.8, 2.0, IRON, m="metal"),
        B(0.0, 2.1, 0.0, 0.9, 0.1, 0.24, IRON, m="metal"),
    ], speed=0.96, tags=["floor"]),
    "step_chest": cat.thing("Stair chest", (3.4, 4.2, 1.6), 95, [
        B(-1.13, 0.0, 0.0, 1.14, 1.4, 1.5, CEDAR_RED, dec="yk_drawers", wrap=True), B(0.0, 0.0, 0.0, 1.12, 2.8, 1.5, "#9a4a2c", dec="yk_drawers", wrap=True),
        B(1.13, 0.0, 0.0, 1.14, 4.1, 1.5, CEDAR_RED, dec="yk_drawers", wrap=True),
        B(-1.13, 1.4, 0.0, 1.14, 0.1, 1.6, CEDAR_DARK), B(0.0, 2.8, 0.0, 1.12, 0.1, 1.6, CEDAR_DARK), B(1.13, 4.1, 0.0, 1.14, 0.1, 1.6, CEDAR_DARK),
    ], speed=0.85, tags=["tall"]),
    "mirror_stand": cat.thing("Dressing mirror", (2.0, 4.0, 1.3), 45, [
        B(0.0, 0.0, 0.0, 2.0, 1.2, 1.2, LACQUER_RED), B(0.0, 0.2, 0.6, 1.7, 0.36, 0.06, GOLD, m="metal"), B(0.0, 0.68, 0.6, 1.7, 0.36, 0.06, GOLD, m="metal"),
        B(0.0, 1.2, 0.0, 2.0, 0.1, 1.3, LACQUER), B(-0.8, 1.3, -0.3, 0.16, 2.1, 0.16, LACQUER_RED), B(0.8, 1.3, -0.3, 0.16, 2.1, 0.16, LACQUER_RED),
        M("disc", 0.0, 1.8, -0.3, 2.0, 2.2, 0.2, GOLD, m="metal"), M("disc", 0.0, 1.98, -0.24, 1.7, 1.84, 0.2, "#cfeaf4", m="glass"),
    ], speed=1.0, tags=["tall"]),
    "fan_stand": cat.thing("Folding fan", (3.0, 2.2, 0.9), 25, [
        B(0.0, 0.0, 0.0, 1.8, 0.2, 0.9, LACQUER), B(-0.5, 0.2, 0.0, 0.14, 0.5, 0.2, LACQUER), B(0.5, 0.2, 0.0, 0.14, 0.5, 0.2, LACQUER),
        M("fan", 0.0, 0.5, 0.0, 3.0, 1.7, 0.16, "#f4504a", dec="yk_fan"), B(0.0, 0.44, 0.0, 0.9, 0.3, 0.3, INK),
    ], speed=1.14, tags=["small", "table"]),
    "mask_stand": cat.thing("Theatre mask", (1.7, 4.0, 1.2), 35, [
        C(0.0, 0.0, 0.0, 1.5, 0.24, 1.2, LACQUER), C(0.0, 0.24, 0.0, 0.22, 1.9, 0.22, LACQUER), B(0.0, 2.0, -0.1, 1.6, 1.96, 0.4, "#8a1e2e"),
        S(0.0, 2.24, 0.16, 1.24, 1.66, 0.7, "#fdf6e6"), B(0.0, 3.54, 0.16, 1.16, 0.4, 0.5, INK),
        B(-0.28, 3.1, 0.46, 0.34, 0.08, 0.08, INK), B(0.28, 3.1, 0.46, 0.34, 0.08, 0.08, INK), B(0.0, 2.62, 0.5, 0.34, 0.1, 0.08, "#c8202a"),
    ], speed=1.08, tags=["tall"]),
    "go_board": cat.thing("Go board", (2.5, 1.6, 2.5), 50, [
        B(0.0, 0.6, 0.0, 2.2, 0.6, 2.2, "#e0b058"), B(-0.8, 0.0, -0.8, 0.4, 0.6, 0.4, CEDAR), B(0.8, 0.0, -0.8, 0.4, 0.6, 0.4, CEDAR),
        B(-0.8, 0.0, 0.8, 0.4, 0.6, 0.4, CEDAR), B(0.8, 0.0, 0.8, 0.4, 0.6, 0.4, CEDAR), B(0.0, 1.2, 0.0, 2.1, 0.04, 2.1, "#e8bc68", dec="yk_go", wrap=True),
        C(-0.5, 1.24, 0.3, 0.28, 0.1, 0.28, INK), C(0.2, 1.24, -0.2, 0.28, 0.1, 0.28, "#fdfaf2"),
        C(1.0, 1.2, -0.95, 0.5, 0.4, 0.5, CEDAR_RED), C(-1.0, 1.2, 0.95, 0.5, 0.4, 0.5, CEDAR_RED),
    ], speed=1.0, tags=["small"]),
    # ---- the gardens' and the court's
    "stone_lantern": cat.thing("Stone lantern", (2.6, 4.8, 2.6), 85, [
        C(0.0, 0.0, 0.0, 2.0, 0.4, 2.0, STONE_DARK), C(0.0, 0.4, 0.0, 0.9, 1.7, 0.9, STONE), B(0.0, 2.1, 0.0, 1.8, 0.36, 1.8, STONE_DARK),
        B(0.0, 2.46, 0.0, 1.3, 1.0, 1.3, "#ffb04a", m="neon", dec="yk_stonelamp", wrap=True),
        B(0.0, 3.46, 0.0, 2.6, 0.3, 2.6, STONE_DARK), K(0.0, 3.76, 0.0, 2.2, 0.7, 2.2, STONE), B(0.0, 4.3, 0.0, 0.44, 0.5, 0.44, STONE_LIGHT),
    ], speed=0.88, tags=["garden"]),
    "broom": cat.thing("Bamboo broom", (1.6, 5.0, 1.3), 30, [
        K(0.0, 0.0, 0.0, 1.6, 2.2, 1.3, "#a8803a"), C(0.0, 1.5, 0.0, 0.56, 0.3, 0.56, INK), C(0.0, 1.8, 0.0, 0.24, 3.2, 0.24, BAMBOO),
        C(0.0, 2.8, 0.0, 0.3, 0.1, 0.3, MOSS_DARK), C(0.0, 3.9, 0.0, 0.3, 0.1, 0.3, MOSS_DARK),
    ], speed=1.14, tags=["tall"]),
    "chime_stand": cat.thing("Wind chimes", (2.9, 4.0, 1.1), 30, [
        B(-1.3, 0.0, 0.0, 0.2, 3.7, 0.2, CEDAR_RED), B(1.3, 0.0, 0.0, 0.2, 3.7, 0.2, CEDAR_RED), B(-1.3, 0.0, 0.0, 0.3, 0.2, 1.1, CEDAR_DARK), B(1.3, 0.0, 0.0, 0.3, 0.2, 1.1, CEDAR_DARK),
        B(0.0, 3.7, 0.0, 2.9, 0.3, 0.5, CEDAR_DARK),
        C(-0.8, 2.9, 0.0, 0.66, 0.5, 0.66, "#7ad8f0", m="glass"), C(0.0, 2.7, 0.0, 0.66, 0.5, 0.66, "#f09ab8", m="glass"), C(0.8, 2.9, 0.0, 0.66, 0.5, 0.66, "#a8e88a", m="glass"),
        B(-0.8, 2.6, 0.0, 0.06, 1.1, 0.06, INK), B(0.0, 2.4, 0.0, 0.06, 1.3, 0.06, INK), B(0.8, 2.6, 0.0, 0.06, 1.1, 0.06, INK),
        B(-0.8, 1.6, 0.0, 0.5, 1.0, 0.08, "#fbf6e8"), B(0.0, 1.4, 0.0, 0.5, 1.0, 0.08, "#ffe08a"), B(0.8, 1.6, 0.0, 0.5, 1.0, 0.08, "#fbf6e8"),
    ], speed=1.05, tags=["tall"]),
    "carp_streamer": cat.thing("Carp streamer", (1.4, 5.2, 3.4), 45, [
        C(0.0, 0.0, -1.4, 0.8, 0.24, 0.6, STONE_DARK), C(0.0, 0.2, -1.4, 0.22, 4.7, 0.22, HINOKI), S(0.0, 4.8, -1.4, 0.4, 0.4, 0.4, GOLD, m="metal"),
        B(0.0, 3.0, -0.1, 1.2, 1.4, 2.2, "#e8503a", dec="yk_scales", wrap=True), B(0.0, 3.1, 1.1, 1.0, 1.2, 0.3, "#fdf6e6"),
        B(0.0, 2.9, -1.0, 1.4, 1.56, 0.3, "#fdf6e6"), B(-0.62, 3.8, -0.8, 0.08, 0.36, 0.36, INK), B(0.62, 3.8, -0.8, 0.08, 0.36, 0.36, INK),
        B(0.0, 3.5, 1.45, 0.3, 0.9, 0.5, "#e8503a"), B(0.0, 2.7, 1.45, 0.3, 0.9, 0.5, "#e8503a"),
    ], speed=1.02, tags=["tall"]),
    "tanuki": cat.thing("Pottery badger", (2.2, 3.8, 1.9), 60, [
        B(0.0, 0.0, 0.0, 2.0, 0.24, 1.7, STONE_DARK), B(0.0, 0.24, 0.0, 1.8, 1.7, 1.4, CLAY), B(0.0, 0.5, 0.7, 1.3, 1.2, 0.2, "#f4e4c0"),
        B(0.0, 1.94, 0.05, 1.4, 1.0, 1.2, CLAY), B(0.0, 1.98, 0.7, 0.7, 0.44, 0.3, "#f4e4c0"), B(0.0, 2.3, 0.86, 0.26, 0.2, 0.16, INK),
        B(-0.36, 2.5, 0.66, 0.36, 0.3, 0.1, INK), B(0.36, 2.5, 0.66, 0.36, 0.3, 0.1, INK), B(-0.36, 2.58, 0.72, 0.14, 0.16, 0.06, "#ffffff"), B(0.36, 2.58, 0.72, 0.14, 0.16, 0.06, "#ffffff"),
        B(0.0, 2.94, 0.0, 2.1, 0.2, 1.9, STRAW), B(0.0, 3.14, 0.0, 1.4, 0.3, 1.3, STRAW), B(0.0, 3.44, 0.0, 0.7, 0.3, 0.7, STRAW),
        B(-1.0, 0.9, 0.3, 0.2, 0.9, 0.5, CLAY), B(1.0, 0.7, 0.3, 0.2, 1.1, 0.7, "#f6f4ee"),
    ], speed=0.95, tags=["garden"]),
    "fox_statue": cat.thing("Stone fox", (1.6, 3.8, 2.4), 70, [
        B(0.0, 0.0, 0.0, 1.6, 0.6, 2.4, STONE_DARK), B(0.0, 0.6, -0.4, 1.1, 1.3, 1.2, STONE_LIGHT), B(0.0, 1.2, 0.2, 1.0, 1.2, 0.8, STONE_LIGHT),
        B(-0.32, 0.6, 0.5, 0.3, 1.1, 0.34, STONE_LIGHT), B(0.32, 0.6, 0.5, 0.3, 1.1, 0.34, STONE_LIGHT), B(0.0, 2.3, 0.3, 0.96, 0.8, 0.8, STONE_LIGHT),
        B(0.0, 2.36, 0.84, 0.44, 0.36, 0.4, STONE_LIGHT), B(-0.3, 3.1, 0.2, 0.26, 0.6, 0.2, STONE_LIGHT), B(0.3, 3.1, 0.2, 0.26, 0.6, 0.2, STONE_LIGHT),
        B(0.0, 1.9, 0.3, 1.1, 0.4, 0.94, "#e03a2a"), B(0.0, 1.3, 0.64, 0.8, 0.7, 0.12, "#e03a2a"), B(0.0, 0.8, -1.04, 0.5, 2.0, 0.3, STONE_LIGHT),
        B(-0.26, 2.74, 0.71, 0.2, 0.1, 0.04, INK), B(0.26, 2.74, 0.71, 0.2, 0.1, 0.04, INK),
    ], speed=0.92, tags=["garden"]),
})


# ================================================================ building blocks
def bx(b, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, colour: str,
       wrap: bool = False, **kw: Any) -> Dict[str, Any]:
    """A box by its bounds; ``wrap`` prints its decal on every face."""
    part = b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0], [x1 - x0, y1 - y0, z1 - z0],
                 colour, **kw)
    if wrap:
        part["dw"] = 1
    return part


def across(b, axis: str, at: float, lo: float, hi: float, y0: float, y1: float, t: float, colour: str,
           **kw: Any) -> Dict[str, Any]:
    """A box ``t`` thick on the line ``at``, running along ``axis`` from ``lo`` to ``hi``."""
    if axis == "x":
        return bx(b, lo, hi, y0, y1, at - t / 2.0, at + t / 2.0, colour, **kw)
    return bx(b, at - t / 2.0, at + t / 2.0, y0, y1, lo, hi, colour, **kw)


Air = Tuple[float, float, float, float, float, float]      # x0, x1, z0, z1, y0, y1


def mass(b, area: Rect, y0: float, y1: float, colour: str, air: Sequence[Air] = (), **kw: Any) -> None:
    """Solid ground from ``y0`` up to ``y1``, with every room, shaft and basin
    in ``air`` left out of it: cut into layers at their floors and ceilings,
    each layer tiled round the holes in it."""
    x0, x1, z0, z1 = area
    near = [a for a in air if a[0] < x1 - 1e-6 and a[1] > x0 + 1e-6 and a[2] < z1 - 1e-6 and
            a[3] > z0 + 1e-6 and a[4] < y1 - 1e-6 and a[5] > y0 + 1e-6]
    cuts = sorted({y0, y1} | {v for a in near for v in (a[4], a[5]) if y0 + 1e-6 < v < y1 - 1e-6})
    began: Dict[Rect, float] = {}
    for ya, yb in zip(cuts, cuts[1:]):
        holes = [a[:4] for a in near if a[4] < yb - 1e-6 and a[5] > ya + 1e-6]
        pieces = carve(area, holes) if holes else [area]
        for r in [r for r in began if r not in pieces]:
            bx(b, r[0], r[1], began.pop(r), ya, r[2], r[3], colour, **kw)
        for r in pieces:
            began.setdefault(r, ya)
    for r, ya in began.items():
        bx(b, r[0], r[1], ya, y1, r[2], r[3], colour, **kw)


def panes(b, axis: str, at: float, a: float, c: float, y0: float, y1: float, colour: str = PAPER,
          decal: str = "yk_shoji", wide: float = 4.6, t: float = 0.24) -> None:
    """Paper screens in an opening, lit from inside, one print to a panel."""
    n = max(1, int(math.ceil((c - a) / wide - 1e-6)))
    for k in range(n):
        across(b, axis, at, a + (c - a) * k / n, a + (c - a) * (k + 1) / n, y0, y1, t, colour,
               material="neon", decal=decal, wrap=True)


Hole = Tuple[float, float, float, float]


def house_wall(b, axis: str, at: float, lo: float, hi: float, y0: float, y1: float, out: int,
               colour: str = PLASTER, t: float = T, doors: Sequence[Hole] = (), paper: Sequence[Hole] = (),
               opens: Sequence[Hole] = (), posts: Sequence[float] = (), beams: Sequence[float] = (),
               frame: str = CEDAR_DARK, timber: str = CEDAR, glow: str = PAPER) -> None:
    """A timber-framed wall: plaster between posts and beams that stand proud
    of both its faces; ``doors`` (trimmed), ``paper`` windows (lit screens in
    a frame) and ``opens`` (left as they are), each (start, end, bottom,
    top)."""
    openings(b, axis, at, t, lo, hi, y0, y1, colour, list(doors) + list(paper) + list(opens))
    for a, c, sill, top in paper:
        panes(b, axis, at, a, c, sill, top, glow)
        window(b, axis, at, t, a, c, sill, top, frame, out=out)
    for a, c, bottom, top in doors:
        if top < y1 - 0.8:
            trim(b, axis, at, t, a, c, max(y0, bottom), top, frame, width=0.7, proud=0.22)
    for u in posts:
        across(b, axis, at, u - 0.5, u + 0.5, y0, y1, t + 0.5, timber)
    for y in beams:
        across(b, axis, at, lo, hi, y - 0.4, y + 0.4, t + 0.32, timber)


def tatami(b, area: Rect, y: float) -> None:
    tiled(b, area, y, "#c4c47e", "yk_tatami", 7.0)


def boards(b, area: Rect, y: float, colour: str = CEDAR_RED) -> None:
    tiled(b, area, y, colour, "planks", 12.0)


def doorstep(b, x0: float, x1: float, z0: float, z1: float, y: float, colour: str = CEDAR_DARK) -> None:
    """Floor through a doorway in an outside wall."""
    bx(b, x0, x1, y - 1.0, y, z0, z1, colour)


def balustrade(b, axis: str, at: float, lo: float, hi: float, y: float, colour: str = VERMILION,
               h: float = 3.2, every: float = 7.6, cap: str = GOLD, gaps: Sequence[Tuple[float, float]] = ()
               ) -> None:
    """A lacquered rail: three bars and posts with a gilt knob, open between."""
    spans, cursor = [], lo
    for a, c in sorted(gaps):
        if a - cursor > 1.0:
            spans.append((cursor, a))
        cursor = max(cursor, c)
    if hi - cursor > 1.0:
        spans.append((cursor, hi))
    for a, c in spans:
        for y0, dy, t in ((0.35, 0.3, 0.3), (1.6, 0.3, 0.3), (h - 0.45, 0.42, 0.46)):
            across(b, axis, at, a, c, y + y0, y + y0 + dy, t, colour)
        n = max(1, int(round((c - a) / every)))
        for k in range(n + 1):
            u = min(c - 0.35, max(a + 0.35, a + (c - a) * k / n))
            across(b, axis, at, u - 0.35, u + 0.35, y, y + h + 0.3, 0.7, colour)
            if cap:
                across(b, axis, at, u - 0.28, u + 0.28, y + h + 0.3, y + h + 0.8, 0.56, cap, material="metal")


def fence(b, axis: str, at: float, lo: float, hi: float, y: float, h: float = 2.8, every: float = 9.0,
          gaps: Sequence[Tuple[float, float]] = ()) -> None:
    """A garden fence of split bamboo."""
    balustrade(b, axis, at, lo, hi, y, BAMBOO, h, every, "", gaps)


def tile_roof(b, area: Rect, y: float, tiers: int, rise: float, inset: Tuple[float, float],
              sides: str = "WENS", every: float = 7.6, ridge: str = "", colour: str = ROOF,
              edge: str = ROOF_LIGHT, fish: bool = False) -> float:
    """A glazed roof in steps: each tier in from the last by ``inset`` (x, z)
    on the ``sides`` that slope (W, E, N, S), its eaves edged in a lighter
    tile, ribs of tile down its treads, the corners turned up; ``ridge`` ("x"
    or "z") lays the ridge along the top.  Returns the height of the top."""
    x0, x1, z0, z1 = area
    for i in range(tiers):
        r = (x0 + (inset[0] * i if "W" in sides else 0.0), x1 - (inset[0] * i if "E" in sides else 0.0),
             z0 + (inset[1] * i if "N" in sides else 0.0), z1 - (inset[1] * i if "S" in sides else 0.0))
        y0, y1 = y + rise * i, y + rise * (i + 1)
        bx(b, r[0], r[1], y0, y1, r[2], r[3], colour, studs=True)
        last = i == tiers - 1
        for side, axis, at, sgn, step in (("W", "z", r[0], 1, inset[0]), ("E", "z", r[1], -1, inset[0]),
                                          ("N", "x", r[2], 1, inset[1]), ("S", "x", r[3], -1, inset[1])):
            if side not in sides:
                continue
            lo, hi = (r[2], r[3]) if axis == "z" else (r[0], r[1])
            across(b, axis, at + sgn * 0.3, lo - 0.2, hi + 0.2, y1 - 0.35, y1 + 0.25, 1.0 if axis == "z" else 1.02, edge)
            if last and ridge:
                continue
            n = int((hi - lo) // every)
            for k in range(1, n):
                u = lo + (hi - lo) * k / n
                if axis == "z":
                    bx(b, *sorted((at + sgn * 0.8, at + sgn * step)), y1, y1 + 0.22, u - 0.25, u + 0.25, edge, collide=False)
                else:
                    bx(b, u - 0.25, u + 0.25, y1, y1 + 0.22, *sorted((at + sgn * 0.8, at + sgn * step)), edge, collide=False)
        for sx, sz, cx, cz in (("W", "N", r[0], r[2]), ("E", "N", r[1], r[2]), ("W", "S", r[0], r[3]), ("E", "S", r[1], r[3])):
            if sx in sides and sz in sides:
                b.box([cx, y1 + 0.42, cz], [2.6, 0.86, 2.6], edge)
                b.box([cx + (-0.7 if sx == "W" else 0.7), y1 + 1.0, cz + (-0.7 if sz == "N" else 0.7)], [1.2, 0.5, 1.2], GOLD,
                      material="metal")
    top = y + rise * tiers
    if ridge:
        i = tiers - 1
        r = (x0 + (inset[0] * i if "W" in sides else 0.0), x1 - (inset[0] * i if "E" in sides else 0.0),
             z0 + (inset[1] * i if "N" in sides else 0.0), z1 - (inset[1] * i if "S" in sides else 0.0))
        cx, cz = (r[0] + r[1]) / 2.0, (r[2] + r[3]) / 2.0
        lo, hi = (r[0] + 1.6, r[1] - 1.6) if ridge == "x" else (r[2] + 1.6, r[3] - 1.6)
        at = cz if ridge == "x" else cx
        across(b, ridge, at, lo, hi, top, top + 1.0, 2.6, edge)
        across(b, ridge, at, lo - 0.6, hi + 0.6, top + 1.0, top + 1.7, 1.6, ROOF_DARK)
        top += 1.7
        if fish:
            for u, sgn in ((lo + 0.6, -1), (hi - 0.6, 1)):
                _roof_fish(b, ridge, at, u, top, sgn)
    return top


def _roof_fish(b, axis: str, at: float, u: float, y: float, sgn: int) -> None:
    """The gilt carp that stands on its chin at the end of a ridge."""
    for du, y0, y1, w, t in ((0.0, 0.0, 1.5, 1.7, 1.5), (0.35, 1.5, 2.8, 1.3, 1.2), (0.0, 2.8, 3.8, 1.0, 0.9)):
        across(b, axis, at, u + sgn * du - w / 2.0, u + sgn * du + w / 2.0, y + y0, y + y1, t, GOLD, material="metal")
    for du in (-0.6, 0.6):
        across(b, axis, at, u + du - 0.3, u + du + 0.3, y + 3.8, y + 5.0, 0.6, GOLD, material="metal")


# ---------------------------------------------------------------- growing things
BARK = "#5e4030"


def maple(b, x: float, z: float, y: float, s: float, rng: random.Random, colour: str = "") -> None:
    """A maple in autumn: a forked trunk and slabs of leaf."""
    c = colour or rng.choice(MAPLES)
    b.box([x, y + 3.4 * s, z], [1.4 * s, 6.8 * s, 1.4 * s], BARK)
    b.box([x + 1.3 * s, y + 6.6 * s, z], [0.8 * s, 3.6 * s, 0.8 * s], BARK, r=[0.0, 0.0, -0.7], collide=False)
    b.box([x - 1.2 * s, y + 6.4 * s, z + 0.4 * s], [0.8 * s, 3.4 * s, 0.8 * s], BARK, r=[0.0, 0.0, 0.7], collide=False)
    for dx, dy, dz, w, h, d in ((0.0, 9.4, 0.0, 8.4, 2.6, 7.6), (2.6, 7.7, 1.0, 5.4, 1.8, 5.6), (-2.8, 7.9, -0.8, 5.6, 1.9, 5.2),
                                (0.4, 11.4, -0.4, 5.4, 1.9, 5.0)):
        k = rng.uniform(0.9, 1.1)
        part = b.box([x + dx * s, y + dy * s, z + dz * s], [w * s * k, h * s, d * s * k], c if dy < 11.0 else rng.choice(MAPLES),
                     collide=False, decal="yk_leaves")
        part["dw"] = 1


def cedar(b, x: float, z: float, y: float, s: float, dark: bool = False) -> None:
    """A tall mountain cedar, in square steps."""
    b.box([x, y + 2.6 * s, z], [1.3 * s, 5.2 * s, 1.3 * s], "#6a4430")
    greens = ("#1f5a4a", "#27695a", "#2f7a62") if not dark else ("#1c4a52", "#22565e", "#2a636a")
    for i, (h, w) in enumerate(((5.6, 7.4), (9.0, 5.9), (12.4, 4.3), (15.6, 2.6))):
        b.box([x, y + h * s, z], [w * s, 2.9 * s, w * s], greens[i % 3], r=[0.0, (i % 2) * math.pi / 4.0, 0.0], collide=False)


def cloud_pine(b, x: float, z: float, y: float, s: float, lean: float = 1.0) -> None:
    """A garden pine, trained and clipped for a century into cushions."""
    b.box([x, y + 1.6 * s, z], [1.2 * s, 3.2 * s, 1.2 * s], BARK)
    b.box([x + 0.9 * lean * s, y + 4.3 * s, z], [1.0 * s, 2.6 * s, 1.0 * s], BARK)
    b.box([x + 0.1 * lean * s, y + 6.7 * s, z + 0.3 * s], [0.8 * s, 2.6 * s, 0.8 * s], BARK, collide=False)
    for dx, dy, dz, w in ((3.2, 5.8, 0.6, 5.0), (-2.4, 6.7, -0.6, 4.4), (0.4, 8.2, 0.4, 5.6), (1.6, 7.2, -2.0, 3.6)):
        b.sphere([x + dx * lean * s, y + dy * s, z + dz * s], [w * s, 1.7 * s, w * 0.86 * s], "#2c7a4e", collide=False)
        b.sphere([x + dx * lean * s, y + (dy + 0.36) * s, z + dz * s], [w * 0.8 * s, 1.5 * s, w * 0.7 * s], "#3f9a5e", collide=False)


def bamboo(b, x: float, z: float, y: float, h: float, rng: random.Random) -> None:
    c = rng.choice(("#74b04a", "#86bc52", "#62a044", "#98c45a"))
    part = b.cyl([x, y + h / 2.0, z], [0.86, h, 0.86], c, decal="yk_bamboo")
    part["dw"] = 1
    a = rng.uniform(0.0, 6.0)
    for k in range(2):
        u, yy = a + k * 2.6, y + h - 1.0 - k * 2.4
        b.box([x + math.cos(u) * 1.3, yy, z + math.sin(u) * 1.3], [3.4, 0.7, 1.2], rng.choice(("#7cc050", "#5ea24a", "#98cc5e")),
              r=[0.0, -u, 0.25], collide=False)


def shrub(b, x: float, z: float, y: float, w: float, colour: str, h: float = 0.0) -> None:
    """A clipped azalea: a mound you can hide behind."""
    b.sphere([x, y + w * 0.22, z], [w, h or w * 0.62, w * 0.92], colour)


def gate(b, axis: str, x: float, z: float, y: float, w: float = 9.8, h: float = 10.6, t: float = 0.8,
         colour: str = VERMILION, feet: bool = True) -> None:
    """A shrine gate over a path that runs along ``axis``: two posts, the
    tie-beam and the long top beam with its dark cap."""
    turn = "z" if axis == "x" else "x"
    at, mid = (x, z) if axis == "x" else (z, x)
    for sgn in (-1, 1):
        u = mid + sgn * w / 2.0
        across(b, turn, at, u - t / 2.0, u + t / 2.0, y, y + h, t, colour)
        if feet:
            across(b, turn, at, u - t * 0.7, u + t * 0.7, y, y + 0.9, t * 1.4, INK)
    across(b, turn, at, mid - w / 2.0 - 0.8, mid + w / 2.0 + 0.8, y + h - 2.3, y + h - 1.6, t * 0.6, colour)
    across(b, turn, at, mid - w / 2.0 - 1.6, mid + w / 2.0 + 1.6, y + h, y + h + 0.7, t * 1.1, colour)
    across(b, turn, at, mid - w / 2.0 - 1.9, mid + w / 2.0 + 1.9, y + h + 0.7, y + h + 1.05, t * 1.4, INK)


# ---------------------------------------------------------------- lamps
def pool(b, x: float, z: float, y: float, r: float, colour: str = "#ffb45a", a: float = 0.16) -> None:
    """The light a lamp throws on the ground under it."""
    b.cyl([x, y + 0.07, z], [r, 0.04, r], colour, material="neon", alpha=a, collide=False)


def post_lamp(b, x: float, z: float, y: float, h: float = 7.0, colour: str = "#ffb04a") -> None:
    """A roofed paper lamp on a post, by a path."""
    b.box([x, y + h / 2.0, z], [0.6, h, 0.6], CEDAR_DARK)
    part = b.box([x, y + h + 1.05, z], [1.4, 2.1, 1.4], colour, material="neon", decal="yk_shoji")
    part["dw"] = 1
    b.box([x, y + h + 2.3, z], [2.6, 0.4, 2.6], ROOF_DARK)
    pool(b, x, z, y, 9.0)


def hung_lamp(b, x: float, z: float, ceiling: float, drop: float = 3.0, colour: str = "#ffc870", s: float = 1.0) -> None:
    """A paper globe on a cord from a ceiling."""
    b.box([x, ceiling - drop / 2.0, z], [0.12, drop + 0.2, 0.12], INK, collide=False)
    part = b.add("cask", [x, ceiling - drop - 1.0 * s, z], [2.1 * s, 2.0 * s, 2.1 * s], colour, material="neon", collide=False,
                 decal="yk_ribs")
    part["dw"] = 1


# ---------------------------------------------------------------- rock
def crags(b, rng: random.Random, axis: str, at: float, lo: float, hi: float, y0: float, y1: float, out: int,
          keep: Sequence[Tuple[float, float]] = (), every: float = 7.0, proud: float = 1.5,
          tones: Sequence[str] = (ROCK_DARK, ROCK_LIGHT, "#585470")) -> None:
    """Strata on a rock face: blocks of all heights standing out of it,
    their tops mossy, none across the gaps in ``keep``."""
    u = lo
    while u < hi - 1.0:
        w = min(hi - u, rng.uniform(every * 0.6, every * 1.4))
        a, c = u + 0.15, u + w - 0.15
        u += w
        if any(a < k1 + 0.6 and c > k0 - 0.6 for k0, k1 in keep) or c - a < 1.0:
            continue
        top = y0 + (y1 - y0) * rng.uniform(0.35, 0.94)
        d = rng.uniform(0.5, proud)
        z0, z1 = sorted((at, at + out * d))
        colour = rng.choice(list(tones))
        if axis == "x":
            bx(b, a, c, y0, top, z0, z1, colour)
            bx(b, a - 0.1, c + 0.1, top, top + 0.4, z0, z1 + (0.12 if out > 0 else 0.0), MOSS_DARK, collide=False)
        else:
            bx(b, z0, z1, y0, top, a, c, colour)
            bx(b, z0, z1 + (0.12 if out > 0 else 0.0), top, top + 0.4, a - 0.1, c + 0.1, MOSS_DARK, collide=False)


# ================================================================ the lie of the land
HELLS = [("#35d6d0", rect(-119.0, -107.0, 15.0, 26.0)), ("#e2512a", rect(-131.0, -122.0, 26.0, 37.0)),
         ("#e8e4d8", rect(-117.0, -107.0, 30.0, 40.0))]        # the little hells: three boiling springs
AIR: List[Air] = [
    BOILER + (CELLAR, CELLAR_TOP),
    (33.0, 43.0, 4.0, 36.0, CELLAR, CELLAR_TOP), DOWN + (CELLAR_TOP, COURT),          # the stair down to it
    (30.0, 33.0, 5.0, 13.0, CELLAR, -4.0),
    CAVE + (CELLAR, CELLAR_TOP), CAVE_STAIR + (CELLAR_TOP, COURT),
    (-84.0, -38.0, 0.0, 4.0, CELLAR, CELLAR_TOP), (-84.0, -38.0, -34.0, 0.0, CELLAR, 2.0),   # its deep pool
    CAVE_POOL + (CELLAR - 1.3, CELLAR), DEEP_POOL + (CELLAR - 1.7, CELLAR), WELL + (2.0, T1),
    (-48.0, -36.0, 14.0, 26.0, CELLAR, -3.0),                                          # cave <> boiler room
    (-124.0, -100.0, 33.0, 45.0, CELLAR, CELLAR_TOP), (-124.0, -112.0, 45.0, GZ0, CELLAR, CELLAR_TOP),
    (-8.0, 6.0, 40.0, 50.0, CELLAR, -3.0), (-8.0, 6.0, 50.0, 56.0, GORGE, -5.0),       # boiler room > gorge
    (-8.0, 6.0, 56.0, 64.0, GORGE, -8.0), (-8.0, 6.0, 64.0, GZ0, GORGE, -12.0),
    BIG_BATH + (-0.4, COURT), OPEN_BATH + (-1.6, COURT), STREAM + (-1.4, COURT),
    GORGE_STAIR + (GORGE, COURT), POND + (11.0, T1),
] + [hell + (-1.2, COURT) for _, hell in HELLS]


def _land(b: ArenaArea) -> Dict[str, Layer]:
    """The hillside itself, terrace by terrace, the caves left out of it; and
    the layers its covers are laid on."""
    mass(b, rect(-132.0, 132.0, 0.0, GZ0), DEEP, -0.6, ROCK, AIR)
    mass(b, rect(-132.0, 132.0, -62.0, 0.0), DEEP, T1 - 0.6, ROCK, AIR)
    mass(b, rect(-132.0, 132.0, -102.0, -62.0), DEEP, T2 - 0.6, ROCK)
    mass(b, rect(-132.0, 132.0, GZ1, 146.0), DEEP, -0.6, ROCK)
    # the gorge: its two banks, the river bed, the ledge that runs behind the falls
    mass(b, rect(-132.0, 132.0, GZ0, 82.0), DEEP, GORGE - 0.6, ROCK)
    mass(b, rect(-132.0, 132.0, 82.0, 98.0), DEEP, BED - 0.6, ROCK)
    mass(b, rect(-132.0, 132.0, 98.0, GZ1), DEEP, GORGE - 0.6, ROCK)
    for r, low in ((rect(-132.0, -112.0, GZ0, 82.0), GORGE - 0.6), (rect(-132.0, -122.0, 82.0, 98.0), BED - 0.6),
                   (rect(-132.0, -122.0, 98.0, GZ1), GORGE - 0.6)):
        mass(b, r, low, CELLAR - 0.6, ROCK)
        slab(b, r, CELLAR, 0.6, STONE_DARK, studs=True)
    # the hill above the terrace, zigzagging up to the shrine and along to the drum
    for r, top in ((rect(-132.0, -80.0, -146.0, -122.0), SHRINE), (rect(-132.0, -94.0, -122.0, -102.0), SHRINE),
                   (LAND_A, LEVEL_A), (LEG1, T2), (LEG2, LEVEL_A), (LAND_B, LEVEL_B), (LEG3, LEVEL_B),
                   (rect(-80.0, -44.0, -146.0, -134.0), 57.0), (rect(-44.0, 66.0, -146.0, -134.0), 56.0),
                   (rect(-44.0, 66.0, -134.0, -124.0), DRUM), (rect(-44.0, 66.0, -124.0, -112.0), 37.0),
                   (rect(4.0, 66.0, -112.0, -102.0), 31.5), (rect(-44.0, 4.0, -112.0, -102.0), T2), (DRUM_YARD, DRUM)):
        mass(b, r, DEEP, top - 0.6, ROCK)
    step = dict(rise=1.05)
    flight(b, "x", LEG1[1], LEG1[0], LEG1[2], LEG1[3], T2, LEVEL_A, STONE, fill=T2 - 0.6, **step)
    flight(b, "x", LEG2[0], LEG2[1], LEG2[2], LEG2[3], LEVEL_A, LEVEL_B, STONE, fill=LEVEL_A - 0.6, **step)
    flight(b, "x", LEG3[1], LEG3[0], LEG3[2], LEG3[3], LEVEL_B, SHRINE, STONE, fill=LEVEL_B - 0.6, **step)
    flight(b, "x", -44.0, 66.0, -134.0, -124.0, LEVEL_B, DRUM, PATH, fill=DRUM - 0.6, studs=True, **step)
    for area, y0, y1 in ((GATE_STEPS, T1, T2), (E_STEPS2, T1, T2), (DRUM_STEPS, T2, DRUM)):
        flight(b, "z", area[3], area[2], area[0], area[1], y0, y1, STONE, fill=y0 - 0.6, **step)
    for area in (W_STEPS, E_STEPS):
        flight(b, "z", area[3], area[2], area[0], area[1], COURT, T1, STONE, fill=-0.6, **step)
    flight(b, "x", GORGE_STAIR[0], GORGE_STAIR[1], GORGE_STAIR[2], GORGE_STAIR[3], COURT, GORGE, STONE, fill=GORGE, rise=1.2)
    flight(b, "x", -20.0, -60.0, 100.0, GZ1, COURT, GORGE, STONE, fill=GORGE - 0.6, rise=1.2)
    flight(b, "x", -122.0, -102.0, 100.0, GZ1, CELLAR, GORGE, STONE_DARK, fill=GORGE - 0.6, **step)
    # the stairs underground
    flight(b, "z", DOWN[3], DOWN[2], DOWN[0], DOWN[1], F1, CELLAR, CEDAR, fill=CELLAR, rise=1.1)
    flight(b, "z", CAVE_STAIR[3], CAVE_STAIR[2], CAVE_STAIR[0], CAVE_STAIR[1], F1, CELLAR, STONE, fill=CELLAR, rise=1.1)
    flight(b, "z", 50.0, 68.0, -8.0, 6.0, CELLAR, GORGE, STONE_DARK, fill=GORGE, **step)
    layers = {"court": Layer(b, -0.6), "garden": Layer(b, T1 - 0.6), "terrace": Layer(b, T2 - 0.6), "road": Layer(b, -0.6),
              "gorge": Layer(b, GORGE - 0.6), "bed": Layer(b, BED - 0.6), "drum": Layer(b, DRUM - 0.6), "shrine": Layer(b, SHRINE - 0.6),
              "azalea": Layer(b, 36.4), "low": Layer(b, 30.9)}
    court, garden = layers["court"], layers["garden"]
    for r in (MAIN, WEST, EAST, OPEN_BATH, STREAM, GORGE_STAIR, W_STEPS, E_STEPS) + tuple(h for _, h in HELLS):
        court.reserve(r)
    for r in (POND, WELL, GATE_STEPS, E_STEPS2, KURA):
        garden.reserve(r)
    layers["terrace"].reserve(DRUM_STEPS)
    layers["gorge"].reserve(rect(-132.0, -112.0, GZ0, 82.0))
    layers["gorge"].reserve(rect(-132.0, -102.0, 98.0, GZ1))
    layers["gorge"].reserve(rect(-60.0, -20.0, 100.0, GZ1))
    layers["bed"].reserve(rect(-132.0, -122.0, 82.0, 98.0))
    return layers


def _ground(b: ArenaArea, layers: Dict[str, Layer], rng: random.Random) -> None:
    """What is left once every place has laid its own floor: turf and moss."""
    layers["court"].lay(rect(-132.0, 132.0, 0.0, GZ0), COURT, "#58a04a", studs=True, material="grass")
    layers["garden"].lay(rect(-132.0, 132.0, -62.0, 0.0), T1, MOSS, studs=True, material="grass")
    layers["terrace"].lay(rect(-132.0, 132.0, -102.0, -62.0), T2, "#559c46", studs=True, material="grass")
    layers["terrace"].lay(rect(-44.0, 4.0, -112.0, -102.0), T2, PATH, studs=True)
    layers["road"].lay(rect(-132.0, 132.0, GZ1, 146.0), COURT, "#559448", studs=True, material="grass")
    layers["gorge"].lay(rect(-132.0, 132.0, GZ0, 82.0), GORGE, "#8a8c9c", studs=True)
    layers["gorge"].lay(rect(-132.0, 132.0, 98.0, GZ1), GORGE, "#8a8c9c", studs=True)
    layers["bed"].lay(rect(-132.0, 132.0, 82.0, 98.0), BED, "#5a7484")
    layers["drum"].lay(DRUM_YARD, DRUM, "#5fa650", studs=True, material="grass")
    layers["shrine"].lay(rect(-132.0, -80.0, -146.0, -122.0), SHRINE, "#5fa650", studs=True, material="grass")
    layers["shrine"].lay(rect(-132.0, -94.0, -122.0, -102.0), SHRINE, "#5fa650", studs=True, material="grass")
    layers["azalea"].lay(rect(-44.0, 66.0, -124.0, -112.0), 37.0, "#4c9444", studs=True, material="grass")
    layers["low"].lay(rect(4.0, 66.0, -112.0, -102.0), 31.5, "#559c46", studs=True, material="grass")
    slab(b, LAND_A, LEVEL_A, 0.6, PATH, studs=True)
    slab(b, LAND_B, LEVEL_B, 0.6, PATH, studs=True)
    for r, top in ((rect(-80.0, -44.0, -146.0, -134.0), 57.0), (rect(-44.0, 66.0, -146.0, -134.0), 56.0)):
        slab(b, r, top, 0.6, MOSS_DARK, studs=True, material="grass")


# how high the rock stands round the place, band by band: (z from, z to, west, east)
RIM = [(-154.0, -102.0, 78.0, 62.0), (-102.0, -62.0, 48.0, 46.0), (-62.0, 0.0, 36.0, 34.0), (0.0, GZ0, 25.0, 22.0),
       (GZ0, GZ1, 31.0, 12.0), (GZ1, 154.0, 17.0, 15.0)]


def _edges(b: ArenaArea, rng: random.Random) -> None:
    """The edge of the world: the mountain on three sides, a low wall over the
    valley on the fourth (and what cannot be seen over all of them)."""
    m = b.margin
    hx, hz = HALF
    for z0, z1, west, east in RIM:
        for side, top in ((-1, west), (1, east)):
            lo, hi = sorted((side * hx, side * (hx + m)))
            if side > 0 and z0 == GZ0:
                # the river goes out under an arch in the rock
                for za, zb, y0, y1, xa in ((GZ0, 82.0, DEEP, top, lo), (98.0, GZ1, DEEP, top, lo), (82.0, 98.0, -11.0, top, lo),
                                           (82.0, 98.0, DEEP, BED - 0.6, lo), (82.0, 98.0, BED - 0.6, -11.0, hi - 3.0)):
                    bx(b, xa, hi, y0, y1, za, zb, ROCK if xa == lo else "#1c2030")
            else:
                bx(b, lo, hi, DEEP, top, z0, z1, ROCK)
            bx(b, lo, hi, top, 116.0, z0, z1, ROCK, alpha=0.0)
            # its crest: blocks of rock and moss, and cedars standing on them
            n = max(2, int((z1 - z0) // 17))
            for i in range(n):
                u = z0 + (z1 - z0) * (i + 0.5) / n
                h = rng.uniform(2.0, 8.0)
                x = side * (hx + m / 2.0 + rng.uniform(-1.5, 3.0))
                b.box([x, top + h / 2.0, u], [m * rng.uniform(0.6, 0.95), h, (z1 - z0) / n - 0.6], rng.choice([ROCK_DARK, ROCK_LIGHT]),
                      collide=False)
                b.box([x, top + h + 0.25, u], [m * 0.56, 0.5, (z1 - z0) / n - 1.4], MOSS_DARK, collide=False)
                cedar(b, x + rng.uniform(-3.0, 3.0), u, top + h, rng.uniform(1.2, 2.0), dark=i % 2 == 0)
            crags(b, rng, "z", side * hx, z0 + 0.2, z1 - 0.2, {-154.0: 38.0, -102.0: T2, -62.0: T1, 0.0: COURT, GZ0: GORGE, GZ1: COURT}[z0]
                  if side > 0 or z0 != -154.0 else SHRINE, top - 1.0, -side, every=9.0, proud=1.8,
                  keep=((81.0, 99.0),) if z0 == GZ0 else ())
    for x0, x1, top in ((-hx, -80.0, 78.0), (-80.0, 66.0, 74.0), (66.0, hx, 62.0)):
        bx(b, x0, x1, DEEP, top, -hz - m, -hz, ROCK)
        bx(b, x0, x1, top, 116.0, -hz - m, -hz, ROCK, alpha=0.0)
        n = int((x1 - x0) // 14)
        for i in range(n):
            u = x0 + (x1 - x0) * (i + 0.5) / n
            h = rng.uniform(2.0, 9.0)
            b.box([u, top + h / 2.0, -hz - m / 2.0], [(x1 - x0) / n - 0.6, h, m * 0.8], rng.choice([ROCK_DARK, ROCK_LIGHT]), collide=False)
            cedar(b, u + rng.uniform(-3.0, 3.0), -hz - m / 2.0, top + h, rng.uniform(1.0, 1.8), dark=i % 2 == 0)
        crags(b, rng, "x", -hz, x0 + 0.2, x1 - 0.2, {-hx: SHRINE, -80.0: 56.0, 66.0: DRUM}[x0], top - 1.0, 1, every=9.0, proud=1.8)
    # the valley side: a mossy parapet you can look over, and nothing beyond it to stand on
    bx(b, -hx, hx, DEEP, 3.0, hz, hz + m, STONE_DARK)
    bx(b, -hx, hx, 3.0, 3.6, hz, hz + 3.0, STONE_LIGHT)
    bx(b, -hx, hx, 3.6, 116.0, hz, hz + m, STONE, alpha=0.0)
    for i in range(16):
        x = -124.0 + i * 16.4 + rng.uniform(-3.0, 3.0)
        if abs(x) > 26.0:
            cedar(b, x, hz + 9.0 + rng.uniform(-2.0, 3.0), 3.0, rng.uniform(0.7, 1.3), dark=i % 2 == 1)


FAR, FARTHER, FARTHEST = "#2c5272", "#3b6a8a", "#4f82a0"


def _vista(b: ArenaArea, rng: random.Random) -> None:
    """Beyond the edge: the mountain going on up behind, the valley full of
    cloud below, ranges behind ranges and one great peak."""
    hx, hz = HALF[0] + b.margin, HALF[1] + b.margin
    for x0, x1, z0, z1 in carve(rect(-640.0, 640.0, -520.0, 640.0), [rect(-hx, hx, -hz, hz)]):
        bx(b, x0, x1, -40.0, -36.0, z0, z1, "#5b98b0", collide=False)
    shoulders = [(-240.0, -hx, -hz, -40.0, 92.0), (-240.0, -hx, -40.0, 60.0, 58.0), (-230.0, -hx, 60.0, 130.0, 30.0),
                 (hx, 240.0, -hz, -40.0, 78.0), (hx, 240.0, -40.0, 60.0, 46.0), (hx, 230.0, 60.0, 130.0, 20.0),
                 (-260.0, 260.0, -230.0, -hz, 104.0), (-300.0, 300.0, -320.0, -230.0, 140.0),
                 (-hx, hx, hz, 196.0, -3.0), (-190.0, 190.0, 196.0, 244.0, -13.0), (-240.0, 240.0, 244.0, 300.0, -23.0)]
    for i, (x0, x1, z0, z1, top) in enumerate(shoulders):
        bx(b, x0, x1, -36.0 + i * 0.013, top, z0, z1, ("#28564e", "#2c5c5a", "#2f6468")[i % 3], collide=False)
        for _ in range(max(6, int((x1 - x0) * (z1 - z0) / 1350.0))):
            x, z = rng.uniform(x0 + 4.0, x1 - 4.0), rng.uniform(z0 + 4.0, z1 - 4.0)
            s = rng.uniform(2.0, 3.4)
            red = rng.random() < 0.28
            b.cone([x, top + 7.0 * s, z], [8.0 * s, 15.0 * s, 8.0 * s], rng.choice(["#a84a34", "#b8683a"]) if red else
                   rng.choice(["#1f4c48", "#255650", "#2a5e58"]), collide=False)
    # ranges in the mist, the near ones darkest
    for r, n, colour, h0, h1 in ((380.0, 13, FAR, 70.0, 130.0), (470.0, 15, FARTHER, 100.0, 170.0), (560.0, 17, FARTHEST, 120.0, 200.0)):
        for i in range(n):
            a = i * math.tau / n + rng.uniform(-0.1, 0.1)
            south = math.cos(a) > 0.45
            h = rng.uniform(h0, h1) * (0.5 if south else 1.0)
            w = h * rng.uniform(1.7, 2.3)
            b.cone([math.sin(a) * r, -38.0 + h / 2.0, math.cos(a) * r], [w, h, w], colour, collide=False)
    # the great peak, snow on its shoulders, west of the moon
    b.cone([-150.0, 72.0, 560.0], [430.0, 220.0, 430.0], "#4a7496", collide=False)
    b.cone([-150.0, 149.0, 560.0], [134.0, 68.0, 134.0], "#f4f6fa", collide=False)
    for k in range(7):                                   # where the rock shows through at the snow line
        a = math.pi * (0.56 + k * 0.148)
        s = 26.0 + (k * 7 % 5) * 5.0
        b.cone([-150.0 + math.sin(a) * 58.0, 108.0 + s * 0.5, 560.0 + math.cos(a) * 58.0], [s, s * 1.5, s], "#4a7496", collide=False)
    # cloud lying in the valley
    for i in range(34):
        x, z = rng.uniform(-420.0, 420.0), rng.uniform(210.0, 520.0)
        w = rng.uniform(70.0, 150.0)
        b.sphere([x, -28.0 + rng.uniform(-3.0, 5.0), z], [w, w * 0.2, w * 0.6], rng.choice(["#a8ccd8", "#94bece", "#bcd8e0"]), collide=False)
    # a village down there, still awake
    for i in range(26):
        x, z = 60.0 + rng.uniform(-70.0, 70.0), 262.0 + rng.uniform(-26.0, 26.0)
        s = rng.uniform(5.0, 9.0)
        bx(b, x - s, x + s, -23.0, -23.0 + s, z - s * 0.8, z + s * 0.8, "#3a3444", collide=False)
        bx(b, x - s * 0.5, x + s * 0.5, -23.0 + s * 0.3, -23.0 + s * 0.7, z - s * 0.8 - 0.2, z - s * 0.8, "#ffcf7a", material="neon", collide=False)
        b.box([x, -23.0 + s + 0.8, z], [s * 2.5, 1.8, s * 2.1], "#2a3052", collide=False)


# ================================================================ the houses
DOMA = rect(-13.0, 13.0, 33.5, 40.8)               # the stone floor inside the front door
MI = rect(MAIN[0] + T, MAIN[1] - T, MAIN[2] + T, MAIN[3] - T)
WI = rect(WEST[0] + T, WEST[1], WEST[2] + T, WEST[3] - T)
EI = rect(EAST[0], EAST[1] - T, EAST[2] + T, EAST[3] - T)
LOFT = rect(46.0, 90.8, 1.2, 13.0)
LOFT_STAIR = rect(82.0, 90.4, 13.0, 31.0)
EYES = [(-31.0, 32.8), (31.0, 32.8)]               # the inn's round windows (x, y): they are eyes
EYE_R = 4.6
LOW = C1 + 0.5                                     # where one storey's wall ends and the next begins
HIGH = C2 + 0.5
GDOOR, UDOOR, TDOOR = 10.6, 23.4, 36.4             # door heads: ground, second, third floor


def _main_shell(b: ArenaArea) -> None:
    x0, x1, z0, z1 = MAIN
    zs, zn, top = z1 - T / 2.0, z0 + T / 2.0, C3
    side = [-44.3, -24.6, -22.4, 22.4, 24.6, 44.3]
    # the front, storey by storey
    house_wall(b, "x", zs, MI[0], MI[1], -0.6, LOW, 1, doors=[(-7.0, 7.0, -1.0, GDOOR)],
               paper=[(-41.5, -27.5, 4.4, 10.4), (-19.6, -10.4, 4.4, 10.4), (10.4, 19.6, 4.4, 10.4), (27.5, 41.5, 4.4, 10.4)],
               posts=side + [-8.6, 8.6], beams=[13.05])
    house_wall(b, "x", zs, MI[0], MI[1], LOW, HIGH, 1,
               paper=[(-42.0, -27.0, 16.4, 23.6), (-20.4, -9.0, 16.4, 23.6), (-6.0, 6.0, 17.4, 23.6), (9.0, 20.4, 16.4, 23.6),
                      (27.0, 42.0, 16.4, 23.6)], posts=side + [-7.5, 7.5], beams=[HIGH - 0.45])
    eyes = [(x - 5.0, x + 5.0, y - EYE_R, y + EYE_R) for x, y in EYES]
    house_wall(b, "x", zs, MI[0], MI[1], HIGH, top, 1, doors=[(-10.0, 10.0, 0.0, TDOOR)], opens=eyes,
               paper=[(-20.6, -14.8, 30.4, 35.8), (14.8, 20.6, 30.4, 35.8)], posts=side + [-12.4, 12.4], beams=[top - 0.45])
    for x, y in EYES:
        _eye_window(b, x, y, zs)
    # the back: the hill to the garden's height, then the garden doors and the covered bridge's
    house_wall(b, "x", zn, MI[0], MI[1], -0.6, LOW, -1, doors=[(-5.0, 5.0, T1, 99.0)])
    house_wall(b, "x", zn, MI[0], MI[1], LOW, HIGH, -1, doors=[(-5.0, 5.0, 0.0, UDOOR)],
               paper=[(-42.0, -27.0, 16.4, 23.6), (-20.4, -9.0, 16.4, 23.6), (9.0, 20.4, 16.4, 23.6), (27.0, 42.0, 16.4, 23.6)],
               posts=side + [-7.2, 7.2], beams=[HIGH - 0.45])
    house_wall(b, "x", zn, MI[0], MI[1], HIGH, top, -1, doors=[(10.0, 18.0, 0.0, TDOOR)],
               paper=[(-42.0, -27.0, 30.0, 36.0), (-20.4, -4.0, 30.0, 36.0), (27.0, 42.0, 30.0, 36.0)],
               posts=side + [-1.0, 8.2, 19.8], beams=[top - 0.45])
    # the ends, which the wings lean on
    xw, xe = x0 + T / 2.0, x1 - T / 2.0
    house_wall(b, "z", xw, z0, z1, -0.6, LOW, -1, doors=[(14.0, 22.0, -1.0, GDOOR)])
    house_wall(b, "z", xw, z0, z1, LOW, HIGH, -1, doors=[(12.0, 20.0, 0.0, UDOOR), (27.5, 35.0, 0.0, UDOOR)])
    house_wall(b, "z", xw, z0, z1, HIGH, top, -1, paper=[(3.0, 11.0, 32.0, 36.4), (30.5, 38.5, 32.0, 36.4)],
               posts=[0.7, 14.0, 27.0, 41.3], beams=[top - 0.45])
    house_wall(b, "z", xe, z0, z1, -0.6, LOW, 1, doors=[(3.0, 11.0, -1.0, GDOOR)])
    house_wall(b, "z", xe, z0, z1, LOW, HIGH, 1, doors=[(26.0, 34.0, 0.0, UDOOR)])
    house_wall(b, "z", xe, z0, z1, HIGH, top, 1, doors=[(3.0, 11.0, 0.0, TDOOR)], posts=[0.7, 41.3], beams=[top - 0.45])
    for r, y in (((-7.0, 7.0, 40.8, 42.0), GF), ((-5.0, 5.0, 0.0, 1.2), F2), ((10.0, 18.0, 0.0, 1.2), F3), ((-10.0, 10.0, 40.8, 42.0), F3),
                 ((-46.0, -44.8, 14.0, 22.0), F1), ((-46.0, -44.8, 12.0, 20.0), F2), ((-46.0, -44.8, 27.5, 35.0), F2),
                 ((44.8, 46.0, 3.0, 11.0), F1), ((44.8, 46.0, 26.0, 34.0), F2), ((44.8, 46.0, 3.0, 11.0), F3)):
        doorstep(b, r[0], r[1], r[2], r[3], y)
    # the floors and the roof
    plate(b, carve(MI, [DOWN, DOMA]), F1, F1 + 0.6, CEDAR_DARK)
    slab(b, DOMA, GF, GF + 0.6, STONE)
    plate(b, carve(MI, [GRAND]), F2, F2 - C1, "#b98a56")
    plate(b, carve(MI, UPPER), F3, F3 - C2, "#b98a56")
    tile_roof(b, rect(x0 - 5.0, x1 + 5.0, z0 - 5.0, z1 + 5.0), top, 6, 1.6, (5.2, 4.0), "WENS", ridge="x", fish=True)
    # the skirts of tile over the lower storeys, and the balcony of the moon room
    for a, c in ((x0, -15.4), (15.4, x1)):
        tile_roof(b, rect(a, c, z1, z1 + 5.4), 12.4, 2, 0.8, (0.0, 2.6), "S")
        tile_roof(b, rect(a if a < 0 else 14.4, c if a > 0 else -14.4, z1, z1 + 4.6), 25.3, 2, 0.75, (0.0, 2.2), "S")
    slab(b, rect(-14.0, 14.0, z1, z1 + 7.0), F3, 1.0, CEDAR)
    boards(b, rect(-13.4, 13.4, z1, z1 + 6.4), F3, CEDAR_RED)
    balustrade(b, "x", z1 + 6.6, -14.0, 14.0, F3)
    for x in (-13.65, 13.65):
        balustrade(b, "z", x, z1, z1 + 6.25, F3)
    for x in (-11.0, -4.0, 4.0, 11.0):                   # its brackets
        bx(b, x - 0.5, x + 0.5, F3 - 2.2, F3 - 1.0, z1, z1 + 4.6, CEDAR_DARK)
        bx(b, x - 0.45, x + 0.45, F3 - 3.6, F3 - 2.2, z1, z1 + 2.4, CEDAR_DARK)
    # the dormer over it: a stepped gable with the house's crest
    for i in range(5):
        w = 10.4 - i * 1.9
        bx(b, -w, w, 40.6 + i * 1.3, 41.9 + i * 1.3, 33.0 + i * 0.4, 48.4, ROOF, studs=True)
        bx(b, -w - 0.3, -w + 0.9, 41.5 + i * 1.3, 42.2 + i * 1.3, 33.0 + i * 0.4, 48.7, ROOF_LIGHT)
        bx(b, w - 0.9, w + 0.3, 41.5 + i * 1.3, 42.2 + i * 1.3, 33.0 + i * 0.4, 48.7, ROOF_LIGHT)
    bx(b, -2.2, 2.2, 46.9, 48.2, 34.0, 49.0, ROOF_LIGHT)
    for i, (w, y) in enumerate(((8.6, 40.9), (6.8, 42.2), (4.9, 43.5))):
        bx(b, -w, w, y, y + 1.3, 48.4, 48.62, PLASTER)
    flat(b, 0.0, 43.0, 48.6, 4.6, 4.2, GOLD, "yk_crest", "z+", 0.3)


def _eye_window(b: ArenaArea, cx: float, cy: float, at: float) -> None:
    """A round window in a square opening: the corners filled in row by row,
    a ring round it, a lit pane with nothing behind it to fall through."""
    rows = 10
    h = 2.0 * EYE_R / rows
    for i in range(rows):
        y = cy - EYE_R + (i + 0.5) * h
        w = math.sqrt(max(0.0, EYE_R ** 2 - (y - cy) ** 2))
        for lo, hi in ((cx - 5.0, cx - w), (cx + w, cx + 5.0)):
            if hi - lo > 0.05:
                bx(b, lo, hi, y - h / 2.0, y + h / 2.0, at - 0.55, at + 0.55, PLASTER)
    b.cyl([cx, cy, at], [EYE_R * 2.0, 0.24, EYE_R * 2.0], PAPER, r=[math.pi / 2.0, 0.0, 0.0], material="neon", collide=False,
          decal="yk_moonwin")["dw"] = 1
    for z in (at - 0.62, at + 0.62):
        b.add("torus", [cx, cy, z], [EYE_R * 2.0 + 1.5, 1.1, EYE_R * 2.0 + 1.5], CEDAR_DARK, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    bx(b, cx - 5.0, cx + 5.0, cy - EYE_R, cy + EYE_R, at - 0.2, at + 0.2, PAPER, alpha=0.0)


def _porch(b: ArenaArea) -> None:
    """The porch: four lacquered posts under a gable that swells like a wave."""
    slab(b, rect(-12.6, 12.6, 42.0, 53.0), GF, 1.2, STONE_LIGHT)
    tiled(b, rect(-12.2, 12.2, 42.0, 52.6), GF, "#aeb4be", "tiles", 6.0)
    for x in (-10.8, 10.8):
        for z in (43.4, 51.4):
            b.box([x, GF + 0.5, z], [2.0, 1.0, 2.0], STONE_DARK)
            b.box([x, 6.6, z], [1.3, 11.0, 1.3], VERMILION)
            b.box([x, 11.6, z], [2.2, 0.8, 2.2], GOLD, material="metal")
        bx(b, x - 0.6, x + 0.6, 11.0, 12.0, 44.0, 50.8, VERMILION)
    bx(b, -13.4, 13.4, 11.2, 12.2, 50.9, 51.9, VERMILION)
    n = 18
    for i in range(n):
        a, c = -15.3 + 30.6 * i / n, -15.3 + 30.6 * (i + 1) / n
        x = (a + c) / 2.0
        top = 12.9 + (3.3 * math.cos(math.pi * x / 23.0) ** 2 if abs(x) < 11.5 else (abs(x) - 11.5) * 0.24)
        bx(b, a, c, top - 0.9, top, 42.0, 54.6, ROOF, studs=True)
        bx(b, a, c, top - 1.25, top + 0.25, 54.6, 55.2, ROOF_LIGHT)
        if abs(x) < 9.6:
            bx(b, a, c, 12.2, top - 0.9, 53.9, 54.3, CEDAR_DARK)
        bx(b, a, c, top, top + 0.24, 47.0, 47.6, ROOF_LIGHT, collide=False)
    bx(b, -1.2, 1.2, 16.2, 17.2, 47.0, 55.6, ROOF_LIGHT)
    wall_sign(b, 0.0, 13.35, 54.7, 13.4, 1.9, sign_decal("THE HUNDRED-YEAR INN", "#3a1a12", "#ffd66a", 7.0), "z+", "#3a1a12")


def _partitions(b: ArenaArea) -> None:
    """The inside walls of the main house, and the paint on them."""
    lo, hi = MI[2], MI[3]
    ochre, smoke, sage = "#ecca8c", "#b98a5e", "#a9c096"
    for sgn in (-1, 1):
        x = sgn * 22.0
        house_wall(b, "z", x, lo, hi, F1, C1, sgn, ochre, P, doors=[(2.0, 8.0, 0.0, GDOOR), (26.0, 33.0, 0.0, GDOOR)],
                   posts=[lo + 0.5, 10.0, 24.0, 35.0, hi - 0.5], beams=[C1 - 0.5])
        house_wall(b, "z", x, lo, hi, F2, C2, sgn, PLASTER, P, doors=[(5.0, 13.0, 0.0, UDOOR), (34.8, 40.0, 0.0, UDOOR)],
                   posts=[lo + 0.5, 15.0, 33.0], beams=[C2 - 0.5])
        house_wall(b, "z", x, lo, hi, F3, C3, sgn, PLASTER, P, doors=[(3.0, 11.0, 0.0, TDOOR), (34.8, 40.0, 0.0, TDOOR)],
                   posts=[lo + 0.5, 13.4, 15.0, 33.0], beams=[C3 - 0.5])
        # between the guest rooms: sliding screens, some of them left open
        a, c = sorted((sgn * 22.3, sgn * MI[1]))
        for z, d in ((14.0, (35.0, 42.0)), (27.0, (25.0, 32.0))):
            door = tuple(sorted((sgn * d[0], sgn * d[1])))
            house_wall(b, "x", z, a, c, F3, C3, 1, "#f0dcb0", P, doors=[(door[0], door[1], 0.0, TDOOR - 0.6)], beams=[C3 - 0.5])
        # the moon room's side walls stand along the stairwells
        house_wall(b, "z", sgn * 14.0, 18.0, 34.0, F3, C3, -sgn, PLASTER, P, opens=[(20.0, 32.0, 31.0, 36.0)], posts=[18.5, 33.5],
                   beams=[C3 - 0.5, 30.6])
        for k in range(7):
            across(b, "z", sgn * 14.0, 20.9 + k * 1.7, 21.3 + k * 1.7, 31.0, 36.0, 0.3, CEDAR_DARK)
    house_wall(b, "x", 18.0, -13.7, 13.7, F3, C3, -1, PLASTER, P, doors=[(-4.0, 4.0, 0.0, TDOOR)], posts=[-13.2, -8.0, 8.0, 13.2], beams=[C3 - 0.5])
    # paint: the hearth room smoke-brown, the lost luggage sage, the ends to match
    dh = lambda *ds: [(a - 0.7, c + 0.7, F1 - 1.0, GDOOR + 0.7) for a, c in ds]  # noqa: E731
    for sgn, colour in ((-1, smoke), (1, sage)):
        paint(b, "z", sgn * 22.3, sgn, lo, hi, F1, C1 - 0.9, colour, dh((2.0, 8.0), (26.0, 33.0)))
        paint(b, "z", sgn * MI[1], -sgn, lo, hi, F1, C1, colour, dh((14.0, 22.0)) if sgn < 0 else dh((3.0, 11.0)))
        a, c = sorted((sgn * 22.35, sgn * (MI[1] - 0.05)))
        paint(b, "x", lo, 1, a, c, F1, C1, colour)
    paint(b, "x", lo, 1, -21.7, 21.7, F1, C1, ochre)


def _stairs(b: ArenaArea) -> None:
    """The stairs of the main house.  The great one is a chest of drawers,
    the way they used to build them: every step has something in it."""
    x0, x1, z0, z1 = GRAND
    flight(b, "z", z1, z0, x0, x1, F1, F2, CEDAR_RED, fill=F1 - 0.3, rise=1.07)
    bx(b, x0 + 2.2, x1 - 2.2, F1, F1 + 0.05, z1, z1 + 4.0, VERMILION, collide=False)
    for x, out in ((x0, -1), (x1, 1)):
        for k in range(8):
            za, zb = z1 - 2.5 * k - 2.5, z1 - 2.5 * k - 0.15
            rise = (F2 - F1) * (2.5 * k + 0.6) / (z1 - z0)
            n = max(1, int(rise // 2.6))
            for j in range(n):
                ya, yb = F1 + 0.1 + j * rise / n, F1 + (j + 1) * rise / n - 0.1
                if yb - ya > 0.6:
                    turn = math.pi / 2.0 if out > 0 else -math.pi / 2.0
                    b.box([x + out * 0.08, (ya + yb) / 2.0, (za + zb) / 2.0], [zb - za, yb - ya, 0.16], CEDAR,
                          r=[0.0, turn, 0.0], decal="yk_drawers")
        balustrade(b, "z", x + out * 0.4, z0, z1, F2, every=5.0)
        post = b.box([x + out * 0.2, F1 + 2.4, z1 + 0.9], [1.3, 4.8, 1.3], VERMILION)
        b.box([post["p"][0] - b.ox, F1 + 5.1, z1 + 0.9], [0.9, 0.6, 0.9], GOLD, material="metal")
    balustrade(b, "x", z1 + 0.4, x0 - 0.8, x1 + 0.8, F2, every=5.0)
    for r in UPPER:
        flight(b, "z", r[3], r[2], r[0], r[1], F2, F3, CEDAR_RED, fill=F2 - 0.3, rise=1.09)
        balustrade(b, "x", r[3] + 0.4, r[0], r[1], F3, every=4.0)
    # the way down to the boiler room, railed on three sides
    dx0, dx1, dz0, dz1 = DOWN
    balustrade(b, "z", dx0 - 0.35, dz0 - 0.7, dz1, F1, CEDAR, cap="")
    balustrade(b, "z", dx1 + 0.35, dz0 - 0.7, dz1, F1, CEDAR, cap="")
    balustrade(b, "x", dz0 - 0.35, dx0, dx1, F1, CEDAR, cap="")


def _west_shell(b: ArenaArea) -> None:
    x0, x1, z0, z1 = WEST
    xw, zs, zn, top = x0 + T / 2.0, z1 - T / 2.0, z0 + T / 2.0, 26.6
    house_wall(b, "z", xw, z0, z1, -0.6, LOW, -1, doors=[(4.0, 12.0, -1.0, GDOOR)], paper=[(18.0, 32.0, 4.4, 10.4)],
               posts=[0.7, 14.6, 35.0], beams=[13.05])
    house_wall(b, "z", xw, z0, z1, LOW, top, -1, posts=[0.7, 10.0, 19.0, 28.0, 37.3], beams=[top - 0.45])
    house_wall(b, "x", zs, WI[0], x1, -0.6, LOW, 1, doors=[(-84.0, -74.0, -1.0, GDOOR), (-56.0, -48.0, -1.0, GDOOR)],
               paper=[(-100.0, -88.0, 4.4, 10.4), (-71.5, -61.0, 4.4, 10.4)], posts=[-102.2, -86.2, -58.4], beams=[13.05])
    house_wall(b, "x", zs, WI[0], x1, LOW, top, 1, doors=[(-98.0, -90.0, 0.0, UDOOR), (-60.0, -52.0, 0.0, UDOOR)],
               paper=[(-86.0, -76.0, 16.4, 23.6), (-73.6, -63.6, 16.4, 23.6)], posts=[-102.2, -88.0, -74.8, -62.0, -47.0], beams=[top - 0.45])
    house_wall(b, "x", zn, WI[0], x1, -0.6, LOW, -1, doors=[(-80.0, -72.0, T1, 99.0)])
    house_wall(b, "x", zn, WI[0], x1, LOW, top, -1, doors=[(-80.0, -72.0, 0.0, UDOOR)],
               paper=[(-100.0, -84.0, 16.4, 23.6), (-68.0, -50.0, 16.4, 23.6)], posts=[-102.2, -82.0, -70.0, -47.0], beams=[top - 0.45])
    for r, y in (((-104.0, -102.8, 4.0, 12.0), F1), ((-84.0, -74.0, 36.8, 38.0), F1), ((-56.0, -48.0, 36.8, 38.0), F1),
                 ((-98.0, -90.0, 36.8, 38.0), F2), ((-60.0, -52.0, 36.8, 38.0), F2), ((-80.0, -72.0, 0.0, 1.2), F2)):
        doorstep(b, r[0], r[1], r[2], r[3], y)
    plate(b, carve(WI, [CAVE_STAIR, BIG_BATH]), F1, F1 + 0.6, "#5a8a92")
    slab(b, BIG_BATH, -0.4, 0.2, "#2f7f8c")
    slab(b, WI, F2, F2 - C1, "#b98a56")
    tile_roof(b, rect(x0 - 5.0, x1, z0 - 4.5, z1 + 4.5), top, 4, 1.25, (5.2, 5.4), "WNS", ridge="x")
    # the veranda below, the balcony above
    slab(b, rect(x0, x1, z1, z1 + 6.0), F1, F1 + 0.6, CEDAR)
    boards(b, rect(x0, x1, z1, z1 + 6.0), F1, CEDAR_RED)
    slab(b, rect(x0, x1, z1, z1 + 6.0), F2, 0.9, CEDAR)
    boards(b, rect(x0, x1 - 0.1, z1, z1 + 5.6), F2, CEDAR_RED)
    balustrade(b, "x", z1 + 5.6, x0, x1 - 0.2, F2)
    balustrade(b, "z", x0 + 0.35, z1, z1 + 5.25, F2)
    for x in (-103.2, -87.4, -72.0, -59.0, -46.8):
        b.box([x, 7.15, z1 + 5.4], [0.9, 11.9, 0.9], CEDAR_DARK)


def _east_shell(b: ArenaArea) -> None:
    x0, x1, z0, z1 = EAST
    xe, zs, zn, top = x1 - T / 2.0, z1 - T / 2.0, z0 + T / 2.0, 35.4
    house_wall(b, "x", zs, x0 + T, EI[1], -0.6, LOW, 1, doors=[(62.0, 72.0, -1.0, GDOOR)],
               paper=[(49.5, 59.0, 4.4, 10.4), (75.0, 88.0, 4.4, 10.4)], posts=[48.0, 60.4, 73.4, 90.0], beams=[13.05])
    house_wall(b, "x", zs, x0 + T, EI[1], LOW, top, 1, paper=[(50.0, 66.0, 17.0, 24.0), (50.0, 66.0, 25.2, 32.2), (72.0, 88.0, 17.0, 24.0),
                                                              (72.0, 88.0, 25.2, 32.2)], posts=[48.0, 68.0, 70.0, 90.0], beams=[top - 0.45])
    house_wall(b, "z", xe, z0, z1, -0.6, LOW, 1, doors=[(28.0, 36.0, -1.0, GDOOR)], paper=[(8.0, 22.0, 4.4, 10.4)],
               posts=[0.7, 25.0, 39.0, 45.3], beams=[13.05])
    house_wall(b, "z", xe, z0, z1, LOW, top, 1, paper=[(33.0, 43.0, 17.0, 24.0), (33.0, 43.0, 25.2, 32.2), (15.0, 29.0, 29.0, 33.0)],
               posts=[0.7, 13.0, 31.0, 45.3], beams=[top - 0.45])
    house_wall(b, "x", zn, x0, EI[1], -0.6, LOW, -1, doors=[(52.0, 60.0, T1, 99.0)])
    house_wall(b, "x", zn, x0, EI[1], LOW, top, -1, doors=[(52.0, 60.0, 0.0, UDOOR)], paper=[(64.0, 80.0, 16.4, 22.4), (64.0, 84.0, 29.2, 33.6)],
               posts=[47.0, 62.0, 88.0], beams=[top - 0.45])
    house_wall(b, "z", x0 + T / 2.0, MAIN[3], z1, -0.6, top, -1)
    for r, y in (((62.0, 72.0, 44.8, 46.0), F1), ((90.8, 92.0, 28.0, 36.0), F1), ((52.0, 60.0, 0.0, 1.2), F2)):
        doorstep(b, r[0], r[1], r[2], r[3], y)
    slab(b, EI, F1, F1 + 0.6, "#8a8478")
    slab(b, EI, F2, F2 - C1, "#b98a56")
    slab(b, LOFT, F3, 1.0, CEDAR)
    boards(b, rect(46.0, 90.8, 1.2, 13.0), F3, CEDAR_RED)
    balustrade(b, "x", 12.6, 46.0, LOFT_STAIR[0], F3)
    flight(b, "z", LOFT_STAIR[3], LOFT_STAIR[2], LOFT_STAIR[0], LOFT_STAIR[1], F2, F3, CEDAR_RED, fill=F2 - 0.3, rise=1.09)
    for x in (54.0, 66.0, 78.0):
        b.box([x, (F2 + F3 - 1.0) / 2.0, 12.2], [1.1, F3 - 1.0 - F2, 1.1], CEDAR_DARK)
    tile_roof(b, rect(x0, x1 + 5.0, z0 - 4.5, z1 + 4.5), top, 3, 1.2, (6.0, 6.6), "ENS", ridge="x")
    tile_roof(b, rect(x0, x1, z1, z1 + 4.6), 12.4, 2, 0.8, (0.0, 2.2), "S")
    slab(b, rect(60.0, 74.0, z1, z1 + 3.0), GF, 1.2, STONE)


# ================================================================ furniture
LOW_TOP = 1.3                                      # the top of a low table
DESK_TOP = 3.4


def low_table(w: float = 4.4, d: float = 2.3, c: str = LACQUER_RED) -> List[cat.Part]:
    parts = [B(0.0, LOW_TOP - 0.26, 0.0, w, 0.26, d, c)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            parts.append(B(sx * (w / 2.0 - 0.35), 0.0, sz * (d / 2.0 - 0.35), 0.3, LOW_TOP - 0.26, 0.3, LACQUER))
    return parts


def counter(w: float, d: float = 2.8, front: str = CEDAR_RED, top: str = HINOKI, h: float = DESK_TOP) -> List[cat.Part]:
    """A shop's counter: a panelled front, a pale top a thing can sit on."""
    parts = [B(0.0, 0.0, 0.0, w, h - 0.3, d - 0.4, front), B(0.0, h - 0.3, 0.0, w + 0.3, 0.3, d, top),
             B(0.0, 0.0, 0.0, w + 0.1, 0.4, d - 0.2, CEDAR_DARK)]
    n = max(1, int(w // 3.0))
    for k in range(n):
        parts.append(B(-w / 2.0 + (k + 0.5) * w / n, 0.7, d / 2.0 - 0.2, w / n - 0.5, h - 1.4, 0.1, CEDAR))
    return parts


def alcove(decal: str, w: float = 7.0) -> List[cat.Part]:
    """The alcove of a good room: a raised shelf, a crooked post, a scroll."""
    return [B(0.0, 0.0, 1.2, w, 0.7, 2.4, CEDAR_DARK), B(0.0, 0.7, 0.1, w, 8.6, 0.2, "#d8c890"),
            B(-w / 2.0 + 0.35, 0.7, 2.1, 0.7, 8.6, 0.7, CEDAR), B(0.0, 8.4, 2.1, w, 0.9, 0.5, CEDAR_DARK),
            B(-0.9, 1.7, 0.26, 2.4, 6.0, 0.12, PLASTER, dec=decal),
            B(w / 2.0 - 1.3, 4.6, 0.9, 2.4, 0.2, 1.4, CEDAR), B(w / 2.0 - 2.1, 3.0, 0.8, 1.6, 0.2, 1.2, CEDAR)]


def bed_on_floor(quilt: str, decal: str = "yk_asanoha") -> List[cat.Part]:
    """Bedding laid out for the night, the pillow at the back (-z)."""
    return [R(0.0, 0.0, 0.0, 3.8, 0.5, 7.4, "#fbf6ea"), R(0.0, 0.46, 0.9, 4.0, 0.44, 5.4, quilt, dec=decal, wrap=True),
            R(0.0, 0.46, -2.9, 2.0, 0.5, 1.0, "#f4e8d0")]


def stand(h: float = 2.4, w: float = 2.2, c: str = LACQUER) -> List[cat.Part]:
    """A little table for one fine thing."""
    return [B(0.0, h - 0.24, 0.0, w, 0.24, w, c)] + \
        [B(sx * (w / 2.0 - 0.25), 0.0, sz * (w / 2.0 - 0.25), 0.26, h - 0.24, 0.26, c) for sx in (-1, 1) for sz in (-1, 1)]


def wood_shelf(w: float, levels: int, d: float = 2.4, gap: float = 3.0, c: str = CEDAR) -> List[cat.Part]:
    return fx.shelf_unit(w, levels, d=d, colour=c, gap=gap, metal=False)


def bench(w: float, cloth: str = "") -> List[cat.Part]:
    parts = [B(0.0, 1.2, 0.0, w, 0.3, 2.8, CEDAR), B(-w / 2.0 + 0.7, 0.0, 0.0, 0.5, 1.2, 2.4, CEDAR_DARK),
             B(w / 2.0 - 0.7, 0.0, 0.0, 0.5, 1.2, 2.4, CEDAR_DARK)]
    if cloth:
        parts += [B(0.0, 1.5, 0.0, w + 0.2, 0.08, 3.0, cloth), B(0.0, 0.7, 1.46, w + 0.2, 0.84, 0.06, cloth)]
    return parts


# the things that hop when their hour comes: about one in five of those that
# stand on a floor and are light on their feet (the twist picks them up; see
# catalogue.place)
LIGHT = {"umbrella", "umbrella_blue", "chochin", "andon", "kite", "scrolls", "crane", "kettle", "rice_pot", "sake_barrel", "bento_tower",
         "ladle_rack", "mortar", "tubs", "geta_rack", "sandals", "cushions", "shamisen", "taiko", "daruma", "kokeshi", "lucky_cat", "bonsai",
         "hibachi", "tea_chest", "step_chest", "mirror_stand", "fan_stand", "mask_stand", "go_board", "stone_lantern", "broom", "chime_stand",
         "carp_streamer", "tanuki", "fox_statue", "folding_screen", "futon_pile", "rice_bale"}
_stood = [0]


def set_out(b, y: float, things: Sequence[Tuple]) -> None:
    """Stand a list of (kind, x, z, quarter[, how far over ``y``]) about a place."""
    for thing in things:
        name, x, z = thing[0], thing[1], thing[2]
        q = thing[3] if len(thing) > 3 else 0
        lift = thing[4] if len(thing) > 4 else 0.0
        live = False
        if lift == 0.0 and name in LIGHT:
            _stood[0] += 1
            live = _stood[0] % 5 == 0
        place(b, name, x, z, y + lift, q, live=live)


def lettering(b, x: float, y: float, z: float, w: float, h: float, text: str, facing: str, back: str = "#3a1a12",
              ink: str = "#ffd66a") -> None:
    flat(b, x, y, z, w, h, back, sign_decal(text, back, ink, w / h), facing, 0.3)


# ================================================================ the main house, room by room
def _lobby(b: ArenaArea) -> None:
    y = F1
    boards(b, rect(-21.7, 21.7, 28.6, 33.4), y)
    for r in carve(rect(-21.7, 21.7, 1.3, 40.7), [rect(-6.4, 6.4, 7.6, 28.6), DOMA, rect(-21.7, 21.7, 28.6, 33.4)]):
        boards(b, r, y)
    tiled(b, rect(DOMA[0] + 0.1, DOMA[1] - 0.1, DOMA[2] + 0.1, DOMA[3]), GF, "#a8aeb8", "tiles", 6.5)
    for x in (-9.6, 9.6):
        b.cyl([x, (F1 + C1) / 2.0, 31.0], [2.0, C1 - F1, 2.0], CEDAR_RED)
        b.cyl([x, F1 + 0.5, 31.0], [2.4, 1.0, 2.4], GOLD, material="metal")
        b.cyl([x, C1 - 0.7, 31.0], [2.4, 0.8, 2.4], GOLD, material="metal")
    for z in (31.0, 37.2):
        bx(b, -21.7, 21.7, C1 - 0.8, C1, z - 0.5, z + 0.5, CEDAR_DARK)
    # the desk and the wall of keys (some rooms are let)
    stamp(b, counter(12.0), -15.4, 17.6, y, 1)
    for z in (12.7, 16.9, 21.1):
        flat(b, -21.65, y + 5.6, z, 4.0, 4.4, CEDAR_DARK, "yk_keys", "x+", 0.3)
    b.box([-15.3, y + DESK_TOP + 0.12, 16.4], [3.4, 0.24, 2.2], "#fbf6e4", r=[0.0, math.pi / 2.0, 0.0], decal="yk_guestbook")["dw"] = 1
    lettering(b, -21.6, y + 9.4, 16.9, 8.0, 1.5, "RECEPTION", "x+")
    set_out(b, y, [("lucky_cat", -15.3, 13.0, 1, DESK_TOP), ("andon", -12.6, 10.4, 0), ("andon", -12.6, 25.2, 0), ("tea_chest", -20.2, 25.0, 1),
                   ("geta_rack", -16.0, 40.0, 2), ("geta_rack", 16.0, 40.0, 2), ("sandals", -7.0, 38.6, 2, GF - F1), ("sandals", 9.6, 38.4, 2, GF - F1),
                   ("umbrella", 11.4, 36.4, 0, GF - F1), ("umbrella_blue", -11.2, 36.2, 0, GF - F1), ("step_chest", -16.6, 2.4, 0), ("mirror_stand", -11.6, 2.4, 0),
                   ("mask_stand", 11.4, 2.4, 0)])
    # somewhere to wait, under a parasol
    stamp(b, bench(8.0, "#d8302a"), 13.4, 19.0, y, 1)
    b.cyl([15.8, y + 5.2, 19.0], [0.4, 10.4, 0.4], CEDAR_DARK)
    part = b.cone([15.8, y + 9.9, 19.0], [9.4, 2.4, 9.4], VERMILION, collide=False, decal="yk_wagasa")
    part["dw"] = 1
    b.box([15.8, y + 0.3, 19.0], [2.0, 0.6, 2.0], STONE_DARK)
    stamp(b, wood_shelf(12.6, 3, 2.0, 2.9), 20.6, 17.2, y, 3)
    tops = [0.3, 3.2, 6.1]
    row = ["daruma", "daruma", "kokeshi", "daruma", "lucky_cat"]
    for level, top in enumerate(tops):
        for k in range(5):
            kind = row[(k + level * 2) % 5]
            if (k + level) % 4 != 3:
                place(b, kind, 20.4, 12.4 + k * 2.4, y + top, 3)
    set_out(b, y, [("hibachi", 11.0, 25.6, 0), ("cushions", 18.6, 26.0, 0), ("taiko", 18.4, 35.4, 3), ("bonsai", -8.4, 25.6, 1, 2.4), ("bonsai", 8.4, 25.6, 3, 2.4)])
    for x in (-8.4, 8.4):
        stamp(b, stand(), x, 25.6, y)
    for x, z in ((-14.0, 7.0), (14.0, 7.0), (-10.4, 20.0), (10.4, 14.0), (-15.0, 33.6), (15.0, 33.6), (0.0, 36.0)):
        hung_lamp(b, x, z, C1, 2.2)
    lettering(b, -21.62, y + 10.9, 29.5, 7.6, 1.1, "HEARTH - BATHS", "x+")
    lettering(b, 21.62, y + 10.9, 29.5, 7.6, 1.1, "LOST LUGGAGE", "x-")
    lettering(b, 0.0, y + 11.0, 40.6, 12.0, 1.2, "SHOES OFF. EVEN IF YOU ARE A SHOE.", "z-")


TALES = rect(-43.4, -26.4, 1.3, 5.2)               # the hundred candles' stand


def _hearth(b: ArenaArea) -> None:
    """The hearth room, where the guests tell a hundred ghost stories and put
    out a candle after each."""
    y = F1
    boards(b, rect(-44.7, -22.4, 1.3, 40.7), y, "#6a3e28")
    dais = rect(-41.6, -26.4, 12.4, 28.6)
    slab(b, dais, y + 0.9, 0.9, CEDAR)
    tatami(b, rect(dais[0] + 0.3, dais[1] - 0.3, dais[2] + 0.3, dais[3] - 0.3), y + 0.9)
    cx, cz, top = -34.0, 20.5, y + 0.9
    for x0, x1, z0, z1 in ((-3.0, 3.0, -3.0, -2.3), (-3.0, 3.0, 2.3, 3.0), (-3.0, -2.3, -2.3, 2.3), (2.3, 3.0, -2.3, 2.3)):
        bx(b, cx + x0, cx + x1, top, top + 0.55, cz + z0, cz + z1, LACQUER)
    bx(b, cx - 2.3, cx + 2.3, top, top + 0.3, cz - 2.3, cz + 2.3, "#b8b0a4")
    for dx, dz, c in ((-0.5, 0.2, "#ff6a2a"), (0.5, -0.3, "#ff8a3a"), (0.1, 0.6, "#ffb03a"), (-0.2, -0.6, "#ff5a1e")):
        b.box([cx + dx, top + 0.5, cz + dz], [0.8, 0.4, 0.5], c, material="neon")
    # the pot over it, on its hook (a wooden fish holds it at the right height)
    b.cyl([cx, (top + 7.0 + C1) / 2.0, cz], [0.3, C1 - top - 7.0, 0.3], BAMBOO, collide=False)
    b.box([cx + 0.7, top + 7.2, cz], [2.4, 0.7, 0.3], CEDAR_DARK, collide=False)
    b.cyl([cx, top + 5.6, cz], [0.16, 3.0, 0.16], IRON, collide=False, material="metal")
    b.cyl([cx, top + 3.3, cz], [2.8, 1.5, 2.8], IRON, material="metal")
    b.cyl([cx, top + 4.15, cz], [3.0, 0.3, 3.0], HINOKI)
    b.box([cx, top + 4.45, cz], [0.4, 0.3, 1.4], CEDAR)
    # the candle stand: three steps of black lacquer
    x0, x1, z0, z1 = TALES
    for i in range(3):
        bx(b, x0, x1, y, y + 1.0 + i * 1.2, z0 + (2 - i) * 1.3, z0 + (3 - i) * 1.3, LACQUER)
    lettering(b, -34.9, y + 9.2, 1.32, 14.0, 1.5, "A HUNDRED TALES - ONE CANDLE EACH", "z+")
    flat(b, -44.7, y + 5.6, 34.0, 5.0, 6.4, GOLD, "yk_scroll_hill", "x+", 0.2)
    set_out(b, y, [("andon", -25.0, 11.4, 0), ("andon", -42.8, 11.2, 0), ("folding_screen", -36.8, 31.6, 2), ("folding_screen", -31.0, 31.6, 2),
                   ("kettle", -29.0, 24.0, 1, 0.9), ("sake_set", -38.6, 24.2, 0, 0.9), ("cushions", -27.8, 14.0, 0, 0.9),
                   ("hibachi", -25.0, 38.4, 0), ("shamisen", -43.2, 39.4, 2), ("tea_chest", -40.0, 39.4, 2), ("rice_bale", -34.6, 39.2, 0),
                   ("lantern", -43.4, 25.6, 0), ("mask_stand", -43.6, 28.6, 1)])
    for x, z in ((-28.0, 8.6), (-40.0, 8.6), (-28.0, 35.6), (-40.0, 35.6)):
        hung_lamp(b, x, z, C1, 2.4, "#ffb45a")


PHONE = (38.6, 3.2)


def _luggage(b: ArenaArea) -> None:
    """Lost luggage: a hundred years of what guests leave behind, and the way
    down to the boiler room."""
    y = F1
    for r in carve(rect(22.4, 44.7, 1.3, 40.7), [rect(DOWN[0] - 0.8, DOWN[1] + 0.8, DOWN[2] - 0.8, DOWN[3] + 0.1)]):
        boards(b, r, y, "#8a6a4a")
    stamp(b, wood_shelf(12.0, 3, 2.4, 3.4), 23.7, 17.0, y, 1)
    for k, (kind, level) in enumerate((("suitcase", 0), ("teddy_bear", 0), ("hatbox", 0), ("typewriter", 0), ("diving_helmet", 1), ("radio", 1), ("birdcage", 1),
                                       ("top_hat", 1), ("suitcase", 2), ("ship_bottle", 2), ("music_box", 2), ("urn", 2))):
        place(b, kind, 23.9, 12.6 + (k % 4) * 2.9, y + 0.3 + level * 3.4, 1)
    stamp(b, counter(8.0, 2.6), 28.0, 34.4, y, 2)
    set_out(b, y, [("typewriter", 26.4, 34.4, 2, DESK_TOP), ("inkwell", 29.6, 34.6, 2, DESK_TOP), ("school_trunk", 29.6, 28.6, 1), ("suitcase", 29.8, 24.6, 1), ("umbrella_stand", 24.0, 39.6, 0), ("rocking_horse", 36.0, 38.8, 1), ("gramophone", 42.8, 39.0, 2),
                   ("grandfather_clock", 29.2, 2.2, 0), ("globe", 26.0, 2.6, 0), ("oars", 32.4, 2.0, 0), ("bowling_ball", 31.2, 12.6, 0), ("luggage_cart", 27.0, 8.4, 0)])
    # the telephone, and the old things that have taken it under their wing
    px, pz = PHONE
    stamp(b, stand(2.6, 2.2, LACQUER_RED), px, pz - 0.4, y)
    b.box([px, y + 2.75, pz - 0.4], [1.8, 0.3, 1.8], PLUM)
    b.box([px, y + 3.8, pz - 0.5], [1.0, 1.8, 0.18], "#101828", decal="yk_phone")
    lettering(b, px, y + 7.4, 1.32, 7.0, 1.6, "IT IS ONLY THREE. BE PATIENT.", "z+")
    set_out(b, y, [("kettle", px - 2.8, pz + 3.0, 2), ("daruma", px, pz + 4.0, 2), ("sandals", px + 2.8, pz + 3.0, 2)])
    lettering(b, 44.66, y + 9.6, 26.0, 9.0, 1.4, "BOILER ROOM - MIND THE CREW", "x-")
    for x, z in ((28.0, 14.0), (28.0, 30.0), (38.0, 9.6), (38.0, 38.4)):
        hung_lamp(b, x, z, C1, 2.4)


def _landing(b: ArenaArea) -> None:
    """The second floor's landing, with its doors onto the garden."""
    y = F2
    hole = rect(GRAND[0] - 0.9, GRAND[1] + 0.9, GRAND[2], GRAND[3] + 0.9)
    wells = [rect(r[0] - 0.1, r[1] + 0.4, r[2] - 0.1, r[3] + 0.1) for r in UPPER]
    for r in carve(rect(-21.7, 21.7, 1.3, 40.7), [hole] + wells):
        boards(b, r, y, "#9a5a34")
    bx(b, -2.4, 2.4, y, y + 0.05, 29.4, 40.6, VERMILION, collide=False)
    for x in (-18.6, -13.6, 13.6, 18.6):
        flat(b, x, y + 5.6, 1.32, 2.6, 6.4, CEDAR_DARK, "yk_scroll_carp" if abs(x) < 15.0 else "yk_scroll_ring", "z+", 0.2)
    set_out(b, y, [("mask_stand", -10.4, 2.4, 0), ("mask_stand", 10.4, 2.4, 0), ("mirror_stand", 20.0, 2.6, 3), ("bonsai", -8.4, 39.0, 2, 2.4), ("bonsai", 8.4, 39.0, 2, 2.4), ("fan_stand", -20.2, 2.6, 1), ("andon", -8.0, 30.4, 0), ("andon", 8.0, 30.4, 0),
                   ("folding_screen", -17.0, 39.6, 2), ("folding_screen", 17.0, 39.6, 2)])
    for x in (-8.4, 8.4):
        stamp(b, stand(), x, 39.0, y)
    stamp(b, low_table(5.0, 2.6), -12.4, 34.0, y)
    set_out(b, y, [("sake_set", -13.4, 34.0, 0, LOW_TOP), ("bento_tower", -11.2, 34.0, 0, LOW_TOP)])
    for x, z in ((-12.0, 5.0), (12.0, 5.0), (-10.0, 22.0), (10.0, 22.0), (-7.0, 36.0), (7.0, 36.0)):
        hung_lamp(b, x, z, C2, 2.4)
    lettering(b, -21.62, y + 10.6, 9.0, 7.4, 1.1, "MUSIC", "x+")
    lettering(b, 21.62, y + 10.6, 9.0, 7.4, 1.1, "GO PARLOUR", "x-")


def _music(b: ArenaArea) -> None:
    y = F2
    tatami(b, rect(-44.7, -22.4, 1.3, 40.7), y)
    slab(b, rect(-44.6, -33.0, 1.3, 9.6), y + 0.9, 0.9, CEDAR_RED)
    stamp(b, alcove("yk_scroll_carp"), -27.6, 1.3, y)
    for z, d in ((8.0, "yk_fusuma_crane"), (24.0, "yk_fusuma_moon"), (38.4, "yk_fusuma_maple")):
        flat(b, -44.72, y + 4.6, z, 4.4, 9.0, PLASTER, d, "x+", 0.16)
    for z, d in ((18.0, "yk_fusuma_maple"), (22.6, "yk_fusuma_pine"), (27.2, "yk_fusuma_crane"), (31.4, "yk_fusuma_moon")):
        flat(b, -22.38, y + 4.6, z, 4.4, 9.0, PLASTER, d, "x-", 0.16)
    set_out(b, y, [("taiko", -42.4, 5.0, 1, 0.9), ("taiko", -38.4, 3.6, 0, 0.9), ("taiko", -34.6, 5.4, 3, 0.9), ("koto", -38.0, 24.4, 0), ("koto", -29.6, 24.4, 0), ("koto", -34.0, 31.4, 0),
                   ("shamisen", -43.2, 22.4, 1), ("shamisen", -24.0, 15.4, 3), ("cushions", -41.4, 38.6, 0), ("andon", -43.4, 10.8, 0),
                   ("fan_stand", -36.0, 39.4, 2), ("folding_screen", -31.0, 39.2, 2), ("bonsai", -25.4, 2.6, 0, 0.7), ("kokeshi", -30.2, 2.8, 0, 0.7)])
    for x, z in ((-38.0, 14.0), (-28.0, 14.0), (-38.0, 34.0), (-28.0, 26.0)):
        hung_lamp(b, x, z, C2, 2.6)


GO_TABLES = [(29.0, 12.4), (38.6, 12.4), (29.0, 33.0)]      # where somebody is thinking about a move


def _go(b: ArenaArea) -> None:
    y = F2
    tatami(b, rect(22.4, 44.7, 1.3, 40.7), y)
    stamp(b, alcove("yk_scroll_ring", 8.0), 34.0, 1.3, y)
    for x, z in GO_TABLES:
        b.box([x, y + 0.9, z], [2.8, 0.7, 2.8], "#e0b058")
        b.box([x, y + 1.27, z], [2.6, 0.05, 2.6], "#e8bc68", decal="yk_go", collide=False)["dw"] = 1
        for sx in (-1, 1):
            for sz in (-1, 1):
                b.box([x + sx * 1.0, y + 0.28, z + sz * 1.0], [0.5, 0.56, 0.5], CEDAR)
    for z, d in ((17.6, "yk_fusuma_pine"), (22.2, "yk_fusuma_moon")):
        flat(b, 44.72, y + 4.6, z, 4.4, 9.0, PLASTER, d, "x-", 0.16)
    stamp(b, fx.bookcase(8.0, 8.0, 2.0, colour=CEDAR_DARK, seed=4), 43.6, 36.6, y, 3)
    set_out(b, y, [("go_board", 38.6, 22.6, 0), ("go_board", 30.0, 22.0, 0), ("hibachi", 34.0, 17.4, 0), ("scrolls", 42.8, 23.6, 0), ("bonsai", 32.2, 2.6, 0, 0.7), ("kettle", 36.6, 2.7, 0, 0.7), ("cushions", 24.0, 27.6, 0), ("andon", 43.4, 6.6, 0), ("folding_screen", 30.6, 39.6, 2), ("step_chest", 24.0, 31.4, 1), ("mirror_stand", 39.6, 39.6, 2), ("sake_set", 36.0, 29.0, 0, LOW_TOP), ("daruma", 38.2, 29.0, 0, LOW_TOP)])
    stamp(b, low_table(5.4, 2.6), 37.0, 29.0, y)
    for x, z in ((29.0, 17.0), (38.6, 17.0), (29.0, 28.0), (38.6, 34.0)):
        hung_lamp(b, x, z, C2, 2.6)


ROOMS3 = [("97", -1, 1.3, 13.6), ("98", -1, 14.4, 26.6), ("99", -1, 27.4, 40.7), ("101", 1, 1.3, 13.6), ("102", 1, 14.4, 26.6), ("103", 1, 27.4, 40.7)]


def _guest_rooms(b: ArenaArea) -> None:
    """Six rooms on the third floor, each somebody's for the night."""
    y = F3
    for name, sgn, z0, z1 in ROOMS3:
        x0, x1 = sorted((sgn * 22.4, sgn * 44.7))
        tatami(b, rect(x0, x1, z0, z1), y)
        for x in (sgn * 29.0, sgn * 38.6):
            hung_lamp(b, x, (z0 + z1) / 2.0, C3, 2.6)
    for z in (7.0, 37.4):
        for sgn, face, text in ((-1, "x+", "97" if z < 20.0 else "99"), (1, "x-", "101" if z < 20.0 else "103")):
            lettering(b, sgn * 21.62, y + 10.9, z, 2.4, 1.3, text, face)
    # 97, the travelling mask-seller's; 98, a room full of kites; 99, the doll room under the left eye
    flat(b, -44.72, y + 3.9, 7.0, 4.4, 7.6, PLASTER, "yk_fusuma_moon", "x+", 0.16)
    stamp(b, bed_on_floor(INDIGO), -36.0, 6.0, y, 1)
    set_out(b, y, [("mask_stand", -43.4, 2.8, 1), ("mask_stand", -40.6, 2.4, 0), ("mirror_stand", -30.0, 2.4, 0), ("tea_chest", -26.6, 2.6, 0),
                   ("andon", -30.0, 11.8, 0), ("suitcase", -24.4, 12.4, 2), ("bento_tower", -40.6, 11.6, 0)])
    set_out(b, y, [("kite", -43.8, 17.0, 1), ("kite", -43.8, 21.0, 1), ("kite", -36.0, 25.6, 2), ("kite", -30.0, 15.4, 0), ("kite", -26.0, 15.4, 0),
                   ("futon_pile", -24.6, 24.4, 3), ("andon", -24.2, 19.0, 0), ("crane", -37.0, 20.4, 0, LOW_TOP), ("crane", -34.4, 20.4, 1, LOW_TOP)])
    stamp(b, low_table(6.0, 2.6), -35.6, 20.4, y)
    for i in range(4):                                   # the dolls' red steps
        bx(b, -44.6 + i * 1.5, -44.6 + (i + 1) * 1.5, y, y + 5.2 - i * 1.4, 28.4, 39.6, "#d8302a")
        for k in range(4):
            if (i + k) % 3 != 2:
                place(b, "kokeshi" if (i + k) % 2 else "lucky_cat" if i == 0 else "daruma", -43.85 + i * 1.5, 30.0 + k * 2.7, y + 5.2 - i * 1.4, 1)
    set_out(b, y, [("andon", -24.4, 28.8, 0), ("folding_screen", -33.0, 28.6, 0), ("cushions", -31.6, 38.4, 0), ("bonsai", -26.0, 39.4, 2, LOW_TOP)])
    stamp(b, low_table(4.4, 2.0), -26.0, 39.4, y)
    # 101, the medicine pedlar's; 102, the calligrapher's; 103, everybody who came late
    stamp(b, bed_on_floor("#c83a5a", "yk_waves"), 36.0, 5.0, y, 3)
    set_out(b, y, [("step_chest", 28.0, 2.2, 0), ("step_chest", 31.8, 2.2, 0), ("tea_chest", 24.0, 2.6, 0), ("andon", 30.0, 12.2, 0), ("kettle", 40.0, 10.8, 0), ("scrolls", 26.4, 12.2, 0)])
    stamp(b, low_table(6.0, 2.8), 33.6, 20.4, y)
    set_out(b, y, [("inkwell", 32.0, 20.4, 0, LOW_TOP), ("scrolls", 34.4, 20.4, 1, LOW_TOP), ("scrolls", 43.0, 16.4, 0), ("scrolls", 43.0, 22.4, 1), ("folding_screen", 37.0, 25.8, 2), ("andon", 24.2, 25.4, 0), ("fan_stand", 38.0, 15.4, 0)])
    for k, x in enumerate((40.6, 36.0, 31.4)):
        stamp(b, bed_on_floor((INDIGO, "#c83a5a", TEAL)[k], ("yk_asanoha", "yk_waves", "yk_asanoha")[k]), x, 36.4, y, 2)
    set_out(b, y, [("futon_pile", 26.4, 29.4, 0), ("andon", 43.4, 28.8, 0), ("sandals", 24.0, 33.4, 1)])
    # what is painted on the screens between them
    for sgn in (-1, 1):
        for z, facing, xs in ((13.68, "z-", (28.0, 32.4)), (14.32, "z+", (28.0, 32.4)), (26.68, "z-", (36.0, 40.4)), (27.32, "z+", (36.0, 40.4))):
            for k, x in enumerate(xs):
                flat(b, sgn * x, y + 4.6, z, 4.3, 9.0, PLASTER, ("yk_fusuma_pine", "yk_fusuma_crane", "yk_fusuma_maple", "yk_fusuma_moon")[(k + int(z)) % 4], facing, 0.12)


def _moon_room(b: ArenaArea) -> None:
    """The room the moon is asked to: open to a balcony over the porch."""
    y = F3
    wells = [rect(r[0] - 0.7, r[1] + 0.4, r[2] - 0.1, r[3] + 0.8) for r in UPPER]
    for r in carve(rect(-21.7, 21.7, 1.3, 17.7), wells) + [rect(14.4, 21.7, 34.8, 40.7), rect(-21.7, -14.4, 34.8, 40.7)]:
        boards(b, r, y, "#9a5a34")
    tatami(b, rect(-13.6, 13.6, 18.4, 40.7), y)
    slab(b, rect(-7.0, 7.0, 26.0, 34.0), y + 0.6, 0.6, HINOKI_LIGHT)
    # the offering: rice dumplings and pampas grass, and somewhere to sit and look
    stamp(b, stand(1.8, 2.6, HINOKI), -3.4, 32.0, y + 0.6)
    for i, n in enumerate((3, 2, 1)):
        for p in range(n):
            for q in range(n):
                b.sphere([-3.4 + (p - (n - 1) / 2.0) * 0.62, y + 2.4 + 0.3 + i * 0.5, 32.0 + (q - (n - 1) / 2.0) * 0.62], [0.62, 0.62, 0.62], "#fffaf0", collide=False)
    b.cyl([3.6, y + 0.6 + 1.0, 32.0], [1.2, 2.0, 1.2], "#3a6ac8", decal="yk_waves")["dw"] = 1
    for k in range(7):
        a = k * 0.9
        b.box([3.6 + math.cos(a) * 0.5, y + 4.2, 32.0 + math.sin(a) * 0.5], [0.1, 4.0, 0.1], "#c8b878", r=[0.16 * math.sin(a), 0.0, -0.16 * math.cos(a)], collide=False)
        b.box([3.6 + math.cos(a) * 0.95, y + 6.4, 32.0 + math.sin(a) * 0.95], [0.34, 1.5, 0.34], "#f4ecd0", r=[0.3 * math.sin(a), 0.0, -0.3 * math.cos(a)], collide=False)
    set_out(b, y, [("cushions", -9.4, 30.0, 0), ("cushions", 9.6, 36.4, 0), ("andon", -12.4, 19.6, 0), ("andon", 12.4, 19.6, 0), ("koto", 0.0, 21.6, 0), ("telescope", 9.0, 26.0, 0),
                   ("sake_set", 0.0, 29.0, 0, 0.6), ("fan_stand", -10.8, 38.8, 1), ("bonsai", 10.6, 45.8, 2), ("chime_stand", -8.0, 47.0, 0)])
    # the landing and the way to the covered bridge
    set_out(b, y, [("umbrella_blue", 8.4, 3.0, 0), ("mirror_stand", -12.4, 2.4, 0), ("futon_pile", -18.0, 3.0, 0), ("bento_tower", 6.0, 15.0, 0), ("andon", -5.6, 16.4, 0), ("chochin", -18.0, 39.0, 0)])
    for x, z in ((-8.0, 8.0), (4.0, 8.0), (14.0, 9.0), (-8.0, 26.0), (8.0, 26.0), (0.0, 37.0), (-18.0, 38.0), (18.0, 38.0)):
        hung_lamp(b, x, z, C3, 2.8)
    lettering(b, 14.0, y + 10.6, 1.32, 7.6, 1.1, "COVERED BRIDGE", "z+")
    lettering(b, 0.0, y + 10.6, 17.66, 7.6, 1.1, "THE MOON ROOM", "z-")


# ================================================================ the west wing
CHANGING = -58.0                                   # the wall between the changing room and the baths
TUBS = [(-69.6, 28.0, 7.6), (-62.0, 28.0, 6.4)]    # the round tubs (x, z, across)


def _bath_house(b: ArenaArea) -> None:
    y = F1
    x0, x1, z0, z1 = WI
    rim = rect(BIG_BATH[0] - 0.9, BIG_BATH[1] + 0.9, BIG_BATH[2] - 0.9, BIG_BATH[3] + 0.9)
    well = rect(CAVE_STAIR[0], CAVE_STAIR[1], CAVE_STAIR[2], CAVE_STAIR[3])
    for r in carve(rect(x0 + 0.1, CHANGING - 0.3, z0 + 0.1, z1 - 0.1), [rim, well]):
        tiled(b, r, y, "#8fd0d0", "tiles", 8.0)
    boards(b, rect(CHANGING + 0.3, x1 - 0.1, z0 + 0.1, z1 - 0.1), y, HINOKI)
    # the great cedar bath, sunk in the floor; the water comes in over the board at its head
    for r in carve(rim, [BIG_BATH]):
        bx(b, r[0], r[1], y, y + 0.55, r[2], r[3], HINOKI)
    bx(b, BIG_BATH[0], BIG_BATH[1], 0.92, 1.02, BIG_BATH[2], BIG_BATH[3], SPRING, material="glass", alpha=0.72, collide=False)
    for r in carve(BIG_BATH, [rect(BIG_BATH[0] + 0.12, BIG_BATH[1] - 0.12, BIG_BATH[2] + 0.12, BIG_BATH[3] - 0.12)]):
        bx(b, r[0], r[1], -0.4, y, r[2], r[3], "#3fa8ac")
    for x in (-82.0, -66.0):                             # a step along each end to sit on
        bx(b, x - 2.6, x + 2.6, -0.4, 0.5, 5.2, 7.2, "#5cc0c0")
    b.box([-74.0, y + 1.6, 3.5], [5.0, 2.2, 2.6], STONE_DARK)
    b.box([-74.0, y + 2.9, 4.1], [3.0, 0.5, 3.6], HINOKI)
    # the mountain, painted across the end wall as every bath house has it
    for k in range(4):
        flat(b, -84.5 + 7.0 * k, y + 6.9, 1.2, 7.0, 10.5, "#9ad8f0", "yk_mural%d" % k, "z+", 0.2)
    for x in (-88.3, -59.7):
        bx(b, x - 0.4, x + 0.4, y, C1, 1.2, 1.6, CEDAR)
    bx(b, -88.7, -59.3, y + 12.0, C1, 1.2, 1.7, CEDAR)
    # the round tubs, with a stool to climb in by
    for x, z, w in TUBS:
        b.cyl([x, y + 1.7, z], [w, 3.4, w], HINOKI, decal="planks")["dw"] = 1
        for yy in (0.8, 2.5):
            b.cyl([x, y + yy, z], [w + 0.12, 0.3, w + 0.12], "#c8963a", material="metal")
        b.cyl([x, y + 3.42, z], [w - 0.7, 0.06, w - 0.7], SPRING, collide=False, material="neon", alpha=0.8)
        b.box([x, y + 0.75, z + w / 2.0 + 0.4], [2.6, 1.5, 1.4], CEDAR)
        for k in range(5):                               # yuzu bobbing in it
            a = k * 1.35 + x
            b.sphere([x + math.cos(a) * w * 0.26, y + 3.5, z + math.sin(a) * w * 0.26], [0.6, 0.56, 0.6], "#ffd23a", collide=False)
    # places to wash: taps, stools
    for k in range(4):
        x = -89.4
        z = 14.4 + k * 4.4
        b.box([x + 0.35, y + 1.9, z], [0.6, 3.8, 3.2], "#dceeee")
        b.box([x + 0.8, y + 2.4, z], [0.5, 0.4, 0.4], GOLD, material="metal")
        b.cyl([x + 2.9, y + 0.5, z], [1.3, 1.0, 1.3], HINOKI)
    set_out(b, y, [("tubs", -87.4, 34.6, 0), ("tubs", -60.2, 21.8, 0), ("ladle_rack", -72.8, 21.8, 0), ("sandals", -86.0, 31.6, 0),
                   ("rubber_duck", -78.0, 21.4, 0), ("tubs", -101.0, 2.8, 1), ("andon", -90.4, 5.2, 0), ("lucky_cat", -60.0, 2.8, 0)])
    balustrade(b, "z", CAVE_STAIR[1] + 0.35, CAVE_STAIR[2] - 0.7, CAVE_STAIR[3], y, CEDAR, cap="")
    balustrade(b, "z", CAVE_STAIR[0] - 0.35, CAVE_STAIR[2] - 0.7, CAVE_STAIR[3], y, CEDAR, cap="")
    balustrade(b, "x", CAVE_STAIR[2] - 0.35, CAVE_STAIR[0], CAVE_STAIR[1], y, CEDAR, cap="")
    lettering(b, -102.7, y + 9.4, 20.0, 9.0, 1.5, "TO THE SPRING ITSELF", "x+", "#1c4a52", "#9ff4ea")
    # the changing room: baskets on shelves, the weighing scales, the two curtains
    house_wall(b, "z", CHANGING, z0, z1, y, C1, -1, HINOKI_LIGHT, P, doors=[(4.4, 12.0, 0.0, y + 9.0), (24.0, 31.6, 0.0, y + 9.0)], posts=[1.7, 14.0, 22.0, 33.4, 36.3],
               beams=[C1 - 0.5])
    for z, c, text in ((8.2, INDIGO, "BATHS"), (27.8, "#c8323a", "BATHS")):
        lettering(b, CHANGING + 0.32, y + 10.6, z, 6.0, 1.2, text, "x+", c, "#fff6e0")
    stamp(b, wood_shelf(8.0, 3, 2.4, 2.8), -52.0, 2.7, y)
    for k, x in enumerate((-55.0, -52.0, -49.0)):
        for level in range(3):
            if (k + level) % 2 == 0:
                place(b, ("laundry_basket", "tubs", "bento_tower")[level], x, 2.8, y + 0.3 + level * 2.8)
            else:
                b.box([x, y + 0.3 + level * 2.8 + 0.6, 2.8], [2.2, 1.2, 1.6], "#c8a870", decal="wicker")
    set_out(b, y, [("geta_rack", -48.4, 25.6, 3), ("mirror_stand", -47.6, 12.0, 3), ("chochin", -56.4, 14.6, 0), ("fan_stand", -56.2, 34.8, 1), ("sandals", -52.0, 33.6, 2), ("cushions", -53.0, 18.0, 0)])
    stamp(b, bench(6.0), -52.0, 24.0, y)
    for x, z in ((-74.0, 12.0), (-84.0, 26.0), (-68.0, 24.0), (-96.0, 7.0), (-52.0, 9.0), (-52.0, 28.0)):
        hung_lamp(b, x, z, C1, 1.8, "#ffd890")


STAGE = rect(-102.7, -90.0, 5.0, 29.4)
TABLES = [(x, z) for x in (-85.0, -78.5, -72.0, -65.5, -59.0, -52.5) for z in (6.0, 12.5, 19.0, 25.5, 32.0)]      # thirty of them


def _banquet(b: ArenaArea) -> None:
    """The banquet hall: thirty low tables, and a stage with its old pine."""
    y = F2
    x0, x1, z0, z1 = WI
    tatami(b, rect(-89.9, x1 - 0.1, z0 + 0.1, z1 - 0.1), y)
    for r in carve(rect(x0 + 0.1, -89.9, z0 + 0.1, z1 - 0.1), [STAGE]):
        boards(b, r, y)
    slab(b, STAGE, y + 1.6, 1.6, HINOKI)
    boards(b, rect(STAGE[0], STAGE[1] - 0.2, STAGE[2] + 0.2, STAGE[3] - 0.2), y + 1.6, HINOKI_LIGHT)
    bx(b, STAGE[1], STAGE[1] + 1.8, y, y + 0.8, 13.0, 21.4, CEDAR)
    for k in range(3):
        flat(b, x0, y + 1.6 + 4.7, 24.2 - 7.0 * k, 7.0, 9.0, GOLD, "yk_stage%d" % k, "x+", 0.24)
    for z in (5.6, 28.8):
        b.box([-90.8, (y + 1.6 + C2) / 2.0, z], [1.0, C2 - y - 1.6, 1.0], CEDAR_RED)
    bx(b, -91.3, -90.3, C2 - 1.6, C2, 5.1, 29.3, CEDAR_RED)
    for z, d in ((3.2, "yk_fusuma_crane"), (33.4, "yk_fusuma_maple")):
        flat(b, x0, y + 4.6, z, 4.4, 9.0, PLASTER, d, "x+", 0.16)
    set_out(b, y, [("taiko", -100.8, 7.2, 1, 1.6), ("taiko", -100.8, 27.2, 1, 1.6), ("fan_stand", -92.4, 7.0, 1, 1.6), ("mask_stand", -92.4, 27.4, 1, 1.6), ("koto", -98.6, 17.2, 1, 1.6)])
    feast = ["sake_set", "bento_tower", "", "kettle", "sake_set", "", "bento_tower", "sake_set", "", "sake_set", "kettle"]
    for i, (x, z) in enumerate(TABLES):
        stamp(b, low_table(4.4, 2.2, LACQUER_RED if i % 2 else LACQUER), x, z, y)
        kind = feast[(i * 7) % len(feast)]
        if kind:
            place(b, kind, x + (1.0 if i % 2 else -1.0), z, y + LOW_TOP, i % 4)
        if i % 4 == 1:
            place(b, "cushions", x + 0.4, z + 3.3 if z < 30.0 else z - 3.3, y)
    set_out(b, y, [("folding_screen", -48.0, 9.4, 3), ("folding_screen", -48.0, 23.8, 3), ("andon", -88.6, 2.6, 0), ("andon", -88.6, 35.4, 0), ("futon_pile", -98.0, 2.8, 0),
                   ("shamisen", -94.0, 2.6, 0)])
    for x in (-80.0, -68.0, -56.0):
        for z in (10.0, 28.0):
            hung_lamp(b, x, z, C2, 2.0, "#ffb45a", 1.5)
    # and out on the balcony
    set_out(b, F2, [("bonsai", -100.6, 40.6, 2), ("chime_stand", -86.6, 42.2, 2), ("stone_lantern", -49.0, 41.0, 0)])


# ================================================================ the east wing
STOVE = rect(56.0, 80.0, 1.3, 9.4)
POT = (68.0, 5.0)                                  # the giant rice pot


def _kitchen(b: ArenaArea) -> None:
    y = F1
    x0, x1, z0, z1 = EI
    tiled(b, rect(x0 + 0.1, x1 - 0.1, z0 + 0.1, z1 - 0.1), y, "#b0a898", "tiles", 8.0)
    # the great stove: whitewashed clay, three fires under it, a pot as big as a cart
    sx0, sx1, sz0, sz1 = STOVE
    bx(b, sx0, sx1, y, y + 3.4, sz0, sz1, "#e8dcc4")
    bx(b, sx0 - 0.3, sx1 + 0.3, y + 3.4, y + 3.9, sz0, sz1 + 0.3, "#a84e34")
    bx(b, sx0 - 0.2, sx1 + 0.2, y, y + 0.7, sz1 - 0.1, sz1 + 0.35, "#a84e34")
    for x, w in ((59.6, 3.0), (68.0, 5.0), (76.4, 3.0)):
        b.box([x, y + 1.9, sz1 + 0.02], [w, 2.2, 0.3], "#2a1a18")
        b.box([x, y + 1.2, sz1 + 0.2], [w - 0.6, 0.6, 0.16], "#ff7a2a", material="neon", collide=False)
        b.box([x, y + 1.6, sz1 + 0.19], [w - 1.4, 0.5, 0.12], "#ffc23a", material="neon", collide=False)
        b.box([x, y + 0.5, sz1 + 1.0], [w - 0.4, 0.5, 1.2], CEDAR_DARK)
    px, pz = POT
    b.cyl([px, y + 5.4, pz], [7.8, 3.2, 7.8], IRON, material="metal")
    b.cyl([px, y + 5.3, pz], [8.6, 0.5, 8.6], "#4a4e58", material="metal")
    for x in (59.6, 76.4):
        b.cyl([x, y + 4.9, 5.4], [5.0, 2.0, 5.0], IRON, material="metal")
        b.cyl([x, y + 5.93, 5.4], [4.4, 0.06, 4.4], "#f0e4c0", collide=False)
    # the hood over it, and its chimney up through the umbrella room
    bx(b, 61.0, 75.0, C1 - 2.0, C1, 1.2, 8.6, "#d8ccb4")
    bx(b, 60.6, 75.4, C1 - 2.4, C1 - 2.0, 1.2, 9.0, "#a84e34")
    bx(b, 65.2, 70.8, F2, 35.4, 1.2, 4.4, "#d8ccb4")
    bx(b, 66.2, 69.8, 35.4, 45.0, 1.0, 4.6, "#a84e34", decal="bricks", wrap=True)
    bx(b, 65.8, 70.2, 45.0, 45.8, 0.6, 5.0, STONE_DARK)
    # the long boards where it is all put together
    for z in (18.4, 29.4):
        stamp(b, counter(24.0, 3.4, "#8a5a38"), 68.0, z, y)
    top = y + DESK_TOP
    set_out(b, top, [("bento_tower", 57.6, 18.4, 0), ("bento_tower", 60.4, 18.2, 1), ("rice_pot", 67.4, 18.4, 0), ("kettle", 71.0, 18.4, 0), ("mixing_bowl", 74.0, 18.4, 0),
                     ("fish_tray", 58.4, 29.4, 0), ("veg_crate", 62.0, 29.4, 0), ("sake_set", 65.6, 29.5, 0), ("teacups", 71.4, 29.4, 0),
                     ])
    stamp(b, wood_shelf(11.0, 3, 2.4, 3.0), 47.4, 19.6, y, 1)
    for k in range(12):
        kind = ("sake_set", "bento_tower", "teacups", "kettle", "herb_pot", "mixing_bowl")[(k * 5) % 6]
        place(b, kind, 47.5, 15.6 + (k % 4) * 2.7, y + 0.3 + (k // 4) * 3.0, 1)
    stamp(b, counter(13.0, 3.0, "#7a8a90", "#c8d4d8"), 89.1, 15.0, y, 3)
    set_out(b, y, [("ladle_rack", 88.9, 11.0, 3, DESK_TOP), ("tubs", 88.9, 15.0, 3, DESK_TOP), ("fish_tray", 88.9, 19.0, 3, DESK_TOP)])
    for x, z, h in ((49.0, 42.6, 0), (51.8, 42.6, 0), (54.6, 42.6, 0), (50.4, 42.6, 1), (53.2, 42.6, 1), (51.8, 42.6, 2)):
        place(b, "sake_barrel", x, z, y + h * 2.6, 2)
    set_out(b, y, [("rice_bale", 88.4, 42.8, 0), ("rice_bale", 85.2, 42.8, 0), ("rice_bale", 86.8, 42.8, 0, 2.0), ("mortar", 80.6, 41.4, 0), ("rice_pot", 58.6, 42.8, 2),
                   ("hibachi", 52.4, 34.2, 0), ("tea_chest", 48.0, 35.6, 1), ("broom", 84.0, 2.4, 0), ("flour_sack", 89.2, 3.0, 0),
                   ("log_basket", 54.2, 11.4, 0), ("rice_pot", 49.0, 12.8, 0)])
    for k, x in enumerate((55.0, 81.0)):
        flat(b, x, y + 9.6, 44.75, 9.0, 3.2, CEDAR_DARK, "yk_menu", "z-", 0.3)
    for x, z in ((56.0, 14.0), (80.0, 14.0), (58.0, 24.0), (78.0, 24.0), (58.0, 36.0), (78.0, 36.0)):
        hung_lamp(b, x, z, C1, 1.8, "#ffd890")
    # ladles, pans and strings of onions from a rail over the boards
    for z in (18.4, 29.4):
        bx(b, 57.0, 79.0, C1 - 2.0, C1 - 1.7, z - 0.15, z + 0.15, IRON, collide=False)
        for x in (58.0, 78.0):
            bx(b, x - 0.1, x + 0.1, C1 - 1.7, C1, z - 0.1, z + 0.1, IRON, collide=False)
        for k in range(9):
            x, c = 58.6 + k * 2.35, ("#c87a3a", IRON, "#d8b05a", "#e8d8b0")[k % 4]
            bx(b, x - 0.06, x + 0.06, C1 - 3.4, C1 - 1.95, z - 0.06, z + 0.06, c, collide=False)
            b.cyl([x, C1 - 3.6, z], [1.0 + (k % 3) * 0.3, 0.5, 1.0 + (k % 3) * 0.3], c, collide=False, material="metal" if k % 4 != 3 else "")


GIANT = (63.0, 30.0)                               # the biggest umbrella anybody ever ordered


def _umbrella_room(b: ArenaArea) -> None:
    y = F2
    x0, x1, z0, z1 = EI
    boards(b, rect(x0 + 0.1, LOFT_STAIR[0] - 0.05, z0 + 0.1, z1 - 0.1), y, "#a8724a")
    boards(b, rect(LOFT_STAIR[0], x1 - 0.1, LOFT_STAIR[3], z1 - 0.1), y, "#a8724a")
    gx, gz = GIANT
    b.cyl([gx, y + 0.5, gz], [3.4, 1.0, 3.4], STONE_DARK)
    b.cyl([gx, y + 8.0, gz], [0.9, 15.0, 0.9], CEDAR_RED)
    b.cyl([gx, y + 12.4, gz], [2.4, 0.8, 2.4], GOLD, material="metal")
    part = b.cone([gx, y + 15.4, gz], [19.0, 4.6, 19.0], VERMILION, collide=False, decal="yk_wagasa")
    part["dw"] = 1
    b.cyl([gx, y + 17.9, gz], [1.0, 1.4, 1.0], INK, collide=False)
    for k in range(12):                                  # its ribs, seen from below
        a = k * math.tau / 12.0
        b.box([gx + math.sin(a) * 4.5, y + 13.0, gz + math.cos(a) * 4.5], [0.2, 0.2, 9.0], HINOKI, r=[-0.02, a, 0.0], collide=False)
    # the benches: ribs, paper, paste, and forty umbrellas drying
    stamp(b, counter(12.0, 3.4, "#8a5a38"), 54.0, 41.0, y, 2)
    stamp(b, counter(12.0, 3.4, "#8a5a38"), 76.0, 23.0, y, 1)
    set_out(b, y, [("scrolls", 51.0, 41.0, 0, DESK_TOP), ("paint_can", 54.4, 41.0, 0, DESK_TOP), ("scrolls", 57.4, 41.0, 1, DESK_TOP), ("scrolls", 76.0, 19.4, 0, DESK_TOP), ("paint_can", 76.0, 23.0, 0, DESK_TOP),
                   ("kettle", 76.0, 26.4, 1, DESK_TOP),
                   ("umbrella", 49.0, 20.0, 0), ("umbrella_blue", 52.8, 17.6, 0), ("umbrella", 56.6, 20.2, 0), ("umbrella_blue", 49.2, 24.4, 0), ("umbrella", 70.0, 40.4, 0), ("umbrella_blue", 74.0, 41.6, 0),
                   ("umbrella", 78.2, 40.2, 0), ("umbrella_blue", 85.0, 36.4, 0), ("umbrella", 88.0, 41.8, 0), ("umbrella_stand", 47.4, 14.6, 0), ("fan_stand", 47.8, 38.4, 1), ("chochin", 61.6, 2.8, 0), ("tea_chest", 74.0, 3.0, 0)])
    lettering(b, 56.0, y + 11.0, 1.32, 7.6, 1.1, "GARDENS", "z+")
    lettering(b, 90.7, y + 12.4, 24.0, 12.0, 2.0, "AGED 99. A LITTLE NERVOUS.", "x-")
    for x, z in ((54.0, 8.0), (72.0, 8.0)):
        hung_lamp(b, x, z, F3 - 1.0, 1.8)
    # the loft
    y = F3
    set_out(b, y, [("kite", 50.0, 2.6, 0), ("fan_stand", 58.4, 2.6, 0), ("umbrella", 61.0, 9.4, 0), ("umbrella_blue", 74.0, 3.4, 0), ("crane", 78.0, 3.0, 0), ("folding_screen", 72.0, 10.4, 2), ("tea_chest", 88.8, 8.0, 3), ("andon", 48.0, 11.0, 0), ("chochin", 63.0, 3.0, 0)])
    for x in (56.0, 78.0):
        hung_lamp(b, x, 7.0, 35.4, 2.0)


# ================================================================ the storehouse
def _kura(b: ArenaArea) -> None:
    """The storehouse: thick white walls, a skirt of black tile, and two floors
    of heirlooms waiting for their birthdays."""
    x0, x1, z0, z1 = KURA
    t, top = 1.6, 39.0
    ix0, ix1, iz0, iz1 = x0 + t, x1 - t, z0 + t, z1 - t
    openings(b, "x", z1 - t / 2.0, t, ix0, ix1, T1, top, "#f8f4ea", [(70.0, 78.0, 0.0, 23.4), (58.0, 62.0, 30.0, 34.0), (86.0, 90.0, 30.0, 34.0)])
    openings(b, "x", z0 + t / 2.0, t, ix0, ix1, T1, top, "#f8f4ea", [(72.0, 76.0, 30.0, 34.0)])
    openings(b, "z", x0 + t / 2.0, t, z0, z1, T1, top, "#f8f4ea", [(LINK[2], LINK[3], F3, 36.4), (-34.0, -27.0, 0.0, 23.0)])
    openings(b, "z", x1 - t / 2.0, t, z0, z1, T1, top, "#f8f4ea", [(-42.0, -38.0, 30.0, 34.0)])
    for axis, at, a, c, out in (("x", z1 - t / 2.0, 70.0, 78.0, 1), ("z", x0 + t / 2.0, -34.0, -27.0, -1)):
        trim(b, axis, at, t, a, c, T1, 23.4 if axis == "x" else 23.0, CEDAR_DARK, width=0.9, proud=0.3)
        # the doors stand open: a hand thick, stepped like a safe's
        for u, sgn in ((a, -1), (c, 1)):
            across(b, axis, at + out * (t / 2.0 + 0.5), min(u + sgn * 0.9, u + sgn * 4.4), max(u + sgn * 0.9, u + sgn * 4.4), T1, T1 + 9.6, 1.0, "#f8f4ea")
            across(b, axis, at + out * (t / 2.0 + 1.15), min(u + sgn * 1.4, u + sgn * 3.9), max(u + sgn * 1.4, u + sgn * 3.9), T1 + 0.5, T1 + 9.0, 0.3, "#3a4258")
    trim(b, "z", x0 + t / 2.0, t, LINK[2], LINK[3], F3, 36.4, CEDAR_DARK, width=0.7, proud=0.3)
    for axis, at, u, out in (("x", z1, 60.0, 1), ("x", z1, 88.0, 1), ("x", z0, 74.0, -1), ("z", x1, -40.0, 1)):    # small high windows, barred
        for k in range(4):
            across(b, axis, at - out * t / 2.0, u - 1.4 + k * 0.95, u - 1.15 + k * 0.95, 30.0, 34.0, 0.3, IRON, material="metal")
        for s in (-1, 1):
            across(b, axis, at + out * 0.2, u + s * 3.2 - 1.1, u + s * 3.2 + 1.1, 29.6, 34.4, 0.4, "#3a4258")
    # the tile skirt, and the band under the eaves
    for facing, at, spans in (("z+", z1, ((ix0 - t, 65.0), (83.0, ix1 + t))), ("z-", z0, ((ix0 - t, ix1 + t),)), ("x-", x0, ((z0, -39.0), (-22.0 - 2.0, z1))), ("x+", x1, ((z0, z1),))):
        for a, c in spans:
            n = max(1, int(round((c - a) / 6.0)))
            for k in range(n):
                u, w = a + (c - a) * (k + 0.5) / n, (c - a) / n
                if w > 0.6:
                    flat(b, u if facing[0] == "z" else at, T1 + 3.0, at if facing[0] == "z" else u, w, 6.0, "#3a4258", "yk_namako", facing, 0.24)
    tile_roof(b, rect(x0 - 3.0, x1 + 3.0, z0 - 3.0, z1 + 3.0), top, 5, 1.7, (0.0, 3.4), "NS", ridge="x")
    for x in (x0 - 0.2, x1 + 0.2):
        for i in range(4):
            across(b, "z", x, z0 + 1.4 + i * 3.4, z1 - 1.4 - i * 3.4, top + i * 1.7, top + (i + 1) * 1.7, 0.9, "#f8f4ea")
        flat(b, x + (-0.45 if x < 70.0 else 0.45), top + 4.6, (z0 + z1) / 2.0, 4.0, 4.0, GOLD, "yk_crest", "x-" if x < 70.0 else "x+", 0.2)
    # inside: the ground floor
    inner = rect(ix0, ix1, iz0, iz1)
    slab(b, inner, KF, KF - T1 + 0.6, CEDAR_DARK)
    doorstep(b, 70.0, 78.0, iz1, z1, KF)
    doorstep(b, x0, ix0, -34.0, -27.0, KF)
    boards(b, inner, KF, "#8a5a38")
    plate(b, carve(inner, [KURA_STAIR]), F3, 1.0, "#a87a4a")
    for r in carve(inner, [rect(KURA_STAIR[0] - 0.2, KURA_STAIR[1], KURA_STAIR[2], KURA_STAIR[3] + 0.8)]):
        boards(b, r, F3, "#8a5a38")
    doorstep(b, x0, ix0, LINK[2], LINK[3], F3)
    flight(b, "x", KURA_STAIR[0], KURA_STAIR[1], KURA_STAIR[2], KURA_STAIR[3], KF, F3, CEDAR_RED, fill=KF - 0.3, rise=1.1)
    for k in range(7):                                   # drawers in the side of it
        h = (F3 - KF) * (2.5 * k + 1.2) / 18.0
        for j in range(max(1, int(h // 2.6))):
            n = max(1, int(h // 2.6))
            ya, yb = KF + 0.1 + j * h / n, KF + (j + 1) * h / n - 0.1
            if yb - ya > 0.7:
                b.box([KURA_STAIR[0] + 2.5 * k + 1.3, (ya + yb) / 2.0, KURA_STAIR[3] + 0.08], [2.35, yb - ya, 0.16], CEDAR, decal="yk_drawers")
    balustrade(b, "x", KURA_STAIR[3] + 0.4, KURA_STAIR[0], KURA_STAIR[1], F3, CEDAR_RED, cap="")
    balustrade(b, "z", KURA_STAIR[0] - 0.4, KURA_STAIR[2], KURA_STAIR[3] + 0.75, F3, CEDAR_RED, cap="")
    y = KF
    for x in (62.0, 84.0):
        stamp(b, wood_shelf(8.0, 3, 2.6, 3.4), x, -39.4, y)
        for k in range(9):
            kind = ("urn", "daruma", "sake_set", "vase", "tea_chest", "kokeshi", "hourglass", "treasure_chest", "mantel_clock")[(k + int(x)) % 9]
            place(b, kind, x - 2.6 + (k % 3) * 2.6, -39.3, y + 0.3 + (k // 3) * 3.4)
    # a palanquin, retired
    for sx in (-1.7, 1.7):
        for sz in (-1.5, 1.5):
            b.box([73.0 + sx, y + 2.6, -36.0 + sz], [0.4, 5.2, 0.4], LACQUER)
    b.box([73.0, y + 0.8, -36.0], [3.8, 0.8, 3.4], LACQUER)
    b.box([73.0, y + 1.5, -36.0], [3.0, 0.6, 2.6], "#c83a4a")
    b.box([73.0, y + 5.5, -36.0], [4.6, 0.6, 4.2], LACQUER)
    b.box([73.0, y + 6.0, -36.0], [3.2, 0.5, 2.8], GOLD, material="metal")
    b.box([73.0, y + 6.6, -36.0], [11.0, 0.5, 0.5], LACQUER)
    set_out(b, y, [("step_chest", 57.0, -26.6, 0), ("step_chest", 88.0, -26.6, 2), ("folding_screen", 90.4, -32.0, 3), ("tea_chest", 57.6, -44.0, 1), ("treasure_chest", 90.4, -46.0, 3), ("taiko", 84.0, -49.0, 0), ("tanuki", 64.6, -34.0, 1), ("lucky_cat", 80.6, -34.0, 3),
                   ("geta_rack", 90.6, -37.6, 3)])
    # upstairs: the festival things, and the shrine they carry in summer
    y = F3
    b.box([74.0, y + 1.2, -34.0], [6.0, 0.6, 6.0], LACQUER)
    for sx in (-2.0, 2.0):
        bx(b, 74.0 + sx - 0.3, 74.0 + sx + 0.3, y + 0.5, y + 1.0, -40.4, -27.6, LACQUER_RED)
        for z in (-39.6, -28.4):
            b.box([74.0 + sx, y + 0.25, z], [1.0, 0.5, 1.0], CEDAR)
    b.box([74.0, y + 2.9, -34.0], [3.6, 2.8, 3.6], GOLD, material="metal", decal="yk_crest")
    for sx in (-2.4, 2.4):
        for sz in (-2.4, 2.4):
            b.box([74.0 + sx, y + 3.0, -34.0 + sz], [0.4, 3.0, 0.4], VERMILION)
    b.box([74.0, y + 4.8, -34.0], [7.4, 0.6, 7.4], LACQUER)
    b.box([74.0, y + 5.4, -34.0], [5.4, 0.6, 5.4], LACQUER)
    b.box([74.0, y + 6.0, -34.0], [3.2, 0.6, 3.2], GOLD, material="metal")
    b.box([74.0, y + 7.1, -34.0], [1.2, 1.6, 1.8], GOLD, material="metal")
    set_out(b, y, [("mask_stand", 58.0, -26.8, 0), ("mask_stand", 61.0, -26.8, 0), ("kite", 84.0, -26.8, 2), ("carp_streamer", 90.0, -33.0, 3), ("carp_streamer", 90.0, -46.0, 3),
                   ("umbrella", 84.4, -36.0, 0), ("koto", 60.6, -32.4, 0), ("fan_stand", 86.6, -52.6, 0), ("chochin", 82.0, -30.0, 0),
                   ("scrolls", 57.6, -47.6, 0), ("sake_barrel", 83.8, -52.4, 0), ("mirror_stand", 57.0, -34.4, 1)])
    for x in (62.0, 86.0):
        for level, ceiling in ((F3 - 1.0, 1.6), (top, 3.4)):
            hung_lamp(b, x, -32.0, level, ceiling)
    lettering(b, 74.0, 25.2, z1 + 0.02, 11.0, 1.8, "HEIRLOOMS. DO NOT WAKE.", "z+")


# ================================================================ underneath
def brickwork(b, axis: str, at: float, lo: float, hi: float, y0: float, y1: float, facing: str,
              holes: Sequence[Hole] = (), colour: str = "#9a5440", size: float = 8.0) -> None:
    """Brick over a rock face, printed in panels, round its openings."""
    t = 0.3
    sgn = 1 if facing[1] == "+" else -1
    cuts = sorted({lo, hi} | {v for h in holes for v in (h[0], h[1]) if lo < v < hi})
    for a, c in zip(cuts, cuts[1:]):
        head = max([h[3] for h in holes if h[0] < c - 1e-6 and h[1] > a + 1e-6], default=y0)
        if y1 - head < 0.3:
            continue
        n = max(1, int(round((c - a) / size)))
        rows = max(1, int(round((y1 - head) / size)))
        for k in range(n):
            for j in range(rows):
                u0, u1 = a + (c - a) * k / n, a + (c - a) * (k + 1) / n
                v0, v1 = head + (y1 - head) * j / rows, head + (y1 - head) * (j + 1) / rows
                across(b, axis, at + sgn * t / 2.0, u0, u1, v0, v1, t, colour, decal="bricks", wrap=True)


COAL = rect(15.0, 28.6, 25.0, 38.6)
FIRES = [(-13.0, 3.6), (-4.0, 4.4), (5.0, 3.6)]    # the furnace mouths (x, width) in the boiler's south side
BOILER_FRONT = 17.0


def _boiler_room(b: ArenaArea) -> None:
    """Where all the hot water comes from: a copper boiler as long as a bus,
    and the crew of cinders who have always looked after it."""
    y = CELLAR
    x0, x1, z0, z1 = BOILER
    for r in carve(rect(x0 + 0.3, x1 - 0.3, z0 + 0.3, z1 - 0.3), [rect(-20.0, 12.0, 4.0, BOILER_FRONT)]):
        tiled(b, r, y, "#8a7468", "bricks", 9.0)
    brickwork(b, "z", x0, z0, z1, y, CELLAR_TOP, "x+", [(14.0, 26.0, y, -3.0)])
    brickwork(b, "z", x1, z0, z1, y, CELLAR_TOP, "x-", [(5.0, 13.0, y, -4.0)])
    brickwork(b, "x", z0, x0 + 0.3, x1 - 0.3, y, CELLAR_TOP, "z+")
    brickwork(b, "x", z1, x0 + 0.3, x1 - 0.3, y, CELLAR_TOP, "z-", [(-8.0, 6.0, y, -3.0)])
    # the boiler on its brick cradle, the fires along its front
    bx(b, -20.0, 12.0, y, y + 3.6, 4.0, BOILER_FRONT, "#7a4434", decal="bricks", wrap=True)
    for x in (-16.0, 8.0):
        bx(b, x - 1.4, x + 1.4, y + 3.6, y + 5.4, 5.0, BOILER_FRONT - 1.0, "#5a3a34")
    b.add("disc", [-4.0, y + 7.0, 10.4], [9.6, 9.6, 30.0], "#d07a3e", r=[0.0, math.pi / 2.0, 0.0], material="metal")
    for x in (-16.0, -10.0, -4.0, 2.0, 8.0):
        b.add("disc", [x, y + 7.0, 10.4], [10.1, 10.1, 0.8], "#a8562a", r=[0.0, math.pi / 2.0, 0.0], material="metal", collide=False)
    for x, w in FIRES:
        b.box([x, y + 1.9, BOILER_FRONT + 0.12], [w + 0.9, 3.0, 0.4], IRON, material="metal")
        b.box([x, y + 1.9, BOILER_FRONT + 0.36], [w, 2.2, 0.16], "#ff7a20", material="neon", collide=False)
        b.box([x, y + 1.4, BOILER_FRONT + 0.45], [w - 1.2, 1.0, 0.1], "#ffd23a", material="neon", collide=False)
        for k in range(3):
            b.box([x + (k - 1) * w / 3.0, y + 1.9, BOILER_FRONT + 0.52], [0.2, 2.2, 0.14], IRON, collide=False)
        pool(b, x, BOILER_FRONT + 3.4, y, 8.0, "#ff8a3a", 0.22)
    # its pipes, up through the roof to every bath in the house
    for x, z, w in ((-14.0, 8.0, 1.8), (-7.0, 12.4, 1.3), (0.6, 8.4, 1.8), (6.6, 12.0, 1.3)):
        b.cyl([x, (y + 10.6 + CELLAR_TOP) / 2.0, z], [w, CELLAR_TOP - y - 10.6, w], "#d8a048", material="metal", collide=False)
        b.cyl([x, CELLAR_TOP - 0.4, z], [w + 0.7, 0.6, w + 0.7], "#a8562a", material="metal", collide=False)
    for z, c, yy in ((3.4, "#d8a048", -3.6), (4.6, "#c8743a", -5.0)):
        b.box([-3.0, yy, z], [65.0, 0.9, 0.9], c, material="metal", collide=False)
        for x in range(-32, 29, 12):
            b.box([x, yy, z], [0.7, 1.3, 1.3], "#a8562a", material="metal", collide=False)
    for k, x in enumerate((-17.0, -8.4, 0.2, 9.0)):        # gauges (somebody has painted one a moustache)
        b.add("disc", [x, y + 4.7, BOILER_FRONT + 0.1], [2.1, 2.1, 0.4], GOLD, material="metal", collide=False)
        b.add("disc", [x, y + 4.7, BOILER_FRONT + 0.26], [1.7, 1.7, 0.2], "#fbf6e8", collide=False, decal="clockface")
    # the coal: a black hill with a chute over it
    cx0, cx1, cz0, cz1 = COAL
    for i, h in enumerate((1.3, 2.7, 4.1, 5.4)):
        bx(b, cx0 + i * 1.9, cx1, y, y + h, cz0 + i * 2.0, cz1, ("#2a2a36", "#343444", "#262632", "#30303e")[i], studs=True)
    crng = random.Random(7)
    for _ in range(26):
        x, z = crng.uniform(cx0 + 0.6, cx1 - 0.6), crng.uniform(cz0 + 0.6, cz1 - 0.6)
        step = min(int((x - cx0) // 1.9), int((z - cz0) // 2.0), 3)
        s = crng.uniform(0.5, 1.1)
        b.box([x, y + (1.3, 2.7, 4.1, 5.4)[max(0, step)] + s * 0.3, z], [s, s * 0.7, s], crng.choice(["#3e3e50", "#22222c"]), collide=False)
    bx(b, 23.0, 27.0, CELLAR_TOP - 3.0, CELLAR_TOP, 33.0, 37.0, IRON, collide=False)
    bx(b, 23.4, 26.6, CELLAR_TOP - 4.2, CELLAR_TOP - 3.0, 33.4, 36.6, "#22222c", collide=False)
    # the track from the coal to the fires
    for za, zb, xa, xb in ((20.6, 20.9, -17.0, 14.0), (22.6, 22.9, -17.0, 14.0)):
        bx(b, xa, xb, y, y + 0.24, za, zb, "#8a909c", material="metal", collide=False)
    for k in range(16):
        bx(b, -16.6 + k * 2.0, -15.8 + k * 2.0, y, y + 0.1, 19.9, 23.6, CEDAR_DARK, collide=False)
    # the crew's own corner: twelve bunks the size of shoeboxes, a stove, a line of washing
    stamp(b, wood_shelf(9.0, 3, 2.2, 1.7), -34.4 + 0.4, 33.6, y, 1)
    for k in range(9):
        z, yy = 30.8 + (k % 3) * 2.8, y + 0.3 + (k // 3) * 1.7
        b.box([-33.9, yy + 0.2, z], [1.6, 0.4, 2.2], (VERMILION, INDIGO, GOLD, TEAL, PLUM)[k % 5])
        b.box([-33.9, yy + 0.5, z - 0.8], [1.2, 0.3, 0.5], "#fbf6e8")
    lettering(b, -35.66, y + 7.6, 33.6, 8.0, 1.3, "CREW ONLY (VERY SMALL)", "x+")
    set_out(b, y, [("kettle", -30.6, 38.0, 0), ("tubs", -26.6, 37.8, 0), ("hibachi", -30.0, 29.6, 0), ("lantern", -22.0, 38.0, 0), ("log_basket", -14.0, 38.0, 0), ("chochin", -33.8, 27.6, 0), ("tea_chest", -33.6, 9.0, 1), ("rice_bale", -28.0, 4.4, 0), ("tubs", -24.0, 4.6, 0), ("rice_pot", 16.4, 5.6, 0), ("andon", 27.6, 3.8, 0)])
    for x, z in ((-28.0, 10.0), (-28.0, 32.0), (-14.0, 30.0), (0.0, 30.0), (12.0, 24.0), (22.0, 14.0), (22.0, 22.0)):
        hung_lamp(b, x, z, CELLAR_TOP, 1.6, "#ffc870", 1.2)
    # the foot of the stair from the house
    tiled(b, rect(30.0, 43.0, 4.1, 15.9), y, "#8a7468", "bricks", 9.0)
    hung_lamp(b, 38.0, 9.0, CELLAR_TOP, 1.6)
    set_out(b, y, [("chochin", 41.6, 5.4, 0), ("umbrella_stand", 41.8, 14.4, 0)])
    # the passage to the spring, timbered
    for x in (-46.6, -42.0, -37.4):
        for z in (14.6, 25.4):
            b.box([x, (y - 3.0) / 2.0, z], [0.9, -3.0 - y, 0.9], CEDAR_DARK)
        b.box([x, -3.45, 20.0], [0.9, 0.9, 11.8], CEDAR_DARK)
    boards(b, rect(-47.9, -36.1, 14.1, 25.9), y, "#7a5a42")
    for x in (-44.3, -39.7):
        hung_lamp(b, x, 20.0, -3.0, 0.9)


GLOW, GLOW2 = "#5af0e0", "#8a9aff"


def crystal(b, x: float, z: float, y: float, h: float, c: str, solid: bool = True) -> None:
    b.add("hexprism", [x, y + h / 2.0, z], [h * 0.34, h, h * 0.3], c, material="neon", collide=solid)
    b.add("cone", [x, y + h + h * 0.12, z], [h * 0.34, h * 0.24, h * 0.3], c, material="neon", collide=False)


def _spring_cave(b: ArenaArea, rng: random.Random) -> None:
    """The spring itself: a cave full of light, and an old carp in the deep of it."""
    y = CELLAR
    # what underfoot is rock, wet and worn into slabs
    floor = Layer(b, y - 0.4)
    for r in (CAVE_POOL, DEEP_POOL, CAVE_STAIR):
        floor.reserve(r)
    for area in (CAVE, rect(-84.0, -38.0, -34.0, 4.0), rect(-124.0, -100.0, 33.0, 45.0), rect(-124.0, -112.0, 45.0, GZ0)):
        x0, x1, z0, z1 = area
        for _ in range(int((x1 - x0) * (z1 - z0) / 60.0)):
            w, d = rng.uniform(3.0, 7.0), rng.uniform(3.0, 7.0)
            x, z = rng.uniform(x0, x1 - w), rng.uniform(z0, z1 - d)
            floor.lay(rect(x, x + w, z, z + d), y + 0.06, rng.choice(["#4a6a7a", "#54788a", "#426070"]), collide=False)
    for r, depth in ((CAVE_POOL, 1.3), (DEEP_POOL, 1.7)):
        x0, x1, z0, z1 = r
        slab(b, r, y - depth + 0.06, 0.05, "#2a8a94", collide=False)
        bx(b, x0, x1, y - 0.5, y - 0.4, z0, z1, GLOW, material="neon", alpha=0.42, collide=False)
        for k in range(int((x1 - x0) * (z1 - z0) / 70.0)):       # lights in the bed
            x, z = rng.uniform(x0 + 1.0, x1 - 1.0), rng.uniform(z0 + 1.0, z1 - 1.0)
            s = rng.uniform(0.6, 1.8)
            b.cyl([x, y - depth + 0.12, z], [s, 0.1, s], rng.choice([GLOW, "#b8fff4", GLOW2]), material="neon", collide=False)
    for k in range(6):                                   # stepping stones over the shallow one
        b.cyl([-86.0 + k * 5.4, y - 0.62, 28.0 + math.sin(k * 1.6) * 2.4], [3.6, 1.36, 3.6], STONE_DARK)
    # the island in the deep pool, its gate, its lantern
    bx(b, -66.0, -55.0, y - 1.7, y + 0.3, -26.0, -17.0, "#4a6a7a", studs=True)
    bx(b, -65.4, -55.6, y + 0.3, y + 0.5, -25.4, -17.6, MOSS, collide=False)
    gate(b, "z", -60.5, -18.4, y + 0.3, 5.6, 7.4, 0.6)
    b.box([-60.5, y + 1.0, -23.6], [3.0, 1.4, 2.0], STONE)
    b.box([-60.5, y + 2.7, -23.6], [2.0, 2.0, 1.6], CEDAR_RED)
    b.box([-60.5, y + 3.95, -23.6], [3.4, 0.5, 2.8], ROOF)
    b.box([-60.5, y + 2.5, -22.76], [0.9, 1.1, 0.12], "#ffd23a", material="neon")
    set_out(b, y + 0.3, [("fox_statue", -63.6, -20.4, 0), ("fox_statue", -57.4, -20.4, 0), ("stone_lantern", -64.0, -24.0, 0)])
    # crystals, spears of rock, moss that shines
    for area, top, n in ((CAVE, CELLAR_TOP, 20), (rect(-84.0, -38.0, -34.0, 4.0), 2.0, 22)):
        x0, x1, z0, z1 = area
        for _ in range(n):                               # from the roof, well over anybody's head
            x, z = rng.uniform(x0 + 1.5, x1 - 1.5), rng.uniform(z0 + 1.5, z1 - 1.5)
            if CAVE_STAIR[0] - 2.0 < x < CAVE_STAIR[1] + 2.0 and z < CAVE_STAIR[3] + 2.0 or (WELL[0] - 3 < x < WELL[1] + 3 and WELL[2] - 3 < z < WELL[3] + 3):
                continue
            h = rng.uniform(1.6, 4.6 if top > 0 else 3.6)
            b.cone([x, top - h / 2.0 + 0.05, z], [h * 0.5, h, h * 0.5], rng.choice([ROCK_LIGHT, "#5a7a8c", "#6a8a9a"]), r=[math.pi, 0.0, 0.0], collide=False)
    clusters = [(-52.0, 42.6, 5.0, GLOW), (-50.6, 8.0, 4.2, GLOW2), (-97.0, 42.6, 4.6, GLOW2), (-86.6, 7.0, 3.6, GLOW), (-70.0, 43.6, 4.4, GLOW), (-41.4, -31.6, 5.4, GLOW2), (-81.6, -31.0, 6.0, GLOW), (-81.4, -3.0, 4.4, GLOW2),
                (-41.0, 0.6, 4.6, GLOW), (-62.0, -32.6, 5.2, GLOW2)]
    for x, z, h, c in clusters:
        crystal(b, x, z, y, h, c)
        for k in range(3):
            a = k * 2.2 + x
            crystal(b, x + math.cos(a) * h * 0.36, z + math.sin(a) * h * 0.36, y, h * rng.uniform(0.35, 0.6), c)
        pool(b, x, z, y, h * 2.6, c, 0.14)
    for x, z, h in ((-56.0, 14.0, 3.0), (-93.0, 38.0, 3.4), (-76.0, 10.0, 2.6), (-54.6, 30.4, 2.8), (-46.0, -2.6, 3.0), (-80.0, -18.0, 3.4)):
        b.cone([x, y + h / 2.0, z], [h * 0.8, h, h * 0.8], ROCK_LIGHT)
        b.cone([x + h * 0.5, y + h * 0.3, z + 0.4], [h * 0.5, h * 0.6, h * 0.5], "#5a7a8c")
    for axis, at, lo, hi, out in (("z", -48.0, 28.0, 46.0, -1), ("x", 46.0, -100.0, -48.0, -1), ("z", -84.0, -34.0, 2.0, 1), ("x", -34.0, -84.0, -38.0, 1), ("z", -38.0, -34.0, 4.0, -1)):
        crags(b, rng, axis, at, lo + 0.2, hi - 0.2, y, CELLAR_TOP - 0.4, out, every=5.0, proud=1.0, tones=("#54707e", "#4a6472", "#627e8c"))
        for _ in range(5):
            u, v = rng.uniform(lo + 2.0, hi - 2.0), rng.uniform(y + 6.6, CELLAR_TOP - 1.2)
            across(b, axis, at + out * 0.1, u - 1.4, u + 1.4, v - 0.4, v + 0.4, 0.3, rng.choice([GLOW, "#8affc0"]), material="neon", collide=False)
    # the light that falls down the well
    bx(b, WELL[0] + 0.6, WELL[1] - 0.6, y - 0.3, T1, WELL[2] + 0.6, WELL[3] - 0.6, "#cfe8ff", material="neon", alpha=0.13, collide=False)
    set_out(b, y, [("tubs", -55.0, 20.6, 0), ("ladle_rack", -53.0, 38.0, 3), ("stone_lantern", -90.6, 8.0, 0), ("stone_lantern", -52.6, 26.0, 0), ("stone_lantern", -46.0, 1.0, 0), ("tubs", -81.0, 1.4, 0), ("tanuki", -72.4, 1.4, 2)])
    # the tunnel out behind the falls
    for x in (-104.0, -111.0):
        for z in (33.7, 44.3):
            b.box([x, (y + CELLAR_TOP) / 2.0, z], [1.0, CELLAR_TOP - y, 1.0], CEDAR_DARK)
        b.box([x, CELLAR_TOP - 0.5, 39.0], [1.0, 1.0, 11.6], CEDAR_DARK)
        hung_lamp(b, x + 3.4, 39.0, CELLAR_TOP, 1.4)
    for z in (50.0, 58.0, 66.0):
        for x in (-123.3, -112.7):
            b.box([x, (y + CELLAR_TOP) / 2.0, z], [1.0, CELLAR_TOP - y, 1.0], CEDAR_DARK)
        b.box([-118.0, CELLAR_TOP - 0.5, z], [11.6, 1.0, 1.0], CEDAR_DARK)
        hung_lamp(b, -118.0, z - 3.4, CELLAR_TOP, 1.4)
    set_out(b, y, [("sake_barrel", -122.0, 35.0, 0), ("chochin", -113.8, 53.0, 0), ("rice_bale", -121.4, 62.0, 1)])


def _south_tunnel(b: ArenaArea) -> None:
    """Boiler room to gorge, coming out under the red bridge."""
    boards(b, rect(-7.9, 5.9, 40.1, 49.9), CELLAR, "#7a5a42")
    for z, low, top in ((41.4, CELLAR, -3.0), (47.6, CELLAR, -3.0), (55.4, -17.6, -5.0), (63.4, -21.8, -8.0), (71.4, GORGE, -12.0)):
        for x in (-7.5, 5.5):
            b.box([x, (low + top) / 2.0, z], [0.9, top - low, 0.9], CEDAR_DARK)
        b.box([-1.0, top - 0.45, z], [13.6, 0.9, 0.9], CEDAR_DARK)
    for z, top in ((44.6, -3.0), (52.0, -5.0), (59.6, -8.0), (68.0, -12.0)):
        hung_lamp(b, -1.0, z, top, 0.8)
    set_out(b, CELLAR, [("chochin", -6.2, 44.4, 0)])
    set_out(b, GORGE, [("sake_barrel", 4.0, 70.0, 0)])


# ================================================================ the gardens (the second floor's)
def stepping(b, rng: random.Random, pts: Sequence[Tuple[float, float]], y: float, w: float = 2.5, gap: float = 3.3,
             tones: Sequence[str] = ("#a8acb8", "#989caa", "#b4b6c0")) -> None:
    """A path of flat stones let into the moss."""
    for (xa, za), (xc, zc) in zip(pts, pts[1:]):
        n = max(1, int(round(math.hypot(xc - xa, zc - za) / gap)))
        for k in range(n):
            u = (k + 0.5) / n
            x, z = xa + (xc - xa) * u + rng.uniform(-0.35, 0.35), za + (zc - za) * u + rng.uniform(-0.35, 0.35)
            b.box([x, y + 0.07, z], [w * rng.uniform(0.8, 1.15), 0.14 + rng.uniform(0.0, 0.05), w * rng.uniform(0.75, 1.05)], rng.choice(list(tones)),
                  r=[0.0, rng.uniform(-0.5, 0.5), 0.0], collide=False)


def mound(layer: Layer, x: float, z: float, w: float, d: float, top: float, colour: str, steps: int = 2) -> None:
    """A low hill of moss, in studded steps."""
    for i in range(steps - 1, -1, -1):
        s = i * min(w, d) * 0.18
        layer.lay(rect(x - w / 2.0 + s, x + w / 2.0 - s, z - d / 2.0 + s, z + d / 2.0 - s), top + 0.7 * (i + 1), colour if i % 2 else MOSS_LIGHT, studs=True, material="grass")


def stones(b, rng: random.Random, x: float, z: float, y: float, sizes: Sequence[float], spread: float = 2.6, colour: str = STONE_DARK) -> None:
    for i, s in enumerate(sizes):
        a = i * 2.3 + x
        boulder(b, x + math.cos(a) * spread * (i > 0), z + math.sin(a) * spread * (i > 0), y - 0.2, s, colour if i % 2 else "#7c8292", seed=int(x * 3 + z + i))


def _pond(b: ArenaArea, garden: Layer, rng: random.Random) -> None:
    x0, x1, z0, z1 = POND
    bx(b, x0, x1, 11.0, 11.06, z0, z1, "#3a6a6a", collide=False)
    bx(b, x0, x1, 12.36, 12.46, z0, z1, "#2f9aa8", material="glass", alpha=0.66, collide=False)
    # its shore is not square: banks of moss stand in the corners
    for r in ((x0, -88.0, z0, -40.0), (x0, -93.0, -40.0, -36.0), (-60.0, x1, z0, -41.0), (x0, -91.0, -19.0, z1), (-60.0, x1, -18.0, z1), (-56.0, x1, -22.0, -18.0)):
        bx(b, r[0], r[1], 11.0, T1, r[2], r[3], MOSS, studs=True, material="grass")
    # an island with a pine a hundred and three years old, a bridge either side of it
    bx(b, -80.0, -69.0, 11.0, 13.3, -36.0, -26.0, MOSS_LIGHT, studs=True, material="grass")
    bx(b, -78.0, -71.0, 13.3, 14.2, -34.4, -30.0, MOSS, studs=True, material="grass")
    cloud_pine(b, -76.0, -32.4, 14.2, 1.15)
    for za, zc in ((z1, -26.0), (-36.0, z0)):
        n = 6
        for i in range(n):
            u0, u1 = za + (zc - za) * i / n, za + (zc - za) * (i + 1) / n
            h = T1 + 0.2 + 1.6 * math.sin(math.pi * (i + 0.5) / n)
            bx(b, -77.6, -71.6, h - 0.7, h, *sorted((u0, u1)), VERMILION if i % 2 == 0 else "#c83a24")
            for x in (-77.4, -71.8):
                bx(b, x - 0.2, x + 0.2, h, h + 2.4, *sorted((u0, u1)), VERMILION)
    for k in range(6):                                   # stepping stones to the tea house
        b.cyl([-81.8 - k * 3.1, 11.9, -30.4 + math.sin(k * 1.5) * 1.6], [3.0, 1.9, 3.0], STONE)
    stones(b, rng, -95.0, -26.0, T1 - 1.6, (3.4, 2.2))
    stones(b, rng, -53.6, -34.0, T1 - 1.4, (3.0, 2.4, 1.8))
    stones(b, rng, -66.0, -42.6, T1 - 1.8, (2.8,))
    for x, z in ((-62.0, -24.0), (-86.0, -21.6), (-64.6, -37.0), (-84.0, -37.4)):   # lily pads
        for k in range(4):
            b.cyl([x + math.cos(k * 1.7) * 1.7, 12.5, z + math.sin(k * 1.7) * 1.4], [1.7, 0.08, 1.7], "#4a9a4a", collide=False)
        b.sphere([x, 12.76, z], [0.8, 0.6, 0.8], "#f4a8c0", collide=False)
    # the deer-scarer's basin (its pipe is a rig)
    b.box([-46.3, T1 + 0.4, -25.6], [2.4, 0.8, 2.4], STONE_DARK)
    b.cyl([-46.3, T1 + 0.83, -25.6], [1.8, 0.08, 1.8], WATER, collide=False)
    for z in (-26.6, -24.6):
        b.box([-49.0, T1 + 1.3, z], [0.4, 2.6, 0.4], CEDAR_DARK)


def _well(b: ArenaArea) -> None:
    """The old well: a way down for anybody small enough to be brave."""
    outer = rect(WELL[0] - 1.2, WELL[1] + 1.2, WELL[2] - 1.2, WELL[3] + 1.2)
    for r in carve(outer, [WELL]):
        bx(b, r[0], r[1], T1 - 0.6, T1 + 2.3, r[2], r[3], STONE)
        bx(b, r[0], r[1], T1 + 2.3, T1 + 2.6, r[2], r[3], STONE_LIGHT)
    cx, cz = (WELL[0] + WELL[1]) / 2.0, (WELL[2] + WELL[3]) / 2.0
    for x in (outer[0] + 0.6, outer[1] - 0.6):
        b.box([x, T1 + 7.3, cz], [0.7, 9.4, 0.7], CEDAR_DARK)
    b.box([cx, T1 + 11.0, cz], [9.4, 0.6, 0.6], CEDAR_DARK)
    tile_roof(b, rect(outer[0] - 1.0, outer[1] + 1.0, outer[2] - 1.0, outer[3] + 1.0), T1 + 12.0, 2, 0.8, (0.0, 2.6), "NS", ridge="x")
    b.cyl([cx, T1 + 10.4, cz], [1.6, 0.6, 1.6], CEDAR, collide=False)
    b.box([cx, T1 + 9.0, cz], [0.1, 2.6, 0.1], STRAW, collide=False)
    b.cyl([cx, T1 + 7.3, cz], [1.2, 1.0, 1.2], HINOKI, collide=False)
    lettering(b, cx, T1 + 1.3, outer[3] + 0.02, 6.6, 1.3, "NO COINS. NO WISHES. NO JUMPING.", "z+", "#4a4e58", "#f4f0e4")


def _raked(b: ArenaArea, garden: Layer, rng: random.Random) -> None:
    """The raked garden: fifteen stones, never more than fourteen to be seen."""
    x0, x1, z0, z1 = RAKED
    garden.reserve(rect(x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 1.0))
    slab(b, RAKED, T1 - 0.1, 0.5, GRAVEL)
    for r in carve(rect(x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 1.0), [RAKED]):
        bx(b, r[0], r[1], T1 - 0.6, T1 + 0.2, r[2], r[3], STONE_DARK)
    tiled(b, RAKED, T1 - 0.1, GRAVEL, "yk_gravel", 8.0)
    for x, z, w in ((-20.0, -20.0, 12.0), (-8.0, -34.0, 13.0), (-21.6, -46.0, 11.0), (0.6, -18.0, 9.6), (0.0, -49.4, 10.0)):
        disc = b.cyl([x, T1 - 0.02, z], [w, 0.12, w], GRAVEL, collide=False, decal="yk_rings")
        disc["dw"] = 1
        b.cyl([x, T1 + 0.05, z], [w * 0.42, 0.2, w * 0.38], MOSS, collide=False, material="grass")
        stones(b, rng, x, z, T1, (w * 0.22, w * 0.16, w * 0.12), w * 0.15)
    set_out(b, T1 - 0.1, [("broom", -26.0, -10.4, 0), ("stone_lantern", 3.8, -54.0, 0), ("stone_lantern", -26.0, -53.6, 0)])


def _great_maple(b: ArenaArea, garden: Layer, rng: random.Random) -> None:
    """The great maple, older than the inn, on its mound behind the house."""
    x, z = BIG_MAPLE
    garden.lay(rect(x - 6.0, x + 6.0, z - 6.0, z + 6.0), T1 + 1.9, MOSS_LIGHT, studs=True, material="grass")
    garden.lay(rect(x - 9.0, x + 9.0, z - 9.0, z + 9.0), T1 + 1.0, MOSS, studs=True, material="grass")
    y = T1 + 1.9
    b.box([x, y + 7.0, z], [4.4, 14.0, 4.4], BARK)
    b.box([x, y + 1.0, z], [6.4, 2.0, 6.0], "#6a4a38")
    for dx, dz, rz, rx in ((6.0, 0.0, -0.75, 0.0), (-6.0, 1.0, 0.75, 0.0), (0.0, -6.0, 0.0, -0.75), (1.0, 6.0, 0.0, 0.75)):
        b.box([x + dx * 0.72, y + 15.6, z + dz * 0.72], [2.0, 12.0, 2.0], BARK, r=[rx, 0.0, rz], collide=False)
    for dx, dy, dz, w, h, d in ((0.0, 23.0, 0.0, 20.0, 5.0, 19.0), (8.4, 19.0, 2.0, 12.0, 3.8, 13.0), (-8.0, 19.6, -2.0, 12.0, 4.0, 13.0), (1.0, 19.0, -9.4, 14.0, 3.6, 9.0), (0.0, 18.6, 9.0, 13.0, 3.4, 9.0),
                                (1.0, 27.4, -1.0, 13.0, 4.0, 13.0), (-3.0, 30.6, 1.0, 7.0, 3.0, 7.0)):
        bx(b, x + dx - w / 2.0, x + dx + w / 2.0, y + dy - h / 2.0, y + dy + h / 2.0, z + dz - d / 2.0, z + dz + d / 2.0, rng.choice(MAPLES), wrap=True, collide=False, decal="yk_leaves")
        for _ in range(3):
            s = rng.uniform(3.0, 5.4)
            u, v = rng.uniform(-w / 2.0, w / 2.0), rng.uniform(-d / 2.0, d / 2.0)
            b.box([x + dx + u, y + dy - h / 2.0 + rng.uniform(-0.6, 0.6), z + dz + v], [s, 1.8, s], rng.choice(MAPLES), collide=False, decal="yk_leaves")["dw"] = 1
    # fallen leaves, a rope round it to say it is holy, and lanterns in it
    for _ in range(30):
        a, d = rng.uniform(0.0, math.tau), rng.uniform(4.0, 15.0)
        u, v = x + math.sin(a) * d, z + math.cos(a) * d
        top = T1 + (1.9 if abs(u - x) < 6.0 and abs(v - z) < 6.0 else 1.0 if abs(u - x) < 9.0 and abs(v - z) < 9.0 else 0.0)
        if 20.0 < u < 52.0 and v < -6.0:
            b.box([u, top + 0.05, v], [1.2, 0.08, 0.9], rng.choice(MAPLES), r=[0.0, a, 0.0], collide=False)
    for r in ((x - 2.5, x + 2.5, z + 2.2, z + 2.6), (x - 2.5, x + 2.5, z - 2.6, z - 2.2), (x - 2.6, x - 2.2, z - 2.2, z + 2.2), (x + 2.2, x + 2.6, z - 2.2, z + 2.2)):
        bx(b, r[0], r[1], y + 6.4, y + 7.2, r[2], r[3], STRAW, decal="yk_rope", wrap=True)
    for dx in (-1.4, 0.0, 1.4):
        bx(b, x + dx - 0.35, x + dx + 0.35, y + 4.8, y + 6.4, z + 2.35, z + 2.45, "#ffffff", collide=False)
    set_out(b, T1 + 1.0, [("fox_statue", x - 7.6, z + 7.4, 0), ("fox_statue", x + 7.6, z + 7.4, 0), ("umbrella", x + 7.4, z - 7.4, 0)])


def _tea_house(b: ArenaArea) -> None:
    """A tea house four and a half mats across, with a thatched hat on."""
    x0, x1, z0, z1 = TEA
    y = T1 + 1.0
    slab(b, TEA, y, 1.6, CEDAR_DARK)
    boards(b, rect(x0 + 0.1, x1 - 0.1, z0 + 0.1, z1 - 0.1), y, CEDAR_RED)
    tatami(b, rect(x0 + 3.0, x1 - 5.0, z0 + 3.0, z1 - 4.0), y + 0.02)
    slab(b, rect(-120.0, -114.0, z1, z1 + 1.8), T1 + 0.5, 1.1, STONE)
    slab(b, rect(x1, x1 + 1.8, -38.0, -32.0), T1 + 0.5, 1.1, STONE)
    top = y + 9.4
    for x in (x0 + 1.0, x1 - 1.0):
        for z in (z0 + 1.0, (z0 + z1) / 2.0, z1 - 1.0):
            b.box([x, (y + top) / 2.0, z], [0.9, top - y, 0.9], CEDAR)
    house_wall(b, "x", z0 + 1.0, x0 + 1.5, x1 - 1.5, y, top, -1, "#d8b07a", 0.6, paper=[(-122.0, -112.0, y + 3.0, y + 7.6)])
    house_wall(b, "z", x0 + 1.0, z0 + 1.5, z1 - 1.5, y, top, -1, "#d8b07a", 0.6, paper=[(-41.0, -37.0, y + 0.4, y + 3.0)], opens=[(-34.0, -28.0, y + 2.6, y + 7.4)])
    for i in range(5):                                   # thatch, a hand deep at the eaves
        bx(b, x0 - 2.4 + i * 2.5, x1 + 2.4 - i * 2.5, top + i * 1.5, top + 1.5 + i * 1.5, z0 - 2.4 + i * 2.3, z1 + 2.4 - i * 2.3, ("#c8a45a", "#b8944c")[i % 2], decal="straw", wrap=True)
    bx(b, x0 + 9.0, x1 - 9.0, top + 7.5, top + 8.6, -37.0, -33.0, CEDAR_DARK)
    stamp(b, alcove("yk_scroll_ring", 6.4), -117.0, z0 + 1.35, y + 0.02)
    cx, cz = -118.4, -34.0
    bx(b, cx - 1.6, cx + 1.6, y + 0.02, y + 0.3, cz - 1.6, cz + 1.6, LACQUER)
    b.box([cx, y + 0.4, cz], [2.4, 0.2, 2.4], "#c8c0b4")
    b.box([cx, y + 0.55, cz], [1.0, 0.24, 0.8], "#ff7a2a", material="neon", collide=False)
    set_out(b, y, [("kettle", cx, cz, 0, 0.62), ("teacups", -113.8, -37.0, 0), ("ladle_rack", -124.6, -30.0, 1), ("cushions", -122.8, -40.0, 0), ("bonsai", -115.0, -43.0, 0, 0.72), ("andon", -108.6, -27.2, 0),
                   ("fan_stand", -110.0, -42.6, 0)])
    lettering(b, x1, y + 8.2, -35.0, 7.0, 1.4, "TEA. NO TALKING.", "x+")
    hung_lamp(b, -114.0, -33.0, top, 1.6)


def _flume(b: ArenaArea) -> None:
    """The aqueduct: a cedar trough on trestles, from the terrace to the top
    of the water wheel."""
    x0, x1 = 99.3, 102.7
    for a, c, low in ((-62.0, -30.0, 21.8), (-30.0, 0.0, 21.4), (0.0, 7.0, 21.0)):
        bx(b, x0, x1, low, low + 0.5, a, c, CEDAR)
        for x in (x0 + 0.25, x1 - 0.25):
            bx(b, x - 0.25, x + 0.25, low + 0.5, low + 2.0, a, c, CEDAR_RED)
        bx(b, x0 + 0.5, x1 - 0.5, low + 1.3, low + 1.4, a, c, WATER, material="glass", alpha=0.8, collide=False)
    bx(b, x0 - 0.6, x1 + 0.6, 21.4, 24.6, -63.4, -61.4, STONE_DARK)
    for z in (-52.0, -41.0, -30.0, -19.0, -8.0):
        low = 21.8 if z < -30.0 else 21.4
        for x in (x0 + 0.1, x1 - 0.1):
            b.box([x, (T1 + low) / 2.0, z], [0.8, low - T1, 0.8], CEDAR_DARK)
        bx(b, x0 - 0.3, x1 + 0.3, T1 + 5.8, T1 + 6.5, z - 0.3, z + 0.3, CEDAR_DARK, collide=False)


def _mound_of_tools(b: ArenaArea, garden: Layer) -> None:
    """Where the inn thanks what it has worn out: a grave for brushes, a block
    of bean curd for broken needles to rest in."""
    x, z = 118.0, -24.0
    garden.lay(rect(x - 7.0, x + 7.0, z - 6.0, z + 6.0), T1 + 2.4, MOSS_LIGHT, studs=True, material="grass")
    garden.lay(rect(x - 10.0, x + 10.0, z - 9.0, z + 9.0), T1 + 1.2, MOSS, studs=True, material="grass")
    y = T1 + 2.4
    # the brush
    b.box([x - 3.6, y + 0.8, z - 2.6], [3.4, 1.6, 3.0], STONE_DARK)
    b.cyl([x - 3.6, y + 7.4, z - 2.6], [1.2, 7.0, 1.2], BAMBOO)
    b.cyl([x - 3.6, y + 3.6, z - 2.6], [1.5, 0.8, 1.5], INK)
    b.cone([x - 3.6, y + 2.4, z - 2.6], [1.6, 2.0, 1.6], "#f0e8d8", r=[math.pi, 0.0, 0.0], collide=False)
    # the bean curd, bristling
    b.box([x + 2.6, y + 0.5, z - 1.4], [6.0, 1.0, 4.6], STONE_DARK)
    b.box([x + 2.6, y + 2.2, z - 1.4], [4.8, 2.4, 3.6], "#fbf6ea")
    for k in range(13):
        a, d = k * 2.4, 0.5 + (k % 5) * 0.36
        b.box([x + 2.6 + math.cos(a) * d, y + 4.4, z - 1.4 + math.sin(a) * d * 0.8], [0.09, 2.2, 0.09], ("#dfe6ee", "#f0a0b0", "#dfe6ee")[k % 3], r=[math.sin(a) * 0.3, 0.0, -math.cos(a) * 0.3], collide=False, material="metal")
        b.sphere([x + 2.6 + math.cos(a) * (d + 0.32), y + 5.4, z - 1.4 + math.sin(a) * (d * 0.8 + 0.3)], [0.26, 0.26, 0.26], (VERMILION, GOLD, TEAL)[k % 3], collide=False)
    # a comb, a pair of scissors
    b.box([x - 0.2, y + 2.6, z - 5.0], [5.0, 1.4, 0.7], CEDAR_RED)
    for k in range(9):
        b.box([x - 2.4 + k * 0.55, y + 1.0, z - 5.0], [0.24, 2.0, 0.5], CEDAR_RED)
    lettering(b, x, T1 + 1.8, z + 6.02, 10.0, 1.2, "THANK YOU. REST NOW.", "z+", "#4a4e58", "#f4f0e4")
    set_out(b, y, [("stone_lantern", x - 5.4, z + 4.0, 0), ("stone_lantern", x + 5.4, z + 4.0, 0), ("sandals", x - 1.4, z + 3.0, 0), ("umbrella", x + 5.4, z - 4.4, 0)])
    set_out(b, T1 + 1.2, [("broom", x - 8.4, z + 6.6, 0), ("sake_set", x + 1.6, z + 7.6, 0), ("tubs", x + 8.4, z + 6.8, 0)])


def _gardens(b: ArenaArea, layers: Dict[str, Layer], rng: random.Random) -> None:
    garden = layers["garden"]
    _pond(b, garden, rng)
    _well(b)
    _raked(b, garden, rng)
    _great_maple(b, garden, rng)
    _tea_house(b)
    _flume(b)
    _mound_of_tools(b, garden)
    # the veranda along the back of the houses
    garden.reserve(rect(-44.0, 44.0, -5.0, 0.0))
    slab(b, rect(-44.0, 44.0, -5.0, 0.0), T1 + 0.9, 1.5, CEDAR)
    boards(b, rect(-44.0, 44.0, -5.0, 0.0), T1 + 0.9, CEDAR_RED)
    for x in (-82.0, 50.0):
        slab(b, rect(x, x + 12.0, -3.0, 0.0), T1 + 0.5, 1.1, STONE)
    # moss in low hills, azaleas clipped round, maples and pines
    for x, z, w, d in ((-112.0, -14.0, 14.0, 10.0), (-112.0, -54.0, 18.0, 9.0), (-60.0, -54.0, 12.0, 9.0), (-46.0, -36.0, 7.0, 7.0), (44.0, -52.0, 12.0, 9.0), (84.0, -14.0, 16.0, 9.0), (124.0, -46.0, 8.0, 12.0), (-88.0, -54.0, 14.0, 9.0),
                       (26.0, -54.0, 9.0, 9.0)):
        mound(garden, x, z, w, d, T1, MOSS)
    for x, z, s, c in ((-112.0, -14.0, 1.2, "#e8452a"), (-112.0, -55.0, 1.3, "#f4b03a"), (-88.0, -55.0, 1.15, "#f07a2a"), (-60.0, -55.0, 1.2, "#e8452a"), (84.0, -14.0, 1.15, "#f07a2a"), (44.0, -53.0, 1.2, "#f4b03a"), (126.0, -47.0, 1.1, "#e8452a"),
                       (112.0, -6.0, 1.0, "#f4b03a")):
        maple(b, x, z, T1 + (1.4 if (x, z) != (112.0, -6.0) else 0.0), s, rng, c)
    for x, z, w, c in ((-104.0, -8.0, 4.4, "#3f9a4a"), (-99.6, -10.4, 3.4, "#d84a7a"), (-88.0, -8.6, 4.6, "#3f9a4a"), (-64.0, -9.0, 4.0, "#d84a7a"), (-58.0, -8.4, 4.8, "#3f9a4a"), (-50.0, -8.0, 3.6, "#e8708a"), (-31.4, -30.0, 3.4, "#3f9a4a"),
                       (-31.6, -38.0, 4.0, "#d84a7a"), (-48.0, -50.0, 4.6, "#3f9a4a"), (22.6, -8.6, 3.6, "#d84a7a"), (49.4, -10.0, 4.0, "#3f9a4a"), (50.0, -30.0, 4.4, "#d84a7a"), (62.0, -12.0, 4.0, "#3f9a4a"), (92.0, -10.0, 4.6, "#d84a7a"),
                       (105.6, -36.0, 3.8, "#3f9a4a"), (96.8, -58.6, 4.2, "#d84a7a"), (-128.8, -16.0, 4.0, "#3f9a4a"), (-104.0, -50.0, 4.0, "#d84a7a"), (-72.0, -53.6, 4.2, "#3f9a4a"), (-27.6, -59.4, 3.4, "#d84a7a"), (7.8, -59.0, 3.4, "#3f9a4a")):
        shrub(b, x, z, T1, w, c)
    cloud_pine(b, -101.6, -20.0, T1, 1.1, -1.0)
    cloud_pine(b, 96.6, -20.0, T1, 1.0)
    # ways across the moss
    for pts in (((-126.0, -2.0), (-126.0, -18.0), (-117.0, -21.0)), ((-104.4, -35.0), (-99.6, -31.0)), ((-76.0, -4.0), (-74.6, -13.0)), ((-74.6, -47.0), (-74.6, -57.0), (-39.0, -58.0)), ((-39.0, -7.0), (-39.0, -10.0)),
                ((-36.0, -12.0), (-32.0, -24.0), (-37.0, -42.0)), ((0.0, -6.0), (0.0, -7.6)), ((24.0, -6.0), (23.0, -32.0), (30.0, -46.0), (14.0, -58.0)), ((56.0, -4.0), (62.0, -8.0), (73.0, -22.0)), ((49.0, -30.6), (30.0, -33.0)),
                ((78.0, -20.0), (98.0, -6.0), (124.0, -5.0)), ((108.0, -8.0), (106.0, -36.0), (113.0, -40.0)), ((52.0, -30.6), (49.6, -16.0), (56.0, -5.0)), ((-117.0, -48.4), (-110.0, -59.0), (-76.0, -58.0))):
        stepping(b, rng, pts, T1)
    for x, z in ((-120.0, -6.0), (-104.6, -26.0), (-84.0, -10.0), (-66.0, -50.0), (-33.0, -41.0), (21.4, -20.0), (48.0, -22.0), (66.0, -18.0), (96.0, -28.0), (106.0, -14.0), (120.4, -40.0), (30.0, -58.0)):
        post_lamp(b, x, z, T1)
    set_out(b, T1, [("stone_lantern", -101.0, -44.0, 0), ("stone_lantern", -87.6, -12.0, 0), ("stone_lantern", -49.8, -21.6, 0), ("stone_lantern", 105.0, -46.0, 0),
                    ("chime_stand", -30.8, -14.0, 1), ("tanuki", 66.0, -8.4, 0), ("tanuki", -108.0, -21.4, 0),
                    ("fox_statue", -46.0, -45.6, 0), ("fox_statue", -32.0, -45.6, 0), ("bonsai", -40.4, -2.6, 0, 0.9), ("bonsai", -24.0, -3.8, 0, 0.9), ("sake_set", -10.6, -3.2, 0, 0.9), ("chime_stand", -31.0, -3.4, 0, 0.9), ("andon", -7.4, -3.2, 0, 0.9)])
    # the rock behind, the drop in front
    crags(b, rng, "x", -62.0, -131.0, 131.0, T1, T2 - 0.4, 1, keep=((-45.5, -32.5), (106.5, 119.5), (98.0, 104.0)), every=8.0, proud=1.5)
    fence(b, "x", -0.6, -120.6, -104.4, T1)
    fence(b, "x", -0.6, 92.4, 119.6, T1)
    for x0, x1 in ((-120.6, -104.2), (92.2, 119.6)):
        crags(b, rng, "x", 0.0, x0, x1, COURT, T1 - 0.6, 1, keep=((97.0, 105.0),), every=6.0, proud=1.0)


# ================================================================ the covered bridges
def _covered_bridges(b: ArenaArea) -> None:
    """From the third floor over the gardens to the terrace, with a branch to
    the upper floor of the storehouse."""
    def deck(area: Rect, axis: str, gaps: Dict[str, Sequence[Tuple[float, float]]], posts: Sequence[float], legs: Sequence[float]) -> None:
        x0, x1, z0, z1 = area
        slab(b, area, F3, 1.0, CEDAR)
        boards(b, area, F3, CEDAR_RED)
        lo, hi = (z0, z1) if axis == "z" else (x0, x1)
        edges = (x0 + 0.35, x1 - 0.35) if axis == "z" else (z0 + 0.35, z1 - 0.35)
        for side, at in zip(("lo", "hi"), edges):
            balustrade(b, axis, at, lo, hi, F3, every=5.0, gaps=gaps.get(side, ()))
            for u in posts:
                if not any(a - 0.4 < u < c + 0.4 for a, c in gaps.get(side, ())):
                    across(b, axis, at, u - 0.35, u + 0.35, F3, F3 + 9.4, 0.7, CEDAR)
            across(b, axis, at, lo, hi, F3 + 8.6, F3 + 9.4, 0.8, CEDAR_DARK)
            for u in legs:
                across(b, axis, at, u - 0.6, u + 0.6, T1 - 0.2, F3 - 1.0, 1.2, VERMILION)
                across(b, axis, at, u - 0.9, u + 0.9, T1 - 0.2, T1 + 0.9, 1.8, STONE_DARK)
        for u in legs:
            w = (edges[0], edges[1])
            across(b, "x" if axis == "z" else "z", u, w[0], w[1], F3 - 2.6, F3 - 1.8, 0.7, VERMILION)
        r = rect(x0 - 1.4, x1 + 1.4, z0, z1) if axis == "z" else rect(x0, x1, z0 - 1.4, z1 + 1.4)
        tile_roof(b, r, F3 + 9.4, 3, 0.9, (1.9, 0.0) if axis == "z" else (0.0, 1.9), "WE" if axis == "z" else "NS", ridge=axis)

    x0, x1, z0, z1 = WALKWAY
    deck(WALKWAY, "z", {"hi": [(LINK[2] - 0.1, LINK[3] + 0.1)]}, [-1.0, -8.0, -15.0, -22.0, -29.0, -35.4, -44.6, -51.0, -57.0], [-10.0, -24.0, -50.0, -59.6])
    deck(rect(x1, LINK[1], LINK[2], LINK[3]), "x", {}, [20.0, 27.0, 34.0, 41.0, 48.0], [29.0, 44.0])
    for z in (-5.0, -18.6, -32.0, -47.6, -58.0):
        hung_lamp(b, (x0 + x1) / 2.0, z, F3 + 9.4, 1.4, "#ffb04a")
    for x in (23.4, 37.4, 50.6):
        hung_lamp(b, x, (LINK[2] + LINK[3]) / 2.0, F3 + 9.4, 1.4, "#ffb04a")
    slab(b, rect(x0, x1, z0 - 1.6, z0), T2 + 0.5, 1.1, STONE)
    set_out(b, F3, [("umbrella", x0 + 2.4, -12.0, 0), ("chochin", x1 - 1.8, -26.0, 0), ("umbrella_blue", x1 - 2.4, -53.6, 0), ("bento_tower", x0 + 1.8, -41.0, 0), ("chime_stand", 31.0, LINK[2] + 1.6, 0), ("geta_rack", 47.0, LINK[3] - 1.6, 2)])


# ================================================================ the terrace above the gardens
MOON_BAMBOO = (-104.0, -84.0)                      # the stalk that is lit inside


def _workshop(b: ArenaArea, terrace: Layer) -> None:
    """The lantern workshop: one lantern in there is the size of a house."""
    x0, x1, z0, z1 = SHOP
    y, top = SF, 39.0
    terrace.reserve(SHOP)
    slab(b, SHOP, y, y - T2 + 0.6, STONE_DARK)
    ix0, ix1, iz0, iz1 = x0 + 1.0, x1 - 1.0, z0 + 1.0, z1 - 1.0
    boards(b, rect(ix0, ix1, iz0, iz1), y, "#a8724a")
    house_wall(b, "x", z1 - 0.5, ix0, ix1, y, top, 1, "#d8b07a", 1.0, doors=[(20.0, 40.0, 0.0, 37.0)], paper=[(7.0, 17.0, y + 3.0, y + 9.0), (43.0, 53.0, y + 3.0, y + 9.0)], posts=[5.6, 18.6, 41.4, 54.4], beams=[top - 0.5])
    house_wall(b, "x", z0 + 0.5, ix0, ix1, y, top, -1, "#d8b07a", 1.0, paper=[(8.0, 24.0, y + 3.0, y + 9.0), (36.0, 52.0, y + 3.0, y + 9.0)], posts=[5.6, 30.0, 54.4], beams=[top - 0.5])
    house_wall(b, "z", x0 + 0.5, z0, z1, y, top, -1, "#d8b07a", 1.0, doors=[(-91.0, -83.0, 0.0, y + 9.4)], posts=[-97.4, -93.0, -81.0, -74.6], beams=[top - 0.5])
    house_wall(b, "z", x1 - 0.5, z0, z1, y, top, 1, "#d8b07a", 1.0, doors=[(-91.0, -83.0, 0.0, y + 9.4)], posts=[-97.4, -93.0, -81.0, -74.6], beams=[top - 0.5])
    tile_roof(b, rect(x0 - 3.0, x1 + 3.0, z0 - 3.0, z1 + 3.0), top, 5, 1.5, (4.6, 3.0), "WENS", ridge="x")
    # the great lantern on its cradle, half its paper on
    cx, cz = 30.0, -87.0
    b.cyl([cx, y + 0.5, cz], [6.0, 1.0, 6.0], CEDAR_DARK)
    b.cyl([cx, y + 1.3, cz], [4.4, 0.6, 4.4], INK)
    for i, (h, w) in enumerate(((2.4, 7.6), (4.0, 9.4), (5.6, 10.0), (7.2, 9.4), (8.8, 7.6))):
        b.cyl([cx, y + h, cz], [w, 1.5, w], "#ff8a3a" if i != 3 else "#ffa85a", material="neon", decal="yk_ribs")["dw"] = 1
        b.cyl([cx, y + h + 0.8, cz], [w + 0.5, 0.18, w + 0.5], HINOKI)
    b.cyl([cx, y + 9.9, cz], [4.4, 0.6, 4.4], INK)
    flat(b, cx, y + 5.6, cz + 5.02, 5.0, 5.6, "#ff8a3a", "yk_crest", "z+", 0.2, collide=False)
    for sx in (-7.0, 7.0):                               # its scaffold
        for sz in (-5.0, 5.0):
            b.box([cx + sx, y + 4.5, cz + sz], [0.5, 9.0, 0.5], BAMBOO)
        b.box([cx + sx, y + 4.4, cz], [2.4, 0.3, 11.0], HINOKI)
        b.box([cx + sx, y + 9.0, cz], [0.5, 0.4, 11.0], BAMBOO, collide=False)
    # shelves of finished ones, benches of the rest
    for x, z, q in ((11.0, -96.2, 0), (49.0, -96.2, 0)):
        stamp(b, wood_shelf(9.0, 3, 2.6, 3.2), x, z, y, q)
        for k in range(9):
            if k % 4 != 3:
                place(b, "chochin" if k % 3 else "andon" if k < 6 else "chochin", x - 2.9 + (k % 3) * 2.9, z + 0.1, y + 0.3 + (k // 3) * 3.2)
    stamp(b, counter(9.0, 3.0, "#8a5a38"), 11.6, -78.2, y, 2)
    stamp(b, counter(9.0, 3.0, "#8a5a38"), 48.4, -78.2, y, 2)
    set_out(b, y, [("scrolls", 9.4, -78.2, 0, DESK_TOP), ("paint_can", 12.4, -78.2, 0, DESK_TOP), ("chochin", 14.6, -78.4, 0, DESK_TOP), ("crane", 50.0, -78.0, 2, DESK_TOP),
                   ("chochin", 19.6, -94.0, 0), ("chochin", 22.4, -96.0, 0), ("chochin", 52.6, -81.4, 0), ("umbrella", 8.0, -93.2, 0),
                   ("kite", 30.0, -96.4, 0), ("fan_stand", 26.0, -96.2, 0), ("step_ladder", 19.0, -88.6, 1), ("tea_chest", 17.4, -80.0, 0)])
    for x in (14.0, 46.0):
        hung_lamp(b, x, -87.0, top, 2.0, "#ff9a4a", 1.6)
    lettering(b, 30.0, y + 11.4, z1 + 0.02, 15.0, 1.6, "LANTERNS MADE, MENDED, CONSOLED", "z+")


def _bamboo(b: ArenaArea, terrace: Layer, rng: random.Random) -> None:
    """The bamboo: a grove with lanes a body wide enough for two through it."""
    lanes = [(-126.0, -66.0, -126.0, -98.0), (-126.0, -96.0, -48.0, -96.0), (-126.0, -68.0, -48.0, -68.0), (-88.0, -68.0, -88.0, -96.0), (-64.0, -68.0, -64.0, -96.0), (-126.0, -82.0, -46.0, -82.0)]

    def near(x: float, z: float) -> bool:
        for xa, za, xc, zc in lanes:
            if min(xa, xc) - 4.2 < x < max(xa, xc) + 4.2 and min(za, zc) - 4.2 < z < max(za, zc) + 4.2:
                return True
        return math.hypot(x - MOON_BAMBOO[0], z - MOON_BAMBOO[1]) < 7.0

    placed: List[Tuple[float, float]] = []
    for _ in range(2600):
        x, z = rng.uniform(-130.0, -46.6), rng.uniform(-101.0, -63.2)
        if near(x, z) or any(math.hypot(x - a, z - c) < 2.5 for a, c in placed):
            continue
        placed.append((x, z))
        bamboo(b, x, z, T2, rng.uniform(15.0, 23.0), rng)
        if len(placed) >= 112:
            break
    # the stalk with the light in it, and who lives there (they are three inches high)
    x, z = MOON_BAMBOO
    terrace.lay(rect(x - 3.4, x + 3.4, z - 3.4, z + 3.4), T2 + 0.7, MOSS_LIGHT, studs=True, material="grass")
    y = T2 + 0.7
    b.cyl([x, y + 1.6, z], [2.6, 3.2, 2.6], BAMBOO, decal="yk_bamboo")["dw"] = 1
    b.cyl([x, y + 3.3, z], [2.9, 0.3, 2.9], "#d8e89a")
    b.cyl([x, y + 5.2, z], [2.5, 3.5, 2.5], "#ffe27a", material="neon", alpha=0.5, collide=False)
    b.box([x, y + 3.9, z], [0.8, 0.9, 0.6], "#e85a8a", collide=False)
    b.box([x, y + 4.55, z], [0.5, 0.5, 0.46], "#f6e0c0", collide=False)
    b.box([x, y + 4.72, z - 0.06], [0.6, 0.3, 0.5], INK, collide=False)
    b.cyl([x, y + 7.1, z], [2.9, 0.3, 2.9], "#d8e89a", collide=False)
    b.cyl([x, y + 15.0, z], [2.5, 15.6, 2.5], BAMBOO, decal="yk_bamboo", collide=False)["dw"] = 1
    for k in range(5):
        a = k * 1.26
        b.box([x + math.cos(a) * 2.6, y + 21.0 - (k % 2) * 3.0, z + math.sin(a) * 2.6], [5.4, 1.0, 1.8], "#98cc5e", r=[0.0, -a, 0.3], collide=False)
    pool(b, x, z, y, 13.0, "#ffe27a", 0.2)
    for xx, zz in ((-126.0, -74.0), (-107.0, -68.0), (-88.0, -89.0), (-76.0, -82.0), (-64.0, -75.0), (-52.0, -96.0), (-108.0, -96.0), (-126.0, -92.0)):
        post_lamp(b, xx + 3.4, zz + 0.0, T2, 6.0)
    set_out(b, T2, [("stone_lantern", -91.6, -78.0, 0), ("stone_lantern", -60.6, -86.0, 0), ("tanuki", -128.6, -80.0, 1), ("rice_bale", -122.0, -86.0, 1), ("sandals", -100.0, -82.0, 1),
                    ("fox_statue", -48.0, -78.4, 1), ("fox_statue", -48.0, -86.0, 1)])


GATES: List[Tuple[str, float, float, float]] = []      # the hundred: (which way the path runs, x, z, y)


def _hundred_gates(b: ArenaArea, layers: Dict[str, Layer]) -> None:
    """A hundred little gates, from the gardens to the shrine door.  (Count
    them.  Most people make it ninety-nine.)"""
    terrace = layers["terrace"]
    terrace.lay(rect(-43.6, -34.4, -102.0, -62.0), T2 + 0.06, PATH, studs=True)
    spots: List[Tuple[str, float, float, float]] = []

    def climb(axis: str, a: float, c: float, across_at: float, ya: float, yc: float, n: int) -> None:
        for k in range(n):
            u = (k + 0.5) / n
            at = a + (c - a) * u
            steps = max(1, int(math.ceil(abs(yc - ya) / 1.05 - 1e-6)))
            y = ya + (yc - ya) * math.ceil(u * steps - 1e-6) / steps if yc != ya else ya
            spots.append((axis, at if axis == "x" else across_at, across_at if axis == "x" else at, y))

    climb("z", GATE_STEPS[3] - 0.6, GATE_STEPS[2], -39.0, T1, T2, 13)
    climb("z", -63.4, -100.4, -39.0, T2 + 0.06, T2 + 0.06, 24)
    climb("x", LEG1[1], LEG1[0], -107.0, T2, LEVEL_A, 25)
    climb("x", LEG2[0], LEG2[1], -117.0, LEVEL_A, LEVEL_B, 19)
    climb("x", LEG3[1], LEG3[0], -128.0, LEVEL_B, SHRINE, 18)
    GATES[:] = spots
    for i, (axis, x, z, y) in enumerate(spots):
        gate(b, axis, x, z, y, 9.0 if axis == "z" else 9.2, 10.4, 0.62, VERMILION if i % 7 else "#f0602a", feet=False)
    # the hundredth, which is not little
    gate(b, "x", -82.4, -128.0, SHRINE, 12.6, 15.0, 1.3)
    flat(b, -81.62, SHRINE + 13.9, -128.0, 3.0, 2.8, GOLD, "yk_crest", "x+", 0.3)
    lettering(b, -39.0, T1 + 9.0, GATE_STEPS[3] - 0.24, 3.0, 1.3, "No. 1", "z+")
    for x, z, y in ((-32.6, -46.0, T1), (-45.6, -46.0, T1), (-32.4, -64.0, T2), (-32.4, -100.0, T2), (-46.4, -100.0, T2), (-92.6, -103.6, LEVEL_A), (-92.6, -120.4, LEVEL_A), (-45.4, -113.4, LEVEL_B), (-47.0, -132.6, LEVEL_B)):
        post_lamp(b, x, z, y, 6.0)
    for axis, at, lo, hi, y in (("x", LAND_A[3] - 0.4, LAND_A[0], LAND_A[1], LEVEL_A), ("x", LAND_B[3] - 0.4, LAND_B[0], LAND_B[1], LEVEL_B), ("z", LAND_B[1] - 0.4, -124.0, -112.4, LEVEL_B)):
        balustrade(b, axis, at, lo, hi, y, every=4.0)
    set_out(b, LEVEL_A, [("stone_lantern", -91.0, -111.0, 0), ("fox_statue", -86.0, -104.6, 0)])
    set_out(b, LEVEL_B, [("stone_lantern", -46.8, -120.0, 0), ("fox_statue", -54.0, -114.4, 0)])
    set_out(b, T2, [("fox_statue", -30.0, -104.4, 3), ("fox_statue", -30.0, -110.4, 3), ("stone_lantern", -20.0, -104.6, 0)])


def _shrine(b: ArenaArea, shrine: Layer, rng: random.Random) -> None:
    y = SHRINE
    # the hall
    hx0, hx1, hz0, hz1 = -113.0, -93.0, -144.6, -130.0
    shrine.reserve(rect(hx0 - 2.0, hx1 + 2.0, hz0, hz1 + 4.0))
    slab(b, rect(hx0 - 2.0, hx1 + 2.0, hz0, hz1 + 4.0), y + 1.6, 2.2, STONE)
    for i in range(2):
        slab(b, rect(-108.0, -98.0, hz1 + 4.0 + i * 1.4, hz1 + 5.4 + i * 1.4), y + 1.0 - i * 0.6, 1.6, STONE_LIGHT)
    fy, top = y + 1.6, y + 12.6
    boards(b, rect(hx0, hx1, hz0 + 0.5, hz1), fy, CEDAR_RED)
    for x in (hx0 + 0.6, -106.6, -99.4, hx1 - 0.6):
        for z in (hz1 - 0.6, hz1 + 3.2):
            b.box([x, (fy + top) / 2.0, z], [1.1, top - fy, 1.1], VERMILION)
    house_wall(b, "x", hz0 + 1.0, hx0 + 0.8, hx1 - 0.8, fy, top, -1, PLASTER, 0.7, timber=VERMILION, posts=[-109.0, -97.0])
    for x, out in ((hx0 + 0.6, -1), (hx1 - 0.6, 1)):
        house_wall(b, "z", x, hz0 + 0.65, hz1 - 1.1, fy, top, out, PLASTER, 0.7, timber=VERMILION, paper=[(hz0 + 4.0, hz1 - 4.0, fy + 3.0, fy + 8.0)])
    tile_roof(b, rect(hx0 - 4.0, hx1 + 4.0, hz0 - 1.0, hz1 + 7.0), top, 5, 1.6, (3.6, 3.8), "WENS", ridge="x", colour="#1f7a78", edge="#46b0a4")
    for x in (hx0 + 2.0, hx1 - 2.0):                      # crossed finials
        b.box([x, top + 11.4, -136.0], [0.7, 6.0, 0.7], GOLD, r=[0.5, 0.0, 0.0], collide=False, material="metal")
        b.box([x, top + 11.4, -136.0], [0.7, 6.0, 0.7], GOLD, r=[-0.5, 0.0, 0.0], collide=False, material="metal")
    # the rope, the bell to wake whoever lives here, the box for a coin
    bx(b, -106.0, -100.0, top - 3.0, top - 1.6, hz1 + 3.0, hz1 + 4.2, STRAW, decal="yk_rope", wrap=True, collide=False)
    for x in (-105.0, -103.0, -101.0):
        bx(b, x - 0.4, x + 0.4, top - 4.6, top - 2.9, hz1 + 3.7, hz1 + 3.8, "#ffffff", collide=False)
    b.sphere([-103.0, top - 4.0, hz1 + 0.6], [1.6, 1.5, 1.6], GOLD, material="metal", collide=False)
    b.box([-103.0, top - 1.8, hz1 + 0.6], [0.3, 3.4, 0.3], CEDAR_DARK, collide=False)
    b.box([-103.0, fy + 1.2, hz1 - 1.6], [5.0, 2.4, 2.4], CEDAR)
    for k in range(7):
        b.box([-105.0 + k * 0.67, fy + 2.46, hz1 - 1.6], [0.2, 0.14, 2.2], CEDAR_DARK, collide=False)
    stamp(b, stand(3.0, 5.0, VERMILION), -103.0, hz0 + 4.0, fy)
    b.add("disc", [-103.0, fy + 5.2, hz0 + 3.6], [3.6, 3.6, 0.5], "#dff4ff", material="neon")
    b.box([-103.0, fy + 3.3, hz0 + 3.6], [2.0, 0.6, 1.2], GOLD, material="metal")
    set_out(b, fy, [("daruma", -109.6, -141.4, 0), ("lucky_cat", -96.4, -141.4, 0), ("sake_barrel", -110.4, -133.4, 1), ("sake_barrel", -95.6, -133.4, 3), ("chochin", -107.0, -141.8, 0), ("chochin", -99.0, -141.8, 0),
                    ("andon", -111.0, -127.4, 0), ("andon", -95.0, -127.4, 0)])
    # the wishes, the water to wash your hands in, the way across the turf
    for x in (-88.6, -82.4):
        b.box([x, y + 3.6, -139.0], [0.6, 7.2, 0.6], CEDAR_DARK)
    flat(b, -85.5, y + 4.4, -139.1, 5.6, 4.0, CEDAR, "yk_wishes", "z+", 0.3)
    bx(b, -89.6, -81.4, y + 7.2, y + 7.8, -140.6, -137.4, ROOF)
    bx(b, -88.6, -82.4, y + 7.8, y + 8.3, -139.9, -138.1, ROOF_LIGHT)
    b.box([-120.0, y + 1.1, -111.0], [6.4, 2.2, 3.4], STONE)
    b.box([-120.0, y + 2.24, -111.0], [5.4, 0.1, 2.4], WATER, collide=False)
    for r in (rect(-93.0, -80.0, -133.0, -123.0), rect(-108.0, -98.0, -123.0, -103.0)):
        shrine.lay(r, y + 0.06, PATH, studs=True)
    set_out(b, y, [("ladle_rack", -115.0, -111.0, 1), ("stone_lantern", -110.0, -114.0, 0), ("stone_lantern", -110.0, -106.0, 0), ("stone_lantern", -96.6, -114.0, 0),
                    ("stone_lantern", -96.6, -106.0, 0), ("telescope", -103.0, -105.6, 0), ("bonsai", -129.0, -116.0, 0), ("tanuki", -83.0, -143.4, 0)])
    for x in (-109.6, -96.4):                             # two stone foxes, taller than you are (their heads are a rig: they watch)
        b.box([x, y + 1.0, -121.2], [3.4, 2.0, 4.6], STONE_DARK)
        b.box([x, y + 3.2, -121.8], [2.2, 2.6, 2.4], STONE_LIGHT)
        b.box([x, y + 4.0, -120.7], [1.8, 1.9, 1.4], STONE_LIGHT)
        for s in (-0.6, 0.6):
            b.box([x + s, y + 2.9, -119.9], [0.6, 1.8, 0.7], STONE_LIGHT)
        b.box([x, y + 4.2, -123.2], [1.0, 4.4, 0.8], STONE_LIGHT)
    fence(b, "x", -102.5, -132.0, -94.0, y)
    fence(b, "z", -94.4, -122.0, -103.0, y)
    fence(b, "x", -122.4, -94.0, -80.2, y)
    stamp(b, bench(7.0, VERMILION), -118.0, -105.0, y)
    for x, z in ((-124.0, -119.0), (-90.0, -124.4), (-84.6, -135.6)):
        post_lamp(b, x, z, y)
    maple(b, -127.0, -112.0, y, 1.1, rng, "#e8452a")
    cloud_pine(b, -88.4, -142.4, y, 0.9)


PAGODA = (-122.0, -133.0)


def _pagoda(b: ArenaArea, shrine: Layer) -> None:
    """Five storeys of vermilion that you can see from the road."""
    x, z = PAGODA
    y = SHRINE
    shrine.reserve(rect(x - 8.5, x + 8.5, z - 8.5, z + 8.5))
    slab(b, rect(x - 8.5, x + 8.5, z - 8.5, z + 8.5), y + 1.4, 2.0, STONE)
    slab(b, rect(x - 3.0, x + 3.0, z + 8.5, z + 10.0), y + 0.7, 1.3, STONE_LIGHT)
    y += 1.4
    for i in range(5):
        w, h = 6.0 - i * 0.62, 6.4 - i * 0.5
        bx(b, x - w, x + w, y, y + h, z - w, z + w, "#f6eedc")
        for s in (-1, 1):
            for t in (-1, 1):
                b.box([x + s * w, y + h / 2.0, z + t * w], [1.0, h, 1.0], VERMILION)
        for yy in (0.4, h - 0.5):
            bx(b, x - w - 0.2, x + w + 0.2, y + yy - 0.35, y + yy + 0.35, z - w - 0.2, z + w + 0.2, VERMILION)
        for axis, at, out in (("x", z + w, 1), ("x", z - w, -1), ("z", x + w, 1), ("z", x - w, -1)):
            c = x if axis == "x" else z
            across(b, axis, at + out * 0.12, c - 1.5, c + 1.5, y + 0.8, y + h - 1.0, 0.3, PAPER, material="neon", decal="yk_shoji", wrap=True)
            for s in (-1, 1):
                across(b, axis, at + out * 0.1, c + s * w * 0.62 - 0.8, c + s * w * 0.62 + 0.8, y + 1.8, y + h - 1.8, 0.24, "#2f7a5a")
        y += h
        e = w + 4.4 - i * 0.3
        bx(b, x - e, x + e, y, y + 0.9, z - e, z + e, ROOF, studs=True)
        for s in (-1, 1):
            bx(b, x - e - 0.2, x + e + 0.2, y + 0.5, y + 1.15, z + s * e - 0.5, z + s * e + 0.5, ROOF_LIGHT)
            bx(b, x + s * e - 0.5, x + s * e + 0.5, y + 0.52, y + 1.17, z - e + 0.5, z + e - 0.5, ROOF_LIGHT)
            for t in (-1, 1):
                b.box([x + s * e, y + 1.4, z + t * e], [1.8, 0.9, 1.8], ROOF_LIGHT)
                b.box([x + s * e, y - 0.7, z + t * e], [0.6, 1.2, 0.6], GOLD, material="metal", collide=False)
        bx(b, x - e + 2.2, x + e - 2.2, y + 0.9, y + 1.8, z - e + 2.2, z + e - 2.2, ROOF_DARK, studs=True)
        y += 1.8
    b.box([x, y + 0.6, z], [2.6, 1.2, 2.6], GOLD, material="metal")
    b.cyl([x, y + 6.0, z], [0.5, 10.0, 0.5], GOLD, material="metal", collide=False)
    for k in range(7):
        b.cyl([x, y + 2.4 + k * 1.05, z], [2.4 - k * 0.22, 0.3, 2.4 - k * 0.22], GOLD, material="metal", collide=False)
    b.sphere([x, y + 11.2, z], [1.2, 1.4, 1.2], GOLD, material="metal", collide=False)
    set_out(b, SHRINE + 1.4, [("stone_lantern", x - 6.9, z + 7.0, 0), ("stone_lantern", x + 6.9, z + 7.0, 0)])


JIZO: List[Tuple[float, float, float]] = []         # the stone children along the ridge (x, y, z)


def _ridge(b: ArenaArea, layers: Dict[str, Layer], rng: random.Random) -> None:
    """The path along the ridge from the gates to the drum, and the stone
    children who mind it, each with a pinwheel."""
    JIZO[:] = []
    for k in range(17):
        x = -36.0 + k * 5.9
        step = min(8, int((x + 44.0) / (110.0 / 9.0)))
        y = LEVEL_B - (step + 1)
        if abs((x + 44.0) % (110.0 / 9.0)) < 1.2:
            x += 1.4
        z = -132.6
        b.box([x, y + 0.3, z], [1.7, 0.6, 1.5], STONE_DARK)
        b.box([x, y + 1.35, z], [1.2, 1.5, 1.0], STONE_LIGHT)
        b.box([x, y + 2.5, z], [1.0, 0.95, 0.95], STONE_LIGHT)
        b.box([x, y + 3.05, z], [1.1, 0.34, 1.05], (VERMILION, "#e8708a", GOLD, TEAL)[k % 4])
        b.box([x, y + 1.65, z + 0.52], [1.0, 0.9, 0.08], VERMILION)
        JIZO.append((x + 1.2, y, z + 0.3))
    crags(b, rng, "x", -134.0, -43.0, 65.0, 48.0, 55.4, 1, every=9.0, proud=0.9)
    for x, w, c in ((-36.0, 4.4, "#d84a7a"), (-24.0, 4.8, "#3f9a4a"), (-12.0, 4.2, "#e8708a"), (2.0, 4.8, "#d84a7a"), (14.0, 4.4, "#3f9a4a"), (27.0, 4.6, "#d84a7a"), (40.0, 4.2, "#e8708a"), (54.0, 4.8, "#3f9a4a")):
        shrub(b, x, -117.0 + (x % 3.0), 37.0, w, c)
    for x, w, c in ((10.0, 4.4, "#e8708a"), (22.0, 4.2, "#3f9a4a"), (34.0, 4.6, "#d84a7a"), (47.0, 4.4, "#3f9a4a"), (60.0, 4.2, "#e8708a")):
        shrub(b, x, -106.6 + (x % 2.0), 31.5, w, c)
    maple(b, -20.0, -119.0, 37.0, 1.0, rng, "#f4b03a")
    maple(b, 33.0, -119.6, 37.0, 1.05, rng, "#e8452a")
    maple(b, 58.0, -118.0, 37.0, 0.95, rng, "#f07a2a")
    for x in (-30.0, 6.0, 44.0):
        step = min(8, int((x + 44.0) / (110.0 / 9.0)))
        post_lamp(b, x, -125.4, LEVEL_B - (step + 1), 6.0)
    set_out(b, 37.0, [("stone_lantern", -6.0, -121.0, 0), ("fox_statue", 20.0, -121.6, 0)])
    set_out(b, 31.5, [("stone_lantern", 16.0, -109.6, 0)])
    for lo, hi, y0, y1, z in ((-44.0, 66.0, 37.0, 39.2, -124.0), (4.0, 66.0, 31.5, 36.6, -112.0), (4.0, 66.0, T2, 31.2, -102.0), (-44.0, 4.0, T2, 36.4, -112.0)):
        crags(b, rng, "x", z, lo + 0.2, hi - 0.2, y0, y1, 1, every=6.0, proud=0.9)


BIG_DRUM = (99.0, 53.0, -130.0)                    # its middle; its skins look north and south
DRUM_R = 8.0


def _drum_yard(b: ArenaArea, drum: Layer, rng: random.Random) -> None:
    """The great drum in its open hall on the hill: it beats the hour."""
    cx, cy, cz = BIG_DRUM
    y = DRUM
    base = rect(cx - 16.0, cx + 16.0, cz - 13.0, cz + 12.0)
    drum.reserve(base)
    slab(b, base, y + 1.5, 2.1, STONE)
    boards(b, rect(base[0] + 0.5, base[1] - 0.5, base[2] + 0.5, base[3] - 0.5), y + 1.5, CEDAR_RED)
    slab(b, rect(cx - 5.0, cx + 5.0, base[3], base[3] + 1.6), y + 0.8, 1.4, STONE_LIGHT)
    slab(b, rect(base[0] - 1.6, base[0], cz - 5.0, cz + 5.0), y + 0.8, 1.4, STONE_LIGHT)
    top = y + 25.0
    for x in (base[0] + 1.6, cx, base[1] - 1.6):
        for z in (base[2] + 1.6, base[3] - 1.6):
            if x == cx and z > cz:
                continue                                 # (nothing stands in front of it)
            b.box([x, (y + 1.5 + top) / 2.0, z], [1.6, top - y - 1.5, 1.6], VERMILION)
            b.box([x, y + 2.2, z], [2.4, 1.4, 2.4], INK)
    for z in (base[2] + 1.6, base[3] - 1.6):
        bx(b, base[0], base[1], top - 1.6, top, z - 0.7, z + 0.7, VERMILION)
    for x in (base[0] + 1.6, base[1] - 1.6):
        bx(b, x - 0.7, x + 0.7, top - 1.6, top, base[2], base[3], VERMILION)
    tile_roof(b, rect(base[0] - 4.0, base[1] + 4.0, base[2] - 4.0, base[3] + 4.0), top, 6, 1.6, (4.4, 3.0), "WENS", ridge="x", fish=True)
    # the drum on its cradle: a barrel as thick as the oldest tree on the mountain
    for x in (cx - 7.6, cx + 7.6):
        bx(b, x - 1.4, x + 1.4, y + 1.5, y + 8.0, cz - 5.0, cz + 5.0, CEDAR_DARK)
        bx(b, x - 1.0, x + 1.0, y + 8.0, y + 10.0, cz - 4.4, cz + 4.4, CEDAR)
    b.add("disc", [cx, cy, cz], [DRUM_R * 2.0, DRUM_R * 2.0, 12.0], "#a83a22")
    for z in (cz - 5.2, cz + 5.2):
        b.add("disc", [cx, cy, z], [DRUM_R * 2.0 + 0.5, DRUM_R * 2.0 + 0.5, 0.9], GOLD, material="metal", collide=False)
    b.add("disc", [cx, cy, cz + 6.1], [DRUM_R * 1.86, DRUM_R * 1.86, 0.5], "#fbf0d4", collide=False)
    b.add("disc", [cx, cy, cz - 6.1], [DRUM_R * 1.86, DRUM_R * 1.86, 0.5], "#fbf0d4", collide=False, decal="yk_tomoe")
    set_out(b, y + 1.5, [("taiko", cx - 12.4, cz + 9.0, 0), ("taiko", cx + 12.4, cz + 9.0, 0), ("taiko", cx - 12.4, cz - 9.0, 2), ("chochin", cx - 8.0, cz + 10.4, 0), ("chochin", cx + 8.0, cz + 10.4, 0), ("cushions", cx + 12.6, cz, 0),
                         ("sake_barrel", cx - 12.6, cz - 2.0, 0)])
    lettering(b, cx, top - 2.6, base[3] - 0.7, 13.0, 1.7, "STRIKES ITSELF", "z+")
    # a place to look at the moon from
    slab(b, rect(72.0, 90.0, -113.0, -104.0), y + 0.9, 1.5, HINOKI)
    drum.reserve(rect(72.0, 90.0, -113.0, -104.0))
    stamp(b, bench(8.0, VERMILION), 81.0, -106.0, y + 0.9, 2)
    stamp(b, stand(2.4, 2.8, HINOKI), 87.0, -107.0, y + 0.9)
    for i, n in enumerate((3, 2, 1)):
        for p in range(n):
            for q in range(n):
                b.sphere([87.0 + (p - (n - 1) / 2.0) * 0.62, y + 3.6 + i * 0.5, -107.0 + (q - (n - 1) / 2.0) * 0.62], [0.62, 0.62, 0.62], "#fffaf0", collide=False)
    set_out(b, y + 0.9, [("telescope", 75.0, -106.6, 0), ("sake_set", 84.0, -111.0, 0), ("cushions", 78.0, -111.4, 0)])
    set_out(b, y, [("stone_lantern", 70.0, -120.0, 0), ("stone_lantern", 122.0, -108.0, 0), ("stone_lantern", 100.0, -106.0, 0), ("carp_streamer", 124.0, -118.0, 3), ("rice_bale", 124.4, -134.0, 1), ("sake_barrel", 124.0, -139.0, 0), ("fox_statue", 121.0, -124.0, 3)])
    fence(b, "x", -102.5, 66.0, 132.0, y, gaps=[(105.4, 116.6)])
    maple(b, 126.0, -112.0, y, 1.2, rng, "#e8452a")
    maple(b, 72.6, -127.0, y, 1.1, rng, "#f4b03a")
    cloud_pine(b, 126.0, -128.0, y, 1.1, -1.0)
    for x, z in ((103.6, -114.0), (118.6, -104.6), (69.0, -108.0), (120.0, -116.0)):
        post_lamp(b, x, z, y)


def _terrace(b: ArenaArea, layers: Dict[str, Layer], rng: random.Random) -> None:
    terrace = layers["terrace"]
    _workshop(b, terrace)
    _bamboo(b, terrace, rng)
    terrace.lay(rect(8.0, 46.0, -72.0, -62.0), T2 + 0.06, PATH, studs=True)
    # the drying field: racks of rice straw, strings of persimmons, sheets of new paper
    for z in (-70.0, -79.0, -88.0):
        for x in (68.0, 84.0):
            for dx in (-5.4, 0.0, 5.4):
                b.box([x + dx, T2 + 2.6, z], [0.5, 5.2, 0.5], CEDAR_DARK)
            for yy in (2.2, 4.4):
                b.box([x, T2 + yy, z], [12.0, 0.3, 0.3], BAMBOO)
                b.box([x, T2 + yy - 0.6, z], [11.4, 1.7, 1.1], (STRAW, "#c8a04a")[int(yy) % 2], decal="straw")["dw"] = 1
    for x in (62.0, 98.0):
        b.box([x, T2 + 4.4, -96.6], [0.6, 8.8, 0.6], CEDAR_DARK)
    b.box([80.0, T2 + 8.6, -96.6], [37.0, 0.4, 0.4], BAMBOO)
    for k in range(13):
        x = 63.8 + k * 2.7
        b.box([x, T2 + 7.0, -96.6], [0.08, 3.0, 0.08], CEDAR_DARK, collide=False)
        for j in range(3):
            b.box([x, T2 + 7.9 - j * 1.0, -96.6], [0.7, 0.62, 0.7], "#f0702a", collide=False)
    for k in range(5):
        b.box([122.0 + (k % 2) * 3.0, T2 + 1.9, -96.0 + k * 6.4], [5.0, 3.8, 0.3], "#fbf6ea", r=[0.0, 0.0, 0.0])
        b.box([122.0 + (k % 2) * 3.0, T2 + 1.6, -96.5 + k * 6.4], [0.4, 3.2, 0.7], CEDAR)
    set_out(b, T2, [("kite", 122.0, -85.8, 0), ("rice_bale", 76.0, -74.4, 0), ("rice_bale", 79.4, -74.4, 0), ("rice_bale", 77.6, -74.4, 0, 2.0), ("mortar", 62.0, -84.0, 0), ("scarecrow", 76.0, -84.0, 0), ("stone_lantern", 60.4, -66.0, 0),
                    ("stone_lantern", 6.0, -66.0, 0), ("chochin", 21.0, -70.6, 0), ("chochin", 39.4, -70.6, 0), ("tanuki", 119.6, -64.6, 0),
                    ("carp_streamer", 126.0, -78.0, 0)])
    # between the gates and the workshop: maples, a bench, a brazier
    for x, z, s, c in ((-22.0, -72.0, 1.25, "#e8452a"), (-10.0, -84.0, 1.3, "#f4b03a"), (-24.0, -94.0, 1.2, "#f07a2a"), (-4.0, -68.0, 1.1, "#f07a2a"), (128.0, -90.0, 1.1, "#e8452a"), (-6.0, -98.0, 1.1, "#e8452a")):
        maple(b, x, z, T2, s, rng, c)
    for x, z, w in ((-16.0, -78.0, 4.0), (-28.0, -84.0, 3.6), (-14.0, -92.0, 4.4), (-1.4, -76.0, 3.6), (-28.6, -66.0, 3.6), (59.6, -98.6, 3.8), (108.0, -98.0, 3.4)):
        shrub(b, x, z, T2, w, rng.choice(["#3f9a4a", "#d84a7a", "#e8708a"]))
    stamp(b, bench(7.0, VERMILION), -14.0, -66.0, T2, 0)
    set_out(b, T2, [("hibachi", -18.6, -86.0, 0), ("stone_lantern", -27.0, -76.0, 0)])
    stepping(b, rng, [(-34.0, -80.0), (-20.0, -80.0), (-4.0, -88.0), (4.0, -87.0)], T2)
    stepping(b, rng, [(56.4, -87.0), (62.0, -83.0), (104.0, -74.0), (111.0, -80.0)], T2)
    stepping(b, rng, [(46.0, -67.0), (112.0, -66.0)], T2)
    for x, z in ((-28.0, -88.0), (60.0, -74.0), (100.0, -80.0), (2.0, -72.0), (92.0, -66.0), (120.0, -72.0)):
        post_lamp(b, x, z, T2)
    fence(b, "x", -61.4, -131.6, 131.6, T2, gaps=[(-45.4, -32.6), (8.0, 20.0), (97.6, 105.0), (107.4, 118.6)])
    for x0, x1 in ((66.2, 105.6), (116.4, 131.6)):
        crags(b, rng, "x", -102.0, x0, x1, T2, DRUM - 0.6, 1, every=7.0, proud=1.3)
    crags(b, rng, "x", -102.0, -131.6, -94.4, T2, SHRINE - 0.8, 1, every=7.0, proud=1.5)


# ================================================================ the front court
def _court(b: ArenaArea, court: Layer, rng: random.Random) -> None:
    for r in (rect(-12.6, 12.6, 42.0, 53.0), rect(WEST[0], WEST[1], 38.0, 44.0), rect(60.0, 74.0, 46.0, 49.0)):
        court.reserve(r)
    court.lay(rect(-6.6, 6.6, 53.0, GZ0), 0.14, PATH, studs=True)
    for x, z, w, d in ((-30.0, 61.0, 17.0, 9.0), (29.0, 61.0, 15.0, 9.0), (40.4, 50.6, 9.0, 5.0), (-37.0, 50.6, 11.0, 5.0)):
        mound(court, x, z, w, d, COURT, MOSS, 1 if d < 6.0 else 2)
    court.lay(rect(-50.0, 52.0, 42.0, GZ0), 0.04, GRAVEL, studs=True)
    cloud_pine(b, -30.0, 60.6, 1.4, 1.25)
    cloud_pine(b, 40.6, 50.6, 0.7, 0.72, -1.0)
    maple(b, 29.0, 61.0, 1.4, 1.2, rng, "#e8452a")
    shrub(b, -36.6, 63.0, 0.7, 4.2, "#d84a7a")
    shrub(b, -23.4, 59.0, 0.7, 3.6, "#3f9a4a")
    shrub(b, 34.4, 63.4, 0.7, 3.8, "#d84a7a")
    shrub(b, -37.0, 50.6, 0.7, 4.0, "#3f9a4a")
    stones(b, rng, -25.4, 64.0, 0.6, (2.4, 1.6))
    # the poles the carp fly from (the carp are a rig)
    for x, z in ((-43.0, 66.0), (43.0, 66.0)):
        b.box([x, 0.6, z], [2.6, 1.2, 2.6], STONE_DARK)
        b.cyl([x, 19.0, z], [0.9, 36.0, 0.9], HINOKI)
        b.sphere([x, 37.4, z], [1.8, 1.8, 1.8], GOLD, material="metal", collide=False)
    # a rickshaw waiting for a fare
    rx, rz = 20.0, 65.6
    for s in (-1, 1):
        b.add("disc", [rx, 1.9, rz + s * 1.9], [3.8, 3.8, 0.3], INK)
        b.add("disc", [rx, 1.9, rz + s * 1.9], [1.0, 1.0, 0.5], GOLD, material="metal", collide=False)
    b.box([rx + 0.2, 2.6, rz], [3.4, 1.0, 3.0], LACQUER)
    b.box([rx + 0.3, 3.4, rz], [2.6, 0.6, 2.6], "#d8302a")
    b.box([rx + 1.8, 4.6, rz], [0.6, 3.4, 3.0], LACQUER)
    b.box([rx + 0.9, 6.6, rz], [3.0, 0.5, 3.4], LACQUER)
    for s in (-1, 1):
        b.box([rx - 3.4, 2.4, rz + s * 1.1], [4.4, 0.26, 0.26], CEDAR)
        b.box([rx - 5.4, 1.2, rz + s * 1.1], [0.26, 2.4, 0.26], CEDAR)
    # barrels given to the house, on a stand by the door
    slab(b, rect(16.0, 26.6, 48.0, 51.4), 0.6, 0.6, CEDAR_DARK)
    for k, h in ((0, 0), (1, 0), (2, 0), (0.5, 1), (1.5, 1), (1, 2)):
        place(b, "sake_barrel", 18.7 + k * 2.6, 49.7, 0.6 + h * 2.6, 0)
    # the board that says who is staying
    for x in (-24.6, -16.4):
        b.box([x, 3.4, 50.4], [0.5, 6.8, 0.5], CEDAR_DARK)
    lettering(b, -20.5, 4.4, 50.3, 7.6, 3.6, "TONIGHT: ONE HUNDRED GUESTS. ONLY SIXTY ARE PEOPLE.", "z+", LACQUER, "#ffe6b0")
    bx(b, -25.4, -15.6, 6.8, 7.4, 49.2, 51.6, ROOF)
    for x in (-9.0, 9.0):
        for z in (57.6, 68.0):
            post_lamp(b, x, z, COURT)
    post_lamp(b, -48.0, 60.0, COURT)
    post_lamp(b, 49.4, 60.0, COURT)
    set_out(b, COURT, [("stone_lantern", -14.6, 62.0, 0), ("stone_lantern", 14.6, 57.0, 0), ("geta_rack", -14.4, 44.2, 0), ("umbrella", 14.4, 44.6, 0), ("chochin", -11.6, 54.4, 0), ("chochin", 11.6, 54.4, 0),
                       ("tanuki", -16.0, 69.0, 0), ("lucky_cat", 14.6, 53.0, 0), ("carp_streamer", 36.0, 69.6, 1), ("sandals", 7.8, 53.6, 0), ("bonsai", -8.4, 53.9, 0), ("fan_stand", 8.8, 50.0, 3, GF), ("andon", -8.8, 44.0, 0, GF), ("andon", 8.8, 44.0, 0, GF)])
    # the edge of the gorge
    balustrade(b, "x", 71.6, -50.0, 52.0, COURT, gaps=[(-5.6, 5.6)])
    balustrade(b, "x", GORGE_STAIR[2] - 0.4, GORGE_STAIR[0], GORGE_STAIR[1] + 0.8, COURT)
    balustrade(b, "z", GORGE_STAIR[1] + 0.4, GORGE_STAIR[2], GZ0, COURT)
    balustrade(b, "x", 71.6, 93.0, 97.0, COURT, every=4.0)
    balustrade(b, "x", 71.6, 105.0, 132.0, COURT)
    for k in range(8):                                   # a rail down the open side of the stair
        x = GORGE_STAIR[0] + 2.0 + k * 5.0
        y = COURT - 1.2 * int((x - GORGE_STAIR[0]) / 2.0)
        b.box([x, y + 0.6, GZ0 - 0.3], [0.5, 3.4, 0.5], VERMILION)
        b.box([x, y + 2.5, GZ0 - 0.3], [0.7, 0.4, 0.7], GOLD, material="metal")


# ================================================================ hot water, outdoors
def _open_bath(b: ArenaArea, court: Layer, rng: random.Random) -> None:
    """The open-air bath, hung over the gorge where the falls come down."""
    x0, x1, z0, z1 = OPEN_BATH
    court.lay(rect(-131.6, -50.0, 44.0, 49.0), 0.36, HINOKI)
    court.lay(rect(-131.6, -50.0, 44.0, GZ0), 0.3, "#8f98a4", studs=True)
    deck = rect(-128.0, -50.0, GZ0, 80.0)
    slab(b, deck, 0.3, 1.2, CEDAR)
    for k in range(6):
        boards(b, rect(deck[0] + 13.0 * k, deck[0] + 13.0 * (k + 1), deck[2], deck[3]), 0.3, "#a8724a")
    for x in (-126.6, -109.0, -96.0, -83.0, -70.0, -52.0):
        low = CELLAR if x < -112.0 else GORGE
        b.box([x, (low - 0.9) / 2.0, 78.6], [1.4, -0.9 - low, 1.4], CEDAR_DARK)
        if x > -112.0:
            b.box([x, -4.6, 75.4], [0.8, 0.8, 7.4], CEDAR_DARK, r=[0.7, 0.0, 0.0], collide=False)
    balustrade(b, "x", 79.6, deck[0], deck[1], 0.3, CEDAR, cap="")
    balustrade(b, "z", deck[1] - 0.4, GZ0, 79.2, 0.3, CEDAR, cap="")
    balustrade(b, "z", deck[0] + 0.4, GZ0, 79.2, 0.3, CEDAR, cap="")
    # the pool: a ring of worn rock, not one stone of it straight
    slab(b, OPEN_BATH, -1.54, 0.06, "#3a8a90", collide=False)
    bx(b, x0, x1, -0.42, -0.32, z0, z1, SPRING, material="glass", alpha=0.72, collide=False)
    for r in ((x0, -101.0, z0, 54.0), (x0, -104.0, 54.0, 58.0), (-73.0, x1, z0, 53.0), (-74.0, x1, 66.0, z1), (-70.0, x1, 62.0, 66.0), (x0, -100.0, 67.0, z1)):
        bx(b, r[0], r[1], -1.6, 0.3, r[2], r[3], "#8f98a4", studs=True)
    for k in range(26):
        a = k * math.tau / 26.0
        x, z = (x0 + x1) / 2.0 + math.sin(a) * 21.0, (z0 + z1) / 2.0 + math.cos(a) * 10.0
        if k % 6 != 2:
            boulder(b, x, z, 0.1, rng.uniform(1.6, 2.6), rng.choice([STONE_DARK, "#7c8292", STONE]), seed=k)
    bx(b, -91.0, -85.0, -1.6, 0.7, 57.0, 62.0, STONE_DARK, studs=True)
    bx(b, -90.0, -86.0, 0.7, 1.4, 58.0, 61.0, MOSS, studs=True, material="grass")
    maple(b, -88.0, 59.5, 1.4, 0.8, rng, "#e8452a")
    for x, z in ((-96.0, 65.6), (-80.0, 53.4)):           # shelves to sit on, up to the shoulders
        bx(b, x - 4.0, x + 4.0, -1.6, -0.9, z - 1.4, z + 1.4, "#6ab0b4")
    # a roof to undress under
    sx0, sx1, sz0, sz1 = -130.4, -116.0, 45.0, 57.0
    for x in (sx0 + 0.7, sx1 - 0.7):
        for z in (sz0 + 0.7, sz1 - 0.7):
            b.box([x, 5.0, z], [0.9, 9.4, 0.9], CEDAR)
    tile_roof(b, rect(sx0 - 1.0, sx1 + 1.6, sz0 - 1.0, sz1 + 1.6), 9.7, 4, 1.1, (2.2, 2.0), "WENS", ridge="x")
    stamp(b, bench(8.0), -124.0, 47.2, 0.36)
    stamp(b, wood_shelf(8.0, 2, 2.2, 2.8), -129.0, 52.4, 0.3, 1)
    set_out(b, 0.3, [("tubs", -129.0, 50.4, 1, 0.3), ("tubs", -129.0, 54.2, 1, 3.1), ("laundry_basket", -129.0, 54.0, 1, 0.3), ("sandals", -120.0, 47.0, 0, 0.06), ("tubs", -112.4, 52.0, 0), ("ladle_rack", -113.0, 66.0, 1), ("stone_lantern", -112.0, 47.0, 0, 0.06),
                     ("stone_lantern", -62.4, 58.0, 0), ("bonsai", -56.0, 47.0, 0, 0.06), ("tubs", -58.4, 64.0, 0), ("umbrella", -54.6, 56.0, 0), ("chochin", -88.0, 77.4, 0), ("chime_stand", -106.0, 77.6, 0), ("rubber_duck", -103.0, 71.6, 1), ("tanuki", -61.4, 47.0, 0, 0.06),
                     ("geta_rack", -90.0, 47.0, 0, 0.06)])
    for x, z in ((-111.0, 58.0), (-62.4, 51.6), (-111.4, 72.6), (-64.0, 74.0)):
        post_lamp(b, x, z, 0.3, 6.0)
    # a screen of split bamboo between the bathers and the court
    for k in range(9):
        b.box([-50.4, 3.6, 46.0 + k * 3.1], [0.4, 6.6, 2.9], BAMBOO if k % 2 else "#86bc52", decal="yk_bamboo")["dw"] = 1
    bx(b, -50.9, -49.9, 6.9, 7.4, 44.4, 72.0, CEDAR_DARK)
    lettering(b, -50.18, 4.6, 58.0, 9.0, 2.0, "KNOCK ON THE BAMBOO", "x+")


def _hells(b: ArenaArea, court: Layer, rng: random.Random) -> None:
    """The little hells: three springs too hot for anything but eggs."""
    court.lay(rect(-131.6, WEST[0], 0.0, 44.0), 0.1, "#b8a48e", studs=True)
    names = ("THE BLUE HELL", "THE RED HELL", "THE WHITE HELL")
    for i, (colour, r) in enumerate(HELLS):
        x0, x1, z0, z1 = r
        slab(b, r, -1.14, 0.06, "#6a5a5a", collide=False)
        bx(b, x0, x1, -0.36, -0.26, z0, z1, colour, material="neon", alpha=0.72, collide=False)
        for k in range(12):
            a = k * math.tau / 12.0
            x = (x0 + x1) / 2.0 + math.sin(a) * (x1 - x0) * 0.52
            z = (z0 + z1) / 2.0 + math.cos(a) * (z1 - z0) * 0.52
            if k % 4 != 1:
                boulder(b, x, z, 0.0, rng.uniform(1.2, 2.0), ("#8a96a0", "#a87058", "#c8c0b0")[i], seed=k + i * 20)
        sx = x1 + 0.9
        b.box([sx, 1.6, z0 + 1.0], [0.4, 3.2, 0.4], CEDAR_DARK)
        flat(b, sx + 0.2, 2.9, z0 + 1.0, 4.0, 1.3, CEDAR_DARK, sign_decal(names[i], "#3a1a12", "#ffd66a", 3.0), "x+", 0.3)
    b.cone([-112.0, -0.1, 35.0], [4.4, 2.6, 4.4], "#d8d0c0", collide=False)      # the geyser's mouth
    b.box([-104.6, 1.0, 27.6], [1.8, 2.0, 2.6], "#a84e34")
    set_out(b, 0.1, [("tubs", -105.4, 23.0, 0), ("ladle_rack", -120.6, 38.6, 1), ("stone_lantern", -106.0, 13.0, 0), ("stone_lantern", -130.0, 21.0, 0), ("stone_lantern", -119.4, 41.6, 0), ("umbrella", -129.0, 41.4, 0),
                     ("rice_pot", -120.4, 31.6, 0)])
    post_lamp(b, -119.6, 13.8, 0.1, 6.0)
    post_lamp(b, -121.0, 23.4, 0.1, 6.0)
    fence(b, "z", -120.4, 0.6, 12.0, 0.1)


# ================================================================ the kitchen yard, the stream, the wheel
def _yard(b: ArenaArea, court: Layer, rng: random.Random) -> None:
    court.lay(rect(52.0, 92.0, 46.0, 64.0), 0.06, "#a89c8c", studs=True)
    court.lay(rect(92.0, 97.0, 0.0, GZ0), 0.06, "#a89c8c", studs=True)
    court.lay(rect(105.0, 120.0, 22.0, 60.0), 0.05, "#8a6a4a")
    x0, x1, z0, z1 = STREAM
    slab(b, STREAM, -1.34, 0.06, "#4a6a78", collide=False)
    bx(b, x0, x1, -0.62, -0.52, z0, z1, WATER, material="glass", alpha=0.76, collide=False)
    for x in (x0 - 0.3, x1 + 0.3):
        z = 2.4
        while z < 70.0:
            w = rng.uniform(2.6, 4.8)
            if not (28.0 < z + w and z < 36.0) and not (48.6 < z + w and z < 56.6):
                b.box([x, 0.16, z + w / 2.0], [0.9, 0.5, w - 0.12], rng.choice([STONE, STONE_DARK, "#7c8292"]))
            z += w
    for za, zc in ((28.6, 35.4), (49.2, 56.0)):          # two plank bridges
        for i, h in enumerate((0.5, 0.9, 0.9, 0.5)):
            bx(b, x0 - 1.0 + i * 2.5, x0 + 1.5 + i * 2.5, h - 0.5, h, za, zc, CEDAR_RED)
        for z in (za + 0.3, zc - 0.3):
            across(b, "x", z, x0 - 1.0, x1 + 1.0, 2.6, 2.9, 0.3, VERMILION)
            for x in (x0 - 0.8, (x0 + x1) / 2.0, x1 + 0.8):
                b.box([x, 1.7, z], [0.4, 2.6, 0.4], VERMILION)
    # the wheel's pit and frame (the wheel itself is a rig; what you bump into is not)
    wx, wy, wz = WHEEL
    bx(b, wx - 2.7, wx + 2.7, -1.4, 20.0, wz - 10.0, wz + 10.0, WATER, alpha=0.0)
    for x in (wx - 3.7, wx + 3.7):
        for z in (wz - 2.6, wz + 2.6):
            b.box([x, wy / 2.0, z], [1.1, wy, 1.1], CEDAR_DARK)
        b.box([x, wy + 0.4, wz], [1.5, 1.6, 7.0], CEDAR)
        b.box([x, 4.4, wz], [0.8, 0.8, 5.0], CEDAR_DARK)
    # the pounding shed the wheel drives
    for x in (107.2, 117.0):
        for z in (6.0, 20.6):
            b.box([x, 4.6, z], [0.8, 9.2, 0.8], CEDAR)
    tile_roof(b, rect(105.6, 118.6, 4.6, 22.0), 9.2, 4, 1.0, (1.5, 0.0), "WE", ridge="z")
    slab(b, rect(107.6, 116.6, 6.4, 20.2), 0.3, 0.3, CEDAR_DARK)
    for z in (10.0, 16.4):
        b.cyl([113.6, 1.3, z], [2.6, 2.0, 2.6], STONE)
        b.cyl([113.6, 2.34, z], [2.0, 0.1, 2.0], "#fbf6ea", collide=False)
    bx(b, wx + 3.7, 109.4, wy - 5.8, wy - 5.0, wz - 0.5, wz + 0.5, CEDAR_DARK, collide=False)
    # rows of white radish, stacks of firewood
    for k in range(5):
        x = 107.0 + k * 2.7
        b.box([x, 0.3, 42.0], [1.5, 0.5, 26.0], "#6a4a34")
        for j in range(6):
            z = 31.4 + j * 4.3
            b.box([x, 0.8, z], [0.5, 0.5, 0.5], "#fbf8f0", collide=False)
            b.box([x, 1.3, z], [1.1, 0.7, 1.1], ("#5aa84a", "#6cbc56")[(j + k) % 2], collide=False)
    for x, z, w, h in ((126.0, 30.0, 6.0, 4.6), (126.0, 38.0, 6.0, 3.4), (126.4, 60.0, 5.0, 5.0)):
        bx(b, x - w / 2.0, x + w / 2.0, 0.0, h, z - 1.3, z + 1.3, "#8a5a38")
        flat(b, x, h / 2.0, z + 1.3, w - 0.1, h - 0.1, "#8a5a38", "yk_logs", "z+", 0.16)
        bx(b, x - w / 2.0 - 0.4, x + w / 2.0 + 0.4, h, h + 0.4, z - 1.8, z + 1.8, STRAW)
    maple(b, 125.0, 50.0, 0.0, 1.2, rng, "#f07a2a")
    maple(b, 112.0, 64.0, 0.0, 1.15, rng, "#f4b03a")
    cloud_pine(b, 57.0, 60.0, 0.06, 0.85)
    set_out(b, COURT, [("rice_bale", 54.0, 50.0, 0), ("rice_bale", 57.2, 50.0, 0), ("rice_bale", 55.6, 50.0, 0, 2.0), ("sake_barrel", 78.0, 50.0, 0), ("sake_barrel", 81.0, 50.0, 0), ("sake_barrel", 79.5, 50.0, 0, 2.6), ("tubs", 88.4, 50.0, 0),
                       ("mortar", 71.0, 57.0, 0), ("veg_crate", 74.6, 60.6, 0), ("fish_tray", 80.6, 60.4, 0), ("wheelbarrow", 86.0, 58.0, 1), ("stone_lantern", 93.8, 60.0, 0),
                       ("stone_lantern", 108.0, 26.0, 0), ("scarecrow", 112.4, 57.0, 0), ("rice_bale", 109.0, 8.4, 1, 0.3), ("rice_bale", 109.0, 18.0, 1, 0.3),
                       ("umbrella_blue", 94.0, 38.6, 0), ("tanuki", 128.0, 66.0, 0), ("log_basket", 122.0, 27.0, 0),
                       ])
    for x, z in ((94.4, 52.0), (118.8, 24.6), (75.4, 53.0), (107.0, 61.0), (127.0, 21.0)):
        post_lamp(b, x, z, COURT)
    crags(b, rng, "z", 132.0, 0.6, 71.0, COURT, 20.0, -1, every=9.0, proud=1.4)


# ================================================================ the gorge
def _gorge(b: ArenaArea, rng: random.Random) -> None:
    # water: the river, and the falls it starts from
    for i, (xa, xc) in enumerate(((-122.0, -60.0), (-60.0, 4.0), (4.0, 68.0), (68.0, 144.0))):
        bx(b, xa, xc, RIVER - 0.1, RIVER, 82.0, 98.0, ("#2a8fb0", "#2682a6", "#2a8aa8", "#23789c")[i], material="glass", alpha=0.8, collide=False)
    bx(b, -148.0, -119.4, 25.0, 31.0, 80.0, 100.0, ROCK)
    bx(b, -148.0, -119.0, 31.0, 32.4, 80.0, 84.0, ROCK_DARK)
    bx(b, -148.0, -119.0, 31.0, 32.4, 96.0, 100.0, ROCK_DARK)
    bx(b, -147.0, -119.2, 31.0, 31.6, 84.0, 96.0, WATER, collide=False)
    bx(b, -119.2, -118.5, RIVER, 31.6, 84.6, 95.4, "#bff0f4", material="glass", alpha=0.5, collide=False)
    bx(b, -119.35, -119.25, RIVER, 31.2, 85.6, 94.4, "#5ac8dc", material="glass", alpha=0.5, collide=False)
    # rocks in it, stones to cross it by
    for x, z, s in ((-104.0, 86.0, 5.0), (-90.0, 94.6, 4.4), (-44.0, 87.0, 4.6), (-32.0, 95.4, 3.6), (18.0, 85.6, 4.0), (40.0, 93.0, 5.4), (57.0, 86.0, 4.0), (80.0, 94.0, 5.0), (112.0, 87.0, 4.6), (126.0, 94.4, 4.0)):
        boulder(b, x, z, BED - 0.4, s * 1.3, rng.choice(["#6a7488", "#7a8498", STONE_DARK]), seed=int(x))
    for x0 in (-72.0, 27.0, 99.0):
        for k in range(5):
            b.cyl([x0 + math.sin(k * 2.1) * 1.0, (BED - 23.9) / 2.0, 83.8 + k * 3.1], [3.2, -23.9 - BED, 3.2], STONE)
    crags(b, rng, "x", GZ0, -111.4, 51.6, GORGE, -1.6, 1, keep=((-9.4, 7.4),), every=8.0, proud=1.8)
    crags(b, rng, "x", GZ0, 92.4, 131.6, GORGE, -1.6, 1, keep=((96.0, 106.0),), every=8.0, proud=1.8)
    crags(b, rng, "x", GZ1, -101.0, -61.0, GORGE, -1.6, -1, every=8.0, proud=1.8)
    crags(b, rng, "x", GZ1, 6.0, 131.6, GORGE, -1.6, -1, every=8.0, proud=1.8)
    # the south tunnel's mouth, timbered; a light either side
    for x in (-8.6, 6.6):
        b.box([x, -17.6, GZ0 + 0.5], [1.2, 12.8, 1.4], CEDAR_DARK)
    b.box([-1.0, -11.6, GZ0 + 0.5], [17.0, 1.2, 1.4], CEDAR_DARK)
    for x in (-124.6, -111.4):
        b.box([x, -8.0, GZ0 + 0.5], [1.2, 12.0, 1.4], CEDAR_DARK)
    b.box([-118.0, -1.6, GZ0 + 0.5], [14.4, 0.9, 1.4], CEDAR_DARK)
    # the stream's own little fall
    bx(b, STREAM[0] + 0.4, STREAM[1] - 0.4, GORGE, -0.6, GZ0 + 0.05, GZ0 + 0.45, "#bff0f4", material="glass", alpha=0.55, collide=False)
    # a jetty for launching lanterns, a flat boat, somebody's lunch
    slab(b, rect(-34.0, -22.0, 78.0, 85.0), GORGE + 0.9, 1.5, CEDAR)
    boards(b, rect(-34.0, -22.0, 78.0, 85.0), GORGE + 0.9, "#a8724a")
    for x in (-33.4, -22.6):
        b.box([x, GORGE + 1.0, 84.4], [0.8, 5.0, 0.8], CEDAR_DARK)
    bx(b, -20.0, -8.0, BED, GORGE + 0.1, 83.4, 87.0, CEDAR_DARK)
    bx(b, -20.6, -7.4, GORGE + 0.1, GORGE + 1.0, 83.0, 83.6, CEDAR_RED)
    bx(b, -20.6, -7.4, GORGE + 0.1, GORGE + 1.0, 86.8, 87.4, CEDAR_RED)
    for x, z, s in ((60.0, 104.0, 3.4), (12.0, 104.6, 3.0), (-86.0, 75.0, 3.0), (46.0, 76.6, 3.2), (116.0, 103.0, 3.6), (120.0, 76.0, 3.2)):
        stones(b, rng, x, z, GORGE, (s, s * 0.7, s * 0.5), s * 0.9)
    for x, z, w, c in ((-52.0, 74.6, 3.2, "#3f9a4a"), (36.0, 75.0, 3.4, "#4aa050"), (76.0, 105.0, 3.8, "#3f9a4a"), (28.0, 105.0, 3.4, "#d84a7a"), (-68.0, 103.6, 3.2, "#4aa050"), (102.0, 104.0, 3.4, "#3f9a4a")):
        shrub(b, x, z, GORGE, w, c)
    set_out(b, GORGE, [("chochin", -31.0, 81.0, 0, 0.9), ("chochin", -28.0, 80.4, 0, 0.9), ("chochin", -25.0, 81.4, 0, 0.9), ("bento_tower", -30.6, 83.2, 0, 0.9), ("stone_lantern", -38.0, 76.0, 0), ("stone_lantern", 12.0, 76.0, 0), ("stone_lantern", 88.0, 76.0, 0),
                       ("sake_barrel", 20.0, 104.6, 0), ("tubs", 66.0, 76.6, 0), ("fox_statue", 124.0, 105.0, 3), ("tanuki", -84.0, 104.4, 2),
                       ])
    set_out(b, CELLAR, [("stone_lantern", -129.6, 75.0, 0), ("fox_statue", -129.6, 90.0, 1), ("stone_lantern", -129.8, 104.6, 0), ("chochin", -114.0, 74.6, 0), ("tubs", -130.0, 97.0, 0)])
    balustrade(b, "z", -112.4, 73.4, 81.6, CELLAR, CEDAR, cap="", every=4.0)
    balustrade(b, "x", 81.6, -121.6, -112.8, CELLAR, CEDAR, cap="", every=4.0)
    balustrade(b, "z", -122.4, 82.0, 100.0, CELLAR, CEDAR, cap="", every=4.0)
    for x, z, y in ((-44.0, 78.4, GORGE), (24.0, 78.4, GORGE), (72.0, 78.6, GORGE), (110.0, 78.6, GORGE), (-90.0, 101.6, GORGE), (34.0, 101.0, GORGE), (94.0, 101.0, GORGE), (-126.0, 80.0, CELLAR)):
        post_lamp(b, x, z, y, 5.0)


def _red_bridge(b: ArenaArea) -> None:
    """The red bridge: an arch of steps over the gorge, on lacquered trestles."""
    x0, x1, z0, z1 = BRIDGE
    n = 20
    tops = [4.5 * math.sin(math.pi * (i + 0.5) / n) for i in range(n)]
    for i, h in enumerate(tops):
        za, zc = z0 + 2.0 * i, z0 + 2.0 * (i + 1)
        bx(b, x0, x1, h - 1.0, h, za, zc, "#b8402a" if i % 2 else "#c84a30", studs=True)
        for x, s in ((x0 + 0.3, -1), (x1 - 0.3, 1)):
            bx(b, x - 0.3, x + 0.3, h - 2.0, h - 1.0, za, zc, VERMILION)
            for lo, hi, t in ((0.3, 0.6, 0.3), (1.5, 1.8, 0.3), (2.8, 3.24, 0.5)):
                bx(b, x - t / 2.0, x + t / 2.0, h + lo, h + hi, za, zc, VERMILION)
            if i % 2 == 0:
                b.box([x, h + 1.8, za + 1.0], [0.8, 3.8, 0.8], VERMILION)
                b.box([x, h + 3.95, za + 1.0], [0.9, 0.5, 0.9], GOLD, material="metal")
                b.box([x, h + 4.4, za + 1.0], [0.5, 0.5, 0.5], GOLD, material="metal")
    for z in (79.0, 90.0, 101.0):
        h = tops[int((z - z0) / 2.0)] - 1.0
        low = BED if 82.0 < z < 98.0 else GORGE
        for x in (x0 + 0.9, x1 - 0.9):
            b.box([x, (low + h) / 2.0, z], [1.1, h - low, 1.1], VERMILION)
            b.box([x, low + 1.0, z], [2.0, 2.0, 2.0], STONE_DARK)
        for yy in (-16.0, -8.0, h - 1.4):
            bx(b, x0 + 0.3, x1 - 0.3, yy - 0.4, yy + 0.4, z - 0.4, z + 0.4, VERMILION)
        for s in (-1, 1):
            b.box([0.0, -12.0, z + s * 0.1], [0.5, 12.4, 0.4], "#c84a30", r=[0.0, 0.0, s * 0.82], collide=False)


# ================================================================ the road and the gatehouse
def _road(b: ArenaArea, road: Layer, rng: random.Random) -> None:
    road.reserve(GATE)
    road.lay(rect(-132.0, 132.0, 109.4, 116.4), 0.06, "#b0a084", studs=True)
    road.lay(rect(-7.0, 7.0, 116.4, 117.0), 0.06, PATH)
    # the landing between bridge, road and the stair down
    slab(b, rect(-20.0, -5.5, 100.0, GZ1), COURT, 1.2, STONE, studs=True)
    for x in (-18.8, -7.0):
        b.box([x, (GORGE - 1.2) / 2.0, 101.2], [1.4, -1.2 - GORGE, 1.4], STONE_DARK)
    balustrade(b, "x", 100.4, -20.0, -6.0, COURT, every=5.0)
    balustrade(b, "x", GZ1 + 0.4, -132.0, -20.4, COURT)
    balustrade(b, "x", GZ1 + 0.4, 5.9, 132.0, COURT)
    # the gatehouse
    x0, x1, z0, z1 = GATE
    top = 12.4
    slab(b, rect(x0 + 1.0, x1 - 1.0, z0 + 1.0, z1 - 1.0), GF, 1.2, STONE)
    doorstep(b, PEN_DOOR[0], PEN_DOOR[1], z0, z0 + 1.0, GF, STONE)
    boards(b, rect(x0 + 1.0, x1 - 1.0, z0 + 6.0, z1 - 1.0), GF, CEDAR_RED)
    house_wall(b, "x", z0 + 0.5, x0 + 1.0, x1 - 1.0, -0.6, top, -1, t=1.0, opens=[(PEN_DOOR[0], PEN_DOOR[1], -1.0, 10.6)], paper=[(-17.0, -8.6, 4.0, 9.6), (8.6, 17.0, 4.0, 9.6)], posts=[-18.4, -6.2, 6.2, 18.4], beams=[top - 0.5])
    house_wall(b, "x", z1 - 0.5, x0 + 1.0, x1 - 1.0, -0.6, top, 1, t=1.0, paper=[(-16.0, -4.0, 4.0, 9.6), (4.0, 16.0, 4.0, 9.6)], posts=[-18.4, 0.0, 18.4], beams=[top - 0.5])
    for x, out in ((x0 + 0.5, -1), (x1 - 0.5, 1)):
        house_wall(b, "z", x, z0, z1, -0.6, top, out, t=1.0, paper=[(122.0, 134.0, 4.0, 9.6)], posts=[z0 + 0.6, 120.0, 136.0, z1 - 0.6], beams=[top - 0.5])
    bx(b, PEN_DOOR[0] - 1.2, PEN_DOOR[0], GF, 10.6, z0 - 0.4, z0 + 1.0, VERMILION)
    bx(b, PEN_DOOR[1], PEN_DOOR[1] + 1.2, GF, 10.6, z0 - 0.4, z0 + 1.0, VERMILION)
    bx(b, PEN_DOOR[0] - 2.0, PEN_DOOR[1] + 2.0, 10.6, 11.9, z0 - 0.5, z0 + 1.0, VERMILION)
    pen_door(b, "x", z0 + 0.5, PEN_DOOR[0], PEN_DOOR[1], GF, 10.6, 0.6, "#8a2a1e", decal="yk_crest")
    tile_roof(b, rect(x0 - 4.0, x1 + 4.0, z0 - 4.0, z1 + 3.0), top, 6, 1.4, (3.6, 2.2), "WENS", ridge="x", fish=True)
    lettering(b, 0.0, 9.6, z1 - 1.02, 15.0, 2.6, "COUNT TO A HUNDRED. NO PEEPING.", "z-")
    stamp(b, bench(10.0, "#d8302a"), -12.0, 135.6, GF, 2)
    stamp(b, bench(10.0, "#d8302a"), 12.0, 135.6, GF, 2)
    for kind, x, z, q in (("hibachi", 0.0, 133.6, 0), ("geta_rack", -17.4, 119.4, 0), ("geta_rack", 17.4, 119.4, 0), ("umbrella", 17.0, 131.0, 0), ("andon", -17.4, 131.6, 0), ("scrolls", 16.6, 126.0, 0)):
        place(b, kind, x, z, GF, q, hide=False)
    for x in (-10.0, 10.0):
        hung_lamp(b, x, 127.0, top, 1.8)
    # a noodle stall that has never once been closed
    nx, nz = -56.0, 127.0
    stamp(b, counter(14.0, 3.4, "#b03a2a"), nx, nz, COURT, 2)
    bx(b, nx - 7.6, nx + 7.6, 0.0, 9.6, nz + 6.0, nz + 6.6, CEDAR_DARK)
    for x in (nx - 7.4, nx + 7.4):
        for z in (nz - 2.4, nz + 5.4):
            b.box([x, 4.8, z], [0.7, 9.6, 0.7], CEDAR)
    tile_roof(b, rect(nx - 9.6, nx + 9.6, nz - 5.0, nz + 8.0), 9.6, 4, 1.0, (0.0, 1.7), "NS", ridge="x")
    lettering(b, nx, 8.4, nz - 2.8, 12.0, 1.8, "NOODLES. ALWAYS.", "z-", "#b03a2a", "#fff6e0")
    b.cyl([nx - 3.4, 1.9, nz + 3.6], [3.4, 3.8, 3.4], IRON, material="metal")
    b.cyl([nx + 2.0, 1.9, nz + 3.6], [3.4, 3.8, 3.4], IRON, material="metal")
    for k in range(5):
        b.cyl([nx - 5.6 + k * 2.8, 0.9, nz - 3.4], [1.5, 1.8, 1.5], CEDAR_RED)
    set_out(b, COURT, [("sake_set", nx - 5.0, nz, 2, DESK_TOP), ("teacups", nx + 0.4, nz, 0, DESK_TOP), ("kettle", nx + 5.4, nz, 0, DESK_TOP), ("sake_barrel", nx + 10.6, nz + 3.0, 0), ("sake_barrel", nx + 10.6, nz + 6.0, 0), ("chochin", nx - 9.4, nz - 3.0, 0), ("chochin", nx + 9.4, nz - 3.0, 0)])
    # the last bus: number one hundred
    bz = 126.4
    for x in (50.6, 65.4):
        for z in (bz - 3.2, bz + 3.2):
            b.add("disc", [x, 1.7, z], [3.4, 3.4, 1.0], INK)
            b.add("disc", [x, 1.7, z], [1.6, 1.6, 1.16], STONE_LIGHT, collide=False)
    bx(b, 53.0, 72.0, 1.4, 5.4, bz - 3.6, bz + 3.6, "#2f7a6a")
    bx(b, 46.6, 53.0, 1.4, 4.6, bz - 2.8, bz + 2.8, "#2f7a6a")
    bx(b, 53.0, 72.0, 5.4, 8.6, bz - 3.5, bz + 3.5, "#f4e8cc")
    bx(b, 52.6, 72.4, 8.6, 9.6, bz - 3.7, bz + 3.7, "#f4e8cc")
    bx(b, 45.9, 46.6, 1.6, 4.0, bz - 2.0, bz + 2.0, STONE_LIGHT, material="metal")
    for s in (-1, 1):
        for k in range(5):
            b.box([55.2 + k * 3.6, 7.0, bz + s * 3.52], [2.8, 2.2, 0.1], "#ffdf9c", material="neon", collide=False)
        b.box([46.0, 3.6, bz + s * 2.2], [0.8, 1.1, 1.1], "#fff2c0", material="neon", collide=False)
        flat(b, 62.5, 3.4, bz + s * 3.6, 11.0, 1.8, "#2f7a6a", sign_decal("No. 100  INN - VALLEY - INN", "#2f7a6a", "#fff6e0", 6.1), "z+" if s > 0 else "z-", 0.12, collide=False)
    b.box([52.9, 7.0, bz], [0.12, 2.2, 5.6], "#ffdf9c", material="neon", collide=False)
    # its shelter
    for x in (82.0, 96.0):
        for z in (122.6, 129.0):
            b.box([x, 4.0, z], [0.7, 8.0, 0.7], CEDAR)
    bx(b, 81.6, 96.4, 0.0, 7.4, 129.0, 129.6, HINOKI)
    tile_roof(b, rect(80.0, 98.0, 120.6, 131.4), 8.0, 3, 1.0, (0.0, 1.8), "NS", ridge="x")
    stamp(b, bench(9.0), 89.0, 127.4, COURT, 2)
    lettering(b, 89.0, 6.0, 128.96, 10.0, 2.0, "NEXT BUS: 99 YEARS", "z-")
    # the milestone, the big pottery badger who greets everybody, cedars, stone lanterns
    b.box([27.0, 2.4, 119.6], [2.2, 4.8, 1.6], STONE)
    flat(b, 27.0, 2.8, 118.8, 1.9, 3.4, STONE, sign_decal("100 MILES FROM ANYWHERE", "#9298a4", "#1e1c26", 0.56), "z-", 0.14)
    _big_tanuki(b, -28.0, 121.6)
    for x, z, s in ((-31.0, 136.0, 1.5), (-40.0, 141.0, 1.3), (-78.0, 138.0, 1.5), (-94.0, 130.0, 1.35), (-108.0, 139.0, 1.6), (-124.0, 126.0, 1.4), (32.0, 137.0, 1.45), (44.0, 142.0, 1.3), (76.0, 139.0, 1.5), (104.0, 136.0, 1.55), (118.0, 141.0, 1.4), (124.0, 126.0, 1.5)):
        cedar(b, x, z, COURT, s)
    for x, z, s, c in ((-72.0, 122.0, 1.1, "#e8452a"), (-116.0, 121.6, 1.15, "#f4b03a"), (40.0, 122.0, 1.05, "#f07a2a"), (108.0, 122.0, 1.2, "#e8452a")):
        maple(b, x, z, COURT, s, rng, c)
    for x, z, w, d in ((-86.0, 140.0, 20.0, 10.0), (-112.0, 132.0, 16.0, 12.0), (112.0, 131.0, 18.0, 12.0), (60.0, 140.0, 22.0, 9.0), (-48.0, 141.0, 14.0, 8.0)):
        mound(road, x, z, w, d, COURT, "#4c8c42")
    for x, z, w, c in ((-66.0, 137.0, 4.4, "#3f9a4a"), (-100.0, 122.0, 4.0, "#d84a7a"), (36.0, 129.0, 4.2, "#3f9a4a"), (100.0, 131.0, 4.0, "#d84a7a"), (-36.0, 129.0, 3.8, "#d84a7a"), (116.0, 120.0, 4.2, "#3f9a4a"), (-122.0, 135.4, 4.6, "#3f9a4a")):
        shrub(b, x, z, COURT, w, c)
    set_out(b, COURT, [("stone_lantern", -10.4, 113.4, 0), ("stone_lantern", 10.4, 113.4, 0), ("stone_lantern", -40.0, 113.4, 0), ("stone_lantern", 40.0, 113.4, 0), ("stone_lantern", -88.0, 113.4, 0), ("stone_lantern", 100.0, 113.4, 0), ("suitcase", 85.0, 125.4, 0), ("suitcase", 92.6, 124.6, 1), ("rice_bale", -84.0, 122.6, 0), ("tanuki", 118.0, 127.0, 3), ("fox_statue", -104.0, 114.0, 0),
                       ])
    for x, z in ((-14.0, 114.0), (14.0, 114.0), (-64.0, 118.6), (-100.0, 118.0), (74.0, 118.4), (104.0, 118.0), (44.0, 118.0), (-26.0, 118.0)):
        post_lamp(b, x, z, COURT)


def _big_tanuki(b: ArenaArea, x: float, z: float) -> None:
    """The pottery badger by the gate, straw hat, bottle, unpaid bill and all."""
    c, pale = CLAY, "#f4e4c0"
    for px, y0, pz, w, h, d, colour in ((0.0, 0.0, 0.0, 6.0, 0.8, 5.4, STONE_DARK), (0.0, 0.8, 0.0, 5.0, 4.6, 4.0, c), (0.0, 1.4, -2.1, 3.6, 3.4, 0.4, pale), (0.0, 5.4, 0.0, 3.8, 2.8, 3.4, c), (0.0, 5.6, -1.9, 2.0, 1.2, 0.8, pale),
                                        (0.0, 6.4, -2.4, 0.7, 0.5, 0.5, INK), (-1.0, 6.9, -1.75, 1.0, 0.9, 0.2, INK), (1.0, 6.9, -1.75, 1.0, 0.9, 0.2, INK), (-1.0, 7.1, -1.88, 0.4, 0.5, 0.1, "#ffffff"), (1.0, 7.1, -1.88, 0.4, 0.5, 0.1, "#ffffff"),
                                        (0.0, 8.2, 0.0, 6.4, 0.6, 6.0, STRAW), (0.0, 8.8, 0.0, 4.2, 0.8, 4.0, STRAW), (0.0, 9.6, 0.0, 2.0, 0.8, 2.0, STRAW), (2.9, 2.4, -0.8, 0.8, 2.6, 1.6, c), (-2.9, 2.0, -0.8, 0.8, 3.0, 1.6, c), (-3.0, 0.8, -2.4, 1.4, 2.6, 1.4, "#f6f4ee"),
                                        (-1.5, 0.8, -2.2, 1.6, 0.6, 1.6, c), (1.5, 0.8, -2.2, 1.6, 0.6, 1.6, c)):
        b.box([x + px, y0 + h / 2.0, z + pz], [w, h, d], colour)
    flat(b, x + 2.9, 3.0, z - 1.62, 1.5, 1.9, "#fbf6e8", sign_decal("BILL: UNPAID", "#fbf6e8", "#b02a22", 0.8), "z-", 0.12)


# ================================================================ moving things
def _toward(x: float, z: float, tx: float, tz: float) -> float:
    return round(math.atan2(tx - x, tz - z), 3)


def _people(b: ArenaArea, x: float, y: float, z: float, cast: Sequence[Tuple], **more: Any) -> None:
    """Mannequins about a point: (what they do, x, y, z, yaw), in the area's coordinates."""
    rig(b, "yokai_people", x, y, z, cast=[[c[0], round(c[1] - x, 2), round(c[2] - y, 2), round(c[3] - z, 2), round(c[4], 3)] for c in cast], **more)


def _rigs(b: ArenaArea) -> None:
    sx, sy, sz = SKY["sun"]
    rig(b, "yokai_stars", 0.0, 0.0, 0.0, n=170)
    rig(b, "yokai_moon", sx * 560.0, sy * 560.0, sz * 560.0, s=104.0)
    rig(b, "pp_clouds", 0.0, 0.0, 0.0, n=8, span=760.0, h=165.0, colour="#33478a", a=0.42, speed=2.2)
    rig(b, "pp_weather", 0.0, 0.0, 0.0, weather="leaves+mist", wind=[0.6, 0.35])
    rig(b, "yokai_foxrain", 0.0, 30.0, 0.0)
    rig(b, "yokai_cranes", 0.0, 64.0, -8.0, n=9, r=84.0)
    # the inn's face, the great drum
    rig(b, "yokai_inn", 0.0, 20.0, 42.0, eyes_path=[(x, y, 42.8) for x, y in EYES], door_p=(0.0, GF, 41.6), r=EYE_R)
    rig(b, "yokai_drum", *BIG_DRUM, r=DRUM_R)
    # water, cold and hot
    rig(b, "yokai_river", -116.0, RIVER, 90.0, x1=round(143.0 + b.ox, 2), w=13.0, n=34)
    rig(b, "yokai_falls", -118.6, 31.4, 90.0, h=56.0, w=10.4)
    rig(b, "yokai_wheel", *WHEEL, r=10.2, hammers_path=[(113.6, 0.3, 10.0), (113.6, 0.3, 16.4)])
    rig(b, "yokai_deerscarer", -49.0, T1 + 2.4, -25.6)
    rig(b, "yokai_hells", -114.0, 0.0, 28.0, geyser_p=(-112.0, 1.0, 35.0),
        pools_xz=[[(r[0] + r[1]) / 2.0, (r[2] + r[3]) / 2.0, (r[1] - r[0]) * 0.72, (r[3] - r[2]) * 0.72, -0.26, c] for c, r in HELLS])
    rig(b, "yokai_steam", -87.0, 0.0, 60.0, vents_path=[(-100.0, 0.0, 59.0), (-93.0, 0.0, 54.0), (-94.0, 0.0, 66.0), (-84.0, 0.0, 65.0), (-80.0, 0.0, 56.0), (-73.0, 0.0, 60.0)], size=6.0, rise=1.3, n=5, a=0.26)
    rig(b, "yokai_steam", -74.0, F1, 14.0, vents_path=[(-82.0, F1, 12.0), (-74.0, F1, 9.0), (-67.0, F1, 14.0), (-69.6, F1 + 3.6, 28.0), (-62.0, F1 + 3.6, 28.0)], size=4.0, rise=1.3, n=4, a=0.2, reach=40)
    rig(b, "yokai_steam", -114.0, 0.0, 26.0, vents_path=[(-113.0, 0.0, 20.0), (-126.5, 0.0, 31.0), (-112.0, 0.0, 33.0)], size=5.0, rise=1.8, n=5, a=0.34)
    rig(b, "yokai_steam", -56.0, 4.0, 130.0, vents_path=[(-59.4, 4.0, 130.6), (-54.0, 4.0, 130.6)], size=2.6, rise=1.4, n=5, a=0.36, reach=40)
    rig(b, "yokai_steam", 68.0, 46.0, 2.8, vents_path=[(68.0, 46.0, 2.8)], size=5.0, rise=2.4, n=9, a=0.34, drift=5.0, reach=160)
    rig(b, "yokai_pot", POT[0], F1 + 7.0, POT[1], w=8.4, vats_path=[(59.6, F1 + 5.96, 5.4), (76.4, F1 + 5.96, 5.4)])
    rig(b, "yokai_boiler", -4.0, CELLAR + 5.0, BOILER_FRONT, gauges_path=[(x, CELLAR + 4.7, BOILER_FRONT + 0.4) for x in (-17.0, -8.4, 0.2, 9.0)],
        valves_path=[(-10.0, CELLAR + 8.6, 15.6), (2.0, CELLAR + 8.6, 15.6)])
    rig(b, "yokai_cinders", -2.0, CELLAR, 24.0, n=4, route_path=[(13.4, CELLAR + 0.1, 25.4), (9.6, CELLAR + 0.1, 24.6), (-13.0, CELLAR + 0.1, 24.6)],
        fires_path=[(x, CELLAR, BOILER_FRONT + 3.2) for x, _ in FIRES], boss_p=(11.6, CELLAR, 20.4), boss_yaw=-1.1)
    # lanterns: under every eave, over the court, across the gorge
    red, warm = ["#ff6a3a", "#ff8a3a", "#ff5a3a"], ["#ffc05a", "#ffa03a", "#ffd27a"]
    rig(b, "yokai_lanterns", 0.0, 12.0, 47.0, n=7, sag=0.0, reach=70, tints=red, ends_path=[(-45.0, 12.0, 47.0), (-16.0, 12.0, 47.0), (16.0, 12.0, 47.0), (45.0, 12.0, 47.0)])
    rig(b, "yokai_lanterns", 0.0, 25.0, 46.2, n=7, sag=0.0, reach=70, tints=warm, ends_path=[(-45.0, 25.0, 46.2), (-15.0, 25.0, 46.2), (15.0, 25.0, 46.2), (45.0, 25.0, 46.2)])
    rig(b, "yokai_lanterns", 0.0, 11.6, 54.4, n=5, sag=0.0, s=1.1, tints=red, reach=40, ends_path=[(-12.0, 11.5, 54.0), (12.0, 11.5, 54.0)])
    rig(b, "yokai_lanterns", -75.0, 12.9, 43.6, n=10, sag=0.0, reach=60, tints=warm, ends_path=[(-102.0, 12.9, 43.6), (-48.0, 12.9, 43.6)])
    rig(b, "yokai_lanterns", 69.0, 12.0, 50.2, n=10, sag=0.0, reach=60, tints=red, ends_path=[(47.0, 12.0, 50.2), (91.0, 12.0, 50.2)])
    rig(b, "yokai_lanterns", 0.0, 13.0, 60.0, n=8, sag=2.4, reach=60, tints=red, ends_path=[(-43.0, 15.0, 66.0), (-13.4, 12.6, 53.0), (43.0, 15.0, 66.0), (13.4, 12.6, 53.0)])
    rig(b, "yokai_lanterns", 0.0, -4.0, 90.0, n=7, sag=3.4, reach=140, s=1.2, tints=warm,
        ends_path=[(x, -3.0, GZ0 + 0.6) if k == 0 else (x + dx, -3.0, GZ1 - 0.6) for x, dx in ((-84.0, 8.0), (-42.0, -6.0), (34.0, 8.0), (76.0, -6.0), (114.0, 6.0)) for k in (0, 1)])
    rig(b, "yokai_lanterns", 14.0, 35.6, -31.0, n=11, sag=0.0, reach=60, tints=red, ends_path=[(8.0, 35.6, -60.0), (8.0, 35.6, -3.0), (20.0, 35.6, -60.0), (20.0, 35.6, -46.0)])
    rig(b, "yokai_lanterns", 30.0, 36.6, -87.0, n=9, sag=1.2, reach=40, tints=["#ff8a3a", "#e8708a", "#7ad0c8", "#ffd27a", "#b89ae8"], ends_path=[(6.0, 37.0, -81.0), (54.0, 37.0, -81.0), (6.0, 37.0, -94.0), (54.0, 37.0, -94.0)])
    rig(b, "yokai_lanterns", -56.0, 9.0, 121.8, n=6, sag=0.0, reach=40, tints=red, ends_path=[(-65.0, 9.0, 121.8), (-47.0, 9.0, 121.8)])
    rig(b, "yokai_lanterns", 0.0, 11.8, 113.2, n=6, sag=0.0, reach=50, tints=red, ends_path=[(-22.0, 11.8, 113.2), (-6.0, 11.8, 113.2), (6.0, 11.8, 113.2), (22.0, 11.8, 113.2)])
    rig(b, "yokai_lanterns", 99.0, DRUM + 22.4, -118.4, n=9, sag=0.0, reach=60, s=1.3, tints=red, ends_path=[(84.0, DRUM + 23.0, -118.4), (114.0, DRUM + 23.0, -118.4)])
    rig(b, "yokai_foxfire", -66.0, 40.0, -112.0, reach=120, points_path=[(-31.0, T1 + 4.0, -52.0), (-47.0, T1 + 5.0, -58.0), (-31.0, T2 + 4.6, -74.0), (-46.6, T2 + 4.0, -90.0), (-50.0, 33.0, -100.4), (-60.0, 35.0, -100.6), (-70.0, 39.0, -100.4), (-80.0, 42.0, -100.6),
         (-97.0, 44.0, -101.0), (-83.0, 45.0, -123.4), (-73.0, 48.0, -123.6), (-63.0, 52.0, -110.4), (-43.0, 54.0, -120.0), (-60.0, 56.0, -135.0), (-70.0, 60.0, -135.2), (-78.0, 62.0, -120.8), (-92.0, 63.0, -121.0), (-60.5, -8.0, -28.0)])
    rig(b, "yokai_glow", -74.0, CELLAR, 24.0, area_rect=[-99.0, -49.0, 5.0, 45.0], h=11.0, n=36, reach=50)
    rig(b, "yokai_glow", -60.0, CELLAR, -14.0, area_rect=[-83.0, -39.0, -33.0, 3.0], h=15.0, n=36, reach=50)
    rig(b, "yokai_glow", -88.0, T2, -82.0, area_rect=[-130.0, -46.0, -101.0, -63.0], h=9.0, n=44, reach=60, colours=["#ffe27a", "#d8ff8a", "#fff4b0"])
    rig(b, "yokai_glow", -74.0, T1, -30.0, area_rect=[-128.0, -30.0, -60.0, -4.0], h=8.0, n=36, reach=60, colours=["#e8ff7a", "#d8ff8a", "#fff4b0"])
    # the houses' small moving things
    rig(b, "yokai_cat", -15.3, F1 + DESK_TOP, 21.4, yaw=math.pi / 2.0)
    rig(b, "yokai_tales", -34.9, F1, 3.2, area_rect=list(TALES), tops=[1.0, 2.2, 3.4])
    rig(b, "yokai_phone", PHONE[0], F1 + 4.8, PHONE[1] - 0.2)
    rig(b, "yokai_room100", -8.8, F3 + 6.2, 17.55, yaw=math.pi)
    rig(b, "yokai_umbrellas", 68.0, 35.3, 27.0, area_rect=[48.0, 89.0, 14.4, 43.0], n=36, drop=8.0, giant_p=(GIANT[0], 30.0, GIANT[1]))
    rig(b, "yokai_noren", 0.0, 10.4, 42.4, w=12.6, h=2.9, n=7, colour=INDIGO, dec="yk_100")
    rig(b, "yokai_noren", CHANGING + 0.7, F1 + 8.8, 8.2, yaw=math.pi / 2.0, w=7.2, h=3.4, n=4, colour=INDIGO, dec="yk_yu")
    rig(b, "yokai_noren", CHANGING + 0.7, F1 + 8.8, 27.8, yaw=math.pi / 2.0, w=7.2, h=3.4, n=4, colour="#c8323a", dec="yk_yu")
    rig(b, "yokai_noren", -79.0, GDOOR - 0.2, 38.5, w=9.2, h=3.0, n=5, colour="#2a7a86", dec="yk_onsen")
    rig(b, "yokai_noren", 67.0, GDOOR - 0.2, 46.5, w=9.2, h=3.0, n=5, colour="#c8323a", dec="yk_100")
    rig(b, "yokai_noren", -56.0, 9.2, 124.2, yaw=math.pi, w=13.4, h=2.2, n=7, colour="#c8323a", dec="yk_100")
    for i, (x, y, z, w, h, scene) in enumerate(((-34.5, 20.0, 41.62, 15.0, 7.0, "dance"), (34.5, 20.0, 41.62, 15.0, 7.0, "neck"), (-14.7, 20.0, 41.62, 11.0, 7.0, "bow"), (14.7, 20.0, 41.62, 11.0, 7.0, "cat"),
                                                (-81.0, 20.0, 37.62, 9.8, 7.0, "dance"), (-68.6, 20.0, 37.62, 9.8, 7.0, "umbrella"), (58.0, 20.5, 45.62, 15.6, 6.8, "umbrella"), (80.0, 20.5, 45.62, 15.6, 6.8, "bow"),
                                                (-34.5, 7.4, 41.62, 13.6, 5.8, "cat"), (-12.8, 8.0, 117.24, 8.0, 5.0, "bow"))):
        rig(b, "yokai_shadows", x, y, z, w=w, h=h, scene=scene, yaw=0.0 if z < 100.0 else math.pi)
    # creatures
    rig(b, "yokai_koi", -74.5, 12.1, -31.0, n=9, rx=17.0, rz=11.0)
    rig(b, "yokai_koi", -58.5, CELLAR - 0.75, -18.0, n=1, rx=15.0, rz=10.0, old=1)
    rig(b, "yokai_monkeys", -87.0, 0.0, 60.0, seats_path=[(-98.0, -1.0, 60.4), (-95.6, -1.0, 62.4), (-81.4, -1.0, 55.6), (-79.4, -1.0, 64.0)])
    rig(b, "yokai_foxes", -103.0, SHRINE, -121.0, points_path=[(-109.6, SHRINE + 5.0, -120.6), (-96.4, SHRINE + 5.0, -120.6)])
    for x, z in ((-43.0, 66.0), (43.0, 66.0)):
        rig(b, "yokai_carps", x, 36.4, z, yaw=1.1)
    rig(b, "yokai_pinwheels", 12.0, 44.0, -132.0, reach=80, points_path=JIZO)
    # the small parade: over the covered bridge and the red one while the hour lasts, along the ridge when nobody is looking
    rig(b, "yokai_parade", 14.0, F3, -30.0, route_path=[(14.0, F3 + 0.05, -60.0), (14.0, F3 + 0.05, -3.0)], n=11)
    red_way = [(3.2, 0.1, 116.0)] + [(3.2, 4.5 * math.sin(math.pi * (i + 0.5) / 20.0) + 0.04, 109.0 - 2.0 * i) for i in range(20)] + [(3.2, 0.2, 66.0), (3.2, 0.2, 57.0)]
    rig(b, "yokai_parade", 0.0, 2.0, 88.0, route_path=red_way, n=12, v=4.2)
    ridge = []
    for s in range(9):
        y = LEVEL_B - (s + 1) + 0.05
        ridge += [(-44.0 + s * 110.0 / 9.0 + 0.3, y, -127.4), (-44.0 + (s + 1) * 110.0 / 9.0 - 0.3, y, -127.4)]
    rig(b, "yokai_parade", 10.0, 44.0, -127.4, route_path=ridge, n=10, every=97, v=4.0, reach=90)
    # everybody who is staying, working or waiting
    _people(b, -18.9, F1, 17.6, [("bow", -18.9, F1, 17.6, math.pi / 2.0)])
    cx, cz, y = -34.0, 20.5, F1 + 0.9
    ring = [("tell", 0.0, -4.9), ("gasp", 4.7, -1.8), ("gasp", 3.4, 3.8), ("doze", -3.4, 3.8), ("gasp", -4.7, -1.8)]
    _people(b, cx, y, cz, [(do, cx + dx, y, cz + dz, _toward(dx, dz, 0.0, 0.0)) for do, dx, dz in ring], far=70)
    _people(b, -36.0, F2, 20.0, [("koto", -38.0, F2, 22.6, 0.0), ("koto", -29.6, F2, 22.6, 0.0), ("drum", -38.4, F2 + 0.9, 6.4, math.pi), ("sit", -34.0, F2, 35.4, math.pi), ("sit", -39.4, F2, 33.4, 2.6)], music="pp_yk_koto", far=80)
    _people(b, 34.0, F2, 18.0, [(("think", "doze")[(i + s) % 2 if i == 1 else 0], x, F2, z + 2.9 * (1 if s else -1), math.pi if s else 0.0) for i, (x, z) in enumerate(GO_TABLES) for s in (0, 1)], far=80)
    _people(b, 0.0, F3, 30.0, [("gaze", -3.2, F3 + 0.6, 27.4, 0.0), ("gaze", 2.6, F3 + 0.6, 27.4, 0.1), ("gaze", 5.0, F3, 46.8, 0.3)], far=80)
    _people(b, 36.0, F3, 36.0, [("snore", x, F3, 36.4, math.pi) for x in (40.6, 36.0, 31.4)], far=60)
    _people(b, -74.0, -1.3, 12.0, [("soak", -83.0, -1.3, 16.6, math.pi), ("soak", -78.0, -1.3, 7.4, 0.0), ("soak", -65.6, -1.3, 13.0, -math.pi / 2.0), ("soak", -70.0, -1.3, 17.0, math.pi)], far=80)
    guests = [("feast", x, F2, z + (2.4 if i % 2 else -2.4), math.pi if i % 2 else 0.0) for i, (x, z) in enumerate(TABLES) if i % 2 == 0 or i % 7 == 1]
    _people(b, -78.0, F2, 18.0, [g for g in guests if g[1] < -70.0], far=90)
    _people(b, -60.0, F2, 18.0, [g for g in guests if g[1] > -70.0], far=90)
    _people(b, -96.0, F2 + 1.6, 17.0, [("dance", -95.0, F2 + 1.6, 12.0, math.pi / 2.0), ("dance", -95.0, F2 + 1.6, 22.0, math.pi / 2.0), ("koto", -100.4, F2 + 1.6, 17.2, math.pi / 2.0), ("drum", -98.2, F2 + 1.6, 7.2, -math.pi / 2.0)], music="pp_yk_koto", far=100)
    _people(b, 68.0, F1, 20.0, [("cook", 59.6, F1, 11.8, math.pi), ("cook", 76.4, F1, 11.8, math.pi), ("chop", 64.0, F1, 21.4, math.pi), ("chop", 74.0, F1, 26.4, 0.0), ("chop", 60.0, F1, 32.4, math.pi), ("cook", 78.0, F1, 32.4, math.pi)], far=80)
    _people(b, 62.0, F2, 38.0, [("paint", 54.0, F2, 38.0, 0.0), ("paint", 73.0, F2, 22.0, math.pi / 2.0)], far=80)
    _people(b, 30.0, SF, -79.4, [("paint", 27.0, SF, -79.8, math.pi), ("paint", 48.4, SF, -81.2, 0.0)], far=80)
    _people(b, -118.0, T1 + 1.02, -34.0, [("tea", -118.4, T1 + 1.02, -37.4, 0.0), ("sit", -114.2, T1 + 1.02, -33.0, -math.pi / 2.0), ("sit", -119.0, T1 + 1.02, -29.8, math.pi)], far=80)
    _people(b, -12.0, T1, -12.0, [("rake", -12.0, T1 - 0.1, -12.0, 0.6)], far=110)
    _people(b, -28.0, GORGE + 0.9, 84.0, [("launch", -29.6, GORGE + 0.9, 83.4, 0.0), ("gaze", -25.0, GORGE + 0.9, 82.6, 0.3)], far=130)
    _people(b, -56.0, 0.0, 125.0, [("noodles", -61.6, 0.0, 123.6, 0.0), ("noodles", -56.0, 0.0, 123.6, 0.0), ("noodles", -50.4, 0.0, 123.6, 0.0), ("cook", -57.0, 0.0, 129.6, math.pi)], far=110)
    _people(b, 88.0, 0.0, 127.4, [("wait", 88.0, 0.0, 127.4, math.pi)], far=110)
    _people(b, 0.0, GF, 55.0, [("bow", -7.8, 0.14, 55.0, 0.0), ("bow", 7.8, 0.14, 55.0, 0.0), ("puller", 12.4, 0.1, 66.4, -0.4)], far=130)
    _people(b, -87.0, -2.0, 60.0, [("soak", -102.0, -2.1, 63.4, math.pi / 2.0), ("soak", -76.6, -2.1, 60.4, -math.pi / 2.0), ("soak", -90.0, -2.1, 67.0, 0.4)], far=110)
    _people(b, 81.0, DRUM + 0.9, -106.0, [("gaze", 78.0, DRUM + 0.9, -108.4, 0.0)], far=110)
    _people(b, -100.0, SHRINE, -114.0, [("rake", -100.4, SHRINE, -112.6, 2.4)], far=110)


# ================================================================ what the rules want to know
def _meta(b: ArenaArea) -> None:
    for x, y, z, yaw in ((-4.0, GF, 60.0, 0.0), (4.0, GF, 60.0, 0.0), (-16.0, 0.6, 58.0, 0.0), (16.6, 0.6, 58.6, 0.0), (-38.0, 0.6, 67.0, 0.0), (37.0, 0.6, 66.0, 0.0), (-10.0, F1, 32.0, math.pi), (10.4, F1, 30.4, math.pi),
                         (-34.0, F1, 9.0, math.pi), (-8.0, F2, 33.0, math.pi), (8.0, F2, 33.6, math.pi), (56.0, 0.6, 56.0, 0.0), (68.0, F1, 24.0, math.pi), (-76.0, F1, 24.0, math.pi), (-52.0, F1, 14.0, math.pi), (29.0, F1, 14.6, math.pi)):
        b.team_spawn("props", x, y + 0.4, z, yaw=yaw)
    for x in (-14.0, -8.6, 8.6, 14.0):
        for z in (123.4, 129.4):
            b.team_spawn("hunters", x, GF + 0.3, z, yaw=math.pi)
    for x in (-3.0, 3.0):
        b.team_spawn("hunters", x, GF + 0.3, 125.0, yaw=math.pi)
    b.mark("pen", 0.0, GF + 0.3, 127.0, r=14.0)
    spots = Spots(b)
    for level, x, z in HIDES:
        spots.mark("hide", level, x, z)
    for level, x, z, name in SEARCHES:
        spots.mark("search", level, x, z, name=name)
        b.landmark(x, z, name)
    b.landmark(0.0, 126.0, "the gatehouse")
    b.landmark(0.0, 90.0, "the red bridge")
    for name, area, y0, y1, stop in PLACES:
        room(b, name, area, y0, y1, stop)
    b.camera(-37.0, 12.0, 111.6, 7.0, 18.0, 26.0)
    b.camera(-74.0, 32.0, -56.0, 20.0, 16.0, 6.0)
    b.camera(-16.0, F1 + 7.4, 39.4, 6.0, F1 + 4.6, 10.0)
    b.camera(112.0, 60.0, -98.0, -10.0, 16.0, 20.0)
    b.camera(-46.0, -5.6, -2.0, -76.0, -13.0, 24.0)
    b.extra.update({"accent": "#ff9a3a", "twist": "hundred", "pen_key": "pen", "round_seconds": 260.0,
                    "drum": b.at(*BIG_DRUM), "doors": [[round(x + b.ox, 1), y, round(z + b.oz, 1), r] for x, y, z, r in DOORWAYS]})
    if spots.dropped:
        b.extra["dropped_spots"] = [list(d) for d in spots.dropped]


HIDES = [
    # the main house, floor by floor
    (F1, -13.0, 7.0), (F1, 14.0, 8.4), (F1, 9.4, 21.0), (F1, -18.6, 28.4), (F1, 16.6, 30.0), (F1, -9.0, 14.0),
    (F1, -25.0, 34.6), (F1, -43.0, 9.0), (F1, -30.4, 34.8), (F1, -39.6, 34.4), (F1, 27.6, 20.0), (F1, 34.4, 12.6), (F1, 40.0, 11.4), (F1, 34.0, 38.6),
    (F2, -17.6, 8.0), (F2, 17.6, 7.4), (F2, -10.0, 26.0), (F2, 10.4, 20.0), (F2, -39.0, 17.0), (F2, -26.0, 10.4), (F2, -37.0, 36.0), (F2, -42.0, 31.0),
    (F2, 26.4, 7.4), (F2, 42.0, 17.0), (F2, 27.0, 37.0), (F2, 41.0, 31.6),
    (F3, -27.0, 8.6), (F3, -40.6, 6.6), (F3, -29.0, 20.6), (F3, -35.0, 32.6), (F3, 26.6, 7.6), (F3, 28.0, 17.0), (F3, 40.4, 20.8), (F3, 27.0, 33.4), (F3, -10.4, 24.4), (F3, 10.4, 31.0), (F3, -14.0, 10.0), (F3, 3.0, 11.0), (F3, -10.4, 45.6),
    # the wings
    (F1, -89.0, 8.0), (F1, -78.0, 26.6), (F1, -66.0, 34.4), (F1, -100.6, 7.0), (F1, -54.4, 20.0), (F1, -50.0, 15.0), (F2, -87.0, 9.4), (F2, -69.0, 22.4), (F2, -55.8, 9.4), (F2, -62.4, 29.0), (F2, -86.6, 28.8), (F2, -81.0, 41.0), (F1, -94.0, 41.0),
    (F1, 52.0, 25.0), (F1, 84.6, 24.0), (F1, 74.0, 36.6), (F1, 60.4, 37.4), (F1, 52.0, 6.6), (F2, 52.0, 30.0), (F2, 66.6, 18.6), (F2, 81.0, 38.6), (F2, 58.0, 9.0), (F3, 69.0, 7.0), (F3, 84.0, 6.4),
    # underneath
    (CELLAR, -25.0, 12.0), (CELLAR, -26.0, 34.0), (CELLAR, 8.0, 33.0), (CELLAR, 20.0, 16.6), (CELLAR, -16.0, 34.6), (CELLAR, -52.6, 20.0), (CELLAR, -92.0, 41.6), (CELLAR, -75.0, 14.4), (CELLAR, -48.6, 3.2), (CELLAR, -80.4, -12.0), (CELLAR, -117.0, 56.0),
    (CELLAR, -126.0, 104.0), (GORGE, -78.0, 77.4), (GORGE, -46.0, 77.0), (GORGE, 16.0, 78.4), (GORGE, 62.0, 78.0), (GORGE, 30.0, 104.6), (GORGE, 98.0, 103.6), (GORGE, 118.0, 79.0),
    # outside, in front
    (COURT, -20.0, 47.0), (COURT, 22.0, 55.0), (COURT, -40.0, 56.6), (COURT, 46.0, 64.0), (0.3, -58.0, 52.0), (0.3, -114.0, 62.0), (0.3, -92.0, 76.4), (0.1, -107.0, 9.0), (0.1, -124.0, 40.0), (COURT, 82.0, 54.0), (COURT, 63.0, 53.0), (COURT, 114.0, 28.6), (COURT, 122.0, 57.0),
    (COURT, 112.0, 12.6), (COURT, 95.0, 13.0),
    # the gardens
    (T1 + 1.0, -118.0, -29.6), (T1, -103.0, -12.4), (T1, -104.0, -56.0), (T1, -68.0, -9.6), (T1, -50.6, -44.0), (T1, -31.0, -19.6), (T1, 23.0, -24.0), (T1, 50.0, -46.0), (T1, 76.0, -12.0), (T1, 95.0, -48.0), (T1, 110.4, -14.6), (T1, 128.6, -28.0), (KF, 70.0, -29.6), (KF, 86.0, -44.0),
    (F3, 67.0, -31.0), (F3, 81.6, -40.0), (F3, 14.0, -28.0), (F3, 36.0, -40.0),
    # the terrace and the hill
    (T2, -117.6, -79.0), (T2, -99.0, -88.6), (T2, -78.0, -66.4), (T2, -56.0, -84.0), (T2, -24.0, -80.6), (T2, -10.6, -74.0), (SF, 18.0, -84.0), (SF, 45.0, -90.0), (T2, 74.0, -66.6), (T2, 90.0, -79.0), (T2, 100.6, -96.0), (T2, 124.0, -73.6),
    (SHRINE, -92.6, -127.6), (SHRINE, -106.0, -110.0), (SHRINE, -127.0, -108.6), (LEVEL_A, -89.0, -108.6), (37.0, 6.0, -119.6), (37.0, 46.0, -118.0), (DRUM, 78.0, -120.0), (DRUM, 121.0, -132.0), (DRUM + 1.5, 90.0, -123.0), (DRUM, 117.0, -110.4),
]

SEARCHES = [
    (COURT, -3.0, 63.0, "the front court"), (F1, -8.0, 30.6, "the lobby"), (F1, -33.0, 9.4, "the hearth room"), (F1, 28.0, 12.0, "the lost luggage"), (F1, -76.0, 22.6, "the bath house"),
    (F1, -53.0, 20.6, "the changing room"), (F1, 68.0, 24.0, "the kitchen"), (F2, -34.0, 17.0, "the music room"), (F2, 0.0, 33.6, "the landing"), (F2, 34.0, 25.4, "the go parlour"), (F2, -68.6, 16.0, "the banquet hall"),
    (F2, 70.0, 33.4, "the umbrella room"), (F3, -33.0, 20.8, "the dolls and the kites"), (F3, 31.0, 23.4, "the guest rooms"), (F3, 0.0, 24.0, "the moon room"), (F3, 66.0, 7.6, "the loft"), (CELLAR, 0.0, 29.0, "the boiler room"),
    (CELLAR, -66.0, 8.0, "the spring cave"), (CELLAR, -125.6, 86.0, "the ledge behind the falls"), (GORGE, -52.0, 77.4, "the river bank"), (GORGE, 40.0, 78.0, "the gorge"), (0.3, -80.0, 75.6, "the open-air bath"), (0.1, -113.0, 28.0, "the little hells"),
    (COURT, 94.4, 42.0, "the water wheel"), (T1 + 1.0, -114.0, -34.6, "the tea house"), (T1, -62.0, -12.4, "the pond"), (T1, -10.0, -25.6, "the raked garden"), (T1, 48.0, -13.0, "the great maple"), (KF, 74.0, -44.0, "the storehouse"),
    (F3, 70.0, -40.4, "the storehouse loft"), (T1, 107.0, -26.0, "the mound of thanked tools"), (SF, 38.6, -83.0, "the lantern workshop"), (T2, -88.0, -82.0, "the bamboo grove"), (T2, 92.0, -76.0, "the drying field"),
    (SHRINE, -103.0, -116.0, "the shrine"), (37.0, 14.0, -117.0, "the stone children"), (DRUM, 104.0, -112.0, "the great drum"),
]

# the rooms the hour's old things keep to: (name, inside its walls, the heights feet are at, somewhere to stand)
PLACES = [
    ("the lobby", rect(-21.7, 21.7, 1.2, 40.8), 0.4, 12.0, (-8.0, F1, 30.6)), ("the hearth room", rect(-44.8, -22.3, 1.2, 40.8), 1.0, 12.0, (-33.0, F1, 9.4)),
    ("the lost luggage", rect(22.3, 44.8, 1.2, 40.8), 1.0, 12.0, (28.0, F1, 12.0)), ("the bath house", rect(-102.8, CHANGING, 1.2, 36.8), -0.6, 12.0, (-76.0, F1, 22.6)),
    ("the changing room", rect(CHANGING, -46.0, 1.2, 36.8), 1.0, 12.0, (-53.0, F1, 20.6)), ("the kitchen", rect(46.0, 90.8, 1.2, 44.8), 1.0, 12.0, (68.0, F1, 24.0)),
    ("the landing", rect(-21.7, 21.7, 1.2, 40.8), 13.6, 25.0, (0.0, F2, 33.6)), ("the music room", rect(-44.8, -22.3, 1.2, 40.8), 13.6, 25.0, (-34.0, F2, 17.0)), ("the go parlour", rect(22.3, 44.8, 1.2, 40.8), 13.6, 25.0, (34.0, F2, 25.4)),
    ("the banquet hall", rect(-102.8, -46.0, 1.2, 36.8), 13.6, 25.0, (-68.6, F2, 16.0)), ("the umbrella room", rect(46.0, 90.8, 1.2, 44.8), 13.6, 26.0, (70.0, F2, 33.4)), ("the loft", rect(46.0, 90.8, 1.2, 13.0), 26.6, 35.0, (66.0, F3, 7.6)),
    ("the kite room", rect(-44.8, -22.3, 14.3, 26.7), 26.6, 38.0, (-30.0, F3, 21.0)), ("the doll room", rect(-44.8, -22.3, 27.3, 40.8), 26.6, 38.0, (-30.0, F3, 34.0)), ("the calligrapher's room", rect(22.3, 44.8, 14.3, 26.7), 26.6, 38.0, (31.0, F3, 23.4)),
    ("the moon room", rect(-13.7, 13.7, 18.3, 40.8), 26.6, 38.0, (0.0, F3, 24.0)), ("the boiler room", BOILER, CELLAR - 0.4, CELLAR_TOP, (0.0, CELLAR, 29.0)), ("the spring cave", rect(-100.0, -38.0, -34.0, 46.0), CELLAR - 2.0, CELLAR_TOP, (-66.0, CELLAR, 8.0)),
    ("the storehouse", KURA, KF - 0.4, 25.0, (74.0, KF, -44.0)), ("the storehouse loft", KURA, F3 - 0.4, 38.0, (70.0, F3, -40.4)), ("the lantern workshop", SHOP, SF - 0.4, 38.0, (38.6, SF, -83.0)), ("the tea house", TEA, T1 + 0.6, T1 + 9.0, (-114.0, T1 + 1.0, -34.6)),
]

# where a hopping thing would be in somebody's way: doorways, the ends of stairs (x, floor, z, how far to keep off)
DOORWAYS = [
    (0.0, GF, 41.0, 8.0), (0.0, F1, 30.0, 7.0), (0.0, F1, 34.0, 7.0), (-22.0, F1, 5.0, 5.0), (-22.0, F1, 29.5, 5.5), (22.0, F1, 5.0, 5.0), (22.0, F1, 29.5, 5.5), (-45.4, F1, 18.0, 5.6), (45.4, F1, 7.0, 5.6), (38.0, F1, 38.4, 6.0),
    (-103.0, F1, 8.0, 5.6), (-79.0, F1, 37.0, 6.4), (-52.0, F1, 37.0, 5.6), (-58.0, F1, 8.2, 5.6), (-58.0, F1, 27.8, 5.6), (-95.5, F1, 33.0, 6.0), (67.0, F1, 45.0, 6.4), (91.4, F1, 32.0, 5.6),
    (0.0, F2, 4.0, 7.0), (-22.0, F2, 9.0, 5.6), (-22.0, F2, 37.4, 4.6), (22.0, F2, 9.0, 5.6), (22.0, F2, 37.4, 4.6), (-45.4, F2, 16.0, 5.6), (-45.4, F2, 31.2, 5.6), (45.4, F2, 30.0, 5.6), (-18.0, F2, 36.6, 5.0), (18.0, F2, 36.6, 5.0), (-94.0, F2, 37.0, 5.6),
    (-56.0, F2, 37.0, 5.6), (-76.0, F2, 1.0, 5.6), (56.0, F2, 1.0, 5.6), (86.0, F2, 33.6, 5.0),
    (14.0, F3, 1.0, 6.0), (0.0, F3, 18.0, 5.6), (-22.0, F3, 7.0, 5.6), (-22.0, F3, 37.4, 4.6), (22.0, F3, 7.0, 5.6), (22.0, F3, 37.4, 4.6), (-38.5, F3, 14.0, 5.0), (38.5, F3, 14.0, 5.0), (-28.5, F3, 27.0, 5.0), (28.5, F3, 27.0, 5.0), (45.4, F3, 7.0, 5.6),
    (0.0, F3, 41.4, 6.0), (-18.0, F3, 13.6, 5.0), (18.0, F3, 13.6, 5.0), (86.0, F3, 11.0, 5.0),
    (29.0, CELLAR, 9.0, 6.0), (38.0, CELLAR, 13.0, 6.0), (-37.0, CELLAR, 20.0, 7.0), (-47.0, CELLAR, 20.0, 7.0), (-1.0, CELLAR, 41.0, 7.0), (-95.5, CELLAR, 8.0, 6.0), (-101.0, CELLAR, 39.0, 7.0),
    (74.0, KF, -25.0, 6.0), (55.0, KF, -30.5, 5.6), (61.0, KF, -51.0, 5.0), (81.0, F3, -51.0, 5.0), (55.0, F3, -40.0, 5.6), (30.0, SF, -75.0, 9.0), (5.0, SF, -87.0, 6.0), (55.0, SF, -87.0, 6.0),
    (-117.0, T1 + 1.0, -25.0, 5.0), (-107.0, T1 + 1.0, -35.0, 5.0), (0.0, COURT, 60.0, 8.0), (0.0, COURT, 70.0, 8.0), (50.0, COURT, 68.0, 6.0), (-126.0, COURT, 21.0, 6.0), (125.0, COURT, 21.0, 6.0), (-126.0, T1, -3.0, 6.0), (125.0, T1, -3.0, 6.0),
    (-39.0, T1, -41.0, 7.0), (113.0, T1, -39.0, 7.0), (-39.0, T2, -64.0, 7.0), (113.0, T2, -65.0, 7.0), (14.0, T2, -65.0, 7.0), (111.0, T2, -79.0, 7.0), (111.0, DRUM, -105.0, 7.0), (-39.0, T2, -104.0, 8.0), (-79.0, SHRINE, -128.0, 7.0),
    (68.0, DRUM, -129.0, 7.0), (-95.0, SHRINE, -127.6, 5.0),
]


def build(b: ArenaArea) -> None:
    rng = random.Random(100)
    _stood[0] = 0
    layers = _land(b)
    _edges(b, rng)
    _vista(b, rng)
    # the houses, then what is in them
    _main_shell(b)
    _porch(b)
    _partitions(b)
    _stairs(b)
    _west_shell(b)
    _east_shell(b)
    _lobby(b)
    _hearth(b)
    _luggage(b)
    _landing(b)
    _music(b)
    _go(b)
    _guest_rooms(b)
    _moon_room(b)
    _bath_house(b)
    _banquet(b)
    _kitchen(b)
    _umbrella_room(b)
    _kura(b)
    _boiler_room(b)
    _spring_cave(b, rng)
    _south_tunnel(b)
    # the hillside behind, from the gardens to the drum
    _gardens(b, layers, rng)
    _covered_bridges(b)
    _hundred_gates(b, layers)
    _terrace(b, layers, rng)
    _pagoda(b, layers["shrine"])
    _shrine(b, layers["shrine"], rng)
    _ridge(b, layers, rng)
    _drum_yard(b, layers["drum"], rng)
    # and what is in front
    _court(b, layers["court"], rng)
    _open_bath(b, layers["court"], rng)
    _hells(b, layers["court"], rng)
    _yard(b, layers["court"], rng)
    _gorge(b, rng)
    _red_bridge(b)
    _road(b, layers["road"], rng)
    _ground(b, layers, rng)
    _rigs(b)
    _meta(b)
    cat.finish(b, "cushions")
