"""Prize Studio 5's grounds: the front with its name in lights, the forecourt,
the plaza, the car park and the transmitter on its hill -- and the backlot,
where the sky is painted: a mountain of foam, a boot, a pool of custard, and
the trailers of the goats.
"""
from __future__ import annotations

import math
import random

from ..kit import ArenaArea, backdrop, carve, flight, letters, plate, rect, room_walls, sign_decal, slab
from . import furniture as fx
from .catalogue import B, C, K, M, R, S, stamp
from .gameshow_plan import (
    AQUA, BLACK, BROWN, CARD, CHOC, CHROME, CREAM, CUSTARD, D1, DARK, EW, FS, GOLD, GRASS, HX, HZ, LEAF, LIME, MAGENTA, ORANGE, PINK, PLAZA,
    PLAZA_Y, PLUM, PLY, PURPLE, RED, SAND, SKY, STEEL, SUNSET, TANGERINE, TEAL, TOP1, TOP2, WALNUT, WELLS, WHITE, YELLOW, bullseye, grown,
    on_wall, stripes, sunburst)
from .gameshow_rooms import bulb_frame, bulbs, ledges, put, screen, sign, stair_rail
from .grounds import Surfaces, flat, rail, rig, skirt_ring, tiers
from .rooms import PAINT


def motor(b, x: float, z: float, along: str, colour: str, roof: str = "", y: float = 0.0, taxi: bool = False) -> None:
    """A motor car of 1974: long, square and very pleased with itself."""
    def box(cx, cy, cz, sx, sy, sz, c, **kw):
        if along == "x":
            b.box([x + cx, y + cy, z + cz], [sx, sy, sz], c, **kw)
        else:
            b.box([x + cz, y + cy, z + cx], [sz, sy, sx], c, **kw)
    box(0.0, 1.95, 0.0, 13.0, 1.9, 5.4, colour, material="metal")
    box(-0.6, 3.55, 0.0, 6.4, 1.5, 4.8, "#2a3444", material="metal")
    box(-0.6, 4.45, 0.0, 6.0, 0.3, 4.6, roof or colour, material="metal")
    for s in (-1, 1):
        box(0.0, 2.2, s * 2.73, 12.6, 0.3, 0.08, CHROME, collide=False, material="metal")
        for e in (-1, 1):
            p = [x + e * 4.2, y + 1.0, z + s * 2.35] if along == "x" else [x + s * 2.35, y + 1.0, z + e * 4.2]
            b.cyl(p, [2.0, 0.9, 2.0], BLACK, r=[math.pi / 2.0, 0.0, 0.0] if along == "x" else [0.0, 0.0, math.pi / 2.0], collide=False)
        box(6.52, 2.1, s * 1.8, 0.1, 0.7, 1.1, "#fff4c8", collide=False, material="neon")
        box(-6.52, 2.1, s * 1.8, 0.1, 0.6, 1.1, "#ff4a3a", collide=False, material="neon")
    box(6.6, 1.3, 0.0, 0.3, 0.5, 5.6, CHROME, collide=False, material="metal")
    if taxi:
        box(-0.6, 4.9, 0.0, 1.0, 0.6, 2.4, YELLOW, material="neon")


def palm(b, x: float, z: float, y: float, h: float, pot: str = "") -> None:
    if pot:
        b.cyl([x, y + 1.0, z], [4.4, 2.0, 4.4], pot)
        b.cyl([x, y + 2.04, z], [3.8, 0.1, 3.8], "#4a3020", collide=False)
    b.box([x, y + h / 2.0, z], [1.1, h, 1.1], "#a07848")
    for k in range(int(h // 3)):
        b.box([x, y + 2.6 + k * 2.6, z], [1.4, 0.3, 1.4], "#7a5430")
    for k in range(8):
        a = k * math.tau / 8.0 + x * 0.3
        b.box([x + math.cos(a) * 3.0, y + h + 0.4 - (k % 2) * 0.5, z + math.sin(a) * 3.0], [5.8, 0.24, 1.4], (LEAF, "#6ad25a")[k % 2],
              r=[0.0, -a, -0.3 - 0.14 * (k % 2)], collide=False)


def tree(b, x: float, z: float, y: float = 0.0, s: float = 1.0, leaf: str = "#3fae44") -> None:
    b.box([x, y + 4.0 * s, z], [1.6 * s, 8.0 * s, 1.6 * s], WALNUT)
    b.box([x, y + 10.0 * s, z], [8.0 * s, 5.0 * s, 8.0 * s], leaf, collide=False)
    b.box([x, y + 13.4 * s, z], [5.0 * s, 2.4 * s, 5.0 * s], "#6ad25a", collide=False)


# ================================================================ the edges
def edges(b: ArenaArea, rng: random.Random) -> None:
    """A wall painted with a sunset round three sides, a city beyond it; and
    down the backlot a sky somebody has not quite finished."""
    m = b.margin
    outer = rect(-HX - m, HX + m, -HZ - m, HZ + m)
    y = 0.0
    for top, c in ((3.0, BROWN), (6.4, SUNSET[5]), (9.8, SUNSET[4]), (13.0, SUNSET[3]), (16.0, SUNSET[2]), (19.0, SUNSET[1]), (21.6, SUNSET[0])):
        room_walls(b, outer, m, y, top, c, sides=("x+", "z+"))
        y = top
    # the painted sky: down the west side and along the north
    y = 0.0
    for top, c in ((5.0, "#58b045"), (11.0, "#d8f2ff"), (17.0, "#b4e4ff"), (24.0, "#8ad2fc"), (32.0, "#62bef6")):
        slab(b, rect(-HX - m, -HX, -HZ - m, HZ + m), top, top - y, c)
        slab(b, rect(-HX, HX, -HZ - m, -HZ), top, top - y, c)
        y = top
    # its hills and its clouds, flat as paint, and a bit nobody got round to
    for z, r in ((-120.0, 17.0), (-96.0, 13.0), (-60.0, 19.0), (-30.0, 12.0), (0.0, 16.0), (40.0, 18.0), (66.0, 12.0)):
        b.cyl([-HX + 0.06, 1.5, z], [2.0 * r, 0.3, 2.0 * r], ("#4aa83c", "#3f9a34")[int(abs(z)) % 2], r=[0.0, 0.0, math.pi / 2.0], collide=False)
    for z, yy, d in ((-104.0, 24.0, 18.0), (-72.0, 19.0, 13.0), (-44.0, 26.0, 20.0), (-12.0, 20.6, 14.0), (54.0, 24.0, 16.0), (72.0, 18.6, 11.0)):
        b.add("skycloud", [-HX + 0.3, yy, z], [d, d * 0.55, 0.6], WHITE, r=[0.0, math.pi / 2.0, 0.0], collide=False)
    for x, yy, d in ((-140.0, 23.0, 16.0), (-108.0, 19.0, 12.0), (-70.0, 25.0, 18.0), (10.0, 24.0, 18.0), (96.0, 22.0, 16.0)):
        b.add("skycloud", [x, yy, -HZ + 0.3], [d, d * 0.55, 0.6], WHITE, collide=False)
    for z, yy, w, h in ((24.0, 26.0, 15.0, 12.0), (18.0, 17.0, 8.0, 6.0)):
        b.box([-HX + 0.08, yy, z], [0.16, h, w], "#efe2c4", collide=False)
        b.box([-HX + 0.18, yy, z], [0.06, 0.3, w], PLY, collide=False)
    rig(b, "gs_skypainter", -HX + 5.0, 0.0, 24.0, yaw=-math.pi / 2.0, top=20.0)
    # the city beyond, and the ground it stands on
    backdrop(b, "city", 0.0, rng, ["#5a2f86", "#7a3a92", "#8e4a8e", "#6a3a9a"], sides=("x+", "z+", "z-"), depth=90.0)
    skirt_ring(b, "#5a3f7a", reach=260.0)


# ================================================================ the outside of the building
def outside(b: ArenaArea) -> None:
    """Stripes round the building, the canopy, the name, the great round 5."""
    fz = FS + 1.2                                             # the front's own face
    band = (BROWN, "#d8481c", ORANGE, TANGERINE, GOLD)
    # the front: ribs between the tall windows, a brown foot, the name
    for x in (-54.0, -40.0, -24.0, -8.0, 8.0, 24.0, 40.0, 54.0):
        b.box([x, 16.0, fz + 0.5], [1.8, 32.0, 1.0], ORANGE)
        b.box([x, 16.0, fz + 1.06], [0.9, 31.0, 0.12], GOLD, collide=False)
    b.box([0.0, 30.4, fz + 0.4], [108.0, 2.6, 0.79], "#d8481c")
    # the canopy
    slab(b, rect(-25.0, 25.0, fz, fz + 11.0), 14.2, 1.6, "#d8481c")
    slab(b, rect(-24.0, 24.0, fz, fz + 10.0), 14.7, 0.5, GOLD)
    b.box([0.0, 12.55, fz + 5.5], [48.6, 0.1, 10.4], "#fff0c0", collide=False, material="neon")
    for x in (-23.6, -8.0, 8.0, 23.6):
        slab(b, rect(x - 0.7, x + 0.7, fz + 9.3, fz + 10.7), 12.6, 12.6, GOLD)
    for x0, x1 in ((-24.6, 24.6),):
        bulbs(b, (x0, 13.9, fz + 11.12), (x1, 13.9, fz + 11.12), 1.3)
        bulbs(b, (x0, 12.9, fz + 11.12), (x1, 12.9, fz + 11.12), 1.3, "#ffd84a")
    for s in (-1.0, 1.0):
        bulbs(b, (s * 25.12, 13.4, fz + 10.6), (s * 25.12, 13.4, fz + 0.8), 1.3)
    letters(b, 0.0, 17.5, fz + 10.2, "PRIZE STUDIO 5", 5.2, "#d8481c", "#fff4c8", facing="z+", depth=0.8, pitch=3.5)
    for x in (-22.0, -7.0, 7.0, 22.0):
        b.box([x, 16.6, fz + 9.7], [0.4, 3.8, 0.6], STEEL)
    # the great 5 over the roof
    cy = 45.0
    for s in (-1.0, 1.0):
        b.box([s * 6.0, 34.6, 60.0], [1.2, 5.2, 1.2], STEEL)
        b.box([s * 6.0, 34.6, 57.4], [0.8, 5.2, 0.8], STEEL)
    for k, (r, c) in enumerate(((12.4, BROWN), (11.2, "#d8481c"), (9.6, ORANGE), (8.0, GOLD), (6.4, CREAM))):
        b.cyl([0.0, cy, 60.0 + 0.1 * k], [2.0 * r, 1.4 + 0.2 * k, 2.0 * r], c, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    flat(b, 0.0, cy, 61.2, 8.6, 8.6, CREAM, sign_decal("5", CREAM, "#c8381a", 1.0), "z+", depth=0.24, collide=False)
    flat(b, 0.0, cy, 59.3, 8.6, 8.6, BROWN, sign_decal("5", BROWN, YELLOW, 1.0), "z-", depth=0.24, collide=False)
    rig(b, "gs_ring", 0.0, cy, 61.0, r=11.8, n=40)
    # stripes along the west side and round the corner; along the front of the wings
    stripes(b, "z", -92.0, -1, [(83.0, 14.6), (38.4, 14.6), (38.4, 29.0), (-49.0, 29.0)], band, 1.0, lift=0.0, thick=0.12)
    stripes(b, "x", fz, 1, [(-91.8, 14.6), (-57.0, 14.6)], band, 1.0, lift=0.0, thick=0.12)
    stripes(b, "x", fz, 1, [(57.0, 13.2), (151.0, 13.2)], band, 0.8, lift=0.0, thick=0.12)
    bullseye(b, -92.0, 36.0, -90.0, "x-", (3.6, 2.8, 2.0), (ORANGE, GOLD, CREAM), lift=0.0)
    for z in (-116.0, -100.0, -84.0, -68.0):
        bullseye(b, -92.0, 24.0, z, "x-", (6.6, 5.4, 4.2, 3.0, 1.8), (BROWN, "#d8481c", ORANGE, GOLD, CREAM), lift=0.0, step=0.1)
    for lo, hi in ((-131.0, -74.0), (-59.0, -51.0)):
        for k, c in enumerate(band):
            on_wall(b, "z", -92.0, -1, (lo + hi) / 2.0, 14.0 + k, hi - lo, 0.96, c, lift=0.0, thick=0.12)
    # what is on the roofs
    for x, z, w, d, h, c in ((-74.0, -30.0, 9.0, 7.0, 4.0, STEEL), (-74.0, 26.0, 7.0, 10.0, 3.4, STEEL), (76.0, -20.0, 10.0, 8.0, 4.0, STEEL), (124.0, 6.0, 8.0, 12.0, 3.6, STEEL),
                             (90.0, -100.0, 14.0, 9.0, 4.4, STEEL), (124.0, -70.0, 9.0, 9.0, 3.6, STEEL)):
        b.box([x, TOP1 + h / 2.0, z], [w, h, d], c)
        b.box([x, TOP1 + h + 0.2, z], [w + 0.6, 0.4, d + 0.6], DARK)
    for x, z, w, d in ((0.0, -20.0, 30.0, 10.0), (-30.0, -92.0, 22.0, 12.0), (20.0, -104.0, 22.0, 12.0)):
        b.box([x, TOP2 + 1.0, z], [w, 2.0, d], "#ffd98a")
        b.box([x, TOP2 + 2.1, z], [w - 1.0, 0.2, d - 1.0], "#fff0c0", material="neon")
    for x0, x1, z0, z1, top in ((-92.0, -56.0, -50.0, 84.0, TOP1), (-92.0, 56.0, -132.0, -50.0, TOP2), (56.0, 152.0, -132.0, 57.0, TOP1)):
        for axis, at, lo, hi in (("x", z0 + 0.4, x0, x1), ("x", z1 - 0.4, x0, x1), ("z", x0 + 0.4, z0 + 0.8, z1 - 0.8), ("z", x1 - 0.4, z0 + 0.8, z1 - 0.8)):
            if axis == "x":
                b.box([(lo + hi) / 2.0, top + 0.6, at], [hi - lo, 1.2, 0.8], "#d8481c")
            else:
                b.box([at, top + 0.6, (lo + hi) / 2.0], [0.8, 1.2, hi - lo], "#d8481c")
    for x, z, h in ((-60.0, -120.0, 18.0), (40.0, -120.0, 14.0)):
        b.cyl([x, TOP2 + h / 2.0, z], [0.8, h, 0.8], CHROME, material="metal")
        b.add("bowl", [x, TOP2 + h, z], [9.0, 3.0, 9.0], WHITE, collide=False)
        b.box([x, TOP2 + h + 0.6, z], [0.5, 3.0, 0.5], RED, collide=False)


# ================================================================ the forecourt
def forecourt(b: ArenaArea) -> None:
    s = Surfaces(b)
    for w in WELLS:
        s.reserve(w)
    s.reserve(PLAZA)
    fz = FS + 1.2
    # the carpet out of the doors, the pattern either side of it
    s.lay(rect(-5.0, 5.0, fz, 104.0), 0.34, RED, studs=True)
    s.lay(rect(-6.0, 6.0, fz, 104.0), 0.34, GOLD, studs=True)
    for k, c in enumerate((ORANGE, TANGERINE, GOLD, CREAM, TEAL)):
        s.lay(rect(-6.0 - 10.0 * (k + 1), 6.0 + 10.0 * (k + 1), fz, 88.0 + 3.2 * (k + 1)), 0.34, ("#e8803a", "#d8602a", "#f0a860", "#c84a2a", "#f4c48a")[k], studs=True)
    s.lay(rect(-56.0, 56.0, fz, 104.0), 0.34, "#c08ad0", studs=True)
    # the kerb round the plaza; then the drives
    s.lay(rect(-47.0, 47.0, 101.0, 137.0), 0.34, CREAM, studs=True)
    for i in range(7):
        s.lay(rect(60.0 + i * 7.6, 60.4 + i * 7.6, 118.0, 134.0), 0.2, WHITE)
    s.lay(rect(56.0, 108.0, fz, 138.0), 0.18, "#5a5478", studs=True)
    for i in range(6):
        s.lay(rect(-88.0 + i * 5.0, -85.4 + i * 5.0, 128.0, 128.5), 0.2, WHITE)
    s.lay(rect(-86.0, -56.0, fz, 138.0), 0.18, "#5a5478", studs=True)
    s.lay(rect(-122.0, -86.0, 95.0, 131.0), 0.34, "#c08ad0", studs=True)
    s.lay(rect(-158.0, -86.0, 86.0, 138.0), 0.18, "#7a6a9a", studs=True)
    for x0, x1, z in ((108.0, 158.0, 86.6),):
        s.lay(rect(x0, x1, fz, 89.6), 0.34, "#f0a860", studs=True)
    # ---- the plaza: steps down on every side, the fountain, benches
    px0, px1, pz0, pz1 = PLAZA
    y = PLAZA_Y
    steps = [("z", pz0, pz0 + 6.0, -20.0, 20.0), ("z", pz1, pz1 - 6.0, -12.0, 12.0), ("x", px0, px0 + 6.0, 112.0, 126.0), ("x", px1, px1 - 6.0, 112.0, 126.0)]
    for axis, near, far, lo, hi in steps:
        flight(b, axis, near, far, lo, hi, 0.34, y, (CREAM), fill=y, rise=0.95)
    from .grounds import Layer
    ly = Layer(b, y - 0.8)
    for r, c in ((9.0, "#f0a860"), (12.0, ORANGE), (15.0, "#f8d08a"), (18.0, "#d8602a")):
        ly.lay(rect(max(px0, -r * 1.5), min(px1, r * 1.5), 119.0 - r * 0.8, 119.0 + r * 0.8), y, c, studs=True)
    ly.lay(PLAZA, y, "#e8803a", studs=True)
    b.cyl([0.0, y + 0.8, 119.0], [20.0, 1.6, 20.0], TEAL)
    b.cyl([0.0, y + 1.64, 119.0], [18.4, 0.12, 18.4], "#7ae8f4", collide=False)
    b.cyl([0.0, y + 2.6, 119.0], [7.0, 2.0, 7.0], CREAM)
    b.cyl([0.0, y + 4.2, 119.0], [4.0, 1.4, 4.0], ORANGE)
    rig(b, "gs_fountain", 0.0, y + 4.9, 119.0, r=8.0, base=y + 1.7)
    for x, z in ((-30.0, 109.0), (30.0, 129.0), (-30.0, 129.0)):
        palm(b, x, z, y, 12.0, MAGENTA)
    for x, z, q in ((-16.0, 131.0, 2), (16.0, 131.0, 2), (-37.0, 109.6, 1), (37.0, 128.0, 3)):
        stamp(b, fx.bench(7.0, ORANGE, "#6a3a1c"), x, z, y, q)
    # the grotto's mouth
    for x in (25.75, 34.25):
        rail(b, "z", x, fz + 0.6, 103.6, 0.34, ORANGE, h=3.0, t=0.5, posts=GOLD, every=6.0)
    b.box([30.0, 11.0, 86.4], [10.4, 2.6, 0.6], TEAL)
    sign(b, 30.0, 11.0, 86.7, 10.0, 2.0, "TO THE UNDERNEATH", "z+", TEAL, WHITE, depth=0.16)
    for x in (25.2, 34.8):
        b.box([x, 6.4, 86.4], [0.6, 12.0, 0.6], GOLD)
    put(b, [(-9.0, 113.0, "lifebuoy", 0), (14.0, 112.0, "bean_bag"), (-20.0, 126.6, "bin"), (22.0, 111.0, "popcorn_maker", 2), (-24.0, 113.0, "birdbath"), (26.0, 122.0, "stanchion"), (-26.6, 121.0, "potted_plant"),
            (40.0, 109.0, "garden_gnome", 3), (-40.6, 131.0, "garden_gnome", 1), (12.6, 126.4, "beach_ball"), (-41.0, 106.4, "bouncy_hopper"), (18.0, 125.0, "luggage_set", 3), (41.0, 131.6, "mystery_box")], y)
    # ---- the queue, the man at the door, the sandwich boards
    ropes = []
    for i, z in enumerate((89.0, 93.0, 97.0)):
        for x in (-46.0, -38.0, -30.0, -22.0):
            put(b, [(x, z, "stanchion")], 0.34)
        ropes.append([[-46.0, z], [-22.0, z]])
    rig(b, "gs_queue", -34.0, 0.34, 93.0, spots_xz=[[-24.0, 91.0, 1.57], [-29.0, 91.2, 1.57], [-34.0, 90.8, 1.57], [-41.0, 91.0, 1.57], [-42.0, 95.0, -1.57], [-36.0, 95.2, -1.57], [-30.0, 94.8, -1.57], [-24.0, 99.0, 1.57], [-32.0, 99.2, 1.57]],
        ropes=[[b.at(a[0], 0.34, a[1]), b.at(c[0], 0.34, c[1])] for a, c in ropes], door_p=(9.0, 0.34, 96.0))
    put(b, [(20.0, 98.6, "applause_sign"), (-14.0, 99.0, "contestant_cutout"), (14.0, 100.0, "contestant_cutout"), (44.0, 90.0, "gumball_machine"), (47.6, 90.0, "gumball_machine"), (51.0, 90.0, "gumball_machine"),
            (52.0, 99.0, "mystery_box"), (40.6, 98.6, "floor_spot", 0), (-52.0, 88.0, "prize_palm"), (52.6, 95.0, "prize_palm"), (-49.6, 99.0, "floor_spot", 0), (22.0, 93.0, "menu_easel")], 0.34)
    # ---- the prize car on its turntable, under hoops of bulbs
    cx, cz = -104.0, 113.0
    b.cyl([cx, 1.44, cz], [26.0, 2.2, 26.0], PLUM)
    b.cyl([cx, 2.7, cz], [24.4, 0.32, 24.4], GOLD, material="metal")
    b.box([cx, 4.5, cz], [4.4, 3.0, 4.4], MAGENTA)
    for k, z in enumerate((cz - 8.0, cz, cz + 8.0)):
        for x in (cx - 14.6, cx + 14.6):
            slab(b, rect(x - 0.6, x + 0.6, z - 0.6, z + 0.6), 14.0, 14.0, (ORANGE, GOLD, ORANGE)[k])
        b.box([cx, 14.6, z], [30.4, 1.2, 1.2], (ORANGE, GOLD, ORANGE)[k])
        bulbs(b, (cx - 14.6, 14.0, z + 0.7), (cx + 14.6, 14.0, z + 0.7), 1.4)
    rig(b, "gs_car", cx, 2.9, cz, colour=MAGENTA, bow=1)
    sign(b, cx, 17.2, cz + 8.0, 24.0, 3.8, "WIN THIS CAR!*", "z+", RED, YELLOW, depth=0.8)
    sign(b, cx, 12.7, cz + 8.6, 12.0, 1.1, "*NOT THIS ONE", "z+", BROWN, CREAM, depth=0.2)
    b.box([cx, 13.6, cz + 8.55], [0.4, 0.9, 0.3], STEEL, collide=False)
    put(b, [(cx - 11.0, cz + 17.0, "giant_cheque"), (cx + 11.0, cz + 17.0, "star_trophy"), (cx - 17.4, cz, "stanchion"), (cx - 17.4, cz + 6.0, "stanchion"), (cx - 17.4, cz - 6.0, "stanchion"), (cx, cz - 17.0, "mystery_box")], 0.34)
    for x, z, c, r in ((-68.0, 92.0, "#58a8e8", ""), (-68.0, 100.0, LIME, WHITE), (-70.0, 134.0, "#f2c230", "")):
        motor(b, x, z, "x", c, r, y=0.18, taxi=c == "#f2c230")
    palm(b, -58.6, 112.0, 0.18, 13.0, TEAL)
    palm(b, -58.6, 126.0, 0.18, 12.0, TEAL)
    palm(b, -130.0, 92.0, 0.18, 12.0, TEAL)
    palm(b, -128.0, 134.0, 0.18, 13.0, TEAL)
    # the stop where a bus is always due
    stamp(b, [B(-5.0, 0.0, 0.0, 0.5, 8.6, 4.0, ORANGE), B(5.0, 0.0, 0.0, 0.5, 8.6, 4.0, ORANGE), B(0.0, 8.6, 0.0, 11.0, 0.5, 5.0, BROWN), B(0.0, 0.0, -1.8, 9.5, 8.6, 0.3, "#bfe8ff", m="glass", a=0.5),
              B(0.0, 0.0, -0.8, 8.0, 1.6, 1.6, CREAM)], -146.0, 134.0, 0.18, 2)
    flat(b, -146.0, 7.4, 131.8, 7.0, 1.4, BROWN, sign_decal("BUS DUE 1974", BROWN, YELLOW, 5.0), "z-", depth=0.2, collide=False)
    put(b, [(-142.0, 134.4, "suitcase", 2), (-150.4, 128.0, "bin"), (-152.0, 100.0, "traffic_cone"), (-146.0, 96.0, "traffic_cone"), (-140.0, 101.0, "traffic_cone"), (-76.0, 108.0, "luggage_cart", 1), (-154.0, 114.0, "lawn_flamingo", 1), (-154.0, 119.0, "lawn_flamingo", 1),
            (-134.0, 124.0, "parking_meter"), (-134.0, 112.0, "parking_meter"), (-134.0, 100.0, "parking_meter")], 0.18)
    # ---- the car park, the truck that sends the pictures, the way down
    for x, z, c, r in ((64.2, 126.0, RED, CREAM), (71.8, 126.6, "#3a8ae8", ""), (87.0, 126.0, TEAL, WHITE), (102.4, 126.0, PURPLE, "")):
        motor(b, x, z, "z", c, r, y=0.18)
    tx, tz = 70.0, 98.0
    stamp(b, [B(0.0, 1.4, 0.0, 20.0, 9.0, 8.0, WHITE), B(-12.2, 1.4, 0.0, 4.4, 6.0, 7.6, ORANGE), B(-14.45, 4.4, 0.0, 0.1, 2.4, 6.4, "#bfe8ff", m="glass"), B(0.0, 0.6, 0.0, 18.0, 0.8, 7.0, DARK)] +
          [B(x, 0.0, s * 3.3, 2.6, 2.6, 1.0, BLACK) for x in (-12.0, -5.0, 5.0, 8.4) for s in (-1, 1)], tx, tz, 0.18)
    for k, c in enumerate(("#d8481c", ORANGE, GOLD)):
        b.box([tx, 4.4 + k * 1.0, tz + 4.03], [19.8, 0.9, 0.08], c, collide=False)
        b.box([tx, 4.4 + k * 1.0, tz - 4.03], [19.8, 0.9, 0.08], c, collide=False)
    flat(b, tx + 4.0, 8.9, tz + 4.0, 11.0, 1.9, WHITE, sign_decal("OUTSIDE BROADCAST", WHITE, BROWN, 5.8), "z+", depth=0.1, collide=False)
    rig(b, "gs_dish", tx + 4.0, 10.58, tz)
    for x in (89.7, 100.3):
        rail(b, "z", x, 92.0, 112.0, 0.18, ORANGE, h=3.0, t=0.5, posts=GOLD, every=6.6)
    rail(b, "x", 91.7, 90.0, 100.0, 0.18, ORANGE, h=3.0, t=0.5)
    for x in (89.0, 101.0):
        for z in (94.0, 110.0):
            slab(b, rect(x - 0.5, x + 0.5, z - 0.5, z + 0.5), 11.6, 11.6, TEAL)
    slab(b, rect(87.4, 102.6, 91.0, 112.6), 12.4, 0.8, TEAL)
    slab(b, rect(88.6, 101.4, 92.2, 111.4), 13.0, 0.6, AQUA)
    sign(b, 95.0, 13.7, 112.6, 13.0, 2.4, "STAFF AND CABLES", "z+", TEAL, WHITE, depth=0.5)
    put(b, [(82.0, 92.0, "film_cans"), (83.0, 95.6, "studio_camera", 0), (80.4, 104.6, "coiled_hose"), (58.0, 108.0, "traffic_cone"), (58.0, 113.0, "traffic_cone"), (78.8, 128.0, "spare_tyre"), (94.8, 126.0, "pedal_car", 0), (105.0, 100.0, "fuel_can"),
            (58.6, 134.0, "bin"), (104.0, 134.6, "trolley", 2), (76.0, 110.0, "toolbox"), (84.0, 114.0, "gas_pump", 3)], 0.18)


# ================================================================ the transmitter
def hill(b: ArenaArea) -> None:
    """The hill with the mast on it, in five steps of turf."""
    s = Surfaces(b)
    s.lay(rect(124.0, 136.0, 89.6, 95.6), 1.6, SAND, studs=True)
    s.lay(rect(124.0, 136.0, 95.6, 99.6), 3.2, SAND, studs=True)
    s.lay(rect(124.0, 136.0, 99.6, 103.6), 4.8, SAND, studs=True)
    tiers(s, rect(108.0, HX, 89.6, HZ), [(0.0, 1.6), (6.0, 3.2), (10.0, 4.8), (14.0, 6.4), (17.0, 8.0)], "#5cc046", "#80d85c")
    s.lay(rect(108.0, HX, 89.6, HZ), 1.6, GRASS, studs=True)
    mx, mz, y = 134.0, 117.0, 8.0
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.box([mx + sx * 3.4, y + 0.6, mz + sz * 3.4], [2.0, 1.2, 2.0], CREAM)
            for k in range(4):
                o = 3.4 - k * 0.7
                b.box([mx + sx * o, y + 1.2 + 6.0 + k * 12.0, mz + sz * o], [0.7, 12.0, 0.7], (RED, WHITE)[k % 2], material="metal", collide=k < 1)
    for k in range(9):
        o = 3.5 - k * 0.32
        yy = y + 4.0 + k * 5.4
        c = (RED, WHITE)[int((yy - y) // 12.0) % 2]
        for sz in (-1, 1):
            b.box([mx, yy, mz + sz * o], [2.0 * o, 0.4, 0.4], c, collide=False, material="metal")
            b.box([mx + sz * o, yy, mz], [0.4, 0.4, 2.0 * o], c, collide=False, material="metal")
    b.cyl([mx, y + 55.0, mz], [1.0, 14.0, 1.0], WHITE, collide=False)
    b.cyl([mx, y + 62.0, mz], [3.0, 1.0, 3.0], RED, collide=False)
    rig(b, "gs_mast", mx, y + 62.8, mz)
    # the hut under it, where the pictures go up
    stamp(b, [B(0.0, 0.0, 0.0, 7.0, 6.4, 5.0, CREAM), B(0.0, 6.4, 0.0, 8.0, 0.6, 6.0, "#d8481c"), B(-1.4, 0.0, 2.5, 2.6, 5.0, 0.08, TEAL), B(1.9, 2.8, 2.5, 1.8, 1.8, 0.08, "#ffd27a", m="neon"),
              B(1.4, 7.0, -0.6, 1.0, 2.0, 1.0, STEEL)], 129.6, 124.6, y, 2)
    for x, z, yy in ((112.0, 96.0, 1.6), (156.0, 100.0, 1.6), (113.0, 132.0, 1.6), (154.0, 134.0, 1.6), (150.0, 112.0, 4.8), (118.4, 122.0, 4.8)):
        tree(b, x, z, yy, 0.9, ("#3fae44", "#e88a3a", "#f0a83a")[int(x) % 3])
    rig(b, "gs_flock", 146.0, 1.6, 98.0, breed="sheep", n=3, area_rect=[139.0, 158.0, 91.0, 95.0])
    for x, z, q, yy in ((143.4, 121.0, 3, 8.0), (138.6, 109.0, 0, 8.0)):
        stamp(b, fx.bench(6.0, ORANGE, "#6a3a1c"), x, z, yy, q)
    put(b, [(140.0, 126.0, "satellite_model", 2), (127.6, 110.0, "telescope", 0), (142.0, 113.0, "lunch_box")], y)
    put(b, [(112.0, 104.0, "garden_gnome", 1), (112.0, 112.0, "garden_gnome", 1), (112.0, 120.0, "garden_gnome", 1), (118.0, 92.6, "lawn_flamingo", 2), (155.4, 124.0, "beehive"), (156.0, 116.0, "scarecrow", 3)], 1.6)


# ================================================================ the backlot
def square_stair(b, area, w: float, y0: float, y1: float, colour: str, edge: str = "") -> None:
    """A stair round the four sides of a room, ``w`` wide, up from its
    south-east corner and back to it a floor higher, a pillar in the middle."""
    x0, x1, z0, z1 = area
    drop = (y1 - y0) / 4.0
    slab(b, rect(x0 + w, x1 - w, z0 + w, z1 - w), y1 + 3.0, y1 + 3.0 - y0, edge or colour)
    corners = [rect(x0, x0 + w, z1 - w, z1), rect(x0, x0 + w, z0, z0 + w), rect(x1 - w, x1, z0, z0 + w), rect(x1 - w, x1, z1 - w, z1)]
    legs = [("x", x1 - w, x0 + w, z1 - w, z1), ("z", z1 - w, z0 + w, x0, x0 + w), ("x", x0 + w, x1 - w, z0, z0 + w), ("z", z0 + w, z1 - w, x1 - w, x1)]
    y = y0
    for k, (axis, near, far, lo, hi) in enumerate(legs):
        if k < 2:
            flight(b, axis, near, far, lo, hi, y, y + drop, colour, fill=y0, rise=1.65)
        else:
            ledges(b, axis, near, far, lo, hi, y, y + drop, colour, "", thick=1.2, rise=1.65)
        y += drop
        slab(b, corners[k], y, (y - y0) if k < 2 else 1.2, colour, studs=True)


def boot(b: ArenaArea) -> None:
    """One boot, size nine hundred: in at the heel, round and up the leg, out
    along the bridge to the costume store or down the toe."""
    s = Surfaces(b)
    leg = rect(-122.0, -104.0, 13.0, 33.0)
    toe = rect(-152.0, -122.0, 14.0, 32.0)
    s.lay(rect(-154.0, -102.6, 11.4, 34.6), 3.2, GOLD, studs=True)
    s.lay(rect(-157.0, -100.0, 8.6, 37.4), 1.6, TANGERINE, studs=True)
    y0 = 3.2
    inner = rect(-121.0, -105.0, 14.0, 32.0)
    # the leg: walls with a way in at the heel, the bridge's door, the toe's
    door_low, door_high = (-110.4, -105.4), (26.6, 31.6)
    from .grounds import wall_with
    wall_with(b, "z", -104.5, 1.0, 13.0, 33.0, y0, 28.0, MAGENTA, [(door_high[0], door_high[1], D1, D1 + 9.6)], [(16.0, 21.0, 19.0, 25.0)], frame=GOLD, glass_colour="#ffd9a0")
    wall_with(b, "z", -121.5, 1.0, 13.0, 33.0, y0, 28.0, MAGENTA, [(14.4, 19.4, 9.6, 18.6)], [], frame=GOLD)
    wall_with(b, "x", 32.5, 1.0, -121.0, -105.0, y0, 28.0, MAGENTA, [(door_low[0], door_low[1], y0, y0 + 9.0)], [(-118.6, -114.0, 17.0, 24.0)], frame=GOLD, glass_colour="#ffd9a0")
    wall_with(b, "x", 13.5, 1.0, -121.0, -105.0, y0, 28.0, MAGENTA, [], [(-116.0, -110.0, 17.0, 24.0)], frame=GOLD, glass_colour="#ffd9a0")
    square_stair(b, inner, 5.6, y0, D1, "#ffb0d8", ORANGE)
    # the top: a roll of sock in rings, and a lid
    slab(b, rect(-123.0, -103.0, 12.0, 34.0), 30.0, 2.0, WHITE)
    for k, c in enumerate((ORANGE, WHITE, ORANGE, WHITE)):
        i = 0.8 + 0.12 * k
        slab(b, rect(-122.0 + i, -104.0 - i, 13.0 + i, 33.0 - i), 32.0 + 2.0 * k, 2.0, c)
    b.add("star", [-113.0, 20.6, 33.3], [9.0, 9.0, 0.6], YELLOW, collide=False)
    b.add("star", [-113.0, 20.6, 12.7], [9.0, 9.0, 0.6], YELLOW, r=[0.0, math.pi, 0.0], collide=False)
    # the toe: seven steps down from the ankle, each a stripe
    for k, c in enumerate((MAGENTA, PINK, TANGERINE, GOLD, LIME, AQUA, "#5ab4f0")):
        x1 = -122.0 - 4.2 * k
        top = 9.6 - 0.9 * k
        slab(b, rect(x1 - 4.2, x1, 14.0 + (0.8 * max(0, k - 3)), 32.0 - (0.8 * max(0, k - 3))), top, top - y0, c, studs=True)
    for k in range(3):
        for z in (17.0, 29.0):
            b.box([-124.0 - 4.2 * k, 10.1 - 0.9 * k, z], [1.6, 1.0, 1.6], CHROME, material="metal")
        b.box([-124.0 - 4.2 * k, 10.0 - 0.9 * k, 23.0], [0.8, 0.6, 12.0], WHITE)
    # the bridge into the costume store
    slab(b, rect(-104.0, -92.0, 25.6, 32.0), D1, 1.0, ORANGE, studs=True)
    for z in (25.8, 31.8):
        rail(b, "x", z, -104.0, -92.0, D1, GOLD, h=3.0, t=0.4)
    for z in (26.4, 31.2):
        slab(b, rect(-98.6, -97.6, z - 0.5, z + 0.5), D1 - 1.0, D1 - 1.0, STEEL)
    put(b, [(-150.0, 36.0, "platform_boots", 0), (-128.0, 36.2, "platform_boots", 0), (-101.4, 20.0, "umbrella_stand")], 1.6)


def backlot(b: ArenaArea, rng: random.Random) -> None:
    s = Surfaces(b)
    s.reserve(CUSTARD)
    s.reserve(rect(-157.0, -100.0, 8.6, 37.4))
    # ---- the foam mountain
    x0, x1, z0, z1 = -156.0, -112.0, 42.0, 72.0
    nx, nz = 8, 6
    foam = (RED, ORANGE, YELLOW, LIME, "#3ab8f0", PURPLE, PINK, TEAL)
    for i in range(nx):
        for j in range(nz):
            ring = min(i, nx - 1 - i, j, nz - 1 - j)
            h = 1.6 * (ring * 2 + 1 + ((i * 3 + j * 5) % 2))
            a = rect(x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx, z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz)
            s.lay(a, h, foam[(i * 3 + j * 5 + ring) % 8], studs=True)
    # ---- the paths, the lawns
    s.lay(rect(-108.0, -93.2, -42.0, 84.0), 0.3, SAND, studs=True)
    s.lay(rect(-158.0, -108.0, 72.0, 84.0), 0.3, SAND, studs=True)
    s.lay(rect(-153.0, -103.0, -41.0, -5.0), 0.3, "#f0c860", studs=True)
    for i in range(8):
        s.lay(rect(-160.0, -108.0, -5.0 + i * 1.7, -5.0 + (i + 1) * 1.7), 0.24, ("#5cc046", "#4eb03c")[i % 2], studs=True)
    s.lay(rect(-160.0, -108.0, -5.0, 84.0), 0.24, "#5cc046", studs=True)
    # ---- the custard
    x0, x1, z0, z1 = CUSTARD
    slab(b, rect(x0 + 2.4, x1 - 2.4, z0 + 2.4, z1 - 2.4), -2.8, 3.2, "#d8a030")
    for area in carve(CUSTARD, [rect(x0 + 2.4, x1 - 2.4, z0 + 2.4, z1 - 2.4)]):
        slab(b, area, -1.2, 4.8, "#e8b040")
    b.box([(x0 + x1) / 2.0, -0.75, (z0 + z1) / 2.0], [x1 - x0, 0.1, z1 - z0], "#ffd23a", collide=False)
    rig(b, "gs_custard", (x0 + x1) / 2.0, -0.7, (z0 + z1) / 2.0, area_rect=[x0 + 1.0, x1 - 1.0, z0 + 1.0, z1 - 1.0], from_p=(-100.0, 5.0, -23.0), to_p=(-156.0, 5.0, -23.0))
    for k, (x, z, c) in enumerate(((-145.0, -30.0, PINK), (-138.0, -25.0, "#d89a5a"), (-131.0, -30.6, PINK), (-124.4, -25.4, "#d89a5a"), (-144.0, -15.0, "#d89a5a"), (-134.6, -14.0, PINK), (-126.0, -15.6, "#d89a5a"))):
        b.cyl([x, -1.2, z], [5.6, 3.4, 5.6], c)
        b.cyl([x, 0.56, z], [5.0, 0.16, 5.0], WHITE)
        b.cyl([x, 0.72, z], [1.8, 0.2, 1.8], RED if c == PINK else "#8a5228", collide=False)
    slab(b, rect(-119.0, -112.6, z0, z1), 0.5, 0.8, ORANGE, studs=True)
    for x in (-118.8, -112.8):
        rail(b, "z", x, z0, z1, 0.5, GOLD, h=2.8, t=0.4, posts=RED, every=7.0)
    b.box([-115.8, 11.0, z1 + 1.0], [8.4, 2.6, 0.6], RED)
    sign(b, -115.8, 11.0, z1 + 1.3, 8.0, 2.0, "MIND THE CUSTARD", "z+", RED, YELLOW, depth=0.14)
    for x in (-119.6, -112.0):
        b.box([x, 6.2, z1 + 1.0], [0.6, 12.4, 0.6], GOLD)
    stamp(b, [B(0.0, 0.0, 0.0, 5.0, 1.6, 5.0, RED), B(0.0, 1.6, 0.0, 3.0, 1.4, 3.0, DARK)], -100.0, -23.0, 0.3)
    # ---- the arch onto the backlot
    for x in (-136.6, -118.4):
        slab(b, rect(x - 1.4, x + 1.4, 83.0, 85.8), 14.0, 14.0, RED)
        for k in range(4):
            b.box([x, 2.0 + 3.2 * k, 84.4], [3.0, 1.4, 3.0], YELLOW, collide=False)
    b.box([-127.5, 16.0, 84.4], [22.0, 4.0, 2.4], RED)
    flat(b, -127.5, 16.0, 85.6, 20.6, 3.2, RED, sign_decal("IT'S A SHOE-IN!", RED, YELLOW, 6.4), "z+", depth=0.2, collide=False)
    flat(b, -127.5, 16.0, 83.2, 20.6, 3.2, RED, sign_decal("GOODBYE, LOSERS", RED, YELLOW, 6.4), "z-", depth=0.2, collide=False)
    bulbs(b, (-138.0, 18.2, 85.8), (-117.0, 18.2, 85.8), 1.4)
    for lo, hi in ((-160.0, -138.0), (-117.0, -92.0)):
        b.box([(lo + hi) / 2.0, 2.6, 84.4], [hi - lo, 5.2, 1.0], "#e8803a")
        for i in range(int((hi - lo) // 5)):
            b.box([lo + 2.5 + i * 5.0, 5.7, 84.4], [2.6, 1.0, 1.2], (ORANGE, GOLD)[i % 2])
    # ---- the goats' end: hills, a fence, three trailers with a star on each
    t = Surfaces(b)
    t.lay(rect(-108.0, -93.2, -132.0, -42.0), 0.3, SAND, studs=True)
    tiers(t, rect(-160.0, -112.0, -140.0, -96.0), [(0.0, 1.6), (5.0, 3.2), (9.0, 4.8), (13.0, 6.4), (16.0, 8.0)], "#5cc046", "#8ae068")
    t.lay(rect(-160.0, -93.2, -140.0, -42.0), 0.24, "#6acc50", studs=True)
    letters(b, -136.0, 11.6, -121.0, "BLOCKSHIRE", 5.0, WHITE, "#c8502a", facing="z+", depth=0.6, pitch=5.0)
    for i in range(10):
        b.box([-158.5 + i * 5.0, 8.4, -121.4], [0.5, 1.6, 0.6], PLY)
    for x, z, c, name in ((-148.0, -84.0, CREAM, "G. OAT"), (-128.0, -84.0, "#f8b0d0", "UNDERSTUDY"), (-148.0, -58.0, AQUA, "STUNT GOAT")):
        stamp(b, [B(0.0, 1.0, 0.0, 14.0, 7.4, 7.0, c), B(0.0, 8.4, 0.0, 14.4, 0.5, 7.4, WHITE), B(0.0, 2.0, 3.52, 13.8, 0.8, 0.06, ORANGE), B(0.0, 2.8, 3.52, 13.8, 0.8, 0.06, GOLD),
                  B(-3.0, 1.0, 3.5, 3.2, 6.4, 0.14, WALNUT), M("star", -3.0, 4.4, 3.66, 1.8, 1.8, 0.2, YELLOW), B(3.0, 4.4, 3.5, 4.4, 2.4, 0.12, "#ffd27a", m="neon"), B(-3.0, 0.0, 4.4, 4.0, 1.0, 1.8, STEEL),
                  B(-4.0, 0.0, 0.0, 1.0, 1.0, 5.6, BLACK), B(4.0, 0.0, 0.0, 1.0, 1.0, 5.6, BLACK)], x, z, 0.24)
        flat(b, x + 3.0, 9.6, z + 3.4, 7.4, 1.4, RED, sign_decal(name, RED, WHITE, 5.3), "z+", depth=0.2, collide=False)
        b.box([x + 3.0, 8.95, z + 3.5], [0.4, 0.3, 0.3], STEEL, collide=False)
    b.box([-128.0, 0.9, -62.0], [8.0, 1.8, 3.0], GOLD, material="metal")
    b.box([-128.0, 1.7, -62.0], [7.4, 0.3, 2.4], "#e8c84a", collide=False, decal="straw")
    rig(b, "gs_flock", -132.0, 0.24, -66.0, breed="goat", n=5, area_rect=[-158.0, -112.0, -78.0, -46.0])
    for x, z, yy in ((-156.0, -92.0, 0.24), (-114.0, -92.0, 0.24), (-116.0, -46.0, 0.24), (-157.0, -46.0, 0.24), (-154.0, 77.0, 0.3), (-111.0, 77.0, 0.3), (-156.0, 4.0, 0.24)):
        tree(b, x, z, yy, 0.95, ("#3fae44", "#58be44")[int(abs(x)) % 2])
    put(b, [(-138.0, -52.0, "hay_bale"), (-134.0, -50.0, "hay_bale", 1), (-138.0, -79.6, "hay_bale"), (-118.6, -70.0, "milk_pail"), (-140.0, -90.0, "washtub"), (-119.0, -84.0, "star_trophy"), (-119.0, -80.6, "directors_chair", 3), (-157.0, -70.0, "apple_basket"),
            (-122.0, -52.0, "scarecrow", 0), (-156.6, -52.0, "bin"), (-138.6, -86.0, "wheelbarrow")], 0.24)
    put(b, [(-136.0, -118.0, "ply_tree"), (-143.0, -114.6, "ply_tree"), (-130.0, -113.6, "garden_gnome")], 8.0)
    put(b, [(-104.0, -60.0, "box_pallet"), (-104.0, -100.0, "box_pallet"), (-95.0, -84.0, "bin"), (-104.6, -124.0, "wheelbarrow", 1), (-95.0, -112.0, "seed_sack"), (-95.0, -46.0, "floor_spot", 3), (-95.4, 2.0, "studio_camera", 3), (-95.4, 14.0, "applause_sign", 3),
            (-95.4, 46.0, "studio_camera", 3), (-95.4, 60.0, "bin"), (-95.4, 74.0, "umbrella_stand"), (-104.6, 50.0, "big_buzzer"), (-104.6, 66.0, "star_trophy"), (-104.0, 79.0, "contestant_podium", 2), (-100.0, 79.0, "contestant_podium", 2),
            (-104.0, -2.0, "rubber_duck", 3), (-151.6, -23.0, "lifebuoy", 1), (-104.6, -34.0, "wet_floor"), (-104.6, -12.0, "mixing_bowl")], 0.3)
    put(b, [(-150.0, 0.0, "beach_ball"), (-130.0, 2.4, "bouncy_hopper"), (-140.0, 39.6, "bean_bag"), (-124.0, 39.6, "lips_sofa", 2), (-117.0, 2.0, "directors_chair", 0), (-110.6, 40.0, "traffic_cone")], 0.24)


# ================================================================ the alleys behind
def alleys(b: ArenaArea) -> None:
    """Round the back, where the bins are."""
    s = Surfaces(b)
    for i in range(22):
        s.lay(rect(152.0, HX, -132.0 + i * 10.0, -122.0 + i * 10.0), 0.2, ("#c87a5a", "#b86a4e")[i % 2], studs=True)
    for i in range(32):
        s.lay(rect(-93.2 + i * 8.0, -85.2 + i * 8.0, -HZ, -132.0), 0.2, ("#c87a5a", "#b86a4e")[i % 2], studs=True)
    for z in (-120.0, -70.0, -44.0, 24.0, 46.0, 74.0):
        b.box([152.35, 14.0, z], [0.7, 0.6, 0.6], STEEL)
        b.box([153.0, 13.6, z], [1.4, 0.5, 1.0], "#ffe0a0", collide=False, material="neon")
    for x in (-60.0, -20.0, 20.0, 80.0, 130.0):
        b.box([x, 14.0, -132.35], [0.6, 0.6, 0.7], STEEL)
        b.box([x, 13.6, -133.0], [1.0, 0.5, 1.4], "#ffe0a0", collide=False, material="neon")
    for z, c in ((-60.0, TEAL), (-54.0, TEAL), (34.0, ORANGE)):
        b.box([157.0, 2.4, z], [4.0, 4.4, 5.0], c, material="metal")
        b.box([157.0, 4.8, z], [4.3, 0.4, 5.3], DARK, material="metal")
    for dec, z in (("gs_post_bake", -36.0), ("gs_post_wheel", 12.0), ("gs_post_moon", 40.0), ("gs_post_badset", 60.0)):
        on_wall(b, "z", 152.0, 1, z, 7.4, 6.0, 7.0, WHITE, lift=0.0, thick=0.14, decal=dec)
    put(b, [(157.6, -84.0, "box_pallet"), (157.6, -110.0, "box_pallet"), (157.8, -24.0, "bin"), (157.8, -6.0, "bin"), (157.8, 16.0, "trolley", 1), (157.8, 56.0, "bin"), (157.8, 78.0, "traffic_cone"), (154.0, -126.0, "ply_tree", 1),
            (104.0, -138.0, "box_pallet"), (124.0, -138.0, "bin"), (60.0, -138.2, "ply_tree", 0), (30.0, -138.0, "contestant_cutout", 0), (-10.0, -138.0, "box_pallet"), (-40.0, -138.2, "ply_tree", 0), (-74.0, -138.0, "bin"), (90.0, -138.4, "step_ladder")], 0.2)


def furnish(b: ArenaArea, rng: random.Random) -> None:
    edges(b, rng)
    outside(b)
    forecourt(b)
    hill(b)
    boot(b)
    backlot(b, rng)
    alleys(b)
    rig(b, "pp_birds", 40.0, 56.0, 110.0, bird="gull", n=5, r=46.0)
    rig(b, "pp_clouds", 0.0, 0.0, 0.0, n=9, span=760.0, h=150.0, colour="#ffd8e8", a=0.6)
    rig(b, "gs_sunset", 0.0, 0.0, 0.0)
