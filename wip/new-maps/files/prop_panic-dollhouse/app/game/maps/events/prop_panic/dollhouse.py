"""The Doll's House -- you are four centimetres tall, and you live in
somebody's doll's house.  Its front has been swung open, and the somebody is
sitting right there on the rug with a leg either side of your front garden.
They want to play.  With you.

One unit is about seven millimetres, so a crayon is a tree, a ruler is a
bridge, the train goes all the way round the world and the ceiling is the
sky.  Plan (north is -z)::

    z -180  ~~~~ the nursery wall; the cat's way along the skirting ~~~~~~~~
    z -140  the train line, round the edge of everything, on a row of books
    z -130  +-- THE BLOCK PALACE --+   +========= THE HOUSE =========+ conser- + the shoe-box
            | three decks of toy   |===| nursery | landing | bedroom | vatory  | garage (the
            | blocks: 11.6, 21.6,  | r | ballroom| gallery | bathroom| its     | seekers' pen)
            | 31.6                 | u | kitchen |  hall   | library | terrace | the marble
    z  -72  +----------------------+ l +==hinge===========hinge======+---------+ run
            | ABC mats             | e  the two leaves of the front stand open either side of
    z  -55  ======== the road printed on the rug, through a gate in each leaf ==============
    z  -42  +-- THE BED ----+      r   mirror pond   |feet|   the bandstand     +-- THE CHEST OF
            | under it, a   |      jig-  |  THE LITTLE ONE  |    the big ruck   |   DRAWERS: socks,
            | cave (17 high)|quilt saw   |  (their legs are |    in the rug     |   jumper stairs,
            | on it, the    |hills       |  hills; the book |    (a tunnel)     |   the tape measure
    z   62  | quilt at 31.6 |            |  is on their lap)|                   |   to the bedroom
    z   76  THE CRAYON FOREST            +------------------+           THE TEA PARTY (a table
            on plasticine hills              THE STATION                 to walk on and under,
    z  132  ~~~~~~~~~~~~~~~~~~~ the toy shelf; the train line ~~~~~~~~~  three plush guests)

Under the floorboards (floor at -14): the jam cellar below the kitchen, the
pipes, the mouse's parlour, a crawlway west that comes up under the bed and
one east past the lost property to a knot hole by the garage.  Up at 31.6 a
second road runs over everything: bed, ruler, leaf, nursery, bedroom, leaf,
tape measure, drawers.

The twist is ``hand`` (app/game/worlds/area_rules/prop_panic/dollhouse.py):
the Little One reaches in, picks things up -- live props, and any hider among
them -- and puts them down in rooms they do not belong in.
"""
from __future__ import annotations

import math
import random
from typing import Any, Dict, List, Sequence, Tuple

from ..kit import ArenaArea, Surfaces, carve, flight, letters, rect, sign_decal, slab, wall, wall_sign
from . import catalogue as cat
from . import furniture as fx
from .catalogue import B, C, K, M, R, S, place, stamp
from .grounds import Layer, Spots, flat, rail, rig, room, wall_with
from .rooms import covering, openings, paint, pen_door, tiled, trim

HALF = (168.0, 132.0)
SKY = {"top": "#d4eeff", "horizon": "#fdf1dc", "sun": [-0.42, 0.62, 0.66], "clouds": 0.5, "tint": "#fff0d0"}
AMBIENT = "#fff2f4"
GROUND = "#dca866"
FOG = 900.0

# ---------------------------------------------------------------- palette
WHITE = "#fdfaf2"
CREAM = "#fbf0d6"
PINK = "#f8a8c2"
PINK_PALE = "#ffd3de"
PINK_DEEP = "#e8779c"
MINT = "#a6e8cc"
MINT_DEEP = "#5fc8a4"
PRIMROSE = "#fff0a4"
SKYBLUE = "#aadcf6"
LILAC = "#d6c4f6"
PEACH = "#ffd4b0"
TEAL = "#2f8c8c"
RED = "#e8402a"
BLUE = "#2a72dc"
YELLOW = "#ffcf2e"
GREEN = "#45b04c"
ORANGE = "#ff8a2a"
PURPLE = "#8a5ad0"
GOLD = "#e8b83a"
SILVER = "#c4cad2"
INK = "#3a3444"
PINE = "#e6bd80"
PINE_DARK = "#c49454"
WOOD = "#b07a48"
WOOD_DARK = "#7a4e2c"
SKIN = "#f2dfbf"
RUG = "#5fc25c"
ROAD = "#8f97a6"
ROOF = "#8a96e6"
ROOF_DARK = "#7482d8"
CARD = "#c89c68"
CARD_DARK = "#a87c4c"
GLOW = "#fff2b8"
TOYS = (RED, BLUE, YELLOW, GREEN, ORANGE, PURPLE)
PASTELS = (MINT, PINK_PALE, PRIMROSE, SKYBLUE, LILAC, PEACH)

# ---------------------------------------------------------------- the plan
T, P = 1.6, 0.8                               # the house's outer walls, its partitions
HX0, HX1, HZ0, HZF = -66.0, 66.0, -130.0, -72.0
IX0, IX1, IZ0 = HX0 + T, HX1 - T, HZ0 + T
BAY = 22.0                                    # the partitions stand at x = +-22
F0, F1, F2, F3 = 2.0, 16.6, 31.6, 46.6        # the floors: ground, first, second, attic
C0, C1, C2 = 15.6, 30.6, 45.6                 # and the ceilings under them
LEAF = 2.4                                    # how thick the opened front is
LEAF_Z = -6.0                                 # where its two leaves end
DEEP = -14.0                                  # the floor under the floorboards
PALACE = 0.5                                  # the ABC mats
A1, A2, A3 = 11.6, 21.6, 31.6                 # the palace's decks
BED_LOW, BED_TOP = 17.0, 31.6
BED = rect(-168.0, -112.0, -42.0, 62.0)
SOCKS = 3.2                                   # the bottom drawer's floor
TABLE = rect(112.0, 150.0, 70.0, 106.0)
TABLE_TOP = 15.0
HALL, PLATFORM = 1.2, 14.0                    # the station
TRACK = 15.0                                  # the train line, all the way round
BOX = rect(118.0, 166.0, -130.0, -98.0)       # the shoe box
BOX_TOP = 13.4
PEN_DOOR = (136.0, 144.0)

# the holes dug for what is under the floorboards: the stairs' shafts first
SHAFT_K = rect(-63.4, -55.4, -118.0, -96.0)   # down from the kitchen
SHAFT_W = rect(-140.0, -118.0, -42.0, -32.0)  # up under the bed
SHAFT_E = rect(88.0, 96.0, -64.0, -42.0)      # up through the knot hole
CELLAR = rect(-63.4, -30.0, -96.0, -78.0)
PIPES = rect(-50.0, -40.0, -78.0, -52.0)
PARLOUR = rect(-64.0, -22.0, -52.0, -24.0)
CRAWL_W = rect(-118.0, -64.0, -42.0, -32.0)
CRAWL_E = rect(-22.0, 30.0, -42.0, -32.0)
LOST = rect(30.0, 62.0, -54.0, -20.0)
CRAWL_F = rect(62.0, 96.0, -42.0, -32.0)
UNDER = [SHAFT_K, SHAFT_W, SHAFT_E, CELLAR, PIPES, PARLOUR, CRAWL_W, CRAWL_E, LOST, CRAWL_F]
HOLE_K = rect(-63.4, -55.4, -118.0, -103.0)   # ... and what of them is open above
HOLE_W = rect(-140.0, -126.0, -42.0, -32.0)
HOLE_E = rect(88.0, 96.0, -64.0, -50.5)


# ------------------------------------------------ the things that belong here
def _face(k: int, w: float, h: float, at: float, y0: float, c: str, dec: str) -> cat.Part:
    """A printed plate on side ``k`` of a block (0 front, then round)."""
    x, z = ((0.0, at), (at, 0.0), (0.0, -at), (-at, 0.0))[k]
    return B(x, y0, z, w, h, 0.06, c, dec=dec, turn=k)


cat.extend("dollhouse", {
    # ---- the sewing box
    "thimble": cat.thing("Thimble", (2.4, 2.9, 2.4), 40, [
        C(0.0, 0.0, 0.0, 2.4, 0.4, 2.4, SILVER, m="metal"),
        C(0.0, 0.4, 0.0, 2.1, 1.9, 2.1, SILVER, m="metal", dec="dh_thimble", wrap=True),
        C(0.0, 2.3, 0.0, 1.8, 0.4, 1.8, "#d4d9df", m="metal"),
        C(0.0, 2.7, 0.0, 1.3, 0.2, 1.3, "#dfe3e8", m="metal")], speed=1.05, tags=["metal"]),
    "reel": cat.thing("Cotton reel", (2.4, 3.0, 2.4), 45, [
        C(0.0, 0.0, 0.0, 2.4, 0.45, 2.4, PINE), C(0.0, 0.45, 0.0, 1.9, 2.1, 1.9, RED, dec="strands", wrap=True),
        C(0.0, 2.55, 0.0, 2.4, 0.4, 2.4, PINE), C(0.0, 2.95, 0.0, 0.7, 0.05, 0.7, WOOD_DARK)], tags=["sew"]),
    "reel_blue": cat.thing("Cotton reel", (2.4, 3.0, 2.4), 45, [
        C(0.0, 0.0, 0.0, 2.4, 0.45, 2.4, PINE), C(0.0, 0.45, 0.0, 1.9, 2.1, 1.9, BLUE, dec="strands", wrap=True),
        C(0.0, 2.55, 0.0, 2.4, 0.4, 2.4, PINE), C(0.0, 2.95, 0.0, 0.7, 0.05, 0.7, WOOD_DARK)], tags=["sew"]),
    "button": cat.thing("Big button", (2.8, 0.7, 2.8), 25, [
        C(0.0, 0.0, 0.0, 2.8, 0.5, 2.8, YELLOW), C(0.0, 0.5, 0.0, 2.8, 0.1, 2.8, "#e8b81e"),
        C(0.0, 0.6, 0.0, 2.1, 0.04, 2.1, YELLOW), C(-0.4, 0.64, -0.4, 0.42, 0.04, 0.42, WOOD_DARK),
        C(0.4, 0.64, -0.4, 0.42, 0.04, 0.42, WOOD_DARK), C(-0.4, 0.64, 0.4, 0.42, 0.04, 0.42, WOOD_DARK),
        C(0.4, 0.64, 0.4, 0.42, 0.04, 0.42, WOOD_DARK)], speed=1.15, tags=["small", "sew"]),
    "safety_pin": cat.thing("Safety pin", (0.8, 3.6, 1.6), 25, [
        B(0.0, 0.0, 0.0, 0.8, 0.3, 1.6, "#d8dde3", m="metal"), B(0.0, 0.3, -0.6, 0.2, 2.5, 0.2, "#d8dde3", m="metal"),
        B(0.0, 0.3, 0.6, 0.2, 2.5, 0.2, "#d8dde3", m="metal"), R(0.0, 2.7, 0.0, 0.6, 0.9, 1.6, PINK_DEEP),
        C(0.0, 0.3, 0.0, 0.5, 0.3, 0.5, "#d8dde3", m="metal")], speed=1.1, tags=["metal", "sew"]),
    # ---- the plaster dinner
    "ham": cat.thing("Plaster ham", (2.5, 1.7, 1.8), 40, [
        C(0.0, 0.0, 0.0, 1.8, 0.16, 1.8, WHITE), R(-0.15, 0.16, 0.0, 1.7, 1.2, 1.3, "#e88a92"),
        B(0.88, 0.5, 0.0, 0.5, 0.4, 0.4, CREAM), S(1.05, 0.45, 0.0, 0.4, 0.55, 0.55, CREAM),
        B(-0.15, 1.36, 0.0, 1.2, 0.06, 1.0, "#c8646e"), S(-0.6, 0.16, 0.7, 0.4, 0.3, 0.36, GREEN),
        S(0.2, 0.16, 0.72, 0.4, 0.3, 0.32, GREEN), B(-1.02, 0.5, 0.0, 0.06, 0.7, 0.8, "#ffd9d2")], tags=["food"]),
    "lobster": cat.thing("Plaster lobster", (3.2, 1.0, 2.4), 35, [
        C(0.0, 0.0, 0.0, 2.4, 0.14, 2.4, WHITE), B(0.0, 0.14, 0.0, 1.4, 0.45, 0.8, "#e83a24"),
        B(0.0, 0.59, 0.0, 1.0, 0.14, 0.6, "#ff5a3c"), B(-0.9, 0.14, 0.0, 0.4, 0.34, 0.66, "#e83a24"),
        B(-1.25, 0.14, 0.0, 0.3, 0.26, 0.9, "#ff5a3c"), B(0.95, 0.14, 0.62, 0.7, 0.3, 0.3, "#e83a24"),
        B(0.95, 0.14, -0.62, 0.7, 0.3, 0.3, "#e83a24"), B(1.35, 0.14, 0.8, 0.5, 0.34, 0.5, "#ff5a3c"),
        B(1.35, 0.14, -0.8, 0.5, 0.34, 0.5, "#ff5a3c"), B(0.62, 0.73, 0.2, 0.16, 0.2, 0.16, INK),
        B(0.62, 0.73, -0.2, 0.16, 0.2, 0.16, INK)], tags=["food", "small"]),
    "jelly": cat.thing("Plaster jelly", (1.9, 2.0, 1.9), 30, [
        C(0.0, 0.0, 0.0, 1.9, 0.14, 1.9, WHITE), C(0.0, 0.14, 0.0, 1.6, 0.5, 1.6, "#f05a8a"),
        C(0.0, 0.64, 0.0, 1.3, 0.45, 1.3, "#ff7aa4"), C(0.0, 1.09, 0.0, 0.9, 0.4, 0.9, "#f05a8a"),
        S(0.0, 1.49, 0.0, 0.42, 0.42, 0.42, RED)], speed=1.1, tags=["food", "small"]),
    "wood_fruit": cat.thing("Wooden apple", (1.8, 2.1, 1.8), 30, [
        S(0.0, 0.0, 0.0, 1.8, 1.7, 1.8, RED), C(0.0, 1.55, 0.0, 0.18, 0.55, 0.18, WOOD_DARK),
        R(0.4, 1.6, 0.0, 0.7, 0.12, 0.4, GREEN)], speed=1.1, tags=["food", "small"]),
    "wood_pear": cat.thing("Wooden pear", (1.6, 2.6, 1.6), 30, [
        S(0.0, 0.0, 0.0, 1.6, 1.6, 1.6, "#c8d83a"), S(0.0, 0.95, 0.0, 1.05, 1.2, 1.05, "#d4e24a"),
        C(0.0, 2.05, 0.0, 0.16, 0.5, 0.16, WOOD_DARK), R(0.34, 2.1, 0.0, 0.6, 0.12, 0.36, GREEN)],
        speed=1.1, tags=["food"]),
    "toy_cup": cat.thing("Toy tea cup", (2.6, 1.8, 2.2), 25, [
        C(0.0, 0.0, 0.0, 2.2, 0.16, 2.2, WHITE), C(0.0, 0.16, 0.0, 1.0, 0.2, 1.0, WHITE),
        C(0.0, 0.36, 0.0, 1.6, 1.3, 1.6, SKYBLUE), C(0.0, 1.66, 0.0, 1.7, 0.12, 1.7, WHITE),
        C(0.0, 1.78, 0.0, 1.4, 0.02, 1.4, "#b0683a"), B(1.0, 0.7, 0.0, 0.5, 0.18, 0.3, SKYBLUE),
        B(1.0, 1.3, 0.0, 0.5, 0.18, 0.3, SKYBLUE), B(1.18, 0.88, 0.0, 0.18, 0.42, 0.3, SKYBLUE)],
        speed=1.12, tags=["small"]),
    "toy_pot": cat.thing("Toy saucepan", (3.0, 1.7, 1.9), 40, [
        C(0.55, 0.0, 0.0, 1.8, 1.2, 1.8, RED, m="metal"), C(0.55, 1.2, 0.0, 1.9, 0.14, 1.9, "#ff7a5a", m="metal"),
        S(0.55, 1.3, 0.0, 0.4, 0.4, 0.4, INK), B(-0.9, 0.8, 0.0, 1.2, 0.26, 0.4, INK)], tags=["metal"]),
    "egg_cup": cat.thing("Egg in a cup", (1.6, 2.9, 1.6), 30, [
        C(0.0, 0.0, 0.0, 1.4, 0.2, 1.4, BLUE), C(0.0, 0.2, 0.0, 0.5, 0.5, 0.5, BLUE),
        M("bowl", 0.0, 0.7, 0.0, 1.6, 0.9, 1.6, BLUE), M("egg", 0.0, 1.0, 0.0, 1.25, 1.85, 1.25, "#fbe6c8")],
        speed=1.08, tags=["food"]),
    "candle": cat.thing("Birthday candle", (1.2, 3.8, 1.2), 25, [
        C(0.0, 0.0, 0.0, 1.2, 0.3, 1.2, PINK_DEEP), C(0.0, 0.3, 0.0, 0.9, 0.3, 0.9, PINK),
        C(0.0, 0.6, 0.0, 0.5, 2.3, 0.5, WHITE, dec="xm_candystripe", wrap=True), C(0.0, 2.9, 0.0, 0.08, 0.2, 0.08, INK),
        K(0.0, 3.05, 0.0, 0.4, 0.75, 0.4, "#ffb02e", m="neon")], speed=1.1),
    # ---- the matchbox furniture
    "matchbox_drawers": cat.thing("Matchbox drawers", (2.5, 3.5, 1.8), 65, [
        B(0.0, 0.0, -0.1, 2.5, 1.1, 1.6, YELLOW), B(0.0, 1.14, -0.1, 2.5, 1.1, 1.6, SKYBLUE),
        B(0.0, 2.28, -0.1, 2.5, 1.1, 1.6, PINK), B(0.0, 0.14, 0.72, 2.2, 0.82, 0.04, CREAM, dec="dh_match"),
        B(0.0, 1.28, 0.72, 2.2, 0.82, 0.04, CREAM, dec="dh_match"), B(0.0, 2.42, 0.72, 2.2, 0.82, 0.04, CREAM, dec="dh_match"),
        S(0.0, 0.42, 0.75, 0.26, 0.26, 0.22, GOLD, m="metal"), S(0.0, 1.56, 0.75, 0.26, 0.26, 0.22, GOLD, m="metal"),
        S(0.0, 2.7, 0.75, 0.26, 0.26, 0.22, GOLD, m="metal")], speed=0.95, tags=["furniture"]),
    "tin_bath": cat.thing("Tiny bath", (3.5, 2.0, 2.0), 70, [
        B(-1.2, 0.0, -0.6, 0.3, 0.3, 0.3, GOLD), B(1.2, 0.0, -0.6, 0.3, 0.3, 0.3, GOLD),
        B(-1.2, 0.0, 0.6, 0.3, 0.3, 0.3, GOLD), B(1.2, 0.0, 0.6, 0.3, 0.3, 0.3, GOLD),
        R(0.0, 0.3, 0.0, 3.2, 1.2, 1.8, WHITE), B(0.0, 1.5, 0.9, 3.4, 0.2, 0.2, WHITE), B(0.0, 1.5, -0.9, 3.4, 0.2, 0.2, WHITE),
        B(1.6, 1.5, 0.0, 0.2, 0.2, 1.6, WHITE), B(-1.6, 1.5, 0.0, 0.2, 0.2, 1.6, WHITE),
        B(0.0, 1.5, 0.0, 3.0, 0.06, 1.6, "#8ad0f0"), C(-1.35, 1.7, 0.0, 0.2, 0.3, 0.2, GOLD, m="metal")],
        speed=0.92, tags=["bath"]),
    "stamp": cat.thing("Portrait stamp", (2.2, 3.2, 1.2), 30, [
        B(-0.7, 0.0, 0.2, 0.2, 1.0, 0.2, PINE), B(0.7, 0.0, 0.2, 0.2, 1.0, 0.2, PINE),
        B(0.0, 0.0, -0.45, 0.2, 2.4, 0.2, PINE), B(0.0, 0.8, 0.2, 1.8, 0.2, 0.5, PINE),
        B(0.0, 1.0, 0.1, 2.2, 2.2, 0.1, WHITE, dec="dh_stamp1")], speed=1.05, tags=["picture"]),
    "stamp_snail": cat.thing("Portrait stamp", (2.2, 3.2, 1.2), 30, [
        B(-0.7, 0.0, 0.2, 0.2, 1.0, 0.2, PINE), B(0.7, 0.0, 0.2, 0.2, 1.0, 0.2, PINE),
        B(0.0, 0.0, -0.45, 0.2, 2.4, 0.2, PINE), B(0.0, 0.8, 0.2, 1.8, 0.2, 0.5, PINE),
        B(0.0, 1.0, 0.1, 2.2, 2.2, 0.1, WHITE, dec="dh_stamp2")], speed=1.05, tags=["picture"]),
    "watch_clock": cat.thing("Wristwatch clock", (1.8, 6.2, 1.0), 80, [
        B(0.0, 0.0, 0.0, 1.8, 0.4, 1.0, WOOD_DARK), B(0.0, 0.4, 0.0, 1.0, 5.6, 0.3, "#8a4a2a", dec="leather"),
        M("disc", 0.0, 3.1, 0.12, 1.8, 1.8, 0.5, GOLD, m="metal"), M("disc", 0.0, 3.25, 0.36, 1.5, 1.5, 0.1, WHITE, dec="clockface"),
        B(0.0, 5.3, 0.2, 1.2, 0.3, 0.16, GOLD, m="metal"), B(0.0, 1.0, 0.18, 0.2, 0.2, 0.06, WOOD_DARK),
        B(0.0, 1.6, 0.18, 0.2, 0.2, 0.06, WOOD_DARK)], speed=0.9, tags=["clock"]),
    "upright": cat.thing("Tiny piano", (3.1, 3.3, 1.8), 85, [
        B(0.0, 0.0, -0.4, 3.0, 3.1, 1.0, "#b8447a"), B(0.0, 3.1, -0.4, 3.1, 0.2, 1.0, "#8a2a5a"),
        B(0.0, 1.3, 0.4, 3.0, 0.3, 0.7, "#8a2a5a"), B(0.0, 1.6, 0.45, 2.7, 0.08, 0.56, WHITE, dec="dh_keys", wrap=True),
        B(-1.3, 0.0, 0.6, 0.24, 1.3, 0.24, "#8a2a5a"), B(1.3, 0.0, 0.6, 0.24, 1.3, 0.24, "#8a2a5a"),
        B(0.0, 1.9, 0.14, 1.4, 0.9, 0.08, CREAM, dec="jl_staves"), S(-1.2, 2.2, 0.16, 0.3, 0.4, 0.3, GOLD, m="metal"),
        S(1.2, 2.2, 0.16, 0.3, 0.4, 0.3, GOLD, m="metal")], speed=0.88, tags=["music"]),
    # ---- the toy box
    "dolly": cat.thing("Dolly", (2.0, 4.8, 1.4), 45, [
        B(-0.34, 0.0, 0.0, 0.42, 1.3, 0.42, SKIN), B(0.34, 0.0, 0.0, 0.42, 1.3, 0.42, SKIN),
        B(-0.34, 0.0, 0.1, 0.5, 0.3, 0.7, RED), B(0.34, 0.0, 0.1, 0.5, 0.3, 0.7, RED),
        K(0.0, 1.1, 0.0, 2.0, 2.3, 1.4, PINK_DEEP), B(0.0, 2.2, 0.0, 0.9, 1.1, 0.6, PINK_DEEP),
        B(-0.66, 2.3, 0.0, 0.32, 1.1, 0.36, SKIN), B(0.66, 2.3, 0.0, 0.32, 1.1, 0.36, SKIN),
        R(0.0, 3.35, 0.0, 1.1, 1.05, 1.0, SKIN), R(0.0, 3.6, -0.2, 1.4, 1.1, 0.9, "#e8a83a"),
        B(-0.72, 3.0, -0.1, 0.3, 0.9, 0.3, "#e8a83a"), B(0.72, 3.0, -0.1, 0.3, 0.9, 0.3, "#e8a83a"),
        B(0.0, 4.55, 0.1, 0.8, 0.24, 0.2, SKYBLUE)], tags=["doll"]),
    "peg_doll": cat.thing("Clothes-peg doll", (1.2, 3.9, 1.2), 30, [
        B(-0.24, 0.0, 0.0, 0.3, 1.1, 0.5, PINE), B(0.24, 0.0, 0.0, 0.3, 1.1, 0.5, PINE),
        C(0.0, 0.9, 0.0, 1.2, 1.3, 1.2, BLUE, dec="jl_gingham", wrap=True), C(0.0, 2.2, 0.0, 0.7, 0.6, 0.7, PINE),
        S(0.0, 2.7, 0.0, 1.0, 1.0, 1.0, PINE), C(0.0, 3.5, 0.0, 1.1, 0.14, 1.1, RED), C(0.0, 3.64, 0.0, 0.6, 0.26, 0.6, RED)],
        speed=1.1, tags=["doll"]),
    "tin_soldier": cat.thing("Tin soldier", (1.5, 4.5, 1.3), 45, [
        C(0.0, 0.0, 0.0, 1.3, 0.2, 1.3, GREEN), B(-0.24, 0.2, 0.0, 0.36, 1.3, 0.4, INK), B(0.24, 0.2, 0.0, 0.36, 1.3, 0.4, INK),
        B(0.0, 1.5, 0.0, 1.0, 1.3, 0.6, RED), B(0.0, 1.5, 0.31, 0.16, 1.3, 0.04, WHITE), B(-0.6, 1.6, 0.0, 0.26, 1.1, 0.4, RED),
        B(0.6, 1.6, 0.0, 0.26, 1.1, 0.4, RED), R(0.0, 2.8, 0.0, 0.7, 0.6, 0.66, SKIN), R(0.0, 3.3, 0.0, 0.94, 1.2, 0.9, INK),
        B(0.66, 1.9, 0.4, 0.14, 2.5, 0.14, WOOD_DARK)], tags=["metal", "soldier"]),
    "abc_block": cat.thing("ABC block", (2.6, 2.6, 2.6), 60, [
        B(0.0, 0.0, 0.0, 2.48, 2.6, 2.48, PINE), _face(0, 2.2, 2.2, 1.27, 0.2, RED, "dh_a"),
        _face(1, 2.2, 2.2, 1.27, 0.2, BLUE, "dh_b"), _face(2, 2.2, 2.2, 1.27, 0.2, GREEN, "dh_c"),
        _face(3, 2.2, 2.2, 1.27, 0.2, YELLOW, "dh_d")], tags=["block"]),
    "abc_block_b": cat.thing("ABC block", (2.6, 2.6, 2.6), 60, [
        B(0.0, 0.0, 0.0, 2.48, 2.6, 2.48, PINE), _face(0, 2.2, 2.2, 1.27, 0.2, BLUE, "dh_b"),
        _face(1, 2.2, 2.2, 1.27, 0.2, PURPLE, "dh_o"), _face(2, 2.2, 2.2, 1.27, 0.2, ORANGE, "dh_l"),
        _face(3, 2.2, 2.2, 1.27, 0.2, RED, "dh_a")], tags=["block"]),
    "crayon": cat.thing("Crayon", (1.3, 5.8, 1.3), 35, [
        C(0.0, 0.0, 0.0, 1.2, 4.4, 1.2, RED), C(0.0, 0.5, 0.0, 1.3, 3.2, 1.3, "#ff6a52", dec="dh_wrapper", wrap=True),
        C(0.0, 4.4, 0.0, 0.8, 0.2, 0.8, RED), K(0.0, 4.6, 0.0, 0.8, 1.1, 0.8, RED)], speed=1.05, tags=["crayon"]),
    "crayon_blue": cat.thing("Crayon", (1.3, 5.8, 1.3), 35, [
        C(0.0, 0.0, 0.0, 1.2, 4.4, 1.2, BLUE), C(0.0, 0.5, 0.0, 1.3, 3.2, 1.3, "#5a94ea", dec="dh_wrapper", wrap=True),
        C(0.0, 4.4, 0.0, 0.8, 0.2, 0.8, BLUE), K(0.0, 4.6, 0.0, 0.8, 1.1, 0.8, BLUE)], speed=1.05, tags=["crayon"]),
    "crayon_yellow": cat.thing("Crayon", (1.3, 5.8, 1.3), 35, [
        C(0.0, 0.0, 0.0, 1.2, 4.4, 1.2, YELLOW), C(0.0, 0.5, 0.0, 1.3, 3.2, 1.3, "#ffe07a", dec="dh_wrapper", wrap=True),
        C(0.0, 4.4, 0.0, 0.8, 0.2, 0.8, YELLOW), K(0.0, 4.6, 0.0, 0.8, 1.1, 0.8, YELLOW)], speed=1.05, tags=["crayon"]),
    "marble": cat.thing("Marble", (1.9, 1.9, 1.9), 35, [
        S(0.0, 0.0, 0.0, 1.9, 1.9, 1.9, "#7ad0ff", m="metal"), S(0.0, 0.3, 0.32, 0.9, 1.3, 1.26, ORANGE),
        S(0.4, 1.2, 0.5, 0.3, 0.3, 0.3, WHITE, m="neon")], speed=1.18, tags=["small", "not_metal"]),
    "humming_top": cat.thing("Humming top", (2.4, 2.9, 2.4), 40, [
        C(0.0, 0.0, 0.0, 0.3, 0.4, 0.3, SILVER, m="metal"), C(0.0, 0.4, 0.0, 1.2, 0.4, 1.2, BLUE, m="metal"),
        C(0.0, 0.8, 0.0, 2.0, 0.4, 2.0, YELLOW, m="metal"), C(0.0, 1.2, 0.0, 2.4, 0.4, 2.4, RED, m="metal"),
        C(0.0, 1.6, 0.0, 1.7, 0.4, 1.7, YELLOW, m="metal"), C(0.0, 2.0, 0.0, 0.3, 0.5, 0.3, SILVER, m="metal"),
        S(0.0, 2.4, 0.0, 0.5, 0.5, 0.5, RED)], speed=1.15, tags=["metal"]),
    "jack": cat.thing("Jack, out of his box", (2.1, 5.0, 2.1), 55, [
        B(0.0, 0.0, 0.0, 2.0, 1.8, 2.0, PURPLE), _face(0, 1.6, 1.4, 1.02, 0.2, YELLOW, "dh_star"),
        _face(1, 1.6, 1.4, 1.02, 0.2, YELLOW, "dh_star"), _face(2, 1.6, 1.4, 1.02, 0.2, YELLOW, "dh_star"),
        _face(3, 1.6, 1.4, 1.02, 0.2, YELLOW, "dh_star"), C(0.0, 1.8, 0.0, 1.0, 0.16, 1.0, SILVER, m="metal"),
        C(0.0, 2.1, 0.0, 1.0, 0.16, 1.0, SILVER, m="metal"), C(0.0, 2.4, 0.0, 1.0, 0.16, 1.0, SILVER, m="metal"),
        C(0.0, 1.8, 0.0, 0.5, 0.9, 0.5, "#a8aeb8", m="metal"), C(0.0, 2.7, 0.0, 1.8, 0.3, 1.8, WHITE),
        S(0.0, 2.9, 0.0, 1.3, 1.25, 1.3, SKIN), K(0.0, 3.95, 0.0, 1.1, 0.8, 1.1, RED), S(0.0, 4.62, 0.0, 0.36, 0.36, 0.36, YELLOW)],
        tags=["toy"]),
    "die": cat.thing("Dice", (1.8, 1.8, 1.8), 40, [
        B(0.0, 0.0, 0.0, 1.8, 1.8, 1.8, WHITE, dec="dh_pips", wrap=True)], speed=1.15, tags=["small"]),
    "domino": cat.thing("Domino", (1.7, 3.3, 0.7), 40, [
        B(0.0, 0.0, 0.0, 1.7, 3.3, 0.56, INK), B(0.0, 0.1, 0.3, 1.54, 3.1, 0.04, INK, dec="dh_domino"),
        B(0.0, 0.1, -0.3, 1.54, 3.1, 0.04, INK)], speed=1.05, tags=["block"]),
    "skittle": cat.thing("Wooden skittle", (1.2, 3.6, 1.2), 30, [
        C(0.0, 0.0, 0.0, 1.0, 0.3, 1.0, PINE), C(0.0, 0.3, 0.0, 1.2, 1.3, 1.2, PINE), C(0.0, 1.6, 0.0, 0.8, 0.5, 0.8, RED),
        C(0.0, 2.1, 0.0, 0.6, 0.5, 0.6, PINE), S(0.0, 2.5, 0.0, 1.0, 1.1, 1.0, PINE)], speed=1.1, tags=["toy"]),
    "jigsaw": cat.thing("Jigsaw piece", (2.7, 2.7, 0.7), 35, [
        B(-0.2, 0.0, 0.0, 2.2, 2.1, 0.5, SKYBLUE), M("disc", -0.2, 1.75, 0.0, 0.9, 0.9, 0.5, SKYBLUE),
        M("disc", 1.0, 0.6, 0.0, 0.7, 0.8, 0.5, SKYBLUE), B(-0.2, 0.1, 0.27, 2.0, 1.9, 0.06, SKYBLUE, dec="dh_cloud"),
        B(-0.2, 0.0, 0.0, 2.3, 0.14, 0.7, "#8ac4e8")], speed=1.08, tags=["toy"]),
    "playing_card": cat.thing("Playing card", (2.3, 3.4, 0.9), 25, [
        B(0.0, 0.0, 0.0, 1.0, 0.3, 0.9, PINE), B(0.0, 0.14, 0.0, 2.3, 3.26, 0.12, WHITE),
        B(0.0, 0.2, 0.08, 2.14, 3.1, 0.04, WHITE, dec="dh_queen"), B(0.0, 0.2, -0.08, 2.14, 3.1, 0.04, RED)],
        speed=1.12, tags=["toy"]),
    "clock_mouse": cat.thing("Wind-up mouse", (1.6, 1.9, 3.2), 35, [
        B(0.0, 0.2, 0.1, 1.4, 1.1, 2.0, "#a8a4c8"), B(0.0, 1.3, 0.0, 1.0, 0.2, 1.4, "#b8b4d4"),
        B(0.0, 0.3, 1.25, 0.9, 0.7, 0.5, "#b8b4d4"), B(0.0, 0.5, 1.53, 0.26, 0.26, 0.14, PINK_DEEP),
        B(-0.55, 1.2, 0.8, 0.5, 0.6, 0.14, PINK), B(0.55, 1.2, 0.8, 0.5, 0.6, 0.14, PINK),
        B(-0.3, 1.0, 1.48, 0.16, 0.2, 0.08, INK), B(0.3, 1.0, 1.48, 0.16, 0.2, 0.08, INK),
        B(0.0, 0.3, -1.25, 0.14, 0.14, 0.7, PINK), B(0.0, 1.5, -0.3, 0.14, 0.4, 0.14, GOLD, m="metal"),
        B(-0.6, 0.0, 0.7, 0.24, 0.4, 0.4, INK), B(0.6, 0.0, 0.7, 0.24, 0.4, 0.4, INK),
        B(-0.6, 0.0, -0.6, 0.24, 0.4, 0.4, INK), B(0.6, 0.0, -0.6, 0.24, 0.4, 0.4, INK)], speed=1.2, tags=["toy"]),
    "little_rocker": cat.thing("Little rocking horse", (1.6, 3.8, 3.5), 75, [
        B(-0.6, 0.0, 0.0, 0.24, 0.26, 3.4, RED), B(0.6, 0.0, 0.0, 0.24, 0.26, 3.4, RED),
        B(0.0, 0.26, 1.1, 1.5, 0.16, 0.3, RED), B(0.0, 0.26, -1.1, 1.5, 0.16, 0.3, RED),
        B(-0.4, 0.4, 0.8, 0.34, 1.2, 0.36, WHITE), B(0.4, 0.4, 0.8, 0.34, 1.2, 0.36, WHITE),
        B(-0.4, 0.4, -0.8, 0.34, 1.2, 0.36, WHITE), B(0.4, 0.4, -0.8, 0.34, 1.2, 0.36, WHITE),
        B(0.0, 1.5, 0.0, 1.2, 1.0, 2.2, WHITE, dec="dh_dapple", wrap=True), B(0.0, 2.5, -0.1, 1.0, 0.24, 0.9, RED),
        B(0.0, 2.2, 1.0, 0.7, 1.2, 0.6, WHITE), B(0.0, 2.9, 1.35, 0.76, 0.7, 0.7, WHITE), B(0.0, 2.8, 0.7, 0.2, 1.0, 0.3, INK),
        B(0.0, 1.4, -1.25, 0.3, 1.1, 0.3, INK), B(-0.2, 3.6, 1.2, 0.18, 0.2, 0.18, WHITE), B(0.2, 3.6, 1.2, 0.18, 0.2, 0.18, WHITE)],
        speed=0.95, tags=["toy"]),
    "pull_duck": cat.thing("Pull-along duck", (1.6, 2.4, 3.0), 45, [
        B(0.0, 0.4, 0.0, 1.0, 0.2, 2.4, RED), M("disc", -0.65, 0.0, 0.8, 0.8, 0.8, 0.24, BLUE, turn=1),
        M("disc", 0.65, 0.0, 0.8, 0.8, 0.8, 0.24, BLUE, turn=1), M("disc", -0.65, 0.0, -0.8, 0.8, 0.8, 0.24, BLUE, turn=1),
        M("disc", 0.65, 0.0, -0.8, 0.8, 0.8, 0.24, BLUE, turn=1), B(0.0, 0.6, -0.1, 1.1, 0.9, 1.8, YELLOW),
        B(0.0, 0.9, -1.1, 0.7, 0.5, 0.4, YELLOW), B(0.0, 1.4, 0.6, 0.8, 0.9, 0.8, YELLOW), B(0.0, 1.6, 1.15, 0.5, 0.24, 0.4, ORANGE),
        B(-0.38, 1.9, 0.75, 0.1, 0.2, 0.2, INK), B(0.38, 1.9, 0.75, 0.1, 0.2, 0.2, INK),
        B(-0.6, 0.8, -0.1, 0.14, 0.5, 1.0, "#ffe07a"), B(0.6, 0.8, -0.1, 0.14, 0.5, 1.0, "#ffe07a")], speed=1.05, tags=["toy"]),
    "button_bear": cat.thing("Button-eyed bear", (2.6, 3.6, 2.2), 75, [
        B(0.0, 0.3, -0.1, 1.6, 1.6, 1.2, "#c88a4a"), B(0.0, 0.5, 0.52, 1.0, 1.1, 0.06, "#ecc48c"),
        B(-0.55, 0.0, 0.5, 0.7, 0.7, 1.2, "#c88a4a"), B(0.55, 0.0, 0.5, 0.7, 0.7, 1.2, "#c88a4a"),
        B(-1.05, 0.7, 0.1, 0.5, 1.1, 0.6, "#b87a3c"), B(1.05, 0.7, 0.1, 0.5, 1.1, 0.6, "#b87a3c"),
        B(0.0, 1.9, 0.0, 1.5, 1.3, 1.2, "#c88a4a"), B(0.0, 2.0, 0.66, 0.7, 0.5, 0.2, "#ecc48c"),
        B(0.0, 2.3, 0.78, 0.26, 0.2, 0.1, INK), B(-0.4, 2.62, 0.63, 0.28, 0.28, 0.08, INK), B(0.4, 2.62, 0.63, 0.28, 0.28, 0.08, BLUE),
        B(-0.6, 3.1, 0.0, 0.5, 0.5, 0.3, "#b87a3c"), B(0.6, 3.1, 0.0, 0.5, 0.5, 0.3, "#b87a3c"),
        B(0.0, 1.75, 0.6, 0.9, 0.3, 0.14, RED)], tags=["plush"]),
    "floppy_bunny": cat.thing("Floppy rabbit", (2.2, 4.4, 1.9), 60, [
        B(0.0, 0.2, 0.0, 1.4, 1.7, 1.1, PINK), B(0.0, 0.4, 0.57, 0.9, 1.1, 0.06, WHITE), B(-0.45, 0.0, 0.4, 0.6, 0.5, 1.1, PINK),
        B(0.45, 0.0, 0.4, 0.6, 0.5, 1.1, PINK), B(-0.88, 0.6, 0.0, 0.4, 1.2, 0.5, PINK), B(0.88, 0.6, 0.0, 0.4, 1.2, 0.5, PINK),
        B(0.0, 1.9, 0.0, 1.3, 1.2, 1.1, PINK), B(0.0, 2.1, 0.59, 0.5, 0.36, 0.1, WHITE), B(-0.32, 2.5, 0.57, 0.2, 0.24, 0.06, INK),
        B(0.32, 2.5, 0.57, 0.2, 0.24, 0.06, INK), B(-0.38, 3.1, 0.0, 0.4, 1.3, 0.24, PINK), B(0.5, 3.1, 0.0, 0.4, 0.8, 0.24, PINK),
        B(0.78, 3.4, 0.0, 0.3, 0.5, 0.24, PINK_PALE), B(0.0, 0.5, -0.75, 0.5, 0.5, 0.4, WHITE)], speed=1.05, tags=["plush"]),
    "dust_bunny": cat.thing("Dust bunny", (1.9, 2.1, 2.3), 20, [
        B(0.0, 0.0, 0.0, 1.7, 1.1, 1.9, "#b8b2c0"), B(0.0, 1.1, -0.1, 1.3, 0.3, 1.4, "#c8c2ce"), B(0.0, 0.4, 1.0, 1.0, 0.8, 0.24, "#c8c2ce"),
        B(-0.4, 1.3, 0.4, 0.3, 0.8, 0.24, "#a8a2b2"), B(0.4, 1.3, 0.4, 0.3, 0.8, 0.24, "#a8a2b2"),
        B(-0.3, 0.8, 1.13, 0.16, 0.2, 0.04, INK), B(0.3, 0.8, 1.13, 0.16, 0.2, 0.04, INK), B(0.0, 0.4, -1.05, 0.6, 0.6, 0.2, WHITE),
        B(-0.88, 0.3, -0.2, 0.12, 0.5, 0.8, "#d0cad6"), B(0.88, 0.2, 0.3, 0.12, 0.5, 0.8, "#a8a2b2")], speed=1.2, tags=["dust"]),
    "toy_engine": cat.thing("Wooden engine", (1.9, 2.8, 3.5), 70, [
        B(0.0, 0.5, 0.0, 1.5, 0.3, 3.3, INK), M("disc", -0.8, 0.0, 1.0, 1.0, 1.0, 0.24, YELLOW, turn=1),
        M("disc", 0.8, 0.0, 1.0, 1.0, 1.0, 0.24, YELLOW, turn=1), M("disc", -0.8, 0.0, -1.0, 1.0, 1.0, 0.24, YELLOW, turn=1),
        M("disc", 0.8, 0.0, -1.0, 1.0, 1.0, 0.24, YELLOW, turn=1), B(0.0, 0.8, 0.6, 1.2, 1.1, 1.9, GREEN),
        B(0.0, 0.8, -0.95, 1.5, 1.6, 1.2, RED), B(0.0, 2.4, -0.95, 1.8, 0.2, 1.5, INK), C(0.0, 1.9, 1.1, 0.5, 0.8, 0.5, INK),
        S(0.0, 1.8, 0.3, 0.5, 0.5, 0.5, GOLD, m="metal"), B(0.0, 0.5, 1.68, 1.4, 0.4, 0.1, RED)], speed=1.05, tags=["train"]),
    "wooden_car": cat.thing("Wooden car", (1.9, 1.8, 3.2), 60, [
        R(0.0, 0.4, 0.0, 1.5, 0.7, 3.2, BLUE), R(0.0, 1.0, -0.2, 1.3, 0.8, 1.6, SKYBLUE),
        M("disc", -0.8, 0.0, 1.0, 0.9, 0.9, 0.24, INK, turn=1), M("disc", 0.8, 0.0, 1.0, 0.9, 0.9, 0.24, INK, turn=1),
        M("disc", -0.8, 0.0, -1.0, 0.9, 0.9, 0.24, INK, turn=1), M("disc", 0.8, 0.0, -1.0, 0.9, 0.9, 0.24, INK, turn=1)],
        speed=1.12, tags=["car"]),
    "pram": cat.thing("Doll's pram", (1.9, 3.6, 3.4), 65, [
        M("disc", -0.8, 0.0, 0.9, 1.1, 1.1, 0.16, SILVER, turn=1), M("disc", 0.8, 0.0, 0.9, 1.1, 1.1, 0.16, SILVER, turn=1),
        M("disc", -0.8, 0.0, -0.7, 1.1, 1.1, 0.16, SILVER, turn=1), M("disc", 0.8, 0.0, -0.7, 1.1, 1.1, 0.16, SILVER, turn=1),
        B(0.0, 1.0, 0.1, 1.2, 0.2, 2.2, SILVER, m="metal"), R(0.0, 1.2, 0.1, 1.5, 1.1, 2.6, "#3a4a8a"),
        R(0.0, 2.0, 0.8, 1.5, 1.3, 1.1, "#4a5ca4"), B(0.0, 2.2, -0.3, 1.2, 0.2, 1.2, WHITE), B(-0.6, 2.2, -1.4, 0.12, 1.1, 0.12, SILVER),
        B(0.6, 2.2, -1.4, 0.12, 1.1, 0.12, SILVER), B(0.0, 3.2, -1.5, 1.4, 0.16, 0.16, PINK_DEEP)], tags=["toy"]),
    # ---- the pencil case, the sock drawer, the dressing table
    "sharpener": cat.thing("Pencil sharpener", (1.7, 1.5, 2.2), 45, [
        B(0.0, 0.0, 0.0, 1.5, 1.3, 2.2, SILVER, m="metal"), B(0.0, 1.3, 0.0, 1.3, 0.08, 1.8, "#e8ecf0", m="metal"),
        C(0.0, 1.38, 0.3, 0.36, 0.1, 0.36, INK, m="metal"), M("disc", 0.0, 0.3, 1.02, 0.7, 0.7, 0.14, INK),
        B(-0.78, 0.4, 0.0, 0.1, 0.5, 1.2, "#a8aeb8", m="metal"), B(0.78, 0.4, 0.0, 0.1, 0.5, 1.2, "#a8aeb8", m="metal")],
        speed=1.05, tags=["metal"]),
    "rubber": cat.thing("Rubber", (3.0, 1.2, 1.5), 40, [
        R(-0.8, 0.0, 0.0, 1.4, 1.1, 1.4, PINK), R(0.85, 0.0, 0.0, 1.3, 1.1, 1.4, "#8ab0e8"),
        B(0.0, 0.0, 0.0, 1.5, 1.2, 1.5, WHITE, dec="jl_bandstripe")], speed=1.08, tags=["small"]),
    "sock_ball": cat.thing("Ball of socks", (2.1, 1.7, 2.1), 30, [
        S(0.0, 0.0, 0.0, 2.1, 1.7, 2.1, RED, dec="xm_hickory", wrap=True), C(0.0, 1.2, 0.0, 1.1, 0.4, 1.1, WHITE)],
        speed=1.15, tags=["sock"]),
    "sock_ball_b": cat.thing("Ball of socks", (2.1, 1.7, 2.1), 30, [
        S(0.0, 0.0, 0.0, 2.1, 1.7, 2.1, SKYBLUE, dec="sp_aran", wrap=True), C(0.0, 1.2, 0.0, 1.1, 0.4, 1.1, YELLOW)],
        speed=1.15, tags=["sock"]),
    "hairbrush": cat.thing("Hairbrush", (1.5, 1.2, 3.6), 45, [
        R(0.0, 0.5, 0.7, 1.5, 0.5, 2.1, PINK_DEEP), B(0.0, 0.0, 0.7, 1.1, 0.5, 1.7, INK), R(0.0, 0.5, -1.0, 0.6, 0.4, 1.6, PINK_DEEP),
        B(0.0, 1.0, 0.7, 1.0, 0.12, 1.4, "#f49abb")],
        speed=1.05, tags=["dressing"]),
    "lollipop": cat.thing("Lollipop", (1.9, 4.6, 0.9), 25, [
        B(0.0, 0.0, 0.0, 0.9, 0.24, 0.9, PINE), C(0.0, 0.24, 0.0, 0.24, 2.6, 0.24, WHITE),
        M("disc", 0.0, 2.7, 0.0, 1.9, 1.9, 0.5, PINK_DEEP, dec="xm_swirl")], speed=1.12, tags=["food"]),
})


# ================================================================ small tools
def bx(b, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, c: str, **kw) -> Dict[str, Any]:
    """A box by its edges.  ``wrap`` prints its decal on every side."""
    wrap = kw.pop("wrap", False)
    part = b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0], [x1 - x0, y1 - y0, z1 - z0], c, **kw)
    if wrap:
        part["dw"] = 1
    return part


def ghost(b, *edges, **kw) -> Dict[str, Any]:
    """The same, but only to look at."""
    return bx(b, *edges, collide=False, **kw)


def on(b, x0: float, x1: float, z0: float, z1: float, y: float, c: str, decal: str = "", lift: float = 0.05) -> None:
    """Something printed or spread on a floor (paint, as far as feet are concerned)."""
    ghost(b, x0, x1, y, y + lift, z0, z1, c, decal=decal, wrap=bool(decal))


def pole(b, x: float, z: float, y0: float, y1: float, d: float, c: str, **kw) -> None:
    b.cyl([x, (y0 + y1) / 2.0, z], [d, y1 - y0, d], c, **kw)


def lying(b, axis: str, x: float, y: float, z: float, length: float, d: float, c: str, **kw) -> None:
    """A round thing on its side: the look is a turned cylinder, what you bump
    into is the square bar inside it."""
    turn = [0.0, 0.0, math.pi / 2.0] if axis == "x" else [math.pi / 2.0, 0.0, 0.0]
    b.cyl([x, y + d / 2.0, z], [d, length, d], c, r=turn, collide=False, **kw)
    k = d * 0.7
    size = [length - 0.1, k, k] if axis == "x" else [k, k, length - 0.1]
    b.box([x, y + d / 2.0 - (d - k) / 2.0 + 0.02, z], size, c)


def treads(b, axis: str, near: float, far: float, lo: float, hi: float, y0: float, y1: float, c, thick: float = 1.2,
           rise: float = 1.8, cover: str = "") -> List[Tuple[float, float, float]]:
    """A flight with air under it, from ``near`` (at ``y0``) to ``far`` (at
    ``y1``).  ``c`` is a colour, or a list of them for the treads to go
    through.  Returns each tread's (start, end, top)."""
    n = max(1, int(math.ceil(abs(y1 - y0) / rise - 1e-6)))
    run, dy = (far - near) / n, (y1 - y0) / n
    out = []
    for i in range(n):
        a, e = near + run * i, near + run * (i + 1)
        top = y0 + dy * (i + 1 if dy > 0 else i + 1)
        colour = c if isinstance(c, str) else c[i % len(c)]
        lo_, hi_ = min(a, e), max(a, e)
        if axis == "x":
            bx(b, lo_, hi_, top - thick, top, lo, hi, colour)
            if cover:
                on(b, lo_, hi_, lo + 1.4, hi - 1.4, top, cover)
        else:
            bx(b, lo, hi, top - thick, top, lo_, hi_, colour)
            if cover:
                on(b, lo + 1.4, hi - 1.4, lo_, hi_, top, cover)
        out.append((lo_, hi_, top))
    return out


def banister(b, axis: str, at: float, steps: Sequence[Tuple[float, float, float]], c: str, t: float = 0.4,
             h: float = 2.8) -> None:
    """A rail that climbs with a flight (``treads``' own list): one length to
    a tread, each as solid as it looks."""
    for a, e, top in steps:
        if axis == "x":
            bx(b, a, e, top, top + h, at - t / 2.0, at + t / 2.0, c)
        else:
            bx(b, at - t / 2.0, at + t / 2.0, top, top + h, a, e, c)


def lolly_fence(b, axis: str, at: float, lo: float, hi: float, y: float, h: float = 3.0, every: float = 2.4,
                colours: Sequence[str] = (PINE, "#f0cf98")) -> None:
    """A fence of lolly sticks: a rail behind, the sticks proud of it."""
    if axis == "x":
        bx(b, lo, hi, y + h * 0.45, y + h * 0.62, at - 0.15, at + 0.15, PINE_DARK)
    else:
        bx(b, at - 0.15, at + 0.15, y + h * 0.45, y + h * 0.62, lo, hi, PINE_DARK)
    n = max(1, int((hi - lo) / every))
    for k in range(n):
        u = lo + (k + 0.5) * (hi - lo) / n
        top = y + h + (0.24 if k % 2 else 0.0)
        if axis == "x":
            bx(b, u - 0.6, u + 0.6, y, top, at + 0.15, at + 0.4, colours[k % len(colours)])
        else:
            bx(b, at + 0.15, at + 0.4, y, top, u - 0.6, u + 0.6, colours[k % len(colours)])


# ================================================================ the ground
def _boards(b: ArenaArea) -> None:
    """The nursery's floorboards, each a stride wide with a dark groove
    beside it -- and, over the crawlways, a line of light in the groove."""
    hx, hz = HALF[0] + b.margin, HALF[1] + b.margin
    whole = rect(-hx, hx, -hz, hz)
    for piece in carve(whole, [(r[0] - 1.2, r[1] + 1.2, r[2] - 1.2, r[3] + 1.2) for r in UNDER]):
        slab(b, piece, -0.6, 5.4, "#6e4e34")
    rows, shades = 24, (GROUND, "#e4b476", "#d69e5c", "#e0ac6c")
    deep = 2.0 * hz / rows
    for k in range(rows):
        z0 = -hz + k * deep
        z1 = z0 + deep - 0.3
        cuts, x = [-hx], -hx + 34.0 + (k * 37) % 71
        while x < hx - 24.0:
            cuts.append(x)
            x += 74.0 + (k * 13) % 23
        cuts.append(hx)
        for i, (xa, xb) in enumerate(zip(cuts, cuts[1:])):
            for piece in carve(rect(xa, xb, z0, z1), [HOLE_K, HOLE_W, HOLE_E]):
                part = slab(b, piece, 0.0, 0.6, shades[(k * 3 + i) % 4], decal="dh_board")
                part["dw"] = 1
        # (what is under the boards is lit: it shows between them)
        for x0, x1, c0, c1 in (CELLAR, PIPES, PARLOUR, CRAWL_W, CRAWL_E, LOST, CRAWL_F):
            if c0 < z1 and z1 + 0.3 < c1:
                ghost(b, x0 + 1.0, x1 - 1.0, -0.5, -0.36, z1 + 0.04, z1 + 0.26, GLOW, material="neon")


def _rug(b: ArenaArea, s: Surfaces) -> None:
    """The rug: a town to drive toy cars round, printed on tufts as green as a
    lawn, with a bound edge and a fringe."""
    s.reserve(rect(HX0 - 2.0, HX1 + 2.0, HZ0, -69.0))            # the house stands on the boards
    s.reserve(HOLE_E)
    s.reserve(rect(66.0, 109.0, -130.0, -91.0))                  # and so does the conservatory
    x0, x1, z0, z1 = -100.0, 100.0, -69.0, 96.0
    n = 25
    for side in (x0, x1 - 2.6):
        for k in range(n):
            a = z0 + (z1 - z0) * k / n
            s.lay(rect(side, side + 2.6, a, a + (z1 - z0) / n), 1.3, RED if k % 2 else WHITE)
    for k in range(30):
        a = x0 + 2.6 + (x1 - x0 - 5.2) * k / 30
        s.lay(rect(a, a + (x1 - x0 - 5.2) / 30, z1 - 2.6, z1), 1.3, WHITE if k % 2 else RED)
    s.lay(rect(x0 + 2.6, x1 - 2.6, z0, z1 - 2.6), 1.0, RUG, studs=True, material="grass")
    grooves = [-148.0 + (k + 1) * 296.0 / 24 - 0.15 for k in range(24)]
    for k in range(41):                                          # the fringe, over the boards
        z = z0 + 2.0 + k * 4.0
        if min(abs(z - g) for g in grooves) < 1.0:
            z += 1.4
        for side, dirn in ((x0, -1.0), (x1, 1.0)):
            ghost(b, min(side, side + dirn * 3.4), max(side, side + dirn * 3.4), 0.0, 0.3, z - 0.6, z + 0.6,
                  CREAM if k % 2 else "#f0dcae")
    # the road: past the house through the gates, down both sides, along the back
    for area in (rect(-97.4, 84.0, -59.0, -51.0), rect(-84.0, -76.0, -51.0, 92.0), rect(76.0, 84.0, -51.0, 92.0),
                 rect(-76.0, 76.0, 84.0, 92.0), rect(76.0, 84.0, -69.0, -59.0)):
        on(b, *area, 1.0, ROAD, lift=0.05)
    dash = []
    for k in range(20):
        x = -94.0 + k * 9.0
        if abs(x) > 7.0 and x < 74.0:
            dash.append((x, x + 4.0, -55.3, -54.7))
        if k < 17 and abs(x + 20.0) < 200.0 and -72.0 < x < 70.0:
            dash.append((x, x + 4.0, 87.7, 88.3))
    for k in range(15):
        z = -46.0 + k * 9.0
        dash += [(-80.3, -79.7, z, z + 4.0), (79.7, 80.3, z, z + 4.0)]
    for area in dash:
        on(b, *area, 1.0, WHITE, lift=0.09)
    for k in range(6):                                           # the crossing outside the front door
        on(b, -5.6 + k * 2.0, -4.6 + k * 2.0, -58.6, -51.4, 1.0, WHITE, lift=0.09)
    # hopscotch, chalked down to the Little One's toes
    for k, (x, z) in enumerate(((0.0, -49.0), (0.0, -45.0), (-2.0, -41.0), (2.0, -41.0), (0.0, -37.0), (-2.0, -33.0),
                                (2.0, -33.0), (0.0, -29.0))):
        on(b, x - 1.9, x + 1.9, z - 1.9, z + 1.9, 1.0, PASTELS[k % 6], decal=sign_decal(str(k + 1), PASTELS[k % 6], INK, 1.0))


# ======================================================== under the floorboards
def _under(b: ArenaArea, rng: random.Random) -> None:
    """The crawlways: what the mouse made of the space below the nursery
    floor.  Joists overhead, light through the cracks, fairy lights."""
    y, top = DEEP, -0.6
    lath, brick = "#dcae7c", "#c88a64"

    def side(axis: str, at: float, lo: float, hi: float, gaps: Sequence[Tuple[float, float]] = (), c: str = lath,
             y1: float = top) -> None:
        wall(b, axis, at, 1.2, lo, hi, y, y1, c, gaps=[(a, e, -3.0) for a, e in gaps])

    for area, c, dec, size in ((CELLAR, "#e0b890", "dh_board", 9.0), (PIPES, "#c8b0a0", "tiles", 5.0),
                               (PARLOUR, "#f0dcc0", "dh_stampfloor", 7.0), (CRAWL_W, "#d8ac78", "dh_board", 10.0),
                               (CRAWL_E, "#d8ac78", "dh_board", 10.0), (LOST, "#c8c4d8", "tiles", 8.0),
                               (CRAWL_F, "#d8ac78", "dh_board", 10.0)):
        slab(b, area, y, 1.5, "#a87c54")
        tiled(b, area, y, c, dec, size)
    # the three stairs
    flight(b, "z", -118.0, -96.0, SHAFT_K[0], SHAFT_K[1], F0, y, PINE, fill=y - 1.5, rise=1.7)
    flight(b, "x", -118.0, -140.0, -42.0, -32.0, y, 0.0, PINE, fill=y - 1.5, rise=1.6)
    flight(b, "z", -42.0, -64.0, SHAFT_E[0], SHAFT_E[1], y, 1.0, PINE, fill=y - 1.5, rise=1.6)
    # the jam cellar and its shaft
    side("z", -64.0, -118.0, -78.0, c=brick)
    side("z", -54.8, -118.0, -97.2, c=brick)
    side("x", -118.6, -64.6, -54.2, c=brick)
    side("x", -96.6, -54.2, -30.0, c=brick)
    side("z", -29.4, -97.2, -78.0, c=brick)
    side("x", -77.4, -64.6, -28.8, [(-50.0, -40.0)], c=brick)
    # the pipes
    side("z", -50.6, -76.8, -53.2)
    side("z", -39.4, -76.8, -53.2)
    # the mouse's parlour
    side("x", -52.6, -65.2, -20.8, [(-50.0, -40.0)], c="#f2c8a0")
    side("x", -23.4, -65.2, -20.8, c="#f2c8a0")
    side("z", -64.6, -52.0, -24.0, [(-42.0, -32.0)], c="#f2c8a0")
    side("z", -21.4, -52.0, -24.0, [(-42.0, -32.0)], c="#f2c8a0")
    # the crawlways and the lost property
    for z in (-42.6, -31.4):
        side("x", z, -141.2, -65.2)
        side("x", z, -20.8, 28.8)
    side("z", -140.6, -42.0, -32.0)
    side("x", -54.6, 28.8, 63.2, c="#b8b0d0")
    side("x", -19.4, 28.8, 63.2, c="#b8b0d0")
    side("z", 29.4, -54.0, -20.0, [(-42.0, -32.0)], c="#b8b0d0")
    side("z", 62.6, -54.0, -20.0, [(-42.0, -32.0)], c="#b8b0d0")
    side("x", -31.4, 63.2, 97.2)
    side("x", -42.6, 63.2, 87.4)
    side("z", 96.6, -65.2, -32.0)
    side("z", 87.4, -65.2, -43.2)
    side("x", -64.6, 88.0, 96.0)
    for axis, face, facing, lo, hi, gaps in (("x", -52.0, 1, -64.0, -22.0, [(-50.0, -40.0)]), ("x", -24.0, -1, -64.0, -22.0, []),
                                             ("z", -64.0, 1, -51.9, -24.1, [(-42.0, -32.0)]), ("z", -22.0, -1, -51.9, -24.1, [(-42.0, -32.0)])):
        paper(b, axis, face, facing, lo, hi, y, top, "#ffe0c2", "dh_wrap", [(a, e, y - 1.0, -3.0) for a, e in gaps], size=5.4)
    for x0, x1 in ((-116.0, -66.0), (-20.0, 28.0), (64.0, 86.0)):
        for z, side_ in ((-42.0, "z+"), (-32.0, "z-")):
            for k in range(5):
                yy = y + 1.6 + k * 2.3
                flat(b, (x0 + x1) / 2.0, yy, z, x1 - x0, 0.9, "#e8c094", "", side_, depth=0.06, collide=False)
    for x, z, side_, text in ((-90.0, -42.0, "z+", "BEDS THIS WAY"), (4.0, -42.0, "z+", "MIND THE SPLINTERS"), (74.0, -32.0, "z-", "LARGE HOLE AHEAD (GOOD)")):
        flat(b, x, y + 6.4, z + (0.06 if side_ == "z+" else -0.06), 9.0, 3.0, CREAM, sign_decal(text, CREAM, "#7a4e2c", 3.0), side_, depth=0.14)
    # joists
    for x0, x1, z0, z1, step in ((*CELLAR, 8.0), (*PARLOUR, 10.0), (*LOST, 8.0)):
        n = int((x1 - x0) / step)
        for k in range(1, n):
            x = x0 + (x1 - x0) * k / n
            bx(b, x - 0.6, x + 0.6, -2.2, top, z0, z1, WOOD_DARK)
    for x0, x1 in ((-116.0, -66.0), (-20.0, 28.0), (64.0, 95.0)):
        n = max(2, int((x1 - x0) / 11.0))
        for k in range(n):
            x = x0 + (x1 - x0) * (k + 0.5) / n
            bx(b, x - 0.6, x + 0.6, -2.0, top, -42.0, -32.0, WOOD_DARK)
            for z in (-41.8, -32.2):                             # a fairy light either side of each
                ghost(b, x - 0.4, x + 0.4, -3.2, -2.4, z - 0.2, z + 0.2, TOYS[k % 6], material="neon")
    # the hot and the cold: copper pipes along the wall, a tap that drips
    for x, c in ((-49.3, "#d88a54"), (-48.0, "#c87a48")):
        b.cyl([x, y + 9.0, -65.0], [1.0, 23.4, 1.0], c, r=[math.pi / 2.0, 0.0, 0.0], collide=False, material="metal")
    for z in (-73.0, -65.0, -57.0):
        bx(b, -50.0, -47.4, y + 8.2, y + 8.5, z - 0.4, z + 0.4, INK)
        ghost(b, -40.2, -40.0, y + 7.0, y + 8.0, z - 0.5, z + 0.5, GLOW, material="neon")
    # jam: shelves of thimbles and jars; the big jar somebody left the lid off
    for z0 in (-94.0, -86.0):
        bx(b, -32.6, -30.0, y + 3.4, y + 3.8, z0, z0 + 6.0, PINE)
        bx(b, -32.6, -30.0, y + 7.2, y + 7.6, z0, z0 + 6.0, PINE)
        for k in range(3):
            for yy in (3.8, 7.6):
                pole(b, -31.2, z0 + 1.0 + k * 2.0, y + yy, y + yy + 1.8, 1.5, ("#c8283a", "#e88a2a", "#7a3a8a")[(k + int(yy)) % 3])
                pole(b, -31.2, z0 + 1.0 + k * 2.0, y + yy + 1.8, y + yy + 2.1, 1.6, CREAM)
    pole(b, -38.0, -92.0, y, y + 6.4, 6.6, "#c8283a", material="glass", alpha=0.75)
    pole(b, -38.0, -92.0, y + 6.4, y + 7.0, 6.9, CREAM)
    flat(b, -38.0, y + 3.2, -88.6, 4.4, 2.6, CREAM, sign_decal("JAM. ASK FIRST", CREAM, "#8a1a2a", 1.7), "z+", depth=0.2)
    for x, z in ((-44.0, -96.0), (-34.0, -96.0), (-55.0, -78.0), (-36.0, -78.0)):
        ghost(b, x - 0.5, x + 0.5, y + 9.0, y + 10.4, min(z, z + math.copysign(0.4, -87 - z)), max(z, z + math.copysign(0.4, -87 - z)),
              GLOW, material="neon")
    # the mouse at home
    flat(b, -34.0, y + 6.2, -52.0, 9.0, 6.4, WHITE, "dh_stamp1", "z+", depth=0.3)
    flat(b, -57.0, y + 6.2, -52.0, 6.0, 6.0, WHITE, "dh_stamp3", "z+", depth=0.3)
    flat(b, -43.0, y + 7.6, -24.0, 12.0, 2.6, CREAM, sign_decal("HOME SWEET HOLE", CREAM, PINK_DEEP, 4.6), "z-", depth=0.3)
    stamp(b, [B(0.0, 0.0, 0.0, 9.0, 1.6, 6.0, "#f0c24a"), B(0.0, 1.6, 0.0, 8.4, 0.9, 5.4, WHITE),
              B(0.0, 2.5, 0.9, 8.5, 0.24, 3.8, RED, dec="jl_gingham", wrap=True), R(-3.2, 2.5, -1.4, 1.7, 0.7, 2.6, WHITE),
              B(0.0, 0.3, 3.04, 8.0, 1.0, 0.08, CREAM, dec=sign_decal("SAFETY MATCHES", "#f0c24a", "#8a1a1a", 8.0))], -58.0, -28.4, y)
    stamp(b, [C(0.0, 0.0, 0.0, 3.4, 0.5, 3.4, PINE), C(0.0, 0.5, 0.0, 2.6, 2.0, 2.6, GREEN, dec="strands", wrap=True),
              C(0.0, 2.5, 0.0, 5.0, 0.4, 5.0, PINE)], -34.0, -38.0, y)                       # the cotton reel table
    stamp(b, [B(0.0, 0.0, 0.0, 5.0, 3.6, 2.6, "#5a3a2a"), M("disc", 0.0, 0.5, 1.34, 2.8, 2.8, 0.2, GOLD),
              M("disc", 0.0, 0.7, 1.46, 2.4, 2.4, 0.1, WHITE, dec="clockface")], -30.0, -50.4, y)
    stamp(b, [B(0.0, 0.0, 0.0, 4.4, 2.0, 3.0, "#ffd84a"), B(0.0, 2.0, -0.4, 4.4, 1.2, 2.2, "#ffd84a"),
              S(-1.0, 0.8, 1.2, 0.8, 0.8, 0.8, "#e8b81e"), S(1.1, 1.0, 1.1, 1.0, 1.0, 1.0, "#e8b81e")], -52.0, -49.6, y)
    on(b, -44.0, -28.0, -46.0, -30.0, y + 0.04, WHITE, decal="lace")
    for x, z in ((-60.0, -52.0), (-45.0, -24.0), (-26.0, -24.0), (-24.0, -52.0)):
        inward = 1.0 if z < -38.0 else -1.0
        b.cyl([x, y + 7.0, z + inward * 0.6], [0.5, 2.4, 0.5], WHITE, collide=False, decal="xm_candystripe")
        b.cone([x, y + 8.8, z + inward * 0.6], [0.5, 1.2, 0.5], "#ffb02e", collide=False, material="neon")
        ghost(b, x - 0.6, x + 0.6, y + 5.4, y + 5.8, min(z, z + inward), max(z, z + inward), GOLD, material="metal")
    # lost property: pennies in stacks, hairpins, a ring, the teeth, a comb for a railing
    for x, z, n in ((34.0, -51.0, 9), (38.6, -50.6, 5), (34.4, -46.6, 4), (58.0, -23.4, 7), (53.6, -23.8, 3)):
        for k in range(n):
            pole(b, x + (k % 3 - 1) * 0.14, z + (k % 2) * 0.12, y + k * 0.7, y + k * 0.7 + 0.64, 4.0,
                 ("#d8884a", "#e8c050", "#c87a40")[k % 3], material="metal")
    b.add("torus", [46.0, y + 2.6, -51.6], [5.2, 2.6, 5.2], GOLD, r=[math.pi / 2.0, 0.0, 0.0], collide=False, material="metal")
    bx(b, 43.6, 48.4, y, y + 0.8, -52.2, -51.0, PURPLE)
    b.add("gem", [46.0, y + 5.9, -51.6], [2.2, 1.8, 2.2], "#9af0ff", material="glass", alpha=0.9)
    stamp(b, [B(0.0, 0.0, 0.0, 12.0, 4.0, 2.4, "#8a86b0"), B(0.0, 4.0, 0.0, 12.4, 0.4, 2.8, WOOD_DARK)], 46.0, -24.4, y)
    flat(b, 46.0, y + 8.4, -20.0, 16.0, 2.6, CREAM, sign_decal("LOST PROPERTY", "#3a3a6a", GOLD, 6.0), "z-", depth=0.3)
    flat(b, 57.0, y + 6.0, -54.0, 8.0, 5.0, WHITE, sign_decal("TOOTH FAIRY: PAY HERE", WHITE, PURPLE, 1.6), "z+", depth=0.3)
    for k in range(5):
        stamp(b, [R(-0.45, 0.0, 0.0, 0.7, 0.9, 1.0, "#fffdf4"), R(0.45, 0.0, 0.0, 0.7, 0.9, 1.0, "#fffdf4"),
                  R(0.0, 0.7, 0.0, 1.8, 1.3, 1.3, "#fffdf4")], 54.0 + k * 1.9, -51.8, y)
    for x, z in ((36.0, -54.0), (50.0, -54.0), (36.0, -20.0), (57.0, -20.0)):
        inward = 0.4 if z < -40.0 else -0.4
        ghost(b, x - 0.6, x + 0.6, y + 9.4, y + 10.6, min(z, z + inward), max(z, z + inward), "#c8e8ff", material="neon")
    # matchstick rails round the ways up
    for area, open_side in ((HOLE_W, "x-"), (HOLE_E, "z-")):
        x0, x1, z0, z1 = area
        base = 0.0 if area is HOLE_W else 1.0
        if open_side == "x-":
            rail(b, "x", z0 - 0.3, x0, x1 + 0.5, base, PINE, h=2.6, t=0.4, posts="#e8402a", every=4.6)
            rail(b, "x", z1 + 0.3, x0, x1 + 0.5, base, PINE, h=2.6, t=0.4, posts="#e8402a", every=4.6)
            rail(b, "z", x1 + 0.3, z0 - 0.1, z1 + 0.1, base, PINE, h=2.6, t=0.4)
        else:
            rail(b, "z", x0 - 0.3, z0, z1 + 0.5, base, PINE, h=2.6, t=0.4, posts="#e8402a", every=4.4)
            rail(b, "z", x1 + 0.3, z0, z1 + 0.5, base, PINE, h=2.6, t=0.4, posts="#e8402a", every=4.4)
            rail(b, "x", z1 + 0.3, x0 - 0.1, x1 + 0.1, base, PINE, h=2.6, t=0.4)


# ================================================================ the edge
TITLES = ("MOBY DUCK", "WAR AND PEAS", "20,000 LEAGUES UNDER THE BED", "NOT TO BE CHEWED", "THE BIG BOOK OF SMALL THINGS",
          "PRIDE AND PORRIDGE", "ALICE IN CARPET LAND", "HOW TO SPEAK DUST", "A TALE OF TWO KITTIES", "ROBINSON CRUMPET",
          "ATLAS OF THE LANDING", "WUTHERING HEIGHT CHART", "BEDTIME: A HISTORY", "LITTLE WOMEN (ACTUAL SIZE)")


def _edge(b: ArenaArea, rng: random.Random) -> None:
    """The edge of the world is the train line, laid round the nursery on
    whatever was to hand: a row of books, blocks two high, the toy shelf."""
    hx, hz, m = HALF[0], HALF[1], b.margin
    # north: books, their spines to the room; behind the house, plain blocks
    covers = ("#c8405a", "#3a6ac0", "#e8a02a", "#3a9a6a", "#8a4ab0", "#d8603a", "#2a8a9a", "#b83a7a")
    k = 0
    for x0, x1 in ((-hx - m, HX0), (HX1, hx + m)):
        x = x0
        while x < x1 - 0.1:
            w = min(x1 - x, (7.6, 9.4, 8.4, 10.2, 6.8)[k % 5])
            if x1 - x - w < 4.0:
                w = x1 - x
            c = covers[k * 3 % 8]
            bx(b, x, x + w, 0.0, TRACK, -hz - m, -hz, c)
            if x > -hx - 4.0 and x + w < hx + 4.0:
                for yy in (1.6, 12.6):
                    bx(b, x + 0.1, x + w - 0.1, yy, yy + 0.5, -hz, -hz + 0.12, GOLD, material="metal")
                bx(b, x + 0.8, x + w - 0.8, 3.2, 11.8, -hz, -hz + 0.16, CREAM,
                   decal=sign_decal(TITLES[k % len(TITLES)], CREAM, c, (w - 1.6) / 8.6))
            x += w
            k += 1
    bx(b, HX0, HX1, 0.0, TRACK, -hz - m, HZ0, PINE)
    # east and west: blocks, two high; the bed, the drawers and the arch have their own
    runs = ((-1.0, -hz, BED[2]), (-1.0, BED[3], hz), (1.0, -hz, -42.0), (1.0, 34.0, 92.0), (1.0, 112.0, hz))
    for sx, z0, z1 in runs:
        n = max(1, int(round((z1 - z0) / 9.4)))
        for row in range(2):
            shift = 0.5 if row else 0.0
            for i in range(n + row):
                a = max(z0, z0 + (z1 - z0) * (i - shift) / n)
                e = min(z1, z0 + (z1 - z0) * (i + 1 - shift) / n)
                c = (TOYS + (PINE, PINE))[(i * 5 + row * 3 + int(z0)) % 8]
                bx(b, min(sx * hx, sx * (hx + m)), max(sx * hx, sx * (hx + m)), row * 7.5, row * 7.5 + 7.5, a, e, c)
                if e - a > 6.0 and (i + row) % 2 == 0:
                    flat(b, sx * hx, row * 7.5 + 3.75, (a + e) / 2.0, 5.6, 5.6, c, "dh_" + "abcdloy"[(i * 3 + row) % 7],
                         "x-" if sx > 0 else "x+", depth=0.1, collide=False)
    # the arch by the nursery door: a paw comes under the door and through it
    bx(b, hx, hx + m, 12.0, TRACK, 92.0, 112.0, PINE)
    bx(b, hx + 0.03, hx + 1.0, 0.0, 12.0, 92.0, 112.0, "#ffffff", alpha=0.0)
    # south: the bottom of the toy shelf, all drawers
    bx(b, -hx - m, hx + m, 0.0, TRACK - 1.0, hz, hz + m, "#f4ead2")
    bx(b, -hx - m, hx + m, TRACK - 1.0, TRACK, hz, hz + m, PINE)
    bx(b, -hx, hx, TRACK - 1.0, TRACK - 0.1, hz - 0.5, hz, PINE)
    for i in range(8):
        x0 = -hx + i * 42.0
        bx(b, x0 + 1.0, x0 + 41.0, 1.6, 13.0, hz - 0.4, hz, PASTELS[i % 6])
        for dx in (12.0, 30.0):
            b.sphere([x0 + dx, 7.4, hz - 1.0], [2.2, 2.2, 1.6], WHITE)
    # the line itself: wooden track, two grooves
    def track(x0: float, x1: float, z0: float, z1: float, along: str) -> None:
        ghost(b, x0, x1, TRACK, TRACK + 0.4, z0, z1, "#f0cc92")
        cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
        for d in (-2.2, 2.2):
            if along == "x":
                ghost(b, x0, x1, TRACK + 0.4, TRACK + 0.44, cz + d - 0.5, cz + d + 0.5, WOOD)
            else:
                ghost(b, cx + d - 0.5, cx + d + 0.5, TRACK + 0.4, TRACK + 0.44, z0, z1, WOOD)
    for i in range(8):
        a, e = -170.0 + i * 42.5, -170.0 + (i + 1) * 42.5 - 0.3
        track(a, e, -145.0, -136.0, "x")
        track(a, e, 136.0, 145.0, "x")
    for i in range(6):
        a, e = -136.0 + i * 272.0 / 6, -136.0 + (i + 1) * 272.0 / 6 - 0.3
        track(171.5, 180.5, a, e, "z")
        if not (BED[2] - 40.0 < a < BED[3]):
            track(-180.5, -171.5, a, e, "z")
    # nobody climbs out over it
    for x0, x1, z0, z1 in ((-hx - 1.0, -hx - 0.03, -hz, hz), (hx + 0.03, hx + 1.0, -hz, hz), (-hx, HX0, -hz - 1.0, -hz - 0.03),
                           (HX1, hx, -hz - 1.0, -hz - 0.03), (-hx, hx, hz + 0.03, hz + 1.0)):
        bx(b, x0, x1, TRACK + 0.01, 70.0, z0, z1, "#ffffff", alpha=0.0)


# ================================================================ the nursery
WX0, WX1, WZ0, WZ1, SKYLINE = -204.0, 200.0, -180.0, 182.0, 252.0
PANE = (-20.0, 70.0, 88.0, 196.0)             # the window in the west wall: z0, z1, y0, y1


def _nursery(b: ArenaArea, rng: random.Random) -> None:
    """The room round it all: far walls, the window the sun comes in at, the
    door, the toy shelf with everything that is too big to play with today."""
    hx, hz, m = HALF[0] + b.margin, HALF[1] + b.margin, 2.0
    for area in carve(rect(WX0, WX1, WZ0, WZ1), [rect(-hx, hx, -hz, hz)]):
        slab(b, area, -0.02, 2.0, "#cf9a5a", collide=False)
    paper, stripe, dado = "#bfe5f4", "#e6f6fb", "#fdf3cf"
    # north
    ghost(b, WX0 - m, WX1 + m, 0.0, SKYLINE, WZ0 - m, WZ0, paper)
    n = 17
    for k in range(n):
        a = WX0 + (WX1 - WX0) * k / n
        ghost(b, a, a + (WX1 - WX0) / n / 2.0, 44.0, SKYLINE - 6.0, WZ0, WZ0 + 0.3, stripe)
    ghost(b, WX0, WX1, 18.0, 42.0, WZ0, WZ0 + 0.4, dado)
    ghost(b, WX0, WX1, 42.0, 44.6, WZ0, WZ0 + 1.4, WHITE)
    ghost(b, WX0, WX1, 0.0, 18.0, WZ0, WZ0 + 3.0, WHITE)
    for k in range(9):
        a = WX0 + 4.0 + k * 44.0
        ghost(b, a, a + 43.0, 132.0, 156.0, WZ0 + 0.3, WZ0 + 0.7, "#fff6dc", decal="dh_frieze")
    # west, with the window in it
    openings(b, "z", WX0 - m / 2.0, m, WZ0, WZ1, 0.0, SKYLINE, paper, [PANE], collide=False)
    z0, z1, y0, y1 = PANE
    for k in range(15):
        a = WZ0 + (WZ1 - WZ0) * k / 15
        e = a + (WZ1 - WZ0) / 30
        for ya, yb in ((44.0, y0 - 6.0), (y1 + 6.0, SKYLINE - 6.0)) if a < z1 + 6.0 and e > z0 - 6.0 else ((44.0, SKYLINE - 6.0),):
            ghost(b, WX0, WX0 + 0.3, ya, yb, a, e, stripe)
    ghost(b, WX0, WX0 + 0.4, 18.0, 42.0, WZ0, WZ1, dado)
    ghost(b, WX0, WX0 + 1.4, 42.0, 44.6, WZ0 + 1.4, WZ1, WHITE)
    ghost(b, WX0, WX0 + 3.0, 0.0, 18.0, WZ0 + 3.0, WZ1, WHITE)
    for a, e, ya, yb, d in ((z0 - 5.0, z0 + 0.2, y0 - 5.0, y1 + 5.0, 2.0), (z1 - 0.2, z1 + 5.0, y0 - 5.0, y1 + 5.0, 2.0),
                            (z0 + 0.2, z1 - 0.2, y1 - 0.2, y1 + 5.0, 2.0), (z0 - 7.0, z1 + 7.0, y0 - 8.0, y0 - 5.0, 9.0),
                            (z0 + 0.2, z1 - 0.2, y0 - 5.0, y0 + 0.2, 2.0)):
        ghost(b, WX0 - 2.4, WX0 + d, ya, yb, a, e, WHITE)
    ghost(b, WX0 - 1.6, WX0 - 0.2, y0, y1, (z0 + z1) / 2.0 - 1.6, (z0 + z1) / 2.0 + 1.6, WHITE)
    ghost(b, WX0 - 1.4, WX0 - 0.5, (y0 + y1) / 2.0 - 1.4, (y0 + y1) / 2.0 + 1.4, z0, z1, WHITE)
    # what is outside: the top of the garden
    for x, z, s, c in ((-330.0, -40.0, 110.0, "#6cc85a"), (-360.0, 40.0, 130.0, "#54b04c"), (-320.0, 110.0, 90.0, "#78d064"),
                       (-420.0, -10.0, 170.0, "#48a048")):
        b.sphere([x, 62.0, z], [s, s, s], c, collide=False)
    ghost(b, -460.0, -300.0, -4.0, 60.0, -160.0, 220.0, "#5ab850")
    # east, with the door
    dz0, dz1, dtop = 64.0, 140.0, 206.0
    ghost(b, WX1, WX1 + m, 0.0, SKYLINE, WZ0, WZ1, paper)
    for k in range(15):
        a = WZ0 + (WZ1 - WZ0) * k / 15
        if a + 12.0 < dz0 - 6.0 or a > dz1 + 6.0:
            ghost(b, WX1 - 0.3, WX1, 44.0, SKYLINE - 6.0, a, a + (WZ1 - WZ0) / 30, stripe)
    for a, e in ((WZ0 + 3.0, dz0 - 6.0), (dz1 + 6.0, WZ1)):
        ghost(b, WX1 - 0.4, WX1, 18.0, 42.0, a, e, dado)
        ghost(b, WX1 - 1.4, WX1, 42.0, 44.6, a, e, WHITE)
        ghost(b, WX1 - 3.0, WX1, 0.0, 18.0, a, e, WHITE)
    for a, e, ya, yb in ((dz0 - 6.0, dz0, 0.0, dtop + 6.0), (dz1, dz1 + 6.0, 0.0, dtop + 6.0), (dz0, dz1, dtop, dtop + 6.0)):
        ghost(b, WX1 - 2.4, WX1, ya, yb, a, e, WHITE)
    ghost(b, WX1 - 1.2, WX1, 9.0, dtop, dz0, dz1, MINT)
    ghost(b, WX1 - 0.2, WX1, 0.0, 9.0, dz0, dz1, "#3a3040")
    for a, e in ((dz0 + 8.0, dz0 + 34.0), (dz1 - 34.0, dz1 - 8.0)):
        for ya, yb in ((22.0, 92.0), (112.0, 196.0)):
            ghost(b, WX1 - 1.9, WX1 - 1.2, ya, yb, a, e, "#bdf0da")
    b.sphere([WX1 - 6.0, 102.0, dz0 + 6.0], [9.0, 9.0, 9.0], GOLD, collide=False, material="metal")
    ghost(b, WX1 - 4.0, WX1 - 1.0, 100.0, 104.0, dz0 + 4.0, dz0 + 8.0, GOLD, material="metal")
    # how tall we are: a giraffe of a chart, and somebody's mark very near the floor
    ghost(b, 118.0, 134.0, 18.0, 128.0, WZ0 + 1.4, WZ0 + 2.0, YELLOW)
    for k in range(11):
        w = 9.0 if k % 5 == 0 else 5.0
        ghost(b, 134.0 - w, 134.0, 22.0 + k * 10.0, 23.0 + k * 10.0, WZ0 + 2.0, WZ0 + 2.2, INK)
    # south wall and the shelf
    ghost(b, WX0 - m, WX1 + m, 0.0, SKYLINE, WZ1, WZ1 + m, paper)
    for k in range(n):
        a = WX0 + (WX1 - WX0) * k / n
        ghost(b, a, a + (WX1 - WX0) / n / 2.0, 122.0, SKYLINE - 6.0, WZ1 - 0.3, WZ1, stripe)
    ghost(b, WX0, WX1, 0.0, TRACK, WZ1 - 2.0, WZ1, WHITE)
    for k in range(5):
        for j, (ya, yb) in enumerate(((TRACK, 66.0), (66.0, 120.0))):
            ghost(b, -186.0 + k * 74.4, -186.0 + (k + 1) * 74.4, ya, yb, WZ1 - 2.0, WZ1,
                  ("#ffe06a", "#ff9ec0", "#7ae0b8", "#8cd4ff", "#c8a8ff", "#ff9ec0", "#8cd4ff", "#ffe06a", "#c8a8ff", "#7ae0b8")[k * 2 + j])
    for k in range(6):
        x = -186.0 + k * 74.4
        ghost(b, x - 1.5, x + 1.5, TRACK, 117.0, 148.6, WZ1 - 2.3, "#ffffff")
    for y in (TRACK, 66.0, 118.0):
        ghost(b, -188.0, 188.0, y - (3.0 if y > TRACK else 0.98), y, 148.0, WZ1 - 2.0, WHITE)
    _on_the_shelf(b)
    # overhead: a white ceiling, its moulding, the paper lamp
    ghost(b, WX0 - m, WX1 + m, SKYLINE, SKYLINE + 2.0, WZ0 - m, WZ1 + m, WHITE)
    for x0, x1, a, e in ((WX0, WX1, WZ0, WZ0 + 5.0), (WX0, WX1, WZ1 - 5.0, WZ1), (WX0, WX0 + 5.0, WZ0 + 5.0, WZ1 - 5.0),
                         (WX1 - 5.0, WX1, WZ0 + 5.0, WZ1 - 5.0)):
        ghost(b, x0, x1, SKYLINE - 6.0, SKYLINE, a, e, WHITE)


def _on_the_shelf(b: ArenaArea) -> None:
    """The top toys, two rows of five, each as big as a house."""
    z = 162.0
    y0, y1 = TRACK, 66.0
    cells = [-148.8 + k * 74.4 for k in range(5)]
    # below: stacking rings, a robot, the abacus, a drum and its sticks, the globe
    x = cells[0]
    for k, (d, c) in enumerate(((34.0, RED), (29.0, ORANGE), (24.0, YELLOW), (19.0, GREEN), (14.0, BLUE))):
        b.add("torus", [x, y0 + 4.0 + k * 7.0, z], [d, d * 1.0, d], c, collide=False)
    b.cyl([x, y0 + 20.0, z], [5.0, 40.0, 5.0], PINE, collide=False)
    x = cells[1]
    for a in ((-7.0, 7.0, 16.0, 33.0, "#b8c4d4"), (-5.0, 5.0, 34.0, 44.0, "#d4dce6"), (-6.0, -1.5, 0.0, 16.0, "#98a4b4"),
              (1.5, 6.0, 0.0, 16.0, "#98a4b4"), (-11.0, -7.0, 15.0, 31.0, RED), (7.0, 11.0, 15.0, 31.0, RED)):
        ghost(b, x + a[0], x + a[1], y0 + a[2], y0 + a[3], z - 5.0, z + 5.0, a[4])
    ghost(b, x - 1.0, x + 1.0, y0 + 33.0, y0 + 34.0, z - 1.0, z + 1.0, INK)
    for dx in (-2.4, 2.4):
        b.sphere([x + dx, y0 + 39.6, z - 5.0], [2.6, 2.6, 1.6], "#ffe24a", collide=False, material="neon")
    ghost(b, x - 4.6, x + 4.6, y0 + 20.0, y0 + 29.0, z - 5.5, z - 5.0, INK)
    for dx, c in ((-2.6, RED), (0.0, YELLOW), (2.6, GREEN)):
        ghost(b, x + dx - 0.9, x + dx + 0.9, y0 + 25.0, y0 + 26.8, z - 5.8, z - 5.5, c, material="neon")
    x = cells[2]
    for dx in (-27.0, 27.0):
        ghost(b, x + dx - 1.4, x + dx + 1.4, y0, y0 + 40.0, z - 3.0, z + 3.0, RED)
    for k in range(4):
        yy = y0 + 7.0 + k * 9.6
        b.cyl([x, yy, z], [1.0, 52.0, 1.0], WOOD_DARK, r=[0.0, 0.0, math.pi / 2.0], collide=False)
        for j in range(8):
            b.sphere([x - 22.0 + j * 4.6 + (9.0 if j > 2 + k else 0.0), yy, z], [4.66, 6.4, 6.4], TOYS[k], collide=False)
    x = cells[3]
    b.cyl([x, y0 + 11.0, z], [34.0, 20.0, 28.0], RED, collide=False)
    for yy in (y0 + 0.6, y0 + 20.8):
        b.cyl([x, yy + 0.4, z], [35.0, 1.8, 29.0], YELLOW, collide=False)
    b.cyl([x, y0 + 22.2, z], [32.0, 0.6, 26.0], CREAM, collide=False)
    b.cyl([x + 4.0, y0 + 23.6, z - 2.0], [2.0, 30.0, 2.0], PINE, r=[0.0, 0.5, math.pi / 2.0], collide=False)
    x = cells[4]
    b.cyl([x, y0 + 1.0, z], [18.0, 2.0, 18.0], WOOD_DARK, collide=False)
    b.cyl([x, y0 + 5.0, z], [3.0, 8.0, 3.0], GOLD, collide=False, material="metal")
    b.sphere([x, y0 + 24.0, z], [32.0, 32.0, 32.0], "#4aa8e0", collide=False)
    for dx, dy, s, c in ((-6.0, 6.0, 14.0, GREEN), (5.0, -4.0, 12.0, YELLOW), (8.0, 9.0, 9.0, GREEN)):
        b.sphere([x + dx, y0 + 24.0 + dy, z - 11.0], [s, s * 0.9, 9.0], c, collide=False)
    # above: a ball, a box bear, a jar of marbles, a castle, a row of picture books
    x, y0 = cells[0], y1
    b.sphere([x, y0 + 18.0, z], [36.0, 36.0, 30.0], RED, collide=False, decal="bigtop_stripes")
    x = cells[1]
    bear = "#d89a5a"
    for a in ((-12.0, 12.0, 0.0, 22.0, -7.0, 8.0, bear), (-10.0, 10.0, 22.0, 39.0, -7.0, 7.0, bear), (-12.0, -5.0, 38.0, 45.0, -3.0, 3.0, "#c08446"),
              (5.0, 12.0, 38.0, 45.0, -3.0, 3.0, "#c08446"), (-17.0, -12.0, 5.0, 20.0, -5.0, 4.0, "#c08446"),
              (12.0, 17.0, 5.0, 20.0, -5.0, 4.0, "#c08446"), (-5.0, 5.0, 25.0, 32.0, -9.5, -7.0, "#f0cc98"),
              (-6.0, -3.4, 33.0, 35.6, -7.6, -7.0, INK), (3.4, 6.0, 33.0, 35.6, -7.6, -7.0, INK), (-1.6, 1.6, 30.0, 32.0, -10.0, -9.5, INK),
              (-14.0, -4.0, 0.0, 7.0, -14.0, -7.0, "#c08446"), (4.0, 14.0, 0.0, 7.0, -14.0, -7.0, "#c08446")):
        ghost(b, x + a[0], x + a[1], y0 + a[2], y0 + a[3], z + a[4], z + a[5], a[6])
    x = cells[2]
    for k in range(26):
        a, r = k * 2.4, 7.0 + (k * 5 % 5) * 1.4
        b.sphere([x + math.cos(a) * r, y0 + 4.0 + (k // 7) * 6.0, z + math.sin(a) * r * 0.8], [6.4, 6.4, 6.4],
                 (TOYS + PASTELS)[k % 12], collide=False)
    b.cyl([x, y0 + 17.0, z], [31.0, 34.0, 27.0], "#e8f8ff", collide=False, material="glass", alpha=0.24)
    b.cyl([x, y0 + 36.0, z], [32.0, 4.0, 28.0], GOLD, collide=False, material="metal")
    x = cells[3]
    for dx, w, h, c in ((-20.0, 11.0, 30.0, LILAC), (20.0, 11.0, 30.0, LILAC), (0.0, 29.0, 20.0, PINK_PALE)):
        ghost(b, x + dx - w / 2.0, x + dx + w / 2.0, y0, y0 + h, z - 6.0, z + 6.0, c)
    for dx in (-20.0, 20.0):
        b.cone([x + dx, y0 + 36.0, z], [14.0, 12.0, 14.0], PURPLE, collide=False)
    ghost(b, x - 4.0, x + 4.0, y0, y0 + 12.0, z - 6.4, z - 6.0, WOOD_DARK)
    x = cells[4] - 26.0
    for k, (w, h) in enumerate(((7.0, 38.0), (5.0, 34.0), (8.0, 41.0), (6.0, 36.0), (7.0, 39.0), (5.0, 32.0), (8.0, 37.0))):
        ghost(b, x, x + w - 0.2, y0, y0 + h, z - 10.0, z + 10.0, (TOYS + PASTELS)[(k * 5 + 1) % 12])
        x += w


# ================================================================ the house
STAIR_1 = rect(-15.0, 15.0, -116.0, -88.0)    # the well over the grand staircase
STAIR_2 = rect(-3.0, 14.0, IZ0, -121.0)       # ... over the second flight
STAIR_3 = rect(-4.0, 4.0, -104.0, -87.0)      # ... and over the attic ladder
GATE = (-60.0, -50.0, 1.0, 12.4)              # the road through each leaf
WIN = 7.4                                     # a window's height


def paper(b, axis: str, face: float, facing: int, lo: float, hi: float, y0: float, y1: float, colour: str,
          decal: str = "", holes: Sequence[Tuple[float, float, float, float]] = (), size: float = 7.0,
          dado: str = "", high: float = 3.4) -> None:
    """Wallpaper: a coat of ``colour`` with ``decal`` printed over it in
    squares wherever there is no door or window, and a dado below."""
    holes = [(a - 0.5, e + 0.5, ya - 0.5, yb + 0.5) for a, e, ya, yb in holes]
    paint(b, axis, face, facing, lo, hi, y0, y1, colour, holes)
    n = max(1, int(round((hi - lo) / size)))
    m = max(1, int(round((y1 - y0) / size)))
    side = ("x+" if facing > 0 else "x-") if axis == "z" else ("z+" if facing > 0 else "z-")
    at = face + facing * 0.05
    for i in range(n):
        for j in range(m) if decal else ():
            a, e = lo + (hi - lo) * i / n, lo + (hi - lo) * (i + 1) / n
            ya, yb = y0 + (y1 - y0) * j / m, y0 + (y1 - y0) * (j + 1) / m
            if any(h[0] < e and h[1] > a and h[2] < yb and h[3] > ya for h in holes):
                continue
            mid = (a + e) / 2.0
            x, z = (at, mid) if axis == "z" else (mid, at)
            flat(b, x, (ya + yb) / 2.0, z, e - a, yb - ya, colour, decal, side, depth=0.03, collide=False)
    if dado:
        lift = facing * 0.02
        for a, e in _spans(lo, hi, [(h[0], h[1]) for h in holes if h[2] < y0 + high]):
            mid = (a + e) / 2.0
            x, z = (at + lift, mid) if axis == "z" else (mid, at + lift)
            flat(b, x, y0 + high / 2.0, z, e - a, high, dado, "", side, depth=0.02, collide=False)


def _spans(lo: float, hi: float, gaps: Sequence[Tuple[float, float]]) -> List[Tuple[float, float]]:
    out, cursor = [], lo
    for a, e in sorted(gaps):
        if a > cursor + 0.2:
            out.append((cursor, min(a, hi)))
        cursor = max(cursor, e)
    if hi > cursor + 0.2:
        out.append((cursor, hi))
    return out


WEST_DOORS = [(-92.0, -84.0, F0, F0 + 10.0), (-104.0, -96.0, F2, F2 + 10.0)]
WEST_WINS = [(-116.0, -108.0, F0 + 4.0, F0 + 4.0 + WIN), (-118.0, -110.0, F1 + 3.4, F1 + 3.4 + WIN),
             (-94.0, -86.0, F1 + 3.4, F1 + 3.4 + WIN), (-88.0, -80.0, F2 + 3.4, F2 + 3.4 + WIN)]
EAST_DOORS = [(-112.0, -104.0, F0, F0 + 10.0), (-108.0, -100.0, F1, F1 + 10.0)]
EAST_WINS = [(-90.0, -82.0, F0 + 4.0, F0 + 4.0 + WIN), (-92.0, -84.0, F1 + 3.4, F1 + 3.4 + WIN),
             (-118.0, -110.0, F2 + 3.4, F2 + 3.4 + WIN), (-96.0, -88.0, F2 + 3.4, F2 + 3.4 + WIN)]
BACK_WINS = [(a, a + 9.0, F1 + 3.4, F1 + 3.4 + WIN) for a in (-58.0, -40.0, 30.0, 48.0)] + \
    [(a, a + 9.0, F2 + 3.4, F2 + 3.4 + WIN) for a in (-58.0, -40.0, 30.0, 48.0)] + \
    [(-20.6, -13.6, F1 + 3.4, F1 + 3.4 + WIN), (-16.0, -7.0, F2 + 3.4, F2 + 3.4 + WIN)]
# the partitions' doorways, storey by storey: (from, to) along z
PART_W = {F0: [(-84.0, -76.0), (-113.0, -105.0)], F1: [(-84.0, -76.0), (-113.0, -105.0)], F2: [(-84.0, -76.0), (-118.0, -110.0)]}
PART_E = {F0: [(-84.0, -76.0), (-113.0, -105.0)], F1: [(-84.0, -76.0), (-113.0, -105.0)], F2: [(-84.0, -76.0), (-118.0, -110.0)]}


def _shell(b: ArenaArea) -> None:
    """The house as its maker left it: the base board, the walls, the floors,
    two flights and an attic ladder, the roof with its lid thrown open."""
    for piece in carve(rect(HX0 - 2.0, HX1 + 2.0, HZ0, HZF), [HOLE_K]):
        slab(b, piece, F0, F0, PINE)
    slab(b, rect(HX0 - 2.0, HX1 + 2.0, HZF, -69.0), 1.6, 1.6, PINE_DARK)
    flat(b, -34.0, 0.8 + 0.5, -69.0, 26.0, 0.56, PINE_DARK, sign_decal("MADE BY GRAMPS", PINE_DARK, WHITE, 12.0), "z+",
         depth=0.05, collide=False)
    wall_with(b, "z", HX0 + T / 2.0, T, HZ0, HZF, F0, C2, PINK, WEST_DOORS, WEST_WINS, frame=WHITE, out=-1)
    wall_with(b, "z", HX1 - T / 2.0, T, HZ0, HZF, F0, C2, PINK, EAST_DOORS, EAST_WINS, frame=WHITE, out=1)
    wall_with(b, "x", HZ0 + T / 2.0, T, IX0, IX1, F0, C2, PINK, (), BACK_WINS, frame=WHITE, out=-1)
    for x, table in ((-BAY, PART_W), (BAY, PART_E)):
        for floor, ceiling in ((F0, C0), (F1, C1), (F2, C2)):
            wall_with(b, "z", x, P, IZ0, HZF, floor, ceiling, WHITE, [(a, e, floor, floor + 9.6) for a, e in table[floor]], (),
                      frame=GOLD)
    inner = rect(IX0, IX1, IZ0, HZF)
    for top, holes in ((F1, [STAIR_1]), (F2, [STAIR_2])):
        for piece in carve(inner, holes):
            slab(b, piece, top, 1.0, WHITE)
    for piece in carve(rect(HX0 - 1.0, HX1 + 1.0, HZ0 - 1.0, HZF), [STAIR_3]):
        slab(b, piece, F3, 1.0, WHITE)
    # the cut edge: every floor and every wall ends in a gilt lip, like a page
    for y in (C0, C1, C2):
        bx(b, HX0, HX1, y + 0.22, y + 0.78, HZF, HZF + 0.3, GOLD, material="metal")
    for x in (-BAY, BAY):
        for floor, ceiling in ((F0, C0), (F1, C1), (F2, C2)):
            bx(b, x - 0.25, x + 0.25, floor, ceiling, HZF, HZF + 0.24, GOLD, material="metal")


def _stairs(b: ArenaArea) -> None:
    """The grand staircase, which is slightly the wrong scale: every step of
    it is a knee high.  Then a plainer flight, then lolly sticks to the attic."""
    lo, half = -89.0, 11.4
    steps = treads(b, "z", lo, -105.0, -7.0, 7.0, F0, half, WHITE, thick=1.0, rise=1.9, cover=RED)
    for a, e, top in steps:                                     # (closed underneath)
        if top - 1.0 > F0 + 0.1:
            bx(b, -6.6, 6.6, F0, top - 1.0, a, e, PINK_PALE)
    banister(b, "z", -6.7, steps, GOLD, t=0.5)
    banister(b, "z", 6.7, steps, GOLD, t=0.5)
    bx(b, -7.0, 7.0, half - 1.0, half, -116.0, -105.0, WHITE)
    on(b, -5.6, 5.6, -114.6, -105.0, half, RED)
    rail(b, "x", -115.75, -7.0, 7.0, half, GOLD, h=2.8, t=0.5)
    for sx in (-1.0, 1.0):
        treads(b, "x", sx * 7.0, sx * 15.0, -116.0, -105.0, half, F1, WHITE, thick=1.0, rise=1.8, cover=RED)
        # (the newels are pawns, from some other game)
        pole(b, sx * 8.4, -87.4, F0, F0 + 1.0, 2.6, INK if sx < 0 else CREAM)
        pole(b, sx * 8.4, -87.4, F0 + 1.0, F0 + 3.4, 1.4, INK if sx < 0 else CREAM)
        b.sphere([sx * 8.4, F0 + 4.3, -87.4], [2.2, 2.2, 2.2], INK if sx < 0 else CREAM)
        for z in (-115.0, -106.0):                              # what holds the landing up
            pole(b, sx * 14.2, z, F0, half + 3.0, 1.0, GOLD)
    g = 0.25
    rail(b, "x", -88.0 + g, -15.0 - 2 * g, 15.0 + 2 * g, F1, WHITE, h=3.0, t=0.5, posts=GOLD, every=5.0)
    for sx in (-1.0, 1.0):
        rail(b, "z", sx * (15.0 + g), -104.8, -88.0, F1, WHITE, h=3.0, t=0.5, posts=GOLD, every=5.0)
    rail(b, "x", -116.0 - g, -15.0, 15.0, F1, WHITE, h=3.0, t=0.5, posts=GOLD, every=5.0)
    # first floor to second, along the back wall
    steps = treads(b, "x", -12.0, 14.0, IZ0, -121.0, F1, F2, WHITE, thick=1.0, rise=1.9, cover=SKYBLUE)
    for a, e, top in steps:
        if top - 1.0 > F1 + 0.1:
            bx(b, a, e, F1, top - 1.0, IZ0, -121.3, LILAC)
    banister(b, "x", -121.3, steps, GOLD, t=0.4)
    rail(b, "x", -121.0 + g, -3.0 - 2 * g, 14.0, F2, WHITE, h=3.0, t=0.5, posts=GOLD, every=5.0)
    rail(b, "z", -3.0 - g, IZ0, -121.0, F2, WHITE, h=3.0, t=0.5)
    # the attic ladder: lolly sticks, flat side up
    steps = treads(b, "z", -78.0, -104.0, -4.0, 4.0, F2, F3, (PINE, "#f0cf98"), thick=0.7, rise=1.9)
    for sx in (-1.0, 1.0):
        for a, e, top in steps:
            bx(b, sx * 4.0 - 0.3, sx * 4.0 + 0.3, top - 1.6, top + 2.2, a, e, RED if sx < 0 else BLUE)
        rail(b, "z", sx * (4.0 + g), -104.0, -87.0, F3, PINE, h=3.0, t=0.5)
    rail(b, "x", -87.0 + g, -4.0 - 2 * g, 4.0 + 2 * g, F3, PINE, h=3.0, t=0.5)
    # round the kitchen's trap door
    rail(b, "z", HOLE_K[1] + g, HOLE_K[2] - 0.5, HOLE_K[3], F0, PINE, h=3.0, t=0.5, posts=RED, every=5.0)
    rail(b, "x", HOLE_K[3] + g, IX0, HOLE_K[1] + 2 * g, F0, PINE, h=3.0, t=0.5, posts=RED, every=4.0)


def _roof(b: ArenaArea) -> None:
    """The back slope in steps, tiled in scallops; the gable ends; the front
    slope lifted up like a lid and propped on a pencil, so that you can read
    what somebody wrote on the inside."""
    y0 = F3
    bx(b, HX0, HX1, y0, 56.6, HZ0, IZ0, PINK)
    top, z = 56.6, HZ0 - 1.4
    for k in range(4):
        z1 = z + 9.6
        for i in range(12):
            a = HX0 - 2.0 + i * (HX1 - HX0 + 4.0) / 12
            part = bx(b, a, a + (HX1 - HX0 + 4.0) / 12, top, top + 1.2, z, z1, ROOF if (i + k) % 2 else ROOF_DARK, decal="dh_scallop")
            part["dw"] = 1
        if k < 3:
            bx(b, HX0 - 1.0, HX1 + 1.0, top + 1.2, top + 4.0, z1 - 1.2, z1, WHITE)
        z, top = z1 - 1.2, top + 4.0
    ridge_z, ridge_y = z + 1.2, top - 4.0
    bx(b, HX0 - 2.0, HX1 + 2.0, ridge_y - 1.0, ridge_y + 2.0, ridge_z, ridge_z + 1.0, WHITE)
    # the gable ends, stepped like the slope they carried
    for x0, x1 in ((HX0, IX0), (IX1, HX1)):
        zs, tops = IZ0, 56.6
        for ze, yt in ((-121.8, 56.6), (-113.4, 60.6), (-105.0, 64.6), (ridge_z, 68.6), (-90.0, 64.6), (-83.0, 60.6), (-77.0, 56.6),
                       (HZF, 52.6)):
            bx(b, x0, x1, y0, yt, zs, ze, PINK)
            zs = ze
        bx(b, x0 - 0.4, x1 + 0.4, 69.0, 78.0, -106.0, -99.5, "#e88a72", decal="bricks")
        bx(b, x0 - 1.0, x1 + 1.0, 78.0, 79.4, -106.8, -98.7, WHITE)
        for k, (dy, s) in enumerate(((81.0, 5.0), (84.4, 6.4), (88.6, 7.4))):     # cotton-wool smoke
            b.sphere([(x0 + x1) / 2.0 + k * 1.3, dy, -102.7 - k * 0.8], [s, s * 0.86, s], "#ffffff", collide=False)
    # the lid
    tilt, long_, n = 0.5, 40.0, 4
    cy, cz = ridge_y + 1.6 + math.cos(tilt) * long_ / 2.0, ridge_z + 0.6 + math.sin(tilt) * long_ / 2.0
    w = (HX1 - HX0 + 4.0) / n
    for i in range(n):
        x = HX0 - 2.0 + (i + 0.5) * w
        b.box([x, cy, cz], [w - 0.1, long_, 1.2], "#efcf98", r=[tilt, 0.0, 0.0], collide=False, decal="dh_lid%d" % (i + 1))
    for x in (HX0 - 2.4, HX1 + 2.4):
        b.box([x, cy, cz], [0.8, long_ + 1.0, 1.8], WHITE, r=[tilt, 0.0, 0.0], collide=False)
    b.box([0.0, cy + math.cos(tilt) * (long_ / 2.0 + 0.6), cz + math.sin(tilt) * (long_ / 2.0 + 0.6)],
          [HX1 - HX0 + 5.6, 1.2, 1.8], WHITE, r=[tilt, 0.0, 0.0], collide=False)
    # the pencil
    head = ridge_y + 1.0 + (-84.0 - ridge_z) / math.tan(tilt)
    b.add("hexprism", [52.0, (F3 + 4.0 + head) / 2.0, -84.0], [2.6, head - F3 - 4.0, 2.6], YELLOW, collide=True)
    b.cyl([52.0, F3 + 2.8, -84.0], [2.7, 2.4, 2.7], SILVER, material="metal")
    b.cyl([52.0, F3 + 0.8, -84.0], [2.5, 1.6, 2.5], PINK_DEEP)


def _leaves(b: ArenaArea) -> None:
    """The front of the house, swung open: two walls out over the garden,
    bricks and shutters on the outside, on the inside the paper of the rooms
    they shut -- and a way up along each."""
    y0, y1 = 1.0, F3
    for sx in (-1.0, 1.0):
        at = sx * (HX1 + LEAF / 2.0)
        door2 = (-32.0, -22.0, F2, F2 + 10.0)
        wins = [(-38.0, -29.0, 5.0, 12.0), (-22.0, -13.0, 5.0, 12.0), (-68.0, -61.0, F1 + 3.4, F1 + 3.4 + WIN),
                (-42.0, -33.0, F1 + 3.4, F1 + 3.4 + WIN), (-22.0, -13.0, F1 + 3.4, F1 + 3.4 + WIN),
                (-64.0, -55.0, F2 + 3.4, F2 + 3.4 + WIN), (-48.0, -39.0, F2 + 3.4, F2 + 3.4 + WIN),
                (-17.0, -10.0, F2 + 3.4, F2 + 3.4 + WIN)]
        wall_with(b, "z", at, LEAF, HZF, LEAF_Z, y0, y1, PINK, [GATE, door2], wins, frame=WHITE, out=int(sx))
        # hinges, a cornice, a string course, quoins down the free edge
        out, face = sx * (HX1 + LEAF), sx * HX1
        for y in (4.0, 21.0, 40.0):
            b.cyl([sx * (HX1 + 0.3), y + 1.4, HZF], [1.6, 3.0, 1.6], GOLD, material="metal")
        bx(b, min(face - sx * 0.5, out + sx * 0.8), max(face - sx * 0.5, out + sx * 0.8), F3, F3 + 1.4, HZF + 0.3, LEAF_Z + 0.6, WHITE)
        for ya in (14.0, 29.6):
            for a, e in _spans(HZF, LEAF_Z, [(door2[0], door2[1])] if ya > 40 else []):
                bx(b, min(out, out + sx * 0.4), max(out, out + sx * 0.4), ya, ya + 1.0, a, e, WHITE)
        for k in range(15):
            w = 3.0 if k % 2 else 2.0
            bx(b, min(out, out + sx * 0.3), max(out, out + sx * 0.3), y0 + k * 3.0, y0 + k * 3.0 + 2.8, LEAF_Z - w, LEAF_Z, WHITE)
        # shutters, and boxes of buttons in flower
        for a, e, sill, head in wins:
            for z in (a - 2.0, e + 2.0):
                if HZF + 1.4 < z < LEAF_Z - 3.4 and not (GATE[0] - 1.6 < z < GATE[1] + 1.6 and sill < 13.0) and \
                        not (door2[0] - 1.8 < z < door2[1] + 1.8 and sill > F2):
                    bx(b, min(out, out + sx * 0.3), max(out, out + sx * 0.3), sill, head, z - 1.3, z + 1.3, MINT_DEEP)
            if sill < 13.0 or sill > F2:
                bx(b, min(out, out + sx * 1.8), max(out, out + sx * 1.8), sill - 1.9, sill - 0.6, a, e, MINT)
                for k in range(4):
                    b.sphere([out + sx * 1.0, sill - 0.4, a + 1.2 + k * (e - a - 2.4) / 3.0], [1.3, 1.1, 1.3],
                             (RED, YELLOW, WHITE, PURPLE)[(k + int(a)) % 4], collide=False)
        # the paper of the rooms, inside
        bands = ((y0, C0 - 0.4, (MINT, TEAL)[sx > 0], ("dh_cherry", "dh_damask")[sx > 0]), (C0 + 0.4, C1 - 0.4, (LILAC, PINK_PALE)[sx > 0],
                 ("dh_fleur", "dh_seahorse")[sx > 0]), (C1 + 0.4, y1 - 0.4, (SKYBLUE, PEACH)[sx > 0], ("dh_cloud", "dh_bow")[sx > 0]))
        holes = [GATE, door2] + wins
        for ya, yb, c, dec in bands:
            paper(b, "z", face, -int(sx), HZF + 0.4, LEAF_Z - 0.3, ya, yb, c, dec, [h for h in holes if h[2] < yb and h[3] > ya], size=4.8)
        # up at the second floor: a gallery the length of the leaf
        g0, g1 = min(sx * 58.0, sx * HX1), max(sx * 58.0, sx * HX1)
        slab(b, rect(g0, g1, HZF, -18.0), F2, 1.0, WHITE)
        tiled(b, rect(g0, g1, HZF, -18.0), F2, PASTELS[0 if sx < 0 else 5], "dh_board", 9.0)
        rail(b, "z", sx * 58.25, HZF, -18.0, F2, WHITE, h=3.0, t=0.5, posts=GOLD, every=6.0)
        rail(b, "x", -18.25, g0 + (0.5 if sx > 0 else 0.0), g1 - (0.5 if sx < 0 else 0.0), F2, WHITE, h=3.0, t=0.5)
        # and at the first floor a shorter one, where the way up arrives
        slab(b, rect(g0, g1, HZF, -48.0), F1, 1.0, WHITE)
        tiled(b, rect(g0, g1, HZF, -48.0), F1, PASTELS[4 if sx < 0 else 1], "dh_board", 9.0)
        rail(b, "z", sx * 58.25, HZF, -48.0, F1, WHITE, h=3.0, t=0.5, posts=GOLD, every=6.0)
        for z in (-66.0, -50.0, -34.0, -20.0):                  # drawing pins hold it all up
            for y in (F1, F2):
                if y == F2 or z < -48.0:
                    b.cone([sx * 65.0, y - 1.8, z], [2.0, 1.6, 2.0], (RED, BLUE)[sx > 0], r=[math.pi, 0.0, 0.0], collide=False)
    # west: a ribbon, pinned up in steps; east: picture books, in a pile that climbs
    ramp = treads(b, "z", -10.0, -48.0, -66.0, -58.0, 1.0, F1, (PINK_DEEP, "#f28db0"), thick=0.8, rise=1.45)
    for a, e, top in ramp:
        for x in (-65.7, -58.3):
            bx(b, x - 0.3, x + 0.3, top, top + 0.16, a, e, WHITE)
        if top > 9.6:
            bx(b, -58.5, -58.0, top, top + 2.8, a, e, WHITE)
    b.add("bowtie", [-67.2, 41.0, LEAF_Z + 0.5], [9.0, 7.0, 1.6], PINK_DEEP, collide=False)
    books = treads(b, "z", -10.0, -48.0, 58.0, 66.0, 1.0, F1, (RED, BLUE, YELLOW, GREEN, PURPLE, ORANGE), thick=1.42, rise=1.45)
    for i, (a, e, top) in enumerate(books):
        y, k = top - 1.42, i
        while y > 1.05:
            k += 1
            h = min(1.42, y - 1.0)
            inset = 0.3 if k % 2 else 0.0
            bx(b, 58.0 + inset, 66.0, y - h, y, a, e, (TOYS + PASTELS)[(k * 5 + i * 3) % 12] if k % 2 == 0 else WHITE)
            y -= h
        if top > 9.6:
            bx(b, 58.0, 58.5, top, top + 2.8, a, e, WHITE)


# ================================================================ its rooms
Item = Tuple[Any, ...]


def props(b, y: float, items: Sequence[Item]) -> None:
    """Things to be, stood about a floor whose top is ``y``: (what, x, z,
    quarter turns, how far above the floor, may the hand have it)."""
    for item in items:
        key, x, z, q, up, live = tuple(item) + (0, 0.0, False)[len(item) - 3:]
        place(b, key, x, z, y + up, q, live=bool(live))


def dress(b, x0: float, x1: float, floor: float, ceiling: float, colour: str, decal: str, west, east, back,
          dado: str = "", edge: str = GOLD) -> None:
    """A room of the house: its paper on three sides (the fourth is the open
    front), a picture rail, a skirting."""
    y1 = ceiling
    paper(b, "z", x0, 1, IZ0, HZF - 0.1, floor, y1, colour, decal, west, dado=dado)
    paper(b, "z", x1, -1, IZ0, HZF - 0.1, floor, y1, colour, decal, east, dado=dado)
    paper(b, "x", IZ0, 1, x0 + 0.05, x1 - 0.05, floor, y1, colour, decal, back, dado=dado)
    # a line of gilt round the top, where the pictures would hang from
    ghost(b, x0 + 0.1, x1 - 0.1, y1 - 1.5, y1 - 1.1, IZ0 + 0.05, IZ0 + 0.1, edge)
    for x, inward in ((x0, 1.0), (x1, -1.0)):
        ghost(b, min(x + inward * 0.05, x + inward * 0.1), max(x + inward * 0.05, x + inward * 0.1), y1 - 1.5, y1 - 1.1,
              IZ0 + 0.1, HZF - 0.1, edge)


def boards(b, x0: float, x1: float, floor: float, colour: str, decal: str, size: float,
           holes: Sequence[Tuple[float, float, float, float]] = (), z0: float = IZ0, z1: float = HZF) -> None:
    for piece in carve(rect(x0, x1, z0, z1), [(h[0] - 0.02, h[1] + 0.02, h[2] - 0.02, h[3] + 0.02) for h in holes]):
        tiled(b, piece, floor, colour, decal, size)


def _holes(doors, wins, lo: float, hi: float) -> List[Tuple[float, float, float, float]]:
    return [h for h in list(doors) + list(wins) if h[2] < hi and h[3] > lo]


def _part_holes(table, floor: float) -> List[Tuple[float, float, float, float]]:
    return [(a, e, floor - 1.0, floor + 9.6) for a, e in table[floor]]


W0, W1 = IX0, -BAY - P / 2.0                  # the three bays, wall to wall
M0, M1 = -BAY + P / 2.0, BAY - P / 2.0
E0, E1 = BAY + P / 2.0, IX1


def _kitchen(b: ArenaArea) -> None:
    """Mint green; a dinner that has been on the table since 1951, because it
    is glued to the plates; a trap door in the corner nobody mentions."""
    y = F0
    dress(b, W0, W1, F0, C0, MINT, "dh_cherry", _holes(WEST_DOORS, WEST_WINS, F0, C0), _part_holes(PART_W, F0), (), dado=WHITE)
    boards(b, W0, W1, F0, "#e8fbf2", "dh_check", 8.0, [HOLE_K])
    back = IZ0 + 1.8
    stamp(b, fx.sink_unit(5.0), -50.5, back, y)
    stamp(b, fx.counter(6.0, body=WHITE, top="#5a4a6a", doors=MINT), -45.0, back, y)
    stamp(b, fx.stove(4.6), -39.7, back, y)
    stamp(b, fx.counter(6.0, body=WHITE, top="#5a4a6a", doors=MINT), -34.4, back, y)
    for x in (-40.6, -38.8):                                    # painted flames
        b.cone([x, y + 3.82, back + 0.8], [0.9, 1.1, 0.9], ORANGE, material="neon", collide=False)
    stamp(b, [B(0.0, 8.0, 0.0, 5.4, 3.6, 3.0, "#e8604a"), B(0.0, 7.6, 0.0, 6.0, 0.4, 3.4, GOLD, m="metal")], -39.7, IZ0 + 1.6, y)
    # the dresser and its plates (painted on, but nicely)
    stamp(b, [B(0.0, 0.0, 0.0, 7.6, 3.4, 2.4, PINE), B(0.0, 3.4, 0.0, 7.8, 0.3, 2.6, PINE_DARK), B(0.0, 3.7, -0.9, 7.6, 6.6, 0.5, PINE),
              B(0.0, 6.6, -0.2, 7.6, 0.24, 1.4, PINE_DARK), B(0.0, 10.3, -0.3, 8.0, 0.4, 1.8, PINE_DARK)]
          + [M("disc", -2.6 + k * 1.75, 4.2, -0.5, 1.7, 1.7, 0.2, WHITE) for k in range(4)]
          + [M("disc", -2.6 + k * 1.75, 7.2, -0.5, 1.9, 1.9, 0.2, (SKYBLUE, WHITE, PINK_PALE, WHITE)[k]) for k in range(4)], -26.6, IZ0 + 1.3, y)
    stamp(b, fx.table(12.0, 6.4, top=PINE, legs=PINE_DARK, cloth=RED), -42.0, -98.0, y)
    stamp(b, fx.fridge("#ffe9a8", 3.8, 3.4, 8.4), -62.6, -98.8, y, 1)
    stamp(b, fx.shelf_unit(7.0, 3, d=2.2, colour=WHITE, metal=False), -63.2, -76.6, y, 1)
    stamp(b, fx.pendant(3.6, shade=RED), -42.0, -98.0, C0)
    stamp(b, fx.pendant(3.6, shade=RED), -42.0, -82.0, C0)
    # a wristwatch hung up by its strap is a kitchen clock
    x = W1 - 0.05
    flat(b, x, y + 7.6, -98.0, 2.6, 11.6, "#a8482a", "leather", "x-", depth=0.3)
    b.add("disc", [x - 0.6, y + 8.0, -98.0], [5.6, 5.6, 0.9], GOLD, r=[0.0, -math.pi / 2.0, 0.0], material="metal")
    b.add("disc", [x - 1.05, y + 8.0, -98.0], [4.8, 4.8, 0.2], WHITE, r=[0.0, -math.pi / 2.0, 0.0], decal="dh_watch", collide=False)
    # one match, struck once, is a broom
    pole(b, -54.4, -124.0, y, y + 7.0, 0.5, PINE)
    pole(b, -54.4, -124.0, y + 7.0, y + 8.0, 0.9, "#5a3a3a")
    tall = fx.shelf_tops(3)
    props(b, y, (("dining_chair", -45.0, -103.0, 0), ("dining_chair", -39.0, -103.0, 0), ("dining_chair", -45.0, -93.0, 2),
                 ("dining_chair", -39.0, -93.0, 2), ("lobster", -45.2, -98.0, 0, 3.05, 1), ("ham", -41.8, -98.4, 0, 3.05, 1),
                 ("jelly", -38.6, -97.6, 0, 3.05, 1), ("toy_cup", -43.8, -96.0, 0, 3.05), ("thimble", -53.0, -104.6),
                 ("toy_pot", -46.6, -126.4, 0, fx.COUNTER_TOP), ("teapot", -43.6, -126.6, 0, fx.COUNTER_TOP),
                 ("wood_fruit", -36.0, -126.4, 0, fx.COUNTER_TOP), ("wood_pear", -33.4, -126.6, 0, fx.COUNTER_TOP),
                 ("egg_cup", -26.0, -127.0, 0, 3.7), ("cookie_jar", -63.2, -78.6, 1, tall[1]), ("pie", -63.2, -75.4, 1, tall[1]),
                 ("candle", -63.2, -77.0, 1, tall[2]), ("wood_fruit", -28.0, -108.0, 0, 0.0, 1), ("footstool", -30.0, -76.0, 1),
                 ("laundry_basket", -26.0, -118.0, 1), ("thimble", -54.0, -80.0, 0, 0.0, 1)))


def _hall(b: ArenaArea) -> None:
    """Primrose; the grand staircase; the ancestors, who are postage stamps."""
    y = F0
    dress(b, M0, M1, F0, C0, PRIMROSE, "rosebuds", _part_holes(PART_W, F0), _part_holes(PART_E, F0), (), dado=WHITE)
    boards(b, M0, M1, F0, WHITE, "dh_lozenge", 7.0)
    for x in (-13.0, 13.0):                                     # hall tables, a mirror and a map over them
        stamp(b, fx.dresser(PINE, 5.0, 2.2, 3.0), x, -126.9, y)
    flat(b, -13.0, y + 7.6, IZ0 + 0.05, 4.6, 5.6, "#cfe8ff", "mirror", "z+", depth=0.2)
    flat(b, 13.0, y + 7.6, IZ0 + 0.05, 5.0, 5.0, CREAM, "pb_map", "z+", depth=0.2)
    on(b, -5.6, 5.6, -80.0, -73.0, y + 0.04, "#a87440", decal=sign_decal("MIND THE HAND", "#a87440", CREAM, 1.6))
    for z, dec in ((-94.0, "dh_stamp1"), (-99.0, "dh_stamp2"), (-122.0, "dh_stamp3")):
        for x, side in ((M0 + 0.05, "x+"), (M1 - 0.05, "x-")):
            flat(b, x, y + 8.4, z, 4.4, 4.4, WHITE, dec if side == "x+" else {"dh_stamp1": "dh_stamp4", "dh_stamp2": "dh_stamp3",
                                                                            "dh_stamp3": "dh_stamp2"}[dec], side, depth=0.2)
    stamp(b, fx.pendant(3.0, shade=PINK), 0.0, -78.0, C0)
    props(b, y, (("watch_clock", -19.8, -89.4, 1), ("umbrella_stand", 19.6, -89.6, 0), ("dolly", -13.0, -76.0, 0, 0.0, 1),
                 ("hatbox", 13.4, -127.0, 0, 3.2), ("candelabra", -12.0, -127.2, 0, 3.2), ("potted_plant", 19.6, -101.0),
                 ("potted_plant", -19.6, -101.0), ("abc_block", 13.0, -77.0, 0, 0.0, 1), ("reel", 0.0, -111.0, 0),
                 ("button", -3.8, -112.4, 0, 0.0, 1), ("pram", 11.0, -83.0, 1), ("stamp", -10.0, -83.0, 0)))


def blank_books(w: float, h: float, seed: int) -> List[cat.Part]:
    """A case of books by nobody, about nothing: every spine is blank."""
    parts = [B(0.0, 0.0, -0.1, w, h, 1.8, WOOD_DARK), B(0.0, h, 0.0, w + 0.3, 0.3, 2.1, GOLD)]
    shades = (WHITE, CREAM, PINK_PALE, "#e4f4ec", "#e8e4fa", "#fff3c4")
    for k in range(int((h - 0.6) // 2.5)):
        x, n = -w / 2.0 + 0.4, 0
        while x < w / 2.0 - 1.0:
            bw = 0.7 + ((seed + k * 7 + n * 3) % 4) * 0.22
            parts.append(B(x + bw / 2.0, 0.4 + k * 2.5, 0.88, bw - 0.05, 1.7 + ((seed + k * 5 + n * 11) % 4) * 0.16, 0.2,
                           shades[(seed + k * 3 + n) % len(shades)]))
            x += bw
            n += 1
    return parts


def _library(b: ArenaArea) -> None:
    """Deep teal; four hundred blank books and one that is not; a fire cut
    from foil; the desk is a matchbox."""
    y = F0
    dress(b, E0, E1, F0, C0, TEAL, "dh_damask", _part_holes(PART_E, F0), _holes(EAST_DOORS, EAST_WINS, F0, C0), (), dado="#1f6a70")
    boards(b, E0, E1, F0, "#c08a54", "planks", 9.0)
    for x, w, seed in ((28.6, 11.6, 1), (57.6, 12.6, 4)):
        stamp(b, blank_books(w, 12.4, seed), x, IZ0 + 1.05, y)
    stamp(b, blank_books(9.0, 9.4, 2), E1 - 1.05, -97.6, y, 3)
    stamp(b, blank_books(9.0, 9.4, 7), E0 + 1.05, -95.0, y, 1)
    stamp(b, fx.fireplace(9.0, 7.0, 2.4), 43.0, IZ0 + 1.25, y)
    flat(b, 43.0, y + 10.2, IZ0 + 0.05, 7.0, 5.4, WHITE, "dh_stamp4", "z+", depth=0.25)
    # the ladder to the top shelf: a zip, undone
    for x in (24.4, 27.0):
        bx(b, x - 0.2, x + 0.2, y, y + 11.6, -125.4, -124.9, GOLD, material="metal")
    for k in range(7):
        bx(b, 24.6, 26.8, y + 0.8 + k * 1.5, y + 1.1 + k * 1.5, -125.35, -124.95, SILVER, material="metal")
    # a stamp for a rug, a matchbox for a desk
    on(b, 34.0, 52.0, -112.0, -96.0, y + 0.04, WHITE, decal="dh_stamp3")
    stamp(b, [B(0.0, 2.2, 0.0, 9.0, 1.4, 4.4, YELLOW), B(0.0, 2.3, 2.24, 8.4, 1.2, 0.08, CREAM, dec="dh_match"),
              B(-3.9, 0.0, 0.0, 0.5, 2.2, 3.6, PINE), B(3.9, 0.0, 0.0, 0.5, 2.2, 3.6, PINE)], 44.0, -84.0, y)
    b.cyl([47.0, y + 5.0, -84.6], [0.3, 2.8, 0.3], GOLD, material="metal")
    b.cone([47.0, y + 6.8, -84.6], [2.4, 1.4, 2.4], GREEN)
    ghost(b, 46.7, 47.3, y + 5.7, y + 6.1, -84.9, -84.3, GLOW, material="neon")
    stamp(b, fx.pendant(3.4, shade=GREEN), 43.0, -102.0, C0)
    props(b, y, (("armchair", 36.0, -110.0, 1), ("armchair", 50.4, -110.0, 3), ("side_table", 43.2, -113.0), ("marble", 43.2, -113.0, 0, 2.6, 1),
                 ("globe", 60.0, -101.0), ("stamp_snail", 30.0, -86.0, 1, 0.0, 1), ("book_stack", 41.6, -84.0, 0, 3.6, 1),
                 ("dining_chair", 44.0, -80.0, 2), ("crayon", 61.6, -76.4, 0, 0.0, 1), ("crayon_blue", 59.4, -75.2, 0),
                 ("mantel_clock", 43.0, -127.0, 0, 7.5), ("candle", 39.6, -127.0, 0, 7.5), ("lantern", 60.6, -120.0, 0),
                 ("abc_block_b", 31.0, -75.6, 0), ("potted_plant", 25.6, -101.4)))


CONS = rect(HX1, 101.0, -126.0, -92.0)


def _conservatory(b: ArenaArea) -> None:
    """Glass, and everything in it plastic and always in flower; on its roof
    a terrace that opens off the bathroom, with a stair down the far side."""
    x0, x1, z0, z1 = CONS
    y = F0
    slab(b, rect(HX1 + 2.0, x1, z0, z1), y, y, PINE)
    boards(b, HX1 + 0.1, x1 - 1.2, y, WHITE, "dh_check", 7.0, z0=z0 + 1.2, z1=z1 - 1.2)
    # posts and panes: a low wall, glass, a white frame every seven
    def glazed(axis: str, at: float, lo: float, hi: float, gap: Tuple[float, float] = (0.0, 0.0)) -> None:
        n = max(1, int(round((hi - lo) / 7.0)))
        for k in range(n + 1):
            u = lo + (hi - lo) * k / n
            if gap[0] + 0.5 < u < gap[1] - 0.5:
                continue
            u = min(hi - 0.4, max(lo + 0.4, u))
            if axis == "x":
                bx(b, u - 0.4, u + 0.4, y, C0, at - 0.6, at + 0.6, WHITE)
            else:
                bx(b, at - 0.6, at + 0.6, y, C0, u - 0.4, u + 0.4, WHITE)
        for a, e in _spans(lo, hi, [gap] if gap[1] > gap[0] else []):
            for ya, yb, c, t, kw in ((y, y + 2.6, "#ffe3ea", 0.45, {}), (y + 2.6, C0 - 1.0, "#d6f4ff", 0.12, {"material": "glass", "alpha": 0.3}),
                                     (C0 - 1.0, C0, WHITE, 0.5, {})):
                p, q = a + (0.4 if a == lo else 0.0), e - (0.4 if e == hi else 0.0)
                if axis == "x":
                    bx(b, p, q, ya, yb, at - t, at + t, c, **kw)
                else:
                    bx(b, at - t, at + t, ya, yb, p, q, c, **kw)
    glazed("x", z0 + 0.6, HX1, x1)
    glazed("x", z1 - 0.6, HX1, x1, (76.0, 86.0))
    glazed("z", x1 - 0.6, z0 + 1.2, z1 - 1.2)
    bx(b, 76.0, 86.0, y + 10.0, C0 - 1.0, z1 - 1.0, z1 - 0.2, WHITE)
    slab(b, rect(HX1, x1, z0, z1), F1, 1.0, "#f4fbf0")
    slab(b, rect(75.0, 87.0, z1, z1 + 2.4), 1.0, 1.0, PINE_DARK)
    # plastic palms, the kind that push into a base with studs on
    for x, z, h in ((94.6, -119.6, 9.0), (72.0, -121.0, 8.0), (95.0, -98.0, 7.6)):
        bx(b, x - 2.4, x + 2.4, y, y + 0.8, z - 2.4, z + 2.4, GREEN, studs=True)
        for k in range(4):
            pole(b, x, z, y + 0.8 + k * h / 4.0, y + 0.8 + (k + 1) * h / 4.0 - 0.1, 1.5 - k * 0.16, "#b8783c")
        for k in range(4):
            a = k * math.pi / 2.0
            b.box([x + math.cos(a) * 1.9, y + h + 0.9, z + math.sin(a) * 1.9], [3.6 if k % 2 == 0 else 1.3, 0.4, 1.3 if k % 2 == 0 else 3.6],
                  "#4fc45a", collide=False)
            b.box([x + math.cos(a) * 3.8, y + h + 0.56, z + math.sin(a) * 3.8], [1.4, 0.4, 1.4], "#3aa848", collide=False)
    # a bottle-cap fountain
    pole(b, 83.0, -112.0, y, y + 1.2, 6.6, RED, material="metal")
    b.cyl([83.0, y + 1.24, -112.0], [5.8, 0.1, 5.8], "#8adcf8", material="glass", collide=False)
    pole(b, 83.0, -112.0, y + 1.2, y + 3.4, 0.8, GOLD, material="metal")
    pole(b, 83.0, -112.0, y + 3.4, y + 3.8, 2.6, GOLD, material="metal")
    stamp(b, fx.bench(6.0, wood=WHITE, iron=WHITE), 88.0, -123.6, y)
    # up on the terrace: planters, a parasol out of a cocktail
    for x, z, w, d in ((84.0, -124.2, 22.0, 2.4), (72.6, -93.6, 11.0, 2.2)):
        bx(b, x - w / 2.0, x + w / 2.0, F1, F1 + 1.5, z - d / 2.0, z + d / 2.0, MINT)
        bx(b, x - w / 2.0 + 0.3, x + w / 2.0 - 0.3, F1 + 1.5, F1 + 1.6, z - d / 2.0 + 0.3, z + d / 2.0 - 0.3, "#7a5238")
        for k in range(int(w // 2.2)):
            fx_ = x - w / 2.0 + 1.4 + k * 2.2
            pole(b, fx_, z, F1 + 1.6, F1 + 3.0, 0.2, GREEN, collide=False)
            b.sphere([fx_, F1 + 3.1, z], [1.7, 0.6, 1.7], (RED, YELLOW, PINK, WHITE, PURPLE)[k % 5], collide=False)
    rail(b, "x", z0 + 0.25, HX1, x1, F1, WHITE, h=3.0, t=0.5, posts=GOLD, every=6.0)
    rail(b, "x", z1 - 0.25, HX1, x1, F1, WHITE, h=3.0, t=0.5, posts=GOLD, every=6.0)
    rail(b, "z", x1 - 0.25, -116.0, z1 - 0.5, F1, WHITE, h=3.0, t=0.5, posts=GOLD, every=6.0)
    pole(b, 88.0, -106.0, F1, F1 + 8.4, 0.5, PINE)
    b.cone([88.0, F1 + 9.0, -106.0], [11.0, 2.6, 11.0], PINK_DEEP, collide=False, decal="bigtop_stripes")
    b.sphere([88.0, F1 + 10.6, -106.0], [1.0, 1.0, 1.0], YELLOW, collide=False)
    # the stair down the far side: rulers would be too grand, so lolly sticks
    slab(b, rect(x1, 110.0, z0, -116.0), F1, 1.0, PINE)
    steps = treads(b, "z", -116.0, -93.5, x1, 110.0, F1, 1.66, (PINE, "#f0cf98"), thick=0.9, rise=1.7)
    banister(b, "z", 109.75, steps, WHITE, t=0.5)
    rail(b, "z", 109.75, z0, -116.0, F1, WHITE, h=3.0, t=0.5)
    rail(b, "x", z0 + 0.25, x1, 109.5, F1, WHITE, h=3.0, t=0.5)
    for z in (-125.0, -117.0):
        pole(b, 109.0, z, 0.0, F1 - 1.0, 1.0, WHITE)
    props(b, y, (("birdcage", 72.0, -98.0), ("potted_plant", 90.4, -103.0), ("flower_pot", 77.0, -122.8, 0, 0.0, 1), ("watering_can", 88.4, -117.4, 1),
                 ("wood_pear", 92.0, -110.0, 0, 0.0, 1), ("lollipop", 71.0, -101.4, 0), ("toy_cup", 74.4, -113.6, 0, 0.0, 1)))
    props(b, F1, (("armchair", 80.4, -106.0, 1), ("side_table", 84.6, -106.0), ("teapot", 84.6, -106.0, 0, 2.6, 1), ("peg_doll", 95.0, -100.0, 0, 0.0, 1),
                  ("flower_pot", 96.6, -120.0)))


def comb_harp() -> List[cat.Part]:
    """A pocket comb stood on end, which is a harp if you are small enough."""
    parts = [B(0.0, 0.0, 0.0, 7.0, 0.8, 2.6, "#b8447a"), B(-3.0, 0.8, 0.0, 0.8, 8.6, 1.0, "#e0709c"), B(0.0, 9.4, 0.0, 7.0, 0.9, 1.0, "#e0709c")]
    for k in range(9):
        parts.append(B(-2.2 + k * 0.62, 0.8, 0.0, 0.3, 8.6 - k * 0.2, 0.7, "#f490b4"))
    return parts


def _ballroom(b: ArenaArea) -> None:
    """Lilac and gilt; a floor of dominoes; a musical box in the middle with
    two dolls on it who have never once stopped waltzing."""
    y = F1
    backs = _holes((), BACK_WINS, F1, C1)
    dress(b, W0, W1, F1, C1, LILAC, "dh_fleur", _holes((), WEST_WINS, F1, C1), _part_holes(PART_W, F1), [h for h in backs if h[1] < W1])
    boards(b, W0, W1, F1, WHITE, "dh_dominofloor", 7.0)
    for k, (d, c) in enumerate(((15.0, GOLD), (13.4, "#fff6e0"))):       # the musical box
        b.cyl([-43.4, y + 0.6 + k * 0.6, -98.0], [d, 1.2 if k == 0 else 0.4, d], c, material="metal" if k == 0 else "")
    slab(b, rect(W0 + 0.1, -48.0, IZ0 + 0.1, -119.4), y + 1.2, 1.2, "#a8703e")
    tiled(b, rect(W0 + 0.1, -48.0, IZ0 + 0.1, -119.4), y + 1.2, "#c88a50", "planks", 8.0)
    stamp(b, comb_harp(), -52.4, -124.4, y + 1.2)
    for z in (-96.0, -91.4, -86.8):                              # foil for mirrors, all down the partition
        flat(b, W1 - 0.05, y + 7.0, z - 4.6, 3.8, 9.0, "#dff2ff", "mirror", "x-", depth=0.2)
    for x in (-54.0, -33.0):
        stamp(b, fx.pendant(2.6, shade=GOLD), x, -84.0, C1)
        stamp(b, fx.pendant(2.6, shade=GOLD), x, -112.0, C1)
    b.cyl([-43.4, C1 - 1.4, -98.0], [0.2, 2.8, 0.2], GOLD, collide=False, material="metal")
    b.add("torus", [-43.4, C1 - 3.0, -98.0], [7.0, 1.2, 7.0], GOLD, collide=False, material="metal")
    for k in range(8):                                           # a necklace for a chandelier
        a = k * math.tau / 8.0
        b.sphere([-43.4 + math.cos(a) * 3.3, C1 - 3.7, -98.0 + math.sin(a) * 3.3], [1.0, 1.3, 1.0], (WHITE, SKYBLUE)[k % 2], collide=False,
                 material="neon")
    b.sphere([-43.4, C1 - 3.2, -98.0], [1.4, 1.8, 1.4], WHITE, collide=False, material="neon")
    stamp(b, fx.sofa(PINK_DEEP, 9.0, 3.4), -30.0, IZ0 + 1.8, y)
    props(b, y + 1.2, (("upright", -60.0, -126.4), ("footstool", -60.0, -122.6), ("gramophone", -50.0, -121.2, 0, 0.0)))
    props(b, y, (("dining_chair", -62.8, -104.0, 1), ("dining_chair", -62.8, -99.0, 1), ("dolly", -62.6, -82.0, 1, 0.0, 1),
                 ("candelabra", -46.6, -127.4), ("music_box", -29.0, -90.0, 0, 0.0, 1), ("skittle", -26.0, -117.4, 0, 0.0, 1),
                 ("safety_pin", -56.0, -76.0, 1, 0.0, 1), ("reel_blue", -27.0, -100.0), ("bouquet", -25.0, -103.0), ("toy_drum", -46.0, -117.6),
                 ("tin_soldier", -31.0, -76.0, 0, 0.0, 1), ("domino", -54.4, -110.0, 0)))


def _landing(b: ArenaArea) -> None:
    """Round the well of the stairs: the long gallery, all four of its
    pictures; a sofa for two and one doll who is never where you left them."""
    y = F1
    backs = [h for h in _holes((), BACK_WINS, F1, C1) if M0 < h[0] and h[1] < M1]
    dress(b, M0, M1, F1, C1, CREAM, "rosebuds", _part_holes(PART_W, F1), _part_holes(PART_E, F1), backs, dado=PINK_PALE)
    boards(b, M0, M1, F1, "#e8a4b4", "paisley", 8.0, [STAIR_1])
    for z, dec in ((-91.0, "dh_stamp4"), (-98.0, "dh_stamp1")):
        flat(b, M0 + 0.05, y + 8.0, z, 5.0, 5.0, WHITE, dec, "x+", depth=0.2)
        flat(b, M1 - 0.05, y + 8.0, z, 5.0, 5.0, WHITE, "dh_stamp2" if dec == "dh_stamp4" else "dh_stamp3", "x-", depth=0.2)
    stamp(b, fx.sofa(SKYBLUE, 9.0, 3.4), 0.0, -85.4, y)
    b.cyl([0.0, C1 - 3.7, -100.0], [0.24, 7.4, 0.24], GOLD, collide=False, material="metal")     # an ear-ring, hung in the well
    b.add("torus", [0.0, C1 - 5.4, -100.0], [4.4, 1.6, 4.4], GOLD, r=[math.pi / 2.0, 0.0, 0.0], collide=False, material="metal")
    b.add("teardrop", [0.0, C1 - 10.0, -100.0], [3.6, 5.6, 3.6], "#ff9ac0", collide=False, material="glass", alpha=0.85)
    props(b, y, (("armchair", -18.4, -91.0, 1), ("armchair", 18.4, -91.0, 3), ("side_table", -19.0, -87.4), ("candle", -19.0, -87.4, 0, 2.6, 1),
                 ("watch_clock", 19.4, -119.4, 3), ("abc_block_b", -12.0, -76.0, 0, 0.0, 1), ("book_stack", 12.0, -77.0, 0, 0.0, 1),
                 ("marble", 19.0, -101.0, 0, 0.0), ("pull_duck", 4.0, -78.0, 1, 0.0, 1), ("potted_plant", -19.4, -118.8), ("gift_box", 19.6, -87.2)))


def _bathroom(b: ArenaArea) -> None:
    """Pink; a bath full of glass water; a toothbrush as tall as the door and
    a towel that is really a plaster."""
    y = F1
    backs = [h for h in _holes((), BACK_WINS, F1, C1) if h[0] > E0]
    dress(b, E0, E1, F1, C1, PINK_PALE, "dh_seahorse", _part_holes(PART_E, F1), _holes(EAST_DOORS, EAST_WINS, F1, C1), backs, dado=WHITE)
    boards(b, E0, E1, F1, WHITE, "tiles", 6.0)
    stamp(b, fx.bathtub(5.4, 11.0), 44.0, -120.0, y, 1)
    stamp(b, fx.toilet(), 27.0, IZ0 + 1.9, y)
    stamp(b, fx.basin(), 60.6, IZ0 + 1.5, y)
    flat(b, 60.6, y + 7.4 + 4.6, IZ0 + 0.05, 4.0, 3.0, "#dff2ff", "mirror", "z+", depth=0.2)
    # the toothbrush, the soap, the sponge
    bx(b, E1 - 1.3, E1 - 0.2, y, y + 9.4, -119.0, -117.6, SKYBLUE)
    bx(b, E1 - 1.5, E1 - 0.1, y + 9.4, y + 12.6, -119.2, -117.4, WHITE)
    bx(b, E1 - 2.6, E1 - 1.5, y + 9.8, y + 12.2, -119.0, -117.6, MINT)
    stamp(b, [R(0.0, 0.0, 0.0, 6.4, 2.0, 4.0, "#ffd84a"), R(0.0, 2.0, 0.0, 5.0, 0.3, 2.6, "#ffe88a", dec=sign_decal("SOAP", "#ffe88a", "#c8901a", 2.0))],
          54.0, -78.4, y)
    stamp(b, [B(0.0, 0.0, 0.0, 7.4, 2.4, 5.0, "#ffc23a"), B(0.0, 2.4, 0.0, 7.4, 0.9, 5.0, GREEN)], 28.4, -94.6, y, 1)
    flat(b, E0 + 0.05, y + 6.2, -100.6, 3.4, 8.4, "#f0c8a0", "dh_plaster", "x+", depth=0.2)
    bx(b, E0 + 0.1, E0 + 0.6, y + 10.4, y + 10.8, -103.2, -98.0, SILVER, material="metal")
    stamp(b, fx.pendant(2.4, shade=SKYBLUE), 44.0, -96.0, C1)
    props(b, y, (("tin_bath", 46.0, -90.0, 1), ("toilet_rolls", 32.0, -126.6), ("pull_duck", 40.0, -112.4, 1, 0.0, 1), ("laundry_basket", 60.8, -96.6, 1),
                 ("sock_ball", 57.0, -88.0, 0, 0.0, 1), ("footstool", 56.4, -124.2, 0), ("rubber", 36.0, -80.0, 1, 0.0, 1),
                 ("hairbrush", 61.4, -82.6, 0), ("bin", 25.0, -121.0), ("thimble", 52.6, -112.6, 0, 0.0, 1), ("button", 33.6, -104.0, 0, 0.0)))


def tiny_house() -> List[cat.Part]:
    """The doll's house in the doll's house (and the doll's house in that)."""
    parts = [B(0.0, 0.0, 0.0, 14.0, 0.8, 7.0, PINE), B(0.0, 0.8, -2.9, 12.6, 11.4, 0.6, PINK), B(-6.6, 0.8, 0.0, 0.6, 11.4, 6.4, PINK),
             B(6.6, 0.8, 0.0, 0.6, 11.4, 6.4, PINK), B(0.0, 4.4, 0.0, 12.6, 0.3, 5.8, WHITE), B(0.0, 8.0, 0.0, 12.6, 0.3, 5.8, WHITE),
             B(0.0, 12.2, 0.0, 14.4, 0.6, 7.2, ROOF), B(0.0, 12.8, -0.4, 14.0, 1.2, 5.0, ROOF_DARK), B(0.0, 14.0, -0.6, 14.0, 1.2, 2.8, ROOF)]
    for floor in range(3):
        for bay in range(3):
            c = ((MINT, PRIMROSE, TEAL), (LILAC, CREAM, PINK_PALE), (SKYBLUE, PRIMROSE, PEACH))[floor][bay]
            parts.append(B(-4.2 + bay * 4.2, (0.8, 4.7, 8.3)[floor], -2.56, 4.0, (3.6, 3.3, 3.9)[floor], 0.08, c, ghost=True))
    for x in (-2.1, 2.1):
        parts.append(B(x, 0.8, 0.0, 0.24, 11.4, 5.8, WHITE))
    parts += [B(-4.6, 8.3, -2.0, 1.5, 0.12, 0.9, PINE), B(-4.6, 8.42, -2.3, 1.4, 1.4, 0.12, PINK), B(-5.24, 8.42, -2.0, 0.12, 1.4, 0.7, PINK),
              B(-3.96, 8.42, -2.0, 0.12, 1.4, 0.7, PINK), B(-4.6, 9.82, -2.0, 1.6, 0.3, 0.9, ROOF), B(-4.6, 9.1, -2.0, 1.2, 0.06, 0.6, WHITE),
              B(-4.9, 8.5, -2.18, 0.16, 0.2, 0.1, RED)]
    return parts


def _nursery_room(b: ArenaArea) -> None:
    """Sky blue; the toys' own toys.  In the corner is a doll's house, and in
    its nursery is a doll's house, and people have gone quite odd looking."""
    y = F2
    backs = [h for h in _holes((), BACK_WINS, F2, C2) if h[1] < W1]
    dress(b, W0, W1, F2, C2, SKYBLUE, "dh_cloud", _holes(WEST_DOORS, WEST_WINS, F2, C2), _part_holes(PART_W, F2), backs, dado=WHITE)
    boards(b, W0, W1, F2, "#fbe6c0", "dh_board", 9.0)
    stamp(b, tiny_house(), -34.0, IZ0 + 3.8, y)
    on(b, -56.0, -36.0, -112.0, -94.0, y + 0.04, WHITE, decal="sp_rainbow")
    # a cot: matchsticks round a bar of soap
    stamp(b, [B(0.0, 0.0, 0.0, 6.0, 1.4, 9.0, PINE), R(0.0, 1.4, 0.0, 5.4, 0.8, 8.4, WHITE), B(0.0, 2.2, 1.2, 5.5, 0.3, 5.4, PINK, dec="dh_patch2", wrap=True),
              B(0.0, 1.4, -4.4, 6.0, 4.4, 0.4, PINE), B(0.0, 1.4, 4.4, 6.0, 3.4, 0.4, PINE)]
          + [B(sx * 2.8, 1.4, -3.4 + k * 1.36, 0.3, 3.2, 0.3, (RED, PINE)[k % 2]) for sx in (-1.0, 1.0) for k in range(6)]
          + [B(sx * 2.8, 4.6, 0.0, 0.4, 0.3, 8.4, PINE) for sx in (-1.0, 1.0)], -59.6, -121.4, y)
    stamp(b, fx.shelf_unit(9.0, 2, d=2.4, colour=WHITE, metal=False), W1 - 1.3, -101.0, y, 3)
    flat(b, W1 - 0.05, y + 10.4, -92.0, 9.0, 3.0, WHITE, "dh_frieze", "x-", depth=0.12)
    stamp(b, fx.pendant(2.4, shade=YELLOW), -44.0, -100.0, C2)
    tall = fx.shelf_tops(2)
    props(b, y, (("little_rocker", -47.0, -88.0, 1), ("little_rocker", -56.0, -78.4, 3, 0.0, 1), ("abc_block", -60.0, -92.0, 0, 0.0, 1),
                 ("abc_block_b", -57.0, -90.6, 1), ("abc_block", -58.6, -91.4, 2, 2.6), ("jack", -47.6, -103.0, 0, 0.0, 1),
                 ("button_bear", -26.0, -104.0, 3, tall[0]), ("floppy_bunny", -25.0, -99.0, 3, tall[0]), ("humming_top", -40.0, -92.4, 0, 0.0, 1),
                 ("toy_engine", -52.0, -110.0, 1), ("wooden_car", -42.0, -78.0, 0, 0.0, 1), ("toy_drum", -24.8, -103.0, 0, tall[1]),
                 ("xylophone", -24.8, -98.6, 3, tall[1]), ("beach_ball", -50.6, -126.0), ("skittle", -36.4, -82.0, 0), ("pram", -29.0, -115.0, 2)))


def _sewing(b: ArenaArea) -> None:
    """The top landing is the sewing corner: a tomato to stick pins in, a pair
    of scissors nobody is allowed to run with, reels for seats."""
    y = F2
    backs = [h for h in _holes((), BACK_WINS, F2, C2) if M0 < h[0] and h[1] < M1]
    dress(b, M0, M1, F2, C2, PRIMROSE, "ea_gingham", _part_holes(PART_W, F2), _part_holes(PART_E, F2), backs, dado=WHITE)
    boards(b, M0, M1, F2, "#f0c890", "planks", 9.0, [STAIR_2])
    # the pin cushion
    b.sphere([-14.0, y + 2.2, -96.0], [7.4, 5.0, 7.4], RED)
    for k in range(4):
        a = k * math.pi / 2.0 + 0.4
        b.box([-14.0 + math.cos(a) * 1.0, y + 4.72, -96.0 + math.sin(a) * 1.0], [1.8, 0.2, 0.6], GREEN, r=[0.0, -a, 0.0], collide=False)
    for dx, dz, c in ((-1.6, 1.0, YELLOW), (1.5, 1.3, SKYBLUE), (0.4, -1.8, WHITE)):
        b.cyl([-14.0 + dx, y + 5.4, -96.0 + dz], [0.16, 3.0, 0.16], SILVER, collide=False, material="metal")
        b.sphere([-14.0 + dx, y + 7.0, -96.0 + dz], [0.8, 0.8, 0.8], c, collide=False)
    # the scissors, stood in the corner, points down
    for dx, lean in ((-0.7, 0.16), (0.7, -0.16)):
        b.box([M1 - 1.2, y + 5.0, -98.0 + dx], [0.3, 7.6, 0.9], SILVER, r=[lean, 0.0, 0.0], collide=False, material="metal")
        b.add("torus", [M1 - 1.2, y + 10.4, -98.0 + dx * 2.6], [2.8, 2.4, 3.2], ORANGE, r=[0.0, 0.0, math.pi / 2.0], collide=False)
    bx(b, M1 - 1.7, M1 - 0.7, y, y + 11.0, -100.4, -95.6, "#ffffff", alpha=0.0)
    # the machine, on a cutting table
    stamp(b, fx.table(9.0, 4.4, top=WHITE, legs=GOLD), 15.0, -76.6, y)
    stamp(b, [B(0.0, 0.0, 0.0, 4.4, 0.5, 2.0, "#2a2a3a"), B(1.6, 0.5, 0.0, 0.9, 2.0, 1.2, "#2a2a3a"), B(0.0, 2.5, 0.0, 4.2, 0.9, 1.2, "#2a2a3a"),
              B(-1.6, 1.0, 0.0, 0.5, 1.5, 0.8, "#2a2a3a"), M("disc", 2.3, 1.9, 0.0, 1.7, 1.7, 0.3, GOLD, turn=1),
              B(0.0, 2.8, 0.62, 2.6, 0.3, 0.05, GOLD)], 14.0, -76.6, y + fx.TABLE_TOP)
    stamp(b, fx.pendant(2.4, shade=MINT), -12.0, -86.0, C2)
    props(b, y, (("reel", -18.6, -88.0, 0, 0.0, 1), ("reel_blue", -8.6, -91.0), ("button", -9.0, -83.0, 0, 0.0, 1), ("safety_pin", -19.6, -103.0, 0),
                 ("dress_form", 19.0, -90.6, 3), ("reel_blue", 18.0, -76.4, 0, 3.0, 1), ("thimble", 10.0, -84.4, 0, 0.0, 1), ("hatbox", 19.4, -105.0),
                 ("yarn_basket", -18.8, -78.4), ("button", 9.2, -101.0, 0), ("stamp_snail", 7.4, -118.4, 0)))


def _bedroom(b: ArenaArea) -> None:
    """Peach; a four-poster made of pencils, a wardrobe of paper frocks (mind
    the tabs), a hairbrush you could sleep on."""
    y = F2
    backs = [h for h in _holes((), BACK_WINS, F2, C2) if h[0] > E0]
    dress(b, E0, E1, F2, C2, PEACH, "dh_bow", _part_holes(PART_E, F2), _holes((), EAST_WINS, F2, C2), backs, dado=WHITE)
    boards(b, E0, E1, F2, "#f0a8a0", "paisley", 9.0)
    stamp(b, fx.bed(PINK, 9.0, 11.0, sheet=WHITE, frame=PINE), 43.6, IZ0 + 5.7, y)
    for x in (38.4, 48.8):
        for z in (IZ0 + 0.9, IZ0 + 11.6):
            b.add("hexprism", [x, y + 5.2, z], [1.1, 10.4, 1.1], (YELLOW, RED, GREEN, BLUE)[int(x > 40) * 2 + int(z > -120)])
            b.cone([x, y + 11.2, z], [1.0, 1.6, 1.0], PINE, collide=False)
    bx(b, 37.8, 49.4, y + 9.4, y + 10.0, IZ0 + 0.3, IZ0 + 12.2, PINK_DEEP)
    bx(b, 37.8, 49.4, y + 8.6, y + 9.4, IZ0 + 12.0, IZ0 + 12.2, WHITE, decal="xm_icingzag")
    # the wardrobe, open: frocks with tabs on
    stamp(b, [B(0.0, 0.0, 0.0, 8.0, 10.0, 0.4, WHITE), B(-3.8, 0.0, 1.4, 0.4, 10.0, 2.4, WHITE), B(3.8, 0.0, 1.4, 0.4, 10.0, 2.4, WHITE),
              B(0.0, 10.0, 1.1, 8.4, 0.5, 3.2, PINK_DEEP), B(0.0, 0.0, 1.4, 7.2, 0.4, 2.4, WHITE), B(0.0, 8.8, 1.4, 7.2, 0.24, 0.24, GOLD)]
          + [B(-2.4 + k * 1.6, 2.6, 1.4, 1.3, 5.6, 0.2, (PINK, YELLOW, SKYBLUE, MINT)[k], dec="dh_frock") for k in range(4)], E1 - 0.3, -102.0, y, 3)
    stamp(b, fx.dresser(WHITE, 8.0, 2.8, 3.0), E0 + 1.6, -96.0, y, 1)
    flat(b, E0 + 0.05, y + 8.0, -96.0, 5.0, 6.0, "#dff2ff", "mirror", "x+", depth=0.25)
    on(b, 34.0, 56.0, -112.0, -92.0, y + 0.04, WHITE, decal="lace")
    stamp(b, fx.pendant(2.4, shade=PINK), 44.0, -92.0, C2)
    props(b, y, (("matchbox_drawers", 33.6, -126.8), ("matchbox_drawers", 54.6, -126.8), ("candle", 33.6, -126.8, 0, 3.5), ("carriage_clock", 54.6, -126.8, 0, 3.5),
                 ("hairbrush", 24.0, -97.6, 0, 3.2, 1), ("makeup_case", 24.0, -93.6, 1, 3.2), ("footstool", 27.4, -96.0, 1), ("dolly", 56.0, -88.0, 3, 0.0, 1),
                 ("hatbox", 61.0, -110.0), ("hatbox", 61.0, -110.0, 0, 1.3), ("suitcase", 60.6, -78.0, 1, 0.0, 1), ("armchair", 33.0, -78.4, 0),
                 ("playing_card", 47.0, -78.0, 0, 0.0, 1), ("music_box", 40.0, -104.0, 0, 0.0, 1), ("floppy_bunny", 45.4, -124.4, 0, 2.4)))


def _attic(b: ArenaArea) -> None:
    """Up among the scallops: the dolls' hospital (no toddlers, by order), and
    past the partition the trunks nobody has opened since the last dog."""
    y = F3
    wall_with(b, "z", 14.0, P, IZ0, HZF, F3, F3 + 9.4, "#ffe9c4", [(-112.0, -104.0, F3, F3 + 8.6), (-84.0, -76.0, F3, F3 + 20.0)], (), frame=PINE)
    boards(b, IX0, 13.6, y, "#e8f6f0", "tiles", 6.0, [STAIR_3])
    boards(b, 14.4, IX1, y, "#d8a870", "dh_board", 9.0)
    paper(b, "z", IX0, 1, IZ0, HZF - 0.1, y, 52.6, "#e4f8ee", "dh_ward", size=6.0)
    paper(b, "x", IZ0, 1, IX0 + 0.05, 13.55, y, 56.6, "#e4f8ee", "dh_ward", size=6.0)
    paper(b, "x", IZ0, 1, 14.45, IX1 - 0.05, y, 56.6, "#fbe0b4", "", size=8.0)
    flat(b, -34.0, y + 8.4, IZ0 + 0.09, 24.0, 2.6, WHITE, sign_decal("DOLLS' HOSPITAL", WHITE, RED, 9.0), "z+", depth=0.2)
    flat(b, 13.6, y + 6.4, -96.0, 7.0, 4.6, WHITE, sign_decal("VISITING 2 TO 4. NO TODDLERS", WHITE, "#2a6a5a", 1.6), "x-", depth=0.15)
    # four beds, and what is the matter with whoever is in them
    for k, x in enumerate((-58.0, -48.0, -38.0, -28.0)):
        stamp(b, fx.bed(WHITE, 6.0, 9.0, frame="#c8d8e0"), x, IZ0 + 4.8, y)
        if k == 0:                                              # a leg off
            stamp(b, [B(0.0, 2.7, -1.0, 1.6, 0.9, 3.4, "#c88a4a"), B(0.0, 2.7, -3.4, 1.5, 1.2, 1.3, "#c88a4a"), B(-0.5, 2.8, 1.4, 0.6, 0.6, 1.6, "#c88a4a"),
                      B(0.5, 6.4, 1.6, 0.6, 1.7, 0.6, WHITE)], x, IZ0 + 4.8, y)
            pole(b, x + 0.5, IZ0 + 6.4, y + 8.1, y + 10.6, 0.1, INK, collide=False)
        elif k == 1:                                            # come unstuffed
            stamp(b, [B(0.0, 2.7, -1.2, 1.7, 1.0, 3.0, PINK), B(0.0, 2.7, -3.3, 1.4, 1.1, 1.2, PINK), S(0.2, 3.5, -1.0, 1.4, 0.9, 1.4, WHITE, ghost=True)],
                  x, IZ0 + 4.8, y)
        elif k == 2:                                            # overwound
            stamp(b, [B(0.0, 2.7, -1.4, 1.6, 1.0, 2.4, "#b8c4d4", m="metal"), B(0.0, 2.7, -3.3, 1.2, 1.2, 1.2, "#b8c4d4", m="metal"),
                      B(0.0, 3.7, -1.4, 0.2, 1.1, 0.2, GOLD), B(0.0, 4.8, -1.4, 1.5, 0.7, 0.2, GOLD)], x, IZ0 + 4.8, y)
        bx(b, x - 4.6, x - 3.8, y, y + 2.6, IZ0 + 0.4, IZ0 + 2.0, WHITE)
        flat(b, x, y + 5.6, IZ0 + 0.09, 2.2, 1.8, CREAM, "dh_chart", "z+", depth=0.12)
    # the operating table, under a torch
    stamp(b, [B(0.0, 2.6, 0.0, 5.0, 0.5, 9.0, WHITE), B(0.0, 0.0, 0.0, 1.6, 2.6, 3.0, "#c8d8e0"), B(0.0, 3.1, 0.0, 4.6, 0.1, 8.6, "#9ae0c8")], -30.0, -92.0, y)
    b.cyl([-30.0, y + 13.0, -92.0], [3.4, 6.0, 3.4], RED, collide=False, material="metal")
    b.cyl([-30.0, y + 9.4, -92.0], [5.0, 1.2, 5.0], SILVER, collide=False, material="metal")
    b.cyl([-30.0, y + 8.7, -92.0], [4.2, 0.24, 4.2], GLOW, collide=False, material="neon")
    for sx in (-1.0, 1.0):                                       # (it hangs from a gallows of clothes pegs)
        bx(b, -30.0 + sx * 6.4 - 0.4, -30.0 + sx * 6.4 + 0.4, y, y + 16.4, -92.4, -91.6, PINE)
    bx(b, -36.8, -23.2, y + 16.0, y + 16.8, -92.5, -91.5, PINE)
    # spares: heads, arms, a jar of eyes; the light box
    stamp(b, fx.shelf_unit(12.0, 2, d=2.4, colour=WHITE, metal=False), IX0 + 1.3, -98.0, y, 1)
    for k in range(4):
        b.add("rbox", [IX0 + 1.3, y + 0.3 + 0.8, -102.4 + k * 2.6], [1.5, 1.6, 1.5], (SKIN, "#c88a4a", PINK, SKIN)[k])
        bx(b, IX0 + 0.6, IX0 + 2.0, y + 7.1, y + 8.7, -102.6 + k * 2.6, -101.4 + k * 2.6, (SKIN, "#c88a4a", PINK, YELLOW)[k])
    pole(b, IX0 + 1.4, -95.4, y + 3.7, y + 5.8, 2.0, "#d8f4ff", material="glass", alpha=0.5)
    for k in range(5):
        b.cyl([IX0 + 1.4 + 0.3 * math.cos(k * 2.4), y + 3.9 + k * 0.34, -95.4 + 0.3 * math.sin(k * 2.4)], [0.8, 0.2, 0.8], (INK, BLUE, INK, GREEN, RED)[k],
              collide=False)
    flat(b, 13.6, y + 5.4, -120.0, 7.0, 6.0, "#1a2a3a", "dh_xray", "x-", depth=0.25)
    for x in (-10.0, -6.0, 6.0):
        stamp(b, fx.bench(3.4, wood=WHITE, iron="#c8d8e0"), x, IZ0 + 1.3, y)
    # the box room
    stamp(b, fx.bookcase(7.0, 7.6, 1.8, WOOD, seed=3), 20.0, IZ0 + 1.0, y)
    for x, z, w, h, d, c in ((58.6, -124.0, 8.0, 5.0, 5.4, "#3a5a8a"), (58.0, -124.2, 7.0, 3.6, 4.6, "#a8482a"), (30.0, -125.6, 6.0, 4.0, 4.4, "#4a7a4a")):
        base = y + (5.0 if c == "#a8482a" else 0.0)
        stamp(b, [B(0.0, 0.0, 0.0, w, h * 0.66, d, c), B(0.0, h * 0.66, 0.0, w + 0.2, h * 0.34, d + 0.2, c), B(-w * 0.3, 0.0, d / 2.0 + 0.05, 0.5, h, 0.24, GOLD),
                  B(w * 0.3, 0.0, d / 2.0 + 0.05, 0.5, h, 0.24, GOLD), B(0.0, h * 0.5, d / 2.0 + 0.1, 0.8, 0.9, 0.2, GOLD)], x, z, base)
    stamp(b, [C(0.0, 0.0, 0.0, 9.0, 1.0, 9.0, WOOD_DARK), C(0.0, 1.0, 0.0, 0.7, 7.4, 0.7, GOLD, m="metal"), M("bell", 0.0, 7.0, 0.0, 6.4, 5.0, 6.4, PINK_DEEP)],
          42.0, -119.0, y)
    flat(b, 42.0, y + 5.0, IZ0 + 0.09, 12.0, 5.0, "#c8905a", sign_decal("KEEP: STRING TOO SHORT TO USE", "#c8905a", INK, 2.4), "z+", depth=0.2)
    props(b, y, (("first_aid", -26.0, -93.4, 1, 3.2), ("button_bear", -10.0, -127.0, 0, 1.9), ("clock_mouse", -54.0, -78.0, 1, 0.0, 1), ("dolly", 6.0, -127.0, 0, 1.9),
                 ("safety_pin", -42.0, -96.0, 0), ("tin_soldier", -46.0, -80.0, 0, 0.0, 1), ("reel", -20.0, -101.0, 0, 0.0, 1), ("wet_floor", -8.6, -96.0, 1),
                 ("toy_robot", -14.0, -77.0, 0, 0.0, 1), ("jigsaw", 9.0, -92.0, 0)))
    props(b, y, (("suitcase", 34.8, -126.0), ("school_trunk", 46.0, -100.0, 0), ("gramophone", 24.0, -114.0, 1), ("tin_soldier", 24.6, -90.0, 0), ("board_games", 30.0, -125.6, 0, 4.0), ("hatbox", 20.0, -100.0, 0, 0.0, 1), ("little_rocker", 34.0, -82.0, 1, 0.0, 1),
                 ("birdcage", 60.8, -96.0), ("humming_top", 44.0, -80.0, 0, 0.0, 1), ("domino", 55.0, -112.0),
                 ("umbrella_stand", 17.2, -124.0), ("playing_card", 60.6, -86.0, 3)))


# ================================================================ the Little One
PJ = ("#ffd75a", "#fffaf0")                   # pyjama stripes
KNEES = (13.4, 15.1, 16.8, 18.5, 20.2, 21.9, 23.4, 24.6, 25.0, 24.8, 24.4, 24.0, 23.6, 23.4, 23.4, 23.4)
LAP = 23.4


def _leg(k: int) -> Tuple[float, float, float]:
    """Stripe ``k`` of a leg: how far out its middle is, half its width, where
    it starts along z."""
    t = (k + 0.5) / len(KNEES)
    return 41.0 - 20.0 * t * t * (3.0 - 2.0 * t), 9.0 + 2.6 * t, -12.0 + 3.0 * k


def _little_one(b: ArenaArea) -> None:
    """Whoever this belongs to, sat in the front garden with a leg either side
    of it: as much of them as keeps still.  Their legs are hills with a road
    under each knee; there is a picture book open on their lap.  (Everything
    from the waist up, and the toes, are the rig ``dh_little``.)"""
    for sx in (-1.0, 1.0):
        cx, hw, z0 = _leg(0)
        x = sx * cx
        # the foot, sole to the house: a heel, a ball, five toes on top
        b.add("rbox", [x, 14.0, -17.4], [17.2, 26.4, 11.6], SKIN)
        for y0, y1, w in ((2.4, 10.0, 11.6), (15.4, 25.6, 14.4)):
            b.add("rbox", [x, (y0 + y1) / 2.0, -23.3], [w, y1 - y0, 1.0], "#ffc4b4")
        bx(b, x - 8.4, x + 8.4, 27.0, 31.0, -23.4, -18.0, "#ffffff", alpha=0.0)
        bx(b, x - hw - 0.7, x + hw + 0.7, 1.0, KNEES[0] + 0.7, -12.0, -10.4, "#ffffff")
        for k, top in enumerate(KNEES):
            cx, hw, z0 = _leg(k)
            under = 12.2 if 5 <= k <= 8 else 1.0
            bx(b, sx * cx - hw, sx * cx + hw, under, top, z0 + (1.6 if k == 0 else 0.0), z0 + 3.0, PJ[k % 2])
        # a patch on one knee, a plaster on the other
        cx, hw, z0 = _leg(8)
        on(b, sx * cx - 4.0, sx * cx + 4.0, z0 - 0.4, z0 + 3.0, KNEES[8], RED if sx < 0 else "#f0c8a0",
           decal="dh_patch4" if sx < 0 else "dh_plaster")
        # blocks somebody stood in a row, up to the ankle
        for i in range(8):
            a, e = sx * (12.0 + i * 2.35), sx * (12.0 + (i + 1) * 2.35)
            top = 1.0 + 1.55 * (i + 1)
            bx(b, min(a, e), max(a, e), 1.0, top, -11.0, -3.4, TOYS[(i + (0 if sx < 0 else 3)) % 6], studs=True)
            if i % 2 == 1 and top > 4.0:
                flat(b, (a + e) / 2.0, top - 1.8, -3.4, 2.1, 2.1, TOYS[(i + (0 if sx < 0 else 3)) % 6], "dh_" + "play"[i // 2], "z+", depth=0.06,
                     collide=False)
    # hips, and the lap they make
    for k in range(4):
        bx(b, -33.0, 33.0, 1.0, LAP, 36.0 + 3.0 * k, 39.0 + 3.0 * k, PJ[k % 2])
    for k in range(9):
        w = 33.0 - (0.0 if k < 6 else 0.9 * (k - 5))
        bx(b, -w, w, 1.0, 22.0 - (0.0 if k < 6 else 1.1 * (k - 5)), 48.0 + 3.0 * k, 51.0 + 3.0 * k, PJ[k % 2])
    for k in range(5):
        bx(b, -27.0, 27.0, 22.0 + 3.2 * k, 25.2 + 3.2 * k, 48.0, 73.6, PJ[(k + 1) % 2])
    for y in (27.4, 34.0):                                       # buttons that button nothing
        b.add("disc", [0.0, y, 47.7], [4.2, 4.2, 1.0], RED, r=[0.0, math.pi, 0.0], collide=False, decal="dh_button")
    # the back: a flap, and a label that has come untucked
    bx(b, -16.0, 16.0, 6.0, 20.6, 75.0, 75.5, PJ[1])
    for x in (-13.0, 13.0):
        b.sphere([x, 18.6, 75.8], [2.4, 2.4, 1.2], RED)
    flat(b, 9.0, 29.0, 73.6, 11.0, 10.0, WHITE, "dh_label", "z+", depth=0.3)
    # the book on their lap, open at the best bit
    bx(b, -28.0, 28.0, LAP, LAP + 0.5, 26.6, 47.4, "#3a6ac0")
    for sx, decs in ((-1.0, ("dh_page1", "dh_page2")), (1.0, ("dh_page3", "dh_page4"))):
        bx(b, min(sx * 0.4, sx * 27.0), max(sx * 0.4, sx * 27.0), LAP + 0.5, LAP + 1.5, 27.2, 46.8, "#fffdf6")
        for i, dec in enumerate(decs):
            # (it is held for them to read: the right way up from where they sit)
            a, e = (sx * 13.7 - 13.0, sx * 13.7), (sx * 13.7, sx * 13.7 + 13.0)
            x0, x1 = (a if i == 0 else e)
            part = b.box([(x0 + x1) / 2.0, LAP + 1.53, 37.0], [12.6, 0.05, 18.6], "#fffdf6", r=[0.0, math.pi, 0.0], collide=False, decal=dec)
            part["dw"] = 1


# ================================================================ the front garden
def lolly(b, x: float, z: float, y: float, h: float, d: float, c: str) -> None:
    """A lollipop: what grows in a garden like this."""
    pole(b, x, z, y, y + h, 0.7, WHITE)
    b.add("disc", [x, y + h + d * 0.42, z], [d, d, 1.4], c, decal="xm_swirl")


def _garden(b: ArenaArea) -> None:
    """Between the leaves: button flowers, a hand mirror for a pond, a
    bandstand out of a jam-jar lid, five pencils and a cake case."""
    for x0, x1 in ((-55.0, -36.0), (-31.0, -10.0), (10.0, 31.0), (36.0, 55.0)):
        bx(b, x0, x1, 1.0, 2.3, -67.6, -62.6, PINE)
        bx(b, x0 + 0.4, x1 - 0.4, 2.3, 2.42, -67.2, -63.0, "#8a5a3c", decal="ea_earth", wrap=True)
        n = int((x1 - x0) / 2.6)
        for k in range(n):
            x, z = x0 + 1.4 + k * (x1 - x0 - 2.8) / (n - 1), -66.2 + (k % 3) * 1.1
            pole(b, x, z, 2.4, 4.0 + (k % 2) * 0.9, 0.22, GREEN, collide=False)
            b.sphere([x, 4.2 + (k % 2) * 0.9, z], [2.0, 0.7, 2.0], (RED, YELLOW, WHITE, PURPLE, PINK_DEEP, BLUE)[(k * 5 + int(x0)) % 6], collide=False)
    for x, z, h, d, c in ((-33.5, -64.0, 9.0, 6.4, RED), (33.5, -64.0, 9.0, 6.4, BLUE), (-53.0, -47.0, 12.0, 8.0, GREEN), (53.0, -47.0, 12.0, 8.0, ORANGE),
                          (-12.0, -46.0, 7.4, 5.4, PURPLE), (12.0, -46.0, 7.4, 5.4, YELLOW)):
        lolly(b, x, z, 1.0, h, d, c)
    # the mirror pond
    b.cyl([-30.0, 1.35, -36.4], [29.0, 0.7, 19.0], GOLD, material="metal")
    b.cyl([-30.0, 1.72, -36.4], [26.0, 0.1, 16.4], "#bfe8fa", material="metal", collide=False)
    bx(b, -56.0, -43.4, 1.0, 1.8, -38.2, -34.6, GOLD, material="metal")
    b.sphere([-56.0, 1.6, -36.4], [4.0, 1.6, 4.0], GOLD, material="metal")
    # the bandstand
    b.cyl([32.0, 1.8, -36.4], [23.0, 1.6, 23.0], GOLD, material="metal")
    b.cyl([32.0, 2.66, -36.4], [19.4, 0.12, 19.4], "#fff6e0", collide=False, decal="ea_gingham")
    for k in range(6):
        a = k * math.tau / 6.0 + math.tau / 12.0
        x, z = 32.0 + math.cos(a) * 9.4, -36.4 + math.sin(a) * 9.4
        b.add("hexprism", [x, 2.6 + 5.4, z], [1.2, 10.8, 1.2], TOYS[k])
    b.cyl([32.0, 13.9, -36.4], [23.0, 1.2, 23.0], WHITE, decal="xm_candystripe")
    b.cone([32.0, 17.1, -36.4], [24.4, 5.2, 24.4], PINK_DEEP, collide=False, decal="sp_pleats")
    b.sphere([32.0, 20.4, -36.4], [2.6, 2.6, 2.6], RED, collide=False)
    # under the Little One's nose: a drum with the best top on it, a dropped biscuit
    b.cyl([0.0, 2.8, 12.0], [13.0, 3.6, 13.0], RED)
    b.cyl([0.0, 4.7, 12.0], [13.6, 0.4, 13.6], YELLOW)
    b.cyl([0.0, 4.94, 12.0], [12.6, 0.1, 12.6], CREAM, collide=False)
    bx(b, -7.4, 3.6, 1.0, 2.0, 24.0, 33.4, "#e8c07a", decal="dh_biscuit", wrap=True)
    bx(b, -7.0, 3.2, 2.0, 2.5, 24.4, 33.0, "#fff3d0")
    bx(b, -7.4, 0.8, 2.5, 3.5, 24.0, 33.4, "#e8c07a", decal="dh_biscuit", wrap=True)
    for x, z, s in ((5.4, 30.0, 1.4), (7.0, 26.6, 0.9), (4.8, 23.0, 0.7)):
        bx(b, x - s, x + s, 1.0, 1.0 + s, z - s * 0.8, z + s * 0.8, "#dcae62")
    props(b, 1.0, (("pull_duck", -14.6, -28.6, 1), ("toy_drum", 26.0, -41.0, 0, 1.6), ("tin_soldier", 44.4, -27.6, 3, 0.0, 1),
                   ("button", -46.4, -28.0, 0, 0.0, 1), ("wooden_car", -22.0, -55.0, 1, 0.05), ("wooden_car", 40.0, -55.4, 3, 0.05), ("skittle", 16.0, -31.0, 0, 0.0, 1),
                   ("abc_block", 9.0, 18.4, 0), ("marble", -10.0, 20.0, 0, 0.0), ("wood_fruit", 11.0, -61.0, 0, 0.0, 1), ("dolly", -9.4, -63.6, 1, 0.0, 1),
                   ("crayon_yellow", 5.6, 33.6, 0), ("jack", -9.6, 5.0, 1), ("humming_top", 7.0, -16.6, 0, 0.0, 1), ("wood_pear", -6.6, -12.0, 0, 0.0, 1), ("lollipop", 14.6, -47.6, 0)))
    props(b, LAP + 1.5, (("rubber", -20.0, 30.6, 0, 0.0, 1), ("crayon", 20.4, 43.0, 0), ("sharpener", 9.0, 43.6, 1), ("abc_block", 12.0, 33.0, 0, 0.0, 1), ("thimble", -9.0, 38.0, 0, 0.0, 1)))


# ================================================================ the jigsaw, the ruck in the rug
def _jigsaw(b: ArenaArea, rng: random.Random) -> None:
    """West of the Little One: a picture of a nicer day, most of it done, in
    pieces as big as a room.  There is one missing (it is under the bed)."""
    tops = ((1.8, 2.4, 3.6, 5.2, 6.8, 5.2, 3.4), (2.6, 4.0, 5.2, 6.8, 8.4, 6.8, 4.8), (1.8, 2.6, 0.0, 5.0, 6.8, 5.0, 3.2))
    sky, hill, tree = "#8ad0f4", "#7ad068", "#3f9a4a"
    tint = ((sky, sky, sky, sky, hill, hill, tree), (sky, "#ffffff", sky, hill, hill, tree, tree), (sky, sky, sky, "#ffffff", hill, hill, hill))
    for i in range(3):
        for j in range(7):
            x, z = -69.0 + i * 9.0, 41.0 - 38.0 + j * 9.0
            if i == 2 and j < 4:                                 # (the leg is there)
                continue
            top = tops[i][j]
            if i == 1 and j == 3:                                # the gap
                continue
            c = tint[i][j]
            part = bx(b, x - 4.4, x + 4.4, 1.0, top, z - 4.4, z + 4.4, c, decal="dh_cloud" if c == sky and (i + j) % 2 else "")
            part["dw"] = 1
            if j < 6 and not (i == 1 and j == 2):
                b.cyl([x, (1.0 + top - 0.06) / 2.0, z + 5.0], [3.6, top - 1.06, 3.6], c)
    x, z = -60.0, 30.0
    on(b, x - 4.4, x + 4.4, z - 4.4, z + 4.4, 1.0, "#c8b8a0", decal="ea24_burlap")
    pole(b, x, z, 1.0, 5.0, 0.4, PINE)
    flat(b, x, 6.4, z + 0.2, 4.4, 4.4, WHITE, "dh_lost", "z+", depth=0.3)
    # its box, with the picture on
    bx(b, -50.0, -36.0, 1.0, 5.6, 76.4, 82.6, "#3a7ac0")
    bx(b, -50.4, -35.6, 5.6, 7.2, 76.0, 83.0, "#3a7ac0")
    on(b, -50.0, -36.0, 76.4, 82.6, 7.2, "#ffffff", decal="dh_jigsaw")
    flat(b, -43.0, 3.6, 83.0 - 0.4, 12.0, 2.6, "#3a7ac0", sign_decal("NICE DAY, 1000 PIECES", "#3a7ac0", WHITE, 4.6), "z+", depth=0.1)
    props(b, 1.0, (("jigsaw", -46.0, 44.0, 1, 0.0, 1), ("jigsaw", -40.0, 64.0, 0), ("sharpener", -38.0, 50.0, 2, 0.0, 1), ("jigsaw", -54.0, 72.6, 2), ("die", -44.0, 54.6, 0, 0.0, 1),
                   ("floppy_bunny", -39.6, 71.0, 1), ("teapot", -72.0, 74.0, 0)))


def _ruck(b: ArenaArea) -> None:
    """East of them: the rug has been pushed up into one great fold, with a
    way through underneath and a slope to the top."""
    back = "#d8b888"
    z0, z1 = 2.0, 66.0
    for x0, x1 in ((54.0, 57.0), (69.0, 72.0)):
        bx(b, x0, x1, 1.0, 10.2, z0, z1, back, decal="ea24_burlap", wrap=True)
    bx(b, 54.0, 72.0, 10.2, 10.5, z0, z1, back)
    bx(b, 54.0, 72.0, 10.5, 12.0, z0, z1, RUG, studs=True, material="grass")
    bx(b, 56.0, 70.0, 12.0, 13.2, z0 + 3.0, z1 - 3.0, "#56b854", studs=True, material="grass")
    for z in (z0, z1):                                           # its bound edge, red and white
        for k in range(6):
            bx(b, 54.0 + k * 3.0, 57.0 + k * 3.0, 10.0, 12.2, z - 0.4 if z == z0 else z, z if z == z0 else z + 0.4, RED if k % 2 else WHITE)
    for k in range(6):
        top = 12.0 - 1.75 * (k + 1)
        bx(b, 54.0 - 2.7 * (k + 1), 54.0 - 2.7 * k, 1.0, top, 34.0 + k * 0.8, z1 - k * 0.8, RUG if k % 2 else "#56b854", studs=True, material="grass")
    for z in (12.0, 28.0, 44.0, 58.0):                           # fairy lights got caught up in it
        for sx, x in ((1.0, 57.0), (-1.0, 69.0)):
            ghost(b, min(x, x + sx * 0.3), max(x, x + sx * 0.3), 8.0, 9.0, z - 0.5, z + 0.5, TOYS[int(z / 8) % 6], material="neon")
    for z in (10.0, 26.0, 42.0, 56.0):
        ghost(b, 61.4, 64.6, 9.9, 10.2, z, z + 4.0, GLOW, material="neon")
    props(b, 1.0, (("sock_ball", 59.4, 14.0, 0, 0.0, 1), ("dust_bunny", 66.4, 24.0, 3), ("marble", 59.6, 36.0, 0, 0.0, 1), ("button", 66.0, 46.0, 0), ("domino", 59.0, 54.0, 1),
                   ("crayon_blue", 66.6, 60.0, 0), ("beach_ball", 46.4, 74.0), ("gift_box", 60.6, 74.4, 0, 0.0, 1), ("wood_pear", 43.0, 28.0, 0)))


# ================================================================ the Block Palace
def _palace(b: ArenaArea, rng: random.Random) -> None:
    """The best thing anybody ever built with blocks: three decks of it, open
    underneath, with a ruler across to the nursery at the top."""
    y = PALACE
    n = 0
    for i in range(6):                                           # the ABC mats it stands on
        for j in range(5):
            x0, z0 = -167.0 + i * 16.2, -131.0 + j * 16.2
            part = bx(b, x0, x0 + 16.0, -0.1, y, z0, z0 + 16.0, (MINT, PINK, PRIMROSE, "#8ccdf2", LILAC, PEACH)[(i + j * 2) % 6],
                      decal="dh_" + "abcdefghiklmnoprstuwy"[n % 21])
            part["dw"] = 1
            n += 1
    for area, top, c in ((rect(-142.0, -96.0, -126.0, -88.0), A1, "#58c060"), (rect(-140.0, -96.0, -126.0, -108.0), A2, YELLOW),
                         (rect(-130.0, -96.0, -108.0, -92.0), A2, YELLOW), (rect(-118.0, -96.0, -126.0, -94.0), A3, "#4a8ee8")):
        slab(b, area, top, 1.2, c, studs=True)
    # ---- what holds each deck up: blocks and drums, in no order at all
    def pillar(x: float, z: float, y0: float, y1: float, seed: int, s: float = 5.0) -> None:
        h, k, yy = (y1 - y0) / 2.0, 0, y0
        for k in range(2):
            c = TOYS[(seed * 5 + k * 2) % 6]
            if (seed + k) % 3 == 0:
                b.cyl([x, yy + h / 2.0, z], [s, h, s], c)
            else:
                bx(b, x - s / 2.0, x + s / 2.0, yy, yy + h, z - s / 2.0, z + s / 2.0, c)
                if (seed + k) % 2:
                    flat(b, x, yy + h / 2.0, z + s / 2.0, s - 0.6, s - 0.8, c, "dh_" + "blockstuds"[(seed + k * 3) % 10], "z+", depth=0.06, collide=False)
            yy += h
    k = 0
    for x in (-139.4, -125.2, -112.0, -98.6):
        for z in (-123.4, -107.0, -90.6):
            pillar(x, z, y, A1 - 1.2, k)
            k += 1
    for x, z in ((-137.4, -123.4), (-122.0, -123.4), (-110.0, -123.4), (-98.6, -123.4), (-127.4, -94.6), (-113.0, -94.6), (-98.6, -94.6),
                 (-98.6, -109.0), (-124.0, -110.6)):
        pillar(x, z, A1, A2 - 1.2, k + 1, 4.6)
        k += 1
    for x, z in ((-115.6, -96.4), (-98.4, -96.4), (-98.4, -123.6), (-107.0, -110.0)):
        pillar(x, z, A2, A3 - 1.2, k, 4.4)
        k += 1
    bx(b, -115.0, -101.0, A2, A3 - 1.2, -126.0, -124.4, RED)
    bx(b, -137.0, -100.0, y, A1 - 1.2, -126.0, -124.6, "#3a7ae0")
    # ---- the ways up
    for i in range(7):                                           # the mats to the first deck
        a, e = -160.0 + 18.0 * i / 7, -160.0 + 18.0 * (i + 1) / 7
        bx(b, a, e, y, y + (A1 - y) * (i + 1) / 7, -100.0, -92.0, TOYS[i % 6], studs=True)
    for i in range(6):                                           # first deck to second, along its west edge
        z1 = -92.0 - 16.0 * i / 6
        bx(b, -140.0, -132.0, A1, A1 + 10.0 * (i + 1) / 6, z1 - 16.0 / 6, z1, TOYS[(i * 5 + 1) % 6], studs=True)
    for i in range(6):                                           # second to third, along the back
        x0 = -134.0 + 16.0 * i / 6
        bx(b, x0, x0 + 16.0 / 6, A2, A2 + 10.0 * (i + 1) / 6, -126.0, -118.0, TOYS[(i + 2) % 6], studs=True)
    # ---- arches over the edges, battlements, two roofs
    for x0, x1, z, y1 in ((-136.6, -128.0, -88.0, A1 - 1.2), (-122.4, -114.8, -88.0, A1 - 1.2), (-109.2, -101.4, -88.0, A1 - 1.2)):
        bx(b, x0, x1, y1 - 1.6, y1, z - 1.6, z - 0.4, WHITE)
    for area, top, c in ((rect(-142.0, -96.0, -126.0, -88.0), A1, WHITE), (rect(-118.0, -96.0, -126.0, -94.0), A3, WHITE)):
        x0, x1, z0, z1 = area
        for i in range(int((x1 - x0) / 6.0)):
            u = x0 + 1.5 + i * 6.0
            if not (top == A3 and u > -96.0):
                bx(b, u, u + 3.0, top, top + 2.4, z1 - 1.4, z1 - 0.1, TOYS[i % 6])
    for x, z in ((-116.4, -124.4), (-97.8, -124.4)):
        b.cyl([x, A3 + 4.0, z], [3.2, 8.0, 3.2], RED if x < -110 else GREEN)
        b.cone([x, A3 + 10.4, z], [5.4, 4.8, 5.4], BLUE if x < -110 else YELLOW, collide=False)
    b.add("arch", [-107.0, A3 + 5.0, -125.0], [16.0, 9.0, 1.8], ORANGE, collide=False)
    # ---- the ruler, across to the house
    for i in range(3):
        a = -96.4 + i * 10.2
        part = bx(b, a, a + 10.2, A3 - 0.5, A3 + 0.1, -103.6, -96.4, "#f6d488", decal="dh_ruler%d" % (i + 1))
        part["dw"] = 1
    for x in (-95.4, -67.4):
        bx(b, x - 0.8, x + 0.8, A3 - 1.0, A3 - 0.5, -104.0, -96.0, SILVER, material="metal")
    for z in (-103.8, -96.2):                                    # cotton to hold on to
        for x in (-94.0, -81.4, -69.0):
            pole(b, x, z, A3 - 1.0, A3 + 3.2, 0.36, RED)
        bx(b, -94.0, -69.0, A3 + 2.7, A3 + 3.0, z - 0.1, z + 0.1, WHITE)
    # ---- the street of little houses, and a tower that did not work out
    for i, (x, z, w, d, h, c, r) in enumerate(((-86.0, -76.0, 9.0, 8.0, 8.0, SKYBLUE, RED), (-86.0, -121.0, 9.0, 9.0, 9.0, PINK, BLUE), (-152.0, -118.0, 10.0, 9.0, 8.0, PRIMROSE, GREEN))):
        bx(b, x - w / 2.0, x + w / 2.0, y, y + h, z - d / 2.0, z + d / 2.0, c)
        for sz, q in ((1.0, 0.0), (-1.0, math.pi)):
            b.wedge([x, y + h + 2.0, z + sz * d / 4.0], [w + 0.6, 4.0, d / 2.0 + 0.3], r, r=[0.0, q, 0.0], collide=False)
        flat(b, x, y + 2.6, z + d / 2.0, 2.6, 5.0, WOOD_DARK, "", "z+", depth=0.1, collide=False)
        for dx in (-2.9, 2.9):
            flat(b, x + dx, y + 5.0, z + d / 2.0, 2.2, 2.2, WHITE, "dh_win", "z+", depth=0.1, collide=False)
    x, k = -164.0, 0
    for i, (w, h) in enumerate(((7.4, 2.0), (7.4, 3.6), (8.0, 5.4), (7.0, 7.2), (8.4, 5.0), (7.0, 3.2), (6.0, 1.8))):
        z0 = -72.0 + (i % 2) * 1.2
        bx(b, x, x + w, 0.5, 0.5 + h, z0, z0 + 8.0, TOYS[(i * 5) % 6])
        flat(b, x + w / 2.0, 0.5 + h / 2.0, z0 + 8.0, min(w, h) * 0.8, min(w, h) * 0.8, TOYS[(i * 5) % 6], "dh_" + "tumbled"[i], "z+", depth=0.06, collide=False)
        x += w + (0.0 if i != 3 else 0.6)
    # somebody's jack, in the corner, shut (so far)
    bx(b, -161.0, -155.0, y, y + 6.0, -113.0, -107.0, PURPLE)
    for side_, x, z in (("z+", -158.0, -107.0), ("x+", -155.0, -110.0)):
        flat(b, x, y + 3.0, z, 5.0, 5.0, YELLOW, "dh_star", side_, depth=0.08, collide=False)
    props(b, y, (("abc_block", -147.0, -84.0, 0, 0.0, 1), ("abc_block_b", -145.0, -108.0, 1), ("wooden_car", -90.0, -90.0, 0, 0.0, 1), ("die", -118.6, -80.0, 0, 0.0, 1),
                 ("domino", -132.0, -80.0, 0), ("toy_robot", -118.6, -115.0, 0), ("humming_top", -104.6, -100.0, 0, 0.0, 1), ("traffic_cone", -91.0, -66.6), ("traffic_cone", -78.0, -84.6),
                 ("tin_soldier", -132.0, -99.4, 0), ("skittle", -105.0, -115.4, 0), ("peg_doll", -78.0, -112.0, 1), ("toy_engine", -106.0, -72.0, 1), ("paint_can", -162.0, -124.0),
                 ("board_games", -160.0, -84.0, 1)))
    props(b, A1, (("abc_block", -106.0, -117.0, 0), ("button_bear", -118.6, -101.0, 0, 0.0), ("toy_drum", -105.4, -99.0, 0),
                  ("domino", -131.0 + 1.6, -103.6, 1), ("xylophone", -118.0, -120.0, 0)))
    props(b, A2, (("toy_rocket", -127.0, -99.0), ("abc_block_b", -112.0, -103.6, 0), ("little_rocker", -121.0, -103.0, 1), ("jack", -103.6, -104.0, 0)))
    props(b, A3, (("prop_crown", -107.0, -121.6), ("beach_ball", -114.0, -103.0), ("telescope", -113.6, -98.0, 0)))


# ================================================================ the bed
def _bed(b: ArenaArea, rng: random.Random) -> None:
    """Under it, a cave as bright as an aquarium: stars stuck to the slats, a
    torch left on, slippers, everything anybody ever lost.  On it, hills of
    patchwork; down its side the quilt has slid into terraces."""
    x0, x1, z0, z1 = BED
    far = WX0
    # frame, slats, mattress
    bx(b, far, x1, BED_LOW, 21.0, z0, z1, PINE)
    bx(b, far, x1 + 0.6, 21.0, BED_TOP - 1.0, z0 + 0.6, z1 - 0.6, WHITE)
    for z in (z0, z1 - 6.0):
        bx(b, x1 - 6.0, x1, 0.0, BED_LOW, z, z + 6.0, PINE_DARK)
    for k in range(9):
        z = z0 + 8.0 + k * 11.0
        bx(b, x0 + 0.5, x1 - 0.5, BED_LOW - 0.5, BED_LOW, z, z + 3.0, PINE_DARK)
    for k in range(34):                                          # glow stars, on the underside
        sx, sz = rng.uniform(x0 + 4.0, x1 - 4.0), rng.uniform(z0 + 4.0, z1 - 4.0)
        b.add("star", [sx, BED_LOW - 0.62, sz], [2.0 + (k % 3) * 0.7, 2.0 + (k % 3) * 0.7, 0.3], ("#d8ff9a", "#fff6a0", "#a8f0ff")[k % 3],
              r=[math.pi / 2.0, 0.0, rng.uniform(0.0, 6.0)], material="neon", collide=False)
    # behind: boxes under the bed, right to the wall
    for i, (a, e, h, c, text) in enumerate(((z0, -20.0, 13.0, CARD, "WINTER JUMPERS"), (-20.0, 2.0, 15.0, "#7ab0d8", "BABY THINGS"), (2.0, 24.0, 12.0, CARD_DARK, "XMAS (THE GOOD ONES)"),
                                            (24.0, 44.0, 14.6, "#e0a0b0", "SHOES, ODD"), (44.0, z1, 13.4, CARD, "DO NOT OPEN TIL TIDY"))):
        bx(b, -184.0, x0, 0.0, h, a + 0.1, e - 0.1, c)
        bx(b, -184.0, x0 + 0.5, h, BED_LOW, a, e, c)
        flat(b, x0, h * 0.55, (a + e) / 2.0, 12.0, 4.0, CREAM, sign_decal(text, CREAM, INK, 3.0), "x+", depth=0.12)
    # the torch, lit
    b.cyl([-150.0, 3.0, 40.0], [6.0, 16.0, 6.0], RED, r=[0.0, 0.0, math.pi / 2.0], collide=False)
    b.cyl([-140.4, 3.8, 40.0], [8.0, 4.0, 8.0], SILVER, r=[0.0, 0.0, math.pi / 2.0], collide=False, material="metal")
    b.cyl([-138.2, 3.8, 40.0], [7.0, 0.5, 7.0], "#fffbe0", r=[0.0, 0.0, math.pi / 2.0], collide=False, material="neon")
    bx(b, -158.0, -138.4, 0.0, 6.0, 37.4, 42.6, "#ffffff", alpha=0.0)
    b.cone([-125.0, 3.6, 40.0], [20.0, 26.0, 20.0], "#fff6c0", r=[0.0, 0.0, math.pi / 2.0], collide=False, alpha=0.13, material="neon")
    # slippers: one to walk into, and one with something in it
    for x, z, c in ((-150.0, -8.0, "#c88ae0"), (-132.0, -14.0, "#c88ae0")):
        bx(b, x - 7.0, x + 7.0, 0.0, 1.0, z - 14.0, z + 14.0, "#8a5aa0")
        for a, e, c0, c1 in ((x - 7.0, x - 5.6, z - 14.0, z + 1.4), (x + 5.6, x + 7.0, z - 14.0, z + 1.4), (x - 5.6, x + 5.6, z - 14.0, z - 12.6)):
            bx(b, a, e, 1.0, 9.6, c0, c1, c, decal="xm_gingham", wrap=True)
        bx(b, x - 7.0, x + 7.0, 9.6, 11.0, z - 14.0, z + 1.4, c, decal="xm_gingham", wrap=True)
        bx(b, x - 5.0, x + 5.0, 11.0, 12.2, z - 12.0, z - 2.0, c)
        bx(b, x - 7.0, x + 7.0, 9.2, 11.4, z + 1.4, z + 3.0, WHITE)
        b.sphere([x, 12.6, z - 3.0], [5.0, 4.4, 5.0], WHITE, collide=False)
        for sx in (-1.0, 1.0):
            bx(b, min(x + sx * 5.6, x + sx * 7.0), max(x + sx * 5.6, x + sx * 7.0), 1.0, 2.6, z + 3.0, z + 14.0, c)
    # the missing piece, of course
    part = bx(b, -124.0, -115.2, 0.0, 0.8, 22.0, 30.8, "#8ad0f4", decal="dh_cloud")
    part["dw"] = 1
    b.cyl([-119.6, 0.39, 31.4], [3.6, 0.78, 3.6], "#8ad0f4")
    # a paper aeroplane, a penny, half a biscuit
    pole(b, -160.0, 20.0, 0.0, 0.8, 7.0, "#d8884a", material="metal")
    bx(b, -164.0, -156.0, 0.0, 1.4, 52.0, 58.0, "#e8c07a", decal="dh_biscuit", wrap=True)
    # ---- on top: the quilt, in squares, over whoever is asleep under it
    n, m = 8, 14
    for i in range(n):
        for j in range(m):
            a, e = x0 + (x1 + 0.6 - x0) * i / n, x0 + (x1 + 0.6 - x0) * (i + 1) / n
            za, ze = -14.0 + (z1 - 0.6 + 14.0) * j / m, -14.0 + (z1 - 0.6 + 14.0) * (j + 1) / m
            u, v = (i + 0.5) / n - 0.42, (j + 0.5) / m - 0.55
            hump = 4.8 * math.exp(-(u * u * 14.0 + v * v * 16.0))
            top = BED_TOP + round(hump / 0.8) * 0.8 + (0.0 if (i + j) % 2 else 0.12)
            c = (PINK, "#8ccdf2", PRIMROSE, "#7ad8b0", LILAC, "#ffb48a", "#fff6ea")[(i * 3 + j * 5) % 7]
            bx(b, a, e, BED_TOP - 1.0, top, za, ze, c)
            on(b, a, e, za, ze, top, c, decal="dh_patch%d" % (1 + (i + j * 3) % 4))
    bx(b, x0, x1 + 0.6, BED_TOP - 1.0, BED_TOP, z0 + 0.6, -14.0, WHITE)                 # the sheet, turned down
    for x, c in ((-155.0, WHITE), (-128.0, "#ffe3ec")):
        b.add("rbox", [x, BED_TOP + 3.0, -31.0], [24.0, 6.0, 15.0], c)
        bx(b, x - 9.0, x + 9.0, BED_TOP + 0.02, BED_TOP + 1.6, -23.4, -21.4, c)
    # headboard, footboard, the bolster along the wall
    head = -188.0
    bx(b, head, x1, 21.0, 56.0, z0 - 3.0, z0 + 0.6, PINE)
    bx(b, head, x1 + 1.0, 56.0, 58.0, z0 - 3.6, z0 + 1.2, PINE_DARK)
    b.add("heart", [-140.0, 47.0, z0 + 0.7], [10.0, 10.0, 0.8], PINK_DEEP, collide=False)
    bx(b, head, x1, 21.0, 40.0, z1 - 0.6, z1 + 2.4, PINE)
    bx(b, head, x1 + 1.0, 40.0, 42.0, z1 - 1.2, z1 + 3.0, PINE_DARK)
    bx(b, -184.0, x0, BED_TOP - 1.0, BED_TOP + 9.0, z0 + 0.6, z1 - 0.6, "#8ccdf2")
    for k in range(6):
        bx(b, x0, x0 + 0.3, BED_TOP + 1.0, BED_TOP + 8.0, z0 + 6.0 + k * 16.0, z0 + 14.0 + k * 16.0, WHITE)
    # a storybook for a tent, a hot-water bottle
    for sx in (-1.0, 1.0):
        b.box([-148.0 + sx * 5.2, BED_TOP + 6.0, 46.0], [0.8, 13.0, 17.0], RED, r=[0.0, 0.0, sx * 0.62], collide=False)
        for k in range(4):
            bx(b, min(-148.0 + sx * (1.6 + k * 2.2), -148.0 + sx * (3.8 + k * 2.2)), max(-148.0 + sx * (1.6 + k * 2.2), -148.0 + sx * (3.8 + k * 2.2)),
               BED_TOP + 7.6 - k * 2.8, BED_TOP + 10.4 - k * 2.8, 37.6, 54.4, "#ffffff", alpha=0.0)
    b.box([-148.0, BED_TOP + 11.4, 46.0], [2.0, 1.0, 17.2], "#a82a1a")
    # ---- the quilt that slid off
    for c in range(5):
        for r in range(13):
            top = BED_TOP - 1.9 * (c + r) - 1.7
            a, za = x1 + 0.6 + 5.0 * c, 2.0 + 5.0 * r
            if top < 0.5:
                continue
            col = (PINK, "#8ccdf2", PRIMROSE, "#7ad8b0", LILAC, "#ffb48a", "#fff6ea")[(c * 3 + r * 4) % 7]
            bx(b, a, a + 5.0, -0.1, top, za, za + 5.0, col)
            on(b, a, a + 5.0, za, za + 5.0, top, col, decal="dh_patch%d" % (1 + (c + r * 2) % 4))
    for k in range(9):                                           # and the edge of it that hangs over the cave
        za = z0 + 0.6 + k * 4.9
        bx(b, x1 + 0.6, x1 + 1.3, 14.6 - (k % 3) * 1.3, BED_TOP - 0.2, za, min(za + 4.9, 1.9), (PINK, "#8ccdf2", PRIMROSE, "#7ad8b0", LILAC)[k % 5])
        flat(b, x1 + 1.3, 23.0, (za + min(za + 4.9, 1.9)) / 2.0, min(4.9, 1.9 - za), 14.0, (PINK, "#8ccdf2", PRIMROSE, "#7ad8b0", LILAC)[k % 5], "dh_patch%d" % (1 + k % 4),
             "x+", depth=0.05, collide=False)
    for k in range(20):                                          # blue ticking, where the mattress shows
        za = 3.4 + k * 2.9
        ghost(b, x1 + 0.6, x1 + 0.66, 21.4, BED_TOP - 1.2, za, za + 1.1, "#8ab8e4")
    # ---- the second ruler: from the pillow to the house's front
    for i in range(4):
        a = -111.4 + i * 10.75
        part = bx(b, a, a + 10.75, F2 - 0.6, F2, -31.0, -23.0, "#ffb0c4", decal="dh_ruler%d" % (1 + i % 3))
        part["dw"] = 1
    for z in (-31.2, -22.8):
        for x in (-108.0, -90.0, -72.0):
            pole(b, x, z, F2 - 1.0, F2 + 3.2, 0.36, BLUE)
        bx(b, -108.0, -72.0, F2 + 2.7, F2 + 3.0, z - 0.1, z + 0.1, WHITE)
    props(b, 0.0, (("dust_bunny", -122.0, 6.0, 1), ("dust_bunny", -160.0, 34.0, 1), ("dust_bunny", -146.0, 56.0, 2, 0.0, 1), ("sock_ball", -128.0, 50.0, 0), ("sock_ball_b", -164.0, 8.0, 0),
                   ("marble", -118.0, -24.0, 0, 0.0), ("crayon_blue", -164.6, -30.0, 0), ("candle", -146.0, 24.0, 0), ("domino", -134.0, 12.0, 1), ("clock_mouse", -130.0, 34.0, 1),
                   ("abc_block", -120.6, 53.0, 0), ("toy_cup", -154.0, 14.0, 0), ("button_bear", -164.0, 46.0, 1)))
    props(b, BED_TOP, (("button_bear", -141.6, -28.0, 0), ("floppy_bunny", -115.6, -28.6, 3), ("book_stack", -160.0, -18.6, 0), ("yarn_basket", -118.6, -18.4), ("lantern", -148.0, 41.0, 0, 0.2)))
    props(b, BED_TOP + 0.9, (("rubber", -122.0, -6.0, 0, 0.0, 1), ("marble", -125.6, 24.0, 0, 0.0, 1), ("pull_duck", -118.4, 6.0, 1, 0.0, 1), ("die", -158.0, 0.0, 0, 0.0, 1)))


# ================================================================ the crayon forest
def big_crayon(b, x: float, z: float, y: float, h: float, c: str, d: float = 3.4) -> None:
    """One tree of the crayon forest."""
    b.cyl([x, y + h * 0.4, z], [d, h * 0.8, d], c)
    b.cyl([x, y + h * 0.42, z], [d + 0.24, h * 0.56, d + 0.24], c, collide=False, decal="dh_wrapper")["dw"] = 1
    b.cyl([x, y + h * 0.82, z], [d * 0.72, h * 0.05, d * 0.72], c)
    b.cone([x, y + h * 0.92, z], [d * 0.72, h * 0.17, d * 0.72], c, collide=False)


def _forest(b: ArenaArea, rng: random.Random) -> None:
    """Hills of plasticine with somebody's thumbprints in, and stood in them
    every crayon there is, points up."""
    s = Layer(b, 0.0)
    hills = ((rect(-167.0, -128.0, 90.0, 131.0), 6, "#a06ad8", "#b884e6"), (rect(-124.0, -92.0, 98.0, 131.0), 4, "#58bc58", "#74d070"),
             (rect(-92.0, -62.0, 100.0, 126.0), 3, "#ff9a44", "#ffb46a"), (rect(-166.0, -146.0, 66.0, 86.0), 3, "#3f9ae8", "#66b4f4"))
    crowns = []
    for area, n, c, top_c in hills:
        x0, x1, z0, z1 = area
        for k in range(n - 1, -1, -1):
            inset = k * 2.9
            r = rect(x0 + inset, x1 - inset, z0 + inset, z1 - inset)
            s.lay(r, 1.7 * (k + 1), top_c if k == n - 1 else c, decal="dh_clay")
        crowns.append((x0, x1, z0, z1, 1.7 * n, 2.9))
    # paper under the rest of it: a page somebody has been colouring in
    for i, (x, z) in enumerate(((-135.0, 76.0), (-116.4, 76.0))):
        s.lay(rect(x - 9.0, x + 9.0, z - 9.0, z + 9.0), 0.24, "#ffffff", decal="dh_colour" if i == 0 else "dh_box2")

    def ground_at(x: float, z: float) -> float:
        best = 0.0
        for x0, x1, z0, z1, top, inset in crowns:
            edge = min(x - x0, x1 - x, z - z0, z1 - z)
            if edge > 0.0:
                best = max(best, 1.7 * min(round(top / 1.7), 1 + int(edge / inset)))
        return best
    trees = ((-160.0, 98.0, 22.0), (-150.0, 104.0, 27.0), (-138.0, 96.0, 19.0), (-146.0, 116.0, 30.0), (-160.0, 118.0, 24.0), (-134.0, 122.0, 21.0), (-132.0, 108.0, 17.0),
             (-118.0, 104.0, 20.0), (-106.0, 112.0, 26.0), (-98.0, 104.0, 17.0), (-112.0, 125.0, 23.0), (-97.0, 122.0, 20.0), (-86.0, 107.0, 19.0), (-70.0, 104.0, 22.0),
             (-77.0, 117.0, 25.0), (-160.0, 72.0, 18.0), (-151.0, 79.0, 21.0), (-138.0, 82.0, 16.0), (-128.0, 90.0, 15.0), (-90.0, 90.0 + 4.0, 16.0), (-66.0, 121.0, 18.0))
    shades = (RED, BLUE, YELLOW, GREEN, ORANGE, PURPLE, "#f07ab0", "#2ab0b0", "#8a5a34", "#ff6a8a")
    for k, (x, z, h) in enumerate(trees):
        big_crayon(b, x, z, ground_at(x, z) - 0.3, h, shades[(k * 7) % 10], 3.2 + (k % 3) * 0.3)
    # two that have fallen: a bench, and a bridge between hills
    lying(b, "x", -126.0, 6.8 - 0.4, 114.4, 17.0, 3.4, "#f07ab0")
    lying(b, "x", -58.0, 1.0, 81.0, 14.0, 3.2, "#2ab0b0")
    # a sharpener you can stand in, with its curls
    sx, sz = -110.0, 90.0
    for a, e, ya, yb in ((-7.0, -5.0, 0.0, 9.6), (5.0, 7.0, 0.0, 9.6), (-7.0, 7.0, 9.6, 11.0)):
        bx(b, sx + a, sx + e, ya, yb, sz - 5.0, sz + 5.0, SILVER, material="metal")
    b.cyl([sx, 11.2, sz], [2.6, 0.5, 2.6], INK, material="metal")
    for x, z, c, d, y in ((-93.0, 79.0, RED, 7.0, 1.0), (-120.6, 92.6, YELLOW, 6.0, 0.0), (-70.0, 76.6, BLUE, 5.0, 1.0)):
        b.add("spiral", [x, y + d * 0.42, z], [d, d * 0.8, d], c, collide=False)
        bx(b, x - d * 0.3, x + d * 0.3, y, y + d * 0.7, z - d * 0.3, z + d * 0.3, "#ffffff", alpha=0.0)
    # signs, in the local hand
    pole(b, -88.0, 72.0, 1.0, 6.0, 0.8, PINE)
    flat(b, -88.0, 7.0, 72.0 - 0.4, 10.0, 3.4, CREAM, sign_decal("WAX TREES. DO NOT LICK", CREAM, RED, 3.0), "z-", depth=0.4)
    props(b, 0.0, (("crayon", -108.0, 64.6, 0, 0.0, 1), ("crayon_blue", -146.0, 64.0, 0), ("crayon_yellow", -126.0, 66.0, 0), ("rubber", -136.0, 88.0, 1), ("paint_can", -56.0, 100.0), ("lollipop", -145.0, 88.4, 1)))
    props(b, 1.0, (("sharpener", -95.0, 71.0, 1), ("die", -66.0, 72.4, 0)))
    for key, x, z in (("crayon", -146.0, 108.0), ("crayon_yellow", -154.0, 112.0), ("lollipop", -138.6, 114.0), ("crayon_blue", -106.0, 119.6), ("floppy_bunny", -112.0, 112.0), ("dust_bunny", -80.0, 111.0),
                      ("peg_doll", -157.6, 78.6)):
        place(b, key, x, z, ground_at(x, z))


# ================================================================ the station
def _station(b: ArenaArea) -> None:
    """The nursery line's only station, which is therefore every stop: a
    booking hall in wood and red paint, its platform on the roof."""
    x0, x1, z0, z1 = -38.0, 46.0, 108.0, 131.4
    y, top = HALL, PLATFORM
    slab(b, rect(x0, x1, z0, z1), y, y, PINE)
    tiled(b, rect(x0 + 1.4, x1 - 1.4, z0 + 1.4, z1 - 1.4), y, WHITE, "dh_check", 8.0)
    doors = [(-26.0, -17.0, y, y + 9.4), (24.0, 33.0, y, y + 9.4)]
    wins = [(-12.0, -4.0, y + 3.4, y + 9.4), (0.0, 8.0, y + 3.4, y + 9.4), (12.0, 20.0, y + 3.4, y + 9.4)]
    wall_with(b, "x", z0 + 0.7, 1.4, x0, x1, y, top - 1.2, "#fffaf0", doors, wins, frame=RED, out=-1)
    wall_with(b, "x", z1 - 0.7, 1.4, x0, x1, y, top - 1.2, "#fffaf0", (), (), frame=RED)
    for x, out in ((x0 + 0.7, -1), (x1 - 0.7, 1)):
        wall_with(b, "z", x, 1.4, z0 + 1.4, z1 - 1.4, y, top - 1.2, "#fffaf0", [(115.0, 123.0, y, y + 9.0)], (), frame=RED, out=out)
    for a, e in ((x0, -26.6), (-16.4, 23.4), (33.6, x1)):
        bx(b, a, e, y, y + 1.6, z0 - 0.3, z0, RED)
    # the platform on the roof, wider than the hall, on legs either side
    plat = rect(-56.0, 64.0, 106.0, z1)
    slab(b, plat, top, 1.2, "#f0c98c")
    for i in range(12):
        a = -56.0 + i * 10.0
        tiled(b, rect(a, a + 10.0, 106.0, z1 - 1.6), top, "#f0c98c", "dh_board", 13.0)
    on(b, -56.0, 64.0, z1 - 1.6, z1, top, YELLOW, decal="hazard")
    for x in (-54.4, -47.0, 55.0, 62.4):
        for z in (107.6, 129.6):
            bx(b, x - 1.0, x + 1.0, 0.0, top - 1.2, z - 1.0, z + 1.0, RED)
    lolly_fence(b, "x", z1 - 0.5, -56.0, 64.0, top, h=3.4, every=3.0, colours=(RED, WHITE))
    rail(b, "x", 106.2, -56.0, 64.0, top, WHITE, h=3.0, t=0.4, posts=RED, every=8.0)
    # the canopy: lolly sticks on cotton-reel posts
    for x in (-32.0, -14.0, 4.0, 22.0, 40.0):
        pole(b, x, 119.0, top, top + 11.0, 1.4, GREEN)
        b.cyl([x, top + 0.5, 119.0], [3.0, 1.0, 3.0], PINE)
    bx(b, -38.0, 46.0, top + 11.0, top + 12.0, 111.0, 127.0, WHITE)
    for i in range(14):
        bx(b, -38.0 + i * 6.0, -32.0 + i * 6.0, top + 12.0, top + 12.8, 110.4, 127.6, RED if i % 2 else WHITE)
    for i in range(28):
        bx(b, -38.0 + i * 3.0 + 0.2, -35.0 + i * 3.0 - 0.2, top + 9.6 - (i % 2) * 0.4, top + 11.0, 110.6, 111.0, RED if i % 2 else WHITE)
    wall_sign(b, 4.0, top + 15.0, 110.7, 30.0, 4.0, sign_decal("ROUND & ROUND", RED, WHITE, 7.4), "z-", RED)
    for x in (-8.0, 16.0):
        bx(b, x - 0.3, x + 0.3, top + 12.8, top + 13.6, 110.4, 111.0, INK)
    # stairs at either end
    for near, far, seed in ((-80.0, -56.0, 0), (88.0, 64.0, 3)):
        n = 9
        for i in range(n):
            a, e = near + (far - near) * i / n, near + (far - near) * (i + 1) / n
            bx(b, min(a, e), max(a, e), 0.0, top * (i + 1) / n, 114.0, 123.0, (PINE, "#f0cf98")[i % 2])
            bx(b, min(a, e), max(a, e), top * (i + 1) / n, top * (i + 1) / n + 2.8, 122.6, 123.0, WHITE)
    # inside: the ticket window, a bench or two, the departures
    wall_with(b, "z", 8.0 + 3.0, 0.8, z0 + 1.4, z1 - 1.4, y, top - 1.2, WHITE, [(112.0, 120.0, y, y + 9.0)], (), frame=RED)
    stamp(b, [B(0.0, 0.0, 0.0, 12.0, 3.4, 2.6, RED), B(0.0, 3.4, 0.4, 11.6, 5.0, 0.2, "#dff4ff", m="glass", a=0.35), B(0.0, 8.4, 0.0, 12.4, 2.0, 2.6, RED),
              B(0.0, 8.7, 1.32, 10.0, 1.4, 0.06, CREAM, dec=sign_decal("TICKETS TO WHERE YOU ARE", CREAM, RED, 7.0))], -6.0, z1 - 2.8, y, 2)
    flat(b, -22.0, y + 6.6, z1 - 1.4, 8.0, 7.0, "#24405a", "dh_timetable", "z-", depth=0.2)
    flat(b, 28.0, y + 6.4, z1 - 1.4, 9.0, 6.0, CREAM, "pb_map", "z-", depth=0.2)
    for x, z, q in ((-32.0, 127.8, 2), (22.0, 127.8, 2), (39.0, 127.8, 2)):
        stamp(b, fx.bench(7.0, wood=GREEN, iron=INK), x, z, y, q)
    for x in (-24.0, 0.0, 28.0):
        stamp(b, fx.pendant(2.2, shade=GREEN), x, 119.0, top - 1.2)
    for x in (-4.0, 34.0):
        stamp(b, fx.bench(7.0, wood=GREEN, iron=INK), x, 109.0, top)
    # buffers of cotton reels, luggage, a signal
    pole(b, 60.0, 128.4, top, top + 14.0, 0.9, WHITE)
    props(b, y, (("suitcase", -10.6, 117.0, 1, 0.0, 1), ("school_trunk", 16.0, 112.6, 0), ("matchbox_drawers", 42.6, 112.0, 3), ("reel", -35.0, 112.0, 0, 0.0, 1), ("dolly", 36.0, 120.0, 3, 0.0),
                 ("tin_soldier", -29.0, 112.0, 0), ("hatbox", 18.6, 114.8), ("candle", 14.0, 128.0, 0)))
    props(b, top, (("suitcase", -44.0, 125.0, 0), ("toy_engine", 52.0, 112.0, 1), ("gift_box", 28.0, 122.6), ("reel_blue", -50.0, 112.0, 0), ("peg_doll", 10.6, 124.0, 0), ("hatbox", -20.0, 112.0)))
    props(b, 0.0, (("wooden_car", 70.0, 100.4, 1), ("traffic_cone", -44.0, 102.0), ("lollipop", 51.0, 118.0, 0), ("skittle", -51.0, 118.0, 0)))


# ================================================================ the tea party
def plush(b, x: float, z: float, q: int, body: str, belly: str, paw: str) -> None:
    """A guest, sat down: big, square, stuffed.  (Its head is the rig.)"""
    fur = {"dec": "dh_plush", "wrap": True}
    stamp(b, [B(0.0, 1.0, -1.0, 20.0, 21.0, 15.0, body, **fur), B(0.0, 3.0, 6.65, 13.0, 15.0, 0.5, belly, **fur), B(-7.4, 0.0, 10.0, 8.0, 7.6, 15.0, body, **fur),
              B(7.4, 0.0, 10.0, 8.0, 7.6, 15.0, body, **fur), B(-7.4, 1.0, 17.65, 5.6, 5.6, 0.5, paw), B(7.4, 1.0, 17.65, 5.6, 5.6, 0.5, paw),
              B(-12.0, 5.0, 2.0, 5.4, 14.0, 6.6, body, **fur), B(12.0, 5.0, 2.0, 5.4, 14.0, 6.6, body, **fur)], x, z, 0.4, q)


def _tea(b: ArenaArea) -> None:
    """Tea, on a cloth in the corner: three guests the size of buildings, all
    nodding off, and a table you can walk about on, or under."""
    s = Layer(b, 0.0)
    cols = ("#ff8a8a", "#fff2f2")
    for i in range(11):
        for j in range(12):
            if (i + j) % 2:
                s.lay(rect(101.4 + i * 5.9, 107.3 + i * 5.9, 46.0 + j * 6.8, 52.8 + j * 6.8), 0.4, cols[0])
    s.lay(rect(100.2, 167.4, 44.6, 129.4), 0.4, cols[1])
    x0, x1, z0, z1 = TABLE
    top = TABLE_TOP
    slab(b, TABLE, top, 1.4, WHITE)
    on(b, x0 + 1.0, x1 - 1.0, z0 + 1.0, z1 - 1.0, top, "#a8e0f4", decal="xm_gingham")
    for x in (x0 + 3.0, x1 - 3.0):
        for z in (z0 + 3.0, z1 - 3.0):
            bx(b, x - 2.4, x + 2.4, 0.4, top - 1.4, z - 2.4, z + 2.4, PINK_DEEP)
    # custard creams for stairs
    for i in range(9):
        a = 87.0 + i * (x0 - 87.0) / 9
        e = a + (x0 - 87.0) / 9
        h = top * (i + 1) / 9
        part = bx(b, a, e, -0.1, h - 0.5, 84.0, 92.0, "#e8c07a", decal="dh_biscuit")
        part["dw"] = 1
        bx(b, a, e, h - 0.5, h, 83.8, 92.2, "#f4d596")
    # the cake stand: three tiers, and cakes to hide behind
    cx, cz = 122.0, 96.0
    for y, d in ((top, 13.0), (top + 5.6, 9.4), (top + 10.6, 6.0)):
        b.cyl([cx, y + 0.8, cz], [d, 0.6, d], WHITE)
        pole(b, cx, cz, y if y == top else y - 4.4, y + 0.5, 1.2, GOLD, material="metal")
    for k in range(5):
        a = k * math.tau / 5.0
        b.cyl([cx + math.cos(a) * 4.4, top + 2.0, cz + math.sin(a) * 4.4], [2.6, 1.8, 2.6], (PINK, "#8ccdf2", PRIMROSE, MINT, LILAC)[k])
        b.sphere([cx + math.cos(a) * 4.4, top + 3.2, cz + math.sin(a) * 4.4], [2.4, 1.6, 2.4], WHITE, collide=False)
        b.sphere([cx + math.cos(a) * 4.4, top + 4.0, cz + math.sin(a) * 4.4], [0.8, 0.8, 0.8], RED, collide=False)
    # the pot, and a cup each
    tx, tz = 137.0, 82.0
    b.cyl([tx, top + 0.6, tz], [11.0, 1.2, 11.0], GOLD, material="metal")
    b.cyl([tx, top + 5.4, tz], [13.0, 8.4, 13.0], PINK, decal="rosebuds")["dw"] = 1
    b.cyl([tx, top + 10.0, tz], [10.0, 1.0, 10.0], WHITE)
    b.sphere([tx, top + 11.4, tz], [3.0, 2.6, 3.0], GOLD, material="metal")
    bx(b, tx + 6.0, tx + 9.4, top + 4.0, top + 5.4, tz - 1.0, tz + 1.0, PINK_DEEP)
    bx(b, tx + 8.0, tx + 9.4, top + 5.4, top + 9.4, tz - 1.0, tz + 1.0, PINK_DEEP)
    bx(b, tx - 9.4, tx - 6.0, top + 3.6, top + 5.0, tz - 1.0, tz + 1.0, WHITE)
    bx(b, tx - 9.4, tx - 8.0, top + 5.0, top + 7.6, tz - 1.0, tz + 1.0, WHITE)
    bx(b, tx + 6.0, tx + 9.4, top + 9.4, top + 10.4, tz - 1.0, tz + 1.0, PINK_DEEP)
    for x, z, c in ((119.0, 78.0, "#8ccdf2"), (144.0, 99.6, YELLOW), (131.6, 101.6, MINT)):
        b.cyl([x, top + 0.3, z], [8.0, 0.6, 8.0], WHITE)
        b.cyl([x, top + 2.6, z], [5.4, 4.0, 5.4], c)
        b.cyl([x, top + 4.66, z], [4.6, 0.12, 4.6], "#b0683a", collide=False)
    for x, z in ((127.0, 74.4), (128.8, 76.0), (127.2, 77.6)):                              # sugar
        bx(b, x - 0.8, x + 0.8, top, top + 1.6, z - 0.8, z + 0.8, "#ffffff")
    # guests: north, east and south; the west place is laid for somebody late
    plush(b, 131.0, 54.0, 0, "#c98f56", "#f0cfa0", "#7a4e2c")
    plush(b, 159.0, 88.0, 3, "#a8b4dc", "#dfe6fa", "#f0a8c0")
    plush(b, 131.0, 122.4, 2, "#f6b6cc", "#fff0f4", "#e8779c")
    b.add("rbox", [107.4, 2.4, 74.0], [12.0, 4.0, 13.0], LILAC)
    flat(b, 102.0, 7.0, 64.0, 7.0, 4.0, CREAM, sign_decal("RESERVED FOR BUTTON", CREAM, PURPLE, 1.8), "x-", depth=0.3)
    pole(b, 102.2, 64.0, 0.4, 5.2, 0.5, PINE)
    # a hamper on its side, open: a dim, wicker, very good place
    hx0, hx1, hz0, hz1 = 146.0, 166.0, 46.0, 66.0
    for a, e, ya, yb, c0, c1 in ((hx0, hx1, 0.4, 1.4, hz0, hz1), (hx0, hx1, 12.0, 13.2, hz0, hz1), (hx0, hx1, 1.4, 12.0, hz0, hz0 + 1.2), (hx1 - 1.2, hx1, 1.4, 12.0, hz0 + 1.2, hz1 - 1.2),
                                 (hx0, hx1, 1.4, 12.0, hz1 - 1.2, hz1)):
        bx(b, a, e, ya, yb, c0, c1, "#d8a35c", decal="wicker", wrap=True)
    ghost(b, hx0 + 4.0, hx1 - 4.0, 11.6, 12.0, 55.0, 57.0, GLOW, material="neon")
    props(b, top, (("toy_cup", 140.6, 94.0, 0, 0.0, 1), ("egg_cup", 131.0, 91.6, 0), ("jelly", 145.6, 88.0, 0), ("pie", 127.6, 86.0, 0), ("candle", 115.6, 88.4, 0), ("ham", 146.0, 74.0, 1), ("macarons", 114.6, 102.6),
                   ("toy_cup", 130.8, 74.0, 1), ("wood_fruit", 125.6, 80.6, 0, 0.0, 1), ("egg_cup", 146.4, 80.0, 0, 0.0, 1), ("lollipop", 119.6, 86.0, 0, 0.0, 1)))
    props(b, 0.4, (("wood_fruit", 117.6, 79.0, 0), ("sock_ball_b", 142.0, 100.0, 0), ("button", 131.0, 88.0, 0), ("dust_bunny", 122.0, 76.0, 0), ("lobster", 104.4, 103.0, 1), ("teacups", 103.6, 96.4), ("cookie_jar", 143.6, 124.0),
                   ("teapot", 108.0, 118.0, 1), ("watermelon", 113.0, 126.0, 0), ("macarons", 150.0, 116.6)))
    props(b, 1.4, (("basket", 160.0, 62.0), ("baguettes", 162.0, 50.0), ("wood_pear", 151.0, 49.6, 0), ("lunch_box", 156.0, 56.0)))


# ================================================================ the chest of drawers
def _drawers(b: ArenaArea, rng: random.Random) -> None:
    """A chest of drawers left open the way a toddler leaves one: a room of
    socks, a flight of folded jumpers, a second drawer with a view, and a
    tape measure paid out from it to the front of the house."""
    z0, z1, face = -42.0, 34.0, 134.0
    body, trim_c = "#8fe0c0", WHITE
    bx(b, face, HALF[0] + 16.0, 0.0, 2.0, z0, z1, trim_c)
    # the carcass behind, with the fronts of the drawers that are shut
    for ya, yb in ((2.0, 26.0), (26.0, 50.0), (50.0, 74.0), (74.0, 98.0)):
        bx(b, face + (16.0 if yb < 51.0 else 0.0), HALF[0] + 16.0, ya, yb, z0, z1, body)
        if yb < 51.0:
            for a, e in ((z0, z0 + 2.0), (z1 - 2.0, z1)):
                bx(b, face, face + 16.0, ya, yb, a, e, body)
            bx(b, face, face + 16.0, yb - 1.6, yb, z0 + 2.0, z1 - 2.0, trim_c)
        else:
            bx(b, face - 1.0, face, ya + 1.6, yb - 1.0, z0 + 2.0, z1 - 2.0, "#a6ecd0")
            for z in (-24.0, 16.0):
                b.sphere([face - 3.0, (ya + yb) / 2.0, z], [6.0, 6.0, 6.0], WHITE, collide=False)
    bx(b, face - 3.0, HALF[0] + 16.0, 98.0, 101.0, z0 - 2.0, z1 + 2.0, trim_c)
    # ---- the bottom drawer: socks
    x0, d0, d1 = 100.0, -38.0, 30.0
    bx(b, x0, face + 14.0, SOCKS - 1.2, SOCKS, d0, d1, "#f8e8c8")
    bx(b, x0 + 1.6, face + 14.0, SOCKS, 20.0, d0, d0 + 1.6, PINE)
    bx(b, x0 + 1.6, face + 14.0, SOCKS, 20.0, d1 - 1.6, d1, PINE)
    bx(b, face + 12.4, face + 14.0, SOCKS, 20.0, d0 + 1.6, d1 - 1.6, PINE)
    hole = (-9.0, 1.0, SOCKS - 0.1, SOCKS + 10.4)
    openings(b, "z", x0 + 0.8, 1.6, d0, d1, SOCKS, 20.0, "#a6ecd0", [hole])
    trim(b, "z", x0 + 0.8, 1.6, hole[0], hole[1], SOCKS, hole[3], WHITE)
    for z in (-24.0, 15.0):
        b.sphere([x0 - 2.0, 11.6, z], [5.6, 5.6, 5.6], WHITE)
    for z in (d0 + 4.0, d1 - 4.0):                               # what the open drawer rests on: more books
        bx(b, x0 + 4.0, x0 + 26.0, 0.0, SOCKS - 1.2, z - 3.0, z + 3.0, "#c8405a" if z < 0 else "#3a6ac0")
    for k in range(1):                                           # a doorstep: a domino
        part = bx(b, x0 - 4.4, x0 - 0.1, -0.1, 2.2, -11.0, 3.0, INK, decal="dh_domino")
        part["dw"] = 1
    # the socks, in balls and drifts
    for x, z, w, h, d, c, dec in ((126.0, -28.0, 12.0, 4.6, 10.0, RED, "xm_hickory"), (138.0, -26.0, 10.0, 7.4, 12.0, "#8ccdf2", "sp_aran"), (128.0, 6.0, 9.0, 5.0, 9.0, YELLOW, "xm_fairisle"),
                                  (138.0, 14.0, 12.0, 8.0, 12.0, PURPLE, "xm_hickory"), (124.6, 21.0, 9.0, 4.0, 8.0, "#7ad8b0", "sp_aran"), (140.0, -6.0, 8.0, 5.4, 10.0, PINK, "xm_fairisle")):
        part = b.add("rbox", [x, SOCKS + h / 2.0, z], [w, h, d], c, decal=dec)
        part["dw"] = 1
    # ---- jumpers, folded, one on another, up to the second drawer
    n, a0, a1 = 16, 27.0, -19.0
    knits = ("#e8604a", "#fff0d8", "#3a8ad0", "#ffc23a", "#58b868", "#d87ab0")
    for i in range(n):
        za, ze = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        top = SOCKS + (F2 - SOCKS) * (i + 1) / n
        yy, k = SOCKS, i
        while yy < top - 0.05:
            h = min(3.5, top - yy)
            inset = 0.25 if k % 2 else 0.0
            part = bx(b, 106.0 + inset, 114.0, yy, yy + h, min(za, ze), max(za, ze), knits[(k * 5 + i) % 6], decal="knit" if yy + h > top - 0.05 else "")
            if part.get("dec"):
                part["dw"] = 1
            yy += h
            k += 1
    bx(b, 104.0, 114.0, SOCKS, F2 - 1.2, -30.0, -19.0, "#fff0d8", decal="xm_uglyknit", wrap=True)
    bx(b, 104.0, 116.0, F2 - 1.2, F2, -30.0, -19.0, "#e8604a", decal="knit", wrap=True)
    # ---- the second drawer: pyjamas, handkerchiefs, a view
    x2 = 116.0
    bx(b, x2, face + 14.0, F2 - 1.2, F2, d0, d1, "#f8e8c8")
    bx(b, x2 + 1.6, face + 14.0, F2, 45.0, d0, d0 + 1.6, PINE)
    bx(b, x2 + 1.6, face + 14.0, F2, 45.0, d1 - 1.6, d1, PINE)
    bx(b, face + 12.4, face + 14.0, F2, 45.0, d0 + 1.6, d1 - 1.6, PINE)
    hole2 = (-29.0, -20.0, F2 - 0.1, F2 + 10.0)
    openings(b, "z", x2 + 0.8, 1.6, d0, d1, F2, 45.0, "#a6ecd0", [hole2, (4.0, 14.0, F2 + 3.4, F2 + 10.0)])
    trim(b, "z", x2 + 0.8, 1.6, hole2[0], hole2[1], F2, hole2[3], WHITE)
    b.sphere([x2 - 2.0, 39.0, -8.0], [5.6, 5.6, 5.6], WHITE)
    for z in (-34.0, 26.0):                                      # runners the drawer slides on
        bx(b, x2, face, F2 - 4.0, F2 - 1.2, z - 1.0, z + 1.0, PINE_DARK)
    for x, z, w, h, d, c, dec in ((140.0, -30.0, 12.0, 4.4, 10.0, "#ffb0c4", "dh_patch2"), (141.0, 0.0, 10.0, 6.2, 14.0, "#a8d8f8", "dh_patch1"), (138.0, 22.0, 14.0, 3.2, 10.0, "#fff3b0", "dh_patch3")):
        part = b.add("rbox", [x, F2 + h / 2.0, z], [w, h, d], c, decal=dec)
        part["dw"] = 1
    # ---- the tape measure, across to the leaf
    for i in range(4):
        a = 68.4 + i * 8.9
        part = bx(b, a, a + 8.9, F2 - 0.6, F2, -30.6, -23.0, "#ffd83a", decal="dh_tape%d" % (1 + i % 3))
        part["dw"] = 1
    for z in (-30.8, -22.8):
        for x in (71.0, 86.0, 101.0):
            pole(b, x, z, F2 - 1.0, F2 + 3.2, 0.36, INK)
        bx(b, 71.0, 101.0, F2 + 2.7, F2 + 3.0, z - 0.1, z + 0.1, WHITE)
    # ---- on top, much too high up: a bowl with a goldfish in it, a lamp, a photograph
    b.add("bowl", [150.0, 113.0, -12.0], [32.0, 24.0, 32.0], "#d8f2ff", material="glass", alpha=0.35, collide=False)
    b.cyl([150.0, 113.0, -12.0], [27.0, 16.0, 27.0], "#8ad4f4", material="glass", alpha=0.4, collide=False)
    b.cyl([150.0, 102.4, -12.0], [20.0, 2.8, 20.0], "#f4d8a0", collide=False)
    b.cyl([152.0, 102.0, 22.0], [14.0, 2.0, 14.0], GOLD, collide=False, material="metal")
    b.cyl([152.0, 112.0, 22.0], [3.0, 20.0, 3.0], GOLD, collide=False, material="metal")
    b.cone([152.0, 130.0, 22.0], [28.0, 20.0, 28.0], "#fff0c8", collide=False)
    b.box([146.0, 112.0, -36.0], [2.0, 22.0, 16.0], GOLD, r=[0.0, 0.0, 0.2], collide=False)
    props(b, SOCKS, (("sock_ball", 104.0, 8.0, 0, 0.0, 1), ("sock_ball_b", 103.6, 14.6, 0), ("sock_ball", 130.0, -14.0, 0), ("sock_ball_b", 144.4, 4.4, 0), ("button", 121.0, 10.0, 0, 0.0, 1), ("safety_pin", 118.0, -33.0, 1),
                     ("reel", 144.0, 24.0, 0), ("sock_ball_b", 118.4, -12.0, 0, 0.0, 1), ("laundry_basket", 120.6, 26.6)))
    props(b, F2, (("hatbox", 145.0, -20.0), ("sock_ball", 122.0, 18.0, 0), ("button_bear", 121.0, -6.0, 3), ("thimble", 126.0, -34.0, 0), ("makeup_case", 130.0, 8.0), ("music_box", 128.0, -16.0),
                 ("sock_ball_b", 124.0, 9.0, 0, 0.0, 1), ("clock_mouse", 131.0, -24.0, 0, 0.0, 1), ("reel", 128.6, 19.0, 0, 0.0, 1)))


# ================================================================ the garage, the marble run
def _garage(b: ArenaArea) -> None:
    """A shoe box with a door cut in it and GARIDJ over the door in crayon:
    where the seekers count to forty.  Cars on the lid; petrol by the thimble."""
    x0, x1, z0, z1 = BOX
    y = 0.4
    slab(b, rect(x0 + 1.0, x1 - 1.0, z0 + 1.0, z1 - 1.0), y, y, "#d8b484")
    tiled(b, rect(x0 + 1.0, x1 - 1.0, z0 + 1.0, z1 - 1.0), y, "#fbf4e4", "lace", 9.0)      # tissue paper
    wall_with(b, "x", z1 - 0.5, 1.0, x0 + 1.0, x1 - 1.0, 0.0, BOX_TOP - 1.4, CARD, [(PEN_DOOR[0], PEN_DOOR[1], y, y + 9.4)], (), frame="", trims=False)
    wall_with(b, "x", z0 + 0.5, 1.0, x0 + 1.0, x1 - 1.0, 0.0, BOX_TOP - 1.4, CARD, (), (), frame="")
    for x in (x0 + 0.5, x1 - 0.5):
        wall_with(b, "z", x, 1.0, z0, z1, 0.0, BOX_TOP - 1.4, CARD, (), (), frame="")
    pen_door(b, "x", z1 - 0.5, PEN_DOOR[0], PEN_DOOR[1], y, y + 9.4, 1.0, CARD_DARK, decal="dh_box2")
    # the lid is the roof
    slab(b, rect(x0 - 0.8, x1 + 0.8, z0, z1 + 0.8), BOX_TOP, 1.4, CARD_DARK)
    for a, e, c0, c1 in ((x0 - 0.8, x1 + 0.8, z0, z0 + 0.6), (x1 + 0.2, x1 + 0.8, z0 + 0.6, z1 + 0.8), (x0 - 0.8, x0 - 0.2, z0 + 0.6, -108.0)):
        bx(b, a, e, BOX_TOP, BOX_TOP + 2.0, c0, c1, CARD)
    bx(b, x0 + 9.0, x1 + 0.2, BOX_TOP, BOX_TOP + 2.0, z1 + 0.2, z1 + 0.8, CARD)
    for x in (x0 + 9.4, x1 - 9.4):
        flat(b, x, 6.2, z1, 13.0, 9.0, CARD, "dh_box1" if x < 140 else "dh_box3", "z+", depth=0.08, collide=False)
    wall_sign(b, 140.0, BOX_TOP + 4.6, z1 + 0.1, 24.0, 5.0, sign_decal("GARIDJ", "#fff3b0", RED, 4.8), "z+", "#fff3b0")
    # bays and a big H on the lid
    for k in range(4):
        on(b, 126.0 + k * 9.0, 126.4 + k * 9.0, -127.0, -118.0, BOX_TOP, WHITE)
    on(b, 146.0, 162.0, -114.6, -101.0, BOX_TOP, "#e8604a", decal=sign_decal("H", "#e8604a", WHITE, 1.1))
    # the ramp up: a picture book, cut into steps by being shut on things
    for i in range(9):
        za, ze = -72.0 - (25.2 * i / 9), -72.0 - (25.2 * (i + 1) / 9)
        top = BOX_TOP * (i + 1) / 9
        bx(b, x0, x0 + 8.4, 0.0, top - 0.4, ze, za, (WHITE, "#f4ead2")[i % 2])
        bx(b, x0, x0 + 8.4, top - 0.4, top, ze, za, "#3a6ac0")
    # inside: a bulb on a wire, benches of rubber, a poster about counting
    stamp(b, fx.pendant(3.0, shade=YELLOW), 130.0, -114.0, BOX_TOP - 1.4)
    stamp(b, fx.pendant(3.0, shade=YELLOW), 152.0, -114.0, BOX_TOP - 1.4)
    flat(b, x0 + 1.0, 7.0, -114.0, 12.0, 6.6, "#ffffff", sign_decal("EYES SHUT. COUNT TO FORTY. NO PEEPING", "#ffffff", PURPLE, 1.8), "x+", depth=0.15)
    flat(b, x1 - 1.0, 7.0, -114.0, 9.0, 8.0, CARD, "dh_box2", "x-", depth=0.08, collide=False)
    stamp(b, fx.bench(9.0, wood=RED, iron=INK), 140.0, z0 + 2.4, y)
    # petrol
    for x in (112.6, 107.0):
        b.cyl([x, 2.4, -64.6], [3.4, 4.8, 3.4], SILVER, material="metal", decal="dh_thimble")["dw"] = 1
        b.cyl([x, 5.2, -64.6], [2.6, 0.8, 2.6], RED)
        flat(b, x, 3.0, -62.9, 1.8, 1.4, WHITE, sign_decal("4 STAR", WHITE, RED, 1.2), "z+", depth=0.12, collide=False)
    bx(b, 103.0, 116.0, 0.0, 0.5, -67.4, -61.8, "#b8bcc8")
    props(b, y, (("spare_tyre", 124.0, -104.0), ("toolbox", 160.0, -104.0, 1), ("rubber", 125.0, -122.0, 0), ("wooden_car", 158.0, -122.0, 1), ("candle", 121.4, -127.0, 0)))
    props(b, BOX_TOP, (("wooden_car", 130.6, -122.4, 0, 0.0), ("wooden_car", 148.6, -123.0, 0), ("toy_engine", 122.0, -115.0, 0), ("toy_rocket", 164.0, -124.0), ("traffic_cone", 142.0, -108.0), ("traffic_cone", 128.0, -103.0)))
    props(b, 0.0, (("wooden_car", 130.0, -84.0, 1), ("spare_tyre", 114.0, -78.0), ("traffic_cone", 104.0, -74.0), ("fuel_can", 101.6, -84.6), ("traffic_cone", 134.4, -92.0), ("gift_box", 112.0, -88.4)))


def _marbles(b: ArenaArea) -> None:
    """The marble run: a tower of blocks and a chute that zigzags down it to a
    tray of the ones that have already been."""
    x0, x1, z0, z1 = 134.0, 164.0, -80.0, -54.0
    for k, (x, z) in enumerate(((135.6, -78.4), (162.4, -78.4), (135.6, -55.6), (162.4, -55.6))):
        for j in range(8):
            c = TOYS[(k * 2 + j) % 6]
            if (j + k) % 2:
                bx(b, x - 1.6, x + 1.6, j * 5.6, j * 5.6 + 5.6, z - 1.6, z + 1.6, c)
            else:
                b.cyl([x, j * 5.6 + 2.8, z], [3.4, 5.6, 3.4], c)
    # the chutes: level lengths of channel, each a storey lower, turn about
    runs = (("x", 40.0, 137.2, 160.8, -78.4), ("z", 34.0, -76.8, -57.2, 162.4), ("x", 28.0, 137.2, 160.8, -55.6), ("z", 22.0, -76.8, -57.2, 135.6), ("x", 16.0, 137.2, 160.8, -78.4))
    for axis, y, lo, hi, at in runs:
        for a, e, h, w in ((-1.6, 1.6, 0.5, 0.0), (-2.0, -1.6, 1.6, 0.0), (1.6, 2.0, 1.6, 0.0)):
            if axis == "x":
                bx(b, lo, hi, y, y + h, at + a, at + e, PINE if h < 1.0 else "#f0cf98")
            else:
                bx(b, at + a, at + e, y, y + h, lo, hi, PINE if h < 1.0 else "#f0cf98")
    # the lift: a glass tube with a screw in it
    b.cyl([149.0, 22.0, -67.0], [5.0, 44.0, 5.0], "#d8f4ff", material="glass", alpha=0.3)
    b.cyl([149.0, 45.0, -67.0], [6.4, 2.0, 6.4], RED)
    b.cyl([149.0, 0.8, -67.0], [8.0, 1.6, 8.0], RED)
    bx(b, 137.2, 146.4, 41.4, 42.0, -67.8, -66.2, PINE)
    bx(b, 135.0, 137.2, 41.2, 41.8, -76.8, -66.2, PINE)
    # the tray, and the ones that got away
    bx(b, 138.0, 160.0, 0.0, 1.6, -64.0, -62.8, PINE)
    for x, z, d, c in ((141.0, -59.4, 4.0, "#7ad0ff"), (145.6, -58.8, 4.6, "#ff9a5a"), (150.4, -59.6, 4.0, "#9af0a0"), (155.0, -58.9, 4.6, "#f07ab0"), (142.8, -72.0, 5.6, "#c8a0ff"), (156.6, -73.0, 5.0, "#ffe06a")):
        b.sphere([x, d / 2.0, z], [d, d, d], c, material="metal")
        b.sphere([x - 0.3, d / 2.0 + 0.4, z + 0.5], [d * 0.5, d * 0.66, d * 0.86], TOYS[int(x) % 6], collide=False)
    props(b, 0.0, (("marble", 128.0, -70.0, 0, 0.0), ("marble", 130.0, -58.0, 0, 0.0), ("skittle", 126.0, -52.0, 0), ("marble", 165.0, -88.0, 0), ("domino", 150.0, -84.6, 1), ("toy_robot", 158.0, -91.0, 0)))


# ================================================================ moving things
CHAIRS = ((-18.4, F1, -91.0, 1), (18.4, F1, -91.0, 3), (36.0, F0, -110.0, 1), (50.4, F0, -110.0, 3), (33.0, F2, -78.4, 0), (80.4, F1, -106.0, 1))


def _rigs(b: ArenaArea) -> None:
    rig(b, "dh_little", 0.0, 34.0, 62.0)
    rig(b, "dh_cat", 0.0, 0.0, -154.0, wins_path=[(a + 4.5, sill + WIN / 2.0, HZ0) for a, _e, sill, _h in BACK_WINS if sill > F2 - 1.0])
    rig(b, "dh_paw", WX1 - 1.0, 0.0, 102.0)
    rig(b, "dh_train", 0.0, TRACK + 0.44, 0.0, loop_rect=[-176.0, 176.0, -140.5, 140.5])
    rig(b, "dh_window", WX0, 142.0, 25.0, w=90.0, h=108.0)
    rig(b, "dh_mobile", 0.0, SKYLINE, -34.0)
    rig(b, "dh_bubbles", 0.0, 0.0, 0.0, from_p=[-60.0, 12.0, 84.0])
    rig(b, "pp_weather", 0.0, 0.0, 0.0, weather="motes", wind=[0.3, 0.1])
    rig(b, "dh_waltz", -43.4, F1 + 1.6, -98.0)
    rig(b, "dh_doll", 0.0, F1, -91.0, chairs_path=[c[:3] for c in CHAIRS], turns=[c[3] for c in CHAIRS])
    rig(b, "dh_tinies", -34.0, F2, IZ0 + 3.8)
    rig(b, "dh_top", 0.0, 5.0, 12.0)
    rig(b, "dh_mouse", 0.0, 1.0, 0.0, route_path=[(-8.0, 1.0, -14.0), (8.0, 1.0, -14.0), (11.0, 1.0, 0.0), (9.4, 1.0, 20.0), (-9.6, 1.0, 20.6), (-12.0, 1.0, 0.0)])
    for x, z, yaw, who in ((131.0, 54.0, 0.0, "bear"), (159.0, 88.0, -math.pi / 2.0, "elephant"), (131.0, 122.4, math.pi, "rabbit")):
        rig(b, "dh_plush", x, 0.4, z, yaw=yaw, who=who)
    rig(b, "dh_marbles", 149.0, 0.0, -67.0, chute_path=[(149.0, 1.6, -67.0), (149.0, 42.4, -67.0), (135.8, 42.0, -67.0), (135.8, 41.6, -77.0),
        (137.6, 40.5, -78.4), (160.6, 40.5, -78.4), (162.4, 34.5, -76.6), (162.4, 34.5, -57.4), (160.6, 28.5, -55.6), (137.4, 28.5, -55.6), (135.6, 22.5, -57.4), (135.6, 22.5, -76.6),
        (137.4, 16.5, -78.4), (160.6, 16.5, -78.4), (161.4, 1.6, -75.0), (157.0, 1.6, -68.0), (151.0, 1.6, -67.0)])
    rig(b, "dh_dominoes", 0.0, TRACK, -133.6, x0=-160.0, x1=-70.0)
    rig(b, "dh_dust", -140.0, 0.0, 12.0)
    rig(b, "dh_eyes", -132.0, 4.4, -24.0)
    rig(b, "dh_band", 32.0, 2.6, -36.4)
    rig(b, "dh_nurse", -30.0, F3, -98.6)
    rig(b, "dh_ducks", -30.0, 1.74, -36.4)
    rig(b, "dh_clocks", 0.0, 0.0, 0.0, faces=[[round(v, 3) for v in b.at(x, y, z)] + [yaw, r] for x, y, z, yaw, r in (
        (W1 - 1.2, F0 + 8.0, -98.0, -math.pi / 2.0, 2.2), (-30.0, DEEP + 1.9, -48.86, 0.0, 1.1))])
    rig(b, "dh_wallclock", 40.0, 196.0, WZ0 + 1.0)
    rig(b, "dh_bowl", 150.0, 113.0, -12.0)
    rig(b, "dh_drip", -48.0, DEEP + 8.2, -70.0)
    rig(b, "dh_jack", -158.0, PALACE, -126.0 + 16.0)
    rig(b, "dh_flags", 0.0, 0.0, 0.0, poles_path=[(-116.4, A3 + 12.8, -124.4), (-97.8, A3 + 12.8, -124.4), (60.0, PLATFORM + 14.0, 128.4)])
    rig(b, "dh_lights", 0.0, 0.0, 0.0, from_path=[(IX0 + 0.4, F3 + 9.6, -127.8), (14.6, F3 + 9.6, -127.8)], to_path=[(13.2, F3 + 9.6, -127.8), (IX1 - 0.4, F3 + 9.6, -127.8)])


# ================================================================ what the rules want to know
def _meta(b: ArenaArea) -> None:
    g = 1.0                                                      # the rug
    # the hiders, all over; the seekers in the shoe box
    for x, y, z in ((-34.0, F0, -84.0), (0.0, F0, -79.0), (36.0, F0, -76.6), (-50.0, F1, -86.0), (0.0, F1, -80.0), (42.0, F1, -86.0), (-32.0, F2, -80.0), (7.5, F2, -80.0),
                    (52.0, F2, -84.0), (-36.0, g, -47.0), (19.0, g, -46.0), (0.0, g, -4.0), (-42.0, g, 60.0), (46.0, g, 80.0), (-80.0, PALACE, -92.0), (106.0, 0.0, -54.0)):
        b.team_spawn("props", x, y + 0.6, z, yaw=math.pi)
    for x in (128.5, 136.0, 144.0, 152.0):
        for z in (-118.5, -112.5, -106.0):
            b.team_spawn("hunters", x, 1.0, z, yaw=0.0)
    b.mark("pen", 140.0, 1.0, -113.0, r=16.0)
    # ---- where the bots hide
    spots = Spots(b)
    hides = (
        # the house, storey by storey
        (F0, -60.0, -84.0), (F0, -26.0, -92.0), (F0, -48.0, -121.0), (F0, -33.0, -112.0), (F0, -18.4, -95.0), (F0, 18.4, -96.0), (F0, 0.0, -121.0), (F0, 0.0, -110.6),
        (F0, 27.0, -119.0), (F0, 57.0, -94.0), (F0, 34.0, -79.0), (F0, 55.0, -118.0), (F0, 92.0, -120.0), (F0, 74.0, -106.0), (F0, 96.0, -107.0),
        (F1, -61.0, -92.0), (F1, -28.0, -83.0), (F1, -46.0, -112.4), (F1, -31.0, -121.0), (F1, 17.0, -78.0), (F1, -18.4, -99.0), (F1, 18.4, -108.0), (F1, 28.0, -108.0),
        (F1, 60.0, -89.0), (F1, 56.0, -117.0), (F1, 36.0, -90.0), (F1, 95.0, -106.0), (F1, 72.0, -121.0), (F2, -61.0, -84.0), (F2, -30.0, -91.0), (F2, -52.0, -116.0),
        (F2, -43.0, -109.0), (F2, -18.0, -109.0), (F2, 18.0, -98.0), (F2, -10.0, -77.0), (F2, 58.0, -118.0), (F2, 28.0, -117.0), (F2, 40.0, -85.0), (F2, 55.0, -96.0),
        (F3, -60.0, -85.0), (F3, -18.0, -113.0), (F3, -45.0, -87.0), (F3, 9.0, -119.0), (F3, 25.0, -101.0), (F3, 56.0, -104.0), (F3, 38.0, -88.0),
        # the garden, their legs, the lap
        (g, -54.0, -28.0), (g, 52.0, -26.0), (g, 18.0, -27.0), (g, -33.0, 9.0), (g, 33.0, 9.0), (g, 0.0, -8.0), (g, 8.0, 20.0), (LAP + 1.5, 0.0, 41.0),
        # jigsaw, ruck, bed, quilt
        (g, -45.0, 60.0), (g, -60.0, 31.0), (g, 63.0, 20.0), (g, 63.0, 50.0), (g, 47.0, 72.0), (0.0, -160.0, -33.0), (g, -132.0, -9.0), (0.0, -120.0, 38.0), (0.0, -162.0, 27.0),
        (0.0, -144.0, 55.0), (0.0, -118.0, -10.0), (BED_TOP, -160.0, -14.0), (BED_TOP, -122.0, 14.0), (BED_TOP, -128.0, 54.0),
        # the palace
        (PALACE, -132.0, -115.0), (PALACE, -118.0, -98.0), (PALACE, -104.0, -114.0), (PALACE, -80.0, -99.0), (PALACE, -154.0, -80.0), (PALACE, -150.0, -109.0), (A1, -117.0, -105.0),
        (A1, -104.0, -118.0), (A2, -120.0, -100.0), (A2, -107.0, -118.0), (A3, -108.0, -104.0),
        # the forest, the station, tea
        (0.0, -110.0, 90.0), (0.0, -152.0, 88.0), (6.8, -112.0, 116.0), (0.0, -84.0, 98.0), (0.0, -128.0, 86.0), (HALL, -33.0, 116.0), (HALL, 2.0, 114.0), (HALL, 38.0, 124.0), (PLATFORM, 20.0, 110.0),
        (PLATFORM, 57.0, 126.0), (0.0, -50.0, 112.0), (0.4, 131.0, 92.0), (1.4, 154.0, 60.0), (0.4, 106.0, 112.0), (0.4, 148.0, 122.0), (TABLE_TOP, 146.0, 82.0), (TABLE_TOP, 116.0, 100.0),
        # the drawers, the garage, the marble run
        (SOCKS, 122.0, -21.0), (SOCKS, 131.0, 24.0), (SOCKS, 110.0, -24.0), (F2, 126.0, -28.0), (F2, 125.0, 24.0), (F2, 144.0, 13.0), (BOX_TOP, 159.0, -106.0), (BOX_TOP, 124.0, -122.0),
        (0.0, 128.0, -64.0), (0.0, 114.0, -106.0), (0.0, 106.0, -92.0), (0.0, 156.0, -88.0),
        # under the floorboards
        (DEEP, -58.0, -83.0), (DEEP, -45.0, -65.0), (DEEP, -60.0, -46.0), (DEEP, -26.0, -30.0), (DEEP, -100.0, -37.0), (DEEP, 36.0, -26.0), (DEEP, 57.0, -30.0), (DEEP, 4.0, -37.0),
    )
    for level, x, z in hides:
        spots.mark("hide", level, x, z)
    # ---- where they look, and what everybody calls it
    searches = (
        (F0, -42.0, -87.0, "the kitchen"), (F0, 0.0, -84.0, "the hall"), (F0, 40.0, -90.0, "the library"), (F0, 84.0, -102.0, "the conservatory"), (F1, 88.0, -114.0, "the terrace"),
        (F1, -34.0, -88.0, "the ballroom"), (F1, -10.0, -79.0, "the gallery"), (F1, 40.0, -99.0, "the bathroom"), (F2, -46.0, -96.0, "the nursery"), (F2, 9.0, -90.0, "the sewing corner"),
        (F2, 46.0, -100.0, "the bedroom"), (F3, -30.0, -108.0, "the dolls' hospital"), (F3, 40.0, -106.0, "the box room"), (g, 0.0, -54.6, "the front garden"), (g, 0.0, -2.0, "between their knees"),
        (LAP + 1.5, -6.0, 32.0, "their lap"), (g, -45.0, 50.0, "the jigsaw"), (g, 63.0, 34.0, "the ruck in the rug"), (PALACE, -88.0, -99.0, "Block Street"), (PALACE, -118.0, -84.0, "the Block Palace"),
        (A3, -107.0, -108.0, "the top of the palace"), (0.0, -140.0, 18.0, "under the bed"), (BED_TOP, -138.0, 2.0, "on the bed"), (0.0, -110.0, 76.0, "the crayon forest"), (HALL, -20.0, 119.0, "the station"),
        (PLATFORM, 0.0, 114.0, "the platform"), (0.4, 131.0, 84.0, "under the tea table"), (TABLE_TOP, 128.0, 86.0, "the tea table"), (SOCKS, 121.0, -6.0, "the sock drawer"), (F2, 128.0, -8.0, "the pyjama drawer"),
        (0.0, 128.0, -82.0, "the garage"), (BOX_TOP, 142.0, -116.0, "the garage roof"), (0.0, 128.0, -52.0, "the marble run"), (DEEP, -46.0, -38.0, "the mouse's parlour"), (DEEP, 46.0, -38.0, "lost property"),
    )
    for level, x, z, name in searches:
        at = spots.mark("search", level, x, z, name=name)
        y = at[1] if at else level
        b.landmarks.append({"p": b.at(x, y, z), "name": name})
    # ---- rooms the hand can get at: how high feet are in them, and how it comes in
    hand = []
    inner = (HZF - 24.0, HZF - 9.0)
    for x0, x1, floor, name in ((W0, W1, F0, "the kitchen"), (M0, M1, F0, "the hall"), (E0, E1, F0, "the library"), (W0, W1, F1, "the ballroom"), (M0, M1, F1, "the gallery"),
                                (E0, E1, F1, "the bathroom"), (W0, W1, F2, "the nursery"), (M0, M1, F2, "the sewing corner"), (E0, E1, F2, "the bedroom"), (IX0, 13.6, F3, "the dolls' hospital"),
                                (14.4, IX1, F3, "the box room")):
        room(b, name, rect(x0, x1, IZ0, HZF), floor, floor + 9.0, ((x0 + x1) / 2.0, floor, -80.0))
        hand.append((name, rect(x0 + 8.0, x1 - 8.0, *inner), floor, "front"))
    for area, floor, up, name, reach in (
            (rect(-57.0, -10.0, -50.0, -25.0), g, 12.0, "the mirror pond", rect(-46.0, -16.0, -44.0, -30.0)), (rect(10.0, 57.0, -50.0, -25.0), g, 12.0, "the bandstand", rect(12.0, 50.0, -31.0, -27.0)),
            (rect(-13.0, 13.0, -22.0, 34.0), g, 18.0, "between their knees", rect(-8.0, 8.0, -18.0, -8.0)), (rect(-27.0, 27.0, 27.0, 47.0), LAP + 1.5, 10.0, "their lap", rect(-18.0, 18.0, 34.0, 40.0)),
            (rect(-74.0, -34.0, 36.0, 76.0), g, 12.0, "the jigsaw", rect(-50.0, -40.0, 46.0, 66.0)), (rect(-167.0, -112.0, -20.0, 34.0), BED_TOP, 12.0, "on the bed", rect(-140.0, -120.0, -14.0, 26.0)),
            (rect(112.0, 150.0, 70.0, 106.0), TABLE_TOP, 12.0, "the tea table", rect(118.0, 144.0, 76.0, 90.0)), (rect(117.6, 146.0, -36.0, 28.0), F2, 12.0, "the pyjama drawer", rect(124.0, 134.0, -28.0, 20.0))):
        x0, x1, z0, z1 = area
        room(b, name, area, floor, floor + up, ((x0 + x1) / 2.0, floor, (z0 + z1) / 2.0))
        hand.append((name, reach, floor, "top"))
    b.extra["hand"] = [{"n": name, "r": [round(r[0] + b.ox, 2), round(r[1] + b.ox, 2), round(r[2] + b.oz, 2), round(r[3] + b.oz, 2)], "y": floor, "in": way}
                       for name, r, floor, way in hand]
    b.extra["little"] = b.at(0.0, 34.0, 62.0)
    # ---- where spectators look from
    b.camera(0.0, 62.0, 40.0, 0.0, 22.0, -90.0)
    b.camera(-104.0, 44.0, 40.0, 10.0, 18.0, -50.0)
    b.camera(60.0, 40.0, -64.0, -14.0, 40.0, 60.0)
    b.camera(-86.0, 30.0, -40.0, -122.0, 16.0, -104.0)
    b.extra.update({"accent": PINK_DEEP, "twist": "hand", "pen_key": "pen", "round_seconds": 250.0})
    if spots.dropped:
        b.extra["dropped_spots"] = [list(d) for d in spots.dropped]


def build(b: ArenaArea) -> None:
    rng = random.Random(1951)
    s = Surfaces(b)
    _boards(b)
    _rug(b, s)
    _under(b, rng)
    _edge(b, rng)
    _nursery(b, rng)
    _shell(b)
    _stairs(b)
    _roof(b)
    _leaves(b)
    for make in (_kitchen, _hall, _library, _conservatory, _ballroom, _landing, _bathroom, _nursery_room, _sewing, _bedroom, _attic,
                 _little_one, _garden, _station, _tea, _garage, _marbles, _ruck):
        make(b)
    for make in (_jigsaw, _palace, _bed, _forest, _drawers):
        make(b, rng)
    _rigs(b)
    _meta(b)
    cat.finish(b, "button")
