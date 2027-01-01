"""Prize Studio 5 upstairs -- the Golden Toaster bar, the Green Room, the
costume store, rehearsals, the control gallery, make-up, three dressing
rooms and the sun deck -- and downstairs: the cable ducts, the trap room, the
place old Wheels go, and the booth with somebody still in it.
"""
from __future__ import annotations

import math
import random

from ..kit import ArenaArea, carve, plate, rect, sign_decal, slab
from . import furniture as fx
from .catalogue import B, C, K, M, R, S, stamp
from .gameshow_plan import (
    AQUA, AUBERGINE, BLACK, BROWN, C0, C1, CARD, CHOC, CHROME, CONTROL, COSTUMES, CREAM, D1, DARK, DUCTS, EW, F, FN, FOYER, FOYER_VOID, FS,
    GOLD, GRASS, GREEN, HALL, LEAF, LIME, MAGENTA, MAKEUP, NOBODY, ORANGE, PINK, PLUM, PLY, PURPLE, RED, REHEARSAL, SAND, SKY, STAR, STEEL,
    SUNDECK, TANGERINE, TEAL, TWINS, UB, UC, WALNUT, WE, WHITE, XE, XW, YELLOW, bands, bullseye, coat, on_wall, stripes, sunburst)
from .gameshow_rooms import (bulb_frame, bulbs, ceiling, chequers, desk, globe, lamp_can, lightbar, put, screen, shell_chair, sign, studio_table)
from .grounds import Layer, flat, rail, rig
from .rooms import PAINT, covering, tiled


# ================================================================ the bar
def bar(b: ArenaArea) -> None:
    """The Golden Toaster: a balcony round the foyer, stools at the counter,
    and the doors to the top of the audience."""
    y = D1
    bands(b, FOYER, D1, C1, [(D1 + 3.4, PLUM), (D1 + 4.0, GOLD), (99.0, "#d8387a")])
    ceiling(b, FOYER, C1, "#ffb84a", MAGENTA, "z", 11.0, 0.8)
    for piece in carve(FOYER, FOYER_VOID):
        tiled(b, piece, y, "#7a1e4e", "gs_hex", 9.2)
    # the edge of the balcony: a gold lip, a rail
    for axis, at, lo, hi in (("x", 74.35, -48.0, -20.4), ("x", 74.35, 20.4, 48.0), ("x", 61.75, -20.4, 20.4), ("z", -20.25, 62.0, 74.55), ("z", 20.25, 62.0, 74.55)):
        rail(b, axis, at, lo, hi, y, ORANGE, h=3.0, t=0.4, posts=GOLD, every=7.0)
    for x0, x1, z in ((-48.0, -20.0, 74.62), (20.0, 48.0, 74.62), (-20.0, 20.0, 62.02)):
        b.box([(x0 + x1) / 2.0, D1 - 0.4, z], [x1 - x0, 0.82, 0.06], GOLD, collide=False)
    # the counter between the doors, and over it the thing itself
    stamp(b, [B(0.0, 0.0, 0.0, 13.0, 3.1, 2.6, MAGENTA), B(0.0, 3.1, 0.1, 13.6, 0.3, 3.2, GOLD, m="metal"), B(0.0, 0.5, 1.3, 12.2, 2.0, 0.06, ORANGE, dec="gs_waves")],
          0.0, 58.8, y)
    stamp(b, fx.shelf_unit(12.0, 2, d=1.6, colour="#7a2a5a", gap=2.8, metal=False), 0.0, 54.0, y)
    b.box([0.0, 26.6, FN + 0.9], [8.0, 5.0, 1.8], GOLD, material="metal")
    b.box([0.0, 23.9, FN + 0.9], [8.6, 0.6, 2.0], BROWN)
    b.box([4.3, 27.0, FN + 0.9], [0.6, 0.8, 1.0], BROWN)
    on_wall(b, "x", FN, 1, 0.0, 26.4, 4.4, 2.6, CREAM, lift=1.8, decal="gs_daisies")
    rig(b, "gs_toast", 0.0, 29.0, FN + 0.9, w=6.0)
    bulb_frame(b, -5.2, 5.2, 23.4, 30.6, FN + 0.4, foot=True)
    for x in (-5.0, 0.0, 5.0):
        stamp(b, [C(0.0, 0.0, 0.0, 1.4, 0.2, 1.4, CHROME, m="metal"), C(0.0, 0.2, 0.0, 0.3, 2.0, 0.3, CHROME, m="metal"), C(0.0, 2.2, 0.0, 1.6, 0.4, 1.6, ORANGE)], x, 60.8, y)
    # tables down both sides, and a view through the great windows
    for s in (-1.0, 1.0):
        for x, z, c in ((28.0, 58.0, ORANGE), (37.0, 58.0, TEAL), (46.0, 58.0, MAGENTA), (28.0, 68.6, TEAL), (37.0, 68.6, MAGENTA), (46.0, 68.6, ORANGE)):
            stamp(b, studio_table(3.4, 3.4, WHITE), s * x, z, y)
            stamp(b, shell_chair(c), s * x, z - 3.2, y, 0)
            stamp(b, shell_chair(c), s * x, z + 3.2, y, 2)
        globe(b, s * 32.0, C1, 58.0, 4.0, "#ffd890", 2.4)
        globe(b, s * 42.0, C1, 68.0, 4.0, "#ffd890", 2.4)
        for z, dec in ((58.6, "gs_post_shoe" if s < 0 else "gs_post_puppet"),):
            on_wall(b, "z", s * 55.0, int(-s), z, 24.6, 5.4, 6.0, WHITE, thick=0.3, decal=dec)
    rig(b, "gs_drinkers", 0.0, y, 62.0, seats_xz=[[-28.0, 54.8, 0.0], [-37.0, 61.2, math.pi], [-46.0, 65.4, 0.0], [28.0, 71.8, math.pi], [37.0, 54.8, 0.0], [46.0, 61.2, math.pi]],
        barman_p=(0.0, y, 56.4))
    screen(b, -23.4, 25.0, FN + PAINT, 6.0, 4.4, "z+")
    screen(b, 23.4, 25.0, FN + PAINT, 6.0, 4.4, "z+")
    put(b, [(-4.6, 54.0, "wine_bottle", 0, 0.3), (-1.6, 54.0, "cocktail_shaker", 0, 0.3), (1.6, 54.0, "pineapple_bucket", 0, 0.3), (4.6, 54.0, "soda_bottle", 0, 0.3),
            (-3.0, 54.0, "goblet", 0, 3.1), (0.4, 54.0, "wine_bottle", 0, 3.1), (3.6, 54.0, "chrome_toaster", 0, 3.1),
            (-5.0, 58.8, "cocktail_orb", 0, 3.4), (4.6, 58.8, "pineapple_bucket", 0, 3.4), (-28.0, 58.0, "fondue_set", 0, 3.0), (37.0, 68.6, "fondue_set", 0, 3.0), (-46.0, 68.6, "milkshake", 0, 3.0),
            (46.0, 58.0, "teacups", 0, 3.0), (-52.6, 55.0, "prize_palm"), (52.6, 55.0, "prize_palm"), (-52.0, 73.8, "jukebox", 1), (52.4, 73.4, "bingo_machine", 3), (-23.0, 72.4, "bar_stool"),
            (23.4, 72.4, "bar_stool"), (22.4, 63.6, "mirror_ball"), (-22.4, 63.6, "crooner_mic")], y)


# ================================================================ the Green Room
def green_room(b: ArenaArea) -> None:
    """Where the guests wait.  Somebody took the name seriously."""
    y = D1
    bands(b, GREEN, D1, C1, [(D1 + 3.0, "#1f7a3a"), (D1 + 3.6, "#d8f0a0"), (99.0, "#5ac04a")])
    ceiling(b, GREEN, C1, "#a8f080", "#2e8a3c", "x", 7.4)
    ly = Layer(b, D1)
    for area in (rect(-90.8, -66.0, 53.0, 56.6), rect(-90.8, -85.0, 56.6, 82.8), rect(-85.0, -56.0, 78.4, 82.8)):
        ly.lay(area, y + 1.2, "#2e9a44", studs=True)
    for area in (rect(-90.8, -64.6, 53.0, 58.0), rect(-90.8, -83.6, 56.6, 82.8), rect(-85.0, -56.0, 77.0, 82.8)):
        ly.lay(area, y + 0.6, "#48b850", studs=True)
    tiled(b, rect(-83.4, -56.2, 58.2, 76.8), y, "#3aa848", "gs_shag", 9.0)
    for x, z, q, c in ((-76.0, 61.0, 0, "#1f8a3a"), (-68.4, 74.8, 2, "#8ad04a")):
        stamp(b, fx.sofa(c, 9.0, 3.6), x, z, y, q)
    stamp(b, studio_table(6.0, 4.0, "#c8f070", h=2.0), -73.0, 68.0, y)
    # a tank of small green fish; a wall of green stripes going round the corner
    stamp(b, [B(0.0, 0.0, 0.0, 10.0, 2.2, 3.0, "#1f7a3a"), B(0.0, 2.2, 0.0, 9.6, 4.4, 2.6, "#7af0b0", m="glass", a=0.45), B(0.0, 6.6, 0.0, 10.0, 0.5, 3.0, "#1f7a3a"),
              B(0.0, 2.2, 0.0, 9.4, 0.3, 2.4, "#d8f0a0")], -89.0, 70.0, y + 1.2, 1)
    rig(b, "gs_fish", -89.0, y + 5.0, 70.0, yaw=math.pi / 2.0, w=8.4, h=3.2)
    for k in range(4):
        on_wall(b, "x", FN, 1, -61.2, D1 + 5.0 + k * 1.4, 9.6, 0.9, ("#1f7a3a", "#8ad04a", "#d8f0a0", "#2e9a44")[k])
    screen(b, -84.0, 25.0, FN + PAINT, 7.0, 5.0, "z+")
    sign(b, -73.6, 28.6, FS - PAINT, 13.0, 1.9, "THE GREEN ROOM", "z-", "#1f7a3a", "#e8ffa0", depth=0.3)
    rig(b, "gs_guests", -76.0, y, 66.0, seats_xz=[[-77.6, 61.4, 0.0], [-66.8, 74.4, math.pi]], stand_p=(-62.0, y, 61.6))
    for x in (-82.0, -66.0):
        for z in (62.0, 74.0):
            globe(b, x, C1, z, 3.0, "#d8ffb0", 2.4, cap="#1f7a3a")
    put(b, [(-73.0, 68.0, "pineapple_bucket", 0, 2.0), (-71.0, 67.6, "fondue_set", 0, 2.0), (-62.0, 72.0, "hostess_trolley", 3), (-80.0, 66.6, "bean_bag"), (-59.0, 58.6, "prize_palm"), (-58.4, 62.8, "fern"),
            (-64.0, 60.0, "lava_lamp"), (-82.0, 74.8, "potted_plant")], y)
    put(b, [(-88.6, 80.4, "prize_palm"), (-60.6, 80.6, "fern"), (-70.0, 81.0, "watermelon"), (-88.8, 56.4, "space_plant"), (-76.0, 54.6, "cactus_pot"), (-88.6, 61.0, "plush_dino", 1), (-79.0, 81.0, "wine_bottle")], y + 1.2)


# ================================================================ the costume store
def costumes(b: ArenaArea) -> None:
    """Every show's clothes, and a rail in the ceiling that brings you the
    wrong ones."""
    y = D1
    bands(b, COSTUMES, D1, C1, [(D1 + 3.2, "#3a1a6a"), (D1 + 3.8, PINK), (99.0, "#9a5ae0")])
    ceiling(b, COSTUMES, C1, "#e0a0ff", "#3a1a6a", "z", 8.7)
    ly = Layer(b, D1)
    ly.lay(rect(-89.0, -80.0, 38.0, 50.6), y + 1.2, MAGENTA, studs=True)
    ly.lay(rect(-90.8, -78.6, 36.6, 52.0), y + 0.6, PINK, studs=True)
    covering(b, rect(-90.8, -56.0, 3.0, 36.5), y, "#5a2a98", "")
    for i in range(4):
        covering(b, rect(-78.4, -56.0, 36.6 + i * 3.85, 36.6 + (i + 1) * 3.85), y, ("#5a2a98", "#6a3ab0")[i % 2])
    # the racks: coats to be lost among, a body's width between them
    rng = random.Random(5)
    for z in (10.0, 17.6, 41.6, 48.4):
        lo, hi = (-88.0, -61.0) if z < 30.0 else (-76.0, -59.0)
        for x in (lo, (lo + hi) / 2.0, hi):
            b.box([x, y + 3.6, z], [0.4, 7.2, 0.4], CHROME, material="metal")
            b.box([x, y + 0.15, z], [0.8, 0.3, 2.6], CHROME, material="metal")
        b.box([(lo + hi) / 2.0, y + 7.3, z], [hi - lo + 0.4, 0.3, 0.3], CHROME, material="metal")
        x = lo + 1.0
        while x < hi - 0.8:
            h = rng.uniform(3.6, 5.6)
            c = rng.choice((RED, TEAL, GOLD, MAGENTA, LIME, "#5ab4f0", ORANGE, WHITE, PURPLE, "#e8c890", "#2a3a6a"))
            b.box([x, y + 7.0 - h / 2.0, z], [0.7, h, 2.0], c, decal="gs_drape")
            x += 0.9
    # shelves of hats
    stamp(b, fx.shelf_unit(14.0, 3, d=2.6, colour="#7a4ac0", gap=3.2, metal=False), -57.8, 27.0, y, 3)
    rig(b, "gs_rails", -73.0, y, 27.0, loop_xz=[[-87.0, 22.0], [-61.4, 22.0], [-61.4, 33.6], [-87.0, 33.6]], h=11.6)
    for a, c in (((-87.0, 22.0), (-61.4, 22.0)), ((-61.4, 22.0), (-61.4, 33.6)), ((-87.0, 33.6), (-61.4, 33.6)), ((-87.0, 22.0), (-87.0, 33.6))):
        lx, lz = abs(a[0] - c[0]), abs(a[1] - c[1])
        b.box([(a[0] + c[0]) / 2.0, y + 11.9, (a[1] + c[1]) / 2.0], [lx + 0.4 if lx else 0.4, 0.4, lz - 0.4 if lz else 0.4], STEEL, collide=False, material="metal")
    for x in (-87.0, -74.2, -61.4):
        for z in (22.0, 33.6):
            b.box([x, (y + 12.1 + C1) / 2.0, z], [0.3, C1 - y - 12.1, 0.3], STEEL, collide=False, material="metal")
    # the fitting stand and its three mirrors
    for x, w, q in ((-84.4, 5.0, 0),):
        b.box([x, y + 1.2 + 4.4, 51.6], [w, 8.8, 0.4], GOLD)
        on_wall(b, "x", 51.4, -1, x, y + 5.6, w - 0.8, 8.0, "#cfe8ff", lift=0.0, material="glass")
    for x in (-88.4, -80.6):
        b.box([x, y + 5.0, 50.4], [0.4, 7.6, 2.8], GOLD)
    b.cyl([-84.4, y + 1.7, 45.0], [6.4, 1.0, 6.4], WHITE)
    rig(b, "gs_fitting", -84.4, y + 2.2, 45.0)
    lightbar(b, -84.4, C1, 45.0, 6.0, 1.4, "#ffe0f4")
    for x in (-82.0, -66.0):
        for z in (12.0, 27.0):
            lightbar(b, x, C1, z, 8.0, 1.4, "#ffe0f4")
    screen(b, WE - PAINT, 24.0, 45.0, 6.0, 4.4, "x-")
    put(b, [(-57.8, 22.0, "top_hat", 0, 0.3), (-57.8, 25.0, "space_helmet", 0, 0.3), (-57.8, 28.4, "fire_helmet", 3, 0.3), (-57.8, 31.6, "wig_stand", 3, 0.3), (-57.8, 22.4, "prop_crown", 0, 3.5), (-57.8, 26.0, "hatbox", 0, 3.5),
            (-57.8, 29.4, "diving_helmet", 3, 3.5), (-88.6, 6.0, "dress_form"), (-84.4, 5.4, "dress_form"), (-66.0, 5.4, "flight_suit"), (-61.0, 5.6, "turnout_gear"), (-58.4, 9.0, "armour", 3),
            (-89.2, 13.8, "platform_boots", 1), (-89.2, 17.6, "monster_head", 1), (-59.0, 14.0, "makeup_case"), (-78.0, 14.0, "laundry_basket"), (-70.0, 13.6, "feather_fan"), (-57.8, 36.6, "monster_head", 3),
            (-68.0, 45.0, "dress_form", 0), (-60.0, 45.0, "hat_stand"), (-76.0, 45.0, "platform_boots"), (-57.6, 50.4, "bean_bag")], y)
    put(b, [(-88.0, 40.0, "wig_stand", 1), (-81.6, 40.0, "makeup_case")], y + 1.2)


# ================================================================ rehearsals
def rehearsal(b: ArenaArea) -> None:
    """A mirror the length of the room, a barre, a piano, six dancers who have
    been told it is only a small part."""
    y = D1
    bands(b, REHEARSAL, D1, C1, [(D1 + 2.6, "#c8641e"), (D1 + 3.2, WHITE), (99.0, "#ffc04a")])
    ceiling(b, REHEARSAL, C1, "#ffe08a", "#c8641e", "x", 8.5)
    tiled(b, REHEARSAL, y, "#e8a050", "planks", 9.0)
    for i in range(5):
        z = -44.0 + i * 9.0
        b.box([WE - PAINT - 0.15, y + 6.4, z], [0.3, 10.4, 8.8], GOLD)
        on_wall(b, "z", WE, -1, z, y + 6.4, 8.2, 9.8, "#d8ecff", lift=0.38, material="glass", decal="")
    b.box([WE - 1.6, y + 3.4, -26.0], [0.3, 0.3, 42.0], WALNUT)
    for i in range(6):
        b.box([WE - 1.6, y + 1.6, -46.0 + i * 8.0], [0.3, 3.3, 0.3], CHROME, material="metal")
    stamp(b, [B(0.0, 0.0, 0.0, 6.4, 4.4, 2.4, "#7a1e4e"), B(0.0, 2.6, 1.7, 6.0, 0.4, 1.2, "#7a1e4e"), B(0.0, 3.0, 1.7, 5.6, 0.08, 1.0, WHITE), B(-2.8, 0.0, 1.9, 0.4, 2.6, 0.4, "#7a1e4e"),
              B(2.8, 0.0, 1.9, 0.4, 2.6, 0.4, "#7a1e4e"), B(0.0, 3.3, 1.2, 2.4, 1.0, 0.1, CREAM)], -89.2, -30.0, y, 1)
    # a practice stage: three steps, a star on the top one
    for k, c in enumerate((MAGENTA, ORANGE, YELLOW)):
        slab(b, rect(-88.6 + k * 2.2, -70.0 - k * 2.2, -14.6 + k * 2.2, 0.0 - k * 2.2 + 0.4), y + 1.2 * (k + 1), 1.2, c, studs=True)
    b.add("star", [-79.3, y + 3.68, -7.0], [6.0, 6.0, 0.1], WHITE, r=[-math.pi / 2.0, 0.0, 0.0], collide=False)
    rig(b, "gs_dancers", -72.0, y, -28.0, line_xz=[[-66.0, -43.0], [-66.0, -14.0]], n=6, yaw=math.pi / 2.0, pianist_p=(-85.4, y, -30.0))
    for z in (-42.0, -26.0, -10.0):
        for x in (-82.0, -66.0):
            globe(b, x, C1, z, 2.6, "#fff0c0", 2.2, cap="#c8641e")
    sign(b, -76.0, 27.6, -49.0 + PAINT, 16.0, 1.9, "AND FIVE, SIX, SEVEN...", "z+", "#c8641e", WHITE, depth=0.3)
    for x, dec in ((-86.6, "gs_post_wheel"), (-62.0, "gs_post_you")):
        on_wall(b, "x", 2.0, -1, x, 25.0, 5.4, 6.0, WHITE, thick=0.3, decal=dec)
    put(b, [(-89.0, -40.0, "gramophone", 1), (-88.8, -45.6, "dumbbells"), (-83.6, -47.0, "feather_fan"), (-70.0, -47.0, "exercise_bike", 0), (-89.0, -22.0, "stereogram", 1), (-60.0, -1.0, "luggage_set"),
            (-66.4, 0.2, "platform_boots", 2), (-89.0, -17.0, "bean_bag"), (-68.6, -8.0, "crooner_mic"), (-62.0, -4.6, "directors_chair", 2), (-76.0, -46.8, "water_cooler")], y)
    put(b, [(-84.0, -7.0, "top_hat"), (-75.0, -7.0, "crooner_mic")], y + 3.6)


# ================================================================ the control gallery
def control(b: ArenaArea) -> None:
    """Where it is all watched from: sixteen screens, one window, and one
    button nobody is allowed to press."""
    y = D1
    bands(b, CONTROL, D1, C1, [(D1 + 2.4, "#1a2a5a"), (D1 + 3.0, ORANGE), (99.0, "#2a4488")])
    ceiling(b, CONTROL, C1, "#3a6ad0", "#1a2a5a", "z", 8.4)
    ly = Layer(b, D1)
    ly.lay(rect(86.0, 98.0, -36.0, -19.6), y + 2.4, "#3a5ac0", studs=True)
    ly.lay(rect(74.0, 98.0, -36.0, -19.6), y + 1.2, "#3250b0", studs=True)
    ly.lay(rect(57.0, 82.0, -5.0, 8.0), y + 1.2, "#3250b0", studs=True)
    for piece in carve(CONTROL, [rect(74.0, 98.0, -36.0, -19.6), rect(57.0, 82.0, -5.0, 8.0)]):
        covering(b, piece, y, "#24387a")
    # the wall of screens
    b.box([78.0, y + 9.0, -35.6], [38.0, 13.0, 0.7], DARK)
    for r in range(3):
        for i in range(6):
            screen(b, 62.0 + i * 6.4, y + 4.9 + r * 4.1, -35.25, 5.4, 3.3, "z+", case="#3a4a6a", depth=0.4)
    # the row under the window, and the desks in front of it
    for i in range(6):
        screen(b, EW + PAINT, y + 4.3, -29.6 + i * 6.2, 4.6, 2.8, "x+", case="#3a4a6a", depth=0.8)
    for z, n in ((-26.0, 14.0), (-1.4, 12.0)):
        yy = y if z < -10.0 else y + 1.2
        x = 63.0
        b.box([x, yy + 1.3, z], [2.6, 2.6, n], "#5a6ab0")
        b.box([x + 0.3, yy + 2.75, z], [3.4, 0.3, n + 0.4], WHITE)
        for k in range(int(n // 3)):
            b.box([x + 0.2, yy + 2.94, z - n / 2.0 + 1.6 + k * 3.0], [2.4, 0.08, 2.6], "#c8d0d8", collide=False, decal="gs_dials").update({"dw": 1})
        b.box([x - 1.1, yy + 3.7, z], [0.6, 1.6, n], ORANGE)
    rig(b, "gs_crew", 66.0, y, -14.0, seats_xz=[[67.0, -30.0, -math.pi / 2.0], [67.0, -23.0, -math.pi / 2.0]], up_xz=[[67.0, -1.6, -math.pi / 2.0]], up=1.2, director_p=(70.0, y, -13.0))
    stamp(b, shell_chair(ORANGE), 67.0, -30.0, y, 3)
    stamp(b, shell_chair(ORANGE), 67.0, -23.0, y, 3)
    stamp(b, shell_chair(TEAL), 67.0, -1.6, y + 1.2, 3)
    # desks up the back; the machines that play the tapes
    stamp(b, desk(11.0, 2.8, "#5a6ab0", WHITE), 80.6, -24.0, y + 1.2, 0)
    stamp(b, desk(9.0, 2.8, "#5a6ab0", WHITE), 92.6, -24.0, y + 2.4, 0)
    for k in range(3):
        x = 60.0 + k * 5.2
        stamp(b, [B(0.0, 0.0, 0.0, 4.6, 7.6, 2.4, (TEAL, WHITE, ORANGE)[k]), B(0.0, 0.5, 1.2, 4.0, 6.6, 0.06, WHITE, dec="gs_tape")], x, 6.6, y + 1.2, 2)
        rig(b, "gs_reels", x, y + 1.2 + 5.6, 5.3, yaw=math.pi, w=2.0, r=0.84, seed=k + 9)
    sign(b, 78.0, C1 - 1.5, -35.2, 12.0, 1.6, "ON AIR", "z+", RED, WHITE, depth=0.3)
    rig(b, "gs_onair", 70.0, C1 - 1.5, -34.8)
    b.cyl([88.0, y + 0.8, 2.0], [2.6, 1.6, 2.6], YELLOW)
    sign(b, 98.0 - PAINT, 24.0, 2.0, 8.0, 2.4, "DO NOT PRESS (IT IS THE GOAT DOOR)", "x-", YELLOW, BLACK, depth=0.2)
    put(b, [(88.0, 2.0, "big_buzzer", 0, 1.6), (72.0, -9.0, "directors_chair", 3), (96.0, -7.4, "water_cooler", 3), (77.0, -0.6, "film_cans"), (95.4, 5.6, "bin"), (72.0, -18.0, "megaphone", 3), (58.0, -9.6, "potted_plant"), (94.6, -9.0, "fire_extinguisher")], y)
    put(b, [(79.0, -33.0, "studio_camera", 0), (80.6, -24.0, "coffee_pot", 0, 3.2), (83.6, -24.0, "radio", 0, 3.2), (76.0, -28.6, "directors_chair", 2)], y + 1.2)
    put(b, [(92.6, -24.0, "typewriter", 2, 3.2), (96.0, -33.4, "encyclopaedias"), (90.0, -32.6, "lava_lamp"), (95.6, -28.4, "bean_bag")], y + 2.4)


# ================================================================ make-up
def makeup(b: ArenaArea) -> None:
    """Mirrors with bulbs round them, a row of dryers, a great many wigs."""
    y = D1
    bands(b, MAKEUP, D1, C1, [(D1 + 3.0, "#e85a6a"), (D1 + 3.6, WHITE), (99.0, "#ffb0a0")])
    ceiling(b, MAKEUP, C1, "#ffe0d0", "#e85a6a", "x", 7.8)
    ly = Layer(b, D1)
    chequers(b, ly, MAKEUP, y + 0.05, "#fff0e8", "#ff9a90", 5.9)
    # six stations along the wall Stage One is behind
    seats = []
    for i in range(6):
        z = 14.0 + i * 7.6
        stamp(b, [B(0.0, 0.0, 0.0, 6.4, 3.0, 2.4, WHITE), B(0.0, 3.0, 0.1, 6.8, 0.3, 2.8, "#e85a6a")], EW + 1.4, z, y, 1)
        b.box([EW + 0.4, y + 6.8, z], [0.5, 6.0, 5.0], "#c83a4a")
        on_wall(b, "z", EW, 1, z, y + 6.8, 4.0, 5.0, "#d8f0ff", lift=0.67, material="glass")
        bulb_frame(b, z - 2.3, z + 2.3, y + 4.2, y + 9.5, EW + 0.75, every=0.95, axis="z")
        if i % 2:
            stamp(b, shell_chair((ORANGE, TEAL, MAGENTA)[i % 3]), EW + 5.4, z, y, 3)
            seats.append([EW + 5.4, z, -math.pi / 2.0])
    rig(b, "gs_makeup", EW + 5.4, y, 30.0, seats_xz=seats)
    # wigs on shelves; the island in the middle
    stamp(b, fx.shelf_unit(16.0, 3, d=2.6, colour="#e85a6a", gap=3.2, metal=False), 72.0, 54.6, y, 2)
    stamp(b, desk(13.0, 5.0, "#e85a6a", WHITE), 80.0, 30.0, y, 1)
    for x in (70.0, 84.0):
        for z in (18.0, 34.0, 48.0):
            globe(b, x, C1, z, 3.0, "#fff0e0", 2.2, cap="#e85a6a")
    sign(b, 78.0, 28.4, 9.0 + PAINT, 14.0, 1.9, "MAKE-UP AND MAKE-DO", "z+", "#c83a4a", WHITE, depth=0.3)
    screen(b, 98.0 - PAINT, 25.0, 44.0, 6.0, 4.4, "x-")
    put(b, [(94.8, 13.0, "salon_dryer", 3), (94.8, 17.0, "salon_dryer", 3), (94.8, 21.0, "salon_dryer", 3), (66.6, 54.6, "wig_stand", 2, 0.3), (70.0, 54.6, "wig_stand", 2, 0.3), (74.0, 54.6, "wig_stand", 2, 0.3),
            (77.6, 54.6, "hatbox", 0, 0.3), (68.0, 54.6, "wig_stand", 2, 3.5), (72.0, 54.6, "phrenology_head", 2, 3.5), (76.0, 54.6, "wig_stand", 2, 3.5), (EW + 1.6, 14.0, "makeup_case", 1, 3.3),
            (EW + 1.6, 36.8, "makeup_case", 1, 3.3), (EW + 1.6, 44.4, "rose_vase", 0, 3.3), (80.0, 26.0, "makeup_case", 1, 3.2), (80.0, 30.6, "vase", 0, 3.2), (80.0, 34.6, "wig_stand", 1, 3.2),
            (94.6, 52.6, "potted_plant"), (94.4, 36.0, "laundry_basket"), (72.0, 11.6, "monster_head", 0), (88.0, 46.0, "bean_bag"), (62.0, 53.4, "bin")], y)


# ================================================================ the corridor and its three doors
def hall(b: ArenaArea) -> None:
    y = D1
    bands(b, HALL, D1, C1, [(D1 + 2.6, TEAL), (99.0, "#ffd070")])
    ceiling(b, HALL, C1, "#ff8a4a", TEAL, "x", 11.5, 0.5)
    tiled(b, HALL, y, "#7a1e4e", "gs_hex", 8.0)
    for lo, hi in ((-36.0, -24.8), (-15.2, 7.2), (16.8, 37.2), (46.8, 56.0)):
        for k, c in enumerate((RED, ORANGE, GOLD, CREAM)):
            on_wall(b, "z", 107.0, -1, (lo + hi) / 2.0, D1 + 3.4 + k * 0.6, hi - lo, 0.56, c)
    for lo, hi in ((-36.0, -18.8), (-9.2, 23.2), (32.8, 56.0)):
        for k, c in enumerate((RED, ORANGE, GOLD, CREAM)):
            on_wall(b, "z", 99.0, 1, (lo + hi) / 2.0, D1 + 3.4 + k * 0.6, hi - lo, 0.56, c)
    for z, t, c in ((-20.0, "G. OAT", YELLOW), (12.0, "THE TWINS (BOTH)", PINK), (42.0, "NOBODY YET", CARD)):
        b.add("star", [106.7, 28.4, z], [3.6, 3.6, 0.4], c, r=[0.0, -math.pi / 2.0, 0.0], collide=False)
        sign(b, 107.0 - PAINT, 22.6, z + 8.2, 6.0, 1.4, t, "x-", PLUM, YELLOW, depth=0.2)
    for z in (-30.0, -4.0, 20.0, 52.0):
        globe(b, 103.0, C1, z, 2.4, "#ffe9b0", 2.0)
    put(b, [(105.6, -33.0, "potted_plant"), (100.4, -26.0, "bouquet"), (105.6, 1.0, "fire_extinguisher"), (100.4, 14.0, "suitcase", 1), (105.6, 22.0, "bouquet"), (100.4, 40.0, "water_cooler", 1), (105.6, 53.4, "prize_palm"),
            (100.4, 52.0, "umbrella_stand"), (105.6, -10.0, "luggage_set", 3), (100.6, -4.0, "marble_bust", 1)], y)


def goat_room(b: ArenaArea) -> None:
    """The star's dressing room.  The star is the goat (door three, every
    week for eleven years) and it has had everything in the contract."""
    y = D1
    bands(b, STAR, D1, C1, [(D1 + 3.2, "#a81e3a"), (D1 + 3.8, GOLD), (99.0, "#e83a5a")])
    ceiling(b, STAR, C1, "#ffd84a", "#a81e3a", "z", 8.6)
    tiled(b, STAR, y, "#c82a4a", "gs_shag", 10.0)
    # a bed of hay on a dais, under a crown
    b.cyl([138.0, y + 0.6, -20.0], [20.0, 1.2, 20.0], GOLD)
    b.cyl([138.0, y + 1.8, -20.0], [14.0, 1.2, 14.0], WHITE)
    stamp(b, [B(0.0, 0.0, 0.0, 9.0, 1.6, 7.0, "#c8641e"), B(0.0, 1.6, 0.0, 8.6, 0.9, 6.6, "#e8c84a", dec="straw", wrap=True), B(0.0, 0.0, -3.7, 9.4, 6.4, 0.6, GOLD, m="metal")], 138.4, -20.0, y + 2.4, 3)
    rig(b, "gs_goat", 138.0, y + 4.9, -20.0, yaw=-math.pi / 2.0, star=1)
    # its portrait, its vanity, its bath (of grass)
    b.box([129.0, y + 8.4, -36.0 + PAINT + 0.2], [9.0, 9.0, 0.4], GOLD, material="metal", collide=False)
    b.box([129.0, y + 8.4, -36.0 + PAINT + 0.44], [8.0, 8.0, 0.1], "#5a3a8a", collide=False)
    for dx, dy, w, h, c in ((0.0, -1.4, 4.0, 3.0, "#f4f0e8"), (0.0, 1.4, 2.6, 2.8, "#f4f0e8"), (0.0, 0.7, 1.6, 1.0, "#e8c8b0"), (-1.7, 1.9, 0.9, 0.6, "#e0d8d0"), (1.7, 1.9, 0.9, 0.6, "#e0d8d0"),
                            (-0.7, 3.2, 0.4, 1.0, "#8a7a5a"), (0.7, 3.2, 0.4, 1.0, "#8a7a5a"), (-0.6, 1.9, 0.4, 0.3, BLACK), (0.6, 1.9, 0.4, 0.3, BLACK), (0.0, -0.6, 1.4, 0.5, RED)):
        b.box([129.0 + dx, y + 8.4 + dy, -36.0 + PAINT + 0.54], [w, h, 0.1 + 0.02 * abs(dy)], c, collide=False)
    stamp(b, [B(0.0, 0.0, 0.0, 9.0, 3.0, 2.6, WHITE), B(0.0, 3.0, 0.0, 9.6, 0.3, 3.0, GOLD, m="metal"), B(0.0, 3.3, -1.1, 7.0, 6.0, 0.4, GOLD, m="metal"), B(0.0, 3.8, -0.9, 6.2, 5.2, 0.06, "#d8f0ff", m="glass")],
          116.0, -34.2, y)
    bulb_frame(b, 112.3, 119.7, y + 3.6, y + 9.5, -34.95, every=1.0)
    stamp(b, fx.bathtub(5.0, 9.0), 113.0, -8.2, y, 1)
    b.box([113.0, y + 2.3, -8.2], [7.8, 0.5, 3.8], GRASS, collide=False, studs=True)
    sign(b, 129.0, 27.0, -4.0 - PAINT, 16.0, 2.2, "G. OAT -- DOOR 3 SINCE 1963", "z-", PURPLE, YELLOW, depth=0.3)
    rig(b, "gs_chandelier", 124.0, C1, -20.0, colour=GOLD)
    put(b, [(122.6, -33.6, "champagne_bucket"), (118.0, -34.0, "bouquet", 0, 3.3), (113.6, -34.0, "apple_basket", 0, 3.3), (148.0, -33.4, "star_trophy"), (148.4, -29.6, "star_trophy"),
            (148.4, -8.0, "star_trophy"), (120.6, -7.0, "hay_bale"), (124.6, -7.0, "hay_bale"), (134.0, -6.6, "bouquet"), (144.0, -6.6, "bouquet"), (110.4, -29.0, "gramophone", 1), (141.0, -33.6, "lips_sofa", 0), (127.0, -15.0, "milk_pail"),
            (124.0, -27.0, "cuddly_donkey", 0), (148.6, -14.0, "colour_tv", 3), (111.0, -13.6, "marble_bust", 1)], y)


def twins_room(b: ArenaArea) -> None:
    """The Twins', the same on both sides, down to the last teacup."""
    y = D1
    mid = 129.4
    for side, c, c2, inner in ((-1, "#f060a8", "#ffb0d8", rect(108.0, mid, -3.0, 26.0)), (1, "#3a8ae8", "#a8d4ff", rect(mid, XE, -3.0, 26.0))):
        s = "wns" if side < 0 else "ens"
        coat(b, inner, D1, D1 + 3.2, c, s)
        coat(b, inner, D1 + 3.2, D1 + 3.8, WHITE, s)
        coat(b, inner, D1 + 3.8, C1, c2, s)
        ceiling(b, inner, C1, c2, c, "x", 7.3)
        tiled(b, inner, y, c, "gs_shag", 10.0)
        m = lambda x: mid + side * x        # (both halves are measured out from the line)
        stamp(b, fx.bed(c, 6.6, 9.4, frame=WHITE), m(15.6), 20.6, y, 2)
        stamp(b, [B(0.0, 0.0, 0.0, 7.0, 3.0, 2.4, WHITE), B(0.0, 3.0, 0.0, 7.4, 0.3, 2.8, c)], m(6.6), -1.6, y)
        b.box([m(6.6), y + 6.6, -2.7], [5.4, 5.6, 0.4], c)
        on_wall(b, "x", -3.0, 1, m(6.6), y + 6.6, 4.6, 4.8, "#d8f0ff", lift=0.52, material="glass")
        bulb_frame(b, m(6.6) - 2.6, m(6.6) + 2.6, y + 4.0, y + 9.2, -2.4, every=0.95)
        stamp(b, shell_chair(c), m(6.6), 1.9, y, 2)
        stamp(b, fx.wardrobe(c, 5.0, 8.6, 2.8), m(4.6), 24.4, y, 2)
        globe(b, m(10.0), C1, 11.5, 3.0, "#ffffff", 2.4, cap=c)
        put(b, [(m(8.6), -1.6, "wig_stand", 0, 3.3), (m(4.6), -1.6, "makeup_case", 0, 3.3), (m(19.0), 1.0, "teddy_bear"), (m(12.6), 13.0, "bean_bag"), (m(9.6), 23.8, "suitcase"), (m(16.0), 6.4, "bouncy_hopper") if side > 0 else (m(12.6), 6.0, "bouncy_hopper"),
                (m(19.6), 13.6, "platform_boots"), (m(12.4), -1.4, "mirror_ball")], y)
    b.box([mid, y + 0.07, 11.5], [0.3, 0.06, 28.8], WHITE, collide=False)
    rig(b, "gs_twins", mid, y, 9.0)


def nobody_room(b: ArenaArea) -> None:
    """Dressing room three.  The furniture is boxes, drawn on."""
    y = D1
    bands(b, NOBODY, D1, C1, [(D1 + 3.0, "#8a7a5a"), (99.0, "#d8c89a")])
    ceiling(b, NOBODY, C1, "#e0d0a0", "#a89060", "x", 7.3, 0.4)
    ly = Layer(b, D1)
    for i, (x0, x1, z0, z1) in enumerate(((112.0, 124.0, 32.0, 40.0), (124.0, 134.0, 34.0, 46.0), (134.0, 146.0, 30.0, 40.0), (114.0, 124.0, 42.0, 52.0), (130.0, 144.0, 46.0, 54.0))):
        ly.lay(rect(x0, x1, z0, z1), y + 0.04 + 0.012 * i, (CARD, "#b8905a", "#d0a870")[i % 3], collide=False, decal="gs_card")
    covering(b, NOBODY, y, "#9a8a6a")

    def carton(x, z, w, h, d, yy=0.0, t="", facing=0):
        b.box([x, y + yy + h / 2.0, z], [w, h, d], CARD, r=[0.0, facing * math.pi / 2.0, 0.0], decal=sign_decal(t, CARD, "#4a2612", w / h) if t else "gs_card")
    carton(141.0, 31.0, 9.0, 1.8, 5.6, t="BED")
    carton(144.6, 31.0, 1.8, 1.2, 4.4, 1.8)
    carton(114.0, 29.4, 6.0, 3.0, 3.0, t="DESK")
    carton(114.0, 28.0, 4.4, 4.6, 0.6, 3.0, t="MIRROR (USE IMAGINATION)")
    carton(114.0, 33.6, 2.4, 1.6, 2.4, t="SEAT")
    carton(148.4, 47.0, 6.0, 8.0, 3.6, t="WARDROBE", facing=3)
    carton(148.6, 47.0, 4.0, 2.4, 3.0, 8.0)
    carton(126.0, 54.0, 7.0, 3.2, 3.0, t="GRAND PIANO", facing=2)
    for x, z, s in ((110.4, 53.4, 3.6), (114.4, 54.0, 2.8), (111.0, 49.6, 3.0), (136.6, 54.2, 2.6), (128.0, 28.8, 3.0), (131.6, 28.6, 2.4), (129.6, 28.8, 2.0)):
        carton(x, z, s, s, s, 3.0 if x == 129.6 else 0.0)
    sign(b, 130.0, 26.4, 27.0 + PAINT, 15.0, 2.0, "TOMORROW'S STAR (CHECK BACK)", "z+", CARD, BLACK, depth=0.2)
    rig(b, "gs_drip", 128.0, C1, 42.0, floor=y + 1.9)
    rig(b, "gs_bulb", 121.0, C1, 40.0)
    rig(b, "gs_hopeful", 118.4, y, 36.6, yaw=2.6)
    put(b, [(128.0, 42.0, "washtub"), (123.0, 50.0, "suitcase"), (146.6, 38.0, "contestant_cutout", 3), (138.0, 42.0, "card_rocket"), (110.6, 32.0, "foam_rock"), (117.0, 47.6, "umbrella_stand"), (133.6, 40.0, "milk_pail"), (142.0, 52.4, "apple_basket"),
            (149.0, 41.4, "bin")], y)


# ================================================================ the sun deck
def sundeck(b: ArenaArea) -> None:
    """The roof with the best evening in town: a paddling pool, a bar with a
    straw hat on, loungers, and the backs of six enormous letters."""
    y = D1
    x0, x1, z0, z1 = SUNDECK
    ly = Layer(b, D1)
    pool = rect(116.0, 138.0, 64.0, 76.0)
    ly.lay(rect(118.0, 136.0, 66.0, 74.0), y + 0.5, "#2ab8d8", studs=True)
    ly.lay(pool, y + 1.6, WHITE, studs=True)
    ly.lay(rect(114.6, 139.4, 62.6, 77.4), y + 0.8, AQUA, studs=True)
    for i in range(10):
        ly.lay(rect(EW + i * 9.5, EW + (i + 1) * 9.5 if i < 9 else x1, z0, z1), y + 0.1, ("#e8804a", "#f0a060")[i % 2], studs=True)
    b.box([127.0, y + 1.2, 70.0], [18.0, 0.1, 8.0], "#5ae0f4", collide=False, material="glass", alpha=0.6)
    rig(b, "gs_ripples", 127.0, y + 1.26, 70.0, area_rect=[118.0, 136.0, 66.0, 74.0], colour="#9af0ff", soft=1)
    rig(b, "gs_bathers", 127.0, y, 70.0, lounge_xz=[[100.0, 66.0], [100.0, 72.4]], float_p=(124.0, y + 1.25, 70.0), bar_p=(145.6, y + 0.1, 60.8))
    # the parapet, and the letters standing on it
    rail(b, "x", z1 - 0.6, EW + 0.2, x1, y, CREAM, h=3.0, t=1.2)
    rail(b, "z", x1 - 0.6, z0, z1 - 1.2, y, CREAM, h=3.0, t=1.2)
    for i, ch in enumerate("STUDIO5"):
        x = 65.0 + i * 12.6 + (3.0 if ch == "5" else 0.0)
        b.box([x, y + 3.0 + 4.0, z1 - 0.6], [8.4, 8.0, 1.0], ORANGE)
        flat(b, x, y + 7.0, z1 - 0.1, 7.6, 7.2, ORANGE, sign_decal(ch, ORANGE, "#fff4c8", 1.05), "z+", depth=0.16, collide=False)
        bulbs(b, (x - 3.8, y + 10.8, z1 + 0.14), (x + 3.8, y + 10.8, z1 + 0.14), 1.1)
        bulbs(b, (x - 3.8, y + 3.3, z1 + 0.14), (x + 3.8, y + 3.3, z1 + 0.14), 1.1)
        for dx in (-2.8, 2.8):
            b.box([x + dx, y + 5.0, z1 - 1.6], [0.4, 5.0, 1.0], STEEL)
    # loungers and parasols
    for x, z in ((100.0, 66.0), (100.0, 72.4), (108.0, 66.0), (108.0, 72.4)):
        stamp(b, [B(0.0, 0.0, 0.0, 2.6, 0.9, 7.0, WHITE), B(0.0, 0.9, 0.8, 2.4, 0.3, 5.2, TANGERINE), B(0.0, 0.9, -2.6, 2.4, 1.8, 1.4, TANGERINE)], x, z, y + 0.1, 1)
    for x, z, c in ((93.0, 69.2, RED), (76.0, 70.0, TEAL), (112.0, 60.6, MAGENTA)):
        stamp(b, [C(0.0, 0.0, 0.0, 2.0, 0.4, 2.0, STEEL), C(0.0, 0.4, 0.0, 0.3, 8.4, 0.3, WHITE), K(0.0, 8.2, 0.0, 9.6, 1.8, 9.6, c, ghost=True), C(0.0, 7.9, 0.0, 9.6, 0.3, 9.6, WHITE)], x, z, y + 0.1)
    for dx, dz, q in ((-3.6, 0.0, 1), (3.6, 0.0, 3)):
        stamp(b, shell_chair(TEAL), 76.0 + dx, 70.0 + dz, y + 0.1, q)
    # the straw bar
    stamp(b, [B(0.0, 0.0, 0.0, 9.0, 3.2, 2.2, "#b07a40"), B(0.0, 3.2, 0.2, 9.6, 0.3, 3.0, SAND), B(-4.4, 0.0, -1.8, 0.5, 8.6, 0.5, "#b07a40"), B(4.4, 0.0, -1.8, 0.5, 8.6, 0.5, "#b07a40"),
              B(-4.4, 3.5, 0.8, 0.5, 5.1, 0.5, "#b07a40"), B(4.4, 3.5, 0.8, 0.5, 5.1, 0.5, "#b07a40"), B(0.0, 8.6, -0.4, 11.4, 0.7, 6.4, "#e8c060", dec="straw", wrap=True),
              B(0.0, 9.3, -0.4, 8.0, 0.7, 4.4, "#d8b050", dec="straw", wrap=True), B(0.0, 10.0, -0.4, 4.4, 0.7, 2.4, "#e8c060", dec="straw", wrap=True)], 145.0, 63.4, y + 0.1, 0)
    # the wall behind it: stripes from the corner, a sun going down
    for k, c in enumerate(("#d8481c", ORANGE, GOLD, CREAM, TEAL)):
        for lo, hi in ((56.2, 61.2), (74.8, 79.2), (92.8, 98.2), (107.8, 115.2), (122.8, 133.2), (140.8, 151.4)):
            on_wall(b, "x", 57.0, 1, (lo + hi) / 2.0, D1 + 5.0 + k * 1.1, hi - lo, 1.0, c, lift=0.0)
    put(b, [(70.0, 60.4, "prize_palm"), (88.0, 60.4, "prize_palm"), (59.0, 80.0, "prize_palm"), (148.6, 80.0, "prize_palm"), (76.0, 74.6, "beach_ball"), (118.0, 79.4, "lifebuoy", 2), (141.2, 73.0, "rubber_duck", 3), (142.0, 63.6, "pineapple_bucket", 0, 3.5),
            (147.6, 63.6, "cocktail_orb", 0, 3.5), (96.0, 79.4, "lawn_flamingo"), (82.0, 79.6, "lawn_flamingo"), (104.0, 78.6, "bouncy_hopper"), (62.0, 62.0, "bean_bag"), (133.0, 59.6, "directors_chair", 0),
            (148.6, 70.0, "washtub"), (90.0, 76.0, "radio", 2), (66.0, 78.6, "satellite_model", 2)], y + 0.1)


# ================================================================ the cable ducts
def ducts(b: ArenaArea) -> None:
    """Under everything: four tunnels as high as the rooms, each its own
    colour of cable, meeting under the stage."""
    y = UB
    tunnels = [("z", rect(-76.0, -66.0, -97.6, 69.6), (ORANGE, GOLD, RED), "THE MOON", "PLAZA"), ("x", rect(-65.6, 89.6, -34.0, -24.0), (MAGENTA, PINK, PURPLE), "", ""),
               ("z", rect(90.0, 100.0, -83.6, 87.6), (TEAL, AQUA, "#5ab4f0"), "WAREHOUSE", "CAR PARK"), ("x", rect(-65.6, 89.6, 60.0, 70.0), (LIME, YELLOW, GOLD), "", "")]
    for axis, (x0, x1, z0, z1), cols, _, _ in tunnels:
        lo, hi = (z0, z1) if axis == "z" else (x0, x1)
        a, c = (x0, x1) if axis == "z" else (z0, z1)
        n = max(1, int(round((hi - lo) / 15.0)))
        # a painted path, lamps, ribs
        for k in range(n):
            u0, u1 = lo + (hi - lo) * k / n, lo + (hi - lo) * (k + 1) / n
            mid = (a + c) / 2.0
            um = (u0 + u1) / 2.0
            if axis == "z":
                covering(b, rect(mid - 2.0, mid + 2.0, u0, u1), y, cols[k % 2])
                lightbar(b, mid, UC, um, 3.4, 5.0, "#fff0c8")
            else:
                covering(b, rect(u0, u1, mid - 2.0, mid + 2.0), y, cols[k % 2])
                lightbar(b, um, UC, mid, 5.0, 3.4, "#fff0c8")
        # the ribs and the cables on the walls, wherever there is a wall
        for side, facing in ((a, 1), (c, -1)):
            gaps = _openings(axis, side, facing)
            runs, u = [], lo
            for g0, g1 in sorted(gaps):
                if g0 > u + 0.5:
                    runs.append((u, min(hi, g0)))
                u = max(u, g1)
            if u < hi - 0.5:
                runs.append((u, hi))
            for r0, r1 in runs:
                if r1 - r0 < 1.0:
                    continue
                for k, col in enumerate(cols + cols[:2]):
                    on_wall(b, axis, side, facing, (r0 + r1) / 2.0, UB + 7.4 + k * 0.62, r1 - r0, 0.42, col, lift=0.0, thick=0.42)
                on_wall(b, axis, side, facing, (r0 + r1) / 2.0, UB + 1.0, r1 - r0, 2.0, "#4a3a7a", lift=0.0, thick=0.1)
                m = int((r1 - r0) // 13.0)
                for k in range(m + 1):
                    u = r0 + 0.5 + (r1 - r0 - 1.0) * (k / m if m else 0.5)
                    at = side + facing * 0.45
                    p, s = ([at, (UB + UC) / 2.0, u], [0.9, UC - UB, 1.0]) if axis == "z" else ([u, (UB + UC) / 2.0, at], [1.0, UC - UB, 0.9])
                    b.box(p, s, "#8a7ab8")
    # pulses running along the cables, fans in the ends of things
    rig(b, "gs_pulses", 0.0, y + 8.0, 0.0, runs=[
        [b.at(-75.4, y + 7.4, -96.0), b.at(-75.4, y + 7.4, 68.0), YELLOW], [b.at(-66.6, y + 8.6, 58.0), b.at(-66.6, y + 8.6, -22.0), WHITE],
        [b.at(-64.0, y + 8.0, -24.6), b.at(88.0, y + 8.0, -24.6), WHITE], [b.at(90.6, y + 7.4, 86.0), b.at(90.6, y + 7.4, 72.0), YELLOW],
        [b.at(99.4, y + 8.6, -82.0), b.at(99.4, y + 8.6, 86.0), WHITE], [b.at(88.0, y + 7.4, 60.6), b.at(36.0, y + 7.4, 60.6), WHITE], [b.at(-22.0, y + 8.0, 69.4), b.at(-64.0, y + 8.0, 69.4), WHITE]])
    for x, z, yaw in ((-71.0, 69.6, math.pi), (99.9, -29.0, -math.pi / 2.0), (60.0, 60.1, 0.0)):
        rig(b, "gs_fan", x, y + 5.8, z, yaw=yaw, r=2.6, grille=1)
    # which way is what
    boards = [(-76.0, -29.0, "x+", "MOON  /  FOYER", ORANGE), (100.0, -20.0, "x-", "CAR PARK", TEAL), (100.0, -38.0, "x-", "WAREHOUSE", TEAL), (100.0, 65.0, "x-", "THE LOT", TEAL),
              (-76.0, 65.0, "x+", "MOON", ORANGE), (40.0, 70.0, "z-", "PLAZA", "#7a9a1e"), (24.6, 70.0, "z-", "OLD WHEELS", "#7a9a1e")]
    for x, z, facing, t, c in boards:
        flat(b, x, y + 5.0, z, 6.0, 1.5, c, sign_decal(t, c, WHITE, 4.0), facing, depth=0.3, collide=False)
    put(b, [(-74.0, -86.0, "foam_rock"), (-68.0, -60.0, "coiled_hose"), (-74.2, -46.0, "toolbox"), (-68.2, -8.0, "film_cans"), (-74.0, 8.0, "bin"), (-68.0, 22.0, "fuel_can"), (-74.0, 36.0, "paint_can"), (-68.0, 50.0, "step_ladder", 1),
            (-52.0, -25.8, "coiled_hose"), (-40.0, -32.4, "toolbox"), (34.0, -32.2, "fire_extinguisher"), (52.0, -26.0, "ball_bag"), (66.0, -32.2, "spare_tyre"), (80.0, -26.0, "contestant_cutout", 1), (98.0, -60.0, "coiled_hose"), (92.0, -72.0, "bin"),
            (98.2, -44.0, "gas_pump", 3), (92.0, -6.0, "traffic_cone"), (98.0, 8.0, "mystery_box"), (92.0, 24.0, "box_pallet"), (98.0, 38.0, "oxygen_tank"), (92.2, 52.0, "toolbox"), (98.0, 80.0, "traffic_cone"), (70.0, 68.2, "film_cans"), (54.0, 62.0, "bean_bag"),
            (-54.0, 62.0, "coiled_hose"), (-60.0, 68.0, "paint_can"), (-28.0, 62.0, "bin")], y)


def _openings(axis: str, side: float, facing: int):
    """Where another duct runs through this side of one."""
    out = []
    for x0, x1, z0, z1 in DUCTS:
        if axis == "z":
            if x0 < side - facing * 0.5 < x1:
                out.append((z0, z1))
        elif z0 < side - facing * 0.5 < z1:
            out.append((x0, x1))
    return out


def under_stage(b: ArenaArea) -> None:
    """The trap room: the ram that lifts the star of the show, the winches,
    and chinks of the show itself coming down through the boards."""
    y = UB
    for i in range(6):
        covering(b, rect(-24.0 + 8.0 * i, -16.0 + 8.0 * i, -50.0, -34.2), y, ("#a8541e", "#b8642a")[i % 2], "planks")
    for i in range(7):
        x = -22.0 + i * 7.3
        b.box([x, UC - 0.35, -42.0], [0.8, 0.7, 16.0], WALNUT)
        b.box([x + 3.6, UC - 0.03, -42.0], [0.2, 0.06, 13.0], ("#ffd84a", "#ff8ac8", "#ffd84a")[i % 3], collide=False, material="neon")
    b.cyl([-6.0, y + 0.3, -42.0], [7.4, 0.6, 7.4], DARK)
    rig(b, "gs_ram", -6.0, y + 0.6, -42.0, top=UC - 2.4)
    for x in (12.0, 18.0):
        stamp(b, [B(0.0, 0.0, 0.0, 4.4, 0.6, 3.6, STEEL), B(-1.8, 0.6, 0.0, 0.4, 3.0, 2.0, ORANGE), B(1.8, 0.6, 0.0, 0.4, 3.0, 2.0, ORANGE)], x, -47.0, y)
    rig(b, "gs_winch", 12.0, y + 2.4, -47.0, top=UC, w=3.2)
    rig(b, "gs_winch", 18.0, y + 2.4, -47.0, top=UC, w=3.2, seed=1)
    for x in (-23.4, 23.4):
        b.box([x, (UB + UC) / 2.0, -34.6], [1.2, UC - UB, 1.2], "#8a7ab8")
    sign(b, 0.0, y + 9.4, -50.0, 14.0, 1.8, "STAGE (UNDER)", "z+", MAGENTA, WHITE, depth=0.3)
    put(b, [(-20.0, -47.0, "prop_crown"), (-20.6, -40.0, "treasure_chest", 1), (-14.6, -47.8, "stage_lantern"), (4.0, -47.4, "contestant_podium"), (22.0, -39.6, "mystery_box"), (6.0, -38.0, "dress_form"), (21.6, -36.6, "luggage_set", 3), (-16.0, -36.8, "big_buzzer")], y)
    # the stair up behind the stage
    for k, c in enumerate((MAGENTA, PINK, PURPLE)):
        on_wall(b, "x", -56.0, 1, -23.0, y + 4.0 + k * 0.7, 5.8, 0.6, c, lift=0.0)


def old_wheels(b: ArenaArea) -> None:
    """Where Wheels go: the ones from other years, and the one nobody will
    talk about."""
    y = UB
    for area in (rect(-20.0, 20.0, 54.0, 60.0), rect(-20.0, 20.0, 70.0, 82.0)):
        covering(b, area, y, "#4a3a2a")
    wheels = [(-13.0, 80.9, "z-", 10.4), (0.0, 81.0, "z-", 10.8), (13.0, 80.9, "z-", 10.0), (-12.0, 54.9, "z+", 9.6), (9.0, 54.9, "z+", 10.2)]
    for x, z, facing, d in wheels:
        s = -1.0 if facing == "z-" else 1.0
        b.add("disc", [x, y + d / 2.0 + 0.1, z], [d, d, 0.7], WHITE, r=[0.0, 0.0 if s > 0 else math.pi, 0.0], decal="gs_oldwheel")
        b.cyl([x, y + d / 2.0 + 0.1, z + s * 0.5], [1.6, 0.5, 1.6], GOLD, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        slab(b, rect(x - d * 0.36, x + d * 0.36, min(z - s * 0.9, z + s * 0.2), max(z - s * 0.9, z + s * 0.2)), y + d * 0.86, d * 0.86, "#3a2a4a")
    lightbar(b, -10.0, UC, 76.0, 5.0, 1.4, "#ffd8a0")
    lightbar(b, 10.0, UC, 76.0, 5.0, 1.4, "#ffd8a0")
    rig(b, "gs_restless", 13.0, y + 5.1, 80.4, r=5.0)
    put(b, [(-18.0, 72.4, "box_pallet"), (18.0, 72.6, "contestant_podium", 3), (-6.6, 78.4, "giant_cheque", 2), (6.8, 78.6, "applause_sign", 2), (-18.4, 56.6, "studio_gong", 1), (18.0, 57.0, "clapperboard", 3), (-1.6, 56.0, "cue_cards", 0)], y)


def the_booth(b: ArenaArea) -> None:
    """The sound-proof booth from the first series.  The question was put in
    1974.  They are still thinking about it."""
    y = UB
    x0, x1, z0, z1 = rect(-44.0, -32.0, 70.0, 82.0)
    covering(b, rect(x0, x1, z0, z1), y, "#8a2a5a")
    stamp(b, [B(0.0, 0.0, 0.0, 9.0, 0.6, 7.6, ORANGE), B(-4.2, 0.6, 0.0, 0.6, 9.0, 7.6, ORANGE), B(4.2, 0.6, 0.0, 0.6, 9.0, 7.6, ORANGE), B(0.0, 0.6, -3.6, 7.8, 9.0, 0.4, GOLD, dec="gs_foam"),
              B(0.0, 0.6, 3.6, 7.8, 9.0, 0.2, "#d8f4ff", m="glass", a=0.3), B(0.0, 9.6, 0.0, 9.0, 0.8, 7.6, ORANGE)], -38.0, 77.8, y, 2)
    b.box([-38.0, y + 9.56, 77.8], [3.0, 0.1, 1.4], "#fff0c0", collide=False, material="neon")
    rig(b, "gs_lasting", -38.0, y + 0.6, 78.2, yaw=math.pi)
    b.box([-38.0, y + 11.0, 74.1], [9.0, 1.4, 0.3], BLACK, collide=False)
    flat(b, -38.0, y + 11.0, 73.95, 8.6, 1.2, BLACK, sign_decal("ROUND 1 -- SINCE 1974", BLACK, "#ff5a3a", 7.0), "z-", depth=0.06, collide=False)
    lightbar(b, -38.0, UC, 72.0, 4.0, 1.0, "#ffb0d0")
    put(b, [(-42.6, 71.6, "teacups"), (-33.6, 71.6, "encyclopaedias", 2)], y)


def furnish(b: ArenaArea, rng: random.Random) -> None:
    bar(b)
    green_room(b)
    costumes(b)
    rehearsal(b)
    control(b)
    makeup(b)
    hall(b)
    goat_room(b)
    twins_room(b)
    nobody_room(b)
    sundeck(b)
    ducts(b)
    under_stage(b)
    old_wheels(b)
    the_booth(b)
