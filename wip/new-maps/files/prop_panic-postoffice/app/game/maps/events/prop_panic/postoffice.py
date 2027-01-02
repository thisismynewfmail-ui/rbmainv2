"""The Dead Letter Office -- the palace of the post where every letter and
parcel nobody could deliver ends up, on a night of snow.  Its front is itself
a letter: an airmail envelope as big as a house, with a stamp, a postmark that
tells the time and an address window with the Postmaster General in it.
Inside, a tower of belts and stairs winds up through the Sorting Hall as two
spirals that never meet, giant pigeonholes climb the walls (ATLANTIS, THE
MOON, UNDER THE BED), and a flock of letters that would still like to be
delivered wheels under the glass roof.  Below it all the letters to the sea
have become one.

Plan (north is -z; the street is south)::

    z -104  the night van yard, a brazier, a snowman
    z  -64  +== the docks (5): three vans backed up, the canopy (17) ==+
    z  -50  +-----------+------- N gallery --------+-------------------+
            | telegraph |   giant    the SORTING   | the stamp press   |
            | (5) under |   pigeon-  HALL          | (5, two storeys)  |
    z  -18  | the       |   holes    +--------+    +-- z -14 ----------+
            | reading   |   (3 rows) | the    |    | customs (5) under |
            | room (17) |            | double |    | the stamp museum  |
            | canteen / |            | helix  |    | (17); the seekers'|
    z    7  | uniforms  |            +--------+    | pen: INSPECTORS   |
            | the stair |                          | (5)               |
    z   34  +-----------+------- S gallery --------+-------------------+
            | the counter hall (5); over it the forms department, the  |
            | Postmaster General and the night-shift dormitory (17)    |
    z   64  +------------ portico, steps, the street -------------------+
            the giant pillar box (you can post yourself)     the bakery
    x     -64         -36                  36                  64

    the attic (29): returned goods under a sky of lost umbrellas (west), the
    clock room behind the postmark (south), the snowy roofs and the pigeon
    loft (east)
    the basement (-7): the belts, the boiler room (west), suspicious parcels
    (east), the Mail Rail and its little train (north), and south of it the
    quay on the sea of letters (-13), its lighthouse and its paper boats

The twist is the delivery (app/game/worlds/area_rules/prop_panic/postoffice.py):
the great stamp comes down and one hider is DELIVER TO: somewhere else.
"""
from __future__ import annotations

import math
import random
from typing import Dict, List, Optional, Sequence, Tuple

from ..kit import ArenaArea, carve, flight, ground, letters, plate, rect, sign_decal, slab, wall_sign
from . import catalogue as cat
from . import furniture as fx
from .catalogue import B, C, K, M, R, S, place, stamp
from .grounds import Spots, flat, rail, rig, room, skirt_ring, wall_with
from .rooms import openings, pen_door

Rect = Tuple[float, float, float, float]
Hole = Tuple[float, float, float, float]

HALF = (98.0, 104.0)
SKY = {"top": "#141f58", "horizon": "#6d82cc", "sun": [0.36, 0.78, 0.52], "clouds": 0.42, "tint": "#aebcf0"}
AMBIENT = "#fff0d8"
GROUND = "#e6eefb"
FOG = 900.0

# ---------------------------------------------------------------- palette
CREAM, TILE, BONE = "#fff0d2", "#fff9ec", "#f0dcb0"
RED, RED_DK, RUBY = "#d8281f", "#9c1a18", "#7a1220"
BRASS, BRASS_DK, GOLD = "#dca437", "#a87a24", "#f2c84a"
INK, SLATE, IRON = "#20232c", "#3b4252", "#4a5160"
TEAL, TEAL_DK, MINT = "#17808a", "#0f5560", "#9ad8c0"
WALNUT, OAK, HONEY, WOOD_DK = "#6a3f24", "#a4703c", "#d09a54", "#46291a"
SNOW, SNOW_SH, ICE = "#f4f8ff", "#d5e1f6", "#b8d4f2"
NAVY, NIGHT, PLUM = "#1f3266", "#141c44", "#5a2450"
PAPER, PAPER_DK, STRING, TWINE = "#c9985c", "#a87a44", "#f6ead0", "#c8281e"
SOOT, BRICK, STONE, PAVING = "#2c2826", "#9a4a34", "#b9b2a4", "#9aa2b4"
LAMP, WARM, COLD, AMBER = "#ffe6ac", "#ffd27a", "#bfe0ff", "#ffb03a"
GLASS = "#a8cdf0"
BOARD = ("#14171f", "#ffd36a")             # every room's plate, and the hall's flap board

# ----------------------------------------------------------------- the plan
T, P, SL = 1.2, 0.8, 0.8                   # outer walls, partitions, floor slabs
V, BB, MM, UU, AA = -13.0, -7.0, 5.0, 17.0, 29.0
X0, X1, Z0, Z1 = -64.0, 64.0, -50.0, 64.0
IX0, IX1, IZ0, IZ1 = X0 + T, X1 - T, Z0 + T, Z1 - T
HX, HZ0, HZ1 = 36.0, IZ0, 33.6             # the hall's inner faces
WX, SZ = 36.4, 34.0                        # the lines the partitions round it stand on
CZ = -8.0                                  # the helix stands round (0, CZ)
Q = rect(-17.0, 17.0, CZ - 17.0, CZ + 17.0)
GAL_W, GAL_E, GAL_N, GAL_S = -24.0, 28.0, -40.8, 25.6      # the galleries' edges
VOID = rect(GAL_W, GAL_E, GAL_N, GAL_S)
STAIR = rect(IX0, -56.8, 12.6, 28.6)       # the west stair's well
QUAY_STAIR = rect(-36.0, -20.0, 34.4, 40.4)
TUBE = rect(-21.0, -15.0, 50.0, 56.0)        # the Postmaster General's express tube
PRESS = rect(42.0, IX1, IZ0, -14.8)        # the stamp press's upper half
SKYLIGHT = rect(45.0, 57.0, -40.0, -26.0)
CELLAR = [rect(-WX - 0.4, WX + 0.4, Z0, SZ + 0.4), rect(X0, -WX - 0.4, -26.8, SZ + 0.4),
          rect(WX + 0.4, X1, -14.8, 11.6), rect(-45.0, 45.0, SZ + 0.4, IZ1)]
SEA = rect(-44.2, 44.2, 45.0, 88.2)
PILLAR = rect(-34.0, -26.0, 75.0, 83.0)    # the hole under the giant pillar box
RAIL_DUG = rect(-67.0, 67.0, -76.0, Z0)
PEN = rect(WX + 0.4, IX1, 11.6, HZ1)
HEAD = 9.5                                 # a doorway's height


# ================================================== the things that belong to it
def _tag(text: str, aspect: float, bg: str = TILE, fg: str = INK) -> str:
    return sign_decal(text, bg, fg, aspect)


def _tower_of_forms() -> List[cat.Part]:
    out = []
    lean = ((0.0, 0.0), (0.1, -0.08), (0.2, 0.05), (0.08, 0.12), (-0.1, 0.02), (-0.2, -0.1), (-0.05, -0.02), (0.16, 0.1))
    tints = (TILE, "#f3c9c0", "#c8dcf0", TILE, "#f5e6a0", "#cfe8cc", TILE, "#f3c9c0")
    for i, ((dx, dz), c) in enumerate(zip(lean, tints)):
        out.append(B(dx, i * 0.62, dz, 1.5 - 0.02 * (i % 3), 0.62, 1.3 - 0.02 * (i % 2), c, dec="po_sheets", wrap=True))
    out.append(B(0.16, 4.96, 0.1, 0.5, 0.24, 0.5, RED))
    return out


cat.extend("postoffice", {
    # -------------------------------------------------- parcels, honest and otherwise
    "parcel": cat.thing("Parcel", (1.8, 1.4, 1.5), 40, [
        B(0.0, 0.0, 0.0, 1.74, 1.26, 1.44, PAPER, dec="xm_brownpaper", wrap=True),
        B(-0.3, 0.0, 0.0, 0.16, 1.31, 1.5, STRING), B(0.0, 0.0, 0.0, 1.8, 1.29, 0.16, STRING),
        B(-0.3, 1.31, 0.0, 0.5, 0.09, 0.3, TWINE), B(0.38, 0.35, 0.735, 0.7, 0.52, 0.03, TILE, dec="po_label"),
    ], speed=1.06, tags=["small"]),
    "parcel_long": cat.thing("Long parcel", (3.4, 1.2, 1.2), 50, [
        B(0.0, 0.0, 0.0, 3.34, 1.06, 1.14, PAPER_DK, dec="xm_brownpaper", wrap=True),
        B(-1.1, 0.0, 0.0, 0.16, 1.11, 1.2, STRING), B(1.1, 0.0, 0.0, 0.16, 1.11, 1.2, STRING),
        B(0.0, 0.0, 0.0, 3.4, 1.09, 0.14, STRING), B(0.0, 0.3, 0.585, 1.5, 0.5, 0.03, RED, dec=_tag("FRAGILE", 3.0, RED, TILE)),
        B(-1.1, 1.11, 0.0, 0.5, 0.09, 0.3, TWINE),
    ], tags=["small"]),
    "parcel_tall": cat.thing("Tall parcel", (1.8, 4.0, 1.7), 70, [
        B(0.0, 0.0, 0.0, 1.74, 3.9, 1.64, PAPER, dec="xm_brownpaper", wrap=True),
        B(0.0, 0.9, 0.0, 1.8, 0.16, 1.7, STRING), B(0.0, 2.9, 0.0, 1.8, 0.16, 1.7, STRING),
        B(0.0, 0.0, 0.0, 0.16, 3.95, 1.68, STRING), B(0.0, 1.25, 0.83, 1.1, 1.4, 0.03, TILE, dec="po_thisway"),
    ], speed=0.95, tags=["tall"]),
    "parcel_round": cat.thing("Round parcel", (2.0, 2.2, 2.0), 45, [
        S(0.0, 0.0, 0.0, 1.92, 1.86, 1.92, PAPER, dec="xm_brownpaper", wrap=True), C(0.0, 0.86, 0.0, 2.0, 0.14, 2.0, STRING),
        C(0.0, 1.72, 0.0, 0.36, 0.3, 0.36, STRING), B(0.0, 1.98, 0.0, 0.8, 0.2, 0.24, TWINE),
        B(0.0, 1.0, 0.9, 0.5, 0.4, 0.1, TILE, dec="po_label"),
    ], speed=1.08, tags=["small"]),
    "parcel_lamp": cat.thing("Parcel (not a lamp)", (1.9, 5.2, 1.9), 50, [
        C(0.0, 0.0, 0.0, 1.5, 0.4, 1.5, PAPER, dec="xm_brownpaper", wrap=True), C(0.0, 0.4, 0.0, 0.5, 3.1, 0.5, PAPER),
        C(0.0, 1.2, 0.0, 0.58, 0.12, 0.58, STRING), C(0.0, 2.6, 0.0, 0.58, 0.12, 0.58, STRING),
        M("sp_taper", 0.0, 3.4, 0.0, 1.84, 1.6, 1.84, PAPER, dec="xm_brownpaper", wrap=True), C(0.0, 3.6, 0.0, 1.9, 0.12, 1.9, STRING),
        B(0.0, 5.0, 0.0, 0.7, 0.18, 0.24, TWINE), B(0.0, 1.7, 0.3, 1.0, 0.6, 0.06, TILE, dec=_tag("NOT A LAMP", 1.7)),
    ], tags=["tall"]),
    "parcel_bent": cat.thing("Envelope (do not bend)", (2.6, 1.9, 1.0), 25, [
        B(-0.7, 0.0, -0.32, 1.2, 1.86, 0.24, "#e8d098"), B(0.7, 0.0, 0.32, 1.2, 1.86, 0.24, "#e8d098"),
        B(0.0, 0.0, 0.0, 0.22, 1.9, 0.9, "#d8bc7c"), B(0.7, 0.5, 0.455, 1.0, 0.8, 0.03, TILE, dec=_tag("DO NOT BEND", 1.25, "#e8d098", RED)),
        B(-0.7, 0.9, -0.185, 0.9, 0.6, 0.03, TILE, dec="po_label"),
    ], speed=1.12, tags=["small"]),
    "parcel_stack": cat.thing("Stack of parcels", (2.4, 3.4, 2.0), 75, [
        B(0.0, 0.0, 0.0, 2.34, 1.2, 1.94, PAPER_DK), B(0.4, 0.0, 0.0, 0.16, 1.23, 2.0, STRING), B(0.0, 0.0, 0.0, 2.4, 1.22, 0.14, STRING),
        B(-0.15, 1.24, 0.05, 1.8, 1.1, 1.6, PAPER), B(-0.5, 1.24, 0.05, 0.16, 1.13, 1.66, TWINE),
        B(0.12, 2.38, -0.05, 1.4, 0.9, 1.2, "#dcb478"), B(0.12, 2.38, -0.05, 0.14, 0.94, 1.24, STRING),
        B(-0.62, 0.35, 0.985, 0.8, 0.55, 0.03, TILE, dec="po_label"), B(0.4, 1.55, 0.86, 0.6, 0.45, 0.03, TILE, dec="po_label"),
    ], speed=0.95),
    "mail_crate": cat.thing("Crate of letters", (2.4, 1.6, 1.6), 50, [
        B(0.0, 0.0, 0.0, 2.36, 1.0, 1.56, HONEY, dec="planks", wrap=True), B(-1.14, 0.0, 0.0, 0.12, 1.1, 1.6, OAK),
        B(1.14, 0.0, 0.0, 0.12, 1.1, 1.6, OAK), B(-0.5, 0.9, 0.0, 0.7, 0.6, 1.2, TILE, dec="po_sheets", wrap=True),
        B(0.35, 0.9, 0.1, 0.8, 0.7, 1.0, "#f3c9c0", dec="po_sheets", wrap=True), B(0.0, 0.35, 0.79, 1.2, 0.4, 0.02, RED, dec=_tag("RETURNED", 3.0, RED, TILE)),
    ], speed=1.02),
    "mail_sack": cat.thing("Mail sack", (2.1, 2.9, 1.8), 55, [
        R(0.0, 0.0, 0.0, 2.1, 1.7, 1.8, "#cbb98e", dec="po_sack"), S(0.0, 1.0, 0.0, 1.8, 1.3, 1.5, "#c2b084"),
        C(0.0, 2.1, 0.0, 0.8, 0.2, 0.8, TWINE), K(0.0, 2.3, 0.0, 1.2, 0.5, 1.0, "#cbb98e"), B(0.2, 2.35, 0.15, 0.6, 0.5, 0.06, TILE),
    ], speed=1.02),
    "letter_bundle": cat.thing("Bundle of letters", (1.7, 1.1, 1.2), 20, [
        B(0.0, 0.0, 0.0, 1.6, 0.96, 1.1, TILE, dec="po_sheets", wrap=True), B(0.0, 0.0, 0.0, 0.18, 1.0, 1.14, RED), B(0.0, 0.0, 0.0, 1.64, 0.98, 0.16, RED),
        B(0.0, 1.0, 0.0, 0.7, 0.1, 0.3, RED),
    ], speed=1.15, tags=["small", "table"]),
    "big_letter": cat.thing("Letter to Santa", (2.4, 1.8, 0.8), 18, [
        B(0.0, 0.0, 0.0, 2.36, 1.7, 0.3, "#fff8ea", dec="po_santa"), B(0.0, 0.0, -0.2, 1.0, 0.3, 0.36, RED), B(0.0, 1.62, 0.0, 2.4, 0.14, 0.34, RED),
    ], speed=1.15, tags=["small"]),
    # -------------------------------------------------------- the office's own things
    "post_box": cat.thing("Post box", (2.3, 5.5, 2.3), 100, [
        C(0.0, 0.0, 0.0, 2.2, 0.7, 2.2, INK, m="metal"), C(0.0, 0.7, 0.0, 1.96, 3.5, 1.96, RED, m="metal"),
        C(0.0, 4.2, 0.0, 2.16, 0.25, 2.16, RED_DK, m="metal"), C(0.0, 4.45, 0.0, 2.3, 0.35, 2.3, RED, m="metal"),
        M("hemi", 0.0, 4.8, 0.0, 2.1, 0.65, 2.1, RED, m="metal"), B(0.0, 3.3, 0.96, 1.2, 0.26, 0.1, INK), B(0.0, 3.6, 0.96, 1.4, 0.14, 0.14, BRASS, m="metal"),
        B(0.0, 1.6, 0.97, 0.9, 1.3, 0.08, TILE, dec="po_plate"),
    ], speed=0.85, tags=["tall", "metal"]),
    "telegraph": cat.thing("Telegraph", (2.0, 1.5, 1.4), 35, [
        B(0.0, 0.0, 0.0, 2.0, 0.3, 1.4, WALNUT), B(0.5, 0.42, 0.15, 0.9, 0.1, 0.18, BRASS, m="metal"), B(0.35, 0.3, 0.15, 0.2, 0.12, 0.3, BRASS_DK, m="metal"),
        C(0.82, 0.52, 0.15, 0.34, 0.16, 0.34, INK), C(-0.62, 0.3, -0.35, 0.34, 0.8, 0.34, RED), C(-0.2, 0.3, -0.35, 0.34, 0.8, 0.34, RED),
        M("disc", -0.4, 0.5, 0.36, 0.95, 0.95, 0.14, TILE), B(0.1, 0.3, 0.5, 0.9, 0.06, 0.16, TILE), C(-0.4, 0.92, 0.4, 0.16, 0.14, 0.42, BRASS),
    ], speed=1.1, tags=["small", "table"]),
    "date_stamp": cat.thing("Rubber stamp", (1.2, 2.2, 1.1), 25, [
        B(0.0, 0.0, 0.0, 1.2, 0.24, 1.0, RUBY), B(0.0, 0.24, 0.0, 1.1, 0.4, 0.9, BRASS, m="metal"), C(0.0, 0.64, 0.0, 0.36, 0.7, 0.36, WALNUT),
        S(0.0, 1.2, 0.0, 1.0, 1.0, 1.0, RED_DK),
    ], speed=1.12, tags=["small", "table"]),
    "ink_pad": cat.thing("Ink pad", (1.8, 1.0, 1.5), 20, [
        B(0.0, 0.0, 0.1, 1.8, 0.4, 1.3, INK, m="metal"), B(0.0, 0.4, 0.1, 1.5, 0.14, 1.0, "#c01c2c"), B(0.0, 0.4, -0.62, 1.8, 0.6, 0.14, INK, m="metal"),
    ], speed=1.15, tags=["small", "table"]),
    "letter_scales": cat.thing("Letter scales", (2.3, 2.1, 1.1), 35, [
        B(0.0, 0.0, 0.0, 2.0, 0.26, 1.1, WALNUT), C(0.0, 0.26, 0.0, 0.2, 1.5, 0.2, BRASS, m="metal"), B(0.0, 1.76, 0.0, 1.9, 0.12, 0.18, BRASS, m="metal"),
        S(0.0, 1.86, 0.0, 0.24, 0.24, 0.24, BRASS, m="metal"), C(-0.8, 1.0, 0.0, 0.7, 0.08, 0.7, BRASS, m="metal"), B(-0.8, 1.08, 0.0, 0.06, 0.68, 0.06, BRASS_DK),
        C(0.8, 0.7, 0.0, 0.7, 0.08, 0.7, BRASS, m="metal"), B(0.8, 0.78, 0.0, 0.06, 0.98, 0.06, BRASS_DK), C(0.8, 0.78, 0.2, 0.3, 0.34, 0.24, INK, m="metal"),
        B(-0.8, 1.08, 0.2, 0.5, 0.06, 0.24, TILE),
    ], speed=1.08, tags=["small", "table", "metal"]),
    "tube_canister": cat.thing("Tube canister", (1.0, 2.6, 1.0), 25, [
        C(0.0, 0.0, 0.0, 1.0, 0.34, 1.0, BRASS, m="metal"), C(0.0, 0.34, 0.0, 0.8, 1.8, 0.8, GLASS, m="glass", a=0.5), C(0.0, 0.4, 0.0, 0.42, 1.6, 0.42, TILE),
        C(0.0, 2.14, 0.0, 1.0, 0.34, 1.0, BRASS, m="metal"), C(0.0, 2.48, 0.0, 0.5, 0.1, 0.5, INK),
    ], speed=1.12, tags=["small", "metal"]),
    "string_ball": cat.thing("Ball of string", (1.6, 1.5, 1.6), 25, [
        S(0.0, 0.0, 0.0, 1.5, 1.45, 1.5, "#dcb478", dec="ea_twine", wrap=True), B(0.6, 0.0, 0.5, 0.36, 0.08, 0.1, "#dcb478"),
    ], speed=1.15, tags=["small", "table"]),
    "glue_pot": cat.thing("Pot of glue", (1.2, 2.0, 1.2), 22, [
        C(0.0, 0.0, 0.0, 1.1, 1.1, 1.1, TEAL), C(0.0, 1.1, 0.0, 1.2, 0.14, 1.2, INK), C(0.0, 1.24, 0.0, 0.8, 0.06, 0.8, TILE),
        C(0.2, 1.24, 0.1, 0.14, 0.7, 0.14, OAK), B(0.0, 0.35, 0.53, 0.7, 0.42, 0.1, TILE, dec=_tag("GLUE", 1.7)),
    ], speed=1.12, tags=["small", "table"]),
    "in_tray": cat.thing("In-tray", (2.0, 1.4, 1.5), 28, [
        B(0.0, 0.0, 0.0, 2.0, 0.12, 1.5, WALNUT), B(-0.94, 0.12, 0.0, 0.12, 0.5, 1.5, WALNUT), B(0.94, 0.12, 0.0, 0.12, 0.5, 1.5, WALNUT), B(0.0, 0.12, -0.69, 1.76, 0.5, 0.12, WALNUT),
        B(0.0, 0.12, 0.06, 1.5, 0.9, 1.2, TILE, dec="po_sheets", wrap=True), B(0.1, 1.02, 0.0, 1.3, 0.2, 1.1, "#f5e6a0"), B(0.0, 1.22, 0.1, 0.5, 0.14, 0.4, RED),
    ], speed=1.12, tags=["small", "table"]),
    "counter_bell": cat.thing("Counter bell", (1.1, 1.0, 1.1), 15, [
        C(0.0, 0.0, 0.0, 1.1, 0.2, 1.1, INK), M("hemi", 0.0, 0.2, 0.0, 0.96, 0.54, 0.96, BRASS, m="metal"), C(0.0, 0.74, 0.0, 0.2, 0.2, 0.2, GOLD, m="metal"),
    ], speed=1.18, tags=["small", "table", "metal"]),
    "closed_sign": cat.thing("Position closed", (1.8, 1.4, 0.8), 18, [
        B(0.0, 0.0, 0.0, 1.8, 0.2, 0.8, WALNUT), B(0.0, 0.2, 0.0, 1.7, 1.15, 0.16, INK), B(0.0, 0.26, 0.095, 1.56, 1.02, 0.03, INK, dec=_tag("POSITION CLOSED", 1.5, *BOARD)),
    ], speed=1.15, tags=["small", "table"]),
    "telephone": cat.thing("Telephone", (1.2, 2.0, 1.1), 28, [
        C(0.0, 0.0, 0.0, 1.0, 0.24, 1.0, INK), C(0.0, 0.24, 0.0, 0.24, 1.2, 0.24, INK), S(0.0, 1.35, 0.0, 0.5, 0.5, 0.5, INK), C(0.0, 1.5, 0.3, 0.44, 0.34, 0.3, BRASS, m="metal"),
        C(0.42, 0.5, 0.0, 0.24, 0.8, 0.24, INK), C(0.42, 1.3, 0.0, 0.36, 0.2, 0.36, BRASS, m="metal"), B(0.22, 0.9, 0.0, 0.3, 0.08, 0.08, BRASS),
    ], speed=1.12, tags=["small", "table"]),
    "sorter_stool": cat.thing("Sorter's stool", (1.6, 2.8, 1.6), 45, [
        C(0.0, 0.0, 0.0, 1.5, 0.16, 1.5, INK, m="metal"), C(0.0, 0.16, 0.0, 0.3, 2.1, 0.3, "#b8bcc6", m="metal"), C(0.0, 0.9, 0.0, 1.0, 0.1, 1.0, BRASS, m="metal"),
        C(0.0, 2.26, 0.0, 1.6, 0.2, 1.6, BRASS, m="metal"), C(0.0, 2.46, 0.0, 1.5, 0.34, 1.5, RED),
    ], speed=1.05, tags=["sit"]),
    "ticket_machine": cat.thing("Queue ticket machine", (1.5, 4.2, 1.3), 45, [
        B(0.0, 0.0, 0.0, 1.5, 0.3, 1.3, INK), B(0.0, 0.3, 0.0, 0.5, 2.0, 0.5, BRASS, m="metal"), B(0.0, 2.3, 0.0, 1.4, 1.7, 1.0, RED), B(0.0, 4.0, 0.0, 1.5, 0.2, 1.1, INK),
        B(0.0, 3.05, 0.52, 1.1, 0.7, 0.04, TILE, dec=_tag("TAKE A NUMBER", 1.6)), B(0.0, 2.6, 0.53, 0.6, 0.1, 0.06, INK), B(0.0, 2.2, 0.56, 0.44, 0.42, 0.04, TILE, dec=_tag("000001", 1.05)),
    ], tags=["tall"]),
    "complaints_box": cat.thing("Complaints box", (1.8, 3.4, 1.5), 45, [
        B(0.0, 0.0, 0.0, 1.8, 1.4, 1.5, SLATE), B(0.0, 0.2, 0.0, 1.5, 1.24, 1.4, TILE, dec="po_shreds", wrap=True), B(0.0, 1.44, 0.0, 1.6, 0.16, 1.3, INK),
        B(0.0, 1.6, 0.0, 1.5, 1.6, 1.2, RED), B(0.0, 3.2, 0.0, 1.6, 0.2, 1.3, RED_DK), B(0.0, 2.7, 0.61, 0.9, 0.14, 0.06, INK), B(0.0, 1.9, 0.61, 1.3, 0.55, 0.04, TILE, dec=_tag("COMPLAINTS", 2.4)),
    ], tags=["tall"]),
    "form_tower": cat.thing("Leaning tower of forms", (2.0, 5.3, 1.7), 40, _tower_of_forms(), speed=0.98, tags=["tall"]),
    "wanted_board": cat.thing("Wanted poster", (3.0, 5.0, 1.0), 60, [
        B(-1.32, 0.0, 0.0, 0.24, 5.0, 0.24, WALNUT), B(1.32, 0.0, 0.0, 0.24, 5.0, 0.24, WALNUT), B(-1.32, 0.0, 0.0, 0.3, 0.2, 1.0, WOOD_DK), B(1.32, 0.0, 0.0, 0.3, 0.2, 1.0, WOOD_DK),
        B(0.0, 1.3, 0.0, 2.4, 3.5, 0.18, OAK), B(0.0, 1.5, 0.11, 2.1, 3.1, 0.04, TILE, dec="po_wanted"),
    ], tags=["tall"]),
    "mail_trolley": cat.thing("Mail trolley", (2.4, 4.0, 3.4), 85, [
        B(0.0, 0.6, 0.0, 2.2, 0.2, 3.3, IRON, m="metal"), B(0.0, 0.8, 0.12, 2.2, 1.7, 3.0, "#b98f54", dec="wicker", wrap=True), B(0.0, 2.5, 0.12, 2.3, 0.14, 3.1, OAK),
        R(-0.45, 2.3, 0.7, 1.1, 1.0, 1.3, "#cbb98e"), R(0.45, 2.3, -0.4, 1.1, 1.2, 1.4, "#c2b084"),
        B(-1.0, 0.8, -1.6, 0.12, 3.1, 0.12, BRASS, m="metal"), B(1.0, 0.8, -1.6, 0.12, 3.1, 0.12, BRASS, m="metal"), B(0.0, 3.86, -1.6, 2.2, 0.14, 0.16, BRASS, m="metal"),
        M("disc", -1.0, 0.0, 1.2, 0.8, 0.8, 0.16, INK, turn=1), M("disc", 1.0, 0.0, 1.2, 0.8, 0.8, 0.16, INK, turn=1),
        M("disc", -1.0, 0.0, -1.2, 0.8, 0.8, 0.16, INK, turn=1), M("disc", 1.0, 0.0, -1.2, 0.8, 0.8, 0.16, INK, turn=1),
    ], speed=0.95),
    "bicycle": cat.thing("Postie's bicycle", (1.4, 3.6, 3.6), 70, [
        M("disc", 0.0, 0.0, 1.0, 1.6, 1.6, 0.14, INK, turn=1), M("disc", 0.0, 0.0, -1.0, 1.6, 1.6, 0.14, INK, turn=1),
        M("disc", 0.0, 0.2, 1.0, 1.2, 1.2, 0.18, "#c8d0dc", turn=1), M("disc", 0.0, 0.2, -1.0, 1.2, 1.2, 0.18, "#c8d0dc", turn=1),
        B(0.0, 1.5, 0.0, 0.2, 0.2, 2.0, RED), B(0.0, 0.8, -0.3, 0.2, 1.8, 0.2, RED), B(0.0, 0.8, 0.95, 0.22, 2.3, 0.22, RED), B(0.0, 2.6, -0.35, 0.5, 0.24, 0.9, WALNUT),
        B(0.0, 3.1, 0.85, 1.4, 0.14, 0.16, "#c8d0dc", m="metal"), B(0.0, 2.1, 1.38, 1.1, 0.8, 0.8, "#b98f54", dec="wicker", wrap=True), B(0.0, 2.8, 1.38, 0.8, 0.4, 0.5, TILE),
        B(0.0, 1.62, -1.35, 1.2, 0.9, 0.7, RED_DK), B(0.0, 3.3, 0.85, 0.3, 0.3, 0.3, BRASS, m="metal"),
    ], tags=["metal"]),
    "postie_cap": cat.thing("Postie's cap", (1.7, 1.0, 1.8), 18, [
        C(0.0, 0.0, -0.08, 1.4, 0.4, 1.4, NAVY), C(0.0, 0.36, -0.08, 1.46, 0.16, 1.46, RED), C(0.0, 0.52, -0.08, 1.7, 0.34, 1.6, NAVY), B(0.0, 0.0, 0.68, 1.1, 0.12, 0.42, INK),
        B(0.0, 0.3, 0.66, 0.4, 0.42, 0.08, BRASS, m="metal"), C(0.0, 0.86, -0.08, 0.2, 0.1, 0.2, RED),
    ], speed=1.15, tags=["small"]),
    "uniform": cat.thing("Postie's uniform", (2.4, 5.8, 1.5), 60, [
        C(0.0, 0.0, 0.0, 1.5, 0.2, 1.5, INK, m="metal"), C(0.0, 0.2, 0.0, 0.24, 2.2, 0.24, BRASS, m="metal"), B(0.0, 2.2, 0.0, 1.7, 2.3, 1.0, NAVY), B(-1.0, 2.3, 0.0, 0.4, 2.1, 0.8, NAVY),
        B(1.0, 2.3, 0.0, 0.4, 2.1, 0.8, NAVY), B(0.0, 2.3, 0.51, 0.1, 2.0, 0.04, RED), B(-0.4, 3.6, 0.52, 0.3, 0.3, 0.06, BRASS, m="metal"), B(0.0, 2.7, 0.0, 1.74, 0.24, 1.06, INK),
        C(0.0, 4.5, 0.0, 0.4, 0.4, 0.4, BONE), C(0.0, 4.9, 0.0, 1.2, 0.3, 1.2, NAVY), C(0.0, 5.2, 0.0, 1.5, 0.3, 1.4, NAVY), B(0.0, 4.9, 0.62, 0.9, 0.1, 0.26, INK), B(0.7, 2.0, 0.46, 0.8, 0.9, 0.3, "#8a5a34"),
    ], tags=["tall"]),
    "pigeon_basket": cat.thing("Pigeon basket", (2.5, 2.2, 1.7), 45, [
        B(0.0, 0.0, 0.0, 2.5, 1.3, 1.7, "#b98f54", dec="wicker", wrap=True), B(0.0, 1.3, -0.3, 2.5, 0.12, 1.1, OAK), B(0.0, 1.42, -0.3, 0.8, 0.2, 0.2, WALNUT),
        B(0.55, 1.3, 0.5, 0.5, 0.6, 0.5, "#8890a8"), B(0.55, 1.3, 0.5, 0.56, 0.2, 0.56, TEAL), B(0.55, 1.56, 0.79, 0.14, 0.12, 0.1, AMBER), B(0.33, 1.66, 0.76, 0.06, 0.1, 0.04, INK), B(0.77, 1.66, 0.76, 0.06, 0.1, 0.04, INK),
        B(-0.5, 0.35, 0.835, 1.0, 0.5, 0.03, TILE, dec=_tag("LIVE POST", 2.0)),
    ], speed=1.02),
    "tea_urn": cat.thing("Tea urn", (1.8, 2.9, 1.8), 45, [
        C(0.0, 0.0, 0.0, 1.4, 0.24, 1.4, INK), C(0.0, 0.24, 0.0, 1.6, 1.7, 1.6, "#c4ccd8", m="metal"), C(0.0, 0.7, 0.0, 1.68, 0.12, 1.68, BRASS, m="metal"), M("hemi", 0.0, 1.94, 0.0, 1.6, 0.56, 1.6, "#c4ccd8", m="metal"),
        S(0.0, 2.48, 0.0, 0.36, 0.36, 0.36, INK), B(0.0, 0.42, 0.8, 0.2, 0.3, 0.2, BRASS, m="metal"), B(-0.84, 1.2, 0.0, 0.12, 0.5, 0.4, INK), B(0.84, 1.2, 0.0, 0.12, 0.5, 0.4, INK),
    ], tags=["metal", "table"]),
    "alarm_clock": cat.thing("Alarm clock", (1.5, 1.8, 0.9), 22, [
        B(-0.4, 0.0, 0.0, 0.16, 0.3, 0.5, INK), B(0.4, 0.0, 0.0, 0.16, 0.3, 0.5, INK), M("disc", 0.0, 0.16, 0.0, 1.4, 1.3, 0.7, RED), M("disc", 0.0, 0.3, 0.36, 1.12, 1.04, 0.1, TILE, dec="clockface"),
        S(-0.42, 1.34, 0.0, 0.5, 0.4, 0.5, BRASS, m="metal"), S(0.42, 1.34, 0.0, 0.5, 0.4, 0.5, BRASS, m="metal"), B(0.0, 1.4, 0.0, 0.12, 0.34, 0.12, INK),
    ], speed=1.15, tags=["small", "table", "metal"]),
    "reading_glass": cat.thing("Reading glass", (1.8, 3.4, 1.4), 35, [
        C(0.0, 0.0, 0.0, 1.4, 0.24, 1.4, BRASS_DK, m="metal"), C(0.0, 0.24, 0.0, 0.24, 1.5, 0.24, BRASS, m="metal"), M("disc", 0.0, 1.6, 0.0, 1.8, 1.8, 0.24, BRASS, m="metal"),
        M("disc", 0.0, 1.8, 0.05, 1.4, 1.4, 0.24, "#d8f0ff", m="glass"), B(0.0, 1.5, 0.0, 0.5, 0.2, 0.4, INK),
    ], tags=["table"]),
    # ------------------------------------------------------- confiscated, returned, lost
    "stuffed_penguin": cat.thing("Stuffed penguin", (1.9, 3.1, 1.6), 50, [
        B(0.0, 0.0, 0.0, 1.8, 0.4, 1.5, WALNUT), B(0.0, 0.52, 0.0, 1.2, 1.7, 0.9, INK), B(0.0, 0.58, 0.32, 0.9, 1.4, 0.36, SNOW), B(0.0, 2.22, 0.02, 0.9, 0.72, 0.8, INK), B(0.0, 2.34, 0.46, 0.26, 0.18, 0.26, AMBER),
        B(-0.24, 2.56, 0.42, 0.14, 0.16, 0.05, SNOW), B(0.24, 2.56, 0.42, 0.14, 0.16, 0.05, SNOW), B(-0.68, 0.9, 0.0, 0.16, 1.2, 0.5, INK), B(0.68, 0.9, 0.0, 0.16, 1.2, 0.5, INK),
        B(-0.3, 0.4, 0.2, 0.44, 0.14, 0.7, AMBER), B(0.3, 0.4, 0.2, 0.44, 0.14, 0.7, AMBER), B(0.0, 0.08, 0.76, 1.2, 0.26, 0.04, BRASS, dec=_tag("SEIZED", 4.2, BRASS, INK)),
    ], tags=["plush"]),
    "lute": cat.thing("Confiscated lute", (1.7, 3.9, 1.1), 30, [
        B(0.0, 0.0, 0.0, 1.0, 0.3, 1.0, WALNUT), S(0.0, 0.3, 0.0, 1.7, 1.9, 0.9, HONEY), B(0.0, 1.9, 0.2, 0.3, 1.6, 0.2, WALNUT), B(0.0, 3.4, 0.1, 0.6, 0.46, 0.24, WOOD_DK),
        C(0.0, 1.15, 0.42, 0.5, 0.5, 0.1, INK), B(0.0, 0.9, 0.47, 0.2, 2.4, 0.04, STRING),
    ], speed=1.08),
    "idol": cat.thing("Cursed idol", (1.6, 2.9, 1.4), 55, [
        B(0.0, 0.0, 0.0, 1.6, 0.4, 1.4, SOOT), B(0.0, 0.4, 0.0, 1.2, 1.2, 1.0, "#3f8a6a"), B(0.0, 1.6, 0.0, 1.4, 1.0, 1.2, "#3f8a6a"), B(0.0, 2.6, 0.0, 1.0, 0.3, 0.8, GOLD, m="metal"),
        B(-0.36, 2.05, 0.61, 0.34, 0.24, 0.06, "#ff4a3a", m="neon"), B(0.36, 2.05, 0.61, 0.34, 0.24, 0.06, "#ff4a3a", m="neon"), B(0.0, 1.7, 0.61, 0.8, 0.2, 0.06, TILE), B(0.0, 0.8, 0.53, 0.6, 0.5, 0.06, GOLD, m="metal"),
    ], speed=0.98),
    "cello_case": cat.thing("Cello case", (2.3, 5.7, 1.5), 85, [
        R(0.0, 0.0, 0.0, 2.3, 2.5, 1.4, SOOT), R(0.0, 2.1, 0.0, 1.5, 1.0, 1.2, SOOT), R(0.0, 2.8, 0.0, 1.9, 1.5, 1.3, SOOT), B(0.0, 4.1, 0.0, 0.8, 1.6, 0.9, SOOT),
        B(0.5, 1.3, 0.72, 0.7, 0.5, 0.05, RED, dec=_tag("OOPS", 1.4, RED, TILE)), B(-0.5, 0.6, 0.72, 0.7, 0.6, 0.05, TILE, dec="po_label"), B(0.0, 3.2, 0.67, 0.5, 0.2, 0.06, BRASS, m="metal"),
    ], speed=0.9, tags=["tall"]),
    "message_bottle": cat.thing("Message in a bottle", (1.0, 2.5, 1.0), 15, [
        C(0.0, 0.0, 0.0, 1.0, 1.5, 1.0, "#6ac8a8", m="glass", a=0.55), M("hemi", 0.0, 1.5, 0.0, 1.0, 0.4, 1.0, "#6ac8a8", m="glass", a=0.55), C(0.0, 1.8, 0.0, 0.36, 0.44, 0.36, "#6ac8a8", m="glass", a=0.7),
        C(0.0, 2.2, 0.0, 0.32, 0.3, 0.32, OAK), C(0.0, 0.2, 0.0, 0.4, 1.2, 0.4, TILE), C(0.0, 0.7, 0.0, 0.46, 0.14, 0.46, RED),
    ], speed=1.15, tags=["small"]),
    "rubber_plant": cat.thing("Rubber plant", (2.2, 4.6, 2.2), 50, [
        C(0.0, 0.0, 0.0, 1.5, 1.2, 1.5, TEAL), C(0.0, 1.2, 0.0, 1.6, 0.16, 1.6, BRASS, m="metal"), C(0.0, 1.36, 0.0, 0.2, 3.0, 0.2, "#6a5a34"),
        R(-0.6, 1.9, 0.1, 1.0, 0.24, 0.6, "#2f8a48"), R(0.6, 2.2, -0.1, 1.0, 0.24, 0.6, "#3aa058"), R(0.1, 2.6, 0.6, 0.6, 0.24, 1.0, "#2f8a48"), R(-0.1, 2.9, -0.6, 0.6, 0.24, 1.0, "#3aa058"),
        R(-0.55, 3.3, 0.0, 0.9, 0.22, 0.56, "#2f8a48"), R(0.5, 3.7, 0.1, 0.8, 0.22, 0.5, "#3aa058"), R(0.0, 4.3, 0.0, 0.5, 0.3, 0.5, "#4ab868"),
    ], tags=["plant", "tall"]),
    "snow_shovel": cat.thing("Snow shovel", (1.8, 4.8, 1.6), 35, [
        R(0.0, 0.0, 0.0, 1.8, 0.7, 1.6, SNOW), B(0.0, 0.4, 0.0, 1.3, 1.1, 0.16, "#7a8698", m="metal"), B(0.0, 1.4, 0.0, 0.22, 2.9, 0.22, OAK), B(0.0, 4.3, 0.0, 0.9, 0.22, 0.24, RED), B(-0.36, 4.52, 0.0, 0.18, 0.22, 0.2, RED), B(0.36, 4.52, 0.0, 0.18, 0.22, 0.2, RED),
    ], tags=["tall"]),
    "snowman": cat.thing("Snowman postie", (2.4, 5.0, 2.4), 50, [
        S(0.0, 0.0, 0.0, 2.4, 2.2, 2.4, SNOW), S(0.0, 1.7, 0.0, 1.8, 1.6, 1.8, SNOW), S(0.0, 2.9, 0.0, 1.3, 1.2, 1.3, SNOW), B(0.0, 3.4, 0.74, 0.16, 0.16, 0.5, "#f08a2a"),
        S(-0.24, 3.6, 0.52, 0.18, 0.18, 0.14, INK), S(0.24, 3.6, 0.52, 0.18, 0.18, 0.14, INK), C(0.0, 2.8, 0.0, 1.2, 0.3, 1.2, RED), C(0.0, 3.95, 0.0, 1.16, 0.34, 1.16, NAVY), C(0.0, 4.29, 0.0, 1.5, 0.36, 1.4, NAVY),
        B(0.0, 3.95, 0.66, 0.8, 0.1, 0.4, INK), B(0.62, 2.0, 0.72, 0.9, 0.8, 0.4, "#8a5a34"), C(0.0, 4.65, 0.0, 1.4, 0.24, 1.3, SNOW),
    ], speed=0.95, tags=["tall"]),
    "bread_tray": cat.thing("Tray of loaves", (2.4, 1.5, 1.7), 35, [
        B(0.0, 0.0, 0.0, 2.4, 0.2, 1.7, HONEY), B(-1.14, 0.2, 0.0, 0.12, 0.3, 1.7, OAK), B(1.14, 0.2, 0.0, 0.12, 0.3, 1.7, OAK), R(-0.6, 0.2, 0.0, 0.8, 0.8, 1.4, "#c8803a"), R(0.25, 0.2, 0.0, 0.8, 0.9, 1.4, "#d8954a"),
        R(-0.15, 0.96, 0.0, 0.9, 0.54, 1.2, "#c8803a"),
    ], speed=1.05, tags=["small"]),
})


# ================================================================ the tools
def bx(b, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, c: str, **kw):
    """A box by its bounds."""
    return b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0], [x1 - x0, y1 - y0, z1 - z0], c, **kw)


def turned(b, x: float, y: float, z: float, w: float, h: float, d: float, c: str, facing: str, **kw):
    """A box drawn facing ``z+`` and turned to face another way (for what is
    printed on it)."""
    turn = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}[facing]
    return b.box([x, y, z], [w, h, d], c, r=[0.0, turn, 0.0], **kw)


def cover(b, area: Rect, y: float, c: str, h: float = 0.04, low: float = 0.0, studs: bool = True, **kw) -> None:
    """Paint on a floor, as far as feet are concerned."""
    x0, x1, z0, z1 = area
    if x1 - x0 > 1e-3 and z1 - z0 > 1e-3:
        bx(b, x0, x1, y + low, y + h, z0, z1, c, collide=False, studs=studs, **kw)


def checker(b, area: Rect, y: float, c1: str, c2: str, size: float = 4.0, holes: Sequence[Rect] = (), border: str = "",
            band: float = 1.6) -> None:
    """A studded floor in two colours on the slab whose top is ``y``: one
    cover, every other square laid over it, and a border."""
    x0, x1, z0, z1 = area
    holes = list(holes)
    for piece in carve(area, holes):
        cover(b, piece, y, border or c1)
    if border:
        x0, x1, z0, z1 = x0 + band, x1 - band, z0 + band, z1 - band
        for piece in carve(rect(x0, x1, z0, z1), holes):
            cover(b, piece, y, c1, 0.1, 0.04)
    nx, nz = max(1, round((x1 - x0) / size)), max(1, round((z1 - z0) / size))
    for i in range(nx):
        for j in range(nz):
            if (i + j) % 2:
                tile = rect(x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx, z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz)
                for piece in carve(tile, holes):
                    cover(b, piece, y, c2, 0.16, 0.06)


class House:
    """The walls of the place and what is cut out of them: every wall goes
    in through here, so a room's paint, panelling and skirting can be laid
    round its doors and windows without naming them twice."""

    def __init__(self, b: ArenaArea):
        self.b = b
        self.cut: Dict[str, List[Tuple[float, Hole]]] = {"x": [], "z": []}

    def wall(self, axis: str, at: float, t: float, lo: float, hi: float, y0: float, y1: float, colour: str,
             doors: Sequence[Sequence[float]] = (), windows: Sequence[Hole] = (), frame: str = BRASS, out: int = 1,
             glass_colour: str = GLASS, **kw) -> None:
        """A wall; a door is (start, end) from the wall's foot, or (start,
        end, bottom, top)."""
        doors = [(d[0], d[1], y0, y0 + HEAD) if len(d) == 2 else tuple(d) for d in doors]
        wall_with(self.b, axis, at, t, lo, hi, y0, y1, colour, doors, windows, frame=frame, out=out,
                  glass_colour=glass_colour, **kw)
        self.cut[axis] += [(at, h) for h in list(doors) + list(windows)]

    def holes(self, axis: str, face: float, lo: float, hi: float, y0: float, y1: float) -> List[Hole]:
        out = []
        for at, (a, c, ya, yb) in self.cut[axis]:
            if abs(at - face) < 0.9 and c > lo and a < hi and yb > y0 and ya < y1:
                out.append((a - 0.5, c + 0.5, ya - (0.5 if ya > y0 + 0.5 else 5.0), yb + 0.5))
        return out

    def dress(self, inner: Rect, y0: float, y1: float, colour: str, dado: str = "", line: str = BRASS, foot: str = INK,
              crown: str = "", dado_h: float = 3.4, sides: Sequence[str] = ("x-", "x+", "z-", "z+")) -> None:
        """A room's walls: paint, a dado under a line, a skirting and a
        crown -- each a hair proud of the last and none of them solid."""
        x0, x1, z0, z1 = inner
        coats = [(y0 + (dado_h if dado else 0.0), y1 - (0.7 if crown else 0.0), colour, 0.05)]
        if dado:
            coats += [(y0, y0 + dado_h, dado, 0.06), (y0 + dado_h - 0.1, y0 + dado_h + 0.16, line, 0.14)]
        if foot:
            coats.append((y0 + 0.02, y0 + 0.6, foot, 0.12))
        if crown:
            coats.append((y1 - 0.7, y1, crown, 0.12))
        for ya, yb, c, p in coats:
            for side in sides:
                axis, face, facing = {"x-": ("z", x0, 1), "x+": ("z", x1, -1), "z-": ("x", z0, 1), "z+": ("x", z1, -1)}[side]
                lo, hi = (z0, z1) if axis == "z" else (x0 + (p if "x-" in sides else 0.0), x1 - (p if "x+" in sides else 0.0))
                cut = [(a, e, max(ya, low), min(yb, top)) for a, e, low, top in self.holes(axis, face, lo, hi, y0, y1)
                       if low < yb and top > ya]
                openings(self.b, axis, face + facing * p / 2.0, p, lo, hi, ya, yb, c, cut, collide=False)


def glow(b, axis: str, at: float, out: int, holes: Sequence[Hole], decal: str = "po_window", alpha_c: str = WARM) -> None:
    """A lit window as the street sees it: a print that shows only from
    outside, so whoever is inside still looks out at the snow."""
    facing = {("x", 1): "z+", ("x", -1): "z-", ("z", 1): "x+", ("z", -1): "x-"}[(axis, out)]
    for a, c, sill, top in holes:
        mid = ((a + c) / 2.0, (sill + top) / 2.0)
        x, z = (mid[0], at) if axis == "x" else (at, mid[0])
        turned(b, x, mid[1], z, c - a, top - sill, 0.1, alpha_c, facing, material="neon", alpha=-1.0, collide=False, decal=decal)


def balus(b, axis: str, at: float, lo: float, hi: float, y: float, posts: bool = True, h: float = 2.9) -> None:
    """A balustrade: clear glass under a brass rail, brass posts at the ends."""
    if hi - lo < 0.3:
        return

    def piece(u0, u1, ya, yb, t, c, **kw):
        if axis == "x":
            bx(b, u0, u1, ya, yb, at - t / 2.0, at + t / 2.0, c, **kw)
        else:
            bx(b, at - t / 2.0, at + t / 2.0, ya, yb, u0, u1, c, **kw)
    piece(lo, hi, y, y + h - 0.35, 0.2, "#cfe8ff", material="glass", alpha=0.3)
    piece(lo, hi, y + h - 0.35, y + h, 0.44, BRASS, material="metal")
    if posts:
        n = max(1, int((hi - lo) // 14.0))
        for k in range(n + 1):
            u = min(hi - 0.25, max(lo + 0.25, lo + (hi - lo) * k / n))
            piece(u - 0.25, u + 0.25, y, y + h + 0.15, 0.56, BRASS, material="metal")


def column(b, x: float, z: float, y0: float, y1: float, w: float = 2.0, c: str = CREAM, foot: str = INK) -> None:
    """A square column, stepped at the foot and the head the way the thirties
    liked them, with a brass line down each face."""
    bx(b, x - w / 2 - 0.35, x + w / 2 + 0.35, y0, y0 + 1.0, z - w / 2 - 0.35, z + w / 2 + 0.35, foot)
    bx(b, x - w / 2, x + w / 2, y0 + 1.0, y1 - 1.3, z - w / 2, z + w / 2, c)
    bx(b, x - w / 2 - 0.3, x + w / 2 + 0.3, y1 - 1.3, y1 - 0.8, z - w / 2 - 0.3, z + w / 2 + 0.3, BRASS, material="metal")
    bx(b, x - w / 2 - 0.7, x + w / 2 + 0.7, y1 - 0.8, y1, z - w / 2 - 0.7, z + w / 2 + 0.7, c)
    for dx, dz, sx, sz in ((0.0, w / 2 + 0.04, 0.4, 0.08), (0.0, -w / 2 - 0.04, 0.4, 0.08), (w / 2 + 0.04, 0.0, 0.08, 0.4), (-w / 2 - 0.04, 0.0, 0.08, 0.4)):
        b.box([x + dx, (y0 + y1 - 0.3) / 2.0, z + dz], [sx, y1 - y0 - 2.3, sz], RED, collide=False)


def pool(b, x: float, z: float, y: float, r: float, decal: str = "po_pool") -> None:
    """The light a lamp lays on the floor under it: a print that fades out."""
    b.box([x, y + 0.24, z], [r * 2.0, r * 2.0, 0.02], WARM, r=[-math.pi / 2.0, 0.0, 0.0], material="neon", alpha=-1.0,
          decal=decal, collide=False)


def sconce(b, x: float, y: float, z: float, facing: str, w: float = 6.0, h: float = 7.0, c: str = LAMP) -> None:
    """A brass shell on a wall and the fan of light it throws up it."""
    ox, oz = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}[facing]
    for k, (ww, hh, dd, col) in enumerate(((1.0, 0.5, 0.5, BRASS), (1.7, 0.4, 0.8, BRASS), (1.4, 0.24, 0.6, c))):
        turned(b, x + ox * (0.12 + dd / 2.0), y + 0.36 * k, z + oz * (0.12 + dd / 2.0), ww, hh, dd, col, facing, collide=False,
               material="neon" if col == c else "metal")
    turned(b, x + ox * 0.15, y + 1.1 + h / 2.0, z + oz * 0.15, w, h, 0.02, WARM, facing, material="neon", alpha=-1.0,
           decal="po_fan", collide=False)


def lamp(b, x: float, z: float, top: float, drop: float, r: float = 1.5, c: str = LAMP, floor: Optional[float] = None,
         metal: str = BRASS) -> None:
    """A stepped pendant on its rod from a ceiling at ``top``."""
    low = top - drop
    b.cyl([x, (top + low) / 2.0, z], [0.24, drop, 0.24], metal, collide=False, material="metal")
    b.cyl([x, low, z], [r * 2.0, 0.26, r * 2.0], metal, material="metal")
    b.cyl([x, low - 0.42, z], [r * 1.7, 0.6, r * 1.7], c, material="neon")
    b.cyl([x, low - 0.86, z], [r * 1.0, 0.3, r * 1.0], metal, material="metal")
    if floor is not None:
        pool(b, x, z, floor, r * 3.4)


def tile(ch: str) -> str:
    """One letter, printed in ink on nothing at all, so one print does for a
    tile of any colour: every sign in the place is spelled with these."""
    return sign_decal(ch, "rgba(0,0,0,0)", "#18204a", 0.72)


def plaque(b, x: float, y: float, z: float, text: str, facing: str, h: float = 1.0, c: str = GOLD, rim: str = INK) -> None:
    """A sign on a wall whose face goes through (x, z): letter tiles in a
    row on a plate, the way the flap board spells things."""
    out = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}[facing]
    run = {"z+": (1.0, 0.0), "z-": (-1.0, 0.0), "x+": (0.0, -1.0), "x-": (0.0, 1.0)}[facing]
    pitch = h * 0.78
    steps = [pitch * (0.5 if ch == " " else 1.0) for ch in text]
    wide = sum(steps)
    turned(b, x + out[0] * 0.05, y, z + out[1] * 0.05, wide + 0.4, h + 0.4, 0.1, rim, facing, collide=False)
    at = -wide / 2.0
    for ch, step in zip(text, steps):
        if ch != " ":
            u = at + step / 2.0
            turned(b, x + run[0] * u + out[0] * 0.13, y, z + run[1] * u + out[1] * 0.13, h * 0.72, h, 0.08, c, facing,
                   decal=tile(ch), collide=False)
        at += step


def stair(b, axis: str, near: float, far: float, lo: float, hi: float, y0: float, y1: float, colour: str, steps: int,
          thick: float = 1.5, open_side: float = 0.0, nose: str = BRASS) -> None:
    """A flight of separate treads (nothing under them but air) from ``near``
    at ``y0`` to ``far``, flush with ``y1``; ``open_side`` (+1 the high edge,
    -1 the low one, 2 both) puts a rail up that side."""
    run, rise = (far - near) / steps, (y1 - y0) / steps
    for i in range(steps):
        a, c = near + run * i, near + run * (i + 1)
        u0, u1, top = min(a, c), max(a, c), y0 + rise * (i + 1)
        if rise > 0:
            edge = a
        else:
            edge, top = c, y0 + rise * (i + 1)
        low = top - thick
        e0, e1 = (edge - 0.05, edge + 0.35) if (run > 0) == (rise > 0) else (edge - 0.35, edge + 0.05)
        if axis == "x":
            bx(b, u0, u1, low, top, lo, hi, colour, studs=True)
            bx(b, e0, e1, top - 0.2, top + 0.05, lo + 0.1, hi - 0.1, nose, collide=False, material="metal")
        else:
            bx(b, lo, hi, low, top, u0, u1, colour, studs=True)
            bx(b, lo + 0.1, hi - 0.1, top - 0.2, top + 0.05, e0, e1, nose, collide=False, material="metal")
        for side in ((1.0, -1.0) if open_side == 2 else (open_side,)):
            if side:
                balus(b, axis, (hi - 0.25) if side > 0 else (lo + 0.25), u0, u1, top, posts=False)


# ================================================================ the ground
def _ground(b: ArenaArea) -> None:
    """The snow, with the building, the sea and the little railway dug out of
    it; the slabs that cover them again; the floors of the basement."""
    bld = rect(X0, X1, Z0, Z1)
    south = rect(-45.0, 45.0, Z1, 89.0)
    ground(b, GROUND, soil="#8a93b0", material="", holes=[bld, south, RAIL_DUG])
    for piece in carve(south, [PILLAR]):
        slab(b, piece, 0.0, 1.2, GROUND, studs=True)
    slab(b, rect(-67.0, 67.0, -76.0, -64.0), 0.0, 1.2, GROUND, studs=True)
    for sx in (-1.0, 1.0):
        side = rect(sx * 67.0, sx * 51.0, -64.0, Z0)
        for piece in carve(side, [rect(sx * 66.0, sx * 50.0, -62.5, -55.5)]):
            slab(b, piece, 0.0, 9.0, GROUND, studs=True)
    # what is solid under the main floor, and the basement's own floors
    inner = rect(IX0, IX1, IZ0, IZ1)
    for piece in carve(inner, CELLAR):
        slab(b, piece, MM, 14.0, BONE)
    slab(b, rect(-WX - 0.4, WX + 0.4, Z0, SZ + 0.4), BB, 2.0, SLATE)
    slab(b, rect(X0, -WX - 0.4, -26.8, SZ + 0.4), BB, 2.0, SLATE)
    slab(b, rect(WX + 0.4, X1, -14.8, 11.6), BB, 2.0, SLATE)
    slab(b, rect(-51.0, 51.0, -64.0, Z0), BB, 5.0, SLATE)
    for sx in (-1.0, 1.0):
        slab(b, rect(sx * 66.0, sx * 51.0, -62.5, -55.5), BB, 5.0, SLATE)
    slab(b, rect(-67.0, 67.0, -76.0, -64.0), -10.5, 2.0, SOOT)
    slab(b, rect(-45.0, 45.0, SZ + 0.4, 45.0), BB, 8.0, "#5c6a86")
    slab(b, rect(-45.0, 45.0, 45.0, 89.0), V, 2.0, NIGHT)
    skirt_ring(b, "#c6d2ea")


# ================================================================ the shell
def _windows(centres: Sequence[float], w: float, sill: float, top: float) -> List[Hole]:
    return [(c - w / 2.0, c + w / 2.0, sill, top) for c in centres]


def _shell(b: ArenaArea, h: House) -> None:
    """The outer walls and their windows, the floors, the roofs."""
    m0, m1, u0, u1 = MM + 3.2, MM + 9.2, UU + 3.0, UU + 9.2
    low = 28.2                                                    # the underside of the attic floor
    west = _windows((-43.0, -33.5, -24.0, 1.5, 21.0), 5.0, m0, m1) + _windows((42.0, 55.0), 6.0, m0, m1) + \
        _windows((-43.0, -33.5, -24.0, -11.0, 0.5, 21.0, 42.0, 55.0), 5.0, u0, u1)
    east = _windows((-42.0, -31.5, -21.0), 6.0, m0 - 1.0, 25.5) + _windows((7.0, 20.0, 28.0), 5.0, m0, m1) + \
        _windows((-7.0, 4.0, 15.0, 26.0), 5.0, u0, u1) + _windows((42.0, 55.0), 6.0, m0, m1) + _windows((42.0, 55.0), 5.0, u0, u1)
    h.wall("z", X0 + T / 2, T, Z0, Z1, 0.0, low, CREAM, [(-11.0, -5.0, MM, MM + HEAD)], west, out=-1)
    h.wall("z", X1 - T / 2, T, Z0, Z1, 0.0, low, CREAM, [(-6.0, 0.0, MM, MM + HEAD)], east, out=1)
    north = _windows((-57.0, -46.5), 5.0, m0, m1) + _windows((44.0, 55.5), 6.0, m0 - 1.0, 25.5) + \
        _windows((-57.0, -46.5, -30.0, -17.0, 17.0, 30.0), 5.0, u0, u1)
    shutters = [(-30.0, -20.0, MM, MM + 10.0), (-5.0, 5.0, MM, MM + 10.0), (20.0, 30.0, MM, MM + 10.0)]
    h.wall("x", Z0 + T / 2, T, IX0, IX1, 0.0, low, CREAM, shutters + [(-5.0, 5.0, UU, UU + HEAD)], north, out=-1)
    south = _windows((-55.0, -43.5, -32.0, 32.0, 43.5, 55.0), 6.0, m0, m1) + _windows((-55.0, -43.5, -32.0, 32.0, 43.5, 55.0), 5.0, u0, u1)
    h.wall("x", Z1 - T / 2, T, IX0, IX1, 0.0, low, CREAM,
           [(-17.0, -10.0, MM, MM + HEAD), (-4.5, 4.5, MM, MM + 10.4), (10.0, 17.0, MM, MM + HEAD), (14.5, 20.5, UU, UU + HEAD)],
           south + [(-14.0, 10.0, UU + 2.2, UU + 9.6)], out=1)
    glow(b, "z", X0 + 0.12, -1, west)
    glow(b, "z", X1 - 0.12, 1, east)
    glow(b, "x", Z0 + 0.12, -1, north)
    glow(b, "x", Z1 - 0.12, 1, south)
    # the foundations round the cellars
    bx(b, X0, IX0, BB, 0.0, -26.8, SZ + 0.4, STONE)
    bx(b, IX1, X1, BB, 0.0, -14.8, 11.6, STONE)
    # the floors: the main one over the cellars, the upper one, the attic's
    holes_m = [Q, STAIR, QUAY_STAIR, TUBE, CHUTE]
    for r in CELLAR:
        r = rect(max(r[0], IX0), min(r[1], IX1), max(r[2], IZ0), min(r[3], IZ1))
        plate(b, carve(r, holes_m), MM, SL, BONE)
    plate(b, carve(rect(IX0, IX1, IZ0, IZ1), [VOID, STAIR, PRESS, TUBE]), UU, SL, BONE)
    plate(b, carve(rect(X0, X1, Z0, Z1), [VOID, STAIR, SKYLIGHT]), AA, SL, BONE)
    # the hall's upper walls and the attic's, round the edge
    clear_n = _windows((-27.0, -13.5, 0.0, 13.5, 27.0), 7.0, AA + 3.0, AA + 12.0)
    h.wall("x", Z0 + T / 2, T, -WX - 0.4, WX + 0.4, AA, 44.0, CREAM, (), clear_n, out=-1)
    glow(b, "x", Z0 + 0.12, -1, clear_n)
    attic_w = _windows((-41.0, -29.0, -17.0, -5.0, 21.0), 5.0, AA + 3.0, AA + 8.6)
    h.wall("z", X0 + T / 2, T, Z0, SZ + 0.4, AA, 40.2, OAK, (), attic_w, out=-1)
    glow(b, "z", X0 + 0.12, -1, attic_w)
    attic_n = _windows((-50.0,), 7.0, AA + 3.0, AA + 9.0)
    h.wall("x", Z0 + T / 2, T, IX0, -WX - 0.4, AA, 40.2, OAK, (), attic_n, out=-1)
    glow(b, "x", Z0 + 0.12, -1, attic_n)
    # the attic's roof: a slab and its stepped slope, deep in snow
    slab(b, rect(X0 - 0.8, -WX - 0.4, Z0 - 0.8, SZ + 0.4), 41.0, 0.8, WOOD_DK)
    for k in range(3):
        inset = 2.2 + k * 3.2
        bx(b, X0 - 0.8 + inset, -WX - 0.4 - inset * 0.6, 41.0 + k * 1.3, 42.3 + k * 1.3, Z0 - 0.8 + inset, SZ + 0.4 - inset, SNOW if k else SNOW_SH)


def _partitions(b: ArenaArea, h: House) -> None:
    """The walls between the rooms, floor by floor."""
    c = CREAM
    # ---- the basement
    top = MM - SL
    h.wall("z", -WX, P, IZ0, HZ1, BB, top, c, [(-12.0, -4.0), (16.0, 24.0)])
    h.wall("z", WX, P, IZ0, HZ1, BB, top, c, [(-6.0, 2.0)])
    h.wall("x", SZ, P, IX0, WX + 0.4, BB, top, c, [(-43.5, -37.5), (-8.0, 0.0), (24.0, 32.0)])
    h.wall("x", 7.2, P, IX0, -WX - 0.4, BB, top, c, [(-50.0, -43.0)])
    h.wall("x", -26.4, P, IX0, -WX - 0.4, BB, top, BRICK)
    h.wall("x", -14.4, P, WX + 0.4, IX1, BB, top, STONE)
    h.wall("x", 11.2, P, WX + 0.4, IX1, BB, top, STONE)
    h.wall("x", Z0 + T / 2, T, -51.0, 51.0, BB, 0.0, c, [(-28.0, -18.0), (18.0, 28.0)], out=-1)
    for sx in (-1.0, 1.0):
        h.wall("z", sx * 50.5, 1.0, -64.0, Z0, BB, top, c, [(-62.5, -55.5)])
        for z0, z1, y1 in ((SZ + 0.5, IZ1 + T, top), (IZ1 + T, 89.0, -1.2)):
            a, e = sorted((sx * 45.1, sx * 44.2))
            bx(b, a, e, V, y1, z0, z1, NAVY)
    bx(b, -44.2, 44.2, V, -1.2, 88.2, 89.0, NAVY)
    # ---- the main floor
    top = UU - SL
    h.wall("z", -WX, P, IZ0, HZ1, MM, top, c, [(-34.0, -27.0), (-8.0, -1.0), (17.0, 24.0)])
    h.wall("z", WX, P, IZ0, HZ1, MM, top, c, [(-36.0, -28.0), (-5.0, 2.0), (19.0, 25.0)])
    h.wall("x", SZ, P, IX0, IX1, MM, top, c, [(-52.0, -44.0), (-7.0, 7.0, MM, MM + 10.6), (24.0, 31.0), (46.0, 52.0)])
    h.wall("x", -18.4, P, IX0, -WX - 0.4, MM, top, c, [(-54.0, -47.0)])
    h.wall("x", 7.2, P, IX0, -WX - 0.4, MM, top, c, [(-50.0, -43.0)])
    h.wall("x", -14.4, P, 42.0, IX1, MM, 28.2, c, [(46.0, 53.0)])
    h.wall("x", -14.4, P, WX + 0.4, 42.0, MM, top, c)
    h.wall("x", -14.4, P, WX + 0.4, 42.0, UU, 28.2, c, [(37.2, 41.6)])
    h.wall("x", 11.2, P, WX + 0.4, IX1, MM, top, c, [(46.0, 52.0)])
    # ---- the upper floor
    top = 28.2
    h.wall("z", -WX, P, IZ0, HZ1, UU, top, c, [(-34.0, -27.0), (-8.0, -1.0), (17.0, 24.0)])
    h.wall("z", WX, P, IZ0, HZ1, UU, top, c, [(-36.0, -28.0), (-5.0, 2.0), (19.0, 26.0)],
           [(-47.0, -38.5, UU + 3.0, UU + 9.2), (-25.5, -17.0, UU + 3.0, UU + 9.2)])
    h.wall("x", SZ, P, IX0, IX1, UU, top, c, [(-52.0, -45.0), (-33.0, -26.0), (-5.0, 5.0), (26.0, 33.0), (46.0, 53.0)])
    h.wall("x", -18.4, P, IX0, -WX - 0.4, UU, top, c, [(-54.0, -47.0)])
    h.wall("x", 7.2, P, IX0, -WX - 0.4, UU, top, c, [(-50.0, -43.0)])
    for sx in (-1.0, 1.0):
        h.wall("z", sx * 24.4, P, SZ + 0.4, IZ1, UU, top, c, [(44.0, 50.0)])
    # ---- the attic, the hall's top, the letter tower
    h.wall("z", -WX, P, IZ0, HZ1, AA, 44.0, c, [(-34.0, -27.0), (-8.0, -1.0), (17.0, 24.0)],
           _windows((-40.0, -29.0, -18.0, -7.0, 4.0, 15.0, 26.0), 7.0, 41.9, 43.4))
    over = _windows((-43.0, -21.0, -10.0, 1.0, 12.0), 7.0, AA + 3.0, AA + 12.0)
    h.wall("z", WX, P, IZ0, HZ1, AA, 44.0, c, [(-36.0, -28.0), (19.0, 26.0)], over)
    glow(b, "z", WX + 0.28, 1, over)
    side = _windows((-30.4, 30.4), 6.0, AA + 3.0, AA + 12.0)
    h.wall("x", SZ, P, -WX - 0.4, WX + 0.4, AA, 44.0, c, [(-5.0, 5.0)], side)
    glow(b, "x", SZ + 0.28, 1, side)
    h.wall("x", SZ, P, IX0, -WX - 0.4, AA, 40.2, OAK, [(-52.0, -45.0)])
    h.wall("x", 7.2, P, IX0, -WX - 0.4, AA, 40.2, OAK, [(-50.0, -43.0)])


# ================================================================ the double helix
RING = ("SW", "NW", "NE", "SE")
CORNER = {"SW": (-1.0, 1.0), "NW": (-1.0, -1.0), "NE": (1.0, -1.0), "SE": (1.0, 1.0)}
BELT_H = 2.2                               # how high over a landing the belt beside it runs


def _side(start: str) -> Tuple[str, float, float, float]:
    """The side of the tower that leaves a corner: the way it runs, which
    side of the middle it is on, and where along it starts (local)."""
    return {"SW": ("z", -1.0, 1.0, CZ), "NW": ("x", -1.0, -1.0, 0.0), "NE": ("z", 1.0, -1.0, CZ), "SE": ("x", 1.0, 1.0, 0.0)}[start]


def _helix(b: ArenaArea) -> None:
    """The tower in the middle of everything: two square spirals of stairs
    that wind round the same shaft and never meet, each with its parcel belt
    on the inside -- one going up, one coming down."""
    open_at = {(BB, "SW"): "x-z+z-", (BB, "NE"): "x+z-z+", (MM, "SW"): "x-z+", (MM, "NE"): "x+z-", (UU, "SW"): "x-", (UU, "NE"): "x+",
               (AA, "SW"): "z+", (AA, "NE"): "z-"}
    for first, casing in ((0, RED), (2, TEAL)):
        for k in range(7):
            corner, level = RING[(first + k) % 4], BB + 6.0 * k
            sx, sz = CORNER[corner]
            land = rect(sx * 9.5, sx * 17.0, CZ + sz * 9.5, CZ + sz * 17.0)
            if k:
                slab(b, land, level, 1.5, CREAM, studs=True)
                for axis, at, lo, hi in (("z", sx * 17.0, land[2], land[3]), ("x", CZ + sz * 17.0, land[0], land[1])):
                    out = (1.0 if sx > 0 else -1.0) if axis == "z" else (1.0 if sz > 0 else -1.0)
                    e0, e1 = sorted((at, at + out * 0.14))
                    if axis == "z":
                        bx(b, e0, e1, level - 1.5, level + 0.1, lo, hi, casing, collide=False)
                    else:
                        bx(b, lo, hi, level - 1.5, level + 0.1, e0, e1, casing, collide=False)
            gaps = open_at.get((level, corner), "")
            x_side, z_side = ("x+" if sx > 0 else "x-"), ("z+" if sz > 0 else "z-")
            if k:
                if x_side not in gaps:
                    balus(b, "z", sx * 16.75, land[2], land[3], level)
                if z_side not in gaps:
                    balus(b, "x", CZ + sz * 16.75, land[0], land[1], level)
            if level == AA:                # where the last flight would have gone on
                balus(b, "x", CZ + sz * 9.75, land[0], land[1], level)
            _belt_corner(b, sx, sz, level, casing, k == 6)
            if k < 6:
                _flight(b, corner, level, casing)
    # the shaft: brass posts, glass, a band at every floor; the wheelhouse
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            bx(b, sx * 5.75 - 0.4, sx * 5.75 + 0.4, BB, 41.0, CZ + sz * 5.75 - 0.4, CZ + sz * 5.75 + 0.4, BRASS, material="metal")
    for y0, y1 in ((BB, 4.6), (5.4, 16.6), (17.4, 28.6), (29.4, 40.6)):
        for s in (-1.0, 1.0):
            bx(b, -5.35, 5.35, y0, y1, CZ + s * 5.8 - 0.1, CZ + s * 5.8 + 0.1, "#bfe4ff", material="glass", alpha=0.16)
            bx(b, s * 5.8 - 0.1, s * 5.8 + 0.1, y0, y1, CZ - 5.35, CZ + 5.35, "#bfe4ff", material="glass", alpha=0.16)
    for y in (MM, UU, AA, 41.0):
        for s in (-1.0, 1.0):
            bx(b, -5.35, 5.35, y - 0.4, y + 0.4, CZ + s * 5.8 - 0.25, CZ + s * 5.8 + 0.25, BRASS, material="metal")
            bx(b, s * 5.8 - 0.25, s * 5.8 + 0.25, y - 0.4, y + 0.4, CZ - 5.35, CZ + 5.35, BRASS, material="metal")
    bx(b, -6.8, 6.8, 41.4, 42.4, CZ - 6.8, CZ + 6.8, INK)
    for r, y0, y1, c in ((12.4, 42.4, 43.4, BRASS), (10.6, 43.4, 47.0, RED), (11.4, 47.0, 47.6, BRASS), (8.0, 47.6, 49.4, CREAM), (4.4, 49.4, 50.8, BRASS)):
        b.cyl([0.0, (y0 + y1) / 2.0, CZ], [r, y1 - y0, r], c, material="metal" if c == BRASS else "")
    # the pneumatic tubes that leave the wheelhouse for every room: glass out
    # to the walls, then down them in brass
    for k, (tx, tz, down) in enumerate(((-35.0, -30.0, AA + 12.0), (-35.0, -4.0, AA + 12.0), (35.0, -16.0, AA + 11.0), (35.0, 13.0, AA + 11.0),
                                        (-13.0, 32.6, AA + 12.6), (13.0, 32.6, AA + 12.6), (-20.0, -47.6, AA + 13.4), (20.0, -47.6, AA + 13.4))):
        dx, dz = tx, tz - CZ
        run = math.hypot(dx, dz)
        ux, uz = dx / run, dz / run
        a0 = 5.0
        length = run - a0
        mid = (ux * (a0 + length / 2.0), 45.2, CZ + uz * (a0 + length / 2.0))
        b.add("cyl", mid, [1.3, length, 1.3], "#cfeaff", r=[math.pi / 2.0, math.atan2(ux, uz), 0.0], material="glass", alpha=0.35, collide=False)
        for f in (0.12, 0.5, 0.88):
            at = a0 + length * f
            b.add("cyl", (ux * at, 45.2, CZ + uz * at), [1.7, 0.5, 1.7], BRASS, r=[math.pi / 2.0, math.atan2(ux, uz), 0.0], material="metal", collide=False)
        b.sphere([tx, 45.2, tz], [2.0, 2.0, 2.0], BRASS, material="metal", collide=False)
        b.cyl([tx, (45.2 + down) / 2.0, tz], [1.2, 45.2 - down, 1.2], BRASS, material="metal", collide=False)


def _flight(b: ArenaArea, start: str, level: float, casing: str) -> None:
    """One side of a spiral: five treads up, their glass, the red (or teal)
    ribbon along the outside, and the belt's stepped casing on the inside
    with the belt itself lying up it."""
    axis, side, d0, _ = _side(start)
    cz = CZ
    run = -d0 * 3.8

    def put(u0, u1, w0, w1, y0, y1, c, **kw):
        """u along the side, w out from the middle (both local)."""
        u0, u1 = min(u0, u1), max(u0, u1)
        a, e = sorted((side * w0, side * w1))
        if axis == "z":
            bx(b, a, e, y0, y1, cz + u0, cz + u1, c, **kw)
        else:
            bx(b, u0, u1, y0, y1, cz + a, cz + e, c, **kw)
    for j in range(5):
        u0, u1, top = d0 * 9.5 + run * j, d0 * 9.5 + run * (j + 1), level + 1.2 * (j + 1)
        put(u0, u1, 9.5, 17.0, max(top - 1.5, BB), top, CREAM, studs=True)
        put(u0 - math.copysign(0.05, run), u0 + math.copysign(0.4, run), 9.7, 16.4, top - 0.2, top + 0.05, BRASS, collide=False, material="metal")
        put(u0, u1, 17.0, 17.14, max(top - 1.5, BB), top + 0.1, casing, collide=False)
        put(u0, u1, 16.65, 16.85, top, top + 2.55, "#cfe8ff", material="glass", alpha=0.3)
        put(u0, u1, 16.53, 16.97, top + 2.55, top + 2.9, BRASS, material="metal")
    for j in range(5):
        u0, u1, top = d0 * 6.0 - d0 * 2.4 * j, d0 * 6.0 - d0 * 2.4 * (j + 1), level + BELT_H + 1.2 * j
        put(u0, u1, 6.0, 9.5, max(top - 3.4, BB), top, casing)
    # the belt and its rails lie up the slope
    lift = math.atan2(6.0, 12.0)
    long = math.hypot(6.0, 12.0)
    r = [d0 * lift, 0.0, 0.0] if axis == "z" else [0.0, 0.0, -d0 * lift]
    for w, wide, tall, c, up in ((7.75, 2.7, 0.3, INK, 0.35), (6.25, 0.3, 0.7, BRASS, 0.5), (9.25, 0.3, 0.7, BRASS, 0.5)):
        at = [side * w, level + BELT_H + 3.0 + up, cz] if axis == "z" else [0.0, level + BELT_H + 3.0 + up, cz + side * w]
        size = [wide, tall, long] if axis == "z" else [long, tall, wide]
        b.box(at, size, c, r=r, collide=False, material="metal" if c == BRASS else "")


def _belt_corner(b: ArenaArea, sx: float, sz: float, level: float, casing: str, last: bool) -> None:
    """Where a belt turns: a flat turntable on its casing (a hopper at the
    very top, where the parcels go over to the wheelhouse)."""
    x0, x1 = sorted((sx * 6.0, sx * 9.5))
    z0, z1 = sorted((CZ + sz * 6.0, CZ + sz * 9.5))
    bx(b, x0, x1, max(level + BELT_H - 3.4, BB), level + BELT_H, z0, z1, casing)
    b.cyl([(x0 + x1) / 2.0, level + BELT_H + 0.2, (z0 + z1) / 2.0], [3.3, 0.4, 3.3], INK)
    b.cyl([(x0 + x1) / 2.0, level + BELT_H + 0.25, (z0 + z1) / 2.0], [1.0, 0.5, 1.0], BRASS, material="metal")
    if last:
        bx(b, x0, x1, level + 6.0, level + 9.0, z0, z1, casing)
        bx(b, x0 + 0.5, x1 - 0.5, level + 9.0, level + 12.4, z0 + 0.5, z1 - 0.5, BRASS, material="metal")
        for px in (x0 + 0.2, x1 - 0.2):
            for pz in (z0 + 0.2, z1 - 0.2):
                bx(b, px - 0.2, px + 0.2, level + BELT_H, level + 6.0, pz - 0.2, pz + 0.2, BRASS, material="metal")


# ================================================================ the galleries
BRIDGES = [(UU, rect(GAL_W, -17.0, CZ + 9.5, CZ + 17.0), "x"), (UU, rect(17.0, GAL_E, CZ - 17.0, CZ - 9.5), "x"),
           (AA, rect(-17.0, -9.5, CZ + 17.0, GAL_S), "z"), (AA, rect(9.5, 17.0, GAL_N, CZ - 17.0), "z")]
CUBBY_RUNS = [(HZ0, -35.2, 2), (-25.8, -9.2, 2), (0.2, 15.8, 2), (25.2, HZ1, 1)]
NOWHERE = ["ATLANTIS", "1923", "THE MOON", "UNDER BED", "SANTA", "NEXT DOOR", "THE SEA",
           "TOMORROW", "MARS", "SOCKS", "HOME", "THE DOG", "NOBODY", "UPSTAIRS",
           "ELSEWHERE", "A FRIEND", "CAMELOT", "LOST", "PLUTO", "YESTERDAY", "NOWHERE"]


def _galleries(b: ArenaArea) -> None:
    """The two rings of gallery round the hall, their columns and glass, and
    the bridges to the tower: west and east on the upper floor, south and
    north under the roof."""
    for y in (UU, AA):
        gaps = {"x-": [], "x+": [], "z-": [], "z+": []}
        for level, area, along in BRIDGES:
            if level != y:
                continue
            slab(b, area, y, 1.2, CREAM, studs=True)
            x0, x1, z0, z1 = area
            if along == "x":
                gaps["x-" if x0 < 0 else "x+"].append((z0, z1))
                for z, o in ((z0, 1.0), (z1, -1.0)):
                    balus(b, "x", z + o * 0.25, x0, x1, y)
                    bx(b, x0, x1, y - 1.2, y + 0.1, min(z, z - o * 0.14), max(z, z - o * 0.14), RED, collide=False)
            else:
                gaps["z+" if z0 > 0 else "z-"].append((x0, x1))
                for x, o in ((x0, 1.0), (x1, -1.0)):
                    balus(b, "z", x + o * 0.25, z0, z1, y)
                    bx(b, min(x, x - o * 0.14), max(x, x - o * 0.14), y - 1.2, y + 0.1, z0, z1, RED, collide=False)
        for side, axis, at, lo, hi, into in (("x-", "z", GAL_W, GAL_N, GAL_S, 1.0), ("x+", "z", GAL_E, GAL_N, GAL_S, -1.0),
                                             ("z-", "x", GAL_N, GAL_W, GAL_E, 1.0), ("z+", "x", GAL_S, GAL_W, GAL_E, -1.0)):
            cursor = lo
            for a, e in sorted(gaps[side]) + [(hi, hi)]:
                balus(b, axis, at - into * 0.25, cursor, a, y)
                cursor = e
            e0, e1 = sorted((at, at + into * 0.14))
            if axis == "z":
                bx(b, e0, e1, y - SL, y + 0.12, lo, hi, RED, collide=False)
            else:
                bx(b, lo, hi, y - SL, y + 0.12, e0, e1, RED, collide=False)
    for y0, y1 in ((MM, UU - SL), (UU, AA - SL)):
        for z in (-46.6, -37.6, -10.2, 3.4 if y0 == MM else 13.0, 27.4):
            column(b, GAL_W - 1.4, z, y0, y1)
        for z in (-46.6, -12.0, 8.0, 27.4):
            column(b, GAL_E + 1.4, z, y0, y1)
        for x in (-12.5, 12.5):
            column(b, x, GAL_N - 1.4, y0, y1)
            column(b, x, GAL_S + 1.4, y0, y1)


def _cubbies(b: ArenaArea, rng: random.Random) -> None:
    """The giant pigeonholes: three rows of them up the west wall, each big
    enough to stand in, with where its post was meant to go over it."""
    names = iter(NOWHERE)
    face, depth, tall = -HX, 5.0, 9.6
    for y in (MM, UU, AA):
        for lo, hi, n in CUBBY_RUNS:
            wide = (hi - lo) / n
            bx(b, face, face + 0.16, y + 0.1, y + tall, lo + 0.1, hi - 0.1, NAVY, collide=False)
            bx(b, face, face + depth, y + tall, y + tall + 0.6, lo, hi, OAK)
            crown = (y + 11.2) if y < AA else (y + 11.8)
            bx(b, face + depth - 0.65, face + depth - 0.15, y + tall + 0.6, crown, lo, hi, OAK)
            for k in range(n + 1):
                z = lo + wide * k
                z0, z1 = (z, z + 0.6) if k == 0 else ((z - 0.6, z) if k == n else (z - 0.3, z + 0.3))
                bx(b, face, face + depth, y, y + tall, z0, z1, RED if (k + int(y)) % 2 else TEAL)
                bx(b, face + depth, face + depth + 0.14, y, y + tall + 0.6, z0 - 0.1, z1 + 0.1, BRASS, collide=False, material="metal")
            for k in range(n):
                z = lo + wide * (k + 0.5)
                plaque(b, face + depth - 0.15, y + tall + 1.15, z, next(names), "x+", 0.8)
                cover(b, rect(face, face + depth, lo + wide * k + 0.6, lo + wide * (k + 1) - 0.6), y, "#8a2a3a", 0.12, 0.02, studs=True)


def _roof(b: ArenaArea) -> None:
    """The glass vault over the hall, in steps, on red iron ribs, snow lying
    on its shoulders."""
    steps = [(36.8, 31.0, 44.0, 46.6), (31.0, 23.0, 46.6, 49.6), (23.0, 12.0, 49.6, 51.8), (12.0, 0.0, 51.8, 53.2)]
    n = 7
    span = (SZ + 0.4 - Z0) / n
    for k in range(n + 1):
        z = Z0 + span * k
        z0, z1 = (z, z + 1.0) if k == 0 else ((z - 1.0, z) if k == n else (z - 0.5, z + 0.5))
        for outer, inner, y0, y1 in steps:
            for s in (-1.0, 1.0):
                a, e = sorted((s * outer, s * (outer - 1.0)))
                bx(b, a, e, y0, y1, z0, z1, RED)
                if inner:
                    a, e = sorted((s * (outer - 1.0), s * inner))
                    bx(b, a, e, y1 - 0.8, y1, z0, z1, RED)
            if not inner:
                bx(b, -outer + 1.0, outer - 1.0, y1 - 0.8, y1, z0, z1, RED)
    for k in range(n):
        z0, z1 = Z0 + span * k + (1.0 if k == 0 else 0.5), Z0 + span * (k + 1) - (1.0 if k == n - 1 else 0.5)
        for i, (outer, inner, y0, y1) in enumerate(steps):
            for s in (-1.0, 1.0):
                a, e = sorted((s * (outer - 0.35), s * (outer - 0.6)))
                bx(b, a, e, y0, y1 - 0.5, z0, z1, "#9cc4f4", material="glass", alpha=0.3, collide=False)
                if inner:
                    a, e = sorted((s * (outer - 0.35), s * inner))
                    bx(b, a, e, y1 - 0.5, y1 - 0.3, z0, z1, "#9cc4f4", material="glass", alpha=0.3, collide=False)
                    if i < 2 and (k + i) % 3:
                        a, e = sorted((s * (outer - 0.2), s * (inner + 2.0 + (k % 3) * 1.4)))
                        bx(b, a, e, y1 - 0.3, y1 + 0.5, z0 + 0.4, z1 - 0.6, SNOW)
            if not inner:
                bx(b, -outer + 0.35, outer - 0.35, y1 - 0.5, y1 - 0.3, z0, z1, "#9cc4f4", material="glass", alpha=0.3, collide=False)
    # the gable ends that close it
    for z0, z1 in ((Z0 + 0.3, Z0 + 0.6), (SZ - 0.2, SZ + 0.1)):
        for outer, inner, y0, y1 in steps[:3]:
            for s in (-1.0, 1.0):
                a, e = sorted((s * (outer - 1.0), s * (inner - 1.0)))
                bx(b, a, e, 44.0, y1 - 0.8, z0, z1, "#9cc4f4", material="glass", alpha=0.34, collide=False)
        bx(b, -11.0, 11.0, 44.0, 52.4, z0, z1, "#9cc4f4", material="glass", alpha=0.34, collide=False)


# ================================================================ the front
def _letter(b: ArenaArea, h: House) -> None:
    """The front of the place is a letter: an airmail envelope forty-eight
    wide standing on the roof of the portico, with its stamp, its postmark
    (which is the clock) and its address window (which is the Postmaster
    General's); behind it the tower that holds the clock room."""
    # the tower: its walls above the attic floor, its roof
    for sx in (-1.0, 1.0):
        h.wall("z", sx * 24.4, P, SZ + 0.4, IZ1, AA, 47.0, CREAM, [(44.0, 51.0)], [(38.0, 42.0, AA + 4.0, AA + 12.0), (54.0, 59.0, AA + 4.0, AA + 12.0)], out=int(sx))
    h.wall("x", SZ + 0.0, P, -24.8, 24.8, 44.0, 47.0, CREAM)
    clock = (-9.0 - 6.2, -9.0 + 6.2, 38.0 - 6.2, 38.0 + 6.2)
    h.wall("x", Z1 - T / 2, T, -24.8, 24.8, AA, 47.0, CREAM, (), [clock], frame="", out=1)
    slab(b, rect(-25.6, 25.6, SZ - 0.8, Z1 + 1.6), 48.0, 1.0, INK)
    for k, (inset, c) in enumerate(((1.6, SNOW), (4.4, SNOW_SH), (8.0, SNOW))):
        bx(b, -25.6 + inset, 25.6 - inset, 48.0 + k * 0.9, 48.9 + k * 0.9, SZ - 0.8 + inset, Z1 + 1.6 - inset, c)
    b.cyl([19.0, 58.5, 55.0], [0.5, 16.0, 0.5], BRASS, material="metal")
    b.sphere([19.0, 66.8, 55.0], [1.1, 1.1, 1.1], GOLD, material="metal", collide=False)
    # the letter: a sheet proud of the wall, the two windows cut in it
    z0, z1 = Z1, Z1 + 0.9
    x0, x1, y0, y1 = -24.0, 24.0, 17.6, 47.0
    window, door = (-14.0, 10.0, UU + 2.2, UU + 9.6), (14.5, 20.5, UU, UU + HEAD)
    openings(b, "x", (z0 + z1) / 2.0, z1 - z0, x0 + 1.6, x1 - 1.6, y0, y1 - 1.6, "#fffaf0", [window, door, clock])
    # its airmail border: slanted red and blue all the way round
    n = 0
    for y, lo, hi in ((y1 - 0.8, x0, x1),):
        steps = 24
        for k in range(steps):
            w = (hi - lo) / steps
            bx(b, lo + w * k, lo + w * (k + 1), y - 0.8, y + 0.8, z0, z1 + 0.12, (RED, "#fffaf0", "#2f55c8", "#fffaf0")[k % 4])
    for x in (x0 + 0.8, x1 - 0.8):
        steps = 14
        for k in range(steps):
            t = (y1 - 1.6 - y0) / steps
            bx(b, x - 0.8, x + 0.8, y0 + t * k, y0 + t * (k + 1), z0, z1 + 0.12, (RED, "#fffaf0", "#2f55c8", "#fffaf0")[k % 4])
    # the stamp, perforated all round, and what is on it
    sx0, sx1, sy0, sy1 = 10.4, 21.2, 31.6, 44.6
    bx(b, sx0, sx1, sy0, sy1, z1, z1 + 0.35, TILE)
    turned(b, (sx0 + sx1) / 2.0, (sy0 + sy1) / 2.0, z1 + 0.4, sx1 - sx0 - 1.6, sy1 - sy0 - 1.6, 0.12, RED, "z+", decal="po_stamp_front", collide=False)
    for k in range(10):
        y = sy0 + (k + 0.5) * (sy1 - sy0) / 10.0
        for x in (sx0, sx1):
            b.cyl([x, y, z1 + 0.2], [0.8, 0.44, 0.8], "#fffaf0", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    for k in range(9):
        x = sx0 + (k + 0.5) * (sx1 - sx0) / 9.0
        for y in (sy0, sy1):
            b.cyl([x, y, z1 + 0.2], [0.8, 0.44, 0.8], "#fffaf0", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    # the postmark: its rings, its words round them, its wavy lines
    cx, cy = -9.0, 38.0
    ring = "#33407a"
    b.add("ring", [cx, cy, z1 + 0.04], [17.8, 0.3, 17.8], "#fffaf0", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    for r, t in ((8.7, 0.42), (6.5, 0.34)):
        m = 44
        for k in range(m):
            a = math.tau * k / m
            b.box([cx + math.sin(a) * r, cy + math.cos(a) * r, z1 + 0.13], [math.tau * r / m * 1.04, t, 0.28], ring, r=[0.0, 0.0, -a], collide=False)
    words = "DEAD LETTER OFFICE * NOWHERE * "
    for k, ch in enumerate(words):
        if ch == " ":
            continue
        a = math.tau * (k + 0.5) / len(words) - math.pi * 0.55
        b.box([cx + math.sin(a) * 7.6, cy + math.cos(a) * 7.6, z1 + 0.18], [1.1, 1.5, 0.2], "#fffaf0", r=[0.0, 0.0, -a], collide=False,
              decal=tile("+" if ch == "*" else ch))
    for row in range(5):
        y = cy + 4.4 - row * 2.2
        m = 15
        for k in range(m):
            u0, u1 = k / m, (k + 1) / m
            xa, xb = cx + 9.0 + u0 * 23.0, cx + 9.0 + u1 * 23.0
            ya, yb = y + math.sin(u0 * math.tau * 2.5) * 0.7, y + math.sin(u1 * math.tau * 2.5) * 0.7
            b.box([(xa + xb) / 2.0, (ya + yb) / 2.0, z1 + (0.56 if xb > 10.0 and xa < 21.6 else 0.1)], [math.hypot(xb - xa, yb - ya) + 0.12, 0.4, 0.18], ring,
                  r=[0.0, 0.0, math.atan2(yb - ya, xb - xa)], collide=False)
    # the address, over its window; the sender
    plaque(b, -2.0, UU + 11.45, z1, "TO WHOEVER FINDS THIS", "z+", 1.6, "#fffaf0", "#fffaf0")
    for a, c, ya, yb in ((-14.8, 10.8, UU + 1.6, UU + 2.26), (-14.8, 10.8, UU + 9.54, UU + 10.2)):
        bx(b, a, c, ya, yb, z0, z1 + 0.3, BRASS, material="metal")
    for x in (-14.8, 10.0):
        bx(b, x - 0.06, x + 0.86, UU + 2.2, UU + 9.6, z0, z1 + 0.3, BRASS, material="metal")
    # the clock's glass, set in the wall (its hands are a rig)
    b.cyl([cx, cy, Z1 - 0.5], [12.6, 0.3, 12.6], "#fff6dc", r=[math.pi / 2.0, 0.0, 0.0], material="glass", alpha=0.55, collide=False)
    for k in range(12):
        a = math.tau * k / 12.0
        b.box([cx + math.sin(a) * 5.4, cy + math.cos(a) * 5.4, Z1 - 0.2], [0.4, 1.56 if k % 3 == 0 else 0.7, 0.2], INK, r=[0.0, 0.0, -a], collide=False)


def _front(b: ArenaArea) -> None:
    """The steps, the portico, the plinth and the fins of the facades, the
    parapets and the snow on them, the name."""
    # the portico and its steps
    slab(b, rect(-24.0, 24.0, Z1, 74.0), MM, MM, STONE)
    flight(b, "z", 83.0, 74.0, -20.0, 20.0, 0.0, MM, STONE, fill=0.0, rise=1.0, studs=True)
    for sx in (-1.0, 1.0):
        a, c = sorted((sx * 20.0, sx * 24.0))
        bx(b, a, c, 0.0, MM + 1.2, 74.0, 83.0, STONE)
        bx(b, a, c, MM + 1.2, MM + 1.7, 74.0, 83.0, SNOW)
        balus(b, "z", sx * 23.75, Z1, 74.0, MM)
    checker(b, rect(-23.4, 23.4, Z1, 73.9), MM, CREAM, "#c25a48", 4.0)
    slab(b, rect(-24.0, 24.0, Z1, 74.0), UU, 1.2, CREAM, studs=True)
    bx(b, -24.0, 24.0, UU - 1.2, UU + 0.2, 74.0, 74.16, RED, collide=False)
    for sx in (-1.0, 1.0):
        a, e = sorted((sx * 24.0, sx * 24.16))
        bx(b, a, e, UU - 1.2, UU + 0.2, Z1, 74.0, RED, collide=False)
    balus(b, "x", 73.7, -24.0, 24.0, UU)
    for sx in (-1.0, 1.0):
        balus(b, "z", sx * 23.7, Z1 + 1.2, 73.4, UU)
        for x in (sx * 21.8, sx * 8.0):
            column(b, x, 72.0, MM, UU - 1.2, 2.2)
    # the name over the portico, a letter to a board
    plaque(b, 0.0, UU - 2.45, 74.0, "DEAD LETTER OFFICE", "z+", 2.0, GOLD)
    bx(b, -20.6, 20.6, UU - 3.7, UU - 1.2, 73.5, 74.0, INK)
    # the plinth: a stone course round the foot of the walls, a hair proud
    for x0, x1 in ((X0 - 0.3, X0), (X1, X1 + 0.3)):
        bx(b, x0, x1, 0.0, 4.4, Z0, Z1, STONE)
    for x0, x1 in ((X0, -24.0), (24.0, X1)):
        bx(b, x0, x1, 0.0, 4.4, Z1, Z1 + 0.3, STONE)
    # the fins between the windows, the parapets, the snow that lies on them
    top = AA + 2.0
    for x in (-60.4, -49.2, -37.8, -26.4, 26.4, 37.8, 49.2, 60.4):
        bx(b, x - 0.9, x + 0.9, 4.4, AA + 1.0, Z1, Z1 + 0.9, BONE)
        bx(b, x - 0.35, x + 0.35, 8.0, AA, Z1 + 0.9, Z1 + 1.05, RED, collide=False)
    for sx, zs in ((-1.0, (-48.4, -38.2, -28.8, -18.4, -2.0, 7.2, 34.0, 48.5, 62.0)), (1.0, (-48.4, -36.8, -26.2, -14.4, 11.2, 34.0, 48.5, 62.0))):
        for z in zs:
            a, c = sorted((sx * X1, sx * (X1 + 0.9)))
            bx(b, a, c, 4.4, AA + 1.0, z - 0.9, z + 0.9, BONE)
    for x in (-62.0, -51.7, -40.0, 40.0, 50.0, 61.5):
        bx(b, x - 0.9, x + 0.9, 4.4, AA + 1.0, Z0 - 0.9, Z0, BONE)
    for x0, x1 in ((X0, -25.6), (25.6, X1)):
        bx(b, x0, x1, AA, top, Z1 - 1.0, Z1, CREAM)
        bx(b, x0, x1, top, top + 0.5, Z1 - 1.1, Z1 + 0.2, SNOW)
    for sx, z0 in ((-1.0, SZ + 0.4), (1.0, Z0 + 1.0)):
        a, c = sorted((sx * X1, sx * (X1 - 1.0)))
        bx(b, a, c, AA, top, z0, Z1 - 1.0, CREAM)
        a, c = sorted((sx * (X1 + 0.2), sx * (X1 - 1.1)))
        bx(b, a, c, top, top + 0.5, z0, Z1 - 1.1, SNOW)
    bx(b, WX + 0.4, X1, AA, top, Z0, Z0 + 1.0, CREAM)
    bx(b, WX + 0.4, X1 + 0.2, top, top + 0.5, Z0 - 0.2, Z0 + 1.1, SNOW)


# ================================================================ furniture
def frame_of_holes(w: float = 9.0, h: float = 8.0) -> List[cat.Part]:
    """A sorting frame: a bench with pigeonholes over it, on both sides."""
    return [B(0.0, 0.0, 0.0, w, 0.3, 2.6, INK), B(0.0, 0.3, 0.0, w - 0.3, 2.6, 2.2, OAK), B(0.0, 2.9, 0.0, w, 0.25, 3.0, HONEY),
            B(0.0, 3.15, 0.0, w - 0.2, h - 3.15, 0.9, WALNUT), B(0.0, h, 0.0, w + 0.2, 0.3, 1.2, BRASS, m="metal"),
            B(-w / 4, 3.35, 0.46, w / 2 - 0.3, h - 3.6, 0.06, OAK, dec="po_holes"), B(w / 4, 3.35, 0.46, w / 2 - 0.3, h - 3.6, 0.06, OAK, dec="po_holes"),
            B(-w / 4, 3.35, -0.46, w / 2 - 0.3, h - 3.6, 0.06, OAK, dec="po_holes", turn=2), B(w / 4, 3.35, -0.46, w / 2 - 0.3, h - 3.6, 0.06, OAK, dec="po_holes", turn=2)]


def desk(w: float = 6.0, d: float = 3.0, c: str = WALNUT, top: str = OAK) -> List[cat.Part]:
    """A kneehole desk, its knees to -z."""
    return [B(-w / 2 + 0.8, 0.0, 0.0, 1.6, 2.7, d - 0.3, c), B(w / 2 - 0.8, 0.0, 0.0, 1.6, 2.7, d - 0.3, c), B(0.0, 0.5, d / 2 - 0.3, w - 3.2, 2.2, 0.2, c),
            B(0.0, 2.7, 0.0, w, 0.3, d, top), B(0.0, 3.0, 0.0, w - 1.6, 0.05, d - 1.0, TEAL_DK, ghost=True),
            B(-w / 2 + 0.8, 1.9, -d / 2 + 0.12, 1.0, 0.16, 0.1, BRASS), B(w / 2 - 0.8, 1.9, -d / 2 + 0.12, 1.0, 0.16, 0.1, BRASS)]


def desk_lamp(c: str = "#2f9a5a") -> List[cat.Part]:
    """A green-shaded lamp (stamp it on a desk)."""
    return [C(0.0, 0.0, 0.0, 0.7, 0.12, 0.7, BRASS, m="metal"), C(0.0, 0.12, 0.0, 0.12, 1.1, 0.12, BRASS, m="metal"), B(0.0, 1.2, 0.0, 1.5, 0.4, 0.7, c),
            B(0.0, 1.1, 0.0, 1.3, 0.1, 0.5, LAMP, m="neon", ghost=True)]


def seat(c: str = RED) -> List[cat.Part]:
    """An office chair on its one leg, facing +z."""
    return [C(0.0, 0.0, 0.0, 1.5, 0.2, 1.5, INK, m="metal"), C(0.0, 0.2, 0.0, 0.3, 1.4, 0.3, BRASS, m="metal"), B(0.0, 1.6, 0.0, 1.7, 0.3, 1.7, c), B(0.0, 1.9, -0.75, 1.6, 1.8, 0.24, c)]


def pew(w: float = 7.0, c: str = OAK, iron: str = INK) -> List[cat.Part]:
    """A long bench without a back."""
    return [B(0.0, 1.5, 0.0, w, 0.3, 1.6, c), B(-w / 2 + 0.6, 0.0, 0.0, 0.4, 1.5, 1.3, iron), B(w / 2 - 0.6, 0.0, 0.0, 0.4, 1.5, 1.3, iron)]


def cabinets(n: int, h: float = 6.0, c: str = "#7f9a78") -> List[cat.Part]:
    """A run of ``n`` filing cabinets, drawers to +z."""
    parts = []
    for k in range(n):
        x = (k - (n - 1) / 2.0) * 2.2
        parts += [B(x, 0.0, 0.0, 2.1, h, 2.4, c), B(x, 0.1, 1.22, 1.96, h - 0.2, 0.05, c, dec="po_cabinet")]
    return parts


def lockers(n: int, h: float = 7.0, c: str = RED) -> List[cat.Part]:
    parts = []
    for k in range(n):
        x = (k - (n - 1) / 2.0) * 3.0
        parts += [B(x, 0.0, 0.0, 2.9, h, 2.2, c), B(x, 0.2, 1.12, 2.76, h - 0.4, 0.05, c, dec="po_locker")]
    return parts + [B(0.0, h, 0.0, n * 3.0 + 0.2, 0.3, 2.4, INK)]


def shelves(w: float, levels: int, d: float = 2.4, c: str = OAK, gap: float = 3.4) -> List[cat.Part]:
    return fx.shelf_unit(w, levels, d=d, colour=c, gap=gap, metal=False)


def poster(b, x: float, y: float, z: float, facing: str, decal: str, w: float = 4.4, h: float = 5.4, rim: str = INK) -> None:
    """Something printed, in a thin frame flat on a wall."""
    ox, oz = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}[facing]
    turned(b, x + ox * 0.05, y, z + oz * 0.05, w + 0.4, h + 0.4, 0.1, rim, facing, collide=False)
    turned(b, x + ox * 0.14, y, z + oz * 0.14, w, h, 0.06, TILE, facing, decal=decal, collide=False)


HALL = rect(-HX, HX, HZ0, HZ1)
TELE = rect(IX0, -WX - 0.4, IZ0, -18.8)
CANT = rect(IX0, -WX - 0.4, -18.0, 6.8)
WELL = rect(IX0, -WX - 0.4, 7.6, HZ1)
COUNTER = rect(IX0, IX1, SZ + 0.4, IZ1)
PRESSROOM = rect(WX + 0.4, IX1, IZ0, -14.8)
CUSTOMS = rect(WX + 0.4, IX1, -14.0, 10.8)
CHUTE = rect(38.0, 43.0, 4.6, 9.6)         # suspicious parcels go down here


# ================================================================ the sorting hall
def _hall(b: ArenaArea, h: House) -> None:
    """The floor of the hall: the Sorter and its chutes, the sorting frames,
    the wall of small pigeonholes with its ladders, the flap board."""
    y, ceil = MM, UU - SL
    rows = [rect(-HX, -HX + 5.0, lo, hi) for lo, hi, _ in CUBBY_RUNS]
    checker(b, HALL, y, "#ffe9bf", "#f06a44", 7.0, holes=[Q] + rows, border=TEAL)
    for x0, x1, z0, z1 in ((-17.7, 17.7, CZ - 17.7, CZ - 17.06), (-17.7, 17.7, CZ + 17.06, CZ + 17.7), (-17.7, -17.06, CZ - 17.06, CZ + 17.06), (17.06, 17.7, CZ - 17.06, CZ + 17.06)):
        bx(b, x0, x1, y, y + 0.22, z0, z1, BRASS, collide=False, material="metal")
    for level, top in ((MM, ceil), (UU, AA - SL), (AA, 44.0)):
        h.dress(HALL, level, top, "#ffe0a0", dado=RED if level == MM else ("#1b8f98" if level == UU else NAVY), sides=("x+", "z-", "z+"), crown=CREAM)
        if level > MM:
            for area in (rect(-31.0, GAL_W, GAL_N, GAL_S), rect(GAL_E, HX, GAL_N, GAL_S), rect(-31.0, HX, HZ0, GAL_N), rect(-31.0, HX, GAL_S, HZ1)):
                checker(b, area, level, "#ffe9bf", "#4fb8b8" if level == UU else "#7d8fe8", 7.0)
    # small pigeonholes up the east wall, floor over floor, between the doors
    for level, doors, top in ((MM, ((-36.0, -28.0), (-5.0, 2.0), (19.0, 25.0)), ceil), (UU, ((-47.6, -16.4), (-5.0, 2.0), (19.0, 26.0)), AA - SL)):
        cursor = HZ0 + 0.6
        for a, c in list(doors) + [(HZ1 - 0.2, 0.0)]:
            n = int((a - 0.8 - cursor) // 4.0)
            if n > 0:
                wide = (a - 0.8 - cursor) / n
                bx(b, HX - 0.16, HX, level + 3.6, level + 10.4, cursor, a - 0.8, OAK, collide=False)
                for k in range(n):
                    turned(b, HX - 0.17, level + 7.0, cursor + wide * (k + 0.5), wide - 0.3, 6.4, 0.06, OAK, "x-", decal="po_holes", collide=False)
            cursor = c + 0.8
    for z in (-15.0, 9.0):                 # the ladders that run along them
        for dz in (-0.9, 0.9):
            bx(b, HX - 1.0, HX - 0.7, y, y + 10.6, z + dz - 0.15, z + dz + 0.15, HONEY)
        for k in range(6):
            bx(b, HX - 0.95, HX - 0.75, y + 1.5 + k * 1.6, y + 1.75 + k * 1.6, z - 0.75, z + 0.75, OAK)
        bx(b, HX - 1.1, HX - 0.17, y + 10.6, y + 10.9, z - 1.2, z + 1.2, BRASS, material="metal")
    # the Sorter: it takes them all in on the left and has not let one out since 1911
    bx(b, -15.0, 15.0, y, y + 0.6, -38.6, -31.0, INK)
    bx(b, -14.0, 14.0, y + 0.6, y + 4.4, -37.6, -32.0, RED)
    bx(b, -14.2, 14.2, y + 4.4, y + 4.9, -37.8, -31.8, BRASS, material="metal")
    bx(b, -11.0, 11.0, y + 4.9, y + 9.2, -36.8, -32.8, TEAL)
    bx(b, -11.3, 11.3, y + 9.2, y + 9.7, -37.1, -32.5, BRASS, material="metal")
    for k in range(5):
        x = -8.8 + k * 4.4
        turned(b, x, y + 7.0, -32.7, 3.4, 3.4, 0.2, OAK, "z+", decal="po_holes")
        turned(b, x, y + 7.0, -36.9, 3.4, 3.4, 0.2, OAK, "z-", decal="po_holes")
        for z, o in ((-32.0, 1.0), (-37.6, -1.0)):
            bx(b, x - 1.3, x + 1.3, y + 1.0, y + 3.4, min(z, z + o * 0.12), max(z, z + o * 0.12), INK)
            bx(b, x - 1.5, x + 1.5, y + 0.6, y + 1.0, min(z, z + o * 0.8), max(z, z + o * 0.8), BRASS, material="metal")
    for sx in (-1.0, 1.0):
        b.cyl([sx * 12.6, y + 6.6, -34.8], [2.0, 3.4, 2.0], BRASS, material="metal")
        b.sphere([sx * 12.6, y + 8.4, -34.8], [1.9, 1.9, 1.9], AMBER, material="neon", collide=False)
    bx(b, -6.4, 6.4, y + 9.7, y + 12.0, -35.2, -34.4, INK)
    plaque(b, 0.0, y + 10.9, -34.4, "THE SORTER", "z+", 1.5)
    plaque(b, 0.0, y + 10.9, -35.2, "THE SORTER", "z-", 1.5)
    # sorting frames either side of the way through, and one by each long wall
    for x in (-19.0, 19.0):
        for z in (16.0, 23.6):
            stamp(b, frame_of_holes(9.0), x, z, y)
    stamp(b, frame_of_holes(8.0), 22.6, -11.6, y, 1)
    stamp(b, frame_of_holes(8.0), -23.0, -31.4, y, 1)
    # the flap board, hung from the east gallery where the whole hall can see it
    bx(b, GAL_E - 1.0, GAL_E - 0.55, UU + 4.0, UU + 10.6, -10.0, 12.0, INK)
    bx(b, GAL_E - 1.1, GAL_E - 0.5, UU + 10.6, UU + 11.2, -10.4, 12.4, BRASS, material="metal")
    bx(b, GAL_E - 1.1, GAL_E - 0.5, UU + 3.6, UU + 4.0, -10.4, 12.4, BRASS, material="metal")
    for z in (-9.0, 11.0):
        bx(b, GAL_E - 0.9, GAL_E - 0.6, UU, UU + 3.6, z - 0.2, z + 0.2, BRASS, material="metal")
    # what each door leads to, from the hall
    for level, side, z, text in ((MM, "x-", -30.5, "TELEGRAPH OFFICE"), (MM, "x-", -4.5, "CANTEEN"), (MM, "x-", 20.5, "STAIRS"),
                                 (MM, "x+", -32.0, "STAMP PRESS"), (MM, "x+", -1.5, "CUSTOMS"), (MM, "x+", 22.0, "INSPECTORS"),
                                 (UU, "x-", -30.5, "READING ROOM"), (UU, "x-", -4.5, "UNIFORMS"), (UU, "x-", 20.5, "STAIRS"),
                                 (UU, "x+", -1.5, "STAMP MUSEUM"), (UU, "x+", 22.5, "STAMP MUSEUM"), (AA, "x-", -30.5, "RETURNED GOODS"),
                                 (AA, "x-", -4.5, "LOST UMBRELLAS"), (AA, "x-", 20.5, "STAIRS"), (AA, "x+", -32.0, "ROOF"), (AA, "x+", 22.5, "PIGEON LOFT")):
        plaque(b, -HX if side == "x-" else HX, level + 10.6, z, text, "x+" if side == "x-" else "x-", min(1.0, 8.6 / (0.78 * len(text))))
    for level, x, text in ((MM, 27.5, "COUNTER HALL"), (UU, 0.0, "POSTMASTER GENERAL"), (UU, -29.5, "FORMS"), (UU, 29.5, "DORMITORY"), (AA, 0.0, "CLOCK ROOM")):
        plaque(b, x, level + 10.6, HZ1, text, "z-", min(1.0, 11.0 / (0.78 * len(text))))
    for x in (-25.0, 0.0, 25.0):
        plaque(b, x, MM + 10.72, HZ0, "DOCKS", "z+", 0.7)
    # lamps: under the galleries, and long pendants down the void
    for level, top in ((MM, ceil), (UU, AA - SL)):
        for z in (-31.0, -5.0, 20.0):
            lamp(b, -27.6, z, top, 1.6, 1.1, floor=level)
        for z in (-38.0, -16.0, 6.0, 22.0):
            lamp(b, 32.0, z, top, 1.6, 1.1, floor=level)
        for x in (-16.0, 0.0, 16.0):
            lamp(b, x, -45.6, top, 1.6, 1.1, floor=level)
            lamp(b, x, 30.0, top, 1.6, 1.1, floor=level)
    for z in (-14.0, 12.0):
        for x in (-20.4, 22.6):
            lamp(b, x, z + (4.0 if x > 0 else 0.0), 49.4, 13.0 if x < 0 else 9.0, 2.0)
    for x in (-19.0, 19.0):
        for level in (MM, UU):
            sconce(b, x, level + 6.6, HZ1, "z-", 4.4, 4.0)


# ================================================================ the west wing
LAND = ["..............................", ".####..####.......#.....##....", "..###########...####.########.", "..#########.....#############.", "...######......#############..",
        "....###.......####.#########..", "....##.........####..#####.#..", ".....##.......######..###.....", "......####....#####....##.....", "......#####....####......##...",
        ".......###......##......####..", ".......##.......#........##...", ".......#......................", ".............................."]


def _telegraph(b: ArenaArea, h: House) -> None:
    """The telegraph office: operators at their keys, the world on the wall in
    lamps, the tape coming out faster than anybody can read it."""
    y, top = MM, UU - SL
    checker(b, TELE, y, "#bfe6dc", TEAL, 4.0, border=INK)
    h.dress(TELE, y, top, "#ffd98c", dado=TEAL)
    for x, z in ((-58.0, -45.6), (-50.0, -45.6), (-42.6, -45.6), (-58.0, -37.6), (-50.0, -37.6)):
        stamp(b, desk(6.0, 2.8), x, z, y)
        stamp(b, desk_lamp(), x - 2.2, z + 0.4, y + 3.0)
        stamp(b, seat(TEAL), x, z + 3.0, y, 2)
    # the world, in lamps
    wx, top_y, cell = -WX - 0.4, y + 10.4, 0.5
    turned(b, wx - 0.1, y + 7.0, -41.6, 13.6, 7.2, 0.09, NAVY, "x-", collide=False)
    turned(b, wx - 0.05, y + 7.0, -41.6, 14.4, 8.0, 0.1, BRASS, "x-", collide=False, material="metal")
    for j, row in enumerate(LAND):
        i = 0
        while i < len(row):
            if row[i] == "#":
                k = i
                while k < len(row) and row[k] == "#":
                    k += 1
                z0, z1 = -41.6 - 6.4 + i * 0.43, -41.6 - 6.4 + k * 0.43
                bx(b, wx - 0.19, wx - 0.14, top_y - (j + 1) * 0.5, top_y - j * 0.5 - 0.04, z0, z1, "#4fd0b0", collide=False)
                i = k
            else:
                i += 1
    plaque(b, wx, y + 1.9, -41.6, "ALL LINES BUSY STOP", "x-", 0.9)
    # the supervisor on a dais, the tube station in the corner, wires overhead
    slab(b, rect(-42.6, -37.4, -25.0, -19.2), y + 1.0, 1.0, WALNUT, studs=True)
    stamp(b, desk(4.6, 2.4), -40.0, -23.4, y + 1.0, 2)
    plaque(b, -41.6, y + 8.4, -18.8, "SILENCE STOP", "z-", 0.9)
    for k, x in enumerate((-61.6, -59.8, -58.0)):
        b.cyl([x, (y + top) / 2.0, -20.2], [1.0, top - y, 1.0], (BRASS, "#cfeaff", BRASS)[k], material="metal" if k % 2 == 0 else "glass", alpha=1.0 if k % 2 == 0 else 0.5)
        bx(b, x - 0.8, x + 0.8, y + 3.2, y + 4.8, -21.0, -19.4, RED)
    for x in (-58.0, -50.0, -42.6):
        for z in (-45.6, -33.0):
            lamp(b, x, z, top, 1.5, 1.2, floor=y)
    for x, z, key, yy, q in ((-56.4, -45.6, "telegraph", 3.0, 0), (-49.4, -45.4, "telegraph", 3.0, 0), (-49.0, -37.6, "telegraph", 3.0, 0), (-41.2, -45.6, "in_tray", 3.0, 0),
                             (-56.6, -37.6, "telephone", 3.0, 0), (-39.0, -23.4, "typewriter", 4.0, 2), (-61.0, -27.0, "tube_canister", 0.0, 0), (-59.4, -24.6, "tube_canister", 0.0, 0),
                             (-44.6, -35.6, "sorter_stool", 0.0, 0), (-61.4, -41.4, "bin", 0.0, 0), (-43.6, -20.8, "globe", 0.0, 0), (-38.4, -36.2, "rubber_plant", 0.0, 0), (-61.2, -33.0, "mail_crate", 0.0, 1)):
        place(b, key, x, z, y + yy, q)
    room(b, "the telegraph office", TELE, y, y + 8.0, (-45.0, y, -30.5))


def _canteen(b: ArenaArea, h: House) -> None:
    """The staff canteen: the hatch and its urn, long tables, soup."""
    y, top = MM, UU - SL
    checker(b, CANT, y, "#ffe27a", "#79cdb4", 3.0, border="#2f8f7a")
    h.dress(CANT, y, top, "#b8f4d8", dado="#ffb03a")
    # the hatch: a counter across the north-east corner, shelves behind it
    stamp(b, fx.counter(8.6, 2.6, body="#fff0d2", top=INK, doors="#79cdb4"), -41.2, -11.9, y)
    bx(b, -45.8, -45.4, y, y + 8.6, -13.2, -10.6, "#2f8f7a")
    bx(b, -45.8, -36.8, y + 8.6, y + 9.2, -13.4, -10.4, "#2f8f7a")
    stamp(b, shelves(7.0, 2, d=1.4, c="#fff0d2"), -41.0, -17.2, y)
    poster(b, -41.0, y + 8.6, -18.0, "z+", "po_menu", 5.6, 3.6, OAK)
    plaque(b, -41.0, y + 9.95, -10.4, "SOUP", "z+", 1.1, "#ffe27a", "#2f8f7a")
    for x, z, q in ((-57.4, 2.0, 0), (-58.0, -14.6, 0), (-40.6, 4.0, 1)):
        w = 8.0 if q == 0 else 5.6
        stamp(b, fx.table(w, 3.0, top="#fff0d2", legs=INK), x, z, y, q)
        for o in (-2.4, 2.4):
            stamp(b, pew(w - 1.0, "#e85a40"), x + (0.0 if q == 0 else o), z + (o if q == 0 else 0.0), y, q)
    for x, z in ((-57.4, 2.0), (-58.0, -14.6), (-41.0, 3.0), (-48.0, -7.0)):
        lamp(b, x, z, top, 1.5, 1.4, floor=y)
    poster(b, IX0, y + 6.6, -15.6, "x+", "po_poster1", 4.0, 4.8)
    for x, z, key, yy, q in ((-39.6, -11.8, "tea_urn", 3.2, 0), (-42.3, -12.2, "stock_pot", 3.2, 0), (-44.4, -11.6, "counter_bell", 3.2, 0), (-55.4, 2.0, "teacups", 3.0, 0), (-59.6, 2.0, "pie", 3.0, 0),
                             (-59.8, -14.6, "stock_pot", 3.0, 0), (-56.0, -14.6, "postie_cap", 3.0, 0), (-40.6, 5.2, "coffee_pot", 3.0, 0), (-52.4, 5.4, "bin", 0.0, 0), (-61.4, -2.6, "rubber_plant", 0.0, 0),
                             (-38.2, -16.0, "flour_sack", 0.0, 0), (-43.0, -17.2, "stock_pot", 3.7, 0), (-39.0, -17.2, "cookie_jar", 3.7, 0), (-47.6, -15.6, "sorter_stool", 0.0, 0), (-61.6, 5.4, "umbrella_stand", 0.0, 0)):
        place(b, key, x, z, y + yy, q)
    room(b, "the canteen", CANT, y, y + 8.0, (-48.0, y, -4.6))


def _well(b: ArenaArea, h: House) -> None:
    """The west stair, basement to attic, and its landings."""
    checker(b, WELL, MM, "#fff0d2", "#c85a4a", 4.0, holes=[STAIR], border=NAVY)
    checker(b, WELL, UU, "#fff0d2", "#5a86d8", 4.0, holes=[STAIR], border=RED)
    checker(b, WELL, AA, HONEY, "#b8783e", 4.0, holes=[STAIR])
    checker(b, WELL, BB, "#a8b4c8", "#7888a4", 4.0)
    for y0, y1, casing in ((BB, MM, TEAL), (MM, UU, RED), (UU, AA, NAVY)):
        stair(b, "z", STAIR[3], STAIR[2], STAIR[0], STAIR[1], y0, y1, CREAM, 10, open_side=1.0)
        if y1 != AA:
            balus(b, "z", STAIR[1] + 0.3, STAIR[2], STAIR[3], y1)
    balus(b, "z", STAIR[1] + 0.3, STAIR[2], STAIR[3], AA)
    balus(b, "x", STAIR[3] + 0.3, STAIR[0], STAIR[1] + 0.5, AA)
    for y, top, c, dado in ((BB, MM - SL, "#ffcf8a", TEAL), (MM, UU - SL, "#ffdc96", RED), (UU, AA - SL, "#c4dcff", "#2f55c8")):
        h.dress(WELL, y, top, c, dado=dado)
        lamp(b, -45.0, 20.6, top, 2.0, 1.5, floor=y)
        lamp(b, -53.0, 31.0, top, 1.6, 1.0, floor=y)
    lamp(b, -45.0, 20.6, 40.2, 2.4, 1.4, floor=AA)
    poster(b, IX0, MM + 7.4, 10.2, "x+", "po_poster2")
    poster(b, -WX - 0.4, MM + 6.0, 29.0, "x-", "po_poster3")
    poster(b, -WX - 0.4, UU + 6.0, 12.4, "x-", "po_poster1")
    poster(b, -WX - 0.4, BB + 6.0, 12.0, "x-", "po_poster2")
    for x, z, key, yy, q in ((-40.0, 11.4, "bicycle", MM, 1), (-40.0, 14.6, "bicycle", MM, 1), (-39.0, 27.6, "ticket_machine", MM, 3), (-54.6, 31.4, "umbrella_stand", MM, 0),
                             (-54.4, 9.2, "wanted_board", MM, 0), (-38.8, 10.0, "rubber_plant", UU, 0), (-39.4, 28.8, "wanted_board", UU, 3), (-54.6, 9.6, "bin", UU, 0),
                             (-39.4, 27.0, "parcel_stack", UU, 0), (-39.0, 11.4, "mail_trolley", AA, 0), (-54.0, 31.6, "parcel_tall", AA, 0), (-39.6, 30.6, "cello_case", AA, 3),
                             (-39.4, 9.8, "mail_trolley", BB, 1), (-40.6, 28.0, "parcel_stack", BB, 0), (-54.4, 10.0, "mail_crate", BB, 0)):
        place(b, key, x, z, yy, q)


# ================================================================ the east wing
def _press(b: ArenaArea, h: House) -> None:
    """The stamp press: a rubber stamp as big as a cottage in its gantry over
    a parcel nearly as big, ink by the vat, racks of smaller ones."""
    y, top = MM, 28.2
    checker(b, PRESSROOM, y, "#ffd9a0", "#b01c28", 4.0, border=INK)
    h.dress(PRESSROOM, y, top, "#ffc98a", dado="#a01c30", dado_h=4.4)
    cx, cz = 50.5, -33.0
    slab(b, rect(cx - 7.6, cx + 7.6, cz - 7.6, cz + 7.6), y + 1.1, 1.1, SLATE, studs=True)
    slab(b, rect(cx - 6.0, cx + 6.0, cz - 6.0, cz + 6.0), y + 2.2, 1.1, INK, studs=True)
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            bx(b, cx + sx * 6.8 - 0.7, cx + sx * 6.8 + 0.7, y + 1.1, 25.6, cz + sz * 6.8 - 0.7, cz + sz * 6.8 + 0.7, BRASS, material="metal")
        bx(b, cx + sx * 6.8 - 0.9, cx + sx * 6.8 + 0.9, 25.6, 27.2, cz - 7.8, cz + 7.8, RED)
    bx(b, cx - 5.9, cx + 5.9, 25.6, 27.2, cz - 1.6, cz + 1.6, RED)
    b.cyl([cx, 26.4, cz], [3.6, 2.6, 3.6], BRASS, material="metal")
    # the parcel under it: solid, and very sorry for itself
    bx(b, cx - 3.8, cx + 3.8, y + 2.2, y + 6.2, cz - 3.4, cz + 3.4, PAPER)
    bx(b, cx - 0.4, cx + 0.4, y + 2.2, y + 6.3, cz - 3.5, cz + 3.5, STRING)
    bx(b, cx - 3.9, cx + 3.9, y + 2.2, y + 6.26, cz - 0.4, cz + 0.4, STRING)
    turned(b, cx + 2.0, y + 4.2, cz + 3.52, 2.8, 2.2, 0.12, TILE, "z+", decal="po_label")
    plaque(b, cx + 2.0, y + 12.2, -14.8, "THE GREAT STAMP", "z-", 1.6)
    # ink: two vats and the pipes to them; the belt and its little stampers
    for x, c in ((59.8, "#e0303a"), (55.6, "#2f55c8")):
        b.cyl([x, y + 2.0, -46.4], [3.6, 4.0, 3.6], IRON, material="metal")
        b.cyl([x, y + 4.05, -46.4], [3.0, 0.1, 3.0], c, material="neon", collide=False)
        b.cyl([x, (y + 4.2 + top) / 2.0 + 2.6, -47.8], [0.7, top - y - 9.4, 0.7], BRASS, material="metal")
    bx(b, 37.6, 52.6, y + 2.2, y + 3.0, -47.8, -44.8, INK)
    for x in (38.4, 45.1, 51.8):
        bx(b, x - 0.4, x + 0.4, y, y + 2.2, -47.4, -45.2, BRASS, material="metal")
    for x in (41.0, 45.0, 49.0):
        bx(b, x - 0.8, x + 0.8, y + 8.0, y + 9.4, -48.8, -45.4, RED)
        b.cyl([x, y + 9.8, -46.2], [1.0, 0.8, 1.0], BRASS, material="metal")
    # racks of stamps down the east wall
    stamp(b, shelves(10.0, 2, d=2.0, c=WALNUT), 61.6, -26.0, y, 3)
    for k, z in enumerate((-29.6, -27.2, -24.8, -22.4)):
        stamp(b, [B(0.0, 0.0, 0.0, 1.4, 0.3, 1.1, RUBY), B(0.0, 0.3, 0.0, 1.2, 0.3, 0.9, BRASS), C(0.0, 0.6, 0.0, 0.4, 0.7, 0.4, WALNUT), S(0.0, 1.2, 0.0, 1.0, 0.9, 1.0, (RED, TEAL, NAVY, OAK)[k])], 61.7, z, y + 3.7, 3)
    for x, z in ((41.4, -20.0), (59.4, -20.0), (41.0, -40.0)):
        lamp(b, x, z, UU - SL if x < 42.0 else top, 1.8 if x < 42.0 else 12.0, 1.3, floor=y)
    # the balcony over the west side
    checker(b, rect(WX + 0.4, 42.0, IZ0, -14.8), UU, "#ffd9a0", "#b01c28", 2.6)
    balus(b, "z", 41.7, IZ0, -14.8, UU)
    for x, z, key, yy, q in ((61.6, -28.6, "date_stamp", y + 0.3, 3), (61.6, -24.0, "ink_pad", y + 0.3, 3), (39.4, -18.0, "parcel_stack", y, 0), (44.0, -17.0, "mail_trolley", y, 1), (58.6, -17.6, "parcel_tall", y, 0),
                             (61.2, -33.0, "date_stamp", y, 0), (61.0, -41.4, "ink_pad", y, 1), (38.4, -40.2, "mail_crate", y, 1), (54.4, -17.0, "parcel", y, 0), (39.6, -26.0, "date_stamp", y, 0),
                             (38.2, -46.0, "ink_pad", UU, 0), (39.0, -20.4, "sorter_stool", UU, 0), (58.0, -43.0, "fire_extinguisher", y, 0)):
        place(b, key, x, z, yy, q)
    room(b, "the stamp press", PRESSROOM, y, y + 8.0, (46.0, y, -20.0))


def _customs(b: ArenaArea, h: House) -> None:
    """Customs: the counter, the cage of confiscated things, a crate with
    air holes, and the chute for anything that ticks."""
    y, top = MM, UU - SL
    checker(b, CUSTOMS, y, "#e8dca0", "#5f8a58", 4.0, holes=[CHUTE], border=INK)
    h.dress(CUSTOMS, y, top, "#ffe08a", dado="#3f8a58")
    # the counter, with its scales and its question
    stamp(b, fx.counter(8.0, 2.8, body="#3f6a4a", top=OAK, doors="#5f8a58"), 41.6, -10.6, y)
    plaque(b, 41.0, y + 8.6, -14.0, "ANYTHING TO", "z+", 0.9, TILE, "#3f6a4a")
    plaque(b, 41.0, y + 7.2, -14.0, "DECLARE?", "z+", 0.9, TILE, "#3f6a4a")
    # the cage: brass bars from floor to ceiling, its gate standing open
    x0, x1, z0, z1 = 54.4, IX1, 2.6, 10.8
    for k in range(9):
        z = z0 + (z1 - z0) * k / 8.0
        if not 5.0 < z < 9.0:
            bx(b, x0 - 0.12, x0 + 0.12, y, y + 9.0, z - 0.12, z + 0.12, BRASS, material="metal")
    for k in range(9):
        x = x0 + (x1 - x0) * k / 8.0
        bx(b, x - 0.12, x + 0.12, y, y + 9.0, z0 - 0.12, z0 + 0.12, BRASS, material="metal")
    bx(b, x0 - 0.2, x0 + 0.2, y + 9.0, y + 9.4, z0 - 0.2, z1, BRASS, material="metal")
    bx(b, x0 + 0.2, x1, y + 9.0, y + 9.4, z0 - 0.2, z0 + 0.2, BRASS, material="metal")
    plaque(b, 58.6, y + 8.4, z0 - 0.14, "CONFISCATED", "z-", 0.8, "#ff8a6a", RED)
    stamp(b, shelves(6.6, 2, d=1.8, c=WALNUT), 61.8, 6.8, y, 3)
    # LIVE (PROBABLY): it has been in there since spring
    bx(b, 57.2, 62.2, y, y + 4.6, -13.4, -8.8, OAK)
    for z in (-12.6, -11.1, -9.6):
        bx(b, 57.0, 57.2, y + 0.4, y + 4.2, z - 0.3, z + 0.3, WALNUT)
    bx(b, 57.0, 62.4, y + 4.6, y + 5.0, -13.6, -8.6, WALNUT)
    bx(b, 57.06, 57.2, y + 2.4, y + 3.4, -12.3, -9.9, INK, collide=False)
    plaque(b, 59.0, y + 7.6, -14.0, "LIVE", "z+", 1.2, "#ff8a6a", RED)
    plaque(b, 59.0, y + 6.1, -14.0, "PROBABLY", "z+", 0.8, "#ff8a6a", RED)
    # the chute, kerbed and striped, for suspicious parcels
    cx0, cx1, cz0, cz1 = CHUTE
    for a, c, d, e in ((cx0 - 0.5, cx1 + 0.5, cz0 - 0.5, cz0), (cx0 - 0.5, cx1 + 0.5, cz1, cz1 + 0.5), (cx0 - 0.5, cx0, cz0, cz1), (cx1, cx1 + 0.5, cz0, cz1)):
        bx(b, a, c, y, y + 0.7, d, e, AMBER)
    plaque(b, WX + 0.4, y + 7.2, 7.1, "SUSPICIOUS", "x+", 0.8, AMBER)
    plaque(b, WX + 0.4, y + 6.0, 7.1, "PARCELS", "x+", 0.8, AMBER)
    for x, z in ((41.6, -7.4), (49.5, -2.0), (58.6, 6.6), (41.0, 3.4)):
        lamp(b, x, z, top, 1.5, 1.3, floor=y)
    for x, z, key, yy, q in ((39.6, -10.6, "letter_scales", 3.2, 0), (44.4, -10.6, "typewriter", 3.2, 0), (42.0, -10.6, "counter_bell", 3.2, 0), (61.8, 5.0, "idol", 0.3, 3), (61.8, 8.6, "idol", 3.7, 3),
                             (61.8, 6.4, "urn", 3.7, 0), (57.6, 9.8, "lute", 0.0, 2), (60.0, 4.0, "stuffed_penguin", 0.0, 0), (56.0, 3.8, "treasure_chest", 0.0, 0), (44.6, 9.4, "cello_case", 0.0, 0),
                             (38.0, -7.0, "suitcase", 0.0, 1), (55.4, -12.6, "school_trunk", 0.0, 0), (54.4, 1.0, "suitcase", 0.0, 0), (44.6, -13.0, "parcel_lamp", 0.0, 0)):
        place(b, key, x, z, y + yy, q)
    room(b, "customs", CUSTOMS, y, y + 8.0, (49.5, y, -3.0))


def _pen(b: ArenaArea, h: House) -> None:
    """The postal inspectors' office, where the seekers count to a hundred:
    three doors, a wall of evidence, a great deal of string."""
    y, top = MM, UU - SL
    checker(b, PEN, y, "#d8c8f0", "#5a4a9a", 4.0, border=INK)
    h.dress(PEN, y, top, "#f2d4ff", dado="#4a3a94")
    turned(b, IX1 - 0.07, y + 7.0, 14.6, 4.6, 5.0, 0.12, "#b8884e", "x-", collide=False)
    # the evidence: photographs, string, one conclusion
    for k, (z, yy, d) in enumerate(((13.4, 8.4, "po_wanted"), (15.6, 8.0, "po_label"), (13.6, 5.8, "po_stamp3"), (15.7, 5.6, "po_env3"))):
        turned(b, IX1 - 0.14, y + yy, z, 1.5, 1.6, 0.06, TILE, "x-", decal=d, collide=False)
    stamp(b, desk(6.0, 3.0), 59.4, 24.0, y, 1)
    stamp(b, desk_lamp("#c83a2a"), 59.4, 26.2, y + 3.0, 1)
    stamp(b, seat(NAVY), 61.6, 24.0, y, 3)
    stamp(b, lockers(3, c="#4a3a94"), 57.2, 32.4, y, 2)
    stamp(b, pew(8.0), 39.0, 14.6, y, 1)
    plaque(b, 57.4, y + 9.2, 11.6, "TRUST NO PARCEL", "z+", 0.8)
    poster(b, WX + 0.4, y + 6.4, 14.6, "x+", "po_wanted", 4.2, 5.0)
    poster(b, WX + 0.4, y + 6.4, 29.4, "x+", "po_poster3")
    for x, z in ((44.0, 18.0), (55.0, 22.6), (44.0, 29.0)):
        lamp(b, x, z, top, 1.5, 1.3, floor=y)
    pen_door(b, "z", WX, 19.0, 25.0, y, y + HEAD, P, NAVY, key="pen")
    pen_door(b, "x", 11.2, 46.0, 52.0, y, y + HEAD, P, NAVY, key="pen_customs")
    pen_door(b, "x", SZ, 46.0, 52.0, y, y + HEAD, P, NAVY, key="pen_counter")
    for x, z, key, yy, q in ((59.4, 22.4, "telephone", 3.0, 3), (39.4, 31.4, "hat_stand", 0.0, 0), (61.4, 18.6, "form_tower", 0.0, 0), (54.4, 12.8, "wanted_board", 0.0, 0)):
        place(b, key, x, z, y + yy, q)


# ================================================================ the counter hall
def _counter(b: ArenaArea, h: House) -> None:
    """The public's side of it: a long counter with a grille for every kind
    of regret, writing desks, telephone boxes, scales for elephants; behind
    the counter the stair down to the dead letters."""
    y, top = MM, UU - SL
    checker(b, COUNTER, y, "#fff0d2", "#2c3f8a", 5.6, holes=[QUAY_STAIR, TUBE], border=BRASS_DK)
    h.dress(COUNTER, y, top, "#ffdc96", dado="#d8382e", crown=CREAM)
    # the counter: two runs either side of the way through
    signs = (("STAMPS", "REGRETS", "HOPE", "PARCELS", "GHOSTS"), ("MOANING", "MIRACLES", "STRING", "THE REST", "CLOSED"))
    for run, (x0, x1) in enumerate(((-46.0, -9.5), (9.5, 46.0))):
        bx(b, x0, x1, y, y + 0.5, 45.6, 48.4, INK)
        bx(b, x0, x1, y + 0.5, y + 3.1, 45.9, 48.1, "#17636c")
        bx(b, x0 - 0.2, x1 + 0.2, y + 3.1, y + 3.5, 45.4, 48.7, OAK)
        bx(b, x0, x1, y + 8.2, y + 9.8, 46.4, 47.6, INK)
        bx(b, x0, x1, y + 9.8, y + 10.1, 46.2, 47.8, BRASS, material="metal")
        n = 5
        w = (x1 - x0) / n
        for k in range(n + 1):
            x = min(x1 - 0.4, max(x0 + 0.4, x0 + w * k))
            bx(b, x - 0.4, x + 0.4, y + 3.5, y + 8.2, 46.5, 47.5, BRASS, material="metal")
        for k in range(n):
            x = x0 + w * (k + 0.5)
            plaque(b, x, y + 9.0, 47.6, signs[run][k], "z+", 0.84)
            for j in range(5):                 # the grille, with its hatch
                gx = x - w / 2 + 0.4 + (w - 0.8) * (j + 0.5) / 5.0
                low = y + (5.4 if 0 < j < 4 else 3.5)
                bx(b, gx - 0.07, gx + 0.07, low, y + 8.2, 46.93, 47.07, BRASS, material="metal")
            bx(b, x - w * 0.18, x + w * 0.18, y + 5.3, y + 5.45, 46.8, 47.2, BRASS, material="metal")
            bx(b, x - w * 0.36, x + w * 0.36, y + 0.9, y + 2.7, 48.1, 48.2, "#22909a", collide=False)
    # columns, the medallion in the floor, lamps
    for x in (-50.0, -34.0, 22.0, 34.0, 50.0):
        column(b, x, 57.2, y, top, 2.0, TILE)
    b.cyl([0.0, y + 0.2, 52.0], [13.0, 0.12, 13.0], BRASS, material="metal", collide=False)
    b.cyl([0.0, y + 0.27, 52.0], [12.0, 0.1, 12.0], "#b01c28", collide=False)
    b.box([0.0, y + 0.37, 52.0], [10.4, 10.4, 0.02], GOLD, r=[-math.pi / 2.0, 0.0, 0.0], alpha=-1.0, decal="po_crest", collide=False)
    for x in (-54.0, -40.0, -27.0, -9.0, 9.0, 27.0, 40.0, 54.0):
        lamp(b, x, 53.0, top, 1.6, 1.5, floor=y)
    for x in (-42.0, -12.0, 14.0, 40.0):
        lamp(b, x, 40.6, top, 1.4, 1.1, floor=y)
    # the west bay: three telephone boxes, writing desks nobody can write at
    for z in (38.6, 45.2, 58.8):
        for dz in (-2.5, 2.5):
            bx(b, IX0, IX0 + 4.6, y, y + 8.4, z + dz - 0.25, z + dz + 0.25, RED)
        bx(b, IX0, IX0 + 4.9, y + 8.4, y + 9.3, z - 2.9, z + 2.9, RED)
        plaque(b, IX0 + 4.9, y + 8.85, z, "PHONE", "x+", 0.6, TILE, RED_DK)
        bx(b, IX0 + 0.05, IX0 + 0.9, y + 3.0, y + 5.4, z - 0.9, z + 0.9, INK)
    for x in (-51.6, -43.0, -28.0):
        stamp(b, [B(0.0, 0.0, 0.0, 6.4, 0.3, 2.4, INK), B(0.0, 0.3, 0.0, 5.6, 3.2, 1.0, "#c8382e"), B(0.0, 3.5, 0.0, 6.8, 0.3, 3.0, OAK), B(0.0, 3.8, 0.0, 6.4, 1.2, 0.2, BRASS, m="metal"),
                  C(-2.6, 3.8, 0.8, 0.5, 0.5, 0.5, INK), C(2.6, 3.8, 0.8, 0.5, 0.5, 0.5, INK)], x, 53.6, y)
    # the east bay: the parcel scales, for the larger regret
    slab(b, rect(54.0, IX1 - 0.3, 49.6, 57.0), y + 0.7, 0.7, IRON, studs=True)
    bx(b, 57.2, 59.8, y + 0.7, y + 7.0, 57.0, 58.4, RED)
    b.cyl([58.5, y + 8.6, 57.7], [1.0, 3.2, 1.0], BRASS, material="metal")
    plaque(b, 58.5, y + 5.6, 57.0, "NO", "z-", 0.8, TILE, INK)
    plaque(b, 58.5, y + 4.4, 57.0, "WHALES", "z-", 0.5, TILE, INK)
    # the express tube comes through from upstairs in its glass
    x0, x1, z0, z1 = TUBE
    for a, c, d, e in ((x0 - 0.4, x1 + 0.4, z0 - 0.4, z0), (x0 - 0.4, x1 + 0.4, z1, z1 + 0.4), (x0 - 0.4, x0, z0, z1), (x1, x1 + 0.4, z0, z1)):
        bx(b, a, c, y, top, d, e, "#bfe8ff", material="glass", alpha=0.24)
    for yy in (y + 0.4, y + 5.4, top - 0.4):
        for a, c, d, e in ((x0 - 0.6, x1 + 0.6, z0 - 0.6, z0 - 0.4), (x0 - 0.6, x1 + 0.6, z1 + 0.4, z1 + 0.6), (x0 - 0.6, x0 - 0.4, z0 - 0.4, z1 + 0.4), (x1 + 0.4, x1 + 0.6, z0 - 0.4, z1 + 0.4)):
            bx(b, a, c, yy - 0.4, yy + 0.4, d, e, BRASS, material="metal")
    # the stair down to the quay
    stair(b, "x", QUAY_STAIR[1], QUAY_STAIR[0], QUAY_STAIR[2], QUAY_STAIR[3], MM, BB, NAVY, 10)
    balus(b, "x", QUAY_STAIR[3] + 0.3, QUAY_STAIR[0], QUAY_STAIR[1], y)
    balus(b, "z", QUAY_STAIR[0] - 0.3, QUAY_STAIR[2], QUAY_STAIR[3] + 0.5, y)
    plaque(b, -28.0, y + 8.8, SZ + 0.4, "TO THE DEAD LETTERS", "z+", 1.0, "#bfe0ff", NAVY)
    # the public's bits and pieces
    for x, z, key, yy, q in ((-8.0, 58.6, "ticket_machine", 0.0, 0), (8.0, 58.6, "stanchion", 0.0, 0), (7.6, 52.0, "stanchion", 0.0, 0), (-8.4, 52.0, "stanchion", 0.0, 0),
                             (-51.6, 54.2, "ink_pad", 3.8, 0), (-42.0, 54.2, "letter_bundle", 3.8, 0), (-28.0, 54.3, "glue_pot", 3.8, 0), (-38.6, 47.2, "closed_sign", 3.5, 0), (-24.0, 47.4, "counter_bell", 3.5, 0),
                             (16.8, 47.4, "letter_scales", 3.5, 0), (31.4, 47.4, "string_ball", 3.5, 0), (42.4, 47.4, "closed_sign", 3.5, 0), (57.0, 53.0, "parcel_lamp", 0.7, 0), (60.6, 51.4, "parcel_long", 0.7, 0),
                             (36.0, 60.8, "complaints_box", 0.0, 2), (-60.4, 52.0, "rubber_plant", 0.0, 0), (46.0, 60.4, "post_box", 0.0, 2), (-24.0, 60.6, "post_box", 0.0, 2), (12.4, 37.0, "mail_trolley", 0.0, 1),
                             (-13.0, 37.6, "parcel_stack", 0.0, 0), (35.6, 37.0, "form_tower", 0.0, 0), (41.0, 40.0, "sorter_stool", 0.0, 0), (-40.0, 42.6, "sorter_stool", 0.0, 0), (60.6, 38.0, "parcel_tall", 0.0, 0), (27.0, 60.8, "rubber_plant", 0.0, 0)):
        place(b, key, x, z, y + yy, q)
    room(b, "the counter hall", COUNTER, y, y + 8.0, (0.0, y, 57.6))


# ================================================================ the upper floor
FORMS = rect(IX0, -24.8, SZ + 0.4, IZ1)
OFFICE = rect(-24.0, 24.0, SZ + 0.4, IZ1)
DORM = rect(24.8, IX1, SZ + 0.4, IZ1)
MUSEUM = rect(WX + 0.4, IX1, -14.0, HZ1)


def capes(w: float, colours: Sequence[str]) -> List[cat.Part]:
    """A rail of capes and tunics on a wheeled stand."""
    parts = [B(-w / 2 + 0.2, 0.0, 0.0, 0.3, 6.4, 0.3, BRASS, m="metal"), B(w / 2 - 0.2, 0.0, 0.0, 0.3, 6.4, 0.3, BRASS, m="metal"), B(0.0, 6.4, 0.0, w, 0.25, 0.3, BRASS, m="metal"), B(0.0, 0.0, 0.0, w - 0.6, 0.2, 1.8, INK)]
    n = int((w - 1.0) // 1.1)
    for k in range(n):
        x = -w / 2 + 1.0 + k * (w - 2.0) / max(1, n - 1)
        parts.append(B(x, 1.3, 0.0, 0.86, 4.9, 2.0, colours[k % len(colours)]))
    return parts


def bunk(c1: str, c2: str) -> List[cat.Part]:
    """Two berths one over the other, heads to -z."""
    parts = []
    for sx in (-1, 1):
        for sz in (-1, 1):
            parts.append(B(sx * 2.05, 0.0, sz * 4.3, 0.4, 8.4, 0.4, WALNUT))
    for y, c in ((1.4, c1), (5.4, c2)):
        parts += [B(0.0, y, 0.0, 4.5, 0.4, 9.0, OAK), B(0.0, y + 0.4, 0.0, 3.7, 0.6, 8.2, TILE), B(0.0, y + 1.0, 1.0, 3.8, 0.24, 6.0, c, dec="po_quilt", wrap=True), R(0.0, y + 1.0, -3.2, 3.0, 0.5, 1.4, TILE)]
    return parts


def paper_pile(h: float, seed: int, w: float = 2.6) -> List[cat.Part]:
    """A stack of forms that has got out of hand."""
    rng = random.Random(seed)
    parts, y = [], 0.0
    while y < h:
        t = rng.uniform(0.9, 1.5)
        parts.append(B(rng.uniform(-0.24, 0.24), y, rng.uniform(-0.24, 0.24), w - rng.uniform(0.0, 0.3), t, w * 0.8, (TILE, "#f3c9c0", "#c8dcf0", "#f5e6a0", TILE)[rng.randrange(5)], dec="po_sheets", wrap=True))
        y += t
    return parts


def giant_stamp(b, x: float, y: float, z: float, facing: str, decal: str, w: float = 5.4, h: float = 6.4) -> None:
    """A stamp as big as a door, in its frame."""
    ox, oz = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}[facing]
    for k, (ww, hh, c) in enumerate(((w + 1.5, h + 1.5, GOLD), (w + 0.7, h + 0.7, TILE), (w, h, TILE))):
        turned(b, x + ox * (0.12 + 0.06 * k), y, z + oz * (0.12 + 0.06 * k), ww, hh, 0.08, c, facing, collide=False, material="metal" if k == 0 else "", decal=decal if k == 2 else "")


def _reading(b: ArenaArea, h: House) -> None:
    """The reading room: where they work out who "the lady by the pond, with
    the hat" might be."""
    y, top = UU, AA - SL
    checker(b, TELE, y, "#f2e2b0", "#3f9a68", 5.0, border=WALNUT)
    h.dress(TELE, y, top, "#8fd88a", dado=WALNUT)
    # the long table and its lens (the lens itself is a rig)
    stamp(b, fx.table(11.0, 5.0, top=OAK, legs=WALNUT), -50.0, -40.6, y)
    for x in (-54.0, -46.0):
        stamp(b, desk_lamp(), x, -40.6, y + 3.0)
    bx(b, -58.6, -57.8, y, y + 8.6, -41.0, -40.2, BRASS, material="metal")
    bx(b, -58.6, -50.0, y + 8.6, y + 9.1, -40.9, -40.3, BRASS, material="metal")
    for z in (-24.0, -33.6):
        stamp(b, desk(5.6, 2.8), -61.2, z, y, 3)
        stamp(b, desk_lamp(), -61.2, z - 1.8, y + 3.0, 1)
        stamp(b, seat("#3f9a68"), -58.4, z, y, 3)
    stamp(b, shelves(9.0, 2, d=1.8), -41.6, -47.8, y)
    stamp(b, fx.bookcase(8.0, 8.0, 1.8, WALNUT, 3), -41.6, -19.8, y, 2)
    # the wall of the ones they have not worked out
    for k in range(10):
        z, yy = -47.0 + (k % 5) * 2.7, y + 8.8 - (k // 5) * 3.0
        turned(b, -WX - 0.48, yy + (k % 3) * 0.3, z, 2.2, 1.6, 0.1, TILE, "x-", decal="po_env%d" % (1 + k % 4), collide=False)
    plaque(b, -WX - 0.4, y + 4.4, -41.6, "WHO KNOWS", "x-", 0.9, "#ffe27a", WALNUT)
    for x, z in ((-50.0, -44.6), (-57.0, -27.0), (-43.0, -29.0)):
        lamp(b, x, z, top, 1.5, 1.3, floor=y)
    for x, z, key, yy, q in ((-52.4, -41.2, "reading_glass", 3.0, 0), (-48.0, -40.2, "letter_bundle", 3.0, 0), (-50.0, -39.4, "parcel_bent", 3.0, 0), (-61.2, -32.6, "reading_glass", 3.0, 1), (-61.2, -23.0, "in_tray", 3.0, 1),
                             (-43.4, -47.8, "big_letter", 3.7, 0), (-39.6, -47.8, "book_stack", 0.3, 0), (-39.6, -36.0, "globe", 0.0, 0), (-57.0, -46.6, "potted_plant", 0.0, 0), (-60.6, -20.4, "sorter_stool", 0.0, 0), (-44.0, -34.4, "message_bottle", 0.0, 0)):
        place(b, key, x, z, y + yy, q)
    room(b, "the reading room", TELE, y, y + 8.0, (-45.0, y, -30.5))


def _uniforms(b: ArenaArea, h: House) -> None:
    """The uniform store: capes, caps and boots for every weather there is."""
    y, top = UU, AA - SL
    checker(b, CANT, y, "#eaf2ff", "#4a7ad8", 5.0, border=RED)
    h.dress(CANT, y, top, "#a8d0ff", dado="#c8382e")
    stamp(b, capes(9.0, [NAVY, NAVY, RED, NAVY]), -57.6, 3.6, y)
    stamp(b, capes(9.0, [NAVY, "#2f55c8", NAVY, "#ffb03a"]), -57.6, -2.0, y)
    stamp(b, capes(6.0, [RED, NAVY]), -59.6, -14.6, y)
    stamp(b, shelves(8.0, 2, d=1.8, c="#c8382e"), -41.4, -17.0, y)
    stamp(b, fx.table(6.0, 3.6, top=OAK, legs=WALNUT), -40.8, 2.6, y, 1)
    turned(b, -WX - 0.46, y + 5.0, 2.8, 4.0, 7.6, 0.12, "#d8ecff", "x-", decal="mirror", collide=False)
    turned(b, -WX - 0.42, y + 5.0, 2.8, 4.6, 8.2, 0.04, BRASS, "x-", collide=False)
    for x, z in ((-57.0, 0.8), (-55.0, -12.0), (-41.6, -5.0)):
        lamp(b, x, z, top, 1.5, 1.2, floor=y)
    for x, z, key, yy, q in ((-44.0, -17.0, "postie_cap", 3.7, 0), (-41.4, -17.0, "postie_cap", 3.7, 0), (-38.8, -17.0, "hatbox", 3.7, 0), (-43.6, -17.0, "hatbox", 0.3, 0), (-39.6, -17.0, "fire_boots", 0.3, 0),
                             (-51.0, 4.6, "uniform", 0.0, 0), (-45.6, -13.6, "uniform", 0.0, 0), (-38.8, -10.8, "uniform", 0.0, 3), (-40.8, 1.4, "postie_cap", 3.0, 0), (-40.8, 4.2, "string_ball", 3.0, 0), (-61.4, -8.6, "umbrella_stand", 0.0, 0),
                             (-55.4, -16.4, "laundry_basket", 0.0, 0), (-38.6, 5.4, "footstool", 0.0, 0)):
        place(b, key, x, z, y + yy, q)
    room(b, "the uniform store", CANT, y, y + 8.0, (-48.0, y, -4.6))


def _forms(b: ArenaArea, h: House) -> None:
    """The Department of Forms: you need a form to ask for a form.  A maze of
    cabinets, and stacks that touch the ceiling."""
    y, top = UU, AA - SL
    checker(b, FORMS, y, "#ffeeb0", "#8fb060", 5.6, border="#5f7a48")
    h.dress(FORMS, y, top, "#ffe28a", dado="#6f9a58")
    for k, (x, z) in enumerate(((-56.6, 47.0), (-48.2, 51.6), (-39.8, 47.0), (-31.4, 53.6))):
        stamp(b, cabinets(5, 6.4 if k % 2 else 7.4), x - 1.2, z, y, 3)
        stamp(b, cabinets(5, 6.4 if k % 2 else 7.4, "#a8b890"), x + 1.2, z, y, 1)
        for j, dz in enumerate((-4.2, 0.4, 3.8)):
            stamp(b, paper_pile((2.0, 3.0, 1.6)[(j + k) % 3], k * 7 + j, 1.9), x + (-0.6 if j % 2 else 0.7), z + dz, y + (6.4 if k % 2 else 7.4))
    for k, (x, z, t) in enumerate(((-60.8, 36.6, 9.0), (-36.6, 36.4, 8.0), (-26.8, 60.8, 9.6), (-60.6, 60.8, 7.0), (-44.0, 61.0, 6.0))):
        stamp(b, paper_pile(t, 40 + k, 3.0), x, z, y)
    stamp(b, desk(5.6, 2.8, "#6f9a58"), -53.0, 60.6, y, 2)
    plaque(b, -39.4, y + 8.0, SZ + 0.4, "TAKE A FORM", "z+", 1.0, TILE, "#5f7a48")
    plaque(b, -39.4, y + 6.7, SZ + 0.4, "TO GET A FORM", "z+", 0.7, TILE, "#5f7a48")
    for z in (39.0, 55.6):
        poster(b, -24.8, y + 6.4, z, "x-", "po_form", 4.0, 4.6)
    for x, z in ((-52.4, 41.0), (-44.0, 55.0), (-35.6, 42.0), (-28.0, 47.0)):
        lamp(b, x, z, top, 1.3, 1.2, floor=y)
    for x, z, key, yy, q in ((-52.0, 45.0, "form_tower", 0.0, 0), (-44.0, 44.6, "form_tower", 0.0, 1), (-35.4, 56.0, "form_tower", 0.0, 0), (-61.0, 41.0, "form_tower", 0.0, 0), (-54.4, 60.4, "typewriter", 3.0, 2), (-51.4, 60.6, "in_tray", 3.0, 2),
                             (-35.6, 60.6, "complaints_box", 0.0, 2), (-27.0, 38.6, "ticket_machine", 0.0, 3), (-28.6, 41.0, "bin", 0.0, 0), (-47.6, 60.4, "sorter_stool", 0.0, 0), (-42.0, 38.4, "letter_bundle", 0.0, 0), (-60.6, 55.6, "in_tray", 0.0, 0)):
        place(b, key, x, z, y + yy, q)
    room(b, "the forms department", FORMS, y, y + 8.0, (-44.4, y, 40.8))


def _office(b: ArenaArea, h: House) -> None:
    """The Postmaster General's office: the address window over the street,
    a clock for every place the post is late to, a globe, a fire, and the
    express tube for when somebody knocks."""
    y, top = UU, AA - SL
    checker(b, OFFICE, y, HONEY, "#b8783e", 5.3, holes=[TUBE], border=WALNUT)
    h.dress(OFFICE, y, top, "#e85a50", dado=WALNUT, line=GOLD, crown=GOLD)
    for k, (inset, c) in enumerate(((0.0, "#a01c30"), (0.7, GOLD), (1.1, "#c8243a"))):
        cover(b, rect(-13.4 + inset, 12.0 - inset, 40.0 + inset, 60.6 - inset), y, c, 0.22 + 0.06 * k, 0.1)
    # the desk on its step, with its back to the window
    slab(b, rect(-9.0, 7.0, 52.4, 61.4), y + 0.6, 0.6, WALNUT, studs=True)
    stamp(b, desk(9.0, 4.0, WALNUT, "#7a2a24"), -1.0, 56.0, y + 0.6, 2)
    stamp(b, desk_lamp(), -4.4, 56.2, y + 3.6)
    stamp(b, [B(0.0, 0.0, 0.0, 2.6, 1.8, 2.4, "#7a1220"), B(0.0, 1.8, -1.0, 2.6, 4.4, 0.5, "#a01c30"), B(-1.4, 1.8, 0.1, 0.4, 1.0, 2.2, WALNUT), B(1.4, 1.8, 0.1, 0.4, 1.0, 2.2, WALNUT), B(0.0, 6.2, -1.0, 1.4, 0.5, 0.5, GOLD, m="metal")], -1.0, 59.6, y + 0.6, 2)
    # clocks for everywhere (their hands are a rig)
    for k, name in enumerate(("HERE", "THERE", "MARS", "SOON", "THEN", "LATE")):
        x, yy = -20.6 + (k % 3) * 4.6, y + 8.4 - (k // 3) * 3.6
        b.add("disc", [x, yy, SZ + 0.55], [2.6, 2.6, 0.3], GOLD, material="metal", collide=False)
        b.add("disc", [x, yy, SZ + 0.66], [2.2, 2.2, 0.24], TILE, collide=False)
        plaque(b, x, yy - 1.75, SZ + 0.4, name, "z+", 0.56)
    stamp(b, fx.fireplace(8.0, 7.4, 2.2), 15.4, SZ + 1.5, y)
    turned(b, 15.4, y + 9.0, SZ + 0.5, 4.0, 3.0, 0.1, WALNUT, "z+", decal="po_portrait", collide=False)
    stamp(b, fx.bookcase(7.0, 9.0, 1.8, WALNUT, 5), -23.0, 39.6, y, 1)
    stamp(b, fx.bookcase(7.0, 9.0, 1.8, WALNUT, 9), -23.0, 59.0, y, 1)
    # the great globe's cradle (the world in it turns)
    for r, y0, y1 in ((4.4, 0.0, 0.5), (1.2, 0.5, 2.0)):
        b.cyl([17.4, y + (y0 + y1) / 2.0, 56.0], [r, y1 - y0, r], BRASS, material="metal")
    # the express tube: a brass collar, a rail round three sides, a sign
    x0, x1, z0, z1 = TUBE
    for a, c, d, e in ((x0 - 0.5, x0, z0 - 0.5, z1 + 0.5), (x0, x1, z0 - 0.5, z0), (x0, x1, z1, z1 + 0.5), (x1, x1 + 0.5, z0 - 0.5, z1 + 0.5)):
        bx(b, a, c, y, y + 0.5, d, e, BRASS, material="metal")
    for a, c, d, e in ((x0 - 0.45, x0 - 0.15, z0, z1), (x0, x1, z0 - 0.45, z0 - 0.15), (x0, x1, z1 + 0.15, z1 + 0.45)):
        bx(b, a, c, y + 0.5, y + 8.6, d, e, "#bfe8ff", material="glass", alpha=0.26)
    bx(b, x0 - 0.5, x1 + 0.5, y + 8.6, y + 9.2, z0 - 0.5, z1 + 0.5, BRASS, material="metal")
    plaque(b, x1 + 0.5, y + 9.85, 53.0, "EXPRESS", "x+", 0.8, "#ffe27a", RED)
    bx(b, x1 + 0.1, x1 + 0.4, y + 9.2, y + 10.5, 50.0, 56.0, RED)
    for x, z in ((-12.0, 41.0), (10.0, 42.0), (18.0, 57.6)):
        lamp(b, x, z, top, 1.4, 1.5, floor=y)
    for x, z, key, yy, q in ((1.6, 56.0, "telephone", 3.6, 2), (-1.6, 55.6, "date_stamp", 3.6, 0), (3.6, 55.0, "in_tray", 3.6, 2), (7.6, 47.0, "armchair", 0.0, 3), (-10.6, 46.6, "armchair", 0.0, 1), (22.0, 41.8, "grandfather_clock", 0.0, 3),
                             (12.2, 36.4, "log_basket", 0.0, 0), (21.8, 37.6, "rubber_plant", 0.0, 0), (13.0, 35.3, "mantel_clock", 6.9, 0), (22.2, 52.2, "marble_bust", 0.0, 3), (-8.4, 36.6, "umbrella_stand", 0.0, 0), (11.6, 60.4, "potted_plant", 0.0, 0)):
        place(b, key, x, z, y + yy, q)
    room(b, "the Postmaster General's office", OFFICE, y, y + 8.0, (0.0, y, 44.0))


def _dorm(b: ArenaArea, h: House) -> None:
    """The night shift's dormitory: the ones who are asleep, their socks and
    a great many alarm clocks, none of them set to the same day."""
    y, top = UU, AA - SL
    checker(b, DORM, y, "#d8b078", "#a8703c", 5.3, border="#3a3f9a")
    h.dress(DORM, y, top, "#b8b4ff", dado="#4a4fc0")
    for k, x in enumerate((37.6, 45.0, 52.4, 59.8)):
        stamp(b, bunk((RED, "#2f55c8", TEAL, "#ffb03a")[k], (TEAL, "#ffb03a", RED, "#2f55c8")[k]), x, 58.0, y, 2)
    for k, x in enumerate((37.4, 43.0)):
        stamp(b, bunk(("#ffb03a", TEAL)[k], (RED, "#2f55c8")[k]), x, 39.4, y, 0)
    # the stove and its pipe, the line of socks
    b.cyl([54.6, y + 2.2, 45.6], [3.0, 3.6, 3.0], IRON, material="metal")
    b.cyl([54.6, y + 0.2, 45.6], [3.8, 0.4, 3.8], INK)
    b.cyl([54.6, y + 4.1, 45.6], [3.3, 0.3, 3.3], INK)
    b.cyl([54.6, (y + 4.2 + top) / 2.0, 45.6], [0.8, top - y - 4.2, 0.8], IRON, material="metal")
    bx(b, 53.9, 55.3, y + 1.4, y + 2.6, 46.96, 47.2, "#ff9a3a", material="neon", collide=False)
    b.cyl([46.0, y + 7.6, 48.6], [0.1, 16.8, 0.1], TILE, r=[0.0, 0.0, math.pi / 2.0], collide=False)
    for k in range(7):
        c = (RED, TILE, "#2f55c8", AMBER, TEAL, "#ff8ac0", TILE)[k]
        bx(b, 38.8 + k * 2.2, 39.6 + k * 2.2, y + 6.0, y + 7.6, 48.5, 48.7, c, collide=False)
        bx(b, 38.8 + k * 2.2, 40.2 + k * 2.2, y + 5.6, y + 6.2, 48.44, 48.76, c, collide=False)
    for x in (37.4, 54.0):
        bx(b, x - 0.15, x + 0.15, y, y + 7.8, 48.45, 48.75, WALNUT)
    plaque(b, 24.8, y + 8.0, 38.6, "SHHH", "x+", 1.2, "#ffe27a", "#3a3f9a")
    for x, z in ((31.0, 45.0), (48.0, 46.4), (59.0, 42.0)):
        lamp(b, x, z, top, 1.4, 1.1, "#ffd9a0", floor=y)
    for x, z, key, yy, q in ((41.2, 60.8, "alarm_clock", 0.0, 2), (48.6, 60.8, "alarm_clock", 0.0, 2), (56.0, 60.6, "school_trunk", 0.0, 2), (40.2, 35.8, "alarm_clock", 0.0, 0), (57.6, 45.0, "laundry_basket", 0.0, 0), (60.6, 37.0, "radio", 0.0, 3),
                             (60.4, 47.2, "footstool", 0.0, 0), (28.0, 60.6, "suitcase", 0.0, 0), (30.6, 58.6, "lantern", 0.0, 0), (27.0, 53.6, "postie_cap", 0.0, 0), (33.4, 51.6, "pouffe", 0.0, 0), (56.0, 37.0, "teacups", 0.0, 0), (26.8, 41.6, "umbrella_stand", 0.0, 0)):
        place(b, key, x, z, y + yy, q)
    room(b, "the dormitory", DORM, y, y + 8.0, (48.0, y, 43.6))


def _museum(b: ArenaArea, h: House) -> None:
    """The stamp museum: stamps as big as doors, every one of them a
    mistake, and the rarest of all, which has nothing on it."""
    y, top = UU, AA - SL
    checker(b, MUSEUM, y, "#ffe6c8", "#8a3f86", 5.2, border=GOLD)
    h.dress(MUSEUM, y, top, "#a84aa0", dado=PLUM, line=GOLD)
    giant_stamp(b, WX + 0.4, y + 6.4, 6.6, "x+", "po_stamp1")
    giant_stamp(b, WX + 0.4, y + 6.4, 14.6, "x+", "po_stamp2")
    giant_stamp(b, 48.0, y + 6.4, -14.0, "z+", "po_stamp3")
    giant_stamp(b, 57.0, y + 6.4, -14.0, "z+", "po_stamp4")
    giant_stamp(b, 41.2, y + 6.4, HZ1, "z-", "po_stamp5")
    giant_stamp(b, 58.4, y + 6.4, HZ1, "z-", "po_stamp6")
    # two walls down the middle with more of them on either side
    for z, a, c in ((3.4, "po_stamp6", "po_stamp5"), (17.6, "po_stamp4", "po_stamp1")):
        bx(b, 46.6, 57.0, y, y + 8.6, z - 0.5, z + 0.5, "#6a2a66")
        bx(b, 46.4, 57.2, y + 8.6, y + 9.0, z - 0.7, z + 0.7, GOLD, material="metal")
        for x in (49.2, 54.4):
            giant_stamp(b, x, y + 4.8, z + 0.5, "z+", a if x < 50 else c, 3.6, 4.4)
            giant_stamp(b, x, y + 4.8, z - 0.5, "z-", c if x < 50 else a, 3.6, 4.4)
    # the rarest stamp in the world, under glass
    stamp(b, fx.plinth(3.4, 2.6, "#6a2a66"), 51.8, 10.6, y)
    bx(b, 50.4, 53.2, y + 2.8, y + 5.8, 9.2, 12.0, "#d8f0ff", material="glass", alpha=0.3)
    bx(b, 51.1, 52.5, y + 3.2, y + 4.8, 10.5, 10.7, "#ffffff", collide=False)
    plaque(b, 51.8, y + 1.6, 12.3, "NOTHING", "z+", 0.4)
    pool(b, 51.8, 10.6, y, 6.0)
    for x, z in ((43.0, -8.0), (43.0, 10.0), (43.0, 27.0), (58.0, 26.0), (59.6, 10.0)):
        lamp(b, x, z, top, 1.4, 1.2, floor=y)
    for x, z, key, yy, q in ((49.0, 8.2, "stanchion", 0.0, 0), (54.6, 8.2, "stanchion", 0.0, 0), (49.0, 13.0, "stanchion", 0.0, 0), (54.6, 13.0, "stanchion", 0.0, 0), (56.0, -6.0, "museum_bench", 0.0, 0), (56.0, 24.4, "museum_bench", 0.0, 0),
                             (61.4, -11.8, "vase", 0.0, 0), (61.2, -1.4, "marble_bust", 0.0, 3), (61.2, 20.6, "urn", 0.0, 0), (44.4, -11.6, "reading_glass", 0.0, 0), (60.8, 31.4, "rubber_plant", 0.0, 0), (38.6, 31.6, "telephone", 0.0, 0), (45.0, 22.4, "big_letter", 0.0, 0)):
        place(b, key, x, z, y + yy, q)
    room(b, "the stamp museum", MUSEUM, y, y + 8.0, (42.6, y, 10.6))


# ================================================================ under the roof
ATTIC = rect(IX0, -WX - 0.4, IZ0, 6.8)
CLOCKROOM = rect(-24.0, 24.0, SZ + 0.4, IZ1)
BROLLIES = [RED, "#ffb03a", "#2f55c8", "#ff7ab0", TEAL, "#8a4ad8", "#3aa858", "#ffe04a", "#ff6a3a", "#4ab8e8"]


def _attic(b: ArenaArea, h: House, rng: random.Random) -> None:
    """The returned goods, shelf on shelf of what nobody would sign for, and
    every umbrella ever left on a tram, open under the rafters."""
    y, top = AA, 40.2
    checker(b, ATTIC, y, HONEY, "#a4662e", 6.5)
    h.dress(ATTIC, y, top, "#c8843e", dado="", foot=WOOD_DK, crown="")
    for k in range(6):
        z = -44.4 + k * 9.4
        bx(b, IX0, -WX - 0.4, top - 1.9, top - 1.1, z - 0.4, z + 0.4, WOOD_DK)
        for x in (-55.0, -44.6):
            bx(b, x - 0.3, x + 0.3, top - 1.1, top, z - 0.3, z + 0.3, WOOD_DK)
    # shelves out from the west wall, and one island
    for x, z, w, seed in ((-56.6, -42.6, 11.0, 0), (-56.6, -34.6, 11.0, 1), (-56.6, -26.0, 11.0, 2), (-42.0, -41.0, 8.0, 3)):
        stamp(b, shelves(w, 2, d=2.6, c=OAK), x, z, y)
        for k in range(int(w // 2.2)):
            u = x - w / 2 + 1.5 + k * 2.2
            r = random.Random(seed * 31 + k)
            c = (PAPER, "#dcb478", PAPER_DK, "#e8d098", RED, TEAL)[r.randrange(6)]
            hh = r.uniform(0.9, 2.2)
            bx(b, u - 0.8, u + 0.8, y + 7.1, y + 7.1 + hh, z - 0.9, z + 0.9, c)
    # a canoe, hung from the rafters since the address said only "downriver"
    b.box([-47.0, top - 3.6, -44.0], [13.0, 0.5, 2.4], "#3aa858")
    for z in (-45.1, -42.9):
        b.box([-47.0, top - 2.9, z], [12.0, 1.1, 0.3], "#3aa858")
    for x in (-52.6, -41.4):
        bx(b, x - 0.1, x + 0.1, top - 3.3, top - 1.9, -44.1, -43.9, STRING, collide=False)
    # the umbrellas
    k = 0
    for i in range(5):
        for j in range(5):
            x, z = -60.0 + i * 5.2 + (j % 2) * 1.4, -16.6 + j * 5.4
            if x > -38.6:
                continue
            hy = top - 1.5 - ((i * 3 + j * 5) % 3) * 0.5
            c = BROLLIES[(i * 3 + j * 7) % len(BROLLIES)]
            b.cone([x, hy, z], [5.0, 1.3, 5.0], c, decal="po_gores" if (i + j) % 2 else "", collide=False).update({"dw": 1} if (i + j) % 2 else {})
            bx(b, x - 0.08, x + 0.08, hy - 2.0, hy, z - 0.08, z + 0.08, WOOD_DK, collide=False)
            bx(b, x - 0.06, x + 0.06, hy + 0.5, top, z - 0.06, z + 0.06, STRING, collide=False)
            k += 1
    for x, z in ((-44.0, -30.0), (-49.0, -22.0), (-49.0, -4.0)):
        lamp(b, x, z, top - 1.1, 0.9, 1.1, floor=y)
    for x, z, key, yy, q in ((-60.6, -42.6, "gramophone", 3.7, 0), (-57.0, -42.6, "birdcage", 3.7, 0), (-53.4, -42.6, "hatbox", 3.7, 0), (-59.4, -42.6, "suitcase", 0.3, 0), (-55.0, -42.6, "toy_drum", 0.3, 0), (-60.4, -34.6, "teddy_bear", 3.7, 0),
                             (-56.8, -34.6, "parcel_round", 3.7, 0), (-53.6, -34.6, "toy_robot", 3.7, 0), (-58.6, -34.6, "parcel_long", 0.3, 0), (-60.2, -26.0, "hatbox", 3.7, 0), (-56.6, -26.0, "lute", 3.7, 0), (-53.2, -26.0, "parcel_bent", 3.7, 0), (-54.6, -26.0, "suitcase", 0.3, 0),
                             (-44.0, -41.0, "parcel_round", 3.7, 0), (-40.4, -41.0, "alarm_clock", 3.7, 0), (-39.0, -45.6, "cello_case", 0.0, 3), (-45.0, -46.0, "rocking_horse", 0.0, 1), (-61.0, -46.4, "grandfather_clock", 0.0, 1), (-39.6, -20.0, "parcel_lamp", 0.0, 0), (-39.4, -24.2, "rocking_chair", 0.0, 3),
                             (-61.0, -12.0, "umbrella_stand", 0.0, 0), (-55.6, -8.6, "umbrella_stand", 0.0, 0), (-60.6, 3.8, "umbrella_stand", 0.0, 0), (-39.6, 3.6, "treasure_chest", 0.0, 3), (-53.0, 4.6, "parcel_stack", 0.0, 0), (-57.4, -18.0, "stuffed_penguin", 0.0, 0)):
        place(b, key, x, z, y + yy, q)
    room(b, "the returned goods attic", rect(IX0, -WX - 0.4, IZ0, -20.0), y, y + 8.0, (-46.0, y, -30.0))
    room(b, "the lost umbrellas", rect(IX0, -WX - 0.4, -19.6, 6.8), y, y + 8.0, (-48.0, y, -5.0))


def _clockroom(b: ArenaArea, h: House) -> None:
    """Behind the postmark: the works of the clock, the backs of its hands
    against the night, a gallery to look out between them."""
    y, top = AA, 47.0
    checker(b, CLOCKROOM, y, "#d8dcf0", "#33407a", 6.0, border=BRASS)
    h.dress(CLOCKROOM, y, top, "#ffd98c", dado=NAVY)
    # the movement: a brass bed, two plates, the arbor out to the hands
    slab(b, rect(-15.0, -3.0, 47.0, 55.0), y + 1.4, 1.4, INK)
    for z in (47.6, 54.4):
        bx(b, -14.0, -4.0, y + 1.4, y + 2.4, z - 0.4, z + 0.4, BRASS, material="metal")
        for x in (-13.6, -4.4):
            bx(b, x - 0.4, x + 0.4, y + 2.4, y + 11.0, z - 0.4, z + 0.4, BRASS, material="metal")
        bx(b, -14.0, -4.0, y + 11.0, y + 12.0, z - 0.4, z + 0.4, BRASS, material="metal")
    b.cyl([-9.0, y + 9.0, 58.6], [0.8, 8.4, 0.8], BRASS, r=[math.pi / 2.0, 0.0, 0.0], material="metal", collide=False)
    # the gallery under the glass
    slab(b, rect(-20.0, 2.0, 57.6, IZ1), y + 3.0, 0.8, "#33407a", studs=True)
    stair(b, "x", 7.6, 2.0, 57.6, IZ1, y, y + 3.0, "#d8dcf0", 3, thick=1.0)
    bx(b, -20.0, -19.4, y, y + 2.2, 57.6, IZ1, INK)
    for x in (-14.0, -4.0):
        bx(b, x - 0.4, x + 0.4, y, y + 2.2, 58.0, 58.8, INK)
    balus(b, "x", 57.9, -20.0, 2.0, y + 3.0)
    # bells, one for each day it has been right
    bx(b, 8.0, 22.0, top - 3.2, top - 2.4, 47.6, 48.6, WOOD_DK)
    for x, d in ((10.6, 3.4), (15.2, 2.8), (19.4, 2.2)):
        b.add("bell", [x, top - 3.2 - d * 0.5, 48.1], [d, d, d], GOLD, material="metal", collide=False)
    for x in (8.4, 21.6):
        bx(b, x - 0.4, x + 0.4, y, top - 3.2, 47.7, 48.5, WOOD_DK)
    for x, z in ((-16.0, 41.0), (0.0, 41.0), (15.0, 41.0)):
        lamp(b, x, z, top, 5.0, 1.5, floor=y)
    for x, z, key, yy, q in ((12.0, 56.0, "grandfather_clock", 0.0, 2), (16.0, 59.6, "grandfather_clock", 0.0, 2), (20.4, 57.4, "grandfather_clock", 0.0, 3), (12.8, 45.4, "alarm_clock", 0.0, 0), (17.6, 46.4, "alarm_clock", 0.0, 0), (-21.4, 53.8, "toolbox", 0.0, 1), (-21.6, 40.0, "step_ladder", 0.0, 0),
                             (-9.0, 44.6, "carriage_clock", 0.0, 0), (-1.0, 52.4, "hourglass", 0.0, 0), (21.6, 37.2, "mantel_clock", 0.0, 3), (-12.6, 60.6, "sorter_stool", 3.0, 0), (-21.6, 36.8, "parcel_tall", 0.0, 0)):
        place(b, key, x, z, y + yy, q)
    room(b, "the clock room", CLOCKROOM, y, y + 8.0, (0.0, y, 45.0))


# ================================================================ the roofs
LOFT = rect(46.0, 61.0, 2.0, 22.0)
ESCAPE = (-25.0, -19.0)                    # the gap in the east parapet the fire escape starts from


def chimney(b, x: float, z: float, y: float, h: float = 7.0, w: float = 3.6, pots: int = 2) -> None:
    bx(b, x - w / 2, x + w / 2, y, y + h, z - 1.3, z + 1.3, BRICK, decal="po_bricks").update({"dw": 1})
    bx(b, x - w / 2 - 0.3, x + w / 2 + 0.3, y + h, y + h + 0.6, z - 1.6, z + 1.6, STONE)
    bx(b, x - w / 2 - 0.2, x + w / 2 + 0.2, y + h + 0.6, y + h + 1.0, z - 1.5, z + 1.5, SNOW)
    for k in range(pots):
        b.cyl([x + (k - (pots - 1) / 2.0) * 1.5, y + h + 1.7, z], [0.9, 1.5, 0.9], "#c8663a")


def _roofs(b: ArenaArea, h: House) -> None:
    """The leads: deep snow with paths trodden through it, the skylight over
    the great stamp, chimneys, a tank, the pigeon loft, the way down."""
    y = AA
    for area, paths in ((rect(WX + 0.4, IX1, IZ0, SZ + 0.4), [rect(37.0, 43.0, IZ0, SZ + 0.4), rect(43.0, IX1, ESCAPE[0], ESCAPE[1]), rect(44.0, 58.0, -41.0, -25.0), rect(43.0, 46.0, 9.0, 15.0), LOFT]),
                        (rect(24.8, IX1, SZ + 0.4, IZ1), [rect(24.8, 43.0, 43.0, 52.0), rect(37.0, 43.0, SZ + 0.4, 52.0)]),
                        (rect(IX0, -24.8, SZ + 0.4, IZ1), [rect(-53.0, -44.0, SZ + 0.4, 52.0), rect(-53.0, -24.8, 43.0, 52.0)])):
        for piece in carve(area, paths):
            slab(b, piece, y + 0.7, 0.7, SNOW, studs=True)
        for path in paths[:3]:
            for piece in carve(path, [SKYLIGHT, LOFT] + ([paths[0]] if path is not paths[0] else [])):
                cover(b, piece, y, "#b9c6e4", 0.05)
    # the skylight: a red kerb and two steps of glass over the press
    x0, x1, z0, z1 = SKYLIGHT
    for a, c, d, e in ((x0 - 1.0, x1 + 1.0, z0 - 1.0, z0), (x0 - 1.0, x1 + 1.0, z1, z1 + 1.0), (x0 - 1.0, x0, z0, z1), (x1, x1 + 1.0, z0, z1)):
        bx(b, a, c, y, y + 1.6, d, e, RED)
    bx(b, x0, x1, y + 1.0, y + 1.3, z0, z1, "#a8d4ff", material="glass", alpha=0.34)
    for x in (x0 + 3.0, x0 + 6.0, x0 + 9.0):
        bx(b, x - 0.15, x + 0.15, y + 0.9, y + 1.45, z0, z1, BRASS, material="metal")
    # chimneys, the tank, the vane
    for x, z in ((57.0, -46.4), (58.0, 57.0), (32.6, 59.6), (-57.0, 57.4), (-33.0, 59.6), (-58.6, 38.4)):
        chimney(b, x, z, y)
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            bx(b, 57.6 + sx * 2.4 - 0.3, 57.6 + sx * 2.4 + 0.3, y, y + 3.4, -12.0 + sz * 2.4 - 0.3, -12.0 + sz * 2.4 + 0.3, IRON)
    b.cyl([57.6, y + 6.4, -12.0], [8.0, 6.0, 8.0], TEAL)
    b.cyl([57.6, y + 9.6, -12.0], [8.4, 0.5, 8.4], SNOW)
    plaque(b, 54.16, y + 6.4, -12.0, "TEA", "x-", 1.6, TILE, TEAL_DK)
    # the pigeon loft
    lx0, lx1, lz0, lz1 = LOFT
    slab(b, LOFT, y + 0.4, 0.4, HONEY)
    checker(b, rect(lx0 + 0.6, lx1 - 0.6, lz0 + 0.6, lz1 - 0.6), y + 0.4, "#e8c070", "#c8964a", 4.6)
    h.wall("z", lx0 + 0.3, 0.6, lz0, lz1, y + 0.4, y + 9.6, "#4a9ac8", [(9.0, 15.0, y + 0.4, y + 9.0)], [(4.0, 7.0, y + 4.0, y + 7.4), (17.0, 20.0, y + 4.0, y + 7.4)], frame=TILE, out=-1)
    h.wall("z", lx1 - 0.3, 0.6, lz0, lz1, y + 0.4, y + 9.6, "#4a9ac8", (), [(9.0, 15.0, y + 5.6, y + 8.4)], frame=TILE, out=1, glass=False)
    h.wall("x", lz0 + 0.3, 0.6, lx0 + 0.6, lx1 - 0.6, y + 0.4, y + 9.6, "#4a9ac8", (), [(51.0, 56.0, y + 4.0, y + 7.4)], frame=TILE, out=-1)
    h.wall("x", lz1 - 0.3, 0.6, lx0 + 0.6, lx1 - 0.6, y + 0.4, y + 9.6, "#4a9ac8", (), [(51.0, 56.0, y + 4.0, y + 7.4)], frame=TILE, out=1)
    slab(b, rect(lx0 - 0.8, lx1 + 0.8, lz0 - 0.8, lz1 + 0.8), y + 10.2, 0.6, RED)
    for k in range(3):
        bx(b, lx0 - 0.6 + k * 1.9, lx1 + 0.6 - k * 1.9, y + 10.2 + k * 0.9, y + 11.1 + k * 0.9, lz0 - 0.6 + k * 1.6, lz1 + 0.6 - k * 1.6, SNOW if k % 2 == 0 else SNOW_SH)
    bx(b, lx1, lx1 + 1.6, y + 5.0, y + 5.4, 8.6, 15.4, OAK)
    plaque(b, lx0, y + 9.4, 12.0, "AIR MAIL", "x-", 0.9, TILE, "#1f5a88")
    # nest boxes, three floors of them, on the two short walls
    for z0, z1, o in ((lz0 + 0.6, lz0 + 2.6, 1.0), (lz1 - 2.6, lz1 - 0.6, -1.0)):
        for j in range(4):
            bx(b, 48.4, 59.6, y + 1.6 + j * 2.2, y + 1.9 + j * 2.2, z0, z1, OAK)
        for i in range(5):
            x = 48.55 + i * 2.72
            bx(b, x - 0.15, x + 0.15, y + 0.4, y + 8.2, z0, z1, OAK)
    lamp(b, 53.6, 12.0, y + 9.6, 0.8, 1.0, floor=y + 0.4)
    for x, z, key, yy, q in ((48.4, 16.8, "pigeon_basket", 0.4, 1), (59.0, 6.4, "pigeon_basket", 0.4, 3), (58.8, 17.4, "seed_sack", 0.4, 0), (48.2, 7.2, "seed_sack", 0.4, 0), (54.0, 17.6, "milk_pail", 0.4, 0),
                             (40.0, 30.0, "snow_shovel", 0.0, 0), (61.0, -30.0, "snowman", 0.7, 3), (47.4, -21.8, "parcel_tall", 0.0, 0), (40.0, -44.0, "tube_canister", 0.0, 0), (46.0, 48.0, "snow_shovel", 0.7, 0), (60.6, 41.0, "snowman", 0.7, 2),
                             (30.0, 38.4, "sorter_stool", 0.7, 0), (-36.0, 56.0, "snowman", 0.7, 0), (-60.6, 47.0, "telescope", 0.7, 3), (-48.4, 59.0, "snow_shovel", 0.7, 0), (-29.0, 38.6, "mail_crate", 0.7, 0), (-56.0, 44.0, "pigeon_basket", 0.7, 0)):
        place(b, key, x, z, y + yy, q)
    room(b, "the pigeon loft", rect(lx0, lx1, lz0, lz1), y, y + 8.0, (53.6, y + 0.4, 12.0))
    room(b, "the roof", rect(37.0, 45.8, -48.0, 33.0), y, y + 8.0, (40.0, y, -10.0))
    # the fire escape: from the leads to the upper floor's height, and on down
    slab(b, rect(X1, 71.0, ESCAPE[0], ESCAPE[1]), y, 0.8, IRON, studs=True)
    stair(b, "z", ESCAPE[1], -3.0, 65.0, 71.0, AA, UU, IRON, 10, thick=0.8, open_side=1.0, nose=AMBER)
    slab(b, rect(65.0, 71.0, -3.0, 3.0), UU, 0.8, IRON, studs=True)
    stair(b, "z", 3.0, 27.0, 65.0, 71.0, UU, 0.12, IRON, 14, thick=0.8, open_side=1.0, nose=AMBER)
    balus(b, "z", 70.75, ESCAPE[0], ESCAPE[1], AA)
    balus(b, "x", ESCAPE[0] + 0.25, X1 + 0.2, 70.5, AA)
    balus(b, "z", 70.75, -3.0, 3.0, UU)
    for z in (-22.0, 0.0):
        for x in (65.4, 70.6):
            bx(b, x - 0.25, x + 0.25, 0.0, (AA if z < -5 else UU) - 0.8, z - 0.25, z + 0.25, IRON)


# ================================================================ the basement
BELTHALL = rect(-HX, HX, HZ0, HZ1)
BOILER = rect(IX0, -WX - 0.4, -26.0, 6.8)
BUNKER = rect(WX + 0.4, IX1, -14.0, 10.8)
PLATFORM = rect(-50.0, 50.0, -64.0, Z0)
QUAY = rect(-44.2, 44.2, SZ + 0.4, 45.0)
OVERHEAD = [(-23.0, -33.5), (23.0, -33.5), (23.0, 24.0), (-23.0, 24.0)]     # the belt that goes round for ever
OVER_Y = 1.8


def _belts(b: ArenaArea, h: House) -> None:
    """The belts: everything the hall upstairs drops goes round down here
    until somebody can read the label."""
    y, top = BB, MM - SL
    checker(b, BELTHALL, y, "#c8d4ea", "#6c80b0", 7.0, border=AMBER)
    h.dress(BELTHALL, y, top, "#ffc878", dado=TEAL)
    x0, z0 = OVERHEAD[0]
    x1, z1 = OVERHEAD[2]
    for z in (z0, z1):
        bx(b, x0 - 1.7, x1 + 1.7, OVER_Y - 0.4, OVER_Y, z - 1.7, z + 1.7, INK)
        for o in (-1.0, 1.0):
            a, c = (x0 - 1.95, x1 + 1.95) if (o < 0) == (z == z0) else (x0 + 1.7, x1 - 1.7)
            e0, e1 = sorted((z + o * 1.7, z + o * 1.95))
            bx(b, a, c, OVER_Y - 0.5, OVER_Y + 0.5, e0, e1, RED)
    for x in (x0, x1):
        bx(b, x - 1.7, x + 1.7, OVER_Y - 0.4, OVER_Y, z0 + 1.7, z1 - 1.7, INK)
        for o in (-1.0, 1.0):
            a, c = (z0 - 1.7, z1 + 1.7) if (o < 0) == (x == x0) else (z0 + 1.95, z1 - 1.95)
            e0, e1 = sorted((x + o * 1.7, x + o * 1.95))
            bx(b, e0, e1, OVER_Y - 0.5, OVER_Y + 0.5, a, c, RED)
    for x, z in [(x, z) for x in (x0, x1) for z in (-31.0, -14.0, 3.0, 21.0)] + [(x, z) for z in (z0, z1) for x in (-12.0, 0.0, 12.0)]:
        for o in (-1.0, 1.0):
            px, pz = (x + o * 2.1, z) if abs(x) > 20 else (x, z + o * 2.1)
            bx(b, px - 0.12, px + 0.12, OVER_Y - 0.6, top, pz - 0.12, pz + 0.12, BRASS, collide=False, material="metal")
    # chutes off it to the long tables
    for x, z, sx in ((-24.7, -22.0, -1.0), (24.7, -22.0, 1.0), (24.7, 14.0, 1.0)):
        for k in range(5):
            a, c = sorted((x + sx * k * 1.3, x + sx * (k + 1) * 1.3))
            bx(b, a, c, y, OVER_Y - 1.0 - k * 1.1, z - 1.4, z + 1.4, TEAL)
        b.box([x + sx * 3.25, OVER_Y - 2.55, z], [7.6, 0.3, 2.6], "#c8d0dc", r=[0.0, 0.0, -sx * math.atan2(1.1, 1.3)], material="metal", collide=False)
    for x, z, w in ((-33.4, -22.0, 10.0), (33.4, -22.0, 10.0), (33.4, 14.0, 10.0)):
        stamp(b, fx.table(w, 3.4, top="#c8d0dc", legs=INK), x, z, y, 1)
    # cages of sacks in the corners, racks by the south wall
    for x, z in ((-31.0, -43.6), (31.0, -43.6)):
        for a, c, d, e in ((x - 4.6, x + 4.6, z + 3.4, z + 3.6), (x - 4.6, x - 4.4, z - 5.0, z + 3.4)):
            for k in range(3):
                bx(b, a, c, y + 0.4 + k * 2.0, y + 0.7 + k * 2.0, d, e, BRASS, material="metal")
        for k, (dx, dz, yy) in enumerate(((-2.4, -2.6, 0.0), (0.4, -3.0, 0.0), (3.0, -2.4, 0.0), (-1.0, -2.8, 2.0), (1.8, -2.8, 2.0))):
            stamp(b, [R(0.0, 0.0, 0.0, 2.6, 2.2, 2.2, "#cbb98e", dec="po_sack"), C(0.0, 2.1, 0.0, 0.8, 0.3, 0.8, TWINE)], x + dx, z + dz, y + yy)
    for x in (-19.0, 14.0):
        stamp(b, shelves(9.0, 2, d=2.2, c=OAK), x, 32.2, y, 2)
    for z in (-30.0, 12.0):                # pipes along the west wall
        b.cyl([-35.0, (y + top) / 2.0, z], [1.2, top - y, 1.2], BRASS, material="metal")
    plaque(b, 0.0, y + 9.6, HZ0, "KEEP MOVING", "z+", 1.3)
    plaque(b, 12.0, y + 10.4, HZ1, "THE QUAY", "z-", 0.9, "#bfe0ff", NAVY)
    plaque(b, -HX, y + 10.4, -8.0, "BOILERS", "x+", 0.9, "#ff8a6a", RED_DK)
    plaque(b, HX, y + 10.4, -2.0, "BOMBS + CO", "x-", 0.9, AMBER)
    for x in (-23.0, 23.0):
        plaque(b, x, y + 10.4, HZ0, "MAIL RAIL", "z+", 0.9, TILE, TEAL_DK)
    for x, z in ((-28.8, -8.0), (28.8, -8.0), (0.0, -42.0), (-10.0, 28.8), (10.0, 28.8), (-29.0, 19.0), (28.6, 24.0), (0.0, -29.0)):
        lamp(b, x, z, top, 1.2, 1.3, floor=y)
    for x, z, key, yy, q in ((-33.2, -24.4, "parcel", 3.0, 1), (-33.6, -19.4, "parcel_round", 3.0, 0), (33.4, -24.6, "parcel_long", 3.0, 1), (33.4, -18.8, "parcel", 3.0, 1), (33.2, 11.6, "parcel_bent", 3.0, 1), (33.6, 16.6, "parcel", 3.0, 1),
                             (-32.6, 2.0, "mail_sack", 0.0, 0), (-32.0, 5.4, "mail_sack", 0.0, 1), (32.4, -9.6, "mail_sack", 0.0, 0), (11.0, -44.6, "parcel_tall", 0.0, 0),
                             (-11.0, -45.0, "parcel_stack", 0.0, 0), (-21.4, 32.2, "parcel", 0.3, 2), (-17.0, 32.2, "parcel_long", 3.7, 0), (11.6, 32.2, "string_ball", 0.3, 0), (16.4, 32.2, "tube_canister", 3.7, 0), (4.0, 30.8, "mail_crate", 0.0, 0),
                             (-32.0, 30.6, "bin", 0.0, 0), (34.0, 30.4, "fire_extinguisher", 0.0, 0), (-14.4, 13.8, "parcel_lamp", 0.0, 0), (31.8, 3.4, "post_box", 0.0, 3)):
        place(b, key, x, z, y + yy, q)
    room(b, "the belts", BELTHALL, y, y + 8.0, (0.0, y, 14.0))


def _boiler(b: ArenaArea, h: House) -> None:
    """The boiler room, and the incinerator nobody has had the heart to use."""
    y, top = BB, MM - SL
    checker(b, BOILER, y, "#d8886a", "#8a3f2c", 5.0, border=SOOT)
    h.dress(BOILER, y, top, "#ff9a5a", dado=BRICK, foot=SOOT, crown=SOOT)
    # the boiler: a barrel on its side (solid within), a red front, its fire
    b.cyl([-55.4, y + 4.6, -19.6], [8.4, 13.6, 8.4], TEAL_DK, r=[0.0, 0.0, math.pi / 2.0], material="metal", collide=False)
    bx(b, -62.2, -48.6, y, y + 7.6, -22.8, -16.4, TEAL_DK)
    for x in (-61.0, -55.4, -49.8):
        b.cyl([x, y + 4.6, -19.6], [8.8, 0.6, 8.8], BRASS, r=[0.0, 0.0, math.pi / 2.0], material="metal", collide=False)
    b.cyl([-48.3, y + 4.6, -19.6], [7.6, 0.7, 7.6], RED, r=[0.0, 0.0, math.pi / 2.0], collide=False)
    bx(b, -48.6, -47.8, y + 0.4, y + 3.8, -21.6, -17.6, INK)
    bx(b, -47.82, -47.7, y + 1.0, y + 3.2, -21.0, -18.2, "#ff8a2a", material="neon", collide=False)
    bx(b, -48.6, -47.95, y + 5.3, y + 7.5, -20.7, -18.5, BRASS, material="metal")
    turned(b, -47.9, y + 6.4, -19.6, 1.8, 1.8, 0.2, TILE, "x+", decal="clockface", collide=False)
    for x in (-58.6, -52.4):
        b.cyl([x, (y + 8.6 + top) / 2.0, -19.6], [1.6, top - y - 8.6, 1.6], BRASS, material="metal")
    b.cyl([-49.8, top - 1.4, -9.0], [1.2, 24.0, 1.2], BRASS, r=[math.pi / 2.0, 0.0, 0.0], material="metal", collide=False)
    b.cyl([-44.0, top - 1.4, -9.0], [0.9, 24.0, 0.9], RED, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    # coal, in steps
    for k, (w, d, hh) in enumerate(((9.0, 6.0, 1.2), (6.6, 4.4, 2.4), (4.0, 2.6, 3.6))):
        bx(b, -36.8 - w, -36.8, y + (0.0 if k == 0 else hh - 1.2), y + hh, -26.0, -26.0 + d, SOOT if k % 2 == 0 else "#3a3634")
    # the incinerator, with flowers on it
    bx(b, -62.8, -57.0, y, y + 7.0, 0.4, 6.8, BRICK, decal="po_bricks").update({"dw": 1})
    bx(b, -62.8, -56.6, y + 7.0, y + 7.6, 0.0, 6.8, STONE)
    bx(b, -57.0, -56.86, y + 1.4, y + 4.8, 1.8, 5.4, INK, collide=False)
    plaque(b, -57.0, y + 6.0, 3.6, "CLOSED", "x+", 0.7, TILE, SOOT)
    for k in range(5):
        b.sphere([-61.6 + k * 1.1, y + 8.0, 1.6 + (k % 2) * 1.6], [0.9, 0.8, 0.9], ("#ff8ac0", TILE, "#ffe04a", RED, "#b8b4ff")[k], collide=False)
    for x, z in ((-52.0, -8.0), (-42.0, -14.0), (-46.0, 2.0)):
        lamp(b, x, z, top, 1.2, 1.2, "#ffb870", floor=y)
    for x, z, key, yy, q in ((-41.0, -18.0, "snow_shovel", 0.0, 0), (-60.8, -12.6, "armchair", 0.0, 1), (-60.6, -9.0, "side_table", 0.0, 1), (-39.0, 1.6, "toolbox", 0.0, 1), (-38.8, 5.4, "fuel_can", 0.0, 0), (-54.4, 4.8, "step_ladder", 0.0, 0),
                             (-47.4, -13.6, "log_basket", 0.0, 0), (-61.0, -2.6, "lantern", 0.0, 0), (-38.6, -15.6, "fire_extinguisher", 0.0, 0), (-45.0, -23.8, "bin", 0.0, 0), (-57.0, -13.4, "mail_sack", 0.0, 0)):
        place(b, key, x, z, y + yy, q)
    room(b, "the boiler room", BOILER, y, y + 8.0, (-47.0, y, -5.0))


def _bunker(b: ArenaArea, h: House) -> None:
    """Suspicious parcels: sandbags, a mattress under the chute, several
    things that tick and one that swears it does not."""
    y, top = BB, MM - SL
    checker(b, BUNKER, y, "#ffc84a", INK, 4.4)
    h.dress(BUNKER, y, top, "#c8d86a", dado="#5a6a30", crown=INK)
    x0, x1, z0, z1 = CHUTE
    for k in range(3):                     # the landing
        bx(b, x0 - 1.0, x1 + 1.0, y + k * 0.6, y + k * 0.6 + 0.6, z0 - 0.6, z1 + 1.0, (RED, TILE, RED)[k])
    for a, c, d, e in ((x0 - 0.4, x1 + 0.4, z0 - 0.4, z0), (x0 - 0.4, x1 + 0.4, z1, z1 + 0.4), (x0 - 0.4, x0, z0, z1), (x1, x1 + 0.4, z0, z1)):
        bx(b, a, c, top - 1.6, top, d, e, AMBER)

    def bags(ax: float, az: float, n: int, along: str, rows: int) -> None:
        for j in range(rows):
            for i in range(n - (j % 2)):
                u = i * 2.1 + (1.05 if j % 2 else 0.0)
                p = (ax + u, az) if along == "x" else (ax, az + u)
                b.add("rbox", [p[0], y + 0.5 + j * 0.92, p[1]], [2.1, 0.96, 1.4] if along == "x" else [1.4, 0.96, 2.1], ("#d8c088", "#c8ae74")[(i + j) % 2])
    bags(49.0, -6.4, 5, "x", 3)
    bags(48.0, -12.4, 3, "z", 4)
    bags(54.0, 4.0, 4, "x", 3)
    # the ones that tick
    stamp(b, shelves(8.0, 2, d=2.0, c=SLATE), 57.0, -12.8, y)
    bx(b, 57.6, 62.4, y, y + 4.0, 6.4, 10.6, PAPER)
    bx(b, 59.8, 60.2, y, y + 4.06, 6.3, 10.62, STRING)
    bx(b, 57.5, 62.42, y, y + 4.03, 8.3, 8.7, STRING)
    plaque(b, 60.0, y + 2.4, 6.4, "NOT A BOMB", "z-", 0.5, TILE, INK)
    plaque(b, 60.0, y + 1.6, 6.4, "HONEST", "z-", 0.5, TILE, INK)
    stamp(b, [B(0.0, 0.0, 0.0, 2.4, 2.6, 2.4, OAK), B(0.0, 2.2, 0.0, 2.5, 0.2, 2.5, WALNUT)], 50.6, -11.0, y)
    plaque(b, 50.0, y + 9.0, -14.0, "DO NOT SHAKE", "z+", 1.0, AMBER)
    for x, z in ((44.0, -4.0), (55.0, 0.0), (55.4, -9.6)):
        lamp(b, x, z, top, 1.2, 1.2, floor=y)
    for x, z, key, yy, q in ((54.6, -12.8, "parcel_round", 0.3, 0), (57.4, -12.8, "parcel", 3.7, 0), (59.6, -12.8, "alarm_clock", 3.7, 0), (59.8, -12.6, "parcel_round", 0.3, 0), (55.0, -12.8, "parcel_bent", 3.7, 0), (45.4, -11.8, "traffic_cone", 0.0, 0), (47.6, 1.8, "traffic_cone", 0.0, 0),
                             (61.0, -4.0, "beacon", 0.0, 0), (39.4, -11.6, "parcel_tall", 0.0, 0), (47.0, 8.8, "parcel_round", 0.0, 0), (61.0, 0.0, "fire_extinguisher", 0.0, 0)):
        place(b, key, x, z, y + yy, q)
    room(b, "suspicious parcels", BUNKER, y, y + 8.0, (44.0, y, -3.0))


def _rail(b: ArenaArea, h: House) -> None:
    """The Mail Rail: the post's own little railway under the yard.  The
    platform is glazed off from the track; the train is not for you."""
    y, top = BB, MM - SL
    checker(b, PLATFORM, y, "#eaf6f4", TEAL, 7.0, border=AMBER)
    h.dress(PLATFORM, y, top, "#ffffff", dado="#9ad8d0", line=RED, sides=("x-", "x+", "z+"))
    for sx in (-1.0, 1.0):
        x0, x1 = sorted((sx * 50.0, sx * 66.0))
        stair(b, "x", sx * 50.0, sx * 66.0, -62.5, -55.5, BB, 0.0, STONE, 6, thick=3.0)
        for z in (-62.5, -55.5):
            o = -1.0 if z < -60 else 1.0
            balus(b, "x", z + o * 0.3, min(sx * 51.4, sx * 65.6), max(sx * 51.4, sx * 65.6), 0.0)
    # the screen, the beam over it, the tunnel beyond
    for k in range(10):
        a = -50.0 + k * 10.0
        bx(b, a + 0.3, a + 9.7, y + 0.6, -1.28, -64.2, -64.0, "#cfeaff", material="glass", alpha=0.2)
        bx(b, a - 0.3 if k else a, a + 0.3, y, -1.28, -64.4, -63.8, BRASS, material="metal")
    bx(b, 49.7, 50.0, y, -1.28, -64.4, -63.8, BRASS, material="metal")
    bx(b, -50.0, 50.0, y, y + 0.6, -64.3, -63.9, INK)
    bx(b, -51.0, 51.0, -1.28, MM - SL, -64.8, -63.94, TILE)
    bx(b, -51.0, 51.0, 0.0, MM - SL, -65.0, -64.8, STONE)
    bx(b, -67.0, 67.0, -10.5, -1.2, -76.0, -75.2, TILE, decal="po_tilewall")
    for x in (-60.0, -40.0, -20.0, 0.0, 20.0, 40.0, 60.0):
        turned(b, x, -5.9, -75.17, 18.0, 8.0, 0.06, TILE, "z+", decal="po_tilewall", collide=False)
    for x in (-51.0, 51.0):
        bx(b, x - (0.0 if x > 0 else 16.0), x + (16.0 if x > 0 else 0.0), -10.5, -1.2, -64.8, -64.0, SOOT)
    for x in (-66.5, 66.5):
        bx(b, x - 0.5, x + 0.5, -10.5, -1.2, -75.2, -64.8, INK)
    for z in (-71.6, -68.4):
        bx(b, -66.0, 66.0, -10.5, -10.1, z - 0.2, z + 0.2, "#c8d0dc", material="metal")
    for k in range(22):
        bx(b, -63.4 + k * 6.0, -62.4 + k * 6.0, -10.5, -10.3, -73.0, -67.0, WALNUT)
    for x in (-36.0, 0.0, 36.0):           # the name of the station, over the track
        bx(b, x - 7.0, x + 7.0, -5.6, -2.6, -75.1, -74.8, RED)
        plaque(b, x, -4.1, -74.8, "NOWHERE", "z+", 1.7, TILE, RED)
    for k in range(6):
        bx(b, -52.0 + k * 19.0, -43.0 + k * 19.0, -1.5, -1.2, -70.6, -69.4, "#e8f6ff", material="neon", collide=False)
    plaque(b, 0.0, y + 8.4, Z0, "CHANGE HERE FOR SOMEWHERE", "z-", 0.9, TILE, TEAL_DK)
    for x in (-39.0, 39.0):
        poster(b, x, y + 5.4, Z0, "z-", "po_poster3" if x < 0 else "po_poster1", 4.2, 5.0)
    for x in (-10.0, 10.0):
        stamp(b, pew(8.0, RED), x, -52.0, y)
    for x in (-42.0, -14.0, 14.0, 42.0):
        lamp(b, x, -57.0, top, 1.4, 1.4, "#eaf6ff", floor=y)
    for x, z, key, yy, q in ((-33.0, -53.0, "mail_trolley", 0.0, 1), (33.6, -60.6, "mail_trolley", 0.0, 1), (-46.0, -52.4, "post_box", 0.0, 2), (46.0, -52.2, "ticket_machine", 0.0, 2), (3.0, -61.0, "mail_sack", 0.0, 0), (-3.4, -61.4, "mail_sack", 0.0, 0), (-0.4, -61.2, "parcel_stack", 0.0, 0),
                             (12.6, -52.0, "suitcase", 1.8, 0), (-22.0, -61.4, "suitcase", 0.0, 0), (24.0, -62.0, "tube_canister", 0.0, 0), (-44.0, -61.6, "gumball_machine", 0.0, 0), (47.4, -53.0, "bin", 0.0, 0)):
        place(b, key, x, z, y + yy, q)
    room(b, "the Mail Rail", PLATFORM, y, y + 8.0, (0.0, y, -56.0))


# ================================================================ the sea of letters
SEA_NX, SEA_NZ = 12, 8


def _dunes() -> List[List[float]]:
    """How high the letters lie: swells in steps no higher than a stair, up
    against the quay by its steps and low under the street."""
    rows = []
    for i in range(SEA_NX):
        col = []
        for j in range(SEA_NZ):
            swell = 2.7 + 1.9 * math.sin(i * 0.95 + 0.5) * math.cos(j * 0.9 + 0.3) + 1.3 * math.sin(i * 1.5 - j * 1.2 + 2.0)
            col.append(max(0, min(5 if j < 3 else 3, int(round(swell)))))
        rows.append(col)
    for i, top in ((4, 5), (5, 5), (9, 1), (10, 1)):
        rows[i][0] = top
    for i, j, top in ((4, 1, 4), (5, 1, 4), (6, 5, 2), (7, 5, 2), (2, 6, 1), (1, 6, 1)):
        rows[i][j] = top
    for _ in range(12):                    # nothing more than two letters higher than its neighbour
        for i in range(SEA_NX):
            for j in range(SEA_NZ):
                near = [rows[a][c] for a, c in ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)) if 0 <= a < SEA_NX and 0 <= c < SEA_NZ]
                rows[i][j] = min(rows[i][j], min(near) + 2)
    return [[V + 0.6 + 0.9 * k for k in col] for col in rows]


DUNES = _dunes()


def sea_y(x: float, z: float) -> float:
    """How high the letters are at a point of the sea."""
    i = int((x - SEA[0]) / (SEA[1] - SEA[0]) * SEA_NX)
    j = int((z - SEA[2]) / (SEA[3] - SEA[2]) * SEA_NZ)
    return DUNES[max(0, min(SEA_NX - 1, i))][max(0, min(SEA_NZ - 1, j))]


def paper_boat(b, x: float, z: float, y: float, c: str, along: str = "x") -> None:
    """A boat folded from a letter too big for its envelope."""
    def put(u0, u1, ya, yb, w0, w1, col, t="box", **kw):
        if along == "x":
            p, s_ = [x + (u0 + u1) / 2, y + (ya + yb) / 2, z + (w0 + w1) / 2], [u1 - u0, yb - ya, w1 - w0]
        else:
            p, s_ = [x + (w0 + w1) / 2, y + (ya + yb) / 2, z + (u0 + u1) / 2], [w1 - w0, yb - ya, u1 - u0]
        return b.add(t, p, s_, col, **kw)
    put(-3.4, 3.4, 0.0, 0.5, -1.4, 1.4, c)
    for w0, w1 in ((-1.8, -1.4), (1.4, 1.8)):
        put(-4.0, 4.0, 0.0, 1.9, w0, w1, c, decal="po_sheets")
    for u0, u1 in ((-4.4, -3.4), (3.4, 4.4)):
        put(u0, u1, 0.2, 2.4, -1.4, 1.4, c)
    put(-1.2, 1.2, 0.5, 2.6, -0.3, 0.3, c)
    put(-0.7, 0.7, 2.6, 4.2, -0.24, 0.24, c)
    put(-0.3, 0.3, 4.2, 5.2, -0.18, 0.18, c)


def _sea(b: ArenaArea, h: House, rng: random.Random) -> None:
    """The dead letters: the quay, and the sea they have made.  Letters to
    the sea, letters to Santa, letters to nobody, and one to you."""
    y, top = BB, MM - SL
    checker(b, QUAY, y, "#8fa4d8", "#4a5fa8", 5.3, border="#c8b070")
    # night on the walls, painted stars
    for z0, z1, y1 in ((SZ + 0.5, IZ1 + T, top), (IZ1 + T, 88.2, -1.2)):
        for side, x in (("x+", -44.2), ("x-", 44.2)):
            n = 3 if y1 > 0 else 2
            for k in range(n):
                w = (z1 - z0) / n
                turned(b, x + (0.05 if side == "x+" else -0.05), (V + y1) / 2.0, z0 + w * (k + 0.5), w, y1 - V, 0.08, NIGHT, side, decal="po_night", collide=False)
    for k in range(6):
        turned(b, -36.8 + k * 14.7, (V - 1.2) / 2.0, 88.15, 14.7, -1.2 - V, 0.08, NIGHT, "z-", decal="po_night", collide=False)
    h.dress(rect(-44.2, 44.2, SZ + 0.4, 90.0), y, top, "#5a78c8", dado=NAVY, line=GOLD, crown="", sides=("z-",))
    bx(b, -44.2, 44.2, -1.2, 0.0, IZ1 - 0.6, Z1, SLATE)
    # the letters
    w, d = (SEA[1] - SEA[0]) / SEA_NX, (SEA[3] - SEA[2]) / SEA_NZ
    tints = ("#fff4dc", "#ffe4d8", "#e4eeff", "#fffaf0", "#fff0c4", "#f0e4ff")
    for i in range(SEA_NX):
        for j in range(SEA_NZ):
            x0, z0, t = SEA[0] + i * w, SEA[2] + j * d, DUNES[i][j]
            part = bx(b, x0, x0 + w, V, t, z0, z0 + d, tints[(i * 5 + j * 3) % 6])
            cover(b, rect(x0 + 0.12, x0 + w - 0.12, z0 + 0.1, z0 + d - 0.1), t, tints[(i * 5 + j * 3 + 2) % 6], 0.07, studs=False, decal="po_env%d" % (1 + (i * 7 + j * 3) % 4))
            b.parts[-1]["dw"] = 1
    for k in range(46):
        x, z = rng.uniform(-42.0, 42.0), rng.uniform(47.0, 86.0)
        b.box([x, sea_y(x, z) + 0.14 + 0.02 * (k % 3), z], [2.4, 0.05, 1.7], tints[k % 6], r=[rng.uniform(-0.05, 0.05), rng.uniform(0.0, 3.1), rng.uniform(-0.05, 0.05)],
              collide=False, decal="po_env%d" % (1 + k % 4)).update({"dw": 1})
    # the harbour: bollards, lamps, a jetty with a boat at it, the late bag
    for x in (-40.0, -30.0, -18.0, 4.0, 14.0, 28.0, 40.0):
        b.cyl([x, y + 0.8, 44.2], [1.3, 1.6, 1.3], INK, material="metal")
        b.cyl([x, y + 1.7, 44.2], [1.7, 0.3, 1.7], BRASS, material="metal")
    for x in (-32.0, 9.0, 36.0):
        bx(b, x - 0.25, x + 0.25, y, y + 8.2, 42.9, 43.4, INK)
        bx(b, x - 0.8, x + 0.8, y + 8.2, y + 9.8, 42.35, 43.95, LAMP, material="neon", collide=False)
        bx(b, x - 1.0, x + 1.0, y + 9.8, y + 10.2, 42.1, 44.2, INK)
        pool(b, x, 42.0, y, 5.0)
    for k in range(4):
        z = 45.0 + k * 4.0
        bx(b, 17.0, 23.0, y - 0.6, y, z, z + 4.0, (OAK, HONEY)[k % 2], studs=True)
        for x in (17.4, 22.6):
            bx(b, x - 0.3, x + 0.3, V, y - 0.6, z + 3.2, z + 3.8, WALNUT)
    paper_boat(b, 27.6, 55.0, sea_y(27.6, 55.0) + 0.1, "#fffaf0", "z")
    paper_boat(b, -29.0, 63.6, sea_y(-29.0, 63.6) + 0.1, "#ffe0ea")
    paper_boat(b, 26.0, 78.0, sea_y(26.0, 78.0) + 0.1, "#e0ecff")
    # the lighthouse
    lx, lz = 37.0, 51.0
    base = sea_y(lx, lz)
    bx(b, lx - 4.4, lx + 4.4, V, base + 1.0, lz - 4.4, lz + 4.4, "#7a86a8")
    for k in range(4):
        b.cyl([lx, base + 1.0 + 1.1 + k * 2.2, lz], [6.0 - k * 0.5, 2.2, 6.0 - k * 0.5], (TILE, RED)[k % 2])
    ly = base + 9.8
    b.cyl([lx, ly + 0.2, lz], [6.0, 0.4, 6.0], INK)
    b.cyl([lx, ly + 1.5, lz], [2.8, 2.2, 2.8], LAMP, material="neon")
    for a in range(6):
        b.cyl([lx + math.cos(a * math.pi / 3) * 1.7, ly + 1.5, lz + math.sin(a * math.pi / 3) * 1.7], [0.2, 2.2, 0.2], INK, collide=False)
    b.cone([lx, ly + 3.4, lz], [4.4, 1.7, 4.4], RED, collide=False)
    # letters to Santa: a hearth with a very good draught
    hy = sea_y(-42.0, 66.0)
    bx(b, -44.2, -40.6, V, -4.0, 61.0, 63.4, BRICK)
    bx(b, -44.2, -40.6, V, -4.0, 69.0, 71.4, BRICK)
    bx(b, -44.2, -40.6, -6.4, -4.0, 63.4, 69.0, BRICK)
    bx(b, -44.2, -43.2, V, -6.4, 63.4, 69.0, SOOT)
    bx(b, -44.2, -39.8, -4.0, -3.3, 60.4, 72.0, WALNUT)
    bx(b, -44.2, -41.6, -3.3, -1.2, 62.8, 69.6, BRICK)
    plaque(b, -40.6, -5.2, 66.2, "SANTA", "x+", 1.4, TILE, RED)
    for k in range(3):
        b.add("stocking", [-39.96, -4.86, 62.2 + k * 4.0], [1.0, 1.8, 0.3], (RED, "#2a8a4a", TILE)[k], r=[0.0, math.pi / 2.0, 0.0], collide=False)
    # a moon cut from paper and stars on strings
    b.add("crescent", [-5.0, -0.9, 60.0], [4.6, 8.6, 0.6], "#fff2b8", material="neon", collide=False)
    bx(b, -7.3, -2.7, -1.0, -0.8, 60.28, 60.5, BRASS, collide=False, material="metal")
    bx(b, -5.06, -4.94, 3.2, top, 59.94, 60.06, STRING, collide=False)
    for k in range(20):
        x, z = -40.0 + (k * 37) % 80, 48.0 + (k * 23) % 38
        roof = top if z < 62.0 else -1.2
        yy = roof - 1.6 - (k * 7 % 5) * 0.9
        if math.hypot(x - 37.0, z - 51.0) < 7.0 or (abs(x + 30.0) < 6.0 and abs(z - 79.0) < 6.0) or (abs(x + 18.0) < 5 and abs(z - 53) < 5):
            continue
        b.add("star", [x, yy, z], [1.3, 1.24, 0.2], ("#fff2b8", "#ffd0e4", "#c8e4ff")[k % 3], material="neon", collide=False)
        bx(b, x - 0.04, x + 0.04, yy + 0.5, roof, z - 0.04, z + 0.04, STRING, collide=False)
    # a desk, a lamp and one letter (read whose name is on it)
    dy = sea_y(11.0, 74.6)
    stamp(b, desk(5.0, 2.8), 11.0, 74.6, dy, 2)
    stamp(b, desk_lamp(RED), 9.4, 74.6, dy + 3.0)
    pool(b, 11.0, 73.0, dy, 6.0)
    plaque(b, 11.0, dy + 1.6, 76.0, "TOO LATE", "z+", 0.6, TILE, WALNUT)
    # the bag that went down in 1912, and has nearly dried
    stamp(b, [R(0.0, 0.0, 0.0, 4.2, 2.6, 3.4, "#7a8a8a", dec="po_sack"), S(0.4, 1.8, 0.0, 3.4, 1.8, 2.6, "#6a7a7c"), C(0.0, 3.3, 0.0, 1.0, 0.4, 1.0, TWINE)], 40.6, 40.0, y)
    plaque(b, 40.0, y + 6.6, SZ + 0.4, "DELAYED BY ICE", "z+", 0.7, "#bfe0ff", NAVY)
    plaque(b, 8.0, y + 8.6, SZ + 0.4, "THE SEA OF LETTERS", "z+", 1.2, "#bfe0ff", NAVY)
    for x, z, key, yy, q in ((-24.0, 43.0, "lifebuoy", y, 0), (12.0, 36.4, "rope_coil", y, 0), (-14.0, 36.2, "mail_sack", y, 0), (20.0, 36.6, "mail_crate", y, 0), (34.6, 37.0, "treasure_chest", y, 0), (20.0, 58.8, "lantern", y, 0), (-41.6, 43.4, "oars", y, 0)):
        place(b, key, x, z, yy, q)
    for x, z, key, q in ((-10.0, 54.0, "message_bottle", 0), (4.6, 63.0, "message_bottle", 0), (33.0, 68.0, "message_bottle", 0), (-38.6, 81.0, "message_bottle", 0), (-36.0, 60.4, "big_letter", 1), (-35.4, 71.6, "big_letter", 1), (-37.0, 67.6, "big_letter", 1), (18.0, 84.6, "big_letter", 0),
                         (-20.0, 72.0, "rubber_duck", 0), (40.0, 74.0, "ship_bottle", 0), (0.0, 80.6, "letter_bundle", 0), (-8.0, 67.0, "letter_bundle", 1), (41.0, 84.6, "treasure_chest", 3), (3.0, 49.4, "parcel_bent", 0), (-14.6, 84.0, "parcel_round", 0), (14.6, 74.8, "letter_bundle", 0)):
        place(b, key, x, z, sea_y(x, z), q)
    room(b, "the quay", QUAY, y, y + 8.0, (-4.0, y, 40.0))
    room(b, "the sea of letters", SEA, V, BB + 1.0, (0.0, sea_y(0.0, 66.0), 66.0))


# ================================================================ outside
VANS = (-25.0, 0.0, 25.0)
BAKERY = rect(72.0, 94.0, 62.0, 84.0)


def street_lamp(b, x: float, z: float, y: float = 0.0, h: float = 11.0, r: float = 6.0) -> None:
    """A lamp on a post, snow on its hat, a pool of light round its foot."""
    b.cyl([x, y + 0.5, z], [1.5, 1.0, 1.5], INK)
    b.cyl([x, y + h / 2.0 + 0.5, z], [0.5, h - 1.0, 0.5], INK, material="metal")
    bx(b, x - 0.75, x + 0.75, y + h, y + h + 1.7, z - 0.75, z + 0.75, LAMP, material="neon", collide=False)
    bx(b, x - 1.0, x + 1.0, y + h - 0.25, y + h, z - 1.0, z + 1.0, INK)
    bx(b, x - 1.0, x + 1.0, y + h + 1.7, y + h + 2.0, z - 1.0, z + 1.0, INK)
    bx(b, x - 0.9, x + 0.9, y + h + 2.0, y + h + 2.5, z - 0.9, z + 0.9, SNOW)
    pool(b, x, z, y, r)


def fir(b, x: float, z: float, y: float, h: float = 13.0) -> None:
    """A fir tree with the snow on it."""
    b.cyl([x, y + h * 0.1, z], [h * 0.11, h * 0.2, h * 0.11], WALNUT)
    for k in range(3):
        w, t = h * (0.62 - 0.16 * k), h * 0.36
        at = y + h * (0.18 + 0.25 * k)
        b.cone([x, at + t / 2.0, z], [w, t, w], ("#1f6a4a", "#267a54", "#2f8a60")[k], collide=False)
        b.cone([x, at + t * 0.72, z], [w * 0.62, t * 0.6, w * 0.62], SNOW, collide=False)


def drift(b, x: float, z: float, w: float, d: float, y: float = 0.0, h: float = 1.4) -> None:
    """Snow pushed into a heap, in two steps."""
    bx(b, x - w / 2, x + w / 2, y, y + h * 0.55, z - d / 2, z + d / 2, SNOW_SH, studs=True)
    bx(b, x - w * 0.34, x + w * 0.3, y + h * 0.55, y + h, z - d * 0.3, z + d * 0.32, SNOW, studs=True)


def van(b, cx: float, k: int) -> None:
    """One of the three night vans, backed up to the dock with its doors open
    so its floor carries straight on from the platform."""
    z0, z1, red = -79.0, -64.9, RED
    bx(b, cx - 4.2, cx + 4.2, 2.4, MM, z0, z1, INK)
    for s in (-1.0, 1.0):
        a, c = sorted((cx + s * 4.2, cx + s * 3.8))
        bx(b, a, c, MM, MM + 9.0, z0, z1, red)
        a, c = sorted((cx + s * 4.2, cx + s * 4.3))
        bx(b, a, c, MM + 1.0, MM + 1.5, z0, z1, GOLD, collide=False)
        for z in (-76.0, -68.0):
            b.add("disc", [cx + s * 4.3, 1.6, z], [3.2, 3.2, 0.8], INK, r=[0.0, math.pi / 2.0, 0.0])
            b.add("disc", [cx + s * 4.5, 1.6, z], [1.5, 1.5, 0.6], "#c8d0dc", r=[0.0, math.pi / 2.0, 0.0], collide=False)
        plaque(b, cx + s * 4.2, MM + 5.6, -72.0, ("NOWHERE", "BY NIGHT", "ROYAL PIGEON")[k], "x+" if s > 0 else "x-", (1.6, 1.4, 1.1)[k], GOLD, RED_DK)
        a, c = sorted((cx + s * 4.2, cx + s * 7.6))
        bx(b, a, c, MM + 0.4, MM + 8.6, z1 - 0.3, z1, red)               # a door, swung right back
    bx(b, cx - 3.8, cx + 3.8, MM, MM + 9.0, z0, z0 + 0.4, red)
    bx(b, cx - 4.4, cx + 4.4, MM + 9.0, MM + 9.5, z0 - 0.2, z1 + 0.1, INK)
    bx(b, cx - 4.2, cx + 4.2, MM + 9.5, MM + 10.1, z0, z1, SNOW)
    cover(b, rect(cx - 3.8, cx + 3.8, z0 + 0.4, z1), MM, "#c8b48a", 0.06)
    bx(b, cx - 0.6, cx + 0.6, MM + 8.7, MM + 9.0, -73.0, -70.0, LAMP, material="neon", collide=False)
    # the cab, the bonnet, the lamps
    bx(b, cx - 3.9, cx + 3.9, 2.4, 9.8, -83.0, z0, red)
    bx(b, cx - 4.1, cx + 4.1, 9.8, 10.3, -83.3, z0, INK)
    bx(b, cx - 3.9, cx + 3.9, 10.3, 10.8, -83.1, z0, SNOW)
    turned(b, cx, 7.6, -83.05, 6.4, 2.8, 0.1, "#bcdcff", "z-", material="glass", alpha=0.75, collide=False)
    bx(b, cx - 3.1, cx + 3.1, 2.4, 6.0, -87.4, -83.0, red)
    bx(b, cx - 3.1, cx + 3.1, 6.0, 6.4, -87.2, -83.2, SNOW)
    turned(b, cx, 4.0, -87.45, 3.4, 2.6, 0.12, BRASS, "z-", material="metal", collide=False)
    for s in (-1.0, 1.0):
        b.cyl([cx + s * 2.4, 4.8, -87.5], [1.3, 0.4, 1.3], "#fff6d0", r=[math.pi / 2.0, 0.0, 0.0], material="neon", collide=False)
        b.add("disc", [cx + s * 3.6, 1.5, -84.6], [3.0, 3.0, 0.8], INK, r=[0.0, math.pi / 2.0, 0.0])
        b.box([cx + s * 2.4, 0.16, -94.0], [5.0, 12.0, 0.02], WARM, r=[-math.pi / 2.0, 0.0, 0.0], material="neon", alpha=-1.0, decal="po_pool", collide=False)
    bx(b, cx - 3.6, cx + 3.6, 1.6, 2.4, -88.0, -87.4, "#c8d0dc", material="metal")


def _docks(b: ArenaArea, h: House) -> None:
    """The loading docks and the yard: three vans, a canopy, a brazier for
    the drivers, snow in heaps wherever the plough left it."""
    y = MM
    slab(b, rect(-51.0, 51.0, -64.0, Z0), y, SL, STONE)
    checker(b, rect(-50.8, 50.8, -63.0, -50.3), y, "#c8d0e0", "#8a98b8", 6.4)
    for k in range(17):
        a = -51.0 + k * 6.0
        bx(b, a, a + 6.0, y - 0.7, y + 0.12, -64.9, -64.0, AMBER if k % 2 else INK)
    slab(b, rect(-51.0, 51.0, -65.0, Z0), UU, 0.8, SLATE)
    bx(b, -51.0, 51.0, UU - 1.6, UU + 0.2, -65.3, -65.0, RED)
    for x in (-49.0, -37.6, -12.5, 12.5, 37.6, 49.0):
        column(b, x, -62.6, y, UU - SL, 1.4, RED, INK)
    for piece in carve(rect(-50.6, 50.6, -64.6, -50.4), [rect(-7.0, 7.0, -58.0, -50.4)]):
        slab(b, piece, UU + 0.6, 0.6, SNOW, studs=True)
    for x in (-42.0, -12.5, 12.5, 42.0):
        lamp(b, x, -57.0, UU - SL, 1.4, 1.4, floor=y)
    for k, x in enumerate(VANS):
        bx(b, x - 1.2, x + 1.2, y + 10.0, y + 11.1, Z0 - 0.9, Z0 - 0.1, INK)
        plaque(b, x, y + 10.56, Z0 - 0.9, "123"[k], "z-", 0.9)
        bx(b, x - 5.4, x + 5.4, y + 9.4, y + 10.0, Z0 - 0.8, Z0, IRON)          # the shutter, rolled up
        van(b, x, k)
    # the ways down: steps between the vans, steps at the east end
    for x0, x1 in ((9.4, 16.0), (-16.0, -9.4)):
        flight(b, "z", -72.0, -64.9, x0, x1, 0.0, y, STONE, fill=0.0, rise=1.0, studs=True)
    for sx in (-1.0, 1.0):
        x0, x1 = sorted((sx * 43.0, sx * 50.8))
        flight(b, "z", -73.0, -64.9, x0, x1, 0.0, y, STONE, fill=0.0, rise=1.0, studs=True)
        x = sx * 50.7
        bx(b, x - 0.3, x + 0.3, 0.0, y - SL, -64.0, -62.8, STONE)
        balus(b, "z", x, -63.8, -51.1, y)
    for x0, x1 in ((-42.8, -33.6), (33.6, 42.8)):
        balus(b, "x", -63.8, x0, x1, y)
    # the yard
    for x, z, w, d in ((-58.0, -84.0, 12.0, 8.0), (57.0, -92.0, 14.0, 9.0), (-12.6, -98.0, 10.0, 6.0), (38.0, -99.0, 12.0, 6.0), (-76.0, -96.0, 16.0, 9.0), (80.0, -72.0, 14.0, 10.0)):
        drift(b, x, z, w, d, 0.0, 2.6)
    for x in VANS:
        for s in (-1.0, 1.0):
            cover(b, rect(x + s * 3.0 - 0.6, x + s * 3.0 + 0.6, -103.6, -88.4), 0.0, "#aebcdc", 0.05)
    for x, z in ((-44.0, -86.0), (44.0, -86.0), (-12.5, -90.0), (12.5, -90.0), (-72.0, -76.0), (72.0, -88.0)):
        street_lamp(b, x, z)
    b.cyl([-37.0, 1.2, -94.0], [3.0, 2.4, 3.0], SOOT, material="metal")          # the brazier
    b.cyl([-37.0, 2.45, -94.0], [2.6, 0.2, 2.6], "#ff8a2a", material="neon", collide=False)
    stamp(b, pew(6.0), -37.0, -99.0, 0.0)
    bx(b, 60.0, 66.0, 0.0, 1.0, -84.0, -78.0, STONE)                             # the pump
    bx(b, 61.8, 64.2, 1.0, 7.0, -82.0, -80.0, RED)
    b.cyl([63.0, 8.2, -81.0], [2.4, 2.4, 2.4], TILE, material="neon")
    plaque(b, 63.0, 5.0, -80.0, "COCOA", "z+", 0.5, TILE, RED_DK)
    for x, z, key, yy, q in ((-44.6, -53.0, "mail_trolley", y, 1), (-34.0, -52.0, "parcel_stack", y, 0), (-16.4, -52.6, "mail_sack", y, 0), (-13.0, -53.0, "mail_sack", y, 1), (10.6, -52.4, "parcel_tall", y, 0), (15.0, -53.0, "letter_scales", y, 0),
                             (35.0, -52.6, "mail_crate", y, 0), (44.0, -53.6, "mail_trolley", y, 0), (-24.0, -76.0, "parcel_stack", y, 0), (-26.8, -70.0, "parcel", y, 1), (1.8, -76.6, "parcel_lamp", y, 0), (-1.8, -74.0, "parcel_round", y, 0), (26.4, -76.4, "cello_case", y, 0), (23.0, -72.0, "mail_sack", y, 0),
                             (-56.6, -78.0, "snowman", 0.0, 0), (-31.0, -96.0, "coffee_pot", 0.0, 0), (-50.0, -96.0, "bicycle", 0.0, 1), (52.0, -98.0, "snow_shovel", 0.0, 0), (66.0, -96.0, "spare_tyre", 0.0, 0), (68.4, -82.0, "fuel_can", 0.0, 0), (6.0, -99.0, "traffic_cone", 0.0, 0), (-20.0, -52.6, "tube_canister", UU + 0.6, 0),
                             (18.0, -60.0, "snowman", UU + 0.6, 2), (-30.0, -61.0, "snow_shovel", UU + 0.6, 0)):
        place(b, key, x, z, yy, q)
    room(b, "the loading docks", rect(-50.0, 50.0, -63.6, -50.2), y, y + 8.0, (0.0, y, -56.0))
    room(b, "the van yard", rect(-70.0, 70.0, -103.0, -66.0), -1.0, 4.0, (12.5, 0.0, -82.0))


def _streets(b: ArenaArea, h: House, rng: random.Random) -> None:
    """The street in front, ploughed; the square with the giant pillar box;
    the little park and its frozen pond; the lane with the dog in it."""
    # pavements and the road, laid on the snow
    for piece in carve(rect(-96.0, 96.0, 70.0, 89.0), [rect(-24.4, 24.4, 70.0, 83.4), rect(-37.4, -22.6, 71.6, 86.4), BAKERY]):
        cover(b, piece, 0.0, "#c2cce0", 0.08)
    cover(b, rect(-98.0, 98.0, 90.0, 103.6), 0.0, "#7f8cae", 0.06)
    for x0, x1 in ((-98.0, -60.0), (-52.0, -12.0), (12.0, 58.0), (68.0, 98.0)):
        bx(b, x0, x1, 0.0, 0.9, 88.9, 90.2, SNOW, studs=True)
        bx(b, x0 + 1.0, x1 - 2.0, 0.9, 1.5, 89.1, 90.0, SNOW_SH)
    for k in range(9):
        cover(b, rect(-88.0 + k * 22.0, -80.0 + k * 22.0, 96.4, 97.0), 0.0, SNOW, 0.1, 0.02, studs=False)
    for x in (-88.0, -58.0, -46.0, 46.0, 66.0, 96.0):
        street_lamp(b, x, 87.2)
    for x in (-19.0, 19.0):
        street_lamp(b, x, 85.4)
    # the giant pillar box: a black iron foot with a door in it, a red drum
    cx, cz = -30.0, 79.0
    x0, x1, z0, z1 = cx - 7.0, cx + 7.0, cz - 7.0, cz + 7.0
    bx(b, x0, x1, 0.0, 9.6, z0, z0 + 1.2, INK)
    bx(b, x0, x1, 0.0, 9.6, z1 - 1.2, z1, INK)
    bx(b, x0, x0 + 1.2, 0.0, 9.6, z0 + 1.2, z1 - 1.2, INK)
    h.wall("z", x1 - 0.6, 1.2, z0 + 1.2, z1 - 1.2, 0.0, 9.6, INK, [(cz - 3.5, cz + 3.5, 0.0, 8.6)], frame=BRASS)
    bx(b, x0 - 0.5, x1 + 0.5, 9.6, 10.6, z0 - 0.5, z1 + 0.5, BRASS, material="metal")
    b.cyl([cx, 17.6, cz], [14.0, 14.0, 14.0], RED, material="metal")
    b.cyl([cx, 25.4, cz], [15.4, 1.6, 15.4], RED_DK, material="metal")
    b.cyl([cx, 27.0, cz], [16.4, 1.8, 16.4], RED, material="metal")
    b.add("hemi", [cx, 29.6, cz], [15.2, 3.6, 15.2], RED, material="metal", collide=False)
    b.add("hemi", [cx - 0.3, 30.2, cz - 0.4], [13.0, 3.4, 13.0], SNOW, collide=False)
    for facing, ox, oz in (("x+", 1.0, 0.0), ("z+", 0.0, 1.0)):
        turned(b, cx + ox * 6.9, 21.8, cz + oz * 6.9, 7.4, 1.6, 0.8, INK, facing, collide=False)
        turned(b, cx + ox * 7.0, 23.0, cz + oz * 7.0, 8.0, 0.6, 1.0, BRASS, facing, material="metal", collide=False)
        plaque(b, cx + ox * 7.0, 19.0, cz + oz * 7.0, "POST", facing, 2.2, TILE, RED_DK)
        turned(b, cx + ox * 7.0, 14.4, cz + oz * 7.0, 4.2, 5.0, 0.3, TILE, facing, decal="po_plate")
    plaque(b, x1, 9.12, cz, "POST YOURSELF", "x+", 0.6, "#ffe27a", INK)
    for a, c, d, e in ((PILLAR[0] - 0.6, PILLAR[1] + 0.6, PILLAR[2] - 0.6, PILLAR[2]), (PILLAR[0] - 0.6, PILLAR[1] + 0.6, PILLAR[3], PILLAR[3] + 0.6), (PILLAR[0] - 0.6, PILLAR[0], PILLAR[2], PILLAR[3])):
        bx(b, a, c, 0.0, 0.7, d, e, BRASS, material="metal")
    pool(b, x1 + 2.4, cz, 0.0, 5.0)
    # the west side: the park going up in steps, firs, the frozen pond, a seat
    slab(b, rect(-98.0, -84.0, -104.0, 66.0), 1.3, 1.3, SNOW, studs=True)
    slab(b, rect(-98.0, -91.0, -104.0, 66.0), 2.6, 1.3, SNOW_SH, studs=True)
    b.cyl([-75.6, 0.1, 26.0], [15.0, 0.2, 15.0], ICE, material="glass", alpha=0.8, collide=False)
    b.add("torus", [-75.6, 0.14, 26.0], [17.0, 0.7, 17.0], SNOW, collide=False)
    cover(b, rect(-72.0, -67.0, -60.0, 14.0), 0.0, "#b4c2e0", 0.06)
    cover(b, rect(-72.0, -67.0, 38.0, 70.0), 0.0, "#b4c2e0", 0.06)
    for x, z, y, t in ((-87.0, -52.0, 1.3, 15.0), (-94.0, -36.0, 2.6, 18.0), (-87.4, -14.0, 1.3, 13.0), (-94.4, 0.0, 2.6, 17.0), (-88.0, 12.0, 1.3, 14.0), (-94.0, 36.0, 2.6, 16.0), (-87.6, 46.0, 1.3, 13.0), (-94.6, 60.0, 2.6, 18.0), (-78.0, -44.0, 0.0, 12.0), (-94.0, -70.0, 2.6, 16.0)):
        fir(b, x, z, y, t)
    for z in (-22.0, 3.0, 44.0):
        stamp(b, fx.bench(6.0, wood=OAK, iron=INK), -82.4, z, 0.0, 1)
    for x, z in ((-74.0, -8.0), (-74.0, 44.0), (-74.0, -56.0)):
        street_lamp(b, x, z)
    # THE UNKNOWN POSTMAN, walking into a gale for ever
    slab(b, rect(-82.0, -74.0, -34.0, -26.0), 1.2, 1.2, STONE)
    bx(b, -80.4, -75.6, 1.2, 4.6, -32.4, -27.6, STONE)
    plaque(b, -75.6, 3.4, -30.0, "RAIN OR", "x+", 0.6, GOLD, STONE)
    plaque(b, -75.6, 2.4, -30.0, "SHINE", "x+", 0.6, GOLD, STONE)
    for part in ([-0.5, 5.7, 0.7, 0.9, 2.2, 0.9], [0.5, 5.7, -0.5, 0.9, 2.2, 0.9], [0.0, 7.9, 0.3, 2.1, 2.4, 1.2], [0.0, 9.8, 0.6, 1.4, 1.4, 1.3], [0.0, 10.7, 0.6, 1.9, 0.5, 1.8], [1.3, 7.8, -0.5, 1.0, 1.4, 1.7], [-1.35, 8.2, 0.9, 0.7, 0.8, 2.0]):
        px, py, pz, w, t, d = part
        b.box([-78.0 + pz, py, -30.0 - px], [d, t, w], "#7ab8a0", material="metal")
    bx(b, -78.3, -76.5, 10.95, 11.4, -30.9, -29.1, SNOW)
    # the east lane: the dog, coal, the bicycles, a wall of snow
    slab(b, rect(88.0, 98.0, -60.0, 58.0), 1.3, 1.3, SNOW, studs=True)
    for z in (-52.0, -34.0, 8.0, 50.0):
        fir(b, 93.4, z, 1.3, 14.0 + (z % 3))
    bx(b, 80.0, 88.0, 0.0, 5.0, 26.0, 33.0, "#ffb03a")
    bx(b, 79.88, 80.0, 0.0, 3.8, 27.8, 31.2, INK, collide=False)
    for k in range(3):
        bx(b, 79.4 + k * 0.3, 88.6 - k * 0.3, 5.0 + k * 0.8, 5.8 + k * 0.8, 25.4 + k * 1.3, 33.6 - k * 1.3, (RED, RED, SNOW)[k])
    plaque(b, 80.0, 4.4, 29.5, "KEVIN", "x-", 0.6, TILE, RED_DK)
    bx(b, 74.6, 74.9, 0.0, 4.4, 37.7, 38.0, WALNUT)
    bx(b, 71.8, 77.7, 2.9, 4.3, 37.5, 37.7, RED_DK)
    plaque(b, 74.75, 3.6, 37.5, "MIND THE DOG", "z-", 0.6, "#ffe27a", RED_DK)
    bx(b, 72.0, 86.0, 7.2, 7.7, -30.0, -22.0, TEAL)                               # the bicycle shed
    bx(b, 71.6, 86.4, 7.7, 8.4, -30.4, -21.6, SNOW)
    for x, z in ((72.4, -29.6), (85.6, -29.6), (72.4, -22.4), (85.6, -22.4)):
        bx(b, x - 0.3, x + 0.3, 0.0, 7.2, z - 0.3, z + 0.3, INK)
    bx(b, 72.0, 86.0, 0.0, 5.0, -29.8, -29.5, TEAL)
    for x, z in ((76.0, -44.0), (76.0, 12.0), (76.0, 48.0)):
        street_lamp(b, x, z)
    for x, z, w, d in ((-78.0, 62.0, 12.0, 6.0), (78.0, -12.0, 9.0, 6.0), (90.0, 87.4, 8.0, 3.0), (-86.0, 84.0, 14.0, 6.0)):
        drift(b, x, z, w, d, 0.0, 2.4)
    # the canteen's and the customs' back steps
    for sx, z0, z1, za, zb in ((-1.0, -11.8, -4.2, -4.2, 3.0), (1.0, -7.0, 1.0, -7.0, -14.0)):
        x0, x1 = sorted((sx * 64.3, sx * 70.0))
        slab(b, rect(x0, x1, z0, z1), MM, MM, STONE, studs=True)
        flight(b, "z", zb, za, x0, x1, 0.0, MM, STONE, fill=0.0, rise=1.0, studs=True)
        balus(b, "z", sx * 69.7, z0, z1, MM)
        balus(b, "x", (z0 + 0.3) if sx < 0 else (z1 - 0.3), x0, x1 - 0.5 if sx > 0 else x1, MM)
    for x, z, key, q in ((76.0, -25.0, "bicycle", 0), (79.4, -25.0, "bicycle", 0), (83.0, -25.0, "bicycle", 0), (-70.0, 6.0, "snow_shovel", 0), (-79.4, 40.4, "snowman", 1), (-70.0, -40.0, "parcel_tall", 0), (-46.0, 80.6, "post_box", 0), (44.0, 78.0, "wanted_board", 0),
                         (54.0, 84.0, "bicycle", 1), (-54.0, 76.0, "pigeon_basket", 0), (36.0, 72.0, "snowman", 0), (-60.0, 98.4, "traffic_cone", 0), (30.0, 99.0, "mail_sack", 0), (70.0, 6.0, "mail_trolley", 1), (84.0, 44.0, "parcel", 0), (-70.6, -70.0, "mail_crate", 0), (-10.0, 86.4, "post_box", 0), (69.0, -50.0, "box_pallet", 0)):
        place(b, key, x, z, 0.0, q)
    room(b, "the street", rect(-70.0, 70.0, 84.0, 103.0), -1.0, 4.0, (0.0, 0.0, 95.0))
    room(b, "the park", rect(-90.0, -66.0, -60.0, 64.0), -1.0, 5.0, (-70.0, 0.0, 10.0))


def _bakery(b: ArenaArea, h: House) -> None:
    """The Last Crumb: open all night, on account of the smell."""
    x0, x1, z0, z1 = BAKERY
    y, top = 0.5, 11.0
    slab(b, BAKERY, y, 0.5, "#e8c890")
    inner = rect(x0 + 0.8, x1 - 0.8, z0 + 0.8, z1 - 0.8)
    checker(b, inner, y, "#ffeccc", "#e88a5a", 4.0)
    west = [(65.0, 70.0, y + 2.6, y + 8.0)]
    south = [(75.0, 81.0, y + 2.6, y + 8.0)]
    h.wall("z", x0 + 0.4, 0.8, z0, z1, y, top, "#ffb85a", [(74.0, 80.0, y, y + 9.0)], west, frame=TILE, out=-1)
    h.wall("z", x1 - 0.4, 0.8, z0, z1, y, top, "#ffb85a", (), (), out=1)
    h.wall("x", z0 + 0.4, 0.8, x0 + 0.8, x1 - 0.8, y, top, "#ffb85a", (), [(80.0, 86.0, y + 2.6, y + 8.0)], frame=TILE, out=-1)
    h.wall("x", z1 - 0.4, 0.8, x0 + 0.8, x1 - 0.8, y, top, "#ffb85a", [(84.0, 90.0, y, y + 9.0)], south, frame=TILE, out=1)
    glow(b, "z", x0 + 0.1, -1, west)
    glow(b, "x", z1 - 0.1, 1, south)
    h.dress(inner, y, top, "#ffd88a", dado="#e86a3a")
    slab(b, rect(x0 - 0.8, x1 + 0.8, z0 - 0.8, z1 + 0.8), top + 0.8, 0.8, "#7a3a24")
    for k in range(4):
        bx(b, x0 - 0.6 + k * 2.4, x1 + 0.6 - k * 2.4, top + 0.8 + k * 1.1, top + 1.9 + k * 1.1, z0 - 0.6 + k * 2.4, z1 + 0.6 - k * 2.4, SNOW if k % 2 == 0 else SNOW_SH)
    chimney(b, 90.6, 65.0, top + 0.8, 6.0, 3.0, 1)
    for k in range(6):                     # the awnings
        bx(b, x0 - 1.8, x0, y + 8.6, y + 8.9, 62.4 + k * 1.7, 64.1 + k * 1.7, (RED, TILE)[k % 2])
        bx(b, 73.0 + k * 1.7, 74.7 + k * 1.7, y + 8.6, y + 8.9, z1, z1 + 1.8, (RED, TILE)[k % 2])
    plaque(b, x0, 10.4, 77.0, "LAST CRUMB", "x-", 1.0, "#ffe27a", "#7a3a24")
    plaque(b, 79.0, 10.4, z1, "LAST CRUMB", "z+", 1.0, "#ffe27a", "#7a3a24")
    # the ovens, the counter, the racks
    bx(b, x1 - 4.2, x1 - 0.8, y, y + 7.6, 68.0, 78.0, BRICK, decal="po_bricks").update({"dw": 1})
    for z in (70.4, 75.6):
        bx(b, x1 - 4.34, x1 - 4.2, y + 2.4, y + 4.8, z - 1.6, z + 1.6, "#ff9a3a", material="neon", collide=False)
        bx(b, x1 - 4.5, x1 - 4.2, y + 4.8, y + 5.3, z - 2.0, z + 2.0, INK)
    stamp(b, fx.counter(9.0, 2.6, body="#fff0d2", top=OAK, doors="#e86a3a"), 79.6, 70.4, y, 3)
    stamp(b, shelves(7.0, 2, d=1.8, c=HONEY), 77.4, 63.8, y)
    for x, z in ((76.0, 78.0), (84.6, 72.0)):
        lamp(b, x, z, top, 0.8, 1.2, floor=y)
    for x, z, key, yy, q in ((79.6, 67.6, "croissants", 3.2, 0), (79.6, 70.4, "bread_tray", 3.2, 1), (79.6, 73.4, "pie", 3.2, 0), (75.4, 63.8, "baguettes", 3.7, 0), (79.0, 63.8, "bread_tray", 3.7, 0), (77.2, 63.8, "gateau", 0.3, 0),
                             (89.6, 81.0, "flour_sack", 0.0, 0), (87.6, 66.0, "flour_sack", 0.0, 0), (74.4, 71.6, "bistro_chair", 0.0, 1), (82.4, 81.8, "milk_churn", 0.0, 0)):
        place(b, key, x, z, y + yy, q)
    room(b, "the bakery", inner, y, y + 8.0, (76.0, y, 76.0))


HOUSES = ["#c8644a", "#4a7ab8", "#d8a24a", "#5a9a78", "#a85a78", "#7a6ab0", "#d8785a", "#3f8a9a"]


def _town(b: ArenaArea, rng: random.Random) -> None:
    """The town all round: house fronts as deep as the margin, shoulder to
    shoulder, lit windows, snow on every roof; roofs and a spire beyond."""
    hx, hz, m = HALF[0], HALF[1], b.margin
    n = 0
    for side, along, at, out, lo, hi in (("z+", "x", hz, 1.0, -hx - m, hx + m), ("z-", "x", -hz, -1.0, -hx - m, hx + m), ("x+", "z", hx, 1.0, -hz, hz), ("x-", "z", -hx, -1.0, -hz, hz)):
        u = lo
        while u < hi - 1.0:
            w = min(hi - u, rng.uniform(19.0, 27.0))
            if hi - (u + w) < 9.0:
                w = hi - u
            tall, c = rng.uniform(15.0, 25.0), HOUSES[n % len(HOUSES)]
            n += 1

            def put(u0, u1, y0, y1, d0, d1, col, **kw):
                a, e = sorted((at + out * d0, at + out * d1))
                return bx(b, u0, u1, y0, y1, a, e, col, **kw) if along == "x" else bx(b, a, e, y0, y1, u0, u1, col, **kw)
            put(u, u + w, 0.0, tall, 0.0, m, c)
            put(u + 0.1, u + w - 0.1, 0.0, 1.2, -0.3, 0.0, STONE)
            put(u - 0.3 if u > lo else u, u + w, tall, tall + 0.7, -0.7, m, INK)
            for k in range(2):
                put(u + 0.4 + k * w * 0.14, u + w - 0.4 - k * w * 0.14, tall + 0.7 + k * 1.7, tall + 2.4 + k * 1.7, -0.4 + k * 2.4, m, (SNOW, SNOW_SH)[k])
            facing = {"z+": "z-", "z-": "z+", "x+": "x-", "x-": "x+"}[side]
            cols = 3 if w > 22.0 else 2
            for row in range(2 if tall > 18.0 else 1):
                for k in range(cols):
                    if (n * 5 + row * 3 + k * 7) % 4 == 0:
                        continue
                    uu, yy = u + w * (k + 0.5) / cols, 10.4 + row * 6.6
                    x, z = (uu, at - out * 0.1) if along == "x" else (at - out * 0.1, uu)
                    turned(b, x, yy, z, 3.6, 4.4, 0.24, WARM, facing, material="neon", decal="po_window", collide=False)
            uu = u + w * 0.5
            put(uu - 1.6, uu + 1.6, 0.0, 7.0, -0.36, 0.0, (TEAL_DK, RED_DK, NAVY, WALNUT)[n % 4])
            put(uu - 2.4, uu + 2.4, 7.0, 7.5, -1.2, 0.0, SNOW, collide=False)
            if n % 3 == 0:
                put(u + w * 0.78 - 1.4, u + w * 0.78 + 1.4, tall + 2.0, tall + 8.0, 5.0, 8.0, BRICK)
                put(u + w * 0.78 - 1.6, u + w * 0.78 + 1.6, tall + 8.0, tall + 8.6, 4.8, 8.2, SNOW)
            u += w
    # beyond: a jumble of roofs in the blue, the viaduct the night mail runs on
    for k in range(38):
        a = math.tau * k / 38.0 + rng.uniform(-0.05, 0.05)
        d = rng.uniform(150.0, 215.0)
        x, z, w, t = math.sin(a) * d * 1.05, math.cos(a) * d * 1.1, rng.uniform(20.0, 38.0), rng.uniform(22.0, 52.0)
        if z > 118.0 and abs(z - 150.0) < 26.0:
            z += 44.0
        c = ("#3a4a86", "#46558f", "#334078", "#52629c")[k % 4]
        sink = 2.0 + k * 0.07
        b.box([x, (t - sink) / 2.0, z], [w, t + sink, w * 0.8], c, collide=False)
        b.box([x, t + 0.9, z], [w + 1.0, 1.8, w * 0.8 + 1.0], "#dfe8fa", collide=False)
    b.box([-126.0, 40.0, -150.0], [16.0, 82.0, 16.0], "#4a5a98", collide=False)
    b.cone([-126.0, 98.0, -150.0], [19.0, 36.0, 19.0], "#dfe8fa", collide=False)
    for k in range(15):
        x = -210.0 + k * 30.0
        b.box([x, 20.5, 150.0], [5.0, 43.0, 9.0], "#6a5a78", collide=False)
    b.box([0.0, 44.0, 150.0], [460.0, 4.0, 10.0], "#7a6a88", collide=False)
    for z in (145.4, 154.6):
        b.box([0.0, 47.0, z], [460.0, 2.0, 0.8], "#dfe8fa", collide=False)


# ================================================================ what moves
def _helix_path(first: int, down: bool = False) -> List[List[float]]:
    """The way a parcel takes up one of the tower's belts, turntable to
    turntable (or down it)."""
    path = []
    for k in range(7):
        sx, sz = CORNER[RING[(first + k) % 4]]
        level = BB + 6.0 * k + BELT_H + 0.52
        here = (sx * 7.75, CZ + sz * 7.75)
        axis, side, d0, _ = _side(RING[(first + k) % 4])
        if k:                              # in off the slope, over the table
            axis_in, side_in, d_in, _ = _side(RING[(first + k - 1) % 4])
            u = -d_in * 6.0
            path.append([side_in * 7.75, level, CZ + u] if axis_in == "z" else [u, level, CZ + side_in * 7.75])
        path.append([here[0], level, here[1]])
        if k < 6:
            u = d0 * 6.0
            path.append([side * 7.75, level, CZ + u] if axis == "z" else [u, level, CZ + side * 7.75])
    return path[::-1] if down else path


def _rigs(b: ArenaArea) -> None:
    """Everything that moves (drawn by static/js/worlds/prop_panic/postoffice.js
    and the world's own shared rigs)."""
    pi, half = math.pi, math.pi / 2.0
    # ---- the sky and the snow
    rig(b, "pp_weather", 0.0, 30.0, 0.0, weather="snow", wind=[0.7, 0.3])
    rig(b, "pp_clouds", 0.0, 0.0, 0.0, n=9, h=150.0, span=900.0, colour="#8a9ad4", a=0.5, speed=2.0)
    rig(b, "pp_moon", -320.0, 285.0, -220.0, yaw=0.95, s=66.0, colour="#fff4cc", halo="#b8c8ff", sea="#e8d8a0")
    for x, y, z in ((57.0, 38.6, -46.4), (58.0, 38.6, 57.0), (-57.0, 38.6, 57.4), (-33.0, 38.6, 59.6)):
        rig(b, "pp_smoke", x, y, z, n=7, size=3.2, rise=2.2, life=7.0, colour="#c8d2ee", a=0.4, wind=[1.4, 0.6])
    rig(b, "pp_smoke", 90.6, 20.4, 65.0, n=7, size=2.4, rise=2.0, life=6.0, colour="#f2e6d8", a=0.4, wind=[1.0, 0.5])
    rig(b, "pp_flag", 19.0, 63.6, 55.0, w=9.0, h=5.0, colours=[RED, RED, TILE, "#2f55c8"])
    rig(b, "postoffice_nightmail", 0.0, 46.2, 150.0)
    # ---- the hall
    rig(b, "postoffice_flock", 1.0, 39.0, -8.0, shape_p=[3.0, 35.6, 17.6], rx=24.0, rz=25.0, n=110)
    rig(b, "postoffice_belt", 0.0, 10.0, CZ, run_path=_helix_path(0), speed=3.4, gap=6.5, seed=1, reach=70.0)
    rig(b, "postoffice_belt", 0.0, 10.0, CZ, run_path=_helix_path(2, True), speed=3.0, gap=7.5, seed=2, reach=70.0)
    rig(b, "postoffice_belt", 0.0, OVER_Y, -5.0, run_path=[[x, OVER_Y, z] for x, z in OVERHEAD], loop=True, speed=4.2, gap=7.0, seed=3, reach=60.0)
    rig(b, "postoffice_belt", 45.0, 8.0, -46.3, run_path=[[38.2, MM + 3.0, -46.3], [52.2, MM + 3.0, -46.3]], speed=1.7, gap=4.4, seed=4, reach=30.0)
    rig(b, "postoffice_lift", 0.0, 10.0, CZ, floors=[BB, MM, UU, AA], top=41.0)
    rig(b, "postoffice_tubes", 0.0, 45.2, CZ, ends_path=[[x, 45.2, z] for x, z in ((-35.0, -30.0), (-35.0, -4.0), (35.0, -16.0), (35.0, 13.0), (-13.0, 32.6), (13.0, 32.6), (-20.0, -47.6), (20.0, -47.6))])
    rig(b, "postoffice_board", GAL_E - 1.06, UU + 7.3, 1.0, yaw=-half, w=21.2, h=6.2)
    rig(b, "postoffice_bags", 1.0, 26.4, -7.0, loop_path=[[-20.6, 26.4, -37.0], [22.6, 26.4, -37.0], [22.6, 26.4, 21.4], [-20.6, 26.4, 21.4]], up=22.0)
    rig(b, "postoffice_sorter", 0.0, MM, -34.8)
    rig(b, "postoffice_clerks", 0.0, MM, 6.0, people_xz=[
        [-20.6, 18.8, pi, MM, "sort"], [-17.0, 13.2, 0.0, MM, "sort"], [18.0, 26.4, pi, MM, "sort"], [20.6, 13.2, 0.0, MM, "sort"],
        [25.4, -12.8, -half, MM, "sort"], [-25.8, -30.0, half, MM, "sort"], [34.2, -15.0, half, MM + 3.1, "ladder"], [34.2, 9.0, half, MM + 4.7, "ladder"]])
    rig(b, "postoffice_clerks", 0.0, MM, 50.0, people_xz=[
        [-42.35, 44.3, 0.0, MM, "clerk"], [-13.15, 44.3, 0.0, MM, "clerk"], [13.15, 44.3, 0.0, MM, "clerk"], [35.05, 44.3, 0.0, MM, "clerk"],
        [13.15, 50.7, pi, MM, "wait"], [13.6, 53.9, pi, MM, "wait"], [12.9, 57.0, pi + 0.2, MM, "wait"], [-42.6, 50.6, pi, MM, "wait"], [-57.6, 45.2, -half, MM, "wait"]])
    rig(b, "postoffice_clerks", 44.0, MM, 0.0, people_xz=[[41.6, -12.7, 0.0, MM, "clerk"], [-30.2, -18.2, -half, BB, "sort"], [30.2, -18.2, half, BB, "sort"], [30.2, 18.0, half, BB, "sort"]])
    rig(b, "postoffice_clerks", 0.0, UU, 20.0, people_xz=[
        [-53.0, -37.1, pi, UU, "read"], [-47.4, -44.2, 0.0, UU, "read"], [-52.6, 42.2, pi, UU, "office"], [-35.6, 47.4, half, UU, "office"],
        [-53.0, 57.9, 0.0, UU, "office"], [60.2, 5.6, -half, UU, "guard"], [39.0, -11.0, 0.6, UU, "guard"]])
    for path, load, speed, seed, loop in (
            ([[24.6, MM, -44.6], [32.4, MM, -44.6], [32.4, MM, 29.8], [0.0, MM, 29.8], [0.0, MM, 41.6]], "trolley", 3.2, 1, False),
            ([[0.0, MM, -75.0], [0.0, MM, -56.6], [-25.0, MM, -56.6], [-25.0, MM, -44.8], [-9.6, MM, -44.8]], "sack", 3.0, 2, False),
            ([[-32.2, UU, 20.4], [-32.2, UU, -44.6], [31.6, UU, -44.6], [31.6, UU, 29.6], [-32.2, UU, 29.6]], "parcel", 3.0, 3, True),
            ([[59.0, 0.1, 86.2], [26.4, 0.1, 86.2], [22.0, 0.1, 88.0], [-16.0, 0.1, 88.0], [-52.0, 0.1, 88.0]], "bag", 3.4, 4, False),
            ([[20.6, BB, -44.4], [20.6, BB, 28.2], [-20.6, BB, 28.2], [-20.6, BB, -44.4]], "trolley", 3.0, 5, True),
            ([[-36.0, BB, -57.4], [29.0, BB, -57.4]], "sack", 2.8, 6, False),
            ([[40.4, AA, -44.0], [40.4, AA, 32.0]], "bag", 2.6, 7, False)):
        rig(b, "postoffice_porter", path[0][0], path[0][1], path[0][2], round_path=path, load=load, speed=speed, seed=seed, **({"loop": True} if loop else {}))
    rig(b, "postoffice_holes", -33.5, 17.0, -10.0, moon_p=[-33.4, MM + 4.8, -21.65], santa_p=[-33.2, MM + 8.4, 4.1], sea_p=[-33.6, MM + 0.1, 29.4],
        socks_p=[-33.6, UU + 0.1, -21.65], camelot_p=[-33.6, AA + 0.1, -21.65], mars_p=[-33.4, UU + 0.1, -38.6])
    rig(b, "postoffice_eyes", -35.0, MM, -13.0, eyes_xz=[[-35.6, -13.35, half, MM + 1.9, 1.5], [57.02, -11.1, -half, MM + 2.95, 1.0], [-56.8, 3.6, half, BB + 3.6, 1.1]], paw_p=[57.1, MM + 1.0, -11.9], yaw=-half)
    for x, y, z, yaw, w, h in ((-14.5, 42.6, 33.1, pi, 5.0, 11.0), (14.5, 42.6, 33.1, pi, 5.0, 11.0), (-14.9, 15.5, 72.9, 0.0, 5.0, 5.4), (14.9, 15.5, 72.9, 0.0, 5.0, 5.4),
                               (-23.7, 44.0, 47.6, half, 5.0, 11.5), (23.7, 44.0, 40.0, -half, 5.0, 11.5), (23.7, 44.0, 56.0, -half, 5.0, 11.5)):
        rig(b, "postoffice_banner", x, y, z, yaw=yaw, w=w, h=h)
    # ---- the rooms round it
    rig(b, "postoffice_press", 50.5, MM + 6.3, -33.0, lift=3.3, top=25.6)
    rig(b, "postoffice_stampers", 45.0, 12.5, -46.2, at_xz=[[41.0, -46.2], [45.0, -46.2], [49.0, -46.2]])
    rig(b, "postoffice_keys", -50.0, MM, -40.0, people_xz=[[-58.0, -42.6, pi], [-50.0, -42.6, pi], [-42.6, -42.6, pi], [-50.0, -34.6, pi]], map_p=[-WX - 0.4, MM + 7.0, -41.6])
    rig(b, "postoffice_soup", -48.0, MM, -6.0, cook_p=[-41.6, MM, -14.4], people_xz=[[-59.6, 4.4, pi], [-55.4, -0.4, 0.0], [-57.4, 4.4, pi], [-58.6, -17.0, 0.0]],
        hot_path=[[-39.6, MM + 5.6, -11.8], [-42.3, MM + 4.8, -12.2], [-59.8, MM + 4.6, -14.6]])
    rig(b, "postoffice_lens", -54.0, UU + 8.6, -40.6, table=UU + 3.0)
    rig(b, "postoffice_office", 0.0, UU, 48.0, clocks_path=[[-20.6 + (k % 3) * 4.6, UU + 8.4 - (k // 3) * 3.6, SZ + 0.84] for k in range(6)], globe_p=[17.4, UU + 1.6, 56.0],
        fire_p=[15.4, UU + 0.9, SZ + 1.7], eyes_p=[15.4, UU + 9.42, SZ + 0.6], chief_p=[-1.0, UU + 0.6, 59.3])
    rig(b, "postoffice_sleepers", 48.0, UU, 48.0, beds_xz=[[37.6, 58.0, pi, 2.64], [45.0, 58.0, pi, 6.64], [52.4, 58.0, pi, 2.64], [59.8, 58.0, pi, 6.64], [43.0, 39.4, 0.0, 2.64]], stove_p=[54.6, UU + 1.5, 47.3])
    rig(b, "postoffice_hands", -9.0, 38.0, Z1 + 0.06, r=5.6)
    rig(b, "postoffice_works", -9.0, AA + 3.0, 51.0)
    rig(b, "postoffice_pigeons", 53.5, AA + 0.44, 12.0, in_rect=[49.0, 58.0, 6.0, 18.0], n=8, out=4,
        out_path=[[59.0, 36.0, 12.0], [66.0, 37.4, 13.0], [80.0, 43.0, 34.0], [66.0, 46.0, 74.0], [16.0, 44.0, 92.0], [-34.0, 46.0, 86.0], [-72.0, 48.0, 50.0], [-46.0, 54.0, 8.0], [0.0, 60.0, 14.0], [44.0, 52.0, -2.0], [72.0, 42.0, -4.0], [70.0, 37.0, 9.0]])
    # ---- under it
    rig(b, "postoffice_boiler", -50.0, BB, -19.6, door_p=[-47.66, BB + 1.3, -19.6], gauge_p=[-47.76, BB + 6.4, -19.6], stoker_p=[-43.4, BB, -18.2], dig=2.4, throw=-1.9)
    rig(b, "postoffice_bombs", 52.0, BB, -6.0, yaw=pi, probe_p=[50.6, BB, -3.9], box_p=[50.6, BB + 2.6, -11.0], tick_path=[[60.0, BB + 4.4, 7.4], [57.2, BB + 5.4, -11.7]])
    rig(b, "postoffice_train", 0.0, -10.1, -70.0)
    lx, lz = 37.0, 51.0
    rig(b, "postoffice_sea", 0.0, V + 2.0, 66.0, light_p=[lx, sea_y(lx, lz) + 11.3, lz], hearth_p=[-41.9, sea_y(-42.0, 66.0) + 0.1, 66.2], drop_p=[-30.0, sea_y(-30.0, 79.0) + 0.2, 79.0], fall=17.0,
        desk_p=[11.0, sea_y(11.0, 74.6) + 3.9, 73.9])
    # ---- and outside
    rig(b, "postoffice_yard", 0.0, MM, -84.0, vans_xz=[[x, -83.1] for x in VANS], fire_p=[-37.0, 2.5, -94.0], men_xz=[[-33.4, -93.4, -half - 0.2], [-39.6, -91.4, 2.35], [-38.6, -97.0, 0.5]])
    rig(b, "postoffice_skater", -75.6, 0.24, 26.0, a=5.0, b=4.0)
    rig(b, "postoffice_dog", 79.9, 0.0, 29.5)
    rig(b, "postoffice_baker", 84.0, 0.5, 74.0, round_path=[[84.4, 0.6, 70.4], [84.4, 0.6, 75.6], [83.0, 0.6, 79.0]], ovens_path=[[89.6, 3.0, 70.4], [89.6, 3.0, 75.6]])
    rig(b, "postoffice_singers", 31.0, 0.0, 87.6, people_xz=[[28.0, 87.2, 0.1], [30.4, 87.8, 0.0], [32.6, 87.6, -0.05], [35.0, 87.2, -0.2]])


# ================================================================ where everybody goes
def _clutter(b: ArenaArea) -> None:
    """What stands in the giant pigeonholes, and the crowds of the commoner
    things: a hider needs others of its own kind about."""
    hole = -33.2
    for y, z, key, q in ((MM, -46.6, "message_bottle", 1), (MM, -43.8, "idol", 1), (MM, -40.0, "gramophone", 1), (MM, -37.4, "alarm_clock", 1), (MM, -12.0, "teddy_bear", 1), (MM, -15.6, "suitcase", 1), (MM, 11.0, "parcel", 1), (MM, 13.8, "parcel_bent", 1),
                         (UU, -46.4, "hourglass", 1), (UU, -43.9, "parcel_round", 1), (UU, -14.8, "parcel_lamp", 1), (UU, -12.0, "post_box", 1), (UU, 2.6, "mail_sack", 1), (UU, 5.8, "parcel", 1), (UU, 10.4, "parcel_long", 1), (UU, 13.2, "mail_crate", 1), (UU, 29.4, "parcel_stack", 1),
                         (AA, -46.4, "big_letter", 1), (AA, -43.6, "parcel_tall", 1), (AA, -38.6, "message_bottle", 1), (AA, -14.8, "umbrella_stand", 1), (AA, -11.8, "suitcase", 1), (AA, 4.0, "parcel_round", 1), (AA, 12.0, "form_tower", 1), (AA, 27.8, "mail_sack", 1), (AA, 31.0, "parcel", 1)):
        place(b, key, hole, z, y + 0.12, q)
    for x, z, key, yy, q in (
            # the floor of the hall, and its galleries
            (-14.6, -42.6, "mail_sack", MM, 0), (-11.6, -43.0, "mail_sack", MM, 1), (12.0, -43.0, "parcel_stack", MM, 0), (15.4, -43.2, "mail_sack", MM, 0), (-20.4, 29.0, "mail_trolley", MM, 1), (21.4, 29.6, "parcel_stack", MM, 0), (-9.6, 30.6, "parcel", MM, 0),
            (10.4, 31.0, "mail_crate", MM, 0), (-22.6, 15.9, "letter_bundle", MM + 3.15, 0), (20.6, 14.9, "parcel", MM + 3.15, 0), (16.2, 24.7, "letter_bundle", MM + 3.15, 0), (-17.0, 24.7, "in_tray", MM + 3.15, 0), (23.7, -9.4, "parcel_round", MM + 3.15, 1),
            (-24.1, -29.0, "glue_pot", MM + 3.15, 1), (33.8, -24.0, "mail_trolley", MM, 0), (33.9, 14.0, "post_box", MM, 3), (-27.0, -38.0, "sorter_stool", MM, 0), (27.4, -6.0, "sorter_stool", MM, 0), (-25.6, 24.0, "parcel_tall", MM, 0),
            (34.0, -12.6, "mail_trolley", UU, 0), (33.6, 11.0, "parcel_tall", UU, 0), (-8.0, -46.8, "parcel_stack", UU, 0), (12.0, -46.6, "mail_sack", UU, 0), (-26.4, -46.0, "rubber_plant", UU, 0), (33.4, 30.6, "mail_crate", UU, 0), (-14.0, 31.0, "parcel_long", UU, 0), (18.6, 31.2, "sorter_stool", UU, 0),
            (33.8, -18.0, "parcel", AA, 0), (33.6, -2.0, "parcel_stack", AA, 0), (-6.0, -46.8, "parcel_lamp", AA, 0), (14.0, -46.6, "parcel_tall", AA, 0), (-24.0, 31.0, "mail_trolley", AA, 1), (22.0, 31.0, "parcel_round", AA, 0), (33.4, 12.0, "mail_sack", AA, 0), (-27.0, -46.2, "form_tower", AA, 0),
            # the wings
            (-52.6, -24.6, "telegraph", MM, 0), (-61.0, -36.8, "telegraph", MM, 1), (-46.0, -24.0, "sorter_stool", MM, 0), (-46.4, 0.4, "parcel", MM, 0), (-61.0, 32.0, "parcel_stack", MM, 0), (-42.0, 32.0, "mail_sack", MM, 0), (60.6, -38.0, "ink_pad", MM, 3),
            (40.2, -36.4, "parcel_stack", MM, 0), (52.6, 8.4, "parcel_lamp", MM, 0), (-31.0, 61.0, "closed_sign", MM, 2), (3.6, 38.4, "parcel_tall", MM, 0), (-5.0, 38.0, "mail_crate", MM, 0), (52.6, 60.6, "complaints_box", MM, 2), (-55.0, 60.6, "post_box", MM, 2), (22.6, 52.6, "sorter_stool", MM, 0),
            (-54.0, -31.0, "letter_scales", UU, 0), (-38.8, -24.4, "reading_glass", UU, 3), (-51.0, -21.0, "message_bottle", UU, 0), (-46.0, 4.8, "uniform", UU, 2), (-61.0, 1.0, "fire_boots", UU, 1), (-46.6, -8.0, "postie_cap", UU, 0), (-41.0, 31.6, "parcel", UU, 0), (-60.6, 9.0, "parcel_tall", UU, 0),
            (-30.6, 36.6, "form_tower", UU, 0), (-46.4, 37.2, "wanted_board", UU, 0), (36.0, 47.2, "alarm_clock", UU, 0), (49.0, 37.0, "fire_boots", UU, 0), (33.4, 36.6, "uniform", UU, 0), (47.0, 30.6, "big_letter", UU, 2), (61.0, 26.0, "reading_glass", UU, 3), (40.0, -5.0, "stanchion", UU, 0),
            # the roofs, the basement
            (38.6, -30.0, "snowman", AA, 1), (38.4, 14.0, "pigeon_basket", AA, 1), (44.6, -14.0, "snow_shovel", AA + 0.7, 0), (58.0, 46.0, "parcel_tall", AA + 0.7, 0), (34.0, 54.0, "pigeon_basket", AA + 0.7, 0), (-46.0, 41.0, "mail_crate", AA, 0), (-38.0, 46.6, "snow_shovel", AA, 1),
            (-27.6, -35.0, "mail_trolley", BB, 0), (28.6, 20.6, "mail_trolley", BB, 1), (-12.0, -30.6, "parcel", BB, 0), (-8.6, -31.0, "parcel_round", BB, 0), (10.0, -30.6, "mail_sack", BB, 0), (-33.0, 18.0, "parcel_tall", BB, 0), (32.6, -33.0, "parcel_stack", BB, 0), (-26.6, 30.0, "mail_crate", BB, 0), (24.0, 30.4, "parcel_lamp", BB, 0),
            (-42.4, -9.0, "mail_sack", BB, 0), (-52.0, 0.0, "parcel", BB, 0), (42.6, -11.6, "parcel_lamp", BB, 0), (52.0, 9.0, "parcel_long", BB, 0), (-16.0, -61.0, "post_box", BB, 0), (40.0, -61.0, "parcel_tall", BB, 0), (-30.6, -61.0, "mail_sack", BB, 0),
            (-40.6, 37.0, "mail_crate", BB, 0), (27.0, 37.0, "mail_sack", BB, 0),
            # outside
            (-20.0, -62.0, "parcel", MM, 0), (30.0, -58.6, "parcel_stack", MM, 0), (62.0, -72.0, "mail_crate", 0.0, 0), (-66.0, -98.0, "snowman", 0.0, 1), (20.0, -97.0, "mail_sack", 0.0, 0), (48.0, -80.0, "parcel_tall", 0.0, 0),
            (-51.0, 92.6, "snowman", 0.0, 2), (62.0, 92.6, "post_box", 0.0, 2), (18.0, 93.0, "parcel", 0.0, 0), (-72.6, 54.0, "mail_sack", 0.0, 0), (-79.0, -14.0, "snow_shovel", 0.0, 0), (-70.0, 30.0, "pigeon_basket", 0.0, 1), (72.0, 40.6, "parcel_stack", 0.0, 0), (78.6, 0.0, "snowman", 0.0, 3),
            (74.6, 54.0, "mail_sack", 0.0, 0), (80.0, -40.0, "parcel_tall", 0.0, 0), (76.0, 81.4, "bread_tray", 0.5, 0), (88.4, 79.6, "bread_tray", 0.5, 1), (74.0, 80.6, "post_box", 0.5, 1)):
        place(b, key, x, z, yy, q)


def _meta(b: ArenaArea) -> None:
    """Where the round starts, hides, looks and watches from."""
    half = math.pi / 2.0
    b.mark("pen", 49.6, MM, 22.0, r=13.0)
    for x in (43.4, 47.4, 51.4, 55.0):
        for z, yaw in ((17.6, 0.0), (28.2, math.pi)):
            b.team_spawn("hunters", x, MM + 0.3, z, yaw)
    for x, y, z, yaw in ((-3.0, MM, 57.0, 0.0), (-46.0, MM, 41.0, half), (0.0, MM, 13.4, math.pi), (-46.0, MM, -6.6, half), (-46.0, MM, -29.0, 0.0), (29.0, MM, -43.8, 0.0), (-26.6, UU, -24.0, half), (32.0, UU, -30.0, -half),
                         (0.0, UU, 43.0, math.pi), (-44.6, UU, 40.6, 0.0), (49.0, UU, 49.6, math.pi), (40.0, UU, 12.6, 0.0), (0.0, AA, 29.6, math.pi), (0.0, BB, 20.0, math.pi), (-4.0, BB, 38.8, 0.0), (0.0, 0.0, 93.0, math.pi)):
        b.team_spawn("props", x, y + 0.3, z, yaw)
    spots = Spots(b)
    for level, x, z in (
            (MM, -60.4, -31.0), (MM, -46.6, -35.0), (MM, -40.0, -28.6), (MM, -61.0, -6.0), (MM, -52.6, -10.4), (MM, -45.6, 4.0), (MM, -50.6, 31.0), (MM, -42.0, 13.4), (MM, -32.6, -45.2), (MM, -32.6, 12.2), (MM, 26.0, -44.4), (MM, 8.0, 27.6),
            (MM, 40.0, -23.0), (MM, 57.0, -40.6), (MM, -57.0, 55.6), (MM, -46.6, 37.6), (MM, 31.0, 59.6), (MM, 57.0, 60.0), (MM, 2.0, 40.0), (MM, -36.0, 59.6), (MM, -39.6, -55.0), (MM, 12.6, -56.4), (MM, 39.0, -56.0), (MM, 0.0, -71.0),
            (UU, 39.0, -42.0), (UU, -58.4, -44.4), (UU, -42.6, -25.6), (UU, -55.4, -22.0), (UU, -51.0, -11.6), (UU, -45.0, 2.0), (UU, -42.0, 27.0), (UU, -32.6, 4.0), (UU, 33.0, 8.0), (UU, 19.0, -45.4), (UU, -19.0, 30.4),
            (UU, -58.0, 40.2), (UU, -44.0, 57.4), (UU, -30.4, 45.0), (UU, -19.6, 45.0), (UU, 20.0, 47.0), (UU, 8.6, 39.0), (UU, 28.6, 56.0), (UU, 57.4, 40.6), (UU, 32.0, 38.0), (UU, 41.0, -9.6), (UU, 59.4, 15.0), (UU, 48.0, 27.6),
            (AA, -50.2, -38.4), (AA, -41.0, -33.0), (AA, -46.0, -17.0), (AA, -57.6, 0.6), (AA, -42.0, 27.6), (AA, -32.6, -13.4), (AA, 33.0, -8.0), (AA, -2.0, -45.6), (AA, 20.0, 30.0), (AA, 10.0, 40.0), (AA, 19.0, 52.4), (AA, -19.0, 45.0),
            (AA + 0.4, 55.0, 8.0), (AA, 40.4, -37.0), (AA, 40.4, 20.0), (AA, -48.0, 47.6), (BB, -30.4, -33.0), (BB, 30.0, -4.4), (BB, 6.0, -42.0), (BB, -13.0, 28.4), (BB, 26.6, 26.0), (BB, -42.0, 26.0), (BB, -58.0, -6.6), (BB, -42.4, -3.0),
            (BB, 44.0, -8.6), (BB, 58.0, -2.6), (BB, -40.0, -55.4), (BB, 29.0, -54.4), (BB, -38.0, 39.0), (BB, 16.0, 39.4), (sea_y(-12.0, 57.0), -12.0, 57.0), (sea_y(5.0, 66.0), 5.0, 66.0), (sea_y(30.0, 71.0), 30.0, 71.0), (sea_y(-20.0, 80.0), -20.0, 80.0),
            (0.0, -53.0, -80.0), (0.0, 60.0, -94.0), (0.0, -50.6, 80.6), (0.0, 48.6, 80.6), (0.0, -71.0, -43.0), (0.0, -74.6, 40.0), (0.0, 79.0, -27.0), (0.5, 86.6, 79.0)):
        spots.mark("hide", level, x, z)
    seen = {}
    for name, level, x, z in (
            ("the sorting hall", MM, -20.6, 27.4), ("the Sorter", MM, 0.0, -28.4), ("the telegraph office", MM, -45.0, -30.5), ("the canteen", MM, -48.0, -4.6), ("the back stairs", MM, -45.6, 22.0), ("the stamp press", MM, 41.0, -28.6), ("customs", MM, 49.5, -3.0),
            ("the counter hall", MM, 0.0, 57.0), ("the phone boxes", MM, -53.0, 41.6), ("the loading docks", MM, 6.0, -57.0), ("the galleries", UU, 32.0, -12.0), ("the reading room", UU, -45.0, -30.5), ("the uniform store", UU, -48.0, -4.6), ("the forms department", UU, -44.4, 40.8),
            ("the Postmaster General's office", UU, 0.0, 44.0), ("the dormitory", UU, 48.0, 44.0), ("the stamp museum", UU, 42.6, 10.6), ("the returned goods attic", AA, -46.0, -30.0), ("the lost umbrellas", AA, -48.0, -5.0), ("the clock room", AA, 0.0, 45.0), ("the pigeon loft", AA + 0.4, 53.6, 12.0),
            ("the belts", BB, 0.0, 14.0), ("the boiler room", BB, -47.0, -5.0), ("suspicious parcels", BB, 44.0, -3.0), ("the Mail Rail", BB, 0.0, -56.0), ("the sea of letters", sea_y(0.0, 66.0), 0.0, 66.0), ("the street", 0.0, 0.0, 95.0)):
        spots.mark("search", level, x, z, name=name)
        seen[name] = (x, z)
    for x, z, name in ((-75.0, 26.0, "the pond"), (-30.0, 79.0, "the giant pillar box"), (83.0, 73.0, "the bakery"), (12.5, -82.0, "the van yard"), (40.4, -10.0, "the roof"), (80.0, 29.5, "Kevin's kennel"), (-78.0, -30.0, "the Unknown Postman"), (79.0, -26.0, "the bicycle shed"), (0.0, 40.0, "the quay")):
        b.landmark(x, z, name)
    for name, (x, z) in seen.items():
        b.landmark(x, z, name)
    b.camera(6.0, 9.0, 101.0, -2.0, 25.0, 64.0)
    b.camera(0.0, 12.5, 31.0, 0.0, 19.0, -8.0)
    b.camera(-20.0, -2.4, 46.0, 20.0, -9.4, 70.0)
    b.camera(33.0, 38.6, 30.0, -20.0, 22.0, -20.0)
    b.camera(60.0, 15.0, 101.0, -30.0, 14.0, 60.0)
    b.extra.update({"accent": RED, "twist": "deliver", "pen_key": "pen", "round_seconds": 260.0, "dropped_spots": spots.dropped})


def build(b: ArenaArea) -> None:
    rng = random.Random(1932)
    h = House(b)
    _ground(b)
    _shell(b, h)
    _partitions(b, h)
    _helix(b)
    _galleries(b)
    _cubbies(b, rng)
    _roof(b)
    _letter(b, h)
    _front(b)
    for part in (_hall, _telegraph, _canteen, _well, _press, _customs, _pen, _counter, _reading, _uniforms, _forms,
                 _office, _dorm, _museum, _clockroom, _roofs, _belts, _boiler, _bunker, _rail, _docks, _bakery):
        part(b, h)
    for part in (_attic, _sea, _streets):
        part(b, h, rng)
    _town(b, rng)
    _clutter(b)
    _rigs(b)
    _meta(b)
    cat.finish(b, "parcel")
