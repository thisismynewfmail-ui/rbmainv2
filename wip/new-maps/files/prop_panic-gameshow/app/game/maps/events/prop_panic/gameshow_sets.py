"""Prize Studio 5's scenery dock and prize warehouse: the moon, a castle and a
jungle side by side with their backs of plywood, the donkey that turns the
Wheel, and everything anybody could win, on shelves.
"""
from __future__ import annotations

import math
import random
from typing import List

from ..kit import ArenaArea, carve, flight, letters, plate, rect, sign_decal, slab
from . import furniture as fx
from .catalogue import B, C, K, M, R, S, Part, stamp
from .gameshow_plan import (
    AQUA, BLACK, BROWN, C0, C1, C2, CARD, CHOC, CHROME, CRATER, CREAM, D1, DARK, DOCK, EW, F, GOLD, GRASS, JUNGLE_POOL, LEAF, LIME, MAGENTA, MEZZ,
    MOAT, ORANGE, PINK, PLUM, PLY, PURPLE, RED, SAND, SE, SKY, STEEL, SUNSET, TANGERINE, TEAL, WALNUT, WAREHOUSE, WELLS, WHITE, XE, XW,
    YELLOW, ZD, ZN, bands, bullseye, coat, on_wall, stripes)
from .gameshow_rooms import (bulb_frame, bulbs, ceiling, chequers, desk, flat_brace, lamp_can, ledges, lightbar, put, screen, sign, stair_rail)
from .grounds import Layer, flat, rail, rig
from .rooms import PAINT, covering

BACK = -124.0                 # the painted cloths hang here; behind them, plywood
MOON = rect(XW, -47.0, BACK, -76.0)
CASTLE = rect(-40.0, 3.0, BACK, -76.0)
JUNGLE = rect(10.0, SE, BACK, -76.0)
GANTRY = rect(-13.2, -6.8, -106.0, -62.0)        # from the walkway to the battlements
WALKWAY = rect(XW, SE, -62.0, -56.0)


# ================================================================ the dock
def _cloth(b, x0: float, x1: float, colours, top: float = 30.0) -> None:
    """A painted cloth on its frame, in bands from the top; plywood behind."""
    n = len(colours)
    for k, c in enumerate(colours):
        y1, y0 = top - top * k / n, top - top * (k + 1) / n
        slab(b, rect(x0, x1, BACK - 0.3, BACK), y1, y1 - y0, c)
    slab(b, rect(x0, x1, BACK - 0.6, BACK - 0.3), top, top, PLY)
    n = max(2, int((x1 - x0) // 11.0))
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        on_wall(b, "x", BACK - 0.6, -1, x, 5.4, 9.0, 8.6, PLY, lift=0.0, decal="gs_ply")
        for y in (11.6, 20.0):
            b.box([x, y, BACK - 0.9], [(x1 - x0) / n - 0.2, 0.6, 0.6], "#b88a50")
        stamp(b, flat_brace(4.0, 16.0), x + 3.4, BACK - 0.6, F)
    b.box([(x0 + x1) / 2.0, (top + C2) / 2.0, BACK - 0.3], [0.3, C2 - top, 0.3], STEEL, collide=False)
    for s in (0.12, 0.88):
        b.box([x0 + (x1 - x0) * s, (top + C2) / 2.0, BACK - 0.3], [0.3, C2 - top, 0.3], STEEL, collide=False)


def _side_flat(b, x: float, z0: float, z1: float, h: float, colour: str, out: int, decal: str = "") -> None:
    """Scenery at the side of a set: painted toward it, plywood behind."""
    slab(b, rect(x - 0.3, x + 0.3, z0, z1), h, h, PLY)
    n = max(1, int(round((z1 - z0) / 9.0)))
    for i in range(n):
        z = z0 + (z1 - z0) * (i + 0.5) / n
        on_wall(b, "z", x + out * 0.3, out, z, h / 2.0, (z1 - z0) / n, h - 0.1, colour, lift=0.0, decal=decal)
        on_wall(b, "z", x - out * 0.3, -out, z, 5.0, 6.0, 6.0, PLY, lift=0.0, decal="gs_ply")


def dock_shell(b: ArenaArea) -> None:
    bands(b, DOCK, 0.0, C2, [(5.0, PLUM), (6.0, YELLOW), (24.0, "#e86a24"), (25.2, GOLD), (99.0, "#8a46c8")])
    ceiling(b, DOCK, C2, "#c06ae8", "#5a2a98", "z", 18.0, 0.8)
    ly = Layer(b, 0.0)
    for x0, x1 in ((XW, SE),):
        for z in (-64.6, -74.6):
            ly.lay(rect(x0, x1, z - 0.25, z + 0.25), F + 0.02, YELLOW, collide=False)
    for piece in carve(DOCK, [CRATER, MOAT, JUNGLE_POOL, WELLS[1], MOON, CASTLE, JUNGLE]):
        ly.lay(piece, F, "#a89cd0", studs=True)
    for x in (-80.0, -56.0, -32.0, 14.0, 38.0):
        for z in (-70.0, -84.0, -104.0):
            b.box([x, C2 - 1.0, z], [20.0, 0.5, 0.5], STEEL, collide=False, material="metal")
            for dx in (-7.0, 0.0, 7.0):
                lamp_can(b, x + dx, C2 - 1.2, z, ("#fff2c0", "#ffd0e8", "#d8f4ff")[int(abs(x + dx)) % 3])
    # the walkway, and its bridges to the stage's side doors and the costume store
    grate = "#7a6cb0"
    slab(b, WALKWAY, D1, 1.0, grate, studs=True)
    for x0, x1 in ((-54.6, -49.0), (49.0, 54.6), (-65.0, -57.0)):
        slab(b, rect(x0, x1, -56.0, ZD), D1, 1.0, grate, studs=True)
        for x, s in ((x0, 1), (x1, -1)):
            if x < 54.0:
                rail(b, "z", x + s * 0.2, -55.8, ZD, D1, ORANGE, h=3.0, t=0.4)
    for lo, hi in ((XW, -65.0), (-57.0, -54.6), (-49.0, 49.0)):
        rail(b, "x", -56.2, lo, hi, D1, ORANGE, h=3.0, t=0.4, posts=GOLD, every=12.0)
    for lo, hi in ((XW, GANTRY[0]), (GANTRY[1], SE)):
        rail(b, "x", -61.8, lo, hi, D1, ORANGE, h=3.0, t=0.4, posts=GOLD, every=12.0)
    for x in (-84.0, -66.0, -46.0, -27.0, 29.0, 47.0):
        for z in (-61.5, -56.5):
            slab(b, rect(x - 0.5, x + 0.5, z - 0.5, z + 0.5), D1 - 1.0, D1 - 1.0 - F, GOLD)
        b.box([x, D1 - 1.4, -59.0], [0.8, 0.8, 5.0], GOLD)
    # what stands about in the aisle
    put(b, [(-84.0, -67.0, "studio_camera", 2), (-60.0, -69.0, "studio_camera", 2), (-18.0, -70.0, "studio_camera", 2), (32.0, -69.0, "studio_camera", 2),
            (-76.0, -54.0, "box_pallet"), (-86.0, -53.6, "step_ladder"), (-44.0, -72.0, "directors_chair", 2), (6.4, -71.0, "directors_chair", 2),
            (18.0, -53.0, "ply_tree", 0), (40.0, -52.6, "ply_tree", 0), (28.6, -52.2, "card_rocket"), (-70.0, -52.4, "foam_rock"), (47.0, -72.0, "clapperboard", 2),
            (-36.0, -68.0, "megaphone", 2), (52.4, -74.6, "water_cooler", 3), (-52.0, -66.0, "film_cans"), (12.0, -66.0, "applause_sign", 2), (44.0, -66.0, "floor_spot", 2),
            (-28.4, -66.0, "floor_spot", 2), (-89.0, -72.0, "coiled_hose")], F)
    put(b, [(-80.0, -58.0, "toolbox"), (-20.0, -59.0, "film_cans"), (20.0, -58.0, "floor_spot", 2), (36.0, -59.4, "spare_tyre"), (52.6, -58.0, "bin")], D1)
    # behind the scenery: the corridor nobody films
    for x, t in ((-68.0, "MOON (BACK OF)"), (-18.0, "CASTLE. DO NOT LEAN"), (32.0, "JUNGLE. IS NOT REAL")):
        sign(b, x, 9.0, ZN + PAINT, 14.0, 1.8, t, "z+", TEAL, WHITE, depth=0.3)
    for x in (-80.0, -56.0, -30.0, -6.0, 20.0, 44.0):
        b.box([x, 14.6, ZN + 0.9], [1.2, 0.5, 1.8], STEEL)
        b.box([x, 14.1, ZN + 1.5], [1.0, 0.5, 0.8], "#ffe0a0", collide=False, material="neon")
    put(b, [(-87.0, -129.0, "paint_can"), (-84.4, -129.4, "paint_can"), (-62.0, -129.2, "ply_tree", 0), (-46.0, -129.0, "box_pallet"), (-34.0, -129.4, "step_ladder", 1),
            (-22.0, -129.4, "contestant_cutout", 0), (-10.0, -129.0, "hay_bale", 0), (8.0, -129.2, "foam_rock"), (22.0, -129.4, "tiki_idol"), (36.0, -129.4, "ply_tree", 0),
            (50.0, -128.6, "bin"), (15.0, -129.4, "toolbox")], F)


# ================================================================ the Works
def works(b: ArenaArea) -> None:
    """What is behind the Wheel: a donkey, walking.  The treadmill, its frame
    and a rail; the gears and the donkey itself are the rig's."""
    slab(b, rect(-13.0, 13.0, -57.0, ZD), F + 0.6, 0.6, "#5a4a7a", studs=True)
    y = F + 0.6
    stamp(b, [B(0.0, 0.0, 0.0, 11.0, 1.5, 4.4, BROWN), B(0.0, 1.5, 0.0, 9.4, 0.12, 3.4, BLACK), B(-4.9, 1.5, 0.0, 0.8, 0.5, 4.0, CHROME, m="metal"),
              B(4.9, 1.5, 0.0, 0.8, 0.5, 4.0, CHROME, m="metal"), B(-5.0, 1.5, -2.0, 0.4, 4.6, 0.4, ORANGE), B(5.0, 1.5, -2.0, 0.4, 4.6, 0.4, ORANGE),
              B(0.0, 5.4, -2.0, 10.4, 0.4, 0.4, ORANGE)], -6.4, -54.0, y)
    # the gear frame, from the treadmill up to the Wheel's axle
    for x in (2.4, 12.0):
        slab(b, rect(x - 0.4, x + 0.4, -51.2, ZD), 28.0, 28.0 - y, "#d8481c")
    for yy in (9.0, 18.0, 27.0):
        b.box([7.2, yy, -50.5], [9.0, 0.8, 0.8], "#d8481c")
    rig(b, "gs_works", 0.0, y, -51.4, hub_p=(0.0, 20.8, -50.9), donkey_p=(-6.4, y + 1.62, -54.0))
    rail(b, "x", -57.3, -13.0, 13.0, F, YELLOW, h=3.0, t=0.4, posts=RED, every=6.5)
    for x in (-13.2, 13.2):
        rail(b, "z", x, -57.5, ZD, F, YELLOW, h=3.0, t=0.4)
    sign(b, -8.0, 12.4, ZD - PAINT, 13.0, 2.0, "DO NOT FEED THE MOTOR", "z-", RED, WHITE, depth=0.3)
    sign(b, -8.0, 9.6, ZD - PAINT, 9.0, 1.5, "(IT HAS HAD ITS CARROT)", "z-", CREAM, BROWN, depth=0.3)
    put(b, [(10.6, -55.0, "hay_bale"), (10.8, -52.4, "apple_basket"), (3.4, -55.6, "milk_pail")], y)


# ================================================================ the moon
def moon(b: ArenaArea) -> None:
    """The moon, in dock two: grey polystyrene, a cardboard lander, a hole
    that goes a good deal further down than the set designer meant."""
    x0, x1, z0, z1 = MOON
    dust = ("#8e88a8", "#9c96b6", "#aaa4c4", "#b8b2d0", "#c6c0dc")
    ly = Layer(b, 0.0)
    ly.reserve(CRATER)
    way = rect(-73.5, -64.5, -98.0, -91.0)                      # the way in over the crater's rim
    ly.lay(way, F + 0.3, dust[1], studs=True)
    ring = CRATER
    ly.lay(rect(max(x0, ring[0] - 2.4), ring[1] + 2.4, ring[2] - 2.4, ring[3] + 2.4), 2.6, dust[3], studs=True)
    ly.lay(rect(x0, ring[1] + 5.0, max(z0, ring[2] - 5.0), ring[3] + 5.0), 1.5, dust[2], studs=True)
    for k, (area, top) in enumerate(((rect(-58.0, x1, z0, -117.0), 5.4), (rect(-61.0, x1, z0, -113.0), 3.8), (rect(-60.0, x1, z0, -109.0), 2.2),
                                     (rect(-54.0, x1, -87.0, -82.0), 1.4))):
        ly.lay(area, top, dust[4 - min(k, 3)], studs=True)
    ly.lay(MOON, F + 0.3, dust[1], studs=True)
    for x, z, d in ((-84.0, -86.0, 8.0), (-74.0, -82.0, 5.4), (-52.0, -102.0, 7.0), (-64.0, -80.6, 5.0)):
        b.cyl([x, F + 0.75, z], [d, 0.9, d], dust[3])
        b.cyl([x, F + 1.22, z], [d * 0.66, 0.06, d * 0.66], "#6e688a", collide=False)
    # the night: black cloth, stars on it, the Earth on a string (a rig)
    _cloth(b, x0, x1, ("#0c0a24", "#120e30", "#18123c"))
    rng = random.Random(2)
    for _ in range(64):
        s = rng.choice((0.3, 0.4, 0.6))
        on_wall(b, "x", BACK, 1, rng.uniform(x0 + 1.0, x1 - 1.0), rng.uniform(6.0, 29.0), s, s, rng.choice(("#ffffff", "#cfe0ff", "#fff0b0")), lift=0.0,
                material="neon")
    rig(b, "gs_earth", -58.0, 24.0, BACK + 4.0, top=C2)
    _side_flat(b, x1, BACK, -86.0, 18.0, "#1a1440", -1, "starfield")
    # the lander, all of it cardboard and kitchen foil
    lx, lz, y = -55.4, -94.0, F + 0.3
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.box([lx + sx * 4.2, y + 1.6, lz + sz * 4.2], [0.6, 3.2, 0.6], GOLD, material="metal")
            b.cyl([lx + sx * 4.2, y + 0.15, lz + sz * 4.2], [2.0, 0.3, 2.0], GOLD, material="metal")
            b.box([lx + sx * 3.4, y + 3.2, lz + sz * 3.4], [2.0, 0.6, 2.0], GOLD, material="metal")
    b.box([lx, y + 4.6, lz], [7.6, 3.0, 7.6], GOLD, material="metal")
    b.box([lx, y + 8.6, lz], [6.0, 5.0, 6.0], CARD, decal="gs_card").update({"dw": 1})
    b.box([lx, y + 11.7, lz], [4.2, 1.2, 4.2], CARD, decal="gs_card").update({"dw": 1})
    b.box([lx - 1.6, y + 9.4, lz + 3.05], [1.6, 1.6, 0.12], BLACK, collide=False)
    b.box([lx + 1.6, y + 9.4, lz + 3.05], [1.6, 1.6, 0.12], BLACK, collide=False)
    b.cyl([lx, y + 13.4, lz], [0.3, 2.4, 0.3], CHROME, material="metal")
    b.add("bowl", [lx, y + 14.8, lz], [2.8, 1.0, 2.8], WHITE, collide=False)
    for k in range(4):
        b.box([lx, y + 0.8 + k * 1.0, lz + 4.4], [1.8, 0.2, 0.3], CARD, collide=False)
    for s in (-1, 1):
        b.box([lx + s * 0.9, y + 2.2, lz + 4.4], [0.2, 4.2, 0.3], CARD, collide=False)
    # one small flag, held out with a coat hanger
    b.cyl([-66.0, y + 3.6, -84.0], [0.3, 7.2, 0.3], CHROME, material="metal")
    b.box([-64.0, y + 6.2, -84.0], [3.8, 2.2, 0.16], ORANGE, collide=False, decal="gs_five")
    rig(b, "gs_moonmen", -66.0, y, -86.0, hop_xz=[[-80.0, -91.0], [-60.0, -88.0]], sweeper_p=(-50.0, y, -79.0))
    put(b, [(-88.4, -80.0, "foam_rock"), (-78.0, -79.6, "foam_rock", 1), (-49.4, -90.4, "foam_rock", 1), (-62.4, -100.4, "foam_rock"), (-70.0, -88.4, "satellite_model", 1),
            (-86.0, -91.4, "card_rocket"), (-49.6, -97.6, "oxygen_tank"), (-60.4, -81.0, "moon_boots"), (-82.4, -81.0, "space_helmet"), (-51.0, -106.0, "meteorite"),
            (-61.6, -93.0, "jetpack", 1)], y)
    put(b, [(-48.6, -111.4, "chrome_toaster", 3)], 3.8)     # (the fortieth toaster got further than anybody thought)
    put(b, [(-50.0, -120.6, "card_rocket"), (-55.6, -119.4, "telescope", 2), (-50.4, -115.0, "foam_rock")], 5.4)
    b.box([-69.0, C2 - 4.6, -77.0], [0.3, 9.0, 0.3], STEEL, collide=False)
    flat(b, -69.0, 27.0, -77.0, 15.0, 4.0, PLUM, sign_decal("MOONSHOT  DOCK 2", PLUM, YELLOW, 3.75), "z+", depth=0.6)


# ================================================================ Castle Badset
def castle(b: ArenaArea) -> None:
    """A castle: a front of canvas stone with a gate in it, two towers with
    nothing in them, a moat, and behind it all the plywood holding it up."""
    x0, x1, z0, z1 = CASTLE
    # the moat: a ledge along each side to climb out by, blue cloth on top
    mx0, mx1, mz0, mz1 = MOAT
    slab(b, rect(mx0, mx1, mz0 + 1.6, mz1 - 1.6), -2.4, 3.6, "#2a4a9a")
    slab(b, rect(mx0, mx1, mz0, mz0 + 1.6), -1.0, 5.0, "#6a5aa0")
    slab(b, rect(mx0, mx1, mz1 - 1.6, mz1), -1.0, 5.0, "#6a5aa0")
    rig(b, "gs_ripples", (mx0 + mx1) / 2.0, -0.5, (mz0 + mz1) / 2.0, area_rect=[mx0, mx1, mz0, mz1], colour="#3a9ae8")
    ly = Layer(b, 0.0)
    ly.reserve(MOAT)
    for x in (x0, mx1):
        ly.lay(rect(x, x + 1.0, mz0, mz1), F, "#8a7ab8")
    ly.lay(rect(x0, x1, mz1, z1), F, "#8a7ab8", studs=True)
    # the hill in steps, the road up it
    road = (-22.0, -14.0)
    levels = [(mz0, F + 0.4), (-89.0, 1.7), (-93.0, 3.0)]
    ly.lay(rect(road[0], road[1], -87.0, mz0), F + 0.4, SAND, studs=True)
    ly.lay(rect(road[0], road[1], -91.0, -87.0), 1.7, SAND, studs=True)
    ly.lay(rect(road[0], road[1], BACK, -91.0), 3.0, SAND, studs=True)
    ly.lay(rect(x0, x1, BACK, -96.0), 3.0, "#4eb03c", studs=True)
    ly.lay(rect(x0, x1, -96.0, -90.0), 1.7, "#5cc046", studs=True)
    ly.lay(rect(x0, x1, -90.0, mz0), F + 0.4, "#6acc50", studs=True)
    slab(b, rect(road[0], road[1], mz0, mz1), F, 0.5, WALNUT)             # the drawbridge
    for k in range(8):
        b.box([(road[0] + road[1]) / 2.0, F + 0.03, mz0 + 0.45 + k * 0.87], [7.8, 0.05, 0.7], ("#9a6234", "#8a5228")[k % 2], collide=False)
    # the front
    y, wt = 3.0, 19.0
    stone = "#9a92c0"
    gx0, gx1 = GANTRY[0], GANTRY[1]
    for a, c, bot, top in ((-31.0, road[0], y, wt), (road[1], gx0, y, wt), (gx0, gx1, y, D1 - 1.0), (gx1, -6.0, y, wt), (road[0], road[1], 13.0, wt)):
        slab(b, rect(a, c, -106.0, -104.0), top, top - bot, stone)
    for a, c, bot, top in ((-31.0, road[0], y, wt), (road[1], -6.0, y, D1 - 1.0), (road[0], road[1], 13.0, wt)):
        on_wall(b, "x", -104.0, 1, (a + c) / 2.0, (bot + top) / 2.0, c - a - 0.1, top - bot - 0.1, stone, lift=0.0, decal="gs_stone")
    for x in (-29.0, -25.0):
        slab(b, rect(x - 1.0, x + 1.0, -106.0, -104.0), wt + 1.8, 1.8, stone)
    # its two towers, solid: a door painted on each, a hat on top
    for cx in (-35.5, -1.5):
        slab(b, rect(cx - 4.5, cx + 4.5, -110.0, -101.0), 23.0, 20.0, stone)
        for face, sgn in ((-101.0, 1),):
            on_wall(b, "x", face, sgn, cx, 13.0, 8.9, 19.9, stone, lift=0.0, decal="gs_stone")
            on_wall(b, "x", face, sgn, cx, 6.0, 3.2, 6.0, WALNUT, lift=0.08)
            on_wall(b, "x", face, sgn, cx, 17.4, 1.6, 3.2, "#ffd27a", lift=0.08, material="neon")
        slab(b, rect(cx - 5.2, cx + 5.2, -110.7, -100.3), 24.4, 1.4, "#b8b0d8")
        for dx in (-3.8, 0.0, 3.8):
            for z in (-101.0, -110.0):
                b.box([cx + dx, 25.3, z], [1.8, 1.8, 1.4], stone)
        b.cone([cx, 29.4, -105.5], [8.6, 10.0, 8.6], RED, collide=False)
        rig(b, "pp_flag", cx, 36.6, -105.5, w=4.0, h=2.2, colours=[ORANGE, GOLD])
        b.cyl([cx, 35.6, -105.5], [0.3, 3.2, 0.3], GOLD, collide=False)
    rig(b, "gs_portcullis", -18.0, y, -104.6, w=8.0, h=9.8)
    letters(b, -18.0, 17.0, -103.9, "BADSET", 2.4, stone, "#4a2078", facing="z+", depth=0.2)
    # the walk along the top, and the stairs up to it: all plywood back here
    slab(b, rect(-31.0, -6.0, -112.0, -106.0), D1, 0.9, PLY, studs=True)
    rail(b, "x", -111.8, -25.0, -6.0, D1, "#b88a50", h=3.0, t=0.4)
    rail(b, "z", -6.2, -111.6, -110.1, D1, "#b88a50", h=3.0, t=0.4)
    for x in (-30.0, -23.0, -13.0, -7.0):
        slab(b, rect(x - 0.4, x + 0.4, -112.0, -111.2), D1 - 0.9, D1 - 0.9 - y, "#b88a50")
    slab(b, rect(-31.0, -25.0, -118.6, -112.0), D1, 0.9, PLY, studs=True)
    flight(b, "x", -7.0, -25.0, -118.6, -112.6, y, D1, PLY, fill=y, rise=1.5)
    stair_rail(b, "x", -7.0, -25.0, -118.8, y, D1, "#b88a50", rise=1.5)
    rail(b, "x", -118.8, -31.0, -25.0, D1, "#b88a50", h=3.0, t=0.4)
    rail(b, "z", -30.8, -118.6, -110.1, D1, "#b88a50", h=3.0, t=0.4)
    for z in (-118.2, -113.0):
        slab(b, rect(-30.8, -30.0, z - 0.4, z + 0.4), D1 - 0.9, D1 - 0.9 - y, "#b88a50")
    # the gantry from the walkway, for cameras and anybody else
    slab(b, rect(GANTRY[0], GANTRY[1], -106.0, -62.0), D1, 1.0, "#7a6cb0", studs=True)
    for x in (GANTRY[0] + 0.2, GANTRY[1] - 0.2):
        rail(b, "z", x, -103.9, -62.0, D1, ORANGE, h=3.0, t=0.4, posts=GOLD, every=9.0)
    for z in (-94.0, -80.0, -68.0):
        for x in (GANTRY[0] + 0.2, GANTRY[1] - 0.2):
            b.box([x, (D1 + 3.0 + C2) / 2.0, z], [0.3, C2 - D1 - 3.0, 0.3], STEEL, collide=False)
    # the sky they painted for it
    _cloth(b, x0, x1, ("#3a9ae0", "#5ab4ee", "#7accf6", "#a4e0fa", "#4aa83c", "#3a9432"))
    for x, yy, d in ((-30.0, 25.0, 9.0), (-12.0, 21.0, 7.0), (-1.0, 26.4, 6.0)):
        b.add("skycloud", [x, yy, BACK + 0.4], [d, d * 0.6, 0.6], WHITE, collide=False)
    _side_flat(b, x0, BACK, -86.0, 15.0, "#7accf6", 1)
    _side_flat(b, x1, BACK, -86.0, 15.0, "#7accf6", -1)
    rig(b, "gs_dragon", -31.0, 1.7, -92.6, yaw=0.5)
    # what a castle needs
    for x in (-24.0, -12.0):
        b.box([x, 3.0 + 3.2, -103.4], [0.4, 1.6, 0.4], BLACK, collide=False)
        rig(b, "gs_torch", x, 7.2, -103.2)
    b.box([-10.4, 1.7 + 1.0, -93.0], [5.4, 2.0, 3.0], WALNUT)
    put(b, [(-24.4, -100.6, "armour"), (-11.6, -100.6, "armour"), (-28.6, -99.0, "ply_tree"), (-4.0, -98.4, "ply_tree"), (-36.0, -98.8, "treasure_chest"), (-1.0, -98.8, "cauldron"),
            (-20.0, -121.4, "contestant_cutout", 2), (-34.0, -121.6, "box_pallet"), (-2.6, -120.8, "hay_bale", 1), (-26.4, -108.6, "wine_barrel"), (-9.6, -109.0, "wine_barrel"),
            (-12.6, -108.6, "log_basket")], y)
    put(b, [(-10.4, -93.0, "roast", 0, 2.0), (-12.2, -93.0, "goblet", 0, 2.0), (-8.6, -93.2, "candelabra", 0, 2.0), (-3.0, -92.6, "monster_head", 0), (-38.0, -92.6, "stage_lantern")], 1.7)
    put(b, [(-37.6, -86.6, "yorick_skull"), (-30.0, -86.0, "pumpkin"), (-10.0, -86.4, "ply_tree"), (0.4, -86.8, "scarecrow")], F + 0.4)
    put(b, [(-27.6, -108.0, "stage_lantern"), (-20.0, -109.6, "dress_form"), (-14.6, -108.0, "wine_crate"), (-28.8, -117.2, "treasure_chest"), (-25.9, -117.4, "top_hat")], D1)


# ================================================================ the jungle
def jungle(b: ArenaArea) -> None:
    """The jungle: plastic leaves, a real waterfall (from a hose), a cave
    behind it with an idol, a tree house, a volcano that is due a service."""
    x0, x1, z0, z1 = JUNGLE
    px0, px1, pz0, pz1 = JUNGLE_POOL
    slab(b, rect(px0, px1, pz0, pz1 - 2.4), -2.6, 3.4, "#1a7a8a")
    slab(b, rect(px0, px1, pz1 - 2.4, pz1), -1.0, 5.0, "#c8a060")
    rig(b, "gs_ripples", (px0 + px1) / 2.0, -0.5, (pz0 + pz1) / 2.0, area_rect=[px0, px1, pz0, pz1], colour="#2ac8c0")
    g = ("#3a9a36", "#48ac3c", "#58be44", "#6acc50", "#80d85c")
    ly = Layer(b, 0.0)
    ly.reserve(JUNGLE_POOL)
    cave = rect(28.0, 40.0, -118.0, -100.0)
    ly.lay(rect(30.0, 38.0, -100.0, pz0), F, SAND, studs=True)                      # the way in, through the water
    ly.lay(rect(29.0, 39.0, -117.0, -100.0), F, "#7a5a3a", studs=True)
    ly.reserve(cave)
    west = rect(20.0, 28.0, -113.0, -100.0)
    ly.lay(west, F, SAND, studs=True)                                               # ... and out at the side
    ly.lay(rect(20.0, 24.0, -100.0, pz1), F, SAND, studs=True)
    ly.lay(rect(x0, 24.0, -87.0, z1), F, SAND, studs=True)
    # the steps up to the top of the cave, round the east side of it
    ly.lay(rect(40.0, 47.0, -118.0, -112.0), 11.6, g[4], studs=True)
    for k in range(6):
        ly.lay(rect(47.0, x1, -118.0 + 4.6 * k, -113.4 + 4.6 * k), 10.0 - 1.6 * k, g[(4 - k) % 5], studs=True)
    ly.lay(rect(44.0, x1, -90.4, -86.4), 1.4, g[0], studs=True)
    ly.lay(rect(40.0, 47.0, -112.0, -104.0), 8.4, g[2], studs=True)
    ly.lay(rect(40.0, 47.0, -104.0, -96.0), 4.8, g[1], studs=True)
    ly.lay(rect(x0, x1, z0, -118.0), 11.6, g[3], studs=True)
    ly.lay(rect(x0, 18.0, -118.0, -106.0), F, g[0], studs=True)
    ly.lay(rect(18.0, 28.0, -118.0, -113.0), 6.8, g[1], studs=True)
    ly.lay(rect(px0, 30.0, -100.0, pz0), 2.4, g[2], studs=True)
    ly.lay(rect(38.0, px1, -100.0, pz0), 2.4, g[2], studs=True)
    ly.lay(JUNGLE, F, g[1], studs=True)
    # the rock the cave is in
    rock = "#8a6a4a"
    for area, top, c in ((rect(28.0, 29.0, -118.0, -112.6), 10.4, rock), (rect(28.0, 29.0, -106.4, -100.0), 10.4, rock), (rect(39.0, 40.0, -118.0, -100.0), 10.4, rock),
                         (rect(29.0, 39.0, -118.0, -117.0), 10.4, rock), (rect(29.0, 31.0, -101.0, -100.0), 10.4, rock), (rect(37.0, 39.0, -101.0, -100.0), 10.4, rock)):
        slab(b, area, top, top - (0.0 if top == 10.4 else 9.0), c)
    slab(b, rect(28.0, 29.0, -112.6, -106.4), 10.4, 1.2, rock)
    slab(b, rect(28.0, 40.0, -118.0, -100.0), 11.6, 1.2, g[4], studs=True)
    slab(b, rect(31.0, 37.0, -103.0, -100.0), 13.6, 2.0, rock)
    rig(b, "gs_falls", 34.0, 13.7, -99.8, w=5.4, drop=14.2)
    b.box([34.0, F + 0.8, -114.6], [5.0, 1.6, 3.6], "#c8a060")
    b.box([34.0, F + 2.0, -114.8], [2.8, 0.8, 2.2], GOLD, material="metal")
    for x in (30.0, 38.0):
        rig(b, "gs_torch", x, F + 5.6, -109.0)
        b.box([x, F + 4.4, -109.0], [0.4, 2.4, 0.4], WALNUT, collide=False)
        b.box([x + (0.5 if x > 34.0 else -0.5), F + 4.4, -109.0], [0.8, 0.3, 0.3], WALNUT, collide=False)
    lightbar(b, 34.0, 10.4, -106.0, 3.0, 1.2, "#ffd890")
    # the tree house and its bridge of planks
    for x, z in ((11.4, -116.6), (18.6, -116.6), (11.4, -107.6), (18.6, -107.6)):
        slab(b, rect(x - 0.7, x + 0.7, z - 0.7, z + 0.7), 10.8, 10.8 - F, WALNUT)
    slab(b, rect(x0, 20.0, -118.0, -106.0), 11.6, 0.8, "#b07a40", studs=True)
    slab(b, rect(20.0, 28.0, -112.0, -106.0), 11.6, 0.6, "#9a6a34")
    for k in range(8):
        b.box([20.5 + k, 11.63, -109.0], [0.8, 0.06, 5.9], ("#c89454", "#b07a40")[k % 2], collide=False)
    for z in (-111.9, -106.1):
        rail(b, "x", z, 20.0, 28.0, 11.6, SAND, h=2.8, t=0.3)
    rail(b, "x", -117.8, x0, 20.0, 11.6, WALNUT, h=2.8, t=0.4)
    rail(b, "x", -106.2, 16.6, 20.0, 11.6, WALNUT, h=2.8, t=0.4)
    rail(b, "z", 19.8, -117.6, -112.0, 11.6, WALNUT, h=2.8, t=0.4)
    ledges(b, "z", -106.0, -88.0, x0 + 0.3, 16.4, 11.6, F, "#b07a40", thick=1.2, rise=1.5)
    for x in (x0 + 1.0, 19.0):
        for z in (-117.0, -112.4):
            slab(b, rect(x - 0.4, x + 0.4, z - 0.4, z + 0.4), 20.0, 8.4, WALNUT)
    b.box([14.6, 20.4, -114.6], [11.0, 0.9, 7.6], "#3f9a3c")
    b.box([14.6, 21.2, -114.6], [8.0, 0.8, 5.0], "#58be44")
    # the volcano in the corner
    vy = 11.6
    for k, (r, top) in enumerate(((5.6, vy + 3.0), (4.4, vy + 6.0), (3.2, vy + 9.0), (2.2, vy + 11.4))):
        b.cyl([48.6, top - 1.5, -121.0], [min(2.0 * r, 5.9), 3.0, min(2.0 * r, 5.9)], ("#8a4a34", "#7a3e2c", "#6a3426", "#5a2a20")[k])
    rig(b, "gs_volcano", 48.6, vy + 11.5, -121.0)
    # palms and plastic
    rng = random.Random(7)
    for x, z, y, h in ((22.0, -80.0, F, 13.0), (47.6, -80.6, F, 15.0), (53.0, -101.0, 5.2, 12.0), (24.6, -116.0, 6.8, 11.0), (42.0, -121.4, 11.6, 12.0), (30.0, -121.2, 11.6, 10.0),
                       (16.0, -80.6, F, 11.0), (18.6, -121.6, 11.6, 11.0)):
        b.box([x, y + h / 2.0, z], [1.2, h, 1.2], "#9a7040")
        for k in range(int(h // 3)):
            b.box([x, y + 1.6 + k * 3.0, z], [1.5, 0.3, 1.5], "#7a5430")
        for k in range(8):
            a = k * math.tau / 8.0 + x
            r = 3.4
            b.box([x + math.cos(a) * r, y + h + 0.5 - (k % 2) * 0.5, z + math.sin(a) * r], [6.4, 0.24, 1.5], (LEAF, "#6ad25a")[k % 2], r=[0.0, -a, -0.32 - 0.12 * (k % 2)],
                  collide=False)
        for k in range(3):
            b.sphere([x + math.cos(k * 2.1) * 0.9, y + h - 0.3, z + math.sin(k * 2.1) * 0.9], [0.9, 0.9, 0.9], WALNUT, collide=False)
    # the forest behind, painted; leaves nailed along the sides
    _cloth(b, x0, x1, ("#ffb45a", "#ff8a5a", "#4aa860", "#2e8a48", "#1f7038"))
    for i in range(5):
        on_wall(b, "x", BACK, 1, x0 + 4.5 + i * 9.0, 15.4, 8.9, 8.0, "#2e8a48", lift=0.05, thick=0.3, decal="gs_leaves")
    _side_flat(b, x0, -105.0, -86.0, 16.0, "#2e8a48", 1, "gs_leaves")
    rig(b, "gs_gorilla", 50.6, F, -80.4, yaw=2.8)
    stamp(b, fx.table(3.6, 2.6, PLY, "#b88a50", h=2.4), 47.4, -83.6, F)
    rig(b, "gs_parrots", 34.0, 16.0, -96.0, r=12.0)
    rig(b, "gs_croc", 32.0, -0.55, -89.0, area_rect=[px0, px1, pz0, pz1])
    put(b, [(14.0, -84.0, "tiki_idol"), (26.0, -79.0, "tiki_idol", 0), (12.0, -92.4, "fern"), (21.6, -98.4, "fern"), (19.4, -91.0, "venus_trap", 1), (36.0, -79.4, "ply_tree"),
            (41.4, -79.2, "watering_can"), (47.4, -83.6, "teapot", 0, 2.4), (53.0, -84.6, "directors_chair", 3), (30.6, -113.0, "treasure_chest", 1), (37.4, -104.6, "urn"), (30.4, -104.4, "amphora"),
            (24.0, -109.4, "log_basket"), (14.6, -112.0, "wine_crate"), (12.0, -109.0, "rope_coil")], F)
    put(b, [(34.0, -114.8, "golden_goose", 0, 2.4)], F)
    put(b, [(12.4, -110.0, "telescope", 0), (17.6, -115.6, "treasure_chest"), (12.6, -115.6, "lantern"), (34.0, -115.0, "totem"), (30.4, -108.0, "ply_tree"), (43.4, -115.0, "tiki_idol"),
            (24.0, -121.0, "fern"), (36.6, -121.0, "ply_tree")], 11.6)
    put(b, [(43.6, -108.0, "fern")], 8.4)
    put(b, [(43.6, -100.6, "venus_trap")], 4.8)
    sign(b, 32.0, 27.0, -77.0, 14.0, 3.4, "JUNGLE (INDOOR)", "z+", "#1f7038", YELLOW, depth=0.6)
    b.box([32.0, C2 - 5.4, -76.8], [0.3, 10.4, 0.3], STEEL, collide=False)
    sign(b, -18.0, 27.0, -77.0, 14.0, 3.4, "CASTLE BADSET", "z+", PURPLE, YELLOW, depth=0.6)
    b.box([-18.0, C2 - 5.4, -76.8], [0.3, 10.4, 0.3], STEEL, collide=False)


# ================================================================ the warehouse
def _rack(b, x: float, z0: float, z1: float, rng: random.Random, goods: List[str], front: int) -> None:
    """A pallet rack four deep: decks at 0.3, 5.5 and 10.7, boxes on the top
    two; the bottom deck is for the things to be."""
    n = max(1, int(round((z1 - z0) / 11.0)))
    for i in range(n + 1):
        z = z0 + (z1 - z0) * i / n
        z = min(z1 - 0.3, max(z0 + 0.3, z))
        for s in (-1, 1):
            slab(b, rect(x + s * 1.75 - 0.25, x + s * 1.75 + 0.25, z - 0.25, z + 0.25), 16.4, 16.4 - F, "#2f6ad8")
    for k, y in enumerate((F + 0.3, 5.6, 10.8)):
        slab(b, rect(x - 2.0, x + 2.0, z0, z1), y, 0.3, YELLOW)
        if k == 0:
            continue
        for s in (-1, 1):
            b.box([x + s * 2.03, y - 0.35, (z0 + z1) / 2.0], [0.12, 0.7, z1 - z0], ORANGE, collide=False)
        z = z0 + 1.2
        while z < z1 - 2.0:
            d, h = rng.uniform(2.2, 4.2), rng.uniform(2.2, 4.0)
            if z + d > z1 - 0.6:
                break
            c = rng.choice((ORANGE, TEAL, MAGENTA, PURPLE, CARD, CARD, LIME, PINK, "#5ab4f0"))
            w = rng.uniform(2.6, 3.6)
            if c == CARD:
                t = rng.choice(goods)
                b.box([x, y + h / 2.0, z + d / 2.0], [d, h, w], c, r=[0.0, front * math.pi / 2.0, 0.0], decal=sign_decal(t, CARD, "#4a2612", d / h))
            else:
                b.box([x, y + h / 2.0, z + d / 2.0], [w, h, d], c)
                b.box([x, y + h / 2.0, z + d / 2.0], [w + 0.06, h + 0.06, 0.5], YELLOW, collide=False)
                b.box([x, y + h + 0.3, z + d / 2.0], [0.9, 0.6, 1.2], YELLOW, collide=False)
            z += d + rng.uniform(0.3, 1.0)


def _caravan(b, x: float, z: float, colour: str, trim: str, open_side: bool) -> None:
    """A caravan sixteen long: with ``open_side`` its side is up like a
    shop's and there is a home inside it."""
    w, d, y0, y1 = 16.0, 7.4, F + 1.1, 9.8
    slab(b, rect(x - w / 2.0, x + w / 2.0, z - d / 2.0, z + d / 2.0), y0, 0.5, DARK)
    slab(b, rect(x - w / 2.0, x + w / 2.0, z - d / 2.0, z + d / 2.0), y1 + 0.6, 0.6, colour)
    for sx in (-1, 1):
        slab(b, rect(min(sx * w / 2.0, sx * (w / 2.0 - 0.4)) + x, max(sx * w / 2.0, sx * (w / 2.0 - 0.4)) + x, z - d / 2.0, z + d / 2.0), y1, y1 - y0, colour)
        b.box([x + sx * (w / 2.0 + 0.04), 6.6, z], [0.08, 2.6, 4.4], "#bfe8ff", collide=False, material="glass")
    slab(b, rect(x - w / 2.0 + 0.4, x + w / 2.0 - 0.4, z - d / 2.0, z - d / 2.0 + 0.4), y1, y1 - y0, colour)
    if open_side:
        slab(b, rect(x - w / 2.0 + 0.4, x - 3.0, z + d / 2.0 - 0.4, z + d / 2.0), y1, y1 - y0, colour)
        slab(b, rect(x + 3.0, x + w / 2.0 - 0.4, z + d / 2.0 - 0.4, z + d / 2.0), y1, y1 - y0, colour)
        slab(b, rect(x - 2.6, x + 2.6, z + d / 2.0, z + d / 2.0 + 1.6), F + 0.6, 0.6, STEEL)
        covering(b, rect(x - w / 2.0 + 0.5, x + w / 2.0 - 0.5, z - d / 2.0 + 0.5, z + d / 2.0 - 0.5), y0, ORANGE, "gs_shag")
    else:
        slab(b, rect(x - w / 2.0 + 0.4, x + w / 2.0 - 0.4, z + d / 2.0 - 0.4, z + d / 2.0), y1, y1 - y0, colour)
        b.box([x + 3.0, 5.6, z + d / 2.0 + 0.05], [2.6, 7.0, 0.1], trim, collide=False)
        b.box([x - 3.4, 6.6, z + d / 2.0 + 0.05], [5.0, 2.6, 0.1], "#bfe8ff", collide=False, material="glass")
    for dz in (-d / 2.0 - 0.03, d / 2.0 + 0.03):
        for k, c in enumerate((trim, GOLD)):
            for a, e in (((-w / 2.0, -3.0), (3.0, w / 2.0)) if (open_side and dz > 0) else ((-w / 2.0, w / 2.0),)):
                b.box([x + (a + e) / 2.0, 3.0 + k * 0.8, z + dz], [e - a, 0.7, 0.08], c, collide=False)
    for dx in (-3.6, 3.6):
        for dz in (-d / 2.0 + 0.9, d / 2.0 - 0.9):
            b.cyl([x + dx, F + 0.9 - 0.3, z + dz], [1.2, 1.2, 1.2], BLACK, r=[math.pi / 2.0, 0.0, 0.0], collide=False)


def warehouse(b: ArenaArea, rng: random.Random) -> None:
    """Everything anybody could win, on racks: forty toasters, two caravans, a
    speedboat, a piano on a crane, and a mountain of gifts up to the gallery."""
    bands(b, WAREHOUSE, 0.0, C1, [(5.0, "#2f6ad8"), (6.0, YELLOW), (18.0, "#ff8a3a"), (19.0, WHITE), (99.0, "#ffb85a")])
    ceiling(b, rect(EW, XE, ZN, -50.0), C1, "#ffd07a", RED, "z", 13.5, 1.2)
    ceiling(b, rect(EW, XE, -50.0, -37.0), C1, "#ffd07a")
    ly = Layer(b, 0.0)
    ly.reserve(WELLS[2])
    for x in (73.0, 117.0, 131.0, 145.4):
        ly.lay(rect(x - 0.3, x + 0.3, -128.0, -80.0), F + 0.02, YELLOW, collide=False)
    ly.lay(rect(58.0, 149.0, -79.4, -78.8), F + 0.02, YELLOW, collide=False)
    ly.lay(WAREHOUSE, F, "#5a9ae0", studs=True)
    goods = ["TOASTERS", "MORE TOASTERS", "TELLIES", "MYSTERY", "FONDUE x12", "THIS WAY UP", "A CAR (FLAT)", "GOATS NO", "LUXURY", "BEANBAGS", "FRAGILE-ISH", "CUDDLY"]
    kinds = [["colour_tv", "stereogram", "space_tv", "chrome_toaster", "hostess_trolley", "lava_lamp", "fibre_lamp"],
             ["luggage_set", "suitcase", "encyclopaedias", "typewriter", "globe", "star_globe", "radio"],
             ["exercise_bike", "bouncy_hopper", "dumbbells", "basketball", "beach_ball", "bowling_ball"],
             ["cuddly_donkey", "teddy_bear", "plush_dino", "toy_robot", "toy_car", "rocking_horse"],
             ["fondue_set", "pineapple_bucket", "champagne_bucket", "teacups", "copper_pan", "stock_pot", "gift_box"]]
    for n, x in enumerate((66.0, 80.0, 110.0, 124.0, 138.0)):
        _rack(b, x, -126.0, -82.0, rng, goods, 1 if n % 2 else -1)
        for i in range(8):
            z = -123.4 + i * 5.5
            if rng.random() < 0.78:
                k = kinds[n][(i * 3 + n) % len(kinds[n])]
                put(b, [(x + rng.uniform(-0.4, 0.4), z, k, 1 if n % 2 else 3)], F + 0.3)
    sign(b, 66.0, 17.6, -81.9, 7.0, 1.8, "ELECTRICAL", "z+", RED, WHITE, depth=0.3)
    for x, t in ((80.0, "TRAVEL"), (110.0, "KEEP FIT"), (124.0, "SOFT"), (138.0, "TABLE")):
        sign(b, x, 17.6, -81.9, 7.0, 1.8, t, "z+", RED, WHITE, depth=0.3)
    for x in (66.0, 80.0, 110.0, 124.0, 138.0):
        b.box([x, 16.7, -82.3], [3.4, 0.6, 0.6], "#2f6ad8")
    # the gallery, its rails, the steel stair by the loading door
    slab(b, rect(EW, 63.0, -62.6, -50.0), D1, 0.8, STEEL, studs=True)
    rail(b, "x", -62.4, EW, 62.8, D1, ORANGE, h=3.0, t=0.4)
    rail(b, "z", 62.8, -62.2, -50.0, D1, ORANGE, h=3.0, t=0.4, posts=GOLD, every=6.0)
    slab(b, rect(62.0, 62.8, -62.4, -61.6), D1 - 0.8, D1 - 0.8 - F, GOLD)
    rail(b, "x", -49.8, 63.0, 100.0, D1, ORANGE, h=3.0, t=0.4, posts=GOLD, every=11.0)
    rail(b, "x", -49.8, 124.0, 144.4, D1, ORANGE, h=3.0, t=0.4, posts=GOLD, every=10.0)
    flight(b, "z", -78.0, -50.0, 144.6, XE - PAINT, F, D1, STEEL, fill=F, rise=1.5, lights=YELLOW)
    stair_rail(b, "z", -78.0, -50.0, 144.4, F, D1, ORANGE, rise=1.5)
    # the mountain of gifts: ten steps, every one of them somebody's present
    for k in range(10):
        z0 = -74.0 + 2.4 * k
        y = F + 1.57 * (k + 1)
        x = 100.0
        i = 0
        while x < 123.99:
            w = min(124.0 - x, (4.4, 3.2, 5.0, 3.8)[(k * 3 + i) % 4])
            if 124.0 - x - w < 2.0:
                w = 124.0 - x
            c = (RED, TEAL, GOLD, PURPLE, PINK, LIME, "#5ab4f0", ORANGE, MAGENTA)[(k * 4 + i * 5) % 9]
            rib = (WHITE, YELLOW, WHITE)[(i + k) % 3]
            slab(b, rect(x, x + w, z0, z0 + 2.4), y, y, c, studs=False)
            b.box([x + w / 2.0, y - 0.79, z0 - 0.03], [0.6, 1.56, 0.06], rib, collide=False)
            b.box([x + w / 2.0, y + 0.02, z0 + 1.2], [0.6, 0.04, 2.36], rib, collide=False)
            x += w
            i += 1
    # under the gallery: the forty toasters, and a belt of parcels going nowhere
    stamp(b, fx.shelf_unit(25.0, 4, d=2.4, colour="#e8702a", gap=2.7), 84.0, -38.6, F, 2)
    for r in range(4):
        for i in range(10):
            if (r, i) != (1, 6):                          # (one is missing: it has been on the news)
                put(b, [(73.4 + i * 2.35, -38.7, "chrome_toaster", 2)], F + 0.3 + r * 2.7)
    sign(b, 84.0, 12.9, -37.0 - PAINT, 20.0, 1.7, "40 TOASTERS (COUNT THEM)", "z-", PURPLE, YELLOW, depth=0.4)
    stamp(b, [B(0.0, 0.0, 0.0, 26.0, 0.6, 3.4, STEEL)] + [B(-12.0 + k * 6.0, 0.0, 0.0, 0.6, 2.4, 3.0, STEEL) for k in range(5)] +
          [B(0.0, 2.4, 0.0, 26.0, 0.5, 3.8, "#2f6ad8"), B(0.0, 2.9, 0.0, 25.4, 0.1, 3.0, BLACK)], 111.0, -43.4, F)
    rig(b, "gs_belt", 111.0, F + 3.0, -43.4, w=25.0)
    # the big prizes on the floor
    bx, bz = 70.0, -56.6
    stamp(b, [B(0.0, 0.6, 0.0, 3.0, 0.4, 13.0, STEEL), B(-1.9, 0.0, 1.6, 0.7, 1.6, 1.6, BLACK), B(1.9, 0.0, 1.6, 0.7, 1.6, 1.6, BLACK),
              B(0.0, 1.4, 0.6, 5.4, 2.2, 11.0, WHITE), M("wedge", 0.0, 1.4, 8.0, 5.4, 2.2, 3.8, WHITE), B(0.0, 2.1, 0.6, 5.5, 0.7, 11.02, RED),
              B(0.0, 3.6, -3.2, 4.4, 0.8, 2.0, ORANGE), B(0.0, 3.6, 0.0, 4.4, 0.8, 1.6, ORANGE), B(0.0, 3.6, 2.6, 4.8, 1.6, 0.3, "#bfe8ff", m="glass", a=0.6),
              B(0.0, 2.6, -5.6, 1.6, 2.2, 1.4, BLACK)], bx, bz, F, 1)
    _caravan(b, 86.0, -66.0, CREAM, ORANGE, True)
    put(b, [(80.4, -66.0, "lava_lamp"), (91.6, -67.6, "radio"), (81.4, -68.4, "armchair", 0), (91.0, -64.4, "bean_bag"), (86.0, -68.6, "side_table")], F + 1.1)
    _caravan(b, 134.0, -60.0, AQUA, MAGENTA, False)
    sign(b, 86.0, 11.6, -62.2, 9.0, 1.6, "FIRST PRIZE", "z+", RED, YELLOW, depth=0.4)
    sign(b, 134.0, 11.6, -56.2, 9.0, 1.6, "SECOND PRIZE", "z+", RED, YELLOW, depth=0.4)
    for x, z in ((86.0, -62.4), (134.0, -56.4)):
        b.box([x, 10.7, z], [0.4, 0.8, 0.4], STEEL)
    # the crane on the ceiling with somebody's piano; the forklift
    b.box([103.0, C1 - 1.6, -78.0], [92.0, 0.8, 1.2], RED)
    rig(b, "gs_piano", 118.0, C1 - 2.0, -78.0, span_xz=[[98.0, -78.0], [134.0, -78.0]], drop=8.0)
    rig(b, "gs_forklift", 117.0, F, -100.0, route_path=[(117.0, F, -124.0), (117.0, F, -84.0)])
    screen(b, EW + PAINT, 12.0, -90.0, 8.0, 5.6, "x+")
    for x in (73.0, 117.0, 131.0):
        for z in (-116.0, -100.0, -88.0):
            lightbar(b, x, C1, z, 1.6, 9.0, "#fff4d8")
    for x in (64.0, 88.0, 112.0, 136.0):
        lightbar(b, x, C0, -43.5, 9.0, 1.4)
        lightbar(b, x, C1, -43.5, 9.0, 1.4)
    put(b, [(60.0, -42.0, "mystery_box"), (60.0, -46.6, "mystery_box", 1), (64.6, -40.0, "gift_box"), (68.6, -46.0, "box_pallet"), (97.4, -52.6, "giant_cheque", 1), (128.6, -45.0, "box_pallet"),
            (141.0, -40.0, "trolley", 2), (147.0, -44.4, "mystery_box"), (127.4, -70.6, "box_pallet"), (59.0, -58.0, "stanchion"), (59.0, -80.6, "bin"), (102.6, -84.0, "pedal_car", 1),
            (104.4, -96.0, "luggage_cart", 1), (87.0, -84.6, "step_ladder"), (148.4, -84.0, "fuel_can"), (148.0, -112.0, "mystery_box"), (148.4, -118.0, "platform_boots"), (145.0, -127.6, "bingo_machine"),
            (59.4, -98.0, "lips_sofa", 1), (59.0, -108.0, "bean_bag"), (59.0, -120.0, "mirror_ball"), (74.0, -129.0, "gift_box"), (96.0, -129.0, "box_pallet"), (104.0, -128.0, "jukebox", 0),
            (130.6, -128.6, "pineapple_bucket"), (142.0, -72.6, "spare_tyre")], F)
    put(b, [(60.0, -40.0, "mystery_box"), (68.0, -39.4, "colour_tv", 2), (76.0, -40.4, "contestant_cutout", 2), (90.0, -39.4, "star_trophy", 2), (96.0, -46.6, "lips_sofa", 2), (128.0, -39.4, "bingo_machine", 2),
            (136.0, -47.0, "gift_box"), (140.0, -39.4, "prize_palm"), (118.0, -39.4, "stereogram", 2), (112.6, -46.6, "studio_gong", 0)], D1)


def furnish(b: ArenaArea, rng: random.Random) -> None:
    dock_shell(b)
    works(b)
    moon(b)
    castle(b)
    jungle(b)
    warehouse(b, rng)
